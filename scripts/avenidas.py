"""Graded Balboa and Norte connections at the limits of checkpoint 08."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import math

from shapely import LineString, Point, Polygon, box, unary_union
from city import OUT, PBF
from centenario import envelope, terrain
from routes import Network
from woodland import extract, sample_woods
from worldcover import SOURCE, tree_cover

CACHE=Path('.cache/avenidas-areas.json')
# Keep a 20 m gap from the earlier La Amistad planting. Southern Juan
# Pablo II is outside the selected ESA cell and uses only OSM wood.
FRAME=Point(-2484,-4450).buffer(395).union(Point(1268,-8380).buffer(420))
DOMAIN=FRAME.union(Point(-2271,-2611).buffer(540)).difference(Point(-2338,-3957).buffer(425))

# Public movements only. Preserve turn history across each sequence.
TRACES={
    'costera':[880230648,290300933],
    'balboa':[5393062376,880230597],
    'italia':[880230648,880230629,1909924047],
    'under':[880230648,1600501565],
    'viaductWest':[633556007,1902524849],
    'viaductEast':[958547580,633556062],
    'balboaExit':[958547857,11691474426],
    'balboaEntry':[5844552919,11691474424],
    'israelExit':[290300933,11716817614],
    'israelEntry':[290303307,5393062376],
    'riveraEast':[965008868,634563413,634563597],
    'riveraWest':[634563597,965008868],
    'riveraExit':[634563413,1895318647],
    'riveraEntry':[634563654,634563618],
    'riveraNorth':[634563597,5413171309],
    'pabloNorth':[537808797,537808817],
    'pabloSouth':[537808817,537808797],
    'pabloEast':[324232919,957233565],
    'pabloRamp':[537808821,904827522],
    'pabloWest':[873553412,5950133144,537808817],
    'pabloLoop':[5950133138,324234419],
    'pabloLink':[5950133137,324234419],
    'pabloMerge':[537808817,904827522],
    'pabloReturn':[537808821,537808817],
    'pabloTurn':[537808802,5950133137]
}
# Existing lower carriageways. Blend to their actual Y at all ramp merges.
MOTORWAYS={29419208,82220763,1307789573,82220761}
CANOPIES={179183854,963077807,1124254043,1124254051,963299623}


def build(net):
    old=json.loads((OUT.parent/'west.json').read_text())
    source=old['source']
    assert hashlib.sha256(PBF.read_bytes()).hexdigest()==source['sha256']
    routes={}
    ids={1307791037,561369925}
    for name,nodes in TRACES.items():
        route,path=net.trace(nodes)
        assert all(a not in net.blocked and b not in net.blocked for a,b,_,_ in path)
        routes[name]=route
        ids.update(route['ways'])
    assert not ids.intersection(w['id'] for w in old['ways'])
    levels={}
    lower={}
    for w in old['ways']:
        if w['id'] not in MOTORWAYS:
            continue
        ps=w['points']
        lower[w['id']]=LineString([(x,z,y) for x,y,z in ps])
        for x,y,z in ps:
            levels[x,z]=y
    raw=terrain()
    ways=[]
    edges=defaultdict(list)
    fixed={}
    targets={}
    for ref in sorted(ids):
        tags,ns=net.ways[ref]
        bridge=tags.get('bridge') in ('yes','viaduct')
        # Some joins omit the bridge tag between two elevated spans.
        # Continue the slab until it reaches the level of the surface street.
        if ref in (557454119,82306566,1126502530,557454120,1124504381,618333152,82306565):
            bridge=True
        assert not tags.get('tunnel')
        link=tags['highway'].endswith('_link')
        one=tags.get('oneway')=='yes'
        lanes=int(tags.get('lanes',1 if link else 2))
        width=5.1 if lanes==1 else 8.2 if one else 8.6
        if ref in (82306566,557454119,1126502530,49863765,82306571):
            width=6.2
        if ref==557461660: width=6
        if ref in (82306566,1260660958,557454120,1260660957,1124504381):
            width,lanes=3.55,1
        pts=[]
        for a,b in zip(ns,ns[1:]):
            p,q=net.nodes[a],net.nodes[b]
            count=math.ceil(math.dist(p,q)/3)
            pts.extend(p if i==0 else tuple(x+(y-x)*i/count for x,y in zip(p,q)) for i in range(count))
        pts.append(net.nodes[ns[-1]])
        for i,p in enumerate(pts):
            if i:
                q=pts[i-1]
                delta=math.dist(p,q)*.07
                edges[p].append((q,delta))
                edges[q].append((p,delta))
            x,z=p
            targets[p]=float(raw(x,z))+.76
            if x<0 and z< -2000:
                # Hold the higher decks above both existing carriageways.
                if ref in (179183837,1124258345,82313991): fixed[p]=39.1
                if ref in (82212396,1229740831): fixed[p]=36.1
                if ref==82314002: fixed[p]=39.1-1.8*min(1,max(0,(math.dist(p,pts[0])-12)/34))
                if ref in (179183868,138253084,179183872,1124250396,476481771,76807893,
                           73813017,411097962,1124254053):
                    for end in (pts[0],pts[-1]):
                        key=tuple(round(v,3) for v in end)
                        if key in levels:
                            # Interpolate the existing multi-km mainline
                            # across the entire overlapping lane strip.
                            main=min(lower,key=lambda r:lower[r].distance(Point(end)))
                            if lower[main].distance(Point(p))<8 and math.dist(end,p)<105:
                                line=lower[main]
                                targets[p]=line.interpolate(line.project(Point(p))).z
                                if math.dist(end,p)<6: fixed[p]=targets[p]
                if ref in (1124254044,1124254046): fixed[p]=32
                if ref==1124250397: fixed[p]=33.4
                if ref==476481770: fixed[p]=37
                if ref==82220758: fixed[p]=29.4
                if ref==1124254055: fixed[p]=31.6
            elif ref in (49863765,82306571):
                fixed[p]=(16.9 if ref==49863765 else 15.55)-max(0,-z-845)*(.069 if ref==49863765 else .055)
            elif ref in (557454119,82306566):
                limit=811 if ref==557454119 else 830
                fixed[p]=max(10.45,(16.9 if ref==557454119 else 15.55)-max(0,z+limit)*.069)
                if ref==82306566: fixed[p]=max(fixed[p],11.22+.042*(z+715.522))
            elif ref in (1260648287,618333152):
                fixed[p]=16.9-max(0,z+800)*.068
            elif ref in (1268505409,82306565):
                fixed[p]=16.9-max(0,z+789)*.069
            elif ref in (1260660957,1126502530,1124504381):
                fixed[p]=16.9
            elif ref==1260660958:
                fixed[p]=min(16.9,15.55+max(0,z+825)*.069)
            elif ref==557454120:
                fixed[p]=15.55
            elif ref in (74465912,557461660,557461646):
                # The inner pair passes below Sur after leaving the ramps.
                toe=781.518 if ref==74465912 else 794.912
                fixed[p]=16.9+max(0,min(3.5,(z+toe)*.067,(-647.603-z)*.067))
            elif ref in (557461657,557461650,82306596):
                # The viaducts rise from the two western ramp toes to
                # separate decks over the surface lanes and the Italia turn.
                fixed[p]=min(16.9,8.3+.065*(x-51.56))
            elif ref in (74465916,973188771,146815253) or (ref==557461654 and i==0):
                fixed[p]=3.15
            elif ref in (1497619022,557458506):
                fixed[p]=3.15
        way=dict(id=ref,width=width,lanes=lanes,oneway=one,bridge=bridge,points=pts)
        if bridge:
            way['piers']=[]
            if ref in (82212396,179183837):
                way['openRail']=True
        ways.append(way)
    # The two surface arms separate gradually. Hold a common grade
    # until the pavement edges diverge.
    for p in edges:
        if -85<p[0]<-22 and -539<p[1]<-515:
            fixed[p]=3.15
    # Short shared grades at fork noses, restricted to the joining ways.
    for node,radius,y in [(1895318646,11,39.1),(634563597,18,37.3),(4128302594,10,31.8),
                          (957233565,18,31.8),(537808817,16,32.2),(5763937311,15,29.6),
                          (537808797,21,34.1)]:
        for w in ways:
            if node in net.ways[w['id']][1]:
                for p in w['points']:
                    if math.dist(p,net.nodes[node])<radius: fixed[p]=y
    for _ in range(18):
        targets={p:(targets[p]+sum(targets[q] for q,_ in around)/len(around))*.5 for p,around in edges.items()}
    targets.update(fixed)
    high=envelope(edges,{p:-y for p,y in targets.items()})
    heights=envelope(edges,{p:fixed.get(p,-v) for p,v in high.items()})
    for p,v in fixed.items():
        assert abs(heights[p]-v)<.002,(p,v,heights[p])
    for way in ways:
        way['points']=[[round(x,3),round(heights[x,z],3),round(z,3)] for x,z in way['points']]
    # At the narrow east fork the 08 motorway needs the same two
    # shoulder-free lanes as its continuation. Keep both axes intact.
    for w in old['ways']:
        if w['id']==557454118: w['width']=6
    openings=balboa_edges(ways+old['ways'])
    return dict(source=source,routes=routes,ways=ways,roofs=structures(ways),openings=openings,widths={557454118:6})


def balboa_edges(ways):
    # Intersect both edge strips against neighbouring road decks at the
    # same height. Split runs in metres along the original way direction.
    decks=[w for w in ways if w['bridge'] and any(340<x<460 and -950<z< -675 for x,y,z in w['points'])]
    lines={w['id']:LineString([(x,z,y) for x,y,z in w['points']]) for w in decks}
    openings=defaultdict(list)
    for w in decks:
        ref=w['id']
        line=lines[ref]
        others=[(lines[v['id']],v['width']/2+.6) for v in decks if v!=w and
                line.distance(lines[v['id']])<(v['width']+w['width'])/2+2]
        for side in (-1,1):
            start=None
            for i in range(math.ceil(line.length)+1):
                a=line.interpolate(max(0,min(i,line.length)-.5))
                b=line.interpolate(min(line.length,i+.5))
                d=side*(w['width']/2+.21)/a.distance(b)
                c=line.interpolate(i)
                p=Point(c.x-(b.y-a.y)*d,c.y+(b.x-a.x)*d)
                overlap=any(g.distance(p)<width and abs(g.interpolate(g.project(p)).z-c.z)<2.5
                            for g,width in others)
                if overlap and start is None:
                    start=max(0,i-1)
                if start is not None and (not overlap or i>=line.length):
                    openings[ref].append([side,start,i+1])
                    start=None
    return openings

def structures(ways):
    # The deck faces are 1.65 m deep. Keep the entire bent footprint
    # clear of other road axes including turns, paths and ramps.
    obstructions=[]
    ids={w['id'] for w in ways}
    frame=box(-280,-1100,620,-360).union(box(-2760,-4750,-2100,-2300))
    roofs={}
    buildings=[]
    for t in json.loads((OUT/'manifest.json').read_text())['tiles']:
        tile=json.loads((OUT/t['file']).read_text())
        for ref,width,_,pts in tile['roads']:
            if ref not in ids and frame.intersects(LineString(pts)):
                obstructions.append(LineString(pts).buffer(width/2+1.7))
        for ref,_,_,rings in tile['buildings']:
            if frame.contains(Point(rings[0][0])):
                buildings.append(Polygon(rings[0]).buffer(1.7))
            if int(ref[1:]) in CANOPIES:
                roofs[ref]=Polygon(rings[0],rings[1:])
    assert len(roofs)==5
    axes={w['id']:LineString([(x,z) for x,_,z in w['points']]) for w in ways}
    forbidden=unary_union(obstructions+[axes[w['id']].buffer(w['width']/2+2)
                                       for w in ways if not w['bridge'] or w['id'] in (82306566,557454119)])
    for w in ways:
        if not w['bridge'] or w['points'][0][0]<0:
            continue
        axis=axes[w['id']]
        count=max(1,round(axis.length/38))
        for i in range(count):
            center=(i+.5)*axis.length/count
            for shift in (0,4,-4,8,-8,12,-12,16,-16):
                d=center+shift
                if min(d,axis.length-d)<6 or any(abs(d-v)<19 for v in w['piers']): continue
                a,b=axis.interpolate(d-1),axis.interpolate(d+1)
                x,z=axis.interpolate(d).coords[0]
                if not any(forbidden.intersects(Point(x-(b.y-a.y)*s,z+(b.x-a.x)*s))
                           for s in (-.8,0,.8)):
                    w['piers'].append(round(d,2))
                    break
    # Fit single-column bents into the narrow strips between lanes.
    # Never fill a gap by dropping a support into an underlying street.
    clear=unary_union([forbidden,*buildings])
    occupied=[]
    for w in ways:
        if w['id'] not in (74465912,557461657,82306596,557461646,557461660,82212396,179183837):
            continue
        line=axes[w['id']]
        candidates=[]
        for s in range(9,int(line.length)-8):
            a,b=line.interpolate(s-.5),line.interpolate(s+.5)
            c=line.interpolate(s)
            for offset in (0,1,-1,2,-2,2.8,-2.8):
                if abs(offset)>w['width']/2-.7:
                    continue
                p=Point(c.x-(b.y-a.y)*offset,c.y+(b.x-a.x)*offset)
                if not clear.intersects(p):
                    candidates.append((s,offset,p))
        fixed=[0,*w['piers'],line.length]
        while candidates:
            def score(item):
                s,o,p=item
                return min(abs(v-s) for v in fixed)-abs(o)
            s,o,p=max(candidates,key=score)
            if min(abs(v-s) for v in fixed)<19:
                break
            w.setdefault('singlePiers',[]).append([s,o])
            occupied.append(p)
            fixed.append(s)
            candidates=[v for v in candidates if abs(v[0]-s)>=19 and all(v[2].distance(q)>3 for q in occupied)]
    result={}
    for ref,r in roofs.items():
        points=[(y,w['id']) for w in ways for x,y,z in w['points'] if r.buffer(.5).contains(Point(x,z))]
        assert points,ref
        result[ref]=dict(top=round(max(y for y,_ in points)+6.6,2),ways=sorted({i for _,i in points}))
    return result


if __name__=='__main__':
    if Path('.cache/PAUSE').exists(): raise SystemExit('Paused')
    data=build(Network((-79.59,8.94,-79.47,9.07)))
    if not CACHE.exists():
        extract(DOMAIN,CACHE)
    old=json.loads((OUT.parent/'west.json').read_text())
    wood=sample_woods(data['ways']+old['ways'],DOMAIN,CACHE,(-2,-5,1,-1),tree_cover(FRAME))
    folder=OUT.parent/'avenidas'
    folder.mkdir(exist_ok=True)
    for key,trees in wood['tiles'].items():
        (folder/(key+'.json')).write_text(json.dumps(trees,separators=(',',':'))+'\n')
    wood['tiles']={key:len(v) for key,v in wood['tiles'].items()}
    data.update(wood=wood,cover=SOURCE)
    print('Trees',sum(wood['tiles'].values()),wood['tiles'])
    print(len(data['ways']),'ways',len(data['routes']),'movements')
    (OUT.parent/'avenidas.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
