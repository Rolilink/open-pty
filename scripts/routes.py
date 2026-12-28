"""Directed checks for the two Canal crossings. No navigation advice."""
from collections import defaultdict
from heapq import heappush, heappop
import json
import math
import osmium as osm
from city import PBF, xy, OUT

BRIDGES={147612377,863696429,147612784,147612785}
ACCESS=('access','vehicle','motor_vehicle','motorcar')
TOWN=2036257802


def public(t):
    # Do not treat loading, destination-only, restricted or conditional
    # permissions as general public access. Exclude reversible lanes.
    return (all(t.get(k,'yes') in ('yes','public','permissive','designated') for k in ACCESS)
            and not any(t.get(k+':conditional') for k in ACCESS)
            and t.get('oneway') not in ('reversible','alternating') and not t.get('oneway:conditional')
            and t.get('service') not in ('driveway','loading_dock','parking_aisle','emergency_access'))


class Network:
    def __init__(self,bounds=(-79.74,8.89,-79.51,9.16)):
        west,south,east,north=bounds
        self.edges=defaultdict(list)
        self.nodes={}
        self.ways={}
        self.blocked=set()
        self.rules=defaultdict(list)
        self.vias=defaultdict(list)
        self.prefixes=set()
        for w in osm.FileProcessor(PBF).with_locations().with_filter(osm.filter.KeyFilter(
                'highway','barrier','access','vehicle','motor_vehicle','motorcar','restriction')):
            t=w.tags
            if w.is_relation():
                if t.get('type')!='restriction':
                    continue
                via=[m for m in w.members if m.role=='via']
                for a in (m.ref for m in w.members if m.role=='from'):
                    targets={m.ref for m in w.members if m.role=='to'}
                    if len(via)==1 and via[0].type=='n':
                        self.rules[via[0].ref,a].append((w.id,t['restriction'],targets))
                    elif via:
                        seq=(a,*(m.ref for m in via))
                        self.vias[seq].append((w.id,t['restriction'],targets))
                        self.prefixes.update(seq[:i] for i in range(1,len(seq)+1))
            elif w.is_node():
                if not public(t) or t.get('barrier','no') not in ('no','toll_booth','entrance','cattle_grid'):
                    self.blocked.add(w.id)
            elif w.is_way():
                kind=t.get('highway','')
                if kind.split('_')[0] not in {'trunk','motorway','primary','secondary','tertiary','residential','unclassified'}:
                    continue
                first=w.nodes[0]
                if not west<first.lon<east or not south<first.lat<north or not public(t):
                    continue
                oneway=t.get('oneway','yes' if kind=='motorway' or t.get('junction')=='roundabout' else 'no')
                nodes=[n.ref for n in w.nodes]
                self.ways[w.id]=(dict(t),nodes)
                for n in w.nodes:
                    self.nodes[n.ref]=xy(n.lon,n.lat)
                for a,b in zip(nodes,nodes[1:]):
                    length=math.dist(self.nodes[a],self.nodes[b])
                    if oneway!='-1':
                        self.edges[a].append((b,w.id,length))
                    if oneway not in ('yes','1','true'):
                        self.edges[b].append((a,w.id,length))

    def trace(self,stops,bridges=()):
        # Preserve the incoming way at every waypoint, including the ramps.
        start=(stops[0],0,1,())
        cost={start:0}
        prev={}
        queue=[(0,start)]
        while queue:
            distance,key=heappop(queue)
            n,arrival,i,history=key
            if i==len(stops):
                break
            if distance>cost[key]:
                continue
            for v,way,length in self.edges[n]:
                if v in self.blocked or way in BRIDGES and way not in bridges:
                    continue
                if any((way in targets)!=kind.startswith('only_')
                       for _,kind,targets in self.rules.get((n,arrival),())):
                    continue
                trail=history
                if way!=arrival:
                    if any((way in targets)!=kind.startswith('only_')
                           for _,kind,targets in self.vias.get(history,())):
                        continue
                    trail=history+(way,)
                    while trail and trail not in self.prefixes:
                        trail=trail[1:]
                step=(v,way,i+(v==stops[i]),trail)
                if distance+length<cost.get(step,math.inf):
                    cost[step]=distance+length
                    prev[step]=key
                    heappush(queue,(cost[step],step))
        else:
            raise ValueError(('unreachable',stops))
        path=[]
        while key!=start:
            path.append((prev[key][0],key[0],key[1],cost[key]))
            key=prev[key]
        path.reverse()
        ids=[]
        restrictions=[]
        for a,b,way,d in path:
            if ids:
                restrictions.extend(r[0] for r in self.rules.get((a,ids[-1]),()))
            if not ids or ids[-1]!=way:
                ids.append(way)
        assert len({b for _,b,_,_ in path})==len(path),'route loop'
        return dict(nodes=[stops[0],stops[-1]],lengthM=round(path[-1][-1],2),ways=ids,
                    underground=sorted(w for w in ids if self.ways[w][0].get('tunnel')=='yes'),
                    restrictions=restrictions),path


def corridor(net):
    # Lock the direction-specific merge and mainline. A length-only search
    # otherwise exits early onto w366354632 and the gated Vía Huile route.
    out=[TOWN,11729102636,1724367811,1608176382,247113630,1608197405]
    back=[1608197406,496175177,1608176384,11729102645,1608212029,1608212007,TOWN]
    return {
        'east':net.trace(out+[1608197388,1608197340],[147612785]),
        'west':net.trace([1608197375,1608197391]+back,[147612784]),
        'toAlfaro':net.trace(out+[537831981,12010029030],[147612785]),
        'fromAlfaro':net.trace([324297996,324297998,1608197343,1608197346,1608197375]+back,[147612784])
    }


def main():
    net=Network()
    trips=corridor(net)
    rendered={row[0] for f in OUT.glob('*_*.json') for row in json.loads(f.read_text())['roads']}
    segments={w:[net.ways[w][1][i] for i in (0,-1)] for w in sorted(BRIDGES)}
    east,south=segments[147612377]
    west,join=segments[863696429]
    assert join==south
    ne,sw=segments[147612784]
    sw2,ne2=segments[147612785]
    city,howard=772372465,3023747691
    paths={}
    for name,a,b in [('Balboa',city,east),('Farfán to Arraiján',west,TOWN),
                     ('Panamá Pacífico access',west,howard),('Centenario east',1608197375,ne),
                     ('Centenario west',sw,TOWN),('Town to Centenario',TOWN,sw2),
                     ('East return',ne2,1608197340),('Arraiján to Farfán',TOWN,west),('East bank to Balboa',east,city)]:
        stops=[a,b]
        if name=='Centenario west':
            stops=[sw,11729102645,1608212029,1608212007,TOWN]
        paths[name]=net.trace(stops)[0]
    for name,(summary,edges) in trips.items():
        print(name,summary['lengthM'],len(summary['ways']),summary['underground'],summary['restrictions'])
    for path in [*paths.values(),*(p for p,_ in trips.values())]:
        assert not set(path['ways'])-rendered-set(path['underground'])
    meta=json.loads((OUT/'manifest.json').read_text())
    data=dict(source={k:meta[k] for k in ('timestamp','sha256','license','datedSource')},
              scope='Directed OSM geometry checks only. Static access and node turn tags, no live conditions.',
              bridgeNodes=segments,approaches=paths,centenario={k:v[0] for k,v in trips.items()})
    with open('routes.json','w') as f:
        json.dump(data,f,indent=2,ensure_ascii=False)
        f.write('\n')


if __name__=='__main__':
    main()
