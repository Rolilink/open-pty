# SPDX-License-Identifier: MIT
"""Rebuild the Naos waterfront and public paths from the pinned Panama extract.

Plan © OpenStreetMap contributors, ODbL 1.0. See models/skyline/naoscalzada.md.
"""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from calidonia_block import PIN, PBF, ROOT, check_pause, require
from cinta_inventory import inventory

FRAME = [-2095,5110,-745,6770]
SECTIONS = {
    'naosplayita': ('La Playita y los alquileres', [-1090,6124], [
        'w186580228', 'w186580202', 'w186580225', 'w387009651', 'w387009652',
        'w186580233']),
    'naoslaboratorio': ('Pabellones del Smithsonian', [-1391,5928], [
        'w1113726084', 'w1113726085', 'w670147616', 'w1118659500', 'w670147618',
        'w1118218842', 'w885355232', 'w1125024518']),
    'naosmuelle': ('Muelle y anexos', [-1480,5800], [
        'w1138379309', 'w1117863140', 'w1118663178', 'w1118663177', 'w1117867646',
        'w1121243266', 'w1125024773', 'w1121243267', 'w1547932849', 'w1350910021',
        'w1350910022', 'w72514782', 'w885378351', 'w1118660263']),
    'naosculebra': ('Punta Culebra y la terminal', [-962,6417], [
        'w186580208', 'w186580231', 'w186580215', 'w1121054019', 'w1121054021',
        'w1121054020', 'w186580210', 'w186580232', 'w1117875460', 'w1120835277',
        'w1112173589', 'w885365051', 'w1112173588', 'w186580204', 'w1120835269',
        'w1550644000', 'w186580216', 'w186580213', 'w1120835274', 'w186580212',
        'w186580229', 'w1113744390', 'w225912334']),
    'naosharbour': ('Residencias de Naos', [-1450,6115], [
        'w580974600']),
    'naoscalzada': ('Avenida Amador', [-1490,5670], [
        'w661298079', 'w661298078', 'n8044561523', 'w700669421', 'n5560150457',
        'w700671803', 'w700669422', 'w661298077', 'n9684571950', 'n9684571949',
        'w661285146', 'w661298076', 'n13042339090', 'n3578426447', 'n8044561529',
        'n8044561524', 'n8044561530', 'w700671802', 'w700669423', 'w661298074',
        'n4365601548', 'w700669424', 'n6193829253', 'w661298075', 'w700669425',
        'n880901197', 'w168306100', 'n8044561569', 'n6193829256', 'n11727008293',
        'n3578426448', 'w198549291', 'w1053826534', 'w863562492', 'w1053826535',
        'w863562493']),
    'naosparque': ('Parque de la Calzada', [-947,6040], [
        'w550793402', 'w690047917', 'w690047919', 'w690047916', 'w690047920',
        'w690047918', 'w1293534653', 'w1293534652', 'w1293537767', 'w690047915',
        'w863562488', 'w1350910037', 'w1350910036', 'w1350910035']),
    'naossendero': ('Senderos de la isla', [-1240,6080], [
        'w863562486', 'w1350910030', 'w1262374654', 'w1262374653', 'w1350910026',
        'w1350910025', 'w1516895308', 'w699787091', 'w1117863141', 'w1176297396',
        'w1121243944', 'w863562487', 'w1547761485', 'w661613315', 'w661613314',
        'w1547761480', 'w1547761479', 'w1547761484', 'w1547761478', 'w1547757462',
        'w1547761483', 'w1313376577', 'w1244626658', 'w1547944849', 'w1547944848',
        'w112620903', 'w885356418', 'w1314957017', 'w1314957018', 'w1121054096',
        'w885363180', 'w885368451', 'w885366834', 'w1120835276', 'w1120835270',
        'w1120835272', 'w1120835271']),
    'naosbosque': ('Bosque de Naos', [-1350,6095], [
        'w225913081', 'w1547757464', 'w1547757460', 'w1547757463', 'w1547757459',
        'w550968343', 'w225912655', 'w225912334', 'n10011791142', 'n10226418648',
        'n10226418649', 'n10226418651', 'n10226418650', 'n10287934651', 'n14078791582',
        'n10226418642', 'n10226418640', 'n10226418641', 'n10226418643', 'n10284956188',
        'n10226418644', 'n14078791581', 'n10226418645', 'n10226418646', 'n10226418647',
        'n14078791579', 'n14078791578', 'n14078791580', 'n14078791583', 'n14078791584',
        'n10254768947', 'n10254768946', 'n10254768945', 'n10254768948', 'n10254768949',
        'n10254768950']),
}
CONTEXT = [
        'w700671801', 'w564841892', 'w700669426', 'w1314957016', 'w885357595',
        'w1113725681', 'w1350910032', 'w383278369', 'w179076833', 'w1118218766',
        'w1118218765', 'w1350910027', 'w1118218767', 'w1121054017', 'w1121054018',
        'w1350910023']


def select(found):
    groups={key:dict(title='Naos · '+name,feature=refs[0],base=origin,
                     terrainBounds=FRAME,refs=refs,suppress=[])
            for key,(name,origin,refs) in SECTIONS.items()}
    ids=set(CONTEXT).union(*(g['refs'] for g in groups.values()))
    require(not ids.difference(found),'Missing features '+str(ids.difference(found)))
    features={id:found[id] for id in sorted(ids)}
    buildings=[id for id,f in features.items() if f['tags'].get('building')]
    streets=[id for id,f in features.items() if id.startswith('w') and f['tags'].get('highway')]
    require(len(buildings)==46,'Check the 46 roof and building rings')
    for id in buildings:
        ring=features[id]['points']
        require(len(ring)>=4 and ring[0]==ring[-1],id)
        require(sum(id in g['refs'] for g in groups.values())==1,id)
    tiles={}
    widths={}
    for tile in ('-2_2','-2_3','-1_2','-1_3','0_2','0_3'):
        path=ROOT/'public/city'/f'{tile}.json'
        if not path.is_file():continue
        host=json.loads(path.read_bytes())
        for key,width,bridge,points in host['roads']:
            k='w'+str(key)
            if k not in streets:continue
            require(k not in tiles and width>0,k)
            pts=features[k]['points']
            require(pts[0]==points[0] and pts[-1]==points[-1],k)
            tiles[k]=tile
            widths[k]=width
        for row in host['buildings']:
            k=str(row[0])
            if k.isdigit():k='w'+k
            if k not in buildings:continue
            require(k not in tiles,k)
            tiles[k]=tile
    # These two ways have no base surface in the city road tiles.
    estimates={'w1120835276':1.55, 'w885363180':3.2}
    require(set(buildings+streets)-set(tiles)==set(estimates),'Missing or duplicated paths')
    require(features['w1120835276']['tags'].get('highway')=='steps','Stairs')
    require(features['w885363180']['tags'].get('highway')=='track','Track')
    widths.update(estimates)
    return dict(pin=PIN,features=features,regions=groups,tiles=tiles,widths=widths,
                estimatedWidths=estimates,
                estimates='Elevation, entrances, materials, furniture, planting and roof shapes estimated.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf',type=Path,default=PBF)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    check_pause()
    with args.pbf.open('rb')as f:
        require(file_digest(f,'sha256').hexdigest()==PIN,'Unexpected snapshot')
    data=select(inventory(args.pbf,FRAME,(-6150,2150,1600,9200)))
    check_pause()
    path=ROOT/('models/skyline' if args.write else '.cache')/'naos.plan.json'
    require(not path.is_symlink(),'Plan path')
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print('Survey',len(data['features']),{k:len(v['refs'])for k,v in data['regions'].items()})


if __name__=='__main__':
    main()
