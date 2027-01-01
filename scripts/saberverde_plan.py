# SPDX-License-Identifier: MIT
"""Ciudad del Saber • Clayton #1253 / #1600. Quick landscape register.

Projected database © OpenStreetMap contributors, ODbL 1.0.
Run with --write to replace only the saberverde survey. Without it compare
the committed plan to the pinned extract and the display tile.
"""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from shapely import LineString, Point, Polygon, union_all

from calidonia_block import PIN, PBF, ROOT, check_pause, require
from cinta_inventory import inventory

WINDOW = [-7245, -3700, -6475, -2980]
HALO = (-10000, -6250, -3900, -500)
TILE = '-4_-2'
AREAS = ['w300885893', 'w678917547', 'w1348034077', 'w1202990398',
         'w1202990399', 'w1202990400', 'w225959150', 'w1387598108']
STREETS = ['w85687352', 'w1206696778']
PATHS = ['w1032410468', 'w1032410469', 'w1032410470', 'w1032410471',
         'w1203395288', 'w1203395295', 'w1203395302', 'w1203395304',
         'w1203397153', 'w1203397154', 'w1203397170', 'w1203397162',
         'w1203397172', 'w1203397182', 'w1203397183']
CROSSINGS = ['n11155246599', 'n9512444692', 'n9512444687',
             'n11155246595', 'n11155271511', 'n11155271555',
             'n11155271570', 'n11155271573']
TREES = [f'n{i}' for i in range(11151936430, 11151936439)]
KEYS = set('highway name surface footway leisure natural landuse barrier '
           'amenity tourism sport access artwork_type'.split())


def select(found):
    # Each selected way has one city surface or is a planting / seating
    # boundary. Preserve the full survey points even on simplified roads.
    refs = STREETS + PATHS + AREAS + CROSSINGS + TREES
    require(set(refs) <= found.keys(), f'Missing {set(refs) - found.keys()}')
    for key in refs:
        tags = found[key]['tags']
        require(not tags.get('building') and not tags.get('access')
                and 'construction' not in tags.values(), key)
    tile = json.loads((ROOT / 'public/city' / (TILE + '.json')).read_bytes())
    widths = {}
    for num, width, bridge, points in tile['roads']:
        key = f'w{num}'
        if key in STREETS + PATHS:
            raw = found[key]['points']
            require(key not in widths and not bridge and width > 0, key)
            require(raw[0] == points[0] and raw[-1] == points[-1], key)
            widths[key] = width
    require(set(widths) == set(STREETS + PATHS), 'Review tile paths')
    for key in CROSSINGS:
        p = found[key]['points'][0]
        require(found[key]['tags']['highway'] == 'crossing'
                and any(p in found[w]['points'] for w in STREETS)
                and any(p in found[w]['points'] for w in PATHS), key)
    # Ancillary exclusions only. All ordinary roads, buildings (including
    # relations with holes) and water are screened directly from the tile.
    scope = union_all([Polygon(found[k]['points']) for k in AREAS]
                      + [LineString(found[k]['points']) for k in STREETS])
    context = []
    for key, row in found.items():
        t = row['tags']
        if 'building' in t or key in refs:
            continue
        if (t.get('leisure') in ('pitch', 'dog_park', 'sports_centre', 'swimming_pool')
                or t.get('amenity') in ('parking', 'parking_entrance', 'charging_station')
                or t.get('barrier') in ('fence', 'wall', 'gate')
                or t.get('tourism') == 'artwork'
                or t.get('highway') in ('steps', 'elevator', 'bus_stop', 'crossing')):
            pts = row['points']
            shape = (Point(pts[0]) if len(pts) == 1 else
                     Polygon(pts) if pts[0] == pts[-1] else LineString(pts))
            if scope.distance(shape) < 25:
                context.append(key)
    features = {}
    for key in sorted(refs + context):
        row = found[key]
        tags = {k: v for k, v in row['tags'].items()
                if k in KEYS and (k != 'name' or key in STREETS + AREAS)}
        features[key] = dict(v=row['v'], date=row['date'], tags=tags, points=row['points'])
    region = dict(title='Ciudad del Saber · Carlos Lara y Alberto Oriol Tejada',
                  base=[-6860, -3340], terrainBounds=WINDOW, feature=refs[0],
                  refs=refs, suppress=[])
    return dict(pin=PIN, features=features, regions=dict(saberverde=region),
                widths=widths, tiles={k: TILE for k in widths},
                attribution='© OpenStreetMap contributors, Geofabrik Panama 2026-12-26, '
                            'https://opendatacommons.org/licenses/odbl/1-0/',
                estimates='Quick. Display ground, tree form and spacing, furniture, '
                          'lighting, curb lengths and stripe dimensions estimated. '
                          'Non-region features are clearance masks only.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf', type=Path, default=PBF)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    check_pause()
    with args.pbf.open('rb') as f:
        require(file_digest(f, 'sha256').hexdigest() == PIN, 'Unexpected snapshot')
    data = select(inventory(args.pbf, WINDOW, HALO))
    path = ROOT / 'models/skyline/saberverde.plan.json'
    out = json.dumps(data, indent=2, ensure_ascii=False) + '\n'
    check_pause()
    require(not path.is_symlink(), 'Plan path')
    if args.write:
        path.write_text(out)
    else:
        require(path.read_text() == out, 'Survey changed')
    print(len(data['features']), 'features,', len(data['regions']['saberverde']['refs']), 'refs')


if __name__ == '__main__':
    main()
