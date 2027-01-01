# SPDX-License-Identifier: GPL-3.0-or-later
"""Z1 #1592 · Isla Naos, Punta Culebra y la terminal. Quick pass, 2027-01-01.

Original artwork © Open PTY contributors, CC BY 4.0.
naos.plan.json © OpenStreetMap contributors, ODbL 1.0, Panama 2026-12-26.
Viewer grade from modified Copernicus GLO-30 (EGM2008). See SOURCES.md.

The screened approach (culebraentrada-0/1, culebragarita-1) does not
resolve the buildings inside. Local analogues only: pale panels, shaded
strips and broad eaves at naosstri-0, low utility returns at naosgarita-0,
deep warm fascias at naosplayita-0 and naosranchito-1. The Calzada,
marina and sendero views give street context. No image material used.
All openings, spans, supports, finishes and untagged profiles are estimates.
No inference of public access, exhibits, water surfaces or measured grade.
2027-01-01 revision: fit four estimated aprons to the retained paving and
frame the institute drive. Screen length and planting positions estimated.
2027-01-01 review: return the sill edges to grade, close the dome junction
and layer the gate screen. The trail junction finish is illustrative.
"""
import json
from math import ceil, dist, floor, pi
from pathlib import Path

from shapely import LineString, MultiPoint, Polygon, union_all
from shapely.ops import split

from cinta import Part, blend, disk, left, positive, shift, unit
from cinta_host import build, check


PLAN = json.loads(Path(__file__).with_name("naos.plan.json").read_text())
SITE = "naosculebra"
# One opening each. Index the ends of the retained straight tile segment
# in the full extract (the lower trail drops two intermediate vertices).
APPROACHES = {
    "w1550644000": ("w885366834", 1, 4),
    "w186580229": ("w1120835272", 0, 1),
    "w186580212": ("w1120835270", 6, 7),
    "w186580208": ("w1314957017", 0, 1),
}
COLLECTIONS = ["Terminal | approach", "Terminal | east hall", "Service court",
               "Bunkers and tank", "Turtle and garden shelters",
               "LepiDome", "TouchPool and aquarium"]
PAINT = {
    "Limewash": ("Paint", "e8e6ce"), "Celadon": ("Paint", "c2d9c9"),
    "Ivory": ("Paint", "fff3d6"), "Sage": ("Paint", "9cb5a2"),
    "Terracotta": ("Paint", "ca7855"), "Ochre trim": ("Paint", "deab60"),
    "Coral": ("Paint", "cf5339"), "Oxide": ("Paint", "ac402e"),
    "Sail": ("Paint", "eee7ca"), "Canvas": ("Paint", "d3dccc"),
    "Canvas blue": ("Paint", "8ebeba"), "Lagoon trim": ("Paint", "287a7c"),
    "Hardwood": ("Paint", "8e5035"), "Honey": ("Paint", "b97946"),
    "Pewter": ("Metal", "829391"), "Zinc": ("Metal", "b2bbb5"),
    "Shutter": ("Metal", "485958"), "Gutter": ("Metal", "42565a"),
    "Bronze": ("Metal", "6a5744"), "Aluminium": ("Metal", "d5dcce"),
    "Bottle": ("Glass", "21474b"), "Bay": ("Glass", "3c7177"),
    "Fern glass": ("Glass", "598e80"), "Turquoise": ("Glass", "74aba0"),
    "Sky mesh": ("Glass", "a5c9bd"), "Sea": ("Glass", "4d8694"),
    "Trail edge": ("Concrete", "896952"), "Course": ("Concrete", "837569"),
    "Salt": ("Concrete", "d7d7c6"), "Ash": ("Concrete", "a19f90"),
    "Flint": ("Concrete", "838579"), "Lichen": ("Concrete", "737b69"),
    "Reveal": ("Concrete", "616961"), "Basalt": ("Concrete", "4f5854"),
    "Deep shade": ("Concrete", "333f3f"), "Lintel": ("Concrete", "bdbaab"),
}


def edges(ring):
    return zip(ring, ring[1:] + ring[:1])


def outline(shape):
    assert shape.is_valid and not shape.interiors
    return positive(list(shape.exterior.coords)[:-1])


def inset(ring, depth):
    result = outline(Polygon(ring).buffer(-depth, join_style="mitre"))
    start = min(range(len(result)),key=lambda i: dist(result[i],ring[0]))
    return result[start:]+result[:start]


def band(part, color, low, high):
    for (a, b), (c, d) in zip(edges(low), edges(high), strict=True):
        part.face(color, a, b, d, c)


def level(ring, z):
    return [(*p, z) for p in ring]


def beam(part, color, a, b, width, depth=None, open_end=False, open_start=False):
    """Inclined rectangular section with plumb ends."""
    side = left(unit(a[:2], b[:2]))
    ends = [shift(p, side, s*width/2) for p, s in ((a,-1),(b,-1),(b,1),(a,1))]
    dz = (depth or width)/2
    lo, hi = [[(*p, q[2]+h) for p, q in zip(ends, (a,b,b,a))] for h in (-dz, dz)]
    part.face(color, *reversed(lo))
    part.face(color, *hi)
    for j, ((p,q),(r,t)) in enumerate(zip(edges(lo),edges(hi))):
        if not (j==1 and open_end or j==3 and open_start):
            part.face(color,p,q,t,r)


class Edge:
    """Looking at a counterclockwise wall, positive depth goes inside."""
    def __init__(self, a, b):
        self.a, self.u, self.length = a, unit(a,b), dist(a,b)
        self.v = left(self.u)

    def at(self, x, y=0):
        return shift(shift(self.a, self.u, x), self.v, y)

    def depth(self, p):
        return sum((x-y)*v for x,y,v in zip(p, self.a, self.v))

    def strip(self, part, color, x, end, y, back, z, top):
        assert x < end and y < back
        part.prism(color, [self.at(x,y), self.at(end,y),
                           self.at(end,back), self.at(x,back)], z, top)


class Building:
    def __init__(self, env, key, collection, name, estimate=None):
        self.env, self.key = env, key
        row = env.features[key]
        self.tags = row["tags"]
        self.height = float(self.tags.get("height", estimate))
        assert self.tags.get("building:levels", "1") == "1"
        points = env.way(key)
        # Retain the first mapped corner even if winding was reversed.
        ring = positive(points)
        start = ring.index(points[0])
        self.ring = ring[start:] + ring[:start]
        self.shape = Polygon(self.ring)
        self.parts = []
        self.collection = collection
        self.name = key + " | " + name
        self.body = self.part("", "Structure")
        self.mid = self.part("Mid ", "Shading and frames")
        self.near = self.part("Near ", "Joinery")
        self.roof = self.part("", "Roof")
        # The whole footprint sits on a level patch of the *display* mesh.
        # Check every corner of every enclosing 5 m cell, including the
        # diagonal break. Do not silently assume the next grade is level.
        west, south, east, north = self.shape.bounds
        x, z = env.area["base"]
        self.grade = env.ground(self.ring[0])
        for i in range(floor((x+west)/5), ceil((x+east)/5)+1):
            for j in range(floor((z-north)/5), ceil((z-south)/5)+1):
                assert abs(env.ground((5*i-x,z-5*j))-self.grade) < 1e-6, key
        self.foot = -.045
        # Lift the short thresholds to the adjoining display paths. The
        # terminal has room for a gradual incline from its original sill.
        self.sill = .35 if key in APPROACHES and key != "w186580208" else .018

    def part(self, prefix, title):
        part = Part(self.collection, prefix+self.name+" | "+title)
        self.parts.append(part)
        return part

    def edge(self, index):
        return Edge(self.ring[index], self.ring[(index+1)%len(self.ring)])

    def finish(self):
        reserve = self.env.reserve
        shape = self.shape.buffer(.001)
        for part in self.parts:
            if not part.faces:
                continue
            pts = list(part.points)
            # Check actual faces, including trims, with full plan widths.
            for face in part.faces:
                corners = [pts[i] for i in face]
                projection = MultiPoint([p[:2] for p in corners]).convex_hull
                assert shape.covers(projection) or (
                    len(face)>4 and shape.covers(Polygon([p[:2] for p in corners]))
                ), (part.name, corners)
                if min(p[2] for p in corners) < 2.25:
                    assert reserve.disjoint(projection), (part.name, corners)
            part.points = [(x,y,z+self.grade) for x,y,z in pts]
            part.finish()
            obj = self.env.kit.bpy.data.objects[part.name]
            obj["OSM"] = f"{self.key} v{self.env.features[self.key]['v']}"
            obj["Height m"] = self.height
            obj["Height basis"] = "OSM" if "height" in self.tags else "estimated"
            obj["Pass"] = "quick · illustrative elevations and entrances"
            obj["Building"] = self.tags["building"]
            obj["OSM roof"] = self.tags.get("roof:shape","unspecified")
        assert abs(max(z for p in self.parts for x,y,z in p.points)
                   - self.grade - self.height) < .001, self.key

    def pier(self, p, top, radius, color, sides=4, phase=pi/4):
        """Open-ended shafts bear into the display surface and roof."""
        ring = disk(p, radius, sides, phase)
        band(self.body, color, level(ring,self.foot), level(ring,top))
        shoe = disk(p, radius*1.31, sides, phase)
        band(self.mid, "Flint", level(shoe,-.025), level(shoe,.23))
        for (a,b),(c,d) in zip(edges(shoe),edges(ring)):
            self.mid.face("Lintel", (*a,.23), (*b,.23), (*d,.23), (*c,.23))
        band(self.near, "Bronze", level(disk(p,radius*1.22,sides,phase),.225),
             level(ring,.322))


def dome_returns(s, pad, lip, top):
    """Close the three notches immediately across and beside the dome sill.

    Coordinates in metres along/inward from the retained w885366834 edge.
    Pair the inside and outside corners of each tapered sendero end at the
    w885368451 junction. Tuck the paving just under the two tile strips.
    """
    for inside, outside, bend in [
        ([(.190,-2.776),(1.209,-2.004)], [(.325,-2.814),(1.209,-2.144)],
         (.39,-1.985)),
        ([(-2.773,-2.816),(-2.052,-3.341)], [(-2.696,-2.933),(-2.187,-3.303)],
         (-1.68,-2.065)),
        ([(-1.30,.003),(-2.30,.012),(-3.058,-.597)],
         [(-1.30,.143),(-2.35,.152),(-3.135,-.480)],
         (-2.01,-.44)),
    ]:
        inner = [lip.at(*p) for p in inside]
        outer = [lip.at(*p) for p in outside]
        a,b = inner[0],inner[-1]
        c,d = outer[0],outer[-1]
        # A narrow underlap along the two incoming roads hides rounding at
        # the seam. No new surface sits on top of the retained path.
        p,q = [shift(v,unit(w,v),.012) for v,w in ((a,c),(b,d))]
        patch = positive([*inner,q,lip.at(*bend),p])
        pad.face("Salt",*level(patch,s.grade+top))
        ring = positive(inner+outer[::-1])
        low = [(*v,s.env.ground(v)-.022) for v in ring]
        high = level(ring,s.grade+top+.013)
        band(pad,"Course",low,high)
        pad.face("Trail edge",*high)


def apron(s, wall, x, end):
    """Continue the recessed sill to the retained path and close both sides."""
    key, i, j = APPROACHES[s.key]
    points = s.env.way(key)
    path = Edge(points[i], points[j])
    width = PLAN["widths"][key]
    # Work along the paving edge, positive depth toward the building.
    center = wall.at((x+end)/2)
    side = 1 if path.depth(center) > 0 else -1
    origin = shift(center,path.v,side*width/2-path.depth(center))
    lip = Edge(origin,shift(origin,path.u,side))
    alignment = sum(a*b for a,b in zip(wall.v,lip.v))
    assert alignment > .9
    top = .32 + .015*width - .004
    pad = Part(s.collection, s.key+" | Estimated apron to "+key)

    # The two short approaches meet breaks in existing edging. Run square
    # past the ends of the sleepers/margins before turning to the jambs.
    cuts = {"w1550644000": (-1.30,.725,.143),
            "w186580212": (-.677,1.00,.254)}
    a,d = wall.at(x),wall.at(end)
    if s.key in cuts:
        start,stop,depth = cuts[s.key]
        b,c = lip.at(start,depth),lip.at(stop,depth)
    else:
        b,c = [shift(p,wall.v,-lip.depth(p)/alignment) for p in (a,d)]
    # Match Batch.street in src/geometry.js, 15 mm under the tile and
    # 4 mm below it. Keep the same Salt finish across the full opening.
    p,q = [shift(v,lip.v,-lip.depth(v)-.015) for v in (b,c)]
    A,D = [(*v,s.grade+s.sill) for v in (a,d)]
    B,C,P,Q = level([b,c,p,q],s.grade+top)
    pad.face("Salt",A,B,C)
    pad.face("Salt",A,C,D)
    pad.face("Salt",B,P,Q,C)
    # A flush nosing over a plumb foundation replaces the diagonal wedge.
    # The wall plinth already closes the rear of the slab.
    for u,v in ((A,B),(B,P),(P,Q),(Q,C),(C,D)):
        lo,hi = [(*w[:2],s.env.ground(w[:2])-.022) for w in (u,v)]
        m,n = [(*w[:2],max(w[2]-.074,base[2]+.01)) for w,base in ((u,lo),(v,hi))]
        pad.face("Salt",m,n,v,u)
        pad.face("Flint",lo,hi,n,m)
    if s.key == "w1550644000":
        dome_returns(s,pad,lip,top)
    pad.finish()
    obj = s.env.kit.bpy.data.objects[pad.name]
    obj["OSM"] = f"{s.key} v{s.env.features[s.key]['v']}"
    obj["Joint"] = f"{key} v{s.env.features[key]['v']} · estimated connection"


def portal(s, wall, x, end, h, recess, finish, door=True):
    """A real void with jambs, underside, sill and inset leaf or lights."""
    low = s.sill if door else h*.435
    if door and s.key in APPROACHES:
        assert h-low >= 2.05
        apron(s,wall,x,end)
    a, b = wall.at(x), wall.at(end)
    c, d = wall.at(x,recess), wall.at(end,recess)
    for p,q in ((a,c),(d,b)):
        s.body.face("Reveal", (*p,low), (*q,low), (*q,h), (*p,h))
    s.body.face("Deep shade", (*a,h), (*c,h), (*d,h), (*b,h))
    s.body.face("Salt", (*a,low), (*b,low), (*d,low), (*c,low))
    s.body.face(finish, (*c,low), (*d,low), (*d,h), (*c,h))
    # Frame legs seat just inside the jambs.
    metal = "Gutter" if door else "Aluminium"
    for u in (x+.05,end-.05):
        wall.strip(s.near,metal,u-.043,u+.043,recess-.081,recess+.014,low-.01,h+.012)
    if finish == "Shutter":
        for i in range(1,10):
            z = low+i*(h-low)/10
            wall.strip(s.near,"Basalt",x+.085,end-.085,recess-.038,recess+.01,z,z+.042)
        return
    n = 2 if door else max(2, round((end-x)/.93))
    for i in range(1,n):
        u = x+i*(end-x)/n
        wall.strip(s.near,metal,u-.026,u+.026,recess-.063,recess+.021,low-.008,h+.013)
    z = h-.34 if door else low+.054
    wall.strip(s.near,metal,x+.088,end-.088,recess-.045,recess+.006,z,z+.055)
    if door:
        for u in ((end+x)/2-.116,(end+x)/2+.116):
            wall.strip(s.near,"Ochre trim",u-.022,u+.022,recess-.115,recess+.012,
                       low+.872,low+1.292)
    else:
        wall.strip(s.mid,"Salt",x-.06,end+.06,-.113,recess+.036,low-.083,low+.013)


def elevation(s, a, b, top, color, doors=(), windows=None):
    """Fit unequal banks of recessed windows between structural piers."""
    w = Edge(a,b)
    spans = []
    prev = 0
    for center, width, h, depth, mat in [*doors,(1,0,0,0,None)]:
        x = center*w.length-width/2
        assert prev <= x <= w.length, (s.key,prev,x)
        if windows and x-prev > 2.12:
            pitch, head, glazing = windows
            count = max(1,round((x-prev)/pitch))
            step = (x-prev)/count
            for i in range(count):
                start = prev+i*step
                pier = min(step*.21,.55)
                spans.append((start+pier,start+step-pier,head,.145,glazing,False))
        if width:
            spans.append((x,x+width,h,depth,mat,True))
        prev = x+width
    def panel(x, end, low, high, shade):
        if end > x:
            p,q = w.at(x),w.at(end)
            s.body.face(shade,(*p,low),(*q,low),(*q,high),(*p,high))
    prev = 0
    for x,end,h,depth,mat,door in spans:
        assert h < top
        panel(prev,x,s.foot,top,color)
        panel(x,end,s.foot,s.sill if door else h*.435,"Flint" if door else color)
        panel(x,end,h,top,color)
        portal(s,w,x,end,h,depth,mat,door)
        prev = end
    panel(prev,w.length,s.foot,top,color)


def wall_ring(s, ring, top, color, entries, windows):
    # Match the parallel edge after a mitred setback, including re-entrant corners.
    for a,b in edges(ring):
        i = min(range(len(s.ring)), key=lambda j:
                dist(unit(a,b),s.edge(j).u)*100+abs(s.edge(j).depth(a)))
        elevation(s,a,b,top,color,entries.get(i,()),windows.get(i))


def folded_roof(s, edge, ridge, rise, color, wall=None, finish=None, thick=.16,
                peak=None, pitch=1.15):
    """Cut the exact plan at the ridge. A ridge on the edge gives a shed."""
    peak = s.height if peak is None else peak
    axis = edge if isinstance(edge,Edge) else s.edge(edge)
    reach = max(abs(axis.depth(p)-ridge) for p in s.ring)
    def z(p):
        return peak - rise*abs(axis.depth(p)-ridge)/reach
    def panels(ring):
        if not rise or not ridge:
            return [ring]
        line = LineString([axis.at(-80,ridge),axis.at(80,ridge)])
        return [outline(q) for q in split(Polygon(ring),line).geoms]
    for panel in panels(s.ring):
        s.roof.face(color,*[(*p,z(p)) for p in panel])
        s.roof.face("Ivory",*[(*p,z(p)-thick) for p in reversed(panel)])
    def courses(ring):
        for a,b in edges(ring):
            u,v = axis.depth(a)-ridge,axis.depth(b)-ridge
            if rise and ridge and u*v<0:
                c = blend(a,b,u/(u-v))
                yield a,c
                yield c,b
            else:
                yield a,b
    for a,b in courses(s.ring):
        s.roof.face("Oxide" if color=="Coral" else "Gutter",
                    (*a,z(a)-thick),(*b,z(b)-thick),(*b,z(b)),(*a,z(a)))
    bottom = peak-rise-thick-.035
    if wall:
        for a,b in courses(wall):
            s.body.face(finish,(*a,bottom),(*b,bottom),
                        (*b,z(b)-thick),(*a,z(a)-thick))
    # Seams terminate inside the perimeter. The roof datum is the highest
    # point, even when the seams follow a very shallow incline.
    if rise > .2 and pitch:
        inner = Polygon(s.ring).buffer(-.14,join_style="mitre")
        for i in range(1,ceil(axis.length/pitch)):
            x = axis.length*i/ceil(axis.length/pitch)
            line = LineString([axis.at(x,-60),axis.at(x,60)])
            for side in panels(outline(inner)):
                cut = line.intersection(Polygon(side))
                if cut.geom_type != "LineString" or cut.length < .5:
                    continue
                a,b = cut.coords[0],cut.coords[-1]
                a,b = shift(a,axis.v,.12),shift(b,axis.v,-.12)
                if dist(a,b)>.2:
                    # Shallow raised standing fold.
                    seam = "Oxide" if color=="Coral" else "Pewter"
                    beam(s.near,seam,(*a,min(z(a),peak-.019)),
                         (*b,min(z(b),peak-.019)),.034,.031)
    return bottom, z


def lightwell(s, axis, x, end, y, back, base, cap):
    """Raised clerestory on the large east hall."""
    axis.strip(s.roof,"Bay",x,end,y,back,base-.06,cap-.105)
    axis.strip(s.roof,"Ivory",x-.48,end+.48,y-.54,back+.54,cap-.18,cap)
    for v in (y,back):
        for i in range(15):
            u = x+.13+i*(end-x-.26)/14
            axis.strip(s.mid,"Sage",u-.068,u+.068,v-.076,v+.076,base-.04,cap-.152)
        axis.strip(s.near,"Gutter",x+.035,end-.035,v-.091,v+.091,base+.14,base+.215)


def terminal(e):
    # The plan has no heights here. Use separate estimated low sections
    # for the approach hall, stepped neighbor, narrow annex and long hall.
    s = Building(e,"w186580208",1,"Arrival gallery",5.85)
    ring = inset(s.ring,1.65)
    low,z = folded_roof(s,2,6.27,1.72,"Zinc",ring,"Sage")
    wall_ring(s,ring,low,"Celadon",{2:[(.45,3.12,2.85,.87,"Bottle")]},
              {i:(4.25,2.77,"Bay" if i%2==0 else "Sea") for i in range(4)})
    w = s.edge(2)
    for x in (.86,5.7,8.22,13.3,17.62,21.68):
        p = w.at(x,.64)
        s.pier(p,z(p)-.085,.226,"Ivory",4,pi/4)
    w.strip(s.mid,"Lagoon trim",.55,21.97,.5,.79,3.58,3.99)
    w.strip(s.near,"Ochre trim",.49,22.03,.451,.566,3.61,3.705)
    for x in (8.22,13.3):
        for direction in (-1,1):
            beam(s.near,"Sage",(*w.at(x,.65),2.91),
                 (*w.at(x+direction*.81,.65),3.71),.11,.19,open_start=True)
    s.finish()

    s = Building(e,"w186580231",1,"Stepped service hall",4.64)
    ring = inset(s.ring,.63)
    low,_ = folded_roof(s,0,0,.83,"Terracotta",ring,"Limewash")
    wall_ring(s,ring,low,"Limewash",{0:[(.71,2.58,2.59,.79,"Bottle")]},
              {0:(4.8,2.62,"Bay"),3:(3.6,2.55,"Bottle"),4:(5.1,2.5,"Bay"),
               5:(4.6,2.51,"Sea"),7:(3.8,2.58,"Bay")})
    w = s.edge(0)
    w.strip(s.mid,"Terracotta",.73,15.56,.24,.79,2.85,3.03)
    for i in range(4):
        x = 1.6+i*3.2
        w.strip(s.near,"Hardwood",x,x+.105,.28,.685,2.58,2.91)
    s.finish()

    s = Building(e,"w186580232",2,"East hall and wing",6.82)
    ring = inset(s.ring,1.09)
    low,_ = folded_roof(s,7,0,0,"Zinc",ring,"Sage",.235,peak=4.82)
    wall_ring(s,ring,low,"Celadon",
              {7:[(.245,3.15,3.06,1.25,"Bottle"),(.85,2.47,3.05,.94,"Bay")],
               2:[(.5,2.12,2.73,.56,"Shutter")]},
              {7:(5.11,3.09,"Sea"),5:(6.16,2.69,"Bay"),6:(4.9,3.08,"Bay"),
               3:(3.27,2.48,"Bottle"),1:(4.12,2.52,"Sea")})
    w = s.edge(7)
    lightwell(s,w,4,39.4,4.1,11.8,4.82,s.height)
    for i in range(11):
        x = .92+4.325*i
        p = w.at(x,.59)
        s.pier(p,4.62,.236,"Salt",4,pi/4)
        w.strip(s.mid,"Sage",x-.109,x+.109,.46,1.19,3.45,4.601)
    w.strip(s.mid,"Ivory",.61,44.6,.22,.48,3.66,4.03)
    w.strip(s.near,"Ochre trim",.65,44.56,.17,.28,3.7,3.795)
    for j in range(3):
        y = .24+j*.19
        w.strip(s.near,"Pewter",.73,44.49,y,y+.115,3.265+j*.105,3.347+j*.105)
    for i in range(10):
        x = 1.2+i*4.35
        beam(s.near,"Gutter",(*w.at(x,.266),3.26),(*w.at(x,1.15),3.86),.065,.1)
    s.finish()


def service(e):
    # ID, description, high point, fascia orientation, ridge distance,
    # rise, overhang, sheet, wall, opening, window banks.
    rows = [
        ("w186580215","North annex",3.95,0,2.91,.86,.48,"Oxide","Limewash",
         (.32,1.49,2.31,.42,"Bay"), {0:(3.27,2.35,"Sea"),2:(4.1,2.41,"Bottle")}),
        ("w1121054019","Court hut",None,0,0,.24,.28,"Zinc","Celadon",
         (.67,1.24,2.16,.36,"Bottle"), {0:(2.7,2.15,"Sea"),3:(2.78,2.08,"Bay")}),
        ("w1121054020","Low return",None,2,0,0,.183,"Limewash","Sage",
         (.24,1.28,2.02,.235,"Shutter"), {2:(4.8,1.95,"Bottle")}),
        ("w186580210","Avenida workshop",4.26,2,0,.76,.51,"Pewter","Celadon",
         (.57,2.83,2.7,.68,"Shutter"), {0:(5.2,2.55,"Sea"),2:(3.62,2.64,"Bay"),
                                       3:(3.25,2.66,"Bottle")}),
        ("w1112173588","Utility",None,1,0,.41,.19,"Zinc","Limewash",
         (.5,1.36,2.09,.32,"Shutter"), {4:(3.54,2.0,"Bottle")}),
        ("w186580212","Touch Q",3.68,2,1.81,.65,.76,"Coral","Limewash",
         (.39,1.56,2.42,.36,"Bay"), {2:(3.6,2.31,"Bottle"),0:(3.1,2.3,"Sea")}),
    ]
    for key,name,h,i,ridge,rise,d,roof,paint,door,lights in rows:
        s = Building(e,key,5 if key in ("w1112173588","w186580212") else 3,name,h)
        wall = inset(s.ring,d)
        low,_ = folded_roof(s,i,ridge,rise,roof,wall,paint,.122,pitch=.79)
        wall_ring(s,wall,low,paint,{i:[door]},lights)
        w = s.edge(i)
        trim = "Ochre trim" if paint=="Celadon" else "Ivory"
        w.strip(s.mid,trim,d,w.length-d,d*.51,d+.07,low-.114,low+.011)
        s.finish()

    s = Building(e,"w1121054021",3,"Court shade")
    _,z = folded_roof(s,0,0,.112,"Zinc",thick=.089)
    w = s.edge(0)
    for y in (.37,5.42):
        for x in (.39,4.32,8.22):
            p = w.at(x,y)
            s.pier(p,z(p)-.055,.098,"Gutter",6)
        h = z(w.at(0,y))
        w.strip(s.mid,"Aluminium",.25,8.33,y-.061,y+.061,h-.172,h-.078)
    for x in (1.7,3.04,5.56,6.97):
        a,b = w.at(x,.39),w.at(x,5.41)
        beam(s.near,"Pewter",(*a,z(a)-.124),(*b,z(b)-.124),.062,.085)
    s.finish()


def bunkers(e):
    # Sendero Alto (layer 1) and two bunker outlines overlap. Its actual
    # vertical relation to the roofs is unverified. Preserve a full clear
    # opening beneath each cap in the current surface-level presentation.
    path = "w885368451"
    passage = LineString(e.way(path)).buffer(PLAN["widths"][path]/2+.46,
                                             join_style="mitre")
    for key,title,edge,h,shoulder,mat,bays in [
        ("w1117875460","Bunkers 1-3",3,4.21,.62,"Lichen",(.16,.5,.84)),
        ("w1120835277","Bunker 4",0,None,.41,"Flint",(.4,)),
        ("w885365051","Bunkers 5-6",0,3.79,.55,"Ash",(.29,.76)),
    ]:
        s = Building(e,key,4,title,h)
        h = s.height
        clear = h-shoulder
        solid = s.shape.buffer(-.39,join_style="mitre").difference(passage)
        face = s.edge(edge)
        for piece in getattr(solid,"geoms",[solid]):
            for a,b in edges(outline(piece)):
                if max(face.depth(a),face.depth(b)) < .4:
                    doors = [(u,2.38 if len(bays)>1 else 1.64,2.28,1.17,"Shutter")
                             for u in bays]
                    elevation(s,a,b,clear,mat,doors)
                    side = Edge(a,b)
                    for u,width,head,depth,_ in doors:
                        x = u*side.length
                        side.strip(s.mid,"Lintel",x-width/2-.29,x+width/2+.29,
                                   -.27,.095,head+.045,head+.254)
                        for j in (-1,1):
                            cx = x+j*(width/2+.174)
                            side.strip(s.mid,"Basalt",cx-.122,cx+.122,
                                       -.236,.07,-.032,head+.09)
                            side.strip(s.near,"Gutter",cx-.074,cx+.074,
                                       -.27,-.204,.42,1.89)
                else:
                    base = "Basalt" if passage.distance(LineString([a,b]))<.001 else mat
                    s.body.face(base,(*a,s.foot),(*b,s.foot),(*b,clear),(*a,clear))
        # Heavy cast edge, battered shoulder and recessed top course.
        skirt = level(s.ring,clear)
        rim = level(s.ring,clear+shoulder*.39)
        top = level(inset(s.ring,.63),h)
        s.roof.face("Deep shade",*reversed(skirt))
        band(s.roof,"Basalt",skirt,rim)
        band(s.roof,"Flint",rim,top)
        s.roof.face(mat,*top)
        for i in range(len(bays)-1):
            x = (bays[i]+bays[i+1])*face.length*.5
            face.strip(s.mid,"Flint",x-.35,x+.35,.073,.5,-.03,clear+.009)
        s.finish()


def tank(e):
    s = Building(e,"w1112173589",4,"Concrete storage tank")
    # Keep the stair endpoint and its approach completely clear. The
    # opening at deck level indicates alignment only, with no new steps.
    steps = LineString(e.way("w1120835276"))
    width = PLAN["estimatedWidths"]["w1120835276"]
    pocket = steps.buffer(width/2+.35, cap_style="square")
    core = s.shape.buffer(-.155,join_style="mitre").difference(pocket)
    ring = outline(core)
    deck = s.height-.84
    band(s.body,"Ash", level(ring,s.foot),level(ring,deck-.28))
    s.roof.face("Reveal",*reversed(level(s.ring,deck-.28)))
    band(s.roof,"Lintel",level(s.ring,deck-.28),level(s.ring,deck))
    s.roof.face("Salt",*level(s.ring,deck))
    def parapet(offset, gap):
        # Retain the vertex at the head of the stairs when cutting the gap.
        path = inset(s.ring,offset)
        assert len(path)==5
        return [shift(path[4],unit(path[4],path[0]),gap), *path[:4],
                shift(path[4],unit(path[4],path[3]),gap)]
    def course(part, color, outer, inner, lo, hi):
        gap = 1.35+outer
        line = parapet(outer,gap)+parapet(inner,gap)[::-1]
        assert Polygon(line).is_valid
        part.prism(color,line,lo,hi)
    course(s.roof,"Flint",.09,.283,deck-.06,s.height)
    course(s.mid,"Salt",.042,.317,s.height-.104,s.height-.012)
    for i,(a,b) in enumerate(edges(s.ring)):
        w = Edge(a,b)
        start = 1.35 if i==4 else .21
        end = w.length-(1.35 if i==3 else .208)
        if w.length>8:
            for j in range(1,ceil((end-start)/3)):
                x = start+j*(end-start)/ceil((end-start)/3)
                w.strip(s.mid,"Lintel",x-.145,x+.145,.054,.29,-.024,deck-.22)
            for z in (.62,2.83):
                w.strip(s.near,"Flint",start,end,.115,.184,z,z+.074)
    s.finish()


def gazebos(e):
    for key,name,i,ridge,rise,r,wood in [
        ("w1120835269","Iguana gazebo",1,2.82,.59,.122,"Gutter"),
        ("w186580216","Garden gazebo",2,3.26,1.74,.18,"Hardwood"),
    ]:
        s = Building(e,key,5,name)
        low,z = folded_roof(s,i,ridge,rise,"Coral",thick=.111,pitch=.69)
        w = s.edge(i)
        for y in (.44,2*ridge-.44):
            h = z(w.at(0,y))
            w.strip(s.mid,wood,.32,w.length-.32,y-.082,y+.082,h-.283,h-.082)
        for x in (.54,w.length*.5,w.length-.54):
            for y in (.44,2*ridge-.44):
                p = w.at(x,y)
                s.pier(p,z(p)-.098,r,wood,6 if r<.15 else 4)
                end = w.at(x,ridge)
                beam(s.mid,wood,(*p,z(p)-.174),(*end,z(end)-.174),.119,.176,open_end=True)
                q = w.at(x*.79+w.length*.105,y)
                if abs(x-w.length*.5)>.01:
                    beam(s.near,"Honey",(*p,low-.69),(*q,z(q)-.178),.082,.127)
            brace = low-.124
            w.strip(s.mid,wood,x-.072,x+.072,.36,2*ridge-.36,brace,brace+.142)
            w.strip(s.near,"Honey",x-.058,x+.058,ridge-.067,ridge+.067,
                    brace+.108,s.height-.142)
            if rise>1:
                for side in (-1,1):
                    a,b = w.at(x,ridge),w.at(x,ridge+side*1.42)
                    beam(s.near,"Hardwood",(*b,z(b)-.15),(*a,brace+.09),.079,.113,open_end=True)
        s.finish()


def facets(part, a, b, c, d, color, thickness):
    """Give a warped fabric or sheet panel a distinct underface."""
    for face in ((a,b,c),(a,c,d)):
        part.face(color,*face)
        part.face("Ivory",*((x,y,z-thickness) for x,y,z in reversed(face)))


def fan(part, ring, tip, colors, thick):
    for i,(a,b) in enumerate(edges(ring)):
        part.face(colors[i%len(colors)],a,b,tip)
        part.face("Canvas",*((x,y,z-thick) for x,y,z in (b,a,tip)))


def hem(part, color, ring, thick):
    band(part,color,[(x,y,z-thick) for x,y,z in ring],ring)


def membrane(s, center, heights, shoulder, tip, anchors, setback, radius, cloth):
    # The mapped nicks and lobes remain visible at every distance. Each
    # alternating raised point has a load path down to an inset post.
    thick = .068
    rim = [(*p,h) for p,h in zip(s.ring,heights,strict=True)]
    hoop = [(*blend(p,center,.49),shoulder+(h-2.5)*.26) for p,h in zip(s.ring,heights)]
    for i,((a,b),(c,d)) in enumerate(zip(edges(rim),edges(hoop))):
        facets(s.roof,a,b,d,c,cloth[i%len(cloth)],thick)
    peak = (*center,tip)
    fan(s.roof,hoop,peak,cloth,thick)
    hem(s.roof,"Lagoon trim",rim,thick)
    for i,(a,b) in enumerate(zip(rim,hoop)):
        p = blend(a,b,setback/.49)
        if i in anchors:
            s.pier(p[:2],p[2]-.055,radius,"Pewter",6)
            q = blend(a,b,.89)
            beam(s.near,"Gutter",(*p[:2],p[2]-.43),(*q[:2],q[2]-.087),.057,.072)
        else:
            p = blend(a,b,.37)
        beam(s.mid,"Aluminium",(*p[:2],p[2]-.097),(*b[:2],b[2]-.097),.078,.09)
        beam(s.near,"Pewter",(*b[:2],b[2]-.092),(*center,tip-.092),.053,.075,open_start=True)
    s.finish()


def shelters(e):
    s = Building(e,"w186580204",5,"Turtle canopy")
    membrane(s,s.shape.centroid.coords[0],[3.17,2.56,3.04,2.56]*4,
             3.09,s.height,range(0,16,2),.093,.105,
             ("Canvas blue","Canvas","Sail","Canvas blue"))
    s = Building(e,"w1120835274",7,"Sail cloth")
    # Inside the visibility kernel of this narrow, concave plan.
    membrane(s,e.local((-959.4,6527.65)),[3,2.77,2.55,2.46,2.78,2.5,2.98,2.59,2.55],
             2.34,2.46,(0,2,4,6,8),.205,.071,("Sail","Canvas","Sail"))


def touch_pool(e):
    s = Building(e,"w186580213",7,"TouchPool pavilion")
    center = s.shape.centroid.coords[0]
    def ring(t,z):
        return [(*blend(p,center,t),z) for p in s.ring]
    eaves = ring(0,3.28)
    high = ring(.63,4.12)
    for (a,b),(c,d) in zip(edges(eaves),edges(high)):
        facets(s.roof,a,b,d,c,"Lagoon trim",.135)
    hem(s.roof,"Gutter",eaves,.135)
    # The raised drum has an inside face visible from the open bays.
    band(s.roof,"Bottle",ring(.63,3.985),ring(.63,4.51))
    band(s.roof,"Reveal",ring(.642,4.51),ring(.642,3.985))
    band(s.roof,"Ivory",ring(.642,3.985),ring(.63,3.985))
    lantern = ring(.567,4.49)
    fan(s.roof,lantern,(*center,s.height),("Pewter","Zinc"),.105)
    hem(s.roof,"Ivory",lantern,.105)
    for i,(a,b) in enumerate(zip(eaves,high)):
        if i in (0,1,2,3,4,6,9,10):
            p = blend(a,b,.165)
            s.pier(p[:2],p[2]-.082,.202,"Hardwood",4)
            q = blend(a,b,.47)
            beam(s.near,"Honey",(*p[:2],p[2]-.96),(*q[:2],q[2]-.195),.124,.175)
        peak = blend(a,b,.991)
        start = blend(a,b,.046)
        beam(s.mid,"Honey",(*start[:2],start[2]-.205),
             (*peak[:2],peak[2]-.205),.137,.179)
        side = disk(b[:2],.099,4)
        s.mid.prism("Ivory",side,3.856,4.498)
    for h in (4.185,4.302):
        band(s.near,"Aluminium",ring(.624,h),ring(.624,h+.042))
        band(s.near,"Pewter",ring(.632,h),ring(.624,h))
        band(s.near,"Aluminium",ring(.624,h+.042),ring(.632,h+.042))
    s.finish()


def lepidome(e):
    s = Building(e,"w1550644000",6,"Butterflies LepiDome")
    center = s.shape.centroid.coords[0]
    def course(scale, h):
        return [(*blend(center,p,scale),h) for p in s.ring]
    def ribs(scale, h, color):
        outside = [p[:2] for p in course(scale+.008,h)]
        inside = [p[:2] for p in course(scale-.008,h)]
        band(s.near,color,level(outside,h-.035),level(outside,h+.035))
        band(s.near,color,level(outside,h+.035),level(inside,h+.035))
        band(s.near,color,level(inside,h-.035),level(outside,h-.035))
    # Lower drum pulled inside the mapped outline at the two trail ends.
    foot = course(.891,s.foot)
    # Preserve 2.10 m above the raised sill. Keep the 5 m tagged crown.
    shoulder = course(.891,2.60)
    for i,(a,b) in enumerate(edges(foot)):
        if i==11:
            elevation(s,a[:2],b[:2],2.60,"Lagoon trim",[(.49,1.84,2.45,.69,"Bottle")])
            w = Edge(a[:2],b[:2])
            w.strip(s.mid,"Ivory",.106,w.length-.106,-.216,.061,2.465,2.57)
        else:
            s.body.face("Flint",a,b,(*b[:2],.39),(*a[:2],.39))
            s.body.face("Fern glass",(*a[:2],.39),(*b[:2],.39),
                        (*b[:2],2.60),(*a[:2],2.60))
        shaft = disk(a[:2],.087,4)
        band(s.mid,"Aluminium",level(shaft,-.032),level(shaft,2.70))
    lower = course(1,2.70)
    # Counterclockwise inner ring to wider outer ring, facing down.
    band(s.roof,"Pewter",shoulder,lower)
    tiers = [lower,course(.916,3.34),course(.715,4.21),course(.394,4.795)]
    for j,(lo,hi) in enumerate(zip(tiers,tiers[1:])):
        for i,((a,b),(c,d)) in enumerate(zip(edges(lo),edges(hi))):
            glass = ("Fern glass","Turquoise","Sky mesh")[j]
            s.roof.face(glass,a,b,d)
            s.roof.face(glass if (i+j)%3 else "Turquoise",a,d,c)
            base = blend(a,c,.04) if j==0 else a
            beam(s.mid,"Aluminium",base,c,.077,.084,open_end=j<2,open_start=j>0)
            beam(s.near,"Pewter",base,d,.038,.042)
    for a,b in edges(tiers[-1]):
        s.roof.face("Sky mesh",a,b,(*center,s.height))
        beam(s.near,"Aluminium",a,(*blend(a[:2],center,.866),4.973),.045,.051,open_start=True)
    for scale,h in [(1,2.70),(.916,3.34),(.715,4.21),(.394,4.795)]:
        ribs(scale-(.011 if scale==1 else .003),h+.023,"Aluminium")
    s.finish()


def aquarium(e):
    s = Building(e,"w186580229",7,"Punta Culebra Aquarium")
    # The short mapped spur points toward the NE facet. Keep the gable
    # and recessed entry on this axis and both surrounding paths open.
    ring = inset(s.ring,1.12)
    w = s.edge(6)
    # Run the ridge perpendicular to the oblique entrance facet.
    axis = Edge(w.at(0,1),w.a)
    u = 3.41
    low,z = folded_roof(s,axis,u,1.88,"Coral",ring,"Limewash",.17,pitch=0)
    wall_ring(s,ring,low,"Celadon",{6:[(.49,2.63,2.59,.865,"Bottle")]},
              {0:(3.6,2.43,"Bay"),1:(3.36,2.56,"Sea"),3:(3.83,2.43,"Bay"),
               5:(3.88,2.48,"Sea"),7:(3.46,2.52,"Bay")})
    for x in (.96,5.73):
        p = w.at(x,.76)
        s.pier(p,z(p)-.125,.207,"Salt")
        w.strip(s.near,"Lagoon trim",x-.183,x+.183,.568,.943,2.57,2.762)
    w.strip(s.mid,"Ivory",.641,6.153,.506,1.17,2.793,3.035)
    w.strip(s.near,"Ochre trim",.696,6.084,.454,.561,2.828,2.91)
    for x in (.39,6.52):
        a,b = w.at(x,.623),w.at(u,.623)
        beam(s.mid,"Hardwood",(*a,z(a)-.217),(*b,z(b)-.217),.159,.185,open_end=True)
        beam(s.near,"Honey",(*w.at(x+.095,.723),z(a)-.283),
             (*w.at(u,.723),2.984),.094,.128,open_end=True)
    w.strip(s.mid,"Hardwood",u-.097,u+.097,.566,.774,2.937,4.855)
    # Shaded ventilation blades below the ridge. The frame and shutters
    # stop behind the truss, clear of the double leaf.
    for j in range(7):
        y = 3.17+.161*j
        span = 1.64-j*.15
        w.strip(s.near,"Gutter",u-span,u+span,.922,1.156,y,y+.076)
    s.finish()


def institute_entry(e):
    """Short screen at the mapped fence/drive joint, separate from the halls.

    culebraentrada-1 shows pale masonry and an open metal gate. The two
    side views show foliage and a wall end. Estimate the change of material,
    open leaves and planting. No assigned guardroom, graphics or access claim.
    """
    fence = "w1121054017"
    _, corner, joint = e.way(fence)
    assert joint == e.way("w885356418")[-2]
    w = Edge(joint,corner)
    h = float(e.features[fence]["tags"]["height"])
    screen = Part(3,"Punta Culebra | Entrance screen")
    mesh = Part(3,"Mid Punta Culebra | Open gate mesh")
    green = Part(3,"Punta Culebra | Screen planting")
    # Limit the masonry to a short return on the southwest side. The
    # fence height is tagged, the coping and all other dimensions inferred.
    z = e.ground(joint)
    w.strip(screen,"Limewash",5.1,15.8,-.14,.14,z-.10,z+h)
    w.strip(screen,"Oxide",5.06,15.84,-.175,.175,z+h,z+h+.062)
    w.strip(screen,"Limewash",15.53,15.8,.14,1.36,z-.10,z+h)
    w.strip(screen,"Oxide",15.49,15.84,.175,1.4,z+h,z+h+.062)
    # Short reveal behind the gatepost, open beyond. Follow the falling
    # display grade at the toe without inferring an enclosed room.
    toe = e.ground(w.at(5.24,1.27))
    w.strip(screen,"Limewash",5.10,5.38,.14,1.27,toe-.08,z+h)
    w.strip(screen,"Oxide",5.06,5.42,.175,1.31,z+h,z+h+.062)
    for u in (-2.72,2.72,5.08):
        foot = e.ground(w.at(u))
        w.strip(screen,"Gutter",u-.087,u+.087,-.087,.087,foot-.075,z+h+.19)
    # Hinged panels folded back along the drive. Keep its full width clear.
    for a,b in ((w.at(2.72),w.at(5.08)),(w.at(2.72),w.at(2.72,2.54)),
                (w.at(-2.72),w.at(-2.94,2.54))):
        panel = Edge(a,b)
        length = panel.length
        for rise in (.20,1.17,h):
            panel.strip(screen,"Gutter",0,length,-.034,.034,z+rise,z+rise+.065)
        panel.strip(screen,"Gutter",length-.067,length,-.04,.04,z+.18,z+h+.09)
        for i in range(1,13):
            x = length*i/13
            panel.strip(mesh,"Screen",x-.012,x+.012,-.012,.012,z+.21,z+h+.02)
        # The two leaves in culebraentrada-1 carry coloured screening.
        # Leave a clear strip above and a gap at the foot of each leaf.
        if w.depth(b) > 0.1:
            panel.strip(mesh,"Lagoon trim",.09,length-.07,.008,.023,z+.32,z+1.61)
            panel.strip(mesh,"Ochre trim",.09,length-.07,.007,.024,z+1.61,z+1.77)
    # Layer low shrubs in front and a few overlapping crowns behind.
    for i,(u,v,r,top) in enumerate([
        (5.96,-.57,.78,1.06),(7.0,-.76,.84,.73),(8.12,-.55,.71,.88),
        (6.91,2.35,2.04,4.50),(9.85,2.74,2.84,5.82),
        (13.12,2.45,2.39,5.21),(16.22,3.05,2.71,5.77),
        (5.47,-1.12,.46,.52),(6.27,-1.39,.51,.64),(7.71,-1.22,.55,.46),
        (8.81,-.72,.65,1.14),(9.62,-.56,.58,.57),
        (4.43,2.87,1.33,3.72),(5.72,4.64,2.32,5.75),
        (8.29,4.91,2.14,5.11),(11.56,5.24,2.45,6.05),
        (7.95,1.53,1.19,2.87),(11.54,1.64,1.38,3.46),
        (14.33,1.57,1.25,3.05),
    ]):
        p = w.at(u,v)
        ground = e.ground(p)
        tall = top > 2
        if tall:
            green.prism("Bark",disk(p,.16,6),ground-.09,ground+top*.64)
        base = level(disk(p,r*.46,7,i),ground+(top*.31 if tall else -.08))
        middle = level(disk(p,r,7,i+.25),ground+top*.58)
        crown = level(disk(w.at(u-.13*r,v),r*.52,7,i),ground+top*.91)
        green.face("Shade",*reversed(base))
        band(green,"Shade",base,middle)
        band(green,"Leaf" if i%2 else "Mango",middle,crown)
        for a,b in edges(crown):
            green.face("Olive" if i%2 else "Frond",a,b,(*p,ground+top))
    for part in (screen,mesh,green):
        pts = list(part.points)
        for face in part.faces:
            assert e.reserve.disjoint(MultiPoint([pts[i][:2] for i in face]).convex_hull)
        part.finish()
        obj = e.kit.bpy.data.objects[part.name]
        obj["OSM"] = "w1113744390 v2"
        obj["Boundary"] = f"{fence} v{e.features[fence]['v']} · estimated treatment"
        obj["Pass"] = "quick · screen extent, gate opening and planting estimated"


def model(e):
    check()
    assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    scene = e.kit.bpy.context.scene
    e.kit.CREDIT += " Original artwork © Open PTY contributors, CC BY 4.0."
    scene["Credit"] = e.kit.CREDIT
    scene["Survey"] = ("Quick · #1592 Z1 · 21 provisional structures. "
                       "Heights tagged where recorded. Unseen faces, support spacing, "
                       "access and layer separation estimated. No public access inferred.")
    scene["Plan"] = "naos.plan.json · naosculebra · ODbL 1.0"
    widths = PLAN["widths"] | PLAN["estimatedWidths"]
    e.reserve = union_all([LineString(e.way(k)).buffer(w/2+.075)
                           for k,w in widths.items()])
    terminal(e)
    service(e)
    check()
    bunkers(e)
    tank(e)
    gazebos(e)
    shelters(e)
    touch_pool(e)
    lepidome(e)
    aquarium(e)
    actual = {obj["OSM"].split()[0] for obj in scene.objects}
    expected = {key for key in e.area["refs"] if "building" in e.features[key]["tags"]}
    assert actual == expected and len(actual)==21
    institute_entry(e)
    print("Quick coverage",len(actual),"footprints")


if __name__ == "__main__":
    build(SITE,PLAN,model,PAINT,COLLECTIONS)
