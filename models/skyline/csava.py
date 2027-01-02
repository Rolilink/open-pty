# SPDX-License-Identifier: GPL-3.0-or-later
"""Casco Antiguo · Avenida Demetrio H. Brid and the side streets that climb from it to Plaza Mayor.

Mapped (OpenStreetMap): centre lines of Calle 5a, 6a and 7a Oeste and of Avenida Brid, every building edge,
the walled car park, the open lot on Calle 7a, the driveway to the sea and two trees beside it.
Observed (Mapillary 2015 to 2026, a 2018 aerial photograph on Wikimedia Commons): red pavers laid across the street,
herringbone at the mouths on Avenida A, chipped yellow kerbs, the white kerb of Calle 6a, slab walks with dark
wall feet, covers in grey collars, grates, iron lanterns, bowl planters, garage aprons between rounded kerb
islands, the ochre terrace with brick coping, the car park wall with chain link and its gate, the grey car park
slab with its dark wall, the old house front on Calle 7a with its slab and brackets, planting.
Inferred: all sizes and levels, Calle 5a south of its first ten metres, today's state of Calle 7a south and of
most of Avenida Brid, the spacing of openings in the lot front, the street side of the dark wall, and the sea end
of Calle 5a. OpenStreetMap maps the lot behind the old front as brownfield, so the front is its state of 2015.
The mapped street gaps are narrower than in the photographs. Walk and road widths are scaled to fit them.
No lettering, brand or vehicle is reproduced.
"""
from bisect import bisect
from math import acos, atan2, ceil, cos, dist, exp, hypot, pi, sin, tan, tau
from pathlib import Path
from random import Random
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import (LineString, MultiPoint, Point, Polygon, STRtree, box, get_parts, line_merge,  # noqa: E402
                     polygonize, prepare, set_precision, unary_union, union_all, voronoi_polygons)
from shapely.ops import substring  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, ROOT, WALK, Frame, Scene, axis, blend, lines, polygons, shift, smooth  # noqa: E402
from street_section import merge  # noqa: E402

scene = Scene(__file__, 1598)
rng = scene.rng
points = {k: [tuple(p) for p in scene.data[k]['points']] for k in scene.plan['streets']}


def shapes(rows):
    return union_all([Polygon(r[0], r[1:]).buffer(0) for r in rows])


# Colours ---------------------------------------------------------------------
LAID = ('Ground', '8f5d50', 'block')              # running bond, long side across the street
FISH = ('Ground', '8a584b', 'brick')              # 45 degree herringbone
PARKED = ('Ground', '97594a', 'block')            # redder strip under the parked cars
LANE = ('Ground', '96675a', 'block')              # paler worn lane
GUTTER = ('Ground', '624942', 'block')            # damp foot of the kerb
FRESH = [('Ground', c, 'block') for c in ('9f6455', '80544a', '97685d', 'a86f62')]
DARKPATCH = [('Ground', c, 'broom') for c in ('57504b', '625a54', '4f4945')]
CEMENT = [('Ground', c, 'broom') for c in ('8f897c', '888275', '979184', '827d72', '8b8679')]
PALE = [('Ground', c, 'broom') for c in ('a49d8f', 'aba496', '9c9587', 'a19888')]
MOSSY = [('Ground', c, 'broom') for c in ('77756a', '7f7c70', '6f6f63', '7a766b')]
COLLAR, IRON = ('Ground', '7b726c', 'plain'), ('Ground', '55544f', 'tactile')
GRATE, STEEL = ('Ground', '5a5954', 'grate'), ('Ground', '6e6a66', 'plain')
LAWN, SOIL = ('Ground', '5f7f43', 'grass'), ('Ground', '5d4733', 'soil')
DIRT, RUBBLE = ('Ground', '7a6b57', 'soil'), ('Ground', '8d8375', 'plain')
LOT = [('Ground', c, 'broom') for c in ('8f8f8b', '878782', '989892')]
YELLOW = ('d2a62e', 'c9a032', 'c59c35', 'bd963c', 'ab8c4e')
WHITE = ('dcdad2', 'd2cfc5', 'c8c4b8')
BARE = ('8f877a', '857f73', '9a9285')
BLACK, DARK, GALV = ('Metal', '23272b'), ('Metal', '2c3033'), ('Metal', '8d9294')
RED, LAMP, GREEN = ('Metal', 'a8322b'), ('Metal', 'e6dcb8'), ('Metal', '24503f')
WHITEWASH = ('Concrete', 'd5d8da')
OCHRE, COPING = ('Ground', 'b87832', 'plain'), ('Ground', '9c5f55', 'block')
TIMBER = ('Metal', '4b3a2e')

# Plan ------------------------------------------------------------------------
layout = scene.plan['layout']
road0, walk0 = shapes(layout['road']), shapes(layout['walk'])
whole = merge(road0, walk0.buffer(.002)).buffer(.01).buffer(-.01)
others, other_walks = [], []
for file in sorted((ROOT/'models/skyline').glob('cs*.plan.json')):
    if file.name != 'csava.plan.json':
        plan = json.loads(file.read_text())
        others.append(shapes(plan['layout']['road']+plan['layout']['walk']))
        other_walks.append(shapes(plan['layout']['walk']))
seam = whole.boundary.intersection(union_all(others).buffer(.08))
prepare(seam)

# One straight paving axis per street segment.
AXES = dict(brid=[(-1751.64, 2096.13), (-1638.33, 2110.02)], siete_s=[(-1662.11, 2041.95), (-1668.9, 2106.27)], seis_s=[(-1632.19, 2047.08), (-1640.37, 2127.83)],
            cinco=[(-1601.57, 2048.18), (-1606.98, 2114.99)], seis_n=[(-1632.08, 2045.01), (-1628.35, 2008.29)], seis_n2=[(-1628.35, 2008.29), (-1625.71, 1977.19)],
            siete_n=[(-1662.11, 2041.95), (-1656.42, 1976.62)], siete_p=[(-1656.42, 1976.62), (-1649.93, 1965.19)])
axes = {k: LineString(v) for k, v in AXES.items()}
seeds, owners = [], []
for key, line in axes.items():
    n = max(1, round(line.length/2))
    for k in range(n):
        seeds.append(line.interpolate((k+.5)/n, normalized=True))
        owners.append(key)
tree = STRtree(seeds)
cells = {k: [] for k in axes}
for cell in get_parts(voronoi_polygons(MultiPoint(seeds), extend_to=whole.buffer(30))):
    cells[owners[int(tree.query_nearest(cell.representative_point())[0])]].append(cell)
zones = {k: union_all(v).buffer(.0005) for k, v in cells.items() if v}
BA = axis(*AXES['brid'])
bp = lambda u, v: shift(AXES['brid'][0], BA, u, v)


def street_of(x, z):
    return owners[int(tree.nearest(Point(x, z)))]


def heading(x, z):
    """Direction of the nearest street."""
    return axis(*AXES[street_of(x, z)])


def offset(x, z, key):
    """Metres to the right of a street axis that runs down the list."""
    p, a = AXES[key][0], axis(*AXES[key])
    return (z-p[1])*a[0]-(x-p[0])*a[1]


def brid_z(x):
    return 2096.13+(x+1751.64)*.1226


def quad(x, z, a, length, width, u=0, v=0):
    """Rectangle centred on a point, length along a."""
    return Polygon([shift((x, z), a, u+i*length/2, v+j*width/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def pieces(shape, cuts):
    """Cut a polygon by lines. Returns its parts."""
    out = []
    for poly in polygons(shape):
        near = [c for c in cuts if c.intersects(poly)]
        if not near:
            out.append(poly)
            continue
        net = unary_union([poly.boundary, *near])
        out += [g for g in polygonize(list(get_parts(net))).geoms if poly.contains(g.representative_point())]
    return out


# Ground behind walls: open lot on 7a, car park, terrace, alley and the concrete ends by the sea.
LOT_WALL = [(-1667.75, 2070.05), (-1670.9, 2100.9), (-1678.49, 2100.05)]
lot = whole.intersection(Polygon([(-1667.75, 2069.0), (-1670.9, 2100.9), (-1678.49, 2100.05), (-1682, 2096), (-1676, 2069)]))
PARK_WALL = [(-1696.35, 2107.25), (-1692.78, 2107.55), (-1674.27, 2109.88), (-1668.99, 2110.61), (-1643.74, 2113.65), (-1645.45, 2133.75)]
park = whole.intersection(Polygon([*PARK_WALL[:5], (-1644.2, 2118.6), (-1645, 2121), (-1700, 2114)]))
# The rest of the mapped car park, up to the rocks. The round trees stand in a strip of earth along its sea side.
SHORE = [(-1694.93, 2129.72), (-1687.58, 2132.81), (-1667.09, 2162.05)]
ring = merge(Polygon([*PARK_WALL[1:5], (-1645.49, 2134.11), (-1647.53, 2151.53), *SHORE[::-1]]),
             Polygon([(-1696.25, 2107.1), (-1698.4, 2131.3), SHORE[0], PARK_WALL[1]])).intersection(box(-1700, 2100, -1640, 2157.6))
ring = ring.difference(merge(whole, scene.buildings.buffer(.02)))
verge = ring.intersection(LineString(SHORE).buffer(2.7)).buffer(-.01)
park = merge(park, ring.difference(verge))
# Cracked yard between the dark wall, the house on the corner and the house by the sea, round the mapped tree.
yard = Polygon([(-1643.7, 2112.9), (-1645.45, 2134.0), (-1627.83, 2123.93), (-1626.4, 2118.4), (-1635.9, 2117.6), (-1636.2, 2116)]).difference(merge(whole, park, scene.buildings))
yard = max(polygons(yard), key=lambda g: g.area)
T0, T1 = -1749.3, -1739.0
sea_side = whole.intersection(Polygon([(-1753, 2098.2), (T1, 2099.6), (T1-.25, 2106), (-1753.4, 2106)])).intersection(walk0)
notch = sea_side.intersection(box(-1754, 2095, T0, 2107))
terrace = max(polygons(sea_side.difference(notch.buffer(.002))), key=lambda g: g.area)
notch = max(polygons(sea_side.difference(terrace)), key=lambda g: g.area)
alley = whole.intersection(Polygon([(-1717.9, 2103.05), (-1714.9, 2104.05), (-1716, 2109), (-1718.4, 2109)]))
fixed = merge(lot, park, terrace, notch, alley)
street = merge(*[g for g in polygons(whole.difference(fixed.buffer(.004))) if g.area > .5])
inner = merge(terrace, notch)
prepare(inner)


def target(x, z, a):
    """Sidewalk width in metres beside a wall that runs along a, read from photos and scaled to the room the map leaves."""
    key = street_of(x, z)
    if abs(a[0]) > abs(a[1]):
        if 2095 < z < 2113 and x < -1630:
            key = 'brid'
        elif z < 2053 and not key == 'siete_p':
            return 1.15
    if inner.distance(Point(x, z)) < .05 or x > -1645 and x < -1630 and z > 2116.4 or z > 2115.4 and x > -1620 or x < -1610.1 and x > -1620 and z > 2112:
        return 0
    if key == 'brid':
        if z < brid_z(x):
            return 1.45 if x > -1667 else 1.12
        return 0 if x > -1644.6 and x < -1637 else 1.3 if x > -1692.9 else 1.0
    if key == 'siete_s':
        return .47 if offset(x, z, key) < 0 else .8 if z > 2069.95 else .45
    if key == 'seis_s':
        if z > 2111 and x < -1641:
            return 0
        return 1.06 if offset(x, z, key) < 0 else 1.05
    if key == 'cinco':
        return .55 if offset(x, z, key) < 0 else .5
    if key.startswith('seis_n'):
        return 1.0 if offset(x, z, key) > 0 else .85
    if offset(x, z, key) < 0 and z < 1983.5:
        return 1.6
    return .62 if offset(x, z, key) > 0 else .95


# Corners: the walk runs from its seam with the next scene round the corner of the house.
CORNERS = ((-1664.7, 2033.9, .95), (-1660.0, 2033.9, .62), (-1634.2, 2036.2, .85), (-1629.05, 2038.2, 1.0), (-1664.05, 2045.1, .45), (-1661.55, 2044.1, .47),
           (-1635.0, 2047.6, 1.06), (-1630.15, 2048.2, 1.05), (-1603.3, 2050.5, .5), (-1600.65, 2051.4, .55), (-1629.25, 1981.6, .85), (-1623.7, 1983.0, 1.0),
           (-1655.2, 1979.2, .7), (-1658.1, 1966.0, 1.5), (-1742.8, 2092.75, 1.12))
# The plaza scene starts its walk a metre further south than the map's corner.
ends = [g.buffer(.001) for g in lines(line_merge(seam.intersection(walk0.buffer(.02)).difference(box(-1651, 1973, -1649, 1974.6)))) if g.length > .1]
corners = []
for x, z, r in CORNERS:
    p = Point(x, z)
    side = merge(*[g for g in ends if g.distance(p) < min(h.distance(p) for h in ends)+.5])
    corners.append(merge(side, p.buffer(r, quad_segs=6)).convex_hull)


def margin(ring):
    """Strip inside a wall line whose width follows target()."""
    line, parts, last = LineString(ring), [], None
    n = max(3, ceil(line.length/.5))
    for i in range(n+1):
        p = line.interpolate(line.length*i/n)
        u, v = (line.interpolate(min(line.length, max(0, line.length*i/n+d))).coords[0] for d in (-.05, .05))
        gap, w = seam.distance(p), target(p.x, p.y, axis(u, v))
        if gap < .25 or not w:
            last = None
            continue
        disc = p.buffer(w, quad_segs=6)
        parts.append(merge(last, disc).convex_hull if last is not None else disc)
        last = disc
    return union_all(parts)


strips = [margin(r.coords) for g in polygons(street) for r in (g.exterior, *g.interiors)]
strips_all = merge(*strips)
near_seam, tight = seam.buffer(1.0), seam.buffer(.02)
walk = merge(merge(*strips, *corners).intersection(street).difference(tight), walk0.intersection(tight).intersection(street)).buffer(.02).buffer(-.02)
# Garage aprons cut the walk between rounded kerb islands.
GATE = quad(*bp(80.6, 4.1), BA, 5.0, 5)
GARAGES = [quad(*bp(u, 3.9), BA, n, 5) for u, n in ((38.6, 2.9), (45.0, 2.9))]+[GATE]
SIDE = [quad(*shift(AXES['siete_n'][0], axis(*AXES['siete_n']), 2041.95-2010.6, 2.0), axis(*AXES['siete_n']), 9.6, 3.2)]
cut = merge(*GARAGES, *SIDE)
body = merge(walk, scene.buildings.intersection(walk.buffer(4))).difference(cut)
tidy = body.buffer(-.34).buffer(.34)
walk = merge(walk.difference(cut.buffer(1.2)), tidy.intersection(walk).intersection(cut.buffer(1.2))).buffer(.01).buffer(-.01)
aprons = merge(*strips).intersection(street).intersection(cut.buffer(.8)).difference(walk).buffer(-.03).buffer(.03)
walk = merge(walk, notch)
ground_all = merge(street, notch)
road = ground_all.difference(walk)
road = merge(road.difference(near_seam).buffer(-.4).buffer(.4), road.intersection(near_seam), aprons).buffer(.03).buffer(-.03)
road = set_precision(road, .002).buffer(0)
road = merge(road, road.difference(cut.buffer(1.5)).buffer(.9).buffer(-.9).difference(merge(near_seam, notch))).intersection(ground_all)
road = set_precision(merge(*[g for g in polygons(road) if g.area > 1.5]), .002).buffer(0)
walk = ground_all.difference(road).buffer(-.03).buffer(.03)
walk = merge(*[g for g in polygons(walk) if g.area > .6]).intersection(ground_all)
road = ground_all.difference(walk).buffer(-.03).buffer(.032)
road = merge(*[g for g in polygons(road) if g.area > 1.5]).intersection(ground_all)
walk = merge(*[g for g in polygons(ground_all.difference(road)) if g.area > .05])


def fillet(points):
    """Polyline with round corners. The third number of a corner is its radius."""
    out = [points[0][:2]]
    for i in range(1, len(points)-1):
        p, (qx, qz, r), s = points[i-1][:2], points[i], points[i+1][:2]
        q = qx, qz
        a, b = axis(q, p), axis(q, s)
        half = acos(max(-1, min(1, a[0]*b[0]+a[1]*b[1])))/2
        reach = min(r/tan(half), dist(p, q)*(.98 if i == 1 else .5), dist(q, s)*(.98 if i == len(points)-2 else .5))
        r = reach*tan(half)
        m = axis((0, 0), (a[0]+b[0], a[1]+b[1]))
        c = shift(q, m, r/sin(half))
        lo, hi = (shift(q, d, reach) for d in (a, b))
        t0, t1 = atan2(lo[1]-c[1], lo[0]-c[0]), atan2(hi[1]-c[1], hi[0]-c[0])
        turn = (t1-t0+pi) % tau-pi
        n = max(2, ceil(abs(turn)*r/.1))
        out += [(c[0]+r*cos(t0+turn*k/n), c[1]+r*sin(t0+turn*k/n)) for k in range(n+1)]
    return LineString([*out, points[-1][:2]])


def even(line, step=.08, sigma=.11):
    """Kerb line with evenly spaced points and no kinks. Its ends stay."""
    n = max(3, ceil(line.length/step))
    pts = [line.interpolate(i/n, normalized=True).coords[0] for i in range(n+1)]
    k = ceil(3*sigma/step)
    out = []
    for i, p in enumerate(pts):
        m = min(k, i, n-i)
        w = [exp(-(j*step/sigma)**2/2) for j in range(-m, m+1)]
        out.append(tuple(sum(a*pts[i+j][c] for a, j in zip(w, range(-m, m+1)))/sum(w) for c in (0, 1)))
    return LineString(out).simplify(.004)


# Kerbs redrawn by hand: one simple arc per corner and long tapers where a building line steps.
# An end with 0 joins the kept kerb. An end without a number runs out over the seam or into a wall.
RECUT = [
    [(-1602.98, 2053.2, 0), (-1602.69, 2049.85, 1.2), (-1603.9, 2049.25)],                                     # 5a, west mouth
    [(-1601.4, 2054.2, 0), (-1601.06, 2050.2, 1.1), (-1599.5, 2050.35)],                                       # 5a, east mouth
    [(-1606.77, 2099.2, 0), (-1607.07, 2102.8, 14), (-1608.71, 2111, 14), (-1609.0, 2114.3, .6), (-1610.8, 2113.3)],
    [(-1606.35, 2112.8, 0), (-1606.6, 2115.7, .45), (-1605.3, 2115.9)],
    [(-1634.36, 2051.4, 0), (-1633.96, 2047.28, 1.6), (-1634.6, 2045.6)],                                      # 6a south, west mouth
    [(-1631.5, 2052, 0), (-1631.1, 2047.2, 1.0), (-1629.4, 2047.32)],                                       # 6a south, east mouth
    [(-1638.9, 2099.2, 0), (-1639.5, 2105.26, 1.25), (-1644, 2104.82, 0)],                                     # 6a and Brid
    [(-1636.75, 2113.9, 0), (-1637.03, 2117.0, .6), (-1635.2, 2117.05)],
    [(-1663.95, 2048.5, 0), (-1663.51, 2043.9, 1.0), (-1664.8, 2043.35)],                                      # 7a south, west mouth
    [(-1662.33, 2047.7, 0), (-1661.87, 2042.95, 1.0), (-1660.2, 2043.1)],                                      # 7a south, east mouth
    [(-1665.4, 2063.6, 0), (-1665.95, 2069.4, 70), (-1669.22, 2092, 70), (-1669.63, 2096.2, 0)],              # taper to the lot
    [(-1669.6, 2096, 0), (-1670.21, 2102.1, 1.25), (-1675, 2101.56, 0)],                                       # 7a and Brid, west
    [(-1667.3, 2096.2, 0), (-1667.95, 2102.49, 1.25), (-1663, 2102.97, 0)],                                    # 7a and Brid, east
    [(-1743.5, 2093.86, 0), (-1747.7, 2093.4, 2.5), (-1749.5, 2092.7)],                                        # towards Calle 8va
    [(-1735, 2099.52, 0), (-1738.75, 2099.0, 1.15), (-1739.25, 2101.2)],                                       # old house and terrace
    [(-1699, 2105.3, 0), (-1690.5, 2106.54, 0)],
    [(-1648.5, 2111.78, 0), (-1643.0, 2112.45, 1.15), (-1643.12, 2114.95, .5), (-1644.9, 2114.95)],            # corner of the car park
    [(-1663.21, 2029, 0), (-1663.72, 2034.6, 3), (-1665.9, 2038.76)],                                          # 7a north at Avenida A
    [(-1660.25, 2029, 0), (-1660.72, 2034.3, 2.5), (-1657.82, 2039.34)],
    [(-1632.77, 2030, 0), (-1633.37, 2036.7, 3), (-1635.6, 2041.73)],                                          # 6a north at Avenida A
    [(-1629.29, 2031, 0), (-1629.98, 2038.2, 2.5), (-1627.8, 2042.3)],
    [(-1628.75, 1985.5, 0), (-1628.32, 1981.01, 2), (-1629.61, 1979.97)],                                      # 6a at the plaza
    [(-1624.9, 1985.2, 0), (-1624.6, 1982.45, 1.3), (-1622.2, 1981.14)],
    [(-1660.05, 1993.5, 0), (-1657.85, 1972, 12), (-1655.98, 1963.9, 5), (-1655.87, 1962.3)],                  # 7a at the plaza
    [(-1656.3, 1985, 0), (-1655.72, 1978.75, 1.5), (-1650.7, 1974.75, 2), (-1649.5, 1974.75)]]
facade = street.boundary.difference(merge(notch, terrace).buffer(.05))
raw = union_all([g.boundary.intersection(road.buffer(.03)) for g in polygons(walk)]).difference(merge(seam.buffer(.05), facade.buffer(.05)))
chains = [g for g in lines(line_merge(raw)) if g.length > .5]
for path in RECUT:
    joins = [Point(p[:2]) for p in (path[0], path[-1]) if len(p) == 3]
    i = min(range(len(chains)), key=lambda i: sum(chains[i].distance(p) for p in joins))
    line = chains.pop(i)
    assert all(line.distance(p) < .25 for p in joins), path
    line = substring(line, 0, line.length)
    s = line.project(joins[0])
    if len(joins) == 2:
        e = line.project(joins[1])
        if s > e:
            line = line.reverse()
            s, e = line.length-s, line.length-e
        tail = list(substring(line, e, line.length).coords)
    else:
        # The free end replaces the nearer end of the old kerb.
        if Point(line.coords[0]).distance(Point(path[-1][:2])) < Point(line.coords[-1]).distance(Point(path[-1][:2])):
            line = line.reverse()
            s = line.length-s
        tail = [path[-1][:2]]
    head = list(substring(line, 0, s).coords)
    bend = fillet([(*head[-1], 0), *path[1:-1], (*tail[0], 0)])
    chains.append(LineString([*head[:-1], *bend.coords, *tail[1:]]))


def stretch(line, d=.12):
    """Run both ends on, so the kerb meets walls and seams."""
    p = list(line.coords)
    return LineString([shift(p[0], axis(p[1], p[0]), d), *p, shift(p[-1], axis(p[-2], p[-1]), d)])


chains = [even(stretch(g)) for g in chains]
old, net = road, unary_union([ground_all.boundary, *chains])
road = union_all([f for f in polygonize(list(get_parts(net))).geoms if f.intersection(old).area > .5*f.area]).intersection(ground_all)
walk = ground_all.difference(road)
chains = [max(lines(g.intersection(ground_all.buffer(.004))), key=lambda h: h.length) for g in chains]
aprons = aprons.buffer(.06).intersection(strips_all).intersection(cut.buffer(.8)).intersection(road)
# Concrete floors at road level: the passage south of Brid and the sea end of Calle 5a.
passage = road.intersection(Polygon([(-1646, 2111.75), (-1630, 2113.7), (-1630, 2120), (-1646, 2120)]))
quay = road.intersection(box(-1616, 2113.2, -1600, 2124))
solid = union_all([walk, terrace])
wall_line = street.boundary.difference(merge(seam.buffer(.3), road.buffer(.25)))
prepare(wall_line)
for g in (road, walk, solid, terrace, notch, whole, lot, park, verge, yard, passage, quay, aprons, alley):
    prepare(g)


class Weave:
    """Paving coordinates with the long side of the unit along or across the street."""
    def __init__(self, line, across=False, scale=1):
        self.frame, self.across, self.scale = Frame(line), across, scale

    def unwrap(self, face):
        pairs = [(u*self.scale, v*self.scale) for u, v in self.frame.unwrap(face)]
        return [(v, u) for u, v in pairs] if self.across else pairs


def lay(part, color, shape, height, weave=None, offset=0, fine=None, size=5):
    """Scene.sheet with any paving direction."""
    for poly in polygons(shape):
        west, north, east, south_ = poly.bounds
        for i in range(int(west//size), int(east//size)+1):
            for j in range(int(north//size), int(south_//size)+1):
                cell = box(i*size, j*size, i*size+size, j*size+size)
                if not poly.intersects(cell):
                    continue
                n = 4 if fine is not None and fine.intersects(cell) else 1
                for a in range(n):
                    for b in range(n):
                        s, x, z = size/n, (i+a/n)*size, (j+b/n)*size
                        for tri in ([(x, z), (x+s, z), (x, z+s)], [(x+s, z), (x+s, z+s), (x, z+s)]):
                            for piece in polygons(Polygon(tri).intersection(poly)):
                                scene._facets(part, color, piece, height, weave, offset)


# Levels ----------------------------------------------------------------------
edge_lines = chains+[g for g in lines(terrace.boundary.intersection(road.buffer(.03))) if g.length > .3]
edge = union_all(edge_lines)
prepare(edge)
MUSEUM = Polygon([(-1627, 1980), (-1618, 1980), (-1626, 2042), (-1631.4, 2042)])


def lift(x, z):
    """Kerbs stand a little higher than the shared sidewalk level, and much higher by the old house on Brid."""
    f = smooth((seam.distance(Point(x, z))-.9)/3)
    if not f:
        return 0
    k = .025
    if 2097 < z < 2110 and z > brid_z(x):
        if x < -1722:
            k += .1*(1-smooth((x+1737)/13))
        elif -1669 < x < -1651:
            k -= .075*smooth((x+1669)/3)*smooth((-1651-x)/3)
    elif MUSEUM.contains(Point(x, z)):
        k += .03
    return k*f


walk_y = lambda x, z: scene.walk_y(x, z)+lift(x, z)


def apron_y(x, z):
    """Garage apron: flush with the pavers, rising to the sill."""
    p = Point(x, z)
    d, e = wall_mask.distance(p), pavers.distance(p)
    return scene.road_y(x, z)+.012+.1*smooth(1-d/max(.2, d+e))


wall_mask = street.boundary.intersection(aprons.buffer(.05))
pavers = road.difference(aprons)
prepare(pavers)
PROFILE = [(0, .44), (4, .40), (8, .33), (11, .28)]


def table(rows, u):
    """Piecewise straight profile."""
    for (a, p), (b, q) in zip(rows, rows[1:]):
        if u <= b:
            return p+(q-p)*max(0, u-a)/(b-a)
    return rows[-1][1]


def terrace_y(x, z):
    u = (x-AXES['brid'][0][0])*BA[0]+(z-AXES['brid'][0][1])*BA[1]
    return scene.ground(*bp(u, 3.2))+ROAD+table(PROFILE, u-2.4)


lot_out = lot.boundary.difference(merge(street, LineString(LOT_WALL)).buffer(.3)).difference(scene.buildings.buffer(.3))
park_out = merge(park, verge.buffer(.02)).boundary.difference(merge(street, yard, LineString(PARK_WALL)).buffer(.3)).difference(scene.buildings.buffer(.3))


def lot_y(x, z):
    return scene.ground(x, z)+.1+.42*smooth(lot_out.distance(Point(x, z))/2.5)


def park_y(x, z):
    return scene.ground(x, z)+ROAD+.035             # just above the mapped drive behind the gate


def verge_y(x, z):
    return scene.ground(x, z)+.4


LEVELS = [(terrace, terrace_y), (walk, walk_y), (aprons, apron_y), (road, scene.road_y), (alley, scene.walk_y), (lot, lot_y), (park, park_y),
          (yard, scene.road_y), (verge, verge_y)]


next_walks = union_all(other_walks)
prepare(next_walks)


def level(x, z):
    """Finished floor anywhere in the scene."""
    p = Point(x, z)
    for shape, height in LEVELS:
        if shape.distance(p) < .004:
            return height(x, z)
    if whole.distance(p) < .2:
        return walk_y(x, z)
    return scene.walk_y(x, z) if next_walks.distance(p) < .004 else scene.ground(x, z)


def footing(x, z):
    """Level under a pot on a sidewalk, also where the walk belongs to the next scene."""
    h = level(x, z)
    assert abs(h-scene.walk_y(x, z)) < .05, f'The pot at {x:.2f}, {z:.2f} does not stand on the walk'
    return h


def span(key, s, shape, side=None):
    """Interval of a floor across a street at the station with z (x for Brid) equal to s."""
    line = axes[key]
    if key == 'brid':
        p = line.interpolate((s-AXES[key][0][0])/BA[0])
    else:
        (x0, z0), (x1, z1) = AXES[key]
        p = Point(x0+(x1-x0)*(s-z0)/(z1-z0), s)
    a = axis(*AXES[key])
    west = a[1] < 0 or key == 'brid'               # fractions run west to east, north to south
    ends = [shift((p.x, p.y), a, 0, v) for v in ((-9, 9) if west else (9, -9))]
    cross = LineString(ends)
    hits = [g for g in get_parts(cross.intersection(shape)) if g.geom_type == 'LineString' and g.length > .1]
    if side is not None:
        hits = [g for g in hits if (cross.project(g.centroid) > 9) == bool(side)]
    return min(hits, key=p.distance) if hits else None


def on_road(key, s, t):
    g = span(key, s, road)
    return g.interpolate(t, normalized=True).coords[0]


def on_walk(key, s, side, t):
    """t runs from the wall (0) to the kerb (1). side 0 is west or north, 1 is east or south."""
    g = span(key, s, walk, side)
    return g.interpolate(1-t if side else t, normalized=True).coords[0]


def kerbspot(x, z, inset=.3):
    """Point set back from the nearest kerb. The axis turns +v to the carriageway."""
    p = Point(x, z)
    line = min(edge_lines, key=p.distance)
    q, a = Frame(line).at(line.project(p))
    for d in (a, (-a[0], -a[1])):
        if road.distance(Point(shift(q, d, 0, .12))) < .02:
            a = d
            break
    return shift(q, a, 0, -inset), a


wall_lines = [g for g in lines(line_merge(wall_line)) if g.length > .3]


def wallspot(x, z, inset=.22):
    """Point just off the nearest wall. The axis turns +v to the street."""
    p = Point(x, z)
    line = min(wall_lines, key=p.distance)
    q, a = Frame(line).at(line.project(p))
    for d in (a, (-a[0], -a[1])):
        if street.contains(Point(shift(q, d, 0, .15))):
            a = d
            break
    return shift(q, a, 0, inset), a


scene.detail = merge(aprons.buffer(.6), notch.buffer(.3))
prepare(scene.detail)

# Carriageway -----------------------------------------------------------------
calzada = scene.part('Suelo', 'Near Calzada de adoquín')
remiendos = scene.part('Suelo', 'Near Remiendos y cunetas')
plain_floor = merge(passage, quay, aprons)
laid = road.difference(plain_floor)
MOUTHS = [('siete_s', 2044.5, -1), ('siete_n', 2038.2, 1), ('seis_s', 2047.6, -1), ('seis_n', 2040.3, 1), ('cinco', 2050.2, -1)]
fish, borders = [], []
for key, s, way in MOUTHS:
    a = axis(*AXES[key])
    x = AXES[key][0][0]+(AXES[key][1][0]-AXES[key][0][0])*(s-AXES[key][0][1])/(AXES[key][1][1]-AXES[key][0][1])
    c = (x, s)
    side = 1 if a[1]*way > 0 else -1
    fish.append(quad(*c, a, 8, 24, side*4))
    # One straight course from kerb to kerb, without stubs at the seam.
    rows = polygons(quad(*c, a, .22, 12, -side*.11).intersection(laid).difference(seam.buffer(.25)))
    borders.append(min(rows, key=Point(c).distance))
fish = merge(*fish).intersection(laid)
border = merge(*borders)
gutter = laid.intersection(solid.buffer(.2)).difference(quay)
stripes = merge(quad(*bp(64, -2.1), BA, 92, 1.9), quad(*shift(AXES['seis_s'][0], axis(*AXES['seis_s']), 29, 1.15), axis(*AXES['seis_s']), 46, 1.5),
                quad(*shift(AXES['seis_n'][0], axis(*AXES['seis_n']), 33, -1.3), axis(*AXES['seis_n']), 44, 1.3)).intersection(laid).difference(gutter)
worn = merge(*[line.buffer(.55, cap_style='flat') for k, line in axes.items() if k != 'siete_p']).buffer(-.02).intersection(laid).difference(merge(fish, border, stripes, gutter))
ROADSIDE = [('cinco', 2053.2, .78, 1.1, .8, 0), ('cinco', 2056.3, .35, 1.2, .8, 1), ('cinco', 2060.4, .55, 1.0, .7, 2), ('cinco', 2083, .4, 1.3, .7, 0),
            ('cinco', 2101, .6, 1.0, .8, 1), ('siete_s', 2046.2, .32, 1.2, .8, 0), ('siete_s', 2045.8, .8, .5, .45, 2), ('seis_s', 2049.9, .5, 1.6, 1.5, 0),
            ('seis_s', 2086, .5, .6, .6, 1), ('seis_s', 2087.4, .44, .5, .5, 2)]
mends = []
for key, s, t, n, w, tone_ in ROADSIDE:
    x, z = on_road(key, s, t)
    mends.append((quad(x, z, heading(x, z), n, w).intersection(laid).difference(gutter), DARKPATCH[tone_]))
x, z = on_road('brid', -1672, .55)
mends.append((quad(x, z, BA, 2.5, 1.5).intersection(laid), ('Ground', 'a59c8f', 'broom')))
x, z = on_road('siete_s', 2044.9, .5)
mends.append((quad(x, z, heading(x, z), .7, 1.0).intersection(laid).difference(gutter), FRESH[3]))
west, north, east, bottom = road.bounds
tries = 0
while len(mends) < 50 and tries < 4000:
    tries += 1
    x, z = rng.uniform(west, east), rng.uniform(north, bottom)
    if not laid.contains(Point(x, z)) or seam.distance(Point(x, z)) < 2.5:
        continue
    shape = quad(x, z, heading(x, z), *rng.choice(((2.2, 1.2), (1.2, .8), (3.4, .6), (.8, 1.2), (4.6, .4), (.6, .5)))).intersection(laid).difference(gutter)
    if shape.area > .15 and all(shape.distance(m) > 1.2 for m, _ in mends) and not fish.intersects(shape) and not border.intersects(shape):
        mends.append((shape, rng.choice(FRESH)))
patched = merge(*[s for s, _ in mends])
for key, zone in zones.items():
    line, flat = axes[key], laid.intersection(zone)
    if flat.is_empty:
        continue
    across, along = Weave(line, True), Weave(line)
    done = merge(gutter, patched, border)
    lay(calzada, LAID, flat.difference(merge(fish, stripes, worn, done)), scene.road_y, across)
    lay(calzada, LANE, flat.intersection(worn).difference(done), scene.road_y, across)
    lay(calzada, PARKED, flat.intersection(stripes).difference(merge(done, fish)), scene.road_y, across)
    lay(calzada, FISH, flat.intersection(fish).difference(done), scene.road_y, along)
    lay(remiendos, GUTTER, flat.intersection(border).difference(merge(gutter, patched)), scene.road_y, along)
    lay(remiendos, GUTTER, flat.intersection(gutter), scene.road_y, along)
    for shape, color in mends:
        lay(remiendos, color, flat.intersection(shape), scene.road_y, along if color[2] == 'broom' else across)


def sawn(shape, line, step, reach=14):
    """Cut a floor into slabs at uneven joints square to a line. Returns slabs and joint lines."""
    out, s, a = [], -reach, axis(*line.coords)
    while s < line.length+reach:
        s += rng.uniform(*step)
        p = shift(line.coords[0], a, s)
        out.append(LineString([shift(p, a, 0, -reach), shift(p, a, 0, reach)]))
    return pieces(shape, out), out


def cracks(part, shape, height, count, tone_='4d4942'):
    """Thin wandering cracks in poured concrete."""
    made, zone = 0, [g for g in polygons(shape) if g.area > .6]
    while made < count and zone:
        g = rng.choices(zone, [q.area for q in zone])[0]
        w, n, e, s = g.bounds
        x, z = rng.uniform(w, e), rng.uniform(n, s)
        if not g.contains(Point(x, z)):
            continue
        made += 1
        a, pts = rng.uniform(0, tau), [(x, z)]
        for _ in range(rng.randint(3, 6)):
            a += rng.uniform(-.7, .7)
            d = rng.uniform(.2, .5)
            pts.append((pts[-1][0]+d*cos(a), pts[-1][1]+d*sin(a)))
        lay(part, ('Ground', tone_, 'plain'), LineString(pts).buffer(.007, cap_style='flat', join_style='mitre', mitre_limit=2).intersection(g), height, offset=.006)


# Concrete at road level: garage aprons, the passage south of Brid and the sea end of Calle 5a.
firme = scene.part('Suelo', 'Near Concreto a nivel de calle')
for shape, high, line, tones, step in ((aprons, apron_y, axes['brid'], CEMENT[:3], (1.3, 1.7)), (passage, scene.road_y, axes['seis_s'], LOT, (2.2, 3.2)),
                                       (quay, scene.road_y, axes['cinco'], LOT+PALE[:2], (1.8, 2.8))):
    for zone_line in ([axes['brid'], axes['siete_n']] if shape is aprons else [line]):
        part_ = shape.intersection(box(-1800, 2060, -1600, 2130) if zone_line is not axes['siete_n'] else box(-1800, 1950, -1600, 2060))
        slabs, joints = sawn(part_, zone_line, step)
        for g in slabs:
            lay(firme, rng.choice(tones), g, high, Weave(zone_line, scale=.5), fine=aprons)
        for j in joints:
            lay(firme, ('Ground', '5a554d', 'plain'), j.buffer(.01, cap_style='flat').intersection(part_), high, offset=.005, fine=aprons)
lay(firme, GUTTER, quad(*shift(AXES['seis_s'][0], axis(*AXES['seis_s']), 65.15), BA, 11, .24).intersection(passage), scene.road_y, Weave(axes['brid']), .008)
# The thin edge of the aprons over the pavers is closed, so no light shows through the joint.
scene.riser(firme, ('Ground', '6b665c', 'plain'), aprons.boundary.intersection(laid.buffer(.02)), lambda x, z: scene.road_y(x, z)-.03, apron_y, .5)
# Dark bedding under the joints where an apron, the pavers and a kerb nose meet.
bedding = aprons.boundary.intersection(laid.buffer(.02)).intersection(solid.buffer(.4)).buffer(.25).intersection(ground_all)
lay(firme, ('Ground', '5b554a', 'plain'), bedding, scene.road_y, offset=-.012)
cracks(firme, merge(passage, quay), scene.road_y, 26)
cracks(firme, aprons, apron_y, 7)

# Sidewalks and kerbs -----------------------------------------------------------
aceras = scene.part('Suelo', 'Near Aceras')
bordillos = scene.part('Suelo', 'Near Bordillos')
KERB = .16


def drift(x, z, k=1, turn=0):
    """Slow noise from 0 to 1 along a street. It carries the wear of the paint from stone to stone."""
    t = (x+z)*k+turn
    return min(1, max(0, .5+.34*sin(1.07*t+1.9*sin(.31*t))+.2*sin(2.9*t+1.3)))


# Paint of the plaza scene where its kerb takes over at the two corners of Calle 6a.
JOINS = (((-1629.42, 1980.12), 'a6813f'), ((-1622.48, 1981.28), '9a7b4b'))


def kerb_tone(x, z):
    """Paint at one spot of the kerb. Yellow or white fades to bare concrete within a stone."""
    own = own_tone(x, z)
    for p, tone_ in JOINS:
        d = dist(p, (x, z))
        if d < 1.9:
            return blend(tone_, own, smooth((d-.1)/1.8))
    return own


def own_tone(x, z):
    key = street_of(x, z)
    paint, bare, wear = YELLOW, .06, 1.7
    if notch.distance(Point(x, z)) < .1:
        return BARE[1]
    if key == 'seis_s' and 2048.5 < z < 2102.6 and offset(x, z, key) > 0:
        paint, bare = WHITE, .03 if z < 2064 else .3
    elif key == 'cinco' and offset(x, z, key) > 0 and z > 2054.2 or key == 'cinco' and z > 2113:
        bare = 1.5
    elif key == 'seis_s' and z > 2111 and x > -1640:
        bare, wear = .5, .6
    elif key == 'brid' and z < brid_z(x):
        # The whole north kerb is painted in the aerial photograph of 2018.
        bare, wear = (.16, 1.0) if -1741 < x < -1725 or -1706 < x < -1688 else (.06, 1.7 if x > -1746 else 3)
    elif key == 'brid':
        bare, wear = (.75, .5) if -1684 < x < -1645 else (.35, .8) if x > -1693 else (.05, 1.5)
    elif key == 'siete_p' and offset(x, z, key) < 0:
        bare = .03
    elif key == 'siete_p':
        paint, bare = (WHITE, .06) if z < 1977.6 else (YELLOW, .04)
    elif key == 'siete_s':
        bare, wear = (.03, 2) if z < 2050 else (.12, 1.2)
    elif key.startswith('seis_n'):
        bare, wear = (.03, 2.2) if offset(x, z, key) > 0 else (.18, 1.1)
    elif key == 'siete_n':
        bare, wear = .14, 1.1
    turn = 11 if offset(x, z, key) > 0 else 0
    fresh = blend(paint[0], paint[-1], round(4*drift(x, z, .83, turn+40)**wear)/4)
    return blend(fresh, BARE[int(drift(x, z, .2, 70)*2.99)], round(5*smooth((bare-drift(x, z, .61, turn))/.22+.5))/5)


kerbs = [g for g in chains if g.length > .25]
kerb_line = union_all(kerbs)
prepare(kerb_line)
kerb_zone = kerb_line.buffer(KERB, quad_segs=8)
prepare(kerb_zone)
kerbing = walk.intersection(kerb_zone)
dip = lambda x, z: scene.road_y(x, z)-.04


# Stones by the car park gate that have lost their top: middle of the stone and depth of the break at the arris.
# The return stones at the gate stay whole.
WRECK = (((-1677.3, 2108.2), .07), ((-1676.15, 2108.34), .112), ((-1668.05, 2109.42), .085), ((-1667.0, 2109.55), .03), ((-1665.05, 2109.8), .066))
chisel = Random(41)


cuts, rows = [], []
for line in kerbs:
    frame, s, stones = Frame(line), 0, [0]
    while True:
        s += rng.uniform(.93, 1.25)
        if s > line.length-.4:
            break
        stones.append(s)
    stones.append(line.length)
    deep = {}
    for p, d in WRECK:
        if line.distance(Point(p)) < .3:
            deep[max(0, bisect(stones, line.project(Point(p)))-1)] = d
    marks, drops = [], []
    for i, (a, b) in enumerate(zip(stones, stones[1:])):
        n = max(1, round((b-a)/(.15 if i in deep else .3)))
        marks += [a+(b-a)*k/n for k in range(n)]
        if i not in deep:
            drops += [None]*n
            continue
        # The break runs on from slice to slice. It is deep at the arris and shallow at the back of the stone.
        knots = [max(.012, deep[i]*chisel.uniform(.55, 1.12)) for _ in range(n+1)]
        knots[0 if i % 2 else -1] = .008
        backs = [d*chisel.uniform(.12, .5) for d in knots]
        drops += [(*u, *v) for u, v in zip(zip(knots, backs), zip(knots[1:], backs[1:]))]
    for s in marks[1:]:
        p, a = frame.at(s)
        cuts.append(LineString([shift(p, a, 0, -.2), shift(p, a, 0, .2)]))
    rows.append((line, frame, stones, marks, drops))


def slice_of(x, z):
    """Row and slice of the kerb nearest to a point."""
    p = Point(x, z)
    row = min(rows, key=lambda r: r[0].distance(p))
    return row, max(0, bisect(row[3], row[0].project(p))-1)


def mid(row, k):
    marks = [*row[3], row[0].length]
    return row[1].at((marks[k]+marks[k+1])/2)[0]


def sunk(row, k, x, z):
    """Depth of the break at a point of slice k, from the arris to the back of the stone."""
    if not row[4][k]:
        return 0
    f0, b0, f1, b1 = row[4][k]
    p, marks = Point(x, z), [*row[3], row[0].length]
    t = min(1, max(0, (row[0].project(p)-marks[k])/(marks[k+1]-marks[k])))
    v = min(1, row[0].distance(p)/KERB)
    return (f0+(f1-f0)*t)*(1-v)+(b0+(b1-b0)*t)*v


def upright(color, line, low, high):
    """Closed vertical strip along a line, without gaps at its points."""
    pts = list(line.coords)
    pts = [pts[0], *[p for p, q in zip(pts[1:-1], pts[2:]) if dist(p, pts[0]) > .03 and dist(p, pts[-1]) > .03], pts[-1]]
    for p, q in zip(pts, pts[1:]):
        bordillos.face(color, (*p, low(*p)), (*q, low(*q)), (*q, high(*q)), (*p, high(*p)))


ROUGH = '9a9285', '938b7d', 'a09888', '8c8578'
across_kerb = merge(*[c.buffer(.001, cap_style='flat') for c in cuts])
for piece in pieces(kerbing, cuts):
    c = piece.representative_point()
    row, k = slice_of(c.x, c.y)
    if not row[4][k]:
        lay(bordillos, ('Ground', kerb_tone(*mid(row, k)), 'plain'), piece, walk_y, fine=scene.detail)
        continue
    top = lambda x, z: walk_y(x, z)-sunk(row, k, x, z)
    lay(bordillos, ('Ground', ROUGH[k*7 % 4], 'plain'), piece, top, fine=scene.detail)
    # Only the line along the back of the stone rises to the walk, never the cuts across it.
    for g in lines(piece.boundary.difference(merge(across_kerb, row[0].buffer(KERB-.03)))):
        if g.length > .02:
            upright(('Ground', '857e71', 'plain'), g, lambda x, z: top(x, z)-.004, walk_y)
for line, frame, stones, marks, drops in rows:
    a = frame.at(line.length/2)
    side = 1 if walk.distance(Point(shift(*a, 0, .05))) < .01 else -1
    for k, (s, e) in enumerate(zip(marks, [*marks[1:], line.length])):
        row = line, frame, stones, marks, drops
        tone_ = ROUGH[k*7 % 4] if drops[k] else kerb_tone(*frame.at((s+e)/2)[0])
        upright(('Ground', tone_, 'plain'), substring(line, s, e), dip, lambda x, z: walk_y(x, z)-sunk(row, k, x, z))
        # Where two slices do not meet at one height, a face between the two heights closes the step.
        past = (drops[k-1] or (0,)*4)[2:] if k else None
        here = (drops[k] or (0,)*4)[:2]
        if past and max(abs(u-v) for u, v in zip(past, here)) > .003:
            p, a = frame.at(s)
            ends_ = [shift(p, a, 0, side*v) for v in (0, KERB)]
            lo, hi = [[(*q, walk_y(*q)-f(u, v)) for q, u, v in zip(ends_, past, here)] for f in (max, min)]
            bordillos.face(('Ground', '857e71', 'plain'), lo[0], lo[1], hi[1], hi[0])
    for i, s in enumerate(stones[1:-1]):
        # Mortar joint between two stones.
        p, a = frame.at(s)
        j = bisect(marks, s+.001)-1
        if drops[j] or drops[j-1]:
            continue                                       # the broken step shows the joint
        lay(bordillos, ('Ground', '5b554a', 'plain'), LineString([shift(p, a, 0, side*.004), shift(p, a, 0, side*(KERB-.004))]).buffer(.006, cap_style='flat'), walk_y, offset=.003)
        o = [shift(p, a, u, -side*.005) for u in (-.006, .006)]
        bordillos.face(('Ground', '5b554a', 'plain'), *[(*q, scene.road_y(*q)) for q in o], *[(*q, walk_y(*q)) for q in o[::-1]])
    for s, e in zip(stones, stones[1:]):
        if e-s < .4 or e > line.length-.15 and seam.distance(Point(line.coords[-1])) > .3:
            continue
        # Black, mossy foot in uneven runs that follows the curve of the stone.
        if rng.random() < .7 and aprons.distance(Point(frame.at((s+e)/2)[0])) > .9:
            n = rng.uniform(.35, e-s-.04)
            u, m = rng.uniform(s+.02, e-n-.02), max(2, ceil(n/.16))
            pts = [shift(*frame.at(u+n*i/m), 0, -side*.007) for i in range(m+1)]
            tops = [rng.uniform(.02, .065)*min(1, .25+2*i/m, .25+2*(m-i)/m) for i in range(m+1)]
            color = ('Ground', rng.choice(('4a453c', '555043', '3f3c35')), 'plain')
            for (p, t), (q, w) in zip(zip(pts, tops), zip(pts[1:], tops[1:])):
                g, h = scene.road_y(*p)+.004, scene.road_y(*q)+.004
                bordillos.face(color, (*p, g), (*q, h), (*q, h+w), (*p, g+t))
        # Chips that bare the concrete on the arris, only on straight stones of full size.
        for chance in (.5, .32, .16):
            n = rng.uniform(.06, .22)
            u = rng.uniform(s+.06, e-n-.06)
            (p, d), (q, d1) = frame.at(u), frame.at(u+n)
            if rng.random() > chance or d[0]*d1[0]+d[1]*d1[1] < .9995 or drops[bisect(marks, u)-1] or drops[bisect(marks, u+n)-1]:
                continue
            paint = kerb_tone(*p)
            grey = ('Ground', rng.choice(('8b857a', '7b756a', '958e82')) if paint not in BARE else '6d685e', 'plain')
            k = rng.randint(4, 6)
            m = [(n*i/k, rng.uniform(.012, .055)*min(1, 4*i/k, 4*(1-i/k))+.009, rng.uniform(.015, .07)*min(1, 4*i/k, 4*(1-i/k))+.009) for i in range(k+1)]
            chip = Polygon([shift(p, d, 0, -side*.005), shift(p, d, n, -side*.005)]+[shift(p, d, v, side*w) for v, w, _ in m[::-1]])
            lay(bordillos, grey, chip.buffer(0).intersection(walk.buffer(.01)), walk_y, offset=.006)
            front_ = [shift(p, d, v, -side*.006) for v, _, _ in m]
            bordillos.face(grey, *[(*c, walk_y(*c)-w) for c, (_, _, w) in zip(front_, m)], *[(*c, walk_y(*c)+.005) for c in (front_[-1], front_[0])])
# The last stones at the plaza run a little under the kerb of the next scene, so the joint stays shut.
for p, tone_ in JOINS:
    line = min(kerbs, key=Point(p).distance)
    q, r = (line.coords[0], line.coords[1]) if Point(line.coords[0]).distance(Point(p)) < Point(line.coords[-1]).distance(Point(p)) else (line.coords[-1], line.coords[-2])
    assert dist(p, q) < .2, 'The kerb does not meet the next scene'
    a = axis(r, q)
    side = 1 if walk.distance(Point(shift(q, a, -.1, .06))) < .01 else -1
    low, top = lambda u, v: (*shift(q, a, u, side*v), scene.road_y(*q)-.04), lambda u, v: (*shift(q, a, u, side*v), scene.walk_y(*shift(q, a, u, side*v))-.003)
    color = 'Ground', tone_, 'plain'
    bordillos.face(color, low(-.05, .006), low(.06, .006), top(.06, .006), top(-.05, .006))
    bordillos.face(color, *[top(u, v) for u, v in ((-.05, .006), (.06, .006), (.06, KERB), (-.05, KERB))][::side])
# Loose stones beside the gate of the car park.
for u, v, turn, n, w, h in ((-3.15, 2.72, .5, .46, .15, .13), (-3.75, 2.6, -.3, .3, .16, .11), (-4.5, 2.66, .15, .55, .15, .12), (-3.4, 2.38, 1.2, .2, .14, .08),
                            (3.1, 2.7, -.6, .5, .16, .13), (3.75, 2.55, .25, .34, .15, .1), (4.7, 2.68, -.12, .48, .15, .12), (3.3, 2.32, .9, .16, .12, .07),
                            (-4.2, 2.5, .8, .1, .08, .05), (-4.85, 2.55, 2.1, .13, .09, .06), (-3.5, 2.2, .3, .08, .07, .04), (3.9, 2.32, 1.9, .1, .07, .05), (5.9, 2.6, .5, .14, .1, .06), (4.25, 2.45, .2, .08, .06, .04)):
    q = bp(80.6+u, v)
    f = kit.Local(bordillos, *q, scene.road_y(*q), (BA[0]*cos(turn)-BA[1]*sin(turn), BA[1]*cos(turn)+BA[0]*sin(turn)))
    c = ('Ground', BARE[int(n*100) % 3], 'plain')
    top = [(-n/2+.03, -w/2+.02), (n/2-.05, -w/2), (n/2, w/2-.03), (-n/2, w/2)]
    foot = [(-n/2, -w/2), (n/2, -w/2), (n/2, w/2), (-n/2, w/2)]
    f.face(c, *[(*p, h-.03*(i == 1)) for i, p in enumerate(top)])
    for i in range(4):
        f.face(c, (*foot[i-1], -.02), (*foot[i], -.02), (*top[i], h-.03*(i == 1)), (*top[i-1], h-.03*(i-1 == 1)))

flat_walk = walk.difference(kerb_zone)
joints_all = []
for key, zone in zones.items():
    part_ = flat_walk.intersection(zone)
    if part_.is_empty:
        continue
    slabs, joints = sawn(part_, axes[key], (1.2, 1.55))
    for g in slabs:
        c = g.representative_point()
        tones = CEMENT
        if key == 'brid':
            tones = PALE+CEMENT[:1] if c.y < brid_z(c.x) else MOSSY+CEMENT[3:4]
        elif key == 'siete_s':
            tones = MOSSY+CEMENT[:2] if offset(c.x, c.y, key) < 0 else CEMENT
        elif key.startswith('siete'):
            tones = MOSSY+CEMENT[1:3]
        lay(aceras, rng.choice(tones), g, walk_y, Weave(axes[key], scale=.5), fine=scene.detail)
    joints_all += [(j.buffer(.009, cap_style='flat').intersection(part_), rng.choice(('5c574e', '66615a', '504c45'))) for j in joints]
for shape, tone_ in joints_all:
    lay(aceras, ('Ground', tone_, 'plain'), shape, walk_y, offset=.005, fine=scene.detail)
lay(aceras, MOSSY[1], alley, scene.walk_y, Weave(axes['siete_s'], scale=.5))
cracks(aceras, flat_walk, walk_y, 95)
# Black algae along the wall feet, in wandering soft bands.
def fringe(g, low, high, chance, into=None):
    """Strip along a wall whose depth drifts, with gaps."""
    frame, out, s, d = Frame(g), [], 0, rng.uniform(low, high)
    while s < g.length-.1:
        n, pts = rng.uniform(1.5, 5), []
        e = min(g.length, s+n)
        k = max(2, ceil((e-s)/.28))
        for i in range(k+1):
            d = min(high, max(low, d+rng.uniform(-.05, .05)))
            pts.append((s+(e-s)*i/k, d*min(1, i/1.5, (k-i)/1.5)))
        (x, z), a = frame.at((s+e)/2)
        side = 1 if (into or street).contains(Point(shift((x, z), a, 0, .1))) else -1
        if rng.random() < chance:
            edge_ = [shift(*frame.at(u), 0, side*(v+.004)) for u, v in pts]
            out.append(Polygon([shift(*frame.at(u), 0, -side*.01) for u, _ in pts]+edge_[::-1]).buffer(0))
        s = e
    return merge(*out)


# The joint with the terrace by the old house is no wall, so it carries no algae.
feet = [h for g in wall_lines for h in lines(g.difference(terrace.buffer(.08))) if h.length > .3]
shade = merge(*[fringe(g, .1, .34, .8) for g in feet]).intersection(flat_walk)
band = merge(*[fringe(g, .03, .15, .9) for g in feet]).intersection(flat_walk)
lay(aceras, ('Ground', '767266', 'broom'), shade.difference(band), walk_y, offset=.007, fine=scene.detail)
lay(aceras, ('Ground', '5f5b51', 'broom'), band, walk_y, offset=.007, fine=scene.detail)
# Damp, mossy pavers that wander out from the kerb foot, widest on the low side of the side streets.
wet = merge(*[fringe(g, .24, .55, .6, road) for g in kerbs if g.length > 2]).intersection(laid).difference(merge(gutter, patched, border, fish))
for key, zone in zones.items():
    lay(remiendos, ('Ground', '7d5546' if key == 'brid' else '754e43', 'block'), wet.intersection(zone), scene.road_y, Weave(axes[key], True), .006)
# Cement mends and oil-dark spots on the walks.
for i in range(44):
    g = rng.choices([p for p in polygons(flat_walk)], [p.area for p in polygons(flat_walk)])[0]
    w, n, e, s = g.bounds
    for _ in range(200):
        x, z = rng.uniform(w, e), rng.uniform(n, s)
        if g.contains(Point(x, z)) and wall_line.distance(Point(x, z)) > .25:
            a = heading(x, z)
            shape = quad(x, z, a, rng.uniform(.3, 1.2), rng.uniform(.25, .55)) if i % 3 else Point(x, z).buffer(rng.uniform(.08, .22), 3)
            lay(aceras, ('Ground', rng.choice(('a39c8d', '77715f', 'a89f90', '7d786b') if i % 3 else ('57534a', '605b51')), 'plain'), shape.intersection(g), walk_y, offset=.004, fine=scene.detail)
            break

# Terrace of the park of Lesseps, east end -----------------------------------------
parque = scene.part('Parque', 'Near Terraza del parque')
bweave, bacross = Weave(axes['brid']), Weave(axes['brid'], True)
coping = terrace.intersection(road.buffer(.31))
TZ = lambda u, v0, v1, w=.11: Polygon([bp(u-w, v0), bp(u+w, v0), bp(u+w, v1), bp(u-w, v1)])
bands = merge(*[TZ(u, 2.5, 9) for u in (4.2, 7.3, 10.4)], Polygon([bp(1, 5.35), bp(14, 5.35), bp(14, 5.57), bp(1, 5.57)])).intersection(terrace).difference(coping)
slabs, joints = sawn(terrace.difference(merge(coping, bands)), axes['brid'], (1.45, 1.6))
for g in slabs:
    lay(parque, rng.choice((('Ground', '7c7a73', 'broom'), ('Ground', '747269', 'broom'), ('Ground', '827f77', 'broom'))), g, terrace_y, Weave(axes['brid'], scale=.5))
lay(parque, COPING, coping, terrace_y, bacross, .004)
lay(parque, COPING, bands, terrace_y, bweave)
cracks(parque, terrace.difference(merge(coping, bands)), terrace_y, 9)
front = terrace.boundary.intersection(road.buffer(.03))
scene.riser(parque, OCHRE, front, lambda x, z: scene.road_y(x, z)-.04, terrace_y, 2)
back = terrace.boundary.difference(road.buffer(.05))
scene.riser(parque, OCHRE, back, lambda x, z: min(scene.ground(x, z)-.35, terrace_y(x, z)-.3), terrace_y, 1.5)
scene.riser(parque, ('Ground', '8b887e', 'plain'), notch.boundary.difference(merge(road, street, terrace, seam).buffer(.05)), lambda x, z: scene.ground(x, z)-.5, walk_y)
# One grey tread from the low strip up to the terrace.
e0, e1 = bp(2.72, 3.15), bp(2.72, 4.6)
f = kit.Local(parque, *bp(2.36, 3.9), walk_y(*bp(2.36, 3.9)), BA)
f.box(('Concrete', '8a8982'), -.2, .22, -.62, .72, -.1, .15)


def drips(part, p, q, h0, h1, top, color, count):
    """Thin rain marks of uneven length under a coping between two points."""
    a, size = axis(p, q), dist(p, q)
    u = rng.uniform(.05, .4)*size
    for _ in range(count):
        n, w, h = rng.choice((rng.uniform(.08, .2), rng.uniform(.2, .55)))*top, rng.uniform(.006, .016), h0+(h1-h0)*u/size
        ring_ = [(u-w, top-n), (u+w, top-n+.02), (u+w, top), (u-w, top)]
        part.face(color, *[(*shift(p, a, s), h+t) for s, t in ring_])
        u += rng.choice((rng.uniform(.05, .13), rng.uniform(.3, .9)))
        if u > size-.06:
            break


# White wall along the back, its pier, the pipe and the block of planting behind.
sea_wall = scene.part('Parque', 'Mid Muro del mar')
edge_back = [bp(.35, 7.05), bp(4.2, 7.05), bp(8.0, 7.05), bp(11.7, 7.05)]
rim = whole.boundary.intersection(Polygon([(-1753, 2102.3), (-1738.2, 2103.6), (-1738.2, 2106.5), (-1753, 2106.5)]))
rim = max(lines(rim), key=lambda g: g.length)
run_ = [rim.interpolate(t, normalized=True).coords[0] for t in (.02, .28, .52, .76, .98)]
if run_[0][0] > run_[-1][0]:
    run_ = run_[::-1]
# West of the seam it runs on to the end pier of the neighbouring stretch.
run_ = [(-1755.5, 2103.16), *run_]
for p, q in zip(run_, run_[1:]):
    a = axis(p, q)
    h0, h1 = level(*shift(p, a, .02, -.3)), level(*shift(q, a, -.02, -.3))
    for b0, b1, v0, v1, color in ((-.6, .86, -.2, 0, WHITEWASH), (.86, .93, -.235, .035, ('Concrete', 'c9cdd0'))):
        ring_ = [(*shift(p, a, 0, v0), h0), (*shift(q, a, 0, v0), h1), (*shift(q, a, 0, v1), h1), (*shift(p, a, 0, v1), h0)]
        sea_wall.solid(color, [(x, z, h+b0) for x, z, h in ring_], [(x, z, h+b1) for x, z, h in ring_], foot=b0 > 0)
    drips(parque, shift(p, a, 0, -.206), shift(q, a, 0, -.206), h0, h1, .855, ('Concrete', 'c6cacc'), 5)
for p in run_[2:5:2]:
    f = kit.Local(sea_wall, *p, level(*shift(p, BA, 0, -.4)), BA)
    f.box(WHITEWASH, -.2, .2, -.3, .05, -.4, 1.12)
    f.box(('Concrete', 'c9cdd0'), -.24, .24, -.34, .09, 1.12, 1.19, foot=True)

# Covers and grates ---------------------------------------------------------------
tapas = scene.part('Suelo', 'Near Tapas y rejillas')


def cover(color, shape, x, z, a, up, turn=False):
    on = road if road.contains(Point(x, z)) else walk
    lay(tapas, color, shape.intersection(on), scene.road_y if on is road else walk_y, Weave(LineString([(x, z), shift((x, z), a, 1)]), turn), up)


def manhole(x, z, collar=1.3, r=.31, wide=None, lid=True):
    a = heading(x, z)
    on = road if road.contains(Point(x, z)) else walk
    shape = quad(x, z, a, collar, wide or collar)
    if on is road:
        shape = shape.difference(gutter)
    cover(COLLAR, shape, x, z, a, .010)
    cover(('Ground', '5f5852', 'plain'), shape.difference(shape.buffer(-.025, join_style='mitre')), x, z, a, .013)
    if lid:
        for i, (color, k, up) in enumerate(((('Ground', '3f3e3b', 'plain'), 1, .018), (IRON, .87, .025), (('Ground', '484742', 'plain'), .2, .029))):
            cover(color, Point(x, z).buffer(r*k, quad_segs=4 if i < 2 else 2), x, z, a, up)
    scene.counts['tapas'] += 1


def cap(x, z, r):
    """Small round iron cap in the walk."""
    cover(('Ground', '5d5852', 'plain'), Point(x, z).buffer(r+.03, quad_segs=3), x, z, (1, 0), .010)
    cover(IRON, Point(x, z).buffer(r, quad_segs=3), x, z, (1, 0), .016)
    scene.counts['tapas'] += 1


def grate(x, z, length=.8, width=.42, rim_=.07):
    """Slotted grate beside the nearest kerb."""
    q, a = kerbspot(x, z, -width/2-.05)
    cover(STEEL, quad(*q, a, length+2*rim_, width+rim_), *q, a, .012)
    cover(('Ground', '262727', 'plain'), quad(*q, a, length, width), *q, a, .016)
    n = round(length/.075)
    for i in range(n):
        cover(('Ground', '5b5a56', 'plain'), quad(*q, a, .035, width, (i+.5)*length/n-length/2), *q, a, .021)
    scene.counts['rejillas'] += 1


def hatch(x, z, length, width, leaves=1, color=('Ground', '4f4d49', 'tactile'), collar=.05):
    a = heading(x, z)
    cover(COLLAR, quad(x, z, a, length+2*collar, width+2*collar), x, z, a, .010)
    for i in range(leaves):
        cover(color, quad(x, z, a, length/leaves-.03, width, (i+.5)*length/leaves-length/2), x, z, a, .018)
    scene.counts['tapas'] += 1


for key, s, t, collar, wide in (('brid', -1746.9, .4, 1.2, None), ('brid', -1744.6, .85, 1.1, None), ('brid', -1729, .5, 1.3, None), ('brid', -1703, .5, 1.2, None),
                                ('brid', -1668.6, .45, 1.3, None), ('brid', -1666.2, .75, 1.2, None), ('brid', -1651, .5, 1.3, None),
                                ('siete_s', 2058, .5, 1.1, None), ('siete_s', 2080, .5, 1.25, None), ('siete_s', 2046.2, .32, .8, .74), ('siete_s', 2094, .45, 1.2, None),
                                ('seis_s', 2049.9, .5, 1.5, 1.4), ('seis_s', 2070, .6, 1.25, None), ('seis_s', 2098, .5, 1.25, None),
                                ('cinco', 2053.2, .75, .8, .74), ('cinco', 2074, .5, 1.1, None), ('cinco', 2093, .5, 1.1, None), ('cinco', 2110, .5, 1.1, None),
                                ('seis_n', 2015, .55, 1.35, 1.2), ('seis_n2', 1992.5, .5, 1.4, 1.3), ('seis_n', 2031, .45, 1.3, None),
                                ('siete_n', 2000, .5, 1.25, None), ('siete_n', 2024, .5, 1.25, None), ('siete_n', 1984.5, .5, 1.3, None)):
    q = on_road(key, s, t)
    if seam.distance(Point(q)) > 1:
        manhole(*q, collar, wide=wide)
q = on_road('brid', -1734.5, .22)
manhole(*q, .95, lid=False)
hatch(*on_road('siete_p', 1974.9, .72), 1.5, 1.0, 1)
for s in (1968.2, 1970.6):
    hatch(*on_road('siete_p', s, .45), 1.7, .5, 2, ('Ground', '5b5852', 'plain'))
for x, z in ((-1747.4, 2100.2), (-1628.3, 1982.4), (-1672.2, 2102.6), (-1641.6, 2106.2),
             (-1637, 2111), (-1606.4, 2112.3), (-1606.9, 2112.1), (-1660.2, 2036.2), (-1634, 2039)):
    if seam.distance(kerb_line.interpolate(0)) >= 0:
        grate(x, z)
# Slatted iron cover in the road near the east kerb of Calle 6a.
x, z = on_road('seis_s', 2075, .86)
hatch(x, z, .9, .5, 3, GRATE)
for key, s, side, t, r in (('seis_s', 2049.8, 1, .35, .11), ('seis_s', 2053, 1, .4, .11), ('seis_s', 2056, 1, .3, .11), ('seis_s', 2060, 1, .45, .11),
                           ('cinco', 2053, 0, .45, .15), ('cinco', 2056, 0, .4, .15), ('brid', -1700, 0, .5, .11), ('brid', -1731, 0, .6, .11)):
    cap(*on_walk(key, s, side, t), r)
for key, s, side, t, n, w, tone_ in (('seis_s', 2051.4, 1, .3, .5, .3, '5b5852'), ('seis_s', 2058, 1, .35, .5, .3, '5b5852'), ('seis_s', 2064, 1, .4, .6, .4, '44423e'),
                                     ('siete_s', 2047.6, 0, .4, .5, .26, '4b4945'), ('seis_n', 2034, 1, .5, .35, .35, '4a4844'), ('seis_n', 2012, 1, .5, .6, .4, '6a665e'),
                                     ('brid', -1741, 0, .45, 1.05, .62, '71463f'), ('brid', -1716, 0, .3, 1.1, .6, '3d3a37'), ('brid', -1654, 0, .5, .6, .45, '55524c'),
                                     ('siete_n', 1996, 0, .5, .5, .4, '5b5852')):
    hatch(*on_walk(key, s, side, t), n, w, 1, ('Ground', tone_, 'plain' if tone_ != '44423e' else 'tactile'), .035)
# Weep holes in the kerb face by the canopy door on Brid.
for x in (-1722, -1721.7, -1721.4, -1716.9, -1716.6, -1716.3):
    q, a = kerbspot(x, brid_z(x)-2.5, -.008)
    f = kit.Local(tapas, *q, scene.road_y(*q)+.07, a)
    f.facing(('Ground', '1f1d1b', 'plain'), (0, 1, 0), *[(.035*cos(tau*i/7), 0, .035*sin(tau*i/7)) for i in range(7)])

# Lanterns ------------------------------------------------------------------------
faroles = scene.part('Mobiliario', 'Mid Postes de farol')
linternas = scene.part('Mobiliario', 'Near Faroles de hierro')
muebles = scene.part('Mobiliario', 'Near Mobiliario')


def lantern(f, u, v, w, k=1.0):
    """Four-sided street lantern: glass widening upward, iron edges, hipped cap and finial."""
    f.lathe(BLACK, [(.05*k, w-.07*k), (.11*k, w)], 4, u, v, cap=False)
    f.lathe(LAMP, [(.10*k, w), (.19*k, w+.36*k)], 4, u, v, cap=False)
    for i in range(4):
        t = tau*(i+.5)/4
        lo, hi = (u+.108*k*cos(t), v+.108*k*sin(t)), (u+.2*k*cos(t), v+.2*k*sin(t))
        n = -sin(t)*.014*k, cos(t)*.014*k
        f.facing(BLACK, (cos(t), sin(t), 0), (lo[0]-n[0], lo[1]-n[1], w), (lo[0]+n[0], lo[1]+n[1], w),
                 (hi[0]+n[0], hi[1]+n[1], w+.37*k), (hi[0]-n[0], hi[1]-n[1], w+.37*k))
    f.lathe(BLACK, [(.19*k, w+.35*k), (.235*k, w+.37*k), (.09*k, w+.53*k), (.09*k, w+.58*k), (.03*k, w+.63*k), (0, w+.72*k)], 4, u, v, cap=False)


def farol(x, z, arm=True, a=None, panel=0, h=None):
    """Street lantern: stepped foot, fluted shaft, square box at 2.3 m, one short arm or the lantern on top."""
    a = a or kerbspot(x, z)[1]
    h = level(x, z) if h is None else h
    post, f = kit.Local(faroles, x, z, h, a), kit.Local(linternas, x, z, h, a)
    f.box(BLACK, -.17, .17, -.17, .17, -.05, .1)
    f.box(BLACK, -.13, .13, -.13, .13, .1, .34)
    f.lathe(BLACK, [(.125, .34), (.13, .4), (.085, .46)], 8, cap=False)
    post.lathe(BLACK, [(.085, .44), (.074, 1.05), (.055, 1.9), (.05, 2.2)], 8, cap=False)
    for w in (1.05, 1.92):
        f.lathe(BLACK, [(.06, w-.04), (.098, w), (.098, w+.05), (.06, w+.1)], 8, cap=False)
    for i in range(4):
        t = tau*(i+.25)/4
        f.box(('Metal', '33383c'), .068*cos(t)-.012, .068*cos(t)+.012, .068*sin(t)-.012, .068*sin(t)+.012, .5, 1.0, top=False)
    post.box(BLACK, -.085, .085, -.085, .085, 2.2, 2.72)
    f.box(BLACK, -.11, .11, -.11, .11, 2.16, 2.2, foot=True)
    f.box(BLACK, -.11, .11, -.11, .11, 2.72, 2.77, foot=True)
    for side in ('+u', '-u', '+v', '-v'):
        f.panel(('Metal', '3d4347'), side, .088 if side[0] == '+' else -.088, -.05, .05, 2.28, 2.64)
    top = 3.45 if arm else 3.2
    post.lathe(BLACK, [(.05, 2.77), (.038, top)], 6, cap=False)
    if arm:
        f.lathe(BLACK, [(.06, top-.12), (.06, top), (.015, top+.12), (0, top+.2)], 6, cap=False)
        f.bend(BLACK, [(0, top-.1), (.2, top+.04), (.42, top+.02), (.5, top-.14)], .024, 4)
        f.bend(BLACK, [(0, top-.5), (.16, top-.36), (.34, top-.22), (.46, top-.02)], .014, 4)
        lantern(f, 0, .5, top-.62, .95)
    else:
        f.lathe(BLACK, [(.05, top-.1), (.08, top-.04), (.05, top)], 6, cap=False)
        lantern(f, 0, 0, top+.05, 1.1)
    for i in range(panel):
        f.box(('Metal', '6a4532'), -.2, .2, .05, .08, 1.5+.34*i, 1.8+.34*i, foot=True)
    scene.counts['faroles'] += 1


for x, z in ((-1727, 2095), (-1706.5, 2097.5), (-1650, 2111.6), (-1665.9, 2055), (-1663.6, 2028), (-1660.5, 1971.5), (-1631.7, 2061.8), (-1638.4, 2088.2),
             (-1630.9, 2002), (-1629.5, 1985.2), (-1634.3, 2034.5)):
    q, a = wallspot(x, z, .2)
    farol(*q, True, a)
# The walks of Calle 5a are too narrow for a post: small lanterns on scroll arms.
for x, z in ((-1605.2, 2078), (-1603.9, 2095)):
    q, a = wallspot(x, z, 0)
    f = kit.Local(linternas, *q, level(*shift(q, a, 0, .3))+2.9, a)
    f.box(BLACK, -.06, .06, 0, .03, -.15, .3, foot=True)
    f.bend(BLACK, [(.02, .2), (.16, .31), (.32, .3), (.42, .18), (.42, .1)], .014, 5)
    f.bend(BLACK, [(.02, -.1), (.12, -.04), (.2, .1), (.3, .29)], .01, 4)
    lantern(f, 0, .42, -.46, .78)
    scene.counts['faroles'] += 1
q = shift(PARK_WALL[2], axis(*PARK_WALL[1:3]), -.55, -.28)
farol(*q, True, (-BA[0], -BA[1]))

# Walls of the lot and the car park ---------------------------------------------------
muros = scene.part('Cercas', 'Near Detalle de muros')
muro_base = scene.part('Cercas', 'Mid Muros')
verjas = scene.part('Cercas', 'Near Verjas')
PLASTER, DADO = ('Concrete', 'c9c0b2'), ('Concrete', '6f3a34')


def bay(p, q, high, color, thick=.24, sink=1.6, face=1, lip=None):
    """One wall bay from p to q with a level top. The street lies toward face*v. Returns its frame, length and base."""
    a, size = axis(p, q), dist(p, q)
    base = max(level(*shift(p, a, .05, face*.3)), level(*shift(q, a, -.05, face*.3)))
    low = min(level(*shift(p, a, .05, face*.3)), level(*shift(q, a, -.05, face*.3)))
    f = kit.Local(muro_base, *p, base, a)
    v0, v1 = (-thick, 0) if face > 0 else (0, thick)
    f.box(color, 0, size, v0, v1, low-base-sink, high)
    g = kit.Local(muros, *p, base, a)
    if lip:
        g.box(lip, -.02, size+.02, v0-.04, v1+.04, high, high+.07, foot=True)
    return g, size, low-base


def smears(g, size, top, side, tones, count, longest=1.6, at=0):
    """Rain marks under the coping: narrow runs of even width, one tone from the wall, in loose groups."""
    u = rng.uniform(.1, .5)
    while u < size-.15 and count > 0:
        for _ in range(rng.randint(1, 4)):
            n, w = rng.uniform(.25, longest), rng.uniform(.012, .038)
            if u+w > size-.05:
                break
            g.facing(('Concrete', rng.choice(tones)), (0, side, 0), (u-w, at+side*.006, top), (u+w, at+side*.006, top), (u+w*.8, at+side*.006, top-n), (u-w*.7, at+side*.006, top-n-.03))
            u += rng.uniform(.07, .16)
        count -= 1
        u += rng.uniform(.15, size/4)


fall = Random(23)


def lost(g, u0, u1, w0, w1, v=-.007, jamb=0):
    """Lost plaster on the street side: a pale flaking rim, ochre bedding mortar and bricks where the mortar went too.
    jamb -1 or 1 keeps the left or right side straight along an opening."""
    rows = max(5, round((w1-w0)/.075))
    size, lobes = u1-u0, [(fall.uniform(.12, .88), fall.uniform(.16, .34), fall.uniform(.6, 1)) for _ in range(3)]
    sway, edge_ = [fall.uniform(0, tau) for _ in range(4)], []
    for r in range(rows+1):
        t = r/rows
        bulge = max(k*exp(-((t-c)/w)**2) for c, w, k in lobes)
        half = size*.5*(.16+.84*bulge)*min(1, .3+5*min(t, 1-t))
        c = u0+size*(.5+.16*sin(5*t+sway[0])*(1-bulge*.6))
        sides = []
        for sign, turn in ((-1, sway[1]), (1, sway[2])):
            e = half*(1+.16*sin(13*t+turn)+.1*sin(29*t+sway[3]+turn))+fall.uniform(-.025, .025)
            sides.append(min(u1, max(u0, c+sign*e)))
        if jamb:
            sides = [u0, u0+max(.05, sides[1]-sides[0])] if jamb < 0 else [u1-max(.05, sides[1]-sides[0]), u1]
        edge_.append((w0+(w1-w0)*t, *sides))
    rim = [(y, lo-fall.uniform(.015, .075) if jamb >= 0 else lo, hi+fall.uniform(.015, .075) if jamb <= 0 else hi) for y, lo, hi in edge_]
    for band_, tones, out in ((rim, ('ddd5c7',), v), (edge_, ('a8935f', 'b09a68', '9e8a5c', 'a58c55'), v-.004)):
        for (y, l0, r0), (top, l1, r1) in zip(band_, band_[1:]):
            g.facing(('Concrete', fall.choice(tones)), (0, -1, 0), (l0, out, y), (r0, out, y), (r1, out, top), (l1, out, top))
    for w in (w0, w1):                                     # loose scales above and below the hole
        for _ in range(2):
            c, d = fall.uniform(u0+.2*size, u1-.2*size), fall.uniform(.03, .08)
            y = w+fall.uniform(-.07, .07)
            g.facing(('Concrete', 'ddd5c7'), (0, -1, 0), (c-d, v, y-.02), (c+d*.7, v, y-.035), (c+d, v, y+.03), (c-d*.6, v, y+.04))
    heart = fall.uniform(.3, .7)
    for i, ((y, l0, r0), (top, l1, r1)) in enumerate(zip(edge_, edge_[1:])):
        lo, hi = max(l0, l1)+.03, min(r0, r1)-.03
        if abs((i+.5)/rows-heart) > .36 or hi-lo < .1:
            continue
        u = u0-(.13 if i % 2 else 0)
        while u < hi:
            s_, e_ = max(lo, u+.006), min(hi, u+.254)
            if e_-s_ > .06 and fall.random() < .74:
                g.facing(('Concrete', fall.choice(('8c5545', '96604e', '7f4d3f', 'a06a55', '8a6a4c'))), (0, -1, 0), (s_, v-.009, y+.007), (e_, v-.009, y+.006), (e_, v-.009, top-.007), (s_, v-.009, top-.006))
            u += .26


# Old house front along the lot on Calle 7a and round the corner of Brid, kept as a wall: openings closed with
# concrete blocks, a balcony slab on maroon brackets and the broken foot of the upper storey.
MAROON, SLAB = ('Concrete', '6e3029'), ('Concrete', 'a8924f')
VOID = ('Concrete', '2f2b27')


def old_front(p, q, openings, crown=None, marks=()):
    """One length of the front. openings: start, end, sill over the sidewalk (None for a door) and head. Returns its top level."""
    a, size = axis(p, q), dist(p, q)
    base = level(*shift(p, a, .05, -.3))
    foot = lambda u: level(*shift(p, a, min(size-.05, max(.05, u)), -.3))-base
    T = max(foot(0), foot(size))+3.4 if crown is None else crown-base
    low = min(foot(0), foot(size))-1.3
    core, g = kit.Local(muro_base, *p, base, a), kit.Local(muros, *p, base, a)
    u = 0
    solid_, holes_ = [], []
    for s, e, sill, head in openings:
        f0 = foot((s+e)/2)
        core.box(PLASTER, u, s, 0, .28, low, T, top=False)
        solid_.append((u, s))
        w0, w1 = low if sill is None else f0+sill, f0+head
        if sill is not None:
            core.box(PLASTER, s, e, 0, .28, low, w0)
        core.box(PLASTER, s, e, 0, .28, w1, T, foot=True, top=False)
        core.box(VOID, s, e, .2, .28, w0, w1, top=False)
        # Block courses set back in the reveal. The top one or two are left open, as in the photographs.
        start, n = (f0-.05 if sill is None else w0), 0
        gap = rng.choice((.16, .22, .36))
        while start+n*.2 < w1-gap:
            y, top = start+n*.2, min(w1-gap, start+n*.2+.2)
            c = s-(.2 if n % 2 else 0)
            while c < e-.02:
                l, r = max(s, c+.006), min(e, c+.394)
                if r-l > .05 and not (top > w1-gap-.02 and rng.random() < .3):
                    back = .115+rng.uniform(0, .012)
                    g.facing(('Concrete', rng.choice(('a7a49c', '9b988f', 'b1aea5', '918e86'))), (0, -1, 0), (l, back, y+.008), (r, back, y+.008), (r, back, top-.004), (l, back, top-.004))
                c += .4
            n += 1
        g.facing(('Concrete', '77736a'), (0, -1, 0), *[(c, .13, w) for c, w in ((s, start), (e, start), (e, w1-gap), (s, w1-gap))])
        g.box(('Concrete', '59402f'), s-.1, e+.1, -.012, .1, w1-.01, w1+.11, foot=True)
        if sill is not None:
            for i in range(round((e-s+.16)/.085)):
                c = s-.08+i*.085
                g.box(('Concrete', ('94604f', '86503f', 'a06c58')[i % 3]), c, c+.075, -.045, .1, w0-.13, w0, foot=True)
        else:
            g.box(('Concrete', '8d887c'), s-.05, e+.05, -.2, .1, f0-.5, f0+.06)
        # Plaster falls first beside the openings.
        for c, k in ((s-.02, -1), (e+.02, 1)):
            if fall.random() < .55 and .1 < c+k*.45 < size-.1:
                n, h = fall.uniform(.22, .42), fall.uniform(.5, 1.25)
                y = fall.uniform(max(f0+.95, w0), max(f0+1, w1-h))
                lost(g, *sorted((c, c+k*n)), y, y+h, jamb=-k)
                holes_.append((*sorted((c, c+k*n)), y, y+h))
        u = e
    core.box(PLASTER, u, size, 0, .28, low, T, top=False)
    solid_.append((u, size))
    # The dado follows the slope of the walk.
    for s, e in [(0, size)]:
        n = max(1, round((e-s)/1.3))
        doors = [(o[0], o[1]) for o in openings if o[2] is None]
        knots = sorted({*[s+(e-s)*i/n for i in range(n+1)], *[c for d in doors for c in d]})
        for c, d in zip(knots, knots[1:]):
            if any(o[0]-.01 <= c and d <= o[1]+.01 for o in doors):
                continue
            g.facing(DADO, (0, -1, 0), (c, -.006, foot(c)-.15), (d, -.006, foot(d)-.15), (d, -.006, foot(d)+.72), (c, -.006, foot(c)+.72))
            g.facing(('Concrete', '875149'), (0, -1, 0), (c, -.01, foot(c)+.72), (d, -.01, foot(d)+.72), (d, -.01, foot(d)+.76), (c, -.01, foot(c)+.76))
            # Damp climbs out of the dado in a soft, uneven band.
            h0, h1 = (.16+.14*drift(p[0]+c*1.7, p[1]+c, 1.3, 5), .16+.14*drift(p[0]+d*1.7, p[1]+d, 1.3, 5))
            g.facing(('Concrete', 'b6ac9c'), (0, -1, 0), (c, -.004, foot(c)+.7), (d, -.004, foot(d)+.7), (d, -.004, foot(d)+.76+h1), (c, -.004, foot(c)+.76+h0))
    # On each pier one broad ragged loss, of very different size, and here and there a small one.
    for s, e in solid_:
        for big in (True, False):
            if e-s < 1 or fall.random() > (.8 if big else .45):
                continue
            for _ in range(12):
                n, h = (fall.uniform(.75, min(1.7, e-s-.15)), fall.uniform(.6, 1.35)) if big else (fall.uniform(.2, .4), fall.uniform(.15, .35))
                c = fall.uniform(s+.05, e-n-.05)
                y = foot(c+n/2)+fall.uniform(.8, max(.9, 2.75-h))
                if all(c > r+.12 or c+n < l-.12 or y > t_+.1 or y+h < b_-.1 for l, r, b_, t_ in holes_):
                    lost(g, c, c+n, y, y+h)
                    holes_.append((c, c+n, y, y+h))
                    break
    smears(g, size, T-.02, -1, ('b9b0a1', 'b3aa9b', 'beb5a7'), 4, .9)
    # Slab with a broken edge, yellow paint and moss below, and heavy brackets.
    f = kit.Local(muro_base, *p, base, a)
    f.box(SLAB, 0, size, -.84, .3, T, T+.15, foot=True)
    n = round(size/.65)
    for i in range(n):
        s, e = size*i/n, size*(i+1)/n
        k = rng.uniform(.02, .1)
        g.box(('Concrete', rng.choice(('75704f', '6a6648', '857a4c'))), s, e, -.84-k, -.84, T+rng.uniform(.0, .05), T+.15+rng.uniform(.0, .02), foot=True)
        if rng.random() < .75:
            w, d = rng.uniform(.25, .6), rng.uniform(.2, .55)
            c, v = min(size-w-.02, max(w+.02, rng.uniform(s, e))), rng.uniform(-.79, -.62)
            spot = [(c+w*cos(tau*j/9)*rng.uniform(.6, 1), v+d*(.5+.5*sin(tau*j/9))*rng.uniform(.75, 1)) for j in range(9)]
            g.facing(('Concrete', rng.choice(('6f6a3d', '8a7436', '5e5b3a', '75502f'))), (0, 0, -1), *[(c_, v_, T-.004) for c_, v_ in spot])
        if rng.random() < .35:
            for j in range(4):
                b = rng.uniform(0, tau)
                flora.spray(muros, ('Foliage', rng.choice(('4f6f35', '688a3f', '7d9a4a')), 'plain'), g.p(rng.uniform(s, e), -.86, T+.14), flora.heading(b, rng.uniform(.2, 1.1)),
                            flora.heading(b, 1.5), rng.uniform(.2, .42), .06, .6, .5)
    n = max(2, round(size/2.6))
    for i in range(n):
        c = size*(i+.5)/n
        g.prism(MAROON, [(-.76, T-.1), (-.62, T-.17), (-.3, T-.2), (-.14, T-.36), (0, T-.56), (0, T), (-.76, T)], c-.11, c+.11)
    # What is left of the upper wall.
    u, h = 0, .7
    while u < size-.05:
        w = min(size-u, rng.uniform(.3, .75))
        h = min(1.25, max(.22, h+rng.uniform(-.3, .3)))
        f.box(('Concrete', rng.choice(('bdb4a6', 'b5ac9e', 'c4bbad'))), u, u+w, 0, .24, T+.15, T+.15+h, top=False)
        g.box(('Concrete', rng.choice(('8c5545', '96604e', '7f4d3f'))), u+.01, u+w-.01, .01, .23, T+.15+h, T+.15+h+rng.uniform(.03, .09))
        u += w
    return T+base


north = shift(LOT_WALL[0], axis(*LOT_WALL[:2]), -.3)       # runs on into the wall of the neighbour
a, n = axis(north, LOT_WALL[1]), 4
size = dist(north, LOT_WALL[1])/n
crown = None
for i, holes in enumerate((((1.0, 2.15, None, 2.5), (4.7, 6.0, .95, 2.5)), ((1.3, 2.6, .95, 2.5), (5.1, 6.25, None, 2.55)),
                           ((1.0, 2.5, None, 2.6), (4.8, 6.1, .95, 2.5)), ((1.5, 2.75, .9, 2.45), (5.0, 6.25, .9, 2.45)))):
    crown = old_front(shift(north, a, i*size), shift(north, a, (i+1)*size), holes)
old_front(LOT_WALL[1], LOT_WALL[2], ((1.9, 3.6, .8, 2.75), (5.3, 6.7, .95, 2.6)), crown)

# Car park: streaked concrete wall, square posts and chain link, then the gate and a dark painted wall.
CREAM = ('Concrete', 'b5ad9c')


def rail(color, p, q, w, r=.025, sides=4):
    verjas.tube(color, [(*p[0], p[2]+w), (*q[0], q[2]+w)], r, sides)


def mesh(p, q, w0, w1, color=('Metal', '3a3f42'), cell=.34, r=.006):
    """Chain link drawn as two sets of slanted wires."""
    size, high = dist(p[0], q[0]), w1-w0
    at_ = lambda s, w: (*[p[0][k]+(q[0][k]-p[0][k])*s/size for k in (0, 1)], p[2]+(q[2]-p[2])*s/size+w)
    n = ceil((size+high)/cell)
    for i in range(n):
        c = (i+.5)*cell
        s0, s1 = max(0, c-high), min(size, c)
        if s1-s0 < .05:
            continue
        for flip in (0, 1):
            f0, f1 = (s0, w0+c-s0), (s1, w0+c-s1)
            if flip:
                f0, f1 = (s0, w1-(c-s0)), (s1, w1-(c-s1))
            a, b = at_(*f0), at_(*f1)
            verjas.face(color, (*a[:2], a[2]-r), (*b[:2], b[2]-r), (*b[:2], b[2]+r), (*a[:2], a[2]+r))
            verjas.face(color, (*a[:2], a[2]+r), (*b[:2], b[2]+r), (*b[:2], b[2]-r), (*a[:2], a[2]-r))


def fence(p, q, n, high, post, color, tones, link=True, face=1):
    a = axis(p, q)
    marks = [shift(p, a, dist(p, q)*i/n) for i in range(n+1)]
    for i, (s, t) in enumerate(zip(marks, marks[1:])):
        g, size, low = bay(s, t, high+rng.uniform(-.05, .05), color, .16, face=face, sink=1.2)
        smears(g, size, high-.02, face, tones, 9, 1.3)
        smears(g, size, high-.02, -face, tones, 4, 1.0, -face*.16)
        for w in (.62, 1.22):
            if high > w+.3:
                g.facing(('Concrete', blend(color[1], '6f675b', .35)), (0, face, 0), (0, face*.005, w), (size, face*.005, w), (size, face*.005, w+.018), (0, face*.005, w+.018))
        if link:
            s_, t_ = ((m, None, level(*shift(m, a, 0, face*.3))) for m in (shift(s, a, 0, -face*.08), shift(t, a, 0, -face*.08)))
            mesh(s_, t_, high+.02, post-.12, cell=.26)
            rail(GALV, s_, t_, post-.12, .02)
    for m in marks:
        h = level(*shift(m, a, 0, face*.3))
        f = kit.Local(muro_base, *shift(m, a, 0, -face*.08), h, a)
        f.box(('Concrete', blend(color[1], '8c8475', .4)), -.13, .13, -.14, .14, -1.1, post)
    return marks


RUST = ('a08f79', '9f9381', '968773', 'a89d8b', '93806a')
slot = fence(PARK_WALL[0], PARK_WALL[1], 1, 2.1, 3.4, ('Concrete', 'a59d8d'), RUST, face=-1)
fence(shift(PARK_WALL[1], BA, .3), PARK_WALL[2], 4, 1.95, 3.55, CREAM, RUST, face=-1)
fence(PARK_WALL[3], PARK_WALL[4], 5, 1.9, 3.3, CREAM, RUST, face=-1)
# One dark wall runs south from the corner to the house by the sea, with plain colour fields towards the car park.
NIGHT = ('Concrete', '3b3f46')
NORTH_HUES = ['cfcabd', 'b9bcbb', '8e959a', '5d666e', '4a525b', '4a525b', 'c98a2f']
SOUTH_HUES = ['c8a23c', '4f8d8a', 'b4553f', '6e8f4a', 'cfcabd', '7c5a86', '3f6f9a', 'd08a5a']


def fields(g, size, v, lo, hi, hues, count, side, keep=1):
    """Interlocking plain colour patches."""
    frame = box(.1, lo, size-.1, hi)
    seeds_ = MultiPoint([(rng.uniform(.1, size-.1), rng.uniform(lo, hi)) for _ in range(count)])
    for cell in get_parts(voronoi_polygons(seeds_, extend_to=frame)):
        for patch in polygons(cell.intersection(frame).buffer(-.12).buffer(.1, quad_segs=2).simplify(.02)):
            if rng.random() < keep:
                g.facing(('Concrete', rng.choice(hues)), (0, side, 0), *[(u, v+side*.006, w) for u, w in patch.exterior.coords[:-1]])


m0, m1 = PARK_WALL[4:]
n, a = 5, axis(*PARK_WALL[4:])
for i in range(n):
    s, t = shift(m0, a, dist(m0, m1)*i/n), shift(m0, a, dist(m0, m1)*(i+1)/n)
    g, size, low = bay(s, t, 2.7, NIGHT, .18, face=-1, lip=('Concrete', '555a60'), sink=1.2)
    # Towards Calle 6a it is dark and weathered with a few flat patches; the colours face the cars.
    fields(g, size, 0, .5, 2.3, ('4b5660', '5a4a55', '47605e', '6b5a44'), 6, -1, .45)
    smears(g, size, 2.68, -1, ('53575c', '4a4e54', '2e3136'), 6, 1.0, -.008)
    if i < 2:
        fields(g, size, .18, .5, 2.4, NORTH_HUES, 13, 1, .6)
    else:
        fields(g, size, .18, low+.35, 2.5, SOUTH_HUES, 16, 1, .95)
    smears(g, size, 2.68, 1, ('53575c', '2e3136'), 3, .6, .188)
for s in (m0, m1):
    f = kit.Local(muro_base, *s, level(*shift(s, a, 0, .4)), a)
    f.box(('Concrete', 'a59d8d'), -.14, .14, -.13, .16, -1.2, 3.3 if s is m0 else 2.9)
# Low painted wall towards the beach.
q0, q1 = (-1647.53, 2151.53), (-1657.8, 2157.05)
for i in range(3):
    s, t = (shift(q0, axis(q0, q1), dist(q0, q1)*k/3) for k in (i, i+1))
    g, size, low = bay(s, t, 1.5, ('Concrete', '4f8783'), .16, face=1, lip=('Concrete', '8b9a97'), sink=1.0)
    fields(g, size, 0, .25, 1.35, ('3f6f73', '6aa39c', '2f4f55', '8fb3a6'), 7, 1, .8)
# Double gate of chain link in thin steel frames, closed.
g0, g1 = PARK_WALL[2], PARK_WALL[3]
ga = axis(g0, g1)
size = dist(g0, g1)
for k in (0, 1):
    s, t = shift(g0, ga, .16+k*(size/2-.1)), shift(g0, ga, size/2-.06+k*(size/2-.1))
    hs, ht = level(*shift(s, ga, 0, -.35)), level(*shift(t, ga, 0, -.35))
    s_, t_ = (s, None, max(hs, ht)), (t, None, max(hs, ht))
    for w in (.12, 1.15, 2.25):
        rail(GALV, s_, t_, w, .024)
    for m in (s_, t_):
        verjas.post(GALV, m[0], m[0], m[2]+.1, m[2]+2.28, .026, .026, 5)
    mesh(s_, t_, .14, 2.23, ('Metal', '6b7073'), .26)

# Alley gate beside the old house on Brid: white pier, iron bars and a coil of wire.
ap = alley.boundary.intersection(street.buffer(.1))
aw, _, ae, _ = ap.bounds
al = [(aw+.1, brid_z(aw)+4.15-.35), (ae-.1, brid_z(ae)+4.15-.1)]
gate_line = alley.intersection(LineString([(-1720, 2103.55), (-1713, 2104.4)]))
if gate_line.length > .5:
    p, q = gate_line.coords[0], gate_line.coords[-1]
    a, size, h = axis(p, q), dist(p, q), scene.walk_y(*p)
    f, b = kit.Local(muro_base, *p, h, a), kit.Local(verjas, *p, h, a)
    f.box(WHITEWASH, .02, .32, -.15, .15, -.3, 2.5)
    b.box(('Concrete', 'c9cdd0'), -.0, .36, -.19, .19, 2.5, 2.6, foot=True)
    for w in (.15, 1.2, 2.25):
        b.box(DARK, .32, size-.02, -.018, .018, w, w+.04, foot=True)
    n = round((size-.34)/.12)
    for k in range(1, n+1):
        u = .32+(size-.36)*k/n
        b.lathe(DARK, [(.011, .05), (.011, 2.4), (0, 2.5)], 4, u=u, cap=False)
    coil = [(*shift(p, a, i/40*size, .17*cos(tau*i/7)), h+2.72+.17*sin(tau*i/7)) for i in range(41)]
    verjas.tube(('Metal', '8b9092'), coil, .007, 3)

# Sea end of Calle 5a: low parapet on the curved rim ------------------------------------
free = whole.boundary.intersection(box(-1616, 2113, -1602, 2124)).difference(merge(scene.buildings.buffer(.25), street.difference(whole.buffer(-1)).buffer(0).intersection(box(0, 0, 1, 1))))
pretil = scene.part('Cercas', 'Mid Pretil del mar')
scene.riser(firme, ('Ground', '8a867c', 'plain'), free, lambda x, z: scene.ground(x, z)-.5, lambda x, z: level(x, z))
for g in sorted(lines(free), key=lambda g: -g.length)[:1]:
    n = max(4, round(g.length/1.5))
    marks = [g.interpolate(i/n, normalized=True).coords[0] for i in range(n+1)]
    centre = whole.intersection(box(-1613, 2114, -1604, 2121)).centroid.coords[0]
    inward = lambda p, d: (p[0]+(centre[0]-p[0])*d/dist(p, centre), p[1]+(centre[1]-p[1])*d/dist(p, centre))
    for i, (p, q) in enumerate(zip(marks, marks[1:])):
        h0, h1 = scene.road_y(*p), scene.road_y(*q)
        for b0, b1, d0, d1, color in ((-.4, .78, .03, .23, ('Concrete', rng.choice(('cfcdc4', 'c8c6bd', 'd5d3ca')))), (.78, .87, 0, .27, ('Concrete', 'b9b7ae'))):
            ring_ = [(inward(p, d1), h0), (inward(q, d1), h1), (inward(q, d0), h1), (inward(p, d0), h0)]
            if sum((a[0][0]-b[0][0])*(a[0][1]+b[0][1]) for a, b in zip(ring_, ring_[1:]+ring_[:1])) < 0:
                ring_ = ring_[::-1]
            pretil.solid(color, [(*c, h+b0) for c, h in ring_], [(*c, h+b1) for c, h in ring_], foot=b0 > 0)
        drips(muros, inward(p, .236), inward(q, .236), h0, h1, .775, ('Concrete', 'bbb9b0'), 4)

# Lots behind the walls ------------------------------------------------------------------
solares = scene.part('Suelo', 'Near Solares')
lay(solares, DIRT, lot, lot_y)
for _ in range(26):
    w, n, e, s = lot.bounds
    x, z = rng.uniform(w, e), rng.uniform(n, s)
    if lot.buffer(-.6).contains(Point(x, z)):
        lay(solares, ('Ground', rng.choice(('93877a', '6b5d4b', '80735f')), 'plain'), Point(x, z).buffer(rng.uniform(.25, .8), 3).intersection(lot), lot_y, offset=.01)
        flora.lobe(solares, ('Foliage', rng.choice(('8f857a', 'a29889', '7a6a5c')), 'bark'), rng, (x, z, lot_y(x, z)+.03), rng.uniform(.1, .25), rng.uniform(.08, .2), .1, 5)
park = park.buffer(.015)
slabs, joints = sawn(park, axes['brid'], (4.2, 5.2), 62)
rows = [LineString([bp(40, v), bp(125, v)]) for v in (8.6, 13.4, 18.3, 23.0, 27.9, 32.6, 37.5, 42.4, 47.0, 52.0)]
for g in slabs:
    for h in pieces(g, rows):
        lay(solares, ('Ground', rng.choice(('8f8f8b', '8c8c87', '92928d', '8a8a85')), 'broom'), h, park_y, Weave(axes['brid'], scale=.4))
for j in joints+rows:
    lay(solares, ('Ground', '5f5d57', 'plain'), j.buffer(.018, cap_style='flat').intersection(park), park_y, offset=.006)
# Long damp patch with two round kerbs, as seen from the air.
damp_line = LineString([(-1669.5, 2121.5), (-1672.5, 2131), (-1673, 2141), (-1669, 2150)])
blot = []
for d, wide in ((.0, .3), (2, 2.2), (6, 3.2), (11, 2.7), (16, 3.1), (21, 2.3), (26, 1.6), (29.5, .3)):
    p, a = Frame(damp_line).at(min(d, damp_line.length-.01))
    blot.append((shift(p, a, 0, wide*rng.uniform(.8, 1.15)), shift(p, a, 0, -wide*rng.uniform(.8, 1.15))))
blot = Polygon([p for p, _ in blot]+[q for _, q in blot[::-1]]).buffer(-.5).buffer(.9).buffer(-.4)
for shape, tone_, up in ((blot, '73746f', .008), (blot.buffer(-.75), '5f615e', .012)):
    lay(solares, ('Ground', tone_, 'broom'), shape.intersection(park), park_y, Weave(axes['brid'], scale=.4), up)
for c, r in (((-1672.6, 2125.6), 1.25), ((-1670.4, 2129.2), 1.1)):
    disc = Point(c).buffer(r, quad_segs=6)
    lay(solares, ('Ground', '8b7b62', 'plain'), disc.intersection(park), park_y, offset=.018)
    lay(solares, ('Ground', '6b665b', 'broom'), disc.buffer(-.16).intersection(park), park_y, offset=.024)
for _ in range(30):
    x, z = rng.uniform(-1694, -1646), rng.uniform(2113, 2150)
    spot = Point(x, z).buffer(rng.uniform(.3, 1.1), 3).intersection(park)
    if spot.area > .2 and blot.distance(Point(x, z)) > 1:
        lay(solares, ('Ground', rng.choice(('7c7c77', '9d9c95', '74736d')), 'broom'), spot, park_y, offset=.004)
cracks(solares, park, park_y, 60)
lay(solares, ('Ground', '5f5a3e', 'soil'), verge, verge_y)
# Booth with a thin sheet roof beside the gate.
q = (-1677.2, 2112.9)
f = kit.Local(muro_base, *q, park_y(*q), BA)
f.box(('Concrete', 'c3c0b5'), -.8, .8, -.75, .75, -.5, 2.15)
g = kit.Local(muros, *q, park_y(*q), BA)
for side, at_, s0, s1, w0, w1 in (('+v', .756, -.55, .55, 1.0, 1.75), ('-u', -.806, -.45, .45, 1.0, 1.75), ('+u', .806, -.5, .25, .02, 1.95)):
    g.panel(('Concrete', '6a6355'), side, at_, s0-.06, s1+.06, max(0, w0-.06), w1+.06)
    g.panel(('Concrete', '2c3234' if w0 > .5 else '51606a'), side, at_+(.006 if side[0] == '+' else -.006), s0, s1, w0, w1)
g.prism(('Metal', '8296a1'), [(-1.05, 2.1), (1.05, 2.3), (1.05, 2.34), (-1.05, 2.14)], -1.1, 1.1)
for u in (-.95, -.57, -.19, .19, .57, .95):
    g.prism(('Metal', '6d818c'), [(-1.05, 2.14), (1.05, 2.34), (1.05, 2.365), (-1.05, 2.165)], u-.03, u+.03)

# Yard at the south end of Calle 6a: old patched concrete round the tree.
slabs, joints = sawn(yard, axes['seis_s'], (2.4, 3.4), 30)
for g in slabs:
    lay(firme, rng.choice(LOT+MOSSY[:2]+CEMENT[3:4]), g, scene.road_y, Weave(axes['seis_s'], scale=.5))
for j in joints:
    lay(firme, ('Ground', '5a554d', 'plain'), j.buffer(.014, cap_style='flat').intersection(yard), scene.road_y, offset=.005)
cracks(firme, yard, scene.road_y, 34)
for _ in range(16):
    x, z = rng.uniform(-1644, -1628), rng.uniform(2117, 2132)
    spot = Point(x, z).buffer(rng.uniform(.25, .8), 3).intersection(yard)
    if spot.area > .1:
        lay(firme, ('Ground', rng.choice(('6f6a5d', '7a7466', '9a9486')), 'broom'), spot, scene.road_y, offset=.004)
outer = yard.boundary.difference(merge(whole, park, scene.buildings).buffer(.12))
scene.riser(firme, ('Ground', '85827a', 'plain'), outer, lambda x, z: scene.ground(x, z)-.3, scene.road_y)
scene.riser(solares, SOIL, merge(lot_out, park_out), lambda x, z: scene.ground(x, z)-.25, lambda x, z: level(x, z), 2.5)
rest = whole.boundary.intersection(box(-1645, 2113.5, -1634, 2119)).difference(merge(scene.buildings, park, yard).buffer(.1))
scene.riser(firme, ('Ground', '85827a', 'plain'), rest, lambda x, z: scene.ground(x, z)-.25, lambda x, z: level(x, z))
scene.riser(solares, ('Ground', '85827a', 'plain'), alley.boundary.difference(merge(street, scene.buildings).buffer(.1)), lambda x, z: scene.ground(x, z)-.25, scene.walk_y)

# Planting --------------------------------------------------------------------------------
macizos = scene.part('Jardines', 'Near Setos y macizos')
macetas = scene.part('Jardines', 'Near Macetas')
RUSTY = '4d2f22', '7a3524', '9c4a2b', '6b6b2c', 'b06a34'
WINE = '3b1f29', '55283a', '6d3147', '7c3c4f'
GOLD = '5f7a2a', '86992f', 'aab33c', 'c2c14a'
number = 0


def parts():
    global number
    number += 1
    return scene.part('Arbolado', f'Near Copa {number:02}'), scene.part('Arbolado', f'Mid Tronco {number:02}')


floor_at = level


def mound(part, x, z, size, tones=flora.BUSHY, h=None, spread=None, accent=None):
    """Rounded shrub of any colour. accent adds flower cards."""
    h, w = floor_at(x, z) if h is None else h, spread or size*.62
    c = (x, z, h+size*.45)
    flora.lobe(part, ('Foliage', tones[0], 'leaf'), rng, c, w*.9, size*.45, size*.48, 7, scale=1.7)
    flora.crown(part, rng, [(c, w, size*.52)], tones, round(20+14*w), .34+.26*w, .25, .6)
    for i in range(round(9*w) if accent else 0):
        a, lift_ = rng.uniform(0, tau), rng.uniform(.1, 1.2)
        p = flora.add(c, (flora.heading(a, lift_), w*.98), (flora.UP, 0))
        flora.card(part, ('Foliage', rng.choice(accent), 'leaf'), rng, p, flora.heading(a, lift_), .22)
    scene.counts['matas'] += 1


def spikes(part, x, z, size, tones, h=None, leaves=16):
    """Cordyline or croton: upright strap leaves."""
    h = floor_at(x, z) if h is None else h
    for i in range(leaves):
        a, lift_ = i*flora.GOLDEN, rng.uniform(.5, 1.35)
        p = (x+.1*size*cos(a), z+.1*size*sin(a), h+size*rng.uniform(.05, .5))
        leaf_ = size*rng.uniform(.45, .65)
        flora.spray(part, ('Foliage', rng.choice(tones), 'plain'), p, flora.heading(a, lift_), flora.heading(a, lift_+pi/2), leaf_, leaf_*.22, rng.uniform(.1, .4), .45)


def box_pot(part, x, z, h, a, size, high, color, ribs=False):
    """Square concrete planter with a rim and soil."""
    f = kit.Local(part, x, z, h, a)
    c, k = ('Concrete', color), size/2
    f.box(c, -k, k, -k, k, -.03, high, top=False)
    for p in ((-k, k, -k, -k+.07), (-k, k, k-.07, k), (-k, -k+.07, -k+.07, k-.07), (k-.07, k, -k+.07, k-.07)):
        f.flat(c, [(p[0], p[2]), (p[1], p[2]), (p[1], p[3]), (p[0], p[3])], high)
    f.flat(('Concrete', '4a3b2c'), [(-k+.07, -k+.07), (k-.07, -k+.07), (k-.07, k-.07), (-k+.07, k-.07)], high-.05)
    if ribs:
        for w in (.2, .4, .6):
            for side in ('+u', '-u', '+v', '-v'):
                f.panel(('Concrete', '6f7273'), side, k+.004 if side[0] == '+' else -k-.004, -k, k, high*w, high*w+.03)
    scene.counts['macetas'] += 1


def bowl(x, z):
    """White concrete bowl on a short foot, red bromeliads."""
    h = footing(x, z)
    f = kit.Local(macetas, x, z, h)
    shell = ('Concrete', 'd9d7ce')
    f.lathe(shell, [(.3, -.03), (.27, .14), (.36, .2), (.5, .42), (.55, .66), (.57, .68), (.57, .76), (.49, .76), (.47, .68)], 16, cap=False)
    f.face(('Concrete', '4a3b2c'), *f.ring(.48, .69, 16))
    for i in range(9):
        r, a = (.3 if i else 0), i*flora.GOLDEN
        c = x+r*cos(a), z+r*sin(a)
        for k in range(9):
            b, lift_ = k*flora.GOLDEN+i, rng.uniform(.45, 1.15)
            flora.spray(macetas, ('Foliage', rng.choice(('3e5a33', '4c6b3a', '5d7a42', '6b5a3a')), 'plain'), (*c, h+.7), flora.heading(b, lift_), flora.heading(b, lift_+pi/2), rng.uniform(.3, .5), .07, .45, .4)
        for k in range(3):
            b = k*2.1+i
            flora.spray(macetas, ('Foliage', rng.choice(('b7352c', 'c84a34', '9c2b2a')), 'plain'), (*c, h+.72), flora.heading(b, 1.3), flora.heading(b, 1.3+pi/2), rng.uniform(.5, .72), .07, .2, .5)
    scene.counts['macetas'] += 1


# One at the west corner of Calle 6a, on the nose by the palace, and one at the plaza corner of Calle 7a.
q = -1629.95, 1980.7
assert kerb_line.distance(Point(q)) > .72 and scene.buildings.distance(Point(q)) > .6, 'The bowl does not fit behind the kerb'
bowl(*q)
spot = walk.buffer(-.62)
x, z = -1653.2, 1978.4
q = min(polygons(spot), key=Point(x, z).distance)
q = (x, z) if q.contains(Point(x, z)) else q.exterior.interpolate(q.exterior.project(Point(x, z))).coords[0]
assert dist(q, (x, z)) < 1, 'The bowl planter does not fit at its observed place'
bowl(*q)


def wax_palm(x, z, h, size, canes=5):
    """Red sealing-wax palm: red shafts under arching fronds."""
    for i in range(canes):
        a = tau*i/canes
        macetas.tube(('Foliage', 'a8402e'), [(x+.1*cos(a), z+.1*sin(a), h), (x+.2*cos(a), z+.2*sin(a), h+size*.5)], .018, 3)
        for k in range(4):
            lift_ = rng.uniform(.5, 1.3)
            flora.spray(macetas, ('Foliage', rng.choice(flora.FRONDS), 'palm'), (x+.2*cos(a), z+.2*sin(a), h-.05+size*.5), flora.heading(a+k*1.6, lift_),
                        flora.heading(a+k*1.6, lift_+pi/2), size*.42, size*.2, .4, scale=.8)


x, z = bp(5.4, 4.0)
h = terrace_y(x, z)
box_pot(macetas, x, z, h, BA, .8, .75, '8d9091', True)
wax_palm(x, z, h+.7, 2.4)
x, z = bp(10.9, 4.35)
h = terrace_y(x, z)
kit.planter(macetas, x, z, h, .36, .55, '8a8c8a')
wax_palm(x, z, h+.5, 1.9, 4)
# Dense clump against the block wall of the old house, in front of the white wall.
bed = Polygon([bp(7.2, 5.75), bp(12.6, 5.75), bp(12.6, 7.6), bp(7.2, 7.6)]).intersection(terrace.buffer(-.24))
lay(macizos, SOIL, bed, terrace_y, offset=.012)
spots = [(bp(8.3, 6.4), 3.2), (bp(9.9, 6.5), 4.0), (bp(11.2, 6.3), 3.4)]
for (x, z), high in spots:
    near, core = parts()
    flora.palm(scene, near, core, x, z, terrace_y(x, z), height=high, fronds=11, reach=1.7)
    scene.counts['palmas'] += 1
for u, v, size in ((7.8, 6.3, 1.6), (9.1, 6.1, 1.3), (10.5, 6.2, 1.7), (11.7, 6.4, 1.5)):
    flora.heliconia(scene, macizos, *bp(u, v), terrace_y(*bp(u, v)), size)
for u, v, size in ((8.6, 5.95, .8), (10.0, 5.95, .7), (11.1, 5.95, .9)):
    mound(macizos, *bp(u, v), size, spread=.42)
# Thin white mast by the pier.
f = kit.Local(muebles, *bp(6.9, 6.7), terrace_y(*bp(6.9, 6.7)), BA)
f.lathe(('Metal', 'd5d8da'), [(.05, 0), (.045, 4.9)], 7)

# Brid, north walk: leaning street tree, potted palm, shrub and pots by the kerb.
q, a = kerbspot(-1664.5, 2103, .34)
h = level(*q)
near, core = parts()
bark = ('Foliage', '7a6a58', 'bark')
tip = (q[0]-.35, q[1]+.5)
flora.limb(core, bark, [(*q, h-.1), (q[0]-.05, q[1]+.1, h+.9), (q[0]-.25, q[1]+.3, h+1.9), (*tip, h+2.8)], [.09, .06, .05, .04], 6)
balls = []
for i, (b, r, w) in enumerate(((.3, .9, 3.6), (1.7, 1.0, 3.9), (3.0, 1.1, 3.4), (4.4, .9, 3.8), (5.5, .8, 3.3), (0, .1, 4.4))):
    c = (tip[0]+r*cos(b), tip[1]+r*sin(b), h+w)
    flora.limb(near, bark, [(*tip, h+2.7), c], [.03, 0], 4)
    balls.append((c, .75, .45))
flora.lobe(core, ('Foliage', '55793a', 'leaf'), rng, (*tip, h+3.8), 1.1, .6, .4, 7)
flora.crown(near, rng, balls, ('4c7433', '64903f', '7fa94c', '9cc062'), 120, .5, .35, .6)
scene.counts['árboles'] += 1


def potted_palm(x, z, h, height, fronds, reach):
    """Small palm. The kit's wide core reads as dark speckle from below, so it shrinks to a plain heart under the fronds."""
    near, core = parts()
    flora.palm(scene, near, core, x, z, h, height=height, fronds=fronds, reach=reach)
    for i, (color, pts, uv) in enumerate(core.faces):
        if len(color) > 2 and color[2] == 'feather':
            core.faces[i] = ('Foliage', '4f7434', 'leaf'), [(x+(px-x)*.3, z+(pz-z)*.3, y-.04) for px, pz, y in pts], None


q, a = kerbspot(-1660.5, 2103.6, .55)
h = footing(*q)
kit.planter(macetas, *q, h, .3, .42, 'a5573a')
potted_palm(*q, h+.35, 2.5, 15, 2.3)
potted_palm(q[0]+.16, q[1]-.12, h+.35, 1.7, 9, 1.6)
q, a = kerbspot(-1658.9, 2103.8, .5)
kit.planter(macetas, *q, footing(*q), .33, .45, 'b0623f')
mound(macetas, *q, 1.7, h=level(*q)+.4, spread=.72)
for i, x in enumerate((-1663.4, -1662.4, -1661.7, -1657.9, -1657.2, -1656.3)):
    q, a = kerbspot(x, brid_z(x)-2.6, rng.uniform(.38, .6))
    h, r = footing(*q), rng.uniform(.14, .22)
    kit.planter(macetas, *q, h, r, r*1.6, rng.choice(('b0623f', 'a5573a', 'c9c3b4', '5f6f86')))
    if i % 2:
        spikes(macetas, *q, .6, flora.HELICONIA if i != 3 else WINE, h+r*1.45, 13)
    else:
        mound(macetas, *q, .62, GOLD if i == 4 else flora.BUSHY, h+r*1.4, .29, ('c9455a', 'd66a7a') if i == 0 else None)
# Terracotta and dark planters on Calle 6a, and pots on the west side of Calle 5a.
for key, s, side, kind in (('seis_s', 2083, 1, 'croton'), ('seis_s', 2079.2, 1, 'small'), ('seis_s', 2077.9, 1, 'small'), ('seis_s', 2071.8, 1, 'box'), ('seis_s', 2076.4, 1, 'box'),
                           ('cinco', 2085.3, 0, 'small'), ('cinco', 2086.4, 0, 'leaf'), ('cinco', 2087.4, 0, 'small'), ('cinco', 2089.2, 0, 'leaf')):
    x, z = on_walk(key, s, side, .32 if kind != 'box' else .36)
    h = footing(x, z)
    scene.counts['macetas'] += 1
    if kind == 'box':
        box_pot(macetas, x, z, h, heading(x, z), .5, .5, '3c3e40')
        mound(macetas, x, z, .8, h=h+.42, spread=.3)
    elif kind == 'croton':
        kit.planter(macetas, x, z, h, .25, .42, 'b0623f')
        spikes(macetas, x, z, 1.15, RUSTY+GOLD, h+.38, 20)
    else:
        kit.planter(macetas, x, z, h, .17, .28, rng.choice(('b0623f', 'a5573a', '8d8b84')))
        spikes(macetas, x, z, .7 if kind == 'leaf' else .48, flora.BUSHY if kind == 'leaf' else RUSTY, h+.25, 14)
# Folded parasol and a small table of the café on Calle 6a.
x, z = on_walk('seis_s', 2074.1, 1, .36)
kit.umbrella(muebles, x, z, level(x, z), 'dcd9cf', 1.3, False, heading(x, z))
x, z = on_walk('seis_s', 2075.1, 1, .33)
kit.cafe_table(muebles, x, z, level(x, z), heading(x, z), 2, '2b2d2f')

# Mapped trees beside the driveway, the one in the lot and the row at the edge of the car park.
ring_wall = Point(-1634.2, 2122.6)
for (x, z), high, wide, kind in (((-1634.2, 2122.6), 9.2, 4.2, flora.broad_tree), ((-1623.1, 2126), 6.1, 2.9, flora.broad_tree)):
    near, core = parts()
    kind(scene, near, core, x, z, scene.ground(x, z), height=high, spread=wide)
    scene.counts['árboles'] += 1
corona = scene.part('Jardines', 'Near Murete del árbol')
n = 18
for i in range(n):
    b0, b1 = tau*i/n, tau*(i+1)/n
    pts = [(ring_wall.x+r*cos(b), ring_wall.y+r*sin(b)) for r, b in ((1.5, b0), (1.5, b1), (1.72, b1), (1.72, b0))]
    h = scene.road_y(ring_wall.x, ring_wall.y)
    corona.solid(('Concrete', rng.choice(('a7a399', '9f9b91', 'aeaaa0'))), [(*p, h-.7) for p in pts], [(*p, h+.5) for p in pts], foot=False)
corona.face(SOIL, *[(ring_wall.x+1.5*cos(tau*i/n), ring_wall.y+1.5*sin(tau*i/n), scene.road_y(ring_wall.x, ring_wall.y)+.4) for i in range(n)])
near, core = parts()
flora.broad_tree(scene, near, core, -1673.6, 2080.5, lot_y(-1673.6, 2080.5), height=6.8, spread=2.3)
scene.counts['árboles'] += 1
# The row stands close together, so the crowns form one uneven hedge as in the aerial photograph.
for i, (high, wide, off) in enumerate(((4.9, 2.6, .2), (5.7, 3.1, -.5), (5.1, 2.7, .6), (6.0, 3.3, -.1), (4.8, 2.6, .5), (5.6, 3.0, -.4), (5.3, 2.9, .3), (5.9, 3.1, -.3), (4.7, 2.5, .3))):
    if not i % 2:
        near, core = parts()
    x, z = -1692.2+15.9*i/8+off*.85, 2124.5+23.4*i/8-off*.55
    if scene.ground(x, z) < .9:
        continue
    flora.round_tree(scene, near, core, x, z, scene.ground(x, z)-.05, height=high, spread=wide, clipped=False)
    scene.counts['árboles'] += 1
# Climber over the wall at the corner of the car park.
for (p, q), n in (((PARK_WALL[0], PARK_WALL[1]), 9),):
    a = axis(p, q)
    balls = []
    for i in range(n):
        u = dist(p, q)*(i+.5)/n
        c = shift(p, a, u, -.12)
        h = level(*shift(p, a, u, -.5))
        balls.append(((*c, h+rng.uniform(1.9, 2.5)), rng.uniform(.38, .55), rng.uniform(.3, .45)))
    for c, r, rise in balls:
        flora.lobe(macizos, ('Foliage', '2f4a22', 'leaf'), rng, c, r*.8, rise*.8, .3, 6, scale=1.6)
        for k in range(3):
            o = shift((c[0], c[1]), a, rng.uniform(-.3, .3), -.16)
            flora.spray(macizos, ('Foliage', rng.choice(('3d5f2b', '4d7434', '5f8a3f')), 'leaf'), (*o, c[2]-.1), (0, 0, -1), (-a[1]*-1, a[0]*-1, 0), rng.uniform(.5, 1.0), .35, .1, scale=1.4)
    flora.crown(macizos, rng, balls, flora.BUSHY, 110, .42, .3, .9)
# Weeds in the gutters and dry leaves on the south side of Brid.
hierba = scene.part('Jardines', 'Near Hierba y hojas secas')
weedy = merge(kerb_line.intersection(merge(box(-1640, 1975, -1618, 2040), box(-1672, 1975, -1655, 2040), box(-1672, 2060, -1660, 2104), box(-1700, 2100, -1644, 2114))).buffer(.05),
              wall_line.intersection(box(-1672, 1975, -1660, 2034)).buffer(.07)).intersection(ground_all)
flora.tufts(scene, hierba, weedy, level, 2.2, .1)
flora.tufts(scene, hierba, lot.buffer(-.3), lot_y, .8, .22)
n = 0
while n < 260:
    x = rng.uniform(-1735, -1646)
    z = brid_z(x)+rng.uniform(1.2, 4.2)
    p = Point(x, z)
    if not ground_all.contains(p) or rng.random() < min(.95, kerb_line.distance(p)*1.3):
        continue
    n += 1
    b, r, h = rng.uniform(0, tau), rng.uniform(.03, .065), level(x, z)+.022
    hierba.face(('Foliage', rng.choice(('8a6a3a', '6f5530', 'a3823f', '5f4a30')), 'plain'), *[(x+r*k*cos(b+t), z+r*k*sin(b+t), h+e) for t, k, e in
                ((0, 1.3, 0), (pi/2, .5, .012), (pi, 1, .004), (-pi/2, .5, .012))][::-1])

# Small things ---------------------------------------------------------------------------
def drum(x, z, color, r=.28, high=.86):
    """Ribbed metal drum used as a litter bin."""
    f = kit.Local(muebles, x, z, level(x, z))
    c = ('Metal', color)
    f.lathe(c, [(r, 0), (r, .28), (r+.015, .3), (r, .32), (r, .56), (r+.015, .58), (r, .6), (r, high), (r-.03, high)], 12, cap=False)
    f.face(BLACK, *f.ring(r-.03, high-.08, 12))
    scene.counts['papeleras'] += 1


drum(*on_walk('seis_s', 2089.6, 0, .35), '2e3134')
q = shift(PARK_WALL[2], ga, -1.5, -.42)
f = kit.Local(muebles, *q, level(*q), ga)
f.prism(GREEN, [(-.27, .08), (.25, .08), (.31, .95), (-.33, .95)], -.27, .27)
f.prism(GREEN, [(-.36, .95), (.34, .95), (.32, 1.0), (-.34, 1.06)], -.3, .3)
for u in (-.22, .22):
    f.box(BLACK, u-.04, u+.04, -.3, -.16, 0, .16)
# Loose grey step at the end of the garage apron on Calle 7a.
q, a = kerbspot(*on_walk('siete_n', 2018.2, 1, .9), -.24)
f = kit.Local(muebles, *q, scene.road_y(*q), a)
grey, torn, dirt = ('Concrete', '928e85'), ('Concrete', 'a69f92'), ('Concrete', '6c675c')
block = [(-.47, -.2), (.3, -.2), (.475, -.07), (.48, .2), (-.33, .205), (-.48, .1)]
upper = [(-.455, -.185), (.24, -.187), (.455, -.01), (.462, .185), (-.3, .188), (-.46, .07)]
waist = [(-.47, -.2), (.34, -.2), (.478, -.11), (.48, .2), (-.35, .205), (-.48, .12)]
for i in range(6):
    u, v = waist[i-1], waist[i]
    c = torn if i in (2, 5) else grey                      # two knocked-off corners
    f.face(c, (*u, -.03), (*v, -.03), (*v, .07+.012*(i % 3)), (*u, .07+.012*((i-1) % 3)))
    f.face(c, (*u, .07+.012*((i-1) % 3)), (*v, .07+.012*(i % 3)), (*block[i], .125), (*block[i-1], .125))
    f.face(c if c == torn else ('Concrete', '9b978d'), (*block[i-1], .125), (*block[i], .125), (*upper[i], .145), (*upper[i-1], .145))
    a_, b_ = [(p[0]*1.008, p[1]*1.02) for p in (u, v)]     # earth splashed on the foot
    m = ((a_[0]+b_[0])/2, (a_[1]+b_[1])/2)
    f.face(dirt, (*a_, -.03), (*m, -.03), (*m, .06-.01*(i % 2)), (*a_, .025+.01*(i % 3)))
    f.face(dirt, (*m, -.03), (*b_, -.03), (*b_, .03+.01*((i+1) % 3)), (*m, .06-.01*(i % 2)))
f.flat(grey, upper, .145)
for (u, v, r), c in (((-.2, .05, .15), '7d786c'), ((.19, .08, .1), '837e72'), ((.02, -.1, .07), '76705f'), ((.33, .13, .05), '6c675c')):
    f.flat(('Concrete', c), [(u+r*k*cos(tau*i/8), v+r*.6*k*sin(tau*i/8)) for i, k in enumerate((1.05, .95, 1, .84, 1.08, .9, 1, .88))], .147)

# Blank octagonal sign on a bracket at the museum corner.
x, z = -1623.72, 1982.98
h = level(-1624.3, 1982.4)
f = kit.Local(muebles, x, z, h, axis((-1623.7, 1983), (-1620.9, 1983.25)))
f.bend(GALV, [(0, 2.55), (-.42, 2.55)], .018, 5)
f.bend(GALV, [(0, 2.05), (-.42, 2.05)], .018, 5)
for w, r, color, out in ((2.3, .36, 'e0e0dc', .012), (2.3, .33, 'a8322b', .018)):
    for side in (1, -1):
        f.facing(('Metal', color), (side, 0, 0), *[(side*out, -.42+r*cos(tau*(k+.5)/8), w+r*sin(tau*(k+.5)/8)) for k in range(8)])
scene.counts['señales'] += 1

# Plain levels for the middle distance and for afar -------------------------------------------
for name, size, drop in (('Mid Base', 5, -.05), ('Base lejana', 15, -.24)):
    under = scene.part('Suelo', name)
    far = size > 5
    todo = merge(whole, park, verge, yard)
    for color, shape, high in ((LAID, laid, scene.road_y), (LOT[0], plain_floor, scene.road_y), (CEMENT[0], merge(walk, alley).difference(kerb_line.buffer(.05)), scene.walk_y),
                               (('Ground', '7c7a73', 'broom'), terrace, scene.walk_y if far else terrace_y), (DIRT, lot, scene.ground if far else lot_y),
                               (LOT[0], park, park_y), (('Ground', '5f5a3e', 'soil'), verge, verge_y), (LOT[1], yard, scene.road_y)):
        shape = merge(*[g for g in polygons(shape.simplify(.15 if far else .03).intersection(todo)) if g.area > .05])
        lay(under, color, shape, high, None, drop, size=size)

if __name__ == '__main__':
    scene.build('Avenida Demetrio H. Brid and the parts of Calle 5a, 6a and 7a Oeste between Plaza Mayor, Avenida A and the sea. Street surfaces, walls, planting '
                'and furniture follow mapped features and open photographs. Sizes, levels and finishes are estimates.', 190000, 9000, 18)
