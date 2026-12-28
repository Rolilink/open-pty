"""Two Chagres crossings, full feeder ownership and mapped wooded banks."""
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path

from shapely import LineString, Point, Polygon, box, unary_union
from shapely.ops import substring

from centenario import terrain, envelope
from city import OUT, PBF, SIZE, xy, osm
from worldcover import tree_cover, SOURCE
from routes import Network
from woodland import extract, sample_woods

CACHE=Path('.cache/chagres-areas.json')
FRAME=unary_union([box(-16000,-25900,-12800,-23000),box(-13000,-27400,-10300,-24500),
                   box(-960,-14000,200,-12700),box(-3800,-22000,-2300,-20500),
                   box(-6800,-26400,-3500,-23500)])
# Ordered OSM direction. Each triple is approach, deck, departure.
TRACES={
    'colon': (630314572,299929521,299929520),
    'panama': (858691125,299929522,630314573),
    'transistmica': (380601091,177689218,177689246)
}
LEVELS={299929521:(33.,35.5),299929522:(35.5,33.),177689218:(33.5,33.)}
RUN=850


def split_tail(line,ref,width,tiles):
    # Preserve the rest of every source way, up to 9.48 km. Long ways
    # owned by a distant tile used to vanish from low camera angles.
    start=0
    while start<line.length:
        end=min(line.length,start+500)
        segment=substring(line,start,end)
        point=segment.interpolate(.5,normalized=True)
        key=f'{int(point.x//SIZE)}_{int(point.y//SIZE)}'
        tiles[key].append([ref,width,False,[[round(x,3),round(z,3)] for x,z in segment.coords]])
        start=end


def water_levels(meta,sites=None):
    # Median interior GLO-30 samples on each of these mapped water
    # surfaces. Taper corrections over dry land and the outer boundary.
    raw=terrain()
    anchors=[]
    for x,z,level,radius in sites or [(-14579,-24658,26,480),(-11697,-25922,26,420),(-5250,-25190,72.5,880)]:
        area=Point(x,z).buffer(radius)
        shapes=[]
        for t in meta['tiles']:
            u,v=t['x']*SIZE,t['z']*SIZE
            if not area.intersects(box(u,v,u+SIZE,v+SIZE)):
                continue
            for rings in json.loads((OUT/t['file']).read_text())['water']:
                g=Polygon(rings[0],rings[1:])
                if g.area>25000 and g.intersects(area):
                    shapes.append(g)
        assert shapes
        water=unary_union(shapes)
        for i in range((x-radius)//50,(x+radius)//50+1):
            for j in range((z-radius)//50,(z+radius)//50+1):
                u,v=i*50,j*50
                fade=min(1,(radius-math.hypot(x-u,z-v))/115,(70-water.distance(Point(u,v)))/55)
                if fade>0:
                    y=float(raw(u,v))
                    if abs(y-level)>.01:
                        anchors.append([u,v,round(y+(level-y)*fade,3),1,2])
    return anchors


def las_lajas():
    # The stream continues beyond this small detail window. Retain
    # bends and trim the visible reach where the channel leaves it.
    for obj in osm.FileProcessor(PBF).with_locations().with_filter(osm.filter.IdFilter([863581508])):
        if obj.is_way():
            assert obj.tags['waterway']=='stream'
            axis=LineString([xy(n.lon,n.lat) for n in obj.nodes])
            d=axis.project(Point(-334,-13327))
            reach=substring(axis,d-335,d+335)
            return dict(id=obj.id,width=6,points=[[round(x,2),round(z,2)] for x,z in reach.coords])
    raise ValueError('Missing Las Lajas')


def build(net,meta):
    ids={i for triple in TRACES.values() for i in triple}
    axes={}
    for t in meta['tiles']:
        for ref,_,_,pts in json.loads((OUT/t['file']).read_text())['roads']:
            if ref in ids:
                assert ref not in axes
                axes[ref]=LineString(pts)
    assert axes.keys()==ids
    h=terrain()
    ways,ends,checks=[],[],{}
    tails=defaultdict(list)
    for name,(first,deck,last) in TRACES.items():
        motorway=deck!=177689218
        width=9.1 if motorway else 11
        ns=net.ways[deck][1]
        assert net.ways[first][1][-1]==ns[0] and net.ways[last][1][0]==ns[-1]
        for ref in first,deck,last:
            tags,nodes=net.ways[ref]
            assert tags['highway']==('motorway' if motorway else 'primary')
            assert (tags.get('bridge')=='yes')==(ref==deck)
            assert not net.blocked.intersection(nodes)
            assert all(math.dist(net.nodes[n],axes[ref].coords[k])<.01 for n,k in [(nodes[0],0),(nodes[-1],-1)])
        # Verify both directions on the two-way highway and each
        # carriageway on the motorway including the first adjoining edges.
        stops=[net.ways[first][1][-2],ns[0],ns[-1],net.ways[last][1][1]]
        for reverse in ([False] if motorway else [False,True]):
            order=stops[::-1] if reverse else stops
            route,_=net.trace(order)
            assert route['ways']==([last,deck,first] if reverse else [first,deck,last])
            checks[name+('Return' if reverse else '')]=route
        for side,ref in enumerate([first,last]):
            level=LEVELS[deck][side]
            axis=axes[ref]
            if side==0:
                approach=substring(axis,axis.length-RUN,axis.length)
                rest=substring(axis,0,axis.length-RUN)
            else:
                approach=substring(axis,0,RUN)
                rest=substring(axis,RUN,axis.length)
            split_tail(rest,ref,width,tails)
            pts=list(approach.segmentize(7).coords)
            k=0 if side else -1
            x,z=pts[k]
            assert math.dist((x,z),axes[deck].coords[0 if side==0 else -1])<.01
            ends.append([deck,x,level,z])
            edges=defaultdict(list)
            for a,b in zip(pts,pts[1:]):
                delta=math.dist(a,b)*.06
                edges[a].append((b,delta))
                edges[b].append((a,delta))
            targets={p:h(*p)+.76 for p in pts}
            for _ in range(8):
                targets={p:.5*(targets[p]+sum(targets[q] for q,_ in adj)/len(adj)) for p,adj in edges.items()}
            # Continue the actual end tangent over the first few metres.
            # Both halves descend away from their raised centre.
            slope=(.0061 if level>35 else .03225) if motorway else (.00086 if side==0 else .00173)
            fixed={p:level-slope*math.dist(p,pts[k]) for p in pts if math.dist(p,pts[k])<12}
            a,b=axes[deck].coords[:2] if side==0 else axes[deck].coords[-2:]
            direction=[round((v-u)/math.dist(a,b),8) for u,v in zip(a,b)]
            targets.update(fixed)
            lower=envelope(edges,{p:-v for p,v in targets.items()})
            heights=envelope(edges,{p:fixed.get(p,-v) for p,v in lower.items()})
            assert all(abs(heights[p]-v)<.001 for p,v in fixed.items())
            ways.append(dict(id=ref,width=width,lanes=2,oneway=motorway,
                             deckAtStart=bool(side),deckAxis=direction,deckWidth=11.4 if motorway else 11,
                             points=[[round(x,3),round(heights[x,z],3),round(z,3)] for x,z in pts]))
    return axes,ways,checks,ends,tails


if __name__=='__main__':
    if Path('.cache/PAUSE').exists():
        raise SystemExit('Paused')
    meta=json.loads((OUT/'manifest.json').read_text())
    assert hashlib.sha256(PBF.read_bytes()).hexdigest()==meta['sha256']
    if not CACHE.exists():
        extract(FRAME,CACHE)
    net=Network((-79.74,9.08,-79.48,9.27))
    axes,ways,checks,ends,tails=build(net,meta)
    print('Verified movements',list(checks))
    banks=unary_union([Point(x,z).buffer(r) for x,z,r in [
        (-14579,-24658,520),(-11697,-25922,510),(-334,-13327,395),(-3071,-21302,350),
        (-13790,-23940,465),(-5250,-25190,990)]])
    stream=las_lajas()
    banks=banks.difference(LineString(stream['points']).buffer(7))
    wood=sample_woods(ways,banks,CACHE,(-8,-14,1,-6),tree_cover())
    print('Woods',wood['sources'],{k:len(v) for k,v in wood['tiles'].items()})
    folder=OUT.parent/'north'
    folder.mkdir(exist_ok=True)
    for key,trees in wood['tiles'].items():
        (folder/(key+'.json')).write_text(json.dumps(trees,separators=(',',':'))+'\n')
    wood['tiles']={k:len(v) for k,v in wood['tiles'].items()}
    data=dict(cover=SOURCE,stream=stream,source={k:meta[k] for k in ('timestamp','sha256','license','datedSource')},
              ways=ways,checks=checks,ends=ends,tails=tails,wood=wood,waterLevels=water_levels(meta))
    (OUT.parent/'north.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
