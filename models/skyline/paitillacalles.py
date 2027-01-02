# SPDX-License-Identifier: GPL-3.0-or-later
"""Punta Paitilla · Calle Winston Churchill and Calle Roberto Lewis. Street level.

Mapped (OpenStreetMap): centre lines, side streets, building outlines.
Measured on open street photos: kerb lines, drives, islands, slab joints, humps, patches,
drains, covers, posts, planting, walls and hoardings of the Churchill loop. The cameras of
the 2024 panoramas were chained through ground features that two neighbours share. Positions
hold to about one and a half metres along and one metre across the street. Between 88 and 152 m of
the west arm the right kerb was then moved up to eight metres south-west, so that drives, steps and
garage doors of the tower with the round entrance meet. Two to five metres of that agree with the
positions stored in the photos, the rest is a choice between photos and the mapped outline.
Estimated: Calle Roberto Lewis, seen only in flat photos, all heights, the size and form of
plants, the nearly level forecourt of that tower, and every stretch hidden by parked cars.
Poles, wires and lights stand only where a photo shows them.

Departures from the photos, where finished models or mapped outlines stand in the way.
Photos and mapped outlines disagree by up to 15 m around the loop, so the kerbs keep their
measured distance from each other and the whole section is set between the outlines.
On the north-east arm one outline stands 6 m from the mapped centre line. The roadway passes
beside it with a walk of 2 m, and steps, a stone kiosk and a garage mouth that belong there are left out.
The outline of a car park covers most of the painted bays beside Calle Winston Churchill.
At Avenida Italia the real corner lies about ten metres farther from the mapped avenue. The kerb is set
beside the mapped avenue. Its zebra lies on the plain street outside this scene and is left out.
Two fronts inside the loop, a portico and a white podium, have no outline in the map.
Only their street level stands here, plain, without the storeys above.
Four plain streets of the base map begin under this roadway. There it rises by up to 11 cm.
A painted hoarding is plain grey. Signs are blank. Vehicles and people are left out.
"""
from bisect import bisect_right
import json
from math import atan2, ceil, cos, floor as down, hypot, pi, sin, tau
from functools import cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely.ops import nearest_points  # noqa: E402
from shapely import LineString, Point, Polygon, box, segmentize  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, axis, blend, lines, polygons, shift, smooth  # noqa: E402
from street_section import Clear, merge  # noqa: E402

scene = Scene(__file__, 1607)
rng = scene.rng

# Plain streets of the base map that meet this scene. The viewer draws each as flat quads, one per twelve metres,
# so between their corners they can stand above the ground. Streets in DEBAJO run on under my floor. At BORDE my floor ends.
DEBAJO = '82306597', '380389662', '550788058'
BORDE = '147607966', '180567597', '147607963'


def ribbon(width):
    return .32+.015*width


def losas(refs):
    """The quads of some plain streets as triangles with heights, and their plan."""
    found, tris, plan = {}, [], []
    for name in scene.plan['tiles']:
        tile = json.loads((Path(__file__).resolve().parents[2]/f'public/city/{name}.json').read_text())
        found |= {(str(r[0]), str(r[3])): (r[1], r[3]) for r in tile['roads'] if str(r[0]) in refs and not r[2]}
    near = scene.frame.buffer(24, join_style='mitre')
    for _, (w, pts) in sorted(found.items()):
        for p, q in zip(pts, pts[1:]):
            size = hypot(q[0]-p[0], q[1]-p[1])
            if not size:
                continue
            a, n = axis(p, q), ceil(size/12)
            for i in range(n):
                lo, hi = size*i/n-(w*.09 if i == 0 else 0), size*(i+1)/n+(w*.09 if i == n-1 else 0)
                if not near.contains(LineString([shift(p, a, lo, w/2), shift(p, a, hi, -w/2)])):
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
limite = merge(*[g for g, _ in plan_borde])
cubierto = merge(*[g.buffer(.9, join_style='mitre') for g, _ in plan_debajo+plan_borde])
ALZA = .11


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
    """Street axis with continuous normals. s runs along it from zero, v > 0 lies to the right of the way."""
    def __init__(self, line, zero=0.):
        self.line, self.frame, pts, self.zero = line, Frame(line), list(line.coords), zero
        turns = [atan2(d[1], d[0]) for _, _, d, _ in self.frame.segments]
        for i in range(1, len(turns)):
            turns[i] += tau*round((turns[i-1]-turns[i])/tau)
        self.turns = [turns[0], *[(a+b)/2 for a, b in zip(turns, turns[1:])], turns[-1]]
        self.pts, self.marks = pts, [m-zero for m in (*self.frame.starts, self.frame.length)]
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
        s = self.line.project(Point(x, z))-self.zero
        p, a = self.at(s)
        return s, (z-p[1])*a[0]-(x-p[0])*a[1]

    def cut(self, a, b, s0=-1e9, s1=1e9, step=4):
        """Strip between offsets a and b. Each is a number or a function of s."""
        s0, s1 = max(self.marks[0], s0), min(self.length, s1)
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


NORTE, SUR = points('w179816286'), points('w147607964')
loop = rounded([*NORTE, *SUR[1:], *points('w380389666')[1:]], 8, 8)
CODO = loop.project(Point(SUR[0]))                                              # the two arms of the loop meet where Roberto Lewis leaves it
A, N = Axis(loop), Axis(loop, CODO)                                             # Winston Churchill, west arm from Avenida Italia, then east arm back to it
B = Axis(rounded(points('w180575163'), 7, 8))                                   # Roberto Lewis down from Churchill
C = Axis(rounded(points('w180575162'), 7, 8))                                   # Roberto Lewis along its foot
SPAN = {A: (9, CODO), N: (0, N.length), B: (0, B.length), C: (0, C.length)}
# Kerb lines read from the chained panoramas. 1 is the right and -1 the left side of the way.
EDGE = {
    (A, 1): knots((9, 2.4), (30, 2.4), (48, 1.5), (58, 2), (66, 2.9), (75, 2.6), (98, 2.9), (106, 3), (120, 3.2), (130, 3.8), (138, 3.5), (148, 3.8), (158, 5.3),
                  (165, 5.6), (172, 4), (177, 2.4), (184, 2), (205, 1.8), (209, 2.5), (214, 2.4), (220, 3), (226, 4), (232, 5), (239, 3.7), (246, 4.6), (252, 5.5), (262, 5.8), (272, 7)),
    (A, -1): knots((9, -26), (30, -10.6), (37, -8.7), (50, -8.8), (66, -8.4), (84, -8.2), (96, -7.9), (108, -7.5), (116, -7), (130, -6.7), (152, -6.5), (162, -5.6), (170, -5.8),
                   (184, -6.6), (195, -6.8), (205, -6.4), (218, -6), (240, -5.3), (256, -4.8), (270.5, -4.1)),
    (N, 1): knots((0, 7), (6, 6), (10, 5.3), (16, 5), (25, 5.2), (32, 5.4), (39, 6.2), (50, 6.4), (62, 6.1), (70, 5.4), (80, 4.8), (92, 4.7), (100, 4.4), (112, 4.7), (120, 4.9), (130, 5.2), (142, 4.6),
                  (152, 3.9), (165, 4.2), (176, 3.6), (186, 3.9), (196, 5), (210, 5.6), (220, 6), (234, 6.3), (256, 6), (270, 5)),
    (N, -1): knots((0, -4.1), (6, -3.8), (20, -3.2), (32, -2.8), (50, -3), (57, -3.9), (68, -3.6), (82, -3.8), (92, -5.6), (103, -7), (113, -6), (130, -5.6), (142, -6.2), (160, -6.1), (174, -5.2), (192, -5.1),
                   (204, -5.4), (215, -4.6), (230, -3.8), (245, -3.7), (262, -3.9), (270, -3.7)),
    (B, 1): knots((0, 5.2), (8, 4.5), (20, 4), (48, 4.1), (62, 4.6), (90, 4.4), (185, 4.2)), (B, -1): knots((0, -5.4), (8, -4.6), (20, -4), (60, -4), (72, -3.6), (84, -4), (185, -4.1)),
    (C, 1): knots((0, 2.2), (10, 3), (24, 3.9), (136, 3.8)), (C, -1): knots((0, -4), (12, -3), (28, -2.5), (40, -3.4), (56, -4), (136, -3.8))}


def edge(c, k):
    return EDGE[c, k]


def off(c, k, d):
    """Offset line d metres behind a kerb."""
    return lambda s: EDGE[c, k](s)+k*d


def ground_(code, kind='plain'):
    return 'Ground', code, kind


SLAB, PATCH, OLD, TAR = ground_('87837b', 'asphalt'), ground_('5b5955', 'asphalt'), ground_('6f6c66', 'asphalt'), ground_('5d5b57', 'asphalt')
GUTTER, APRON = ground_('a09b90', 'broom'), ground_('a39e93', 'broom')
WHITE, WORN = ground_('dcd9ce'), ground_('b9b6ab')
STONES = [ground_(c) for c in ('aaa598', '9e998d', 'b2ada1', '948f85')]
YELLOW, FADED = ground_('d9a520'), ground_('b0975a')
BRICK, SOIL, LAWN = ground_('a25d4b', 'paver'), ground_('6a5540', 'soil'), ground_('64853a', 'grass')
TILE, PAVER = ground_('bdb6a8', 'slab'), ground_('938d83', 'paver')
JOINT = ground_('57544f')
BLACK, DARK, GREY, STEEL = (('Metal', c) for c in ('1d1f20', '34383a', '8f9496', 'c3c6c5'))
CONC, PALE = ('Concrete', 'aaa598'), ('Concrete', 'd3d0c6')
GOLD, WOOD = ('Metal', 'd9a520'), ('Concrete', '6a5340')
WHITEWALL, CREAM, STONEWALL = 'e2e0d9', 'd6cbb4', '8d7c69'

# Plan ------------------------------------------------------------------------------------
MODELS = 'w342631475', 'w342631436', 'w385056903', 'w342631455', 'w297756012', 'w342631441', 'w342631434', 'w342631457', 'w342631438', 'w336197258', 'w342631433', 'w336197257', 'w385055671'
# Planters of finished towers with soil under the level of my paving.
TAKEN = merge(Polygon([(390.4, -182.95), (392.5, -182.85), (392.1, -172.5), (390, -172.6)]), Polygon([(303.5, -84.6), (306.8, -86.8), (309.4, -88), (310.5, -85.9), (305.7, -83.7)]))
# Side streets from the axis outwards: line, half width, reach, paving at left and right.
SIDES = {name: (Axis(LineString(line)), half, reach, left, right) for name, line, half, reach, left, right in (
    ('Boyd', [(376.47, -290.28), (358.2, -296.8), (349.3, -297.8), (338, -296.7)], 3.6, 24, 6, 5.4),
    ('Ohira', [(588.16, -341.19), (622.9, -317.2)], 3.7, 24, 7, 7),
    ('Servicio', [(590.67, -350.05), (563, -355.1)], 2.1, 13, 3.4, 3.4))}
solid = merge(*[g for ref, g in scene.footprints.items() if ref not in MODELS])
walls = merge(solid.buffer(-1, join_style='mitre'), *[g.buffer(-3.5) for ref, g in scene.footprints.items() if ref in MODELS])
free = scene.frame.difference(merge(walls, TAKEN, limite.buffer(-.3, join_style='mitre')))
mains = [c.cut(edge(c, -1), edge(c, 1), *SPAN[c], 2.4) for c in SPAN]
spurs = {k: c.cut(-half, half, 0, reach) for k, (c, half, reach, *_) in SIDES.items()}


def fillet(shape, r):
    """Inner corners of a union rounded to radius r."""
    return shape.buffer(r, 6).buffer(-r, 6).difference(shape)


# The east corner of the avenue: a rounded nose, then the kerb runs on along the avenue.
esquina = A.poly((9, 2.3), (9, 14.6), (18.1, 14.6), (18.3, 11), (18.9, 8.6), (20.2, 6.5), (22.4, 4.6), (25.4, 3.2), (30, 2.3))
road = merge(*mains, *spurs.values(), esquina)
nodes = merge(*[Point(p).buffer(r) for p, r in ((SUR[0], 17), (NORTE[4], 14), (points('w180575163')[-1], 14), (SUR[-1], 15))])
curves = merge(fillet(road, 3.6).intersection(nodes), fillet(road, 1.4).intersection(Point(590.67, -350.05).buffer(9)))
road = merge(road, *[g for g in polygons(curves) if g.area > .03]).intersection(free)
road = merge(*[g for g in polygons(road) if g.area > 3])


def steps(*pairs):
    """Depth of the paving: constant stretches, each (last station, offset)."""
    return lambda s: next((v for end, v in pairs if s < end), pairs[-1][1])


BACK = {(A, 1): steps((30, 15), (67, 9.8), (97, 9), (118, 12), (152, 14.6), (162, 13), (172, 16), (192, 13), (197, 15.8), (201, 13), (208, 14.3), (228, 13), (239, 16), (263, 23.5), (999, 17)),
        (A, -1): steps((57, 13.6), (71, 12), (84, 16.4), (152, 13), (232, 10.6), (999, 10.4)),
        (N, 1): steps((26, 12.6), (39, 15.5), (57, 16), (96, 17), (118, 17.5), (150, 14), (160, 14.4), (190, 13), (232, 15.4), (999, 14.6)),
        (N, -1): steps((20, 10.8), (57, 9.8), (97, 11.4), (134, 18.5), (168, 14), (205, 13.4), (214, 17.5), (232, 13.4), (999, 7.2)),
        (B, 1): steps((48, 9.4), (61, 13), (77, 15.4), (88, 10.6), (999, 16)), (B, -1): steps((47, 9.4), (999, 9.4)), (C, 1): steps((999, 9)), (C, -1): steps((999, 8))}
lejos, fondo_a = BACK[A, -1], knots((9, 31), (34, 15))
BACK[A, -1] = lambda s: fondo_a(s) if s < 34 else lejos(s)                     # the corner opens towards the avenue


def band(c, k, lo=0, hi=None, s0=-999, s1=999):
    """Strip of the paving behind kerb k between lo and hi metres."""
    a, b = max(s0, SPAN[c][0]), min(s1, SPAN[c][1])
    return c.cut(off(c, k, lo), off(c, k, hi) if hi is not None else lambda s: k*BACK[c, k](s), a, b, 2.4)


returns = [c.cut(-left, right, 0, reach) for c, half, reach, left, right in SIDES.values()]
extra = [merge(A.cut(0, 17, 254, CODO), B.cut(0, 10, 0, 14)).convex_hull, merge(N.cut(0, 12, 0, 12), B.cut(-10, 0, 0, 12)).convex_hull]
walk = merge(*extra, *[band(*key, -1.2) for key in BACK], *returns).intersection(free).difference(road)
walk = merge(*[g for g in polygons(walk.buffer(-.3, join_style='mitre').buffer(.3, join_style='mitre')) if g.area > 2 and g.distance(merge(road, TAKEN)) < .05])
walk = walk.difference(merge(road, walls, TAKEN))

ancho = merge(*[g for g, w in plan_debajo if w > 3]).intersection(merge(road, walk).buffer(2))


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
    q = nearest_points(limite, here)[0].coords[0]
    level = over(borde, x, z)
    level = (over(borde, *q) or scene.ground(*q)+ribbon(7))-scene.ground(*q)+scene.ground(x, z) if level is None else level
    t = smooth(gap/4)
    return (level-.02)*(1-t)+y*t


DEEP = .9
DUST = ground_('8a857b', 'broom')
# Driveways and open forecourts: axis, side, first and last station, colour of the dropped kerb.
DRIVES = [(A, -1, 48, 53.5, DUST), (A, -1, 83, 88, DUST), (A, -1, 112, 124.5, DUST), (A, -1, 141, 153, TILE), (A, -1, 161.5, 165, DUST),
          (A, 1, 101, 109, APRON), (A, 1, 114.5, 122, APRON), (A, 1, 130.7, 138, APRON), (A, 1, 144.6, 149.4, APRON), (A, 1, 164.6, 176.5, APRON), (A, 1, 185.8, 192.4, APRON), (A, 1, 201, 206.8, APRON),
          (A, 1, 213.4, 217.6, BRICK), (A, 1, 221, 230, BRICK), (A, 1, 233.6, 249.5, DUST), (A, 1, 255.6, 262, DUST),
          (N, 1, 10.8, 15.4, APRON), (N, 1, 25.4, 38.6, APRON), (N, 1, 48.6, 53.8, DUST), (N, 1, 60, 67, DUST), (N, 1, 78.5, 89.5, APRON), (N, 1, 97, 103, DUST), (N, 1, 104.6, 116.6, APRON), (N, 1, 122.4, 142, GUTTER),
          (N, 1, 150.5, 159, APRON), (N, 1, 163.6, 168, APRON), (N, 1, 173.5, 185, GUTTER), (N, 1, 190.6, 196, GUTTER), (N, 1, 203.8, 207.6, APRON), (N, 1, 229.6, 235, APRON), (N, 1, 240.6, 247.8, DUST),
          (N, -1, 57.5, 64, DUST), (N, -1, 2, 52, DUST), (N, -1, 97.6, 103, TILE), (N, -1, 141.5, 149.5, TILE), (N, -1, 204.8, 209.2, DUST), (N, -1, 213.4, 217.4, DUST), (N, -1, 231.4, 236, DUST), (N, -1, 246.4, 254, DUST),
          (B, 1, 24, 33, DUST), (B, 1, 62, 74, DUST), (B, 1, 94, 105, DUST), (B, 1, 121, 148, DUST), (B, 1, 166, 176, DUST), (B, -1, 62, 67, DUST), (B, -1, 109, 114, DUST), (B, -1, 140, 145, DUST),
          (C, 1, 14, 18, DUST), (C, 1, 34.5, 41.5, DUST), (C, 1, 64, 69, DUST), (C, -1, 74, 79, DUST), (C, -1, 124, 134, DUST)]
# Islands: the painted kerb at the roadway is their own rim. Axis, side, stations, far edge, radius, fill.
PATH = ground_('9a958b', 'broom')
ISLANDS = [(A, 1, 109, 114.5, 5.2, .9, LAWN), (A, 1, 122, 130.7, 5.2, .7, PATH), (A, 1, 158.4, 164.6, 8.6, 1.3, LAWN), (A, 1, 176.5, 185.8, 6.5, .9, PATH), (A, 1, 192.4, 201, 6.2, 1.1, SOIL), (A, 1, 206.8, 213.4, 5.6, .9, SOIL),
           (A, 1, 217.6, 221, 5, .8, SOIL), (A, 1, 230, 233.6, 8, 1, SOIL), (A, 1, 249.5, 255.6, 8.2, .9, SOIL),
           (N, 1, 15.4, 25.4, 8.5, .9, BRICK), (N, 1, 38.6, 48.6, 9, .7, SOIL), (N, 1, 53.8, 60, 9.4, .9, PATH), (N, 1, 67, 78.5, 7.4, 1, PATH), (N, 1, 89.5, 97, 7.6, 1.3, PATH), (N, 1, 116.6, 122.4, 9.2, .5, SOIL),
           (N, 1, 159, 163.6, 7.6, .9, SOIL), (N, 1, 168, 173.5, 6.6, .9, PATH), (N, 1, 185, 190.6, 5.6, .3, PATH), (N, 1, 235, 240.6, 9.3, 1, LAWN), (N, 1, 247.8, 253, 8.8, 1, LAWN), (N, -1, 201.4, 204.8, 7.3, .8, LAWN), (N, -1, 209.2, 213.4, 7, .9, LAWN), (N, -1, 226.6, 231.4, 6.2, .8, LAWN)]


def island(c, k, s0, s1, back, r):
    shape = c.cut(off(c, k, -.05), k*back, s0, s1, 2).buffer(-r, 3).buffer(r, 3).intersection(walk)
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
DIPS = [(A.at(31.7, 2.7)[0], 1), (A.at(31.7, -9.8)[0], 1)]


def noise(i, j, salt=0):
    n = sin(i*127.1+j*311.7+salt*74.7)*43758.5453
    return n-down(n)


# Forecourt of the tower with the round entrance (w342631455). The terrain falls towards its doors, the panoramas show a nearly level
# floor, so my paving runs from the kerb to the level of its steps and garage doors. u counts along the front from its south corner.
FRENTE, PISO_TORRE = (362.9, -298.8), 9.02
A_LO_LARGO = axis(FRENTE, (382.3, -315.4))
NIVEL = knots((3.7, 1.95), (6, 2.1), (8, 2.45), (9.5, 2.6), (12, 2.72), (16.4, 3.12), (17.6, 3.55), (19, 3.66), (26, 3.66))


@cache
def explanada(x, z):
    u, d = (x-FRENTE[0])*A_LO_LARGO[0]+(z-FRENTE[1])*A_LO_LARGO[1], (z-FRENTE[1])*A_LO_LARGO[0]-(x-FRENTE[0])*A_LO_LARGO[1]
    if not (2.4 < u < 26 and -1 < d < 13):
        return 0, 0
    return smooth((u-2.4)/2)*smooth((26-u)/4)*smooth((road.distance(Point(x, z))-.4)/3.6), PISO_TORRE+.1+NIVEL(u)


def acera(x, z):
    drop = max(1-smooth((hypot(p[0]-x, p[1]-z)-r)/1.3) for p, r in DIPS)
    y = ground(x, z)+WALK-(WALK-ROAD-.025)*drop
    k, level = explanada(x, z)
    return llegada(x, z, y+k*(level-y))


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
    for i in range(11):
        t, r = tau*i/11, rng.uniform(.78, 1.18)
        ring.append(c.at(s+n*r*cos(t), v+w*r*sin(t))[0])
    return Polygon(ring).buffer(0)


def boxed(c, s, v, a, b):
    """Rectangle of 2a by 2b metres around a station."""
    return c.cut(v-b, v+b, s-a, s+a)


# Ends of my roadway: axis, station, direction to the end, half width, height of the neighbour over the ground, length of the change.
ENDS = [(c, reach, 1, half, ribbon(4 if name == 'Servicio' else 7), 4) for name, (c, half, reach, *_) in SIDES.items()]
BOCAS = {id(c) for c, *_ in SIDES.values()}                                     # here a plain street comes out from under my floor
HUMPS = [(A, 96.3), (N, 20.6), (N, 200.5)]                          # worn speed humps, 8 cm high


def finish(x, z):
    """Roadway. It reaches the height of the neighbouring surface at every end."""
    for c, end, way, half, level, length in ENDS:
        p = c.at(end)[0]
        if abs(p[0]-x)+abs(p[1]-z) < 24:
            s, v = c.sv(x, z)
            if abs(v) < half+.6 and -1 < (end-s)*way < length:
                under = over(debajo, x, z) or scene.ground(x, z)+level
                return under+.035+(ground(x, z)+ROAD-under-.035)*smooth(max(0, (end-s)*way)/4)
    return llegada(x, z, ground(x, z)+ROAD)


scene.road_y, scene.walk_y = finish, acera
fine = merge(*[c.cut(-max(4, half), max(4, half), min(end, end-way*length), max(end, end-way*length)) for c, end, way, half, _, length in ENDS], *[Point(p).buffer(r+1.4) for p, r in DIPS],
             atrio := Polygon([tuple(FRENTE[k]+u*A_LO_LARGO[k]+d*(-A_LO_LARGO[1], A_LO_LARGO[0])[k] for k in (0, 1)) for u, d in ((2.2, -1), (26.2, -1), (26.2, 12.5), (2.2, 12.5))]))

# Roadway ----------------------------------------------------------------------------------------
calle, marks = scene.part('Suelo', 'Near Calzada'), scene.part('Suelo', 'Near Pintura vial')
frames = merge(*[boxed(c, s, v, a, b) for c, s, v, a, b in ((A, 51.5, -6.6, .6, 1.5), (A, 120, -4.9, 2.4, .5), (A, 150, .9, 2, 1.8), (N, 79, .2, .9, .6), (N, 109, -1.9, 1.3, .8), (N, 115.9, .2, .35, 4.2), (N, 163, 1.9, 1.3, 1.1), (N, 260, 2.6, 1.6, 2.6))])
dark = merge(*[c.cut(a, b, s0, s1) for c, s0, s1, a, b in ((A, 252.5, 257.5, .4, 2.6), (A, 103.5, 105.4, .1, 2.4), (N, 79.2, 81, -.7, .9), (N, 153, 160.6, -1, 3.6), (B, 30, 46, .3, 3), (B, 150, 158, .4, 3.6))],
             *[blob(c, s, v, n, w) for c, s, v, n, w in ((A, 246, 1.3, 2.6, 1.1),)])
old = merge(*[c.cut(a, b, s0, s1) for c, s0, s1, a, b in ((A, 35, 47.6, -5.4, 1.5), (A, 60, 76, -8.4, -3), (A, 126, 143, -3, .8), (A, 176, 190, -3.2, -.2), (A, 210, 226, -5.8, -2.7), (N, 20.6, 33, .2, 4.8), (N, 56, 70, -3, .1), (N, 120, 133, 1.4, 4.6), (N, 176, 194, .2, 3.3), (N, 206, 222, -4.4, -1.2),
                                                          (B, 8, 28, -3.6, 0), (B, 54, 74, .1, 4), (B, 112, 136, .1, 3.8), (C, 12, 30, .1, 3.4), (C, 82, 104, .1, 3.4))],
            *[blob(c, s, v, n, w) for c, s, v, n, w in ((A, 127, -5.4, 3.6, .9), (A, 232, -2, 1.6, .7), (N, 47, -1.4, 1.5, .8), (N, 216, 2.4, 2, .9), (B, 78, 1, 2, .8), (C, 104, -1.4, 2.2, .9), (N, 148, -3, 2, .8), (A, 70, -3.4, 1.8, .8))])
gutter = merge(*[c.cut(off(c, k, -.5), off(c, k, .1), s0, s1, 1) for c, k, s0, s1 in ((A, 1, 48, 259), (A, -1, 36, 90), (A, -1, 108, 270), (N, 1, 12, 258), (N, -1, 0, 262), (B, 1, 10, 180), (B, -1, 10, 180), (C, 1, 6, 130), (C, -1, 6, 130))])
humps = merge(*[c.cut(off(c, -1, -1.4), off(c, 1, -1.1), s-.8, s+.8, 1) for c, s in HUMPS])
left = road
for color, shape, c in ((TAR, humps, A), (PATCH, dark, A), (ground_('989389', 'broom'), frames, A), (GUTTER, gutter, A), (ground_('7a766f', 'asphalt'), old, A), (SLAB, scene.frame, A)):
    lay(calle, color, left.intersection(shape), c, finish, fine=fine)
    left = left.difference(shape)


def paint(color, shape, c, lift=.024):
    lay(marks, color, shape.intersection(road), c, finish, offset=lift, fine=fine)


# Joints of the cast slabs: across every 4.2 metres, and one along the middle of the street.
inner = road.buffer(-.55).difference(merge(dark, humps, *spurs.values()))
seams = []


def middle(c):
    return lambda s: (edge(c, -1)(s)+edge(c, 1)(s))/2


for c in SPAN:
    s0, s1 = SPAN[c]
    for i in range(int((s1-s0)/4.2)):
        s = s0+2+4.2*i
        for a, b in ((-20, None), (None, 20)):                                  # lanes were cast apart, so the joints rarely line up
            if noise(i, a or 3, s0) < .93:
                t = s+.5*(noise(i, b or 5, 2) < .25)
                seams.append(c.cut(edge(c, -1)(t) if a else middle(c)(t), edge(c, 1)(t) if b else middle(c)(t), t-.012, t+.012))
    seams += [c.cut(lambda s: middle(c)(s)-.014, lambda s: middle(c)(s)+.014, s, s+11.6) for s in range(int(s0), int(s1), 12)]
paint(JOINT, merge(*seams).intersection(inner), A, .011)
cracks = merge(*[LineString([c.at(s0+i*(s1-s0)/8, v+.7*(noise(i, s0)-.5))[0] for i in range(9)]).buffer(.009, 1)
                 for c, s0, s1, v in ((A, 40, 54, -2.4), (A, 66, 80, .6), (A, 86, 99, -4), (A, 108, 124, -2.6), (A, 128, 142, 2.4), (A, 160, 174, -3), (A, 188, 204, .6), (A, 216, 230, -2.2), (A, 240, 256, -1.6), (A, 258, 270, 3),
                                      (N, 2, 14, 3.4), (N, 24, 38, 3.6), (N, 30, 44, -.6), (N, 62, 76, 2.4), (N, 82, 96, -1.6), (N, 104, 118, 2.4), (N, 108, 121, -3.6), (N, 128, 141, 1.8), (N, 136, 150, -2.6), (N, 176, 189, -2), (N, 192, 204, .6), (N, 210, 226, .4), (N, 232, 246, 3), (N, 246, 260, -1.6),
                                      (B, 20, 36, 2), (B, 50, 68, -2), (B, 84, 100, 1), (B, 114, 130, -1), (B, 140, 160, 2), (C, 10, 30, 1), (C, 50, 66, -1), (C, 84, 110, 1.6))],
               *[LineString([c.at(s+.35*(noise(i, s)-.5), v0+(v1-v0)*i/6)[0] for i in range(7)]).buffer(.009, 1) for c, s, v0, v1 in ((A, 112, -6, .4), (A, 131.2, -5, 2), (A, 253, -2.4, 3), (A, 246.4, -3, 2), (N, 9.5, -2, 3), (N, 117.4, -4.4, 1), (N, 132, .4, 4), (N, 44, -2, 2.4), (N, 216, -3, 3), (B, 90, -3, 2))])
paint(ground_('3d3b38'), cracks.intersection(inner.union(dark)), A, .013)
for c, s in HUMPS:                                                              # worn slanted bars on the humps
    a, b = edge(c, -1)(s)+1.5, edge(c, 1)(s)-1.2
    n = int((b-a)/.95)
    bars = merge(*[c.poly((s-.72, a+.95*i), (s-.72, a+.95*i+.42), (s+.72, a+.95*i+.87), (s+.72, a+.95*i+.45)) for i in range(n)])
    gone = merge(*[blob(c, s+rng.uniform(-.5, .5), rng.uniform(a, b), rng.uniform(.3, .8), rng.uniform(.2, .6)) for _ in range(16 if s < 50 else 7)])
    if s < 50:                                                      # only the ends kept their paint
        gone = merge(gone, c.cut(a+2, b-1.9, s-1, s+1))
    paint(ground_('c79d3a'), bars.difference(gone), c, .02)
bars = merge(*[A.cut(v, v+.46, 30.4, 33) for v in [-9.1+1.02*i for i in range(11)]])
paint(WORN, bars, A, .022)
for s, v, n in ((31, -7.2, .7), (32.2, -3.4, .6), (31.6, .3, .5)):
    paint(SLAB, blob(A, s, v, n, .12), A, .027)
for c, v, starts, length in ((N, 2.5, (11, 14.6, 23.4, 28.6), 2.2),):            # worn lane line beside the mouth of Roberto Lewis
    for s in starts:
        paint(ground_('cfccc1'), c.cut(v-.08, v+.08, s, s+length), c)


def arrow(c, s, v, size=3.2, turn=0, color=WHITE, way=1, cross=False):
    """Arrow on a drive. cross turns it across the street. turn bends its head."""
    if turn:
        path = [(0, 0), (.3, .02), (.55, .12), (.72, .32)]
        path = [(a*size, b*size*turn) for a, b in path]
        body = [(s+way*a, v+b) for a, b in path]
        tip = (s+way*.86*size, v+turn*.66*size)
        shape = merge(LineString([c.at(*q)[0] for q in body]).buffer(.16, cap_style='flat'), c.poly((s+way*.5*size, v+turn*.45*size), (s+way*.98*size, v+turn*.22*size), tip))
    else:
        form = [(size*a, b) for a, b in ((0, -.13), (.55, -.13), (.55, -.42), (1, 0), (.55, .42), (.55, .13), (0, .13))]
        shape = c.poly(*[(s+b, v+way*a) if cross else (s+way*a, v+b) for a, b in form])
    lay(raya, color, shape.intersection(paved), c, offset=.018)


# Floors of the forecourts ---------------------------------------------------------------------------
kerb_ring = walk.intersection(merge(road, TAKEN).buffer(.16)).difference(merge(ramp_area, isle_area, TAKEN.buffer(.17).difference(road.buffer(.16))))
paved = walk.difference(merge(kerb_ring, ramp_area, isle_area))
plantable = paved.difference(merge(entries, *[Point(p).buffer(r+.5) for p, r in DIPS])).buffer(-.02)


def strip(c, k, a, b, s0, s1, r=.3):
    return band(c, k, a, b, s0, s1).buffer(-r, 2).buffer(r, 2).simplify(.03)


# Grass and bare earth: axis, side, stations, near and far edge behind the kerb.
verges = merge(*[strip(c, k, a, b, s0, s1) for c, k, s0, s1, a, b in (
    (A, 1, 33, 67, 3.75, 12), (A, -1, 38, 47.6, .16, 4.6), (A, -1, 153.6, 161, 1.5, 4.6), (A, -1, 164, 232, 2.9, 6), (A, -1, 232, 270, 3.9, 7), (N, -1, 176, 181.6, .3, 1.4), (N, -1, 183.4, 189, .3, 1.4),
    (N, 1, 208, 222, 1, 3.2), (N, 1, 224, 230.4, .8, 3.4), (N, 1, 26, 38.4, 6.4, 11), (B, -1, 70, 90, 1.5, 3.6), (C, 1, 52, 63, 1.4, 5))]).intersection(plantable)
dirt = merge(*[strip(c, k, a, b, s0, s1) for c, k, s0, s1, a, b in (
    (N, -1, 0, 52, 3.1, 5.6), (A, -1, 236, 270, 1.4, 3.6), (N, -1, 82, 91.6, 2.2, 6), (N, 1, 174, 197, 2.9, 4), (B, -1, 92, 107, 1.2, 4.6), (C, 1, 20, 33.5, 1.2, 4.6), (C, 1, 42, 50, 1.2, 4.6), (C, -1, 6, 50, 1, 2.6), (B, 1, 34, 46, 2.6, 4.3), (B, -1, 11, 46, 1.5, 4.6))]).intersection(plantable).difference(verges)


def rounded_bed(c, s0, s1, v0, v1, r=.7):
    return c.cut(v0, v1, s0, s1, 2.5).buffer(-r, 3).buffer(r, 3)


# Kerbed beds: axis, stations, offsets, rim colour, fill, radius.
BEDS = [(A, 122.3, 124.8, -11, -9.2, STONES[2], SOIL, .2), (A, 137.4, 142.8, -12.4, -9.5, STONES[2], SOIL, .7), (A, 147.6, 152.8, -12.8, -11.2, STONES[2], SOIL, .5),
        (A, 262.6, 275, 8.6, 15.6, ground_('d5d1c6'), LAWN, 2.6), (N, 27, 29.2, 8, 12, YELLOW, SOIL, .6), (N, 104.4, 125.8, -14.2, -7.9, STONES[2], SOIL, .8), (N, 128.6, 140.9, -14.2, -7.4, STONES[2], SOIL, .8), (N, 150.2, 163.6, -13.6, -7.8, STONES[2], SOIL, .8),
        (N, 88, 99.4, 10, 14.4, YELLOW, PATH, 1.4), (N, 178.6, 189.6, 7.2, 11.3, STONES[2], SOIL, 1.1), (N, 174.4, 177.6, 7.6, 11.4, STONES[1], SOIL, .5), (N, 216, 226.6, -12.6, -7.4, STONES[2], SOIL, .9), (N, 208, 210.4, 8.6, 10.6, YELLOW, SOIL, .7)]
beds = []
for c, s0, s1, v0, v1, rim, fill, r in BEDS:
    shape = rounded_bed(c, s0, s1, v0, v1, r).intersection(paved.difference(ramp_area.buffer(.15)).buffer(-.02))
    if shape.area > .5:
        beds.append((c, s0, s1, v0, v1, rim, fill, merge(*[g for g in polygons(shape) if g.area > .4])))
    else:
        print('bed', s0, s1)
beds += [(c, s0, s1, k, k*back, STONES[2] if (k, s0) == (-1, 209.2) else YELLOW, fill, shape) for (c, k, s0, s1, back, _, fill), shape in zip(ISLANDS, isles)]
taken_beds = merge(*[b[-1] for b in beds])
verges, dirt = verges.difference(taken_beds.buffer(.25)), dirt.difference(taken_beds)
holes = merge(verges, dirt, taken_beds)

# Kerbs ---------------------------------------------------------------------------------------------
bordes = scene.part('Suelo', 'Near Bordillos')
kerb_line = walk.boundary.intersection(road.buffer(.02)).difference(merge(ramp_area.buffer(.01), isle_area.buffer(.01), TAKEN.buffer(.03)))
BLUISH = ground_('b9c4c4')
YELLOWS = [(A, 1, 30, 101), (A, 1, 138, 144.6), (A, -1, 9, 48), (A, -1, 88, 91), (A, -1, 124.5, 127.4), (A, -1, 131.6, 141), (A, -1, 156.8, 161.5), (A, 1, 262, CODO+1), (N, 1, -2, 2), (N, 1, 142, 146),
           (N, 1, 185, 190.6), (N, 1, 199.8, 203.8), (N, 1, 207.6, 211.4), (N, 1, 214.6, 217.4), (N, 1, 222, 224.4), (N, -1, 52.6, 57.5), (N, -1, 64, 70), (N, -1, 84, 87), (N, -1, 187, 190), (N, -1, 244.6, 246.4), (N, -1, 254, 262),
           (B, 1, 0, 24), (B, 1, 33, 62), (B, 1, 74, 94), (B, 1, 105, 121), (B, 1, 148, 166), (B, -1, 88, 109), (B, -1, 118, 128), (C, -1, 108, 124)]
zones = [(BLUISH, merge(A.cut(off(A, -1, -1), off(A, -1, 1), 91, 105, 1)))]
zones.append((YELLOW, esquina.buffer(1).difference(A.cut(-99, 2, 0, 40))))
fixed = len(zones)
for c, k, a, b in YELLOWS:
    zones.append((YELLOW, c.cut(off(c, k, -1.5), off(c, k, 1.5 if min(a-SPAN[c][0], SPAN[c][1]-b) > 6 else 8), a, b, 1)))
for c in SPAN:
    s = SPAN[c][0]
    while s < SPAN[c][1]:
        size = rng.uniform(5, 12)
        for k in (-1, 1):
            zones.append((rng.choice(STONES), c.cut(0, 17*k, s, s+size)))
        s += size
zones.append((STONES[0], scene.frame.buffer(9)))
scrape = merge(*[blob(c, s, edge(c, k)(s), rng.uniform(.4, 1.3), .8) for c, k, a, b in YELLOWS for s in [rng.uniform(a, min(b, c.length)) for _ in range(round((min(b, c.length)-a)/7))]])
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

# Sidewalk floors --------------------------------------------------------------------------------------
aceras, sueltos = scene.part('Suelo', 'Near Aceras'), scene.part('Suelo', 'Near Tierra y césped')
raya = scene.part('Suelo', 'Near Pintura de patios')
left = paved.difference(holes)
PLATES = [(A, 54, 4.9, .55, .35), (A, 121, 5.2, .5, .6), (A, 126.4, 5.6, .6, .35), (A, 167.5, 7.2, .5, .4), (N, 34.4, 8.1, .55, .7), (N, 114, 6, .55, .9), (N, 184, 6.5, .5, .4), (N, 191.6, 6.5, .5, .4), (N, 53, -5.4, .7, .8)]
plates = merge(*[boxed(c, s, v, a, b) for c, s, v, a, b in PLATES]).intersection(left)
lay(aceras, ground_('504d49', 'grate'), plates, A)
left = left.difference(plates)
bays = N.cut(8.8, 14.2, 122.6, 139.4)
asphalt = merge(N.cut(7.2, 15.6, 25.4, 33), N.cut(7.4, 16, 48.8, 57), N.cut(5.5, 17, 60, 71), N.cut(8, 17.6, 104.6, 110.4), N.cut(5.3, 11.4, 97, 103.4), N.cut(5.8, 12.1, 173.5, 197), A.cut(4, 12, 101.6, 108.9), A.cut(3, 13, 186, 192.4), A.cut(6, 17, 234, 262))
portico = merge(N.cut(-19, -5, 97.4, 103.3), N.cut(-19, -5, 141.3, 149.7))
for color, shape, c in ((BRICK, A.cut(2, 15, 213.2, 231), A), (ground_('6f7a82', 'broom'), bays, N), (ground_('6d6a65', 'asphalt'), asphalt, A), (ground_('b3aa9a', 'slab'), portico, N),
                        (TILE, merge(N.cut(-14.4, -5, 103.3, 141.3), N.cut(-14, -5, 149.7, 166), N.cut(-11.4, -5, 89, 97.6), A.cut(-13, -6, 124.5, 153.2)), N),
                        (PAVER, merge(A.cut(1, 5.9, 33, 67)), A), (ground_('99958b', 'broom'), merge(A.cut(1, 9, 67, 98)), A),
                        (ground_('a7a196', 'broom'), merge(N.cut(4, 8.8, 104, 142), A.cut(4, 14, 98.5, 153)), A), (ground_('b1ab9f', 'slab'), merge(N.cut(7, 15.5, 33, 39), N.cut(4, 17, 72, 97)), N)):
    shape = left.intersection(shape)
    lay(aceras, color, shape, c, fine=fine)
    left = left.difference(shape)
FLOORS = [(A, 1, 0, 120, '9b968a'), (A, 1, 120, 200, 'a59f93'), (A, 1, 200, 275, '938e84'), (A, -1, 0, 110, '8e897f'), (A, -1, 110, 275, '9a9489'), (N, 1, 0, 60, '9f998d'), (N, 1, 60, 150, '938e83'), (N, 1, 150, 200, 'a49e92'), (N, 1, 200, 275, '989287'),
          (N, -1, 0, 100, '8f8a80'), (N, -1, 100, 275, '9c968b'), (B, 1, 0, 190, '8f8a80'), (B, -1, 0, 190, '97917f'), (C, 1, 0, 140, '958f84'), (C, -1, 0, 140, 'a09a8d')]
for c, k, s0, s1, code in FLOORS:
    zone = c.cut(0, 21*k, s0, s1)
    lay(aceras, ground_(code, 'broom'), left.intersection(zone), c, fine=fine)
    left = left.difference(zone)
lay(aceras, ground_('9d968a', 'broom'), left, A, fine=fine)
solid_floor = paved.difference(merge(holes, plates))
# Joints of the cast walks, cracks, ribs of the steep drives.
joints = merge(*[band(c, k, .16, d, s-.014, s+.014) for c, k, a, b, step, d in ((A, 1, 68, 97, 3, 3), (A, 1, 124, 156, 3, 3.6), (A, 1, 166, 176, 3, 4), (A, -1, 50, 122, 3, 2.6), (A, -1, 164, 236, 3, 2.8), (N, 1, 26, 38, 3, 3), (N, 1, 79, 89, 3, 5), (N, 1, 105, 141, 3, 3.4), (N, 1, 198, 250, 3, 4),
                                                                                   (N, -1, 58, 90, 3, 3), (N, -1, 168, 262, 3, 2), (B, 1, 12, 178, 4, 2), (B, -1, 12, 178, 4, 2), (C, 1, 4, 132, 4, 2), (C, -1, 4, 132, 4, 2)) for s in [a+step*i for i in range(int((b-a)/step))]],
               *[LineString([c.at(s0+i*(s1-s0)/10, v0+(v1-v0)*i/10+.6*(noise(i, s0, 3)-.5))[0] for i in range(11)]).buffer(.016) for c, s0, s1, v0, v1 in ((A, 131, 137, 4.6, 5.4), (A, 131.8, 136.6, 5.2, 4.3), (A, 115.4, 121.6, 5, 7.6), (N, 34, 38, 7, 10), (N, 80, 88, 6, 8), (N, 111, 116, 7, 9), (A, 56, 64, 3, 4.6))])
ribs = merge(*[N.cut(5.4, 12.4, s, s+.1) for s in [151+.55*i for i in range(15)]+[164+.55*i for i in range(7)]], *[A.cut(7, 12, s, s+.08) for s in [165.4+.5*i for i in range(21)]], *[A.cut(-12.6, -7.4, s, s+.05) for s in [142+.4*i for i in range(27)]])
lay(raya, JOINT, joints.intersection(solid_floor), A, offset=.012, fine=fine)
lay(raya, ground_('7f7a70'), ribs.intersection(solid_floor), A, offset=.012)
LINES = [(YELLOW, N.cut(8.9, 13.8, s-.07, s+.07), N) for s in (125.5, 129.1, 132.7, 136.3)]
LINES += [(YELLOW, N.cut(8.6, 13.4, 52.5, 52.64), N), (ground_('d9a05a'), N.cut(8.4, 15.4, 107.5, 107.66), N), (YELLOW, A.cut(5, 9.4, 203.4, 203.52), A), (YELLOW, A.cut(4.6, 9, 190.6, 190.72), A), (WHITE, merge(N.cut(9.2, 9.6, 203.6, 205.4), N.cut(9.2, 9.6, 205.8, 207.8)), N)]
LINES += [(YELLOW, A.cut(-12.4, -11, 49.4, 51.6), A)]
for color, shape, c in LINES:
    lay(raya, color, shape.intersection(solid_floor), c, offset=.018)
paint(YELLOW, merge(N.cut(3.1, 3.18, 158.6, 161.4), N.cut(2.5, 2.58, 158.6, 161.4), N.cut(2.5, 3.18, 158.55, 158.63), N.cut(2.5, 3.18, 161.4, 161.48), N.cut(1, 4, 154.4, 154.5)), N)
paint(ground_('c79d3a'), merge(*[N.poly((s, 3.1), (s+.18, 3.1), (s+.75, 1.9), (s+.57, 1.9)) for s in (170, 170.7, 171.4, 172.1)]), N)
arrow(N, 31.2, 10.2, 3, color=YELLOW, way=-1, cross=True), arrow(N, 50.6, 7.9, 2.6, color=YELLOW, cross=True), arrow(N, 98.4, 8.4, 3, -1, YELLOW), arrow(N, 105.8, 8.6, 2.8, way=1, cross=True), arrow(N, 112.6, 11.4, 3.4, -1), arrow(N, 123.4, 8.4, 3.2, -1), arrow(N, 205.8, 13, 2.2, way=-1, cross=True)
stains = merge(*[blob(c, s, v, n, w) for c, s, v, n, w in ((A, 126, -9.6, 1.6, .5), (A, 117, 7.6, 1.2, .8), (N, 84, 7, 1.4, .8), (N, 128, 7, 1.8, .5), (A, 210.5, 7.2, .8, .6), (A, 80, 4.4, 1.5, .5), (B, 130, 6, 1.4, .6), (N, 244, 8.4, 1.6, .8), (A, 42, 3.6, 1.2, .6))])
lay(raya, ground_('827d73', 'broom'), stains.intersection(solid_floor).difference(merge(joints, ribs, bays)), A, offset=.008)

lay(sueltos, LAWN, verges, A, low)
lay(sueltos, SOIL, dirt, A, low)
riser(sueltos, STONES[1], merge(verges, dirt).boundary, lambda x, z: low(x, z)-.01, acera, 3)
verdor = scene.part('Vegetación', 'Near Césped y cubresuelos')
flora.tufts(scene, verdor, verges.buffer(-.15), low, .18, .15)
flora.tufts(scene, verdor, dirt.buffer(-.15), low, .25, .2)


def bed_top(x, z):
    return acera(x, z)+(.05 if isle_area.contains(Point(x, z)) or isle_area.distance(Point(x, z)) < .01 else .13)


for c, s0, s1, v0, v1, rim, fill, shape in beds:
    inside = shape.buffer(-.17, 2)
    if fill == PATH and c is not None and shape.distance(road) < .1:            # painted kerb at the street only, the rest is open floor
        inside = merge(inside, shape.difference(road.buffer(1.1)))
    lay(sueltos, rim, shape.difference(inside), c, bed_top)
    riser(sueltos, rim, shape.boundary, lambda x, z: min(acera(x, z)-.04, finish(x, z)-.05) if road.distance(Point(x, z)) < DEEP+.3 else acera(x, z)-.04, bed_top, 2)
    isle = v0 in (-1, 1)                                                          # islands are flush with their kerb
    lay(sueltos, fill, inside, c, lambda x, z: bed_top(x, z)-.05*(not isle))
    if not isle:
        riser(sueltos, rim, inside.boundary, lambda x, z: bed_top(x, z)-.06, bed_top, 2)
    if fill == LAWN:
        flora.tufts(scene, verdor, inside.buffer(-.1), lambda x, z: bed_top(x, z), .3, .13)

for s, v in ((17, 6.6), (22.3, 7)):                                             # palm pits with a pale ring
    ring, pit = Point(N.at(s, v)[0]).buffer(1, 4), Point(N.at(s, v)[0]).buffer(.8, 4)
    lay(raya, ground_('d8d4c9'), ring.difference(pit), N, bed_top, .02), lay(raya, SOIL, pit, N, bed_top, .015)

# Bank down to the lots behind the open edges, and skirts.
plate = merge(walk, road)
mouths = merge(*[c.cut(-half, half, min(end, end+way*3), max(end, end+way*3)) for c, end, way, half, *_ in ENDS], limite)
bank = plate.buffer(1.4, join_style='mitre').difference(merge(plate, solid, TAKEN.buffer(.3), cubierto, mouths, *[g for r, g in scene.footprints.items() if r in MODELS]))
bank = merge(*[g for g in polygons(bank.simplify(.06).intersection(scene.frame.buffer(6))) if g.area > .15])
taludes = scene.part('Suelo', 'Near Taludes')
lay(taludes, ground_('74804f', 'grass'), bank, A, lambda x, z: scene.ground(x, z)-.06+(ground(x, z)-scene.ground(x, z)+WALK+.04)*max(0, 1-plate.distance(Point(x, z))/1.4))
rim = plate.boundary.difference(merge(bank, TAKEN.buffer(.03)).buffer(.05))
boca = rim.intersection(merge(*[g for g, _ in plan_debajo]).buffer(.05)).intersection(road.buffer(.03))    # straight edge of my roadway on the plain street
riser(taludes, SLAB, boca, lambda x, z: finish(x, z)-.09, finish, 1)
rim = rim.difference(boca.buffer(.05))
riser(taludes, STONES[1], rim, lambda x, z: scene.ground(x, z)-.1, lambda x, z: finish(x, z)-.01 if road.distance(Point(x, z)) < .03 else acera(x, z)-.01, 5)

# Between the two roadways of Avenida Italia the street is drawn as the base map draws it: a pale casing and the carriageway on it.
cintas, fuera = scene.part('Suelo', 'Cintas de las vías'), limite.buffer(-.3, join_style='mitre')
for a, b in ((0, 3), (3, 6), (6, 9)):
    for more, lift, code in ((1, -.08, 'abaea6'), (0, 0, 'f4efe2')):
        for k in range(4):
            ring = [(*(p := A.at(s, (-3.5-more)+(7+2*more)*t)[0]), ground(*p)+ribbon(7)+lift) for s, t in ((a, k/4), (b, k/4), (b, (k+1)/4), (a, (k+1)/4))]
            for tri in ((0, 1, 2), (0, 2, 3)):
                a_, b_, c_ = (ring[t] for t in tri)
                for piece in polygons(Polygon([t[:2] for t in (a_, b_, c_)]).difference(merge(fuera, plate))):
                    scene._facets(cintas, ground_(code), piece, lambda x, z: llegada(x, z, over([((-1e9, -1e9, 1e9, 1e9), a_, b_, c_)], x, z) or ground(x, z)+ribbon(7))+lift, None, 0)

# Plain underlay. It is the whole floor at the middle and far levels.
REDS = merge(A.cut(2, 15, 213.2, 231), N.cut(4, 8.5, 15.4, 25.4))


def sobre(y, x, z, gap):
    """The underlay keeps clear of the plain streets below it too, except where they come out."""
    under = over(debajo, x, z)
    return y if under is None else max(y, min(under+gap, finish(x, z)-.03))


for name, size, drop in (('Base', 10, .15),):
    under = scene.part('Suelo', name)
    grass = merge(verges, dirt).simplify(.25)
    for code, shape, level in ((SLAB[1], road, lambda x, z: sobre(max(ground(x, z)+.06, finish(x, z)-drop), x, z, .04)), (BRICK[1], walk.intersection(REDS), lambda x, z: acera(x, z)-drop),
                               ('a09a8d', walk.simplify(.25).difference(merge(REDS, grass)), lambda x, z: acera(x, z)-drop), ('64853a', grass.difference(REDS), lambda x, z: acera(x, z)-drop)):
        whole = merge(*[g for g in polygons(shape if code in ('a09a8d', '64853a') else shape.simplify(.25)) if g.area > 1])
        scene.sheet(under, ground_(code), whole if code == SLAB[1] else whole.difference(atrio), level, size=size)
        if code != SLAB[1] and whole.intersects(atrio):                          # smaller cells where the forecourt bends
            scene.sheet(under, ground_(code), whole.intersection(atrio), lambda x, z: acera(x, z)-.2, size=2)

# Walls ------------------------------------------------------------------------------------------------
Q = kit.Local
setos, muros = scene.part('Vegetación', 'Near Setos'), scene.part('Mobiliario', 'Mid Muros y jardineras')
muebles, cables = scene.part('Mobiliario', 'Near Mobiliario'), scene.part('Mobiliario', 'Near Cables')


def metal(code):
    return 'Metal', code


def spot(c, s, v):
    """Place beside an axis. The local +v axis looks at the roadway."""
    (x, z), a = c.at(s, v)
    return x, z, bed_top(x, z)-.05 if taken_beds.contains(Point(x, z)) else acera(x, z), (a if v < 0 else (-a[0], -a[1]))


def run(c, v, s0, s1, step=3):
    n = max(1, ceil((s1-s0)/step))
    return [c.at(s0+(s1-s0)*i/n, v(s0+(s1-s0)*i/n) if callable(v) else v)[0] for i in range(n+1)]


def path(c, *sv):
    return [c.at(*q)[0] for q in sv]


def mix(value, n):
    """One height for every point of a run, or a pair that changes evenly along it."""
    return [value[0]+(value[1]-value[0])*i/(n-1) for i in range(n)] if isinstance(value, tuple) else [value]*n


def low_wall(pts, tall, thick, code, foot=-.1, part=None):
    """Straight pieces between points, each on its own level."""
    tops, feet = mix(tall, len(pts)), mix(foot, len(pts))
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        a = axis(p, q)
        ring = [shift(m, a, 0, k) for m, k in ((p, -thick/2), (q, -thick/2), (q, thick/2), (p, thick/2))]
        if walls.intersects(Polygon(ring)) or road.intersects(Polygon(ring)):
            print('wall in the way', [round(t, 1) for t in (*p, *q)], code)
            continue
        ends = (i, i+1, i+1, i)
        (part or muros).solid(('Concrete', code), [(*m, acera(*m)+feet[e]) for m, e in zip(ring, ends)], [(*m, acera(*m)+tops[e]) for m, e in zip(ring, ends)], foot=feet[i] > .5)
    scene.counts['muros m'] += round(LineString(pts).length)


def block(c, s0, s1, v0, v1, lo, hi, code, level=True, part=None):
    """Prism between stations and offsets in short pieces. level keeps its top, and a foot above the ground, horizontal."""
    n = max(1, ceil((s1-s0)/6))
    stops = [s0+(s1-s0)*i/n for i in range(n+1)]
    at = max(acera(*c.at(s, v)[0]) for s in stops for v in (v0, v1)) if level else 0
    for a, b in zip(stops, stops[1:]):
        ring = [c.at(*q)[0] for q in ((a, v0), (b, v0), (b, v1), (a, v1))]
        if Polygon(ring).exterior.is_ccw is False:
            ring.reverse()
        if solid.buffer(-.05).intersects(Polygon(ring)) or road.intersects(Polygon(ring)):
            print('block in the way', s0, v0)
            return
        (part or muros).solid(('Concrete', code), [(*m, at+lo if level and lo > .5 else acera(*m)+lo) for m in ring], [(*m, (at if level else acera(*m))+hi) for m in ring], foot=lo > .5)


def hedge(c, v, s0, s1, base=0., width=.7, height=.7, loose=False, pts=None):
    flora.hedge(scene, setos, pts or run(c, v, s0, s1, 5), lambda x, z: acera(x, z)+base, width, height, loose)
    scene.counts['setos m'] += round(s1-s0)


def stair(c, s0, s1, v0, v1, n, code, rise=.15):
    """Steps climbing from v0 to v1."""
    for i in range(n):
        a, b = v0+(v1-v0)*i/n, v1
        ring = [c.at(s, v)[0] for s, v in ((s0, a), (s1, a), (s1, b), (s0, b))]
        if not Polygon(ring).exterior.is_ccw:
            ring.reverse()
        if walls.intersects(Polygon(ring)):
            print('stair in the way', s0)
            return
        muros.solid(('Concrete', code), [(*m, acera(*m)+rise*i-.04) for m in ring], [(*m, acera(*m)+rise*(i+1)) for m in ring], foot=False)


def turned(c, *sv):
    """Painted kerb that turns in beside a drive."""
    low_wall(path(c, *sv), .15, .17, 'd9a520', part=muebles)


chapa, fondo = scene.part('Mobiliario', 'Near Vallas de chapa'), scene.part('Mobiliario', 'Mid Fondo de vallas')


def mata(c, v, s0, s1, wide, tall, foot=1.6, tones=('3d5a2a', '4a6b30', '35502a')):
    """Dense growth behind a hoarding or a fence: one uneven leafy body, without the single leaves of a hedge."""
    rows = []
    for i, p in enumerate(run(c, v, s0, s1, 2.2)):
        k, h = 1 if (v(s0) if callable(v) else v) < 0 else -1, tall+rng.uniform(-.35, .5)
        a = c.at(c.sv(*p)[0])[1]
        rows.append([(*(m := shift(p, a, 0, w*wide*k)), acera(*p)+y) for w, y in ((.5, foot), (.5, h-.3), (.05, h+.1), (-.5, h-.5))])
    for i, (r, q) in enumerate(zip(rows, rows[1:])):
        for j in range(3):
            ring = [r[j], q[j], q[j+1], r[j+1]]
            uv = [(i*2.2*2, j*2), (i*2.2*2+4.4, j*2), (i*2.2*2+4.4, j*2+2), (i*2.2*2, j*2+2)]
            if k < 0:
                ring, uv = ring[::-1], uv[::-1]
            espesura.face(('Foliage', tones[(i+j) % 3], 'leaf'), *ring, uv=uv)
            m = c.line.interpolate(c.line.project(Point(r[0][:2])))                # dark body behind the leaves
            d = axis(r[0][:2], (m.x, m.y))
            espesura.face(('Foliage', '2b4020', 'plain'), *[(*shift(w[:2], d, -.1), w[2]-.08) for w in ring])
    scene.counts['matas m'] += round(s1-s0)


espesura = scene.part('Vegetación', 'Mid Matas tras las vallas')


def boards(c, v, s0, s1, tall, tones, size=2.4):
    """Flat painted boards. Each leans and shades a little differently."""
    pts = run(c, v, s0, s1, size)
    if v(s0) > 0:                                                               # the painted face looks at the street
        pts.reverse()
    for p, q in zip(pts, pts[1:]):
        a, top, w = axis(p, q), tall+rng.uniform(-.06, .06), rng.uniform(0, .05)
        ring = [(*(m := shift(r, a, 0, -w*(y > 0))), acera(*m)+y) for r, y in ((p, -.05), (q, -.05), (q, top), (p, top))]
        fondo.face(metal(rng.choice(tones)), *ring), fondo.face(metal('6f6a60'), *[(*shift(m[:2], a, 0, -.04), m[2]) for m in reversed(ring)])
    scene.counts['tableros m'] += round(s1-s0)


def hoarding(c, v, s0, s1, tall, tones):
    """Flat painted sheets, each a little dented and out of line, with an open seam between two. Posts and a rail stand behind."""
    pts = run(c, v, s0, s1, 1.05)
    side = -1 if (v(s0) if callable(v) else v) < 0 else 1
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        a, size, top, tone = axis(p, q), hypot(q[0]-p[0], q[1]-p[1]), tall+rng.uniform(-.1, .08), rng.choice(tones)
        lean = rng.uniform(-.015, .035)

        def at(u, y, w):
            m = shift(p, a, u*size, side*(w+lean*y/tall))
            return (*m, acera(*m)+y)
        dent = at(rng.uniform(.3, .7), tall*rng.uniform(.3, .75), rng.choice((-.035, .05, .06)))
        ring = [at(.008, -.05, 0), at(.992, -.05, .01), at(.992, top, .01), at(.008, top, 0)]
        for j in range(4):
            three = [ring[j], ring[(j+1) % 4], dent]
            fondo.face(metal(blend(tone, ('ffffff', '000000')[j % 2], .022)), *(three if side < 0 else three[::-1]))
        back = [at(0, -.05, .09), at(1, -.05, .09), at(1, tall-.1, .09), at(0, tall-.1, .09)]
        fondo.face(metal('565c5c'), *(back if side < 0 else back[::-1])), fondo.face(metal(tones[0]), *[(*shift(m[:2], a, 0, side*.02), m[2]) for m in (back if side > 0 else back[::-1])])
        if i % 4 == 0:
            m = shift(p, a, 0, side*.2)
            Q(muebles, *m, acera(*m), a).box(metal('7d8284'), -.04, .04, -.04, .04, -.1, tall+.1)
    scene.counts['chapa m'] += round(s1-s0)


def vine(c, v, s, tall, drop):
    """Creeper that hangs over a sheet from its top edge."""
    w = v(s) if callable(v) else v
    k = 1 if w < 0 else -1                                                      # towards the street
    for i in range(3):
        u, r, low_ = s+rng.uniform(-.25, .25), rng.uniform(.16, .34), tall-drop*rng.uniform(.6, 1)*(i+1)/3
        ring = [(*(m := c.at(u+x*r, w+k*(.1+.03*i))[0]), acera(*m)+y) for x, y in ((-.5, low_), (.35, low_+.1), (1, tall+.1), (-1, tall+.16))]
        setos.face(('Foliage', rng.choice(('4a6b30', '5d7d38', '6f873a')), 'leaf'), *(ring if k > 0 else ring[::-1]), uv=[(0, 0), (r*3, 0), (r*3, drop), (0, drop)])
    x, z, h, _ = spot(c, s, w+k*.15)
    flora.crown(setos, rng, [((x, z, h+tall), .28, .16)], ('4a6b30', '5d7d38'), 7, .34, .25, .6)


PODIO = 10.9                                                                     # wall of the podium, metres left of the axis


def panel(c, s, v, half, w0, w1, color, lift=.02, part=None):
    """Flat door, gate or opening on the street side of a wall at v."""
    x, z, h, a = spot(c, s, v)
    Q(part or muros, x, z, h, a).panel(color, '+v', lift, -half, half, w0, w1)


def stones(c, v, s0, s1, tall, code, rows=5):
    """Courses of split stone on the street side of a wall at v."""
    tones = [blend(code, t, k) for t, k in (('ffffff', .08), ('000000', .1), ('b08a60', .1), ('40382f', .1))]
    for p, q in zip(pts := run(c, v, s0, s1, 3), pts[1:]):
        a, size = axis(p, q), hypot(q[0]-p[0], q[1]-p[1])
        k = 1 if v < 0 else -1
        for r in range(rows):
            u = -rng.uniform(0, .5)
            while u < size:
                w = rng.uniform(.5, 1.1)
                lo, hi = max(.01, u), min(size-.01, u+w-.03)
                if hi-lo > .1:
                    ring = [(*(m := shift(p, a, d, k*.02)), acera(*m)+h) for d, h in ((lo, tall*r/rows+.02), (hi, tall*r/rows+.02), (hi, tall*(r+1)/rows-.015), (lo, tall*(r+1)/rows-.015))]
                    muebles.face(('Concrete', rng.choice(tones)), *(ring if k < 0 else reversed(ring)))
                u += w


# Winston Churchill, west arm, right: the white curved wall behind the verge, low wall and fence, garage entrance under brown stone, ramp walls of the towers.
low_wall(run(A, 6.5, 67.6, 96, 4), .7, .2, WHITEWALL)
low_wall(path(A, (92.6, 7.9), (95.6, 7.2), (99.2, 7.3), (100.6, 8.4), (100.9, 10.4)), 2.6, .35, STONEWALL), low_wall(path(A, (92.6, 7.9), (95.6, 7.2), (99.2, 7.3), (100.6, 8.4), (100.9, 10.4)), 2.8, .5, '6d5f50', 2.6)
block(A, 113.6, 122.4, 10.4, 12, -.1, 3.6, STONEWALL), stones(A, 10.4, 113.6, 122.4, 3.4, STONEWALL), panel(A, 118.2, 10.36, 2.4, 0, 2.5, metal('3a3f40'))
# Beside the tower with the drum: tan gate walls with a dark door between them, and a large transformer set back on its own floor.
OCRE = 'c9ab80'
low_wall(path(A, (130.6, 11.2), (132.2, 11.3)), 2.9, .3, OCRE), low_wall(path(A, (129.2, 7), (129.3, 9.6), (129.4, 11.8)), 2.9, .3, OCRE), low_wall(path(A, (129.45, 11.3), (130.45, 11.3)), 2.3, .08, '24282a')
low_wall(path(A, (122.6, 9.8), (126, 9.7), (129, 9.7)), 2.1, .25, OCRE)
block(A, 125.2, 128.6, 6.9, 9.3, -.1, .1, 'a7a196', False)
low_wall(path(A, (166, 7.4), (170, 8.6), (174, 11)), (1, 1.6), .2, WHITEWALL)
low_wall(path(A, (192.8, 6.9), (198, 7.1)), (.6, 1), .22, CREAM)
low_wall(path(A, (238.4, 9.4), (243.6, 10)), .55, .25, WHITEWALL)
# West arm, left: lawn corner, booth with a green awning, wall on a stone foot between posts, then the long hoarding.
low_wall(run(A, -10.3, 56, 79.6, 3.2), 2.5, .18, '9a9284')
for i in range(8):
    x, z, h, a = spot(A, 56+3.3*i, -10.26)
    Q(muros, x, z, h, a).box(CONC, -.15, .15, -.14, .15, -.05, 2.6)
stones(A, -10.2, 56.2, 79.4, 1.1, '8d7f6a', 3), panel(A, 71, -10.2, 2.2, 0, 2.4, metal('7e8587'))
x, z, h, a = spot(A, 46, -12)
f = Q(muros, x, z, h, a)
f.box(('Concrete', 'd8d4c6'), -1, 1, -.9, .9, -.05, 2.3), f.box(metal('3d6b4c'), -1.3, 1.3, -1.2, 1.5, 2.3, 2.5, foot=True), f.panel(metal('2b3a3d'), '+v', .91, -.75, .75, 1, 1.95)
low_wall(path(A, (88.6, -10.4), (92, -10.9)), .8, .2, 'd8d4c6')
low_wall(path(A, (116.9, -10.8), (121.9, -10.8)), 2.3, .12, 'c2c5c4'), panel(A, 119.4, -10.72, .02, .1, 2.2, metal('7b8082'))
low_wall(run(A, -11.6, 153.8, 165.6, 4), 2.3, .15, 'b5b0a2'), low_wall(path(A, (165.1, -7.3), (165.3, -11.5)), 2.8, .06, 'c0bab0'), low_wall(path(A, (153.6, -9.8), (156.6, -9.8)), 2.2, 1.6, 'aca798'), panel(A, 155.1, -9, 1, 0, 1.9, metal('585c5b'))
low_wall(path(A, (186.2, 5.7), (186.7, 8), (188, 11.6)), (.5, 2.4), .2, 'dcc9a0')
block(A, 183.3, 185.4, 6.1, 6.9, -.1, .85, WHITEWALL)
block(A, 102.2, 105.4, 12.4, 13.2, -.1, 4.2, '6d6255'), panel(A, 103.8, 12.36, 1.4, 0, 2.6, metal('24282a')), block(A, 109, 113.4, 8.6, 9.4, -.1, 1.5, '6d6255')
low_wall(run(A, lambda s: 8.6+.05*(s-33), 33, 64, 4), (4.6, 3.2), .25, WHITEWALL)
GREYS = ('8b9596', '98a2a2', '828c8e', 'a1a9a7')
boards(A, lambda s: edge(A, -1)(s)-1.5, 165, 232, 2.9, ('c6c1b6', 'c0bab0', 'ccc7bd', 'bcb7ad')), hoarding(A, lambda s: edge(A, -1)(s)-3.6, 232, 270.6, 2.6, ('4d5750', '566159', '48524c', '5b665c'))
boards(A, knots((21.4, 14.6), (24.4, 9.6), (28.4, 7.3), (33.6, 6.2)), 21.4, 33.6, 2.1, ('cfc9ba', 'c8c2b3', 'd5cfc1'), 1.2)
hoarding(N, knots((0, -7.8), (8, -8.7), (30, -8.2), (52.4, -7.6)), 0, 52.4, 2.5, GREYS)
low_wall([A.at(270.5, edge(A, -1)(270.5)-3.6)[0], N.at(.1, -7.8)[0]], 2.4, .06, '4a5f50')
mata(A, lambda s: edge(A, -1)(s)-3.6, 165.5, 197, 2, 3.5, 1.6, ('7d9440', '8ba24a', '6f873a'))
for s, drop in ((7.6, 1), (18.2, 1.6), (21.4, 2), (27, .7), (43.4, 1.1)):       # single creepers, as the panoramas show them
    vine(N, knots((0, -7.8), (8, -8.7), (30, -8.2), (52.4, -7.6)), s, 2.5, drop)
for s, drop in ((237, .8), (254.4, 1.2)):
    vine(A, lambda s: edge(A, -1)(s)-3.6, s, 2.6, drop)

# East arm, right: pole island, red paving before a white wall with two dark doors, drives between white walls.
low_wall(path(N, (15.9, 8.7), (20, 9), (25.2, 9.4)), 2.7, .28, WHITEWALL), low_wall(path(N, (15.9, 8.6), (14.6, 12.4)), 2.7, .28, WHITEWALL), low_wall(path(N, (25.2, 9.3), (25.6, 12.4)), (2.7, 2.2), .28, WHITEWALL)
for s in (17.2, 20.4):
    panel(N, s, 8.53+.075*(s-15.9), .62, 0, 2.15, metal('232628'), .05)
hedge(N, lambda s: 9.3+.08*(s-16), 16.6, 24.6, 2.65, .8, .7, True)
low_wall(path(N, (29.8, 7.9), (32, 11), (33.2, 15)), (.9, 1.3), .25, WHITEWALL), low_wall(path(N, (29.72, 7.8), (31.85, 11), (33.05, 15)), .3, .3, 'd9a520')
low_wall(path(N, (34, 12.6), (38.6, 12.2)), .3, .25, WHITEWALL)
low_wall(path(N, (38.9, 9.5), (44, 9.5), (48.4, 9.3)), (1.1, 2.5), .3, WHITEWALL), low_wall(path(N, (48.4, 9.3), (48.6, 15.6)), 2.5, .3, WHITEWALL), low_wall(path(N, (38.9, 9.5), (39.2, 14)), 1.1, .3, WHITEWALL)
low_wall(path(N, (54.4, 10), (54.6, 15.6)), 2.5, .3, WHITEWALL), block(N, 48.45, 54.75, 12, 12.6, 2.5, 3.5, WHITEWALL)
curved = path(N, (71, 11.6), (71.6, 9.7), (74, 9.1), (78, 9), (82, 9.5), (84.4, 10.8), (85, 12.8))
low_wall(curved, .95, .22, CREAM), hedge(N, 0, 72, 84, .3, 1.7, 1.1, True, path(N, (72.2, 10.9), (75, 10.1), (80, 10.1), (83.6, 11.6)))
oval = [(88.9, 11), (90, 9.9), (93.4, 9.5), (96.8, 9.9), (98.2, 11.2)]
low_wall(path(N, *[(s, v+.7) for s, v in oval]), .85, .2, WHITEWALL), hedge(N, 0, 89, 98, .2, 1, .9, False, path(N, (89.8, 12), (93.4, 11.3), (97.4, 12)))
for i, v in enumerate((11.9, 13.1, 14.3)):                                      # stepped planters
    low_wall(run(N, v, 99.8, 103.2, 4), .5+.35*i, .18, WHITEWALL), hedge(N, v+.55, 99.9, 103.1, .3+.35*i, .7, .5)
low_wall(path(N, (59.8, 9.6), (60, 13)), 1, .2, WHITEWALL)
for s in (103.9, 110.9):                                                        # side walls of the grey ramp with a pipe rail
    low_wall(path(N, (s, 7.9), (s, 12), (s, 16)), (1.5, 1.1), .28, WHITEWALL)
    for w in (1.75, 2):
        muebles.tube(STEEL, [(*(p := N.at(s, v)[0]), acera(*p)+w-.04*(v-7.9)) for v in (7.9, 12, 16)], .025, 4)
low_wall(path(N, (110.9, 11.2), (114, 13.6), (118, 14.4), (121.6, 13.4)), .8, .22, CREAM), hedge(N, 0, 111, 121, .3, 1.5, 1.1, True, path(N, (111.6, 13), (114, 14.8), (118, 15.6), (121.6, 14.8)))
low_wall(path(N, (122.4, 13.9), (126.6, 14)), .5, .25, CREAM), hedge(N, 14.5, 122.6, 126.6, 0, .9, 1)
low_wall(path(N, (197.3, 6.6), (196.9, 10), (195.6, 13.4)), 1.9, .2, WHITEWALL)
low_wall(path(N, (199, 7.6), (202.4, 7.9)), 1.05, .42, '9a8f7e')
# Terrace under a brown awning, cream planters and ramp walls.
block(N, 210.8, 219.4, 9.4, 14, -.1, .55, 'c9b795', False), stair(N, 212.4, 215, 8.4, 9.5, 4, 'c9b795'), low_wall(path(N, (215.4, 9.2), (219.6, 9.3)), 1.1, .3, CREAM), low_wall(path(N, (210.6, 9.2), (211.9, 9.2)), 1.1, .3, CREAM)
for s in (211.4, 218.8):
    for v in (9.9, 13.6):
        x, z, h, a = spot(N, s, v)
        Q(muros, x, z, h, a).box(('Concrete', CREAM), -.18, .18, -.18, .18, .5, 3.1)
x, z, h, a = spot(N, 215, 11.6)
f = Q(muros, x, z, h, a)
f.prism(('Concrete', '4a2f28'), [(-2.4, 3.05), (2.8, 3.05), (2.8, 3.25), (1.6, 4.3), (-2.4, 4.3)], -4.3, 4.3)
muebles.tube(BLACK, [(*(p := N.at(212.3, v)[0]), acera(*p)+h) for v, h in ((8.3, .95), (9.5, 1.55), (10.4, 1.55))], .03, 4)
low_wall(path(N, (221, 11.4), (222.4, 9.9), (225.6, 9.6), (229.4, 10), (230.4, 11.4)), 1.05, .25, CREAM), hedge(N, 0, 222, 230, .3, 1.5, 1, True, path(N, (222, 11.6), (225.6, 10.9), (229.6, 11.4)))
low_wall(path(N, (235.4, 11.8), (235.8, 10.3), (238.4, 10), (240.6, 10.3)), .95, .25, CREAM), low_wall(path(N, (247.6, 13), (248, 10.3), (250.4, 9.7), (253, 10), (253.6, 11.4)), 1.7, .25, CREAM)
hedge(N, 0, 235.6, 240.4, .2, 1.4, 1, True, path(N, (236.2, 11.6), (240.4, 11.5))), hedge(N, 0, 248, 253, .9, 1.4, 1, True, path(N, (248.8, 11.6), (252.6, 11.2)))

# East arm, left: curved steps and cream wall before a mapped outline, then the portico and the podium that the map lacks.
stair(N, 62.4, 66.4, -7.2, -8.8, 5, 'd9d6cc')
low_wall(run(N, -10.4, 83, 92.6, 4), 3.4, .2, 'e0dcd1'), panel(N, 89.4, -10.3, 1.4, 2, 2.3, metal('8b7f6a')), panel(N, 84.6, -10.3, .9, 2, 2.3, metal('8b7f6a'))
block(N, 99, 164, -18.2, -24, -.1, 7.6, 'e0ddd4', False), block(N, 97.5, 165, -14.2, -18.2, 4.7, 8.4, 'e7e4dc', False)
for i in range(17):
    x, z, h, a = spot(N, 99.5+4.05*i, -14.9)
    Q(muros, x, z, h, a).box(('Concrete', 'e7e4dc'), -.36, .36, -.36, .36, -.1, 4.75)
for i in range(16):
    panel(N, 101.4+4.05*i, -18.14, 1.6, .05, 3.4, metal('20282c'), .03)
low_wall(run(N, -14.5, 104.6, 125.6, 4), .5, .22, STONES[2][1]), low_wall(run(N, -14.5, 128.8, 140.6, 4), .5, .22, STONES[2][1])
# The podium beyond it.
block(N, 166, 204.6, -PODIO, -20, -.1, 7.2, 'e3e1da', False), block(N, 214, 227.4, -PODIO, -20, -.1, 7.2, 'e3e1da', False), block(N, 204.6, 214, -17, -20, -.1, 7.2, '4c4b48', False)
block(N, 166, 227.4, .9-PODIO, -PODIO, 4.9, 7.2, 'ece9e2', False), block(N, 204.6, 214, -PODIO, -17, 4.9, 7.2, 'ece9e2', False)
for s, half, w0, w1, code in ((172.2, 1, 0, 2.1, '3f4a45'), (177.6, 2.4, 0, 2.7, '26292a'), (183.6, 1.2, 0, 2.3, '3a3e40'), (190.4, .7, 3.1, 4, '4b4642'), (219, .7, 1.7, 2.5, '5f8279'), (224.4, .7, 1.7, 2.5, '5f8279')):
    panel(N, s, -PODIO, half, w0, w1, metal(code))
x, z, h, a = spot(N, 210.4, -13.4)
f = Q(muros, x, z, h, a)
f.box(('Concrete', 'dedbd2'), -1.3, 1.3, -.9, .9, -.05, 2.5), f.panel(metal('2e4a46'), '+v', .91, -1.1, 1.1, 1, 2), f.box(metal('d9a520'), -1.5, 1.5, -1.05, 1.15, -.05, .2)
f.lathe([GOLD, ('Concrete', 'dedbd2')], [(.38, -.05), (.38, .9), (.34, 4.95)], 12, u=-1.9, v=.8, cap=False)
x, z, h, a = spot(N, 229.4, -8.6)
for i in range(10):                                                             # corner of raised blocks
    w = .36 if i % 2 else .46
    Q(muros, x, z, h, a).box(('Concrete', 'e6e2d6'), -w, w, -w, w, .5*i-.05, .5*i+.46, foot=True)

# Roberto Lewis. Churchill's foot: white garden wall at the corner, then a dark one behind a closed row of palms. Farther down house walls, fences and planters, estimated from flat photos.
low_wall(run(B, -7.7, 11, 19, 4), 2.3, .2, WHITEWALL), low_wall(run(B, -8.1, 19, 39, 4), 2.3, .2, '55534f'), low_wall(run(B, -7.6, 90, 108.6, 4), 2.1, .2, 'b7a68c'), low_wall(run(B, -7.9, 114.4, 139, 4), 2.1, .2, 'a89a84'), low_wall(run(B, -7.9, 145.4, 158.5, 4), 1.9, .2, 'b9ad98')
panel(B, 99.6, -7.5, 1.3, 0, 2, metal('3c3f40')), panel(B, 126, -7.8, 1.5, 0, 2, metal('2d3a4c'))
for s in (90, 98, 101.2, 108.6, 114.4, 124.2, 127.8, 139, 145.4):
    x, z, h, a = spot(B, s, -7.75)
    Q(muros, x, z, h, a).box(('Concrete', 'c4b59c'), -.22, .22, -.22, .22, -.05, 2.5)
x, z, h, a = spot(C, 47, 6.3)                                                   # disused pump house: a plain box with a mossy slab on top
f = Q(muros, x, z, h, a)
f.box(('Concrete', 'b08a62'), -1.9, 1.9, -1.1, 1.1, -.1, 2.2), f.box(('Concrete', '8a867a'), -2.1, 2.1, -1.3, 1.3, 2.2, 2.4, foot=True)
low_wall(run(C, 6.6, 71, 103, 4), .5, .18, 'a59c88'), low_wall(run(C, -6.6, 56, 73, 4), .45, .2, 'cfc4ae'), low_wall(run(C, -6.4, 80, 90, 4), .45, .2, 'cfc4ae'), low_wall(run(C, -6.2, 106, 123, 4), .45, .2, 'cfc4ae')
low_wall(path(C, (134.6, -5.4), (134.6, -6.6)), 1, .6, 'e4e1d8')
mata(C, 7.3, 71.4, 102.6, .8, 1.7, 0)

turned(N, (53.1, -4.2), (53.7, -5.4), (53.9, -7.5)), turned(A, (186, 3.1), (186.3, 5.3)), turned(N, (203.6, 6.3), (202.9, 7.4)), turned(N, (207.8, 6.3), (208.4, 7.6), (209.6, 8.4)), turned(N, (222, 6.6), (222.4, 8)), turned(A, (101.7, 3.6), (101.1, 4.6))
turned(N, (87, 9.4), (92.4, 9)), turned(N, (68.2, 9.6), (71.2, 9.7))

# Trees ------------------------------------------------------------------------------------------------
follaje, copas = scene.part('Vegetación', 'Near Follaje'), scene.part('Vegetación', 'Mid Troncos y copas')


def tree(kind, c, s, v, lift=0., **options):
    x, z, h, _ = spot(c, s, v)
    if solid.distance(Point(x, z)) < .25 or road.distance(Point(x, z)) < .2 or TAKEN.contains(Point(x, z)):
        print('tree in the way', kind.__name__, s, v)
        return
    if not walk.contains(Point(x, z)):
        h = ground(x, z)
    kind(scene, follaje, follaje if options['height'] < 3.5 else copas, x, z, h-.05+lift, **options)
    clear.add(x, z, .35)
    scene.counts[kind.__name__] += 1


def areca(scene, near, core, x, z, h, height=4, stems=5, feet=None, spread=.28):
    """Clump of slender palms: thin leaning stems from one foot, each with a few arching fronds.
    Past the sixth stem the clump is closed, so the stems inside get fewer and simpler fronds."""
    for i in range(stems):
        full = i < 6
        a = tau*i/min(stems, 6)+rng.uniform(-.4, .4) if full else rng.uniform(0, tau)
        tall = height*rng.uniform(.62, 1)*.72
        r = rng.uniform(.3, 1)*spread if full else spread*rng.uniform(.1, .95)
        foot = (*shift((x, z), (cos(a), sin(a)), r), h)
        top = (*shift((x, z), (cos(a), sin(a)), r+.1+tall*rng.uniform(.1, .22)*(1 if full else .6)), h+tall)
        flora.limb(near, ('Foliage', '8f9a58', 'bark'), [foot, top], [.045, .035], 4 if full else 3)
        if feet:
            flora.limb(near, ('Foliage', feet), [foot, tuple(u+(v-u)*.3 for u, v in zip(foot, top))], [.06, .055], 4)
        n, shape = (4, ((0, .03), (.26, .17), (.42, .21), (.34, 0))) if full else (3, ((0, .06), (.5, .25), (.52, 0)))
        for j in range(n):
            b = a+tau*j/n+rng.uniform(-.5, .5)
            rise, size, q, along, rib = rng.uniform(.45, 1.15), height*rng.uniform(.36, .5), top, 0, []
            for step, half in shape:
                along += step*size
                q = (q[0]+cos(b)*cos(rise)*step*size, q[1]+sin(b)*cos(rise)*step*size, q[2]+sin(rise)*step*size)
                rise -= 1.1*step+.3*(step > 0)
                rib.append((q, half*min(1.3, height/3.4), along))
            tone = flora.pick(rng, flora.FRONDS, .3+.5*(j % 2))
            for sign in (1, -1):
                side = [(m[0]-sin(b)*sign*w, m[1]+cos(b)*sign*w, m[2]-.6*w) for m, w, _ in rib]
                for (m, v, s, ), (n_, w, u), e, f in zip(rib, rib[1:], side, side[1:]):
                    ring, uv = [m, n_, f, e], [(s*.6, 0), (u*.6, 0), (u*.6, sign*w*.6), (s*.6, sign*v*.6)]
                    if not w:
                        del ring[2], uv[2]
                    near.face(('Foliage', tone, 'palm'), *ring[::sign], uv=uv[::sign])


def arbusto(part, x, z, h, size, tones):
    """Rounded bush in other tones than the green of the kit."""
    c = (x, z, h+size*.45)
    flora.lobe(part, ('Foliage', tones[0], 'leaf'), rng, c, size*.48, size*.42, size*.5, 6, scale=1.7)
    flora.crown(part, rng, [(c, size*.52, size*.5)], tones, 20, size*.6, .25, .6)


ROJO, PLATA = ('3a2326', '57323a', '6b4040'), ('4f5d4a', '6f7e69', '869580')
for c, s, v, tall in ((A, 219.3, 4, 5), (A, 231.8, 6.2, 5), (A, 252.2, 7.2, 5), (A, 116, -9.8, 5.4), (A, 123.5, -10.1, 5),
                      (N, 17, 6.6, 3.4), (N, 22.3, 7, 4.4), (N, 118.2, 6.6, 5), (N, 120.6, 7, 5.4),
                      (N, 176, 9.6, 5.4), (N, 223.6, 11.4, 5), (N, 226.8, 11.2, 5.4), (N, 236.8, 11.2, 5), (N, 239.6, 11.2, 5.4), (N, 249.4, 11.2, 4.6), (N, 252, 11, 5), (N, 93.2, -9.6, 2.4), (N, 96.6, -9.9, 2.4), (N, 163.2, -10.8, 4)):
    tree(areca, c, s, v, height=tall)
# Dense clumps, with the stems counted in the panoramas: place, height, stems, radius of the foot.
for c, s, v, tall, stems, spread in ((A, 161.4, 7, 6.2, 13, .7), (A, 194.9, 4, 5.6, 18, .6), (A, 209.2, 4.1, 5.6, 13, .5), (N, 55.9, 10.7, 7.4, 13, .9), (N, 58.3, 10.8, 7, 12, .9), (N, 74.8, 10.9, 7, 21, .8), (N, 81, 10.9, 6.8, 21, .8),
                                     (N, 181, 9.4, 5.8, 13, .6), (N, 186.8, 9.4, 5.6, 13, .6), *[(B, 19.6+2.4*i, -6.7-.25*(i % 2), 5.2+.5*(i*.7 % 1), 9, .5) for i in range(9)]):
    tree(areca, c, s, v, height=tall, stems=stems, spread=spread, feet='e4e1d6' if c is A and s < 165 else None)
for c, s, v, tall, wide in ((A, 74, 6, 7.5, 3.2), (A, 25, 7.5, 9.5, 4), (A, 60, 8.6, 6, 2.4), (B, 103.6, -6.5, 9, 4.2), (B, 39.6, -7.6, 7, 2.6), (B, 156, -6.4, 6.5, 2.6), (C, 54, 6.6, 8.5, 3.6), (C, 23, 6.8, 8.5, 3.4),
                            (N, 86, -9.2, 5.5, 2.2), (N, 112, -12.2, 4.4, 1.9)):
    tree(flora.broad_tree, c, s, v, height=tall, spread=wide)
for c, s, v, tall, wide in ((C, 60.6, -5.6, 3.6, 1.6), (C, 68, -5.6, 3.8, 1.7), (C, 116, -5.3, 3.4, 1.5), (C, 131.8, -5.2, 3.6, 1.3), (C, 27.4, 6.2, 2.2, 1.2), (A, 268, 11.4, 3.6, 1.9), (B, 133.6, -6.9, 4, 1.5)):
    tree(flora.round_tree, c, s, v, height=tall, spread=wide, clipped=False)
for c, s, v, tall, reach in (
        (A, 38, -12, 5.4, 2.1), (A, 41.6, -12.6, 6, 2.2), (A, 47.2, -10.4, 3, 1.8), (A, 112, 4.4, 4.6, 1.9), (A, 275, 12.6, 3, 1.7),
        (N, 28.2, 10.4, 2.6, 1.6), (N, 36.6, 14.2, 3.2, 1.6), (N, 93.6, 13, 7.6, 2), (N, 90.8, 12.8, 8, 2), (N, 96.4, 13, 8.4, 2), (N, 161.4, 5.9, 4.4, 2.2),
        (N, 106.2, -9.6, 1.5, 1.7), (N, 109.6, -12, 2.4, 1.9), (N, 115.6, -11.8, 3, 2.2), (N, 120, -9.9, 1.6, 1.8), (N, 124, -11.6, 2.8, 2.1), (N, 130.2, -11.4, 2.8, 2.1), (N, 134.6, -9.6, 1.6, 1.8), (N, 138.6, -11.6, 3, 2.2),
        (N, 152, -9.8, 3.4, 2.1), (N, 157, -11.6, 2.4, 1.9), (N, 218.4, -10, 4.4, 1.9), (N, 223.4, -10, 4.2, 1.9), (N, 209.2, 9.6, 2, 1.2),
        (C, 75, 5.6, 6, 2.4), (C, 81.6, 5.6, 6.6, 2.5), (C, 88.4, 5.6, 6.2, 2.4), (C, 95, 5.5, 6.8, 2.5), (C, 101.4, 5.5, 6, 2.4), (C, 43.4, 5.7, 5.2, 2.2), (C, 32.8, 6, 2.4, 1.6), (C, 30.4, 6.2, 2, 1.4)):
    tree(flora.palm, c, s, v, height=tall, reach=reach, fronds=11 if tall > 3 else 8)
for s, v in ((138.5, -11.1), (140.2, -10.7), (141.9, -11.1)):                    # cycads on the island in the tiled forecourt
    x, z, h, _ = spot(A, s, v)
    flora.spider(scene, follaje, x, z, h, 1.9), flora.spider(scene, follaje, x, z, h+.25, 1.5)
    clear.add(x, z, .5)
for c, s, v, tall in ((N, 40, 7.5, 9), (N, 43.9, 7.7, 8.4), (N, 47.2, 7.8, 9.4)):    # tall thin palms in the bare strip
    x, z, h, a = spot(c, s, v)
    Q(copas, x, z, h, a).lathe(('Foliage', '7b7264', 'bark'), [(.14, -.05), (.1, .7), (.08, tall-4.4)], 6, cap=False)
    tree(flora.palm, c, s, v, lift=tall-4.5, height=4.5, reach=1.8, fronds=12)
# Low planting of the islands and beds. Palette: green unless named.
for c, s0, s1, v, size, step, tones in (
        (A, 196.8, 200.2, 3, 1.15, 1.25, ROJO), (A, 196.6, 199.8, 5.2, 1, 1.5, ROJO), (A, 250.6, 254.8, 6.4, .9, 1.3, None), (A, 208, 212.4, 3.4, .45, 1.5, None), (A, 230.8, 233, 7, .8, 1.1, ROJO), (A, 263.6, 272, 9.6, .8, 1.7, None), (A, 262.8, 265, 11, 1.7, 2, None),
        (N, 117.4, 121.8, 5.5, .8, 1.1, ('5d5a24', '7c6a2a', '8d7c34')), (N, 117.8, 121.6, 8.2, .9, 1.2, None), (N, 159.6, 163.2, 5.2, .8, 1, None), (N, 159.8, 163, 6.7, .8, 1, None), (N, 179.4, 189.2, 8, .75, 1.05, None), (N, 180, 188.8, 10.2, 1.1, 1.5, None),
        (N, 105.2, 125, -8.7, .6, 1.3, None), (N, 105.6, 125, -10.6, 1.3, 1.7, None), (N, 105.4, 125, -13, 1.9, 2.2, None), (N, 111.4, 117, -9.7, 1, 1, ROJO), (N, 112, 114, -11.2, 2, 2.6, PLATA), (N, 129.4, 140.4, -8.4, .6, 1.3, None), (N, 129.6, 140.4, -10.4, 1.3, 1.7, None), (N, 129.6, 140, -12.8, 1.9, 2.3, None), (N, 132, 133, -11, 2.1, 3, PLATA),
        (N, 151, 161.6, -8.6, .55, 1.2, None), (N, 154, 161, -9.8, .8, 1.3, ('4f5a24', '69702f', '7d8038')), (N, 156, 158, -10.6, 1.8, 2.6, PLATA), (N, 217, 226, -8.6, .8, 1.5, None), (N, 217, 226, -11, 1.3, 1.9, None),
        (A, 39.4, 47.4, -11.6, 1.5, 1.5, None), (A, 39, 47.2, -10.2, 1, 1.2, None), (A, 148, 152.6, -12, .5, 1, None), (A, 138, 142.2, -10.1, .45, 1, None), (N, 56, 59.4, 9.4, 1.1, 1.4, None), (N, 174.8, 177.4, 8.4, .8, 1.1, None)):
    for i in range(int((s1-s0)/step)+1):
        x, z, h, a = spot(c, s0+step*i+rng.uniform(-.2, .2), v+rng.uniform(-.25, .25))
        if walk.contains(Point(x, z)):
            kind = rng.random()
            if tones:
                arbusto(setos, x, z, h, size*rng.uniform(.85, 1.15), tones)
            elif kind < .2:
                flora.heliconia(scene, setos, x, z, h, size*1.2)
            elif kind < .32 and size < 1:
                flora.spider(scene, setos, x, z, h, size*.8)
            else:
                flora.shrub(scene, setos, x, z, h, size*rng.uniform(.85, 1.15))
for c, v, s0, s1, n in ((N, -6.6, 1, 49, 18), (A, -7.9, 236, 269, 10), (A, -7.6, 168, 230, 9), (A, 6.4, 34, 66, 7), (B, -6.8, 12, 38, 6), (N, 7.6, 39.6, 47.8, 8)):      # weeds
    for _ in range(n):
        s = rng.uniform(s0, s1)
        x, z, h, a = spot(c, s, v+rng.uniform(-.7, .7))
        if walk.contains(Point(x, z)) and road.distance(Point(x, z)) > .3:
            flora.shrub(scene, setos, x, z, h-.03, rng.uniform(.3, .7)*(.55 if v == 7.6 else 1))
for c, s, v, r in ((A, 110.4, 4, .5), (A, 210.8, 4.4, .25), (A, 211.5, 3.8, .22), (A, 210.2, 3.6, .2), (N, 119, -12.9, .6), (N, 24.6, 5.9, .2), (N, 20.4, 5.7, .22), (N, 19.6, 5.6, .18)):   # boulders and loose stones
    x, z, h, a = spot(c, s, v)
    Q(muebles, x, z, h, a).lathe(('Concrete', 'd5d1c6' if r < .6 else 'e4e2da'), [(r*.8, 0), (r, r*.4), (r*.7, r*.95), (0, r*1.15)], 7)

# Furniture ------------------------------------------------------------------------------------------
altos = [scene.part('Mobiliario', 'Mid Postes de '+name) for name in ('Churchill oeste', 'Churchill este', 'Roberto Lewis')]


def set_(make, c, s, v, r=.25, part=None, **options):
    x, z, h, a = spot(c, s, v)
    if not walk.contains(Point(x, z)) or not clear.take(x, z, r):
        print('no room', getattr(make, '__name__', ''), s, v)
        return
    make(part or muebles, x, z, h, a, **options)
    scene.counts[getattr(make, '__name__', 'pieza')] += 1


def utility(part, x, z, h, a, wood=False, foot='d9a520', tall=10.5, high=1.3, block=False, pipes=()):
    """Concrete or wooden pole with crossarms, painted foot and strapped conduits."""
    f = Q(part, x, z, h-.05, a)
    if wood:
        f.lathe(WOOD, [(.17, 0), (.11, tall)], 7)
        for w, m in ((tall-.4, .95), (tall-1.3, .8)):
            f.box(('Concrete', '54443a'), -.06, .06, -m, m, w, w+.11, foot=True)
    else:
        kit.utility_pole(part, x, z, h-.05, tall, a)
    f.box(DARK, -.045, .045, -.42, .42, 7.55, 7.63, foot=True)
    if foot:
        f.lathe(metal(foot), [(.235, 0), (.215, high)], 8, cap=False)
    if block:
        f.box(GOLD, -.42, .42, -.42, .42, 0, .6)
    for i, code in enumerate(pipes):
        f.lathe(metal(code), [(.075, 0), (.065, 4.6+.5*i)], 6, u=-.2+.2*i, v=-.2)


def pipe(part, x, z, h, a, tall=.95, color='d9a520', thick=.07):
    Q(part, x, z, h, a).lathe(metal(color), [(thick, 0), (thick, tall)], 7)


def flex(part, x, z, h, a, color='7a3b30'):
    """Red-brown flexible post with pale bands."""
    tone, pale_ = metal(color), metal('d9d5ca')
    Q(part, x, z, h, a).lathe([metal('2c2c2b'), tone, pale_, tone, pale_, tone], [(.17, 0), (.05, .07), (.045, .62), (.045, .72), (.045, .8), (.045, .9), (.04, 1.02)], 7)


def bloque(part, x, z, h, a, wide=.34, tall=.55, code='d9a520'):
    """Painted concrete block."""
    f = Q(part, x, z, h, a)
    w = wide*.82
    f.part.solid(metal(code), [f.p(*q, -.04) for q in ((-wide, -wide), (wide, -wide), (wide, wide), (-wide, wide))], [f.p(*q, tall) for q in ((-w, -w), (w, -w), (w, w), (-w, w))], foot=False)


def stand(part, x, z, h, a, color='d9a520', tall=1.5):
    """Blank plate on a post in a painted foot."""
    f = Q(part, x, z, h, a)
    f.lathe(GOLD, [(.26, 0), (.26, .1), (.05, .14), (.03, .2), (.03, tall)], 8, cap=False)
    f.box(metal(color), -.32, .32, -.02, .02, tall-.5, tall, foot=True)


def hydrant(part, x, z, h, a, color='b0392b'):
    red, f = metal(color), Q(part, x, z, h, a)
    f.lathe(red, [(.17, 0), (.17, .05), (.11, .07), (.11, .52), (.15, .55), (.14, .63), (.05, .74), (0, .77)], 8, cap=False)
    for k in (1, -1):
        f.bend(red, [(k*.08, .42), (k*.2, .42)], .055, 6)


def case(part, x, z, h, a, color='6d7f71', wide=.62, tall=1.5):
    """Utility cabinet with two doors on a plinth."""
    f = Q(part, x, z, h, a)
    f.box(CONC, -wide, wide, -.34, .34, -.02, .12)
    f.box(metal(color), -wide+.05, wide-.05, -.28, .28, .12, tall, foot=True)
    for u in (-wide/2, wide/2):
        f.panel(metal(blend(color, 'ffffff', .12)), '+v', .293, u-wide/2+.08, u+wide/2-.08, .2, tall-.1)


def dumpster(part, x, z, h, a):
    """Green metal container with sloping lids."""
    f, deep = Q(part, x, z, h, a), metal('2f6b3c')
    f.prism(metal('357a45'), [(-.75, .15), (.75, .15), (.75, 1.25), (-.75, 1.55)], -1.05, 1.05)
    for u in (-.55, 0, .55):
        f.panel(deep, '+v', .76, u-.03, u+.03, .2, 1.2)
    f.box(deep, -1.12, 1.12, .7, .82, 1.15, 1.27, foot=True)


def globe(part, x, z, h, a, tall=3):
    """Garden lamp: dark post with a pale globe."""
    f = Q(part, x, z, h, a)
    f.lathe([DARK, DARK, metal('f0ead6'), metal('f0ead6'), metal('f0ead6')], [(.1, 0), (.045, .2), (.045, tall), (.17, tall+.12), (.17, tall+.3), (0, tall+.42)], 8)


# Every pole, wire and light stands in at least one panorama. Roberto Lewis shows none on its slope, and one light at its foot.
ROWS = [[(A, 30.6, -12, dict(foot=None)), (A, 54.8, -10.2, dict(wood=True, foot='d9a520', high=.9)), (A, 79.6, 5.4, dict(foot=None)), (A, 124.3, 6.3, dict(block=True, pipes=('3f6f9f', '3f6f9f')))],
        [(A, 253.6, 6.8, dict(pipes=('4a78a8', '4a78a8'))), (N, 9, 6.8, dict(pipes=('4a78a8', '4a78a8'))), (N, 55.2, 7.1, dict(foot=None)), (N, 77.6, 6.4, dict(foot=None)), (N, 103.7, 5.5, dict(high=2)), (N, 144, 5.4, dict(block=True)),
         (N, 172.6, 5.4, dict(foot=None, pipes=('3f78b0', '3f78b0'))), (N, 198.3, 6.4, dict(block=True, pipes=('b4b9ba', 'b4b9ba', 'b4b9ba'))), (N, 223.2, 7.4, dict(foot=None, pipes=('b4b9ba',))), (N, 252.2, 7.4, dict(foot=None))]]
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
    for v, w, r, sag in ((-.65, 10.1, .012, .5), (.65, 10.1, .012, .6), (-.4, 7.66, .026, .8), (.2, 6.4, .034, 1.1)):
        ends = []
        for i, (x, z, h, a) in enumerate(tops):
            p, q = tops[max(0, i-1)], tops[min(len(tops)-1, i+1)]
            d = (q[0]-p[0])*a[0]+(q[1]-p[1])*a[1]
            ends.append((*shift((x, z), a, 0, v if d > 0 else -v), h+w))
        kit.wires(cables, ends, sag, r)
for c, s, v, tall in ((A, 66.6, 4.8, 8), (N, 239.6, -5.2, 8), (C, 104.4, -5, 8)):
    set_(kit.light_pole, c, s, v, .2, altos[0 if c is A else 1 if c is N else 2], height=tall)
set_(pipe, N, 46.4, 7.2, .1, tall=1.1, color='b0392b', thick=.05), set_(globe, N, 35.4, 11.4, .2), set_(globe, N, 48.9, 8.6, .15, tall=2.6)
for c, s, v in ((A, 60.3, 2.6), (A, 60.3, 3.9), (A, 66.8, 3.6), (N, 30, 7.2), (N, 26, 7.4), (A, 136.6, -8.6), (A, 144, -8.4), (A, 144.9, -8.9), (B, 106.5, 5.1), (B, 109, 5.1), (B, 111.5, 5.1), (B, 114, 5.1)):
    set_(pipe, c, s, v, .1)
for c, s, v in ((A, 31.2, -9.9), (A, 36.4, -9.2), (A, 40.4, -9.2)):
    set_(pipe, c, s, v, .1, tall=1.1, color='8c3f33', thick=.055)
for s, v in ((18.7, 13.2), (18.8, 11.4), (19.2, 9.6), (20.3, 7.4), (22.8, 5.2), (29.4, 3.1), (34.2, 2.5)):                  # yellow posts round the corner of the avenue
    set_(pipe, A, s, v, .1, tall=1.15, thick=.055)
for s, v in ((90.3, -4.1), (92.2, -4.15), (94, -4.3), (107.2, -4.9), (109.7, -4.7), (112.2, -4.6), (115, -4.5)):
    (x, z), a = N.at(s, v)
    flex(muebles, x, z, finish(x, z), a)
    scene.counts['postes flexibles'] += 1
for c, s, v, wide, tall in ((N, 56.5, 7.2, .3, .5), (N, 64.6, -4.6, .4, .6), (N, 67.4, -5.2, .4, .5), (N, 87.6, -5.6, .35, .5), (N, 186, 4.6, .32, .6), (N, 190, 4.8, .32, .6), (N, 200.2, 6.4, .36, .7), (N, 229.6, 7.4, .4, .6), (N, 254.6, 9, .4, .6), (N, 255, 9.9, .4, .5), (N, 264.6, 9.2, .4, .5), (N, 264.8, 10.2, .4, .5), (N, 265, 11.2, .4, .5), (N, 265.2, 12.2, .4, .5), (N, 245.4, -4.3, .4, .45),
                            (A, 88.4, -9, .3, .5), (B, 75, -4.6, .35, .5), (B, 78.4, 5.2, .35, .5), (B, 122, -4.9, .35, .5), (B, 150.4, 5, .35, .5)):
    set_(bloque, c, s, v, .3, wide=wide, tall=tall)
x, z, h, a = spot(N, 188, 4.75)                                                 # yellow beam laid between two blocks
Q(muebles, x, z, h, a).box(GOLD, -1.7, 1.7, -.14, .14, .3, .55, foot=True)
for c, s, v in ((N, 93.3, 5.6), (N, 118, 5.5), (N, 121.4, 5.6), (N, 161.3, 4.8), (N, 130.9, 9.6), (A, 149.6, -9), (A, 219.3, 3.7), (B, 60.4, -4.9), (B, 68.8, -5), (B, 84.4, -4.9), (B, 166.8, -4.9), (B, 150.9, 5.9)):
    set_(stand, c, s, v, .15, color='d9a520' if s != 149.6 else 'e0ddd2')
hedge(B, 6.4, 143.6, 148, 0, .9, .55), hedge(B, 6.4, 152.4, 156.4, 0, .9, .55), set_(hydrant, B, 149.3, 5.2, .2, color='d9a520'), set_(hydrant, B, 158, 5.2, .2, color='d9a520')
set_(hydrant, N, 87.2, 9.2, .2, color='d9a520'), set_(hydrant, A, 158.4, -7.3, .2), set_(hydrant, N, 186.4, 6.2, .2)
for c, s, v, color, wide, tall in ((A, 76.2, 5.2, '2f4d39', .85, 1.8), (A, 78.1, 5.2, '2f4d39', .85, 1.8), (A, 92.4, -10, '4c7a50', .6, 1.5), (A, 155.4, -7.6, '8d9692', .6, 1.3), (A, 156.9, -7.6, '8d9692', .5, 1.2), (N, 94.9, -10.4, '4c7a50', .55, 2),
                                   (N, 165.4, -9.4, '4c7a50', .6, 1.4), (N, 142.8, 6.6, 'b8b6ac', .55, 1.5), (N, 145.6, 6.2, 'b8b6ac', .5, 1.2), (N, 172.2, -9.9, '4a6350', .9, 1.9), (N, 225.4, 7.9, '9aa09f', .7, 1.6), (B, 86.4, -5.6, '8d9692', .5, 1.2)):
    set_(case, c, s, v, .5, color=color, wide=wide, tall=tall)
for s, v in ((139.2, 2.9), (142.4, 2.8)):                                       # blank plates in round feet on the roadway, before the steps
    (x, z), a = A.at(s, v)
    stand(muebles, x, z, finish(x, z), (-a[0], -a[1]), tall=1.3)
    scene.counts['stand'] += 1
x, z, h, a = spot(A, 126.9, 8)                                                  # the large transformer, dark green, set back from the kerb
f = Q(muros, x, z, h+.1, a)
f.box(metal('23302b'), -1.25, 1.25, -.62, .62, 0, 2.1)
for u in (-.62, .62):
    f.panel(metal('2b3a34'), '+v', .64, u-.56, u+.56, .12, 2)
set_(dumpster, N, 57.9, 8.1, .9), set_(pipe, N, 100.2, 9.4, .15, tall=1.5, thick=.1), set_(pipe, N, 104, 9, .1, tall=1.5, thick=.1)
x, z, h, a = spot(A, 63.6, 4.2)                                                 # raised concrete chamber on the walk, and the white box by the fence
Q(muros, x, z, h, a).box(CONC, -1.6, 1.6, -.75, .75, -.05, .5), Q(muros, x, z, h, a).box(PALE, -.5, .5, -.4, .4, .5, .58), clear.add(x, z, 1.6)
x, z, h, a = spot(A, 68.6, 5.5)
Q(muros, x, z, h, a).box(('Concrete', WHITEWALL), -.5, .5, -.35, .35, -.05, 1.1)
x, z, h, a = spot(A, 211.2, 6.3)                                                # slatted bin enclosure on the island behind the palm
for i in range(14):
    Q(muebles, x, z, h, a).box(metal('3b3a37'), -1.3+.19*i, -1.18+.19*i, .36, .4, .05, 1.55)
for c, s, v, size in ((A, 139.6, 5.7, .35), (A, 141.8, 6.1, .35), (A, 144, 6.2, .35), (N, 92.6, -10.4, .35), (N, 97, -9.8, .35), (A, 153, -8.4, .35), (B, 104, 5.6, .35), (B, 161, 5.2, .35)):   # pots
    x, z, h, a = spot(c, s, v)
    if walk.contains(Point(x, z)):
        kit.planter(muebles, x, z, h, .36, .5), flora.shrub(scene, setos, x, z, h+.45, .7)


def fence(c, v, s0, s1, foot, tall, color, gap=.16, rails=(.12, .5, .88), thick=.02, pts=None):
    """Upright bars between rails."""
    pts = pts or run(c, v, s0, s1, 3)
    for p, q, foot_, over_ in zip(pts, pts[1:], mix(foot, len(pts)), mix(foot, len(pts))[1:]):
        if solid.intersects(LineString([p, q])) or road.intersects(LineString([p, q])):
            print('fence in the way', s0, s1)
            continue
        a, size = axis(p, q), hypot(q[0]-p[0], q[1]-p[1])
        f = Q(muebles, *p, acera(*p)+foot_, a)
        rise = acera(*q)+over_-acera(*p)-foot_
        f.box(color, -.04, .04, -.04, .04, -.05, tall+.06)
        for t in rails:
            muebles.tube(color, [(*p, acera(*p)+foot_+t*tall), (*q, acera(*q)+over_+t*tall)], .022, 3)
        n = down(size/gap)
        for i in range(1, n):
            f.panel(color, '+v', 0, size*i/n-thick, size*i/n+thick, .03+rise*i/n, tall+rise*i/n)
    scene.counts['cercas m'] += round(s1-s0)


GREENBAR, WHITEBAR, IRON = metal('3f7a58'), metal('dcdad2'), metal('25282a')
fence(A, lambda s: edge(A, 1)(s)+3.7, 33.6, 66.4, 0, 1.9, GREENBAR, .22), fence(A, 6.5, 68, 95.6, .7, 1.1, GREENBAR, .24), fence(A, -9.3, 158, 164.3, 0, 2.3, metal('3f6e4b'), .24)
fence(N, 16.4, 104.1, 110.7, 0, 1.9, metal('5f6466'), .2), fence(C, 6.6, 71, 103, .5, 1.5, IRON, .2), fence(C, 6.6, 50, 53, 0, 1.9, IRON, .22)
fence(C, -6.6, 56, 73, .45, 1.5, WHITEBAR, .2), fence(C, -6.4, 80, 90, .45, 1.5, WHITEBAR, .2), fence(C, -6.2, 106, 123, .45, 1.5, WHITEBAR, .2), fence(B, -7.9, 145.4, 158.5, 1.9, .5, IRON, .25, (.1, .9))
fence(A, 9.2, 256.2, 258.4, 0, 2.1, WHITEBAR, .16, (.1, .3, .5, .7, .9))
# Covers and grates.
for c, s, v, r in ((A, 31.2, .6, .36), (A, 38, -.3, .33), (A, 140.4, -4.9, .33), (A, 142.7, -5.4, .33), (A, 146.6, .9, .3), (A, 148.3, 1, .3), (A, 149.3, -.6, .34), (A, 150.8, 2.6, .33), (A, 124.6, 1.4, .3), (N, 112.6, -1.2, .33), (N, 140.6, -5.4, .36), (N, 263, 4.4, .38), (N, 89, 3.6, .3), (B, 60, .8, .35), (B, 120, -1, .35), (C, 50, .4, .35), (C, 96, .6, .35)):
    (x, z), a = c.at(s, v)
    kit.manhole(muebles, x, z, finish(x, z)+.016, a, r=r)
for c, s, v, r in ((N, 105.3, 6.4, .33), (N, 117.4, 10, .33), (N, 92.3, -8.8, .33), (N, 114.6, -8.4, .3), (N, 133, -8.8, .3), (N, 128, 6, .2), (A, 217.4, 3.9, .32), (A, 168.4, -7.1, .3), (A, 72.6, 3.8, .3), (N, 163.2, -9.1, .3)):
    x, z, h, a = spot(c, s, v)
    if walk.contains(Point(x, z)) and not ramp_area.intersects(Point(x, z).buffer(r)):
        kit.manhole(muebles, x, z, h+.014, a, r=r)
for c, s, v, size, wide in ((A, 160.3, -4.7, 2.2, .6), (N, 166.2, 2.3, .6, .5), (N, 9.2, 4.6, .9, .45), (A, 217, 2.3, .9, .4), (B, 46, 3.6, .9, .45), (B, 118, -3.6, .9, .45), (C, 56, -3.5, .9, .45)):
    (x, z), a = c.at(s, v)
    kit.drain(muebles, x, z, finish(x, z)+.018, a, length=size, width=wide)
scene.build('Calle Winston Churchill y Calle Roberto Lewis, Punta Paitilla: calzadas de losas, bordillos, rampas, isletas, jardineras, muros, vallas y mobiliario', 120000, 4000)
