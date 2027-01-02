# SPDX-License-Identifier: GPL-3.0-or-later
"""Monte Oscuro · Calle 16: carriageway, kerbs, drains, sidewalk, verges, poles and trees.

Mapped (OpenStreetMap): centre line of Calle 16 (w623142754) and the mouths of Calle 2,
Calle Victoriano Lorenzo and Calle 97 A Oeste, the grass patch w1351207537, the footway
w835116159, the gates and the service drive on the south side, and the building outlines
that the floor leaves open.
Observed (Mapillary, January 2024): two asphalt lanes with a dashed yellow centre line and
white edge lines, a zebra crossing east of Calle Victoriano Lorenzo, a shallow V gutter and a
narrow concrete sidewalk on the north side, a drain behind that sidewalk west of Calle 2,
mostly covered by concrete slabs with open gaps between them, a red pipe handrail west of
Calle Victoriano Lorenzo and a flush gravel shoulder on its east corner, lot by lot verges of grass, concrete apron and dirt, flush
forecourts on the south side, concrete utility poles with can transformers, lamps and wires,
dense shade trees and planting.
Estimated: carriageway 6.6 m (6.0 m between edge lines) against the generic mapped 10 m.
The edge lines stand 2.93 camera heights apart and the camera sits about 2.0 m over the road,
judged from shared road marks in consecutive frames and from vehicles. Sidewalk 1.05 m,
drain depth, lot limits and positions of poles and trees within about 3 m, all heights and
species. Each end of the carriageway widens to the 10 m of the base map over its last 11 m,
a transition that the photos do not show. Houses, fences, walls and gates on the north side belong to the neighbouring scene.
"""
from bisect import bisect
from collections import defaultdict
from math import ceil, cos, hypot, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, prepare, union_all  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from miguelito_kit import (PAINT_W, PAINT_Y, HillScene, axis, lines, polygons, prism, rail, smooth, wall)  # noqa: E402
from street_flora import UP, add, heading as aim, limb, lobe, pick, spray, unit  # noqa: E402
from street_section import merge  # noqa: E402

scene = HillScene(__file__, 1616)
rng = scene.rng
clip = scene.clip

# Cross-section in metres from the mapped centre line. Offsets are positive to the south.
HALF, EDGE = 3.3, 3.0
GUTTER, WALK_OUT, DRAIN_OUT = 3.85, 4.9, 5.95
RISE = .14

AXIS = sorted(tuple(p) for p in scene.data['w623142754']['points'] if 1700 < p[0] < 2150)
XS = [p[0] for p in AXIS]


def zc(x):
    i = min(max(1, bisect(XS, x)), len(XS)-1)
    (x0, z0), (x1, z1) = AXIS[i-1], AXIS[i]
    return z0+(z1-z0)*(x-x0)/(x1-x0)


def P(x, o):
    return x, zc(x)+o


def heading(x):
    return axis(P(x-2, 0), P(x+2, 0))


def band(x0, x1, o0, o1):
    xs = [x0, *[a for a in XS if x0 < a < x1], x1]
    return Polygon([P(x, o0) for x in xs]+[P(x, o1) for x in reversed(xs)])


# Each end widens to the 10 m road of the base map.
WEST, EAST, TAPER, WIDE = 1722.0, 2100.0, 11.0, 5.0
STATIONS = sorted({*XS, *[WEST+TAPER*i/8 for i in range(9)], *[EAST-TAPER*i/8 for i in range(9)]})


def flare(x):
    return (WIDE-HALF)*smooth(max(WEST+TAPER-x, x-EAST+TAPER)/TAPER)


def flared(x0, x1, o0, o1):
    """Band that follows the widened ends of the carriageway."""
    xs = [x0, *[a for a in STATIONS if x0 < a < x1], x1]
    at = lambda x, o: P(x, o+(flare(x) if o > 0 else -flare(x)))  # noqa: E731
    return Polygon([at(x, o0) for x in xs]+[at(x, o1) for x in reversed(xs)])


def north(x0, x1, o0=0, o1=30):
    return band(x0, x1, -o1, -o0)


def south(x0, x1, o0=0, o1=30):
    return band(x0, x1, o0, o1)


def clean(shape):
    return union_all([g for g in polygons(shape) if g.area > .004]) if not shape.is_empty else Polygon()


road_y = scene.road_y

G = lambda c, k: ('Ground', c, k)  # noqa: E731
KERB = G('8f897c', 'plain')
FINISH = dict(
    road=G('4b4946', 'asphalt'), walk=G('a39b8c', 'broom'), kerb=KERB, cover=G('8e877a', 'slab'),
    slab=G('9c9486', 'slab'), pale=G('b3ac9c', 'slab'), worn=G('8a8274', 'slab'), court=G('938b7d', 'slab'),
    gravel=G('877c6a', 'soil'), shingle=G('a39d90', 'soil'),
    grass=G('5f7a30', 'grass'), lawn=G('5a7d2c', 'grass'), dry=G('857f45', 'grass'), patchy=G('767a40', 'grass'),
    dirt=G('86694c', 'soil'), earth=G('6f5c48', 'soil'), gutter=G('6e6048', 'soil'),
    drain=G('35312b', 'soil'), lip=G('857f73', 'plain'))
GREEN = ('grass', 'lawn', 'dry', 'patchy')
SOFT = ('dirt', 'earth', 'gravel', 'shingle')

# Carriageway ------------------------------------------------------------------
houses = union_all([g for g in scene.footprints.values() if g.intersects(clip)])
free = clean(clip.difference(houses.buffer(-.05, join_style='mitre')))
main = flared(1700, 2120, -HALF, HALF)
SIDE = {'w623142781': 5.6, 'w179845115': 7.0, 'w623142750': 7.0}
sides = {k: scene.line(k).intersection(clip.buffer(25)) for k in SIDE}
whole = union_all([main, *[sides[k].buffer(w/2, cap_style='flat') for k, w in SIDE.items()]])
whole = whole.buffer(2.6, quad_segs=6).buffer(-2.6, quad_segs=6).simplify(.02)
road = clean(whole.intersection(free))

# East corner of Calle Victoriano Lorenzo: a gravel shoulder flush with the asphalt that
# climbs gently to the houses. The sidewalk starts east of it and rises over EASE metres.
CORNER, EASE = 1795.5, 3.0
corner = Polygon([(1782.65, -6128.07), (1779.59, -6145.06), (1777, -6160), (CORNER, -6160), P(CORNER, 0)]).intersection(north(1770, CORNER))
eased = merge(corner, north(CORNER, CORNER+EASE+.5)).difference(whole.buffer(-.2))


def rise(x, z):
    """Share of the kerb height that the north floor has reached at (x, z)."""
    if not 1778 < x < CORNER+EASE or z > zc(x):
        return 1
    if x < 1782.65-(zc(x)-z)*.18:  # west of the side street
        return 1
    return max(smooth((x-CORNER)/EASE), smooth((whole.distance(Point(x, z))-.6)/2.6))


def walk_y(x, z):
    return scene.walk_y(x, z)-RISE*(1-rise(x, z))


LEVEL = dict(low=road_y, high=walk_y, drain=lambda x, z: road_y(x, z)-.22)

layers = defaultdict(list)
rest = free


def claim(key, shape, level='high'):
    """Give a still unclaimed piece of floor one finish and level."""
    global rest
    piece = clean(shape.intersection(rest))
    if not piece.is_empty:
        layers[key, level].append(piece)
        rest = rest.difference(piece)
    return piece


parts = {}


def part(collection, name):
    if name not in parts:
        parts[name] = scene.part(collection, name)
    return parts[name]


def up(target, color, *pts):
    """One face wound upward."""
    (ax, az, _), (bx, bz, _), (cx, cz, _) = pts[:3]
    target.face(color, *(pts if (bx-ax)*(cz-az)-(bz-az)*(cx-ax) > 0 else pts[::-1]))


claim('road', road, 'low')

# North gutter: a shallow V along the straight edge, a plain ramp at open forecourts ------
RAMPS = [(1725.5, 1742.5), (1843.6, 1853.4), (2007, 2019.5), (2087.5, 2097.5)]
V = [(HALF, 0), (HALF+.27, -.06), (GUTTER, RISE)]
RAMP = [(HALF, 0), (HALF+.27, RISE*.49), (GUTTER, RISE)]
straight = whole.exterior.intersection(flared(1700, 2120, -HALF-.04, -HALF+.04)).intersection(clip.buffer(-.6))
straight = straight.difference(north(1782.65, CORNER))
EASED = [CORNER+EASE*i/4 for i in range(1, 5)]
gutter_part, kerb_part = part('Drenaje', 'Mid Cuneta'), part('Aceras', 'Mid Bordillos')
gutters = []
for run in lines(straight):
    a, b = sorted((run.coords[0][0], run.coords[-1][0]))
    if b-a < 2:
        continue
    cuts = sorted({a, b, *[v for r in RAMPS for v in r if a < v < b]})
    for u, v in zip(cuts, cuts[1:]):
        flat = any(r0 <= (u+v)/2 <= r1 for r0, r1 in RAMPS)
        prof = RAMP if flat else V
        n = max(1, ceil((v-u)/2.5))
        xs = sorted({u+(v-u)*i/n for i in range(n+1)} | {x for x in (*STATIONS, *EASED) if u+.2 < x < v-.2})
        rows = []
        for x in xs:
            k = rise(*P(x, -GUTTER-flare(x)))
            rows.append([(*P(x, -o-flare(x)), road_y(*P(x, -o-flare(x)))+h*k) for o, h in prof])
        for r, s in zip(rows, rows[1:]):
            up(gutter_part, FINISH['court'] if flat else FINISH['gutter'], r[0], s[0], s[1], r[1])
            up(gutter_part if flat else kerb_part, FINISH['court'] if flat else KERB, r[1], s[1], s[2], r[2])
        for r in (rows[0], rows[-1]):
            for m, k in zip(r, r[1:]):
                kerb_part.face(KERB, (m[0], m[1], r[0][2]-.15), (k[0], k[1], r[0][2]-.15), k, m)
    gutters.append(flared(a, b, -GUTTER, -HALF+.05))
gutter_zone = merge(*gutters)
claim('gutter', gutter_zone, 'gutter')

# Sidewalk and kerbs ----------------------------------------------------------------
open_front = merge(*[north(a, b) for a, b in RAMPS])
# East of Calle 2 the walk stops at the corner; a narrow earth shoulder runs up that side.
calle2 = sides['w623142781']
east2 = Polygon([(1892.09, -6134.45), (1888.1, -6200), (1900, -6200), (1900, -6140.5), (1893, -6140)]).difference(north(1880, 1910, 0, 6.2))
walk_zone = north(1715, 2105).difference(open_front).difference(east2).difference(corner)
claim('kerb', whole.buffer(.14, quad_segs=4).intersection(walk_zone).difference(gutter_zone.buffer(.01)))
claim('walk', merge(whole.buffer(WALK_OUT-HALF, quad_segs=4), flared(1715, 2105, -WALK_OUT, -.01)).intersection(walk_zone))
claim('earth', east2.intersection(whole.buffer(.9)))

# Drain behind the sidewalk: covered by slabs, open in places ---------------------------
COVERED = [(1800.5, 1843.4), (1853.6, 1884.5)]
OPEN = [(1812.6, 1814.2), (1816.9, 1818.6), (1822.2, 1824.0), (1830.5, 1832.3), (1835.2, 1836.8), (1841.4, 1842.8),
        (1859.2, 1860.8), (1862, 1864.6), (1870.2, 1872.2), (1874, 1875.8), (1881.5, 1883), (1885.6, 1886.6),
        (1897.2, 1899.4), (1972.6, 1973.6), (2048.6, 2049.8), (2066.3, 2067.2)]
holes = merge(*[north(a, b, WALK_OUT+.08, DRAIN_OUT-.1) for a, b in OPEN])
claim('lip', merge(*[north(a-.1, b+.1, WALK_OUT, DRAIN_OUT) for a, b in OPEN]).difference(holes))
claim('drain', holes, 'drain')
channel = claim('cover', merge(*[north(a, b, WALK_OUT, DRAIN_OUT) for a, b in COVERED]))

# North verge, lot by lot from west to east ---------------------------------------
claim('worn', north(1787.3, 1788.7, 5.3, 6.5))
weeds = claim('patchy', whole.buffer(.9, quad_segs=4).intersection(corner).intersection(north(1770, 1791)))
claim('gravel', corner)
# Narrow paths and tracks that cut across a lot.
claim('lawn', scene.outline('w1351207537'))
claim('walk', scene.line('w835116159').buffer(.7, cap_style='flat'))
claim('worn', Polygon([P(2039.5, -9), P(2041.8, -9), P(2041.3, -17), P(2038, -17)]))
claim('dirt', north(2020, 2033, 0, 5.8))
claim('dirt', north(2070.5, 2083, 0, 5.6))
claim('shingle', north(2075, 2078.5, 8, 11))
claim('dirt', north(2061, 2066.5, 0, 8.5))
NORTH = [
    (1715, 1725.5, 'earth'), (1725.5, 1742.8, 'court'), (1742.8, 1749, 'grass'), (1749, 1758, 'earth'),
    (1758, 1765, 'patchy'), (1765, 1774, 'worn'), (1774, 1786, 'dirt'), (1786, 1798, 'gravel'),
    (1798, 1800.5, 'worn'), (1800.5, 1805.2, 'grass'), (1805.2, 1808.3, 'slab'), (1808.3, 1818.8, 'grass'),
    (1818.8, 1821.7, 'worn'), (1821.7, 1824.4, 'patchy'), (1824.4, 1828, 'worn'), (1828, 1838.1, 'grass'),
    (1838.1, 1841.1, 'worn'), (1841.1, 1843.6, 'dirt'), (1843.6, 1853.4, 'slab'), (1853.4, 1854.3, 'earth'),
    (1854.3, 1857.3, 'worn'), (1857.3, 1864.5, 'earth'), (1864.5, 1870, 'worn'), (1870, 1872.5, 'dirt'),
    (1872.5, 1894, 'patchy'), (1894, 1900.5, 'grass'), (1900.5, 1905, 'worn'), (1905, 1906.6, 'grass'),
    (1906.6, 1915.5, 'slab'), (1915.5, 1920, 'dry'), (1920, 1925, 'dirt'), (1925, 1931, 'patchy'),
    (1931, 1946.3, 'grass'), (1946.3, 1963.5, 'slab'), (1963.5, 1973.8, 'grass'), (1973.8, 1980, 'worn'),
    (1980, 1984.8, 'lawn'), (1984.8, 1997.3, 'pale'), (1997.3, 1999.3, 'grass'), (1999.3, 2007, 'worn'),
    (2007, 2020.5, 'court'), (2020.5, 2033, 'grass'), (2033, 2043.5, 'dry'), (2043.5, 2048.4, 'slab'),
    (2048.4, 2054, 'grass'), (2054, 2061, 'dirt'), (2061, 2068, 'grass'), (2068, 2070.3, 'shingle'),
    (2070.3, 2075, 'dry'), (2075, 2083, 'grass'), (2083, 2086.3, 'worn'), (2086.3, 2087.5, 'grass'),
    (2087.5, 2097.5, 'court'), (2097.5, 2105, 'grass')]
for a, b, key in NORTH:
    claim(key, north(a, b))

# South verge, inside the clip only -------------------------------------------------
for ref in ('n12504962311', 'n12504962312', 'n12504962313'):
    gx, _ = scene.spot(ref)
    claim('worn', south(gx-1.7, gx+1.7), 'low')
claim('worn', scene.line('w1351614544').buffer(2.6, cap_style='flat'), 'low')
claim('gravel', south(1949.8, 2009.5, 0, 4.4), 'low')
claim('grass', south(2020, 2046, 0, 5.4), 'low')
claim('grass', flared(2092, 2105, .01, 7), 'low')
claim('patchy', south(1743, 1752, 0, 6.5), 'low')
claim('patchy', south(1818, 1823, 4.2, 7), 'low')
SOUTH = [(1715, 1743, 'gravel'), (1743, 1780, 'dirt'), (1780, 1881, 'court'), (1881, 1894, 'patchy'),
         (1894, 1949.8, 'gravel'), (1949.8, 1995, 'grass'), (1995, 2009.5, 'dry'), (2009.5, 2073, 'court'),
         (2073, 2092, 'gravel'), (2092, 2105, 'worn')]
for a, b, key in SOUTH:
    claim(key, south(a, b), 'low')
claim('dry', rest, 'low')

shapes = {k: clean(union_all(v)) for k, v in layers.items()}
by_level = {lv: clean(union_all([g for (k, l), g in shapes.items() if l == lv])) for lv in LEVEL}

# Floors ------------------------------------------------------------------------------
GROUP = dict(road=('Calzada', 'Mid Calzada de Calle 16'), walk=('Aceras', 'Mid Acera norte'),
             kerb=('Aceras', 'Mid Bordillos'), drain=('Drenaje', 'Mid Canal abierto'),
             lip=('Drenaje', 'Mid Canal abierto'), cover=('Drenaje', 'Mid Canal abierto'))
along = LineString(AXIS)
for (key, lv), g in shapes.items():
    if lv == 'gutter':
        continue
    if key in GROUP:
        target = part(*GROUP[key])
    elif key in GREEN:
        target = part('Suelo', 'Mid Franjas de grama')
    elif key in SOFT:
        target = part('Suelo', 'Mid Tierra y grava')
    else:
        target = part('Suelo', 'Mid Entradas y patios de concreto')
    scene.sheet(target, FINISH[key], g, LEVEL[lv], along=along, fine=eased if lv == 'high' else None)

# Kerb faces only where a raised floor meets a lower one: never across a mouth or a clip end.
scene.riser(kerb_part, KERB, by_level['high'].boundary.intersection(by_level['low'].buffer(.03)),
            lambda x, z: road_y(x, z)-.08, walk_y)
# Close hairline cracks between the gutter strips and the floors beside them.
scene.riser(gutter_part, FINISH['gutter'], by_level['low'].boundary.intersection(gutter_zone.buffer(.03)),
            lambda x, z: road_y(x, z)-.1, road_y, step=5)
scene.riser(kerb_part, KERB, by_level['high'].boundary.intersection(gutter_zone.buffer(.03)),
            lambda x, z: walk_y(x, z)-.12, walk_y, step=5)
canal = part(*GROUP['drain'])
scene.riser(canal, G('6f6a60', 'plain'), by_level['drain'].boundary, LEVEL['drain'], walk_y)
for lv in LEVEL:
    scene.riser(part('Suelo', 'Mid Borde del suelo'), G('857f73', 'plain'),
                by_level[lv].boundary.intersection(clip.boundary.buffer(.03)),
                lambda x, z: scene.ground(x, z)-.2, LEVEL[lv], step=5)

# Coarse far copy, kept under the deepest drain.
FAR = {'road': FINISH['road'], 'green': FINISH['grass'], 'soil': FINISH['dirt'], 'hard': FINISH['slab']}


def family(key):
    return 'road' if key == 'road' else 'green' if key in GREEN else 'soil' if key in SOFT else 'hard'


coarse = {}
left = free.intersection(clip.buffer(-.4, join_style='mitre')).simplify(.3).intersection(clip.buffer(-.1, join_style='mitre'))
for f in FAR:
    g = merge(*[g for (k, _), g in shapes.items() if family(k) == f and k not in ('gutter', 'drain', 'lip', 'kerb')])
    g = g.buffer(.8, join_style='mitre').buffer(-.8, join_style='mitre').simplify(.8).intersection(left) if f != 'hard' else left
    coarse[f] = union_all([q for q in polygons(g) if q.area > 6]) if f != 'hard' else g
    left = left.difference(coarse[f])
scene.underlay([(c, coarse[f], road_y) for f, c in FAR.items()], size=10, drop=-.36)

# Slab bridges over the drain -----------------------------------------------------------
slabs = part('Drenaje', 'Mid Losas sobre el canal')
for a, b in COVERED:
    n = max(1, round((b-a)/1.6))
    for i in range(n):
        u, v = a+(b-a)*i/n+.03, a+(b-a)*(i+1)/n-.03
        piece = clean(north(u, v, WALK_OUT+.04, DRAIN_OUT-.04).intersection(channel))
        for g in polygons(piece):
            if g.area > .3:
                tone = rng.choice(('9a9385', 'a29b8d', '938c7f'))
                prism(slabs, ('Concrete', '8a8478'), g, lambda x, z: walk_y(x, z)-.05,
                      lambda x, z: walk_y(x, z)+.03, top=G(tone, 'slab'))
# Raised concrete deck with a culvert mouth, east of the pale apron.
deck = north(1999.6, 2006.6, 5.5, 9.5)
prism(slabs, ('Concrete', '8d877b'), deck, lambda x, z: walk_y(x, z)-.3, lambda x, z: walk_y(x, z)+.4,
      top=G('9a9386', 'slab'))
q0, q1 = P(1999.58, -6.2), P(1999.58, -7.6)
slabs.face(('Concrete', '2b2926'), (*q0, walk_y(*q0)-.05), (*q1, walk_y(*q1)-.05), (*q1, walk_y(*q1)+.3), (*q0, walk_y(*q0)+.3))

# Road paint -------------------------------------------------------------------------------
marks = part('Calzada', 'Mid Pintura vial')
keep = road.buffer(-.1)


def mark(shape, color=PAINT_W):
    scene.sheet(marks, color, shape.intersection(keep), road_y, offset=.015)


inner = whole.buffer(-(HALF-EDGE), quad_segs=6).boundary
reach = merge(band(1700, 2120, -HALF, HALF), north(1770, 1900, 0, 30))
mark(inner.intersection(reach).buffer(.06, cap_style='flat'))
CROSS = 1796.9
x = 1723.5
while x < 2100:
    if not CROSS-8 < x < CROSS+14:
        mark(band(x, x+3, -.06, .06), PAINT_Y)
    x += 8
mark(band(CROSS+3.4, CROSS+15, -.06, .06), PAINT_Y)
for i in range(7):
    o = -2.55+i*.85
    mark(band(CROSS-1.4, CROSS+1.4, o-.21, o+.21))
mark(band(CROSS+3.0, CROSS+3.4, -EDGE, 0))
mark(band(CROSS-4.2, CROSS-3.8, 0, EDGE))

# Grates ---------------------------------------------------------------------------------------
grates = part('Drenaje', 'Near Rejillas')
for gx, o, l, w, col, bars in ((1987.6, -5.75, 1.9, 1.5, 'a8823a', 6), (1991.8, -5.75, 1.8, 1.5, '7a3f33', 6),
                               (1737, -5.6, 1.6, .9, '6e4a38', 7), (1727, -6.6, .8, .7, '5a4a40', 4),
                               (1949.5, -5.5, 2.6, 1.0, '6d6a62', 12), (1788, -5.9, .6, .5, '4a4844', 3)):
    g = band(gx-l/2, gx+l/2, o-w/2, o+w/2)
    scene.sheet(grates, G('2e2c29', 'grate'), g, walk_y, offset=.02)
    for i in range(bars):
        u = gx-l/2+l*i/(bars-1)
        scene.sheet(grates, ('Metal', col), band(u-.04, u+.04, o-w/2, o+w/2), walk_y, offset=.035)
    for j in range(4 if bars < 10 else 2):
        v = o-w/2+w*j/(3 if bars < 10 else 1)
        scene.sheet(grates, ('Metal', col), band(gx-l/2, gx+l/2, v-.04, v+.04), walk_y, offset=.04)

# Placement guard -------------------------------------------------------------------------------
# Front lines of the neighbouring fences, kept clear of trunks and poles.
FENCES = merge(north(1802, 1812.5, 6.7, 7.3), north(1811.4, 1843.4, 6.3, 6.9), north(1854, 1859.2, 7.2, 7.8),
               north(1945.5, 1964, 10.3, 30), north(1742.5, 1745, 6.8, 30))
blocked = merge(road.buffer(.6), houses.buffer(.5), by_level['drain'].buffer(.25), gutter_zone.buffer(.2), FENCES, deck.buffer(.3))
room = clip.buffer(-.4)
prepare(blocked)
prepare(room)
taken = []
high = by_level['high']
prepare(high)


def floor_y(x, z):
    return walk_y(x, z) if high.contains(Point(x, z)) else road_y(x, z)


def spot(x, o, gap=1.0):
    """Nearest free standing place to (x, offset), clear of the road, houses and drains."""
    for r in range(0, 13):
        for dx, do in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)):
            q = P(x+dx*r*.4, o+do*r*.4)
            pt = Point(q)
            if room.contains(pt) and not blocked.contains(pt) and all((q[0]-a)**2+(q[1]-b)**2 > gap*gap for a, b in taken):
                taken.append(q)
                return q
            if r == 0:
                break
    print('no room at', x, o)
    return None


# Rails ------------------------------------------------------------------------------------------
rails = part('Mobiliario', 'Mid Barandas y defensas')
RED = ('Metal', '9c4330')
rail(rails, [P(1744.7, -9.1), P(1743.6, -GUTTER-1.25), P(1774, -GUTTER-1.25)], walk_y, .95, RED, 2.4, (.5, 1.0), .06)
for a, b, o in ((2021, 2045, 5.2), (2092.5, 2099.3, 6.2)):
    rail(rails, [P(a+(b-a)*i/3, o+flare(a+(b-a)*i/3)) for i in range(4)], road_y, .7, ('Metal', '8e8f88'), 2.0, (1.0,), .14)
for bx in (1790, 1795):
    px, pz = P(bx, 8.5)
    rails.post(('Metal', 'c9a227'), (px, pz), (px, pz), road_y(px, pz)-.3, road_y(px, pz)+.9, .07, .07, 6, foot=False)
# Low brick edging of the planted bed west of the pale apron.
wall(rails, [P(1982.3, -5.15), P(1984.7, -5.15), P(1984.7, -7.5)], walk_y, .35, ('Concrete', '9a5c40'), .2)

# Utility poles ------------------------------------------------------------------------------------
shafts = part('Postes', 'Postes de concreto')
gear = part('Postes', 'Mid Crucetas, transformadores y lámparas')
cables = part('Postes', 'Mid Cables')
drops = part('Postes', 'Near Acometidas')
POLE, STEEL = ('Concrete', '9a968c'), ('Metal', '6f7376')


def pole(x, o, height=11, can=0, lamp=True, arm=True, color=POLE, r=.19):
    q = spot(x, o, .5)
    if q is None:
        return None
    y = floor_y(*q)
    a = heading(q[0])
    if o > 0:
        a = (-a[0], -a[1])  # +v points to the road
    kit.Local(shafts, *q, y, a).lathe(color, [(r+.03, -.9), (r, .3), (r*.58, height)], 7)
    f = kit.Local(gear, *q, y, a)
    if arm:
        f.box(STEEL, -.05, .05, -1.1, 1.1, height-.6, height-.5, foot=True)
        for v in (-1.0, 0, 1.0):
            f.box(('Concrete', 'cfcfc8'), -.04, .04, v-.04, v+.04, height-.5, height-.3)
    f.box(('Metal', '2a2c2e'), -.08, .08, -.2, .2, 6.4, 6.7, foot=True)
    for i in range(can):
        u = .5 if i == 0 else -.5
        f.lathe(('Metal', '9a9fa1'), [(.3, height-3.1), (.32, height-2.1), (.26, height-2.0)], 8, u=u)
        f.face(('Metal', '9a9fa1'), *reversed(f.ring(.3, height-3.1, 8, u=u)))
        f.box(STEEL, min(0, u), max(0, u), -.05, .05, height-2.7, height-2.5, foot=True)
        f.box(('Concrete', 'cfcfc8'), u-.04, u+.04, -.04, .04, height-2.0, height-1.8)
    if lamp:
        f.bend(STEEL, [(0, 8.0), (.8, 8.4), (1.8, 8.5)], .035, 4)
        f.box(('Metal', 'b9bcbc'), -.13, .13, 1.7, 2.3, 8.42, 8.54, foot=True)
    return f, height


def span(p, q, offs, sag=.7, r=.012, target=cables):
    (f, h), (g, k) = p, q
    for v, w in offs:
        kit.wires(target, [f.p(0, v, w if w > 0 else h+w), g.p(0, v, w if w > 0 else k+w)], sag, r)


SOUTH_POLES = [(1746, 4.8, 0), (1779, 5.0, 0), (1792.5, 4.8, 0), (1836, 5.0, 1), (1884.5, 4.7, 0), (1932, 4.4, 0),
               (1963, 4.6, 0), (1978.5, 4.6, 0), (2021.5, 4.5, 0), (2067, 4.6, 2), (2096.5, 6.1, 1)]
line_s = [p for p in (pole(x, o, 11, c) for x, o, c in SOUTH_POLES) if p]
for p, q in zip(line_s, line_s[1:]):
    span(p, q, ((-1.0, -.35), (1.0, -.35), (0, -.35)), .5)
    span(p, q, ((.15, 6.6), (.15, 6.2), (.1, 7.8)), .8, .018)
    span(p, q, ((.2, 5.9), (-.1, 7.0), (.25, 7.4)), 1.0, .01, drops)

n_a = pole(2067.6, -6.6, 10.5, lamp=False)
n_b = pole(2068.3, -6.9, 9.5, lamp=False, arm=False, color=('Concrete', '6e5a48'), r=.14)
n_c = pole(1998.8, -6.0, 10, lamp=False, arm=False, color=('Concrete', 'a07a5a'), r=.15)
n_d = pole(1885, -8.5, 10, lamp=False)
for n, i in ((n_a, 9), (n_d, 4)):
    if n and i < len(line_s):
        span(n, line_s[i], ((0, 6.5), (.5, -.4)), .4, .014)
if n_c:
    span(n_c, line_s[7], ((0, 6.4),), .6, .012, drops)
if n_b:
    span(n_b, line_s[10], ((0, 6.3),), .7, .012, drops)

# Trees -----------------------------------------------------------------------------------------------
big = part('Arbolado', 'Árboles grandes')
small = part('Arbolado', 'Mid Árboles pequeños')
leaves = part('Arbolado', 'Near Follaje de árboles')
MANGO = ('22381a', '2c4720', '385726', '47682c', '5a7a33')
LEAFY = ('2f4b21', '3d5e28', '4d702f', '628538', '78983f')
GOLD = ('3d5a22', 'a88a1c', 'c9a21e', 'd8b42a', 'e2c23c')
BARK = ('Foliage', '5c5044', 'bark')


def cluster(target, color, c, n, size):
    """Leaf card whose ragged outline fills the card at any size."""
    a = unit(flora.cross(n, aim(rng.uniform(0, tau), .3)))
    b = flora.cross(n, a)
    u, v = -12-8*rng.randrange(5), 4+8*rng.randrange(5)
    q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    target.face(color, *[add(c, (a, i*size), (b, j*size)) for i, j in q], uv=[(u+i*.52, v+j*.52) for i, j in q])


def shade_tree(core, x, z, y, height, spread, skirt=3.0, tones=MANGO, count=420, lean=0, trunk=None):
    """Dense dome of foliage on a heavy trunk. skirt is the clear height under the crown.
    lean shifts the crown south (+) or north (-)."""
    root = (x, z, y)
    r = trunk or .035*height
    turn = rng.uniform(0, tau)
    mid = (x, z+lean, y)
    depth = height-skirt
    fork = add(root, ((0, 1, 0), lean*.3), (UP, max(1.2, skirt*.75)))
    limb(core, BARK, [add(root, (UP, -.4)), add(root, (UP, .4)), fork], [r*1.35, r, r*.85], 7)
    cz = skirt+depth*.45
    lobes = [(add(mid, (UP, skirt+depth*.62)), spread*.62, depth*.38)]
    k = 6 if spread > 3.5 else 4
    for i in range(k):
        a = turn+tau*i/k+rng.uniform(-.25, .25)
        c = add(mid, (aim(a, 0), spread*rng.uniform(.5, .6)), (UP, skirt+depth*rng.uniform(.3, .45)))
        lobes.append((c, spread*rng.uniform(.42, .5), depth*rng.uniform(.28, .34)))
        if i % 2 == 0 or k == 4:
            elbow = add(fork, (aim(a, .8), depth*.25))
            limb(core, BARK, [add(fork, (UP, -.3)), elbow, c], [r*.6, r*.42, r*.2], 4)
    lobe(core, ('Foliage', tones[0], 'leaf'), rng, add(mid, (UP, cz)), spread*.82, depth*.48, depth*.36, 9,
         ((-.4, .92), (.3, .9), (.7, .6)), .1)
    for i, (c, rad, rise) in enumerate(lobes):
        lobe(core if i == 0 or core is small else small, ('Foliage', tones[1], 'leaf'), rng, c, rad*.85, rise*.95, rise*.7, 6, ((0, 1),), .1)
    total = sum(rad*rad for _, rad, _ in lobes)
    size = max(.55, min(1.15, spread*.18))
    for c, rad, rise in lobes:
        n = round(count*rad*rad/total)
        for i in range(n):
            level = 1-1.75*(i+.5)/n
            flat, a = (1-level*level)**.5, i*flora.GOLDEN+rng.uniform(-.3, .3)
            s = rng.uniform(.88, 1.08)
            p = add(c, (aim(a, 0), rad*flat*s), (UP, rise*level*s))
            if any(q is not c and hypot((p[0]-q[0])/rr, (p[1]-q[1])/rr, (p[2]-q[2])/t) < .85 for q, rr, t in lobes):
                continue
            # Keep headroom over the carriageway.
            if abs(p[1]-zc(p[0])) < HALF+.5 and p[2]-y < 4.2:
                continue
            p = (p[0], p[1], min(p[2], y+height-size*.6))
            out = unit((cos(a)*flat+rng.uniform(-.5, .5), sin(a)*flat+rng.uniform(-.5, .5), level+.35+rng.uniform(-.4, .4)))
            light = (p[2]-y-skirt)/depth
            cluster(leaves, ('Foliage', pick(rng, tones, min(1, max(0, light*1.1))), 'leaf'), p, out, size*rng.uniform(.8, 1.2))


def cycad(x, z, y, height=1.3, reach=2.0):
    """Short stout palm with a full rosette of fronds."""
    limb(small, BARK, [(x, z, y-.3), (x, z, y+height)], [.28, .22], 6)
    top = (x, z, y+height)
    lobe(small, ('Foliage', LEAFY[1], 'feather'), rng, add(top, (UP, .3)), reach*.55, .7, .5, 6)
    for i in range(22):
        a, t = i*flora.GOLDEN, i/21
        rise = 1.25-1.1*t
        tone = ('Foliage', pick(rng, LEAFY, 1-t*.8), 'palm')
        p = top
        for j in range(3):
            d = aim(a, rise)
            spray(leaves, tone, p, d, aim(a, rise+pi/2), reach*.45, reach*.32, .1, .5, .6)
            p = add(p, (d, reach*.33))
            rise -= .35


def banana(x, z, y, height=3.6):
    for i in range(3):
        a = i*2.1+rng.uniform(0, .5)
        foot = add((x, z, y-.2), (aim(a, 0), .35*i))
        h = height*(1-.18*i)
        top = add(foot, (aim(a, 0), .2), (UP, h*.7))
        limb(small, ('Foliage', '7d8a4a', 'bark'), [foot, top], [.14, .1], 5)
        for j in range(7):
            b = a+j*flora.GOLDEN
            rise = rng.uniform(.5, 1.2)
            d = aim(b, rise)
            tone = ('Foliage', pick(rng, LEAFY[1:], rng.random()), 'plain')
            spray(leaves, tone, top, d, aim(b, rise+pi/2), h*.42, h*.17, .05, .55)
            tip = add(top, (d, h*.36))
            d2 = aim(b, rise-.9)
            spray(leaves, tone, tip, d2, aim(b, rise-.9+pi/2), h*.32, h*.15, .15, .3)


# x, offset, height, crown radius, clear height, lean
SHADE = [(1753, -9.5, 12, 7, 3.2, 1.5), (1762, -10, 13, 8, 3.0, 2.5), (1770, -11, 11, 6, 3.5, 1.0),
         (1831, -10, 11.5, 6.8, 3.0, 1.8), (1859.5, -10, 12, 7.5, 3.2, 2.0), (1863.5, -11, 10, 5, 3.5, .5),
         (1971, -9, 12, 6.5, 3.8, 1.0), (2099, -8.5, 11, 6, 3.5, 1.0)]
for x, o, h, s, k, ln in SHADE:
    q = spot(x, o, 1.5)
    if q:
        shade_tree(big, *q, floor_y(*q), h, s, k, MANGO, 520, ln, .42)
        scene.counts['trees'] += 1
# Smaller trees: x, offset, height, radius, skirt, tones
for x, o, h, s, k, tones in ((1723.8, -8.5, 6, 3.2, 2.2, LEAFY), (2032.5, -10.5, 6.5, 3.8, 1.3, GOLD),
                             (2042.5, -10, 4.2, 1.7, 1.0, LEAFY), (2056, -12, 5.5, 2.6, 2.0, MANGO),
                             (2064.5, -13, 6, 2.8, 2.2, MANGO), (1747.5, 6.8, 4.5, 1.8, 1.8, LEAFY),
                             (1951, 7.5, 9, 4.2, 3.2, MANGO), (1956, 11, 8, 3.8, 3.0, LEAFY)):
    q = spot(x, o, 1.5)
    if q:
        shade_tree(small, *q, floor_y(*q), h, s, k, tones, 160 if s < 3 else 280, 0, max(.12, .03*h))
        scene.counts['trees'] += 1
for x, o, h in ((1787.2, -11, 7.5), (1966.5, -10.5, 6.5)):
    q = spot(x, o, 1.0)
    if q:
        flora.palm(scene, leaves, small, *q, floor_y(*q)-.2, h, 15, 2.8)
        scene.counts['trees'] += 1
q = spot(1944.3, -7.6, 1.0)
if q:
    cycad(*q, floor_y(*q))
    scene.counts['trees'] += 1
for x, o in ((1819.5, -10.5), (1822.5, -11.5)):
    q = spot(x, o, 1.0)
    if q:
        banana(*q, floor_y(*q))

# Planting ----------------------------------------------------------------------------------------------
plants = part('Arbolado', 'Near Arbustos y matas')
for x, o, s in ((1724.5, -10.5, 1.3), (1747, -11.5, 1.0), (1750, -11.5, 1.1), (1757, -11.5, 1.5), (1766, -13, 1.5),
                (1800.6, -6.6, 1.3), (1803.5, -9, 1.4), (1810, -9, 1.3), (1814, -9.5, 1.5), (1817.5, -9, 1.4),
                (1829.5, -9, 1.4), (1835, -9.5, 1.5), (1836.5, -12, 1.6), (1856, -10.5, 1.6), (1861.8, -11.3, 1.4),
                (1905.8, -6.3, 1.1), (1905.8, -7.8, 1.2), (1941.5, -8.3, 1.3), (1943, -6.3, .9),
                (1981.5, -10, 1.3), (1983.6, -10.3, 1.2), (1998.2, -7.2, 1.0), (1998.3, -9.5, 1.3),
                (2001, -11, 1.3), (2005.5, -11, 1.2), (2049.8, -8, 1.4), (2052.5, -9, 1.2), (2063, -11.5, 1.3),
                (2071.5, -12, 1.1), (2080, -12, 1.1), (2092.5, -14.5, 1.0), (1968, 11, 1.1), (1983, 11.5, 1.2)):
    q = spot(x, o, .8)
    if q:
        flora.shrub(scene, plants, *q, floor_y(*q), s)
for x, o in ((1799.3, -6.2), (1826.5, -11), (1942, -7.2), (1982.5, -8), (2062.5, -13.5), (1821, -9)):
    q = spot(x, o, .8)
    if q:
        flora.heliconia(scene, plants, *q, floor_y(*q), 1.5)
# Low growth in the strip between the drain and the fences.
for a, b, o0, o1, h in ((1798.5, 1804.8, 6.05, 6.6, .6), (1808.6, 1816.5, 6.05, 6.4, .55), (1982.5, 1984.4, 5.4, 7.5, .35)):
    flora.groundcover(scene, plants, north(a, b, o0, o1), walk_y, h)
flora.spider_row(scene, plants, [P(2023, 4.2), P(2044, 4.2)], floor_y, 1.3, .4)
meadow = merge(*[g for (k, _), g in shapes.items() if k in GREEN]).intersection(band(1700, 2120, -12, 8))
flora.tufts(scene, plants, meadow.buffer(-.2), floor_y, .25, .2)
flora.tufts(scene, plants, weeds.buffer(-.1), floor_y, 4, .18)

if __name__ == '__main__':
    scene.build('Calle 16 in Monte Oscuro. Two-lane asphalt street with paint, kerbs, open drains and slab bridges, '
                'sidewalk, lot by lot verges, utility poles and trees after open street photos. Widths and heights are estimates.')
