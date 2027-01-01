# SPDX-License-Identifier: GPL-3.0-or-later
"""Pedro Miguel · four workshop envelopes, Z3 #1584. Run with bpy 5.3.1.

Original artwork © Open PTY contributors, CC BY 4.0.
Plan © OpenStreetMap contributors, ODbL 1.0, Panama 2026-12-26.
All four ways are v1, building=yes, without surveyed levels or heights.
The supplied Commons 77615343 view suggests deep eaves and two courses
of metal cladding. 92135448 shows blue reveals, ventilated infill and a
light lower wing. These are local observations only. The assignment to
individual walls, colours, dimensions, uses and door positions are estimates.
No image data or equipment. See the coordinator's evidence register.

Copernicus GLO-30 N09 W080, WGS 84, 1 arc second, EGM2008 metres.
Use the project's filtered 50 m surface and 25 m district corrections on
the host's 5 m lattice. Estimated grades can include roof and tree returns.
Keep the modified product notices and disclaimer in TERRAIN.md.

2027-01-01: Seat projecting screen posts and recessed jambs on the wall footings.
"""
import json
from hashlib import sha256
from math import ceil, dist, sqrt
from pathlib import Path

from shapely import LineString, Polygon, box

from cinta import Part, REPO, blend, left, positive, shift, unit
from cinta_host import build

PLAN = json.loads(Path(__file__).with_name("pedromiguel.plan.json").read_text())
GROUPS = ("North workshop", "Long hall", "Faceted low wing", "Detached shed",
          "Standing seams and eaves", "Ridge ventilators", "Openings and screens")
PALETTE = {
    "Limewash": ("Paint", "eeeae1"), "Porcelain": ("Paint", "d9dfe1"),
    "Enamel": ("Paint", "19548b"),
    "Indigo": ("Paint", "24446c"), "Render": ("Concrete", "c3c7c4"),
    "Return": ("Concrete", "89969c"), "Threshold": ("Concrete", "b3afa5"),
    "Pewter": ("Metal", "8dabbc"), "Slate": ("Metal", "587891"),
    "Zinc": ("Metal", "a8b9c0"), "Fold": ("Metal", "b7cbd1"),
    "Reveal": ("Metal", "3e5364"), "Shade steel": ("Metal", "293943"),
    "Shutter": ("Metal", "516676"), "Cladding": ("Metal", "adb6bb"),
    "Fanlight": ("Glass", "497183"), "Tint": ("Glass", "263e4b"),
}


def pinned_inputs():
    assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    for name, digest in (
        ("heights", "5f90b64baddbd9aaa1abb8e2cce21f91092c22d3f0b7d96c83f9ce3bff14377e"),
        ("districts", "e715ed41e20666520d333ddb78a3c04f2ea9497f21fea79339790d72012baa5d"),
    ):
        assert sha256((REPO / "public/relief" / (name + ".bin")).read_bytes()).hexdigest() == digest


def edges(ring):
    return zip(ring, ring[1:] + ring[:1])


def cross(a, b):
    return a[0]*b[1] - a[1]*b[0]


def inset(ring, offsets):
    """Intersect adjacent inset lines. Leave the party line fixed."""
    lines = []
    for (a, b), d in zip(edges(ring), offsets):
        u = unit(a, b)
        lines.append((shift(a, left(u), d), u))
    wall = []
    for i, (a, u) in enumerate(lines):
        b, v = lines[i-1]
        delta = b[0]-a[0], b[1]-a[1]
        wall.append(shift(a, u, cross(delta, v)/cross(u, v)))
    assert Polygon(wall).is_valid and Polygon(ring).buffer(.001).covers(Polygon(wall))
    return wall


class Frame:
    """Local x runs along a CCW edge, positive depth into the building."""
    def __init__(self, a, b):
        self.a, self.u, self.length = a, unit(a, b), dist(a, b)
        self.n = left(self.u)

    def xy(self, x, d):
        return shift(shift(self.a, self.u, x), self.n, d)

    def at(self, x, d, z):
        return *self.xy(x, d), z

    def depth(self, p):
        return (p[0]-self.a[0])*self.n[0] + (p[1]-self.a[1])*self.n[1]

    def panel(self, part, mat, x, y, d, lo, hi):
        assert x < y and lo < hi
        part.face(mat, self.at(x,d,lo), self.at(y,d,lo), self.at(y,d,hi), self.at(x,d,hi))

    def block(self, part, mat, x, y, a, b, lo, hi):
        assert x < y and a < b
        part.prism(mat, [self.xy(x,a), self.xy(y,a), self.xy(y,b), self.xy(x,b)], lo, hi)


def folded_sheet(part, outline, level, thickness, top, edge, skip=None):
    """Sloped sheet with thickness, coloured cut edges and a dark underside."""
    ring = positive(outline)
    upper = [(*p, level(p)) for p in ring]
    lower = [(x,y,h-thickness) for x,y,h in upper]
    part.face(top, *upper)
    part.face("Reveal", *reversed(lower))
    for i, (a, b) in enumerate(edges(ring)):
        if skip and skip(a, b):
            continue
        j = (i+1) % len(ring)
        part.face(edge, lower[i], lower[j], upper[j], upper[i])


def folded_roof(part, ring, axis, centre, level, thickness, top, edge):
    # Cut along a true straight ridge, retaining even the notch in w854960188.
    shape = Polygon(ring)
    for sign in (-1, 1):
        half = Polygon([axis.xy(x, centre+sign*y)
                        for x,y in ((-5,0),(180,0),(180,40),(-5,40))])
        outline = list(shape.intersection(half).exterior.coords)[:-1]
        folded_sheet(part, outline, level, thickness, top, edge,
                     lambda a,b: max(abs(axis.depth(p)-centre) for p in (a,b)) < .001)


def monitor(h, x, y, span, lift):
    """Long ventilated curb, set into the ridge beneath a second folded cap."""
    f, mid, peak = h.axis, h.centre, h.peak
    z = peak + lift
    eave = z+.16-.15*span
    for sign in (-1,1):
        a,b = (x,y) if sign < 0 else (y,x)
        d = mid+sign*span
        h.vents.face("Shade steel", f.at(a,d,peak-.48),f.at(b,d,peak-.48),
                     f.at(b,d,eave),f.at(a,d,eave))
    cover = [f.xy(u, mid+d) for u,d in ((x-.38,-span-.3), (y+.38,-span-.3),
                                        (y+.38,span+.3), (x-.38,span+.3))]
    folded_roof(h.vents, cover, f, mid, lambda p: z+.3-.15*abs(f.depth(p)-mid),
                .14, "Zinc", "Indigo")
    # Cut each end to the underside of the raised cap.
    for u, sign in ((x,-1), (y,1)):
        a,b = mid-sign*span,mid+sign*span
        h.vents.face("Porcelain", f.at(u,a,peak-.48),f.at(u,b,peak-.48),
                     f.at(u,b,eave), f.at(u,mid,z+.16), f.at(u,a,eave))
    for sign in (-1,1):
        side = mid + sign*span
        for i in range(3):
            height = peak+.12+i*(lift-.21)/3
            a,b = sorted((side-sign*.04, side+sign*.115))
            f.block(h.louvres, "Cladding", x+.06,y-.06,a,b,height,height+.064)
        n = ceil((y-x)/4.5)
        for i in range(n+1):
            u = x+.08+(y-x-.16)*i/n
            f.block(h.louvres, "Enamel", u-.06,u+.06,side-.085,side+.085,peak-.28,z+.02)


def seams(h, spacing):
    """Folded standing ribs stop just inside each cut edge."""
    f = h.axis
    outline = Polygon(h.ring)
    for i in range(1, int(f.length/spacing)):
        x = i*spacing
        cut = outline.intersection(LineString([f.xy(x,-1), f.xy(x,30)]))
        a,b = sorted(f.depth(q) for q in cut.coords)
        for start, end in ((a+.11,h.centre-.36),(h.centre+.36,b-.11)):
            def rib(u, d, rise):
                p = f.xy(u,d)
                return *p, h.level(p)+rise
            for l,r,z,w in ((x-.045,x,0,.052),(x,x+.045,.052,0)):
                h.ribs.face("Fold" if z else "Slate", rib(l,start,z),rib(r,start,w),
                            rib(r,end,w),rib(l,end,z))


class Hall:
    def __init__(self, e, number, edge, centre, peak, pitch, metal, offsets):
        self.e, self.key = e, e.area["refs"][number-1]
        self.ring = e.way(self.key)
        self.axis = Frame(*self.ring[edge:edge+2])
        self.centre, self.peak = centre, peak
        self.level = lambda p: peak - pitch*abs(self.axis.depth(p)-centre)
        self.walls = inset(self.ring, offsets)
        self.shell = Part(number, self.key+" · inset walls and bearing piers")
        self.roof = Part(number, self.key+" · folded roof and soffit")
        self.portals = Part(number, self.key+" · recessed doors and sills")
        self.vents = Part(6, self.key+" · stepped ridge caps")
        self.shade = Part(5, "Mid "+self.key+" · weather hoods and brackets")
        self.ribs = Part(5, "Near "+self.key+" · folded sheet joints")
        self.frame = Part(7, "Mid "+self.key+" · infill and blue casings")
        self.trim = Part(7, "Near "+self.key+" · vents and glazing bars")
        self.louvres = Part(6, "Mid "+self.key+" · ridge blades and uprights")
        folded_roof(self.roof, self.ring, self.axis, centre, self.level, .23, metal, "Enamel")

    def finish(self):
        for part in (self.shell,self.roof,self.portals,self.vents,self.shade,
                     self.ribs,self.frame,self.trim,self.louvres):
            if part.faces:
                part.finish()


def samples(e, a, b):
    n = ceil(dist(a,b)/.45)
    return [e.ground(blend(a,b,i/n)) for i in range(n+1)]


class Elevation(Frame):
    def __init__(self, h, edge, lintel, cladding="Porcelain"):
        a,b = h.walls[edge], h.walls[(edge+1)%len(h.walls)]
        super().__init__(a,b)
        self.h = h
        self.lo = min(samples(h.e,a,b))-.22
        self.hi = lintel
        # Split each rake at the ridge. There is no wall behind the recesses.
        line = [a,b]
        if h.centre is not None:
            u,v = h.axis.depth(a)-h.centre, h.axis.depth(b)-h.centre
            if u*v < 0:
                line.insert(1,blend(a,b,u/(u-v)))
        for p,q in zip(line,line[1:]):
            assert min(h.level(p),h.level(q)) > lintel+.23
            h.shell.face(cladding, (*p,lintel),(*q,lintel),
                         (*q,h.level(q)-.23),(*p,h.level(p)-.23))

    def pier(self, x, y, colour="Limewash"):
        self.panel(self.h.shell, colour, x,y,0,self.lo,self.hi)

    def column(self, x, rear):
        """Wrap a pier from the ground up to its sloped eave bearing."""
        h = self.h
        d = -.18 if rear else -.23
        material = "Porcelain" if rear else "Enamel"
        path = [self.xy(x+u,v) for u,v in ((-.16,0),(-.16,d),(.16,d),(.16,0))]
        for a,b in zip(path,path[1:]):
            h.shell.face(material, (*a,self.lo),(*b,self.lo),
                         (*b,h.level(b)-.23),(*a,h.level(a)-.23))
        # A tapered rafter end sits on each column.
        outer = -.41 if rear else -.46
        def section(t):
            a,b = self.xy(t,outer),self.xy(t,d)
            return ((*a,h.level(a)-.23),(*b,h.level(b)-.23),
                    (*b,h.level(b)-.55),(*a,h.level(a)-.37))
        p,q = section(x-.12),section(x+.12)
        h.shade.face("Render", *p)
        h.shade.face("Render", *reversed(q))
        h.shade.face("Porcelain",p[3],q[3],q[0],p[0])
        h.shade.face("Reveal",p[3],p[2],q[2],q[3])

    def recess(self, x, y, d, lo, hi, material, door=False):
        """Return the jambs and head all the way to the recessed plane."""
        p, v = self.h.portals, self.at
        self.panel(p, material,x,y,d,lo,hi)
        for a,b in ((v(x,0,lo), v(x,d,lo)), (v(y,d,lo), v(y,0,lo))):
            p.face("Return",a,b,(*b[:2],hi),(*a[:2],hi))
        p.face("Reveal", v(x,0,hi),v(x,d,hi),v(y,d,hi),v(y,0,hi))
        if not door:
            p.face("Render", v(x,0,lo),v(y,0,lo),v(y,d,lo),v(x,d,lo))
            return
        # Run the apron down to the sampled lip. The back stays level
        # under both jambs even across a sloping frontage.
        e = self.h.e
        l,r = [e.ground(self.xy(t,0))+.11 for t in (x,y)]
        p.face("Threshold", v(x,0,l),v(y,0,r),v(y,d,lo),v(x,d,lo))
        p.face("Return",v(x,0,self.lo),v(y,0,self.lo),v(y,0,r),v(x,0,l))
        p.face("Return",v(x,0,l),v(x,d,lo),v(x,0,lo))
        p.face("Return",v(y,d,lo),v(y,0,r),v(y,0,lo))

    def door(self, x, y, depth, glazed=False):
        h, head = self.h, self.hi
        threshold = max(z for d in (0,depth/2,depth)
                        for z in samples(h.e,self.xy(x,d),self.xy(y,d)))+.155
        self.recess(x,y,depth,threshold,head,"Tint" if glazed else "Shutter",True)
        # The level threshold can stand above the sloping apron. Continue
        # both jambs through it to the same buried base as the wall.
        for u in (x+.09,y-.09):
            self.block(h.frame,"Enamel",u-.095,u+.095,depth-.18,depth+.02,
                       self.lo,head+.01)
        top = head - (.55 if glazed else .85)
        self.panel(h.frame,"Fanlight",x+.18,y-.18,depth-.035,top,head-.06)
        self.block(h.frame,"Reveal",x+.16,y-.16,depth-.27,depth+.01,top-.15,top+.02)
        for i in range(1,4):
            u = x+(y-x)*i/4
            self.panel(h.trim,"Zinc",u-.034,u+.034,depth-.06,top+.02,head-.06)
        if glazed:
            u = (x+y)/2
            self.block(h.trim,"Zinc",u-.05,u+.05,depth-.08,depth+.01,threshold-.04,top-.15)
        else:
            for i in range(1,10):
                z = threshold + (top-.15-threshold)*i/10
                self.panel(h.trim,"Reveal",x+.18,y-.18,depth-.02,z,z+.035)

    def windows(self, x, y, sill, top, panes, depth=.28):
        self.panel(self.h.shell,"Porcelain",x,y,0,self.lo,sill)
        self.panel(self.h.shell,"Limewash",x,y,0,top,self.hi)
        self.recess(x,y,depth,sill,top,"Tint")
        self.block(self.h.frame,"Zinc",x,y,-.075,depth+.01,sill-.105,sill+.025)
        for i in range(1,panes):
            u=x+(y-x)*i/panes
            self.block(self.h.trim,"Reveal",u-.044,u+.044,depth-.11,depth+.015,sill,top)
        self.panel(self.h.trim,"Cladding",x,y,depth-.045,sill+.37,sill+.414)

    def hood(self, x, y, projection, colour="Slate"):
        # Bent lip on a sloping sheet, with triangular knee brackets.
        z = self.hi+.2
        edge = [self.xy(u,d) for u,d in ((x,-projection),(y,-projection),(y,.04),(x,.04))]
        folded_sheet(self.h.shade,edge,lambda p: z+self.depth(p)*.18,.12,colour,"Indigo")
        for a in (x+.09,y-.19):
            v = self.at
            def triangle(t):
                return v(t,0,z-.68),v(t,0,z-.09),v(t,-projection+.05,z-.18*projection-.1)
            p,q = triangle(a),triangle(a+.1)
            self.h.shade.face("Reveal", *reversed(p))
            self.h.shade.face("Reveal", *q)
            self.h.shade.face("Indigo",p[0],q[0],q[2],p[2])

    def screen(self, x, y, z, top):
        # Paired pale perforated fields, reduced to their rounded perimeter
        # and a sparse grille at close range.
        self.panel(self.h.shell,"Enamel",x,y,0,self.lo,z)
        self.panel(self.h.shell,"Porcelain",x,y,0,z,self.hi)
        for i in (1,3):
            u = x+(y-x)*i/4
            half = (y-x)*.182
            loop = []
            for j in range(13):
                t = (j-6)/6
                r = half*sqrt(1-t*t)
                height = z+.18+(top-z-.18)*j/12
                loop.append((r,height))
            points = [self.at(u+r,-.028,h) for r,h in loop]
            points.extend(self.at(u-r,-.028,h) for r,h in loop[-2:0:-1])
            self.h.frame.face("Reveal",*points)
            for r,height in loop[1:-1]:
                self.panel(self.h.trim,"Porcelain",u-r,u+r,-.046,height-.063,height+.063)
            # The post projects beyond the blue plinth, down to its footing.
            self.block(self.h.trim,"Limewash",u-.089,u+.089,-.082,.015,self.lo,top+.1)


def bays(wall, count, doors, windows, screens=(), *, rear=False):
    """Fixed pier centres. Retain piers, reveals and the deep bays at distance."""
    h = wall.h
    step = wall.length/count
    half = .26 if rear else .21
    for i in range(count+1):
        a,b = max(0,i*step-half),min(wall.length,i*step+half)
        wall.pier(a,b,"Enamel" if not rear else "Render")
        if 0 < i < count:
            wall.column(i*step,rear)
        if i == count:
            break
        x,y = b,(i+1)*step-half
        z = max(samples(h.e,wall.xy(x,0),wall.xy(y,0)))+.76
        if i in doors:
            wall.door(x,y,1.36 if rear else 1.92)
        elif i in windows:
            shoulder = .55 if rear else .34
            wall.pier(x,x+shoulder)
            wall.pier(y-shoulder,y)
            wall.windows(x+shoulder,y-shoulder,wall.hi-1.6,wall.hi-.42,5,.42)
        elif i in screens:
            wall.screen(x,y,z,wall.hi-.31)
        else:
            wall.panel(h.shell,"Enamel" if not rear else "Return",x,y,0,wall.lo,z)
            wall.panel(h.shell,"Limewash",x,y,0,z,wall.hi)
        if not rear or i in doors:
            wall.hood(x-.12,y+.12,.39 if h.key.endswith("188") else .48)
        if h.key.endswith("189") and not rear:
            # Corrugated upper course under the eaves. Fold only the
            # visible crowns of the metal ribs.
            for j in range(1,10):
                u = x+(y-x)*j/10
                wall.panel(h.trim,"Zinc",u-.033,u+.033,-.042,wall.hi+.2,
                           h.level(wall.xy(u,0))-.23)


def end_wall(wall, twin=False):
    """Deep end portals set between solid corners, below a gable grille."""
    g = wall.length/2
    if twin:
        wall.pier(0,g-6.14)
        wall.door(g-6.14,g-.46,1.74)
        wall.pier(g-.46,g+.46,"Enamel")
        wall.door(g+.46,g+6.14,1.74)
        wall.pier(g+6.14,wall.length)
        wall.hood(g-6.42,g+6.42,.54)
    else:
        w = min(4.2,g*.49)
        wall.pier(0,g-w)
        wall.door(g-w,g+w,2.26)
        wall.pier(g+w,wall.length)
        wall.hood(g-w-.27,g+w+.27,.46)
    z = wall.hi+.64
    wall.panel(wall.h.frame,"Shade steel",g-2.34,g+2.34,-.038,z,z+.84)
    for i in range(5):
        wall.block(wall.h.trim,"Cladding",g-2.4,g+2.4,-.168,.012,z+.17*i,z+.17*i+.075)


def north(e):
    # The exact roof corner reaches 0.27 m across the nominal road edge.
    # Keep the entire bearing line 0.76 m inside that mapped eave.
    h = Hall(e,1,1,10.63,35.58,.154,"Pewter",[.67,.76,0,.48,.48,.55])
    end_wall(Elevation(h,0,30.82), twin=True)
    bays(Elevation(h,1,30.64),12,{1,4,5,9,11},{3,8},{0,2,6,7,10})
    # Edge 2 abuts the taller long hall. It owns the common wall.
    bays(Elevation(h,3,30.71),2,set(),{0},rear=True)
    wall = Elevation(h,4,30.71)
    wall.pier(0,wall.length)
    bays(Elevation(h,5,30.71),9,{2,7},{0,1,4,5,8},rear=True)
    monitor(h,10,32,1.04,.71)
    monitor(h,39,61,1.04,.71)
    seams(h,2.3)
    h.finish()


def long_hall(e):
    h = Hall(e,2,2,11.63,37.12,.204,"Slate",[0,0,.62,.74,.67])
    for i in (0,1):
        wall = Elevation(h,i,30.07)
        wall.pier(0,wall.length)
    # One of the recessed bays faces the junction of w62161647 with
    # w62161154, about 60 m from the north party line. No access inferred.
    bays(Elevation(h,2,29.95,"Cladding"),17,
         {0,1,5,6,7,11,14,15},{3,4,9,10,13,16})
    end_wall(Elevation(h,3,30.25))
    bays(Elevation(h,4,29.73),19,{1,8,9,16},{0,3,4,6,11,12,14,17,18},rear=True)
    for x,y,rise in ((8,41,.82),(48,105,1.15),(112,147,.82)):
        monitor(h,x,y,1.44,rise)
    seams(h,2.8)
    h.finish()


def detached(e):
    h = Hall(e,4,1,7.78,31.94,.178,"Zinc",[.52]*4)
    end_wall(Elevation(h,2,28.85))
    bays(Elevation(h,3,28.56),4,{1},{0,3})
    bays(Elevation(h,1,28.56),3,set(),{0,2},rear=True)
    wall = Elevation(h,0,28.56)
    wall.pier(0,2.32)
    wall.windows(2.32,wall.length-2.32,27.1,28.14,7)
    wall.pier(wall.length-2.32,wall.length)
    seams(h,2.06)
    h.finish()


class LowWing:
    """Faceted road face, recessed glass at the dogleg and a raised rear roof."""
    def __init__(self, e):
        self.e, self.key = e, e.area["refs"][2]
        ring = e.way(self.key)
        self.axis = Frame(ring[1],ring[0])
        self.centre = None
        self.level = lambda p: 27.91
        self.walls = inset(ring[::-1],[.28]*11+[.96]+[.28]*5)
        self.shell = Part(3, self.key+" · faceted walls and flat soffit")
        self.portals = Part(3, self.key+" · inset glass and door")
        self.frame = Part(7, "Mid "+self.key+" · sills and reveals")
        self.trim = Part(7, "Near "+self.key+" · dark mullions")
        self.shade = Part(5, "Mid "+self.key+" · blue return canopy")
        folded_sheet(self.shell,ring,self.level,.23,"Zinc","Limewash")
        # The raised strip and its shaded ventilation slots sit entirely
        # behind the deepest cut of the road-facing wall.
        f = self.axis
        f.block(self.shell,"Porcelain",1,36,1,12.4,27.86,28.75)
        f.block(self.shell,"Cladding",.79,36.21,.79,12.61,28.74,28.89)
        for x in (2,9,16,23,30):
            self.frame.face("Reveal",f.at(x+5,12.43,28.11),f.at(x,12.43,28.11),
                            f.at(x,12.43,28.53),f.at(x+5,12.43,28.53))
        for i in range(len(ring)):
            wall = Elevation(self,i,26.28,"Limewash")
            end = wall.length
            if i == 11:
                wall.pier(0,.31)
                wall.door(.31,end-.31,.52,glazed=True)
                wall.pier(end-.31,end)
                wall.hood(.14,end-.14,.84,"Indigo")
            elif i in (3,5,8,13,14,15,16):
                n = {14:3,15:5,16:2}.get(i,1)
                step = end/n
                for j in range(n):
                    a,b = step*j,step*(j+1)
                    margin = step*.17
                    wall.pier(a,a+margin)
                    wall.windows(a+margin,b-margin,24.44,25.98,ceil(step/2))
                    wall.pier(b-margin,b)
            else:
                wall.pier(0,end)
        for part in (self.shell,self.portals,self.frame,self.trim,self.shade):
            part.finish()


def assemble(e):
    assert e.area["refs"] == ["w854960188", "w854960189", "w854960190", "w854960191"]
    assert e.area["base"] == [-10173,-5178]
    assert e.way(e.area["refs"][0])[2:4] == e.way(e.area["refs"][1])[2:0:-1]
    e.kit.CREDIT = ("Open PTY contributors · Pedro Miguel · CC BY 4.0 "
                    "https://creativecommons.org/licenses/by/4.0/ · Plan © OpenStreetMap "
                    "contributors, ODbL 1.0 · Modified Copernicus GLO-30. See TERRAIN.md.")
    scene = e.kit.bpy.context.scene
    scene["Credit"] = e.kit.CREDIT
    scene["Survey"] = PLAN["estimates"] + " Workshop profiles and bay counts are illustrative."
    for key in e.area["refs"]:
        assert e.features[key]["v"] == 1
        ring = e.way(key)
        # src/banks.js blends the deck only within 55 m of the ends
        # AND 45 m of the outside rail wall. Check the whole envelope.
        uv = Polygon([(x*.7460553253-y*.6658839626, x*.6658839626+y*.7460553253)
                      for x,y in ring])
        assert uv.disjoint(box(-250,-95,275,95))
        grade = [z for a,b in edges(ring) for z in samples(e,a,b)]
        print(key, "perimeter grade", round(min(grade),3), round(max(grade),3))
    north(e)
    long_hall(e)
    LowWing(e)
    detached(e)


if __name__ == "__main__":
    pinned_inputs()
    build("pedronaves",PLAN,assemble,PALETTE,GROUPS)
