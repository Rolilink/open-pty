"""Directed motorway continuity, two detailed sections and the Río Abajo outlet."""
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import osmium as osm
from shapely import LineString, Point, Polygon, box, unary_union
from shapely.ops import substring

from centenario import terrain, envelope
from city import PBF, OUT, xy, rings, polygons, SIZE
from routes import public
from woodland import CACHE,extract as extract_areas,sample_woods

NORTH='Corredor Norte'
SOUTH='Corredor Sur'
ENDS={
    'norteOut':(NORTH,496174939,3905570498),
    'norteBack':(NORTH,3905570498,1895031102),
    'surOut':(SOUTH,290300933,324030611),
    'surBack':(SOUTH,324028344,5393062376)}
DETAIL={'norteOut':(621249880,1124435157),'norteBack':(1124435158,674564058),
        'surOut':(890560340,1124474923),'surBack':(1124474924,890560341)}
WATER={81983807,1478721556,1478721557}
MARINE={26488019,26488153}
LOOPS={29418403,82930617}


def extract():
    ways={}
    nodes={}
    for w in osm.FileProcessor(PBF).with_locations().with_filter(osm.filter.KeyFilter('highway','waterway','wetland')):
        if not w.is_way():
            continue
        if w.id not in WATER|LOOPS:
            if w.tags.get('highway')!='motorway' or w.tags.get('name') not in (NORTH,SOUTH):
                continue
            if not -79.60<w.nodes[0].lon<-79.34 or not 8.94<w.nodes[0].lat<9.13:
                continue
        if w.id not in WATER:
            assert public(w.tags) and w.tags.get('oneway')=='yes',w.id
        ways[w.id]=(dict(w.tags),[n.ref for n in w.nodes])
        nodes.update((n.ref,xy(n.lon,n.lat)) for n in w.nodes)
    return ways,nodes


def trace(ways,nodes):
    # Walk the named axes only. At the east end of Norte both halves
    # meet at a common node. Do not take a ramp or route around the loop.
    chains={}
    detail=set(LOOPS)
    seen=set()
    for label,(name,start,end) in ENDS.items():
        outgoing=defaultdict(list)
        for i,(tags,ns) in ways.items():
            if tags.get('name')==name:
                outgoing[ns[0]].append(i)
        at=start
        ids=[]
        metres=0
        tiles=set()
        while at!=end:
            assert len(outgoing[at])==1,(name,at,outgoing[at])
            ref=outgoing[at][0]
            assert ref not in seen,ref
            seen.add(ref)
            ids.append(ref)
            ns=ways[ref][1]
            line=LineString([nodes[n] for n in ns])
            metres+=line.length
            a,b,c,d=line.bounds
            for x in range(math.floor(a/SIZE),math.floor(c/SIZE)+1):
                for z in range(math.floor(b/SIZE),math.floor(d/SIZE)+1):
                    if line.intersects(box(x*SIZE,z*SIZE,(x+1)*SIZE,(z+1)*SIZE)):
                        tiles.add(f'{x}_{z}')
            at=ns[-1]
        first,last=DETAIL[label]
        section=ids[ids.index(first):ids.index(last)+1]
        detail.update(section)
        length=sum(LineString([nodes[n] for n in ways[i][1]]).length for i in section)
        chains[label]=dict(name=name,nodes=[start,end],ways=ids,metres=round(metres,2),
                           tiles=sorted(tiles),detail=section,detailMetres=round(length,2),
                           tunnels=[i for i in ids if ways[i][0].get('tunnel')=='yes'])
    assert seen==set(ways)-WATER-LOOPS
    return chains,detail


def profiles(ways,nodes,detail):
    raw=terrain()
    graph=defaultdict(list)
    fixed={}
    aim={}
    roads=[]
    # Estimated pavement heights above sea datum in metres. Paired
    # abutments share a level, independent of noisy 50 m surface samples.
    decks={29418704:59.5,29418716:59.5,29408034:15.8,29408038:15.8,
           29408113:8.,29408114:8.,29408469:8.,29409365:8.,
           890560339:8.,890560342:8.,890562304:8.,890564327:8.}
    for ref in sorted(detail):
        t,ns=ways[ref]
        bridge=t.get('bridge')=='yes'
        assert bridge==(ref in decks or ref in MARINE)
        pts=[]
        for i,j in zip(ns,ns[1:]):
            a,b=nodes[i],nodes[j]
            steps=math.ceil(math.dist(a,b)/8)
            for k in range(steps):
                pts.append(a if not k else tuple(u+(v-u)*k/steps for u,v in zip(a,b)))
        pts.append(nodes[ns[-1]])
        line=LineString(pts)
        s=0
        for k,p in enumerate(pts):
            if k:
                prev=pts[k-1]
                d=math.dist(prev,p)
                s+=d
                graph[p].append((prev,d*.065))
                graph[prev].append((p,d*.065))
            aim[p]=raw(*p)+.65
            if ref in MARINE:
                fixed[p]=8+3.5*math.sin(math.pi*s/line.length)**2
            if ref in decks:
                fixed[p]=decks[ref]
            if ref in LOOPS and math.dist(p,(-1402,-7640))<36:
                fixed[p]=51.5
            if ref in (82930617,1124435157) and math.dist(p,nodes[324228274])<34:
                fixed[p]=53.9
            if ref in (29418403,1124435157) and s<46:
                fixed[p]=59.5
        width=5.2 if ref in LOOPS else 9.8
        roads.append(dict(id=ref,bridge=bridge,lanes=1 if ref in LOOPS else 2,
                          width=width,nodes=[ns[0],ns[-1]],points=pts))
    # Smooth along each chain. Propagate fixed grades across shared nodes
    # without snapping spatially close roads on opposite levels together.
    h=aim
    for _ in range(12):
        h={p:.5*h[p]+.5*sum(h[q] for q,_ in edges)/len(edges) for p,edges in graph.items()}
    h.update(fixed)
    raised=envelope(graph,{p:-y for p,y in h.items()})
    y=envelope(graph,{p:fixed.get(p,-v) for p,v in raised.items()})
    for p,v in fixed.items():
        assert abs(y[p]-v)<.001,(p,y[p],v)
    for w in roads:
        w['points']=[[round(x,3),round(y[x,z],3),round(z,3)] for x,z in w['points']]
    return roads


def outlet(ways,nodes):
    def points(ref):
        return [nodes[n] for n in ways[ref][1]]
    # The lower river is mapped as a centreline. Width is estimated.
    # Keep the original tidal flats and coastline independent of that estimate.
    river=LineString(points(81983807))
    lower=substring(river,river.length-1400,river.length)
    obstacles=[]
    tiles={}
    for t in json.loads((OUT/'manifest.json').read_text())['tiles']:
        x,z=t['x']*SIZE,t['z']*SIZE
        cell=box(x,z,x+SIZE,z+SIZE)
        if cell.distance(lower)<20:
            tiles[t['file'][:-5]]=cell
        data=json.loads((OUT/t['file']).read_text())
        for _,_,_,r in data['buildings']:
            g=Polygon(r[0],r[1:])
            if g.distance(lower)<22:
                obstacles.append(g.buffer(1))
        for _,width,bridge,line in data['roads']:
            if not bridge and LineString(line).distance(lower)<24:
                obstacles.append(LineString(line).buffer(width/2+.5))
    channel=lower.buffer(7,cap_style='flat').union(
        substring(lower,900,1400).buffer(11,cap_style='flat'))
    channel=channel.difference(unary_union(obstacles))
    assert channel.geom_type=='Polygon'
    surfaces={}
    for key,cell in tiles.items():
        cuts=[rings(g) for g in polygons(cell.intersection(channel))]
        if cuts:
            surfaces[key]=cuts
    flats=[]
    for ref in [1478721556,1478721557]:
        flat=Polygon(points(ref))
        assert flat.is_valid and not flat.intersects(channel)
        flats.append(dict(id=ref,rings=rings(flat)))
    return dict(id=81983807,tiles=surfaces,flats=flats)


def main():
    meta=json.loads((OUT/'manifest.json').read_text())
    assert hashlib.sha256(PBF.read_bytes()).hexdigest()==meta['sha256']
    ways,nodes=extract()
    routes,detail=trace(ways,nodes)
    for label,r in routes.items():
        print(label,len(r['ways']),r['metres'],len(r['tiles']),r['tunnels'],flush=True)
    source={k:meta[k] for k in ('timestamp','sha256','license','datedSource')}
    data=dict(source=source,ways=profiles(ways,nodes,detail),outlet=outlet(ways,nodes))
    if not CACHE.exists():
        extract_areas()
    data['wood']=sample_woods(data['ways'],Point(-1402,-7640).buffer(325))
    print('Norte crowns',sum(map(len,data['wood']['tiles'].values())))
    print('Detailed roads',len(detail),'river tiles',list(data['outlet']['tiles']))
    Path('corredores.json').write_text(json.dumps(dict(source=source,routes=routes),
        indent=2,ensure_ascii=False)+'\n')
    (OUT.parent/'crossings.json').write_text(json.dumps(data,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
