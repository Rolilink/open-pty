# SPDX-License-Identifier: GPL-3.0-or-later
"""El Cangrejo · Parque Andrés Bello. Esplanade, lawns, courts, trees and furniture.

The park outline, footways, courts, fountain, skate and dog areas, benches,
bins, picnic tables, playground nodes, perimeter walls and 26 trees are mapped
(OpenStreetMap). Lawn edges near the avenue, low walls, pale paving inlays,
canopies, clipped shrubs, poles and the memorial are placed by eye from open
street photos taken in January 2024, all from the avenue. Every height, width,
colour and species is an estimate. Court markings, hoops, goals, fences, play
equipment, the other trees and everything north of the courts are estimated.
Seasonal decorations, signs and brands are left out.
"""
from math import cos, dist, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, box, prepare  # noqa: E402
from shapely.affinity import rotate, scale  # noqa: E402
from shapely.ops import nearest_points, substring  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import Frame, Scene, axis, lines, polygons, shift, smooth  # noqa: E402
from street_section import Clear, Row, merge, strip  # noqa: E402

scene = Scene(__file__, 814)
rng = scene.rng
WAY = {k: LineString(v['points']) for k, v in scene.data.items() if len(v['points']) > 1}


def nodes(key, value):
    return [v['points'][0] for v in scene.data.values()
            if len(v['points']) == 1 and v['tags'].get(key) == value]


def area_of(ref):
    return Polygon(WAY[ref].coords)


# Daylight colours
TANS = [('Ground', c, 'slab') for c in ('b8ab93', 'afa28b', 'c0b39b', 'a79b86')]
PALE, SEAM = ('Ground', 'd9d0bb', 'plain'), ('Ground', '83786a', 'plain')
STAIN = ('Ground', '968a75', 'slab')
PATH, PATH2 = ('Ground', 'aaa08d', 'broom'), ('Ground', '9f9684', 'broom')
LAWN, SUNNY, DRY = ('Ground', '6f8f38', 'grass'), ('Ground', '7c9a3f', 'grass'), ('Ground', '8d8b49', 'grass')
SOIL, RUBBLE = ('Ground', '917656', 'soil'), ('Ground', '8d6f4f', 'soil')
WALL, WALLTOP, GRIME = ('Ground', 'c9bca3', 'plain'), ('Ground', 'd6cbb4', 'plain'), ('Ground', '978b77', 'plain')
WHITE, WORN = ('Ground', 'dcd9cf', 'plain'), ('Ground', 'a59d8e', 'plain')
TERRACE, SALMON = ('Ground', '8d5347', 'broom'), ('Ground', 'c07a64', 'plain')
RUBBER = ('Ground', 'a3523f', 'asphalt')
GRATE = ('Ground', '77736b', 'grate')
COURT, KEY, RIM = ('Ground', '86a0b1', 'plain'), ('Ground', '55788f', 'plain'), ('Ground', 'ad624b', 'plain')
TURF, LINE = ('Ground', '4d8840', 'grass'), ('Ground', 'e8e8e0', 'plain')
STEEL, CHALK = ('Metal', '83888a'), ('Metal', 'e6e7e3')

# Areas ------------------------------------------------------------------------
# The avenue scene owns its sidewalk, which ends 8.6 m from the lane line.
AVENUE = WAY['w179823482']
outline = area_of('w73814953')
park = outline.difference(strip(AVENUE, -3, 8.6)).difference(scene.buildings.buffer(.02))
park = max(polygons(park), key=lambda g: g.area)
HALF = dict(w1136063109=2.3, w1136063110=1.8, w1136063111=1.5, w1136063112=2.1, w1136063114=1.9,
            w1136063115=2.3, w1136063117=1.5, w1136063118=1.5, w1221764301=2, w588479087=1.2)
ways = {k: WAY[k] for k in HALF}


def curve(points, rounds=3):
    """Closed corner-cut outline, as the cast walls turn."""
    for _ in range(rounds):
        points = [q for a, b in zip(points, points[1:]+points[:1]) for q in
                  ((a[0]*.75+b[0]*.25, a[1]*.75+b[1]*.25), (a[0]*.25+b[0]*.75, a[1]*.25+b[1]*.75))]
    return Polygon(points).buffer(0)


def rounded(shape, r):
    return shape.buffer(-r, quad_segs=5).buffer(2*r, quad_segs=5).buffer(-r, quad_segs=5)


basket, soccer, skate = (area_of(k) for k in ('w974098656', 'w974098657', 'w588479997'))
dogs = area_of('w1221764299').intersection(park).buffer(-.25)
apron = basket.buffer(1.5, join_style='mitre')
pitch = soccer.buffer(.45, join_style='mitre')
terrace = rounded(Polygon([(-641.6, -2143.2), (-638, -2141.9), (-628.2, -2141.9), (-628.2, -2150.5), (-637.7, -2150.5),
                           (-637.9, -2153)]), .5).intersection(park)
play1 = Polygon([(-637.7, -2150.5), (-628, -2150.5), (-626, -2167.5), (-637.7, -2167.5)]).intersection(park.buffer(-.4))
play2 = rounded(Polygon([(-635.5, -2176.2), (-625, -2176.2), (-622.5, -2191), (-634.4, -2191)]), 1).intersection(park.buffer(-.4))
fitness = rounded(Polygon([(-633.2, -2199.5), (-623, -2199.5), (-622, -2209.5), (-633, -2209.5)]), 1).intersection(park.buffer(-.4))
zones = merge(apron, pitch, skate, terrace, play1, play2, fitness)

# Lawns beside the avenue, traced from rectified street photos.
west_wall = [(-735, -2129.8), (-729, -2130.2), (-722.5, -2130.5), (-718.2, -2133.1), (-713, -2136), (-709, -2140.5),
             (-705.3, -2146), (-704.1, -2152), (-704.1, -2160.5), (-696.9, -2172), (-740, -2172)]
west_lawn = Polygon(west_wall).buffer(-2, quad_segs=6).buffer(2, quad_segs=6).intersection(park)
mid_lawn = curve([(-700.9, -2136.6), (-701.1, -2131.5), (-695.5, -2127), (-688.5, -2124.6), (-684.9, -2126.8),
                  (-684.6, -2135), (-685.2, -2143), (-692, -2140.2)])
east_lawn = curve([(-675.6, -2145), (-673.6, -2137), (-674.3, -2129.6), (-671.4, -2124.2), (-667.3, -2122.2)], 2)
east_lawn = merge(east_lawn, Polygon([(-667.2, -2122.1), (-661.7, -2131.1), (-656.6, -2137.2), (-657.1, -2147.6),
                                      (-668.5, -2147.6), (-675, -2144.6), (-673.6, -2137), (-673.6, -2130), (-671, -2125)]))
east_lawn = east_lawn.buffer(.5).buffer(-1, quad_segs=5).buffer(.5, quad_segs=5)
front = box(-740, -2146, -600, -2100).difference(box(-661, -2146, -600, -2143))

paved = merge(*[line.buffer(HALF[k], join_style='round', quad_segs=4) for k, line in ways.items()],
              front, box(-698, -2153.4, -683, -2144), scene.buildings.intersection(outline).buffer(1.2, join_style='mitre'),
              skate.buffer(1), box(-641, -2168, -636, -2141))
paved = paved.difference(Point(-652.1, -2156.7).buffer(1.9))      # a mapped trunk beside the baths
rest = park.difference(merge(paved, zones.buffer(.15), west_lawn.buffer(.3)))
rest = merge(*[g for g in polygons(rounded(rest, .8).intersection(rest)) if g.area > 9])
lawns = [(west_lawn, 'muro', lambda x, z: .1+.44*(1-smooth((-z-2136)/26))),
         (mid_lawn, 'muro', lambda x, z: .11+.4*(1-smooth((-z-2129)/15))),
         (east_lawn, 'bordillo', lambda x, z: .07)]
# The west lawn runs on behind its wall without a break.
lawns += [(g.difference(west_lawn), 'bordillo', lambda x, z: .07) for g in polygons(rest)]
green = merge(*[g for g, _, _ in lawns])
floor = park.difference(green).difference(zones)
for shape, _, _ in lawns:
    prepare(shape)
prepare(green)


def level(x, z):
    """Finished height, with the rise of each lawn above the paving."""
    p = Point(x, z)
    for shape, _, rise in lawns:
        if shape.contains(p):
            return scene.walk_y(x, z)+rise(x, z)
    return scene.walk_y(x, z)


# Trees: mapped places with the habit read from photos --------------------------------
HABIT = [(-716.3, -2131.8, 'street', 5.6, 2.6), (-692.5, -2135.3, 'giant', 18, 8.4), (-668, -2141.5, 'airy', 18, 8),
         (-652.1, -2156.7, 'giant', 14.5, 5.8), (-644.6, -2173.2, 'broad', 9, 4.2), (-714.5, -2139.1, 'giant', 16, 7),
         (-712.3, -2147.2, 'broad', 9.5, 4.6), (-710.5, -2159, 'broad', 10.5, 5), (-689.4, -2127.4, 'sparse', 5.2, 2.5),
         (-659.2, -2119.4, 'broad', 8.6, 4.2), (-653.5, -2117.8, 'broad', 9.2, 4.3), (-665.5, -2132.4, 'drum', 2.9, 1.95),
         (-668.9, -2123.8, 'ball', 3.6, 1.15), (-699.1, -2180.8, 'broad', 10, 4.8), (-689.3, -2196.6, 'giant', 14, 6.4),
         (-649.6, -2260.6, 'giant', 14.5, 6.6), (-634.7, -2230.1, 'feathery', 8.5, 4.6)]
trees = []
for x, z in nodes('natural', 'tree'):
    habit = next((h[2:] for h in HABIT if dist(h[:2], (x, z)) < .5), None)
    trees.append((x, z, *(habit or (('broad', rng.uniform(8, 11), rng.uniform(3.8, 4.9)) if rng.random() < .65
                                    else ('feathery', rng.uniform(7, 9.5), rng.uniform(3.8, 4.8))))))
    HABIT = [h for h in HABIT if h[2:] != habit or dist(h[:2], (x, z)) > .5]
assert not HABIT, HABIT
# Seen in photos but not mapped.
trees += [(-674.9, -2133.4, 'young', 4.6, 1.9), (-671.2, -2139.4, 'round', 5.4, 2.5), (-697.6, -2131.2, 'feathery', 7, 3.6),
          (-688.2, -2137.6, 'feathery', 7.5, 3.8), (-722.4, -2140.8, 'broad', 12, 5.2), (-659.6, -2123.3, 'young', 3.4, 1.3),
          (-661.6, -2143.6, 'young', 6.4, 2.6), (-636.9, -2148.9, 'airy', 13, 6), (-688.9, -2143.7, 'young', 5, 2),
          (-675.2, -2156.8, 'feathery', 9, 4.4), (-666.3, -2169, 'broad', 9.5, 4.3), (-661.2, -2155.8, 'airy', 15, 6.4),
          (-657.9, -2166.3, 'feathery', 9.5, 4.6), (-704.6, -2168.6, 'giant', 14, 6), (-699.2, -2173.9, 'feathery', 8.5, 4.2), (-661, -2191.5, 'broad', 9, 4.3),
          (-629.6, -2171.9, 'broad', 10, 4.6), (-628, -2194.9, 'broad', 8.5, 4), (-646.4, -2217.4, 'giant', 13.5, 5.8),
          (-641.8, -2240, 'broad', 9.5, 4.6), (-638.2, -2259.5, 'feathery', 9, 4.6),
          (-651.2, -2148.4, 'feathery', 7, 3.4), (-679.6, -2192.6, 'broad', 8.5, 4.2),
          (-640.8, -2191.5, 'giant', 13, 5.6), (-655, -2250, 'broad', 10, 4.8)]


def beside(line, offset, step, start=0, **options):
    """Places along an offset line, also where a loop splits the offset."""
    curve = line.offset_curve(offset)
    for piece in getattr(curve, 'geoms', [curve]):
        if piece.length > 2*step:
            yield from Row(scene, piece, 0).places(step, start, **options)


space = Clear(floor.buffer(.9), zones.buffer(1.6), scene.buildings.buffer(2.2))
for x, z, kind, height, spread in trees:
    space.add(x, z, spread*.45 if kind not in ('drum', 'ball') else 1)
sides = [(WAY['w1347899658'], 3.3, 8.5), (WAY['w1347899659'], 3.1, 9), (ways['w1136063109'], -5.2, 12),
         (ways['w1136063111'], 4.2, 11.5), (ways['w1136063114'], 4.4, 12)]
for line, offset, step in sides:
    for sign in (1, -1):
        for x, z, a in beside(line, offset*sign, step, 3, clear=space, radius=2, jitter=2, chance=.85):
            if green.contains(Point(x, z)) and z < -2140:
                trees.append((x, z, *(('broad', rng.uniform(7.5, 11), rng.uniform(3.6, 4.8)) if rng.random() < .6 else
                                      ('feathery', rng.uniform(6.5, 9), rng.uniform(3.4, 4.6)))))
                space.add(x, z, 2.6)


# Surfaces -----------------------------------------------------------------------
def blob(x, z, r, rough=.3, sides=10):
    """Irregular soft-edged patch for worn ground."""
    turn = rng.uniform(0, tau)
    return curve([(x+r*q*cos(turn+tau*i/sides), z+r*q*sin(turn+tau*i/sides)) for i in range(sides)
                  for q in (rng.uniform(1-rough, 1+rough),)], 2)


ground = scene.part('Suelo', 'Near Explanada')
inlays = scene.part('Suelo', 'Near Rombos claros')
avenue = Frame(AVENUE)
esplanade = floor.intersection(front)
inner = floor.difference(front)
pits = [Point(x, z).buffer(r, 6) for x, z, r in ((-716.3, -2131.8, .8), (-674.9, -2133.4, .55), (-688.9, -2143.7, .6), (-636.9, -2148.9, 1.35))]
beds = [scale(Point(x, z).buffer(1, 6), u, v).intersection(park.buffer(-.1)) for x, z, u, v in
        ((-659.17, -2119.9, 1.5, .8), (-653.5, -2118.1, 1.4, .75), (-659.6, -2123.3, 1.15, .95))]
pool = area_of('w1309190789')
holes = merge(*pits, *beds, pool)

# Pale inlays: pointed slabs along the esplanade, and bars across the walks.
rhombi = []


def rhombus(p, a, length, width, skew=0):
    return Polygon([shift(p, a, *q) for q in ((-length/2, -skew), (0, -width/2), (length/2, skew), (0, width/2))])


open_floor = esplanade.difference(holes.buffer(.5)).buffer(-.35)
for v, step, start in ((11.6, 8.9, 2), (17.4, 9.7, 6), (23.5, 9.3, 1)):
    u = start
    while u < avenue.length:
        p, a = avenue.at(u, v)
        shape = rhombus(p, a, 5.4, 2.5, .45 if int(u) % 2 else -.45)
        if open_floor.contains(shape) and shape.disjoint(merge(*rhombi).buffer(.8)):
            rhombi.append(shape)
        u += .6 if not rhombi or rhombi[-1] is not shape else step
for ref, spots in (('w1136063115', (18, 27)), ('w1136063109', (17, 29, 41)), ('w1221764301', (26, 36))):
    f = Frame(ways[ref])
    for s in spots:
        p, a = f.at(s)
        bar = Polygon([shift(p, a, *q) for q in ((-2.6, -.3), (-2.1, .75), (2.6, .5), (2.1, -.55))])
        if floor.buffer(-.1).contains(bar) and bar.disjoint(merge(*rhombi, holes).buffer(.5)):
            rhombi.append(bar)
pale = merge(*rhombi)
seams = merge(*[g.difference(g.buffer(-.03, join_style='mitre')) for g in rhombi])
scene.sheet(inlays, PALE, pale.difference(seams), scene.walk_y, AVENUE)
scene.sheet(inlays, SEAM, seams, scene.walk_y, AVENUE)
scene.counts['rombos'] += len(rhombi)

# Channel drains at the foot of the low walls, where the lawns shed water.
gutter = merge(*[g.buffer(.52).difference(g.buffer(.3)) for g in (west_lawn, mid_lawn)]).intersection(box(-731, -2137, -686, -2124))
gutter = gutter.intersection(esplanade).difference(merge(holes.buffer(.2), pale.buffer(.05)))
scene.sheet(ground, GRATE, gutter, scene.walk_y, AVENUE)
plain = esplanade.difference(merge(holes, pale, gutter))
stains = merge(*[blob(*avenue.at(rng.uniform(20, 105)+u*0, rng.uniform(9.5, 26))[0], rng.uniform(.5, 1.5), .4)
                 for u in range(16)]).intersection(plain)
plain = plain.difference(stains)
scene.sheet(ground, STAIN, stains, scene.walk_y, AVENUE)
# One tone per poured panel, on the 4.5 x 3.4 m joints that the slab finish draws.
tones = {c: [] for c in TANS}
west, north, east, south = esplanade.bounds
for i in range(int(avenue.length/4.5)+1):
    for j in range(2, 13):
        p = avenue.at(min(avenue.length, 4.5*i+2.25), 3.4*j+1.7)[0]
        if west-5 < p[0] < east+5 and north-4 < p[1] < south+4:
            cell = Polygon([avenue.at(min(avenue.length, 4.5*i+u), 3.4*j+v)[0] for u, v in
                            ((.01, 0), (4.49, 0), (4.49, 3.4), (.01, 3.4))]).buffer(0)
            tones[rng.choices(TANS, (5, 4, 3, 2))[0]].append(cell)
left = plain
for color in TANS[1:]:
    piece = left.intersection(merge(*tones[color]))
    scene.sheet(ground, color, piece, scene.walk_y, AVENUE)
    left = left.difference(piece)
scene.sheet(ground, TANS[0], left, scene.walk_y, AVENUE)

walks = scene.part('Suelo', 'Near Senderos')
left = inner.difference(merge(pale, holes))
# Joints follow each straight of a walk, then the corners take the nearest one.
straights = [(LineString(pair), HALF[ref]+.05, i) for i, (ref, line) in enumerate(ways.items())
             for pair in zip(line.coords, line.coords[1:]) if dist(*pair) > 4]
for reach in (0, 4):
    for line, half, i in straights:
        piece = left.intersection(line.buffer(half+reach, cap_style='flat'))
        scene.sheet(walks, PATH if i % 3 else PATH2, piece, scene.walk_y, line)
        left = left.difference(piece)
scene.sheet(walks, PATH2, left, scene.walk_y, AVENUE)

# Lawns, worn ground and their walls or kerbs.
turf = scene.part('Suelo', 'Near Césped y tierra')
edges = scene.part('Suelo', 'Near Muros bajos y bordillos')
bare, tired = [], []
for x, z, kind, height, spread in trees:
    if kind in ('drum', 'ball', 'young') or not green.contains(Point(x, z)):
        continue
    r = (2.3 if kind in ('giant', 'airy') else 1.15)*rng.uniform(.8, 1.25)
    bare.append(blob(x, z, r))
    tired.append(blob(x, z, r*rng.uniform(1.45, 1.9), .34))
for x, z in nodes('amenity', 'bench')+nodes('leisure', 'picnic_table'):
    bare.append(blob(x, z, rng.uniform(.95, 1.3), .2))
for shape, _, _ in lawns:
    ring = shape.buffer(-.3).boundary
    for part_ in getattr(ring, 'geoms', [ring]):
        s = rng.uniform(1, 8)
        while s < part_.length-6:
            n = rng.uniform(1.5, 5)
            (bare if rng.random() < .55 else tired).append(substring(part_, s, s+n).buffer(rng.uniform(.14, .42), quad_segs=2))
            s += n+rng.uniform(5, 15)
# Short cuts that feet have drawn across the corners.
for a, b in (((-675.5, -2146.5), (-668.5, -2143.5)), ((-656.3, -2152), (-647, -2155)), ((-664, -2183), (-661, -2176)),
             ((-700, -2165), (-693, -2172)), ((-648, -2249), (-637, -2240))):
    tired.append(LineString([a, b]).buffer(.45))
dog_soil = merge(*[blob(rng.uniform(-643, -625), rng.uniform(-2294, -2279), rng.uniform(1, 2.6)) for _ in range(9)])
bare, tired = merge(*bare, dog_soil.intersection(dogs)), merge(*tired)
bright = merge(*[blob(rng.uniform(-728, -618), rng.uniform(-2290, -2124), rng.uniform(2.5, 5.5), .35) for _ in range(75)])
foot = merge(floor, zones).buffer(.25)
for shape, kind, rise in lawns:
    def surface(x, z, rise=rise):
        return scene.walk_y(x, z)+rise(x, z)
    thick, cap = (.28, .06) if kind == 'muro' else (.16, .09)
    edge = merge(*lines(shape.boundary.intersection(foot)))
    ring = shape.difference(shape.buffer(-thick, join_style='mitre')).intersection(edge.buffer(thick*1.5))
    field = shape.difference(ring)
    for color, g in ((SOIL, field.intersection(bare)), (DRY, field.intersection(tired).difference(bare)),
                     (SUNNY, field.intersection(bright).difference(merge(bare, tired))),
                     (LAWN, field.difference(merge(bare, tired, bright)))):
        scene.sheet(turf, color, g, surface)

    def top(x, z, rise=rise, cap=cap):
        return scene.walk_y(x, z)+rise(x, z)+cap

    def low(x, z):
        return scene.walk_y(x, z)-.03
    # Cast in lengths, with dark joints on walls and worn paint on kerbs.
    marks, old = [], []
    for run in lines(edge):
        s, n = .4, 2.4 if kind == 'muro' else 1.2
        while s < run.length:
            marks.append(substring(run, s, min(run.length, s+.022)).buffer(thick*1.3, cap_style='flat'))
            if kind != 'muro' and rng.random() < .34:
                old.append(substring(run, s, min(run.length, s+n)).buffer(thick*1.3, cap_style='flat'))
            s += n
    marks, old = merge(*marks), merge(*old)
    face, lid = (WALL, WALLTOP) if kind == 'muro' else (WHITE, WHITE)
    for color, a, b in ((lid, ring.difference(merge(marks, old)), edge.difference(merge(marks, old))),
                        (WORN, ring.intersection(old).difference(marks), edge.intersection(old).difference(marks)),
                        (GRIME, ring.intersection(marks), edge.intersection(marks))):
        scene.sheet(edges, color, a, top)
        if kind == 'muro' and color == lid:
            # Splash line along the foot of the wall.
            scene.riser(edges, GRIME, b, low, lambda x, z: scene.walk_y(x, z)+.05)
            scene.riser(edges, face, b, lambda x, z: scene.walk_y(x, z)+.05, top)
        else:
            scene.riser(edges, color, b, low, top)
    scene.riser(edges, lid, ring.boundary.difference(shape.boundary.buffer(.02)), surface, top)

# Zones
courts = scene.part('Suelo', 'Near Canchas')


class Plan:
    """Places in a rotated rectangle: u along its first side, v across."""
    def __init__(self, shape):
        p, q, r, _ = list(shape.exterior.coords)[:4]
        self.a, self.size = axis(p, q), (dist(p, q), dist(q, r))
        self.centre = shape.centroid.coords[0]
        self.sign = 1 if (r[0]-q[0])*-self.a[1]+(r[1]-q[1])*self.a[0] > 0 else -1

    def at(self, u, v=0):
        return shift(self.centre, self.a, u, v)

    def line(self, *pts):
        return LineString([self.at(*p) for p in pts])

    def arc(self, u, v, r, start, stop, n=18):
        return self.line(*[(u+r*cos(start+(stop-start)*i/n), v+r*sin(start+(stop-start)*i/n)) for i in range(n+1)])

    def rect(self, u0, u1, v0, v1):
        return Polygon([self.at(*p) for p in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])


hoops = Plan(basket)
L, W = hoops.size[0]/2, hoops.size[1]/2
keys = merge(*[hoops.rect(*sorted((s*L, s*(L-5.8))), -2.45, 2.45) for s in (1, -1)],
             Polygon(hoops.arc(0, 0, 1.8, 0, tau).coords[:-1]))
marks = [hoops.rect(-L+.05, L-.05, -W+.05, W-.05).exterior, hoops.line((0, -W), (0, W)), hoops.arc(0, 0, 1.8, 0, tau)]
for s in (1, -1):
    turn = pi if s > 0 else 0
    marks += [hoops.line((s*L, -2.45), (s*(L-5.8), -2.45), (s*(L-5.8), 2.45), (s*L, 2.45)),
              hoops.arc(s*(L-5.8), 0, 1.8, turn-pi/2, turn+pi/2),
              hoops.arc(s*(L-1.58), 0, 6.75, turn-1.35, turn+1.35),
              *[hoops.line((s*L, v), (s*(L-1.58-6.75*cos(1.35)), v)) for v in (-6.586, 6.586)]]
marks = merge(*[g.buffer(.035, cap_style='flat') for g in marks]).intersection(basket)
scene.sheet(courts, RIM, apron.difference(basket), scene.walk_y)
scene.sheet(courts, KEY, keys.difference(marks), scene.walk_y)
scene.sheet(courts, COURT, basket.difference(merge(keys, marks)), scene.walk_y)
scene.sheet(courts, LINE, marks, scene.walk_y)

field = Plan(soccer)
L2, W2 = field.size[0]/2, field.size[1]/2
marks = [field.rect(-L2+.12, L2-.12, -W2+.12, W2-.12).exterior, field.line((0, -W2), (0, W2)), field.arc(0, 0, 2.6, 0, tau)]
for s in (1, -1):
    turn = pi if s > 0 else 0
    marks.append(field.arc(s*(L2-.1), 0, 5, turn-pi/2, turn+pi/2))
marks = merge(*[g.buffer(.045, cap_style='flat') for g in marks]).intersection(soccer)
bands = merge(*[field.rect(u, u+2.5, -W2, W2) for u in (-10, -5, 0, 5, 10)]).intersection(soccer)
scene.sheet(courts, WORN, pitch.difference(soccer), scene.walk_y)
scene.sheet(courts, TURF, soccer.difference(merge(marks, bands)), scene.walk_y)
scene.sheet(courts, ('Ground', '57944a', 'grass'), bands.difference(marks), scene.walk_y)
scene.sheet(courts, LINE, marks, scene.walk_y)
deck = Plan(skate)
scene.sheet(courts, PATH2, skate, scene.walk_y, deck.line((-9, 0), (9, 0)))

soft = scene.part('Suelo', 'Near Terraza y juegos')
bow = [LineString([(-641.5, -2146+d), (-636, -2147.6+d), (-628, -2145.6+d)]).buffer(.35) for d in (0, 1.6)]
scene.sheet(soft, SALMON, merge(*bow).intersection(terrace).difference(holes), scene.walk_y, AVENUE)
scene.sheet(soft, TERRACE, terrace.difference(merge(*bow, holes)), scene.walk_y, AVENUE)
discs = merge(*[Point(p).buffer(r, 6) for p, r in (((-632.2, -2154.5), 1.5), ((-634.6, -2160.8), 1.1), ((-630.4, -2163.4), 1.3),
                                                   ((-629.6, -2180), 1.4), ((-630.6, -2187), 1.2))])
for shape, color in ((play1, RUBBER), (play2, RUBBER), (fitness, ('Ground', '77786f', 'asphalt'))):
    lip = shape.difference(shape.buffer(-.14))
    scene.sheet(soft, WORN, lip, scene.walk_y)
    scene.sheet(soft, ('Ground', '5f8a8c', 'asphalt'), shape.intersection(discs).difference(lip), scene.walk_y)
    scene.sheet(soft, color, shape.difference(merge(discs, lip)), scene.walk_y)

pit_part = scene.part('Suelo', 'Near Alcorques')
for shape in pits+beds:
    lip = shape.difference(shape.buffer(-.09))
    scene.sheet(pit_part, WORN, lip, scene.walk_y, offset=.03)
    scene.sheet(pit_part, RUBBLE, shape.difference(lip), scene.walk_y, offset=-.03)
    for ring, a, b in ((shape.exterior, -.02, .03), (shape.buffer(-.09).exterior, -.03, .03)):
        scene.riser(pit_part, WORN, ring, lambda x, z: scene.walk_y(x, z)+a, lambda x, z: scene.walk_y(x, z)+b)

# Outer skirt and the plain underlay for the middle and far levels.
scene.riser(edges, GRIME, park.boundary, lambda x, z: scene.ground(x, z)-.15, level)
for name, size, drop in (('Mid Base', 10, -.07), ('Base lejana', 15, -.2)):
    under = scene.part('Suelo', name)
    for shape, kind, rise in lawns:
        # Inside the kerb, so the coarse outline never shows through its face.
        shape = shape.buffer(-.13 if kind == 'muro' else -.08).simplify(.05 if size == 10 else .1)
        scene.sheet(under, LAWN, shape, lambda x, z: scene.walk_y(x, z)+rise(x, z), offset=drop, size=size)
        if shape.area > 150 and kind == 'muro':
            scene.riser(under, WALL, shape.boundary.intersection(foot.buffer(.5)), lambda x, z: scene.walk_y(x, z)+drop-.06,
                        lambda x, z: scene.walk_y(x, z)+rise(x, z)+drop, 8)
    apart = green.intersection(floor.buffer(.16))
    for color, shape in ((TANS[0], esplanade.union(apart.intersection(front))), (PATH, merge(inner, skate, apart.difference(front))), (RIM, apron.difference(basket)), (COURT, basket),
                         (TURF, pitch), (RUBBER, merge(play1, play2)), (TERRACE, merge(terrace, fitness))):
        shape = shape.difference(pool.buffer(-.1)).simplify(.12 if size == 10 else .4)
        scene.sheet(under, color, shape, scene.walk_y, AVENUE, offset=drop, size=size)

# Perimeter ----------------------------------------------------------------------
posts = scene.part('Muros', 'Mid Muro perimetral')
lattice = scene.part('Muros', 'Near Pilares y celosía del muro')
BLOCK, POST, CAP = ('Concrete', 'b4aea2'), ('Concrete', 'c6c0b3'), ('Concrete', 'cfc9bc')


def wall(line, offset, pierced, height=2.05, bay=3.):
    """Garden wall on a plinth. pierced(s) bays carry open block lattice."""
    f = Frame(line.offset_curve(offset, join_style='mitre'))
    n = round(f.length/bay)
    for i in range(n):
        s, t = f.length*i/n, f.length*(i+1)/n
        (p, _), (q, _) = f.at(s), f.at(t)
        if not outline.buffer(.1).contains(Point(p)) or Point(p).distance(AVENUE) < 8.75:
            continue
        a, size, mid = axis(p, q), dist(p, q), ((p[0]+q[0])/2, (p[1]+q[1])/2)
        h = [scene.ground(*c)+.61 for c in (p, mid, q)]
        g = kit.Local(posts, *mid, h[1], a)
        kit.Local(lattice, *p, h[0], a).box(POST, -.13, .13, -.13, .13, -.8, height+.1)
        g.box(BLOCK, -size/2, size/2, -.09, .09, -.9, .5 if pierced(s) else height-.08)
        g.box(CAP, -size/2, size/2, -.12, .12, height-.08, height+.02, foot=True)
        if pierced(s):
            g, half = kit.Local(lattice, *mid, h[1], a), size/2-.13
            for k in range(1, 9):
                u = -half+2*half*k/9
                g.box(BLOCK, u-.035, u+.035, -.07, .07, .5, height-.08, top=False)
            for k in range(1, 5):
                w = .5+(height-.58)*k/5
                g.box(BLOCK, -half, half, -.055, .055, w-.035, w+.035, foot=True)
        scene.counts['tramos de muro'] += 1


WESTWALL = WAY['w1347899658']
# Map lines run north to south here, so the park side is found by testing.
for ref, pierced in (('w1347899658', lambda s: s > WESTWALL.length-62), ('w1347899659', lambda s: False)):
    line = WAY[ref]
    side = next(d for d in (.16, -.16) if outline.contains(Point(Frame(line).at(line.length/2, d)[0])))
    wall(line, side, pierced)


def fence(line, height, name, mesh=.3, color=STEEL, gates=(), bay=3.):
    """Slim posts, two rails and diagonal wire. gates are (from, to) distances."""
    frame, wires = scene.part('Canchas', 'Near Postes '+name), scene.part('Canchas', 'Near Malla '+name)
    start = 0
    for p, q in zip(line.coords, line.coords[1:]):
        size, a = dist(p, q), axis(p, q)
        runs, s = [], 0
        for g0, g1 in sorted(gates):
            if start <= g0 < start+size:
                runs.append((s, g0-start))
                s = min(size, g1-start)
        for s, t in runs+[(s, size)]:
            if t-s < .3:
                continue
            n = max(1, round((t-s)/bay))

            def h(u):
                return level(*shift(p, a, u))
            for i in range(n+1):
                u = s+(t-s)*i/n
                frame_at = shift(p, a, u)
                frame.post(color, frame_at, frame_at, h(u)-.05, h(u)+height, .035, .03, 5, False)
            for i in range(n):
                u, v = s+(t-s)*i/n, s+(t-s)*(i+1)/n
                for w in (.08, height-.05):
                    frame.tube(color, [(*shift(p, a, u), h(u)+w), (*shift(p, a, v), h(v)+w)], .022, 3)
            if mesh:
                k = -height
                while k < t-s:
                    # Each wire climbs at 45 degrees, clipped to its run.
                    for flip in (0, 1):
                        u0, u1 = max(0, k), min(t-s, k+height)
                        if u1-u0 > .05:
                            w0, w1 = u0-k, u1-k
                            pts = [(u0, w0), (u1, w1)] if not flip else [(t-s-u0, w0), (t-s-u1, w1)]
                            quad = [(s+u, w+d) for (u, w), d in zip((*pts, *pts[::-1]), (0, 0, .016, .016))]
                            wires.face(('Metal', '9aa09f'), *[(*shift(p, a, u), h(u)+w) for u, w in quad])
                    k += mesh
        start += size


ring = basket.buffer(1.35, join_style='mitre').exterior
fence(LineString(ring.coords), 3.1, 'baloncesto', gates=[(ring.project(Point(p))-1.1, ring.project(Point(p))+1.1) for p in
                                                       (hoops.at(L-3, W+1.35), hoops.at(-L+4, -W-1.35), hoops.at(-L+3, W+1.35))])
ring = soccer.buffer(.3, join_style='mitre').exterior
fence(LineString(ring.coords), 4, 'fútbol', .32, gates=[(ring.project(Point(field.at(3, v)))-.9, ring.project(Point(field.at(3, v)))+.9)
                                                       for v in (W2+.3,)])
edge = dogs.exterior
gate = edge.project(Point(-640.4, -2276))
fence(LineString(edge.coords), 1.15, 'perros', .22, gates=[(gate+1, gate+2.3)], bay=2.4)
north_fence = WAY['w1347899660'].offset_curve(-.2)
if not outline.contains(north_fence.interpolate(.5, normalized=True)):
    north_fence = WAY['w1347899660'].offset_curve(.2)
stop = north_fence.project(Point(-615.1, -2290.7))
fence(north_fence, 2.1, 'norte', .28, ('Metal', '4b5a50'), gates=[(stop-1.2, stop+1.2)])

# Court furniture
sport = scene.part('Canchas', 'Mid Aros y porterías')
netting = scene.part('Canchas', 'Near Redes')
RED, ORANGE = ('Metal', 'b23a30'), ('Metal', 'c46a45')
for s in (1, -1):
    x, z = hoops.at(s*(L+.65))
    a = (-s*hoops.a[0], -s*hoops.a[1])
    h = scene.walk_y(x, z)
    f = kit.Local(sport, x, z, h, a)
    f.lathe(CHALK, [(.1, 0), (.08, 3.2)], 6)
    f.box(CHALK, 0, 1.75, -.05, .05, 3.05, 3.17, foot=True)
    f.box(RED, 1.75, 1.82, -.9, .9, 2.9, 3.95, foot=True)
    f.panel(CHALK, '+u', 1.834, -.32, .32, 3.08, 3.14)
    f.panel(CHALK, '+u', 1.834, -.32, .32, 3.5, 3.56)
    for v in (-.29, .29):
        f.panel(CHALK, '+u', 1.834, v-.03, v+.03, 3.14, 3.5)
    c = [(2.19+.23*cos(tau*k/10), .23*sin(tau*k/10)) for k in range(11)]
    sport.tube(ORANGE, [f.p(u, v, 3.05) for u, v in c], .014, 3)
    for k in range(10):
        (u, v), (u1, v1) = c[k], c[(k+1) % 10]
        netting.face(CHALK, f.p(u, v, 3.04), f.p(u+.012, v+.012, 3.04), f.p(2.19+(u1-2.19)*.6, v1*.6, 2.62),
                     f.p(2.19+(u1-2.19)*.6-.012, v1*.6, 2.62))
    # Goals at the ends of the turf pitch.
    x, z = field.at(s*(L2-.3))
    g = kit.Local(sport, x, z, scene.walk_y(x, z), (s*field.a[0], s*field.a[1]))
    for v in (-1.6, 1.6):
        sport.tube(CHALK, [g.p(0, v, -.02), g.p(0, v, 2.05)], .045, 6)
        sport.tube(CHALK, [g.p(0, v, 2.02), g.p(.25, v, 2.0), g.p(.42, v, 0)], .025, 4)
    sport.tube(CHALK, [g.p(0, -1.64, 2.05), g.p(0, 1.64, 2.05)], .045, 6)
    for k in range(13):
        v = -1.5+.25*k
        netting.face(CHALK, g.p(.25, v, 2), g.p(.25, v+.014, 2), g.p(.42, v+.014, 0), g.p(.42, v, 0))
    for k in range(8):
        w = .24*k+.12
        u = .42-.17*w/2
        netting.face(CHALK, g.p(u, -1.6, w), g.p(u, 1.6, w), g.p(u, 1.6, w+.014), g.p(u, -1.6, w+.014))

# Low terracotta seat wall and posts on the avenue side of the court.
bench_wall = scene.part('Canchas', 'Mid Muro asiento de la cancha')
CLAY = ('Concrete', 'b0634a')
side = max((1, -1), key=lambda s: hoops.at(0, s*9)[1])
for u0, u1 in ((-L+5.4, -3.2), (-2.2, 4.2), (5.2, L-4.6)):
    n = max(1, round((u1-u0)/3))
    for i in range(n):
        u, v = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        x, z = hoops.at((u+v)/2, side*(W+1.9))
        kit.Local(bench_wall, x, z, level(x, z), hoops.a).box(CLAY, -(v-u)/2, (v-u)/2, -.2, .2, -.08, .46)
for i in range(13):
    x, z = hoops.at(-L+1.2+2.2*i, side*(W+2.4))
    if green.contains(Point(x, z)):
        bench_wall.post(ORANGE, (x, z), (x, z), level(x, z)-.05, level(x, z)+1.05, .06, .06, 6, False)

ramps = scene.part('Canchas', 'Mid Rampas de patineta')
CAST = ('Concrete', 'b3aca0')
for s in (1, -1):
    x, z = deck.at(s*(deck.size[0]/2-1.4))
    f = kit.Local(ramps, x, z, scene.walk_y(x, z), (s*deck.a[0], s*deck.a[1]))
    w = deck.size[1]/2-.7
    steps = [(-1.2+.34*k, .004+.95*(k/6)**2) for k in range(7)]
    f.prism(CAST, [(-1.2, -.03), (1.25, -.03), (1.25, .954), (.84, .954), *[(u, h) for u, h in reversed(steps[:-1])]], -w, w, along=False)
    f.box(STEEL, .8, .86, -w, w, .94, .985)
x, z = deck.at(0)
f = kit.Local(ramps, x, z, scene.walk_y(x, z), deck.a)
f.box(CAST, -1.5, 1.5, -2.6, -1.9, -.03, .42)
ramps.tube(STEEL, [f.p(-1.9, 1.6, 0), f.p(-1.9, 1.6, .45), f.p(1.9, 1.6, .45), f.p(1.9, 1.6, 0)], .03, 5)

# Trees and planting ---------------------------------------------------------------
LIMES = '5d8f22', '7aac2c', '95c23c', 'b2d552'
GREY_BARK = 'a08d76'
number = 0


def giant(scene, near, core, x, z, h, height=16, spread=7.5, tones=(*flora.BROAD[1:], '93ae50'), leaves=300):
    """Tall bare trunk on root flares, steep limbs and a high open crown."""
    k, turn, root = height/16, rng.uniform(0, tau), (x, z, h)
    bark = ('Foliage', flora.blend(GREY_BARK, '7d6c58', rng.uniform(0, .5)), 'bark')
    fork, lean = height*rng.uniform(.27, .33), flora.heading(turn, 0)
    top = flora.add(root, (lean, .25*k), (flora.UP, fork))
    flora.limb(core, bark, [flora.add(root, (flora.UP, -.15)), flora.add(root, (flora.UP, .5)),
                            flora.add(root, (lean, .08), (flora.UP, 1.5)), top], [.86*k, .6*k, .5*k, .47*k], 8)
    for i in range(5):
        a = turn+tau*i/5+rng.uniform(-.25, .25)
        flora.limb(near, bark, [flora.add(root, (flora.heading(a, 0), .3*k), (flora.UP, 1.15*k)),
                                flora.add(root, (flora.heading(a, 0), .8*k), (flora.UP, .28*k)),
                                flora.add(root, (flora.heading(a, 0), 1.5*k), (flora.UP, -.06))], [.17*k, .17*k, .06*k], 4)
    lobes = []
    for i in range(4):
        a = turn+tau*i/4+rng.uniform(-.3, .3)
        reach = spread*rng.uniform(.34, .46)
        elbow = flora.add(top, (flora.heading(a, 0), reach*.42), (flora.UP, height*.2))
        end = flora.add(root, (flora.heading(a, 0), reach), (flora.UP, height*rng.uniform(.7, .78)))
        flora.limb(core, bark, [flora.add(top, (flora.UP, -.5*k)), elbow, end], [.3*k, .2*k, .1*k], 5)
        lobes.append((flora.add(end, (flora.UP, height*.07)), spread*rng.uniform(.36, .46), height*rng.uniform(.09, .13)))
        for side in (-.55, .6):
            b = a+side+rng.uniform(-.15, .15)
            c = flora.add(root, (flora.heading(b, 0), spread*rng.uniform(.62, .78)), (flora.UP, height*rng.uniform(.62, .8)))
            flora.limb(near, bark, [elbow, flora.add(elbow, (flora.heading(b, .8), spread*.25)), c], [.11*k, .08*k, .03*k], 4)
            lobes.append((c, spread*rng.uniform(.26, .36), height*rng.uniform(.06, .09)))
    lobes.append((flora.add(root, (flora.UP, height*.9)), spread*.42, height*.1))
    full = leaves > 250
    for c, r, t in lobes[::3]+lobes[-1:]:
        flora.lobe(core, ('Foliage', tones[1], 'leaf'), rng, c, r*(.88 if full else .55), t*(.75 if full else .4), t*(.5 if full else .3), 6, ((0, 1),), .2)
    flora.crown(near, rng, lobes, tones, leaves, 1.3*(spread/7), .4, .6, .55)


def airy(scene, near, core, x, z, h, height=17, spread=8):
    """The same habit with a thin olive crown that shows its branches."""
    giant(scene, near, core, x, z, h, height, spread, ('5d6f31', '73823a', '8b9544', 'a5a655'), 190)


def young(scene, near, core, x, z, h, height=4.6, spread=1.9):
    """Light-green young tree on two or three thin stems."""
    root, turn, lobes = (x, z, h), rng.uniform(0, tau), []
    bark = ('Foliage', '9c8a70', 'bark')
    fork = flora.add(root, (flora.heading(turn, 0), .1), (flora.UP, height*.27))
    flora.limb(core, bark, [flora.add(root, (flora.UP, -.12)), fork], [.1, .075], 5)
    for i in range(3):
        a = turn+tau*i/3+rng.uniform(-.3, .3)
        c = flora.add(root, (flora.heading(a, 0), spread*rng.uniform(.35, .5)), (flora.UP, height*rng.uniform(.62, .74)))
        flora.limb(core, bark, [flora.add(fork, (flora.UP, -.04)), flora.add(fork, (flora.heading(a, 1.05), height*.2)), c],
                   [.055, .04, .02], 4)
        lobes.append((c, spread*.58, height*.16))
    lobes.append((flora.add(root, (flora.UP, height*.84)), spread*.55, height*.15))
    flora.lobe(core, ('Foliage', LIMES[1], 'leaf'), rng, flora.add(root, (flora.UP, height*.72)), spread*.55, height*.16, height*.09, 6)
    flora.crown(near, rng, lobes, LIMES, 95, spread*.46, .3, .6)


def drum(scene, near, core, x, z, h, height=2.5, spread=1.45):
    """Bush clipped to a flat-topped drum on dark twisted stems."""
    c = (x, z, h+height*.66)
    for i in range(5):
        a = tau*i/5+rng.uniform(-.3, .3)
        flora.limb(core, ('Foliage', '4f4335', 'bark'), [(x+.1*cos(a), z+.1*sin(a), h-.1), flora.add((x, z, h), (flora.heading(a, 0), .3), (flora.UP, .45)),
                                                        flora.add(c, (flora.heading(a, 0), spread*.6), (flora.UP, -.3))], [.11, .08, .05], 4)
    rise, drop = height*.34, height*.42
    flora.lobe(core, ('Foliage', flora.CLIPPED[1], 'leaf'), rng, c, spread, rise, drop, 14,
               ((-.85, .5), (-.35, .9), (.25, 1), (.75, .97), (.95, .8)), .025, 1.6)
    for i in range(150):
        a, t = i*flora.GOLDEN, (i+.5)/150
        if t < .38:
            r = spread*.92*(t/.38)**.5
            p, n = flora.add(c, (flora.heading(a, 0), r), (flora.UP, rise*.97)), flora.heading(a, 1.3)
        else:
            w = 1-(t-.38)/.62
            p, n = flora.add(c, (flora.heading(a, 0), spread*(1 if w > .35 else .72+.8*w)), (flora.UP, rise*.95-(rise+drop*.5)*(1-w))), flora.heading(a, .25)
        flora.card(near, ('Foliage', flora.pick(rng, flora.CLIPPED, .35+.6*(t < .38)+.2*rng.random()), 'leaf'), rng, p, n, rng.uniform(.5, .72))


def ball(scene, near, core, x, z, h, height=3.6, spread=1.15):
    """Clipped ball on one straight stem."""
    root, c = (x, z, h), (x, z, h+height-spread*.9)
    flora.limb(core, ('Foliage', '8a7a64', 'bark'), [flora.add(root, (flora.UP, -.1)), flora.add(root, (flora.UP, .9)), c], [.085, .065, .05], 6)
    flora.lobe(core, ('Foliage', flora.CLIPPED[1], 'leaf'), rng, c, spread*.94, spread*.86, spread*.72, 12,
               ((-.55, .8), (0, 1), (.5, .86), (.85, .52)), .025, 1.6)
    flora.crown(near, rng, [(c, spread, spread*.9)], flora.CLIPPED, 120, .52, .05, .22, .5)


def dark_round(scene, near, core, x, z, h, height=5.4, spread=2.5):
    flora.round_tree(scene, near, core, x, z, h, height, spread, clipped=False)


def street(scene, near, core, x, z, h, height=5.6, spread=2.6):
    flora.feathery_tree(scene, near, core, x, z, h, height, spread)


def sparse(scene, near, core, x, z, h, height=5.2, spread=2.5):
    """Nearly bare arching stems with a few yellow-green leaves."""
    root, bark = (x, z, h), ('Foliage', 'a3855c', 'bark')
    for i in range(6):
        a, lift = i*flora.GOLDEN, rng.uniform(.95, 1.3)
        path = [flora.add(root, (flora.UP, -.1))]
        for k in range(4):
            path.append(flora.add(path[-1], (flora.heading(a+rng.uniform(-.2, .2), lift), height*.29)))
            lift -= rng.uniform(.02, .3)
        flora.limb(core if i < 3 else near, bark, path, [.075, .06, .045, .03, 0], 4)
        for p in path[2:]:
            for _ in range(3):
                q = flora.add(p, (flora.heading(rng.uniform(0, tau), rng.uniform(-.6, .6)), rng.uniform(.1, .5)))
                flora.card(near, ('Foliage', rng.choice(('a7a53f', '8fa23a', 'b98f3c')), 'feather'), rng, q, flora.heading(rng.uniform(0, tau), 1), .8)


KINDS = dict(giant=giant, airy=airy, broad=flora.broad_tree, feathery=flora.feathery_tree, street=street, sparse=sparse, young=young,
             drum=drum, ball=ball, round=dark_round)
LEAVES = [('Foliage', c, 'plain') for c in ('a57638', '8a5c2f', 'c29b45', '75602f', '9a8a3a')]
litter = scene.part('Jardines', 'Near Hojarasca')
for x, z, kind, height, spread in trees:
    number += 1
    near = scene.part('Arbolado', f'Near Copa {number:03}')
    core = scene.part('Arbolado', f'{"Árbol grande" if kind in ("giant", "airy") else "Mid Tronco"} {number:03}')
    KINDS[kind](scene, near, core, x, z, level(x, z)-.03, height=height, spread=spread)
    scene.counts['árboles'] += 1
    for _ in range({'giant': 110, 'airy': 130, 'broad': 52, 'feathery': 40}.get(kind, 14)):
        a, r = rng.uniform(0, tau), spread*rng.uniform(.15, 1.15)
        u, v = x+r*cos(a), z+r*sin(a)
        if not park.contains(Point(u, v)) or pool.buffer(.3).contains(Point(u, v)):
            continue
        h, t, size = level(u, v)+.014, rng.uniform(0, tau), rng.uniform(.06, .11)
        d = cos(t), sin(t)
        litter.face(rng.choice(LEAVES), *[(*shift((u, v), d, i*size, j*size), h+k) for i, j, k in
                                          ((-.8, 0, 0), (0, -.42, .012), (.8, 0, .004), (0, .42, .016))])

garden = scene.part('Jardines', 'Near Setos y macizos')
# Pale ground cover behind the west wall, as in the photos.
path_w = lines(west_lawn.buffer(-.75).boundary.intersection(box(-729.5, -2145, -703, -2128)))
for run in path_w:
    flora.row(flora.spider, scene, garden, run.coords, level, spacing=.62, jitter=.16, size=.42)
    flora.row(flora.spider, scene, garden, run.offset_curve(-.45).coords, level, spacing=.95, jitter=.3, size=.34)
for run in lines(mid_lawn.buffer(-.7).boundary.intersection(box(-694, -2130, -685, -2124))):
    flora.row(flora.spider, scene, garden, run.coords, level, spacing=.85, jitter=.2, size=.34)
low_bush = rotate(scale(Point(-669.5, -2125.9).buffer(1, 6), 1.25, .75), 20)
flora.groundcover(scene, garden, low_bush, level, .6)
for shape in beds:
    flora.groundcover(scene, garden, shape.buffer(-.13), scene.walk_y, .48)
flora.tufts(scene, garden, pits[0].buffer(-.12), scene.walk_y, density=16, height=.2)
busy = Clear(floor.buffer(.5), zones.buffer(.5), scene.buildings.buffer(.3))
for x, z, kind, _, _ in trees:
    busy.add(x, z, .7)
for ref in ('w1347899658', 'w1347899659'):
    for offset in (1.2, -1.2):
        for x, z, a in beside(WAY[ref], offset, 4.6, 4, clear=busy, radius=.5, jitter=1.3, chance=.72):
            if not green.contains(Point(x, z)):
                continue
            pick = rng.random()
            if pick < .4:
                flora.shrub(scene, garden, x, z, level(x, z), rng.uniform(.9, 1.6))
            elif pick < .7:
                flora.hedge(scene, garden, [shift((x, z), a, -1.3), shift((x, z), a, 1.3)], level, .75, rng.uniform(.6, .95), True)
            elif pick < .88:
                flora.heliconia(scene, garden, x, z, level(x, z), rng.uniform(1.1, 1.6))
            else:
                flora.sansevieria(scene, garden, x, z, level(x, z))
rim = merge(*[g.buffer(-.3).difference(g.buffer(-.75)) for g, _, _ in lawns])
flora.tufts(scene, garden, rim.difference(bare), level, density=1.6, height=.12)

# Furniture --------------------------------------------------------------------------
furniture = scene.part('Mobiliario', 'Near Mobiliario')
lamps = scene.part('Mobiliario', 'Mid Luminarias')
used = Clear(scene.buildings.buffer(.3), zones.buffer(.1))
for x, z, *_ in trees:
    used.add(x, z, .7)


def outside(x, z, gap=.6):
    """Mapped points on a building move to just outside its wall."""
    p = Point(x, z)
    solid = scene.buildings.intersection(outline.buffer(3)).buffer(gap)
    if not solid.contains(p):
        return x, z
    q = nearest_points(solid.boundary, p)[0]
    return q.x, q.y


walk_line = merge(*ways.values())
kerbs = merge(*[g.boundary for g, _, _ in lawns]).buffer(.2)
for x, z in nodes('amenity', 'bench'):
    x, z = outside(x, z, .75)
    target = nearest_points(walk_line, Point(x, z))[0]
    d = axis((x, z), (target.x, target.y)) if target.distance(Point(x, z)) > .3 else (0, 1)
    a = (d[1], -d[0])      # the seat faces +v, the nearest walk
    # A mapped point on a kerb slides back onto the lawn, or forward onto the walk.
    # Seats mapped closer than their own length move apart along the row.
    for step, slide in sorted(((i*.3, j*1.1) for i in range(-6, 7) for j in range(-2, 3)), key=lambda q: abs(q[0])+abs(q[1])):
        p = shift((x, z), d, step, slide)
        seat = Polygon([shift(p, a, *q) for q in ((-1, -.35), (1, -.35), (1, .35), (-1, .35))])
        if seat.disjoint(kerbs) and seat.within(park) and not used.hits(*p, .7):
            used.add(*p, .8)
            kit.concrete_bench(furniture, *p, level(*p), a, 'slab' if z > -2150 or rng.random() < .5 else 'back')
            scene.counts['bancas'] += 1
            break
for x, z in nodes('leisure', 'picnic_table'):
    kit.picnic_table(furniture, x, z, level(x, z), axis((0, 0), (1, rng.uniform(-.6, .6))), ('Metal', '8a6a48'))
    used.add(x, z, 1.1)
room = park.buffer(-.5)      # the avenue scene keeps its sidewalk clear
for x, z in nodes('amenity', 'waste_basket'):
    x, z = outside(x, z, .55)
    if not room.contains(Point(x, z)):
        q = nearest_points(room, Point(x, z))[0]
        x, z = q.x, q.y
    kit.bin(furniture, x, z, level(x, z), (1, 0), '5b6063')
    used.add(x, z, .5)
    scene.counts['basureros'] += 1


def curved_pole(x, z, a, height=7.4):
    """White steel pole that leans and bends, with flat lamps on a crossarm."""
    f, k = kit.Local(lamps, x, z, level(x, z), a), height/7.4
    f.box(kit.CONC, -.24, .24, -.24, .24, -.05, .07)
    f.bend(CHALK, [(0, 0), (.02, 1.4*k), (.1, 3*k), (.28, 4.6*k), (.6, 6.1*k), (1, 7.4*k)], [.11, .105, .095, .085, .07, .05], 6)
    f.bend(CHALK, [(-.35, 6.22*k), (.62, 6.3*k), (1.5, 6.38*k)], .03, 4)
    for v in (-.62, 1.3):
        f.box(('Metal', '9da2a3'), -.13, .13, v, v+.5, 6.2*k+.02, 6.2*k+.09, foot=True)


# Poles seen in the photos, then an estimated row along the walks.
for x, z, d in ((-711.2, -2132.7, 1), (-702.3, -2131.6, -1), (-683.5, -2129, 1), (-675.9, -2147.3, 1), (-671.9, -2131.9, -1),
                (-663.2, -2131.6, 1), (-655.9, -2143, 1), (-650.9, -2139.2, 1), (-703.2, -2144.2, -1)):
    if not green.contains(Point(x, z)):
        # Poles on the paving stand at the foot of a wall or kerb.
        q = nearest_points(green.boundary, Point(x, z))[0]
        x, z = shift((q.x, q.y), axis((q.x, q.y), (x, z)), .42)
    if used.take(x, z, .3):
        curved_pole(x, z, (d, .15*d))
        scene.counts['luminarias'] += 1
for ref in ('w1136063109', 'w1136063114', 'w1136063111', 'w1136063117', 'w1136063118', 'w1136063110'):
    for x, z, a in beside(ways[ref], HALF[ref]+.55, 19, 26 if ref.endswith('09') else 6, clear=used, radius=.5, jitter=2):
        if green.contains(Point(x, z)) and z < -2146:
            curved_pole(x, z, a, 6.6)
            used.add(x, z, 6)
            scene.counts['luminarias'] += 1

# Canopies: plain blue cloth on thin posts.
tents = scene.part('Mobiliario', 'Mid Toldos azules')


def canopy(x, z, a, length, width, cloth, bays=1, eave=2.25, ridge=3.25):
    color, h = ('Concrete', cloth), scene.walk_y(x, z)
    under = ('Concrete', flora.blend(cloth, '20364a', .35))
    f = kit.Local(tents, x, z, h, a)
    for i in range(bays+1):
        u = -length/2+length*i/bays
        for v in (-width/2, width/2):
            px, pz, _ = f.p(u, v, 0)
            tents.post(('Metal', 'aeb3b4'), (px, pz), (px, pz), scene.walk_y(px, pz)-.02, h+eave, .032, .032, 5, False)
        tents.tube(('Metal', 'aeb3b4'), [f.p(u, -width/2, eave), f.p(u, 0, ridge-.04), f.p(u, width/2, eave)], .02, 3)
    m, e = length/2+.08, width/2+.08
    for i in range(bays):
        u0, u1 = -m+2*m*i/bays, -m+2*m*(i+1)/bays
        for s in (1, -1):
            # A slight sag between the frames keeps the cloth from reading as a board.
            mid = (u0+u1)/2, s*e*.55, ridge-(ridge-eave)*.55-.07
            ring = [(u0, s*e, eave), (u1, s*e, eave), (u1, 0, ridge), (u0, 0, ridge)]
            for p, q in zip(ring, ring[1:]+ring[:1]):
                f.facing(color, (0, s, 1), p, q, mid)
                f.facing(under, (0, -s, -1), *[(u, v, w-.02) for u, v, w in (p, q, mid)])
            f.facing(color, (0, s, 0), (u0, s*e, eave), (u1, s*e, eave), (u1, s*(e+.02), eave-.24), (u0, s*(e+.02), eave-.24))
    for s in (1, -1):
        f.facing(color, (s, 0, 0), (s*m, -e, eave), (s*m, e, eave), (s*m, 0, ridge))
        f.facing(color, (s, 0, 0), (s*m, -e, eave), (s*m, e, eave), (s*(m+.02), e, eave-.24), (s*(m+.02), -e, eave-.24))
    scene.counts['toldos'] += 1


canopy(-677.9, -2138, axis((0, 0), (1, -.1)), 7, 3.6, '2f6fb4', 2)
canopy(-693, -2149, axis((0, 0), (.15, 1)), 6.4, 4, '4b9ccb', 2)
canopy(-685.6, -2149.7, axis((0, 0), (1, .4)), 3, 3, '3a82bd')

# Fountain, memorial, recycling point and low wall -----------------------------------------
monuments = scene.part('Mobiliario', 'Mid Fuente y memorial')
x, z = pool.centroid.coords[0]
f, r = kit.Local(monuments, x, z, scene.walk_y(x, z)), (pool.area/pi)**.5
rim_white, water = ('Concrete', 'e4e4de'), ('Metal', '7fb3bd')
f.lathe(rim_white, [(r, -.08), (r, .44), (r-.34, .46), (r-.36, .1)], 24, cap=False)
f.face(water, *f.ring(r-.34, .3, 24))
f.lathe(rim_white, [(.42, .2), (.38, .52), (.2, .6), (.15, 1.15), (.34, 1.34), (.3, 1.4), (.1, 1.42), (.07, 1.8), (0, 1.92)], 10, cap=False)
x, z = -665.9, -2138.6
f = kit.Local(monuments, x, z, level(x, z), axis((0, 0), (1, .35)))
rock = [[(q*cos(tau*i/8+.2)*1.25, q*.8*sin(tau*i/8+.2), w*rng.uniform(.85, 1.1)) for i in range(8) for q in (size*rng.uniform(.85, 1.12),)]
        for size, w in ((1, -.1), (.98, .2), (.72, .48))]
for lo, hi in zip(rock, rock[1:]):
    for i in range(8):
        f.face(('Concrete', ('8d877c', '9a9488')[i % 2]), lo[i-1], lo[i], hi[i], hi[i-1])
f.face(('Concrete', 'a39d90'), *rock[-1])
f.box(('Concrete', 'd9d4c7'), -.5, .5, -.2, .2, .3, 1.28)
f.box(('Concrete', 'e3dfd4'), -.56, .56, -.25, .25, 1.28, 1.36, foot=True)
f.panel(('Concrete', '4f4a44'), '+v', .213, -.36, .36, .62, 1.16)

services = scene.part('Mobiliario', 'Near Punto de reciclaje')
x, z = -645.9, -2120.4
f = kit.Local(services, x, z, scene.walk_y(x, z), (1, 0))
f.box(kit.CONC, -2, 2, -.7, .7, -.04, .12)
f.box(('Metal', 'd5d8d6'), -1.95, 1.95, -.6, .45, .12, 1.95)
for i, color in enumerate(('c4683b', 'b4a13c', '4b8a50', '3b6f9f')):
    u = -1.45+.97*i
    f.box(('Metal', color), u-.44, u+.44, .45, .5, .2, 1.85)
    f.panel(kit.BLACK, '+v', .513, u-.2, u+.2, 1.25, 1.55)
for u in (-1.95, 1.95):
    services.tube(kit.GREY, [f.p(u, .5, .1), f.p(u, .5, 2.2)], .03, 4)
f.prism(('Metal', '3a7fb9'), [(-.8, 2.34), (1.1, 2.12), (1.1, 2.24), (-.8, 2.46)], -2.2, 2.2)
x, z = -639.6, -2116.4
f = kit.Local(services, x, z, scene.walk_y(x, z), axis((0, 0), (1, .2)))
f.box(kit.CONC, -2.2, 2.2, -.14, .14, -.05, .78)

# Terrace shelter: flat round-cornered roofs on grey posts.
shelter = scene.part('Mobiliario', 'Mid Cubierta de la terraza')
for x, z, r in ((-634.9, -2145.2, 2.7), (-631.2, -2147.4, 2)):
    f = kit.Local(shelter, x, z, scene.walk_y(x, z))
    f.lathe(('Concrete', 'a79d90'), [(r-.1, 2.78), (r, 2.86), (r, 3), (0, 3.08)], 14, cap=False)
    f.facing(('Concrete', '75604f'), (0, 0, -1), *f.ring(r-.1, 2.78, 14))
    for k in range(3):
        a = tau*k/3+.5
        shelter.post(('Metal', 'c9cccb'), (x+r*.62*cos(a), z+r*.62*sin(a)), (x+r*.62*cos(a), z+r*.62*sin(a)),
                     scene.walk_y(x, z)-.05, scene.walk_y(x, z)+2.78, .07, .07, 7, False)
kit.Local(shelter, -634.2, -2150.1, scene.walk_y(-634.2, -2150.1)).box(kit.PALE, -1.9, 1.9, -.22, .22, -.04, .46)

# Play and exercise equipment, generic shapes -------------------------------------------------
games = scene.part('Juegos', 'Near Juegos infantiles')
YELLOW, MAGENTA, LEAF, SKY = ('Metal', 'd9a52f'), ('Metal', 'b23d77'), ('Metal', '4f9a4b'), ('Metal', '3c78ac')


def tower(x, z, a):
    """Platform with coloured panels, a roof, a ladder and a slide toward +u."""
    f = kit.Local(games, x, z, scene.walk_y(x, z), a)
    for u in (-.7, .7):
        for v in (-.7, .7):
            games.tube(YELLOW, [f.p(u, v, -.05), f.p(u, v, 2.75)], .05, 6)
    f.box(('Metal', '6d7274'), -.72, .72, -.72, .72, 1.2, 1.28, foot=True)
    for color, v0, v1 in ((MAGENTA, -.74, -.69), (LEAF, .69, .74)):
        f.box(color, -.64, .64, v0, v1, 1.32, 2.05, foot=True)
        f.box(color, -.64, .64, v0, v1, .15, .85, foot=True)
    for i in range(4):
        c = [(-.95, -.95), (.95, -.95), (.95, .95), (-.95, .95)]
        f.face(SKY, (*c[i-1], 2.6), (*c[i], 2.6), (0, 0, 3.35))
    for k in range(4):
        games.tube(YELLOW, [f.p(-.78-.5*(1-k/4), -.4, .3*k+.15), f.p(-.78-.5*(1-k/4), .4, .3*k+.15)], .025, 4)
    for v in (-.4, .4):
        games.tube(YELLOW, [f.p(-1.32, v, 0), f.p(-.72, v, 1.5)], .03, 4)
    path = [(.7, 1.27), (1.05, 1.2), (2.35, .38), (2.75, .25), (3.1, .24)]
    for (u0, w0), (u1, w1) in zip(path, path[1:]):
        f.facing(ORANGE, (0, 0, 1), (u0, -.27, w0), (u1, -.27, w1), (u1, .27, w1), (u0, .27, w0))
        for v in (-.27, .27):
            f.facing(ORANGE, (0, v, 0), (u0, v, w0-.04), (u1, v, w1-.04), (u1, v*1.12, w1+.17), (u0, v*1.12, w0+.17))
    games.tube(kit.GREY, [f.p(2.55, 0, 0), f.p(2.55, 0, .3)], .03, 4)


def swing(x, z, a, color=SKY):
    f = kit.Local(games, x, z, scene.walk_y(x, z), a)
    for u in (-1.7, 1.7):
        games.tube(color, [f.p(u, -.8, -.05), f.p(u, 0, 2.3), f.p(u, .8, -.05)], .042, 5)
    games.tube(color, [f.p(-1.75, 0, 2.28), f.p(1.75, 0, 2.28)], .042, 5)
    for u in (-.8, .8):
        for d in (-.2, .2):
            games.tube(kit.GREY, [f.p(u+d, 0, 2.27), f.p(u+d, .12, .5)], .01, 3)
        f.box(kit.DARK, u-.23, u+.23, .03, .21, .47, .51, foot=True)


def climber(x, z, a, color=LEAF):
    f, arcs = kit.Local(games, x, z, scene.walk_y(x, z), a), []
    for v in (-.5, .5):
        arcs.append([f.p(-1.25*cos(pi*k/10), v, -.05+1.75*sin(pi*k/10)) for k in range(11)])
        games.tube(color, arcs[-1], .032, 5)
    for p, q in zip(*[arc[1:-1] for arc in arcs]):
        games.tube(YELLOW, [p, q], .02, 4)


tower(-632.5, -2156.6, axis((0, 0), (.3, -1)))
swing(-633.5, -2163.9, axis((0, 0), (1, -.1)))
climber(-629.8, -2160.4, axis((0, 0), (.1, 1)), MAGENTA)
swing(-630.4, -2180.6, axis((0, 0), (.15, 1)))
tower(-630.9, -2187.3, axis((0, 0), (1, 0)))
climber(-628.2, -2185.9, axis((0, 0), (.1, 1)))
for x, z, kind in ((-630.4, -2201.9, 0), (-626.8, -2204.5, 1), (-630.2, -2207, 2), (-625.6, -2207.6, 0)):
    f = kit.Local(games, x, z, scene.walk_y(x, z), axis((0, 0), (.2, 1)))
    blue, width = ('Metal', '3e6a86'), (.9, 1.3, .6)[kind]
    top = (2.3, 1.25, .8)[kind]
    for v in ((0,), (-.28, .28), (-.3, .3))[kind]:
        games.tube(blue, [f.p(-width, v, -.05), f.p(-width, v, top), f.p(width, v, top), f.p(width, v, -.05)], .035, 5)
    if kind == 2:
        f.box(('Metal', '7e6a50'), -.75, .75, -.2, .2, .48, .54, foot=True)

# Small metal covers and area drains -----------------------------------------------------------
covers = scene.part('Mobiliario', 'Near Tapas y sumideros')
for u, v in ((28, 10.3), (30.2, 10.1), (52, 12), (77, 10.4), (60, 16.8), (96, 11.5)):
    station = AVENUE.project(Point(-640-u, -2106))
    x, z = avenue.at(station, v)[0]
    if esplanade.buffer(-.6).difference(holes.buffer(.4)).contains(Point(x, z)):
        kit.manhole(covers, x, z, scene.walk_y(x, z)+.002, avenue.at(station)[1], r=.3)
for ref in ('w1136063109', 'w1136063115', 'w1136063114', 'w1136063111', 'w1136063112'):
    for x, z, a in beside(ways[ref], -(HALF[ref]-.35), 23, 9, jitter=3):
        if floor.buffer(-.28).contains(Point(x, z)) and pale.disjoint(Point(x, z).buffer(.5)):
            kit.drain(covers, x, z, scene.walk_y(x, z)+.002, a, .6, .35)
            scene.counts['sumideros'] += 1

if __name__ == '__main__':
    scene.build('Parque Andrés Bello, El Cangrejo. The outline, footways, courts, fountain and point features are mapped. '
                'Lawn edges beside the avenue follow open street photos. Finishes, planting, heights and equipment '
                'are estimates.', 130000, 9000, 20)
