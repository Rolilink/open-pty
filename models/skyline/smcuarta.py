# SPDX-License-Identifier: GPL-3.0-or-later
"""Arnulfo Arias · Avenida 4ta: hillside carriageway, gutters, drains, verges, poles and trees.

Mapped (OpenStreetMap): centre line of Avenida 4ta (w179981183), the mouths of the side
streets w877281970 and w180608023 on the northeast side and of the living street w878235711
on the southwest side, and the building outlines that the floor leaves open.
Observed (Mapillary, January 2024): two lanes of worn asphalt without lane paint, a sloped
concrete gutter with open drain pockets and slab bridges on the northeast side, flush
shoulders and short kerbs on the southwest side, narrow concrete side lanes, a concrete
shoulder strip near the northwest end, lot by lot verges of grass, concrete apron, gravel
and dirt, a raised lawn behind a low kerb, concrete and timber utility poles with can
transformers, lamps and wires, dense shade trees, palms and planting.
Estimated: carriageway 6.2 m against the generic mapped 9 m. The asphalt spans about 3.3
camera heights and the camera sits about 1.9 m over the road, judged from vehicles and from
shared road marks in consecutive frames. Between 30 and 136 m the carriageway runs up to
0.6 m southwest of the mapped centre line, because mapped outlines come within 2.4 m of it
while the photos show a gutter and a verge there. Side lanes 4.4, 3.6 and 3.4 m. Lot limits
and positions of poles and trees within about 3 m, all heights and species. Houses, fences,
walls, porches, door steps and gates belong to the neighbouring scene.
"""
from collections import defaultdict
import json
from math import ceil, cos, dist, hypot, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, prepare, union_all  # noqa: E402
from shapely.ops import nearest_points  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from miguelito_kit import HillScene, axis, interp, polygons, shift, smooth  # noqa: E402
from street_flora import UP, add, heading as aim, limb, lobe, pick, unit  # noqa: E402
from street_kit import Part  # noqa: E402
from street_section import merge  # noqa: E402

scene = HillScene(__file__, 4040)
rng = scene.rng
clip = scene.clip
run = scene.run('w179981183')
L = run.length
HALF, RISE, EDGE, BANK = 3.1, .14, .7, .3

# Stations run northwest from the southeast clip end. Offsets are positive to the northeast.
pts = list(run.coords)
a0, a1 = axis(pts[0], pts[1]), axis(pts[-2], pts[-1])
EXT = LineString([shift(pts[0], a0, -20), *pts, shift(pts[-1], a1, 20)])


def raw(s):
    return EXT.interpolate(s+20).coords[0]


FRAME = {}
for i in range(-30, int(L*2)+31):
    s = i/2
    c = raw(s)
    # Smooth the corners of the mapped line a little.
    m = [raw(s+k) for k in (-3, -1.5, 0, 1.5, 3)]
    c = (sum(p[0] for p in m)/5, sum(p[1] for p in m)/5)
    FRAME[i] = (c, axis(raw(s-4), raw(s+4)))


def frame(s):
    f = min(max(s*2, -30), int(L*2)+29.9)
    i = int(f//1)
    t = f-i
    (c, a), (d, b) = FRAME[i], FRAME[i+1]
    u, v = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t
    n = hypot(u, v)
    return (c[0]+(d[0]-c[0])*t, c[1]+(d[1]-c[1])*t), (u/n, v/n)


def P(s, o):
    c, a = frame(s)
    return shift(c, a, 0, o)


def stops(a, b, step=2.5):
    n = max(1, ceil((b-a)/step))
    return [a+(b-a)*i/n for i in range(n+1)]


def band(a, b, o0, o1, step=2.5):
    f0 = o0 if callable(o0) else (lambda s: o0)
    f1 = o1 if callable(o1) else (lambda s: o1)
    ss = stops(a, b, step)
    return Polygon([P(s, f0(s)) for s in ss]+[P(s, f1(s)) for s in reversed(ss)]).buffer(0)


def clean(shape):
    return union_all([g for g in polygons(shape) if g.area > .004]) if not shape.is_empty else Polygon()


# Cross-section -----------------------------------------------------------------
SWING = [(0, 0), (30, 0), (42, -.6), (112, -.6), (136, 0), (200, 0)]


def edge(s, side):
    """Distance of the asphalt edge from the mapped line, positive outward."""
    c = interp(SWING, s)*side
    flare = 1.4*smooth(1-min(s, L-s)/11)
    if side > 0 and s > L/2:
        flare *= .7  # w874427497 stands 4.7 m from the line at the northwest end
    return c+HALF+flare


def verge(a, b, side, d0=0, d1=None):
    """Strip beside the asphalt, d0 to d1 metres outward from its edge (to the clip when None)."""
    o0 = (lambda s: side*(edge(s, side)+d0)) if d0 > -5 else (lambda s: 0)
    o1 = (lambda s: side*22) if d1 is None else (lambda s: side*(edge(s, side)+d1))
    return band(a, b, o0, o1)


def lot(a, b, side):
    return band(a, b, 0, side*22)


road_y, walk_y = scene.road_y, scene.walk_y
LEVEL = dict(low=road_y, high=walk_y, drain=lambda x, z: road_y(x, z)-.24, bank=lambda x, z: walk_y(x, z)+BANK)

G = lambda c, k: ('Ground', c, k)  # noqa: E731
KERB = G('8f897c', 'plain')
FINISH = dict(
    road=G('4e4c49', 'asphalt'), patch=G('54524e', 'asphalt'), tar=G('5d5a55', 'asphalt'),
    lane=G('a39b8b', 'slab'), walk=G('a59d8e', 'broom'), kerb=KERB,
    slab=G('9e9687', 'slab'), pale=G('b0a898', 'slab'), worn=G('8b8375', 'slab'), court=G('958c7d', 'slab'),
    gravel=G('94856f', 'soil'), dirt=G('8a6f52', 'soil'), earth=G('74604a', 'soil'),
    grass=G('5b722f', 'grass'), lawn=G('58782d', 'grass'), dry=G('85804a', 'grass'), patchy=G('77793f', 'grass'),
    gutter=G('877f70', 'plain'), wet=G('5a554b', 'plain'), drain=G('35312b', 'soil'), lip=G('857f73', 'plain'))
GREEN = ('grass', 'lawn', 'dry', 'patchy')
SOFT = ('dirt', 'earth', 'gravel')

# Carriageway and side lanes ------------------------------------------------------
replaced = json.loads((Path(__file__).resolve().parent/'smcuartacasas.plan.json').read_text())['replaces']
owned = union_all([scene.footprints[k] for k in replaced if k in scene.footprints])
houses = union_all([g for g in scene.footprints.values() if g.intersects(clip)])
near_houses = union_all([g for g in scene.footprints.values() if g.distance(clip) < 12])
free = clean(clip.difference(houses.buffer(-.05, join_style='mitre')))
main = band(-6, L+6, lambda s: -edge(s, -1), lambda s: edge(s, 1), 2)

# ref: (half width, mapped half width, sideways shift at the clip edge)
SIDE = {'w877281970': (2.2, 3.5, -.5), 'w180608023': (1.8, 3.5, 1.1), 'w878235711': (1.7, 2.5, 0)}
lanes, lane_axis = {}, {}
for ref, (h, wide, sw) in SIDE.items():
    q = list(scene.line(ref).coords)
    if run.distance(Point(q[0])) > 1:
        q = q[::-1]
    line = LineString(q)
    reach = line.intersection(clip).length
    left, right = [], []
    for t in stops(-1, reach+6, 1.5):
        p = line.interpolate(max(0, t)).coords[0]
        d = axis(line.interpolate(max(0, t-.5)).coords[0], line.interpolate(max(0, t)+.5).coords[0])
        if t < 0:
            p = shift(p, d, t)
        c = sw*smooth((t-3)/7)
        w = h+(wide-h)*.5*smooth((t-(reach-7))/7)
        lo, hi = max(-wide, min(c-w, -.7)), min(wide, max(c+w, .7))
        left.append(shift(p, d, 0, lo))
        right.append(shift(p, d, 0, hi))
    lanes[ref] = Polygon(left+right[::-1]).buffer(0)
    lane_axis[ref] = line
keep_line = union_all([scene.run(k).buffer(.6) for k in scene.plan['runs']])
whole = union_all([main, *lanes.values()]).buffer(1.8, quad_segs=5).buffer(-1.8, quad_segs=5).simplify(.02)
whole = clean(whole.difference(houses.buffer(.3)).union(keep_line))
road = clean(whole.intersection(free))

layers = defaultdict(list)
rest = free


def claim(key, shape, level='high'):
    """Give a still unclaimed piece of floor one finish and level."""
    global rest
    piece = clean(shape.intersection(rest))
    if not piece.is_empty:
        layers[key, level].append(piece)
        rest = rest.difference(piece)
    return piece


parts = {}


def part(collection, name):
    if name not in parts:
        parts[name] = scene.part(collection, name)
    return parts[name]


def up(target, color, *q):
    """One face wound upward."""
    (ax, az, _), (bx, bz, _), (cx, cz, _) = q[:3]
    target.face(color, *(q if (bx-ax)*(cz-az)-(bz-az)*(cx-ax) > 0 else q[::-1]))


claim('road', road.intersection(main.buffer(.3)), 'low')
claim('lane', road, 'low')

# Verges, lot by lot: (from, to, finish, edge) --------------------------------------
# edge: f flush, v sloped gutter, k kerb over a gutter, o open drain, b slab bridge
RIGHT = [
    (-8, 4.7, 'earth', 'f'), (4.7, 6.7, 'slab', 'f'), (6.7, 11, 'patchy', 'f'), (11, 17.5, 'dirt', 'f'),
    (17.5, 23.4, 'grass', 'v'), (23.4, 25.4, 'dirt', 'f'), (25.4, 29.7, 'grass', 'f'), (29.7, 35, 'slab', 'f'),
    (35, 38.5, 'court', 'f'), (38.5, 41.5, 'grass', 'v'), (41.5, 44.7, 'patchy', 'v'), (44.7, 46.3, 'slab', 'b'), (46.3, 49, 'court', 'v'),
    (49, 56.5, 'patchy', 'f'), (56.5, 62, 'grass', 'v'), (62, 67.2, 'dirt', 'v'), (67.2, 71, 'worn', 'b'),
    (71, 76.6, 'dirt', 'v'), (76.6, 78.2, 'dirt', 'o'), (78.2, 84.5, 'court', 'b'), (84.5, 86, 'worn', 'o'), (86, 97, 'slab', 'f'),
    (97, 99.3, 'patchy', 'k'), (99.3, 100.3, 'worn', 'o'), (100.3, 109, 'worn', 'f'), (109, 115.6, 'court', 'f'),
    (115.6, 118.5, 'grass', 'v'), (118.5, 134.6, 'slab', 'f'), (134.6, 136.2, 'patchy', 'o'),
    (136.2, 141, 'grass', 'v'), (141, 147, 'gravel', 'f'), (147, 148.8, 'patchy', 'o'), (148.8, 156, 'gravel', 'f'),
    (156, 160.5, 'worn', 'f'), (160.5, 166, 'worn', 'f'), (166, 169.6, 'grass', 'f'), (169.6, 170.8, 'worn', 'f'),
    (170.8, 183.5, 'grass', 'f'), (183.5, 186.5, 'patchy', 'f'), (186.5, 201, 'court', 'f')]
LEFT = [
    (-8, 9, 'patchy', 'f'), (9, 14, 'grass', 'f'), (14, 21, 'earth', 'f'), (21, 27.3, 'dirt', 'f'), (27.3, 29.1, 'worn', 'f'),
    (29.1, 41, 'grass', 'k'), (41, 52, 'tar', 'f'), (52, 57.5, 'dirt', 'f'), (57.5, 61.5, 'worn', 'f'),
    (61.5, 70, 'lawn', 'K'), (70, 80, 'worn', 'f'), (80, 86.5, 'dirt', 'f'),
    (86.5, 92, 'worn', 'f'), (92, 106, 'grass', 'k'), (106, 108, 'worn', 'f'), (108, 119.5, 'grass', 'f'),
    (119.5, 130, 'worn', 'f'), (130, 143, 'grass', 'f'), (143, 155.5, 'worn', 'f'), (155.5, 163, 'earth', 'f'),
    (163, 178, 'grass', 'f'), (178, 186, 'dry', 'f'), (186, 201, 'grass', 'f')]
# Concrete shoulders and walks along the edge: (from, to, side, depth, finish)
WALKS = [(86, 97, 1, 1.6, 'slab'), (141, 147, 1, 1.2, 'worn'), (141, 160, -1, 1.6, 'walk'),
         (160, 201, -1, 1.5, 'walk'), (126, 131, -1, 2.5, 'worn'),
         (108, 119.5, -1, 1.3, 'tar')]

# Edge profiles: (metres out from the asphalt, rise over the road)
PROFILE = dict(
    f=[(0, 0), (.35, RISE*.5), (EDGE, RISE)],
    v=[(0, 0), (.25, -.15), (EDGE, RISE)],
    k=[(0, 0), (.5, -.03), (.5, RISE), (EDGE, RISE)],
    o=[(0, 0), (.08, 0), (.08, -.24), (.6, -.24), (.6, RISE), (EDGE, RISE)],
    K=[(0, 0), (.5, -.03), (.5, RISE+BANK), (EDGE, RISE+BANK)],
    b=[(0, 0), (.12, RISE*.6), (EDGE, RISE)])
gutter_part, kerb_part = part('Drenaje', 'Mid Cunetas'), part('Aceras', 'Mid Bordillos')
drain_part = part('Drenaje', 'Mid Canal abierto y losas')
ramp_part = part('Suelo', 'Mid Hombros y rampas')
mouths = merge(*lanes.values()).buffer(2.6)
inner_clip = clip.buffer(-.3)
strips, drains = [], []


def walk_at(s, side):
    return next((w[4] for w in WALKS if w[2] == side and w[0] <= s <= w[1]), None)


for side, table in ((1, RIGHT), (-1, LEFT)):
    for a, b, key, kind in table:
        a, b = max(a, .4), min(b, L-.4)
        # Cut the stretch where it meets a mouth or a house.
        pieces, cur = [], []
        for u, v in zip(ss := stops(a, b, 1.5), ss[1:]):
            cell = verge(u, v, side, 0, EDGE+.05)
            if inner_clip.contains(cell) and not cell.intersects(mouths) and not cell.intersects(houses) \
                    and whole.intersection(verge(u, v, side, .08, EDGE)).area < .01:
                cur = cur or [u]
                cur.append(v)
            elif cur:
                pieces.append(cur)
                cur = []
        if cur:
            pieces.append(cur)
        for ss in pieces:
            prof = PROFILE[kind]
            fin = FINISH[walk_at((ss[0]+ss[-1])/2, side) or key]
            rows = []
            for s in ss:
                e = edge(s, side)
                rows.append([(*P(s, side*(e+d)), road_y(*P(s, side*(e+d)))+h) for d, h in [(-.06, -.01), *prof, (EDGE+.06, prof[-1][1]-.01)]])
            for r, t in zip(rows, rows[1:]):
                for i in range(len(r)-1):
                    q = (r[i], t[i], t[i+1], r[i+1])
                    j = i-1
                    flat = abs(r[i][0]-r[i+1][0])+abs(r[i][1]-r[i+1][1]) > .01
                    if kind == 'f':
                        target, col = ramp_part, fin
                    elif kind == 'b':
                        target, col = drain_part, FINISH['slab']
                    elif kind == 'o':
                        target, col = drain_part, FINISH['drain'] if j == 2 else FINISH['lip']
                    elif kind in 'kK':
                        target, col = (gutter_part, FINISH['gutter']) if j <= 0 else (kerb_part, fin if kind == 'K' and j >= 2 else KERB)
                    else:
                        target, col = gutter_part, FINISH['wet']
                    if flat:
                        up(target, col, *q)
                    else:
                        target.face(col, *q)
            for r in (rows[0], rows[-1]):
                for m, k in zip(r[1:-2], r[2:-1]):
                    if abs(m[0]-k[0])+abs(m[1]-k[1]) > .01:
                        low = min(m[2], k[2], r[1][2])-.1
                        kerb_part.face(KERB, (m[0], m[1], low), (k[0], k[1], low), k, m)
            zone = verge(ss[0], ss[-1], side, -.1, EDGE)
            strips.append(zone)
            if kind in 'okK':
                drains.append(zone)
strip_zone = merge(*strips)
claim('gutter', strip_zone, 'strip')

# Shoulders, paths and patches --------------------------------------------------------
for a, b, side, d, key in WALKS:
    claim(key, verge(a, b, side, -9, d))
claim('patchy', verge(31.2, 33.4, 1, .9, 2.2).buffer(-.3).buffer(.3))  # grass between the wheel strips
claim('grass', verge(0, 4.7, 1, -9, 1.4))
claim('dirt', verge(-8, 9, -1, -9, 1.0))
claim('grass', verge(14, 21, -1, 3))
claim('patchy', verge(41, 52, -1, 6))
claim('lawn', verge(61.5, 70, -1, 0, 5.5).difference(owned.buffer(1.5)), 'bank')
claim('dirt', verge(80, 86.5, -1, -9, 4))
claim('patchy', verge(80, 86.5, -1))
claim('dirt', verge(86.5, 92, -1, 4))
claim('dirt', verge(162.4, 163.6, -1))  # path toward w883917508
claim('worn', verge(188.5, 190, -1))
claim('dirt', verge(176, 181, 1, -9, 1.8))
claim('dirt', verge(160.5, 166, 1, 4))
claim('grass', verge(62, 67.5, 1, 3))
for side, table in ((1, RIGHT), (-1, LEFT)):
    for a, b, key, _ in table:
        claim(key, lot(a, b, side))
claim('patchy', rest)

shapes = {k: clean(union_all(v)) for k, v in layers.items()}
by_level = {lv: clean(union_all([g for (k, l), g in shapes.items() if l == lv])) for lv in LEVEL}

# Floors ------------------------------------------------------------------------------
GROUP = dict(road=('Calzada', 'Mid Calzada de Avenida 4ta'), lane=('Calzada', 'Mid Bocas de calles laterales'),
             walk=('Aceras', 'Mid Acera y hombro de concreto'))
for (key, lv), g in shapes.items():
    if lv == 'strip':
        continue
    if key in GROUP:
        target = part(*GROUP[key])
    elif lv == 'bank':
        target = part('Suelo', 'Mid Talud de grama')
    elif key in GREEN:
        target = part('Suelo', 'Mid Franjas de grama')
    elif key in SOFT:
        target = part('Suelo', 'Mid Tierra y grava')
    else:
        target = part('Suelo', 'Mid Entradas y patios de concreto')
    scene.sheet(target, FINISH[key], g, LEVEL[lv], along=run)

# Kerb faces only where a raised floor meets a lower one: never across a mouth or a clip end.
scene.riser(kerb_part, KERB, by_level['high'].boundary.intersection(by_level['low'].buffer(.03)),
            lambda x, z: road_y(x, z)-.08, walk_y)
scene.riser(gutter_part, FINISH['gutter'], by_level['low'].boundary.intersection(strip_zone.buffer(.03)),
            lambda x, z: road_y(x, z)-.1, road_y, step=5)
scene.riser(kerb_part, KERB, by_level['high'].boundary.intersection(strip_zone.buffer(.03)),
            lambda x, z: walk_y(x, z)-.12, walk_y, step=5)
if not by_level['bank'].is_empty:
    scene.riser(kerb_part, G('7d776b', 'plain'), by_level['bank'].boundary, lambda x, z: road_y(x, z)-.1, LEVEL['bank'])
border = part('Suelo', 'Mid Borde del suelo')
rim = clip.boundary.buffer(.03)
for lv in LEVEL:
    if not by_level[lv].is_empty:
        scene.skirt(border, by_level[lv], LEVEL[lv], keep=rim)

# Patched asphalt and a cover in the carriageway.
marks = part('Calzada', 'Near Parches y tapa')
for s, o, l, w in ((150, .8, 5, 1.2), (96, -1.8, 6, 1.0)):
    c = interp(SWING, s)+o
    scene.sheet(marks, FINISH['patch'], band(s, s+l, c-w/2, c+w/2), road_y, offset=.012)
kit.manhole(marks, *P(146.5, -.3), road_y(*P(146.5, -.3)))

# Coarse far copy, kept under the deepest drain.
FAR = {'road': FINISH['road'], 'green': FINISH['grass'], 'soil': FINISH['dirt'], 'hard': FINISH['slab']}


def family(key):
    return 'road' if key in ('road', 'tar') else 'green' if key in GREEN else 'soil' if key in SOFT else 'hard'


coarse = {}
left = free.intersection(clip.buffer(-.4, join_style='mitre')).simplify(.3).intersection(clip.buffer(-.1, join_style='mitre'))
for f in FAR:
    g = merge(*[g for (k, _), g in shapes.items() if family(k) == f and k != 'gutter'])
    g = g.buffer(.8, join_style='mitre').buffer(-.8, join_style='mitre').simplify(.8).intersection(left) if f != 'hard' else left
    coarse[f] = union_all([q for q in polygons(g) if q.area > 6]) if f != 'hard' else g
    left = left.difference(coarse[f])
scene.underlay([(c, coarse[f], road_y) for f, c in FAR.items()], size=10, drop=-.36)

# Placement guard -------------------------------------------------------------------
CLEAR = 2.0
# Front fences and the carport of the neighbouring scene, kept clear of trunks and poles.
FENCES = merge(band(22, 34.5, -20, -5.2), band(99, 111, -20, -5.6), band(146.5, 154.5, 5.0, 20), band(127.5, 135, 5.5, 20))
blocked = merge(FENCES, road.buffer(.55), near_houses.buffer(.8), strip_zone.buffer(.15), keep_line.buffer(1.5))
room = clip.buffer(-.5)
prepare(blocked)
prepare(room)
taken = []
for lv in ('high', 'bank'):
    prepare(by_level[lv])


def floor_y(x, z):
    pt = Point(x, z)
    if by_level['bank'].contains(pt):
        return LEVEL['bank'](x, z)
    return walk_y(x, z) if by_level['high'].contains(pt) else road_y(x, z)


def station(q):
    return run.project(Point(q))


def spot(s, side, d, gap=1.0, clear=CLEAR+.25, reach=5.0):
    """Nearest free place to d metres outside the asphalt edge, clear of the houses."""
    cands = sorted(((i*.5, j*.5) for i in range(-int(reach*2), int(reach*2)+1) for j in range(-6, 13)),
                   key=lambda c: hypot(c[0], c[1]*1.3))
    for ds, dd in cands:
        t = s+ds
        q = P(t, side*(edge(t, side)+max(.6, d+dd)))
        pt = Point(q)
        if room.contains(pt) and not blocked.contains(pt) and owned.distance(pt) >= clear \
                and all(dist(q, o) > gap for o in taken):
            taken.append(q)
            return q
    print('no room at', s, side, d)
    return None


# Utility poles ------------------------------------------------------------------------
shafts = part('Postes', 'Postes de concreto y madera')
gear = part('Postes', 'Mid Crucetas, transformadores y lámparas')
cables = part('Postes', 'Mid Cables')
drops = part('Postes', 'Near Acometidas')
POLE, WOOD, STEEL = ('Concrete', 'a19d93'), ('Concrete', '6b5a4a'), ('Metal', '6f7376')


def pole(s, side, d=1.2, height=10.5, can=0, lamp=True, arm=True, wood=False, reach=6):
    q = spot(s, side, d, 1.5, CLEAR+.3, reach)
    if q is None:
        return None
    y = floor_y(*q)
    a = frame(station(q))[1]
    if side > 0:
        a = (-a[0], -a[1])  # +v points to the road
    r = .15 if wood else .19
    kit.Local(shafts, *q, y, a).lathe(WOOD if wood else POLE, [(r+.03, -1.1), (r, .3), (r*.6, height)], 7)
    f = kit.Local(gear, *q, y, a)
    if arm:
        f.box(STEEL, -.05, .05, -1.0, 1.0, height-.6, height-.5, foot=True)
        for v in (-.9, 0, .9):
            f.box(('Concrete', 'cfcfc8'), -.04, .04, v-.04, v+.04, height-.5, height-.3)
    f.box(('Metal', '2a2c2e'), -.08, .08, -.2, .2, 6.2, 6.5, foot=True)
    for i in range(can):
        u = .5 if i == 0 else -.5
        f.lathe(('Metal', '9a9fa1'), [(.3, height-3.0), (.32, height-2.0), (.26, height-1.9)], 8, u=u)
        f.face(('Metal', '9a9fa1'), *reversed(f.ring(.3, height-3.0, 8, u=u)))
        f.box(STEEL, min(0, u), max(0, u), -.05, .05, height-2.6, height-2.4, foot=True)
        f.box(('Concrete', 'cfcfc8'), u-.04, u+.04, -.04, .04, height-1.9, height-1.7)
    if lamp:
        f.bend(STEEL, [(0, 7.8), (.8, 8.2), (1.7, 8.3)], .035, 4)
        f.box(('Metal', 'b9bcbc'), -.13, .13, 1.6, 2.2, 8.22, 8.34, foot=True)
    scene.counts['poles'] += 1
    return f, height


def span(p, q, offs, sag=.7, r=.012, target=cables):
    if not (p and q):
        return
    (f, h), (g, k) = p, q
    for v, w in offs:
        kit.wires(target, [f.p(0, v, w if w > 0 else h+w), g.p(0, v, w if w > 0 else k+w)], sag, r)


south = [p for p in (pole(11.5, -1, 1.1, arm=False, lamp=False), pole(57.5, -1, 1.3), pole(85.5, -1, 1.3, lamp=False),
                     pole(126, -1, 1.0), pole(176.5, -1, 1.8, lamp=False, arm=False)) if p]
for p, q in zip(south, south[1:]):
    span(p, q, ((-.8, -.35), (.8, -.35), (0, -.35)), .6)
    span(p, q, ((.15, 6.4), (.15, 6.0), (.1, 7.5)), .9, .018)
    span(p, q, ((.2, 5.8), (-.1, 6.9), (.25, 7.2)), 1.1, .01, drops)
w1 = pole(61.5, -1, 1.6, 9.5, lamp=False, arm=False, wood=True)
n1 = pole(56.5, 1, 1.5, 11, can=1, reach=5)
n2 = pole(117, 1, 1.0, 10, lamp=False, arm=False, wood=True, reach=1.5)
n3 = pole(160.5, 1, 1.6, 11, can=1, reach=6)
n4 = pole(181, 1, 1.5, 10.5, lamp=False, reach=4)
if len(south) == 5:
    span(w1, south[1], ((0, 6.2),), .3, .012, drops)
    span(w1, south[2], ((0, 6.0),), .7, .012, drops)
    span(n1, south[1], ((0, 6.6), (.4, -.4)), .5, .014)
    span(n1, south[2], ((0, 6.8),), .7, .014)
    span(n2, south[3], ((0, 6.4),), .5, .012, drops)
    span(n2, south[2], ((0, 6.6),), .8, .012, drops)
    span(n3, south[3], ((-.6, -.4), (.6, -.4), (0, 6.5)), .6, .014)
    span(n3, south[4], ((0, 6.5), (.3, -.4)), .5, .014)
    span(n4, n3, ((-.8, -.35), (.8, -.35), (0, 6.3)), .6, .014)
    span(n4, south[4], ((0, 6.4),), .4, .012, drops)

# Trees ----------------------------------------------------------------------------------
big = part('Arbolado', 'Árboles grandes')
small = part('Arbolado', 'Mid Árboles pequeños')
leaves = part('Arbolado', 'Near Follaje de árboles')
MANGO = ('22381a', '2c4720', '385726', '47682c', '5a7a33')
LEAFY = ('2f4b21', '3d5e28', '4d702f', '628538', '78983f')
BARK = ('Foliage', '5c5044', 'bark')
keepout = owned.buffer(CLEAR, quad_segs=4)
prepare(keepout)
over_road = road.buffer(.3)
prepare(over_road)


def cluster(target, color, c, n, size):
    """Leaf card whose ragged outline fills the card at any size."""
    a = unit(flora.cross(n, aim(rng.uniform(0, tau), .3)))
    b = flora.cross(n, a)
    u, v = -12-8*rng.randrange(5), 4+8*rng.randrange(5)
    q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    target.face(color, *[add(c, (a, i*size), (b, j*size)) for i, j in q], uv=[(u+i*.52, v+j*.52) for i, j in q])


def shade_tree(core, mid_, leaf, x, z, y, height, spread, skirt, tones, count, lean=(0, 0)):
    """Dense dome of foliage on a heavy trunk. lean shifts the crown off the trunk."""
    root = (x, z, y)
    r = max(.12, min(.4, .035*height))
    turn = rng.uniform(0, tau)
    mid = (x+lean[0], z+lean[1], y)
    depth = height-skirt
    fork = (x+lean[0]*.3, z+lean[1]*.3, y+max(1.2, skirt*.8))
    limb(core, BARK, [add(root, (UP, -1.0)), add(root, (UP, .4)), fork], [r*1.35, r, r*.85], 7)
    lobes = [(add(mid, (UP, skirt+depth*.62)), spread*.6, depth*.38)]
    k = 6 if spread > 3.5 else 4
    for i in range(k):
        a = turn+tau*i/k+rng.uniform(-.25, .25)
        c = add(mid, (aim(a, 0), spread*rng.uniform(.45, .52)), (UP, skirt+depth*rng.uniform(.3, .45)))
        lobes.append((c, spread*rng.uniform(.4, .46), depth*rng.uniform(.28, .34)))
        if i % 2 == 0 or k == 4:
            elbow = add(fork, (aim(a, .8), depth*.22))
            limb(core, BARK, [add(fork, (UP, -.3)), elbow, c], [r*.6, r*.42, r*.2], 4)
    lobe(core, ('Foliage', tones[0], 'leaf'), rng, add(mid, (UP, skirt+depth*.45)), spread*.8, depth*.48, depth*.36, 9,
         ((-.4, .92), (.3, .9), (.7, .6)), .1)
    for i, (c, rad, rise) in enumerate(lobes):
        lobe(core if i == 0 else mid_, ('Foliage', tones[1], 'leaf'), rng, c, rad*.85, rise*.95, rise*.7, 6, ((0, 1),), .1)
    total = sum(rad*rad for _, rad, _ in lobes)
    size = max(.5, min(1.1, spread*.2))
    for c, rad, rise in lobes:
        n = round(count*rad*rad/total)
        for i in range(n):
            level = 1-1.75*(i+.5)/n
            flat, a = (1-level*level)**.5, i*flora.GOLDEN+rng.uniform(-.3, .3)
            sc = rng.uniform(.88, 1.05)
            p = add(c, (aim(a, 0), rad*flat*sc), (UP, rise*level*sc))
            if any(q is not c and hypot((p[0]-q[0])/rr, (p[1]-q[1])/rr, (p[2]-q[2])/t) < .85 for q, rr, t in lobes):
                continue
            if p[2]-y < 4.2 and over_road.contains(Point(p[0], p[1])):
                continue
            p = (p[0], p[1], min(p[2], y+height-size*.6))
            out = unit((cos(a)*flat+rng.uniform(-.5, .5), sin(a)*flat+rng.uniform(-.5, .5), level+.35+rng.uniform(-.4, .4)))
            light = (p[2]-y-skirt)/depth
            cluster(leaf, ('Foliage', pick(rng, tones, min(1, max(0, light*1.1))), 'leaf'), p, out, size*rng.uniform(.8, 1.2))


def hits(tmp):
    return any(keepout.contains(Point(p[0], p[1])) for t in tmp for _, face, _ in t.faces for p in face)


def plant(q, grow, targets):
    """Grow one plant apart, squeeze it toward its trunk until it clears the houses, then keep it."""
    tmp = [Part('', '') for _ in targets]
    grow(*tmp)
    for _ in range(8):
        if not hits(tmp):
            break
        for t in tmp:
            t.faces = [(c, tuple((q[0]+(p[0]-q[0])*.88, q[1]+(p[1]-q[1])*.88, p[2]) for p in face), uv) for c, face, uv in t.faces]
    else:
        print('dropped plant at', q)
        return
    for t, target in zip(tmp, targets):
        target.faces += t.faces
    scene.counts['trees'] += 1


def tree(s, side, d, height, spread, skirt, tones=MANGO, least=2.0):
    q = spot(s, side, d, 3.5, CLEAR+min(spread, least+1.2)+.6, 7) or spot(s, side, d, 3.0, CLEAR+least+.5, 7)
    if not q:
        return
    pt = Point(q)
    gap = owned.distance(pt)-CLEAR-.5
    lean = (0, 0)
    if gap < spread:
        # Lean the crown away from the nearest house.
        h = nearest_points(owned, pt)[0]
        away = axis((h.x, h.y), q)
        k = min(1.5, spread-gap)
        lean = (away[0]*k, away[1]*k)
        spread = max(least, min(spread, gap+k))
    core = big if spread > 3.2 else small
    count = 420 if spread > 3.2 else 220
    plant(q, lambda c, m, lf: shade_tree(c, m, lf, *q, floor_y(*q), height, spread, skirt, tones, count, lean), (core, small, leaves))


for args in ((16, -1, 3.5, 11, 5, 3.6), (40, -1, 5, 10, 5, 3.4), (55, -1, 6.5, 9, 4.2, 3.2),
             (94, -1, 2.5, 10, 4.5, 3.8), (159, -1, 4, 9, 4, 3.4, LEAFY), (178, -1, 4, 10, 4.5, 3.4),
             (178, 1, 5, 9, 3.8, 3.0), (8, -1, 7, 7, 3, 2.6, LEAFY), (137, -1, 5, 6.5, 3, 2.4, LEAFY),
             (64, -1, 4.5, 5.5, 2.4, 2.2, LEAFY), (47, -1, 7.5, 9, 4, 3.2), (12, -1, 8, 9, 4, 3.0),
             (131, -1, 7, 7, 3, 2.6, LEAFY)):
    tree(*args)


def palm(s, side, d, height=7.5, reach=2.6):
    q = spot(s, side, d, 2.5, CLEAR+reach+.6, 6)
    if q:
        plant(q, lambda lf, c: flora.palm(scene, lf, c, *q, floor_y(*q)-.3, height, 14, reach), (leaves, small))


palm(2.5, -1, 2.2, 8)
palm(116, -1, 4.5, 5.5, 2.3)
palm(174, 1, 6, 5, 2.2)


# Planting ---------------------------------------------------------------------------------
plants = part('Arbolado', 'Near Arbustos y matas')
green = merge(*[g for (k, _), g in shapes.items() if k in GREEN or k in ('earth', 'dirt')])
prepare(green)
for s, side, d, size in ((5, -1, 3, 1.4), (13, -1, 3, 1.3), (20, -1, 4, 1.5), (36, -1, 3, 1.2), (45, -1, 7, 1.4),
                         (93, -1, 1.6, 1.0), (96, -1, 1.8, 1.1), (110, -1, 2, 1.2), (118, -1, 2.5, 1.3),
                         (133, -1, 2.5, 1.4), (136, -1, 2.2, 1.5), (140, -1, 3, 1.6), (142, -1, 4.5, 1.5),
                         (158, -1, 3, 1.4), (162, -1, 3, 1.5), (172, -1, 3, 1.5), (181, -1, 3.5, 1.2),
                         (21, 1, 1.2, 1.0), (116.3, 1, 1.1, 1.1), (118, 1, 1.1, 1.2), (112, -1, 3, 1.5), (172.3, 1, 3, 1.5), (40, 1, 1.2, 1.1), (137, 1, 1.3, 1.1),
                         (139.5, 1, 1.4, 1.2), (174.5, 1, 2, 1.2), (181, 1, 3, 1.4), (183, 1, 2.5, 1.1)):
    q = spot(s, side, d, 1.2, 1.0+size*.6, 3)
    if q and green.contains(Point(q)):
        flora.shrub(scene, plants, *q, floor_y(*q), size)
for s, side, d in ((20.5, 1, 1.1), (39.5, 1, 1.3), (138, 1, 1.3), (182.5, 1, 1.8), (134, -1, 3.5)):
    q = spot(s, side, d, 1.0, 1.6, 3)
    if q and green.contains(Point(q)):
        flora.heliconia(scene, plants, *q, floor_y(*q), 1.4)
for s, d, size in ((167.2, 2.0, 1.2), (168.6, 3.6, 1.4)):
    q = spot(s, 1, d, 1.2, 1.0+size*.6, 1.5)
    if q and green.contains(Point(q)):
        flora.shrub(scene, plants, *q, floor_y(*q), size)
meadow = merge(*[g for (k, _), g in shapes.items() if k in GREEN]).intersection(band(0, L, -11, 11)).difference(FENCES)
flora.tufts(scene, plants, meadow.buffer(-.2), floor_y, .3, .22)
flora.tufts(scene, plants, merge(verge(108, 119.5, -1, 1, 6), verge(178, 186, -1, 1.8, 6)).intersection(meadow).buffer(-.2),
            floor_y, .5, .5)

if __name__ == '__main__':
    scene.build('Avenida 4ta in Arnulfo Arias. Two-lane hillside asphalt street with gutters, open drains, concrete '
                'side lanes, lot by lot verges, utility poles and trees after open street photos. Widths and heights are estimates.')
