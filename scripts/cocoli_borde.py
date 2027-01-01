# SPDX-License-Identifier: MIT
"""Five neighbouring footprints above the western Cocolí cut, Z3 #1583.

Plan © OpenStreetMap contributors, ODbL 1.0. Preserve the main yard register
unchanged. The roof at layer 1 crosses part of the approach on purpose.
"""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from calidonia_block import PIN, PBF, ROOT, check_pause, require
from cinta_inventory import inventory
from cocoli_plan import FRAME

EDGE = ["w1072558003","w1072558024","w1072558025","w1113774806","w1113774807"]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf',type=Path,default=PBF)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    check_pause()
    with args.pbf.open('rb')as f:
        require(file_digest(f,'sha256').hexdigest()==PIN,'Unexpected snapshot')
    found=inventory(args.pbf,FRAME,(-11500,-5700,-3350,2750))
    city=ROOT/'public/city'
    owners={}
    for tile in ('-5_-2','-5_-1','-4_-2','-4_-1'):
        for row in json.loads((city/f'{tile}.json').read_bytes())['buildings']:
            ref=str(row[0])
            if ref.isdigit():ref='w'+ref
            if ref in EDGE:
                require(ref not in owners,ref)
                owners[ref]=tile
    require(set(owners)==set(EDGE),'Tile ownership changed '+str(set(owners)^set(EDGE)))
    for id in EDGE:
        entry=found[id]
        require(entry['tags']['building'] and entry['points'][0]==entry['points'][-1],id)
    check_pause()
    require(found[EDGE[-1]]['tags']['layer']=='1','Check overhead canopy')
    region=dict(title='Cocolí · Accesos de la ladera',feature=EDGE[-1],base=[-7518,-1203],
                terrainBounds=FRAME,refs=EDGE,suppress=[])
    doc=dict(pin=PIN,regions=dict(cocoliborde=region),tiles=owners,
             features={id:found[id] for id in EDGE},
             estimates='Footing levels follow the adjacent apron. Roof and opening treatments estimated.')
    path=ROOT/('models/skyline' if args.write else '.cache')/'cocoliborde.plan.json'
    require(not path.is_symlink(),'Plan path')
    path.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
