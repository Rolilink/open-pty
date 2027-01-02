# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Calle 52 Este, Calle Ricardo Arias and the streets beside the Hyatt. Street level.

Mapped (OpenStreetMap): centre lines, side streets, building outlines.
Measured on open street photos: kerb lines, lanes, drives, parking bays, paving colours,
planting, drains, covers, poles and walls of Calle 52 Este, Avenida 3 A Sur, Avenida 3a Sur
and Calle Beatriz M. de Cabal. The cameras of the 2024 panoramas were placed on mapped
building corners and on features that two panoramas share. Positions hold to about a metre
along and half a metre across the street.
Estimated: Calle Ricardo Arias, seen only in flat photos of 2015 with parked cars, all
heights, the size and form of plants, and every stretch between two panoramas.

Departures from the photos, where finished models or mapped outlines stand in the way.
The arched front of the Hyatt stands closer to Avenida 3 A Sur than in the photos, so the
sidewalk beside the casino is only 1 to 1.3 m wide. On Calle 52 the same front stands farther
back, and plain paving fills the strip. Across from it a mapped outline covers two and a half of
the four planted beds of the green forecourt. On Calle Ricardo Arias the mapped
outline of the hotel includes its canopy, and the roadway passes beside it, up to 2 m north-east.
The corners of Calle 52 with Calle Aquilino belong to the scene aquilino. Kerbs, paving and
lawns go on across the joint.
Four plain streets of the base map run on under the side streets. There the roadway and its
sidewalks rise by up to 11 cm, which no photo shows, so that the floor covers them.
Stretches that no photo shows have a plain roadway, kerb and sidewalk. Signs are blank.
"""
from bisect import bisect_right
import json
from math import atan2, ceil, cos, floor as down, hypot, pi, sin, tau
from functools import cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely.ops import nearest_points  # noqa: E402
from shapely import LineString, MultiPoint, Point, Polygon, box, segmentize, voronoi_polygons  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, axis, blend, lines, polygons, shift, smooth  # noqa: E402
from street_section import Clear, merge  # noqa: E402

scene = Scene(__file__, 1604)
rng = scene.rng
scene.frame = box(-856, -1510, -282, -1140)                                     # forecourts pass the edge of the plan window


# Plain streets of the base map that meet this scene. The viewer draws each as flat quads, one per twelve metres,
# so between their corners they can stand above the ground. Streets in DEBAJO run on under my floor. At BORDE my floor ends.
DEBAJO = '179829771', '1257504036', '1261863290', '1261863291', '275320157'
BORDE = '176099321', '380241282', '382577618', '660932712', '179829766', '179829768', '368464555', '372836812', '1257501043', '1257501042'
SENDAS = '1323253038', '1323253039', '1323253042', '1366642653', '1366645650', '1366645651', '1580822609', '1595681184', '179829767'


def ribbon(width):
    return .32+.015*width


def losas(refs):
    """The quads of some plain streets as triangles with heights, and their plan."""
    found, tris, plan = {}, [], []
    for tile in sorted((Path(__file__).resolve().parents[2]/'public/city').glob('*.json')):
        text = tile.read_text()
        if any(ref in text for ref in refs):
            found |= {(str(r[0]), str(r[3])): (r[1], r[3]) for r in json.loads(text).get('roads', []) if str(r[0]) in refs and not r[2]}
    for _, (w, pts) in sorted(found.items()):
        for p, q in zip(pts, pts[1:]):
            size = hypot(q[0]-p[0], q[1]-p[1])
            if not size:
                continue
            a, n = axis(p, q), ceil(size/12)
            for i in range(n):
                lo, hi = size*i/n-(w*.09 if i == 0 else 0), size*(i+1)/n+(w*.09 if i == n-1 else 0)
                if not box(-872, -1521, -269, -1139).contains(LineString([shift(p, a, lo, w/2), shift(p, a, hi, -w/2)])):
                    continue
                ring = [(*(m := shift(p, a, s, v)), scene.ground(*m)+ribbon(w)) for s, v in ((lo, w/2), (hi, w/2), (hi, -w/2), (lo, -w/2))]
                plan.append((Polygon([t[:2] for t in ring]), w))
                tris += [(Polygon([t[:2] for t in tri]).bounds, *tri) for tri in ((ring[0], ring[1], ring[2]), (ring[0], ring[2], ring[3]))]
    return tris, plan


def over(tris, x, z):
    """Height of the plain streets under a place, or None."""
    best = None
    for (x0, z0, x1, z1), a, b, c in tris:
        if x0-.01 <= x <= x1+.01 and z0-.01 <= z <= z1+.01:
            k = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            s, t = ((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(z-a[1]))/k, ((b[0]-a[0])*(z-a[1])-(x-a[0])*(b[1]-a[1]))/k
            if s >= -.002 and t >= -.002 and s+t <= 1.002:
                y = a[2]+s*(b[2]-a[2])+t*(c[2]-a[2])
                best = y if best is None else max(best, y)
    return best


debajo, plan_debajo = losas(DEBAJO)
borde, plan_borde = losas(BORDE)
ancho, limite = merge(*[g for g, w in plan_debajo if w > 4]), merge(*[g for g, _ in plan_borde])
cubierto = merge(*[g.buffer(.9, join_style='mitre') for g, _ in losas(SENDAS)[1]+plan_debajo+plan_borde])
ALZA = .11


@cache
def alza(i, j):
    """Rise at a node of the terrain lattice."""
    g = scene.lattice
    return ALZA*smooth(1-(ancho.distance(Point(g['west']+i*5, g['north']+j*5))-5)/8)


@cache
def ground(x, z):
    """Terrain. Where a plain street runs on under this scene, the whole section rises gently to clear it.
    The rise follows the terrain facets, so sheets with large and small cells still meet."""
    u, v = (x-scene.lattice['west'])/5, (z-scene.lattice['north'])/5
    i, j = int(u), int(v)
    a, b = u-i, v-j
    if a+b < 1:
        rise = alza(i, j)*(1-a-b)+alza(i+1, j)*a+alza(i, j+1)*b
    else:
        rise = alza(i+1, j+1)*(a+b-1)+alza(i+1, j)*(1-b)+alza(i, j+1)*(1-a)
    return scene.ground(x, z)+rise


def llegada(x, z, y):
    """Near a street that begins where my floor ends, the floor slides two centimetres under its edge."""
    here = Point(x, z)
    gap = limite.distance(here)
    if gap > 4:
        return y
    q = limite.exterior.interpolate(limite.exterior.project(here)).coords[0] if limite.geom_type == 'Polygon' else nearest_points(limite, here)[0].coords[0]
    level = over(borde, x, z)
    level = (over(borde, *q) or scene.ground(*q)+ribbon(7))-scene.ground(*q)+scene.ground(x, z) if level is None else level
    t = smooth(gap/4)
    return (level-.02)*(1-t)+y*t


def points(ref):
    return [tuple(p) for p in scene.data[ref]['points']]


def rounded(pts, reach=5, steps=6):
    """Mapped line with each bend eased into a short curve. Both ends stay put."""
    out = [pts[0]]
    for p, q, r in zip(pts, pts[1:], pts[2:]):
        a, b = axis(p, q), axis(q, r)
        c, d = min(reach, hypot(q[0]-p[0], q[1]-p[1])*.45), min(reach, hypot(r[0]-q[0], r[1]-q[1])*.45)
        u, v = shift(q, a, -c), shift(q, b, d)
        out += [tuple((1-t)**2*u[k]+2*t*(1-t)*q[k]+t*t*v[k] for k in (0, 1)) for t in (i/steps for i in range(steps+1))]
    return LineString([*out, pts[-1]])


class Axis:
    """Street axis with continuous normals. s runs along it, v > 0 lies to the right of the way."""
    def __init__(self, line):
        self.line, self.frame, pts = line, Frame(line), list(line.coords)
        turns = [atan2(d[1], d[0]) for _, _, d, _ in self.frame.segments]
        for i in range(1, len(turns)):
            turns[i] += tau*round((turns[i-1]-turns[i])/tau)
        self.turns = [turns[0], *[(a+b)/2 for a, b in zip(turns, turns[1:])], turns[-1]]
        self.pts, self.marks = pts, [*self.frame.starts, self.frame.length]
        self.length = self.marks[-1]

    def at(self, s, v=0):
        i = min(len(self.marks)-2, max(0, bisect_right(self.marks, s)-1))
        t = (s-self.marks[i])/(self.marks[i+1]-self.marks[i])
        p, q = self.pts[i:i+2]
        k = min(1, max(0, t))
        angle = self.turns[i]*(1-k)+self.turns[i+1]*k
        a = cos(angle), sin(angle)
        return shift((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t), a, 0, v), a

    def sv(self, x, z):
        s = self.line.project(Point(x, z))
        p, a = self.at(s)
        return s, (z-p[1])*a[0]-(x-p[0])*a[1]

    def cut(self, a, b, s0=0, s1=1e9, step=4):
        """Strip between offsets a and b. Each is a number or a function of s."""
        s0, s1 = max(0, s0), min(self.length, s1)
        if s1-s0 < .02:
            return Polygon()
        n = max(1, ceil((s1-s0)/step))
        stops = sorted({s0+(s1-s0)*i/n for i in range(n+1)} | {m for m in self.marks if s0 < m < s1})
        sides = [[self.at(s, v(s) if callable(v) else v)[0] for s in stops] for v in (a, b)]
        return Polygon([*sides[0], *reversed(sides[1])]).buffer(0)

    def poly(self, *sv):
        return Polygon([self.at(*q)[0] for q in sv]).buffer(0)


def knots(*pairs):
    def value(s):
        for (s0, v0), (s1, v1) in zip(pairs, pairs[1:]):
            if s < s1:
                return v0+(v1-v0)*smooth((s-s0)/(s1-s0))
        return pairs[-1][1]
    return value


A = Axis(rounded(points('w28878433')))                                          # Calle 52 Este, from the Hyatt to Calle Aquilino de la Guardia
B = Axis(rounded(points('w372836814')))                                         # Calle 52 Este, on to Avenida Federico Boyd
C = Axis(rounded(points('w41118403')))                                          # Calle Ricardo Arias
D = Axis(rounded(points('w41118412')))                                          # Avenida 3 A Sur
E = Axis(rounded(points('w108848740')))                                         # Avenida 3a Sur
G = Axis(rounded(points('w368464556')))                                         # Calle Beatriz M. de Cabal
WAYS = {A: 'w28878433', B: 'w372836814', C: 'w41118403', D: 'w41118412', E: 'w108848740', G: 'w368464556'}
SPAN = {A: (0, 144.6), B: (21.1, 240), C: (0, 212), D: (0, D.length), E: (5, E.length), G: (0, 84)}
# Kerb lines read from the placed panoramas. 1 is the right and -1 the left side of the way.
EDGE = {
    (A, 1): knots((0, 5.5), (20, 5.8), (35, 5.6), (52, 5.7), (57, 5.5), (88, 6), (96, 5.6), (125, 5.4), (134, 4.8), (144.24, 4.5)),
    (A, -1): knots((0, -9), (10, -5.3), (21, -5.3), (27, -5), (34, -4.6), (50, -4.3), (60, -4.7), (84, -4.7), (118, -4.9), (132, -4.3), (144.24, -4.6)),
    (B, 1): knots((22.07, 6.61), (30, 6.3), (37, 6), (46, 6), (62, 5.9), (72, 7.2), (80, 8), (88, 6.9), (96, 6), (110, 5.6), (178, 5.5), (186, 4.9), (240, 4.8)),
    (B, -1): knots((21.91, -4.04), (33, -4.1), (60, -4.2), (80, -3.5), (92, -3.4), (104, -3.9), (130, -3.7), (140, -4.1), (240, -4.2)),
    (C, 1): knots((0, 6), (24, 6), (60, 5), (90, 4.8), (116, 4.8), (132, 6), (178, 6), (212, 5.4)),
    (C, -1): knots((0, -4), (10, -3.4), (24, -3.5), (60, -4.4), (112, -4.6), (132, -.9), (173, -.9), (184, -3.3), (197, -3.1), (209, -.7), (212, -.7)),
    (D, 1): knots((0, 7.6), (5, 6.8), (11, 4.6), (19, 3.4), (36, 3.1), (50, 2.7), (60, 3)),
    (D, -1): knots((0, -5.6), (10, -5.6), (17, -6), (25, -7.4), (44, -7.5), (60, -8)),
    (E, 1): knots((5, 7.2), (16, 7.3), (30, 7.5), (40, 5.6), (47, 4.7), (56, 5.6), (65, 7), (76, 7), (88, 5.6), (115, 5.6), (130, 5.2), (162, 5.2), (176, 7)),
    (E, -1): knots((5, -6.1), (36, -6.5), (42, -7.8), (60, -8), (66, -7), (74, -5.8), (90, -4.2), (100, -4.4), (128, -5.1), (176, -4.7)),
    (G, 1): knots((0, 5.5), (14, 5.4), (19, 4.4), (66, 4.2), (76, 3.7), (84, 3.6)),
    (G, -1): knots((0, -4.4), (8, -4.7), (22, -6), (36, -5.2), (50, -5.8), (78, -6.2), (84, -3.6))}



def edge(c, k):
    return EDGE[c, k]


def off(c, k, d):
    """Offset line d metres behind a kerb."""
    return lambda s: EDGE[c, k](s)+k*d


def ground_(code, kind='plain'):
    return 'Ground', code, kind


ASPHALT, PATCH, OLD = ground_('52504d', 'asphalt'), ground_('454341', 'asphalt'), ground_('65625d', 'asphalt')
SLAB, WET, APRON = ground_('8f8a80', 'slab'), ground_('6f6b63', 'slab'), ground_('9c968a', 'broom')
WHITE, WORN = ground_('dcd9ce'), ground_('a8a59c')
STONES = [ground_(c) for c in ('a8a397', '9a958a', 'b0ab9f', '8f8a80')]
YELLOW, FADED, BLUE = ground_('d6a52c'), ground_('b0975a'), ground_('3a6cab')
JADE, GREEN = ground_('4b8c7c', 'broom'), ground_('357a55', 'broom')
RED, ROSE = ground_('a8604c', 'paver'), ground_('9d8c86', 'paver')
SOIL, LAWN = ground_('6a5540', 'soil'), ground_('64853a', 'grass')
GRATE, JOINT = ground_('3e3a35', 'grate'), ground_('746d62')
BLACK, DARK, GREY, STEEL = (('Metal', c) for c in ('1d1f20', '34383a', '8f9496', 'c3c6c5'))
CONC, PALE = ('Concrete', 'aaa598'), ('Concrete', 'd3d0c6')

# Plan ------------------------------------------------------------------------------------
# Floor of the crossing with Calle Aquilino de la Guardia, read from its model.
TAKEN = Polygon([(-590.87, -1241.18), (-592.71, -1239.94), (-593.35, -1239.56), (-596.05, -1238.18), (-597.6, -1237.7), (-598.27, -1238.42), (-603.17, -1233.88),
                 (-607.88, -1238.75), (-616.73, -1230.06), (-615.4, -1228.69), (-615.43, -1227.87), (-615.85, -1226.64), (-615.9, -1226.47), (-616.14, -1225.25),
                 (-616.4, -1224.32), (-616.8, -1223.74), (-617.53, -1223.14), (-617.76, -1222.86), (-623.4, -1218.97), (-623.92, -1218.78), (-617.99, -1207.21),
                 (-617.4, -1207.44), (-608.48, -1213.46), (-603.76, -1207.82), (-603.63, -1207.93), (-585, -1185.73), (-560, -1185.73), (-560, -1196.98),
                 (-571.19, -1209.38), (-582.19, -1221.61), (-580.7, -1222.96), (-586.28, -1229.62), (-582.98, -1232.68)]).buffer(-.01, join_style='mitre')


def MURO(s):
    """Foot of the field-stone wall of Calle 52. It runs on straight where the street bends."""
    return next((v0+(v1-v0)*(s-s0)/(s1-s0) for (s0, v0), (s1, v1) in zip(FOOT, FOOT[1:]) if s < s1), 8.55)


FOOT = (12.4, 13.5), (18.1, 11.5), (26.2, 9.2), (31, 8.55), (43, 8.55)
ESQUINA = B.poly((7.5, 8), (22.95, 8), (23.1, 10.1), (18.1, 11.55), (12.5, 13.5), (12.3, 14.6), (7.6, 15.2))        # lawn corner before that wall
# Side streets from the axis outwards: line, half width, reach, paving at left and right.
SIDES = {name: (Axis(LineString(line)), half, reach, left, right) for name, line, half, reach, left, right in (
    ('Méndez sur', [(-547.69, -1273.79), (-470.4, -1190.3)], 3.5, 26, 6.5, 6.5),
    ('Méndez norte', [(-547.69, -1273.79), (-598, -1327.8)], 3.5, 26, 6.5, 6.5),
    ('Callejón', [(-522.12, -1379.58), (-485.3, -1413.8)], 2, 20, 3, 3),
    ('Ramal', [(-378.5, -1414.8), (-378.8, -1428.1), (-444.8, -1499.7)], 3.5, 34, 5.5, 5.5))}
hyatt = 'w382328037', 'w382352199'                                               # finished models: their walls stand free of my floor
solid = merge(*[g for ref, g in scene.footprints.items() if ref not in hyatt])
walls = solid.buffer(-1, join_style='mitre')
free = scene.frame.difference(merge(walls, TAKEN, limite.buffer(-.3, join_style='mitre')))
mains = [c.cut(edge(c, -1), edge(c, 1), *SPAN[c], .8) for c in SPAN]
spurs = {k: c.cut(-half, half, 0, reach) for k, (c, half, reach, *_) in SIDES.items()}


def fillet(shape, r):
    """Inner corners of a union rounded to radius r."""
    return shape.buffer(r, 10).buffer(-r, 10).difference(shape)


road = merge(*mains, *spurs.values())
nodes = merge(*[Point(p).buffer(r) for p, r in (((-482.78, -1336.72), 17), ((-424.16, -1345.52), 15), ((-547.69, -1273.79), 15), ((-522.12, -1379.58), 10), ((-378.5, -1417), 18))])
curves = fillet(merge(*mains, *[g for k, g in spurs.items() if k != 'Callejón']), 4.5).intersection(nodes)
curves = merge(curves, fillet(merge(mains[2], spurs['Callejón']), 2).intersection(nodes))
road = merge(road, *[g for g in polygons(curves) if g.area > .03]).intersection(free)
road = merge(*[g for g in polygons(road) if g.area > 3])


def steps(*pairs):
    """Depth of the paving: constant stretches, each (last station, offset)."""
    return lambda s: next((v for end, v in pairs if s < end), pairs[-1][1])


BACK = {(A, 1): steps((35, 14), (53, 8), (71, 14), (79, 11), (94, 11), (131, 9.4), (999, 13.3)),
        (A, -1): steps((47, 20), (61, 15), (84, 15), (97, 11), (131, 11), (999, 15.5)),
        (B, 1): steps((47, 9), (68, 9.4), (79, 12), (97, 14), (121, 13.6), (134, 16), (180, 13.4), (999, 13.6)),
        (B, -1): steps((39.5, 14), (47, 11.5), (100, 12), (109, 8.6), (129, 11), (135, 8.6), (999, 15.5)),
        (C, 1): steps((54, 10.8), (88, 8.6), (126, 13.7), (999, 12.3)), (C, -1): steps((86, 8.2), (116, 10), (176, 9), (999, 13)),
        (D, 1): steps((27, 9.4), (999, 6.6)), (D, -1): steps((999, 15)),
        (E, 1): steps((66, 13.6), (90, 14), (100, 10.5), (129, 9.6), (999, 12)), (E, -1): steps((38, 7.8), (62, 14), (82, 14), (122, 8.4), (160, 14.2), (999, 9.5)),
        (G, 1): steps((31, 12), (53, 12), (999, 10)), (G, -1): steps((38, 11), (62, 15), (999, 13))}


def band(c, k, lo=0, hi=None, s0=0, s1=9999):
    """Strip of the paving behind kerb k between lo and hi metres."""
    a, b = max(s0, SPAN[c][0]), min(s1, SPAN[c][1])
    return c.cut(off(c, k, lo), off(c, k, hi) if hi is not None else lambda s: k*BACK[c, k](s), a, b, 1)


returns = [c.cut(-right, left, 0, reach) for c, half, reach, left, right in SIDES.values()]
# Forecourts beside the crossing with Calle Aquilino, and the corners between two streets.
extra = [A.cut(5, 13.3, 143.5, 157.2), A.cut(-15.5, -5, 143.5, 151), B.cut(-13.2, -4.6, 11.9, 22), ESQUINA, B.cut(7.5, MURO, 20, 25),
         merge(A.cut(0, 14, 0, 12), C.cut(-14, 0, 0, 12)).convex_hull, merge(D.cut(-15, 0, 44, 59), A.cut(-20, 0, 0, 12)).convex_hull,
         merge(D.cut(0, 8.5, 0, 12), E.cut(0, 9.5, 158, 176)).convex_hull, merge(D.cut(-14, 0, 0, 14), G.cut(0, 12, 0, 14)).convex_hull,
         merge(E.cut(-9.5, 0, 160, 176), G.cut(-10, 0, 0, 12)).convex_hull, merge(C.cut(0, 10.8, 0, 12), D.cut(0, 6.6, 46, 59)).convex_hull]
walk = merge(*extra, *[band(*key, -1.2) for key in BACK], *returns).intersection(free).difference(road)
walk = merge(*[g for g in polygons(walk.buffer(-.3, join_style='mitre').buffer(.3, join_style='mitre')) if g.area > 2 and g.distance(merge(road, TAKEN)) < .05])
walk = walk.difference(merge(road, walls, TAKEN))

DEEP = .9
SAND, DUST = ground_('a8a193', 'broom'), ground_('8a857b', 'broom')
# Driveways and open forecourts: axis, side, first and last station, colour of the dropped kerb.
DRIVES = [(A, 1, 13, 24, APRON), (A, 1, 55.5, 70, SAND), (A, 1, 101, 105, APRON), (A, 1, 124.5, 131, DUST), (A, 1, 139.5, 152, ground_('b3917c', 'paver')),
          (A, -1, 24.2, 33.8, ROSE), (A, -1, 43.8, 54.1, ROSE), (A, -1, 54.1, 60.4, APRON), (A, -1, 68.5, 83.4, DUST), (A, -1, 131.4, 144.6, APRON),
          (B, -1, 20.6, 96.8, APRON), (B, -1, 109, 128.6, APRON), (B, -1, 135, 140, DUST), (B, -1, 196, 203, SAND), (B, -1, 230.2, 240, APRON),
          (B, 1, 47.4, 62, APRON), (B, 1, 75, 120.9, SAND), (B, 1, 124.1, 132.8, SAND), (B, 1, 180.4, 206.4, SAND), (B, 1, 210.9, 215.4, SAND), (B, 1, 231.4, 240, SAND),
          (C, 1, 28, 50, DUST), (C, 1, 66, 86, DUST), (C, 1, 98, 112, GREEN), (C, 1, 128, 171, DUST), (C, 1, 182, 206, DUST), (C, -1, 27, 56, DUST), (C, -1, 85, 109, APRON), (C, -1, 181, 199, DUST),
          (D, -1, 11.1, 17.6, RED), (D, -1, 43, 50, DUST), (D, 1, 13.4, 36, SAND),
          (E, 1, 16.4, 31, DUST), (E, 1, 47.6, 51.2, DUST), (E, 1, 62.6, 78, SAND), (E, 1, 128, 137, SAND), (E, 1, 151, 158, SAND),
          (E, -1, 28.4, 34.9, APRON), (E, -1, 42, 61, SAND), (E, -1, 65, 76, SAND), (E, -1, 96.3, 102.8, DUST), (E, -1, 121.4, 160, DUST),
          (G, 1, 7, 15, RED), (G, 1, 31.5, 45, SAND), (G, -1, 55, 60, DUST)]
PATH, PAD = ground_('9a958b', 'slab'), ground_('5f5d59', 'broom')
# Islands: the painted kerb at the roadway is their own rim. Axis, side, stations, far edge, radius, fill.
ISLANDS = [(A, -1, 33.8, 43.8, 8.4, .8, SOIL), (A, 1, 6.5, 10.6, 8.7, .6, SOIL), (B, 1, 120.9, 124.1, 14.6, 1, LAWN), (B, 1, 206.4, 210.9, 12.6, .8, SOIL), (B, 1, 215.4, 231.4, 12.8, .9, SOIL),
           (D, -1, 3, 11.1, 8.3, 1, RED), (D, 1, 44.4, 48.2, 5.2, .6, SOIL), (G, -1, 50.8, 55, 11.8, 1.1, PAD), (E, 1, 6.8, 16.4, 10.8, 1.3, PATH), (E, 1, 43.6, 47.6, 8.4, .8, SOIL), (E, 1, 51.2, 62.6, 12.2, 1.6, SOIL)]


def island(c, k, s0, s1, back, r):
    shape = c.cut(off(c, k, -.05), k*back, s0, s1, 2).buffer(-r, 4).buffer(r, 4).intersection(walk)
    return max(polygons(shape), key=lambda g: g.area)


isles = [island(*i[:6]) for i in ISLANDS]
isle_area = merge(*isles)
ramps = []
for c, k, s0, s1, color in DRIVES:
    for a, j, t0, t1, _, r, _ in ISLANDS:                                        # the drive runs round the corner of an island
        if (a, j) == (c, k):
            s1, s0 = s1+r*(abs(s1-t0) < .05), s0-r*(abs(s0-t1) < .05)
    shape = band(c, k, -.3, DEEP, s0, s1).intersection(walk).difference(isle_area)
    if shape.area > 1:
        ramps.append((c, edge(c, k), k, shape, color))
ramp_area = merge(*[r[3] for r in ramps])
entries = merge(*[band(c, k, 0, 4, s0, s1) for c, k, s0, s1, _ in DRIVES])
clear = Clear(merge(solid.buffer(.1), road, ramp_area.buffer(.2)))


# Floor builder ------------------------------------------------------------------------------
CORNER = -477.4, -1342.3                                                         # ramp between the two yellow kerb ends of Ricardo Arias
DIPS = [(A.at(86.5, -6.2)[0], 1), (A.at(87, 7)[0], 1), (CORNER, 1.7), (D.at(9.5, 6.6)[0], .9)]


def noise(i, j, salt=0):
    n = sin(i*127.1+j*311.7+salt*74.7)*43758.5453
    return n-down(n)


def acera(x, z):
    drop = max(1-smooth((hypot(p[0]-x, p[1]-z)-r)/1.3) for p, r in DIPS)
    return ground(x, z)+WALK-(WALK-ROAD-.025)*drop


def low(x, z):
    return acera(x, z)-.03


def riser(part, color, shape, bottom, top, step=2.5):
    """Scene.riser skips steps under 15 mm and leaves a slit. Drop such vertices first."""
    for line in lines(shape):
        scene.riser(part, color, segmentize(line.simplify(.012), step), bottom, top, 1e9)


def lay(part, color, shape, c, height=acera, offset=0, fine=None):
    """Sheet along axis c."""
    scene.sheet(part, color, merge(*[g for g in polygons(shape) if g.area > .004]), height, c.line, fine, offset)


def blob(c, s, v, n, w):
    """Ragged patch or stain around a station."""
    ring = []
    for i in range(12):
        t, r = tau*i/12, rng.uniform(.78, 1.18)
        ring.append(c.at(s+n*r*cos(t), v+w*r*sin(t))[0])
    return Polygon(ring).buffer(0)


def boxed(c, s, v, a, b):
    """Rectangle of 2a by 2b metres around a station."""
    return c.cut(v-b, v+b, s-a, s+a)


# Ends of my roadway: axis, station, direction to the end, half width, height of the neighbour over the ground, length of the change.
ENDS = [(c, reach, 1, half, ribbon(4 if name == 'Callejón' else 7), 4) for name, (c, half, reach, *_) in SIDES.items()]
ENDS += [(A, 144.2, 1, 5.4, .436, 4), (B, 22, -1, 7.8, .436, 4), (B, 240, 1, 5, ribbon(7), 5), (C, 212, 1, 5.6, ribbon(7), 5),
         (E, 5, -1, 7.5, ribbon(7), 4), (G, 84, 1, 4.5, ribbon(7), 5)]
BOCAS = {id(c) for c, *_ in SIDES.values()}                                     # here a plain street comes out from under my floor


def finish(x, z):
    """Roadway. It reaches the height of the neighbouring surface at every end."""
    for c, end, way, half, level, length in ENDS:
        p = c.at(end)[0]
        if abs(p[0]-x)+abs(p[1]-z) < 24:
            s, v = c.sv(x, z)
            if abs(v) < half+.6 and -1 < (end-s)*way < length:
                if id(c) in BOCAS:
                    under = over(debajo, x, z) or scene.ground(x, z)+level
                    return under+.035+(ground(x, z)+ROAD-under-.035)*smooth(max(0, (end-s)*way)/4)
                return ground(x, z)+ROAD+(level-ROAD)*smooth(1-max(0, (end-s)*way)/length)
    return llegada(x, z, ground(x, z)+ROAD)


scene.road_y, scene.walk_y = finish, acera
fine = merge(*[c.cut(-max(4, half), max(4, half), min(end, end-way*length), max(end, end-way*length)) for c, end, way, half, _, length in ENDS], *[Point(p).buffer(r+1.4) for p, r in DIPS])

# Roadway ----------------------------------------------------------------------------------------
calle, marks = scene.part('Suelo', 'Near Calzada'), scene.part('Suelo', 'Near Pintura vial')
# Square concrete frames around covers, loose patches, and concrete gutters. Centre and half sizes.
frames = merge(*[boxed(c, s, v, a, b) for c, s, v, a, b in ((A, 88.4, -3.5, 1.3, .75), (A, 63.5, 4.7, 1.5, .5), (B, 88.3, .3, 1, .75), (B, 154.3, .7, .85, .85), (B, 178.3, 0, .7, .75), 
                                                             (D, 6.5, 6.9, 1.7, 1.3), (C, 6.4, 5.1, .8, .9), (G, 44.7, -3.5, 1.2, .8))], SIDES['Méndez norte'][0].cut(-2.4, -.6, 10, 12.6),
               B.poly(*[(s, edge(B, 1)(s)+v) for s, v in ((27.1, .1), (29.7, .1), (29.7, -1.55), (27.1, -1.55))]))
pale = merge(*[blob(c, s, v, n, w) for c, s, v, n, w in ((A, 64.4, 4, 1.8, .9), (G, 41, 2, 2.6, 1), (B, 133.6, 4.9, 1, .6), (C, 15, 4, 2, .8), (E, 24, 6.9, 3.4, .6), (A, 45, -3.6, 2, .4))])
dark = merge(*[c.cut(a, b, s0, s1) for c, s0, s1, a, b in ((A, 118, 121.6, -3.9, -2.2), (A, 5, 24, -5.4, -2.8), (A, 96, 101, .6, 4.9), (B, 24, 36, -3.6, 0), (B, 62, 75, -3.9, -1), (B, 197, 212, .4, 3.6), (B, 104, 116, 2, 5.5),
                                                           (E, 5, 38, -6.5, -4.6), (E, 104, 121, .6, 5), (G, 46, 60, 1, 4), (D, 28, 46, .4, 3), (C, 60, 84, -1.4, 1.2), (C, 140, 168, .4, 2.6))],
             *[blob(c, s, v, n, w) for c, s, v, n, w in ((B, 52, 3.4, 2.4, 1), (B, 146, -2.4, 1.6, .7), (E, 52, -4.8, 3, 1), (E, 132, 1.8, 2, .8), (A, 76, 2.8, 2.2, .9), (C, 30, -1.2, 2.6, .9), (C, 186, 1.8, 3, 1))])
gutter = merge(*[c.cut(off(c, k, -.42), off(c, k, .1), a, b, 1) for c, k, a, b in ((A, -1, 24, 84), (A, 1, 6, 54), (A, 1, 124, 138), (B, -1, 24, 130), (B, 1, 30, 46), (B, 1, 97, 178), (D, 1, 13, 48), (E, 1, 10, 36), (E, -1, 42, 76), (G, 1, 18, 82), (G, -1, 36, 60))])
left = road
for color, shape, c in ((ground_('8b877e', 'broom'), frames, A), (ground_('817d74', 'broom'), gutter, A), (ground_('75726b', 'asphalt'), pale, A), (PATCH, dark, A), (ASPHALT, scene.frame, A)):
    lay(calle, color, left.intersection(shape), c, finish, fine=fine)
    left = left.difference(shape)


def paint(color, shape, c, lift=.024):
    lay(marks, color, shape.intersection(road), c, finish, offset=lift, fine=fine)


def band_line(c, v, s0, s1, width=.11, color=WHITE, lift=.024):
    lo, hi = (lambda s: v(s)-width/2, lambda s: v(s)+width/2) if callable(v) else (v-width/2, v+width/2)
    paint(color, c.cut(lo, hi, s0, s1), c, lift)


cracks = merge(*[LineString([c.at(s0+i*(s1-s0)/14, v+.9*(noise(i, s0)-.5))[0] for i in range(15)]).buffer(.014)
                 for c, s0, s1, v in ((A, 30, 52, 2), (A, 98, 116, -2), (A, 122, 138, 2.4), (B, 48, 68, 2), (B, 108, 126, -2.4), (B, 160, 176, 3.4), (B, 206, 226, -1.6), (C, 40, 62, 1), (C, 92, 112, -2), (C, 176, 200, 1), (D, 20, 36, 1.4), (E, 20, 40, 3), (E, 104, 122, -2.4), (E, 140, 158, 1.6), (G, 24, 42, -2), (G, 58, 74, 1))])
paint(ground_('383734'), cracks, A, .012)
# Lane dashes: axis, offset, first stations, length.
DASHES = [(A, .15, (11, 23, 34.4, 43.4, 64, 88, 112, 121.5, 129, 137), 3.4), (B, .1, (32, 42.5, 53, 63.5, 74), 3.6), (B, -.6, (130, 141.5, 152.7, 167.6, 177.2, 186, 197.4, 210, 223.2), 3.4),
          (B, .9, (84.4, 90.2), 3.6), (B, 3, (98.8, 109.4, 119.6, 129.6, 141.6, 153.6, 165.2, 176, 186.4, 197.4, 210, 223.4, 233), 3.2), (D, -1.5, (17.6,), 3), (D, -1.3, (24,), 3), (D, -1.05, (32.6, 38, 44.6), 3),
          (E, -1.5, (9.5, 19.5, 29.5, 46.4, 65), 3.6), (E, 2, (4.6, 19.2, 27.4, 46, 65, 75), 3.7), (E, -4.2, (39, 46.2, 54.8), 3.7), (E, .3, (118, 129.5, 139.5, 148.6, 157.2), 3.6)]
for c, v, starts, length in DASHES:
    for s in starts:
        band_line(c, v, s, s+length, .12, WHITE if noise(s, v) < .6 else WORN)
# Edge lines, continuous. Distances from the kerb where a pair of knots bends with it.
for c, v, a, b, color in ((A, 4.9, 20, 53, WHITE), (A, off(A, 1, -.5), 53, 60, WHITE), (A, -3.95, 34, 60, WHITE), (A, -4, 61, 85, WHITE), (A, off(A, -1, -.45), 128, 144.6, WHITE), (A, 5, 104, 124, WORN),
                          (D, knots((9, -5.1), (18, -5), (24.9, -4.4)), 9, 24.9, WHITE), (D, 2.35, 37, 51, WHITE), (D, off(D, 1, -.25), 6, 15, WHITE), (E, off(E, 1, -.9), 7, 40, WHITE), (E, off(E, 1, -.6), 41, 74, WHITE), (E, off(E, -1, -.35), 5.6, 21, WHITE), (E, off(E, -1, -.45), 64, 84, WHITE), (E, -4, 92, 160, WHITE), (E, 4.7, 121, 134, WORN)):
    band_line(c, v, a, b, .11, color)
# Raised yellow kerb that parts the service lane of the hotel from Avenida 3 A Sur round the corner into Calle 52, with a white line outside it.
SEPARATOR = rounded([D.at(s, v)[0] for s, v in ((24.8, -4.7), (30, -4.8), (44, -4.9), (53.3, -5.5))]+[(-479.5, -1331.3), (-483.8, -1329.6)]+[A.at(s, v)[0] for s, v in ((8.9, -2.6), (12, -2.45), (16, -2.5), (23.2, -2.5))], 2)
paint(WHITE, SEPARATOR.buffer(.37, cap_style='flat').difference(SEPARATOR.buffer(.26, cap_style='flat')).intersection(SEPARATOR.buffer(.5, single_sided=True, cap_style='flat')), A)
paint(WHITE, G.cut(-3.2, -3.05, 2, 5), G)


def arrow(c, s, v, size=3.2, turn=0, color=WHITE, way=1, height=finish, lift=.024, part=None):
    """Lane arrow along the axis. turn bends its head to the right (1) or to the left (-1)."""
    if turn:
        shape = merge(c.cut(v-.09, v+.09, *sorted((s, s+way*size*.62))), LineString([c.at(s+way*size*(.6+.28*sin(t*pi/8)), v+turn*.75*(1-cos(t*pi/8)))[0] for t in range(5)]).buffer(.1, cap_style='flat'),
                      c.poly((s+way*size*.6, v+turn*.7), (s+way*size*1.16, v+turn*.7), (s+way*size*.9, v+turn*1.35)))
    else:
        shape = c.poly(*[(s+way*size*a, v+b) for a, b in ((0, -.08), (.55, -.08), (.55, -.3), (1, 0), (.55, .3), (.55, .08), (0, .08))])
    if part:
        lay(part, color, shape.intersection(walk), c, height, offset=lift)
    else:
        paint(color, shape, c)


arrow(B, 180.4, .6, 2.6, 1), arrow(B, 180.8, 3.2, 2.6, 1), arrow(B, 232.5, .7, 3, 0), arrow(B, 235.2, 3.4, 3, 1), paint(YELLOW, merge(LineString([E.at(*q)[0] for q in ((84.6, 8), (84, 8.9), (83.4, 6.8), (84.6, 8))]).buffer(.12, join_style='mitre'), LineString([E.at(85.3, 8.3)[0], E.at(83.7, 9.3)[0]]).buffer(.07)), E)

# Floors of the forecourts ---------------------------------------------------------------------------
kerb_ring = walk.intersection(merge(road, TAKEN).buffer(.16)).difference(merge(ramp_area, isle_area, TAKEN.buffer(.17).difference(road.buffer(.16))))
paved = walk.difference(merge(kerb_ring, ramp_area, isle_area))
plantable = paved.difference(merge(entries, *[Point(p).buffer(r+.5) for p, r in DIPS])).buffer(-.02)


def strip(c, k, a, b, s0, s1, r=.3):
    return band(c, k, a, b, s0, s1).buffer(-r).buffer(r)


# Grass: axis, side, stations, near and far edge behind the kerb.
VERGES = [(A, -1, 96, 120, .16, 2.5), (A, -1, 122, 129, .5, 3), (A, 1, 72, 79, 1.9, 6), (A, 1, 106, 122, 2.1, 4.2), (B, 1, 21.5, 27.2, .16, 2), (B, 1, 29.8, 46, .16, 1.7),
          (B, -1, 104.6, 108.6, .5, 4.4), (B, -1, 141.6, 187.6, .16, 2.7), (B, -1, 190.4, 195, .3, 2.2), (B, 1, 134.6, 178.6, .16, 1.9), (B, 1, 134, 179.4, 3.4, 8.4),
          (E, -1, 84, 90.6, .2, 4), (E, -1, 90.6, 95.8, .16, 2), (A, 1, 131.2, 133.4, .3, 2.6), (A, 1, 137.4, 139.2, .3, 2.2), (E, -1, 103.6, 120.6, .3, 2.6), (G, 1, 66.5, 73.6, .16, 1.5), (G, 1, 73.9, 81.5, .16, 1.4), (G, 1, 67, 82, 3.6, 6), (G, -1, 65, 82, .3, 3.9)]
verges = merge(*[strip(c, k, a, b, s0, s1) for c, k, s0, s1, a, b in VERGES], ESQUINA.difference(B.cut(lambda s: MURO(s)-1, lambda s: MURO(s)+2, 12, 24)), A.cut(8.3, 9.3, 152.1, 155)).intersection(plantable)
dirt = merge(strip(G, -1, .5, 4.6, 3.6, 37), strip(E, -1, .4, 6, 163, 171), strip(E, 1, .16, 2.4, 137.6, 143.4), strip(B, -1, .16, 2, 203.4, 208), strip(B, -1, .16, 2, 223.6, 230)).intersection(plantable)   # bare earth under the trees


def rounded_bed(c, s0, s1, v0, v1, r=.7):
    return c.cut(v0, v1, s0, s1).buffer(-r, 4).buffer(r, 4)


# Kerbed beds: axis, stations, offsets, rim colour, fill, radius.
BEDS = [(A, 27.5, 31.4, 8.7, 10.1, YELLOW, SOIL, .15), (A, 33, 34.3, 8.9, 10.3, YELLOW, SOIL, .15),
        (B, 186.2, 189.5, 8.3, 13, YELLOW, LAWN, .9), (B, 235.6, 239.6, 10, 12.4, YELLOW, LAWN, .8), (B, 170, 193.6, -10.6, -8.6, STONES[1], SOIL, .5), (B, 146, 166, -9.3, -8.6, YELLOW, LAWN, .2),
        (E, 31.6, 35.6, 8.8, 12.4, STONES[3], SOIL, 1.2), (E, 93, 97.6, 6.4, 9, ground_('c9c6bc'), SOIL, .6), (E, 45.2, 48.6, -11.6, -8.6, STONES[3], SOIL, 1.3), (E, 59.6, 63.4, -12, -9.2, STONES[3], SOIL, 1.3),
        (C, 113.4, 124.6, 5.4, 6.9, ground_('a9603f'), SOIL, .3), (B, 127.3, 128.9, 14.2, 15.95, YELLOW, PATH, .5), (E, 126.9, 129.7, -7.9, -6.05, YELLOW, PATH, .75), (C, 11.4, 14.6, 6.6, 8.4, YELLOW, SOIL, .6), (C, 23.4, 27.4, 6.6, 8.6, YELLOW, SOIL, .7)]
beds = []
for c, s0, s1, v0, v1, rim, fill, r in BEDS:
    shape = rounded_bed(c, s0, s1, v0, v1, r).intersection(paved.difference(ramp_area.buffer(.15)).buffer(-.02))
    if shape.area > .5:
        beds.append((c, s0, s1, v0, v1, rim, fill, merge(*[g for g in polygons(shape) if g.area > .4])))
    else:
        print('bed', s0, s1)
beds += [(c, s0, s1, k, k*back, STONES[2] if fill == PAD else YELLOW, fill, shape) for (c, k, s0, s1, back, _, fill), shape in zip(ISLANDS, isles)]
# Square palm pits with a pale frame.
PITS = [(A, 9.8, -7.6), (A, 13, -7.5), (A, 17.3, -7.6), (G, 20.4, 5.5), (G, 24.6, 5.5), (G, 31, 7.6), (D, 24.9, -8.02), (D, 27.8, -8.02), (D, 30.5, -8.05), (D, 33.3, -8.15)]
pits = []
for c, s, v in PITS:
    shape = boxed(c, s, v, .62, .62 if c is A or v == 7.6 else .42 if c is D else .5)
    if paved.contains(shape):
        pits.append((c, s, v, shape))
    else:
        print('pit', s, v)
pit_area = merge(*[p[-1] for p in pits])
taken_beds = merge(*[b[-1] for b in beds])
verges = verges.difference(merge(taken_beds.buffer(.25), pit_area))
dirt = dirt.difference(merge(taken_beds, pit_area))
grid = D.cut(5.8, 9.2, 19.7, 26.8).intersection(plantable.union(paved).difference(ramp_area))       # concrete lattice with grass
holes = merge(verges, dirt, taken_beds, pit_area, grid)

# Kerbs ---------------------------------------------------------------------------------------------
bordes = scene.part('Suelo', 'Near Bordillos')
shape = SEPARATOR.buffer(.1, cap_style='flat')
lay(bordes, YELLOW, shape, A, finish, offset=.14, fine=fine)
riser(bordes, YELLOW, shape.boundary, lambda x, z: finish(x, z)-.03, lambda x, z: finish(x, z)+.14, 2)
kerb_line = walk.boundary.intersection(road.buffer(.02)).difference(merge(ramp_area.buffer(.01), isle_area.buffer(.01), TAKEN.buffer(.03)))
YELLOWS = [(A, -1, 0, 24.2), (A, -1, 33.2, 44), (A, -1, 60.4, 68.5), (A, -1, 83.4, 89), (A, 1, 24, 55), (A, 1, 131, 139.5), (B, -1, 140, 196), (B, -1, 203, 208), (B, -1, 222, 230.2),
           (B, 1, 132.8, 180.4), (B, 1, 207, 211), (B, 1, 214.6, 231.2), (C, 1, 0, 5), (C, 1, 88, 98), (C, 1, 112, 124), (D, -1, 0, 3.2), (D, -1, 17.6, 43), (D, -1, 50, 59), (D, 1, 36.5, 51),
           (E, 1, 137, 151), (E, -1, 10.8, 20), (E, -1, 90.6, 96.3), (E, -1, 102.8, 121.4), (G, 1, 0, 7), (G, 1, 16, 31.5), (G, 1, 45, 51), (G, -1, 64, 84)]
zones = [(DUST, Point(CORNER).buffer(2.1)), (BLUE, D.cut(2, 9, 7.5, 13.4))]
fixed = len(zones)
for c, k, a, b in YELLOWS:
    zones.append((YELLOW, merge(c.cut(off(c, k, -1.5), off(c, k, 1.5), a, b, 1), c.cut(off(c, k, -.6), off(c, k, 9), a, b).intersection(curves.buffer(.5)) if min(a, c.length-b) < 6 else None)))
for c in SPAN:
    s = SPAN[c][0]
    while s < SPAN[c][1]:
        size = rng.uniform(5, 12)
        for k in (-1, 1):
            zones.append((rng.choice(STONES), c.cut(0, 17*k, s, s+size)))
        s += size
zones.append((STONES[0], scene.frame.buffer(9)))
scrape = merge(*[blob(c, s, edge(c, k)(s), rng.uniform(.4, 1.3), .8) for c, k, a, b in YELLOWS for s in [rng.uniform(a, b) for _ in range(round((b-a)/15))]])
zones.insert(fixed, (FADED, scrape.intersection(merge(*[z[1] for z in zones[fixed:fixed+len(YELLOWS)]]))))
left, line = kerb_ring, kerb_line
for color, zone in zones:
    lay(bordes, color, left.intersection(zone), A, fine=fine)
    riser(bordes, color, line.intersection(zone), lambda x, z: finish(x, z)-.05, lambda x, z: max(acera(x, z), finish(x, z))+.004, 2.5)
    left, line = left.difference(zone), line.difference(zone)
for c, v, k, shape, color in ramps:
    def slope(x, z, c=c, v=v, k=k):
        s, w = c.sv(x, z)
        t = min(1, max(0, (w-v(s))*k/DEEP))
        return (finish(x, z)+.02)*(1-t)+acera(x, z)*t
    lay(bordes, color, shape, c, slope)
    foot = shape.boundary.intersection(road.buffer(.02))
    riser(bordes, color, foot, lambda x, z: finish(x, z)-.03, slope, 3)
    riser(bordes, STONES[1], shape.boundary.difference(merge(foot, TAKEN, isle_area).buffer(.02)), lambda x, z: slope(x, z)-.01, acera, 1)

for path in ([(-479.47, -1342.2), (-479.55, -1343.1), (-479.1, -1344.3), (-478.1, -1345.3)], [(-475.05, -1340.9), (-475, -1341.5), (-474.6, -1342.7), (-473.4, -1344)]):   # the yellow kerb turns inwards on both sides of the corner ramp
    shape = LineString(path).buffer(.09, 2)
    lay(bordes, YELLOW, shape, C, lambda x, z: ground(x, z)+WALK+.07)
    riser(bordes, YELLOW, shape.boundary, lambda x, z: acera(x, z)-.03, lambda x, z: ground(x, z)+WALK+.07, 1)
# Sidewalk floors --------------------------------------------------------------------------------------
aceras, sueltos = scene.part('Suelo', 'Near Aceras'), scene.part('Suelo', 'Near Tierra y césped')
raya = scene.part('Suelo', 'Near Pintura de patios')
AZUL = [(A, 68.4, 71.2, -8.4, -5.7), (A, 139.4, 142.1, -15, -8.4), (B, 12.3, 14.9, -13, -4.85), (B, 198.2, 205.8, 7.9, 12.8), (G, 44.6, 47.2, -14.4, -10.4), (E, 142.2, 144.8, -13, -8.6), (E, 150.2, 152.8, -13, -8.6), (B, 236.6, 239.4, -13.5, -11.6)]
alessi = merge(A.cut(7.1, 14, 6.4, 24.4), A.cut(5.9, 14, 24.4, 53.4), C.cut(-9, -4.9, 9, 25)).difference(A.cut(5, 14, 0, 6.3))
verde = merge(B.cut(-14, -4.5, 14.9, 41.8))
grietas = merge(A.cut(5.8, 7.1, 6, 24), C.cut(-4.9, -3.4, 8, 27))
garaje = A.cut(-15.5, -5, 54.2, 60.3)
rampa_g = A.poly((49.8, -15.4), (52.6, -8.6), (54.2, -6.2), (54.2, -15.4))
terrace = A.cut(8.6, 11.2, 79, 84.1)
ZONAS = [(ground_('7d786f', 'broom'), merge(Point(CORNER).buffer(2.1), LineString([CORNER, (-474.6, -1346.2)]).buffer(1.5)), C), (BLUE, merge(*[c.cut(v0, v1, s0, s1) for c, s0, s1, v0, v1 in AZUL]), A), (ground_('7b5a42', 'broom'), terrace, A), (ground_('6b6964', 'broom'), garaje, A), (ground_('b9b2a6', 'slab'), rampa_g, A),
         (APRON, grietas, A), (JADE, alessi, A), (GREEN, verde, B), (GREEN, C.cut(5.6, 13.7, 97, 113), C),
         (ROSE, A.cut(-20, -4, 24, 54.2), A), (ground_('a59c9a', 'slab'), merge(A.cut(-20, -5, 0, 24), D.cut(-15, -5, 52, 60)), A),
         (ground_('5d5a55', 'slab'), A.cut(-9, -4.5, 60.3, 68.4), A), (ground_('837e75', 'asphalt'), A.cut(-16, -5.2, 68.4, 83.4), A), (ground_('a39b8d', 'slab'), merge(A.cut(-15, -4, 83.4, 92)), A),
         (ground_('a79f91', 'broom'), A.cut(5.5, 14, 53.4, 71), A), (ground_('8a857b', 'broom'), A.cut(-16, -7.9, 131, 139.4), A), (ground_('5b5853', 'slab'), A.cut(9, 13.3, 131, 139.4), A), (ground_('b3917c', 'paver'), A.cut(4, 13.4, 139.4, 152), A),
         (ground_('8f6552', 'broom'), B.cut(5.8, 13.8, 95.4, 121.2), B), (ground_('aaa395', 'broom'), merge(B.cut(5, 16, 123.7, 133.2), B.cut(4.8, 13.6, 180, 240)), B),
         (ground_('5c5954', 'asphalt'), merge(B.cut(-15.5, -8.5, 133.4, 203.2), B.cut(-8.5, -4, 134.8, 140.2)), B), (ground_('a8a091', 'broom'), B.cut(-8.5, -4, 195.6, 203.3), B), (ground_('7f7a6c', 'slab'), B.cut(-16, -4, 230, 240), B),
         (ground_('b0a896', 'broom'), B.cut(-12, -4, 40, 78), B), (ground_('85807a', 'slab'), merge(B.cut(-12, -3, 78, 101), B.cut(-11, -3.6, 109, 129.2)), B), (ground_('a29a8c', 'broom'), B.cut(6, 14, 68, 95.4), B),
         (RED, merge(D.cut(-15, -5.5, 0, 42.6), G.cut(5, 12, 0, 31.2), G.cut(4, 6.4, 45.6, 51)), D), (ground_('77736c', 'asphalt'), D.cut(-15, -6, 42.6, 52), D),
         (ground_('c0b39a', 'paver'), D.cut(3, 9.4, 19.3, 36.2), D), (ground_('a7a08f', 'broom'), D.cut(3, 9.4, 13.4, 19), D),
         (ground_('aaa596', 'broom'), merge(E.cut(-14, -5, 40, 82), G.cut(4, 12, 31.2, 45.6)), E), (ground_('9b9586', 'slab'), G.cut(-15, -5, 38, 65), G),
         (ground_('6a5f4f', 'broom'), G.cut(-11, -4.4, 3, 38), G), (ground_('858077', 'broom'), E.cut(-14.2, -4.5, 122, 160), E), (ground_('8c877c', 'broom'), merge(E.cut(6, 13.6, 17, 31.2), E.cut(4.6, 13.6, 46, 51.5)), E)]
left = paved.difference(holes)
# Cast plates, gullies and utility covers set in the paving: axis, station, offset, half sizes.
PLATES = [(A, 19, 6.3, .5, .35), (A, 84.9, -5.9, .4, .3), (A, 125.6, 7.5, .45, .6), (A, 124.3, 7.5, .5, .6), (A, 134, 7.6, 1.1, .9), (B, 104.9, -5.1, .3, .25), (B, 189, -5.3, .9, .7), (B, 139.6, 7.6, .6, .35), (B, 116.2, 6.9, .45, .35),
          (B, 209.2, -6.9, .5, .4), (B, 122.5, -4.9, .25, .25), (D, 22.8, 7.6, .5, .5), (G, 52.8, -8.8, .6, .5), (G, 71.4, 5, .5, .5), (E, 71.4, 8.9, .5, .5), (E, 146, -6.3, .5, .4), (E, 51.6, -9.3, .6, 1.1), (E, 117.6, -6, .9, .6), (C, 104, -6.4, .5, .4), (C, 181, 7.6, .5, .5)]
plates = merge(*[boxed(c, s, v, a, b) for c, s, v, a, b in PLATES]).intersection(left)
lay(aceras, ground_('6c6a65', 'plain'), plates, A)
left = left.difference(plates)
for color, shape, c in ZONAS:
    shape = left.intersection(shape)
    lay(aceras, color, shape, c, fine=fine)
    left = left.difference(shape)
FLOORS = [(A, 1, 53, 94, '9f988b'), (A, 1, 94, 131, '8e897e'), (A, 1, 131, 160, 'a0988b'), (A, -1, 92, 160, '9a9488'), (B, -1, 0, 109, 'a09a8c'), (B, -1, 109, 250, '8f8a7e'), (B, 1, 0, 62, '938e81'), (B, 1, 62, 95, 'a8a192'), (B, 1, 95, 250, '9b9587'),
          (C, 1, 0, 60, '9c9588'), (C, 1, 60, 215, '948e83'), (C, -1, 0, 84, '8f897e'), (C, -1, 84, 215, 'a59e90'), (D, 1, 0, 60, '9a9387'), (E, 1, 0, 90, 'a39c8f'), (E, 1, 90, 180, '97917f'), (E, -1, 0, 40, '8a857b'), (E, -1, 40, 180, '989286'), (G, 1, 0, 90, 'a19a8d'), (G, -1, 0, 90, '949082')]
for c, k, s0, s1, code in FLOORS:
    zone = c.cut(0, 21*k, s0, s1)
    lay(aceras, ground_(code, 'broom'), left.intersection(zone), c, fine=fine)
    left = left.difference(zone)
lay(aceras, ground_('9d968a', 'broom'), left, A, fine=fine)
# Joints of the cast slabs near the street, and cracks in the oldest ones.
joints = merge(*[band(c, k, .16, 2.4, s-.014, s+.014) for c, k, a, b, step in ((A, 1, 55, 88, 3), (A, 1, 98, 130, 3), (A, -1, 97, 131, 3), (B, -1, 42, 96, 4), (B, -1, 110, 129, 2), (B, 1, 48, 62, 3), (B, 1, 98, 120, 4), (B, 1, 125, 133, 3), (B, 1, 181, 214, 4),
                                                                              (C, 1, 8, 54, 3), (C, 1, 128, 210, 3), (C, -1, 27, 110, 3), (E, 1, 18, 30, 3), (E, 1, 67, 79, 3), (E, 1, 100, 136, 3), (E, -1, 43, 80, 3), (E, -1, 131, 160, 3), (G, 1, 32, 45, 3), (G, -1, 39, 64, 3)) for s in range(a, b, step)],
               *[c.cut(v-.014, v+.014, s0, s1) for c, v, s0, s1 in ((B, -8.2, 109, 128), (B, -6.2, 109, 128), (A, 8.4, 55, 70), (B, 8.1, 181, 206), (E, -10.4, 42, 60), (B, 8.2, 135, 178), (B, -7.4, 141, 188), (G, 6.4, 53, 73))],
               *[LineString([c.at(s0+i*(s1-s0)/10, v0+(v1-v0)*i/10+.7*(noise(i, s0, 3)-.5))[0] for i in range(11)]).buffer(.016) for c, s0, s1, v0, v1 in ((B, 111, 120, -5, -9), (B, 118, 127, -8.6, -5), (B, 86, 95, -4.4, -7), (B, 183, 192, 7, 8.6), (B, 192, 204, 6.4, 7.6), (A, 57, 69, 9, 7.6),
                                                                                                                                                                  (B, 231, 239, -8.8, -7.6), (E, 131, 142, -6, -8), (G, 75.2, 79, 5.6, 7.4), (A, 131.6, 139, -9, -12))])
solid_floor = paved.difference(merge(holes, plates, terrace))
lay(raya, JOINT, joints.intersection(solid_floor), A, offset=.012, fine=fine)


def bay(c, s, v0, v1, lean=0, color=YELLOW, width=.1):
    """Line between two parking bays. lean moves its far end along the street."""
    return color, LineString([c.at(s, v0)[0], c.at(s+lean, v1)[0]]).buffer(width/2, cap_style='flat'), c


LINES = [bay(A, s, 9.5, 13) for s in (13.2, 16.7, 20.2, 23.3)]+[bay(A, s, -5.9, -13.6) for s in (74.3, 77.3, 80.4)]+[bay(A, s, 11.3, 12.3, color=WHITE) for s in (140.4, 143.4, 146.4, 149.4)]
LINES += [bay(A, 139.2, -8.4, -15, color=WORN), bay(A, 135.4, -8.2, -15, color=WORN)]+[bay(A, 140.5+1.25*i, 9.3, 7.1, .5, WHITE, .16) for i in range(9)]
LINES += [bay(B, 16, -6.4, -12.6, 4.6)]
LINES += [(YELLOW, LineString([B.at(*q)[0] for q in path]).buffer(.07, cap_style='flat'), B) for path in ([(22.65, -5.1), (23.4, -6.8), (22.6, -7)], [(19.1, -6.6), (18.5, -6.4), (18.9, -4.95)], [(27.2, -5.5), (25, -7.9), (23.6, -11.3), (18, -11.5)])]
LINES += [bay(B, s, -8.4, -11, -.3) for s in (46, 49, 52, 55, 58, 61, 64, 67.5, 71, 74.5, 78)]+[bay(B, s, -6.2, -11.4, -.6) for s in (85, 88.6, 92.4, 96)]
LINES += [bay(B, s, 8.2, 12.8) for s in (97.6, 100.4, 102.7, 105, 107.4, 110, 112.6, 116.6)]+[bay(B, s, 13.6, 9.4, 3) for s in (79, 82.6, 86.2, 89.8)]+[bay(B, s, 8, 12.8) for s in (192.4, 195.3, 198.1, 202)]
LINES += [bay(B, 127.92, 10.1, 14.2), bay(B, 128.16, 10.1, 14.2), bay(B, 199.9, -8.6, -15.2, color=WORN)]+[bay(B, s, -8.4, -13.6) for s in (232.4, 235.3, 238.9)]
LINES += [bay(E, s, 9.8, 12.8) for s in (18.8, 21.9, 24.2, 26.4, 28.9)]+[bay(E, 48.9, 8.4, 11.8), bay(E, 69.4, 8.2, 10.2, .6)]+[bay(E, s, -8, -13.4) for s in (134, 137, 140, 142.1, 145, 147.6, 150.1, 153, 156)]
LINES += [bay(G, s, 5.6, 11.4, -1) for s in (33.4, 36, 38.6, 41.2, 43.8)]+[bay(C, s, 6.4, 11.8) for s in (134, 137, 140, 143, 146, 149, 152, 155, 158, 161, 164, 167)]+[bay(C, s, -5.2, -8.4) for s in (30, 33, 36, 39, 42, 45, 48, 51, 54)]
LINES += [bay(C, s, 5.9, 7.5) for s in (68, 71, 74, 77, 80, 83)]+[bay(C, s, -3.9, -7.6+.36*(s-184), 1) for s in (183.5, 187, 190.5, 194)]+[bay(C, s, 6.6, 11) for s in (184, 187, 190, 193, 196, 199, 202, 205)]+[bay(C, s, 6.9, 12.4, 1.5) for s in (100, 104, 108)]
LINES += [(YELLOW, merge(A.cut(7.1, 7.22, 12.4, 23.4), A.cut(9.35, 9.47, 6.6, 23.4), A.cut(7.1, 9.47, 23.3, 23.42), C.cut(-6.6, -6.5, 9, 14)), A),
          (YELLOW, A.cut(-15, -8.4, 57.2, 57.32), A)]
cells = merge(*[A.cut(v0, v1, s0, s1) for s0, s1, v0, v1 in ((71.9, 73.5, -6.9, -6), (75, 76.6, -6.9, -6), (78, 79.6, -6.9, -6), (81.2, 82.6, -7.3, -6))])
LINES += [(BLUE, cells, A), (WHITE, merge(*[c.cut(v0, v1, s0, s1).difference(c.cut(v0+.1, v1-.1, s0+.1, s1-.1)) for c, s0, s1, v0, v1 in AZUL]), A)]
for color, shape, c in LINES:
    lay(raya, color, shape.intersection(solid_floor), c, offset=.016, fine=fine)
for s, way, a, b in ((198, 1, -11.4, -8.8), (201.8, -1, -8.8, -11.4), (130.3, -1, 12.9, 10.9), (125.9, 1, 13.9, 15.9)):   # worn arrows of two drives, across the street axis
    m = (a+b)/2
    lay(raya, FADED, B.poly((s-.18, a), (s-.18, m), (s-.45, m), (s, b), (s+.45, m), (s+.18, m), (s+.18, a)).intersection(solid_floor), B, offset=.016)
for i in range(6):                                                              # treads of the boards on the corner terrace
    lay(raya, ground_('4e382a'), A.cut(8.7+.42*i, 8.73+.42*i, 79, 84).intersection(terrace).intersection(paved), A, offset=.012)

lay(sueltos, LAWN, verges, A, low)
lay(sueltos, SOIL, dirt, G, low)
riser(sueltos, STONES[1], merge(verges, dirt).boundary, lambda x, z: low(x, z)-.01, acera, 3)
bare = merge(*[blob(c, s, v, n, w) for c, s, v, n, w in ((A, 100, -6.2, 1.8, .6), (A, 110, -6, 2.2, .5), (A, 125.4, -6, 1.6, .9), (B, 39, 6.9, 2.2, .5), (B, 146, -5.6, 1.8, .6), (B, 160, -5.2, 2.4, .5), (B, 174, -5.7, 2, .6), (B, 183, -5.5, 1.8, .6),
                                                         (B, 141, 10.6, 5, 1.6), (B, 152, 11.4, 6, 1.6), (B, 165, 10.4, 5, 1.7), (B, 174, 11.6, 3, 1.4), (B, 150, 6.4, 2, .4), (G, 70, 5.2, 1.4, .4), (G, 76, 4.7, 1.2, .4), (G, 70, 8.4, 2, .8), (G, 73, -8.4, 2.4, .8), (E, 108, -5.6, 1.8, .6))]).intersection(verges)
lay(sueltos, SOIL, bare, A, low, offset=.014)
# Broken slabs in the grass of Calle Beatriz M. de Cabal.
shards = merge(*[Polygon([G.at(s+r*cos(t+turn), v+r*.8*sin(t+turn))[0] for t in (0, 1.4, 2.9, 4.3)]) for s, v, r, turn in ((74.6, 4.9, .5, .3), (75.4, 5.3, .42, 1.1), (74.2, 5.7, .4, 2), (76.4, 5.1, .36, .7), (75.3, 4.3, .3, 1.6))]).intersection(verges)
lay(sueltos, ground_('a37f70', 'slab'), shards, G, low, offset=.03)
# Lattice blocks of Avenida 3 A Sur.
bars = merge(*[D.cut(5.7, 9.3, 19.7+.5*i-.05, 19.7+.5*i+.05) for i in range(16)], *[D.cut(5.8+.5*i-.05, 5.8+.5*i+.05, 19.6, 27) for i in range(8)]).intersection(grid)
lay(sueltos, ground_('7c8a52', 'grass'), grid, D, low)
lay(sueltos, STONES[2], bars, D, offset=-.008)
riser(sueltos, STONES[2], grid.boundary, lambda x, z: low(x, z)-.01, acera, 3)
verdor = scene.part('Vegetación', 'Near Césped y cubresuelos')
flora.tufts(scene, verdor, verges.difference(bare).buffer(-.15), low, .42, .13)


def bed_top(x, z):
    return acera(x, z)+.13


for c, s0, s1, v0, v1, rim, fill, shape in beds:
    inside = shape.buffer(-.16, 2)
    drive_side = B.cut(6.3, 17, 122.8, 126)                                     # the nose of the palm island towards the street is bare concrete
    for tone, part_ in ((rim, lambda g: g.intersection(drive_side)), (STONES[2], lambda g: g.difference(drive_side))) if c is B and s0 == 120.9 else ((rim, lambda g: g),):
        lay(sueltos, tone, part_(shape.difference(inside)), c, bed_top)
        riser(sueltos, tone, part_(shape.boundary), lambda x, z: min(acera(x, z)-.04, finish(x, z)-.05) if road.distance(Point(x, z)) < DEEP+.3 else acera(x, z)-.04, bed_top, 2)
    if c is E and s0 == 51.2:                                                     # tiled walk through the planted island of Bonanza
        tiles = inside.intersection(E.cut(0, 14, 54.4, 57.8))
        lay(sueltos, ground_('b3ada1', 'slab'), tiles, c, lambda x, z: bed_top(x, z)-.05)
        lay(sueltos, fill, inside.difference(tiles), c, lambda x, z: bed_top(x, z)-.05)
    else:
        lay(sueltos, fill, inside, c, lambda x, z: bed_top(x, z)-.05)
    riser(sueltos, rim, inside.boundary, lambda x, z: bed_top(x, z)-.06, bed_top, 2)
for c, s, v, shape in pits:
    inside = shape.buffer(-.13, join_style='mitre')
    lay(sueltos, ground_('c6c0b2'), shape.difference(inside), c, offset=.012)
    lay(sueltos, SOIL, inside, c, low)
    riser(sueltos, ground_('c6c0b2'), inside.boundary, lambda x, z: low(x, z)-.01, lambda x, z: acera(x, z)+.012, 2)

# Bank down to the lots behind the open edges, and skirts.
plate = merge(walk, road)
bank = plate.buffer(1.4, join_style='mitre').difference(merge(plate, solid, TAKEN.buffer(1.5), cubierto, *[scene.footprints[r] for r in hyatt if r in scene.footprints], *[c.cut(-half, half, min(end, end+way*3), max(end, end+way*3)) for c, end, way, half, *_ in ENDS]))
bank = merge(*[g for g in polygons(bank.intersection(scene.frame.buffer(6))) if g.area > .15])
taludes = scene.part('Suelo', 'Near Taludes')
lay(taludes, ground_('74804f', 'grass'), bank, A, lambda x, z: scene.ground(x, z)-.06+(ground(x, z)-scene.ground(x, z)+WALK+.04)*max(0, 1-plate.distance(Point(x, z))/1.4))
rim = plate.boundary.difference(merge(bank, TAKEN.buffer(.03)).buffer(.05))
boca = rim.intersection(merge(*[g for g, _ in plan_debajo]).buffer(.05)).intersection(road.buffer(.03))    # straight edge of my asphalt on the plain street
riser(taludes, ASPHALT, boca, lambda x, z: finish(x, z)-.09, finish, 1)
rim = rim.difference(boca.buffer(.05))
riser(taludes, STONES[1], rim, lambda x, z: scene.ground(x, z)-.1, lambda x, z: finish(x, z)-.01 if road.distance(Point(x, z)) < .03 else acera(x, z)-.01, 5)

# The rest of the ways, as the base map draws them: a pale casing and the carriageway on it. The sides run from my kerbs to the mapped width.
# Calle 52 Este has none: its roadway goes on in the scene federicoboyd.
cintas, fuera = scene.part('Suelo', 'Cintas de las vías'), limite.buffer(-.3, join_style='mitre')
for c, width, s0, s1, grown in ((C, 7, 212, C.length, True), (E, 7, 0, 5, False), (G, 7, 84, G.length, True)):
    n = ceil((s1-s0)/3)
    stops = [s0+(s1-s0)*i/n for i in range(n+1)]
    for a, b in zip(stops, stops[1:]):
        away = [abs(s-(s0 if grown else s1))/(s1-s0) for s in (a, b)]
        left_, right_ = ([EDGE[c, k](s0 if grown else s1)*(1-t)+k*width/2*t for t in away] for k in (-1, 1))
        for more, lift, code in ((1, -.08, blend('8f8a80', 'abaea6', sum(away)/2)), (0, 0, blend(ASPHALT[1], 'f4efe2', sum(away)/2))):
            for k in range(4):
                ring = [(*(p := c.at(s, (left_[i]-more)*(1-t)+(right_[i]+more)*t)[0]), ground(*p)+ribbon(width)+lift) for s, i, t in ((a, 0, k/4), (b, 1, k/4), (b, 1, (k+1)/4), (a, 0, (k+1)/4))]
                for tri in ((0, 1, 2), (0, 2, 3)):
                    a_, b_, c_ = (ring[t] for t in tri)
                    for piece in polygons(Polygon([t[:2] for t in (a_, b_, c_)]).difference(fuera)):
                        scene._facets(cintas, ground_(code), piece, lambda x, z: llegada(x, z, over([((-1e9, -1e9, 1e9, 1e9), a_, b_, c_)], x, z) or ground(x, z)+ribbon(width))+lift, None, 0)

# Plain underlay for the middle and far levels.
GREENS = merge(alessi, verde)
REDS = merge(D.cut(-15, -5.5, 0, 42.6), G.cut(5, 12, 0, 31.2), B.cut(5.8, 13.8, 95.4, 121.2))
def sobre(y, x, z, gap):
    """The underlay keeps clear of the plain streets below it too, except where they come out."""
    under = over(debajo, x, z)
    return y if under is None else max(y, min(under+gap, finish(x, z)-.03))


for name, size, drop in (('Mid Base', 10, .15), ('Base lejana', 20, .22)):
    under = scene.part('Suelo', name)
    grass = merge(verges, dirt).simplify(.1)
    for code, shape, level in (('52504d', road, lambda x, z: sobre(max(ground(x, z)+.06, finish(x, z)-drop), x, z, .04)), ('4b8c7c', walk.intersection(GREENS), lambda x, z: acera(x, z)-drop), ('a8604c', walk.intersection(REDS), lambda x, z: acera(x, z)-drop),
                               ('a09a8d', walk.difference(merge(GREENS, REDS, grass)), lambda x, z: acera(x, z)-drop), ('64853a', grass.difference(merge(GREENS, REDS)), lambda x, z: acera(x, z)-drop)):
        scene.sheet(under, ground_(code), merge(*[g for g in polygons(shape.simplify(.12)) if g.area > (.5 if size == 10 else 5)]), level, size=size)

# Trees ------------------------------------------------------------------------------------------------
Q = kit.Local


def spot(c, s, v):
    """Place beside an axis. The local +v axis looks at the roadway."""
    (x, z), a = c.at(s, v)
    return x, z, acera(x, z), (a if v < 0 else (-a[0], -a[1]))


follaje, copas = scene.part('Vegetación', 'Near Follaje'), scene.part('Vegetación', 'Mid Troncos y copas')
shops = merge(*[g for r, g in scene.footprints.items()])


def tree(kind, c, s, v, lift=0., **options):
    x, z, h, _ = spot(c, s, v)
    if solid.distance(Point(x, z)) < .25 or road.distance(Point(x, z)) < .25 or TAKEN.contains(Point(x, z)):
        print('tree in the way', kind.__name__, s, v)
        return
    if not walk.contains(Point(x, z)):
        h = ground(x, z)
    kind(scene, follaje, copas, x, z, h-.05+lift, **options)
    clear.add(x, z, .35)
    scene.counts[kind.__name__] += 1


for c, s, v, tall, wide in ((A, 125.3, -6.3, 7.5, 3.1), (A, 98.5, 8.9, 6.5, 2.6), (A, 108.6, 10, 8.5, 3.1), (A, 113.3, 10, 9.5, 3.6), (A, 118.5, 10.2, 9, 3.4), (A, 121.9, 10, 8.4, 3),
                            (B, 140.5, 12.6, 8, 3.4), (B, 150.5, 12.8, 8.5, 3.5), (B, 160, 12.5, 8, 3.3), (B, 169.5, 12.7, 8.4, 3.5), (B, 177, 12.4, 7.4, 3),
                            (E, 46.8, -10, 9, 4), (E, 61.5, -10.5, 9.5, 4.2), (E, 33.6, 10.6, 9.5, 4), (E, 45.6, 6.7, 10.5, 4.3), (E, 78.8, 9, 10.5, 3.4), (E, 80.5, 9.4, 9.5, 3.2), (E, 92.6, 19.2, 10.5, 4.2), (E, 127.4, 8.8, 9.5, 3.7), (E, 149.4, 7.8, 8.6, 3.1),
                            (E, 152.7, 7.5, 9.6, 3.8), (E, 163.4, -7, 8, 3.4), (E, 169.5, -6.8, 7.6, 3.2), (D, 46.2, 4.15, 10.8, 4.4),
                            (G, 5.3, -5.6, 8.5, 3.6), (G, 13.2, -6.6, 9, 3.8), (G, 20.6, -7.1, 8.4, 3.4), (G, 29.8, -7.1, 8.8, 3.7), (G, 44, -7.1, 8.4, 3.3), (G, 64, -7.2, 9, 3.8), (G, 74.6, 8.8, 5.5, 2.3), (C, 65.6, 6.5, 5.6, 1.9), (C, 25.2, 7.6, 5.4, 2), (B, 126, -9, 5, 2.2)):
    tree(flora.broad_tree, c, s, v, height=tall, spread=wide)
for c, s, v, tall, wide in ((B, 151.8, -5.4, 3.4, 1.4), (B, 163, -5.6, 3.2, 1.3), (E, 143, 6.9, 3.2, 1.3), (A, 77.5, 9.6, 3.6, 1.5)):
    tree(flora.round_tree, c, s, v, height=tall, spread=wide, clipped=False)
for s, v, tall in ((9.8, -7.6, 15.5), (13, -7.5, 13.5), (17.3, -7.6, 14.5)):    # tall palms of the hotel corner: a smooth pale trunk under the crown
    x, z, h, a = spot(A, s, v)
    Q(copas, x, z, h, a).lathe(('Foliage', 'aaa497', 'bark'), [(.33, -.05), (.27, 1.1), (.2, tall-6.4)], 8, cap=False)
    tree(flora.palm, A, s, v, lift=tall-6.5, height=6.5, reach=2.9, fronds=14)
for c, s, v, tall, reach in ((A, 42, -6.7, 3.6, 1.7), (B, 122.6, 8.4, 5, 2), (B, 122.4, 12.4, 4.4, 1.9),
                            (B, 147.4, -5.5, 4.2, 1.9), (B, 157, -5.4, 4.6, 2), (B, 169, -5.5, 5, 2), (B, 176.4, -9.6, 5.2, 2.1), (B, 186, -9.7, 5.4, 2.1), (B, 189.2, -9.5, 5, 2), (B, 187.4, 11.6, 2.4, 1.6), (B, 188.5, 10.4, 2, 1.4),
                            (B, 193.7, 12.7, 7.8, 2.5), (B, 196.8, 12.7, 8.2, 2.6), (B, 200.1, 12.7, 7.7, 2.5), (B, 203.7, 12.7, 8.1, 2.6), (B, 207.2, 12.5, 8, 2.5),
                            (B, 217.6, 11.8, 6.4, 2.2), (B, 221.4, 11.4, 6.8, 2.3), (B, 225.3, 11.6, 6.2, 2.2), (B, 229, 10.8, 4.6, 2), (G, 79.8, 8.5, 2.2, 1.2), (G, 78, 7.7, 1.9, 1.1), (G, 76.6, 9, 2.3, 1.2), (E, 86.4, -6.6, 8, 2.5), (E, 89.6, -7.2, 7.4, 2.4), (C, 186.3, -9.4, 4.6, 2), (C, 191, -7.8, 4.8, 2), (C, 195.4, -6.2, 4.6, 2), (C, 199.4, -4.6, 4.4, 1.9)):
    tree(flora.palm, c, s, v, height=tall, reach=reach, fronds=12 if tall > 3 else 9)
for s, v, tall in ((28, -8.1, 2), (30.6, -8.4, 2.4), (33.4, -8.2, 1.9)):           # palms on the clad wall of the green forecourt
    tree(flora.palm, B, s, v, lift=3.2, height=tall, reach=1.7, fronds=9)
for c, s, v, _ in pits:
    if c is not A:
        tree(flora.palm, c, s, v, height=rng.uniform(4.6, 5.4) if c is G else rng.uniform(5.6, 6.2), reach=1.6, fronds=11)
for s in (47.8, 51.2):
    tree(flora.palm, G, s, 5.1, height=5.6, reach=1.7, fronds=11)
for c, s, v in [p[:3] for p in pits if p[0] is not A]+[(G, 47.8, 5.1), (G, 51.2, 5.1)]:      # feet of the trunks painted white
    x, z, h, a = spot(c, s, v)
    Q(follaje, x, z, h, a).lathe(('Concrete', 'e4e1d6'), [(.2, -.03), (.16, .2), (.14, 1.3)], 7, cap=False)

for s, v, r in ((46.8, -10, .42), (61.5, -10.5, .4), (45.6, 6.7, .66), (33.6, 10.6, .62)):   # old trees of Avenida 3a Sur: several stems grown into one trunk
    x, z, h, _ = spot(E, s, v)
    for i in range(4):
        t = tau*i/4+.5
        side, up = flora.heading(t, 0), flora.UP
        flora.limb(follaje, ('Foliage', flora.DARK_BARK, 'bark'), [flora.add((x, z, h), (side, r*1.25), (up, -.1)), flora.add((x, z, h), (side, r*.5), (up, .9)), flora.add((x, z, h), (side, r*.62), (up, 2.1)), flora.add((x, z, h), (side, 1.9), (up, 5.2))], [r*.75, r*.68, r*.62, r*.3], 5)

# Hedges, planters and walls -----------------------------------------------------------------------------
setos, muros = scene.part('Vegetación', 'Near Setos'), scene.part('Mobiliario', 'Mid Muros y jardineras')
WHITEWALL, RUBBLE, DARKSTONE = 'dedcd4', '6c655b', '4c4843'


def run(c, v, s0, s1, step=3):
    n = max(1, ceil((s1-s0)/step))
    return [c.at(s0+(s1-s0)*i/n, v(s0+(s1-s0)*i/n) if callable(v) else v)[0] for i in range(n+1)]


def mix(value, n):
    """One height for every point of a run, or a pair that changes evenly along it."""
    return [value[0]+(value[1]-value[0])*i/(n-1) for i in range(n)] if isinstance(value, tuple) else [value]*n


def low_wall(c, v, s0, s1, tall, thick, code, foot=-.1, pts=None, over=False, part=None):
    """Straight pieces between stations, each on its own level."""
    pts = pts or run(c, v, s0, s1, 4)
    tops, feet = mix(tall, len(pts)), mix(foot, len(pts))
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        a = axis(p, q)
        ring = [shift(m, a, 0, k) for m, k in ((p, -thick/2), (q, -thick/2), (q, thick/2), (p, thick/2))]
        if walls.intersects(Polygon(ring)) or road.intersects(Polygon(ring)) or TAKEN.intersects(Polygon(ring)) and not over:
            print('wall in the way', s0, s1, p, q, road.intersection(Polygon(ring)).area, walls.intersection(Polygon(ring)).area)
            continue
        ends = (i, i+1, i+1, i)
        (part or muros).solid(('Concrete', code), [(*m, acera(*m)+feet[e]) for m, e in zip(ring, ends)], [(*m, acera(*m)+tops[e]) for m, e in zip(ring, ends)], foot=feet[i] > .5)
        scene.counts['muros m'] += round(hypot(q[0]-p[0], q[1]-p[1]))


def block(c, sv, tall, code, foot=-.1):
    """Prism over a polygon of stations and offsets."""
    if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(sv, [*sv[1:], sv[0]])) < 0:
        sv = sv[::-1]
    ring = [c.at(*q)[0] for q in sv]
    if road.intersects(Polygon(ring)) or TAKEN.intersects(Polygon(ring)):
        print('block in the way', sv[0], road.intersection(Polygon(ring)).area, TAKEN.intersection(Polygon(ring)).area)
        return
    muros.solid(('Concrete', code), [(*m, acera(*m)+foot) for m in ring], [(*m, acera(*m)+tall) for m in ring], foot=foot > .5)


piedra = scene.part('Mobiliario', 'Near Piedra')


def stone_face(c, v, s0, s1, tall, k, tones, thick=.3, size=.55, pts=None, foot=0., rough=.035, joint=.045):
    """Irregular blocks with pale joints on the street side (k) of a wall already standing at v."""
    pts = pts or run(c, v, s0, s1, 4)
    for p, q in zip(pts, pts[1:]):
        a, length = axis(p, q), hypot(q[0]-p[0], q[1]-p[1])
        out = k*(thick/2+.012)
        square = rough == 0                                                     # cut tiles; otherwise long blocks
        rows = max(1, round(tall/(size*(1 if square else .72))))
        for r in range(rows):
            u = 0 if square else -rng.uniform(0, size*.5)
            while u < length-.05:
                w = length/max(1, round(length/size)) if square else size*rng.uniform(.7, 1.35)
                lo, hi = max(.02, u), min(length-.02, u+w-joint)
                if hi-lo > .08:
                    b, t = foot+tall*r/rows+joint*.6, foot+tall*(r+1)/rows-.012
                    jig = [rng.uniform(-rough, rough) for _ in range(4)]
                    def at(d, h, o=out):
                        m = shift(p, a, d, o)
                        return *m, acera(*m)+h
                    ring = [at(min(hi, lo+abs(jig[0])), b), at(max(lo, hi-abs(jig[1])), b), at(hi, t+min(0, jig[2])), at(lo, t+min(0, jig[3]))]
                    piedra.face(('Concrete', rng.choice(tones)), *(ring if k < 0 else reversed(ring)))
                u += w


def rubble(c, v, s0, s1, tall, k, tones, thick=.34, size=.44):
    """Field stones of irregular outline, with the joint left open between them. They run on across the bends of the wall."""
    pts = run(c, v, s0, s1, 4)
    marks = [0]
    for p, q in zip(pts, pts[1:]):
        marks.append(marks[-1]+hypot(q[0]-p[0], q[1]-p[1]))
    tops, out = mix(tall, len(pts)), k*(thick/2+.014)

    def at(u, w):
        i = min(len(pts)-2, max(0, bisect_right(marks, u)-1))
        m = shift(pts[i], axis(pts[i], pts[i+1]), u-marks[i], out)
        return *m, acera(*m)+w

    face = Polygon([(0, 0), (marks[-1], 0), *reversed([(u, w) for u, w in zip(marks, tops)])])
    seeds = [Point((u+.5+.5*(w % 2)+rng.uniform(-.36, .36))*size, (w+.5+rng.uniform(-.34, .34))*size*.8) for w in range(-1, ceil(max(tops)/size/.8)+1) for u in range(-2, ceil(marks[-1]/size)+2)]
    for cell in voronoi_polygons(MultiPoint(seeds), ordered=True).geoms:
        stone = cell.intersection(face).buffer(-.02, join_style='mitre').simplify(.03)
        if stone.geom_type == 'Polygon' and stone.area > .012:
            ring = [at(*q) for q in list(stone.exterior.coords)[:-1]]
            piedra.face(('Concrete', rng.choice(tones)), *(ring if stone.exterior.is_ccw == (k < 0) else reversed(ring)))


def hedge(c, v, s0, s1, base=0., width=.7, height=.7, loose=False):
    flora.hedge(scene, setos, run(c, v, s0, s1, 5), lambda x, z: acera(x, z)+base, width, height, loose)
    scene.counts['setos m'] += round(s1-s0)


def stair(c, s0, s1, v0, v1, n, code, rise=.15):
    """Steps climbing from v0 to v1."""
    for i in range(n):
        a, b = v0+(v1-v0)*i/n, v1
        ring = [c.at(s, v)[0] for s, v in ((s0, a), (s1, a), (s1, b), (s0, b))]
        if (v1-v0) < 0:
            ring.reverse()
        if walls.intersects(Polygon(ring)):
            print('stair in the way', s0)
            return
        muros.solid(('Concrete', code), [(*m, acera(*m)+rise*i-.04) for m in ring], [(*m, acera(*m)+rise*(i+1)) for m in ring], foot=False)


CRAG, TILES = ('5f574d', '4f4841', '6d6458', '453f39', '574c42'), ('a08a6c', '8c8168', 'b09a7c', '7f8272', '9f7c64', '95866f')
# Calle 52, right: retaining wall of dark field stones with a white coping and an iron fence, up to a house with the same stone on its ground floor.
for s0, s1, low_, high_ in ((12.6, 24, 1, 2.3), (24, 43, 2.3, 3.2)):
    low_wall(B, MURO, s0, s1, (low_, high_), .34, '8b8477', over=True), rubble(B, MURO, s0, s1, (low_, high_), -1, CRAG)
    low_wall(B, MURO, s0, s1, (low_+.12, high_+.12), .46, 'dcd9cf', (low_, high_), over=True)
for s, a_, b_ in ((12.5, -.05, 1.16), (42.8, 3.25, 4.7)):                       # low white pier at the corner, tall one at the house
    x, z, h, a = spot(B, s, MURO(s))
    Q(muros, x, z, h, a).box(('Concrete', 'dedcd4'), -.24, .24, -.24, .24, a_, b_)
block(B, [(43, 8.9), (47.2, 8.9), (47.2, 12.5), (43, 12.5)], 6.4, 'd9d6cc'), low_wall(B, 9, 43.05, 47.15, 3.5, .3, '8b8477'), rubble(B, 9, 43.05, 47.15, 3.5, -1, CRAG, .3)
x, z, h, a = spot(B, 45.4, 8.8)
Q(muros, x, z, h, a).box(DARK, -.65, .65, 0, .09, 1.35, 1.95, foot=True)
low_wall(None, 0, 43, 0, 3.3, .3, '5f574d', pts=[B.at(42.95, 8.4)[0], B.at(42.95, 9.3)[0]], over=True)   # return that closes the corner with the house
# Calle 52, left: wall clad with square tiles round a service doorway, planted on top, and the steps of the portico beside it.
block(B, [(23.9, -10.2), (25.2, -7.6), (26.5, -6.4), (31.6, -6.4), (31.6, -13.4), (23.9, -13.4)], 3.3, '9c8c74'), block(B, [(31.6, -8), (38.2, -8), (38.2, -13.4), (31.6, -13.4)], 2.2, '3c3a36')
block(B, [(31.6, -6.4), (38.2, -6.4), (38.2, -13.4), (31.6, -13.4)], 3.3, '9c8c74', 2.2), block(B, [(38.2, -6.4), (41.8, -6.4), (41.8, -10.7), (38.2, -10.7)], 3.3, '9c8c74'), block(B, [(41.8, -6.2), (42.1, -6.2), (42.1, -10.7), (41.8, -10.7)], 3.6, 'dcd6d0')
for path, foot, tall in (([(26.5, -6.4), (29, -6.4), (31.6, -6.4)], 0, 3.3), ([(31.6, -6.4), (35, -6.4), (38.2, -6.4)], 2.2, 1.1), ([(38.2, -6.4), (41.8, -6.4)], 0, 3.3), ([(25.2, -7.6), (26.5, -6.4)], 0, 3.3), ([(23.9, -10.2), (25.2, -7.6)], 0, 3.3), ([(23.9, -13.4), (23.9, -10.2)], 0, 3.3)):
    stone_face(B, 0, 0, 0, tall, 1, TILES, 0, .37, [B.at(*q)[0] for q in path], foot, 0, .025)
block(B, [(31.65, -6.5), (34.2, -7.7), (34.2, -7.8), (31.65, -6.6)], 2.1, 'e1dfd8'), block(B, [(36.6, -7.7), (38.15, -6.5), (38.15, -6.6), (36.6, -7.8)], 2.1, 'e1dfd8')
hedge(B, -7.2, 27.2, 41.4, 3.25, .8, .7, True)
block(B, [(19.2, -5.1), (22.4, -5.1), (22.4, -6.1), (19.2, -6.1)], .9, '8f8069'), block(B, [(19.4, -5.27), (22.2, -5.27), (22.2, -5.93), (19.4, -5.93)], .93, '5f6b3a')
for path in ([(22.4, -5.1), (19.2, -5.1)], [(19.2, -5.1), (19.2, -6.1)], [(22.4, -6.1), (22.4, -5.1)], [(19.2, -6.1), (22.4, -6.1)]):   # clad planter at the kerb
    stone_face(B, 0, 0, 0, .9, -1, TILES, 0, .42, [B.at(*q)[0] for q in path], 0, 0, .025)
for s, v, tall in ((20, -5.5, 3.8), (20.9, -5.6, 4.6), (21.7, -5.5, 4.1)):
    tree(flora.palm, B, s, v, lift=.9, height=tall, reach=1.7, fronds=9)
low_wall(B, -5.05, 33.6, 36.8, .13, .18, 'd9a520', part=setos), low_wall(None, 0, 0, 0, .16, .18, 'd9a520', part=setos, pts=[B.at(*q)[0] for q in ((40.2, -5.1), (41.1, -5.3), (42, -6.1))]), low_wall(B, -7.6, 34.2, 36.6, .14, .12, 'd9a520', part=setos)
(px, pz), (qx, qz) = [B.at(s, edge(B, 1)(s))[0] for s in (27.5, 29.5)]
slant = hypot(qx-px, qz-pz)
slant = (qx-px)/slant, (qz-pz)/slant                                            # the kerb runs askew to the axis here
x, z, h, a = spot(B, 28.5, edge(B, 1)(28.5)+.5)
a = slant if slant[0]*a[0]+slant[1]*a[1] > 0 else (-slant[0], -slant[1])
slant = a
# raised chamber at the kerb with a dark lid
Q(muros, x, z, h, a).box(CONC, -1.1, 1.1, -.38, .38, -.05, .34), Q(muros, x, z, h, a).box(DARK, -.7, .7, -.16, .2, .34, .38)
stair(B, 19.4, 23.6, -12.2, -13.9, 5, 'b5afa2')
low_wall(B, -12.3, 12.8, 19.2, 1, .22, 'b9a98d')
for w in (1.45, 1.9):
    muros.tube(STEEL, [(*(p := B.at(s, -12.3)[0]), acera(*p)+w) for s in (12.8, 16, 19.2)], .025, 4)
# Calle 52, right, before Calle Aquilino: smooth slabs under a dark coping and a thick hedge, steps beside them, and the white ramp wall with its yellow foot.
block(A, [(131.4, 10.6), (139, 10.6), (139, 12.3), (131.4, 12.3)], 2.15, 'b3a48b'), block(A, [(131.35, 10.54), (139.05, 10.54), (139.05, 12.3), (131.35, 12.3)], 2.3, '4a4640', 2.15)
hedge(A, 11.3, 131.8, 138.7, 2.25, 1.1, .9, True)
low_wall(None, 0, 131.2, 0, 1.6, .16, 'dedbd2', pts=[A.at(131.25, 10.5)[0], A.at(131.25, 13.2)[0]]), low_wall(None, 0, 131.2, 0, .38, .2, 'd39a2a', pts=[A.at(131.25, 10.48)[0], A.at(131.25, 13.2)[0]])
for s in (124.9, 124.2):                                                        # pillars on the other side of the ramp
    x, z, h, a = spot(A, s, 9)
    f = Q(muros, x, z, h, a)
    f.box(('Concrete', 'd39a2a'), -.19, .19, -.19, .19, -.05, .6), f.box(('Concrete', 'd6d3ca'), -.19, .19, -.19, .19, .6, 1.1), f.box(('Concrete', '3c3a36'), -.22, .22, -.22, .22, 1.1, 1.18)
# White walls, gates and the corrugated side of the lot before the restaurant.
low_wall(B, 9.05, 47.25, 48.1, 1.65, .1, WHITEWALL), low_wall(B, 9.35, 48.1, 49.2, 1.6, .06, '26282a'), low_wall(B, 9.05, 49.2, 50.2, 1.65, .1, WHITEWALL), low_wall(B, 9.15, 50.3, 52.2, 2.05, .4, '4a6a55'), low_wall(B, 9.15, 50.28, 52.22, .22, .46, 'c9c5b8'), low_wall(B, 9.25, 62, 67.4, 1.9, .2, 'cfcabd')
low_wall(B, 9.6, 93, 94.9, 1.4, .15, 'b9a98d'), hedge(B, 9.2, 92.6, 95, 0, .6, 1)
low_wall(None, 0, 120.7, 0, 1.5, .18, 'c9b9a0', pts=[B.at(120.9, 9)[0], B.at(120.9, 13.4)[0]])
low_wall(None, 0, 203.6, 0, 1.55, .2, 'e4e3dd', pts=[B.at(203.7, -7.6)[0], B.at(203.9, -11.8)[0]])
low_wall(B, -8.3, 104.8, 108.6, 1.9, .14, 'c2a79d')
low_wall(B, -8.9, 128.9, 134.8, 2, .16, 'cfccc4')
low_wall(B, -9.4, 239.2, 240, .9, .3, '8f8674')
for s in (212.1,):                                                              # blue pipe railing on the hotel's ramp
    for v in (7, 12.6):
        x, z, h, a = spot(B, s, v)
    for w in (.5, .95):
        muros.tube(('Metal', '3a6cab'), [(*(p := B.at(211.2, v)[0]), acera(*p)+w) for v in (6.6, 9, 11.4)], .03, 4)
        muros.tube(('Metal', '3a6cab'), [(*(p := B.at(214.6, v)[0]), acera(*p)+w) for v in (6.6, 9, 11.4)], .03, 4)
# Ramp wall and planters before the portico and the clinic.
low_wall(None, 0, 50, 0, .9, .2, 'b9b2a6', pts=[A.at(53.9, -7)[0], A.at(53.9, -14.4)[0]]), low_wall(None, 0, 0, 0, .92, .23, 'd9a520', part=setos, pts=[A.at(53.9, -6.9)[0], A.at(53.9, -7)[0]])
low_wall(A, -8.3, 61.6, 67.8, .55, .25, 'b3ab9d'), hedge(A, -8.3, 61.8, 67.6, .45, .4, .6)
hedge(A, -6.7, 35, 41, .06, 1.7, .75, True)
for s in (34.8, 38.5):
    x, z, h, a = spot(A, s, -7.7)
    flora.heliconia(scene, setos, x, z, h+.05, 1.3)
stair(G, 67, 69.8, 7.2, 8.6, 4, 'c9bba8')
stair(A, 139.3, 141.4, 9.2, 11, 4, '8d8478')
x, z, h, a = spot(A, 153.1, 10.2)                                                  # planter under the street clock
Q(muros, x, z, h, a).box(('Concrete', 'c0b29a'), -.65, .65, -.6, .6, -.05, .95), Q(muros, x, z, h, a).box(('Concrete', '4a4640'), -.68, .68, -.63, .63, .95, 1.05)
flora.shrub(scene, setos, x, z, h+1, .75)
for path in ([(152.1, 12.3), (151.9, 9.5), (151.75, 7.2)], [(83.4, -5.3), (83.3, -7), (83.6, -9.7)], [(63.6, -5), (61.6, -5.65), (60.6, -7.2), (60.25, -8.8), (60.25, -9.7)]):   # yellow kerbs that divide a walk or a drive from the forecourt beside it
    low_wall(None, 0, 0, 0, .14, .16, 'd9a520', part=setos, pts=[A.at(*p)[0] for p in path], over=True)
low_wall(None, 0, 0, 0, .15, .18, 'd9a520', part=setos, pts=[B.at(*p)[0] for p in ((133.1, 5.75), (132.95, 7.4), (132.5, 9.8), (132.2, 15.8))])
low_wall(None, 0, 0, 0, 2.3, .16, 'c4c2ba', pts=run(B, 13.2, 136, 178.6, 9))                                # pale wall behind a row of thin stems
for i in range(26):
    s_ = 136.8+1.6*i+rng.uniform(-.4, .4)
    x, z, h, a = spot(B, s_, 12.3+rng.uniform(-.35, .35))
    for k in range(3):
        setos.tube(('Foliage', '6f6a55', 'bark'), [(x+rng.uniform(-.2, .2), z+rng.uniform(-.2, .2), h-.05), (x+rng.uniform(-.7, .7), z+rng.uniform(-.7, .7), h+3.9)], .035, 3)
    if i % 2:
        flora.shrub(scene, setos, x, z, h+rng.choice((0, 2.2, 2.9)), 1.3)
# Seawaves: clipped hedges, pale benches and planters before the forecourt.
hedge(B, -9.6, 170.8, 183, .06, 1.2, .7), hedge(B, -9.6, 190, 193.2, .06, 1.2, .8)
for s in (184.4, 187.4):
    x, z, h, a = spot(B, s, -8)
    Q(muros, x, z, h, a).box(('Concrete', '9d9a91'), -1, 1, -.42, .42, -.03, .48)
for c, s0, s1, v, wide, tall in ((B, 216.4, 229.8, 7.2, 1.6, .75), (B, 216.4, 229.8, 9.2, 1.4, 1), (B, 206.8, 210.2, 9.6, 1.6, .8), (E, 58.3, 61.9, 9.2, 3.2, .6), (E, 52, 54.1, 8.7, 3.2, .55), (G, 70.8, 74.4, 8, .6, .8), (E, 137.6, 143.2, 8.7, .6, .8)):
    hedge(c, v, s0, s1, .05, wide, tall, tall < 1.5)
for c, s, v, size in ((B, 204.6, -5.3, .4), (B, 206.2, -5.3, .45), (B, 224.6, -5.4, .35), (B, 226.6, -5.4, .4), (B, 228.4, -5.3, .4), (B, 192, -5.3, .55), (B, 193.6, -5.2, .5), (B, 142.9, -5.2, .8), (A, 124.3, -6.4, .6), (E, 91.8, -5.4, .7), (E, 93.6, -5.4, .8), (E, 95.2, -5.4, .6),
                      (A, 8.7, 7.3, .8), (A, 28.2, 9.4, .5), (A, 29.4, 9.4, .55), (A, 30.6, 9.4, .5), (A, 33.6, 9.6, .5), (E, 8.9, 10, .4), (G, 66, 5.5, 1.2), (E, 94.5, 7.7, .6), (E, 96.2, 7.7, .5), (C, 13.2, 7.5, .5), (C, 26.4, 7.3, .5), (C, 114.6, 6.1, .8), (C, 116.8, 6.1, .7), (C, 119, 6.1, .85), (C, 121.2, 6.1, .7), (C, 123.4, 6.1, .8), (B, 121.2, -7.9, .5), (B, 128.2, -8.2, .7), (B, 109.6, -8, .8), (A, 95.8, -7.4, .7)):
    x, z, h, a = spot(c, s, v)
    if walk.contains(Point(x, z)):
        flora.shrub(scene, setos, x, z, h+.05, size)
# Paved island at the start of Avenida 3a Sur: tall beige planter and a green cabinet at its back.
x, z, h, a = spot(E, 14.9, 12.4)
Q(muros, x, z, h, a).box(('Concrete', 'b9ab97'), -.9, .9, -.7, .7, -.05, 1.9)
flora.shrub(scene, setos, x, z, h+1.85, .9)
x, z, h, a = spot(E, 12.9, 12.5)
Q(muros, x, z, h, a).box(('Metal', '4f7a48'), -.6, .6, -.4, .4, -.05, 1.7)
# Avenida 3a Sur. Plain grey wall where the photos show a painted one, the dark fence beside it, and the blank wall
# of a low unmapped building at the corner with its white ramp wall.
low_wall(E, 10.4, 69.4, 81.5, 2.2, .18, '8f908d'), low_wall(E, 10.4, 62.6, 69.2, 2.1, .08, '2f3233')
for thick_, tall_, code_ in ((6.2, 4.2, 'aaa08f'), (6.4, .32, '4d4b47')):
    low_wall(None, 0, 97.6, 0, tall_, thick_, code_, -.7, pts=[E.at(97.6, 12.4)[0], E.at(107.4, 12.4)[0]])
low_wall(E, 8.9, 94.6, 97.2, .9, .25, 'dcd6c8')
low_wall(E, 9.3, 112, 126.6, .5, .25, '5f7f6a', part=setos), hedge(E, 9.35, 112.4, 126.2, .4, .5, .6, True)
# Planters of raw concrete and steps between them, straight on the kerb.
for s0, s1 in ((6.9, 10.7), (22, 27)):
    low_wall(E, -6.95, s0, s1, 1.25, .55, 'a19a8d'), hedge(E, -6.95, s0+.15, s1-.15, 1.15, .6, .6, True)
stair(E, 5.3, 6.8, -6.65, -7.5, 4, 'a59e90'), stair(E, 10.8, 12.9, -6.65, -7.5, 4, 'b9ae9c'), stair(E, 17.6, 21.8, -6.65, -7.5, 4, 'a59e90')
low_wall(E, -7.55, 13, 17.5, .8, .16, 'd0cabd', part=setos)
# Planter of rough brick on the red island of the casino.
x, z, h, a = spot(D, 8, -6.85)
f = Q(muros, x, z, h, a)
f.box(('Concrete', '9a6650'), -1.5, 1.5, -.45, .45, 0, .95), f.box(('Concrete', '5d4a38'), -1.38, 1.38, -.33, .33, .95, .97)
for u in (-.9, 0, .9):
    flora.heliconia(scene, setos, *shift((x, z), a, u), h+.9, 1.1)

# Box of cast concrete with a lid, and the long slatted chamber on Calle 52.
x, z, h, a = spot(B, 103.1, -5.9)
f = Q(muros, x, z, h, a)
f.box(CONC, -1.5, 1.5, -1.45, 1.45, -.05, .45), f.box(PALE, -.6, .6, -.5, .5, .45, .58), f.box(DARK, -.12, .12, -.03, .03, .58, .62)
x, z, h, a = spot(B, 132, -5.3)
f = Q(muros, x, z, h, a)
f.flat(CONC, [(-2.5, -1.5), (2.5, -1.5), (2.5, 1.5), (-2.5, 1.5)], .016)
for v in (-.95, 0, .95):                                                        # three dark slots, flush with the walk, and the pale slabs laid across them
    f.flat(('Metal', '2b2a28'), [(-2.3, v-.3), (2.3, v-.3), (2.3, v+.3), (-2.3, v+.3)], .026)
    for j in range(8):
        f.flat(('Concrete', '8d897f'), [(-2.16+.58*j, v-.3), (-1.86+.58*j, v-.3), (-1.86+.58*j, v+.3), (-2.16+.58*j, v+.3)], .034)

# Furniture ------------------------------------------------------------------------------------------
postes = scene.part('Mobiliario', 'Mid Postes de alumbrado')
altos = [scene.part('Mobiliario', 'Mid Postes de '+name) for name in ('la Calle 52 este', 'la Calle 52 oeste', 'Ricardo Arias', 'la Avenida 3a', 'Beatriz Cabal')]
cables, muebles = scene.part('Mobiliario', 'Near Cables'), scene.part('Mobiliario', 'Near Mobiliario')
WOOD, GOLD = ('Concrete', '6a5340'), ('Metal', 'd9a520')


def metal(code):
    return 'Metal', code


def set_(make, c, s, v, r=.25, part=None, **options):
    x, z, h, a = spot(c, s, v)
    if not walk.contains(Point(x, z)) or not clear.take(x, z, r):
        print('no room', getattr(make, '__name__', ''), s, v)
        return
    make(part or muebles, x, z, h, a, **options)
    scene.counts[getattr(make, '__name__', 'pieza')] += 1


def street_lamp(part, x, z, h, a, tall=8):
    kit.light_pole(part, x, z, h, a, tall)


def utility(part, x, z, h, a, wood=False, foot='d9a520', tall=10.5, high=1.6, block=False, pipes=()):
    """Concrete or wooden pole with two crossarms."""
    f = Q(part, x, z, h-.05, a)
    if wood:
        f.lathe(WOOD, [(.17, 0), (.11, tall)], 7)
        for w, m in ((tall-.4, .95), (tall-1.3, .8)):
            f.box(('Concrete', '54443a'), -.06, .06, -m, m, w, w+.11, foot=True)
            for v in (-m+.1, -m*.4, m*.4, m-.1):
                f.panel(('Concrete', 'd8d4c8'), '-u', -.062, v-.05, v+.05, w+.11, w+.27)
    else:
        kit.utility_pole(part, x, z, h-.05, tall, a)
    f.box(DARK, -.045, .045, -.42, .42, 7.55, 7.63, foot=True)
    if foot:
        f.lathe(metal(foot), [(.235, 0), (.215, high)], 8, cap=False)
    if block:
        f.box(GOLD, -.38, .38, -.38, .38, 0, .5)
    for i, code in enumerate(pipes):                                            # conduits strapped to the pole
        f.lathe(metal(code), [(.07, 0), (.06, 4.4+.5*i)], 6, u=-.2+.2*i, v=.25)


def drum(part, x, z, h, a, u=.42):
    """Pole-mounted grey transformer."""
    Q(part, x, z, h, a).lathe(metal('a3a8a8'), [(.02, 6.9), (.24, 6.9), (.26, 7), (.26, 7.75), (.2, 7.85), (0, 7.88)], 9, u=u, cap=False)


def coil(part, x, z, h, a, r=.34):
    """Spare cable rolled up under the crossarm."""
    Q(part, x, z, h, a).bend(BLACK, [(r*cos(tau*i/9), r*sin(tau*i/9)) for i in range(10)], .035, 4)


def sign(part, x, z, h, a, color='d8d6ce', shape='plate'):
    """Blank plate on a thin post."""
    if shape == 'plate':
        f = Q(part, x, z, h, a)
        f.lathe(GREY, [(.03, 0), (.03, 2.75)], 5)
        for u, n in ((-.032, '-u'), (.032, '+u')):
            f.panel(metal(color), n, u, -.24, .24, 1.95, 2.7)
    else:
        kit.sign_post(part, x, z, h, a, color=color, shape=shape)


def stand(part, x, z, h, a, color='e2e0d8'):
    """Small portable plate on a round foot, left blank."""
    f = Q(part, x, z, h, a)
    f.lathe(metal('8c9093'), [(.2, 0), (.2, .07), (.025, .09), (.025, .95)], 7, cap=False)
    f.box(metal(color), -.02, .02, -.2, .2, .85, 1.35, foot=True)


def easel(part, x, z, h, a, color='d8d6ce'):
    """Folding pavement board, left blank."""
    f = Q(part, x, z, h, a)
    f.box(metal(color), -.16, -.12, -.3, .3, 0, .95), f.box(metal(color), .12, .16, -.3, .3, 0, .95), f.box(metal(color), -.16, .16, -.3, .3, .95, .99)


def panel_sign(part, x, z, h, a, color='c5c9c6', wide=1.4, tall=3.2):
    """Free-standing panel of a business, left blank."""
    f = Q(part, x, z, h, a)
    f.box(metal('6d7174'), -.14, .14, -wide/2-.06, wide/2+.06, -.02, .35)
    f.box(metal(color), -.12, .12, -wide/2, wide/2, .35, tall, foot=True)


def hydrant(part, x, z, h, a, color='b0392b'):
    red = metal(color)
    f = Q(part, x, z, h, a)
    f.lathe(red, [(.17, 0), (.17, .05), (.11, .07), (.11, .52), (.15, .55), (.14, .63), (.05, .74), (0, .77)], 8, cap=False)
    for k in (1, -1):
        f.bend(red, [(k*.08, .42), (k*.2, .42)], .055, 6)


def pipe(part, x, z, h, a, tall=.95, color='d9a520', thick=.07):
    Q(part, x, z, h, a).lathe(metal(color), [(thick, 0), (thick, tall)], 7)


def flex(part, x, z, h, a):
    """Yellow flexible post with two pale bands."""
    f = Q(part, x, z, h, a)
    f.lathe([GOLD, GOLD, metal('ece9df'), GOLD, metal('ece9df')], [(.11, 0), (.045, .05), (.04, .5), (.04, .56), (.04, .64), (.04, .7)], 7)


def stop(part, x, z, h, a, wide=.85, color='d9a520'):
    """Wheel stop between two bay lines."""
    Q(part, x, z, h, a).box(metal(color), -wide, wide, -.08, .08, -.01, .13)


def case(part, x, z, h, a, color='6d7f71', wide=.62, tall=1.5):
    """Utility cabinet with two doors on a plinth."""
    f = Q(part, x, z, h, a)
    f.box(CONC, -wide, wide, -.34, .34, -.02, .12)
    f.box(metal(color), -wide+.05, wide-.05, -.28, .28, .12, tall, foot=True)
    for u in (-wide/2, wide/2):
        f.panel(metal(blend(color, 'ffffff', .12)), '+v', .283, u-wide/2+.08, u+wide/2-.08, .2, tall-.1)


def old_lamp(part, x, z, h, a, color='2e3236', tall=4.6, mast=None):
    """Slim black lamp with a fluted foot and two lanterns."""
    f, dark_ = Q(part, x, z, h, a), metal(color)
    f.lathe([dark_]*4+[metal(mast or color)], [(.2, 0), (.2, .12), (.1, .3), (.08, .9), (.055, 1), (.045, tall)], 7)
    if not mast:
        f.box(dark_, -.03, .03, -.5, .5, tall-.5, tall-.44, foot=True)
    for v in (0,) if mast else (-.5, .5):
        f.lathe([dark_, metal('efe9d4'), dark_], [(.03, tall-.5), (.09, tall-.44), (.15, tall-.1), (.03, tall+.06)], 6, v=v)


def clock(part, x, z, h, a):
    """Street clock on a post: round case with two plain dials and hands."""
    f, dark_ = Q(part, x, z, h, a), metal('25302c')
    f.lathe(dark_, [(.22, 0), (.22, .15), (.11, .35), (.08, 1), (.07, 3.1), (.12, 3.2)], 8)
    ring = [(.46*cos(tau*i/14), 3.68+.46*sin(tau*i/14)) for i in range(14)]
    for k, n in ((1, 1), (-1, -1)):
        place = lambda u, v, w: (*shift((x, z), a, u, v), h+w)
        face = [place(k*.1, v, w) for v, w in ring]
        part.face(dark_, *(face if k > 0 else reversed(face)))
        dial = [place(k*.106, v*.84, 3.68+(w-3.68)*.84) for v, w in ring]
        part.face(metal('ece8dc'), *(dial if k > 0 else reversed(dial)))
        for dv, dw in ((.02, .3), (.2, -.1)):
            hand = [place(k*.112, *p) for p in ((-.018, 3.68), (.018, 3.68), (dv+.018, 3.68+dw), (dv-.018, 3.68+dw))]
            part.face(metal('25302c'), *(hand if k > 0 else reversed(hand)))
    for i in range(14):
        p, q = ring[i-1], ring[i]
        part.face(dark_, place(-.1, *p), place(-.1, *q), place(.1, *q), place(.1, *p))


def booth(part, x, z, h, a):
    """Parking booth with glass drawn as dark panels."""
    f = Q(part, x, z, h, a)
    f.box(metal('d8d6ce'), -.7, .7, -.6, .6, 0, 2.3), f.box(metal('5b6063'), -.82, .82, -.72, .72, 2.3, 2.42, foot=True)
    for n, u in (('+v', .603), ('-v', -.603)):
        f.panel(metal('2d3a40'), n, u, -.58, .58, 1, 2)
    for n, u in (('+u', .703), ('-u', -.703)):
        f.panel(metal('2d3a40'), n, u, -.48, .48, 1, 2)


def boom(part, x, z, h, a, reach=3.4):
    """Parking barrier, lowered along the street."""
    f = Q(part, x, z, h, a)
    f.box(metal('d9a520'), -.16, .16, -.2, .2, 0, 1)
    for i in range(6):
        f.box(metal('e6e3d8' if i % 2 else 'b0392b'), .16+i*reach/6, .16+(i+1)*reach/6, -.03, .03, .84, .93, foot=True)


def meter_box(part, x, z, h, a, color='2f6f7c'):
    """Pair of blue steel poles with a cross plate."""
    f = Q(part, x, z, h, a)
    for u in (-.16, .16):
        f.lathe(metal(color), [(.07, 0), (.06, 5.2)], 6, u=u)
    f.box(metal('e2e0d8'), -.5, .5, -.03, .03, 4.3, 5, foot=True)


# Utility poles with cable bundles: axis, station, offset, options.
W_ = dict(wood=True, foot=None)
ROWS = [[(A, 24.5, 6.6, dict(foot=None)), (A, 52.2, 6.3, dict(foot=None)), (A, 84.6, 7.5, dict(foot=None)), (A, 97.2, 6.6, dict(W_)), (A, 130.9, 6.4, dict(foot=None))],
        [(B, 18, 8, dict(foot=None)), (B, 46.5, 7.5, W_), (B, 69, 8.4, W_), (B, 116.2, -5.3, dict(foot='9aa39b', high=.6)), (B, 142, 6.5, dict(foot='8fa08f', high=1)), (B, 176, 6.6, dict(foot=None)), (B, 229.9, -7.6, W_)],
        [(C, 21, 7.1, dict(W_, pipes=('b9bdbd',))), (C, 61.6, 5.9, W_), (C, 97.2, 5.6, dict(wood=True, block=True, pipes=('d9a520', 'd9a520'))), (C, 132.4, -4.1, dict(foot=None, pipes=('c8622c',)))],
        [(E, 38.4, 7.2, dict(foot=None)), (E, 66, 8.6, dict(W_)), (E, 128.5, -7, dict(wood=True, block=True, pipes=('7f9fc0',))), (E, 160, -6.4, dict(foot=None))],
        [(G, 7.6, -6.6, W_), (G, 38.6, -7, W_), (G, 63, 5.4, W_), (G, 83.6, 5.4, dict(foot=None))]]
for row, mast in zip(ROWS, altos):
    tops = []
    for c, s, v, options in row:
        x, z, h, a = spot(c, s, v)
        if not walk.contains(Point(x, z)) or clear.hits(x, z, .2):
            print('pole', s, v)
        utility(mast, x, z, h, a, **options)
        clear.add(x, z, .4)
        scene.counts['postes'] += 1
        tops.append((x, z, h, a))
    first = tops[0][3]
    for v, w, r, sag in ((-.65, 10.1, .012, .5), (.65, 10.1, .012, .6), (-.4, 7.66, .02, .75), (.42, 7.66, .016, .9), (.05, 7.66, .028, .8), (-.28, 6.5, .034, 1), (.2, 6.4, .03, 1.2)):
        kit.wires(cables, [(*shift((x, z), a, 0, v if a[0]*first[0]+a[1]*first[1] > 0 else -v), h+w) for x, z, h, a in tops], sag, r)
for c, s, v in ((C, 61.6, 5.9), (C, 97.2, 5.6), (C, 132.4, -4.1)):
    x, z, h, a = spot(c, s, v)
    drum(altos[2], x, z, h, a), drum(altos[2], x, z, h, a, -.42)
x, z, h, a = spot(C, 130.9, -4.6)                                               # cabinet of the underground cable beside the last pole
Q(muebles, x, z, h, a).box(CONC, -.85, .85, -.45, .45, -.05, .14), Q(muebles, x, z, h, a).box(metal('7d8a80'), -.7, .7, -.33, .33, .14, 1.35)
# Second pole on the left of Calle Ricardo Arias, with its transformers.
x, z, h, a = spot(C, 103.4, -5.9)
utility(altos[2], x, z, h, a, foot=None, tall=9), drum(altos[2], x, z, h, a), drum(altos[2], x, z, h, a, -.42)
clear.add(x, z, .4)
for c, s, v, w in ((A, 24.5, 6.6, 6.4), (B, 116.2, -5.3, 6.1), (C, 61.6, 5.9, 6.2), (C, 21, 7.1, 6.3), (G, 38.6, -7, 6.2)):
    x, z, h, a = spot(c, s, v)
    coil(cables, *shift((x, z), a, rng.uniform(.3, .6), .25), h+w, a)
for c, s, v, tall in ((A, 5.4, 6.7, 8), (A, 85.2, -6.6, 8), (A, 112, -6.5, 8.5), (A, 143.6, -7.4, 9), (B, 203.8, -7, 8.5), (B, 143.7, -6, 8.5), (B, 178.6, -6.8, 8.5), (E, 9.2, 9, 8.5), (E, 134, 6.6, 8), (C, 15.5, 7.1, 8)):
    set_(street_lamp, c, s, v, .2, postes, tall=tall)
for c, s, v in ((D, 26.35, -7.8), (D, 31.9, -7.9), (D, 12.6, 7.4), (G, 18.2, 5.4), (G, 28, 5.6), (G, 54.6, 5)):
    set_(old_lamp, c, s, v, .2, mast='e2dfd6' if c is D and s > 20 else None)
for c, s, v in ((G, 60.6, 5.1), (D, 37.2, 4.3)):
    set_(meter_box, c, s, v, .2, color='5b87a8')
set_(pipe, D, 38.1, 4.4, .1, tall=8.5, color='a9a69d', thick=.13)
set_(pipe, E, 68.9, 9.6, .1, tall=8.5, color='24406a', thick=.06)                 # bare mast beside the dark fence
set_(booth, A, 58.6, 11.2, .8), set_(boom, A, 60.2, 9.4, .2)
for s in (55.2, 62.6, 63.6, 69.6):
    set_(pipe, A, s, 7.4, .1, tall=.85, color='3a6cab')
x, z, h, a = spot(A, 153.5, 10)                                                  # the clock stands in its planter
clock(muebles, x, z, h+.9, a)
for s, v in ((83.8, -8.9), (84.1, -5.9)):                                       # two bare dark posts at the corner
    set_(pipe, A, s, v, .1, tall=5.2, color='2f3234', thick=.05)
# Timber terrace with a light roof on thin posts.
for s in (79.7, 81.1, 82.6, 84):
    for v in (7.9, 9.9):
        x, z, h, a = spot(A, s, v)
        Q(muebles, x, z, h, a).box(BLACK, -.04, .04, -.04, .04, 0, 3.05)
x, z, h, a = spot(A, 81.85, 8.9)
Q(postes, x, z, h, a).box(metal('4b4d4c'), -2.5, 2.5, -1.25, 1.2, 3.05, 3.2, foot=True)
# Yellow posts: along the kerb of Seawaves they stand in the gutter.
for i in range(17):
    s = 149.6+2.43*i
    (x, z), a = B.at(s, -3.62)
    flex(muebles, x, z, finish(x, z), a)
    scene.counts['postes flexibles'] += 1
for c, s, v in ((B, 140.6, -5.5), (B, 203.2, -6.8), (B, 134.4, 6.6), (B, 54.1, 7.4), (B, 53.5, 8.5), (E, 48.4, 6.6), (E, 50.8, 6.6), (A, 54, 6.5), (C, 92, 5.6), (C, 94, 5.6), (A, 131.2, -5.6)):
    set_(pipe, c, s, v, .1)
for s in (37.4, 38.6, 39.9):                                                    # three posts on the dropped strip of the green forecourt
    x, z, h, a = spot(B, s, -5.25)
    Q(muebles, x, z, h, a).lathe(GOLD, [(.055, -.05), (.055, 1.05)], 7)
for c, s, v in ((A, 85.9, -7),):
    set_(pipe, c, s, v, .1, tall=.8, color='a9a69d', thick=.12)
for s, v in ((25, 6.5), (24.1, 6.5), (24.2, 7.3), (24.9, 7.3)):                 # pale stakes round the concrete pole
    x, z, h, a = spot(A, s, v)
    Q(muebles, x, z, h, a).box(('Concrete', 'bf9a6a'), -.05, .05, -.05, .05, -.05, 1.35)
p, q = A.at(25.7, 6.6)[0], A.at(27, 6.7)[0]                                     # old wooden pole beside it, leaning along the street, with an orange foot
foot_ = acera(*p)
altos[0].tube(WOOD, [(*p, foot_-.1), (*q, foot_+7.6)], [.16, .1], 7), altos[0].tube(metal('b98250'), [(*p, foot_), (p[0]+(q[0]-p[0])*.17, p[1]+(q[1]-p[1])*.17, foot_+1.3)], [.18, .17], 7)
(x, z), a = E.at(92.6, 22.6)                                                    # wooden pole on the side street behind the blank box
utility(altos[3], x, z, ground(x, z) if not walk.contains(Point(x, z)) else acera(x, z), a, wood=True, foot=None, tall=9.5)
for c, v, stops in ((A, 13, ()), (A, 12.9, (15, 18.4, 21.8)), (B, -10.6, (47.5, 50.5, 53.5, 56.5, 59.5, 62.5, 65.8, 69.2, 72.7, 76.2)), (B, 12.3, (99, 101.5, 103.9, 106.2)), (B, 11.9, (191, 193.8, 196.7)), (E, 12.3, (20.4, 23, 25.3, 27.6)), (E, -12.9, (135.5, 138.5, 148.9, 154.5)), (C, 11.2, (135.5, 141.5, 147.5, 153.5, 159.5, 165.5)), (G, 11, (34.2, 36.8, 39.4, 42))):
    for s in stops:
        set_(stop, c, s, v, .1)
for s, v in ((21, 9), (23.5, 9), (26, 9)):                                     # black and yellow stops on the lattice
    x, z, h, a = spot(D, s, v)
    if not solid.contains(Point(x, z)):
        for i in range(4):
            Q(muebles, x, z, h, a).box(GOLD if i % 2 else BLACK, -.6+.3*i, -.3+.3*i, -.08, .08, 0, .12)
x, z, h, a = spot(B, 30.75, -5.18)                                              # yellow block on the kerb, with three posts standing on it
Q(muebles, x, z, h, a).box(GOLD, -2.75, 2.75, -.16, .16, -.05, .26)
for u in (-1.8, .2, 2.3):
    Q(muebles, x, z, h, a).lathe(GOLD, [(.06, .26), (.06, 1.06)], 7, u=u)
for c, s, v, color in ((A, 14.8, 7.9, 'e2e0d8'), (A, 21.6, 7.6, 'e2e0d8'), (B, 57.2, -8.9, 'd9a520'), (B, 60.8, -8.7, 'd9a520'), (B, 65, -9.2, 'd9a520'), (B, 117.4, 8.3, '3a6cab')):
    set_(stand, c, s, v, .15, color=color)
for c, s, v, color in ((G, 30.2, 5.5, 'd8d6ce'), (B, 99.4, 7.6, 'b9a98d')):
    set_(easel, c, s, v, .2, color=color)
set_(hydrant, A, 99, 7.6, .2, color='d9a520'), set_(hydrant, G, 82.4, 4.9, .2), set_(hydrant, C, 97, -5.9, .2, color='d9a520')
for c, s, v, color, wide, tall in ((A, 122, -6.4, '6d7f71', .7, 1.5), (B, 181.6, -7.3, '3a3d3c', .7, 1.7), (G, 57.8, 6.6, '5c8f4c', .6, 1.5), (C, 46.2, 7.05, '98a29a', .5, 1.35), (C, 176.6, -7.4, '4d5b50', 1, 1.9), (G, 47.8, -8.4, '8f9698', .5, 1.2)):
    set_(case, c, s, v, .5, color=color, wide=wide, tall=tall)
for c, s, v, color, shape in ((A, 147, -6.4, 'd8d6ce', 'plate'), (A, 154.3, 8.8, 'b0382f', 'round'), (B, 195.3, -5.1, 'd8d6ce', 'plate'), (B, 212.8, 7.2, '3f6db0', 'plate'), (A, 72, 6.5, 'd8d6ce', 'plate'), (E, 8.3, 9.4, '3f7d56', 'plate'), (E, 12.2, 8.5, 'd8d6ce', 'plate'),
                             (C, 177.5, 6.9, 'd8d6ce', 'plate'), (G, 40, -5.9, 'd8d6ce', 'plate'), (B, 201.9, 12.4, '3f6db0', 'plate'), (B, 205.4, 12.4, '3f6db0', 'plate')):
    set_(sign, c, s, v, .15, color=color, shape=shape)
set_(panel_sign, E, 88, -6.2, .3, color='c9d2cf'), set_(panel_sign, B, 237.4, 11.2, .5, color='c3d4e0', wide=1.5, tall=3.6)
for s in (143.8, 153.4):                                                        # low garden lights
    x, z, h, a = spot(B, s, 10.4)
    Q(muebles, x, z, h, a).box(metal('e6e3d8'), -.11, .11, -.11, .11, -.03, .42)
for s in (50.95, 51.25, 51.55):                                                 # three tall red conduits at the corner of the grey pad
    set_(pipe, G, s, -11.3, .1, tall=5.6, color='b5432f', thick=.085)
set_(kit.concrete_bench, E, 106.6, -7.6, .6)                                    # bench between two planters before the portico
for s in (105.1, 108.1):
    x, z, h, a = spot(E, s, -7.6)
    Q(muebles, x, z, h, a).box(PALE, -.3, .3, -.3, .3, -.03, .55), flora.shrub(scene, setos, x, z, h+.5, .35)
x, z, h, a = spot(G, 7.1, -5.7)                                                 # orange bin on a dark post
Q(muebles, x, z, h, a).box(DARK, -.07, .07, -.07, .07, -.03, .6), Q(muebles, x, z, h, a).box(metal('d8642c'), -.24, .24, -.18, .18, .55, 1.4, foot=True)
for s, v in ((80.4, 9.3), (82.9, 9.3)):
    set_(kit.cafe_table, A, s, v, .5, seats=3)


def fence(c, v, s0, s1, foot, tall, color, gap=.16, rails=(.12, .5, .88), part=None, thick=.03):
    """Upright bars between rails."""
    part = part or muebles
    pts = run(c, v, s0, s1, 3)
    for p, q, foot, over in zip(pts, pts[1:], mix(foot, len(pts)), mix(foot, len(pts))[1:]):
        if solid.intersects(LineString([p, q])):
            print('fence in the way', s0, s1)
            continue
        a, size = axis(p, q), hypot(q[0]-p[0], q[1]-p[1])
        f = Q(part, *p, acera(*p)+foot, a)
        rise = acera(*q)+over-acera(*p)-foot
        f.box(color, -.04, .04, -.04, .04, -.05, tall+.06)
        for t in rails:
            part.tube(color, [(*p, acera(*p)+foot+t*tall), (*q, acera(*q)+over+t*tall)], .025, 4)
        n = down(size/gap)
        for i in range(1, n):
            f.panel(color, '+v', 0, size*i/n-thick, size*i/n+thick, .03+rise*i/n, tall+rise*i/n)
    scene.counts['cercas m'] += round(s1-s0)


fence(B, MURO, 12.9, 24, (1.14, 2.42), 1.35, metal('25282a'), .3), fence(B, MURO, 24, 42.6, (2.42, 3.3), 1.35, metal('25282a'), .3), fence(B, 9.2, 52.4, 62, .05, 2.05, metal('25282a'), .17)
x, z, h, a = spot(B, 55.6, 9.1)
Q(muebles, x, z, h, a).box(metal('d8d0b4'), -.6, .6, -.02, .02, 1.2, 1.85, foot=True), fence(B, -9.35, 35.4, 37.6, 0, 2.05, metal('1f2122'), .16)
fence(A, 8.9, 105.3, 123.6, 0, 2, metal('9aa0a3'), .6, (.03, .97)), fence(A, 8.9, 95, 101, 0, 2, metal('9aa0a3'), .6, (.03, .97)), fence(A, 8.9, 101.2, 104.9, .05, 2, metal('8d867b'), .2)
for s in (101.15, 104.95):                                                      # high frame of the gate
    x, z, h, a = spot(A, s, 8.9)
    Q(muebles, x, z, h, a).box(metal('8d867b'), -.06, .06, -.06, .06, -.05, 2.85)
for w in (2.55, 2.8):
    muebles.tube(metal('8d867b'), [(*(p := A.at(s, 8.9)[0]), acera(*p)+w) for s in (101.15, 104.95)], .035, 4)
low_wall(A, -10.2, 96.4, 121, .5, .18, '989388'), fence(A, -10.2, 96.4, 121, .5, 1, metal('3b4043'), .7), fence(A, 9.9, 71.6, 77.6, 0, 1.6, metal('6d7174'), .3)
fence(A, -14, 50.2, 53.4, 0, .95, metal('4f8a63'), .2)
fence(G, -11.2, 70.6, 82, .02, .85, metal('e2e0d8'), .24)
for s in (70.6, 82):                                                            # its returns to the house
    for w in (.13, .44, .77):
        muebles.tube(metal('e2e0d8'), [(*(p := G.at(s, v)[0]), acera(*p)+w) for v in (-11.2, -12.8)], .025, 4)
# Calle Beatriz M. de Cabal, left: shop front with a tiled terrace, grey panel, low wall with mesh, double gate and a plain wall.
block(G, [(3.4, -8.2), (8.3, -8.2), (8.3, -12.6), (3.4, -12.6)], .3, 'a5583f'), block(G, [(8.5, -10.6), (19.8, -10.6), (19.8, -14), (8.5, -14)], 3.3, '5d5952'), block(G, [(8.3, -10), (20, -10), (20, -14), (8.3, -14)], 4.1, 'b9b3a0', 3.1)
x, z, h, a = spot(G, 14.15, -10.57)
f = Q(muros, x, z, h, a)
f.panel(('Concrete', 'a59a80'), '+v', 0, -5.6, 5.6, 0, .55)
for i in range(5):
    f.panel(('Metal', '39444a'), '+v', .004, -5.55+2.24*i, -3.45+2.24*i, .6, 2.6)
low_wall(G, -10.8, 20.2, 22, 2, .1, '9ea4a8'), low_wall(G, -10.8, 22, 27.2, .5, .16, 'b0aca0'), fence(G, -10.8, 22, 27.2, .5, 1.5, metal('b9bdbd'), .5, (.04, .96)), low_wall(G, -10.8, 32.5, 38, 2.1, .16, 'b5b2a8')
for s in (27.4, 29.9):
    fence(G, -10.8, s, s+2.45, .08, 1.9, metal('a9aeb0'), .5, (.02, .5, .98))
    muebles.tube(metal('a9aeb0'), [(*(p := G.at(s, -10.78)[0]), acera(*p)+.1), (*(p := G.at(s+2.45, -10.78)[0]), acera(*p)+1.95)], .025, 4), muebles.tube(metal('a9aeb0'), [(*(p := G.at(s, -10.78)[0]), acera(*p)+1.95), (*(p := G.at(s+2.45, -10.78)[0]), acera(*p)+.1)], .025, 4)
low_wall(G, -12.2, 58.4, 61.8, .9, .2, 'd6d3ca'), low_wall(G, -12.2, 61.8, 62.3, 1, .4, '8a4a35')
x, z, h, a = spot(G, 69, -10.6)
Q(muros, x, z, h, a).box(('Concrete', 'd9d6cc'), -.9, .9, -.45, .45, -.05, 1.2), flora.shrub(scene, setos, x, z, h+1.15, .8)
# Covers and grates.
for c, s, v, r in ((A, 87.9, -3.3, .33), (A, 88.9, -3.6, .33), (A, 11, -4.1, .36), (A, 47, 1.9, .34), (B, 28.4, edge(B, 1)(28.4)-.95, .36), (B, 88.3, .3, .36), (B, 154.3, .7, .38), (B, 178.3, 0, .36), (B, 236.5, -2.6, .36), (C, 9.8, -1.8, .34), (C, 92, .6, .36), (D, 6.5, 6.9, .36), (E, 41, -6, .34), (E, 94, 4.3, .3), (G, 62, -2.2, .34)):
    (x, z), a = c.at(s, v)
    kit.manhole(muebles, x, z, finish(x, z)+.016, a, r=r)
for c, s, v in ((B, 189, -5.3), (D, 12.8, 7), (G, 79.9, 5), (G, 78.6, 7.7), (B, 234.9, 8.6), (E, 50, 6.8), (A, 84.6, 7.6), (E, 90, -5.9)):
    x, z, h, a = spot(c, s, v)
    if walk.contains(Point(x, z)):
        kit.manhole(muebles, x, z, h+.014, a, r=.3)
for c, s, v, size, wide in ((A, 56.8, 4.6, 1.5, .9), (A, 87.5, -4.75, .8, .7), (A, 85, 5.6, .9, .35), (C, 1.7, 5.6, 1, .5), (D, 55.4, 3.4, .8, .8), (E, 36, 5.9, .9, .5), (G, 44.7, -3.5, .8, .6), (C, 121, 4.6, .9, .5)):
    (x, z), a = c.at(s, v)
    kit.drain(muebles, x, z, finish(x, z)+.018, a, length=size, width=wide)
(x, z), _ = B.at(28.5, edge(B, 1)(28.5)-.25)
kit.drain(muebles, x, z, finish(x, z)+.018, slant, length=1.6, width=.3)
for c, s, v, size, wide in ((A, 55, -5.75, 1.7, .8), (E, 31.6, -7.1, 5.4, .8), (A, 16.4, 6.3, .9, .45), (B, 100.6, -5, .7, .5)):
    x, z, h, a = spot(c, s, v)
    kit.drain(muebles, x, z, max(h, finish(x, z))+.018, a, length=size, width=wide)
n_ = SIDES['Méndez norte'][0]
(x, z), a = n_.at(11.3, -1.5)
kit.drain(muebles, x, z, finish(x, z)+.018, a, length=1, width=.8)
scene.build('Calle 52 Este, Calle Ricardo Arias, Avenida 3 A Sur, Avenida 3a Sur y Calle Beatriz M. de Cabal: calzadas, aceras, patios, jardines y mobiliario', 120000, 4000)
