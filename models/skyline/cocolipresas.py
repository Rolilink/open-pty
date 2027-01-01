# SPDX-License-Identifier: GPL-3.0-or-later
"""Cocolí, Z3 #1583. Apron, embankments and nine retention basins.

Original Open PTY artwork CC BY 4.0. Plan © OpenStreetMap contributors,
ODbL 1.0 (Geofabrik Panama 2026-12-26, IDs and revisions in cocoli.plan.json).
Modified Copernicus GLO-30 display surface via cinta_host, see SOURCES.md.
The photographed concrete, turf and painted margins inform the palette.
Sections, pads, coping, headwalls, joints and still levels are estimates.
2027-01-01 revision: rounded returns and provisional outer-bank planting.
Mown verges and taller grass and scrub at the margins follow the credited
views in cocolipresas.sources.json. No individual plants are located.
No operating, access or survey information. All heights here are absolute.
"""
import json
import sys
from functools import lru_cache
from itertools import pairwise
from math import ceil, cos, dist, sin, tau
from pathlib import Path
from random import Random
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shapely import (Geometry, LineString, Point, Polygon, box, constrained_delaunay_triangles,
                     get_parts, prepare, shortest_line, union_all)
from cinta import Part, blend, direction, shift, unit
from cinta_host import build, check
from cocoli_site import HARD, JOIN, KNOTS, TOE, X, Z, civil, deck, plaza, world
from mathutils.bvhtree import BVHTree

NAME = "cocolipresas"
PLAN = json.loads((HERE/"cocoli.plan.json").read_text())
SITE = PLAN["regions"][NAME]
assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
assert SITE["base"] == [X, Z]
# The north corner of the toe projects to -2208.74 m, outside the common
# window. Expand the in-memory request by two rows of the same 5 m lattice.
SITE["terrainBounds"][1] = min(SITE["terrainBounds"][1], -2215)
SITE["feature"] = "w819667747"
GROUPS = ["Channel shoulders", "Concrete pads and turf", "Graded returns",
          "Battered basin walls", "Still water", "Headwalls and treads",
          "Coping and joints"]
COLORS = {
    "Pour": ("Concrete", "b6afa0"), "Margin": ("Concrete", "a49c8d"),
    "Ash": ("Concrete", "b0a99b"), "Worn": ("Concrete", "bbb4a7"),
    "Binder": ("Concrete", "c4bcae"), "Seat wall": ("Concrete", "948f82"),
    "Form": ("Concrete", "aba79a"), "Weather": ("Concrete", "a39f91"),
    "Scarp": ("Concrete", "827f74"), "Saturated": ("Concrete", "536761"),
    "Arris": ("Concrete", "e1d9c5"), "Lip": ("Concrete", "d0c9b7"),
    "Shadow joint": ("Concrete", "605f56"), "Inlet": ("Concrete", "263936"),
    "Lawn": ("Paint", "929e50"), "Hay": ("Paint", "9ca655"),
    "Slope": ("Paint", "87984e"), "Cut": ("Paint", "8d9e52"),
    "Hollow": ("Paint", "829851"), "Swale": ("Paint", "809e5e"),
    "Verge": ("Paint", "7fa46d"), "Fringe": ("Paint", "80ad7b"),
    "Toe": ("Paint", "83b385"), "Rush": ("Paint", "647e4d"),
    "Gravel": ("Concrete", "988f77"), "Shingle": ("Concrete", "837e6d"),
    "Underleaf": ("Paint", "385e40"), "Thicket": ("Paint", "507547"),
    "Crown": ("Paint", "698748"), "Seed": ("Paint", "b2ad63"),
    "Sunflower": ("Paint", "f6b625"), "Enamel": ("Paint", "f3eed5"),
    "Bronze": ("Metal", "5d685f"), "Zinc": ("Metal", "a6aea7"),
    "Reed": ("Glass", "477b78"), "Lake": ("Glass", "437778"),
    "Jade": ("Glass", "4c807e"), "Deep edge": ("Glass", "356463")
}
U0, U1, V0, V1 = HARD
A, B, D, E = TOE
BREAKS = [U0, *(u for u, _ in KNOTS), U1]


def local(p):
    x, z = world(*p)
    return x-X, Z-z


def vertex(p, h):
    return (*local(p), h)


def stations(a, b, step):
    count = ceil(abs(b-a)/step)
    return [a] + [a+(b-a)*i/count for i in range(1, count)] + [b]


def triangles(region):
    # Clockwise in (u,v) gives an upward normal in Blender's east/north.
    for tri in constrained_delaunay_triangles(region).geoms:
        a, b, c, _ = tri.exterior.coords
        yield (a, c, b) if tri.exterior.is_ccw else (a, b, c)


def sheet(part, color, shape, height):
    for tri in triangles(shape):
        part.face(color, *(vertex(p, height(*p)) for p in tri))


def footprints(e):
    def points(k):
        return [civil(*q) for q in e.features[k]["points"]]

    pools, halls = {}, {}
    for k in SITE["refs"]:
        f = e.features[k]
        poly = Polygon(points(k))
        assert poly.is_valid
        if f["tags"].get("water") == "basin":
            assert f["v"] == 3
            pools[k] = poly
        else:
            assert "building" in f["tags"]
            halls[k] = poly
    assert len(pools) == 9 and len(halls) == 6
    # The pinned hall footprints clear every rim. Stop on future conflicts
    # before applying the mitred section to any changed outline.
    assert union_all(list(halls.values())).distance(union_all(list(pools.values()))) > 9
    pads = [p.buffer(3.4, quad_segs=2) for p in halls.values()]
    for region in ("cocolitorre", "cocolitaller"):
        for k in PLAN["regions"][region]["refs"]:
            pads.append(Polygon(points(k)).buffer(1.75, quad_segs=2))
    roads = {k: LineString(points(k)) for k in PLAN["regions"]["cocolivias"]["refs"]}
    lanes = union_all([r.buffer(PLAN["widths"][k]/2, quad_segs=4)
                       for k, r in roads.items()])
    gap = lanes.distance(union_all(list(pools.values())))
    print("MIN ROAD EDGE TO RIM", round(gap, 3))
    assert gap > 1
    # Adjacent workshop offsets produce sub-millimetre nicks at some
    # tangencies. Simplify only the estimated pad mask before partitioning.
    return pools, union_all(pads).simplify(.025), roads, lanes


def hardstand(side, ponds, pads):
    """Partition the deck once, including the narrow webs between pools."""
    limit = V0 if side < 0 else V1
    apron = Part(1, "Basin apron" if side < 0 else "Tower apron")
    lawns = Part(2, "Basin terraces" if side < 0 else "West terraces")
    hard = box(U0, side*JOIN, U1, limit)
    openings = ponds.intersection(hard)
    net = hard.difference(openings)
    rim = openings.buffer(1.65, join_style="mitre").difference(openings)
    poured = box(U0, side*JOIN, U1, side*60)
    land = net.difference(poured).difference(rim)
    grass = land.difference(pads)
    zones = [("Pour", land.intersection(pads)), ("Form", rim)]
    bands = [60, 68, 81, 100, 109] if side > 0 else [60, 70, 86, 145, 254, 336, 355, 375]
    for i, (v, w) in enumerate(pairwise(bands)):
        color = ("Lawn", "Hay", "Slope", "Lawn")[i % 4]
        zones.append((color, grass.intersection(box(U0, side*v, U1, side*w))))
    area = 0
    for lo, hi in pairwise(BREAKS):
        # Vary pours at major expansion joints. The lock-side strip stays
        # continuous with the companion scene at both ends of every grade.
        cuts = stations(lo, hi, 5.5)
        for i, (a, b) in enumerate(pairwise(cuts[:-1:4]+[hi])):
            finish = ("Ash", "Pour", "Worn", "Pour", "Pour")[(i+side) % 5]
            for v, w, color in ((JOIN, 38, "Margin"), (38, 54, finish), (54, 60, "Binder")):
                slab = box(a, side*v, b, side*w)
                sheet(apron, color, slab, lambda u,t: deck(u))
                area += slab.area
        strip = box(lo, V0, hi, V1)
        for color, shape in zones:
            clipped = shape.intersection(strip)
            for tri in triangles(clipped):
                area += Polygon(tri).area
                lawns.face(color, *(vertex(p, deck(p[0])) for p in tri))
    assert abs(area-net.area) < .001
    apron.finish()
    lawns.finish()


class BankMasks(NamedTuple):
    outline: Polygon
    core: Polygon
    inlet: Polygon
    obstacles: Geometry
    planting: Geometry
    coast: Geometry


def bank_masks(lanes, pads):
    """Clip against the same extract's display polygons, in civil metres."""
    city = HERE.parents[1]/"public/city"
    assert json.loads((city/"manifest.json").read_text())["timestamp"] == "2026-12-26T21:21:21Z"
    tiles = [json.loads((city/f"{i}_{j}.json").read_text())
             for i in (-5, -4) for j in (-2, -1)]

    def points(line):
        return [civil(*p) for p in line]

    def poly(rings):
        return Polygon(points(rings[0]), [points(r) for r in rings[1:]]).buffer(0)

    land = union_all([poly(r) for t in tiles for r in t["land"]])
    water = union_all([poly(r) for t in tiles for r in t["water"]])
    # The blue area touching the long basin bank is painted on relief.
    # Unlike the ocean cutout, it has terrain beneath the entire return.
    inlet, = [g for g in get_parts(water) if g.intersects(LineString([(A,D), (B,D)]))]
    mouth = union_all([g for g in get_parts(water) if g.bounds[0] < A])
    core = box(U0, V0, U1, V1).union(box(A, -60, B, 60))
    # Keep bearing under the hardstand and the two paved tongues where
    # they already project past the shore. Round back the grass corners.
    coast = land-mouth
    shore = coast.union(core.buffer(23)).buffer(18).buffer(-18)
    limit = box(A, D, B, E).buffer(-94).buffer(94)
    # Include retained tile neighbours as well as the owned ways and pads.
    neighbours = {key: poly(r) for t in tiles for key, _, _, r in t["buildings"]
                  if key not in PLAN["features"]}
    obstacles = union_all([lanes, pads,
        *(LineString(points(r)).buffer(w/2) for t in tiles for _, w, _, r in t["roads"]),
        *neighbours.values()])
    # Pull back to exposed neighbouring footprints, flaring towards the
    # outside. Do not dig isolated wells or undermine a crossing to reach
    # a tile building trapped between two fixed grades.
    setbacks = []
    for key, building in neighbours.items():
        if not limit.intersects(building):
            continue
        ray = shortest_line(building.centroid, limit.boundary)
        fan = Point(ray.coords[-1]).buffer(min(40, .65*ray.length+8))
        cut = building.buffer(4).union(fan).convex_hull
        if cut.distance(core) > 12 and cut.distance(lanes) > 10:
            setbacks.append(cut)
        else:
            print("RETAINED TILE GRADE CONFLICT", key)
    outline = ((limit & shore)-union_all(setbacks)).simplify(.35)
    # Ease the two lips of each cut, including where they meet the shore.
    outline = outline.buffer(-16, quad_segs=3).buffer(16, quad_segs=3).simplify(.1)
    assert outline.covers(core) and outline.geom_type == "Polygon"
    assert outline.covers(lanes.intersection(box(A,D,B,E)))
    dry = (outline-core).intersection(land).difference(water)
    planting = dry.buffer(-6).difference(obstacles.buffer(6))
    for shape in (outline, planting, coast):
        prepare(shape)
    return BankMasks(outline, core, inlet, obstacles, planting, coast)


def fade(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


def scrub(part, side, planting, e):
    """Estimated isolated clumps on the actual triangulated outer slopes."""
    bank = BVHTree.FromPolygons(list(part.points), part.faces)
    label = " · basin bank" if side < 0 else " · west bank"
    bushes = Part(3, "Outer scrub"+label)
    low = Part(3, "Mid Understory"+label)
    tufts = Part(3, "Near Long grass"+label)
    rng = Random(1583+side)
    pick = rng.uniform

    def root(p, radius, height):
        # The whole spread must clear the water, hardstand, roads and
        # retained buildings. Reject buried or very steep planting sites.
        if not planting.contains(Point(p).buffer(radius, quad_segs=4)):
            return None
        xy = local(p)
        hit, normal, _, _ = bank.ray_cast((*xy, 40), (0,0,-1))
        if hit is None or normal.z < .93 or hit.z < e.ground(xy)+.12:
            return None
        if hit.z+height > 28.7:
            return None
        return hit.z

    def bush(obj, p, radius, h):
        z = root(p, radius*1.3, h)
        if z is None:
            return False
        # Uneven, broad crowns with a shaded base rooted in the slope.
        axes = [direction(i*tau/6+pick(-.2,.2)) for i in range(6)]
        belly = [vertex(shift(p,d,radius*pick(.73,1.1)), z+h*pick(.32,.53)) for d in axes]
        cap = [vertex(shift(p,d,radius*pick(.39,.73)), z+h*pick(.69,.94)) for d in axes]
        peak = vertex(shift(p, axes[0], .17*radius), z+h)
        light = rng.choice(("Thicket", "Crown", "Rush"))
        for i in range(6):
            obj.face("Underleaf", vertex(p, z-.24), belly[i-1], belly[i])
            obj.face("Thicket", belly[i], belly[i-1], cap[i-1], cap[i])
            obj.face(light, cap[i], cap[i-1], peak)
        return True

    centers = []
    for _ in range(1500):
        if len(centers) == 21:
            break
        p = pick(A,B), pick(-60,D) if side < 0 else pick(60,E)
        if any(dist(p,q) < 49 for q in centers):
            continue
        size = pick(1.7,3.7)
        if not bush(bushes, p, size, pick(.84,1.46)*size):
            continue
        centers.append(p)
        axis = direction(pick(-.46,.46))
        for _ in range(rng.randint(4,8)):
            q = shift(shift(p, axis, pick(-10,10)), (0,1), pick(-3,3))
            r = pick(.7,2.6)
            bush(bushes if r > 1.75 else low, q, r, r*pick(.66,1.28))
        for _ in range(18):
            q = shift(shift(p, axis, pick(-15,15)), (0,1), pick(-5,5))
            z = root(q, 1.3, 1.35)
            if z is None:
                continue
            for i in range(6):
                d = direction(i*tau/6+pick(-.3,.3))
                t = (-d[1],d[0])
                a = shift(q, d, .22)
                tip = vertex(shift(q,d,pick(.4,1.1)), z+pick(.45,1.35))
                tufts.face(rng.choice(("Rush","Crown","Seed")),
                           vertex(shift(a,t,.22), z-.16),
                           vertex(shift(a,t,-.22), z-.16), tip)
    print(label, len(centers), "clumps")
    for obj in (bushes, low, tufts):
        obj.finish()


def slope(e, side, corridors, masks):
    """Return to display terrain on three edges, preserving both end notches."""
    part = Part(3, "East embankment" if side < 0 else "West embankment")
    inside, outside = (V0, D) if side < 0 else (V1, E)
    edge = masks.outline.boundary
    # The mapped pond reaches as much as 4.3 m inside the fixed hardstand.
    # Allow a short batter into that overlap before burying the backing.
    pond = masks.inlet.buffer(-3).difference(masks.core.buffer(13)).buffer(-12).buffer(12)

    @lru_cache(None)
    def margins(p):
        q = Point(p)
        return masks.core.distance(q), edge.distance(q), pond.distance(q)

    @lru_cache(None)
    def height(p):
        base = e.ground(local(p))
        grade = plaza(*p, base)
        u, v = p
        if abs(v) <= 60:
            return grade
        inner, toe, wet = margins(p)
        if toe < 1e-6:
            return base
        q = Point(p)
        # Retain the shared grade through roads, shoulders and building
        # pads. Pull the exposed slope down to the shortened toe elsewhere.
        free = fade((masks.obstacles.distance(q)-4)/9)
        roll = sin(u/37+v/24) + .55*cos(v/9-u/19)
        run = min(toe, wet)
        clipped = min(grade-base, max(0., deck(u)-base)*run/(inner+run))
        # The shared approach at w837594980 continues out of this mesh.
        # Preserve its cross-section even beside a shortened return.
        rise = grade-base + (clipped-(grade-base))*fade(corridors.distance(q)/8)
        weight = fade(inner/17)*free
        rise *= 1-.68*weight*(1-fade(run/(32+6*roll)))
        rise += weight*fade(run/19)*(.55*roll + .19*sin(v/6+u/14))
        rise = max(rise, .14*fade(run/5)*weight)
        # Recess the backing under the painted pond instead of leaving
        # coincident faces where the display terrain overtops the apron.
        # Preserve the original outer lattice contacts and crest.
        rise -= .65*fade(toe/4)*(1-fade(wet/8))
        return base+rise

    def finish(tri):
        u, v = (sum(c)/3 for c in zip(*tri))
        if abs(v) < 60:
            return "Margin"
        inner, toe, wet = margins((u,v))
        if not masks.coast.covers(Point(u,v)):
            return "Shingle" if toe < 7 else "Gravel"
        if wet < 5 and inner > 6:
            return "Rush"
        # Broad, broken swathes of mown grass grade into the green of
        # the adjoining terrain. Keep the palette coherent at every LOD.
        wave = .74*sin(u/46+v/11)+.59*cos(u/21-v/17)+.32*sin(u/9+v/6)
        tones = ("Hay", "Lawn", "Cut", "Slope", "Hollow", "Swale", "Verge", "Fringe", "Toe")
        index = 1.6+5.8*inner/(toe+inner)+wave
        return tones[max(0, min(8, round(index)))]

    # Split at the diagonals where the controlling slope in plaza changes.
    # A matching subdivision count makes the corner diagonals cell edges.
    def sixths(a, b):
        return [a+(b-a)*i/6 for i in range(7)]

    us = sixths(A, U0)
    for lo, hi in pairwise(BREAKS):
        us.extend(stations(lo, hi, 20)[1:])
    us.extend(sixths(U1, B)[1:])
    vs = stations(side*JOIN, side*60, 17) + stations(side*60, inside, 17)[1:]
    vs.extend(sixths(inside, outside)[1:])
    cells = []
    for u, w in pairwise(us):
        for v, t in pairwise(vs):
            if U0 <= u < U1 and abs(v) < abs(inside):
                continue
            ring = [(u, v), (w, v), (w, t), (u, t)]
            if abs(v) >= abs(inside) and (u < U0 or u >= U1):
                if u < U0:
                    ring = ring[1:] + ring[:1]
                cells.extend([Polygon(ring[:3]), Polygon([ring[0], *ring[2:]])])
            else:
                cells.append(Polygon(ring))

    # Refine shared edges by the same rule on both incident triangles.
    # Resolve changes of slope more tightly beneath crossing pavements.
    @lru_cache(None)
    def needs_split(a, b):
        length = dist(a, b)
        if length < .8:
            return False
        m = blend(a, b, .5)
        outer = margins(m)[1] < .00001
        road = corridors.intersects(LineString([a, b]))
        error = abs(height(m)-(height(a)+height(b))*.5)
        return (length > (2.6 if outer else 5 if road else 23)
                or error > (.012 if road else .14))

    def refine(tri, depth):
        ring = []
        for a, b in pairwise(tri+tri[:1]):
            ring.append(a)
            if depth and needs_split(*sorted((a, b))):
                ring.append(blend(a, b, .5))
        if len(ring) > 3:
            for piece in triangles(Polygon(ring)):
                refine(piece, depth-1)
            return
        color = finish(tri)
        part.face(color, *(vertex(q, height(q)) for q in tri))
        for a, b in pairwise(tri+tri[:1]):
            # Back-batter the channel face into our own bank. At the toe a
            # short buried skirt closes sub-grid gaps in the sampled relief.
            inner = a[1] == b[1] == side*JOIN
            if not (inner or margins(blend(a,b,.5))[1] < .00001):
                continue
            def foot(q):
                r = shift(q, (0, side), .35) if inner else q
                if not masks.coast.covers(Point(r)) and r[0] > U1:
                    return vertex(r, 0.)
                return vertex(r, max(0, min(height(q)-.25, e.ground(local(r))-.32)))
            skirt = dict.fromkeys((vertex(b, height(b)), vertex(a, height(a)),
                                   foot(a), foot(b)))
            if len(skirt) >= 3:
                part.face("Seat wall" if inner else color, *skirt)

    for cell in cells:
        for tri in triangles(cell if masks.outline.covers(cell) else cell.intersection(masks.outline)):
            refine(tri, 5)
    # The long hard edge, between the graded end returns.
    for a, b in pairwise(us):
        if not U0 <= a < U1:
            continue
        def section(u):
            p = (u, side*JOIN)
            q = (u, side*(JOIN+.35))
            return vertex(p, deck(u)), vertex(q, max(0, e.ground(local(q))-.32))
        left, right = (a, b) if side > 0 else (b, a)
        top, toe = section(left)
        end, base = section(right)
        part.face("Scarp", top, end, base, toe)
    assert all(len(set(f)) == len(f) for f in part.faces)
    assert len(set(frozenset(f) for f in part.faces)) == len(part.faces)
    part.finish()
    scrub(part, side, masks.planting, e)


def headwall(key, a, b, water):
    """Illustrative recessed bays and stepped concrete at the low end only."""
    work = Part(6, "End sill and cheek walls "+key)
    steps = Part(6, "Mid Stepped return "+key)
    detail = Part(6, "Near Grilles and nosings "+key)
    center = blend(a, b, .5)
    along = unit(a, b)
    into = along[1], -along[0]
    assert abs(deck(center[0])-water-1.8) < .001 and dist(a, b) > 27

    def block(part, color, x0, x1, y0, y1, low, high, cap=None):
        ring = [local(shift(shift(center, along, x), into, y))
                for x, y in ((x0,y0), (x1,y0), (x1,y1), (x0,y1))]
        part.prism(color, ring, water+low, water+high, cap)

    # Short projections into the water, no connections across the apron.
    block(work, "Inlet", -6.1, 6.1, .62, 3.22, -.12, 1.18)
    block(work, "Seat wall", -6.16, 6.16, .60, 4.15, 1.18, 1.56, "Binder")
    for x in (-5.68, 0, 5.68):
        block(work, "Form", x-.42, x+.42, 3.22, 4.08, -.15, 1.18)
    for x in (-2.84, 2.84):
        block(work, "Bronze", x-2.42, x+2.42, 3.23, 3.79, .025, .16)
        for i in range(-7, 8):
            t = x+i*.303
            block(detail, "Zinc", t-.034, t+.034, 3.225, 3.39, .16, 1.18)
        block(detail, "Bronze", x-2.42, x+2.42, 3.39, 3.46, .7, .78)
    for j in range(10):
        y = .57+.36*j
        h = 1.84-.18*j
        block(steps, "Weather", 7.2, 9.6, y, y+.36, -.08, h, "Lip")
        if j in (0, 1, 8, 9):
            block(detail, "Sunflower", 7.23, 9.57, y+.28, y+.37, h-.048, h+.008)
    for part in (work, steps, detail):
        part.finish()


def basin(key, pool, index):
    assert not pool.exterior.is_ccw
    water = min(deck(u) for u, _ in pool.exterior.coords)-1.8
    lining = Part(4, "Coping and battered section "+key)
    still = Part(5, f"{key} · water {water:.1f} m")
    marks = Part(7, "Mid Edge reflectors and form joints "+key)
    seals = Part(7, "Near Shelf grates "+key)
    # True perpendicular offsets with mitred returns, including the small
    # re-entrant corners. The same edge correspondence drives every course.
    rim = list(pool.exterior.coords)
    inner = pool.buffer(-2.6, join_style="mitre")
    inset = list(inner.exterior.coords)
    assert inner.is_valid and len(inset) == len(rim)
    # GEOS can rotate the starting corner (notably on w819667749).
    first = min(range(len(inset)-1), key=lambda i: dist(rim[0], inset[i]))
    inset = inset[first:-1]+inset[:first+1]
    assert all(dist(p, q) < 4.5 for p, q in zip(rim, inset))
    low_end = max(((a, b) for a, b in pairwise(rim)
                   if min(a[0], b[0]) > pool.bounds[2]-10), key=lambda edge: dist(*edge))
    headwall(key, *low_end, water)

    for (a, b), (c, d) in zip(pairwise(rim), pairwise(inset)):
        length = dist(a, b)
        # Keep the coping below the top arris where the paint sits.
        def section(t, advance=0):
            p, q = blend(a, b, t), blend(c, d, t)
            h = deck(p[0])
            def at(s, z):
                return vertex(blend(p, q, (s+advance)/2.6), z)
            return [at(0, h), at(0, h+.16), at(.07, h+.22),
                    at(.14, h+.18), at(.49, h+.18), at(.55, h+.12),
                    at(.73, h-.52), at(1.11, h-.52),
                    at(1.73, water+.32), at(1.79, water+.09),
                    at(1.82, water), at(2.6, water)]

        def band(part, color, start, end, i):
            part.face(color, start[i], end[i], end[i+1], start[i+1])

        knots = [0, 1]
        for u, _ in KNOTS:
            if min(a[0], b[0]) < u < max(a[0], b[0]):
                knots.append((u-a[0])/(b[0]-a[0]))
        for lo, hi in pairwise(sorted(knots)):
            start, end = section(lo), section(hi)
            finishes = ("Seat wall", "Arris", "Lip", "Binder", "Arris",
                        "Weather", "Lip", "Form", "Scarp", "Saturated", "Deep edge")
            for i, color in enumerate(finishes):
                band(lining, color, start, end, i)

        if length < 8:
            continue
        # Small paired high-visibility insets. Paint and metal sit within
        # the rim profile so the crest and pond outline survive both swaps.
        for x in (2.2, length-2.2):
            for offset, color in ((-.45, "Sunflower"), (.45, "Enamel")):
                left = section((x+offset-.39)/length)
                right = section((x+offset+.39)/length)
                def raised(p):
                    return p[0], p[1], p[2]+.014
                marks.face(color, *map(raised, (left[3], right[3], right[4], left[4])))
        n = ceil(length/9.5)
        for j in range(1, n):
            left = section(j/n-.03/length, .014)
            right = section(j/n+.03/length, .014)
            for i in (5, 7, 8):
                band(marks, "Shadow joint", left, right, i)
            if j % 4 == 2:
                # Recessed-looking metal edge on the intermediate shelf.
                p, q = section(j/n-.56/length), section(j/n+.56/length)
                def plate(f, t, lift):
                    v = blend(blend(p[6], p[7], t), blend(q[6], q[7], t), f)
                    return v[0], v[1], v[2]+lift
                seals.face("Bronze", plate(0,.08,.009), plate(1,.08,.009),
                           plate(1,.94,.009), plate(0,.94,.009))
                for i in range(8):
                    s = .038+i*.12
                    seals.face("Zinc", plate(s,.1,.017), plate(s+.055,.1,.017),
                               plate(s+.055,.92,.017), plate(s,.92,.017))

    sheet(still, ("Lake", "Jade", "Reed")[index % 3], inner, lambda u,v: water)
    assert all(p[2] == water for p in still.points)
    for part in (lining, still, marks, seals):
        part.finish()
    print("POOL", key, "level", round(water, 2), "opening m2", round(pool.area))
    return water


def paving(side, exclusion):
    """Flush expansion strips and selected drain covers beside the lock."""
    frames = Part(7, "Mid Transverse joints "+("east" if side < 0 else "west"))
    trim = Part(7, "Near Pavement seals and drain covers "+("east" if side < 0 else "west"))
    for lo, hi in pairwise(BREAKS):
        cuts = stations(lo, hi, 5.5)
        for i, u in enumerate(cuts[1:-1], 1):
            major = i % 4 == 0
            w = .048 if major else .019
            patch = box(u-w, side*(JOIN+.05), u+w, side*60)
            sheet(frames if major else trim, "Shadow joint" if major else "Seat wall",
                  patch, lambda x,v: deck(x)+.009)
            if not major:
                continue
            hole = box(u+.38, side*35.4, u+1.34, side*36.15)
            if exclusion.intersects(hole):
                continue
            sheet(trim, "Bronze", hole, lambda x,v: deck(x)+.012)
            for j in range(7):
                x = u+.445+j*.128
                sheet(trim, "Zinc", box(x, side*35.46, x+.047, side*36.09),
                      lambda a,v: deck(a)+.021)
        for v in (38, 43, 49, 54, 59.94):
            sheet(trim, "Seat wall", box(lo, side*v, hi, side*(v+.035)),
                  lambda u,t: deck(u)+.005)
    frames.finish()
    trim.finish()


def verify(e, roads, levels, masks):
    """Check the actual Blender surfaces before the host normalizes height."""
    scene = e.kit.bpy.context.scene
    coords, faces = [], []
    for group in (1, 2, 3):
        for obj in e.kit.COLS[group].objects:
            offset = len(coords)
            coords.extend(tuple(v.co) for v in obj.data.vertices)
            faces.extend([i+offset for i in f.vertices] for f in obj.data.polygons)
    mesh = BVHTree.FromPolygons(coords, faces)
    def probe(p):
        hit = mesh.ray_cast((*local(p), 60), (0, 0, -1))[0]
        assert hit is not None, p
        return hit.z

    for side in (-1, 1):
        for lo, hi in pairwise(BREAKS):
            for u in stations(lo, hi, 2):
                y = probe((u, side*(JOIN+.002)))
                assert abs(y-deck(u)) < .001, (u, side, y, deck(u))
    clearance = []
    for k, road in roads.items():
        width = PLAN["widths"][k]
        for d in (-width/2, 0, width/2):
            line = road.offset_curve(d) if d else road
            for path in get_parts(line):
                for p in path.segmentize(1).coords:
                    u, v = p
                    if A < u < B and D < v < E and abs(v) > JOIN+.001:
                        expected = plaza(u, v, e.ground(local(p)))+.05
                        clearance.append((expected-probe(p), k, p))
    print("ROAD CLEARANCE", len(clearance), min(clearance), max(clearance))
    assert min(clearance)[0] > .005 and max(clearance)[0] < .095
    # Under the painted water, probe the actual backing beyond the batter,
    # stopping short of the seam where it returns to the display lattice.
    interior = masks.inlet.buffer(-5).difference(masks.core.buffer(18))
    samples = []
    for u in stations(*interior.bounds[::2], 2):
        for v in stations(D+2, V0, 2):
            if interior.contains(Point(u,v)):
                samples.append(e.ground(local((u,v)))-probe((u,v)))
    print("POND BACKING", len(samples), "minimum clearance", min(samples))
    assert len(samples) > 1000 and min(samples) > .08
    assert len(levels) == 9 and sorted(round(y, 1) for y in levels) == (
        [10.3]*3 + [18.5]*3 + [26.7]*3)
    # The retained skin (including the nine pools) should tile both
    # shoulders once. Exclude the vertical skirts and wall footings.
    projected = 0
    surface = {obj for i in range(1, 6) for obj in e.kit.COLS[i].objects
               if i != 3 or obj.name.endswith("embankment")}
    tops = []
    for obj in scene.objects:
        verts = [tuple(v.co) for v in obj.data.vertices]
        offsets = [civil(x+X, Z-y)[1] for x, y, _ in verts]
        obj.data.calc_loop_triangles()
        for tri in obj.data.loop_triangles:
            assert tri.area > 1e-7, (obj.name, [verts[i] for i in tri.vertices])
            bank = [offsets[i] for i in tri.vertices]
            assert max(bank) <= -JOIN+.0001 or min(bank) >= JOIN-.0001
            if obj in surface:
                mat = obj.data.materials[tri.material_index].name
                if obj in e.kit.COLS[3].objects.values() and mat in ("Seat wall", "Scarp"):
                    continue
                projected += tri.area*tri.normal.z
        if not obj.name.startswith(("Mid ", "Near ")):
            tops.append(max(z for _, _, z in verts))
        else:
            assert all(z < 28.72 for _, _, z in verts)
    # The outer terrain can crest above even the highest coping.
    assert max(tops) >= 28.7199
    expected = masks.outline.area-(B-A)*2*JOIN
    print("CREST", max(tops), "PROJECTED AREA", projected, "expected", expected)
    assert abs(projected-expected) < 1
    assert sum(len(f.vertices)-2 for obj in scene.objects
               for f in obj.data.polygons) < 120000


def assemble(e):
    pools, pads, roads, lanes = footprints(e)
    ponds = union_all(list(pools.values()))
    corridors = lanes.buffer(1.5)
    prepare(corridors)
    exclusion = lanes.union(pads).buffer(.45)
    prepare(exclusion)
    masks = bank_masks(lanes, pads)
    for side in (-1, 1):
        check()
        hardstand(side, ponds, pads)
        slope(e, side, corridors, masks)
        paving(side, exclusion)
    levels = [basin(k, poly, i) for i, (k, poly) in enumerate(pools.items())]
    e.kit.bpy.context.scene["Artwork"] = "Open PTY · CC BY 4.0"
    verify(e, roads, levels, masks)


if __name__ == "__main__":
    build(NAME, PLAN, assemble, COLORS, GROUPS)
