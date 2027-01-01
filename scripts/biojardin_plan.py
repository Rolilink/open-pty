"""Survey the Biomuseo garden and the divided road on the Amador causeway.

Plan © OpenStreetMap contributors, ODbL 1.0. See models/skyline/biojardin.md.
"""
# SPDX-License-Identifier: MIT
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from calidonia_block import PIN, PBF, ROOT, require, check_pause
from cinta_inventory import inventory, FIELDS

BOUNDS = [-3000, 3880, -2450, 4540]
STREET = [661286087, 661286088, 863562497, 863562500, 1053826532]
SPURS = [387009650, 1313553711]
PATHS = [608734679, 608734680, 1313553713, 1313553715, 1313553716,
         1313553717, 1313553718, 487831631, 487831632, 487831633,
         373567712, 373567713, 1039351407]
STEPS = [1313553712, 1313553714]
CONTEXT = [69546694, 74450873, 687411132, 1262131309, 580974586, 1313553719, 1113724895,
           487831634, 74450868, 580974590, 700669414, 700671808, 495813261]
NODES = [6060035162, 3578426446, 9350955616, 11727008282, 8044561547,
         8044561548, 12158288501, 11146516105]


def select(found):
    suppress = sorted(STREET + SPURS + PATHS)
    refs = sorted(["w"+str(i) for i in suppress+CONTEXT+STEPS] +
                  ["n"+str(i) for i in NODES])
    require(len(set(refs)) == len(refs), "Duplicate feature")
    require(set(refs) <= set(found), "Missing " + str(set(refs)-set(found)))
    data = {r: found[r] for r in refs}
    require(data['w687411132']['tags']['leisure'] == 'park', 'Check garden')
    require(data['w74450873']['v'] == 18, 'Recheck museum')
    owners = {}
    for tile in ('-2_1', '-2_2'):
        for key, width, elevated, pts in json.loads(
                (ROOT/'public/city'/f'{tile}.json').read_text())['roads']:
            if key not in suppress:
                continue
            ref = 'w'+str(key)
            survey = data[ref]['points']
            require(not elevated and key not in owners, 'Owner '+ref)
            require(pts[0] == survey[0] and pts[-1] == survey[-1], 'Extents '+ref)
            owners[key] = tile
    require(set(owners) == set(suppress), 'Base ways '+str(set(suppress)-set(owners)))
    for i in STEPS:
        require(data['w'+str(i)]['tags']['highway'] == 'steps', 'Check stair')
    for i in STREET[:2]:
        t = data['w'+str(i)]['tags']
        require(t['lanes']=='2' and t['oneway']=='yes' and t['surface']=='asphalt', 'Check avenue')
    row = dict(title="Amador · Jardines del Biomuseo y paseo", feature="w687411132",
               base=[-2724,4211], terrainBounds=BOUNDS, refs=refs, suppress=suppress,
               walks=PATHS, drives=SPURS, street=STREET, steps=STEPS,
               tiles={str(i):owners[i] for i in suppress})
    return dict(pin=PIN, regions=dict(biojardin=row), features=data, estimates=(
        "OSM paths and stop positions. Widths, grade transitions, furnishings, "
        "vegetation and individual paving details are visual estimates."))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf', type=Path, default=PBF)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    check_pause()
    with args.pbf.open('rb') as src:
        require(file_digest(src,'sha256').hexdigest() == PIN, 'Unexpected snapshot')
    FIELDS.update(['bus','bin','bench','crossing','maxspeed','wheelchair','oneway',
                   'footway:surface','cycleway:width','kerb'])
    result=select(inventory(args.pbf, BOUNDS, (-6000, 1000, 1200, 7000)))
    output=ROOT/('models/skyline' if args.write else '.cache')/'biojardin.plan.json'
    require(not output.is_symlink(), 'Unexpected destination')
    check_pause()
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    print(len(result['features']), 'features,',
          len(result['regions']['biojardin']['suppress']), 'base roads and walks')


if __name__ == '__main__':
    main()
