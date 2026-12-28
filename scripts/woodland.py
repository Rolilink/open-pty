"""Sample confirmed OSM woods in selected corridors with explicit exclusion buffers."""
from pathlib import Path
from collections import defaultdict
import json
import hashlib
import math
import random
import osmium as osm
from shapely import (LineString, Point, Polygon, STRtree, box, from_wkb, prepare,
                     unary_union, contains_xy)
from city import xy, OUT, PBF, SIZE, polygons, rings

FRAME=box(-17000,-9500,0,2900)
CACHE=Path('.cache/centenario-areas.json')


def extract(frame=FRAME, cache=CACHE):
    # Temporary normalized coordinates permit repeatable clearance checks
    # without caching the rest of the country's land use.
    factory=osm.geom.WKBFactory()
    xmin,zmin,xmax,zmax=frame.bounds
    rows=[]
    for a in osm.FileProcessor(PBF).with_locations().with_areas():
        if not a.is_area():
            continue
        t=a.tags
        if t.get('landuse') in {'residential','industrial','retail','commercial','construction',
                'farmland','military','quarry','landfill','railway','cemetery','farmyard','orchard',
                'allotments','plant_nursery','meadow','grass','recreation_ground'} or any(
                k in t for k in ('aeroway','amenity','building','building:part','leisure',
                                 'parking','man_made','power','highway','water','waterway')) or (
                t.get('natural') in {'water','wetland','mud','bare_rock','beach'}):
            kind='clear'
        elif t.get('natural')=='wood' or t.get('landuse')=='forest':
            kind='wood'
        else:
            continue
        if not a.num_rings()[0]:
            continue
        for p in from_wkb(factory.create_multipolygon(a)).geoms:
            w,s,e,n=p.bounds
            if xy(w,n)[0]>xmax or xy(e,s)[0]<xmin or xy(w,n)[1]>zmax or xy(e,s)[1]<zmin:
                continue
            g=Polygon([xy(*v) for v in p.exterior.coords],[[xy(*v) for v in r.coords] for r in p.interiors])
            if not g.is_valid:
                g=g.buffer(0)
            if g.intersects(frame):
                ref=('w' if a.from_way() else 'r')+str(a.orig_id())
                rows.append([kind,ref,g.intersection(frame).wkb_hex])
    cache.write_text(json.dumps([hashlib.sha256(PBF.read_bytes()).hexdigest(),rows]))
    print('OSM forest and wood parts',sum(k=='wood' for k,r,g in rows),'exclusions',sum(k=='clear' for k,r,g in rows))



def sample_woods(ways,corridor,cache=CACHE,grid=None,additional=None):
    sha,rows=json.loads(cache.read_text())
    assert sha==hashlib.sha256(PBF.read_bytes()).hexdigest()
    wood,clear=[],[]
    for kind,ref,data in rows:
        g=from_wkb(data)
        if not g.intersects(corridor):
            continue
        if kind=='wood':
            wood.append((ref,g))
        else:
            clear.append(g)
    # Explicit trees never substitute for missing land cover. Inset every
    # allowed area by the largest crown plus a tolerance.
    allowed=unary_union([g for ref,g in wood]).intersection(corridor)
    if additional is not None:
        allowed=allowed.union(additional.intersection(corridor))
    land=[]
    meta=json.loads((OUT/'manifest.json').read_text())
    obstacles=[]
    # Long roads and buildings can cross several tiles beyond their owner.
    buffer=corridor.buffer(60)
    def nearby(g):
        return g.envelope.intersects(buffer)
    for t in meta['tiles']:
        x,z=t['x']*SIZE,t['z']*SIZE
        d=json.loads((OUT/t['file']).read_text())
        if box(x,z,x+SIZE,z+SIZE).intersects(buffer):
            for r in d['land']:
                land.append(Polygon(r[0],r[1:]))
        for r in d['water']+[b[3] for b in d['buildings']]:
            g=Polygon(r[0],r[1:])
            if nearby(g):
                obstacles.append(g.buffer(8,quad_segs=3))
        for ref,width,_,pts in d['roads']:
            g=LineString(pts)
            if nearby(g):
                obstacles.append(g.buffer(width/2+10,quad_segs=4))
    for w in ways:
        obstacles.append(LineString([(x,z) for x,y,z in w['points']]).buffer(w['width']/2+13,quad_segs=4))
    for items in json.loads((OUT.parent/'corridors.json').read_text()).values():
        for kind,ref,width,pts in items:
            g=LineString(pts) if width else Polygon(pts[0],pts[1:])
            if nearby(g):
                obstacles.append(g.buffer(width/2+9,quad_segs=4))
    mapped_land=unary_union(land)
    excluded=unary_union(clear)
    domain=allowed.intersection(mapped_land).difference(excluded).buffer(-6.1,quad_segs=4)
    # Model grassy shoulders only near mapped woodland on rural sections.
    # Clip to land and omit all development and other land use exclusions.
    strips=[LineString([(x,z) for x,y,z in w['points']]).buffer(47,quad_segs=4)
            for w in ways if w.get('median')]
    grass=unary_union(strips).intersection(allowed.buffer(65,quad_segs=4))
    grass=grass.intersection(mapped_land).difference(excluded).simplify(1.2)
    verges=defaultdict(list)
    for t in meta['tiles']:
        x,z=t['x']*SIZE,t['z']*SIZE
        cell=box(x,z,x+SIZE,z+SIZE)
        if grass.intersects(cell):
            for g in polygons(grass.intersection(cell)):
                verges[f"{t['x']}_{t['z']}"].append(rings(g))
    prepare(domain)
    index=STRtree(obstacles)
    rng=random.Random(260125)
    tiles=defaultdict(list)
    west,north,east,south=grid or (-9,-5,0,2)
    for i in range(west,east):
        for j in range(north,south):
            if not domain.intersects(box(i*SIZE,j*SIZE,(i+1)*SIZE,(j+1)*SIZE)):
                continue
            for a in range(0,SIZE,10):
                for b in range(0,SIZE,10):
                    x=i*SIZE+a+rng.randint(1,9)
                    z=j*SIZE+b+rng.randint(1,9)
                    if not contains_xy(domain,x,z) or index.query(Point(x,z),predicate='intersects').size:
                        continue
                    # Mixed-age clusters. Quantize to decimetres for compact tiles.
                    r=rng.randint(35,59)
                    h=round(r*2.7+rng.uniform(-14,17)+10*math.cos(x/62)*math.sin(z/80))
                    tiles[f'{i}_{j}'].append([x,z,r,h])
    return dict(verges=verges,sources=sorted(set(r for r,g in wood)),tiles=tiles)


def plant(ways):
    axes=[LineString([(x,z) for x,y,z in w['points']]) for w in ways
          if w['name']=='Vía Centenario']
    corridor=unary_union([g.buffer(235,quad_segs=4) for g in axes])
    sampled=sample_woods(ways,corridor)
    tiles=sampled['tiles']
    output=OUT.parent/'woodland'
    output.mkdir(exist_ok=True)
    for key,trees in tiles.items():
        (output/(key+'.json')).write_text(json.dumps(trees,separators=(',',':'))+'\n')
    print('Woodland',len(tiles),sum(map(len,tiles.values())),max(map(len,tiles.values())))
    return {**sampled,'tiles':{k:len(t) for k,t in tiles.items()}}


if __name__=='__main__':
    extract()
