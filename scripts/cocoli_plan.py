# SPDX-License-Identifier: MIT
"""Rebuild the Cocolí exterior work areas from the pinned Panama extract.

Plan © OpenStreetMap contributors, ODbL 1.0. See models/skyline/cocolicanal.md.
"""
import argparse
from hashlib import file_digest
import json
from math import hypot
from pathlib import Path

from calidonia_block import PIN, PBF, ROOT, check_pause, require
from cinta_inventory import inventory

FRAME = [-8630,-2205,-6450,-235]
LOCK = [424792996,424792982,424792983,424792985,424792987,424792989,424792991,
        424792994,846989478,1181212814]
TOWER = [516774940,516772989,516773005]
PLANTS = [516772992,516772994,516773000,516773004,818916842,516773013]
BASINS = [819143595,819143596,819143597,819667747,819667748,819667749,
          819667750,819667751,819667752]
CROSSING = [1286110502,1286110503]
ROADS = [605345827,623452887,837594980,1008248685,1008248688,1008248689,
         1008248690,1008248691,1008248693,1008248694,1008248695,
         1072558004,1072558005,1072558006,1072558028,1286110500,1286110501,
         1286110504,1286110505,1286110506,1313594341,1313594342,
         1313595187,1313595188,1313595189,1313595191,1313595192,
         1313595193,1313595194,1313595195]


def uv(x,z):
    k=hypot(.619,.785)
    return (.619*(x+7518)+.785*(z+1203))/k,(-.785*(x+7518)+.619*(z+1203))/k


def area_row(name, refs, roads):
    return dict(title='Cocolí · '+name, base=[-7518,-1203],
                terrainBounds=FRAME, feature='w'+str(refs[0]), refs=sorted('w'+str(i) for i in refs),
                suppress=sorted(roads))


def select(found):
    groups={}
    already=set(LOCK+TOWER+PLANTS+BASINS+CROSSING+ROADS)
    require(len(already)==len(LOCK+TOWER+PLANTS+BASINS+CROSSING+ROADS), 'Duplicate IDs')
    require(all('w'+str(i) in found for i in already),'Cocolí source missing')
    for key,row in found.items():
        if not (key.startswith('w') and row['tags'].get('building')): continue
        id=int(key[1:])
        if id in already:continue
        pts=[uv(*p) for p in row['points'][:-1]]
        u=sum(a for a,b in pts)/len(pts)
        v=sum(b for a,b in pts)/len(pts)
        if -851<=u<=809 and -341<=v<=103:
            groups[id]=(round(u,2),round(v,2))
    workshops=sorted(groups)
    all_ids=already.union(workshops)
    buildings=TOWER+PLANTS+workshops
    data={'w'+str(i):found['w'+str(i)]for i in sorted(all_ids)}
    for i in buildings:
        r=data['w'+str(i)]
        require(r['tags'].get('building') and r['points'][0]==r['points'][-1],'roof '+str(i))
    for i in BASINS: require(data['w'+str(i)]['tags'].get('water')=='basin','basin '+str(i))
    for i in LOCK[1:]:require(data['w'+str(i)]['tags'].get('waterway')=='lock_gate','gate '+str(i))
    owners={}
    widths={}
    for tile in ('-5_-2','-5_-1','-4_-2','-4_-1'):
        host=json.loads((ROOT/'public/city'/f'{tile}.json').read_text())
        for key, width, elevated, pts in host['roads']:
            if key not in ROADS+CROSSING: continue
            ref='w'+str(key)
            require(ref not in owners and elevated==(key in CROSSING),'road '+ref)
            owners[ref]=tile
            widths[ref]=width
            p=data[ref]['points']
            require(pts[0]==p[0] and pts[-1]==p[-1],'ends '+ref)
        for row in host['buildings']:
            ref=str(row[0])
            if ref.isdigit():ref='w'+ref
            if ref not in data or not data[ref]['tags'].get('building'):continue
            require(ref not in owners,'two tiles own '+ref)
            owners[ref]=tile
    expected={'w'+str(i) for i in buildings+ROADS+CROSSING}
    require(set(owners)==expected,'tile owners '+str(set(owners)^expected))
    regions=dict(
        cocolicanal=area_row('Cámaras y compuertas',LOCK+CROSSING,CROSSING),
        cocolitorre=area_row('Torre y talleres',TOWER,[]),
        cocolipresas=area_row('Tinas y taludes',BASINS+PLANTS,[]),
        cocolinaves=area_row('Naves de servicio',PLANTS,[]),
        cocolitaller=area_row('Conjunto de talleres',workshops,[]),
        cocolivias=area_row('Vías de servicio',ROADS,ROADS))
    return dict(pin=PIN,features=data,regions=regions,tiles=owners,widths=widths,
                estimates='Surface, access, materials, machinery and stage heights estimated.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf',type=Path,default=PBF)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    check_pause()
    with args.pbf.open('rb')as f:
        require(file_digest(f,'sha256').hexdigest()==PIN,'Unexpected snapshot')
    data=select(inventory(args.pbf,FRAME,(-11500,-5700,-3350,2750)))
    check_pause()
    path=ROOT/('models/skyline' if args.write else '.cache')/'cocoli.plan.json'
    require(not path.is_symlink(),'Plan path')
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print('Survey',len(data['features']),{k:len(v['refs'])for k,v in data['regions'].items()})


if __name__=='__main__':
    main()
