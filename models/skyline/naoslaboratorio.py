# SPDX-License-Identifier: GPL-3.0-or-later
"""Isla Naos #1592 | Smithsonian pavilions, 2027-01-01.

Original artwork © 2027 Open PTY contributors, CC BY 4.0.
Plan © OpenStreetMap contributors, ODbL 1.0, Panama 2026-12-26.
Adjusted Copernicus GLO-30 display surface, EGM2008. See SOURCES.md.

Street observations only. naosstri-0 and naossendero-1 inform the low
shaded fronts, naoscalzada-0 the framed three-storey end and ochre hood,
naosgarita-0 the pale service walls and vents. The other approaches show
occlusions or the opposite shore. No photo-derived textures or signage.
Bay assignments, concealed elevations, roof structure, thresholds and
grades are estimates. No access or interior layout is inferred.

2027-01-01 revision: support the 356 stair and model its setback.
naosstri-0 and naossendero-0 show red and pale paving beside planting.
The strip limits, hedge spacing and junction with the steps are estimates.
"""
import json
from math import ceil, cos, dist, floor, sin
from pathlib import Path

from shapely import LineString, MultiPoint, Polygon
from shapely.geometry.polygon import orient

from cinta import Part, blend, disk, left, shift, unit
from cinta_host import build, check


NAME = "naoslaboratorio"
PLAN = json.loads(Path(__file__).with_name("naos.plan.json").read_text())
SITE = PLAN["regions"][NAME]
LAB, SEA, HIGH, EAST, LONG, WEST, RED, LINK = SITE["refs"]
PAVING_LIFT = .055  # Estimated finish above the display surface at 356.
GROUPS = ["356 | Laboratorio", "356 | Portal y galería", "Mar | Pabellón abierto",
          "359 | Edificio de tres niveles", "352 | Ala larga", "332 | Ala norte",
          "Calzada | Casetas y cubierta exenta"]
PAINT = {
    "Sea salt": ("Paint", "d6e7dc"), "Chalk white": ("Paint", "e9ede2"),
    "Celadon": ("Paint", "c0d8cd"), "Mist": ("Paint", "dce6e4"),
    "Honey": ("Paint", "deb467"), "Straw": ("Paint", "f1d393"),
    "Pier": ("Concrete", "a6b5ab"), "Rib": ("Concrete", "94a6a3"),
    "Footing": ("Concrete", "858f8a"), "Cast": ("Concrete", "b1b8b2"),
    "Soffit": ("Concrete", "7b8983"), "Reveal": ("Paint", "83958e"),
    "Zinc": ("Metal", "91999b"),
    "Fold": ("Metal", "c0c8c6"), "Oxide": ("Metal", "994c41"),
    "Red seam": ("Metal", "bb6855"), "Shadow": ("Metal", "424e4e"),
    "Frame": ("Metal", "dce1d8"), "Strut": ("Metal", "6a7877"),
    "Vent": ("Metal", "364542"), "Linen": ("Metal", "adbdb6"),
    "Green glass": ("Glass", "35534e"), "Blue glass": ("Glass", "405c64"),
    "Transom": ("Glass", "263937"), "Vestibule": ("Glass", "203337"),
    "Red paving": ("Concrete", "b85c50"), "Apron": ("Concrete", "c9c5b9"),
    "Walkway": ("Concrete", "b9b6ac"), "Verge": ("Paint", "729450"),
    "Hedge": ("Paint", "315e39"), "Shoot": ("Paint", "507b3e"),
    "Bloom": ("Paint", "d84b37"),
}


def breaks(env, a, b):
    """All display triangle edges in city space, including the SW-NE diagonal."""
    def grid(p):
        x, z = env.area["base"]
        e, s = x+p[0], z-p[1]
        return e/5, s/5, (e+s)/5

    cuts = {0., 1.}
    for u, v in zip(grid(a), grid(b)):
        for i in range(floor(min(u, v))+1, ceil(max(u, v))):
            cuts.add((i-u)/(v-u))
    return sorted(cuts)


def page(p, mat, x, r, y, low, high):
    """Exterior faces towards negative local Y."""
    assert x < r and low < high
    p.face(mat, (x,y,low), (r,y,low), (r,y,high), (x,y,high))


def trim(p, mat, x, r, y, back, low, high, underside=None, *, ends=True):
    """Projecting trim, omitting the back buried in the support."""
    assert y < back
    page(p, mat, x, r, y, low, high)
    if ends:
        p.face(mat, (x,back,low), (x,y,low), (x,y,high), (x,back,high))
        p.face(mat, (r,y,low), (r,back,low), (r,back,high), (r,y,high))
    p.face(mat, (x,y,high), (r,y,high), (r,back,high), (x,back,high))
    p.face(underside or mat, (x,back,low), (r,back,low), (r,y,low), (x,y,low))


class Frame:
    """Each elevation follows its own survey edges, including intermediate nodes."""
    def __init__(self, site, chain, group, title):
        self.site, self.env = site, site.env
        self.chain = chain
        self.stations = [0.]
        for a,b in zip(chain,chain[1:]):
            self.stations.append(self.stations[-1]+dist(a,b))
        self.length = self.stations[-1]
        self.parts = [Part(group, prefix+site.label+" | "+title+" "+suffix)
                      for prefix,suffix in (("", "shell"), ("Mid ", "bays"), ("Near ", "details"))]
        self.far, self.mid, self.near = self.parts

    def xy(self, x, y):
        i = sum(x > u for u in self.stations[1:-1])
        a,b = self.chain[i:i+2]
        u = unit(a,b)
        return shift(shift(a,u,x-self.stations[i]),left(u),y)

    def grade(self, x, y):
        return self.env.ground(self.xy(x,y))

    def finish(self):
        # Split the long headers and strips at small survey bends too. A
        # straight chord above a segmented skirt would leave daylight gaps.
        for p in self.parts:
            if not p.faces:
                continue
            for x in self.stations[1:-1]:
                points, colors = list(p.points), list(p.slots)
                faces, indices = p.faces, p.index
                p.faces, p.index = [], []
                for face, color in zip(faces,indices):
                    ring = [points[j] for j in face]
                    if min(v[0] for v in ring) < x < max(v[0] for v in ring):
                        sides = [[],[]]
                        for a,b in zip(ring,ring[1:]+ring[:1]):
                            if a[0] <= x:
                                sides[0].append(a)
                            if a[0] >= x:
                                sides[1].append(a)
                            if (a[0]-x)*(b[0]-x) < 0:
                                v = blend(a,b,(x-a[0])/(b[0]-a[0]))
                                for side in sides:
                                    side.append((x,v[1],v[2]))
                        for side in sides:
                            p.face(colors[color],*side)
                    else:
                        p.face(colors[color],*ring)
            p.points = [(*self.xy(x,y),z) for x,y,z in p.points]
            self.site.add(p)

    def skirt(self, x, r, top):
        # The wall can run into the rising hillside. Keep the bottom buried.
        cuts = [x]+[u for u in self.stations if x < u < r]+[r]
        for a,b in zip(cuts,cuts[1:]):
            xs = [a+(b-a)*t for t in breaks(self.env,self.xy(a,0),self.xy(b,0))]
            # Merge nearly straight runs only after checking every crossing.
            # At least 75 mm of embedment remains over the entire segment.
            knots = []
            for t in xs:
                knots.append((t,min(top-.08,self.grade(t,0)-.09)))
            start = 0
            while start < len(knots)-1:
                u,lo = knots[start]
                for end in range(len(knots)-1,start,-1):
                    v,hi = knots[end]
                    if all(abs(h-lo-(hi-lo)*(t-u)/(v-u)) < .014
                           for t,h in knots[start+1:end]):
                        break
                start = end
                self.far.face(self.site.wall,(u,0,lo),(v,0,hi),(v,0,top),(u,0,top))


class Building:
    def __init__(self, env, key, order, label, group, datum, wall="Sea salt"):
        check()
        self.env, self.key, self.label, self.group = env, key, label, group
        self.tags = env.features[key]["tags"]
        self.datum, self.wall = datum, wall
        self.top = datum+float(self.tags["height"])
        pts = env.way(key)
        self.ring = [pts[i] for i in order]
        assert sorted(order) == list(range(len(pts))) and Polygon(self.ring).exterior.is_ccw
        self.parts = []
        self.env.kit.bpy.context.scene[label] = (
            f"{key} v{env.features[key]['v']} | estimated datum {datum:.3f} m EGM2008"
            f" | tagged {self.tags['height']} m | levels {self.tags.get('building:levels','unknown')}"
            f" | roof {self.tags.get('roof:shape','estimated')} {self.tags.get('roof:colour','')}")
        print(label, key, "datum", datum, "summit", self.top)

    def add(self, p):
        self.parts.append(p)

    def finish(self):
        # Sweep each assembly's projected hull against the retained road widths.
        hull = MultiPoint([v[:2] for p in self.parts for v in p.points]).convex_hull
        margin = min(hull.distance(LineString(self.env.way(k)))-w/2
                     for k,w in PLAN["widths"].items())
        assert margin > .1, (self.key,margin)
        assert abs(max(v[2] for p in self.parts for v in p.points)-self.top) < .0001
        print(self.label, "road/path margin", round(margin,3))
        for p in self.parts:
            p.finish()

    def faces(self, corners):
        ring = self.ring+[self.ring[0]]
        self.sides = [ring[a:b+1] for a,b in zip(corners,corners[1:]+[len(self.ring)])]
        self.width = sum(dist(side[0],side[-1]) for side in self.sides[1::2])/2
        self.length = dist(self.sides[0][0],self.sides[0][-1])

    def point(self, x, y):
        # Interpolate surveyed sides instead of rectifying the footprint.
        t, v = x/self.length, y/self.width
        def along(chain, s):
            if len(chain)==2:
                return blend(*chain,s)
            pairs = list(zip(chain,chain[1:]))
            remaining = s*sum(dist(a,b) for a,b in pairs)
            for a,b in pairs:
                if remaining <= dist(a,b) or b==chain[-1]:
                    return blend(a,b,remaining/dist(a,b))
                remaining -= dist(a,b)
        front = along(self.sides[0],t)
        back = along(self.sides[2][::-1],t)
        q = blend(front,back,v)
        if len(self.sides[3])>2:
            # The pavilion's additional node is on the left rake.
            a = along(self.sides[3][::-1],v)
            b = blend(self.sides[0][0],self.sides[2][-1],v)
            q = tuple(z+(i-j)*(1-t) for z,i,j in zip(q,a,b))
        return q


def roof(site, rise, front=0, rear=0, end=0):
    """Folded sheets, exposed lower skin, edge returns and a raised ridge."""
    red = site.tags.get("roof:colour")=="red"
    sheet, seam = ("Oxide","Red seam") if red else ("Zinc","Fold")
    shell, cap, near = [Part(site.group,p+site.label+" | "+n) for p,n in
                        (("", "paired slopes"),("", "ridge roll"),("Near ", "standing seams"))]
    w, length = site.width, site.length
    low = site.top-rise-.055
    thick = .155 if site.key!=LINK else .115
    site.eave = low-thick
    def level(y):
        return low+rise*(1-abs(2*y/w-1))
    def at(x,y,h=0):
        return (*site.point(x,y),level(y)+h)
    xs = [-end,length+end]
    ys = [-front,w/2,w+rear]
    for chain in (site.sides[0],site.sides[2][::-1]):
        lengths = [dist(a,b) for a,b in zip(chain,chain[1:])]
        xs.extend(length*sum(lengths[:i])/sum(lengths) for i in range(1,len(lengths)))
    xs.sort()
    if len(site.sides[3])==3:
        a,b,c = site.sides[3]
        ys.insert(2,w*dist(b,c)/(dist(a,b)+dist(b,c)))
    for a,b in zip(xs,xs[1:]):
        for u,v in zip(ys,ys[1:]):
            ring = [(a,u),(b,u),(b,v),(a,v)]
            shell.face(sheet,*(at(*q) for q in ring))
            shell.face("Soffit",*(at(*q,-thick) for q in reversed(ring)))
            for i,(p,q) in enumerate(zip(ring,ring[1:]+ring[:1])):
                if (u==ys[0],b==xs[-1],v==ys[-1],a==xs[0])[i]:
                    shell.face(seam if red else "Fold",at(*p,-thick),at(*q,-thick),at(*q),at(*p))
    # A folded cap with closed rakes and no duplicate faces along the crest.
    for u,v in ((w/2-.19,w/2),(w/2,w/2+.19)):
        a,b = xs[0]+.01,xs[-1]-.01
        cap.face(seam,at(a,u,.055),at(b,u,.055),at(b,v,.055),at(a,v,.055))
        cap.face(seam,at(a,u),at(a,u,.055),at(a,v,.055),at(a,v))
        cap.face(seam,at(b,v),at(b,v,.055),at(b,u,.055),at(b,u))
        y = u if u<w/2 else v
        edge = [at(a,y),at(b,y),at(b,y,.055),at(a,y,.055)]
        cap.face(seam,*(edge if y<w/2 else edge[::-1]))
    count = ceil((length+2*end)/1.16)
    for i in range(1,count):
        x = -end+(length+2*end)*i/count
        for u,v in ((-front+.02,w/2-.19),(w/2+.19,w+rear-.02)):
            for a,b,h,j in ((x-.025,x,0,.034),(x,x+.025,.034,0)):
                near.face(seam,at(a,u,h),at(b,u,j),at(b,v,j),at(a,v,h))
    site.rise = rise
    for p in (shell,cap,near):
        site.add(p)


def strip(f, x, r, lo, hi, count, fraction, kind="triple", depth=.34):
    """Cut through the masonry to the glazing. Keep the returns at medium range."""
    far,mid,near = f.parts
    wall = f.site.wall
    vent = kind=="vent"
    pitch = (r-x)/count
    width = pitch*fraction
    assert width > .48
    a,b = x+(pitch-width)/2,r-(pitch-width)/2
    page(far,wall,x,a,0,lo,hi)
    page(far,wall,b,r,0,lo,hi)
    glass = "Vent" if vent else ("Green glass" if kind=="triple" else "Blue glass")
    page(far,glass,a,b,depth,lo,hi)
    far.face("Pier",(a,0,lo),(b,0,lo),(b,depth,lo),(a,depth,lo))
    far.face("Soffit",(a,depth,hi),(b,depth,hi),(b,0,hi),(a,0,hi))

    def jamb(p,t,right):
        verts = [(t,0,lo),(t,depth,lo),(t,depth,hi),(t,0,hi)]
        p.face("Reveal" if right else "Soffit",*(verts if right else verts[::-1]))
    jamb(far,a,True)
    jamb(far,b,False)
    for i in range(count):
        u = a+i*pitch
        v = u+width
        if i:
            k = u-(pitch-width)
            page(mid,wall,k,u,0,lo,hi)
            jamb(mid,k,False)
            jamb(mid,u,True)
        if vent:
            # Sloping blades return into the dark louvre opening.
            for j in range(4):
                z = lo+(.09+j*.23)*(hi-lo)
                near.face("Linen",(u,.042,z),(v,.042,z),(v,depth,z+.12),(u,depth,z+.12))
                page(near,"Pier",u,v,.042,z-.033,z)
            continue
        lip = "Straw" if f.site.key in (LAB,RED) else "Cast"
        if not (f.site.key==HIGH and f.chain==f.site.sides[2]):
            trim(near,lip,u-.095,v+.095,-.127,.014,lo-.092,lo-.006,"Soffit")
        # Recessed head light, side stiles, and individually returned mullions.
        top = hi-min(.32,(hi-lo)*.23)
        page(near,"Transom",u,v,depth-.018,top,hi)
        trim(near,"Frame",u,v,depth-.106,depth,top-.038,top+.026,ends=False)
        panes = {"triple":3, "pair":2, "single":1}[kind]
        for j in range(panes+1):
            center = u+.035+(width-.07)*j/panes
            # Extruded channels terminate against the sill and the crossbar.
            mat = "Frame" if j in (0,panes) else "Linen"
            l,rgt,y = center-.033,center+.033,depth-.088
            page(near,mat,l,rgt,y,lo,top-.038)
            near.face(mat,(l,depth,lo),(l,y,lo),(l,y,top-.038),(l,depth,top-.038))
            near.face(mat,(rgt,y,lo),(rgt,depth,lo),(rgt,depth,top-.038),(rgt,y,top-.038))
        page(near,"Frame",u,v,depth-.054,lo,lo+.058)


def lab_setback(f, a, b, edge, toe, apron):
    """356 only. Join the stair toe to a short strip inside the shared path."""
    center = (a+b)/2
    l,r = center-1.1,center+1.1
    paving = Part(2,"356 | Forecourt and planted strip")
    hedge = Part(2,"Mid 356 | Window hedge")
    flowers = Part(2,"Near 356 | Flower clusters")

    # Estimated parallel to the local Calzada walk. Leave its entire
    # retained width alone. Negative frame Y points out from the facade.
    def path(x):
        return -4.8+.23*(x-center)

    def vertex(x,y):
        h = f.grade(x,y)+PAVING_LIFT
        if l <= x <= r and y==toe:
            h = apron
        return x,y,h

    def section(x):
        y = path(x)
        return [vertex(x,j) for j in (y-2.90,y-1.65,y,toe,edge,-.36)]

    # Share every seam, including the two stair cheeks. Only the centre
    # section at the toe is level. The flanks return to the local crossfall.
    start,end = 12.,36.4
    cuts = [start,a,l,center,r,b,end]
    xs = [start]
    for u,v in zip(cuts,cuts[1:]):
        count = ceil((v-u)/.8)
        xs.extend(u+(v-u)*i/count for i in range(1,count))
        xs.append(v)
    rows = [section(x) for x in xs]
    for u,v,left_row,right_row in zip(xs,xs[1:],rows,rows[1:]):
        outside = v<=a or u>=b
        surface = "Verge" if outside else "Apron"
        finishes = ["Walkway","Red paving",surface]
        if v<=l or u>=r:
            finishes.append(surface)
        if outside:
            finishes.append("Verge")
        for i,mat in enumerate(finishes):
            paving.face(mat,left_row[i],right_row[i],right_row[i+1],left_row[i+1])

    # Sink the exposed perimeter into the display surface. The existing
    # risers and side walls already close the edges against the stair.
    def base(v):
        return v[0],v[1],f.grade(*v[:2])-.10

    rim = set()
    for face in paving.faces:
        for i,j in zip(face,face[1:]+face[:1]):
            if (j,i) in rim:
                rim.remove((j,i))
            else:
                rim.add((i,j))
    points = list(paving.points)
    for i,j in sorted(rim):
        p,q = points[i],points[j]
        if a <= (p[0]+q[0])/2 <= b and min(p[1],q[1])>=toe:
            continue
        paving.face("Footing",base(p),base(q),q,p)

    lab_hedge(f,hedge,flowers)
    for p in (paving,hedge,flowers):
        p.points = [(*f.xy(x,y),z) for x,y,z in p.points]
        f.site.add(p)


def lab_hedge(f, hedge, flowers):
    # Low clipped foliage below the windows, broken at the entry. Root
    # the lower ring in the verge and keep the blossoms in the upper ring.
    for i in range(15):
        x,y = 13.1+.91*i,-1.40+.13*sin(3*i)
        height = .43+.09*cos(2*i)+.14*max(0,i-12)
        rings = []
        for radius,h in ((.43,-.04),(.54,height*.68),(.36,height)):
            ring = []
            for u,v in disk((x,y),radius,7,i):
                ring.append((u,v,f.grade(u,v)+h))
            rings.append(ring)
        for lower,upper in zip(rings,rings[1:]):
            for j in range(7):
                hedge.face("Hedge" if (i+j)%3 else "Shoot",
                           lower[j-1],lower[j],upper[j],upper[j-1])
        hedge.face("Shoot",*rings[-1])
        if i%4!=2 and i<13:
            for dx in (-.16,.13):
                u,v = x+dx,y-.22+.06*cos(i)
                h = f.grade(u,v)+height
                flowers.prism("Bloom",disk((u,v),.10,5,i),h-.10,h+.065)


def landing(f, a, b, z, steps, run=0):
    """A shallow stoop on solid risers and, where space allows, a side return."""
    p = f.far
    edge = -1.64
    center = (a+b)/2
    toe = edge-.32*(steps-1)
    foot = f.grade(center,toe)
    if f.site.key==LAB:
        # Set all three risers from the high side, not the centre sample.
        cuts = breaks(f.env,f.xy(center-1.1,toe),f.xy(center+1.1,toe))
        foot = max(f.grade(center-1.1+2.2*t,toe) for t in cuts)+PAVING_LIFT
        lab_setback(f,a,b,edge,toe,foot)
    rise = (z-foot)/steps
    assert .06 < rise < .195, (f.site.label,rise)
    assert min(z-f.grade(x,1.16) for x in (a,center,b)) > .03
    for x in (center-1.10,center,center+1.10):
        support = foot if f.site.key==LAB else f.grade(x,toe)
        assert .055 < z-(steps-1)*rise-support < .205
    # Adjacent risers share edges only. The toe sinks below the crossfall.
    def side(x,y,t,h,j,right):
        q = [(x,y,f.grade(x,y)-.1),(x,t,f.grade(x,t)-.1),(x,t,j),(x,y,h)]
        p.face("Footing",*(q if right else q[::-1]))
    last = 0
    for i in range(steps):
        y = edge-i*.32
        h = z-i*rise
        l,r = (center-1.10,center+1.10) if i else (a,b)
        p.face("Cast",(l,y,h),(r,y,h),(r,last,h),(l,last,h))
        side(l,y,last,h,h,False)
        if i or not run:
            side(r,y,last,h,h,True)
        low = h-rise if i+1<steps else min(f.grade(x,y) for x in (l,r))-.1
        page(p,"Footing",l,r,y,low,h)
        if not i:
            for u,v in ((l,center-1.10),(center+1.10,r)):
                page(p,"Footing",u,v,y,min(f.grade(u,y),f.grade(v,y))-.10,low)
        last = y
    if run:
        # Taper the far end onto the actual grade on both edges. Keep this
        # speculative transition entirely inside the forecourt.
        x = b+run
        y,t = edge,-.23
        h,j = f.grade(x,y)+.012,f.grade(x,t)+.012
        assert max(abs(z-h),abs(z-j)) < run/12
        p.face("Cast",(b,y,z),(x,y,h),(x,t,j))
        p.face("Cast",(b,y,z),(x,t,j),(b,t,z))
        for v,k,front in ((y,h,True),(t,j,False)):
            q = [(b,v,f.grade(b,v)-.09),(x,v,k-.11),(x,v,k),(b,v,z)]
            p.face("Footing",*(q if front else q[::-1]))
        side(x,y,t,h,j,True)
        side(b,t,0,z,z,True)


def porch(f, a, b, steps, run):
    """Deep shadow box, slab underside, recessed double leaf and bright fascia."""
    p,m,n = f.parts
    site = f.site
    h, z, d = site.datum+2.91,site.datum,1.16
    x = (a+b)/2
    f.skirt(a,b,z)
    p.face("Cast",(a,0,z),(b,0,z),(b,d,z),(a,d,z))
    p.face("Soffit",(a,d,h),(b,d,h),(b,0,h),(a,0,h))
    p.face("Reveal",(a,0,z),(a,d,z),(a,d,h),(a,0,h))
    p.face("Soffit",(b,d,z),(b,0,z),(b,0,h),(b,d,h))
    page(p,"Vestibule",a,b,d,z,h)
    page(p,site.wall,a,b,0,h,site.datum+3.35)
    for u in (x-1.05,x,x+1.05):
        if site.key==LAB:
            trim(m,"Frame",u-.046,u+.046,d-.13,d,z,h-.02)
        else:
            trim(m,"Frame",u-.046,u+.046,d-.13,d+.02,z+.003,h-.02)
    trim(m,"Linen",a,b,d-.15,d+.012,z+2.27,z+2.37,ends=False)
    for u,v in ((a,x-1.1),(x+1.1,b)):
        trim(m,"Celadon",u,v,d-.078,d+.04,z+.006,z+.86,ends=False)
        page(n,"Green glass",u,v,d-.015,z+.86,z+2.27)
    for u in (x-.54,x+.54):
        trim(n,"Strut",u-.47,u+.47,d-.064,d+.016,z+.012,z+.18)
        trim(n,"Frame",u-.473,u+.473,d-.081,d+.015,z+.92,z+1.01)
        page(n,"Blue glass",u-.465,u+.465,d-.019,z+1.02,z+2.24)
    # Keep the full stair width clear between the column bases.
    for u in (a+.24,b-.24):
        p.box("Pier",u-.155,u+.155,-1.58,-1.23,z-.03,h+.115)
        n.box("Chalk white",u-.205,u+.205,-1.62,-1.19,z-.016,z+.62)
    trim(p,"Pier",a-.62,b+.62,-1.92,.055,h+.08,h+.29,"Soffit")
    trim(m,"Honey",a-.65,b+.65,-1.98,-1.91,h+.09,h+.285)
    trim(n,"Straw",a-.66,b+.66,-2.0,-1.90,h+.27,h+.316)
    landing(f,a,b,z,steps,run)
    base = f.env.area["base"]
    def camera(u,v,alt):
        e,north = f.xy(u,v)
        return tuple(round(t,3) for t in (base[0]+e,base[1]-north,alt))
    eye = f.grade(x-3.2,-6)+1.65+(PAVING_LIFT if site.key==LAB else 0)
    print(site.label,"detail",camera(x-3.2,-6,eye),
          "to",camera(x,d,z+1.47))
    if site.key==HIGH:
        print(site.label,"approach",(-1300.12,5969.21,3.732),"to",(-1335,5971.3,12.5))
    else:
        print(site.label,"approach",camera(x-13,-11,f.grade(x-13,-11)+1.65),
              "to",camera(x-4,0,z+2.35))


def shade(f, a, b, z, depth, material="Pier"):
    trim(f.mid,material,a,b,-depth,.06,z,z+.17,"Soffit")
    trim(f.near,"Honey" if f.site.key in (LAB,RED) else "Linen",
         a-.012,b+.012,-depth-.037,-depth+.01,z+.022,z+.166)


def front(site, center, width, steps, run, counts):
    """Individually spaced fronts. The high wing has three distinct wall tiers."""
    f = Frame(site,site.sides[0],2 if site.key==LAB else site.group,"Calzada")
    length,z = f.length,site.datum
    a,b = center-width/2,center+width/2
    porch(f,a,b,steps,run)
    high = site.key==HIGH
    for i,(u,v) in enumerate(((0,a),(b,length))):
        if site.key==LAB and i==0:
            # At the southern end the hill overtakes normal sill height.
            f.skirt(0,14,z+3.35)
            u = 14
        sill = z+(.96 if high else 1.13)
        head = z+(2.66 if high else 2.64)
        f.skirt(u,v,sill)
        strip(f,u,v,sill,head,counts[i],.39 if high else .56,
              "pair" if high else "triple")
        page(f.far,site.wall,u,v,0,head,z+3.35)
    if high:
        for j in range(2):
            floor_z = z+3.35+j*3.62
            page(f.far,site.wall,0,length,0,floor_z,floor_z+1.18)
            strip(f,0,length,floor_z+1.18,floor_z+2.96,12,.385,"pair",.43)
            page(f.far,site.wall,0,length,0,floor_z+2.96,floor_z+3.62)
        page(f.far,site.wall,0,length,0,z+10.59,site.eave)
        for k in range(7):
            j = .23+(length-.46)*k/6
            trim(f.mid,"Rib",j-.18,j+.18,-.19,.033,z+.29,site.eave-.01)
        for h in (3.58,7.2,10.82):
            shade(f,0,length,z+h,.26,"Rib")
    else:
        # A shaded clerestory below the folded roof, with wider ventilators
        # on the taller, narrower 352. No extra floor count assigned there.
        clerestory = {LAB:.55,RED:.81,LONG:1.32}[site.key]
        lo = site.eave-.5-clerestory
        page(f.far,site.wall,0,length,0,z+3.35,lo)
        strip(f,0,length,lo,site.eave-.5,{LAB:6,RED:9,LONG:12}[site.key],
              .65 if site.key==LONG else .50,"vent",.24)
        page(f.far,site.wall,0,length,0,site.eave-.5,site.eave)
        for u,v,n in ((0,a,counts[0]),(b,length,counts[1])):
            start = 14 if site.key==LAB and not u else u
            for k in range(1,n):
                j = start+(v-start)*k/n
                trim(f.mid,"Pier",j-.128,j+.128,-.143,.032,z+.21,z+3.12)
            shade(f,u,v,z+3.015,1.02 if site.key!=LONG else .82)
        if site.key==LAB:
            for j in (1.0,5.5,10.,14.):
                trim(f.mid,"Pier",j-.14,j+.14,-.148,.028,z+1.96,z+3.13)
        if site.key==LONG:
            shade(f,.14,length-.14,lo-.25,.44)
        # Short web stiffeners between the projecting lintel and eaves.
        count = {LAB:6,RED:9,LONG:12}[site.key]
        for j in range(count+1):
            u = .16+(length-.32)*j/count
            trim(f.near,"Rib",u-.076,u+.076,-.255,.018,z+3.16,site.eave+.008)
    f.finish()


def gable(site, index):
    f = Frame(site,site.sides[index],site.group,"Gable "+str(index))
    w,h,z = f.length,site.eave,site.datum
    high = site.key==HIGH
    # On the uphill return, keep openings above local ground.
    if high:
        for j in range(3):
            a,b = w*j/3,w*(j+1)/3
            low = max(f.grade(u,0) for u in (a,b))+.84
            if low < z+2.18:
                f.skirt(a,b,low)
                strip(f,a,b,low,z+2.94,1,.42,"pair",.39)
                page(f.far,site.wall,a,b,0,z+2.94,z+3.58)
            else:
                f.skirt(a,b,z+3.58)
        for j in range(2):
            lo = z+3.58+j*3.62
            page(f.far,site.wall,0,w,0,lo,lo+1.03)
            strip(f,0,w,lo+1.03,lo+2.7,3,.46,"pair",.42)
            page(f.far,site.wall,0,w,0,lo+2.7,lo+3.62)
        page(f.far,site.wall,0,w,0,z+10.82,h)
        for i in range(4):
            u = .24+(w-.48)*i/3
            base = max(z+.14,f.grade(u,0)-.07)
            trim(f.mid,"Rib",u-.18,u+.18,-.14,.029,base,h-.02)
        for j in range(3):
            k = z+3.42+j*3.62
            trim(f.mid,"Rib",0,w,-.186,.017,k,k+.39)
    else:
        lo = max(h-1.54,max(f.grade(u,0) for u in (0,w/2,w))+.32)
        if lo+.96 < h:
            f.skirt(0,w,lo)
            strip(f,0,w,lo,h-.49,3,.52,"vent",.24)
            page(f.far,site.wall,0,w,0,h-.49,h)
        else:
            f.skirt(0,w,h)
        trim(f.mid,"Pier",.02,w-.02,-.114,.028,h-.35,h-.13)
    # Cut the attic slot out of a trapezoid. Both slopes meet at the ridge.
    rise = site.rise
    a,b = w*.32,w*.68
    crown = h+rise*.64
    f.far.face(site.wall,(0,0,h),(a,0,h),(a,0,crown))
    f.far.face(site.wall,(b,0,h),(w,0,h),(b,0,crown))
    page(f.far,site.wall,a,b,0,h,h+.22)
    strip(f,a,b,h+.22,crown-.15,1,.55 if high else .75,"vent",.29)
    page(f.far,site.wall,a,b,0,crown-.15,crown)
    f.far.face(site.wall,(a,0,crown),(b,0,crown),(w/2,0,h+rise))
    f.finish()


def rear(site):
    f = Frame(site,site.sides[2],site.group,"Hillside")
    h,w = site.eave,f.length
    if site.key==LAB:
        f.skirt(0,w,h)
    else:
        # 359 backs directly onto w1121243267. Leave the entire shared
        # length plain at its level and avoid projecting into its roof.
        lo = h-(2.36 if site.key==HIGH else 1.68)
        f.skirt(0,w,lo)
        strip(f,0,w,lo,h-.74,8 if site.key==HIGH else 10,.49,
              "pair" if site.key==HIGH else "vent",.29)
        page(f.far,site.wall,0,w,0,h-.74,h)
    f.finish()


def laboratories(env):
    # Rightward as seen from Avenida Amador. The small changes of bearing
    # on 356 and 359 stay in the skin and the foundation.
    for key,order,corners,label,group,datum,wall,rise,projection,entry in (
        (LAB,[0,4,3,2,1],[0,2,3,4],"356",1,3.36,"Sea salt",2.29,
         (.89,.36,.28),(29.1,3.8,3,0,(3,1))),
        (HIGH,[2,1,0,5,4,3],[0,1,2,5],"359",4,6.29,"Mist",3.42,
         (.52,0,.29),(10.5,3.72,5,0,(2,9))),
        (LONG,[2,1,0,3],[0,1,2,3],"352",5,6.10,"Celadon",2.93,
         (.76,.48,.36),(47.5,3.84,4,0,(9,4))),
        (RED,[1,0,3,2],[0,1,2,3],"332",6,1.82,"Sea salt",2.95,
         (1.12,.52,.51),(5.7,3.74,2,6.4,(1,11))),
    ):
        s = Building(env,key,order,label,group,datum,wall)
        s.faces(corners)
        roof(s,rise,*projection)
        front(s,*entry)
        gable(s,1)
        gable(s,3)
        rear(s)
        s.finish()


def beam(p, s, mat, a, b, width, height, omit=()):
    """Web member with vertical section, running in the local X or Y direction."""
    x,y,z = a
    u,v,h = b
    assert (x==u and y<v) or (x<u and y==v)
    if x==u:
        ring = [(x-width/2,y,z),(x+width/2,y,z),(u+width/2,v,h),(u-width/2,v,h)]
    else:
        ring = [(x,y-width/2,z),(u,v-width/2,h),(u,v+width/2,h),(x,y+width/2,z)]
    bottom = [(*s.point(i,j),k-height/2) for i,j,k in ring]
    top = [(*s.point(i,j),k+height/2) for i,j,k in ring]
    p.face(mat,*top)
    p.face(mat,*bottom[::-1])
    for i in range(4):
        if i not in omit:
            p.face(mat,bottom[i-1],bottom[i],top[i],top[i-1])


def shelter(s, rise, spans, inset):
    """Open to the ground along both sides. Bearings follow each column foot."""
    roof(s,rise)
    big = s.key==SEA
    L,W,h = s.length,s.width,s.eave
    posts,frames,web = [Part(s.group,level+s.label+" | "+name) for level,name in
                        (("","columns"),("Mid ","trusses"),("Near ","webs and purlins"))]
    width = .32 if big else .16
    tie = h-.22 if big else h-.138
    def pitch(y):
        return h+rise*(1-abs(2*y/W-1))
    for i in range(spans+1):
        x = inset+(L-2*inset)*i/spans
        for y in (inset,W-inset):
            def square(r):
                return [s.point(x+u*r,y+v*r) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
            base = min(s.env.ground(p) for p in square(width*.83))-.09
            posts.prism("Pier" if big else "Frame",square(width/2),base,pitch(y)+.025)
            web.prism("Cast",square(width*.83),base-.015,base+.53)
            web.prism("Strut",square(width*.65),tie-.251,tie+.09)
        beam(frames,s,"Strut",(x,.18,tie),(x,W-.18,tie),width*.64,.17 if big else .105)
        for a,b in ((.12,W/2),(W/2,W-.12)):
            beam(frames,s,"Frame",(x,a,pitch(a)-.069),(x,b,pitch(b)-.069),width*.74,.165,
                 omit=(3,) if a<W/2 else (1,))
        if big:
            # Open triangular lattice under the long spans. No opaque end wall.
            for j in range(8):
                a,b = inset+(W-2*inset)*j/8,inset+(W-2*inset)*(j+1)/8
                sa,sb = (tie,pitch(b)-.12) if j%2==0 else (pitch(a)-.12,tie)
                beam(web,s,"Linen",(x,a,sa),(x,b,sb),.092,.113,omit=(1,3))
            web.prism("Frame", [s.point(x+u,W/2+v) for u,v in
                                 ((-.064,-.062),(.064,-.062),(.064,.062),(-.064,.062))],
                      tie,pitch(W/2)-.07)
        else:
            for a,b,z,k in ((inset,inset+.71,tie-.64,tie),(W-inset-.71,W-inset,tie,tie-.64)):
                beam(web,s,"Linen",(x,a,z),(x,b,k),.086,.088)
    for y in (inset,W-inset):
        beam(posts,s,"Shadow",(.07,y,h-.073),(L-.07,y,h-.073),width*.88,.21)
    for i in range(1,10 if big else 4):
        y = W*i/(10 if big else 4)
        z = pitch(y)-.047
        beam(web,s,"Strut",(.02,y,z),(L-.02,y,z),.099,.121)
    for p in (posts,frames,web):
        s.add(p)
    s.finish()


def open_roofs(env):
    s = Building(env,SEA,[2,1,0,4,3],"Seawater Pavilion",3,5.85)
    s.faces([0,1,2,3])
    shelter(s,2.20,4,.69)
    s = Building(env,LINK,[1,2,3,0],"Covered link",7,3.44)
    s.faces([0,1,2,3])
    shelter(s,.39,4,.36)


def booth(env, key):
    east = key==EAST
    s = (Building(env,EAST,[1,0,3,2],"East booth",7,4.925,"Sea salt") if east else
         Building(env,WEST,[1,2,3,4,0],"West booth",7,3.32,"Celadon"))
    canopy = Polygon(s.ring)
    if east:
        # The mapped 3 m hut intrudes into the retained 4 m drive. Preserve
        # the full survey in the scene record, trim only the conflicting edge
        # and keep the whole hood outside the drive, including its fascia.
        drive = "w1176297396"
        radius = PLAN["widths"][drive]/2+.22
        canopy = canopy.difference(LineString(env.way(drive)).buffer(radius))
        scene = env.kit.bpy.context.scene
        scene["East booth survey"] = json.dumps(env.features[EAST]["points"])
        scene["East booth adjustment"] = f"w1176297396 | cut at {radius:.2f} m from centre"
    edge = list(orient(canopy,1).exterior.coords)[:-1]
    rim = .35 if east else .19
    walls = list(orient(canopy.buffer(-rim,join_style="mitre"),1).exterior.coords)[:-1]
    p = Part(7,s.label+" | hood")
    p.prism("Honey" if east else "Fold",edge,s.top-.216,s.top,"Zinc")
    s.add(p)
    trim_ring = Part(7,"Mid "+s.label+" | soffit")
    soffit = list(orient(canopy.buffer(-.052,join_style="mitre"),1).exterior.coords)[:-1]
    trim_ring.prism("Soffit",soffit,s.top-.28,s.top-.208)
    s.add(trim_ring)
    for i,(a,b) in enumerate(zip(walls,walls[1:]+walls[:1])):
        f = Frame(s,[a,b],7,"Panel "+str(i+1))
        w = f.length
        if w < .92:
            f.skirt(0,w,s.top-.28)
        else:
            lo,hi = s.datum+(.93 if east else .85),s.top-.47
            f.skirt(0,w,lo)
            strip(f,0,w,lo,hi,1,.81 if w>2 else .67,"pair" if w>2 else "single",.165)
            page(f.far,s.wall,0,w,0,hi,s.top-.28)
            trim(f.mid,"Chalk white",.04,w-.04,-.088,.02,lo-.158,lo-.11)
        f.finish()
    s.finish()


def model(env):
    assert PLAN["pin"]=="1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    assert [env.features[k]["v"] for k in SITE["refs"]]==[5,10,9,1,6,3,8,2]
    assert not SITE["suppress"]
    env.kit.CREDIT += " Original artwork © 2027 Open PTY contributors, CC BY 4.0."
    scene = env.kit.bpy.context.scene
    scene["Credit"] = env.kit.CREDIT
    scene["Survey"] = ("Isla Naos #1592 | OSM Panama 2026-12-26 | Height above estimated "
                       "local datum. Roof pitches, recessed openings, thresholds, hidden "
                       "elevations and structure estimated. No access inferred.")
    scene["Plan origin east south"] = SITE["base"]
    scene["356 setback"] = ("Estimated extent, stair levels and planting. "
                            "Red and pale paving from street observations. Access unknown.")
    laboratories(env)
    open_roofs(env)
    booth(env,EAST)
    booth(env,WEST)


if __name__=="__main__":
    build(NAME,PLAN,model,PAINT,GROUPS)
