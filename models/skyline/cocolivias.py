# SPDX-License-Identifier: GPL-3.0-or-later
"""Z3 #1583 · Cocolí service ways. Blender 5.3.1, Python -B.

Original Open PTY artwork CC BY 4.0. Plan © OpenStreetMap contributors,
ODbL 1.0. Geofabrik Panama 2026-12-26, projected IDs and revisions in
cocoli.plan.json. Modified Copernicus GLO-30 display grade via cinta_host.
See SOURCES.md for notices and the coordinator's register for photo credits.

Commons 169919238 and 169919323 show warm pavement, dashed yellow paint,
white crossing bars, grates, verge islands and tall lights. Supplied north
views inform the inclined approach, yellow lips and simpler concrete edges.
West views give only distant verge context. All grades, colors, markings,
fixtures, spacing and widths are illustrative. No access or operating claims.
"""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from math import atan2, ceil, dist, floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shapely as sh
from shapely import Point, Polygon, LineString, union_all
from shapely.ops import substring
from cinta import Part, Spine, taper, bar, left, unit, shift, blend
from cinta_host import build, check
from cocoli_site import X, Z, HARD, TOE, JOIN, KNOTS, civil, world, plaza

PLAN = json.loads((HERE / "cocoli.plan.json").read_text())
AREA = PLAN["regions"]["cocolivias"]
AREA["feature"] = "w1008248690 v3"
GROUPS = ("Apron drives", "Basin and outer drives", "Recessed shoulders",
          "Lane paint", "Island edges", "Drainage and rails", "Street lights")
COLORS = {
    "Asphalt": ("Concrete", "797772"), "Binder": ("Concrete", "716f6b"),
    "Apron drive": ("Concrete", "87837c"), "Link": ("Concrete", "908e87"),
    "Edge": ("Concrete", "625f59"), "Channel": ("Concrete", "a19c90"),
    "Cast": ("Concrete", "bbb5a6"), "Joint": ("Concrete", "65625c"),
    "Stripe": ("Paint", "ffbe29"), "Faded": ("Paint", "deb15a"),
    "White": ("Paint", "f5f0df"), "Safety": ("Paint", "f6b224"),
    "Reflector": ("Paint", "e99835"), "Zinc": ("Metal", "bbc2c1"),
    "Post": ("Metal", "949e9f"), "Plate": ("Metal", "626868"),
    "Myrtle": ("Paint","527849"), "Thicket": ("Paint","486a43"),
    "Tender": ("Paint","6e914f"), "Palm shade": ("Paint","38573e"),
    "Olive": ("Paint","92a554"),
    "Slot": ("Metal", "33393a"), "Lens": ("Glass", "fff2ca"),
}


def local(u, v):
    x, z = world(u, v)
    return x-X, Z-z


def uv(p):
    return civil(X+p[0], Z-p[1])


def patch(a, b, c, d):
    return Polygon([local(a,c), local(b,c), local(b,d), local(a,d)])


def circles(points, radius):
    return union_all([Point(p).buffer(radius, quad_segs=5) for p in points])


def bridges(lines):
    # OSM w1286110502 and w1286110503, both v1. Millimetre survey coordinates
    # keep the butt joints identical to the gate scene at both ±JOIN sections.
    spans = []
    fans = []
    for key, a, b, west, east in (
        ("w1286110502", (-7943.268,-1787.113), (-7987.882,-1752.595),
         "w1286110501", "w1286110505"),
        ("w1286110503", (-7926.311,-1767.979), (-7972.992,-1731.326),
         "w1286110504", "w1286110506"),
    ):
        f = PLAN["features"][key]
        assert f["v"] == 1 and all(min(dist(p,q) for q in f["points"]) < .008 for p in (a,b))
        u,v = civil(*a)
        x,y = civil(*b)
        r = PLAN["widths"][key]/2
        spans.append(Polygon([local(u+(x-u)*(t-v)/(y-v)+d, t)
                              for t,d in ((-JOIN,-r),(-JOIN,r),(JOIN,r),(JOIN,-r))]))
        for side, road in ((-1,east),(1,west)):
            # The basin approaches veer sharply before ±34. Fan the throat
            # from the full gate end to an interior section of that drive.
            v0 = side*JOIN
            u0 = u+(x-u)*(v0-v)/(y-v)
            line = lines[road]
            seam = [local(u0+d,v0) for d in (-r,r)]
            s = Spine(list(line.coords))
            station = 11 if abs(uv(s.p[0])[1]) < JOIN else s.length-11
            t = left(s.tangent(station,.05))
            inside = [shift(s.at(station),t,d) for d in (-r+.08,r-.08)]
            fans.append(sh.MultiPoint(seam+inside+[local(u0,v0-side*.6)]).convex_hull)
    return union_all(spans),fans


def returns(lines):
    """Round the three split bends and add small inside fillets at T mouths."""
    legs = defaultdict(list)
    for k,line in lines.items():
        for a,b in zip(line.coords,list(line.coords)[1:]):
            legs[a].append((b,k))
            legs[b].append((a,k))
    corners = []
    for p,arms in legs.items():
        if len({k for q,k in arms}) == 1:
            continue
        widths = {PLAN["widths"][k] for q,k in arms}
        assert len(widths)==1
        r = widths.pop()/2
        if len(arms)==2:
            # Both flat caps would otherwise leave a wedge on the outside.
            corners.append(LineString([arms[0][0],p,arms[1][0]]).buffer(
                r,quad_segs=5,cap_style="flat"))
        points = sorted((q for q,k in arms),key=lambda q:atan2(q[1]-p[1],q[0]-p[0]))
        for a,b in zip(points,points[1:]+points[:1]):
            u,v = unit(p,a),unit(p,b)
            cross = u[0]*v[1]-u[1]*v[0]
            if cross < .33:
                continue
            cot = (1+u[0]*v[0]+u[1]*v[1])/cross
            d = min(3.7,dist(a,p)-.12,dist(b,p)-.12,(r+1.15)*cot)
            if d < r*cot+.25:
                continue
            l,h = shift(p,left(u),r),shift(p,left(v),-r)
            corner = shift(l,u,r*cot)
            start,end = shift(l,u,d),shift(h,v,d)
            arc = [blend(blend(start,corner,t),blend(corner,end,t),t)
                   for t in (0,.25,.5,.75,1)]
            corners.append(Polygon([p,*arc]))
    return corners


class Grade:
    """Partition by apron creases, then by actual display triangles off the pad."""
    def __init__(self, e, outline):
        self.e = e
        # All 30 ways lie inside the other three HARD limits. The southwest
        # toe crosses the network, with two distinct creases at 109 and 215.
        envelope = outline.buffer(1)
        assert patch(*HARD[:3], 300).contains(envelope)
        cuts = [HARD[0], *(u for u,h in KNOTS), HARD[1]]
        cells = [patch(a,b,HARD[2],HARD[3]) for a,b in zip(cuts,cuts[1:])]
        slope = envelope.intersection(patch(HARD[0], HARD[1], HARD[3], 300))
        x0,y0,x1,y1 = slope.bounds
        grid = []
        # Local Blender Y points north. The display diagonal runs SW to NE.
        for i in range(floor((x0+X)/5), ceil((x1+X)/5)):
            for j in range(floor((y0-Z)/5), ceil((y1-Z)/5)):
                x,y = 5*i-X, 5*j+Z
                grid.extend([Polygon([(x,y),(x+5,y),(x+5,y+5)]),
                             Polygon([(x,y),(x+5,y+5),(x,y+5)])])
        tree = sh.STRtree(grid)
        for a,b in zip(cuts,cuts[1:]):
            for c,d in ((HARD[3],TOE[3]),(TOE[3],300)):
                strip = patch(a,b,c,d)
                near = strip.intersection(slope)
                for i in sorted(tree.query(near, predicate="intersects")):
                    cell = strip.intersection(grid[i])
                    if cell.area > 1e-8:
                        cells.append(cell)
        self.cells = sh.STRtree(cells)

    @lru_cache(maxsize=None)
    def height(self, p):
        u,v = uv(p)
        return plaza(u,v,self.e.ground(p)) + .05

    def pieces(self, shape):
        for i in sorted(self.cells.query(shape, predicate="intersects")):
            yield shape.intersection(self.cells.geometries[i])

    def face(self, part, color, tri, lift):
        a,b,c = tri
        signed = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(signed) < .000003:
            return
        # The terrain blend multiplies two linear ramps. Bound the error
        # inside the display triangle without oversampling the level apron.
        if any(uv(p)[1] > HARD[3]+.001 for p in tri):
            pairs = [(tri[i-1], tri[i], tri[i-2]) for i in range(3)]
            for p,q,r in pairs:
                m = blend(p,q,.5)
                if abs(self.height(m)-(self.height(p)+self.height(q))/2) > .003:
                    self.face(part,color,(p,m,r),lift)
                    self.face(part,color,(m,q,r),lift)
                    return
        part.face(color, *((*p,self.height(p)+lift) for p in
                           (tri if signed > 0 else reversed(tri))))

    def pave(self, part, color, shape, lift=0):
        for piece in self.pieces(shape):
            for tri in sh.constrained_delaunay_triangles(piece).geoms:
                self.face(part,color,list(tri.exterior.coords)[:3],lift)

    def side(self, part, color, shape, bottom, top, omit=None):
        edge = sh.orient_polygons(shape).boundary
        if omit is not None:
            edge = edge.difference(omit)
        for piece in self.pieces(edge):
            for row in sh.get_parts(piece):
                if row.geom_type != "LineString":
                    continue
                for a,b in zip(row.coords, list(row.coords)[1:]):
                    if dist(a,b) < .001:
                        continue
                    h,k = self.height(a),self.height(b)
                    part.face(color,(*a,h+bottom),(*b,k+bottom),(*b,k+top),(*a,h+top))


def network(e):
    assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    assert len(e.area["refs"]) == len(set(e.area["refs"])) == 30
    assert set(e.area["suppress"]) == {int(k[1:]) for k in e.area["refs"]}
    lines = {k:LineString(e.way(k)) for k in e.area["refs"]}
    ribbons = {}
    for k,l in lines.items():
        assert e.features[k]["tags"]["highway"] == "service" and l.is_simple
        ribbons[k] = l.buffer(PLAN["widths"][k]/2, cap_style="flat", quad_segs=5)
    counts = Counter(p for line in lines.values() for p in line.coords)
    ends = [p for l in lines.values() for p in (l.coords[0],l.coords[-1])]
    joints = [p for p,n in counts.items() if n > 1]
    # Clear external stubs in the same extract. These indices are on our
    # own ways, at w837207304 v2, w1008248686 v1, w1313594338 v1,
    # w1113774808 v2 and the eastern spur w1313595190 v1.
    for key, index in (("w605345827",15), ("w1008248693",7), ("w837594980",5),
                       ("w837594980",1), ("w623452887",10)):
        joints.append(lines[key].coords[index])
    mouths = circles([p for p in ends if counts[p]==1], 4.8)
    spans,fans = bridges(lines)
    # At a skew gate entry the mapped approach runs over the end of the
    # gate slab. Keep the full approach envelope, yielding just the shared
    # area to the crossing owner. No second road face under the crossing.
    raw = union_all([*ribbons.values(),*fans,*returns(lines)])
    apron = raw.difference(spans)
    assert apron.is_valid and apron.intersection(spans).area < .000001
    joined = apron.union(spans).buffer(.0001)
    assert all(joined.covers(l) for l in lines.values())
    for span in spans.geoms:
        for a,b in zip(span.exterior.coords,list(span.exterior.coords)[1:]):
            if dist(a,b)<5:
                assert LineString([a,b]).difference(apron.buffer(.0001)).length < .001
    buildings = union_all([Polygon(e.way(k)) for k,f in e.features.items()
                           if "building" in f["tags"]])
    # A four-metre class width is an estimate. At close frontages yield
    # the edge of the pavement to the wall, including a 20 cm reveal.
    # Preserve every surveyed axis, junction and gate connection.
    relief = buildings.buffer(.20,quad_segs=3)
    narrowed = apron.difference(relief)
    assert narrowed.is_valid and narrowed.intersection(buildings).area < 1e-6
    assert all(narrowed.union(spans).buffer(.0001).covers(l) for l in lines.values())
    assert min(l.distance(buildings) for l in lines.values()) > .79
    print("Yielded to frontages",round(apron.area-narrowed.area,2),"m²")
    apron = narrowed
    for k,f in e.features.items():
        if "building" not in f["tags"]:
            continue
        wall = Polygon(e.way(k))
        for road,ribbon in ribbons.items():
            if ribbon.intersects(wall):
                clearance = lines[road].distance(wall)
                print("CHECK frontage",road,k,"inset into 4 m way",
                      round(PLAN["widths"][road]/2-clearance,3))
    no_trim = union_all([mouths, circles(joints,4.8), spans.buffer(4),
                         buildings.buffer(.55,quad_segs=3)])
    return lines, ribbons, apron, spans, buildings, mouths, no_trim


def carriageways(g, ribbons, apron, spans, buildings, mouths):
    # Assign intersections once. The continuous asphalt wins over short
    # cross-links, with separate pavement for the outer and basin drives.
    remaining = apron
    for prefix, group, label, color in (
        ("w100",1,"Longitudinal apron lanes","Asphalt"),
        ("w107",1,"Short paved links","Link"),
        (("w605","w623","w837","w1313594341"),2,"Perimeter runs","Binder"),
        ("w",2,"Gate approaches and service courts","Apron drive"),
    ):
        part = Part(group,label)
        if prefix == "w":
            section = remaining
        else:
            mask = union_all([s for k,s in ribbons.items() if k.startswith(prefix)])
            section = remaining.intersection(mask)
            remaining = remaining.difference(mask)
        g.pave(part,color,section)
        part.finish()
    # A continuous dropped channel follows the outside of the merged
    # surface. Cut its returns at open ends and the two gate crossings.
    channel = apron.buffer(.42,quad_segs=3).difference(apron).difference(
        union_all([mouths,spans.buffer(2),buildings.buffer(.09,quad_segs=2)]))
    gutter = Part(3,"Lowered drainage margins")
    g.pave(gutter,"Channel",channel,-.023)
    g.side(gutter,"Edge",apron,-.064,0,spans.buffer(.001))
    g.side(gutter,"Edge",channel,-.064,-.023,apron.buffer(.001))
    gutter.finish()
    return channel


def rectangle(p, along, length, width):
    side = left(along)
    return Polygon([shift(shift(p,along,length*a),side,width*b) for a,b in
                    ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))])


def markings(g, lines, apron, no_trim):
    axis = Part(4,"Broken yellow guides and approach stripe")
    paint = Part(4,"Mid Crossing bars and white margins")
    fine = Part(4,"Near Direction arrows and raised markers")
    # Estimated pedestrian bands between long rows. Keep islands open
    # opposite the bands and stop the dashed line before each crossing.
    bands = [("w1008248690",267), ("w1008248694",202),
             ("w1008248695",250), ("w1313595193",403), ("w605345827",175)]
    clear = []
    for k,d in bands:
        s = Spine(list(lines[k].coords))
        p,t = s.at(d),s.tangent(d)
        clear.append(rectangle(p,t,5.8,7))
        for j in range(-4,5):
            zebra = rectangle(shift(p,left(t),j*.414),t,2.62,.205)
            assert apron.contains(zebra)
            g.pave(paint,"White",zebra,.014)
    openings = union_all(clear)
    guide = apron.buffer(-.08).difference(no_trim.union(openings))
    sh.prepare(guide)
    for key,line in lines.items():
        if line.length < 175:
            continue
        approach = key == "w837594980"
        basin = key in ("w605345827","w1313595189","w1313595193")
        if not (approach or basin or key.startswith("w100")):
            continue
        start = {"w1313595193":302, "w1313595189":101, "w605345827":118}.get(key,0)
        end = 402 if key=="w605345827" else line.length
        s = Spine(list(line.coords))
        if approach:
            # The incline has a continuous pale line and short edge stripes.
            for a in (-1.78,0,1.78):
                trace = line.offset_curve(a) if a else line
                strip = trace.buffer(.056,cap_style="flat").intersection(guide)
                g.pave(axis if not a else paint,"White",strip,.014)
            continue
        for i,d in enumerate(range(start+4,int(end)-2,8)):
            dash = substring(line,d,d+2.45).buffer(.055,cap_style="flat")
            if not guide.contains(dash):
                continue
            g.pave(axis,"Faded" if (i%7==3 or basin) else "Stripe",dash,.012)
            if i%2 and d+4 < end:
                marker = rectangle(s.at(d+3.6),s.tangent(d+3.6),.14,.108)
                if guide.contains(marker):
                    g.pave(fine,"Reflector",marker,.022)
    # Small one-way arrows follow only the ways with a mapped direction.
    for k,line in lines.items():
        if g.e.features[k]["tags"].get("oneway") != "yes":
            continue
        s = Spine(list(line.coords))
        for d in (s.length*.39,s.length*.67):
            t = s.tangent(d)
            arrow = Polygon([shift(shift(s.at(d),t,a),left(t),b) for a,b in
                             ((-1.3,-.13),(.16,-.13),(.16,-.55),(1.36,0),
                              (.16,.55),(.16,.13),(-1.3,.13))])
            if guide.contains(arrow):
                g.pave(fine,"White",arrow,.013)
    for obj in axis,paint,fine:
        obj.finish()
    return openings


def edges(g, lines, channel, apron, no_trim, openings, buildings):
    curb = Part(5,"Mid Painted island returns and kerbs")
    drains = Part(6,"Mid Storm drain beds")
    bars = Part(6,"Near Drain frames and slotted covers")
    joints = Part(5,"Near Casting seams and curb patches")
    # Yellow island lips are nested inside the channel width. Leave plain
    # shoulders along the outer drives, in front of buildings and at mouths.
    islands = union_all([patch(-815,795,38,105),patch(-762,790,-83,-38)])
    trim = islands.difference(union_all([no_trim,openings,buildings.buffer(4.8,quad_segs=4)]))
    lip = (apron.buffer(.394,quad_segs=3).difference(apron.buffer(.207,quad_segs=3))
           .intersection(trim).intersection(channel))
    lip = union_all([p for p in sh.get_parts(lip) if p.area > .19])
    g.pave(curb,"Stripe",lip,.104)
    g.side(curb,"Safety",lip,-.023,.104)
    # Use straight reaches for grates. Restrict them to the depressed
    # margin, with the small iron bars proud of the dark recessed bed.
    sh.prepare(lip)
    sh.prepare(channel)
    n = 0
    for key,line in lines.items():
        s = Spine(list(line.coords))
        for a,b in zip(s.d,s.d[1:]):
            if b-a < 8:
                continue
            t = unit(s.at(a),s.at(b))
            v = left(t)
            for sign in (-1,1):
                r = sign*PLAN["widths"][key]/2
                for i in range(ceil((b-a)/4.2)):
                    d = a+2+i*4.2
                    if d >= b-.65:
                        break
                    p = shift(s.at(d),v,r+sign*.30)
                    if not lip.contains(rectangle(p,t,.49,.161)):
                        continue
                    g.pave(joints,"Joint",rectangle(p,t,.025,.164),.108)
                    if i%11 == 4:
                        g.pave(joints,"Cast",rectangle(shift(p,t,.17),t,.24,.16),.109)
                    if i%6 != (1 if sign>0 else 4):
                        continue
                    pit = shift(s.at(d),v,r+sign*.104)
                    cover = rectangle(pit,t,.94,.174)
                    if not channel.contains(cover) or lip.intersects(cover):
                        continue
                    n += 1
                    g.pave(drains,"Slot",cover,-.017)
                    g.side(drains,"Plate",cover,-.023,-.017)
                    for j in range(-5,6):
                        g.pave(bars,"Plate",rectangle(shift(pit,t,j*.087),t,.032,.16),-.009)
                    for j in (-1,1):
                        frame = rectangle(shift(pit,v,j*.079),t,.93,.014)
                        g.pave(bars,"Zinc",frame,-.006)
    print("Drain covers",n)
    for obj in curb,drains,bars,joints:
        obj.finish()


def lamps(g, lines, apron, buildings, no_trim, openings):
    lights = Part(7,"Galvanized standards and outreach heads")
    bases = Part(7,"Mid Cast sockets and pedestal flanges")
    trim = Part(7,"Near Service covers and mounting bolts")
    pools = [Polygon(g.e.way(k)) for k,f in g.e.features.items()
             if f["tags"].get("natural") == "water"]
    avoid = union_all([buildings.buffer(4.8),apron.buffer(.86),no_trim,openings,
                       union_all(pools).buffer(3)])
    sh.prepare(avoid)
    placed = []
    for key,line in lines.items():
        if line.length < 180:
            continue
        s = Spine(list(line.coords))
        for i,d in enumerate(range(26,int(s.length)-10,68)):
            t = s.tangent(d)
            for side in (1,-1):
                v = left(t)
                p = shift(s.at(d),v,side*3.37)
                _,w = uv(p)
                if not 43 < abs(w) < 104 or avoid.intersects(Point(p)):
                    continue
                if any(dist(p,q)<42 for q in placed):
                    continue
                placed.append(p)
                h = g.height(p)-.05
                y = h+(8.1 if abs(w)<68 else 6.9)
                head = shift(p,v,-side*1.28)
                taper(lights,"Post",(*p,h-.12),(*p,y),.104,.055,6)
                taper(lights,"Zinc",(*p,y-.09),(*head,y+.54),.051,.046,5)
                bar(lights,"Lens",shift(head,v,-.31),shift(head,v,.31),.26,y+.39,y+.55,"Post")
                bar(lights,"Plate",shift(head,v,-.34),shift(head,v,.34),.30,y+.53,y+.65,"Zinc")
                taper(bases,"Cast",(*p,h-.08),(*p,h+.18),.37,.31,8)
                taper(bases,"Plate",(*p,h+.18),(*p,h+.24),.23,.23,8)
                taper(bases,"Post",(*p,h+.24),(*p,h+.96),.15,.116,8)
                for a in (-1,1):
                    for b in (-1,1):
                        q = shift(shift(p,t,a*.121),v,b*.121)
                        taper(trim,"Zinc",(*q,h+.24),(*q,h+.284),.028,.024,6)
                q = shift(p,v,-side*.13)
                bar(trim,"Plate",shift(q,t,-.056),shift(q,t,.056),.038,h+.46,h+.79)
                for z in (.86,1.08):
                    taper(trim,"White" if i%3 else "Reflector",(*p,h+z),
                          (*p,h+z+.085),.134,.131,8)
                break
    print("Lamp standards",len(placed))
    for obj in lights,bases,trim:
        obj.finish()
    return placed


def rails(g, lines, apron, no_trim, lights):
    """Short verge rails on clear, sloping returns. No barrier across a mouth."""
    body = Part(6,"Ramp edge posts and top rails")
    lower = Part(6,"Mid Lower stringers and feet")
    detail = Part(6,"Near Rail collars and end reflectors")
    avoid = union_all([no_trim,apron.buffer(.53),circles(lights,1.25)])
    for key,start,stop in (("w837594980",149,171),("w1008248691",106,128),
                           ("w1008248693",159,181),("w1008248695",595,615)):
        s = Spine(list(lines[key].coords))
        t = s.tangent(start)
        v = left(t)
        for sign in (1,-1):
            points = [shift(s.at(d),v,sign*2.84) for d in range(start,stop+1,2)]
            if LineString(points).buffer(.23).intersects(avoid):
                continue
            last = None
            for i,p in enumerate(points):
                h = g.height(p)-.05
                taper(body,"Post",(*p,h-.08),(*p,h+1.04),.066,.053,5)
                taper(lower,"Plate",(*p,h-.065),(*p,h+.074),.16,.16,6)
                taper(detail,"Zinc",(*p,h+.077),(*p,h+.19),.086,.086,6)
                if i in (0,len(points)-1):
                    taper(detail,"Reflector",(*p,h+.73),(*p,h+.92),.069,.069,6)
                if last:
                    q,k = last
                    for part,y,r in ((body,1.028,.039),(lower,.55,.029)):
                        # Run the square section continuously from post to
                        # post. The posts close both ends of each stringer.
                        def ring(a,z):
                            return [(*shift(a,v,side*r),z+y+lift*r) for side,lift
                                    in ((-1,-1),(1,-1),(1,1),(-1,1))]
                        a,b = ring(q,k),ring(p,h)
                        for j in range(4):
                            part.face("Zinc",a[j-1],a[j],b[j],b[j-1])
                last = p,h
            break
        else:
            raise AssertionError(("Rail clearance",key))
    for obj in body,lower,detail:
        obj.finish()


def verge(g, lines, apron, buildings, no_trim, lights):
    """Low cut-back tropical cover on the outer slope of the access bend.

    The two western observations show taller cover behind a mown verge.
    Keep the lock yard clear. Neither species nor individual plants are known.
    """
    from random import Random
    from cinta import direction, disk
    rng = Random(837594980)
    shrubs = Part(6,"Mid Sloping roadside scrub")
    tips = Part(6,"Near Mixed broad leaves")
    avoid = union_all([no_trim,apron.buffer(1.2),circles(lights,3),buildings.buffer(4)])
    sh.prepare(avoid)
    spine = Spine(list(lines["w837594980"].coords))
    total = 0
    for i in range(98):
        d = 67 + i*1.17
        a = left(spine.tangent(d))
        for side in (-1,1):
            if rng.random()<.28:
                continue
            p = shift(spine.at(d),a,side*rng.uniform(4.7,7.5))
            u,v = uv(p)
            if not 126<v<201 or avoid.intersects(Point(p).buffer(1.23,quad_segs=4)):
                continue
            # Sample the actual foot of each crown. Sink its lower point
            # into the grade, independent of the adjacent road elevation.
            h = g.height(p)-.05
            phase = rng.uniform(0,6.28)
            radius = rng.uniform(.44,1.06)
            height = rng.uniform(.52,1.45)
            ring = [(*q,h+.35*height) for q in disk(p,radius,6,phase)]
            top = (*shift(p,direction(phase),.18),h+height)
            bottom = (*p,h-.11)
            palette = ("Myrtle","Thicket","Tender","Palm shade")
            for j in range(6):
                shrubs.face(palette[(j+i)%4],ring[j-1],ring[j],top)
                shrubs.face("Palm shade",ring[j],ring[j-1],bottom)
            # Uneven projecting leaves break the silhouette at walking range.
            for j in range(4):
                ray = direction(phase+j*1.57)
                point = shift(p,ray,.77*radius)
                leaf = (*shift(p,ray,.33*radius),h+height*.62)
                peak = (*point,h+height*rng.uniform(.86,1.20))
                mid = shift(point,ray,-.18*radius)
                left_tip = (*shift(mid,left(ray),.13),h+.85*height)
                right_tip = (*shift(mid,left(ray),-.13),h+.87*height)
                tips.face("Olive",leaf,right_tip,peak)
                tips.face("Tender",leaf,peak,left_tip)
            total += 1
    assert 18<=total<=160, total
    print("Estimated cut-bank shrubs",total)
    shrubs.finish()
    tips.finish()


def verify(e, g, lines, apron, spans):
    """Probe all ways, both margins and every node on the actual Blender mesh."""
    from mathutils.bvhtree import BVHTree
    mesh = list(e.kit.geometry())
    asphalt = {tuple(e.kit.MATS[k].diffuse_color) for k in
               ("Asphalt","Binder","Apron drive","Link")}
    road = [t for t,_,rgba,lod in mesh if rgba in asphalt and lod == 0]
    verts = [p for t in road for p in t]
    tree = BVHTree.FromPolygons(verts,[(i,i+1,i+2) for i in range(0,len(verts),3)],
                               all_triangles=True)
    size = sum(Polygon([a[:2],b[:2],c[:2]]).area for a,b,c in road)
    assert abs(size-apron.area) < .15, (size,apron.area)
    worst = 0
    probes = []
    shared = 0
    walls = union_all([Polygon(e.way(k)) for k,f in e.features.items()
                       if "building" in f["tags"]])
    relief = walls.buffer(.20,quad_segs=3)
    moved = 0
    for k,line in lines.items():
        s = Spine(list(line.coords))
        r = PLAN["widths"][k]/2
        for a,b in zip(s.d,s.d[1:]):
            n = ceil(b-a)
            side = left(unit(s.at(a),s.at(b)))
            for j in range(n+1):
                t = a+(b-a)*j/n
                for d in (0,r-.025,-r+.025):
                    # At an open cap, query just inside the last float32 edge.
                    origin = s.at(min(s.length-.001,max(.001,t)))
                    p = shift(origin,side,d)
                    if d and LineString([origin,p]).intersects(relief):
                        # Probe immediately inside the actual exposed edge.
                        limit = LineString([origin,p]).intersection(relief)
                        run = limit.distance(Point(origin))-.025
                        assert .50 < run < abs(d)
                        p = shift(origin,side,run if d>0 else -run)
                        moved += 1
                    assert not walls.intersects(Point(p))
                    hit = tree.ray_cast((*p,60),(0,0,-1))[0]
                    if spans.contains(Point(p)):
                        assert hit is None and abs(g.height(p)-28.55)<.0001, (k,p)
                        shared += 1
                        continue
                    assert hit is not None, (k,t,d,p)
                    err = abs(hit.z-g.height(p))
                    assert err < .007, (k,t,d,err)
                    worst = max(worst,err)
                    probes.append((p,hit.z))
    assert shared > 0
    assert 0 < moved < len(probes) * .05
    print("Margins probed at reduced widths",moved)
    print("Road area",round(size,2),"m²",len(probes),"probes,",shared,
          "on companion spans, worst error",round(worst,5))
    counts = []
    for tier in range(3):
        faces = [tri for tri,_,_,lod in mesh if lod<=tier]
        counts.append(len(faces))
        points = [p for tri in faces for p in tri]
        bounds = [(min(a),max(a)) for a in zip(*points)]
        print("Level",tier,counts[-1],bounds)
        if tier == 0:
            base = bounds
        assert bounds == base
        # Approach from below the lanterns. Only road paint and studs may
        # stand proud in the carriageway, at any level of detail.
        full = BVHTree.FromPolygons(points,[(i,i+1,i+2) for i in range(0,len(points),3)],
                                   all_triangles=True)
        for p,h in probes:
            top = full.ray_cast((*p,h+4.8),(0,0,-1))[0]
            assert top is not None and -.001 < top.z-h < .03, (tier,p,h,top)
    assert 0 < counts[0] < counts[1] < counts[2] <= 75000


def cameras(g, lines):
    for k,start,end in (("w837594980",150,177), ("w837594980",117,143), ("w837594980",104,70), ("w1008248690",251,274),
                        ("w1286110506",16,4), ("w1008248695",422,391)):
        s = Spine(list(lines[k].coords))
        def xyz(d,lift):
            p = s.at(d)
            return tuple(round(i,2) for i in (p[0]+X,Z-p[1],g.height(p)+lift))
        print("East south height",k,xyz(start,1.68),"toward",xyz(end,1.1))


def assemble(e):
    assert tuple(e.area["base"]) == (X,Z)
    scene = e.kit.bpy.context.scene
    e.kit.CREDIT = ("Open PTY CC BY 4.0. Plan © OpenStreetMap contributors, ODbL 1.0. "
                    "Modified Copernicus GLO-30 display grade. See SOURCES.md.")
    scene["Credit"] = e.kit.CREDIT
    lines,ribbons,apron,spans,buildings,mouths,no_trim = network(e)
    scene["OSM ways"] = ", ".join(f"{k} v{e.features[k]['v']}" for k in lines)
    g = Grade(e,apron)
    channel = carriageways(g,ribbons,apron,spans,buildings,mouths)
    check()
    openings = markings(g,lines,apron,no_trim)
    edges(g,lines,channel,apron,no_trim,openings,buildings)
    lights = lamps(g,lines,apron,buildings,no_trim,openings)
    rails(g,lines,apron,no_trim,lights)
    verge(g,lines,apron,buildings,no_trim,lights)
    verify(e,g,lines,apron,spans)
    cameras(g,lines)


if __name__ == "__main__":
    build("cocolivias",PLAN,assemble,COLORS,GROUPS)
