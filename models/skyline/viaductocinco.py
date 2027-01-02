# SPDX-License-Identifier: GPL-3.0-or-later
"""Calidonia · Viaducto de la Avenida Balboa sobre la Plaza 5 de Mayo.

Two decks of precast girders on single piers, with the ramps to Avenida de los
Mártires and Avenida Omar Torrijos Herrera in the west, and the descent to
Avenida Balboa and the Cinta Costera in the east.

Mapped (OpenStreetMap): the eighteen centre lines, their direction and lane
counts, and the streets the piers keep clear of.
From open street photos: two lanes and narrow shoulders per deck, the yellow
inner line, concrete barriers with joints, Y-shaped light masts on the median,
girders on deep caps, single piers under both decks along Calle 23 Este and
paired columns to the west, and a signed clearance of 5.50 m. In the east, one
closed median barrier down to the ground, and a third, stained ramp beside the
deck at much the same height, with one-armed masts on its outer side.
Estimated: every dimension in metres, the vertical profile, pier spacing where
no photo shows it, girder sections, walls, islands and drains. The two axes are
moved up to 1.3 m apart where the mapped lines are closer than two decks.

Two places differ from the site or from the map:
- The one-lane ramp is mapped as a bridge only from (-2005, 1130) to
  (-1897, 1169). Its height above Avenida Balboa needs more length than that, so
  it also covers parts of w556870432 and w82106833, between retaining walls.
- The avenues under the western ramps are not in a cut in this terrain, so the
  ramps climb at about 10 % and clear them by less than 5.5 m.
"""
from bisect import bisect_right
from math import ceil, dist, exp, hypot
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point  # noqa: E402
from shapely.ops import substring  # noqa: E402

from street_kit import Scene, newell, shift, smooth  # noqa: E402

scene = Scene(__file__, 1603)
rng = scene.rng
ground = scene.ground

ASPHALT, SHOULDER, TRACK = (('Ground', c, 'asphalt') for c in ('4d4d4e', '57554f', '474748'))
WHITE, YELLOW, GRATE = ('Ground', 'e2dfd4', 'plain'), ('Ground', 'd9a22f', 'plain'), ('Ground', '33322f', 'grate')
CONCRETE, CAP, PIER, GIRDER, SOFFIT = (('Concrete', c) for c in ('b3ad9f', 'aaa497', 'a8a295', 'a19b8f', '8f8a7f'))
PANELS = [('Concrete', c) for c in ('b9b3a4', 'b1ab9c', 'aba595', 'b5ae9d', 'a7a293')]
MOULD = [('Concrete', c) for c in ('a59f8f', '918c7e', '9b9585', '87826f')]   # the eastern ramp is the most stained
STAIN, STAIN2, JOINT, GRIME = (('Concrete', c) for c in ('9c9688', 'a59f90', '55524b', '7d796f'))
KERB = ('Concrete', 'c9a13b')               # worn yellow paint
MAST, LAMP, STEEL, PIPE = (('Metal', c) for c in ('dcddd8', '5c6063', '3c3d3e', 'c9c8c1'))

SLAB, GAP = .27, .3                       # deck slab with asphalt, clear gap between the decks
RAIL, THICK, PANEL = .86, .4, 4           # barrier height, thickness and joint spacing
DEEP, SHALLOW = 1.35, 1.1                 # girder depth of the main decks and the ramps


# Axes ------------------------------------------------------------------------
def osm(*refs):
    points = []
    for ref in refs:
        points += [tuple(p) for p in scene.data[ref]['points'][bool(points):]]
    return LineString(points)


def soften(values, sigma, pin=True):
    """Gaussian smoothing of samples one unit apart. pin keeps both ends."""
    reach, n = int(3*sigma), len(values)-1
    kernel = [exp(-(i/sigma)**2/2) for i in range(-reach, reach+1)]
    total = sum(kernel)

    def sample(i):
        if 0 <= i <= n:
            return values[i]
        edge = 0 if i < 0 else n
        mirror = values[min(n, max(0, 2*edge-i))]
        return 2*values[edge]-mirror if pin else mirror
    return [sum(k*sample(i+j-reach) for j, k in enumerate(kernel))/total for i in range(n+1)]


class Axis:
    """Smooth alignment sampled about every metre. Stations follow the traffic."""
    def __init__(self, line, sigma=7):
        n = ceil(line.length)
        pts = [line.interpolate(line.length*i/n).coords[0] for i in range(n+1)]
        self.fit(list(zip(*[soften([p[k] for p in pts], sigma) for k in (0, 1)])))

    def fit(self, pts):
        self.pts, self.s = pts, [0]
        for p, q in zip(pts, pts[1:]):
            self.s.append(self.s[-1]+dist(p, q))
        self.length, self.line = self.s[-1], LineString(pts)
        self.dirs = []
        for i in range(len(pts)):
            p, q = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]
            self.dirs.append(((q[0]-p[0])/dist(p, q), (q[1]-p[1])/dist(p, q)))

    def spot(self, s):
        i = min(len(self.s)-2, max(0, bisect_right(self.s, s)-1))
        return i, min(1, max(0, (s-self.s[i])/(self.s[i+1]-self.s[i])))

    def way(self, s):
        i, t = self.spot(s)
        a = [self.dirs[i][k]*(1-t)+self.dirs[i+1][k]*t for k in (0, 1)]
        size = hypot(*a)
        return a[0]/size, a[1]/size

    def at(self, s, v=0):
        """Point at a station, v metres to the right of the traffic."""
        i, t = self.spot(s)
        p, q = self.pts[i], self.pts[i+1]
        return shift((p[0]*(1-t)+q[0]*t, p[1]*(1-t)+q[1]*t), self.way(s), 0, v)

    def find(self, p):
        """Station and offset to the right of a point."""
        s = self.line.project(Point(p))
        q, a = self.at(s), self.way(s)
        return s, (p[1]-q[1])*a[0]-(p[0]-q[0])*a[1]

    def apart(self, other, clear, sigma=9):
        """Move to the right until the other axis is clear metres away."""
        push = soften([max(0, clear-other.line.distance(Point(p)))*.55 for p in self.pts], sigma, False)
        self.fit([shift(p, a, 0, e) for p, a, e in zip(self.pts, self.dirs, push)])


INNER, OUTER = 3.65, 4.05                 # axis to barrier foot, two lanes
CLEAR = 2*(INNER+THICK)+GAP


def table(rows):
    """Piecewise linear function of a station."""
    def value(s):
        if s <= rows[0][0]:
            return rows[0][1]
        for (a, u), (b, w) in zip(rows, rows[1:]):
            if s <= b:
                return u+(w-u)*(s-a)/(b-a)
        return rows[-1][1]
    return value


class Deck:
    """One deck. levels are (mapped station, asphalt height). walls are the
    stations of its abutments. left and right give the barrier foot."""
    def __init__(self, line, levels, left, right, walls, depth, ribbons):
        self.axis, self.mapped, self.levels = Axis(line), line, levels
        self.left, self.right, self.walls = table(left), table(right), walls
        self.depth, self.ribbons, self.supports = depth, ribbons, []
        self.start = 0

    def settle(self, tie=None, inside=7, outside=12, free=0):
        """Fit the vertical curves. tie is the deck that runs beside this one."""
        ax = self.axis
        self.end = ax.length
        rows = [(ax.find(self.mapped.interpolate(s).coords[0])[0], y) for s, y in self.levels]
        n = ceil(ax.length)
        heights = soften([table(rows)(ax.length*i/n) for i in range(n+1)], 7)
        if tie:
            for i in range(n+1):
                s = ax.length*i/n
                t, v = tie.axis.find(ax.at(s))
                w = smooth((outside-abs(v))/(outside-inside))*smooth((s-free)/25)
                heights[i] += (tie.height(t)-heights[i])*w
        self.heights, self.stops = heights, None

    def height(self, s):
        n = len(self.heights)-1
        i = min(n-1, max(0, int(s/self.axis.length*n)))
        t = min(1, max(0, s/self.axis.length*n-i))
        return self.heights[i]*(1-t)+self.heights[i+1]*t

    def curve(self, s, v):
        """Design height. The last metres twist to the draped ribbon that follows."""
        h = self.height(s)
        for edge, width in zip((0, self.axis.length), self.ribbons):
            if width and abs(s-edge) < 9:
                h += (ground(*self.axis.at(s, v))+.32+.015*width-h)*smooth(1-abs(s-edge)/9)
        return h

    def level(self, s, v=0):
        """Height of the built asphalt, straight between ribs."""
        i = min(len(self.stops)-2, max(0, bisect_right(self.stops, s)-1))
        a, b = self.stops[i:i+2]
        t = min(1, max(0, (s-a)/(b-a)))
        return self.curve(a, v)*(1-t)+self.curve(b, v)*t

    def xyz(self, s, v, dy=0):
        return (*self.axis.at(s, v), self.level(s, v)+dy)

    def ribs(self, a, b, slack=.045, step=12, keys=()):
        """Stations from a to b, closer where the deck bends in plan or profile."""
        a, b = max(a, self.start), min(b, self.end)
        keys = sorted({a, b, *[k for k in keys if a+.3 < k < b-.3]})
        out = [a]
        for s, t in zip(keys, keys[1:]):
            while s < t-1e-6:
                size = step
                while size > 2:
                    p, q = self.axis.way(s), self.axis.way(min(t, s+size))
                    sag = abs(self.height(s+size/2)-(self.height(s)+self.height(s+size))/2)
                    if dist(p, q)*size/8 < slack and sag < .02:
                        break
                    size *= .8
                for edge, width in zip((0, self.axis.length), self.ribbons):
                    if width and abs(s+size/2-edge) < 10+size/2:
                        size = min(size, 1.8)
                s = t if t-s < size*1.25 else s+size
                out.append(s)
        return out


A = Deck(osm('w82106828', 'w556860658', 'w556860657', 'w556864949', 'w556864946', 'w74465919', 'w556866335'),
         [(0, 15.91), (10, 16.3), (54, 20.7), (75, 21.3), (110, 21.1), (150, 20.6), (218, 19.7), (283, 17.9),
          (303, 17.45), (353, 16.65), (403, 16), (453, 15.5), (508, 15), (588, 14.35), (690, 13.5), (760, 13),
          (783, 12.5), (892, 3.5), (902.6, 2.92)],
         [(0, -3), (25, -3.5), (150, -3.5), (185, -INNER)], [(0, 3), (25, 3.5), (150, 3.5), (200, OUTER)],
         (37, 833), DEEP, (6, 13))
B = Deck(osm('w82106820', 'w556866332', 'w384071175', 'w556864951', 'w556864950', 'w556860656', 'w556860655', 'w82106827'),
         [(0, 3.02), (12, 3.6), (116, 12.5), (140, 13), (210, 13.5), (307, 14.35), (384, 15), (441, 15.5), (489, 16),
          (540, 16.65), (595, 17.45), (615, 17.9), (651, 18.9), (686, 19.5), (716, 19.3), (826, 14.8), (839.9, 14.37)],
         [(0, -INNER)], [(0, OUTER), (691, OUTER), (756, 3)], (71, 786), DEEP, (13, 13))
R = Deck(osm('w337459694'), [(0, 16.51), (30, 17.3), (112, 20.2), (150, 20.6), (159.3, 20.5)],
         [(0, -2.4)], [(0, 2.6)], (82, 159), SHALLOW, (6, 0))
D = Deck(osm('w556858944'), [(0, 19.5), (50, 20), (100, 20.5), (150, 20.7), (168, 20.25), (213, 15.75), (223.9, 15.21)],
         [(0, -2.5)], [(0, 2.6)], (0, 186), SHALLOW, (0, 6))
# The ramp to the Cinta Costera starts and ends on top of 6 m ribbons that go on
# under it: drape width 8 lifts both ends 3 cm above them.
E = Deck(substring(osm('w556870432', 'w556870431', 'w82106833'), 44, 304),
         [(0, 6.36), (10, 6.95), (96, 12.2), (104, 12.45), (124, 12.45), (132, 12.2), (251, 3.3), (260, 2.64)],
         [(0, -2.65)], [(0, 2.65)], (48, 164), SHALLOW, (8, 8))
# Keep its wall off the edge of Calle 23 Este.
E.axis.fit([shift(p, a, 0, -.35*smooth((s-15)/20)*smooth((E.axis.length-s)/40))
            for p, a, s in zip(E.axis.pts, E.axis.dirs, E.axis.s)])
DECKS = dict(A=A, B=B, R=R, D=D, E=E)
for _ in range(4):
    A.axis.apart(B.axis, CLEAR+.05)
    B.axis.apart(A.axis, CLEAR+.05)
B.walls = (B.axis.find(A.axis.at(A.walls[1]))[0], B.walls[1])
A.settle()
B.settle(A, 9.6, 13, 20)
R.settle(A)
D.settle(B)
E.settle()

# Piers -----------------------------------------------------------------------
# Decks they carry, columns in project metres, column size across and along the road.
PIERS = [('AB', [p], 2.1, 2.3) for p in (
    (-2297.7, 846), (-2264.5, 859.2), (-2243, 869), (-2219.8, 889.1), (-2205, 909.8), (-2191.4, 930.8),
    (-2177.8, 951.8), (-2164.1, 972.6), (-2150.3, 993.7), (-2136.3, 1014.4), (-2122.1, 1034.8), (-2108, 1055),
    (-2092, 1073.3), (-2072.1, 1086.6), (-2049.4, 1096.9), (-2029.9, 1104.6), (-2007.8, 1114.1), (-1988.1, 1122.6),
    (-1967.3, 1131.1), (-1920.6, 1149.1), (-1899.4, 1152.6))]+[
    ('AB', [(-1946.9, 1139.2)], 1.7, 1.9), ('E', [(-1979.6, 1140.9)], 1.3, 1.3), ('E', [(-1952.6, 1152.1)], 1.2, 1.2),
    ('E', [(-1927.8, 1161.9)], 1.3, 1.3),
    ('R', [(-2409.1, 733.7)], 1.5, 1.4), ('RA', [(-2385.3, 755.4)], 1.5, 1.7), ('A', [(-2373.8, 780.8)], 1.5, 1.5),
    ('A', [(-2358.2, 805.3), (-2361.9, 807.8)], 1.2, 1.2), ('A', [(-2341.4, 830.7)], 1.6, 1.6),
    ('A', [(-2317.2, 835.1), (-2322.8, 845.6)], 1.2, 1.3), ('A', [(-2435.5, 693.7)], 1.5, 1.4),
    ('A', [(-2413.5, 705.2)], 1.5, 1.4), ('A', [(-2398.6, 720)], 1.5, 1.5), ('B', [(-2325.7, 828.5)], 1.6, 1.9),
    ('B', [(-2344, 803.9)], 1.3, 1.9), ('BD', [(-2348.5, 771.9), (-2357.8, 776.9)], 1.2, 1.3),
    ('B', [(-2359, 745)], 1.2, 1.5), ('B', [(-2368.5, 718.6)], 1.2, 1.4), ('D', [(-2369.7, 749.3)], 1.2, 1.4),
    ('D', [(-2383.9, 716.2)], 1.2, 1.4), ('D', [(-2395.9, 700.7)], 1.2, 1.4), ('D', [(-2415.6, 684.2)], 1.2, 1.4),
    ('D', [(-2435, 676.1)], 1.2, 1.4)]


def bent(names, columns):
    """Middle, unit vector to the right along the cap, and station of each deck."""
    c = tuple(sum(p[k] for p in columns)/len(columns) for k in (0, 1))
    axis = DECKS[names[0]].axis
    d = axis.way(axis.find(c)[0])
    a = -d[1], d[0]
    if len(columns) > 1:
        size = dist(*columns)
        b = (columns[1][0]-columns[0][0])/size, (columns[1][1]-columns[0][1])/size
        a = b if a[0]*b[0]+a[1]*b[1] > 0 else (-b[0], -b[1])
    ray = LineString([shift(c, a, -18), shift(c, a, 18)])
    hits = {n: ray.intersection(DECKS[n].axis.line) for n in names}
    near = {n: min(getattr(h, 'geoms', [h]), key=lambda g: g.distance(Point(c))) for n, h in hits.items()}
    return c, a, {n: DECKS[n].axis.find(g.coords[0])[0] for n, g in near.items()}


BENTS = [(names, columns, across, along, *bent(names, columns)) for names, columns, across, along in PIERS]
for names, *_, where in BENTS:
    for n, s in where.items():
        DECKS[n].supports.append(s)
WEST, EAST = (next(b[-1] for b in BENTS if b[0] == n) for n in ('RA', 'BD'))

# The third lane of the western ramp tapers off after the merge. The eastern
# ramp leaves from a deck that widens before it.
R.end, D.start = WEST['R'], EAST['D']
R.walls, D.walls = (82, R.end), (D.start, 186)
wide = A.axis.find(R.axis.at(R.end, 2.6))[1]
split = B.axis.find(D.axis.at(D.start, -2.5))[1]
single, double = A.right, B.left
A.right = lambda s: single(s) if s < WEST['A'] else max(single(s), wide+(OUTER-wide)*smooth((s-WEST['A'])/48))
B.left = lambda s: -2.3 if s > EAST['B'] else double(s)+(split+INNER)*smooth((s-EAST['B']+42)/42)



def inner(deck, other, weight):
    """East of Calle 23 Este both inner barriers move together into one median."""
    plain = deck.left

    def left(s):
        w = weight(s)
        room = abs(other.axis.find(deck.axis.at(s))[1])/2-THICK-.03 if w else INNER
        return plain(s)-w*min(.9, max(0, room-INNER))
    return left


turn = B.axis.find(A.axis.at(712))[0]
A.left, B.left = inner(A, B, lambda s: smooth((s-712)/30)), inner(B, A, lambda s: smooth((turn-s)/30))


def share(deck, side, other, own, stations):
    """Close the gore: the deck reaches its neighbour until there is room for two barriers."""
    def room(s):
        t, v = other.axis.find(deck.axis.at(s))
        # Past the shared pier the neighbour is already one wide deck.
        t = min(t, WEST['A']-.01) if deck is R else max(t, EAST['B']+.01)
        return abs(v)-abs((other.right if v > 0 else other.left)(t))
    nose = next(s for s in stations if room(s) > own+2*THICK+.06)
    sign = -1 if side == 'left' else 1
    early = deck is D
    setattr(deck, side, lambda s: sign*(room(s) if (s < nose) == early else own))
    return nose, other.axis.find(deck.axis.at(nose))[0]


NOSE_R, NOSE_A = share(R, 'left', A, 2.4, [R.end-i*.5 for i in range(200)])
NOSE_D, NOSE_B = share(D, 'right', B, 2.6, [D.start+i*.5 for i in range(200)])
for deck, keys in ((A, [WEST['A'], NOSE_A]), (B, [EAST['B'], EAST['B']+.05, NOSE_B]), (R, [NOSE_R-.05, NOSE_R]),
                   (D, [NOSE_D-.05, NOSE_D]), (E, [])):
    keys += [*deck.supports, *deck.walls]
    deck.stops = deck.ribs(0, 1e9, keys=keys)
    deck.supports = sorted({s for s in (*deck.supports, *deck.walls) if s > .5})
RUNS = [(A, 'left', 0, A.end), (A, 'right', 0, NOSE_A), (A, 'right', WEST['A'], A.end), (B, 'right', 0, B.end),
        (B, 'left', 0, EAST['B']), (B, 'left', NOSE_B, B.end), (R, 'right', 0, R.end), (R, 'left', 0, NOSE_R-.05),
        (D, 'left', D.start, D.end), (D, 'right', NOSE_D, D.end), (E, 'left', 0, E.end), (E, 'right', 0, E.end)]


# Faces -----------------------------------------------------------------------
def quad(part, color, points, out, uv=None):
    """Four or more corners, turned so the face looks towards out (x, z, h)."""
    points = list(points)
    if sum(a*b for a, b in zip(newell(points), out)) < 0:
        points, uv = points[::-1], uv and uv[::-1]
    part.face(color, *points, uv=uv)


def strip(part, color, deck, stations, a, b, dy=0, up=1):
    """Ribbon between two offsets, which may be functions of the station."""
    a, b = (f if callable(f) else (lambda s, f=f: f) for f in (a, b))
    for s, t in zip(stations, stations[1:]):
        corners = [(s, a(s)), (t, a(t)), (t, b(t)), (s, b(s))]
        quad(part, color, [deck.xyz(u, v, dy) for u, v in corners], (0, 0, up), corners)


def wall(part, color, deck, stations, v, low, high, side):
    """Upright face along the deck. low and high take (station, offset)."""
    for s, t in zip(stations, stations[1:]):
        p, q = deck.axis.at(s, v(s)), deck.axis.at(t, v(t))
        a = deck.axis.way(s)
        quad(part, color, [(*p, low(s, v(s))), (*q, low(t, v(t))), (*q, high(t, v(t))), (*p, high(s, v(s)))],
             (-a[1]*side, a[0]*side, 0))


def block(part, color, c, a, u0, u1, half, low, high, foot=True):
    """Box on the line through c along a, from u0 to u1, half wide on each side."""
    ring = [shift(c, a, u, w) for u, w in ((u0, -half), (u1, -half), (u1, half), (u0, half))]
    part.solid(color, [(*p, low) for p in ring], [(*p, high) for p in ring], foot)


def edge(deck, side):
    """Barrier foot and the direction that leads off the deck."""
    return getattr(deck, side), -1 if side == 'left' else 1


# Distant masses --------------------------------------------------------------
lejos = scene.part('Viaducto', 'Tablero lejano')
muros = scene.part('Viaducto', 'Muros de rampa')
nucleo = scene.part('Viaducto', 'Pilas núcleo')
barrera = scene.part('Viaducto', 'Mid Barreras')
for deck, keys in zip((A, B, R, D, E), ((NOSE_A, WEST['A']), (EAST['B'], EAST['B']+.05, NOSE_B), (NOSE_R-.05, NOSE_R),
                                        (NOSE_D-.05, NOSE_D), ())):
    far = deck.ribs(0, 1e9, .05, 18, [*deck.supports, *keys])
    lo, hi = (lambda s, d=deck: d.left(s)-.18), (lambda s, d=deck: d.right(s)+.18)
    strip(lejos, TRACK, deck, far, lo, hi, -.05)
    strip(lejos, SOFFIT, deck, far, lo, hi, -SLAB+.02, -1)


def rail(deck, s):
    """Barrier height, lower at the ends of the ramps."""
    ends = [abs(s-e) for e, w in zip((0, deck.axis.length), deck.ribbons) if w]
    return RAIL*min(1, .4+.6*min(ends)/6)


for deck, side, s0, s1 in RUNS:
    foot, k = edge(deck, side)
    far = deck.ribs(s0, s1, .05, 18, deck.supports)
    wall(lejos, CONCRETE, deck, far, lambda s: foot(s)+k*.31, lambda s, v: deck.level(s, v)-.05,
         lambda s, v: deck.level(s, v)+rail(deck, s)-.03, k)
    far = deck.ribs(s0, s1, .03, 14)
    for o0, h0, o1, h1, out in ((.08, 0, .27, .98, -1), (.35, .98, .35, 0, 1)):
        for s, t in zip(far, far[1:]):
            a = deck.axis.way(s)
            pts = [(u, foot(u)+k*o, h) for u, o, h in ((s, o0, h0), (t, o0, h0), (t, o1, h1), (s, o1, h1))]
            quad(barrera, CONCRETE, [deck.xyz(u, v, (rail(deck, u)+.02)*h-.02) for u, v, h in pts],
                 (-a[1]*k*out, a[0]*k*out, .1))
    strip(barrera, CONCRETE, deck, far, lambda s: foot(s)+k*.27, lambda s: foot(s)+k*.35, .98*RAIL-.02)
    # Retaining walls under the barrier where the ramp meets the ground.
    for a, b in ((0, deck.walls[0]), (deck.walls[1], deck.axis.length)):
        if min(b, s1)-max(a, s0) > 2 and not (deck is R and a) and not (deck is D and not a):
            wall(muros, CAP, deck, deck.ribs(max(a, s0), min(b, s1), .04, 12), lambda s: foot(s)+k*.36,
                 lambda s, v: ground(*deck.axis.at(s, v))-.5, lambda s, v: deck.level(s, v)-.06, k)

# Panel joints and damp marks of those walls.
paneles = scene.part('Viaducto', 'Near Paneles de muro')
for deck, side, s0, s1 in RUNS:
    foot, k = edge(deck, side)
    for a, b in ((0, deck.walls[0]), (deck.walls[1], deck.axis.length)):
        a, b = max(a, s0), min(b, s1)
        if b-a < 6 or deck is R and a or deck is D and not a:
            continue
        for i in range(1, int((b-a)/3)):
            s = a+i*3
            x, z = deck.axis.way(s)
            for s, width, color, share in ((s, .035, JOINT, 1),
                                           (s+rng.uniform(.3, 1.8), rng.uniform(.08, .3), STAIN2, rng.uniform(.3, .8))):
                v = foot(s)+k*(THICK-.005)
                top, low = deck.level(s, v)-SLAB-.1, ground(*deck.axis.at(s, v))-.3
                if top-low > .7:
                    low = top+(low-top)*share
                    quad(paneles, color, [(*deck.axis.at(u, v), h) for u, h in ((s, top), (s+width, top), (s+width, low), (s, low))],
                         (-z*k, x*k, 0))

# Roadway ---------------------------------------------------------------------
calzada = scene.part('Calzada', 'Near Calzada')
marcas = scene.part('Calzada', 'Near Marcas')
juntas = scene.part('Calzada', 'Near Juntas')
for deck in DECKS.values():
    left, right = deck.left, deck.right
    lanes = [(-1.65, 1.65)] if deck in (A, B) else [()]
    tracks = [c+o for c in lanes[0] for o in (-1.1, -.5, .5, 1.1)] or [-1.1, -.5, .5, 1.1]
    for s, t in zip(deck.stops, deck.stops[1:]):
        cuts = [[left(u)-.06, left(u)+.3, *tracks, right(u)-.5, right(u)+.06] for u in (s, t)]
        for c in cuts:                                   # one lane beyond the split
            for i in range(1, len(c)):
                c[i] = max(c[i], c[i-1]+.02)
            for i in range(len(c)-2, -1, -1):
                c[i] = min(c[i], c[i+1]-.02)
        for i in range(len(tracks)+3):
            gore = (deck is R and i == 0 and s > NOSE_R-.1 or deck is A and i and NOSE_A-.1 < s < WEST['A'] or
                    deck is D and i and s < NOSE_D-.1 or deck is B and not i and EAST['B'] < s < NOSE_B)
            color = SHOULDER if i in (0, len(tracks)+2) and not gore else TRACK if i % 2 == 0 and i != 1 else ASPHALT
            corners = [(s, cuts[0][i]), (t, cuts[1][i]), (t, cuts[1][i+1]), (s, cuts[0][i+1])]
            quad(calzada, color, [deck.xyz(u, v) for u, v in corners], (0, 0, 1), corners)

# A lower strip closes the wedge between two decks that are not parallel.
for deck, side, s0, s1 in ((R, 'left', NOSE_R-.1, R.end+1), (D, 'right', D.start-1, NOSE_D+.1)):
    foot, k = edge(deck, side)
    n = ceil(s1-s0)
    bed = [s0+(s1-s0-.2)*i/n+.1 for i in range(n+1)]
    strip(calzada, TRACK, deck, bed, lambda s: foot(s)-k*.5, lambda s: foot(s)+k*.7, -.015)


def line(deck, s0, s1, v, color=WHITE, width=.15):
    stations = [s for s in deck.stops if s0+.3 < s < s1-.3]
    strip(marcas, color, deck, [s0, *stations, s1], lambda s: v(s)-width/2, lambda s: v(s)+width/2, .014)


for deck, side, s0, s1 in RUNS:
    foot, k = edge(deck, side)
    color = YELLOW if side == 'left' and deck is not R else WHITE
    line(deck, s0+(.5 if s0 else 0), s1, lambda s: foot(s)-k*(.38 if side == 'left' else .55), color)
for deck, s0, s1 in ((A, 14, A.end-6), (B, 8, EAST['B']-34)):
    for i in range(int((s1-s0)/8.5)):
        line(deck, s0+i*8.5, s0+i*8.5+3.4, lambda s: 0)
for i in range(9):                                       # merge of the western ramp
    line(A, WEST['A']+i*4, WEST['A']+i*4+1.5, lambda s: 3.3, width=.12)
for i in range(8):                                       # exit to the eastern ramp
    line(B, EAST['B']-32+i*4, EAST['B']-30.5+i*4, lambda s: -1.9-.6*smooth((s-EAST['B']+32)/32), width=.12)
for deck, s, v in ((A, 118, -1.7), (A, 292, 1.7), (A, 296, -1.7), (A, 470, 1.7), (A, 474, -1.7), (A, 630, 1.7),
                   (A, 748, 1.7), (A, 752, -1.7), (A, 880, -1.7), (B, 130, 1.7), (B, 134, -1.7), (B, 278, 1.7),
                   (B, 282, -1.7), (B, 454, 1.7), (B, 458, -1.7), (B, 627, -1.7), (B, 631, 1.7), (B, 771, .3),
                   (R, 70, 0), (D, 70, 0), (E, 60, 0), (E, 180, 0)):
    for outline in ([(0, -.11), (2.6, -.11), (2.6, .11), (0, .11)], [(2.6, -.55), (4.3, 0), (2.6, .55)]):
        quad(marcas, WHITE, [deck.xyz(s+u, v+w, .014) for u, w in outline], (0, 0, 1), outline)
for deck, n in ((A, 20), (B, 16), (R, 3), (D, 4), (E, 5)):        # repairs and oil stains
    for _ in range(n):
        s, v = rng.uniform(deck.start+20, deck.end-20), rng.choice((-1.7, 1.7))+rng.uniform(-.5, .5)
        size, width = rng.uniform(.9, 3.2), rng.uniform(.25, .6)
        if deck.left(s)+.5 < v-width and v+width < deck.right(s)-.7:
            strip(marcas, ('Ground', rng.choice(('3f3f40', '575654', '444443')), 'asphalt'), deck, [s, s+size],
                  v-width, v+width, .012)
for deck in DECKS.values():
    for i, s in enumerate(deck.supports):
        if i % 3 == 0 or s in deck.walls:
            for a, b, color, dy in ((-.34, -.06, SHOULDER, .012), (-.06, .06, ('Ground', '242424', 'plain'), .013),
                                    (.06, .34, SHOULDER, .012)):
                strip(juntas, color, deck, [s+a, s+b], lambda u: deck.left(u)+.02, lambda u: deck.right(u)-.02, dy)

# Barriers ----------------------------------------------------------------------
pretil = scene.part('Viaducto', 'Near Barreras New Jersey')
manchas = scene.part('Viaducto', 'Near Manchas y juntas')
# Offset from the foot and share of the barrier height, from the road to the drip edge.
FACE = [(0, -.02), (0, .09), (.16, .38), (.23, 1), (THICK, 1)]


def rim(deck, foot, k, s, o, h, dy=0):
    return deck.xyz(s, foot(s)+k*o, h*rail(deck, s)+dy)


for deck, side, s0, s1 in RUNS:
    foot, k = edge(deck, side)
    n = max(1, round((s1-s0)/PANEL))
    stations = [s0+(s1-s0)*i/n for i in range(n+1)]
    for s, t in zip(stations, stations[1:]):
        x, z = deck.axis.way((s+t)/2)
        inside, outside = (z*k, -x*k, .15), (-z*k, x*k, 0)
        shade = rng.choice(MOULD if deck is E else PANELS)
        colors = (GRIME, shade, shade, STAIN2 if rng.random() < .45 else shade)
        for (o, h), (p, g), color in zip(FACE, FACE[1:], colors):
            quad(pretil, color, [rim(deck, foot, k, *c) for c in ((s, o, h), (t, o, h), (t, p, g), (s, p, g))],
                 inside if p < THICK else (0, 0, 1))
        low = -SLAB-.1
        quad(pretil, shade, [rim(deck, foot, k, s, THICK, 1), rim(deck, foot, k, t, THICK, 1),
                             rim(deck, foot, k, t, THICK, 0, low), rim(deck, foot, k, s, THICK, 0, low)], outside)
        strip(pretil, SOFFIT, deck, [s, t], lambda u: foot(u)+k*.1, lambda u: foot(u)+k*THICK, low, -1)
        # Joint and the streaks that run from it.
        if s > s0:
            e = .013
            for (o, h), (p, g) in (((-.012, .09), (.148, .39)), ((.148, .39), (.218, 1.012))):
                quad(manchas, JOINT, [rim(deck, foot, k, *c) for c in ((s-e, o, h), (s+e, o, h), (s+e, p, g), (s-e, p, g))], inside)
            quad(manchas, JOINT, [rim(deck, foot, k, *c, dy) for *c, dy in
                                  ((s-e, THICK+.012, 1, 0), (s+e, THICK+.012, 1, 0), (s+e, THICK+.012, 0, low), (s-e, THICK+.012, 0, low))],
                 outside)
        for _ in range(rng.choice((0, 1, 1, 2))):
            u, w, d = rng.uniform(s+.1, t-.5), rng.uniform(.08, .5), rng.uniform(.5, .8)
            o = .218-(1-d)*.07/.62
            quad(manchas, rng.choice((STAIN, STAIN2)), [rim(deck, foot, k, *c) for c in
                 ((u, .218, .99), (u+w, .218, .99), (u+w*.8, o, d), (u+w*.15, o, d-.06))], inside)
        for _ in range(rng.choice((0, 1, 1, 2))):
            u, w, d = rng.uniform(s+.1, t-.7), rng.uniform(.1, .7), rng.uniform(.1, .9)
            quad(manchas, rng.choice((STAIN, STAIN2, GRIME)), [rim(deck, foot, k, *c) for c in
                 ((u, THICK+.012, .99), (u+w, THICK+.012, .99), (u+w*.7, THICK+.012, d), (u+w*.2, THICK+.012, d-.08))], outside)
    for s, way in ((s0, -1), (s1, 1)):
        x, z = deck.axis.way(s)
        quad(pretil, CONCRETE, [*[rim(deck, foot, k, s, o, h) for o, h in FACE], rim(deck, foot, k, s, THICK, 0, -SLAB-.1),
                                rim(deck, foot, k, s, 0, 0, -SLAB-.1)], (x*way, z*way, 0))
    # Scuppers at the foot of the outer barrier.
    for i in range(1, int((s1-s0)/12)):
        s = s0+i*12+1.5
        if side == 'right' or deck is R:
            strip(juntas, GRATE, deck, [s, s+.6], lambda u: foot(u)-k*.3, lambda u: foot(u)-k*.03, .013)

# Blunt noses where two barriers meet, and the closed median in the east, a single barrier in the photos.
for deck, side, s, other, far_side, t in ((R, 'left', NOSE_R-.05, A, 'right', NOSE_A), (D, 'right', NOSE_D, B, 'left', NOSE_B)):
    p, q = deck.axis.at(s, edge(deck, side)[0](s)), other.axis.at(t, edge(other, far_side)[0](t))
    size, h = dist(p, q), deck.level(s)
    block(pretil, CONCRETE, p, ((q[0]-p[0])/size, (q[1]-p[1])/size), .1, size-.1, .26, h-SLAB-.1, h+RAIL-.015)
stations = A.ribs(712, A.end, .05, 8)
for s, t in zip(stations, stations[1:]):
    ring = []
    for u in (s, t):
        p = A.xyz(u, A.left(u)-THICK+.02, rail(A, u)-.01)
        w = B.axis.find(p[:2])[0]
        ring.append((p, B.xyz(w, B.left(w)-THICK+.02, rail(B, w)-.01)))
    quad(muros, CAP, [ring[0][0], ring[1][0], ring[1][1], ring[0][1]], (0, 0, 1))

# Girders and diaphragms ----------------------------------------------------------
vigas = scene.part('Viaducto', 'Near Vigas')
apoyos = scene.part('Viaducto', 'Near Apoyos y diafragmas')
tubos = scene.part('Viaducto', 'Near Bajantes')
SEAT = .11                                               # bearing height


def beams(deck, s, n):
    """Offsets of n girders across the deck."""
    a, b = deck.left(s)+.3, deck.right(s)-.3
    return [a+(b-a)*i/(n-1) for i in range(n)]


def sole(deck, s, v=0):
    """Underside of the girders."""
    return deck.level(s, v)-SLAB-deck.depth


for deck in DECKS.values():
    for s0, s1 in zip(deck.supports, deck.supports[1:]):
        middle = (s0+s1)/2
        if not deck.walls[0]-.1 <= middle <= deck.walls[1]+.1:
            continue
        n = max(4, round((deck.right(middle)-deck.left(middle))/1.85)+1)
        s, t = s0+.28, s1-.28
        bend = dist(deck.axis.way(s), deck.axis.way(t))*(t-s)/8
        parts = max(2, ceil((bend/.25)**.5))
        stations = [s+(t-s)*i/parts for i in range(parts+1)]
        offsets = [beams(deck, u, n) for u in stations]
        rows = [(-.28, 0), (-.28, .17), (-.1, .36), (-.1, None), (.1, None), (.1, .36), (.28, .17), (.28, 0)]
        for (a, va), (b, vb) in zip(zip(stations, offsets), zip(stations[1:], offsets[1:])):
            x, z = deck.axis.way((a+b)/2)
            for i in range(n):
                def corner(u, v, o, h):
                    return deck.xyz(u, v+o, (-SLAB if h is None else h-SLAB-deck.depth))
                for j in (0, 1, 2, 4, 5, 6, 7):
                    (o, h), (p, g) = rows[j], rows[(j+1) % 8]
                    out = (0, 0, -1) if j == 7 else (z, -x, 0) if j < 3 else (-z, x, 0)
                    quad(vigas, SOFFIT if j == 7 else GIRDER,
                         [corner(a, va[i], o, h), corner(b, vb[i], o, h), corner(b, vb[i], p, g), corner(a, va[i], p, g)], out)
                if i in (0, n-1):
                    quad(lejos, GIRDER, [corner(a, va[i], 0, .05), corner(b, vb[i], 0, .05), corner(b, vb[i], 0, deck.depth+.01),
                                         corner(a, va[i], 0, deck.depth+.01)], (z, -x, 0) if i == 0 else (-z, x, 0))
        for u in (s0+.55, s0+(s1-s0)/3, s0+(s1-s0)*2/3, s1-.55):
            v = beams(deck, u, n)
            x, z = deck.axis.way(u)
            low, c = sole(deck, u)+.34, deck.axis.at(u)
            ring = [[(*shift(c, (x, z), w, o), h) for o in (v[0], v[-1])] for w, h in
                    ((-.11, deck.level(u)-SLAB), (-.11, low), (.11, low), (.11, deck.level(u)-SLAB))]
            for (p, q), out in zip(zip(ring, ring[1:]), ((-x, -z, 0), (0, 0, -1), (x, z, 0))):
                quad(apoyos, SOFFIT, [p[0], p[1], q[1], q[0]], out)
        for u in (s0+.55, s1-.55):
            x, z = deck.axis.way(u)
            for v in beams(deck, u, n):
                p, h = deck.axis.at(u, v), sole(deck, u)
                for a, b in ((x, z), (-z, x), (-x, -z), (z, -x)):
                    quad(apoyos, STEEL, [(*shift(p, (a, b), .2, w), h+e) for w, e in ((-.2, 0), (.2, 0), (.2, -SEAT-.02), (-.2, -SEAT-.02))],
                         (a, b, 0))
    for s in deck.walls:
        if s in deck.supports and not any(abs(s-b[-1].get(n, -9)) < .1 for b in BENTS for n, d in DECKS.items() if d is deck):
            x, z = deck.axis.way(s)
            k = 1 if s < deck.axis.length/2 else -1       # towards the span
            a, b = deck.left(s)-.34, deck.right(s)+.34
            p = deck.axis.at(s, (a+b)/2)
            for w0, w1, top in ((-.5, .95, sole(deck, s)-SEAT), (-.5, .12, deck.level(s)-SLAB-.02)):
                ring = [shift(p, (x, z), k*w, o) for w, o in ((w0, (a-b)/2), (w1, (a-b)/2), (w1, (b-a)/2), (w0, (b-a)/2))]
                muros.solid(CAP, [(*q, ground(*q)-.5) for q in (ring if k > 0 else ring[::-1])],
                            [(*q, top) for q in (ring if k > 0 else ring[::-1])], False)

# Caps and columns ------------------------------------------------------------------
pilas = scene.part('Viaducto', 'Near Pilas')
zapatas = scene.part('Viaducto', 'Mid Zapatas')
CHAMFER = .17


def octagon(c, a, across, along, high):
    m = CHAMFER
    return [(*shift(c, a, u, w), high) for u, w in (
        (-across+m, -along), (across-m, -along), (across, -along+m), (across, along-m),
        (across-m, along), (-across+m, along), (-across, along-m), (-across, -along+m))]


for names, columns, across, along, c, a, where in BENTS:
    reach, tops = [], []
    for name, s in where.items():
        deck = DECKS[name]
        for v in (deck.left(s)-THICK+.05, deck.right(s)+THICK-.05):
            p = deck.axis.at(s, v)
            reach.append((p[0]-c[0])*a[0]+(p[1]-c[1])*a[1])
        tops.append(sole(deck, s)-SEAT)
    u0, u1, top = min(reach), max(reach), min(tops)
    spots = sorted((p[0]-c[0])*a[0]+(p[1]-c[1])*a[1] for p in columns)
    half, full, thin = max(.95, along/2+.12), 1.65, .9
    u0, u1 = min(u0, spots[0]-across/2-.2), max(u1, spots[-1]+across/2+.2)
    hip0, hip1 = spots[0]-across/2-.5, spots[-1]+across/2+.5
    outline = [(u0, top), (u0, top-thin if hip0-u0 > 1 else top-full)]
    if hip0-u0 > 1:
        outline.append((hip0, top-full))
    if u1-hip1 > 1:
        outline.append((hip1, top-full))
    outline += [(u1, top-thin if u1-hip1 > 1 else top-full), (u1, top)]
    d = -a[1], a[0]
    for w in (-half, half):
        quad(pilas, CAP, [(*shift(c, a, u, w), h) for u, h in outline], (d[0]*w, d[1]*w, 0))
    for (p, h), (q, g) in zip(outline, outline[1:]+outline[:1]):
        out = (0, 0, 1) if h == g == top else (-a[0], -a[1], 0) if p == q == u0 else (a[0], a[1], 0) if p == q else (0, 0, -1)
        quad(pilas, CAP, [(*shift(c, a, p, -half), h), (*shift(c, a, p, half), h),
                          (*shift(c, a, q, half), g), (*shift(c, a, q, -half), g)], out)
    block(nucleo, CAP, c, a, u0+.05, u1-.05, half-.05, top-thin+.05, top-.04)
    # Raised cheeks hide the girder ends, as in the photos.
    for u, k in ((u0, 1), (u1, -1)):
        lift = deck.depth*.62
        block(pilas, PANELS[0], c, a, *sorted((u-.02*k, u+.34*k)), half-.22, top-.012, top+lift)
    base = [min(ground(*shift(p, a, u, w)) for u in (-1, 1) for w in (-1, 1)) for p in columns]
    for p, g in zip(columns, base):
        foot, neck = top-full+.05, top-full-.75
        sides = octagon(p, a, across/2, along/2, g-.5), octagon(p, a, across/2, along/2, neck)
        pilas.solid(PIER, *sides, False)
        pilas.solid(PIER, sides[1], octagon(p, a, across/2+.24, along/2+.06, foot), False)
        block(nucleo, PIER, p, a, -across/2+.1, across/2-.1, along/2-.1, g-.4, foot-.1, False)
        block(zapatas, STAIN, p, a, -across/2-.14, across/2+.14, along/2+.14, g-.45, g+.7, False)
        for k in (-1, 1):                                  # rain marks down the two wide faces
            for _ in range(3):
                u, w = rng.uniform(-across/2+.25, across/2-.5), rng.uniform(.08, .26)
                low = rng.uniform(g+1.2, neck-1.2)
                quad(pilas, rng.choice((STAIN, STAIN2)), [(*shift(p, a, x, k*(along/2+.012)), h) for x, h in
                     ((u, neck), (u+w, neck), (u+w*.8, low), (u+w*.2, low+.3))], (d[0]*k, d[1]*k, 0))
        for k in (-1, 1):
            u = rng.uniform(-along/2+.25, along/2-.45)
            quad(pilas, STAIN, [(*shift(p, a, k*(across/2+.012), x), h) for x, h in
                 ((u, neck), (u+.22, neck), (u+.17, g+2), (u+.05, g+2.4))], (a[0]*k, a[1]*k, 0))
    for k in (-1, 1):
        for _ in range(4):
            u, w = rng.uniform(u0+.5, u1-1), rng.uniform(.15, .7)
            quad(pilas, rng.choice((STAIN, STAIN2)), [(*shift(c, a, x, k*(half+.012)), h) for x, h in
                 ((u, top-.01), (u+w, top-.01), (u+w*.8, top-.7), (u+w*.1, top-.5))], (d[0]*k, d[1]*k, 0))
    # Rain pipe from the deck edge down the last column.
    p, g = columns[-1], base[-1]
    k = 1 if u1-spots[-1] > .3 else -1
    q = [shift(c, a, u, half+.07) for u in (u1-.5, spots[-1]+across/2-.3)]
    r = shift(p, a, across/2-.3, along/2+.07)
    tubos.tube(PIPE, [(*q[0], top+deck.depth-.1), (*q[0], top-.35), (*q[1], top-.6), (*q[1], top-full-.1),
                      (*r, top-full-.5), (*r, g+.6)], .055, 4)

# Kerbed islands where a nominal carriageway reaches the pier and the plaza scene has none.
isletas = scene.part('Viaducto', 'Mid Isletas')
ISLANDS = {(-2357.8, 776.9): 1, (-2369.7, 749.3): 1, (-2383.9, 716.2): 1, (-2395.9, 700.7): 1, (-1952.6, 1152.1): 1}
for names, columns, across, along, c, a, where in BENTS:
    for p in columns:
        if p not in ISLANDS and not (names == 'AB' and p[1] > 1000):
            continue
        u, w, m = across/2+.28, along/2+(.5 if p in ISLANDS else 2.2), .5
        rings = [[(*q, ground(*q)+h) for q in (shift(p, a, i*(1-e/u), j*(1-e/w)) for i, j in (
            (-u+m, -w), (u-m, -w), (u, -w+m), (u, w-m), (u-m, w), (-u+m, w), (-u, w-m), (-u, -w+m)))]
            for e, h in ((0, -.2), (0, .66), (.14, .67))]
        for low, high, color in ((rings[0], rings[1], KERB), (rings[1], rings[2], KERB)):
            for i in range(8):
                k = (i+1) % 8
                q = [(low[i][n]+low[k][n])/2-p[n] for n in (0, 1)]
                quad(isletas, color, [low[i], low[k], high[k], high[i]], (*q, 1))
        quad(isletas, STAIN2, rings[2], (0, 0, 1))

# Pale rain pipe under the barrier where the decks stand apart.
for deck, side, s0, s1 in ((A, 'left', 152, 290), (B, 'right', 486, 701)):
    foot, k = edge(deck, side)
    tubos.tube(PIPE, [deck.xyz(s, foot(s)+k*(THICK+.07), -SLAB-.02) for s in deck.ribs(s0, s1, .06, 14)], .06, 4)

# Light masts -----------------------------------------------------------------------
mastiles = scene.part('Alumbrado', 'Near Mástiles')
siluetas = scene.part('Alumbrado', 'Mástiles lejanos')


def mast(p, a, h, tall=11.2, arms=(-1, 1)):
    """Tapered pole that splits in two limbs, each with one lantern. a points across the road."""
    fork = h+tall*.7
    mastiles.post(CONCRETE, p, p, h-SLAB-.3, h+.35, .3, .27, 4)
    mastiles.post(MAST, p, p, h+.35, fork, .125, .085, 6, False)
    siluetas.post(MAST, p, p, h+.3, fork+.02, .09, .055, 3, False)
    for k in arms:
        limb = [(*shift(p, a, k*o), fork+d) for o, d in ((0, -.03), (.34, tall*.11), (.82, tall*.22), (1.22, tall*.3))]
        mastiles.tube(MAST, limb, [.08, .066, .05, .022], 4)
        for u, v in zip(limb, limb[1:]):
            quad(siluetas, MAST, [(*shift(u[:2], a, -.02), u[2]), (*shift(v[:2], a, -.02), v[2]-.03),
                                  (*shift(v[:2], a, .02), v[2]-.03), (*shift(u[:2], a, .02), u[2])], (0, 0, 1))
        q = limb[2]
        tip = (*shift(q[:2], a, k*.75), q[2]+.16)
        mastiles.tube(MAST, [q, tip], .035, 4)
        ring = [[(*shift(tip[:2], a, k*o, w), tip[2]+e) for o, w in ((-.1, -.13), (.62, -.1), (.62, .1), (-.1, .13))]
                for e in (-.05, .06)]
        ring = ring if k > 0 else [r[::-1] for r in ring]
        mastiles.solid(LAMP, *ring)


for s in range(24, int(A.end)-20, 31):
    (x, z), d = A.axis.at(s, A.left(s)-THICK-.16), A.axis.way(s)
    t, v = B.axis.find((x, z))
    if B.left(t)-THICK-v < 1.1 and s > 250:                # the decks run side by side
        q = B.axis.at(t, B.left(t)-THICK-.16)
        x, z = (x+q[0])/2, (z+q[1])/2
    mast((x, z), (-d[1], d[0]), A.level(s))
for deck, first, last in ((B, 641, 826), (R, 20, 130), (D, 46, 205)):
    for s in range(first, last, 32):
        d = deck.axis.way(s)
        mast(deck.axis.at(s, deck.left(s)-THICK-.16), (-d[1], d[0]), deck.level(s))
for s in range(24, int(E.end)-10, 31):                     # one arm over the eastern ramp
    d = E.axis.way(s)
    mast(E.axis.at(s, E.right(s)+THICK+.16), (-d[1], d[0]), E.level(s), arms=(-1,))

if __name__ == '__main__':
    scene.build('Twin concrete viaduct above Plaza 5 de Mayo with its ramps. Centre lines are mapped. '
                'Heights, widths, piers, girders and finishes are estimates from open street photos.', 90000, 7000)
