# SPDX-License-Identifier: MIT
"""Rebuild the Pedro Miguel lock approaches from the pinned Panama extract.

Plan © OpenStreetMap contributors, ODbL 1.0. See models/skyline/pedrovia.md.
"""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from calidonia_block import PIN, PBF, ROOT, check_pause, require
from cinta_inventory import inventory

FRAME = [-10960,-6205,-9400,-4710]
SECTIONS = {
    'pedronaves': ('Talleres y nave longitudinal',
        ['w854960188', 'w854960189', 'w854960190', 'w854960191']),
    'pedropatio': ('Patio de servicio',
        ['w854960196', 'w854960202', 'w854960205', 'w854960211', 'w854960210',
        'w1113440696', 'w1524319394', 'w1524319395', 'w1524319391', 'w1524319392',
        'w1524319393']),
    'pedrovia': ('Calles de servicio',
        ['w62161163', 'w854960187', 'w62161647', 'w62161154', 'w854594391',
        'w62161271', 'w854594390', 'w62161260', 'w854594389', 'w692251545',
        'w692251544', 'w62161175', 'w692251547', 'w692251546', 'w692251543',
        'w854960197', 'w62161176', 'w62161606', 'w692251540', 'w62161257',
        'w692251542', 'w62161670', 'w692251541', 'w854938921']),
    'pedroparadas': ('Paradas de la avenida',
        ['n4365601534', 'n4365601533', 'n11718293935', 'n4200926890', 'n4365601520',
        'n4365601535', 'n4365601536', 'n13046794625', 'n13046794626']),
}
HIGHWAY = 'w620917934'
GATES = ['w69545333','w854668031','w854668037','w69545361']


def select(found):
    groups={key:dict(title='Pedro Miguel · '+s[0], feature=s[1][0],
                     base=[-10173,-5178], terrainBounds=FRAME,
                     refs=s[1], suppress=sorted(int(k[1:]) for k in s[1]) if key=='pedrovia' else [])
            for key,s in SECTIONS.items()}
    structures=groups['pedronaves']['refs']+groups['pedropatio']['refs']
    roads=groups['pedrovia']['refs']
    stops=groups['pedroparadas']['refs']
    keys=structures+roads+stops+[HIGHWAY]+GATES
    require(len(keys)==len(set(keys)),'Overlapping owners')
    require(set(keys)<=set(found),str(set(keys)-set(found)))
    features={k:found[k] for k in sorted(keys)}
    for k in structures:
        r=features[k]
        require(r['tags'].get('building') and r['points'][0]==r['points'][-1],k)
    for k in stops:
        require(features[k]['tags'].get('highway') in ('bus_stop','crossing'),k)
    for k in GATES:require(features[k]['tags'].get('waterway')=='lock_gate',k)
    tiles={}
    widths={}
    for i in (-6,-5,-4):
        for j in (-4,-3,-2):
            tile=f'{i}_{j}'
            path=ROOT/'public/city'/f'{tile}.json'
            if not path.exists(): continue
            host=json.loads(path.read_text())
            for id,width,bridge,pts in host['roads']:
                k='w'+str(id)
                if k not in roads+[HIGHWAY]: continue
                require(not bridge and k not in tiles,'layer '+k)
                original=features[k]['points']
                require(pts[0]==original[0] and pts[-1]==original[-1],'ends '+k)
                tiles[k]=tile
                widths[k]=width
            for row in host['buildings']:
                k=str(row[0])
                if k.isdigit():k='w'+k
                if k not in structures:continue
                require(k not in tiles,k)
                tiles[k]=tile
    needed=set(structures+roads+[HIGHWAY])
    require(set(tiles)==needed,'Missing tile '+str(needed-set(tiles)))
    return dict(pin=PIN, features=features, regions=groups, tiles=tiles, widths=widths,
                estimates='Projected plans. Materials, roof heights, door orientations, stop shelters and approach levels are estimates.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf',type=Path,default=PBF)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    check_pause()
    with args.pbf.open('rb')as f:
        require(file_digest(f,'sha256').hexdigest()==PIN,'Unexpected snapshot')
    data=select(inventory(args.pbf,FRAME,(-23000,-18500,1800,8600)))
    check_pause()
    path=ROOT/('models/skyline' if args.write else '.cache')/'pedromiguel.plan.json'
    require(not path.is_symlink(),'Plan path')
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print('Survey',len(data['features']),{k:len(v['refs'])for k,v in data['regions'].items()})


if __name__=='__main__':
    main()
