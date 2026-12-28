"""Check OSM node connectivity on the two Canal corridors. No routing advice."""
from collections import defaultdict
from heapq import heappush, heappop
import json
import math
import osmium as osm
from city import PBF, xy, OUT

BRIDGES={147612377,863696429,147612784,147612785}
allowed={'yes','permissive','designated','public'}
graph=defaultdict(list)
sites={}
segments={}
tunnels=set()
for way in osm.FileProcessor(PBF).with_locations().with_filter(osm.filter.KeyFilter('highway')):
    if not way.is_way() or way.tags.get('highway').split('_')[0] not in {
        'trunk','motorway','primary','secondary','tertiary','residential','unclassified'}:
        continue
    if any(way.tags.get(k,'yes') not in allowed for k in ('access','vehicle','motor_vehicle','motorcar')):
        continue
    if way.tags.get("tunnel")=="yes":
        tunnels.add(way.id)
    first=way.nodes[0]
    if not -79.74<first.lon<-79.51 or not 8.89<first.lat<9.16:
        continue
    oneway=way.tags.get('oneway','yes' if way.tags['highway']=='motorway' or way.tags.get('junction')=='roundabout' else 'no')
    if way.id in BRIDGES:
        segments[way.id]=[way.nodes[0].ref,way.nodes[-1].ref]
    prev=None
    for n in way.nodes:
        sites[n.ref]=xy(n.lon,n.lat)
        if prev is not None:
            length=math.dist(sites[prev],sites[n.ref])
            if oneway!='-1':
                graph[prev].append((n.ref,way.id,length))
            if oneway not in ('yes','1','true'):
                graph[n.ref].append((prev,way.id,length))
        prev=n.ref


snaps=[]
def snap(lon,lat):
    p=xy(lon,lat)
    ref=min(graph,key=lambda n:math.dist(sites[n],p))
    print('Road sample',ref,round(math.dist(sites[ref],p)),'m from anchor')
    snaps.append(dict(node=ref,lon=lon,lat=lat,offsetM=round(math.dist(sites[ref],p),1)))
    return ref


def trace(start,end):
    queue=[(0,start)]
    cost={start:0}
    prev={}
    while queue:
        distance,n=heappop(queue)
        if n==end:
            break
        if distance>cost[n]:
            continue
        for v,way,length in graph[n]:
            if way in BRIDGES or distance+length>=cost.get(v,math.inf):
                continue
            cost[v]=distance+length
            prev[v]=(n,way)
            heappush(queue,(cost[v],v))
    assert end in cost,(start,end)
    path=[]
    n=end
    while n!=start:
        n,way=prev[n]
        if not path or way!=path[-1]:
            path.append(way)
    assert set(path)<=rendered|tunnels, set(path)-rendered-tunnels
    return dict(nodes=[start,end],lengthM=round(cost[end]),ways=path[::-1],underground=sorted(tunnels.intersection(path)))


rendered={row[0] for f in OUT.glob('*_*.json') for row in json.loads(f.read_text())['roads']}
assert BRIDGES<=rendered
east,south=segments[147612377]
west,join=segments[863696429]
assert join==south
ne,sw=segments[147612784]
sw2,ne2=segments[147612785]
town=snap(-79.6534,8.9515)
howard=snap(-79.598,8.931)
city=snap(-79.552,8.959)
outbound=snap(-79.6064417,9.0271295)
via=snap(-79.6064681,9.0272829)
paths={}
for label,u,v in [('Balboa',city,east),('Farfán to Arraiján',west,town),('Panamá Pacífico access',west,howard),
                    ('Centenario east',via,ne),('Centenario west',sw,town),
                    ('Town to Centenario',town,sw2),('East return',ne2,outbound),('Arraiján to Farfán',town,west),('East bank to Balboa',east,city)]:
    paths[label]=trace(u,v)
    print(label,paths[label]['lengthM'],'m',len(paths[label]['ways']),'ways')
print('Bridge endpoints',segments)
meta=json.loads((OUT/"manifest.json").read_text())
with open('routes.json','w') as f:
    json.dump(dict(source={k:meta[k] for k in ('timestamp','sha256','license','datedSource')},
                   scope='OSM connectivity only. No routing advice. Turn restrictions and live closures excluded.',
                   snaps=snaps,bridgeNodes=segments,approaches=paths),f,indent=2)
    f.write('\n')
