# SPDX-License-Identifier: MIT
"""Survey plans for the area scenes listed in area_scenes.json.

Projected database © OpenStreetMap contributors, ODbL 1.0.
Run with --write to replace plans. Without it, compare them to the pinned
extract. Each building and street way keeps exactly one geometry owner.

Street scenes also get a layout: carriageway and sidewalk polygons computed
once for the whole area and divided between its scenes along shared seams.
Two neighbouring floors therefore meet without a gap or an overlap.
"""
import argparse
from hashlib import file_digest
import json
from math import ceil, floor

import osmium
from shapely import LineString, MultiPoint, Point, Polygon, STRtree, box, get_parts, union_all, voronoi_polygons

from calidonia_block import PBF, PIN, ROOT, check_pause, require
from cinta_inventory import inventory

ROWS = ROOT/'scripts/area_scenes.json'
KEYS = set('highway name surface footway leisure natural landuse barrier amenity '
           'tourism sport access artwork_type building building:levels height lanes '
           'width oneway service layer bridge covered shelter bench parking historic '
           'religion man_made waterway water railway'.split())


def load(tile):
    return json.loads((ROOT/f'public/city/{tile}.json').read_bytes())


def tiles(window):
    west, north, east, south = window
    return [f'{i}_{j}' for i in range(floor(west/2000), floor(east/2000)+1)
            for j in range(floor(north/2000), floor(south/2000)+1)
            if (ROOT/f'public/city/{i}_{j}.json').exists()]


def outlines(names):
    found, roads = {}, {}
    for name in names:
        tile = load(name)
        for ref, height, _, rings, *_ in tile['buildings']:
            found.setdefault(ref, (height, rings))
        for num, width, bridge, points in tile['roads']:
            roads.setdefault(f'w{num}', []).append((width, bridge, points))
    return found, roads


def versions(pbf, ids):
    """Version, date and tags of mapped relations."""
    found = {}
    wanted = {int(k[1:]) for k in ids}
    if wanted:
        for o in osmium.FileProcessor(str(pbf), osmium.osm.RELATION).with_filter(osmium.filter.IdFilter(wanted)):
            found[f'r{o.id}'] = o.version, o.timestamp.date().isoformat(), {t.k: t.v for t in o.tags}
    return found


def simple(shape, digits=2):
    """Rings with rounded points. Small scraps are dropped."""
    rows = []
    for g in get_parts(shape):
        if g.geom_type == 'Polygon' and g.area > .4:
            rows.append([[[round(a, digits), round(b, digits)] for a, b in ring.coords]
                         for ring in (g.exterior, *g.interiors)])
    return rows


def layouts(rows, found, built, roads):
    """Carriageways and sidewalks of one area, divided by nearest owned street."""
    solid = union_all([Polygon(r[0]).buffer(0) for _, r in built.values()])
    lines, widths, owner = {}, {}, {}
    for name, row in rows.items():
        for key in row['streets']:
            lines[key], owner[key] = LineString(found[key]['points']), name
            widths[key] = row.get('widths', {}).get(key) or min(roads[key][0][0], row.get('maxWidth', 6))
    plazas = {k: (name, Polygon(found[k]['points']).buffer(0)) for name, row in rows.items() for k in row.get('plazas', [])}
    open_ = union_all([g for _, g in plazas.values()]) if plazas else Polygon()
    reach = {k: max(r.get('reach', 7.5), widths[k]/2+2) for r in rows.values() for k in r['streets']}
    # Floors that an earlier scene already owns.
    taken = [Polygon(found[k]['points']).buffer(0) for r in rows.values() for k in r.get('avoid', [])]
    corridor = union_all([g.buffer(reach[k], join_style='round') for k, g in lines.items()]+[open_]).difference(
        union_all([solid.buffer(.02), *taken]))
    # Keep what a walker reaches from the street. Patios behind houses drop out.
    near = union_all([g.buffer(.5) for g in lines.values()]+[open_])
    corridor = union_all([g for g in get_parts(corridor) if g.intersects(near)])
    feet = {k for name, row in rows.items() for k in row.get('feet', [])}
    lane = union_all([g.buffer(widths[k]/2) for k, g in lines.items() if k not in feet])
    least = min((row.get('acera', 1.1) for row in rows.values()), default=1.1)
    road = lane.intersection(corridor).difference(solid.buffer(least, join_style='mitre')).difference(open_)
    # Round the corners where two kerbs meet.
    road = road.buffer(.6).buffer(-1.2).buffer(.6)
    road = road.union(lane.difference(solid.buffer(least)).difference(open_)).buffer(2.2).buffer(-2.2).intersection(corridor.buffer(-.5)).difference(open_)
    walk = corridor.difference(road)
    # Seams: each point belongs to the scene whose street is nearest.
    dots, who = [], []
    for k, g in lines.items():
        n = max(2, ceil(g.length/2.5))
        for i in range(n+1):
            p = g.interpolate(min(g.length-.3, max(.3, g.length*i/n)))
            dots.append(p)
            who.append(owner[k])
    cells = {name: [] for name in rows}
    tree = STRtree(dots)
    for cell in get_parts(voronoi_polygons(MultiPoint(dots), extend_to=corridor.buffer(30))):
        cells[who[int(tree.query_nearest(cell.representative_point())[0])]].append(cell)
    share, taken = {}, Polygon()
    for name, (k, g) in [(v[0], (k, v[1])) for k, v in plazas.items()]:
        share[name] = union_all([share.get(name, Polygon()), g])
    fixed = union_all(list(share.values())) if share else Polygon()
    for name in rows:
        share[name] = union_all([union_all(cells[name]).buffer(.001).difference(fixed), share.get(name, Polygon())])
        share[name] = share[name].difference(taken)
        taken = union_all([taken, share[name]])
    return {name: dict(road=simple(road.intersection(share[name])), walk=simple(walk.intersection(share[name])),
                       widths={k: widths[k] for k in rows[name]['streets']}) for name in rows}


def select(name, row, found, built, roads, relations, layout):
    chosen = row['streets']+row.get('refs', [])+row.get('plazas', [])+row.get('replaces', [])
    frame = box(*row['window'])
    near = {k: f for k, f in found.items() if k in chosen or frame.intersects(
        Point(f['points'][0]) if len(f['points']) == 1 else LineString(f['points']))}
    for key in chosen:
        if key[0] == 'r':
            require(key in built and key in relations, f'{name}: {key}')
            v, date, tags = relations[key]
            near[key] = dict(v=v, date=date, tags=tags, points=built[key][1][0])
    require(set(chosen) <= near.keys(), f'{name}: missing {set(chosen)-near.keys()}')
    features = {}
    for key in sorted(near):
        f = near[key]
        tags = {k: v for k, v in f['tags'].items() if k in KEYS}
        # Anonymous shops. Keep names for streets, parks and listed buildings.
        if key not in chosen and not ({'highway', 'leisure'} & tags.keys()):
            tags.pop('name', None)
        if tags or key in chosen:
            features[key] = dict(v=f['v'], date=f['date'], tags=tags, points=f['points'])
    out = dict(pin=PIN, scene=name, title=row['title'], issue=row['issue'], base=row['base'],
               window=row['window'], tiles=tiles(row['window']), feature=row['feature'],
               streets=row['streets'], refs=chosen, replaces=row.get('replaces', []),
               widths={k: roads[k][0][0] for k in row['streets']}, features=features)
    if layout:
        out['layout'] = layout
    return dict(out, attribution='© OpenStreetMap contributors, Geofabrik Panama 2026-12-26, '
                                 'https://opendatacommons.org/licenses/odbl/1-0/',
                estimates='Sidewalk widths, curbs, finishes, planting form and spacing, furniture, '
                          'lighting, storey heights and façade dimensions are estimated. '
                          'Features outside refs are clearance masks only.')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--only', nargs='+', help='scene ids or area names')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    check_pause()
    with PBF.open('rb') as f:
        require(file_digest(f, 'sha256').hexdigest() == PIN, 'Unexpected snapshot')
    everything = json.loads(ROWS.read_text())
    seen = {}
    for name, row in everything.items():
        for key in row['streets']+row.get('replaces', [])+row.get('plazas', []):
            require(key not in seen, f'{key} belongs to {seen.get(key)} and {name}')
            seen[key] = name
    for area in sorted({r['area'] for r in everything.values()}):
        if area.startswith('miguelito'):
            continue  # scripts/miguelito_plan.py
        rows = {k: r for k, r in everything.items() if r['area'] == area}
        picked = [k for k in rows if not args.only or k in args.only or area in args.only]
        if not picked:
            continue
        # The layout of a street scene depends on all streets of its area.
        floors = {k: r for k, r in rows.items() if r['streets']}
        scope = {**{k: rows[k] for k in picked}, **(floors if any(k in floors for k in picked) else {})}
        windows = list(zip(*[r['window'] for r in scope.values()]))
        union = [min(windows[0])-20, min(windows[1])-20, max(windows[2])+20, max(windows[3])+20]
        halo = [union[0]-2500, union[1]-2500, union[2]+2500, union[3]+2500]
        found = inventory(PBF, union, halo)
        built, roads = outlines(tiles(union))
        relations = versions(PBF, [k for r in scope.values() for k in r.get('replaces', []) if k[0] == 'r'])
        plan = layouts(floors, found, built, roads) if any(k in floors for k in picked) else {}
        for name in picked:
            data = select(name, rows[name], found, built, roads, relations, plan.get(name))
            path = ROOT/f'models/skyline/{name}.plan.json'
            out = json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n'
            check_pause()
            require(not path.is_symlink(), 'Plan path')
            if args.write:
                path.write_text(out)
            else:
                require(path.read_text() == out, f'{name}: survey changed')
            print(name, len(data['features']), 'features', len(data['refs']), 'refs', len(out), 'bytes')


if __name__ == '__main__':
    main()
