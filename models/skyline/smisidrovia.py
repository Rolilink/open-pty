# SPDX-License-Identifier: GPL-3.0-or-later
"""San Miguelito · Carretera Transístmica at San Isidro station: carriageways, median bus lanes,
barriers with green posts, the U-turn, sidewalks, forecourts, viaduct piers, poles and palms.

Mapped (OpenStreetMap): both carriageways of the Transístmica, the U-turn w346387797, the two
bus lanes in the median, the side street and driveway mouths, the footways from both station
entrances and from the median stairs, the crossing n12256290513 and the tracks of Line 1.
Observed (Mapillary January 2024): two lanes each way on jointed concrete slabs, with worn
dashed centre lines, yellow edge lines and a few arrows; low concrete barriers topped with green
posts and rails along both inner edges up to the U-turn; paved bus lanes behind the barriers and
a raised concrete island under the station; a yellow-nosed barrier where the U-turn leaves the
westbound lanes; grass and bare soil in the median east of the U-turn; zebra crossings over the
two northern driveways and a yellow kerb from the north stair to the crossing; concrete forecourts in front of the
northern shops; a sidewalk, fence, palms and shrubs along the industrial frontage to the south;
grass and soil at the foot of the hill north-east of the shops.
Estimated: the shared kerb offsets of plan['section'], the blend back to the mapped lines, the
position and width of the bus lanes and of the U-turn lanes, barrier and post sizes, pier spacing
of about 30 m, and the positions of palms, poles, arrows and drains. Temporary sheeting, stalls,
lettering and vehicles are left out.
"""
from bisect import bisect_right
from math import atan2, ceil, cos, dist, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, get_parts, prepare  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from miguelito_kit import (LAWN, WALKWAY, HillScene, beam,  # noqa: E402
                           interp, pier, rail, rail_at, samples)
from street_kit import Frame, axis, lines, polygons, shift, smooth  # noqa: E402
from street_section import KERB, YELLOW, Clear, arrow, merge  # noqa: E402

scene = HillScene(__file__, 1690)
rng = scene.rng
G = lambda c, f='plain': ('Ground', c, f)
C = lambda c: ('Concrete', c)
M = lambda c: ('Metal', c)


class Axis:
    """Street axis with continuous normals. v > 0 lies to the right (south)."""
    def __init__(self, line, origin=0):
        self.line, self.o, f = line, origin, Frame(line)
        t = [atan2(d[1], d[0]) for _, _, d, _ in f.segments]
        self.turns = [t[0], *[(a+b)/2 for a, b in zip(t, t[1:])], t[-1]]
        self.pts, self.marks = [s[0] for s in f.segments]+[f.segments[-1][1]], [*f.starts, f.length]

    def at(self, s, v=0):
        s += self.o
        i = min(len(self.marks)-2, max(0, bisect_right(self.marks, s)-1))
        t = min(1, max(0, (s-self.marks[i])/(self.marks[i+1]-self.marks[i])))
        p, q = self.pts[i:i+2]
        g = self.turns[i]*(1-t)+self.turns[i+1]*t
        a = cos(g), sin(g)
        return shift((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t), a, 0, v), a

    def p(self, s, v=0):
        return self.at(s, v)[0]

    def sv(self, x, z):
        s = self.line.project(Point(x, z))-self.o
        p, a = self.at(s)
        return s, (z-p[1])*a[0]-(x-p[0])*a[1]

    def S(self, x):
        return self.line.project(self.line.intersection(LineString([(x, -11000), (x, -10000)])))-self.o

    def stops(self, s0, s1, step=4):
        n = max(1, ceil((s1-s0)/step))
        return [s0+(s1-s0)*i/n for i in range(n+1)]

    def run(self, v, s0, s1, step=4):
        return [self.p(s, v(s) if callable(v) else v) for s in self.stops(s0, s1, step)]

    def cut(self, a, b, s0, s1, step=4):
        return Polygon([*self.run(a, s0, s1, step), *reversed(self.run(b, s0, s1, step))]).buffer(0)

    def follow(self, line, s0, s1, step=4):
        """Offset of another line from this axis, as a function of s."""
        tab = []
        for s in self.stops(s0, s1, step):
            hit = LineString([self.p(s, -70), self.p(s, 40)]).intersection(line)
            pts = [c for g in get_parts(hit) for c in g.coords]
            if pts:
                tab.append((s, min((self.sv(*c)[1] for c in pts), key=abs)))
        return lambda s: interp(tab, s)


def chain(*refs, rev=False):
    pts = []
    for r in refs:
        c = [tuple(q) for q in scene.data[r]['points']]
        pts += c[1:] if pts else c
    return LineString(pts[::-1] if rev else pts)


def eased(line, reach=14, n=6):
    """Round the corners of the mapped centre line so the kerbs bend smoothly."""
    pts = list(line.simplify(.05).coords)
    out = [pts[0]]
    for p, q, r in zip(pts, pts[1:], pts[2:]):
        c, d = min(reach, dist(p, q)*.45), min(reach, dist(q, r)*.45)
        u, v = shift(q, axis(p, q), -c), shift(q, axis(q, r), d)
        out += [tuple((1-k)**2*u[i]+2*k*(1-k)*q[i]+k*k*v[i] for i in (0, 1)) for k in (j/n for j in range(n+1))]
    return LineString([*out, pts[-1]])


sec = scene.plan['section']
clip = scene.clip
halo = scene.frame.buffer(60)
east_map = chain('w620697035', 'w622376476').intersection(halo)
west_map = chain('w622376477', 'w622376478', rev=True).intersection(halo)
A = Axis(east_map, east_map.project(Point(scene.data['w622376476']['points'][0])))
S0, S1 = -50, 295
W_END, E_END = -32, 275
K0, K1 = (A.S(x) for x in sec['keep'])
west = A.follow(eased(west_map), S0, S1, 3)
west_true = A.follow(west_map, S0, S1, 3)
plus = lambda f, d: (lambda s: f(s)+d)
frac = lambda a, b, t: (lambda s: a(s)+(b(s)-a(s))*t)
HALF, MAPPED = 3.1, 5.5

# U-turn legs as mapped
uturn_map = scene.line('w346387797')
uc = list(uturn_map.coords)
legN = A.follow(LineString(uc[:2]), 190, 227, 2)
legS = A.follow(LineString(uc[-2:]), 187, 217, 2)


def mix(s, reach=40):
    """Share of the fixed section: 1 inside the shared stretch."""
    if s < K0:
        return smooth((s-W_END)/(K0-W_END))
    return 1-smooth((s-K1)/reach)


def half(s):
    """Two lanes along the corridor, opening toward the mapped width at both clip ends."""
    return HALF+(MAPPED-HALF)*max(smooth((W_END+12-s)/12), smooth((s-E_END+12)/12))


def table(f, r=0):
    st = A.stops(S0-10, S1+10, 2)
    val = [f(s) for s in st]
    if r:
        val = [sum(val[max(0, i-r):i+r+1])/len(val[max(0, i-r):i+r+1]) for i in range(len(st))]
    tab = list(zip(st, val))
    return lambda s: interp(tab, s)


FE, FW = sum(sec['eastbound'])/2, sum(sec['westbound'])/2
# Beside the U-turn the through lanes keep to the outer side, clear of its legs.
cE = lambda s: FE*mix(s)+interp([(158, 0), (184, 2.5), (212, 2.5), (250, 0)], s)
_w = table(lambda s: west(s)+(FW-west(s))*mix(s, 30)+interp([(K1, 0), (172, -2.0), (212, -2.0), (245, 0)], s), 4)
cW = lambda s: FW if K0 <= s <= K1 else _w(s)
eN, eS = (lambda s: cE(s)-half(s)), (lambda s: cE(s)+half(s))
wN = lambda s: cW(s)-half(s)
# Where the mapped line grazes the inner kerb, open that kerb just enough to keep it on the road.
_x = table(lambda s: max(0, west_true(s)+(.6 if s < K1 else 1.0)-(cW(s)+half(s))), 0)
_x = table(lambda s: max(_x(s+d) for d in range(-8, 9, 2)), 4)
wS = lambda s: cW(s)+half(s)+_x(s)

# Carriageways ---------------------------------------------------------------
east, westw = A.cut(eN, eS, S0, S1, 3), A.cut(wN, wS, S0, S1, 3)
keepbox = A.cut(-60, 20, K0+1, K1-1)
for name, g in (('eastbound', east), ('westbound', westw)):
    shared = scene.lanes(name).intersection(keepbox)
    off = shared.symmetric_difference(g.intersection(keepbox)).area
    print(name, 'differs from scene.lanes by', round(off, 1), 'm2 of', round(shared.area))
    assert off < shared.area*.04
median = A.cut(wS, eN, S0, S1, 3)
raised_ids = {'w684889038', 'w684889036', 'w684889037'}       # elevated: the floor runs beneath
entS, entN = scene.spot('n6417126124'), scene.spot('n6417126127')
footN, footS = tuple(scene.data['w1324835884']['points'][0]), tuple(scene.data['w1324835887']['points'][0])
solid = merge(*[g for k, g in scene.footprints.items() if k not in raised_ids and g.distance(clip) < 30])
# the sidewalk reaches just under both entrance nodes
floor = clip.difference(solid.difference(merge(Point(entS).buffer(1.2, 3), Point(entN).buffer(1.2, 3))))

# Median: separator, bus lane, island, bus lane, separator --------------------
SEP, LANE = .8, 4.4
SEP0 = W_END+4
NOSE_N, NOSE_S = 211, 201          # where the two separators end beside the U-turn
tN = A.follow(chain('w1434636882', 'w1434636886', 'w1434636885', rev=True), S0, S1, 5)
tS = A.follow(chain('w684889029', 'w1434636888', 'w1434636887', 'w272808900'), S0, S1, 5)
tM = frac(tN, tS, .5)
bN0, bS1 = plus(wS, SEP), plus(eN, -SEP)
# island edges: room for the stair feet at s 42, narrower under the station
iN = lambda s: max(bN0(s)+interp([(50, 4.6), (70, 5.6)], s), min(bN0(s)+6.5, tN(s)-interp([(0, 6.5), (36, 6.0), (56, 6.0), (75, 5.5)], s)))
iS = lambda s: min(bS1(s)-4.6, max(bS1(s)-6.5, tS(s)+interp([(0, 6.0), (36, 5.5), (56, 5.5), (75, 5.0)], s)))
IS1 = 160
iv, ir = (iN(IS1)+iS(IS1))/2, (iS(IS1)-iN(IS1))/2
island = merge(A.cut(iN, iS, S0-5, IS1, 3),
               Polygon([A.p(IS1-.5, iv-ir), *[A.p(IS1+8*sin(k*3.14159/12), iv-ir*cos(k*3.14159/12)) for k in range(13)],
                        A.p(IS1-.5, iv+ir)]))

# U-turn: both legs hug the separators and merge beyond their noses.
BEND = 190


def inN(s):     # inner (south) edge of the entry leg
    return max(bN0(s)+LANE, legN(s)+1.0)*(1-smooth((s-NOSE_N)/20))+(wS(s)-.2)*smooth((s-NOSE_N)/20)


def inS(s):     # inner (north) edge of the exit leg
    return min(bS1(s)-LANE, legS(s)-1.0)*(1-smooth((s-NOSE_S)/22))+(eN(s)+.2)*smooth((s-NOSE_S)/22)


bv, br = (inN(BEND)+inS(BEND))/2, (inS(BEND)-inN(BEND))/2
arc = lambda r, k=16: [A.p(BEND-r*sin(i*3.14159/k), bv-r*cos(i*3.14159/k)) for i in range(k+1)]
head = Polygon([*arc(br), *A.run(inS, BEND+2, S1+5, 2), *reversed(A.run(inN, BEND+2, S1+5, 2))]).buffer(0)
uturn = LineString([*A.run(plus(inN, -LANE/2), NOSE_N, BEND, 3)[::-1], *arc(br+LANE/2), *A.run(plus(inS, LANE/2), BEND, NOSE_S, 3)])
sepN = merge(A.cut(plus(wS, -.5), bN0, SEP0, NOSE_N, 3), Point(A.p(NOSE_N, wS(NOSE_N)+SEP/2)).buffer(SEP/2, 3))
sepS = merge(A.cut(bS1, plus(eN, .5), SEP0, NOSE_S, 3), Point(A.p(NOSE_S, eN(NOSE_S)-SEP/2)).buffer(SEP/2, 3))
inner_road = A.cut(plus(wS, -.5), plus(eN, .5), S0-5, NOSE_N+21, 3).difference(merge(island, head, sepN, sepS))
inner_road = merge(inner_road, uturn_map.buffer(.35, 3))

# Side streets and driveways ---------------------------------------------------
near_clip = clip.buffer(20)
side, paved = {}, {}
WIDE = {'w692009182': 9.0, 'w692009183': 7.0, 'w180049503': 8.0, 'w1324490461': 6.5}
# service lanes behind the northern footbridge are part of the forecourt paving
YARD = ('w1264663535', 'w1324835891', 'w1324835890', 'w1264663534')
for ref, rows in scene.plan['roads'].items():
    for r in rows:
        if r['bridge'] or r['width'] < 3 or ref in ('w622376476', 'w622376477', 'w622376478', 'w620697035',
                                                    'w346387797', 'w1088632425', 'w1088632426', *YARD):
            continue
        line = LineString(scene.data[ref]['points'] if ref in scene.data else r['points'])
        parts = lines(line.intersection(near_clip))
        if not parts or line.distance(clip) > r['width']/2:
            continue
        side[ref] = max(parts, key=lambda g: g.length)
        paved[ref] = side[ref].buffer(WIDE.get(ref, r['width'])/2, 3, cap_style='flat', join_style='round')
# aprons at road level: the open forecourt of the northern shops and the mouth of Calle Baha'i
apronN = A.cut(lambda s: wN(s)-interp([(134, 5.0), (202, 5.0), (214, 0)], s), plus(wN, .5), 134, 214, 3)
apronW = A.cut(lambda s: wN(s)-interp([(44, 4.0), (56, 4.0), (63, 0)], s), plus(wN, .5), 44, 63, 2)
apronS = A.cut(plus(eS, -.5), lambda s: eS(s)+interp([(-14, 0), (-8, 6), (4, 6), (7, 0)], s), -14, 7, 2)
mouths = merge(*paved.values(), apronN, apronW, apronS)
outer = merge(east, westw, mouths)
soft = outer.buffer(2.5, 3).buffer(-2.5, 3).difference(outer)
outer = merge(outer, *[g for g in polygons(soft) if g.area > .3]).difference(median)
road_all = merge(outer, inner_road).buffer(.1, 2).buffer(-.1, 2).simplify(.04)
road = merge(*polygons(road_all.intersection(floor)))
land = merge(*[g for g in polygons(floor.difference(road)) if g.area > .01])
prepare(road_all)
for r in scene.plan['runs']:
    print(r, 'off road', round(scene.run(r).intersection(land).length, 2))

# The old ribbons beyond both clip ends overlap the floor by about a metre: lift it to meet them.
ends = [LineString(clip.exterior.coords[-3:-1]), LineString(clip.exterior.coords[4:6])]
bump = Point(808.3, -10450.3)
end_zone = merge(*[e.buffer(9, 2) for e in ends])
prepare(end_zone)
_road, _walk = scene.road_y, scene.walk_y


def meet(x, z):
    p = Point(x, z)
    if not end_zone.contains(p):
        return 0
    d = min(e.distance(p) for e in ends)
    return .1*smooth(1-(d-1.5)/6)+.5*smooth(1-(bump.distance(p)-2.5)/6)*smooth(1-(d-1.5)/7)


scene.road_y = lambda x, z: _road(x, z)+meet(x, z)
scene.walk_y = lambda x, z: _walk(x, z)+meet(x, z)
fine = merge(*[e.buffer(9, 2) for e in ends])

# Floor zones ----------------------------------------------------------------
calzada = scene.part('Calzadas', 'Mid Calzadas de la Transístmica')
calles = scene.part('Calzadas', 'Mid Carriles de buses, retorno y accesos')
aceras = scene.part('Aceras', 'Mid Aceras y patios')
verde = scene.part('Aceras', 'Mid Grama y tierra')
bordes = scene.part('Aceras', 'Mid Bordillos')
marcas = scene.part('Calzadas', 'Near Pintura vial')
detalles = scene.part('Calzadas', 'Near Coronas de bordillo, rejillas y tapas')

SLAB_E, SLAB_W = G('8f8c85', 'slab'), G('87857f', 'slab')
mainE, mainW = east.intersection(road), westw.intersection(road)
main = merge(mainE, mainW)
inside = main.buffer(.05)
prepare(inside)
scene.sheet(calzada, SLAB_E, mainE, scene.road_y, along=A.line, fine=fine)
scene.sheet(calzada, SLAB_W, mainW, scene.road_y, along=LineString(A.run(cW, S0, S1, 20)), fine=fine)
rest = road.difference(main)
inner = merge(*polygons(rest.intersection(median)))
turn_zone = A.cut(-60, 20, 172, 260)
turn_g = inner.intersection(turn_zone)
scene.sheet(calles, G('6f6e6a', 'slab'), turn_g, scene.road_y, along=A.line)
scene.sheet(calles, G('85837c', 'slab'), inner.difference(turn_zone), scene.road_y, along=A.line, fine=fine)
outer_g = rest.difference(median)
scene.sheet(calles, G('96928a', 'slab'), outer_g, scene.road_y, along=A.line, fine=fine)


def ribbon(part, color, a, b, s0, s1, y=scene.road_y, lift=.02, step=5, keep=inside):
    """Cheap strip of quads between two offsets, laid over a floor."""
    st = A.stops(s0, s1, step)
    for s, e in zip(st, st[1:]):
        q = [A.p(s, a(s)), A.p(e, a(e)), A.p(e, b(e)), A.p(s, b(s))]
        if keep is None or all(keep.contains(Point(c)) for c in q):
            part.face(color, *[(*c, y(*c)+lift) for c in q])


# Kerbs: only where raised ground meets the road inside the clip.
kerb_edge = road_all.boundary.intersection(land.buffer(.05)).difference(clip.exterior.buffer(.05))
seps = merge(sepN, sepS).buffer(.1)
kerb_edge = kerb_edge.difference(seps)
cross = scene.spot('n12256290513')
yellow = merge(A.cut(plus(wN, -8), plus(wN, 1), 62, 142), A.cut(plus(wN, -8), plus(wN, 1), 34, 40),
               A.cut(-1, 9, -12, -4))
low = lambda x, z: scene.road_y(x, z)-.04


def kerb(shape, color):
    """Kerb face and an 18 cm top course laid just over the paving."""
    scene.riser(bordes, color, shape, low, lambda x, z: scene.walk_y(x, z)+.012, 5)
    for line in lines(shape):
        pts = list(line.segmentize(5).coords)
        for p, q in zip(pts, pts[1:]):
            if dist(p, q) < .05:
                continue
            d = axis(p, q)
            k = -1 if road_all.contains(Point(shift(p, d, dist(p, q)/2, .1))) else 1
            ring = [p, q, shift(q, d, 0, k*.18), shift(p, d, 0, k*.18)]
            if k < 0:
                ring.reverse()
            detalles.face(color, *[(*c, scene.walk_y(*c)+.012) for c in ring])


kerb(kerb_edge.intersection(yellow), YELLOW)
kerb(kerb_edge.difference(yellow), KERB)
left = land
layers = {'walk': [], 'grass': [], 'soil': [], 'conc': []}


def lay(kind, shape, color):
    global left
    if shape is not left:
        shape = shape.simplify(.05).buffer(0)
    g = merge(*[q for q in polygons(shape.intersection(left)) if q.area > .05])
    if g.is_empty:
        return
    left = merge(*polygons(left.difference(g)))
    hard = kind in ('walk', 'conc')
    scene.sheet(aceras if hard else verde, color, g, scene.walk_y, A.line if hard else None, fine)
    layers[kind].append(g)


north = lambda s0, s1, d0=0, d1=30: A.cut(plus(wN, -d1), plus(wN, -d0), s0, s1)
south = lambda s0, s1, d0=0, d1=30: A.cut(plus(eS, d0), plus(eS, d1), s0, s1)
FORE = G('a8a397', 'slab')
PAVER = G('a39a8c', 'paver')

# Walks to the entrances and the median stairs
walks = [scene.line(r) for r in ('w1324489181', 'w1324489182', 'w1324835885', 'w1324835888')]
lay('walk', merge(*[w.buffer(1.5, 2) for w in walks], *[Point(p).buffer(3.5, 3) for p in (entS, entN, footN, footS)],
                  Point(cross).buffer(4, 3)), WALKWAY)
# Median
lay('conc', merge(sepN, sepS).buffer(.2), G('8f8c84'))
wob = lambda f, k, ph=0: (lambda s: f(s)+k*sin(s*.23+ph)+k*.5*sin(s*.61+ph*2))
lay('conc', island.intersection(A.cut(-60, 20, 30, 200)), G('a19d93', 'slab'))
lay('conc', island.buffer(.1).difference(A.cut(wob(plus(iN, 2.6), .5), wob(plus(iS, -2.6), .5, 2), S0-5, 40, 3)), G('9a968c', 'slab'))
lay('soil', island.buffer(.1), G('857a68', 'soil'))
# bare soil in the shade of the viaduct east of the U-turn, grass along its edges and toward the end
lay('soil', A.cut(wob(plus(tM, -4.2), 1.3), wob(plus(tM, 3.6), 1.2, 1), 184, 254, 2.5).buffer(-1).buffer(1).intersection(median), G('8a6f55', 'soil'))
lay('grass', A.cut(-60, 20, 170, 254).intersection(median), G('7b8246', 'grass'))
lay('grass', median, G('6c8a3c', 'grass'))
# North side
lay('grass', north(S0, -12, 0, 2.2), LAWN)
lay('walk', north(S0, -12, 2.2, 4.2), WALKWAY)
lay('grass', north(S0, -12), G('6f8a40', 'grass'))
lay('walk', north(-12, 134, 0, 3.0), WALKWAY)
lay('conc', north(-12, 134), FORE)
lay('walk', north(134, 214, 0, 8.5), WALKWAY)
lay('conc', north(134, 214), FORE)
lay('walk', north(214, S1, 0, 1.8), WALKWAY)
lay('soil', A.cut(wob(lambda s: wN(s)-interp([(214, 16), (222, 14), (232, 4.5), (300, 4)], s), .8), wN, 214, S1, 2.5), G('82705a', 'soil'))
# South side
lay('walk', south(S0, 72), PAVER)
lay('walk', south(72, S1, 0, 2.8), WALKWAY)
lay('walk', side['w1324490461'].buffer(5, 2, cap_style='flat'), WALKWAY)
lay('soil', south(72, 94), G('857a66', 'soil'))
lay('grass', south(72, S1), G('58703a', 'grass'))
lay('grass', left, G('6f8a40', 'grass'))
scene.riser(bordes, G('857f73'), clip.exterior.difference(solid), lambda x, z: scene.terrain(x, z)-.2,
            lambda x, z: scene.road_y(x, z)-.01, 3)

# Paint ------------------------------------------------------------------------
WORN, EDGE = G('b3b0a7'), G('b39343')


def stripe(v, s0, s1, color=WORN, w=.13, dash=0, gap=0, keep=inside):
    s = s0
    while s < s1-.5:
        e = min(s1, s+dash) if dash else s1
        ribbon(marcas, color, plus(v, -w/2), plus(v, w/2), s, e, keep=keep)
        s = e+gap if dash else s1


P0, P1 = W_END+9, E_END-9
stripe(cE, P0, P1, dash=3, gap=7)
stripe(cW, P0, P1, dash=3, gap=7)
stripe(plus(eN, .3), P0, NOSE_S, EDGE, .11)
stripe(plus(wS, -.3), P0, NOSE_N, EDGE, .11)
stripe(plus(eN, .3), NOSE_S+22, P1, EDGE, .11)
stripe(plus(wS, -.3), NOSE_N+20, P1, EDGE, .11)
inner_k = inner.buffer(.05)
prepare(inner_k)
stripe(plus(inN, -.3), BEND, NOSE_N+4, EDGE, .11, keep=inner_k)
stripe(plus(inS, .3), BEND, NOSE_S+4, EDGE, .11, keep=inner_k)
stripe(plus(bN0, .35), P0+10, 170, EDGE, .11, keep=inner_k)
for s in (58, 240):
    for d in (-1.55, 1.55):
        p, a = A.at(s, cE(s)+d)
        arrow(scene, marcas, p, a, WORN, 4.5)
for s in (250, 75):
    for d in (-1.55, 1.55):
        p, a = A.at(s, cW(s)+d)
        arrow(scene, marcas, p, (-a[0], -a[1]), WORN, 4.5)
for s in (203, 196):
    p, a = A.at(s, inN(s)-2.2)
    arrow(scene, marcas, p, (-a[0], -a[1]), WORN, 4.0)
p, a = A.at(191, inS(191)+2.2)
arrow(scene, marcas, p, a, WORN, 4.0)
# zebra crossings over the two northern driveways
for ref, off in (('w692009182', 3.6), ('w692009183', 3.4)):
    hit = side[ref].intersection(LineString(A.run(plus(wN, -off), 0, 200, 2)))
    c = hit.coords[0]
    _, a = A.at(A.sv(*c)[0])
    scene.zebra(marcas, c, a, WIDE[ref]-.6, 3.0)
for s in range(10, 260, 45):
    for v in (eS(s)-.3, wN(s)+.3, eN(s)+.55):
        p, d = A.at(s, v)
        if inside.contains(Point(p)):
            kit.drain(detalles, *p, scene.road_y(*p), d, 1.0, .4)
for s, f, d in ((20, cE, 1), (110, cE, -1), (230, cE, 1), (90, cW, -1.2), (150, cW, 1), (240, cW, -1)):
    p, a = A.at(s, f(s)+d)
    kit.manhole(detalles, *p, scene.road_y(*p), a)

# Barriers with green posts ------------------------------------------------------
barrera = scene.part('Barreras', 'Mid Barreras de concreto de la isleta')
postes_v = scene.part('Barreras', 'Near Postes verdes de las barreras')
rieles = scene.part('Barreras', 'Mid Rieles verdes de las barreras')
GREEN = M('356b42')
runs_keep = merge(*[scene.run(r) for r in scene.plan['runs']]).buffer(.6)
prepare(runs_keep)
marks = []


def barrier(v, s0, s1, h=.7, posts=(None, None), nose=0, tip=C('cfa02c')):
    """Low tapered concrete barrier along an offset, with green posts and two rails."""
    prof = ((-.3, -.2), (-.22, .25), (-.12, h), (.12, h), (.22, .25), (.3, -.2))
    st = A.stops(s0, s1, 4)
    if nose:
        st = [s for s in st if s < s1-nose-1]+[s1-nose, s1-nose*.35, s1]

    def ring(s):
        k = 1 if not nose or s <= s1-nose else .25+.75*(s1-s)/nose
        y = scene.road_y(*A.p(s, v(s)))
        return [(*A.p(s, v(s)+o), y+(z*k if z > 0 else z)) for o, z in prof]
    rings = [ring(s) for s in st]
    for s, e, P, Q in zip(st, st[1:], rings, rings[1:]):
        col = tip if nose and s >= s1-nose-.01 else C('7f7c75')
        for j in range(5):
            barrera.face(col if j != 2 or col[1] != '7f7c75' else C('96938b'), P[j], Q[j], Q[j+1], P[j+1])
    barrera.face(C('7f7c75'), *rings[0])
    barrera.face(tip if nose else C('7f7c75'), *reversed(rings[-1]))
    marks.append(LineString(A.run(v, s0, s1)))
    a, b = posts[0] or s0, posts[1] or s1
    if b-a < 2:
        return
    top = lambda s, k: (*A.p(s, v(s)), scene.road_y(*A.p(s, v(s)))+h+k)
    rs = A.stops(a, b, 5)
    for s, e in zip(rs, rs[1:]):
        for k in (.06, .95):
            beam(rieles, GREEN, top(s, k), top(e, k), .06, .05)
    for s in A.stops(a, b, .6):
        (x, z, y), d = top(s, 0), A.at(s)[1]
        # two crossed blades read as a square post from every side
        for o in (d, (-d[1], d[0])):
            p, q = shift((x, z), o, -.05), shift((x, z), o, .05)
            postes_v.face(GREEN, (*p, y), (*q, y), (*q, y+.97), (*p, y+.97))


def safe_end(v, s0, s1):
    s = s1
    while s > s0 and any(runs_keep.contains(Point(A.p(s-i, v(s-i)))) for i in (0, .5, 1)):
        s -= .5
    return s


vN, vS = plus(wS, SEP/2), plus(eN, -SEP/2)
endN, endS = safe_end(vN, 170, NOSE_N), safe_end(vS, 170, NOSE_S)
print('barrier ends', endN, endS)
barrier(vN, SEP0+.5, endN, posts=(SEP0+1, 188), nose=5)
barrier(vS, SEP0+.5, endS, posts=(SEP0+1, endS-3), nose=2.5, tip=C('7f7c75'))

# Viaduct piers ----------------------------------------------------------------
pilas = scene.part('Viaducto', 'Pilas del viaducto')
main_tracks = {'tracks': [t for t in scene.plan['rails']['tracks'] if t['ref'] not in ('w1434636889', 'w1434639546')]}


class _Rails:
    plan = {'rails': main_tracks}


busy = merge(road_all.buffer(1.4), Point(footN).buffer(6), Point(footS).buffer(6), runs_keep.buffer(1.5),
             *[scene.line(r).buffer(4) for r in ('w1324835884', 'w1324835887')])
clear = Clear(solid, road_all)
piers = []
for s in (-5, 26, 198, 223, 248):
    for d in (0, 2, -2, 4, -4, 6, -6, 8):
        p = A.p(s+d, tM(s+d))
        (_, c1, _), (_, c2, _) = rail_at(_Rails, *p)[:2]
        c = ((c1[0]+c2[0])/2, (c1[1]+c2[1])/2)
        if not busy.contains(Point(c)) and clip.buffer(-1).contains(Point(c)) and not 596 < c[0] < 704:
            break
    else:
        print('no room for pier at', s)
        continue
    pier(pilas, *c, scene.terrain(*c), min(c1[2], c2[2])-1.6, axis(c1[:2], c2[:2]), half=dist(c1[:2], c2[:2])/2+.9)
    piers.append(c)
    clear.add(*c, 1.6)
    marks.append(Point(c).buffer(1.2))
print('piers', [(round(x), round(z)) for x, z in piers])
ceiling = max(q[2] for _, f, _ in pilas.faces for q in f)

# Railings and fences ------------------------------------------------------------
rejas = scene.part('Cercas', 'Mid Barandas y cercas')
mallas = scene.part('Cercas', 'Near Malla de las cercas')
FENCE = 3.4
DARKF = M('4a4f50')


def fence(v, s0, s1, h=2.0, color=DARKF):
    """Fence of posts and rails with a few wires."""
    pts = A.run(v, s0, s1, 3)
    rail(rejas, pts, lambda x, z: scene.walk_y(x, z), h, color, 3.0, (.08, 1.0), .07)
    run = samples(LineString(pts), 3)
    for p, q in zip(run, run[1:]):
        yp, yq = scene.walk_y(*p), scene.walk_y(*q)
        for k in (.25, .42, .6, .8):
            mallas.face(color, (*p, yp+h*k), (*q, yq+h*k), (*q, yq+h*k+.025), (*p, yp+h*k+.025))
        n = max(1, round(dist(p, q)/.75))
        d = axis(p, q)
        for i in range(1, n):
            c = shift(p, d, dist(p, q)*i/n)
            e, y = shift(c, d, .025), yp+(yq-yp)*i/n
            mallas.face(color, (*c, y+.15), (*e, y+.15), (*e, y+h), (*c, y+h))
    for p in samples(LineString(pts), 1.5):
        clear.add(*p, .3)
    marks.append(LineString(pts))


fv = plus(eS, FENCE)
fence(fv, 70, 82)
fence(fv, 91, 238)
# pipe railing at the back of the sidewalk near the east end
rail(rejas, A.run(fv, 240, E_END-3, 3), scene.walk_y, 1.05, M('b4b8b6'), 2.5, (.5, 1.0), .06)
for p in A.run(fv, 240, E_END-3, 1.5):
    clear.add(*p, .3)
# gate posts either side of the two southern driveways
for ref, v in (('w1324490461', 12.0), ('w180049503', 10.6)):
    s = A.sv(*side[ref].coords[0])[0]
    for k in (-1, 1):
        p, d = A.at(s+k*(WIDE[ref]/2+.4), v)
        y = scene.walk_y(*p)
        rejas.bar(C('8f8b82'), p, d, .4, .4, y-.8, y+2.2)
        clear.add(*p, .5)

# Poles and wires ----------------------------------------------------------------
postes = scene.part('Postes', 'Mid Postes de alumbrado y tendido')
cables = scene.part('Postes', 'Near Cables')
inner_c = clip.buffer(-.6)
prepare(inner_c)
keepout = merge(*[w.buffer(1.6) for w in walks], *[Point(p).buffer(5) for p in (entS, entN, footN, footS)],
                *[scene.outline(r).buffer(2.5) for r in raised_ids], runs_keep.buffer(.5))
prepare(keepout)


def spot(s, v, r=.5):
    for ds in (0, 2, -2, 4, -4, 6, -6):
        for dv in (0, .8, -.8, 1.6, -1.6):
            p, d = A.at(s+ds, v(s+ds)+dv)
            if inner_c.contains(Point(p)) and not keepout.contains(Point(p)) and clear.take(*p, r):
                return p, d
    return None, None


def line_of_poles(ss, v, h=11):
    tops = []
    for s in ss:
        p, d = spot(s, v, .4)
        if not p:
            continue
        y = scene.walk_y(*p)
        k = min(h, ceiling-y-.2)
        postes.post(C('a9a69d'), p, p, y-.9, y+.05, .2, .19, 4, False)
        kit.utility_pole(postes, *p, y, k, d)
        tops.append((p, d, y+k))
    if len(tops) > 1:
        for off, drop, sag in ((-.65, -.2, .6), (.65, -.2, .6), (0, -3.0, .8), (.1, -3.6, .9)):
            kit.wires(cables, [(*shift(p, d, 0, off), y+drop) for p, d, y in tops], sag, .018)
    return tops


def lamp(s, v, north=False, h=9):
    p, d = spot(s, v, .4)
    if p:
        y = scene.walk_y(*p)
        postes.post(C('a9a69d'), p, p, y-.9, y+.05, .2, .2, 4, False)
        kit.light_pole(postes, *p, y, d if north else (-d[0], -d[1]), min(h, ceiling-y-.6))


tn = line_of_poles((-26, 2, 30), plus(wN, -5.5))
line_of_poles((140, 172, 204, 236, 268), lambda s: wN(s)-(5.8 if s < 210 else 2.4))
ts = line_of_poles((-24, 8), plus(eS, 6.5))
line_of_poles((100, 150, 200, 236, 270), plus(eS, 3.1))
for tops in (tn, ts):
    if len(tops) > 1:
        p, d, y = tops[1]
        c = shift(p, d, 0, .5)
        postes.post(M('8d9294'), c, c, y-2.6, y-1.5, .3, .3, 8)
lamp(262, plus(wN, -3.0), True)
lamp(118, plus(wN, -.8), True)
# blank signs at the U-turn nose and on the south walk
for s, v, col in ((NOSE_N-6, inN(NOSE_N-6)+1.0, 'd8d6cc'), (14, eS(14)+1.0, 'b5523a'), (150, wN(150)-5.6, 'd6b23a')):
    p, d = spot(s, lambda _: v, .3)
    if p:
        kit.sign_post(postes, *p, scene.walk_y(*p)-.05, (-d[0], -d[1]), col, 'square')

# Palms and planting -------------------------------------------------------------
copas = scene.part('Arbolado', 'Near Copas de palmas y árboles')
troncos = scene.part('Arbolado', 'Palmas y árboles')
troncos_m = scene.part('Arbolado', 'Mid Palmas menores')
matas = scene.part('Arbolado', 'Near Arbustos y plantas')
count = 0


def tree(s, v, h=10, r=3.0, kind='palm'):
    global count
    for ds in (0, 2, -2, 4, -4):
        for dv in (0, 1, -1, 2):
            q = A.p(s+ds, v(s+ds)+dv)
            if inner_c.contains(Point(q)) and not keepout.contains(Point(q)) and \
                    not clear.hits(*q, 1.0 if kind == 'palm' else r*.6) and solid.distance(Point(q)) > r*.8:
                clear.add(*q, 1.6 if kind == 'palm' else r*.6)
                y = scene.walk_y(*q)-.1
                h = min(h, ceiling-y-(2.5 if kind == 'palm' else .8))
                count += 1
                if kind == 'palm':
                    flora.palm(scene, copas, troncos if count % 2 else troncos_m, *q, y, h, 14, r)
                elif kind == 'broad':
                    flora.broad_tree(scene, copas, troncos, *q, y, h, r)
                elif kind == 'feather':
                    flora.feathery_tree(scene, copas, troncos, *q, y, h, r)
                else:
                    flora.round_tree(scene, copas, troncos_m, *q, y, h, r, True)
                return
    print('no room for tree', s)


for i, s in enumerate(range(97, 202, 6)):
    tree(s+rng.uniform(-1, 1), plus(eS, 5.0+(i % 3)*1.7), rng.uniform(10, 13), 3.6)
for s, d, h in ((206, 6, 11), (218, 6, 10), (244, 6.5, 11), (256, 5.5, 12), (262, 8, 11), (268, 6, 10), (76, 7, 10), (-18, 8, 10)):
    tree(s, plus(eS, d), h, 3.4)
for s, d, h, r, k in ((212, 8, 9, 4, 'broad'), (230, 7.5, 8, 3.6, 'broad'), (238, 8, 9, 4, 'feather'),
                      (252, 8.5, 8, 3.5, 'broad'), (112, 9, 7, 3, 'feather'), (160, 9.5, 7, 3, 'feather')):
    tree(s, plus(eS, d), h, r, k)
for s in (140, 152, 164, 176):
    tree(s, plus(eS, 4.4), 4.2, 1.1, 'round')
tree(222, plus(wN, -8), 9, 4, 'broad')
tree(-22, plus(wN, -9), 8, 3.5, 'broad')
print('trees', count)


def bush(p, size):
    if inner_c.contains(Point(p)) and not keepout.contains(Point(p)) and clear.take(*p, size*.4):
        flora.shrub(scene, matas, *p, scene.walk_y(*p)-.1, size)


for a, b in ((93, 130), (134, 180), (184, 236), (242, 270)):
    flora.hedge(scene, matas, A.run(plus(eS, 4.5), a, b, 6), scene.walk_y, 1.3, 1.5, True)
for s in range(94, 272, 4):
    bush(A.p(s+rng.uniform(-1, 1), eS(s)+rng.uniform(5.8, 9)), rng.uniform(1.4, 2.6))
for s in range(218, 272, 6):
    bush(A.p(s, wN(s)-rng.uniform(6, 12)), rng.uniform(1.0, 1.8))
for s in range(-30, -13, 5):
    bush(A.p(s, wN(s)-rng.uniform(6, 11)), rng.uniform(1.0, 1.6))
for s, d in ((186, 1), (188, -2), (193, -3), (205, 3.5), (216, -4), (232, 3.8), (244, -3.5), (256, 1.5), (264, -1)):
    bush(A.p(s, tM(s)+d), rng.uniform(.6, 1.0))
for s in (104, 120, 136, 184, 214):
    p = A.p(s, eS(s)+6.0)
    if inner_c.contains(Point(p)) and clear.take(*p, .6):
        flora.heliconia(scene, matas, *p, scene.walk_y(*p), 1.6)
flora.tufts(scene, matas, merge(*layers['grass']).intersection(median).buffer(-.3), scene.walk_y, .35, .25)
flora.tufts(scene, matas, merge(*layers['soil']).intersection(A.cut(-40, 10, 170, 260)).buffer(-.3), scene.walk_y, .3, .3)

# Far level ----------------------------------------------------------------------
coarse = lambda g: merge(*[Polygon(q.exterior) for q in polygons(g.buffer(.5, 2).buffer(-.5, 2).simplify(1.2)) if q.area > 30])
far_road = coarse(road)
far_walk = coarse(merge(*layers['walk'], *layers['conc']).buffer(1, 2).buffer(-1, 2).difference(far_road))
far_rest = coarse(clip.difference(far_road).difference(far_walk))
inset = clip.buffer(-.8, 2)
scene.underlay([(SLAB_E, far_road.intersection(inset), scene.road_y), (LAWN, far_rest.intersection(inset), scene.walk_y),
                (WALKWAY, far_walk.intersection(inset), scene.walk_y)], 20, -.4)
print('uncovered', round(left.area, 2), 'floor', round(floor.area))

if __name__ == '__main__':
    scene.build('Carretera Transístmica at San Isidro station, San Miguelito. Concrete carriageways, median bus lanes, '
                'barriers with green posts, a U-turn, sidewalks, forecourts, viaduct piers, poles and palms. '
                'Kerb offsets, widths and heights are estimates from open street photos.')
