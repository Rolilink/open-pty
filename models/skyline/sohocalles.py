# SPDX-License-Identifier: GPL-3.0-or-later
"""Obarrio · the four streets around the Soho mall. Roadways, aceras, planting and street furniture.

Centre lines, side streets and building outlines are mapped (OpenStreetMap). Kerb
lines, lanes, paving, drains, planting, signals and poles are read from open street
photos of 2024 to 2026. Their positions are estimated from the photo cameras, to
about a metre along and half a metre across the street. On Avenida Ricardo Arango
the photos place the lanes north of the mapped line, and the roadway covers both.
Calle 54 Este departs from its mapped line over the last 120 m before Calle 50. The
map puts that line about 14 m from the wall of the bank. Four panoramas solved
together on the corners and doors of the bank show the kerb 5.3 m from the wall at
the corner and the asphalt 7 m wide. The roadway therefore bends up to 9 m east and
is back on the mapped line about 110 m up the street. No photo was taken inside that
stretch, so the bend there, and the strip of old slabs between asphalt and kerb, are
estimated from the view up the street. The island, the garage drive, the mall drive
and the poles at that corner come from the same solved panoramas, to about a metre.
The lattice tower of the billboard west of the corner was measured from three cameras:
its panel is 10 m wide and 20 m tall, give or take 1.5 m.
The forecourt of Banco Aliado comes from four photos solved on the corners of that
building: ramp, planter, bay and fence are good to about a metre. The car park
behind the ramp is estimated from its edges. The concrete bay before the mall shows in
four photos, and its depth is good to about a metre. The soil and grass beside the
unfinished frame on Calle Moisés Levy come from two unsolved photos.
The road sign at the bank drive was sighted from three cameras: its size and height are
good to about half a metre.
Stretches that no photo shows have a plain roadway, kerb and sidewalk. Beyond the
surveyed blocks each street goes on as the plain ribbon of the base map. Sign
plates and advertising panels are blank colour fields.
"""
from bisect import bisect_right
from math import atan2, ceil, cos, floor as down, hypot, pi, sin, tau
from pathlib import Path
import json
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, MultiPoint, Point, Polygon, box, prepare, segmentize, voronoi_polygons  # noqa: E402
from shapely.prepared import prep  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, ROOT, WALK, Frame, Scene, axis, blend, lines, polygons, shift, smooth  # noqa: E402
from street_section import Clear, merge  # noqa: E402

scene = Scene(__file__, 1707)
rng, ground = scene.rng, scene.ground
# The four ways run far beyond the plan window, and the mall's north and east sidewalks a little beyond it.
scene.lattice = json.loads(subprocess.check_output(['node', 'scripts/centro_grade.mjs', '--lattice', '-300', '-2085', '620', '-1310'], cwd=ROOT))
scene.frame = box(-182, -1656, 212, -1335)
scene.footprints, scene.roads = {}, []
for name in scene.plan['tiles']:
    tile = json.loads((ROOT/f'public/city/{name}.json').read_bytes())
    scene.footprints |= {b[0]: g for b in tile['buildings'] if (g := Polygon(b[3][0], b[3][1:]).buffer(0)).intersects(scene.frame)}
    scene.roads += [(f'w{r[0]}', r[1], g) for r in tile['roads'] if (g := LineString(r[3])).intersects(scene.frame)]


def points(ref):
    return [tuple(p) for p in scene.data[ref]['points']]


def rounded(pts, reach=9, steps=6):
    """Mapped line with each bend eased into a short curve. Both ends stay put."""
    out = [pts[0]]
    for p, q, r in zip(pts, pts[1:], pts[2:]):
        a, b = axis(p, q), axis(q, r)
        c, d = min(reach, hypot(q[0]-p[0], q[1]-p[1])*.45), min(reach, hypot(r[0]-q[0], r[1]-q[1])*.45)
        u, v = shift(q, a, -c), shift(q, b, d)
        out += [tuple((1-t)**2*u[k]+2*t*(1-t)*q[k]+t*t*v[k] for k in (0, 1)) for t in (i/steps for i in range(steps+1))]
    return LineString([*out, pts[-1]])


class Axis:
    """Street axis with continuous normals. s runs along it, v > 0 lies to the right of the traffic."""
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


def knots(*pairs):
    def value(s):
        for (s0, v0), (s1, v1) in zip(pairs, pairs[1:]):
            if s < s1:
                return v0+(v1-v0)*smooth((s-s0)/(s1-s0))
        return pairs[-1][1]
    return value


def lugar(*p):
    """Local metres of the Soho block to the map: a along Calle 50, b away from it. The bank's corner is at (-2, -1.8)."""
    return [(.8746*(a+700.1)-.4848*(b+1224), -.4848*(a+700.1)-.8746*(b+1224)) for a, b in p]


def solar(*p):
    return Polygon(lugar(*p)).buffer(0)


def suave(pts, turns=3):
    """Open line with its corners cut, both ends kept."""
    for _ in range(turns):
        pts = [pts[0], *[tuple(p[i]+(q[i]-p[i])*t for i in (0, 1)) for p, q in zip(pts, pts[1:]) for t in (.25, .75)], pts[-1]]
    return pts


O = Axis(rounded(points('w660840510')))                                         # Avenida Nicanor de Obarrio, runs north-east
MAPA = Axis(rounded(points('w368474195'), 6))                                   # Calle 54 Este as mapped
F = Axis(rounded([*points('w368474195')[:3], *lugar((-24.66, 118), (-23.1, 90), (-19.6, 50), (-17.5, 28), (-16.1, 12), (-14.5, 0), (-12.6, -12), (-12.45, -22.7))], 6))    # the same, as photographed. Runs to Calle 50
BOCA = F.length


def tramo(b):
    """Station of Calle 54 Este at b metres from the property line of Calle 50."""
    return F.sv(*lugar((-15, b))[0])[0]


PISO = 12.54742                                                                 # floor of the mall, absolute
R = Axis(rounded(points('w37959059'), 6))                                       # Avenida Ricardo Arango, runs south-west
M = Axis(rounded(points('w38024044'), 6))                                       # Calle Moisés Levy, runs to the avenue
SPAN = {O: (0, 216), F: (296, BOCA), R: (571, 867), M: (494, M.length)}
# Kerb lines read from the photo cameras. 1 is the right and -1 the left side of the traffic.
EDGE = {
    (O, 1): knots((0, 6.7), (20, 6.5), (125, 6.5), (142, 7.4), (172, 7.4), (200, 6.6), (216, 5)),
    (O, -1): knots((0, -6.7), (20, -7.4), (50, -7.4), (60, -6.9), (66, -6.9), (76, -10.3), (102, -9.5), (108, -9.3), (132, -8.4), (136, -8.2), (142, -7.15), (150, -7.1), (200, -6.9), (216, -5)),
    (F, 1): knots((296, 3.5), (304, 2.2), (368, 2.2), (384, 2.4), (BOCA, 2.45)),
    (F, -1): knots((296, -3.5), (304, -3.9), (368, -4.2), (392, -5.4), (tramo(58), -5.4), (tramo(47), -9.8), (tramo(28), -9.85), (tramo(12), -8.5), (tramo(0), -7.1), (tramo(-11), -5.15), (BOCA, -5.1)),
    (R, 1): knots((571, 3.5), (602, 8.8), (738, 8.8), (790, 7.2), (867, 5.8)),
    (R, -1): knots((571, -3.5), (598, -3.2), (610, -1.9), (750, -1.9), (764, -2.6), (782, -1.2), (800, -1.2), (867, -1.5)),
    (M, 1): knots((494, 3.5), (508, 4.2), (560, 4.9), (584, 4.9), (592, 3.3), (625, 3.4), (640, 4.2), (694, 3.8)),
    (M, -1): knots((494, -3.5), (508, -3.4), (550, -3.9), (570, -4.4), (600, -3.3), (650, -3.1), (694, -4))}
MID = knots((571, 0), (604, 5), (735, 5), (790, 3.2), (867, 2.5))               # lane line of Ricardo Arango


def edge(c, k):
    return EDGE[c, k]


def off(c, k, d):
    """Offset line d metres behind a kerb."""
    return lambda s: EDGE[c, k](s)+k*d


def ground_(code, kind='plain'):
    return 'Ground', code, kind


ASPHALT, PATCH, OLD = ground_('5f5e5c', 'asphalt'), ground_('4f4e4c', 'asphalt'), ground_('6b6a66', 'asphalt')
SLAB, WET, APRON = ground_('8f8a80', 'slab'), ground_('6f6b63', 'slab'), ground_('a09a8e', 'broom')
WHITE, WORN = ground_('dcd9ce'), ground_('aeaba2')
STONES = [ground_(c) for c in ('a8a397', '9a958a', 'b0ab9f', '8f8a80')]
YELLOW, FADED, BLUE = ground_('d6a52c'), ground_('b79c5d'), ground_('3a66a0')
PINK, BAND = ground_('b7a08d', 'broom'), ground_('85807a', 'broom')
SOIL, LAWN = ground_('6a5540', 'soil'), ground_('6c8a3b', 'grass')
GRATE, JOINT = ground_('3e3a35', 'grate'), ground_('7d7468')
BLACK, DARK, GREY, STEEL = (('Metal', c) for c in ('1d1f20', '34383a', '8f9496', 'c3c6c5'))
CONC, PALE = ('Concrete', 'aaa598'), ('Concrete', 'd3d0c6')

# Plan ------------------------------------------------------------------------------------
# Floor of Calle 50 where it meets these streets, read from its model: both arms and the corner behind them.
TAKEN = Polygon([(26.59, -1356.45), (29.12, -1359.16), (21.39, -1371.93), (18.23, -1370.08), (15.6, -1374.35), (13.07, -1378.67), (16.23, -1380.54), (8.57, -1393.44),
                 (8.37, -1393.38), (8.38, -1393.33), (5.14, -1391.41), (1.59, -1397.2), (-31.31, -1379.77), (-32, -1352), (19.33, -1352)])
# The west corner of Calle 54 stands partly on the old mouth in that model: its kerb (ARCO) is the limit, and this floor covers the roadway east of it.
ARCO = [(-27.24, -23.09), (-26.51, -22.83), (-25.84, -22.44), (-25.26, -21.92), (-24.79, -21.3), (-24.45, -20.6), (-24.24, -19.85), (-24.19, -19.08), (-24.7, -2.95)]
PUNTA = suave([(-16, 0), (-15.1, -12), (-14.9, -18), (-15, -22.1), (-17.6, -22.8), (-20.3, -22.96)])
ESQUINA = solar(*ARCO, (-36, -3.45), (-36, 0), *PUNTA).difference(F.cut(-3, edge(F, 1), 400, BOCA-6))
TAKEN = TAKEN.difference(merge(ESQUINA, solar((-24.8, -10.2), (-24.8, 2), (-10, 2), (-10, -10.2)))).buffer(-.01, join_style='mitre')
# Sidewalks beside the bank, read from the solved panoramas: the island with the pole, the one between the two drives, the corner past the mall drive.
ISLA = solar((-4, -1.85), *suave([(-7.5, -11.9), (-7.4, -15), (-7.3, -18), (-6.9, -21.6), (-3, -23.2), (1.4, -22.4), (4.3, -21.9), (4.4, -18), (4, -12), (3.2, -5), (3.05, -1.85)]))
MEDIA = solar((24.8, -1.85), *suave([(7.5, -1.85), (7.7, -6), (8.5, -14), (8.7, -21.7), (11.4, -21.6), (14.6, -21), (17, -16.2), (19.6, -12.6)]), (22, -7.5), (24.8, -1.85))
LADO = solar(*suave([(33, -12.6), (32, -14.6), (28, -18.2), (23.9, -20.4), (27.5, -20.9), (34, -20.6)]), (45, -20.1), (45, -12.6))
ISLAS = merge(ISLA, MEDIA, LADO)
GARAJE = solar((1.5, -1.85), (1.5, -21.3), (10, -21.1), (10, -1.85)).difference(ISLAS)
SUBIDA = solar((10, -21.1), (10, -1.85), (24.8, -1.85), (22, -7.5), (19.6, -12.6), (34, -12.6), (34, -20.2)).difference(ISLAS)
CASA = solar((-1.75, -1.85), (31.8, -1.85), (31.8, 60), (-8, 140), (-10.7, 140))  # measured walls of the bank and the mall
# East mouth of the mall drive: open concrete between a nearly square corner in the west and a wide curve in the east.
SALIDA = solar((88.6, -12.6), *suave([(89.3, -13.9), (90.1, -15.4), (89.6, -16.05), (88.2, -16.15)], 2), (88.2, -19), (105, -19), *suave([(105, -16.1), (103, -15.9), (100.4, -15.1), (99, -13.8), (98.5, -12.6)]))
# Banco Aliado: the ramp beside the mall with the car park behind, the paved court in front, and the stepped planter between them.
RAMPA = solar(*suave([(111.5, -16.4), (113.6, -16.2), (114.9, -15.2), (114.9, -13.6), (114.4, -12.6)], 2), (114.2, 0), (114.2, 9.9), (115.6, 10.5), (113.5, 62), (158.6, 62.6), (158.8, 53), (160, 52.2), (160.6, 35.2), (160.2, 26.4), (157, 24.6), (157, 23), (130.6, 23), (130.6, 13),
              (127.5, 13), (127.5, -9.6), (124.6, -11.2), (123.2, -14), (122.8, -19.5), (111.5, -19.5))
# Worn concrete between the kerb and the asphalt, from the stairs to the ramp. Its edge was seen in four photos, the depth is good to 1 m.
OBRA = O.cut(lambda s: edge(O, -1)(s)-4, lambda s: -6.9+.5*smooth((s-68)/8)-.9*smooth((s-133)/8), 68, 141)
BAHIA = solar((135.1, -9.3), (137.2, -9.3), (138.4, -6.3), (135.3, -6.3))           # blue parking bay, without its symbol
ATRIO = solar((134.9, -9.6), (158.4, -8.9), (158.6, 3), (129.4, 3), (129.4, 0), (130.5, 0), (130.5, -7))
PATIO = merge(solar((88.6, -12.6), (98.5, -12.6), (98.5, -8), (88.6, -8)), solar((24.8, -1.85), (22, -7.5), (19.6, -12.6), (50, -12.6), (50, 20), (24.8, 20)))             # floor of the mall scene
# Side streets and driveways from the axis outwards: line, half width, reach, paving at left and right, road colour.
garage = R.at(674)[0], R.at(674, -8)[0]
SIDES = {name: (Axis(LineString(line)), half, reach, left, right, color) for name, line, half, reach, left, right, color in (
    ('55S', points('w180567609'), 3.7, 24, 7.5, 7.5, ASPHALT),
    ('55N', points('w380243338'), 3.6, 27, 7, 7, ASPHALT),
    ('Levy', points('w1124505942'), 4.5, 22, 7.5, 7.5, ASPHALT),
    ('P1', points('w1531374864')[::-1], 2, 19, 2.8, 2.8, SLAB),
    ('P2', points('w1531435256')[::-1], 2, 13, 2.8, 2.8, SLAB),
    ('Garaje', garage, 3.84, 8, 3.84, 3.84, SLAB),
    ('Patio', points('w1324456497'), 3.2, 15, 3.2, 3.2, SLAB),
    ('Servicio', lugar((132.7, -24), (132.6, -9.5), (133.6, -5.8), (137, -4.3), (171.4, -3.2)), 2.3, 52, 2.3, 2.3, SLAB))}
STREETS = '55S', '55N', 'Levy', 'P1', 'P2'                                      # these meet a ribbon of the base map
avenues = merge(*[line.buffer(width/2, cap_style='flat') for ref, width, line in scene.roads if ref in ('w38023863', 'w176099321')])
# The mall grows west to the line of the bank. My floor runs a metre under every wall, so no slit can open.
mall = scene.footprints['w521926466']
solid = merge(*scene.footprints.values())
walls = merge(solid.difference(mall.buffer(.3)).buffer(-1, join_style='mitre'), mall.buffer(-1, join_style='mitre')).difference(solar((-7, -12), (31.8, -12), (31.8, -1.85), (-1.75, -1.85), (-4.1, 35.4), (-7, 36)))
free = scene.frame.difference(merge(walls, avenues, TAKEN, CASA, PATIO))
mains = [c.cut(edge(c, -1), edge(c, 1), *SPAN[c], .8) for c in (O, F, R, M)]
spurs = {k: c.cut(-half, half, 0, reach) for k, (c, half, reach, *_) in SIDES.items()}
ALA = [suave([(674+k*3.84, -8.1), (674+k*3.9, -6.8), (674+k*5.2, -5), (674+k*7.6, -3.3), (674+k*11, -1.9)]) for k in (-1, 1)]
embudo = Polygon([R.at(*q)[0] for q in (*ALA[0], *reversed(ALA[1]))]).buffer(0)   # kerbs of the garage mouth sweep in to both door jambs
road = merge(*mains, *spurs.values(), embudo, SALIDA, RAMPA, ATRIO)


def fillet(shape, r):
    """Inner corners of a union rounded to radius r."""
    return shape.buffer(r, 10).buffer(-r, 10).difference(shape)


soft = merge(fillet(merge(*mains, spurs['55S'], spurs['55N'], spurs['Levy'], avenues), 6), fillet(merge(*mains, *[g for k, g in spurs.items() if k not in ('Garaje', 'Servicio')]), 2.4))
# The corner of Calle 54 and the avenue: everything between the islands is roadway.
bank_side = solar((-16.6, -24.45), (-15.2, -12), (-7.6, -12), (0, -12), (0, -1.85), (34, -1.85), (34, -24.45))
mouth = bank_side.difference(merge(ISLAS, ESQUINA))
curves = merge(embudo, *[g for g in polygons(soft) if g.distance(road) < .1 and .05 < g.area < 60 and g.distance(bank_side) > 6])
road = merge(road, curves).difference(merge(ISLAS, ESQUINA))
road = merge(merge(road, mouth).intersection(free), solar((-16.75, -22.75), (-16.35, -22.75), (-16.35, -22.5), (-16.75, -22.6)))   # closes a hole of 30 cm at the joint
road = merge(*[g for g in polygons(road) if g.area > 3])


def steps(*pairs):
    """Depth of the paving: constant stretches, each (last station, offset)."""
    return lambda s: next((v for end, v in pairs if s < end), pairs[-1][1])


BACK = {(O, 1): steps((50, 12.5), (92, 20), (106, 14), (136, 19), (182, 18), (999, 11.5)),
        (O, -1): steps((18, 25), (50, 32), (62, 27), (142, 14.4), (999, 15.5)),
        (F, 1): steps((368, 7.2), (412, 10.5), (999, 2.5)), (F, -1): steps((366, 9), (412, 15.3), (999, 19)),
        (R, 1): steps((600, 11.5), (745, 14), (999, 11.5)), (R, -1): steps((745, 9.2), (772, 13), (999, 9.5)),
        (M, 1): steps((508, 9), (618, 12.5), (999, 10.5)), (M, -1): steps((999, 9))}


def band(c, k, lo=0, hi=None, s0=0, s1=9999):
    """Strip of the paving behind kerb k between lo and hi metres."""
    a, b = max(s0, SPAN[c][0]), min(s1, SPAN[c][1])
    return c.cut(off(c, k, lo), off(c, k, hi) if hi is not None else lambda s: k*BACK[c, k](s), a, b, 1)


returns = [c.cut(-right, left, 0, reach) for c, half, reach, left, right, _ in SIDES.values()]
CORNER = Polygon([F.at(384, -4.5)[0], F.at(384, -15.3)[0], R.at(742, -9)[0], R.at(742, -2)[0], R.at(764, -2.6)[0]])
OESTE = merge(ESQUINA, MAPA.cut(-12, steps((448, 10.5), (482, 4), (999, 11)), 412, MAPA.sv(*lugar((-25, -3.1))[0])[0], 1)).difference(F.cut(-40, edge(F, 1), 400, BOCA, 1))
walk = merge(CORNER, OESTE, ISLAS, solar((155, 12), (161, 12), (161, 25.4), (155, 25.4)), *[band(*key, -1.2) for key in BACK], *returns).intersection(free).difference(road)
walk = merge(*[g for g in polygons(walk.buffer(-.3, join_style='mitre').buffer(.3, join_style='mitre')) if g.area > 2 and g.distance(road) < .05])
walk = walk.difference(merge(road, walls, TAKEN))

DEEP = .9
# Driveways: axis, side, first and last station, depth and colour of the apron behind the dropped kerb.
DRIVES = [(O, 1, 55, 63, 12, APRON), (O, 1, 80, 88, 12, APRON), (O, 1, 108, 117, 12, ground_('938d82', 'broom')), (O, 1, 125, 135, 12, ground_('938d82', 'broom')),
          (O, 1, 154.5, 165, 10, ground_('b3ac9f', 'broom')), (M, 1, 655.5, 668, 7, SLAB),
          (M, -1, 626, 633, 6, APRON), (R, 1, 629, 635, 8, APRON), (R, 1, 712, 718, 8, APRON)]
ramps = []
for c, k, s0, s1, _, color in DRIVES:
    shape = band(c, k, -.3, DEEP, s0, s1).intersection(walk)
    if shape.area > 1:
        ramps.append((c, edge(c, k), k, shape, color))
ramp_area = merge(*[r[3] for r in ramps])
entries = merge(*[band(c, k, 0, deep, s0, s1) for c, k, s0, s1, deep, _ in DRIVES])
clear = Clear(merge(solid.buffer(.1), road, entries, ramp_area.buffer(.2)))


# Floor builder ------------------------------------------------------------------------------
# Dropped kerbs with scored grooves at the mall's west corner, and the blue drops of the other mouths: place, flat radius.
DIPS = [(F.at(385.6, -5.2)[0], 1.3), (R.at(764.2, -2.7)[0], 1.3), (O.at(190.2, -9)[0], 1.1),
        *[(p, r) for p, r in zip(lugar((-7.9, -14.2), (2.3, -4.2), (8.5, -4.2)), (1.2, 1, 1))]]


def noise(i, j, salt=0):
    n = sin(i*127.1+j*311.7+salt*74.7)*43758.5453
    return n-down(n)


def alza(x, z):
    """Rise of the sidewalk along the bank to the level of the mall drive."""
    a, b = .8746*x-.4848*z-700.1, -.4848*x-.8746*z-1224
    if not (12 < a < 26 and -12.7 < b < -1):
        return 0
    edge_, top = (next(v0+(v1-v0)*(b-b0)/(b1-b0) for (b0, v0), (b1, v1) in zip(t, t[1:]) if b <= b1) for t in
                  (((-12.7, 19.55), (-12.6, 19.6), (-7.5, 22), (-1.85, 24.8), (0, 25.7)), ((-12.7, .012), (-12.6, .012), (-10, .06), (-7.5, .26), (-5, .6), (-1.85, 1.1), (0, 1.1))))
    return top*smooth((a-edge_+8)/8)


def acera(x, z):
    drop = max(1-smooth((hypot(p[0]-x, p[1]-z)-r)/1.3) for p, r in DIPS)
    if x > 100 and z < -1530:                                                   # soil and grass beside the unfinished frame lie level with the asphalt
        s, v = M.sv(x, z)
        if 558 < s < 630 and abs(v) < 14:
            drop = max(drop, smooth((s-(572 if v > 0 else 561))/5)*(1-smooth((s-(614 if v > 0 else 620))/4)))
    if z < -1540 and x < -70:                                                   # the verges of Calle 54 lie almost level with its roadway
        s, v = F.sv(x, z)
        drop = max(drop, .75*(1-smooth((s-358)/7))) if abs(v) < 11 else drop
    return ground(x, z)+WALK-(WALK-ROAD-.025)*drop+alza(x, z)


def low(x, z):
    return acera(x, z)-.03


def riser(part, color, shape, bottom, top, step=2.5):
    """Scene.riser skips steps under 15 mm and leaves a slit. Drop such vertices first."""
    for line in lines(shape):
        scene.riser(part, color, segmentize(line.simplify(.012), step), bottom, top, 1e9)


def lay(part, color, shape, c, height=acera, scale=1, offset=0, fine=None, across=False):
    """Sheet along axis c. scale < 1 enlarges the pattern of the finish. across turns it by 90 degrees."""
    start = len(part.faces)
    scene.sheet(part, color, merge(*[g for g in polygons(shape) if g.area > .004]), height, c.line, fine, offset)
    if scale != 1 or across:
        part.faces[start:] = [(k, p, [(v*scale, s*scale) if across else (s*scale, v*scale) for s, v in maps]) for k, p, maps in part.faces[start:]]


def blob(c, s, v, n, w):
    """Ragged patch or stain around a station."""
    ring = []
    for i in range(12):
        t, r = tau*i/12, rng.uniform(.78, 1.18)
        ring.append(c.at(s+n*r*cos(t), v+w*r*sin(t))[0])
    return Polygon(ring).buffer(0)


# Ends of my roadway: axis, station, direction to the end, half width, height of the neighbour over the ground, length of the change.
def ribbon(width):
    return .32+.015*width


ENDS = [(SIDES[k][0], SIDES[k][2], 1, SIDES[k][1], ribbon(w), 4) for k, w in (('55S', 7), ('55N', 7), ('Levy', 9), ('P1', 4), ('P2', 4))]
ENDS += [(O, 216, 1, 6, ribbon(10), 6), (F, 296, -1, 4.5, ribbon(7), 6), (R, 571, -1, 4.5, ribbon(7), 6), (M, 494, -1, 4.5, ribbon(7), 6),
         (R, 866, 1, 7, ribbon(7), 4)]
sill = lugar((5.25, -1.85))[0]
ENDS += [(Axis(LineString(lugar((22, -21), (22, -12)))), 8.4, 1, 12.5, WALK+.012, 7.4),            # the mall drive climbs from the avenue to the property line
         (Axis(LineString(lugar((6.4, -12), (5.2, -1.2)))), 10.2, 1, 2.6, 11.42-ground(*sill), 4),
         (Axis(LineString(lugar((93.5, -20), (93.5, -12)))), 7.4, 1, 6, WALK+.012, 4.6)]  # the garage drive goes down to the door


# The plain streets of the base map that run on under this floor. The viewer draws each as flat quads, one per twelve metres,
# so between their corners they can stand above the ground. My surface stays three centimetres over them.
LLANAS = {'180567609', '380243338', '1324456497', '37974789', '37959103', '660840500', '179823511', '37959248', '37959230', '37959253', '37959257', '660840508', '700960672', '1418558679', '37959105'}
quads = {}
for tile in (ROOT/'public/city').glob('*.json'):
    text = tile.read_text()
    if any(ref in text for ref in LLANAS):
        quads |= {(str(r[0]), str(r[3])): (r[1], r[3]) for r in json.loads(text).get('roads', []) if str(r[0]) in LLANAS and not r[2]}
losetas = []
for w, pts in quads.values():
    for p, q in zip(pts, pts[1:]):
        size = hypot(q[0]-p[0], q[1]-p[1])
        if size:
            a, n = axis(p, q), ceil(size/12)
            for i in range(n):
                lo, hi = size*i/n-(w*.09 if i == 0 else 0), size*(i+1)/n+(w*.09 if i == n-1 else 0)
                if not box(-290, -2075, 610, -1320).contains(Point(shift(p, a, (lo+hi)/2))):
                    continue
                A, B, C, D = ((*(m := shift(p, a, s, v)), ground(*m)+ribbon(w)) for s, v in ((lo, w/2), (hi, w/2), (hi, -w/2), (lo, -w/2)))
                for tri in ((A, B, C), (A, C, D)):
                    k = (tri[1][0]-tri[0][0])*(tri[2][1]-tri[0][1])-(tri[2][0]-tri[0][0])*(tri[1][1]-tri[0][1])
                    losetas.append((tri, k, *(f(t[j] for t in tri) for j in (0, 1) for f in (min, max))))


def llana(x, z):
    """Height of the plain road under a place, or None."""
    best = None
    for (a, b, c), k, x0, x1, z0, z1 in losetas:
        if k and x0 <= x <= x1 and z0 <= z <= z1:
            s = ((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(z-a[1]))/k
            t = ((b[0]-a[0])*(z-a[1])-(x-a[0])*(b[1]-a[1]))/k
            if s >= -1e-6 and t >= -1e-6 and s+t <= 1+1e-6:
                y = a[2]+s*(b[2]-a[2])+t*(c[2]-a[2])
                best = y if best is None else max(best, y)
    return best


SUBE = (-12.6, 0), (-8, .12), (-4.5, 1.36), (.7, 2.07), (6.8, 2.75), (9.5, 3.05), (14, 3), (32, 1), (62, .6)
EN_RAMPA = prep(RAMPA.buffer(.05))                                              # its own edge belongs to it, or the sheet would drop there


def rampa(x, z):
    """Ramp beside the mall. Its foot, its middle and its head were measured, the car park behind it is estimated."""
    a, b = .8746*x-.4848*z-700.1, -.4848*x-.8746*z-1224
    base = ground(x, z)+ROAD
    if b < -12.6:
        return base
    (b0, h0), (b1, h1) = next(t for t in zip(SUBE, SUBE[1:]) if b <= t[1][0] or t[1][0] == 62)
    h0, h1 = (PISO+h if i > 1 else ground(*lugar((a, c))[0])+ROAD+h for i, c, h in ((SUBE.index((b0, h0)), b0, h0), (SUBE.index((b1, h1)), b1, h1)))
    level, t = h0+(h1-h0)*min(1, (b-b0)/(b1-b0)), smooth((a-132)/26) if b > 14 else 0
    return max(base, level*(1-t)+base*t)


def finish(x, z):
    """Roadway: over every plain street, and level with it at the joint further out."""
    y = rampa(x, z) if EN_RAMPA.covers(Point(x, z)) else calzada(x, z)
    under = llana(x, z)
    if under is None:
        return y
    gap = min((c.at(end)[0] for c, end, *_ in ENDS[:2]), key=lambda p: hypot(p[0]-x, p[1]-z))
    return max(y, under+.032*smooth((hypot(gap[0]-x, gap[1]-z)-3.7)/2))


def calzada(x, z):
    """Surface of the streets. It reaches the height of the neighbour at every end."""
    for c, end, way, half, level, length in ENDS:
        p = c.at(end)[0]
        if abs(p[0]-x)+abs(p[1]-z) < 24:
            s, v = c.sv(x, z)
            if abs(v) < half+.6 and -.6 < (end-s)*way < length:
                return ground(x, z)+ROAD+(level-ROAD)*smooth(1-max(0, end-s if way > 0 else s-end)/length)
    return ground(x, z)+ROAD


scene.road_y, scene.walk_y = finish, acera
fine = merge(SALIDA, solar((114, -13), (128, -13), (128, 12), (114, 12)), *[c.cut(-5, 5, 0, reach+4) for c, _, reach, *_ in (SIDES['55S'], SIDES['55N'])], solar((11, -13), (11, -1.8), (25.5, -1.8), (20, -13)), *[c.cut(-max(4, half), max(4, half), min(end, end-way*length), max(end, end-way*length)) for c, end, way, half, _, length in ENDS], *[Point(p).buffer(r+1.4) for p, r in DIPS])

# Roadway ----------------------------------------------------------------------------------------
calle, marks = scene.part('Suelo', 'Near Calzada'), scene.part('Suelo', 'Near Pintura vial')
inner = merge(*mains)
bay = R.cut(lambda s: EDGE[R, -1](s)-3, lambda s: MID(s)-3.55, 604, 761).intersection(merge(mains[2], curves))       # old slab between the edge line and the mall
strip = M.cut(2.5, 9, 512, 577).intersection(merge(mains[3], curves))
stains = merge(*[blob(R, s, v, n, w) for s, v, n, w in ((616, -.6, 2.6, .5), (628, .3, 1.6, .7), (642, -1, 2.4, .4), (651, .2, 3, .6), (667, -.9, 1.8, .5), (689, -.4, 2.6, .7),
                                                     (699, .6, 1.3, .5), (709, -1, 3.2, .45), (719, .1, 1.9, .8), (733, -.8, 2.8, .6), (745, .2, 2.4, .6), (752, -1.1, 2, .5))],
               *[blob(M, s, v, n, w) for s, v, n, w in ((526, 4.1, 1.8, .4), (541, 4.3, 2.4, .4), (566, 4.2, 2, .4), (578, 4, 1.5, .5))])
patches = merge(O.cut(-3.3, -.2, 27, 41), O.cut(.3, 3.3, 72, 79), O.cut(-6.2, -3.6, 93, 99), O.cut(3.6, 6.4, 103, 109), O.cut(-3, .4, 128, 137), O.cut(.2, 3.2, 168, 173),
                R.cut(3, 7.4, 678, 684), R.cut(5.4, 8.4, 724, 731), R.cut(.6, 3, 806, 813), R.cut(1, 4.4, 842, 847), F.cut(-3.4, -.6, 352, 357), M.cut(-2.6, .6, 604, 612), M.cut(-.4, 3, 661, 669))
old = merge(M.cut(-9, 9, 618, 690), O.cut(3.5, 9, 110, 138))
rust = merge(*[blob(M, s, v, n, w) for s, v, n, w in ((628, 1.2, 1.8, .5), (639, -1.4, 2.4, .6), (648, 1.6, 1.5, .5), (657, -.8, 2.1, .6), (676, 1, 2.2, .6), (683, -1.6, 1.6, .5))])
losas = merge(F.cut(-14, -5.15, tramo(60), tramo(-5)), solar((-13, -19.6), (-8.9, -20), (-8.9, -18), (-12.5, -17.7)))    # old slabs beside the kerb, and one in the mouth
gravel = merge(*[blob(F, s, v, n, w) for s, v, n, w in ((304, 2.3, 2.4, .5), (313, -3.8, 2, .45), (322, 2.2, 3, .5), (333, 2, 2.4, .4), (341, -4, 2.2, .45), (347, 2.1, 2.6, .55), (357, 2, 2.2, .6), (363, 1.7, 2, .7))])
charcos = merge(*[blob(O, s, v, n, w) for s, v, n, w in ((75, -8, 1.6, .5), (84, -7.5, 2.2, .4), (92, -8.6, 2.6, .5), (101, -7.3, 1.9, .5), (113, -7.5, 3, .6), (122, -7.7, 2, .5), (131, -7.1, 1.8, .4))])
# Calle Moisés Levy beside the unfinished frame: soil with broken concrete, flush with the asphalt.
TIERRA = band(M, 1, 0, None, 576, 615.5).intersection(walk)
cascotes = merge(*[blob(M, s, 3.5+4.6*rng.random(), rng.uniform(.12, .5), rng.uniform(.1, .35)) for s in [577+.55*i for i in range(68)]]).intersection(TIERRA)
matas = merge(*[blob(M, s, v, n, w) for s, v, n, w in ((580.5, 8.4, 2.4, .5), (588, 8.3, 2.6, .6), (596, 7.2, 3, .6), (603, 7.5, 2.6, .7), (611, 7.1, 2.8, .6), (606.5, 3.9, 1.5, .3))]).intersection(TIERRA)
square = O.cut(-1.6, .1, 196.4, 198.2)
left = road
ZONES = [(ground_('7f7b73', 'slab'), GARAJE, O), (ground_('9d9a90', 'broom'), SUBIDA, O), (ground_('77746b', 'slab'), charcos.intersection(OBRA), O), (ground_('948f85', 'slab'), merge(SALIDA.difference(mains[0]), OBRA), O), (ground_('8b8982', 'broom'), RAMPA.difference(merge(mains[0], solar((110, 14), (170, 14), (170, 70), (110, 70)))), O), (ground_('77756f', 'slab'), RAMPA.difference(mains[0]), O),
         (BLUE, BAHIA, O), (ground_('b58f8c'), solar((137.3, -9.3), (138.6, -9.2), (140, -6.3), (138.5, -6.3)), O), (ground_('8a867c', 'slab'), ATRIO, O), (SLAB, losas, F), (WET, stains.intersection(merge(bay, strip)), R), (SLAB, merge(bay, strip), R), (ground_('857a69', 'soil'), M.cut(lambda s: 2.9+.25*sin(s*.9), 9, 577, 614), M), (ground_('85817a', 'broom'), square, O), (ground_('7d7467', 'soil'), gravel, F),
         (PATCH, patches.intersection(inner), O), (ground_('6d5f55', 'asphalt'), rust, M), (OLD, old.intersection(inner), M), (ASPHALT, inner, O)]
ZONES += [(color, c.cut(-half-3, half+3, 0, reach+1), c) for c, half, reach, *_, color in SIDES.values()]
claros = []                                                                     # the pale floors. The underlay takes the same plan
for color, shape, c in ZONES+[(ASPHALT, scene.frame.buffer(9), O)]:
    lay(calle, color, left.intersection(shape), c, finish, fine=fine)
    if color[1] not in (ASPHALT[1], PATCH[1], OLD[1]):
        claros.append((color[1], left.intersection(shape)))
    left = left.difference(shape)


def paint(color, shape, c, lift=.024):
    lay(marks, color, shape.intersection(road), c, finish, offset=lift, fine=fine)


def band_line(c, v, s0, s1, width=.11, color=WHITE, lift=.024):
    lo, hi = (lambda s: v(s)-width/2, lambda s: v(s)+width/2) if callable(v) else (v-width/2, v+width/2)
    paint(color, c.cut(lo, hi, s0, s1), c, lift)


# Joints and cracks of the old slabs, then the lines.
paint(JOINT, merge(*[R.cut(-9, 9, s-.02, s+.02) for s in range(608, 760, 5)], *[M.cut(2.5, 9, s-.02, s+.02) for s in range(514, 576, 4)]).intersection(merge(bay, strip)), R, .012)
cracks = merge(*[LineString([c.at(s0+i*(s1-s0)/14, v+.9*(noise(i, s0)-.5))[0] for i in range(15)]).buffer(.014)
                 for c, s0, s1, v in ((O, 30, 52, 2), (O, 112, 131, -5), (O, 150, 176, 2), (R, 690, 712, 6.4), (R, 790, 812, 1.2), (F, 306, 330, -.8), (M, 620, 646, .3), (M, 655, 680, -.6), (M, 536, 556, -1))])
paint(ground_('3c3b39'), cracks, O, .012)
BOTONES = [O.sv(*p)[0] for p in lugar((-25, -32), (4.6, -28.1))]                # before the bank the lane line is a row of yellow studs
for v in (0, -3.4):                                                             # dashes continue those of Calle 50
    for i in range(22):
        s = 4.2+8.4*i
        if s < 143 and not (v and s < BOTONES[1]):
            band_line(O, v, s, s+3.1, .12, WHITE if noise(i, v) < .55 else WORN)
for a, b in ((0, 24), (26, 61), (63, 83), (86, 121), (124, 158), (160, 180)):
    band_line(O, 3.45, a, b, .2, WHITE if noise(a, 2) < .6 else WORN)
for v, a, b in ((0, 147, 180.5), (-3.4, 147, 180.5), (6.05, 22, 52), (6.05, 64, 79), (6.5, 137, 153), (6.9, 166, 180)):
    band_line(O, v, a, b)
for i in range(13):                                                             # crossing before Calle Moisés Levy
    v = -6.3+1.05*i
    paint(WHITE if noise(i, 4) < .45 else WORN, O.cut(v-.25, v+.25, 184.2, 187.8), O)
paint(WHITE, O.cut(-6.6, 6.7, 181.2, 181.6), O)
for s in range(606, 866, 6):                                                    # short dashes between the two lanes
    if not 764 < s < 786:
        band_line(R, MID, s, s+1.7, .11, WHITE if noise(s, 3) < .6 else WORN)
band_line(R, lambda s: MID(s)-3.5, 606, 758), band_line(R, lambda s: MID(s)+3.4, 604, 682), band_line(R, lambda s: MID(s)+3.4, 694, 732)
band_line(R, lambda s: MID(s)+3.4, 742, 764), band_line(R, lambda s: MID(s)-3.4, 792, 852), band_line(R, lambda s: MID(s)+2.9, 788, 862)
turn = merge(walk.intersection(CORNER.buffer(4))).buffer(.95).difference(walk.buffer(.84)).intersection(merge(R.cut(-9, MID, 757, 784), F.cut(-9, -3.9, 379, 398)))
paint(WHITE, turn, R)                                                           # edge line around the mall's corner
band_line(F, lambda s: EDGE[F, -1](s)+.35, 324, 364), band_line(F, lambda s: EDGE[F, 1](s)-.3, 306, 332, .1, WORN)
for a, b in ((512, 533), (640, 652), (655, 678)):
    band_line(M, lambda s: EDGE[M, -1](s)+.4, a, b, .1, WHITE if noise(a, 5) < .5 else WORN)
paint(WORN, M.cut(-3.8, 3.5, 680.2, 680.6), M)

# Planted ground ---------------------------------------------------------------------------------------
kerb_ring = walk.intersection(merge(road, avenues, solar((-27.24, -30), (-27.24, -23.09), (-20.3, -22.96), (-17.6, -22.8), (-16.6, -30))).buffer(.16)).difference(ramp_area)
paved = walk.difference(merge(kerb_ring, ramp_area))
ways = merge(*[c.cut(-half-.5, half+.5, 0, reach) for c, half, reach, *_ in SIDES.values()])
plantable = paved.difference(merge(entries.buffer(.3), ways, *[Point(p).buffer(r+.6) for p, r in DIPS])).buffer(-.02)
# Grass: axis, side, stations, near and far edge behind the kerb.
VERGES = [(F, 1, 297, 364, .16, 2.3), (F, 1, 297, 364, 3.9, 7), (F, -1, 297, 363, .16, 2.4), (F, -1, 297, 363, 3.9, 8.8), (F, 1, 372, 408, .3, 9.5), (R, -1, 774, 800, .3, 9),
          (R, -1, 800, 850, 1.9, 9), (R, 1, 644, 680, 2.2, 13.5), (R, 1, 698, 728, 2.2, 13.5), (R, 1, 748, 768, .3, 11), (R, 1, 786, 846, 2, 7), (R, 1, 606, 626, 2.4, 8),
          (M, -1, 536, 563, .3, 1.7), (M, -1, 536, 563, 3.4, 8.8), (M, -1, 564, 622, .16, 8.8), (M, 1, 623, 635, .16, 1.1), (M, 1, 602, 616, 3, 10), (M, -1, 514, 533, 3, 8.8),
          (O, -1, 155, 182, .3, 2.2), (O, -1, 158, 180, 4.2, 6.3), (O, 1, 24, 50, .3, 2), (O, 1, 202, 214, 1.6, 9), (O, -1, 201, 214, .4, 12), (O, 1, 168, 182, 6, 12), (O, 1, 138.5, 152, .6, 5.6)]
CESPED = solar((-15.35, -19.6), (-17.2, -20.9), (-19, -20.6), (-20.4, -15.7), (-20.3, -8), (-20, 1), (-20.6, 7), (-18.4, 9.5), (-17.75, 7), (-16.9, -1), (-15.35, -12)).buffer(-.3).buffer(.3)    # strip at the corner of Calle 54
verges = merge(CESPED, *[band(c, k, a, b, s0, s1).buffer(-.35).buffer(.35) for c, k, s0, s1, a, b in VERGES]).intersection(plantable)
# Kerbed beds: axis, side, stations, edges behind the kerb, rim colour.
BEDS = [(O, 1, 64.5, 78.5, .5, 2.6, STONES[1]), (O, 1, 118.5, 123.6, .5, 3, YELLOW), (O, 1, 138.5, 151.5, .5, 5.2, YELLOW), (O, 1, 167, 178, .5, 4, YELLOW),
        (M, -1, 660, 688, .5, 2.1, YELLOW), (R, -1, 814, 843, .35, 1.6, STONES[1])]
beds = []
for c, k, s0, s1, a, b, rim in BEDS:
    shape = band(c, k, a, b, s0, s1).buffer(-.5).buffer(.5).intersection(plantable)
    if shape.area > 1:
        beds.append((c, k, s0, s1, a, b, rim, shape))
verges = verges.difference(merge(*[b[-1].buffer(.5) for b in beds]))
grids = band(R, -1, 1.9, 6.6, 815, 835).intersection(plantable)                 # concrete lattice with grass
pads = merge(R.cut(-6.2, -4.2, 789.5, 792), R.cut(-9, -7, 794, 797), R.cut(8.9, 11, 792.5, 796), F.cut(5.1, 8.2, 375.7, 379.6), F.cut(3, 4.3, 377, 381.8),
             solar((-17.9, -19.3), (-16, -19.5), (-15.7, -17.8), (-17.7, -17.6)), solar((-20, -13.6), (-18.3, -13.9), (-18.1, -11.6), (-19.8, -11.4))).intersection(verges)
verges = verges.difference(merge(grids, pads))
holes = merge(verges, grids, *[b[-1] for b in beds])

# Kerbs ---------------------------------------------------------------------------------------------
bordes = scene.part('Suelo', 'Near Bordillos')
ARM = solar((-27.24, -30), (-27.24, -23.09), *reversed(PUNTA[-9:]), (-16.6, -30))                  # roadway of the Calle 50 model along the new corner
kerb_line = walk.boundary.intersection(merge(road, avenues, ARM).buffer(.02)).difference(ramp_area.buffer(.01))


def near(p, r):
    return Point(p).buffer(r)


BLUES = [near(DIPS[0][0], 2.1), near(DIPS[1][0], 1.9), solar((-9, -15.7), (-9, -12.8), (-6, -12.8), (-6, -15.7)), solar((1, -6), (1, -1.8), (10, -1.8), (10, -6)), solar((14.5, -24), (14.5, -16.6), (19, -16.6), (19, -24)),
         R.cut(-7.3, -5, 666.5, 681.5),
         solar((88, -15.6), (88, -12.4), (91, -12.4), (91, -15.6)), solar((97.5, -12.7), (97.5, -14.9), (101.8, -14.9), (101.8, -12.7)), O.cut(-12, -6, 160.5, 163.5)]
EARTH = merge(F.cut(-6, 6, 296, 362), M.cut(0, 9, 577, 616))
HIERBA = M.cut(-9, 0, 566, 621)
GASTADO = merge(F.cut(-2, 12, 372, 412), R.cut(-12, .5, 774, 812), F.cut(0, 9, 412, BOCA-4), solar((-17.5, -21.9), (-14, -21.9), (-14, -15), (-17.5, -15)))         # broken, unpainted edges
LISO = solar((1, -14.5), (10, -14.5), (10, -6), (1, -6)), solar((14, -16.6), (24, -16.6), (24, -1), (14, -1)), solar((-12, -3), (-5, -3), (-5, 60), (-16, 60))    # bare concrete
YELLOWS = [(O, -1, 47, 138), (O, -1, 153, 192), (O, 1, 118, 154), (O, 1, 165, 196), (O, 1, 12, 22), (F, -1, 378, 412), (R, -1, 606, 772),
           (M, 1, 509, 577), (M, 1, 680, 694), (M, -1, 512, 534), (M, -1, 641, 690), (M, 1, 621, 636), (M, 1, 645.5, 654), (R, 1, 766, 790), (F, 1, 364, 370)]
mouths = merge(curves.buffer(.5), spurs['Garaje'].buffer(.4), SALIDA.buffer(.4), RAMPA.intersection(solar((112, -20), (128, -20), (128, -12), (112, -12))).buffer(.4))
zones = [(BLUE, merge(*BLUES)), (LAWN, HIERBA), (ground_('857a69', 'soil'), EARTH), (ground_('6f695d', 'soil'), GASTADO), (STONES[2], merge(*LISO)),
         (FADED, solar((-29, -24.5), (-29, -22), (-14, -22), (-14, -24.5)))]
fixed = len(zones)
zones += [(YELLOW, merge(solar((-9, -24.5), (-9, -2), (34, -2), (34, -24.5)), R.cut(-9, -.5, 662, 688)))]
zones += [(YELLOW, merge(c.cut(off(c, k, -1.5), off(c, k, 1.5), a, b, 1), c.cut(off(c, k, -.6), off(c, k, 12), a, b).intersection(mouths))) for c, k, a, b in YELLOWS]
for c in (O, F, R, M):
    s = SPAN[c][0]
    while s < SPAN[c][1]:
        size = rng.uniform(5, 12)
        for k in (-1, 1):
            zones.append((rng.choice(STONES), c.cut(0, 17*k, s, s+size)))
        s += size
zones.append((STONES[0], scene.frame.buffer(9)))
scrape = merge(*[blob(c, s, edge(c, k)(s), rng.uniform(.4, 1.3), .8) for c, k, a, b in YELLOWS for s in [rng.uniform(a, b) for _ in range(round((b-a)/9))]])
zones.insert(fixed, (FADED, scrape.intersection(merge(*[z[1] for z in zones[fixed:fixed+1+len(YELLOWS)]]))))
left, line = kerb_ring, kerb_line
for color, zone in zones:
    lay(bordes, color, left.intersection(zone), O, fine=fine)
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
    riser(bordes, STONES[1], shape.boundary.difference(merge(foot, TAKEN).buffer(.02)), lambda x, z: slope(x, z)-.01, acera, 1)

# Sidewalk floors --------------------------------------------------------------------------------------
aceras, sueltos = scene.part('Suelo', 'Near Aceras'), scene.part('Suelo', 'Near Tierra y césped')
left = paved.difference(holes)
for color, shape in ((ground_('938a7a', 'broom'), cascotes), (LAWN, matas), (ground_('857a69', 'soil'), TIERRA)):
    lay(aceras, color, left.intersection(shape), M)
    left = left.difference(shape)
for c, k, s0, s1, deep, color in DRIVES:
    shape = band(c, k, 0, deep, s0, s1)
    lay(aceras, color, left.intersection(shape), c)
    left = left.difference(shape)
# Dark diagonal bands in the pink paving, about one every twelve metres.
def slant(c, k, s, lean=3.4, width=.85):
    p, q = c.at(s, edge(c, k)(s)-k)[0], c.at(s+lean, edge(c, k)(s)+k*17)[0]
    return LineString([p, q]).buffer(width/2, cap_style='flat')


rosa = merge(band(R, -1, 0, None, 598, 772), band(F, -1, 0, None, 376, BOCA), CORNER, O.cut(-60, 0, 0, 142), band(M, 1, 0, None, 509, 520), ISLAS).difference(OESTE)
bands = merge(*[slant(R, -1, s) for s in range(616, 760, 12) if not 654 < s < 684], *[slant(F, -1, s, -3.4) for s in (396, 408)],
              LineString([R.at(771.5, -1)[0], R.at(764, -11.9)[0]]).buffer(.42, cap_style='flat'), *[slant(O, -1, s) for s in (60, 72, 84, 96)]).intersection(rosa)
plates = merge(*[c.cut(v-b, v+b, s-a, s+a) for c, s, v, a, b in ((R, 756.6, -6.9, .5, .35), (F, 391, -9.2, .55, .4), (R, 766.2, -7.4, .45, .45), (O, 52.4, -10.6, .4, .4), (O, 71, -11.2, .45, .45), (O, 100.5, -11.9, .45, .45),
                                                             (R, 695.5, -5.2, .5, .35), (R, 740.5, -5.4, .5, .35),
                                                             (M, 531, 7.4, .5, .35), (R, 626, -5.4, .5, .35))], solar((-5, -19.5), (-4.6, -20.4), (-2.3, -20), (-2.8, -19.1)))
blue_tiles = merge(*[c.cut(v-.3, v+.3, s-.55, s+.55) for c, s, v in ((R, 761.5, -5), *[(O, *O.sv(*p)) for p in lugar((-4.3, -9.4), (-1.9, -10.9), (-5.5, -15.3))])])
yellow_boxes = merge(*[M.cut(6.1, 7.5, s, s+5) for s in (516.5, 524, 547, 560, 567.5)],
                     *[Polygon([M.at(s, -5.9)[0], M.at(s+.25, -5.9)[0], M.at(s+1.35, -3.5)[0], M.at(s+1.1, -3.5)[0]]) for s in [645+1.1*i for i in range(10)]])
grooves = []
for c, (p, _) in zip((F, R), DIPS):
    s, v = c.sv(*p)
    grooves += [c.cut(v-3.6, v-.5, s-1.4+.4*i-.022, s-1.4+.4*i+.022) for i in range(8)]
grooves += [solar((a, b), (a, b+.045), (a+2.4, b+.045), (a+2.4, b)) for a in (.3, 7.95) for b in [-5.4+.42*i for i in range(7)]]
grooves += [solar((-7.2, b), (-7.2, b+.045), (-5, b+.045), (-5, b)) for b in [-15.5+.42*i for i in range(7)]]
for color, shape, c in ((ground_('5d6a78'), plates.intersection(rosa), O), (ground_('3f6db0'), blue_tiles, O), (FADED, yellow_boxes, M), (ground_('8a7767'), merge(*grooves), R), (BAND, bands, R), (PINK, rosa, R)):
    shape = left.intersection(shape)
    lay(aceras, color, shape, c, fine=fine)
    left = left.difference(shape)
FLOORS = [(F, 1, 296, 372, 'a39c90'), (F, -1, 296, 372, 'a89f92'), (F, 1, 376, BOCA, '9c968a'), (R, 1, 571, 770, 'a19b8f'), (R, 1, 776, 867, '9d978b'), (R, -1, 781, 867, 'a59e92'),
          (M, 1, 494, 592, 'aba293'), (M, 1, 592, 620, '8f897d'), (M, 1, 620, 694, 'a29a8d'), (M, -1, 494, 600, 'a7a093'), (M, -1, 600, 694, '9f998d'),
          (O, 1, 0, 52, 'a19a8e'), (O, 1, 52, 94, 'aaa396'), (O, 1, 102, 138, '9a9488'), (O, 1, 138, 184, 'b3ac9f'), (O, 1, 184, 216, 'a39c90'), (O, -1, 142, 216, 'a79f92')]
for c, k, s0, s1, code in FLOORS:
    zone = c.cut(0, 29*k, s0, s1)
    lay(aceras, ground_(code, 'broom'), left.intersection(zone), c, fine=fine)
    left = left.difference(zone)
lay(aceras, ground_('a19a8e', 'broom'), left, O, fine=fine)
# Joints of the cast slabs near the street.
joints = merge(*[band(c, k, .16, 2.6, s-.014, s+.014) for c, k, a, b, step in ((R, -1, 606, 766, 3), (O, -1, 56, 142, 3), (F, -1, 392, 410, 3), (M, 1, 512, 574, 3), (M, -1, 512, 562, 3), (R, 1, 606, 766, 3),
                                                                             (O, 1, 22, 92, 3), (O, -1, 153, 182, 3), (M, 1, 620, 690, 3)) for s in range(a, b, step)])
lay(aceras, JOINT, joints.intersection(paved.difference(merge(holes, plates, blue_tiles, yellow_boxes, entries))), O, offset=.012, fine=fine)

lay(sueltos, LAWN, verges, O, low)
riser(sueltos, STONES[1], verges.boundary, lambda x, z: low(x, z)-.01, acera, 3)
lay(sueltos, STONES[2], pads, R)
riser(sueltos, STONES[2], pads.boundary, lambda x, z: low(x, z)-.01, acera, 3)
bars = merge(*[R.cut(-9.5, 0, s-.05, s+.05) for s in [815+.5*i for i in range(41)]], *[R.cut(-1.4-.5*i-.05, -1.4-.5*i+.05, 814, 842) for i in range(3, 14)]).intersection(grids)
lay(sueltos, ground_('7c8a52', 'grass'), grids, R, low)
lay(sueltos, STONES[2], bars, R, offset=-.008)
riser(sueltos, STONES[2], grids.boundary, lambda x, z: low(x, z)-.01, acera, 3)
bare = merge(*[blob(c, s, v, n, w) for c, s, v, n, w in ((F, 303, 3.2, 2, .5), (F, 318, 3.4, 1.6, .5), (F, 337, 3.1, 2.6, .5), (F, 350, 3.3, 1.9, .5), (F, 311, -5.2, 1.8, .5), (F, 329, -5.3, 2.4, .5), (F, 346, -5.5, 2.2, .5),
                                                         (R, 800, -5.6, 2.8, 1.1), (R, 807, -4.4, 2, .6), (R, 656, 13.6, 2.6, .9), (R, 708, 13.4, 3, .8), (R, 756, 11.2, 2, .8), (R, 800, 11.2, 2.2, .6), (M, 608, 8.6, 2.6, 1.2),
                                                         (O, 162, -8, 1.8, .4), (O, 207, -9.6, 1.6, .7), (M, 560, -5.5, 1.8, .4))]).intersection(verges)
lay(sueltos, SOIL, bare, O, low, offset=.014)
verdor = scene.part('Vegetación', 'Near Césped y cubresuelos')
flora.tufts(scene, verdor, verges.difference(bare).buffer(-.15), low, .3, .13)


def bed_top(x, z):
    return acera(x, z)+.13


for c, k, s0, s1, a, b, rim, shape in beds:
    inside = shape.buffer(-.14)
    lay(sueltos, rim, shape.difference(inside), c, bed_top)
    lay(sueltos, LAWN if (c, s0) == (O, 138.5) or c is R else SOIL, inside, c, lambda x, z: bed_top(x, z)-.05)
    riser(sueltos, rim, shape.boundary, lambda x, z: acera(x, z)-.04, bed_top, 2)
    riser(sueltos, rim, inside.boundary, lambda x, z: bed_top(x, z)-.06, bed_top, 2)

# Bank down to the lots behind the open edges, and skirts.
plate = merge(walk, road)
block = Polygon([F.at(382)[0], F.at(BOCA-2)[0], O.at(4)[0], O.at(152, -6)[0], O.at(152, -16)[0], M.at(617, 12)[0], M.at(617, 5)[0], M.at(509)[0], R.at(600)[0]])
bank = plate.buffer(1.4, join_style='mitre').difference(merge(plate, solid, block, avenues.buffer(1.6), TAKEN, CASA, PATIO, *[c.cut(-half, half, min(end, end+way*3), max(end, end+way*3)) for c, end, way, half, *_ in ENDS]))
bank = merge(*[g for g in polygons(bank.intersection(scene.frame.buffer(6))) if g.area > .15])
taludes = scene.part('Suelo', 'Near Taludes')
lay(taludes, ground_('74804f', 'grass'), bank, O, lambda x, z: ground(x, z)-.06+(WALK+.04)*max(0, 1-plate.distance(Point(x, z))/1.4))
rim = plate.boundary.difference(merge(bank, avenues, TAKEN.buffer(.03)).buffer(.05))
riser(taludes, STONES[1], rim, lambda x, z: ground(x, z)-.1, lambda x, z: finish(x, z)-.01 if road.distance(Point(x, z)) < .03 else acera(x, z)-.01, 5)

# The rest of the four ways, as the base map draws them: a pale casing and the carriageway on it, twelve metres a step.
cintas = scene.part('Suelo', 'Cintas de las vías')
for c, ref, width, s0, s1 in ((O, 'w660840510', 10, 216, 456.1), (F, 'w368474195', 7, 0, 296), (R, 'w37959059', 7, 0, 571), (M, 'w38024044', 7, 0, 494)):
    s1, cream, grown = min(s1, c.length), 'fff6da' if width >= 9 else 'f4efe2', s0 == 216
    stops = sorted({*c.marks, *(s0+(s1-s0)*i/ceil((s1-s0)/12) for i in range(ceil((s1-s0)/12)+1)), *((s0+3*i) if grown else (s1-3*i) for i in range(5))})
    stops = [s0, *[s for s in stops if s0+.6 < s < s1-.6], s1]
    stops = [s for s, t in zip(stops, stops[1:]) if t-s > .3]+[s1]
    far_ = {s: min(1, abs(s-(s0 if grown else s1))/12) for s in stops}

    def point(s, t, wide, lift=0):
        """Draped next to my roadway, then a straight line from side to side as in the base map."""
        p, q, r = (c.at(s, wide*(k-.5))[0] for k in (0, t, 1))
        return *q, ground(*q)*(1-far_[s])+(ground(*p)*(1-t)+ground(*r)*t)*far_[s]+ribbon(width)+lift

    # Where a plain street crosses under the ribbon, the stations around it rise until the ribbon clears it. Both ends stay put.
    alto = dict.fromkeys(stops, 0)
    for a, b in zip(stops, stops[1:]):
        need = 0
        for t in [i/10 for i in range(11)]:
            p, q = point(a, t, width), point(b, t, width)
            for k in [i/12 for i in range(13)]:
                x, z, y = (u+(v-u)*k for u, v in zip(p, q))
                under = llana(x, z)
                need = max(need, under+.06-y) if under is not None else need
        for s in (a, b):
            alto[s] = max(alto[s], need)
    alto[stops[0]] = alto[stops[-1]] = 0
    for a, b in zip(stops, stops[1:]):
        fa, fb = far_[a], far_[b]
        n = 1 if min(fa, fb) == 1 else 4
        quads_ = [(a, b, k/n, (k+1)/n, width, 0, blend(ASPHALT[1], cream, (fa+fb)/2)) for k in range(n)]
        shade_ = blend('8f8a80', 'abaea6', (fa+fb)/2)
        m = ceil((b-a)/1.5)                                                     # the casing opens where a side street joins
        libre = {k: [llana(*c.at(a+(b-a)*(i+.5)/m, k*(width/2+.5))[0]) is None for i in range(m)] for k in (-1, 1)}
        if all(libre[1]+libre[-1]):
            quads_.append((a, b, 0, 1, width+2, -.08, shade_))
        else:
            for k, free_ in libre.items():
                i = 0
                while i < m:
                    j = i
                    while j < m and free_[j]:
                        j += 1
                    if j > i:
                        edge_ = (0, 1/(width+2)) if k < 0 else (1-1/(width+2), 1)
                        quads_.append((a+(b-a)*i/m, a+(b-a)*j/m, *edge_, width+2, -.08, shade_))
                    i = j+1
        for p, q, t0, t1, wide, lift, code in quads_:
            ring = []
            for s, t in ((p, t0), (q, t0), (q, t1), (p, t1)):
                u, v = point(a, t, wide, lift+alto[a]), point(b, t, wide, lift+alto[b])
                k = (s-a)/(b-a)
                ring.append(tuple(e+(f-e)*k for e, f in zip(u, v)))
            for tri in ((0, 1, 2), (0, 2, 3)):
                cintas.face(ground_(code), *[ring[i] for i in tri])

# Plain underlay for the middle and far levels. Pale floors stay pale in it, or its asphalt would show through them.
pale, menores = {}, []
for code, shape in claros:
    for g in polygons(shape):
        if g.area > 20:
            pale.setdefault(code, []).append(g)
        elif g.area > .01:
            menores.append((code, g))
for code, g in menores:                                                         # stains and patches join the floor around them
    host = next((c for c, gs in pale.items() if any(h.distance(g) < .02 for h in gs)), code)
    pale.setdefault(host, []).append(g)
pale = {c: merge(*[g.buffer(.02) for g in gs]) for c, gs in pale.items()}
CUESTA = solar((12, -13), (12, -1.8), (25.5, -1.8), (20, -13))                     # the paving climbs here: finer triangles
for name, size, drop in (('Mid Base', 20, .07), ('Base lejana', 20, .22)):
    under = scene.part('Suelo', name)

    def height(x, z, drop=drop):
        return max(ground(x, z)+.06, finish(x, z)-drop)

    for code, shape, level in (('5f5e5c', road.difference(merge(*pale.values())), height), *[(code, g, lambda x, z: height(x, z, drop+.1)) for code, g in pale.items()], ('b7a08d', walk.intersection(rosa).difference(merge(verges, CUESTA)), lambda x, z: acera(x, z)-drop),
                               ('857a69', TIERRA, lambda x, z: acera(x, z)-drop-.05), ('a39c90', walk.difference(merge(rosa, verges, TIERRA)), lambda x, z: acera(x, z)-drop-(.08 if x > 100 and z < -1530 else 0)), ('6c8a3b', verges.simplify(.1), lambda x, z: acera(x, z)-drop)):
        scene.sheet(under, ground_(code), merge(*[g for g in polygons(shape.simplify(.13 if name == 'Mid Base' else .08)) if g.area > (1.5 if name == 'Mid Base' else 5)]), level, size=size)
    scene.sheet(under, ground_('b7a08d'), walk.intersection(CUESTA), lambda x, z: acera(x, z)-drop, size=1.5 if name == 'Mid Base' else 4)

# Trees ------------------------------------------------------------------------------------------------
Q = kit.Local


def spot(c, s, v):
    """Place beside an axis. The local +v axis looks at the roadway."""
    (x, z), a = c.at(s, v)
    return x, z, acera(x, z), (a if v < (MID(s) if c is R else 0) else (-a[0], -a[1]))


follaje, copas = scene.part('Vegetación', 'Near Follaje'), scene.part('Vegetación', 'Mid Troncos y copas')


def tree(kind, c, s, v, **options):
    x, z, h, _ = spot(c, s, v)
    if solid.distance(Point(x, z)) < .25 or road.distance(Point(x, z)) < .3 or TAKEN.contains(Point(x, z)):
        print('tree in the way', s, v)
        return
    if not walk.contains(Point(x, z)):
        h = ground(x, z)
    kind(scene, follaje, copas, x, z, h-.05, **options)
    clear.add(x, z, .45)
    scene.counts[kind.__name__] += 1


# Broad dark trees on the grass corner and along the north side of Ricardo Arango.
for c, s, v, tall, wide, painted in ((R, 796.5, -6.4, 9.5, 4.8, True), (R, 806, -7.2, 9, 4.4, False), (R, 826, -9.6, 7.5, 3.4, False), (R, 838.6, -5.6, 10, 5, False), (R, 850, -8.4, 7.5, 3.4, False),
                                     (R, 758, 14.5, 9, 4.4, False), (R, 750, 17, 8.5, 4, False), (R, 722, 15.5, 9.5, 4.6, False), (R, 709, 16.2, 8.8, 4.2, False), (R, 667, 16, 9, 4.3, False), (R, 651, 15, 8, 3.9, False),
                                     (R, 798, 13.2, 7.5, 3.4, False), (R, 618, 14, 8, 3.8, False), (M, 661.5, 9.2, 9.8, 4.8, True), (M, 611, 9.4, 7, 3.2, False), (M, 551, -9.6, 7.5, 3.4, False), (M, 574, -9.2, 7, 3.2, False),
                                     (F, 335, 9.5, 7, 3.2, False), (F, 391, 7.8, 9.5, 4.6, False), (F, 401.5, 8.4, 8.8, 4.2, False)):
    tree(flora.broad_tree, c, s, v, height=tall, spread=wide, painted=painted)
for s, v, tall in ((164.5, -12, 3.9), (170, -11.8, 3.6), (175.5, -12, 4)):          # small open trees before the bank
    tree(flora.round_tree, O, s, v, height=tall, spread=1.6, clipped=False)
for c, s, v, tall, reach in ((O, 68, 16, 4.8, 2.1), (O, 74.5, 16.3, 5.2, 2.2), (O, 171.5, 9.6, 5, 2.2), (O, 176, 9.8, 4.4, 2), (M, 664.4, -4.5, 1.5, 1.2),
                            (M, 672, -4.7, 1.3, 1.1), (M, 679.6, -5, 1.6, 1.2), (O, 210, 11, 6.2, 2.4), (F, tramo(37), 7.4, 5, 2.1)):
    tree(flora.palm, c, s, v, height=tall, reach=reach, fronds=13 if tall > 3 else 10)


def fan_palm(s, v, tall):
    """Fan palm with a brown trunk and a skirt of dry leaves."""
    x, z, h, _ = spot(M, s, v)
    lean = rng.uniform(-.3, .3)
    flora.limb(copas, ('Foliage', '8a7560', 'bark'), [(x, z, h-.1), (x+lean*.5, z, h+tall*.5), (x+lean, z, h+tall)], [.2, .15, .14], 7)
    flora.lobe(copas, ('Foliage', '8f8453', 'leaf'), rng, (x+lean, z, h+tall-.5), .75, .5, 1.5, 7)
    for i in range(44):
        a, t = i*2.39996+rng.uniform(-.2, .2), i/43
        rise = 1.3-2.5*t
        u, w = cos(a)*cos(rise), sin(a)*cos(rise)
        root = (x+lean+.1*u, z+.1*w, h+tall)
        hand = tuple(r+d*1.2 for r, d in zip(root, (u, w, sin(rise))))
        flora.card(follaje, ('Foliage', rng.choice(('5f7a3a', '6f8a45', '4f6a34', '7d9650')), 'palm'), rng, hand, (-cos(a)*sin(rise), -sin(a)*sin(rise), cos(rise)), rng.uniform(1.25, 1.55))
    clear.add(x, z, .4)
    scene.counts['palmas abanico'] += 1


fan_palm(649.2, 9.2, 5.4), fan_palm(653, 8.9, 5.9)

# Hedges, planters and walls -----------------------------------------------------------------------------
setos, muros = scene.part('Vegetación', 'Near Setos'), scene.part('Mobiliario', 'Mid Muros y jardineras')


def run(c, v, s0, s1, step=3):
    n = max(1, ceil((s1-s0)/step))
    return [c.at(s0+(s1-s0)*i/n, v(s0+(s1-s0)*i/n) if callable(v) else v)[0] for i in range(n+1)]


def low_wall(c, v, s0, s1, tall, thick, code, foot=-.1):
    """Straight pieces between stations, each on its own level."""
    pts = run(c, v, s0, s1, 4)
    for p, q in zip(pts, pts[1:]):
        a, length = axis(p, q), hypot(q[0]-p[0], q[1]-p[1])
        ring = [shift(m, a, 0, k) for m, k in ((p, -thick/2), (q, -thick/2), (q, thick/2), (p, thick/2))]
        if walls.intersects(Polygon(ring)) or road.intersects(Polygon(ring)):
            print('wall in the way', s0, s1)
            continue
        muros.solid(('Concrete', code), [(*m, acera(*m)+foot) for m in ring], [(*m, acera(*m)+tall) for m in ring], foot=False)


def hedge(c, v, s0, s1, base=0., width=.7, height=.7, loose=False):
    flora.hedge(scene, setos, run(c, v, s0, s1, 5), lambda x, z: acera(x, z)+base, width, height, loose)
    scene.counts['setos m'] += round(s1-s0)


for c, k, s0, s1, a, b, rim, shape in beds:
    if c is M:
        for i in range(7):
            x, z, h, _ = spot(c, s0+2.4+3.8*i, off(c, k, (a+b)/2)(s0+2.4+3.8*i))
            flora.shrub(scene, setos, x, z, h+.06, rng.uniform(.45, .65))
    elif c is O and s0 != 138.5:
        hedge(c, off(c, k, (a+b)/2), s0+.9, s1-.9, .08, min(1.3, b-a-.75), .55)
for s in (162.6, 166.4, 170.2, 174, 177.8):                                     # clipped bushes along the verge, one by one
    hedge(O, -9.9, s-.95, s+.95, 0, 1.15, .75)
hedge(O, 12.6, 167, 181, 0, 1, 1.3), hedge(O, 15.4, 64.5, 78.5, 0, .8, .7)
hedge(R, 16.5, 699, 729, 0, .9, 1.2), hedge(R, 16.4, 788, 812, 0, .9, 1.1)
low_wall(F, 13.3, 390, 394, 1.5, .18, 'd5d2c8')
low_wall(R, 19.4, 645, 681, 2, .2, 'c9c6bc')
low_wall(F, 7.6, 314, 366, .7, .18, '5d7390')                                   # low blue wall with a fence on it
# Before the bank's car park: cage for refuse, rubble wall with a fence on it, sliding gate, and the wall again. Place from one solved camera.
low_wall(M, 7.6, 624.4, 629.4, .95, .3, '37342e'), low_wall(M, 7.6, 618.7, 620.6, .95, .3, '37342e')
low_wall(M, 9.3, 645, 646.2, 2.1, .5, 'd8d7d1')
low_wall(M, -7.6, 536, 576, 2.1, .1, '9fa5a6'), low_wall(M, -7.6, 576, 582, 2.4, .1, '3f8f93'), low_wall(M, -7.6, 582, 612, 2.4, .1, '33437c'), low_wall(M, -7.6, 612, 620, 2.4, .1, '3f8f93')    # plain hoardings
low_wall(M, 9.5, 614, 618.5, 2.2, .14, '85888b')
for s in (619.4, 625.2, 627.6):
    x, z, h, a = spot(M, s, 6.8)
    kit.planter(muros, x, z, h, .24, .5, 'dddbd4', a)
    flora.sansevieria(scene, setos, x, z, h+.45, .6)

# Furniture ------------------------------------------------------------------------------------------
postes = scene.part('Mobiliario', 'Mid Postes de alumbrado')
# One part per line, so that only the line with the highest pole joins the far level.
altos = [scene.part('Mobiliario', 'Mid Postes de '+name) for name in ('Obarrio norte', 'Arango', 'la Calle 54', 'Moisés Levy', 'Obarrio sur')]
cables, muebles = scene.part('Mobiliario', 'Near Cables'), scene.part('Mobiliario', 'Near Mobiliario')
WOOD, GOLD = ('Concrete', '6a5340'), ('Metal', 'd9a520')


def metal(code):
    return 'Metal', code


def cloth(code):
    return 'Concrete', code


def set_(make, c, s, v, r=.3, part=None, **options):
    x, z, h, a = spot(c, s, v)
    if not walk.contains(Point(x, z)) or not clear.take(x, z, r):
        print('no room', getattr(make, '__name__', ''), s, v)
        return
    make(part or muebles, x, z, h, a, **options)
    scene.counts[getattr(make, '__name__', 'pieza')] += 1


def street_lamp(part, x, z, h, a, tall=8):
    kit.light_pole(part, x, z, h, a, tall)


def utility(part, x, z, h, a, wood=False, foot='d9a520', block=False, tall=10.5, high=1.6, pipes=False, arm=0):
    """Concrete or brown wooden pole with two crossarms, as the pairs along the mall."""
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
    if arm:
        luminaria(part, x, z, h, a, arm)
    if foot:
        f.lathe(metal(foot), [(.215, 0), (.2, high)], 8, cap=False)
    if block:
        f.box(GOLD, -.38, .38, -.38, .38, 0, .5 if high < 2 else .95)
    for v, color in ((-.24, GOLD), (.24, metal('e4e2da'))) if pipes else ():          # conduits beside the pole, yellow below
        f.lathe([GOLD, color], [(.075, 0), (.07, 2.4), (.06, 4.6)], 6, v=v)


def luminaria(part, x, z, h, a, w):
    """Street light on an arm over the roadway, bolted to a pole at height w."""
    f = Q(part, x, z, h, a)
    f.bend(GREY, [(.1, w), (1, w+.4), (2.1, w+.66)], .03, 5)
    f.box(metal('8a8f90'), -.1, .1, 1.95, 2.6, w+.6, w+.72, foot=True)


def letrero(part, x, z, h, a):
    """Large road sign on side arms. Blank: green above, a pale band below. Size estimated from three cameras."""
    f = Q(part, x, z, h, a)
    f.box(GOLD, -.36, .36, -.36, .36, -.03, .5)
    f.lathe([GOLD, metal('a8a69f'), metal('a8a69f')], [(.13, .5), (.12, 2.4), (.1, 5), (.085, 8.9)], 8)
    for w in (6.2, 7.2, 8.2):
        f.box(metal('8f8d86'), -.04, .04, .06, 3.4, w, w+.08, foot=True)
    for lo, hi, color in ((5.9, 6.6, 'cfd2cc'), (6.6, 8.6, '1f6a49')):
        f.panel(metal(color), '-u', -.09, .7, 3.5, lo, hi)
    f.panel(metal('a39f95'), '+u', -.05, .7, 3.5, 5.9, 8.6)
    for v in (.7, 2.1, 3.44):
        f.box(metal('85827a'), -.05, .03, v, v+.06, 5.9, 8.6, foot=True)
    for w in (5.9, 8.54):
        f.box(metal('85827a'), -.05, .03, .7, 3.5, w, w+.06, foot=True)


def drum(part, x, z, h, a):
    """Pole-mounted grey transformer."""
    Q(part, x, z, h, a).lathe(metal('a3a8a8'), [(.02, 6.9), (.24, 6.9), (.26, 7), (.26, 7.75), (.2, 7.85), (0, 7.88)], 9, u=.42, cap=False)


def coil(part, x, z, h, a, r=.34):
    """Spare cable rolled up under the crossarm."""
    f = Q(part, x, z, h, a)
    f.bend(BLACK, [(r*cos(tau*i/9), r*sin(tau*i/9)) for i in range(10)], .035, 4)


def cluster(part, x, z, h, a):
    """Corner pole: three painted pipes on a yellow block against the wooden pole. Yellow, blue and red upwards."""
    utility(part, x, z, h, a, wood=True, foot=None, tall=11)
    f = Q(part, x, z, h, a)
    f.box(GOLD, -.48, .48, -.45, .45, -.02, .62)
    for u, v in ((-.25, .2), (.05, .28), (.28, .1)):
        f.lathe([GOLD, metal('6d9cc4'), metal('b5483a')], [(.095, .6), (.09, 2.2), (.085, 5.1), (.05, 6.3)], 7, u=u, v=v)


def lash(part, x, z, h, a):
    """Steel pole, blue above and yellow below, on a yellow block."""
    f = Q(part, x, z, h, a)
    f.box(GOLD, -.4, .4, -.4, .4, -.02, .55)
    f.lathe([GOLD, metal('5b87b0'), metal('9aa0a3'), metal('9aa0a3')], [(.17, .5), (.165, 2.1), (.15, 4.6), (.14, 8), (.11, 10.5)], 8)
    for w in (9.9, 8.7):
        f.box(DARK, -.05, .05, -.75, .75, w, w+.09, foot=True)


def sign(part, x, z, h, a, color='d8d6ce', shape='plate'):
    """Blank plate on a thin post."""
    if shape == 'plate':
        f = Q(part, x, z, h, a)
        f.lathe(GREY, [(.03, 0), (.03, 2.75)], 5)
        for u, n in ((-.032, '-u'), (.032, '+u')):
            f.panel(metal(color), n, u, -.24, .24, 1.95, 2.7)
    else:
        kit.sign_post(part, x, z, h, a, color=color, shape=shape)


def advert(part, x, z, h, a, color='b9c3c6'):
    """Slim free-standing panel on two feet, left blank."""
    f = Q(part, x, z, h, a)
    f.box(metal('5a5148'), -.09, .09, -.6, .6, .28, 2.5, foot=True)
    for v in (-.52, .45):
        f.box(metal('5a5148'), -.05, .05, v, v+.07, 0, .3)
    for u, n in ((-.092, '-u'), (.092, '+u')):
        f.panel(cloth(color), n, u, -.5, .5, .45, 2.38)


def hydrant(part, x, z, h, a):
    red = metal('b0392b')
    f = Q(part, x, z, h, a)
    f.lathe(red, [(.17, 0), (.17, .05), (.11, .07), (.11, .52), (.15, .55), (.14, .63), (.05, .74), (0, .77)], 8, cap=False)
    for k in (1, -1):
        f.bend(red, [(k*.08, .42), (k*.2, .42)], .055, 6)


def pipe(part, x, z, h, a, tall=.95):
    Q(part, x, z, h, a).lathe(GOLD, [(.07, 0), (.07, tall)], 7)


def grey_post(part, x, z, h, a):
    Q(part, x, z, h, a).lathe(metal('8c9093'), [(.08, 0), (.08, .95), (.05, 1.02)], 7)


def wood_post(part, x, z, h, a):
    Q(part, x, z, h, a).box(metal('a8803f'), -.05, .05, -.05, .05, -.05, .85)


def case(part, x, z, h, a, color='8b8160'):
    """Telephone cabinet with two doors on a plinth."""
    f = Q(part, x, z, h, a)
    f.box(CONC, -.62, .62, -.32, .32, -.02, .12)
    f.box(metal(color), -.56, .56, -.26, .26, .12, 1.55, foot=True)
    for u in (-.28, .28):
        f.panel(metal('9a9070'), '+v', .263, u-.24, u+.24, .2, 1.45)


def set_(make, c, s, v, r=.3, part=None, **options):
    x, z, h, a = spot(c, s, v)
    if not walk.contains(Point(x, z)) or not clear.take(x, z, r):
        print('no room', getattr(make, '__name__', ''), s, v)
        return
    make(part or muebles, x, z, h, a, **options)
    scene.counts[getattr(make, '__name__', 'pieza')] += 1


# Utility poles with heavy cable bundles: axis, station, offset and kind.
ISLOTE, CUÑA, FAROL, POSTE, PAREJA = (O.sv(*p) for p in lugar((-1.9, -19.2), (10.5, -20.9), (37, -18.6), (86.1, -15.1), (125.6, -11.7)))
ROWS = [[(O, *ISLOTE, 'isla'), (O, *FAROL, 'lash'), (O, *POSTE, 'claro'), (O, *PAREJA, 'brazo'), (O, 177, -8.2, 'plain'), (O, 203, -8.6, 'grey')],
        [(R, 608, -3.4, 'wood'), (R, 632, -3.4, 'plain'), (R, 648.8, -3.3, 'block'), (R, 702, -1.75, 'par'), (R, 726.5, -1.75, 'plain'), (R, 768.6, -6.3, 'cluster'), (R, 800, -3.4, 'grey'), (R, 833.6, -7.6, 'wood')],
        [(F, 300, -6.6, 'grey'), (F, 326, -6.8, 'wood'), (F, 362, -6.6, 'plain')],
        [(M, 521, -5.2, 'wood'), (M, 562, 5.9, 'wood'), (M, 607, 5.6, 'plain'), (M, 642.5, -4.6, 'plain'), (M, 679, -7.4, 'grey')],
        [(O, 26, 7.6, 'plain'), (O, 71.5, 9.7, 'grey'), (O, 104.5, 7.9, 'grey'), (O, 136.5, 8.9, 'grey'), (O, 183, 8.4, 'plain')]]
KINDS = {'par': dict(arm=7), 'brazo': dict(foot=None, arm=7.1), 'claro': dict(block=True, tall=12.4), 'isla': dict(wood=True, high=2.5, pipes=True), 'wood': dict(wood=True), 'plain': {}, 'block': dict(wood=True, block=True), 'grey': dict(foot=None)}
for row, mast in zip(ROWS, altos):
    tops = []
    for c, s, v, kind in row:
        x, z, h, a = spot(c, s, v)
        if (c, v) == (R, -1.75):                                                # the pairs stand in the slab, against the kerb
            h = finish(x, z)
        elif not walk.contains(Point(x, z)) or clear.hits(x, z, .2):
            print('pole', s, v)
        {'lash': lash, 'cluster': cluster}.get(kind, utility)(mast, x, z, h, a, **KINDS.get(kind, {}))
        clear.add(x, z, .5)
        scene.counts['postes'] += 1
        tops.append((x, z, h, a))
    if (x, z) and row[0][0] is F:                                               # the line of Calle 54 ends at the mall's corner
        tops.append(spot(R, 768.6, -6.3))
    first = tops[0][3]
    for v, w, r, sag in ((-.65, 10.1, .012, .5), (.65, 10.1, .012, .6), (-.4, 7.66, .02, .75), (.42, 7.66, .016, .9), (.05, 7.66, .028, .8), (-.28, 6.5, .034, 1), (.28, 6.5, .022, 1.15), (0, 6.3, .03, 1.3)):
        kit.wires(cables, [(*shift((x, z), a, 0, v if a[0]*first[0]+a[1]*first[1] > 0 else -v), h+w) for x, z, h, a in tops], sag, r)
for c, s, v, w in ((R, 768.6, -6.3, 6.6), (R, 768.6, -6.3, 7.1), (R, 702, -1.75, 6.2), (O, *ISLOTE, 6.3), (M, 562, 5.9, 6.2)):
    x, z, h, a = spot(c, s, v)
    coil(cables, *shift((x, z), a, rng.uniform(.3, .6), .25), h+w, a)
for (a, b), kind in (((-20.4, -21.3), dict(foot=None)), ((-17.9, -15.7), dict(wood=True, foot=None, tall=8.5)), ((-19.1, -8.6), dict(foot=None, tall=9))):    # poles on the grass corner
    x, z, h, d = spot(F, *F.sv(*lugar((a, b))[0]))
    utility(altos[2], x, z, h, d, **kind)
    clear.add(x, z, .5)
    scene.counts['postes'] += 1
Q(muebles, *spot(F, *F.sv(*lugar((-20.4, -21.3))[0]))).box(CONC, -.5, .5, -.5, .5, -.05, .95)
drum(altos[1], *spot(R, 648.8, -3.3)), drum(altos[3], *spot(M, 521, -5.2))
set_(street_lamp, R, 646, -3.2, .25, postes, tall=9)                             # the steel twin beside the wooden pole
for s in (701, 725.5):                                                          # the bare dark pole of each pair on the north front
    x, z, _, a = spot(R, s, -1.75)
    f = Q(altos[1], x, z, finish(x, z)-.05, a)
    f.lathe(('Concrete', '3f3731'), [(.17, 0), (.13, 8.2)], 7), f.lathe(GOLD, [(.215, 0), (.2, 1.6)], 8, cap=False)
    scene.counts['postes'] += 1
letrero(postes, *spot(O, *CUÑA)), clear.add(*spot(O, *CUÑA)[:2], .5)
x, z, h, a = spot(O, *O.sv(*lugar((126.9, -11.7))[0]))                           # bare dark pole and the post of the meter beside the ramp
Q(altos[0], x, z, h-.05, a).lathe(('Concrete', '3f3731'), [(.17, 0), (.13, 7.6)], 7)
x, z, h, a = spot(O, *O.sv(*lugar((129.2, -11.2))[0]))
Q(postes, x, z, h-.05, a).lathe(GREY, [(.045, 0), (.04, 5.6)], 6), Q(postes, x, z, h, a).box(metal('a9acab'), -.16, .16, .04, .24, 1.5, 1.95, foot=True)
set_(pipe, M, 523.5, -5.4, .2, tall=1.5)
for c, s, v, tall in ((M, 557, -5.4, 8), (O, 45, 7.3, 8.5), (O, 92.5, 9.2, 8.5), (O, 153, 9.2, 9), (F, 360, 5.3, 8.5), (R, 793, -8.6, 9.5), (R, 697, 10.6, 8), (R, 742, 10, 8)):
    set_(street_lamp, c, s, v, .3, postes, tall=tall)
# Signals on curved arms at the two mapped junctions.
for c, s, v, turn_, reach in ((O, 201.6, -7.8, 0, 5.4), (O, 181.5, -8.7, 0, 4.6), (M, 685.4, -5.8, 0, 3.6), (R, 785.8, -3.2, 0, 4.8), (R, 788.6, -2.6, 1, 4.6), (F, 364.5, 3.1, 0, 4)):
    x, z, h, a = spot(c, s, v)
    if not walk.contains(Point(x, z)) or not clear.take(x, z, .3):
        print('signal', s, v)
    kit.traffic_signal(postes, x, z, h, (a[1], -a[0]) if turn_ else a, reach)
    scene.counts['semáforos'] += 1
for c, s, v, color in ((O, 70.3, -10.2, 'b8c4c9'), (O, 101.6, -10.6, 'c98a63'), (O, 129.5, -10, 'c98a63'), (R, 641.6, -4.2, '5b6b82'), (R, 690.5, -4.6, 'b7c27d'), (R, 754.5, -4.6, 'b4564a')):
    set_(advert, c, s, v, .6, color=color)
for c, s, v in (*[(O, *O.sv(*p)) for p in lugar((130, -14), (129.95, -14.7), (129.9, -15.4))], (O, 117.7, 7.5), (O, 124.4, 7.9), (M, 648.2, 6.2), (M, 650.6, 6.2), (M, 654.6, 6.4), (M, 669.4, 5.6), 
                *[(F, *F.sv(*p)) for p in lugar((-17.3, -16.6), (-18.6, -11), (-20.3, -16.6))]):
    set_(pipe, c, s, v, .2)
for s in (626.6, 627.9, 629.2, 630.5, 631.8):                                    # low bollards in the grass strip
    set_(pipe, M, s, edge(M, 1)(s)+.55, .2, tall=.72)
for s in range(317, 366, 6):
    set_(wood_post, F, s, -5.1, .15)
set_(hydrant, R, 662.6, -4.6), set_(grey_post, R, 763.4, -7.2, .2), set_(hydrant, F, 360, -8.2)
set_(case, M, 651.4, 7.6, .7), set_(case, R, 794.6, -8.2, .7, color='8f9698'), set_(case, R, 649.5, 11.5, .7, color='5f7a62'), set_(kit.cabinet, O, 183.2, -11.5, .6, color='grey')
for c, s, v, color, shape in ((F, 361, 3, 'b0382f', 'round'), (R, 791.2, -4, 'c4553b', 'plate'), (O, 162, -7.9, '3f6db0', 'plate'), (O, 169.4, -7.9, 'd8d6ce', 'plate'), (O, 32, 7.3, 'd8d6ce', 'plate'), (R, 744.6, 10.1, 'd8d6ce', 'plate'),
                             (M, 683.6, 5.4, 'b0382f', 'round'), (R, 694.2, 10.1, 'b0382f', 'round'), (O, 105.9, 8.3, 'b0382f', 'round'), (M, 540, 5.6, 'd8d6ce', 'plate'), (R, 620, -2.7, 'd8d6ce', 'plate')):
    set_(sign, c, s, v, .2, color=color, shape=shape)
# White fluted post of the petrol station.
x, z, h, a = spot(O, 121, 8.4)
Q(postes, x, z, h, a).lathe(metal('e9e7e0'), [(.2, 0), (.2, 6.4), (.26, 6.5), (.26, 6.7)], 9)
# Yellow pipe railing on the east side of Calle Moisés Levy.
for s in range(534, 564, 3):
    x, z, h, a = spot(M, s, off(M, -1, .45)(s))
    Q(muebles, x, z, h, a).lathe(GOLD, [(.035, -.02), (.035, 1)], 5)
for w in (.5, .98):
    muebles.tube(GOLD, [(*(p := M.at(s, off(M, -1, .45)(s))[0]), acera(*p)+w) for s in range(534, 564, 3)], .032, 4)


def fence(c, v, s0, s1, foot, tall, color, gap=.16, rails=(.12, .5, .88), part=None, thick=.03):
    """Upright bars between rails."""
    part = part or muebles
    pts = run(c, v, s0, s1, 3)
    for p, q in zip(pts, pts[1:]):
        a, size = axis(p, q), hypot(q[0]-p[0], q[1]-p[1])
        f = Q(part, *p, acera(*p)+foot, a)
        rise = acera(*q)-acera(*p)
        f.box(color, -.04, .04, -.04, .04, -.05, tall+.06)
        for t in rails:
            part.tube(color, [(*p, acera(*p)+foot+t*tall), (*q, acera(*q)+foot+t*tall)], .025, 4)
        n = down(size/gap)
        for i in range(1, n):
            f.panel(color, '+v', 0, size*i/n-thick, size*i/n+thick, .03+rise*i/n, tall+rise*i/n)


BARROTES = metal('d3d5d4')
fence(M, 7.6, 624.4, 629.4, .95, 2.2, BARROTES, .18, thick=.042), fence(M, 7.6, 618.7, 620.6, .95, 2.2, BARROTES, .18, thick=.042)
fence(M, 7.75, 620.7, 624.3, .05, 3.1, BARROTES, .18, thick=.042), fence(M, 8.15, 629.4, 632.4, .05, 3.1, BARROTES, .18, thick=.042)
fence(M, 9.35, 646.3, 648.6, .05, 2.2, metal('b9bdbd'), .24)
fence(M, 9, 635.2, 640.4, .05, 2.2, BARROTES, .18, thick=.042)
# Faces of the rubble wall: one flat polygon a stone, over the dark joint of the wall itself.
for s0, s1 in ((624.5, 629.3), (618.8, 620.5)):
    (p, a), (q, _) = M.at(s0, 7.6-.17), M.at(s1, 7.6-.17)
    size = hypot(q[0]-p[0], q[1]-p[1])
    seeds = [(size*(i+.5*(j % 2)+rng.uniform(.15, .75))/ceil(size/.42), .95*(j+rng.uniform(.2, .8))/3) for i in range(-1, ceil(size/.42)+1) for j in range(3)]
    for cell in voronoi_polygons(MultiPoint(seeds), extend_to=box(0, 0, size, .95)).geoms:
        stone = cell.intersection(box(0, 0, size, .93)).buffer(-.042, join_style='mitre').buffer(.03, join_style='bevel')
        if stone.area > .01:
            tono = rng.choice(('5f594f', '6b655a', '57524a', '736c60', '4f4b45'))
            ring = [(*shift(p, axis(p, q), u), acera(*shift(p, axis(p, q), u))+w) for u, w in list(stone.exterior.coords)[:-1]]
            muebles.face(('Concrete', tono), *ring[::-1])
fence(F, 7.6, 314, 366, .7, 1.3, metal('2b2e30'), .6), fence(F, -9.3, 300, 363, 0, 1.9, metal('8f9496'), .9)
# Yellow studs in an uneven double row. They take the place of the lane line nearest the bank.
for i in range(round((BOTONES[1]-BOTONES[0])/.9)):
    for k in (-.11, .11):
        (x, z), a = O.at(BOTONES[0]+(i+rng.uniform(-.2, .2))*.9, -3.4+k)
        if road.contains(Point(x, z)) and rng.random() < .85:
            Q(muebles, x, z, finish(x, z), a).lathe(('Concrete', 'dca51f'), [(.06, .005), (.045, .035)], 6)


# Billboard tower on the corner west of Calle 54. Place and size were measured from three cameras (1.5 m), the bracing is drawn by eye.
# The terrain lies about 2 m higher here than in the photos, so the panel sits 2 m higher over the mall floor than measured.
def valla():
    todo, cerca = scene.part('Mobiliario', 'Valla de celosía'), scene.part('Mobiliario', 'Near Valla de celosía, tirantes')
    gris, claro = metal('a7abaa'), metal('c0c3c1')
    at = lambda a, b, h: (*lugar((a, b))[0], PISO+h)
    legs = [(-24, -15.7), (-21.8, -15.7), (-21.8, -13.5), (-24, -13.5)]
    niveles = [(-.6 if i == 0 else 27.6*i/9) for i in range(10)]
    for p in legs:
        todo.tube(gris, [at(*p, -.6), at(*p, 27.6)], .16, 6)
        for h in niveles[1:-1]:
            cerca.tube(gris, [at(*p, h-.1), at(*p, h+.1)], .23, 6)
    for p, q in zip(legs, legs[1:]+legs[:1]):
        for h0, h1 in zip(niveles, niveles[1:]):
            cerca.tube(gris, [at(*p, h1), at(*q, h1)], .06, 4)
            cerca.tube(gris, [at(*p, h0), at(*q, h1)], .045, 4), cerca.tube(gris, [at(*q, h0), at(*p, h1)], .045, 4)
    b0, b1, lo, hi = -19.7, -9.5, 6, 26.5
    for a, flip in ((-25.12, False), (-25, True)):                              # blank sheet, pale in front and bare behind
        ring = [at(a, b0, lo), at(a, b1, lo), at(a, b1, hi), at(a, b0, hi)]
        todo.face(metal('9da19f') if flip else ('Concrete', 'd9d8d2'), *(ring if flip else ring[::-1]))
    filo = [(b0, lo), (b1, lo), (b1, hi), (b0, hi)]
    for p, q in zip(filo, filo[1:]+filo[:1]):
        todo.tube(claro, [at(-25.06, *p), at(-25.06, *q)], .09, 4)
    cols, rows = [b0+(b1-b0)*i/6 for i in range(7)], [lo+(hi-lo)*i/8 for i in range(9)]
    for b in cols:
        cerca.tube(claro, [at(-24.55, b, lo), at(-24.55, b, hi)], .05, 4)
    for h in rows:
        cerca.tube(claro, [at(-24.55, b0, h), at(-24.55, b1, h)], .05, 4)
        for b in cols[::2]:
            cerca.tube(claro, [at(-25, b, h), at(-24.55, b, h)], .04, 4)
    for i, (h0, h1) in enumerate(zip(rows, rows[1:])):
        for j, (p, q) in enumerate(zip(cols, cols[1:])):
            cerca.tube(claro, [at(-24.55, p, h0 if (i+j) % 2 else h1), at(-24.55, q, h1 if (i+j) % 2 else h0)], .035, 4)
    cerca.solid(metal('7f8482'), [at(a, b, lo-.25) for a, b in ((-25, b0), (-24.1, b0), (-24.1, b1), (-25, b1))], [at(a, b, lo-.17) for a, b in ((-25, b0), (-24.1, b0), (-24.1, b1), (-25, b1))], foot=True)
    for p, q in (((-24, -19.5), (-21.3, -17.2)), ((-21.3, -17.2), (-21.2, -12)), ((-21.2, -12), (-21.1, -7))):    # white kerb around the foot
        (x0, z0), (x1, z1) = lugar(p, q)
        a = axis((x0, z0), (x1, z1))
        ring = [shift(m, a, 0, k) for m, k in (((x0, z0), -.09), ((x1, z1), -.09), ((x1, z1), .09), ((x0, z0), .09))]
        muros.solid(('Concrete', 'd5d3ca'), [(*m, acera(*m)-.1) for m in ring], [(*m, acera(*m)+.22) for m in ring], foot=False)


valla()


# Forecourt of Banco Aliado -----------------------------------------------------------------------------
def murete(points, lo, hi, thick=.22, code='e4e3de', part=None):
    """Wall on local points. lo and hi are heights over the mall floor."""
    for p, q in zip(points, points[1:]):
        m, n = lugar(p, q)
        a = axis(m, n)
        ring = [shift(c, a, e, k) for c, e, k in ((m, -thick/2, -thick/2), (n, thick/2, -thick/2), (n, thick/2, thick/2), (m, -thick/2, thick/2))]
        (part or muros).solid(('Concrete', code), [(*c, PISO+lo) for c in ring], [(*c, PISO+hi) for c in ring], foot=False)


def aliado():
    hierba = ('Foliage', '6f8a3a')
    for b0, b1, a1, top in ((-9.7, -4.8, 130.6, 1.8), (-4.8, .1, 130.6, 2.3), (.1, 6.2, 129.72, 2.75), (6.2, 13, 129.72, 3.15)):    # stepped planter with the palms
        ring = [(127.55, b0), (a1, b0), (a1, b1), (127.55, b1)]
        murete([*ring, ring[0]], .2, top)
        sueltos.face(ground_('6c8a3b', 'grass'), *[(*p, PISO+top-.1) for p in lugar(*[(a, b) for a, b in ring[::-1]])])
    for b, top, tall in ((-7, 1.7, 7.2), (-2.6, 2.2, 8.4), (2.7, 2.65, 7.4), (6.9, 3.05, 7), (10.6, 3.05, 7.6)):    # heights from a solved camera
        x, z = lugar((129, b))[0]
        flora.palm(scene, follaje, copas, x, z, PISO+top-.05, height=tall, reach=3.8, fronds=17)
        Q(postes, x, z, PISO+top-.05, (1, 0)).lathe([('Concrete', 'eeede8'), ('Foliage', '938c7d', 'bark'), ('Foliage', '9c9586', 'bark')], [(.29, 0), (.22, 1.3), (.2, tall*.45), (.15, tall-1.2)], 8, cap=False)
        scene.counts['palmas del banco'] += 1
    murete([(114.35, -4.6), (114.35, 2.5)], .8, 2.35, .3, '857a6f'), murete([(114.35, 2.5), (114.35, 9.3)], 1, 3.3, .3, '857a6f')
    murete([(114.4, 9.35), (120, 9.35)], 1.4, 5.3)                                  # white walls at the head of the ramp
    murete([(116.4, 9.1), (117.4, 7.7), (119.4, 7), (121.4, 7), (122.7, 7.7)], 2, 3.45), murete([(123.5, 10.2), (126.2, 10.2)], 2, 4.85), murete([(126.2, 10.2), (127.5, 10.2)], 2, 3.6)
    for p, q in (((133.9, -6), (134.5, -9.4)), ((139.5, -9.9), (146, -9.8)), ((148, -9.7), (156.5, -9.3))):
        pts = lugar(p, q)
        flora.hedge(scene, setos, LineString(pts).coords[:], lambda x, z: acera(x, z), .6, .5, False)
    x, z = lugar((136.9, -9.7))[0]
    Q(postes, x, z, finish(x, z), (1, 0)).box(PALE, -.3, .3, -.3, .3, -.05, .45)
    kit.light_pole(postes, x, z, finish(x, z)+.3, (-.4848, -.8746), 5.6)
    for a, b in ((134.1, -5.3), (157.8, -6.4)):
        x, z = lugar((a, b))[0]
        pipe(muebles, x, z, finish(x, z)-.02, (1, 0))
    paint(WORN, merge(*[solar((a, -9), (a+.12, -9), (a+.12, -6.6), (a, -6.6)) for a in (141.5, 144, 146.5, 149, 151.5, 154)]), O)
    for r_, h in ((3.1, .17), (2.5, .34)):                                           # round steps on the side of Calle Moisés Levy
        ring = [(158.3, 16-r_), *[(158.3+r_*.62*sin(pi*i/8), 16-r_*cos(pi*i/8)) for i in range(1, 8)], (158.3, 16+r_)]
        pts = lugar(*ring)
        muros.solid(('Concrete', 'a9a79f'), [(*p, acera(*p)-.05) for p in pts], [(*p, acera(*lugar((159, 16))[0])+h) for p in pts], foot=False)
    x, z, h, a = spot(M, 630.95, 7.55)                                                # cage for refuse bags on the walk, empty
    f = Q(muebles, x, z, h, a)
    marco, malla = metal('c9ccca'), metal('9fa3a2')
    U = [-1.7+.74*i for i in range(5)]
    for u in U:
        for v in (-.45, .4):
            f.box(marco, u-.045, u+.045, v, v+.06, 0, 2)
    for w in (.06, .88, 1.92):
        for v in (-.45, .4):
            f.box(marco, U[0], U[-1], v, v+.06, w, w+.09, foot=True)
        f.box(malla, U[0], U[-1], -.4, .4, w+.02, w+.04, foot=True)
    for w0, w1 in ((.15, .88), (.97, 1.92)):                                     # two rows of doors with a middle stile and mesh
        for u0, u1 in zip(U, U[1:]):
            for n_, v in (('+v', .44), ('-v', -.43)):
                f.panel(marco, n_, v, (u0+u1)/2-.02, (u0+u1)/2+.02, w0, w1)
                for i in range(1, 8):
                    f.panel(malla, n_, v-.02 if n_ == '+v' else v+.02, u0+.74*i/8-.006, u0+.74*i/8+.006, w0, w1)
                for i in range(1, 7):
                    w = w0+(w1-w0)*i/7
                    f.panel(malla, n_, v-.02 if n_ == '+v' else v+.02, u0+.05, u1-.05, w-.006, w+.006)
            f.box(DARK, (u0+u1)/2-.1, (u0+u1)/2+.1, .46, .5, (w0+w1)/2-.02, (w0+w1)/2+.02, foot=True)
    fence(M, 12.3, 645.2, 646, .05, 2.2, metal('b9bdbd'), .24)


aliado()
# Covers and grates.
for c, s, v, r in ((R, 700, -.2, .36), (R, 651.5, 6.4, .36), (R, 790, 4.4, .36), (R, 735, 6.1, .34), (O, 58, -1.8, .36), (O, 139, 1.8, .36), (O, 191, .4, .38), (M, 582, .9, .36), (M, 652, -1.2, .36), (F, 344, -1, .34), (F, *F.sv(*lugar((-10.6, -19))[0]), .36)):
    (x, z), a = c.at(s, v)
    kit.manhole(muebles, x, z, finish(x, z)+.016, a, r=r)
for c, s, v in ((R, 760.4, -5.6), (R, 774, -9.4), (O, 60.5, -10.2), (O, 95, -11.5), (R, 797.5, 10.2), (M, 537, 7.2)):
    x, z, h, a = spot(c, s, v)
    kit.manhole(muebles, x, z, h+.014, a, r=.3)
for c, s, v, size in ((R, 724, -1.2, 1.5), (R, 787, .4, 1.1), (R, 790, 6.6, 1.1), (O, *O.sv(*lugar((4.7, -9.6))[0]), .8), (O, 103, 6, 1), (M, 571, 4.4, 1), (F, 372.6, -3.4, .9)):
    (x, z), a = c.at(s, v)
    kit.drain(muebles, x, z, finish(x, z)+.016, a, length=size, width=.5)
scene.build('Avenida Nicanor de Obarrio, Calle 54 Este, Avenida Ricardo Arango y Calle Moisés Levy: calzadas, aceras, jardines y mobiliario', 115000, 4000)
