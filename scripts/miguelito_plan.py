# SPDX-License-Identifier: MIT
"""Survey plans for the San Miguelito street scenes in area_scenes.json.

Projected database © OpenStreetMap contributors, ODbL 1.0.
Rows whose area starts with "miguelito" belong here. Building outlines and
road widths come from the pinned city tiles. Tags, versions and the other
features come from the pinned extract, or with --osm from a saved extract of
OpenStreetMap at the same instant (2026-12-26T21:21:21Z).

A street scene owns the floor inside its "clip" outline. Long ways are cut
there, and src/scene_clear.json tells the viewer to leave that floor to the
scene. Each building and each stretch of street keeps one owner.

  python3 -B scripts/miguelito_plan.py --write [--only SCENE ...] [--osm FILE]
  python3 -B scripts/miguelito_plan.py --clear
"""
import argparse
from hashlib import file_digest
import json
from math import floor
import subprocess

from shapely import LineString, Point, Polygon, box, get_parts

from calidonia_block import PBF, PIN, ROOT, check_pause, project, require

ROWS = ROOT/'scripts/area_scenes.json'
CLEAR = ROOT/'src/scene_clear.json'
KEYS = set('highway name surface footway leisure natural landuse barrier fence_type amenity healthcare '
           'tourism sport access building building:part building:levels building:colour roof:shape '
           'roof:colour roof:levels height min_height lanes width oneway service layer bridge tunnel '
           'covered shelter bench parking religion man_made waterway water railway public_transport '
           'station incline step_count handrail ramp sidewalk kerb crossing crossing:markings shop '
           'entrance power craft office'.split())
DROP = {'boundary', 'admin_level'}


def tiles(window, halo=0):
    west, north, east, south = window
    return [f'{i}_{j}' for i in range(floor((west-halo)/2000), floor((east+halo)/2000)+1)
            for j in range(floor((north-halo)/2000), floor((south+halo)/2000)+1)
            if (ROOT/f'public/city/{i}_{j}.json').exists()]


def load(tile):
    return json.loads((ROOT/f'public/city/{tile}.json').read_bytes())


def extract(window):
    """Every tagged node, way and multipolygon of the pinned extract in a window."""
    import osmium
    with PBF.open('rb') as f:
        require(file_digest(f, 'sha256').hexdigest() == PIN, 'Unexpected snapshot')
    west, north, east, south = window
    found = {}

    def row(o, points):
        return dict(v=o.version, date=o.timestamp.date().isoformat(), tags={t.k: t.v for t in o.tags},
                    points=[[round(a, 2), round(b, 2)] for a, b in points])

    def near(points):
        xs, zs = [p[0] for p in points], [p[1] for p in points]
        return min(xs) <= east and max(xs) >= west and min(zs) <= south and max(zs) >= north
    source = osmium.FileProcessor(str(PBF)).with_locations().with_areas(osmium.filter.KeyFilter(*sorted(KEYS)))
    for o in source.with_filter(osmium.filter.KeyFilter(*sorted(KEYS))):
        if o.is_node():
            p = project(o.location)
            if near([p]):
                found[f'n{o.id}'] = row(o, [p])
        elif o.is_way():
            points = [project(n.location) for n in o.nodes]
            if len(points) > 1 and near(points):
                found[f'w{o.id}'] = row(o, points)
        elif o.is_area() and not o.from_way():
            rings = [[project(n.location) for n in r] for r in o.outer_rings()]
            if rings and near(max(rings, key=len)):
                found[f'r{o.orig_id()}'] = row(o, max(rings, key=lambda r: Polygon(r).area))
    return found


def geometry(points):
    return Point(points[0]) if len(points) == 1 else LineString(points)


def rounded(coords):
    return [[round(a, 2), round(b, 2)] for a, b in coords]


def cut(points, clip):
    """Longest piece of a line inside the clip outline."""
    pieces = [g for g in get_parts(LineString(points).intersection(clip)) if g.geom_type == 'LineString']
    require(pieces, 'Street outside its clip outline')
    return rounded(max(pieces, key=lambda g: g.length).coords)


def select(name, row, found):
    frame = box(*row['window'])
    built, roads = {}, {}
    for tile in tiles(row['window'], 1500):
        data = load(tile)
        for ref, height, basis, rings in data['buildings']:
            if Polygon(rings[0]).intersects(frame):
                built.setdefault(ref, []).append(dict(height=height, basis=basis, rings=rings))
        for num, width, bridge, points in data['roads']:
            if LineString(points).intersects(frame):
                roads.setdefault(f'w{num}', []).append(dict(width=width, bridge=bridge, points=points))
    chosen = row['streets']+row.get('refs', [])+row.get('replaces', [])
    require(len(set(chosen)) == len(chosen), f'{name}: repeated reference')
    require(set(chosen) <= found.keys(), f'{name}: missing {set(chosen)-found.keys()}')
    for key in row.get('replaces', []):
        require(key in built, f'{name}: {key} is not a mapped outline in the window')
    features = {}
    for key in sorted(found):
        f = found[key]
        if key not in chosen and (not f['points'] or not frame.intersects(geometry(f['points']))):
            continue
        if key not in chosen and DROP & f['tags'].keys() and 'highway' not in f['tags']:
            continue
        tags = {k: v for k, v in sorted(f['tags'].items()) if k in KEYS}
        # Anonymous shops. Keep names for streets, parks and listed buildings.
        if key not in chosen and not ({'highway', 'leisure', 'railway'} & tags.keys()):
            tags.pop('name', None)
        if not tags and key not in chosen:
            continue
        points = f['points']
        if key in built:
            # The pinned tile outline wins for every building.
            ring = built[key][0]['rings'][0]
            points = ring+[ring[0]]
        features[key] = dict(v=f['v'], date=f['date'], tags=tags, points=points)
    out = dict(pin=PIN, scene=name, title=row['title'], issue=row['issue'], base=row['base'],
               window=row['window'], tiles=tiles(row['window'], 1500 if row.get('clip') else 0),
               feature=row['feature'], streets=row['streets'], refs=chosen, replaces=row.get('replaces', []),
               widths={k: roads[k][0]['width'] for k in row['streets'] if k in roads}, features=features)
    if row.get('clip'):
        clip = Polygon(row['clip'])
        require(clip.is_valid and frame.covers(clip), f'{name}: clip outline must lie inside the window')
        out['clip'] = row['clip']
        out['clear'] = [row['clip']]
        out['runs'] = {k: cut(found[k]['points'], clip) for k in row['streets']}
        out['roads'] = {k: v for k, v in sorted(roads.items()) if any(LineString(r['points']).intersects(clip.buffer(15)) for r in v)}
    # Edited grades shared by the scenes of one area, and the floors of their neighbours.
    for key in ('terraces', 'beside', 'section'):
        if row.get(key):
            out[key] = row[key]
    if row.get('rails'):
        out['rails'] = json.loads(subprocess.check_output(
            ['node', 'scripts/miguelito_rails.mjs', *map(str, row['window'])], cwd=ROOT))
    return dict(out, attribution='© OpenStreetMap contributors, OpenStreetMap at 2026-12-26T21:21:21Z, '
                                 'https://opendatacommons.org/licenses/odbl/1-0/',
                estimates='Carriageway and sidewalk widths, kerbs, finishes, planting form and spacing, furniture, '
                          'deck and storey heights and façade dimensions are estimated. '
                          'Features outside refs are clearance masks only.')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--only', nargs='+')
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--osm', help='saved OpenStreetMap extract at the pinned instant')
    parser.add_argument('--clear', action='store_true', help='refresh src/scene_clear.json for registered scenes')
    args = parser.parse_args()
    check_pause()
    everything = json.loads(ROWS.read_text())
    rows = {k: r for k, r in everything.items() if r['area'].startswith('miguelito')}
    seen, floors = {}, []
    for name, row in everything.items():
        for key in row.get('replaces', [])+row.get('refs', [])+([] if row.get('clip') else row['streets']):
            require(key not in seen, f'{key} belongs to {seen.get(key)} and {name}')
            seen[key] = name
        if row.get('clip'):
            shape = Polygon(row['clip'])
            for other, g in floors:
                require(shape.intersection(g).area < .5, f'{name} overlaps the floor of {other}')
            floors.append((name, shape))
    if args.clear:
        live = {m['id'] for m in json.loads((ROOT/'models/native.json').read_text())}
        CLEAR.write_text(json.dumps({k: [r['clip']] for k, r in rows.items() if r.get('clip') and k in live},
                                    separators=(',', ':'))+'\n')
        return
    picked = [k for k in rows if not args.only or k in args.only or rows[k]['area'] in args.only]
    require(picked, 'No matching scenes')
    windows = list(zip(*[rows[k]['window'] for k in picked]))
    found = json.loads(open(args.osm).read()) if args.osm else extract(
        [min(windows[0]), min(windows[1]), max(windows[2]), max(windows[3])])
    for name in picked:
        row = dict(rows[name])
        group = {k: r for k, r in rows.items() if r['area'] == row['area']}
        row['terraces'] = [t for r in group.values() for t in r.get('terraces', [])]
        row['section'] = next((r['section'] for r in group.values() if r.get('section')), None)
        row['beside'] = {k: r['clip'] for k, r in group.items() if r.get('clip') and k != name}
        data = select(name, row, found)
        path = ROOT/f'models/skyline/{name}.plan.json'
        text = json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n'
        check_pause()
        require(not path.is_symlink(), 'Plan path')
        if args.write:
            path.write_text(text)
        else:
            require(path.read_text() == text, f'{name}: survey changed')
        print(name, len(data['features']), 'features', len(data['refs']), 'refs', len(text), 'bytes')


if __name__ == '__main__':
    main()
