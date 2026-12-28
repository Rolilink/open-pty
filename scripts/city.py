"""Build local metre tiles from the public Panama PBF, no network needed."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import osmium as osm
from download import BASE, SHA256, SNAPSHOT
from shapely import box, from_wkb, get_parts, LineString, Polygon, STRtree
from shapely.ops import polygonize, unary_union

PBF = Path('.cache/panama-latest.osm.pbf')
OUT = Path('public/city')
# WGS84 tangent-plane approximation at 8.97 N
LON, LAT, EAST, NORTH = -79.52, 8.97, 109967, 110601
SIZE = 2000
BATCHES = {'core': (-3, -3, 4, 3), 'bay': (-6, -4, 7, 5),
           'metro': (-6, -8, 14, 5), 'regional': (-12, -21, 23, 6)}
WIDTH = dict(motorway=14, trunk=13, primary=11, secondary=10, tertiary=9,
             residential=7, unclassified=7, living_street=5, service=4,
             pedestrian=5, footway=2, cycleway=2, path=1.8)
FALLBACK = dict(apartments=15, commercial=12, office=15, hotel=15,
                industrial=8, house=5, detached=5, garage=3, shed=3,
                church=14, school=8, retail=6, roof=4)


def height(tags):
    raw = tags.get('height', '').strip().lower()
    m = re.fullmatch(r'(\d+(?:[.,]\d+)?)\s*(m|ft|\')?', raw)
    if m:
        value = float(m[1].replace(',', '.')) * (0.3048 if m[2] in ('ft', "'") else 1)
        if 0.5 <= value <= 400:
            return round(value, 2), 'height'
    levels = tags.get('building:levels', '').strip()
    if re.fullmatch(r'\d+(\.\d+)?', levels) and 0 < float(levels) <= 110:
        return round(float(levels) * 3.2, 2), 'levels'
    return FALLBACK.get(tags['building'], 6), 'type'


def xy(x, y):
    return (x - LON) * EAST, (LAT - y) * NORTH


def coords(line):
    return [[round(x, 2), round(z, 2)] for x, z in line.coords]


def rings(poly):
    return [coords(r)[:-1] for r in [poly.exterior, *poly.interiors]]


def polygons(g):
    for p in get_parts(g):
        if isinstance(p, Polygon) and p.area > 0.5:
            yield p


def land_mask(coast, region):
    # OSM land is on the left. South-positive Z reverses the cross product.
    index = STRtree(coast)
    for face in polygonize(unary_union([region.boundary, *coast])):
        for a, b in zip(face.exterior.coords, list(face.exterior.coords)[1:]):
            edge = LineString([a,b])
            if edge.length < 0.01 or region.boundary.covers(edge):
                continue
            mid = edge.interpolate(0.5, normalized=True)
            line = coast[index.nearest(mid)]
            t = line.project(mid)
            u, v = line.interpolate(max(0, t-.001)), line.interpolate(t+.001)
            forward = (v.x-u.x)*(b[0]-a[0]) + (v.y-u.y)*(b[1]-a[1]) > 0
            if forward != face.exterior.is_ccw:
                yield face
            break
        else:
            # A frame with only islands, and no coast on its exterior.
            if not face.interiors:
                raise ValueError('No coast within frame')


def build(batch):
    x0,z0,x1,z1 = BATCHES[batch]
    frame = box(x0*SIZE,z0*SIZE,x1*SIZE,z1*SIZE)
    tiles = {(x,z):dict(roads=[], buildings=[], green=[], water=[])
             for x in range(x0,x1) for z in range(z0,z1)}
    coast, surfaces, buildings = [], [], []
    source = osm.FileProcessor(PBF).with_locations().with_areas()
    factory = osm.geom.WKBFactory()
    print('Reading', PBF, flush=True)
    for obj in source:
        if obj.is_node():
            continue
        t = obj.tags
        if obj.is_way():
            shore = t.get('natural') == 'coastline'
            kind = t.get('highway','')
            width = WIDTH.get(kind, 6 if kind.endswith('_link') else None)
            if not shore and (not width or t.get('tunnel') == 'yes' or t.get('area') == 'yes'):
                continue
            points = [xy(n.lon,n.lat) for n in obj.nodes if n.location.valid()]
            if len(points) < 2:
                continue
            line = LineString(points)
            if not frame.intersects(line):
                continue
            for segment in get_parts(line.intersection(frame)):
                if segment.geom_type != 'LineString' or segment.length < .01:
                    continue
                if shore:
                    coast.append(segment)
                else:
                    center = segment.interpolate(.5, normalized=True)
                    key = int(center.x//SIZE), int(center.y//SIZE)
                    if key in tiles:
                        bridge = t.get('bridge','no') != 'no'
                        tiles[key]['roads'].append([obj.id,width,bridge,coords(segment.simplify(.35))])
        if not obj.is_area():
            continue
        if t.get('building','no') != 'no':
            kind = 'buildings'
        elif t.get('natural') == 'water' or t.get('waterway') == 'riverbank':
            kind = 'water'
        elif (t.get('leisure') in ('park','garden','pitch','golf_course') or
              t.get('natural') in ('wood','grassland','scrub') or
              t.get('landuse') in ('forest','grass','recreation_ground')):
            kind = 'green'
        else:
            continue
        outer = next(iter(obj.outer_rings()), None)
        if outer is None:
            continue
        first = outer[0]
        x,z = xy(first.lon,first.lat)
        if kind == 'buildings' and (not x0*SIZE-500 < x < x1*SIZE+500 or
                                    not z0*SIZE-500 < z < z1*SIZE+500):
            continue
        raw = from_wkb(factory.create_multipolygon(obj))
        for p in raw.geoms:
            geom = Polygon([xy(*q) for q in p.exterior.coords],
                           [[xy(*q) for q in r.coords] for r in p.interiors])
            if not frame.intersects(geom):
                continue
            for g in polygons(geom if geom.is_valid else geom.buffer(0)):
                if kind == 'buildings':
                    key = int(g.centroid.x//SIZE), int(g.centroid.y//SIZE)
                    if key in tiles:
                        ref = ('w' if obj.from_way() else 'r')+str(obj.orig_id())
                        buildings.append((key,ref,height(t),g))
                else:
                    surfaces.append((kind,g.intersection(frame)))
    # Prefer relation footprints to equivalent tagged outer ways.
    seen = set()
    for key,ref,h,g in sorted(buildings, key=lambda row:row[1]):
        signature = g.exterior.normalize().wkb
        if signature not in seen:
            tiles[key]['buildings'].append([ref,*h,rings(g.simplify(.08))])
            seen.add(signature)
    land = unary_union(list(land_mask(coast,frame)))
    if not land.is_valid or land.area < frame.area*.15:
        raise ValueError('Invalid coastline')
    OUT.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(PBF.read_bytes()).hexdigest()
    manifest = dict(source=BASE,
                    md5=hashlib.md5(PBF.read_bytes(),usedforsecurity=False).hexdigest(),
                    batch=batch,origin=[LON,LAT],scale=[EAST,NORTH],size=SIZE,
                    bounds=list(frame.bounds),tiles=[],license='ODbL 1.0 © OpenStreetMap contributors',
                    timestamp=source.header.get('osmosis_replication_timestamp'),
                    sha256=digest)
    if digest == SHA256:
        manifest.update(retrieved='2026-12-27',datedSource=SNAPSHOT)
    surface_index = STRtree([g for _,g in surfaces])
    totals = Counter()
    for (x,z),tile in tiles.items():
        clip = box(x*SIZE,z*SIZE,(x+1)*SIZE,(z+1)*SIZE)
        tile['land'] = [rings(g) for g in polygons(land.intersection(clip))]
        for i in sorted(surface_index.query(clip,predicate='intersects')):
            kind,g = surfaces[i]
            tile[kind].extend(rings(p.simplify(.5)) for p in polygons(g.intersection(clip)))
        counts = Counter(row[2] for row in tile['buildings'])
        counts.update(roads=len(tile['roads']), land=len(tile['land']))
        totals.update(counts)
        if not any(tile.values()):
            continue
        filename = f'{x}_{z}.json'
        (OUT/filename).write_text(json.dumps(tile,separators=(',',':'))+'\n')
        manifest['tiles'].append(dict(file=filename,x=x,z=z,counts=counts))
    # Retire only obsolete files named in the previous generated manifest.
    previous = OUT/'manifest.json'
    if previous.exists():
        current = {t['file'] for t in manifest['tiles']}
        for t in json.loads(previous.read_text())['tiles']:
            if t['file'] not in current and re.fullmatch(r'-?\d+_-?\d+\.json',t['file']):
                (OUT/t['file']).unlink(missing_ok=True)
    manifest['counts'] = totals
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(batch, len(manifest['tiles']), totals)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch', choices=BATCHES, default='core', nargs='?')
    build(parser.parse_args().batch)
