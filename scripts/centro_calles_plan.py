# SPDX-License-Identifier: MIT
"""El Cangrejo and Bella Vista street scenes. Survey plan for each scene.

Projected database © OpenStreetMap contributors, ODbL 1.0.
Run with --write to replace the plans. Without it, compare the committed
plans to the pinned extract. Each street way keeps one geometry owner.
"""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from shapely import LineString, Point, box

from calidonia_block import PBF, PIN, ROOT, check_pause, require
from cinta_inventory import inventory

# window: west, north, east, south in local metres, multiples of 5.
# streets: ways whose full wearing surface belongs to the scene.
# refs: other mapped features modelled here. replaces: building footprints.
SCENES = {
    'argentina': dict(
        title='El Cangrejo · Vía Argentina', issue=657, base=[-610, -2085],
        window=[-900, -2200, -320, -1940], feature='w179823482',
        streets=['w179823480', 'w179823482', 'w1256626413']),
    'andresbello': dict(
        title='El Cangrejo · Parque Andrés Bello', issue=657, base=[-655, -2195],
        window=[-780, -2350, -530, -2090], feature='w73814953',
        streets=[], refs=['w73814953', 'w1136063109', 'w1136063110', 'w1136063111',
                          'w1136063112', 'w1136063114', 'w1136063115', 'w1136063117',
                          'w1136063118', 'w1221764301']),
    'argentinafrentes': dict(
        title='El Cangrejo · Frentes de Vía Argentina', issue=657, base=[-740, -2090],
        window=[-960, -2190, -470, -2000], feature='w383860907', streets=[],
        replaces=['w383860905', 'w383860906', 'w383860907', 'w383860908', 'w383860910',
                  'w1348092065', 'w383860915', 'w383884518', 'w383872369', 'w1347899667',
                  'w383872362', 'w383857314', 'w1315836340', 'w383857332']),
    'uruguay': dict(
        title='Bella Vista · Calle Uruguay y calles 47, 48 y 49', issue=655, base=[-600, -850],
        window=[-820, -1040, -360, -620], feature='w37975146',
        streets=['w251418151', 'w37975146', 'w176099317', 'w176099330', 'w28878489']),
    'uruguayfrentes': dict(
        title='Bella Vista · Frentes de Calle Uruguay', issue=655, base=[-600, -850],
        window=[-700, -950, -520, -720], feature='w383669581', streets=[],
        replaces=['w383669574', 'w383669575', 'w383669576', 'w1220433194', 'w383654380',
                  'w383654379', 'w383654378', 'w383654381', 'w383669579', 'w383669580',
                  'w383669581', 'w383662613', 'w383654382', 'w383665949', 'w383669577',
                  'w383669578']),
    'argentinaeste': dict(
        title='El Cangrejo · Más frentes de Vía Argentina', issue=657, base=[-600, -2060],
        window=[-900, -2200, -330, -1930], feature='w383857319', streets=[],
        replaces=['w383872365', 'w383884521', 'w315407474', 'w383860909', 'w383857335',
                  'w1136063116', 'w1315836341', 'w907789642', 'w383857326',
                  'w1348142728', 'w383857319', 'w383857330', 'w383857313', 'w383857317',
                  'w383851993', 'w1349413090', 'w1349106594', 'w1349106593',
                  'w1349106592', 'w1349413087', 'w1349413086', 'w383851992',
                  'w382553056', 'w382553062']),
    'uruguayeste': dict(
        title='Bella Vista · Calles 47, 48 y 49', issue=655, base=[-600, -850],
        window=[-800, -1060, -340, -620], feature='w146804086', streets=[],
        replaces=['w146803724', 'w146803723', 'w146803171', 'w387006637', 'w383649419',
                  'w382328030', 'w383673780', 'w383649418', 'w1580930854', 'w382328032',
                  'w146804086', 'w383662615', 'w383662614', 'w108848617', 'w383665948',
                  'w383665938', 'w383665947', 'w383665946', 'w383654383', 'w383654384',
                  'w383649417', 'w336197242']),
}
KEYS = set('highway name surface footway leisure natural landuse barrier amenity '
           'tourism sport access artwork_type building building:levels height lanes '
           'width oneway service layer covered shelter bench parking'.split())
HALO = (-1700, -3000, 200, -300)


def tiles(window):
    west, north, east, south = window
    return [f'{i}_{j}' for i in range(west//2000, east//2000+1)
            for j in range(north//2000, south//2000+1)]


def within(found, window):
    frame = box(*window)
    return {k: f for k, f in found.items() if frame.intersects(
        Point(f['points'][0]) if len(f['points']) == 1 else LineString(f['points']))}


def select(name, row, found):
    chosen = row['streets'] + row.get('refs', []) + row.get('replaces', [])
    require(set(chosen) <= found.keys(), f'Missing {set(chosen) - found.keys()}')
    widths = {}
    for tile in tiles(row['window']):
        for num, width, bridge, _ in json.loads(
                (ROOT/'public/city'/(tile+'.json')).read_bytes())['roads']:
            key = f'w{num}'
            if key in row['streets']:
                require(not bridge and width > 0 and widths.get(key, width) == width, key)
                widths[key] = width
    require(set(widths) == set(row['streets']), f'{name}: review tile streets')
    features = {}
    for key in sorted(found):
        f = found[key]
        tags = {k: v for k, v in f['tags'].items() if k in KEYS}
        # Anonymous shops. Keep names for streets, parks and listed buildings.
        if key not in chosen and not ({'highway', 'leisure'} & tags.keys()):
            tags.pop('name', None)
        if tags:
            features[key] = dict(v=f['v'], date=f['date'], tags=tags, points=f['points'])
    return dict(pin=PIN, scene=name, title=row['title'], issue=row['issue'], base=row['base'],
                window=row['window'], tiles=tiles(row['window']), feature=row['feature'],
                streets=row['streets'], refs=chosen, replaces=row.get('replaces', []),
                widths=widths, features=features,
                attribution='© OpenStreetMap contributors, Geofabrik Panama 2026-12-26, '
                            'https://opendatacommons.org/licenses/odbl/1-0/',
                estimates='Sidewalk widths, curbs, finishes, planting form and spacing, furniture, '
                          'lighting, storey heights and façade dimensions are estimated. '
                          'Features outside refs are clearance masks only.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf', type=Path, default=PBF)
    parser.add_argument('--only', nargs='+', choices=SCENES, default=list(SCENES))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    check_pause()
    with args.pbf.open('rb') as f:
        require(file_digest(f, 'sha256').hexdigest() == PIN, 'Unexpected snapshot')
    # One pass over the extract for all requested windows.
    windows = [SCENES[name]['window'] for name in args.only]
    union = [f(column) for f, column in zip((min, min, max, max), zip(*windows))]
    everything = inventory(args.pbf, union, HALO)
    for name in args.only:
        row = SCENES[name]
        data = select(name, row, within(everything, row['window']))
        path = ROOT/f'models/skyline/{name}.plan.json'
        out = json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'
        check_pause()
        require(not path.is_symlink(), 'Plan path')
        if args.write:
            path.write_text(out)
        else:
            require(path.read_text() == out, f'{name}: survey changed')
        print(name, len(data['features']), 'features,', len(data['refs']), 'refs', len(out), 'bytes')


if __name__ == '__main__':
    main()
