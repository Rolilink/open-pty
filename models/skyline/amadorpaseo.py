# SPDX-License-Identifier: GPL-3.0-or-later
"""Amador #1238, commercial paseo and beach access, 2027-01-01.

Original geometry © Open PTY contributors, CC BY 4.0.
Plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
Grades in metres EGM2008 from the project's adjusted Copernicus GLO-30
surface. Section widths, furniture, planting and pavement details are
estimates based on the supplied factual views. See SOURCES.md.
2027-01-01 revision: rotunda, promenade and shade. The bronze group is
an original symbolic composition. Poses, count and proportions are artistic.
2027-01-01: revised circular paving, kerb joints, bay lights and shop approaches.
"""
import json
from math import ceil, cos, dist, floor, sin, tau
from pathlib import Path
from random import Random
from types import SimpleNamespace

from shapely import LineString, Point, Polygon, box, constrained_delaunay_triangles as triangulate
from shapely import line_merge, union_all
from shapely.geometry.polygon import orient
from shapely.strtree import STRtree
from shapely.ops import split

from amador_avenue import (
    BLUE, IRON, PATH_LIFT, PAVING, RED, ROAD_LIFT, WHITE, YELLOW, Road,
    PAINT as AVENUE_PAINT, band, hedge, jnormal, lantern, palm, path_band,
    rectangle,
)
from amadorlocal import Front, MOSES, PENCAS, PENCAS_SILL, SHADE, PLAN as SHOP_PLAN
from cinta import Part, Spine, bar, blend, direction, disk, left, shift, taper, unit
from cinta_host import build
from concordia import tube

NAME = "amadorpaseo"
PLAN = json.loads(Path(__file__).with_suffix(".plan.json").read_text())
GROUPS = ["STREET | Carriageways and roundabout", "STREET | Drives and approaches",
          "FOOT | Sidewalks and public paths", "FOOT | Beach paths and steps",
          "DETAIL | Crossings, seams and kerbs", "FURNITURE | Stops and lights",
          "PLANTED | Medians, verges and canopy"]
PAINT = {
    **AVENUE_PAINT,
    "Paseo concrete": ("Concrete", "c4beb2"),
    "Paseo roundabout": AVENUE_PAINT["Amador asphalt"],
    "Apron brick": ("Concrete", "9e604d"),
    "Apron grout": ("Concrete", "804b3c"),
    "Shell": ("Concrete", "ded4ba"),
    "Baluster": ("Concrete", "f1eee5"),
    "Bronze": ("Metal", "846542"),
    "Patina": ("Metal", "564936"),
    "Bronze light": ("Metal", "ae895a"),
    "Flag red": ("Paint", "cc2338"),
    "Flag blue": ("Paint", "163b74"),
    "Pole": ("Metal", "c4c8c7"),
    "Paseo drive": ("Concrete", "a5a49b"),
    "Court paving": ("Concrete", "cec6b9"),
    "Paseo seams": ("Concrete", "a29d92"),
    "Paseo brick": ("Concrete", "a0735d"),
    "Paseo beach": ("Concrete", "c3ad8a"),
    "Paseo lawn": ("Paint", "658456"),
    "Paseo shade": ("Paint", "46683f"),
}

MAIN = ("w1262673806", "w1262673808")
ROUND = ("w580974590", "w700669414", "w700671808", "w700671807")
LINK = ("w1262673807", "w1262673812", "w863560635")
DRIVE = ("w1262673811", "w74450868", "w1262673813", "w1262673814")
FOOT = ("w863562496", "w487831634", "w1489185091")
SHOP_SIDE = {SHADE: -2.65, PENCAS: -4.48, MOSES: -4.32}
ASPHALT = ("w661286088", "w661286087")
RIM = 9.68
SECTORS = 48


def pieces(shape, kind):
    if shape.geom_type == kind:
        if not shape.is_empty:
            yield shape
    elif hasattr(shape, "geoms"):
        for item in shape.geoms:
            yield from pieces(item, kind)


def ribbon(points, width):
    return path_band(Spine(points), -width/2, width/2, spacing=5)


def line_buffer(points, width, cap="flat"):
    return LineString(points).buffer(width/2, cap_style=cap, join_style="round", quad_segs=5)


def patch_triangles(shape, step):
    """Split long corridors into short runs for terrain and grade sampling."""
    if shape.is_empty:
        return
    x0, y0, x1, y1 = shape.bounds
    for i in range(floor(y0/step), ceil(y1/step)):
        row = shape.intersection(box(x0-1, i*step, x1+1, (i+1)*step))
        for p in pieces(row, "Polygon"):
            for tri in triangulate(p).geoms:
                if tri.area > .000015:
                    yield tuple(orient(tri).exterior.coords)[:3]


class Surface:
    """One tessellation for slab, traffic paint and the elevations it meets."""
    def __init__(self, part, patches, height, spacing=5):
        self.height = height
        self.facets, self.heights = [], []
        for shape, color in patches:
            for ring in patch_triangles(shape, spacing):
                z = [height(p) for p in ring]
                part.face(color, *((*p, h) for p, h in zip(ring, z)))
                self.facets.append(Polygon(ring))
                self.heights.append(z)
        self.index = STRtree(self.facets)
        self.shape = union_all(self.facets)

    def facet_height(self, i, p):
        a, b, c = self.facets[i].exterior.coords[:3]
        vx, vy = b[0]-a[0], b[1]-a[1]
        wx, wy = c[0]-a[0], c[1]-a[1]
        x, y = p[0]-a[0], p[1]-a[1]
        det = vx*wy-vy*wx
        za, zb, zc = self.heights[i]
        return za + (zb-za)*(x*wy-y*wx)/det + (zc-za)*(vx*y-vy*x)/det

    def at(self, p):
        q = Point(p)
        for i in self.index.query(q.buffer(.0001)):
            if self.facets[i].distance(q) < .0001:
                return self.facet_height(i, p)
        return self.height(p)

    def paint(self, part, color, shape, lift=.011):
        for i in self.index.query(shape, predicate="intersects"):
            for p in pieces(self.facets[i].intersection(shape), "Polygon"):
                for tri in triangulate(p).geoms:
                    if tri.area > .000006:
                        ring = tuple(orient(tri).exterior.coords)[:3]
                        part.face(color, *((*q, self.facet_height(i, q)+lift) for q in ring))


def draw(part, color, shape, height, spacing=5):
    for tri in patch_triangles(shape, spacing):
        part.face(color, *((*p, height(p)) for p in tri))


def shop_front_pinch(p):
    return 1.12*max(0, 1-max(0, abs(p[1]-86)-26)/15)


def roadwork(e, street, drives, native_court):
    # Feed the matching OSM order and cap profiles to the adjacent road helper.
    aw, ae = e.way(ASPHALT[0]), e.way(ASPHALT[1])[::-1]
    aw, ae = ([p for p in way if p[1] > -205] for way in (aw, ae))
    neighbor = (Road(e, aw, ae), Road(e, ae, aw))
    outside = union_all([r.shape for r in neighbor])
    seams = [(tuple(r.rows[0]), LineString([p[:2] for p in r.rows[0]])) for r in neighbor]
    round_pts = [p for k in ROUND for p in e.way(k)[:-1]]
    round_axis = Spine([*round_pts, round_pts[0]])
    loop = Polygon(round_pts)
    hub = loop.centroid.coords[0]
    island = Polygon(disk(hub, RIM, SECTORS))
    assert island.distance(outside) > .5 and island.distance(loop.boundary) > 4.4
    circle = loop.buffer(4.45, join_style="round", quad_segs=5)
    # Bridge the angled model boundary with a full-width, short cap from
    # each existing asphalt edge to the circulating lanes. Trim both caps
    # to one common inner radius before cutting the grade seams.
    collars = []
    for r, (row, _) in zip(neighbor, seams):
        u = r.axis.tangent(0)
        a, _, b = (p[:2] for p in row)
        collars.append(Polygon([a, b, shift(b, u, -4.5), shift(a, u, -4.5)]))
    circle = union_all((circle, *collars)).difference(outside).difference(island)
    main_axes = [Spine(e.way(k)) for k in MAIN]
    west = main_axes[0]
    edge = []
    for s in west.between(0, west.length, 4):
        p = west.at(s)
        edge.append(shift(p, jnormal(west, s), -3.66+shop_front_pinch(p)))
    east_edge = [shift(west.at(s), jnormal(west, s), 3.66)
                 for s in west.between(0, west.length, 4)]
    main = band(edge, east_edge).union(path_band(main_axes[1], -3.66, 3.66, spacing=5)).difference(island)
    links = union_all([line_buffer(e.way(k), 4.8 if k == LINK[0] else 3.65, "round") for k in LINK])
    run = circle.union(main).union(links)
    access = union_all([line_buffer(e.way(k), w, "round") for k, w in zip(DRIVE, (5.8, 6.4, 4.8, 4.8))])
    # Retained Calle Perón, Playa service drive and the workshop court meet
    # the replaced pavements without extending those unsuppressed ways.
    peron = LineString(e.way("w1268492770"))
    court_mouth = line_buffer([west.at(west.project((23, 25))), (20, 25), (15, 23)], 5.6, "round")
    access = access.union(court_mouth)
    retained_drive = line_buffer(e.way("w1489185085"), 5.4)
    access = access.difference(run.union(outside).union(retained_drive))

    def grade(p):
        raw = e.ground(p)+ROAD_LIFT
        q = Point(p)
        for row, line in seams:
            d = q.distance(line)
            if d < 3:
                s = line.project(q)/5
                i = min(1, int(s))
                _, _, target = blend(row[i], row[i+1], s-i)
                return blend((target,), (raw,), d/3)[0]
        return raw

    circle_patches = list(pieces(circle, "Polygon"))
    for r, (row, _) in zip(neighbor, seams):
        p, u = row[1][:2], r.axis.tangent(0)
        cut = LineString([shift(p,u,-65), shift(p,u,10)])
        circle_patches = [q for shape in circle_patches for q in split(shape, cut).geoms]
    # Carry the asphalt past both halves of the zebra. The shop run
    # remains jointed concrete. Partition the deck without an overlay.
    throat = box(10, -150, 70, -78)
    approaches = main.difference(circle)
    road = Surface(street, [(approaches.difference(throat), "Paseo concrete"),
                            (approaches.intersection(throat), "Paseo roundabout"),
                            *((q, "Paseo roundabout") for q in circle_patches),
                            (links.difference(main.union(circle)), "Paseo concrete")], grade)
    court_link = access.intersection(court_mouth).difference(native_court)
    other_drives = access.difference(court_mouth)

    def drive_grade(p):
        q = Point(p)
        if court_mouth.buffer(.001).covers(q):
            fraction = min(1, q.distance(native_court)/3.2)
            return e.ground(p)+.038+(ROAD_LIFT-.038)*fraction
        return grade(p)

    service = Surface(drives, [(other_drives, "Paseo drive"), (court_link, "Paseo drive")], drive_grade)
    interface = court_link.boundary.intersection(native_court.boundary.buffer(.0001))
    assert interface.length > 3.0
    for line in pieces(interface, "LineString"):
        q = line.interpolate(.5, normalized=True).coords[0]
        assert abs(service.at(q)-e.ground(q)-.038) < .021
    assert all(road.shape.buffer(.0002).covers(s) for _, s in seams)
    for k, (row, line) in zip(ASPHALT, seams):
        checks = [line.interpolate(i/20, normalized=True).coords[0] for i in range(21)]
        error = max(abs(road.at(p)-grade(p)) for p in checks)
        assert error < .001, (k, error)
        print("ASPHALT JOIN", k, "width", round(line.length, 3),
              "EGM2008", [round(p[2], 3) for p in row], "max delta", round(error, 5))
    for key in (*MAIN, *ROUND, *LINK, *DRIVE):
        center = LineString(e.way(key))
        gap = center.difference(road.shape.buffer(.003).union(service.shape.buffer(.003))
                                .union(outside.buffer(.003))).length
        assert gap < .01, (key, gap)
    assert road.shape.intersection(island).area < .0001
    assert road.shape.buffer(.001).covers(island.boundary)
    # Mirror the adjacent avenue's median cut using these same plan lines.
    # Its short end chord leaves a small patch inside the south brick band.
    cuts = union_all([line_buffer(e.way(k),10) for k in ROUND[:3]])
    median = band(neighbor[0].edges[1],neighbor[1].edges[0]).difference(outside.union(cuts))
    return road, service, main_axes, round_axis, outside, peron, retained_drive, island, median.intersection(island)


def local_polygon(front, points):
    return Polygon([front.world(p) for p in points])


def shop_edges(e):
    # Snap just the interfaces to the adjoining asset's millimetre grid.
    # The survey stores these same OSM revisions to the nearest cm.
    def contact(key):
        row = SHOP_PLAN["features"][key]
        assert row["rev"] == e.features[key]["v"]
        points = [e.local(q) for q in row["points"]]
        assert all(dist(a,b) < .0071 for a,b in zip(points,e.way(key),strict=True))
        return points

    joint = SimpleNamespace(way=contact, ground=e.ground)
    r = Front(joint, SHADE, 1, 0)
    p = Front(joint, PENCAS, 5, 4)
    m = Front(joint, MOSES, 1, 0)
    r_apron = [(17,-1.42), (28,-1.42), (28,0), (17,0)]
    p_apron = [(2.5,-8), (6,-8), (6,-6.1), (2.5,-6.1)]
    m_apron = [(.02,-3.28), (8.2,-3.28), (8.2,0), (.02,0)]
    court = local_polygon(p, [(-4.94,-16.5),(.06,-16.5),(.06,-11),(11,-10),(23.9,-5),
                              (26.5,-1.6),(33.7,6),(34.1,13.7),(25.4,23),(11,22),(11,6),(-4.94,6)])
    entries = [(r, (22.5,-1.42), (22.5,0), 3.60, .038, r_apron),
               (p, (4.27,-8), (4.27,-6.12), 2.65, .061, p_apron),
               (m, (3.015,-3.28), (3.015,-1.48), 3.21, .038, m_apron)]
    return entries, court


def perpendicular(axis, p):
    s = axis.project(p)
    return axis.at(s), left(axis.tangent(s))


def lower_approach(part, front, spur, walk, court):
    """Estimated Pencas return around the outside of the first parking column.

    The level landing reaches both leaves before the stall stripe.
    All heights are estimates in the same frame as amadorlocal.pencas.
    """
    assert front.key == PENCAS
    slab = part(3, "Pencas | Lower entry from the commercial walk")
    # Right edge of the diagonal spur, in the shop's frontage frame.
    a,b = [front.uv(spur.exterior.coords[i]) for i in (3,2)]

    def entry(u):
        v = a[1]+(b[1]-a[1])*(u-a[0])/(b[0]-a[0])
        return u,v,walk.at(front.world((u,v)))

    def apron(u,v):
        return u,v,front.ground((u,v))+.061

    # Butt against the existing stair apron and its short side strip,
    # then diverge from that strip before its dead end against the post.
    rows = [(entry(6),entry(8.1)),
            (apron(6,-8),(8.6,-8,4.40)),
            (apron(7.4,-6.1),(9.2,-6.1,4.463)),
            (apron(7.4,-3),(9.2,-3,4.608)),
            ((7.4,1.4,4.9776),(9.2,2.16,4.9877)),
            ((6.2,2.56,5.0983),(7.3,3.56,5.1455)),
            ((4.46,3.72,5.2334),(6.36,4.23,5.2218)),
            ((4.46,4.64,PENCAS_SILL),(6.36,4.64,PENCAS_SILL)),
            ((4.46,5.87,PENCAS_SILL),(6.36,5.87,PENCAS_SILL))]

    def vertex(p):
        return (*front.world(p),p[2])

    def side(p,q):
        # Edge follows the same affine court grade as the parking surface.
        low = [(*front.world(t),front.ground(t[:2])+.038) for t in (p,q)]
        pts = [*low,vertex(q),vertex(p)]
        if abs(pts[0][2]-p[2]) < .0001:
            pts.pop()
        if abs(pts[1][2]-q[2]) < .0001:
            pts.pop(1)
        slab.face("Curb",*pts)

    triangles = [(rows[1][0],rows[2][0],apron(6,-6.1))]
    for i,((a,b),(c,d)) in enumerate(zip(rows,rows[1:])):
        triangles.extend(((a,b,c),(b,d,c)))
        side(b,d)
        if i == 0 or i >= 3:
            side(c,a)
    # The final 1.23 m of paving reaches under both door leaves. Close
    # the back edge under the frame instead of continuing into the wall.
    left_sill,jamb = rows[-1]
    side(jamb,left_sill)
    footprint = union_all([Polygon([p[:2] for p in tri]) for tri in triangles])
    assert footprint.distance(box(6.28,.33,6.92,.97)) > .4  # capital
    assert footprint.disjoint(box(2.95,-6.12,5.6,0))  # stair
    assert court.buffer(.001).covers(local_polygon(front,footprint.exterior.coords))
    for tri in triangles:
        x,y,z = tri[0]
        u,v,h = [k-l for k,l in zip(tri[1],tri[0])]
        m,n,g = [k-l for k,l in zip(tri[2],tri[0])]
        # Positive winding and bounded slope in every direction.
        assert ((n*h-v*g)**2+(u*g-m*h)**2)**.5 < .089*(u*n-v*m), tri
        assert all(front.ground(t[:2])+.038 <= t[2]+.00001 for t in tri)
        # Test the lowest downstand across the entire path, including edges.
        assert max(t[2] for t in tri) < 7.43-2.17
        slab.face("Court paving",*map(vertex,tri))
    for i in range(21):
        p = blend(*rows[0],i/20)
        assert abs(walk.at(front.world(p))-p[2]) < .001
    for p in [*(blend(*row,.5) for row in rows), jamb]:
        x,y,z = vertex(p)
        print("PENCAS LOWER E S H",round(x,3),round(-y,3),round(z,3))


def curbing(part, faces, block, surface, paving, floor_at, openings, width=.16):
    """Keep asphalt on the right, with shared mitres along the exposed left."""
    # Close zero-width cuts between tessellated patches before tracing.
    # Otherwise both sides of the seam get a kerb across the circulating lane.
    outline = block.buffer(.001,join_style="mitre").buffer(-.001,join_style="mitre")
    assert outline.symmetric_difference(block).area < .000001
    tops = []
    for poly in pieces(outline, "Polygon"):
        edge = orient(poly, sign=-1).boundary.difference(openings)
        for ring in pieces(line_merge(edge, directed=True), "LineString"):
            # A grade split too close to a sharp corner can invert a mitre.
            coords = []
            for p in ring.coords:
                if coords and dist(coords[-1],p) < .000001:
                    continue
                if (len(coords) > 1 and min(dist(coords[-1],p),dist(*coords[-2:])) < 2*width
                        and Point(coords[-1]).distance(LineString([coords[-2],p])) < .00001):
                    coords.pop()
                coords.append(p)
            normals = [left(unit(a,b)) for a,b in zip(coords,coords[1:])]
            normals = [normals[-1] if ring.is_closed else normals[0], *normals,
                       normals[0] if ring.is_closed else normals[-1]]
            rows = []
            for p,u,v in zip(coords,normals,normals[1:]):
                n = (u[0]+v[0],u[1]+v[1])
                q = shift(p,n,width/(1+u[0]*v[0]+u[1]*v[1]))
                z = surface.at(p)
                h = max(z+.047,paving(q))
                rows.append(((*p,z-.015), (*p,h), (*q,h), (*q,min(h-.025,floor_at(q)-.01))))
            for a,b in zip(rows,rows[1:]):
                top = (a[1],b[1],b[2],a[2])
                cap = Polygon([p[:2] for p in top])
                assert cap.is_valid and cap.exterior.is_ccw
                tops.append(cap)
                part.face(YELLOW,*top)
                faces.face(YELLOW,a[0],b[0],b[1],a[1])
                faces.face("Curb",a[2],b[2],b[3],a[3])
            if not ring.is_closed:
                faces.face("Curb",*rows[0])
                faces.face("Curb",*reversed(rows[-1]))
    caps = union_all(tops)
    assert sum(t.area for t in tops)-caps.area < .000001
    assert caps.intersection(block).area < .000001


def zebra(road, part, p, u, count=11):
    n = left(u)
    for i in range(-(count//2), count//2+1):
        c = shift(p, u, i*.73)
        road.paint(part, WHITE, rectangle(shift(c, n, -1.27), shift(c, n, 1.27), .39), .017)


def beach_access(e, foot, stair, rails, walk):
    p = e.way("w1489185091")
    a, b = e.way("w1489185090")
    assert dist(a, p[1])+dist(b, p[4]) < .001
    # The mapped path folds back at the beach; its two legs skirt the
    # strand. Keep the short, separately tagged stair as a shortcut.
    stair_shape = rectangle(a, b, 2.12)
    # Match geographic ends of each spur before adding the folded ramp.
    def grade(q):
        head = max(0, 1-Point(q).distance(walk)/6.)
        toe = max(0, 1-dist(b, q)/8.)
        return e.ground(q)+.15 + .20*head - .055*toe

    outline = ribbon(p, 1.84).difference(walk).difference(stair_shape)
    draw(foot, "Paseo beach", outline, grade, spacing=4)
    axis = unit(a, b)
    n = left(axis)
    high, low = grade(a), grade(b)
    span = dist(a, b)
    levels = (high, high, blend((high,), (low,), .33)[0],
              blend((high,), (low,), .67)[0], low, low)
    stations = (0, .95, 2.43, 4.55, 6.87, span)
    last_z = high
    for i, (start, end) in enumerate(zip(stations, stations[1:])):
        z = levels[i+1]
        l, r = shift(a, axis, start), shift(a, axis, end)
        row = [shift(l, n, -1.06), shift(r, n, -1.06), shift(r, n, 1.06), shift(l, n, 1.06)]
        stair.face(PAVING, *((*q, z) for q in row))
        if last_z-z > .001:
            stair.face("Paseo drive", (*row[0], z), (*row[3], z),
                       (*row[3], last_z), (*row[0], last_z))
        for j in (0, 2):
            q, w = row[j], row[(j+1)%4]
            stair.face("Paseo beach", (*q, z), (*w, z),
                       (*w, min(z-.03, e.ground(w)-.03)), (*q, min(z-.03, e.ground(q)-.03)))
        last_z = z
    for side in (-1, 1):
        root, tip = shift(a, n, side*.94), shift(b, n, side*.94)
        tube(rails, IRON, (*shift(root, axis, .22), high+.89),
             (*shift(tip, axis, -.25), low+.89), .034, 6)
        for t in (.05, .34, .65, .94):
            c = blend(root, tip, t)
            tube(rails, IRON, (*c, min(grade(c), high)-.04),
                 (*c, high+(low-high)*t+.89), .027, 5)
    print("BEACH JOINS", round(grade(p[0]), 3), round(high, 3), round(low, 3))
    return outline.union(stair_shape)


def seat(part, p, u, z):
    n = left(u)
    for side in (-1, 1):
        q = shift(p, u, side*.68)
        bar(part, "Seat", shift(q, n, -.23), shift(q, n, .23), .16, z-.12, z+.43)
        taper(part, IRON, (*shift(q, n, .18), z+.38), (*shift(q, n, .23), z+.86), .034, .026, 4)
    for off in (-.14, 0, .14, .218):
        q = shift(p, n, off)
        h = .44 if off < .2 else .76
        bar(part, "Timber", shift(q, u, -.85), shift(q, u, .85), .104, z+h, z+h+.065)


def bus_stop(e, part, p, u, z, key):
    n = left(u)
    seat(part, p, u, z)
    q = shift(p, u, 1.29)
    taper(part, IRON, (*q, z-.10), (*q, z+.74), .19, .20, 8)
    taper(part, "Curb", (*q, z+.74), (*q, z+.81), .20, .176, 8)
    q = shift(p, u, -1.55)
    taper(part, IRON, (*q, z-.10), (*q, z+2.29), .034, .026, 6)
    bar(part, "Amador sign blue", shift(q, u, -.16), shift(q, u, .16), .065, z+1.94, z+2.30)
    q = shift(q, n, .038)
    bar(part, WHITE, shift(q, u, -.102), shift(q, u, .102), .012, z+2.17, z+2.205)
    print("STOP", key, *(round(v, 2) for v in (*p, z)))


def crown(part, p, z, radius, height, phase, palette, sides=7):
    lo = [(*q, z) for q in disk(p, radius, sides, phase)]
    hi = [(*q, z+height*.55) for q in disk(p, radius*.71, sides, phase+.13)]
    top = (*shift(p, direction(phase), radius*.14), z+height)
    tip = (*p, z-height*.45)
    for i in range(sides):
        j = (i+1)%sides
        color = palette[i%len(palette)]
        part.face(color, lo[j], lo[i], tip)
        part.face(color, lo[i], lo[j], hi[j], hi[i])
        part.face(color, hi[i], hi[j], top)


def broadleaf(e, trunks, leaves, detail, p, height, spread, rng):
    z = e.ground(p)
    phase = rng.random()*tau
    knee = shift(p, direction(phase), .4)
    taper(trunks, "Bark", (*p, z-.10), (*knee, z+height*.72), .29, .13, 7)
    for i in range(3):
        angle = phase+i*tau/3
        q = shift(knee, direction(angle), spread*.54)
        branch = (*q, z+height*(.70+.045*i))
        tube(detail, "Bark", (*knee, z+height*.47), branch, .09, 5)
        crown(leaves, q, branch[2], spread*.70, height*.28, angle, ("Shade", "Leaf", "Fern"), 6)
    crown(leaves, knee, z+height*.83, spread*.72, height*.23, phase, ("Leaf", "Fern", "Moss"))


def flagstaff(part, detail, p, z):
    """Quartered cloth, with the two stars inset on individual flat folds."""
    # Keep the finial inside the existing registered vertical envelope.
    top = 14.4319-.09
    taper(part, "Pole", (*p, z), (*p, top), .099, .046, 8)
    taper(detail, "Bronze light", (*p, top-.02), (*p, top+.09), .079, .044, 7)
    u = direction(.26)
    n = left(u)
    folds = [(0, 0, 0), (.10, .13, -.06), (.40, .31, -.24),
             (.50, .14, -.21), (.60, -.05, -.20), (.90, -.24, -.43), (1, -.12, -.48)]

    def cloth(i, h, side):
        f, ripple, sag = folds[i]
        q = shift(shift(p, u, .045+f*2.91), n, ripple+side*.014)
        return (*q, top-2.17+1.94*h+sag)

    for i in range(len(folds)-1):
        for j, color in enumerate(("Flag blue", WHITE) if i < 3 else (WHITE, "Flag red")):
            for side in (-1, 1):
                face = [cloth(k, h/2, side) for k, h in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
                part.face(color, *(face if side < 0 else face[::-1]))
                if color == WHITE and i in (1, 4):
                    center = blend(face[0], face[2], .5)
                    center = (*shift(center, n, side*.012), center[2])
                    tips = []
                    for k in range(10):
                        angle = tau*(.25+k/10)
                        r = .329 if k%2 == 0 else .131
                        a = blend(cloth(i, .25+j/2, side),
                                  cloth(i+1, .25+j/2, side), .5+r*cos(angle))
                        tips.append((*shift(a,n,side*.012), a[2]+r*sin(angle)))
                    for a, b in zip(tips[-1:]+tips[:-1], tips):
                        part.face("Flag blue" if j else "Flag red", center,
                                  *((a,b) if side < 0 else (b,a)))


def bronze_ensemble(part, detail, center, z):
    # Independent, faceted figures. A lifted arm and three different
    # stances leave daylight through the group from both approaches.
    for i, (angle, radius, height, reach) in enumerate((
            (.24, 1.42, 2.38, .85), (2.65, 1.54, 2.19, .67),
            (3.58, 1.13, 1.58, .76), (5.03, 1.06, 2.08, .53))):
        p = shift(center, direction(angle), radius)
        u = direction(angle+tau/2+(.31 if i%2 else -.27))
        n = left(u)

        def point(x, y, h):
            return (*shift(shift(p, u, height*x), n, height*y), z+height*h)

        for side in (-1, 1):
            foot = point(.067*side, .077*side, .035)
            knee = point(.032+.035*side, .054*side, .258)
            tube(part, "Patina", foot, knee, height*.043, 5)
            tube(part, "Bronze", knee, point(0, .047*side, .49), height*.054, 5)
            bar(part, "Patina", shift(foot,u,-.08), shift(foot,u,.21), .156, z-.01, foot[2]+.055)
            elbow = point(.118, .145*side, .62 if side < 0 else reach-.025)
            hand = point(.241, .069*side, .56 if side < 0 else reach+.084)
            tube(part, "Bronze", point(.021, side*.091, .759), elbow, height*.04, 5)
            tube(part, "Bronze light", elbow, hand, height*.031, 5)
            taper(detail, "Bronze", hand, (*hand[:2],hand[2]+.109), .082, .064, 5)
        taper(part, "Patina", point(-.018,0,.126 if i == 1 else .40),
              point(0,0,.56), height*(.155 if i == 1 else .109), height*.086, 7)
        taper(part, "Bronze", point(0,0,.54), point(.036,0,.788), height*.089, height*.121, 7)
        taper(part, "Bronze", point(.036,0,.786), point(.042,0,.847), height*.118, height*.052, 7)
        taper(part, "Bronze light", point(.054,0,.837), point(.051,0,.946), height*.046, height*.076, 7)
        taper(part, "Patina", point(.046,0,.938), point(.034,0,1), height*.081, height*.042, 7)


def rotunda(e, road, island, part, median):
    hub = island.centroid.coords[0]
    apron = part(3, "Rotunda | Brick band, shell apron and planting")
    details = part(5, "Near Rotunda | Paver joints and rolled rim")
    plinth = part(6, "Rotunda | Stepped stone dais and flagstaff")
    bronze = part(6, "Mid Rotunda | Original bronze ensemble")
    relief = part(6, "Near Rotunda | Bronze and flag details")
    shrubs = part(7, "Mid Rotunda | Flower beds")
    flowers = part(7, "Near Rotunda | Flowering tips")
    # Follow the crossfall at the asphalt. Ease into a flatter planted
    # centre to support a level pedestal, without editing the terrain.
    def level(q):
        f = min(1, dist(q,hub)/6)
        return e.ground(hub)+.684 + (e.ground(q)-e.ground(hub))*f

    def row(r, lift):
        return [(*p, level(p)+lift) for p in disk(hub,r,SECTORS)]

    # Follow every extra vertex where the road was split at a grade
    # seam. Bridge these to the regular brick ring without T-junctions.
    rim, = [r for poly in pieces(road.shape,"Polygon") for r in poly.interiors
            if Polygon(r).covers(island.centroid)]
    assert rim.hausdorff_distance(island.boundary) < .0001
    # Roll up from the unchanged asphalt to a continuous raised brick
    # apron above the neighbouring median (+.555 m), below the shell lip.
    rings = [(row(9.53,-.094),None), (row(7.46,-.079),"Apron brick"),
             (row(7.39,-.05),"Shell"), (row(7.21,-.033),"Plaster"),
             (row(5.84,-.033),"Shell"), (row(5.72,.019),"Plaster"),
             (row(5.56,.028),"Paseo lawn"), (row(2.18,.06),"Paseo lawn")]
    assert Polygon(disk(hub,9.53,SECTORS)).covers(median)
    assert median.disjoint(Polygon(disk(hub,7.46,SECTORS)))
    joints = []
    outer = list(island.exterior.coords)[:-1]
    inner = rings[0][0]
    points = [Point(q) for q in list(rim.coords)[:-1]]
    for i in range(SECTORS):
        edge = LineString([outer[i-1],outer[i]])
        chain = sorted((q for q in points if edge.distance(q) < .00001),key=edge.project)
        vertices = [q.coords[0] for q in chain]
        for a,b in zip(vertices,vertices[1:]):
            za,zb = road.at(a),road.at(b)
            apron.face(YELLOW,(*a,za),(*b,zb),inner[i-1])
            joints.append(abs(road.at(blend(a,b,.5))-(za+zb)/2))
        apron.face(YELLOW,(*outer[i],road.at(outer[i])),inner[i],inner[i-1])
    assert len(joints) == len(points) and max(joints) < .001
    for (outer,_), (inner,color) in zip(rings,rings[1:]):
        for i in range(SECTORS):
            apron.face(color, outer[i-1], outer[i], inner[i], inner[i-1])
    # Check the projected winding and coverage of every ring including
    # the split road joint. Check brick vertex lifts over the median.
    points = list(apron.points)
    patches = []
    for face,index in zip(apron.faces,apron.index):
        vertices = [points[k] for k in face]
        patch = Polygon([q[:2] for q in vertices])
        assert patch.is_valid and patch.exterior.is_ccw
        patches.append(patch)
        if index == apron.slots["Apron brick"] and patch.intersects(median):
            assert min(z-e.ground((x,y)) for x,y,z in vertices) > .58
    expected = island.difference(Polygon(disk(hub,2.18,SECTORS)))
    assert expected.symmetric_difference(union_all(patches)).area < .000001
    assert abs(sum(p.area for p in patches)-expected.area) < .000001
    for i in range(SECTORS):
        a,b = rings[0][0][i],rings[1][0][i]
        n = left(unit(a[:2],b[:2]))
        details.face("Apron grout", *((*shift(q,n,w),q[2]+.009)
                     for q,w in ((a,-.014),(b,-.014),(b,.014),(a,.014))))
    z = e.ground(hub)+1.24
    for r, low, high, mat in ((2.48,-.81,-.44,"Shell"), (2.32,-.44,-.11,"Plaster"),
                              (2.39,-.11,0,"Shell"), (2.16,0,.043,"Patina")):
        taper(plinth,mat,(*hub,z+low),(*hub,z+high),r,r,24)
    flagstaff(plinth,relief,hub,z+.043)
    bronze_ensemble(bronze,relief,hub,z+.043)
    rng = Random(590)
    for i in range(6):
        for j in range(4):
            a = i*tau/6+j*.154
            p = shift(hub,direction(a),rng.uniform(3.45,4.13))
            h = level(p)+rng.uniform(.155,.198)
            crown(shrubs if j%2 == 0 else flowers,p,h,.69,.39,a,("Amador hedge","Olive","Moss"),6)
            for k in range(4):
                q = shift(p,direction(k*1.62),.41)
                taper(flowers,"Petal" if i%2 else "Ochre",(*q,h+.215),(*q,h+.32),.069,.106,4)
    print("ROTUNDA",hub,"inner rim",RIM,"asphalt joints",len(joints),"max delta",round(max(joints),5))


# Stations in metres along the retained bay axis (north to south).
# End the formal run before the beach switchback and before the bend.
BAY_START, BAY_END = 204, 352


def bay_walk(e, road, axis, reserve, part):
    """One concrete shoulder each side of the retained cycle and red strips."""
    slab = part(3, "Bay | Raised walk to the commercial crossing")
    fascia = part(3, "Near Bay | End returns and paving joints")
    land = path_band(axis,-11,-1,BAY_START,BAY_END)
    water = path_band(axis,2.33,5.23,BAY_START,BAY_END)
    outline = land.union(water).difference(reserve)
    assert len(list(pieces(outline, "Polygon"))) == 2

    def grade(p):
        # At the curb take the road height plus a reveal. Return to the
        # retained cycleway lift before its landward edge.
        d = Point(p).distance(road.shape)
        return e.ground(p)+PATH_LIFT+.215*max(0,1-d/3.8)

    walk = Surface(slab, [(outline,"Paseo concrete")], grade, spacing=2.5)
    for s in range(BAY_START+4, BAY_END, 4):
        p, n = axis.at(s), jnormal(axis,s)
        walk.paint(fascia,"Paseo seams",rectangle(shift(p,n,-11),shift(p,n,5.23),.027),.007)
    ends = [LineString([shift(axis.at(s),jnormal(axis,s),off) for off in (-11,5.23)])
            for s in (BAY_START,BAY_END)]
    outside = LineString([shift(axis.at(s),jnormal(axis,s),5.23) for s in (BAY_START,BAY_END)])
    for edge in pieces(walk.shape.boundary.intersection(union_all([*ends,outside]).buffer(.001)), "LineString"):
        for a,b in zip(edge.coords,list(edge.coords)[1:]):
            if dist(a,b) < .02:
                continue
            seq = ((*a,e.ground(a)+.047),(*b,e.ground(b)+.047),(*b,walk.at(b)),(*a,walk.at(a)))
            if walk.shape.covers(Point(shift(blend(a,b,.5),left(unit(a,b)),.01))):
                fascia.face("Curb",*seq)
            else:
                fascia.face("Curb",*reversed(seq))
    for offset in (-1,2.33):
        edge = [shift(axis.at(s),jnormal(axis,s),offset) for s in range(BAY_START,BAY_END+1)]
        assert walk.shape.buffer(.001).covers(LineString(edge))
        error = max(abs(walk.at(p)-e.ground(p)-PATH_LIFT) for p in edge)
        print("BAY JOIN", offset, "grade delta", round(error,4))
        assert error < .01
    # Test the clear land-side route alongside the lamp plinths and
    # the raised pavement against the actual carriageway triangulation.
    route = []
    reveals = []
    for s in range(BAY_START+1,BAY_END):
        p,n = axis.at(s),jnormal(axis,s)
        route.append(shift(p,n,-3.29))
        cross = LineString([shift(p,n,-1),shift(p,n,-11)])
        q = cross.intersection(road.shape).coords[0]
        assert walk.shape.distance(Point(q)) < .001
        reveals.append(walk.at(q)-road.at(q))
    assert walk.shape.buffer(.001).covers(LineString(route).buffer(.94))
    assert min(reveals) > .07 and max(reveals) < .12
    print("BAY CURB",round(min(reveals),4),round(max(reveals),4))
    return walk


def balustrade(axis, walk, part):
    """Grade-following foot and handrails between capped white piers."""
    frame = part(6, "Mid Bay | White rail, piers and bare flagpoles")
    trim = part(6, "Near Bay | Turned balusters and collars")
    white = "Baluster"
    def at(s):
        q = shift(axis.at(s), jnormal(axis,s),4.87)
        assert walk.shape.covers(Point(q).buffer(.30))
        return q, walk.at(q)

    for i in range(15):
        s = 208+10*i
        p,z = at(s)
        u = axis.tangent(s)
        bar(frame,white,shift(p,u,-.24),shift(p,u,.24),.48,z-.085,z+1.20)
        bar(trim,"Curb",shift(p,u,-.29),shift(p,u,.29),.58,z+1.19,z+1.30)
        bar(trim,white,shift(p,u,-.27),shift(p,u,.27),.54,z,z+.22)
        taper(frame,"Pole",(*p,z+1.2),(*p,z+8.96),.069,.036,6)
        taper(trim,"Pole",(*p,z+1.29),(*p,z+1.43),.118,.083,6)
        if i == 14:
            break
        for start in (s,s+5):
            a,za = at(start)
            b,zb = at(start+5)
            for width,lo,hi in ((.265,-.09,.16),(.21,.946,1.063)):
                rows = [[(*shift(q,left(u),d*width),h+z0) for d,h in
                         ((-.5,lo),(.5,lo),(.5,hi),(-.5,hi))]
                        for q,z0 in ((a,za),(b,zb))]
                for k in range(4):
                    frame.face(white,rows[0][k-1],rows[0][k],rows[1][k],rows[1][k-1])
            for j in range(10):
                f = (.44+.469*j)/5
                if start != s:
                    f = 1-f
                q = blend(a,b,f)
                h = za+(zb-za)*f
                rings = [[(*v,h+rise) for v in disk(q,r,4,.68)] for rise,r in
                         ((.15,.124),(.36,.156),(.70,.063),(.953,.131))]
                for lower,upper in zip(rings,rings[1:]):
                    for k in range(4):
                        trim.face(white,lower[k-1],lower[k],upper[k],upper[k-1])


def bay_lantern(pole, glass, trim, p, z):
    """One upright, flared lantern on a stepped iron foot."""
    def stem(target, low, high, r, s):
        taper(target,IRON,(*p,z+low),(*p,z+high),r,s,6)

    stem(pole,-.06,3.46,.066,.039)
    stem(trim,0,.09,.17,.15)
    stem(trim,.09,.46,.125,.077)
    stem(trim,.46,.51,.09,.065)
    stem(pole,3.42,3.55,.055,.114)
    lower = [(*q,z+3.55) for q in disk(p,.098,6)]
    upper = [(*q,z+3.97) for q in disk(p,.172,6)]
    for i in range(6):
        glass.face("Amador lamp glass",lower[i-1],lower[i],upper[i],upper[i-1])
        tube(trim,IRON,lower[i],upper[i],.011,4)
    pole.face(IRON,*reversed([(*q,z+3.97) for q in disk(p,.201,6)]))
    stem(pole,3.97,4.01,.201,.201)
    stem(pole,4.01,4.145,.201,.03)
    stem(trim,4.14,4.24,.035,.009)


def bay_furniture(e, axis, walk, part, pole, glass, trim, trunks, leaves, flowers):
    balustrade(axis,walk,part)
    pots = part(7, "Mid Bay | Round white planters")
    coping = part(7, "Near Bay | Terracotta coping and planted crowns")
    # Keep all bases out of the red inlay and the through lane. Offset
    # lamps to the land side, leaving the wider walk free to their west.
    for s in range(214,350,24):
        n = jnormal(axis,s)
        q = shift(axis.at(s),n,-1.78)
        assert walk.shape.covers(Point(q).buffer(.39))
        z = walk.at(q)
        bar(trim,"Baluster",shift(q,n,-.24),shift(q,n,.24),.48,z-.07,z+.065)
        bay_lantern(pole,glass,trim,q,z+.063)
    soil = SimpleNamespace(ground=lambda q: walk.at(q)+.45)
    for i,s in enumerate((222,251,284,309,339)):
        p = shift(axis.at(s),jnormal(axis,s),3.53)
        assert walk.shape.covers(Point(p).buffer(1.08))
        z = walk.at(p)
        taper(pots,"Baluster",(*p,z-.104),(*p,z+.43),1.02,1.06,16)
        taper(coping,"Tile",(*p,z+.426),(*p,z+.49),1.082,1.082,16)
        taper(coping,"Bark",(*p,z+.488),(*p,z+.501),.96,.96,14)
        palm(soil,trunks,leaves,p,i*1.65,4.45+.38*(i%3),1.67)
        for j,q in enumerate(disk(p,.583,6)):
            crown(coping,q,z+.625,.444,.43,j,("Moss","Amador hedge","Olive"))
            for k in range(3):
                r = shift(q,direction(2*k),.21)
                taper(flowers,"Hibiscus",(*r,z+.86),(*r,z+1.016),.042,.077,4)
    # Intermittent flowering masses behind the rail. Leave the low
    # reach open where the adjusted surface runs down to water level.
    hedge_line = part(7, "Near Bay | Flowering banks outside the parapet")
    rng = Random(261)
    for start, count in ((210,9),(293,8),(311,10),(333,12)):
        for j in range(count):
            s = start+1.11*j
            p = shift(axis.at(s),jnormal(axis,s),5.93)
            assert e.ground(p) > .30
            h = e.ground(p)+rng.uniform(.73,1.02)
            taper(hedge_line,"Amador hedge",(*p,e.ground(p)-.03),(*p,h),.48,.69,6)
            crown(hedge_line,p,h,.78,.83,j,("Leaf","Moss","Amador hedge"),6)
            for k in range(3):
                q = shift(p,direction(j+2*k),.481)
                taper(hedge_line,"Rose tip" if j%3 else "Petal",
                      (*q,h+.38),(*q,h+.559),.068,.115,4)


def frontage(e, part, occupied, buildings, spurs, trunks, leaves, branches, placed):
    """Estimated groves on the actual free pockets, in local east/north metres."""
    beds = part(7, "Near Shop | Curved retaining beds beside entries")
    plant = part(7, "Near Shop | Shrubs and broken crown margins")
    outlines = []
    rng = Random(648)
    # Keep the drive and the separate stair approach open on both sides.
    # The long axes run back into the planting, away from the footway.
    for p,angle,length,width in (
            ((13,-6),.48,4.78,2.37), ((13.5,5),-.32,4.61,2.56),
            ((16.84,16.92),.50,2.75,2.02), ((19.6,53.65),1.36,5.9,2.05)):
        def loop(scale):
            return [shift(shift(p,direction(angle),length*x),left(direction(angle)),width*y)
                    for x,y in disk((0,0),scale,20)]
        outline = Polygon(loop(1))
        outlines.append(outline)
        assert outline.disjoint(occupied), (p,outline.intersection(occupied))
        rows = [[(*q,e.ground(q)+lift) for q in loop(scale)]
                for scale,lift in ((1,-.015),(1,.325),(.935,.36))]
        for i in range(20):
            for (a,b),material in zip(zip(rows,rows[1:]),("Plaster","Shell")):
                beds.face(material,a[i-1],a[i],b[i],b[i-1])
            beds.face("Paseo shade",rows[-1][i-1],rows[-1][i],(*p,e.ground(p)+.47))
        for i,q in enumerate(loop(.69)):
            if i%2:
                crown(plant,q,e.ground(q)+.49,rng.uniform(.45,.68),rng.uniform(.32,.59),
                      i,("Moss","Leaf","Olive"))
    # Palms face away from the eaves. Broadleaf clusters frame the two
    # sides of the motor court and back the low frontage at Moses.
    palms = [
        ((15,-8), .12,8.53,2.58), ((16,-3),.93,9.18,2.76),
        ((16,5),.41,7.21,2.53), ((20.44,31),.06,8.45,2.43),
        ((20,48),1.39,8.63,2.73), ((16,-40),-.29,7.36,2.6),
        ((41,110),1.7,8.72,2.84), ((36.3,57),.72,8.32,3),
        ((32,5),2.38,8.93,3.21), ((31,-12),1.12,8.10,3.04),
        ((36,-64),.42,7.45,2.47),
        ((15.1,-32),-1.15,8.97,2.85), ((10,-31.4),-1.89,7.26,2.35),
        ((12,-10),1.24,8.61,2.54)]
    stands = [
        ((11,-34),8.45,3.77), ((12,-6),9.02,4.14),
        ((13,5),8.29,3.68), ((17,17),9.55,4.87),
        ((18,54),9.65,4.34), ((11,56),8.64,3.93),
        ((34,33),9.88,4.12), ((40,101),9.76,4.26),
        ((30,-33),9.29,3.69), ((22,-89),8.21,3.79),
        ((20,-101),9.31,4.72), ((21,-113),9.16,4.88),
        ((14.9,-35.4),9.43,4.74), ((9,-5),7.19,4.78),
        ((15,0),9.74,5.33), ((16,6.8),8.36,5.18),
        ((19,19),7.35,4.93), ((14.9,54.2),7.26,3.86), ((6,56),9.07,3.74)]
    for p, *_ in palms+stands:
        assert Point(p).distance(occupied) > .46, p
        assert all(dist(p,q) > r+.55 for q,r in placed), p
        assert all(LineString([a,b]).distance(Point(p)) > 3.7 for a,b,*_ in spurs), p
        placed.append((p,.5))
    for p,angle,height,r in palms:
        tip = shift(p,direction(angle),.85)
        assert Point(tip).distance(buildings) > r+1.55, p
        palm(e,trunks,leaves,p,angle,height,r)
    for p,height,r in stands:
        # Covers the trunk lean and every crown extremity, even on the
        # side nearest the overhanging roofs.
        assert Point(p).distance(buildings) > 1.55+.4+1.24*r, p
        broadleaf(e,trunks,leaves,branches,p,height,r,rng)
        for i in range(4):
            a = i*tau/4+rng.uniform(-.49,.49)
            q = shift(p,direction(a),r*.835)
            z = e.ground(p)+height*rng.uniform(.64,.81)
            tube(branches,"Bark",(*p,e.ground(p)+height*.43),(*q,z),.082,4)
            crown(plant,q,z,.38*r,rng.uniform(1.2,2.1),a,
                  ("Paseo shade","Mango","Fern") if i%2 else ("Leaf","Moss","Olive"))
    # Break up the long bare banks with low, overlapping drifts. Keep
    # the full spread off the paths, motor court and raised bed walls.
    reserved = occupied.union(union_all(outlines))
    for start,end in (((8,-32),(16,-34)), ((7,-8),(9,1)),
                      ((12,-10),(16,-9)), ((11,1),(16,1.5)),
                      ((5,54),(15,55)), ((16,50),(19,47))):
        for i in range(10):
            p = blend(start,end,i/9)
            q = shift(p,direction(rng.random()*tau),rng.uniform(.1,.82))
            r,h = rng.uniform(.53,1.05),rng.uniform(.42,.98)
            if Point(q).distance(reserved) < r+.18 or any(dist(q,o)<r+.17 for o,_ in placed):
                continue
            crown(plant,q,e.ground(q)+.31*h,r,h,rng.random()*tau,
                  ("Shade","Paseo shade","Fern") if i%3 else ("Moss","Leaf","Olive"),6)
    print("SHOP AND APPROACH",len(stands),"broadleaf",len(palms),"palms, clear of roofs and entries")


def model(e):
    assert {f"w{k}" for k in e.area["suppress"]} == set((*MAIN, *ROUND, *LINK, *DRIVE, *FOOT))
    assert e.area["steps"] == [1489185090]
    scene = e.kit.bpy.context.scene
    e.kit.CREDIT += " Original geometry © Open PTY contributors, CC BY 4.0."
    scene["Credit"] = e.kit.CREDIT
    scene["Scope"] = "Amador #1238, quick pending combined street and overhead review"
    scene["Survey limitations"] = ("Kerbs, widths, bench placements, vegetation and beach risers are estimates. "
                                   "Street grades follow the pinned surface with modeled lifts. "
                                   "The flag and bronze group are original interpretations. "
                                   "The baluster run, pole spacing and planter locations are estimated. "
                                   "Pencas lower route is illustrative. Actual step-free access is unverified.")
    scene["Primary view"] = "Local E 39.0, N 89.0, eye +1.65 m, looking WSW at restaurant entry"
    parts = []

    def part(group, label):
        item = Part(group, label)
        parts.append(item)
        return item

    street = part(1, "Paseo concrete carriageways and asphalt circle")
    drive = part(2, "Transversal F, service drives and parking mouth")
    foot = part(3, "Continuous walks, crossings and tenant landings")
    sea = part(3, "Mid Red promenade edge")
    beach = part(4, "Playa footway w1489185091")
    step = part(4, "Playa stair w1489185090")
    rails = part(4, "Mid Playa stair handrails")
    curbs = part(5, "Mid Yellow kerbs and island caps")
    faces = part(5, "Near Kerb faces and returns")
    paint = part(5, "Mid Approach arrows, stop bars and zebras")
    dashes = part(5, "Near Lane dividers")
    joints = part(5, "Near Concrete expansion joints")
    pads = part(5, "Near Crossing pavers and tactile landings")
    stops = part(6, "Mid MiBus poles, benches and litter bins")
    seating = part(6, "Near Waterfront seats")
    pole = part(6, "Mid Paseo lanterns and twin approach lights")
    glass = part(6, "Mid Lantern glazing")
    trim = part(6, "Near Lantern brackets and frames")
    green = part(7, "Mid Islands and frontage grass")
    divider = part(7, "Planted boulevard median")
    trunks = part(7, "Mid Paseo palm and shade tree trunks")
    crowns = part(7, "Mid Palms and shade tree canopy")
    branches = part(7, "Near Shade tree branches")
    hedges = part(7, "Mid Flower hedge structure")
    flowers = part(7, "Near Hedge blossoms")
    rocks = part(7, "Near Shore verge rocks")

    entries, court = shop_edges(e)
    road, service, axes, circle, outside, peron, retained_drive, island, grass_tip = roadwork(e, street, drive, court)
    rotunda(e, road, island, part, grass_tip)
    west, east = axes
    deck = road.shape.union(service.shape)
    fallback = lambda p: e.ground(p)+PATH_LIFT
    garden = Polygon(e.way("w687411132")).buffer(0)
    buildings = union_all([Polygon(e.way(k)).buffer(0) for k, row in e.features.items()
                           if "building" in row["tags"]])
    aprons = union_all([local_polygon(f, bounds) for f, *_rest, bounds in entries])
    parking = Polygon(e.way("w1273211948")).buffer(0)
    peron_shape = peron.buffer(4.1, cap_style="flat")
    # Retained cycleways and paths own their current surfaces. Only reserve
    # their local reach, especially at their mapped crossing nodes.
    def retained_path(key, width):
        s = Spine(e.way(key))
        ranges = LineString(s.p).intersection(box(-177, -270, 151, 338))
        return union_all([line_buffer(list(line.coords), width, "round")
                          for line in pieces(ranges, "LineString")])

    actual_bay = Spine(e.way("w495813261"))
    promenade = retained_path("w495813261", 2)
    outerwalk = retained_path("w1489185078", 1.85)
    bikewest = union_all([retained_path(k, 2) for k in
                          ("w487992105", "w1053826532", "w1039351407")])
    offsite = outside.union(peron_shape).union(retained_drive)
    path_reserve = union_all((promenade, outerwalk, bikewest))
    hard_reserve = union_all((deck, offsite, buildings, aprons, path_reserve))
    # Shopfront walk flares behind the kerb where terrain and buildings
    # leave room. Three short spurs meet the existing native paving edges.
    business_strip = path_band(west, -7.28, -2.55, start=1.5, end=west.project((26,-92)))
    spurs = []
    for f, entry, toe, width, lift, _ in entries:
        a, toe = f.world(entry), f.world(toe)
        s = west.project(a)
        b = shift(west.at(s), jnormal(west, s), SHOP_SIDE[f.key])
        u = unit(a, b)
        assert not deck.buffer(-.02).covers(Point(a)), (f.key, a)
        # The shop ends follow the apron, especially the diagonal Pencas
        # landing. A square cut across the spur misses half its stair.
        spur = Polygon([shift(a,f.u,-width/2),shift(b,left(u),-width/2),
                        shift(b,left(u),width/2),shift(a,f.u,width/2)])
        spurs.append((a, b, u, spur, lift, f.key))
        print("SHOP JOIN", f.key, "apron E N Z", *(round(v, 3) for v in (*a, e.ground(a)+lift)),
              "stair toe Z", round(e.ground(toe)+(.038-.061 if f.key == PENCAS else 0)+lift, 3),
              "run", round(dist(a, b), 2))

    # Side lane to the parking buildings and narrow local access alongside
    # Transversal F. Its drives remain continuous through the pedestrian band.
    access = Spine(e.way(DRIVE[1]))
    lotwalk = union_all((path_band(access, -6.12, -3.18, spacing=4),
                         path_band(access, 3.18, 5.42, spacing=4)))
    westwalk = union_all((business_strip, lotwalk, *(row[3] for row in spurs))).difference(hard_reserve)

    def walk_grade(p):
        q = Point(p)
        street_edge = q.distance(deck)
        base = .51-.08*min(1, street_edge/2.6)
        # The restaurant forecourt lies below the road crown. Keep its
        # sidewalk low along the frontage and feather to grade away from it.
        low_front = max(0, 1-max(0, abs(p[1]-84.48)-22)/15)
        if p[0] > 19:
            base = base+(.091-base)*low_front
        for (front,*_), (a, b, u, spur, lift, key) in zip(entries,spurs):
            influence = max(0, 1-q.distance(spur)/1.35)
            if influence:
                # Measure the blend normal to the landing for one common
                # lift across the entire joint, including the two corners.
                v = front.v
                along = (p[0]-a[0])*v[0]+(p[1]-a[1])*v[1]
                run = (b[0]-a[0])*v[0]+(b[1]-a[1])*v[1]
                f = min(1, max(0, along/run))
                target = .16 if key == MOSES else base
                base += (lift+(target-lift)*f-base)*influence
        return e.ground(p)+base

    walk_polygons = list(pieces(westwalk, "Polygon"))
    for (front,_,_,width,_,_), (a,b,u,_,_,_) in zip(entries,spurs):
        for offset in (-width/2,0,width/2):
            q = shift(a,front.u,offset)
            section = LineString([shift(q,u,-.2), shift(q,u,dist(a,b)+1.8)])
            walk_polygons = [piece for poly in walk_polygons for piece in split(poly,section).geoms]
        if front.key == PENCAS:
            # Break the long skinny grade triangles across the branch mouth.
            p = shift(a,u,4.5)
            section = LineString([shift(p,left(u),s) for s in (-2,2)])
            walk_polygons = [piece for poly in walk_polygons for piece in split(poly,section).geoms]
    west_surface = Surface(foot, [(q, PAVING) for q in walk_polygons], walk_grade)
    for (f,_,_,width,_,_), (a,b,_,_,lift,_) in zip(entries,spurs):
        joint = [shift(a,f.u,width*i/20) for i in range(-10,11)]
        assert west_surface.shape.buffer(.001).covers(LineString(joint)), f.key
        delta = max(abs(west_surface.at(q)-e.ground(q)-lift) for q in joint)
        assert abs(delta) < .015, (f.key, delta)
        route = LineString([a, b])
        gap = route.difference(west_surface.shape.buffer(.005)).length
        assert gap < .005, (f.key, gap)
        print("SHOP HEIGHT DELTA", f.key, round(delta, 5), "route gaps", round(gap, 4))
    lower_approach(part,entries[1][0],spurs[1][3],west_surface,court)

    # Close the exposed slab edge wherever the service drive stands above
    # grade. Leave the common pavement seams and pedestrian entries open.
    drive_openings = road.shape.union(west_surface.shape).union(court).union(offsite).buffer(.07)
    drive_edge = service.shape.boundary.difference(drive_openings)
    for line in pieces(drive_edge, "LineString"):
        for a, b in zip(line.coords, list(line.coords)[1:]):
            if dist(a, b) < .015:
                continue
            za, zb = service.at(a), service.at(b)
            low_a, low_b = min(za-.02,e.ground(a)-.02), min(zb-.02,e.ground(b)-.02)
            wall = ((*a,low_a),(*b,low_b),(*b,zb),(*a,za))
            mid = blend(a,b,.5)
            if service.shape.covers(Point(shift(mid,left(unit(a,b)),.02))):
                faces.face("Paseo drive", *wall)
            else:
                faces.face("Paseo drive", *reversed(wall))

    crossing_specs = [
        ([shift(*perpendicular(west, (48,261.9)), -6.2),
          e.node("n13650167357"), e.node("n8044542053")], 2.85, "Paseo brick"),
        ([shift(*perpendicular(west, (42,190.7)), -6.75),
          e.node("n13650167383"), e.node("n13650167382")], 2.75, PAVING),
        (e.way(FOOT[0]), 3.0, PAVING),
    ]
    crossing_surfaces = []
    cross_kerb_cuts = []
    for i, (points, width, material) in enumerate(crossing_specs):
        axis = Spine(points)
        shape = path_band(axis, -width/2, width/2, spacing=3)
        cross_kerb_cuts.append(shape.buffer(.22))
        gaps = shape.difference(union_all((deck, path_reserve, west_surface.shape, offsite)))
        def ramp_grade(p):
            q = Point(p)
            road_d = q.distance(deck)
            shop_d = q.distance(west_surface.shape)
            if road_d < .004:
                return road.at(p)
            if shop_d < .004:
                return west_surface.at(p)
            return fallback(p)+.12*max(0, 1-road_d/1.55)
        ramps = Surface(foot, [(gaps, material)], ramp_grade, spacing=3)
        crossing_surfaces.append(ramps.shape)
        for way in (west, east):
            s = way.project(points[len(points)//2])
            p = way.at(s)
            c = axis.at(axis.project(p))
            # Orient from the surveyed cross-axis, including the offset
            # halves where the divided carriageways do not align exactly.
            zebra(road, paint, c, axis.tangent(axis.project(c)))
        ramp_shape = gaps.difference(deck.buffer(.21)).intersection(deck.buffer(1.08))
        ramps.paint(pads, BLUE if i == 0 else "Ochre", ramp_shape)
        if i == 0:
            # Brick crossing table on the carriageway, beneath the white bars.
            road.paint(pads, material, shape, .006)
        gap = LineString(points).difference(union_all((deck, ramps.shape, offsite, path_reserve,
                                                       west_surface.shape)).buffer(.012)).length
        assert gap < .02, (i, gap)

    garden_points = e.way(FOOT[1])
    garden_cycle = retained_path("w1039351407", 2)
    garden_walk = ribbon(garden_points, 2.04).difference(buildings.union(garden_cycle))

    def garden_grade(p):
        rise = max(0, 1-Point(p).distance(garden_cycle)/4)
        return e.ground(p)+.122+(PATH_LIFT-.122)*rise

    garden_surface = Surface(foot, [(garden_walk, PAVING)], garden_grade, spacing=3)
    end = garden_points[-1]
    assert min(dist(end, p) for p in e.way("w487831633")) < .001
    assert LineString(garden_points).difference(garden_surface.shape.union(garden_cycle).buffer(.002)).length < .01
    difference = garden_surface.at(end)-e.ground(end)-.122
    assert abs(difference) < .001
    print("GARDEN JOIN w487831633", round(garden_surface.at(end), 3), "delta", round(difference, 5))
    beach_shape = beach_access(e, beach, step, rails, promenade)
    assert LineString(e.way(FOOT[2])).difference(beach_shape.union(promenade).buffer(.002)).length < .01
    crossing_reserve = union_all(crossing_surfaces)
    curbcuts = union_all((*cross_kerb_cuts, island.buffer(.02), offsite.buffer(.21), service.shape.buffer(.23),
                         peron_shape.buffer(.45)))
    # Soft ends at the parallel street's retained connections and forecourts.
    curbcuts = curbcuts.union(box(35, 261.6, 65, 267))
    actual_bay_start = actual_bay.project((79,322))
    actual_bay_end = actual_bay.project((53,-84.9))
    shore_axis = Spine([actual_bay.at(s) for s in actual_bay.between(actual_bay_start, actual_bay_end, 6)])
    beach_plan = Polygon(e.way("w1489185089")).buffer(0)
    red = path_band(shore_axis, 1., 2.33).difference(
        union_all((hard_reserve, beach_plan, beach_shape, crossing_reserve)))
    draw(sea, RED, red, fallback, spacing=2.5)
    bay = bay_walk(e,road,shore_axis,union_all((hard_reserve,beach_plan,beach_shape,crossing_reserve,red)),part)
    assert bay.shape.distance(beach_shape) > 3
    assert bay.shape.intersection(path_reserve.union(red)).area < .0001
    bay_furniture(e,shore_axis,bay,part,pole,glass,trim,trunks,crowns,flowers)

    def curb_floor(p):
        if bay.shape.distance(Point(p)) < .02:
            return bay.at(p)
        if west_surface.shape.distance(Point(p)) < .02:
            return west_surface.at(p)
        return e.ground(p)+.03

    def curb_grade(p):
        return curb_floor(p)+.025

    curbing(curbs, faces, road.shape, road, curb_grade, curb_floor, curbcuts)

    cuts = union_all(cross_kerb_cuts)
    for axis in (*axes, circle):
        is_round = axis is circle
        for s in range(2 if is_round else 7, int(axis.length)-3, 6 if is_round else 10):
            end = s+(2.4 if is_round else 3.2)
            a, b = axis.at(s), axis.at(end)
            if axis is west:
                a = shift(a, jnormal(axis, s), shop_front_pinch(a)/2)
                b = shift(b, jnormal(axis, end), shop_front_pinch(b)/2)
            shape = rectangle(a, b, .12)
            if not shape.intersects(cuts):
                road.paint(dashes, WHITE, shape)
        if is_round:
            continue
        for s in range(13, int(axis.length)-10, 16):
            p, n = axis.at(s), jnormal(axis, s)
            seam = rectangle(shift(p, n, -3.46), shift(p, n, 3.46), .026)
            if p[1] > -77 and not seam.intersects(cuts):
                road.paint(joints, "Paseo seams", seam, .008)
        # Lane-centre advance markings before the turn.
        for lateral in (-1.68, 1.68):
            s = axis.project((39, -68))+(-12 if axis is east else 8)
            c, u = axis.at(s), axis.tangent(s)
            n = left(u)
            p = shift(c, n, lateral)
            arrow = Polygon([shift(shift(p, u, x), n, y) for x, y in
                             ((-1.38,-.085),(.28,-.085),(.28,-.41),(1.06,0),
                              (.28,.41),(.28,.085),(-1.38,.085))])
            road.paint(paint, WHITE, arrow, .014)

    blocked = union_all((hard_reserve, west_surface.shape, crossing_reserve, red, island, bay.shape,
                         beach_shape, beach_plan, garden, garden_walk, parking, court))
    # Turf follows the street verge and the existing pinned terrain. Clip
    # median opening and leave the island to the rotunda.
    median = band(list(west.p), list(reversed(east.p))).buffer(0)
    lots = path_band(access, -14, 14, spacing=8)
    western = path_band(west, -12.8, -3.65, start=2.5, end=west.project((31,-95)), spacing=8)
    waterfront = path_band(shore_axis, -3.1, 6.0, spacing=8)
    # Widen only into the planted pockets behind the shop walk.
    banks = union_all([Point(p).buffer(r,quad_segs=5) for p,r in
                       (((13,-4),10),((14,5),8),((14,54),12),((13,-35),6),((20,-107),14))])
    turf = union_all((median, lots, western, waterfront, banks)).difference(blocked)
    def turf_grade(p):
        # Raised planting inside the concrete circle and divided avenue.
        inner = Point(p).distance(median)
        return e.ground(p)+.047+.43*max(0, 1-inner/.75)

    for patch in pieces(turf,"Polygon"):
        target = divider if median.covers(patch.representative_point()) else green
        draw(target, "Paseo lawn", patch, turf_grade, spacing=11)
    # The north approach has two twin lanterns beyond the zebra.
    for p in ((37.8,-97), (43.5,-96)):
        assert turf.covers(Point(p).buffer(.42))
        lantern(pole,glass,trim,p,turf_grade(p),(1,0))
    s = west.project(e.node("n8044561544"))-2.36
    p,n = west.at(s),jnormal(west,s)
    road.paint(paint,WHITE,rectangle(shift(p,n,-3.48),shift(p,n,3.48),.32),.016)

    # The northbound stop lies beyond the replaced street cap beside the
    # retained path. The westbound stop has an open boarding apron.
    furniture = []
    for key, q, axis, side in [
        ("n3578426449", e.node("n3578426449"), west, -1),
        ("n13042339091", e.node("n13042339091"), shore_axis, -1),
    ]:
        u = axis.tangent(axis.project(q))
        n = left(u)
        for delta in (0, 1.2, -.8, 2.4, 3.2):
            p = shift(q, n, side*delta)
            pad = rectangle(shift(p,u,-2.25), shift(p,u,2.05), .84)
            if not pad.intersects(blocked.buffer(.08)):
                break
        else:
            raise ValueError(f"No clear stop furniture site {key}")
        landing = rectangle(shift(p,u,-2.7), shift(p,u,2.7), 1.48).difference(blocked)
        draw(foot, PAVING, landing, fallback)
        nearest = axis.at(axis.project(p))
        boarding = rectangle(p, nearest, 2.75).difference(blocked.union(landing))
        draw(foot, PAVING, boarding,
             lambda q: e.ground(q)+.35+.12*max(0, 1-Point(q).distance(deck)/1.5))
        bus_stop(e, stops, p, u, fallback(p), key)
        furniture.append(landing.union(boarding))
    occupied = blocked.union(union_all(furniture))
    rng = Random(1238)
    placed = []

    def available(p, radius):
        if e.ground(p) < .31:
            return False
        area = Point(p).buffer(radius, quad_segs=5)
        if turf.buffer(.2).covers(area) and not occupied.intersects(area) and all(
                dist(p, q) > radius+r for q, r in placed):
            placed.append((p, radius))
            return True
        return False

    for i, s in enumerate(range(11, int(shore_axis.length)-7, 19)):
        p, n = shore_axis.at(s), jnormal(shore_axis, s)
        for offset in (3.38, 4.28, -2.44):
            q = shift(p, n, offset)
            if available(q, .43):
                palm(e, trunks, crowns, q, rng.random()*tau, rng.uniform(5.2, 8.35), rng.uniform(2.0, 3.15))
                break
        if i % 2 == 0:
            p, n = shore_axis.at(s+4.5), jnormal(shore_axis, s+4.5)
            for off in (-2.35, 3.26):
                q = shift(p, n, off)
                if available(q, .31):
                    if s+4.5 < BAY_END+12:
                        bay_lantern(pole, glass, trim, q, e.ground(q))
                    else:
                        lantern(pole, glass, trim, q, e.ground(q), n)
                    break
    frontage(e,part,occupied,buildings,spurs,trunks,crowns,branches,placed)
    for i, s in enumerate(range(15, int(west.project((35,130))), 16)):
        p, n = west.at(s), jnormal(west, s)
        for offset in (-8.08, -10.8, 5.05):
            q = shift(p, n, offset)
            if any(dist(q, a) < 9.0 for a, *_ in spurs):
                continue
            is_palm = i % 3 == 0 or offset > 0
            clearance = 1.0 if is_palm else 3.4
            if buildings.distance(Point(q)) > clearance and available(q, .50):
                if is_palm:
                    palm(e, trunks, crowns, q, rng.random()*tau, rng.uniform(5.6, 8.7), 2.75)
                else:
                    broadleaf(e, trunks, crowns, branches, q, rng.uniform(5.1, 7.6), rng.uniform(2.1, 3.1), rng)
                break

    for s in range(9, int(shore_axis.length)-10, 12):
        p, q = (shift(shore_axis.at(d), jnormal(shore_axis, d), -2.41) for d in (s, s+6.2))
        footprint = rectangle(p, q, .65)
        if turf.buffer(.08).covers(footprint) and not occupied.intersects(footprint) and all(
                footprint.distance(Point(o)) > r for o, r in placed):
            hedge(e, hedges, flowers, p, q, .62, rng)
    for s in range(13, int(shore_axis.length)-8, 31):
        p = shift(shore_axis.at(s), jnormal(shore_axis, s), 3.30)
        if available(p, .91):
            seat(seating, p, shore_axis.tangent(s), e.ground(p)+.05)
    # A few irregular stones land in the dry promenade verge only, using
    # the rocky-edge observation. The mapped strand stays sand.
    for s in range(18, int(shore_axis.length)-5, 9):
        p = shift(shore_axis.at(s), jnormal(shore_axis, s), 4.85)
        if available(p, .53):
            z = e.ground(p)
            rng_phase = rng.random()*tau
            crown(rocks, p, z+.04, rng.uniform(.28,.48), rng.uniform(.20,.40),
                  rng_phase, ("Break", "Stone", "Block"))

    eye = (39., 89.)
    world = (e.area["base"][0]+eye[0], e.area["base"][1]-eye[1])
    aim = entries[0][0].world(entries[0][1])
    viewer_ground = min(e.ground(p) for part in (street, drive, foot, sea, beach, green, divider)
                        for p in {v[:2] for v in part.points})
    print("TERRAIN MIN sampled under paving and turf", round(viewer_ground, 5))
    print("CAMERA", "E/S/H", *world, round(e.ground(eye)+1.65, 3), "aim local", aim)
    print("COVERAGE", *e.area["suppress"], "steps", *e.area["steps"])
    for item in parts:
        if item.faces:
            item.finish()


if __name__ == "__main__":
    build(NAME, PLAN, model, PAINT, GROUPS)
