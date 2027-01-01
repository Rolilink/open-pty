# SPDX-License-Identifier: MIT
"""H1 #184. Rebuild the plaza selection from the pinned Geofabrik Panama PBF.

Map data © OpenStreetMap contributors, ODbL 1.0. See SOURCES.md.
Run with --write in the osmium environment to update the sibling plan.
"""
from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
import json

from cinta_inventory import FIELDS, PBF, PIN, ROOT, check_pause, inventory, require

WINDOW = (-1664, 1870, -1560, 1976)
PARK = 'w1571507728'
GAZEBO = 'w600782162'
LAWNS = [696169815, 696169816, 696169817, 696169819, 696169820, 1328293757]
WALKS = [600782158, 600782160, 696169821, 696169822, 696169823, 696169825,
         696169826, 1272607847]
STREETS = [45788517, 45788520, 147097594, 387438771, 49703438, 1229705347]
CROSSING = 'n11817370182'
KEYS = set('leisure place amenity building building:levels shelter_type roof:shape '
           'roof:colour landuse natural artwork_type tourism historic material '
           'highway surface footway crossing foot oneway'.split())


def select(found):
    refs = sorted([PARK, GAZEBO, CROSSING] +
                  [f'w{i}' for i in LAWNS + WALKS + STREETS] +
                  [f'n{i}' for i in range(14326344212, 14326344224)])
    data = {}
    for ref in refs:
        item = found[ref]
        tags = {k: v for k, v in item['tags'].items()
                if k in KEYS or (k == 'name' and ref.startswith('w'))}
        data[ref] = dict(item, tags=tags)
    require(data[PARK]['tags']['leisure'] == 'park', PARK)
    require(data[GAZEBO]['tags']['shelter_type'] == 'gazebo', GAZEBO)
    require(data[CROSSING]['points'][0] in data['w1272607847']['points'], CROSSING)
    require([k for k,v in data.items() if 'building' in v['tags']] == [GAZEBO], 'Building scope')
    require(all(data[f'w{i}']['tags']['landuse'] == 'grass' for i in LAWNS), 'Check lawns')
    require(all(data[f'n143263442{i}']['tags']['natural'] == 'tree' for i in range(19,24)),
            'Check trees')
    require(all(data[f'n143263442{i}']['tags']['artwork_type'] == 'bust' for i in range(12,19)),
            'Check memorials')
    widths = {}
    roads = json.loads((ROOT/'public/city/-1_0.json').read_text())['roads']
    for key, width, raised, points in roads:
        if key not in WALKS + STREETS:
            continue
        ref = f'w{key}'
        source = data[ref]['points']
        require(not raised and width > 0 and ref not in widths, ref)
        require(points[0] == source[0] and points[-1] == source[-1], ref)
        require((data[ref]['tags']['highway'] == 'footway') == (key in WALKS), ref)
        widths[ref] = width
    require(len(widths) == len(WALKS + STREETS), 'Check display tile')
    row = dict(title='San Felipe · Plaza de la Independencia', feature=PARK,
               base=[-1621, 1939], terrainBounds=[-1655, 1890, -1585, 1985],
               refs=refs, suppress=[])
    return dict(pin=PIN, features=data, regions=dict(cascoplaza=row), widths=widths,
                attribution='© OpenStreetMap contributors, ODbL 1.0. Geofabrik Panama 2026-12-26.',
                estimates='Quick pending street review. Adjusted display surface and retained tile widths are estimates. '
                'Gazebo heights, stair direction and count, masonry, furniture spacing, '
                'canopies, planting and abstract memorial forms are inferred. No surveyed '
                'grades, verified step-free access or collision changes. Retain every walk, '
                'crossing and street. Replace only the gazebo building in the base batch.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--pbf', type=Path, default=PBF)
    args = parser.parse_args()
    check_pause()
    with args.pbf.open('rb') as src:
        require(file_digest(src, 'sha256').hexdigest() == PIN, 'Unexpected extract')
    FIELDS.add('crossing')
    plan = select(inventory(args.pbf, WINDOW))
    dest = ROOT/'models/skyline/cascoplaza.plan.json'
    payload = json.dumps(plan, ensure_ascii=False, indent=2) + '\n'
    check_pause()
    if args.write:
        require(not dest.is_symlink(), 'Unexpected destination')
        dest.write_text(payload)
    else:
        require(dest.read_text() == payload, 'Refresh the plan with --write')
    print(len(plan['features']), 'selected features')
