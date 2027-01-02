# SPDX-License-Identifier: GPL-3.0-or-later
"""Obarrio · Calle 50 (Avenida Nicanor de Obarrio) from Calle Uruguay to Calle 54 Este.
Roadway, side-street mouths, sidewalks, forecourts, planting, poles and wires.

Centre lines, service entrances, bus stops and building outlines are mapped
(OpenStreetMap). Lane and sidewalk widths, plot finishes, the lane separators,
driveways, beds, trees, poles and signs are estimated from open street photos
of January 2024 and 2026. Stretches between photos repeat the same section.
Sign panels are blank. Vehicles and people are left out on purpose.
"""
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts, prepare  # noqa: E402

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, polygons, shift, smooth  # noqa: E402
from street_section import Clear, arrow, merge  # noqa: E402

scene = Scene(__file__, 1604)
rng, ground, acera = scene.rng, scene.ground, scene.walk_y


def points(ref):
    return scene.data[ref]['points']


L = LineString(points('w383709063')+points('w1423785813')[1:])
LINK = LineString(points('w1258294314'))
FRAMES = {L: Frame(L), LINK: Frame(LINK)}
HALF, LANE, END = 6.7, 3.35, L.length

ASPHALT, PATCH, OLD = ('Ground', '5f5e5c', 'asphalt'), ('Ground', '555453', 'asphalt'), ('Ground', '6b6a66', 'asphalt')
COURT, TILES = ('Ground', '74726d', 'asphalt'), ('Ground', '6f6e6b', 'paver')
WALKS = [('Ground', c, 'broom') for c in ('aaa499', '9c978c', 'b4ac9d', '938f86', 'a59d8f')]
YARDS = [('Ground', c, 'broom') for c in ('96928a', 'a29c91', '8b8880')]
APRON, KERB = ('Ground', 'a09a8e', 'broom'), ('Ground', 'a8a397', 'plain')
YELLOW, WORN = ('Ground', 'd6a52c', 'plain'), ('Ground', 'b79c5d', 'plain')
WHITE, FADED = ('Ground', 'dcd9ce', 'plain'), ('Ground', 'aeaba2', 'plain')
LAWN, DRY, SOIL = ('Ground', '6c8a3b', 'grass'), ('Ground', '7c8247', 'grass'), ('Ground', '665139', 'soil')
GRAVEL, BRICK = ('Ground', '989082', 'soil'), ('Ground', '99604a', 'block')
SLATE, BLUE = ('Ground', '85837e', 'paver'), ('Ground', '3f78ae', 'plain')


def flat(shape, height, slack=.008):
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


def floor(part, color, shape, height=acera, line=L, offset=0, fine=None):
    """Scene.sheet without needless cuts on even ground."""
    if line not in FRAMES:
        FRAMES[line] = Frame(line)
    for piece in polygons(shape):
        if flat(piece, height):
            scene._facets(part, color, piece, height, FRAMES[line], offset)
        else:
            scene.sheet(part, color, piece, height, line, fine, offset)


def cut(a, b, s0, s1, line=L):
    """Strip between offsets a and b, from station s0 to s1, mitred at the bends."""
    if line not in FRAMES:
        FRAMES[line] = Frame(line)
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


def at(s, v):
    (x, z), a = FRAMES[L].at(s, v)
    return x, z, a


# Plan ------------------------------------------------------------------------
# Side streets, each line running away from Calle 50: way, reversed, half width, reach, corner radius.
# The first two are Calle Aquilino de la Guardia. Its own scene continues their roadway from the back of the plots (SEAM).
# The tight corner radius south-east of Calle 50 is read from photos, the one north-west is an estimate.
MOUTHS = [('w372836813', 1, 4.61, 32, 6), ('w380236768', 0, 7, 29, 4), ('w179820979', 0, 3.7, 22, 5),
          ('w179829771', 0, 3.7, 22, 5), ('w179829768', 1, 4, 21, 5), ('w383679714', 1, 3.7, 22, 5),
          ('w380241282', 0, 3.7, 21, 5), ('w368474378', 1, 4.6, 46, 3), ('w38023863', 0, 3.7, 24, 5),
          ('w368474195', 1, 3.7, 20, 4), ('w380389667', 1, 3.7, 20, 4)]
SEAM = merge(cut(-27.5, 0, 130, 197), cut(0, 25, 126, 166), cut(0, 25.2, 166, 197))
arms = []
for ref, back, half, reach, radius in MOUTHS:
    pts = points(ref)[::-1] if back else points(ref)
    line, shape = LineString(pts), []
    frame = Frame(line)
    marks = [s for s in frame.starts if s < reach]
    line = LineString([*[frame.at(s)[0] for s in marks], frame.at(reach)[0]])
    # José de la Cruz Herrera leaves room for the grass island beside its link.
    shape = cut(-1.75, half, 0, reach, line) if ref == 'w368474378' else line.buffer(half, cap_style='flat', join_style='mitre')
    if len(arms) < 2:
        shape = shape.intersection(SEAM)
    arms.append((line, half, reach, radius, shape))


def kerb_line(s, side):
    """Roadway edge. It narrows to the neighbouring ribbon at Calle Uruguay."""
    start, stop = (13, 21) if side > 0 else (0, 10)
    return side*(5+(HALF-5)*smooth((s-start)/(stop-start)))


edges = [[at(s, kerb_line(s, k))[:2] for s in (*range(0, 24, 2), *FRAMES[L].starts[2:], END)] for k in (-1, 1)]
main = Polygon([*edges[0], *reversed(edges[1])]).buffer(0)
isle = 1 if LineString(LINK.parallel_offset(1, 'left')).distance(arms[7][0].interpolate(20)) > LINK.distance(arms[7][0].interpolate(20)) else -1
link = cut(*sorted((-2*isle, 2.9*isle)), 0, LINK.length, LINK)           # narrower towards the island
far = LineString(points('w660840510')).buffer(5.02, cap_style='flat')
road = merge(main, link, *[a[4].difference(far) for a in arms])
for line, _, _, r, shape in arms:
    whole = merge(main, shape)
    road = merge(road, whole.buffer(r, 8).buffer(-r, 8).difference(far))
road = merge(road, merge(main, link).buffer(3, 8).buffer(-3, 8).intersection(cut(0, 20, 660, 700)))
# The bus shelter is mapped as a building but stands on the sidewalk.
walls = merge(*[g for ref, g in scene.footprints.items() if ref != 'w1317784683'])
free = scene.frame.buffer(8).difference(walls.buffer(.02))
road = road.intersection(free)
# Calle Uruguay and its sidewalks belong to the neighbouring scene.
URU = LineString(points('w37975146'))
uruguay = URU.buffer(12.85, cap_style='flat').union(Point(points('w37975146')[-1]).buffer(8)).difference(
    merge(main, cut(-40, 5, 0, 60)))

# Plots: side, from, to, depth, sidewalk edge, grass verge, sidewalk tone, yard finish.
PLOTS = [
    (1, 12, 35, 27.2, 10, 0, 1, YARDS[2]), (1, 35, 47.5, 13.6, 9.7, 0, 0, BRICK), (1, 47.5, 82.3, 32.3, 9.9, 0, 3, COURT),
    (1, 82.3, 126, 19.9, 10.9, 2.1, 1, COURT), (1, 126, 166, 25, 10.6, 1.2, 2, YARDS[1]),
    (1, 166, 197, 25.2, 9.7, 1.1, 4, YARDS[2]), (1, 197, 229, 26, 10.2, 0, 3, SLATE), (1, 229, 242, 26.2, 9.8, 0, 2, YARDS[0]),
    (1, 242, 293, 26.2, 9.3, 0, 1, COURT), (1, 293, 327, 24.8, 9.6, 0, 3, YARDS[0]), (1, 327, 378, 27, 12.5, 0, 0, GRAVEL),
    (1, 378, 395.5, 20, 9.8, 0, 4, SOIL), (1, 395.5, 434.5, 26.8, 9.2, 0, 3, COURT), (1, 434.5, 461, 26.9, 9.6, 1.4, 2, YARDS[0]),
    (1, 461, 482, 28.6, 9.4, 0, 1, YARDS[1]), (1, 482, 511, 24.5, 10, 1.9, 0, YARDS[1]), (1, 511, 529, 23, 10.2, .8, 3, YARDS[2]),
    (1, 529, 603, 23, 10.4, .6, 1, YARDS[2]), (1, 603, 652, 28.7, 9.9, 0, 0, TILES), (1, 652, 697, 25.4, 9.9, 1.2, 3, COURT),
    (1, 697, 742, 21, 11.9, 1.2, 1, YARDS[0]),
    (-1, 0, 9, 11.8, 11.6, 0, 1, SOIL), (-1, 9, 24, 14.1, 9.9, 0, 0, YARDS[0]), (-1, 24, 57, 16, 10, 0, 3, YARDS[2]),
    (-1, 57, 90, 17, 9.2, 0, 4, YARDS[1]), (-1, 90, 148, 17.3, 11.3, 1.9, 2, SLATE), (-1, 148, 197, 27.5, 9.8, 1, 1, YARDS[2]),
    (-1, 197, 229, 21, 9.4, 0, 0, COURT), (-1, 229, 271, 23, 9.7, 1.1, 4, YARDS[1]), (-1, 271, 296, 23, 10.2, .9, 3, YARDS[2]),
    (-1, 296, 319, 22.3, 9.8, 0, 1, YARDS[0]), (-1, 319, 391, 22.1, 10.5, 1.5, 2, YARDS[1]), (-1, 391, 442, 22.1, 9.4, 2.5, 0, YARDS[0]),
    (-1, 442, 472, 27.6, 11.2, 3.1, 3, LAWN), (-1, 472, 515, 23, 10, 0, 1, YARDS[2]), (-1, 515, 549, 23.4, 9.6, 0, 4, YARDS[0]),
    (-1, 549, 563.5, 17.4, 9.9, 1.6, 2, COURT), (-1, 563.5, 599.5, 17.7, 9.9, 1.3, 3, YARDS[2]),
    (-1, 599.5, 650, 22, 10.6, 1.8, 2, ('Ground', 'aba598', 'slab')), (-1, 650, 742, 26.8, 10.3, 1.5, 0, COURT)]


def zone(side, s0, s1, a, b):
    return cut(*sorted((side*a, side*b)), s0, s1)


island = Polygon([*LINK.coords, *arms[7][0].coords]).buffer(0)
fork = island.buffer(.05).intersection(zone(1, 630, 690, 29, 60))         # the link and the street are one surface here
road = merge(road, fork).intersection(free)
apron = merge(LINK.buffer(6.2, cap_style='flat'), zone(1, 652, 700, 4, 25.4)).difference(arms[7][0].buffer(4))
land = merge(*[zone(k, s0, s1, 4.5, back) for k, s0, s1, back, *_ in PLOTS if s0 != 652], apron, island)
land = land.difference(merge(road, uruguay, far)).intersection(free)
# The Soho street scene owns the mouth of Calle 54 and the avenue corner: nothing of this scene stands there.
SOHO = merge(*[Polygon(c).buffer(.02, join_style='mitre') for c in (
    [(6.282, -1376.518), (6.821, -1377.114), (7.218, -1377.78), (7.473, -1378.516), (7.583, -1379.286), (7.541, -1380.063),
     (7.361, -1380.821), (7.032, -1381.519), (-1.234, -1395.379), (-1.916, -1396.899), (4.412, -1400.395), (14.932, -1381.416)],
    [(16.23, -1380.54), (17.59, -1381.41), (9.11, -1395.63), (7.58, -1394.72), (8.38, -1393.33)],
    [(21.39, -1371.93), (22.78, -1372.72), (31.31, -1358.60), (29.78, -1357.68)],
    [(-1.09, -1395.55), (-1.92, -1396.93), (-30.95, -1379.12), (-30.11, -1377.75)])])
land = land.difference(SOHO)
land = merge(*[g for g in polygons(land.buffer(-.06, join_style='mitre').buffer(.06, join_style='mitre')) if g.area > 2.5]).difference(road)
# Raised drive in front of the tower between the two service entrances.
DECK = (533, 543, 585, 596)
deck_area = zone(1, DECK[0], DECK[3], 10.6, 24).intersection(land)


def deck(x, z):
    s = L.project(Point(x, z))
    return acera(x, z)+.75*min(smooth((s-DECK[0])/(DECK[1]-DECK[0])), smooth((DECK[3]-s)/(DECK[3]-DECK[2])))


ends = [(a[0], a[2]) for a, m in zip(arms[2:], MOUTHS[2:]) if m[0] not in ('w368474378', 'w38023863')]    # Aquilino and both arms of José de la Cruz Herrera keep their level across the seam


def calzada(x, z):
    """Finished road. Side streets sink into the ribbon that continues them."""
    y, p = ground(x, z)+ROAD, Point(x, z)
    for line, reach in ends:
        if line.distance(p) < 9 and line.project(p) > reach-2 and abs(L.project(p)-742) > -1:
            y -= .065*max(0, (line.project(p)-reach+2)/2)
    return y


# Driveways: side, station, width. Mapped entrances first, then those seen in photos.
MAPPED = [(1, 52.6, 7), (1, 85.5, 6), (1, 116.5, 6), (1, 296.5, 6.5), (1, 318.6, 6), (1, 324.9, 5), (1, 530, 8), (1, 599, 6.5),
          (-1, 272.4, 5.5), (-1, 295, 6), (-1, 335.8, 6), (-1, 387.6, 8), (-1, 725, 6)]
SEEN = [(1, 24, 14), (1, 68, 7), (1, 194.6, 4.6), (1, 246, 6), (1, 285, 6), (1, 441, 8), (1, 456.5, 5.5), (1, 473, 9), (1, 485.4, 4.6),
        (1, 501.5, 8), (1, 712, 6), (1, 731, 5), (-1, 15, 8), (-1, 34, 6), (-1, 47, 7), (-1, 74, 28), (-1, 174, 6), (-1, 190, 6),
        (-1, 208, 9), (-1, 222, 6), (-1, 252.5, 9), (-1, 360, 7), (-1, 393.5, 4), (-1, 490, 9), (-1, 522, 7), (-1, 538, 18),
        (-1, 567.5, 9), (-1, 666, 6), (-1, 699, 7)]
walk_of = {}
for k, s0, s1, back, edge, *_ in PLOTS:
    walk_of.setdefault(k, []).append((s0, s1, edge))
DEEP, ramps, drives = 1.1, [], []
for k, s, w in MAPPED+SEEN:
    edge = next(e for a, b, e in walk_of[k] if a <= s < b)
    v = abs(kerb_line(s, k))
    ramps.append((k, v, zone(k, s-w/2, s+w/2, v-.3, v+DEEP).intersection(land)))
    drives.append(zone(k, s-w/2, s+w/2, v, edge+.02).intersection(land))
# Dropped kerb of the forecourt on Aquilino. Its far end is in the neighbouring scene, its near end is an estimate.
AQ, AQ_HALF, AQ_DEEP = arms[1][0], arms[1][1], .9
entrada = cut(-AQ_HALF-AQ_DEEP, -AQ_HALF+.3, 20.8, 29, AQ).intersection(land)
drives.append(cut(-AQ_HALF-7, -AQ_HALF, 20.8, 29, AQ).intersection(land))
ramp_area, drive_area = merge(entrada, *[r[2] for r in ramps]), merge(*drives)

# Calle José de la Cruz Herrera goes on in its own scene on both sides. Its stations grow northward from there: 91 at the south seam, 137 on Calle 50, 161 at the north seam.
SUR, NORTE, grietas = arms[7][0], arms[8][0], Random(137)
FRAMES[SUR], FRAMES[NORTE] = Frame(SUR), Frame(NORTE)


def jch(s, v):
    return FRAMES[SUR].at(137-s, -v)[0] if s < 137 else FRAMES[NORTE].at(s-137, v)[0]


# Floor that lies flush with the road: a sliver of the south court and the drive on the north side, up to the low curved kerb of the corner.
RIM = [(160.3, 3.62), (161.2, 3.9), (162, 4.7), (162.5, 5.7), (162.7, 6.7), (162.5, 7.8), (162, 8.9), (161, 9.9), (159.6, 10.6)]
paso = Polygon([jch(*q) for q in (*RIM[:8], (161, 20), (165, 20), (165, 1), (160.9, 1), (160.9, 3.5))]).buffer(0).intersection(land)
raso = merge(paso, Polygon([jch(*q) for q in ((90.8, -4.3), (97.8, -4.3), (97.8, -6.3), (90.8, -6.3))]).intersection(land))
orilla = merge(road, LineString([jch(s, 1.5) for s in (161, 165, 171)]))


def bajo(x, z):
    """Flush floor: it climbs to the level of the walks over 2.3 m."""
    return ground(x, z)+ROAD+.025+(WALK-ROAD-.025)*smooth((orilla.distance(Point(x, z))-.5)/2.3)


# Roadway ------------------------------------------------------------------------
calle = scene.part('Suelo', 'Near Calzada')
paint = scene.part('Suelo', 'Near Marcas viales')
rest = road
for a, b, s0, s1, color in (
        (-6.7, -3.4, 24, 41, OLD), (3.4, 6.5, 30, 38, PATCH), (-3.3, 3.3, 66, 88, PATCH), (.1, 6.7, 131, 148, OLD), (-6.7, 0, 176, 205, PATCH),
        (4.1, 6.2, 251, 257, ('Ground', '7d7b75', 'slab')), (3.5, 6.7, 268, 300, PATCH), (-3.3, 0, 344, 372, OLD), (3.4, 6.7, 388, 437, PATCH),
        (-6.1, -3.9, 408, 413, ('Ground', '807e77', 'slab')), (-6.7, 0, 444, 458, PATCH), (4, 6.2, 479, 482.4, ('Ground', '807e77', 'slab')),
        (-6.4, -3.6, 535.5, 540.5, ('Ground', '93908a', 'slab')), (-3.3, 3.3, 500, 524, OLD), (0, 3.3, 574, 606, PATCH), (-6.7, 6.7, 612, 634, OLD),
        (3.4, 6.7, 660, 690, PATCH), (-3.3, 3.3, 702, 721, OLD)):
    piece = cut(a, b, s0, s1).intersection(rest).intersection(main.buffer(-.01))
    floor(calle, color, piece, calzada)
    rest = rest.difference(piece)
for i in range(2, 7):                                     # old slabs of Aquilino, in the tones of the neighbouring scene
    for j, (lo, hi) in enumerate(((-16, -3.3), (-3.3, 0), (0, 3.3), (3.3, 16))):
        n = sin(i*127.1+j*311.7+7*74.7)*43758.5453
        color = ('Ground', ('8b857a', '837d72', '928c81')[int((n-n//1)*3)], 'asphalt')
        piece = cut(lo, hi, i*4.5, i*4.5+4.5, AQ).intersection(rest).difference(main.buffer(2))
        floor(calle, color, piece, calzada, AQ)
        rest = rest.difference(piece)
piece = arms[0][0].buffer(9, cap_style='flat').intersection(rest).difference(main.buffer(2))
floor(calle, ('Ground', '52504d', 'asphalt'), piece, calzada, arms[0][0])
rest = rest.difference(piece)
losa = merge(cut(-16, 8.6, 9.3, 46, SUR), cut(-5, 5, 0, 12, LINK)).intersection(rest).difference(main.buffer(2))    # concrete south of the crossing, as in the scene that goes on there
floor(calle, ('Ground', '958c7f', 'asphalt'), losa, calzada, SUR)
rest = rest.difference(losa)
for line, half, reach, *_ in arms:                       # side streets have their own joints
    piece = line.buffer(half+4, cap_style='flat').intersection(rest).difference(main.buffer(2))
    floor(calle, OLD if half > 4 else ASPHALT, piece, calzada, line)
    rest = rest.difference(piece)
floor(calle, ASPHALT, rest, calzada)
bed_end = road.boundary.intersection(far.buffer(.1))
junctions = merge(*[a[4].buffer(3.4) for a in arms], link.buffer(1.2))
mouths = [(L.project(Point(a[0].coords[0])), a[1]+4, 1 if Frame(L).unwrap([a[0].coords[1]])[0][1] > 0 else -1) for a in arms]
mouths.append((661, 9, 1))


def crossed(s, v):
    """True where a lane line stops for a junction. Only signals stop the middle lines."""
    return abs(s-467.4) < 3.1 or any(abs(s-m) < w and (v*side > 4 or round(m) in (159, 648)) for m, w, side in mouths)


def stripe(v, s0, s1, width, color, line=L):
    if line is L:
        while s0 < s1 and crossed(s0, v):
            s0 += .4
        while s1 > s0 and crossed(s1, v):
            s1 -= .4
        if s1-s0 < .4:
            return
    shape = cut(v-width/2, v+width/2, s0, s1, line).intersection(road)
    for g in polygons(shape):
        if g.area > .05:
            floor(paint, color, g, calzada, line, .012)


s = 6.
while s < END-4:                                            # lane dashes, some worn away
    for v in (0, -LANE) if s > 26 else (0,):
        if rng.random() < .93 and not (v and 304 < s < 352):
            u = s+(0 if v else 1.1)
            stripe(v, u, u+3.1, .12, WHITE if rng.random() < .72 else FADED)
    if s < 180:
        stripe(LANE, s, s+3.1, .12, WHITE)
    s += 8.4
s = 236.
while s < 742:                                              # patched line beside the bus lane
    size = rng.choice((.9, 1.2, 1.6, 2.4, 4.2))
    if not 646 < s < 668:
        stripe(LANE, s, s+size, .2, WHITE if rng.random() < .68 else FADED)
    s += size+rng.choice((.07, .12, .3))
for side in (-1, 1):
    s = 24.
    while s < END-4:
        size = rng.uniform(9, 24)
        if rng.random() < .86:
            stripe(side*6.38, s, s+size, .11, WHITE if rng.random() < .6 else FADED)
        s += size+rng.uniform(.3, 2)
for line, half, *_ in arms[:1]+arms[2:7]+arms[8:]:
    for v in (-half+.35, half-.35):
        stripe(v, 15, FRAMES.setdefault(line, Frame(line)).length-2, .1, FADED, line)
for w, c, *pts in ((.12, WHITE, (90.8, -3.7), (105, -3.75), (120.5, -4.15)), (.12, WHITE, (93.6, -.64), (99, -.85), (105, -.95), (120.5, -1.15)), (.11, FADED, (90.8, 2.75), (106.5, 2.05))):
    floor(paint, c, LineString([jch(*q) for q in pts]).buffer(w/2, cap_style='flat', join_style='mitre').intersection(losa), calzada, SUR, .012)
JUNTA = ('Ground', '6f6b63', 'plain')                       # slab joints and a few cracks
juntas = [[(s, -6), (s, 20)] for s in (93.4, 98.6, 103.5, 108.8, 113.7, 118.9, 123.6)]+[[(90.8, 1.19), (107.5, 1.5)]]
floor(paint, JUNTA, merge(*[LineString([jch(*q) for q in pts]).buffer(.025, cap_style='flat') for pts in juntas]).intersection(losa), calzada, SUR, .008)


def rajada(s, v, run, side, wide=.016):
    """Irregular crack from a station, run metres along the street and side metres across it."""
    n = max(5, int((run*run+side*side)**.5/.3))
    return LineString([jch(s+run*i/n+grietas.uniform(-.06, .06), v+side*i/n+grietas.uniform(-.06, .06)) for i in range(n+1)]).buffer(wide/2, cap_style='flat', join_style='mitre')


floor(calle, ('Ground', '57534c', 'plain'), merge(*[rajada(*q) for q in ((92, 2.2, 3.2, .5), (96.2, -2.9, 1, 1.8), (101, .2, 4, -.5), (106.2, -3.3, .6, 2.2), (111, -2.6, 4.4, .5), (116.4, -3.6, .7, 2.1))]).intersection(losa), calzada, SUR, .009)
for v, start in ((-1.7*isle, 20), (2.5*isle, 12)):
    stripe(v, start, LINK.length-9, .14, WHITE, LINK)
# Aquilino: slab joints, double yellow line, stop line and a crossing of worn bars beside Calle 50.
for shape in (*[cut(k-.022, k+.022, 9, 29, AQ) for k in (-3.3, .55, 3.3)], *[cut(-12, 12, 4.5*i-.022, 4.5*i+.022, AQ) for i in range(2, 7)]):
    floor(paint, ('Ground', '5f5a52', 'plain'), shape.intersection(road).difference(merge(main.buffer(2), *[cut(-9, 9, a, b, AQ) for a, b in ((14.3, 17.7), (20, 20.8))])), calzada, AQ, .012)
for v in (-.14, .14):
    floor(paint, ('Ground', 'd09a2c', 'plain'), cut(v-.06, v+.06, 20.8, 29, AQ).intersection(road), calzada, AQ, .024)
floor(paint, WHITE, cut(-6.7, -.3, 20.1, 20.55, AQ).intersection(road), calzada, AQ, .024)


roce = Random(50)


def scuffed(shape, s0, s1, v0, v1, share):
    """Take irregular scuffs, drawn out along the traffic of Calle 50, off a painted bar."""
    goal, full = shape.area*(1-min(.8, share*roce.uniform(.35, 1.65))), shape.area
    for _ in range(160):
        if shape.area <= goal:
            break
        c, d = roce.uniform(s0, s1), roce.choice((v0, v1, roce.uniform(v0, v1)))
        n, w = roce.uniform(.08, .6), roce.uniform(.012, .06)
        ring = [(c+n*cos(tau*i/8)*roce.uniform(.6, 1.2), d+w*sin(tau*i/8)*roce.uniform(.5, 1.5)) for i in range(8)]
        shape = shape.difference(Polygon([at(*q)[:2] for q in ring]).buffer(0))
    paint_left[0] += full
    paint_left[1] += shape.area
    return merge(*[g for g in polygons(shape.simplify(.008)) if g.area > .004])


paint_left = [0, 0]


def zebra(line, s, a, b, width, step=1.05, bar=.48, keep=.9, share=0):
    """Worn crossing bars, painted along the traffic of line."""
    v = a
    while v+bar <= b+.01:
        t = s-width/2
        while t < s+width/2-.2:
            size = min(s+width/2-t, rng.uniform(.9, 2.6))
            if rng.random() < keep:
                shape = cut(v, v+bar, t, t+size-.05, line).intersection(road)
                if share:
                    shape = scuffed(shape, t, t+size, v, v+bar, share)
                floor(paint, WHITE if rng.random() < .7 else FADED, shape, calzada, line, .012)
            t += size
        v += step


zebra(L, 467.4, -6.1, 6.2, 5, 1.24, .46, .88, .25)
print('paint removed', round(1-paint_left[1]/paint_left[0], 2))
zebra(L, 639.3, -6.1, 6.2, 3.4)
zebra(arms[7][0], 11.6, -2, 4.2, 3)
state = rng.getstate()                                      # keeps the wear of the other crossings as reviewed
zebra(AQ, 16, -6.5, 6.7, 3, 1, .5, .94)
rng.setstate(state)
zebra(arms[4][0], 11.1, -3.5, 3.6, 2.6)
zebra(arms[6][0], 11.6, -3.2, 3.3, 2.6)
zebra(arms[8][0], 11.4, -3.2, 3.3, 2.8)
zebra(LINK, LINK.length-11.5, *((-1.6, 2.5) if isle > 0 else (-2.5, 1.6)), 2.4)
for s in (150, 635):                                        # stop lines
    floor(paint, WHITE, cut(-6.2, 6.2, s-.2, s+.2).intersection(road), calzada, L, .012)
for s, v in ((131, -5), (131, -1.7), (131, 1.7), (131, 5), (300, 5), (446, -5), (446, 1.7), (606, -1.7), (606, 1.7), (606, 5), (706, -1.7), (706, 5)):
    x, z, a = at(s, v)
    shape = Polygon([shift((x, z), a, u, w) for u, w in ((0, -.08), (1.9, -.08), (1.9, -.34), (3.3, 0), (1.9, .34), (1.9, .08), (0, .08))])
    floor(paint, WHITE, shape, calzada, L, .012)
# Sealed cracks wander along and across the lanes.
SEAL = ('Ground', '43423f', 'plain')
for _ in range(46):
    s, v, along = rng.uniform(20, END-20), rng.uniform(-6, 6), rng.random() < .6
    path = [(s, v)]
    for _ in range(rng.randint(3, 6)):
        s, v = (s+rng.uniform(.8, 2), v+rng.uniform(-.25, .25)) if along else (s+rng.uniform(-.3, .3), v+rng.uniform(.5, 1.1))
        path.append((s, v))
    crack = LineString([at(*q)[:2] for q in path]).buffer(.025, cap_style='flat', join_style='mitre').intersection(main.buffer(-.4))
    floor(calle, SEAL, crack, calzada, L, .006)
iron = scene.part('Suelo', 'Near Tapas y tragantes')
for s, v in ((39, .9), (98, -4.6), (146, 1.2), (214, -1.4), (262, 1.5), (337, -2.2), (404, 5), (452, 1.1), (512, -4.8), (590, -1.6), (629, 1.9), (676, -4.7), (718, 1.3)):
    x, z, a = at(s, v)
    floor(paint, rng.choice((FADED, OLD)), Polygon([shift((x, z), a, i*.62, j*.62) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), calzada, L, .012)
    kit.manhole(iron, x, z, calzada(x, z)+.022, a, .38)
for k, s in [(k, s) for k in (-1, 1) for s in range(31, 740, 47)]:
    x, z, a = at(s, k*(HALF-.28))
    if main.contains(Point(x, z)) and not junctions.contains(Point(x, z)) and not ramp_area.buffer(1).contains(Point(x, z)):
        kit.drain(iron, x, z, calzada(x, z)+.004, a, 1, .4)

# Yellow plastic separators: long ribbed units in a chain, and the small domes left between them.
separa = scene.part('Mobiliario', 'Near Separadores de carril')
PLASTIC, DIRTY, RUBBER = ('Concrete', 'd9a521'), ('Concrete', 'b98d2a'), ('Concrete', '3b3a37')


def separator(s, v, size=.74, high=.15):
    x, z, a = at(s, v)
    if crossed(s, v) and round(s) not in range(308, 322):
        return
    f = kit.Local(separa, x, z, calzada(x, z), a)
    c = PLASTIC if rng.random() < .75 else DIRTY
    f.prism(c, [(-size/2, 0), (size/2, 0), (size*.34, high), (-size*.34, high)], -.13, .13, along=False)
    if size > .6:
        for u in (-.12, .12):
            f.flat(RUBBER, [(u-.035, -.13), (u+.035, -.13), (u+.035, .13), (u-.035, .13)], high+.012)
    scene.counts['separadores'] += 1


s = 166.
while s < 232:
    if rng.random() < .9:
        separator(s, LANE)
    s += 1.02 if 183 < s < 226 else 1.75
for s0, s1, v, step in ((310, 352, -LANE, 1.9), (236, 306, LANE, 9.5), (322, 388, LANE, 7.7), (396, 474, LANE, 6.5), (480, 504, LANE, 2.6), (540, 634, LANE, 11)):
    s = s0
    while s < s1:
        separator(s+rng.uniform(-.2, .2), v, .38, .09)
        s += step

# Kerbs and driveway ramps ---------------------------------------------------------
bordes = scene.part('Suelo', 'Near Bordillos')
left = land.difference(merge(ramp_area, deck_area, raso))
bordillo = LineString([jch(*q) for q in RIM])
floor(bordes, ('Ground', '8f8b83', 'asphalt'), paso, bajo, NORTE, 0, paso)
floor(bordes, ('Ground', '948f85', 'asphalt'), raso.difference(paso), bajo, SUR, 0, raso)
# The concrete of the drive is broken near the road: long open joints and short cracks between them.
roto = merge(*[rajada(s, v, a, b, w) for s, v, a, b, w in (
    (161, 2.9, 3, .3, .03), (161.6, 3.7, 2.4, .5, .02), (163.1, 1.5, .2, 5, .03), (162.9, 6.4, 1.2, .2, .025), (162.2, 4.5, .9, -1.5, .016),
    (161.1, 1.9, .7, .5, .012), (161.3, 2.5, .6, -.5, .012), (161.9, 1.6, .2, 1.1, .012), (162.1, 2.3, .8, -.2, .012), (162.5, 1.6, .3, .6, .012), (161.7, 2.8, .2, .7, .01), (162.5, 2.9, .5, .7, .01))])
floor(bordes, ('Ground', '57534c', 'plain'), roto.intersection(paso.buffer(-.02)), bajo, NORTE, .009, paso)
scene.riser(bordes, KERB, raso.boundary.intersection(road.buffer(.03)), lambda x, z: calzada(x, z)-.03, bajo, .6)
scene.riser(bordes, KERB, raso.boundary.difference(merge(road, land.difference(raso)).buffer(.03)), lambda x, z: ground(x, z)-.1, lambda x, z: bajo(x, z)-.005, .6)
canto = bordillo.buffer(.09, cap_style='flat').intersection(land)


def lomo(x, z):
    return acera(x, z)+.02+.1*smooth((NORTE.distance(Point(x, z))-3.6)/1.2)


floor(bordes, KERB, canto, lomo, NORTE, 0, canto)
scene.riser(bordes, KERB, canto.boundary, lambda x, z: bajo(x, z)-.03, lomo, .6)
ring = left.intersection(road.buffer(.17))
curb = left.boundary.intersection(road.buffer(.03)).difference(ramp_area.buffer(.01))
paintzones = [(WORN, cut(6, 14, 0, 20, AQ).intersection(zone(1, 142, 160, 5, 22))), (YELLOW, zone(1, 603, 645, 4, 12)), (YELLOW, zone(1, 197, 232, 4, 20)), (WORN, zone(1, 327, 347, 4, 12)), (YELLOW, zone(1, 690, 704, 4, 12)),
              (YELLOW, zone(-1, 226, 236, 4, 20)), (YELLOW, zone(-1, 636, 646, 4, 20)), (WORN, zone(1, 260, 284, 4, 12)),
              (YELLOW, island.buffer(.3)), (WORN, ramp_area.buffer(1.6)),
              (YELLOW, merge(*[zone(k, s-w/2-3.2, s+w/2+3.2, 4, 12) for i, (k, s, w) in enumerate(MAPPED+SEEN) if i % 3]))]
todo, face = ring, curb
for color, area in [*paintzones, (KERB, scene.frame.buffer(30))]:
    floor(bordes, color, todo.intersection(area))
    scene.riser(bordes, color, face.intersection(area), lambda x, z: calzada(x, z)-.03, acera, 5)
    todo, face = todo.difference(area), face.difference(area)
left = left.difference(ring)
for k, v, shape in ramps:
    def slope(x, z, v=v):
        t = (L.distance(Point(x, z))-v)/DEEP
        return ground(x, z)+ROAD+.02+(WALK-ROAD-.02)*min(1, max(0, t))
    floor(bordes, APRON, shape, slope)
    foot = shape.boundary.intersection(road.buffer(.03))
    scene.riser(bordes, APRON, foot, lambda x, z: calzada(x, z)-.03, slope, 5)
    scene.riser(bordes, KERB, shape.boundary.difference(foot.buffer(.03)), lambda x, z: slope(x, z)-.01, acera, 5)

def entrance(x, z):
    t = min(1, max(0, (AQ.distance(Point(x, z))-AQ_HALF)/AQ_DEEP))
    return (ground(x, z)+ROAD+.02)*(1-t)+acera(x, z)*t


floor(bordes, APRON, entrada, entrance, AQ)
foot = entrada.boundary.intersection(road.buffer(.03))
scene.riser(bordes, APRON, foot, lambda x, z: calzada(x, z)-.03, entrance, 5)
scene.riser(bordes, KERB, entrada.boundary.difference(foot.buffer(.03)).intersection(SEAM.buffer(-.03)), lambda x, z: entrance(x, z)-.01, acera, 1)

# Raised beds with painted edges -----------------------------------------------------
aceras = scene.part('Suelo', 'Near Aceras')
jardin = scene.part('Jardines', 'Near Jardineras')
macizos = scene.part('Jardines', 'Near Setos y macizos')
holes, lawns, fills = [], [], []


def bed(shape, rim=YELLOW, high=.24, fill=LAWN, wide=.15):
    """Kerbed planting bed standing on the paving. Returns its soil."""
    global left
    shape = merge(*[g for g in polygons(shape.intersection(left).difference(merge(drive_area, *holes))) if g.area > .7])
    if shape.is_empty:
        return shape
    inner = shape.buffer(-wide, join_style='mitre')

    def top(x, z):
        return acera(x, z)+high
    floor(jardin, rim, shape.difference(inner), top)
    floor(jardin, fill, inner, acera, offset=high-.05)
    scene.riser(jardin, rim, shape.boundary, lambda x, z: acera(x, z)-.02, top, 5)
    scene.riser(jardin, rim, inner.boundary, lambda x, z: top(x, z)-.06, top, 5)
    holes.append(shape)
    left = left.difference(shape)
    if fill in (LAWN, DRY):
        lawns.append((inner, high-.05))
    return inner


GREY = ('Ground', '9b978d', 'plain')
# Beds on the south-east side: four round trees and the transformer, then palms at each plot.
B = {}
for name, k, s0, s1, v0, v1, *style in (
        ('trafo', 1, 188.6, 192.2, 10, 13.2), ('r1', 1, 182, 187.6, 10.2, 12), ('r2', 1, 175.6, 181, 10.2, 12), ('r3', 1, 169.4, 174.6, 10.2, 12.2),
        ('gas', 1, 31.5, 35, 9.6, 11.6, GREY, .3), ('clock', 1, 73, 79, 10.2, 12.4), ('roof1', 1, 127, 140, 11, 13.4, GREY, .2), ('roof2', 1, 142, 149.5, 11, 14, GREY, .2),
        ('p1', 1, 200, 205.6, 13.2, 14.9), ('p2', 1, 207, 212.6, 13.2, 14.9), ('p3', 1, 214, 219.6, 13.2, 14.9), ('p4', 1, 221, 226.5, 13.2, 14.9),
        ('c1', 1, 250, 259, 9.5, 10.5), ('c2', 1, 261, 270, 9.5, 11), ('c3', 1, 271.5, 281, 9.5, 11),
        ('rent1', 1, 446, 453, 10.4, 12.6), ('bct', 1, 478, 482.8, 8.9, 14.4, GREY, .24, SOIL), ('kfc', 1, 466, 468.3, 9.6, 14),
        ('bct2', 1, 489.5, 496.5, 11.4, 13, GREY, .24), ('hedge5', 1, 511.5, 525, 11, 12.9, GREY, .35, SOIL), ('sb', 1, 636.5, 641.5, 14, 18.5, GREY, .25),
        ('ny', 1, 716, 728, 12.3, 14, GREY, .3, SOIL), ('ny2', 1, 700.5, 708, 13, 15, GREY, .3),
        ('v1', -1, 167, 170.5, 10.4, 14), ('v2', -1, 178.5, 186, 10.2, 12), ('mambo', -1, 213.5, 217, 9.6, 12.5),
        ('t1', -1, 240.2, 246.8, 10.3, 12.6, GREY, .32, SOIL), ('t2', -1, 258.5, 266.5, 10.3, 12.4, GREY, .32, SOIL), ('sol', -1, 276, 292, 10.5, 12.3, GREY, .18, DRY),
        ('sign', -1, 325.2, 332, 11, 16.5, GREY, .16), ('q1', -1, 340, 355.5, 11, 12.4, GREY, .2), ('q2', -1, 364.6, 382.5, 11, 12.4, GREY, .2),
        ('g1', -1, 396.4, 413.5, 9.5, 11.3), ('g2', -1, 415, 441, 9.5, 11.6, GREY, .15), ('a1', -1, 482, 484.8, 10.4, 17, GREY, .2, DRY),
        ('w1', -1, 550, 562, 10.4, 11), ('k1', -1, 577.5, 594, 10.3, 10.9), ('stg', -1, 602, 634, 11, 12.2, GREY, .25), ('koh', -1, 672, 693, 10.8, 11.6, GREY, .3),
        ('koh2', -1, 704, 720, 10.8, 11.8, GREY, .3)):
    B[name] = bed(zone(k, s0, s1, v0, v1), *style)
# Grass island between the two arms of Calle José de la Cruz Herrera.
isla = bed(island.difference(merge(road, link.buffer(1.05))).buffer(-.3, join_style='mitre'), GREY, .2, LAWN, .2)
stop = lambda k, s, v, w=1.9: zone(k, s-w/2, s+w/2, v, v+.16)  # noqa: E731
topes = merge(*[stop(1, s, 15.9) for s in (*range(200, 228, 3),)], *[stop(1, s, 24) for s in range(253, 292, 3)],
              *[stop(-1, s, 15.4) for s in range(551, 564, 3)], *[stop(-1, s, 20.2) for s in range(343, 384, 3)], *[stop(1, s, 24.6) for s in range(400, 433, 3)],
              *[stop(1, s, 27) for s in range(609, 634, 3)]).intersection(left).difference(merge(*holes).buffer(.1))
floor(jardin, YELLOW, topes, acera, offset=.13)
scene.riser(jardin, YELLOW, topes.boundary, lambda x, z: acera(x, z)-.01, lambda x, z: acera(x, z)+.13, 5)

# Sidewalks, verges and yards ----------------------------------------------------------
def take(color, area, line=L, part=aceras):
    global left
    # A 0.1 mm grid keeps hundreds of overlays robust.
    shape = merge(*polygons(left.intersection(area, grid_size=1e-4)))
    floor(part, color, shape, acera, line)
    left = merge(*polygons(left.difference(area, grid_size=1e-4)))
    return shape


take(BLUE, merge(zone(1, 639.6, 642.9, 6.8, 8.9)))
take(('Ground', 'c29b3a', 'tactile'), merge(zone(-1, 636.6, 637.5, 6.9, 10.4), zone(1, 326.5, 346, 7.15, 7.5)))
take(APRON, drive_area)
corners = merge(*[a[4].buffer(3.2, cap_style='flat') for a in arms]).difference(cut(-9.5, 9.5, 0, END))
take(DRY, link.buffer(1.1).intersection(cut(12, 44, 655, 690)).difference(island), LINK)
for line, half, *_ in arms:
    take(WALKS[2 if half > 4 else 0], line.buffer(half+2.4, cap_style='flat').difference(cut(-9, 9, 0, END)), line)
take(WALKS[3], merge(link.buffer(3.4), island))
for i, (k, s0, s1, back, edge, green, tone, yard) in enumerate(PLOTS):
    if green:
        v = HALF+green
        # Driveway flares and paths leave the verge in separate lengths.
        turf = zone(k, s0, s1, HALF-1, v).difference(merge(drive_area.buffer(.5), junctions.buffer(1)))
        if s0 == 442:
            turf = turf.difference(zone(k, 455, 456.6, 5, 12))
        shape = take(LAWN if i % 3 else DRY, turf)
        lawns.append((shape, 0))
    s = s0
    while s < s1:                                          # the walk changes from pour to pour
        size = min(s1-s, rng.choice((7.5, 12, 18, 24)))
        color = WALKS[tone] if rng.random() < .68 else rng.choice(WALKS)
        for u in range(int(size//6)):
            if rng.random() < .33:                         # single replaced panels
                a = s+rng.uniform(.5, size-2)
                n = rng.choice((1, 1.5, 3))
                lo = HALF+green+rng.choice((.2, .9))
                if edge-lo > .5:
                    take(rng.choice(WALKS), zone(k, a, a+n, lo, min(edge, lo+1.5)))
        take(color, zone(k, s, s+size, 4, edge))
        s += size
    if yard is not LAWN and back-edge > 7 and yard[2] != 'paver':
        for _ in range(int((s1-s0)/9)):                    # resurfaced areas in the yards
            a, b = rng.uniform(s0, s1-4), rng.uniform(edge+1, back-4)
            take(rng.choice((YARDS[0], YARDS[2], COURT, ('Ground', '7f7c76', 'asphalt'))), zone(k, a, a+rng.uniform(2, 6), b, b+rng.uniform(1.5, 4)))
    shape = take(yard, zone(k, s0, s1, 4, back+.1))
    if yard is LAWN:
        lawns.append((shape, 0))
take(WALKS[1], scene.frame.buffer(30))

# Raised drive behind its black wall.
rampa = scene.part('Suelo', 'Near Rampa elevada')
floor(rampa, YARDS[2], deck_area, deck)
scene.riser(rampa, ('Ground', '3f3e3d', 'plain'), deck_area.boundary, lambda x, z: acera(x, z)-.05, deck, 4)
muro = scene.part('Mobiliario', 'Near Muros y cercas')
DARK, STEEL, PALE = ('Metal', '2f3235'), ('Metal', 'a5aaab'), ('Concrete', 'd5d2c8')


def wall(k, s0, s1, v, high, wide=.18, color=PALE, base=acera, drop=.1):
    """Low wall in lengths that follow the grade."""
    n = max(1, round((s1-s0)/4))
    for i in range(n):
        p, q = (at(s0+(s1-s0)*(i+j)/n, k*v) for j in (0, 1))
        a = axis_of(p, q)
        corners = [shift(c, a, 0, w) for c, w in ((p, -wide/2), (q, -wide/2), (q, wide/2), (p, wide/2))]
        muro.solid(color, [(*c, base(*c)-drop) for c in corners], [(*c, base(*c)+high) for c in corners], foot=False)


def axis_of(p, q):
    d = ((q[0]-p[0])**2+(q[1]-p[1])**2)**.5
    return (q[0]-p[0])/d, (q[1]-p[1])/d


def rail(k, s0, s1, v, low, high, color=STEEL, bars=3, step=2.4, r=.022, base=acera):
    """Posts and horizontal rails."""
    n = max(1, round((s1-s0)/step))
    marks = [at(s0+(s1-s0)*i/n, k*v) for i in range(n+1)]
    for x, z, a in marks:
        muro.bar(color, (x, z), a, .05, .05, base(x, z)+low-.02, base(x, z)+high)
    for (x, z, _), (u, w, _) in zip(marks, marks[1:]):
        for j in range(bars):
            t = low+(high-low)*(j+1)/bars-.03
            p, q = (x, z, base(x, z)+t), (u, w, base(u, w)+t)
            a = axis_of(p, q)
            c = [shift(g[:2], a, 0, d) for g, d in ((p, -r), (q, -r), (q, r), (p, r))]
            y = (p[2], q[2], q[2], p[2])
            muro.solid(color, [(*g, h-r) for g, h in zip(c, y)], [(*g, h+r) for g, h in zip(c, y)])


BLACK = ('Concrete', '383735')
wall(1, 534, 595, 10.5, .28, .2, BLACK, deck, .9)
rail(1, 534, 595, 10.5, .28, 1.05, base=deck)
wall(-1, 92, 139, 11.5, .85, .22)                            # white plinth under the tallest tower
wall(-1, 1.5, 8.6, 11.7, 1.3, .18, ('Concrete', '4a4945'))
rail(-1, 1.5, 8.6, 11.7, 1.3, 2.6, ('Metal', '6d7173'), 4)
wall(-1, 443, 472, 11.45, 1.15, .4, ('Concrete', '6a655c'))  # stone wall and fence of the yellow house
rail(-1, 443, 472, 11.45, 1.15, 2.7, DARK, 2, .32, .02)
wall(1, 348, 377, 12.6, .6, .18, ('Concrete', '5d86a8'))
rail(1, 348, 377, 12.6, .6, 2.1, ('Metal', '7a7f80'), 3, 2.9)
wall(1, 328.5, 347, 13.2, .6, .18, ('Concrete', 'c9cbc6'))
wall(-1, 672, 695.4, 12, .95, .2)
wall(-1, 702.7, 721.8, 12, .95, .2)
for v0, v1, high in ((13, 17, .7), (17, 21, 1), (21, 25.6, 1.3)):      # stepped wall beside the showroom drive
    (x0, z0, a), (x1, z1, _) = at(434, v0), at(434, v1)
    muro.bar(('Concrete', 'a9b3ba'), ((x0+x1)/2, (z0+z1)/2), (-a[1], a[0]), v1-v0, .2,
              acera(x0, z0)-.1, acera(x0, z0)+high)
wall(-1, 499, 511, 13.2, .75, .25, ('Concrete', '4f7fb0'))
for i, s in enumerate(range(506, 519, 3)):                    # yellow and white rail at the blue building
    x, z, a = at(s, -10.3)
    muro.bar(('Concrete', 'd9a521'), (x, z), a, .22, .22, acera(x, z)-.05, acera(x, z)+1.05)
for t in (.35, .72):
    p, q = at(506, -10.3), at(518, -10.3)
    muro.solid(PALE, [(*shift(c, p[2], 0, w), acera(*c[:2])+t) for c, w in ((p, -.05), (q, -.05), (q, .05), (p, .05))],
               [(*shift(c, p[2], 0, w), acera(*c[:2])+t+.14) for c, w in ((p, -.05), (q, -.05), (q, .05), (p, .05))])
rail(1, 36.5, 47, 9.9, .05, .95, ('Metal', '3a3d3f'), 2, 1.7)   # terrace rail
rail(1, 486, 497, 14.6, .05, 1, STEEL, 3, 1.8)
yellow_post = ('Metal', 'd6a52c')


def post(k, s, v, color=yellow_post, high=.95, r=.055):
    x, z, a = at(s, k*v)
    muro.post(color, (x, z), (x, z), acera(x, z)-.05, acera(x, z)+high, r, r, 6, foot=False)


for s in range(284, 293, 3):
    post(-1, s, 10.3)
for s0, s1, k, v in ((552, 563, -1, 15), (572, 577, -1, 11.4), (442.5, 444.5, 1, 12.5), (197.6, 199, 1, 15)):
    for s in (s0, s1):
        post(k, s, v)
for s in (104, 105.6, 107.2, 108.8):
    post(1, s, 10.9, DARK, .8)

# Parking bay lines in the empty courts.
bays = scene.part('Suelo', 'Near Líneas de estacionamiento')
open_floor = land.difference(merge(deck_area, drive_area, ramp_area, topes, *holes).buffer(.06))
for k, s0, s1, v0, v1, step, lean, color in (
        (1, 606, 634, 17.5, 23.5, 2.8, 1.2, WHITE), (1, 606, 634, 10.6, 15, 2.8, -1, WHITE), (-1, 62, 88, 9.6, 14, 2.9, 1.1, ('Ground', 'cfa23a', 'plain')),
        (1, 252, 290, 18.6, 23.9, 2.7, 0, WHITE), (1, 400, 432, 19.5, 24.5, 2.7, 0, FADED), (-1, 200, 226, 13, 18, 2.7, 0, WHITE),
        (-1, 343, 384, 16.2, 20.2, 2.7, 0, FADED), (1, 665, 692, 15, 19.5, 2.9, 1.4, ('Ground', 'cfa23a', 'plain')), (-1, 551, 563, 11.5, 15.3, 2.6, 0, FADED),
        (-1, 674, 716, 15.5, 20.5, 2.8, 0, WHITE), (1, 49, 81, 20, 25, 2.7, 0, FADED), (-1, 578, 596, 11.8, 15, 2.8, 1.3, FADED)):
    s = s0
    while s <= s1:
        p, q = at(s, k*v0), at(s+lean, k*v1)
        mark = LineString([p[:2], q[:2]]).buffer(.05, cap_style='flat')
        if open_floor.contains(mark):
            floor(bays, color, mark, acera, L, .012)
        s += step
for s in range(97, 140, 5):                                  # pale joints in the dark plaza of the tower
    floor(bays, FADED, zone(-1, s, s+.09, 11.7, 17).intersection(open_floor), acera, L, .012)

# Bank down to the terrain behind open edges -------------------------------------------
plate = merge(land, road)
outside = merge(walls, uruguay.buffer(2), far).buffer(.02)
service = merge(*[line.buffer(w/2+.4) for ref, w, line in scene.roads if scene.data.get(ref, {}).get('tags', {}).get('highway') == 'service'])
ribbons = merge(*[line.buffer(w/2+.02, cap_style='flat') for ref, w, line in scene.roads
                  if scene.data.get(ref, {}).get('tags', {}).get('highway') != 'service' and ref not in scene.plan['streets']])
beyond = merge(*[line.buffer(half+2.5, cap_style='flat') for line, half, *_ in arms[:2]]).difference(SEAM)    # Aquilino goes on here
seguida = merge(*[Polygon([jch(*q) for q in ring_]) for ring_ in (((84, -4.3), (108.2, -4.3), (108.2, -8.5), (84, -8.5)), ((163.5, 1), (167, 1), (167, 8), (163.5, 8)))])    # the floor of José de la Cruz Herrera lies here
bank = plate.buffer(1.6, join_style='mitre').difference(merge(plate, outside, ribbons, beyond, seguida, SOHO)).intersection(scene.frame.buffer(12))
banks = scene.part('Suelo', 'Near Taludes')


def fall(x, z):
    return ground(x, z)-.06+(WALK+.04)*max(0, 1-plate.distance(Point(x, z))/1.6)


floor(banks, APRON, bank.intersection(service), fall)
floor(banks, LAWN, bank.difference(service), fall)
edge = land.boundary.difference(merge(bank, road, outside, raso).buffer(.05))
scene.riser(banks, KERB, edge, lambda x, z: ground(x, z)-.1, lambda x, z: acera(x, z)-.01, 5)
scene.riser(banks, ASPHALT, road.boundary.difference(merge(land, ribbons, outside, bank).buffer(.06)), lambda x, z: ground(x, z)-.05, lambda x, z: calzada(x, z)-.01, 5)

# Plain underlay for the middle and far levels.
# Ground floors are often set back under the mapped outline: the floor runs on below them.
below = land.buffer(9).intersection(walls.buffer(.03)).difference(merge(land, road, uruguay))
floor(scene.part('Suelo', 'Near Pisos bajo voladizos'), ('Ground', '8f8b83', 'slab'), below, acera, L, -.03)
grass = merge(*[a for a, _ in lawns]).buffer(0)
layers = ((('Ground', '5f5e5c', 'plain'), merge(road, ramp_area, raso).difference(losa), lambda x, z: ground(x, z)+ROAD),
          (('Ground', '8b867d', 'plain'), losa, lambda x, z: ground(x, z)+ROAD),
          (('Ground', '98938a', 'plain'), merge(land.difference(merge(ramp_area, grass, raso)), below), acera),
          (('Ground', LAWN[1], 'plain'), grass.intersection(land), acera))
for name, size, drop in (('Mid Base', 10, -.07), ('Base lejana', 15, -.22)):
    under = scene.part('Suelo', name)
    for color, shape, height in layers:
        scene.sheet(under, color, shape.simplify(.08 if size < 15 else .3), height, None, offset=drop, size=size)

# Planting -----------------------------------------------------------------------------
clear = Clear(merge(drive_area.buffer(.6), scene.buildings.buffer(.5), road.buffer(.25)))
number = 0


def lift(x, z):
    """Ground level for a plant, on top of a bed where there is one."""
    p = Point(x, z)
    return acera(x, z)+next((h for g, h in lawns if h and g.contains(p)), .2 if any(g.contains(p) for g in holes) else 0)-.04


def plant(kind, k, s, v, r=.5, **options):
    global number
    x, z, _ = at(s, k*v)
    if not clear.take(x, z, r):
        scene.counts['omitidos'] += 1
        return
    number += 1
    kind(scene, scene.part('Arbolado', f'Near Copa {number:03}'), scene.part('Arbolado', f'Mid Tronco {number:03}'), x, z, lift(x, z), **options)
    scene.counts[kind.__name__] += 1


u = rng.uniform
# Large dark trees along the south-west stretch, and the old ones by the bus stop.
for s, v, tall in ((91, 7.9, 7.8), (97.5, 8.1, 8.8), (103, 7.8, 8.2), (112.2, 7.9, 6.6), (121, 9.7, 8.5), (94, 12.9, 6.8), (100.5, 13, 7.6), (109, 13.2, 7), (129, 12.2, 7.2), (137, 12.4, 8.4),
                   (361, 14.3, 11.5), (370, 15.6, 12.8), (381, 12.5, 11.5), (386, 15, 12.5)):
    plant(flora.broad_tree, 1, s, v, height=tall, spread=tall*u(.43, .5))
for s, v, tall in ((446.6, 8.2, 8.6), (453, 8.6, 7.4), (462.5, 8.4, 8.8), (431, 10.6, 6), (437.5, 10.5, 6.6), (227.3, 11.2, 4.6), (312, 15, 7.6)):
    plant(flora.broad_tree, -1, s, v, height=tall, spread=tall*u(.44, .5))
for s in (171.8, 178.2, 184.6):
    plant(flora.round_tree, 1, s, 11.1, height=u(3, 3.5), spread=u(1, 1.15))
for s in (341.5, 348.2, 354.4, 366, 372.6, 379.5):
    plant(flora.round_tree, -1, s, 11.7, height=u(3.9, 4.9), spread=u(1.7, 2.1), clipped=False)
for s, v in ((514.5, 12), (521, 12)):
    plant(flora.round_tree, 1, s, v, height=u(4.4, 5.2), spread=u(1.9, 2.2), clipped=False)
for s, v in ((353, 11.2), (274, 10.2), (279.5, 10.2), (291, 12)):
    plant(flora.round_tree, 1, s, v, height=u(3.8, 4.8), spread=u(1.6, 2), clipped=False)
for s in (607.5, 616.6, 625.6, 633):                         # thin saplings at the yellow kerb
    plant(flora.round_tree, 1, s, 7.65, height=u(4.5, 5.3), spread=u(1.05, 1.35), clipped=False)
for s, v, tall in ((676.5, 7.6, 4.6), (688, 7.6, 5.4), (708, 7.6, 5.2), (716, 7.6, 4.6)):
    plant(flora.round_tree, -1, s, v, height=tall, spread=tall*.3, clipped=False)
for k, s, v, tall, reach in ((1, 203, 11.3, 5.2, 2.1), (1, 213.5, 11.3, 5.6, 2.2), (1, 223.5, 11.3, 5, 2), (1, 264, 10.2, 4.6, 2.1), (1, 268.2, 10.3, 5.6, 2.3),
                             (1, 480.3, 12.6, 6.4, 2.6), (1, 479.4, 10.6, 4.6, 2.3), (1, 488.6, 7.9, 3.6, 1.9), (1, 495.6, 12.2, 4.4, 2.1),
                             (1, 145.5, 12.4, 5.4, 2.2), (1, 702.5, 14, 5.2, 2.2), (1, 706.5, 14, 4.4, 2), (1, 34, 10.6, 2.6, 1.5),
                             (-1, 168.8, 12.2, 5, 2.2), (-1, 182, 11.1, 4.2, 2), (-1, 243.2, 11.4, 9.6, 2.4), (-1, 262.6, 11.3, 10.2, 2.4), (-1, 330.6, 15.2, 4.4, 2.2),
                             (-1, 418.6, 10.5, 6.2, 2.4), (-1, 420.6, 10.9, 5.2, 2.2), (-1, 606, 8.1, 3.4, 1.9), (-1, 613.5, 8.1, 3.7, 1.9), (-1, 622, 8.1, 3.3, 1.8),
                             (-1, 630, 11.6, 3.8, 1.9), (-1, 639.5, 13.4, 4.2, 2)):
    plant(flora.palm, k, s, v, .35, height=tall*u(.93, 1.07), reach=reach, fronds=13)


def hedge(k, s0, s1, v, wide, high, base=.2, loose=False):
    line = [at(s0+(s1-s0)*i/max(1, round((s1-s0)/8)), k*v)[:2] for i in range(max(1, round((s1-s0)/8))+1)]
    flora.hedge(scene, macizos, line, lambda x, z: acera(x, z)+base-.05, wide, high, loose)


hedge(-1, 397, 413, 10.45, 1.2, 1)
hedge(-1, 422.6, 440.4, 10.7, 1.1, .95)
hedge(-1, 240.7, 246.3, 11.45, 1.7, .95, .32, True)
hedge(-1, 259, 266, 11.9, .8, .85, .32, True)
hedge(-1, 326, 331.4, 12, .6, .45)
hedge(-1, 341, 354.6, 11.7, .8, .6)
hedge(-1, 365.5, 381.6, 11.7, .8, .6)
hedge(-1, 603, 633, 11.6, .7, .6, .25)
hedge(-1, 672.6, 692.4, 11.2, .5, .7, .3)
hedge(-1, 704.6, 719.4, 11.3, .6, .7, .3)
hedge(1, 128, 139.6, 12.7, .9, 1.5)
hedge(1, 637, 641, 15, 1.3, .7, .25, True)
hedge(1, 512, 524.6, 12, 1.3, 1.2, .35, True)
hedge(1, 716.6, 727.5, 13.2, 1.2, .8, .3)
for name, n, size in (('bct', 9, 1.5), ('sol', 7, .6), ('a1', 6, .8), ('sign', 5, .7), ('koh2', 2, .7), ('kfc', 2, .7), ('roof2', 4, .9), ('rent1', 2, .6),
                      ('g2', 3, .8), ('mambo', 3, .8), ('v1', 4, .9), ('sb', 3, .8), ('ny2', 3, .8), ('c2', 3, .7), ('gas', 2, .7), ('bct2', 4, .7), ('v2', 3, .7)):
    for g in polygons(B[name].buffer(-.25)):
        west, north, east, south = g.bounds
        for _ in range(n*3):
            x, z = u(west, east), u(north, south)
            if g.contains(Point(x, z)) and n > 0 and clear.take(x, z, size*.3):
                n -= 1
                if rng.random() < .25:
                    flora.heliconia(scene, macizos, x, z, lift(x, z), size*1.2)
                else:
                    flora.shrub(scene, macizos, x, z, lift(x, z), size*u(.8, 1.25))
for s, v in ((607.5, 7.65), (616.6, 7.65), (633, 7.65), (488.6, 7.9), (493.5, 7.9)):
    x, z, _ = at(s, v)
    flora.shrub(scene, macizos, x+.3, z+.2, acera(x, z), .75)
for x, z, size in ((484.2, -8.6, .8), (486, -7.6, .5), (503, -8.4, .6), (656, -8, .7)):
    x, z, _ = at(x, z)
    flora.shrub(scene, macizos, x, z, acera(x, z), size)
# Undergrowth below the big trees, in front of the covered parking.
for s in (90.5, 93, 96, 99.2, 102, 105, 108, 111.5, 122.5, 124):
    x, z, _ = at(s, u(11.4, 12.4))
    if land.contains(Point(x, z)) and not drive_area.buffer(.5).contains(Point(x, z)):
        flora.shrub(scene, macizos, x, z, acera(x, z), u(.8, 1.5))
# Yellow blossom on the small tree by the white wall.
x, z, _ = at(676.5, -7.6)
for i in range(34):
    n = flora.heading(u(0, 2*pi), u(-.3, 1.2))
    c = x+n[0]*1.75, z+n[1]*1.75, acera(x, z)+2.9+n[2]*1.35
    flora.card(macizos, ('Foliage', rng.choice(('d9b62c', 'e6c53c', 'b9a63a')), 'leaf'), rng, c, n, u(.35, .6))
for shape, h in lawns:
    flora.tufts(scene, macizos, shape.buffer(-.12), lambda x, z, h=h: acera(x, z)+h-.01, .7 if shape.area < 60 else .45, .14)

# Poles, wires and lights --------------------------------------------------------------
cables = scene.part('Mobiliario', 'Near Cables aéreos')
muebles = scene.part('Mobiliario', 'Near Mobiliario')
taken = Clear(merge(drive_area.buffer(.15), scene.buildings.buffer(.3), road.buffer(.2)))
for x, z, r in clear.spots:
    taken.add(x, z, min(r, .45))
for s, v in ((549.6, 11.6), (549.6, 13.4), (549.8, 15)):      # teal wheel blocks by the laboratory
    x, z, a = at(s, -v)
    muebles.bar(('Concrete', '3f9aa8'), (x, z), (-a[1], a[0]), 1.5, .4, acera(x, z)-.05, acera(x, z)+.45)
CONCRETE, DULL = ('Concrete', 'a29e94'), ('Metal', '8b9092')


def spot(s, v, r=.35):
    """Nearest free place along the kerb."""
    for t in (0, .9, -.9, 1.8, -1.8, 2.8, -2.8, 4, -4, 5.5, -5.5):
        x, z, a = at(s+t, v)
        if land.contains(Point(x, z)) and taken.take(x, z, r):
            return x, z, a
    scene.counts['sin sitio'] += 1
    return None


def pole(s, v, high, trafos, base, wood):
    place = spot(s, v)
    if not place:
        return None
    x, z, a = place
    h = acera(x, z)
    part = scene.part('Mobiliario', f"Mid Poste {scene.counts['postes']+1:02}")
    scene.counts['postes'] += 1
    tone = ('Concrete', '6b5a48') if wood else CONCRETE
    part.post(tone, (x, z), (x, z), h-.1, h+high, .19, .12, 8, foot=False)
    for w, size in ((high-.5, 1.1), (high-1.4, .8)):
        part.bar(('Concrete', '565149'), shift((x, z), a, .16), (-a[1], a[0]), size*2, .1, h+w, h+w+.11)
    f = kit.Local(muebles, x, z, h, a)
    for w, size in ((high-.39, .95), (high-1.29, .66)):
        for t in (-size, size):
            f.box(('Concrete', 'd0cdc4'), .11, .21, t-.05, t+.05, w, w+.16)
    if base == 'block':
        f.box(('Concrete', '8d8a81'), -.45, .45, -.38, .38, -.05, .62)
    elif base == 'yellow':
        f.box(PLASTIC, -.32, .32, -.32, .32, -.05, .85)
    for i in range(trafos):
        t = (-.5, .5, 0)[i]
        part.post(DULL, shift((x, z), a, -.34 if i < 2 else .4, t), shift((x, z), a, -.34 if i < 2 else .4, t), h+high-3.2, h+high-2.2, .25, .25, 8)
    # Grey conduit up the shaft, and a coil of spare cable.
    f.box(DULL, .17, .24, -.04, .04, 0, 6.2)
    if rng.random() < .55:
        ring = [(*shift((x, z), a, .32, .36*cos(tau*i/9)), h+6.7+.36*sin(tau*i/9)) for i in range(10)]
        muebles.tube(('Metal', '1c1d1e'), ring, .035, 3)
    return x, z, h, high, a


POLES = [[(s, v, high, t, b, w) for s, v, high, t, b, w in row] for row in (
    ((27.5, 9.3, 11, 3, 0, 0), (62, 9.2, 10.6, 0, 0, 0), (87.5, 9.2, 10.8, 1, 0, 1), (110.4, 8, 10.6, 2, 'block', 0), (140.5, 9.3, 10.6, 0, 0, 1),
     (167.5, 8.6, 11, 1, 0, 0), (197.8, 8.7, 10.8, 1, 'yellow', 1), (229, 9, 10.6, 0, 0, 0), (242.6, 8.7, 11.2, 2, 'block', 0), (263.5, 8.5, 10.8, 2, 0, 0),
     (292, 8.8, 10.8, 1, 0, 0), (322.2, 8.6, 11.4, 1, 'block', 0), (350, 9, 11, 0, 0, 1), (379, 8.6, 10.8, 1, 0, 0), (398.4, 8.4, 11, 1, 0, 0),
     (432, 8.4, 10.8, 0, 0, 1), (462.5, 8.6, 10.8, 1, 0, 0), (479.6, 8.3, 11, 3, 'block', 0), (508, 8.9, 10.8, 1, 0, 0)),
    ((57.4, 8.3, 10.8, 3, 0, 0), (91.5, 8, 10.6, 0, 0, 0), (126, 8, 10.8, 0, 0, 1), (166, 8.3, 10.8, 1, 0, 0), (199, 8.2, 10.8, 1, 0, 0), (230, 8.6, 11, 1, 0, 1)),
    ((443, 7.7, 10.6, 0, 0, 1), (484.5, 8.3, 11.2, 2, 'yellow', 0), (512.5, 8.5, 11, 1, 0, 0), (545.2, 8.4, 11.2, 2, 'block', 0), (576, 8.2, 10.8, 0, 0, 0),
     (601, 8.3, 11.4, 1, 0, 1), (635, 8.6, 11.4, 2, 0, 1), (656.5, 8.6, 11.4, 1, 'yellow', 0), (690.5, 8.9, 11, 1, 0, 0), (722, 8.4, 10.8, 1, 0, 1)))]
BLACKWIRE = ('Metal', '1d1f21')
for side, row in zip((1, -1, -1), POLES):
    row = [p for p in (pole(s, side*v, *more) for s, v, *more in row) if p]
    for (x, z, h, t, a), (p, q, g, w, b) in zip(row, row[1:]):
        for off in (-.95, 0, .95):
            kit.wires(cables, [(*shift((x, z), a, .16, off), h+t-.2), (*shift((p, q), b, .16, off), g+w-.2)], u(.35, .5), .012, BLACKWIRE)
        for off in (-.66, .66):
            kit.wires(cables, [(*shift((x, z), a, .16, off), h+t-1.12), (*shift((p, q), b, .16, off), g+w-1.12)], u(.45, .6), .013, BLACKWIRE)
        for _ in range(8 if side > 0 else 6):                 # telephone bundle, never quite parallel
            lo, off = u(5.9, 7.3), rng.choice((-.14, .14))
            kit.wires(cables, [(*shift((x, z), a, 0, off), h+lo), (*shift((p, q), b, 0, off), g+lo+u(-.15, .15))], u(.5, 1.1), rng.choice((.014, .02, .03)), BLACKWIRE)
for s in (167.5, 322.2, 479.6):                               # service drops across the street
    for w in (7.6, 7.9, 9):
        p, q = at(s, 8.6), at(s+6, -9)
        kit.wires(cables, [(p[0], p[1], acera(*p[:2])+w), (q[0], q[1], acera(*q[:2])+w+.3)], .5, .013, BLACKWIRE)
for side, v, marks in ((-1, 8.1, (30, 79, 112, 146, 182, 214, 250, 288, 326, 358, 384, 412, 470, 503, 551, 589, 620, 670, 706, 734)),
                       (1, 8.3, (74, 130, 181, 212, 276, 306, 414, 452, 528, 562, 612, 682, 720))):
    for s in marks:
        place = spot(s, side*v)
        if place:
            x, z, a = place
            part = scene.part('Mobiliario', f"Mid Luminaria {scene.counts['luminarias']+1:02}")
            kit.light_pole(part, x, z, acera(x, z), a if side < 0 else (-a[0], -a[1]), height=9.4)
            scene.counts['luminarias'] += 1


def signal(s, v, reach, face, across=False):
    """Mast arm of either hand. face: 1 looks at traffic that runs with the street."""
    place = spot(s, v)
    if not place:
        return
    x, z, a = place
    scene.counts['semáforos'] += 1
    a = (a[0]*face, a[1]*face)
    if across:
        a = (-a[1], a[0])
    part = scene.part('Mobiliario', f"Mid Semáforo {scene.counts['semáforos']}")
    f, k = kit.Local(part, x, z, acera(x, z), a), 1 if reach > 0 else -1
    f.box(CONCRETE, -.3, .3, -.3, .3, -.05, .08)
    f.bend(('Metal', 'b2b8b8'), [(0, .05), (0, 3.9), (k*.3, 5.2), (k*1.1, 6), (k*2.4, 6.35), (reach, 6.45)], [.13, .11, .1, .085, .07, .05], 6)
    kit._head(f, reach+.1*k, 5.75)
    kit._head(f, reach*.55, 5.6)
    kit._head(f, .28*k, 2.75)


signal(170, 7.9, -5.4, 1)
signal(166.5, -7.9, 5.4, 1)
signal(655.8, -7.9, 5.4, 1)
signal(657, 7.8, -4.6, 1)
signal(640.8, -8, 5, 1, True)
signal(148.8, 8, 5, -1, True)


def put(s, v, item, r=.5, turn=0, **options):
    place = spot(s, v, r)
    if place:
        x, z, a = place
        a = [a, (-a[1], a[0]), (-a[0], -a[1]), (a[1], -a[0])][turn]
        item(muebles, x, z, acera(x, z)+.004, a, **options)


# Blank panels ---------------------------------------------------------------------------
def mupi(part, x, z, h, a, color='c9d2d6', high=2.5, wide=1.25):
    """Free-standing advertising panel across the walk, both faces blank."""
    f = kit.Local(part, x, z, h, a)
    f.box(CONCRETE, -.16, .16, -wide*.36, wide*.36, 0, .22)
    f.box(DARK, -.11, .11, -wide/2, wide/2, .22, .22+high, foot=True)
    for k, n in ((-1, '-u'), (1, '+u')):
        f.panel(('Metal', color), n, k*.123, -wide/2+.08, wide/2-.08, .36, .1+high)


def billboard(part, x, z, h, a, color='8d958f', wide=7, low=2.6, high=3.4, posts=2, back='5f6462'):
    f = kit.Local(part, x, z, h, a)
    for i in range(posts):
        t = (i-(posts-1)/2)*wide*.62
        f.box(DARK, t-.09, t+.09, -.09, .09, -.8, low+.2)
    f.box(('Metal', back), -wide/2, wide/2, -.13, .13, low, low+high, foot=True)
    for k, n in ((-1, '-v'), (1, '+v')):
        f.panel(('Metal', color), n, k*.143, -wide/2+.12, wide/2-.12, low+.12, low+high-.12)
        for t in (-wide/6, wide/6):
            f.panel(('Metal', back), n, k*.155, t-.02, t+.02, low+.12, low+high-.12)


def big(name, s, v, item, *args, turn=0, **options):
    """Tall pieces stay in the middle level."""
    x, z, a = at(s, v)
    a = [a, (-a[1], a[0]), (-a[0], -a[1])][turn]
    taken.add(x, z, .8)
    item(scene.part('Mobiliario', 'Mid '+name), x, z, acera(x, z), a, *args, **options)


for s, v, c in ((125, 7.95, '7a4aa0'), (226.3, 8.4, 'a8503a'), (257.8, 8.3, 'd6dad6'), (420, -8.2, '2f6cb8'), (236.5, 9.4, '2c65a8'), (351, 8.4, '9bb0bd'),
                (604.5, 8.6, 'b9c4c8'), (709, 9.2, '5d8f7d')):
    put(s, v, mupi, .6, color=c)
big('Valla 1', 334.5, 14.8, billboard, '949b95')
big('Valla 2', 342.5, 14.8, billboard, 'a8ada6', 5)
big('Valla 3', 350, 15, billboard, 'b7a877', 4.6)
big('Valla 4', 4, -13.2, billboard, 'a59a89', 9, 4.4, 4.4, 3)


def totem(part, x, z, h, a):
    """Yellow cube on a navy foot."""
    f = kit.Local(part, x, z, h, a)
    f.box(('Metal', '24304e'), -1.15, 1.15, -.9, .9, 0, 2.3)
    f.box(('Metal', 'e0b02a'), -1.4, 1.4, -1.15, 1.15, 2.3, 4.6, foot=True)


def pylon(part, x, z, h, a, color='2b57a4', high=6.4, wide=1.5, stripe='d7d9d6'):
    f = kit.Local(part, x, z, h, a)
    f.box(CONCRETE, -.4, .4, -wide*.55, wide*.55, -.05, .25)
    f.box(('Metal', '565b60'), -.2, .2, -wide/2, wide/2, .25, high, foot=True)
    for k, n in ((-1, '-u'), (1, '+u')):
        f.panel(('Metal', color), n, k*.213, -wide/2+.06, wide/2-.06, high*.45, high-.08)
        f.panel(('Metal', stripe), n, k*.213, -wide/2+.06, wide/2-.06, high*.22, high*.43)


def mast(part, x, z, h, a):
    """Large double billboard on one thick column."""
    part.post(('Metal', '9ba3a8'), (x, z), (x, z), h-.1, h+9.4, .48, .42, 10, foot=False)
    f = kit.Local(part, x, z, h, a)
    f.box(PLASTIC, -.75, .75, -.75, .75, -.05, .5)
    f.box(('Metal', '6b5f58'), -.6, .6, -4, 4, 9.2, 13.4, foot=True)
    for k, n in ((-1, '-u'), (1, '+u')):
        f.panel(('Metal', 'a39c93'), n, k*.613, -3.85, 3.85, 9.35, 13.25)


def disc(part, x, z, h, a):
    """Round sign on a slim pier."""
    f = kit.Local(part, x, z, h, a)
    f.box(('Metal', '6b6f70'), -.14, .14, -.3, .3, -.05, 3.2)
    for r, c, w in ((1.05, 'b0452f', .12), (.85, 'e6e2d6', .135)):
        for k in (-1, 1):
            f.facing(('Metal', c), (k, 0, 0), *[(k*w, r*cos(tau*i/16), 4+r*sin(tau*i/16)) for i in range(16)])
    for i in range(16):
        (c0, s0), (c1, s1) = ((cos(tau*j/16)*1.05, sin(tau*j/16)*1.05) for j in (i, i+1))
        f.facing(('Metal', '8d3a2a'), (0, c0+c1, s0+s1), (-.12, c0, 4+s0), (.12, c0, 4+s0), (.12, c1, 4+s1), (-.12, c1, 4+s1))


def green_sign(part, x, z, h, a):
    """Guide sign on a bent post, blank."""
    f = kit.Local(part, x, z, h, a)
    f.bend(('Metal', '9aa09e'), [(0, -.1), (0, 5.4), (-.6, 6.1)], .09, 6)
    f.box(('Metal', '8b918f'), -.05, .05, -3.2, -.3, 5.1, 6.7, foot=True)
    f.panel(('Metal', '2f7a57'), '-u', -.063, -3.14, -.36, 5.16, 6.64)


def screen(part, x, z, h, a):
    """Tall blank screen on a dark pier."""
    f = kit.Local(part, x, z, h, a)
    f.box(DARK, -.3, .3, -.9, .9, -.05, 6.6)
    for k, n in ((-1, '-u'), (1, '+u')):
        f.panel(('Metal', 'c13a86'), n, k*.313, -.78, .78, 2.2, 6.45)


big('Tótem amarillo', 328.5, -14, totem)
big('Pilón azul', 279.5, -11.3, pylon)
big('Pilón de la estación', 33.4, 10.6, pylon, '2f4f9c', 7, 1)
big('Pilón oscuro', 414.2, -10.6, pylon, '3a3c40', 3.2, 1.5, '3a3c40')
big('Columna publicitaria', 501, -11.6, mast)
big('Disco', 76, 11.4, disc)
big('Señal verde', 306, 8.2, green_sign)
big('Pantalla', 129.5, -12.9, screen)


def shelter(part, x, z, h, a, size=9):
    """Long bus shelter: dark posts, thin curved roof, bench and glass back."""
    f = kit.Local(part, x, z, h, a)
    n = round(size/2.2)
    for i in range(n+1):
        q = -size/2+size*i/n
        for v in (-.95, .95):
            f.box(DARK, q-.04, q+.04, v-.04, v+.04, 0, 2.5-(.16 if v < 0 else 0))
    f.prism(('Metal', '4a4f52'), [(-1.25, 2.36), (1.3, 2.58), (1.3, 2.66), (0, 2.66), (-1.25, 2.46)], -size/2-.4, size/2+.4)
    for i in range(n):
        q = -size/2+size*(i+.5)/n
        f.box(('Metal', '9fb0b4'), q-size/n/2+.1, q+size/n/2-.1, .93, .97, .55, 2.1, foot=True)
        if i % 2 == 0:
            f.box(('Metal', '8d9294'), q-.85, q+.85, .3, .7, .42, .48, foot=True)
            for t in (-.6, .6):
                f.box(DARK, q+t-.03, q+t+.03, .45, .55, 0, .42, top=False)


big('Parada de Calle 50 este', 697, 10.46, shelter)           # mapped stop
x, z, a = at(189.9, 11.3)                                     # green transformer in its yellow bed
trafo = scene.part('Mobiliario', 'Near Gabinete verde')
f = kit.Local(trafo, x, z, acera(x, z)+.18, a)
GREEN, DEEP_GREEN = ('Metal', '2e4a3c'), ('Metal', '243c31')
f.box(CONCRETE, -1.1, 1.1, -.85, .85, -.03, .14)
f.box(GREEN, -.98, .98, -.72, .72, .14, 1.95)
f.box(DEEP_GREEN, -1.05, 1.05, -.79, .79, 1.95, 2.05, foot=True)
for q in (-.5, .02, .5):
    for n, v in (('-v', -.733), ('+v', .733)):
        f.panel(DEEP_GREEN, n, v, q-.22, q+.22, .3, 1.8)
for s, v, c in ((126.5, 10.2, 'sage'), (230.8, 9.6, 'grey'), (322.6, 9.7, 'grey'), (477.2, 10.4, 'grey'), (507, -9.4, 'grey'), (638, -10, 'sage'), (657.5, -9.6, 'sage'),
                (344.8, 11.8, 'grey'), (88.5, 10.4, 'sage'), (236, -9, 'sage'), (693.5, 9.3, 'grey')):
    put(s, v, kit.cabinet, .5, 2 if v > 0 else 0, color=c)
for s, v in ((61, 11.2), (232.5, -13), (549, -12.5), (722.5, 12.4)):
    put(s, v, kit.transformer, .9, 2 if v > 0 else 0)
for s, v in ((127, 8.9), (199.5, 8.9), (249.8, 8.6), (327.5, 8.2), (347.6, 8.2), (399.8, 8.2), (606, 9.4), (692.5, 9), (-1, 0), (236, -8.4), (333, -9.6), (485.6, -9), (598, -8.9), (642, -8.9)):
    if s > 0:
        put(s, v, kit.bin, .35, 2 if v > 0 else 0, color='4a4f52')
SIGNS = [(263, 8, 'd99a22', 'square'), (343.6, 8.1, 'd9d6cf', 'round'), (404, 7.9, 'b9bdba', 'round'), (150.4, 8.4, 'b8342c', 'round'), (239.8, -7.8, 'c9ccc8', 'round'),
         (326.2, -8, '2f4f8f', 'square'), (118.8, 8.2, 'c9ccc8', 'round'), (470, -8.3, 'b8342c', 'round'), (643.4, -7.9, 'd9d6cf', 'round'), (486, 8, 'd99a22', 'square'),
         (676, 7.9, 'd9d6cf', 'round'), (57.4, 8, 'c9ccc8', 'round'), (20, -8, 'b8342c', 'round'), (565, 8.2, 'd9d6cf', 'round'), (704, -8, '2f4f8f', 'square')]
for s, v, c, shape in SIGNS:
    put(s, v, kit.sign_post, .25, color=c, shape=shape, height=2.7)
for s, v, wide in ((703, -12.6, 1), (711, -12.6, 1), (719, -12.6, 1)):   # blank blue panels on yellow-footed posts
    x, z, a = at(s, v)
    f = kit.Local(muebles, x, z, acera(x, z), a)
    f.box(PLASTIC, -.16, .16, -.16, .16, 0, 1.3)
    f.box(DULL, -.06, .06, -.06, .06, 1.3, 3.6)
    f.box(('Metal', '2b4f9a'), -.05, .05, -.6, .6, 2.3, 3.6, foot=True)


def hydrant(part, x, z, h, a):
    f = kit.Local(part, x, z, h, a)
    f.lathe(PLASTIC, [(.17, 0), (.17, .05), (.11, .07), (.11, .58), (.14, .6), (.14, .66), (.1, .76), (0, .82)], 8)
    f.box(PLASTIC, -.06, .06, -.24, .24, .42, .54, foot=True)
    f.box(PLASTIC, .1, .22, -.07, .07, .4, .54, foot=True)


def walk_light(part, x, z, h, a):
    """Post with a pedestrian signal head."""
    f = kit.Local(part, x, z, h, a)
    f.lathe(DULL, [(.14, 0), (.14, .05), (.055, .06), (.05, 2.9)], 6)
    f.box(('Metal', '1d1f21'), -.13, .13, -.3, .06, 2.1, 2.85, foot=True)
    f.panel(('Metal', 'c43028'), '-u', -.143, -.24, 0, 2.52, 2.78)
    f.panel(('Metal', '33413a'), '-u', -.143, -.24, 0, 2.17, 2.43)


put(638.2, 10.2, hydrant, .3)
put(642, 11.4, walk_light, .3, 1)
put(641.5, -9.8, walk_light, .3, 3)
put(472, 8.4, walk_light, .3, 1)


def kiosk(part, x, z, h, a):
    """White block kiosk with a serving gap."""
    f = kit.Local(part, x, z, h, a)
    f.box(PALE, -1.7, 1.7, -.75, .75, -.05, 1.5)
    for n, v in (('-v', -.763), ('+v', .763)):
        f.panel(('Concrete', '3a3b3a'), n, v, -1.45, 1.45, .25, 1.2)
        f.panel(PALE, n, v*1.016, -.6, .8, .45, .85)


def white_box(part, x, z, h, a):
    f = kit.Local(part, x, z, h, a)
    f.box(('Concrete', 'dfddd5'), -2.6, 2.6, -1, 1, -.05, 2.1)
    f.box(('Concrete', 'bfbdb5'), -2.66, 2.66, -1.06, 1.06, 2.1, 2.18, foot=True)


def booth(part, x, z, h, a):
    """Guard booth: pale box, dark windows and a thin roof."""
    f = kit.Local(part, x, z, h, a)
    f.box(PALE, -.75, .75, -.75, .75, 0, 1)
    f.box(('Metal', '2d3a42'), -.7, .7, -.7, .7, 1, 2)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        f.box(PALE, i*.71-.05, i*.71+.05, j*.71-.05, j*.71+.05, 1, 2)
    f.box(PALE, -.95, .95, -.95, .95, 2, 2.14, foot=True)


put(571.8, -11.3, kiosk, 1.3)
put(681, 11.4, white_box, 1.6)
put(187.6, -14.2, booth, .9)
for s, v in ((414, 10.6), (417, 11.4)):                        # white tables in the asphalt court
    put(s, v, kit.cafe_table, 1, seats=3, color='dcdad2')
for s, v in ((37.6, 11.3), (40.4, 11.3), (43.4, 11.3)):
    put(s, v, kit.cafe_table, .9, seats=3, color='5f6b72')
put(357.5, 10.8, lambda part, x, z, h, a: kit.umbrella(part, x, z, h, '4a7fb8', 1.3, True, a), .8)
put(426, -7.9, kit.concrete_bench, .8)
put(620, 11.2, kit.concrete_bench, .8)
for s, v in ((668, 10.6), (672, 10.6), (676, 10.6), (408, 12), (432.6, 10.5)):
    put(s, v, kit.cone, .3)
for s, v in ((127, -12.6), (135, -12.6), (112, -12.6), (173, -14), (180, -14), (609, 24.9), (619, 24.9)):
    x, z, a = at(s, v)
    if land.contains(Point(x, z).buffer(.5)) and taken.take(x, z, .5):
        kit.planter(muebles, x, z, acera(x, z), .5, .6, '77716a', a)
        flora.shrub(scene, macizos, x, z, acera(x, z)+.5, .85)
for k, s, v in [(1, s, 8.6) for s in (70, 124, 213, 255, 304, 333, 410, 447, 470, 487, 498, 571, 622, 687, 724)] + \
        [(-1, s, 8.6) for s in (12, 40, 82, 160, 206, 255, 300, 356, 400, 492, 530, 560, 583, 610, 664, 694, 728)]:
    x, z, a = at(s, k*v)
    square = Polygon([shift((x, z), a, i*.5, j*.45) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    if land.difference(merge(ramp_area, grass, ring)).contains(square) and taken.take(x, z, .5):
        floor(iron, WALKS[2], square, acera, L, .013)
        if rng.random() < .6:
            kit.manhole(iron, x, z, acera(x, z)+.02, a)
        else:
            f = kit.Local(iron, x, z, acera(x, z), a)
            f.flat(('Metal', rng.choice(('7a5238', '55544f'))), [(-.36, -.3), (.36, -.3), (.36, .3), (-.36, .3)], .027)
for s, v in ((66, 16), (104, 15), (178, 17), (256, 14), (281, 14), (412, 14), (425, 17), (444, 17), (472, 16), (494, 19), (620, 16.5), (688, 13.5),
             (20, -12), (81, -12), (212, -11.5), (255, -15), (303, -15), (350, -14.5), (376, -14.5), (408, -15), (432, -15), (495, -15), (530, -14), (557, -13), (586, -13.5), (686, -15)):
    x, z, a = at(s, v)                                        # yard drains
    if open_floor.contains(Point(x, z).buffer(.7)) and taken.take(x, z, .6):
        kit.drain(iron, x, z, acera(x, z)+.006, a, 1.1, .5)
# Island: grey signal box on its post, two cut stumps.
for s, v in ((653.6, 11.6), (651.4, 16.5)):
    x, z, a = at(s, v)
    if isla.contains(Point(x, z)):
        muebles.post(('Concrete', '6f5f4b'), (x, z), (x, z), acera(x, z)+.1, acera(x, z)+.42, .42, .34, 8, foot=False)
x, z = isla.representative_point().coords[0]
f = kit.Local(muebles, x, z, acera(x, z)+.15, at(655, 0)[2])
f.lathe(DULL, [(.13, 0), (.1, 5.4)], 7)
f.box(('Metal', 'c4c8c6'), -.28, .28, -.42, -.1, 2.9, 4, foot=True)


def cobertizo(part, x, z, h, a, size=14):
    """Open bus shelter: two rows of slender posts, shallow dark vault, long bench, rails at the back and a dark end panel. The glass is clear and left out."""
    f, n = kit.Local(part, x, z, h, a), 6
    techo, tubo = ('Metal', '3c4144'), ('Metal', '2c2f31')
    under = [(-1.1, 2.5), (-.55, 2.63), (.1, 2.68), (.65, 2.64), (1.1, 2.54)]
    f.prism(techo, under+[(v, w+.07) for v, w in reversed(under)], -size/2, size/2)
    for i in range(n+1):
        q = -size/2+.2+(size-.4)*i/n
        for v, top in ((-.3, 2.655), (.92, 2.585)):
            f.box(tubo, q-.035, q+.035, v-.035, v+.035, -.3, top, top=False)
    for w in (.5, 2.2):
        f.box(tubo, -size/2+.2, size/2-.2, .9, .94, w, w+.04, foot=True)
    f.box(('Metal', '767c7e'), -size/2+.5, size/2-1.6, .35, .72, .42, .47, foot=True)
    for i in range(6):
        q = -size/2+.9+(size-2.9)*i/5
        f.box(tubo, q-.03, q+.03, .5, .56, -.3, .42, top=False)
    f.box(tubo, size/2-.5, size/2-.38, -.24, .86, .25, 2.2, foot=True)


# Shelter in front of the billboards, seen from both directions. Nearest and far ends are read from the photo cameras.
# Two blank boards on thin dark posts and a yellow post behind the curved kerb of the north corner. Three photo cameras cross there.
tableros = scene.part('Mobiliario', 'Mid Tableros de la entrada')
for s, v, wide, low, high, upper in ((160.1, 8.5, 1.9, 1.35, 2.7, 'cfcdc6'), (156.8, 7.6, 1.7, 1.5, 2.6, None)):
    (x, z), a = FRAMES[NORTE].at(s-137, v)
    n = a[0]*.55+a[1]*.835, a[1]*.55-a[0]*.835               # faces the drive and the traffic that comes down the street
    f = kit.Local(tableros, x, z, acera(x, z), n)
    f.box(DARK, -.04, .04, -.04, .04, -.05, low+.1)
    f.box(DARK, -.03, .03, -wide/2, wide/2, low, high, foot=True)
    for k, name in ((-1, '-u'), (1, '+u')):
        f.panel(('Metal', '2f6fb4'), name, k*.036, -wide/2+.02, wide/2-.02, low+.02, high-.02 if upper is None else low+.5)
        if upper:
            f.panel(('Metal', upper), name, k*.036, -wide/2+.02, wide/2-.02, low+.5, high-.02)
x, z = jch(161.1, 8.7)
tableros.post(yellow_post, (x, z), (x, z), acera(x, z)-.05, acera(x, z)+1.15, .065, .065, 8, foot=False)
x, z, a = at(339.4, 9.7)
print('shelter grade', [round(acera(*at(s, 9.7)[:2])-acera(x, z), 2) for s in (332.4, 346.4)])
cobertizo(scene.part('Mobiliario', 'Mid Parada de las vallas'), x, z, acera(x, z), a)

if __name__ == '__main__':
    if '--check' in sys.argv:
        for ref, g in sorted(scene.footprints.items()):
            if g.distance(L) < 30:
                print(ref, 'gap', round(land.distance(g), 2), 'overlap', round(land.intersection(g.buffer(-.05)).area, 2),
                      'bed touching', any(h.distance(g) < .3 for h in holes))
        tall = [(round(x, 1), round(z, 1)) for x, z, q in clear.spots if drive_area.contains(Point(x, z)) or road.contains(Point(x, z))]
        print('plants in drives or road', tall)
    scene.build('Calle 50 between Calle Uruguay and Calle 54 Este. Surfaces follow mapped centre lines and outlines. '
                'Widths, finishes, planting, poles and furniture are estimates.', 115000, 5000, 4)
