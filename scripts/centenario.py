"""Render full public ways from the independent directed corridor checks."""
import json
import math
from collections import defaultdict
from heapq import heappush,heappop
import numpy as np
from shapely import LineString,STRtree

from city import OUT,WIDTH
from routes import Network,corridor
from woodland import plant,extract,CACHE

SPAN={147612784,147612785}
BORES={1329174229,1329174232}
# Finish both La Paz decks, the opposite Alfaro carriageway and interchange
# links even where the traced turn uses only part of a way.
NEIGHBORS={147613381,620977821,805627429,1264540516,620964324,559521689,
            160389932,1227045728,88392907,147613388,677122678,147613393,1528018131}
FILE=OUT.parent/'centenario.json'


def terrain():
    folder=OUT.parent/'relief'
    meta=json.loads((folder/'grid.json').read_text())
    west,north=meta['bounds'][:2]
    grid=np.fromfile(folder/'heights.bin',dtype='<u2').reshape(-1,meta['columns'])/10
    def sample(x,z):
        u,v=(x-west)/50,(z-north)/50
        i,j=int(u),int(v)
        a,b=u-i,v-j
        if a+b<1:
            return grid[j,i]*(1-a-b)+grid[j,i+1]*a+grid[j+1,i]*b
        return grid[j+1,i+1]*(a+b-1)+grid[j+1,i]*(1-a)+grid[j,i+1]*(1-b)
    return sample


def envelope(edges,values):
    # Shortest vertical envelopes on the road graph. Shared nodes stay
    # coincident and a grade change propagates across every way boundary.
    queue=[]
    for p,y in values.items():
        heappush(queue,(y,p))
    while queue:
        y,p=heappop(queue)
        if y!=values[p]:
            continue
        for q,c in edges[p]:
            if values[q]>y+c:
                values[q]=y+c
                heappush(queue,(y+c,q))
    return values


def generate(net,trips):
    east=set(trips['east'][0]['ways'])
    ids=set.union(NEIGHBORS,*(set(v[0]['ways']) for v in trips.values()))
    all_named={w for w,(t,n) in net.ways.items() if t.get('name')=='Vía Centenario'
               and t['highway'] in ('motorway','trunk')}
    assert all_named<=ids
    raw=terrain()
    roads=[]
    graph=defaultdict(list)
    target,fix={},{}
    for ref in sorted(ids):
        t,nodes=net.ways[ref]
        if ref in SPAN:
            for n in (nodes[0],nodes[-1]):
                fix[net.nodes[n]]=104.
            continue
        kind=t['highway']
        one=t.get('oneway')=='yes' or t.get('junction')=='roundabout'
        count=t.get('lanes','')
        lanes=int(count) if count.isdigit() else (1 if one and kind.endswith('_link') else 2)
        if not one:
            lanes=max(2,lanes)
        width=round(3.45*lanes+ (3 if kind=='motorway' else 1.1),2)
        if kind in ('residential','tertiary','unclassified') or kind.endswith('_link'):
            width=min(width,WIDTH.get(kind,6))
        if kind=='trunk':
            width=min(width,10.6)
        # Closely spaced opposite carriageways leave little room for
        # shoulders. Retain every source axis and narrow the estimated strips.
        if ref in (147613378,621256759):
            width=10.35
        if ref in (147613381,620977821):
            width=5.85
        if ref in (147613382,147613383,563650048):
            width=6.75
        bridge=t.get('bridge','no')!='no'
        tunnel=ref in BORES
        section=[]
        for a,b in zip(nodes,nodes[1:]):
            p,q=net.nodes[a],net.nodes[b]
            d=math.dist(p,q)
            steps=math.ceil(d/9)
            for i in range(steps):
                section.append(p if i==0 else tuple(u+(v-u)*i/steps for u,v in zip(p,q)))
        section.append(net.nodes[nodes[-1]])
        for p,q in zip(section,section[1:]):
            limit=.065 if kind in ('motorway','trunk') else .095
            dy=math.dist(p,q)*limit
            graph[p].append((q,dy))
            graph[q].append((p,dy))
        for p in section:
            x,z=p
            base=raw(x,z)
            y=base+.64
            if bridge:
                y=base+6.7
            if tunnel:
                fix[p]=110.
            # Main La Paz ramps rise above the two surface carriageways.
            if ref in (147613383,147613382,563650048):
                fix[p]=55.4
            if ref in (147613381,620977821):
                y=55.4-7*math.dist(p,section[0 if ref==147613381 else -1])/140
            if ref in (82586159,160390030):
                fix[p]=92.5 if ref==82586159 else 133.4
            target[p]=max(target.get(p,-math.inf),y)
        forest=kind=='motorway' and not bridge and not tunnel and t.get('name')=='Vía Centenario' and all(-15000<x<-2250 and z<0 for x,z in section)
        roads.append(dict(id=ref,name=t.get('name',''),width=width,lanes=lanes,
                          bridge=bridge,tunnel=tunnel,oneway=one,median=forest,lights=forest and ref in east,
                          nodes=[nodes[0],nodes[-1]],points=section))
    # Smooth noisy surface samples along connected roads before applying
    # minimum bridge elevations. Fixed ties are imposed in both directions.
    h=target.copy()
    for _ in range(14):
        h={p:.5*h[p]+.5*sum(h[q] for q,d in adjacent)/len(adjacent) for p,adjacent in graph.items()}
    for r in roads:
        if r['bridge']:
            for p in r['points']:
                h[p]=max(h[p],target[p])
    # A shared OSM node is a point but the paved forks overlap for
    # several metres. Fit a common grade through the entire overlap
    # before propagating the slope envelope into the approaches.
    junctions=[
        (1026865106,48.4,22,{1379424163,1528018131,1336586039}),
        (12109127383,122.15,14,{1262381483,1307596069}),
        (1608197340,55.4,43,{147613381}),
        (1608197340,55.4,20,{147613393}),
        (1608197406,53.5,32,{88392907,147613379,1294848082}),
        (1026865186,48.65,18,{621247286,677122678,620964324}),
        (1608197373,55.4,36,{147613388,147613383}),
        (1608197346,55.4,36,{1264540514,620977821,147613382}),
        (1608197405,53.8,38,{620964492,42936329,621247512}),
        (1724368458,108.8,12,{160389941,623840496}),
        (1724368658,125.15,12,{623840496,280325207,623840533}),
        (1724367936,143.4,12,{193107181,623840531})]
    for node,y,radius,members in junctions:
        for road in roads:
            if road['id'] in members:
                for p in road['points']:
                    if math.dist(p,net.nodes[node])<=radius:
                        fix[p]=y
    # Flatten only the incoming side of the merge, leaving the full
    # remaining 33 m for the approach to the eastbound tunnel.
    merge=net.nodes[1724367811]
    for road in roads:
        if road['id'] in (160390028,1262628878):
            for p in road['points']:
                if p[0]<=merge[0] and math.dist(p,merge)<33:
                    fix[p]=112.
    h.update(fix)
    raised=envelope(graph,{p:-v for p,v in h.items()})
    grades=envelope(graph,{p:fix.get(p,-v) for p,v in raised.items()})
    for p,y in fix.items():
        assert abs(grades[p]-y)<.001,(p,y,grades[p])
    for r in roads:
        r['points']=[[round(x,3),round(grades[x,z],3),round(z,3)] for x,z in r['points']]
    return roads


def verge_obstacles(roads):
    # Only retain the short sections of non-replaced roads relevant to
    # verge clearance. Ownership can be several tiles away from the junction.
    ids={r['id'] for r in roads}
    tree=STRtree([LineString([(x,z) for x,y,z in w['points']]) for w in roads if w['median']])
    result=[]
    for tile in sorted(OUT.glob('*_*.json')):
        for ref,width,_,points in json.loads(tile.read_text())['roads']:
            if ref in ids or ref in SPAN:
                continue
            g=LineString(points)
            if not tree.query(g,predicate='dwithin',distance=24).size:
                continue
            for a,b in zip(points,points[1:]):
                if tree.query(LineString([a,b]),predicate='dwithin',distance=24).size:
                    result.append([ref,width,a,b])
    return result


def main():
    net=Network()
    trips=corridor(net)
    routes=json.load(open('routes.json'))
    assert routes['centenario']=={k:v[0] for k,v in trips.items()}
    roads=generate(net,trips)
    print('Full road ways',len(roads),sum(len(w['points']) for w in roads),flush=True)
    # Keep ordered route geometry for chainage-based inspection in both directions.
    paths={}
    way_ids={}
    for key,(_,edges) in trips.items():
        pts=[(edges[0][0],0)]+[(b,d) for a,b,w,d in edges]
        way_ids[key]=[w for a,b,w,d in edges]
        paths[key]=[[round(v,2) for v in (*net.nodes[n],d)] for n,d in pts]
    if not CACHE.exists():
        extract()
    forest=plant(roads)
    FILE.write_text(json.dumps(dict(source=routes['source'],ways=roads,paths=paths,wayIds=way_ids,forest=forest,obstacles=verge_obstacles(roads)),
                               ensure_ascii=False,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
