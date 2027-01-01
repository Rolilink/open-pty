# SPDX-License-Identifier: GPL-3.0-or-later
"""H1 #184. Reproduce the single cathedral ring from the pinned Panama PBF.

Run with --write to update models/skyline/cascocatedral.plan.json.
The projected database is © OpenStreetMap contributors, ODbL 1.0.
"""
import argparse
from hashlib import file_digest
import json

import osmium
from shapely import Polygon

from calidonia_block import PBF, PIN, ROOT, check_pause, project, require

WAY = 140348509
KEY = f'w{WAY}'
SITE = 'cascocatedral'


def extract():
    check_pause()
    with PBF.open('rb') as stream:
        require(file_digest(stream, 'sha256').hexdigest() == PIN, 'Unexpected Panama extract')
    ways = (osmium.FileProcessor(PBF).with_locations()
            .with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
            .with_filter(osmium.filter.IdFilter([WAY])))
    feature = None
    for way in ways:
        require(feature is None and way.version == 19 and way.is_closed(), 'Expected one v19 ring')
        feature = dict(v=way.version, date=way.timestamp.date().isoformat(), tags=dict(way.tags),
                       points=[[round(t, 2) for t in project(n.location)] for n in way.nodes])
    require(feature and feature['tags']['building:levels'] == '2', 'Check cathedral levels')
    ring = Polygon(feature['points'])
    require(ring.is_valid and all(-2000 < x < 0 and 0 < z < 2000 for x, z in ring.exterior.coords),
            'Expected intact ring entirely inside -1_0')
    tile = json.loads((ROOT/'public/city/-1_0.json').read_text())
    matches = [r for ref, _, _, r in tile['buildings'] if ref == KEY]
    require(len(matches) == 1 and len(matches[0]) == 1, 'Expected unique city owner and exterior')
    require(Polygon(matches[0][0]).equals(ring.simplify(.08)), 'City outline differs from PBF')
    region = dict(title=feature['tags']['name'], base=[-1688, 1922],
                  feature=KEY, refs=[KEY], suppress=[])
    return dict(pin=PIN, features={KEY: feature}, regions={SITE: region},
                attribution='© OpenStreetMap contributors, ODbL 1.0. Geofabrik Panama 2026-12-26.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    content = json.dumps(extract(), ensure_ascii=False, separators=(',', ':')) + '\n'
    check_pause()
    if args.write:
        target = ROOT/'models/skyline'/f'{SITE}.plan.json'
        require(not target.is_symlink(), 'Unexpected output link')
        target.write_text(content, encoding='utf-8')
    else:
        print(content, end='')
