# SPDX-License-Identifier: GPL-3.0-or-later
"""Avenida Amador, Biomuseo frontage (#1238).

Original geometry CC BY 4.0. Plan © OpenStreetMap contributors, ODbL 1.0.
Coordinates are east/north and the host ground is in metres EGM2008.
Photo observations inform estimated profiles and finishes.
"""
from bisect import bisect_right
from math import ceil, dist, sin, tau
from random import Random

from shapely import (
    LineString, Point, Polygon, box, constrained_delaunay_triangles,
    get_parts, union_all,
)
from shapely.geometry.polygon import orient
from shapely.strtree import STRtree

from cinta import Part, Spine, bar, blend, direction, disk, left, shift, taper, unit
from concordia import tube

PAINT = {
    "Amador asphalt": ("Concrete", "363a3e"),
    "Amador pavement": ("Concrete", "b7b4a8"),
    "Amador cycle red": ("Concrete", "a75747"),
    "Amador curb yellow": ("Paint", "e6af36"),
    "Amador road white": ("Paint", "f5f2e7"),
    "Amador ramp blue": ("Paint", "2466a0"),
    "Amador iron": ("Metal", "222829"),
    "Amador lamp glass": ("Glass", "bad0c7"),
    "Amador sign blue": ("Paint", "294862"),
    "Amador hedge": ("Paint", "3c6535"),
    "Riprap": ("Concrete", "787368"), "Stone shadow": ("Concrete", "625f56"),
    "Rose tip": ("Paint", "d9383b"), "Stone edge": ("Concrete", "969386"),
}

ROADS = ("w661286088", "w661286087")  # inland, bay
TRACKS = ("w1053826532", "w863562500")
CROSSING = "w863562497"
ROAD_LIFT = .47  # 0.32 + 10 m * 0.015, generic carriageway at the seams
PATH_LIFT = .35  # 0.32 + 2 m * 0.015, retained bay cycleway
CURB_HEIGHT = .14
ASPHALT = "Amador asphalt"
PAVING = "Amador pavement"
RED = "Amador cycle red"
YELLOW = "Amador curb yellow"
WHITE = "Amador road white"
BLUE = "Amador ramp blue"
IRON = "Amador iron"


def rectangle(a, b, width):
    n = left(unit(a, b))
    return Polygon([shift(a, n, -width/2), shift(b, n, -width/2),
                    shift(b, n, width/2), shift(a, n, width/2)])


def band(a, b):
    return Polygon([*a, *reversed(b)]).buffer(0)


def polygons(shape):
    return (p for p in get_parts(shape) if p.geom_type == "Polygon" and p.area > .003)


def lift_ring(part, color, polygon, height):
    ring = list(orient(polygon).exterior.coords)[:-1]
    part.face(color, *((*p, height(p)) for p in ring))


def top_patch(part, color, shape, height, step=8):
    """Short triangles on terrain, including across irregular verge polygons."""
    if shape.is_empty:
        return
    x0, y0, x1, y1 = shape.bounds
    for i in range(ceil((y1-y0)/step)):
        y = y0+i*step
        row = shape.intersection(box(x0-1, y, x1+1, y+step))
        for poly in polygons(row):
            for tri in constrained_delaunay_triangles(poly).geoms:
                if tri.area > .0002:
                    lift_ring(part, color, tri, height)


def jnormal(spine, s):
    """Miter at a mapped bend, unit normal along a straight."""
    a, b = spine.at(s-.001), spine.at(s+.001)
    u = unit(a, spine.at(s)) if s > .00001 else unit(a, b)
    v = unit(spine.at(s), b) if s < spine.length-.00001 else u
    n, m = left(u), left(v)
    scale = 1 / max(.65, 1+u[0]*v[0]+u[1]*v[1])
    return (scale*(n[0]+m[0]), scale*(n[1]+m[1]))


class Road:
    """Terrain-fitted ribbon with a shared surface for all paint."""
    def __init__(self, e, points, other):
        self.axis = Spine(points)
        self.stations = list(self.axis.between(0, self.axis.length, 6))
        axis_other = LineString(other)
        self.rows = []
        for s in self.stations:
            p = self.axis.at(s)
            taper_length = min(s, self.axis.length-s)
            half = 3.6 + 1.4*max(0, 1-taper_length/16)
            if taper_length > .001:
                half = min(half, (Point(p).distance(axis_other)-.65)/2)
            n = jnormal(self.axis, s)
            self.rows.append([(*q, e.ground(q)+ROAD_LIFT)
                              for q in (shift(p, n, -half), p, shift(p, n, half))])
        self.edges = [[p[k][:2] for p in self.rows] for k in (0, 2)]
        self.shape = band(*self.edges)
        self.triangles = []
        for a, b in zip(self.rows, self.rows[1:]):
            for k in range(2):
                self.triangles.extend(((a[k], b[k], b[k+1]), (a[k], b[k+1], a[k+1])))
        self.facets = [Polygon([p[:2] for p in tri]) for tri in self.triangles]
        self.index = STRtree(self.facets)

    def row(self, s):
        i = max(0, min(len(self.stations)-2, bisect_right(self.stations, s)-1))
        a, b = self.stations[i:i+2]
        return [blend(p, q, (s-a)/(b-a)) for p, q in zip(self.rows[i], self.rows[i+1])]

    def paint(self, part, color, shape):
        for i in self.index.query(shape, predicate="intersects"):
            a, b, c = self.triangles[i]
            ux, uy = b[0]-a[0], b[1]-a[1]
            vx, vy = c[0]-a[0], c[1]-a[1]
            determinant = ux*vy-uy*vx

            def height(p):
                x, y = p[0]-a[0], p[1]-a[1]
                u = (x*vy-y*vx)/determinant
                v = (ux*y-uy*x)/determinant
                return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])+.012

            for polygon in polygons(self.facets[i].intersection(shape)):
                # Drop almost-collinear intersection vertices before Blender
                # tessellates the clipped arrow and zebra paint.
                polygon = polygon.simplify(.0015)
                if polygon.area > .003:
                    for tri in constrained_delaunay_triangles(polygon).geoms:
                        if tri.area > .00015:
                            lift_ring(part, color, tri, height)

    def stripe(self, part, color, start, end, lane, width):
        if end-start < .16:
            return
        rows = []
        stations = [start, *[s for s in self.stations if start+.02 < s < end-.02], end]
        for s in stations:
            a, p, b = self.row(s)
            left_width, right_width = dist(a[:2], p[:2]), dist(p[:2], b[:2])
            center = lane*(left_width if lane < 0 else right_width)
            row = []
            for offset in (center-width/2, center+width/2):
                edge, half = (a, left_width) if offset < 0 else (b, right_width)
                q = blend(p, edge, abs(offset)/half)
                row.append((q[0], q[1], q[2]+.021))
            rows.append(row)
        for (a, b), (c, d) in zip(rows, rows[1:]):
            part.face(color, a, c, d, b)

    def lay(self, part):
        for tri in self.triangles:
            part.face(ASPHALT, *tri)

    def curb(self, e, part, faces, side, openings, boarding):
        edge = Spine(self.edges[0 if side < 0 else 1])
        pieces = LineString(edge.p).difference(openings)
        for line in get_parts(pieces):
            if line.geom_type != "LineString" or line.length < .34:
                continue
            a, b = sorted(edge.project(p) for p in (line.coords[0], line.coords[-1]))
            rows = []
            for s in edge.between(a, b, 12):
                p = edge.at(s)
                h = CURB_HEIGHT*min(1, s/4, (edge.length-s)/4)
                q = shift(p, jnormal(edge, s), side*.17)
                i = min(len(edge.d)-2, bisect_right(edge.d, s)-1)
                f = (s-edge.d[i])/(edge.d[i+1]-edge.d[i])
                k = 0 if side < 0 else 2
                z = blend(self.rows[i][k], self.rows[i+1][k], f)[2]
                rows.append(((*p, z-.055), (*p, z+h), (*q, z+h), (*q, e.ground(q)-.02)))
            for (p, a1, a2, g), (q, b1, b2, h) in zip(rows, rows[1:]):
                color = "Curb" if dist(blend(p[:2], q[:2], .5), boarding) < 6 else YELLOW
                for target, face in ((faces, (p, q, b1, a1)), (part, (a1, b1, b2, a2)),
                                     (faces, (a2, b2, h, g))):
                    target.face(color, *(face if side > 0 else face[::-1]))
            faces.face(YELLOW, *rows[0][::side])
            faces.face(YELLOW, *rows[-1][::-side])


def path_band(spine, a, b, start=0, end=None, spacing=6):
    sides = ([], [])
    for s in spine.between(start, spine.length if end is None else end, spacing):
        p, n = spine.at(s), jnormal(spine, s)
        sides[0].append(shift(p, n, a))
        sides[1].append(shift(p, n, b))
    return band(*sides)


def track(e, key, road):
    """Give the 2 m track room where digitised axes nearly touch asphalt."""
    center = Spine(e.way(key))
    samples = []
    for s in center.between(0, center.length, 5):
        p = center.at(s)
        d = road.axis.project(p)
        r = road.axis.at(d)
        v = unit(r, p)
        room = dist(r, road.row(d)[0][:2])+1.19
        fade = min(1, s/6, (center.length-s)/6)
        samples.append(shift(p, v, min(1.9, max(0, room-dist(r, p)))*fade))
    return Spine(samples)


def mark_road(road, marks, edge_lines, curb_cuts, crossing, bayward):
    crossing_s = road.axis.project(crossing)
    for s in range(4, int(road.axis.length), 11):
        if abs(s+1.6-crossing_s) > 4.4:
            road.stripe(marks, WHITE, s, min(s+3.2, road.axis.length), 0, .13)
    for side in (-.94, .94):
        edge = LineString(road.edges[int(side > 0)])
        spine = Spine(list(edge.coords))
        for run in get_parts(edge.difference(curb_cuts)):
            if run.geom_type != "LineString":
                continue
            a, b = sorted(spine.project(p) for p in (run.coords[0], run.coords[-1]))

            def axis_station(s):
                i = min(len(spine.d)-2, bisect_right(spine.d, s)-1)
                f = (s-spine.d[i])/(spine.d[i+1]-spine.d[i])
                u, v = road.stations[i:i+2]
                return u+(v-u)*f

            outer = (side > 0) == bayward
            road.stripe(edge_lines if outer else marks, WHITE if outer else YELLOW,
                        axis_station(a), axis_station(b), side, .12)

    s = crossing_s + (10 if bayward else -10)
    p = blend(road.row(s)[1][:2], road.row(s)[2][:2], .49)
    u = road.axis.tangent(s)
    if bayward:
        u = (-u[0], -u[1])
    n = left(u)
    arrow = [(-1.65, -.12), (.22, -.12), (.17, -.48), (1.5, .09),
             (.19, .54), (.22, .14), (-1.65, .14)]
    road.paint(marks, WHITE, Polygon([shift(shift(p, u, x), n, y) for x, y in arrow]))


def zebras(roads, marks, crossing, nodes):
    for road, p in zip(roads, nodes):
        u = crossing.tangent(crossing.project(p))
        for k in range(-6, 7):
            q, n = shift(p, u, k*.78), left(u)
            road.paint(marks, WHITE, rectangle(shift(q, n, -1.48),
                                               shift(q, n, 1.48), .41))


def lantern(metal, glass, trim, p, z, u):
    """Twin hipped lanterns with glass faces and corner rails."""
    n = left(u)
    taper(metal, IRON, (*p, z-.075), (*p, z+3.52), .065, .041, 5)
    taper(trim, IRON, (*p, z-.075), (*p, z+.39), .115, .095, 6)
    for side in (-1, 1):
        q = shift(p, u, side*.62)
        elbow = (*q, z+3.48)
        tube(metal, IRON, (*p, z+3.49), elbow, .029, 4)
        tube(trim, IRON, (*p, z+3.23), (*shift(p, u, side*.51), z+3.48), .017, 5)
        tube(metal, IRON, elbow, (*q, z+3.63), .040, 4)

        def square(r, h):
            return [(*shift(shift(q, u, x*r), n, y*r), h+z)
                    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

        bottom, top, eaves = square(.079, 3.63), square(.149, 3.95), square(.179, 3.972)
        for i in range(4):
            j = (i+1)%4
            glass.face("Amador lamp glass", bottom[i], bottom[j], top[j], top[i])
            tube(trim, IRON, bottom[i], top[i], .008, 4)
            metal.face(IRON, eaves[i], eaves[j], (*q, z+4.105))
        metal.face(IRON, *reversed(eaves))
        taper(trim, IRON, (*q, z+4.092), (*q, z+4.16), .026, .015, 4)


def stop(e, fixtures, key, road, bayward, occupied):
    p = e.node(key)
    d = road.axis.project(p)
    u = road.axis.tangent(d)
    n = left(u)
    sign = 1 if bayward else -1
    # Anchor to the OSM stop. Fit the bench and furniture outside both the
    # through route and the garden, retaining a clear boarding side.
    for along in (0, 1.5, -1.5, 3., -3., 5., -5.):
        for lateral in (0, .7, -.7, 1.4, -1.4, 2.2, -2.2, 3.):
            q = shift(shift(p, u, along), n, sign*lateral)
            if not occupied.intersects(rectangle(shift(q, u, -1.15), shift(q, u, 2.30), .62)):
                break
        else:
            continue
        break
    else:
        raise ValueError(f"No clear furniture position near {key}")

    def landing(p):
        return e.ground(p)+PATH_LIFT

    z = landing(q)
    for side in (-1, 1):
        b = shift(q, u, side*.72)
        g = landing(b)
        bar(fixtures, "Seat", shift(b, n, -.235), shift(b, n, .235), .13, g-.08, z+.46)
        taper(fixtures, IRON, (*shift(b, n, sign*.20), z+.32),
              (*shift(b, n, sign*.24), z+.90), .026, .021, 4)
    for lateral in (-.146, 0, .146):
        q1 = shift(q, n, lateral)
        bar(fixtures, "Timber", shift(q1, u, -.84), shift(q1, u, .84), .106, z+.46, z+.51)
    for h in (.64, .76, .88):
        q1 = shift(q, n, sign*.23)
        bar(fixtures, "Timber", shift(q1, u, -.84), shift(q1, u, .84), .045, z+h, z+h+.072)

    b = shift(q, u, 1.13)
    g = landing(b)
    taper(fixtures, IRON, (*b, g-.055), (*b, g+.70), .17, .20, 8)
    taper(fixtures, "Curb", (*b, g+.70), (*b, g+.79), .205, .19, 8)
    b = shift(q, u, 1.56)
    g = landing(b)
    taper(fixtures, IRON, (*b, g-.06), (*b, g+2.26), .035, .026, 6)
    bar(fixtures, "Amador sign blue", shift(b, u, -.135), shift(b, u, .135), .045, g+1.91, g+2.29)
    b = shift(q, u, 2.0)
    g = landing(b)
    bar(fixtures, IRON, shift(b, u, -.27), shift(b, u, .27), .075, g-.06, g+1.52)
    a, b = shift(b, u, -.22), shift(b, u, .22)
    a, b = shift(a, n, -sign*.041), shift(b, n, -sign*.041)
    face = ((*a, g+.43), (*b, g+.43), (*b, g+1.43), (*a, g+1.43))
    fixtures.face("Brick", *(face if sign > 0 else face[::-1]))
    return q


def palm(e, trunks, leaves, p, angle, height, spread):
    z = e.ground(p)
    u = direction(angle)
    knee, tip = shift(p, u, .29), shift(p, u, .85)
    rings = [[(*q, h) for q in disk(c, r, 6, angle)] for c, h, r in
             ((p, z-.10, .21), (knee, z+height*.55, .142), (tip, z+height, .116))]
    for a, b in zip(rings, rings[1:]):
        for i in range(6):
            trunks.face("Bark", a[i-1], a[i], b[i], b[i-1])
    for i in range(14):
        a = angle+tau*i/14+(i%3)*.09
        v, n = direction(a), left(direction(a))
        root = (*tip, z+height-.06)
        mid, end = (shift(tip, v, spread*f) for f in (.44, 1))
        arch = .58+.44*sin(i*1.7+angle)
        tip_end = (*end, root[2]-.54-.43*sin(i+angle))
        crest = (*mid, root[2]+arch)
        for sign in (-1, 1):
            edge = (*shift(mid, n, sign*spread*.164), crest[2]-.14)
            for face in ((root, crest, edge), (crest, tip_end, edge)):
                leaves.face("Frond" if sign > 0 else "Moss",
                            *(face if sign > 0 else face[::-1]))


def hedge(e, mass, flowers, a, b, width, rng):
    n = left(unit(a, b))
    z1, z2 = e.ground(a), e.ground(b)
    k,l=rng.uniform(.26,.399),rng.uniform(.27,.387)
    rows = []
    for p,z,extra in ((a,z1,k),(b,z2,l)):
        rows.append([(*shift(p,n,d*width), z+h+(extra if h>0 else 0)) for d,h in
                     ((-.44, -.01), (-.50, .29), (-.27, .49), (.24, .50), (.50, .30), (.42, -.01))])
    for x, y in zip(rows, rows[1:]):
        for i in range(5):
            mass.face("Amador hedge" if i % 3 else "Fern", x[i], y[i], y[i+1], x[i+1])
    mass.face("Amador hedge", *rows[0][::-1])
    mass.face("Amador hedge", *rows[-1])
    for i in range(13):
        t = (i+rng.uniform(.15,.81))/13
        p = shift(blend(a, b, t), n, rng.uniform(-.22,.22)*width)
        h = z1+k+(z2+l-z1-k)*t+.499
        ring = disk(p, rng.uniform(.056,.105), 4, rng.random()*tau)
        peak = (*p,h+rng.uniform(.063,.122))
        for j,q in enumerate(ring):
            flowers.face("Hibiscus" if (j+i)%3 else "Rose tip",
                         (*ring[j-1],h-.058),(*q,h-.056),peak)


def bay_front(e, spine, blocked, sea, hedge_mass, flowers, poles, lamps, trim, trunks, fronds):
    """Add frontage beside the retained w495813261 surface."""
    rng = Random(1238)
    bands=[]
    # The public path pinches toward the shoreline south of the garden.
    # Keep the red strip inside the wider bank and resume beyond the pinch.
    for ymin, ymax in ((-198, -155), (-82, 192)):
        a = spine.project((110 if ymax < 0 else -23, ymax))
        b = spine.project((136 if ymin < -100 else 100, ymin))
        red = path_band(spine, 1., 2.23, a, b).difference(blocked)
        bands.append(red)
        top_patch(sea, RED, red, lambda p: e.ground(p)+PATH_LIFT, step=14)
    coast=[p for p in e.way("w69546694") if -240<p[1]<212 and p[0]>-12]
    ground_strip=Polygon([*spine.p,*coast]).buffer(0)
    grass=ground_strip.difference(union_all([blocked,*bands]))
    top_patch(hedge_mass, "Meadow", grass, lambda p: e.ground(p)+.267, step=8)
    # Keep each trunk and the legs of every bench behind the outer seam,
    # even where the promenade narrows and the red lane starts again.
    forbidden=union_all([blocked,*bands])
    planting=grass.buffer(-.36,quad_segs=3)
    taken=[]
    light_bases = []
    for i, s in enumerate(range(18, int(spine.length)-12, 22)):
        s += rng.uniform(-2., 2.)
        p = spine.at(s)
        u = spine.tangent(s)
        n = left(u)
        for lateral in (3.77,3.19,2.74,2.07,1.48):
            q=shift(p,n,lateral)
            if not planting.contains(Point(q)):
                continue
            assert not forbidden.intersects(Point(q).buffer(.31))
            palm(e,trunks,fronds,q,rng.uniform(-.4,1.1),
                 rng.uniform(4.7,7.3),rng.uniform(2.2,3.22))
            taken.append(Point(q).buffer(.39))
            break
        if i % 2 == 0:
            at=spine.at(s+8)
            q=shift(at,left(spine.tangent(s+8)),-1.65)
            if not forbidden.intersects(Point(q).buffer(.27)):
                lantern(poles,lamps,trim,q,e.ground(q),n)
                light_bases.append(Point(q).buffer(.24))
    seats=0
    for s in range(12,int(spine.length)-4,16):
        if seats>=7:break
        p=spine.at(s)
        u=spine.tangent(s)
        n=left(u)
        q=shift(p,n,3.13)
        outline=rectangle(shift(q,u,-.91),shift(q,u,.91),.72)
        if not grass.contains(outline) or any(t.intersects(outline)for t in taken):
            continue
        z=e.ground(q)+.268
        for o in (-.70,.70):
            c=shift(q,u,o)
            bar(trim,IRON,shift(c,n,-.21),shift(c,n,.21),.09,z-.19,z+.43)
        for o in (-.186,-.066,.054,.174):
            c=shift(q,n,o)
            bar(trim,"Timber",shift(c,u,-.91),shift(c,u,.91),.103,z+.42,z+.49)
        for o in (-.72,.72):
            c=shift(shift(q,u,o),n,-.218)
            taper(trim,IRON,(*c,z+.32),(*c,z+.91),.033,.028,4)
        c=shift(q,n,-.222)
        for h in (.565,.697,.829):
            bar(trim,"Timber",shift(c,u,-.91),shift(c,u,.91),.055,z+h,z+h+.106)
        seats+=1
    assert seats>1 and len(taken)>4
    print("SEAFRONT",seats,"seats",len(taken),"clear palms")
    hedge_blocks = union_all((blocked, *light_bases))

    for s in range(8, int(spine.length)-7, 11):
        a, b = (shift(spine.at(d), jnormal(spine, d), -2.08) for d in (s, s+6.6))
        if not hedge_blocks.intersects(rectangle(a, b, .84)):
            hedge(e, hedge_mass, flowers, a, b, .76, rng)


def seawall(e, stones, blocked):
    """Fit a narrow, irregular stone edge along the surveyed bay shore."""
    bank=Spine([p for p in e.way("w69546694")
                if -240<p[1]<212 and p[0]>-12])
    rng=Random(69546694)
    count=0
    for i in range(1,int((bank.length-2)/1.27)):
        s=i*1.27
        p=shift(bank.at(s),left(bank.tangent(s)),rng.uniform(-.34,.24))
        r=rng.uniform(.51,.91)
        if Point(p).distance(blocked)<r+.088:
            continue
        # Embed the toe in the bank. The cap follows land grade since
        # the static sea surface alone does not describe a shoreline.
        a=rng.random()*tau
        y=e.ground(p)
        h=y+rng.uniform(.27,.53)
        r0=disk(p,r,5,a)
        r1=disk(shift(p,direction(a),.16),.61*r,5,a+.27)
        for j in range(5):
            stones.face("Riprap" if (i+j)%3 else "Stone shadow",
                        (*r0[j-1],y-.38),(*r0[j],y-.38),
                        (*r1[j],h),(*r1[j-1],h))
        stones.face("Stone edge" if i%3 else "Riprap",*((*q,h)for q in r1))
        count+=1
    print('SHORE',count,'stone units')


def avenue(e):
    """Build the five assigned OSM ways and the public frontage furniture."""
    if {str(key).lstrip("w") for key in e.area["street"]} != {
        key[1:] for key in (*ROADS, *TRACKS, CROSSING)
    }:
        raise ValueError("Unexpected Amador avenue way set")

    asphalt = Part(4, "Avenida Amador carriageways")
    median = Part(4, "Avenida Amador grass median")
    tracks = Part(4, "Museum side cycle tracks")
    shore = Part(4, "Bay promenade red paving")
    walks = Part(4, "Crossing ramps and concrete frontage")
    curbs = Part(5, "Mid Yellow curb tops")
    curb_faces = Part(5, "Near Curb faces and returns")
    marks = Part(5, "Mid Lane markings")
    zebra = Part(5, "Zebra crossings")
    edge_lines = Part(5, "Near White edge lines")
    pads = Part(5, "Mid Blue crossing pads")
    poles = Part(6, "Mid Twin lantern poles and caps")
    lamps = Part(6, "Mid Lantern glass")
    trim = Part(6, "Near Lantern frames and brackets")
    stops = Part(6, "Near Biomuseo stop furnishings")
    trunks = Part(7, "Mid Seafront palm trunks")
    fronds = Part(7, "Mid Seafront palm crowns")
    hedges = Part(7, "Mid Promenade hedges")
    flowers = Part(7, "Near Hedge flowers")

    west, east = list(e.way(ROADS[0])), list(reversed(e.way(ROADS[1])))
    inland, bay = Road(e, west, east), Road(e, east, west)
    roads = (inland, bay)
    deck = union_all([r.shape for r in roads])
    crossing = Spine(e.way(CROSSING))
    crossing_line = LineString(crossing.p)
    crossing_cut = crossing_line.buffer(1.64, cap_style="square")
    crossing_surface = path_band(crossing, -1.48, 1.48, spacing=3.5)

    drives = union_all([LineString(e.way(k)).buffer(2.3, cap_style="square")
                        for k in ("w387009650", "w1313553711")])
    foot_points = e.way("w608734680")
    toe = foot_points[0]
    join = inland.axis.at(inland.axis.project(toe))
    foot = LineString([join, *foot_points]).buffer(1.18, cap_style="square")
    approaches = ("w700669414", "w700671808", "w580974590")
    roundabout = union_all([LineString(e.way(k)).buffer(5, cap_style="flat")
                            for k in approaches])
    walk=e.way("w373567712")
    park_cuts=union_all([LineString(walk[:3]).buffer(1.45),
                         LineString(walk[-2:]).buffer(1.45)])
    junctions = union_all((drives, foot, roundabout.buffer(.19), crossing_cut,park_cuts))
    nodes = tuple(e.node(k) for k in ("n8044561548", "n8044561547"))
    stop_nodes = ("n3578426446", "n9350955616")
    for i, road in enumerate(roads):
        road.lay(asphalt)
        for side in (-1, 1):
            road.curb(e, curbs, curb_faces, side, junctions, e.node(stop_nodes[i]))
        mark_road(road, marks, edge_lines, junctions, nodes[i], i == 1)
    zebras(roads, zebra, crossing, nodes)

    greens = band(inland.edges[1], bay.edges[0]).difference(deck.union(roundabout).union(crossing_surface))
    top_patch(median, "Grass", greens, lambda p: e.ground(p)+.555, step=12)

    bay_path = Spine(e.way("w495813261"))
    # Limit the retained path context to this avenue's latitude range.
    a = bay_path.project((-18., 194.))
    b = bay_path.project((138., -199.))
    bay_path = Spine([bay_path.at(s) for s in bay_path.between(a, b, 8)])
    retained = path_band(bay_path, -1., 1.)
    garden = Polygon(e.way("w687411132")).buffer(0)
    def ramp_grade(p):
        edge_distance = Point(p).distance(deck)
        return e.ground(p)+ROAD_LIFT-(ROAD_LIFT-PATH_LIFT)*min(1, edge_distance/1.8)

    # On the museum side the cycle lane is less than a ramp length from
    # the kerb. Carry the crossing grade across that lane as a single
    # slope. Split at the ends to avoid interpolation along a long bend.
    def tie(p):
        d=Point(p).distance(crossing_line)
        h=e.ground(p)+PATH_LIFT
        return h+(ramp_grade(p)-h)*min(1,max(0,(4.2-d)/2.5))

    track_areas = []
    for key, color in zip(TRACKS, (RED, PAVING)):
        axis = track(e, key, inland)
        # Clip at the paved shared junctions. The drive/road surfaces own
        # the common area, and the track continues on the opposite side.
        reserve = union_all((deck, roundabout, drives.buffer(-.3), *track_areas))
        shape = path_band(axis, -1, 1).difference(reserve)
        track_areas.append(shape)
        zone=crossing_line.buffer(4.2,quad_segs=4)
        top_patch(tracks,color,shape.difference(zone),lambda p:e.ground(p)+PATH_LIFT,step=12)
        tie_in=shape.intersection(zone)
        top_patch(tracks,color,tie_in, tie, step=.39)

    track_shape = union_all(track_areas)
    gaps = crossing_surface.difference(deck.union(track_shape).union(retained))

    top_patch(walks, PAVING, gaps, ramp_grade, step=4)
    # Locate the outside asphalt edges along the crossing, so the pad sits
    # behind each curb opening even where the cycle track is set back.
    limits = sorted(crossing.project(point.coords[0])
                    for point in get_parts(crossing_line.intersection(deck.boundary))
                    if point.geom_type == "Point")
    for s in (max(.24, limits[0]-.73), min(crossing.length-.24, limits[-1]+.73)):
        c, u = crossing.at(s), crossing.tangent(s)
        patch = rectangle(shift(c, u, -.56), shift(c, u, .56), 1.42)
        top_patch(pads, BLUE, patch.intersection(gaps), lambda q: ramp_grade(q)+.019, step=4)
        top_patch(pads, BLUE, patch.intersection(track_shape),
                  lambda q: tie(q)+.019, step=.4)

    # The final segment of w373567712 already carries the path between
    # the road edge and w608734680. Keep a single owner at this junction.
    platforms = []
    for i, key in enumerate(stop_nodes):
        road = roads[i]
        p = e.node(key)
        s = road.axis.project(p)
        u, v = road.axis.tangent(s), left(road.axis.tangent(s))
        side = 1 if i else -1
        edge = road.row(s)[2 if i else 0][:2]
        occupied = union_all((deck.buffer(.27), junctions, track_shape.buffer(.19),
                              retained.buffer(.25), garden))
        q = stop(e, stops, key, road, bool(i), occupied)
        boarding = rectangle(shift(edge, v, .15*side), shift(q, v, .61*side), 5.8)
        landing = rectangle(shift(q, u, -1.24), shift(q, u, 2.36), 1.18)
        apron = union_all((boarding, landing)).difference(
            union_all((deck, junctions, garden, track_shape, retained, crossing_surface)))
        platforms.append(apron)
        top_patch(walks, PAVING, apron, lambda at: e.ground(at)+PATH_LIFT, step=5)

    bay_block = union_all((deck.buffer(.23), junctions, retained, crossing_surface, *platforms))
    bay_front(e, bay_path, bay_block, shore, hedges, flowers, poles, lamps, trim, trunks, fronds)

    stones = Part(7, "Near Bay stone edge")
    seawall(e,stones,blocked=union_all((retained,bay_block.buffer(.24),deck)))
    stones.finish()

    # Museum-side hedge clusters fit only between the curb and the public
    # track. Leave drives, paths and the botanical garden clear.
    reserve = union_all((deck.buffer(.28), junctions, track_shape.buffer(.19), garden,
                         Point(e.node("n3578426446")).buffer(8)))
    rng = Random(238)
    for s in range(12, int(inland.axis.length)-8, 12):
        a, b = (shift(inland.row(d)[0][:2], jnormal(inland.axis, d), -.86)
                for d in (s, s+6.5))
        if not reserve.intersects(rectangle(a, b, .76)):
            hedge(e, hedges, flowers, a, b, .70, rng)
        if s % 48 == 12:
            p = shift(a, jnormal(inland.axis, s), -.09)
            if not reserve.intersects(Point(p).buffer(.25)):
                lantern(poles, lamps, trim, p, e.ground(p), jnormal(inland.axis, s))

    for part in (asphalt, median, tracks, shore, walks, curbs, curb_faces, marks, zebra, edge_lines, pads,
                 poles, lamps, trim, stops, trunks, fronds, hedges, flowers):
        part.finish()
