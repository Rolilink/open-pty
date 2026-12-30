"""Reproduce floor, contact and material evidence for the Avenida Balboa scenes."""
# SPDX-License-Identifier: CC0-1.0
import argparse
from hashlib import file_digest
import json
from pathlib import Path

import osmium
from shapely import Polygon

from calidonia_block import PIN, PBF, ROOT, check_pause, evidence, project, require, source_record

FIELDS = ('name', 'building', 'building:part', 'building:levels', 'building:min_level',
          'building:material', 'building:colour', 'height', 'min_height', 'roof:shape',
          'roof:colour', 'roof:levels', 'roof:height', 'addr:street', 'building:use')


def report(pbf, ids):
    check_pause()
    with pbf.open('rb') as f:
        require(file_digest(f, 'sha256').hexdigest() == PIN, 'Expected pinned OSM snapshot')
    index = json.loads((ROOT / 'models/parts.json').read_text())['sites']
    ids = sorted(ids)
    parts = {w: sorted({r[0] for r in index.get(w, [])}) for w in ids}
    # Not all of the high-rise parts reached the original citywide shell set.
    # The source and outline check below also applies to these two OSM parts.
    if 'w146826465' in parts:
        parts['w146826465'] = ['w1355388726', 'w1355388727']
    needed = set(ids) | {p for rows in parts.values() for p in rows}
    features = {}
    for way in osmium.FileProcessor(pbf).with_locations().with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)):
        key = 'w' + str(way.id)
        if key not in needed:
            continue
        path = [[round(c, 5) for c in project(n.location)] for n in way.nodes]
        require(path[0] == path[-1] and Polygon(path).is_valid, f'Check {key}')
        features[key] = dict(**evidence('way', way, FIELDS), p=path, nodes=[n.ref for n in way.nodes])
        if len(features) == len(needed):
            break
    require(set(features) == needed, 'Missing outline or part')
    check_pause()
    nodes = {node for w in ids for node in features[w]['nodes']}
    entries = {n.id: evidence('node', n, ('entrance', 'wheelchair', 'door'))
               for n in osmium.FileProcessor(pbf, osmium.osm.NODE) if n.id in nodes and 'entrance' in n.tags}
    buildings = {}
    for w in ids:
        f = features[w]
        polygon = Polygon(f['p'])
        for part in parts[w]:
            section = Polygon(features[part]['p'])
            require(section.difference(polygon).area < .02, f'Check {part} over {w}')
        buildings[w] = {
            'name': f['tags']['name'], 'levels': int(f['tags']['building:levels']),
            'parts': parts[w], 'outline_m2': round(polygon.area, 3),
            'entrances': {'n'+str(i): entries[i] for i in f['nodes'] if i in entries},
        }
    return dict(source=source_record(), tile='-1_-1', buildings=buildings, features=features)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf', type=Path, default=PBF)
    parser.add_argument('--block', default='balboatowers')
    parser.add_argument('--write', nargs='+', metavar='WAY')
    a = parser.parse_args()
    require(a.block.isalnum(), 'Expected a named block')
    out = ROOT / 'models/skyline' / (a.block + '-audit.json')
    known = json.loads(out.read_text()) if out.exists() else {}
    rows = report(a.pbf, a.write or known['buildings'])
    if a.write:
        check_pause()
        out.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n')
    else:
        require(rows == known, 'Source report has changed')
    print(a.block, len(rows['buildings']), 'outlines', len(rows['features']), 'total records')
