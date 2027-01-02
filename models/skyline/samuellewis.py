# SPDX-License-Identifier: GPL-3.0-or-later
"""Obarrio · Avenida Samuel Lewis, from the round tower near Calle Gerardo Ortega to about 500 m east.

Mapped (OpenStreetMap): centre lines, side streets, service ways, building outlines.
Measured on open street panoramas, stations 217 to 710: kerbs, lanes, width changes, arrows, covers, walks, beds, lawns,
poles, signals, trunks, walls and posts. The cameras were set together from mapped building corners, shared marks and
lane lines. Places hold to about 1.5 m along the avenue and 0.7 m across it near a camera, less far from one.
Estimated: every height, crown and planting size, the floor hidden by parked cars, courts more than 12 m from the
avenue, side streets beyond their corners and the far end of the wires at Avenida 3 A Sur.
Poles, lights, wires, signs, posts, trees and covers stand only where a photo shows them. Signs and boards are blank.

Station s runs east along the mapped way, in the direction of travel. v is the offset from it, right (south-east) positive.
"""
from bisect import bisect_right
from functools import cache
from math import atan2, ceil, cos, hypot, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, MultiPoint, Point, Polygon, get_parts, prepare, voronoi_polygons  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, polygons, shift, smooth  # noqa: E402
from street_section import merge  # noqa: E402

scene = Scene(__file__, 604)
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


VIA = Axis([tuple(p) for p in scene.data['w37959103']['points']])
INICIO, FIN = 195, 703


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


# Section: kerbs, and the asphalt between the worn concrete strips ----------------------------------------
L = Linea((195, -4.6), (256, -4.6), (274, -4.9), (300, -4.9), (311, -4.5), (327, -5), (328.3, -5.6), (337, -5.6), (339.5, -1.6), (378, -1.5), (393.9, -1.5), (394, -4.9), (430, -4.7),
          (436, -6.2), (452.9, -6.3), (453, -1.6), (480, -1.4), (500, -1.2), (512, -1.2), (520, -1.6), (538, -1.8), (553, -1.2), (556.5, -1), (562, -4.9), (583, -4.8), (630, -4.9), (648, -.9), (703, -.9))
R = Linea((195, 4), (225, 7.8), (235, 7.6), (262, 7.1), (275, 7.4), (303, 7.8), (327.5, 8.1), (342, 8.2), (346, 9.8), (350, 10.7), (372, 10.8), (382, 10.6), (391, 10.2), (404, 10.4), (404.6, 11.3), (434, 11.2),
          (435.5, 10), (452.9, 10), (453, 5.7), (503, 5.3), (604, 5.2), (606, 8.2), (615, 7.5), (629, 6.7), (648, 6.1), (664, 6.1), (671, 5.6), (703, 5.4))
MEDIO = Linea((195, 1.5), (300, 1.5), (344, 1.8), (380, 2), (703, 2))         # the lane line between the two through lanes
BOCAS = {
    'Ortega': [(258.5, 0), (258.5, -4.7), (260.6, -6), (261.3, -8.5), (261, -14), (260.7, -24), (268, -24), (270.9, -11), (272.2, -7.5), (274.8, -4.9), (275, 0)],
    'Morales': [(378, 0), (378, -1.5), (380.5, -4), (382.8, -8.5), (383.5, -13), (380.4, -24), (387.8, -24), (391, -12), (393.3, -6.5), (394.5, -4.9), (395, 0)],
    'Herrera norte': [(443.2, 0), (443.4, -6.3), (444.6, -10), (445, -24), (452.1, -24), (451.6, -9), (452, -5), (454, -1.6), (455, 0)],
    'Herrera sur': [(443, 0), (442.6, 10), (444.2, 12), (444.8, 24), (451.8, 24), (451.4, 11), (452.4, 7.6), (455, 5.7), (455, 0)],
    '54 norte': [(537.5, 0), (537.8, -1.8), (540.2, -3), (541.5, -5.5), (542.3, -10), (542.3, -24), (549.5, -24), (549.5, -6), (550.4, -3), (553, -1.2), (553.5, 0)],
    '54 sur': [(541.3, 0), (541.3, 9), (542, 12), (542.3, 24), (549.5, 24), (549.5, 10), (550.3, 7.2), (552.6, 5.2), (553, 0)],
    '55 norte': [(629.5, 0), (630.5, -4.9), (634, -6.5), (635.9, -10), (636.4, -24), (643.6, -24), (644.2, -7), (645.5, -3.2), (648.5, -.9), (649, 0)],
    '55 sur': [(629.5, 0), (630.5, 6.7), (635.2, 6.95), (637.6, 9), (638.3, 12), (638.6, 24), (643.2, 24), (643, 12.5), (644, 9), (647, 6.5), (649, 6.1), (649, 0)]}
# Corner of Avenida 3 A Sur, in map metres because the avenue bends here: kerb of the side street's far side, then the rounded nose.
SUR = [P(195, 0), P(195, 8.5), (-467.9, -1519.2), (-461.6, -1518.2), (-459.6, -1516.9), (-457.7, -1515.4), (-455.8, -1514.6), (-454.1, -1513.3), (-452.1, -1511.5), (-450.1, -1509.2), (-448.3, -1506.6), (-446, -1503.6), (-443.5, -1500), (-441.5, -1494.5), (-439.3, -1488.5)]
NARIZ = [(-434.1, -1493.3), (-434.8, -1499), (-436.2, -1505), (-438.4, -1509.8), (-441.2, -1513.3), (-444.1, -1516.2), (-445.8, -1518), (-446.7, -1519.3), (-447.4, -1520.8), (-447.5, -1522.2), (-447.3, -1523.6), (-446.6, -1525), (-445.5, -1526.2), (-444, -1527.2), P(227.5, 7.4), P(232, 7.5), P(238, R(238)), P(244, R(244))]


def curva(pts, rounds=2):
    """Round the corners of a measured line. Both ends stay."""
    for _ in range(rounds):
        pts = [pts[0], *[(a[0]*(1-f)+b[0]*f, a[1]*(1-f)+b[1]*f) for a, b in zip(pts, pts[1:]) for f in (.25, .75)], pts[-1]]
    return pts


SUR, NARIZ = curva(SUR[:1]+SUR[1:], 1), curva(NARIZ)
VADO = merge(*[LineString(g).buffer(.01) for g in ([(-437.8, -1508.7), (-443.4, -1515.5)], [P(597.5, -12), P(597.5, -20)])])        # dropped edges: a drive, the car court
ISLOTE = poly((585.2, -10.9), (585.6, -10.3), (589.3, -10.3), (589.3, -11.5), (585.6, -11.5))                 # barrier island in the court
PATIO = poly((576.8, 0), (577, -4.9), (578.4, -6.8), (581.2, -8.9), (582.2, -10.6), (582, -20.5), (597.5, -20.5), (597.5, -8.6), (586, -8.6), (584.5, -8), (583.7, -7), (583.8, -5.9), (584.6, -5.1), (585.8, -4.8), (586, 0))   # way into the car court, west of the lawn nose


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
bocas['Tres A Sur'] = Polygon([*SUR, *NARIZ, P(244, 0), P(230, 0), P(220, 0)]).buffer(0)
solid = scene.buildings
muros_ = solid.buffer(-.05, join_style='mitre')
free = scene.frame.difference(muros_)
trunk = corte(L, R, INICIO, FIN)
# Kerbs turn in an arc at each corner. Steps of the main kerb line stay as they are.
mouths = merge(*bocas.values(), PATIO.difference(ISLOTE))
open_ = merge(trunk, mouths)
arcs = merge(*[g for g in polygons(open_.buffer(1.8, 6).buffer(-1.8, 6).difference(open_)) if g.distance(mouths.boundary) < .1 and g.area < 6]).difference(ISLOTE)
road = merge(open_, arcs).intersection(free)
road = merge(*[g for g in polygons(road) if g.area > 5])

# Depth of the floor on both sides, as far as photos reach or to the building outlines.
FONDO_I = [(195, 210, -9), (210, 253, -13.9), (253, 262, -16), (262, 305, -18), (305, 337, -15.2), (337, 384, -12.6), (393, 434.5, -17.8), (434.5, 445, -18), (451, 480, -18.2), (480, 507, -20), (507, 542, -19.7),
           (549, 560, -19.5), (560, 574.7, -13.4), (574.7, 637, -21.4), (643, 671.4, -7.2), (671.4, 678, -17), (678, 694.5, -16.3), (694.5, 703, -15)]
FONDO_D = [(231, 245, 17), (245, 262, 18), (262, 271.5, 17.2), (271.5, 330, 22), (330, 345.5, 22), (345.5, 391, 13.3), (391, 405, 16.5), (405, 434, 15), (434, 445, 18), (451, 496, 18), (496, 537, 12.2), (537, 543, 17), (549, 581, 16.8),
           (581, 639, 20.5), (642, 673, 18.8), (673, 703, 19)]
returns = merge(*[g.buffer(2.2, join_style='mitre') for g in bocas.values()]).intersection(corte(-24, 24, 240, 703))
esquina = merge(Polygon([P(222, 0), P(231.2, 0), P(231.2, 16.5), P(245, 16.5), (-422.8, -1522), (-422.6, -1510), (-428.5, -1497.5), (-434, -1493.2), (-446, -1510), (-449, -1520)]),
                Polygon([(-474, -1514.5), (-472, -1508.6), (-464, -1506.5), (-457, -1501.5), (-451, -1496.5), (-444.5, -1488.5), (-439.2, -1488.4), (-441, -1498), (-446.5, -1510.5), (-453, -1516), (-459, -1520), (-466, -1520.5), (-474, -1517)]))
zone = merge(*[corte(0, v, a, b) for a, b, v in FONDO_I+FONDO_D], returns, esquina)
walk = zone.intersection(free).difference(road)
walk = walk.buffer(-.2, join_style='mitre').buffer(.2, join_style='mitre')
walk = merge(*[g for g in polygons(walk) if g.area > 3 and g.distance(road) < .1]).difference(merge(road, solid))

# Heights ---------------------------------------------------------------------------------------------------
# Places where the floor comes down to the roadway: side, stations.
BAJADAS = [(-1, 232.5, 250), (-1, 296, 309), (-1, 314.8, 327.6), (-1, 340.5, 379), (-1, 397.5, 402), (-1, 431, 443), (-1, 479, 483.3), (-1, 502, 513.5), (-1, 665, 671.6), (-1, 674, 696.5),
           (1, 256.6, 262.2), (1, 281.6, 290.4), (1, 329, 336.4), (1, 343.8, 348.6), (1, 383.6, 386.6), (1, 391.6, 404.2), (1, 415.4, 419.4), (1, 429, 441.5), (1, 477, 502.5), (1, 531, 538.3), (1, 571.6, 604.6), (1, 664.6, 670.4), (1, 677, 686)]
RIBBON = .32+.015*7
rim = {k: LineString([P(*q) for q in pts if abs(q[1]) == 24][:2]) for k, pts in BOCAS.items()}
rim['Tres A Sur'] = LineString([SUR[-1], NARIZ[0]])
rim['oeste'], rim['este'] = LineString([P(INICIO, -5), P(INICIO, 9)]), LineString([P(FIN, -2), P(FIN, 6)])
rims = merge(*[g.buffer(.01) for g in rim.values()])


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
    d = VADO.distance(Point(x, z))
    if d < 3:
        y = min(y, WALK-(WALK-ROAD-.025)*(1-smooth((d-.6)/2.2)))
    return scene.ground(x, z)+y


scene.road_y, scene.walk_y = calle, acera
drop_zone = merge(*[corte(R.mas(-.1), R.mas(3.1), a-1.4, b+1.4) if k > 0 else corte(L.mas(.1), L.mas(-3.1), a-1.4, b+1.4) for k, a, b in BAJADAS], VADO.buffer(3))
scene.detail = merge(drop_zone, rims.buffer(5.2)).intersection(merge(road, walk).buffer(.5))
prepare(scene.detail)

# Finishes ----------------------------------------------------------------------------------------------------
TAR, OLD = ground_('505154', 'asphalt'), ground_('5d5d5f', 'asphalt')
PATCH, LITTER = ground_('434447', 'asphalt'), ground_('75695d', 'asphalt')
WORN, PALE, GREY, DARK, CLEAN, COURT = [ground_(c, 'broom') for c in ('938e84', 'a89f90', '8b8780', '7a7771', '9f9b92', '9a958b')]
# Old seamless surfaces: worn shoulders, patched drives and crumbling edges.
VIEJO, CLARO, SUCIO, ROJIZO, ROTO, GASTADO = [ground_(c, 'asphalt') for c in ('87847d', '928f88', '6e6c67', '89817a', '64615c', '827f78')]
PLATE, DUSTY, LLANO, CREMOSO = ground_('aaa393', 'slab'), ground_('a2947f', 'slab'), ground_('98917f', 'asphalt'), ground_('b0a48c', 'asphalt')
BRICK, TERRA, FLAG, HATCH, MOON = ground_('95796b', 'paver'), ground_('9c7361', 'paver'), ground_('a39d92', 'block'), ground_('979389', 'paver'), ground_('a69f92', 'paver')
LAWN, DRY, THIN = ground_('5a7434', 'grass'), ground_('687540', 'grass'), ground_('6d6846', 'grass')
GRAVA = ground_('87786a', 'asphalt')
SOIL, EARTH, MULCH = ground_('6f5a40', 'soil'), ground_('8b745e', 'soil'), ground_('5f4d3d', 'soil')
KERB, YELLOW, WHITE, BLUE, GASTADA = ground_('a19b8f'), ground_('bd9439'), ground_('dbd9d0'), ground_('4a6f9a'), ground_('807f7b')
RUBBLE, STONE = ground_('6a655c', 'block'), ground_('5d574e', 'asphalt')
CRACK = ground_('57534c')
JOINT, GRATE, IRON, COVER, ROSE = ground_('6f6b63'), ground_('57534d', 'grate'), ground_('565452', 'grate'), ground_('a39e92', 'broom'), ground_('7d5547', 'broom')
NEGRO, GRIS, ACERO, AMARILLO = ('Metal', '202224'), ('Metal', '8f9496'), ('Metal', 'b4b9ba'), ('Metal', 'd0a02c')
CONC, CAL, CREMA, OSCURO = ('Concrete', 'a29c8f'), ('Concrete', 'd5d1c6'), ('Concrete', 'e9dcbd'), ('Concrete', '55504a')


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
franjas = merge(corte(-1.5, -6.6, 394.2, 443.4), corte(5.3, 12, 394.2, 442.9))     # worn concrete beside two lanes of asphalt
parches = [(PATCH, merge(mancha(392, 7.9, 3, .9, .25), poly((487.8, 6.4), (494, 5.6), (494, 6.9), (488, 7.5)), poly((331, 6.7), (332.6, 6.7), (332.6, 9.2), (331, 9.2)))),
           (ROJIZO, merge(rota(396.6, 7.6, 2.4, 1.3), rota(402.4, 6.9, 1.8, .9), rota(400.6, 9.1, 1.5, .5))),
           (CLARO, merge(rota(399.9, 7.6, 2.2, 1.1), rota(408, 8.5, 2.4, .9), rota(397.5, -3.2, 2, 1.3), rota(411, -3, 2, .7), rota(418, 10, 2.6, 1), rota(440.6, 7.6, 2.3, 1.6), rota(424.5, 7.2, 1.7, .9))),
           (SUCIO, merge(rota(436.4, -3.6, 2.6, 1.6), rota(436.9, 8, 2.2, .8), rota(405, -3.9, 2.2, .7), rota(423, -4, 3, .6), rota(426, 9.6, 2.6, .8), rota(432.4, 7.1, 1.6, .7), rota(413, 6.4, 1.7, .6))),
           (GASTADO, merge(corte(-1.5, -2.6, 404, 431), corte(5.3, 6.4, 420, 436)))]
gutter = walk.buffer(.38).intersection(corte(-1.6, -9, 538, 543.5))                 # pale gutter round the corner of Calle 54
pintar(firme, road, [(c, g.intersection(merge(franjas, corte(4, 9.9, 329, 395), corte(4, 8, 486, 496)))) for c, g in parches]+[(VIEJO, merge(franjas, gutter)),
       (LITTER, merge(LineString(NARIZ).intersection(Polygon([(-450.5, -1530), (-440, -1531), (-440, -1525), (-445.5, -1518.3), (-450.5, -1518.3)])).buffer(.75, cap_style='flat'), corte(Linea((603, 5.25), (606, 5.9), (630, 5.6)), 9, 603, 632))), (OLD, merge(corte(Linea((330, 6.4), (345, 6.8), (360, 7.6), (378, 8), (394, 7.4)), 12, 330, 394.2), corte(-1.5, -6, 339.6, 343)))],
       TAR, calle, fine=scene.detail)
edges = merge(walk, solid).buffer(.06)
riser(firme, TAR, road.boundary.difference(edges), lambda x, z: scene.ground(x, z)-.1, calle)

# Walks, beds and courts ----------------------------------------------------------------------------------------------
yellow = merge(corte(-4, -9, 290.5, 296.5), corte(5, 9, 280.6, 281.6), corte(-.5, -8, 549, 554), corte(4, 9, 548.5, 571.5), corte(-4, -8.3, 583, 634), corte(-10, -12, 585, 589.5), corte(4, 14, 642, 664.8))
yellow = yellow.difference(merge(*[corte(-14, 15, s, s+rng.uniform(.3, 1.1)) for s in (540+i*3.7+rng.uniform(0, 2) for i in range(34))]))       # worn paint
ring = walk.difference(walk.buffer(-.16, join_style='mitre')).intersection(road.buffer(.22, join_style='mitre'))
flush = merge(*[corte(R.mas(-.2), R.mas(1), a, b) if k > 0 else corte(L.mas(.2), L.mas(-1), a, b) for k, a, b in BAJADAS], VADO.buffer(1))
soft = merge(corte(-1, -3.2, 355, 377.8), poly((376, -1), (384, -1), (384.6, -12), (379, -12)), corte(9.5, 12, 434.5, 441.5))                                                # bare ground meets the asphalt without a kerb
pintar(bordes, ring.difference(soft), [(YELLOW, yellow.difference(flush)), (WHITE, corte(-5.5, -12, 259.5, 262)), (ROTO, corte(-.8, -1.5, 664.6, 697)), (WORN, flush), (RUBBLE, corte(-1, -3, 453.5, 479))], KERB, acera, fine=scene.detail)
edge = walk.boundary.intersection(road.buffer(.06))
roto = corte(-1, -3, 453.6, 479)
for color, part_ in ((YELLOW, edge.intersection(yellow)), (RUBBLE, edge.intersection(roto)), (KERB, edge.difference(merge(yellow, roto)))):
    riser(bordes, color, part_, lambda x, z: calle(x, z)-.03, acera)
floor = walk.difference(ring.difference(soft))

VERDE = [  # lawns and verges
    corte(-4.7, -8.6, 211.5, 229.3), poly((250.6, -4.7), (258.3, -4.7), (260.6, -6.6), (260.6, -12), (258.8, -12.5), (251, -7)), corte(L, L.mas(-.95), 276, 288), poly((288, -4.8), (294.6, -4.8), (296, -6.6), (296.4, -9), (294.4, -14), (289, -17.5), (288, -17.5)),
    corte(-5.2, -9.3, 341, 356.5), corte(-6.1, -9.3, 356.5, 381), poly((376.5, -3.4), (379.6, -3.6), (382.2, -8.6), (382.2, -11.6), (376.5, -9)), corte(-9.6, -16.8, 397.4, 403), corte(L, L.mas(-.95), 402.6, 430), poly((433.4, -9.4), (439, -9.4), (439, -16.5), (433.4, -16.5)),
    corte(-2.7, -4.1, 453.5, 479), poly((452, -4), (454, -2.7), (454, -6.4), (452, -6.4)), poly((483.6, -1.4), (500, -1.2), (501.3, -2), (501.5, -8), (483.6, -7.6)),
    poly((512.2, -8.6), (513.6, -6), (516.8, -1.5), (537, -1.7), (538.1, -2.6), (538.1, -9.6), (514.4, -10.2)), poly((549.7, -10.5), (549.7, -4), (551, -1.9), (553.7, -1.2), (553.7, -6.6), (552.4, -10.5)), poly((583, -5), (602.6, -5), (602.6, -7.1), (583, -7.2)), corte(-5, -7.1, 604.8, 631),
    poly((697.4, -1.2), (703, -1.2), (703, -8), (700, -6.5)), poly((647.3, -1.3), (651, -1.1), (651, -3.4), (646.9, -3.6)), corte(-1.1, -4.9, 658.4, 664.4),
    poly((392.9, -8), (394.8, -5.6), (397.2, -5.1), (397.2, -9.2), (396.5, -13), (392.6, -13), (389.8, -20), (396.4, -20), (396.4, -23), (388.9, -23), (391.6, -13)),
    LineString(NARIZ).buffer(1.45).intersection(Polygon([(-449.5, -1523.5), (-446.6, -1523.3), (-438, -1527.6), P(239, 9.3), P(239, 7), P(226, 7)])),
    Polygon([(-446.7, -1520), (-445.6, -1520.5), (-443.1, -1518.4), (-440.5, -1516.5), (-440.2, -1515.5), (-441.7, -1515.3), (-444.4, -1517), (-445.8, -1518.5)]),
    Polygon(curva([(-440.2, -1525.3), (-443.9, -1524.1), (-444.6, -1522.5), (-442.1, -1521.9), (-440.4, -1519.5), (-437.3, -1517.3), (-433.3, -1518), (-437.6, -1521.7), (-440.2, -1523.1), (-440.2, -1525.3)])),
    Polygon([(-432.6, -1505.6), (-428.8, -1506.2), (-426.2, -1503.4), (-430, -1496.6), (-432.6, -1499)]), Polygon([(-431.5, -1510.9), (-425.6, -1512.6), (-425, -1508.6), (-430.6, -1507.8)]),
    Polygon([(-458.9, -1516.1), (-455.9, -1514.5), (-454.7, -1513.2), (-456, -1512.1), (-459.6, -1515)]), Polygon([(-453.2, -1511.8), (-450.6, -1509.1), (-449.8, -1507.4), (-450.9, -1507), (-454.3, -1510.3)]), corte(R, R.mas(.7), 248.8, 255), corte(R, R.mas(.55), 263, 280.5), mancha(268.6, 11.4, 1.3, .7), corte(R, R.mas(.45), 302, 327.6),
    poly((337, 8.4), (342, 8.4), (343.4, 9.9), (340.5, 11), (337, 10.9)), corte(R, R.mas(.35), 455, 486), poly((502.9, 5.3), (531, 5.2), (530.6, 7.2), (503.6, 7.2)), poly((551, 7), (552.6, 5.3), (571, 5.2), (571, 6.4), (552, 6.6)),
    mancha(610.6, 11.4, 4.6, 2.3, .25), mancha(620.6, 12.2, 4.4, 1.8, .25), mancha(627.6, 10, 3.6, 1.5, .25), mancha(616.5, 16, 4, 1, .25), poly((631.5, 7.3), (635.2, 7.6), (636.9, 9.3), (637.5, 12), (637.8, 15), (631.5, 15)).difference(poly((632, 8.3), (632.6, 10.2), (632.8, 11.6), (632.8, 15.2), (633.6, 15.2), (633.7, 11.6), (633.3, 9.9), (632.7, 8.2))), corte(R, 9.4, 648, 664.4), poly((643.3, 14), (644, 9.2), (648, 6.2), (648, 14)), corte(R, 7.9, 686.5, 697.2), corte(R, R.mas(.6), 699.5, 703)]
verde = merge(*VERDE).intersection(floor)
FRANJA = poly((681.7, -6.8), (683.8, -6.5), (685.6, -5.85), (688.6, -5.7), (691.9, -4.95), (692.1, -5.7), (688.8, -6.6), (685.8, -6.9), (683.8, -7.5), (681.8, -7.8))                        # planted strip of the clinic court
TIERRA = [(MULCH, FRANJA), (GRAVA, mancha(364.6, -3.7, 8.4, 2.3, .13).intersection(corte(-1.5, -6.6, 340, 379.5))), (EARTH, merge(mancha(366, -3.6, 9.4, 2.5, .12), mancha(376.6, -4, 2.3, 2.3), mancha(498, -3, 1.9, .9)).intersection(merge(corte(-1.5, -6.6, 340, 379.5), verde))),
          (THIN, merge(corte(R, R.mas(.7), 263, 280.5).difference(merge(mancha(266, 7.6, 1.6, .5), mancha(274, 7.8, 2, .5))), corte(R, R.mas(.45), 304, 325), corte(-5.5, -7, 396, 400))), (DRY, merge(mancha(347, -6.4, 4.5, .9), mancha(364, -6.8, 7, .8), mancha(415, -5.3, 6, .4), mancha(613, 11, 4, 2), mancha(624, 10.6, 3.4, 1.8), mancha(487, -4, 2, 2), mancha(656, 7.6, 4, .7)).intersection(verde))]
CANTEROS = [  # raised beds: shape, wall height, wall colour, soil
    (Polygon([(-434.2, -1524.3), (-437.3, -1521.8), (-432.8, -1518), (-428.4, -1519.5), (-430.6, -1522)]), .26, CAL, LAWN),
    (poly((231.4, 11.5), (246.3, 10.9), (246.3, 14.2), (231.4, 14.6)), .38, CAL, MULCH), (poly((246.9, 9.7), (249.2, 9.7), (247.9, 15.6), (246.9, 15.6)), .16, CAL, SOIL), (poly((250.9, 9.7), (254.9, 9.7), (255.6, 15.6), (249.6, 15.6)), .16, CAL, SOIL),
    (ovalo(296, 12.2, 5.4, 2.7), .2, ('Concrete', 'cfa02d'), SOIL), (poly((325, 10.5), (328.8, 9.8), (329.5, 11.2), (329.5, 15.6), (325, 15.6)), .2, ('Concrete', 'cfa02d'), SOIL), (poly((339.9, 12.6), (343.1, 13.45), (343.1, 17.6), (339.6, 17.6)), 2.05, CREMA, SOIL),
    (poly((452.4, 9.4), (456.9, 8.2), (456.9, 15), (452.2, 15)), .14, CONC, SOIL), (poly((486.3, 10.4), (492.8, 8.5), (495.9, 8.5), (495.9, 13.6), (486.3, 13.6)), .2, ('Concrete', 'cfa02d'), SOIL), (poly((538.4, 10.3), (540.3, 10.1), (541, 11.2), (541, 16), (538.4, 16)), .25, CAL, SOIL),
    (corte(-11.6, -12.6, 564.6, 567.4), .55, CAL, SOIL), (poly((577.1, -12.6), (581, -10.3), (581.6, -11.3), (577.7, -13.6)), .75, OSCURO, SOIL), (poly((649.5, -5.5), (665, -5.5), (665, -6.9), (649.5, -6.9)), .36, ('Concrete', '35363a'), SOIL), (poly((627, -7.7), (633, -7.9), (633, -9.5), (627, -9.3)), .18, CONC, SOIL),
    (poly((670.9, 7.8), (673.8, 7.5), (675.3, 8.6), (675.3, 12.6), (670.7, 12.6)), .16, CAL, DRY), (poly((663.1, 9.9), (665.4, 8.7), (666.8, 10), (666.4, 13.6), (663.4, 13.4)), .16, CAL, DRY), (poly((452.3, -6.7), (456.3, -6.7), (456.3, -17.4), (452.3, -17.4)), .12, CONC, MULCH),
    (poly((592.3, 18.6), (602.4, 14.8), (603, 16.2), (593, 20)), 1.05, OSCURO, SOIL), (Polygon([(-440.2, -1522.9), (-439.1, -1524.7), P(231.25, 11.6), P(231.25, 14.6), (-437.5, -1522.2)]), .85, CAL, MULCH)]
CANTEROS = [(g.intersection(floor), *rest) for g, *rest in CANTEROS]
canteros = merge(*[c[0] for c in CANTEROS])
desgaste = corte(-.8, Linea(*[(664.6+1.7*i, -2.4+rng.uniform(-.5, .5)) for i in range(20)]), 664.6, 697)                 # crumbling edge of the old roadway
LOSAS = [  # paving, first match wins
    (WHITE, corte(8.55, 8.72, 503.8, 531)), (ROTO, merge(corte(-1.4, -2.8, 453.5, 479), desgaste)), (MOON, merge(*[ovalo(s, -7.6, a, b).intersection(corte(0, -7.6, 550, 590)) for s, a, b in ((557.2, 1.3, .9), (567.4, 2.5, 1.1), (573.6, 1.15, .9), (578.2, .8, .8))], poly((553.9, -1.2), (556.3, -1.6), (557.6, -3.4), (557.6, -6.6), (553.9, -6.6)))),
    (BRICK, corte(8.2, 11.6, 457, 477)), (HATCH, corte(7.1, 8.55, 503, 531)), (VIEJO, corte(9, 14.2, 391.8, 404.8)), (FLAG, merge(poly((249.3, 9.5), (250.8, 9.5), (249.5, 15.7), (248, 15.7)))), (BLUE, corte(-11.7, -13.3, 572.6, 577.2)), (TERRA, corte(-11.8, -13.4, 565.4, 579)), (CREMOSO, corte(-11.6, -13.4, 556.5, 565.4)),
    (GREY, merge(corte(-5, -11.8, 556.5, 583), corte(-4.1, -6.5, 453.5, 479))), (CLEAN, merge(corte(5.9, 7.9, 697, 703), corte(6, 7.8, 454.5, 487), corte(-7, -8.6, 583.5, 634))), (TAR, merge(corte(-8.4, -18, 403.4, 433), corte(-8.5, -21.4, 597.4, 634), corte(6.4, 8.6, 552, 571))),
    (PATCH, merge(mancha(440.4, 7.6, 1, 1))), (SUCIO, merge(corte(8.8, 12.2, 499, 531), corte(5, 19, 571.5, 592), corte(-5, -9.4, 433, 436.4), corte(6, 17, 664, 671))), (VIEJO, corte(8, 13, 434, 442.9)), (ROJIZO, merge(mancha(594, 8.6, 3.4, 2, .3), mancha(580, 10.6, 4, 2, .3))), (CLARO, corte(5, 20, 592, 606)),
    (PALE, merge(corte(-5, -18, 296, 327), corte(-1, -20, 500, 514.5), corte(-9, -19.7, 514.5, 543), corte(-5, -14, 244, 251), corte(8, 19, 697, 703), corte(5.3, 12.5, 497, 503), corte(-6, -20, 436.4, 445))), (PLATE, merge(corte(-7.4, -20, 480, 502), corte(8, 24, 281, 303), corte(8, 22, 329, 337), corte(11.6, 18, 457, 486.5), corte(6.4, 17, 553, 571))),
    (GASTADO, merge(corte(-1, -17, 664, 697), corte(5, 18, 671, 697))), (CLARO, merge(Polygon([(-444.6, -1516.7), (-440.3, -1515.1), (-438.2, -1517.3), (-433, -1517.7), (-428, -1519.2), (-423, -1519), (-423, -1514.9), (-436.2, -1511.2), (-437.3, -1508.6)]))), (ROTO, merge(*[Polygon([(x+a*cos(k), z+b*sin(k)) for k in (0, .9, 1.7, 2.8, 3.9, 5)]) for x, z, a, b in ((-446.4, -1522.4, .55, .9), (-445.9, -1521.1, .5, .5), (-441.5, -1520.6, .9, .45))])), (VIEJO, Polygon([(-475.7, -1520.6), (-474.6, -1511.5), (-464.3, -1508.1), (-457, -1515.5), (-461.4, -1519.5)])), (LLANO, corte(8.6, 20.5, 606, 639)), (COURT, merge(corte(-6.5, -18, 456, 480), corte(9.9, 24, 303, 325))), (WORN, merge(corte(-1, -10, 339, 357), corte(-5, -18, 394, 403), corte(8, 17, 256, 272), corte(-.9, -7.2, 646, 665), corte(7, 20.5, 606, 639)))]
paved = floor.difference(merge(canteros, verde, *[g for _, g in TIERRA]))
pintar(aceras, paved, LOSAS, GREY, acera, fine=scene.detail)
garden = scene.part('Suelo', 'Near Jardines')
cesped = lambda x, z: acera(x, z)+.012  # noqa: E731
vivo = merge(verde, *[g.intersection(floor) for _, g in TIERRA]).difference(canteros)
pintar(garden, vivo, TIERRA, LAWN, cesped, fine=scene.detail)
riser(garden, SOIL, vivo.boundary, lambda x, z: acera(x, z)-.04, lambda x, z: cesped(x, z)+.004)                          # no slit between lawn and paving
lay(garden, ground_('8a7f70', 'soil'), merge(vivo.boundary.buffer(.09), canteros.boundary.buffer(.09)).intersection(floor), acera, offset=-.02)     # earth just under every planted edge
lay(aceras, GREY, merge(corte(-12.2, -12.8, 337.3, 367), corte(-12.9, -13.6, 559.9, 574.8), corte(-13, -18.6, 574.2, 574.9)), acera, offset=-.02)       # under the joint with two fronts that samuelnorte sets back
riser(aceras, KERB, walk.boundary.difference(merge(road, solid.buffer(.12)).buffer(.06)), lambda x, z: scene.ground(x, z)-.2, acera)
riser(aceras, KERB, walk.boundary.intersection(solid.buffer(.12)), lambda x, z: scene.ground(x, z)-.1, acera)

# Plain underlay for the middle and far levels.
for name, size, drop in (('Mid Base', 5, -.07), ('Base lejana', 20, -.26)):
    under, flat = scene.part('Suelo', name), lambda x, z: scene.ground(x, z)+ROAD
    inner = merge(*[g for g in polygons(verde.buffer(-.4)) if size < 9 or g.area > 50])     # the far level drops small lawns, so the walk runs on below them
    for color, shape, height in ((TAR, (road if size < 9 else merge(road, ISLOTE)).difference(franjas), lambda x, z, d=drop: calle(x, z) if d > -.1 else scene.ground(x, z)+ROAD), (WORN, road.intersection(franjas), flat), (GREY, walk.difference(merge(inner, drop_zone)), lambda x, z: scene.ground(x, z)+ROAD+.05), (GREY, walk.intersection(drop_zone), lambda x, z: scene.ground(x, z)+ROAD),
                                 (LAWN, inner.difference(drop_zone), lambda x, z: scene.ground(x, z)+WALK)):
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


trazos(MEDIO, 211, 254, 7.9, 237.4, 3.2), trazos(MEDIO, 262, 328, 7.8, 304.2), trazos(MEDIO.mas(-3.25), 211, 250, 7.9, 237.4, 3.2), trazos(MEDIO.mas(-3.05), 270, 326, 7.8, 304.2), trazos(MEDIO.mas(3.15), 237, 253, 7.9, 237.4, 3.2), trazos(MEDIO.mas(3.15), 262, 328, 7.8, 304.2)
raya(MEDIO, 344.2, 349.6), trazos(MEDIO, 352, 436, 8.4, 352.6), trazos(MEDIO, 482, 538, 8.6, 520), trazos(MEDIO, 555, 628, 8.4, 558), trazos(MEDIO, 646, 703, 8.4, 644), raya(5, 341, 344), raya(5, 345, 371.6), trazos(5, 376, 393, 7, 376.6), trazos(-1, 557, 582, 8.4, 558.4)
BL = L.mas(.2)
raya(BL, 224, 257.6), raya(BL, 275, 327.8), raya(Linea((336.2, -4), (337.6, -2.6), (339.4, -1.42), (345, -1.3)), 336.2, 345), raya(BL, 345, 377.5), raya(-1.35, 395, 442), raya(BL, 455, 538), raya(Linea((556.6, -.8), (558, -2), (560, -3.9), (562, -4.6), (583, -4.5), (590, -4.55)), 556.6, 590), raya(BL, 649.5, 703)
BR = R.mas(-.28)
raya(BR, 244, 329.5), raya(Linea((330, 8), (342, 7.75)), 332.6, 342), raya(Linea((330, 6.4), (345, 6.8), (360, 7.6), (378, 8), (389, 7.35)), 330.2, 389, .24), raya(5.15, 405, 435), raya(Linea((455, 5.1), (503, 4.95)), 455, 530), raya(4.9, 553.5, 604), raya(Linea((606, 5.5), (626, 5), (629, 5.2), (631.5, 5.6), (633, 5.8), (634.5, 6.15), (635.8, 6.7), (636.7, 7.35), (637.2, 8)), 606, 637.2), raya(Linea((643.7, 9.4), (645.2, 7.2), (648, 5.55), (670, 5.3)), 643.9, 671), raya(5.1, 694, 703)
marca(poly((334.5, -1.38), (334.8, -1.52), (335.6, -1.56), (335.55, -1.4), (335.3, -1.33))), marca(poly((335.7, -1.42), (336, -1.45), (336.15, -1.56), (336.2, -1.38), (335.95, -1.33)))      # rests of the last dash of the left lane line
# Crossing and stop line at Calle Gerardo Ortega.
for v in (-4, -3.1, -2.15, -.35, .65, 1.6, 2.6, 3.6, 4.55, 5.5, 6.4):
    marca(poly((256.9, v), (260, v), (260, v+.42), (256.9, v+.42)))
marca(poly((254.3, -.5), (254.75, 1.5), (254.55, 4.5), (253.9, 6.9), (254.4, 7), (255.1, 4.5), (255.3, 1.5), (254.85, -.5)))


def flecha(s, v, turn=0, color=WHITE, d=(1, 0), size=5, height=calle):
    """Lane arrow whose tip lies at (s, v). d is its direction in (s, v), turn the side of a second branch."""
    k = size/5
    q = lambda u, w: (s+(d[0]*u-d[1]*w)*k, v+(d[1]*u+d[0]*w)*k)  # noqa: E731
    shape = poly(q(0, 0), q(-2, -.42), q(-2, .42)).union(poly(q(-1.9, -.1), q(-5, -.1), q(-5, .1), q(-1.9, .1)))
    if turn:
        shape = shape.union(poly(q(-4.6, 0), q(-3.6, .75*turn), q(-2.9, .75*turn), q(-2.9, .5*turn), q(-3.4, .5*turn), q(-4, 0))).union(poly(q(-3, .3*turn), q(-3, 1.0*turn), q(-1.9, .65*turn)))
    marca(shape, color, height)


flecha(237.5, -.1), flecha(237.8, 3.3), flecha(253, .2, -1), flecha(252.9, 3.3), flecha(316.8, .35), flecha(316.8, 3.25)
marca(poly((386.6, 6), (388.6, 6.3), (388.5, 6.8), (386.5, 6.5)))
flecha(332.2, 15.5, 0, YELLOW, (0, 1), 3.4, acera), flecha(335.2, 10.8, 0, YELLOW, (0, -1), 3.4, acera), flecha(286.6, 11.2, 0, YELLOW, (0, 1), 2.8, acera), flecha(481, -9.4, 0, YELLOW, (0, -1), 2.4, acera)
# Junction with Avenida 3 A Sur: stop line, hatched triangle, double line and two crossings.
def linea(pts, w=.13, color=WHITE):
    marca(LineString(pts).buffer(w/2, cap_style='flat', join_style='mitre'), color)


linea(curva([P(244, BR(244)), P(238, 7), P(233, 6.85), P(229, 6.8), (-444.4, -1527.8), (-445.8, -1527), (-446.9, -1526.1), (-447.7, -1525), (-448.3, -1523.7), (-448.4, -1522.4), (-448.2, -1521), (-447.7, -1519.7), (-447, -1518.4)]), .17)
linea([(-448, -1524.7), (-453.9, -1525.8)], .42), linea([(-446.9, -1517.9), (-450.9, -1515.3)], .45), linea([(-459.7, -1519), (-459.1, -1520.1)], .3)
fuera = [(-463, -1521.7), (-456.2, -1518.6), (-454.1, -1517.3), (-452.7, -1516.4), (-451.5, -1515.3), (-450, -1513.5)]
dentro = [(-453.9, -1526), (-454.1, -1523.5), (-453.8, -1521.5), (-453.3, -1519.4), (-452.8, -1518.4), (-452.1, -1517.3), (-450.9, -1515.3), (-449.8, -1513.6)]
isla = Polygon([*fuera, *reversed(dentro)]).buffer(0)
linea(fuera, .16, YELLOW), linea(dentro, .2, YELLOW), linea([(-463, -1521.7), (-457.4, -1524.2)], .13, YELLOW), linea([(-453.9, -1525.9), (-455.2, -1525.5)], .13, YELLOW)
marca(merge(*[LineString([a, b]).buffer(w/2, cap_style='flat') for a, b, w in (((-450.6, -1514.1), (-450.3, -1514.7), .3), ((-452, -1515.6), (-451.2, -1517.3), .5), ((-453.4, -1516.6), (-453, -1519.9), .5), ((-454.6, -1517.6), (-453.5, -1522.3), .48),
              ((-455.8, -1518.4), (-454.4, -1524.5), .42), ((-456.8, -1518.9), (-455.9, -1523.3), .36), ((-457.7, -1519.3), (-457.5, -1522), .32), ((-458.8, -1519.8), (-458.4, -1523.6), .3), ((-459.9, -1520.3), (-459.8, -1523.1), .28), ((-460.9, -1520.7), (-460.8, -1522.7), .26))]).intersection(isla), YELLOW)
eje = curva([(-449.9, -1513.5), (-446.7, -1508.8), (-441.2, -1502.6), (-438.4, -1496.5), (-436.7, -1490.9)])
for side in (-.13, .13):
    linea(list(LineString(eje).parallel_offset(abs(side), 'left' if side < 0 else 'right').coords), .1, YELLOW)
linea([(-450.6, -1511.4), (-452.4, -1513.4)], .12), linea([(-449.4, -1516.4), (-448.6, -1520.2)], .2, GASTADA)
for a, b in (((-455.1, -1517.7), (-457.3, -1519)), ((-455.3, -1517.1), (-457.6, -1518.6)), ((-455.7, -1516.6), (-457.8, -1518)), ((-455.9, -1516.2), (-458.1, -1517.6)), ((-456.2, -1515.7), (-458.1, -1517.1)), ((-456.6, -1515.4), (-458.1, -1516.5))):
    linea([a, b], .3)
for a, b in (((-448.7, -1520.5), (-449.3, -1523.3)), ((-449.6, -1519.7), (-450.3, -1522.6)), ((-450.5, -1519), (-451.4, -1522)), ((-451.5, -1518.3), (-452.3, -1521.5)), ((-452.4, -1518.1), (-453.1, -1521.1))):
    linea([a, b], .42)                                                                  # five bars, seen from behind
marca(Polygon([(-431.9, -1517), (-434.2, -1516.1), (-434.3, -1516.5), (-436, -1515.3), (-433.9, -1515.2), (-434, -1515.6), (-431.8, -1516.6)]), height=acera)
# Calle Jose de la Cruz Herrera, its last metres: left edge line, solid centre line and what is left of an arrow. They meet the paint of that scene.
linea([(-247.9, -1626.72), (-248.87, -1628.49), (-250.44, -1631.28), (-253.72, -1636.9), (-254.71, -1638.52)], .12), linea([(-246.52, -1629.92), (-247.89, -1632.48), (-250.9, -1638.14), (-253.48, -1643.01)], .12)
lay(pintura, WHITE, LineString([(-247.82, -1626.58), (-248.07, -1627.03)]).buffer(.06, cap_style='flat'), calle, offset=.014)     # across the joint
marca(Polygon([(-250.61, -1633.52), (-250.71, -1634.16), (-250.65, -1634.55), (-250.34, -1634.51), (-249.9, -1633.83), (-249.8, -1633.43), (-249.4, -1632.73), (-249.54, -1632.65), (-250.01, -1633.3), (-250.22, -1633.41)]), ground_('a3a29c'))
# Lines on the courts.
for s in (457.3, 461.3, 465.3, 469.3):
    marca(poly((s, -7.2), (s+.14, -7.2), (s+.14, -12), (s, -12)), WHITE, acera)
for s0, s1, step, v0, v1, lean in ((405, 432, 2.7, -12.5, -17, 1.4), (484, 497, 2.6, -11, -15.5, 0), (554, 570, 2.6, 11.5, 16, .9), (305.5, 324, 2.6, 13, 17.5, 0), (600, 626, 2.6, -14.5, -19, 0)):
    for i in range(int((s1-s0)/step)+1):
        s = s0+step*i
        marca(poly((s, v0), (s+.12, v0), (s+.12+lean, v1), (s+lean, v1)), YELLOW, acera)
marca(merge(*[mancha(s+rng.uniform(-.35, .35), v+rng.uniform(-.18, .18), rng.uniform(.1, .3), rng.uniform(.04, .1), .5) for s, v in ((541.2, -1.3), (542.4, -2.3), (543.6, -3.5)) for _ in range(5)]), ground_('98968f'))     # rests of a crossing at Calle 54
for a, b in (((281.9, 9.2), (284.6, 14)), ((281.9, 9.2), (283.5, 9.2)), ((283.5, 9.2), (285.6, 14)), ((282.6, 10.4), (284, 10.4)), ((283.4, 12), (284.8, 12)), ((284.6, 14), (285.6, 14))):
    marca(LineString([P(*a), P(*b)]).buffer(.07, cap_style='flat'), YELLOW, acera)
# Yellow kerbs inside the courts: the long one of the entrance, the half moons and the drop-off.
def cordon(pts, color=YELLOW, h=.14, w=.2):
    line = LineString([P(*q) for q in pts]).buffer(w/2, cap_style='flat').intersection(floor)
    lay(bordes, color, line, acera, offset=h)
    riser(bordes, color, line.boundary, lambda x, z: acera(x, z)-.03, lambda x, z: acera(x, z)+h)


cordon([(457, 9.6), (457, 8), (476.5, 7.95)], w=.28), cordon([(291.6, 8.1), (290.4, 9.2), (290.1, 11), (290.6, 12.6)], h=.16), cordon([(235.4, -12.8), (248.6, -12.8)]), cordon([(240.2, -12.6), (243.7, -8.7)]), cordon([(235.6, -9.6), (235.2, -12.6)])
cordon([(280.2, 8.6), (281, 10.4), (283, 13.8), (286.6, 18), (292, 21.5)]), cordon([(456.9, 8.2), (456.9, 15)], KERB)
for s, a, b in ((557.2, 1.3, .9), (567.4, 2.5, 1.1), (573.6, 1.15, .9), (578.2, .8, .8)):
    cordon([(s-a*cos(pi*i/8), -7.6+b*sin(pi*i/8)) for i in range(9)], w=.16, h=.1)
cordon([(556.4, -1.7), (557.6, -3.4), (557.7, -6.4)], w=.16, h=.08)
cordon([sv(-436, -1511.2), sv(-430, -1512.9), sv(-423.8, -1514.6)], w=.25), cordon([(680.5, 12), (697, 11.2)], w=.25), cordon([(566.6, 11.2), (571, 11.2)], w=.2), cordon([(697.2, -1.6), (699.6, -6.4)], w=.2)
for pts in ([(483.55, -1.5), (483.55, -7.6), (501.4, -8), (501.4, -2.4), (500, -1.35)], [(537.9, -9.6), (514.4, -10.2), (512.2, -8.6), (513.6, -6), (516.5, -1.8)], [(502.9, 7.2), (530.6, 7.2)], [(402.6, -5.9), (430, -5.7)], [(403.2, -8.2), (432.6, -8.2)], [(288, -5.9), (276, -5.9)], [(453.5, -4.2), (479, -4.1)], [(686.5, 8), (697, 8)]):
    cordon(pts, KERB, .07, .14)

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


chapa(227, -4, .8, .6, IRON, calle, .016, .2), chapa(241.2, -3.75, 1.2, .8, IRON, calle, .016, .35), chapa(265.5, -1.4, 1, 1, IRON, calle, .016, .25), chapa(261.9, 6.2, .8, .9, IRON, calle, .016, .3), chapa(330.2, -.7, 1.4, .8, GRATE, calle, .016, .75)
chapa(386, 6.2, .6, .6, IRON, calle, .016, .3), chapa(240.6, 6.3, 1, 1.5, GRATE, calle), chapa(241.8, 6.3, 1, 1.5, GRATE, calle), chapa(242.6, -7.7, 2.2, 1.6, COVER), chapa(242.6, -7.7, 1.3, .9, IRON, lift=.03)
redonda(396.4, 8.3, .42, calle, 1.1), redonda(443.4, 6, .4, calle, .95), redonda(441.3, 6.6, .36, calle), redonda(436, 8.2, .32, calle), redonda(437.9, 9.6, .36, calle), redonda(435.4, 9.3, .36, calle), redonda(269.5, 9, .36), redonda(231.1, -6.4, .36), redonda(453.3, 9, .36), redonda(505.2, 10.6, .42, acera, 1.1), redonda(647.2, -3.5, .38)
redonda(670.7, -3.4, .34), chapa(669.1, -4, .75, .75, IRON), chapa(672.6, -4.3, .75, .65, ground_('6f86a0')), chapa(680, -4.5, 1.7, .9, IRON), chapa(508.5, -5.7, .65, .95, GRATE), chapa(528.4, -5.1, 1.9, 1.3, ground_('3f62a8'), cesped, .03), chapa(530.2, -3.3, 1.6, 1.2, COVER, cesped, .03), chapa(532, -4, .9, 1, ROSE, cesped, .03), chapa(538.6, -3.35, .9, .9, ground_('766a60', 'broom'))
chapa(550.5, -7.9, .8, .6, COVER, cesped, .03), chapa(550.3, -6.4, .75, .75, ROSE, cesped, .03), chapa(552.8, -3.6, 1.2, 1.1, COVER, cesped, .03), chapa(567.9, -9.2, .5, 1.2, ROSE), chapa(567.9, -7.4, .5, .9, ROSE), redonda(440.6, -8.3, .4, acera, 1), chapa(635.7, 9, .8, .6, COVER, cesped, .03), chapa(636.5, 12, .8, .7, COVER, cesped, .03)
chapa(551.2, 9, 1, .7, COVER), chapa(560.4, 8.4, .8, .6, IRON), chapa(643.5, -3.3, 1.1, 1.2, COVER, calle), chapa(478, -11.6, 1.6, .9, ground_('7087a0')), chapa(664, -4.8, 1.2, .9, COVER)
marca(corte(-1.5, 5.3, 394, 394.07), JOINT)


def grieta(s, v, run, side, height=calle, w=.028):
    """Crack: a broken line run metres along the avenue that wanders side metres across it."""
    n = max(4, int(hypot(run, side)/.55))
    pts = [P(s+run*i/n+rng.uniform(-.12, .12), v+side*i/n+rng.uniform(-.2, .2)) for i in range(n+1)]
    shape = LineString(pts).buffer(w/2, cap_style='flat', join_style='mitre').intersection(road if height is calle else paved)
    lay(tapas, JOINT, shape, height, offset=.009 if height is calle else .016)


for args in ((395, 6.5, 8, 1), (397, 9.2, 5, -1.6), (400.5, 5.8, .5, 4), (404, 7, 9, 1.2), (406, 9.6, 6, -1.8), (411, 5.9, .4, 4), (417, 7.4, 8, .8), (423, 9, 9, -1.5), (425, 6.2, .5, 3.8), (430, 6.4, 7, 2), (433, 8.8, 6, -2.2), (437, 6, .4, 3.6), (395.4, -3.8, 5, 1.6), (403, -2.3, .4, -2.4), (408, -3.6, 10, .9), (417, -2, .5, -2.8), (421, -3.4, 9, .8), (433, -2.6, 7, -2), (438.5, -2, .6, -4)):
    grieta(*args)
# Cracked slabs by the church and at the crumbling edge.
def cuarteado(s0, s1, v0, v1, cell, keep=.8):
    """Net of cracks round uneven cells, as in broken concrete."""
    na, nb = round((s1-s0)/cell), round((v1-v0)/cell)
    pts = [Point(P(s0+(i+rng.uniform(.05, .95))*cell, v0+(j+rng.uniform(.05, .95))*cell)) for i in range(na) for j in range(nb)]
    edges = sorted({tuple(sorted(((round(a, 3), round(b, 3)), (round(c, 3), round(d, 3))))) for g in get_parts(voronoi_polygons(MultiPoint(pts), only_edges=True)) for (a, b), (c, d) in zip(g.coords, g.coords[1:])})
    shape = merge(*[LineString(e).buffer(rng.choice((.006, .009, .015)), cap_style='square') for e in edges if rng.random() < keep and .05 < hypot(e[0][0]-e[1][0], e[0][1]-e[1][1]) < 3*cell])
    scene.sheet(tapas, CRACK, shape.intersection(rota((s0+s1)/2, (v0+v1)/2, (s1-s0)/2, (v1-v0)/2)).intersection(road), calle, VIA.line, None, .009)


cuarteado(423.5, 441.5, 5.7, 10.6, .85, .88), cuarteado(396, 404, 5.8, 9.6, 1.2, .6), cuarteado(432, 441.5, -1.9, -5.6, .9), cuarteado(409, 419, 7.6, 10.8, 1.3, .55)
for i in range(15):
    grieta(665+2.05*i, -1.1, rng.uniform(-.5, .9), -rng.uniform(.9, 1.9), acera), grieta(665+2.05*i, rng.uniform(-2.2, -1.4), 1.7, rng.uniform(-.3, .3), acera)
for args in ((498.5, 6, .6, 6), (489, 7.6, 13, .6), (490, 11, 9, -1), (504.5, -8.6, .9, -8), (505.3, -2, -1.2, -6.4), (507, -4, 6, 1.4), (590, 7, 13, 3), (594, 11, 9, -3.4), (598, 6.2, 1, 8), (582, 6.4, 7, 1.6), (584, 12, 6, 1), (344, -3.8, 11, .8), (350, -2, .5, -3), (668, -2, 1.4, -4), (676, -3.8, 12, 1), (684, -2.4, .5, -4), (301, -5.3, 1.5, -9), (308, -5, -1, -9), (318, -5.2, 1, -8), (436, -9.5, 7, 1.4), (286, 8, .6, 12), (258.6, 7.6, 1, 8), (666, 6.8, 1, 9), (679, 6.2, 1, 9), (457, -5.3, 9, .4), (468, -5.4, 9, -.3)):
    grieta(*args, height=acera)
JUNTAS = [(502, 514, -1.4, -14), (296, 327, -5, -14), (455, 486, 5.9, 7.7), (586.5, 631, -7.2, -8.4), (402.6, 430, -6, -8.1), (697.5, 703, 5.9, 7.9), (477, 487, 6, 12), (676, 696, -2, -14), (331, 336, 8.4, 22)]
for s0, s1, v0, v1 in JUNTAS:
    s0, s1 = sorted((s0, s1))
    n = round((s1-s0)/3)
    marca(merge(*[poly((s, v0), (s+.03, v0), (s+.03, v1), (s, v1)) for s in (s0+(s1-s0)*(i+.5)/n for i in range(n))]).intersection(paved), JOINT, acera, .008)

# Slabs of about one metre with grass in the joints, under the trees at stations 608 to 631.
juntas = [corte(v-.03, v+.03, 608, 631) for v in (9.15, 10.1, 11.1, 12.1, 13.1, 14.1)]+[poly((s-.03, 8.7), (s+.03, 8.7), (s+.03, 14.2), (s-.03, 14.2)) for s in range(608, 632)]
juntas = merge(*[g for g in polygons(merge(*juntas).difference(merge(*[mancha(rng.uniform(608, 631), rng.uniform(9, 14), rng.uniform(.4, 1.1), .35) for _ in range(16)]))) if g.area > .02]).intersection(paved)
lay(tapas, ground_('66703f'), juntas, acera, offset=.008)
flora.tufts(scene, scene.part('Jardines', 'Near Hierba de juntas'), juntas, acera, 16, .08)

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


def nivel(p, q):
    """Base of a wall or fence panel: one straight line between the floor at its two ends."""
    line, a, b = LineString([p, q]), acera(*p), acera(*q)
    return lambda x, z: a+(b-a)*line.project(Point(x, z), normalized=True)


def tapia(a, b, w, h, color, top=None):
    """Straight wall between two (s, v) points."""
    p, q = P(*a), P(*b)
    shape, base = LineString([p, q]).buffer(w/2, cap_style='flat'), nivel(p, q)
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
            muros.face(ground_(rng.choice(('4b4640', '575149', '625b51', '433f3a', '6d6558')), 'asphalt'), *[(*(c := shift(p, d, u, -off)), base(*c)+w) for u, w in pts])
            x += wide+rng.uniform(.02, .05)
        y += tall+.03


for shape, h, color, fill in CANTEROS:
    if shape.is_empty:
        continue
    inside = shape.buffer(-.15, join_style='mitre')
    muro(shape.difference(inside), h, color)
    lay(garden, fill, inside, acera, offset=max(.03, h-.07))
muro(poly((328.5, -5.6), (340, -5.6), (340.2, -6.5), (328.9, -6.6)), .3, CONC)                  # thick kerb before the white house
tapia((272.6, -13.4), (281.9, -10), .2, 1.05, ('Concrete', '99948a')), tapia((281.9, -10), (287.1, -8.9), .2, 1.15, ('Concrete', '99948a'))
tapia((341.4, -9.5), (367, -9.4), .2, 2.7, CREMA), tapia((367, -9.4), (381.2, -11.9), .2, 2.5, CREMA)
muro(LineString([(-451.3, -1506.3), (-455.6, -1509.5)]).buffer(.1, cap_style='flat'), .9, ('Concrete', 'a5a197'))
tapia((301.3, 10.3), (327.6, 10.7), .35, .42, ('Concrete', '8f8a80')), tapia((221.5, -12.4), (227, -12.8), .2, 1.45, CAL), tapia((279.6, 10.1), (280.6, 15.4), .2, 1, CAL), tapia((271.6, 12), (279.4, 11.7), .2, 1.45, CAL)
muro(poly((264.7, 12.8), (271, 12.8), (271, 14.9), (264.7, 14.9)), 2.6, ('Concrete', 'a3a4a2'), ('Concrete', '77776f'))            # grey service hut behind the walk
for a, b, h0, h1 in ((266.7, 270.2, 1.75, 2.35), (264.95, 265.9, .05, 2.05)):
    muros.bar(('Concrete', '35373a'), P((a+b)/2, 12.77), VIA.at(266)[1], b-a, .06, acera(*P((a+b)/2, 12.6))+h0, acera(*P((a+b)/2, 12.6))+h1)
muro(poly((569.8, 13), (572.6, 13), (572.6, 14.2), (569.8, 14.2)), 1.35, ('Concrete', '8b8c8a')), muro(poly((573.1, 10.8), (575.2, 10.8), (575.2, 13.2), (573.1, 13.2)), 1.8, ('Concrete', '8b8c8a'))
muro(poly((501.5, -10.6), (503.6, -12.6), (502.95, -13.3), (500.85, -11.3)), 1.4, ('Concrete', 'c9c4b8'))                 # pale enclosure in the court
muro(poly((505.9, -9.6), (506.4, -9.6), (506.4, -17), (505.9, -17)), .4, CONC), muro(poly((513, -10.8), (513.6, -10.8), (513.6, -17), (513, -17)), .4, CONC)


def caja(s, v, a, b, h, color, y=suelo, lift=0, part=None):
    """Box a along and b across the avenue."""
    (x, z), d = VIA.at(s, v)
    base = y(x, z)+lift
    (part or muebles).bar(color, (x, z), d, a, b, base, base+h)


muebles, postes, cables = scene.part('Mobiliario', 'Near Mobiliario'), scene.part('Mobiliario', 'Mid Postes y luces'), scene.part('Mobiliario', 'Near Cables')


def pilar(s, v, h, color=('Concrete', '45413d'), w=.46, lamp=True):
    caja(s, v, w, w, h, color, lift=-.05, part=muros)
    caja(s, v, w+.1, w+.1, .1, color, lift=h-.05, part=muros)
    if lamp:
        (x, z), _ = VIA.at(s, v)
        y = suelo(x, z)+h+.05
        muros.post(NEGRO, (x, z), (x, z), y, y+.14, .05, .05, 5)
        muros.post(('Concrete', 'd8d4c4'), (x, z), (x, z), y+.14, y+.4, .07, .12, 6)
        muros.post(NEGRO, (x, z), (x, z), y+.4, y+.52, .14, .02, 6)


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


# Convent: dark stone wall, pillars and iron fence on the right, stations 346 to 439.
CERCA = [(346, 12.5), (353.8, 12.3), (359.8, 12.2), (364.9, 12.2), (370.6, 12.3), (376.9, 12.6), (383.2, 13)]
for a, b in zip(CERCA, CERCA[1:]):
    tapia(a, b, .3, .95, STONE, ('Concrete', '8d877b')), piedras(a, b, .95), reja(a, b, .95, 2.45)
for s, v in CERCA+[(387.1, 13), (409.6, 13.8), (415.1, 13.2), (419.4, 12.9), (421.9, 12.7), (425.9, 12.7), (428.4, 12.7), (433.9, 12.5), (438.8, 12.5)]:
    pilar(s, v, 2.75, lamp=s < 430)
pilar(343.5, 13.3, 3.2, CREMA, .5, False)
reja((343.8, 13.2), (345.8, 12.7), .1, 2.7, .2), reja((383.5, 13), (386.9, 13), .1, 2.5, .2), reja((405.3, 14.4), (409.4, 13.9), .1, 2.5, .2)
for a, b, stone in (((387.3, 13), (391.6, 14), 1), ((409.8, 13.8), (414.9, 13.2), 1), ((419.6, 12.9), (421.7, 12.7), 0), ((426.1, 12.7), (428.2, 12.7), 0), ((434.1, 12.5), (438.6, 12.5), 1)):
    tapia(a, b, .3, .8, STONE if stone else CONC, ('Concrete', '8d877b')), reja(a, b, .8, 2.3)
    if stone:
        piedras(a, b, .8)
tapia((422.1, 12.7), (425.7, 12.7), .4, 1.55, ('Concrete', '97917f')), caja(423.9, 12.47, 2.6, .06, .8, ('Concrete', '3b3835'), lift=.5)
tapia((422.9, 12.7), (424.9, 12.7), .4, 1.9, ('Concrete', '97917f'))
for a, b in (((383.5, 13), (386.9, 13)), ((434.1, 12.5), (438.6, 12.5))):                     # crossed braces
    for h0, h1 in ((.9, 2.2), (2.2, .9)):
        rejas.tube(NEGRO, [(*P(*q), suelo(*P(*q))+h) for q, h in ((a, h0), (b, h1))], .022, 4)
alto = [(342.95, 13.58), (340, 12.78), (339.75, 17.5)]                                          # fence and coiled wire on the cream wall
for a, b in zip(alto, alto[1:]):
    reja(a, b, 2.05, 3.2, .16)
    p, q = P(*a), P(*b)
    n = round(hypot(q[0]-p[0], q[1]-p[1])/.42)*7
    d, base = ((q[0]-p[0])/hypot(q[0]-p[0], q[1]-p[1]), (q[1]-p[1])/hypot(q[0]-p[0], q[1]-p[1])), nivel(p, q)
    rejas.tube(GRIS, [(*shift((p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n), d, 0, .24*cos(tau*i/7)), base(*p)*(1-i/n)+base(*q)*i/n+3.3+.24*sin(tau*i/7)) for i in range(n+1)], .009, 3)
# Church gates: white pillars, wrought iron with a rising top.
for s, v, h in ((392.1, 14.2, 3.3), (395.2, 13.5, 3.7), (401.8, 13.5, 3.7), (404.9, 14.2, 3.3)):
    pilar(s, v, h, ('Concrete', 'd3cec1'), .6)
for a, b, h0, h1 in (((392.4, 14.2), (394.9, 13.6), 2.5, 2.9), ((395.5, 13.5), (398.45, 13.5), 2.7, 3.7), ((398.55, 13.5), (401.5, 13.5), 3.7, 2.7), ((402.1, 13.6), (404.6, 14.2), 2.9, 2.5)):
    p, q = P(*a), P(*b)
    n = 14
    y = lambda t: suelo(*p)*(1-t)+suelo(*q)*t  # noqa: E731
    at = lambda t: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)  # noqa: E731
    top = lambda t: h0+(h1-h0)*(smooth(t) if h1 > h0 else 1-smooth(1-t))  # noqa: E731
    for i in range(n+1):
        rejas.post(NEGRO, at(i/n), at(i/n), y(i/n)+.06, y(i/n)+top(i/n), .016, .012, 3, False)
    for f in (lambda t: .1, lambda t: 1.1, lambda t: top(t)-.35, top):
        rejas.tube(NEGRO, [(*at(i/6), y(i/6)+f(i/6)) for i in range(7)], .026, 4)
    for t in (.2, .5, .8):                                                                  # scrolls
        rejas.tube(NEGRO, [(*at(t+.09*cos(k*tau/8)), y(t)+.6+.27*sin(k*tau/8)) for k in range(9)], .016, 3)


def riel(pts, h, color, posts=1, r=.035):
    """Pipe rail on posts through (s, v) points."""
    q = [P(*p) for p in pts]
    rejas.tube(color, [(*p, suelo(*p)+h) for p in q], r, 5)
    for p in q[::posts]:
        rejas.post(color, p, p, suelo(*p)-.03, suelo(*p)+h, r, r, 5, False)


riel([(342.8+3.3*i, -8.35) for i in range(12)], .78, ('Metal', 'd6c58f'), r=.045)
riel([(400.6, -12.6), (403.5, -12.4)], .8, AMARILLO, r=.045), riel([(403.5, -12.4), (403.6, -9.6), (403.6, -7)], .8, AMARILLO, r=.045), reja((268.8, 11.2), (271, 10.3), .08, 1.15, .16, ('Metal', 'b9b7ad')), riel([(425.4, -11.4), (428, -11.4), (430.6, -11.4), (433.2, -11.4)], .6, AMARILLO, r=.045)
# White balustrade of posts and two rails before the clinic court.
for i in range(5):
    caja(271.1+2.2*i, 10.1, .28, .24, 1, ('Concrete', 'd0ccc1'), lift=-.03, part=muros)
for h in (.35, .75):
    muros.tube(('Concrete', 'd0ccc1'), [(*P(s, 10.1), acera(*P(s, 10.1))+h) for s in (271.1, 275.5, 279.9)], .06, 4)


def seto(pts, width, height, loose=False, y=acera, tones=flora.BUSHY):
    usual, flora.BUSHY = flora.BUSHY, tones
    flora.hedge(scene, plantas, [P(*q) for q in pts], y, width, height, loose)
    flora.BUSHY = usual


LIMA, MIXTO, OSCURO_ = ('4c6a24', '6f8f2c', '93b038', 'b4cb4c'), ('2f3a22', '3d4a29', '66832f', '9dbb3f'), ('22371a', '2f4a22', '3c5a29', '4d6c31')


seto([(252.9, -9.9), (258.6, -9.4)], 3.8, 2.75, True), seto([(251.2, -8.4), (251.6, -11.4)], 1.1, 1.45, True), seto([(238, -13.2), (250.6, -13.2)], .6, .65, True)
seto([(503.9, 6.65), (530.4, 6.65)], .85, .55, True, tones=MIXTO), seto([(292.3, 12.2), (298.7, 12.2)], 3, 1.25, tones=OSCURO_), seto([(452.9, 9.9), (456.6, 8.85)], .9, .65, True, tones=LIMA), seto([(577.7, -12.9), (581, -11)], .9, 1.35, True, lambda x, z: acera(x, z)+.1)
seto([(272.1, 13.6), (279.1, 13.6)], 2.8, 2.5, True, tones=OSCURO_), seto([(648.9, -2.2), (649.9, -2.2)], .9, .75, True, tones=LIMA), seto([(650.9, -2.5), (651.7, -2.5)], .8, .6, True, tones=LIMA), seto([(650, -6.2), (658, -6.2)], .9, .85, True, tones=LIMA), seto([(660.4, -6.2), (664.6, -6.2)], .8, 1.05, False), seto([(340.6, 15.7), (342.6, 15.5)], 1.6, .8, True, lambda x, z: acera(x, z)+1.98)
def cama(s, v):
    return min((c[0] for c in CANTEROS), key=Point(P(s, v)).distance)


flora.groundcover(scene, plantas, cama(491, 12).buffer(-.4), lambda x, z: acera(x, z)+.15, .4), flora.groundcover(scene, plantas, cama(539.6, 13).buffer(-.2), lambda x, z: acera(x, z)+.2, .55), flora.groundcover(scene, plantas, cama(630, -8.6).buffer(-.2), lambda x, z: acera(x, z)+.12, .5)
flora.groundcover(scene, plantas, cama(566, -12.1).buffer(-.18), lambda x, z: acera(x, z)+.48, .45), flora.groundcover(scene, plantas, cama(597.5, 17.5).buffer(-.2), lambda x, z: acera(x, z)+.95, .6), flora.groundcover(scene, plantas, cama(454.3, -12).buffer(-.6), lambda x, z: acera(x, z)+.05, .55)
SHRUBS = [(*sv(-456.5, -1514), 1.1), (*sv(-457.5, -1514.7), .9), (*sv(-455.9, -1513.3), .8), (*sv(-460.3, -1516.8), .75), (225.8, -6.4, 1.1), (229.9, -11.6, 1.9), (231.3, -11.8, 1.7), (253.3, 11.2, 1.6), (252.3, 13.4, 2.3), (251.6, 12, 1.3), (247.9, 13.6, 2.2), (247.8, 11, 1), (326.4, 13.3, 1.5), (327, 11.7, 1.3), (328.4, 13.6, 1.3), (394.8, -7, 1.4), (395.9, -6.3, 1.1), (394.2, -8.6, 1.7),
          (491.5, 12, 1.5), (487.2, 11.4, 1.4), (494.3, 11.8, 1.3), (554.6, 6, .5), (557.4, 6, .5), (560, 6, .4), (562, 6, .5), (564.4, 6, .6), (566.4, 6, .45), (569, 6, .4), (606.9, -6.1, 1.3), (629.5, -8.6, 1.5), (631, -8.7, 1.1), (645.4, 9.2, 1), (644.5, 11.4, 1), (650, 7.5, 1.1), (653, 7.6, 1),
          (453.4, 11.2, 1.2), (454.9, 12, 1.5), (455.9, 13.6, 1.7), (453.6, 13.6, 1.5), (455.9, 11, 1.1), (454.6, 14.6, 1.4), (409.6, 15.4, 1.3), (656.2, 7.6, 1.15), (661, 7.6, .7), (455.1, -9.5, 1.5), (454.9, -14, 1.7), (284.2, -12, 1.8), (279.6, -12.9, 1.5), (286.6, -11.4, 2.3), (556, -12.3, 1), (558, -12.1, .9), (560, -11.9, .9), (397, -12, .8), (410.8, 15.2, 1.5), (389, 14.4, 1.4)]
for s, v, size in SHRUBS:
    x, z = P(s, v)
    flora.shrub(scene, plantas, x, z, suelo(x, z)+(.3 if canteros.contains(Point(x, z)) else 0)*.5, size)
usual, flora.BUSHY = flora.BUSHY, ('3f6328', '50772f', '6c8d3b', 'c65a42')                  # flowering shrubs: red and pink heads
for s, v, size in ((682.4, -7.2, 1), (683.6, -6.9, 1), (685.7, -6.3, .95), (687.3, -6.3, .6), (688.5, -6.1, .7), (690.9, -5.5, .6), (328, 14.6, 1.3), (562.2, 6, .45), (566.3, -12.1, .6)):
    x, z = P(s, v)
    flora.shrub(scene, plantas, x, z, suelo(x, z), size)
flora.BUSHY = usual


def agave(s, v, size, tones=('7c9070', '8fa283', 'a3b296')):
    """Rosette of stiff pointed leaves."""
    x, z = P(s, v)
    h = suelo(x, z)
    for i in range(30):
        b, lift = i*flora.GOLDEN, .12+1.3*(i/29)**.8
        flora.spray(plantas, ('Foliage', rng.choice(tones), 'plain'), (x, z, h+.12), flora.heading(b, lift), flora.heading(b, lift+pi/2), size*rng.uniform(.9, 1.05), .09, -.02, .35, .5)


for s, v, size in ((551.2, -9.9, .9), (553, -6, .85), (551.6, -4.3, 1.0), (453.2, -8.3, 1), (455.2, -8.6, .9), (454.3, -10.6, .8)):
    agave(s, v, size)
for s, v in ((659.6, -3), (660.6, -2.7), (661.6, -3.4), (662.6, -2.9), (663.5, -3.3), (662.8, -4.2), (660.4, -4.3)):
    x, z = P(s, v)
    flora.spider(scene, plantas, x, z, acera(x, z), .55)
flora.tufts(scene, plantas, verde.difference(merge(*[g for _, g in TIERRA], canteros)).buffer(-.12), cesped, .75, .13)
flora.tufts(scene, plantas, merge(*[g.buffer(-.1) for c, g in TIERRA if c != GRAVA]).intersection(floor), cesped, .35, .17), flora.tufts(scene, plantas, FRANJA.buffer(-.1).intersection(floor), cesped, 2.4, .16)
for s, v in ((396, -5.1), (402, -5), (436, 9.9), (441.5, 9.7), (488, 5.9), (270, 8), (231, -4.9), (376, -2.2), (605.6, 8.4), (671, -1.3), (681.2, -5.6), (338.4, 11.3)):    # weeds at broken edges
    flora.tufts(scene, plantas, mancha(s, v, 1.1, .5).intersection(floor), acera, 2.6, .2)
for i in range(300):                                                                      # fine gravel
    s, v = rng.gauss(364, 4.2), rng.gauss(-3.7, 1)
    if 356.6 < s < 372.5 and -5.7 < v < -1.8:
        caja(s, v, rng.uniform(.03, .1), rng.uniform(.03, .08), rng.uniform(.02, .045), ('Concrete', rng.choice(('9a8371', '7f6b5c', 'a89584', '8d7766'))), part=muros, y=cesped)

# Trees --------------------------------------------------------------------------------------------------------------------
number = 0
YOUNG, LIGHT = ('5d7f30', '7b9c3a', '9dba4c', 'b7cd62'), ('47692a', '64862f', '86a63e', 'a7bd57')
FICUS = '233c1b', '30501f', '41662a', '577d35'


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


def palma(s, v, height, reach=2.3, fronds=14, lime=0):
    near, core = partes()
    x, z = P(s, v)
    flora.palm(scene, near, core, x, z, suelo(x, z)-.03, height, fronds, reach)
    if lime:
        flora.limb(near, ('Foliage', flora.LIME, 'bark'), [(x, z, suelo(x, z)+t) for t in (-.05, .3, lime)], [.25*height/7, .18*height/7, .16*height/7], 6)
    scene.counts['palmas'] += 1


# Weeping figs with limewashed trunks at the corner of Avenida 3 A Sur.
for s, v, h, r, lean in ((242.3, 11.6, 12.5, 4.6, (.3, 0)), (239.3, 12, 12, 4.2, (-.2, .2)), (234, 12.6, 13, 4.8, (0, -.3)), (230.2, 13.4, 12, 4.4, (-.4, 0))):
    copa(s, v, h, r, .26, 3.6, lean, tones=FICUS, cards=270, bark='6a5f52', boughs=5, lime=1.15, hang=1.5, size=1.25)
copa(298.5, -23.5, 11.5, 6.4, .35, 2, cards=400, boughs=6, tones=LIGHT, size=1.6, flat=1.35)               # mango behind the yard
copa(291.1, -9.6, 5.6, 1.7, .09, 2.9, stems=5, cards=110, tones=LIGHT, bark='857a6b'), copa(285.4, -11.9, 4.6, 2.3, .1, 1.6, stems=3, cards=130, tones=flora.BROAD), copa(342.7, 10.4, 2.3, .8, .035, .9, cards=40, tones=LIGHT, size=.5)
copa(439.7, -23, 11.5, 4.6, .34, 2.2, cards=330, boughs=5, tones=FICUS, flat=1.4), copa(437.5, 15.9, 9.6, 3.6, .22, 2.2, cards=270, boughs=4, tones=flora.BROAD, flat=1.3), copa(430.5, 17, 7.6, 3.4, .18, 2, cards=210, boughs=4, tones=FICUS, flat=1.2)
copa(*sv(-428.6, -1508.9), 12, 4.8, .3, 3.2, (.2, 0), stems=2, cards=270, boughs=4, tones=FICUS, bark='5d4f43', lime=1.3, hang=1.2)
copa(607.1, 9.3, 11, 5.3, .33, 2.6, (.3, -.4), cards=360, boughs=5, tones=flora.BROAD, roots=6, hang=.9, bark='5d5145'), copa(610.9, 9.8, 10.2, 4.8, .27, 2.3, (.5, 0), stems=2, cards=280, boughs=4, hang=.9, bark='5d5145'), copa(623.7, 8.9, 9.6, 5, .36, 1.9, (.2, -.3), cards=360, boughs=5, tones=LIGHT, roots=7, hang=1, bark='66594a')
copa(634.4, 17.9, 5.6, 2.7, .11, 1.9, cards=140, tones=LIGHT), copa(579, 17.6, 6.2, 2.7, .11, 1.9, cards=130, tones=flora.BROAD), copa(680.2, -9.4, 6.4, 2.9, .12, 2, (.3, 0), stems=2, cards=150, tones=LIGHT, bark='6d5f4f'), copa(566.2, -11.8, 6, .95, .05, 2.6, stems=2, cards=70, tones=YOUNG, size=.75, flat=1.6)
copa(489.3, 12.1, 3.6, 1.15, .07, .5, cards=130, tones=FICUS, size=.7, flat=1.7)                   # dense conical shrub
copa(589.5, -6.3, 2.1, .65, .03, .7, cards=30, tones=LIGHT, size=.45)                                   # young tree on the lawn of Plaza Obarrio
PALMAS = [(224.6, -7.8, 3.2, 2.3, 19, 0), (229, -12, 6.6, 1.9, 13, 0), (226.6, -11, 5, 1.7, 12, 0), (254.3, 14.3, 5.6, 2.1, 13, 0), (252.2, 14.8, 4.6, 1.9, 12, 0), (292.8, 12.6, 4, 2.3, 17, 0), (326.3, 14.2, 4.1, 1.9, 14, 0), (394.4, -19.6, 11, 2.7, 15, 0), (397.4, -20, 11.6, 2.8, 15, 0),
          (399.3, -14.6, 5.4, 1.4, 10, 0), (400.3, -15, 4.8, 1.3, 10, 0), (434.6, -13, 5.8, 1.5, 11, 0), (435.5, -13.6, 5, 1.4, 10, 0), (453.9, -7.2, 9.6, 2.7, 15, 1.9), (455, -12, 4.2, 1.7, 13, 0), (453.6, -13.6, 3.6, 1.6, 12, 0), (455.4, -15.6, 4.6, 1.8, 12, 0),
          (645.7, 11.6, 5, 2.6, 18, 0), (650.4, 9, 4.6, 2.5, 18, 0), (655.3, 8, 4.3, 2.4, 18, 0), (647.5, 13.3, 4, 2.2, 16, 0), (659.3, -4.9, 10.6, 2.7, 15, 0), (661.2, -2, 7.6, 2.4, 14, 0), (563.3, -12.2, 4.8, 1.5, 11, 0), (564.3, -12.2, 4, 1.3, 10, 0), (632.2, -8.8, 3.2, 1.5, 12, 0)]
for args in PALMAS:
    palma(*args)
for s, v, size in ((409.9, 15.3, 7.6), (387.9, 15.2, 5), (455.6, 13.2, 4.3), (453.9, 14.2, 3.8), (454.9, 10.9, 3), (410.9, 16, 5.6)):   # clumping palms, three stems each
    for i in range(3):
        palma(s+.45*cos(i*2.1+s), v+.45*sin(i*2.1+s), size*(.62-.13*i), size*.32+.35, 12)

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
poste('z', *sv(-461.1, -1516.3), 8, '8a7560', arm=False, r=.14, lamp=-1.6, coils=1)                 # wooden pole by the weeds, with lamp and cable coil
poste('a', 227.8, -6.5, 11, 'd2cec3', .9, cans=1, bands=((.7, 2.6, 'c9c3b5'), (2.6, 2.9, RUST), (4.6, 5, RUST)), lean=(.15, 0))
poste('b', 277.7, -6.1, 12, 'aba69b', .95, cans=3, lamp=2.2, coils=2), poste('c', 313.6, -5.5, 9.8, '8a7258', 0, False, lamp=2.4, lean=(.25, 0), r=.15)
poste('k', 264, 9.1, 11.5, 'b3aea2', 1.1, coils=1, bands=((1.2, 1.9, 'b9473d'),)), poste('k2', 264.9, 9.6, 11, 'aaa497', 0, False, lean=(-.3, 0), r=.16)
poste('d', 395.5, -7, 10.4, 'a39d90', coils=1), poste('d2', 395.8, -8.7, 10, '6d5c4a', 0, False, r=.14), poste('e', 429.6, -5.2, 10.8, 'a7a295', lamp=2.4, coils=3, bands=((.4, .65, YEL), (.9, 1.15, YEL), (1.4, 1.65, YEL)))
poste('f', 452.2, -7.9, 11, '9a9488', 0, cans=1, coils=1), poste('g', 477.6, -10.2, 11.6, BLUE_, 1, cans=2, lamp=2.6, coils=1), poste('g2', 478.9, -10.6, 7.6, '4b4542', .5, False, r=.07)
poste('l', 391.5, 11.6, 9.6, 'b0aa9e', 0, False, bands=((.25, .95, YEL),)), poste('l2', 391.9, 10.9, 9, '3f3c3a', 0, False, r=.1), poste('m', 440.3, 10.9, 10, '8b7357', 0, False, lean=(-.7, .2), bands=((.5, 1.1, YEL), (1.5, 1.7, 'c9c2b2'))), poste('n', 441.2, 12.9, 11, 'aca699', 0, cans=3, coils=1)
poste('p', 453.4, 11.9, 10.2, 'b3a283', 0, coils=1), poste('q', 494, 10.8, 10.4, BLUE_, 0, cans=2, coils=1), poste('q2', 495.2, 12.3, 9, 'b0ab9e', 0, False), poste('h', 539.6, -4.5, 11, 'a9a293', .8, False, bands=((2.2, 3.3, 'd5d2c8'),)), poste('h2', 539.2, -6.6, 6.8, '9c8f80', .7, False, r=.07), poste('h3', 540.2, -9, 10.4, 'b39b80', .7, False, r=.13)
poste('i', 551.2, -11.2, 11, '8fa9bd', 0, coils=1), poste('r', 550.3, 9.3, 11, BLUE_, 1.1, cans=2, coils=2), poste('r2', 550.8, 9.9, 9.6, 'b7b3a7', 0, False, r=.13), poste('r3', 549.9, 9.9, 8.6, 'a39d90', 0, False, r=.12)
poste('t', 575.7, 9.8, 10.3, '6f5a45', .8, lamp=-2.4, coils=2), poste('u', 604.8, 10, 10.2, '9c9384', 0, False, lean=(.5, 0)), poste('u2', 603.7, 12.3, 10.8, '9fb6c6', 0, bands=((.05, .55, YEL),), cans=1), poste('w', 635.55, 10.4, 10.8, 'a69f92', 1.1, cans=2, coils=2), poste('w2', 636.6, 10.8, 10.2, '8fb5cd', .8, False)
poste('w3', 633.8, 9.15, 9.6, 'a29c90', .9, False, r=.21, alto=.42), poste('j', 672.7, -5.1, 10.6, 'b4a183', 0, cans=3, coils=1), poste('x', 673.6, 10.4, 11, BLUE_, 0, coils=1), poste('x2', 674.4, 11.4, 10.2, '8a7a69', 0, False), poste('y', 699, 11.4, 11, 'a59d8f', 0, cans=1, coils=1)
# Wires between poles that a photo shows with their wires.
for chain in ('abc', 'defg', 'npqrt', 'tu', 'uwxy'):
    chain = ['u2' if c == 'u' else c for c in chain]
    for p, q in zip(chain, chain[1:]):
        (p, hp, a), (q, hq, b) = puntas[p], puntas[q]
        far = hypot(p[0]-q[0], p[1]-q[1])
        for d, drop in ((-.85, 0), (-.3, 0), (.3, 0), (.85, 0), (.15, 2.3), (-.12, 2.7), (.05, 3.1)):
            kit.wires(cables, [(*shift(p, a, 0, d), hp-drop), (*shift(q, b, 0, d), hq-drop)], .012*far+.1*(drop > 0))
(p, hp, a), (q, hq, b) = puntas['z'], puntas['a']                                              # low wires across the side street
for d, drop, low in ((-.1, .5, 2.3), (0, .9, 2.7), (.1, 1.3, 3.1)):
    kit.wires(cables, [(*shift(p, a, 0, d), hp-drop), (*shift(q, b, 0, d), hq-low)], .45)
for s0, s1, v0, v1 in ((312.95, 314.25, -6.2, -4.85),):                                       # yellow pipe guard round the wooden pole
    for s in (s0, s1):
        for v in (v0, v1):
            p = P(s, v)
            muebles.post(AMARILLO, p, p, acera(*p)-.03, acera(*p)+1.1, .05, .05, 6)
    for h in (.55, 1.05):
        muebles.tube(AMARILLO, [(*P(s, v), acera(*P(s, v))+h) for s, v in ((s0, v0), (s1, v0), (s1, v1), (s0, v1), (s0, v0))], .035, 4)
p, q = P(264.5, 12.1), P(264.3, 10)                                                          # yellow strut behind the two poles
muebles.tube(AMARILLO, [(*p, acera(*p)), (*q, acera(*q)+3.4)], .07, 6)


def luz(s, v, height, side, color=ACERO, arms=1):
    (x, z), a = VIA.at(s, v)
    kit.light_pole(postes, x, z, suelo(x, z)-.02, a if side > 0 else (-a[0], -a[1]), height, arms)
    scene.counts['luminarias'] += 1


luz(337.7, 10.4, 9, -1), luz(454.3, -4.6, 9, 1), luz(489.5, -10.3, 8, 1, arms=2)
muebles.bar(CONC, P(337.7, 10.4), VIA.at(337)[1], .7, .7, acera(*P(337.7, 10.4))-.05, acera(*P(337.7, 10.4))+.25), muebles.bar(CONC, P(454.3, -4.6), VIA.at(454)[1], .9, .8, acera(*P(454.3, -4.6))-.05, acera(*P(454.3, -4.6))+.18)
for s, v, h in ((341.2, -9.15, 6.8), (341.9, -9.15, 6)):                                         # conduits beside the green cabinet
    p = P(s, v)
    postes.post(('Metal', '8f8272'), p, p, acera(*p)-.05, acera(*p)+h, .05, .05, 6)
for s, v, h in ((392.6, -9, 7), (393.9, -21, 7.8)):                                            # pale poles with floodlights on the corner lawn
    (x, z), a = VIA.at(s, v)
    y = acera(x, z)
    postes.post(('Concrete', 'bdb9b0'), (x, z), (x, z), y-.05, y+h, .11, .08, 8)
    muebles.bar(CONC, (x, z), a, .7, .7, y-.05, y+.45)
    for k in (-.22, .22):
        muebles.bar(('Metal', 'c9cccb'), shift((x, z), a, k, .12), a, .34, .2, y+h-.1, y+h+.25)
(x, z), a = VIA.at(406.4, 12.3)                                                               # slim dark lamp with a crossbar
postes.post(NEGRO, (x, z), (x, z), acera(x, z)-.05, acera(x, z)+7.6, .09, .05, 6)
postes.bar(NEGRO, (x, z), a, 1.5, .07, acera(x, z)+6.9, acera(x, z)+6.97)
for k in (-.7, .7):
    p = shift((x, z), a, k)
    muebles.post(('Concrete', 'd9d5c6'), p, p, acera(x, z)+6.6, acera(x, z)+6.9, .1, .14, 6)
for s, v, side, reach in ((389.9, 11.2, -1, 4.6), (453.4, -6.1, 1, 4.6), (550.7, -4.9, 1, 4.6), (551, 7.7, -1, 1.1)):
    (x, z), a = VIA.at(s, v)
    kit.traffic_signal(postes, x, z, suelo(x, z)-.02, a if side > 0 else (-a[0], -a[1]), reach=reach)
    scene.counts['semáforos'] += 1
(x, z), a = VIA.at(517.2, -3.8)                                                                  # long straight arm over the avenue, three small heads
y = acera(x, z)
postes.post(('Metal', '9fa5a5'), (x, z), (x, z), y-.05, y+8, .15, .1, 8)
postes.tube(('Metal', '9fa5a5'), [(x, z, y+7.7), (*shift((x, z), a, 0, 5), y+8), (*shift((x, z), a, 0, 11), y+8.05)], [.08, .07, .05], 6)
for d in (4.4, 7.4, 10.4):
    postes.bar(('Metal', '45494b'), shift((x, z), a, 0, d), a, .34, .24, y+8.05, y+8.35)
scene.counts['semáforos'] += 1
SIGNS = [(253.5, -5.5, 'square', 2.6, 'd9d9d4', 1), (293.1, -6.3, 'square', 2.8, 'd9d9d4', 1), (290.5, 12.6, 'square', 2.9, 'c8423a', -1), (314.6, 10, 'square', 2.8, 'd9d9d4', 1), (338.2, 9.6, 'square', 2.8, '4a6fae', 1), (337.2, 11.6, 'round', 2.5, 'a9adad', 1), (420.9, 12.5, 'square', 2.8, 'e3e3de', 1),
         (411.6, 13.2, 'square', 2.8, 'e3e3de', 1), (436.2, 10.8, 'square', 2.7, 'e3e3de', 1), (439.9, -12.5, 'square', 3.2, '8d9192', 1), (453.9, 8.9, 'square', 2.8, 'a9adad', -1), (559.4, 6.4, 'square', 2.4, 'e3e3de', 1), (643.2, 13.5, 'round', 2.5, 'a9adad', 1)]
for s, v, shape, height, color, way in SIGNS:
    (x, z), a = VIA.at(s, v)
    kit.sign_post(muebles, x, z, suelo(x, z), (a[0]*way, a[1]*way), color, shape, height)
    scene.counts['señales'] += 1
x, z = -441.6, -1517.7                                                                          # thin post of the corner lawn, its small plate edge on to the camera
muebles.post(('Metal', '6f6a63'), (x, z), (x, z), suelo(x, z)-.05, suelo(x, z)+3, .035, .035, 6)
muebles.bar(('Metal', 'c9c9c2'), (x+.05, z), (.955, -.296), .3, .03, suelo(x, z)+1.85, suelo(x, z)+2.1)
(x, z), a = VIA.at(256.8, -6)                                                                 # red hydrant
y, red = acera(x, z), ('Metal', 'b03a33')
for h0, h1, r0, r1 in ((-.02, .08, .17, .17), (.08, .58, .11, .11), (.58, .66, .15, .14), (.66, .8, .12, .03)):
    muebles.post(red, (x, z), (x, z), y+h0, y+h1, r0, r1, 8, False)
muebles.bar(red, (x, z), a, .42, .12, y+.38, y+.5), muebles.bar(red, (x, z), (-a[1], a[0]), .38, .14, y+.34, y+.5)
p = P(257.1, -6.9)                                                                            # leaning marker rod, red and pale
for i in range(6):
    u, w = [(*shift(p, VIA.at(257)[1], -.13*t), acera(*p)+.95*t) for t in (i, i+1)]
    muebles.tube(('Metal', 'b5483f' if i % 2 else 'cfc9bd'), [u, w], .03, 5)


def bolardo(s, v, h, color=AMARILLO, r=.055, foot=0):
    p = P(s, v)
    y = suelo(*p)
    if foot:
        muebles.post(color, p, p, y-.01, y+.22, foot, foot*.7, 6)
    muebles.post(color, p, p, y-.03, y+h, r, r, 6)
    scene.counts['postes bajos'] += 1


for s, v, h in ((235.7, -9.4, .95), (243.8, -8.4, .95), (323.3, -8.6, 1.05), (397.6, -10.6, 1.2), (398.9, -10.7, 1.2), (434.8, -10.6, 1), (436.5, -8.6, 1.1), (436.9, -12, 1), (457.9, 14.4, 1), (458.2, 15.3, 1), (696.4, 10.6, 1.2), (697.3, 10.7, 1.2), (513.2, -10.3, 1)):
    bolardo(s, v, h, r=.07)
for s, v, h in ((529.1, -2.6, .97), (529.2, -3.4, .97), (530.4, -2.3, .97)):
    bolardo(s, v, h, r=.06)
for s, v in ((279, 7.75), (283.4, 11.9), (285.2, 15.6), (287.9, 18.3), (240.6, 7.95)):           # yellow posts on round feet beside the entrance
    bolardo(s, v, 1.05, r=.04, foot=.19)
bolardo(302.2, -8, 1.05, NEGRO, .05)
for s, v in ((407.4, -6.2), (413.8, -6.2), (420.2, -6.1), (426.6, -5.9), (409.2, -7.9)):        # thin pale posts by the sunken court
    bolardo(s, v, .95, ('Concrete', 'cbbf9f'), .05)
for s, v, h in ((607.3, 8.75, .25), (605.6, 9, .35), (626.1, 8.1, .25), (621.3, 8.7, .4), (618.8, 9.8, .5), (615.5, 10.9, .4), (609.8, 12.4, .45), (630.2, 9, .5), (632.3, 11.4, .4)):
    bolardo(s, v, h, ('Concrete', 'b9b3a5'), .06)
for i in range(13):                                                                           # the row of pinkish posts
    bolardo(682+1.05*i, -1.9+.03*i, .85, ('Concrete', 'bd8f83'), .045)
bolardo(678.1, -3.6, .9, ('Concrete', 'bd8f83'), .045), bolardo(677.7, -5.2, .9, ('Concrete', 'bd8f83'), .045), bolardo(681.1, -5.9, 1, ('Metal', '8fb592'), .13), bolardo(559.5, 6.7, .5, ('Metal', '5f8f6a'), .13), bolardo(556.4, 6.9, .5, ('Metal', '5f8f6a'), .13)
caja(633.52, 9.1, .24, .34, .42, ('Metal', '9ea1a0'), lift=2.68), caja(634.25, 9.25, .5, .45, 1.05, ('Metal', '8d9294'), lift=3.2)     # meter and grey box on the thick pole
caja(634.3, 13.1, .78, .5, 1.4, ('Metal', 'c2562b'), lift=.12), caja(634.3, 13.1, .86, .58, .17, ('Concrete', 'b08a3e'), lift=-.03)                   # blank orange cabinet
(x, z), a = VIA.at(635.55, 10.17)                                                              # no-entry plate fixed to the pole, facing the avenue, no words
y = suelo(x, z)+2.15
muebles.bar(('Metal', 'dcdad3'), (x, z), a, .66, .03, y-.33, y+.33)
for r_, out, color in ((.29, .022, 'b93a31'),):
    ring = [(*shift((x, z), a, r_*cos(tau*i/14), -out), y+r_*sin(tau*i/14)) for i in range(14)]
    muebles.face(('Metal', color), *ring), muebles.face(('Metal', color), *reversed(ring))
muebles.bar(('Metal', 'e6e3da'), shift((x, z), a, 0, -.026), a, .42, .012, y-.045, y+.045)
GREEN = ('Metal', '8b9468')
caja(338.5, -7.1, 1.7, .7, 1.7, GREEN, lift=.1), caja(338.5, -7.1, 1.9, .9, .14, CONC, lift=-.02), caja(338.5, -7.1, 1.76, .76, .07, GREEN, lift=1.78), caja(552.6, -7.9, 1.15, .62, 1.75, ('Metal', '66755c'), lift=.16), caja(552.6, -7.9, 1.25, .72, .2, CONC, lift=-.03)
caja(438.4, -13, 1.15, .55, 1.35, ('Metal', 'a5a9a5'), lift=.2), caja(438.4, -13, 1.25, .65, .24, CONC, lift=-.03), caja(338.3, 12.7, 1.35, .6, 1.55, ('Metal', '7d8b66'), lift=.12), caja(338.3, 12.7, 1.45, .7, .16, CONC, lift=-.03)
caja(288, -8.7, 1.5, .55, 1.6, ('Concrete', 'a59c8a'), lift=-.03), caja(288, -8.7, 1.65, .7, .1, ('Concrete', '8f887a'), lift=1.55), caja(288.05, -8.4, .95, .03, 1.15, ('Metal', '6d6a62'), lift=.25)
caja(530.2, -4.4, .75, .35, 1.1, ('Concrete', 'd2cfc3'), lift=.28), caja(530.2, -4.4, .83, .43, .33, CONC, lift=-.03), caja(405.9, 13, .6, .5, 1.75, ('Metal', 'b23c33'), lift=.1), caja(453.7, -6.6, .45, .4, 1.3, CONC), caja(680.1, -5.4, .35, .3, .5, CONC), caja(677.9, -7.5, 3, .95, 1.5, ('Concrete', 'cfcbbf')), caja(676.7, 10.6, .95, .8, 1.35, ('Concrete', 'a9a396'))
caja(369.2, -4.9, .6, .55, .55, ('Concrete', '6f6355'))
caja(*sv(-450.3, -1505.9), 1.3, .7, 1.5, ('Metal', '7f9378'), lift=.1), caja(*sv(-450.3, -1505.9), 1.4, .8, .14, CONC, lift=-.03)                    # green cabinet across Avenida 3 A Sur
flora.groundcover(scene, plantas, poly((676.5, -7.15), (679.3, -7.15), (679.3, -7.85), (676.5, -7.85)), lambda x, z: acera(x, z)+1.45, .5)
for i in range(4):
    caja(494.9+.0*i, 13.15, 2.6, .05, .16, ('Concrete', 'd0cdc3'), lift=.25+.32*i)           # pale louvres at the back of the bed
# Monument: stepped plinth and shaft. Statue on a plinth, its figure only as a draped mass.
for s, v, steps in ((398.8, -13.3, ((1.9, 1.3, .25), (1.3, .9, .35), (.95, .6, 1.75), (1.1, .75, .15))), (557.4, -15.2, ((2.2, 2.2, .3), (1.7, 1.7, .9), (1.9, 1.9, .14)))):
    lift = 0
    for a_, b_, h in steps:
        caja(s, v, a_, b_, h, ('Concrete', 'b5ad9b'), lift=lift, part=muros)
        lift += h
x, z = P(557.4, -15.2)
y = suelo(x, z)+1.34
for h0, h1, r0, r1 in ((0, 1.4, .42, .3), (1.4, 2.3, .33, .36), (2.3, 2.55, .36, .12), (2.55, 2.95, .15, .13)):
    muros.post(('Concrete', 'b5ad9b'), (x, z), (x, z), y+h0, y+h1, r0, r1, 8)
# Boards and pylons, all blank.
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


tablero(492.6, -3.6, 2.7, 2.1, 6, ('Metal', '8b9094'), .2, NEGRO), tablero(229.6, -12.3, 1.3, 1.9, 4.4, ('Metal', '2b2d2f'), .12, GRIS), tablero(672.6, -11.6, 9.4, .7, 5.3, ('Concrete', '9a9fa3'), .25, None, ('Metal', 'a8493d'))
for v in (-8.4, -14.8):
    caja(672.6, v, .2, .2, .8, NEGRO, lift=-.05)
# Advertising totem before Plaza 54: black, its east face dark blue under a pale header, no contents.
caja(524.8, -3.2, .4, 1.35, 3.05, ('Metal', '24272b'), lift=.05, part=postes), caja(525.01, -3.2, .03, 1.15, 1.55, ('Metal', '252b45'), lift=.9), caja(525.01, -3.2, .03, 1.15, .35, ('Concrete', 'b9beb8'), lift=2.5)
# Thin blank blades on both sides of a post, edge-on along the avenue.
caja(533.2, -8.5, .14, .14, 5.4, ('Metal', '7f8c99'), part=postes), caja(533.2, -8.5, .45, .45, .25, CONC, lift=-.03)
for i, tone in enumerate(('2b2e30', '8c9793', '2b2e30', 'b9bbb8', '2b2e30', 'b9bbb8', '2b2e30')):
    for k in (-.5, .5):
        caja(533.2, -8.5+k, .04, .84, .16, ('Metal', tone), lift=2.62+.32*i, part=postes)
# Barrier of the car court behind Plaza Obarrio: orange post and blue box on a small island.
caja(585.8, -10.9, .32, .32, 1.15, ('Metal', 'c4642e'), lift=-.03), caja(588.1, -10.9, .5, .5, 1.35, ('Metal', '3f6a9c'), lift=-.03)
for s, v, w, h, color in ((628.3, -8.5, .55, 8.8, '9a8a62'), (664.9, 11.2, .9, 6.6, 'c4c4bd')):
    caja(s, v, w, w, h, ('Concrete', color), lift=-.05, part=postes)
tablero(628.3, -8.5, 2.9, 2.6, 7.2, ('Concrete', 'c9c7be'), .3), tablero(628.3, -8.5, 3.5, 7.8, 8.7, ('Concrete', 'd6d4cb'), .6), tablero(664.9, 11.2, 1.7, 5, 6.6, ('Concrete', 'cfcfc9'), .95), caja(664.9, 11.2, 1.5, 1.3, .8, CONC)
(x, z), a = VIA.at(701.9, 11.3)                                                               # blank white board on two posts
for k in (-.9, .9):
    p = shift((x, z), a, k, .2*k)
    postes.post(('Concrete', 'd2cfc6'), p, p, acera(x, z)-.05, acera(x, z)+4.8, .07, .07, 6)
postes.bar(('Concrete', 'd2cfc6'), (x, z), a, 1.9, .1, acera(x, z)+3.5, acera(x, z)+4.8)
tapia((699.9, 12.6), (702.9, 18.4), .2, 1.25, CAL)

if __name__ == '__main__':
    scene.build('Avenida Samuel Lewis in Obarrio from Avenida 3 A Sur to beyond Calle 55 Este: roadway, walks, lawns, courts, planting and furniture. '
                'Centre lines and outlines are mapped. Kerbs, paint, floors and furniture are placed from open street panoramas; heights and planting sizes are estimates.', 130000, 5000, 28)
