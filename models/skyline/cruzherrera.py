# SPDX-License-Identifier: GPL-3.0-or-later
"""Obarrio · Calle José de la Cruz Herrera, from 130 m south of Calle 50 north to Avenida Samuel Lewis.

Mapped (OpenStreetMap): centre lines, side streets, service ways, building outlines.
Measured on open street panoramas of 2024: kerbs, lanes, width changes, covers, walks, beds, lawns, poles, trunks, walls,
fences and posts. The 24 cameras were set together from lane lines, shared marks and mapped building corners. Places hold
to about 1 to 2.5 m along the street and 0.5 m across it near a camera, less far from one.
Estimated: every height, crown and planting size, the floor hidden by parked cars, and courts more than 12 m from the street.
Poles, lights, wires, signs, posts, trees and covers stand only where a photo shows them. Signs and boards are blank.
The crossing with Calle 50 belongs to the scene callecincuenta and the corner of Samuel Lewis to samuellewis: this floor meets theirs.

Station s runs north-west along both mapped ways in series, 0 at the south end, 137 at Calle 50. v is the offset, right (north-east) positive.
"""
from bisect import bisect_right
from functools import cache
from math import atan2, ceil, cos, hypot, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, MultiPoint, Point, Polygon, get_parts, prepare, voronoi_polygons  # noqa: E402
from shapely.ops import substring  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, polygons, shift, smooth  # noqa: E402
from street_section import merge  # noqa: E402

scene = Scene(__file__, 1604)
rng = scene.rng


class Axis:
    """Street axis with continuous normals, so offsets never fold or gap at a bend."""
    def __init__(self, pts):
        self.line, self.frame, self.pts = LineString(pts), Frame(LineString(pts)), pts
        turns = [atan2(d[1], d[0]) for _, _, d, _ in self.frame.segments]
        self.turns = [turns[0], *[(a+b)/2 for a, b in zip(turns, turns[1:])], turns[-1]]
        self.marks = [*self.frame.starts, self.frame.length]

    def at(self, s, v=0):
        i = min(len(self.marks)-2, max(0, bisect_right(self.marks, s)-1))
        t = (s-self.marks[i])/(self.marks[i+1]-self.marks[i])
        p, q = self.pts[i:i+2]
        k = min(1, max(0, t))
        angle = self.turns[i]*(1-k)+self.turns[i+1]*k
        a = cos(angle), sin(angle)
        return shift((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t), a, 0, v), a


SUR_, NORTE_ = [LineString(scene.data[k]['points']) for k in ('w368474378', 'w38023863')]
VIA = Axis([*substring(SUR_, 200, SUR_.length).coords, *list(NORTE_.coords)[1:]])
INICIO, FIN = 0, 490.45


def P(s, v):
    return VIA.at(s, v)[0]


@cache
def sv(x, z):
    """Station and offset of a map point."""
    s = VIA.line.project(Point(x, z))
    for _ in range(3):
        p, a = VIA.at(s)
        s += (x-p[0])*a[0]+(z-p[1])*a[1]
    p, a = VIA.at(s)
    return s, (z-p[1])*a[0]-(x-p[0])*a[1]


class Linea:
    """Offset that changes along the avenue, read at (station, offset) pairs."""
    def __init__(self, *pairs):
        self.pairs = pairs

    def __call__(self, s):
        p = self.pairs
        if s <= p[0][0]:
            return p[0][1]
        for (a, u), (b, w) in zip(p, p[1:]):
            if s <= b:
                return u+(w-u)*(s-a)/(b-a)
        return p[-1][1]

    def mas(self, d):
        return Linea(*[(s, v+d) for s, v in self.pairs])


def corte(a, b, s0, s1, step=5):
    """Strip between two offsets, each a number or a Linea."""
    n = max(1, ceil((s1-s0)/step))
    marks = {m for f in (a, b) if isinstance(f, Linea) for m, _ in f.pairs} | set(VIA.marks)
    stops = sorted({s0+(s1-s0)*i/n for i in range(n+1)} | {m for m in marks if s0 < m < s1})
    side = [[P(s, f(s) if callable(f) else f) for s in stops] for f in (a, b)]
    return Polygon([*side[0], *reversed(side[1])]).buffer(0)


def poly(*pairs):
    """Polygon from (s, v) corners, with points added on long sides so it follows the bend."""
    ring = []
    for (s, v), (t, w) in zip(pairs, [*pairs[1:], pairs[0]]):
        n = max(1, ceil(abs(t-s)/6))
        ring += [P(s+(t-s)*i/n, v+(w-v)*i/n) for i in range(n)]
    return Polygon(ring).buffer(0)


def ground_(code, kind='plain'):
    return 'Ground', code, kind


# Floors of the two neighbouring scenes: their edges toward this street, in map metres, closed on their own side.
VECINOS = [Polygon([(-60.51, -1294), (-55, -1297.24), (-53.78, -1297.98), (-49.04, -1290), (-48.24, -1288.55), (-46.44, -1282.79), (-45, -1283.19), (-44.93, -1283.07), (-42.56, -1284.47), (-42.43, -1284.05), (-40.57, -1284.63), (-40.47, -1284.67),
                    (-37.75, -1285.52), (-36.99, -1285.75), (-34.59, -1286.51), (-35.3, -1288.75), (-39.99, -1303.76), (-39.98, -1304.64), (-40.04, -1305.01), (-40, -1310.04), (-39, -1311), (-38.02, -1311.61), (-25, -1322), (-62.23, -1358.06), (-68.67, -1353.8), (-72.78, -1351.28), (-76.89, -1348.68), (-75.43, -1346.37),
                    (-79.9, -1343.71), (-78.89, -1342.01), (-80, -1341.35), (-86.04, -1337.81), (-92, -1334), (-72, -1300)]),
           Polygon([(-262.74, -1628.23), (-261.13, -1625.7), (-254.25, -1630.07), (-250.83, -1625.14), (-243.16, -1629.9), (-241.27, -1631.03), (-244.57, -1636.05), (-230.71, -1644.32), (-226.39, -1647.25), (-250, -1665), (-280, -1645)])]
vecinos = merge(*VECINOS).difference(poly((89.45, 2.8), (94.7, 4.03), (91, 3.98), (89.2, 3.78))).difference(poly((97.1, -4.75), (99.3, -4.75), (99.3, -4.55), (97.1, -4.55)))       # the neighbour leaves this wedge open

# Section: kerbs. The worn concrete shoulders of the north part lie at roadway level ------------------------------------------
L = Linea((0, -2.7), (10, -2.75), (25, -3.1), (45, -3.35), (60, -3.7), (72, -4), (80, -4.1), (84, -4.3), (91, -4.6), (92, -4.6), (159, -3.5), (161.45, -3.5), (163.6, -5.2), (166.5, -7.3), (188, -7.4), (192.6, -7.6), (200, -7.8), (201, -6.8), (202.2, -6.2), (204, -6), (238, -6.3),
          (240, -6.1), (252, -5.8), (270, -5.8), (275, -5.9), (287.6, -5.7), (288.6, -9.3), (301.8, -9.3), (302.6, -6.8), (315, -6.95), (319.4, -7), (331, -5.5), (335, -5.5), (336.1, -5.9), (336.8, -6.8), (337.2, -8.2), (350, -8), (370, -7.7), (376, -8), (406.2, -8), (407.2, -5.4), (408.6, -4.8), (420, -4.8),
          (446.4, -5.1), (447.9, -5.4), (448.7, -6.5), (452.7, -6.5), (453.1, -5.6), (454.2, -5.15), (480.6, -5.2), (482, -3.8), (490.5, -3.5))
R = Linea((0, 6.4), (45, 6.3), (50, 6), (65, 5.7), (76, 5.7), (89.3, 3.85), (95, 4.1), (160.9, 1.5), (169.5, 1.7), (200, 1.6), (228, 1.3), (232, 2.2), (250, 2.3), (277, 2.4), (283, 2.2), (286, 1.6), (302, 1.6), (304, 2), (312, 1.7), (333, 1.5), (354, 1.4),
          (363, 1.8), (400, 2), (421, 2.4), (440, 2.8), (460, 3.5), (470, 4.2), (483, 4.4), (490.45, 3.4))
IZQ = Linea((0, -1.9), (20, -2.2), (40, -2.6), (60, -3), (80, -3.4), (91, -3.7), (161, -4.3), (165, -4.8), (180, -5.1), (200, -5.3), (220, -5.5), (240, -5.5), (260, -5.4), (300, -5.2), (320, -5), (340, -4.8), (360, -4.7), (380, -4.5), (400, -4.3), (420, -4), (440, -3.6), (460, -3.1), (480, -2.65), (490, -2.3))
MEDIO = Linea((0, .9), (20, .4), (40, 0), (60, -.3), (80, -.57), (91, -.62), (161, -1.35), (180, -1.85), (200, -2.2), (240, -2.3), (260, -2.2), (300, -2.1), (340, -1.95), (360, -1.8), (380, -1.5), (400, -1.2), (420, -.9), (440, -.55), (460, -.2), (480, .25), (490, .55))
TERCERA = Linea((0, 3.95), (20, 3.65), (40, 3.2), (60, 2.8), (80, 2.7), (90, 2.8))
DER = Linea((161, 1.3), (180, 1.25), (200, .8), (220, .75), (300, .75), (320, .8), (340, .9), (360, 1.15), (380, 1.45), (400, 1.7), (420, 2), (440, 2.4), (460, 3), (480, 3.15), (490, 3.1))
# Avenida 3 A Sur and Avenida Ricardo Arango. The photos show it about 3 m north of the mapped line; it bends back to the map at 24 m.
BOCAS = {
    '3 A Sur': [(315, 0), (315, -7), (320, -7.1), (321.8, -8.6), (322.7, -13), (320.3, -24), (327.3, -24), (330.5, -13), (330.3, -8.4), (331.4, -6.3), (334, -5.5), (334, 0)],
    'Arango': [(311, 0), (311, 1.7), (316.4, 2.3), (319.1, 4.3), (320.5, 7), (319.6, 11), (318, 15), (319.2, 24), (326.2, 24), (327.3, 15), (328.4, 9), (328.9, 4.8), (330.8, 2.5), (334, 1.5), (334, 0)]}


def curva(pts, rounds=2):
    """Round the corners of a measured line. Both ends stay."""
    for _ in range(rounds):
        pts = [pts[0], *[(a[0]*(1-f)+b[0]*f, a[1]*(1-f)+b[1]*f) for a, b in zip(pts, pts[1:]) for f in (.25, .75)], pts[-1]]
    return pts


def redondo(pts):
    """Turn the measured corner points into curves. The far ends stay."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        if abs(b[1]) >= 20 or b[1] == 0:
            out.append(b)
            continue
        k = [min(.45, 2.5/max(.1, hypot(b[0]-q[0], b[1]-q[1]))) for q in (a, c)]
        p, q = [(b[0]+(e[0]-b[0])*f, b[1]+(e[1]-b[1])*f) for e, f in zip((a, c), k)]
        out += [tuple(p[i]*(1-u)**2+2*b[i]*u*(1-u)+q[i]*u*u for i in (0, 1)) for u in (0, .25, .5, .75, 1)]
    return [*out, pts[-1]]


bocas = {k: poly(*redondo(pts)) for k, pts in BOCAS.items()}
solid = scene.buildings
muros_ = solid.buffer(-.05, join_style='mitre')
free = scene.frame.difference(merge(muros_, vecinos))
trunk = merge(corte(L, R, INICIO, 95), corte(L, R, 160.5, 491))
mouths = merge(*bocas.values())
open_ = merge(trunk, mouths)
arcs = merge(*[g for g in polygons(open_.buffer(1.8, 6).buffer(-1.8, 6).difference(open_)) if g.distance(mouths.boundary) < .1 and g.area < 6])
road = merge(open_, arcs).intersection(free)
road = merge(*[g for g in polygons(road) if g.area > 5])

# Depth of the floor on both sides, as far as photos reach or to the building outlines.
FONDO_I = [(0, 72, -13.5), (72, 109, -18), (159, 198.2, -12.5), (198, 239, -8), (238.6, 251.2, -14), (251, 276.2, -13.3), (276, 289.4, -16), (289, 314.4, -13), (314, 324, -16), (328, 338.8, -15), (338.5, 376.9, -15), (376.8, 411, -9), (411, 421.2, -11),
           (421, 490.4, -8.4), (490.3, 496.3, -8.4)]
FONDO_D = [(0, 95.6, 15.6), (95, 113, 16.05), (163, 199.5, 15.6), (199, 239.4, 12.8), (239, 300, 11.5), (300, 319, 13), (328, 353.9, 9.3), (353.7, 363.1, 16), (363, 414.6, 9.3), (414.4, 421.9, 9), (421.6, 461.2, 6.1), (461, 469.5, 13.5), (469, 490.4, 17.2), (490.3, 496.4, 17.2)]
returns = merge(*[g.buffer(2.2, join_style='mitre') for g in bocas.values()]).intersection(corte(-24, 24, 300, 345))
zone = merge(*[corte(0, v, a, b) for a, b, v in FONDO_I+FONDO_D], returns)
walk = zone.intersection(free).difference(road)
walk = walk.buffer(-.2, join_style='mitre').buffer(.2, join_style='mitre')
walk = merge(*[g for g in polygons(walk) if g.area > 3 and g.distance(road) < .1]).difference(merge(road, solid, vecinos))

# Heights ---------------------------------------------------------------------------------------------------
# Places where the floor comes down to the roadway: side, stations.
BAJADAS = [(-1, 45.6, 70.5), (-1, 85.6, 107), (-1, 193, 198.5), (-1, 239.8, 324), (-1, 338.5, 409), (-1, 422, 425.4), (-1, 449, 452.4),
           (1, 0, 25), (1, 162, 234.6), (1, 243.4, 250.4), (1, 267.1, 302), (1, 354.6, 362.2), (1, 423.6, 429.4), (1, 433, 448), (1, 464.6, 473.6)]
RIBBON = .32+.015*7
rim = {k: LineString([P(*q) for q in pts if abs(q[1]) == 24][:2]) for k, pts in BOCAS.items()}
rim['sur'], rim['norte'] = LineString([P(0, -3), P(0, 7)]), LineString([(-250.83, -1625.14), (-243.16, -1629.9), (-241.27, -1631.03)])
rims = merge(*[g.buffer(.01) for g in rim.values()])
# Service ways leave through the courts: their ends come down to the plain service road.
salidas = merge(LineString([P(282, -16), P(288, -16)]), LineString([P(357.8, 16), P(363, 16)])).buffer(.01)
LOMA = Linea((338, 0), (341, .9), (351, 1), (353.2, .1), (354.2, 0), (362.8, 0), (363.8, .1), (366, .95), (400, .95), (413, .8), (415.4, 0))    # lawn that climbs to the blue wall


@cache
def calle(x, z):
    """Roadway. It comes down to the plain street at every open end."""
    y = ROAD-(ROAD-RIBBON-.03)*(1-smooth(rims.distance(Point(x, z))/5))
    return scene.ground(x, z)+y


@cache
def acera(x, z):
    s, v = sv(x, z)
    y = WALK
    for k, a, b in BAJADAS:
        if a-1.3 < s < b+1.3:
            d = v-R(s) if k > 0 else L(s)-v
            if -1 < d < 3:
                y = min(y, WALK-(WALK-ROAD-.025)*smooth((min(s-a, b-s)+1.1)/1.1)*(1-smooth((d-.5)/2.3)))
    d = salidas.distance(Point(x, z))
    if d < 5:
        y = min(y, WALK-(WALK-.44)*(1-smooth(d/5)))
    if v > 6.3 and 338 < s < 416:
        y += LOMA(s)*smooth((v-6.3)/2.3)
    return scene.ground(x, z)+y


scene.road_y, scene.walk_y = calle, acera
drop_zone = merge(*[corte(R.mas(-.1), R.mas(3.1), a-1.4, b+1.4) if k > 0 else corte(L.mas(.1), L.mas(-3.1), a-1.4, b+1.4) for k, a, b in BAJADAS], salidas.buffer(5))
loma = corte(6.2, 9.4, 337.8, 416)
scene.detail = merge(drop_zone, loma, rims.buffer(5.2)).intersection(merge(road, walk).buffer(.5))
prepare(scene.detail)

# Finishes ----------------------------------------------------------------------------------------------------
TAR, OLD, PATCH, LITTER = [ground_(c, 'asphalt') for c in ('4b4c4f', '5d5d5f', '434447', '75695d')]
GREY, DARK, CLEAN = [ground_(c, 'broom') for c in ('8b8780', '7a7771', '98948b')]
WORN, PALE, COURT = [ground_(c, 'asphalt') for c in ('8b867d', '9b9386', '948f85')]
# Old seamless surfaces: worn shoulders, patched drives and crumbling edges.
VIEJO, CLARO, SUCIO, ROTO, GASTADO, ACEITE = [ground_(c, 'asphalt') for c in ('827f78', '8f8b83', '6c6a65', '63615c', '79766f', '5a564f')]
LOSA = ground_('958c7f', 'asphalt')                                                     # concrete slabs of the old carriageway
PLATE, GRISES, FLAG, VERDOSO = ground_('aaa393', 'slab'), ground_('8d8b86', 'slab'), ground_('aa9f8b', 'slab'), ground_('59664f', 'asphalt')
BANDA, BANDA2, ROJIZA = ground_('a39e93', 'asphalt'), ground_('939086', 'asphalt'), ground_('8c7466', 'broom')
LAWN, DRY, THIN = [ground_(c, 'grass') for c in ('506b31', '5f6d3a', '676544')]
SOIL, EARTH = [ground_(c, 'soil') for c in ('5f4e3b', '5b4e42')]
KERB, YELLOW, WHITE, BLUE, GASTADA = [ground_(c) for c in ('a19b8f', 'b38d3f', 'd6d4cb', '44618f', 'aaa79e')]
STONE, CRACK, JOINT, GRATE, IRON, COVER = ground_('5d574e', 'asphalt'), ground_('57534c'), ground_('6f6b63'), ground_('57534d', 'grate'), ground_('565452', 'grate'), ground_('a39e92', 'broom')
HERRUMBRE, PLANCHA, SOMBRA = ground_('6f5b4c', 'grate'), ground_('52473f', 'asphalt'), ground_('4a453e', 'asphalt')
CELESTE, NUEVA, TAPA = ground_('3a86c2'), ground_('c3c0b7', 'asphalt'), ground_('464543', 'asphalt')        # bright azure bay, new slab and its dark cover at s 81-89
BARRO, LAVADO = ground_('6f6456', 'asphalt'), ground_('867f75', 'asphalt')                          # dirt washed over the edge of the road, worn slabs
LOSETA, ROSADA, HOJAS, ACANALADA = ground_('aba393', 'block'), ground_('968679', 'asphalt'), ground_('6f5c45', 'soil'), ground_('9c8f74', 'grate')
NEGRO, GRIS, ACERO, AMARILLO = ('Metal', '202224'), ('Metal', '8f9496'), ('Metal', 'b4b9ba'), ('Metal', 'd0a02c')
CONC, CAL, CREMA, OSCURO, AZUL = [('Concrete', c) for c in ('a29c8f', 'd5d1c6', 'e2d2b6', '55504a', '8a9cba')]
AMAR, NARANJA = ('Concrete', 'c0933a'), ('Concrete', 'c4872a')


def lay(part, color, shape, height, along=VIA.line, offset=0, fine=None):
    scene.sheet(part, color, merge(*[g for g in polygons(shape) if g.area > .006]), height, along, fine, offset)


def pintar(part, shape, layers, base, height, along=VIA.line, offset=0, fine=None):
    """Cover a shape once: each layer takes its share of what the earlier ones left."""
    left = shape
    for color, where in layers:
        lay(part, color, left.intersection(where), height, along, offset, fine)
        left = left.difference(where)
    lay(part, base, left, height, along, offset, fine)


def riser(part, color, edge, low, high):
    edge = edge.simplify(.01)
    scene.riser(part, color, edge.difference(scene.detail), low, high, 1.25)
    scene.riser(part, color, edge.intersection(scene.detail), low, high, .6)                    # short steps where the floor drops


def mancha(s, v, a, b, rough=.2):
    """Ragged patch round a station."""
    n = max(12, int((a+b)*3))
    wave = [(k, rng.uniform(0, tau), rng.uniform(.5, 1)*rough/k**.35) for k in (2, 3, 5)]
    return Polygon([P(s+a*r*cos(t), v+b*r*sin(t)) for t, r in ((tau*i/n, 1+sum(h*sin(k*tau*i/n+f) for k, f, h in wave)+rng.uniform(-.06, .06)) for i in range(n))]).buffer(0)


def rota(s, v, a, b):
    """Worn patch with a broken edge: angular bites and loose bits round it."""
    n = int(9+(a+b)*6)
    ring = [(tau*i/n+rng.uniform(-.1, .1), rng.uniform(.62, 1.12)) for i in range(n)]
    bits = [(rng.uniform(0, tau), rng.uniform(1.02, 1.35), rng.uniform(.06, .2)) for _ in range(int(4+a*3))]
    shapes = [Polygon([P(s+a*q*cos(t), v+b*q*sin(t)) for t, q in ring]).buffer(0)]
    return merge(*shapes, *[Polygon([P(s+a*q*cos(t)+m*rng.uniform(.7, 1.3)*cos(k), v+b*q*sin(t)+m*rng.uniform(.5, 1)*sin(k)) for k in (0, 1.3, 2.6, 3.7, 5)]).buffer(0) for t, q, m in bits])


def ovalo(s, v, a, b, n=20):
    return Polygon([P(s+a*cos(tau*i/n), v+b*sin(tau*i/n)) for i in range(n)])


# Roadway -------------------------------------------------------------------------------------------------------
firme, aceras, bordes, pintura, tapas = (scene.part('Suelo', 'Near '+n) for n in ('Calzada', 'Aceras', 'Bordillos', 'Pintura vial', 'Tapas y rejillas'))
losas = corte(L, R, 0, 96)                                                                 # concrete carriageway south of Calle 50
hombros = merge(corte(IZQ.mas(-.15), -9.4, 161, 190), corte(IZQ.mas(-.15), -7.2, 190, 316), poly((315.9, -5.15), (319.4, -5.2), (321.6, -5.9), (322.8, -7.6), (323.1, -12), (322, -12), (321, -8), (318, -6.8), (315.9, -7.2)), corte(-5, -9.4, 287, 302.4), corte(IZQ.mas(-.2), -8.4, 334, 412), corte(IZQ.mas(-.2), -6, 412, 482),
                corte(DER.mas(.15), 2.6, 161, 199.6), corte(DER.mas(.15), 2.6, 227, 312), corte(DER.mas(.15), 2.6, 336, 440), corte(DER.mas(.15), 5, 464, 488))     # worn concrete strips beside the lanes
parches = [(HOJAS, merge(rota(408, -4.6, 5, .22), rota(416, -4.55, 5, .2), rota(439, -4.55, 3, .15), rota(335, 1.7, 2.6, .3), rota(372, 1.95, 5, .18), rota(396, 2, 6, .18))), (CLARO, poly((244.5, -6.2), (244.4, -4.2), (247, -3.95), (250.2, -4.1), (250.3, -6.2))), (CLARO, poly((220.2, -5.3), (220.2, -3.95), (222, -3.95), (222, -5.3))),
           (ROTO, merge(corte(DER.mas(.2), 5, 464, 487.5), rota(440, -4.3, 3, .5), rota(428, -4.3, 3, .4), rota(450, -5.6, 3, .8)).intersection(hombros)),
           (BARRO, merge(merge(corte(.4, 9, 303, 322), corte(.4, 9, 327, 336)).intersection(walk.buffer(.95)), rota(376, 2, 9, .3), rota(404, 2.1, 7, .3)).difference(rota(308, 1.6, 1.4, .3))), (SOMBRA, merge(rota(293, -4.75, 4.5, .3), rota(302, -4.9, 3, .22), rota(314.1, -6.1, 1.2, .3), rota(284, -4.8, 3, .2))),
           (ROTO, rota(168.5, 2.5, 3, .25)), (LAVADO, merge(rota(290, -7.4, 3, 1.2), rota(298, -8, 2.6, .9), rota(307, -6.1, 3, .5), rota(345, -6.6, 3.2, .9), rota(357, -6.2, 2.6, .7), rota(384, -6.2, 3, 1), rota(397, -7, 2.4, .8), rota(176, -6.4, 3, .7), rota(222, -5.9, 1.6, .3)).intersection(hombros)),
           (SUCIO, merge(rota(218, -6, 3.5, .35), rota(379, -7.3, 3, .6), rota(391, -7.2, 3, .6), rota(404, -6.6, 2.6, .8), rota(342, -7.5, 2.4, .5), rota(364, -6.6, 2.6, .6), rota(183, -6.9, 3, .5), rota(462, -5.1, 4, .4), rota(474, -5, 3, .4)).intersection(hombros))]
pintar(firme, road, parches+[(LOSA, losas), (GASTADO, merge(corte(-5, -9.4, 333, 412), corte(-3, -6, 412, 482)).intersection(hombros)), (VIEJO, hombros)], TAR, calle, fine=scene.detail)
edges = merge(walk, solid, vecinos).buffer(.06)
riser(firme, TAR, road.boundary.difference(edges), lambda x, z: scene.ground(x, z)-.1, calle)
riser(firme, TAR, road.boundary.intersection(vecinos.buffer(.06)), lambda x, z: calle(x, z)-.15, calle)                    # skirt under the seam with the neighbours

# Walks, beds and courts ----------------------------------------------------------------------------------------------
yellow = merge(corte(-2, -8, 0, 45), corte(-2, -8, 72.6, 84.6), corte(1, 5, 235.6, 244), corte(1, 5, 252, 265.7), corte(-4, -9, 238, 240.4))
yellow = yellow.difference(merge(*[corte(-14, 15, s, s+rng.uniform(.12, .5)) for s in (5*i+rng.uniform(0, 4) for i in range(66))]))       # worn paint
ring = walk.difference(walk.buffer(-.16, join_style='mitre')).intersection(road.buffer(.22, join_style='mitre'))
flush = merge(*[corte(R.mas(-.2), R.mas(1), a, b) if k > 0 else corte(L.mas(.2), L.mas(-1), a, b) for k, a, b in BAJADAS])
pintar(bordes, ring, [(YELLOW, yellow.difference(flush)), (ROTO, merge(corte(-4, -8, 441, 448), corte(-4, -6, 454, 482))), (ACEITE, corte(0, 5, 199.6, 227)), (BARRO, merge(corte(1, 7, 303, 320), corte(1, 7, 327, 337))), (WORN, flush), (ground_('6b665d'), corte(4, 7, 26, 92))], KERB, acera, fine=scene.detail)
edge = walk.boundary.intersection(road.buffer(.06))
sucio = merge(corte(0, 5, 199.6, 227), corte(1, 7, 303, 320), corte(1, 7, 327, 337))
for color, part_ in ((YELLOW, edge.intersection(yellow)), (ACEITE, edge.intersection(sucio)), (KERB, edge.difference(merge(yellow, sucio)))):
    riser(bordes, color, part_, lambda x, z: calle(x, z)-.03, acera)
floor = walk.difference(ring)

VERDE = [  # lawns and verges
    corte(L, -4.1, 0, 17.6).difference(corte(-2, -5, 7.2, 11.4)), corte(-6.2, -7.4, 6.2, 17.4), corte(L, Linea((17.6, -4.9), (44, -4.9)), 17.6, 44.6), corte(-6.5, -6.85, 15, 44), corte(R, Linea((27, 8.9), (76, 8.9), (90, 9)), 27, 80), corte(R, 9, 80, 87.5),
    corte(-7.45, -8.6, 166.6, 188.4), poly(*curva([(251.2, 3.3), (252, 2.45), (258, 2.35), (265.7, 2.45), (266.8, 3.4), (266.5, 4.95), (258, 4.95), (250.9, 4.95)], 1)), corte(6.3, 7.1, 250.9, 253.3), corte(5.9, 6.7, 265.6, 267), poly(*curva([(271.9, 4.1), (272.9, 2.9), (276.1, 2.3), (283.4, 2.3), (283.4, 5), (272.2, 5)], 1)),
    poly(*curva([(303.4, 2.2), (312, 2), (316.4, 2.6), (318.5, 4.3), (304.2, 4.3)], 1)), poly((304.8, 5.4), (319, 5.4), (319.2, 6.9), (312, 7), (304.9, 6.6)), poly((316.7, -13.9), (319.9, -13.6), (320.3, -14.6), (316.6, -14.6)),
    poly((330.4, -12.6), (330.3, -8.4), (331.4, -6.3), (334, -5.5), (335, -5.5), (336.1, -5.9), (336.8, -6.9), (336.9, -8.4), (331.6, -8.9)), poly((331, -10.1), (335, -10.1), (335, -15), (329.8, -15)), poly((329.2, 6.6), (328.9, 4.8), (330.8, 2.5), (334, 1.5), (334, 5), (331, 5.2)),
    corte(R, 5.2, 334.8, 353.4), corte(6.2, 8.7, 334.8, 353.4), corte(R, 4.9, 363.4, 414.6), corte(6.2, 8.7, 363.6, 414.6), poly((428.4, 4), (431.6, 4.3), (432.2, 5.6), (428.6, 5.6)),
    corte(6.5, 9.05, 475.2, 490.2), corte(4.6, 5.9, 452.6, 456.6)]
verde = merge(*polygons(merge(*VERDE).intersection(floor)))
patio = merge(corte(R, 12.6, 199.6, 226.6))                                                 # oily bare yard under the big trees
TIERRA = [(EARTH, merge(corte(-3.5, -6.3, 481.4, 496.2), mancha(173, -8, 1.3, .4), mancha(183, -8.1, 1.6, .35), mancha(343, 2.1, 3, .3), mancha(369, 2.4, 3, .2), mancha(386, 2.5, 4, .2), mancha(405, 2.6, 3, .22), mancha(332, 3, 1.3, .7), mancha(308, 2.4, 3, .35)).difference(road)),
          (EARTH, poly((415.2, 6.35), (420.9, 6.35), (420.9, 8.9), (415.2, 8.9))), (THIN, merge(mancha(338, 3, 3, .8), mancha(349, 3.2, 4, .9), mancha(374, 3.4, 5, .8), mancha(394, 3.6, 5, .8), mancha(411, 3.6, 2.6, .8), mancha(313, 3.2, 2.6, .8)).intersection(verde)),
          (DRY, merge(mancha(4, -3.4, 4, .5), mancha(30, -4, 6, .5), mancha(56, 7.6, 6, .8), mancha(345, 3.4, 5, 1), mancha(380, 3.2, 8, .8), mancha(400, 7.8, 6, .8), mancha(178, -8.1, 3, .4), mancha(84, 7.8, 3, .8)).intersection(verde))]
CANTEROS = [  # raised beds: shape, wall height, wall colour, soil
    (poly((236.5, 2.5), (242.7, 2.5), (242.7, 7.5), (236.5, 7.5)), .16, AMAR, SOIL), (poly(*curva([(247, -8), (247.6, -6.9), (249.3, -5.95), (250.9, -6.3), (252.2, -8.4), (252.2, -10.6), (249.6, -11), (247.3, -10.4)], 1)), .17, AMAR, LAWN),
    (poly(*curva([(269.7, -10), (269.6, -7.6), (270.3, -6.1), (271.9, -6.3), (273.4, -8.4), (274.1, -10)], 1)), .17, AMAR, LAWN), (poly(*curva([(316, -9.4), (316.1, -7.7), (317.3, -7.25), (320.3, -7.3), (321.6, -8.7), (322.1, -10.5), (318.4, -10.9)], 1)), .2, AMAR, LAWN), (poly((316.8, -14.7), (319.9, -14.7), (320.1, -15.9), (316.8, -15.9)), 1.1, OSCURO, SOIL), (poly((405.3, 5.9), (407.7, 5.9), (407.7, 7.2), (405.3, 7.2)), .3, CONC, SOMBRA), (poly((45.3, -8.3), (44.5, -8.3), (44.3, -13.3), (45.1, -13.3)), .45, AMAR, SOIL)]
CANTEROS = [(g.intersection(floor), *rest) for g, *rest in CANTEROS]
canteros = merge(*[c[0] for c in CANTEROS])
bandas = merge(*[poly((s, -7.9), (s+.35, -7.9), (s+.35, -10), (s, -10)) for s in (337.8+.7*i for i in range(46))])
LOSAS = [  # paving, first match wins
    (LOSETA, corte(-2, -5, 7.2, 11.4)), (CELESTE, corte(-7.5, -10.5, 80.8, 83.6)), (BLUE, merge(corte(-9.65, -10.75, 286.4, 287.4), poly((312.1, -7), (312.6, -7.06), (312.66, -7.22), (313.4, -7.14), (313.46, -8.14), (312.84, -8.24), (312.76, -8.06), (312.16, -8.1)), corte(-6.05, -6.75, 429.7, 430.7))), (PLATE, merge(corte(-4.1, -6.2, 0, 17.6), corte(-4.9, -6.5, 17.6, 44.6))),
    (OLD, merge(corte(-6.9, -14, 0, 44.6), corte(-10.5, -14, 161, 193))), (SUCIO, merge(corte(-6, -12.6, 193, 199), rota(66, -8.5, 2.4, 1.2), rota(260, -11.6, 3, .8), rota(244, -8, 2.2, 1.6))), (CLEAN, corte(-4, -5.85, 70.7, 74.9)), (SUCIO, merge(rota(50.2, -5.5, .9, .3), rota(56, -4.6, 1.2, .25))), (NUEVA, corte(-4.4, -7.5, 83.5, 89.5)),
    (ROSADA, corte(-3, -7.4, 44.6, 48.6)), (GREY, rota(98.6, -6.9, 1.4, .5)), (CLARO, merge(corte(-3, -14, 44.6, 53.4), corte(-5.5, -14, 239, 246.4))), (COURT, corte(-3, -19, 53.4, 109)), (ROJIZA, corte(-7.4, -7.6, 199, 239)), (GRISES, corte(-6.3, -8, 199, 239)),
    (PALE, corte(-8.6, -10.5, 161, 199)), (WORN, corte(-5.5, -13.4, 252.2, 270.4)), (WORN, corte(-5.5, -16.2, 270, 289.2)), (PLATE, merge(corte(-9.3, -10.4, 288.6, 302.4), corte(-6.8, -8.1, 302.4, 309.5))), (LAVADO, corte(-5, -12, 309.5, 324)), (DARK, merge(corte(-10.4, -13.2, 288.6, 314.5))),
    (BANDA, corte(-7.7, -10.1, 337.4, 370).difference(bandas)), (BANDA2, bandas), (GASTADO, corte(-10, -15.2, 337.4, 377)), (GASTADO, corte(-7.6, -9.1, 369.9, 412)), (GRISES, corte(-5, -7.6, 420, 441.4)), (ROTO, merge(rota(443.5, -6.2, 2, 1), corte(-4, -8.6, 448.4, 453))), (SUCIO, rota(450.5, -7.4, 1.6, .7)), (VIEJO, corte(-4.6, -8.6, 407, 455)), (CLEAN, corte(-5.6, -8.6, 455, 482)),
    (CLEAN, merge(corte(8.9, 10.1, 44, 80), corte(9, 11.5, 80, 94))), (SUCIO, rota(20, 12.5, 6, 2)), (PALE, corte(6, 9.2, 0, 27)), (OLD, corte(6, 16, 0, 80)), (PALE, corte(8, 16, 80, 114)), (CLARO, corte(1, 9, 163, 171)), (PALE, corte(1, 7, 170.9, 199.6)), (OLD, corte(7, 16, 163, 199.6)), (SOMBRA, merge(rota(208, 5, 5, 2.4), rota(217, 7.5, 5, 2.6), rota(222, 4, 3, 1.5)).intersection(patio)), (SUCIO, merge(rota(209, 10, 4, 1.2), rota(222, 8, 2.4, 1))), (ACEITE, patio),
    (PALE, corte(1, 13, 227.5, 251)), (FLAG, corte(7.5, 12, 250, 267)), (WORN, corte(4, 12, 243, 276)), (WORN, corte(1, 4, 266.4, 272.4)), (VERDOSO, corte(5, 10.9, 285, 303)), (VIEJO, corte(1, 5, 283.4, 303.4)), (PLATE, merge(corte(4.2, 5.5, 303, 319), corte(5.3, 6.3, 329, 354))), (CLEAN, corte(5, 13.5, 300, 320)),
    (GRATE, corte(2.5, 2.75, 354.4, 362.9)), (WORN, corte(1, 16.2, 353.6, 363.4)), (CLEAN, corte(4.9, 6.2, 363, 415)), (ROTO, merge(rota(424, 3.6, 5, .6), rota(438, 3.9, 6, .5))), (SUCIO, corte(2, 9.2, 414.6, 441)), (GASTADO, corte(2, 6.2, 441, 449.4)), (VIEJO, corte(2, 6.2, 449, 462)), (WORN, corte(3, 14, 461, 475)), (CLEAN, corte(3, 11, 475, 497)), (COURT, corte(10.3, 17.4, 475, 497))]
paved = floor.difference(merge(canteros, verde, *[g for _, g in TIERRA]))
pintar(aceras, paved, LOSAS, GREY, acera, fine=scene.detail)
garden = scene.part('Suelo', 'Near Jardines')
cesped = lambda x, z: acera(x, z)+.012  # noqa: E731
vivo = merge(*polygons(merge(verde, *[g.intersection(floor) for _, g in TIERRA]).difference(canteros)))
pintar(garden, vivo, TIERRA, LAWN, cesped, fine=scene.detail)
riser(garden, SOIL, vivo.boundary, lambda x, z: acera(x, z)-.04, lambda x, z: cesped(x, z)+.004)                          # no slit between lawn and paving
lay(garden, ground_('8a7f70', 'soil'), merge(vivo.boundary.buffer(.09), canteros.boundary.buffer(.09)).intersection(floor), acera, offset=-.02, fine=scene.detail)     # earth just under every planted edge
outer = walk.boundary.difference(road.buffer(.06))
riser(aceras, KERB, outer.intersection(vecinos.buffer(.06)), lambda x, z: scene.ground(x, z)+.3, acera)                          # skirt under the seam
riser(aceras, KERB, outer.difference(vecinos.buffer(.06)).difference(solid.buffer(.12)), lambda x, z: scene.ground(x, z)-.2, acera)
riser(aceras, KERB, outer.intersection(solid.buffer(.12)), lambda x, z: scene.ground(x, z)-.1, acera)

# Plain underlay for the middle and far levels.
for name, size, drop in (('Mid Base', 5, -.07), ('Base lejana', 20, -.26)):
    under, flat = scene.part('Suelo', name), lambda x, z: scene.ground(x, z)+ROAD
    inner = merge(verde, loma.intersection(verde)).buffer(-.4)
    gris, dip = merge(losas, hombros), corte(5.5, 10, 348, 368)                         # the bank falls to the drive here, too fast for a coarse sheet
    for color, shape, height in ((TAR, road.difference(gris), lambda x, z, d=drop: calle(x, z) if d > -.1 else scene.ground(x, z)+ROAD), (WORN, road.intersection(gris), flat), (GREY, walk.difference(merge(inner, drop_zone, loma, dip)), lambda x, z: scene.ground(x, z)+ROAD+.05), (GREY, walk.intersection(merge(drop_zone, dip)), flat),
                                 (LAWN, inner.difference(merge(drop_zone, loma)), lambda x, z: scene.ground(x, z)+WALK), (LAWN, walk.intersection(loma).difference(merge(drop_zone, dip)), lambda x, z, d=drop: acera(x, z)-.06 if d > -.1 else scene.ground(x, z)+WALK)):
        shape = merge(*[g for g in polygons(shape.simplify(.15 if size < 9 else 1)) if g.area > (2 if size < 9 else 50)])
        scene.sheet(under, color, shape, height, VIA.line, offset=drop, size=size)

# Paint --------------------------------------------------------------------------------------------------------------
def marca(shape, color=WHITE, height=calle, offset=.014):
    lay(pintura, color, shape.intersection(road if height is calle else floor), height, offset=offset, fine=scene.detail)


def raya(f, s0, s1, w=.12, color=WHITE, height=calle):
    f = f if isinstance(f, Linea) else Linea((s0, f))
    marca(corte(f.mas(-w/2), f.mas(w/2), s0, s1), color, height)


def trazos(f, s0, s1, period, first, length=3.3, w=.11, skip=()):
    s = first-ceil((first-s0)/period)*period
    while s < s1:
        if s >= s0 and s+length <= s1+.5 and not any(a < s+1 < b for a, b in skip):
            raya(f, s, s+length, w)
        s += period


def gastada(f, s0, s1):
    """Edge line worn through: runs of uneven length with short breaks and frayed bits."""
    while s0 < s1:
        s = s0+rng.uniform(.9, 4.5)
        raya(f, s0, min(s, s1))
        if rng.random() < .5:
            marca(mancha(s+.12, f(s), .1, .03, .5))
        s0 = s+rng.uniform(.06, .22)


raya(IZQ, 0, 92), raya(IZQ, 162, 236), raya(IZQ, 253, 319), raya(IZQ, 333.5, 490.3), raya(DER, 171, 246), gastada(DER, 246, 311), raya(DER, 334, 354), raya(DER, 363.4, 421), raya(DER, 430, 463), raya(DER, 475, 490.3), raya(5.4, 4, 6.3, .1, GASTADA), raya(TERCERA.mas(.5), 5, 7.4, .1, GASTADA), raya(MEDIO.mas(.35), 6, 9, .1, GASTADA), [raya(2.1+.1*(i % 2), 201.4+1.5*i, 201.9+1.5*i, .13, ground_('8a7640'), acera) for i in range(4)]
trazos(MEDIO, 0, 66, 7.9, 4.8, 3.2, .13), trazos(TERCERA, 0, 76, 7.9, 36.7, 3.2, .13), trazos(MEDIO, 66, 90.2, 7.9, 69, 3.2, .13)
trazos(MEDIO, 162, 312, 8.26, 207.8, 3.2), trazos(MEDIO, 334, 490, 7.9, 340, 3.2)


def linea(pts, w=.13, color=WHITE, height=calle):
    marca(LineString([P(*q) for q in pts]).buffer(w/2, cap_style='flat', join_style='mitre'), color, height)


linea(curva([(311, .78), (316.6, 1.5), (320, 3.8), (321.6, 6.5), (320.5, 11), (318.9, 15)])), linea(curva([(334, .9), (329.8, 2), (328.2, 5), (327.7, 9)])), linea(curva([(319, -5), (322.4, -5.9), (323.7, -8.5), (323.8, -13)])), linea(curva([(333.5, -4.8), (330.6, -6), (329.7, -8), (329.7, -13)]))
for a, b in (((328, -5), (328, -8)), ((326, .8), (326, 4)), ((324.5, 8), (324.5, 9.5)), ((324, .4), (324, 4)), ((326.5, -13), (326.5, -16))):
    linea([a, b], .12)


def cordon(pts, color=YELLOW, h=.14, w=.2):
    line = LineString([P(*q) for q in pts]).buffer(w/2, cap_style='flat').intersection(floor)
    lay(bordes, color, line, acera, offset=h)
    riser(bordes, color, line.boundary, lambda x, z: acera(x, z)-.03, lambda x, z: acera(x, z)+h)


def bahias(s0, s1, step, v0, v1, lean=0, color=YELLOW, w=.12):
    """Row of bay lines across a court."""
    for i in range(int((s1-s0)/step+1e-6)+1):
        linea([(s0+step*i, v0), (s0+step*i+lean, v1)], w, color, acera)


bahias(55, 73.5, 2.3, -7.2, -12.4, 0, WHITE), bahias(92.6, 106, 2.3, -7.7, -12, 0, WHITE), bahias(46, 76, 2.5, 11, 15.4, 1.6), bahias(81, 94, 2.5, 13.4, 15.6), bahias(11, 41, 2.5, 10.5, 15.2, 0, WHITE), bahias(253.4, 268, 2.6, -11.2, -12.8), bahias(286.1, 301, 2.48, 5.1, 10.4, .3)
bahias(291, 312, 2.6, -10.6, -12.9), bahias(349.2, 375, 2.75, -10.2, -14, .8), bahias(478, 495, 2.5, 11.6, 16.6)
linea([(161.5, 9.2), (161.2, 15)], .12, YELLOW, acera), linea([(169.8, 7.3), (176, 13.5)], .12, YELLOW, acera), linea([(163, -12.1), (192.6, -12.1)], .12, YELLOW, acera), linea([(203, 4), (207.6, 10.6)], .14, GASTADA, acera), linea([(203, 10.6), (207.6, 4)], .14, GASTADA, acera)
for s in (239.3, 240.3, 241.3, 242.3, 243.3):
    linea([(s, -8.2), (s, -9.7)], .4, GASTADA, acera)
cordon([(44.6, -3.4), (45.3, -4.4), (45.3, -5.6)]), cordon([(74.3, -10.5), (74.6, -8.8), (75, -8.4)]), cordon([(51.35, -13.3), (51.3, -7.2), (53.1, -7.6)], h=.22), cordon([(93.9, -5.72), (95.2, -5.75), (96.4, -5.9), (97.3, -6.15)], ground_('827d74', 'asphalt'), .1, .17), cordon([(4.7, 7.9), (5.4, 7.2), (6.2, 6.7), (6.85, 6.7), (6.6, 7.9)], h=.16), *[cordon([(s, 11), (s+1.7, 11)], w=.18) for s in (46.4+2.5*i for i in range(12))], cordon([(80, 11.6), (94, 11.6)], w=.2)
*[cordon([(s+.2*k, -12.8), (s+.2*k+.2, -12.8)], ground_('2f2f2f') if k % 2 else YELLOW, .13, .16) for s in (253.7+2.6*i for i in range(5)) for k in range(9)], *[cordon(q, w=.18) for q in ([(272.2, 5), (271.9, 4.1), (272.9, 2.95), (276.1, 2.45), (281, 2.4)], [(251, 5), (251.1, 3.5), (251.95, 2.5)], [(265.5, 2.46), (266.1, 2.66), (266.8, 3.4), (266.6, 5)], [(250.9, 7.1), (250.9, 6.3), (253.3, 6.3)], [(265.6, 6.7), (265.6, 5.9), (267, 5.9)])], cordon([(285.6, 10.9), (302, 10.9)]), cordon([(316.6, -14.6), (316.7, -13.9), (319.9, -13.6), (320.3, -14.7)], w=.18), cordon([(428.4, 5.5), (428.3, 4), (431.6, 4.2), (432.6, 5.1), (433, 6)], CAL_ := ground_('cfcabc'), .1, .16), cordon([(415.4, 6.25), (421, 6.25), (421, 8.9)], CAL_, .16), *[cordon([(s, -14.1+.03*(s-338)), (s+1.8, -14.05+.03*(s-338))], w=.18) for s in (349.7+2.75*i for i in range(9))], cordon([(475, 7.3), (474.5, 8), (474.6, 12.6)]), cordon([(482.2, 9.2), (496, 9.2)], CAL_, w=.2)
for pts in ([(0, -4.15), (17.6, -4.15)], [(17.6, -4.92), (44.4, -4.92)], [(27, 8.95), (80, 8.95)], [(166.8, -8.65), (188.2, -8.65)], [(251, 5), (266.3, 5)], [(331, -9.9), (335.6, -9.9)], [(304.4, 4.34), (318, 4.34)], [(304.9, 5.36), (318.8, 5.36)], [(334.8, 5.25), (353.5, 5.25)], [(363.5, 4.95), (414.4, 4.95)]):
    cordon(pts, KERB, .05, .12)

# Covers ---------------------------------------------------------------------------------------------------------------
def chapa(s, v, a, b, color, height=acera, lift=.016, frame=0):
    """Flat cover, a by b metres. frame draws the white paint round it."""
    box_ = lambda e: poly((s-a/2-e, v-b/2-e), (s+a/2+e, v-b/2-e), (s+a/2+e, v+b/2+e), (s-a/2-e, v+b/2+e))  # noqa: E731
    if frame:
        lay(pintura, WHITE, box_(frame).difference(box_(0)), height, offset=.02)
    lay(tapas, color, box_(0), height, offset=lift)


def redonda(s, v, r, height=acera, pad=0):
    (x, z), a = VIA.at(s, v)
    if pad:
        chapa(s, v, pad, pad, COVER, height, .02)
    kit.manhole(tapas, x, z, height(x, z)+.012+(.02 if pad else 0), a, r)


chapa(.3, -3.5, .8, .6, COVER, cesped, .03), chapa(2.7, -5.7, 1.7, 1.2, HERRUMBRE), redonda(4.3, 1, .38, calle), redonda(44.1, 1, .36, calle), marca(ovalo(44.1, 1, .56, .56).difference(ovalo(44.1, 1, .42, .42)), GASTADA), chapa(49.2, -4.4, .7, .7, PLANCHA), chapa(50.6, -4.55, .6, 1.1, PLANCHA), chapa(66.5, -7.8, .7, .5, IRON), chapa(76.3, -6, .9, .8, PLANCHA), redonda(76.5, -2, .36, calle), redonda(77.8, -2, .36, calle)
chapa(73.85, -4.55, 4.3, .7, GRATE, lift=.016), chapa(80.25, -4.7, 8.3, .7, ACANALADA), chapa(87.7, -6.1, 1.3, .9, TAPA, lift=.016), chapa(221.1, -4.6, 1.1, .7, IRON, calle), chapa(250.5, 5.6, .9, .8, COVER), chapa(252.5, 3.05, .8, .6, YELLOW, cesped, .03), chapa(252.5, 3.05, .58, .4, PLANCHA, cesped, .04), chapa(248.7, -4.5, 1, .8, PLANCHA, calle)
chapa(268.4, -8.5, 1.5, 1.3, ROTO), chapa(296, 2.4, .9, .6, IRON), chapa(318.3, 6.2, .7, .6, HERRUMBRE), chapa(317.6, 7.6, .8, .7, COVER), chapa(318.5, -9, .9, .7, COVER, lift=.15), chapa(329.9, 2.5, 1.1, .6, GRATE, calle), chapa(360.9, -7, .7, .8, PLANCHA, calle), redonda(478, .4, .34, calle), redonda(182.2, 2.05, .33)


def grieta(s, v, run, side, height=calle, w=.018):
    """Crack: a broken line run metres along the street that wanders side metres across it."""
    n, drift, pts = max(6, int(hypot(run, side)/.3)), 0, []
    for i in range(n+1):
        drift = .8*drift+rng.uniform(-.09, .09)
        k = (run/hypot(run, side), side/hypot(run, side))
        pts.append(P(s+run*i/n-k[1]*drift+rng.uniform(-.03, .03), v+side*i/n+k[0]*drift+rng.uniform(-.03, .03)))
    shape = LineString(pts).buffer(w/2, cap_style='flat', join_style='mitre').intersection(road if height is calle else paved)
    lay(tapas, CRACK, shape, height, offset=.009 if height is calle else .016, fine=scene.detail)


def cuarteado(s0, s1, v0, v1, cell, keep=.8):
    """Net of cracks round uneven cells, as in broken concrete."""
    na, nb = round((s1-s0)/cell), round((v1-v0)/cell)
    pts = [Point(P(s0+(i+rng.uniform(.05, .95))*cell, v0+(j+rng.uniform(.05, .95))*cell)) for i in range(na) for j in range(nb)]
    edges = sorted({tuple(sorted(((round(a, 3), round(b, 3)), (round(c, 3), round(d, 3))))) for g in get_parts(voronoi_polygons(MultiPoint(pts), only_edges=True)) for (a, b), (c, d) in zip(g.coords, g.coords[1:])})
    bent = lambda a, b: LineString([a, ((a[0]+b[0])/2+rng.uniform(-.09, .09)*cell, (a[1]+b[1])/2+rng.uniform(-.09, .09)*cell), b])  # noqa: E731
    shape = merge(*[bent(*e).buffer(rng.choice((.004, .006, .01)), cap_style='flat') for e in edges if rng.random() < keep*.85 and .05 < hypot(e[0][0]-e[1][0], e[0][1]-e[1][1]) < 3*cell])
    scene.sheet(tapas, CRACK, shape.intersection(rota((s0+s1)/2, (v0+v1)/2, (s1-s0)/2, (v1-v0)/2)).intersection(road), calle, VIA.line, None, .009)


# Joints and cracks of the concrete carriageway south of Calle 50.
s = 2.4
while s < 89:
    marca(poly((s, L(s)), (s+.05, L(s)), (s+.05, R(s)), (s, R(s))).intersection(losas), JOINT, calle, .008)
    s += rng.uniform(4.5, 5.8)
for f in (Linea((0, 2.5), (40, 2.1), (90, 1.2)),):
    marca(corte(f, f.mas(.045), 0, 91).intersection(losas), JOINT, calle, .008)
for args in ((6, -1.6, 1, 7), (17, 3, 4, 2), (28, -2, 1.4, 5), (38, 1, 5, 1.4), (52, -3, .8, 6), (61, 3.4, 6, -1), (73, -3, 1, 5), (82, 1, 5, 1), (85, -3.6, 1, 4)):
    grieta(*args)
for args in ((168, -6, 12, .8), (181, -5.6, .6, -1.6), (206, -5.9, 9, .1), (290.3, -5.8, .1, -3.4), (338, -5.4, .6, -2.5), (341, -6.6, 13, .5), (346, -5.2, .5, -2.6), (356, -6.3, 12, .6), (362, -5.2, .4, -2.5), (377, -6, 14, .9), (383, -4.9, .6, -3), (391, -6.4, 12, -.6), (398, -4.8, .5, -3), (405, -5, .6, -2.8)):
    grieta(*args)
cuarteado(376, 392, -4.9, -7.8, .95, .8), cuarteado(394, 410, -4.9, -7.8, 1.1, .7), cuarteado(338, 350, -5.2, -7.9, 1.2, .55), cuarteado(290, 300, -5.6, -9, 1.3, .5), cuarteado(310.5, 319, -5.1, -7, .6, .85)
# Scraped right shoulder: thin lengthwise cracks in broken lengths, with a few short branches.
for args in ((251.6, 1.3, 3.3, .2), (255.6, 1.55, 2.5, -.2), (259, 1.2, 2.1, .25), (253.4, 1.95, 1.5, .1), (257.6, 2.02, 2.3, -.12), (262, 1.5, 1.7, .2), (266.6, 1.4, 3.1, .15), (270.8, 1.62, 2.2, -.3), (274, 1.25, 3.3, .3), (269.2, 2.05, 1.8, .06), (275.2, 2, 1.6, -.1),
             (254.7, 1.5, .2, .45), (260.4, 1.35, -.15, .55), (269.6, 1.52, .2, .5), (276.1, 1.5, .1, .55)):
    grieta(*args, w=rng.choice((.007, .009, .011)))
for args in ((89.8, -5.2, 5, -.7), (78, -6.4, 6, .6), (254, -11.3, 15, .2), (256, -6, .6, -6), (264, -6.4, .5, -6), (276, -7, 11, -1), (281, -6.2, .6, -8), (166, 3, 1, 5), (167, 4.6, 7, 1), (180, 2.6, 12, .6), (186, 1.9, .5, 4.6), (230, 3, 7, 2), (246, 2.6, .8, 6), (288, 2, .4, 2.9), (355.6, 3, 1, 8), (359, 4, .6, 8), (416, 3, 4, 2.6), (418, 6, 3, -2.6), (434, 3, 10, 1.4), (440, 3, .6, 2.6), (442, -5.4, 4, -1.4), (450, -5, .6, -3), (466, 4, 6, 3), (468, 4, 1, 8), (194, -7, 4, -3)):
    grieta(*args, height=acera)
JUNTAS = [(0, 17.6, -4.2, -6.2, 1), (17.6, 44.6, -4.95, -6.5, 1), (46, 72, -4.1, -7.2, 2.3), (276, 288, -6, -15, 3.1), (284, 302.6, 1.7, 5, 3.1), (171, 199, 1.8, 7, 4), (232, 250, 2.4, 8, 4), (166.8, 188, -8.7, -10.5, 1.1), (288.6, 302.4, -9.4, -10.4, 1.1), (302.6, 316, -6.9, -8, 1.5), (253, 269, -5.9, -12.6, 4), (335, 353.5, 5.3, 6.2, 1.1),
          (363.5, 414.5, 5, 6.15, 1.2), (455.4, 481, -5.8, -7.3, 1.2), (485.4, 490, 6, 7, 1), (426, 441, -5.2, -7.2, 1.1), (199.4, 238.4, -6.4, -7.3, 1), (45, 80, 9, 10, 1.1), (80, 92, 9, 11.4, 1.2)]
for s0, s1, v0, v1, size in JUNTAS:
    n = round((s1-s0)/size)
    marca(merge(*[poly((s, v0), (s+.025, v0), (s+.025, v1), (s, v1)) for s in (s0+(s1-s0)*(i+.5)/n for i in range(n))]).intersection(paved), JOINT, acera, .008)
for s0, s1, v0, v1 in ((288.9, 302, -5.6, -9.2), (303, 316, -5.5, -6.8), (339, 406, -5.1, -7.9), (409, 446, -4.3, -4.75), (455, 480, -3.9, -5.1), (228, 250, .95, 2.1), (267, 311, 1, 2)):
    for i in range(int((s1-s0)/3)+1):
        s = s0+3*i+rng.uniform(-.1, .1)
        marca(poly((s, v0), (s+.035, v0), (s+.035, v1), (s, v1)), JOINT, calle, .008)
for v, s0, s1 in ((-7, 338, 370), (-6.3, 376, 406), (-6.2, 167, 188)):
    marca(corte(v, v+.035, s0, s1), JOINT, calle, .008)
[grieta(s, -4.28, 5.4, rng.uniform(-.12, .12), acera, .03) for s in (46, 51.6, 57.2, 63)], grieta(47, -5.35, 9, .2, acera), marca(corte(-5.3, -5.26, 46, 71), JOINT, acera, .008), marca(corte(-7.2, -7.16, 48, 74), JOINT, acera, .008)

# Walls, fences and beds -------------------------------------------------------------------------------------------------
muros, plantas, rejas = scene.part('Jardines', 'Near Muretes y jardineras'), scene.part('Jardines', 'Near Macizos'), scene.part('Jardines', 'Near Rejas y barandas')


def suelo(x, z):
    """Finished level where there is a floor, plain grade beyond it."""
    p = Point(x, z)
    return calle(x, z) if road.contains(p) else acera(x, z) if walk.distance(p) < 1.5 else scene.ground(x, z)+.05


def muro(shape, h, color, top=None, part=muros):
    high = lambda x, z: acera(x, z)+h  # noqa: E731
    for g in polygons(shape):
        lay(part, top or color, g, high)
        riser(part, color, g.boundary, lambda x, z: acera(x, z)-.05, high)


def nivel(p, q, suelo_=acera):
    """Base of a wall or fence panel: one straight line between the floor at its two ends."""
    line, a, b = LineString([p, q]), suelo_(*p), suelo_(*q)
    return lambda x, z: a+(b-a)*line.project(Point(x, z), normalized=True)


def tapia(a, b, w, h, color, top=None, suelo_=acera):
    """Straight wall between two (s, v) points."""
    p, q = P(*a), P(*b)
    shape, base = LineString([p, q]).buffer(w/2, cap_style='flat'), nivel(p, q, suelo_)
    lay(muros, top or color, shape, lambda x, z: base(x, z)+h)
    riser(muros, color, shape.boundary, lambda x, z: min(base(x, z), acera(x, z))-.05, lambda x, z: base(x, z)+h)


def piedras(a, b, h, off=.158):
    """Rubble stones of uneven size on the avenue side of a wall."""
    p, q = P(*a), P(*b)
    size, base, y, low = hypot(q[0]-p[0], q[1]-p[1]), nivel(p, q), .03, 0
    d = (q[0]-p[0])/size, (q[1]-p[1])/size
    while y < h-.1:
        tall, x = min(rng.uniform(.17, .34), h-.02-y), rng.uniform(.02, .2)
        while x < size-.12:
            wide = min(rng.uniform(.2, .62), size-.02-x)
            ring = [(0, .25), (.2, 0), (.8, 0), (1, .3), (.92, .9), (.35, 1), (.05, .8)]
            pts = [(x+wide*min(1, max(0, u+rng.uniform(-.07, .07))), y+tall*min(1, max(0, w+rng.uniform(-.1, .1)))) for u, w in ring]
            muros.face(ground_(rng.choice(('48433c', '4b463f', '504a42', '45403a', '544d45')), 'asphalt'), *[(*(c := shift(p, d, u, -off)), base(*c)+w) for u, w in pts])
            x += wide+rng.uniform(.02, .05)
        y += tall+.03


for shape, h, color, fill in CANTEROS:
    if shape.is_empty:
        continue
    inside = shape.buffer(-.15, join_style='mitre')
    muro(shape.difference(inside), h, color)
    lay(garden, fill, inside, acera, offset=max(.03, h-.07))


def caja(s, v, a, b, h, color, y=suelo, lift=0, part=None):
    """Box a along and b across the avenue."""
    (x, z), d = VIA.at(s, v)
    base = y(x, z)+lift
    (part or muebles).bar(color, (x, z), d, a, b, base, base+h)


muebles, postes, cables = scene.part('Mobiliario', 'Near Mobiliario'), scene.part('Mobiliario', 'Mid Postes y luces'), scene.part('Mobiliario', 'Near Cables')


def pilar(s, v, h, color=('Concrete', '3f3c39'), w=.4):
    caja(s, v, w, w, h, color, lift=-.05, part=muros)
    caja(s, v, w+.08, w+.08, .1, color, lift=h-.05, part=muros)


def reja(a, b, low, high, step=.22, color=NEGRO, rails=2):
    """Iron fence: pointed bars between two rails, from the (s, v) point a to b."""
    p, q = P(*a), P(*b)
    size, base = hypot(q[0]-p[0], q[1]-p[1]), nivel(p, q)
    d = (q[0]-p[0])/size, (q[1]-p[1])/size
    n = max(2, round(size/step))
    for i in range(1, n):
        c = shift(p, d, size*i/n)
        y = base(*c)
        rejas.post(color, c, c, y+low, y+high, .013, .006, 3, False)
    for k in range(rails):
        w = low+.12+(high-low-.3)*k/max(1, rails-1)
        rejas.tube(color, [(*c, base(*c)+w) for c in (p, q)], .022, 4)


def malla(a, b, low, high, step=2.6, color=('Metal', 'a3a6a1'), cell=.34, suelo_=acera):
    """Chain-link fence: posts, two rails and crossed wires."""
    p, q = P(*a), P(*b)
    size, base = hypot(q[0]-p[0], q[1]-p[1]), nivel(p, q, suelo_)
    d = (q[0]-p[0])/size, (q[1]-p[1])/size
    n = max(1, round(size/step))
    for i in range(n+1):
        c = shift(p, d, size*i/n)
        rejas.post(color, c, c, base(*c)+low-.05, base(*c)+high+.04, .032, .032, 5, False)
    for w in (low+.05, high):
        rejas.tube(color, [(*c, base(*c)+w) for c in (p, q)], .022, 4)
    tall = high-low-.05
    for way in (1, -1):
        for i in range(-int(tall/cell), int(size/cell)+1):                                     # wires at 45 degrees, cut at both ends
            x0, x1 = max(0, i*cell), min(size, i*cell+tall)
            if x1-x0 < .1:
                continue
            ends = [(x, (x-i*cell) if way > 0 else tall-(x-i*cell)) for x in (x0, x1)]
            rejas.tube(('Metal', '84887f'), [(*(c := shift(p, d, x)), base(*c)+low+.05+h) for x, h in ends], .004, 3)


def riel(pts, h, color, posts=1, r=.035):
    """Pipe rail on posts through (s, v) points."""
    q = [P(*p) for p in pts]
    rejas.tube(color, [(*p, suelo(*p)+h) for p in q], r, 5)
    for p in q[::posts]:
        rejas.post(color, p, p, suelo(*p)-.03, suelo(*p)+h, r, r, 5, False)


STONES = ('Concrete', '4d4842')
# South of Calle 50.
muro(poly((0, -6.5), (0, -7), (1, -7), (1, -6.5)), .25, AMAR), muro(poly((1, -6.9), (6, -6.9), (6, -7.3), (1, -7.3)), .42, AMAR), tapia((2, -8.4), (5.5, -8.4), .25, 1.8, ('Concrete', 'bdbdb8')), caja(3.7, -8.25, 1.1, .08, 1.7, OSCURO)
caja(5.5, -3.9, .6, .5, .8, CAL), tapia((25.9, -9.1), (25.9, -13.3), .4, .15, CONC), muro(poly((53.6, -12.6), (72, -12.6), (72, -13.4), (53.6, -13.4)), .16, ('Concrete', 'bdb8ac')), riel([(44.2, -7.6), (44.1, -10.2), (44, -12.8)], .95, NEGRO)
# Yard with the big trees, and the slatted fence after it.
tapia((226.3, 9.3), (221, 5.4), .2, .6, CAL), malla((221, 5.4), (214.8, 8.7), .05, 2.4), malla((214.8, 8.7), (211, 9.6), .05, 2.4)
for a, b in (((226.5, 9), (227.2, 5.7)), ((227.2, 5.7), (231.5, 7.3)), ((231.5, 7.3), (235.8, 8.2))):
    tapia(a, b, .16, .9, NARANJA), reja(a, b, .75, 2.2, .17, ('Metal', 'bd8430'))
for s0, s1 in ((224.7, 229), (230.3, 235.2)):                                                  # low striped barriers
    for i in range(6):
        caja(s0+(s1-s0)*(i+.5)/6, -7, (s1-s0)/6, .09, .12, NEGRO if i % 2 else AMARILLO, lift=.26)
    for s in (s0+.1, s1-.1):
        caja(s, -7, .1, .1, .32, NEGRO)
# Perforated white wall beside the tower garden.
tapia((272.4, 6.6), (277.4, 6.4), .2, 2, ('Concrete', 'd3cdbe')), tapia((272.4, 6.6), (273.4, 9.4), .2, 2, ('Concrete', 'd3cdbe'))
for s in (273.2, 275.8):
    for i in range(3):
        for j in range(2):
            caja(s+.27*i, 6.57-.04*(s-272.4)-.011*i-.1, .17, .03, .17, OSCURO, lift=1.05+.27*j, part=muros)
tapia((171, 6.8), (189, 8.4), .9, .3, CONC), tapia((164.5, 12.7), (171, 13), .2, .9, CONC)
caja(290.9, -12.6, .7, .5, 1.3, CAL)
# Blue-grey retaining wall with chain link on top, stations 337 to 414. Its top runs level past the drive.
CIMA = Linea((337.6, .35), (341, .9), (353.9, 1), (363.1, .95), (400, .95), (413.6, .8))


def cima(x, z):
    return scene.ground(x, z)+WALK+CIMA(sv(x, z)[0])


for a, b in (((337.6, 9), (346, 9)), ((346, 9), (353.9, 9)), ((363.1, 9), (376, 8.9)), ((376, 8.9), (390, 8.8)), ((390, 8.8), (402, 8.7)), ((402, 8.7), (413.6, 8.6))):
    tapia(a, b, .22, 1.1, AZUL, ('Concrete', '9aa5ae'), cima), malla(a, b, 1.1, 2.4, 2.8, suelo_=cima)
tapia((353.9, 8.95), (354.3, 15.8), .2, 1.1, AZUL, None, cima), tapia((363.1, 8.95), (362.7, 15.8), .2, 1.1, AZUL, None, cima)
for s0, s1, h0, h1 in ((365.4, 367.2, .3, .95), (351.2, 353.5, .1, .8), (347.6, 350.4, .2, .7), (371, 372.1, .5, .9), (344.6, 345.5, .4, .85), (383, 384.6, .15, .5)):     # bare patches where the paint is gone
    ring = [(s0+(s1-s0)*(.5+.5*cos(t)*k), h0+(h1-h0)*(.5+.5*sin(t)*k)) for t, k in ((-tau*i/11, rng.uniform(.75, 1.05)) for i in range(11))]
    muros.face(('Concrete', rng.choice(('b3a88f', 'a9a292'))), *[(*P(s, 8.995-(8.995-8.6)*max(0, s-363.1)/50.5-.118), cima(*P(s, 9))+h) for s, h in ring])
for s, v, h in ((354.6, 8.8, 2.9), (362.4, 8.8, 2.9)):
    caja(s, v, .22, .22, h, NEGRO, lift=-.05)
caja(361.6, 8.75, 1.1, .08, 1, ('Metal', 'd9d9d4'), lift=1.3)
# Cream wall on the left and the steel gate after it.
for a, b in (((376.9, -8.25), (386, -8.25)), ((386, -8.25), (395, -8.25)), ((395, -8.25), (403.4, -8.25))):
    tapia(a, b, .2, 1, CREMA), malla(a, b, 1, 3.1, 2.4, cell=.24)
tapia((403.4, -8.25), (403.9, -8.25), .2, .5, CREMA), malla((403.8, -8.3), (407.7, -8.3), .2, 2.6, 3.9, cell=.24), tapia((403.8, -8.3), (407.7, -8.3), .2, .22, CREMA), *[rejas.tube(GRIS, [(*P(s, -8.3), suelo(*P(s, -8.3))+h) for s in (403.8, 407.7)], .022, 4) for h in (1.7, 2.2)], rejas.tube(GRIS, [(*P(403.8, -8.3), suelo(*P(403.8, -8.3))+.15), (*P(407.7, -8.3), suelo(*P(407.7, -8.3))+2.5)], .022, 4)
for s in (403.8, 407.7):
    caja(s, -8.3, .12, .12, 2.7, GRIS, lift=-.05)
muro(poly((409.3, -8.6), (411, -8.6), (411, -10.4), (409.3, -10.4)), 2.3, ('Concrete', 'd2d0c8'), ('Concrete', '9d9e9b')), caja(410.1, -8.57, 1, .05, .9, ('Metal', '7f878b'), lift=1.1), caja(410.97, -9.3, .05, .9, 2, OSCURO), caja(410.1, -9.5, 2.1, 2.2, .1, ('Concrete', '77756e'), lift=2.3)
muro(poly((411.3, -8.4), (415, -8.4), (415, -10.6), (411.3, -10.6)), 2.4, ('Concrete', '83878a'), ('Concrete', '77776f'))
for i in range(12):                                                                              # corrugated sheet of the shed
    caja(411.45+.31*i, -8.37, .08, .05, 2.35, ('Metal', '9a9ea0'))
# Church side: dark stone wall, iron fence and dark posts, with a gate that stands open.
CERCA = [421.6, 425.8, 432.3, 437.5, 443.1, 448.7, 453.7, 460, 466.2, 472.5, 478.7, 484.9, 491.1, 496.1]
for a, b in zip(CERCA, CERCA[1:]):
    if a in (421.6, 432.3):                                                                     # folding gates with crossed braces
        reja((a+.25, -7.4), (b-.25, -7.4), .1, 2.7, .17, rails=3)
        for h0, h1 in ((1.4, .25), (1.4, 2.5)):                                                    # braces from the middle of the free edge
            rejas.tube(NEGRO, [(*P(s, -7.4), suelo(*P(s, -7.4))+h) for s, h in (((a+b)/2, h0), (b-.25, h1))], .025, 4)
            rejas.tube(NEGRO, [(*P(s, -7.4), suelo(*P(s, -7.4))+h) for s, h in (((a+b)/2, h0), (a+.25, h1))], .025, 4)
    elif a == 448.7:
        reja((448.5, -7.1), (444.9, -7.1), .7, 2.8, .17), tapia((448.5, -7.1), (444.9, -7.1), .06, .75, ('Concrete', '35322e'))                                            # its leaf, folded back
    else:
        tapia((a+.2, -7.4), (b-.2, -7.4), .3, .95, STONES, ('Concrete', '6d675e')), piedras((a+.2, -7.4), (b-.2, -7.4), .95, -.158), reja((a+.2, -7.4), (b-.2, -7.4), .95, 3, .18), caja((a+b)/2, -7.4, .12, .12, 2.15, ('Concrete', '35322f'), lift=.93, part=muros)
for s in CERCA:
    pilar(s, -7.4, 3.1)
# Right side by Omega: perforated wall, tall planter.
tapia((455, 5.95), (457.6, 5.95), .2, 1.9, CREM2 := ('Concrete', 'c9c2b2')), tapia((457.6, 5.95), (460, 5.95), .2, 1.3, CREM2)
muro(poly((461.9, 9), (466, 9.1), (466, 10.6), (461.9, 10.5)), 1.9, AZUL, SOIL_ := ('Concrete', '6b5a46'))
riel([(474.5, 8), (474.6, 10.3), (474.6, 12.6)], .6, AMARILLO, r=.06), riel([(298.4, -12.3), (299.8, -12.6)], 1.3, AMARILLO, r=.05), riel([(301.1, -12.6), (302.5, -12.7)], 1.3, AMARILLO, r=.05), riel([(336, -10.6), (336.3, -12.4), (336.6, -14.6)], 1.15, ('Metal', 'c3c6c4')), tapia((336, -10.6), (336.6, -14.8), .2, .3, CAL)
riel([(267.4, -12), (269.2, -12), (270.8, -12)], .9, ACERO), riel([(295.2, -12.3), (298, -12.3)], .9, ACERO)


def seto(pts, width, height, loose=False, y=acera, tones=flora.BUSHY):
    usual, flora.BUSHY = flora.BUSHY, tones
    flora.hedge(scene, plantas, [P(*q) for q in pts], y, width, height, loose)
    flora.BUSHY = usual


OLIVA = '4a5526', '66702f', '808a3c', '9aa24e'
LIMA, MIXTO, OSCURO_ = ('4c6a24', '6f8f2c', '93b038', 'b4cb4c'), ('2f3a22', '3d4a29', '66832f', '9dbb3f'), ('22371a', '2f4a22', '3c5a29', '4d6c31')
seto([(164.5, 13.4), (171, 13.7)], .9, 1.3, tones=OSCURO_), seto([(476, 8.9), (480.6, 8.9)], 1.2, .8, True, tones=OLIVA)
# Clipped round shrubs ringed by white stones in the tower garden.
for s, v, r, h in ((254.6, 3.9, 1.1, 1.3), (262.1, 3.75, .8, 1.2), (263.6, 5.7, .75, 1.5)):
    x, z = P(s, v)
    flora.lobe(plantas, ('Foliage', OSCURO_[0], 'leaf'), rng, (x, z, acera(x, z)+h*.5), r*.95, h*.48, h*.46, 12, ((-.75, .78), (-.3, 1), (.35, 1), (.8, .72)), .06)
    flora.crown(plantas, rng, [((x, z, acera(x, z)+h*.52), r, h*.5)], OSCURO_, 230, .3)
for s, v in ((253.3, 3.05), (253.9, 2.75), (254.2, 2.7), (255, 2.72), (255.5, 2.8), (256.1, 2.9), (256.4, 3.2), (261, 2.95), (261.5, 2.8)):
    c = P(s, v)
    muros.post(('Concrete', rng.choice(('cfcabf', 'c3beb1', 'b5b0a3'))), c, c, acera(*c)-.03, acera(*c)+rng.uniform(.07, .15), rng.uniform(.1, .18), .06, 5, False)
SHRUBS = [(218, -7.3, 1), (218.9, -7.3, 1.1), (222.7, -7.2, 1.5), (238.3, 4.2, 1.9), (238.6, 7, 1.5), (240.6, 3.6, .6), (241.6, 4.6, .6), *[(44.9-.05*i, -8.8-.8*i, .8) for i in range(6)], (249.6, -9.9, .5), (272.9, 5.9, .8), (252.2, 6.7, .7), (266.3, 6.3, .6), (165.4, 11.4, .8), *[(s+k, -7.86+.05*(k > 0), size) for s, size in ((386.4, .42), (385.6, .36), (383.3, .28), (391.5, .3), (397.6, .32)) for k in (-.25, 0, .28)]]
for s, v, size in SHRUBS:
    x, z = P(s, v)
    flora.shrub(scene, plantas, x, z, suelo(x, z), size)
usual, flora.BUSHY = flora.BUSHY, ('44682c', '587f34', 'c2567f', 'd9799c')
for s, v, size in ((462.5, 9.7, 1.1), (463.5, 9.8, 1.3), (464.5, 9.8, 1.2), (465.4, 9.8, 1)):
    x, z = P(s, v)
    flora.shrub(scene, plantas, x, z, acera(x, z)+1.8, size)
flora.BUSHY = OLIVA
for s, v, size in ((476, 8.8, 1.5), (477.3, 9, 1.8), (478.5, 8.7, 1.7), (479.6, 9, 1.8), (480.6, 8.8, 1.4)):       # loose olive bushes by the parking court
    x, z = P(s, v)
    flora.shrub(scene, plantas, x, z, acera(x, z), size)
flora.BUSHY = OSCURO_
for s, v, size in ((317.3, -15.2, .8), (318.1, -15.4, .95), (319, -15.2, .85), (319.6, -15.4, .8)):                 # over the rim of the dark planter
    x, z = P(s, v)
    flora.shrub(scene, plantas, x, z, acera(x, z)+.95, size)
flora.BUSHY = usual
flora.tufts(scene, plantas, verde.difference(merge(*[g for _, g in TIERRA], canteros)).buffer(-.12), cesped, 1.3, .16)
flora.tufts(scene, plantas, merge(corte(6.4, 8.7, 338, 353), corte(6.4, 8.7, 364, 412), *[c[0] for c in CANTEROS[1:4]]).intersection(floor).buffer(-.2), lambda x, z: suelo(x, z)+(.1 if canteros.contains(Point(x, z)) else .01), 1.7, .2)
flora.tufts(scene, plantas, corte(-3.8, -6.2, 481.6, 496).intersection(floor), cesped, .4, .15)
for s, v in ((377, -7.8), (381, -7.8), (386, -7.9), (391, -7.8), (397, -7.9), (418, 4.4), (443.5, -6.4), (446, -6), (409, -6.6), (412, -7), (416, -7), (383.5, -7.8), (388.5, -7.8), (394, -7.8), (400, -7.8), (453.8, -5.5), (251.9, -5.75), (248, -7.4), (250.4, -7.2), (264.4, -7.9), (405, -7.7), (432, -4.6), (440, -4.5), (303, -5.9), (477, -5.05), (190.5, -8.6), (229, 3), (224, 9.4), (456, -5.9), (470, -5.8)):    # weeds at broken edges
    flora.tufts(scene, plantas, mancha(s, v, 1.3, .4).intersection(merge(road, floor)), suelo, 2.6, .2)

# Trees --------------------------------------------------------------------------------------------------------------------
number = 0
YOUNG, LIGHT = ('5d7f30', '7b9c3a', '9dba4c', 'b7cd62'), ('47692a', '64862f', '86a63e', 'a7bd57')
FICUS, MANGO = ('233c1b', '30501f', '41662a', '577d35'), ('3c5320', '5c7a26', '7f9a34', 'a5a746')


def partes():
    global number
    number += 1
    return scene.part('Arbolado', f'Near Copa {number:03}'), scene.part('Arbolado', f'Mid Tronco {number:03}')


def copa(s, v, height, spread, r=.2, fork=None, lean=(0, 0), stems=1, *, tones=flora.BROAD, cards=150, bark='7d6f5e', boughs=3, flat=1., roots=0, size=None, lime=0, hang=.55):
    """Tree read from a photo: trunk radius, height of the fork, lean of its top along and across the avenue, number of stems, crown. lime is the height of a white base."""
    (x, z), a = VIA.at(s, v)
    near, core = partes()
    cards, h = round(cards*1.55), suelo(x, z)-.03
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
        if lime:
            flora.limb(near, ('Foliage', 'd3cfc2', 'bark'), [flora.add(foot, (flora.UP, -.05)), flora.add(foot, (flora.UP, .32)), flora.add(foot, (flora.UP, lime), (flora.add((0, 0, 0), (tuple(q-p for p, q in zip(foot, end)), lime/fork*.5)), 0))], [r*1.56, r*1.13, r*1.06], 7)
        ends.append(flora.add(end, (flora.UP, -.25 if stems < 2 else -.06)))
        for j in range(roots):
            e = flora.heading(turn+tau*j/roots+rng.uniform(-.3, .3), 0)
            flora.limb(near, skin, [flora.add(root, (e, r*.8), (flora.UP, .38)), flora.add(root, (e, r*1.9), (flora.UP, .12)), flora.add(root, (e, r*3))], [r*.42, r*.28, .02], 4)
    rise = height-fork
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
    flora.crown(near, rng, lobes, tones, cards, size or min(1.75, .55+spread*.2), drop=hang)
    scene.counts['árboles'] += 1


def bola(s, v, height, r, clear, tones):
    """Small tree clipped to a ball: height of its top, radius of the crown, height of the bare stem."""
    near, core = partes()
    x, z = P(s, v)
    y, tall = suelo(x, z)-.03, (height-clear)/2
    flora.limb(core, ('Foliage', '57493c', 'bark'), [(x, z, y), (x+.05, z, y+clear*.55), (x, z, y+clear+tall*.5)], [.085, .065, .05], 6)
    for a in (.4, 2.3, 4.4):
        flora.limb(core, ('Foliage', '57493c', 'bark'), [(x+.03, z, y+clear*.6), (x+r*.5*cos(a), z+r*.5*sin(a), y+clear+tall*.6)], [.045, .02], 4)
    c = x, z, y+clear+tall
    flora.lobe(core, ('Foliage', tones[0], 'leaf'), rng, c, r*.86, tall*.88, tall*.84, 10, ((-.7, .75), (-.1, 1), (.6, .8)), .08)
    flora.crown(near, rng, [(c, r, tall)], tones, 260, .34)
    scene.counts['árboles'] += 1


def palma(s, v, height, reach=2.3, fronds=14, r=.12, lime=0, tone=None, sube=(1.35, .25), curl=.52, finura=1., base=0):
    """Palm read from a photo: height is the top of the trunk, r its radius, sube the angle of the youngest and oldest fronds, lime the height of a white base, base the length of the sheath of old leaf stalks."""
    near, core = partes()
    (x, z), (dx, dz) = VIA.at(s, v)
    y, lean = suelo(x, z)-.03, rng.uniform(-.12, .12)
    spine = [(x+dx*lean*t*t, z+dz*lean*t*t, y+height*t) for t in (0, .05, .35, .7, 1)]
    for i, (a, b) in enumerate(zip(spine, spine[1:])):
        flora.limb(core, ('Foliage', tone or ('a9a294', 'b9b2a3')[i % 2], 'bark'), [a, b], [r*(1.55, 1.15, 1, .95, .9)[i], r*(1.55, 1.15, 1, .95, .9)[i+1]], 7)
    top = flora.add(spine[-1], (flora.UP, base or .35))
    flora.limb(core, ('Foliage', '6f6a4d' if base else '7c9a45', 'bark'), [spine[-1], flora.add(spine[-1], (flora.UP, .45*(base or .35))), top], [r*1.05, r*(1.9 if base else 1.25), r*.7], 7)
    flora.lobe(core, ('Foliage', flora.FRONDS[0], 'feather'), rng, flora.add(top, (flora.UP, -.05)), reach*.3, .3, .2, 5)
    for i in range(fronds):
        a, k = i*flora.GOLDEN+rng.uniform(-.15, .15), i/(fronds-1)
        rise, size, color = sube[0]+(sube[1]-sube[0])*k+rng.uniform(-.08, .08), reach*rng.uniform(.9, 1.1), flora.pick(rng, flora.FRONDS, 1-k)
        p, rib, along = top, [], 0
        for step, half in ((0, .03), (.2, .24), (.27, .33), (.27, .27), (.26, 0)):
            along += step*size
            p = flora.add(p, (flora.heading(a, rise), step*size))
            rise -= curl*(.55+step)
            rib.append((p, half*finura*min(1, reach/2.4), along))
        side = (-sin(a), cos(a), 0)
        for sign in (1, -1):
            edge = [flora.add(p, (side, sign*h), (flora.UP, -.5*h)) for p, h, _ in rib]
            for (p, h, u, ), (q, w, u1), e, f in zip(rib, rib[1:], edge, edge[1:]):
                points, uv = [p, q, f, e], [(u*.6, 0), (u1*.6, 0), (u1*.6, sign*w*.6), (u*.6, sign*h*.6)]
                if not w:
                    del points[2], uv[2]
                if sign < 0:
                    points, uv = points[::-1], uv[::-1]
                near.face(('Foliage', color, 'palm'), *points, uv=uv)
    if lime:
        flora.limb(near, ('Foliage', flora.LIME, 'bark'), [(x, z, suelo(x, z)+t) for t in (-.05, .3, lime)], [r*1.75, r*1.25, r*1.12], 7)
    scene.counts['palmas'] += 1


copa(203.6, 8.6, 9.6, 4.8, .34, 2.6, (.5, -.6), cards=450, boughs=5, tones=FICUS, hang=1.4, size=1.15), copa(213, 8, 9.2, 4.6, .3, 2.5, (-.3, -.8), cards=430, boughs=5, tones=FICUS, hang=1.4, size=1.15), copa(221.4, 12, 4.4, 1.9, .09, 1.7, cards=110, tones=LIGHT)
copa(364.4, 10.4, 9.6, 5.6, .32, 2.6, (.3, -.5), cards=380, boughs=6, tones=flora.BROAD, hang=.9), bola(274.8, 3.5, 2.9, 1.25, 1, OSCURO_)
bola(419.4, 7.4, 2.25, .8, .9, flora.BROAD), palma(453.4, 5.3, .5, 1.25, 11, .05, sube=(1.4, .3)), palma(455.4, 5.25, .4, 1.1, 10, .05, sube=(1.4, .3)), copa(489, -5.9, 11, 4, .32, 2.3, (.3, .2), stems=2, cards=540, boughs=6, tones=FICUS, hang=1.6, bark='4d4338', size=.95)
copa(410.4, -12.6, 9.4, 4.2, .26, 2.2, cards=330, boughs=5, tones=MANGO, hang=1.4), copa(417.2, -11.4, 9, 4.2, .26, 2, cards=330, boughs=5, tones=MANGO, hang=1.5)
PARDO = '6e5d4c'
palma(2.9, -3.6, 2.5, 2, 24, .09, tone=PARDO, sube=(1.3, -.5), curl=.5, finura=.7), palma(12.3, -3.6, 5.4, 1.7, 16, .08, sube=(1.3, -.1)), palma(10.6, -6, 9, 2.2, 15, .12, tone=PARDO, sube=(1.2, -.5)), palma(25.9, -4.4, 6.2, 1.8, 15, .09, tone='8d7b69')
for s, v in ((255.2, 4.7), (262.9, 4.7)):                                                       # thick trunks, tall arching leaves from a sheath of old stalks
    palma(s, v, 3.1, 3.9, 24, .17, tone='a49c8d', sube=(1.5, .55), curl=.5, finura=1.1, base=.9)
palma(249.5, -9.3, 7.4, 2.3, 16, .11, 1.1), palma(264.4, -8.2, 9.4, 2.4, 16, .16, tone='a39a8b')

# Furniture ------------------------------------------------------------------------------------------------------------------
puntas = {}


def poste(name, s, v, height, color='a8a193', block=0, arm=True, cans=0, lamp=0, lean=(0, 0), bands=(), r=.17, coils=0, kind='Concrete', alto=.62):
    """Utility pole read from a photo. lamp is the reach of its light toward +v, cans the number of transformers, bands painted rings (from, to, colour)."""
    (x, z), a = VIA.at(s, v)
    y, postes = suelo(x, z)-.05, scene.part('Mobiliario', 'Mid Poste '+name)
    if block:
        postes.bar(CONC, (x, z), a, block, block, y, y+alto)
    tip = shift((x, z), a, *lean)
    at = lambda h: (x+(tip[0]-x)*h/height, z+(tip[1]-z)*h/height)  # noqa: E731
    postes.post((kind, color), (x, z), tip, y, y+height, r, r*.62, 8)
    for low, high, c in bands:
        muebles.post(('Concrete', c), at(low), at(high), y+low, y+high, r*(1-.38*low/height)+.012, r*(1-.38*high/height)+.012, 8, False)
    if arm:
        postes.bar(('Metal', '5a5650'), at(height-.5), (-a[1], a[0]), 1.9, .1, y+height-.55, y+height-.43)
        for k in (-.85, -.3, .3, .85):
            p = shift(at(height-.5), a, 0, k)
            muebles.post(('Concrete', '8a7f78'), p, p, y+height-.43, y+height-.24, .045, .03, 5, False)
    for i in range(cans):
        t = (0, 2.1, 4.2)[i]
        p = shift(at(height-2.2), (cos(t)*a[0]-sin(t)*a[1], sin(t)*a[0]+cos(t)*a[1]), .42)
        postes.post(('Metal', '9a9d9c'), p, p, y+height-2.7, y+height-1.75, .24, .24, 8)
    if lamp:
        h, side = min(height-1.1, 8.2), (1 if lamp > 0 else -1)
        p, q = at(h), shift(at(h), a, 0, lamp)
        postes.tube(ACERO, [(*p, y+h), (*shift(p, a, 0, lamp*.5), y+h+.55), (*q, y+h+.7)], .035, 5)
        postes.bar(('Metal', '7c8082'), shift(q, a, 0, side*.3), (-a[1], a[0]), .62, .24, y+h+.62, y+h+.76)
    for i in range(coils):
        c = shift(at(height-3.4-.5*i), a, .42*(1 if i % 2 else -1))
        muebles.tube(NEGRO, [(c[0]+.3*cos(t*tau/9)*a[0], c[1]+.3*cos(t*tau/9)*a[1], y+height-3.5-.5*i+.3*sin(t*tau/9)) for t in range(10)], .035, 4)
    puntas[name] = at(height-.5), y+height-.25, a
    scene.counts['postes'] += 1


RUST, BLUE_, YEL = '8a5f42', '6f93b5', 'cfa02d'
poste('a', 32.6, -3.95, 9, '8296a5', 0, False, r=.125, kind='Metal'), poste('b', 41.8, -5.8, 9, '9aa0a2', .55, False, r=.11, kind='Metal', alto=.4, lean=(.15, .1))
poste('c', 171.5, -8.95, 9, '8d8478', 0, False, r=.08, kind='Metal', lean=(-.4, .1)), poste('d', 191.5, -8.2, 10.4, '8b7357', 0, coils=1), poste('e', 207.8, -6.9, 11, 'a7a295', .7, cans=2, coils=1), poste('f', 229.6, 4.7, 9, '9aa0a2', 0, False, r=.1, kind='Metal'), poste('g', 244.8, -11.2, 10, 'a7a295', 0, coils=1, r=.2)
poste('h', 283, -9.9, 11, 'a7a295', 0, cans=2, coils=2, bands=((.02, .5, 'd0ccc0'),)), poste('i', 277.6, 3.7, 10.2, '9c9384', 0, lean=(.7, .2), bands=((.02, .6, '4a453e'),)), poste('j', 318.6, -10.1, 11, 'aaa497', .8, cans=1, coils=2), poste('j2', 319.3, -9.7, 10, BLUE_, 0, False, r=.11)
poste('k', 333.3, 6.6, 10.4, 'a69f92', 0, lean=(-.6, .2)), poste('l', 438.5, -5.5, 11, 'aca699', 0, cans=2, coils=2, bands=((.1, 1.1, YEL),)), poste('m', 461.9, -6.5, 9.6, '6a5444', 0, coils=1, r=.12), poste('m2', 461.4, -5.85, 9.4, '8297a6', 0, False, r=.17, kind='Metal')
caja(491, -5.2, 1.7, 1.1, .5, CONC), poste('n', 490.6, -5.15, 11, 'aca699', 0, cans=1, coils=2, r=.2), poste('n2', 491.5, -5, 10.4, 'a39d90', 0, False, r=.18, lean=(.3, 0)), poste('n3', 491.1, -4.9, 5.4, '5f86ad', 0, False, r=.05), caja(180, 7.6, .5, .45, 9, ('Concrete', '6d675f'), lift=-.05, part=postes)
poste('q', 397.3, -8.5, 7.2, '5b5e60', 0, False, lamp=-.9, r=.06, kind='Metal')                                         # thin lamp behind the chain link
poste('x', 377, -6.35, 12, 'b0a99b', 0, lamp=2.1, r=.2, bands=((.25, .85, '7f92a1'), (.95, 1.2, YEL)))
(x, z), a = VIA.at(377, -6.35)
for h, size in ((10.75, 1.9), (10, 1.2)):                                                                                # its lower crossarms
    postes.bar(('Metal', '5a5650'), (x, z), (-a[1], a[0]), size, .1, suelo(x, z)+h-.1, suelo(x, z)+h+.02)
    for k in (-.44, -.16, .16, .44):
        q = shift((x, z), a, 0, k*size)
        muebles.post(('Concrete', '8a7f78'), q, q, suelo(x, z)+h+.02, suelo(x, z)+h+.2, .045, .03, 5, False)
caja(377, -6.02, .34, .36, .62, ('Metal', 'b9bbb6'), lift=6.1, part=postes)
# Its island on the shoulder: yellow kerb round a strip of grass.
isla = poly(*curva([(374.9, -6.75), (375, -6.05), (376.4, -5.75), (379.1, -5.6), (379.5, -6.2), (379.2, -6.95), (376.6, -7.05)], 1))
dentro = isla.buffer(-.16, join_style='mitre')
lay(bordes, YELLOW, isla.difference(dentro), calle, offset=.17), lay(garden, LAWN, dentro, calle, offset=.13)
riser(bordes, YELLOW, isla.boundary, lambda x, z: calle(x, z)-.03, lambda x, z: calle(x, z)+.17), riser(bordes, YELLOW, dentro.boundary, lambda x, z: calle(x, z)+.1, lambda x, z: calle(x, z)+.17)
for chain in ('deg', 'ghjxlmn'):
    for p, q in zip(chain, chain[1:]):
        (p, hp, a), (q, hq, b) = puntas[p], puntas[q]
        far = hypot(p[0]-q[0], p[1]-q[1])
        for d, drop in ((-.85, 0), (-.3, 0), (.3, 0), (.85, 0), (.15, 2.3), (-.12, 2.7), (.05, 3.1)):
            kit.wires(cables, [(*shift(p, a, 0, d), hp-drop), (*shift(q, b, 0, d), hq-drop)], .012*far+.1*(drop > 0))


def bolardo(s, v, h, color=AMARILLO, r=.055, foot=0):
    p = P(s, v)
    y = suelo(*p)
    if foot:
        muebles.post(color, p, p, y-.01, y+.22, foot, foot*.7, 6)
    muebles.post(color, p, p, y-.03, y+h, r, r, 6)
    scene.counts['postes bajos'] += 1


for s, v, h in ((332.3, -14, .9), (332.9, -13.1, .9), (169.9, 6.6, 1.2), (375.4, -8.02, .9), (377, -7.98, .9)):
    bolardo(s, v, h, r=.07)
bolardo(42.9, -5.4, .9, ('Metal', RUST), .05), bolardo(74.6, -8.8, .95, GRIS, .035), bolardo(4, 8, 1.6, GRIS, .035), bolardo(8, -6, 1.7, GRIS, .03), muebles.post(('Metal', '6f5b4c'), P(258.2, -8.9), P(258.6, -9.2), suelo(*P(258.2, -8.9))-.03, suelo(*P(258.2, -8.9))+.85, .07, .07, 6), bolardo(405.9, -5.6, .55, GRIS, .05), bolardo(405.9, -5.6, .62, CAL, .035), bolardo(284.9, -11.6, 1.1, ('Metal', 'c8702c'), .12), bolardo(319, 8.6, 2.6, ('Metal', 'd5d5cf'), .04)


def tablero(s, v, across_, low, high, color, thick=.16, post=None, frame=None):
    """Board across the avenue: width, lower and upper edge."""
    caja(s, v, thick, across_, high-low, color, lift=low, part=postes)
    if frame:
        for k in (-1, 1):
            caja(s, v+k*across_/2, thick+.06, .12, high-low, frame, lift=low, part=postes)
        for h in (low-.06, high-.06):
            caja(s, v, thick+.06, across_+.12, .12, frame, lift=h, part=postes)
    if post:
        x, z = P(s, v)
        postes.post(post, (x, z), (x, z), suelo(x, z)-.05, suelo(x, z)+high-.1, .11, .1, 8)


def mastil(s, v, height, color=ACERO, r=.11, foot=.6):
    """Plain steel mast on a plate."""
    x, z = P(s, v)
    y = suelo(x, z)
    postes.post(color, (x, z), (x, z), y-.05, y+height, r, r*.6, 8)
    caja(s, v, foot, foot, .09, CONC, lift=-.01)


GREEN = ('Metal', '66755c')
mastil(332.35, -6.75, 9, r=.12), mastil(334.4, 4.7, 8, r=.09), mastil(458.8, 4.5, 8.4, r=.09), mastil(307.6, 7, 5.5, NEGRO, .05, .3), caja(307.6, 6.85, .2, .5, .12, NEGRO, lift=5.4)
(x, z), a = VIA.at(331.9, -6.9)
kit.traffic_signal(postes, x, z, suelo(x, z), a, 4.2), caja(332.1, -6.8, 1.1, .8, .1, CONC, lift=-.01)
for s, v in ((45, 9.6), (68, 9.6), (99, 10)):                                                          # tall banner poles, their panels blank
    mastil(s, v, 7.4, ('Metal', 'a3a6a5'), .11), caja(s+.5, v, .8, .05, 2, ('Metal', 'd7d6d0'), lift=4)
tablero(30.8, -4.3, 1.3, .6, 2.75, ('Metal', 'a9adad'), .14, None, NEGRO), caja(30.8, -4.3, .2, .5, .62, NEGRO), caja(30.8, -4.3, .5, .8, .1, CONC)
for s in (88.3, 88.8):
    x, z = P(s, 8.5)
    muebles.post(('Metal', '6b5346'), (x, z), (x, z), suelo(x, z)-.05, suelo(x, z)+4, .04, .04, 6)
caja(88.55, 8.5, .8, .05, 1.2, ('Metal', 'd9d9d4'), lift=2.8)
caja(73.8, -12, .35, .35, .75, AMAR), caja(101.2, 12.6, 1.9, .8, 1.5, GREEN, lift=.1), caja(101.2, 12.6, 2, .9, .14, CONC)
# Tall pole clad in dark and pale panels on the planted island, and the other blank pylons.
caja(248.9, -7, .62, .62, 1.5, ('Concrete', '35383c'), part=postes), caja(248.9, -7, .58, .58, 7, ('Concrete', 'c9c9c4'), lift=1.5, part=postes), caja(248, -8.5, 1, 1, .7, CAL)
for k in (-.27, 0, .27):
    c = P(248+k, -8.3)
    muebles.post(('Metal', '86a3ad'), c, c, suelo(*c)+.65, suelo(*c)+6.5, .075, .075, 7)
caja(319, -7.6, .9, .45, .3, AMAR, lift=.02), caja(272.8, -9.6, .24, .24, 1.3, CAL, part=postes), caja(272.8, -9.6, .24, .24, 6.7, ('Metal', '3b3d40'), lift=1.3, part=postes)
caja(238.4, -9.6, .3, 1.2, 4.7, ('Metal', '4a5058'), lift=.1, part=postes), *[caja(238.4, -9.6, .34, .9, .55, ('Metal', 'b9bab5'), lift=1.7+.8*i) for i in range(3)]
caja(289.3, -11.2, .8, .5, 7, ('Metal', '6b7077'), part=postes), *[caja(289.85, -11.75, .12, .8, .55, ('Metal', 'bdbeb9'), lift=2.1+.62*i) for i in range(6)], bolardo(289.85, -11.75, 5.8, GRIS, .05)
tablero(314.3, 6.9, .35, .3, 4.9, ('Concrete', 'cfc9ba'), 1.5), caja(314.3, 6.9, 1.8, .7, .3, ('Concrete', '86705c')), caja(314.3, 6.71, 1.44, .03, .8, ('Metal', '4f7196'), lift=.6), caja(314.3, 6.71, 1.44, .03, .06, ('Metal', '8f8c84'), lift=1.55), caja(314.3, 6.71, 1.44, .03, .06, ('Metal', '8f8c84'), lift=2.5)
caja(332.6, -13.6, 1.1, .18, 2.3, ('Metal', '26292c'), lift=2, part=postes), caja(332.6, -13.6, .94, .2, 2, ('Concrete', '93a3a6'), lift=2.15), caja(332.6, -13.6, .2, .14, 2, ('Metal', '33363a'), part=postes)
caja(284.6, -10.1, 1.2, .6, 1.2, ('Metal', '3c3f42')), caja(333.4, -10.5, .8, .6, 1.7, ('Metal', '76837c'), lift=.1), caja(333.3, -10.4, 1.3, 1, .14, CONC), caja(281, 6.6, 1.1, .6, 1.2, GREEN, lift=.1), caja(238.7, 5.6, 1, .7, 1.5, GREEN, lift=.1)
caja(225.4, 8.9, .9, .25, 1.6, ('Metal', '9a9d9c'), lift=.4), caja(408.6, 7, .8, .5, .5, ('Metal', '5f7a62')), caja(335.6, 7.4, 1.2, .6, 1.3, GREEN, lift=.05), caja(429.5, 4.7, .5, .06, .45, AMARILLO, lift=.65), bolardo(429.5, 4.7, .7, GRIS, .03)
bolardo(321.3, -9.9, 2.9, ('Metal', '5d4f45'), .035), caja(321.3, -9.9, .05, .62, .36, ('Metal', '2f3336'), lift=2.5), caja(321.27, -9.9, .05, .5, .22, ('Metal', 'd6d6d0'), lift=2.57)
scene.counts['señales'] += 1

if __name__ == '__main__':
    scene.build('Calle José de la Cruz Herrera in Obarrio from 130 m south of Calle 50 to Avenida Samuel Lewis: roadway, walks, lawns, courts, planting and furniture. '
                'Centre lines and outlines are mapped. Kerbs, paint, floors and furniture are placed from open street panoramas; heights and planting sizes are estimates.', 125000, 5000, 20)
