# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Calle 47 and Calle Aquilino de la Guardia. Roadways, aceras, planting and street furniture.

Centre lines, side streets, building outlines and the three crossings at Calle 52
are mapped (OpenStreetMap). The kerbs of Calle 52 on both sides of its crossing
were measured on three panoramas and run on into the scene calledos. Kerb lines, lanes, paving, drains, planting, lamps and
poles are read from open street photos of 2024 and 2025. Their positions are
estimated from the photo cameras, to about a metre along and half a metre across
the street. Floors where no photo shows the ground are plain and estimated.
Sign plates, advertising panels and painted walls are blank colour fields.
"""
from bisect import bisect_right
from math import atan2, ceil, cos, floor as down, hypot, pi, sin, tau
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, box, prepare, segmentize  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, axis, lines, polygons, shift, smooth  # noqa: E402
from street_section import Clear, arrow, merge  # noqa: E402

scene = Scene(__file__, 1604)
rng, ground = scene.rng, scene.ground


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


C = Axis(rounded(points('w176099313'), 6))                                      # Calle 47, traffic runs west
A = Axis(rounded(points('w380236768')))                                         # Aquilino, Calle 50 to Avenida Balboa
N = Axis(rounded(points('w372836813')))                                         # Aquilino, Calle 52 to Calle 50
SEAM_C = 272.19                                                                 # the scene of Calle Uruguay starts here
# Kerb lines read from the photo cameras. L is the left and R the right side of each axis.
EDGE = {
    (C, 1): knots((0, 2.3), (62, 2.3), (100, 1.7), (150, 1.5), (195, 1.4), (225, 1.7), (255, 2.4), (SEAM_C, 2.4)),
    (C, -1): knots((0, -1.9), (27.3, -1.9), (28.6, -4.95), (61, -5.2), (64, -6), (174, -6.1), (178, -5.3), (194, -5.3), (198, -6),
                   (264, -5.8), (269.5, -1.65), (SEAM_C, -1.65)),
    (A, 1): knots((23, 7), (97, 7.2), (107, 7.3), (133, 7.3), (142, 7.4), (214, 7.4), (330, 7.2), (350, 6.6), (362, 5.8),
                  (400, 5.2), (430, 5.7), (471, 6.1), (500, 5.6), (512, 5.6)),
    (A, -1): knots((23, -7), (144, -7.2), (340, -7.2), (368, -7.6), (388, -8.8), (410, -9.9), (428, -9.9), (462, -8.8),
                   (490, -8.5), (512, -7.5)),
    (N, 1): knots((0, 4.5), (168.9, 4.62)), (N, -1): knots((0, -4.5), (168.9, -4.62))}
MID = knots((26, 0), (40, -.8), (210, -.8), (290, -.6), (345, -.6), (385, -1), (415, -2.4), (500, -2.4), (511, -1.5))  # yellow line


def drain(s):
    """The slotted drain of Calle 47 keeps its distance from the north kerb."""
    return EDGE[C, 1](s)-3.75


def edge(c, k):
    return EDGE[c, k]


def off(c, k, d):
    """Offset line d metres behind a kerb."""
    return lambda s: EDGE[c, k](s)+k*d


ASPHALT, PATCH = ('Ground', '52504d', 'asphalt'), ('Ground', '454442', 'asphalt')
SLABS = [('Ground', c, 'asphalt') for c in ('8b857a', '837d72', '928c81')]
LANE, BAY, DAMP = ('Ground', '7c7972', 'slab'), ('Ground', '8a8780', 'slab'), ('Ground', '615f5b', 'slab')
WHITE, WORN, GOLD = ('Ground', 'd9d7cd', 'plain'), ('Ground', 'aca9a0', 'plain'), ('Ground', 'd09a2c', 'plain')
STONES = [('Ground', c, 'plain') for c in ('9b968a', '8c877b', 'a5a093', '827d72')]
YELLOW = ('Ground', 'c69a34', 'plain')
SOIL, LAWN = ('Ground', '6f5c44', 'soil'), ('Ground', '65803f', 'grass')
GRATE, JOINT = ('Ground', '3e3a35', 'grate'), ('Ground', '5f5a52', 'plain')
APRON = ('Ground', 'a39d91', 'broom')
BLACK, DARK, GREY, STEEL = (('Metal', c) for c in ('1d1f20', '34383a', '8f9496', 'c3c6c5'))
CONC, PALE = ('Concrete', 'aaa598'), ('Concrete', 'c9c5b8')

# Plan ------------------------------------------------------------------------------------
# Edges of the finished neighbours along the seams, read from their models: Calle 50 with its plots, then
# Calle Uruguay at the ends of Calles 49, 48 and 47.
TAKEN = merge(*[Polygon(p) for p in (
    [(-440.8181, -948.592), (-438.6007, -949.8885), (-435.2602, -945.5864), (-432.0188, -947.4816), (-432.0197, -947.4856), (-432.02, -947.4915),
     (-432.0197, -947.4945), (-432.0182, -947.5002), (-432.0171, -947.5029), (-432.014, -947.508), (-432.0077, -947.5142), (-413.5486, -961.0535),
     (-413.5413, -961.0575), (-413.5357, -961.0592), (-413.5299, -961.0597), (-413.5241, -961.0592), (-413.5186, -961.0575), (-413.5135, -961.0547), (-413.509, -961.051), (-413.5041, -961.0455), (-412.689, -959.9495), (-412.2135, -961.1266), (-412.309, -961.258), (-411.0879, -962.1456), (-425.7113, -982.1755), (-426.9297, -981.2899), (-427.8164, -982.4998), (-430.3283, -980.6738), (-449.9091, -969.2245),
     (-449.9611, -969.2083), (-449.8363, -966.6674), (-449.3467, -963.3669), (-448.536, -960.1303), (-447.4119, -956.9888), (-445.9853, -953.9725), (-444.27, -951.1106), (-442.2824, -948.4306), (-442.0744, -948.2012)],
    [(-390.8346, -855.6357), (-391.0793, -856.7636), (-391.08, -856.7695), (-391.0795, -856.7754), (-391.0779, -856.781), (-391.0752, -856.7863),
     (-391.0715, -856.7909), (-391.0671, -856.7947), (-391.0591, -856.7986), (-374.7923, -860.2886), (-368.9202, -861.9918), (-370.4405, -867.2335), (-371.7263, -866.2817), (-376.9255, -884.2074), (-375.6399, -885.1598), (-376.9707, -889.7479), (-382.0378, -888.2782),
     (-390.0802, -882.6172), (-390.0866, -882.6134), (-390.092, -882.6113), (-390.0978, -882.6103), (-390.1007, -882.6103), (-390.1092, -882.6117), (-390.1146, -882.6141), (-390.1193, -882.6174), (-390.1262, -882.6251), (-392.08, -885.3655), (-401.6401, -882.5927), (-403.1427, -881.5355), (-403.1506, -881.5315), (-403.1534, -881.5307), (-403.1592, -881.53), (-403.165, -881.5304), (-403.1707, -881.532), (-403.1734, -881.5331), (-403.1783, -881.5363), (-403.1806, -881.5382), (-403.1844, -881.5426), (-403.5406, -882.0415), (-407.95, -880.7626), (-408.2363, -878.8326), (-408.4, -875.5), (-408.2363, -872.1674), (-407.7467, -868.8669), (-406.936, -865.6303), (-405.8119, -862.4888), (-404.3853, -859.4725), (-402.67, -856.6106), (-400.6824, -853.9306), (-399.8562, -853.0191)],
    [(-579.4719, -744.7356), (-578.8706, -741.8261), (-578.8701, -741.8173), (-578.8705, -741.8143), (-578.8722, -741.8087), (-578.8767, -741.8011), (-578.8808, -741.7969), (-578.8832, -741.7951), (-578.8911, -741.7913), (-579.6739, -741.6316), (-579.7, -741.1), (-579.5459, -737.9635), (-579.0851, -734.8571), (-578.3221, -731.8109), (-577.2641, -728.8541), (-575.9215, -726.0153), (-575.5064, -725.3228),
     (-574.1634, -725.621), (-573.3706, -722.0592), (-572.4363, -720.7994), (-570.3274, -718.4726), (-568.0006, -716.3637), (-565.4782, -714.493),
     (-562.7847, -712.8785), (-559.9459, -711.5359), (-558.4383, -710.9964), (-562.1794, -729.8041), (-562.1799, -729.8127), (-562.1788, -729.8184), (-562.1767, -729.8237), (-562.1736, -729.8286), (-562.1696, -729.8327), (-562.1649, -729.8361), (-562.1569, -729.8392),
     (-546.0997, -733.6125), (-549.5344, -749.919), (-548.0667, -750.2282), (-548.9942, -754.6316), (-556.1607, -753.122), (-560.0294, -770.6246),
     (-562.7847, -769.3215), (-565.4782, -767.707), (-568.0006, -765.8363), (-570.3274, -763.7274), (-572.4363, -761.4006), (-574.307, -758.8782),
     (-575.9215, -756.1847), (-577.2641, -753.3459), (-578.3221, -750.3891), (-579.0851, -747.3429)],
    [(-474.43, -1038.72), (-479.8906, -1045.9308), (-469.9576, -1051.9932), (-464.0771, -1055.7107), (-463.9703, -1055.5417), (-456.6165, -1060.1906), (-451.35, -1052.91), (-439.65, -1061.7), (-437.72, -1061.99),
     (-478.97, -1119.06), (-497.2, -1107.53), (-492.0462, -1100.1404), (-497.6616, -1096.5904), (-507.0708, -1090.8477), (-502.17, -1082.83), (-506.2, -1080), (-515.56, -1093.82),
     (-516.06, -1090.33), (-514.75, -1086.16), (-513.86, -1084.69), (-523.54, -1078.21), (-489.42, -1031.04)])])
# Side streets from the axis outwards: line, half width, reach, paving width at left and right, road colour.
SIDES = {name: (Axis(LineString(line)), half, reach, left, right, color) for name, line, half, reach, left, right, color in (
    ('47E', points('w380240079')[::-1], 3.5, 30, 8.5, 8, SLABS[0]),
    ('48', [*points('w997715174')[::-1], (-380.02, -871.34)], 3.4, 35, 8.5, 9, SLABS[1]),
    ('S1', points('w1212654379')[:3], 2.6, 17, 3.4, 4, ('Ground', 'a19b8f', 'slab')),
    ('S2', points('w108848782'), 2.6, 17, 4, 4, ('Ground', '8d887e', 'asphalt')),
    ('51', points('w223760844'), 3.5, 24, 5.6, 9, ASPHALT),
    ('52O', points('w372836814'), 3.5, 22, 5.6, 5.6, ASPHALT),
    ('52E', points('w28878433')[::-1], 3.5, 20, 5.6, 5.6, ASPHALT),
    ('NO', points('w179829767')[::-1], 4.5, 15, 6.2, 6.2, ASPHALT))}


def straight(*pairs):
    """Offsets joined by straight lines."""
    def value(s):
        for (s0, v0), (s1, v1) in zip(pairs, pairs[1:]):
            if s < s1:
                return v0+(v1-v0)*max(0, s-s0)/(s1-s0)
        return pairs[-1][1]
    return value


# Kerbs of Calle 52 on both sides of the crossing, wider than mapped. Read from three panoramas, they run on into the scene calledos.
OESTE, ESTE = SIDES['52O'][0], SIDES['52E'][0]
KERBS = {'52O': (straight((0, -3.8), (22, -3.8)), straight((0, 7.1), (17, 7.1), (22, 6.85))),
         '52E': (straight((0, -7.2), (8.7, -7.2), (11.7, -7), (14.2, -5.8), (17.4, -4.9), (20, -4.5)), straight((0, 5), (8, 5), (14, 4.6), (20, 4.6)))}
MINE = {*scene.plan['streets'], 'w380240079', 'w997715174', 'w1212654379', 'w108848782', 'w223760844', 'w372836814', 'w28878433', 'w179829767',
        'w28878489', 'w176099317', 'w37975146', 'w251418151', 'w383709063', 'w176099330', 'w1000607626'}
avenues = merge(*[line.buffer(width/2, cap_style='flat') for ref, width, line in scene.roads if ref not in MINE])
walls = scene.buildings
free = scene.frame.buffer(4).difference(merge(walls, avenues, TAKEN))
mains = [C.cut(edge(C, -1), edge(C, 1), 0, SEAM_C+.4, .6), A.cut(edge(A, -1), edge(A, 1), 22.5, 999, 1), N.cut(edge(N, -1), edge(N, 1), 0, 169.6),
         C.cut(0, 5.3, 234.4, 246.6),                                                    # loading recess
         A.cut(6, 8, 111.8, 126.4)]                                                      # up to the mouth of Calle 49
spurs = {k: c.cut(-half-.03, half+.03, 0, reach) for k, (c, half, reach, *_) in SIDES.items()}
for name, (lo, hi) in KERBS.items():
    spurs[name] = SIDES[name][0].cut(lo, hi, 0, SIDES[name][2], .8)
LINK = knots((0, 3.45), (17, 3.45), (28.19, 1.547)), knots((0, -3.45), (17, -3.45), (29.6, -2.25))      # kerbs of Calle 48 at the seam
spurs['48'] = SIDES['48'][0].cut(LINK[1], LINK[0], 0, 35)
road = merge(*mains, *spurs.values())
whole = merge(road, avenues)
curves = whole.buffer(4.5, 10).buffer(-4.5, 10).difference(merge(whole, C.cut(0, 9, 226, 255)))
curves = merge(*[g for g in polygons(curves) if g.distance(road) < .1 and .05 < g.area < 60])
# Drop-off lane of the bank behind a kerb-side island. Two photos give the offsets: avenue kerb 7.2, lawn to 8.4,
# pavers to 9.8, lane to 12.1 m. The mouth at Calle 49 is seen, the far mouth is estimated.
isla = A.cut(-9.8, edge(A, -1), 104.4, 118.7).buffer(-1.25).buffer(1.25, 10)
bahia = A.cut(-12.1, -6.9, 100.8, 122.1)
bahia = merge(bahia.buffer(-1.2).buffer(1.2, 8), A.cut(-9, -6.9, 100.8, 122.1), A.cut(-12.1, -9, 119, 122.1))
subida = A.cut(-12.1, -8.7, 122.1, 123.3)                                       # the lane climbs here to the drive beside the bank
orilla = merge(A.cut(edge(A, -1), 0, 90, 132), bahia)
bahia = merge(bahia, orilla.buffer(1.4, 8).buffer(-1.4, 8)).difference(merge(isla, A.cut(edge(A, -1), 0, 90, 132)))
# The planted corner west of the crossing is cut back further than a plain curve. One photo shows its yellow kerb.
esquina = Polygon([OESTE.at(*p)[0] for p in ((6, 6.5), (13.4, 6.5), (13.4, 7.1), (12.2, 7.2), (11.1, 7.6), (10.1, 8.4), (9.1, 9.3), (7.9, 10.2), (7.1, 11.3), (6.76, 12.4), (6, 12.4))])
road = merge(road.difference(isla), curves, bahia, esquina).intersection(free)
road = merge(*[g for g in polygons(road) if g.area > 3])


def steps(*pairs):
    """Depth of the paving: constant stretches, each (last station, offset)."""
    return lambda s: next((v for end, v in pairs if s < end), pairs[-1][1])


BACK = {(A, 1): steps((101, 15.6), (133, 9), (174, 10.6), (216, 12.3), (236, 14), (338, 12.8), (402, 8.4), (999, 9.7)),
        (A, -1): steps((125, 14), (223, 14), (260, 11.3), (321, 15.4), (334, 23), (347, 15), (404, 15), (999, 14.5)),
        (N, 1): steps((45, 11.6), (113, 9.3), (999, 14.9)), (N, -1): steps((72, 15.8), (88, 12.6), (113, 11), (999, 9.7)),
        (C, 1): steps((62, 11), (130, 9.8), (207, 9), (257, 10.8), (999, 9)),
        (C, -1): steps((63, 6.7), (98, 10.7), (165, 12.4), (240, 11.2), (999, 8.7))}
SPAN = {C: (0, SEAM_C+.4), A: (22.5, 505), N: (0, 169.6)}


def band(c, k, lo=0, hi=None, s0=0, s1=999):
    """Strip of the paving behind kerb k between lo and hi metres."""
    a, b = max(s0, SPAN[c][0]), min(s1, SPAN[c][1])
    return c.cut(off(c, k, lo), off(c, k, hi) if hi is not None else lambda s: k*BACK[c, k](s), a, b, 1)


returns = [c.cut(-right, left, 0, reach) for k, (c, half, reach, left, right, _) in SIDES.items() if k not in KERBS]
returns += [OESTE.cut(-5.6, 8.3, 0, 10), OESTE.cut(-4.7, 8.3, 10, 22), esquina.buffer(1.3, 4).intersection(OESTE.cut(6, 14, 6, 14)), ESTE.cut(-8.4, 6.2, 0, 12.7), ESTE.cut(lambda s: KERBS['52E'][0](s)-.9, 6.2, 12.7, 20, .8)]
walk = merge(*[band(*key, -1.2) for key in BACK], *returns).intersection(free).difference(road)
walk = merge(*[g for g in polygons(walk.buffer(-.35, join_style='mitre').buffer(.35, join_style='mitre')) if g.area > 2 and g.distance(road) < .05])
walk = walk.difference(merge(road, walls, TAKEN))

CROSSINGS = [(C, 24, -1.9, 2.3, 3.2), (A, 330.5, -7.2, 7.2, 3), (A, 352.5, -7.3, 6.4, 3),
             (SIDES['47E'][0], 13.6, -3.5, 3.5, 3), (SIDES['NO'][0], 8.9, -4.5, 4.5, 2.6), (OESTE, 9.1, -3.8, 5.5, 2.6),
             (ESTE, 9.1, -5.6, 4.93, 2.6)]
DEEP = .9
# Driveways: axis, side, first and last station, depth and colour of the apron behind the dropped kerb.
DRIVES = [(A, -1, 22.5, 28.4, 7, ('Ground', 'a09a8e', 'broom')), (C, -1, 62.6, 75.4, 9, ('Ground', 'aaa498', 'broom')), (C, 1, 85, 97.5, 9, ('Ground', '918c83', 'broom')),
          (C, -1, 199.5, 212, 9, ('Ground', '8f8a81', 'slab')), (C, -1, 228.5, 233.5, 9, APRON), (C, 1, 258.5, 263.5, 7, ('Ground', 'a39c90', 'paver')),
          (A, 1, 64.5, 72, 10, ('Ground', 'b0a99c', 'broom')), 
          (A, -1, 395.5, 406.5, 7, ('Ground', '8f8a81', 'broom')), (A, 1, 402, 419.5, 5, ('Ground', '4a4c50', 'plain')), (A, -1, 431.5, 440, 6, APRON),
          (N, 1, 19, 41, 8, ('Ground', '98928a', 'slab')), (N, -1, 138.5, 145, 7, ('Ground', '6c6966', 'paver'))]
ramps = []
for c, s, v0, v1, width in CROSSINGS:
    for v, k in ((v0, -1), (v1, 1)) if c is not C else ():
        if (c, k) in ((OESTE, 1), (ESTE, -1)):                                  # full kerb round the two planted corners
            continue
        shape = c.cut(v, v+k*DEEP, s-.9, s+.9).intersection(walk)
        if shape.area > 1:
            ramps.append((c, (lambda s, v=v: v), k, shape, APRON))
for c, k, s0, s1, _, color in DRIVES:
    shape = band(c, k, -.3, DEEP, s0, s1).intersection(walk)
    if shape.area > 1:
        ramps.append((c, edge(c, k), k, shape, color))
# Forecourts of Calle 52 that reach the roadway without a raised sidewalk.
rebajes = [(OESTE, KERBS['52O'][0], -1, OESTE.cut(-4.7, -3.8, 10, 22).intersection(walk), ('Ground', '9c968a', 'broom')),
           (ESTE, KERBS['52E'][0], -1, ESTE.cut(lambda s: KERBS['52E'][0](s)-DEEP, KERBS['52E'][0], 12.7, 20, .8).intersection(walk), ('Ground', 'b3917c', 'paver')),
           (ESTE, KERBS['52E'][1], 1, ESTE.cut(KERBS['52E'][1], lambda s: KERBS['52E'][1](s)+DEEP, 16.4, 20, .8).intersection(walk), ('Ground', '9c968a', 'broom'))]
ramps += rebajes
junta = merge(OESTE.cut(-4.8, -3.6, 21.8, 22.5), ESTE.cut(-5.5, -4.3, 19.8, 20.5), ESTE.cut(4.4, 5.6, 19.8, 20.5))     # their open ends: calledos goes on at the same slope
subida = subida.intersection(walk)
ramp_area = merge(*[r[3] for r in ramps], subida)
entries = merge(*[band(c, k, 0, deep, s0, s1) for c, k, s0, s1, deep, _ in DRIVES])
clear = Clear(merge(walls.buffer(.1), road, entries, ramp_area.buffer(.2), *[c.cut(v0-3, v1+3, s-w/2, s+w/2) for c, s, v0, v1, w in CROSSINGS if c is not C]))


# Floor builder ------------------------------------------------------------------------------
def noise(i, j, salt=0):
    n = sin(i*127.1+j*311.7+salt*74.7)*43758.5453
    return n-down(n)


def acera(x, z):
    return ground(x, z)+WALK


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


OUTER = [(c, half, reach, *([f(reach) for f in KERBS[k]] if k in KERBS else (-half, half))) for k, (c, half, reach, *_) in SIDES.items() if k != '48']


def finish(x, z):
    """Roadway. It sinks to the neighbouring ribbon at its outer ends."""
    sink = 0
    for c, half, reach, lo, hi in OUTER:
        p = c.at(reach)[0]
        if abs(p[0]-x)+abs(p[1]-z) < 14:
            s, v = c.sv(x, z)
            if lo-.5 < v < hi+.5:
                sink = max(sink, (ROAD-.325-.03*half-.006)*smooth((s-reach+4)/4))
    return ground(x, z)+ROAD-sink

scene.road_y, scene.walk_y = finish, acera
fine = merge(*[c.cut(min(-6, lo-1), max(6, hi+1), r-4.5, r) for c, _, r, lo, hi in OUTER])

# Roadway ----------------------------------------------------------------------------------------
calle, marks = scene.part('Suelo', 'Near Calzada'), scene.part('Suelo', 'Near Pintura vial')
left = road
on47, onA, onN = C.cut(-9, 9, 5, 275), A.cut(-16, 16, 0), N.cut(-9, 9, 0)
on47 = on47.difference(A.cut(edge(A, -1), edge(A, 1)))
pale = merge(A.cut(-12, 12, 342, 345.4), A.cut(-12, 12, 348.6, 350.2), A.cut(2.2, 7.6, 224, 233), A.cut(5.1, 8, 245, 331), A.cut(-11, -6.1, 397, 431))
spots = merge(*[blob(A, *p) for p in ((60, 3.9, 1.6, .5), (88, 6.1, 2, .45), (153, 6.3, 2.2, .5), (172, 6.2, 1.5, .5), (203, 6.3, 1.9, .5), (118, -4.1, 1.5, .5),
                                      (239, 3.9, 1.8, .6), (262, 6.1, 1.7, .5), (281, 6.3, 2.2, .5), (304, 6.2, 1.8, .5), (322, 1.2, 2.6, .5),
                                      (366, 2.1, 1.9, .5), (424, 1.2, 2, .6), (456, -5.4, 2.2, .5))])
mended = merge(A.cut(-5, -1.2, 128, 133), A.cut(2.6, 5.8, 186, 191.5), A.cut(-3.9, -1.2, 297, 300.2), A.cut(-1, 2.2, 362, 367), A.cut(.6, 5.4, 403, 425))
wet = merge(C.cut(-6, lambda s: drain(s)-.13, 30, 60), C.cut(lambda s: drain(s)-3, lambda s: drain(s)-.13, 105, 131))
worn = merge(blob(C, 121, .3, 2.6, .7), blob(C, 146, -4.3, 2, .9), blob(C, 158, -4, 2.6, 1.1), blob(C, 183, -4.2, 2.4, .8), blob(C, 168.5, -3.6, 1.2, .8), blob(C, 90, .2, 2.1, .5))
grids = merge(C.cut(-5.35, -2.75, 243.6, 246.1), C.cut(-5.35, -2.75, 246.9, 249.4))
pad, grille = N.cut(.75, 2.75, 128, 130.2), N.cut(1.1, 2.4, 128.35, 129.85)
ZONES = [(('Ground', 'a29c90', 'slab'), bahia, A), (GRATE, merge(grids, grille), N), (('Ground', 'a7a196', 'broom'), pad, N), (('Ground', '7c7a73', 'asphalt'), merge(N.cut(1.9, 3.4, 78, 81.5), N.cut(-4.5, -3.1, 150, 157)), N),
         (PATCH, merge(N.cut(-1.2, 1.4, 52, 57), N.cut(-4.5, -1.5, 92, 95), N.cut(-1.5, 4.6, 112, 113.2)), N),
         (GRATE, C.cut(lambda s: drain(s)-.13, lambda s: drain(s)+.11, 28.5, 275, 2), C),
         (('Ground', '5b5853', 'slab'), worn, C), (DAMP, wet.intersection(on47), C), (LANE, C.cut(drain, 3, 5, 275).intersection(on47), C), (BAY, on47, C),
         (('Ground', '736c62', 'asphalt'), spots, A), (('Ground', '6c675f', 'asphalt'), mended, A), (('Ground', 'a59f93', 'broom'), pale, A)]
for name in ('47E', '48', 'S1', 'S2', '51', '52O', '52E', 'NO'):
    c, half, reach, *_, color = SIDES[name]
    near_main = merge(A.cut(edge(A, -1), edge(A, 1)), N.cut(edge(N, -1), edge(N, 1)))
    ZONES.append((color, c.cut(-half-5, half+5, 0, reach+2).difference(near_main), c))
ZONES.append((ASPHALT, N.cut(-16, 16, 0), N))
# The old slabs of Aquilino differ in tone from one to the next.
tones = [[], [], []]
for i in range(ceil(A.length/4.5)):
    for j, (lo, hi) in enumerate(((-16, -4), (-4, -.7), (-.7, 2.6), (2.6, 16))):
        tones[down(noise(i, j, 7)*3)].append(A.cut(lambda s, d=lo: MID(s)+.7+d, lambda s, d=hi: MID(s)+.7+d, i*4.5, i*4.5+4.5))
ZONES += [(color, merge(*cells), A) for color, cells in zip(SLABS, tones)]
for color, shape, c in ZONES+[(ASPHALT, scene.frame.buffer(9), N)]:
    lay(calle, color, left.intersection(shape), c, finish, .5 if c is A and color[2] == 'asphalt' else 1, fine=fine)
    left = left.difference(shape)

# Joints of the poured slabs.
def paint(color, shape, c, lift=.024):
    lay(marks, color, shape.intersection(road), c, finish, offset=lift, fine=fine)



def band_line(c, v, s0, s1, width=.11, color=WHITE, lift=.024):
    lo, hi = (lambda s: v(s)-width/2, lambda s: v(s)+width/2) if callable(v) else (v-width/2, v+width/2)
    paint(color, c.cut(lo, hi, s0, s1), c, lift)


paved_A = A.cut(edge(A, -1), edge(A, 1), 22)
joints = merge(*[A.cut(lambda s: MID(s)+k-.022, lambda s: MID(s)+k+.022, 22) for k in (-3.3, .55, 3.3)],
               *[A.cut(-16, 16, 4.5*i-.022, 4.5*i+.022) for i in range(5, ceil(A.length/4.5))])
paint(JOINT, joints.intersection(paved_A).difference(merge(pale, spots)), A, .012)
crack = [N.at(s, -.25+.22*noise(down(s), 3)+.1*sin(s))[0] for s in range(118, 166, 2)]
paint(('Ground', '2f2f2f', 'plain'), LineString(crack).buffer(.03), N, .012)

# Paint. Yellow double line, worn lane dashes, parking and edge lines, zebras and arrows.
for a, b in ((22, 326.5), (356, 501)):
    for k in (-.14, .14):
        band_line(A, (lambda s, k=k: MID(s)+k), a, b, .12, GOLD)
for k in (-3.2, 3.2):
    s = 33
    while s < 498:
        if not 322 < s+1.5 < 358:
            band_line(A, (lambda s, k=k: MID(s)+k), s, s+3, .11, WHITE if noise(s, k) < .5 else WORN)
        s += 8
for a, b, v in ((36, 62, 5.3), (74, 96, 5.3), (145, 213, 5.35), (238, 324, 5.3), (440, 486, 3.6)):
    band_line(A, v, a, b, .1, WORN)
for a, b in ((36, 100), (124, 220), (226, 255), (266, 324)):
    band_line(A, lambda s: EDGE[A, -1](s)+.4, a, b, .1, WORN)
# Stop lines
for c, s, v0, v1 in ((A, 333.4, -7, -.9), (A, 355.2, 0, 5.8), (SIDES['47E'][0], 16.2, -3.3, 3.3)):
    paint(WHITE, c.cut(v0, v1, s-.2, s+.2), c)
for v in (-4.1, 4.1):
    band_line(N, v, 6, 110, .1)
for v in (-1.35, 1.35):
    for i in range(13):
        band_line(N, v, 8+8*i, 11+8*i, .11, WHITE if noise(i, v) < .6 else WORN)
for s in (122, 127, 139, 146, 152, 161):                                        # worn remains in the last block
    band_line(N, -.9, s, s+1.3, .09, WORN)
# White edge lines of Calle 52, round both corners of its eastern arm.
inner = merge(road, ESTE.cut(*KERBS['52E'], 19.9, 26))
for zone in (ESTE.cut(3, 11, 3.5, 20), ESTE.cut(-11.5, -5.5, 3.5, 11.2)):
    paint(WHITE, inner.buffer(-.4, 4).simplify(.03).difference(inner.buffer(-.52, 4).simplify(.03)).intersection(zone), ESTE)
for c, s, v0, v1, width in CROSSINGS:
    n = down((v1-v0-.4)/.95)
    for i in range(n):
        v = (v0+v1)/2+(i-(n-1)/2)*.95
        paint(WHITE if noise(i, s) < .6 else WORN, c.cut(v-.24, v+.24, s-width/2, s+width/2), c)
for c, s, v, size, color in ((C, 105, .1, 1.6, WORN), (C, 125, -.1, 1.6, WORN), (C, 215, -.3, 1.6, WORN), (N, 134, -2.9, 3.4, WHITE), (N, 20, -2.8, 3, WORN), (N, 20, 0, 3, WORN)):
    p, a = c.at(s, v)
    pts = [(0, -.07), (size*.55, -.07), (size*.55, -.3), (size, 0), (size*.55, .3), (size*.55, .07), (0, .07)]
    paint(color, Polygon([shift(p, a, u, w) for u, w in pts]), c)

# Planted ground ---------------------------------------------------------------------------------------
kerb_ring = walk.intersection(merge(road, avenues).buffer(.16)).difference(ramp_area)
paved = walk.difference(merge(kerb_ring, ramp_area))
plantable = paved.difference(merge(entries.buffer(.3), *[c.cut(v0-4, v1+4, s-w/2, s+w/2) for c, s, v0, v1, w in CROSSINGS])).buffer(-.02)
# Grass strips: axis, side, stations, near and far edge behind the kerb.
VERGES = [(A, 1, 74, 94, .16, 1.5), (A, 1, 74, 94, 3.2, 7.6), (A, 1, 144, 184, .16, 1.5), (A, 1, 186, 206, .16, 1.2), (A, 1, 242, 292, .16, 1.15), (A, 1, 301, 329, .16, 1.15),
          (A, 1, 358, 394, .16, 1.5), (A, 1, 446, 470, .16, 1.3), (A, 1, 477, 488, .16, 1.3), (A, 1, 36, 60, .16, 1.3),
          (A, -1, 28.8, 99, .16, 1.55), (A, -1, 124, 206, .16, 1.75), (A, -1, 445, 491, .16, 1.6), (A, -1, 324.5, 333, 2.6, 11),
          (N, 1, 45, 111, .16, 1.35), (N, 1, 127, 165, .16, .8), (N, -1, 12, 42, 2.5, 9), (N, -1, 8.4, 11.9, 8.2, 10.9), (N, -1, 88, 111, .16, 2.2)]
verges = merge(*[band(c, k, a, b, s0, s1).buffer(-.25).buffer(.25) for c, k, s0, s1, a, b in VERGES]).intersection(plantable)
# Kerbed beds: axis, side, stations, edges behind the kerb, rim colour.
BEDS = [(A, -1, s, s+5.4, .55, 1.9, STONES[2]) for s in (245.8, 265.5, 276, 287, 298, 309)]
BEDS += [(A, -1, 360, 372, .5, 2.4, YELLOW), (A, -1, 375, 393, .5, 2.1, YELLOW), (A, -1, 409, 429.5, .5, 2.9, YELLOW)]
beds = []
for c, k, s0, s1, a, b, rim in BEDS:
    shape = band(c, k, a, b, s0, s1)
    shape = shape.buffer(-.5).buffer(.5).intersection(plantable)
    if shape.area > 1:
        beds.append((c, k, s0, s1, a, b, rim, shape))
# Tree squares of Calle 47 with a pale edging: station, offset, half length, half width.
PITS = [(67.8, 3.5, 1, .8), (75, 3.5, 1, .8), (82, 3.4, .9, .7), (130.2, 2.9, .8, .6), (133.4, 4.6, 2.2, 1.5), (139.4, 4.6, 2.4, 1.5), (146.4, 4.6, 2.2, 1.5),
        (174.6, 3.4, 1, .9), (193.4, 5.6, 1.5, 1.3), (248.6, 3.7, .9, .7), (252.6, 3.7, .9, .7), (256.3, 3.7, .7, .7),
        (165, -9, .9, .7), (173, -9, .9, .7), (181, -8.8, .9, .7)]
pits = [(s, v, C.cut(v-b, v+b, s-a, s+a)) for s, v, a, b in PITS]
pits = [(s, v, shape) for s, v, shape in pits if paved.buffer(.02).contains(shape) or print('pit off the walk', s, v)]
cesped = isla.intersection(A.cut(-8.4, -7, 100, 122)).intersection(plantable)                # lawn of the island
# Lawns of two corners of Calle 52, and the grass strip on the left of its eastern arm.
grama = merge(OESTE.cut(6.7, 13, 6, 22), ESTE.cut(-8.4, -6.9, 9, 12.2), ESTE.cut(4.5, 5.7, 10.6, 16).buffer(-.3).buffer(.3)).intersection(paved)
holes = merge(verges, grama, cesped, *[b[-1] for b in beds], *[p[-1] for p in pits])

# Kerbs ---------------------------------------------------------------------------------------------
bordes = scene.part('Suelo', 'Near Bordillos')
kerb_line = walk.boundary.intersection(merge(road, avenues).buffer(.02)).difference(ramp_area.buffer(.01))
YELLOWS = [(C, 1, 60, 84.6), (C, 1, 98, 134), (C, 1, 141, 234.5), (C, 1, 246.5, 258), (C, 1, 264, 273), (C, -1, 5, 29), (C, -1, 75.6, 78), (C, -1, 175, 178.4), (C, -1, 193.5, 197),
           (A, -1, 28.4, 56), (A, -1, 99, 122), (A, -1, 246, 336), (A, -1, 346, 432), (A, 1, 214, 219), (A, 1, 229, 240), (A, 1, 346, 400), (A, 1, 454, 470),
           (N, -1, 44, 86), (N, -1, 124, 138), (N, -1, 145.5, 163), (N, 1, 41.5, 44)]
zones = [(YELLOW, merge(c.cut(off(c, k, -1.5), off(c, k, 1.5), a, b, 1), c.cut(off(c, k, -.6), off(c, k, 7), a, b).intersection(curves.buffer(.4)))) for c, k, a, b in YELLOWS]
zones.insert(0, (YELLOW, A.cut(-13, -6.3, 97, 124)))                                       # both kerbs of the lane
for c in (A, C, N):
    s = 0
    while s < c.length:
        size = rng.uniform(4, 11)
        for k in (-1, 1):
            zones.append((rng.choice(STONES), c.cut(0, 17*k, s, s+size)))
        s += size
zones.append((STONES[0], scene.frame.buffer(9)))
zones[:0] = [(YELLOW, OESTE.cut(6.5, 16, 2, 11.2)), (YELLOW, ESTE.cut(-12, -6.4, 2, 12.7)), (YELLOW, ESTE.cut(4.2, 12, 5, 16.4))]   # yellow kerbs of the corners of Calle 52
left, line = kerb_ring, kerb_line
for color, zone in zones:
    lay(bordes, color, left.intersection(zone), A)
    riser(bordes, color, line.intersection(zone), lambda x, z: finish(x, z)-.05, acera, 3)
    left, line = left.difference(zone), line.difference(zone)
for c, v, k, shape, color in ramps:
    def slope(x, z, c=c, v=v, k=k):
        s, w = c.sv(x, z)
        t = min(1, max(0, (w-v(s))*k/DEEP))
        return (finish(x, z)+.02)*(1-t)+acera(x, z)*t
    lay(bordes, color, shape, c, slope)
    foot = shape.boundary.intersection(road.buffer(.02))
    riser(bordes, color, foot, lambda x, z: finish(x, z)-.03, slope, 3)
    riser(bordes, STONES[1], shape.boundary.difference(merge(merge(foot, TAKEN).buffer(.02), junta)), lambda x, z: slope(x, z)-.01, acera, 1)



def rise(x, z):
    t = min(1, max(0, (A.sv(x, z)[0]-122.1)/1.2))
    return (finish(x, z)+.02)*(1-t)+acera(x, z)*t


lay(bordes, ('Ground', 'a29c90', 'slab'), subida, A, rise)
foot = subida.boundary.intersection(road.buffer(.02))
riser(bordes, STONES[1], foot, lambda x, z: finish(x, z)-.03, rise, 1)
riser(bordes, STONES[1], subida.boundary.difference(foot.buffer(.02)), lambda x, z: rise(x, z)-.01, acera, 1)

# Sidewalk floors --------------------------------------------------------------------------------------
aceras, sueltos = scene.part('Suelo', 'Near Aceras'), scene.part('Suelo', 'Near Tierra y césped')


def floor(code, kind='broom'):
    return 'Ground', code, kind


left = paved.difference(holes)
for c, k, s0, s1, deep, color in DRIVES:
    shape = band(c, k, 0, deep, s0, s1)
    lay(aceras, color, left.intersection(shape), c)
    left = left.difference(shape)
# Checkered strip in front of the glass bank hall.
part_ = left.intersection(band(A, -1, 0, None, 263, 322))
for i in range(44):
    for j in range(7):
        cell = A.cut(-15.5+1.2*j, -14.3+1.2*j, 263+1.35*i, 264.35+1.35*i).intersection(part_)
        if cell.area > .01:
            lay(aceras, floor('b9b4a9', 'plain') if (i+j) % 2 else floor('77766f', 'plain'), cell, A)
left = left.difference(band(A, -1, 0, None, 263, 322))
# Single light tiles in the dark paving of the last block.
tiles = merge(*[N.cut(v-.45, v+.45, s-.45, s+.45) for s, v in ((127, -7.6), (131.5, -6.4), (136, -7.7), (150, -6.3), (154.5, -7.6), (158, -6.5), (163, -7.5))]).intersection(left)
lay(aceras, floor('a7a49c', 'plain'), tiles, N)
left = left.difference(tiles)
# Concrete planks of Calle 47: about 0.28 m along the street and 0.6 m across it, measured in two photos.
FLOORS = [(A, 100, 121, -9.85, -8.3, floor('aaa59c', 'block'), 1), (C, 0, 60, 0, 15, floor('6f6b66', 'paver'), .7), (C, 60, 85, 0, 15, floor('67645f', 'paver'), .7), (C, 97, 160, 0, 15, floor('77726a', 'block'), 1),
          (C, 160, 207, 0, 15, floor('7b766e', 'paver'), .7), (C, 207, 258, 0, 15, floor('8c857b', 'paver'), .7), (C, 258, 274, 0, 15, floor('99968f', 'paver'), .6),
          (C, 7, 29, -9, 0, floor('65635f', 'broom'), 1), (C, 29, 62, -9, 0, floor('7d7a74', 'broom'), 1), (C, 76, 258, -15, 0, floor('958f84', 'broom'), 1), (C, 258, 274, -12, 0, floor('99968f', 'paver'), .6),
          (A, 22, 37, 4, 18, floor('9c7d6e', 'block'), 1), (A, 37, 109, 4, 18, floor('a59f93'), 1), (A, 130, 216, 4, 18, floor('a09a8f'), 1), (A, 216, 338, 4, 18, floor('989287'), 1),
          (A, 342, 402, 4, 12, floor('a29c91'), 1), (A, 402, 506, 4, 12, floor('9b968c', 'paver'), .6),
          (A, 22, 124, -18, -4, floor('9c978d'), 1), (A, 124, 223, -18, -4, floor('9a9489'), 1), (A, 223, 264, -18, -4, floor('928d84'), .8), (A, 346, 506, -20, -4, floor('9e988d'), 1),
          (N, 0, 46, 4, 15, floor('9d978c'), 1), (N, 46, 114, 4, 15, floor('a19b8f'), 1), (N, 114, 170, 4, 16, floor('aaa59a'), .8),
          (N, 0, 44, -17, -4, floor('9a958a'), 1), (N, 44, 87, -17, -4, floor('8b5849', 'block'), 1), (N, 87, 114, -17, -4, floor('8d877d'), 1), (N, 114, 170, -17, -4, floor('625f5d', 'paver'), .8)]
for c, s0, s1, v0, v1, color, scale in FLOORS:
    zone = c.cut(v0, v1, s0, s1)
    lay(aceras, color, left.intersection(zone), c, scale=scale, across=scale == .7)
    left = left.difference(zone)
lay(aceras, floor('a09a8f'), left, A)

for shape, kind, rim in [(verges, LAWN, STONES[1]), (grama, LAWN, STONES[1]), (cesped, LAWN, STONES[1])]+[(p[-1].buffer(-.1, join_style='mitre'), LAWN if noise(p[0], 1) < .5 else SOIL, floor('b1ab9f', 'plain')) for p in pits]:
    lay(sueltos, kind, shape, A, low)
    riser(sueltos, rim, shape.boundary, lambda x, z: low(x, z)-.01, acera, 3)
for s, v, shape in pits:
    lay(sueltos, floor('b1ab9f', 'plain'), shape.difference(shape.buffer(-.1, join_style='mitre')), C)
bare = merge(*[blob(c, s, v, n, w) for c, s, v, n, w in ((A, 47, -7.9, 1.6, .4), (A, 66, -8, 1.2, .4), (A, 139, -8.2, 2.1, .5), (A, 152, -8.1, 1.4, .4), (A, 176, -8.2, 2.2, .5), (A, 198, -8.1, 1.6, .5),
                                                         (A, 149, 8.2, 1.3, .4), (A, 167, 8.2, 1.6, .4), (A, 260, 7.9, 1.4, .35), (A, 312, 7.8, 1.6, .35), (A, 460, 6.9, 1.4, .4),
                                                         (N, 58, 5.5, 1.8, .4), (N, 71, 5.4, 1.3, .4), (N, 83, 5.5, 1.5, .4), (N, 101, 5.4, 2, .4), (N, 97, -5.9, 3, .7), (N, 104, -5.8, 2, .7))]).intersection(verges)
lay(sueltos, SOIL, bare, A, low, offset=.014)
verdor = scene.part('Vegetación', 'Near Césped y cubresuelos')
flora.tufts(scene, verdor, verges.difference(merge(bare, onN)).buffer(-.15), low, .32, .12)
flora.tufts(scene, verdor, verges.intersection(onN).buffer(-.1), low, .5, .24)


def bed_top(x, z):
    return acera(x, z)+.13


for c, k, s0, s1, a, b, rim, shape in beds:
    inner = shape.buffer(-.14)
    lay(sueltos, rim, shape.difference(inner), c, bed_top)
    lay(sueltos, SOIL, inner, c, lambda x, z: bed_top(x, z)-.05)
    riser(sueltos, rim, shape.boundary, lambda x, z: acera(x, z)-.02, bed_top, 2)
    riser(sueltos, rim, inner.boundary, lambda x, z: bed_top(x, z)-.06, bed_top, 2)

petals = [C.at(174.6+rng.gauss(2, 4.5), 1.9+abs(rng.gauss(0, 1.9)))[0] for _ in range(110)]
for x, z in petals:
    if paved.contains(Point(x, z)):
        t, n = rng.uniform(0, tau), rng.uniform(.03, .06)
        sueltos.face(('Ground', 'd8b02a', 'plain'), *[(x+n*cos(t+tau*i/3), z+n*sin(t+tau*i/3), acera(x, z)+.016) for i in range(3)])

# Bank down to the lots behind the open edges, and skirts.
plate = merge(walk, road)
ends = merge(*[c.cut(lo-.4, hi+.4, r, r+3) for c, _, r, lo, hi in OUTER], OESTE.cut(-7, 10, 22, 25), ESTE.cut(-7.5, 8, 20, 23))      # the scene calledos goes on there
bank = plate.buffer(1.4, join_style='mitre').difference(merge(plate, walls, avenues, TAKEN, ends, avenues.buffer(1.6))).intersection(scene.frame.buffer(6))
bank = merge(*[g for g in polygons(bank) if g.area > .15])
taludes = scene.part('Suelo', 'Near Taludes')
lay(taludes, ('Ground', '74804f', 'grass'), bank, A, lambda x, z: ground(x, z)-.06+(WALK+.04)*max(0, 1-plate.distance(Point(x, z))/1.4))
rim = plate.boundary.difference(merge(bank, avenues, TAKEN.buffer(.03)).buffer(.05))
# Split at the kerbs: one piece from sidewalk to sidewalk would stand above the road between them.
across = road.buffer(.03)
riser(taludes, STONES[1], rim.intersection(across), lambda x, z: ground(x, z)-.1, lambda x, z: finish(x, z)-.01, 2)
riser(taludes, STONES[1], rim.difference(merge(across, junta)), lambda x, z: ground(x, z)-.1, lambda x, z: acera(x, z)-.01, 5)

# Plain underlay for the middle and far levels.
for name, size, drop in (('Mid Base', 10, .07), ('Base lejana', 15, .22)):
    under, plain = scene.part('Suelo', name), merge(N.cut(-9, 9, 0), *[SIDES[k][0].cut(-9, 9, 6) for k in ('51', '52O', '52E', 'NO')])
    dark, slopes = merge(N.cut(-17, -4.5, 114), C.cut(0, 11, 0, 210)), merge(*[r[3] for r in rebajes])

    def height(x, z, drop=drop):
        return max(ground(x, z)+.06, finish(x, z)-drop)

    for code, shape, level in (('4e4e4d', road.intersection(plain), height), ('857f76', road.difference(plain), height), ('9c968b', slopes, height),
                               ('7a756d', walk.intersection(dark).difference(merge(verges, slopes)), lambda x, z: acera(x, z)-drop),
                               ('9c968b', walk.difference(merge(dark, verges, slopes, grama)), lambda x, z: acera(x, z)-drop),
                               ('65803f', merge(verges, grama).simplify(.1), lambda x, z: acera(x, z)-drop)):
        scene.sheet(under, ('Ground', code, 'plain'), merge(*[g for g in polygons(shape.simplify(.06)) if g.area > (.5 if size == 10 else 3)]), level, size=size)

# Trees ------------------------------------------------------------------------------------------------
Q = kit.Local


def spot(c, s, v):
    """Place beside an axis. The local +v axis looks at the roadway."""
    (x, z), a = c.at(s, v)
    return x, z, acera(x, z), (a if v < (MID(s) if c is A else 0) else (-a[0], -a[1]))


follaje, copas = scene.part('Vegetación', 'Near Follaje'), scene.part('Vegetación', 'Mid Troncos y copas')


def tree(kind, c, s, v, **options):
    x, z, h, _ = spot(c, s, v)
    if walls.distance(Point(x, z)) < .25 or road.contains(Point(x, z)):
        print('tree in the way', s, v)
        return
    if not walk.contains(Point(x, z)):
        h = ground(x, z)
    kind(scene, follaje, copas, x, z, h-.03, **options)
    clear.add(x, z, .45)
    scene.counts[kind.__name__] += 1


for s, v, tall, wide in ((67.8, 3.5, 5.6, 2.3), (75, 3.5, 6, 2.5), (82, 3.4, 4.6, 1.8), (130.2, 2.9, 3.6, 1.4), (248.6, 3.7, 4.2, 1.6), (252.6, 3.7, 4.6, 1.7), (256.3, 3.7, 3.8, 1.4)):
    tree(flora.feathery_tree, C, s, v, height=tall, spread=wide)
for s, v, tall, wide in ((17, 6.6, 8.5, 4.2), (33, 6.4, 8, 3.8), (51, 6.5, 8.4, 4)):
    tree(flora.broad_tree, C, s, v, height=tall, spread=wide)
for s in (133.4, 139.4, 146.4):
    tree(flora.broad_tree, C, s, 4.5, height=10.5, spread=3.9, painted=True)
tree(flora.broad_tree, C, 193.4, 5.6, height=10, spread=4.2)
for s, v in ((165, -9), (173, -9), (181, -8.8)):
    tree(flora.feathery_tree, C, s, v, height=6.6, spread=3)
green_tones, flora.BROAD = flora.BROAD, ('a8811a', 'c99a1c', 'dcb024', 'e8c233', 'f0d050')
tree(flora.broad_tree, C, 174.6, 3.4, height=7.4, spread=2.6)                # flowering guayacán
flora.BROAD = green_tones
for s in (139, 147, 155, 163, 171, 179, 190, 198, 205.5):
    tree(flora.round_tree, A, s, 8.45, height=rng.uniform(3.3, 4), spread=rng.uniform(1.25, 1.6))
for s in (361, 370, 379, 388):
    tree(flora.round_tree, A, s, EDGE[A, 1](s)+.85, height=rng.uniform(2.5, 2.8), spread=1.05)
for s in (41, 59.5, 77.5):
    tree(flora.round_tree, A, s, -8.1, height=rng.uniform(3.2, 3.7), spread=1.3)
for s, v, tall in ((75.5, 12.4, 4.6), (79.5, 13.1, 5.2), (84, 12.6, 4.4), (88.5, 11.2, 4.9)):
    tree(flora.palm, A, s, v, height=tall, reach=2)
for s in (131, 144, 158, 171, 184, 197):
    tree(flora.feathery_tree, A, s, -12.8+rng.uniform(-.5, .5), height=rng.uniform(7.5, 9.5), spread=rng.uniform(3.8, 4.8))


def foxtail(scene, near, core, x, z, h, height=5, reach=2.3):
    """Foxtail palm: thick plumes that rise, arch over and hang far down. Trunk and draws are those of flora.palm."""
    keep, tronco = len(near.faces), len(core.faces)
    flora.palm(scene, near, core, x, z, h, height=height, reach=reach)
    lean = max((q for f in core.faces[tronco:] for q in f[1]), key=lambda q: q[2])
    del near.faces[keep:]
    own, top = Random(round(x*10)+round(z*10)), (lean[0], lean[1], h+height-.1)
    for i in range(16):
        t = i/15
        young = i < 2
        a, rise = i*flora.GOLDEN+own.uniform(-.2, .2), 1.45 if young else 1.25-.95*t
        size, curl = (1.9 if young else own.uniform(4.1, 4.8))/7, .12 if young else own.uniform(.4, .5)
        tone = own.choice(flora.FRONDS)
        side, q, ribs, along = (-sin(a), cos(a), 0), top, [], 0
        for half in (.05, .27, .38, .42, .42, .38, .28, .06):
            d = flora.heading(a, rise)
            ribs.append((q, flora.heading(a, rise+pi/2), half, along))
            q, along, rise = flora.add(q, (d, size)), along+size, max(-1.42, rise-curl)
        for (p0, n0, w0, s0), (p1, n1, w1, s1) in zip(ribs, ribs[1:]):
            for turn in (-.75, -.1, .75, pi-.75, pi+.1, pi+.75):
                e0, e1 = (flora.add(p, (side, w*cos(turn)), (n, w*sin(turn))) for p, n, w in ((p0, n0, w0), (p1, n1, w1)))
                near.face(('Foliage', tone, 'palm'), p0, p1, e1, e0, uv=[(s0, 0), (s1, 0), (s1, w1), (s0, w0)])


for s in (248.6, 268.2, 278.8, 289.8, 300.8, 311.8):
    tree(foxtail, A, s, EDGE[A, -1](s)-1.2, height=rng.uniform(4.2, 5.2), reach=2.3)
for s, tall in ((304, 4.6), (309.5, 5.2), (316, 4.4), (322.5, 5)):
    tree(flora.palm, A, s, 11.64, height=tall, fronds=10, reach=1.9)
x, z, h, _ = spot(N, 87.5, -7.6)
antes, state = len(follaje.faces), rng.getstate()
flora.banyan(scene, follaje, copas, copas, x, z, h-.05, height=11, spread=5.2)
follaje.faces[antes:] = [f for f in follaje.faces[antes:] if f[0][2] != 'bark']
# A photo shows the aerial roots grown together along the trunk. They leave the boughs and end in its foot.
after = rng.getstate()
rng.setstate(state)
for i in range(12):
    rng.random()
ramas_ = []
for i in range(5):                                                           # directions of the boughs, as drawn
    ramas_.append(tau*i/5+rng.uniform(-.2, .2))
    for j in range(46):
        rng.random()
rng.setstate(after)
own, pie = Random(61), (x, z, h-.05)
for i in range(24):
    a = ramas_[i % 5]+own.uniform(-.1, .1)
    t, b = own.uniform(.12, .95), a+own.uniform(-.75, .75)
    start = flora.add(pie, (flora.heading(a, 0), .4+(5.2*.3-.4)*t), (flora.UP, 2.7+(11*.45-2.7)*t))
    waist = flora.add(pie, (flora.heading((a+b)/2, 0), .5+.5*t), (flora.UP, 2.1+.5*t))
    knee, foot = (flora.add(pie, (flora.heading(b, 0), d), (flora.UP, y)) for d, y in ((.62+.2*t, 1.1), (1+.3*t, -.15)))
    w = own.uniform(.045, .1)
    flora.limb(follaje, ('Foliage', own.choice(('6b5a47', '77634b', '5d5347')), 'bark'), [start, waist, knee, foot], [w*.8, w, w*1.15, w*1.5], 4)
clear.add(x, z, 1.3)
for s, v, tall in ((95.5, -7.8, 8.5), (103, -8, 7.8)):
    tree(flora.broad_tree, N, s, v, height=tall, spread=3.4)
# Palms in front of the glass building at Calle 52, placed where the sight lines of two photos cross.
for s, v, tall, reach in ((10.1, -14.5, 4, 2.1), (18.6, -12.9, 4, 1.9)):
    tree(flora.palm, N, s, v, height=tall, reach=reach)
state = rng.getstate()                                                       # leaves the plants below as they were
tree(flora.palm, N, 25, -12.9, height=5.2, reach=2.4)
rng.setstate(state)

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


for c, k, s0, s1, a, b, rim, shape in beds:                                    # low hedges and ground cover in the kerbed beds
    if rim is YELLOW:
        hedge(c, off(c, k, (a+b)/2), s0+.9, s1-.9, .08, b-a-.75, .48)
    else:
        flora.groundcover(scene, verdor, shape.buffer(-.22), lambda x, z: bed_top(x, z)-.05, .34)
hedge(C, -5.35, 21.5, 25.5, 0, .7, .55)
low_wall(C, 5.5, 246.4, 257, .62, .16, 'a39a8b'), low_wall(C, 6.9, 246.4, 257, .62, .16, 'a39a8b')
lay(sueltos, SOIL, C.cut(5.58, 6.82, 246.4, 257), C, lambda x, z: acera(x, z)+.5)
for s in (246.45, 256.95):                                                     # end walls of the long planter
    p, q = C.at(s, 5.5)[0], C.at(s, 6.9)[0]
    a = axis(p, q)
    ring = [shift(m, a, 0, k) for m, k in ((p, -.08), (q, -.08), (q, .08), (p, .08))]
    muros.solid(('Concrete', 'a39a8b'), [(*m, acera(*m)-.1) for m in ring], [(*m, acera(*m)+.62) for m in ring], foot=False)
for i in range(13):
    x, z, h, _ = spot(C, 247.1+.78*i, 6.2)
    flora.heliconia(scene, setos, x, z, h+.48, rng.uniform(.9, 1.25))
low_wall(A, 10.9, 244, 292, .5, .2, 'a29c92'), low_wall(A, 12.4, 244, 292, 1.1, .25, '908b83')
low_wall(A, 10.9, 300, 328, .5, .2, 'a29c92'), low_wall(A, 12.4, 300, 328, 1.1, .25, '908b83')
for a, b in ((244, 292), (300, 328)):
    lay(sueltos, SOIL, A.cut(11, 12.28, a, b), A, lambda x, z: acera(x, z)+.38)
    hedge(A, 11.64, a+.4, b-.4, .36, 1, .55)
low_wall(A, 11.2, 188, 212, 1.15, .24, '8d8982')
hedge(A, 10.6, 188.5, 211.5, 0, .7, .6)
low_wall(A, 8.6, 99.5, 106.5, .85, .22, 'd3d0c7')
low_wall(A, -11.6, 38, 81, .75, .24, '8f8c86')
hedge(A, -12.3, 38.5, 80.5, 0, .9, .95)
hedge(A, 10.1, 37, 62, 0, .7, .6)
for s in (146, 149, 152, 158, 161, 166, 169):
    x, z, h, _ = spot(A, s, 9.35)
    flora.shrub(scene, setos, x, z, h, rng.uniform(.5, .7))
hedge(N, -10.4, 12, 41, 0, .8, .8), hedge(N, -9.6, 47, 69, 0, .7, .75)
# Long boundary wall with creepers. The paint on it becomes plain fields.
FIELDS = ('6a6864', '4f5654', '7d4f3d', '3f4143', '77786c', '55606a', '6a6864', '454748', '8a8478')
for i in range(16):
    low_wall(N, 9, 45.5+3.85*i, 49.35+3.85*i, 2.45, .26, FIELDS[down(noise(i, 9)*9)])
hedge(N, 8.98, 46, 106.5, 2.3, .62, .55, loose=True)

# Furniture ------------------------------------------------------------------------------------------
postes, altos = scene.part('Mobiliario', 'Mid Postes de alumbrado'), scene.part('Mobiliario', 'Mid Postes de concreto')
cables, muebles = scene.part('Mobiliario', 'Near Cables'), scene.part('Mobiliario', 'Near Mobiliario')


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
    """Slim white pole with a short arm and a flat head."""
    kit.light_pole(part, x, z, h, a, tall)


def globe_lamp(part, x, z, h, a):
    """Dark post with two square white lanterns."""
    f = Q(part, x, z, h, a)
    f.lathe(BLACK, [(.13, 0), (.13, .25), (.055, .32), (.045, 3.05)], 7)
    f.box(BLACK, -.42, .42, -.025, .025, 2.95, 3, foot=True)
    for u in (-.4, .4):
        f.lathe([BLACK, metal('ecebe2'), metal('ecebe2'), BLACK], [(.05, 3), (.13, 3.08), (.19, 3.4), (.17, 3.46), (.03, 3.54)], 6, u=u)


def utility(part, x, z, h, a, tall=10.5, foot=None):
    kit.utility_pole(part, x, z, h-.05, tall, a)
    f = Q(part, x, z, h, a)
    for w, m in ((7.6, .5), (6.4, .36)):
        f.box(DARK, -.045, .045, -m, m, w, w+.08, foot=True)
    if foot:
        f.lathe(metal(foot), [(.205, 0), (.198, 1.5)], 8, cap=False)


def sign(part, x, z, h, a, color='d8d6ce', foot=None):
    """Blank rectangular plate on a thin post, as the no-parking signs."""
    f = Q(part, x, z, h, a)
    f.lathe(GREY, [(.03, 0), (.03, 2.75)], 5)
    f.box(metal(color), -.035, -.015, -.24, .24, 1.95, 2.7, foot=True)
    f.box(metal(color), .015, .035, -.24, .24, 1.95, 2.7, foot=True)
    for u, n in ((-.037, '-u'), (.037, '+u')):
        f.panel(metal('a9a7a0'), n, u, -.16, .16, 2.28, 2.6)
    if foot:
        f.box(metal(foot), -.16, .16, -.16, .16, 0, .1)


def advert(part, x, z, h, a, color='8b6f63'):
    """Free-standing advertising case with a blank face."""
    f = Q(part, x, z, h, a)
    f.box(DARK, -.1, .1, -.62, .62, 0, 2.45)
    for u, n in ((-.102, '-u'), (.102, '+u')):
        f.panel(cloth(color), n, u, -.5, .5, .55, 2.3)


def green_box(part, x, z, h, a):
    f = Q(part, x, z, h, a)
    f.box(CONC, -.42, .42, -.32, .32, 0, .1)
    f.box(metal('5f7a62'), -.36, .36, -.26, .26, .1, 1.2, top=False)
    f.box(metal('6d8a70'), -.4, .4, -.3, .3, 1.2, 1.26, foot=True)
    f.panel(metal('4f6852'), '+v', .262, -.02, .02, .18, 1.12)


def transfo(part, x, z, h, a):
    """Low pale green transformer with cooling ribs on a dark plinth."""
    f = Q(part, x, z, h, a)
    f.box(CONC, -.85, .85, -.65, .65, -.02, .05)
    f.box(cloth('4a4a47'), -.68, .68, -.48, .48, .05, .32)
    f.box(metal('7fa583'), -.6, .6, -.42, .42, .32, 1.02, top=False)
    f.box(metal('8ab08d'), -.66, .66, -.48, .48, 1.02, 1.08, foot=True)
    for i in range(6):
        for v, n in ((-.425, '-v'), (.425, '+v')):
            f.panel(metal('64876a'), n, v, -.56, .56, .4+.1*i, .44+.1*i)


def hydrant(part, x, z, h, a):
    red = metal('b0392b')
    f = Q(part, x, z, h, a)
    f.lathe(red, [(.17, 0), (.17, .05), (.11, .07), (.11, .52), (.15, .55), (.14, .63), (.05, .74), (0, .77)], 8, cap=False)
    for k in (1, -1):
        f.bend(red, [(k*.08, .42), (k*.2, .42)], .055, 6)


def basket(part, x, z, h, a):
    """Wire refuse basket on legs."""
    f = Q(part, x, z, h, a)
    for u in (-.35, .35):
        for v in (-.22, .22):
            f.box(GREY, u-.015, u+.015, v-.015, v+.015, 0, 1)
    for w in (.45, .62, .8, .98):
        for v in (-.22, .22):
            f.box(GREY, -.35, .35, v-.01, v+.01, w, w+.02, foot=True)
    f.box(GREY, -.35, .35, -.22, .22, .42, .44, foot=True)


def ball(part, x, z, h, a):
    Q(part, x, z, h, a).lathe(PALE, [(.1, 0), (.3, .14), (.36, .36), (.28, .58), (.12, .68), (0, .7)], 9, cap=False)


def y_post(part, x, z, h, a):
    f = Q(part, x, z, h, a)
    white = metal('e6e5df')
    f.lathe(white, [(.06, 0), (.055, 2.5)], 6)
    for k in (-1, 1):
        f.bend(white, [(0, 2.45), (k*.3, 2.8), (k*.55, 3.35)], .045, 5)


def steel_pole(part, x, z, h, a):
    """Tall blue and grey steel pole on a concrete block."""
    f = Q(part, x, z, h, a)
    f.box(CONC, -.45, .45, -.45, .45, -.02, .62)
    f.lathe([metal('3f6fa8'), metal('9aa0a3'), metal('9aa0a3')], [(.19, .62), (.17, 4.2), (.14, 8), (.11, 10.8)], 8)
    for w in (10, 8.6):
        f.box(DARK, -.05, .05, -.7, .7, w, w+.09, foot=True)


def pipe(part, x, z, h, a):
    Q(part, x, z, h, a).lathe(metal('d3a52d'), [(.06, 0), (.06, .9)], 7)


def cube(part, x, z, h, a):
    Q(part, x, z, h, a).box(CONC, -.5, .5, -.3, .3, -.01, .4)


def red_post(part, x, z, h, a):
    f = Q(part, x, z, h, a)
    f.box(metal('b23a33'), -.05, .05, -.3, .3, .1, 1.7, foot=True)


def dome(part, x, z, h, a):
    Q(part, x, z, h, a).lathe(cloth('d8d2bd'), [(.16, 0), (.12, .07), (0, .1)], 8, cap=False)


# Utility poles with heavy cable bundles.
ROWS = [[(30, 8.3), (76, 9.9), (104.8, 6.3), (138, 9.3), (182.5, 9.4), (212.5, 8.6), (243, 8.7), (285, 8.7), (326, 8.6), (400, 5.75), (444, 6.6), (489, 6.6)],
        [(14, 5.4), (43, 5.4), (60, 6.1), (90, 6.1), (130.5, 5.6), (160, 5.6)]]
for c, row in zip((A, N), ROWS):
    tops = []
    for s, v in row:
        x, z, h, a = spot(c, s, v)
        if not walk.contains(Point(x, z)) or clear.hits(x, z, .2):
            print('pole', s, v)
        special = c is N and s == 130.5
        (steel_pole if special else utility)(altos, x, z, h, a, **({} if special else dict(foot={400: '3c6fa6', 14: 'cf9f2b', 43: 'cf9f2b'}.get(s))))
        clear.add(x, z, .5)
        scene.counts['postes'] += 1
        tops.append((x, z, h, a))
    for v, w, r, sag in ((-.65, 10.2, .012, .5), (.65, 10.2, .012, .6), (-.4, 7.72, .02, .75), (.42, 7.7, .016, .9), (.05, 7.72, .026, .8), (-.28, 6.52, .034, 1), (.28, 6.5, .022, 1.15), (0, 6.3, .03, 1.3)):
        kit.wires(cables, [(*shift((x, z), a, 0, v), h+w) for x, z, h, a in tops], sag, r)

for s, v in ((26.4, -2.9), (79.3, 2.95), (145, 2.5), (196.5, -6.6), (236.5, -6.6), (250.6, 3.1)):
    set_(street_lamp, C, s, v, .3, postes)
for s, v in ((33, -7.9), (170, -7.9), (228, -7.9), (356, -8.1), (35, 7.7), (443, -10.6)):
    set_(street_lamp, A, s, v, .3, postes, tall=8.4)
for s in (41, 51, 81.5):
    set_(globe_lamp, A, s, 9.3, .35, postes)
# Signals at Calle 47: curved mast on the east corner, plain posts on the others.
x, z, h, a = spot(A, 349.5, -11.2)
kit.traffic_signal(postes, x, z, h, a, 5.5)
set_(kit.traffic_signal, A, 356.3, 6.7, .3, postes, reach=1.6)
set_(kit.traffic_signal, A, 327.5, -7.7, .3, postes, reach=4.5)
for s, v in ((21.6, -3.1), (24.4, -3.9), (66, 2.95), (82.9, 2.9), (124.3, 2.25), (126.4, 2.25), (128.4, 2.25), (187.5, 2.1), (189, 2.1), (229.4, 2.45), (231.4, 2.45), (233, 2.45),
             (194.2, -6.1), (197, -7.7), (198, -9.4)):
    set_(kit.domed_bollard, C, s, v, .2)
for i in range(6):
    set_(kit.domed_bollard, C, 215.6+1.5*i, 2.35, .2)
for s, v in ((219, 5), (222.6, 5)):
    set_(transfo, C, s, v, .8)
for s, v in ((191.8, 3.3), (195, 3.3), (196.3, 3.3), (147.5, -7.4)):
    set_(green_box, C, s, v, .45)
set_(basket, C, 190.2, 2.5, .4), set_(hydrant, C, 126.9, 4.6), set_(ball, C, 257.9, 2.95, .35)
set_(kit.concrete_bench, C, 136.4, 5.2, .7), set_(sign, C, 191, -5.9, .25, foot='cf9f2b'), set_(advert, C, 13.5, -4.4, .6)
set_(kit.cabinet, C, 250.6, -7.1, .5, color='grey'), set_(kit.bin, C, 145.2, -7.3, .35, color='a33a30')
for s, v in ((127, 3.3), (102, 3.4), (212, 3.2)):
    x, z, h, a = spot(C, s, v)
    kit.manhole(muebles, x, z, h, a, r=.36)
for c, s, v, color in ((A, 85, 9.4, 'd8d6ce'), (A, 144.5, 8.1, 'd8d6ce'), (A, 252.5, 8, 'd8d6ce'), (A, 110.8, -7.9, 'd8d6ce'), (A, 412.5, -13.2, 'd8d6ce'), (A, 462, -9.8, 'd8d6ce'),
                       (N, 44.4, 6.1, '3f76b5')):
    set_(sign, c, s, v, .25, color=color)
set_(advert, A, 103.4, 8.3, .6, color='8fa9b5'), set_(advert, A, 164, -9.9, .6, color='b5654b'), set_(red_post, A, 460, -10.3, .3), set_(pipe, A, 73.2, 8, .2), set_(pipe, N, 147, -6, .2)
for s, v in ((133.4, 8), (135.2, 8.1), (215.5, 8.4), (217, 9.8)):
    set_(kit.domed_bollard, A, s, v, .2)
set_(cube, N, 133, 6.2, .5), set_(kit.concrete_bench, A, 237.5, 11.5, .7)
for s in (450, 454.5, 459, 463.5):
    set_(y_post, A, s, 7.6, .25)
# Manholes and the small domes that guard one of them.
for c, s, v, r in ((A, 230.2, 4.1, .42), (A, 69, -2.9, .36), (A, 128, 1.1, .36), (A, 281, -3.6, .36), (N, 129, -1.9, .38), (N, 76.5, -1.9, .36), (N, 149, 2.6, .36), (C, 94, .2, .34), (C, 176, .2, .34)):
    (x, z), a = c.at(s, v)
    kit.manhole(muebles, x, z, finish(x, z)+.016, a, r=r)
for s, v in ((228.4, 4.9), (229.6, 5.3), (231.4, 5.2), (232.2, 4.3), (231.6, 3.3)):
    (x, z), a = A.at(s, v)
    dome(muebles, x, z, finish(x, z)+.01, a)
# Round dark planters along the last block.
for s, r, kind in ((127, .7, 'palm'), (132.6, .7, 'palm'), (150, .55, 'tree'), (154.3, .55, 'tree'), (158.8, .55, 'tree')):
    x, z, h, a = spot(N, s, -5.75)
    if clear.take(x, z, r):
        kit.planter(muros, x, z, h, r, .62 if kind == 'palm' else .45, '3d3a39', a)
        if kind == 'palm':
            flora.palm(scene, follaje, copas, x, z, h+.5, height=2.7, fronds=12, reach=1.9)
        else:
            flora.round_tree(scene, follaje, copas, x, z, h+.35, height=2.6, spread=.85, clipped=False)
        scene.counts['macetones'] += 1
# Mesh fence of the car park on the north-east side.
fence = [(s, *spot(A, s, -10.9)) for s in range(126, 205, 4)]
for s, x, z, h, a in fence:
    Q(muebles, x, z, h, a).box(DARK, -.03, .03, -.03, .03, -.03, 1.95)
for w in (.2, 1, 1.9):
    for p, q in zip(fence, fence[1:]):
        muebles.tube(DARK, [(p[1], p[2], p[3]+w), (q[1], q[2], q[3]+w)], .018, 3)

# Island of the bank: grass, concrete stub and yellow post at the nose. Drawn last with numbers of their own.
rng_, scene.rng = scene.rng, Random(62)
flora.tufts(scene, verdor, cesped.buffer(-.15), low, .6, .12)
scene.rng = rng_
for s, v, half, tall, color in ((116.4, -7.95, .17, .42, ('Concrete', 'd0c6a6')), (117.3, -8.45, .07, 1, ('Metal', 'd9a021'))):
    x, z, h, a = spot(A, s, v)
    Q(muebles, x, z, h, a).box(color, -half, half, -half, half, -.1, tall)

scene.build('Calle 47 y Calle Aquilino de la Guardia: calzadas, aceras, jardines y mobiliario', 118000, 4500)
