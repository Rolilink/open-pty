# SPDX-License-Identifier: GPL-3.0-or-later
"""Calidonia · Avenida Central, the old shopping street. Roadway, aceras, trees and street trade.

Centre lines, side streets, building outlines and the market fence are mapped
(OpenStreetMap). Kerb lines, lane widths, floor materials, worn and planted
patches, trees, poles, stalls and kiosks are estimated from open street photos
of 2024 and 2025 and placed from the matched photo cameras. Crossings,
arrows and part of the lights follow the usual spacing and are not surveyed.
Sign panels, banners and painted walls are blank colour fields.
"""
from bisect import bisect_right
from math import atan2, ceil, cos, floor as down, hypot, pi, sin, tau
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, prepare, segmentize  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, axis, lines, polar, polygons, shift, smooth  # noqa: E402
from street_section import Clear, arrow, merge  # noqa: E402

scene = Scene(__file__, 1603)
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


AV = Axis(rounded(points('w265166490')+points('w265035151')[1:]))
C26 = Axis(LineString(points('w265166491')))
END = AV.length
# Kerb lines read from matched photo cameras, tapered to the 10 m ribbons at both ends.
EAST = knots((0, -5), (14, -5.5), (80, -5.5), (110, -5), (200, -4.9), (250, -4.4), (330, -3.9), (390, -3.9), (440, -4.3),
             (495, -4.7), (END, -5.1))
WEST = knots((0, 5), (60, 5.2), (200, 5.3), (244, 6), (270, 6.5), (395, 6.5), (450, 6.3), (500, 6.1), (END, 5.1))

ASPHALT, PATCH, OLD = ('Ground', '4f4f4f', 'asphalt'), ('Ground', '454545', 'asphalt'), ('Ground', '5d5b58', 'asphalt')
WHITE, WORN = ('Ground', 'd9d7cd', 'plain'), ('Ground', 'a9a79f', 'plain')
STONES = [('Ground', c, 'plain') for c in ('918b7f', '857f73', '9b9587', '7a7469')]
YELLOW = ('Ground', 'b8973c', 'plain')
SOIL, LAWN = ('Ground', '7a6a51', 'soil'), ('Ground', '5f7440', 'grass')
WET = ('Ground', '3a3937', 'plain')
RAMP = ('Ground', 'a8a397', 'broom')
BLACK, DARK, GREY, STEEL = (('Metal', c) for c in ('1d1f20', '34383a', '8f9496', '6d665d'))
CONC, PALE = ('Concrete', 'aaa598'), ('Concrete', 'c9c5b8')


# Levels --------------------------------------------------------------------------------
def swell(s, a, b, c, d):
    return smooth((s-a)/(b-a))*(1-smooth((s-c)/(d-c)))


def calzada(x, z):
    """Roadway. It dips towards the raised walk of the department store."""
    dip = 0
    if z < 325:
        s, v = AV.sv(x, z)
        dip = .3*swell(s, 5, 24, 46, 72)*smooth((WEST(s)-v)/(WEST(s)-EAST(s)))
    return ground(x, z)+ROAD-dip


def acera(x, z):
    """Sidewalk. The outer edge in front of the department store stands higher."""
    lift = 0
    if z < 325:
        s, v = AV.sv(x, z)
        lift = .22*swell(s, 7, 22, 50, 70)*(1-smooth((-v-6.2)/4.2)) if v < -4 else 0
    return ground(x, z)+WALK+lift


scene.road_y, scene.walk_y = calzada, acera

# Plan ------------------------------------------------------------------------------------
# Side streets from the avenue outwards: line, half width, reach, width of each side up to the walls.
node = points('w265166490')
SIDES = {name: (Axis(LineString(line)), half, reach, left, right) for name, line, half, reach, left, right in (
    ('Q', points('w41118233')[:2], 3.5, 24, 10.4, 9.8),
    ('28', points('w1262569399'), 3.5, 36, 8.9, 8.8),
    ('27', points('w387003178')[:-3:-1], 3.5, 26, 6.9, 7.6),
    ('26O', points('w265166492')[:-3:-1], 4.5, 26, 7, 8.2),
    ('26E', points('w265166491'), 4.5, 60, 10.8, 8.9),
    ('O', points('w223760845'), 3.5, 22, 5.3, 3.3),
    ('25', points('w28878302')[:-3:-1], 3.5, 26, 6.9, 10.6),
    ('N', points('w41118365')[:-3:-1], 3.5, 24, 6.7, 6.6),
    ('M', points('w380236757')[:-3:-1], 3.5, 24, 6, 7),
    ('Mp', points('w380236759'), 2.5, 16, 3.2, 7.3))}
MINE = {*scene.plan['streets'], 'w41118233', 'w1262569399', 'w387003178', 'w265166492', 'w223760845', 'w41118365',
        'w380236757', 'w380236759', 'w28878302'}
avenues = merge(*[line.buffer(width/2, cap_style='flat') for ref, width, line in scene.roads if ref not in MINE])
walls = scene.buildings
free = scene.frame.buffer(4).difference(walls).difference(avenues)
main = AV.cut(EAST, WEST)
spurs = {k: c.cut(-half-.03, half+.03, 0, reach) for k, (c, half, reach, *_) in SIDES.items()}
road = merge(main, *spurs.values())
whole = merge(road, avenues)
curves = whole.buffer(4.5, 10).buffer(-4.5, 10).difference(whole)
curves = merge(*[g for g in polygons(curves) if g.distance(road) < .1 and g.area < 40])
road = merge(road, curves).intersection(free)
road = merge(*[g for g in polygons(road) if g.area > 3])
BACK_W = knots((0, 19), (28, 15.8), (62, 15.6), (80, 14.4), (190, 14.4), (196, 15.8), (240, 15.8), (268, 16.2), (284, 13.3),
               (404, 13.3), (412, 18), (430, 15.4), (488, 15.6), (496, 10), (END, 9.9))
BACK_E = knots((0, -11.5), (90, -11.6), (104, -12.2), (160, -12.6), (250, -12.6), (262, -13.8), (290, -13.2), (380, -11.6),
               (400, -11.2), (404, -9.7), (END, -10.6))
# The sidewalks end on the parallel at z 777, where the scene of Plaza 5 de Mayo starts.
SOUTH = Polygon([(-2400, 776.99), (-2100, 776.99), (-2100, 800), (-2400, 800)])
banda = merge(AV.cut(BACK_E, BACK_W), Polygon([AV.at(END+t, v)[0] for t, v in ((-.5, -10.6), (2.5, -10.6), (2.5, 9.9), (-.5, 9.9))]))
returns = {k: c.cut(-right, left, 0, reach) for k, (c, half, reach, left, right) in SIDES.items()}
walk = merge(banda, *returns.values()).intersection(free).difference(merge(road, SOUTH))
walk = merge(*[g for g in polygons(walk.buffer(-.4).buffer(.4, join_style='mitre')) if g.area > 2.5 and g.distance(road) < .05])
walk = walk.difference(merge(road, walls))


def cross(c, s, v0, v1, width=3.2):
    return c, s, v0, v1, width


ZEBRAS = [cross(AV, 234.6, EAST(234.6), WEST(234.6)), cross(AV, 258.4, EAST(258.4), WEST(258.4)),
          cross(SIDES['26E'][0], 13.2, -4.5, 4.5), cross(SIDES['Q'][0], 11.2, -3.5, 3.5, 2.8),
          cross(SIDES['28'][0], 11.4, -3.5, 3.5, 2.8), cross(SIDES['26O'][0], 13.5, -4.5, 4.5, 2.8)]
DEEP = .9
ramps = []
for c, s, v0, v1, width in ZEBRAS:
    for v, k in ((v0, -1), (v1, 1)):
        shape = c.cut(v, v+k*DEEP, s-.9, s+.9).intersection(walk)
        if shape.area > 1.2:
            ramps.append((c, v, k, shape))
ramp_area = merge(*[r[3] for r in ramps])
clear = Clear(merge(walls.buffer(.12), ramp_area.buffer(.3), *[c.cut(v0-4, v1+4, s-width/2, s+width/2) for c, s, v0, v1, width in ZEBRAS]),
              [merge(*[c.cut(-h-.1, h+.1, 0, r) for c, h, r, *_ in SIDES.values()])])


# Floor builder ------------------------------------------------------------------------------
def noise(i, j, salt=0):
    n = sin(i*127.1+j*311.7+salt*74.7)*43758.5453
    return n-down(n)


def patchy(s, v, size, salt=0):
    """Smooth random field, 0 to 1."""
    x, y = s/size, v/size
    i, j, u, w = down(x), down(y), smooth(x-down(x)), smooth(y-down(y))
    return ((noise(i, j, salt)*(1-u)+noise(i+1, j, salt)*u)*(1-w)+(noise(i, j+1, salt)*(1-u)+noise(i+1, j+1, salt)*u)*w)


def mosaic(part, shape, c, cell, pick, scale=1, run=3, height=acera):
    """Pave a shape with a grid that follows axis c. pick(i, j) gives the colour of a cell."""
    shape = merge(*[g for g in polygons(shape) if g.area > .004])
    if shape.is_empty:
        return
    du, dv = cell
    for zone in polygons(shape):
        prepare(zone)
        box_ = [c.sv(*p) for p in zone.exterior.coords]
        s0, s1 = min(s for s, _ in box_)-.05, max(s for s, _ in box_)+.05
        v0, v1 = min(v for _, v in box_)-.3, max(v for _, v in box_)+.3
        for j in range(down(v0/dv), ceil(v1/dv)):
            i, last = down(s0/du), ceil(s1/du)
            while i < last:
                color, n = pick(i, j), 1
                while n < run and i+n < last and pick(i+n, j) == color:
                    n += 1
                flat = [(i*du, j*dv), ((i+n)*du, j*dv), ((i+n)*du, (j+1)*dv), (i*du, (j+1)*dv)]
                quad = [c.at(*q)[0] for q in flat]
                i += n
                tile = Polygon(quad)
                if zone.contains(tile):
                    part.face(color, *[(*p, height(*p)) for p in quad], uv=[(s*scale, v*scale) for s, v in flat])
                elif zone.intersects(tile):
                    start = len(part.faces)
                    for piece in polygons(zone.intersection(tile)):
                        scene._facets(part, color, piece, height, c.frame, 0)
                    part.faces[start:] = [(k, p, [(s*scale, v*scale) for s, v in maps]) for k, p, maps in part.faces[start:]]


def tones(*codes, finish='broom'):
    return [('Ground', code, finish) for code in codes]


CREAM, BRICK, DULL = tones('bdb1a0', 'b4a795', 'c6bbaa'), tones('a3877b', '98796e', 'ab9286'), tones('8a7970', '94857b')
SHADE, MAROON = tones('a0968a', '968b7f', 'aaa195'), tones('7d635b', '725850', '8a7067')


def checks(density, pale=CREAM, red=BRICK, salt=0):
    """Square tiles in staggered two-tile blocks, pale and reddish, with faded and replaced stretches."""
    def pick(i, j):
        s, v = i*.5, j*.5
        share = density*(.35+1.3*patchy(s, v, 7, salt))
        block = down((i+(j % 2)*2)/2)
        if (block+j//2) % 2 == 0 and noise(block, j, salt+3) < share or noise(i, j, salt+5) < share*.16:
            return red[down(noise(block, j, salt+7)*len(red))]
        if noise(block, j, salt+9) < .05:
            return DULL[j % 2]
        return pale[down(patchy(s, v, 2.3, salt+11)*.999*len(pale))]
    return dict(cell=(.5, .5), pick=pick, scale=3, run=4)


def concrete(codes, salt=0, dark='6f6b64', share=.05):
    """Poured slabs of several ages. Every 1.5 m panel keeps one tone."""
    pale, old = tones(*codes), ('Ground', dark, 'asphalt')

    def pick(i, j):
        if noise(down(i/3+noise(0, j, salt)*3), j, salt+1) < share:
            return old
        return pale[down((patchy(i*1.5, j*1.5, 6, salt)*.7+noise(i, j, salt)*.3)*.999*len(pale))]
    return dict(cell=(1.5, 1.5), pick=pick, run=2)


def plain(code, side=.5, scale=3, others=(), finish='broom'):
    codes = tones(code, *others, finish=finish)

    def pick(i, j):
        return codes[down(patchy(i*side, j*side, 2, 4)*.999*len(codes))]
    return dict(cell=(side, side), pick=pick, scale=scale, run=4)


def studs(i, j):
    """Small studded tile, dark and light in a fine check."""
    lit = (i+j) % 2 == 0
    return ('Ground', ('8f867a' if noise(i, j) < .7 else '9a9185') if lit else ('776f66' if noise(i, j) < .7 else '6b635b'), 'tactile')


GREYISH, WARM, DIM = ('a29d92', '979286', 'aca79b', '8f8a80'), ('b3a994', 'a99f8b', 'bbb19d'), ('8b867c', '827d74', '959086')
STUDDED = dict(cell=(.2, .2), pick=studs, scale=1, run=1)
GROOVED = plain('a89d89', 1, 5, ('a09581', 'b0a591'))
# Floors by side, station range and optional offset range, read from the photos.
FLOORS = [
    (1, 0, 78, None, concrete(GREYISH, 1, share=.12)), (1, 78, 156, None, checks(.5, salt=2)),
    (1, 156, 176, None, checks(.3, salt=3)), (1, 176, 221, None, concrete(WARM, 4)),
    (1, 221, 262, None, plain('c0b39d', .6, 2.5, ('b8ab95', 'c8bca7'))), (1, 262, 307, None, checks(.48, salt=5)),
    (1, 307, 334, (9.6, 20), plain('85584d', .5, 3, ('7c5147', '8f6256'))), (1, 307, 338, None, concrete(WARM, 6)),
    (1, 338, 377, None, checks(.6, salt=7)), (1, 377, 396, (0, 9), concrete(GREYISH, 8, share=.3)),
    (1, 377, 400, None, checks(.5, salt=9)), (1, 400, 489, None, concrete(DIM, 10, share=.1)),
    (1, 489, END, None, concrete(('aaa69b', 'b2aea3', 'a29e94'), 11, share=.03)),
    (-1, 0, 9, None, concrete(GREYISH, 12)), (-1, 9, 79, None, plain('a5a095', 1, 1.5, ('9c978c', 'aea99e', '959085'))),
    (-1, 79, 92, None, concrete(DIM, 13)), (-1, 92, 109, None, STUDDED), (-1, 109, 124, None, concrete(DIM, 14)),
    (-1, 124, 143, None, concrete(GREYISH, 15, share=.55)), (-1, 143, 158, None, checks(.85, red=BRICK, salt=16)),
    (-1, 158, 213, None, concrete(GREYISH, 17)), (-1, 213, 250, None, concrete(DIM, 18, share=.12)),
    (-1, 250, 262, None, concrete(GREYISH, 19)), (-1, 262, 297, None, checks(.45, SHADE, MAROON, 20)),
    (-1, 297, 318, None, GROOVED), (-1, 318, 349, None, checks(.72, SHADE, MAROON, 21)),
    (-1, 349, 367, None, concrete(DIM, 22, share=.6)), (-1, 367, 384, None, concrete(GREYISH, 23)),
    (-1, 384, 470, None, concrete(DIM, 24, share=.15)), (-1, 470, END, None, concrete(GREYISH, 25))]

# Kerb zone: worn, planted and broken places (side, station, offset from the kerb, half length, half width, kind).
BARE = [(1, s, .75, n, .55, k) for s, n, k in (
    (88, 2.2, 'g'), (94.5, 3.4, 'g'), (102, 2.6, 'g'), (109, 3.2, 'g'), (116.5, 2.8, 's'), (123, 1.2, 'g'), (131, 1.9, 'g'),
    (137.5, .8, 'g'), (143, 1.5, 'g'), (166, 1.4, 'g'), (173, 2.2, 's'), (179.5, 2.3, 'g'), (186, 1.9, 'g'), (202.5, 1.6, 'g'),
    (209, 2.4, 's'), (219, 1.2, 'g'), (272, 1.3, 'g'), (287, 2, 's'), (299, 1.6, 'g'), (319, 2.2, 's'), (347, 1.4, 'g'),
    (368, 1.2, 's'), (416, 2.6, 's'), (428, 1.5, 'g'), (446, 2.2, 's'), (461, 1.2, 'g'), (474, 2, 's'), (505, 1, 'g'), (20, 2.4, 's'),
    (36, 1.6, 'g'), (50, 2, 's'))]
BARE += [(1, 194.5, 1.3, 3.6, 1.05, 'g'), (1, 383.5, 1.2, 3.4, .95, 's'), (1, 142.5, 3.2, .7, .5, 'g'), (1, 148.5, 2.5, .8, .45, 'g')]
BARE += [(-1, s, .8, n, w, k) for s, n, w, k in (
    (126.5, 2, .5, 'g'), (132.5, 2.8, .55, 'g'), (138, .9, .5, 's'), (188, .8, .45, 's'), (174, 1.3, .5, 'g'), (206, 1.1, .5, 's'),
    (264, 1.2, .55, 's'), (267.6, 2.1, .7, 'g'), (276, 1.1, .5, 's'), (306, 1.6, .6, 'g'), (312, 1.9, .6, 's'), (327, 2.4, .6, 's'),
    (335, 2, .5, 's'), (343, 2.6, .55, 's'), (355, 2.8, .6, 's'), (388, 2, .6, 's'), (404, 2.2, .6, 's'), (423, 1.8, .6, 's'),
    (439, 2, .5, 's'), (455, 1.7, .5, 'g'), (517, 1.2, .45, 'g'))]


def edge(side, s):
    return WEST(s) if side > 0 else EAST(s)


def blob(side, s, d, n, w):
    """Ragged patch, kept clear of the kerb stones."""
    c, ring = edge(side, s)+side*d, []
    for i in range(14):
        a, r = tau*i/14, rng.uniform(.82, 1.16)
        u, v = n*r*abs(cos(a))**.6*(1 if cos(a) > 0 else -1), w*r*abs(sin(a))**.7*(1 if sin(a) > 0 else -1)
        ring.append(AV.at(s+u, c+v)[0])
    return Polygon(ring).buffer(0)


kerb_ring = walk.intersection(merge(road, avenues).buffer(.2)).difference(ramp_area)
paved = walk.difference(merge(kerb_ring, ramp_area))
bare = [(k, blob(side, s, d, n, w).intersection(paved.buffer(-.03))) for side, s, d, n, w, k in BARE]
bare = [(k, g) for k, g in bare if g.area > .2]
# Young trees along the west kerb, each in a small square pit. Station, offset, height.
SAPLINGS = [(1, 91, 7.3, 2.1), (1, 98.5, 7.6, 2.4), (1, 121, 7.5, 2.5), (1, 127.5, 7.3, 2.0), (1, 156.5, 7.7, 3.3), (1, 162, 8.1, 2.2),
            (1, 169.5, 7.7, 2.5), (1, 278.5, 8.4, 2.9), (1, 305, 8.3, 3.4), (1, 352.5, 8.4, 2.7), (1, 372, 8.5, 3.1),
            (1, 436, 8.1, 3), (1, 468, 8.2, 3.5), (-1, 282.5, -6.1, 2.7), (-1, 520, -6.6, 3.1)]
PLACAS = [(1, 168.6, 8.9), (1, 184, 7.9), (1, 232, 8.9), (-1, 190.5, -7.2), (-1, 217, -7), (1, 292, 9), (1, 364.5, 8.8), (-1, 299.5, -6.3),
          (1, 444, 8.5), (-1, 462, -6.4), (1, 104.5, 8.1)]
pits = []
for side, s, v, tall in SAPLINGS:
    shape = AV.cut(v-.5, v+.5, s-.5, s+.5)
    if paved.contains(shape):
        pits.append((s, v, tall, shape))
        bare = [(k, g.difference(shape.buffer(.02))) for k, g in bare]
bare = [(k, p) for k, g in bare for p in polygons(g) if p.area > .1]
holes = merge(*[g for _, g in bare], *[p[3] for p in pits])

# Roadway ----------------------------------------------------------------------------------------
calle, marks = scene.part('Suelo', 'Near Calzada'), scene.part('Suelo', 'Near Pintura vial')
sunk = AV.cut(-30, 30, 0, 76)
PAD = [(-1, 196.8, EAST(196.8)+1.1, .8), (-1, 371.5, EAST(371.5)+1.7, 1.5), (1, 327.5, 3.1, 1.3), (1, 42, 1.5, .8)]
pads = merge(*[AV.cut(v-n*.8, v+n*.8, s-n, s+n) for _, s, v, n in PAD])
mends = merge(AV.cut(-3.4, -.2, 62, 69), AV.cut(.3, 3.8, 147, 151.5), AV.cut(EAST, lambda s: EAST(s)+2.6, 283, 296),
              AV.cut(-.4, 2.7, 303, 308), AV.cut(1.2, WEST, 341, 353), AV.cut(EAST, lambda s: EAST(s)+1.9, 410, 437), AV.cut(-2.8, 1, 455, 459.5),
              AV.cut(-4.1, 3.9, 20, 22.1), AV.cut(EAST, WEST, 365.5, 366.4)).difference(pads)
faded = merge(AV.cut(EAST, lambda s: EAST(s)+2.3, 310, 340), AV.cut(3.6, WEST, 405, 486), *[SIDES[k][0].cut(-9, 9, 8, 60) for k in ('27', '25', 'N', 'O')]).difference(merge(pads, mends))
gutter = merge(AV.cut(EAST, lambda s: EAST(s)+.34, 255, 352), AV.cut(EAST, lambda s: EAST(s)+.38, 381, 470),
               AV.cut(lambda s: WEST(s)-.3, WEST, 376, 396)).intersection(road).difference(pads)


def ragged(s0, s1, lo, hi, salt, far=0):
    """Strip beside the east kerb from offset far to a wavering edge between lo and hi."""
    n = round((s1-s0)/.6)
    stops = [s0+(s1-s0)*i/n for i in range(n+1)]
    outer = [AV.at(s, EAST(s)+(far if i in (0, n) else lo+(hi-lo)*noise(i, salt)))[0] for i, s in enumerate(stops)]
    return Polygon([AV.at(s, EAST(s)+far)[0] for s in stops]+outer[::-1]).buffer(-.1).buffer(.2, 3).buffer(-.1).simplify(.01)


# Black, clogged gutter past the end of the yellow kerb, with a damp margin and a wet patch on the broken edge of the walk.
lodo = ragged(329.5, 350, .2, .42, 3, -.05).intersection(road).difference(pads)
orilla = ragged(318, 352, .3, .62, 5, -.05).intersection(road).difference(merge(pads, lodo))
SLIME, DAMP = ('Ground', '242321', 'plain'), ('Ground', '444240', 'broom')
ENDS = [(k, c, half, reach) for k, (c, half, reach, *_) in SIDES.items() if k not in ('26E',)]


def finish(x, z):
    """Side streets sink to the neighbouring ribbon at their outer end."""
    sink = 0
    for k, c, half, reach in ENDS:
        p = c.at(reach)[0]
        if abs(p[0]-x)+abs(p[1]-z) < 14:
            s, v = c.sv(x, z)
            if abs(v) < half+.5:
                sink = max(sink, (ROAD-.325-.03*half-.006)*smooth((s-reach+4)/4))
    return calzada(x, z)-sink


left = road
for color, shape in ((SLIME, lodo), (DAMP, orilla), (WET, gutter), (('Ground', '8e8a80', 'broom'), pads), (PATCH, mends), (OLD, faded), (ASPHALT, road)):
    scene.sheet(calle, color, left.intersection(shape), finish, AV.line, merge(sunk, *[c.cut(-6, 6, r-5, r) for _, c, _, r in ENDS]))
    left = left.difference(shape)


def stripe(s0, s1, v, width=.11, color=WHITE):
    shape = AV.cut((lambda s: v(s)-width/2) if callable(v) else v-width/2, (lambda s: v(s)+width/2) if callable(v) else v+width/2, s0, s1)
    scene.sheet(marks, color, shape.intersection(road), calzada, AV.line, sunk, offset=.012)


def lane(k):
    """Lane line k of the three lanes."""
    return lambda s: EAST(s)+.35+(WEST(s)-EAST(s)-.7)*k/3


GAPS = [(66, 76), (82, 91), (151.5, 160.5), (229, 264), (331, 340), (372, 383), (398, 407.5), (484, 493)]   # mouths and crossings
for v in (lane(1), lane(2)):
    s = 6
    while s < END-3:
        if not any(a-1 < s+1.5 < b+1 for a, b in GAPS[3:4]):
            stripe(s, s+3, v, color=WHITE if noise(down(s), 2) < .72 else WORN)
        s += 7.5
for v, side in ((lambda s: EAST(s)+.45, -1), (lambda s: WEST(s)-.45, 1)):
    s = 3
    while s < END-.5:
        e = min(s+6, END)
        busy = [(a, b) for a, b in GAPS if a < e and b > s]
        if not busy and noise(down(s), side) < (.9 if side > 0 else .6):
            stripe(s, e, v, .1, WHITE if noise(down(s), side+4) < .6 else WORN)
        s = e
for v in (lane(1), lane(2)):
    stripe(214, 229.6, v)
scene.sheet(marks, WHITE, AV.cut(EAST, WEST, 230.1, 230.55).intersection(road).buffer(-.05), calzada, AV.line, offset=.012)
for s in (222, 300, 60, 120, 420, 522):
    for k in (.5, 1.5, 2.5):
        p, a = AV.at(s, lane(k)(s))
        arrow(scene, marks, p, a, WHITE if noise(s, k) < .5 else WORN, 3.4)
for k in (-2.2, 2.2):
    p, a = C26.at(22, k)
    arrow(scene, marks, p, a, WORN, 3.2)
for c, s, v0, v1, width in ZEBRAS:
    n = down((v1-v0-.6+.5)/1)
    for i in range(n):
        v = (v0+v1)/2+(i-(n-1)/2)
        scene.sheet(marks, WHITE if noise(i, s) < .7 else WORN, c.cut(v-.25, v+.25, s-width/2, s+width/2).intersection(road), calzada, c.line, sunk, offset=.013)
for s in range(25, 47, 7):
    scene.sheet(marks, WORN, C26.cut(-.05, .05, s, s+3).intersection(road), calzada, C26.line, offset=.012)
# Raised yellow separators between the middle and the bus lane at the south end.
separators = scene.part('Suelo', 'Near Separadores')
for i in range(21):
    s = 500+i*2
    p, a = AV.at(s, lane(2)(s)+.3)
    h = calzada(*p)
    separators.solid(('Concrete', 'd6a92c'), [(*shift(p, a, u, v), h) for u, v in ((-.3, -.1), (.3, -.1), (.3, .1), (-.3, .1))],
                     [(*shift(p, a, u, v), h+.07) for u, v in ((-.2, -.05), (.2, -.05), (.2, .05), (-.2, .05))], foot=False)

def riser(part, color, shape, low, high, step=2.5):
    """Scene.riser skips steps under 15 mm and leaves a slit. Drop such vertices first."""
    for line in lines(shape):
        scene.riser(part, color, segmentize(line.simplify(.012), step), low, high, 1e9)


# Kerbs ---------------------------------------------------------------------------------------------
bordes = scene.part('Suelo', 'Near Bordillos')
kerb_line = walk.boundary.intersection(merge(road, avenues).buffer(.02)).difference(ramp_area.buffer(.01))
wall_zone = AV.cut(-8, lambda s: EAST(s)+.3, 7.5, 71)
YELLOWS = [(-1, 318, 327), (-1, 328, 330.6), (1, 224, 231), (-1, 214, 222), (1, 341, 346), (-1, 500, 509), (1, 513, 527)]
zones = [(('Ground', 'a29a88', 'broom'), wall_zone)]
zones.append((('Ground', '5f5b52', 'broom'), AV.cut(EAST(335)-.6, EAST(335)+.6, 331.6, 340)))    # soiled stones
zones += [(YELLOW, AV.cut(edge(k, a)-.5, edge(k, a)+.5, a, b)) for k, a, b in YELLOWS]
s = 0
while s < END:
    size = rng.uniform(2.5, 8)
    for k in (-1, 1):
        zones.append((rng.choice(STONES), AV.cut(0, 30*k, s, s+size)))
    s += size
zones.append((STONES[0], scene.frame.buffer(9)))
left, line = kerb_ring, kerb_line
for color, zone in zones:
    scene.sheet(bordes, color, left.intersection(zone), acera, AV.line, sunk)
    part_line = line.intersection(zone)
    if zone is wall_zone:                                   # stained retaining face, mossy at the foot
        part_line = merge(*[l.simplify(.012) for l in lines(part_line)])    # one line for foot and render
        def belt(x, z):
            return calzada(x, z)+min(.2, .4*(acera(x, z)-calzada(x, z)))
        riser(bordes, ('Ground', '5d5842', 'asphalt'), part_line, lambda x, z: calzada(x, z)-.03, belt, 1.6)
        s = 7.
        while s < 72:                                       # damp streaks and patched render
            size = rng.uniform(.5, 2.6)
            piece = part_line.intersection(AV.cut(-9, -3, s, s+size+.03, 2))
            riser(bordes, ('Ground', rng.choice(('978a70', '8b7e66', 'a2967d', '75694f', '92866e', '81745b')), 'asphalt'), piece, lambda x, z: belt(x, z)-.012, acera, 1.6)
            s += size
    else:
        riser(bordes, color, part_line, lambda x, z: finish(x, z)-.05, acera, 3)
    left, line = left.difference(zone), line.difference(zone)
for c, v, k, shape in ramps:
    def slope(x, z, c=c, v=v, k=k):
        t = (c.sv(x, z)[1]-v)*k/DEEP
        return ground(x, z)+ROAD+.02+(WALK-ROAD-.02)*min(1, max(0, t))
    scene.sheet(bordes, RAMP, shape, slope, c.line)
    foot = shape.boundary.intersection(road.buffer(.02))
    riser(bordes, RAMP, foot, lambda x, z: calzada(x, z)-.03, slope, 5)
    riser(bordes, STONES[1], shape.boundary.difference(foot.buffer(.02)), lambda x, z: slope(x, z)-.01, acera, 5)

# Sidewalk floors --------------------------------------------------------------------------------------
aceras, sueltos = scene.part('Suelo', 'Near Aceras'), scene.part('Suelo', 'Near Tierra y alcorques')
open_floor = paved.difference(holes)
done = Polygon()
for k, (c, half, reach, *_) in SIDES.items():
    zone = c.cut(-12, 12, 15.5 if k in ('Q', '26O', 'N', 'M', 'O') else 13.5, reach+1)
    mosaic(aceras, open_floor.intersection(zone), c, **concrete(GREYISH if k in ('28', '26E') else DIM, 30+len(k)+reach))
    done = merge(done, zone)
open_floor = open_floor.difference(done)
for side, a, b, limits, kind in FLOORS:
    lo, hi = limits or (0, 30)
    zone = AV.cut(side*lo, side*hi, a, b)
    mosaic(aceras, open_floor.intersection(zone), AV, **kind)
    open_floor = open_floor.difference(zone)
mosaic(aceras, merge(*[g for g in polygons(open_floor) if g.area > .05]), AV, **concrete(GREYISH, 40))


def low(x, z):
    return acera(x, z)-.03


charco = ragged(330.8, 341, -1.35, -.45, 9).intersection(merge(paved, kerb_ring)).difference(holes.buffer(.05))
scene.sheet(sueltos, DAMP, charco, acera, AV.line, offset=.013)
scene.sheet(sueltos, SLIME, ragged(331.4, 338.6, -.75, -.25, 11).intersection(charco.buffer(-.05)), acera, AV.line, offset=.026)
barro = Random(31)
for _ in range(46):                                     # litter and crumbs of kerb in the gutter
    s = barro.uniform(330, 349)
    d = barro.uniform(.04, .34) if s > 339 or barro.random() < .5 else -barro.uniform(.1, .7)
    (x, z), r = AV.at(s, EAST(s)+d)[0], barro.uniform(.03, .09)
    chip = Polygon([shift((x, z), polar(tau*i/5+s), r*barro.uniform(.6, 1.2)) for i in range(5)])
    if road.buffer(-.02).contains(chip) or walk.buffer(-.02).contains(chip):
        scene.sheet(sueltos, ('Ground', barro.choice(('8d887c', 'a5a093', '6f6b62')), 'plain'), chip, (lambda x, z: finish(x, z)+.013) if d > 0 else (lambda x, z: acera(x, z)+.039), AV.line)

for kind, shape in bare:
    scene.sheet(sueltos, SOIL, shape, low, AV.line)
    riser(sueltos, STONES[1], shape.boundary, lambda x, z: low(x, z)-.01, acera, 2)
    if kind == 'g':
        core = shape.buffer(-.1).difference(merge(*[Point(shape.centroid.x+rng.uniform(-3, 3), shape.centroid.y+rng.uniform(-3, 3)).buffer(rng.uniform(.25, .6)) for _ in range(4)]))
        scene.sheet(sueltos, LAWN, core, low, AV.line, offset=.02)
for s, v, tall, shape in pits:
    inner = shape.buffer(-.09, join_style='mitre')
    scene.sheet(sueltos, STONES[2], shape.difference(inner), acera, AV.line, offset=.015)
    scene.sheet(sueltos, LAWN if noise(s, 1) < .6 else SOIL, inner, low, AV.line)
    riser(sueltos, STONES[2], shape.boundary, lambda x, z: acera(x, z)-.01, lambda x, z: acera(x, z)+.015, 5)
    riser(sueltos, STONES[1], inner.boundary, lambda x, z: low(x, z)-.01, lambda x, z: acera(x, z)+.015, 5)

# Bank down to the lots behind the open edges, and skirts.
plate = merge(walk, road)
bank = plate.buffer(1.4, join_style='mitre').difference(plate).difference(merge(walls, avenues)).intersection(merge(banda.buffer(2), *[g.buffer(2) for g in returns.values()]))
bank = bank.difference(merge(AV.cut(-40, 40, 0, .01), *[c.cut(-h-.4, h+.4, r, r+3) for _, c, h, r in ENDS], SOUTH))
bank = merge(*[g for g in polygons(bank) if g.area > .15])
taludes = scene.part('Suelo', 'Near Taludes')
scene.sheet(taludes, ('Ground', '827868', 'soil'), bank, lambda x, z: ground(x, z)-.06+(WALK+.04)*max(0, 1-plate.distance(Point(x, z))/1.4), AV.line)
rim = plate.boundary.difference(merge(bank, avenues, walls).buffer(.05))
riser(taludes, STONES[1], rim, lambda x, z: ground(x, z)-.1, lambda x, z: finish(x, z)-.01 if road.distance(Point(x, z)) < .03 else acera(x, z)-.01, 5)

# Plain underlay for the middle and far levels.
ROADTONE, WALKTONE, REDTONE = (('Ground', c, 'plain') for c in ('52514f', '9c968a', 'a89687'))
tiled = merge(AV.cut(0, 30, 78, 176), AV.cut(0, 30, 262, 307), AV.cut(0, 30, 338, 400), AV.cut(-30, 0, 143, 158), AV.cut(-30, 0, 318, 349)).difference(done)
for name, size, drop in (('Mid Base', 10, .07), ('Base lejana', 15, .22)):
    under = scene.part('Suelo', name)

    def bed(x, z, drop=drop):
        return max(ground(x, z)+.06, finish(x, z)-drop)

    for color, shape, height in ((ROADTONE, road, bed), (WALKTONE, walk.difference(tiled), lambda x, z: acera(x, z)-drop),
                                 (REDTONE, walk.intersection(tiled), lambda x, z: acera(x, z)-drop)):
        scene.sheet(under, color, shape.simplify(.06), height, size=size)

# Furniture ------------------------------------------------------------------------------------------
Q = kit.Local


def spot(s, v):
    """Place on the sidewalk. The local +v axis looks at the roadway."""
    (x, z), a = AV.at(s, v)
    return x, z, acera(x, z), (a if v < 0 else (-a[0], -a[1]))


def metal(code):
    return 'Metal', code


def cloth(code):
    return 'Concrete', code


postes, altos = scene.part('Mobiliario', 'Mid Postes de alumbrado'), scene.part('Mobiliario', 'Mid Postes de concreto')
cables = scene.part('Mobiliario', 'Near Cables')
puestos, enseres = scene.part('Comercio', 'Mid Puestos y quioscos'), scene.part('Comercio', 'Near Enseres de los puestos')
muebles = scene.part('Mobiliario', 'Near Mobiliario')


def cobra(s, v, tall=8.4, banner=None, color='b5b8b5'):
    """Cobra-head light: tapered pole, long low arm over the lanes."""
    x, z, h, a = spot(s, v)
    f = Q(postes, x, z, h, a)
    f.box(CONC, -.24, .24, -.24, .24, -.02, .1)
    f.lathe(metal(color), [(.105, .1), (.06, tall)], 6)
    f.bend(metal(color), [(0, tall-.25), (.35, tall+.1), (1.1, tall+.32), (2.3, tall+.4)], .038, 4)
    f.box(metal('9a9d9b'), -.13, .13, 2.15, 2.85, tall+.33, tall+.46, foot=True)
    f.face(metal('e7e3cf'), (-.09, 2.3, tall+.322), (-.09, 2.75, tall+.322), (.09, 2.75, tall+.322), (.09, 2.3, tall+.322))
    if banner:
        ground_, mark = banner
        g = Q(muebles, x, z, h, a)
        for w in (3.55, 5.75):
            g.box(DARK, -.015, .015, -.95, .1, w-.02, w+.02, foot=True)
        g.box(cloth(ground_), -.012, .012, -.92, -.14, 3.57, 5.73, foot=True)
        for u, n in ((-.016, '-u'), (.016, '+u')):
            g.panel(cloth(mark), n, u, -.84, -.22, 3.72, 4.3)
            g.panel(cloth(mark), n, u, -.84, -.22, 5.1, 5.55)
    clear.add(x, z, .45)
    scene.counts['luces'] += 1


for s, v, banner in ((12, 7.2, None), (57, 7.1, None), (112, 6.3, None), (150.2, 6.4, None), (190.5, 6.5, None), (226, 6.6, None),
                     (275.5, 7.3, None), (312, 7.4, None), (365.5, 7.4, None), (410.5, 7.5, None), (450, 7.2, None), (480, 7.3, None),
                     (512, 7, None), (537, 6.3, None), (28, -6.6, None), (60, -6.6, None), (125, -5.9, None),
                     (163, -5.8, ('d9b11d', 'b5322a')), (192.6, -5.8, ('d9b11d', 'b5322a')), (212, -5.8, ('b5322a', 'd9b11d')), (262, -5.2, None),
                     (301.5, -4.8, None), (338, -4.7, None), (363.5, -4.8, None), (409, -4.9, None), (447, -5.1, None), (482.3, -5.4, None),
                     (516, -5.5, None)):
    cobra(s, v, 7.9 if noise(s, v) < .5 else 8.5, banner, 'b5b8b5' if noise(s, 5) < .7 else '8d8c86')

# Concrete utility poles on the west side, three on the east, with sagging lines.
LINES = [[(3, 8.1), (44, 7.6), (85.5, 7.4), (128.8, 6.9), (161.5, 7.4), (213.5, 6.8), (267, 7.6), (297.5, 7.9), (329, 7.9), (361, 7.8), (396, 7.9),
          (430, 7.7), (465, 7.7), (494.5, 7.4), (526, 7)], [(95, -6.9), (148.5, -6.4), (207, -6.2), (241.5, -6.4)], [(351, -5.1), (397, -4.9), (436, -5.2), (467.6, -5.4)]]
for row in LINES:
    tops = []
    for s, v in row:
        x, z, h, a = spot(s, v)
        kit.utility_pole(altos, x, z, h-.05, 9.6, a)
        clear.add(x, z, .5)
        scene.counts['postes'] += 1
        tops.append((x, z, h, a))
    for v, w, r, sag in ((-.65, 9.42, .012, .5), (.65, 9.42, .012, .55), (0, 8.5, .014, .6), (.1, 6.9, .028, .75), (-.12, 6.5, .018, .9)):
        kit.wires(cables, [(*shift((x, z), a, 0, v), h+w) for x, z, h, a in tops], sag, r)
for s, t, w in ((128.8, 148.5, 8.3), (213.5, 207, 8.1), (329, 351, 8.2), (396, 397, 7.4), (430, 436, 8.3)):        # service drops across
    (x, z, h, _), (u, q, k, _) = (next(spot(*p) for row in LINES for p in row if p[0] == n) for n in (s, t))
    kit.wires(cables, [(x, z, h+w), (u, q, k+w+.3)], .45, .012)

# Railing on the raised walk.
baranda = scene.part('Mobiliario', 'Near Baranda')
stops = [10+1.9*i for i in range(32)]
rails = [[], [], []]
for s in stops:
    x, z, h, a = spot(s, EAST(s)-.24)
    f = Q(baranda, x, z, h, a)
    f.bend(STEEL, [(0, -.05), (-.05, .4), (-.03, .72), (.1, .98)], .024, 4)
    for rail, (v, w) in zip(rails, ((-.045, .38), (-.03, .7), (.1, .98))):
        rail.append(f.p(0, v, w))
for rail in rails:
    baranda.tube(STEEL, rail, .021, 4)
for rail in (rails[0], rails[2]):
    for end in (rail[0], rail[-1]):
        clear.add(end[0], end[1], .4)


# Street trade --------------------------------------------------------------------------------------
def take(s, v, r, deep=None):
    """Reserve a place. r keeps other furniture away, deep/2 the walls and crossings."""
    x, z, h, a = spot(s, v)
    near = any(hypot(x-u, z-w) < r+q for u, w, q in clear.spots)
    if near or len(clear.tree.query(Point(x, z), 'dwithin', deep*.5 if deep else r)):
        print('blocked', s, v)
        return None
    clear.add(x, z, r)
    if not walk.contains(Point(x, z)):
        print('off the walk', s, v)
    scene.counts['puestos'] += 1
    return x, z, h, a


def toldo(s, v, color, size=2.9, sides='', wall='d9dad4', depth=None, trim=None):
    """Folding canopy on four legs. sides: letters of the closed walls, b back, l left, r right, f front."""
    place = take(s, v, size*.5, (depth or size)*.95)
    if not place:
        return
    f, n, m = Q(puestos, *place), size/2, (depth or size)/2
    for i in (-1, 1):
        for j in (-1, 1):
            f.box(GREY, i*(n-.03)-.02, i*(n-.03)+.02, j*(m-.03)-.02, j*(m-.03)+.02, -.02, 2.12, top=False)
    rim, top = [(-n, -m), (n, -m), (n, m), (-n, m)], (0, 0, 2.95)
    for i in range(4):
        p, q = rim[i-1], rim[i]
        f.face(cloth(color if i % 2 or not trim else trim), (*p, 2.14), (*q, 2.14), top)
        f.face(cloth(color), (*q, 2.08), (*p, 2.08), (0, 0, 2.87))
        f.face(cloth(trim or color), (*p, 1.9), (*q, 1.9), (*q, 2.14), (*p, 2.14))
        f.face(cloth(color), (*q, 1.905), (*p, 1.905), (*p, 2.1), (*q, 2.1))
    for side in sides:
        if side in 'bf':
            k = (-m+.05) if side == 'b' else m-.05
            f.box(cloth(wall), -n+.04, n-.04, k-.015, k+.015, .04, 2)
        else:
            k = (-n+.05) if side == 'l' else n-.05
            f.box(cloth(wall), k-.015, k+.015, -m+.04, m-.04, .04, 2)


GOODS = ('a24a3b', 'bd9a4c', '5a7656', '4d6a8c', 'd0cbbd', '7d5a75', 'b57a50', '2d2f33', '8d8a82', 'c9bfa8')
FRUIT = ('cfae45', '718a3c', 'b9602f', '9fa948', '5d7a35', '8a4232')


def mesa(f, u, v, long=1.8, deep=.75, skirt=None, goods=GOODS, part=enseres, heaps=6):
    """Folding table with low boxes or crates of goods."""
    top = cloth('cfc9bb') if not skirt else cloth(skirt)
    f.box(top, u-long/2, u+long/2, v-deep/2, v+deep/2, .7, .74, foot=True)
    if skirt:
        f.box(top, u-long/2+.01, u+long/2-.01, v-deep/2+.01, v+deep/2-.01, .08, .7, top=False)
    else:
        for i in (-1, 1):
            for j in (-1, 1):
                x, y = u+i*(long/2-.06), v+j*(deep/2-.06)
                f.box(DARK, x-.018, x+.018, y-.018, y+.018, 0, .7, top=False)
    for i in range(heaps):
        x, w = u-long/2+long*(i+.5)/heaps, long/heaps*.42
        for j in (-1, 1):
            y, h = v+j*deep*.24, rng.uniform(.06, .24)
            code = cloth(rng.choice(goods))
            if goods is FRUIT:                              # shallow crate with a heap
                f.box(cloth('4a3b2c'), x-w, x+w, y-deep*.19, y+deep*.19, .74, .8, top=False)
                rims = [[(x+i*w*k, y+j*deep*.19*k, .8+t) for i, j in ((-1, -.5), (-.5, -1), (.5, -1), (1, -.5), (1, .5), (.5, 1), (-.5, 1), (-1, .5))]
                        for k, t in ((1, 0), (.55, h*.55))]
                for i in range(8):
                    f.face(code, rims[0][i-1], rims[0][i], rims[1][i], rims[1][i-1])
                f.face(code, *rims[1])
            else:
                f.box(code, x-w, x+w, y-deep*.19, y+deep*.19, .74, .74+h)


def zinc(f, u0, u1, v0, w0, v1, w1, color='8c8880', rust='7d5d48'):
    """Sloping corrugated roof from (v0, w0) to (v1, w1), with a flat underside."""
    n = max(4, round((u1-u0)/.17))
    for i in range(n):
        a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        p, q = (.035, 0) if i % 2 else (0, .035)
        f.facing(metal(rust if noise(i//5, round(u0*9)) < .3 else color), (0, 0, 1), (a, v0, w0+p), (b, v0, w0+q), (b, v1, w1+q), (a, v1, w1+p))
    f.facing(metal('5f5b54'), (0, 0, -1), (u0, v0, w0-.02), (u1, v0, w0-.02), (u1, v1, w1-.02), (u0, v1, w1-.02))
    for v, w in ((v0, w0), (v1, w1)):
        f.box(metal('6a5340'), u0, u1, v-.03, v+.03, w-.1, w-.021, foot=True)


def chabola(s, v, long=3.2, deep=2.2, board='6d5644', goods=FRUIT, roof='8c8880', tables=2, tarp=None):
    """Improvised stall: posts, board back, counter and corrugated or canvas roof."""
    place = take(s, v, long*.5, deep)
    if not place:
        return
    f, n, m = Q(puestos, *place), long/2, deep/2
    for i in (-1, 1):
        f.box(metal('5b4a3b'), i*(n-.08)-.035, i*(n-.08)+.035, m-.09, m-.02, -.02, 2.28, top=False)
        f.box(metal('5b4a3b'), i*(n-.08)-.035, i*(n-.08)+.035, -m+.02, -m+.09, -.02, 2.02, top=False)
    f.box(cloth(board), -n+.12, n-.12, -m+.03, -m+.07, .05, 1.96)
    f.box(cloth(board), -n+.05, -n+.09, -m+.1, m*.3, .05, 1.5)
    if tarp:
        for i, (a, b) in enumerate(((-n-.15, -n*.1), (-n*.1, n+.15))):
            d = .07*(1 if i else -1)
            f.facing(cloth(tarp), (0, 0, 1), (a, -m-.1, 2.04), (b, -m-.1, 2.04+d), (b, m+.45, 2.3-d), (a, m+.45, 2.3))
            f.facing(cloth(tarp), (0, 0, -1), (a, -m-.1, 2.01), (b, -m-.1, 2.01+d), (b, m+.45, 2.27-d), (a, m+.45, 2.27))
        f.box(cloth(tarp), -n-.15, n+.15, m+.43, m+.45, 2.05, 2.3)
    else:
        zinc(f, -n-.15, n+.15, -m-.1, 2.08, m+.35, 2.34, roof)
    g = Q(enseres, *place)
    for i in range(tables):
        mesa(g, (i-(tables-1)/2)*long/tables, m*.45, long/tables-.15, .8, board if i else None, goods)


def quiosco(s, v, color, long=2.4, deep=1.9, tall=2.35, roof='77736b', shutter=None, field=None, turn=False):
    """Closed kiosk: plinth, panelled box, shutter in a reveal, roof slab with overhang."""
    place = take(s, v, max(long, deep)*.55, deep)
    if not place:
        return
    f, n, m = Q(puestos, *place), long/2, deep/2
    f.box(CONC, -n-.06, n+.06, -m-.06, m+.06, -.03, .09)
    f.box(metal(color), -n, n, -m, m, .09, tall, top=False)
    f.box(metal(roof), -n-.14, n+.14, -m-.14, m+.22, tall, tall+.08, foot=True)
    g = Q(enseres, *place)
    if field:
        g.panel(cloth(field), '+v', m+.012, -n*.82, n*.82, .55, tall-.35)
        g.panel(cloth(field), '-u', -n-.012, -m*.8, m*.7, .6, tall-.4)
    else:
        dark = metal(shutter or '55524d')
        g.box(metal(color), -n*.84, n*.84, m, m+.05, tall-.38, tall-.3, foot=True)
        g.box(metal(color), -n*.84, n*.84, m, m+.16, .86, .92, foot=True)
        for i in range(8):
            w = .94+(tall-1.34)*i/8
            g.panel(dark, '+v', m+.012, -n*.8, n*.8, w, w+(tall-1.34)/8-.025)
    for u in (-n-.008, n+.008):
        for k in (-m*.33, m*.33):
            g.panel(DARK, '-u' if u < 0 else '+u', u, k-.012, k+.012, .12, tall-.05)


def sombrilla(s, v, color, table=True, goods=GOODS, r=1.25):
    place = take(s, v, .8)
    if not place:
        return
    kit.umbrella(enseres, *place[:3], color, r, True, place[3])
    if table:
        skirt = (None, None, '3f5f86', 'd3cec0', '8c4038')[down(noise(s, 6)*5)]
        mesa(Q(enseres, *place), 0, .75, 1.5, .6, skirt, goods, heaps=5)
        f, u = Q(enseres, *place), rng.choice((-.55, .5))    # plastic stool
        f.box(cloth('a4473c'), u-.17, u+.17, -.62, -.28, .4, .44, foot=True)
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            f.box(cloth('a4473c'), u+i*.14-.018, u+i*.14+.018, -.45+j*.14-.018, -.45+j*.14+.018, 0, .4, top=False)


# West side, north to south.
chabola(33.2, 11.6, 3.4, 2, '5d5046', GOODS)
chabola(37.4, 11.8, 3.2, 2, '6b4a3c', GOODS, tarp='3d6f73')
sombrilla(91.5, 11.2, 'd9a03a'), sombrilla(103.3, 12, 'e07a2a'), sombrilla(114.6, 12.2, 'e07a2a'), sombrilla(110, 12.2, '3c7f9a')
sombrilla(133.2, 12.3, 'e07a2a'), sombrilla(137.6, 12.1, 'e07a2a', False)
quiosco(158.2, 9.2, '6f2b26', 3.1, 2.5, 2.5, '4a2a24')
sombrilla(152.6, 11.6, 'c8423a'), chabola(174.5, 11.9, 2.6, 1.6, '7a2f2a', GOODS, tarp='e4e1d8')
quiosco(180.3, 10.6, '6fa02e', 3, 2, 2.3, '5d8a28', '5c8527')
toldo(195.6, 9.4, '2f58a8', 3, 'blrf', 'd6d7d2', trim='6fb2d2')
quiosco(200.2, 9.6, '2f4137', 2.2, 1.6, 1.9, '27352d')
toldo(206.4, 9.3, '58aede', 2.9, 'r', '2c3f86')
chabola(216.6, 9.6, 3, 1.7, '9a6a4a', FRUIT, tarp='8fb59c')
sombrilla(219.8, 10.6, 'd8d4c6')
sombrilla(266, 13, '2f62b4'), toldo(271.3, 12.8, '4b7fb0', 2.6)
chabola(295.3, 9.9, 3.1, 2.1, '23509a', GOODS, tarp='3f7fb8')
toldo(314.6, 10, '2b3b9a', 3, 'l', 'd3d4cf'), sombrilla(320.5, 11.2, 'c8b04a')
chabola(342.6, 9.9, 3.3, 2.2, '2a62b0', FRUIT, tarp='2f6ec6')
toldo(349.3, 10, 'd8d9d4', 2.9, 'b', '3a6fb5', trim='c83b35'), toldo(357.4, 9.8, 'd0352d', 2.9, 'rf', '3b78c4')
toldo(386.5, 11, 'dcd9d0', 3), sombrilla(393, 11.3, 'd7d3c8')
chabola(415.5, 11.6, 3, 1.8, '6d5644', GOODS), sombrilla(421.5, 11.7, '2f62b4'), toldo(433, 11.6, '3a66b0', 2.8, 'b', 'd6d4cb')
sombrilla(441.5, 11.8, 'c8423a'), chabola(456, 12.2, 3, 1.8, '77583f', FRUIT, tarp='2f6ec6'), sombrilla(470.5, 11.6, '4f8a55'), toldo(476.5, 11.9, 'b9362e', 2.7)
# East side.
quiosco(48.8, -9, '24452f', 3, 1.6, 2.5, '1d3a27')
sombrilla(40, -9.5, 'b9362e'), sombrilla(81.4, -9.1, 'b9362e')
quiosco(105, -7.9, '24452f', 4.8, 2, 2.45, '8f8c84', '1d3a27'), chabola(111.2, -10, 3.4, 1.7, '4f4236', FRUIT)
chabola(128.6, -9.9, 3.2, 2, '33463b', GOODS, roof='4a4945')
sombrilla(144.8, -9, '2f62b4')
chabola(199.2, -8.2, 3, 1.5, '4a2f27', GOODS, tarp='7a4038')
chabola(217.2, -9.9, 3.1, 2.2, '5c4c3d', FRUIT, tarp='6f4a3b'), chabola(221.2, -9.9, 3.2, 2.2, '6b5441', FRUIT, tarp='2e3130')
chabola(229.8, -8.8, 3.6, 2.6, '39413b', FRUIT, tarp='26292a')
toldo(287.4, -9.9, 'c9c6bd', 2.6, 'b', '9b9a94'), sombrilla(292.5, -10.2, 'c8423a')
quiosco(308.9, -7, 'c4c0b4', 2.7, 1.9, 2.2, '8b877d', field='2f78a8')
chabola(317.3, -7, 2.8, 1.7, 'b9b8b2', GOODS, roof='b4b2ab')
chabola(386.3, -7.1, 3, 1.9, '4b3b33', GOODS), chabola(390.2, -7.2, 3.2, 1.9, '6f2f28', GOODS, roof='9a978f')
quiosco(401.3, -7, '8e3a30', 2.6, 1.9, 2.75, '6c2c25')
for s, board, roof in ((417.5, '6a4b38', '8c8880'), (427.3, '574a3f', '97948a'), (431.3, '80705c', '8c8880')):
    chabola(s, -7.3, 3.1, 1.9, board, GOODS, roof)
chabola(441.5, -7.3, 3.2, 2, '3d4a40', FRUIT), chabola(445.6, -7.4, 3.2, 2, '6d5644', FRUIT, tarp='2f5fae')
chabola(451.5, -7.4, 3.2, 2, '77684f', FRUIT), chabola(458.3, -7.4, 3, 1.9, 'b9b5a8', GOODS)
toldo(495.7, -7.3, 'cf3a2c', 2.9), sombrilla(499.7, -7.4, '4f8a55'), sombrilla(504.5, -7.3, '2f62b4'), sombrilla(509, -7.4, 'c8423a')
sombrilla(513, -7.5, '3c4b9a'), sombrilla(524.5, -7.6, 'c8423a'), sombrilla(529.5, -7.6, '2f62b4')

# Flower sellers where the pedestrian street starts.
flores, ramo = scene.part('Comercio', 'Near Flores'), Random(24)
for s, color, trim in ((471.4, 'd0a72c', '26292a'), (474.6, '2f58c8', 'b9c2d2'), (478.3, '26292a', None)):
    toldo(s, -7, color, 2.9, 'b', '5d6a72', trim=trim)
    for row, i in ((r, i) for r in range(3) for i in range(9)):    # towers of pails, three staggered rows
        u, v = s-1.36+.32*i+.16*(row % 2), -5.35-.32*row
        if abs(abs(u-s)-1.42) < .2 and abs(v+5.58) < .2:            # canopy leg
            continue
        x, z, h, a = spot(u+ramo.uniform(-.015, .015), v+ramo.uniform(-.015, .015))
        pails = ramo.choice((1, 2, 3, 3) if row == 0 else (3, 3, 2))
        rings, bands = [(.115, 0)], []
        for k in range(pails):
            code = cloth(ramo.choice(('d8d5c8', 'd8d5c8', 'c9c6ba', 'd4ad35', 'd4ad35', '3a66b0')))
            rings += [(.148, .34*(k+1)), (.115, .34*(k+1)+.004)]
            bands += [code, code]
        Q(flores, x, z, h, a).lathe(bands[:-1], rings[:-1], 6)
        for k in range(4):
            n = flora.heading(ramo.uniform(0, tau), ramo.uniform(.5, 1.3))
            c = x+ramo.uniform(-.1, .1), z+ramo.uniform(-.1, .1), h+.34*pails+.1+.09*k
            flora.card(flores, ('Foliage', ramo.choice(('c94b6a', 'e6c84a', 'e9e4da', '8a4aa0', 'cf3a34', '5f8a3c')), 'leaf'), ramo, c, n, .4)
rng.getrandbits(32*4393)                                # keeps the trees below where they were reviewed

# Fixed furniture -------------------------------------------------------------------------------------
def set_(make, s, v, r, **options):
    x, z, h, a = spot(s, v)
    if clear.take(x, z, r):
        make(muebles, x, z, h, a, **options)
        scene.counts[getattr(make, '__name__', 'pieza')] += 1


def bollard(part, x, z, h, a):
    """Square dark bollard, 1 m, with a chamfered cap."""
    f = Q(part, x, z, h, a)
    f.box(CONC, -.11, .11, -.11, .11, -.01, .015)
    f.box(metal('2b2a29'), -.065, .065, -.065, .065, .015, .95, top=False)
    lo, hi = [[(i*n, j*n, w) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for n, w in ((.065, .95), (.035, .99))]
    for i in range(4):
        f.face(metal('3a3937'), lo[i-1], lo[i], hi[i], hi[i-1])
    f.face(metal('3a3937'), *hi)


def hydrant(part, x, z, h, a):
    red = metal('b0392b')
    f = Q(part, x, z, h, a)
    f.lathe(red, [(.17, 0), (.17, .05), (.11, .07), (.11, .52), (.15, .55), (.14, .63), (.05, .74), (0, .77)], 8, cap=False)
    for axis_ in (1, -1):
        f.bend(red, [(axis_*.08, .42), (axis_*.2, .42)], .055, 6)
        f.facing(metal('8d2c21'), (0, axis_, 0), *[(.055*cos(tau*k/6), axis_*.2, .42+.055*sin(tau*k/6)) for k in range(6)])


def phone(part, x, z, h, a):
    f = Q(part, x, z, h, a)
    f.box(DARK, -.05, .05, -.05, .05, 0, 1)
    f.box(metal('2b57a0'), -.28, .28, -.2, .2, .95, 2.05, foot=True)
    f.panel(metal('1c2f52'), '+v', .212, -.21, .21, 1.1, 1.85)


def block(part, x, z, h, a):
    """Cast concrete cube with a thin sapling hole, left on the tiles."""
    f = Q(part, x, z, h, a)
    f.box(CONC, -.45, .45, -.27, .27, -.01, .46)
    f.flat(cloth('6b5b48'), [(-.3, -.15), (.3, -.15), (.3, .15), (-.3, .15)], .472)


def pylon(part, x, z, h, a):
    """Slim post with a blank rounded board on top."""
    f = Q(part, x, z, h, a)
    f.box(metal('2c2a2b'), -.06, .06, -.06, .06, 0, 2.6, top=False)
    f.prism(metal('2c2a2b'), [(.34*cos(tau*k/12), 3.5+(1 if sin(tau*k/12) > 0 else -1)*(.55+.34*abs(sin(tau*k/12)))) for k in range(12)], -.07, .07)
    for u, n in ((-.082, -1), (.082, 1)):
        f.facing(metal('b9b7b0'), (n, 0, 0), *[(u, .27*cos(tau*k/12), 3.5+(1 if sin(tau*k/12) > 0 else -1)*(.52+.27*abs(sin(tau*k/12)))) for k in range(12)])


def barrier(part, x, z, h, a):
    """White work barrier with a yellow band."""
    f = Q(part, x, z, h, a)
    for u in (-.7, .7):
        f.box(cloth('dcdad2'), u-.035, u+.035, -.03, .03, 0, 1.15)
        f.box(cloth('dcdad2'), u-.05, u+.05, -.28, .28, 0, .06)
    for w in (.45, .92):
        f.box(cloth('d8b92f'), -.72, .72, -.045, -.03, w, w+.1, foot=True)


def signal(part, x, z, h, a, red_foot=False):
    """Post-mounted signal with a second head for walkers."""
    f = Q(part, x, z, h, a)
    pole = metal('a3a7a6')
    f.lathe([metal('a8352b') if red_foot else pole, pole], [(.085, 0), (.08, .9), (.07, 4.9)], 6)
    f.box(DARK, .0, .3, -.03, .03, 4.3, 4.36, foot=True)
    f.box(BLACK, .2, .52, -.17, .17, 3.75, 4.75, foot=True)
    for i, code in enumerate(('2fd47a', 'b07a18', 'c43028')):
        c = 3.94+.3*i
        f.facing(metal(code), (-1, 0, 0), *[(.19, .1*cos(tau*k/8), c+.1*sin(tau*k/8)) for k in range(8)])
        f.box(BLACK, .06, .2, -.12, .12, c+.11, c+.125, foot=True)
    f.box(BLACK, -.16, .16, .09, .27, 2.3, 2.85, foot=True)


def sack(part, x, z, h, a):
    """Tied white refuse bag."""
    f, k = Q(part, x, z, h, a), rng.uniform(.8, 1.15)
    f.lathe([cloth('bdbbb4'), cloth('cfcdc6'), cloth('c9c7c0'), cloth('bdbbb4')], [(.22*k, 0), (.29*k, .13*k), (.23*k, .29*k), (.05, .38*k), (.09, .46*k)], 9)


def crates(part, x, z, h, a):
    f = Q(part, x, z, h, a)
    for u, v, w, code in ((0, 0, 0, '2f7f3f'), (0, 0, .3, 'b3372b'), (.62, .05, 0, '26282a'), (.6, .05, .3, '2f7f3f'), (.05, .03, .6, '2f7f3f')):
        f.box(cloth(code), u-.28, u+.28, v-.19, v+.19, w+.01, w+.28, foot=True)


bolsas = [(-1, 268.9, 1.7), (1, 197.5, 1.1), (1, 160.9, 1.2), (-1, 303, 1.7), (-1, 383.2, 1.2), (-1, 424.2, .9), (-1, 424.8, 1.2), (-1, 422.9, 1.1), (1, 298.6, 1.3),
          (1, 139.4, .9), (-1, 131.6, .9), (1, 389.5, .9), (-1, 435.3, 1), (1, 447.7, 1)]
for s in [176.5+2.2*i for i in range(17)]+[150.5, 152.7, 154.9]+[251.5, 253.7]+[271+2.4*i for i in range(6)]:
    set_(bollard, s, EAST(s)-.75, .25)
for s in (239.6, 241.8, 244, 252.2, 254.4):
    set_(bollard, s, WEST(s)+1.2, .25)
set_(hydrant, 139.4, EAST(139)-.95, .35), set_(hydrant, 402.5, WEST(402)+1, .35), set_(hydrant, 479.5, WEST(479)+.9, .35)
for s in (261, 262.3, 263.6):
    set_(phone, s, 10.6, .4)
set_(block, 101.3, 6.3, .5), set_(block, 118.9, 6.3, .5), set_(block, 145.5, -7.1, .5)
set_(pylon, 96.6, -7.9, .4)
for s, v in ((379, 7.4), (381.5, 7.3), (384, 7.4), (388.3, 7.3), (391, 8.6)):
    set_(barrier, s, v, .6)
set_(signal, 232, 7.1, .4, red_foot=True), set_(signal, 232, -5.9, .4), set_(signal, 255.6, -5.1, .4), set_(signal, 255.9, 7.2, .4)
x, z, h, a = spot(4.2, 6.2)
kit.traffic_signal(postes, x, z, h, a, 4.2)
for k in (-5.6, 5.9):
    (x, z), a = C26.at(50, k)
    kit.traffic_signal(postes, x, z, acera(x, z), a if k < 0 else (-a[0], -a[1]), 3.4)
for s, v, shape, color in ((212, 6.3, 'square', 'd9d7cf'), (244.6, 7.6, 'round', 'c9ccc8'), (291.5, 7.3, 'square', 'd9d7cf'), (327, 7.3, 'square', 'd9d7cf'), (78.5, 6.6, 'round', 'b5342b'),
                           (161.8, -5.8, 'round', 'b5342b'), (368.3, -8.2, 'round', 'b8b6ae'), (395.9, 7.4, 'round', 'b5342b'), (426, 7.2, 'square', 'd9d7cf'),
                           (508, 7, 'square', 'd9d7cf'), (522, 7, 'square', 'd9d7cf'), (110, -5.7, 'square', 'd9d7cf'), (458, -5.1, 'square', 'd9d7cf')):
    set_(kit.sign_post, s, v, .3, color=color, shape=shape)
for s, v in ((66, 8.4), (117, 7.5), (176.6, 7.1), (224, 7), (281.6, 8), (335.5, -5.2), (356, 8.2), (404, 8.5), (453, 8), (500.5, 7.1), (532.5, 7), (158.9, -6), (252, -6.4), (295, -5.4), (105, -5.8), (486.3, 8)):
    set_(kit.bin, s, v, .35, color=('5d7a63', '8e9294', '35507d')[down(noise(s, 2)*3)])
for side, s, d in bolsas:
    set_(sack, s, edge(side, s)+side*d, .22)
for s, v in ((226, -7), (214.8, -7.3), (236.9, -8.3), (215.7, 8), (447.9, -5.8), (450, -5.7), (460.5, -5.9), (341, 8), (55, 12.5)):
    set_(crates, s, v, .5)
for s, v, color in ((325, -9.4, 'a53529'), (328.5, -9.6, '6d4438'), (332.3, -9.3, 'a53529'), (98.3, 11.9, '4a6f45'), (283, 11.6, 'c9c5b8'), (77.6, -9.2, 'd0662c'), (351.4, 10.9, 'c9c5b8')):
    set_(kit.cafe_table, s, v, .85, color=color, seats=3)
for s, v, r in ((196.4, -7.5, .55), (194.9, -7.5, .5), (236.5, 9.8, .5), (224.4, 9.9, .5), (286, 11.9, .45), (375, 11.8, .5)):
    x, z, h, a = spot(s, v)
    if clear.take(x, z, r):
        kit.planter(muebles, x, z, h, r, .55, ('6e6a62', 'a9a69d')[s > 200], a)
        (flora.shrub if r > .48 else flora.sansevieria)(scene, muebles, x, z, h+.5, rng.uniform(.8, 1.1))
        scene.counts['jardineras'] += 1

# Teal boundary board and mesh fence of the car park south of Calle 28.
vallas = scene.part('Mobiliario', 'Mid Vallas')
x, z, h, a = spot(138.6, -11.55)
f = Q(vallas, x, z, h, a)
f.box(metal('1e8f96'), -3.7, 3.7, -.05, .05, .22, 2.75, foot=True)
g = Q(muebles, x, z, h, a)
for u in (-3.1, 0, 3.1):
    g.box(DARK, u-.04, u+.04, -.14, -.05, -.02, 2.7)
g.panel(metal('d9dcda'), '+v', .062, -2.75, -1.35, .75, 2.1)
g.panel(metal('2aa0a6'), '+v', .062, -.9, 3.3, 1.1, 1.9)
mesh = [(s, *spot(s, -11.6)) for s in (124.5, 127.6, 130.7, 133.8)]
for s, x, z, h, a in mesh:
    Q(muebles, x, z, h, a).box(GREY, -.025, .025, -.025, .025, 0, 2.3)
for w in (.15, 1.2, 2.25):
    muebles.tube(GREY, [(x, z, h+w) for _, x, z, h, _ in mesh], .014, 3)
# Patchwork wall where the plaza building starts: plain colour fields.
for i in range(9):
    for j in range(4):
        x, z, h, a = spot(494.3+.55*i, -9.28)
        Q(vallas, x, z, h, a).panel(cloth(('d0b02d', '2f7d48', '2b4f9c', 'b8382e')[(i+2*j+(i*j) % 3) % 4]), '+v', 0, -.275, .275, .04+.6*j, .04+.6*(j+1))

# Market fence, mapped line, painted sheet panels on a low wall.
(x0, z0), (x1, z1) = points('w1488716002')[:2]
d = axis((x0, z0), (x1, z1))
fence = scene.part('Comercio', 'Mid Cerca del mercado')
length = (777-z0)/d[1]
back = -d[0], -d[1]                                   # local +v looks at the avenue
run, k = .2, 0
PAINT = (('2c55a6', 7.5), ('d6ab2e', 3), ('4b9a50', 3), ('7a478f', 3.2), ('d6ab2e', 3), ('c2572c', 3), ('2c55a6', 4.5), ('4b9a50', 3), ('b8382e', 3), ('d6ab2e', 3), ('2c55a6', 9))
while run < length-.3:
    color, size = PAINT[k % len(PAINT)]
    size = min(size, length-run)
    (x, z) = shift((x0, z0), d, run+size/2)
    h = min(ground(*shift((x0, z0), d, run+t)) for t in (0, size))+WALK
    f = Q(fence, x, z, h, back)
    f.box(PALE, -size/2, size/2, -.1, .1, -.5, .62)
    n = max(4, round(size/.24))
    for i in range(n):
        u, w = -size/2+.06+(size-.12)*i/n, -size/2+.06+(size-.12)*(i+1)/n
        p, q = (.05, .0) if i % 2 else (0, .05)
        f.facing(metal(color), (0, 1, 0), (u, p, .62), (w, q, .62), (w, q, 2.35), (u, p, 2.35))
    f.panel(metal(color), '-v', -.02, -size/2+.06, size/2-.06, .62, 2.35)
    for u in (-size/2, size/2-.06):
        f.box(metal('6e7274'), u, u+.06, -.05, .07, .62, 2.42)
    f.box(metal('6e7274'), -size/2, size/2, -.05, .07, 2.35, 2.42, foot=True)
    run, k = run+size, k+1
x, z = shift((x0, z0), d, -.9)
h = ground(x, z)+WALK
f = Q(fence, x, z, h, back)
orange = metal('c2561f')
for u in (-1, 1):
    f.box(orange, u-.07, u+.07, -.07, .07, -.1, 3.1)
for w in (.1, 1.2, 2.3):
    f.box(orange, -.93, .93, -.03, .03, w, w+.06, foot=True)
for i in range(7):
    f.box(orange, -.8+.267*i-.02, -.8+.267*i+.02, -.02, .02, .16, 2.3)
f.box(cloth('dcd8cb'), -2.2, 2.2, -.1, .1, 3.1, 4.35, foot=True)
f.panel(cloth('b8402f'), '+v', .112, -2.1, 2.1, 3.15, 3.32)
f.panel(cloth('d8a73a'), '+v', .112, -2.1, 2.1, 4.12, 4.3)

# Drains, covers and broken slabs ----------------------------------------------------------------------
tapas = scene.part('Suelo', 'Near Tapas y sumideros')
for side, s, v, n in PAD:
    (x, z), a = AV.at(s, v)
    kit.manhole(tapas, x, z, calzada(x, z)+.004, a, .48 if n > 1 else .42)
for s, v in ((88, -1.2), (134, .6), (222, -.4), (246, 1.3), (283, 2.6), (346, 1.6), (404, 1), (449, 1.3), (487, .8), (523, -.6), (68, .2)):
    (x, z), a = AV.at(s, v)
    kit.manhole(tapas, x, z, calzada(x, z)+.004, a, .36)
for s in (16, 40, 64, 81, 121, 170, 210, 228, 269, 308, 330.5, 361, 397, 413, 452, 483, 503, 534):
    for side in (-1, 1):
        if noise(s, side) < .72:
            (x, z), a = AV.at(s, edge(side, s)-side*.3)
            if road.contains(Point(x, z).buffer(.3)):
                kit.drain(tapas, x, z, calzada(x, z)+.003, a, 1, .46)
                x, z, h, a = spot(s, edge(side, s)+side*.02)
                g = Q(tapas, x, z, calzada(x, z), a)
                g.panel(BLACK, '+v', .034, -.55, .55, .015, .11)
for side, s, v in PLACAS:
    x, z, h, a = spot(s, v)
    f = Q(tapas, x, z, h, a)
    n = .36+.12*noise(s, 3)
    f.flat(cloth('57524b'), [(-n-.04, -n-.04), (n+.04, -n-.04), (n+.04, n+.04), (-n-.04, n+.04)], .013)
    f.flat(metal('6c6a64') if noise(s, 9) < .6 else cloth('8d887c'), [(-n, -n), (n, -n), (n, n), (-n, n)], .026)


def rubble(s, v, n, reach, tone_=('9a9488', '857f73', 'b0a99b', '9a6e5c')):
    for _ in range(n):
        x, z, h, a = spot(s+rng.uniform(-reach, reach), v+rng.uniform(-.5, .5))
        t = rng.uniform(0, tau)
        u, w, thick = rng.uniform(.1, .34), rng.uniform(.08, .22), rng.uniform(.04, .09)
        lean = rng.uniform(-.09, .12)
        flat = [shift((x, z), (cos(t), sin(t)), i*u, j*w) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        tapas.solid(cloth(rng.choice(tone_)), [(*p, h-.04+max(0, lean*k)) for p, k in zip(flat, (0, 1, 1, 0))],
                    [(*p, h+thick+max(0, lean*k)) for p, k in zip(flat, (0, 1, 1, 0))], foot=False)


rubble(267.2, -5.6, 26, 1.7), rubble(383.5, 7.7, 30, 3.2), rubble(343.5, -4.9, 12, 2.2), rubble(426, -5.2, 12, 2), rubble(388, -5, 9, 1.6), rubble(311.5, -5.5, 9, 1.4)
for s, v, n, m, lift in ((304.3, -7.2, 1.25, .8, .27), (358.4, -7.6, 1.5, .7, .07), (360.6, -8.6, 1.3, .9, .1), (382, 9.4, 1.1, .8, .08), (385.5, 9.1, 1, .7, .12)):
    x, z, h, a = spot(s, v)
    flat = [shift((x, z), a, i*n*k, j*m*k) for i, j, k in ((-1, -1, 1), (.3, -1, .95), (1, -.6, 1.05), (.95, .9, 1), (-.2, 1.05, 1), (-1, .7, .95))]
    tapas.solid(cloth('9f9a8e'), [(*p, h-.05) for p in flat], [(*p, h+lift*(.55+.45*i/5)) for i, p in enumerate(flat)], foot=False)

# Planting ---------------------------------------------------------------------------------------------
number = 0


def plant(kind, x, z, h, **options):
    global number
    number += 1
    near, core = scene.part('Arbolado', f'Near Copa {number:02}'), scene.part('Arbolado', f'Mid Tronco {number:02}')
    kind(scene, near, core, x, z, h-.04, **options)
    scene.counts[kind.__name__] += 1


def sapling(scene, near, core, x, z, h, tall):
    """Street tree planted a few years ago: wand stem, thin branches and loose layered leaves."""
    turn, root = rng.uniform(0, tau), (x, z, h)
    lean = flora.heading(turn, 0)
    top = flora.add(root, (lean, .12*tall), (flora.UP, tall*.8))
    bark = ('Foliage', '8a7d68', 'bark')
    flora.limb(core, bark, [flora.add(root, (flora.UP, -.1)), flora.add(root, (lean, .03*tall), (flora.UP, tall*.4)), top], [.045, .032, .014], 5)
    for i in range(5+round(tall)):
        a, t = turn+i*2.4, .5+.5*((i+.5)/(5+round(tall)))
        base = flora.add(root, (lean, .12*tall*t), (flora.UP, tall*.8*t))
        out = tall*.3*(1.15-.5*t)
        tip = flora.add(base, (flora.heading(a, 0), out), (flora.UP, .16*tall*t))
        flora.limb(near, bark, [base, tip], [.012, .006], 3)
        for reach, size in ((.45, .95), (.85, 1.15)):
            c = flora.add(base, (flora.heading(a, 0), out*reach), (flora.UP, .16*tall*t*reach+.05))
            n = flora.unit(flora.add(flora.heading(a, .5), (flora.UP, 1.1)))
            flora.card(near, ('Foliage', rng.choice(('7d9c3f', '8fae4a', '6b8a38')), 'feather'), rng, c, n, size*.42*tall**.55)


for s, v, tall, shape in pits:
    (x, z), _ = AV.at(s, v)
    plant(sapling, x, z, acera(x, z), tall=tall)
c28 = SIDES['28'][0]
for t, v, tall, wide in ((19.5, -5.9, 6.9, 2.5), (24.6, -6, 6.2, 2.3), (30.4, -5.9, 7.2, 2.5)):
    (x, z), _ = c28.at(t, v)
    plant(flora.broad_tree, x, z, acera(x, z), height=tall, spread=wide)
for s, v, tall, wide in ((137, -24, 8.2, 3.7), (131, -19.5, 6.6, 3)):           # behind the car park board
    (x, z), _ = AV.at(s, v)
    plant(flora.broad_tree, x, z, ground(x, z), height=tall, spread=wide)
hierba = scene.part('Arbolado', 'Near Hierba')
green = merge(*[g for k, g in bare if k == 'g'])
flora.tufts(scene, hierba, green.buffer(-.04), low, 9, .15)
flora.tufts(scene, hierba, merge(*[g for k, g in bare if k == 's']).buffer(-.1), low, 1.3, .12)
flora.tufts(scene, hierba, AV.cut(lambda s: EAST(s)+.02, lambda s: EAST(s)+.22, 12, 69), calzada, 4.5, .17)
flora.tufts(scene, hierba, merge(*[AV.cut(lambda s, k=k: edge(k, s)+k*.2, lambda s, k=k: edge(k, s)+k*.42, 76, END) for k in (-1, 1)]).intersection(paved.buffer(-.05)),
            acera, .55, .11)
flora.tufts(scene, hierba, merge(bank.buffer(-.3)), lambda x, z: ground(x, z)+.1, .5, .22)
for kind, g in bare:
    if kind == 'g' and g.area > 2.6 and noise(g.area, 3) < .5:
        p = g.centroid
        flora.spider(scene, hierba, p.x, p.y, low(p.x, p.y), .4)

scene.build('Avenida Central between Calle 29 and Calle 24, Calidonia: roadway, aceras, young trees, lights and street trade', 115000, 5000)
