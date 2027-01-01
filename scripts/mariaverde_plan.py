# SPDX-License-Identifier: MIT
"""Survey Santa María #911 / #1601. Use --write to replace the checked plan.

Projected plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama
2026-12-26. See SOURCES.md for pin, redistribution and terrain notices.
"""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from shapely import LineString, Point, Polygon, box, union_all

from calidonia_block import PIN, PBF, ROOT, check_pause, require
from cinta_inventory import inventory

FRAME = [5950, -6670, 6770, -5950]
HALO = (2500, -10500, 10400, -2150)  # first node may be several tiles away
TILES = ('2_-4', '2_-3', '3_-4', '3_-3')
DRIVES = ['w180572126', 'w180572156', 'w180572140', 'w180572141',
          'w366213779', 'w366213780', 'w572285833', 'w572285832',
          'w652392563', 'w652392565']
BORDERS = ['w254084169', 'w694316188', 'w694316165', 'w386235565',
           'w1286830092', 'w1286830093', 'w1286830094', 'w1286830095',
           'w1286830096', 'w1290134070', 'w1290134072', 'w1290134076',
           'w1290134077', 'w26488145', 'w29408111', 'w29408241', 'w29408321']
FIELDS = set('highway service footway access oneway barrier amenity waterway water '
             'natural leisure landuse tunnel layer'.split())


def select(found):
    def shape(key):
        p = found[key]['points']
        if len(p) == 1:
            return Point(p[0])
        return LineString(p)

    require(set(DRIVES+BORDERS) <= found.keys(), 'Recheck Santa María references')
    # Focus on the verges and bank, leaving the eastern residential loop out.
    zone = box(*FRAME)
    axes = union_all([shape(k).intersection(box(5980, -6670, 6680, -6000))
                      for k in DRIVES] + [shape('w254084169').intersection(zone)])
    refs = DRIVES + BORDERS
    for key, item in sorted(found.items()):
        t = item['tags']
        if key in refs or 'building' in t or not FIELDS.intersection(t):
            continue
        if not any(k in t for k in ('barrier', 'highway', 'amenity', 'natural', 'waterway', 'leisure')):
            continue
        g = shape(key)
        if t.get('amenity') == 'parking' or t.get('leisure') == 'swimming_pool':
            g = Polygon(item['points'])
        if axes.distance(g) < 23:
            refs.append(key)

    features = {}
    for key in refs:
        v = found[key]
        require('building' not in v['tags'], key)
        tags = {k: val for k, val in v['tags'].items() if k in FIELDS or
                (k == 'name' and key in DRIVES)}
        features[key] = dict(v, tags=tags)

    widths = {}
    for tile in TILES:
        data = json.loads((ROOT/'public/city'/f'{tile}.json').read_bytes())
        for ident, width, _, _ in data['roads']:
            key = f'w{ident}'
            if key in features:
                require(width > 0 and widths.setdefault(key, width) == width, key)
    require(all(k in widths for k in DRIVES), 'Missing drive in public tiles')
    missing = [k for k, v in features.items() if k.startswith('w') and
               'highway' in v['tags'] and k not in widths]
    require(not missing, f'Missing clearance widths for {missing}')
    region = dict(title='Santa María · Boulevard y bordes verdes', base=[6360, -6310],
                  feature=DRIVES[0], terrainBounds=FRAME, refs=refs, suppress=[])
    return dict(pin=PIN, features=features, regions=dict(mariaverde=region),
                widths=widths, clearanceTiles=TILES,
                areas={
                    'boulevard': 'Estimated graduated palm rows and grass at w180572126 and w180572156. Leave junctions open.',
                    'screens': 'Estimated clipped hedges, broad leaves and shade beside local drives. No barrier or opening reconstructed.',
                    'bank': 'Estimated low tussocks outside w254084169. Keep water and stream beds clear.',
                    'golf': 'Estimated turf fringe and shade by w652392565, outside sand. No course routing inferred.'
                },
                attribution='© OpenStreetMap contributors · ODbL 1.0 · Panama 2026-12-26',
                estimates='Quick planting study. All planted positions, sizes, species, gaps and '
                          'display grades estimated. Roads, paths, private access and water retained. '
                          'No surveyed trees, course layout or entrance claims.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--pbf', type=Path, default=PBF)
    args = parser.parse_args()
    check_pause()
    with args.pbf.open('rb') as f:
        require(file_digest(f, 'sha256').hexdigest() == PIN, 'Unexpected Panama snapshot')
    data = select(inventory(args.pbf, FRAME, HALO))
    check_pause()
    path = ROOT/'models/skyline/mariaverde.plan.json'
    payload = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    require(not path.is_symlink(), 'Plan path')
    if args.write:
        path.write_text(payload)
    elif path.exists():
        require(path.read_text() == payload, 'Stale mariaverde plan')
    print(len(data['features']), 'refs,', len(data['widths']), 'tiled widths')


if __name__ == '__main__':
    main()
