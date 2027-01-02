# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo · Avenida Argentina, west stretch, from Calle Arturo D. Motta to Avenida Manuel Espinosa Batista.

Mapped (OpenStreetMap): centre lines, side streets, building outlines.
Measured on open street panoramas of 2024, stations 0 to 400: median width (5.9 m), kerb lines, corner extensions,
median ends, gaps and paths, coloured strips and crossing bars, covers, grates, bollards, trunks, drives and tree pits.
Each camera was set between the mapped building corners it sees. Places hold to about 1.5 m along the avenue and
0.5 m across it.
Estimated: every height, crown size and planting size, the floor hidden by parked cars, side streets beyond the
crossings, and stations 410 to 490, which only flat photos of 2015 and the two crossings at the far end show. Their
dark asphalt is the surface of 2015.
Poles, lights, wires, signs, bollards, trees and covers stand only where a photo shows them. Signs are blank.

Stations s run west along the westbound way from its crossing with Calle Motta. v is the offset from that way, north
positive. The eastbound way lies at v = este(s).
"""
from bisect import bisect_right
from functools import cache
from math import atan2, ceil, cos, hypot, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, box, prepare  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, polygons, shift, smooth  # noqa: E402
from street_section import merge, tree_pit  # noqa: E402

scene = Scene(__file__, 384)
rng = scene.rng


def points(ref):
    return [tuple(p) for p in scene.data[ref]['points']]


class Axis:
    """Street axis with continuous normals, so offsets never fold or gap at a bend."""
    def __init__(self, pts):
        self.line, self.frame, self.pts = LineString(pts), Frame(LineString(pts)), pts
        turns = [atan2(d[1], d[0]) for _, _, d, _ in self.frame.segments]
        self.turns = [turns[0], *[(a+b)/2 for a, b in zip(turns, turns[1:])], turns[-1]]
        self.marks = [*self.frame.starts, self.frame.length]
        self.length = self.marks[-1]

    def at(self, s, v=0):
        i = min(len(self.marks)-2, max(0, bisect_right(self.marks, s)-1))
        t = (s-self.marks[i])/(self.marks[i+1]-self.marks[i])
        p, q = self.pts[i:i+2]
        k = min(1, max(0, t))
        angle = self.turns[i]*(1-k)+self.turns[i+1]*k
        a = cos(angle), sin(angle)
        return shift((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t), a, 0, v), a


OESTE = Axis(points('w383884524')+points('w179864690')[1:])
ESTE_LINE = LineString((points('w179864698')+points('w1256626414')[1:])[::-1])


def P(s, v):
    return OESTE.at(s, v)[0]


@cache
def _gap(i):
    (x, z), a = OESTE.at(i*10)
    return -hypot(*(lambda q: (q.x-x, q.y-z))(ESTE_LINE.interpolate(ESTE_LINE.project(Point(x, z)))))


def este(s):
    """Offset of the eastbound way, read every ten metres."""
    i = min(48, max(0, int(s//10)))
    t = min(1, max(0, s/10-i))
    return _gap(i)*(1-t)+_gap(i+1)*t


@cache
def sv(x, z):
    """Station and offset of a map point."""
    s = OESTE.line.project(Point(x, z))
    for _ in range(3):
        p, a = OESTE.at(s)
        s += (x-p[0])*a[0]+(z-p[1])*a[1]
    p, a = OESTE.at(s)
    return s, (z-p[1])*a[0]-(x-p[0])*a[1]


def corte(a, b, s0, s1, step=5):
    """Strip between two offsets, each a number or a function of s."""
    n = max(1, ceil((s1-s0)/step))
    stops = sorted({s0+(s1-s0)*i/n for i in range(n+1)} | {m for m in OESTE.marks if s0 < m < s1})
    side = [[P(s, v(s) if callable(v) else v) for s in stops] for v in (a, b)]
    return Polygon([*side[0], *reversed(side[1])]).buffer(0)


def poly(*pairs):
    return Polygon([P(*q) for q in pairs]).buffer(0)


# Section, metres from each way. N and S are the two outer kerbs, M and K the kerbs of the median.
KERB_N, INNER = 5.2, 1.7


def M(s):
    return -INNER


def K(s):
    return este(s)+INNER


def S(s):
    return este(s)-5.1


def sur(d):
    """Offset line d metres behind the south kerb."""
    return lambda s: S(s)-d


def ground_(code, kind='plain'):
    return 'Ground', code, kind


LANE, WHEEL, PARK, NEW = [ground_(c, 'slab') for c in ('8b887f', '807e76', '908d83', '9b978b')]
TAR = ground_('5d5c58', 'asphalt')
BRICK, RED, DEEP, OCHRE, SLATE, PALE, BROWN = [ground_(c, 'lane') for c in
                                               ('8b6c60', '966a61', '80675a', '8f8565', '6a6e70', '919491', '82776a')]
SLAB, DARK, APRON, DUSTY = [ground_(c, 'broom') for c in ('96928a', '85827b', 'a8a499', 'b0a896')]
PLANK, STONES, COBBLE = ground_('8d8a84', 'paver'), ground_('a8a59c', 'block'), ground_('7c7a76', 'block')
TERRA, ROSE, TILE = ground_('876558', 'paver'), ground_('957a6e', 'paver'), ground_('83604f', 'paver')
LAWN, DRY = ground_('6b833b', 'grass'), ground_('72793f', 'grass')
SOIL, EARTH, MULCH = ground_('77603f', 'soil'), ground_('94794f', 'soil'), ground_('64503f', 'soil')
THIN = ground_('7c6f40', 'grass')
KERB, YELLOW, WHITE = ground_('98948a'), ground_('d2a52c'), ground_('dcd9ce')
JOINT, GRATE, IRON = ground_('57544e'), ground_('5b4a41', 'grate'), ground_('4f4c48', 'grate')
COVER, PINK, GREEN = ground_('a19d92', 'broom'), ground_('a5776a', 'broom'), ground_('6f9478')
BLACK, GREY, STEEL = ('Metal', '1f2122'), ('Metal', '8f9496'), ('Metal', 'c3c6c5')
CONC, CREAM, LIME = ('Concrete', 'aaa598'), ('Concrete', 'd8ccb0'), ('Concrete', 'e2e0d9')

# Roadway and median ---------------------------------------------------------------------------
# The neighbour `argentina` ends on this line, a little west of the crossing with Calle Motta.
VECINO = Polygon([(-873.77, -2094.15), (-872.97, -2088.93), (-869.72, -2079.05), (-867.1, -2079.91), (-866.22, -2075.69),
                  (-850, -2079), (-850, -2120), (-876.16, -2110.35), (-874.15, -2105.34), (-876.96, -2104.47)])
ribera = [LineString(pts).buffer(w/2) for ref, w, pts in scene.roads if ref == 'w175973626']
ESPINOSA = merge(*ribera)
free = merge(scene.frame, poly((-12, 30), (20, 30), (20, 0), (-12, 0))).difference(VECINO)


def bloque(s0, s1, r0, r1, a=M, b=K):
    """Stretch of median with its end corners rounded to r0 and r1."""
    shape, mid = corte(a, b, s0, s1), (s0+s1)/2
    ends = [(shape.buffer(-r, 8).buffer(r, 8) if r else shape).intersection(corte(9, -25, *span)) for r, span in
            ((r0, (s0-2, mid)), (r1, (mid, s1+2)))]
    return merge(*ends).buffer(.01).buffer(-.01)


def disco(s, v, r):
    return Point(P(s, v)).buffer(r, 12)


PATHS = [corte(M, K, 109.1, 111.1), corte(M, K, 197, 198.7), corte(M, K, 479.3, 481.7)]
BLOCKS = [bloque(12.4, 126.4, .8, 2.7), corte(lambda s: -1.8, lambda s: -6.9, 131.6, 136.7).difference(
              merge(disco(130.4, -3.6, 2.5), disco(137.8, -3.3, 2.6))),
          bloque(143.1, 268.5, 2.5, 2.7), bloque(272, 295.5, 0, 1.2).difference(disco(262.3, -4.6, 10.1)),
          bloque(312.5, 384, 1.5, 2.8), bloque(389.5, 408, 0, 2.6).difference(disco(380, -5, 10.5)),
          bloque(426.5, 488, 2.8, 2.6)]
sendas = merge(*PATHS)
median = merge(*BLOCKS).difference(sendas)

# Side streets: name, axis points (s, v) from the avenue outwards, half widths at both ends.
SIDES = {'Motta': ([(.9, 0), (.85, 14), (1.4, 24)], 4.3, 3.7), 'Tres A': ([(2.6, -9), (2.9, -17), (6.1, -35)], 3.7, 3.7),
         'N49B': ([(304.1, 0), (304.1, 14), (305.9, 24)], 3.7, 3.7), 'S49B': ([(306.3, -9), (306.2, -16), (304.3, -33)], 3.9, 3.7),
         'S49A': ([(408.9, -9), (408.6, -18), (407.8, -34)], 3.8, 3.7)}


def tramo(pts, h0, h1, extra=0):
    """Side street as a strip whose width changes evenly. extra widens it by that much on both sides."""
    total = abs(pts[-1][1]-pts[0][1])
    half = [h0+(h1-h0)*abs(v-pts[0][1])/total+extra for _, v in pts]
    return poly(*[(s-h, v) for (s, v), h in zip(pts, half)], *[(s+h, v) for (s, v), h in reversed(list(zip(pts, half)))])


spurs = merge(*[tramo(*a) for a in SIDES.values()])
ACCESO = poly((401.5, 4), (401.5, 15), (414.5, 15), (414.5, 4))          # car court on the north side, seen in 2015
ENTRY = poly((458.3, 4), (458.3, 15.5), (467.5, 15.5), (467.5, 4))      # way into the filling station
END = 489.9
# Corner extensions at the two crossings narrow the roadway to one lane.
NARROW = [poly((4.4, 2.7), (13.6, 2.7), (14.9, 3.6), (14.9, 6), (4.4, 6)), poly((6, -11.6), (15.1, -11.6), (15.1, -16), (6, -16)),
          poly((319, -11.4), (318.4, -10.9), (314.9, -10.9), (312.7, -12.4), (309.9, -14.6), (309.9, -16), (319, -16)),
          poly((291.6, 6), (291.6, 3.6), (292.6, 2.6), (302.6, 2.5), (302.6, 6)), poly((307.5, 6), (307.5, 2.6), (315.6, 2.6), (315.6, 6)),
          poly((398.9, -16), (400.7, -12.4), (404.3, -12.4), (405.3, -13.6), (405.3, -16))]
across_ = merge(corte(KERB_N, S, -4, END), spurs, ACCESO, ENTRY).difference(merge(*NARROW).difference(merge(*[tramo(*a) for a in SIDES.values()])))
corners = [(412.7, S, 1), (401.5, 5.2, 0), (414.5, 5.2, 0), (458.3, 5.2, 0), (467.5, 5.2, 0)]
bends = merge(*[g for g in polygons(across_.buffer(3, 6).buffer(-3, 6).difference(across_))
                if min(g.distance(Point(P(s, v(s) if callable(v) else v))) for s, v, _ in corners) < 1.5])
mouth_w = merge(across_, ESPINOSA)                                        # round corners at Espinosa Batista
bends = merge(bends, mouth_w.buffer(4.5, 8).buffer(-4.5, 8).difference(mouth_w).intersection(merge(poly((478, 4), (478, 14), (492, 14), (492, 4)), poly((478, -14), (478, -24), (492, -24), (492, -14)))))
solid = scene.buildings.difference(merge(corte(9, 12.8, 206.6, 223.4), corte(11, 16, 228.9, 243.4)))     # open porticoes of finished towers
free = free.difference(merge(solid.buffer(-.05, join_style='mitre'), ESPINOSA.buffer(-.3)))
nose_w = poly((479, 5.2), (488.6, 5.2), (486.5, 9), (479, 9))
road = merge(across_.difference(poly((486, -17), (486, -40), (495, -40), (495, -17))), bends).difference(median).intersection(free)
road = merge(*[g for g in polygons(road) if g.area > 5])
carriage = road.difference(sendas)


def tope(*pairs):
    """Depth of the paving: constant stretches, each (last station, offset)."""
    return lambda s: next((v for end, v in pairs if s < end), pairs[-1][1])


BACK_N = tope((12.6, 12), (44, 11.2), (47, 13.5), (60.5, 10.6), (67.8, 16), (85.2, 9), (92.5, 16), (101.4, 11.5), (111, 10.2), (125.6, 15), (155.8, 9.7),
              (186.4, 11), (206.4, 18.8), (223.5, 12.8), (228.8, 11), (243.6, 16), (265.8, 14.8), (297, 9), (321, 12), (335, 12.6), (352.5, 11.5), (356, 15),
              (375.6, 10.6), (400, 13), (416, 15), (449.5, 8.4), (458, 9), (468, 15.5), (475, 9), (490, 15))
BACK_S = tope((13.4, 23), (31.5, 20), (35, 23), (61.5, 20.6), (83, 19.3), (103.5, 18.6), (123, 21.5), (125.5, 23), (143, 20), (163.5, 21.5), (183.5, 21), (201.5, 15.8),
              (243, 20.5), (244.5, 18), (264, 17.2), (266.5, 21), (295.5, 16.2), (314, 24), (333.5, 17.5), (338.2, 22), (377, 20), (401, 20), (419, 26), (456, 20.5), (464, 19.2), (470.5, 23), (490, 19.2))


def escalones(f, sign, s0, s1):
    """Floor behind a kerb whose depth changes in steps."""
    marks = sorted({s0, s1, *[m for m in range(ceil(s0), int(s1)+1) if f(m) != f(m-1)]})
    cuts = []
    for a, b in zip(marks, marks[1:]):
        lo, hi = a, b
        cuts.append((lo, hi, f((a+b)/2)))
    return merge(*[corte(2 if sign > 0 else (lambda s: S(s)+3), sign*d, a, b) for a, b, d in cuts])


limits_n = [0, *[12.6, 44, 47, 60.5, 67.8, 85.2, 92.5, 101.4, 111, 125.6, 155.8, 186.4, 206.4, 223.5, 228.8, 243.6, 265.8, 297, 321, 335, 352.5, 356, 375.6, 400, 416, 449.5, 458, 468, 475], 489.4]
limits_s = [0, *[13.4, 31.5, 35, 61.5, 83, 103.5, 123, 125.5, 143, 163.5, 183.5, 201.5, 243, 244.5, 264, 266.5, 295.5, 314, 333.5, 338.2, 377, 401, 419, 456, 464, 470.5], 489.4]
north = merge(*[corte(1, BACK_N((a+b)/2), a, b) for a, b in zip(limits_n, limits_n[1:])])
south = merge(*[corte(lambda s: S(s)+4, -BACK_S((a+b)/2), a, b) for a, b in zip(limits_s, limits_s[1:])])
returns = merge(poly((-5.3, 13.7), (-5.1, 24), (12.6, 24), (12.6, 8)), poly((-3, -21.9), (1, -35), (15, -35), (13.4, -15), (0, -17)),
                poly((296.9, 5), (296.9, 24), (313.5, 24), (316, 12), (316, 5)), poly((295.6, -14), (295.6, -33), (313.6, -33), (313.6, -14)),
                poly((400.5, -16), (401.3, -34), (414.3, -34), (417, -16)), poly((470, -14), (470, -19.2), (489.6, -19.2), (489.6, -14)))
walk = merge(north, south, returns).intersection(free).difference(merge(road, median, sendas))
walk = walk.buffer(-.25, join_style='mitre').buffer(.25, join_style='mitre')
walk = merge(*[g for g in polygons(walk) if g.area > 3 and g.distance(road) < .1]).difference(merge(road, median, sendas, solid, VECINO))

# Heights ---------------------------------------------------------------------------------------
MESA = [poly((-.6, 3.1), (.1, 3.1), (.1, 3.7), (-.6, 3.7)), poly((-1.5, -17), (.9, -17), (.9, -24), (-1.5, -24)), poly((4, 2.6), (4, 4.6), (-3.6, 4.6), (-3.6, 13), (13.2, 13), (13.2, -18), (-1, -18), (-1, -12.8), (4, -12.8)),
        corte(8.6, lambda s: S(s)-4.4, 296.4, 313.3)]                     # both crossings lie at the level of the walks
# Dropped kerbs: side, stations, whether the whole depth goes down.
DROPS = [(1, 63.6, 68), (1, 80.3, 91.4), (1, 112.4, 123.3), (1, 177, 194.5), (1, 198.8, 206.4), (1, 243.5, 249.3), (1, 251, 258.4), (1, 358.6, 365.6), (1, 390.1, 395.1),
         (-1, 57, 62), (-1, 101.3, 115.5), (-1, 146.5, 158.5), (-1, 162.3, 171.3), (-1, 185.2, 188.6), (-1, 217.5, 229.5), (-1, 245.5, 250.2), (-1, 261, 266.8), (-1, 333.2, 343.9),
         (-1, 366, 374.9), (-1, 463.5, 470)]
LLANO = merge(ACCESO.buffer(.5), ENTRY.buffer(.5))
drop_zone = merge(*[corte(5, 7.6, a-1.4, b+1.4) if k > 0 else corte(S, sur(2.5), a-1.4, b+1.4) for k, a, b in DROPS])
# The roadway reaches the height of the plain street at each mouth.
MOUTHS = [(P(*pts[-1]), h1) for pts, _, h1 in SIDES.values()]
RIBBON = .32+.015*7


# Floor of `argentina` along the seam, read from its model: metres from the north end, height above the ground.
COSTURA = LineString([*VECINO.exterior.coords[-2:], *VECINO.exterior.coords[1:5]])
PERFIL = [(0, .595), (5.15, .595), (5.99, .529), (6.14, .511), (6.28, .496), (6.64, .472), (7.14, .47), (20.22, .4705), (20.56, .492), (21.18, .56), (21.54, .59), (21.73, .595), (29.05, .595), (29.09, .61), (40, .61)]
REMATE = 1.8                                                              # width over which my floor comes to that height


def al_vecino(raw):
    """Floor height that meets the neighbour's along the seam."""
    def height(x, z):
        y, here = raw(x, z), Point(x, z)
        d = COSTURA.distance(here)
        if d >= REMATE:
            return y
        t = COSTURA.project(here)
        q = COSTURA.interpolate(t)
        (a, b), (c, e) = next(pair for pair in zip(PERFIL, PERFIL[1:]) if t <= pair[1][0])
        return y+(scene.ground(q.x, q.y)+b+(e-b)*(t-a)/(c-a)-raw(q.x, q.y))*(1-smooth(d/REMATE))
    return cache(height)


def tiras():
    """Narrow strips beside the seam, cut where the neighbour's profile bends."""
    out = []
    for run in ((5.15, 5.57, 5.99, 6.14, 6.28, 6.64, 7.14), (20.22, 20.56, 20.87, 21.18, 21.54, 21.73), (28.4, 29.05, 29.09, 29.23), (29.25, 30.3, 31.4, 32.5, COSTURA.length)):
        for a, b in zip(run, run[1:]):
            p, q = (COSTURA.interpolate(s).coords[0] for s in (a, b))
            k = hypot(q[0]-p[0], q[1]-p[1])
            n = (q[1]-p[1])/k, (p[0]-q[0])/k
            if VECINO.contains(Point((p[0]+q[0])/2+n[0]*.02, (p[1]+q[1])/2+n[1]*.02)):
                n = -n[0], -n[1]
            for u, w in ((0, .8), (.8, REMATE)):
                out.append(Polygon([(c[0]+n[0]*m, c[1]+n[1]*m) for c, m in ((p, u), (q, u), (q, w), (p, w))]))
    return out


TIRAS = tiras()
JUNTO = merge(*TIRAS)
# Edges where my floor meets another scene or a plain road and nothing else closes its side.
UNION = VECINO.boundary.buffer(.02)
ABIERTO = {'Near Calzada de concreto': merge(UNION, ESPINOSA.buffer(-.3).boundary.buffer(.02)), 'Near Aceras': UNION, 'Near Bordillos': UNION}


@al_vecino
@cache
def calle(x, z):
    here = Point(x, z)
    rise = max(1-smooth(m.distance(here)/1.6) for m in MESA)
    end = min(hypot(p[0]-x, p[1]-z) for p, _ in MOUTHS)
    y = ROAD+(WALK-ROAD-.015)*rise
    if end < 12:
        s, v = sv(x, z)
        far = min(abs(v-pts[-1][1]) for pts, *_ in SIDES.values() if abs(pts[-1][0]-s) < 8)
        y += (RIBBON+.03-y)*(1-smooth(far/5))
    y += (.53-y)*(1-smooth((ESPINOSA.distance(here)-.4)/4))
    return scene.ground(x, z)+y


@al_vecino
@cache
def acera(x, z):
    s, v = sv(x, z)
    y = WALK
    for k, a, b in DROPS:
        if a-1.3 < s < b+1.3:
            d = v-KERB_N if k > 0 else S(s)-v
            if -1 < d < 2.2:
                y = min(y, WALK-(WALK-ROAD-.025)*smooth((min(s-a, b-s)+1.1)/1.1)*(1-smooth((d-.5)/1.7)))
    return scene.ground(x, z)+y


rim = median.boundary


@cache
def jardin(x, z):
    """Lawn of the median, gently mounded between its kerbs."""
    return scene.ground(x, z)+WALK-.015+.15*smooth(rim.distance(Point(x, z))/2.1)


scene.road_y, scene.walk_y = calle, acera
scene.detail = merge(drop_zone, *[m.boundary.buffer(1.7) for m in MESA], *[Point(p).buffer(6) for p, _ in MOUTHS], JUNTO).intersection(merge(road, walk).buffer(.5))
prepare(scene.detail)


def lay(part, color, shape, height, along=OESTE.line, offset=0, fine=None):
    left = merge(*[g for g in polygons(shape) if g.area > .006])
    pieces = []
    if left.intersects(JUNTO):
        for strip in TIRAS:
            pieces.append(left.intersection(strip))
            left = left.difference(strip)
    for piece in [g for shape_ in (*pieces, left) for g in polygons(shape_)]:
        scene.sheet(part, color, piece, height, along, fine, offset)
        if part.name in ABIERTO:
            riser(part, color, piece.boundary.intersection(ABIERTO[part.name]).difference(median), lambda x, z: height(x, z)+offset-.15, lambda x, z: height(x, z)+offset)


def pintar(part, shape, layers, base, height, along=OESTE.line, offset=0, fine=None):
    """Cover a shape once: each layer takes its share of what the earlier ones left."""
    left = shape
    for color, where in layers:
        lay(part, color, left.intersection(where), height, along, offset, fine)
        left = left.difference(where)
    lay(part, base, left, height, along, offset, fine)


def riser(part, color, edge, low, high, step=2.5):
    scene.riser(part, color, edge.simplify(.01), low, high, step)


# Floors ------------------------------------------------------------------------------------------
firme, aceras, bordes = (scene.part('Suelo', 'Near '+n) for n in ('Calzada de concreto', 'Aceras', 'Bordillos'))
MOTTA = [(-4, SLATE), (-2.9, BROWN), (-1.2, PALE), (.4, SLATE), (1.5, BRICK), (2.6, BROWN), (3.2, SLATE), (4.1, OCHRE), (4.9, SLATE), (5.7, PALE), (6.95, OCHRE), (7.75, SLATE), (8.5, BRICK), (9.3, DEEP), (10.2, SLATE), (11.9, PALE), (13.2, None)]
C49B = [(290.9, OCHRE), (292.6, BRICK), (293.8, OCHRE), (294.8, DEEP), (296.1, PALE), (297.2, SLATE), (299.25, PALE), (300.4, RED), (301.3, SLATE), (302, PALE), (302.7, SLATE), (303.7, BROWN), (304.5, OCHRE), (305.1, SLATE),
        (305.8, PALE), (306.5, RED), (308, PALE), (309.4, OCHRE), (310.1, SLATE), (311.2, BRICK), (312, PALE), (312.9, OCHRE), (313.9, BRICK), (314.9, PALE), (316, None)]


def franjas(marks, a, b):
    return [(color, corte(a, b, s, t)) for (s, color), (t, _) in zip(marks, marks[1:])]


SUROESTE = corte(-11.2, -18.5, 6.3, 13.3)                                 # plain brown slabs
CRUCE = LineString([P(6, 30), P(6, -40)]), LineString([P(305, 30), P(305, -40)])
strips = [franjas(MOTTA, 13, -18), franjas(C49B, 9.4, -19.5)]
zone = [merge(*[g for _, g in strips[0]]), corte(9.4, -19.5, 296.4, 313.3)]
corner_paint = merge(corte(9.4, 2, 290.9, 296.4), corte(9.4, 2, 313.3, 316), corte(-13.5, -19.5, 295.5, 296.4))
plain = carriage.difference(merge(*zone))
mouth = spurs.difference(merge(corte(KERB_N, S, -4, END), *zone))
court = merge(ACCESO, ENTRY).difference(corte(KERB_N, S, 380, 480))
streaks = [(WHEEL, merge(*[corte(c-.45, c+.45, s, min(s+r, END)) for c, s, r in ((.1, 15, 38), (.15, 58, 62), (.1, 138, 100), (.05, 262, 33), (.1, 316, 60), (.15, 392, 13))],
                           *[corte(lambda s, c=c: este(s)+c-.45, lambda s, c=c: este(s)+c+.45, s, s+r) for c, s, r in ((-.1, 18, 72), (-.15, 100, 45), (-.1, 160, 130), (-.05, 318, 70))]))]
fresh = [(NEW, merge(corte(-1.7, 5.2, 63.4, 68), corte(2.2, 5.2, 112, 124), corte(este, S, 145, 149.5), corte(2.4, 5.2, 232, 236.5), corte(este, S, 214, 220.5), corte(-1.7, 1.9, 330, 334.8)))]
bays = [(PARK, merge(corte(1.95, KERB_N, 14, 398), corte(lambda s: este(s)-1.9, S, 15, 400)))]
NEGRO = corte(8, -18, 405, 478)                                           # dark asphalt in the photos of 2015
pintar(firme, plain.difference(merge(mouth, court)), [(TAR, NEGRO), *streaks, *fresh, *bays], LANE, calle, fine=scene.detail)
lay(firme, TAR, mouth.intersection(poly((395, -10), (395, -40), (425, -40), (425, -10))), calle, fine=scene.detail)
lay(firme, LANE, mouth.difference(poly((395, -10), (395, -40), (425, -40), (425, -10))), calle, CRUCE[0], fine=scene.detail)
lay(firme, DUSTY, court.intersection(carriage), calle, fine=scene.detail)
lay(firme, DUSTY, sendas.intersection(free), calle, offset=.02)
for f, z, line in zip(strips, zone, CRUCE):
    lay(aceras, OCHRE, z.intersection(walk).intersection(corte(2.6, 14, 11.9, 13.3)), acera, line)
    lay(aceras, BROWN, z.intersection(walk).intersection(SUROESTE), acera, line)
    for color, where in f:
        where = where.intersection(z)
        lay(firme, color, where.intersection(carriage), calle, line, fine=scene.detail)
        lay(aceras, color, where.intersection(walk).difference(merge(corte(2.6, 14, 11.9, 13.3), SUROESTE)), acera, line)
riser(firme, LANE, sendas.boundary, lambda x, z: calle(x, z)-.05, lambda x, z: calle(x, z)+.02)

# Kerbs, with yellow paint at the turnings.
yellow = merge(corte(0, -12, 124.3, 145.2), *[corte(4, 7, a, b) for a, b in ((242.4, 243.7), (249.1, 250.4), (258.2, 259.4))], corte(-14, -24, 368.6, 368.8), corte(0, -14, 426, 430),
               corte(0, -14, 462.5, 464.2), corte(sur(-.5), sur(1), 414, 426), corte(7.6, 13.5, 299.1, 301.3))
wet = merge(road, ESPINOSA).buffer(.06)


def bordillo(shape, high, width=.18, skip=None):
    """Kerb along the roadway. Returns the area it leaves."""
    ring = shape.difference(shape.buffer(-width, join_style='mitre')).intersection(wet.buffer(width+.05, join_style='mitre'))
    if skip is not None:
        ring = ring.difference(skip)
    pintar(bordes, ring, [(YELLOW, yellow)], KERB, high)
    edge = shape.boundary.intersection(wet if skip is None else wet.difference(skip))
    for color, part_ in ((YELLOW, edge.intersection(yellow)), (KERB, edge.difference(yellow))):
        riser(bordes, color, part_, lambda x, z: calle(x, z)-.03, high)
    return shape.difference(ring)


soft = merge(corte(0, -12, 110.9, 111.5), corte(0, -12, 198.4, 199.1))      # west of each path the lawn has no kerb
level = lambda x, z: scene.ground(x, z)+WALK  # noqa: E731
inner = bordillo(median, level, .2, soft)
riser(bordes, EARTH, median.boundary.intersection(soft), lambda x, z: calle(x, z)-.03, lambda x, z: scene.ground(x, z)+WALK-.015)
corner_walk = walk.intersection(merge(*zone))
floor = bordillo(walk.difference(merge(*zone)), acera, .15)
riser(aceras, KERB, corner_walk.boundary, lambda x, z: calle(x, z)-.06, acera)

# Tree pits: station, offset, size. The trees follow below.
pits_part = scene.part('Suelo', 'Near Alcorques')
PITS = [(45, 6, .9), (48, 6.1, 1.1), (57, 6.3, 1), (93.8, 6.2, 1.15), (115.9, 6.2, 1), (78.3, 6.3, 1.1), (213, 6.4, 1), (217.7, 6.35, 1), (241.5, 6.3, 1), (261, 6.2, 1.2), (269.4, 6.4, 1), (273, 6.3, 1), (282, 6.3, 1), (286.3, 6.3, 1), (291.2, 6.3, 1),
        (321.9, 6.4, 1), (337, 6.4, 1), (352.6, 6.6, 1), (366.1, 6.4, 1), (375, 7, 1), (379.8, 7, 1), (400, 7, 1.1),
        (22.2, -15.5, 1.1), (67, -15.2, 1), (80, -15.2, 1), (90.5, -15.2, 1), (96.5, -15.2, 1), (126, -15.1, 1), (136.5, -15.1, 1), (207.1, -15.3, 1.2), (243.2, -15.2, 1), (253.4, -15.1, 1), (259.3, -15, 1),
        (268.3, -15, 1), (274.6, -15, 1), (278.3, -15, 1), (282.9, -15, 1), (286.7, -15, 1.1), (317, -16.1, 1), (325.1, -14.7, 1), (327.9, -14.7, 1.1), (362.2, -16, 1), (376.5, -15.4, 1.3), (380, -15.5, 1), (383.2, -15.5, 1), (386.7, -15.6, 1), (393.3, -15.7, 1)]
pits = []
for s, v, size in PITS:
    (x, z), a = OESTE.at(s, v)
    if size and floor.buffer(-size*.72).contains(Point(x, z)):
        pits.append(tree_pit(scene, pits_part, x, z, a, size, edge=COVER))
pit_area = merge(*pits)

# Beds and lawns beside the walks, taken out of the paving: shape, height of its wall, wall colour, fill.
NE = poly((297.1, 9.4), (297.1, 21), (299.2, 21), (299.2, 9.4))
BEDS = [(corte(7.9, 8.75, 72.6, 84.4), .42, CONC, 'mata'), (corte(9.3, 10.7, 157.5, 171.5), .12, CONC, 'seto'), (corte(8.9, 10.4, 366, 371.4), .1, CONC, 'seto'),
        (disco(316.9, 10.2, 1.45), .62, LIME, 'palmas'), (corte(sur(2.5), sur(4.6), 36.8, 46.5), .1, CONC, 'sombra'), (corte(sur(1.1), sur(2.3), 52.6, 56.6), .1, CONC, 'arbusto'),
        (corte(sur(3.2), sur(4.6), 359.6, 365.4), .45, LIME, 'seto'), (disco(173, -20.2, .55), .1, CONC, 'bola'), (corte(-19.7, -20.7, 175.2, 178), .12, CONC, 'flores'),
        (corte(6.1, 7.9, 443, 448.6), .14, LIME, 'cicas'), (corte(-18.6, -19.6, 428.5, 446), .8, ('Concrete', 'd5bf7a'), 'seto'), (corte(-19.0, -19.9, 456.4, 463.4), .5, CONC, 'cerca'), (corte(-18.9, -19.9, 470.6, 486.6), .5, CONC, 'cerca'),
        (corte(7, 9, 469.5, 473.5), .05, CONC, 'mata')]
BEDS = [(g.intersection(floor), *rest) for g, *rest in BEDS]
beds = merge(*[b[0] for b in BEDS])
ISLA = poly((488.3, 15.5), (483, 13), (475.5, 9.3), (474, 8.2), (486, 7.5), (488.6, 8.6))    # mapped green at the filling station
grass = merge(corte(sur(1.7), -17, 268.3, 294.6), NE, ISLA, corte(8.2, 11.2, 180.6, 182.3), corte(8.2, 11.2, 183.9, 185.6), corte(5.35, 6.2, 470.5, 482), corte(sur(.2), sur(.9), 429, 455)).intersection(floor).difference(beds)
paved = floor.difference(merge(pit_area, beds, grass))

COBBLES = [(RED, merge(*[corte(6.1, 8.6, s, s+w) for s, w in ((82, .5), (83.1, .9), (84.9, .5), (88.6, 1.1))])), (COBBLE, corte(6.1, 8.6, 80.4, 91.6))]
BANDS = [(APRON, drop_zone.intersection(merge(corte(5, 6.05, 0, 458), corte(S, sur(.95), 0, 470)))),
         (DUSTY, merge(corte(5, 15, 112, 124.5), corte(5, 18, 448.5, 458.5), corte(5, 15, 401, 415))),
         (TERRA, merge(corte(7.9, 8.7, 50, 66), corte(6.5, 7.1, 229.5, 262), corte(8.4, 9.2, 229.5, 262), corte(sur(1.4), sur(2.1), 56.5, 66.5), corte(sur(1.2), sur(1.9), 101, 115.6), corte(8.6, 11, 172, 176.4))),
         (ROSE, merge(corte(5.5, 6.1, 372.5, 389.5), corte(6.9, 7.5, 389.5, 401), corte(8.6, 9.2, 389.5, 401), corte(5.6, 6.2, 470, 489), corte(sur(.3), sur(1), 471, 488), corte(5.3, 10.5, 354, 365.8))),
         (ground_('7e8688', 'paver'), merge(corte(7.1, 7.7, 229.5, 262), corte(9.2, 9.8, 229.5, 262))),
         (STONES, merge(corte(S, sur(7), 212, 243.5), corte(S, sur(3.4), 172, 183))),
         (TILE, merge(corte(8.5, 19, 186.4, 199.5))),
         (PLANK, merge(corte(5, 16.5, 156, 262), corte(5, 11, 371.5, 401), corte(5, 9, 458, 490), corte(S, sur(8), 245, 296), corte(S, sur(7), 365.8, 401), corte(S, sur(6), 456, 490), corte(5, 13, 315.6, 354))),
         (DARK, merge(corte(5, 12, 13.2, 63), corte(5, 12, 92, 112), corte(5, 12, 262, 291), corte(S, sur(9), 13.2, 57), corte(S, sur(9), 66, 101), corte(S, sur(9), 313, 365.8))),
         (ground_('b4ab98', 'broom'), merge(corte(5, 9, 415, 449), corte(S, sur(9), 412, 456)))]
pintar(aceras, paved, [*[(color, where.intersection(corner_paint)) for color, where in strips[1] if where.intersects(corner_paint)], *COBBLES, *BANDS], SLAB, acera, fine=scene.detail)
outer = merge(walk, VECINO.buffer(.05)).boundary.intersection(walk.boundary).difference(merge(road, median, sendas, *zone, solid.buffer(.12), VECINO).buffer(.05))
riser(aceras, KERB, outer, lambda x, z: scene.ground(x, z)-.2, acera)
riser(aceras, KERB, merge(walk).boundary.intersection(solid.buffer(.12)), lambda x, z: scene.ground(x, z)-.1, acera)
back = road.boundary.difference(merge(walk, median, sendas, VECINO, ESPINOSA).buffer(.06))
SUR49A = corte(-15, -40, 400, 420)                                        # asphalt mouth
for color, edge in ((TAR, back.intersection(SUR49A)), (LANE, back.difference(SUR49A))):
    riser(firme, color, edge, lambda x, z: scene.ground(x, z)-.1, calle)

# Plain underlay for the middle and far levels.
for name, size, drop in (('Mid Base', 5, -.07), ('Base lejana', 15, -.26)):
    under = scene.part('Suelo', name)
    edge = .4 if size < 9 else .9                                         # the lawn stops short of its kerbs and the roadway fills the rest
    turf = median.buffer(-edge)
    lanes, flat = merge(road, sendas, median).difference(turf.buffer(-.1)), lambda x, z: scene.ground(x, z)+ROAD
    for color, shape, height in ((LANE, lanes.difference(NEGRO), flat), (TAR, lanes.intersection(NEGRO), flat), (SLAB, walk.difference(grass), lambda x, z: scene.ground(x, z)+ROAD+.04),
                                 (LAWN, merge(turf, grass.buffer(-.2)), lambda x, z: scene.ground(x, z)+WALK)):
        shape = merge(*[g for g in polygons(shape.simplify(.15 if size < 9 else .7)) if g.area > (2 if size < 9 else 30)])
        scene.sheet(under, color, shape, height, OESTE.line, offset=drop, size=size)

# Paint, joints, grates and covers ------------------------------------------------------------------
pintura, tapas = scene.part('Suelo', 'Near Pintura vial'), scene.part('Suelo', 'Near Tapas y rejillas')


def barra(s0, s1, v0, v1, color=WHITE, height=calle, part=pintura, offset=.03):
    lay(part, color, poly((s0, v0), (s1, v0), (s1, v1), (s0, v1)), height, offset=offset, fine=scene.detail)


for s in (.5, 1.5, 2.5, 3.45, 4.4):                                     # north arm of Calle Motta. The east half of the crossing is the neighbour's
    barra(s, s+.45, 5.2, 8.4)
for v in (-1.3, -.15, .9, 1.95):
    barra(8.9, 12.1, v, v+.38)
for v in (-11.3, -10.2, -9.15, -8.4):
    barra(8.4, 11.5, v, v+.4)
for s in (.4, 1.4, 2.4, 3.4, 4.4, 5.4):
    barra(s, s+.42, -17.3, -14.6)
barra(15.3, 15.75, este(15)-1.9, K(15)-.15)
for v in (-1.35, -.35, .65, 1.65):
    barra(296.9, 300.1, v, v+.42)
    barra(307.9, 311, v, v+.42)
for i in range(4):
    barra(295.2, 298.4, este(297)+1.1-i, este(297)+1.1-i-.42)
    barra(309.3, 312.2, este(311)+1.1-i, este(311)+1.1-i-.42)
for i in range(7):
    barra(300.8+.97*i, 301.25+.97*i, 4.1, 7.2)
for i in range(8):
    barra(302.6+.95*i, 303.05+.95*i, -18, -14.9)
for i in range(6):                                                       # eastbound side at Espinosa Batista
    barra(478.4, 481.4, K(480)-.5-i, K(480)-.95-i)
for w, d in ((-1.35, 1), (4.85, 0)):
    for s0, s1 in ((430, 478),):
        lay(pintura, WHITE, corte(w, w+.1, s0, s1), calle, offset=.013)
lay(pintura, WHITE, corte(lambda s: K(s)-.35, lambda s: K(s)-.45, 430, 476), calle, offset=.013)
# The long joint between lane and bays, and the cross joints that frame the bays.
# Painted islands of 2015 at both mouths of Avenida 49A.
for color, pts, sign in ((WHITE, ((411.2, 3), (415.6, 3.2), (416.6, 5), (413.2, 5.1)), 1), (YELLOW, ((418.2, -11), (424, -11.4), (424.6, -14.4), (419.2, -13.6)), -1)):
    isle = poly(*pts)
    bars = merge(*[poly((s, -16), (s+.35, -16), (s+3.35, 6), (s+3, 6)) if sign > 0 else poly((s, -16), (s+.35, -16), (s+3.35, -9), (s+3, -9)) for s in (408, 409.3, 410.6, 411.9, 413.2, 414.5, 416, 417.4, 418.8, 420.2, 421.6, 423)])
    lay(pintura, color, merge(isle.difference(isle.buffer(-.14, join_style='mitre')), isle.intersection(bars)), calle, offset=.013)
for s0, s1 in ((16, 62), (68.5, 122), (128, 290), (318, 396)):
    lay(tapas, JOINT, corte(1.93, 1.965, s0, s1), calle, offset=.008)
    lay(tapas, JOINT, corte(lambda s: este(s)-1.9, lambda s: este(s)-1.935, s0, s1), calle, offset=.008)


def flecha(s, v, way, turn=0):
    """Lane arrow whose tip lies at s. way is the direction of travel along the axis, turn the side of a second branch."""
    shape = poly((s, v), (s-1.1*way, v-.55), (s-1.1*way, v+.55)).union(poly((s-way, v-.13), (s-3.2*way, v-.13), (s-3.2*way, v+.13), (s-way, v+.13)))
    if turn:
        shape = shape.union(poly(*[(s-k*way, v+w*turn) for k, w in ((2.9, 0), (2.3, 1), (2.3, 1.5), (1.95, 1.5), (2.05, .9), (2.45, 0))]))
        shape = shape.union(poly(*[(s-k*way, v+w*turn) for k, w in ((1.5, 1.4), (2.75, 1.4), (2.1, 2.5))]))
    lay(pintura, WHITE, shape, calle, offset=.013)


flecha(287, -1, 1, 1), flecha(401.4, -10.5, -1)


def chapa(s, v, a, b, color, height, lift=.02, rim_=None):
    """Flat cover, a by b metres, with a pale concrete frame if asked."""
    if rim_:
        big = poly(*[(s+i*(a/2+rim_), v+j*(b/2+rim_)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        lay(tapas, COVER, big, height, offset=lift)
        riser(tapas, COVER, big.exterior, lambda x, z: height(x, z)-.04, lambda x, z: height(x, z)+lift)
        lift += .012
    shape = poly(*[(s+i*a/2, v+j*b/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    lay(tapas, color, shape, height, offset=lift)
    if not rim_:
        riser(tapas, color, shape.exterior, lambda x, z: height(x, z)-.03, lambda x, z: height(x, z)+lift)


def redonda(s, v, r, height=calle):
    (x, z), a = OESTE.at(s, v)
    kit.manhole(tapas, x, z, height(x, z)+.012, a, r)


chapa(59.45, 2.6, .85, 2.6, GRATE, calle, .012), chapa(62.25, 2.6, .75, 2.6, GRATE, calle, .012), chapa(60.9, 2.6, 2.05, 2.6, NEW, calle, .01)
chapa(10.9, -3.7, 1.2, .75, IRON, calle, .012), chapa(25.6, -12.1, .9, .5, IRON, calle, .012), chapa(74.9, .85, 1.1, .8, WHEEL, calle, .01), chapa(159.9, -12.7, 1.25, .8, IRON, calle, .012)
chapa(209, -12, .6, .6, COVER, calle, .012), chapa(217.3, -12.5, 1, .8, COVER, calle, .012), chapa(345, este(345)-3.9, 1.3, .7, IRON, calle, .012)
for s, v in ((39.2, -11.2), (93.3, 4.5), (248.1, -12.7), (300.3, -7.6), (.3, -5.1)):
    redonda(s, v, .34)
redonda(7.2, 6.6, .3, acera), redonda(14, -12.3, .3, acera)
chapa(167.2, 7.2, .9, .8, COVER, acera, .012, .12), chapa(47.9, 8.3, .7, .6, COVER, acera, .012), chapa(99.8, -17, 1.2, .9, IRON, acera, .012), chapa(247.5, 9.8, 1.4, .8, IRON, acera, .012), chapa(313.9, 7.4, .8, .6, PINK, acera, .012)
chapa(251.9, 6.9, .45, .8, ground_('66727c'), acera, .012), chapa(372.6, -15, 1, .95, PINK, acera, .014), chapa(13.6, -16.3, .9, .9, COVER, acera, .012), chapa(487.3, 7.8, .9, .7, PINK, acera, .02), chapa(484.6, 4.75, 1.3, .7, IRON, calle, .025), chapa(484.2, S(484)-1.1, .8, .8, PINK, acera, .012), chapa(485.6, S(486)-1.4, 1, .8, IRON, acera, .012)
# Covers in the lawn.
for s, v, a, b, color in ((17.9, -4.6, 1.7, 1.25, COVER), (23.1, -4.5, .75, .7, PINK), (29.2, -6.1, .8, .5, COVER), (67.3, -5.7, .75, .7, COVER), (71.3, -6.1, .9, 1, GREEN), (68.8, -2.35, 1.3, .7, COVER),
                          (172, -6.9, .95, .7, COVER), (176.7, -6.9, .6, .75, COVER), (284.8, -3.2, .75, .6, PINK), (285.2, -6.2, .95, .85, COVER), (327.2, -4.2, .8, .7, PINK), (340.4, -2.5, .5, .4, GREEN),
                          (343.6, -2.6, 1.4, .95, COVER), (357.7, -6.1, 1, .9, PINK), (379.3, -2.5, .8, .5, COVER)):
    chapa(s, v, a, b, color, jardin, .03)
chapa(381.8, -4.8, 1.25, 1, COVER, jardin, .03)
redonda(381.8, -4.8, .36, lambda x, z: jardin(x, z)+.03)

# Median lawn -------------------------------------------------------------------------------------------
garden = scene.part('Suelo', 'Near Mediana')


def mancha(s, v, a, b, rough=.2):
    """Ragged patch round a station."""
    n = max(14, int((a+b)*3.2))
    wave = [(k, rng.uniform(0, tau), rng.uniform(.5, 1)*rough/k**.35) for k in (2, 3, 5)]
    ring = [P(s+a*r*cos(t), v+b*r*sin(t)) for t, r in ((tau*i/n, 1+sum(h*sin(k*tau*i/n+f) for k, f, h in wave)+rng.uniform(-.05, .05)) for i in range(n))]
    return Polygon(ring).buffer(0)


# Worn ground under the trees: station, offset, half length, half width, colour.
WORN = [(29.6, -4, 5.6, 2.1, SOIL), (35.6, -5.3, 3.2, 1.5, SOIL), (75.7, -4.6, 1.9, 1.3, SOIL), (91.3, -3.4, 4.8, 1.55, SOIL), (96.6, -2.7, 2.2, .6, SOIL), (152, -2.9, 3.6, .8, EARTH), (159.6, -3.1, 3.4, .9, SOIL),
        (184, -3.9, 4.6, 2, EARTH), (191.6, -4, 1.9, 1.1, EARTH), (188.6, -5.6, 2.6, 1.2, EARTH), (219, -5.9, 3.6, 1, EARTH), (228.5, -5, 5.6, 2.2, EARTH), (237.5, -4, 5.5, 2.2, SOIL), (246.6, -4.1, 6, 2.3, SOIL), (254.6, -4.5, 3, 1.9, EARTH),
        (265.3, -4, 1.3, .7, EARTH), (276.4, -4.5, 3.9, 2.2, SOIL), (293, -5, 1.6, 1.2, EARTH), (314.6, -2.7, 1.6, .6, EARTH), (335.2, -4.4, 4, 2.1, SOIL), (348.3, -4.9, 2.7, 2.4, EARTH), (437.6, -5.5, 2, 1.5, SOIL), (441, -7.4, 1.6, .9, SOIL), (450.2, -6, 2, 1.3, SOIL)]
mulch = corte(-2.1, lambda s: K(s)+.4, 371.9, 378.3).buffer(.2).intersection(merge(mancha(375.1, -4.7, 3.7, 3.6, .1)))
spots = [(mancha(s, v, a, b), c) for s, v, a, b, c in WORN]+[(mulch, MULCH)]


def deshilar(shape, lo, hi, step=.62):
    """Same patch with a frayed edge: each point moves at random between lo inwards and hi outwards."""
    out = []
    for g in polygons(shape.simplify(.05)):
        ring, n = g.exterior, max(8, int(g.exterior.length/step))
        mark = [ring.interpolate((i+rng.uniform(-.3, .3))/n, normalized=True).coords[0] for i in range(n)]
        c = g.centroid
        out.append(Polygon([(x+(x-c.x)/max(.2, hypot(x-c.x, z-c.y))*d, z+(z-c.y)/max(.2, hypot(x-c.x, z-c.y))*d) for (x, z), d in ((p, rng.uniform(lo, hi)) for p in mark)]).buffer(0))
    return merge(*out)


# Bare earth breaks into thin grass, then dry grass, then lawn.
bare = [(g, c) for g, c in spots if c is not MULCH]
spots = [(deshilar(g, -.5, .12), c) for g, c in bare]+[(deshilar(mulch, -.4, .1), MULCH)]
thin = merge(*[deshilar(g.buffer(.12), -.3, .38) for g, _ in [*bare, (mulch, 0)]], *[Point(x+rng.uniform(-.7, .7), z+rng.uniform(-.7, .7)).buffer(rng.uniform(.1, .24), 1) for g, _ in bare for x, z in g.exterior.coords[::9]])
halos = merge(*[deshilar(g.buffer(.5), -.3, .5) for g, _ in [*bare, (mulch, 0)]])
halos = merge(halos, *[mancha(s, v, a, b) for s, v, a, b in ((57, -3, 3, .6), (116, -2.6, 2.4, .5), (203, -3, 2.6, .7), (288, -4.6, 2.4, .7), (321, -6.4, 3, .6), (359, -3, 2.8, .7), (397, -2.7, 2.4, .5), (458, -4, 3, .8), (472, -6, 2.6, .9))])
pintar(garden, inner, [*[(c, g) for g, c in spots[::-1]], (THIN, thin), (DRY, halos)], LAWN, jardin, fine=inner)
kind_of_lawn = lambda x, z: acera(x, z)+.01  # noqa: E731
lay(garden, LAWN, grass, kind_of_lawn)
# Stone wall with a green bank behind it, north side.
BANK = corte(9.7, 17.5, 125.9, 155.5).difference(solid.buffer(.1)).difference(walk)
bank_y = lambda x, z: scene.ground(x, z)+WALK+1.55+.2*max(0, sv(x, z)[1]-10)  # noqa: E731
lay(garden, LAWN, BANK, bank_y)
riser(garden, ground_('5f594c', 'block'), BANK.boundary, lambda x, z: scene.ground(x, z)-.1, bank_y)

# Low walls and beds ---------------------------------------------------------------------------------------
muros, plantas = scene.part('Jardines', 'Near Muretes y jardineras'), scene.part('Jardines', 'Near Macizos')


def muro(shape, h, color, top=None):
    """Low wall that follows the walk."""
    high = lambda x, z: acera(x, z)+h  # noqa: E731
    for g in polygons(shape):
        lay(muros, top or color, g, high)
        riser(muros, color, g.boundary, lambda x, z: acera(x, z)-.05, high)


def sombra(part, x, z, h, size):
    """Dark shrub with broad leaves, as in front of the hotel."""
    flora.shrub(scene, part, x, z, h, size)


for shape, h, color, fill in BEDS:
    if shape.is_empty:
        continue
    inside = shape.buffer(-.14, join_style='mitre')
    muro(shape.difference(inside), h, color)
    lay(garden, SOIL, inside, acera, offset=max(.02, h-.08))
    top = lambda x, z, h=h: acera(x, z)+max(.02, h-.08)  # noqa: E731
    west, north_, east, south_ = inside.bounds
    (s0, v0), (s1, v1) = sv(*shape.minimum_rotated_rectangle.exterior.coords[0]), sv(*shape.minimum_rotated_rectangle.exterior.coords[2])
    sm, vm, lo, hi = (s0+s1)/2, (v0+v1)/2, min(s0, s1)+.5, max(s0, s1)-.5
    row = [P(lo+(hi-lo)*i/4, vm) for i in range(5)]
    if fill == 'mata':
        flora.groundcover(scene, plantas, inside.buffer(-.02), top, .38)
    elif fill in ('seto', 'cerca'):
        flora.hedge(scene, plantas, row, top, width=min(.9, abs(v1-v0)*.62), height=.7 if fill == 'seto' else 1.9, loose=True)
    elif fill == 'palmas':
        for i in range(5):
            x, z = P(sm+.7*cos(i*1.3), vm+.7*sin(i*1.3))
            flora.heliconia(scene, plantas, x, z, top(x, z), 1.1)
    elif fill in ('sombra', 'arbusto'):
        for i in range(6 if fill == 'sombra' else 4):
            x, z = P(lo+(hi-lo)*(i+.5)/(6 if fill == 'sombra' else 4), vm+rng.uniform(-.25, .25)*abs(v1-v0))
            sombra(plantas, x, z, top(x, z), rng.uniform(.9, 1.3))
    elif fill == 'bola':
        flora.shrub(scene, plantas, *P(sm, vm), top(*P(sm, vm)), 1)
    elif fill == 'flores':
        flora.groundcover(scene, plantas, inside.buffer(-.02), top, .3)
    elif fill == 'cicas':
        for i in range(3):
            x, z = P(lo+.3+(hi-lo-.6)*i/2, vm)
            flora.heliconia(scene, plantas, x, z, top(x, z), .9)
WALLS = [(corte(8.5, 8.75, 372.2, 383.4), 1.05, LIME), (corte(9.8, 10.05, 189.2, 195.2), .85, LIME), (corte(9.7, 9.8, 189.2, 195.2), .16, ('Concrete', 'd2a52c')), (corte(9.6, 10.7, 195.6, 198.3), 1.15, CREAM), (corte(9.6, 10.7, 200.3, 202.8), 1.15, CREAM),
         (corte(10, 10.25, 203, 206), .85, LIME), (corte(9.9, 10, 203, 206), .16, ('Concrete', 'd2a52c')), (corte(9.4, 9.65, 92.6, 101), .55, ('Concrete', 'd9bd98')), (corte(11.9, 12.1, 391.6, 400.8), .6, ('Concrete', 'b9a68b')),
         (corte(8.75, 9.75, 103.6, 107.6), .17, LIME), (corte(9.1, 9.75, 103.9, 107.3), .34, LIME), (corte(sur(3.6), sur(3.8), 109.2, 115.4), .75, LIME), (corte(sur(3.5), sur(3.75), 126.5, 138.5), .85, LIME), (corte(9.05, 11.3, 13.4, 13.5), .1, CREAM)]
for shape, h, color in WALLS:
    muro(shape.intersection(walk), h, color)
# South garden wall at 126-138: dark stones with wide white joints under a white coping.
for row in range(3):
    s = 126.55+rng.uniform(0, .15)
    while s < 138.15:
        wide, low = rng.uniform(.28, .5), .03+.26*row
        ring = [(s+wide*(.5+.54*cos(t)*rng.uniform(.9, 1.04)), low+.12+.128*sin(t)*rng.uniform(.84, 1.06)) for t in (tau*(i+.5)/6 for i in range(6))]
        (x, z), a = OESTE.at(s, S(s)-3.485)
        kit.Local(muros, x, z, acera(x, z), a).facing(('Concrete', rng.choice(('4d4a46', '5c5750', '3f3d3b', '665d53'))), (0, 1, 0), *[(u-s, 0, w) for u, w in ring])
        s += wide+.05
for s in range(270, 295, 4):                                              # clumps in the lawn before the white plinth
    x, z = P(s+rng.uniform(-.6, .6), S(s)-2.05)
    if grass.contains(Point(x, z)):
        (flora.heliconia if s % 8 else flora.shrub)(scene, plantas, x, z, acera(x, z), rng.uniform(1.2, 1.7))

# Trees ------------------------------------------------------------------------------------------------------
number = 0
YOUNG = '5d7f30', '7b9c3a', '9dba4c', 'b7cd62'
LIGHT = '56762c', '77953a', '97ae4c', 'aebf62'


def partes():
    global number
    number += 1
    return scene.part('Arbolado', f'Near Copa {number:03}'), scene.part('Arbolado', f'Mid Tronco {number:03}')


def copa(s, v, height, spread, r=.2, fork=None, lean=(0, 0), stems=1, *, tones=flora.BROAD, cards=150, bark='7d6f5e', boughs=3, flat=1., roots=0, size=None, y=None):
    """Tree read from a photo: trunk radius, height of the fork, lean of its top along and across the avenue, number of stems, crown."""
    (x, z), a = OESTE.at(s, v)
    near, core = partes()
    h = (y or (jardin if median.contains(Point(x, z)) else acera))(x, z)-.03
    root, fork = (x, z, h), fork or height*.38
    tip = shift((0, 0), a, *lean)
    skin = ('Foliage', bark, 'bark')
    top = flora.add(root, ((*tip, 0), 1), (flora.UP, fork))
    turn, ends = rng.uniform(0, tau), []
    for i in range(stems):
        d = flora.heading(turn+.5+tau*i/stems, 0)
        foot = flora.add(root, (d, .6*r if stems > 1 else 0))
        end = flora.add(top, (d, fork*.17 if stems > 1 else 0))
        middle = tuple(p*.5+q*.5 for p, q in zip(foot, end))
        flora.limb(core, skin, [flora.add(foot, (flora.UP, -.15)), flora.add(foot, (flora.UP, .32)), flora.add(middle, (d, .03)), end], [r*1.5, r*1.06, r*.92, r*(.8 if stems < 2 else .6)], 7 if r > .17 else 5)
        ends.append(flora.add(end, (flora.UP, -.25 if stems < 2 else -.06)))

        if roots:
            for j in range(roots):
                e = flora.heading(turn+tau*j/roots+rng.uniform(-.3, .3), 0)
                flora.limb(near, skin, [flora.add(root, (e, r*.8), (flora.UP, .38)), flora.add(root, (e, r*1.9), (flora.UP, .12)), flora.add(root, (e, r*3), (flora.UP, .0))], [r*.42, r*.28, .02], 4)
    rise = (height-fork)
    heart = flora.add(root, ((*tip, 0), 1.25), (flora.UP, height-rise*.34*flat))
    lobes = [(heart, spread*.58, rise*.34*flat)]
    for i in range(boughs):
        b = turn+.5+tau*i/boughs+rng.uniform(-.25, .25)
        c = flora.add(heart, (flora.heading(b, 0), spread*rng.uniform(.46, .58)), (flora.UP, -rise*rng.uniform(.1, .3)))
        lobes.append((c, spread*rng.uniform(.42, .54), rise*rng.uniform(.2, .27)*flat))
        start = ends[i % stems]
        elbow = tuple(p*.52+q*.48 for p, q in zip(start, c))
        flora.limb(core, skin, [start, flora.add(elbow, (flora.UP, rise*.05)), c], [r*.62, r*.42, r*.12], 4)
    flora.limb(core, skin, [ends[-1], flora.add(heart, (flora.UP, rise*.34*flat-.15))], [r*.6, .02], 4)
    flora.lobe(core, ('Foliage', tones[0], 'leaf'), rng, flora.add(heart, (flora.UP, -rise*.1)), spread*.66, rise*.33*flat, rise*.17, 8, ((-.25, .92), (.45, .82)), .13)
    flora.crown(near, rng, lobes, tones, round(cards*.87), size or min(1.75, .55+spread*.2), drop=.55)
    scene.counts['árboles'] += 1


def planta(kind, s, v, y=None, **options):
    near, core = partes()
    x, z = P(s, v)
    kind(scene, near, core, x, z, (y or (jardin if median.contains(Point(x, z)) else acera))(x, z)-.03, **options)
    scene.counts['árboles'] += 1


def ramas(s, v, height, spread, stems=3, r=.045, bark='8a7a63', bole=0, tones=YOUNG, leaf=1.):
    """Slim young tree with bare stems and few leaves. bole is the height of a single trunk below the stems."""
    (x, z), a = OESTE.at(s, v)
    near, core = partes()
    root, skin = (x, z, (jardin if median.contains(Point(x, z)) else acera)(x, z)-.03), ('Foliage', bark, 'bark')
    if bole:
        flora.limb(core, skin, [root, flora.add(root, (flora.UP, bole))], [r*1.2, r], 4)
        root, height = flora.add(root, (flora.UP, bole-.03)), height-bole
    for i in range(stems):
        d = tau*i/stems+rng.uniform(-.4, .4)
        mid, end = flora.add(root, (flora.heading(d, 0), spread*.2), (flora.UP, height*.5)), flora.add(root, (flora.heading(d, 0), spread*.62), (flora.UP, height*rng.uniform(.78, .92)))
        flora.limb(core, skin, [root, mid, end], [r, r*.75, r*.3], 4)
        for j in range(9):
            p = flora.add(end, (flora.heading(rng.uniform(0, tau), 0), spread*rng.uniform(.03, .4)), (flora.UP, rng.uniform(-.5, .16)*height*.45))
            flora.card(near, ('Foliage', rng.choice(tones), 'leaf'), rng, p, flora.heading(rng.uniform(0, tau), rng.uniform(.1, 1.2)), rng.uniform(.45, .8)*min(1, spread*.7)*leaf)
    scene.counts['árboles'] += 1


# Median, station by station.
ramas(23.9, -4.6, 5.2, 2.3, 6, .05)
copa(25.6, -4.3, 11.5, 4.6, .21, 4.2, bark='7c5f4c', cards=130)
copa(32.7, -5.1, 11, 5.6, .3, 3.2, cards=185, tones=flora.BROAD)
copa(42.8, -4.2, 13, 5.6, .33, 2.6, stems=2, cards=150, boughs=4, tones=LIGHT)
copa(52.1, -4.6, 14, 4.8, .25, 6.2, (.5, 0), bark='8c8172', cards=150)
copa(64, -4.5, 8.5, 3.6, .11, 3.2, (-.4, .1), cards=100, tones=flora.FEATHERY)
copa(73.3, -4.5, 6.4, 3.7, .13, 1.7, cards=170, boughs=4, tones=flora.FEATHERY, bark='5c5044')
copa(80.2, -4.2, 11.5, 4.6, .17, 4.8, (.2, 0), cards=120, bark='85796a')
copa(91.8, -4.6, 11.5, 5.6, .2, 2.5, (.3, 0), cards=155, bark='65594b')
copa(98.3, -4.6, 4.8, 1.8, .06, 1.5, cards=90)
copa(105.2, -4.9, 12, 4.7, .24, 5, (.25, 0), bark='8f8270', cards=130)
ramas(114.6, -4.6, 2.5, 1, 3, .022, bole=.8, tones=('8b8a3a', 'a59b45', '9aa04e'), leaf=.5)
copa(119.4, -5.2, 12.5, 4.8, .25, 4.6, (.2, 0), cards=130, tones=LIGHT, bark='857765')
ramas(124.5, -5, 2.5, .8, 3, .022, bole=.9, tones=('7d8a38', '9a9a45', '8a983f'), leaf=.5)
copa(150.3, -4.8, 7.6, 3.8, .22, 2.1, cards=150)
copa(157.2, -4.3, 6.8, 3.9, .11, 1.3, (-.9, .3), stems=3, cards=110, tones=LIGHT)
copa(166.1, -3.9, 9.5, 3.9, .22, 4, cards=120, tones=LIGHT, bark='93887a')

copa(175.1, -4.8, 7.4, 3.6, .13, 2.2, (.3, 0), stems=2, cards=120, tones=LIGHT)
copa(184.1, -4.7, 10.5, 4.5, .24, 3.6, cards=140, tones=('5b4a2c', '6c6a30', '7f7f3a', '8f8b48'), bark='7a6a55')
copa(191.5, -4.2, 13.5, 4.9, .2, 5.5, cards=150, bark='8b7f70')
copa(201.8, -5.2, 13.5, 4.8, .24, 5.6, bark='877b6b', cards=150)
ramas(209.6, -4.3, 4.8, 1.5, 2, .05)
copa(216.4, -4.5, 12, 4.6, .2, 4.8, (.4, 0), cards=130)
copa(226.6, -4.6, 11, 4.3, .15, 4, (.3, .1), cards=120, tones=LIGHT)
copa(231.8, -3.9, 15, 7.2, .58, 3.1, cards=240, boughs=5, bark='4e4438', roots=7)
copa(242.6, -3.6, 11, 4.6, .19, 3.2, cards=150)
copa(249.5, -4.2, 11.5, 5, .26, 2.6, cards=145, roots=8)
copa(256.3, -4.2, 14, 5, .24, 3.4, (.9, 0), stems=2, cards=160, bark='8a7d6c')
copa(264.7, -5.7, 12, 4.6, .17, 4, (1.2, .8), cards=120, tones=LIGHT)
copa(276.2, -3.5, 6.8, 4.1, .23, 1.5, cards=200, boughs=5)
copa(283.1, -3.8, 12.5, 4.4, .3, 5.4, (.2, 0), bark='8f7f6b', cards=140)
copa(292.5, -5.5, 7.8, 4, .13, 2, (-.3, 0), stems=2, cards=140, tones=flora.FEATHERY)
copa(334.6, -4.6, 16, 9, .62, 3.4, cards=290, boughs=6, flat=.8, tones=LIGHT, bark='594d40', roots=8, size=2)
copa(348.4, -4.6, 13, 5.2, .22, 4.8, (.6, 0), cards=150, tones=LIGHT, bark='a3937b')
copa(354.5, -4.9, 13, 4.6, .19, 4.6, (.5, 0), cards=140, tones=LIGHT, bark='8a7c69')
copa(375.2, -4.7, 15, 6, .27, 6, (-.3, .1), bark='91867a', cards=155, boughs=4)
copa(393.3, -5.1, 13, 5, .25, 5.2, bark='857a6c', cards=150)
copa(401.3, -5.2, 13.5, 4.8, .2, 5.6, bark='6a5f52', cards=130)
copa(438, -5.6, 16, 7.4, .5, 6.4, cards=190, boughs=5, bark='594e42')
copa(450.2, -5.9, 7.2, 4.1, .16, 2, stems=2, cards=150, boughs=4, flat=1.1)
copa(461.3, -6.2, 8.6, 3, .1, 3, cards=90, tones=LIGHT)
copa(470.3, -6.2, 6.4, 3.1, .13, 1.9, cards=90)
copa(481.3, 8.9, 5.6, 2.3, .1, 1.8, stems=2, cards=90, tones=LIGHT), copa(477.5, S(477)-1.3, 5.6, 2, .08, 2, cards=90, tones=LIGHT)
ramas(474.5, -6, 3.2, 1.6, 4, .04)
# North walk.
FEATHER = [(24.5, 6.4, 5, 2.2), (31.8, 6.4, 7.2, 3), (38.6, 6.4, 7, 3.2), (45, 6, 6, 2.8), (101, 6.3, 7, 3.2), (104.6, 6.3, 6.6, 3), (78.3, 6.3, 7, 3.6), (168.3, 7.4, 6.8, 3.4), (241.5, 6.3, 5.6, 2.2), (291.2, 6.3, 6.2, 2.6),
           (321.9, 6.4, 5.6, 2.3), (337, 6.4, 6, 2.6), (375, 7, 5, 2.1), (379.8, 7, 5.2, 2.2)]
for s, v, h, r in FEATHER:
    planta(flora.feathery_tree, s, v, height=h, spread=r)
copa(48, 6.1, 5, 2.1, .09, 2, tones=('5b6f2b', '8b9437', 'c0a233', 'd6b63a'), cards=70)
copa(57, 6.3, 5, 2.3, .1, 1.9, cards=130)
copa(90.4, 8.6, 5.4, 1.9, .06, 2.2, cards=50), copa(93.8, 6.2, 5.2, 1.3, .06, 1.9, cards=80, flat=1.4)
copa(115.9, 6.2, 6.6, 3.3, .13, 2, (1.1, .3), cards=120, tones=YOUNG)
copa(143.9, 6.9, 6, 3, .11, 1.7, (-1, -.5), cards=110, tones=YOUNG), copa(150.5, 8.9, 6.6, 2.8, .1, 1.6, stems=3, cards=100, tones=YOUNG), copa(154.2, 8.8, 6.8, 2.8, .1, 1.7, stems=2, cards=100, tones=LIGHT)
usual, flora.FEATHERY = flora.FEATHERY, YOUNG                            # bright feathery crowns at the stone wall
planta(flora.feathery_tree, 131, 9.2, height=6, spread=2.9), planta(flora.feathery_tree, 137, 9.1, height=6.3, spread=3)
flora.FEATHERY = usual
for i in range(9):                                                        # bamboo clump beside the car court
    s, v = 125+.5*cos(i*2.1), 8.9+.45*sin(i*2.1)
    (x, z), a = OESTE.at(s, v)
    bambu = scene.part('Arbolado', 'Near Bambú') if not i else bambu
    tip = flora.add((x, z, acera(x, z)+5.4), (flora.heading(i*2.1, 0), 1.1))
    flora.limb(bambu, ('Foliage', '8c8a55', 'bark'), [(x, z, acera(x, z)-.05), flora.add((x, z, acera(x, z)+2.9), (flora.heading(i*2.1, 0), .25)), tip], [.045, .04, .012], 4)
    for j in range(3):
        flora.card(bambu, ('Foliage', rng.choice(YOUNG), 'feather'), rng, flora.add(tip, (flora.heading(rng.uniform(0, tau), 0), .5), (flora.UP, -.5*j)), flora.heading(rng.uniform(0, tau), .8), 1.1)
planta(flora.round_tree, 173.8, 9.8, height=3.2, spread=.8, clipped=False)
copa(213, 6.4, 5, 1.6, .07, 1.8, cards=80, flat=1.3, tones=YOUNG), copa(217.7, 6.35, 6.6, 3, .13, 2.2, cards=130), copa(227, 6.4, 6.4, 2.8, .12, 2.2, cards=110)
copa(261, 6.2, 4.4, 2.1, .08, 1.7, cards=130), copa(269.4, 6.4, 7, 3.6, .14, 2.2, cards=135), copa(273, 6.3, 5.4, 2.3, .11, 1.9, cards=110), copa(282, 6.3, 3.9, 1.1, .07, 1.5, cards=80, flat=1.3, tones=YOUNG), copa(286.3, 6.3, 5.6, 1.7, .07, 2.4, cards=80, tones=YOUNG)
copa(6.9, 10.6, 6.6, 2.7, .1, 2.4, cards=100, tones=LIGHT, bark='a59884'), copa(6.1, 7.4, 5.6, 2, .07, 2.3, cards=80, tones=LIGHT, bark='a59884')
copa(352.6, 6.6, 7.2, 3.6, .15, 2.3, cards=145), copa(366.1, 6.4, 6.2, 2.8, .1, 2.3, cards=110, tones=LIGHT), copa(369.8, 7.3, 4.8, 1.9, .07, 1.8, cards=80, tones=YOUNG), copa(385, 7.5, 5.2, 1.7, .05, 2.2, cards=60), copa(400, 7, 4.7, 2.1, .1, 1.7, cards=150)
# South walk.
copa(22.2, -15.5, 7.6, 3, .13, 1.9, cards=100, bark='a59884', tones=LIGHT)
copa(35.9, S(36)-2.6, 9, 4.3, .17, 2, stems=3, cards=130)
copa(55.1, S(55)-1.7, 6.4, 2.8, .07, 1.6, stems=4, cards=120, tones=LIGHT)
for s, v, h, r in ((67, -15.2, 5.6, 2.7), (80, -15.2, 6, 3), (90.5, -15.2, 5.8, 2.9), (96.5, -15.2, 5.4, 2.6), (126, -15.1, 6, 2.8), (259.3, -15, 4.8, 2.2), (317, -16.1, 6.4, 3.5), (380, -15.5, 6.2, 2.8), (386.7, -15.6, 5.8, 2.7), (393.3, -15.7, 6, 2.9)):
    planta(flora.feathery_tree, s, v, height=h, spread=r)
copa(85, S(85)-1.1, 5, 2.2, .08, 1.7, (.7, 0), cards=70), copa(136.5, -15.1, 6, 2.7, .11, 2, cards=120)
copa(207.1, -15.3, 5, 2.2, .07, 2, cards=150), ramas(212.6, -16.4, 7, 2, 2, .07)
copa(243.2, -15.2, 7, 3.2, .15, 2, cards=130), copa(253.4, -15.1, 6.2, 2.9, .13, 2, cards=150)
copa(268.3, -15, 4.8, 2, .07, 2, cards=130), copa(274.6, -15, 5.6, 2.6, .11, 2.1, cards=140), copa(278.3, -15, 5, 2.1, .09, 2, cards=90), copa(282.9, -15, 5.6, 2.5, .11, 2, cards=130), copa(286.7, -15, 6, 2.2, .07, 2.6, (.6, 0), cards=60, tones=LIGHT)
copa(325.1, -14.7, 5.4, 2.2, .07, 2, cards=130), copa(327.9, -14.7, 7.6, 2.5, .07, 4, cards=90), copa(362.2, -16, 6.4, 3, .12, 2.2, (.4, 0), cards=130), copa(376.5, -15.4, 5, 2.1, .07, 2, cards=130), copa(383.2, -15.5, 5.6, 2.3, .09, 2, cards=90)
# Royal palms and small palms of the west end, and the palms of the crossing.
for s, v, h in ((441.6, 6.7, 11), (450.5, 6.7, 12.5), (454.4, 6.9, 8.5), (420.8, -18, 11.5), (432.6, -17.4, 11), (441.8, -17.7, 12), (452.6, -18, 11.5)):
    planta(flora.palm, s, v, height=h, fronds=14, reach=2.9)
blanco = scene.part('Arbolado', 'Near Base encalada')
x, z = P(441.6, 6.7)
flora.limb(blanco, ('Foliage', flora.LIME, 'bark'), [(x, z, acera(x, z)-.05), (x, z, acera(x, z)+.5), (x, z, acera(x, z)+1.7)], [.46, .37, .31], 7)
for s, v, h in ((299.5, -17.5, 3.4), (298.2, 11.5, 2.6), (298.1, 16, 3), (446.3, -6.6, 2.6)):
    planta(flora.palm, s, v, height=h, fronds=11, reach=1.5)

# Planting of the median.
macizos = scene.part('Jardines', 'Near Lirios y lenguas')


def fila(kind, s0, s1, v, spacing, **options):
    flora.row(kind, scene, macizos, [P(s0+(s1-s0)*i/6, v) for i in range(7)], jardin, spacing, .14, **options)


fila(flora.spider, 47.6, 53.6, -2.55, .6, size=.5)
fila(flora.spider, 54.2, 64.8, -5.9, .62, size=.5)
fila(flora.spider, 49, 52, -5.8, .9, size=.45)
fila(flora.spider, 75.6, 81, -5.9, .7, size=.48)
fila(flora.spider, 75.4, 82.8, -2.55, .75, size=.5)
fila(flora.spider, 65.5, 67, -2.6, .7, size=.42)
fila(flora.sansevieria, 101.6, 104.4, -5.2, .42, size=.95)
fila(flora.sansevieria, 102.4, 104.5, -3.9, .5, size=.9)
for s, v in ((90.4, -4.5), (90.6, -5.2), (90.2, -5.9), (95.2, -5.6), (95.8, -5.9)):
    x, z = P(s, v)
    flora.sansevieria(scene, macizos, x, z, jardin(x, z), rng.uniform(.7, .95))
for i in range(15):
    x, z = P(119.4+1.3*cos(i*tau/15), -5.2+1.1*sin(i*tau/15))
    flora.spider(scene, macizos, x, z, jardin(x, z), .62)
for s, v in ((145.7, -2.9), (146.3, -4.1), (144.8, -4.9), (145.4, -3.4), (146.1, -4.7)):
    x, z = P(s, v)
    flora.spider(scene, macizos, x, z, jardin(x, z), .62)
for i in range(4):
    x, z = P(22.2+.5*cos(i*1.6), -15.5+.45*sin(i*1.6))
    flora.spider(scene, macizos, x, z, acera(x, z)-.02, .4)
flora.groundcover(scene, macizos, merge(corte(-3.3, -6.9, 104.6, 108.4)).difference(disco(105.2, -4.9, .45)), jardin, .36)
flora.groundcover(scene, macizos, corte(M, K, 482.2, 488).intersection(median).buffer(-.75), jardin, .34)
for s, v, a, b in ((207.6, -4.3, 1.35, .75), (211.8, -4.2, 1.15, .7)):
    flora.groundcover(scene, macizos, mancha(s, v, a, b, .05), jardin, .62)
copa(77.4, -4.5, 2.2, .85, .06, .7, cards=55, size=.55, flat=1.4)
# Clipped green bed round the back of the masonry box.
bed = corte(-2.5, lambda s: K(s)+.7, 399, 406.1).buffer(-.6).buffer(.6).difference(merge(corte(-3.7, -6.5, 398, 400), disco(401.3, -5.2, .3)))
for low, high, inset in ((-.03, .3, 0), (.29, .4, .13)):
    shape = bed.buffer(-inset)
    lay(macizos, ground_('3d5a2b', 'grass'), shape, jardin, offset=high)
    riser(macizos, ground_('3d5a2b', 'grass'), shape.boundary, lambda x, z, low=low: jardin(x, z)+low, lambda x, z, high=high: jardin(x, z)+high)
for s, v, size in ((172.6, -5.2, 1.15), (428.9, -4.8, .9), (430.2, -6.6, .8), (447.9, -7.2, 1.5)):
    x, z = P(s, v)
    flora.shrub(scene, macizos, x, z, jardin(x, z), size)
for s, v, size in ((484.3, 10.6, 1.9), (486.6, 9.6, 1.6), (487.3, 11.7, 1.6)):
    x, z = P(s, v)
    flora.shrub(scene, macizos, x, z, acera(x, z), size)
for s, v, size in ((441.9, -6.3, 1.25), (457, -6.9, 1.2)):                 # cycads
    x, z = P(s, v)
    for i in range(16):
        b, lift = i*flora.GOLDEN, rng.uniform(.25, 1)
        flora.spray(macizos, ('Foliage', rng.choice(flora.FRONDS), 'palm'), (x, z, jardin(x, z)+.25), flora.heading(b, lift), flora.heading(b, lift+pi/2), size*rng.uniform(.85, 1.1), .42, .35, .4, .8)
flora.tufts(scene, macizos, inner.difference(merge(*[g for g, _ in spots], halos)).buffer(-.3), jardin, .3, .13)
flora.tufts(scene, macizos, halos.intersection(inner).difference(merge(*[g.buffer(-.15) for g, _ in spots])), jardin, .8, .09)
flora.tufts(scene, macizos, grass.buffer(-.1), kind_of_lawn, .5, .13)

# Furniture ------------------------------------------------------------------------------------------------------
piedra, acero, muebles, postes = (scene.part('Mobiliario', n) for n in ('Near Bolardos de concreto', 'Near Bolardos de acero', 'Near Mobiliario', 'Mid Postes y luces'))


class Piedra(kit.Local):
    """Local frame that leans by an angle toward +u."""
    lean = 0

    def p(self, u, v, w):
        return super().p(u*cos(self.lean)+w*sin(self.lean), v, w*cos(self.lean)-u*sin(self.lean))


def bolardo(s, v, patch=None, lean=0, y=jardin, toward=None):
    """Beige concrete bollard with a brown foot. patch is the side of its small red reflector, as an angle from the avenue (0 west, 90 north)."""
    (x, z), a = OESTE.at(s, v)
    turn = (toward if toward is not None else patch if patch is not None else rng.uniform(0, 360))*pi/180
    f = Piedra(piedra, x, z, y(x, z)-.03, (a[0]*cos(turn)-a[1]*sin(turn), a[1]*cos(turn)+a[0]*sin(turn)))
    f.lean = lean*pi/180
    f.lathe([('Concrete', '8a7962'), ('Concrete', rng.choice(('a09580', '9a8f7c', 'a59a85'))), ('Concrete', 'a89e8a'), ('Concrete', 'a89e8a')], [(.138, -.04), (.135, rng.uniform(.1, .2)), (.13, .65), (.1, .735), (.04, .765)], 7)
    if patch is not None:
        f.panel(('Concrete', 'a8362c'), '+u', .1215, -.055, .055, .52, .575)
    scene.counts['bolardos de concreto'] += 1


def hilera(s0, s1, v, step, patch=None, share=1.):
    n = max(1, round((s1-s0)/step))
    for i in range(n+1):
        s = s0+(s1-s0)*i/n
        marked = patch is not None and rng.random() < share
        bolardo(s, v(s) if callable(v) else v, patch+rng.uniform(-12, 12) if marked else None, rng.choice((0, 0, 0, 2, 3, 6)))


hilera(13.2, 18.4, -2.25, 1.04, 165), bolardo(13.1, -3.25, 180, 2), bolardo(13.1, -4.4, 175)
for s, v in ((294.9, -3.2), (295, -4.4), (295, -5.5), (294.8, -6.5), (313.2, -5.9), (313.1, -4.6), (313.2, -3.3), (406.9, -7.3), (407, -5.6)):
    bolardo(s, v)
hilera(86.5, 98, -2.2, 1.05, 120), hilera(224.4, 237.2, -2.3, 1.12, 125, .7), hilera(288, 293.8, lambda s: K(s)+.55, 1.15), hilera(314.3, 317, -2.4, 1.3), bolardo(318.2, -2.4, 95, 2)
hilera(362, 370.2, lambda s: K(s)+.6, 1, -50, .5)
bolardo(223.3, -3.1, 60, 62)                                              # knocked over, and its broken footing
for i in range(9):                                                        # round the nose at the second gap
    t = i/8
    bolardo(376.5+7.1*t, K(377)+.65+1.9*max(0, t-.42)**1.5/.58**1.5, -45 if i % 2 else None, rng.choice((0, 2, 4)))
bolardo(64.3, S(64)-.75, y=acera)

STEELS = [(6.6, 5.7), (7.4, 4.6), (8.5, 3.5), (10, 3.3), (11.9, 3), (11.3, 4.4), (5.5, 9.2), (5.6, 12), (61.4, 7.6), (62.6, 6.8), (63.3, 6.1), (68.3, 6.2), (69.4, 6.4), (78.7, 6.9), (91.7, 6.3), (91.9, 7.4), (187.2, 6.3), (187.3, 7.6), (194.8, 6.4), (195, 7.5), (198.6, 7.3),
          (206.9, 6.2), (209.1, 6.2), (218.6, 6.2), (232.2, 9.6), (238.6, 7.7), (240.1, 7.7), (243.1, 7), (249.9, 6.6), (258.9, 6.4), (259.6, 7.9), (292.6, 3.1), (295.4, 3.1), (298, 3), (299.9, 3.2), (300, 4.8), (299.9, 7), (310, 6.5), (310.1, 4.7), (311.4, 3.2), (313.1, 3.1),
          (358.2, 8.4), (359.5, 8.5), (363.6, 7), (391.6, 6.5), (395.4, 6.5), (398.1, 6.5),
          (8, -14.9), (8, -18.1), (10, -15.7), (10.3, -12.8), (12.3, -12.1), (63.3, -16.6), (63.3, -18.7), (95, -16.6), (139, -16.2), (141.5, -16.2), (173, -17.2), (184.1, -15.1), (250.8, -15.4), (259.9, -15.4), (267.1, -15.3),
          (297.6, -15.2), (299.9, -17.8), (301.1, -19.1), (404.2, -14.2), (403.9, -15), (313.9, -11.9), (313.3, -12.6), (312.6, -13.4), (311.7, -14.2), (310.9, -16), (344.6, -16.1), (367.1, -18)]
for s, v in STEELS:
    (x, z), a = OESTE.at(s, v)
    if walk.buffer(-.1).contains(Point(x, z)):
        kit.steel_bollard(acero, x, z, acera(x, z), a)
        scene.counts['bolardos de acero'] += 1
    else:
        print('bolardo fuera', s, v)


def baranda(p, q, h=.78, bar=.05):
    """Black rail of square tube: two posts and a top bar."""
    muebles.tube(BLACK, [(*p, acera(*p)-.02), (*p, acera(*p)+h), (*q, acera(*q)+h), (*q, acera(*q)-.02)], bar/1.6, 4)
    scene.counts['barandas'] += 1


for s0, s1, v in ((92.8, 96, 9.15), (97, 100.2, 9.15), (100.9, 103.3, 8.9), (108, 111.2, 8.9), (112.3, 115, 9.3), (290.2, 293.4, 8.6), (294, 296.8, 8.6)):
    baranda(P(s0, v), P(s1, v))
for v0, v1 in ((9.6, 12.4), (12.7, 15.5), (15.8, 18.6)):
    baranda(P(299.35, v0), P(299.35, v1))


def caja(s, v, a, b, h, color, y=acera, lift=0, part=muebles):
    """Box a along and b across the avenue."""
    (x, z), d = OESTE.at(s, v)
    base = y(x, z)+lift
    part.bar(color, (x, z), d, a, b, base, base+h)


def totem(s, v, color='b9c2c6'):
    """Advertising column with blank panels on a dark foot."""
    caja(s, v, .42, 1.35, .75, ('Metal', '3a3f42'), lift=-.03)
    caja(s, v, .26, 1.4, 2.15, ('Metal', '2c3033'), lift=.72)
    for k in (-1, 1):
        caja(s+k*.136, v, .012, 1.16, 1.85, ('Metal', color), lift=.87)
    scene.counts['tótems'] += 1


totem(13.2, 4), totem(209.5, 7.2), totem(403, -13.9, 'a5483d'), totem(314.2, 4.2), totem(292.6, S(292)-.95)


def quiosco(s, v, a, b, h, rubble=False, doors=False):
    """Masonry box with dark panels on a plinth."""
    wall, panel = ('Concrete', 'b1a995'), ('Concrete', '3c3d39')
    caja(s, v, a+.16, b+.16, .5, ('Concrete', 'c3bba6'), jardin, -.15)
    caja(s, v, a, b, h-.5, wall, jardin, .34)
    caja(s, v, a+.24, b+.24, .1, ('Concrete', '9a9382'), jardin, h-.17)
    for k in (-1, 1):
        if doors:                                                         # two pale steel boxes beside a dark recess, facing the roadway ahead
            caja(s-a/2-.03, v+k*b*.33, .08, b*.27, .75, ('Metal', 'b9b9b0'), jardin, 1.05)
            caja(s-a/2-.008, v+k*.14, .02, .28, .95, panel, jardin, .9)
        else:
            caja(s, v+k*(b/2+.008), a*.8, .02, h-.95, panel, jardin, .55)
    if rubble:
        for i in range(14):
            t = tau*i/14
            caja(s+(a*.5+.35)*cos(t)*rng.uniform(.95, 1.2), v+(b*.5+.35)*sin(t)*rng.uniform(.95, 1.15), rng.uniform(.2, .4), rng.uniform(.18, .3), .16, ('Concrete', rng.choice(('a39a88', '8f8777', 'b5ad9b'))), jardin, -.05)
    scene.counts['casetas'] += 1


quiosco(35.1, -3.8, 1.8, 1.7, 1.9, True), quiosco(258.9, -4.9, 1.7, 1.2, 1.9), quiosco(399, -5.1, 1.1, 2.1, 2.15, doors=True)
for s, v, a, b, h, c in ((21.5, -4.5, .5, .36, 1.75, 'a4a9a9'), (324.4, -4.6, .45, 1.15, 1.4, 'b5b9b6'), (465.3, -4.4, 1, .5, 1.25, 'b9bdba')):
    caja(s, v, a+.1, b+.1, .2, CONC, jardin, -.08)
    caja(s, v, a, b, h, ('Metal', c), jardin, .12)
caja(166.5, -3.7, .36, .34, .95, CONC, jardin, -.05), caja(383.7, -5, .09, .09, .95, ('Metal', '8fb0c0'), jardin), caja(354, -4.2, .6, .5, .55, CREAM, jardin, -.06), caja(230.5, -3.2, .7, .5, .55, CONC, jardin, -.08), caja(276.9, -4.4, .55, .3, .5, CONC, jardin, -.06), caja(276.2, -4.5, .3, .5, .42, CONC, jardin, -.06), caja(74.1, -3.45, .5, .4, .5, CONC, jardin, -.06), caja(74.75, -3.5, .14, .4, .5, CONC, jardin, -.06), caja(70.4, 8.2, 2.1, 1.1, 1.5, LIME), caja(45.6, 8.3, 2.3, .9, 1.35, LIME), caja(179.5, 9.1, 1.2, .8, 1.25, ('Metal', 'bcc1be')), caja(185.9, 9.3, 1.9, .7, 1.2, LIME)
caja(191.6, S(191)-.5, .95, .6, .35, CONC), caja(191.6, S(191)-.5, .8, .5, .7, ('Metal', '8fae86'), lift=.34), caja(182.3, -19.6, 1.6, 1.1, 1.3, ('Concrete', '9c9587'))
caja(300.5, -20.8, .4, .4, .8, ('Metal', '33619f'), lift=.5), caja(300.5, -20.8, .12, .12, .55, GREY, lift=-.03)
for s, v in ((254.9, 9.4), (260.6, 9.2)):
    caja(s, v, .1, .1, 1.5, ('Metal', 'c2402f'))
for s, v, h in ((102.5, S(102)-3.1, 1.05), (109.6, -20.3, 1.05), (259.1, 5.55, 1)):
    caja(s, v, .11, .11, h, ('Metal', 'd6a52a'))
(x, z), a = OESTE.at(263.1, -6.3)
for r0, r1 in ((.56, .36),):
    ring = Point(x, z).buffer(r0, 4).difference(Point(x, z).buffer(r1, 4))
    lay(muros, CONC, ring, jardin, offset=.2)
    riser(muros, CONC, ring.boundary, lambda u, w: jardin(u, w)-.04, lambda u, w: jardin(u, w)+.2)

# Street lights: slim white poles, arm over the roadway.
for s, v in ((33.4, 6.3), (74.3, 6.2), (180.9, 5.75), (215.6, 6.05), (236, 5.95), (284.6, 6.2), (334.9, 6.2), (388.2, 6.2), (15.1, -15.9), (52.5, S(52)-.75), (120.2, S(120)-.8), (165.7, S(165)-.9), (213.9, S(214)-.8), (257.6, S(257)-.7), (361.7, S(362)-.7)):
    (x, z), a = OESTE.at(s, v)
    side = (-a[0], -a[1]) if v > 0 else a
    kit.light_pole(postes, x, z, acera(x, z)-.02, side, height=9)
    scene.counts['luminarias'] += 1
# North-west corner of Calle 49B: tall pole with a lamp, and two bare ones behind it along the side street.
(x, z), a = OESTE.at(308.4, 8.7)
kit.light_pole(postes, x, z, acera(x, z)-.02, (-a[1], a[0]), height=9.5)
for s, v, h in ((308.15, 12, 9), (308.3, 15.5, 9)):
    p = P(s, v)
    postes.post(('Concrete', 'a39a8c'), p, p, acera(*p)-.05, acera(*p)+h, .12, .07, 7)
    scene.counts['postes'] += 1
# Price pylon of the filling station, blank: red, green and dark bands.
for low, high, color in ((0, .35, '8d9192'), (.35, 1.15, 'b5303a'), (1.15, 4.9, '33383d'), (4.9, 5.8, '2f7d5c'), (5.8, 7.5, 'b5303a')):
    caja(485.9, 13.5, 1.9, .34, high-low, ('Metal', color), lift=low-(0 if low else .05))
(x, z), a = OESTE.at(435.3, -5.4)                                        # black lamp with two globes, 2015
h = jardin(x, z)
postes.tube(BLACK, [(x, z, h-.05), (x, z, h+4.3)], .05, 6)
for k, top in ((-1, 4.35), (1, 3.7)):
    p = shift((x, z), a, .42*k)
    postes.tube(BLACK, [(x, z, h+top-.3), (*p, h+top)], .025, 4)
    flora.lobe(postes, ('Concrete', 'e6e3d6'), rng, (*p, h+top-.24), .15, .13, .16, 7, ((-.45, .86), (.45, .86)), .01)
    postes.post(BLACK, p, p, h+top-.2, h+top+.06, .27, .05, 8)
for s, v, reach in ((20.9, -2.2, 2.6), (8.2, -19.6, 3.4), (298.6, 8.4, 4), (311.3, 5.6, 4), (298.8, -16.2, 4), (487.9, 9.4, .7)):
    (x, z), a = OESTE.at(s, v)
    d = (a[1], -a[0]) if s == 298.6 else a if v < -2 else (-a[0], -a[1])
    kit.traffic_signal(postes, x, z, (jardin if median.contains(Point(x, z)) else acera)(x, z)-.02, d, reach=reach)
    scene.counts['semáforos'] += 1
SIGNS = [(14.6, -6.1, 'square', 2.5, 'dfe0dc', -1), (7.9, 4.7, 'square', 2.7, '3c4043', -1), (310.7, -18.2, 'round', 2.5, 'd9d9d4', 1), (311, -17.2, 'square', 2.8, 'a9adad', 1), (311.3, -16.5, 'round', 2.8, 'd9d9d4', 1), (316.4, -13.4, 'square', 2.5, 'dfe0dc', 1), (327, 6.4, 'round', 2.4, 'dfe0dc', 1),
         (448.6, K(448)+.5, 'square', 2.4, 'aeb3b3', -1), (478.2, -8.8, 'square', 1.9, 'e3e3de', -1)]
for s, v, shape, height, color, way in SIGNS:
    (x, z), a = OESTE.at(s, v)
    kit.sign_post(muebles, x, z, (jardin if median.contains(Point(x, z)) else acera)(x, z), (a[0]*way, a[1]*way), color, shape, height)
    scene.counts['señales'] += 1
for s, v in ((18.9, -16.4), (173.6, S(174)-1.1), (285.4, S(285)-1), (309.9, 8.9)):
    (x, z), a = OESTE.at(s, v)
    kit.bin(muebles, x, z, acera(x, z), a)
# Utility poles, each in a photo. Wires only between poles seen with their wires.
tips = []
for s, v, height in ((297.1, S(297)-1.6, 9.5), (204.9, S(204)-2.6, 9.5), (403.6, S(403)-1, 10), (414.6, S(414)-1, 10.5), (456.6, 6.1, 10.5), (430.4, S(430)-1, 10)):
    (x, z), a = OESTE.at(s, v)
    kit.utility_pole(postes, x, z, acera(x, z)-.05, height, a)
    tips.append((x, z, acera(x, z)+height))
    scene.counts['postes'] += 1
cables = scene.part('Mobiliario', 'Near Cables')
for s, v in ((480.5, -2.7), (480.5, -4.6), (480.5, -6.6), (480.5, -8.5)):   # thin posts on the last path
    (x, z), a = OESTE.at(s, v)
    kit.steel_bollard(acero, x, z, calle(x, z)+.02, a)
for p, q in ((tips[2], tips[3]), (tips[3], tips[5])):
    for d, drop in ((-.7, .55), (0, .5), (.7, .55), (0, 2.1), (.1, 2.5)):
        a = OESTE.at(414)[1]
        kit.wires(cables, [(p[0]-a[1]*d, p[1]+a[0]*d, p[2]-drop), (q[0]-a[1]*d, q[1]+a[0]*d, q[2]-drop)], .35)

if __name__ == '__main__':
    scene.build('Avenida Argentina from Calle Arturo D. Motta to Avenida Manuel Espinosa Batista: two carriageways, median, walks and planting. '
                'Centre lines and outlines are mapped. Floors, trees and furniture of the east 400 m are placed from 2024 panoramas; the rest follows photos of 2015.', 135000, 5000, 9)
