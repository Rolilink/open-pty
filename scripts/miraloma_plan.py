"""Trace the walk from the lower stop to the upper gallery at Miraflores.

Plan © OpenStreetMap contributors, ODbL 1.0. See models/skyline/miraloma.md.
"""
# SPDX-License-Identifier: MIT
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from calidonia_block import PIN, PBF, ROOT, require, check_pause
from cinta_inventory import inventory, FIELDS

BOUNDS = [-8250, -3440, -7370, -2590]
HIGH = [85687419, 85687483, 691498230, 691498231, 839514982, 839514983]
LOW = [85687021, 85687175, 620717638, 620717639, 1113407522, 1113428801,
       1223807381, 1307971691]
STEPS = [263823743, 263823744]
UPPER = [477886487, 477886489, 477886492, 1113407513, 1113407514, 1113415339,
         1113432894, 1113432895]
CONTEXT = [388289618, 854961024, 691498229, 1113415341, 1113407523,
           1113428800, 854961021, 854961022, 854961023, 854961438, 691498228,
           854941242, 263956805, 85687444, 1280703670]
NODES = [2694731965, 2694731971, 11711578330, 11727008277, 6171675593,
         12492494302, 12492494303, 12492499001]


def select(found):
    suppress = sorted(HIGH + LOW)
    refs = sorted(["w"+str(i) for i in suppress+CONTEXT+STEPS+UPPER] +
                  ["n"+str(i) for i in NODES])
    require(len(set(refs)) == len(refs), "Duplicate feature")
    require(set(refs) <= set(found), "Missing " + str(set(refs)-set(found)))
    data = {r: found[r] for r in refs}
    owners = {}
    for tile in ('-5_-2', '-4_-2', '-4_-1'):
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
    for i in UPPER:
        require('building' in data['w'+str(i)]['tags'], 'Roof '+str(i))

    def group(title, base, ways, steps):
        return dict(title=title, base=base, terrainBounds=BOUNDS, refs=refs,
                    suppress=sorted(ways), steps=steps,
                    tiles={str(i):owners[i] for i in ways})

    regions = dict(
        miraloma=group('Miraflores · Escalinata y talud', [-7860,-3060], HIGH, STEPS),
        miracalle=group('Miraflores · Entrada y paradas', [-7790,-3110], LOW, []),
        mirataller=group('Miraflores · Talleres y pabellones', [-7900,-3135], [], []))
    return dict(pin=PIN, regions=regions, features=data, estimates=(
        "Reconstructed terrace and slope. Surface levels, shapes, materials and "
        "furnishings are estimates. The upper approach has its own modeled grade."))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf', type=Path, default=PBF)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    check_pause()
    with args.pbf.open('rb') as src:
        require(file_digest(src,'sha256').hexdigest() == PIN, 'Unexpected snapshot')
    FIELDS.update(['bus','bin','bench','crossing','maxspeed','wheelchair','oneway',
                   'public_transport','railway','man_made','access','kerb'])
    result=select(inventory(args.pbf, BOUNDS, (-10800, -5800, -4400, -800)))
    output=ROOT/('models/skyline' if args.write else '.cache')/'miraloma.plan.json'
    require(not output.is_symlink(), 'Unexpected destination')
    check_pause()
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    print(len(result['features']), 'features,',
          sum(len(r['suppress']) for r in result['regions'].values()), 'base roads and walks')


if __name__ == '__main__':
    main()
