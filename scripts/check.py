"""Verify every generated tile plus stable sample points and height units."""
import json
from collections import Counter


from shapely import Point, Polygon, unary_union, STRtree
from city import OUT, height, xy

assert height({'height':"10'"}) == (3.05,'height')
assert height({'height':'23,5 m'}) == (23.5,'height')
assert height({'building:levels':'4','height':'unknown'}) == (12.8,'levels')
assert height({'building':'house','height':'0'}) == (5,'type')
manifest = json.loads((OUT/'manifest.json').read_text())
counts = Counter()
land = []
buildings = []
refs = []
for tile in manifest['tiles']:
    data = json.loads((OUT/tile['file']).read_text())
    assert set(data) == {'land','green','water','buildings','roads'}
    c = Counter(roads=len(data['roads']),land=len(data['land']))
    for ref,h,basis,rings in data['buildings']:
        c[basis] += 1
        assert ref[0] in 'wr' and ref[1:].isdigit() and 0<h<=400
        assert basis in {'height','type','levels'}
        poly = Polygon(rings[0],rings[1:])
        assert poly.is_valid,(ref,poly.bounds)
        buildings.append(poly)
        refs.append(ref)
    for outer,*holes in data['land']:
        p = Polygon(outer,holes)
        assert p.is_valid,p.bounds
        land.append(p)
    assert c == tile['counts']
    counts.update(c)
assert counts == manifest['counts']
assert {p.name for p in OUT.glob('*.json')} == {'manifest.json',*(t['file'] for t in manifest['tiles'])}
surface = unary_union(land)
for lon,lat,expected in [(-79.53535,8.95262,True),(-79.5184,8.98286,True),
                         (-79.50696,8.97545,True),(-79.521,8.958,False),
                         (-79.49,8.965,False)]:
    assert surface.covers(Point(*xy(lon,lat))) == expected,(lon,lat)
print('Verified',len(manifest['tiles']),'tiles, height parsing, counts, land and sea samples')

# Flag substantial coincident outlines for follow-up without silently dropping
# neighbouring structures, courtyards or parts with distinct OSM IDs.
index = STRtree(buildings)
hits = index.query(buildings)
pairs = []
for i,j in zip(*hits):
    if i >= j:
        continue
    a,b = buildings[i],buildings[j]
    if min(a.area,b.area) < .8*max(a.area,b.area):
        continue
    if a.intersection(b).area > .8*max(a.area,b.area):
        pairs.append((refs[i],refs[j]))
print('Footprint pairs with >80% mutual overlap:',len(pairs))
print(pairs[:10])
