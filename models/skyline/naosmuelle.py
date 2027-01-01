# SPDX-License-Identifier: GPL-3.0-or-later
"""Z1 #1592 | Isla Naos, muelle y anexos | 2027-01-01 | quick.

Original art © Open PTY contributors, CC BY 4.0. Adapted plan © OpenStreetMap
contributors, ODbL 1.0, Panama 2026-12-26. Modified Copernicus GLO-30
display surface in metres EGM2008. See SOURCES.md and naosmuelle.sources.json.

Use mapped areas, including their actual necks, not buffers of pier outlines.
The figures for nominal pier widths describe neither the notches nor the
heads. All deck stages, pile depths, fittings and door locations estimated.
No inferred access across water. Street photographs supply local finishes
and silhouettes only. The landward annexes are largely hidden by trees.
2027-01-01 revision: estimated Pesca forecourt and graded timber approach.
"""
import json
from math import ceil, dist, floor
from pathlib import Path

from shapely import LineString, Point, Polygon, box, union_all

from cinta import Part, bar, blend, disk, left, positive, shift, taper, unit
from cinta_host import build, check

PLAN = json.loads(Path(__file__).with_name("naos.plan.json").read_text())
NAME = "naosmuelle"
GROUPS = ["Pesca | Pier and piles", "Pesca | Open pavilion", "Bahía | Mirador",
          "STRI | Quay and float", "STRI | Covered bays", "Mine Dock | Two levels",
          "Naos | Annexes"]
PAINT = {
    "Paseo": ("Concrete", "bd6352"), "Paving": ("Concrete", "c9c4b8"),
    "Lamp iron": ("Metal", "283438"),
    "Clinker": ("Metal", "a6543e"), "Ridge": ("Metal", "d3845b"),
    "Red oxide": ("Metal", "a33e33"), "Salt air": ("Metal", "b4bebc"),
    "Rail": ("Metal", "e0e4df"), "Tin": ("Metal", "919d9c"),
    "Keel": ("Metal", "344247"), "Bronze": ("Metal", "58423a"),
    "Fender": ("Paint", "303639"), "Marine": ("Paint", "38687b"),
    "Flax": ("Paint", "f4f1df"), "Canvas": ("Paint", "d7e0da"),
    "Foam": ("Paint", "ceddc9"), "Sea mist": ("Paint", "e1e8e7"),
    "Butter": ("Paint", "dfb571"), "Rust": ("Paint", "b18365"),
    "Teak": ("Paint", "a27354"), "Oak": ("Paint", "bd9171"),
    "Ipe": ("Paint", "805341"), "Cedar": ("Paint", "ae8060"),
    "Float": ("Paint", "597c8b"), "Tread": ("Paint", "98adb2"),
    "Footing": ("Concrete", "8d9189"), "Mortar": ("Concrete", "a7aca3"),
    "Apron": ("Concrete", "c8c6b9"), "Shell": ("Concrete", "e0dbcc"),
    "Wet pile": ("Concrete", "687775"), "Shade glass": ("Glass", "234352"),
    "Bay glass": ("Glass", "457580"), "Reflection": ("Glass", "638d95")
}

MINE, PLANT, EAST, WEST, DL, ISMAEL, ARCADE, LONG, STORE, HIP, LOOK, FISH, QUAY, FLOAT = (
    "w1138379309", "w1117863140", "w1118663178", "w1118663177", "w1117867646",
    "w1121243266", "w1125024773", "w1121243267", "w1547932849", "w1350910021",
    "w1350910022", "w72514782", "w885378351", "w1118660263")
SEA = -1.4  # viewer ocean plane, not a measured tidal datum


def edges(ring):
    return zip(ring, ring[1:]+ring[:1])


def xyz(p, z):
    return (*p, z(p) if callable(z) else z)


def shell(part, ring, top, depth, finish, edge, bottom="Footing"):
    """Continuous plate with matching soffit, including skewed corners."""
    ring = positive(ring)
    high = [xyz(p, top) for p in ring]
    low = [(x, y, z-depth) for x, y, z in high]
    part.face(finish, *high)
    part.face(bottom, *reversed(low))
    for i in range(len(ring)):
        part.face(edge, low[i-1], low[i], high[i], high[i-1])


def beam(part, color, a, b, width, height=None):
    """Trim or structural member with vertical ends, also for inclined spans."""
    n = left(unit(a[:2], b[:2]))
    hi = [(*shift(p, n, s*width/2), p[2]+(height or width)/2)
          for p, s in ((a,-1), (b,-1), (b,1), (a,1))]
    lo = [(x, y, z-(height or width)) for x,y,z in hi]
    part.face(color, *hi)
    part.face(color, *reversed(lo))
    for i in range(4):
        part.face(color, lo[i-1], lo[i], hi[i], hi[i-1])


def post(part, color, p, diameter, low, high, sides=4):
    if sides == 4:
        x, y = p
        d = diameter/2
        part.box(color, x-d, x+d, y-d, y+d, low, high)
    else:
        part.prism(color, disk(p, diameter/2, sides), low, high)


class Frame:
    def __init__(self, a, b):
        self.o, self.u, self.length = a, unit(a,b), dist(a,b)
        self.v = left(self.u)

    def at(self, x, y=0):
        return shift(shift(self.o, self.u, x), self.v, y)

    def uv(self, p):
        return tuple(sum((a-b)*c for a,b,c in zip(p,self.o,axis)) for axis in (self.u,self.v))

    def block(self, part, color, x, X, y, Y, z, Z):
        assert x < X and y < Y
        part.prism(color, [self.at(i,j) for i,j in ((x,y),(X,y),(X,Y),(x,Y))], z, Z)


class Site(Frame):
    def __init__(self, env, key, group, labels):
        check()
        self.env, self.key = env, key
        self.ring = env.way(key)
        self.shape = Polygon(self.ring)
        self.tags = env.features[key]["tags"]
        assert self.shape.is_valid and env.features[key]["points"][0] == env.features[key]["points"][-1]
        assert self.shape.distance(env.roads) > .30, key
        super().__init__(*self.ring[:2])
        self.parts = [Part(group, prefix+key+" | "+label)
                      for prefix,label in zip(("", "Mid ", "Near "), labels)]
        self.base, self.mid, self.near = self.parts

    def finish(self):
        for part in self.parts:
            assert part.faces
            part.finish()
            obj = self.env.kit.bpy.data.objects[part.name]
            obj["OSM"] = self.key+" v"+str(self.env.features[self.key]["v"])
            obj["Pass"] = "quick"
            if part is self.base:
                obj["Mapped tags"] = json.dumps(self.tags,ensure_ascii=False,sort_keys=True)
                obj["Revision date"] = self.env.features[self.key]["date"]
        self.env.done.add(self.key)

    def report(self, label, p, z):
        x, s = self.env.area["base"]
        print(self.key, label, "E S Y", round(x+p[0],3), round(s-p[1],3), round(z,3))


def landing(site, stage, lip=None):
    a,b = site.ring[0], site.ring[-1]
    for t in (0,.1,.5,.9,1):
        q = blend(a,b,t)
        if lip is None:
            step = stage(q)-site.env.ground(q)
            assert 0 < step < .05, (site.key, step)
        else:
            assert abs(stage(q)-lip) < .001
    p = blend(a,b,.5)
    site.env.lips[site.key] = (a,b,stage)
    site.report("shore lip", p, stage(p))


def piles(site, stage, rows, radius=.23):
    for a,b in rows:
        # Pile heads penetrate the transverse bearing, which in turn seats
        # inside the deck. The clipped shore has no terrain out at sea.
        def bearing(p):
            return xyz(p,stage(p)-.38)
        beam(site.base,"Footing",bearing(a),bearing(b),.54,.36)
        for q in (a,b):
            assert site.shape.contains(Point(q))
            z = stage(q)
            post(site.base,"Wet pile",q,2*radius,SEA-.62,z-.45)
            post(site.near,"Mortar",q,2*radius+.085,z-.81,z-.52,8)


def ribbon(part, color, path, width, low, high, loop=True):
    """Miter bends with shared vertices and no hidden end plates at joints."""
    normals = [left(unit(a,b)) for a,b in edges(path)]
    sections = []
    for i,q in enumerate(path):
        a,b = normals[i-1],normals[i]
        if not loop and i==0:
            a = b
        if not loop and i==len(path)-1:
            b = a
        bisector = shift(a,b)
        offset = width/(2*(1+a[0]*b[0]+a[1]*b[1]))
        p,r = shift(q,bisector,-offset),shift(q,bisector,offset)
        sections.append([xyz(p,low),xyz(r,low),xyz(r,high),xyz(p,high)])
    if loop:
        sections.append(sections[0])
    else:
        part.face(color,*reversed(sections[0]))
        part.face(color,*sections[-1])
    for a,b in zip(sections,sections[1:]):
        for i in range(4):
            part.face(color,a[i-1],a[i],b[i],b[i-1])


def rails(site, path, stage, height=1.04, color="Rail"):
    # Open at the shore, with corner posts common to both adjacent spans.
    for a,b in zip(path,path[1:]):
        steps = ceil(dist(a,b)/2.15)
        for i in range(steps):
            p = blend(a,b,i/steps)
            post(site.mid,color,p,.076,stage(p)-.06,stage(p)+height+.012)
    for h,w,part in ((height,.077,site.mid),(.64,.046,site.near),(.31,.046,site.near)):
        ribbon(part,color,path,w,lambda q:stage(q)+h-w/2,lambda q:stage(q)+h+w/2,False)
    if path[0] != path[-1]:
        q = path[-1]
        post(site.mid,color,q,.076,stage(q)-.06,stage(q)+height+.012)


def boards(site, axis, z):
    """Inset plank solids over a continuous dark structural deck."""
    shape = Polygon([axis.uv(p) for p in site.ring]).buffer(-.055,join_style=2)
    x,y,X,Y = shape.bounds
    n = ceil((X-x)/.245)
    for i in range(n):
        a,b = x+(X-x)*i/n, x+(X-x)*(i+1)/n
        piece = shape.intersection(box(a+.006,y-1,b-.006,Y+1))
        for panel in getattr(piece,"geoms",[piece]):
            if panel.area < .005:
                continue
            ring = positive([axis.at(*p) for p in list(panel.exterior.coords)[:-1]])
            wood = ("Cedar","Oak","Cedar","Teak","Oak")[i%5]
            if callable(z):
                shell(site.near,ring,lambda q:z(q)+.022,.038,wood,wood,wood)
            else:
                site.near.prism(wood,ring,z-.016,z+.022)


def bench(site, a, b, z):
    f = Frame(a,b)
    for x in (.18,f.length-.18):
        f.block(site.near,"Shell",x-.074,x+.074,-.22,.22,z-.03,z+.419)
        beam(site.near,"Bronze",xyz(f.at(x,.17),z+.31),xyz(f.at(x,.29),z+.92),.07)
    for i in range(4):
        y = -.225+i*.12
        f.block(site.near,"Ipe",0,f.length,y,y+.107,z+.405,z+.47)
    for i in range(3):
        y = .171+i*.024
        f.block(site.near,"Teak",.012,f.length-.012,y,y+.053,z+.557+.128*i,z+.666+.128*i)


def twin_lantern(s, f, x, y, z):
    """Estimated iron standard and braced crossarm, naosmuelle-1 and naospesca-1."""
    p = f.at(x,y)
    iron = "Lamp iron"
    post(s.mid,iron,p,.31,z-.04,z+.42,8)
    taper(s.mid,iron,xyz(p,z+.40),xyz(p,z+.59),.16,.081,8)
    taper(s.mid,iron,xyz(p,z+.56),xyz(p,z+4.62),.081,.052,8)
    f.block(s.mid,iron,x-1.04,x+1.04,y-.049,y+.049,z+4.42,z+4.51)
    for sign in (-1,1):
        q = f.at(x+sign*.94,y)
        beam(s.mid,iron,xyz(blend(p,q,.026),z+4.15),xyz(blend(p,q,.77),z+4.46),.052)
        post(s.mid,iron,q,.126,z+4.34,z+4.60,6)
        for radius,h in ((.183,4.56),(.34,5.01)):
            s.mid.face(iron,*(xyz(v,z+h) for v in reversed(disk(q,radius,4))))
        taper(s.mid,"Flax",xyz(q,z+4.56),xyz(q,z+5.03),.183,.285,4)
        taper(s.mid,iron,xyz(q,z+5.01),xyz(q,z+5.18),.34,.04,4)
        post(s.near,iron,q,.063,z+5.15,z+5.24,6)
        for a,b in zip(disk(q,.183,4),disk(q,.285,4)):
            beam(s.near,iron,xyz(a,z+4.55),xyz(b,z+5.04),.032)


def forecourt(s):
    """Face the retained 2 m cycleway. Local finishes from naosmuelle-0
    and naosmirador-0. The extent, seating and light positions are estimates.
    """
    a,b = s.ring[0],s.ring[-1]
    mouth = blend(a,b,.5)
    key = "w198549291"
    line = s.env.way(key)
    p,q = min(zip(line,line[1:]),key=lambda pair:LineString(pair).distance(Point(mouth)))
    f = Frame(mouth,shift(mouth,unit(q,p)))
    center = f.uv(p)[1]
    assert 2.67 < center < 2.69 and PLAN["widths"][key] == 2
    # The viewer lifts the retained strip to 0.35 m. Seat the paving
    # through the display ground, with the pier bearing on the same lip.
    z = .36
    rim = center+4
    edge = [f.at(-16,-1.35),f.at(-2.9,-1.35),a,b,f.at(2.9,-1.35),
            f.at(16,-1.35),f.at(16,rim),f.at(-16,rim)]
    toe = [f.at(-16,12.4),f.at(16,12.4)]
    area = Polygon(edge[:-2]+toe[::-1])
    assert area.is_valid and area.intersection(s.shape).area < 1e-7
    assert all(abs(s.env.ground(v)) < .001 for v in edge+toe)
    for k in ("w863562486","w661298078","w661298079"):
        assert area.distance(LineString(s.env.way(k))) > PLAN["widths"][k]/2+1

    base = Part(1,"Pesca | Forecourt and graded return")
    # A continuous slab beneath the joints, tapering back to apron level.
    folded(base,[edge,[edge[-1],edge[-2],toe[1],toe[0]]],
           lambda v:.018 if v in toe else z,.42,"Mortar","Footing","Footing")
    f.block(base,"Paseo",-15.99,15.99,center-1,center+1,z-.035,z+.016)
    for i in range(-8,8):
        f.block(base,"Paving",2*i+.009,2*i+1.991,center+1.01,rim-.01,z-.027,z+.016)
    # Flank the broad central approach with low grass banks.
    for side in (-1,1):
        bank = [f.at(side*x,y) for x,y in ((3,rim),(15.99,rim),(15.99,12.39),(4,12.39))]
        shell(base,bank,lambda v:z+.016-(z-.018)*(f.uv(v)[1]-rim)/(12.4-rim),
              .07,"Turf","Footing")
        twin_lantern(s,f,side*10.5,-.42,z)
        for x in (side*4.4,side*7.55):
            bench(s,f.at(x+.95,-.43),f.at(x-.95,-.43),z)
    base.finish()
    obj = s.env.kit.bpy.data.objects[base.name]
    obj["Alignment"] = "w198549291 v29 | naoscalzada retained cycleway"
    obj["Pass"] = "quick"
    s.env.forecourt = f,center,z
    return z


def fishing(env):
    s = Site(env,FISH,1,("Pesca deck and bents","Handrail and posts","Timber, seats and pile caps"))
    r = s.ring
    z = .024
    lip = forecourt(s)
    across = Frame(r[0],r[-1])
    run = -across.uv(r[2])[1]
    def stage(q):
        return z+(lip-z)*max(0,1+across.uv(q)[1]/run)
    landing(s,stage,lip)
    # Split at the long eave. Keep the fishing platform horizontal and
    # carry the shore grade through boards, rails and pile bearings.
    folded(s.base,[r[:3]+r[7:],r[2:8]],stage,.285,"Ipe","Bronze","Bronze")
    across.block(s.base,"Footing",.025,across.length-.025,-.48,.04,-.08,lip-.25)
    rows = [(s.at(x,.36),s.at(x,2.51)) for x in (1,6,10.8)]
    rows += [(s.at(13.45,y),s.at(22.25,y)) for y in (-9.8,-5.35,-.9,3.55,7.8)]
    piles(s,stage,rows)
    guard = list(s.shape.buffer(-.105,join_style=2).exterior.coords)[:-1]
    # Walk the inset perimeter except for its short shore edge.
    i = min(range(len(guard)),key=lambda i:dist(guard[i],r[0]))
    guard = guard[i:]+guard[:i]
    if dist(guard[1],r[-1]) < .5:
        guard = [guard[0]]+guard[:0:-1]
    assert dist(guard[-1],r[-1]) < .3
    rails(s,guard,stage,color="Salt air")
    boards(s,Frame(r[3],r[4]),stage)
    for y in (-7.8,-3.3,1.25,5.55):
        bench(s,s.at(22.51,y-.9),s.at(22.51,y+.9),z)
    s.finish()


def folded(part, outlines, z, thickness, color, fascia, underside):
    """One skin, no internal vertical faces on common hips or ridges."""
    exposed = {}
    for panel in outlines:
        ring = positive(panel)
        hi = [xyz(p,z(p)) for p in ring]
        lo = [(x,y,h-thickness) for x,y,h in hi]
        part.face(color,*hi)
        part.face(underside,*reversed(lo))
        for i,(a,b) in enumerate(edges(ring)):
            if (b,a) in exposed:
                del exposed[b,a]
            else:
                j = (i+1)%len(hi)
                exposed[a,b] = lo[i],lo[j],hi[j],hi[i]
    for face in exposed.values():
        part.face(fascia,*face)


def pavilion(env):
    # naospesca 0/1: shallow terracotta hip, long clear sides, thin posts.
    s = Site(env,HIP,2,("Pesca hips and columns","Tie frames and eaves","Rafters and seams"))
    a,b,c,d,e,f = s.ring
    assert Polygon(env.way(FISH)).covers(s.shape)
    l,r = s.at(5.30,5.20),s.at(5.25,14.48)
    h,top = 3.39,5.00
    panels = [[a,b,l],[b,c,r,l],[c,d,r],[d,a,l,r]]
    # Preserve both way nodes where the approach meets the long eave.
    folded(s.base,panels[:3]+[[d,e,f,a,l,r]],lambda p: top if p in (l,r) else h,
           .145,"Clinker","Bronze","Teak")
    for p,q in ((a,l),(b,l),(c,r),(d,r),(l,r)):
        beam(s.mid,"Ridge",xyz(p,top if p==l else h),xyz(q,top),.154,.085)
    ribbon(s.mid,"Ipe",s.ring,.105,h-.225,h-.075)
    for x in (.88,9.65):
        s.block(s.mid,"Bronze",x-.083,x+.083,.83,18.87,3.16,3.56)
    for y in (1.03,5.36,9.84,14.32,18.62):
        s.block(s.mid,"Bronze",.75,9.79,y-.077,y+.077,3.035,3.21)
        for x,sign in ((.88,1),(9.65,-1)):
            p = s.at(x,y)
            assert Polygon(env.way(FISH)).contains(Point(p))
            post(s.base,"Bronze",p,.205,0,3.55,6)
            post(s.near,"Shell",p,.326,.007,.44,8)
            beam(s.near,"Ipe",xyz(p,2.33),xyz(s.at(x+sign*.84,y),3.12),.114)
        if 5 < y < 15:
            post(s.near,"Ipe",s.at(5.26,y),.127,3.15,4.88)
            for x in (.24,10.33):
                beam(s.mid,"Ipe",xyz(s.at(x,y),3.21),xyz(s.at(5.26+(-.036 if x<1 else .036),y),4.89),.13)
    # Each pitched plane gets individual raised seams, clipped at the hips.
    for face in panels:
        a,b = face[:2]
        for i in range(1,ceil(dist(a,b)/.61)):
            t = i/ceil(dist(a,b)/.61)
            q = blend(face[-1],face[2],t)
            beam(s.near,"Ridge",xyz(blend(a,b,t),h-.004),xyz(blend(q,blend(a,b,t),.007),top-.013),.036,.04)
    s.finish()


def lookout(env):
    s = Site(env,LOOK,3,("Mirador and shade","White guard and stays","Deck boards and cross rails"))
    z = .021
    stage = lambda q: z
    landing(s,stage)
    s.base.prism("Mortar",positive(s.ring),z-.27,z,"Ipe")
    rows = [(s.at(3.88,-.35),s.at(3.88,-1.69))]
    rows.extend((s.at(x,1.16),s.at(x,-3.25)) for x in (7.41,10.18,12.97))
    piles(s,stage,rows,.198)
    guard = list(s.shape.buffer(-.086,join_style=2).exterior.coords)[:-1]
    i = min(range(len(guard)),key=lambda j:s.uv(guard[j])[0])
    guard = guard[i:]+guard[:i]
    if s.uv(guard[1])[0] < 1:
        guard = [guard[0]]+guard[:0:-1]
    assert min(s.uv(q)[0] for q in guard[1:-1]) > 5
    rails(s,guard,stage)
    boards(s,s,z)

    # naosmirador-0: light, lifted triangular shade panels. Extents, spine
    # and support pattern inferred. Keep the centre of the neck clear.
    m = s.at(10.24,-1.08)
    post(s.base,"Rail",m,.20,z-.06,3.66,8)
    post(s.near,"Salt air",m,.38,z-.04,.26,8)
    for sign in (-1,1):
        def wing(x,y):
            return s.at(10.24+sign*x,-1.08+sign*y)
        o,a,b,c = wing(0,.055),wing(3.22,.23),wing(.46,3.91),wing(-3.36,.47)
        heights = {o:3.68,a:3.02,b:3.43,c:2.84}
        folded(s.base,[[o,a,b],[o,b,c]],heights.get,.051,"Flax","Canvas","Canvas")
        for p in (a,b,c):
            beam(s.mid,"Salt air",xyz(blend(m,p,.012),3.61),xyz(p,heights[p]-.049),.073)
            beam(s.near,"Rail",xyz(blend(m,p,.011),2.27),
                 xyz(blend(m,p,.48),3.61*.52+(heights[p]-.049)*.48),.063)
    s.finish()


def roof_bay(env,key,quay,stage):
    s = Site(env,key,5,("Utilities roof","Crossheads","Zinc folds and shoes"))
    assert quay.shape.covers(s.shape)
    # Span the mapped short axis. The two sheds face the central notch.
    a,b,c,d = s.ring
    def pos(x,y):
        return blend(blend(a,b,x),blend(d,c,x),y)
    left_edge = min(s.uv(q)[0] for q in s.ring)
    def top(p):
        return stage(p)+3-.074*(s.uv(p)[0]-left_edge)
    assert float(s.tags["height"]) == 3
    shell(s.base,s.ring,top,.112,"Tin","Rail","Sea mist")
    for x in (.11,.89):
        for y in (.065,.51,.935):
            q = pos(x,y)
            assert quay.shape.contains(Point(q).buffer(.16))
            post(s.base,"Keel",q,.122,stage(q)-.032,top(q)-.064)
            post(s.near,"Mortar",q,.204,stage(q)-.03,stage(q)+.18)
        a1,b1 = pos(x,.032),pos(x,.968)
        beam(s.mid,"Marine",xyz(a1,top(a1)-.157),xyz(b1,top(b1)-.157),.109,.156)
    for i in range(1,16):
        p,q = pos(.01,i/16),pos(.99,i/16)
        beam(s.near,"Salt air",xyz(p,top(p)-.008),xyz(q,top(q)-.008),.036,.021)
    s.finish()


def stri(env):
    s = Site(env,QUAY,4,("Naos concrete quay","Landing guards and bollards","Fenders and lamp"))
    assert s.tags["surface"] == "concrete" and s.tags["width"] == "9"
    # Continue the measured crossfall at the shore lip over the sea.
    # The terrain lattice offshore is not a bed or a deck height.
    a,b = s.ring[0],s.ring[-1]
    h,k = env.ground(a)+.026,env.ground(b)+.026
    crossfall = (k-h)/s.uv(b)[1]
    def stage(q):
        return h+crossfall*s.uv(q)[1]
    landing(s,stage)
    shell(s.base,s.ring,stage,.34,"Apron","Mortar")
    rows = [(s.at(x,-.86),s.at(x,-13.81)) for x in (1.7,7,12,17,22.25,27.24,32.54)]
    piles(s,stage,rows,.322)
    for x in (1.7,7,12,17,22.25,27.24,32.54):
        q = s.at(x,-9.1)
        post(s.base,"Wet pile",q,.57,SEA-.62,stage(q)-.46)
    for y in (-.86,-9.1,-13.81):
        for x,X in ([(1.4,22.64),(26.98,32.87)] if y > -1 else [(1.4,32.87)]):
            p,q = s.at(x,y),s.at(X,y)
            beam(s.mid,"Footing",xyz(p,stage(p)-.343),xyz(q,stage(q)-.343),.45,.319)
    for path in ([(.45,-.16),(23.13,-.16),(23.17,-7.61),(26.45,-7.61),
                  (26.41,.054),(33.25,.054)],[(.57,-14.41),(15.22,-14.41)]):
        rail = [s.at(*q) for q in path]
        assert s.shape.covers(LineString(rail))
        rails(s,rail,stage,color="Salt air")
    for x in (16.44,20.54,24.77,28.75,32.54):
        q = s.at(x,-14.16)
        z = stage(q)
        post(s.mid,"Keel",q,.24,z-.042,z+.338,6)
        post(s.near,"Butter",q,.325,z+.302,z+.383,8)
        post(s.near,"Fender",s.at(x,-14.628),.41,SEA-.18,z-.067,8)
    for y in (-2.63,-6.68,-10.62,-13.33):
        q = s.at(33.53,y)
        post(s.mid,"Wet pile",q,.393,SEA-.62,stage(q)+.509,8)
        post(s.near,"Flax",q,.415,stage(q)+.423,stage(q)+.592,8)
    # lit=yes, fixture position and dimensions are provisional.
    q = s.at(12.98,-.86)
    z = stage(q)
    post(s.mid,"Keel",q,.132,z-.032,z+4.47,6)
    s.block(s.near,"Keel",12.825,13.135,-1.71,-.79,z+4.37,z+4.49)
    s.block(s.near,"Flax",12.85,13.11,-1.67,-1.24,z+4.32,z+4.39)
    for key in (WEST,EAST):
        roof_bay(env,key,s,stage)
    s.finish()

    t = Site(env,FLOAT,4,("Plastic pontoon and guides","Rub rails","Modular treads"))
    assert t.tags["surface"] == "plastic" and t.tags["width"] == "4"
    assert s.shape.distance(t.shape) > 4.4
    z = SEA+.56
    t.base.prism("Float",positive(t.ring),SEA-.29,z,"Marine")
    a,b,c,d = t.ring
    for u,v in ((a,d),(b,c)):
        bar(t.mid,"Fender",u,v,.118,z-.28,z-.081)
        for fraction in (.094,.91):
            q = blend(u,v,fraction)
            post(t.base,"Wet pile",q,.29,SEA-.62,z+1.19,6)
            post(t.mid,"Keel",q,.426,z-.182,z+.135,8)
            post(t.near,"Rail",q,.317,z+1.074,z+1.238,8)
    for i in range(24):
        for j in range(4):
            def corner(x,y):
                return blend(blend(a,b,x/4),blend(d,c,x/4),y/24)
            ring = [corner(j+x,i+y) for x,y in ((.02,.02),(.98,.02),(.98,.98),(.02,.98))]
            t.near.prism("Tread" if (i+j)%3 else "Salt air",positive(ring),z-.018,z+.023)
    env.lips[FLOAT] = (a,b,lambda q: z)
    t.report("private float end, water gap retained",blend(a,b,.5),z)
    t.finish()


def samples(a,b):
    """Split at the two grid lines and the SW to NE triangle seam."""
    def grid(p):
        x,y = p
        return x/5,y/5,(x-y)/5
    t = {0.,1.}
    for x,y in zip(grid(a),grid(b)):
        for k in range(floor(min(x,y))+1,ceil(max(x,y))):
            u = (k-x)/(y-x)
            if .0002 < u < .9998:
                t.add(u)
    return [blend(a,b,u) for u in sorted(t)]


def upright(part,mat,a,b,low,high):
    part.face(mat,xyz(a,low),xyz(b,low),xyz(b,high),xyz(a,high))


def threshold(s, ring, height):
    # Intersect the whole return with the 5 m display mesh. A grid corner
    # falls in the long annex entry, where four sill samples alone miss it.
    area = Polygon(ring)
    x,y,X,Y = area.bounds
    cover = 0
    for i in range(5*floor(x/5),ceil(X),5):
        for j in range(5*floor(y/5),ceil(Y),5):
            a,b,c,d = (i,j),(i+5,j),(i+5,j+5),(i,j+5)
            for tri in ((a,b,c),(a,c,d)):
                piece = area.intersection(Polygon(tri))
                if piece.area < 1e-6:
                    continue
                path = positive(list(piece.exterior.coords)[:-1])
                s.base.face("Shell",*(xyz(q,height) for q in path))
                cover += piece.area
    assert abs(cover-area.area)<.00001


def reveal(s,f,x,X,z,Z,depth,kind):
    """Actual cut with both returns, soffit, projecting sill or graded floor."""
    g = s.env.ground
    door = kind in ("gate","door")
    a,b,c,d = [f.at(i,j) for i,j in ((x,0),(X,0),(X,depth),(x,depth))]
    if door:
        # Every floor patch follows its local triangle. Check both sides and
        # the centre through the return, including crossfall at the lip.
        floor_z = lambda q: g(q)+.023
        for t in (0,.25,.5,.75,1):
            u,v = blend(a,b,t),blend(d,c,t)
            for j in range(6):
                p = blend(u,v,j/5)
                assert Z-floor_z(p)>2.14
        assert s.shape.buffer(.001).covers(Polygon([a,b,c,d]))
        s.report("estimated "+kind,blend(c,d,.5),floor_z(blend(c,d,.5)))
        s.env.doors[s.key,kind] = Polygon([a,b,c,d])
        threshold(s,[a,b,c,d],floor_z)
        lip = samples(a,b)
        for l,r in zip(lip,lip[1:]):
            upright(s.base,"Footing",l,r,lambda p:g(p)-.16,floor_z)
        sill = max(map(floor_z,(a,b,c,d)))
    else:
        floor_z = z
        sill = z
        f.block(s.mid,"Rust" if s.key==MINE else "Butter",x-.049,X+.049,-.133,.072,z-.092,z-.012)
    for u,v in ((a,d),(c,b)):
        upright(s.base,"Mortar",u,v,floor_z,Z)
    if not door:
        s.base.face("Shell",*(xyz(p,floor_z) for p in (a,b,c,d)))
    s.base.face("Footing",*(xyz(p,Z) for p in (d,c,b,a)))
    mat = {"door":"Shade glass","gate":"Tin","vent":"Keel","bay":"Bay glass",
           "pane":"Reflection"}[kind]
    back = samples(d,c) if door else [d,c]
    for l,r in zip(back,back[1:]):
        upright(s.base,mat,l,r,floor_z,Z)
    # Applied frames return into the opening. Fixings are inset into the
    # material they land on so there are no coincident visible skins.
    trim = "Marine" if kind=="door" else "Salt air"
    for u in (x+.035,X-.035):
        f.block(s.near,trim,u-.046,u+.046,depth-.089,depth+.016,sill-.026,Z+.018)
    f.block(s.near,trim,x+.05,X-.05,depth-.074,depth+.012,Z-.081,Z+.012)
    mid = (x+X)/2
    if kind in ("gate","vent"):
        spacing = .15 if kind=="vent" else .227
        for i in range(1,int((Z-sill)/spacing)):
            h = sill+spacing*i
            f.block(s.near,"Tin" if kind=="vent" else "Salt air",x+.065,X-.065,
                    depth-.099,depth-.004,h,h+.042)
    else:
        n = 2 if door else ceil((X-x)/1.31)
        for i in range(1,n):
            u = x+(X-x)*i/n
            f.block(s.near,"Rail",u-.026,u+.026,depth-.064,depth+.01,sill-.014,Z-.048)
        if door:
            f.block(s.near,"Marine",x+.063,X-.063,depth-.027,depth+.021,sill-.14,sill+.32)
            for u in (mid-.116,mid+.116):
                f.block(s.near,"Rail",u-.022,u+.022,depth-.107,depth+.015,sill+.81,sill+1.28)
            f.block(s.near,"Rail",x+.02,X-.02,depth-.063,depth+.018,Z-.392,Z-.331)


def elevation(s, ring, index, bottom, top, wall, openings):
    """Face numbers and opening fractions refer to the original way order."""
    a,b = ring[index],ring[(index+1)%len(ring)]
    reverse = not Polygon(ring).exterior.is_ccw
    f = Frame(b,a) if reverse else Frame(a,b)
    bays = []
    for fraction,width,z,h,depth,kind in openings:
        mid = f.length*(1-fraction if reverse else fraction)
        x,X = mid-width/2,mid+width/2
        if z is None:
            h += s.env.ground(f.at(mid))+.023
        bays.append((x,X,z,h,depth,kind))

    def span(x,X,upper):
        p,q = f.at(x),f.at(X)
        if bottom is not None:
            upright(s.base,wall,p,q,bottom,upper)
            return
        g = s.env.ground
        path = samples(p,q)
        if len(path)>2:
            # Adjacent display triangles often have the same slope.
            path = [path[0]]+[pt for a,pt,b in zip(path,path[1:],path[2:])
                if abs((g(pt)-g(a))/dist(a,pt)-(g(b)-g(pt))/dist(pt,b))>.0001]+[path[-1]]
        for l,r in zip(path,path[1:]):
            lip = lambda u:g(u)+.215
            assert min(upper-lip(u) for u in (l,r)) > .01
            upright(s.base,"Rust" if s.key==MINE else "Footing",l,r,lambda u:g(u)-.19,lip)
            upright(s.base,wall,l,r,lip,upper)

    end = 0
    for x,X,z,Z,depth,kind in sorted(bays):
        assert end < x < X < f.length and Z < top
        span(end,x,top)
        if z is not None:
            span(x,X,z)
        upright(s.base,wall,f.at(x),f.at(X),Z,top)
        reveal(s,f,x,X,z,Z,depth,kind)
        end = X
    span(end,f.length,top)
    return f


def mine_dock(env):
    # Two levels tagged. The low white waterfront wall, warm coping and
    # glimpse of a raised volume in naosmuelle-0 inform this estimate.
    # Neither the setback nor individual openings are resolved by that view.
    s = Site(env,MINE,6,("Mine Dock stepped shells","Sills, shades and piers","Frames and roof joints"))
    assert s.tags["building:levels"]=="2"
    r = s.ring
    base = s.base
    g = env.ground
    assert all(abs(g(p)) < .01 for p in r)
    front = {0:[(.3,2.1,1.51,2.71,.185,"bay"),(.67,3.8,1.51,2.71,.185,"bay")],
             1:[(.106,2.95,1.32,2.82,.21,"pane"),(.25,3.45,None,2.93,.465,"gate"),
                (.43,3.87,1.32,2.82,.21,"bay"),(.70,2.4,None,2.73,.91,"door"),
                (.887,3.67,1.32,2.82,.21,"bay")],
             2:[(.265,3.86,2.34,3.08,.18,"vent"),(.735,3.86,2.34,3.08,.18,"vent")],
             3:[(x,2.74,2.54,3.09,.19,"vent") for x in (.12,.29,.75,.91)]}
    for i in range(4):
        f = elevation(s,r,i,None,3.64,"Sea mist",front[i])
        if i==1:
            mid = .70*f.length
            f.block(s.mid,"Rust",mid-2.65,mid+2.65,-1.18,.21,2.918,3.107)
            for x in (mid-2.26,mid+2.26):
                beam(s.near,"Keel",xyz(f.at(x,-.038),2.47),xyz(f.at(x,-.94),2.965),.085)
                f.block(s.mid,"Shell",x-.138,x+.138,-.151,.16,-.08,3.55)
            f.block(s.near,"Flax",mid-1.17,mid+1.17,-.83,-.72,2.881,2.94)
    parapet = list(s.shape.buffer(.15,join_style=2).exterior.coords)[:-1]
    base.prism("Rust",positive(parapet),3.54,3.88,"Shell")
    ribbon(s.mid,"Apron",parapet,.108,3.828,4.027)
    # The upper volume is set well back, leaving a visible terrace edge.
    upper = [s.at(x,y) for x,y in ((1.57,2.37),(11.41,2.37),(11.41,23.37),(1.57,23.37))]
    for i in range(4):
        n = 3 if i%2==0 else 6
        bays = [((j+.5)/n,2.41 if n==3 else 2.77,4.777,6.279,.24,
                 "pane" if (j+i)%3==1 else "bay") for j in range(n)]
        f = elevation(s,upper,i,3.805,7.023,"Sea mist",bays)
        f.block(s.mid,"Rust",.035,f.length-.035,-.531,.026,6.363,6.481)
        for j in range(1,n):
            x = j*f.length/n
            f.block(s.near,"Shell",x-.083,x+.083,-.203,.07,3.86,6.384)
    a,b,c,d = [s.at(x,y) for x,y in ((.94,1.66),(12.04,1.66),(12.04,24.08),(.94,24.08))]
    gable(s,[a,b,c,d],7.01,8.16,"Salt air",upper,7.023)
    s.finish()


def gable(s,ring,eave,ridge,finish,walls,cap):
    a,b,c,d = ring
    l,r = blend(a,b,.5),blend(d,c,.5)
    folded(s.base,[[a,l,r,d],[l,b,c,r]],lambda p:ridge if p in (l,r) else eave,
           .154,finish,"Flax","Shell")
    for i in (0,2):
        u,v = walls[i],walls[i+1]
        if not Polygon(walls).exterior.is_ccw:
            u,v = v,u
        s.base.face("Sea mist" if s.key==MINE else "Foam",xyz(u,cap),
                    xyz(v,cap),xyz(blend(u,v,.5),ridge-.101))
    beam(s.mid,finish,xyz(blend(l,r,-.002),ridge-.046),
         xyz(blend(l,r,1.002),ridge-.046),.239,.092)
    for p,q in ((a,d),(b,c)):
        beam(s.mid,"Tin",xyz(blend(p,q,-.003),eave-.13),xyz(blend(p,q,1.003),eave-.13),.123,.11)
        n = ceil(dist(p,q)/.7)
        for j in range(1,n):
            t = j/n
            beam(s.near,"Ridge" if s.key==ISMAEL else "Tin",
                 xyz(blend(blend(p,q,t),blend(l,r,t),.009),eave-.006),xyz(blend(blend(l,r,t),blend(p,q,t),.008),ridge-.024),.041,.047)


def annex(env,key,datum,wall,roof,faces):
    title = env.features[key]["tags"].get("name",{STORE:"Storage",LONG:"South wing"}.get(key))
    s = Site(env,key,7,(title+" envelope",title+" joinery",title+" details"))
    assert s.tags["building:levels"]=="1"
    top = datum+float(s.tags["height"])
    cap = top-(1.29 if key==ISMAEL else .175)
    ring = s.ring.copy()
    if key==LONG:
        # The back edge is exactly shared with BLDG 359. Keep a small
        # separation behind the flush roof and omit openings on that face.
        ring[2] = blend(ring[2],ring[1],.009)
        ring[3] = blend(ring[3],ring[0],.009)
        assert Polygon(ring).distance(Polygon(env.way("w670147616")))>.04
    for i in range(len(ring)):
        f = elevation(s,ring,i,None,cap,wall,faces.get(i,[]))
        if key==LONG and i==0:
            for j in range(1,9):
                x = j*f.length/9
                f.block(s.mid,"Mortar",x-.085,x+.085,-.174,.083,env.ground(f.at(x))-.16,cap+.057)
        if key==PLANT and i in (1,3):
            f.block(s.mid,"Butter",.11,f.length-.11,-.18,.095,top-.63,top-.54)
            for x in (.224,f.length-.224):
                f.block(s.near,"Tin",x-.061,x+.061,-.107,.043,env.ground(f.at(x))-.07,top-.151)
    if key==ISMAEL:
        assert s.tags["roof:shape"]=="gabled" and s.tags["roof:colour"]=="red"
        outline = [blend(s.shape.centroid.coords[0],p,1.022) for p in ring]
        gable(s,outline,top-1.19,top,roof,ring,cap)
    else:
        if key==LONG:
            rim = [blend(Polygon(ring).centroid.coords[0],p,1.003) for p in ring]
        else:
            # Storage abuts the mapped parking. Keep its eave within 9 cm.
            offset = .085 if key==STORE else .224
            rim = list(s.shape.buffer(offset,join_style=2).exterior.coords)[:-1]
        s.base.prism("Butter" if key==PLANT else "Shell",positive(rim),cap-.078,top-.019,roof)
        if key==LONG:
            ribbon(s.mid,"Tin",[rim[3],*rim[:3]],.071,cap+.016,top-.029,False)
        else:
            ribbon(s.mid,"Tin",rim,.071,cap+.016,top-.029)
        # Individual ribs, terminating at the clipped roof edge even on DL.
        poly = Polygon([s.uv(p) for p in rim]).buffer(-.064)
        x,y,X,Y = poly.bounds
        for j in range(1,ceil((X-x)/.68)):
            u = x+(X-x)*j/ceil((X-x)/.68)
            cut = poly.intersection(LineString([(u,y-1),(u,Y+1)]))
            for line in getattr(cut,"geoms",[cut]):
                if line.length>.12:
                    a,b = [s.at(*q) for q in (line.coords[0],line.coords[-1])]
                    bar(s.near,"Salt air",a,b,.044,top-.043,top)
    s.report("estimated base and tagged height "+s.tags["height"],s.shape.centroid.coords[0],datum)
    s.finish()


def annexes(env):
    annex(env,PLANT,.067,"Foam","Tin",{
        0:[(.5,4.17,4.09,5.05,.176,"vent")],
        1:[(.22,2.52,1.28,2.54,.17,"vent"),(.57,1.52,None,2.39,.35,"door"),
           (.82,1.73,1.28,2.54,.165,"vent")],
        2:[(.5,3.82,3.75,4.79,.156,"vent")],
        3:[(t,2.71,3.82,4.91,.18,"vent") for t in (.2,.5,.8)]})
    annex(env,DL,2.86,"Foam","Salt air",{
        0:[(.51,3.47,4.63,5.75,.162,"bay")],
        1:[(.47,1.61,4.46,5.61,.174,"vent")],
        3:[(.54,1.28,None,2.34,.29,"door"),(.2,1.51,3.83,5.22,.18,"pane")],
        4:[(.22,2.28,3.81,5.34,.163,"bay"),(.64,3.71,3.81,5.34,.163,"bay")],
        5:[(.4,4.62,4.57,5.61,.153,"vent")]})
    annex(env,ISMAEL,7.39,"Foam","Red oxide",{
        0:[(.48,3.45,8.49,9.81,.176,"pane")],
        1:[(x,2.67,8.51,9.79,.174,"bay") for x in (.19,.5,.81)],
        2:[(.57,2.83,8.51,9.79,.174,"vent")],
        3:[(.18,2.32,8.44,9.78,.172,"pane"),(.46,1.43,None,2.24,.322,"door"),
           (.789,3.18,8.44,9.78,.172,"bay")]})
    annex(env,LONG,9.45,"Sea mist","Tin",{
        0:[((i+.5)/9,2.52,11.17,12.43,.212,"vent" if i%3==0 else "bay")
           for i in range(9) if i!=4]+[(.50,1.55,None,2.42,.33,"door")],
        1:[(.5,3.54,10.88,12.39,.183,"pane")],
        3:[(.46,3.32,11.07,12.37,.143,"vent")]})
    annex(env,STORE,6.89,"Foam","Tin",{
        0:[(.43,2.74,9.01,9.75,.16,"vent")],
        2:[(.50,2.11,None,2.57,.235,"gate")]})

    s = Site(env,ARCADE,7,("Covered turn","Edge channels","Post bases and purlins"))
    # Two arms share one fold at the turn. Pitch the roof with the terrain,
    # keeping both ends open. The lower grade is steep beside the doorway.
    assert float(s.tags["height"])==2.5
    a,b,c,d,e,f = s.ring
    g = env.ground
    def high(q):
        return g(q)+2.50
    panels = [[a,b,c],[a,c,f],[f,c,d],[f,d,e]]
    folded(s.base,panels,high,.103,"Salt air","Rail","Canvas")

    def cover(p):
        # Terminate every pier and purlin on the actual folded underside.
        def det(o,u,v):
            return (u[0]-o[0])*(v[1]-o[1])-(v[0]-o[0])*(u[1]-o[1])
        for o,u,v in panels:
            x,y = det(o,p,v)/det(o,u,v),det(o,u,p)/det(o,u,v)
            if min(x,y,1-x-y)>=-1e-8:
                return high(o)*(1-x-y)+high(u)*x+high(v)*y
        raise ValueError(p)

    entry = env.doors[ISMAEL,"door"]
    for l,r,t,u in ((a,b,c,f),(f,c,d,e)):
        def pos(x,y):
            return blend(blend(l,r,x),blend(u,t,x),y)
        for i in range(13):
            for j in range(6):
                x,y = j/5,i/12
                q = pos(x,y)
                assert cover(q)-g(q)>2.38
        for x in (.083,.917):
            p,q = pos(x,.018),pos(x,.982)
            beam(s.mid,"Marine",xyz(p,cover(p)-.137),xyz(q,cover(q)-.137),.11,.134)
            for y in ((.04,.34,.68,.958) if l==a else (.29,.61,.95)):
                p = pos(x,y)
                assert entry.distance(Point(p)) > 1.09
                post(s.base,"Rail",p,.124,g(p)-.13,cover(p)-.043)
                post(s.near,"Mortar",p,.21,g(p)-.058,g(p)+.17)
        for i in range(1,7):
            p,q = pos(.024,i/7),pos(.976,i/7)
            beam(s.near,"Tin",xyz(p,cover(p)-.11),xyz(q,cover(q)-.11),.073,.084)
    s.finish()


def check_clearances(env):
    """Probe the generated triangles at the centre and both sides of each opening."""
    from mathutils.bvhtree import BVHTree

    for level in range(3):
        coords,faces = [],[]
        for obj in env.kit.bpy.context.scene.objects:
            tier = 2 if obj.name.startswith("Near ") else int(obj.name.startswith("Mid "))
            if tier>level:
                continue
            mesh = obj.data
            mesh.calc_loop_triangles()
            offset = len(coords)
            coords.extend(tuple(v.co) for v in mesh.vertices)
            faces.extend(tuple(offset+i for i in t.vertices) for t in mesh.loop_triangles)
        tree = BVHTree.FromPolygons(coords,faces,all_triangles=True)

        def test(key,p,z,required=True):
            hit,normal,_,_ = tree.ray_cast(xyz(p,z+1.65),(0,0,-1),1.66)
            if required:
                assert hit and normal.z>.92 and -.003<hit.z-z<.028,(key,p,level,hit,z)
            else:
                assert not hit or hit.z<z+.05,(key,p,level,hit)
            assert tree.ray_cast(xyz(p,z+.08),(0,0,1),2.0)[0] is None,(key,p,level)

        for (key,_),area in env.doors.items():
            a,b,c,d = list(area.exterior.coords)[:-1]
            edge = .15/dist(a,b)
            for t in (edge,.5,1-edge):
                p,q = blend(a,b,t),blend(d,c,t)
                for depth in (-1,-.1,.015,dist(p,q)-.137):
                    u = shift(p,unit(p,q),depth)
                    test(key,u,env.ground(u)+(.023 if depth>0 else 0),depth>0)
        for key,(a,b,stage) in env.lips.items():
            tangent = unit(a,b)
            inward = left(tangent)
            if not Polygon(env.way(key)).contains(Point(shift(blend(a,b,.5),inward))):
                inward = (-inward[0],-inward[1])
            for side in (-.66,0,.66):
                p = shift(blend(a,b,.5),tangent,side)
                for depth in (.015,.11,.45,1.07,2.64,3.7):
                    q = shift(p,inward,depth)
                    test(key,q,stage(q))

        # Follow both paving bands and the full return, including the
        # splayed joint where the timber meets the level concrete.
        f,center,z = env.forecourt
        for y in (center-.96,center,center+.96,center+1.08,center+2.5,center+3.93):
            for i in range(-63,64):
                test(FISH,f.at(i/4,y),z)
        a,b,stage = env.lips[FISH]
        r = env.way(FISH)
        for t in (.08,.5,.92):
            mouth = blend(a,b,t)
            head = blend(r[2],r[7],t)
            x,y = f.uv(mouth)
            for d in (.01,.15,.65,1.4):
                test(FISH,f.at(x,y+d),z)
            for i in range(100):
                p = blend(mouth,head,(i+.5)/100)
                test(FISH,p,stage(p))
            for i in range(1,62):
                depth = i/5
                height = z-(z-.018)*max(0,depth-center-4)/(12.4-center-4)
                test(FISH,f.at(x,depth),height)


def model(env):
    env.kit.CREDIT += " Original art © Open PTY contributors, CC BY 4.0."
    scene = env.kit.bpy.context.scene
    scene["Credit"] = env.kit.CREDIT
    scene["Survey"] = ("Z1 #1592 quick | naos.plan.json | tagged heights and levels where present. "
                       "Estimated decks, foundations, roofs, doors and fittings. STRI piers private.")
    scene["Deck estimates"] = ("Pesca 0.360 at forecourt to 0.024 under roof, Mirador 0.021, "
                               "Naos 0.614–0.909, floating -0.84 m before finish.")
    scene["Water"] = "Viewer ocean -1.4 m. Pile penetration and freeboard estimated."
    scene["OSM extract SHA256"] = PLAN["pin"]
    scene["Evidence"] = ("naospesca 0/1 | open hip and lamp type. naosmirador 0 | shade and guard. "
                         "naosmuelle 0/1 | local palette, benches, paving and lamps. "
                         "Forecourt layout and grade estimated. naosgarita 0 | service finishes. "
                         "Photo matches to hidden annexes unresolved.")
    env.done, env.doors, env.lips = set(), {}, {}
    widths = {**PLAN["estimatedWidths"],**PLAN["widths"]}
    env.roads = union_all([LineString(env.way(k)).buffer(w/2) for k,w in widths.items()])
    fishing(env)
    pavilion(env)
    lookout(env)
    stri(env)
    mine_dock(env)
    annexes(env)
    assert env.done == set(env.area["refs"]) and len(env.doors)==7
    assert set(env.lips)=={FISH,LOOK,QUAY,FLOAT}
    check_clearances(env)
    print("Checked",len(env.done),"areas,",len(env.doors),"recesses and",len(env.lips),"pier ends at all three LODs")


if __name__ == "__main__":
    build(NAME,PLAN,model,PAINT,GROUPS)
