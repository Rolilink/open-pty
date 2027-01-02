# SPDX-License-Identifier: GPL-3.0-or-later
"""Bella Vista · Calle Uruguay y calles 47, 48 y 49 Este. Shared street, aceras,
parking bays, planting and furniture.

Centre lines, service entrances and building outlines are mapped
(OpenStreetMap). Lane, bay and sidewalk widths, the two-tone paving rhythm,
raised junctions, drains, planting and furniture are estimated
from open street photos of 2024 and 2026. The blocks towards Avenida Balboa,
Avenida Nicanor de Obarrio, Avenida Federico Boyd and Calle Aquilino de la
Guardia have few photos and repeat the same section. Sign panels are blank.
"""
from math import cos, pi, sin
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import (LineString, Point, Polygon, constrained_delaunay_triangles, get_parts,  # noqa: E402
                     prepare)

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, axis, polygons, shift  # noqa: E402
from street_section import Clear, Row, arrow, merge  # noqa: E402

scene = Scene(__file__, 655)
rng = scene.rng


def points(ref):
    return scene.data[ref]['points']


# Uruguay runs north, Calle 48 east, Calles 47 and 49 west, with the traffic.
node47 = points('w37975146')[0]
URU = LineString(points('w251418151')+points('w37975146')[1:])
# The raised junction needs 20 m of Calle 47 east of its mapped end here.
C47 = LineString([shift(node47, axis(node47, points('w176099313')[-2]), 20), *points('w176099317')])
C48, C49 = LineString(points('w176099330')), LineString(points('w28878489'))
CALLES = (C47, C48, C49)
FRAMES = {line: Frame(line) for line in (URU, *CALLES)}
SIDE = {C47: -1, C48: -1, C49: 1}                       # sign of the parking side
HALF, NEAR, DRAIN, LANE, BAY = 2.25, -2.4, 1.35, 1.65, 4.5
BACK = {URU: (-6.2, 6.5), C47: (-8.1, 7.3), C48: (-8.8, 8.3), C49: (-7, 8.5)}
RADIUS, CROSS = 8, (10.2, 13.4)                         # junction curve, zebra

LIGHT, DARK = ('Ground', '9a978f', 'paver'), ('Ground', '5d5c5e', 'paver')
SMALL = {LIGHT: ('Ground', '9a9790', 'broom'), DARK: ('Ground', '656466', 'broom')}
TILE, TILE2 = ('Ground', '62605d', 'broom'), ('Ground', '565554', 'broom')
ASPHALT, SLAB = ('Ground', '5d5c5a', 'plain'), ('Ground', 'aaa497', 'slab')
STONE, EDGE = ('Ground', 'bbb5a7', 'paver'), ('Ground', 'c9c4b6', 'plain')
YELLOW, WORN = ('Ground', 'd2a63a', 'paver'), ('Ground', 'bfa468', 'paver')
WHITE, GRATE = ('Ground', 'dedbd0', 'plain'), ('Ground', '45413d', 'grate')
RAMP, YARD = ('Ground', 'b7b0a1', 'broom'), ('Ground', 'aea99e', 'broom')
LAWN, SOIL, GRAVEL = ('Ground', '6b8a3c', 'grass'), ('Ground', '6e5840', 'soil'), ('Ground', '99948a', 'asphalt')


def tile(s, v):
    """Square setts: the 1.5 m broom panels shrunk to 21 cm."""
    return s*7, v*7


def turned(s, v):
    """Pavers laid with their long side across the sidewalk."""
    return v, s


def flat(shape, height, slack=.006):
    """True if the plain triangles of a small shape already follow the ground."""
    triangles = get_parts(constrained_delaunay_triangles(shape))
    if len(triangles) > 30:
        return False
    for triangle in triangles:
        corners = triangle.exterior.coords[:3]
        levels = [height(*p) for p in corners]
        for mix in ((.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.34, .33, .33), (.75, .25, 0), (0, .75, .25), (.25, 0, .75)):
            x, z = (sum(m*p[k] for m, p in zip(mix, corners)) for k in (0, 1))
            if abs(height(x, z)-sum(m*h for m, h in zip(mix, levels))) > slack:
                return False
    return True


def floor(part, color, shape, height, line=None, uv=None, offset=0):
    """Scene.sheet with a paving pattern and without needless cuts on even ground."""
    n = len(part.faces)
    for piece in polygons(shape):
        if flat(piece, height):
            scene._facets(part, color, piece, height, Frame(line) if line else None, offset)
        else:
            scene.sheet(part, color, piece, height, line, scene.detail, offset)
    if uv:
        part.faces[n:] = [(c, p, [uv(*q) for q in maps]) for c, p, maps in part.faces[n:]]


def cut(line, a, b, s0=0, s1=1e9):
    """Strip between offsets a and b, from station s0 to s1, mitred at the bends."""
    frame = FRAMES[line]
    s0, s1 = max(0, s0), min(frame.length, s1)
    if s1-s0 < .02:
        return Polygon()
    sides = [[], []]
    for i, (start, (_, q, d, size)) in enumerate(zip(frame.starts, frame.segments)):
        end = start+size
        for side, v in zip(sides, (a, b)):
            if start <= s0 < end:
                side.append(frame.at(s0, v)[0])
            if s0 < end < s1 and i+1 < len(frame.segments):
                e = frame.segments[i+1][2]
                side.append(shift(q, d, v*(d[1]*e[0]-d[0]*e[1])/(1+d[0]*e[0]+d[1]*e[1]), v))
        if start < s1 <= end+1e-6:
            for side, v in zip(sides, (a, b)):
                side.append(shift(frame.segments[i][0], d, s1-start, v))
            break
    return Polygon([*sides[0], *reversed(sides[1])]).buffer(0)


def station(line, x):
    return line.project(line.intersection(LineString([(x, -1100), (x, -500)])))


def place(line, s, v):
    return FRAMES[line].at(s, v)


# Plan --------------------------------------------------------------------------
NODES = [(c, URU.project(Point(p)), c.project(Point(p))) for c, p in
         ((C47, node47), (C48, points('w37975146')[1]), (C49, points('w37975146')[2]))]
minor = {*scene.plan['streets'], 'w176099313', 'w997715174'}
AQUILINO = 7.3                                          # kerb of Calle Aquilino de la Guardia from its centre line
avenues = merge(*[line.buffer(AQUILINO if ref == 'w380236768' else width/2, cap_style='flat') for ref, width, line in scene.roads
                  if ref not in minor and scene.data.get(ref, {}).get('tags', {}).get('highway') not in
                  (None, 'service', 'footway', 'cycleway')])
free = scene.frame.difference(scene.buildings.buffer(.03)).difference(avenues)
spine = cut(URU, -HALF, HALF)
throats, crossings, landings, curves = [], [], [], []
for c, u, s in NODES:
    b = SIDE[c]
    lo, hi = CROSS[0]-.1, CROSS[1]+.8
    throats.append(merge(*[Polygon([place(c, s+t, v*b)[0] for t, v in (
        (0, NEAR), (k*(hi+1.2), NEAR), (k*(hi+1.2), LANE), (k*hi, 2.05), (0, 2.05))]).buffer(0) for k in (-1, 1)]))
    arms = merge(throats[-1], cut(URU, -HALF, HALF, u-25, u+25), cut(c, NEAR*b, LANE*b, s-25, s+25))
    curves.append(arms.buffer(RADIUS, 12).buffer(-RADIUS, 12).difference(arms))
    for k in (-1, 1):
        t = k*(CROSS[0]+CROSS[1])/2
        crossings += [(c, s+t, -.175*b), (URU, u+t, 0)]
        landings += [cut(c, -6, 6, s+min(k*lo, k*hi), s+max(k*lo, k*hi)),
                     cut(URU, -6, 6, u+min(k*lo, k*hi), u+max(k*lo, k*hi))]
table = merge(cut(URU, -HALF, HALF, 9.3, URU.length-8.8), *curves,
              *[throats[i].intersection(cut(c, -3, 3, s-CROSS[1]-.9, s+CROSS[1]+.9)) for i, (c, _, s) in enumerate(NODES)])
scene.table(table)
# Parking bays by easting, ends chamfered.
PARK = {C49: ((-458, -472), (-477, -492), (-499, -518), (-523, -552), (-557, -591.5), (-624.5, -661), (-691, -709),
              (-717, -738), (-746, -768)),
        C48: ((-753, -722), (-715, -690), (-684, -660), (-636, -603.5), (-570, -541), (-508, -481), (-474, -438),
              (-432, -405)),
        C47: ((-584.5, -612), (-618, -650), (-656, -690), (-696, -731))}
bays = {c: [] for c in CALLES}
for c, rows in PARK.items():
    for p, q in rows:
        s, t, b = station(c, p), station(c, q), SIDE[c]
        n = 3.1
        bays[c].append(cut(c, LANE*b, BAY*b, s, t).intersection(
            merge(cut(c, 0, BAY*b, s+n, t-n), *[Polygon([place(c, u, v*b)[0] for u, v in
                  ((e, LANE), (e+k*n, BAY), (e+k*n, LANE))]) for e, k in ((s, 1), (t, -1))])))
lanes = {c: cut(c, NEAR*b, LANE*b) for c, b in SIDE.items()}
road = merge(spine, *lanes.values(), *throats, *curves, *[g for rows in bays.values() for g in rows])
mouths = merge(road, avenues).buffer(4, 8).buffer(-4, 8).difference(merge(road, avenues))
mouths = merge(*[g for g in polygons(mouths) if g.distance(avenues) < .1 and g.distance(road) < .1 and g.area < 30]).intersection(free)
road = merge(road, mouths).intersection(free)
corridor = {line: cut(line, *BACK[line]).intersection(free) for line in BACK}
walk = merge(*corridor.values()).difference(road)
walk = merge(*[g for g in polygons(walk) if g.area > 1.5])
corner = cut(URU, -16.3, 16.3)                        # paved with the Uruguay rhythm
square = merge(*[cut(c, -10.6, 10.6, s-10.4, s+10.4) for c, _, s in NODES])

# Driveways: street, easting, width, +1 on the parking side. Mapped entrances first.
ENTRIES = [(C49, -664.8, 5, 1), (C49, -678.5, 5, 1), (C49, -687, 5, 1), (C49, -713.3, 5.5, 1), (C49, -742.1, 5.5, 1),
           (C49, -554.6, 5, 1), (C49, -520.9, 5, 1), (C49, -496, 5.5, 1), (C49, -494.8, 5, -1), (C49, -473.9, 5, -1),
           (C49, -444.3, 5, -1), (URU, -967.15, 5.5, 1), (URU, -986.86, 5.5, -1)]
SEEN = [(C47, -588.5, 8.6, -1), (C47, -602, 9, -1), (C47, -640, 5, -1), (C47, -676, 6, -1), (C47, -653, 4.6, 1),
        (C47, -693, 4.6, 1), (C48, -647.5, 9, 1), (C48, -683.5, 7, -1), (C48, -530, 5, 1), (C48, -498, 5, -1),
        (C48, -452, 6, -1), (C48, -719, 5, 1), (C49, -647, 11, -1), (C49, -664.5, 8, -1), (C49, -682.5, 11, -1),
        (C49, -699.5, 9, -1), (C49, -553, 5, -1)]
DEEP = 1.
ramps, drives = [], []
for i, (line, at, width, side) in enumerate(ENTRIES+SEEN):
    if line is URU:
        s, v, k = URU.project(URU.intersection(LineString([(-700, at), (-500, at)]))), HALF*side, side
    else:
        s, b = station(line, at), SIDE[line]
        k = side*b
        inside = any(g.contains(Point(place(line, s, 3*b)[0])) for g in bays[line])
        v = (NEAR if side < 0 else BAY if inside else LANE)*b
    back = BACK[line][k > 0]
    ramps.append((line, v, k, cut(line, v, v+k*DEEP, s-width/2, s+width/2).intersection(walk)))
    drives.append(cut(line, v, back, s-width/2, s+width/2).intersection(walk))
ramp_area, drive_area = merge(*[r[3] for r in ramps if r[0] is not URU]), merge(*drives)
ramps = [r for r in ramps if r[0] is not URU]
scene.detail = table.buffer(1.7).difference(table.buffer(-.2)).buffer(0)
prepare(scene.detail)
ground, acera, calzada = scene.ground, scene.walk_y, scene.road_y

# Roadways ------------------------------------------------------------------------
calle = scene.part('Suelo', 'Near Calzadas')
adoquin = scene.part('Suelo', 'Near Cruces y calle compartida')
rejas = scene.part('Suelo', 'Near Canales de drenaje')
paint = scene.part('Suelo', 'Near Pasos y flechas')
bump = table.buffer(1.6)
setts = table.intersection(road)
patches = []
s = 12
while s < URU.length-12:                                # relaid stretches, slightly darker
    size = rng.uniform(1.5, 7)
    patches.append(cut(URU, -HALF, HALF, s, s+size))
    s += size+rng.uniform(5, 16)
relaid = merge(*patches).intersection(setts)
COVERS = [(c, s+t, v) for c, _, s in NODES for t, v in ((5.2, .2), (-3.6, 2.9))]
covers = merge(*[cut(c, v-.55, v+.55, s-.55, s+.55) for c, s, v in COVERS]).intersection(setts)
mains = merge(*[cut(URU, -HALF-.52, -HALF-.06, u-7.4, u+7.4) for _, u, _ in NODES]).intersection(setts)
for color, shape in ((TILE2, relaid), (TILE, setts.difference(relaid))):
    floor(adoquin, color, shape.difference(merge(covers, mains)), calzada, URU, tile)
floor(adoquin, EDGE, covers, calzada, URU)
for c, s, v in COVERS:
    (x, z), a = place(c, s, v)
    kit.manhole(adoquin, x, z, calzada(x, z)+.026, a)
rail = merge(*[cut(URU, -HALF-.43, -HALF-.15, u-7.3, u+7.3) for _, u, _ in NODES]).intersection(mains)
floor(rejas, EDGE, mains.difference(rail), calzada, URU)
floor(rejas, GRATE, rail, calzada, URU, offset=-.02)
open_road = road.difference(table).difference(spine)
for c, b in SIDE.items():
    line = lanes[c].intersection(open_road).difference(merge(*[lanes[d] for d in CALLES if d is not c]))
    slot = cut(c, DRAIN*b, LANE*b).intersection(line).difference(bump)
    cross = [s for d, _, n in NODES if d is c for s in (n-CROSS[1]-3.1, n+CROSS[1]+3.1)]
    grid = merge(*[cut(c, NEAR*b+.02*b, DRAIN*b, s-.16, s+.16) for s in cross]).intersection(line)
    pale = merge(*[cut(c, NEAR*b+.02*b, DRAIN*b, s-.24, s+.24) for s in (
        *[q+k*3.4 for q, k in zip(cross, (-1, 1))], *[k for k in range(30, int(c.length), 47)])]).intersection(line)
    worn = merge(*[cut(c, NEAR*b, DRAIN*b, k, k+rng.uniform(3, 9)) for k in range(24, int(c.length), 38)]).intersection(line)
    floor(rejas, GRATE, slot, calzada, c)
    floor(rejas, GRATE, grid.difference(slot), calzada, c, turned)
    rest = line.difference(merge(slot, grid, pale))
    for color, shape in ((('Ground', '545352', 'plain'), rest.intersection(worn)), (ASPHALT, rest.difference(worn))):
        floor(calle, color, shape, calzada, c)
    floor(calle, SLAB, pale.difference(slot), calzada, c)
    for bay in bays[c]:
        floor(calle, SLAB, bay.intersection(road), calzada, c, lambda s, v, b=b: (s, v*b-LANE))
paved = merge(*lanes.values(), *[g for rows in bays.values() for g in rows], table)
floor(calle, ASPHALT, merge(road, mouths).difference(paved.buffer(.001)), calzada, URU)

# Kerbs ------------------------------------------------------------------------------
bordes = scene.part('Suelo', 'Near Bordillos')
ring = walk.intersection(merge(road, avenues).buffer(.15)).difference(merge(drive_area.intersection(
    merge(*lanes.values(), *[g for r in bays.values() for g in r]).buffer(.16)), ramp_area))
# No riser across the roadway where Calles 47 and 48 run on into the scene of Calle Aquilino.
across = merge(cut(C47, LANE*SIDE[C47]+.02, NEAR*SIDE[C47]-.02, 0, .3), cut(C48, LANE*SIDE[C48]+.02, NEAR*SIDE[C48]-.02, C48.length-.3, C48.length)).buffer(.01)
edges = walk.boundary.intersection(merge(road, avenues).buffer(.02)).difference(ramp_area.buffer(.01))
edges = edges.difference(across)
zones = [(YELLOW, square, URU)]
for c, b in SIDE.items():
    for k, reach in ((NEAR, (NEAR-.3, NEAR+.05)), (LANE, (LANE-.05, LANE+1.3))):
        s = 0
        while s < c.length:
            size = rng.uniform(3, 9)
            pick = rng.random()
            color = YELLOW if pick < .62 else WORN if pick < .8 else STONE
            zones.append((color, cut(c, reach[0]*b, reach[1]*b, s, s+size), c))
            s += size
zones += [(STONE, scene.frame, URU)]
left, edge = ring, edges
for color, zone, line in zones:
    floor(bordes, color, left.intersection(zone), acera, line)
    scene.riser(bordes, color, edge.intersection(zone), lambda x, z: calzada(x, z)-.03, acera, 5)
    left, edge = left.difference(zone), edge.difference(zone)
for line, v, k, shape in ramps:
    def slope(x, z, line=line, v=v, k=k):
        t = (FRAMES[line].unwrap([(x, z)])[0][1]-v)*k/DEEP
        return ground(x, z)+ROAD+.02+(WALK-ROAD-.02)*min(1, max(0, t))
    floor(bordes, RAMP, shape, slope, line, lambda s, q, v=v: (s*1.5, (q-v)*1.5+.01))
    rim = shape.boundary
    foot = rim.intersection(road.buffer(.02))
    scene.riser(bordes, RAMP, foot, lambda x, z: calzada(x, z)-.03, slope, 5)
    scene.riser(bordes, STONE, rim.difference(foot.buffer(.02)), lambda x, z: slope(x, z)-.01, acera, 5)

# Openings in the paving ----------------------------------------------------------------
paved = walk.difference(ring).difference(ramp_area)
pits, holes = scene.part('Suelo', 'Near Alcorques y jardineras'), []
clear = Clear(merge(*landings, drive_area.buffer(.5), scene.buildings.buffer(.25)))


def opening(line, s, v, length, width, fill=LAWN, level=-.012, inside=None):
    """Planted opening with a pale concrete edging. Returns its soil or None."""
    shape = cut(line, v-width/2, v+width/2, s-length/2, s+length/2)
    if not (inside or paved).buffer(.02).contains(shape):
        return None
    inner = shape.buffer(-.1, join_style='mitre')
    floor(pits, EDGE, shape.difference(inner), acera, line, offset=.014)
    floor(pits, fill, inner, acera, line, offset=level)
    scene.riser(pits, EDGE, shape.boundary, lambda x, z: acera(x, z)-.01, lambda x, z: acera(x, z)+.014, 5)
    scene.riser(pits, EDGE, inner.boundary, lambda x, z: acera(x, z)+level-.01, lambda x, z: acera(x, z)+.014, 5)
    holes.append(shape)
    (x, z), a = place(line, s, v)
    clear.add(x, z, max(length, width)/2+.1)
    return inner


number, copas = 0, []                                  # copas: kind, place and parts of every tree


def plant(kind, x, z, **options):
    global number
    number += 1
    near = scene.part('Arbolado', f'Near Copa {number:03}')
    core = scene.part('Arbolado', f'Mid Tronco {number:03}')
    kind(scene, near, core, x, z, acera(x, z)-.04, **options)
    scene.counts[kind.__name__] += 1
    copas.append((kind.__name__, (x, z), near, core))


macizos = scene.part('Jardines', 'Near Macizos y flores')
# Framed heliconia beds and strap-leaf clumps, where the photos show them.
for line, x, v, size in ((C48, -652, 4.9, 1.5), (C48, -655.8, 4.9, 1.6), (C48, -659.6, 4.9, 1.5), (C48, -617.4, 4.9, 1.4),
                         (C48, -610.6, 5, 1.5), (C48, -606.6, 5, 1.5), (C48, -570.8, 4.9, 1.4), (C49, -628.5, -4.6, 1.2),
                         (C48, -671, 4.9, 1.5)):
    s = station(line, x)
    if opening(line, s, v, 2.2, 1.9, SOIL, -.03):
        for du, dv in ((-.62, -.25), (.6, -.3), (.1, .1), (-.35, .5), (.6, .5)):
            (px, pz), _ = place(line, s+du, v+dv)
            flora.heliconia(scene, macizos, px, pz, acera(px, pz)-.03, size*rng.uniform(.85, 1.1))
        scene.counts['heliconias'] += 1
        if x in (-617.4, -610.6, -606.6, -570.8):          # slim street trees growing out of the bed
            (px, pz), _ = place(line, s+.3, v+.15)
            plant(flora.feathery_tree, px, pz, height=rng.uniform(5.4, 6.8), spread=rng.uniform(2.1, 2.7))
flowering = [(*place(C48, station(C48, x), v)[0], size) for x, v, size in ((-607.4, -7.2, 1), (-565.6, 7, .85))]
for x, z, size in flowering:
    clear.add(x, z, 2.6*size)
trees = []
core = Polygon([(-690, -950), (-515, -950), (-515, -715), (-690, -715)])
# Before the glass bank on Calle 48 two photos fix the trees: estimated station, photo station and offset.
# The same car took both, and the corner of the bank gives its true places.
BANCO = [(station(C48, -389.5), station(C48, -398.7), 5), (station(C48, -378.1), station(C48, -386.9), 5)]
front, moved = [], {}                                   # moved: index of the pit -> its estimated place
ROWS = [(C49, -1, 3.55, 10.5), (C49, 1, 5.7, 10.5), (C48, 1, 3.55, 11), (C48, -1, 5.7, 11.5), (C47, 1, 3.55, 11), (C47, -1, 5.7, 10.5)]
for line, side, v, step in ROWS:
    b = SIDE[line]
    for x, z, a in Row(scene, line, side*v).places(step, 4, clear=clear, radius=1.3, jitter=.8):
        s = line.project(Point(x, z))
        if side == b and not any(g.contains(Point(place(line, s, 3*b)[0])) for g in bays[line]):
            continue
        near = min(abs(s-n) for c, _, n in NODES if c is line)
        busy = core.contains(Point(x, z))
        spot_ = next(((t, w) for p, t, w in BANCO if line is C48 and side > 0 and abs(s-p) < 2), None)
        size = (2.2, 2) if spot_ else (2.5, 1.5)
        if near > 17 and (busy or rng.random() < .42) and opening(line, *(spot_ or (s, side*v)), *size, SOIL if rng.random() < .7 else LAWN, -.03):
            if busy or rng.random() < .8:
                trees.append((*(place(line, *spot_)[0] if spot_ else (x, z)), line))
                front += [trees[-1]] if spot_ else []
            if spot_:
                moved[len(holes)-1] = cut(line, side*v-.75, side*v+.75, s-1.25, s+1.25)
for side, v, step in ((1, 3.55, 9.4), (-1, 3.55, 11)):
    for x, z, a in Row(scene, URU, side*v).places(step, 11, URU.length-11, clear, .95, .9):
        s = URU.project(Point(x, z))
        if min(abs(s-u) for _, u, _ in NODES) > 15 and (core.contains(Point(x, z)) or rng.random() < .5) and opening(URU, s, side*v, 1.5, 1.5, SOIL if rng.random() < .85 else LAWN, -.03):
            trees.append((x, z, URU))
for x, z, line in trees:
    pick = rng.random()
    if pick < .62:
        tall, wide = rng.uniform(5.8, 8), rng.uniform(3, 4)
        if (x, z, line) in front:                        # forks at four metres, crowns meet over the sidewalk
            tall, wide = 9.6, 5.2
        plant(flora.feathery_tree, x, z, height=tall, spread=wide)
    elif pick < .85:
        plant(flora.broad_tree, x, z, height=rng.uniform(6.2, 8.6), spread=rng.uniform(2.9, 3.7))
    else:
        plant(flora.round_tree, x, z, height=rng.uniform(4.6, 6), spread=rng.uniform(2.1, 2.7), clipped=False)
# The draw runs over the estimated pits, so that the grass of all other pits stays as reviewed.
sown = len(macizos.faces)
flora.tufts(scene, macizos, merge(*[moved.get(i, h) for i, h in enumerate(holes)]).buffer(-.25), lambda x, z: acera(x, z)-.012, .7)
vacated = merge(*moved.values()).buffer(.3)
macizos.faces[sown:] = [f for f in macizos.faces[sown:] if not vacated.contains(Point(f[1][0][:2]))]
scene.rng = Random(39)
flora.tufts(scene, macizos, merge(*[holes[i] for i in moved]).buffer(-.25), lambda x, z: acera(x, z)-.012, .7)
scene.rng = rng

# Yards between the sidewalk and the buildings -----------------------------------------------------
u48, s48 = NODES[1][1:]
lots = merge(*[Polygon(f['points']).buffer(.05) for f in scene.data.values()
               if f.get('tags', {}).get('amenity') == 'parking' and len(f['points']) > 3])
reach = {URU: (-12.8, 12.8), C47: (-12.4, 12), C48: (-12.9, 13), C49: (-12.4, 12.4)}
square48 = cut(URU, 6.4, 34, u48-36, u48-6)
yard = merge(square48, *[cut(line, *v) for line, v in reach.items()]).intersection(free).difference(merge(walk, road, lots))
yard = merge(*[g for g in polygons(yard.buffer(-.25).buffer(.25, join_style='mitre')) if g.area > 6]).difference(merge(walk, road))
patios = scene.part('Suelo', 'Near Retiros y patios')
ramp48 = cut(URU, -7.7, -4.1, u48+7.7, u48+11.7)        # dark crossing patch on the north-west corner


def spot(line, x0, x1, a, b):
    """Zone of a street between two eastings and two offsets."""
    s, t = sorted((station(line, x0), station(line, x1)))
    return cut(line, a, b, s, t)


plaza = merge(square48, cut(URU, 6.4, 13, u48-44, u48-6), cut(C48, 8.2, 13, s48+6, s48+46)).intersection(yard)
green = merge(cut(URU, 7.2, 11.4, u48-40, u48-31).buffer(-.8).buffer(.8), cut(C48, 9.3, 12.6, s48+23, s48+34).buffer(-.8).buffer(.8),
              cut(URU, 27.6, 32.4, u48-34, u48-15).buffer(-1).buffer(1), cut(C48, 9.5, 12.6, s48+37, s48+45).buffer(-.8).buffer(.8)).intersection(plaza.buffer(-.3))
# Gardens behind the street fences of the white house on Calle 49 and the painted club. The paving stops at the fence.
def behind(a, b, *points):
    """Plan shape from distances along a front a-b and out from it."""
    d = axis(a, b)
    return Polygon([shift(a, d, u, w) for u, w in points])


huertos = merge(*[behind((-656.39, -928.38), (-645.29, -930.73), *ring) for ring in (
    ((1.7, 0), (5.85, 0), (5.85, 9.5), (1.7, 9.5)), ((8.8, 0), (15.95, 0), (15.95, 9.5), (8.8, 9.5)))],
    behind((-779.37, -925.85), (-774.18, -901.33), (26, -9), (32.2, -9), (32.2, 5.4), (26, 5.4)))
# Grass strip along the low kerb of the glass bank, under the back row of street trees.
banco = cut(C48, 9, 13, station(C48, -401), C48.length-1)
gardens = merge(huertos, banco).intersection(yard).difference(ramp48)
# Lawns of the square as a photo from Calle 48 shows them: paving up to 12 m, a pale path between two lawns.
parterres = polygons(green)
prado = merge(cut(C48, 12.2, 13, 204.4, 207.8), cut(C48, 12.2, 16.5, 207.7, 211.6)).intersection(plaza.buffer(-.05))
viejo = merge(*[g for g in parterres if cut(C48, 9, 17, 204, 216).intersects(g)])
verde = merge(*[g for g in parterres if not g.intersects(viejo)], viejo.intersection(cut(C48, 17.1, 60)), prado)
zones = [(LAWN, verde), (LIGHT, plaza), (GRAVEL, spot(C48, -641, -592, 8, 14)), (YARD, spot(C48, -641, -620, -14, -8)),
         (TILE, spot(C48, -620, -590, -14, -8)), (LIGHT, cut(URU, -14, -6, u48, u48+50)), (LIGHT, spot(C48, -584, -546, -14, -8)),
         (LAWN, cut(URU, 7.6, 12, u48+36, u48+54)), (LIGHT, cut(URU, 6, 14, u48, u48+80)), (LIGHT, cut(URU, -14, -6, u48-76, u48-8)),
         (LIGHT, spot(C49, -577, -556, -13, -6)), (YARD, spot(C49, -652, -611, -13, -6)), (YARD, spot(C47, -612, -578, 6, 13))]
# Lawn of the low white house, read from a photo on Calle 47. It replaces the estimated yard there.
solar = Polygon([(-565.2, -770), (-544.1, -775.1), (-539.6, -753.4), (-560.5, -749)]).intersection(free).difference(merge(walk, road))
# Paved courts that photos show in front of two buildings, where the survey lawns were estimated.
aire = free.difference(merge(walk, road, scene.buildings.buffer(.03)))
patio = merge(cut(C49, 8.5, 18.7, 287.3, 305.5), cut(C49, 8.5, 17, 305.4, 309)).intersection(aire)
e_ = axis((-403.2, -881.6), (-373.6, -902.9))
tarima = Polygon([shift((-403.2, -881.6), e_, i, -j) for i, j in ((11.3, .05), (26.1, .05), (26.1, 6.4), (11.3, 6.4))])
if tarima.distance(Point(-384, -880)) > 6:              # the floor of the fronts scene lies on the street side
    tarima = Polygon([shift((-403.2, -881.6), e_, i, j) for i, j in ((11.3, .05), (26.1, .05), (26.1, 6.4), (11.3, 6.4))])
muro = Polygon([(-403.2, -881.6), (-373.6, -902.9), (-389.2, -924.7), (-419, -903.8)])
patio943 = merge(cut(C48, -19, -8.8, 366.4, 391.5), cut(C48, -19, -12.85, 391.4, 401.6))
patio943 = patio943.intersection(merge(aire, scene.buildings.difference(muro).intersection(patio943).buffer(.04))).difference(merge(walk, road, yard.buffer(-.01), tarima.buffer(-.02), muro.buffer(.01)))
patio943 = merge(patio943, yard.intersection(cut(C48, -12.95, -8.75, 366.4, 391.5)).difference(tarima.buffer(-.02)))
patio, patio943 = (merge(*[q for q in polygons(g) if q.area > .3]) for g in (patio, patio943))
# Paving before the gate and the fence of the white house, and before the building east of it.
umbral = cut(C49, 8.5, 12.4, 226.7, 247.8).intersection(yard).difference(gardens)
losa = umbral.intersection(merge(cut(C49, 8.5, 12.4, 226.7, 235.2), cut(C49, 9.2, 12.4, 242.3, 245.4)))
floor(patios, LAWN, gardens, acera, C48)
apart = merge(solar, gardens, patio, patio943, losa)     # laid on their own
vacios = [h for h in holes if any(h.contains(Point(q)) for q in ((-635.2, -919.7), (-645.2, -917.5), (-560.8, -830), (-550.2, -832.2)))]
assert len(vacios) == 4
holes = [h for h in holes if h not in vacios]
fuera = merge(*vacios).buffer(.02)
pits.faces = [f for f in pits.faces if not fuera.contains(Point(*[sum(q[k] for q in f[1])/len(f[1]) for k in (0, 1)]))]
sitios = clear.spots[:]                                  # the new openings must not change the later draws
NUEVOS = {'flor': (C48, 209.55, 4.95, 1.95, 1.7), 'oscuro': (C48, 214.4, 5, 1.7, 1.8), 'hojas': (C48, 205.5, 5.5, 2.4, 2.4),
          'matas': (C48, 217.8, 5.4, 2.2, 1.9), 'roca': (C49, 237.6, 5.7, 1.9, 1.3), 'cesped420': (C49, 291.4, 5.85, 2.2, 1.4),
          'cesped943': (C48, 379, -9.75, 2.2, 1.4)}
suelos = {k: opening(*q, LAWN if k in ('roca', 'cesped420', 'cesped943') else SOIL, -.03 if k in ('flor', 'oscuro', 'hojas', 'matas') else -.012,
                     patio943 if k == 'cesped943' else None) for k, q in NUEVOS.items()}
assert all(suelos.values()), [k for k, g in suelos.items() if not g]
clear.spots[:] = sitios
PARDO = ('Ground', '8f8172', TILE[2])
rayas = merge(*[cut(C49, 10.2, 15.4, k-.06, k+.06) for k in (289.4, 292, 294.6, 299.4, 302, 304.6)]).intersection(patio)
senda = cut(C49, 9, 16.6, 296.2, 297.3).intersection(patio)
floor(patios, PARDO, patio.difference(senda), acera, C49, tile)
floor(patios, ('Ground', 'a0563f', TILE[2]), senda, acera, C49, tile)
floor(patios, YELLOW, rayas, acera, C49, offset=.014)
azul = cut(C48, -15.2, -11.4, 396.6, 399.8).intersection(merge(patio943, yard).buffer(-.1))
floor(patios, SLAB, patio943.difference(merge(*holes)), acera, C48)
floor(patios, ('Ground', '3c78b4', 'plain'), azul, acera, C48, offset=.016)
floor(patios, SLAB, losa, acera, C49)
left, lawns, banded = yard.difference(ramp48), [green], [umbral.difference(losa)]
for color, zone in zones:
    shape = left.intersection(zone)
    if zone is verde:
        floor(patios, LAWN, shape, acera, C48)
        left = left.difference(zone)
        continue
    if color == LIGHT:
        banded.append(shape.difference(apart))
    else:
        floor(patios, color, shape.difference(apart), acera, C48, tile if color == TILE else None)
    lawns += [shape] if color == LAWN else []
    left = left.difference(zone)
for line in (C49, C48, C47, URU):
    s = 0
    while s < line.length:
        size = rng.uniform(13, 27)
        for side in (-1, 1):
            zone = cut(line, 0, side*14, s, s+size)
            shape = left.intersection(zone)
            pick = rng.random()
            color = LAWN if pick < .42 else YARD if pick < .8 else LIGHT
            if color == LIGHT:
                banded.append(shape.difference(merge(apart, umbral)))
            else:
                floor(patios, color, shape.difference(merge(apart, umbral)), acera, line)
            lawns += [shape] if color == LAWN else []
            left = left.difference(zone)
        s += size
banded = merge(*banded)
bars = merge(*[cut(URU, v, v+.5, u48+8.1, u48+11.3) for v in (-7.2, -6.2, -5.2)])
floor(patios, ('Ground', '5b5957', 'plain'), ramp48.difference(bars), acera, URU)
floor(patios, WHITE, bars, acera, URU)

# Sidewalk bands -----------------------------------------------------------------------------
aceras = scene.part('Suelo', 'Near Aceras de adoquín')
# Ribbed guide strip from the kerb line to the wall of the corner restaurant.
guide = merge(cut(URU, 9.7, 10.1, u48+3, u48+10.4)).intersection(paved)
floor(aceras, ('Ground', '5f5e5f', 'tactile'), guide, acera, URU)
# The terrace floor of the corner restaurant (fronts scene) comes up to sidewalk level at this corner.
step = Polygon([(-571.71, -844.29), (-571.37, -842.73), (-569.71, -843.09), (-570.05, -844.66)])
paved = merge(paved, banded).difference(merge(*holes, guide, ramp48, step))
for line in (URU, C49, C48, C47):
    zone = merge(corner, plaza, cut(URU, -14, 14)) if line is URU else merge(corridor[line], cut(line, -14, 14))
    mine = paved.intersection(zone)
    paved = paved.difference(zone)
    mine = merge(*[g for g in polygons(mine) if g.area > .01])
    s, dark, done = 0., False, None
    while s < line.length:
        size = .3*(rng.choice((2, 3, 3, 4)) if dark else rng.choice((4, 5, 5, 6, 7)))
        band = cut(line, -17, 46 if line is URU else 17, s, s+size)
        piece = mine.intersection(band)
        if done is not None:
            piece = piece.difference(done)
        color = DARK if dark else LIGHT
        floor(aceras, color, piece.difference(drive_area), acera, line, turned)
        floor(aceras, SMALL[color], piece.intersection(drive_area), acera, line, tile)
        mine, done = mine.difference(band), band
        s, dark = s+size, not dark
    floor(aceras, LIGHT, mine, acera, line, turned)

# The scene of Calle Aquilino de la Guardia goes on here, at the ends of Calles 49, 48 and 47.
NEIGHBOUR = merge(*[Polygon(p) for p in (
    [(-426.9297, -981.2899), (-425.5546, -982.2895), (-424.3635, -980.6641), (-424.0331, -980.1414), (-423.7775, -979.5783), (-423.7517, -979.4913), (-413.8852, -965.9772), (-413.8097, -965.9257), (-413.3515, -965.5109), (-412.9544, -965.0372), (-410.9339, -962.2576),
     (-412.309, -961.258), (-412.2135, -961.1266), (-412.7021, -959.9169), (-412.257, -959.3184), (-412.2465, -959.3253), (-410.1471, -960.8514),
     (-410.0246, -960.95), (-409.9124, -961.0602), (-409.8116, -961.1808), (-409.723, -961.3107), (-409.6477, -961.4487), (-409.5862, -961.5934),
     (-409.5393, -961.7434), (-409.5073, -961.8974), (-409.4905, -962.0537), (-409.4892, -962.2109), (-409.5033, -962.3675), (-409.5328, -962.5219), (-409.5772, -962.6728), (-409.6362, -962.8185), (-409.7093, -962.9577), (-409.7956, -963.0891), (-424.4191, -983.119),
     (-424.5177, -983.241), (-424.6277, -983.3527), (-424.7481, -983.4531), (-424.8778, -983.5413), (-425.0155, -983.6163), (-425.1599, -983.6775), (-425.3095, -983.7243), (-425.4631, -983.7562), (-425.619, -983.7729), (-425.7758, -983.7742), (-425.932, -983.7603), (-426.086, -983.731), (-426.2365, -983.6869), (-426.3819, -983.6282), (-426.5209, -983.5556), (-426.6521, -983.4697), (-427.8755, -982.5804)],
    [(-376.9255, -884.2074), (-373.7287, -873.1854), (-371.7263, -866.2817), (-370.3548, -867.2969), (-375.5542, -885.2232)],
    [(-547.9688, -750.2488), (-549.5344, -749.919), (-546.0935, -733.5832), (-544.5356, -733.9493)],)])
# Grass bank down to the terrain behind every open edge.
plate = merge(walk, road, yard, ramp48, patio, patio943)
bank = plate.buffer(1.5, join_style='mitre').difference(plate).intersection(free).difference(NEIGHBOUR)
bank = merge(*[g for g in polygons(bank) if g.area/g.length > .02])
banks = scene.part('Suelo', 'Near Taludes')


def fall(x, z):
    p = Point(x, z)                                     # the slope of the neighbour is 1.4 m wide
    return ground(x, z)-.06+(WALK+.04)*max(0, 1-plate.distance(p)/1.5, 1-NEIGHBOUR.distance(p)/1.4)


entries = merge(*[cut(line, 0, 14*k, s-w/2, s+w/2) for line, k, s, w in (
    (line, side if line is URU else side*SIDE[line], URU.project(Point(-618, at)) if line is URU else station(line, at), width)
    for line, at, width, side in ENTRIES)])
floor(banks, RAMP, bank.intersection(entries), fall, C49)
floor(banks, LAWN, bank.difference(entries), fall, C49)
# The portico of the tower at Calle 47 is open at sidewalk level, so the paving runs up to its floor.
portico = Polygon(scene.data['w146804086']['points']).buffer(.05)
floor(banks, STONE, portico.intersection(plate.buffer(.06)).difference(merge(plate, bank, NEIGHBOUR)), lambda x, z: acera(x, z)-.012, C47)
rim = plate.boundary.difference(merge(bank, avenues, scene.buildings, NEIGHBOUR, across).buffer(.06))
scene.riser(banks, STONE, rim, lambda x, z: ground(x, z)-.1, lambda x, z: calzada(x, z)-.01, 5)

# Plain underlay for the middle and far levels, just below the finished surface.
GREY = ('Ground', '928f89', 'plain')
cambio = merge(patio, patio943, umbral, green.difference(verde))
grass = merge(merge(*lawns, gardens).difference(cambio), verde)
layers = ((('Ground', TILE[1], 'plain'), setts, lambda x, z: ground(x, z)+WALK-.015),
          (('Ground', '62605d', 'plain'), merge(road.difference(table), ramp_area), lambda x, z: ground(x, z)+ROAD),
          (GREY, walk.difference(ramp_area), scene.walk_y), (('Ground', 'a39e94', 'plain'), merge(yard, patio, patio943).difference(grass), scene.walk_y),
          (('Ground', LAWN[1], 'plain'), grass.intersection(yard), scene.walk_y))
for name, size, drop in (('Mid Base', 10, -.07), ('Base lejana', 15, -.22)):
    under = scene.part('Suelo', name)
    for color, shape, height in layers:
        scene.sheet(under, color, shape.simplify(.04), height, None, offset=drop, size=size)

# Planting against the buildings ---------------------------------------------------------------
def level(x, z):
    return scene.walk_y(x, z)


def box_planter(shape, height, color, seed=.34):
    """Long planter with a thin rim, filled with low ground cover."""
    rim = shape.difference(shape.buffer(-.1, join_style='mitre'))
    scene.riser(muebles, color, shape.boundary, lambda x, z: level(x, z)-.02, lambda x, z: level(x, z)+height, 5)
    scene.sheet(muebles, color, rim, lambda x, z: level(x, z)+height)
    flora.groundcover(scene, macizos, shape.buffer(-.1, join_style='mitre'), lambda x, z: level(x, z)+height-.08, seed)


muebles = scene.part('Mobiliario', 'Near Mobiliario')
black = ('Concrete', '2c2d2e')
bed = spot(C48, -618.6, -611.6, -12.9, -10.3)
box_planter(bed, .5, black)
for x, v, kind, options in ((-617, -11.7, flora.palm, dict(height=4.6, reach=2)), (-614.6, -11.3, flora.broad_tree, dict(height=5.6, spread=2.3)),
                            (-612.6, -11.9, flora.palm, dict(height=3.8, reach=1.9))):
    (px, pz), _ = place(C48, station(C48, x), v)
    plant(kind, px, pz, **options)
# Shrub masses with yellow flowers, by the parking bay and on the square.
for x, z, size in flowering:
    plant(flora.round_tree, x, z, height=3.9*size, spread=2.1*size, clipped=False)
    for i in range(7):
        q = x+size*rng.uniform(-1.2, 1.2), z+size*rng.uniform(-1, 1)
        flora.shrub(scene, macizos, *q, level(*q), rng.uniform(.9, 1.7)*size)
        flora.spider(scene, macizos, q[0]+.5, q[1]+.7, level(*q), .7)
    for i in range(int(95*size)):
        n = flora.heading(rng.uniform(0, 2*pi), rng.uniform(-.75, .95))
        c = flora.add((x, z, level(x, z)+2.5*size), (n, size*rng.uniform(1.72, 2.0)))
        flora.card(macizos, ('Foliage', rng.choice(('e3b021', 'f0c432', 'd79a1c')), 'leaf'), rng, c, n, rng.uniform(.3, .6))
# Whitewashed trees at the corner restaurant, and the small square south of it.
for x, z, tall in ((-571.45, -843.35, 11), (-567.4, -841.6, 12.5), (-561.8, -842.9, 11.5)):
    plant(flora.broad_tree, x, z, height=tall, spread=tall*.47, painted=True)
    clear.add(x, z, .9)
for g in polygons(green):
    (px, pz), = g.centroid.coords
    plant(flora.feathery_tree, px, pz, height=rng.uniform(5, 6.5), spread=2.5)
    clear.add(px, pz, .6)
(px, pz), _ = place(URU, u48-31, 30)
plant(flora.palm, px, pz, height=8.5, reach=3)
flora.tufts(scene, macizos, merge(*lawns).intersection(core).buffer(-.2), level, .25)
for lawn in lawns:
    for g in polygons(lawn):
        if g.area < 14 or g.intersects(green):
            continue
        west, north, east, south = g.bounds
        for i in range(min(5, int(g.area/16)+1)):
            x, z = rng.uniform(west, east), rng.uniform(north, south)
            if g.buffer(-1.1).contains(Point(x, z)) and clear.take(x, z, .9):
                if i == 0 and core.contains(Point(x, z)):
                    plant(flora.palm, x, z, height=rng.uniform(4.5, 7.5))
                else:
                    flora.shrub(scene, macizos, x, z, level(x, z), rng.uniform(.8, 1.5))

# Bollards, lights and furniture -------------------------------------------------------------------
bolardos = scene.part('Mobiliario', 'Near Bolardos de concreto')
gaps = Clear(merge(*landings).buffer(.15), drive_area.buffer(.2), scene.buildings.buffer(.6), merge(*holes).buffer(.15))


def bollard(x, z, a):
    if walk.contains(Point(x, z)) and gaps.take(x, z, .5):
        kit.domed_bollard(bolardos, x, z, level(x, z), a)
        scene.counts['bolardos'] += 1


curb = table.buffer(.8).boundary
for c, u, s in NODES:
    near = curb.intersection(Point(place(c, s, 0)[0]).buffer(15.5))
    for piece in getattr(near, 'geoms', [near]):
        if piece.length > 1:
            f, n = Frame(piece), max(1, round(piece.length/1.85))
            for i in range(n):
                bollard(*(lambda q: (*q[0], q[1]))(f.at((i+.5)*f.length/n)))
for side in (-1, 1):
    for x, z, a in Row(scene, URU, side*(HALF+.6)).places(4.8, 12, URU.length-11):
        if min(abs(URU.project(Point(x, z))-u) for _, u, _ in NODES) > 14.5:
            bollard(x, z, a)
taken = Clear(merge(*landings, drive_area.buffer(.3), scene.buildings.buffer(.3), merge(*holes).buffer(.1), ramp48.buffer(.3)))
for x, z, r in gaps.spots+clear.spots:
    taken.add(x, z, min(r, .6))


def lamp(line, s, v):
    (x, z), a = place(line, s, v)
    if walk.contains(Point(x, z).buffer(.55)) and taken.take(x, z, .4):
        pad = Polygon([shift((x, z), a, i*.34, j*.34) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        scene.sheet(muebles, EDGE, pad, level, line, offset=.014)
        # One part per pole: the kit keeps the tallest middle part in the far silhouette.
        poste = scene.part('Mobiliario', f"Mid Luminaria {scene.counts['luminarias']+1:02}")
        kit.light_pole(poste, x, z, level(x, z), a if v < 0 else (-a[0], -a[1]), height=9)
        scene.counts['luminarias'] += 1


for c, u, s in NODES:
    b = SIDE[c]
    for k in (-1, 1):
        lamp(c, s+k*(CROSS[1]+.7), (NEAR-.75)*b)
    lamp(c, s+6.4, 7.2*b)
for line, v, step, start in ((C49, -2.95, 31, 14), (C48, 2.95, 31, 6), (C47, 2.95, 33, 20), (URU, 2.95, 29, 12), (URU, -2.95, 29, 27)):
    s = start
    while s < line.length-8:
        if line is URU and min(abs(s-u) for _, u, _ in NODES) > 13 or line is not URU and \
                min(abs(s-n) for c, _, n in NODES if c is line) > 24:
            for t in (0, 1.6, -1.6, 3, -3):
                before = scene.counts['luminarias']
                lamp(line, s+t, v)
                if scene.counts['luminarias'] > before:
                    break
        s += step


def put(line, x, v, item, r=.6, turn=0, **options):
    """Set one piece of furniture at an easting and offset, unless the place is taken."""
    (px, pz), a = place(line, station(line, x) if line is not URU else x, v)
    if not taken.take(px, pz, r):
        scene.counts['omitidos'] += 1
        return
    a = [a, (-a[1], a[0]), (-a[0], -a[1]), (a[1], -a[0])][turn]
    item(muebles, px, pz, level(px, pz)+.005, a, **options)


def totem(part, x, z, h, a):
    """Advertising stand with two blank blue panels."""
    frame = ('Metal', '2b2d30')
    part.bar(frame, (x, z), a, .5, .16, h, h+.3)
    part.bar(frame, (x, z), a, 1.36, .18, h+.3, h+2.6)
    for k in (-1, 1):
        p = shift((x, z), a, 0, k*.102)
        ring = [(*shift(p, a, i*.58), y) for i, y in ((-1, h+.42), (1, h+.42), (1, h+2.48), (-1, h+2.48))]
        part.face(('Metal', '3a73ad'), *(ring if k > 0 else ring[::-1]))


put(C48, -609.8, -6.4, totem, turn=1)
put(C49, -625.8, 6.6, totem, turn=1)
for line, x, v, color in ((C48, -613.1, 5.2, 'red'), (C48, -615.1, 5.1, 'sage'), (C49, -620.6, -4.4, 'red'), (C49, -622.3, -4.5, 'sage'),
                          (C49, -590.3, -3.6, 'sage'), (C47, -551.6, 4.6, 'sage'), (C48, -668, 4.4, 'grey')):
    put(line, x, v, kit.cabinet, .5, 2 if v*(-1 if line is C47 else 1) > 0 else 0, color=color)
put(C47, -549.4, 5, kit.transformer, .8)
for line, x, v in ((C48, -604.4, 4.5), (C48, -604.4, 5.6), (C48, -573.1, 4.7), (C49, -574.5, -4.4), (C49, -603.5, 7.6), (C49, -638, 5.6),
                   (C47, -616, 4.4), (C48, -540, 4.6)):
    put(line, x, v, kit.bin, .35)
put(C49, -547.2, -4.7, kit.concrete_bench, .9, style='wedge')
put(C49, -616.2, 7.4, kit.concrete_bench, .9, style='wedge')
put(C49, -550.9, -5.3, lambda part, x, z, h, a: kit.umbrella(part, x, z, h, 'b7bbbd', 1.7, True, a), .5)
for x in (-619.6, -625.4):
    put(C49, x, -8.3, lambda part, x, z, h, a: kit.umbrella(part, x, z, h, 'ecebe6', 1.5, False, a), .5)
for line, x, v, turn in ((C49, -596.2, -3.2, 2), (C48, -574.5, 3.2, 0), (C47, -556, 3.3, 2), (C49, -563, -3.1, 2), (C48, -633, 3.1, 0)):
    put(line, x, v, lambda part, x, z, h, a: kit.sign_post(part, x, z, h, a, 'dcdcd6', 'square', 2.7), .25, turn)
for i in range(4):
    put(C47, -629-i*.95, -5.9, kit.hoop_rack, .35, 1)
    put(C48, -545-i*.95, 4.4, kit.hoop_rack, .35, 1)
# Café terraces on the west side between Calles 47 and 48 and on the square.
for s, v in ((-62, -8), (-58.5, -9.6), (-55, -8), (-51, -9.8), (-47, -8.2), (-40, -9), (-36, -8), (-31.5, -9.5), (-27, -8.4), (32, 9), (37, 8.4), (-20, 8.4), (-25, 9.4)):
    put(URU, u48+s, v, lambda part, x, z, h, a: kit.cafe_table(part, x, z, h, a, rng.choice((2, 4)), rng.choice(('8f9396', '5f6b72', '7d95a6'))), 1.15)
    if rng.random() < .6:
        (px, pz), a = place(URU, u48+s, v)
        kit.umbrella(muebles, px, pz, level(px, pz), rng.choice(('e8e4da', '3c3f43', 'c9b48c')), 1.4, rng.random() < .75, a)
for line, x, v in ((C48, -556, 9), (C48, -549, 11), (URU, u48-28, 8.2)):
    put(line, x, v, kit.concrete_bench, .9, style='slab')
for x, v in [(-581-i*2.6, 3.9) for i in range(11)]:
    (px, pz), a = place(C47, station(C47, x), v)
    kit.cone(muebles, px, pz, level(px, pz)+.005, a)
for x, z in ((-569.3, -840.9), (-568.6, -841)):           # pair in front of the restaurant
    kit.cone(muebles, x, z, level(x, z)+.005, (1, 0))
for x, v in ((-584, 2.5), (-588.5, 2.2)):
    (px, pz), a = place(C49, station(C49, x), v)
    kit.cone(muebles, px, pz, calzada(px, pz)+.005, a)
for line, x, v in ((C48, -598.5, 7), (C49, -587, -5.7), (C49, -660, -5), (C48, -640, 6.4), (C47, -598, 5.9), (C49, -606, 6.4)):
    (px, pz), a = place(line, station(line, x), v)
    square = Polygon([shift((px, pz), a, i*.5, j*.42) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    if walk.contains(square) and not any(h.intersects(square) for h in holes):
        scene.sheet(muebles, EDGE, square, level, line, offset=.013)
        kit.manhole(muebles, px, pz, level(px, pz)+.026, a)

# Crossing bars and arrows ------------------------------------------------------------------------
for line, s, v in crossings:
    p, a = place(line, s, v)
    if road.contains(Point(p)):
        scene.zebra(paint, p, (-a[1], a[0]), 4.3, CROSS[1]-CROSS[0], WHITE, .46, .5)
for c in CALLES:
    for s in range(26, int(c.length)-15, 41):
        if min(abs(s-n) for d, _, n in NODES if d is c) > 20:
            p, a = place(c, s, (NEAR+DRAIN)/2*SIDE[c])
            arrow(scene, paint, p, a, WHITE, 1.9)

floor(patios, LAWN, solar, acera, C47)
flora.tufts(scene, macizos, solar.buffer(-.4), acera, .22)
plant(flora.broad_tree, -558.6, -760.5, height=9.4, spread=3.6)
plant(flora.palm, -560.2, -753.4, height=5.2, reach=2.4)
for x, z, size in ((-543.6, -766.5, 2.1), (-542.7, -763.6, 1.7), (-544.6, -769.4, 2.4), (-541.8, -760.2, 1.4)):
    flora.shrub(scene, macizos, x, z, acera(x, z), size)

# Corrections read from photos after the first review. All draws above stay, then what stood in the changed places goes.
bola = flowering.pop()[:2]
borrado = merge(cambio, merge(*vacios).buffer(.3), Point(bola).buffer(2.6))
macizos.faces = [f for f in macizos.faces if not borrado.contains(Point(f[1][0][:2]))]
for kind, at, *parts in copas:
    if borrado.contains(Point(at)):
        scene.counts[kind] -= 1
        for part in parts:
            part.faces.clear()
scene.rng = Random(57)
flora.tufts(scene, macizos, merge(prado, suelos['roca'], suelos['cesped420'], suelos['cesped943']).buffer(-.15), acera, .6)


def en(line, s, v):
    return place(line, s, v)[0]


# Square at Calle 48: slender tree with yellow flowers, dark leaning tree, strap leaves and shrubs in framed pits.
x, z = en(C48, 209.6, 5.05)
plant(flora.feathery_tree, x, z, height=5.4, spread=1.75)
copa = copas[-1][2]
for i in range(150):
    a, t = scene.rng.uniform(0, 2*pi), scene.rng.random()
    w = 1.75*(1-.75*t)*scene.rng.uniform(.55, 1.05)
    c = (x+w*cos(a), z+w*sin(a), level(x, z)+3.3+2.2*t)
    flora.card(copa, ('Foliage', scene.rng.choice(('e8b81e', 'f2c92e', 'dca018')), 'leaf'), scene.rng, c, flora.heading(a, scene.rng.uniform(.1, 1.1)), scene.rng.uniform(.2, .4))
for du, dv in ((-.55, .3), (.35, .45), (.6, -.3)):
    q = en(C48, 209.55+du, 4.95+dv)
    flora.spider(scene, macizos, *q, level(*q)-.03, .85)
q = en(C48, 211.6, 5.9)
flora.shrub(scene, macizos, *q, level(*q), .6)
plant(flora.broad_tree, *en(C48, 214.6, 5.1), height=6.2, spread=2.5)
for i in range(11):
    q = en(C48, 205.5+scene.rng.uniform(-.9, .9), 5.5+scene.rng.uniform(-.9, .9))
    if i % 3:
        flora.spider(scene, macizos, *q, level(*q)-.03, scene.rng.uniform(.75, 1.05))
    else:
        flora.heliconia(scene, macizos, *q, level(*q)-.03, scene.rng.uniform(.9, 1.2))
plant(flora.feathery_tree, *en(C48, 205.1, 6), height=6, spread=2)
for du, dv in ((-.5, -.3), (.45, -.25), (0, .4)):
    q = en(C48, 217.8+du, 5.4+dv)
    flora.shrub(scene, macizos, *q, level(*q)-.05, 1.15)
plant(flora.feathery_tree, *en(C48, 209.9, 14.4), height=4.6, spread=1.7)
for k in (207.85, 209.55, 211.25, 212.9):
    (x, z), a = place(C48, k, 2.75)
    bollard(x, z, a)
floor(patios, STONE, cut(C48, 8.24, 8.36, 199, 226).intersection(plate), acera, C48, offset=.014)
# White house on Calle 49: the tall tree stands behind the fence. Boulder and dark service box on the sidewalk.
plant(flora.feathery_tree, -641.5, -924.4, height=13.5, spread=4.3)
x, z = en(C49, 237.5, 5.75)
for (dx, dz), w, h in (((0, 0), .5, .85), ((-.5, .2), .3, .3), ((.55, .1), .28, .24)):
    macizos.post(('Concrete', '8a6f52'), (x+dx, z+dz), (x+dx*.9+.08, z+dz*.9), level(x, z)-.06, level(x, z)+h, w, w*.62, 7, True)
(x, z), a = place(C49, 234.9, 6.4)
muebles.bar(('Concrete', '4a4d4c'), (x, z), a, 2.3, .85, level(x, z)-.02, level(x, z)+1.62)
muebles.bar(('Concrete', '77797a'), (x, z), a, 2.44, .99, level(x, z)+1.62, level(x, z)+1.74)
# Wheel stops of the paved court before the yellow apartments.
for k in (290.7, 293.3, 300.7, 303.3):
    (x, z), a = place(C49, k, 15.7)
    muebles.bar(('Concrete', 'cf7b35'), (x, z), a, 1.6, .16, level(x, z)-.02, level(x, z)+.12)
scene.rng = rng

# Back row before the glass bank: three old trees whose crowns run together over the whole front.
# They come last and draw their own numbers, so that the reviewed planting stays as it was.
scene.rng = Random(48)
for x, z, tall, wide in ((-394.3, -859.6, 11, 5), (-383.5, -861, 11.6, 5.3), (-374.6, -862.9, 11, 4.9)):
    plant(flora.broad_tree, x, z, height=tall, spread=wide)
    number += 1
    near = scene.part('Arbolado', f'Near Copa {number:03}')
    flora.feathery_tree(scene, near, near, x+.06, z-.04, acera(x, z)-.04, height=tall-.6, spread=wide*1.05)
scene.rng = rng

# The corners of Calles 47, 48 and 49 on Avenida Federico Boyd belong to the scene federicoboyd. The floor ends on a straight line there.
# It is cut last, on the finished faces, so that nothing else changes.
CORNERS = merge(*[Polygon(ring) for ring in (
    [(-739.75, -684), (-745.78, -711.96), (-738.75, -713.47), (-732.72, -685.52)],
    [(-761.13, -783.12), (-764.86, -799.96), (-757.81, -801.42), (-754.08, -784.59)],
    [(-781.87, -874.78), (-786.35, -894.92), (-779.31, -896.46), (-774.85, -876.37)])])
prepare(CORNERS)


def cut(color, face, uv):
    """The pieces of a flat face outside the corners. Kerb faces are cut along their own length."""
    if not CORNERS.intersects(LineString([p[:2] for p in face])):
        return [(color, face, uv)]
    (x0, z0, _), ends = face[0], max(((p, q) for p in face for q in face), key=lambda e: abs(e[0][0]-e[1][0])+abs(e[0][1]-e[1][1]))
    upright = Polygon([p[:2] for p in face]).area < 1e-5
    size = ((ends[1][0]-ends[0][0])**2+(ends[1][1]-ends[0][1])**2)**.5
    ax, az = (ends[1][0]-ends[0][0])/size, (ends[1][1]-ends[0][1])/size
    if upright:
        flat = [((x-x0)*ax+(z-z0)*az, h) for x, z, h in face]
        gone = LineString([p[:2] for p in ends]).intersection(CORNERS)
        kept = Polygon(flat)
        for g in get_parts(gone):
            if g.length > 1e-4:
                along = [(x-x0)*ax+(z-z0)*az for x, z in g.coords]
                kept = kept.difference(Polygon([(min(along), -99), (max(along), -99), (max(along), 999), (min(along), 999)]))
    else:
        flat = [p[:2] for p in face]
        kept = Polygon(flat).difference(CORNERS)
    # Heights and joints follow from three corners of the flat face.
    p, q, r = flat[:3]
    k = (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])

    def mix(x, y, values):
        s, t = ((x-p[0])*(r[1]-p[1])-(y-p[1])*(r[0]-p[0]))/k, ((q[0]-p[0])*(y-p[1])-(q[1]-p[1])*(x-p[0]))/k
        return tuple(a+(b-a)*s+(c-a)*t for a, b, c in zip(*values[:3]))

    out = []
    for piece in polygons(kept):
        for tri in get_parts(constrained_delaunay_triangles(piece)):
            a, b, c = tri.exterior.coords[:3]
            turn = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if abs(turn) > 4e-4:
                ring = (a, b, c) if turn*k > 0 else (a, c, b)
                out.append((color, tuple(mix(*w, face) for w in ring), [mix(*w, uv) for w in ring] if uv else None))
    return out


for part in scene.parts:
    if part.collection == 'Suelo':
        part.faces = [piece for face in part.faces for piece in cut(*face)]

# The kit keeps the lightest middle part out of the far silhouette. That must not be a tall lamp, so a piece of the lowest one is its own part.
low = min((p for p in scene.parts if p.name.startswith('Mid Luminaria')), key=lambda p: max(q[2] for f in p.faces for q in f[1]))
scene.part('Mobiliario', 'Mid Pie de luminaria').faces, low.faces = low.faces[:4], low.faces[4:]

if __name__ == '__main__':
    scene.build('Calle Uruguay between Avenida Balboa and Avenida Nicanor de Obarrio with Calles 47, 48 and 49 Este. '
                'Surfaces follow mapped centre lines. Widths, finishes, planting and furniture are estimates.',
                165000, 9000, 12)
