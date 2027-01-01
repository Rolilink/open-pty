# SPDX-License-Identifier: GPL-3.0-or-later
"""Isla Naos #1592 | La Playita to Punta Culebra | quick | 2027-01-01.

Original artwork © 2027 Open PTY contributors, CC BY 4.0.
naos.plan.json © OpenStreetMap contributors, ODbL 1.0, Panama 2026-12-26.
Adjusted Copernicus GLO-30 display triangles, metres EGM2008. See SOURCES.md.

The supplied sendero, calzada and muelle views inform the warm kerbs,
pale concrete, red margins and dark metal. The Playita approach informs
the low yellow wheel guards. Locations, profiles and fittings are inferred.
Tree cover obscures the interior. Gravel and concrete follow OSM tags.
No inference of access, step-free routes, trailheads or surveyed elevations.
2027-01-01 revision: fit the estimated flight to the retained path and
the walking surface of the adjoining Culebra model.
2027-01-01 review: estimated landing beam, guard returns and backing
under the high trail at the bunker. The photos do not resolve this junction.
"""
from bisect import bisect_right
from collections import Counter
from math import ceil, cos, dist, floor, pi, sin
from pathlib import Path
from random import Random
import json

from shapely import LineString, Point, Polygon, get_parts, union_all
from shapely.geometry.polygon import orient

from cinta import Part, blend, disk, left, shift, unit
from cinta_host import build, check

NAME = "naossendero"
PLAN = json.loads(Path(__file__).with_name("naos.plan.json").read_text())
TRACK, STEPS, DECK = "w885363180", "w1120835276", "w1112173589"
TRAIL = "w885366834"
PUNTA, CALLE, HOTEL = "w112620903", "w885356418", "w1313376577"
WIDTH = PLAN["widths"]
GROUPS = ["Punta Culebra | Gravel and subgrade", "Observation deck | Stair",
          "La Playita | Service edges", "Footways | Paving margins",
          "Slope protection | Rails", "Approach | Lamps and bollards",
          "Walking distance | Joints and aggregate"]
PAINT = {
    "Silt": ("Concrete", "a59276"), "Gravel": ("Concrete", "b7a58a"),
    "Dust": ("Concrete", "c5b498"), "Grit": ("Concrete", "92826f"),
    "Course": ("Concrete", "837569"), "Rock": ("Concrete", "655f54"),
    "Cement": ("Concrete", "c7c2b3"), "Salt": ("Concrete", "e3d9bf"),
    "Washed": ("Concrete", "b5aea1"), "Cast": ("Concrete", "968f81"),
    "Fibre": ("Concrete", "79624c"), "Board": ("Concrete", "896952"),
    "Oxide": ("Concrete", "ae6250"),
    "Joint": ("Concrete", "5b554c"), "Nosings": ("Paint", "efd69a"),
    "Sun": ("Paint", "e3ab3d"), "Ochre wash": ("Paint", "c89752"),
    "Pole": ("Metal", "252f30"), "Rim": ("Metal", "485454"),
    "Galvanised": ("Metal", "82908e"), "Diffuser": ("Glass", "ffdda1"),
}
# Coordinates throughout use the host's local east/north frame.
def dot(u, v):
    return u[0]*v[0]+u[1]*v[1]


def along(a, b, u):
    return dot((b[0]-a[0], b[1]-a[1]), u)


def frame(a, u):
    return lambda s, t: shift(shift(a, u, s), left(u), t)


def street(a, b, width):
    """Exact plan extent of an unsuppressed Batch.street segment."""
    u = unit(a, b)
    return LineString([shift(a, u, -.09*width), shift(b, u, .09*width)]).buffer(
        width/2, cap_style="flat")


def grade_stations(a,b,start,end):
    """All changes of plane on a verge, including the diagonal of each cell.

    Here both coordinates of the preset origin are multiples of five.
    The viewer splits at east + south = 5k, or local east - north = 5k.
    """
    yield start
    for u,v in zip((*a,a[0]-a[1]),(*b,b[0]-b[1])):
        for k in range(floor(min(u,v)/5)+1,ceil(max(u,v)/5)):
            yield start+(end-start)*(5*k-u)/(v-u)
    yield end


def fold(part, mat, low, high, cap=True):
    """Join CCW cross-sections. No bottom face inside the foundation."""
    for i in range(len(low)):
        part.face(mat, low[i-1], low[i], high[i], high[i-1])
    if cap:
        part.face(mat, *high)


def member(part, mat, a, b, size, start_cap=True, end_cap=True):
    """Square stock with vertically cut ends."""
    u = left(unit(a[:2], b[:2]))
    def cut(p):
        return [(*shift(p, u, side*size/2), p[2]+dz*size/2)
                for side, dz in ((-1,-1), (1,-1), (1,1), (-1,1))]
    start, end = cut(a), cut(b)
    if start_cap:
        part.face(mat, *start[::-1])
    fold(part, mat, start, end, end_cap)


class Site:
    def __init__(self, e):
        self.e = e
        self.axes = {k: [e.local(pt) for pt in e.features[k]["points"]] for k in WIDTH}
        self.roads = {}
        self.parts = {}
        self.counts = Counter()
        self.coverage = Counter()
        self.taken = []
        self.roofs = {}
        protected = []
        for k, f in e.features.items():
            tags = f["tags"]
            points = [e.local(pt) for pt in f["points"]]
            if k in WIDTH and k not in (TRACK, STEPS):
                w = WIDTH[k]
                road = union_all([street(a,b,w) for a,b in zip(points,points[1:])])
                self.roads[k] = road
                if w >= 10:  # Include the metre of shoulder on each side.
                    protected.append(LineString(points).buffer(w/2 + 4.1))
                    protected.append(road.buffer(4.2))
                if "crossing" in tags.values():
                    protected.append(road.buffer(4))
            elif "building" in tags:
                self.roofs[k] = Polygon(points).buffer(0)
            elif tags.get("amenity") == "parking" or tags.get("leisure") in ("park","swimming_pool"):
                protected.append(Polygon(points).buffer(.12))
            elif "barrier" in tags:
                protected.append(LineString(points).buffer(.16))
            elif k.startswith("n"):
                radius = {"crossing": 7, "bus_stop": 14}.get(tags.get("highway"), .65)
                protected.append(Point(points[0]).buffer(radius))
            elif tags.get("man_made") in ("pier","storage_tank","breakwater"):
                protected.append(Polygon(points).buffer(.15))
        self.buildings = union_all(list(self.roofs.values()))
        self.bounds = union_all(protected)
        self.block = union_all([self.bounds, self.buildings.buffer(.45), *self.roads.values()])
        self.edges = []
        self.crests = set()

    def part(self, group, label):
        if label not in self.parts:
            self.parts[label] = Part(group, label)
        return self.parts[label]

    def new_surface(self, key, shape):
        assert shape.is_valid and shape.intersection(self.block_for_surface).area < 1e-7, key
        self.coverage[key] = shape.area
        self.block = self.block.union(shape.buffer(.45))

    @property
    def block_for_surface(self):
        return union_all([self.bounds, self.buildings, *self.roads.values()])

    def camera(self, label, eye, target):
        x, z = self.e.area["base"]
        def city(p):
            return tuple(round(c, 3) for c in (x+p[0], z-p[1], p[2]))
        print("E/S/H", label, city(eye), city(target))


def gravel(site):
    """Mitred track with wheel wear. Follow the three retained pavement ends."""
    e = site.e
    line = site.axes[TRACK]
    width = WIDTH[TRACK]
    main = site.part(1, TRACK+" | Via Principal, compacted gravel")
    fine = site.part(7, "Near "+TRACK+" | Broken stone")
    road = site.axes[CALLE]
    walk = site.axes["w1120835270"]
    spur = site.roads["w1121054096"]
    axes = [unit(a,b) for a,b in zip(line,line[1:])]
    before, after = unit(road[1],road[0]), unit(*walk[:2])
    # Cross cuts are exactly on the terminal pavement edge, including overlap.
    def parallel(offset):
        row = []
        for i, point in enumerate(line):
            if i in (0, len(line)-1):
                u, v, cut = (axes[0],before,.36) if i == 0 else (axes[-1],after,-.18)
                p = shift(point, left(u), offset)
                row.append(shift(p, u, (cut-along(point,p,v))/dot(u,v)))
            else:
                u, v = left(axes[i-1]), left(axes[i])
                row.append(shift(point, shift(u,v), offset/(1+dot(u,v))))
        return row

    rows = [parallel(d) for d in (-width/2, -1.10, -.49, .49, 1.10, width/2)]
    rng = Random(885363180)
    # Broken edges of wheel wear, without varying the outer track width.
    for row in rows[1:-1]:
        for i in range(1,len(line)-1):
            row[i] = shift(row[i],left(axes[i]),rng.uniform(-.155,.155))
    ribbon = Polygon(rows[0]+rows[-1][::-1])
    # At the skew side connection the provisional 3.2 m strip only catches
    # one corner of the 2 m path. Extend gravel to its full end section.
    a,b = site.axes["w1121054096"]
    pt = frame(b,unit(a,b))
    extension = Polygon([pt(.18,-1),pt(1.1,-1),pt(1.1,1),pt(.18,1)])
    apron = orient(extension.difference(ribbon))
    shape = ribbon.union(extension).difference(spur)
    assert .1<apron.area<.3
    for i in range(21):
        assert shape.distance(Point(pt(.18,-1+i/10)))<1e-6
    site.new_surface(TRACK, shape)
    # The entire pinned footprint is on the flat coastal display patch.
    # Check all lattice posts in its bounding box before using linear sections.
    x,y,u,v = shape.bounds
    assert all(e.ground((i,j)) == 0 for i in range(floor(x/5)*5,ceil(u/5)*5+1,5)
               for j in range(floor(y/5)*5,ceil(v/5)*5+1,5))

    def top(p):
        lead = max(0, min(1, 1-(along(line[0],p,before)-.36)/4))
        return (*p, e.ground(p)+.35+.03*lead)

    main.face("Silt",*map(top,list(apron.exterior.coords)[:-1]))
    area = apron.area
    for j, (low,high) in enumerate(zip(rows,rows[1:])):
        for i,(a,b,c,d) in enumerate(zip(low, low[1:], high[1:], high)):
            mat = ("Silt", "Dust", "Gravel", "Dust", "Silt")[j]
            # The lead-in flattens at the same cross cut in all five bands.
            cuts = [(a,d),(b,c)]
            if not i:
                def split(p,q):
                    return blend(p,q,4/along(p,q,before))
                cuts.insert(1,(split(a,b),split(d,c)))
            for (a0,d0),(b0,c0) in zip(cuts,cuts[1:]):
                cell = orient(Polygon([a0,b0,c0,d0]).difference(spur))
                area += cell.area
                # Blender tessellates the concave notch at the spur.
                ring = list(cell.exterior.coords)[:-1]
                main.face(mat, *map(top, ring))
    assert abs(area-shape.area)<1e-6
    ring = list(orient(shape).exterior.coords)
    for a,b in zip(ring,ring[1:]):
        cuts = [a,b]
        x,y = (along(line[0],p,before) for p in (a,b))
        if min(x,y)<4.36<max(x,y):
            cuts.insert(1,blend(a,b,(4.36-x)/(y-x)))
        for u,v in zip(cuts,cuts[1:]):
            main.face("Course", (*u,-.09), (*v,-.09), top(v), top(u))

    for a,b in zip(line,line[1:]):
        p = frame(a,unit(a,b))
        for i in range(int(dist(a,b)*2.1)):
            s = i/2.1+.23
            t = rng.choice((-1.32,0,1.32))+rng.uniform(-.19,.19)
            center = p(s,t)
            if not shape.contains(Point(center).buffer(.09)):
                continue
            crown = shift(center,left(unit(a,b)),.009)
            apex = (*crown,top(crown)[2]+rng.uniform(.006,.021))
            rim = [(*v,top(v)[2]-.004) for v in disk(center,rng.uniform(.028,.073),4,s)]
            for n in range(4):
                fine.face(rng.choice(("Grit","Dust","Course","Gravel")),rim[n-1],rim[n],apex)
    print("TRACK area", round(area,3), "m² incl. side apron",round(apron.area,3))
    site.camera("Calle to gravel", (*road[1],2.03), (*line[1],.72))
    site.camera("Side approach", (*pt(-4.6,0),2), (*pt(1.1,0),.4))


def stairs(site):
    e = site.e
    core = site.part(2, STEPS+" | Cast flight and landings")
    rail = site.part(5, STEPS+" | Continuous rails")
    fill = site.part(5, "Mid "+STEPS+" | Guard bars")
    detail = site.part(2, "Near "+STEPS+" | Sockets and slip strips")
    a,b = site.axes[STEPS]
    pt = frame(a,unit(a,b))
    L = dist(a,b)
    w = WIDTH[STEPS]/2
    low = e.ground(a)+.32+.015*WIDTH[TRAIL]
    # naosculebra.tank uses the tagged height at the parapet crest.
    # The walking surface and slab thickness are model estimates.
    high = e.ground(b)+float(e.features[DECK]["tags"]["height"])-.84
    underside = high-.28
    steps = 21
    rise = (high-low)/steps
    first, last = 1.58, 7.02
    going = (last-first)/(steps-1)
    assert .17 < rise < .19 and .26 < going < .29
    e.kit.bpy.context.scene["Vertical fit"] = (
        f"EGM2008 adjusted display grade. Estimated {steps} risers from {low:+.2f} m "
        f"to {high:+.2f} m at {DECK}, 0.84 m below the parapet. No access claim.")

    def panel(start,end,r):
        return Polygon([pt(start,-r),pt(end,-r),pt(end,r),pt(start,r)])

    # At the toe the retained tile spans the stair node with one straight
    # segment. Use that cut locally, preserving the mapped axes for verges.
    trail = site.axes[TRAIL]
    i = trail.index(a)
    path = street(trail[i-1],trail[i+1],WIDTH[TRAIL])
    deck = site.roofs[DECK]
    # Flare the ends slightly so both skew cuts still follow the neighbour
    # to within a millimetre after centimetre rounding at middle/far LOD.
    toe = Polygon([pt(0,-w-.09),pt(1.10,-w-.09),pt(first,-w),pt(first,w),
                   pt(1.10,w+.12),pt(0,w+.12)]).difference(path)
    # Choose the lip width so both float32 corners stay outside the tank
    # after export in the two different local coordinate frames.
    lip = 1.793/2
    head = Polygon([pt(last,-w),pt(7.46,-lip),pt(L+.2,-lip),
                    pt(L+.2,lip),pt(7.46,lip),pt(last,w)]).difference(deck)
    for pad, neighbour in ((toe,path),(head,deck)):
        assert pad.is_valid and neighbour.boundary.intersection(pad.buffer(1e-6)).length >= 2*w
    # Keep the original verge setback on the mapped trail. Both widened
    # aprons must fit inside that reserve and clear the actual tile strip.
    setback = panel(0,L+.2,w).difference(site.roads[TRAIL]).difference(deck)
    site.new_surface(STEPS, setback)
    footprint = union_all([toe,head,panel(first,last,w)])
    assert setback.buffer(.15).covers(footprint)
    assert footprint.intersection(path.union(deck)).area < 1e-7
    assert max(abs(e.ground(pt(s,t))) for s in (1,3,5,7.6) for t in (-w,0,w)) < .001

    def xyz(s,t,z):
        return (*pt(s,t),z)

    def landing(shape, z, base, seam):
        ring = list(orient(shape).exterior.coords)[:-1]
        core.face("Cement", *((*v,z) for v in ring))
        if base>0:
            core.face("Cast", *((*v,base) for v in reversed(ring)))
        for i,v in enumerate(ring):
            u = ring[i-1]
            if max(abs(along(a,p,unit(a,b))-seam) for p in (u,v)) < .00001:
                continue
            # The adjoining slab already closes this edge at both bends.
            if deck.boundary.distance(Point(blend(u,v,.5))) < 1e-6:
                continue
            core.face("Cast", (*u,base),(*v,base),(*v,z),(*u,z))

    landing(toe,low,-.095,first)
    landing(head,high,underside,last)
    # Sawn profile over an inclined waist.
    def across(s,z):
        return xyz(s,-w,z), xyz(s,w,z)

    def soffit(s):
        return low-.34+(s-first)*rise/going

    j,k = across(first,-.095)
    l,r = across(first,soffit(first))
    core.face("Cast",j,k,r,l)

    for i in range(steps):
        s = first+i*going
        z = low+i*rise
        m,n = across(s,z)
        u,v = across(s,z+rise)
        core.face("Cast", n,m,u,v)
        detail.prism("Nosings",list(panel(s+.021,s+.057,w-.065).exterior.coords)[:-1],
                     z+rise-.008,z+rise+.004)
        if i == steps-1:
            break
        t = s+going
        c,d = across(t,z+rise)
        core.face("Salt" if i%3 else "Cement",u,c,d,v)
        j,k = across(s,soffit(s))
        l,r = across(t,soffit(t))
        core.face("Washed",j,l,c,u)
        core.face("Washed",k,v,d,r)
        core.face("Cast",k,r,l,j)
    # Vertical end closure below final riser, up to the landing underside.
    j,k = across(last,soffit(last))
    l,r = across(last,underside)
    core.face("Cast",j,k,r,l)
    # The adjoining parapet ends about 1.44 m either side of the axis.
    # Carry the returns on our own crosshead, following the skew concrete
    # edge without placing posts on the deck or across its opening.
    def seam_at(t):
        ray = LineString([pt(last,t),pt(L+.3,t)])
        return ray.intersection(deck.boundary).distance(Point(pt(last,t)))+last

    span = 1.58
    beam = [pt(7.125,-span),pt(seam_at(-span)-.02,-span),
            pt(L-.02,0),pt(seam_at(span)-.02,span),pt(7.125,span)]
    assert Polygon(beam).distance(deck) > .018
    bearing_z = underside-.27
    support = site.part(2, STEPS+" | Landing crosshead")
    support.prism("Washed",beam,bearing_z,underside)

    # Seat supports 15 mm into their own beam or grip to keep contact
    # when the two inclined faces round independently at lower detail.
    seat = .015
    for s in (3.24,5.65,7.29):
        for side in (-1,1):
            t = side*.49
            # Bear directly against the inclined waist or the crosshead.
            corners = [(s+x,t+y) for x,y in
                       ((-.14,-.12),(.14,-.12),(.14,.12),(-.14,.12))]
            assert footprint.contains(Polygon([pt(x,y) for x,y in corners]))
            foot = [xyz(x,y,e.ground(pt(x,y))-.105) for x,y in corners]
            if s > last:
                assert Polygon(beam).contains(Polygon([pt(x,y) for x,y in corners]))
            bearing = [xyz(x,y,(bearing_z if x>last else soffit(x))+seat) for x,y in corners]
            fold(core,"Cast",foot,bearing,False)

    grip, stock = .99, .068
    def rail_grade(s):
        return low+rise+(min(last,max(first,s))-first)*rise/going

    def guard(side,part,height,size,handrail=False,kick=False):
        # Square stock with mitred plan bends. The two level ends of the
        # grip turn down into posts, with the lower bars seated between.
        t = side*(w-.062)
        outer = side*1.47
        end = seam_at(outer)-.105
        radius = .115
        start = 1.23
        run = [(start+radius,t),(first,t),(last,t),(7.31,t),
               (7.39,t+side*.08),(end,outer-side*radius),(end,outer)]
        if not handrail:
            run[0] = (start,t)
        directions = [unit(p,q) for p,q in zip(run,run[1:])]
        sections = []

        def cut(s,t,z,normal,up=(0,0,1)):
            sections.append([xyz(s+(i*normal[0]+j*up[0])*size/2,
                                 t+(i*normal[1]+j*up[1])*size/2,
                                 z+j*up[2]*(.12 if kick else size)/2)
                             for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))])

        if handrail:
            center = low+rise+height-radius
            cut(start,t,low-seat,(0,1),(-1,0,0))
            for i in range(4):
                angle = i*pi/8
                cut(start+radius*(1-cos(angle)),t,center+radius*sin(angle),
                    (0,1),(-cos(angle),0,sin(angle)))
            detail.prism("Galvanised",disk(pt(start,t),.059,8),low-.012,low+.033)

        if kick:
            # A narrow toe board between the last post and each outer
            # return, above the socket and outside the clear stair width.
            cut(last+.13,t,high+height,(0,1))
        for i,(s,y) in enumerate(run[:-1] if handrail else run):
            if kick and s <= last:
                continue
            p = directions[max(0,i-1)]
            q = directions[min(i,len(directions)-1)]
            normal = shift((0,0),left(shift(p,q)),1/(1+dot(p,q)))
            cut(s,y,rail_grade(s)+height,normal)

        if handrail:
            assert Polygon(beam).contains(Point(pt(end,outer)).buffer(.068))
            center = high+height-radius
            for i in range(1,5):
                angle = i*pi/8
                cut(end,outer-side*radius*(1-sin(angle)),center+radius*cos(angle),
                    (-side,0),(0,side*sin(angle),cos(angle)))
            cut(end,outer,underside-seat,(-side,0),(0,side,0))
            detail.prism("Galvanised",disk(pt(end,outer),.065,8),underside-.012,underside+.045)
        for before,after in zip(sections,sections[1:]):
            fold(part,"Pole",before,after,False)

    for side in (-1,1):
        t = side*(w-.062)
        for i in range(0,steps,4):
            s,z = first+i*going+.13,low+(i+1)*rise
            corners = disk((s,t),.031,4,pi/4)
            base = [xyz(x,y,z) for x,y in corners]
            cap = [xyz(x,y,rail_grade(x)+grip-stock/2+seat) for x,y in corners]
            fold(rail,"Rim",base,cap,False)
            detail.prism("Galvanised",disk(pt(s,t),.059,8),z-.012,z+.033)
        guard(side,rail,grip,stock,handrail=True)
        for height in (.64,.29):
            guard(side,fill,height,.036)
        guard(side,rail,.10,.026,kick=True)
    print("STAIR",steps,"risers",round(rise,4),"going",round(going,4),"top",high)
    # Keep the shoulders and rail bends beyond the viewer's 2 m near plane.
    site.camera("Stair approach",xyz(-.55,-7.75,low+1.62),xyz(4.35,0,2.65))
    site.camera("Stair return",xyz(L+3.25,.52,high+1.62),xyz(5.15,0,3.08))
    site.camera("Raised return",xyz(L+2.64,0,high+2.59),xyz(5.25,0,3.02))


def high_trail(site):
    """Close the exposed sides of the retained path through the bunker."""
    key = "w885368451"
    # The tile carries the entire walking surface. At both portals the
    # verge stops short of the building, leaving a visible 35 cm void.
    # Use only vertical faces on the union perimeter, including the bends.
    line = site.axes[key]
    window = LineString(line[1:4]).buffer(5)
    edge = orient(site.roads[key]).exterior.intersection(window)
    part = site.part(4,key+" | Portal approach subgrade")
    top = .32+.015*WIDTH[key]
    for strip in get_parts(edge):
        for a,b in zip(strip.coords,strip.coords[1:]):
            assert all(abs(site.e.ground(blend(a,b,f))) < .001
                       for f in grade_stations(a,b,0,1))
            part.face("Course",(*a,-.06),(*b,-.06),(*b,top),(*a,top))


class Edge:
    """One outside edge with the viewer's 12 m subdivisions and end offsets."""
    def __init__(self, site, key, a, b, side):
        self.site, self.key, self.side = site, key, side
        self.tags = site.e.features[key]["tags"]
        self.foot = self.tags["highway"] == "footway"
        self.rustic = self.tags.get("surface") in ("ground", "unpaved")
        self.bay = key in (PUNTA, CALLE, HOTEL, "w661613315", "w661613314",
                           "w863562486", "w863562487", "w1314957017", "w1314957018")
        self.depth = .14 if self.rustic else (.25 if self.foot else .19)
        self.rise = .04 if self.rustic else (.017 if self.foot else .115)
        self.length = dist(a,b)
        self.u = unit(a,b)
        width = WIDTH[key]
        self.pt = frame(shift(a,left(self.u),side*(width/2+.003)),self.u)
        n = ceil(self.length/12)
        self.knots = [-.09*width]+[i*self.length/n for i in range(1,n)]+[self.length+.09*width]
        self.heights = [site.e.ground(self.pt(s,-side*.003))+.32+width*.015
                        for s in self.knots]

    def deck(self,s):
        i = bisect_right(self.knots,s)
        a,b = self.knots[i-1:i+1]
        return self.heights[i-1]+(self.heights[i]-self.heights[i-1])*(s-a)/(b-a)

    def exposed(self,start,end):
        """Remove just the intervals where the retained paving enters ground."""
        cuts = {start,end,*(s for s in self.knots if start<s<end)}
        for t in (0,self.side*self.depth):
            cuts.update(grade_stations(self.pt(start,t),self.pt(end,t),start,end))
        stations = sorted(cuts)
        spans = []
        for x,y in zip(stations,stations[1:]):
            a,b = x,y
            for t in (0,self.side*self.depth):
                u = self.deck(x)-self.site.e.ground(self.pt(x,t))-.035
                v = self.deck(y)-self.site.e.ground(self.pt(y,t))-.035
                if max(u,v)<=0:
                    b = a
                    break
                if u<0:
                    a = max(a,x+(y-x)*u/(u-v))
                if v<0:
                    b = min(b,x+(y-x)*u/(u-v))
            if b>a:
                if spans and abs(spans[-1][1]-a)<1e-6:
                    spans[-1] = spans[-1][0],b
                else:
                    spans.append((a,b))
        if spans!=[(start,end)]:
            self.site.crests.add(self.key)
            print("Crest held",self.key,self.side,round(end-start-sum(b-a for a,b in spans),2))
        return spans

    def strips(self, avoid):
        # Erode the clear interval on the centre of the strip by half its
        # breadth. Check the resulting actual rectangle before accepting.
        half = self.depth/2
        inset = .15 if self.foot else .32
        if self.length < 2*inset+.65:
            return
        # At the second parking spur only the terminal shoulders clear
        # parking. Stay inside the 36 cm end extension of the base mesh.
        limit = self.length+(.24 if self.key=="w1314957018" else -inset)
        line = LineString([self.pt(s,self.side*half) for s in (inset,limit)])
        trimmed = line.difference(avoid[half])
        for seg in get_parts(trimmed):
            if seg.length < .60:
                continue
            start,end = sorted(along(self.pt(0,0),p,self.u) for p in (seg.coords[0],seg.coords[-1]))
            start += .025
            end -= .025
            lo,hi = sorted((0,self.side*self.depth))
            shape = Polygon([self.pt(s,t) for s,t in
                             ((start,lo),(end,lo),(end,hi),(start,hi))])
            if shape.intersects(self.site.block) or any(
                    shape.intersects(other) for other in self.site.taken):
                continue
            for a,b in self.exposed(start,end):
                if b-a>=.55:
                    self.site.taken.append(Polygon([self.pt(s,t) for s,t in
                                            ((a,lo),(b,lo),(b,hi),(a,hi))]))
                    yield a,b

    def border(self, start, end):
        site, key = self.site, self.key
        site.coverage[key] += end-start
        site.edges.append((self,start,end))
        # Use warmer coloured finishes toward the waterfront. No paint on
        # the base surface. Rustic trails get a low sleeper edge.
        if self.foot:
            red = key in ("w1350910030","w1547761479","w1120835270","w1120835271")
            color = ("Oxide" if red and self.side==1 else "Washed")
            if self.rustic:
                color = "Board" if self.side==1 else "Fibre"
        elif self.bay:
            color = "Sun" if key!=CALLE or self.side==1 else "Ochre wash"
        else:
            color = "Cast" if self.rustic else "Cement"
        # Keep the highest rail's foundation in the far silhouette.
        # At middle distance keep the coastal and sloping sidewalk margins.
        if key=="w1547761485" and max(self.heights)>19.7:
            level = ""
        elif self.bay or (self.foot and not self.rustic and end-start>9):
            level = "Mid "
        else:
            level = "Near "
        part = site.part(4 if self.foot else 3,level+key+" | "+(
            "Trail edging" if self.rustic else "Margins" if self.foot else "Kerb returns"))
        seam = site.part(7,"Near "+key+" | Expansion joints")
        run = end-start
        taper = min(run*.26, .42 if self.foot else .81)
        lo,hi = sorted((0,self.side*self.depth))

        def surface(s):
            return self.deck(s)+.009+(self.rise-.009)*min(1,(s-start)/taper,(end-s)/taper)

        def section(s):
            top = surface(s)
            p,q = self.pt(s,lo), self.pt(s,hi)
            return (*p,top), (*q,top)

        knots = [start,start+taper,end-taper,end]
        knots += [s for s in self.knots if start<s<end and min(abs(s-v) for v in knots)>.012]
        knots.sort()
        bases = [min(site.e.ground(self.pt(s,t)) for t in (lo,hi)) for s in knots]
        embed = [.085]*len(knots)
        probes = []
        for i,(a,b) in enumerate(zip(knots,knots[1:])):
            for t in (lo,hi):
                for s in grade_stations(self.pt(a,t),self.pt(b,t),a,b):
                    h = site.e.ground(self.pt(s,t))
                    fitted = bases[i]+(bases[i+1]-bases[i])*(s-a)/(b-a)
                    depth = fitted-h+.085
                    for j in (i,i+1):
                        embed[j] = max(embed[j],depth)
                    site.counts["edge probes"] += 1
                    assert h<surface(s)
                    probes.append((i,(s-a)/(b-a),h))
        sections = []
        for i,s in enumerate(knots):
            # The minimum grade on this island is zero. Limit buried
            # depth at sea level so all LODs share the same lowest footing.
            z = max(-.12,bases[i]-embed[i])
            a,b = section(s)
            sections.append((a,b,(*b[:2],z),(*a[:2],z)))
        for i,f,h in probes:
            assert sections[i][2][2]*(1-f)+sections[i+1][2][2]*f < h-.015
        a,b,c,d = sections[0]
        part.face("Cast",a,b,c,d)
        a,b,c,d = sections[-1]
        part.face("Cast",d,c,b,a)
        for (a,b,c,d),(u,v,w,x) in zip(sections,sections[1:]):
            part.face(color,a,u,v,b)
            # Painted upstand toward traffic and the top 145 mm of the
            # verge side. Expose the weathered concrete backing below it.
            if self.bay:
                def back(p):
                    return (*p[:2],p[2]-.145)
                if self.side==1:
                    part.face(color,d,x,u,a)
                    part.face(color,b,v,back(v),back(b))
                    part.face("Cast",back(b),back(v),w,c)
                else:
                    part.face(color,b,v,w,c)
                    part.face(color,back(a),back(u),u,a)
                    part.face("Cast",d,x,back(u),back(a))
            else:
                part.face("Course" if self.foot else color,d,x,u,a)
                part.face("Course" if self.foot else color,b,v,w,c)
        count = max(1,round(run/(1.72 if self.foot else 2.65)))
        for i in range(1,count):
            s = start+run*i/count
            if min(abs(s-k) for k in knots)<.04:
                continue
            a,b = section(s-.014)
            c,d = section(s+.014)
            u,v = [(x,y,z+.005) for x,y,z in section(s)]
            seam.face("Joint",a,u,v,b)
            seam.face("Joint",u,c,d,v)


def borders(site):
    # Crossing and access cuts through a long kerb take precedence over
    # repeating pavement details. Widen adjacent road exclusions at junctions.
    check()
    blocks = {d: site.block.buffer(d,quad_segs=12) for d in (.07,.095,.125)}
    for key in site.e.area["refs"]:
        if key in (TRACK,STEPS):
            continue
        axis = site.axes[key]
        nearby = [poly for k,poly in site.roads.items() if k!=key and
                  poly.distance(site.roads[key]) < 1.8]
        # Only short corner caps fit before the parking polygon at the
        # second spur. Leave the driveway and full turning throat open.
        clearance = union_all(nearby).buffer(.08 if key=="w1314957018" else .7)
        keep = {}
        for a,b in zip(axis,axis[1:]):
            for side in (-1,1):
                edge = Edge(site,key,a,b,side)
                half = edge.depth/2
                if half not in keep:
                    keep[half] = blocks[half].union(clearance.buffer(half))
                for start,end in edge.strips(keep):
                    edge.border(start,end)
    print("EDGES total",len(site.edges),"spans")
    for key in site.e.area["refs"]:
        if key not in (TRACK,STEPS):
            print(key,"margin m",round(site.coverage[key],2))


def reserve(site, shape, clearance):
    if shape.intersects(site.block) or shape.distance(site.buildings)<clearance:
        return False
    if any(shape.intersects(other) for other in site.taken):
        return False
    site.taken.append(shape)
    return True


def fixture(site, key, p, z, kind):
    """Cast plinth, shaded lens and weather cap, proportions estimated."""
    tall = kind=="lantern"
    light = kind=="low light"
    r = .39 if tall else .19
    if not reserve(site, Point(p).buffer(r+.035), 2 if tall else 1.25):
        return
    site.counts[kind] += 1
    whole = site.part(6, ("" if tall else "Mid ")+key+" | "+kind)
    trim = site.part(6,"Near "+key+" | "+kind+" collars")
    detail = site.part(6,"Near "+key+" | "+kind+" hardware")
    def ring(radius,h,n=6):
        return [(*q,z+h) for q in disk(p,radius,n,pi/n)]
    floor_z = min(site.e.ground(q) for q in disk(p,r,8))
    plinth = disk(p,.34 if tall else .172,4,pi/4)
    whole.prism("Cast",plinth,min(floor_z,z)-.13,z+.065,"Cement")
    if tall:
        # Dark tapered post with a square, splayed lantern like the
        # coastal approach. No lighting engine or sign geometry.
        fold(whole,"Pole",ring(.12,.04),ring(.068,3.14))
        fold(trim,"Rim",ring(.165,.057,8),ring(.134,.54,8))
        fold(detail,"Pole",ring(.146,.52,8),ring(.11,.61,8))
        fold(trim,"Pole",ring(.074,3.025,8),ring(.196,3.19,8))
        low,high = ring(.177,3.125,4),ring(.267,3.55,4)
        fold(whole,"Diffuser",low,high,False)
        for a,b in zip(low,high):
            member(detail,"Pole",a,b,.028)
        eaves = ring(.337,3.55,4)
        whole.face("Rim",*reversed(eaves))
        fold(whole,"Pole",eaves,ring(.046,3.755,4))
        fold(trim,"Pole",ring(.067,3.74),ring(.022,3.87))
        for d in disk(p,.207,4,pi/4):
            detail.prism("Rim",disk(d,.019,6),z+.05,z+.089)
    elif light:
        fold(whole,"Pole",ring(.115,.052),ring(.094,.726),False)
        fold(whole,"Diffuser",ring(.094,.726),ring(.094,.853),False)
        fold(whole,"Rim",ring(.134,.853),ring(.071,.912))
        whole.face("Pole",*reversed(ring(.134,.853)))
        fold(trim,"Rim",ring(.102,.70,8),ring(.106,.745,8))
        for h in (.775,.818):
            fold(detail,"Pole",ring(.102,h,8),ring(.102,h+.012,8))
    else:
        whole.prism("Sun",disk(p,.089,6),z+.05,z+.725,"Ochre wash")
        trim.prism("Pole",disk(p,.098,8),z+.535,z+.608)
        detail.prism("Salt",disk(p,.097,8),z+.63,z+.662)
        fold(detail,"Rim",ring(.109,.055,8),ring(.104,.154,8))


def hillside(edge, start, end):
    site, key = edge.site, edge.key
    t = edge.side*(edge.depth+.16)
    a,b = edge.pt(start,t),edge.pt(end,t)
    if not reserve(site,LineString([a,b]).buffer(.108),1.3):
        return
    site.counts["rail runs"] += 1
    level = "" if max(edge.heights)>19.7 else "Mid " if key=="w1547761485" else "Near "
    part = site.part(5,level+key+" | Downhill rail")
    trim = site.part(5,"Near "+key+" | Kneerail and shoes")
    knots = [start]+[k for k in edge.knots if start+.3<k<end-.3]+[end]
    for i,(s,v) in enumerate(zip(knots,knots[1:])):
        count = ceil((v-s)/2.2)
        for j in range(int(i>0),count+1):
            d = s+(v-s)*j/count
            p = edge.pt(d,t)
            z = edge.deck(d)
            bottom = min(site.e.ground(q) for q in disk(p,.09))-.095
            part.prism("Rim",disk(p,.049,4,pi/4),bottom,z+.95)
            trim.prism("Cast",disk(p,.09,6),bottom+.03,z+.055)
        for obj,h,size in ((part,.973,.066),(trim,.54,.038)):
            member(obj,"Rim" if obj==part else "Galvanised",
                   (*edge.pt(s,t),edge.deck(s)+h),(*edge.pt(v,t),edge.deck(v)+h),
                   size,i==0,i==len(knots)-2)


def furniture(site):
    # Reserve road and path widths first. Leave junction mouths and
    # building approaches open. Lights are sparse outside La Playita.
    for edge,a,b in site.edges:
        length = b-a
        key = edge.key
        def place(fraction,kind):
            s = a+fraction*length
            offset = .78 if kind=="lantern" else .52
            fixture(site,key,edge.pt(s,edge.side*offset),edge.deck(s),kind)

        if key==PUNTA and edge.side==-1 and length>20:
            for i in range(ceil(length/38)):
                place((i+.5)/ceil(length/38),"lantern")
        elif key==HOTEL and edge.side==-1 and length>8:
            for f in (.19,.42,.67,.88):
                place(f,"bollard")
        elif key==CALLE and edge.side==1 and length>20:
            place(.36,"low light")
        elif key in ("w1350910030","w1120835270") and edge.side==1 and length>9:
            place(.5,"low light")
        elif key in ("w661613315","w661613314","w1314957017") and length>=7:
            place(.34,"bollard")
            place(.68,"bollard")
        elif key=="w1547761485" and edge.side==1 and length>12 and (
                abs(edge.deck(a)-edge.deck(b))>.95):
            hillside(edge,a+.95,b-.95)
        elif key in ("w1547761479","w1547761483","w1547761480","w1547761484"):
            if edge.side==-1 and length>7 and abs(edge.deck(a)-edge.deck(b))>.95:
                hillside(edge,a+.9,b-.9)
    # A few low shielded pools of colour off the gravel. No portal,
    # seating in the woods or invented trailhead markers.
    line = site.axes[TRACK]
    for i,f in ((0,.4),(2,.4),(5,.61),(8,.56)):
        a,b = line[i:i+2]
        p = shift(blend(a,b,f),left(unit(a,b)),-2.41)
        fixture(site,TRACK,p,site.e.ground(p)+.35,"low light")


def model(e):
    assert PLAN["pin"]=="1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    assert e.area["base"]==[-1240,6080] and not e.area["suppress"]
    assert len(set(e.area["refs"]))==37
    assert PLAN["estimatedWidths"]=={TRACK:3.2,STEPS:1.55}
    assert all(WIDTH[k]==v for k,v in PLAN["estimatedWidths"].items())
    scene = e.kit.bpy.context.scene
    e.kit.CREDIT += " Original artwork © 2027 Open PTY contributors, CC BY 4.0."
    scene["Credit"] = e.kit.CREDIT
    scene["Scope"] = "Z1 Naos #1592 | Senderos de la isla | quick, combined review pending"
    scene["Survey"] = ("OSM Panama 2026-12-26. Original service and foot surfaces retained. "
                       "Gravel 3.20 m and stairs 1.55 m use plan estimates despite width tags 5 and 2. "
                       "All fittings, materials beyond tags and occluded details estimated.")
    scene["Sources"] = "naos.plan.json | "+", ".join(
        k+" v"+str(e.features[k]["v"]) for k in e.area["refs"])
    site = Site(e)
    gravel(site)
    stairs(site)
    high_trail(site)
    borders(site)
    furniture(site)
    retained = sorted(k for k in e.area["refs"] if not site.coverage[k])
    scene["Retained without additions"] = ", ".join(retained)+" | protected verge"
    scene["Crest gaps"] = ", ".join(sorted(site.crests))+" | base surface enters terrain locally"
    scene["Side connection"] = "Estimated gravel apron at w1121054096. Retained pavement +0.35 m."
    print("RETAINED ONLY",retained)
    print("COUNTS",dict(site.counts))
    print("COVERAGE",len(site.coverage),"of",len(e.area["refs"]))
    site.camera("Overview",(295,-56,180),(155,-140,1))
    for key,i,j in ((PUNTA,3,4),(HOTEL,0,2)):
        a,b = site.axes[key][i],site.axes[key][j]
        site.camera(key,(*a,e.ground(a)+2.03),(*b,e.ground(b)+1.14))
    for item in site.parts.values():
        if item.faces:
            item.finish()


if __name__ == "__main__":
    build(NAME,PLAN,model,PAINT,GROUPS)
