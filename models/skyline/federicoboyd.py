# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Avenida Federico Boyd, from Avenida Balboa north to Vía España.

Mapped (OpenStreetMap): centre lines of both carriageways, cross streets, service ways, building outlines, one retaining wall.
Measured on open street panoramas of 2024: kerbs, islands, lanes, paint, covers, walks, beds, lawns, drives, poles, trunks, palms,
walls, fences and posts. The 41 cameras were set together from lane lines, shared marks and mapped building corners. Places hold
to about 1 to 2.5 m along the avenue and 0.5 m across it near a camera, less far from one.
Estimated: every height, crown and planting size, the floor hidden by parked cars, and courts more than 12 m from the street.
Parts of the kerbs were being rebuilt in January 2024. They are drawn finished, as the rebuilt lengths and a photo of 2025 show them.
Poles, lights, wires, signs, posts, trees and covers stand only where a photo shows them. Signs and boards are blank.

Station s runs north along the mapped northbound carriageway, 0 at Avenida Balboa, 656 at Vía España. v is the offset, right (east) positive.
The southbound carriageway lies near v -12 and the planted median near v -6.
"""
from bisect import bisect_right
from functools import cache
from math import atan2, ceil, cos, hypot, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, MultiPoint, Point, Polygon, box, get_parts, prepare, voronoi_polygons  # noqa: E402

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


VIA = Axis([tuple(p) for i, k in enumerate(('w28878428', 'w1257501043', 'w372836812')) for p in scene.data[k]['points'][min(i, 1):]])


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


# Floors of the neighbouring scenes uruguay (Calles 47, 48 and 49 Este) and calledos (Calle 52 Este), in map metres, closed on their own side.
VECINOS = [Polygon(ring) for ring in (
    [(-741.88, -710.50), (-736.74, -686.65), (-732.35, -687.63), (-733.29, -691.71), (-733.14, -691.86), (-727.55, -693.08), (-726.68, -693.32), (-726.67, -693.28), (-725.45, -693.56), (-726.78, -699.74), (-727.21, -699.71), (-727.22, -699.78), (-726.81, -699.87), (-729.58, -712.72), (-733.59, -711.73), (-733.75, -712.31), (-733.96, -712.28), (-741.88, -710.50)],
    [(-762.32, -804.57), (-759.46, -792.02), (-756.72, -779.28), (-749.67, -780.75), (-745.77, -785.89), (-745.36, -785.93), (-747.09, -793.92), (-750.08, -807.13), (-762.32, -804.57)],
    [(-782.78, -895.00), (-780.31, -883.71), (-777.28, -870.38), (-769.15, -872.14), (-769.44, -873.56), (-765.39, -874.49), (-770.47, -897.23), (-780.75, -895.01), (-782.78, -895.00)],
    [(-832.13, -1160.88), (-830.00, -1150.32), (-830.00, -1150.00), (-829.90, -1149.81), (-825.09, -1150.78), (-828.23, -1165.19), (-831.19, -1179.23), (-835.66, -1178.33), (-833.92, -1169.71), (-832.13, -1160.88)])]
# The corners of Calles 47, 48 and 49 that uruguay leaves to this scene. Both files hold the same lines.
ESQUINAS = [Polygon(ring) for ring in (
    [(-739.75, -684), (-745.78, -711.96), (-738.75, -713.47), (-732.72, -685.52)],
    [(-761.13, -783.12), (-764.86, -799.96), (-757.81, -801.42), (-754.08, -784.59)],
    [(-781.87, -874.78), (-786.35, -894.92), (-779.31, -896.46), (-774.85, -876.37)])]
vecinos = merge(*VECINOS).difference(merge(*ESQUINAS))

# Section: outer kerbs. L is the west kerb of the southbound side, R the east kerb of the northbound side ------------------------------
L = Linea((0, -16.9), (20, -16.9), (49.6, -17), (56, -16.6), (61, -16.3), (104, -16), (110, -16.3), (165, -15.9), (178, -15.9), (201, -16.2), (226, -16), (240, -15.9), (257, -15.8), (266, -16), (282, -15.5), (296, -16), (328, -15.9), (336, -15.3), (350, -15.2), (360, -14.8), (372, -14.6),
          (389, -15), (391, -14.8), (457, -15), (486, -15), (530, -14.7), (552, -14.4), (560, -14.7), (575, -15.3), (597, -15.9), (622, -15.6), (640, -15.3))
R = Linea((0, 2.7), (10, 2.7), (20, 2.8), (36, 2.9), (54, 2.7), (76, 2.7), (84, 3.3), (88, 3.5), (104, 3.5), (152, 3.5), (158, 3.1), (175, 3.1), (190, 3.3), (205, 3.3), (216, 3.1), (220, 3.5), (233.5, 3.5), (239, 3.2), (276, 3.2), (292, 3.3), (333, 3.3), (345, 3.1),
          (372, 3.3), (391, 3.3), (392, 3.5), (430, 3.6), (448, 3.7), (456, 3.3), (469, 3.3), (482, 3), (499, 2.8), (514, 2.9), (536, 2.9), (560, 2.8), (578, 3.3), (592, 3.3), (596, 3), (640, 3), (652, 3.3))
NEGRA_E, AMARILLA_E = Linea((20, 2.15), (40, 2.2), (60, 2.35), (90, 2.95), (400, 3.05), (448, 2.95), (480, 2.6), (510, 2.35), (540, 2.4), (570, 2.8), (640, 2.55), (646, 2.5)), Linea((18, -3.2), (80, -3.3), (100, -3.25), (200, -3.2), (240, -2.8), (280, -2.8), (300, -3), (330, -3.1), (362, -2.8), (460, -2.75), (490, -3), (510, -3.3), (540, -3.5), (556, -3.4), (582, -3.3), (634, -2.85), (641, -3))
NEGRA_O, AMARILLA_O = Linea((20, -16.1), (50, -16), (60, -15.8), (104, -15.5), (180, -15.5), (270, -15.3), (330, -14.9), (380, -14.4), (420, -14.5), (480, -14.5), (540, -14), (570, -14.4), (600, -15.2), (630, -15)), Linea((28, -10.6), (60, -10), (90, -9.5), (150, -9.9), (200, -10), (270, -9.8), (300, -9.3), (330, -8.95), (360, -8.7), (420, -8.7), (460, -9.1), (510, -9), (550, -8.5), (600, -9.1), (628, -9.6), (637, -8))
CARRIL_E, CARRIL_O = Linea((0, -.2), (40, -.3), (100, -.2), (200, 0), (440, .1), (500, -.1), (510, -.5), (570, -.4), (584, .1), (640, .05)), Linea((20, -14.3), (30, -13.9), (60, -13), (270, -12.9), (330, -12), (360, -11.7), (450, -11.8), (480, -12.2), (540, -11.3), (570, -11.7), (600, -12.4), (630, -12.7))
# Mouths of the cross streets: roadway between the kerb returns, out to the neighbour or to the plain street.
BOCAS = {
    'Balboa': [(-1.5, 14), (3.5, 14), (3.6, 6.5), (5.5, 3.7), (9.5, 2.7), (22, 2.7), (22, -16.8), (16, -17.5), (12.4, -19.2), (11.3, -22), (11.8, -25), (13.9, -28.5), (16.9, -32.5), (11, -36), (2.5, -38.5), (-6.6, -35.2), (-3.5, -24), (-2, -14), (-1.5, 0)],
    '47': [(84, 0), (84, 3.3), (88, 4.1), (90.4, 5.5), (92.3, 7.2), (93.7, 9.6), (93.72, 14), (97.87, 14), (97.9, 9.6), (99.2, 7.2), (101, 5.5), (103, 4.1), (106, 3.5), (106, 0)],
    '48 E': [(178, 0), (178, 3.1), (182, 4), (185.1, 5.5), (187, 7.2), (188.27, 9.6), (188.3, 14), (192.3, 14), (192.35, 9.6), (193.7, 7.2), (195.6, 5.5), (198.6, 4.1), (203, 3.3), (203, 0)],
    '48 O': [(172, -12), (172, -15.9), (177.5, -16.6), (179.6, -18.6), (179.9, -25.5), (190.9, -25.5), (192, -20.5), (195.5, -17.3), (201, -16.2), (203, -12)],
    '49 E': [(270, 0), (270, 3.2), (274.8, 4), (277.8, 5.5), (279.7, 7.2), (281, 9.6), (281.05, 14), (285.2, 14), (285.22, 9.6), (286.5, 7.2), (288.5, 5.5), (291, 4), (295, 3.3), (295, 0)],
    '49 O': [(278, -12), (278, -15.6), (281.6, -16.8), (283, -19.5), (282.8, -25.5), (289.9, -25.5), (289.9, -20), (291.4, -17), (296, -16), (298, -12)],
    '50 E': [(368, 0), (368, 3.3), (374, 4.6), (376.9, 8), (377.2, 15), (386, 15), (386, 7), (387.7, 4.2), (392, 3.5), (394, 0)],
    '50 O': [(368, -12), (368, -14.7), (374.6, -15.4), (376.8, -18.6), (376.5, -25.5), (385.6, -25.5), (385.7, -19.8), (387, -16.3), (391, -14.8), (394, -12)],
    '51 E': [(464, 0), (464, 3.3), (469.6, 3.7), (471.6, 6), (472.6, 15), (479.9, 15), (479, 7), (480, 3.8), (484, 2.95), (486, 0)],
    '51 O': [(464, -12), (464, -15), (471, -15.3), (473.2, -17.5), (474.6, -25.5), (481.8, -25.5), (481.4, -18), (483, -15.6), (488, -15), (490, -12)],
    '52 E': [(558, 0), (558, 2.8), (563.4, 3.3), (565.9, 5.2), (566.6, 9), (566.62, 20), (575.7, 20), (575.8, 9), (576.1, 5.4), (577.8, 3.7), (582, 3.3), (584, 0)],
    'España': [(620, 3), (646, 3), (651.6, 3.8), (655.2, 6.3), (661, 11.4), (664.5, 7.3), (655.8, 0), (640.3, -12.9), (635.5, -18.3), (627, -27.4), (623.2, -24.4), (628.6, -22.8), (630.9, -20), (630.4, -17.3), (627.8, -15.5), (620, -15.6)]}
BORDES = {'Balboa': [(16.9, -32.5), (11, -36), (2.5, -38.5), (-6.6, -35.2), (-3.5, -24), (-2, -14), (-1.5, 0), (-1.5, 14), (3.5, 14)], '48 O': [(179.9, -25.5), (190.9, -25.5)], '49 O': [(282.8, -25.5), (289.9, -25.5)], '50 E': [(377.2, 15), (386, 15)], '50 O': [(376.5, -25.5), (385.6, -25.5)],
          '51 E': [(472.6, 15), (479.9, 15)], '51 O': [(474.6, -25.5), (481.8, -25.5)], 'España': [(661, 11.4), (664.5, 7.3), (655.8, 0), (640.3, -12.9), (635.5, -18.3), (627, -27.4), (623.2, -24.4)]}


def curva(pts, rounds=2):
    """Round the corners of a measured line. Both ends stay."""
    for _ in range(rounds):
        pts = [pts[0], *[(a[0]*(1-f)+b[0]*f, a[1]*(1-f)+b[1]*f) for a, b in zip(pts, pts[1:]) for f in (.25, .75)], pts[-1]]
    return pts


def redondo(pts, ends):
    """Turn the measured corner points into curves. The open ends stay."""
    out, n = [], len(pts)
    for i, b in enumerate(pts):
        a, c = pts[i-1], pts[(i+1) % n]
        if b in ends or -14 < b[1] < 2:
            out.append(b)
            continue
        k = [min(.45, 2.2/max(.1, hypot(b[0]-q[0], b[1]-q[1]))) for q in (a, c)]
        p, q = [(b[0]+(e[0]-b[0])*f, b[1]+(e[1]-b[1])*f) for e, f in zip((a, c), k)]
        out += [tuple(p[i]*(1-u)**2+2*b[i]*u*(1-u)+q[i]*u*u for i in (0, 1)) for u in (0, .25, .5, .75, 1)]
    return out


bocas = {k: poly(*redondo(pts, BORDES.get(k, ()))) for k, pts in BOCAS.items()}
# Median islands, drawn by the foot of their kerb. South tip, west side, north tip, east side.
KE, KO = AMARILLA_E.mas(-.32), AMARILLA_O.mas(.32)
PUNTAS = [([(20, -3.6), (16.6, -3.9), (15.1, -5), (15.7, -6.6), (18.4, -8.3), (24, -10)], [(81.5, -9.3), (85.6, -7.9), (86.9, -6.1), (86, -4.3), (83, -3.6)]), ([(106, -3.5), (102.9, -4.4), (102.1, -6.3), (103.1, -8.3), (107, -9.3)], [(177, -9.7), (180.6, -8.9), (182, -6.9), (181.3, -4.7), (178, -3.6)]),
          ([(208, -3.4), (204.5, -4.2), (203.1, -6.3), (204.2, -8.7), (208, -9.7)], [(276, -9.4), (279, -8.3), (280.1, -6.4), (279.1, -4.1), (276, -3.2)]), ([(302, -3.3), (299.2, -4.2), (298.3, -6.3), (299.2, -8.5), (302.5, -9)], [(366, -8.4), (370, -7.7), (371.6, -5.8), (370.5, -3.8), (367, -3.1)]),
          ([(396.5, -3.1), (392.8, -4.6), (391.1, -7.7), (392.2, -8.4), (396, -8.4)], [(463, -8.8), (466.6, -8), (467.6, -5.9), (466.6, -3.8), (463.5, -3.1)]), ([(490, -3.3), (487, -4), (485.9, -6), (487, -8.2), (490.5, -8.8)], [(554, -8.2), (558, -7.4), (559.7, -5.7), (558.6, -4), (555, -3.7)]),
          ([(584, -3.6), (580.9, -4.2), (579.7, -6), (580.6, -8), (584.5, -8.7)], [(632, -8.9), (637, -7.1), (640.2, -5.4), (641, -4.2), (640.2, -3.3), (637, -3.1)])]


def isla(sur, norte):
    a, b = sur[-1][0], norte[0][0]
    oeste = [(a+(b-a)*i/12, KO(a+(b-a)*i/12)) for i in range(1, 12)]
    a, b = norte[-1][0], sur[0][0]
    este = [(a+(b-a)*i/12, KE(a+(b-a)*i/12)) for i in range(1, 12)]
    return poly(*curva(sur, 2), *oeste, *curva(norte, 2), *este)


ISLAS = [isla(*p) for p in PUNTAS]
islas = merge(*ISLAS)
solid = scene.buildings
muros_ = solid.buffer(-.05, join_style='mitre')
free = scene.frame.difference(merge(muros_, vecinos))
trunk, mouths = corte(L, R, 15, 640), merge(*bocas.values())
entera = merge(*[g for g in polygons(merge(trunk, mouths).intersection(free)) if g.area > 5])
road = merge(*[g for g in polygons(entera.difference(islas)) if g.area > 1])

# Depth of the floor on both sides, as far as photos reach or to the walls and building outlines.
FONDO_E = [(81.5, 110, 9.4), (181, 200.5, 9.4), (275.5, 297.5, 9.4), (385, 388.6, 15), (515, 538.6, 9.6), (3, 36.5, 9.2), (36, 66.5, 14.5), (66, 92, 12), (100, 152.4, 7.95), (152, 176, 9.3), (175.6, 178.5, 11), (178, 185.8, 9), (194.6, 205.6, 9.8), (205, 234.6, 7.3), (234, 240, 10), (239.6, 279, 13.9), (288, 302, 9.65), (301.5, 311, 9.75), (310.5, 333.6, 9.75), (333, 346, 14), (345.5, 355.6, 8.2), (355, 362.4, 14.9), (362, 378, 11), (385, 412, 9.3), (411.6, 420.4, 12), (420, 431, 9.3),
           (430, 449, 13), (448.6, 473, 9.2), (478.6, 511.4, 9.2), (511, 515.4, 14), (515, 538.6, 7.2), (538, 556, 14.8), (555.4, 568, 13.5), (574.5, 642, 15.9), (641.5, 653, 14)]
FONDO_O = [(10, 30.6, -36), (30, 51.4, -25.5), (51, 79, -25.5), (78.6, 105, -25.4), (104.6, 181, -21), (191, 225.2, -20.2), (225, 242.3, -22), (242, 258.2, -20.2), (258, 264.2, -25.6), (264, 283.5, -25.6), (289.6, 377, -19.6), (385, 420.4, -19.7), (420, 433.6, -22.5), (433, 474.8, -22.8), (194, 201.6, -23.4), (481, 495, -18.8), (495, 523, -25), (522.6, 566.4, -19.2), (566, 612, -24), (611, 632, -24)]
zone = merge(*[corte(0, v, a, b) for a, b, v in FONDO_E], *[corte(-8, v, a, b) for a, b, v in FONDO_O])
walk = zone.intersection(free).difference(entera)
walk = walk.buffer(-.2, join_style='mitre').buffer(.2, join_style='mitre')
walk = merge(*[g for g in polygons(walk) if g.area > 3 and g.distance(road) < .1]).difference(merge(entera, solid, vecinos))
lados, walk = walk, merge(walk, islas.intersection(free))

# Heights ---------------------------------------------------------------------------------------------------
# Places where the floor comes down to the roadway: side, stations.
BAJADAS = [(1, 37.5, 53.5), (1, 152.6, 157.4), (1, 234.6, 238.8), (1, 301.5, 310.5), (1, 333.8, 344.4), (1, 355.6, 361.8), (1, 412.2, 419.8), (1, 430.8, 440.8), (1, 511.2, 514.6), (1, 538.6, 542.8), (1, 553, 558.5), (1, 596.4, 600.8), (1, 641.5, 645.5),
           (-1, 51.5, 104), (-1, 226.6, 239.2), (-1, 258.4, 263.8), (-1, 426.8, 432.3), (-1, 557.4, 561.4)]
# Level paths through the median: stations of both kerbs, at the east and the west end.
PASOS = [poly((35.5, -2.5), (37.9, -2.5), (37.9, -11), (35.5, -11)), poly((634.3, -2.2), (638.2, -2.2), (634.4, -10), (630.8, -10))]
pasos = merge(*PASOS)
corte_viejo = poly((591, -2.5), (600.6, -2.5), (600.2, -10), (591.4, -10))                       # old opening of the median, paved over
# Plain ribbons that stay on the map beside this floor. The wide ones are as high as this roadway, so it rises a little over them.
QUITADAS = {'w28878428', 'w1257501043', 'w372836812', 'w1257581788', 'w1434018544', 'w1575529366', 'w1257581787', 'w82306608'}
ANCHAS = [(line.buffer(width/2, cap_style='flat').buffer(.09*width, join_style='mitre'), .32+.015*width) for name, width, line in scene.roads if name not in QUITADAS and width >= 9 and line.distance(VIA.line) < 30]
for g, _ in ANCHAS:
    prepare(g)
rim = [(LineString([P(*q) for q in pts]), .32+.015*({'49 O': 7, '51 E': 7, '51 O': 7, 'España': 11.8}.get(k, 10.5))) for k, pts in BORDES.items()]
BOCA_52 = LineString([P(566.6, 13.27), P(575.72, 13.37)])                                     # the roadway of calledos starts low
PASTO_52 = LineString([P(555.8, 13.05), P(566.3, 13.2)])
rims = merge(PASTO_52.buffer(.01), *[g.buffer(.01) for g, _ in rim], BOCA_52.buffer(.01))
SERVICIO = merge(LineString([P(333.4, 14), P(345, 14)]), LineString([P(258, -25.6), P(264, -25.6)])).buffer(.01)           # drives that run on as plain service ways


@cache
def calle(x, z):
    """Roadway. It comes down to the plain street at every open end."""
    p, y = Point(x, z), ROAD
    for g, h in ANCHAS:
        d = g.distance(p)
        if d < 4:
            y = max(y, ROAD+(h+.03-ROAD)*(1-smooth(d/4)))
    for g, h in rim:
        d = g.distance(p)
        if d < 5:
            y += (h+.015-y)*(1-smooth(d/5))
    d = BOCA_52.distance(p)
    if d < 5:
        y += (.43-y)*(1-smooth(d/5))
    return scene.ground(x, z)+y


for g in ISLAS:
    prepare(g)


@cache
def acera(x, z):
    s, v = sv(x, z)
    p, y = Point(x, z), WALK
    d = PASTO_52.distance(p)
    if d < 5:
        y -= (.063+.0083*(s-557.2))*(1-smooth(d/5))                                            # down to the lower lawn of calledos
    for g in ISLAS:
        if g.distance(p) < .05:                                                                # the median rises toward its middle
            e = min(g.boundary.distance(p), pasos.distance(p), corte_viejo.distance(p))
            y += .26*min(1, max(0, e-.2)/1.8)
            return scene.ground(x, z)+y
    for k, a, b in BAJADAS:
        if a-1.3 < s < b+1.3:
            d = v-R(s) if k > 0 else L(s)-v
            if -1 < d < 3:
                y = min(y, WALK-(WALK-ROAD-.025)*smooth((min(s-a, b-s)+1.1)/1.1)*(1-smooth((d-.5)/2.3)))
    d = SERVICIO.distance(p)
    if d < 5:
        y = min(y, WALK-(WALK-.42)*(1-smooth(d/5)))
    return scene.ground(x, z)+y


def paso(x, z):
    """Paths through the median, almost level with the roadway."""
    return scene.ground(x, z)+ROAD+.03


scene.road_y, scene.walk_y = calle, acera
drop_zone = merge(*[corte(R.mas(-.1), R.mas(3.1), a-1.4, b+1.4) if k > 0 else corte(L.mas(.1), L.mas(-3.1), a-1.4, b+1.4) for k, a, b in BAJADAS], SERVICIO.buffer(5))
scene.detail = merge(drop_zone, rims.buffer(5.2)).intersection(merge(road, walk).buffer(.5))
prepare(scene.detail)

# Finishes ----------------------------------------------------------------------------------------------------
TAR, OLD, GASTO, ARENA = [ground_(c, 'asphalt') for c in ('47484b', '55565a', '63625f', '716d66')]                # fresh, older, worn and sandy asphalt
GREY, DARK, CLEAN = [ground_(c, 'broom') for c in ('8b8780', '7a7771', '98948b')]
WORN, PALE, COURT = [ground_(c, 'asphalt') for c in ('8b867d', '9b9386', '8a867e')]
VIEJO, CLARO, SUCIO, ROTO, GASTADO = [ground_(c, 'asphalt') for c in ('827f78', '8f8b83', '6c6a65', '63615c', '79766f')]
NEGRA, PAN = ground_('4f4f50', 'asphalt'), ground_('a39f95', 'asphalt')                 # PAN: concrete gutter of 2024
PLATE, GRISES, NUEVA = ground_('a39d90', 'slab'), ground_('8d8b86', 'slab'), ground_('b3afa4', 'broom')
LADRILLO, ROJIZA, ADOQUIN = ground_('ab6049', 'slab'), ground_('8f5a47', 'broom'), ground_('8f8878', 'block')
LAWN, DRY, THIN, VIVA = [ground_(c, 'grass') for c in ('506b31', '5d6b35', '656343', '58772f')]
SOIL, LITTER, ROJA = [ground_(c, 'soil') for c in ('66533e', '7b674e', '8a5a3b')]
EARTH, GRAVA, BARRO, HUMUS = [ground_(c, 'asphalt') for c in ('8d7b63', '77706a', '857663', '6a5a4a')]                     # pale packed earth, grey rubble, grey-brown soil
KERB, NUEVO, YELLOW, WHITE, BLUE, GASTADA = [ground_(c) for c in ('8f897d', 'b5b1a6', 'b08a3a', 'd6d4cb', '3c6ea8', 'aaa79e')]
CRACK, JOINT, GRATE, IRON, COVER, TACTIL = ground_('57534c'), ground_('6f6b63'), ground_('57534d', 'grate'), ground_('565452', 'grate'), ground_('a39e92', 'broom'), ground_('a69c84', 'tactile')
HERRUMBRE, PLANCHA = ground_('6f5b4c', 'grate'), ground_('52473f', 'asphalt')
NEGRO, GRIS, ACERO, AMARILLO = ('Metal', '202224'), ('Metal', '8f9496'), ('Metal', 'b4b9ba'), ('Metal', 'd0a02c')
CONC, CAL, CREMA, OSCURO, AZUL = [('Concrete', c) for c in ('a29c8f', 'd5d1c6', 'd9c7a8', '55504a', '3d6ca6')]
AMAR, MURO = ('Concrete', 'c0933a'), ('Concrete', 'd8d5cc')


def celdas(shape):
    """The 5 m terrain cells that touch a shape. Sheets use 2.5 m cells there, where the floor drops."""
    w, n, e, s = shape.bounds
    return merge(*[c for i in range(int(w//5), int(e//5)+1) for j in range(int(n//5), int(s//5)+1) if shape.intersects(c := box(5*i, 5*j, 5*i+5, 5*j+5))])


FINAS = {'rims': celdas(rims.buffer(5.2)), 'todo': celdas(scene.detail)}


def lay(part, color, shape, height, along=VIA.line, offset=0, fine=None, size=5):
    for where, cell in ((shape, size),) if fine is None else ((shape.difference(FINAS[fine]), 5), (shape.intersection(FINAS[fine]), 2.5)):
        scene.sheet(part, color, merge(*[g for g in polygons(where) if g.area > .006]), height, along, None, offset, cell)


def pintar(part, shape, layers, base, height, along=VIA.line, offset=0, fine=None, size=5):
    """Cover a shape once: each layer takes its share of what the earlier ones left."""
    left = shape
    for color, where in layers:
        lay(part, color, left.intersection(where), height, along, offset, fine, size)
        left = left.difference(where)
    lay(part, base, left, height, along, offset, fine, size)


def riser(part, color, edge, low, high):
    edge = edge.simplify(.025)
    scene.riser(part, color, edge.difference(scene.detail), low, high, 5)
    scene.riser(part, color, edge.intersection(scene.detail), low, high, 1.25)                    # short steps where the floor drops


def mancha(s, v, a, b, rough=.2, fino=2.4):
    """Ragged patch round a station."""
    n = max(10, int((a+b)*fino))
    wave = [(k, rng.uniform(0, tau), rng.uniform(.5, 1)*rough/k**.35) for k in (2, 3, 5)]
    return Polygon([P(s+a*r*cos(t), v+b*r*sin(t)) for t, r in ((tau*i/n, 1+sum(h*sin(k*tau*i/n+f) for k, f, h in wave)+rng.uniform(-.06, .06)) for i in range(n))]).buffer(0)


def rota(s, v, a, b):
    """Worn patch with a broken edge: angular bites and loose bits round it."""
    n = int(8+(a+b)*2.5)
    ring = [(tau*i/n+rng.uniform(-.1, .1), rng.uniform(.62, 1.12)) for i in range(n)]
    bits = [(rng.uniform(0, tau), rng.uniform(1.02, 1.35), rng.uniform(.06, .2)) for _ in range(int(2+a*.8))]
    shapes = [Polygon([P(s+a*q*cos(t), v+b*q*sin(t)) for t, q in ring]).buffer(0)]
    return merge(*shapes, *[Polygon([P(s+a*q*cos(t)+m*rng.uniform(.7, 1.3)*cos(k), v+b*q*sin(t)+m*rng.uniform(.5, 1)*sin(k)) for k in (0, 1.3, 2.6, 3.7, 5)]).buffer(0) for t, q, m in bits])


def ovalo(s, v, a, b, n=20):
    return Polygon([P(s+a*cos(tau*i/n), v+b*sin(tau*i/n)) for i in range(n)])


# Roadway -------------------------------------------------------------------------------------------------------
firme, aceras, bordes, pintura, tapas = (scene.part('Suelo', 'Near '+n) for n in ('Calzada', 'Aceras', 'Bordillos', 'Pintura vial', 'Tapas y rejillas'))
E_ = lambda a, b: corte(-6, 20, a, b)  # noqa: E731
O_ = lambda a, b: corte(-6, -40, a, b)  # noqa: E731
orilla = merge(corte(L.mas(.05), NEGRA_O.mas(-.12), 54, 372), corte(NEGRA_E.mas(.12), R.mas(-.05), 54, 372)).difference(merge(*[corte(20, -40, a, b) for a, b in ((82, 105), (178, 205), (279, 297))]))                     # dusty gutter outside the edge lines
parches = [(ROTO, merge(rota(197, 1, 2.5, 1.6), rota(199.5, 4, 1.2, 1.5), rota(122, 1.6, 4, .5), rota(64, 1.5, 3, .5), rota(313, 1.9, 4, .4), rota(345, 1.9, 5, .4), rota(88, -14.5, 2, .8), rota(604, 2.7, 4, .2))),
           (ARENA, merge(rota(364, 1.6, 4, .6), rota(97, 2.2, 3, 1.2), rota(188, -3, 3, 1.3), rota(286, -4, 3.5, 2))), (PAN, orilla.intersection(merge(corte(-12, -20, 240, 282), corte(-12, -20, 291, 371)))), (GASTADO, orilla),
           (ground_('5d5c5a', 'asphalt'), merge(rota(95.8, 9.4, 3.4, 2.4), rota(190.3, 9.4, 3.4, 2.4), rota(283.1, 9.4, 3.4, 2.4))), (ground_('52504d', 'asphalt'), rota(571.2, 13.4, 5.4, 3.6)),
           (TAR, merge(rota(66, -12, 3, .7), rota(140, -1.6, 4, .5), rota(255, .8, 5, .5)))]
pintar(firme, road, parches+[(ARENA, merge(E_(96, 182), O_(97, 178))), (GASTO, merge(E_(52, 96), E_(182, 300), O_(50, 97), E_(300, 372))), (OLD, merge(E_(-20, 52), E_(372, 400), E_(564, 670), corte(-6, -40, 622, 670), O_(-20, 50), O_(372, 392)))], TAR, calle, fine='rims')
edges = merge(walk, solid, vecinos).buffer(.06)
riser(firme, TAR, road.boundary.difference(edges), lambda x, z: scene.ground(x, z)-.1, calle)
riser(firme, TAR, road.boundary.intersection(vecinos.buffer(.06)), lambda x, z: calle(x, z)-.15, calle)                    # skirt under the seam with the neighbours

# Walks, beds and courts ----------------------------------------------------------------------------------------------
TRAMOS = [(18.5, 87), (101, 113), (150, 156), (170, 183), (207, 211), (363, 373), (390, 401), (485, 495), (549, 560.5), (579, 589), (622, 628), (636, 642)]                       # where the median kerb still shows its yellow
yellow = merge(islas.buffer(.3).intersection(merge(*[corte(-1, -12, a, b) for a, b in TRAMOS])).difference(merge(pasos.buffer(.5), corte(-2, -10, 589, 602))), corte(2, 5, 9, 36.5), corte(2, 6, 54, 58), corte(2.4, 9.3, 193, 205), corte(2, 9.3, 181.5, 189), corte(2, 9.3, 97, 102), corte(-15, -25, 12, 51.5), corte(2, 7, 353.5, 356), corte(-14, -20, 371, 377.3), corte(3, 4.4, 441, 447), corte(2, 9, 469.5, 474), corte(2, 5, 509.6, 511.3), corte(2, 5.5, 535, 537.2),
               corte(2, 6, 542.7, 546.5), corte(2.5, 4, 556, 563), corte(-14.5, -17, 469, 474), corte(-15, -19.5, 264, 266.5), corte(-15, -18, 615, 624), corte(2, 6, 648, 650))
yellow = yellow.difference(merge(*[corte(-26, 9, s, s+rng.uniform(.08, .6)) for s in (16*i+rng.uniform(0, 7) for i in range(40))]))       # worn paint
ring = walk.difference(walk.buffer(-.17, join_style='mitre')).intersection(road.buffer(.22, join_style='mitre'))
flush = merge(*[corte(R.mas(-.2), R.mas(1), a, b) if k > 0 else corte(L.mas(.2), L.mas(-1), a, b) for k, a, b in BAJADAS])
sendas = pasos.intersection(islas)
ring = ring.difference(pasos)
nuevo = merge(corte(-14, -19.5, 105, 224), corte(-14, -19.5, 240, 282.5), corte(-14, -18, 291, 371), corte(2, 5, 240, 333))                     # kerbs rebuilt in 2024
pintar(bordes, ring, [(WORN, flush), (YELLOW, yellow), (NUEVO, nuevo)], KERB, acera, fine='todo')
edge = walk.boundary.intersection(road.buffer(.06)).difference(pasos)
riser(bordes, WORN, sendas.boundary.intersection(islas.boundary.buffer(.01)), lambda x, z: calle(x, z)-.03, paso)
for color, part_ in ((YELLOW, edge.intersection(yellow)), (NUEVO, edge.intersection(nuevo).difference(yellow)), (KERB, edge.difference(merge(yellow, nuevo)))):
    riser(bordes, color, part_, lambda x, z: calle(x, z)-.03, acera)
floor = walk.difference(merge(ring, pasos))

PIE = mancha(103.6, 4.9, 2.1, 1.3, .25)                                                            # grass left round one palm foot
VERDE = [  # lawns and verges
    islas.difference(merge(pasos.buffer(.14), corte_viejo)),
    corte(5, 6.5, 8.5, 35.5), corte(R, 5.2, 104.6, 151.8), poly(*curva([(158.3, 3.2), (158.6, 4.9), (176, 4.9), (181, 4.9), (181, 3.6), (172, 3.1)], 1)), poly((176, 6.6), (183.4, 6.6), (183.4, 9), (171, 9), (173, 7.6)), corte(R, 5, 206.5, 233.8), corte(R, 4.6, 240, 268), corte(R, 4.8, 312, 333), corte(R, 5, 345, 354.4),
    corte(R, 5.5, 362.6, 372.4), poly((376.8, 8.8), (373.4, 7), (373.4, 11), (377, 11)), corte(R, 5.7, 389.5, 411.4), poly(*curva([(412.6, 3.75), (415.4, 3.9), (416.1, 4.7), (415.2, 5.3), (412.6, 5.6)], 1)), poly((386.25, 9.3), (387.1, 9.3), (387.1, 15), (386.25, 15)), poly((386.3, 8.4), (387.6, 5.9), (389, 5.9), (389, 7), (387.4, 9.3), (386.3, 9.3)), poly((388.1, 4.25), (389.6, 3.8), (389.6, 5.7), (388.1, 5.9)), corte(R, 5.5, 420.6, 430.2), corte(R, 5.1, 441.8, 469.6), corte(R, 4.9, 482.4, 510.6), corte(7.4, 9.2, 449.5, 469), poly((479.8, 6.4), (482.4, 6.4), (482.4, 9), (479.9, 9)),
    corte(R, 4.6, 515.2, 537.6), corte(R, 5.6, 543.6, 552.4), corte(R, 4.7, 578.6, 595.6), corte(R, 4.7, 601.4, 641), poly((578, 6.8), (583, 6.8), (583, 9.5), (578.4, 9.5)), corte(12.4, 15.9, 626, 641), corte(8.6, 13.5, 644.5, 653),
    poly(*curva([(16.5, -18.2), (13, -20), (12, -22.5), (12.6, -25.5), (14.3, -28.8), (15.6, -27.4), (13.9, -24), (13.9, -21.8), (15.2, -20), (18, -19), (26, -18.2), (27, -17.3)], 1)), poly(*curva([(16.4, -21.4), (19.8, -22.2), (19.9, -24.4), (17.4, -27.6), (15.8, -24.4)], 1)),
    corte(L, -17.5, 105, 180), corte(L, -17.8, 197, 225.6), corte(L, -17.6, 241, 257.5), corte(-16.8, -18.3, 265.6, 268), corte(-16.8, -18.3, 268.7, 270.5), corte(-16.8, -18.3, 271.3, 272.6), corte(-16.8, -18.2, 275.4, 282), poly((275, -19.8), (282, -19.8), (282.4, -25.5), (276, -25.5)),
    corte(L, -17.2, 389.5, 426.2), corte(L, -17.6, 433, 436.4), corte(L, -17.5, 437, 471), poly((467, 3.3), (469.7, 3.9), (470.9, 5.2), (467, 5.2)), poly((481.8, -17), (481.9, -23), (484.4, -23), (484.4, -17)), corte(L, -17.2, 484.4, 556.8), corte(L, -17.6, 562, 621.6), corte(-19.3, -22.6, 510, 522.6), PIE, poly((472, -19), (473.3, -19), (474, -22.6), (472.4, -22.6))]
verde = merge(*polygons(merge(*VERDE).intersection(floor)))
ORILLAS = Linea(*[(s, rng.uniform(0, 1.15)**1.6) for s in range(100, 480, 2)]), Linea(*[(s, rng.uniform(0, 1.15)**1.6) for s in range(101, 480, 2)])
raices = [(33, -7, 4), (79, -6.6, 2.6), (108, -6, 3.4), (147.5, -6, 4.2), (165, -6.2, 3.2), (178, -6.3, 2.6), (219.6, -6.4, 3), (225, -6, 2.8), (234.6, -6.2, 4.4), (243.4, -6.6, 3.4), (256, -6.4, 3), (348.8, -6.2, 3.2), (354.8, -6, 3), (405, -6, 3), (425, -6, 3.5), (442, -6, 4), (453, -6, 3.5), (500.5, -6.2, 1.8), (520.6, -6.2, 2.4),
          (551.6, -6, 2.4), (557.8, -5.6, 2), (583.4, -6.2, 2.4), (590, -6.4, 2.2), (605.6, -6, 2.6), (611, -6, 2.6)]
def medio(a, b):
    """Worn middle of the median: both edges wander, so grass is left along the kerbs."""
    e, o = [[(s, f(s)+k*(.2+g(s)+max(0, a+1.6-s, s-b+1.6)*.9)) for s in (a+(b-a)*i/n for i in range(n+1))] for n in (max(3, round((b-a)/2.6)),) for f, g, k in ((KE, ORILLAS[0], -1), (KO, ORILLAS[1], 1))]
    return poly(*e, *o[::-1])



TIERRA = [(LITTER, merge(*[mancha(s+rng.uniform(-.6, .6), v+rng.uniform(-.4, .4), r*.34, r*.24, .35) for s, v, r in raices]).intersection(islas)),
          (EARTH, merge(corte(L, -18.7, 29.5, 50.2).difference(mancha(48.6, -17.8, 1.6, 1)), merge(medio(128, 176), medio(240, 250), medio(262, 271.6), medio(345, 364), medio(412, 455), *[mancha(s, v, r*(.72 if s > 480 else 1), min(2.6, r*(.5 if s > 480 else .72)), .22, 3.6) for s, v, r in raices]).intersection(islas.buffer(-.17))).difference(merge(*[mancha(s, -6+w, rng.uniform(.6, 1.5), .45, .4) for s, w in ((131, 2), (139, -2.2), (152, 2.1), (157, -2.4), (161, 2), (174, -2), (231, -2.4), (238, 2.2), (247, -2), (327, 2), (334, -2), (346, 2), (360, -1.7), (416, 2.2), (421, -2), (430, 2), (439, -2.1), (449, 2), (452, -2))]))),
          (GRAVA, merge(rota(327, -5.6, 3.4, 1.5), rota(333.4, -7.4, 2, .8), rota(343, -6.6, 2, 1.1)).intersection(islas)), (EARTH, mancha(321, -6.2, 2.4, 1.6, .3).intersection(islas)),
          (BARRO, merge(corte(KE.mas(-.17), KO.mas(.17), 321.4, 346), rota(312, -6.1, 5.6, 2.3).intersection(islas.buffer(-.3)), mancha(308.5, -7, 2.4, 1.3, .3)).difference(merge(mancha(339.6, -4.7, 2.6, 1.3, .3), mancha(345, -4.4, 2, .9, .3)))),
          (BARRO, merge(corte(3.4, 9.3, 97, 106.5), rota(107, 6.9, 3.6, 2)).difference(PIE)),
          (ROJA, merge(corte(L, -17.2, 296.5, 371), mancha(595.5, 4, 1.6, .7), mancha(600.5, 4.1, 1.4, .6), mancha(595.5, 4, .2, .2))),
          (HUMUS, merge(corte(-5, -7.4, 312.6, 319.6), mancha(365, 4.6, 3, .9, .14, 6), mancha(445, 5.5, 2.6, 1, .14, 6), corte(8, 9.2, 484, 504), mancha(580, 8.3, 2, 1, .14, 6), mancha(643.1, 4.4, 2.6, 1.15, .14, 6), mancha(617, -22, 6, 1.8, .14, 6))),
          (THIN, merge(*[mancha(s, v, r*1.25, min(2.9, r*.8), .25, 2.6) for s, v, r in raices]).intersection(islas.buffer(-.17))),
          (THIN, merge(medio(229, 240), *[mancha(s, v, a, b, .3) for s, v, a, b in ((64, -6.3, 8, 2.2), (120, -6, 5, 2.2), (222, -6.3, 7, 2.6), (265, -6.1, 8, 2.2), (312, -6, 6, 2.2), (408, -6, 8, 2.2), (497, -6, 5, 2), (530, -6, 4, 2), (597, -6.1, 9, 2), (619, -6, 4, 1.8), (125, 4.3, 9, .6), (226, 4.2, 5, .6), (455, 4.3, 8, .6), (612, 4, 6, .5), (533, -16, 6, .8), (580, -16.6, 7, .8))])),
          (DRY, merge(*[mancha(s, v, a, b, .3) for s, v, a, b in ((26, -7, 5, 2), (48, -7, 6, 2), (213, -6.4, 5, 2), (305, -6, 4, 2), (463, -6, 3, 1.8), (491, -6, 4, 2), (626, -6, 4, 2), (399, 4.7, 7, .7), (400, -16, 6, .8), (500, -16.2, 7, .8), (610, -16.8, 7, .7))])),
          (VIVA, merge(corte(-14, -18.5, 385, 627), corte(3, 5.8, 389, 412), corte(3, 5.2, 441, 470), corte(-3, -9.5, 201, 218), corte(-3, -9.5, 269, 281), corte(-3, -9.5, 297, 308)).intersection(verde))]
TIERRA = [(c, g.intersection(floor)) for c, g in TIERRA]
CANTEROS = [  # raised beds: shape, wall height, wall colour, soil
    (poly((441.4, 6.5), (449, 6.5), (449, 10.5), (441.4, 10.5)), .55, ('Concrete', '857f74'), SOIL), (poly((503.4, 6.8), (510.8, 6.8), (510.8, 9), (503.4, 9)), .5, CONC, SOIL), (poly((633, 11.3), (636.4, 11.3), (636.4, 13), (633, 13)), .3, CAL, SOIL)]
CANTEROS = [(g.intersection(floor), *rest) for g, *rest in CANTEROS]
canteros = merge(*[c[0] for c in CANTEROS])
LOSAS = [  # paving, first match wins
    (KERB, pasos.buffer(.14).difference(pasos).intersection(islas)),
    (GASTO, corte_viejo),
    (LADRILLO, merge(corte(-15.4, -25.6, 264.2, 283.6))), (PLATE, corte(R, 5, 5, 36.5)), (WORN, corte(2, 14.5, 36.4, 54.5)), (COURT, corte(2, 14.5, 54.4, 66.5)), (PALE, corte(R, 12, 66, 92)), (CLEAN, corte(5.1, 7.9, 103, 152.4)), (VIEJO, corte(3, 9.3, 152.2, 158.2)), (NEGRA, poly((158, 7.3), (171, 7.3), (174.6, 9.4), (158, 9.4))), (CLEAN, corte(4.8, 7.4, 158, 184)),
    (PALE, corte(3, 9.4, 193, 206)), (WORN, corte(3, 9.4, 80, 94)), (GREY, corte(3, 9.4, 183, 189)), (PALE, corte(3, 9.4, 276, 281.5)), (GREY, corte(4.9, 7.3, 205.8, 234.4)), (WORN, corte(3, 10, 234.2, 239.6)), (NUEVA, corte(4.5, 6.6, 239.4, 279)), (NEGRA, corte(6.6, 14, 239.4, 271)), (CLARO, corte(6.6, 14, 271, 279)), (PALE, corte(3, 9, 288, 333.4)), (ROTO, rota(338, 5.5, 3.6, 1.2)), (VIEJO, corte(3, 14, 333.4, 345.4)), (GREY, corte(4.9, 8.4, 345, 355.6)),
    (ADOQUIN, corte(7.6, 15, 355.6, 362.4)), (WORN, corte(3, 7.7, 355.4, 362.5)), (DARK, corte(3, 11, 362.4, 378)), (CLEAN, corte(5.5, 15, 385, 412)), (WORN, corte(3, 12, 411.8, 420.2)), (DARK, corte(5.3, 9.3, 420, 431)), (SUCIO, corte(3, 13, 430.6, 441.4)), (GREY, corte(4.9, 7.5, 441, 470)), (PALE, corte(3.5, 9.3, 469.4, 484)), (GREY, corte(4.7, 9.2, 482, 511)),
    (SUCIO, corte(2.7, 14, 511, 515)), (GREY, corte(4.5, 6.8, 515, 538.4)), (PALE, corte(6.8, 9.6, 515, 538.4)), (SUCIO, rota(541, 7, 2.2, 3)), (VIEJO, corte(2.7, 15, 538.3, 543.4)), (PALE, corte(5, 15, 543.3, 556)), (WORN, corte(2.5, 13, 552, 567)), (PALE, corte(4.5, 7.2, 575, 596)), (ROTO, corte(R, 4.7, 596, 601)), (GREY, corte(4.5, 7.5, 596, 634)), (CLEAN, corte(4.5, 7.6, 634, 653)), (NEGRA, corte(7.5, 13, 585, 626)), (COURT, corte(7.5, 16, 583, 644)),
    (CLEAN, corte(-16.8, -20.3, 14, 27)), (CLARO, corte(-16.8, -25.6, 20, 51.4)), (SUCIO, merge(rota(58, -17.4, 5, .5), rota(70, -17, 4, .5), rota(92, -17, 6, .6), rota(83, -19, 4, 1.4))), (PALE, corte(-15.5, -25.6, 51, 79)), (CLARO, corte(-15.5, -25, 79, 105)), (NUEVA, corte(-17.4, -19.3, 104.8, 181)), (PALE, corte(-19.2, -21, 104.8, 181)),
    (NUEVA, corte(-16.2, -20.2, 191, 225.3)), (DARK, corte(-15, -22, 225.3, 240)), (NUEVA, corte(-15, -20.2, 240, 258.2)), (GASTADO, corte(-15, -25.6, 258, 264.2)), (NUEVA, corte(-16.8, -19.6, 289, 372)), (CLARO, corte(-14, -19.6, 371, 377)), (CLEAN, corte(-16.8, -19.7, 385, 426)), (WORN, corte(-14, -22.5, 426, 433)), (CLEAN, corte(-16, -19.4, 433, 474.5)), (PALE, corte(-19, -23, 433, 474)),
    (CLEAN, corte(-16.5, -18.8, 482, 522.6)), (GREY, corte(-16.5, -19.3, 522.5, 557)), (ROTO, rota(559.4, -16.4, 2, 1.1)), (GREY, corte(-14, -19.2, 557, 566)), (GREY, corte(-17, -20.2, 566, 614)), (SUCIO, corte(-15, -25, 614, 632)), (NEGRA, corte(-20.2, -24, 566, 612)), (COURT, corte(-15, -25, 612, 633))]
paved = floor.difference(merge(canteros, verde, *[g for _, g in TIERRA]))
pintar(aceras, paved, LOSAS, GREY, acera, fine='todo')
pintar(aceras, sendas, [(TACTIL, merge(poly((636, -3.9), (636.4, -3.9), (633.1, -8.5), (632.7, -8.5)), poly((634.9, -3.5), (637.5, -3.5), (637.2, -4), (634.6, -4)), poly((631.6, -8.4), (634.3, -8.4), (634.1, -8.9), (631.3, -8.9))))], CLARO, paso)
garden = scene.part('Suelo', 'Near Jardines')
cesped = lambda x, z: acera(x, z)+.012  # noqa: E731
vivo = merge(*polygons(merge(verde, *[g for _, g in TIERRA]).difference(canteros))).simplify(.03)
pintar(garden, vivo.intersection(lados), TIERRA, LAWN, cesped, fine='todo')
core = merge(*[g.buffer(-2, join_style='mitre').simplify(.06) for g in ISLAS])
for ring_ in (islas.difference(core), core):                                # the median is domed: cells follow the dome, level with its kerb
    pintar(garden, vivo.intersection(ring_), TIERRA, LAWN, acera)
scene.riser(garden, SOIL, merge(*polygons(vivo.intersection(lados))).boundary, lambda x, z: acera(x, z)-.04, lambda x, z: cesped(x, z)+.004, 5)                          # no slit between lawn and paving
riser(bordes, KERB, sendas.boundary.difference(islas.boundary.buffer(.01)), lambda x, z: scene.ground(x, z)+ROAD, acera)
outer = walk.boundary.difference(road.buffer(.06))
riser(aceras, KERB, outer.intersection(vecinos.buffer(.06)), lambda x, z: scene.ground(x, z)+.3, acera)                          # skirt under the seam
riser(aceras, KERB, outer.difference(vecinos.buffer(.06)).difference(solid.buffer(.12)), lambda x, z: scene.ground(x, z)-.2, acera)
riser(aceras, KERB, outer.intersection(solid.buffer(.12)), lambda x, z: scene.ground(x, z)-.1, acera)

# Plain underlay for the middle and far levels.
for name, size, drop in (('Mid Base', 10, -.12), ('Base lejana', 20, -.26)):
    under, flat = scene.part('Suelo', name), lambda x, z: scene.ground(x, z)+ROAD
    inner, sunk = verde.buffer(-.4), merge(drop_zone, pasos.buffer(.6))
    for color, shape, height in ((GASTO, road.intersection(merge(E_(52, 372), O_(50, 372))), lambda x, z: scene.ground(x, z)+ROAD-.02), (TAR, road.difference(merge(E_(52, 372), O_(50, 372))), lambda x, z: scene.ground(x, z)+ROAD-.02), (GREY, walk.difference(merge(inner, sunk)), lambda x, z: scene.ground(x, z)+ROAD+.05), (GREY, walk.intersection(sunk), flat),
                                 (LAWN, inner.difference(sunk), lambda x, z: scene.ground(x, z)+WALK)):
        shape = merge(*[g for g in polygons(shape.simplify(.4 if size < 11 else 1)) if g.area > (2 if size < 11 else 50)])
        scene.sheet(under, color, shape, height, VIA.line, offset=drop, size=size)

# Paint --------------------------------------------------------------------------------------------------------------
def marca(shape, color=WHITE, height=calle, offset=.014):
    lay(pintura, color, shape.intersection(road if height is calle else floor), height, offset=offset, fine='rims' if height is calle else 'todo')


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


raya(NEGRA_E, 24, 50), raya(NEGRA_E, 54, 84), gastada(NEGRA_E, 108, 152), gastada(NEGRA_E, 158, 176), gastada(NEGRA_E, 206, 234), raya(NEGRA_E, 240, 271), raya(NEGRA_E, 295, 333), raya(NEGRA_E, 345, 366), raya(NEGRA_E, 394, 465), raya(NEGRA_E, 485, 559), raya(NEGRA_E, 583, 645)
raya(NEGRA_O, 22, 50), gastada(NEGRA_O, 52, 104), raya(NEGRA_O, 104, 172), raya(NEGRA_O, 203, 278), raya(NEGRA_O, 297, 369), raya(NEGRA_O, 393, 465), raya(NEGRA_O, 489, 627.9)
trazos(CARRIL_E, 48, 84, 8, 50, 3.3), trazos(CARRIL_E, 108, 170, 8, 112, 3.3), trazos(CARRIL_E, 206, 268, 8, 212, 3.3), trazos(CARRIL_E, 296, 366, 8, 307, 3.3), trazos(CARRIL_E, 394, 484, 8.1, 401.8, 3.4), trazos(CARRIL_E, 486, 560, 7.9, 490, 3.3), trazos(CARRIL_E, 577, 636, 7.9, 583, 3.5)
trazos(CARRIL_O, 48, 92, 8, 51.5, 3.3), trazos(CARRIL_O, 100, 172, 8, 102, 3.3), trazos(CARRIL_O, 204, 276, 8, 213, 3.3), trazos(CARRIL_O, 298, 368, 8, 301.6, 3.3), trazos(CARRIL_O, 392, 612, 7.95, 408, 3.1), raya(CARRIL_O, 614.4, 630.3, .15)


def linea(pts, w=.13, color=WHITE, height=calle):
    marca(LineString([P(*q) for q in pts]).buffer(w/2, cap_style='flat', join_style='mitre'), color, height)


def contorno(pts, w=.14, color=YELLOW):
    linea(curva(pts, 2), w, color)


for i, (sur, norte) in enumerate(PUNTAS):                                                       # yellow line round every island, 0.3 m off its kerb
    line = ISLAS[i].buffer(.33).exterior.buffer(.065)
    line = line.difference(merge(corte(-2, -12, 200, 206.8), corte(-2, -12, 296, 302), corte(-7, -12, 296, 311)))               # bare tips
    marca(line.difference(merge(*[corte(-2, -12, s, s+rng.uniform(.05, .25)) for s in (rng.uniform(15, 642) for _ in range(9))])).simplify(.02), YELLOW)


def cebra(s0, s1, v0, v1, pitch=.95, w=.45, lean=0, worn=0):
    """Crossing bars along the traffic, between two offsets."""
    n, lado = int((v1-v0)/pitch+1e-6)+1, lambda: [rng.random()**2*.085*worn for _ in range(12)]  # noqa: E731
    for i in range(n):
        v = v0+pitch*i
        if not worn:
            marca(poly((s0, v), (s1, v+lean), (s1, v+w+lean), (s0, v+w)))
            continue
        a, b = s0+rng.uniform(0, .25), s1-rng.uniform(0, .25)                                       # paint flaked from its edges, sometimes cracked across
        west, east = [[(a+(b-a)*(j+rng.uniform(-.35, .35))/11, v+lean*j/11+k*w+(1-2*k)*g) for j, g in enumerate(lado())] for k in (0, 1)]
        bar = Polygon([P(*q) for q in (*west, *east[::-1])]).buffer(0)
        if rng.random() < .6:
            s, c = rng.uniform(a+.5, b-.5), rng.uniform(-.25, .25)
            bar = bar.difference(Polygon([P(*q) for q in ((s, v-.1), (s+rng.uniform(.03, .12)*worn, v-.1), (s+c+.04, v+w*.5), (s+c*.4+rng.uniform(.03, .15), v+w+.1), (s+c*.4, v+w+.1), (s+c-.04, v+w*.5))]).buffer(0))
        marca(bar)


def flecha(s, v, turn=0, color=WHITE, d=(1, 0), size=5):
    """Lane arrow whose tip lies at (s, v). d is its direction in (s, v), turn the side of a second branch."""
    k = size/5
    q = lambda u, w: (s+(d[0]*u-d[1]*w)*k, v+(d[1]*u+d[0]*w)*k)  # noqa: E731
    shape = poly(q(0, 0), q(-2, -.42), q(-2, .42)).union(poly(q(-1.9, -.1), q(-5, -.1), q(-5, .1), q(-1.9, .1)))
    if turn:
        shape = shape.union(poly(q(-4.6, 0), q(-3.6, .75*turn), q(-2.9, .75*turn), q(-2.9, .5*turn), q(-3.4, .5*turn), q(-4, 0))).union(poly(q(-3, .3*turn), q(-3, 1.0*turn), q(-1.9, .65*turn)))
    marca(shape, color)


cebra(35.3, 39.2, -2.9, 2.2), linea([(31, -.1), (31, 2.1)], .4), linea([(25, 2.05), (30.8, 2.05)], .1), flecha(44.8, -1.9), flecha(44.8, .9), raya(CARRIL_E, 21, 30.5, .12)
cebra(35.3, 39.8, -16.2, -10.4, 1.05, .5), linea([(42.8, -16), (42.8, -10.6)], .42), flecha(48, -11.9, 0, WHITE, (-1, 0))
cebra(182.6, 185.8, -15, -9.6, .95, .4, worn=2), cebra(373, 376.6, -3.6, 3.3, .95, .45, worn=1), linea([(371.2, -2.6), (371.2, 3)], .4), cebra(373.4, 376.8, -14.2, -8.6, .95, .42, worn=2), cebra(386, 389.2, -6.6, 3.2, .95, .45, worn=2), cebra(385.4, 388.8, -14.2, -7.4, .95, .42, worn=2)
flecha(176.6, -1.6, color=GASTADA), flecha(272.8, -1.5, -1), raya(CARRIL_O, 20, 42.6, .14)
# Yellow hatched nose before the first island, and the white lines of Calle 45 and Avenida Balboa.
contorno([(15, -3.35), (9, -3.5), (5.6, -4.4), (5.1, -7), (5.6, -10), (9, -10.2), (15, -9.4)], .16)
for a, b in (((6, -4.3), (9.4, -10)), ((8.4, -3.6), (12.6, -9.6)), ((10.8, -3.6), (14.3, -8.6)), ((5.3, -7.4), (11.6, -3.5)), ((12.4, -8.8), (15, -6))):
    linea([a, b], .2, YELLOW)
contorno([(3.6, 12), (3.2, 7), (3.6, 4.4), (5.4, 2.6), (9, 2.1), (22, 2.15)], .13, WHITE), contorno([(23, -16.1), (16, -16.8), (11.9, -18.6), (10.6, -22), (11.2, -25.4), (13.4, -28.9)], .13, WHITE)
contorno([(-.8, -29), (1.6, -24.6), (4.8, -20), (8.4, -16), (13.6, -14.2), (18.6, -13.2)], .12, WHITE), linea([(13, -28.2), (9.2, -34)], .14)
for a, b in (((2.4, -23.4), (3.3, -22.2)), ((3.7, -21.6), (4.5, -20.5)), ((5, -19.6), (5.9, -18.4)), ((6.6, -17.5), (7.5, -16.3)), ((13.5, -10), (18.8, -9.7)), ((-1, 4.6), (-.4, 7)), ((-1.4, -4.6), (-1.2, -2.2))):
    linea([a, b], .22)
for i in range(4):
    linea([(9.2+.2*i, -28.5-.9*i), (11.8+.2*i, -27.6-.9*i)], .3)
# Mouths of the cross streets.
for pts in ([(464, 2.85), (469.9, 3.2), (471.3, 6), (471.9, 14)], [(464, -14.5), (472.3, -14.9), (473.8, -17.6), (474.6, -24.6)], [(489, -14.45), (482.6, -14.9), (480.9, -18), (481, -24.6)], [(391.6, -14.3), (386.5, -15.9), (385, -19.6), (385, -25)], [(368, 2.9), (374, 4), (376.3, 8), (376.7, 14)], [(394, 3.05), (387.2, 3.7), (385.5, 7), (385.5, 14)],
            [(558, 2.35), (563.8, 2.9), (565.9, 5.2)], [(627.8, -15), (630.9, -17), (631.4, -20), (629, -23.3)], [(646, 2.5), (651.9, 3.3), (655.6, 5.9), (660, 9.8)], [(100, 5.5), (103.5, 3.3), (108, 2.95)], [(172, -15.4), (178, -16), (180.4, -18.6), (180.6, -25)], [(203, -15.7), (195, -16.7), (191.3, -20.6), (190.4, -25)]):
    contorno(pts, .12, WHITE)
for s in (474.9, 476.6, 478.3, 480):
    linea([(s-.5, -16), (s+.5, -16)], .12)
linea([(474, -19.2), (477.4, -19.2)], .3), linea([(476, 4.2), (478.7, 4.3)], .2, GASTADA), linea([(472.4, 7.3), (475.4, 7.3)], .3), linea([(379.4, 9.6), (385, 9.6)], .35), linea([(632, -14.4), (634.4, -14.3)], .2), linea([(575.6, -6), (574, -2)], .12, GASTADA)
linea([(633, -20.5), (635.5, -17.4)], .14), linea([(633.8, -12.6), (637, -12.5)], .15), linea([(640.5, -.35), (643.6, -.9)], .14)
linea([(478.5, 0), (488, .05)], .11)


def cordon(pts, color=YELLOW, h=.14, w=.2):
    line = LineString([P(*q) for q in pts]).buffer(w/2, cap_style='flat').intersection(floor)
    lay(bordes, color, line, acera, offset=h)
    riser(bordes, color, line.boundary, lambda x, z: acera(x, z)-.03, lambda x, z: acera(x, z)+h)


def bahias(s0, s1, step, v0, v1, lean=0, color=YELLOW, w=.12):
    """Row of bay lines across a court."""
    for i in range(int((s1-s0)/step+1e-6)+1):
        linea([(s0+step*i, v0), (s0+step*i+lean, v1)], w, color, acera)


bahias(587, 624, 2.6, 8, 12.6, .6, GASTADA), bahias(570, 608, 2.5, -20.9, -23.8, 0, GASTADA)
cordon([(585, 8.4), (595, 7.5), (632, 7.75)]), cordon([(632, 7.75), (640, 7.7), (643.6, 7.1), (648.5, 8.6), (653, 10)], KERB), cordon([(158.6, 9), (160.4, 7.4), (170.6, 7.4), (173.5, 8.4), (174.6, 9.2)]), cordon([(41.4, 5), (39.6, 5.7), (38.2, 6.9), (37.6, 8.8)], h=.2), cordon([(51.2, 6.4), (52, 5), (54, 3.5)])
cordon([(34.9, -3), (34.9, -10.7)], h=.02), cordon([(537.1, 2.9), (538, 3.45), (538.5, 4.9)]), cordon([(579, 7.2), (582.6, 7.2), (584.6, 8.4)]), cordon([(16.4, -21.4), (19.8, -22.2), (19.9, -24.4), (17.4, -27.6), (15.8, -24.4), (16.4, -21.4)], KERB, .1), cordon([(81, -17.8), (84.6, -19.6)], KERB, .05)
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


def grieta(s, v, run, side, height=calle, w=.018):
    """Crack: a broken line run metres along the street that wanders side metres across it."""
    n, drift, pts = max(5, int(hypot(run, side)/.75)), 0, []
    for i in range(n+1):
        drift = .8*drift+rng.uniform(-.09, .09)
        k = (run/hypot(run, side), side/hypot(run, side))
        pts.append(P(s+run*i/n-k[1]*drift+rng.uniform(-.03, .03), v+side*i/n+k[0]*drift+rng.uniform(-.03, .03)))
    shape = LineString(pts).buffer(w/2, cap_style='flat', join_style='mitre').intersection(road if height is calle else paved)
    lay(tapas, CRACK, shape, height, offset=.009 if height is calle else .016, fine='todo')


def cuarteado(s0, s1, v0, v1, cell, keep=.8):
    """Net of cracks round uneven cells, as in broken concrete."""
    na, nb = round((s1-s0)/cell), round((v1-v0)/cell)
    pts = [Point(P(s0+(i+rng.uniform(.05, .95))*cell, v0+(j+rng.uniform(.05, .95))*cell)) for i in range(na) for j in range(nb)]
    edges = sorted({tuple(sorted(((round(a, 3), round(b, 3)), (round(c, 3), round(d, 3))))) for g in get_parts(voronoi_polygons(MultiPoint(pts), only_edges=True)) for (a, b), (c, d) in zip(g.coords, g.coords[1:])})
    bent = lambda a, b: LineString([a, ((a[0]+b[0])/2+rng.uniform(-.09, .09)*cell, (a[1]+b[1])/2+rng.uniform(-.09, .09)*cell), b])  # noqa: E731
    shape = merge(*[bent(*e).buffer(rng.choice((.004, .006, .01)), cap_style='flat') for e in edges if rng.random() < keep*.85 and .05 < hypot(e[0][0]-e[1][0], e[0][1]-e[1][1]) < 3*cell])
    scene.sheet(tapas, CRACK, shape.intersection(rota((s0+s1)/2, (v0+v1)/2, (s1-s0)/2, (v1-v0)/2)).intersection(road), calle, VIA.line, None, .009)


for args in ((6.5, -25.2, .36, calle, 1.3), (14.6, -19, .33, calle), (12, -5, .33, calle), (94, .3, .36, calle, 1.4), (94.2, -5.9, .36, calle, 1.3), (95.4, 6.1, .34, calle, 1.2), (153, -15.1, .34, calle, 1), (249.3, -15.2, .34, calle, .9), (291.8, -11, .36, calle, 1.3), (370.4, -11.2, .34, calle, 1.1), (469.6, -13.2, .36, calle, 1.2), (475.6, -18.5, .36, calle, 1.8),
             (474.6, 6.4, .36, calle, 1.2), (516.2, 1.8, .34, calle, 1), (630.3, -13.9, .36, calle, 1.2), (474.4, -23.4, .3, calle, 1), (383.5, 6.8, .33, calle, .9), (503, 1.9, .3, calle), (576.9, 6.5, .42), (580.6, 9.8, .42, acera, 1.6), (335, 1.6, .3, calle)):
    redonda(*args)
for args in ((52.4, -17.9, .7, 1, HERRUMBRE), (207.5, -6.5, .8, .8, COVER, cesped, .03), (303.5, -5.6, .9, 1.1, COVER, cesped, .03), (111.8, -4.9, .8, .8, COVER, cesped, .03), (167, 3.9, 2, 1, COVER, cesped, .03), (446, -5.2, 2, 1.4, COVER, cesped, .03), (446.2, -5.2, .9, .8, PLANCHA, cesped, .045), (470.8, -18.3, .7, 1.3, HERRUMBRE), (466.4, -16.9, 1, .8, ground_('7f9aa6')),
             (519, -17, 1.7, 1.6, COVER), (519, -17, 1, .9, PLANCHA, acera, .03), (508.2, 6.5, .9, .8, BLUE), (537, 5.5, .9, .8, BLUE), (445, 6, .8, .6, BLUE), (372.4, -6.6, 1.7, 1.2, WORN, calle, .016), (372.4, -6.6, .8, .6, GRATE, calle, .03), (647, 2.3, 1.4, .6, GRATE, calle), (483.6, -16.5, .8, .6, HERRUMBRE), (412.5, -16.9, .9, .6, IRON), (637.6, 9.2, .7, 1, IRON), (154, 5, 1.6, 1.4, GASTADO), (561.6, -17.6, .9, .7, HERRUMBRE)):
    chapa(*args)
for args in ((59, -16, 30, 1.2), (70, 1.6, 9, .4), (85, -12, 7, 2), (99, -2, 1, 6), (115, -13.6, 14, .6), (128, 1, 12, .7), (141, -14.5, 10, -.6), (150, .7, .8, 2.6), (163, 1, 10, .5), (186, -8, 6, 5), (194, -3, 7, 3), (210, 1.4, 12, -.5), (226, -14, 9, .7), (241, .9, 10, .6), (262, 1.2, 9, .4), (284, -6, 5, 6), (300, 1.3, 12, .4), (318, -14, 11, .5), (338, -1.4, 9, .8), (351, 1.1, 8, .4), (366, -13, 6, 1), (392, 1.6, 8, .7), (630, -2, 7, 1)):
    grieta(*args, w=rng.choice((.009, .012, .015)))
for args in ((37.6, 5, 15, 1), (44, 3, .8, 9), (57, -18, 10, 1.4), (66, -17, 1, -7), (74, -19, 14, -1), (90, -17.5, 1, -5), (97, -19, 7, .8), (153, 4, 4.4, 3), (156, 3.4, -1, 5), (154, 7.4, 4, -.8), (154.6, 3.3, .4, 5.6), (227.4, -17, 11, -1), (233, -16, 1, -5), (335, 4, 9, 2), (339, 3.4, 1, 9), (342, 6, -6, 4), (413, 4, 6, 3), (428, -15.4, 1, -6), (433, 4, 7, 3), (512, 3.4, 2, 6), (539, 3.6, 3, 5), (541, 8, 2, 5), (551, 6, .6, 7), (560, 4, 1, 7), (590, 8.6, 20, 1.6), (612, 9, 1, 5), (624, 10, 12, -1),
             (118, 5.4, .2, 2.4), (209, 5.2, .2, 2), (404, -17.4, .2, -2), (498, 5, .1, 3.6), (533, -17.4, .2, -1.8), (541, -17.4, .2, -1.8), (575, -17.8, .2, -2.3), (592, -17.8, .2, -2.3), (623, 4.8, .2, 2.7)):
    grieta(*args, height=acera, w=rng.choice((.01, .014, .018)))
cuarteado(112, 124, .9, 3, .9, .55), cuarteado(160, 172, 1, 2.9, 1, .5), cuarteado(341, 350, 1, 2.9, .9, .6), cuarteado(59, 68, .6, 2.5, .9, .5), cuarteado(84, 94, -14.8, -11.4, 1.2, .5), cuarteado(207, 215, .8, 2.9, .9, .5)
JUNTAS = [(6, 36, 3, 4.9, 1.5), (104, 152, 5.3, 7.8, 2.4), (158, 183, 5, 7.3, 2.4), (206, 234, 5.1, 7.2, 1.8), (240, 271, 4.7, 6.5, 2), (295, 333, 5, 8, 2), (345, 355, 5, 8.2, 2), (388, 412, 5.8, 8.1, 1.9), (420, 430, 5.6, 9, 2), (442, 469, 5.2, 7.3, 1.9), (482, 511, 5, 9, 2.1), (515, 538, 4.7, 6.9, 1.9), (578, 596, 4.8, 7.1, 2), (602, 634, 4.8, 7.4, 1.9), (634, 652, 4.8, 7.5, 2.4),
          (22, 51, -17.2, -20, 2), (106, 180, -17.6, -19.2, 2), (197, 225, -17.9, -20, 2), (241, 257, -17.7, -20, 2), (297, 371, -17.3, -19.3, 2), (388, 426, -17.3, -19.6, 2.1), (433, 473, -17.6, -19.3, 2), (485, 522, -17.3, -18.7, 1.9), (523, 557, -17.3, -19, 1.9), (562, 622, -17.7, -20.1, 2), (52, 78, -16.6, -25, 3.6), (80, 104, -16.6, -24, 3.8), (37, 54, 3.2, 14, 3.6), (583, 642, 7.8, 15.6, 3.8)]
for s0, s1, v0, v1, size in JUNTAS:
    n = round((s1-s0)/size/2.6)
    marca(merge(*[poly((s, v0), (s+.025, v0), (s+.025, v1), (s, v1)) for s in (s0+(s1-s0)*(i+.5)/n for i in range(n))]).intersection(paved), JOINT, acera, .008)
for v, s0, s1 in ((-19.3, 52, 104), (-22.2, 52, 104), (6.6, 38, 53), (10.2, 38, 64), (11.4, 584, 641), (-19.4, 433, 473)):
    marca(corte(v, v+.03, s0, s1).intersection(paved), JOINT, acera, .008)

# Walls, fences and beds -------------------------------------------------------------------------------------------------
muros, plantas, rejas = scene.part('Jardines', 'Near Muretes y jardineras'), scene.part('Jardines', 'Near Macizos'), scene.part('Jardines', 'Near Rejas y barandas')


def suelo(x, z):
    """Finished level where there is a floor, plain grade beyond it."""
    p = Point(x, z)
    return calle(x, z) if road.contains(p) else paso(x, z) if sendas.contains(p) else acera(x, z) if walk.distance(p) < 1.5 else scene.ground(x, z)+.05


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


def piedras(a, b, h, tonos, off=.158, k=1, junta=.022, fino=.03):
    """Rubble stones of uneven size on one face of a wall: off is positive for a wall on the east side."""
    p, q = P(*a), P(*b)
    size, base = hypot(q[0]-p[0], q[1]-p[1]), nivel(p, q)
    d, rows, n = ((q[0]-p[0])/size, (q[1]-p[1])/size), max(2, round(h/.3/k)), round(size/.4/k)
    seeds = MultiPoint([((i+.5*(j % 2)+rng.uniform(.1, .9))*size/n, (j+rng.uniform(.14, .86))*h/rows) for i in range(-1, n+1) for j in range(-1, rows+1)])
    for g in sorted((c.intersection(box(.02, .03, size-.02, h-.02)).buffer(-junta, join_style='mitre').simplify(fino) for c in get_parts(voronoi_polygons(seeds))), key=lambda c: c.bounds if not c.is_empty else (0,)):
        if g.geom_type == 'Polygon' and g.area > .012:
            pts = list(g.exterior.coords)[:-1]
            pts = pts if g.exterior.is_ccw else pts[::-1]
            muros.face(ground_(rng.choice(tonos), 'asphalt'), *[(*(c := shift(p, d, u, -off)), base(*c)+w) for u, w in (pts if off > 0 else pts[::-1])])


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
        rejas.post(color, c, c, y+low, y+high, .016, .008, 3, False)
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


NEGRAS = '3f3d3a', '4a4743', '55514b', '393835'
def ventana(s, v, wide, tall, lift):
    """Dark opening in the avenue face of an east wall."""
    p, q = P(s+wide/2, v), P(s-wide/2, v)
    y = suelo(*P(s, v))+lift
    muros.face(OSCURO, (*p, y), (*q, y), (*q, y+tall), (*p, y+tall))


ROCA, TOSCA, PISO = [ground_(c, 'stone') for c in ('b58c66', 'a89477', 'ab9a82')]


def lamina(a, b, low, high):
    """Corrugated sheet with level ribs."""
    p, q = P(*a), P(*b)
    size, base = hypot(q[0]-p[0], q[1]-p[1]), nivel(p, q)
    muros.face(ground_('b4b6b4', 'zinc'), (*p, base(*p)+low), (*q, base(*q)+low), (*q, base(*q)+high), (*p, base(*p)+high), uv=[(low, 0), (low, size), (high, size), (high, 0)])
    rejas.tube(('Metal', '8f9496'), [(*c, base(*c)+high) for c in (p, q)], .025, 4)


# East side.
tapia((9.2, 6.55), (21, 6.5), .18, 1, MURO), tapia((21, 6.5), (35.3, 6.5), .18, 1, MURO)
for s in (12.5, 17.5, 22.6, 26.2, 29.8, 33.4):                                                  # open blocks in the white wall
    for i in range(6):
        for j in range(2):
            ventana(s-.75+.3*i, 6.4, .17, .24, .3+.33*j)
for i in range(6):                                                                             # steps up to the round building
    caja(37.4, 6.2+.45*i, 4, .45, .1+.13*i, CONC, acera, -.02, muros)
riel([(35.6, 6), (35.6, 8.6)], 1.3, ACERO), riel([(39.3, 6), (39.3, 8.6)], 1.3, ACERO)
for a, b, h in (((41.3, 7.2), (46, 7.25), 1.9), ((46, 7.25), (50.8, 6.8), 1.75), ((50.8, 6.8), (51.6, 11.8), 1.75), ((41.3, 7.2), (39.9, 10.6), 1.6)):   # ramp wall: white above, yellow below, black line between
    tapia(a, b, .2, h, MURO), tapia(a, b, .23, .9, AMAR)
caja(43.6, 7.2, 4.7, .25, .05, OSCURO, lift=.9, part=muros), caja(48.4, 7.03, 4.7, .25, .05, OSCURO, lift=.9, part=muros)
for a, b in ((100.7, 110), (110, 120), (120, 130), (130, 141), (141, 152)):
    tapia((a, 7.9), (b, 7.9), .2, 2.75, ('Concrete', '2f4a8c'), MURO)
for a, b in ((205.6, 211.6), (211.8, 217.8), (218, 224), (224.2, 230.2), (230.4, 234.2)):       # white mortar, black stone, cream posts, white irons
    tapia((a, 7.15), (b, 7.1), .3, .75, MURO), piedras((a, 7.15), (b, 7.1), .74, NEGRAS), reja((a, 7.15), (b, 7.1), .75, 1.9, .24, ('Metal', 'd9d6cc'))
for s in (205.5, 211.7, 217.9, 224.1, 230.3, 234.3):
    pilar(s, 7.12, 2.1, CREMA, .3)
tapia((239.6, 7), (239.6, 13.6), .2, .9, MURO)
tapia((325.7, 9.8), (333.4, 9.8), .2, .95, AZUL), riel([(325.8, 9.8), (329.5, 9.8), (333.3, 9.8)], 1.6, AMARILLO), caja(329.5, 9.8, .2, .2, 1.7, ('Concrete', 'c4702c'), lift=-.05, part=muros), caja(333.4, 9.8, .2, .2, 1.7, ('Concrete', 'c4702c'), lift=-.05, part=muros)
NARANJA = ('Metal', 'c4702c')
tapia((341.8, 7.7), (352.3, 8), .2, .32, AZUL), reja((341.8, 7.7), (352.3, 8), .32, 1.45, .28, ('Metal', 'd6d3cb'), 1)
for h in (.36, 1.5):
    riel([(341.8, 7.7), (345.3, 7.8), (348.8, 7.9), (352.3, 8)], h, NARANJA)
for s, v in ((352.8, 8), (356.4, 7.9), (362, 7.7), (368, 9.9)):
    caja(s, v, .9, .9, 1.9, OSCURO, lift=-.05, part=muros), caja(s, v, 1, 1, .1, ('Concrete', '7a675a'), lift=1.85, part=muros)
for a, b in (((353.3, 8), (355.9, 7.95)), ((362.5, 7.75), (367.5, 9.8))):
    reja(a, b, 1, 1.75, .25)
tapia((353.3, 8), (355.9, 7.95), .3, 1, OSCURO), tapia((362.5, 7.75), (367.5, 9.8), .3, 1, OSCURO)
for a, b in ((388.6, 394.4), (394.6, 400.4), (400.6, 406.2), (406.4, 411.8), (420.4, 425.4), (425.6, 430.4)):
    v = 8.3 if a < 415 else 7.5
    tapia((a, v), (b, v), .3, .6, MURO), piedras((a, v), (b, v), .59, NEGRAS), reja((a, v), (b, v), .6, 1.75, .25, ('Metal', 'd6d3cb'))
tapia((388.2, 17.4), (388.5, 8.3), .3, .6, MURO), piedras((388.2, 17.4), (388.5, 8.3), .59, NEGRAS), reja((388.2, 17.4), (388.5, 8.3), .6, 1.75, .25, ('Metal', 'd6d3cb'))      # and along Calle 50
for s, v in ((388.35, 12.8), (388.2, 17.4), (388.5, 8.3), (394.5, 8.3), (400.5, 8.3), (406.3, 8.3), (412, 8.3), (420.2, 7.5), (425.5, 7.5), (430.5, 7.5)):
    caja(s, v, .32, .32, 2, MURO, lift=-.05, part=muros)
caja(481.4, 6.2, .4, 1.3, 3, ('Metal', '26282b'), lift=-.05, part=postes), caja(481.4, 6.2, .44, 1, .95, MURO, lift=1, part=postes)
for i in range(3):
    caja(507, 9.05-.3*i, 7, .3, .5-.15*i, CONC, acera, -.02, muros)
for a, b in ((515.6, 523), (523, 530.5), (530.5, 538)):
    tapia((a, 6.6), (b, 6.55), .25, .7, MURO), reja((a, 6.6), (b, 6.55), .7, 2.2, .22)
for s in (515.5, 523, 530.5, 538.1):
    caja(s, 6.57, .14, .14, 2.35, NEGRO, lift=-.05, part=rejas)
tapia((543.6, 14.6), (550.6, 14.5), .16, 1.7, MURO), tapia((543.4, 9.4), (543.4, 14.6), .2, .7, MURO)
for i in range(11):
    for j in range(4):
        ventana(544.2+.58*i, 14.45, .34, .2, .35+.31*j)
# West side.
tapia((94.5, -25.3), (104.4, -25.2), .2, 1.1, MURO), tapia((104.5, -20.8), (104.5, -25.2), .2, 1.1, MURO)
for a, b in ((104.6, 114), (114, 124), (124, 134), (134, 144), (144, 155), (155, 166), (166, 180.6)):   # corrugated sheets on a low base
    tapia((a, -20.75), (b, -20.75), .24, .95 if a == 144 else .45, PISO if a == 144 else ('Concrete', 'b9a79a'), CONC), lamina((a, -20.72), (b, -20.72), .4, 2.85)
ARGAMASA, OSCURAS = ground_('cfc8b8'), ('5a4c40', '6a5846', '7b6650', '4b4138', '726150')
for a, b in ((201.9, 206), (206.6, 210.4), (211, 219.4)):                                         # dark stones in thick white mortar, pillars, tall hedge behind
    tapia((a, -19.8), (b, -19.8), .35, 1.3, ARGAMASA, CONC), piedras((a, -19.8), (b, -19.8), 1.3, OSCURAS, -.185, 1, .035)
for s in (201.6, 206.3, 210.7, 219.7):
    caja(s, -19.8, .6, .6, 2, ARGAMASA, lift=-.05, part=muros), caja(s, -19.8, .75, .75, .14, CAL, lift=1.93, part=muros), piedras((s-.3, -19.8), (s+.3, -19.8), 1.92, OSCURAS, -.31, .9, .03)
tapia((242.6, -19.9), (250, -19.9), .25, 2.9, MURO), tapia((250, -19.9), (257.8, -19.9), .25, 2.7, MURO), tapia((242.6, -19.83), (257.8, -19.83), .3, 1.1, ROCA, CAL), tapia((257.8, -19.9), (257.9, -25.4), .25, 1.4, MURO)
CERRO = [(293.4, 301, 2.6), (301, 309, 3), (309, 318, 3.2), (318, 327, 3.4), (327, 336, 3.6), (336, 345, 3.8), (345, 354, 4), (354, 363, 4.1), (363, 374, 4.1)]
TERROSAS = '9a7a54', 'a3835a', '8f6f4c', 'a88a60', '94785c', 'a07a4c'
for i, (a, b, h) in enumerate(CERRO):                                                          # even brown stones in a net of pale mortar, in level steps
    tapia((a, -19.5), (b, -19.5), .45, h, ground_('b5a384', 'asphalt'), CAL), piedras((a, -19.5), (b, -19.5), h-.02, TERROSAS, -.235, 1.6, .018, .06), caja((a+b)/2, -19.5, b-a+.04, .56, .12, CAL, acera, h-.02, muros)
    for k, (s, y) in enumerate(((a+1.3, 1.05), (a+4.6, 1.05), (a+3, 2.45), (a+6.3, 2.45))):       # dark weep holes
        if s < b and not 335 < s < 346.6:
            p, q = P(s-.06, -19.255), P(s+.06, -19.255)
            g = acera(*p)
            muros.face(('Concrete', '2e2822'), (*q, g+y), (*p, g+y), (*p, g+y+.12), (*q, g+y+.12))
    # The hill it holds: bare earth, thin posts and three wires.
    caja((a+b)/2, -20.8, b-a, 2.2, .3, EARTH if a > 295 else LAWN, acera, h-.4, muros)
    for s in (a+.3, (a+b)/2):
        p = P(s, -19.9)
        rejas.post(('Metal', '9a9c98'), p, p, acera(*p)+h-.15, acera(*p)+h+1.15, .025, .02, 3, False)
    for y in (.45, .8, 1.1):
        rejas.tube(('Metal', '8d8f8b'), [(*p, acera(*P((a+b)/2, -19.5))+h+y) for p in (P(a, -19.9), P(b, -19.9))], .007, 3)
tapia((374, -19.3), (374, -26.5), .3, 4.25, MURO, CONC)
for i in range(6):                                                                             # one grid of pale blocks
    for y in (.72, 2.45):
        caja(335.9+1.9*i, -19.24, .24, .16, .22, CAL, acera, y, muros)
VERJA = [387.6, 393.7, 399.6, 405, 409.5, 414.6, 419.9]
for a, b in zip(VERJA, VERJA[1:]):                                                                # pink posts, rubble base with brick, brown irons
    tapia((a+.2, -19.3), (b-.2, -19.3), .3, .72, TOSCA, CAL), reja((a+.2, -19.3), (b-.2, -19.3), .72, 2.05, .24, ('Metal', '8a6a48'), 3)
for s in VERJA:
    pilar(s, -19.3, 2.35, ('Concrete', 'd0a58c'), .36)
reja((420.2, -19.3), (426.5, -19.3), .08, 1.95, .24, ('Metal', '8a6a48'), 3), muro(poly((426.6, -19), (428.4, -19), (428.4, -19.6), (426.6, -19.6)), 2.4, MURO), tapia((428.4, -19.3), (433.4, -19.3), .25, 1.9, ('Concrete', 'b9bda8')), tapia((428.5, -19.14), (433.3, -19.14), .05, .45, AMAR)
tapia((433.6, -19.9), (444, -19.9), .3, .6, CAL), tapia((444, -19.9), (455, -19.9), .3, .6, CAL), tapia((455, -19.9), (466, -19.9), .3, .6, CAL)
tapia((484.6, -18.6), (495, -18.7), .25, 1.5, MURO), tapia((495, -18.7), (508, -18.8), .25, .72, MURO, ('Concrete', '9a4f3b')), tapia((484.6, -18.6), (484.9, -24), .25, 1.5, MURO)
for i in range(9):                                                                             # brick stairs beside the lawn bank
    caja(509.9, -18.8-.45*i, 2.8, .45, .1+.16*i, ('Concrete', '8f4a38'), acera, -.02, muros)
for v in (508.3, 511.5):
    tapia((v, -18.6), (v, -22.8), .2, 1.1, ('Concrete', 'd9cdb8')), rejas.tube(NEGRO, [(*P(v, -18.7), suelo(*P(v, -18.7))+1.5), (*P(v, -22.8), suelo(*P(v, -22.8))+2.3)], .025, 4)
tapia((511.7, -18.85), (522.5, -18.85), .3, .55, ('Concrete', '4a5a34'), ('Concrete', '9a4f3b'))
banco = merge(poly((511.7, -19), (522.5, -19), (522.5, -25), (511.7, -25)), poly((495.1, -18.95), (508.1, -18.95), (508.1, -25), (495.1, -25))).intersection(floor)
ladera = lambda x, z: acera(x, z)+.5+1.5*smooth((-19-sv(x, z)[1])/6)  # noqa: E731
lay(garden, LAWN, banco, ladera, size=2.5), riser(garden, SOIL, banco.boundary, acera, ladera)
for a, b, h in ((527, 533, 1.1), (533, 543, 1.5), (546.2, 554, 1.9), (554, 564, 2.4)):
    tapia((a, -19.05), (b, -19.05), .35, h, ('Concrete', '7c7365'), CONC), piedras((a, -19.05), (b, -19.05), h-.04, ('5b5148', '6e6152', '82715a', '4c463f', '77705f'), -.18, 1.25, .012)
malla((546.2, -19.05), (564, -19.05), 2.3, 3.6, 2.9, cell=.75)
for s in (543.3, 546):                                                                         # cream gate with an arched head
    caja(s, -19, .5, .5, 3.5, CREMA, lift=-.05, part=muros)
for i in range(8):
    u, arco = [(543.55+2.2*(i+k)/8, 2.3+.92*(1-(2*(i+k)/8-1)**2)**.5) for k in (0, 1)]
    ring_ = [(*P(s, v), h) for (s, h), v in ((u, -18.77), (arco, -18.77), (arco, -19.23), (u, -19.23))]
    y = acera(*P(544.6, -19))
    muros.solid(CREMA, [(a, b, y+h) for a, b, h in ring_], [(a, b, y+3.45) for a, b, _ in ring_])
reja((543.55, -19), (545.75, -19), .05, 2.5, .2)
caja(564.2, -18.9, .3, .3, 4.4, MURO, lift=-.05, part=muros)
for a, b in ((568.8, 580), (580, 594), (594, 608), (608, 621)):
    malla((a, -20.3), (b, -20.3), .03, 1.75, 2.8, cell=1.6)


def seto(pts, width, height, loose=False, y=acera, tones=flora.BUSHY):
    usual, flora.BUSHY = flora.BUSHY, tones
    flora.hedge(scene, plantas, [P(*q) for q in pts], y, width, height, loose)
    flora.BUSHY = usual


FRONDA = '2c481d', '43682a', '5c8435', '7b9f42'


def mata(a, b, height, depth, tones, n, y=suelo):
    """Loose screen of leafy bushes between two points."""
    for i in range(n):
        k = (i+.5)/n
        x, z = P(a[0]+(b[0]-a[0])*k, a[1]+(b[1]-a[1])*k+rng.uniform(-.25, .25)*depth)
        tall = height*rng.uniform(.82, 1.08)
        wide = max(depth, hypot(b[0]-a[0], b[1]-a[1])/n*.72)
        c = x, z, y(x, z)+tall*.52
        flora.lobe(plantas, ('Foliage', tones[0], 'leaf'), rng, c, wide*.8, tall*.44, tall*.5, 8)
        flora.crown(plantas, rng, [(c, wide, tall*.5)], tones, int(10+3.5*wide*tall), 1.45, drop=.45)


OSCURO_, LIMA = ('22371a', '2f4a22', '3c5a29', '4d6c31'), ('4c6a24', '6f8f2c', '93b038', 'b4cb4c')
seto(curva([(28.8, -5.6), (24.5, -5.1), (21.6, -6.2), (22.4, -8), (25.4, -9.2), (29, -8.9)], 1), .9, .7, tones=OSCURO_), mata((61.6, -7.1), (65.6, -7.2), 1.25, .9, OSCURO_, 3), mata((72.9, -7), (77.6, -7.3), 1.7, 1.25, flora.BUSHY, 3)
seto([(9.6, 7.5), (22, 7.4), (35.2, 7.4)], 1.5, 1.7, tones=OSCURO_), seto(curva([(211, -4.3), (206, -4.5), (204.2, -6.3), (205.2, -8.3), (209.6, -8.9)], 1), .75, .45, True, tones=('2c4526', '3d5a33', '4f6b46', '6a7b8e'))
seto([(201.6, -20.2), (210, -20.2), (219.5, -20.2)], .7, 4.4, True, tones=flora.BROAD), seto([(449.8, 7.9), (459, 7.9), (469, 8)], .9, .8, tones=OSCURO_), seto([(483, 8.3), (492, 8.3), (502.6, 8.4)], 1, .7, True)
mata((518.6, 8.5), (537.6, 8.4), 2.9, .8, OSCURO_, 7, lambda x, z: suelo(x, z)+.5), mata((524, -20), (524.4, -24.4), 3, 1.3, flora.BROAD, 3), mata((527.6, -20.9), (542.4, -20.9), 4.4, 1.7, FRONDA, 6), mata((547.4, -20.9), (556.4, -20.9), 4.6, 1.7, flora.BROAD, 4), seto([(511.8, -18.66), (522.4, -18.66)], .16, .5, tones=flora.CLIPPED), seto([(388.2, -19.9), (404, -19.9), (419, -19.9)], .5, 1, True, tones=LIMA), seto([(444, -20.3), (466, -20.3)], .5, .9, tones=OSCURO_)
for i in range(7):                                                                             # bare stems of that row
    x, z = P(518.6+19*(i+.5)/7, 8.45)
    plantas.post(('Foliage', '57493c', 'bark'), (x, z), (x, z), suelo(x, z)-.02, suelo(x, z)+1.6, .05, .04, 5, False)
seto([(345.2, -7.2), (348.2, -7.3)], 1.3, .36, True, tones=flora.BROAD)
usual, flora.BUSHY = flora.BUSHY, ('3b4a2c', '52603a', '6b5b7e', '8a74a6')
flora.groundcover(scene, plantas, corte(-5, -7.3, 312.8, 319.4), cesped, .4)                         # purple flowers round the ringed palm
flora.BUSHY = ('4a3a2a', '6a4a30', '7f4a3a', '5a6a34')
for s, v, size in ((274.4, -6, .8), (275.1, -7.9, .8), (276.9, -7.7, .9), (277.4, -6.1, .9), (276, -5.3, .8), (274.8, -5.2, .7)):
    flora.shrub(scene, plantas, *P(s, v), cesped(*P(s, v)), size)
flora.BUSHY = usual
SHRUBS = [(167.2, -6.6, 1.5), (47.2, -6.9, 1.8), (276.5, -20.6, .6), (278, -20.4, .6), (279.6, -20.6, .6), (281, -20.5, .6), (277, -23, .6), (280, -23.6, .6), (444, 7.6, .8), (447.6, 7.4, .8), (505, 7.9, .9), (507.4, 7.8, .8), (509.6, 8, .9), (634, 12.2, 1.7), (635.5, 12.2, 1.9), (647, 11.5, 1), (649.5, 12, 1.1), (484.5, -20, 1), (373.5, 9.4, 1.2), (375.6, 10, 1), (580, 8.2, 1.3), (581.6, 8.4, 1.1), (553, 9, 1.3), (11.5, 5.8, .9), (365, 8.9, 1.2)]
for s, v, size in SHRUBS:
    x, z = P(s, v)
    flora.shrub(scene, plantas, x, z, suelo(x, z)+(.4 if canteros.contains(Point(x, z)) else 0), size)
flora.tufts(scene, plantas, verde.intersection(lados).difference(merge(*[g for _, g in TIERRA], canteros, banco)).buffer(-.12), cesped, .2, .16)
flora.tufts(scene, plantas, verde.intersection(islas).difference(merge(*[g for _, g in TIERRA])).buffer(-.15), acera, .24, .15)
flora.tufts(scene, plantas, merge(*[g for _, g in TIERRA]).intersection(islas).buffer(-.3), acera, .03, .13), flora.tufts(scene, plantas, banco, ladera, .6, .14)

# Trees --------------------------------------------------------------------------------------------------------------------
number = 0
FICUS, MANGO, CLARA = ('1f3719', '2c4b1e', '3e6428', '577d35'), ('2c451c', '456524', '638332', '8a9d3c'), ('3f6426', '5f8631', '82a53f', 'a5bf55')


def partes():
    global number
    number += 1
    return scene.part('Arbolado', f'Near Copa {number:03}'), scene.part('Arbolado', f'Mid Tronco {number:03}')


def copa(s, v, height, spread, r=.2, fork=None, lean=(0, 0), stems=1, *, alza=0, tones=flora.BROAD, cards=150, bark='7d6f5e', boughs=3, flat=1., roots=0, size=None, lime=0, hang=.55):
    """Tree read from a photo: trunk radius, height of the fork, lean of its top along and across the avenue, number of stems, crown. lime is the height of a white base."""
    (x, z), a = VIA.at(s, v)
    near, core = partes()
    cards, h = round(cards*1.55), suelo(x, z)-.03+alza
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
        flora.limb(core, skin, [flora.add(foot, (flora.UP, -.15)), flora.add(foot, (flora.UP, .32)), flora.add(middle, (d, .03)), end], [r*1.5, r*1.06, r*.92, r*(.8 if stems < 2 else .6)], 6 if r > .17 else 5)
        if lime:
            flora.limb(near, ('Foliage', 'd3cfc2', 'bark'), [flora.add(foot, (flora.UP, -.05)), flora.add(foot, (flora.UP, .32)), flora.add(foot, (tuple(q-p for p, q in zip(foot, end)), lime/fork))], [r*1.56, r*1.13, r*1.06], 7)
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
    flora.crown(near, rng, [(c, r, tall)], tones, int(24+120*r), .34)
    scene.counts['árboles'] += 1


def palma(s, v, height, reach=2.3, fronds=14, r=.12, lime=0, tone=None, sube=(1.35, .25), curl=.52, finura=1., base=0, alza=0):
    """Palm read from a photo: height is the top of the trunk, r its radius, sube the angle of the youngest and oldest fronds, lime the height of a white base, base the length of the sheath of old leaf stalks."""
    near, core = partes()
    (x, z), (dx, dz) = VIA.at(s, v)
    y, lean = suelo(x, z)-.03+alza, rng.uniform(-.12, .12)
    spine = [(x+dx*lean*t*t, z+dz*lean*t*t, y+height*t) for t in (0, .07, 1)]
    for i, (a, b) in enumerate(zip(spine, spine[1:]) if height > .5 else ()):
        flora.limb(core, ('Foliage', tone or ('a9a294', 'b9b2a3')[i % 2], 'bark'), [a, b], [r*(1.55, 1.1, .88)[i], r*(1.55, 1.1, .88)[i+1]], 6)
    top = flora.add(spine[-1], (flora.UP, base or .35))
    if height > .5:
        flora.limb(core, ('Foliage', '6f6a4d' if base else '7c9a45', 'bark'), [spine[-1], flora.add(spine[-1], (flora.UP, .45*(base or .35))), top], [r*1.05, r*(1.9 if base else 1.25), r*.7], 6)
    flora.lobe(core, ('Foliage', flora.FRONDS[0], 'feather'), rng, flora.add(top, (flora.UP, -.05)), reach*.3, .3, .2, 5)
    for i in range(fronds):
        a, k = i*flora.GOLDEN+rng.uniform(-.15, .15), i/(fronds-1)
        rise, size, color = sube[0]+(sube[1]-sube[0])*k+rng.uniform(-.08, .08), reach*rng.uniform(.9, 1.1), flora.pick(rng, flora.FRONDS, 1-k)
        p, rib, along = top, [], 0
        for step, half in ((0, .03), (.3, .3), (.36, .31), (.34, 0)):
            along += step*size
            p = flora.add(p, (flora.heading(a, rise), step*size))
            rise -= curl*(.73+step)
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
        flora.limb(near, ('Foliage', flora.LIME, 'bark'), [(x, z, suelo(x, z)+t) for t in (-.05, .3, lime)], [r*1.75, r*1.5, r*1.2], 7)
    scene.counts['palmas'] += 1


# Median shade trees: station, offset, height, crown radius, trunk radius, fork, lean, stems.
for s, v, h, r, t, fork, lean, stems, tones in (
        (33, -6.8, 11.5, 6.2, .36, 2.9, (.4, -.3), 1, FICUS), (79.2, -6.7, 9.5, 4.6, .22, 2.6, (-.3, .2), 1, MANGO), (107.8, -5.9, 11, 5.8, .34, 2.7, (.3, .3), 1, FICUS), (147.4, -6, 13, 7, .34, 2.4, (.3, .2), 3, FICUS), (165.3, -6.2, 11, 5.6, .26, 2.9, (-.4, -.3), 1, FICUS), (178.6, -6.3, 10.5, 5, .24, 2.8, (-1.1, .3), 1, MANGO),
        (219.6, -6.3, 11, 5.4, .24, 2.3, (.2, -.2), 3, FICUS), (225, -5.9, 11, 5, .22, 3, (.4, .3), 1, FICUS), (234.6, -6.1, 13, 7, .42, 3, (.3, .2), 2, FICUS), (243.5, -6.6, 12, 5.8, .28, 3, (-.2, -.3), 1, FICUS), (256, -6.4, 11.5, 5.8, .26, 2.9, (.3, .3), 1, MANGO), (348.8, -6.2, 12, 6.4, .33, 2.9, (-.3, .2), 1, FICUS), (355, -6, 12, 5.8, .28, 3, (.3, -.2), 1, FICUS),
        (405, -6.1, 11.5, 6, .3, 2.8, (-.4, 0), 1, FICUS), (425, -6, 13, 6.8, .36, 3, (.3, .2), 1, FICUS), (441.8, -6, 13, 7, .4, 2.9, (-.3, .2), 2, FICUS), (453, -6.1, 12, 6, .3, 3, (.3, -.2), 2, FICUS), (500.6, -6.2, 10.5, 5, .22, 2.8, (.2, .2), 1, FICUS), (507.4, -6.4, 10.5, 4.8, .2, 3, (-.2, 0), 1, MANGO),
        (514, -6.2, 12, 6, .3, 2.7, (.2, -.2), 2, FICUS), (520.7, -6.2, 11, 5, .22, 2.9, (.3, .2), 1, FICUS), (537.2, -6.2, 12, 6, .28, 2.7, (-.2, .1), 1, FICUS), (543.6, -6, 12, 5.8, .28, 2.8, (.2, .2), 1, FICUS), (551.6, -6, 10.5, 4.8, .2, 2.8, (.3, -.2), 1, FICUS), (557.8, -5.6, 9, 4, .16, 2.6, (.3, .2), 1, MANGO),
        (583.4, -6.2, 11, 5.2, .24, 3, (.2, .2), 1, MANGO), (590, -6.4, 11.5, 5.2, .24, 3.1, (-.2, .2), 1, FICUS), (605.6, -5.9, 12.5, 6.2, .34, 3.4, (.3, .2), 1, FICUS), (611.2, -6.3, 11.5, 5.4, .26, 3, (.3, -.2), 1, FICUS)):
    copa(s, v, h, r*1.14, t, fork, (lean[0]*.6, lean[1]*.6), stems, tones=tones, cards=int(26+16.2*r), boughs=5 if r > 5 else 4, roots=5 if t > .27 else 0, hang=.85, size=1.6+.07*r, bark='6f6252')
for s, v, h, r, t, fork in ((122, -7.3, 4.6, 1.8, .07, 1.7), (262, -7.3, 5, 1.9, .07, 1.8), (276, -6.7, 7, 2.8, .14, 2.2), (397.4, -7, 5.4, 2.2, .1, 1.9)):
    copa(s, v, h, r, t, fork, tones=CLARA, cards=95)
# Trees of the walks and courts, and those that hang over the wall at stations 528 to 556.
copa(533.6, -21.8, 9.5, 4.6, .2, 2.8, tones=FICUS, cards=92), copa(541, -22.2, 9, 4.4, .2, 2.8, tones=MANGO, cards=92), copa(550.4, -22, 10, 4.8, .22, 3, tones=MANGO, cards=115), copa(648.6, 12.9, 9, 3.8, .2, 2.8, tones=MANGO, cards=100), copa(652.4, 11.9, 8.4, 3.4, .18, 2.6, tones=FICUS, cards=110), copa(579.2, -23.4, 7.4, 4.2, .2, 2.2, tones=LIMA, cards=100), copa(588, -24.6, 5, 3, .14, 1.8, tones=LIMA, cards=80), copa(602, -28.4, 11, 5.6, .3, 3, tones=FICUS, cards=92), copa(595.6, -30, 10, 5, .26, 3, tones=MANGO, cards=110), copa(72, 10.4, 10, 4.6, .22, 2.8, tones=FICUS, cards=92)
copa(445.6, 8.7, 13, 6, .42, 3.2, (.3, -.5), tones=MANGO, cards=210, boughs=5, lime=1.7, hang=1), copa(366.2, 5.1, 9.5, 4.4, .24, 2.6, (.3, -.2), 1, tones=MANGO, cards=160, boughs=4), copa(370.6, 5.4, 9, 4, .22, 2.6, (-.2, .2), 1, tones=MANGO, cards=115), copa(177.6, -22, 7.6, 3.6, .2, 2.4, tones=MANGO, cards=150)
copa(229.4, 10.2, 8.5, 3.4, .18, 2.4, tones=FICUS, cards=62), copa(234.4, 10.6, 9.5, 3.8, .2, 2.6, tones=FRONDA, cards=66), copa(223.6, 11.4, 7.5, 3.2, .16, 2.2, tones=MANGO, cards=60)
copa(337.8, -5.7, 5.6, 3.5, .2, 1, tones=CLARA, cards=100, boughs=4, bark='5e5142', size=1.5)        # low fork, large leaves
copa(555.9, 11.9, 13, 7, .75, 4.6, tones=FICUS, cards=140, boughs=5, bark='4f463c', size=2.1)          # old fig that stands over the kiosk
# Tropical trees, palms and big leaves on the hill, by eye.
ALTURA = lambda s: next(h for a, b, h in CERRO if s < b)-.15  # noqa: E731
for s, v, h, r, tones in ((312, -23.5, 7.5, 3.6, FRONDA), (324, -23, 9, 4.2, FICUS), (335.5, -23.4, 8.4, 4.2, FRONDA), (346.5, -23, 9.5, 4.6, FICUS), (357, -23.6, 8.6, 4.2, MANGO), (367.5, -23, 9.4, 4.5, FRONDA)):
    copa(s, v, h, r, .17, 2.6, alza=ALTURA(s), tones=tones, cards=60, boughs=3, size=1.85, hang=.9)
for i in range(10):                                                                            # dense dark mass behind them
    s, v = 300+7.7*i+rng.uniform(-1, 1), -23.9+rng.uniform(-.5, .5)
    x, z = P(s, v)
    c, tall = (x, z, acera(x, z)+ALTURA(min(s, 373))+2.5), rng.uniform(2.6, 3.7)
    flora.lobe(plantas, ('Foliage', '1f3518', 'plain'), rng, c, 3.5, tall*.78, 2.5, 7, ((-.6, .9), (.3, .95)), .12)
    flora.crown(plantas, rng, [(c, 4.4, tall)], (FRONDA, FICUS, flora.BROAD)[i % 3], 34, 3.1, drop=.9)
for s, v, h in ((318.5, -22, 4.2), (330, -22.3, 5), (341.3, -22.4, 4.4), (351.8, -22, 5.4), (362.6, -22.2, 4.6)):
    palma(s, v, h, 2.4, 9, .1, sube=(1.35, 0), alza=ALTURA(s))
for s in (308.6, 316.4, 324.4, 332.2, 339.7, 347, 354.6, 361, 369):
    palma(s+rng.uniform(-.8, .8), -20.9+rng.uniform(-.5, .4), .25, 1.8, 7, .05, tone='6f8a45', sube=(1.5, .5), finura=1.5, alza=ALTURA(s))
for s, v in ((41.2, -6.1), (41.7, -7.3)):
    bola(s, v, 1.6, .55, .06, OSCURO_)
for s, v, h in ((257.7, 4.1, 1.3), (262.4, 4, 1.2), (266.5, 3.9, 1.2)):
    bola(s, v, h, .55, .12, OSCURO_)
for s, v in ((459, -7.2), (460.4, -5.4), (461.2, -7.6)):
    bola(s, v, 1, .5, .1, OSCURO_)
LISO, PARDO = 'b3ada0', '8d7b69'
# Royal and other tall palms: station, offset, height, frond length, trunk radius, white base.
for s, v, h, reach, r, lime in ((25.8, -8.3, 7.5, 2.2, .13, 0), (61.8, -6.9, 8, 2.4, .2, 0), (73.7, -6.1, 8, 2.3, .15, 0), (81.9, -5.6, 7, 2, .12, 0), (46.4, -18.6, 11, 2.6, .21, 0), (61.8, -17.1, 8, 2.5, .15, 0), (77.6, -17, 11, 2.6, .24, 0), (36.7, -18.4, 11, 2.6, .2, 0),
                                (54.5, 4, 9, 2.4, .17, 0), (103.2, 4.7, 9, 2.5, .17, 0), (112.7, 4.4, 9.5, 2.5, .17, 0), (121.3, 4.3, 9.5, 2.5, .17, 0), (133.9, 4.3, 9.5, 2.5, .17, 0), (141.8, 4.3, 9.5, 2.5, .17, 0), (149.9, 4.5, 9.5, 2.5, .17, 0), (162, 4.2, 10, 2.5, .2, 0), (164.6, 3.9, 10, 2.5, .2, 0),
                                (149.9, -18, 10, 2.5, .2, 0), (160, -18, 10, 2.5, .2, 0), (204.4, -18.2, 10, 2.5, .17, 0), (214.5, -18.4, 9.5, 2.4, .16, 0), (247.2, -18.2, 9.5, 2.4, .17, 0), (273.6, 4.3, 9, 2.4, .16, 0), (278.9, 7.3, 9, 2.4, .16, 0),
                                (317.2, -6.1, 7, 2.3, .17, .9), (312, 4.5, 9, 2.4, .17, 0), (321.6, 4.5, 9, 2.4, .17, 0), (326.4, 4.6, 9, 2.4, .17, 0), (346.5, 4.3, 9, 2.4, .17, 0), (395.1, 4.7, 10.5, 2.6, .21, 0), (400.3, -16.1, 11, 2.6, .22, 1.3), (418, -15.9, 11, 2.6, .22, 1.3), (434.3, -16.1, 11, 2.6, .22, 1.3),
                                (441.9, -16.2, 11, 2.6, .22, 1.3), (455.6, -16.2, 11, 2.6, .22, 1.3), (461.6, -16.2, 11, 2.6, .22, 1.3), (467.1, 4.4, 11, 2.6, .23, 0), (467.6, 8.4, 11, 2.6, .23, 0), (470.6, 8.9, 11, 2.6, .2, 0), (480.8, 8.4, 10, 2.5, .18, 0), (523, 3.8, 10, 2.5, .19, 1.3), (526.2, 3.8, 10.5, 2.5, .19, 1.3), (529.6, 3.7, 10, 2.5, .19, 1.3),
                                (534.3, 3.8, 10.5, 2.5, .19, 1.3), (544.7, 4.2, 10, 2.5, .19, 1.3), (582.4, 4.2, 9.5, 2.4, .17, 0), (604.8, 3.9, 11, 2.6, .2, 0), (604.1, -7.9, 8.5, 2.4, .17, 0), (622.1, -5.4, 4.6, 2.2, .11, 0), (636.5, 14.4, 9, 2.4, .17, 0), (513.3, -19.9, 7, 2.1, .14, 0), (515.5, -23.6, 8, 2, .07, 0)):
    palma(s, v, h, reach, 10, r, lime, tone=rng.choice((LISO, 'aaa395', 'a0988a')), sube=(1.35, -.1))
palma(43, -7.4, 7, 2.5, 15, .11, tone=PARDO, sube=(1.3, -.1))
for s, v, h in ((50.3, -7.9, 4.2), (52.6, -7.1, 5), (54.3, -8, 4.6), (57, -7.3, 5.4), (58.4, -6.2, 4.8)):
    palma(s, v, h, 1.5, 9, .06, tone=PARDO, sube=(1.3, 0))
for s, v, h in ((612.4, -21.9, 2.6), (613.2, -21.3, 3.6), (613.9, -22.3, 4.6), (614.6, -21.2, 2.2), (615.3, -21.9, 4), (616.1, -20.9, 3), (616.7, -22.3, 5), (617.6, -21.4, 3.4), (618.6, -22.2, 4.4)):   # clumps of cane palm behind the fence
    palma(s, v, h, 2.5, 9, .07, tone='8f9a5a', sube=(1.45, .35))
for s, v in ((613, -21.8), (615, -21.6), (617.2, -21.9)):                       # leaves from the ground
    palma(s, v, .3, 2.3, 9, .05, tone='8f9a5a', sube=(1.5, .7))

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


# West side chain, east side poles, and the single poles of the median.
poste('a', 66.7, -17.6, 10.5, 'a7a295', coils=1), poste('b', 86.1, -17.4, 10.5, 'a7a295', cans=1), poste('c', 127.8, -19, 10.5, 'a7a295'), poste('d', 166.4, -18.4, 10.5, 'a7a295', coils=1), poste('e', 179.1, -19.3, 10.5, 'a7a295', cans=2, coils=1), poste('f', 195.9, -21.4, 10.5, 'a7a295', coils=1), poste('g', 254.8, -19, 10.5, '8b7357', r=.14), poste('h', 290.9, -20, 10.5, 'a7a295', coils=1)
poste('k', 404.6, -18, 11, 'aea898', r=.2), poste('k2', 445.4, -18.6, 9, '9aa0a2', arm=False, r=.1, kind='Metal', lamp=1.8), poste('l', 470.4, -16.4, 11, 'a7a295', 1.15, cans=1, coils=1, r=.2, alto=1.25), poste('m', 483.6, -17, 10.5, 'a7a295', lean=(.5, 0)), poste('n', 524, -16.9, 9.5, '9aa0a2', .45, False, r=.09, kind='Metal'),
poste('o', 528.9, -16.4, 10.5, 'a7a295', coils=1), poste('p', 564.4, -16.9, 11, 'b0a99b', r=.21), poste('q', 621, -16.7, 10.5, 'a7a295'), poste('q2', 622, -16.5, 8, '8b7357', arm=False, r=.12), poste('s', 623.4, -23.1, 6.8, '9aa0a2', arm=False, r=.09, kind='Metal'), poste('r', 626.9, -23.1, 9, '9aa0a2', arm=False, r=.1, kind='Metal', lamp=2)
poste('A', 6.2, 8.5, 11, 'a7a295', cans=2, coils=1), poste('B', 205.9, 6, 10.5, 'a7a295', coils=2), poste('C', 277.6, 7.3, 10.5, '8b7357', r=.14), poste('D', 395.4, 9.1, 10.5, 'a7a295'), poste('E', 387.6, 7.6, 10.5, 'a7a295', coils=1), poste('E2', 389.7, 4.6, 9, '6a5245', arm=False, r=.11), poste('d2', 171.1, -19.6, 7, '63656a', arm=False, r=.06, kind='Metal'), poste('F', 414.8, 4.7, 9, '9aa0a2', .45, False, alto=.4, r=.09, kind='Metal'), poste('G', 604.5, 4.1, 8, '9aa0a2', arm=False, r=.07, kind='Metal')
poste('H', 646.3, 3.9, 9, '9aa0a2', arm=False, r=.1, kind='Metal', lamp=-2), poste('I', 225.8, 4.8, 9, '9aa0a2', .4, False, r=.1, kind='Metal', alto=.3, lamp=-2)
for name, s, v, h, r, reach in (('M1', 20, -7.3, 9, .1, 2), ('M2', 169.6, -5.8, 9, .1, 0), ('M3', 172.3, -6.3, 9, .1, 0), ('M4', 229.3, -6.3, 9, .1, 2), ('M5', 273.3, -6.3, 9, .1, 0), ('M6', 323.7, -6.6, 9, .1, 2), ('M7', 360, -5.4, 9, .15, 0), ('M8', 361, -6.3, 9, .1, 0), ('M9', 413.4, -7.2, 9, .1, -2), ('M10', 460.4, -6.5, 9, .1, 0), ('M11', 395, -7.2, 9, .1, 0), ('M12', 511.1, -6.6, 9, .1, 2), ('M18', 487.4, -5.8, 10, .15, 0), ('M13', 557.4, -5.2, 7, .07, 0), ('M14', 624.8, -5.2, 9, .11, 2), ('M16', 620.2, -5.7, 9, .16, 0), ('M17', 619.4, -5.9, 9, .16, 0), ('M15', 638.9, -5.2, 10, .16, 0)):
    poste(name, s, v, h, '9aa0a2' if r < .155 else 'a7a295', .6 if name in ('M4', 'M5', 'M8', 'M12', 'M14') else 0, False, r=r, kind='Metal' if r < .155 else 'Concrete', lamp=reach, alto=.3)
for chain in ('abcdef', 'hk', 'kl', 'mo', 'opq', 'gh', 'ED'):
    for p, q in zip(chain, chain[1:]):
        (p, hp, a), (q, hq, b) = puntas[p], puntas[q]
        far = hypot(p[0]-q[0], p[1]-q[1])
        for d, drop in ((-.85, 0), (0, 0), (.85, 0), (.1, 2.4)):
            kit.wires(cables, [(*shift(p, a, 0, d), hp-drop), (*shift(q, b, 0, d), hq-drop)], .012*far+.1*(drop > 0))


def bolardo(s, v, h, color=AMARILLO, r=.055, foot=0):
    p = P(s, v)
    y = suelo(*p)
    if foot:
        muebles.post(color, p, p, y-.01, y+.22, foot, foot*.7, 6)
    muebles.post(color, p, p, y-.03, y+h, r, r, 6)
    scene.counts['postes bajos'] += 1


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


ROJO, VERDE_ = ('Metal', 'b23a2c'), ('Metal', '66755c')
for s in (37.6, 40.3, 42.1, 44.3, 47.5, 50):
    bolardo(s, -19.1, .9, ROJO, .05)
AMARILLOS = [(39.1, -21.8), (42.3, -21.4), (45.1, -21.1), (47.4, -20.9), (49.9, -20.6)]
for s, v in AMARILLOS:
    bolardo(s, v, .95, r=.05)
for p, q in zip(AMARILLOS, AMARILLOS[1:]):                                                        # white chain
    a, b = P(*p), P(*q)
    muebles.tube(('Metal', 'd6d6d0'), [(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, suelo(*a)*(1-t)+suelo(*b)*t+.88-.36*4*t*(1-t)) for t in (0, .2, .4, .6, .8, 1)], .022, 3)


def hidrante(s, v, color=ROJO):
    p = P(s, v)
    y = suelo(*p)
    for lo, hi, r, t in ((-.03, .08, .16, .16), (.08, .6, .1, .1), (.6, .66, .14, .14), (.66, .82, .12, .03)):
        muebles.post(color, p, p, y+lo, y+hi, r, t, 8)
    caja(s, v, .36, .12, .12, color, lift=.42)
    scene.counts['hidrantes'] += 1


def senal(s, v, height=2.7, color='d9d9d4', shape='square', sur=True):
    """Blank sign on a post. sur: it faces traffic that comes from the south."""
    (x, z), a = VIA.at(s, v)
    kit.sign_post(postes, x, z, suelo(x, z), a if sur else (-a[0], -a[1]), color, shape, height)
    scene.counts['señales'] += 1


def rombo(s, v, height=2.6, sur=False, color='d59a2a'):
    """Yellow diamond on a post."""
    (x, z), a = VIA.at(s, v)
    y, k = suelo(x, z), -.05 if sur else .05
    postes.post(GRIS, (x, z), (x, z), y-.05, y+height, .032, .032, 6)
    for off, c in ((k, ('Metal', color)), (k*.5, GRIS)):
        pts = [(*shift((x, z), a, off, w), y+height-.42+t) for w, t in ((-.42, 0), (0, -.42), (.42, 0), (0, .42))]
        postes.face(c, *pts), postes.face(c, *pts[::-1])
    scene.counts['señales'] += 1


def semaforo(s, v, reach, rumbo='N', alto=6.4):
    """Curved signal mast. rumbo is the way its traffic goes: N or S along the avenue, E or O across it. reach is positive to the right of that traffic."""
    (x, z), (i, j) = VIA.at(s, v)
    f, k = kit.Local(postes, x, z, suelo(x, z), {'N': (i, j), 'S': (-i, -j), 'E': (-j, i), 'O': (j, -i)}[rumbo]), 1 if reach > 0 else -1
    f.bend(('Metal', 'b9bfbe'), [(0, 0), (0, 3.6), (.14*k, 4.8), (.55*k, 5.65), (1.35*k, 6.2), (reach, alto)], [.12, .095, .085, .075, .065, .05], 6)
    kit._head(f, reach, alto-.65), kit._head(f, .26*k, 2.75), caja(s, v, .6, .6, .08, CONC, lift=-.01)
    scene.counts['semáforos'] += 1


def panel(s, v, h=3.3, pie='2c2d2f'):
    """Tall blank digital panel across the avenue on a dark base."""
    if pie:
        caja(s, v, .5, 1.45, .75, ('Concrete', pie), lift=-.05, part=postes)
    else:
        caja(s, v, 1.3, 2, .1, ('Concrete', '9b6a50'), lift=-.02)                            # terracotta slab, brown sides down to the floor
    claro = pie == 'bdb7aa'                                                                     # light concrete all round the screens
    caja(s, v, .26 if claro else .22, 1.45 if claro else 1.35, h-(.7 if pie else 0), ('Concrete', pie) if claro else ('Metal', '26282b' if pie else '6a5344'), lift=.7 if pie else 0, part=postes)
    if claro:
        caja(s, v, .285, 1.22, h-.94, ('Metal', '26282b'), lift=.8)
    for k in ((-.14, .14) if claro else (-.125, .125)):
        caja(s+k, v, .03, 1.08 if claro else 1.15, h-1.06 if claro else h-1, ('Metal', '8d9aa6'), lift=.85)
    scene.counts['paneles'] += 1


hidrante(14.9, -19.9), hidrante(199, -21.5), hidrante(400.5, 6.8)
semaforo(210, -4.2, 4.6), semaforo(398.5, -4.1, 4.4), semaforo(464.2, -7, 4.4, 'S'), semaforo(201.7, 7.9, -4, 'E'), semaforo(376.5, 10.2, -4, 'E'), semaforo(470.5, 7, -4, 'E'), semaforo(483.6, 3.5, -4.6), semaforo(639.9, -4.5, 3.6), semaforo(372.2, -16.6, 5, 'O')
panel(212.6, -6.5), panel(304.7, -6.3, 3.1, 'bdb7aa'), panel(418.7, -5.3, 3.3, 'bdb7aa'), panel(614.7, -5.3, 3, '')
for args in ((40.5, -5, 2.3), (85.4, -5, 3.4), (104, -5, 2.9), (109.6, -7.9, 2.4), (209, -8.9, 2.6, 'd9d9d4', 'square', False), (266.6, -4.4, 2.5), (303, -7.9, 2.4, 'd9d9d4', 'square', False), (314.5, -4.2, 3), (462.5, -4.1, 3), (52, 4.8, 2.6, 'b23a2c', 'round'), (78, -18, 2.5, 'd9d9d4', 'round', False), (263.3, 4.2, 2.4), (269.7, 4.1, 3),
             (169, 3.7, 2.6), (220.2, 4.6, 2.4), (352.7, 3.6, 2.9), (389.8, -15.8, 2.8, '6f4a35'), (472.3, -18.6, 2.5, 'd9d9d4', 'square', False), (520.7, -16, 2.7, 'd9d9d4', 'square', False), (310.2, -16.9, 3.5, 'd9d9d4', 'round', False)):
    senal(*args)
rombo(17.6, -18, 3), rombo(556.7, -15.9, 2.5), rombo(597.5, 4.3, 2.6, True), rombo(621, 4.5, 2.6, True), bolardo(469, 7.9, 2.5, ('Metal', '7a5646'), .03), caja(469, 7.9, .95, .03, .22, ('Metal', '3f8a72'), lift=2.45)
for s, v, h, color, r in ((7.3, 9, 1.6, ('Metal', 'c8702c'), .05), (41.2, 6.5, 1, NEGRO, .05), (44.4, 6.6, 1, NEGRO, .05), (56.9, 7.4, .8, NEGRO, .06), (51, -20.1, .9, ROJO, .05), (104, -5.4, .9, GRIS, .05), (119.6, -6.5, 1, CAL, .06), (275.2, -17.5, 1.1, CAL, .09), (333, 4.9, 1.1, NEGRO, .06), (341.5, 7, 5, ('Metal', '3c6ea8'), .07),
                          (386.1, -20.4, 1, GRIS, .06), (196.2, -22.4, 4.4, ('Metal', '3c6ea8'), .08), (243.6, -18.4, 5, ('Metal', '3c86c8'), .07), (582, 9.3, 1.1, GRIS, .06), (597, -17.2, 1, GRIS, .05)):
    bolardo(s, v, h, color, r)
for s, v in ((634.9, -3.55), (637.3, -3.5), (631.6, -8.4), (634, -8.2), (626.2, -18.3), (627.1, -19.5), (627.9, -21.4)):
    bolardo(s, v, .5, CONC, .14)
caja(341.5, 7, 2.5, .22, 1.7, CAL, lift=3.9, part=postes), caja(341.5, 6.87, 2.2, .03, 1.35, ('Metal', '2c3440'), lift=4.1, part=postes)
# Bust on its plinth at the south tip of the fifth island, white obelisk on a lobed base near the north end.
(x, z), a = VIA.at(395.6, -5.8)
y = cesped(x, z)
caja(395.6, -5.8, 1.7, 1.7, .16, CONC, cesped, -.06), caja(395.6, -5.8, 1.2, 1.2, .14, MURO, cesped, .08)
cuadro = lambda e, h: [(*shift((x, z), a, i*e, j*e), y+h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E731
postes.solid(MURO, cuadro(.5, .22), cuadro(.32, 1.75)), postes.solid(MURO, cuadro(.38, 1.75), cuadro(.38, 1.84))
BRONCE = ('Metal', '55594f')
for lo, hi, r, t in ((1.84, 1.95, .12, .12), (1.95, 2.18, .24, .27), (2.18, 2.28, .2, .09), (2.28, 2.36, .08, .09), (2.36, 2.5, .1, .125), (2.5, 2.62, .125, .07)):
    postes.post(BRONCE, (x, z), (x, z), y+lo, y+hi, r, t, 8)
for h in (.75, 1.2):
    caja(395.18+.1*(h-.7), -5.8, .03, .36, .32, ('Metal', '6c7073'), cesped, h)
(x, z), a = VIA.at(627.3, -6.3)
y = cesped(x, z)
for k in (0, .25, .5, .75):
    p = shift((x, z), (cos(tau*k+.8), sin(tau*k+.8)), .75)
    muebles.post(CONC, p, p, y-.25, y+.16+.004*k, .8, .78, 14)
postes.solid(MURO, cuadro(.52, .1), cuadro(.52, .5)), postes.solid(MURO, cuadro(.46, .5), cuadro(.38, 3.2)), postes.solid(MURO, cuadro(.38, 3.2), cuadro(.02, 3.6))
caja(627.74, -6.3, .03, .5, .8, ('Metal', '3a3b3c'), cesped, 1.1)
for s in (39, 41.4, 43.8, 46.2, 48.6):
    riel([(s-.4, -24.3), (s+.4, -24.3)], .6, AMARILLO)                                            # low stops of the parking court
caja(518.2, -21.4, 2.2, .4, .1, CAL, ladera, .4), caja(517.4, -21.4, .1, .4, .42, CAL, ladera), caja(519, -21.4, .1, .4, .42, CAL, ladera)                       # white bench on the lawn
caja(623.2, -24.5, .1, 2.9, 1.3, ('Metal', '3f7f6a'), lift=5.3, part=postes), caja(83.7, 9.3, 2.4, 2.4, 2.5, ('Concrete', 'c9c7c0'), lift=.45), caja(83.7, 9.3, 2.7, 2.7, .1, ('Concrete', '9b9890'), lift=2.95), caja(83.7, 8.08, 1.1, .04, .9, ('Metal', '3a3f42'), lift=1.45)                       # green board with no text, guard booth
caja(640.2, 15, .45, 1.5, 6.2, ('Metal', '2f6fb4'), part=postes), caja(639.96, 15.1, .03, 1.1, 5, ('Metal', 'd9dcdc'), lift=.7, part=postes)                       # blank blue pylon
caja(555, -5.1, .06, .8, 1.45, ('Concrete', '7a5a3e'), lift=1.3), bolardo(554.92, -5.45, 2.75, ('Concrete', '8a6a48'), .04), bolardo(554.92, -4.75, 2.75, ('Concrete', '8a6a48'), .04)
bolardo(391.3, 4.6, .9, CAL, .1), bolardo(391.3, 4.6, .6, ROJO, .104)
# Cabinets, kerb block, pylons and other furniture.
caja(172.1, -19.3, .8, .6, 1.7, ('Metal', '66727f')), caja(205.1, 6.5, .45, .3, 2.1, ('Metal', '9a9d9c')), caja(369.5, -5.3, .7, .5, 1.8, VERDE_), caja(369.5, -6.8, .8, .8, 1, CONC), caja(462.3, -5.5, .55, .35, 1.15, ('Metal', '8496a0')), caja(464.4, -7, .62, .62, .5, CONC), caja(579.5, 8.4, 1.6, 1, 2.3, ('Metal', '2b2d2f'), lift=.1), caja(579.5, 8.4, 1.9, 1.3, .16, CAL)
caja(470.2, -19.5, .5, 1.5, 3.5, ('Metal', '8d2f2a'), part=postes), caja(470.2, -19.5, .54, 1.52, .9, ('Metal', '242628'), part=postes), caja(228.3, -6.2, .7, .7, .5, CONC), caja(515.5, 4.4, 2.2, 1.25, 1.05, ('Metal', '3f6b52'), lift=.4), caja(515.5, 3.74, 2.4, .06, .12, CREMA, lift=.95), caja(515.5, 3.74, 2.4, .06, .12, CREMA, lift=.3), caja(514.35, 4.4, .08, 1.35, 1.1, CREMA), caja(516.65, 4.4, .08, 1.35, 1.1, CREMA)
caja(389.7, 4.6, 1.15, 1.15, 1.2, ('Concrete', 'a69e90'))                                           # block with narrow slanted black bands that meet at its corners
(x, z), a = VIA.at(389.7, 4.6)
for k in range(4):
    f = kit.Local(muebles, x, z, suelo(x, z), (a, (-a[1], a[0]), (-a[0], -a[1]), (a[1], -a[0]))[k])
    for i in range(6):
        u = -1.5+.37*i
        g = Polygon([(u, 0), (u+.17, 0), (u+1.37, 1.2), (u+1.2, 1.2)]).intersection(box(-.575, .02, .575, 1.18))
        if g.area > .004:
            ring_ = [((-1)**k*p, .582, h) for p, h in list(g.exterior.coords)[:-1]]
            f.facing(('Concrete', '3a3935'), (0, 1, 0), *ring_)
# Kiosk on the corner of Calle 52 Este: rubble base, dark wood, blank blue canopy.
TABLA, TOLDO = ('Concrete', '4a382c'), ('Metal', '34509c')
for s, v, a, b in ((558, 8.5, 6.8, 3.9), (559.7, 11.4, 3.4, 2.4)):
    caja(s, v, a, b, 1, ground_('8a8174'), lift=-.05, part=muros), caja(s, v, a-.1, b-.1, 2.1, TABLA, lift=.95, part=muros)
    caja(s, v, a+1, b+1, .8, TOLDO, lift=2.95, part=muros)
for a, b in (((554.6, 6.55), (561.4, 6.55)), ((561.4, 6.55), (561.4, 12.6))):
    piedras(a, b, .95, ('5d554c', '6a6158', '514a43', '736a5f'), .012, 1.1, .02)
for s, v, a, b in ((556.1, 6.53, 2, .04), (559.4, 6.53, 2.6, .04)):                            # open counters
    caja(s, v, a, b, 1.1, OSCURO, lift=1.3, part=muros)
x, z = P(641.6, 12.2)
muebles.post(CAL, (x, z), (x, z), acera(x, z)-.05, acera(x, z)+.75, 1.15, 1.25, 16), flora.shrub(scene, plantas, x, z, acera(x, z)+.65, 1.9)
for s, v in ((500.6, 4.2),):
    x, z = P(s, v)
    muebles.post(('Concrete', '6e6a62'), (x, z), (x, z), acera(x, z)-.02, acera(x, z)+.62, .5, .44, 8), flora.shrub(scene, plantas, x, z, acera(x, z)+.5, .6)
x, z = P(465.4, -7.6)
muebles.post(('Concrete', '8a867c'), (x, z), (x, z), acera(x, z)-.05, acera(x, z)+.55, .22, .2, 9)

if __name__ == '__main__':
    scene.build('Avenida Federico Boyd in Bella Vista from Avenida Balboa to Vía España: two carriageways, planted median, walks, drives, walls, planting and furniture. '
                'Centre lines and outlines are mapped. Kerbs, paint, floors and furniture are placed from open street panoramas; heights and planting sizes are estimates.', 130000, 5000, 20)
