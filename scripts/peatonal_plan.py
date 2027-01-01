# SPDX-License-Identifier: MIT
"""H4 · Santa Ana #1599. Compare with the pinned plan, or regenerate with --write.

Projected database © OpenStreetMap contributors, ODbL 1.0.
"""
from argparse import ArgumentParser
from hashlib import file_digest
import json
from pathlib import Path

from shapely import LineString, Point, union_all

from calidonia_block import PIN, PBF, ROOT, check_pause, require
from cinta_inventory import FIELDS, inventory

WINDOW = [-2370, 880, -2040, 1740]
WAYS = [824615510, 223188913, 147110253, 147099927, 147099923,
        147099922, 140590574, 555281602, 555279010, 555281603]
KEYS = set('highway surface width foot footway crossing entrance barrier access '
           'tactile_paving natural genus species amenity landuse lit man_made '
           'backrest bollard material kerb drainage'.split())


def survey():
    check_pause()
    with PBF.open('rb') as stream:
        require(file_digest(stream, 'sha256').hexdigest() == PIN, 'Unexpected PBF')
    FIELDS.update(KEYS)
    found = inventory(PBF, WINDOW, (-4400, -900, -400, 3800))
    paths = [f'w{i}' for i in WAYS]
    tile = json.loads((ROOT / 'public/city/-2_0.json').read_bytes())
    display = {}
    for i, width, bridge, points in tile['roads']:
        key = f'w{i}'
        if key not in paths:
            continue
        raw = found[key]
        require(raw['tags']['name'] == 'Avenida Central'
                and raw['tags']['highway'] == 'pedestrian'
                and raw['tags']['foot'] == 'yes', key)
        require(not bridge and key not in display and width == 5
                and points[::len(points)-1] == [raw['points'][0], raw['points'][-1]], key)
        display[key] = dict(width=width, points=points)
    require(set(display) == set(paths), 'Tile coverage')
    for a, b in zip(paths, paths[1:]):
        require(set(map(tuple, found[a]['points'])) & set(map(tuple, found[b]['points'])), b)
    route = union_all([LineString(found[k]['points']) for k in paths])
    features = {}
    for key, row in sorted(found.items()):
        t = {k: v for k, v in row['tags'].items() if k in KEYS}
        pts = row['points']
        if key not in paths:
            if not ('entrance' in t or 'barrier' in t or 'tactile_paving' in t
                    or t.get('highway') in ('crossing', 'street_lamp', 'traffic_signals')
                    or t.get('natural') == 'tree' or t.get('amenity') == 'bench'
                    or t.get('landuse') in ('grass', 'flowerbed')
                    or t.get('footway') == 'crossing' or 'drainage' in t
                    or t.get('man_made') in ('manhole', 'drain')):
                continue
            shape = Point(pts[0]) if len(pts) == 1 else LineString(pts)
            if route.distance(shape) > 16:
                continue
        features[key] = dict(v=row['v'], date=row['date'], tags=t, points=pts)
    refs = paths + [k for k, r in features.items()
                    if r['tags'].get('amenity') == 'bench' or
                    r['tags'].get('natural') == 'tree' or 'landuse' in r['tags']]
    area = dict(title='Santa Ana · Avenida Central · La Peatonal', base=[-2275, 1335],
                terrainBounds=WINDOW, feature='w147099922', refs=refs, suppress=[])
    return dict(pin=PIN, regions=dict(peatonal=area), features=features,
                paths=paths, display=display, tiles={k: '-2_0' for k in paths},
                attribution='© OpenStreetMap contributors, Geofabrik Panama 2026-12-26, '
                            'ODbL 1.0 https://opendatacommons.org/licenses/odbl/1-0/',
                estimates='Quick. Display widths and grade, stone layout and colours, '
                          'edge finishes, tree form and furniture dimensions estimated. '
                          'Nearby nodes screened for clearance. No access finding.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = survey()
    path = ROOT / 'models/skyline/peatonal.plan.json'
    out = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    check_pause()
    require(not path.is_symlink(), 'Plan path')
    if args.write:
        path.write_text(out)
    else:
        require(path.read_text() == out, 'Plan changed')
    print(len(data['paths']), 'ways,', len(data['features']), 'total records')
