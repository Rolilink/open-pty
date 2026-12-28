"""Checkpoint 07. Directed access checks and schematic road elevations."""
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
import osmium as osm
from city import OUT,PBF,xy
from routes import Network
from centenario import terrain,envelope

TRACES={
    'donToAirport':[12285747820,1842072611],
    'airportToDon':[4852828569,10270682014],
    'surToAirport':[324028202,5343080252],
    'airportToSur':[4852828551,324028372],
    'donToDiciembre':[12285747820,324223148,1904520322],
    'diciembreToDon':[3906998740,10270682014],
}
# Visual extensions. Keep the rest of the motorway and both directions
# of the crossing even where a trace uses only part of a way.
EXTRA={29408929,493362389,493362396,493362384,824419413,522478428,
       1257967808,1257967806,389739602,534290932,387201934}
# Terminal access structures are separate from the public graph.
CURB={391300887:(11.03,16.97),885494030:(16.97,11.03),
      883757256:(11.03,14.71),824419411:(14.71,11.03)}
# Estimated paving profiles. The short river decks follow the road grade.
UPPER={387201931:27.6,387201932:27.6,29408994:23.,29408991:23.,
       485792834:19.5,493362384:19.5}

def pad(x,z):
    if math.hypot(x-10955.34,z+10297.77)<105:
        return 31.98
    if math.hypot(x-16388.94,z+14752.07)<118:
        return 24.72
    if math.hypot(x-14610.51,z+10848.44)<450 or math.hypot(x-14230,z+10250)<375:
        return 10.65


def profiles(net,ids):
    raw=terrain()
    graph=defaultdict(list)
    fixed={}
    aims={}
    roads=[]
    for ref in sorted(ids):
        tags,ns=net.ways[ref]
        assert tags.get('oneway')=='yes'
        points=[]
        for a,b in zip(ns,ns[1:]):
            p,q=net.nodes[a],net.nodes[b]
            steps=math.ceil(math.dist(p,q)/8)
            points.extend(p if k==0 else tuple(x+(y-x)*k/steps for x,y in zip(p,q)) for k in range(steps))
        points.append(net.nodes[ns[-1]])
        bridge=tags.get('bridge')=='yes'
        lanes=int(tags.get('lanes',1 if tags['highway'].endswith('_link') else 2))
        width={1:5.1,2:9.25,3:11.3}[lanes]
        if ref==387201934:
            width=7.5
        for k,p in enumerate(points):
            if k:
                q=points[k-1]
                rise=.065*math.dist(p,q)
                graph[p].append((q,rise))
                graph[q].append((p,rise))
            x,z=p
            aims[p]=raw(x,z)+.76
            h=pad(x,z)
            if h is not None:
                fixed[p]=h+.76
            if ref in UPPER:
                fixed[p]=UPPER[ref]
            if ref==387201934:
                fixed[p]=20
            if ref in (29408929,560058458,389739602,534290932) and math.hypot(x-12770,z+11003)<72:
                fixed[p]=15.4
            if ref in (1257967807,1257967809) and abs(z+9375)<95:
                fixed[p]=11.9
        roads.append(dict(id=ref,width=width,lanes=lanes,bridge=bridge,nodes=[ns[0],ns[-1]],points=points))
    for _ in range(10):
        aims={p:.5*aims[p]+.5*sum(aims[q] for q,d in edges)/len(edges) for p,edges in graph.items()}
    aims.update(fixed)
    upper=envelope(graph,{p:-h for p,h in aims.items()})
    levels=envelope(graph,{p:fixed.get(p,-h) for p,h in upper.items()})
    for p,h in fixed.items():
        assert abs(levels[p]-h)<.001,(p,h,levels[p])
    for w in roads:
        w['points']=[[round(x,3),round(levels[x,z],3),round(z,3)] for x,z in w['points']]
        if w['id'] in UPPER:
            w['piers']=[]
    return roads


def curbs():
    roads=[]
    for w in osm.FileProcessor(PBF).with_locations().with_filter(osm.filter.IdFilter(list(CURB))):
        if not w.is_way():
            continue
        assert w.tags.get('bridge')=='yes' and w.tags.get('highway')=='service'
        points=[xy(n.lon,n.lat) for n in w.nodes]
        start,end=CURB[w.id]
        lengths=[0]
        for a,b in zip(points,points[1:]):
            lengths.append(lengths[-1]+math.dist(a,b))
        pts=[[round(x,3),round(start+(end-start)*s/lengths[-1],3),round(z,3)]
             for (x,z),s in zip(points,lengths)]
        # Match the endpoint normals to the terminal cross sections.
        # Extend 3 cm under the sill to absorb survey rounding.
        t1=w.id in (391300887,885494030)
        angle=math.radians(61.08 if t1 else 60.4)
        dx,dz=math.cos(angle),-math.sin(angle)
        idx=-1 if end>start else 0
        sign=1 if idx==-1 else -1
        x,h,z=pts[idx]
        tie=[round(x-sign*dx*2.4,3),h,round(z-sign*dz*2.4,3)]
        pts.insert(-1 if idx==-1 else 1,tie)
        pts[idx]=[round(x+sign*dx*.03,3),h,round(z+sign*dz*.03,3)]
        roads.append(dict(id=w.id,width=10 if t1 else 11.2,
                          lanes=2,bridge=True,piers=[],nodes=[w.nodes[0].ref,w.nodes[-1].ref],points=pts))
    assert len(roads)==4
    return roads


def build(net):
    routes={}
    ids=set(EXTRA)
    for name,stops in TRACES.items():
        r,path=net.trace(stops)
        assert not r['underground']
        assert all(a not in net.blocked and b not in net.blocked for a,b,_,_ in path)
        routes[name]=dict(**r,via=stops[1:-1],edges=len(path))
        print(name,r['lengthM'],len(path),len(r['ways']))
        ids.update(r['ways'])
    return routes,profiles(net,ids)


if __name__=='__main__':
    meta=json.loads((OUT/'manifest.json').read_text())
    assert hashlib.sha256(PBF.read_bytes()).hexdigest()==meta['sha256']
    source={k:meta[k] for k in ('timestamp','sha256','license','datedSource')}
    routes,roads=build(Network((-79.45,9.02,-79.32,9.13)))
    print(len(roads),'road ways plus four curb ramps')
    Path('east.json').write_text(json.dumps(dict(source=source,routes=routes),
                    indent=2,ensure_ascii=False)+'\n')
    (OUT.parent/'east.json').write_text(json.dumps(dict(source=source,ways=roads,curbs=curbs()),
                    ensure_ascii=False,separators=(',',':'))+'\n')
