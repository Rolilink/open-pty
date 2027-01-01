"""Trace Amador's commercial frontage between the two crossings.

Plan © OpenStreetMap contributors, ODbL 1.0. See models/skyline/amadorpaseo.md.
"""
# SPDX-License-Identifier: MIT
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from calidonia_block import PIN, PBF, ROOT, require, check_pause
from cinta_inventory import inventory, FIELDS

BOUNDS = [-2990, 3500, -2580, 4240]
STREET = [1262673806, 1262673808, 1262673807, 1262673812, 863560635,
          863562496, 580974590, 700669414, 700671807, 700671808]
SPURS = [1262673811, 74450868, 1262673813, 1262673814]
PATHS = [487831634, 1489185091]
STEPS = [1489185090]
CONTEXT = [387009647, 387009648, 387009649, 580974586, 580974587, 580974588,
           580974589, 1313553719, 1273211948, 1489185089, 1053826532,
           661286087, 661286088, 495813261, 1268492770, 487992105, 1039351407,
           1489185078, 487992110, 487831633, 1313553718, 687411132,
           1489185086, 1489185085]
NODES = [3578426449, 8044542053, 8044561543, 8044561544, 10853528075,
         11146516105, 13042339091, 13650167357, 13650167382, 13650167383]


def select(found):
    suppress = sorted(STREET + SPURS + PATHS)
    refs = sorted(["w"+str(i) for i in suppress+CONTEXT+STEPS] +
                  ["n"+str(i) for i in NODES])
    require(len(set(refs)) == len(refs), "Duplicate feature")
    require(set(refs) <= set(found), "Missing " + str(set(refs)-set(found)))
    data = {r: found[r] for r in refs}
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
        require(t['lanes']=='2' and t['oneway']=='yes' and t['surface']=='concrete', 'Check avenue')
    row = dict(title="Amador · Paseo de los comercios", feature="w1262673806",
               base=[-2810,3890], terrainBounds=BOUNDS, refs=refs, suppress=suppress,
               walks=PATHS, drives=SPURS, street=STREET, steps=STEPS,
               tiles={str(i):owners[i] for i in suppress})
    return dict(pin=PIN, regions=dict(amadorpaseo=row), features=data, estimates=(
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
    output=ROOT/('models/skyline' if args.write else '.cache')/'amadorpaseo.plan.json'
    require(not output.is_symlink(), 'Unexpected destination')
    check_pause()
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    print(len(result['features']), 'features,',
          len(result['regions']['amadorpaseo']['suppress']), 'base roads and walks')


if __name__ == '__main__':
    main()
