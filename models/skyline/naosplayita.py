# SPDX-License-Identifier: GPL-3.0-or-later
"""Z1 • Isla Naos #1592. Six buildings between Punta Culebra and Amador.

Original art © 2027 Open PTY contributors, CC BY 4.0. Plan © OpenStreetMap
contributors, ODbL 1.0, Panama 2026-12-26. Display surface from modified
Copernicus GLO-30, EGM2008. See SOURCES.md and naosplayita.sources.json.

Mapped perimeter = edge of cover. Wall setbacks, hidden elevations, pitches,
floor datums, tenancy boundaries and locations of openings are estimates.
Photo observations only, no imagery in the meshes.
2027-01-01: fit the court, veranda bearings and estimated roof courses.
"""
import json
from math import ceil, cos, dist, floor, sin, tau
from pathlib import Path

from shapely import (LineString, Polygon, MultiPoint, box,
                     constrained_delaunay_triangles, get_parts, union_all)
from cinta import Part, blend, disk, left, positive, shift, unit
from cinta_host import build
from concordia import tube


NAME = "naosplayita"
PLAN = json.loads(Path(__file__).with_name("naos.plan.json").read_text())
HOTEL, PALAPA, LONG = "w186580228", "w186580202", "w186580225"
BIKE, END, SERVICE = "w387009651", "w387009652", "w186580233"
REVISIONS = {HOTEL: 3, PALAPA: 3, LONG: 5, BIKE: 3, END: 4, SERVICE: 2}
COLLECTIONS = ["228 • Beach House", "228 • Court galleries", "202 • Mi Ranchito",
               "233 • Punta Culebra", "225 • Long veranda", "651 • Cycle hire",
               "652 • Chamfered dining room"]
PAINT = {
    "Cinnamon": ("Concrete", "b56145"), "Paprika": ("Concrete", "984a33"),
    "Guava": ("Concrete", "ce7856"), "Copper wash": ("Concrete", "ad573b"),
    "Sun clay": ("Concrete", "d97651"), "Under tile": ("Concrete", "703b30"),
    "Kiln": ("Concrete", "b94c35"), "Barrel": ("Concrete", "df704b"),
    "Eaves": ("Paint", "fff2d8"), "Ivory rail": ("Metal", "ede8dc"),
    "Patina": ("Metal", "455158"), "Coffee": ("Paint", "633727"),
    "Ironwork": ("Metal", "312d31"), "Tin": ("Metal", "b4bdba"),
    "Reveal": ("Concrete", "754639"), "Floor": ("Concrete", "c8af91"),
    "Salt": ("Concrete", "e1cdb3"), "Buff": ("Paint", "e4c38d"),
    "Ash": ("Paint", "ad9678"), "Dry palm": ("Paint", "cabc9f"),
    "Fibre": ("Paint", "e0d3b5"), "Deep straw": ("Paint", "918069"),
    "Bay": ("Glass", "44686b"), "Shade glass": ("Glass", "21373f"),
    "Sea glass": ("Glass", "537f83"), "Door": ("Glass", "293437"),
    "Lamp": ("Paint", "ffe3a1"), "Navy": ("Paint", "234369"),
    "Azure": ("Metal", "266ca8"), "Rubber": ("Paint", "23272b"),
    "Canvas": ("Paint", "fff7e4"), "Coral": ("Paint", "dd5747"),
    "Setts": ("Concrete", "a39689"), "Apron": ("Concrete", "817c74"),
    "Border": ("Concrete", "796c60"), "Landing": ("Concrete", "bfafa0"),
    "Bed": ("Concrete", "b9ac96"), "Fold": ("Metal", "883d30"),
    "Sheet": ("Metal", "c96548"), "Lip": ("Concrete", "923e2c")
}


def pairs(ring):
    return zip(ring, ring[1:] + ring[:1])


def wall(p, mat, a, b, lo, hi):
    p.face(mat, (*a, lo), (*b, lo), (*b, hi), (*a, hi))


def pole(p, mat, x, y, r, lo, hi, n=8):
    p.prism(mat, disk((x, y), r, n), lo, hi)


class Site:
    """U right along the frontage, V inward, Z absolute. Preserve ring order."""
    def __init__(self, e, key, group, a, b):
        self.e, self.key, self.group = e, key, group
        pts = e.way(key)
        self.origin = pts[a]
        self.u = unit(pts[a], pts[b])
        self.v = left(self.u)
        self.ring = [self.local(q) for q in pts]
        assert all(dist(q, self.world(t)) < 1e-7 for q, t in zip(pts, self.ring))
        self.parts = []
        self.covers = []

    def world(self, q):
        return shift(shift(self.origin, self.u, q[0]), self.v, q[1])

    def local(self, q):
        dx, dy = q[0]-self.origin[0], q[1]-self.origin[1]
        return tuple(dx*i + dy*j for i, j in (self.u, self.v))

    def grade(self, q):
        return self.e.ground(self.world(q))

    def part(self, name, group=None):
        p = Part(group or self.group, name)
        self.parts.append(p)
        return p

    def finish(self):
        # Compare projected roof facets before adding ridge tiles and
        # shades. Check the total separately to catch doubled coverage.
        roof = union_all(self.covers)
        assert abs(sum(p.area for p in self.covers)-roof.area) < 1e-6, self.key
        assert Polygon(self.ring).symmetric_difference(roof).area < 1e-6, self.key
        for part in self.parts:
            if not part.faces:
                continue
            part.points = [(*self.world(v), v[2]) for v in part.points]
            part.finish()

    def breaks(self, a, b):
        # The origin is *not* on a lattice row. Use city metres for clipping
        # against grid planes and the SW-NE diagonal of every display cell.
        def grid(q):
            x, y = self.world(q)
            east, south = self.e.area["base"]
            x, y = x + east, y - south
            return (x/5, y/5, (x-y)/5)
        cuts = {0., 1.}
        for u, v in zip(grid(a), grid(b)):
            for i in range(floor(min(u, v))+1, ceil(max(u, v))):
                cuts.add((i-u)/(v-u))
        return sorted(cuts)


def paving(f, part, shape, color, lift=.031):
    """Cut the finish on the display triangles, including the offset north grid."""
    east, south = f.e.area["base"]
    x0,y0,x1,y1 = MultiPoint([f.world(q) for q in box(*shape.bounds).exterior.coords]).bounds
    area = 0
    for x in range(5*floor((x0+east)/5)-east,ceil(x1),5):
        for y in range(5*floor((y0-south)/5)+south,ceil(y1),5):
            a,b,c,d = [f.local(q) for q in ((x,y),(x+5,y),(x+5,y+5),(x,y+5))]
            for tri in ((a,b,c),(a,c,d)):
                cut = shape.intersection(Polygon(tri))
                for face in get_parts(constrained_delaunay_triangles(cut)):
                    if face.area < .000004:
                        continue
                    ring = positive(list(face.exterior.coords)[:-1])
                    part.face(color, *((*q, f.grade(q)+(lift(q) if callable(lift) else lift)) for q in ring))
                    area += face.area
    assert abs(area-shape.area)<.0001, (part.name,area,shape.area)


def skirt(f, part, shape, lift, color="Border"):
    for poly in get_parts(shape):
        for n,edge in enumerate([poly.exterior, *poly.interiors]):
            ring = positive(list(edge.coords)[:-1])
            if n:
                ring.reverse()
            for a,b in pairs(ring):
                cuts = f.breaks(a,b)
                for i,j in zip(cuts,cuts[1:]):
                    u,v = blend(a,b,i),blend(a,b,j)
                    if dist(u,v)<.0001:
                        continue
                    h,k = f.grade(u),f.grade(v)
                    part.face(color,(*u,h-.04),(*v,k-.04),(*v,k+lift(v)),(*u,h+lift(u)))


def strip(line, width):
    # Match the tile renderer's square ends and 9% overlap at each join.
    segments = []
    for a,b in zip(line,line[1:]):
        u = unit(a,b)
        segments.append(LineString([shift(a,u,-.09*width),shift(b,u,.09*width)])
                        .buffer(width/2,cap_style="flat"))
    return union_all(segments)


def court(f):
    # naosplayita-0: block paving and yellow stall divisions. The layout
    # is an estimate. Preserve the through lane and its open turning end.
    # Match the retained 4 m tile strip, including its 9% end extensions.
    key = "w1313376577"
    line = [f.local(q) for q in f.e.way(key)]
    width = PLAN["widths"][key]
    assert width == 4
    retained = strip(line,width)
    # One continuous pad behind the existing kerbs. The north lobby opens
    # directly onto the kerb gap, clear of the corner post and bollards.
    perimeter = Polygon([(.87,-4.8),(49.95,-4.8),(53.05,-.85),(53.05,1.21),(40.64,1.21),
                         (40.64,7.31),(41.86,7.31),(41.86,12.16),(12.64,12.16),
                         (12.64,1.47),(.87,1.47)])
    pad = perimeter.difference(retained)
    ramp = pad.intersection(box(0,-5,54,-.85))
    flat = pad.difference(ramp)
    def offset(q):
        return .38+.35*min(q[1]+.85,0)/3.95
    stalls = box(20.05,-.85,38.05,4.48)
    assert pad.covers(stalls)
    p = f.part("228 | Court and lobby landing",2)
    paving(f,p,flat.difference(stalls),"Landing",.38)
    paving(f,p,stalls,"Setts",.38)
    paving(f,p,ramp,"Apron",offset)
    skirt(f,p,flat.union(ramp),offset)
    m = f.part("Mid 228 | Parking divisions",2)
    for i in range(7):
        x = 21.04+2.65*i
        paving(f,m,box(x,-.64,x+.092,4.31),"Ochre",.391)
    # Narrow cross-laid edging, visible joints only at walking distance.
    paver_edge(f,m,20.05,38.05,4.32,.38)


def paver_edge(f, part, start, end, y, lift):
    paving(f,part,box(start,y,end,y+.15),"Border",lift+.008)
    joints = f.part("Near "+f.key[-3:]+" | Edge setts")
    count = round((end-start)/.28)
    pitch = (end-start)/count
    for i in range(count):
        a = start+i*pitch
        paving(f,joints,box(a+.008,y+.006,a+pitch-.008,y+.144),"Setts",lift+.013)


def backing(f):
    # The tile's low-resolution mask can cut through the strip between
    # foundations and sand. Meet the adjacent finish at its actual inset
    # (0.45 m, 2 m around roofs, 1.3 m around the pool). No waterward fill.
    beach = [f.local(q) for q in f.e.way("w550968343")]
    pool = Polygon([f.local(q) for q in f.e.way("w383278369")])
    roofs = [Polygon([f.local(q) for q in f.e.way(k)]).buffer(2) for k in REVISIONS]
    sand = Polygon(beach).buffer(-.45).difference(union_all([*roofs,pool.buffer(1.3)]))
    edge = LineString(beach[8:21])
    bank = edge.buffer(-3.2,single_sided=True,join_style="mitre")
    seam = edge.buffer(1.6,single_sided=True,join_style="mitre").intersection(Polygon(beach))
    dry = bank.union(seam).difference(sand).difference(pool)
    assert dry.intersection(sand).area < .0001 and dry.intersection(pool).area < .0001
    p = f.part("228 | Landward foundation returns")
    paving(f,p,dry,"Bed",.028)
    skirt(f,p,dry,lambda q:.028)


class Elevation:
    """A cut wall. Each opening has a back, jamb returns, head and sill."""
    def __init__(self, f, a, b, label, group=None, secondary=False):
        self.f, self.a, self.length = f, a, dist(a, b)
        self.u = unit(a, b)
        self.v = left(self.u)
        self.back = f.part(label+" | core", group) if secondary else None
        self.shell = f.part(("Mid " if secondary else "")+label, group)
        self.frame = f.part("Mid "+label+" | frames", group)
        self.trim = f.part("Near "+label+" | hardware", group)
        self.parts = self.shell, self.frame, self.trim

    def xy(self, x, y=0):
        return shift(shift(self.a, self.u, x), self.v, y)

    def grade(self, x, y=0):
        # Hotel lips sit 7 mm above the raised 380 mm landing. Keep
        # the other foundations at grade.
        return self.f.grade(self.xy(x, y)) + (.35 if self.f.key == HOTEL and not self.back else 0)

    def finish(self):
        for p in (*self.parts, *([self.back] if self.back else [])):
            p.points = [(*self.xy(x, y), z) for x, y, z in p.points]

    def panel(self, mat, l, r, bottom, top):
        if bottom is not None:
            wall(self.shell, mat, (l, 0), (r, 0), bottom, top)
            return
        xs = [l+(r-l)*t for t in self.f.breaks(self.xy(l), self.xy(r))]
        for x, y in zip(xs, xs[1:]):
            if y-x < .00001:
                continue
            u, v = self.grade(x)-.068, self.grade(y)-.068
            assert max(u, v) < top
            self.shell.face(mat, (x, 0, u), (y, 0, v), (y, 0, top), (x, 0, top))

    def row(self, mat, bottom, top, openings):
        # At distance retain the plaster core on the unseen returns. At
        # closer levels the full outer leaf wraps each recessed opening.
        if self.back:
            assert all(style!="Door" for *_,style in openings)
            d = .255
            # Bevel the corners so no hidden cheek coincides with the
            # adjacent facade. Keep the foundation on the same triangles.
            path = [(0,0),(.18,d),(self.length-.18,d),(self.length,0)]
            for a,b in zip(path,path[1:]):
                if bottom is not None:
                    wall(self.back, mat, a,b,bottom,top)
                    continue
                cuts = self.f.breaks(self.xy(*a),self.xy(*b))
                for u,v in zip(cuts,cuts[1:]):
                    l,r = blend(a,b,u), blend(a,b,v)
                    if dist(l,r) > .00001:
                        self.back.face(mat, (*l,self.grade(*l)-.08), (*r,self.grade(*r)-.08),
                                       (*r,top), (*l,top))
        x = 0
        for l, r, sill, head, style in openings:
            assert x < l < r < self.length and head < top
            self.panel(mat, x, l, bottom, top)
            self.panel(mat, l, r, head, top)
            if sill is None:
                # Short threshold follows the local crossfall right through
                # both jambs. No apron beyond the covered property edge.
                sill = max(self.grade(u,.42) for u in (l,(l+r)/2,r))+.037
            else:
                self.panel(mat, l, r, bottom, sill)
            self.opening(l, r, sill, head, style, bottom)
            x = r
        self.panel(mat, x, self.length, bottom, top)

    def opening(self, l, r, s, h, style, bottom):
        p, m, t = self.parts
        door = style == "Door"
        d = .42 if door else .205
        assert h > s+.35
        wall(p, style, (l, d), (r, d), s, h)
        for x, reverse in ((l,False),(r,True)):
            z = s
            if door:
                u = self.grade(x,-.21)+.037
                z = u+(s-u)*.21/(d+.21)
            jamb = [(x,0,z),(x,d,s),(x,d,h),(x,0,h)]
            p.face("Reveal", *(jamb[::-1] if reverse else jamb))
        p.face("Under tile", (l, 0, h), (l, d, h), (r, d, h), (r, 0, h))
        if door and bottom is None:
            # Fit both outer corners, returning to a level door leaf.
            xs = [l+(r-l)*a for a in self.f.breaks(self.xy(l,-.21), self.xy(r,-.21))]
            for a, b in zip(xs, xs[1:]):
                if b-a < .00001:
                    continue
                u, v = self.grade(a,-.21)+.037, self.grade(b,-.21)+.037
                assert max(abs(u-s), abs(v-s)) < .18
                A, B, C, D = (a,-.21,u), (b,-.21,v), (b,d,s), (a,d,s)
                p.face("Salt", A, B, C)
                p.face("Salt", A, C, D)
                p.face("Floor", (a,-.21,u-.105), (b,-.21,v-.105), B, A)
            for a, rev in ((l, False), (r, True)):
                u = self.grade(a,-.21)+.037
                side = [(a,-.21,u-.106), (a,-.21,u), (a,d,s), (a,d,s-.106)]
                p.face("Floor", *(side[::-1] if rev else side))
        else:
            p.face("Floor", (l, 0, s), (r, 0, s), (r, d, s), (l, d, s))
        # Recessed anodised casements, contrasting transoms and pulls.
        count = max(1, round((r-l)/1.16))
        for i in range(count+1):
            x = l+.025+(r-l-.05)*i/count
            # Three visible faces only. The outermost edges tuck into plaster.
            a, b = (x-.033,d-.087), (x+.033,d-.087)
            wall(m if 0<i<count else t,"Ironwork",a,b,s,h)
            if i:
                wall(t,"Patina",(a[0],d),a,s,h)
            if i<count:
                wall(t,"Patina",b,(b[0],d),s,h)
        if h-s > 1.65:
            t.box("Patina", l+.003, r-.003, d-.102, d-.009, h-.43, h-.37)
        if door:
            for x in (((l+r)/2-.115, (l+r)/2+.115) if count>1 else (r-.18,)):
                tube(t, "Tin", (x,d-.146,s+.76), (x,d-.146,s+1.33), .023)
                for z in (s+.81,s+1.28):
                    tube(t, "Tin", (x,d-.146,z), (x,d+.024,z), .019)
        else:
            t.box("Salt", l-.066, r+.066, -.086, .056, s-.082, s+.006)


def courses(t, a, b, c, color, count):
    """A short projecting toe and a shaded return on each tile course.
    Work within the two original triangles so the run meets the skew hips."""
    def point(start, end, fraction, lift):
        x,y,z = blend(start,end,fraction)
        return (x,y,z+lift)
    # One edge is horizontal. Traverse it in the direction of the eave.
    if a[2] == b[2]:
        l,r = (a,c),(b,c)
    else:
        l,r = (a,c),(a,b)
    for j in range(count):
        h = j/count
        if not j and l[0] == r[0]:
            continue
        front = [point(*edge,h,.034) for edge in (l,r)]
        toe = [point(*edge,h,0) for edge in (l,r)]
        back = [point(*edge,h+.32/count,0) for edge in (l,r)]
        t.face("Lip",*toe,*front[::-1])
        t.face(color,*front,*back[::-1])


def hip(f, title, ring, peaks, z, rise, mat="Kiln", shade="Copper wash",
        soffit="Eaves", depth=.19, ribs=False):
    """One ridge station per eave vertex. Hip triangles share radial seams.
    Use two explicit triangles where the measured eaves are slightly skew."""
    p, m, t = f.part(title), f.part("Mid "+title+" | hips"), f.part("Near "+title+" | pans")
    assert Polygon(ring).exterior.is_ccw
    p.face(soffit, *((*v, z-depth) for v in reversed(ring)))
    ridge = set()
    for i, ((a,b),(c,d)) in enumerate(zip(pairs(ring),pairs(peaks))):
        A, B, C, D = (*a,z), (*b,z), (*c,z+rise), (*d,z+rise)
        if ribs:
            wall(p, "Coffee", a, b, z-depth, z)
        else:
            wall(p, soffit, a, b, z-depth, z-.057)
            wall(p, "Fold", a, b, z-.057, z)
        for face in ([(a,b,d),(a,d,c)] if c!=d else [(a,b,d)]):
            facet = Polygon(face)
            assert facet.exterior.is_ccw
            f.covers.append(facet)
        color = mat if c != d else shade
        p.face(color, A, B, D)
        if c != d:
            p.face(color, A, D, C)
            key = tuple(sorted((C,D)))
            if key not in ridge:
                tube(p, "Barrel", C, D, .071 if not ridge else .066, 4)
                ridge.add(key)
        tube(m, "Barrel", blend(A,C,.022), C, .059, 5)
        if ribs:
            count = ceil(rise/.135)
            courses(t,A,B,D,color,count)
            if c != d:
                courses(t,A,D,C,color,count)
        if ribs and c != d:
            # Individual raised barrel ribs down the visible roof pitch.
            n = ceil(dist(c,d)/.32)
            for j in range(1,n):
                q = blend(C,D,j/n)
                axis = unit(c,d)
                u = sum((x-y)*w for x,y,w in zip(q,a,axis))
                v = sum((x-y)*w for x,y,w in zip(b,a,axis))
                if .01 < u/v < .99:
                    tube(t, "Barrel", blend(A,B,u/v), q, .054, 5)


def lean(p, t, x, r, y, back, z, high, color, border, n=0, depth=.115):
    """Sloped independent canopy with a visible soffit."""
    top = [(x,y,z), (r,y,z), (r,back,high), (x,back,high)]
    underside = [(a,b,c-depth) for a,b,c in top]
    p.face(color, *top)
    p.face("Reveal", *underside[::-1])
    for (a,b),(c,d) in zip(pairs(underside),pairs(top)):
        p.face(border, a,b,d,c)
    for i in range(1,n):
        a = x+(r-x)*i/n
        tube(t, color if color=="Sheet" else "Barrel", (a,y,z), (a,back,high), .034, 4)


def light(p, x, y, h):
    p.box("Ironwork", x-.095, x+.095, y-.11, y+.016, h-.226, h+.225)
    p.box("Lamp", x-.063, x+.063, y-.18, y-.08, h-.144, h+.14)
    p.box("Patina", x-.11, x+.11, y-.211, y-.054, h+.12, h+.17)


def balcony(f, path, z, title):
    """A continuous open gallery with diamond infill and returned handrails."""
    slab = f.part(title, 2)
    m = f.part("Mid "+title+" | top rails", 2)
    t = f.part("Near "+title+" | wrought diamonds", 2)
    # A mitred strip, closed against the plaster at its inner edge.
    inside = []
    normals = [left(unit(a,b)) for a,b in zip(path, path[1:])]
    for i, a in enumerate(path):
        n = normals[max(i-1,0)]
        b = normals[min(i,len(normals)-1)]
        offset = 1.62/(1+sum(u*v for u,v in zip(n,b)))
        inside.append(shift(shift(a,n,offset),b,offset))
    outline = path+inside[::-1]
    assert Polygon(outline).is_valid and Polygon(outline).exterior.is_ccw
    slab.face("Eaves", *((*q,z-.265) for q in outline[::-1]))
    slab.face("Floor", *((*q,z) for q in outline))
    for a,b in pairs(outline):
        wall(slab, "Guava", a, b, z-.265, z)
    for i,(a,b) in enumerate(zip(path,path[1:])):
        length = dist(a,b)
        n = ceil(length/1.92)
        u, v = unit(a,b), normals[i]
        def rail(x, h, d=.078):
            return (*shift(shift(a,u,x),v,d),z+h)
        if i and sum(x*y for x,y in zip(u,normals[i-1])) < 0:
            # Inside elbows need a return across the inset on both axes.
            for h,r,part in ((1.02,.046,m),(.14,.026,t)):
                tube(part,"Ironwork",rail(-.078,h,-.04),rail(.04,h),r,5)
            tube(m,"Ironwork",rail(.08,-.012),rail(.08,1.02),.039,4)
        tube(m, "Ironwork", rail(.04,1.02), rail(length-.04,1.02), .046, 5)
        tube(t, "Ironwork", rail(.05,.14), rail(length-.05,.14), .026, 4)
        for j in range(n+1):
            x = .08+(length-.16)*j/n
            if j or not i:
                tube(m if j%2==0 or j==n else t, "Ironwork", rail(x,-.012), rail(x,1.02), .039, 4)
            if j == n:
                continue
            w = (length-.16)/n
            diamond = [rail(x,.58), rail(x+w*.5,.14), rail(x+w,.58), rail(x+w*.5,1.02)]
            for q,r in pairs(diamond):
                tube(t, "Ironwork", q,r,.019,4)
            for k in (.19,.81):
                tube(t, "Ironwork", rail(x+k*w,.14,.092), rail(x+k*w,1.02,.092), .016,4)
            if j%2 == 0:
                pos = rail(x+w*.5,-.278,.69)
                pole(t, "Lamp", *pos[:2], .083, z-.284, z-.25)
        for x in ([.08] if i==0 else [])+([length-.08] if i==len(path)-2 else []):
            tube(m,"Ironwork",rail(x,1.02),rail(x,1.02,1.53),.038,5)
            tube(t,"Ironwork",rail(x,.14),rail(x,.14,1.52),.021,4)
            for back in (.46,.86,1.21):
                tube(t,"Ironwork",rail(x,-.01,back),rail(x,1.02,back),.021,4)
        # White joists return from the fascia into the supporting wall.
        for j in range(1,ceil(length/3.85)):
            x = length*j/ceil(length/3.85)
            tube(t, "Eaves", rail(x,-.322,.083), rail(x,-.322,1.595), .121,4)


def hotel(e):
    f = Site(e,HOTEL,1,0,1)
    court(f)
    backing(f)
    # naosplayita-0 faces the inner court. naosranchito-1 shows the
    # corner shopfront, cream soffits and the cantilever over the turn.
    a,b,c,d = (7.3,6.95),(7.3,17.35),(46.98,17.35),(46.98,6.76)
    hip(f, "228 | Three joined shallow hips", f.ring, [a,a,b,c,d,d,c,b],
        12.22,1.36,"Copper wash","Under tile",depth=.235)
    shell = [(.87,1.46),(12.65,1.46),(12.65,12.15),(41.85,12.15),
             (41.85,7.3),(40.65,7.3),(40.65,1.2),(53.05,1.2),
             (53.05,23.5),(.87,23.5)]
    # Blanked stair mass on the southern return, with narrow landings.
    # The service spur grazes both OSM eave corners at street level.
    floors = (5.63,8.83,11.985)
    for i,(p,q) in enumerate(pairs(shell)):
        side = Elevation(f,p,q,"228 | "+(
            "Punta Culebra glass", "Corner lobby", "Court arcade", "Gallery return",
            "Stair cheek", "Stair landings", "South wing", "South rooms",
            "Marina elevation", "North rooms")[i], 2 if i in (1,2,3) else 1,secondary=i>=7)
        w = side.length
        color = "Paprika" if i in (3,4,5) else "Cinnamon" if i in (1,2,6,8) else "Copper wash"
        doors = {
            0: [(1.16,3.6), (4.03,6.6), (7.15,9.27), (9.64,11.46)],
            1: [(.44,2.6), (2.92,4.38), (5.86,8.12), (8.68,10.15)],
            2: [(.56,3.16), (3.6,5.93), (6.48,8.1), (9.88,12.18),
                (12.74,15.31), (16.36,18.64), (19.21,21.73), (24.45,26.03), (26.57,28.52)],
            3: [(1.11,3.31)], 5: [(1.1,1.79)],
            6: [(4.67,6.55),(7.21,9.07),(9.47,11.54)]
        }.get(i,[])
        entries = {(1,0),(2,2),(2,7),(6,0)}
        openings = []
        for j,(l,r) in enumerate(doors):
            door = (i,j) in entries
            s = None if door else max(side.grade(l),side.grade(r)) + (.87 if i==5 else .22)
            head = min(5.18,side.grade((l+r)/2)+3.03)
            openings.append((l,r,s,head,"Door" if door else ("Bay","Sea glass","Shade glass")[j%3]))
            if door:
                light(side.trim, l-.18, 0, side.grade(l)+2.23)
        if i >= 7:
            count = (5,11,5)[i-7]
            for j in range(count):
                x = w*(j+.5)/count
                openings.append((x-1.13,x+1.13,side.grade(x)+.8,4.12,"Bay"))
        side.row(color, None, floors[0], openings)
        for level,(lo,hi) in enumerate(zip(floors,floors[1:])):
            bays = []
            if i == 5:
                bays = [(1.33,1.94,lo+1.25,lo+2.51,"Shade glass")]
            elif i != 4:
                count = (3,3,8,1,0,0,3,5,12,5)[i]
                for j in range(count):
                    center = (j+.5)*w/count
                    if i==6 and j==0:
                        continue
                    tall = i < 7 and (j%3 != 1 or i==1)
                    width = 1.06 if tall else 1.83
                    if i==2 and j in (3,4):
                        width = 2.23
                    bays.append((center-width/2,center+width/2,lo+(.046 if tall else .68),
                                 lo+2.46,"Shade glass" if tall else ("Bay","Sea glass")[level]))
            side.row(color,lo,hi,bays)
        side.finish()
    gallery = [(.91,.17),(13.98,.17),(13.98,10.71),(40.48,10.71),(40.48,7.33)]
    for level,z in enumerate(floors[:2], 2):
        balcony(f,gallery,z,f"228 | Court walk L{level}")
        balcony(f,[(40.68,.018),(53.02,.018)],z,f"228 | End walk L{level}")
    # Slim rust coloured posts brace the north glass corner and long span.
    posts = f.part("228 | Gallery columns",2)
    trim = f.part("Near 228 | Column shoes and soffit lights",2)
    for x,y in [(1.35,.51),(7.73,.51),(13.42,.51),(13.06,6.78),
                (21.79,11.47),(28.51,11.47),(35.82,11.47),(51.96,.44)]:
        z = f.grade((x,y))
        posts.box("Copper wash",x-.145,x+.145,y-.15,y+.15,z-.095,5.44)
        trim.box("Paprika",x-.187,x+.187,y-.186,y+.186,z-.085,z+.69)
    for a,b in zip(gallery,gallery[1:]):
        for j in range(ceil(dist(a,b)/2)):
            x,y = shift(blend(a,b,(j+.5)/ceil(dist(a,b)/2)),left(unit(a,b)),.36)
            pole(trim,"Patina",x,y,.091,11.943,12.011)
            pole(trim,"Lamp",x,y,.069,11.937,11.963)
    f.finish()


def palapa(e):
    # naosplayita-1 and naosranchito-0. The twelve sides come from the
    # plan. The deep swept straw skirt obscures most of the lower wall.
    f = Site(e,PALAPA,3,3,2)
    ring = positive(f.ring)
    center = tuple(Polygon(ring).centroid.coords[0])
    p = f.part("202 | Thatch and deep rolled eave")
    m = f.part("Mid 202 | Perimeter posts and finial")
    t = f.part("Near 202 | Split bundles and rafters")
    top = 12.26
    def course(scale,h):
        return [(*blend(center,v,scale),h) for v in ring]
    eave = course(1,6.52)
    shoulder = course(.82,7.26)
    crown = course(.043,top-.21)
    p.face("Coffee", *course(1,6.16)[::-1])
    for i,(a,b) in enumerate(pairs(ring)):
        j = (i+1)%len(ring)
        f.covers.append(Polygon([a,b,center]))
        wall(p,"Deep straw",a,b,6.16,6.52)
        p.face("Ash" if i%3==0 else "Dry palm",eave[i],eave[j],shoulder[j],shoulder[i])
        p.face(("Dry palm","Fibre","Dry palm","Dry palm")[i%4],
               shoulder[i],shoulder[j],crown[j],crown[i])
        p.face("Buff",crown[i],crown[j],(*center,top))
        for k in range(10):
            q,r = blend(a,b,k/10),blend(a,b,(k+1)/10)
            v = blend(center,blend(q,r,.4),1.018)
            t.face(("Ash","Deep straw","Dry palm")[(i+k)%3],
                   (*q,6.48),(*v,6.02+.034*((k*3+i)%5)),(*r,6.48))
            if k%2:
                foot = blend(eave[i],eave[j],(k+.23)/10)
                tube(t,"Ash",foot,(*blend(foot,(*center,6.52),.17)[:2],7.227),.032,4)
        # Thin overlapping strips catch light at the breaks in the thatch.
        for k in range(1,6):
            lo,hi = (k-.06)/6,k/6
            u,v = blend(shoulder[i],crown[i],lo),blend(shoulder[j],crown[j],lo)
            t.face("Fibre",(*u[:2],u[2]+.036),(*v[:2],v[2]+.036),
                   blend(shoulder[j],crown[j],hi),blend(shoulder[i],crown[i],hi))
    pole(m,"Coffee",*center,.067,top-.19,top+.21)
    wall_ring = [blend(center,q,.823) for q in ring]
    paving(f,p,Polygon(ring,[wall_ring]),"Apron")
    for i,(a,b) in enumerate(pairs(wall_ring)):
        side = Elevation(f,a,b,f"202 | Facet {i+1:02d}",secondary=i<4 or i>9)
        w = side.length
        if i == 5:
            slots = [(.51,w-.51,None,5.93,"Door")]
        elif i in (6,7,8,9):
            slots = [(.56,w-.56,side.grade(w/2)+.44,side.grade(w/2)+.97,"Shade glass")]
            for j in range(3):
                z = slots[0][2]+.11+j*.145
                side.trim.box("Coffee",.54,w-.54,-.02,.11,z,z+.051)
        else:
            slots = [(.39,w-.39,side.grade(w/2)+.93,5.75,"Bay")]
        side.row("Paprika",None,6.16,slots)
        side.finish()
        x,y = blend(center,ring[i],.93)
        pole(m,"Coffee",x,y,.117,f.grade((x,y))-.12,6.19,6)
        tube(t,"Coffee",(x,y,5.72),(*a,6.16),.069)
    f.finish()


def grille(p, trim, x, r, y, low, high):
    """Diamond battens terminate inside the rails of each white gate."""
    for a in (x,r):
        p.box("Ivory rail",a-.042,a+.042,y-.058,y+.044,low-.02,high+.018)
    for h in (low,high):
        p.box("Ivory rail",x-.016,r+.016,y-.066,y+.052,h-.041,h+.041)
    width, height = r-x, high-low
    for slope in (-1.36,1.36):
        dy = y+.02 if slope>0 else y-.02
        for i in range(-ceil(width/.42),ceil((height/1.36+width)/.42)+1):
            # Intersect the infinite batten with the actual opening.
            u = i*.42
            v = u+height/slope
            a,b = max(0,min(u,v)),min(width,max(u,v))
            if b-a>.04:
                tube(trim,"Ivory rail",(x+a,dy,low+(a-u)*slope),
                     (x+b,dy,low+(b-u)*slope),.021,4)


def condenser(p, t, x, y, z):
    p.box("Tin",x-.56,x+.56,y-.49,y+.031,z,z+.72)
    p.box("Eaves",x-.66,x+.66,y-.55,y+.085,z-.12,z+.022)
    tube(t,"Patina",(x-.119,y-.48,z+.364),(x-.119,y-.53,z+.364),.304,12)
    t.face("Ironwork", *((x-.119+.30*cos(i*tau/12),y-.53,z+.364+.30*sin(i*tau/12))
                         for i in range(12)))
    for i in range(-3,4):
        w = (.30**2-(i*.079)**2)**.5
        tube(t,"Tin",(x-.119-w-.037,y-.537,z+.364+i*.079),
             (x-.119+w+.037,y-.537,z+.364+i*.079),.012,4)


def service(e):
    # The stepped ring is tagged "Hotel". Its position fits the tiled
    # service elevation beside the round roof. No operator inferred here.
    f = Site(e,SERVICE,4,0,7)
    # The two views beside the round roof show striped paving, yellow
    # edging and a gap at the service door. Bay count and depth estimated.
    base = f.part("233 | Service paving")
    lines = f.part("Mid 233 | Stall paint and kerb")
    paving(f,base,box(.15,-.72,39.14,1.24),"Apron")
    paving(f,base,box(.15,-5.83,16.15,-.72),"Setts")
    paver_edge(f,lines,.15,16.15,-5.83,.031)
    for x in (1.08,3.79,6.5,9.21,11.92,14.63):
        paving(f,lines,box(x,-5.62,x+.085,-.79),"Ochre",.042)
    for l,r in ((.18,3.22),(5.21,14.83)):
        kerb = box(l,-.72,r,-.54)
        paving(f,lines,kerb,"Ochre",.152)
        skirt(f,lines,kerb,lambda q:.152,"Ochre")
    q = f.ring
    split = (q[2][0],0.)
    a,b = (4.51,5.47),(15.96,5.47)
    hip(f,"233 | Low tiled run",[q[0],split,q[2],q[1]],[a,b,b,a],
        7.21,1.91,"Kiln","Copper wash","Reveal",ribs=True)
    a,b,c = (25.3,7.69),(31.86,7.69),(35.93,4.03)
    hip(f,"233 | Raised return",[split,(31.86,0.),q[7],q[6],q[5],q[4],q[3],q[2]],
        [a,b,c,c,b,b,a,a],7.57,2.35,"Copper wash","Kiln","Reveal",ribs=True)
    # Close the vertical step at the junction. The narrow neck at q[2]
    # and the 3 m dogleg behind the southern hip remain distinct.
    wall(f.part("233 | Clerestory return"),"Paprika",q[2],split,7.21,7.38)
    ring = [(.61,1.24),(19.98,1.24),(39.14,1.24),(39.14,7.56),
            (36.22,7.56),(36.22,14.99),(20.61,14.99),(20.61,10.31),
            (19.98,10.31),(.61,10.31)]
    for i,(a,b) in enumerate(pairs(ring)):
        s = Elevation(f,a,b,f"233 | Return {i+1:02d}",secondary=i in (2,4,5,8,9))
        slots = []
        if i==0:
            slots = [(2.95,4.03,None,5.92,"Door"),(6.41,13.86,3.526,6.19,"Shade glass")]
        elif i==1:
            slots = [(1.94,4.6,None,6.14,"Door"),(5.15,7.46,3.71,6.13,"Bay"),
                     (9.28,12.46,3.65,6.11,"Bay"),(15.45,17.04,4.17,5.67,"Shade glass")]
        elif i in (5,8):
            for j in range(4):
                x = s.length*(j+.5)/4
                slots.append((x-.88,x+.88,4.04,5.76,"Bay"))
        elif i in (2,4,9):
            slots = [(1.46,3.28,4.23,5.74,"Shade glass")]
        s.row("Paprika" if i in (0,9) else "Cinnamon",None,7.02 if i in (0,8,9) else 7.38,slots)
        s.finish()
    p = f.part("233 | Service hood and gallery shade")
    m = f.part("Mid 233 | Security gate and exhausts")
    t = f.part("Near 233 | Lattice and corrugations")
    lean(p,t,3.36,15.07,.045,1.27,6.39,6.99,"Sheet","Fold",59,.046)
    m.box("Paprika",6.947,14.533,.968,1.302,3.292,3.512)
    m.box("Ivory rail",6.978,14.491,1.034,1.348,6.125,6.251)
    for i in range(3):
        grille(m,t,7.09+2.46*i,9.45+2.46*i,1.12,3.518,6.16)
    lean(p,t,20.83,33.97,.057,1.29,6.48,7.31,"Sheet","Fold",64,.046)
    # Pitch the bearing to the underside of the thin metal, including
    # both corners of each post. Keep the beam below the exposed skin.
    def seat(q):
        return (*q,6.48+(q[1]-.057)*.83/1.233-.042)
    beam = [(20.9,.18),(33.9,.18),(33.9,.36),(20.9,.36)]
    for a,b in pairs(beam):
        p.face("Coffee",(*a,6.36),(*b,6.36),seat(b),seat(a))
    p.face("Coffee",*((*q,6.36) for q in reversed(beam)))
    for x in (20.98,25.01,28.43,33.81):
        pole(p,"Coffee",x,.27,.09,f.grade((x,.27))-.09,6.45,6)
    for x in (21.31,28.14,35.11):
        light(t,x,1.24,5.42)
    # Ladder, short flue stacks, condenser and recessed service cabinet.
    for x in (6.16,6.91):
        tube(t,"Ironwork",(x,-.104,3.69),(x,-.104,9.51),.038)
        for z in (3.86,6.02,7.92):
            tube(t,"Ironwork",(x,-.104,z),(x,1.48 if z<7 else 2.35,z),.032)
    for j in range(16):
        z = 3.91+j*.317
        tube(t,"Patina",(6.16,-.104,z),(6.91,-.104,z),.025)
    for x,y,r in ((5.41,2.14,.34),(7.71,1.94,.25)):
        pole(m,"Patina",x,y,r*.8,7.48,8.71)
        pole(m,"Tin",x,y,r,8.57,9.07)
        pole(t,"Ironwork",x,y,r+.038,9.06,9.11)
    m.box("Patina",12.16,12.96,.71,1.53,7.16,8.56)
    t.box("Ironwork",12.24,12.88,.665,.73,7.81,8.49)
    # Small circular vent to the left of the hood (naosplayita-1).
    vent = [(2.748+.312*cos(i*tau/16),1.183,6.516+.312*sin(i*tau/16)) for i in range(16)]
    tube(m,"Patina",(2.748,1.26,6.516),(2.748,1.183,6.516),.312,16)
    m.face("Ironwork",*vent)
    for a,b in pairs(vent):
        tube(t,"Tin",a,b,.025,4)
    for j in range(-2,3):
        w = (.312**2-(j*.098)**2)**.5
        h = 6.516+j*.098
        tube(t,"Patina",(2.748-w,1.173,h),(2.748+w,1.173,h),.024,4)
    condenser(m,t,17.52,1.24,6.14)
    m.box("Eaves",.91,3.19,.21,1.15,3.59,4.97)
    m.box("Patina",1.02,3.07,.32,1.068,3.19,3.64)
    for j in range(2):
        for k in range(2):
            x,z = 1.16+j*1.01,3.72+k*.579
            t.box("Navy",x,x+.838,.164,.24,z,z+.486)
            for row in range(4):
                h = z+.092+row*.085
                t.box("Patina",x+.046,x+.79,.145,.19,h,h+.026)
    for x in (3.39,4.94):
        pole(t,"Ochre",x,-.08,.071,f.grade((x,-.08))-.08,4.21)
    f.finish()


def surrey(f):
    """naosbici-0. One unbranded four-wheel hire cycle on the shaded apron."""
    p = f.part("Near 651 | Blue surrey chassis and steering")
    t = f.part("Near 651 | Tyres, plated spokes and hubs")
    m = f.part("Near 651 | Scalloped canvas top")
    for x in (2.36,4.04):
        tube(p,"Patina",(x,.98,.323),(x,2.12,.323),.046)
        for y in (1.01,2.09):
            z = f.grade((x,y))
            assert abs(z) < .0001
            # Extrude an annulus in the vertical wheel plane, keeping an
            # open centre between the rim and the axle. Bottom at grade.
            def rim(i,r,v):
                angle = tau*i/16
                return (x+r*sin(angle),y+v,z+.323-r*cos(angle))
            for i in range(16):
                for radius,inner,color in ((.323,.266,"Rubber"),(.266,.243,"Tin")):
                    w = .041 if color=="Rubber" else .027
                    for s in (-1,1):
                        side = [rim(i,radius,s*w),rim(i+1,radius,s*w),
                                rim(i+1,inner,s*w),rim(i,inner,s*w)]
                        t.face(color,*(side if s<0 else side[::-1]))
                for r,w,v,color in ((.323,-.041,.041,"Rubber"),(.266,.041,.027,"Rubber"),
                                    (.266,-.027,-.041,"Rubber"),(.243,.027,-.027,"Tin")):
                    t.face(color,rim(i,r,w),rim(i,r,v),rim(i+1,r,v),rim(i+1,r,w))
                if i%2==0:
                    tube(t,"Tin",(x,y,z+.323),rim(i,.25,.006),.009,4)
    for y in (1.16,1.94):
        line = [(2.06,y,.47),(2.39,y,.32),(3.06,y,.265),(3.75,y,.273),
                (4.04,y,.33),(3.79,y,.95)]
        for a,b in zip(line,line[1:]):
            tube(p,"Azure",a,b,.046)
        tube(p,"Azure",(2.31,y,.34),(2.62,y,.692),.046)
        tube(p,"Azure",(2.96,y,.295),(2.62,y,.692),.039)
        tube(p,"Tin",(2.32,y,.368),(2.27,y,1.79),.025)
        tube(p,"Tin",(3.82,y,.853),(3.99,y,1.79),.026)
        tube(p,"Azure",(2.26,y,.91),(2.89,y,.91),.031)
        tube(p,"Azure",(2.89,y,.91),(2.91,y,.338),.028)
    p.box("Navy",2.32,2.86,1.106,1.994,.663,.762)
    p.box("Navy",2.267,2.398,1.123,1.977,.728,1.131)
    p.box("Ironwork",3.08,3.62,1.11,1.99,.258,.325)
    tube(p,"Azure",(3.79,1.16,.95),(3.79,1.94,.95),.042)
    tube(p,"Patina",(4.04,1.32,.323),(3.31,1.32,1.03),.033)
    wheel = [(3.31+.14*cos(i*tau/12),1.32+.177*sin(i*tau/12),
              1.03+.117*cos(i*tau/12)) for i in range(12)]
    for a,b in pairs(wheel):
        tube(p,"Rubber",a,b,.021,5)
    for q in wheel[::4]:
        tube(p,"Tin",q,(3.31,1.32,1.03),.013,4)
    for y in (1.26,1.83):
        tube(p,"Tin",(3.24,y,.301),(3.18,y,.52),.023)
        p.box("Rubber",3.12,3.24,y-.086,y+.086,.493,.543)
    m.box("Canvas",2.04,4.18,.926,2.174,1.748,1.813)
    for j in range(8):
        x = 2.04+.2675*j
        color = "Coral" if j%2 else "Canvas"
        for y,sign in ((.926,-1),(2.174,1)):
            trim = [(x,y,1.753),(x+.052,y+sign*.02,1.641),(x+.21,y+sign*.02,1.641),
                    (x+.2675,y,1.753)]
            m.face(color,*(trim if sign<0 else trim[::-1]))
    for part in (p,t,m):
        part.points = [(x,y,z+.031) for x,y,z in part.points]


def shop(e, key):
    # Separate exact covers, including both small rear knots on 225 and
    # the diagonal clipped corner on 652. Neither wall crosses the seam.
    long, hire = key==LONG, key==BIKE
    group = 5 if long else 6 if hire else 7
    f = Site(e,key,group,2 if long else 1,1 if long else 0)
    q = f.ring
    label = key[-3:]
    if long:
        a,b = (4.21,6.78),(26.57,6.78)
        ring = [q[i] for i in (2,1,0,5,4,3)]
        peaks = [a,b,b,b,b,a]
        z,ridge = 4.13,6.36
        walls = [(.49,2.71),(30.74,2.71),(30.74,12.96),(.49,12.96)]
        openings = [(.56,3.44),(4.05,6.85),(7.58,9.76),(10.33,13.17),
                    (14.23,16.54),(17.24,20.1),(20.64,23.51),(24.08,26.19),(26.82,29.73)]
        doors = (2,7)
        posts = (1.03,4.27,7.68,10.48,14.21,17.4,20.85,24.32,27.03,30.11)
    elif hire:
        a,b = (3.81,7.19),(15.41,7.19)
        ring = [q[i] for i in (1,0,3,2)]
        peaks = [a,b,b,a]
        # One level and 5 m overall at the mapped footprint centroid.
        z,ridge = 3.265, f.grade(Polygon(q).centroid.coords[0])+5-.071
        walls = [(.32,3.74),(18.7,3.74),(18.7,13.92),(.32,14.76)]
        openings = [(.31,3.92),(4.56,6.78),(7.23,9.26),(9.78,12.44),(13.26,16.1)]
        doors = (2,)
        posts = (.71,4.58,7.36,9.82,13.16,16.85,18.42)
    else:
        a,b,c = (4.01,3.82),(9.32,7.04),(15.7,7.04)
        ring = [q[1],(9.32,0.),q[0],q[4],q[3],q[2]]
        peaks = [a,b,c,c,b,a]
        z,ridge = 3.44,5.28
        walls = [(.62,1.94),(19.18,1.94),(19.18,14.62),(9.59,14.62),(.62,3.57)]
        openings = [(.62,2.95),(3.61,5.32),(5.86,8.57),(9.18,11.92),(13.21,15.42),(15.98,18.01)]
        doors = (1,)
        posts = (.97,3.93,6.18,9.49,13.08,16.31,18.92)
    hip(f,label+" | Hipped shop roof",ring,peaks,z,ridge-z,
        "Kiln" if hire else "Copper wash" if long else "Sun clay",
        "Paprika","Reveal",depth=.175,ribs=True)
    ceiling = z-.175
    for i,(a,b) in enumerate(pairs(walls)):
        s = Elevation(f,a,b,label+f" | Shop wall {i+1}",secondary=i in (2,3) or (i==1 and long))
        slots = []
        if i==0:
            for j,(l,r) in enumerate(openings):
                door = j in doors
                sill = None if door else s.grade((l+r)/2)+(.73 if long else .39)
                head = min(ceiling-.18,s.grade((l+r)/2)+2.67)
                slots.append((l,r,sill,head,"Door" if door else ("Bay","Shade glass","Sea glass")[j%3]))
                if door:
                    light(s.trim,l-.22,0,s.grade(l)+2.16)
                if long and not door:
                    h = sill-.028
                    s.frame.box("Coffee",l-.054,r+.054,-.37,.035,h-.09,h+.029)
        elif i==2 or (i==3 and not (long or hire)) or (i==1 and long):
            count = ceil(s.length/5.1)
            for j in range(count):
                x = s.length*(j+.5)/count
                slots.append((x-1.03,x+1.03,s.grade(x)+1.02,ceiling-.49,"Bay"))
        s.row(("Guava" if long else "Floor" if hire else "Cinnamon")
              if not i else "Copper wash",None,ceiling,slots)
        s.finish()
    p = f.part(label+" | Veranda structure")
    floor = f.part(label+" | Covered paving")
    width = walls[1][0]
    paving(f,floor,box(walls[0][0],.16,width,walls[0][1]),"Apron")
    paving(f,floor,box(walls[0][0],0,width,.16),"Border")
    m = f.part("Mid "+label+" | Crossbeams and shade")
    t = f.part("Near "+label+" | Post feet and braces")
    y = .7 if hire else .52
    beam = ceiling-.195
    p.box("Coffee",posts[0]-.125,posts[-1]+.125,y-.122,y+.124,beam,ceiling+.012)
    for j,x in enumerate(posts):
        mat = "Patina" if hire else "Coffee"
        base = f.grade((x,y))
        p.box(mat,x-.084,x+.084,y-.082,y+.082,base-.15,beam+.08)
        t.box("Salt",x-.131,x+.131,y-.132,y+.132,base-.137,base+.26)
        m.box(mat,x-.061,x+.061,y-.03,walls[0][1]+.02,beam+.054,ceiling+.018)
        tube(t,mat,(x,y,beam-.436),(x,y+.708,ceiling-.061),.052,5)
        if j%2:
            light(t,x,y-.063,beam-.426)
    if long:
        lean(m,t,7.43,14.76,-.51,.538,3.24,3.87,"Sun clay","Under tile",24)
        lean(m,t,23.64,28.01,-.38,.538,3.42,3.89,"Kiln","Under tile",15)
        for x in (2.3,5.78,12.26,18.62,22.53,28.4):
            h = f.grade((x,2.55))+.42
            for j in range(3):
                t.box("Under tile",x-.82,x+.82,2.562,2.733,h-.27+j*.101,h-.211+j*.101)
    elif hire:
        # Blue-edged fabric shade, darker louvred steel return at left.
        lean(m,t,5.11,16.76,-.72,.652,2.47,3.042,"Sun clay","Navy")
        m.box("Navy",5.09,16.78,-.756,-.692,2.282,2.416)
        for x in (.762,4.532):
            tube(m,"Patina",(x,-.48,2.752),(x,.667,2.862),.054,4)
        for i in range(24):
            x = .49+i*.182
            t.box("Ironwork",x,x+.089,-.51,.817,2.732,2.803)
        m.box("Patina",.46,4.84,-.535,-.438,2.671,2.783)
        m.box("Patina",.46,4.84,.51,.77,2.698,2.971)
        for x in (5.24,16.66):
            tube(t,"Tin",(x,-.645,2.413),(x,.67,2.954),.026)
        surrey(f)
    else:
        lean(m,t,3.56,9.84,-.32,.49,2.665,3.23,"Kiln","Coffee",17)
        # Shaded timber battens across the wide window bay.
        for x in (10.55,11.13,11.71,12.29):
            t.box("Coffee",x,x+.092,.48,1.99,2.773,3.089)
    f.finish()


def model(e):
    assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    assert {k:e.features[k]["v"] for k in e.area["refs"]} == REVISIONS
    assert not e.area["suppress"]
    scene = e.kit.bpy.context.scene
    e.kit.CREDIT += " Original artwork © 2027 Open PTY contributors, CC BY 4.0."
    scene["Credit"] = e.kit.CREDIT
    scene["Scope"] = "Isla Naos #1592 | Z1 | La Playita y los alquileres"
    scene["OSM revisions"] = ", ".join(f"{k} v{v}" for k,v in REVISIONS.items())
    scene["Tagged dimensions"] = "w186580228 three levels. w387009651 one level, 5 m."
    scene["Survey limitations"] = (
        "Estimates for other heights, roof sections, door locations, rear facades, "
        "mechanical equipment and cycle. Use of w186580233 and access unconfirmed. "
        "OSM rings used for eaves. No changes to terrain, roads or paths. "
        "Estimated court limits, bay layout, landward backing, paving levels, "
        "roof courses and sheet profiles. No surveyed access grades.")
    scene["City origin E S"] = e.area["base"]
    scene["Height datum"] = "w387009651 ridge cap 5 m above display grade at ring centroid."
    scene["Evidence"] = ("Coordinator-cleared observations from naosplayita, naosranchito "
                         "and naosbici pairs. Marina views for context only.")
    hotel(e)
    palapa(e)
    service(e)
    for key in (LONG, BIKE, END):
        shop(e,key)
    # Check actual projected parts against the retained carriageways and
    # cycleway. The hotel eave alone crosses the edge of the service spur.
    roads = union_all([strip(e.way(k),w).buffer(-.0001) if k=="w1313376577"
                       else LineString(e.way(k)).buffer(w/2)
                       for k,w in (PLAN["widths"] | PLAN["estimatedWidths"]).items()
                       if "highway" in e.features[k]["tags"]])
    for obj in scene.objects:
        mesh = obj.data
        pts = [tuple(v.co) for v in mesh.vertices]
        if MultiPoint([p[:2] for p in pts]).convex_hull.disjoint(roads):
            continue
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            vs = [pts[i] for i in tri.vertices]
            if min(z-e.ground((x,y)) for x,y,z in vs) < 4.5:
                assert MultiPoint([p[:2] for p in vs]).convex_hull.disjoint(roads), obj.name


if __name__ == "__main__":
    build(NAME, PLAN, model, PAINT, COLLECTIONS)
