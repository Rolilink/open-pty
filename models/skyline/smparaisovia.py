# SPDX-License-Identifier: GPL-3.0-or-later
"""San Miguelito · Avenida Domingo Díaz at Paraíso station: carriageways, kerbs, median,
sidewalks, the Calle Progreso terrace, the footbridge by Calle Santa Cruz, bus shelters,
viaduct piers, poles and planting.

Mapped (OpenStreetMap): both carriageways, Calle Progreso and its link, every side street
mouth, footways, the two parking lots, the footbridge and its two stairs, two bus stops,
the Metro entrances and the tracks of Line 2.
Observed (Mapillary January 2024, Wikimedia Commons 168342829): three lanes each way with
dashed lines, edge lines and arrows; grass median turning into a raised earth median with
a steel guardrail east of x 2500; yellow kerbs under the station, at the stops and along the
north side; grass verge and sidewalk west of the station; bare soil under the station; grass
bank, densely overgrown between x 2225 and 2245 and low with scattered bushes further east,
below a concrete retaining wall with parapet along Calle Progreso; concrete slab paving
on Calle Progreso; concrete aprons at the fire station and the hardware shop; a steel
footbridge with a sheet roof passing under the viaduct, blue-roofed switchback stairs and
two long shelters with concrete backs.
Estimated: the shared kerb offsets of plan['section'] (eastbound centre 1.8 m north of its
mapped line), the terrace rise (5.6 m at most) and its approach embankment west of the clip, every width,
height and spacing, the deck clearance (5.7 m), pier spacing about 32 m, positions of trees,
poles, arrows and drains, the shortened lower flight of the north stair and the two shelters
moved clear of the kerb and the stairs. No lettering, brand or vehicle is reproduced.
"""
from bisect import bisect_right
from math import atan2, ceil, cos, dist, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, box, prepare, union_all, get_parts  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from miguelito_kit import (ASPHALT, CONCRETE, DRY, LAWN, PAINT_W, PAINT_Y, SOIL, WALKWAY, HillScene,  # noqa: E402
                           beam, interp, pier, rail_at, samples)
from street_kit import ROAD, WALK, Frame, axis, lines, polygons, shift, smooth  # noqa: E402
from street_section import KERB, YELLOW, Clear, arrow, merge  # noqa: E402

scene = HillScene(__file__, 1661)
rng = scene.rng
G = lambda c, f='plain': ('Ground', c, f)
C = lambda c: ('Concrete', c)
M = lambda c: ('Metal', c)


class Axis:
    """Street axis with continuous normals. v > 0 lies to the right (south)."""
    def __init__(self, line):
        self.line, f = line, Frame(line)
        t = [atan2(d[1], d[0]) for _, _, d, _ in f.segments]
        self.turns = [t[0], *[(a+b)/2 for a, b in zip(t, t[1:])], t[-1]]
        self.pts, self.marks = [s[0] for s in f.segments]+[f.segments[-1][1]], [*f.starts, f.length]
        self.length, self.lead = f.length, 0

    def at(self, s, v=0):
        i = min(len(self.marks)-2, max(0, bisect_right(self.marks, s)-1))
        t = min(1, max(-self.lead/(self.marks[1]), (s-self.marks[i])/(self.marks[i+1]-self.marks[i])))
        p, q = self.pts[i:i+2]
        g = self.turns[i]*(1-t)+self.turns[i+1]*t
        a = cos(g), sin(g)
        return shift((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t), a, 0, v), a

    def p(self, s, v=0):
        return self.at(s, v)[0]

    def sv(self, x, z):
        s = self.line.project(Point(x, z))
        if self.lead and s <= 0:
            (p, q) = self.pts[:2]
            d = axis(p, q)
            s = max(-self.lead, min(0, (x-p[0])*d[0]+(z-p[1])*d[1]))
        p, a = self.at(s)
        return s, (z-p[1])*a[0]-(x-p[0])*a[1]

    def S(self, x):
        return self.line.project(self.line.intersection(LineString([(x, -9000), (x, -5000)])))

    def stops(self, s0, s1, step=4):
        n = max(1, ceil((s1-s0)/step))
        return [s0+(s1-s0)*i/n for i in range(n+1)]

    def run(self, v, s0, s1, step=4):
        return [self.p(s, v(s) if callable(v) else v) for s in self.stops(s0, s1, step)]

    def cut(self, a, b, s0, s1, step=4):
        return Polygon([*self.run(a, s0, s1, step), *reversed(self.run(b, s0, s1, step))]).buffer(0)

    def follow(self, line, s0, s1, step=5):
        """Offset of another line from this axis, as a function of s."""
        tab = []
        for s in self.stops(s0, s1, step):
            hit = LineString([self.p(s, -60), self.p(s, 60)]).intersection(line)
            pts = [c for g in get_parts(hit) for c in g.coords]
            if pts:
                tab.append((s, min((self.sv(*c)[1] for c in pts), key=abs)))
        return lambda s: interp(tab, s)


def eased(line, reach=22, n=8):
    """Round the corners of the mapped centre line so the kerbs bend smoothly."""
    pts = list(line.simplify(.05).coords)
    out = [pts[0]]
    for p, q, r in zip(pts, pts[1:], pts[2:]):
        c, d = min(reach, dist(p, q)*.45), min(reach, dist(q, r)*.45)
        u, v = shift(q, axis(p, q), -c), shift(q, axis(q, r), d)
        out += [tuple((1-k)**2*u[i]+2*k*(1-k)*q[i]+k*k*v[i] for i in (0, 1)) for k in (j/n for j in range(n+1))]
    return LineString([*out, pts[-1]])


sec = scene.plan['section']
A = Axis(eased(scene.line(sec['axis']).intersection(scene.frame.buffer(60))))
S0, S1 = 50, 525
K0, K1 = (A.S(x) for x in sec['keep'])
W0, E1 = 74, 503                       # where the blend reaches the mapped lines
west = A.follow(scene.line('w81816512'), S0, S1)
half = scene.plan['widths']['w29425444']/2


def mix(s):
    if s < K0:
        # West of the shared stretch the photos show a nearly straight kerb, so most of the
        # return to the mapped line happens in the first 30 m inside the clip.
        return interp([(W0-6, 0), (W0, .08), (W0+8, .35), (W0+16, .62), (W0+24, .82), (W0+32, .93), (W0+40, .98), (K0, 1)], s)
    # mostly linear, so the shift spreads evenly and adds no kink of its own
    k = min(1, max(0, (E1-s)/(E1-K1) if s > K1 else 1))
    return .6*k+.4*smooth(k)


def edge(name, k):
    fixed = sec[name][k]
    def v(s):
        base = (0 if name == 'eastbound' else west(s))+(-half if k == 0 else half)
        return base+(fixed-base)*mix(s)
    return v


eN, eS, wN, wS = edge('eastbound', 0), edge('eastbound', 1), edge('westbound', 0), edge('westbound', 1)
plus = lambda f, d: (lambda s: f(s)+d)
frac = lambda a, b, t: (lambda s: a(s)+(b(s)-a(s))*t)
mid = frac(wS, eN, .5)
X = A.S

# Carriageways ---------------------------------------------------------------
keepbox = A.cut(-40, 40, K0, K1)
east, westw = A.cut(eN, eS, S0, S1, 3), A.cut(wN, wS, S0, S1, 3)
for name, g in (('eastbound', east), ('westbound', westw)):
    shared = scene.lanes(name).intersection(keepbox)
    off = shared.symmetric_difference(g.intersection(keepbox)).area
    print(name, 'differs from scene.lanes by', round(off, 1), 'm2 of', round(shared.area))
    assert off < shared.area*.02
median = A.cut(wS, eN, S0, S1, 3)
clip = scene.clip
raised_ids = {'w684868253', 'w1324840697', 'w1324840698'}       # elevated: the floor runs beneath
solid = merge(*[g for k, g in scene.footprints.items() if k not in raised_ids and g.distance(clip) < 30])
floor = clip.difference(solid)

near_clip = clip.buffer(25)
side, paved = {}, {}
for ref, rows in scene.plan['roads'].items():
    for r in rows:
        if r['bridge'] or r['width'] < 3 or ref in ('w29425444', 'w81816512'):
            continue
        line = max(lines(LineString(r['points']).intersection(near_clip)), key=lambda g: g.length)
        pts = list(line.coords)
        if ref == 'w179856342':      # carry the link on into the shifted carriageway
            s, v = A.sv(*pts[-1])
            pts += [A.p(s+8, -1.5)]
        if ref == 'w387031494':
            s, v = A.sv(*pts[0])
            pts = [A.p(s+14, -12.5), *pts]
        line = LineString(pts)
        side[ref] = line
        paved[ref] = line.buffer(r['width']/2, 3, cap_style='flat', join_style='round')
# Round the junction of Progreso, Santa Clara and the link.
junction = Point(2370.13, -6604.8).buffer(4.2, 4)
lot = scene.outline('w1383387917')
prog = side['w179845093']
lot_mouth = merge(lot, Polygon([A.p(186, 20), A.p(219, 20), A.p(219, 30), A.p(190, 34)]))
clinic_lot = scene.outline('w1284448468')
fire = A.cut(-45, plus(wN, .5), 134, 152)          # open apron in front of the fire station bays
# paved shoulder at road level along the stadium wall
shoulder = A.cut(lambda s: wN(s)-interp([(160, 0), (168, 2.6), (206, 2.6), (214, 0)], s), plus(wN, .3), 160, 214, 2)
# aprons rise to the walk level that the neighbouring fences and yards stand on
scene.table(A.cut(-60, -23.5, 125, 162), 4.5)
scene.table(clinic_lot.buffer(-.5), 2.0)
drive = merge(east, westw, *paved.values(), junction)
soft = drive.buffer(2.5, 3).buffer(-2.5, 3).difference(drive)
soft = merge(*[g for g in polygons(soft) if g.area > .3 and g.distance(median) > 1])
road_all = merge(drive, soft, lot_mouth, fire, clinic_lot, shoulder).difference(median)
road_all = road_all.simplify(.04)
road = road_all.intersection(floor)
land = floor.difference(road_all)

# Terrace edge ---------------------------------------------------------------
edge_line, T = scene.terraces[0]
E = Axis(edge_line.simplify(.2))
E.lead = 12
WV = -.5          # retaining wall, just below the terrace edge
WEST = clip.bounds[0]
WALL0, WALL1 = -8, 130
CLIPW = box(WEST, -9000, 9000, -5000)


def rise(s):
    return interp(T['profile'], s)*max(0, 1+min(0, s)/T.get('lead', 1))


def share(s):
    """Part of the rise taken by the grass bank. The rest is wall."""
    return interp([(-10, .3), (16, .32), (26, .5), (118, .5), (130, 1)], s)


def _foot(s):
    a, v = A.sv(*E.p(s, 0))
    full = max(-9.5, (eS(a)+5.2)-v)          # a short grass strip behind the sidewalk, then the steep bank
    return full+(-4.0-full)*smooth((s-78)/16)   # under the station it keeps to the shared profile


FOOTS = [(-10, _foot(0))]+[(s, _foot(s)) for s in E.stops(0, E.length, 4)]
foot = lambda s: interp(FOOTS, s)


def bank_h(s, t):
    """Height of the bank over the terrain at share t of the way from its foot to the wall."""
    t = min(1, max(0, t))
    return rise(s)*share(s)*interp([(0, 0), (.2, .12), (.35, .42), (.55, .72), (.8, .92), (1, 1)], t)


def bank_y(x, z):
    s, v = E.sv(x, z)
    f0 = foot(s)
    if s >= E.length or v <= f0:
        return scene.walk_y(x, z)
    return scene.terrain(x, z)+WALK+bank_h(s, (v-f0)/(WV-f0))


def upper_y(x, z):
    s, v = E.sv(x, z)
    if s < E.length and WV-1 < v < 1:
        return scene.terrain(x, z)+WALK+rise(s)
    return scene.walk_y(x, z)


below = E.cut(foot, WV, WALL0, E.length, 3).intersection(CLIPW)
above = E.cut(WV, 1.2, WALL0, E.length, 3).intersection(CLIPW)
below_p = below.buffer(.01)
scene.banks = None      # the bank is meshed on its own below
prepare(below_p)


def ground_y(x, z):
    return bank_y(x, z) if below_p.contains(Point(x, z)) else upper_y(x, z)


def on_west(v):
    """Station along the terrace edge where offset v crosses the west clip edge."""
    p, q = E.p(0, v), E.p(-1, v)
    return -(WEST-p[0])/(q[0]-p[0])


# Floor zones ----------------------------------------------------------------
calzada = scene.part('Calzadas', 'Mid Calzadas de la avenida')
calles = scene.part('Calzadas', 'Mid Calles, patios y estacionamientos')
aceras = scene.part('Aceras', 'Mid Aceras y senderos')
verde = scene.part('Aceras', 'Mid Grama y tierra')
bordes = scene.part('Aceras', 'Mid Bordillos y cunetas')
isleta = scene.part('Aceras', 'Mid Isleta central')
marcas = scene.part('Calzadas', 'Near Pintura vial')
detalles = scene.part('Calzadas', 'Near Rejillas, tapas y coronas de bordillo')

GUTTER = G('6f6e69', 'slab')
main = merge(east, westw).intersection(road)
inside = main.buffer(.05)
prepare(inside)


def ribbon(part, color, a, b, s0, s1, y, lift=.015, step=5, keep=None, fill=None):
    """Cheap strip of quads between two offsets, laid over a floor."""
    st = A.stops(s0, s1, step)
    for s, e in zip(st, st[1:]):
        q = [A.p(s, a(s)), A.p(e, a(e)), A.p(e, b(e)), A.p(s, b(s))]
        if keep is not None and not all(keep.contains(Point(c)) for c in q):
            if fill is not None:
                scene.sheet(part, color, Polygon(q).intersection(fill), y, offset=lift)
            continue
        part.face(color, *[(*c, y(*c)+lift) for c in q], uv=[(s, 0), (e, 0), (e, b(e)-a(e)), (s, b(s)-a(s))])


mouths = merge(*paved.values(), fire, shoulder).buffer(.5)
gutter = merge(A.cut(plus(eS, -.4), eS, S0, S1), A.cut(wN, plus(wN, .4), S0, S1)).intersection(main).difference(mouths)
scene.sheet(calzada, G('4f5154', 'asphalt'), main, scene.road_y)
gk = gutter.buffer(.06)
prepare(gk)
ribbon(bordes, GUTTER, plus(eS, -.4), eS, S0, S1, scene.road_y, .015, 4, gk, gutter)
ribbon(bordes, GUTTER, wN, plus(wN, .4), S0, S1, scene.road_y, .015, 4, gk, gutter)
rest = road.difference(main)
concrete_roads = merge(paved['w179845093'], paved['w623142791'], paved['w559886609'], paved['w179856342'].buffer(3),
                       junction, lot_mouth, paved['w1284448469'], clinic_lot, fire, shoulder)
conc = rest.intersection(concrete_roads)
apron = conc.intersection(merge(fire, shoulder))
scene.sheet(calles, G('8f8c84', 'slab'), apron, scene.road_y, along=A.line, fine=fire)
scene.sheet(calles, G('a19c90', 'slab'), conc.difference(apron), scene.road_y, along=prog, fine=paved['w1284448469'].buffer(1))
scene.sheet(calles, G('5d5e5f', 'asphalt'), rest.difference(conc), scene.road_y)

# Kerbs: only where raised ground meets the road inside the clip.
kerb_edge = road_all.boundary.intersection(land.buffer(.05)).difference(clip.exterior.buffer(.05))
yellow = merge(A.cut(plus(eS, -.5), plus(eS, .6), X(2292), X(2408)), A.cut(plus(eS, -.5), plus(eS, .6), X(2540), X(2592)),
               A.cut(plus(wN, -.6), plus(wN, .5), S0, X(2300)), A.cut(plus(wN, -3.2), plus(wN, .5), X(2296), X(2420)),
               A.cut(plus(wN, -.6), plus(wN, .5), X(2560), X(2600)), A.cut(plus(wS, -.6), plus(eN, .5), S0, X(2240)),
               A.cut(plus(wS, -.6), plus(eN, .5), X(2290), X(2330)))
low = lambda x, z: scene.road_y(x, z)-.04
prepare(road_all)


def kerb(shape, color):
    """Kerb face and a 18 cm top course laid just over the paving."""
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
layers = {'walk': [], 'grass': [], 'dry': [], 'soil': [], 'conc': []}


def lay(kind, shape, color, part=None, y=None):
    global left
    if shape is not left:
        shape = shape.simplify(.05).buffer(0)
    g = merge(*[q for q in polygons(shape.intersection(left)) if q.area > .05])
    if g.is_empty:
        return
    left = merge(*polygons(left.difference(g)))
    part = part or (aceras if kind in ('walk', 'conc') else verde)
    along = A.line if kind in ('walk', 'conc') else None
    if y:
        scene.sheet(part, color, g, y, along)
    else:
        b, u = g.intersection(below), g.intersection(above)
        scene.sheet(part, color, g.difference(below).difference(above), scene.walk_y, along)
        scene.sheet(part, color, b, bank_y, along)
        scene.sheet(part, color, u, upper_y, along)
    layers[kind].append(g)


# Median
MED = X(2498)
for s0, s1, col, kind in ((S0, MED, G('72883f', 'grass'), 'grass'), (MED, S1, G('85725a', 'soil'), 'soil')):
    g = A.cut(wS, eN, s0, s1, 3).intersection(left)
    layers[kind].append(g)
    left = left.difference(A.cut(plus(wS, -.1), plus(eN, .1), s0, s1, 3))
    gk2 = g.buffer(.08)
    prepare(gk2)
    ribbon(isleta, col, wS, eN, s0, s1, scene.walk_y, 0, 4, gk2, g)

# Bank and shoulder of the terrace, meshed along the edge
talud = scene.part('Muro', 'Mid Talud de Calle Progreso')
bst = [WALL0, *E.stops(-2, E.length, 3)]
rows = (0, .2, .35, .55, .8, 1)
grid = []
for s in bst:
    f0 = foot(s)
    row = []
    for k in rows:
        v = f0+(WV-f0)*k
        u = on_west(v) if s == WALL0 else s
        p = E.p(u, v)
        row.append((*p, scene.terrain(*p)+WALK+bank_h(u, k)))
    grid.append(row)
for i, (g0, g1) in enumerate(zip(grid, grid[1:])):
    for j in range(len(rows)-1):
        col = G('7d8443', 'grass') if j < 1 or bst[i] < 22 else G('6f7c40', 'grass') if bst[i] < 100 else DRY
        if j >= 1 and 40 <= bst[i] < 100 and (i*7+j*3) % 9 < 2:
            col = G('857a58', 'soil')
        talud.face(col, g0[j], g1[j], g1[j+1], g0[j+1], uv=[(bst[i], j*2), (bst[i+1], j*2), (bst[i+1], j*2+2), (bst[i], j*2+2)])
layers['grass'].append(below)
left = merge(*polygons(left.difference(below)))
lay('conc', E.cut(WV, 1.6, WALL0, WALL1, 3), G('9a958a', 'slab'))

# Sidewalks
walkN = A.follow(scene.line('w1351270536'), 60, 447)
nwalk = lambda s: min(walkN(s), wN(s)-1.0)
vergeN = lambda s: wN(s)-interp([(60, 1.6), (125, 1.4), (132, 0)], s)
# north: verge then walk west of the fire station, walk at the kerb elsewhere
lay('grass', A.cut(vergeN, wN, S0, 132), LAWN)
lay('walk', A.cut(lambda s: min(nwalk(s)-1.1, vergeN(s)-2.0), vergeN, S0, 132), WALKWAY)
lay('walk', A.cut(lambda s: min(nwalk(s)-1.2, wN(s)-2.6), wN, 132, 160), WALKWAY)
lay('walk', A.cut(plus(wN, -4.6), wN, 160, 214), WALKWAY)
lay('walk', A.cut(lambda s: min(nwalk(s)-1.2, wN(s)-2.6), wN, 214, 450), WALKWAY)
lay('walk', scene.line('w1351270543').buffer(1.0, cap_style='flat'), WALKWAY)   # up to the public steps
lay('walk', A.cut(plus(wN, -3.2), wN, 450, S1), WALKWAY)
lay('conc', A.cut(-30, wN, 90, 160), G('9a968c', 'slab'))                 # clinic and fire station fronts
lay('conc', A.cut(-32, wN, 160, 171), G('a6a196', 'slab'))
# Metro entrances
entN, entS = scene.spot('n12259341074'), scene.spot('n12259341099')
lay('walk', merge(A.cut(-34, wN, 212, 262), Point(entN).buffer(4), scene.line('w1266553501').buffer(1.6)), WALKWAY)
lay('walk', merge(A.cut(18, 46, 219.5, 262), Point(entS).buffer(4), scene.line('w1324840700').buffer(1.8)), WALKWAY)
# south
ST0, ST1 = 168, 286
lay('grass', A.cut(eS, plus(eS, 1.4), S0, ST0), LAWN)
lay('walk', A.cut(plus(eS, 1.4), plus(eS, 3.3), S0, ST0+4), WALKWAY)
lay('walk', A.cut(eS, plus(eS, 2.6), ST1-6, S1), WALKWAY)
lay('walk', A.cut(eS, 14.5, 460, 494), WALKWAY)                            # plaza at the south stop and stair
lay('walk', A.cut(-31, wN, 466, 500), WALKWAY)                             # plaza at the north stop and stair
for ref in ('w1230951874', 'w1265319427', 'w1426506714', 'w835116161', 'w835116176'):
    lay('walk', LineString(scene.plan['roads'][ref][0]['points']).buffer(1.1, 2, cap_style='flat'), WALKWAY)
lay('walk', prog.buffer(5.0, 3, cap_style='flat'), WALKWAY)                   # walks along Calle Progreso
lay('walk', side['w559886609'].buffer(5.0, 3, cap_style='flat'), WALKWAY)
lay('walk', side['w179845094'].buffer(5.0, 3, cap_style='flat'), WALKWAY)
lay('walk', side['w518431911'].buffer(5.0, 3, cap_style='flat'), WALKWAY)
# aprons
lay('conc', A.cut(eS, 22, X(2506), X(2540)), G('aaa598', 'slab'))          # hardware shop apron
lay('soil', A.cut(eS, 14, X(2540), 462), G('857a66', 'soil'))
lay('conc', A.cut(-25, wN, X(2486), X(2540)), G('9d998f', 'slab'))         # parking apron on the north side
lay('conc', A.cut(eS, 14, 262, 284), G('a29e94', 'slab'))
lay('conc', A.cut(-30, wN, 262, 272), G('a29e94', 'slab'))
# streams as gravel beds
for ref in ('w1391161343', 'w1391161377'):
    lay('soil', scene.line(ref).buffer(.9, 2), G('6f6452', 'soil'))
lay('dry', A.cut(eS, 16, 240, 262), G('7f7a4c', 'grass'))
lay('soil', A.cut(eS, 16, ST0+18, 240), G('756650', 'soil'))               # bare earth under the station
lay('dry', A.cut(eS, 16, ST0, ST0+18), DRY)
lay('dry', A.cut(eS, 13, 290, 462), G('8b8658', 'grass'))                  # worn ground under the viaduct
lay('soil', A.cut(plus(wN, -7), wN, 272, 318), G('7c7058', 'soil'))
lay('grass', left, G('6a833c', 'grass'))
high_edge = clip.exterior.intersection(E.cut(-12, 45, WALL0, E.length, 6))
scene.riser(bordes, G('857f73'), clip.exterior.difference(solid).difference(high_edge), lambda x, z: scene.terrain(x, z)-.2, lambda x, z: scene.road_y(x, z)-.01, 5)
scene.riser(bordes, G('857f73'), high_edge.difference(solid), lambda x, z: scene.terrain(x, z)-.2, lambda x, z: ground_y(x, z)-.16, 2.5)

# Retaining wall -------------------------------------------------------------
muro = scene.part('Muro', 'Muro de contención de Calle Progreso')
muro_n = scene.part('Muro', 'Near Juntas del muro')
# Approach embankment west of the clip: a 9.5 m deck along Calle Progreso.
ap0, ap1 = tuple(scene.line('w179845093').coords[0]), tuple(scene.line('w179845093').coords[1])
ad = axis(ap0, ap1)
AW = 4.75
on_road = lambda x, v: shift(ap0, ad, (x-ap0[0]+v*ad[1])/ad[0], v)
# ease the deck sideways near the clip so its north wall continues the main wall
ease = E.sv(*on_road(WEST, -AW+.15))[1]-WV
at_x = lambda x, v: on_road(x, v-ease*smooth((x-2174)/(WEST-2174)))
stops = [on_west(WV), *E.stops(0, WALL1, 3)]
wpt = E.p
for a, b in zip(stops, stops[1:]):
    def col(s):
        k = smooth((1-share(s))/.25)
        g0 = scene.terrain(*wpt(s, WV))
        return g0+WALK+rise(s)+1.0*k, g0-.3
    (ta, la), (tb, lb) = col(a), col(b)
    q = [wpt(a, WV-.15), wpt(b, WV-.15), wpt(b, WV+.15), wpt(a, WV+.15)]
    lo = [(*q[0], la), (*q[1], lb), (*q[2], lb), (*q[3], la)]
    hi = [(*q[0], ta), (*q[1], tb), (*q[2], tb), (*q[3], ta)]
    muro.face(C('c4c0b6'), *hi)
    for i in range(4):
        muro.face(C('9a978e' if i else '8f8c83'), lo[i-1], lo[i], hi[i], hi[i-1])
    # paler parapet band and a darker damp foot
    for h0, h1, c in ((-1.0, 0, 'c2bfb6'), (-1.3, -1.0, '77746c'), (-2.3, -2.2, '7f7c74'), (-3.3, -3.2, '7f7c74')):
        p, r = wpt(a, WV-.17), wpt(b, WV-.17)
        muro_n.face(C(c), (*p, ta+h0), (*r, tb+h0), (*r, tb+h1), (*p, ta+h1))
    p, d = wpt(a, WV-.17), E.at(a, WV)[1]
    muro_n.bar(C('8f8c83'), p, d, .08, .04, la, ta-.05)

rampa = scene.part('Muro', 'Terraplén de acceso a Calle Progreso')
AX = [2174+(WEST-2174)*i/13 for i in range(14)]
app_lift = lambda x: scene.lift(*at_x(x, 0))
app_y = lambda x, p: scene.terrain(*p)+ROAD+app_lift(x)
bands = ((-AW+.3, -3.5, WALK-ROAD, WALKWAY), (-3.5, 0, 0, G('a19c90', 'slab')), (0, 3.5, 0, G('a19c90', 'slab')), (3.5, AW, WALK-ROAD, WALKWAY))
for x0, x1 in zip(AX, AX[1:]):
    def P(x, v, h=0):
        p = at_x(x, v)
        return (*p, app_y(x, p)+h)
    def low(x, v):
        p = at_x(x, v)
        return (*p, scene.terrain(*p)-.4)
    for v0, v1, h, col in bands:
        rampa.face(col, P(x0, v0, h), P(x1, v0, h), P(x1, v1, h), P(x0, v1, h), uv=[(x0-2174, v0), (x1-2174, v0), (x1-2174, v1), (x0-2174, v1)])
    k = WALK-ROAD
    rampa.face(KERB, P(x1, -3.5), P(x0, -3.5), P(x0, -3.5, k), P(x1, -3.5, k))
    rampa.face(KERB, P(x0, 3.5), P(x1, 3.5), P(x1, 3.5, k), P(x0, 3.5, k))
    rampa.face(C('8f8c83'), low(x1, AW), low(x0, AW), P(x0, AW, k), P(x1, AW, k))       # south side
    h0, h1 = (k+1.0*smooth(app_lift(x)/1.5) for x in (x0, x1))
    n0, n1 = -AW, -AW+.3
    lo = [low(x0, n0), low(x1, n0), low(x1, n1), low(x0, n1)]
    hi = [P(x0, n0, h0), P(x1, n0, h1), P(x1, n1, h1), P(x0, n1, h0)]
    rampa.face(C('c4c0b6'), *hi)
    for i in (1, 3) if x0 > 2174 else (0, 1, 3):
        rampa.face(C('8f8c83' if i == 1 else '9a978e'), lo[i-1], lo[i], hi[i], hi[i-1])
    if x0 == 2174:
        rampa.face(C('8f8c83'), low(x0, AW), low(x0, n1), P(x0, n1), P(x0, AW))

# Raised earth median with a guardrail ------------------------------------------
guard = scene.part('Aceras', 'Mid Defensa de la isleta')
lomo = scene.part('Aceras', 'Mid Lomo de tierra de la isleta')
cables_g = scene.part('Aceras', 'Near Postes de la defensa')
gs = A.stops(MED+1, 503, 3)


def mound(s):
    c, w = mid(s), (eN(s)-wS(s))/2-.05
    h = .6*smooth((s-MED)/6)
    y = scene.walk_y(*A.p(s, c))
    return [(*A.p(s, c+w*k), y+h*q-.05) for k, q in ((-1, 0), (-.55, .75), (-.2, 1), (.2, 1), (.55, .75), (1, 0))]


for i, (a, b) in enumerate(zip(gs, gs[1:])):
    P, Q = mound(a), mound(b)
    for j in range(5):
        col = G('7c6a52', 'soil') if j in (0, 4) else G('8a7a5c', 'soil') if (i+j) % 3 else G('7f7d4c', 'grass')
        lomo.face(col, P[j], Q[j], Q[j+1], P[j+1], uv=[(a, j), (b, j), (b, j+1), (a, j+1)])
    if MED+4 < a:
        pa, pb = A.p(a, mid(a)), A.p(b, mid(b))
        ya, yb = scene.walk_y(*pa)+.55, scene.walk_y(*pb)+.55
        beam(cables_g, M('3e4144'), (*pa, ya-.3), (*pa, ya+.75), .14)
        beam(guard, M('6d7275'), (*pa, ya+.6), (*pb, yb+.6), .1, .32)

# Paint ------------------------------------------------------------------------
def stripe(v, s0, s1, color=PAINT_W, w=.13, dash=0, gap=0):
    s = s0
    while s < s1-.5:
        e = min(s1, s+dash) if dash else s1
        ribbon(marcas, color, plus(v, -w/2), plus(v, w/2), s, e, scene.road_y, .02, 4, inside)
        s = e+gap if dash else s1


for a, b in ((eN, eS), (wN, wS)):
    for t in (1/3, 2/3):
        stripe(frac(a, b, t), 64, 508, dash=3, gap=6)
    stripe(plus(a, .75 if a is wN else .3), 64, 508)
    stripe(plus(b, -.75 if b is eS else -.3), 64, 508)
for x in (2258, 2446, 2508, 2590):
    for t in (1/6, .5, 5/6):
        s = X(x)
        p, d = A.at(s, frac(eN, eS, t)(s))
        if main.buffer(-.5).contains(Point(A.p(s+4.5, frac(eN, eS, t)(s)))):
            arrow(scene, marcas, p, d, PAINT_W, 4.5)
for x in (2335, 2236, 2420):
    for t in (1/6, .5, 5/6):
        s = X(x)
        p, d = A.at(s, frac(wN, wS, t)(s))
        arrow(scene, marcas, p, (-d[0], -d[1]), PAINT_W, 4.5)
# zebra crossings over the side street mouths
for ref, v in (('w179845094', 9.5), ('w518431911', -22.5)):
    hit = side[ref].intersection(LineString(A.run(v, 430, 510)))
    c = hit.coords[0]
    s = side[ref].project(hit)
    d = axis(side[ref].interpolate(s-.5).coords[0], side[ref].interpolate(s+.5).coords[0])
    scene.zebra(marcas, c, (-d[1], d[0]), 6.4, 2.6)
# drains and covers
for s in range(90, 500, 38):
    for v in (eS(s)-.25, wN(s)+.25):
        p, d = A.at(s, v)
        if gutter.buffer(.3).contains(Point(p)):
            kit.drain(detalles, *p, scene.road_y(*p), d, 1.0, .4)
for x, v in ((2240, 1.2), (2296, 1.0), (2535, 1.0), (2320, -15.5), (2425, -11)):
    p, d = A.at(X(x), v)
    kit.manhole(detalles, *p, scene.road_y(*p), d)

# Viaduct piers ----------------------------------------------------------------
tracks = [LineString([p[:2] for p in t['points']]) for t in scene.plan['rails']['tracks']]
tN, tS = A.follow(tracks[1], S0, S1), A.follow(tracks[0], S0, S1)
tM = frac(tN, tS, .5)
pilas = scene.part('Viaducto', 'Pilas del viaducto')
station = scene.outline('w684868253')
stairs_s, stairs_n = scene.line('w1260670682'), scene.line('w382316922')
bridge = scene.line('w1260670683')
busy = merge(stairs_s.buffer(3.2), bridge.buffer(3.5), road_all.buffer(1.3))
ref0 = scene.plan['rails']['piers'][0]
s_ref = A.sv(ref0['x'], ref0['z'])[0]
clear = Clear(solid, road_all)
yards = Clear(merge(*[g.buffer(3.2, 2) for k, g in scene.footprints.items() if k not in raised_ids and g.distance(clip) < 30
                      and A.sv(g.centroid.x, g.centroid.y)[1] > 0]))
piers = []
s = s_ref-32
while s > 60:
    for d in (0, -3, 3, -6, 6, -9, 9, 12):
        p, a = A.at(s+d, tM(s+d))
        if not busy.contains(Point(p)) and clip.buffer(-1).contains(Point(p)):
            break
    else:
        s -= 32
        continue
    if station.buffer(8).contains(Point(p)):
        s -= 32
        continue
    (_, c1, d1), (_, c2, _) = rail_at(scene, *p)[:2]
    c = ((c1[0]+c2[0])/2, (c1[1]+c2[1])/2)
    top = min(c1[2], c2[2])-1.6
    pier(pilas, *c, min(scene.terrain(*c), ground_y(*c)), top, axis(c1[:2], c2[:2]), half=dist(c1[:2], c2[:2])/2+.9)
    piers.append(c)
    clear.add(*c, 1.6)
    s -= 32
print('piers', [(round(x), round(z)) for x, z in piers])

# Footbridge -------------------------------------------------------------------
puente = scene.part('Puente peatonal', 'Puente peatonal · w1260670683')
puente_m = scene.part('Puente peatonal', 'Mid Barandas y techo del puente')
puente_n = scene.part('Puente peatonal', 'Near Malla del puente')
STEEL, DARKS, SHEET, BLUE = M('5f676c'), M('474e53'), G('8f9fad', 'zinc'), G('3f6f9e', 'zinc')
bn, bs = bridge.coords[0], bridge.coords[-1]
bd, BL = axis(bn, bs), dist(bn, bs)
over = [scene.road_y(*shift(bn, bd, u)) for u in range(int(BL)+1) if road_all.contains(Point(shift(bn, bd, u)))]
girder = min(c[2] for _, c, _ in rail_at(scene, *bs))-1.6
roof_h = 2.6
deck = min(max(over)+5.7+.85, girder-.3-roof_h)      # about 5.7 m clear, always under the viaduct girders
under = deck-.85
print('deck clearance', round(under-max(over), 2), 'roof to girder', round(girder-deck-roof_h, 2))
B = lambda u, v, h: (*shift(bn, bd, u, v), h)


def slab(part, color, o, d, u0, u1, v0, v1, h0, h1, foot=True):
    q = [shift(o, d, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    part.solid(color, [(*k, h0) for k in q], [(*k, h1) for k in q], foot)


def canopy(part, o, d, u0, u1, w, h0, h1, color=SHEET, lift=.25):
    """Shallow arched sheet roof from u0 at h0 to u1 at h1."""
    prof = [(-w, 0), (-w*.55, lift*.8), (0, lift), (w*.55, lift*.8), (w, 0)]
    for (va, ha), (vb, hb) in zip(prof, prof[1:]):
        q = [(*shift(o, d, u0, va), h0+ha), (*shift(o, d, u1, va), h1+ha), (*shift(o, d, u1, vb), h1+hb), (*shift(o, d, u0, vb), h0+hb)]
        part.face(color, *q, uv=[(u0, va), (u1, va), (u1, vb), (u0, vb)])
        part.face(C('6c6f70'), *[(x, z, y-.04) for x, z, y in reversed(q)])


def mesh(part, p, q, h=1.9, step=.5):
    """Railing with posts, rails and fine bars between two 3D points."""
    L = dist(p[:2], q[:2])
    at = lambda t, k: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t, p[2]+(q[2]-p[2])*t+k)
    for k in (.1, h*.55, h):
        beam(part if k == h else puente_n, STEEL, at(0, k), at(1, k), .05)
    n = max(1, round(L/2.2))
    for i in range(n+1):
        beam(part, STEEL, at(i/n, 0), at(i/n, h), .06)
    n = max(1, round(L/step))
    for i in range(n):
        t0, t1 = (i+.5)/n, (i+.5)/n+.025/L
        puente_n.face(M('8b9296'), at(t0, .1), at(t1, .1), at(t1, h), at(t0, h))


HW = 1.1
slab(puente, DARKS, bn, bd, -1.1, BL+1.1, -HW, HW, deck-.25, deck)
for v in (-.95, .95):
    slab(puente, STEEL, bn, bd, -1.0, BL+1.0, v-.1, v+.1, under, deck-.25)
slab(puente_m, C('9b978e'), bn, bd, -1.1, BL+1.1, -HW+.05, HW-.05, deck, deck+.02, False)
canopy(puente, bn, bd, -1.3, BL+1.3, 1.35, deck+roof_h-.25, deck+roof_h-.25, SHEET, .3)
for v in (-1.35, 1.35):
    slab(puente, M('7d8c99'), bn, bd, -1.3, BL+1.3, v-.03, v+.03, deck+roof_h-.5, deck+roof_h-.25)
for i in range(13):
    u = -1.1+(BL+2.2)*i/12
    for v in (-HW+.05, HW-.05):
        beam(puente_m, STEEL, B(u, v, deck), B(u, v, deck+roof_h-.25), .08)
# east side (-v) opens to the south stair, west side (+v) to the north stair
mesh(puente_m, B(-1.1, -HW+.05, deck), B(BL-1.0, -HW+.05, deck))
mesh(puente_m, B(1.0, HW-.05, deck), B(BL+1.1, HW-.05, deck))
mesh(puente_m, B(-1.1, -HW, deck), B(-1.1, HW, deck))
mesh(puente_m, B(BL+1.1, -HW, deck), B(BL+1.1, HW, deck))
# blank panels hung on the east face
for u0, c in ((5, '3d6b4a'), (9.5, 'a0603c'), (14, '3a3d40'), (18.5, 'c8c6be')):
    slab(puente_m, M(c), bn, bd, u0, u0+4.2, -HW-.1, -HW-.04, under+.05, deck+.7)
slab(puente_m, DARKS, bn, bd, -1.0, BL+1.0, HW+.0, HW+.04, under, deck+.25)
slab(puente_m, M('3d6b4a'), bn, bd, 20, 23, HW+.04, HW+.1, under+.1, under+.8)


def support(p, d, top, spread=1.0):
    g = scene.walk_y(*p)
    slab(puente, C('8f8e88'), p, d, -.4, .4, -.4, .4, g-1, top-1.2, False)
    for k in (-1, 1):
        beam(puente, DARKS, (*p, top-1.6), (*shift(p, d, 0, k*spread), top), .3, .4)
    slab(puente, DARKS, p, d, -.4, .4, -spread-.1, spread+.1, top-.3, top)
    clear.add(*p, 1.2)


sb, vb = A.sv(*bn)
for v in (wN(sb)-1.2, eS(sb)+3.0):
    u = (v-vb)/(A.sv(*bs)[1]-vb)*BL
    support(shift(bn, bd, u), bd, under)


def flight(part, p, q, y0, y1, w=1.5, roof=None):
    d, L = axis(p, q), dist(p, q)
    n = max(2, round(abs(y1-y0)/.2))
    for i in range(n):
        y = y0+(y1-y0)*(i+.5)/n
        slab(part, C('8e8c86'), p, d, L*i/n, L*(i+1)/n+.02, -w/2, w/2, y-.12, y+.03, False)
    for k in (-1, 1):
        a, b = shift(p, d, 0, k*w/2), shift(q, d, 0, k*w/2)
        beam(part, DARKS, (*a, y0-.12), (*b, y1-.12), .1, .35)
        mesh(puente_n, (*a, y0), (*b, y1), 1.1, .6)
        beam(puente_m, STEEL, (*a, y0+1.1), (*b, y1+1.1), .06)
        if roof:
            m = max(1, round(L/3))
            for i in range(m+1):
                c, y = shift(p, d, L*i/m, k*w/2), y0+(y1-y0)*i/m
                beam(puente_m, STEEL, (*c, y), (*c, y+2.3), .06)
    if roof:
        canopy(part, p, d, 0, L, w/2+.2, y0+2.3, y1+2.3, roof, .2)


def stair(ref, pts, roof):
    part = scene.part('Puente peatonal', f'Escalera del puente · {ref}')
    top, t1, t2, foot = pts
    y0 = scene.walk_y(*foot)
    l1, l2 = dist(top, t1), dist(t2, foot)
    ym = deck-(deck-y0)*l1/(l1+l2)
    d1, d2 = axis(top, t1), axis(t2, foot)
    flight(part, shift(top, d1, .9), t1, deck, ym, roof=roof)
    flight(part, t2, foot, ym, y0, roof=roof)
    c = ((t1[0]+t2[0])/2, (t1[1]+t2[1])/2)
    w = dist(t1, t2)/2+.8
    slab(part, DARKS, c, d1, -.1, 1.6, -w, w, ym-.25, ym)
    canopy(part, c, d1, -.2, 1.8, w+.15, ym+2.3, ym+2.3, roof or SHEET, .35)
    for k in (-1, 1):
        for u in (0, 1.5):
            p = shift(c, d1, u, k*(w-.15))
            slab(part, DARKS, p, d1, -.12, .12, -.12, .12, scene.terrain(*p)-.3, ym+2.3, False)
        mesh(puente_m, (*shift(c, d1, 0, k*w), ym), (*shift(c, d1, 1.6, k*w), ym), 1.1)
    mesh(puente_m, (*shift(c, d1, 1.6, -w), ym), (*shift(c, d1, 1.6, w), ym), 1.1)
    if l2 > 12:      # prop under the long flight
        p = shift(t2, d2, l2*.4)
        slab(part, DARKS, p, d2, -.12, .12, -.12, .12, scene.terrain(*p)-.3, ym+(y0-ym)*.4-.1, False)
    for p in samples(LineString(pts), 1.5):
        clear.add(*p, 1.3)
    clear.add(*c, 2.5)


stair('w1260670682', [tuple(p) for p in stairs_s.coords], BLUE)
north = [tuple(p) for p in reversed(stairs_n.coords)]
mapped_foot = north[3]
north[3] = shift(north[2], axis(north[2], north[3]), 8.2)      # compact switchback, as photographed
stair('w382316922', north, BLUE)
for u in range(0, int(BL)+1, 2):
    clear.add(*shift(bn, bd, u), 1.5)

# Bus shelters -------------------------------------------------------------------
def shelter(ref, s, v, facing, L=7.0, roofc=G('7f8a90', 'zinc')):
    """Long shelter: concrete back and bench, steel posts, sloping sheet roof. facing +1 looks south."""
    part = scene.part('Paradas', f'Parada de buses · {ref}')
    p, d = A.at(s, v)
    if facing < 0:
        d = (-d[0], -d[1])
    y = scene.walk_y(*p)
    f = kit.Local(part, *p, y, d)
    h = L/2
    f.box(C('a7a398'), -h-.3, h+.3, -1.3, 1.4, -.8, .06)
    f.box(C('b3afa5'), -h+.2, h-.2, -1.1, -.9, 0, 1.5)
    for k in (-1, 1):
        f.box(C('b3afa5'), *sorted((k*(h-.2), k*(h-.4))), -1.1, .2, 0, 1.2)
    f.box(C('bdbab0'), -h+.5, h-.5, -.9, -.45, .38, .46, foot=True)
    for i in range(5):
        u = -h+.6+(L-1.2)*i/4
        f.box(C('a7a398'), u-.1, u+.1, -.9, -.5, 0, .38)
    for u in (-h+.2, 0, h-.2):
        for vv, top in ((-1.0, 2.5), (.9, 2.8)):
            f.box(DARKS, u-.05, u+.05, vv-.05, vv+.05, 0, top)
        beam(part, DARKS, f.p(u, -1.3, 2.42), f.p(u, 1.4, 2.85), .08, .12)
    q = [f.p(-h-.3, -1.4, 2.45), f.p(h+.3, -1.4, 2.45), f.p(h+.3, 1.5, 2.92), f.p(-h-.3, 1.5, 2.92)]
    part.face(roofc, *q, uv=[(0, 0), (L, 0), (L, 3), (0, 3)])
    part.face(C('5f6264'), *[(a, b, c-.05) for a, b, c in reversed(q)])
    for i in range(4):
        a, b = q[i-1], q[i]
        part.face(DARKS, (a[0], a[1], a[2]-.18), (b[0], b[1], b[2]-.18), b, a)
    for k in (-1, -.5, 0, .5, 1):
        clear.add(*shift(p, d, k*h), 2.0)
    return p


sh_s = shelter('n5865968357', 467.5, tM(467.5)+2.9, -1, 7.5)
sh_n = shelter('n5865968356', 482.8, -24.6, 1, 6.4, G('5d6468', 'zinc'))
print('shelters', sh_s, sh_n, 'moved', dist(sh_s, scene.spot('n5865968357')), dist(sh_n, scene.spot('n5865968356')))

# Poles and wires ----------------------------------------------------------------
postes = scene.part('Postes', 'Mid Postes de alumbrado y tendido')
cables = scene.part('Postes', 'Near Cables')
inner = clip.buffer(-.6)
prepare(inner)
keepout = merge(scene.line('w1351270543').buffer(3), Point(entN).buffer(5), Point(entS).buffer(5),
                *[scene.line(r).buffer(1.2) for r in ('w1351270535', 'w1348034062', 'w1284448470')],
                scene.line('w1324840700').buffer(2), scene.line('w1426506714').buffer(1.5),
                scene.outline('w1324840697').buffer(2), scene.outline('w1324840698').buffer(2), station.buffer(1))
prepare(keepout)


def spot(s, v, r=.5, tries=(0, 2, -2, 4, -4, 6, -6)):
    for ds in tries:
        for dv in (0, .8, -.8, 1.6, -1.6):
            vv = (v(s+ds) if callable(v) else v)+dv
            p, d = A.at(s+ds, vv)
            if inner.contains(Point(p)) and not keepout.contains(Point(p)) and clear.take(*p, r):
                return p, d
    return None, None


ceiling = max(q[2] for _, f, _ in pilas.faces for q in f)+.5      # keep the piers the tallest silhouette


def lamp(s, v, north=False, h=10):
    p, d = spot(s, v, .4)
    if p:
        y = ground_y(*p)
        h = min(h, ceiling-y-.3)
        postes.post(C('a9a69d'), p, p, y-.8, y+.05, .2, .2, 4, False)
        kit.light_pole(postes, *p, y, d if north else (-d[0], -d[1]), h)


for x in (2212, 2240, 2268):
    lamp(X(x), plus(eS, 3.6), h=9)
for x in (2420, 2452, 2484, 2516, 2548):
    lamp(X(x), plus(eS, 3.0), h=9)
for x in (2225, 2262, 2318, 2420, 2462, 2505, 2545, 2604):
    lamp(X(x), plus(wN, -.7), True, 10)


def line_of_poles(xs, v, h=11):
    tops = []
    for x in xs:
        p, d = spot(X(x), v, .4)
        if not p:
            continue
        y = ground_y(*p)
        k = min(h, ceiling-y)
        postes.post(C('a9a69d'), p, p, y-.8, y+.05, .2, .19, 4, False)
        kit.utility_pole(postes, *p, y, k, d)
        tops.append((p, d, y+k))
    for off, drop, sag in ((-.65, -.2, .6), (.65, -.2, .6), (0, -3.2, .8), (.1, -3.8, .9)):
        if len(tops) > 1:
            kit.wires(cables, [(*shift(p, d, 0, off), y+drop) for p, d, y in tops], sag, .018)
    return tops


tn = line_of_poles((2204, 2236, 2262), plus(wN, -3.4))
line_of_poles((2312, 2340), plus(wN, -3.0))
line_of_poles((2448, 2480, 2512, 2540, 2566), plus(wN, -3.6))      # ends short of the footbridge
line_of_poles((2412, 2446, 2480, 2504, 2543), 10.6)
# pole transformer seen by the clinic
if len(tn) > 1:
    p, d, y = tn[1]
    c = shift(p, d, 0, .5)
    postes.post(M('8d9294'), c, c, y-2.6, y-1.5, .3, .3, 8)

# Trees and planting -------------------------------------------------------------
copas = scene.part('Arbolado', 'Near Copas de árboles')
troncos = scene.part('Arbolado', 'Árboles')
troncos_m = scene.part('Arbolado', 'Mid Árboles menores')
matas = scene.part('Arbolado', 'Near Arbustos y plantas')
count, planted = 0, []


# keep the fronts of two houses open
fronts = merge(A.cut(-40, -17, 304, 320), A.cut(3, 40, 316, 336))


def tree(x, v, h=9, r=4, kind='broad', s=None):
    global count
    p = None
    for ds in (0, 3, -3, 6, -6, 9, -9):
        for dv in (0, -1.5, 1.5, -3):
            q = A.p((s or X(x))+ds, v+dv)
            if inner.contains(Point(q)) and not keepout.contains(Point(q)) and not fronts.contains(Point(q)) and not yards.hits(*q, .3) \
                    and clear.take(*q, r*.5 if kind != 'palm' else 1.0):
                p = q
                break
        if p:
            break
    if not p:
        print('no room for tree', x, v)
        return
    y = ground_y(*p)-.1
    count += 1
    planted.append(p)
    h = min(h, ceiling-y-(1.5 if kind == 'palm' else .5))
    core = troncos if kind == 'broad' and h >= 10 else troncos_m
    if kind == 'broad':
        flora.broad_tree(scene, copas, core, *p, y, h, r)
    elif kind == 'feather':
        flora.feathery_tree(scene, copas, core, *p, y, h, r)
    elif kind == 'palm':
        flora.palm(scene, copas, core, *p, y, h, 12, r)
    else:
        flora.round_tree(scene, copas, core, *p, y, h, r, False)


# dense trees just east of the north stair tower
for x, v, h, r in ((2392, -24.5, 12, 5.5), (2402, -25.5, 12, 5.5)):
    tree(x, v, h, r, s=X(x)+v*.41)
# north side
for x, v, h, r, k in ((2403, -26, 13, 6, 'broad'), (2410, -24.5, 12, 5.5, 'broad'),
                      (2436, -25, 11, 5, 'broad'), (2453, -25.5, 12, 5.5, 'broad'), (2463, -24.5, 11, 5, 'broad'),
                      (2477, -26, 11, 5, 'broad'), (2447, -22.5, 7, 2.4, 'palm'), (2470, -22.3, 7.5, 2.4, 'palm'),
                      (2488, -27.5, 8, 2.4, 'palm'), (2540, -27.5, 10, 4, 'broad'), (2564, -26, 8, 3.4, 'feather'),
                      # south side
                      (2412, 22, 9, 4.5, 'feather'), (2443, 23, 11, 5, 'broad'), (2452, 16, 9, 4, 'broad'),
                      (2494, 15.5, 8, 3.5, 'broad'), (2556, 12.5, 8, 2.4, 'palm'), (2560, 22, 11, 4.5, 'broad'),
                      (2588, 17, 8, 3, 'broad'), (2402, 25, 8, 3.5, 'feather')):
    tree(x, v, h, r, k)
print('trees', count)


def bush(p, size, part=matas):
    if inner.contains(Point(p)) and not keepout.contains(Point(p)) and clear.take(*p, size*.4):
        flora.shrub(scene, part, *p, ground_y(*p)-.1, size)


# Continuous overgrowth on the steep part of the bank, low from x 2245 east
manto = scene.part('Arbolado', 'Mid Manto vegetal del talud')
veg = lambda s: interp([(17, 0), (23, 1.8), (30, 2.5), (36, 2.2), (42, .5), (46, 0)], s)
vs = E.stops(17, 46, 1.5)
prof = ((.2, -.4), (.24, .45), (.38, .9), (.6, 1.0), (.85, .85), (1.0, .6), (1.0, -.4))


def on_bank(s, k):
    f0 = foot(s)
    p = E.p(s, f0+(WV-.2-f0)*k)
    return (*p, scene.terrain(*p)+WALK+bank_h(s, k))


shell = []
for s in vs:
    H = veg(s)*.7
    shell.append([(x, z, y+H*q+(rng.uniform(-.2, .2)*min(1, H) if q > 0 else -.3))
                  for (x, z, y), q in ((on_bank(s, k), q) for k, q in prof)])
for i, (g0, g1) in enumerate(zip(shell, shell[1:])):
    for j in range(6):
        col = ('Foliage', flora.BUSHY[(0, 0, 1, 1, 1, 0)[j]], 'leaf')
        manto.face(col, g0[j], g1[j], g1[j+1], g0[j+1], uv=[(i*3, j*3), (i*3+3, j*3), (i*3+3, j*3+3), (i*3, j*3+3)])
    H = veg(vs[i])
    if H > .8:
        lobes = []
        for k in ((.3, .62) if i % 2 else (.42, .8)):
            x, z, y = on_bank(vs[i]+rng.uniform(-.5, .5), k+rng.uniform(-.05, .05))
            r = min(1.7, .6+H*.45)*rng.uniform(.85, 1.15)
            c = (x, z, y+H*.55)
            flora.lobe(manto, ('Foliage', flora.BUSHY[rng.randrange(2)], 'leaf'), rng, c, r*.9, H*.42, H*.6, 6, scale=1.7)
            lobes.append((c, r, H*.48))
        flora.crown(matas, rng, lobes, flora.BUSHY, 22, 1.1, .25, .6, .8)


def low_growth(s, k, r):
    """Spreading patch of growth, kept under 0.6 m."""
    x, z, y = on_bank(s, k)
    c = (x, z, y+.12)
    flora.lobe(matas, ('Foliage', flora.BUSHY[rng.randrange(2)], 'leaf'), rng, c, r, .3, .7, 6, scale=1.7)
    for _ in range(9):
        a, d = rng.uniform(0, 6.28), r*rng.uniform(.2, .9)
        q = (x+cos(a)*d, z+sin(a)*d)
        flora.card(matas, ('Foliage', flora.pick(rng, flora.BUSHY, .4), 'leaf'), rng, (*q, bank_y(*q)+.25),
                   flora.unit((rng.uniform(-.3, .3), rng.uniform(-.6, 0), 1)), .4)


s = 43.0
while s < 100:
    low_growth(s, rng.uniform(.4, .9), rng.uniform(.8, 1.5))
    if rng.random() < .5:
        low_growth(s+1.2, rng.uniform(.75, .95), rng.uniform(.7, 1.2))
    s += rng.uniform(1.8, 3.6)
for s in range(2, 20, 4):
    if rng.random() < .7:
        low_growth(s+rng.uniform(-1, 1), rng.uniform(.6, .9), rng.uniform(.7, 1.1))
for x, v, k in ((2414, 9, 2.6), (2417, 11, 2.2), (2410, 12, 1.8), (2419, 14, 1.6), (2558, 12, 1.8), (2563, 11, 1.5),
                (2436, 15, 1.4), (2470, 15.5, 1.3), (2492, 15, 1.5), (2330, 8, 1.0), (2326, 11, 1.2), (2318, 9, .9)):
    bush(A.p(X(x), v), k)
for x in range(2382, 2482, 3):
    bush(A.p(X(x), -22-rng.uniform(0, 5)), rng.uniform(1, 2))
for x in range(2405, 2500, 7):
    bush(A.p(X(x), 12+rng.uniform(0, 2.5)), rng.uniform(1, 1.8))
for x, v in ((2460, -22), (2467, -22.5), (2456, -22.5), (2474, -22.5)):
    p = A.p(X(x), v)
    if inner.contains(Point(p)) and clear.take(*p, .6):
        flora.heliconia(scene, matas, *p, ground_y(*p), 1.6)
flora.tufts(scene, matas, merge(*layers['grass']).intersection(A.cut(-30, 30, 80, 170)).buffer(-.3), ground_y, .25, .2)
flora.tufts(scene, matas, merge(*layers['soil']).buffer(-.5), ground_y, .12, .25)

# Far level ----------------------------------------------------------------------
coarse = lambda g: merge(*[Polygon(q.exterior) for q in polygons(g.buffer(.5, 2).buffer(-.5, 2).simplify(1.5)) if q.area > 40])
far_road = coarse(merge(road, median))
far_walk = coarse(merge(*layers['walk'], *layers['conc']).buffer(1, 2).buffer(-1, 2).difference(far_road))
far_rest = coarse(clip.difference(far_road).difference(far_walk))
inset = clip.buffer(-.8, 2)
far_zone = E.cut(-14, 6, WALL0, E.length, 6)
prepare(far_zone)
far_y = lambda x, z: scene.terrain(x, z)+WALK if far_zone.contains(Point(x, z)) else scene.walk_y(x, z)   # stay under the bank
scene.underlay([(ASPHALT, far_road.intersection(inset), scene.road_y), (LAWN, far_rest.intersection(inset), far_y),
                (WALKWAY, far_walk.intersection(inset), scene.walk_y)], 20, -.45)
print('uncovered', round(left.area, 2), 'floor', round(floor.area))

if __name__ == '__main__':
    scene.build('Avenida Domingo Díaz at Paraíso station, San Miguelito. Carriageways, kerbs, median, sidewalks, '
                'the Calle Progreso terrace wall, a footbridge, two bus shelters, viaduct piers, poles and trees. '
                'Kerb offsets, terrace rise, widths and heights are estimates from open street photos.')
