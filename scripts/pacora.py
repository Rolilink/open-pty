"""E4. Two Panamericana crossings and the Calle San Martín river approach."""
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
from shapely import LineString, Point, unary_union
from shapely.ops import substring
from centenario import terrain, envelope
from city import OUT, PBF, xy, osm
from north import split_tail, water_levels
from routes import Network
from woodland import extract, sample_woods
from worldcover import SOURCE, tree_cover

CACHE=Path('.cache/pacora-areas.json')
WINDOWS=[(26678,-14566,505),(32262,-16966,470),(24980,-20150,365),
         (29401,-16370,320),(13771,-18722,375),(12322,-23644,555),(13036,-27683,485)]
FRAME=unary_union([Point(x,z).buffer(r) for x,z,r in WINDOWS])
# Entry and exit chains in mapped direction, estimated ASL at the two ends.
CROSSINGS={
  173470530:([1256718935,621238051,1454375271],[1454375270,473924312],12,13,9.2),
  473924313:([622353288],[387214571,621238049],13,12,9.2),
  603137820:([52459652],[621605151],25,25,10),
  147076695:([147076705],[147076700],42,43,9)
}
WALK=[1454375274,1454375273,1454375272]


def streams():
    # Small windows on two mapped lines that lack a water polygon here.
    rows={603137813:(32262,-16966,19,10),831070967:(24980,-20150,37,15)}
    items={}
    for w in osm.FileProcessor(PBF).with_locations().with_filter(osm.filter.IdFilter(rows.keys())):
        if not w.is_way():
            continue
        x,z,h,width=rows[w.id]
        assert w.tags['waterway']=='river'
        line=LineString([xy(n.lon,n.lat) for n in w.nodes])
        d=line.project(Point(x,z))
        start=max(0,d-350)
        reach=substring(line,start,d+350)
        items[f'{x//2000}_{z//2000}']=dict(id=w.id,name=w.tags['name'],width=width,
            head=round(h+(d-start)*.003,3),slope=.003,
            points=[[round(u,2),round(v,2)] for u,v in reach.coords])
    assert len(items)==2
    return items


def build(meta):
    net=Network((-79.38,9.05,-79.12,9.29))
    required=set(WALK)
    for deck,(before,after,*_) in CROSSINGS.items():
        required.update(before+[deck]+after)
    axes={}
    for t in meta['tiles']:
        for ref,_,_,pts in json.loads((OUT/t['file']).read_text())['roads']:
            if ref in required:
                assert ref not in axes
                axes[ref]=LineString(pts)
    assert axes.keys()==required
    raw=terrain()
    ways,checks,tails=[],{},defaultdict(list)
    for deck,(before,after,first,last,width) in CROSSINGS.items():
        ids=before+[deck]+after
        oneway=deck in (173470530,473924313)
        stops=[]
        for ref in ids:
            tags,nodes=net.ways[ref]
            assert not net.blocked.intersection(nodes)
            assert (tags.get('bridge')=='yes')==(ref==deck)
            assert (tags.get('oneway')=='yes')==oneway
            assert all(math.dist(net.nodes[n],axes[ref].coords[k])<.01 for n,k in [(nodes[0],0),(nodes[-1],-1)])
            if stops:
                assert stops[-1]==nodes[0]
            else:
                stops.append(nodes[0])
            stops.append(nodes[-1])
        for reverse in range(1 if oneway else 2):
            # Constrain the check to each named public way through the join.
            nodes=[net.ways[before[0]][1][-2],*stops[1:-1],net.ways[after[-1]][1][1]]
            trace,_=net.trace(nodes[::-1] if reverse else nodes)
            assert trace['ways']==(ids[::-1] if reverse else ids)
            checks[str(deck)+('Return' if reverse else '')]=trace
        a,b=axes[deck].coords
        axis=[round((v-u)/math.dist(a,b),8) for u,v in zip(a,b)]
        # Grade each chain continuously for 540 m, including the short
        # connectors. Split only the remaining long outer way for streaming.
        for side,chain,level in [(0,before,first),(1,after,last)]:
            edges=defaultdict(list)
            runs={}
            left=540
            for ref in chain if side else reversed(chain):
                line=axes[ref]
                assert left>0
                if line.length>left:
                    stop=left if side else line.length-left
                    rest=substring(line,stop,line.length) if side else substring(line,0,stop)
                    split_tail(rest,ref,width,tails)
                    line=substring(line,0,stop) if side else substring(line,stop,line.length)
                left-=line.length
                pts=list(line.segmentize(5).coords)
                runs[ref]=pts
                for p,q in zip(pts,pts[1:]):
                    delta=.06*math.dist(p,q)
                    edges[p].append((q,delta))
                    edges[q].append((p,delta))
            targets={p:float(raw(*p))+.76 for p in edges}
            for _ in range(8):
                targets={p:.5*(targets[p]+sum(targets[q] for q,_ in adj)/len(adj)) for p,adj in edges.items()}
            tie=(a,b)[side]
            fixed={p:level for p in edges if math.dist(p,tie)<8}
            assert tie in fixed
            targets.update(fixed)
            lower=envelope(edges,{p:-v for p,v in targets.items()})
            heights=envelope(edges,{p:fixed.get(p,-v) for p,v in lower.items()})
            for ref,pts in runs.items():
                way=dict(id=ref,width=width,oneway=oneway,whiteEdges=True,lanes=2,
                         points=[[round(x,3),round(heights[x,z],3),round(z,3)] for x,z in pts])
                if tie in pts:
                    way.update(deckAtStart=bool(side),deckAxis=axis,deckWidth=width)
                ways.append(way)
        if deck==147076695:
            # A generic road span. Keep this distinct from the two
            # authored landmarks, and use the mapped two-way axis.
            pts=axes[deck].segmentize(5)
            ways.append(dict(id=deck,width=width,oneway=False,lanes=2,bridge=True,
                points=[[round(x,3),round(first+(last-first)*t+1.2*t*(1-t),3),round(z,3)]
                        for k,(x,z) in enumerate(pts.coords) for t in [k/(len(pts.coords)-1)]]))
    walks=[]
    for ref,i,level in [(WALK[0],0,12.14),(WALK[2],1,13.14)]:
        pts=list(axes[ref].coords)
        assert pts[1-i]==axes[WALK[1]].coords[i]
        road=next(w for w in ways if w['id']==(1454375271,1454375270)[i])
        assert pts[i]==tuple(road['points'][0 if not i else -1][::2])
        # Preserve the complete footway trace but stop the concrete at
        # the shoulder. Its mapped node is on the carriageway centre.
        walks.append(dict(id=ref,points=pts,deckAtStart=bool(i),top=level,
                          road=road['id'],axis=[road['points'][k][::2] for k in [0,-1]]))
    return ways,checks,tails,walks



def highlands(meta):
    """Adjust only 50 m vertices around steep mapped road samples.

    A directional derivative is linear in the three heights of its
    terrain triangle. Project onto grade limits in both directions
    and share corrected vertices across roads and tile boundaries.
    """
    raw=terrain()
    values={}
    constraints=[]
    anchors=unary_union([Point(x,z).buffer(480) for x,z,_ in WINDOWS[3:]])
    selected=[]
    for tile in meta['tiles']:
        for ref,width,bridge,pts in json.loads((OUT/tile['file']).read_text())['roads']:
            if bridge or width<4:
                continue
            line=LineString(pts)
            if not line.intersects(anchors):
                continue
            selected.append(ref)
            for (x,z),(u,v) in zip(pts,pts[1:]):
                length=math.hypot(u-x,v-z)
                if length<.01:
                    continue
                dx,dz=(u-x)/length,(v-z)/length
                # Split on both axes and the NE-SW diagonal to include
                # even short crossings of steep facets.
                cuts={0,1}
                for a,b in [(x,u),(z,v),(x+z,u+v)]:
                    for k in range(math.floor(min(a,b)/50)+1,math.ceil(max(a,b)/50)):
                        cuts.add((k*50-a)/(b-a))
                last=None
                for end in sorted(cuts):
                    if last is None:
                        last=end
                        continue
                    t=(last+end)/2
                    last=end
                    a,b=x+t*(u-x),z+t*(v-z)
                    if not anchors.intersects(Point(a,b)):
                        continue
                    i,j=math.floor(a/50)*50,math.floor(b/50)*50
                    ne,sw=(i+50,j),(i,j+50)
                    if a-i+b-j<50:
                        row={(i,j):-dx-dz,ne:dx,sw:dz}
                    else:
                        row={(i+50,j+50):dx+dz,ne:-dz,sw:-dx}
                    for p in row:
                        if p not in values:
                            values[p]=float(raw(*p))
                    constraints.append(row)
    # Limit changes to eight metres per source vertex. Keep the
    # residual steep grades when these two limits conflict.
    original=values.copy()
    for _ in range(40):
        moved=False
        for row in constraints:
            change=sum(values[p]*w for p,w in row.items())
            if abs(change)>10:
                shift=(change-math.copysign(9.95,change))/sum(w*w for w in row.values())
                for p,w in row.items():
                    values[p]=min(original[p]+8,max(original[p]-8,values[p]-shift*w))
                moved=True
        if not moved:
            break
    anchors=[[x,z,round(y,3),1,2] for (x,z),y in values.items() if abs(y-raw(x,z))>.0005]
    print('Grade adjustment',len(selected),'pieces',len(set(selected)),'ways',len(anchors),'vertices',
          'max shift',round(max(abs(y-raw(x,z)) for x,z,y,*_ in anchors),2))
    return dict(ways=sorted(set(selected)),anchors=anchors)


if __name__=='__main__':
    if Path('.cache/PAUSE').exists():
        raise SystemExit('Paused')
    meta=json.loads((OUT/'manifest.json').read_text())
    assert hashlib.sha256(PBF.read_bytes()).hexdigest()==meta['sha256']
    ways,checks,tails,walks=build(meta)
    print('Directed checks',[(k,v['lengthM']) for k,v in checks.items()],flush=True)
    rivers=streams()
    if not CACHE.exists():
        extract(FRAME,CACHE)
    banks=FRAME
    for stream in rivers.values():
        banks=banks.difference(LineString(stream['points']).buffer(stream['width']/2+4))
    wood=sample_woods(ways,banks,CACHE,(5,-15,17,-6),tree_cover(FRAME))
    folder=OUT.parent/'pacora'
    folder.mkdir(exist_ok=True)
    for key,trees in wood['tiles'].items():
        (folder/(key+'.json')).write_text(json.dumps(trees,separators=(',',':'))+'\n')
    wood['tiles']={k:len(v) for k,v in wood['tiles'].items()}
    print('Trees',sum(wood['tiles'].values()),wood['tiles'])
    data=dict(slopes=highlands(meta),cover=SOURCE,streams=rivers,source={k:meta[k] for k in ('timestamp','sha256','license','datedSource')},
              ways=ways,checks=checks,walks=walks,tails=tails,wood=wood,waterLevels=water_levels(meta,[(26678,-14566,7,410)]))
    (OUT.parent/'pacora.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
