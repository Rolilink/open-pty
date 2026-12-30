"""Inventory of 3+ level sites in four named Panama City study areas.
Geometry © OpenStreetMap contributors, ODbL 1.0. Original code CC0.
"""
from pathlib import Path
import argparse
import json
from shapely import Point, Polygon, LineString, STRtree, get_parts, set_precision, union_all
import osmium
from centro_inventory import read_pbf, levels, REVIEW, NESTED, project
from calidonia_block import require, check_pause, ROOT, PIN
from city import rings, OUT
from calidonia_block import PBF

ISLANDS = {301023234:'Isla Oeste',554936615:'Isla Este'}
# Study edge near the Corredor Sur cut and bay. No administrative boundary
# is assumed. This intentionally includes the approaches to Avenida Italia.
PAITILLA = [(135,-522),(305,-591),(400,-791),(377,-1038),(622,-1088),
            (935,-984),(982,-553),(936,-410),(890,-246),(480,76),(154,119)]


def coverage(source):
    districts, axis, buildings, parts = read_pbf(source)
    lines, islands, ways = [], {}, []
    for i, way in enumerate(osmium.FileProcessor(source).with_locations()
            .with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))):
        if i % 50000 == 0:
            check_pause()
        if way.id in ISLANDS:
            islands[ISLANDS[way.id]] = Polygon([project(n.location) for n in way.nodes])
        if 'highway' in way.tags and way.tags.get('name')=='Avenida Nicanor de Obarrio':
            g = LineString([project(n.location) for n in way.nodes])
            if g.distance(Point(512,-1590)) < 2950:
                lines.append(g)
                ways.append([way.id,way.version])
    require(len(islands)==2 and lines,'Missing islands or Calle 50')
    calle = union_all(lines)
    peninsula = Polygon(PAITILLA)
    require(peninsula.is_valid,'Check Paitilla study edge')
    index = STRtree([g for _, g in parts.values()])
    keys = list(parts)
    records = {}
    for ref,(tags,p) in buildings.items():
        if ref in NESTED:
            continue
        c = p.representative_point()
        if not (-3150<c.x<3500 and -3920<c.y<2050):
            continue
        regions = []
        address = tags.get('addr:street','').lower().strip()
        for name, line, labels in [('Balboa',axis,('avenida balboa','av. balboa')),
                                 ('Calle 50',calle,('calle 50','avenida nicanor de obarrio'))]:
            d = round(p.distance(line),2)
            if d<=30 or (address in labels and d<=150):
                regions.append(name)
        if peninsula.covers(c):
            regions.append('Paitilla')
        for name,island in islands.items():
            if island.covers(c):
                regions.append(name)
        if not regions:
            continue
        selected={}
        for j in sorted(index.query(p,predicate='intersects')):
            part=keys[j]
            t,g=parts[part]
            fraction=g.intersection(p).area/g.area
            if fraction>=.98 or (REVIEW.get(part)==ref and fraction>.85):
                selected[part]=(t,g,fraction)
        count=max([levels(tags)]+[levels(t) for t,_,_ in selected.values()])
        require(count==int(count),f'Review fractional count {ref}')
        records[ref]=dict(name=tags.get('name',''),regions=regions,levels=int(count) or None,
                          tags=tags,balboa=round(axis.distance(p),2),calle=round(calle.distance(p),2),
                          center=[round(c.x,2),round(c.y,2)],area=round(p.area,2),
                          parts={k:dict(tags=t,share=round(f,4),
                             shapes=[rings(shape) for shape in get_parts(set_precision(g,.01))
                                     if shape.geom_type=='Polygon']) for k,(t,g,f) in selected.items()})
    return records,islands,ways


def plan(source):
    records, islands, ways = coverage(source)
    centre = json.loads((ROOT/'models/centro.json').read_text())
    require(centre['pin']==PIN, 'Rebuild Centro against this exact extract')
    held = json.loads((ROOT/'models/held.json').read_text())
    native = {ref:m['id'] for m in json.loads((ROOT/'models/native.json').read_text())
              if m['native'] not in held and m['generator'] not in held
              for ref in m.get('replaces', [])}
    omit = set(json.loads((ROOT/'models/parts.json').read_text())['omit'])
    blocks = json.loads((ROOT/'models/street_blocks.json').read_text())
    chosen = {}
    for name,block in blocks.items():
        for ref in block['sites']:
            require(ref not in chosen, f'Two blocks claim {ref}')
            chosen[ref]=name
    inventory, buildings = {}, {}
    for ref,r in sorted(records.items()):
        check_pause()
        n=r['levels']
        state='unknown' if not n else 'below' if n<3 else 'pending'
        if n and n>=3:
            if ref in native:
                state='individual'
            elif ref in centre['sites']:
                state='centro'
        if ref in chosen:
            block=chosen[ref]
            require(blocks[block]['region'] in r['regions'], f'Wrong region {ref}')
            obs=blocks[block].get('observed',{}).get(ref)
            if obs:
                require(state=='unknown' and not r['parts'] and ref not in native and ref not in centre['sites']
                        and obs['tiers']>=3 and obs['heightM']>0 and bool(obs['reason']), f'Check estimate {ref}')
                r=dict(r,observed=obs)
            require((obs or (state in ('pending','individual') and n and n>=3)) and ref not in omit,
                    f'Duplicate or out of scope {ref}')
            if state=='pending':
                state='street'
            buildings[ref]={**r,'model':native.get(ref),'district':block}
        inventory[ref]=dict(areas=r['regions'],version=r['tags']['version'],
                            levels=n,status=state,name=r['name'],center=r['center'])
    require(set(buildings)==set(chosen),'Unknown block site')
    found=set()
    for file in sorted(OUT.glob('*_*.json')):
        check_pause()
        for ref,h,basis,outline in json.loads(file.read_text())['buildings']:
            if ref not in buildings:
                continue
            require(ref not in found, f'Duplicate anchor {ref}')
            found.add(ref)
            if 'observed' in buildings[ref]:
                h,basis=buildings[ref]['observed']['heightM'],'visual estimate'
            buildings[ref].update(tile=file.stem,outline=outline,height=h,basis=basis)
    require(found==set(chosen),'Missing building tile')
    return dict(pin=PIN, nested={}, buildings=buildings, survey=inventory,
                criteria=dict(minimumLevels=3, corridorDistanceM=30, addressDistanceM=150,
                              calle50Ways=sorted(ways),paitillaStudyEdge=PAITILLA,
                              oceanReefIslandWays=ISLANDS))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf',type=Path,default=PBF)
    data=plan(parser.parse_args().pbf)
    check_pause()
    (ROOT/'.cache/streets-plan.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    print('Survey',len(data['survey']),'sites,',len(data['buildings']),'selected')
