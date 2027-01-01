# SPDX-License-Identifier: GPL-3.0-or-later
# Modified 2027-01-01 for Open PTY · Z3 #1578, visitor bank and covered stair.
"""Escalinata y talud de Miraflores. Blender 5.3.1, Shapely 2.1.2.

Original art CC BY 4.0, Open PTY. Plan © OpenStreetMap contributors,
ODbL 1.0. Processed Copernicus GLO-30 surface, see SOURCES.md.
All dimensions and levels of the reconstruction are estimates. In particular
the stair rhythm, two service stairs, canopy, rails, retaining sections,
planting, signal hardware and parking layout interpret the supplied views.
The inset channels suggest the visible form only. No mechanism or operation
is assumed. No photo textures.
"""
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from math import ceil, cos, dist, hypot, pi, sin, tau
from pathlib import Path
from random import Random
import json

from shapely import (LineString, Point, Polygon, STRtree, box,
                     constrained_delaunay_triangles, get_parts, orient_polygons,
                     polygonize, union_all)

from cinta_host import build


PLAN = json.loads(Path(__file__).with_suffix(".plan.json").read_text())
C = 1 / hypot(1, 1.025)
S = 1.025*C
ROAD, WALK = 20.10, 20.21
# Tie into the existing four-metre tile roads at both ends of the drive.
TIE = .32 + 4*.015
CROSSINGS = (-58.5,-34.1)
CUT_RUN = 1.44
PADS = [477886487, 477886489, 477886492, 1113407513, 1113407514,
        1113415339, 1113432894, 1113432895]
COLLECTIONS = ["Banco y relleno", "Calzada del canal", "Estacionamiento",
               "Talud y cunetas", "Escalinatas", "Pasaje de arcos", "Jardines y luces"]
PAINT = {
    "Lawns": ("Paint","7da550"), "Swale": ("Paint","698f43"),
    "Crest": ("Paint","89ad59"), "Hollow": ("Paint","456438"),
    "Laurel": ("Paint","355e35"), "Sprout": ("Paint","719441"),
    "Bloom": ("Paint","cb427c"), "Rose": ("Paint","ed81ad"),
    "Pavement": ("Concrete","555f65"), "Bay": ("Concrete","646d71"),
    "Joint": ("Concrete","4b5358"), "Apron": ("Concrete","b0afa1"),
    "Board": ("Concrete","d1ccba"), "Cast": ("Concrete","9a9a8e"),
    "Undercut": ("Concrete","666a65"), "Drain": ("Concrete","394243"),
    "Basalt": ("Concrete","737a7d"), "Riser": ("Concrete","505861"),
    "Tunnel": ("Concrete","485259"), "Inset": ("Concrete","303840"),
    "Maize": ("Paint","ffca32"), "Amber": ("Paint","d79019"),
    "Stripe": ("Paint","f1eddb"), "Rail": ("Metal","e1e1d6"),
    "Satin": ("Metal","b1c0c6"), "Coal": ("Metal","293942"),
    "Zinc": ("Metal","859498"), "Lemon": ("Concrete","e4cfa8"),
    "Liner": ("Concrete","ab987e"), "Sun": ("Concrete","f4e9ce"),
    "Soffit": ("Concrete","766f66"), "Sky": ("Glass","8097b0"),
    "Overcast": ("Glass","7388a4"), "Tint": ("Glass","647d9c"),
    "Smoke": ("Glass","344357"), "Beacon": ("Glass","efe7c2"),
}
ORIGIN = (-7867.518, -2932.746)


def world(u, v):
    return ORIGIN[0]+C*u+S*v, ORIGIN[1]+S*u-C*v


def mix(a, b, t):
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def at(line, x):
    i = max(1, min(len(line)-1, bisect_right(line, (x, 1e6))))
    (a, z), (b, h) = line[i-1:i+1]
    return z+(h-z)*(x-a)/(b-a)


def sample(xs, step):
    xs = sorted(set(xs))
    yield xs[0]
    for a,b in pairwise(xs):
        n = ceil((b-a)/step)
        for j in range(1,n):
            yield a+(b-a)*j/n
        yield b


def strip(part, mat, a, b, width):
    """Horizontal marking or ribbon tilted along its length."""
    x,y = b[0]-a[0], b[1]-a[1]
    t = width*.5/hypot(x,y)
    part.face(mat, *((u+s*y*t,v-s*x*t,z) for (u,v,z),s in
                     [(a,1),(b,1),(b,-1),(a,-1)]))


def beam(part, mat, a, b, width, height, lid=None, ends=True):
    x,y = b[0]-a[0], b[1]-a[1]
    t = width*.5/hypot(x,y)
    top = [(u+s*y*t,v-s*x*t,z) for (u,v,z),s in [(a,1),(b,1),(b,-1),(a,-1)]]
    slab(part, mat, top, height, lid, ends)


def slab(part, mat, top, depth, lid=None, ends=True):
    low = [(x,y,z-depth) for x,y,z in top]
    part.face(lid or mat,*top)
    part.face(mat,*low[::-1])
    for i in range(len(top)):
        if ends or i%2:
            part.face(mat, low[i-1],low[i],top[i],top[i-1])


def post(part, mat, p, low, high, w, d=None, lid=None):
    x,y = p
    a,b = w/2, (d or w)/2
    part.box(mat,x-a,x+a,y-b,y+b,low,high,lid)


def pole(part, mat, p, lo, hi, r, s, n=6):
    a,b = [ [(p[0]+k*cos(i*tau/n),p[1]+k*sin(i*tau/n),h)
             for i in range(n)] for k,h in ((r,lo),(s,hi))]
    for i in range(n):
        part.face(mat,a[i-1],a[i],b[i],b[i-1])
    part.face(mat,*b)


class Site:
    def __init__(self,e):
        self.e = e
        x,y = e.local(ORIGIN)
        def uv(p):
            a,b = p[0]-x,p[1]-y
            return C*a-S*b,S*a+C*b
        self.ways = {k:[uv(p) for p in e.way(k)] for k in e.area["refs"]}
        self.parts = []
        self.ground = lambda u,v: e.ground(e.local(world(u,v)))
        self.pads = {k:Polygon(self.way(k)) for k in PADS+[388289618]}
        self.drive = self.way(839514983)
        self.lock = self.way(839514982)
        self.lower = sorted(self.way(85687021))+self.way(1223807381)[1:]
        self.toe = list(LineString(self.lower).offset_curve(-5,join_style="mitre").coords)
        self.shell = Shell(self)
        self.rng = Random(1578)

    def way(self,k):
        return self.ways["w"+str(k)]

    def part(self,i,label):
        a = self.e.Part(i,label)
        self.parts.append(a)
        return a

    def finish(self):
        totals = [0,0,0]
        for part in self.parts:
            lod = 2 if part.name.startswith("Near ") else int(part.name.startswith("Mid "))
            for i in range(lod,3):
                totals[i] += sum(len(f)-2 for f in part.faces)
            assert part.faces,part.name
            points = {}
            ids = [points.setdefault((*self.e.local(world(u,v)),z),len(points))
                   for u,v,z in part.points]
            part.points = points
            part.faces = [tuple(ids[i] for i in face) for face in part.faces]
            seen = set()
            for f in part.faces:
                key = tuple(sorted(f))
                assert key not in seen and len(set(f))==len(f),(part.name,f,[list(part.points)[v] for v in f])
                seen.add(key)
            part.finish()
        assert all(n<=limit for n,limit in zip(totals,[5000,18000,49000])),totals


def tris(poly):
    for tri in constrained_delaunay_triangles(poly).geoms:
        yield list(orient_polygons(tri).exterior.coords)[:-1]


class Shell:
    """Node the profiles before triangulation. Close every change of grade
    with a return, including the short edges where a stair meets a cheek.
    One oriented shell from the apron to the toe, without buried top decks.
    """
    def __init__(self,site):
        self.part = site.part(1,"Miraloma | fill, curbs, w263823743 and w263823744")
        self.cells = []
        self.faces = []
        self.side = defaultdict(list)
        self.levels = defaultdict(set)
        self.rim = []

    def add(self,poly,mat,z,edge="Cast"):
        if not hasattr(poly,"geom_type"):
            poly = Polygon(poly)
        for p in get_parts(poly):
            if not p.is_empty and p.area>1e-6:
                assert p.is_valid,(mat,p)
                self.cells.append((p,mat,z,edge))

    def band(self,a,b,mat,edge="Cast"):
        # Cross sections run from smaller to larger v, at increasing u.
        p,q = a
        r,s = b
        for v in [(p,r,s),(s,q,p)]:
            self.plane(v,mat,edge)

    def plane(self,pts,mat,edge):
        (x,y,z),(u,v,h),(i,j,k) = pts
        det = (u-x)*(j-y)-(i-x)*(v-y)
        assert abs(det)>1e-5,pts
        dx = ((h-z)*(j-y)-(k-z)*(v-y))/det
        dy = ((u-x)*(k-z)-(i-x)*(h-z))/det
        self.add([p[:2] for p in pts],mat,lambda a,b:z+dx*(a-x)+dy*(b-y),edge)

    def close(self):
        polygons = [r[0] for r in self.cells]
        tree = STRtree(polygons)
        edges = union_all([p.boundary for p in polygons],grid_size=.0001)
        def vertex(q,z):
            h = round(z(*q) if callable(z) else z,3)
            # A cut can differ by a millimetre after planar quantisation.
            return (*q,next((x for x in self.levels[q] if abs(x-h)<.0021),h))
        for region in polygonize(get_parts(edges)).geoms:
            p = region.representative_point()
            hit = tree.query(p,predicate="within")
            assert len(hit)==1,(region,hit)
            _,mat,z,edge = self.cells[hit[0]]
            for tri in tris(region):
                pts = [vertex(q,z) for q in tri]
                self.faces.append((Polygon(tri),pts,mat))
                self.part.face(mat,*pts)
                for a,b in zip(pts,pts[1:]+pts[:1]):
                    self.levels[a[:2]].add(a[2])
                    self.side[tuple(sorted((a[:2],b[:2])))].append((a,b,edge))

        for sides in self.side.values():
            assert len(sides)<=2
            if len(sides)==1:
                a,b,_ = sides[0]
                self.rim.append(LineString([a[:2],b[:2]]))
                sides.append(((*b[:2],3.),(*a[:2],3.),"Cast"))
            (a,b,m),(d,c,n) = sides
            if a[2]+b[2]<c[2]+d[2]:
                a,b,c,d,m = d,c,b,a,n
            assert a[2]>=c[2] and b[2]>=d[2],(a,b,c,d)
            # Split both jambs at every incident level to avoid T-junctions.
            for l,h in pairwise(sorted({c[2],a[2]}|{t for t in self.levels[a[:2]] if c[2]<t<a[2]})):
                self.part.face(m,(*a[:2],l),d,(*a[:2],h))
            for l,h in pairwise(sorted({d[2],b[2]}|{t for t in self.levels[b[:2]] if d[2]<t<b[2]})):
                self.part.face(m,a,(*b[:2],l),(*b[:2],h))
        floor, = polygonize(self.rim).geoms
        assert not floor.interiors
        for t in tris(floor):
            self.part.face("Undercut",*((*q,3.) for q in t[::-1]))
        links = Counter((a,b) for f in self.part.faces for a,b in zip(f,f[1:]+f[:1]))
        verts = list(self.part.points)
        for (a,b),n in links.items():
            assert n==1 and links[b,a]==1,(verts[a],verts[b],n,links[b,a],
                [[verts[i] for i in f] for f in self.part.faces if a in f and b in f])
        self.tree = STRtree([f[0] for f in self.faces])
        print("Closed bank",round(floor.area,2),"m²,",len(self.part.faces),"triangles")

    def surface(self,u,v):
        hits = self.tree.query(Point(u,v),predicate="intersects")
        assert len(hits),(u,v)
        def value(i):
            poly,((x,y,z),(a,b,h),(c,d,k)),mat = self.faces[i]
            return (z+(((u-x)*(d-y)-(v-y)*(c-x))*(h-z)+
                       ((v-y)*(a-x)-(u-x)*(b-y))*(k-z))/(2*poly.area),mat)
        return max(map(value,hits))

# Apron tie-in follows the approved east lock wall ramp(5) in absolute metres.
RAMP = [(-310,19.4),(34,19.4),(44,18.78),(77,14.17),(87,13.55),(337,13.55)]
CREST = [(-276,122.8),(-264,123.2),(-220,124.54),(-165,122.8),
         (-120,121.4),(-95,120.6),(-76,119.35),(-67,119.1)]
TERRACE = [(-53,124.1),(-45,119.4),(-34,116.5),(-24,115.5)]
TOP,FOOT = 114.5,151.5


def stair_u(site,i,v):
    (x,y),(u,w) = site.way(263823743+i)
    return x+(u-x)*(v-y)/(w-y)


def margins(site,v):
    a,b = [stair_u(site,i,v) for i in (1,0)]
    return a-(b-a)/2,(a+b)/2,b+(b-a)/2


def passage(site,v):
    """Three equal-width jambs, symmetric about an offset centre pier.

    Leave the full centre strip of w263823744 in the second opening,
    including the plinth projection and the skew across the pier depth.
    """
    left = margins(site,v)[0]+.02
    pier = stair_u(site,1,v)-.84
    return left,pier,2*pier-left


def flights(site,v):
    left,_,right = margins(site,v)
    return left,passage(site,v)[2],right


def lock_v(site,u):
    # A narrow dogleg in the centreline lies on the lock apron. Keep its
    # entire width on the dry side and leave space at the foot of the sheds.
    return max(57.29,at(site.lock,u))


def west(site):
    # The western service aisle terminates on the high yard. Return the end
    # in two grass batters to the processed ground beyond that blind end.
    def section(u):
        t = (u+300)/24
        v = 116+6.8*t
        return [(u,53,19.4),(u,54.65,19.4+.81*t),
                (u,66,site.ground(u,66)*(1-t)+WALK*t),
                (u,v,site.ground(u,v)*(1-t)+WALK*t)]
    start = site.drive[0][0]
    for a,b in pairwise(map(section,[-300,-294,-285,start,-276])):
        site.shell.band(a[:2],b[:2],"Cast")
        site.shell.band(a[1:3],b[1:3],"Swale")
        site.shell.band(a[2:],b[2:],"Lawns")
        if b[0][0]<=start:
            def tail(row):
                u,v,z = row[-1]
                if u==start:
                    return [row[-1],site.sections[0][1]]
                w = 146+(u+300)*.54
                return [row[-1],(u,w,site.ground(u,w)-.13)]
            site.shell.band(tail(a),tail(b),"Swale")
    site.shell.add([(-276,53),(9,53),(9,54.65),(-276,54.65)],
                   "Apron",lambda u,v:19.4+.81*(v-53)/1.65)


def east(site):
    # A separate road crown descends from the high yard. Beyond the apron
    # the shoulders roll into existing ground before the small outbuilding.
    road = site.lock
    def centre(u):
        return at([(9,ROAD),(29,19.6),(44,18.5),(87,13.35),
                   (118,10.75),(170,site.ground(170,lock_v(site,170))+TIE)],u) if u<170 else (
                       site.ground(u,lock_v(site,u))+TIE)
    def section(u):
        v = lock_v(site,u)
        z = centre(u)
        outer = at([(9,109.5),(19,103),(30,86),(38,75),(70,74.4),
                    (108,76.5),(132,80.5),(156,85.6),(170,87.1)],u) if u<170 else v+3.7
        inner = at([(9,53),(108,53),(122,53),(129,67),
                    (143,71),(157,77),(170,lock_v(site,170)-3.7)],u) if u<170 else v-3.7
        assert inner<v-2.55 and outer>v+2.55,(u,inner,v,outer)
        edge = site.ground(u,outer)-.15 if u>=30 else WALK+(u-9)/21*(site.ground(30,86)-.15-WALK)
        h = at(RAMP,u) if u<=122 else site.ground(u,inner)-.12
        bank = (min(54.65+(u-9)*.18,v-3.0) if u<108 else (inner+v-2.55)/2)
        return [(u,inner,h),(u,bank,WALK if u==9 else (h+z)*.5),
                (u,v-2.55,z),(u,v+2.55,z),(u,outer,edge)]
    stations = [9,19,29,30,34,38,44,70,77,87,108,118,122,129,132,143,156,157,170]
    xs = sample(stations+[u for u,_ in road if u>9],9)
    site.outbound = list(map(section,xs))
    for a,b in pairwise(site.outbound):
        for i,mat in enumerate(["Cast","Swale","Apron","Lawns"]):
            site.shell.band(a[i:i+2],b[i:i+2],mat,"Undercut")


def hillside(site):
    drive = site.drive
    start,y = drive[0]
    base = site.ground(start,y)+TIE
    # Keep the 5 m pedestrian reservation where the two mapped lines pinch.
    # The pitch eases out at the top. Cross sections include a gutter lip.
    def profile(u):
        v = at(drive,u)
        width = 2.72 if u>-245 else 2.91
        toe = at(site.toe,u) if u>=site.toe[0][0] else at(
            [(start,y+3.56),site.toe[0]],u)
        v = min(v,toe-width-.64)
        z = at([(start,base),(-270,base+.44),(-242,base+2.78),
                (-156,base+10.13),(-103,19.72),(-92,ROAD),(-67,ROAD)],u)
        ridge = at(CREST,u)
        top = WALK
        if u< -276:
            t = (u+300)/24
            ridge = 116+6.8*t
            top = site.ground(u,ridge)*(1-t)+WALK*t
        foot = site.ground(u,toe)+.60
        if u < -270:
            foot = min(foot,z)
        assert ridge<v-width-.3 and v+width+.25<toe,(u,ridge,v,toe)
        # Keep the surveyed line inside the drive and the original uphill
        # gutter at both stair feet. Taper the outer lane where the two
        # alignments converge, then ease the drive into the hillside.
        inside = v-width
        taper = at([(start,0),(-258,0),(-242,.32),(-225,.86),
                    (-206,.86),(-177,0),(-67,0)],u)
        cut = at([(start,0),(-220,0),(-204,1.06),(-188,1.68),
                  (-173,1.44),(-156,.49),(-145,0),(-67,0)],u)
        inside -= cut
        edge = v+width-taper-cut
        assert inside<at(drive,u)<edge and edge-inside>=4.57
        # A shallow rail seat has a short battered nose. Continue the turf
        # right up to its underside, even on the tightest cross sections.
        outside = edge+.19
        reveal = max(z-.25,min(z-.025,foot+.77*(toe-outside-.065)))
        return [(u,ridge,top),(u,inside-.24,z+.075),(u,inside,z),
                (u,edge,z),(u,outside,z+.07),(u,outside+.065,reveal),(u,toe,foot)]
    knots = [start,-276,-270,-242,-156,-103,-92,-67]
    knots += [u for u,v in drive+CREST+site.toe if start<u<-67 and
              min(abs(u-x) for x in knots)>.2]
    site.sections = [profile(x) for x in sample(knots,6.5)]
    for a,b in pairwise(site.sections):
        for i,mat in enumerate(["Lawns","Drain","Pavement","Board","Cast","Lawns"]):
            site.shell.band(a[i:i+2],b[i:i+2],mat)
    print("Service climb",round(base,3),"to",ROAD,"max centre adjustment",
          round(max(abs(at(drive,a[0][0])-(a[2][1]+a[3][1])/2) for a in site.sections),2))
    # Remaining outside slope. The toe tracks the offset, then curls into
    # the portal cheek. No fill projects into the cinema forecourt.
    shoulder = site.sections[-1][4][:2]
    a,_,b = margins(site,TOP)
    end = margins(site,FOOT)[0]
    # The stair landing alone extends over the sidewalk. Stop the lawn
    # on the offset even where it meets the sloping outside stringer.
    for _ in range(6):
        end = margins(site,at(site.toe,end))[0]
    ridge = [shoulder]+TERRACE+[(a,TOP)]
    site.front = ridge
    def lawn(u):
        t = (u+67)/(a+67)
        x = u+(end-a)*t
        v = at(site.toe,x)
        z = site.ground(x,v)+.60
        return [(u,at(ridge,u),ROAD if u==-67 else WALK),(x,v,z)]
    site.lawn = [lawn(x) for x in sample([p[0] for p in ridge],4)]
    for l,r in pairwise(site.lawn[:-1]):
        site.shell.band(l,r,"Lawns")
    l,r = site.lawn[-2:]
    shoulder = (margins(site,149.22)[0],149.22,9.39)
    site.shell.plane([l[0],r[0],shoulder],"Lawns","Cast")
    site.shell.plane([l[0],shoulder,l[1]],"Lawns","Cast")
    site.shell.plane([l[1],shoulder,r[1]],"Swale","Cast")
    site.wing = [(b,TOP),(b+.80,TOP),(-4.16,111.54),(9,109.5)]
    start = site.wing[0]
    end = (margins(site,FOOT)[2],FOOT)
    limit = at(site.toe,end[0])
    along = [start,(margins(site,limit)[2],limit)]
    site.wing_end = (along[-1][0]+.80,limit, WALK+(site.ground(*end)+.60-WALK)*(limit-TOP)/(FOOT-TOP))
    for i in range(8):
        a,b = mix(*along,i/8),mix(*along,(i+1)/8)
        def edge(p):
            u,v = p
            z = WALK+(site.ground(*end)+.60-WALK)*(v-TOP)/(FOOT-TOP)
            return [(*p,z),(u+.80,v,z)]
        l,r = edge(a),edge(b)
        site.shell.plane([l[0],l[1],r[1]],"Swale","Cast")
        site.shell.plane([l[0],r[1],r[0]],"Swale","Cast")


def crossing_edge(site,x,side):
    """Straight 2.63 m offsets on the two local segments of w85687419."""
    main = site.way(85687419)
    slope = at(main,x+1)-at(main,x)
    return at(main,x)+side*2.63*hypot(1,slope)


def curb_cuts(site,walk):
    # Recess the walk itself, including triangular wings. The crossing,
    # road centre and both curb throats share the same 20.10 m surface.
    for x in CROSSINGS:
        for side in (-1,1):
            def point(dx,t):
                u = x+dx
                return u,crossing_edge(site,u,side)+side*CUT_RUN*t
            a,b = point(-1.43,0),point(1.43,0)
            c,d = point(1.43,1),point(-1.43,1)
            cut = Polygon([a,b,c,d])
            assert (cut-walk).area<1e-7
            site.shell.add(cut,"Board",lambda u,v,s=side:
                ROAD+(WALK-ROAD)*s*(v-crossing_edge(site,u,s))/CUT_RUN)
            walk -= cut
            for lo,hi,dx in [(a,d,-1.83),(b,c,1.83)]:
                outer = point(dx,0)
                wing = Polygon([lo,hi,outer])
                assert (wing-walk).area<1e-7
                site.shell.plane([(*lo,ROAD),(*hi,WALK),(*outer,WALK)],"Board","Cast")
                walk -= wing
    return walk


def terrace(site):
    boundary = [(-276,54.65),(9,54.65)]+site.wing[::-1]+site.front[::-1]+CREST[::-1]
    yard = Polygon(boundary)
    assert yard.is_valid
    pads = union_all(list(site.pads.values()))
    assert yard.contains(pads)
    breaks = [u for u,v in site.lock if u<9 and v>57.29]
    for (a,b),(x,y) in pairwise(site.lock):
        if (b-57.29)*(y-57.29)<0:
            breaks.append(a+(x-a)*(57.29-b)/(y-b))
    lock = LineString([(u,lock_v(site,u)) for u in sorted(breaks+[9])])
    site.quay = lock
    lane = lock.buffer(2.55,cap_style="square",join_style="mitre")
    lot = Polygon(site.way(691498229))
    service = [LineString(site.way(k)).buffer(2.63,cap_style="round",join_style="round",quad_segs=3)
               for k in (85687419,85687483,691498230,691498231)]
    exitline = [(-72,at(site.drive,-72))]+[p for p in site.drive if p[0]>-67]
    service.append(LineString(exitline).buffer(2.72,quad_segs=4))
    # Round the upper mouth without cutting the side of the visitor entrance.
    safe = pads.buffer(.57,join_style="mitre")
    concrete = (lane|Polygon(site.way(1113415341))).intersection(yard)-safe
    asphalt = (union_all(service)|lot).intersection(yard)-safe-concrete
    # OSM parking and service alignments, plus small inferred turning aprons.
    islands = union_all([box(-124,65,-83,90),box(-269,108,-265,120),
                         box(-85,65,-79,86),box(-215,68,-202,73),
                         box(-43,111,-27,115),box(-64,111,-57,116)])
    walk = yard-asphalt-concrete
    turf = (walk&islands)-safe
    site.asphalt = asphalt
    site.shell.add(curb_cuts(site,walk-turf),"Board",WALK)
    site.shell.add(turf,"Crest",WALK)
    site.shell.add(concrete,"Apron",ROAD)
    site.shell.add(asphalt&lot,"Bay",ROAD)
    site.shell.add(asphalt-lot,"Pavement",ROAD)

RUN, PITCH = 3.66, 5.16
BOTTOM = TOP+6*PITCH+RUN


def stairs(site):
    m = margins(site,FOOT)
    points = sorted([*m,stair_u(site,0,FOOT),stair_u(site,1,FOOT)])
    h = [site.ground(x,FOOT)+.60 for x in points]
    base = site.base = sum(h)/len(h)
    rise = site.rise = (WALK-base)/70
    print("Lower sidewalk contacts",[(round(u,3),round(z,3)) for u,z in zip(points,h)],
          "riser",round(rise,4))
    for i in range(7):
        for j in range(10):
            v = TOP+i*PITCH+j*RUN/10
            w = v+RUN/10
            if j==9 and i<6:
                w = TOP+(i+1)*PITCH
            z = WALK-(10*i+j+1)*rise
            for k,mat in enumerate(["Tunnel","Basalt"]):
                lo,hi = flights(site,v)[k:k+2]
                l,r = flights(site,w)[k:k+2]
                site.shell.add([(lo,v),(hi,v),(r,w),(l,w)],mat,z,
                               "Inset" if k==0 else "Riser")
    bottom = sorted([*margins(site,BOTTOM),stair_u(site,0,BOTTOM),stair_u(site,1,BOTTOM)])
    # Preserve all five surveyed-plan contacts and their crossfall. Split
    # the landing at the new partition without moving either stair axis.
    divider = flights(site,FOOT)[1]
    h.insert(2,at(list(zip(points,h)),divider))
    points.insert(2,divider)
    bottom.insert(2,flights(site,BOTTOM)[1])
    for i in range(5):
        site.shell.band([(bottom[i],BOTTOM,base),(points[i],FOOT,h[i])],
                        [(bottom[i+1],BOTTOM,base),(points[i+1],FOOT,h[i+1])],
                        "Tunnel" if i<2 else "Basalt")


def verify(site):
    top = site.shell.surface
    cinema = Polygon(site.way(854961024))
    separation = min(p.distance(cinema) for p,_,_ in site.shell.faces)
    assert separation>1.5
    print("Cinema footprint clearance",round(separation,3))
    for k,p in site.pads.items():
        outline = p.exterior.segmentize(1)
        heights = [top(*q)[0] for q in outline.coords]
        assert max(abs(h-WALK) for h in heights)<.002,(k,min(heights),max(heights))
        print("Pad",k,len(heights),"edge samples",round(min(heights),3),round(max(heights),3))
    for i in (0,1):
        for j in range(70):
            v = TOP+(j//10)*PITCH+(j%10+.5)*RUN/10
            assert abs(top(stair_u(site,i,v),v)[0]-WALK+(j+1)*site.rise)<.002
        u = stair_u(site,i,FOOT)
        assert abs(top(u,FOOT)[0]-site.ground(u,FOOT)-.60)<.002
        for v in [111.2,111.6,112,113,114,114.49]:
            assert abs(top(stair_u(site,i,v),v)[0]-WALK)<.002
    for u in range(-300,123):
        assert abs(top(u,53)[0]-at(RAMP,u))<.002
    for row in (site.sections[0], site.outbound[-1]):
        u,v,z = mix(row[2],row[3],.5)
        assert abs(site.ground(u,v)+TIE-z)<.001,(u,v,z)
    for a in site.sections+site.lawn:
        u,v,z = a[-1]
        if u> -270:
            assert abs(z-site.ground(u,v)-.60)<.001
    for k in [85687419,85687483,691498230,691498231]:
        for q in LineString(site.way(k)).segmentize(1).coords:
            z,m = top(*q)
            assert abs(z-ROAD)<.002,(k,q,z,m)
    for a in site.sections:
        u,v,z = mix(a[2],a[3],.5)
        assert abs(top(u+.0001,v)[0]-z)<.005
        assert a[4][2]-a[5][2]<=.321
    for x in CROSSINGS:
        for side in (-1,1):
            for dx in (-1.42,-.7,0,.7,1.42):
                u = x+dx
                edge = crossing_edge(site,u,side)
                for t in (-.01,0,.01,.5,1,1.01):
                    height = top(u,edge+side*t*CUT_RUN)[0]
                    expected = ROAD+(WALK-ROAD)*min(1,max(0,t))
                    assert abs(height-expected)<.002,(u,side,t,height)
    print("Flush upper crossings",CROSSINGS,"run",CUT_RUN,
          "max exposed coping",round(max(r[4][2]-r[5][2] for r in site.sections),3))
    for u,v in site.quay.segmentize(.5).coords:
        for d in [-2.38,0,2.38]:
            z,m = top(u,v+d)
            assert m=="Apron" and abs(z-ROAD)<.002,(u,v,d,z,m)
    for a in site.outbound:
        u,v,z = mix(a[2],a[3],.5)
        assert abs(top(u-.0001,v)[0]-z)<.005
    print("Contacts checked, apron, spine, drive, aisles, porch, treads and toes")


def flight(site,v):
    """Pitch of a stringer, including the level rests."""
    t = min(7,max(0,(v-TOP)/PITCH))
    i = int(t)
    return WALK - 10*site.rise*(i+min(1,(t-i)*PITCH/RUN))


def arch(part, trim, x, y, radius, spring, rise, soffit):
    """Through intrados, recessed inner lip and archivolt."""
    front, back = y+.28,y-.28
    def curve(t,v,r=0):
        return (x-(radius+r)*cos(t),v,spring+(rise+r)*sin(t))
    for a,b in pairwise([pi*i/12 for i in range(13)]):
        p,q = curve(a,front),curve(b,front)
        s,r = curve(a,back),curve(b,back)
        part.face("Lemon",q,p,(*p[:2],soffit),(*q[:2],soffit))
        part.face("Liner",s,r,(*r[:2],soffit),(*s[:2],soffit))
        part.face("Soffit",p,q,r,s)
        for l,h,mat,d in [(0,.042,"Liner",.015),(.042,.127,"Sun",.056)]:
            trim.face(mat,curve(b,front+d,l),curve(a,front+d,l),
                      curve(a,front+d,h),curve(b,front+d,h))
            trim.face("Liner",curve(a,front,l),curve(a,front+d,l),
                      curve(b,front+d,l),curve(b,front,l))
            trim.face("Lemon",curve(a,front,h),curve(b,front,h),
                      curve(b,front+d,h),curve(a,front+d,h))


def portal(site):
    frame = site.part(6,"w263823744 | cream double arch and open entrance")
    trim = site.part(6,"Near Passage | stepped arch mouldings")
    cap = site.part(6,"Mid Passage | stone copings and shadow lines")
    for y,z in [(150.98,site.base),(114.65,WALK)]:
        l,m,r = flights(site,y)
        spring,soffit = z+2.24,z+3.68
        axes = [*passage(site,y),m+(r-m)*.485,r-.13]
        for i,axis in enumerate(axes):
            w = .32 if i<3 else .29
            post(frame,"Lemon",(axis,y),z-.48,soffit,w,.56)
            post(cap,"Liner",(axis,y),z-.22,z+.19,w+.047,.616,"Sun")
            post(trim,"Sun",(axis,y),soffit-.17,soffit-.09,w+.052,.607)
            if i<2:
                a,b = axis+w/2,axes[i+1]-w/2
                arch(frame,trim,(a+b)/2,y,(b-a)/2,spring,1.22,soffit)
            if i>=2:
                post(trim,"Liner",(axis,y+.296),z+.24,soffit-.23,.059,.036)
        frame.box("Lemon",l-.14,r+.06,y-.32,y+.32,soffit,soffit+.41,"Sun")
        cap.box("Liner",l-.16,r+.09,y-.36,y+.36,soffit+.31,soffit+.345)
        cap.box("Sun",l-.18,r+.11,y-.381,y+.381,soffit+.382,soffit+.48)
        # Light cans and a dark, recessed soffit over the open stair.
        for a,b in pairwise(axes[2:]):
            cap.box("Soffit",a+.21,b-.22,y-.24,y+.24,soffit-.036,soffit-.006)
            post(trim,"Beacon",((a+b)/2,y),soffit-.056,soffit-.024,.48,.21)


def canopy(site):
    roof = site.part(6,"w263823744 | three stepped glazed runs")
    walls = site.part(6,"Passage | sloping cream walls and side arch")
    bars = site.part(6,"Mid Passage | transoms, jambs and opaque spandrels")
    fine = site.part(6,"Near Passage | mullion caps, rafters and drip rails")
    # Estimated changes of pitch, with a glazed return at each change.
    # The roof spine and the internal divider spring from the same pier.
    runs = [(114.65,125.57,0,-.26,4),(125.57,138.4,.19,-.24,5),
            (138.4,150.98,.19,0,5)]
    for first,last,up,down,n in runs:
        def point(t,y,d=0):
            l,_,r = passage(site,y)
            z = WALK+(site.base-WALK)*(y-114.65)/(150.98-114.65)
            return l+(r-l)*t,y,z+4.18+up+(down-up)*(y-first)/(last-first)+d

        for t in (0,1):
            # Continuous side faces and deep intrados. The single side
            # opening visible from the open flight lands on a level rest.
            def side(y,h,z):
                x = point(t,y)[0]
                return x+h,y,z
            def panel(a,b,ha,hb,lining=False):
                za,zb = point(t,a,-.24)[2],point(t,b,-.24)[2]
                for h in (-.135,.135):
                    face = [side(a,h,ha),side(b,h,hb),side(b,h,zb),side(a,h,za)]
                    outside = (h>0)==bool(t)
                    walls.face("Lemon" if outside else "Liner",
                               *(face if h>0 else face[::-1]))
                if lining:
                    walls.face("Soffit",side(a,-.135,ha),side(b,-.135,hb),
                               side(b,.135,hb),side(a,.135,ha))
            def foot(y):
                return point(t,y,-5.7)[2]
            if t==1 and first<129<last:
                mid = TOP+2*PITCH+RUN+.75
                a,b = mid-.70,mid+.70
                z = flight(site,mid)
                panel(first,a,foot(first),foot(a))
                panel(b,last,foot(b),foot(last))
                for y,s in [(a,1),(b,-1)]:
                    walls.face("Soffit",side(y,s*.135,z-.1),side(y,-s*.135,z-.1),
                               side(y,-s*.135,z+2.1),side(y,s*.135,z+2.1))
                def arch_point(i):
                    return mid-.7*cos(i*pi/8),z+2.1+.7*sin(i*pi/8)
                for (u,h),(v,k) in pairwise(map(arch_point,range(9))):
                    panel(u,v,h,k,True)
            else:
                panel(first,last,foot(first),foot(last))
            beam(roof,"Lemon",point(t,first,.15),point(t,last,.15),.36,.54,"Sun")
            beam(bars,"Soffit",point(t,first,-.38),point(t,last,-.38),.31,.085)
            beam(fine,"Zinc",point(t,first,.178),point(t,last,.178),.14,.036)
            # Projecting lamp hoods on the open-stair side.
            if t==1:
                for y in (first+1.4,last-1.5):
                    x,_,z = point(t,y,-.75)
                    post(fine,"Liner",(x+.15,y),z-.33,z,.08,.24)
                    post(bars,"Coal",(x+.27,y),z-.18,z-.02,.28,.32)
                    post(fine,"Beacon",(x+.29,y),z-.21,z-.17,.19,.23)

        beam(roof,"Lemon",point(.5,first,.13),point(.5,last,.13),.205,.39,"Sun")
        for t in (1/6,2/6,3/4):
            beam(bars,"Coal",point(t,first,.067),point(t,last,.067),.068,.211)
            beam(fine,"Satin",point(t,first,.088),point(t,last,.088),.043,.029)
        ys = [first+(last-first)*i/n for i in range(n+1)]
        for j,(a,b) in enumerate(pairwise(ys)):
            for k,(t,h) in enumerate([(.02,.5),(.5,.98)]):
                skin = [point(t,a),point(h,a),point(h,b),point(t,b)]
                roof.face(["Sky","Overcast","Tint"][(j+k)%3],*skin)
                roof.face("Smoke",*((x,y,z-.062) for x,y,z in skin[::-1]))
        if first>115:
            # Close the vertical joint between successive glazed runs.
            beam(roof,"Liner",point(0,first,.055),point(1,first,.055),.14,.65,"Sun")
            beam(bars,"Smoke",point(.03,first+.074,-.095),
                 point(.97,first+.074,-.095),.035,.255)
        for y in ys:
            beam(bars,"Lemon",point(0,y,.121),point(1,y,.121),.185,.39,"Sun")
            beam(fine,"Soffit",point(0,y,-.246),point(1,y,-.246),.132,.098)
            beam(fine,"Satin",point(.02,y,.142),point(.98,y,.142),.08,.028)
            for t in [.09,.91]:
                x,v,z = point(t,y,-.30)
                post(fine,"Coal",(x,v),z-.13,z,.28,.25)
                post(fine,"Beacon",(x,v),z-.15,z-.12,.19,.16)


def passage_rails(site,channels,edges):
    """One pitch across the rests, eased to level at the two portals."""
    # Centre the incline over each tread group, allowing for the first
    # riser at its uphill edge. The buried skirt spans the varying gap
    # to the actual steps. Neither the treads nor their nosings move.
    rest = (PITCH-RUN)/2
    high = TOP-rest-RUN/20
    low = high+7*PITCH
    slope = 10*site.rise/PITCH
    ease = .45
    def transition(v,z,d):
        # Quadratic tangent to both the horizontal return and the incline.
        yield v-d*(ease+.22),z
        for j in range(5):
            t = j/4
            yield v+d*ease*(2*t-1),z-d*slope*ease*t*t
    upper = list(transition(high,WALK,1))
    lower = list(transition(low,site.base,-1))[::-1]
    # Leave the side arch open for the entire width of the third rest.
    a,b = TOP+2*PITCH+RUN,TOP+3*PITCH
    def cut(v):
        return v,WALK-(v-high)*slope
    for k,offset in enumerate((.57,0,-.57)):
        width = .29 if k==1 else .88
        paths = [upper+lower] if k!=2 else [upper+[cut(a-.07)],[cut(b+.07)]+lower]
        for path in paths:
            def point(p,h,dx=0):
                v,z = p
                return passage(site,v)[k]+offset+dx,v,z+h
            for p,q in pairwise(path):
                assert p[0]<q[0] and p[1]>=q[1]
                beam(channels,"Inset",point(p,.39),point(q,.39),width,.79,"Zinc",False)
                beam(channels,"Satin",point(p,.92),point(q,.92),width-.073,.58,"Smoke",False)
                for s in ((1,),(-1,1),(-1,))[k]:
                    grip = s*(width*.5-.09)
                    shoe = s*width*.5
                    beam(edges,"Coal",point(p,1.017,grip),point(q,1.017,grip),.106,.12,"Inset",False)
                    beam(edges,"Zinc",point(p,.37,shoe),point(q,.37,shoe),.035,.06,ends=False)
            for end in (path[0],path[-1]):
                x,y,z = point(end,0)
                post(channels,"Coal",(x,y),z-.40,z+1.025,width+.04,.12,"Satin")


def stair_detail(site):
    cheeks = site.part(5,"Mirador | open stair cheek wall")
    channels = site.part(5,"Mid Passage | recessed stair channels and divider")
    edges = site.part(5,"Near Passage | folded shoes and dark handrails")
    rails = site.part(5,"Mid Mirador | satin rails and cane guides")
    supports = site.part(5,"Near Mirador | sockets, uprights and returns")
    joints = site.part(5,"Near Mirador | basalt joints and nosing inlays")
    lines = site.part(5,"Mid Mirador | landing bands and parapet caps")
    passage_rails(site,channels,edges)
    for i in range(7):
        start = TOP+i*PITCH
        end = start+RUN
        for j in range(10):
            v = start+(j+.5)*RUN/10
            z = flight(site,v)-site.rise/2
            l,m,r = flights(site,v)
            _,pier,_ = passage(site,v)
            for a,b in [(l,pier),(pier,m),(m,r)]:
                if a==m and j==0:
                    # Yellow leading edge on the vertical face of each flight.
                    y = v-RUN/20+.009
                    lines.face("Maize",(b-.13,y,z+.03),(a+.13,y,z+.03),
                               (a+.13,y,z+.158),(b-.13,y,z+.158))
                y = v+RUN/20-.042
                if a!=m:
                    # Exposed nosings sit between the raised inner skirts.
                    strip(edges,"Amber" if j in (0,9) else "Zinc",
                          (a+.14,y,z+.01),(b-.14,y,z+.01),.046)
                    continue
                strip(joints,"Maize" if j==9 else "Riser",(a+.14,y,z+.008),
                      (b-.14,y,z+.008),.066 if j==9 else .027)
                for t in [.25,.5,.75]:
                    u = a+(b-a)*t+.18*(j%2)
                    strip(joints,"Joint",(u,v-.167,z+.005),(u,v+.167,z+.005),.012)
        if i<6:
            l,m,r = margins(site,end)
            for j in range(1,4):
                v = end+.375*j
                strip(joints,"Joint",(l+.14,v,flight(site,v)+.009),
                      (r-.17,v,flight(site,v)+.009),.014)
        segments = [(start,end)]
        if i<6:
            segments.append((end,start+PITCH))
        for a,b in segments:
            def lip(v,h):
                return margins(site,v)[2],v,flight(site,v)+h
            beam(cheeks,"Lemon",lip(a,.54),lip(b,.54),.29,1,"Sun",False)
            beam(lines,"Liner",lip(a,.568),lip(b,.568),.31,.105,"Sun",False)
            opening = i==2 and a==end
            for t in (.047,.26,.485,.743,.953):
                if opening and t==.047:
                    continue
                def rail(v,h):
                    _,m,r = flights(site,v)
                    return m+(r-m)*t,v,flight(site,v)+h
                for railpart,h,w in [(rails,1.01,.065),(supports,.58,.04)]:
                    beam(railpart,"Satin",rail(a,h),rail(b,h),w,w,"Rail",False)
                count = 3 if a==start else 1
                last_post = i==2 and t==.047
                for j in range(count+last_post):
                    v = a+(b-a)*j/count
                    x,y,z = rail(v,0)
                    post(rails if j==0 else supports,"Satin",(x,y),z-.22,z+.99,.057)
                    post(supports,"Coal",(x,y),z-.19,z+.038,.106)
                    post(supports,"Rail",(x,y),z+.90,z+.936,.083)
    for y,s in [(TOP,-1),(BOTTOM,1)]:
        l,m,r = flights(site,y)
        z = flight(site,y)
        for t in (.047,.26,.485,.743,.953):
            x = m+(r-m)*t
            beam(supports,"Satin",(x,y,z+1.01),(x,y+s*.47,z+1.01),.065,.065,"Rail")
            post(supports,"Satin",(x,y+s*.44),z-.12,z+.974,.064)
            post(supports,"Coal",(x,y+s*.44),z-.08,z+.023,.136)


def bank_landing(site,x,v):
    """Estimated intermediate rest beside the pale cylinder in the road views."""
    pad = site.part(4,"Mid Bank 1 | intermediate landing and horizontal tank")
    rear = v-.52
    z = max(site.shell.surface(x+d,rear)[0] for d in (-.91,0,.91))+.032
    # The level return continues into the top tread. The wider side of
    # the bench projects out of the turf without changing the bank grade.
    pad.prism("Undercut",[(x-4.25,rear),(x+1.02,rear),(x+1.02,v),
                          (x-.91,v),(x-.91,rear+1.75),(x-4.25,rear+1.75)],
              z-1.18,z,"Cast")
    def rim(u):
        return [(u,rear+.97+.55*cos(i*tau/12),z+.55+.55*sin(i*tau/12))
                for i in range(12)]
    left,right = rim(x-3.93),rim(x-1.47)
    pad.face("Rail",*left[::-1])
    pad.face("Rail",*right)
    for i in range(12):
        pad.face("Rail",left[i-1],left[i],right[i],right[i-1])
    return z


def service_stair(site,x,num):
    # Bright edging and white pipe guards on the uphill side of the drive.
    # Step count follows the estimated local rise, not a tagged measurement.
    steps = site.part(4,f"Mid Bank {num} | yellow service stair")
    posts = site.part(4,f"Near Bank {num} | painted rails and posts")
    beams = site.part(4,f"Bank {num} | yellow stringers")
    v0 = at(CREST,x)
    q = site.sections
    v1 = at([p[1][:2] for p in q],x)
    z0 = WALK
    z1 = site.shell.surface(x,v1+.002)[0]
    n = ceil((z0-z1)/.175)
    if num==1:
        # miralock-1 and miraparking-2 show the right flight stopping
        # partway up. Trim from above to retain the gutter and tread pitch.
        skip = round(.36*n)
        v0 += (v1-v0)*skip/n
        n -= skip
        z0 = bank_landing(site,x,v0)
        assert z1<z0<WALK
    def pos(v):
        return z0+(z1-z0)*(v-v0)/(v1-v0)
    offsets = []
    for i in range(n):
        a,b = [v0+(v1-v0)*j/n for j in [i,i+1]]
        ground = [site.shell.surface(x+d,a)[0] for d in [-.91,0,.91]]
        z = max(ground)+.032
        if num==1:
            z = max(z,pos(a))
            if i==0:
                assert abs(z-z0)<.001
        offsets.extend(z-h for h in ground)
        steps.face("Ochre",(x-.91,a,z),(x+.91,a,z),(x+.91,b,z),(x-.91,b,z))
        steps.face("Amber",(x+.91,b,z-.65),(x-.91,b,z-.65),(x-.91,b,z),(x+.91,b,z))
        strip(posts,"Maize",(x-.89,b-.034,z+.008),(x+.89,b-.034,z+.008),.052)
    assert 0 < min(offsets) <= max(offsets) < .45
    print("Service stair",num,n,"treads, slope offsets",round(min(offsets),3),round(max(offsets),3))
    for u in (x-.91,x+.91):
        beam(beams,"Amber",(u,v0,z0+.24),(u,v1,z1+.24),.205,.86,"Maize")
        for h,w,p in [(1.15,.069,steps),(.66,.045,posts)]:
            beam(p,"Rail",(u,v0,z0+h),(u,v1,z1+h),w,w)
        for v in sample([v0+.09,v1-.09],1.9):
            post(steps,"Rail",(u,v),pos(v)+.21,pos(v)+1.12,.059)
            post(posts,"Satin",(u,v),pos(v)+.22,pos(v)+.34,.105)


def guard(mid,near,path,metal="Coal",height=1.03,spacing=3):
    for a,b in pairwise(path):
        for h,w in [(height,.093),(height*.52,.067)]:
            beam(mid,metal,(*a[:2],a[2]+h),(*b[:2],b[2]+h),w,w,ends=False)
        n = ceil(dist(a,b)/spacing)
        for j in range(n):
            x,y,z = mix(a,b,j/n)
            post(mid,metal,(x,y),z-.12,z+height-.018,.097)
            post(near,"Zinc",(x,y),z-.038,z+.086,.188)
    x,y,z = path[-1]
    post(mid,metal,(x,y),z-.12,z+height-.018,.097)


def walk_infill(site):
    """Bridge the narrow sliver between the true offset toe and Miracalle.

    Its back of walk follows the greater of a 5 m transverse offset and
    the 3.10 m exclusion around w839514983. Match that cut and crossfall
    with a paving strip, leaving the watertight bank footprint unchanged.
    """
    paving = site.part(4,"Bank foot | sidewalk returns at the ramp and lawn")
    exclusion = LineString(site.drive).offset_curve(3.10,quad_segs=3,join_style="round")
    back = LineString([(u,v-5) for u,v in site.lower])
    joins = [p.x for p in get_parts(back.intersection(exclusion))]
    # Stop at the next vertex after the last crossing of the two offsets.
    limit = max(joins)
    coords = list(exclusion.coords)
    cut = coords[:next(i for i,p in enumerate(coords) if p[0]>limit)+1]
    for rows,start,end in [(site.sections,-266.7,limit),
                           (site.lawn,-67,site.lawn[-1][-1][0])]:
        toe = [row[-1][:2] for row in rows]
        levels = [(row[-1][0],row[-1][2]) for row in rows]
        knots = [start,end]+[u for u,_ in toe+site.lower+cut if start<u<end]
        knots.extend(x for x in joins if start<x<end)
        def section(u):
            v = at(toe,u)
            centre = at(site.lower,u)
            w = max(centre-5,at(cut,u)) if u<=limit else centre-5
            # Miracalle reaches its full +0.60 m at 3.45 m from the road.
            assert 0<w-v<1.3 and centre-w>3.45,(u,v,w,centre)
            z = site.ground(u,w)+.60
            return (u,v,at(levels,u)),(u,w,z)
        # Follow terrain breaks at the walk edge. Avoid subdividing the
        # long planar stretches where the two surfaces already agree.
        def fit(a,b):
            delta,x = max((abs(z-section(u)[1][2]),u) for u,v,z in
                          (mix(a[1],b[1],j/12) for j in range(1,12)))
            if delta<.0007:
                yield a,b
            else:
                mid = section(x)
                yield from fit(a,mid)
                yield from fit(mid,b)
        for p,q in pairwise(map(section,sorted(set(knots)))):
            for (a,b),(c,d) in fit(p,q):
                paving.face("Cast",a,c,d)
                paving.face("Cast",a,d,b)


def slope_detail(site):
    walk_infill(site)
    a = site.part(4,"Mid w839514983 | shoulders, curb and hillside railings")
    b = site.part(4,"Near Rise | drain folds, plates and curb reveals")
    # Centre the cap and its rail feet on the 190 mm seat, from the
    # lower flare to the upper turn. Keep the turf free of freestanding posts.
    def seat(row):
        u,v,z = row[4]
        return u,v-.095,z
    path = [(*seat(row)[:2],row[4][2]+.033) for row in site.sections if row[0][0]>-264]
    for i,(l,r) in enumerate(pairwise(site.sections)):
        for s in [.043,.5,.957]:
            def marking(row):
                u,v,z = mix(row[2],row[3],s)
                return u,v,z+.019
            strip(a,"Maize" if s==.5 else "Stripe",marking(l),marking(r),.106)
        for side in [1,4]:
            def lip(row,h):
                u,v,z = seat(row) if side==4 else row[side]
                return u,v,z+h
            beam(a,"Maize" if side==4 else "Cast",lip(l,.058),lip(r,.058),
                 .20 if side==4 else .128,.18,ends=False)
            if side==1:
                strip(b,"Inset",lip(l,-.018),lip(r,-.018),.24)
        if i%3==0:
            u,v,z = mix(l[1],l[2],.66)
            post(b,"Drain",(u,v+.25),z-.10,z+.045,.68,.46)
            for j in range(7):
                post(b,"Zinc",(u-.287+j*.095,v+.25),z+.029,z+.057,.032,.413)
    guard(a,b,path,"Rail",.96)
    # Join the existing posts above the short flight. Only the full-height
    # flight breaks the crest guard.
    anchors = sorted([u for u,v in CREST]+[-249.1,-246.9])
    for x,y in [(-272,-224.1),(-221.9,-68)]:
        seq = [x]+[u for u in anchors if x<u<y]+[y]
        guard(a,b,[(u,at(CREST,u)-.33,WALK) for u in seq])
    guard(a,b,[(x,y-.33,WALK) for x,y in site.front[1:-1]])
    guard(a,b,[(-3.98,111.28,WALK),(8.64,109.19,WALK)])
    # Concrete V-drains follow the two pitches. Do not bridge the asphalt.
    for u in [-268,-255,-237,-213,-195,-158,-130,-94]:
        v0 = at(CREST,u)
        v1 = at([s[1][:2] for s in site.sections],u)
        pts = [(u,y,site.shell.surface(u,y)[0]) for y in sample([v0+.07,v1-.10],2)]
        for p,q in pairwise(pts):
            strip(a,"Drain",(*p[:2],p[2]+.057),(*q[:2],q[2]+.057),.456)
            for s in [-.227,.227]:
                beam(b,"Undercut",(u+s,p[1],p[2]+.106),(u+s,q[1],q[2]+.106),
                     .094,.211,"Cast",False)
        post(b,"Undercut",(u,v0+.24),WALK-.45,WALK+.13,.80,.52,"Cast")
    for i,u in enumerate([-248,-223],1):
        service_stair(site,u,i)


def quay_detail(site):
    mid = site.part(2,"Mid w839514982 | pavement bays and edges")
    trim = site.part(2,"Near w839514982 | bedding, expansion joints and scuppers")
    line = [(u,v,ROAD) for u,v in site.quay.coords]
    line.extend(mix(s[2],s[3],.5) for s in site.outbound[1:])
    for p,q in pairwise(line):
        for s in [-1,1]:
            def point(p,dy,h):
                return p[0],p[1]+s*dy,p[2]+h
            strip(mid,"Stripe",point(p,2.24,.021),point(q,2.24,.021),.095)
            strip(trim,"Cast",point(p,2.38,.017),point(q,2.38,.017),.105)
        strip(trim,"Cast",point(p,0,.012),point(q,0,.012),.03)
        n = ceil(dist(p,q)/5.2)
        for i in range(n):
            u,v,z = mix(p,q,i/n)
            strip(mid,"Undercut",(u,v-2.39,z+.018),(u,v+2.39,z+.018),.037)
            if i%4==0 and u<8:
                post(trim,"Drain",(u,v+1.98),z-.05,z+.027,.45,.38)
                for j in range(5):
                    post(trim,"Zinc",(u-.18+j*.09,v+1.98),z+.024,z+.037,.036,.35)
    # Cast coping, vertical ribs and a shadow line facing the cinema.
    for p,q in pairwise(site.wing[1:]):
        beam(mid,"Cast",(*p,WALK+.18),(*q,WALK+.18),.24,.41,"Board")
        n = ceil(dist(p,q)/2.7)
        for j in range(n):
            x,y = mix(p,q,j/n)
            post(trim,"Cast",(x,y),site.ground(x,y)-.18,WALK,.26,.33)
    p = site.wing[1]
    q,low = site.wing_end[:2],site.wing_end[2]
    beam(mid,"Liner",(*p,WALK+.33),(*q,low+.33),.23,.49,"Lemon")
    for i in range(10):
        x,y,z = mix((*p,WALK),(*q,low),i/10)
        post(trim,"Cast",(x,y),site.ground(x,y)-.19,z,.36,.24)


def parking(site):
    lines = site.part(3,"Mid w691498229 | stalls and pedestrian crossing")
    stops = site.part(3,"Near Upper yard | kerbs, wheel stops and bollards")
    marks = site.part(3,"Near Upper yard | reflective tabs and island courses")
    loop = site.way(691498230)
    main = site.way(85687419)
    # Keep bay dividers outside all four circulation envelopes.
    aisles = union_all([LineString(site.way(k)).buffer(2.88) for k in
                        [85687419,85687483,691498230,691498231]])
    usable = (Polygon(site.way(691498229))&site.asphalt).buffer(-.25)-aisles
    total = 0
    for line,start,end,side in [(loop[9:13],-203,-133,1),
                                 (main[:5],-205,-127,-1),(main[:5],-206,-93,1),
                                 (loop[1:5][::-1],-202,-94,-1),
                                 (loop[1:5][::-1],-202,-82,1)]:
        prev = None
        for i in range(int((end-start)/2.58)+1):
            x = start+i*2.58
            y = at(line,x)
            depth = 7.40
            if (line==main[:5] and side==1) or (line==loop[1:5][::-1] and side==-1):
                gap = at(loop[1:5][::-1],x)-at(main,x)
                if gap<13.55 and side==-1:
                    prev = None
                    continue
                if gap>=13.55:
                    depth = min(depth,gap/2-.11)
            a,b = (x,y+side*3.04),(x,y+side*depth)
            if not usable.contains(LineString([a,b])):
                prev = None
                continue
            strip(lines,"Stripe",(*a,ROAD+.017),(*b,ROAD+.017),.082)
            if prev:
                strip(lines,"Stripe",(*prev,ROAD+.015),(*b,ROAD+.015),.076)
                total += 1
                u,v = mix(prev,b,.5)
                v -= side*.63
                post(stops,"Cast",(u,v),ROAD-.04,ROAD+.155,1.61,.194,"Board")
                for d in [-.56,.56]:
                    post(marks,"Maize",(u+d,v),ROAD+.117,ROAD+.168,.237,.211)
            prev = b
    print("Illustrative marked bays",total)
    # Small motorcycle bays adjacent to the parking node.
    for i in range(8):
        x = -80+i*1.19
        a = (x,114.95)
        b = (x+.42,117.71)
        if usable.contains(LineString([a,b])):
            strip(lines,"Maize",(*a,ROAD+.018),(*b,ROAD+.018),.069)
    for i in range(7):
        x = -164.07+2.64*i
        strip(lines,"Stripe",(x,56.32,ROAD+.018),(x,61.56,ROAD+.018),.083)
    for x in CROSSINGS:
        for j in range(7):
            lines.face("Stripe",*((u,at(main,u)+(j-3)*.697+d,ROAD+.009)
                       for u,d in [(x-1.43,-.169),(x+1.43,-.169),
                                   (x+1.43,.169),(x-1.43,.169)]))
    for i in range(8):
        x = -63+i*1.46
        y = at(main,x)-3.17
        if abs(x+58.5)<1.81 or site.shell.surface(x,y)[0]<WALK-.001:
            continue
        pole(stops,"Coal",(x,y),WALK-.08,WALK+.78,.091,.072)
        pole(marks,"Maize",(x,y),WALK+.60,WALK+.695,.081,.081)
    for a,b in [((-212,121.6),(-90,117.7)),((-274,97.8),(-223,97.8)),
                ((-207,77.8),(-142,80)),((-50,109.98),(-24,108.1))]:
        n = ceil(dist(a,b)/2)
        for i in range(n):
            u,v = mix(a,b,i/n)
            if site.shell.surface(u,v)[0]<WALK-.002:
                continue
            strip(marks,"Cast",(u,v,WALK+.009),(u,v+.81,WALK+.009),.019)


def detail(site):
    portal(site)
    canopy(site)
    stair_detail(site)
    slope_detail(site)
    quay_detail(site)
    parking(site)
    upper_edges(site)
    lighting(site)
    planting(site)


def lighting(site):
    poles = site.part(7,"Upper yard | paired flood standards")
    heads = site.part(7,"Mid Upper yard | folded shades and footings")
    fix = site.part(7,"Near Upper yard | collars, control boxes and lenses")
    for i,(x,y,h) in enumerate([(-260,99.8,6.5),(-207,122.9,9.8),
                              (-163,121.6,9.8),(-118,120.1,9.8),
                              (-79,118.5,7.8),(-207,72.1,7.6),
                              (-134,75.8,8.6),(-98,91.5,7.1),
                              (-50,119,5.8),(-28.1,114.2,5.8),
                              (-266,65,6.2),(-92,62.7,6.2)]):
        z,m = site.shell.surface(x,y)
        assert m not in ("Bay","Pavement") and all(
            pad.distance(Point(x,y))>.75 for pad in site.pads.values()),(x,y,m)
        v = z+h
        pole(poles,"Zinc",(x,y),z-.11,v,.117,.068,5)
        post(heads,"Cast",(x,y),z-.09,z+.29,.49)
        pole(fix,"Coal",(x,y),z+.23,z+.72,.186,.139)
        post(fix,"Undercut",(x,y+.105),z+.78,z+1.14,.155,.084)
        for a in [-.119,.119]:
            for b in [-.119,.119]:
                post(fix,"Satin",(x+a,y+b),z+.279,z+.33,.045)
        w = 1.17 if h>7 else .73
        post(heads,"Coal",(x,y),v-.25,v-.17,w*2,.09)
        for d in [-w,w]:
            post(poles,"Coal",(x+d,y),v-.29,v-.116,.61,.36,"Zinc")
            post(heads,"Beacon",(x+d,y),v-.313,v-.266,.53,.292)
            for j in [-.21,-.07,.07,.21]:
                post(fix,"Coal",(x+d+j,y),v-.12,v-.056,.037,.295)

    p = site.ways["n11727008277"][0]
    x,y = p
    z,mat = site.shell.surface(*p)
    assert mat=="Board"
    flag = site.part(3,"n11727008277 | upper stop and signal standard")
    tab = site.part(3,"Mid Stop | enamel blade, pole brackets and tactile field")
    fittings = site.part(3,"Near Stop | ribs, fasteners and paving studs")
    post(flag,"Cast",p,z-.06,z+.19,.42)
    pole(flag,"Coal",p,z+.12,z+3.48,.074,.058)
    pole(tab,"Maize",p,z+3.46,z+3.54,.083,.083)
    for h in (2.19,3.21):
        post(tab,"Satin",(x+.32,y),z+h,z+h+.063,.85,.055)
        pole(fittings,"Coal",p,z+h-.019,z+h+.08,.092,.092)
    post(flag,"Lagoon",(x+.454,y+.065),z+2.16,z+3.31,.65,.092,"Stripe")
    post(tab,"Maize",(x+.454,y+.07),z+3.12,z+3.271,.668,.115)
    post(fittings,"Recess",(x+.454,y+.113),z+2.19,z+2.31,.568,.023)
    for d in (.14,.77):
        post(fittings,"Rail",(x+d,y+.12),z+2.17,z+3.306,.028,.039)
    # Blank enamel panel. A waiting bench sits landward of the crossing.
    for u in [-63.18,-61.2]:
        post(tab,"Coal",(u,99.1),z-.04,z+.46,.127,.57)
        post(tab,"Coal",(u,98.875),z+.35,z+1.02,.094)
    for j in range(5):
        post(tab,"Timber",(-62.19,98.94+j*.114),z+.44,z+.518,2.39,.102)
    for j in range(3):
        post(fittings,"Timber",(-62.19,98.95),z+.61+j*.138,z+.73+j*.138,2.39,.066)
    for side in (-1,1):
        def tactile(u,v,h):
            return u,crossing_edge(site,u,side)+side*v,ROAD+v*(WALK-ROAD)/CUT_RUN+h
        def pad(part,mat,x,v,w,d,h):
            slab(part,mat,[tactile(x+i*w,v+side*j*d,h)
                           for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],.018)
        pad(tab,"Ochre",-58.5,.6,1.2,.235,.007)
        for i in range(17):
            for j in range(3):
                pad(fittings,"Maize",-58.5+(i-8)*.136,.6+(j-1)*.139,.031,.031,.017)


def crown(part,site,p,r,h,mat,lit,n):
    """Small asymmetric low-poly shrub with lighter outer shoots."""
    x,y,z = p
    rng = site.rng
    phase = rng.random()
    top = (x+r*.11,y-r*.15,z+h)
    root = (x,y,z-h*.42)
    ring = []
    for i in range(n):
        a = phase+tau*i/n
        k = r*rng.uniform(.84,1.16)
        ring.append((x+cos(a)*k,y+sin(a)*k,z+h*rng.uniform(.32,.64)))
    for i,b in enumerate(ring):
        a = ring[i-1]
        part.face(mat,b,a,root)
        part.face(lit if rng.random()<.65 else mat,a,b,top)


def planting(site):
    green = site.part(7,"Mid Mirador | clipped hedge and flowering bank")
    twig = site.part(7,"Near Mirador | sprays, blossom and leaf shadow")
    rng = site.rng
    # Flower clusters flank the shaded flight. Centre the hedgerow on
    # the bank itself, clear of the five metre pedestrian reservation.
    groups = []
    for v in sample([116.5,147.7],1.26):
        groups.append((margins(site,v)[0]-1.13,v,.83,True))
    for u in sample([-63,-27],1.34):
        groups.append((u,at(site.toe,u)-1.79,.79,False))
    for u in sample([-41,-31],1.42):
        groups.append((u,at(site.front,u)+2.7,.88,True))
    for u in sample([-209,-201],1.38):
        groups.append((u,at(CREST,u)+1.32,.75,False))
    for u,v,r,flowers in groups:
        v += rng.uniform(-.12,.12)
        z,mat = site.shell.surface(u,v)
        assert mat=="Lawns" and LineString(site.lower).distance(Point(u,v))>6
        h = rng.uniform(.75,1.24)
        crown(green,site,(u,v,z-.11),r,h,"Laurel","Frond",7)
        for j in range(5):
            a = tau*j/5
            x,y = u+r*.61*cos(a), v+r*.61*sin(a)
            crown(twig,site,(x,y,z+h*.33),r*.51,h*rng.uniform(.45,.72),
                  "Leaf",rng.choice(["Sprout","Moss","Frond"]),5)
            if flowers and rng.random()<.71:
                crown(twig,site,(x,y,z+h*.87),.19,.18,"Bloom","Rose",4)


def clearances(site):
    from mathutils.bvhtree import BVHTree
    # Include posts, joists, curved reveals, rails, and all the dressing.
    pts,faces = [],[]
    for part in site.parts:
        if part is site.shell.part:
            continue
        offset = len(pts)
        pts.extend(part.points)
        faces.extend(tuple(offset+i for i in f) for f in part.faces)
    bvh = BVHTree.FromPolygons(pts,faces)
    def clear(x,y,h):
        z = site.shell.surface(x,y)[0]
        hit,_,_,d = bvh.ray_cast((x,y,z+.08),(0,0,1),h-.08)
        assert hit is None, (x,y,z,d,hit)
    for i in (0,1):
        # A 1.20 m centre strip through each stair and both landings.
        for v in sample([112.5,FOOT],.08):
            for d in (-.60,-.3,0,.3,.60):
                clear(stair_u(site,i,v)+d,v,2.15)
        for x in sample(sorted([stair_u(site,i,112.5),-13.2]),.10):
            clear(x,112.5,2.15)
    for v in sample([111.15,112.5],.08):
        clear(-13.2,v,2.15)
    for x in CROSSINGS:
        for dx in (-1.42,-.7,0,.7,1.42):
            u = x+dx
            for v in sample([crossing_edge(site,u,-1)-CUT_RUN,
                             crossing_edge(site,u,1)+CUT_RUN],.08):
                clear(u,v,2.15)
    for k,p in site.pads.items():
        for x,y in p.exterior.segmentize(.23).coords:
            clear(x,y,4.)
    for row in site.sections:
        for t in [.11,.5,.89]:
            u,v,z = mix(row[2],row[3],t)
            clear(round(u,4),v,3.5)
    for k in [85687419,85687483,691498230,691498231]:
        for q in LineString(site.way(k)).segmentize(.3).coords:
            clear(*q,3.5)
    clear(*site.ways["n2694731965"][0],3.35)
    edge = LineString(site.lower)
    setback = [edge.distance(Point(*s[-1][:2])) for s in site.sections+site.lawn
               if -268<s[-1][0]]
    assert min(setback)>=4.999 and max(setback)<5.025
    print("Clear centre strips, thresholds and circulation. Toe setbacks",
          round(min(setback),4),round(max(setback),4))
    for u,v,h in [(-15,181,None),(-14,164,None),(-154,149.7,None),(-135,365,212),
                  (-13.2,111,20.21),(-18,132,15),(-227,133,15),(-135,100,17)]:
        if h is None:
            h = site.ground(u,v)+2.15
        print("Camera",u,v,tuple(round(x,2) for x in (*world(u,v),h)))

def upper_edges(site):
    """Keep intersection mouths and both pedestrian crossings clear."""
    drains = site.part(3,"Near Yard | channel gratings and painted curb corners")
    paths = {k:LineString(site.way(k)) for k in [85687419,85687483,691498230,691498231,839514983]}
    for key,path in paths.items():
        if key==839514983:
            continue
        p = site.part(3,f"Mid w{key} | edge stripes and drain frames")
        others = union_all([q for k,q in paths.items() if k!=key])
        for side in [-1,1]:
            line = path.offset_curve(side*2.41,join_style="mitre")
            for j in range(1,int(line.length/4)):
                d = 4*j
                a = line.interpolate(d-1.14)
                b = line.interpolate(d+1.14)
                edge = LineString([a,b])
                if edge.distance(others)<3.15 or not site.asphalt.contains(edge):
                    continue
                x,y = line.interpolate(d).coords[0]
                if min(abs(x+58.5),abs(x+34.1))<3:
                    continue
                if j%5:
                    strip(p,"Stripe",(*a.coords[0],ROAD+.018),(*b.coords[0],ROAD+.018),.058)
                    continue
                if not site.asphalt.contains(Point(x,y).buffer(.39)):
                    continue
                post(p,"Drain",(x,y),ROAD-.041,ROAD+.024,.58,.324)
                for t in range(-1,2):
                    post(drains,"Zinc",(x+t*.156,y),ROAD+.012,ROAD+.031,.054,.316)
    polework = site.part(3,"Mid Upper crossing | signal pole and amber lenses")
    x,y = -56.27,102.69
    assert site.shell.surface(x,y)[1]=="Board"
    post(polework,"Cast",(x,y),WALK-.09,WALK+.15,.38)
    pole(polework,"Coal",(x,y),WALK+.1,WALK+2.98,.071,.057)
    post(polework,"Coal",(x,y),WALK+2.54,WALK+3.13,.29,.35)
    for s in [-1,1]:
        post(polework,"Beacon",(x+s*.156,y),WALK+2.68,WALK+2.97,.046,.238)
        post(drains,"Maize",(x+s*.182,y),WALK+2.721,WALK+2.933,.027,.196)
        post(drains,"Coal",(x+s*.241,y),WALK+3.001,WALK+3.052,.232,.315)
    post(drains,"Zinc",(x,y),WALK+1.01,WALK+1.245,.17,.141)
    post(drains,"Maize",(x,y+.082),WALK+1.08,WALK+1.17,.095,.05)


def model(e):
    e.kit.CREDIT = ("Miraloma · Open PTY, original geometry CC BY 4.0. "
                    "Plan © OpenStreetMap contributors, ODbL 1.0. "
                    "Grade from processed Copernicus GLO-30. See miraloma.md.")
    scene = e.kit.bpy.context.scene
    scene["Credit"] = e.kit.CREDIT
    scene["Map base"] = e.area["base"]
    scene["Elevations"] = "Estimated road 20.10 / pads and threshold 20.21 m EGM2008"
    site = Site(e)
    hillside(site)
    west(site)
    east(site)
    terrace(site)
    stairs(site)
    site.shell.close()
    verify(site)
    detail(site)
    clearances(site)
    site.finish()


if __name__=="__main__":
    PLAN["regions"]["miraloma"].setdefault("feature","w263823743")
    build("miraloma",PLAN,model,PAINT,COLLECTIONS)
