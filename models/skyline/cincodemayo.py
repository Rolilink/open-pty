# SPDX-License-Identifier: GPL-3.0-or-later
"""Calidonia · Plaza 5 de Mayo junction, Plaza José Remón Cantera and Parque de los Mil Días.

Centre lines, crossings, plaza outline, footways, steps, lawns, fountain, relief
wall, fence lines and most trees are mapped (OpenStreetMap). Kerb lines, lane
widths, medians, floor levels, wall heights, the monolith, railings, stalls and
furniture are estimated from open street photos of 2020 to 2026, several taken
from the viaduct above. The plaza floor is one tilted plane, not a survey. The
viaduct and the buildings are separate scenes. Sign panels are blank.

National Assembly grounds: outlines, drive, forecourt, two trees and the covered
paths are mapped. Photos show the low white forecourt wall, parking lines, bed
along the south-west fence, palms and the trees by the gate. Everything north
and east of its buildings is one plain paved surface, an estimate.
"""
from math import atan2, ceil, cos, dist, hypot, pi, sin, tau
from pathlib import Path
from random import Random
import json
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import LineString, MultiPoint, Point, Polygon, constrained_delaunay_triangles, get_parts  # noqa: E402

from shapely.ops import nearest_points  # noqa: E402
import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, axis, blend, newell, polygons, shift, smooth  # noqa: E402
from street_section import Clear, merge, strip  # noqa: E402

scene = Scene(__file__, 1603)
rng, ground = scene.rng, scene.ground
# The Assembly grounds reach past the survey window, so the terrain lattice is wider here.
scene.lattice = json.loads(subprocess.check_output(['node', 'scripts/centro_grade.mjs', '--lattice', '-2540', '710', '-2080', '1060'],
                                                   cwd=Path(__file__).resolve().parents[2]))
LIFT = .02                                              # clear of the 10 m ribbons, whose top is at ROAD


def points(ref):
    return [tuple(p) for p in scene.data[ref]['points']]


def line(*refs):
    pts = []
    for ref in refs:
        pts += [p for p in (points(ref) if isinstance(ref, str) else ref) if p not in pts[-1:]]
    return LineString(pts)


# Palette, clean daylight ---------------------------------------------------------------
ASPHALT, PATCH, OLD = ('Ground', '62605d', 'asphalt'), ('Ground', '4c4b4a', 'asphalt'), ('Ground', '6f6c67', 'asphalt')
CONCRETE, STAINED = ('Ground', '97928a', 'slab'), ('Ground', '857f76', 'broom')
STONE, YELLOW, WORN = ('Ground', 'b3ada0', 'plain'), ('Ground', 'd0a032', 'plain'), ('Ground', 'b59d62', 'plain')
WHITE, FADED = ('Ground', 'dddacf', 'plain'), ('Ground', 'a9a69e', 'plain')
BROWN, BROWN2 = ('Ground', '988877', 'paver'), ('Ground', '877868', 'paver')
METRO, METRO2 = ('Ground', '94877a', 'block'), ('Ground', 'a59a8c', 'block')
WALKS, WALKS2 = ('Ground', 'a19a8e', 'broom'), ('Ground', '8d867b', 'broom')
TERRAZA, PLAZA, PATH = ('Ground', 'aea89c', 'slab'), ('Ground', '9c978e', 'slab'), ('Ground', '8a857d', 'paver')
DIRT, DIRT2, LAWN, DRY = (('Ground', '7b6f61', 'soil'), ('Ground', '6c6154', 'soil'), ('Ground', '66853a', 'grass'),
                          ('Ground', '7f8a47', 'grass'))
WALL, WALLTOP, CAP = ('Concrete', 'b5b0a5'), ('Concrete', '7d7970'), ('Concrete', 'c6c1b5')
SHAFT = [('Concrete', c) for c in ('8b9095', '8e9398', '888d92')]
STEEL, BLACK, PALE = ('Metal', 'a3a8a9'), ('Metal', '26282a'), ('Metal', 'd6d8d4')
WATER, BASIN = ('Metal', '7595a0'), ('Concrete', '9ab4bd')

# Roadway -------------------------------------------------------------------------------
NORTE = line([points('w335161762')[-1]], points('w335161762')[::-1], points('w677492321')[::-1], points('w1550722639')[::-1], points('w265036286')[::-1])
SUR = line('w1227045730', 'w1227045731', 'w335161759')
CENTRAL_N = line('w384100594', 'w265189882', 'w700730595', 'w1227045732')
CENTRAL_S, AVB = line('w628688584'), line(points('w1550722640')[::-1])   # both drawn southwards
AVB_N, JUSTO = line('w41118347'), line('w265035168', 'w559557077')
SALIDA, CALLE22, AVB_S = line('w633413359'), line('w147110411', 'w860377467'), line('w147099924')
JUSTO_E, ENLACE = line('w147110408'), line('w605025235')


def band(path, half, a=0, b=1e9):
    """Flat-ended strip of a line between two distances along it."""
    frame, b = Frame(path), min(b, path.length)
    pts = [frame.at(a)[0], *[p for p in path.coords if a+.01 < path.project(Point(p)) < b-.01], frame.at(b)[0]]
    return LineString(pts).buffer(half, cap_style='flat', join_style='mitre', mitre_limit=2)


WAYS = [(NORTE, 3.9), (CENTRAL_N, 5.1), (CENTRAL_S, 4.9), (AVB, 4.3), (AVB_N, 3.9), (JUSTO, 5.8), (ENLACE, 3.3),
        (line('w605025234'), 3.2), (line('w605025232'), 3.2), (line('w384100576'), 3.2), (SUR, 4.1), (line('w147110411'), 6.3)]
plan_road = merge(*[band(path, half) for path, half in WAYS])
# Streets of other scenes: their first metres get the same surface, just above the plain ribbon.
mouth = merge(band(CALLE22, 6.4, 0, 103), band(AVB_S, 4.9, AVB_S.length-41), band(SALIDA, 5.1, 60),
              band(JUSTO_E, 4.8, 0, 32), band(line('w178312148'), 4.2, 0, 9),
              band(line('w82106770'), 5.1, 124), band(line('w82106790'), 3.2, 141))
strips = merge(plan_road, mouth)
between = Polygon([*NORTE.coords, *list(SALIDA.coords)[::-1], *list(SUR.coords)[::-1]]).buffer(0)
park = Polygon(points('w384048954'))
park_zone = Polygon([(-2275.78, 860.1), *[(-2257.9, 868.07), (-2246.21, 874.88)], (-2233.35, 884.25), (-2268.62, 907.76), (-2285.39, 910.46)])


def blob(x, z, r, n=8):
    """Ragged patch outline."""
    turn = rng.uniform(0, tau)
    return Polygon([shift((x, z), (cos(turn+tau*i/n), sin(turn+tau*i/n)), r*rng.uniform(.62, 1.1)) for i in range(n)]).buffer(0)


def nose(shape, r):
    return shape.buffer(-r).buffer(r, 10)


medians = [g for g in polygons(nose(between.difference(strips.difference(band(line('w605025232'), 3.2))), .9)) if g.area > 12]
island = max(polygons(nose(park_zone.difference(strips), 2.2)), key=lambda g: g.area)
central = Polygon([*band(CENTRAL_S, .01, 9, 47).exterior.coords]).buffer(0)
axis_mid = LineString([tuple((p[k]+q[k])/2 for k in (0, 1)) for p, q in
                       ((CENTRAL_S.interpolate(s).coords[0], AVB.interpolate(s+7).coords[0]) for s in range(9, 47, 4))])
ridge = axis_mid.buffer(.62, cap_style='round')
raised = merge(*medians, island, ridge)
# Grass bulb where the slip lane from Calle 23 joins Avenida Central.
bulb = Polygon([(-2299.4, 882.3), (-2294.9, 885.6), (-2294.6, 887.6), (-2295.6, 889.6), (-2299.8, 895)]).buffer(-1).buffer(1.7, 8)
houses = scene.buildings.buffer(1.5)
road = merge(strips.buffer(4, 10).buffer(-4, 10), between.difference(merge(*medians))).difference(merge(raised, bulb, houses))
# Calle 22B: the kerb runs close to the plaza wall, with a narrow broken ledge between them.
PIE = LineString([(-2310.6, 908.35), (-2384.76, 936.02)])


def beside_wall(*pairs):
    f = Frame(PIE)
    return [f.at(s, -v)[0] for s, v in pairs]


ledge_cut = Polygon([*beside_wall((2, 1.9), (9, 1), (74, 1)), *beside_wall((74, 4), (2, 4))])
bites = merge(*[blob(*beside_wall((s, .98))[0], rng.uniform(.2, .42), 6) for s in (11.5, 16, 21.8, 27, 33.5, 38, 45.2, 51, 54.6)])
# Avenida Central keeps its width up to the parallel where the next scene starts.
N0, N1 = CENTRAL_N.coords[0], CENTRAL_N.coords[1]
cut_axis = axis(*points('w265035151')[:-3:-1])            # the next roadway ends square, and on the parallel at z 777
lead = band(LineString([shift(N0, axis(N1, N0), 9), N1]), 5.1)
road = merge(road, ledge_cut, bites, lead).difference(Polygon([shift(N0, cut_axis, u, v) for u, v in ((.02, -25), (40, -25), (40, 25), (.02, 25))])
                                                       .intersection(Polygon([(-2320, 700), (-2230, 700), (-2230, 776.98), (-2320, 776.98)])))
road = merge(*[g for g in polygons(road) if g.area > 30]).intersection(scene.frame)
ends = [LineString([shift((-2271.39, 776.99), (1, 0), k) for k in (-8, 8)]), band(AVB_N, 5, 0, .02).exterior]

# The map draws its own roads as flat 12 m panels, which bridge these dips in the ground. Stay above them.
DIPS = [(LineString([(-2197, 909), (-2203, 900)]), 9, .04), (Point(-2350, 801), 7, .08)]


def calzada(x, z):
    p = Point(x, z)
    near = min(e.distance(p) for e in ends)
    hump = max(h*(1-smooth(max(0, q.distance(p)-r)/8)) for q, r, h in DIPS)
    return ground(x, z)+ROAD+(LIFT+hump)*min(1, near/2.5)


scene.road_y = calzada
acera = scene.walk_y

# Plaza levels ----------------------------------------------------------------------------
TERRACE = 11.5


def alto(x, z):
    """Upper floor of Plaza Remón Cantera."""
    return 13.6+.0087*(z-890)-.008*(x+2325)


def bajo(x, z):
    return TERRACE


def prado(x, z):
    """Lawn held by a low wall on the Calle 23 side."""
    return acera(x, z)+.35*smooth(lawn_in.distance(Point(x, z))/1.2)


outline = Polygon(points('w305900046'))
relief = points('w1327659431')[::-1]                     # north to south
NA, NB, SA, SB = (-2321.27, 870.44), (-2309.93, 872.53), (-2321.44, 907.7), (-2311.87, 903.62)
na, sa = axis(NA, NB), axis(SA, SB)
north_stair = Polygon([shift(NA, na, u, v) for u, v in ((0, -2.5), (11.5, -2.5), (11.5, 3.1), (0, 3.1))])
south_stair = Polygon([shift(SA, sa, u, v) for u, v in ((0, -2.2), (10.4, -2.2), (10.4, 2.6), (0, 2.6))])
wedge_cut = Polygon([shift(SA, sa, u, v) for u, v in ((0, 2.6), (10.4, 2.6), (10.4, 12), (0, 12))])
platform = Polygon([(-2384.94, 846.93), (-2318.27, 867.95), shift(NA, na, 0, -2.5), shift(NA, na, 0, 3.1), *relief,
                    shift(SA, sa, 0, -2.2), shift(SA, sa, 0, 2.6), (-2312.5, 909.3), (-2384.76, 936.02)]).buffer(0)
platform = merge(platform, wedge_cut).intersection(outline).difference(merge(north_stair, south_stair))
platform = max(polygons(platform.buffer(-.02).buffer(.02)), key=lambda g: g.area)
terrace = outline.difference(merge(platform, north_stair, south_stair))
terrace = merge(*[g for g in polygons(terrace) if g.distance(Point(-2312, 890)) < 1])
terrace = terrace.intersection(Polygon([(-2330, 872), (-2300, 872), (-2300, 912), (-2330, 912)]))
north_side = outline.difference(merge(platform, north_stair, terrace))
lawn = merge(Polygon(points('w695034844')), *[g for g in polygons(north_side) if g.centroid.y < 872]).buffer(.01)
lawn = merge(*[g for g in polygons(lawn.difference(merge(platform, north_stair, terrace))) if g.area > 2])
rim_cut = Polygon([(-2310.4, 908.5), (-2384.9, 936.2), (-2384.9, 935.4), (-2310.4, 907.6)])
platform = max(polygons(platform.difference(rim_cut)), key=lambda g: g.area)   # room for the wall on Calle 22B
lawn_in = LineString([(-2384.96, 836.54), *points('w1327659429')[1:5][::-1], (-2316.32, 860.12), (-2306.34, 863.22)])

# Sidewalk zones, later clipped by the roadway and the walls ---------------------------------
free = scene.frame.difference(scene.buildings.buffer(.03))
promenade = Polygon([(-2316.32, 860.12), (-2306.34, 863.22), (-2308.11, 901.04), (-2309.6, 906), (-2312.2, 906.9), (-2312, 916), (-2285, 918),
                     (-2285, 850), (-2312, 843), (-2352, 826), (-2386, 828), (-2385, 835.5), *points('w1327659429')[1:5][::-1]])
south_walk = Polygon([(-2310.25, 907.9), (-2384.76, 935.4), (-2386, 941), (-2385, 945), (-2340, 932), (-2305, 919)])
dynasty = Polygon([(-2292, 915), (-2290, 922), (-2297, 949), (-2310.5, 949), (-2308.2, 929.7), (-2308.3, 927.7), (-2310.2, 925.7),
                   (-2312.84, 925.07), (-2349.73, 941.03), (-2353.5, 942.5), (-2356, 930), (-2312, 913)])
museum = Polygon([(-2266, 909), (-2263.79, 913.02), (-2261.44, 916.43), (-2270.27, 921.59), (-2278.58, 930.84), (-2282, 949),
                  (-2298, 949), (-2288, 918), (-2280, 909)])
arcade = Polygon([(-2264, 913.1), (-2268, 905), (-2234, 882), (-2224, 884), (-2150, 1000), (-2157, 1011), (-2163.24, 1002.47), (-2215.6, 923.24),
                  (-2233.8, 892.7)])
east_link = Polygon([(-2274, 811), (-2264.2, 815.9), (-2255.8, 829.84), (-2247.9, 831.8), (-2249, 842), (-2262, 850), (-2272, 846)])
metro = Polygon([(-2265, 842.1), (-2250, 831.6), (-2247.8, 831.9), (-2235.6, 850.3), (-2224.6, 843.1), (-2219.7, 841.4), (-2206, 845.1),
                 (-2202.4, 849.8), (-2194.6, 850.7), (-2197, 861), (-2222, 879), (-2240, 872), (-2270, 850)])
market = Polygon([(-2350, 770), *points('w697843048')[-4:], (-2316.6, 816.94), (-2315.93, 814.41), (-2305.41, 826.85), (-2301.68, 828.26),
                  (-2299.37, 827.62), (-2293.34, 825.56), (-2291.22, 812.01), (-2287.86, 816.41), (-2281.75, 777), (-2274, 777),
                  (-2280, 846), (-2300, 843), (-2335, 815)])
store = Polygon([(-2266.5, 777), (-2261, 777), (-2262.97, 791.6), (-2261.65, 794.68), (-2259.14, 795.71), (-2256.34, 795.41), (-2250, 790.6),
                 (-2251, 803), (-2272, 808), (-2273, 777)])
plaza_all = merge(platform, terrace, north_stair, south_stair, lawn)
ZONES = [strip(SALIDA, 5.1, 7.4), strip(SUR, 4.1, 6.4).intersection(Polygon([(-2350, 800), (-2310, 800), (-2310, 850), (-2350, 850)])), promenade, south_walk, dynasty, museum, arcade, east_link, metro, market, store]
shoulder = merge(plan_road, mouth).buffer(.05).difference(road).intersection(houses.buffer(.6))   # kept footway by the walls
walk = merge(*[z.buffer(0) for z in ZONES], raised, bulb, shoulder).difference(merge(road, plaza_all)).intersection(free)
walk = merge(*[g for g in polygons(walk.buffer(-.15).buffer(.15, join_style='mitre')) if g.area > 2]).difference(road)
park_walk = walk.intersection(island.buffer(.05))

# Crossings: centre, walking direction, length, width along the traffic --------------------------
CROSS = [((-2294.9, 903), (-.98, .17), 10.5, 3.4), ((-2282.9, 899.5), (-.97, .2), 9, 3.2), ((-2274.9, 910.2), (.08, .997), 12.4, 3.2),
         ((-2290.1, 931.2), (-.995, .1), 9.6, 3), ((-2310.3, 916.2), (0.02, 1), 13, 3.4), ((-2214, 871.3), (-.55, -.83), 9.4, 3),
         ((-2267.2, 833.9), (.9, -.43), 7, 3), ((-2278.3, 866.5), (.98, -.18), 9.6, 3), ((-2356, 937.2), (.93, .36), 8.6, 2.8)]
for c, a, size, width in CROSS:
    for k in (-1, 1):
        scene.ramp(shift(c, a, k*(size/2+.5)), 1.1, 1)
scene.detail = merge(*[Point(shift(c, a, k*(size/2+.5))).buffer(2) for c, a, size, _ in CROSS for k in (-1, 1)]).intersection(walk)
PIERS = [(-2297.7, 846), (-2264.5, 859.2), (-2243, 869), (-2219.8, 889.1), (-2205, 909.8), (-2191.4, 930.8), (-2177.8, 951.8),
         (-2164.1, 972.6), (-2150.3, 993.7), (-2358.2, 805.3), (-2341.4, 830.7), (-2317.2, 835.1), (-2322.8, 845.6), (-2325.7, 828.5),
         (-2344, 803.9)]
deck = merge(*[LineString(f['points']).buffer(5) for f in scene.data.values() if f.get('tags', {}).get('layer') == '1'])


# Drawing helpers ------------------------------------------------------------------------------
def flat(shape, height, slack=.006):
    """True if the plain triangles of a small shape already follow the ground."""
    triangles = get_parts(constrained_delaunay_triangles(shape))
    if len(triangles) > 40:
        return height in (alto, bajo)
    for triangle in triangles:
        corners = triangle.exterior.coords[:3]
        levels = [height(*p) for p in corners]
        for mix in ((.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.34, .33, .33), (.75, .25, 0), (0, .75, .25), (.25, 0, .75)):
            x, z = (sum(m*p[k] for m, p in zip(mix, corners)) for k in (0, 1))
            if abs(height(x, z)-sum(m*h for m, h in zip(mix, levels))) > slack:
                return False
    return True


def floor(part, color, shape, height, along=None, uv=None, offset=0, size=5):
    """Scene.sheet with a paving pattern and without needless cuts on even ground."""
    n = len(part.faces)
    for piece in polygons(shape):
        if flat(piece, height):
            scene._facets(part, color, piece, height, Frame(along) if along else None, offset)
        else:
            scene.sheet(part, color, piece, height, along, scene.detail, offset, size)
    if uv:
        part.faces[n:] = [(c, p, [uv(*q) for q in maps]) for c, p, maps in part.faces[n:]]


def quad(part, color, out, *pts):
    """Face wound to look along out (east, south, up)."""
    if sum(i*j for i, j in zip(newell(list(pts)), out)) < 0:
        pts = pts[::-1]
    part.face(color, *pts)


def extrude(part, path, side, profile, step=4, ends=True):
    """Sweep a section along a path. side is +1 or -1 for the outward side.
    profile(x, z) lists (colour, offset out, height) from the foot up; colour paints the band above."""
    rows, length = [], path.length
    stops = sorted({length*i/max(1, ceil(length/step)) for i in range(max(1, ceil(length/step))+1)} | {path.project(Point(p)) for p in path.coords[1:-1]})
    pts = [path.interpolate(s).coords[0] for s in stops]
    for i, p in enumerate(pts):
        a = axis(pts[max(0, i-1)], pts[min(len(pts)-1, i+1)])
        n = -a[1]*side, a[0]*side
        rows.append((n, [(c, (p[0]+n[0]*o, p[1]+n[1]*o, h)) for c, o, h in profile(*p)]))
    for (n, lo), (_, hi) in zip(rows, rows[1:]):
        for (c, p), (_, q), (_, r), (_, s) in zip(lo, hi, hi[1:], lo[1:]):
            d = (*n, .01) if abs(r[2]-q[2]) > .01 or abs(s[2]-p[2]) > .01 else (0, 0, 1)
            first, last = p, s
            if (last[0]-first[0])*n[0]+(last[1]-first[1])*n[1] < -.02 and last[2] < first[2]-.02:
                d = (-n[0], -n[1], 0)
            elif last[2] < first[2]-.02:
                d = (-n[0], -n[1], 0)
            if max(dist(p, q), dist(s, r)) > .01 and dist(p, s)+dist(q, r) > .02:
                quad(part, c, d, p, q, r, s)
    if ends:
        for (_, row), (_, other) in ((rows[0], rows[1]), (rows[-1], rows[-2])):
            ring = [p for _, p in row]
            d = [a-b for a, b in zip(ring[0], other[0][1])]
            if len(ring) > 2:
                quad(part, row[0][0], (d[0], d[1], 0), *ring)


def wall(part, path, side, thick, low, high, color=WALL, cap=None, over=0, step=4):
    """Plain wall of a given thickness, its outer face on the path."""
    cap = cap or color

    def section(x, z):
        b, t = low(x, z), high(x, z)
        if over:
            return [(color, 0, b), (cap, 0, t-.12), (cap, over, t-.12), (cap, over, t), (cap, -thick-over, t), (cap, -thick-over, t-.12),
                    (color, -thick, t-.12), (color, -thick, b)]
        return [(color, 0, b), (cap, 0, t), (color, -thick, t), (color, -thick, b)]
    extrude(part, path, side, section, step)


def railing(part, pts, base, height=1.4, gap=.14, color=STEEL, post=2.4, bar=.018, rails=(.12, None)):
    """Upright bars between rails and posts, following base(x, z)."""
    path = LineString(pts)
    n = max(1, round(path.length/post))
    marks = sorted({path.length*i/n for i in range(n+1)} | {path.project(Point(p)) for p in path.coords[1:-1]})
    for s, t in zip(marks, marks[1:]):
        if t-s < .05:
            continue
        p, q = (path.interpolate(v).coords[0] for v in (s, t))
        a, size = axis(p, q), dist(p, q)
        hp, hq = base(*p), base(*q)
        side = -a[1], a[0]
        for w in rails:
            w = height-.04 if w is None else w
            for k in (-1, 1):
                quad(part, color, (side[0]*k, side[1]*k, 0), *[(c[0]+side[0]*k*.022, c[1]+side[1]*k*.022, h+w+d)
                     for c, h, d in ((p, hp, -.022), (q, hq, -.022), (q, hq, .022), (p, hp, .022))])
            quad(part, color, (0, 0, 1), *[(c[0]+side[0]*k*.022, c[1]+side[1]*k*.022, h+w+.022) for c, h, k in
                 ((p, hp, -1), (q, hq, -1), (q, hq, 1), (p, hp, 1))])
        m = max(1, round(size/gap))
        for i in range(1, m):
            c, h = shift(p, a, size*i/m), hp+(hq-hp)*i/m
            part.post(color, c, c, h+.1, h+height-.05, bar, bar, 3, False)
    for s in marks:
        p = path.interpolate(s).coords[0]
        part.bar(color, p, (1, 0), .06, .06, base(*p)-.05, base(*p)+height+.04)


def steps(part, top, a, v0, v1, run, high, low, color, side=WALL):
    """Straight flight from a top edge down along a, between offsets v0 and v1."""
    n = max(1, round((high-low)/.155))
    for i in range(n):
        h0, h1 = high-(high-low)*i/n, high-(high-low)*(i+1)/n
        u0, u1 = run*i/n, run*(i+1)/n
        p = [shift(top, a, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        quad(part, color, (a[0], a[1], 0), (*p[0], h1), (*p[3], h1), (*p[3], h0), (*p[0], h0))
        scene._facets(part, color, Polygon(p), lambda x, z: h1, Frame(LineString([shift(top, a, 0, v0), shift(top, a, 0, v1)])), 0)
        e = .06                                          # pale nosing
        q = [shift(top, a, u, v) for u, v in ((u0+.01, v0), (u0+.01, v1))]
        quad(part, FADED, (a[0], a[1], 0), *[(*c, h) for c, h in zip((*q, *q[::-1]), (h0-e, h0-e, h0, h0))])


# Roadway surfaces ---------------------------------------------------------------------------------
calle = scene.part('Suelo', 'Near Calzadas')
paint = scene.part('Suelo', 'Near Pasos y marcas')
metal = scene.part('Suelo', 'Near Tapas y rejillas')
old = merge(band(SUR, 9, 0, 34), band(AVB, 5.3, 17, 47), band(line('w605025232'), 1.9, 12, 38)).intersection(road)
patches = []
for x, z, r in ((-2322, 838, 2.6), (-2291, 866, 2.2), (-2279, 838, 3.4), (-2275, 822, 2.4), (-2262, 858, 2.2), (-2226, 872, 2.6), (-2250, 896, 3),
                (-2301, 912, 3.6), (-2330, 922, 2.8), (-2352, 929, 2.4), (-2283, 920, 2.8), (-2270, 800, 2.5), (-2214, 912, 2.2), (-2190, 946, 2.4),
                (-2287, 851, 3), (-2339, 806, 2.4), (-2246, 860.5, 2), (-2296, 893, 1.8)):
    a = rng.choice(((-.2, .98), (.8, .6), (-.83, .55)))
    w, d = r*rng.uniform(.8, 1.7), r*rng.uniform(.5, .9)
    patches.append(Polygon([shift((x, z), a, u*w*rng.uniform(.9, 1.1), v*d*rng.uniform(.9, 1.1)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
patches = merge(*patches).intersection(road)
worn = merge(*[band(path, half, s, s+size) for path, half, s, size in ((CENTRAL_N, 2.4, 20, 17), (CENTRAL_S, 1.7, 14, 20), (JUSTO, 2, 8, 24), (CALLE22, 2.2, 30, 40),
                                                                     (NORTE, 1.6, 40, 30), (SUR, 1.5, 70, 50))]).intersection(road)
rest = road
for color, shape, along in ((PATCH, patches, None), (CONCRETE, old, SUR), (OLD, worn, None), (ASPHALT, road, None)):
    floor(calle, color, rest.intersection(shape), calzada, along)
    rest = rest.difference(shape)
tar = merge(*[LineString([(x+rng.uniform(-3, 3)*i/2+dx*i, z+rng.uniform(-1, 1)+dz*i) for i in range(5)]).buffer(.05) for x, z, dx, dz in
              ((-2291, 872, -.6, 3), (-2285, 838, -.5, 3), (-2246, 893, -3, 2), (-2320, 916, -3, 1.2), (-2276, 880, -.6, 2.4), (-2310, 838, -3, 2), (-2204, 925, 1.8, 3))])
floor(paint, ('Ground', '3c3b3a', 'plain'), tar.intersection(road), calzada, offset=.012)


floor(calle, ASPHALT, Polygon([shift(N0, cut_axis, u, v) for u, v in ((-.6, -5), (.7, -5), (.7, 5), (-.6, 5))]), calzada, offset=-.035)   # closes the joint


def bars(c, a, size, width, color=WHITE):
    """Worn zebra. Bars run with the traffic."""
    n = int((size-.3)//.95)
    for i in range(n):
        u = -n*.95/2+.95*i+.22
        bar = Polygon([shift(c, a, u+s, v) for s, v in ((0, -width/2), (.5, -width/2), (.5, width/2), (0, width/2))])
        end = rng.choice((-1, 1))*width/2
        scuff = blob(*shift(c, a, u+rng.uniform(0, .5), end), rng.uniform(.2, .55), 7)
        if rng.random() < .5:
            k, v = u+rng.uniform(.08, .42), rng.uniform(-width*.3, width*.3)
            scuff = merge(scuff, Polygon([shift(c, a, k+d, v+e) for d, e in ((-.03, -.7), (.07, -.45), (.04, .6), (-.05, .35))]))
        floor(paint, color, bar.difference(scuff).intersection(road.buffer(-.1)), calzada, offset=.012)


for c, a, size, width in CROSS:
    bars(c, a, size, width)
zebras = merge(*[Polygon([shift(c, a, u*(size/2+.5), v*(w/2+1)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for c, a, size, w in CROSS])


def stripe(path, offset, s0, s1, dash=2.2, gap=3.4, width=.12, color=WHITE, scuffed=.12):
    """Painted line kept off crossings and out of the medians."""
    frame, s, s1 = Frame(path), s0, min(s1, path.length)
    while s < s1-.3:
        e = min(s1, s+dash)
        if rng.random() > scuffed:
            mark = LineString([frame.at(s, offset)[0], frame.at((s+e)/2, offset)[0], frame.at(e, offset)[0]]).buffer(width/2, cap_style='flat')
            floor(paint, color, mark.intersection(road.buffer(-.12)).difference(zebras), calzada, offset=.012)
        s = e+gap


for path, offset, s0, s1 in ((CENTRAL_N, -1.7, 2, 62), (CENTRAL_N, 1.7, 2, 62), (CENTRAL_S, -1.6, 12, 43), (CENTRAL_S, 1.7, 12, 43), (AVB, 0, 21, 46),
                             (NORTE, 0, 2, 72), (NORTE, 0, 92, 135), (SUR, 0, 3, 30), (SUR, 0, 62, 88), (SUR, 0, 106, 235), (AVB_N, 0, 8, 34),
                             (JUSTO, -2.9, 17, 50), (JUSTO, 0, 17, 50), (JUSTO, 2.9, 17, 50), (CALLE22, -2.1, 24, 110), (CALLE22, 2.1, 24, 110),
                             (AVB_S, 1.5, 22, 62), (AVB_S, -1.5, 22, 62), (SALIDA, 0, 62, 128), (JUSTO_E, -1.6, 11, 32), (JUSTO_E, 1.6, 11, 32)):
    stripe(path, offset, s0, s1)
for path, offset, s0, s1 in ((ENLACE, 2.9, 2, 42), (NORTE, -3.5, 2, 62), (SALIDA, 4.6, 62, 128), (SUR, -3.6, 110, 225), (CENTRAL_S, 4.5, 28, 42)):
    stripe(path, offset, s0, s1, 5, .05, .13, scuffed=.1)


stripe(LineString(beside_wall((9, 1.32), (54, 1.32), (62, 1.15), (74, .85))), 0, 0, 70, 4, .25, .12, scuffed=.14)


def straight(p, a, size=3.2, turn=0):
    """Lane arrow, with a side barb for turning lanes."""
    pts = [(0, -.07), (size*.55, -.07), (size*.55, -.32), (size, 0), (size*.55, .32), (size*.55, .07), (0, .07)]
    shape = Polygon([shift(p, a, u, v) for u, v in pts])
    if turn:
        q = [(size*.2, 0), (size*.2, turn*.55), (size*.08, turn*.55), (size*.32, turn*1.05), (size*.56, turn*.55), (size*.44, turn*.55), (size*.44, 0)]
        shape = merge(shape, Polygon([shift(p, a, u, v) for u, v in q]).buffer(0))
    floor(paint, WHITE, shape.intersection(road), calzada, offset=.012)


for path, offset, s, sign, turn in ((CENTRAL_N, -3.3, 36, 1, 0), (CENTRAL_N, 0, 36, 1, 0), (CENTRAL_N, 3.3, 36, 1, 1), (CENTRAL_S, -3, 20, 1, 0), (CENTRAL_S, 0, 20, 1, 0),
                                    (AVB, -2, 34, -1, 0), (AVB, 2, 34, -1, 1), (JUSTO, -4.3, 30, -1, 1), (JUSTO, -1.4, 30, -1, 0), (NORTE, 1.9, 34, -1, 0),
                                    (CALLE22, 4, 47, 1, 0), (CALLE22, 0, 47, 1, 0), (SUR, 2, 128, 1, 0), (SUR, -2, 128, 1, 0), (AVB_N, 1.9, 18, 1, 0)):
    (x, z), a = Frame(path).at(s, offset)
    straight((x, z), (a[0]*sign, a[1]*sign), turn=turn)
for path, s, v in ((CENTRAL_N, 30, .6), (CENTRAL_N, 55, -2.5), (CENTRAL_S, 31, 1), (SUR, 78, 1.6), (NORTE, 28, -1.2), (JUSTO, 26, 2.2), (CALLE22, 16, 1), (CALLE22, 52, -2.6),
                   (SUR, 140, -1.3), (NORTE, 128, 1.5), (AVB, 18, -1.5), (AVB_S, 52, 1.2)):
    (x, z), a = Frame(path).at(s, v)
    kit.manhole(metal, x, z, calzada(x, z)+.002, a)
    scene.counts['tapas'] += 1
for path, s, v in ((CENTRAL_N, 26, -4.7), (CENTRAL_S, 34, 4.5), (SUR, 58, 3.7), (SUR, 150, 3.7), (NORTE, 50, 3.4), (JUSTO, 30, -5.3), (CALLE22, 35, 5.9), (CALLE22, 70, -5.9), (AVB, 30, -3.8),
                   (SUR, 92, -3.7)):
    (x, z), a = Frame(path).at(s, v)
    if road.contains(Point(x, z).buffer(.5)):
        kit.drain(metal, x, z, calzada(x, z)+.002, a)
        scene.counts['rejillas'] += 1

# Kerbs ------------------------------------------------------------------------------------------------
bordes = scene.part('Suelo', 'Near Bordillos')
ring, edges = walk.intersection(road.buffer(.19)), walk.boundary.intersection(road.buffer(.03))
nib = Polygon([(-2300, 858), (-2270, 858), (-2270, 871), (-2300, 871)])
zones = [(YELLOW, merge(ridge.buffer(.3).intersection(nib), bulb.buffer(.3))), (WORN, ridge.buffer(.3).intersection(nib.buffer(5))), (STONE, ridge.buffer(.3))]
WORN22, WORN22B = ('Ground', '7c776d', 'plain'), ('Ground', '8f897e', 'plain')
reach22 = Polygon([*beside_wall((8, -.2), (76, -.2)), *beside_wall((76, 2.4), (8, 2.4))])
zones.insert(0, (WORN22B, merge(*[Point(beside_wall((q, 1))[0]).buffer(rng.uniform(.6, 2)) for q in range(12, 74, 7)]).intersection(reach22)))
zones.insert(1, (WORN22, reach22))
zones.insert(2, (STONE, Polygon([(-2285, 770), (-2255, 770), (-2255, 786), (-2285, 786)])))
for shape, share in ((island, .8), (promenade, .62), (merge(*medians), .5), (metro, .35), (east_link, .2), (walk, .28)):
    left = merge(*[g.boundary for g in polygons(shape)]).buffer(.35)
    for g in polygons(shape):
        rim, s = g.exterior, 0
        while s < rim.length:
            size = rng.uniform(4, 11)
            a, b, c = (rim.interpolate(min(rim.length, s+size*t)).coords[0] for t in (0, .5, 1))
            zones.append((YELLOW if rng.random() < share*.72 else WORN if rng.random() < share else STONE,
                          LineString([a, b, c]).buffer(1.2) if dist(a, c) > .1 else Point(a).buffer(.1)))
            s += size
zones.append((STONE, scene.frame))
left, edge = ring, edges
for color, zone in zones:
    if left.is_empty:
        break
    floor(bordes, color, left.intersection(zone), acera)
    scene.riser(bordes, color, edge.intersection(zone), lambda x, z: calzada(x, z)-.05, acera, 5)
    left, edge = left.difference(zone), edge.difference(zone)
paved = walk.difference(ring)

# Sidewalk floors ------------------------------------------------------------------------------------------
aceras = scene.part('Suelo', 'Near Aceras')
tierra = scene.part('Suelo', 'Near Tierra y hierba')
weeds, bare = [], []
median_w = merge(*[g for g in medians if g.centroid.x < -2285])
median_e = merge(*[g for g in medians if g.centroid.x > -2285])


def across(path, s, v0, v1, lean, width):
    """Path that crosses a median at a slant."""
    f = Frame(path)
    return Polygon([f.at(s+u+k*lean, v)[0] for u, v, k in ((0, v0, 0), (width, v0, 0), (width, v1, 1), (0, v1, 1))]).buffer(0)


mark = SUR.project(Point(-2209.5, 905.5))
slant = merge(across(SUR, mark-2.6, -12, -3, 3.4, 2.3), across(SUR, mark+33, -12, -3, 5, 2), across(SUR, mark+71, -12, -3, 4.5, 2), across(SUR, 46, -9, -3, 3, 2)).intersection(median_e)
holes = []
for q in range(10, 74, 4):                               # broken ledge under the wall
    holes.append(blob(*beside_wall((q+rng.uniform(-1, 1), rng.uniform(.15, .7)))[0], rng.uniform(.25, .75), 7))
for zone, n, size in ((promenade, 5, 1), (metro, 6, 1), (east_link, 3, .9), (arcade, 9, .9), (south_walk, 6, .6), (dynasty, 4, .9), (store, 2, .8), (museum, 3, .8)):
    west, north, east, south = zone.bounds
    spot = zone.buffer(0).intersection(paved)
    tries = 0
    while n and tries < 300:
        tries += 1
        x, z = rng.uniform(west, east), rng.uniform(north, south)
        if spot.contains(Point(x, z).buffer(.3)) and scene.detail.distance(Point(x, z)) > 2:
            holes.append(blob(x, z, size*rng.uniform(.5, 1.3)))
            n -= 1
# Strips of bare ground and weeds behind the kerbs the photos show broken.
verge_link = strip(ENLACE, 3.3, 5.2).intersection(metro.buffer(0))
verge_sur = merge(strip(SUR, 4.1, 5.4).intersection(arcade.buffer(0)).intersection(Polygon([(-2215, 905), (-2140, 1010), (-2170, 1010), (-2225, 915)])))
holes = merge(*holes, verge_link, verge_sur).intersection(paved).difference(scene.detail.buffer(.3))
holes = merge(*[g for g in polygons(holes) if g.area > .15])
GREENS = merge(strip(SUR, 6.2, 16).intersection(promenade.buffer(0)).intersection(paved), bulb.buffer(-.15)).difference(scene.detail)
GREENS = merge(*[g for g in polygons(GREENS) if g.area > .5]).difference(Polygon([(-2309, 850), (-2280, 850), (-2280, 880), (-2309, 880)]))
LAYERS = [(DIRT2, holes, None), (LAWN, GREENS, None), (WALKS, slant, SUR), (DIRT, median_e, None), (CONCRETE, median_w, SUR), (WALKS, ridge, axis_mid),
          (METRO2, strip(JUSTO_E, -9.2, -8.8).intersection(metro.buffer(0)), JUSTO_E), (METRO, metro.buffer(0).difference(strip(ENLACE, 3, 17)), JUSTO_E), (WALKS, metro.buffer(0), ENLACE),
          (BROWN2, merge(strip(CENTRAL_S, 5, 5.9), strip(CENTRAL_S, 10.5, 11)).intersection(promenade.buffer(0)), CENTRAL_S),
          (BROWN, promenade.buffer(0).intersection(Polygon([(-2318, 850), (-2280, 845), (-2280, 920), (-2318, 920)])), CENTRAL_S), (WALKS2, promenade.buffer(0), SUR),
          (('Ground', '7a746a', 'broom'), reach22, PIE), (WALKS2, south_walk, CALLE22), (WALKS2, island, AVB), (WALKS, arcade.buffer(0), SUR), (WALKS, east_link, AVB_N),
          (DIRT, Polygon([(-2355, 770), (-2340, 775), (-2320, 808), (-2314, 815), (-2322, 824), (-2350, 790)]), None), (WALKS2, market.buffer(0), NORTE),
          (WALKS, store, CENTRAL_N), (('Ground', 'a08a7a', 'paver'), merge(dynasty.buffer(0)).intersection(Polygon([(-2312, 919), (-2290, 912), (-2290, 950), (-2312, 950)])), AVB_S),
          (WALKS, scene.frame, CALLE22)]
left = paved
tones = merge(*[blob(rng.uniform(-2350, -2160), rng.uniform(780, 1000), rng.uniform(2, 4.5), 9) for _ in range(70)])
for color, shape, along in LAYERS:
    mine = merge(*[g for g in polygons(left.intersection(shape)) if g.area > .003])
    if color[2] in ('broom', 'paver', 'block') and color not in (METRO2, BROWN2):
        shade = ('Ground', ''.join(f'{round(int(color[1][i:i+2], 16)*.93):02x}' for i in (0, 2, 4)), color[2])
        floor(aceras, shade, mine.intersection(tones), acera, along)
        mine = mine.difference(tones)
    floor(tierra if color[2] in ('soil', 'grass') else aceras, color, mine, acera, along, offset=-.03 if color is DIRT2 else 0)
    left = left.difference(shape)
scene.riser(tierra, STAINED, holes.boundary.intersection(paved), lambda x, z: acera(x, z)-.035, acera, 5)
flora.tufts(scene, tierra, merge(holes, verge_link, verge_sur, bulb.buffer(-.3)).intersection(paved), lambda x, z: acera(x, z)-.03, 1.3, .2)
flora.tufts(scene, tierra, GREENS, acera, .5, .17)
around = merge(*[Point(p).buffer(1.9).difference(Point(p).buffer(1.15)) for p in PIERS]).intersection(median_e)
flora.tufts(scene, tierra, around, acera, 3, .3)
rims = median_e.difference(median_e.buffer(-.75)).difference(slant).intersection(paved)
flora.tufts(scene, tierra, rims, acera, .6, .2)
for _ in range(46):                                     # leaf litter and rubble on the worn median
    g = rng.choice([p for p in polygons(median_e.buffer(-.6)) if p.area > 20])
    west, north, east, south = g.bounds
    x, z = rng.uniform(west, east), rng.uniform(north, south)
    if g.contains(Point(x, z)) and not slant.contains(Point(x, z)):
        a, r = rng.uniform(0, tau), rng.uniform(.05, .17)
        tierra.solid(('Ground', rng.choice(('a39a8b', '8c8375', 'b0a58f')), 'plain'), *[[(*shift((x, z), (cos(a+k*pi/2), sin(a+k*pi/2)), r*f), acera(x, z)+h)
                     for k in range(4)] for f, h in ((1, -.02), (.7, r*.6))], foot=False)

# Plaza José Remón Cantera ------------------------------------------------------------------------------------
suelo = scene.part('Plaza', 'Near Piso de la plaza')
muros = scene.part('Plaza', 'Mid Muros y gradas')
detalle = scene.part('Plaza', 'Near Detalles de la plaza')
fountain = Polygon(points('w696184778')).buffer(0)
beds = [Polygon(points(r)).buffer(0) for r in ('w696184779', 'w696184780')]
ways = merge(*[LineString(points(r)).buffer(1.5, cap_style='flat', join_style='mitre') for r in ('w696184774', 'w696184775', 'w696184776', 'w1327659424', 'w1327659425')])
SW = points('w696184773')
sw_axis = axis(SW[1], SW[0])
sw_hole = Polygon([shift(SW[1], sw_axis, u, v) for u, v in ((0, -1.6), (9, -1.6), (9, 1.6), (0, 1.6))])
GATE = (-2384.9, 863.69)
gate_hole = Polygon([(-2386, 861.7), (-2383.1, 861.7), (-2383.1, 865.7), (-2386, 865.7)])
upper = platform.difference(merge(fountain, *beds, sw_hole, gate_hole))
floor(suelo, PATH, upper.intersection(ways), alto, LineString([(-2385, 882), (-2330, 882)]))
floor(suelo, PLAZA, upper.difference(ways), alto, LineString([(-2385, 882), (-2330, 882)]))
for bed in beds:
    inner = bed.buffer(-.18, join_style='mitre')
    scene._facets(suelo, STONE, bed.difference(inner), alto, None, .1)
    scene.riser(suelo, STONE, bed.boundary, alto, lambda x, z: alto(x, z)+.1, 8)
    scene.riser(suelo, STONE, inner.boundary, alto, lambda x, z: alto(x, z)+.1, 8)
    bald = merge(*[blob(rng.uniform(*bed.bounds[::2]), rng.uniform(*bed.bounds[1::2]), rng.uniform(1, 2.4), 9) for _ in range(6)]).intersection(inner)
    scene._facets(suelo, DRY, bald, alto, None, .07) if bald.geom_type == 'Polygon' else [scene._facets(suelo, DRY, g, alto, None, .07) for g in polygons(bald)]
    for g in polygons(inner.difference(bald)):
        scene._facets(suelo, LAWN, g, alto, None, .07)
    flora.tufts(scene, tierra, inner, lambda x, z: alto(x, z)+.07, .22, .13)
floor(suelo, TERRAZA, terrace.difference(Polygon(points('w1327659432')).buffer(0)), bajo, LineString([NB, SB]))
green = Polygon(points('w1327659432')).buffer(0).intersection(terrace).buffer(-.45)
for g in polygons(green):
    inner = g.buffer(-.2, join_style='mitre')
    scene._facets(suelo, STONE, g.difference(inner), bajo, None, .16)
    scene.riser(suelo, STONE, g.boundary, bajo, lambda x, z: TERRACE+.16, 8)
    for h in polygons(inner):
        scene._facets(suelo, LAWN, h, bajo, None, .12)
    flora.tufts(scene, tierra, inner, lambda x, z: TERRACE+.12, .8, .15)
floor(suelo, TERRAZA, terrace.intersection(Polygon(points('w1327659432')).buffer(0)).difference(merge(*polygons(green))), bajo, LineString([NB, SB]))
steps(muros, NA, na, -2.5, 3.1, 11.5, alto(*NA), TERRACE, TERRAZA)
steps(muros, SA, sa, -2.2, 2.6, 10.4, alto(*SA), TERRACE, TERRAZA)


def foot(x, z):
    """Lowest surface beside a plaza wall."""
    return min(acera(x, z), TERRACE)-.08


def slope(a, b, run):
    """Stair line: level along the flight that starts at a."""
    return lambda x, z: alto(*a)-(alto(*a)-TERRACE)*min(1, max(0, ((x-a[0])*b[0]+(z-a[1])*b[1])/run))


# Battered wall on Calle 22B: pale sloping face, dark upright band and rounded east end.
south_edge = LineString([(-2310.6, 908.35), (-2381.9, 934.96)])


def battered(x, z, crest=.3):
    """Section of the wall: foot, leaning pale face, darker upright band, top."""
    u = inset.project(Point(x, z))
    low, top = acera(x, z)-.05, alto(x, z)+crest-.28*(1-min(1, max(0, (-2310.6-x)/3)))
    knee = low+(top-low)*(.64+.06*sin(u*.35)+.03*sin(u*.9))
    lean = .6*min(1, (top-low)/1.4)
    return [(FACE22, lean, low), (FACE22, .06, knee), (WALLTOP, .12, knee+.02), (WALLTOP, .12, top), (WALLTOP, -.34, top), (WALLTOP, -.34, alto(x, z)-.3)]


FACE22 = ('Concrete', 'a7a297')
inset = LineString([shift(p, axis((-2310.6, 908.35), (-2381.9, 934.96)), 0, .55) for p in south_edge.coords])
CREST = [(0, 10.5, .3), (10.5, 23, .2), (23, 35, .37), (35, 49, .25), (49, 61.5, .42), (61.5, inset.length, .3)]   # top steps between pours
for s0, s1, crest in CREST:
    extrude(muros, LineString([inset.interpolate(s0), inset.interpolate(s1)]), -1, lambda x, z, c=crest: battered(x, z, c), .8)


def on_wall(u, k, proud=.014, crest=None):
    """Point of the wall skin: k 0 at the foot, 1 at the knee, 2 at the top."""
    (x, z), a = Frame(inset).at(u)
    rows = battered(x, z, crest or next(c for s0, s1, c in CREST if u <= s1+.01))
    (_, o0, h0), (_, o1, h1) = rows[:2] if k <= 1 else rows[2:4]
    k = k if k <= 1 else k-1
    o = o0+(o1-o0)*k+proud
    return x+a[1]*o, z-a[0]*o, h0+(h1-h0)*k+.004


rng.getrandbits(32*4055)                                # keeps the plants below where they were reviewed
seeds = Random(22)
GRAIN = [[seeds.random() for _ in range(32)] for _ in range(512)]


def noise(x, y):
    """Smooth value noise, 0 to 1."""
    i, j = int(x//1), int(y//1)
    s, t = smooth(x-i), smooth(y-j)
    a, b, c, d = (GRAIN[(i+di) % 512][(j+dj) % 32] for di, dj in ((0, 0), (1, 0), (0, 1), (1, 1)))
    return (a*(1-s)+b*s)*(1-t)+(c*(1-s)+d*s)*t


def damp(u, k):
    """Damp on the wall: broad clouds, runs and fine mottling. Densest under the dark band, with a little at the foot."""
    cloud = .24*noise(u/1.1, k*1.6)+.36*noise(u/.47+90, k*1.1+7)+.4*noise(u/.6+200, k*4+13)
    if k > 1:
        return .55*cloud+.45*(k-1)                       # upright band: darker towards its top
    return 1.3*cloud+.5*k**1.2+.3*max(0, 1-k/.2)*noise(u/1.7+300, 2.5)


def mottle(k0, k1, rows, width, share, colors):
    """Flat patches between contour lines of damp(), from pale at the rim to dark inside, over a share of the strip."""
    grid, cells = {}, []
    for s0, s1, crest in CREST:
        s0, s1 = max(s0, .6), min(s1, inset.length-.5)
        n = ceil((s1-s0)/width)
        for i in range(n):
            for j in range(rows):
                cells.append([(s0+(s1-s0)*(i+di)/n, k0+(k1-k0)*(j+dj)/rows, crest) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))])
    for c in cells:
        for u, k, _ in c:
            grid[u, k] = damp(u, k)
    ranked = sorted(grid.values())
    levels = [ranked[int((len(ranked)-1)*(1-share*(1-i/len(colors))**1.25))] for i in range(len(colors))]+[9]
    for c in cells:
        for tri in ((c[0], c[1], c[2]), (c[0], c[2], c[3])):
            values = [grid[q[:2]] for q in tri]
            for color, lo, hi in zip(colors, levels, levels[1:]):
                if max(values) <= lo or min(values) >= hi:
                    continue
                shape = [(*q, v) for q, v in zip(tri, values)]
                for level, sign in ((lo, 1), (hi, -1)):
                    cut = []
                    for q, r in zip(shape, shape[1:]+shape[:1]):
                        dq, dr = sign*(q[3]-level), sign*(r[3]-level)
                        if dq >= 0:
                            cut.append(q)
                        if dq*dr < 0:
                            cut.append(tuple(v+(w-v)*dq/(dq-dr) for v, w in zip(q, r)))
                    shape = cut
                if len(shape) < 3 or abs(sum(q[0]*r[1]-r[0]*q[1] for q, r in zip(shape, shape[1:]+shape[:1]))) < 1e-6:
                    continue
                normal = Frame(inset).at(shape[0][0])[1]
                corners = [on_wall(u, k, .014, crest) for u, k, crest, _ in shape]
                for i in range(1, len(corners)-1):
                    fan = corners[0], corners[i], corners[i+1]
                    if Polygon([(hypot(q[0]-fan[0][0], q[1]-fan[0][1]), q[2]) for q in fan]).area > 1e-6:
                        quad(detalle, color, (normal[1], -normal[0], .2), *fan)
    print('mottled share', round(sum(v > levels[0] for v in ranked)/len(ranked), 2))


mottle(0, 1, 7, .235, .45, [('Concrete', blend('a7a297', '66625a', t)) for t in (.24, .44, .62, .8, .96)])
mottle(1.02, 2, 2, .42, .5, [('Concrete', blend(WALLTOP[1], '55534e', t)) for t in (.25, .55)])
for u in (14, 29.5, 43, 57):                             # drain slots
    a = Frame(inset).at(u)[1]
    quad(detalle, ('Concrete', '4f4c47'), (a[1], -a[0], .2), *[on_wall(u+du, k, .034) for du, k in ((-.3, .42), (.3, .42), (.3, .56), (-.3, .56))])
# Corner block that ends the wall beside the south flight, on a plain footing that seals the joints.
e, d = (-2310.6, 908.35), axis((-2310.6, 908.35), (-2381.9, 934.96))
box = [shift(e, d, u, v) for u, v in ((-.3, -.02), (1.9, -.02), (1.9, 1.75), (-.3, 1.75))]
muros.solid(WALL, *[[(*q, h) for q in box] for h in (min(acera(*e), TERRACE)-.1, alto(*e)+.12)])
footing = [shift(e, d, u, v) for u, v in ((-1.2, -.9), (2.6, -.9), (2.6, 2.6), (-1.2, 2.6))]
floor(suelo, WALKS, Polygon(footing), lambda x, z: min(acera(x, z), TERRACE)-.03, size=2)
# North retaining wall above the lawn.
wall(muros, LineString([(-2384.94, 846.93), (-2318.27, 867.95), shift(NA, na, 0, -2.5)]), -1, .32, lambda x, z: acera(x, z)-.1, lambda x, z: alto(x, z)+.38, WALLTOP, WALL)
# Relief wall: projecting coping, pilasters and plain raised panels.
path = LineString(relief)
wall(muros, path, -1, .4, lambda x, z: TERRACE-.05, lambda x, z: alto(x, z)+.02, ('Concrete', '8f897e'), CAP, .42, 2.5)
frame = Frame(path)
s, i = .5, 0
while s < path.length-1.6:
    w = (1.5, 2.1, 1.2, 1.8)[i % 4]
    p, a = frame.at(s+w/2)
    top = alto(*p)-.34
    inner = [shift(p, a, u, v) for u, v in ((-w/2+.06, 0), (w/2-.06, 0), (w/2-.06, -.1), (-w/2+.06, -.1))]
    detalle.solid(('Concrete', ('a39c8f', '9a9386', 'aaa396')[i % 3]), *[[(*q, h) for q in inner] for h in (TERRACE+.35, top)])
    for k in range(3):                                   # plain blocks stand for the worn figures
        u, h = -w/2+.3+k*(w-.6)/2, rng.uniform(.5, 1)
        q = [shift(p, a, u+du, v) for du, v in ((-.13, -.09), (.13, -.09), (.13, -.17), (-.13, -.17))]
        detalle.solid(('Concrete', '8a8377'), *[[(*c, e) for c in q] for e in (TERRACE+.45, TERRACE+.45+h)])
    s, i = s+w+.16, i+1
# Stair cheeks and the corner bed beside the south flight.
for a, d, v, run, k in ((NA, na, 3.1, 11.5, 1), (SA, sa, -2.2, 10.4, -1), (SA, sa, 2.6, 10.4, 1), (NA, na, -2.5, 11.5, -1)):
    top = slope(a, d, run)
    wall(muros, LineString([shift(a, d, .01, v), shift(a, d, run, v)]), k, -.28 if k > 0 else -.28, lambda x, z: TERRACE-.6, lambda x, z, top=top: top(x, z)+.34, WALL, CAP, 0, 1.3)
corner = platform.intersection(wedge_cut)
# Steps and gate on the west and south-west edges.
p = SW[1]
steps(muros, p, sw_axis, -1.6, 1.6, 2.4, alto(*p), acera(*SW[0]), PLAZA)
floor(suelo, WALKS, sw_hole.intersection(platform).difference(Polygon([shift(p, sw_axis, u, v) for u, v in ((-.01, -1.6), (2.4, -1.6), (2.4, 1.6), (-.01, 1.6))])), lambda x, z: acera(*SW[0]), None)
for v in (-1.6, 1.6):
    wall(muros, LineString([shift(p, sw_axis, 0, v), shift(p, sw_axis, 7.2, v)]), 1, .2, lambda x, z: acera(x, z)-.4, lambda x, z: alto(x, z)+.25, WALLTOP, CAP)
steps(muros, (-2383.1, 863.69), (-1, 0), -2, 2, 1.9, alto(-2383.1, 863.7), acera(*GATE), PLAZA)
for z, k in ((861.7, 1), (865.7, -1)):
    wall(muros, LineString([(-2385.2, z), (-2383.1, z)]), k, .2, lambda x, z: acera(x, z)-.3, lambda x, z: alto(x, z)+.1, WALLTOP, CAP)
scene.riser(muros, WALLTOP, LineString([(-2384.93, 846.93), (-2384.9, 861.7)]), lambda x, z: ground(x, z)-.1, lambda x, z: alto(x, z)+.12, 6)
scene.riser(muros, WALLTOP, LineString([(-2384.9, 865.7), (-2384.78, 936.02)]), lambda x, z: ground(x, z)-.1, lambda x, z: alto(x, z)+.12, 6)
rim = scene.part('Plaza', 'Near Remates')
for a, b in (((-2384.72, 847.2), (-2384.72, 861.7)), ((-2384.72, 865.7), (-2384.6, 929))):
    wall(rim, LineString([a, b]), 1, .3, lambda x, z: alto(x, z)-.02, lambda x, z: alto(x, z)+.13, WALL, CAP)
    railing(rim, [(a[0]+.14, a[1]), (b[0]+.14, b[1])], lambda x, z: alto(x, z)+.12, 1.9, .16, BLACK, 2.6)
for z in (861.5, 865.9):
    rim.bar(WALL, (-2384.6, z), (1, 0), .5, .5, acera(*GATE)-.1, alto(-2384, z)+2.3)
    rim.bar(CAP, (-2384.6, z), (1, 0), .62, .62, alto(-2384, z)+2.3, alto(-2384, z)+2.42)
railing(rim, [(-2384.5, 865.6), (-2383.0, 867.1)], lambda x, z: alto(x, z)+.03, 1.95, .14, BLACK, 1.1)
# Low dark wall of the lawn, with a steel fence on its western part.
low_line = LineString([(-2306.5, 863.3), (-2316.32, 860.12), *points('w1327659429')[1:6]])
wall(muros, low_line, 1, .28, lambda x, z: acera(x, z)-.1, lambda x, z: acera(x, z)+.62, ('Concrete', '6f6b62'), ('Concrete', '8a857b'), .03)
railing(rim, points('w1327659429')[1:6], lambda x, z: acera(x, z)+.6, 1.5, .17, BLACK, 2.6)
railing(rim, [(-2384.85, 836.6), (-2384.85, 846.6)], lambda x, z: prado(x, z), 2, .17, BLACK, 2.6)
pasto = lawn.difference(low_line.buffer(.1))
dry = merge(*[blob(x, z, r, 10) for x, z, r in ((-2330, 857, 3.6), (-2350, 845, 3.4), (-2313, 865, 2.6), (-2368, 842, 2.4), (-2340, 846, 1.8))]).intersection(pasto)
floor(tierra, DIRT, dry, prado)
floor(tierra, LAWN, pasto.difference(dry), prado)
flora.tufts(scene, tierra, pasto, prado, .3, .15)

# Fountain: pale blue basin with a raised rim and two jets' bases. The monolith rises from its north arm.
rim_line = [g for g in polygons(fountain)]
for g in rim_line:
    inner = g.buffer(-.42, join_style='mitre')
    scene._facets(detalle, ('Ground', 'a8a398', 'plain'), g.difference(inner), alto, None, .45)
    scene.riser(muros, WALLTOP, g.boundary, lambda x, z: alto(x, z)-.05, lambda x, z: alto(x, z)+.45, 9)
    for h in polygons(inner):
        scene.riser(detalle, BASIN, h.boundary, lambda x, z: alto(x, z)+.05, lambda x, z: alto(x, z)+.45, 9)
        scene._facets(muros, WATER, h, alto, None, .24)
for x in (-2371, -2363, -2355, -2347):
    f = kit.Local(detalle, x, 889.6, alto(x, 889.6)+.2)
    f.lathe([WALLTOP, CAP, PALE], [(.55, 0), (.4, .22), (.13, .26), (.05, .8)], 8)

MONO = (-2332.9, 878.4)
m = axis((-2333.93, 871.79), (-2327.06, 875.67))
shaft, joints = scene.part('Plaza', 'Monolito'), scene.part('Plaza', 'Near Juntas del monolito')
H, base, SLIM = 18.6, alto(*MONO), .8


def block(part, color, u0, u1, v0, v1, lo, hi, top=None):
    """Box in the monolith frame; top gives a smaller upper face."""
    t = top or (u0, u1, v0, v1)
    part.solid(color, [(*shift(MONO, m, u*SLIM, v*SLIM), base+lo) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))],
               [(*shift(MONO, m, u*SLIM, v*SLIM), base+hi) for u, v in ((t[0], t[2]), (t[1], t[2]), (t[1], t[3]), (t[0], t[3]))])


block(shaft, ('Concrete', '8d8a82'), -3.1, 3.1, -2.6, 2.6, -.1, .75)
block(shaft, ('Concrete', '7c8288'), .78, 1.3, -1.5, 1.5, .75, H-1.1)                   # dark joint between the two blades
block(shaft, SHAFT[0], -2.55, .78, -1.9, 1.9, .75, H-2.6)
block(shaft, SHAFT[0], -2.55, .78, -1.9, 1.9, H-2.6, H, (-1.7, .78, -1.55, 1.55))
block(shaft, SHAFT[1], 1.3, 2.55, -1.65, 1.65, .75, H-3)
block(shaft, SHAFT[1], 1.3, 2.55, -1.65, 1.65, H-3, H-.7, (1.3, 1.85, -1.35, 1.35))
for k in range(12):                                      # stone courses, a hair proud of the core
    h0, h1 = .85+1.22*k, .85+1.22*k+1.18
    for (u0, u1, v) in ((-2.55, .78, 1.9), (1.3, 2.55, 1.65)):
        cols = 3 if u1-u0 > 2 else 1
        for i in range(cols):
            a, b = u0+(u1-u0)*i/cols, u0+(u1-u0)*(i+1)/cols
            tint = rng.choice((*SHAFT, ('Concrete', '92979b')))
            for sign in (-1, 1):
                w = sign*(v+.035)
                quad(joints, tint, (-m[1]*sign, m[0]*sign, 0), *[(*shift(MONO, m, u*SLIM, w*SLIM), base+h) for u, h in
                     ((a+.02, h0), (b-.02, h0), (b-.02, h1), (a+.02, h1))])
    for u, v, sign in ((-2.58, 1.9, -1), (2.58, 1.65, 1)):
        for c in (-1, 0):
            tint = rng.choice((*SHAFT, ('Concrete', '92979b')))
            quad(joints, tint, (m[0]*sign, m[1]*sign, 0), *[(*shift(MONO, m, u*SLIM, w*SLIM), base+h) for w, h in
                 ((c*v+.02, h0), (c*v+v-.02, h0), (c*v+v-.02, h1), (c*v+.02, h1))])

# Railings, hedges and gate on the promenade side --------------------------------------------------------------
verja = scene.part('Plaza', 'Near Verja del paseo')
plinth = LineString([(-2306.55, 863.4), (-2308.3, 901), (-2308.9, 903.1)])
wall(muros, plinth, -1, .25, lambda x, z: acera(x, z)-.1, lambda x, z: max(acera(x, z)+.22, TERRACE+.08), WALL, CAP)
railing(verja, [(x-.12, z) for x, z in plinth.coords], lambda x, z: max(acera(x, z)+.22, TERRACE+.08)-.02, 1.45, .15, STEEL, 2.5)
for a, b in (((-2308.95, 903.1), (-2307.2, 904.1)), ((-2310.2, 908), (-2308.4, 907.4))):      # open gate leaves
    railing(verja, [a, b], lambda x, z: acera(x, z)+.03, 1.6, .15, STEEL, 2.2)
setos = scene.part('Jardines', 'Near Setos')
for a, b, high in (((-2309.5, 890.5), (-2309.9, 900.3), 1.05), ((-2309.2, 877.2), (-2309.4, 880.6), 1), ((-2308.6, 864.8), (-2308.8, 868.6), 1), ((-2309.3, 883.4), (-2309.4, 886), .8)):
    flora.hedge(scene, setos, [a, b], lambda x, z: TERRACE if z > 870 else prado(x, z), 1.3, high)
    scene.counts['setos'] += 1
for s in (9, 15, 21):
    (x, z), a = Frame(path).at(s, -3.4)
    kit.concrete_bench(detalle, x, z, TERRACE+.01, a)

# Parque de los Mil Días ----------------------------------------------------------------------------------------
parque = scene.part('Parque', 'Mid Jardinera')
planter = nose(island.buffer(-2.5), 1.6)
entry = Polygon([shift((-2264.5, 892.5), axis((-2264.5, 892.5), (-2262, 882)), u, v) for u, v in ((-9, -1.3), (10.5, -1.3), (10.5, 1.3), (-9, 1.3))])
pad = merge(entry, Point(-2261.9, 881).buffer(3.1, 10)).intersection(planter.buffer(.5))
for g in polygons(nose(planter.difference(pad), .35)):
    inner = g.buffer(-.28)
    scene.riser(parque, ('Concrete', 'c3bfc4'), g.boundary, lambda x, z: acera(x, z)-.05, lambda x, z: acera(x, z)+.5, 4)
    scene.sheet(parque, ('Ground', 'c9c5c6', 'plain'), g.difference(inner), acera, offset=.5)
    bald = blob(-2267, 879, 2.4, 9).intersection(inner)
    scene.riser(tierra, ('Concrete', 'b0acae'), inner.boundary, lambda x, z: acera(x, z)+.3, lambda x, z: acera(x, z)+.5, 4)
    scene.sheet(tierra, DIRT, bald, acera, offset=.36)
    scene.sheet(tierra, LAWN, inner.difference(bald), acera, offset=.36)
    flora.tufts(scene, tierra, inner, lambda x, z: acera(x, z)+.36, .5, .18)
memo = scene.part('Parque', 'Mid Memorial de los Mil Días')
mx, mz = -2261.6, 880.2
f = kit.Local(memo, mx, mz, acera(mx, mz), axis((mx, mz), (mx+.87, mz+.2)))
f.box(CAP, -1.5, 1.5, -.95, .95, -.05, .2)
f.box(WALL, -1.15, 1.15, -.65, .65, .2, .42)
f.prism(('Concrete', '8a8a86'), [(-.28, .42), (.3, .42), (.2, 2.35), (-.16, 2.6)], -.85, .85)
f.box(('Metal', '6b5433'), -.55, .55, .22, .34, 1.15, 1.95)

# Trees ---------------------------------------------------------------------------------------------------------------
clear = Clear(merge(zebras, scene.detail.buffer(.3)))
for x, z in PIERS:
    clear.add(x, z, 1.4)
number = 0


def plant(kind, x, z, h, **options):
    global number
    number += 1
    near, core = scene.part('Arbolado', f'Near Copa {number:02}'), scene.part('Arbolado', f'Mid Tronco {number:02}')
    kind(scene, near, core, x, z, h-.04, **options)
    clear.add(x, z, .8)
    scene.counts[kind.__name__] += 1


broad, airy = flora.broad_tree, flora.feathery_tree
for kind, x, z, tall, spread in ((broad, -2350.16, 844.87, 16.5, 8.6), (broad, -2329.4, 856.91, 17.5, 9), (airy, -2313.18, 865.83, 10.5, 6.4)):   # mapped
    plant(kind, x, z, prado(x, z), height=tall, spread=spread)
for kind, x, z, tall, spread in ((broad, -2358.35, 869.57, 13, 6.8), (broad, -2350.71, 907.49, 16.5, 8.6), (broad, -2372.99, 918.87, 12, 7),
                                 (broad, -2369.79, 904.1, 14, 6.4), (airy, -2373.59, 874.27, 11.5, 5.8)):   # mapped
    plant(kind, x, z, alto(x, z)+.07, height=tall, spread=spread)
for kind, x, z, tall, spread in ((airy, -2341.5, 910.2, 10.5, 5.4), (airy, -2364.5, 864.3, 7.6, 3.8), (airy, -2376, 913, 7, 3.4), (broad, -2347.5, 873.6, 9.5, 4.6)):   # seen in photos
    plant(kind, x, z, alto(x, z)+.07, height=tall, spread=spread)
plant(flora.round_tree, -2313.5, 907.1, alto(-2313.5, 907.1), height=4, spread=1.5, clipped=False)
for kind, x, z, tall, spread in ((broad, -2268.82, 878.44, 9, 5.6), (broad, -2262.94, 887.81, 8.4, 5.2)):   # mapped
    plant(kind, x, z, acera(x, z)+.36, height=tall, spread=spread)
plant(flora.palm, -2272.1, 873.6, acera(-2272.1, 873.6)+(.36 if planter.contains(Point(-2272.1, 873.6)) else 0), height=5.4, reach=2.3)
# Calle 23 Este and the Assembly block. The first four are mapped, the others stand behind the long wall in photos.
for kind, x, z, tall, spread in ((broad, -2205.73, 935.58, 10.5, 3.4), (broad, -2193.97, 902.79, 6.6, 2.9), (airy, -2173.52, 921.55, 8.5, 4.4), (broad, -2250.8, 972.11, 8, 3.3),
                                 (broad, -2193.6, 966.4, 10, 4.2), (airy, -2200.2, 955.6, 8, 3.6), (broad, -2185.4, 979.4, 9.2, 3.9), (broad, -2212.6, 941.5, 7.6, 3.1)):
    gap, near = deck.distance(Point(x, z))-spread, scene.buildings.distance(Point(x, z))
    print('tree', x, z, 'deck gap', round(gap, 1), 'building', round(near, 1), 'paved', walk.contains(Point(x, z)))
    if gap > 2 and near > 1.5:
        plant(kind, x, z, acera(x, z) if walk.contains(Point(x, z)) else ground(x, z)-.08, height=tall, spread=spread)


def snap(x, z, room=.45):
    """Nearest paved point with some room around it."""
    inner = walk.buffer(-room)
    p = Point(x, z)
    if inner.contains(p):
        return x, z
    q = nearest_points(p, inner)[1]
    return (q.x, q.y) if q.distance(p) < 6 else (x, z)


# Furniture --------------------------------------------------------------------------------------------------------------
muebles = scene.part('Mobiliario', 'Near Mobiliario')
postes = scene.part('Mobiliario', 'Mid Postes')
puestos = scene.part('Mobiliario', 'Near Puestos')


def post(x, z, a, tall=8.5, arms=1, level=None):
    """Street light, if the spot is paved and clear of the deck."""
    x, z = snap(x, z) if level is None else (x, z)
    p = Point(x, z)
    if (level is None and not walk.contains(p)) or (tall > 5 and deck.distance(p) < 2.2) or clear.hits(x, z, .5):
        print('no light', x, z, walk.contains(p), round(deck.distance(p), 1))
        return
    clear.add(x, z, .5)
    kit.light_pole(postes, x, z, (level or acera)(x, z), a, tall, arms)
    scene.counts['luminarias'] += 1


def semaforo(x, z, a, heads=1):
    """Short signal post under the deck. Heads look toward -a."""
    x, z = snap(x, z)
    h = acera(x, z)
    postes.post(('Metal', '55595b'), (x, z), (x, z), h, h+3.4, .07, .06, 6)
    kit._head(kit.Local(postes, x, z, h, a), .22, 2.35)
    if heads > 1:
        kit._head(kit.Local(postes, x, z, h, (-a[1], a[0])), .22, 2.35)
    clear.add(x, z, .4)
    scene.counts['semáforos'] += 1


ax = Frame(axis_mid)
for s, arms in ((6, 2), (24, 2)):
    (x, z), a = ax.at(s)
    post(x, z, a, 9.5, arms)
for x, z, a, tall in ((-2301.5, 906.5, (.2, -.98), 9), (-2303.2, 892, (-.2, -.98), 8.5), (-2282.2, 797, (.18, -.98), 8.5), (-2269.6, 896.6, (-.83, .55), 8), (-2256.2, 889.6, (-.83, .55), 8),
                      (-2243.9, 846.6, (.55, .83), 8), (-2232.6, 858.2, (.83, -.55), 8), (-2206.5, 863.2, (-.8, -.6), 8.5), (-2284.1, 938, (.2, -.98), 8.5), (-2304.6, 923.2, (-.95, -.3), 8.5),
                      (-2338.6, 920.4, (.94, -.35), 9), (-2368.6, 931, (.94, -.35), 9), (-2264.6, 786, (-.1, 1), 8.5)):
    post(x, z, a, tall)
for x, z in ((-2330.5, 909.8), (-2379, 896), (-2379, 870), (-2340.6, 897.6), (-2343, 867.4)):         # black lanterns of the plaza
    h = alto(x, z)
    f = kit.Local(postes, x, z, h)
    f.lathe(BLACK, [(.14, 0), (.09, .3), (.05, .5), (.045, 3.3)], 6)
    f.lathe([BLACK, PALE, BLACK], [(.07, 3.3), (.13, 3.4), (.2, 3.8), (.03, 4.05)], 6)
    scene.counts['faroles'] += 1
for i, (du, dv) in enumerate(((0, 0), (.7, .25), (.25, .85), (1, .95))):                       # slender poles with red bowls
    x, z = -2312.9+du, 896+dv
    f = kit.Local(detalle, x, z, TERRACE)
    f.lathe(PALE, [(.05, 0), (.035, 4.3+.25*(i % 2))], 5)
    f.lathe(('Metal', '9a4a35'), [(.06, 4.3+.25*(i % 2)), (.3, 4.5+.25*(i % 2)), (.33, 4.62+.25*(i % 2))], 8)
kit.traffic_signal(postes, -2296.2, 920.9, acera(-2296.2, 920.9), (-.96, -.28), 4.6)
kit.traffic_signal(postes, -2236.2, 891.2, acera(-2236.2, 891.2), (.83, -.56), 3.2)
kit.traffic_signal(postes, -2277.5, 914.6, acera(-2277.5, 914.6), (.98, .2), 4.4)
for x, z, a, n in ((-2274.6, 870.6, (.2, 1), 2), (-2239.6, 871.4, (.83, .55), 2), (-2225.6, 886.5, (-.6, -.8), 1), (-2290.9, 849.4, (-.9, -.4), 1), (-2221.6, 868.9, (.5, .85), 1), (-2259.5, 842.2, (.6, .8), 1)):
    semaforo(x, z, a, n)
SIGNS = [(-2283.5, 866.3, (0, 1), 'c9ccc8', 'square', 2.6), (-2351.5, 916.6, (.3, -.95), 'eceae4', 'square', 2.5), (-2223.2, 900.4, (-.55, -.84), 'eceae4', 'square', 2.7), (-2220.2, 905.2, (-.55, -.84), 'd9b23a', 'square', 2.6),
         (-2241.9, 866.3, (-.9, -.4), '5b5f5f', 'square', 2.9), (-2298.6, 905.6, (.2, -.98), 'eceae4', 'square', 2.5), (-2209.4, 903.2, (.55, .84), 'a33a30', 'square', 2.4), (-2328, 847.6, (.8, .6), 'eceae4', 'square', 2.5)]
for x, z, a, color, shape, tall in SIGNS:
    level = alto if platform.contains(Point(x, z)) else prado if lawn.contains(Point(x, z)) else acera
    x, z = snap(x, z) if level is acera else (x, z)
    kit.sign_post(muebles, x, z, level(x, z), a, color, shape, tall)


def totem(x, z, a, color):
    """Freestanding advertising panel, blank."""
    x, z = snap(x, z, .7)
    f = kit.Local(muebles, x, z, acera(x, z), a)
    f.box(('Metal', 'b5b8b6'), -.66, .66, -.13, .13, 0, 2.55)
    for s in (-1, 1):
        f.panel(('Metal', color), '+v' if s > 0 else '-v', s*.142, -.53, .53, .55, 2.35)
    f.box(('Metal', '5d6163'), -.7, .7, -.17, .17, 0, .12)
    scene.counts['tótems'] += 1


totem(-2225.4, 896.9, (.55, .84), '2c3f8e')
totem(-2303.8, 872.8, (.2, .98), 'd8d6cf')
totem(-2229.5, 861.6, (.8, -.6), '2f8f8c')


def valla(x, z, a, tall=1):
    """Steel crowd barrier, 2.2 m long, or a taller site fence panel."""
    f = kit.Local(muebles, x, z, acera(x, z), a)
    for w in (.18, 1.04*tall):
        f.box(STEEL, -1.08, 1.08, -.017, .017, w, w+.035, foot=True)
    for i in range(14):
        u = -1.08+2.16*i/13
        r = .019 if i in (0, 13) else .009
        for v in (-1, 1):
            f.panel(STEEL, '+v' if v > 0 else '-v', v*.009, u-r, u+r, .2 if 0 < i < 13 else .02, 1.06*tall)
    for u in (-.85, .85):
        f.box(STEEL, u-.02, u+.02, -.3, .3, .0, .03)
    scene.counts['vallas'] += 1


fence = strip(JUSTO_E, -5.35, -5.45)
f = Frame(JUSTO_E)
for i in range(9):
    (x, z), a = f.at(12.2+2.28*i, -5.6)
    if walk.contains(Point(x, z)):
        valla(x, z, shift((0, 0), a, 1, rng.uniform(-.05, .05)))
f = Frame(NORTE)
for i in range(7):
    (x, z), a = f.at(112+2.3*i, -5)
    if walk.contains(Point(x, z)):
        valla(x, z, a)
for q in (57.2, 59.5, 61.9, 64.2):
    valla(*beside_wall((q, .45))[0], (.937, -.35), 1.75)


def tarp(f, color, half, deep, low, high, over=.3):
    """Four-sided canopy on posts with a short valance and a visible underside."""
    for u in (-half, half):
        for v in (-deep, deep):
            f.box(STEEL, u-.025, u+.025, v-.025, v+.025, 0, low, top=False)
    eave = [(-half-over, -deep-over), (half+over, -deep-over), (half+over, deep+over), (-half-over, deep+over)]
    for p, q in zip(eave, eave[1:]+eave[:1]):
        out = ((p[0]+q[0])/2, (p[1]+q[1])/2)
        f.facing(color, (*out, 2), (*p, low), (*q, low), (0, 0, high))
        f.facing(color, (-out[0], -out[1], -2), (p[0], p[1], low-.01), (q[0], q[1], low-.01), (0, 0, high-.04))
        f.facing(color, (*out, 0), (*p, low-.22), (*q, low-.22), (*q, low), (*p, low))


GOODS = [('Concrete', c) for c in ('c9543a', 'd9a441', '3f7d5b', '4a6fa5', 'e2dccb', '8c4a6b', 'dd7f35', '6f8f3c')]


def goods(f, u0, u1, v0, v1, w, n, size=.16):
    for _ in range(n):
        u, v, s = rng.uniform(u0, u1), rng.uniform(v0, v1), size*rng.uniform(.6, 1.2)
        f.box(rng.choice(GOODS), u-s, u+s, v-s*.7, v+s*.7, w, w+s*rng.uniform(.6, 1.6))


def kiosk(x, z, a, half, roof, cloth, back='5f5347'):
    """Timber stall: counter to the street (+v), shelves on the back, tilted metal roof."""
    f = kit.Local(puestos, x, z, acera(x, z), a)
    wood = ('Concrete', '6d5844')
    for u in (-half, 0, half):
        f.box(wood, u-.045, u+.045, .86, .95, 0, 2.38, top=False)
        f.box(wood, u-.045, u+.045, -.95, -.86, 0, 2.2, top=False)
    f.prism(('Concrete', roof), [(-1.3, 2.16), (1.45, 2.4), (1.45, 2.45), (-1.3, 2.21)], -half-.3, half+.3)
    for i in range(int(half*2/.35)):                     # corrugation
        u = -half-.2+.35*i
        f.prism(('Concrete', roof), [(-1.28, 2.215), (1.43, 2.452), (1.43, 2.475), (-1.28, 2.24)], u, u+.09)
    f.box(('Concrete', back), -half, half, -.93, -.87, .1, 2.15)
    for u in (-half, half):
        f.box(('Concrete', back), u-.03, u+.03, -.9, .35, .1, 2.1)
    f.box(('Concrete', cloth), -half, half, .25, .95, .78, .84, foot=True)
    f.panel(('Concrete', cloth), '+v', .965, -half, half, .5, .84)
    f.box(wood, -half, half, .3, .9, .3, .34, foot=True)
    for w in (1.05, 1.45, 1.82):
        f.box(wood, -half+.05, half-.05, -.87, -.6, w, w+.03, foot=True)
        goods(f, -half+.2, half-.2, -.8, -.68, w+.03, int(half*5), .1)
    goods(f, -half+.2, half-.2, .38, .82, .84, int(half*6), .15)
    scene.counts['puestos'] += 1


lf = Frame(ENLACE)
# Row along the link: the photos show these set back from a cracked slab.
for s, v, half, roof, cloth in ((27.6, 10.6, 1.9, '8d8a82', 'b5412f'), (22.9, 10.2, 1.6, 'b5b2a8', 'b5412f'), (17.2, 8.6, 1.5, 'b59a52', 'e0ddd3'), (13.2, 8.2, 1.5, '8f9391', '5a2f3c')):
    (x, z), a = lf.at(s, v)
    a = (-a[0], -a[1])                                  # counters face the kerb
    if walk.contains(Point(x, z).buffer(1)) and deck.distance(Point(x, z)) > -1:
        kiosk(x, z, a, half, roof, cloth)
        clear.add(x, z, 2.2)
    else:
        print('no stall', round(x, 1), round(z, 1))
for x, z, color, r in ((-2247.9, 850.9, '35383a', 1.5), (-2240.4, 853.3, '8c6a54', 1.6), (-2236.5, 857.6, 'd0a63c', 1.35), (-2302.4, 898.4, '2f5fc0', 1.5), (-2231.9, 852.4, 'c8452f', 1.4),
                       (-2289.9, 833.2, 'b9792f', 1.3), (-2296.9, 830.9, 'd8d8ce', 1.3), (-2221.5, 851.5, '3c6fb5', 1.4),
                       (-2217.5, 865, 'b9473a', 1.3), (-2243.6, 845.5, 'd9cfa8', 1.4), (-2298.8, 833.6, '4d7f5a', 1.3)):
    if not walk.contains(Point(x, z)):
        print('no umbrella', x, z)
        continue
    h = acera(x, z)
    kit.umbrella(puestos, x, z, h, color, r)
    f = kit.Local(puestos, x, z, h, (cos(x), sin(x)))
    f.box(('Concrete', '8a7a66'), -.75, .75, .35, .95, .68, .73, foot=True)
    for u in (-.68, .68):
        for v in (.4, .9):
            f.box(BLACK, u-.02, u+.02, v-.02, v+.02, 0, .68, top=False)
    goods(f, -.6, .6, .45, .85, .73, 9, .13)
    clear.add(x, z, 1.5)
    scene.counts['sombrillas'] += 1
for x, z, a, color in ((-2235.6, 853.6, (.83, -.56), '3560a8'), (-2227.3, 848.3, (.83, -.56), 'd7d9d6'), (-2231.2, 847.2, (.83, -.56), '2e4b86'), (-2223.9, 856.5, (.83, -.56), '2f6f6a'),
                       (-2241.5, 849.6, (.83, -.56), '3560a8')):
    if walk.buffer(.1).contains(Point(x, z)):
        f = kit.Local(puestos, x, z, acera(x, z), a)
        tarp(f, ('Concrete', color), 1.3, 1.1, 2.15, 2.95)
        f.box(('Concrete', '4a4f86'), -1.15, 1.15, .2, .95, .3, .78)
        goods(f, -1, 1, .3, .85, .78, 12, .15)
        scene.counts['toldos'] += 1

# Hydrant, bins, benches, skip and bags.
f = kit.Local(muebles, -2210.8, 865.9, acera(-2210.8, 865.9))
red = ('Metal', 'b3302a')
f.lathe(red, [(.13, 0), (.13, .06), (.09, .08), (.09, .52), (.12, .54), (.1, .64), (.03, .72)], 8)
f.box(red, -.17, .17, -.05, .05, .36, .46, foot=True)
for x, z, a in ((-2300.9, 888, (.2, -.98)), (-2273.9, 888, (.2, -.98)), (-2226.6, 866, (.8, -.6)), (-2251.5, 850.4, (.8, .6)), (-2284.3, 926, (.2, -.98)), (-2285.1, 806, (.2, -.98))):
    if walk.contains(Point(x, z)) and not clear.hits(x, z, .3):
        kit.bin(muebles, x, z, acera(x, z), a, '5f6a58')
        scene.counts['papeleras'] += 1
for x, z, a, style in ((-2345, 879.8, (1, 0), 'slab'), (-2356, 879.9, (1, 0), 'slab'), (-2367, 880, (1, 0), 'slab'), (-2345.5, 899.2, (1, 0), 'slab'), (-2357, 899, (1, 0), 'slab'), (-2368, 899, (1, 0), 'slab'),
                       (-2325.8, 900.3, (.45, .89), 'slab'), (-2338.2, 915.7, (.94, -.34), 'back'), (-2355.8, 923.6, (.94, -.34), 'back'), (-2379.5, 885.5, (0, 1), 'back'), (-2379.5, 905, (0, 1), 'back')):
    kit.concrete_bench(detalle, x, z, alto(x, z), a, style)
    scene.counts['bancas'] += 1
for x, z in ((-2379.6, 899.5), (-2342.5, 880.4), (-2331.5, 912.3)):
    kit.bin(detalle, x, z, alto(x, z), (1, 0), '4f5b4b')
kit.transformer(detalle, -2357.6, 899.6, alto(-2357.6, 899.6), (1, 0))
kit.cabinet(detalle, -2354.9, 899.7, alto(-2354.9, 899.7), (1, 0), 'grey')
bx, bz = snap(-2214.1, 918.6, .75)
f = kit.Local(muebles, bx, bz, acera(bx, bz), (.55, .84))
f.prism(('Metal', '4c5b3f'), [(-.55, .1), (.55, .1), (.75, 1.25), (-.75, 1.25)], -1, 1)
f.box(('Metal', '2f3a29'), -.95, .95, -.62, .62, 1.255, 1.27)
for _ in range(26):
    (x, z), _ = Frame(SUR).at(SUR.project(Point(bx, bz))+rng.choice((-3.2, -2.4, 2.4, 4.4))+rng.uniform(-1, 1), rng.uniform(4.9, 6.4))
    if walk.contains(Point(x, z)) and dist((x, z), (bx, bz)) > 1.35:
        g, r = kit.Local(muebles, x, z, acera(x, z), (cos(z), sin(z))), rng.uniform(.18, .34)
        g.lathe(('Concrete', rng.choice(('dddcd6', 'c9cbc9', '34363a', 'e6e4dc'))), [(r*.8, 0), (r, r*.5), (r*.6, r*1.05), (r*.15, r*1.35)], 6)
for x, z in ((-2299.8, 907.4), (-2313.4, 911.4)):
    kit.cone(muebles, x, z, acera(x, z) if walk.contains(Point(x, z)) else calzada(x, z))

# National Assembly grounds -----------------------------------------------------------------------------------------
CERCA = LineString([(-2483, 803.5), (-2491, 813), (-2498.5, 825), (-2501, 838), (-2502, 873), (-2489, 902), (-2476, 921), (-2465, 932)])   # wall and pickets of cincodemayofrentes
cerca = Frame(CERCA)
CALLE = band(line('w860377467'), 5, 78)
RAMP = LineString(points('w337459694')).buffer(5.2, cap_style='flat')
inside = Polygon([*CERCA.coords, (-2462, 960), (-2386, 952), (-2384.9, 936.02), (-2384.93, 863.69), (-2384.97, 846.93), (-2385, 836.5), (-2363.4, 834.55), (-2346, 832),
                  (-2338, 823), (-2346, 811), (-2356.3, 819.48), (-2404.54, 744.92), (-2413.47, 738.93), (-2427.2, 738.79), (-2439.27, 745.49), (-2470.5, 787)]).buffer(0)
outer = Polygon([cerca.at(CERCA.length*i/40, .15)[0] for i in range(41)]+[cerca.at(CERCA.length*i/40, -.5)[0] for i in range(40, -1, -1)]).buffer(0)
verge = Polygon([(-2489, 902), (-2476, 921), (-2465, 932), (-2462, 960), (-2485, 940), (-2500, 905)])          # between the pickets and Calle 22B
go, ga, gn = (-2416.8, 939), (.975, -.222), (.222, .975)
garita = Polygon([shift((go[0]+gn[0]*v, go[1]+gn[1]*v), ga, u) for u, v in ((-18, 0), (13, 0), (13, -3), (-18, -3))])
hall, annex = scene.footprints['w605386930'], scene.footprints['w605386929']
solid = merge(hall.buffer(-.4), annex.buffer(-3.6), garita.buffer(-.05))                                   # a little floor runs under the walls
recinto = merge(inside, outer, verge).difference(merge(CALLE, RAMP, solid, walk, road, plaza_all))
recinto = merge(*[g for g in polygons(recinto.buffer(-.03).buffer(.03, join_style='mitre')) if g.area > 1])


def patio(x, z):
    """Paved yard, level with the roadway."""
    return ground(x, z)+ROAD+LIFT


def bed(shape):
    return merge(*[g for g in polygons(shape.intersection(recinto)) if g.area > .6])


def rim_strip(s0, s1, width):
    return Polygon([cerca.at(s0+(s1-s0)*i/30, .15)[0] for i in range(31)]+[cerca.at(s0+(s1-s0)*i/30, -width)[0] for i in range(30, -1, -1)]).buffer(0)


turn = CERCA.project(Point(-2501, 838))
low = CERCA.project(Point(-2490, 899.8))
jardin = bed(merge(rim_strip(0, turn, 2.3), rim_strip(turn, low, 2.7), rim_strip(low, CERCA.length, 3.3)))
frente = bed(Polygon([(-2456.2, 916.5), (-2399.5, 916.9), (-2399.5, 918.4), (-2456.2, 918.2)]))
portal = bed(Polygon([(-2390.4, 929.6), (-2385, 928.8), (-2385, 935.4), (-2390.4, 934.4)]))
pits = bed(merge(*[Point(c).buffer(1.1, 2) for c in ((-2399.94, 839.13), (-2411.2, 932.4), (-2415.6, 932.3), (-2433.4, 931.8), (-2428.4, 932), (-2419, 931.4))]))
arriates = merge(jardin, frente, portal, pits)
losa = Polygon(points('w1332696960')).buffer(0).intersection(recinto).difference(arriates)                  # mapped forecourt
sendas = merge(*[LineString(points(ref)).buffer(1.2, cap_style='flat') for ref in ('w1582401409', 'w1582401410')]).intersection(recinto).difference(merge(arriates, losa))
acera_sur = verge.union(Polygon([(-2447, 946.4), (-2434.1, 944.3), (-2434.1, 962), (-2465, 962), (-2465, 932)])).intersection(recinto).difference(merge(arriates, inside.difference(verge)))
acera_sur = merge(*[g for g in polygons(acera_sur) if g.area > 2])
asfalto = recinto.difference(merge(arriates, losa, sendas, acera_sur))
yard, suelo_a = scene.part('Asamblea', 'Near Patio de la Asamblea'), scene.part('Asamblea', 'Near Jardines de la Asamblea')
CALZO = ('Ground', 'd3d0c6', 'plain')
floor(yard, ('Ground', '77716a', 'asphalt'), asfalto, patio)
floor(yard, ('Ground', 'a8a297', 'slab'), losa, patio, LineString([(-2456, 918), (-2392, 918)]))
floor(yard, PATH, sendas, patio, LineString([(-2385, 863.7), (-2410, 863.8)]))
floor(yard, WALKS, acera_sur, acera, CERCA)
scene.riser(yard, STONE, acera_sur.boundary, lambda x, z: patio(x, z)-.1, acera, 5)
for g in polygons(arriates):
    core_bed = g.buffer(-.16, join_style='mitre')
    floor(yard, CALZO, g.difference(core_bed), acera)
    scene.riser(yard, CALZO, g.boundary, lambda x, z: patio(x, z)-.05, acera, 5)
    grass = core_bed.intersection(rim_strip(CERCA.project(Point(-2501, 838)), CERCA.length, 1.5))
    floor(suelo_a, LAWN, grass, acera, offset=-.03)
    floor(suelo_a, DIRT, core_bed.difference(grass), acera, offset=-.03)
flora.tufts(scene, suelo_a, arriates.buffer(-.3), lambda x, z: acera(x, z)-.03, .55, .2)
# Low white wall along the forecourt, above the bays.
muro_a = scene.part('Asamblea', 'Mid Murete del patio')
wall(muro_a, LineString([(-2456.2, 918.62), (-2437, 918.72), (-2418, 918.8), (-2399.5, 918.82)]), 1, .24, lambda x, z: patio(x, z)-.1, lambda x, z: patio(x, z)+.72, ('Concrete', 'dddbd3'))


def raya(p, a, size, color, width=.1):
    shape = LineString([p, shift(p, a, size)]).buffer(width/2, cap_style='flat').intersection(asfalto.buffer(-.1))
    floor(yard, color, shape, patio, offset=.012)


AMARILLO = ('Ground', 'c9a13c', 'plain')
for i in range(20):                                     # slanted bays below the white wall
    raya((-2452.5+2.7*i, 919.2), (.3, .954), 4.9, WHITE if i % 4 else AMARILLO)
for i in range(10):                                     # bays beside the bed on the south-west fence
    (x, z), a = cerca.at(low+3+2.8*i, -3.5)
    raya((x, z), shift((0, 0), a, -.35, -.94), 4.8, AMARILLO)
# Trees read from photos, and the two mapped ones by the hall and the fence.
for kind, x, z, tall, spread in ((broad, *cerca.at(CERCA.project(Point(-2482.5, 911.5)), -1.9)[0], 8.4, 4.8), (airy, -2399.94, 839.13, 7.5, 3.6), (airy, -2411.2, 932.4, 9.6, 2.5),
                                 (broad, -2415.6, 932.3, 4.7, 2), (broad, -2433.4, 931.8, 6.6, 2.7), (broad, -2428.4, 932, 9.4, 2.8), (airy, -2419, 931.4, 8.6, 2.2), (airy, -2386.9, 930.9, 5.2, 2),
                                 (broad, *cerca.at(CERCA.project(Point(-2501.7, 862)), -1.5)[0], 8, 3.2)):
    print('asamblea', round(x, 1), round(z, 1), arriates.contains(Point(x, z)), round(min(hall.distance(Point(x, z)), annex.distance(Point(x, z))), 1))
    plant(kind, x, z, acera(x, z)-.03, height=tall, spread=spread)
for x, z, tall, reach in ((-2477.1, 915, 4.6, 2), (-2475.32, 919.77, 5.2, 2.4), (-2475.2, 916.6, 4, 1.9), (*cerca.at(CERCA.project(Point(-2501.9, 869)), -1.4)[0], 4.8, 2.1),
                          (*cerca.at(CERCA.project(Point(-2501.2, 845)), -1.4)[0], 4.4, 2), (*cerca.at(18.5, -1.3)[0], 3.7, 2.1), (*cerca.at(10.5, -1.3)[0], 2.6, 1.6),
                          (*cerca.at(6.3, -1.3)[0], 2.5, 1.6), (*cerca.at(2, -1.3)[0], 2.5, 1.6)):
    print('palma', round(x, 1), round(z, 1), arriates.contains(Point(x, z)))
    plant(flora.palm, x, z, acera(x, z)-.03, height=tall, reach=reach)
for x, z, size in ((-2389.2, 932.2, 2.7), (-2388.1, 933.8, 2)):
    flora.shrub(scene, suelo_a, x, z, acera(x, z)-.05, size)
scene.riser(yard, WALLTOP, LineString([(-2384.95, 861.7), (-2384.95, 865.7)]), lambda x, z: ground(x, z)+.3, lambda x, z: acera(*GATE), 5)

# Skirts where the finished floor ends above the terrain.
plate = merge(walk, road, plaza_all, recinto)
taludes = scene.part('Suelo', 'Near Taludes')
bank = plate.buffer(1.4, join_style='mitre').difference(merge(plate, hall, annex, garita, CALLE, RAMP, inside)).intersection(merge(free, recinto.buffer(3))).difference(scene.buildings.buffer(.03))
ribbons = merge(*[g.buffer(w/2, cap_style='flat') for ref, w, g in scene.roads if w > 3.5 and ref not in scene.plan['streets']])
bank = merge(*[g for g in polygons(bank.difference(ribbons)) if g.area > .05 and g.distance(plate) < .05])


def fall(x, z):
    return ground(x, z)-.06+(WALK+.04)*max(0, 1-plate.distance(Point(x, z))/1.4)


floor(taludes, DIRT, bank, fall)
merge_low = merge(walk, acera_sur, arriates)
rim_line = plate.boundary.difference(merge(bank, scene.buildings).buffer(.05))
scene.riser(taludes, STONE, rim_line, lambda x, z: ground(x, z)-.1, lambda x, z: (acera if merge_low.distance(Point(x, z)) < .03 else calzada)(x, z)-.01, 5)

# Plain underlay for the middle and far levels.
GREY = ('Ground', '928b81', 'plain')
parkland = merge(lawn, GREENS)
for name, size, drop in (('Mid Base', 10, -.07), ('Base lejana', 15, -.22)):
    under = scene.part('Suelo', name)
    for color, shape, height in ((('Ground', '625f5b', 'plain'), road, lambda x, z: ground(x, z)+ROAD), (('Ground', '78726b', 'plain'), recinto.difference(merge(jardin, losa)), lambda x, z: ground(x, z)+ROAD), (('Ground', 'a8a297', 'plain'), losa, lambda x, z: ground(x, z)+ROAD),
                                 (('Ground', LAWN[1], 'plain'), jardin, lambda x, z: ground(x, z)+WALK), (GREY, walk.difference(merge(median_e, GREENS)), lambda x, z: ground(x, z)+WALK),
                                 (('Ground', DIRT[1], 'plain'), median_e, lambda x, z: ground(x, z)+WALK), (('Ground', LAWN[1], 'plain'), parkland, lambda x, z: ground(x, z)+WALK),
                                 (('Ground', PLAZA[1], 'plain'), platform.difference(merge(*beds)), alto), (('Ground', LAWN[1], 'plain'), merge(*beds), alto),
                                 (('Ground', TERRAZA[1], 'plain'), merge(terrace), bajo)):
        if height in (alto, bajo):
            for g in polygons(shape.simplify(.15)):
                scene._facets(under, color, g, height, None, drop)
        else:
            scene.sheet(under, color, shape.simplify(.06 if size == 10 else .25), height, None, offset=drop, size=size)
lejos = scene.part('Plaza', 'Muros lejanos')
scene.riser(lejos, WALL, platform.simplify(.3).buffer(-.45).boundary, lambda x, z: ground(x, z)+.2, lambda x, z: alto(x, z)-.25, 30)

if __name__ == '__main__':
    print('area', round(road.area), round(walk.area), 'medians', [round(g.area) for g in medians], 'island', round(island.area))
    scene.build('Street and plaza scene', 95000, 7000, 9)
