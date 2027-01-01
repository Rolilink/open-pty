"""Naos #1592 · Parque de la Calzada and Mirador Amador, Z1.

Original geometry © Open PTY contributors, CC BY 4.0. Plan adapted from
© OpenStreetMap contributors, ODbL 1.0 (naos.plan.json). Display grade
from the project's modified Copernicus GLO-30 surface. See SOURCES.md.
Local metres east, north, absolute EGM2008 height before host placement.
"""
# SPDX-License-Identifier: GPL-3.0-or-later
from collections import defaultdict
import json
from math import ceil, dist, sin, tau
from pathlib import Path
from random import Random

from shapely import (LineString, Point, Polygon, constrained_delaunay_triangles,
                     get_parts, polygonize, union_all)
from shapely.geometry.polygon import orient

from cinta import Part, bar, blend, direction, disk, left, shift, taper, unit
from cinta_host import build
from concordia import tube

PLAN = json.loads(Path(__file__).with_name("naos.plan.json").read_text())
PARK, LOOP, PIER = "w550793402", "w690047915", "w1350910037"
LOT, ISLAND, AISLE = "w1350910035", "w1350910036", "w863562487"
CROSSINGS = {"w1293534652", "w863562488"}
PATH_LIFT = .32 + .015 * 2
FINISH = .032
LAWN = .335
GROUPS = ["Bicycle loop and walks", "Lawns and parking", "Mirador Amador",
          "Shore protection", "Palms and shade", "Beds and rest areas", "Paired lanterns"]
PAINT = {
    "Sienna": ("Paint", "bd6352"), "Shell": ("Concrete", "c9c4b8"),
    "Drive": ("Concrete", "696d6a"), "Lawn": ("Paint", "849e52"),
    "Sward": ("Paint", "77954c"), "Edge": ("Concrete", "aba086"),
    "Mulch": ("Concrete", "73523b"), "Granite": ("Concrete", "535453"),
    "Andesite": ("Concrete", "746d61"), "Lichen": ("Concrete", "888572"),
    "Splash": ("Concrete", "485254"), "Flax": ("Concrete", "d7cdb7"),
    "Pine": ("Metal", "263534"), "Graphite": ("Metal", "263034"),
    "MilkGlass": ("Glass", "fff0c5"), "Merbau": ("Paint", "934137"),
    "Chestnut": ("Paint", "76392e"), "OldPalm": ("Concrete", "998570"),
    "Stem": ("Paint", "8a9a55"), "Oliva": ("Paint", "7e9f3e"),
    "Royal": ("Paint", "418050"), "Forest": ("Paint", "28593c"),
    "Jade": ("Paint", "356944"), "Ixora": ("Paint", "ef5734"),
    "Scarlet": ("Paint", "c83f26"), "Butter": ("Paint", "ffb445"),
}


def pairs(points):
    return zip(points, points[1:])


def frame(p, u):
    return lambda x, y: shift(shift(p, u, x), left(u), y)


def triangles(shape):
    for tri in constrained_delaunay_triangles(shape).geoms:
        if tri.area > .00001:
            yield orient(tri).exterior.coords[:3]


def planes(e):
    """Merge matching planes of the host's 5 m lattice before clipping."""
    groups = defaultdict(list)
    for x in range(-263, 73, 5):
        for y in range(-40, 55, 5):
            a, b, c, d = (x, y), (x+5, y), (x+5, y+5), (x, y+5)
            for p, q, s in [(b, a, c), (d, c, a)]:
                h = e.ground(p)
                dx = (e.ground(q)-h)/(q[0]-p[0])
                dy = (e.ground(s)-h)/(s[1]-p[1])
                key = tuple(round(v, 6) for v in (dx, dy, h-dx*p[0]-dy*p[1]))
                groups[key].append(Polygon([p, q, s]))
    return [union_all(polys).simplify(.00001) for polys in groups.values()]


def fitted(e, part, mat, shape, lift, side, adjust=None, side_part=None, join=None):
    """Fit upper faces and skirts to exactly the same terrain break lines."""
    boundary = shape.boundary
    area = 0
    for patch in e.planes:
        if not patch.intersects(shape):
            continue
        for tri in triangles(shape.intersection(patch)):
            area += Polygon(tri).area
            center = tuple(sum(k)/3 for k in zip(*tri))
            assert abs(e.ground(center)-sum(map(e.ground, tri))/3) < .0001
            upper = [(*p, (adjust(p) if adjust else e.ground(p))+lift) for p in tri]
            edges = []
            for j in range(3):
                a, b = upper[j-1], upper[j]
                p, q = a[:2], b[:2]
                midpoint = Point(blend(p, q, .5))
                if boundary.distance(midpoint) < .000001 and dist(p,q) > .001:
                    if adjust:
                        a, b = [(*v, adjust(v, midpoint)+lift) for v in (p, q)]
                    bottom = join[1] if join and join[0].distance(midpoint) < .0001 else -.06
                    if bottom < lift:
                        (side_part or part).face(side, (*p, e.ground(p)+bottom),
                                                (*q, e.ground(q)+bottom), b, a)
                edges.append((a,b))
            # At an overlapping street corner two road segments can end at
            # different heights. Close that short return inside the apron.
            if any(dist(edges[j-1][1], edges[j][0]) > .0001 for j in range(3)):
                pivot = tuple(sum(k)/3 for k in zip(*upper))
                for j, (a, b) in enumerate(edges):
                    prev = edges[j-1][1]
                    part.face(mat, a, b, pivot)
                    if dist(prev, a) > .0001:
                        (e.seams if dist(prev,a) < .01 else part).face(side, prev, a, pivot)
            else:
                part.face(mat, *upper)
    assert abs(area-shape.area) < .002, (mat, area, shape.area)


def street(e, key):
    """Batch.street in src/geometry.js, in north-positive local coordinates."""
    width = PLAN["widths"][key]
    pts = list(map(e.local, e.features[key]["points"]))  # keep the closing leg
    for a, b in pairs(pts):
        length = dist(a, b)
        count = ceil(length/12)
        at = frame(a, unit(a, b))
        for i in range(count):
            start = length*i/count - (.09*width if i == 0 else 0)
            end = length*(i+1)/count + (.09*width if i+1 == count else 0)
            p, q, r, s = (at(start, -width/2), at(end, -width/2),
                          at(end, width/2), at(start, width/2))
            yield (p, q, r)
            yield (p, r, s)


def affine(tri, heights, p):
    a, b, c = tri
    u, v, w = heights
    x, y = p[0]-a[0], p[1]-a[1]
    i, j = b[0]-a[0], b[1]-a[1]
    k, l = c[0]-a[0], c[1]-a[1]
    return u+((v-u)*(l*x-k*y)+(w-u)*(i*y-j*x))/(i*l-j*k)


def outline(faces):
    return union_all([Polygon([*a, b[-1]]) for a, b in zip(faces[::2], faces[1::2])])


def paths(e, part):
    keys = [k for k in e.area["refs"] if k in PLAN["widths"]]
    assert all(PLAN["widths"][k] == 2 for k in keys)
    faces = {k: list(street(e, k)) for k in keys}
    strips = {k: outline(ts).simplify(.00001) for k, ts in faces.items()}
    e.paths = union_all(list(strips.values()))
    e.lawn = e.park.difference(e.paths)
    pads = rests(e, part)
    assert abs(LineString([*e.way(LOOP), e.node(LOOP)]).length-276.62) < .01
    # Cycle surface has priority at the footway joins. Crossings retain their
    # tile finish. Keep even the park-side spur out of the avenue's reserve.
    excluded = union_all([e.road, *(strips[k] for k in CROSSINGS)])
    slopes = [(Polygon(t), t, list(map(e.ground, t))) for ts in faces.values()
              for t in ts if any(e.ground(p) > 0 for p in t)]
    edges = [e.bays.boundary, e.road.boundary.intersection(e.paths.envelope),
             *(s.boundary for s in strips.values()),
             *(patch.boundary for patch, _, _ in slopes)]
    lines = union_all(edges, grid_size=.00001)
    cells = list(polygonize(get_parts(lines)).geoms)
    # Share every vertex along the bay throat, including any split caused
    # by the retained road triangle edges.
    for cell in cells:
        if e.bays.contains(cell.representative_point()) and not e.paths.contains(cell.representative_point()):
            for tri in triangles(cell):
                pads.face("Shell", *((*q, PATH_LIFT+FINISH) for q in tri))

    def top(p):
        return max((affine(t, levels, p) for patch, t, levels in slopes
                    if patch.distance(Point(p)) < .0001), default=0)

    samples = []
    walks = [k for k in keys if e.features[k]["tags"]["highway"] == "footway"]
    for key in [LOOP, "w1293537767", *walks]:
        if key in CROSSINGS:
            continue
        mat = "Sienna" if key in (LOOP, "w1293537767") else "Shell"
        obj = part(1, ("Cycle " if mat == "Sienna" else "Walk ")+key)
        shape = strips[key].difference(excluded)
        # Keep the retained tessellation on the few sloping runs. Combine
        # flat spans into one inset-free finish, with no overlapping joins.
        for patch in cells:
            if patch.area < .00001 or not shape.contains(patch.representative_point()):
                continue
            for tri in triangles(patch):
                h = list(map(top, tri))
                # Tiny junction wedges may collapse or invert when the
                # two lighter meshes are packed on the centimetre grid.
                cm = Polygon([(round(x*100), round(y*100)) for x,y in tri])
                dest = obj if cm.area and cm.exterior.is_ccw else e.seams
                dest.face(mat, *((*p, z+PATH_LIFT+FINISH) for p, z in zip(tri, h)))
                samples.append((tri, h))
        excluded = excluded.union(strips[key])
    # The extrema of the vertical separation are at vertices of each
    # intersection of a new triangle with a retained one.
    gaps = []
    for tri, h in samples:
        tile = Polygon(tri)
        assert tile.intersection(e.road).area < .00002
        gaps.extend(z+FINISH for z in h if z == 0)
        for patch, t, levels in slopes:
            if not tile.intersects(patch):
                continue
            for poly in get_parts(tile.intersection(patch)):
                if poly.area > .000001:
                    gaps.extend(affine(tri, h, p)+FINISH-affine(t, levels, p)
                                for p in poly.exterior.coords)
    print("Finish clearance m", round(min(gaps), 5), round(max(gaps), 5))
    assert .029 < min(gaps) <= max(gaps) < .056
    assert abs(union_all([Polygon(t) for t, _ in samples]).area -
               sum(Polygon(t).area for t, _ in samples)) < .001
    expected = e.paths.difference(union_all([e.road, *(strips[k] for k in CROSSINGS)]))
    assert abs(expected.area-sum(Polygon(t).area for t, _ in samples)) < .002


def landing(e, part):
    ring = e.way(PIER)
    deck = Polygon(ring)
    slab = part(3, "Mirador w1350910037 circular head and walk")
    piles = part(3, "Mirador pile bents")
    top = .455
    for tri in triangles(deck):
        slab.face("Flax", *((*p, top) for p in tri))
        slab.face("Splash", *((*p, .13) for p in reversed(tri)))
    for a, b in pairs(orient(deck).exterior.coords):
        slab.face("Block", (*a, .13), (*b, .13), (*b, top), (*a, top))
    center = tuple(Polygon(ring[1:-1]).centroid.coords[0])
    # The water level does not give a seabed. Terminate the estimated
    # piles below the viewer water plane, with no claim of surveyed depth.
    for p in [*disk(center, 3.48, 6), blend(ring[0], ring[-1], .5),
              blend(ring[1], ring[-2], .5)]:
        taper(piles, "Splash", (*p, -1.85), (*p, .19), .25, .25, 6)

    # Short estimated approach only as far as the north rim of the lot.
    edge = LineString([e.way(LOT)[-1], e.way(LOT)[0]])
    a, b = ring[0], ring[-1]
    foot = [tuple(edge.interpolate(edge.project(Point(p))).coords[0]) for p in (a, b)]
    apron = part(3, "Landing to parking edge estimated")
    for tri in triangles(Polygon([a, b, foot[1], foot[0]])):
        apron.face("Shell", *((*p, top if p in (a, b) else .38) for p in tri))
    for p, q in [(foot[0], a), (b, foot[1])]:
        zp, zq = (top, .38) if p == b else (.38, top)
        apron.face("Edge", (*q, -.04), (*p, -.04), (*p, zp), (*q, zq))

    rail = part(3, "Mid Curved open balustrade and stem returns")
    detail = part(3, "Near Mirador stanchions and lower rails")
    # Keep the full mouth clear between the end posts.
    path = [ring[0], blend(ring[0], ring[1], .5), *ring[1:-1],
            blend(ring[-2], ring[-1], .5), ring[-1]]
    for i, p in enumerate(path):
        if i % 2 == 0 or i in (1, len(path)-2):
            taper(rail, "Iron", (*p, top-.09), (*p, top+1.09), .052, .047, 5)
            detail.prism("Iron", disk(p, .087, 6), top-.04, top+.07)
    for a, b in pairs(path):
        for h, r, material, obj in [(1.09, .052, "Beam", rail), (.6, .027, "Iron", detail),
                                     (.22, .032, "Iron", detail)]:
            tube(obj, material, (*a, top+h), (*b, top+h), r, 5)
        n = ceil(dist(a, b)/.26)
        for i in range(n):
            p = blend(a, b, (i+.5)/n)
            tube(detail, "Iron", (*p, top+.21), (*p, top+1.1), .014, 4)
    # Warm perimeter course with a narrower field of radial joints.
    joints = part(3, "Near Mirador perimeter inlay")
    for a, b in pairs(ring[1:-1]):
        p, q = blend(center, a, .87), blend(center, b, .87)
        joints.face("Cut", (*a, top+.014), (*p, top+.014), (*q, top+.014), (*b, top+.014))
    print("Mirador deck area", round(deck.area, 2), "mouth", round(dist(*foot), 3))


def parking(e, part):
    # Keep the sendero team's aisle exposed along both sides including
    # the short extension at each segment end in the street batch.
    tiles = list(street(e, AISLE))
    lane = outline(tiles)
    road_faces = [(Polygon(t), t, list(map(e.ground, t))) for t in tiles]

    def edge_grade(p, midpoint=None):
        # Match the actual long tile triangles on either side of the aisle.
        # The interpolated road can differ from terrain by 12 cm here.
        sample = midpoint if midpoint is not None and lane.distance(midpoint) < .00001 else Point(p)
        if lane.distance(sample) < .00001:
            return max(affine(t, heights, p) for patch, t, heights in road_faces
                       if patch.distance(sample) < .00001)
        return e.ground(p)

    exclude = union_all([e.road, lane, e.paths])
    lot = Polygon(e.way(LOT)).difference(exclude)
    grass = Polygon(e.way(ISLAND)).difference(exclude)
    print("Outside reserved roads, lot and island m²", round(lot.area, 2), round(grass.area, 2))
    fitted(e, part(2, "Parking w1350910035 retained open aisle"), "Drive", lot, .38, "Edge",
           adjust=edge_grade)
    fitted(e, part(2, "Island w1350910036 outside road reserve"), "Sward", grass, .47,
           "Edge", join=(lot.boundary, .38))
    # Low ochre kerb inside the remaining mapped grass.
    kerb = part(2, "Mid Island edging")
    inside = grass.buffer(-.07, join_style="mitre")
    border = inside.difference(inside.buffer(-.145, join_style="mitre"))
    fitted(e, kerb, "Ochre", border, .505, "Cut")
    stops = part(2, "Near Seaward concrete wheel stops")
    edge = e.way(LOT)
    for a, b in pairs(edge[-4:]+[edge[0]]):
        at = frame(a, unit(a, b))
        n = int(dist(a, b)/2.7)
        for i in range(n):
            x = (i+.5)*dist(a, b)/n
            p = at(x, -.88)
            if abs(p[0]+113.68) < 5 or not lot.contains(Point(p).buffer(.84)):
                continue
            u = unit(a, b)
            offset = frame(p, u)
            # Fit both ends independently, including on the west slope.
            base = [offset(x, y) for x, y in ((-.81,-.1),(.81,-.1),(.81,.1),(-.81,.1))]
            cap = [offset(x, y) for x, y in ((-.76,-.065),(.76,-.065),(.76,.065),(-.76,.065))]
            lo = [(*q, e.ground(q)+.35) for q in base]
            hi = [(*q, e.ground(q)+.51) for q in cap]
            stops.face("Stone", *hi)
            for j in range(4):
                stops.face("Block", lo[j-1], lo[j], hi[j], hi[j-1])
    return grass


def lantern(parts, p, u, z):
    """Twin dark standards, flared panes, overhanging caps and scroll braces."""
    shaft, glass, trim = parts
    at = frame(p, u)
    taper(shaft, "Graphite", (*p, z-.5), (*p, z+4.78), .092, .052, 5)
    beam = z+4.57
    bar(shaft, "Graphite", at(-.99, 0), at(.99, 0), .072, beam-.045, beam+.034)
    taper(trim, "Cut", (*p, z-.08), (*p, z+.095), .26, .25, 8)
    taper(trim, "Pine", (*p, z+.07), (*p, z+.62), .19, .126, 8)
    for h, r in [(.18,.208),(.6,.15),(.69,.118),(4.45,.095)]:
        taper(trim, "Graphite", (*p, z+h-.045), (*p, z+h+.035), r, r*.9, 8)
    for side in [-1, 1]:
        pos = at(.902*side, 0)
        a, b = beam+.085, beam+.482
        taper(shaft, "Graphite", (*pos, beam), (*pos, a+.008), .056, .138, 4)
        taper(glass, "MilkGlass", (*pos, a), (*pos, b), .139, .215, 4)
        taper(glass, "Pine", (*pos, b-.008), (*pos, b+.139), .295, .041, 4)
        taper(trim, "Graphite", (*pos, b-.035), (*pos, b+.004), .27, .293, 4)
        taper(trim, "Graphite", (*pos, b+.125), (*pos, b+.227), .045, .015, 5)
        for l, h in zip(disk(pos, .14, 4), disk(pos, .219, 4)):
            tube(trim, "Graphite", (*l, a-.01), (*h, b), .017, 4)
        scroll = [(*at(x*side, 0), beam+h) for x, h in
                  [(.04,-.27),(.22,-.12),(.53,-.029),(.85,-.034),
                   (.939,-.108),(.91,-.185),(.82,-.174),(.81,-.113)]]
        for l, h in pairs(scroll):
            tube(trim, "Pine", l, h, .017, 4)


def bench(parts, p, u, z):
    """Pale end frames under a slatted seat, with a raked open back."""
    body, slats = parts
    at = frame(p, u)

    def plank(obj, mat, y, depth, height, thick, w=.969):
        bar(obj, mat, at(-w, y), at(w, y), depth, z+height, z+height+thick)

    for x in [-.828, .828]:
        bar(body, "Flax", at(x, -.25), at(x, .26), .15, z-.053, z+.387)
        bar(slats, "Seat", at(x, -.313), at(x, .314), .178, z-.017, z+.098)
        tube(body, "Flax", (*at(x, .194), z+.32), (*at(x, .357), z+1.0), .115, 4)
        for h in (.596, .754, .912):
            a = at(x, .131+(h-.32)*.24)
            tube(slats, "Iron", (*shift(a, left(u), -.04), z+h),
                 (*shift(a, left(u), .03), z+h), .021, 5)
    for j in range(4):
        plank(body if j in (0, 3) else slats, "Chestnut" if j == 0 else "Merbau",
              -.232+.135*j, .117, .381, .06)
    for j in range(3):
        plank(slats if j == 1 else body, "Merbau" if j else "Chestnut",
              .15+j*.038, .067, .535+j*.158, .124)


def rests(e, part):
    pads = part(2, "Rest bays beside loop and interior paths")
    seats = [part(6, "Mid Concrete frames and redwood seats"), part(6, "Near Seat slats and bolts")]
    fixtures = [part(7, "Mid Tapered standards and paired arms"), part(7, "Mid Opal lanterns"),
                part(7, "Near Cast bases, mullions and scrolls")]
    loop = e.way(LOOP)
    walk = e.way("w690047920")
    cross = e.way("w690047916")
    # Hand-selected clear tangents. Facing is estimated. Keep the end
    # beside each seat available as an empty companion bay.
    bays = []
    for pts, i, t, side in [
            (loop, 0, .55, -1), (loop, 1, .56, 1), (loop, 3, .38, -1),
            (loop, 5, .32, 1), (loop, 5, .81, 1), (loop, 8, .41, -1),
            (loop, 10, .54, -1), (loop, 12, .46, 1), (loop, 15, .55, 1),
            (walk, 2, .45, 1), (cross, 2, .53, 1)]:
        a, b = pts[i:i+2]
        p = blend(a, b, t)
        u = unit(a, b) if side == 1 else unit(b, a)
        at = frame(p, u)
        corners = [at(x, y) for x, y in [(-2.1,1), (2.1,1), (2.1,2.59),
                                          (1.85,2.84), (-1.85,2.84), (-2.1,2.59)]]
        pad = Polygon(corners)
        assert e.park.contains(pad) and pad.intersection(e.paths).area < .001, p
        assert max(e.ground(q) for q in corners) < .0001, p
        z = PATH_LIFT + FINISH
        for l, h in pairs(corners[1:]+corners[:1]):
            pads.face("Edge", (*l, LAWN), (*h, LAWN), (*h, z), (*l, z))
        bench(seats, at(-.56, 2.192), u, z)
        bays.append(pad)
    e.bays = union_all(bays)
    e.lamps = []
    for pts, i, t, side in [
            (loop, 0, .78, -1), (loop, 1, .74, 1), (loop, 3, .19, -1),
            (loop, 4, .68, 1), (loop, 5, .52, 1), (loop, 7, .64, 1),
            (loop, 8, .68, -1), (loop, 10, .23, -1), (loop, 11, .8, 1),
            (loop, 12, .73, 1), (loop, 15, .86, 1), (loop, 17, .51, 1),
            (walk, 1, .32, 1), (cross, 1, .43, -1),
            (e.way("w1293537767"), 0, .49, 1), (e.way("w1293537767"), 0, .49, -1)]:
        a, b = pts[i:i+2]
        u = unit(a, b)
        p = shift(blend(a, b, t), left(u), side*2.09)
        assert e.lawn.contains(Point(p).buffer(.42)) and e.bays.distance(Point(p)) > .39, p
        lantern(fixtures, p, u, e.ground(p)+LAWN)
        e.lamps.append(p)
    print("Bays and twin lanterns", len(bays), len(e.lamps))
    return pads


def crown(obj, p, z, radius, depth, rng, colors, n=6):
    """Asymmetrical convex lobes with a low shaded underside."""
    angle = rng.uniform(0, tau)
    rim = [(*shift(p, direction(angle+tau*i/n), radius*rng.uniform(.8,1.12)),
            z+depth*rng.uniform(-.1,.16)) for i in range(n)]
    peak = (*shift(p, direction(angle), radius*.18), z+depth*.62)
    root = (*p, z-depth*.51)
    for i in range(n):
        obj.face(rng.choice(colors[1:]), rim[i-1], rim[i], peak)
        obj.face(colors[0], rim[i], rim[i-1], root)


def leaf(parts, p, z, angle, reach, rise, drop, rng, far):
    spine, extra, tips = parts
    obj = spine if far else extra
    u = direction(angle)
    at = frame(p, u)
    color = rng.choice(("Royal", "Leaf", "Frond", "Jade"))
    # Triangular section folds around the high rib, visible from both
    # ground and air. Hanging pinnae emerge from within each fold.
    rings = []
    for t, w in ((.31, .18), (.68, .213)):
        h = z+4*rise*t*(1-t)-drop*t*t
        rings.append([(*at(t*reach, -w), h-.134), (*at(t*reach, w), h-.134),
                      (*at(t*reach, 0), h)])
    a, b = rings
    start, end = (*p, z), (*at(reach, 0), z-drop)
    for i, mat in enumerate((color, "Jade", color)):
        obj.face(mat, start, a[i], a[i-1])
        obj.face(mat, a[i-1], a[i], b[i], b[i-1])
        obj.face(mat, end, b[i-1], b[i])
    for side in (-1, 1):
        rail = [start, a[side == 1], b[side == 1], end]
        for j, (l, h) in enumerate(pairs(rail)):
            for k in range(3):
                r = (j+(k+.5)/3)/3
                width = sin(r*tau/2)**.6
                q = blend(l, h, (k+.5)/3)
                outer = shift(shift(q, u, .16), left(u), side*.245*width)
                tip = (*outer, q[2]-width*rng.uniform(.28,.56))
                rear, front = [blend(l, h, (k+dt)/3) for dt in (.04,.98)]
                ridge = (*shift(q, left(u), side*.082*width), q[2]-.037*width)
                if side == -1:
                    rear, front = front, rear
                tips.face(color, rear, ridge, tip)
                tips.face(color, ridge, front, tip)
                tips.face("Forest", front, rear, tip)


def palm(parts, p, z, rng):
    spine, extra, tips = parts
    angle = rng.random()*tau
    head = shift(p, direction(angle), rng.uniform(.13,.57))
    h = z+rng.uniform(5.05, 7.18)
    neck = blend(p, head, .84)
    taper(spine, "OldPalm", (*p, z-.5), (*neck, h-.93), .19, .104, 6)
    taper(spine, "Stem", (*neck, h-.94), (*head, h+.08), .133, .107, 6)
    taper(extra, "OldPalm", (*p, z-.12), (*blend(p, head, .09), z+.57), .249, .164, 7)
    for i in range(5):
        t = .1 + i*.17
        q = blend(p, neck, t)
        level = z+(h-.93-z)*t
        radius = .198-.086*t
        taper(tips, "Bough", (*q, level), (*q, level+.042), radius, radius-.009, 7)
    for i in range(9):
        high = i % 2 == 0
        levels = parts if i not in (3, 7) else (spine, tips, tips)
        leaf(levels, head, h, angle+tau*i/9+rng.uniform(-.15,.15),
             rng.uniform(2.05,2.77) if high else rng.uniform(1.72,2.3),
             rng.uniform(.83,1.27) if high else rng.uniform(.38,.75),
             rng.uniform(.01,.76) if high else rng.uniform(1.02,1.6), rng, high)


def trees(e, part):
    palm_parts = [part(5, "Royal palm shafts and folded fronds"),
                  part(5, "Mid Lower palm fans"), part(5, "Near Hanging leaflets and trunk rings")]
    wood = part(5, "Shade tree forks and shade canopy")
    foliage = part(5, "Mid Umbrella crowns")
    detail = part(5, "Near Outer foliage")
    pits = part(5, "Near Octagonal mulch pits and borders")
    rng = Random(1592)
    palms = [(-60,-.5), (-49,10), (-39,15), (-29,21.7), (-18,28.2), (-5,33.65),
             (14,38.5), (32,40.6), (45,38.2), (51.2,26.5), (51.3,15.1), (50,3.5),
             (43,-6.5), (29,-11), (36.5,-10.2), (24,-19.9), (39,-17.7), (13,-9.9),
             (1,-12.1), (-12,-16.9), (-32,-16.5), (-47,-12.5)]
    shade = [(-40,-.8), (-31,5), (-26,-5), (-10,2), (-5,20), (6,24), (23,26),
             (36,24), (22,5), (31,7), (-36,-21), (-18,-21), (4,-18.7)]
    e.trees = palms + shade
    for p in e.trees:
        assert e.lawn.contains(Point(p).buffer(.84)) and e.bays.distance(Point(p)) > .88, p
        assert min(dist(p, q) for q in e.lamps) > 3.5
        z = e.ground(p)+LAWN
        inside, outside = disk(p, .674, 8), disk(p, .814, 8)
        pits.face("Mulch", *((*q, e.ground(q)+LAWN+.021) for q in inside))
        for i in range(8):
            a, b, c, d = [(*q, e.ground(q)+LAWN+.066) for q in
                          (outside[i-1], outside[i], inside[i], inside[i-1])]
            pits.face("Cut", a, b, c, d)
            for l, h in [(a, b), (c, d)]:
                pits.face("Edge", (*l[:2], l[2]-.09), (*h[:2], h[2]-.09), h, l)
        if p in palms:
            palm(palm_parts, p, z, rng)
            continue
        h, spread = rng.uniform(4.4,6.49), rng.uniform(2.9,4.18)
        q = shift(p, direction(rng.uniform(0, tau)), .36)
        taper(wood, "Bark", (*p, z-.5), (*q, z+h*.79), .27, .125, 6)
        colors = ("Forest", "Jade", "Royal", "Moss")
        crown(wood, q, z+h, spread, .61*h, rng, colors, 8)
        for i, v in enumerate(disk(q, spread*.635, 4, rng.random()*tau)):
            limb = detail if i % 2 else foliage
            level = z+h*rng.uniform(.79,1.09)
            taper(limb, "Bark", (*blend(p,q,.51), z+h*.4), (*v, level), .135, .064, 4)
            crown(limb, v, level, spread*.59, spread*.61, rng, colors)
            for w in disk(v, spread*.37, 3, rng.uniform(0,tau)):
                crown(detail, w, level+rng.uniform(-.44,.73), spread*rng.uniform(.26,.43),
                      spread*.45, rng, colors, 5)
    print("Palm and shade trees", len(palms), len(shade))


def shore(e, part):
    """Estimated rock armour along the bay-facing park limit only."""
    path = e.way(PARK)
    bank = [*path[15:], *path[:5]]
    wall = part(4, "Sea face and toe at park limit")
    armor = part(4, "Mid Interlocking revetment blocks")
    chips = part(4, "Near Smaller stones and wet faces")
    palette = ("Splash", "Granite", "Andesite", "Lichen")
    rng = Random(550793402)
    count = 0
    for a, b in pairs(bank):
        u = unit(a, b)
        # This outline is clockwise. The left normal points to the bay.
        at = frame(a, u)
        length = dist(a, b)
        n = ceil(length/2.45)
        for j in range(n):
            l, r = at(j*length/n, 0), at((j+1)*length/n, 0)
            lo, hi = shift(l, left(u), -.78), shift(r, left(u), -.78)
            h, k = e.ground(l)+.437, e.ground(r)+.437
            wall.face("Splash", (*r, -1.68), (*l, -1.68), (*l, h), (*r, k))
            wall.face("Andesite", (*l, h), (*lo, e.ground(lo)+.363),
                      (*hi, e.ground(hi)+.363), (*r, k))
        n = ceil(length/.94)
        for i in range(n):
            x = (i+.5)*length/n
            p = at(x, rng.uniform(-.53,-.25))
            if e.paths.distance(Point(p)) < .94 or min(dist(q, p) for q in e.trees) < 1.39:
                continue
            count += 1
            crown(armor if i % 3 == 0 else chips, p, e.ground(p)+.39, rng.uniform(.54,.83),
                  rng.uniform(.37,.72), rng, palette, 5)
            for q in [at(x+.33, -.06), at(x-.29, -.8)]:
                crown(chips, q, e.ground(q)+.386, rng.uniform(.21,.41),
                      rng.uniform(.21,.46), rng, palette, 4)
    print("Shore m, rough blocks", round(LineString(bank).length, 2), count)


def gardens(e, part, island):
    """Short broken flowering hedges, clear of the paved fan at each junction."""
    shrubs = part(6, "Mid Clipped green beds and island planting")
    petals = part(6, "Near Coral flower clusters")
    rng = Random(690047915)
    count = 0

    def flower(p, z, r):
        h = r*rng.uniform(.83,1.23)
        crown(shrubs if count % 3 == 0 else petals, p, z+h*.395, r, h, rng,
              ("Forest", "Leaf", "Jade", "Moss"), 5)
        for angle in (rng.uniform(0,tau), rng.uniform(0,tau)):
            q = shift(p, direction(angle), r*rng.uniform(.12,.31))
            color = rng.choice(("Scarlet", "Ixora", "Ixora", "Butter"))
            crown(petals, q, z+h*.901, r*.216, r*.318, rng,
                  ("Scarlet", color, "Ixora"), 4)

    loop = e.way(LOOP)
    for way, i, sign, start, end in [
            (loop, 0, 1, .14,.84), (loop, 2, -1, .12,.93),
            (loop, 4, -1, .13,.93), (loop, 6, 1, .06,.95),
            (loop, 8, 1, .12,.9), (loop, 10, 1, .18,.85),
            (loop, 12, 1, .1,.86), (loop, 17, -1, .19,.87),
            (e.way("w1293537767"), 0, 1, .115,.69),
            (e.way("w1293537767"), 0, -1, .115,.69),
            (e.way("w690047917"), 0, -1, .14,.79),
            (e.way("w1293534653"), 0, 1, .18,.96)]:
        a, b = way[i:i+2]
        n = ceil(dist(a, b)*(end-start)/.67)
        for j in range(n):
            p = shift(blend(a, b, start+(end-start)*j/n), left(unit(a,b)), 1.968*sign)
            if not e.lawn.contains(Point(p).buffer(.62)) or e.bays.distance(Point(p)) < .63:
                continue
            if min(dist(q,p) for q in e.trees) < 1.39 or min(dist(q,p) for q in e.lamps) < .92:
                continue
            flower(p, e.ground(p)+LAWN, rng.uniform(.378,.521))
            count += 1
    # Separate planting on the narrow remnant of the parking island.
    for a, b in [((-192.26,-2.24),(-182.39,-8.72)), ((-80.4,-27.09),(-65.2,-27.59))]:
        n = ceil(dist(a,b)/.56)
        for j in range(n):
            p = blend(a, b, j/n)
            if island.contains(Point(p).buffer(.505)):
                flower(p, e.ground(p)+.47, .319)
                count += 1
    print("Flowering shrubs", count)


def model(e):
    assert e.area["base"] == [-947, 6040] and not e.area["suppress"]
    assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    scene = e.kit.bpy.context.scene
    e.kit.CREDIT += " Original geometry © Open PTY contributors, CC BY 4.0."
    scene["Credit"] = e.kit.CREDIT
    scene["Scope"] = "Z1 · Isla Naos #1592 · quick pending combined review"
    scene["Survey"] = " | ".join(f"{k} v{e.features[k]['v']}" for k in e.area["refs"])
    scene["Survey limitations"] = (
        "Estimated park edge treatment, shore armour, planting, rests, lighting, parking fittings, "
        "pier structure, levels and apron. Occluded areas provisional. Access unverified. "
        "Retained street crossings and the service aisle belong to adjacent assignments.")
    scene["Ground"] = "Modified Copernicus GLO-30, estimated display grade. Pier toe is illustrative."
    scene["Primary view"] = "Cycle approach from Avenida Amador to w690047915"
    for screen in e.kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location = (-87, 8, 3)
                view.view_distance = 292

    parts = []

    def part(i, name):
        parts.append(Part(i, name))
        return parts[-1]

    e.planes = planes(e)
    # 2 m beyond the 10 m retained carriageways belongs to naoscalzada.
    # Radius includes margin for each extended corner in Batch.street.
    e.road = union_all([LineString(e.way(k)).buffer(w/2+2.2, quad_segs=8)
                        for k, w in PLAN["widths"].items() if w >= 7])
    e.park = Polygon(e.way(PARK)).difference(e.road)
    e.seams = part(1, "Near Subcentimetre returns at paving joints")
    paths(e, part)
    ground = e.lawn.difference(e.bays)
    bank = e.way(PARK)
    shore_limit = LineString([*bank[15:], *bank[:5]])
    banks = part(2, "Near Verge returns")
    for i, patch in enumerate(get_parts(ground)):
        if patch.area < .01:
            continue
        obj = part(2, f"Park w550793402 lawn {i+1}")
        fitted(e, obj, "Lawn" if i % 3 else "Sward", patch, LAWN, "Edge",
               side_part=banks, join=(shore_limit, LAWN))
    island = parking(e, part)
    landing(e, part)
    trees(e, part)
    shore(e, part)
    gardens(e, part, island)
    for obj in parts:
        assert obj.faces, obj.name
        obj.finish()


if __name__ == "__main__":
    build("naosparque", PLAN, model, PAINT, GROUPS)
