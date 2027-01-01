# SPDX-License-Identifier: GPL-3.0-or-later
"""Puente Centenario del Canal de Panamá, Z4 #1582. Blender 5.3.1.

Original art © Open PTY 2027, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
Plan © OpenStreetMap contributors, ODbL 1.0. Geofabrik Panamá 2026-12-26.
w974370432 v5 identifies the crossing. Its long edges are offset from
the sampled slab edges, especially at the NE end. Use w147612784/5 v18
as sampled in public/decks.json to mate with both existing road meshes.
Station increases NE from their SW ends, normalized as in verified_decks.py.
The road owns the 0.72 m slabs, barriers, surface and markings.

Ground contacts from the supplied Z4 survey, 5 m samples of the adjusted
50 m project surface, Copernicus GLO-30 DSM N09W080 (1 arc second,
WGS 84 / EGM2008). Keep the separate notices in decks.json and SOURCES.md.
Contacts include embedment. These are display estimates, not bare earth
measurements. Deck elevations are the independently engineered profile.

Observations only, from the coordinator's credited set. Commons 4179289
shows the narrow bottom chord, sloped webs, ribbed wings and fluted stem.
28040151 gives the high anchor ladder and single plane of stays. Centenario
0–4 and este 3 show clipped portal shoulders, socket cones and light heads.
Poniente 0–1, cauce 0–1 and entrada 0–1 constrain the median, fence,
lighting and perspective along the two approaches. No photo textures.
No tagged dimensions used. Pylon stations approximate camera projections.
Rise estimated from end-on shaft proportions against the median gap.
Repetition counts, section dimensions, seats, hidden portal depth, anchor
spacing, end supports and lamp intervals are reconstructions.
2027-01-01 revision: shaded stays, pier flutes and barrier-mounted rails.
"""
from bisect import bisect_right
from functools import lru_cache
import json
from math import cos, sin, tau
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT))
import point as kit  # Shared Part, Blender scene setup and four-finish exporter
from mathutils import Vector

ORIGIN = (-12632, -6788)
LENGTH = 1049.14
HALF = 6.675
BASE = 31.6
TOWERS = (350, 820)
RISE = 102.6
# Station, sampled minimum, sampled maximum, embedded base. Check rectangles
# ±7 x 7 m for towers, ±5 x 7 or ±4 x 6 for other piers, ±2 x 14 for ends.
CONTACTS = {
    24: (98.57, 101.03, 98.1),
    70: (85.06, 87.11, 84.6),
    137: (69.08, 71.83, 68.6),
    350: (34.82, 36.74, 34.4),
    820: (32.01, 35.20, BASE),
    1019: (83.90, 93.72, 83.4),
    1031: (97.96, 102.31, 97.5),
}
COLLECTIONS = ("End walls and anchor piers", "Box and cantilevers",
               "Southwest shaft", "Northeast shaft", "Stay planes",
               "Median fittings and lighting", "Outer safety screens")
PALETTE = {
    "Ivory": ("Concrete", "e8e4d8"), "Chalk": ("Concrete", "eeeade"),
    "Arris": ("Concrete", "d5d2c7"), "Form": ("Concrete", "c7c3b7"),
    "Lift": ("Concrete", "bab7ad"), "Groove": ("Concrete", "98988f"),
    "Granite": ("Concrete", "a4a297"), "Web": ("Concrete", "b6b2a5"),
    "Soffit": ("Concrete", "948f82"), "Reveal": ("Concrete", "76736c"),
    "Shadow": ("Concrete", "484746"), "Joint": ("Concrete", "605f57"),
    "Sleeve": ("Paint", "e0ded1"), "Collar": ("Paint", "cec6b0"),
    "Sheath": ("Paint", "e7e6de"), "Band": ("Paint", "545556"),
    "Stay flank": ("Paint", "bfc2c2"), "Stay shade": ("Paint", "929698"),
    "Stay underside": ("Paint", "797e80"),
    "Aluminium": ("Metal", "b8bab0"), "Zinc": ("Metal", "8b8e86"),
    "Iron": ("Metal", "585c59"), "Rim": ("Metal", "434844"),
    "Lens": ("Glass", "dde7de"), "Stud": ("Glass", "ffc644"),
}


def check():
    for path in (REPO / ".cache/PAUSE", Path(os.getenv("OPEN_PTY_PAUSE", ".cache/PAUSE"))):
        if path.is_symlink() or path.exists():
            raise SystemExit("Project paused")


class Axis:
    """Local (east, north, up). Reproduce roadway.js miters at slab edges."""
    def __init__(self, way, side):
        assert way["version"] == 18 and way["width"] == HALF*2 and way["lanes"] == 3
        # Normalize both directions to SW -> NE. Positive side faces NW.
        self.points = [Vector((x-ORIGIN[0], ORIGIN[1]-south, h-BASE))
                       for x, h, south in way["points"][::-side]]
        lengths = [0.]
        normals = []
        for a, b in zip(self.points, self.points[1:]):
            delta = b-a
            delta.z = 0
            lengths.append(lengths[-1]+delta.length)
            normals.append(Vector((-delta.y, delta.x, 0)).normalized()*side)
        self.stations = [LENGTH*(s/lengths[-1]) for s in lengths]
        self.bends = [t for t,a,b in zip(self.stations[1:],normals,normals[1:])
                      if (a-b).length>.001]
        self.out = [normals[0]] + [(a+b)/(1+a.dot(b)) for a, b in
                                  zip(normals, normals[1:])] + [normals[-1]]

    def at(self, s, d=0):
        i = min(len(self.points)-2, max(0, bisect_right(self.stations, s)-1))
        u, v = self.stations[i:i+2]
        f = (s-u)/(v-u)
        return self.points[i].lerp(self.points[i+1], f) + self.out[i].lerp(self.out[i+1], f)*d


@lru_cache(None)
def frame(s):
    a, b = (roads[side].at(s, -HALF) for side in (1, -1))
    center = (a+b)*.5
    left = ((roads[1].at(s, 1)-roads[1].at(s)) -
            (roads[-1].at(s, 1)-roads[-1].at(s))).normalized()
    return center, Vector((left.y, -left.x, 0)), left


UP = Vector((0, 0, 1))


def at(s, x=0, y=0, h=0):
    c, forward, left = frame(s)
    return tuple(c + forward*x + left*y + UP*h)


def edge(s, side, d, h):
    return tuple(roads[side].at(s, d) + UP*h)


def loft(part, color, rings, caps=True, buried=(), facets=None):
    """Sections counterclockwise when viewed back along the extrusion."""
    if caps:
        part.face(color, *reversed(rings[0]))
        part.face(color, *rings[-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            if i in buried:
                continue
            tone = facets.get(i, color) if facets else color
            part.face(tone, a[i-1], a[i], b[i], b[i-1])


def rect(s, x, y, h, length, width, bevel=0):
    a, b, k = length/2, width/2, bevel
    ring = [(-a,-b), (a,-b), (a,b), (-a,b)] if not k else [
        (-a+k,-b), (a-k,-b), (a,-b+k), (a,b-k),
        (a-k,b), (-a+k,b), (-a,b-k), (-a,-b+k)]
    return [at(s,x+u,y+v,h) for u,v in ring]


def block(part, color, s, x, y, low, high, length, width, bevel=0):
    assert high > low
    loft(part, color, [rect(s,x,y,z,length,width,bevel) for z in (low,high)])


def tube(part, color, start, end, radius, top=None, n=6, caps=True, facets=None):
    a, b = Vector(start), Vector(end)
    axis = (b-a).normalized()
    u = axis.cross(UP if abs(axis.z)<.95 else Vector((1,0,0))).normalized()
    v = axis.cross(u)
    rays = [u*cos(tau*i/n)+v*sin(tau*i/n) for i in range(n)]
    loft(part, color, [[tuple(p+ray*r) for ray in rays]
                       for p,r in ((a,radius),(b,top or radius))], caps, facets=facets)


def structure():
    # Profile follows the actual slab corners. Retain the miter breaks in
    # the curved approach, then take longer chords on the straight span.
    knots = sorted({0, LENGTH, *range(16,1049,16), *roads[1].bends, *roads[-1].bends})
    girder = kit.Part(2, "Central box | chamfered webs and keel")
    infill = kit.Part(2, "Recessed median closure")
    edgebeam = kit.Part(2, "Outboard drip beams")
    ribs = kit.Part(2, "Mid Paired cantilever diaphragms")
    lips = kit.Part(2, "Mid Outer rebates and bottom arrises")
    joints = kit.Part(2, "Near Segment keys and rib toes")

    def box(s):
        return [at(s,0,d,z) for d,z in [(-7,-.69),(-4.15,-3.77),(-3.72,-4.05),
                                        (3.72,-4.05),(4.15,-3.77),(7,-.69)]]

    # 4179289: separate the keel from the two sloping webs at the arrises.
    loft(girder,"Web",[box(s) for s in knots],
         facets={2:"Soffit",3:"Granite",4:"Soffit"})
    # Tuck the sides inside the slab fascia to hide chord tolerances.
    loft(infill,"Granite",[[edge(s,k,-HALF+.035,h) for k,h in
                            ((-1,-.17),(-1,-.81),(1,-.81),(1,-.17))] for s in knots])
    for side in (-1,1):
        def run(part, color, profile):
            loft(part,color,[[edge(s,side,HALF+d,h) for d,h in profile[::side]]
                             for s in knots])

        run(edgebeam,"Form",[(-.3,-.7),(-.24,-1.18),(.29,-1.18),(.49,-.94),
                             (.49,-.32),(-.03,-.32),(-.03,-.7)])
        run(lips,"Soffit",[(.47,-.85),(.53,-.85),(.53,-.7),(.47,-.7)])
        loft(lips,"Soffit",[[at(s,0,side*d,h) for d,h in
                             [(3.27,-4.02),(3.27,-4.12),(3.67,-4.12),(3.67,-4.02)][::side]]
                            for s in knots])
        # Sloped haunch from the lower web to the thin underside of
        # each cantilever. Narrow ends tuck into the perimeter girder.
        for s in range(26,1031,4):
            sections = []
            for t in (s-.22,s+.22):
                section = [at(t,0,side*4.12,-3.65), at(t,0,side*7.32,-2.21),
                           edge(t,side,HALF-.1,-1.08), edge(t,side,HALF-.1,-.68),
                           at(t,0,side*4.12,-.68)]
                sections.append(section[::side])
            loft(ribs,"Form" if (s-26)%12 else "Web",sections,buried=(0,4 if side>0 else 1))
            if s%8==2:
                continue
            loft(joints,"Granite",[[edge(t,side,HALF+d,h) for d,h in
                                    [(-.9,-.71),(-.7,-1.19),(-.22,-1.19),(-.22,-.71)][::side]]
                                   for t in (s-.34,s+.34)],buried=(0,))
    for s in range(28,1031,8):
        loft(joints,"Soffit",[[at(t,0,y,h) for y,h in [(-6.96,-.82),(-4.19,-3.8),
                                (-3.74,-4.077),(3.74,-4.077),(4.19,-3.8),(6.96,-.82)]]
                              for t in (s-.045,s+.045)],False)
    for part in (girder,infill,edgebeam,ribs,lips,joints):
        part.finish()


def supports():
    ends = kit.Part(1,"Bank seats and wing walls")
    bearing = kit.Part(1,"Mid Elastomer pads and shear keys")
    for s,direction in ((24,1),(1031,-1)):
        z = CONTACTS[s][2]-at(s)[2]-BASE
        block(ends,"Granite",s,0,0,z,-1.18,3.8,27.7,.48)
        for side in (-1,1):
            block(ends,"Form",s,-direction*4,side*13.1,z,-.74,5.2,1.25,.16)
            block(ends,"Web",s,0,side*8.85,-1.23,-.69,3.36,9.35)
    # Keep the lower roads around stations 162, 875 and 950 clear.
    # The two outer fan ends land over the restraint piers at 137 and 1019.
    for s in (70,137,350,820,1019):
        tower = s in TOWERS
        group = 3+TOWERS.index(s) if tower else 1
        pier = kit.Part(group,f"Station {s} | fluted pier and foundation")
        trim = kit.Part(group,f"Mid Station {s} | pier returns and seams")
        _, hi, ground = CONTACTS[s]
        level = at(s)[2]+BASE
        h0, foot = ground-level, hi-level+.45
        a, b = (4.15,3.16) if tower else (2.1,2.75)
        length, width = (13.5,12) if tower else (7.8,10)
        block(pier,"Granite",s,0,0,h0,foot,length,width,.86)
        block(pier,"Form",s,0,0,foot-.04,foot+.48,length-.65,width-.65,.65)
        top = -4.01 if tower else -6.1
        low = foot+.44
        # 4179289 and 28040151: estimated shallow flutes on both axes.
        # Recess the actual faces and keep the returns dark in diffuse light.
        outline = [(a,-b+.56),(a,-1.03),(a-.25,-.84),(a-.25,.84),(a,1.03),
                   (a,b-.56),(a-.54,b),(.66,b),(.48,b-.22),(-.48,b-.22),
                   (-.66,b),(-a+.54,b)]
        relief = {0:"Arris",2:"Reveal",3:"Groove",4:"Reveal",
                  6:"Arris",8:"Reveal",9:"Groove",10:"Reveal"}
        relief.update({i+len(outline):tone for i,tone in relief.items()})
        outline += [(-x,-y) for x,y in outline]
        def section(z, extra=0):
            f = 1+.105*(top-z)/(top-low)+extra
            return [at(s,x*f,y*f,z) for x,y in outline]

        loft(pier,"Form",[section(low),section(top)],facets=relief)
        for i in range(1,int((top-low)/4.2)+1):
            h = low+i*4.2
            loft(trim,"Lift",[section(h-.07,.006),section(h,.006)],False)
        if tower:
            neck = rect(s,0,0,-5.6,8.38,6.44,.54)
            shoulder = rect(s,0,0,-4.48,10.6,7.68,.68)
            seat = rect(s,0,0,-3.7,10.6,7.68,.68)
            pier.face("Soffit",*reversed(neck))
            loft(pier,"Soffit",[neck,shoulder],False)
            loft(pier,"Reveal",[shoulder,seat],False)
            pier.face("Web",*seat)
        else:
            loft(pier,"Web",[rect(s,0,0,-6.32,4.28,5.26,.44),
                             rect(s,0,0,-5.33,5.5,9,.48),
                             rect(s,0,0,-4.71,5.5,9,.48)])
            for side in (-1,1):
                block(pier,"Joint",s,0,side*2.26,-4.74,-4.01,2.76,1.8)
                block(bearing,"Iron",s,0,side*2.26,-4.31,-4.15,3.06,2.08)
                block(bearing,"Form",s,0,side*3.87,-4.79,-3.79,1.04,.54)
        pier.finish()
        trim.finish()
    ends.finish()
    bearing.finish()


def size(h):
    # Flat anchorage face, stepped arrises and a shallow central flute on
    # each long side. Keep the two clear lower openings exactly vertical.
    f = max(0,h-3.75)/(RISE-3.75)
    return 4.16-1.27*f, 2.14-.60*f


def portal(s, sign, shaft, detail):
    """Return both jambs, the splayed head and the sill into the shaft."""
    a,b = size(0)
    width = b-.68
    def p(y,z,depth=0):
        return at(s,sign*(a-depth),sign*y,z)

    # Seen from outside, y increases to the right.
    mouth = [(-.94,-.17),(.94,-.17),(.94,2.84),(.72,3.18),(-.72,3.18),(-.94,2.84)]
    outer = [(-width,-.17),(width,-.17),(width,2.84),(width,3.75),
             (-width,3.75),(-width,2.84)]
    # Edge 1 is the open threshold. Edge 0 closes the left jamb.
    for i in (0,2,3,4,5):
        shaft.face("Ivory",p(*outer[i-1]),p(*outer[i]),p(*mouth[i]),p(*mouth[i-1]))
    recessed = [(y*.925,z-.065 if z>0 else z+.055) for y,z in mouth]
    for i in range(6):
        shaft.face("Arris",p(*mouth[i-1]),p(*mouth[i]),
                   p(*recessed[i],.12),p(*recessed[i-1],.12))
        shaft.face("Reveal" if i!=1 else "Granite",p(*recessed[i-1],.12),
                   p(*recessed[i],.12),p(*recessed[i],2.89),p(*recessed[i-1],2.89))
    shaft.face("Shadow",*(p(*v,2.89) for v in recessed))
    block(detail,"Groove",s,sign*3.71,0,-.12,.026,.64,1.72)
    block(detail,"Form",s,sign*3.86,0,-.014,.083,.41,1.66)
    # Small unlettered panel seen above the opening in the reverse view.
    if (s==350) == (sign==1):
        block(detail,"Iron",s,sign*(size(4.62)[0]+.014),0,3.94,5.15,.088,1.47)
        block(detail,"Rim",s,sign*(size(4.62)[0]+.056),0,4.02,5.07,.029,1.33)


def pylon(s):
    group = 3+TOWERS.index(s)
    shaft = kit.Part(group,f"Station {s} | tapered blade and portals")
    detail = kit.Part(group,f"Near Station {s} | thresholds and panel")
    bands = kit.Part(group,f"Mid Station {s} | cast lift bands")

    def ring(h, inset=0):
        a,b = size(h)
        a -= inset
        b -= inset
        half = [(a,-b+.68),(a,b-.68),(a+.109,b-.56),(a+.109,b-.34),
                (a-.38,b),(a-.95,b),(a-1.05,b-.088),(.39,b-.088),
                (.29,b-.174),(-.29,b-.174),(-.39,b-.088),(-a+1.05,b-.088),
                (-a+.95,b),(-a+.38,b),(-a-.109,b-.34),(-a-.109,b-.56)]
        return [at(s,x,y,h) for x,y in half+[(-x,-y) for x,y in half]]

    def lift(low,high,color,opening=False,part=shaft):
        for i in range(len(low)):
            j = i%16
            if opening and j==1:
                continue
            tone = color
            if j in (0,2,6,8,10,12):
                tone = "Lift" if color=="Lift" else "Arris"
            if j==9:
                tone = "Groove"
            part.face(tone,low[i-1],low[i],high[i],high[i-1])

    bottom = ring(-.17)
    last = ring(3.75)
    lift(bottom,last,"Ivory",True)
    for sign in (-1,1):
        portal(s,sign,shaft,detail)
    # Long arrises survive in silhouette. Thin raised cast lips use the
    # same stepped section, following the taper up to the crown.
    for i in range(1,24):
        h = 3.75+i*4.19
        lift(ring(h-.069,-.022),ring(h,-.022),"Lift",part=bands)
        if i%4==0:
            top = ring(h)
            lift(last,top,"Chalk" if i%8==0 else "Ivory")
            last = top
    lift(last,ring(RISE-.19),"Ivory")
    crown = ring(RISE,.12)
    lift(ring(RISE-.19),crown,"Arris")
    shaft.face("Form",*crown)
    bands.finish()
    shaft.finish()
    detail.finish()


def fan(s, sign):
    inner = (s==350) == (sign==1)
    end = 585-sign*5.5 if inner else (137 if sign<0 else 1019)
    name = f"{s} | "+("canal" if inner else "bank")
    stays = kit.Part(5,"Stay fan "+name)
    seats = kit.Part(5,"Mid Splayed shoes "+name)
    heads = kit.Part(5,"Near Tower ferrules "+name)
    boots = kit.Part(5,"Near Retaining collars "+name)
    # 28040151: keep a pale crown on each hexagonal sheath. The second
    # radial axis in tube() points down for every stay in all four fans.
    shades = {0:"Stay flank",1:"Stay shade",2:"Stay underside",
              3:"Stay shade",4:"Stay flank"}
    for i in range(32):
        f = i/31
        height = 22.6+74.2*f+3.5*(1-(1-f)**5-f)
        station = (s+sign*22)*(1-f)+end*f
        a = size(height)[0]
        high = Vector(at(s,sign*(a-.09),0,height))
        low = Vector(at(station,0,0,.18))
        axis = (high-low).normalized()
        # Single straight tension line. Ferrules share its true inclination.
        r = .124+.027*f
        # Both ends enter concrete even without the finer fittings.
        tube(stays,"Sheath",low-axis*(.56/axis.z),high+axis*.26,r,n=6,caps=False,
             facets=shades)
        block(seats,"Form",station,0,0,-.23,.42,2.44,1.31,.15)
        tube(seats,"Collar",low-axis*.57,low+axis*1.38,.47,.245,n=7,caps=False)
        # Two short sloping returns join each socket to the median trough.
        for side in (-1,1):
            section = [(.61,-.19),(1.61,-.19),(1.61,-.095),(.61,.39)]
            loft(boots,"Web",[[at(station,x,side*y,h) for y,h in section[::side]]
                              for x in (-.41,.41)],buried=(0,1 if side>0 else 3))
        tube(boots,"Band",low+axis*1.32,low+axis*1.63,.255,.207,n=6,caps=False)
        tube(boots,"Sleeve",low+axis*1.62,low+axis*2.45,.208,r+.018,n=7,caps=False)
        tube(heads,"Iron",high-axis*.43,high+axis*.36,.227,.324,n=6,caps=False)
        tube(heads,"Aluminium",high-axis*.63,high-axis*.4,.179,.236,n=7,caps=False)
    for part in (stays,seats,heads,boots):
        part.finish()


def fittings():
    standards = kit.Part(6,"Mid Median light standards")
    brackets = kit.Part(6,"Near Braced outreach and lanterns")
    spots = kit.Part(6,"Mid Short floodlight poles")
    hoods = kit.Part(6,"Near Floodlight cases and optics")
    markers = kit.Part(6,"Near Amber median studs")
    for side in (-1,1):
        for s in range(24,1043,48):
            # Keep the long arms away from the two portal crowns.
            if min(abs(s-t) for t in TOWERS)<9:
                continue
            def p(d,h):
                return edge(s,side,-HALF-.64+d,h)
            tube(standards,"Zinc",p(0,-.19),p(0,10.63),.102,.058,caps=False)
            tube(brackets,"Iron",p(0,-.18),p(0,.56),.175,.128,n=5)
            tube(standards,"Zinc",p(0,10.56),p(2.27,11.91),.069,.051,n=5,caps=False)
            tube(brackets,"Zinc",p(0,10.04),p(1.88,11.63),.037,n=4,caps=False)
            tube(brackets,"Zinc",p(.86,10.74),p(.86,11.1),.032,n=4,caps=False)
            tube(brackets,"Zinc",p(2.21,11.88),p(3.32,12.05),.057,n=5,caps=False)
            tube(brackets,"Iron",p(3.21,12.04),p(3.92,12.01),.15,.105,n=6)
            tube(brackets,"Lens",p(3.32,11.96),p(3.86,11.94),.095,n=5)
        for s in range(8,1049,16):
            anchor = Vector(edge(s,side,-HALF-.18,.68))
            direction = frame(s)[2]*side
            tube(markers,"Rim",anchor-direction*.095,anchor+direction*.16,.106,n=4,caps=False)
            tube(markers,"Stud",anchor+direction*.15,anchor+direction*.19,.081,n=4)
    for s in range(145,1020,13):
        if min(abs(s-t) for t in TOWERS)<7:
            continue
        side = 1 if s%2 else -1
        y = side*1.17
        tube(spots,"Zinc",at(s,0,y,-.21),at(s,0,y,4.06),.072,.046,n=5,caps=False)
        block(spots,"Iron",s,0,y,3.95,4.31,.41,.54)
        aim = Vector(at(s,.42 if s<350 or 585<s<820 else -.42,y*.8,4.31))
        pivot = Vector(at(s,0,y,4.11))
        v = (aim-pivot).normalized()
        tube(hoods,"Rim",pivot,aim,.21,.315,n=4)
        tube(hoods,"Lens",aim-v*.016,aim+v*.018,.236,n=4)
        tube(hoods,"Iron",at(s,0,y,-.2),at(s,0,y,.3),.139,.106,n=5)
    for part in (standards,brackets,spots,hoods,markers):
        part.finish()


def fencing():
    # roadway.js edgeRail: the concrete cap runs from .10 to .34 m
    # beyond either pavement edge at .84 m above the local road surface.
    for side,name in ((1,"Northwest"),(-1,"Southeast")):
        median = kit.Part(6,"Near "+name+" twin median rails")
        posts = kit.Part(7,"Mid "+name+" fence posts")
        wires = kit.Part(7,"Mid "+name+" guard and top rail")
        ties = kit.Part(7,"Near "+name+" screen strands and uprights")
        knots = sorted({*range(2,1047,20),1046,*roads[side].bends})
        outer, inner = HALF+.237, -HALF-.22

        def rail(part, color, offset, h, r, n):
            profile = [(r*cos(tau*i/n),r*sin(tau*i/n)) for i in range(n)]
            loft(part,color,[[edge(s,side,offset+side*d,h+z) for d,z in profile]
                             for s in knots],False)

        # Centenario 0/2 and poniente 0: two continuous tubes along each
        # median wall. Heights, diameters and stanchion spacing estimated.
        for s in range(2,1047,4):
            tube(median,"Iron",edge(s,side,inner,.81),edge(s,side,inner,1.34),
                 .034,n=4,caps=False)
        rail(median,"Iron",inner,1.07,.036,6)
        rail(median,"Zinc",inner,1.34,.047,6)

        # Cauce 0 and entrada 0: a heavier longitudinal guard below the
        # fine screen. Intermediate pickets replace the small post sleeves.
        for s in range(2,1047,4):
            tube(posts,"Iron",edge(s,side,outer,.81),edge(s,side,outer,2.5),
                 .052,.039,n=4,caps=False)
        for s in range(4,1046,4):
            tube(ties,"Zinc",edge(s,side,outer,.96),edge(s,side,outer,2.5),
                 .026,n=3,caps=False)
        guard = [(.015,.96),(.055,.9),(.29,.9),(.29,1.08),(.055,1.08),(.015,1.04)]
        loft(wires,"Zinc",[[edge(s,side,HALF+d,h) for d,h in guard[::side]]
                           for s in knots])
        rail(wires,"Iron",outer,2.5,.041,4)
        for h in (1.94,1.38):
            rail(ties,"Iron",outer,h,.019,4)
        # Outer wire screen visible in the two approach photographs.
        # Use narrow open strips at close range. The pitch is a visual
        # estimate, and the tubular top and horizontal bars stay distinct.
        screen = kit.Part(7,"Near "+name+" open edge mesh")
        for i in range(2,1046,2):
            for step in (1,2,3,4):
                t = i+step*.4
                def upright(ds,h):
                    return edge(t+ds,side,outer,h)
                screen.face("Iron",upright(-.009,1.03),upright(.009,1.03),
                            upright(.009,2.49),upright(-.009,2.49))
        for h in (1.20,1.56,1.75,2.12,2.31):
            for i,j in zip(knots,knots[1:]):
                def wire(s,dh):
                    return edge(s,side,outer+.009,h+dh)
                screen.face("Zinc",wire(i,-.008),wire(j,-.008),
                            wire(j,.008),wire(i,.008))
        for part in (median,posts,wires,ties,screen):
            part.finish()


def verify(triangles):
    """Clip possible intrusions to each road segment, all six lanes."""
    import numpy as np
    xyz = np.array([p for p,*_ in triangles])
    levels = np.array([tier for *_,tier in triangles])
    areas = np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)/2
    peak = xyz[:,:,2].max()
    counts = []
    for tier in range(3):
        mask = levels<=tier
        vertices = xyz[mask].reshape(-1,3)
        counts.append(mask.sum())
        fraction = areas[mask].sum()/areas.sum()
        assert fraction>=.65 and vertices[:,2].min()==0
        assert abs(vertices[:,2].max()-peak)<.001
        for s,(_,_,ground) in CONTACTS.items():
            feet = vertices[np.abs(vertices[:,2]+BASE-ground)<.001]
            assert len(feet)>=4 and np.linalg.norm(feet[:,:2]-at(s)[:2],axis=1).min()<16
        print("LEVEL",tier,counts[-1],"triangles, surface fraction",round(fraction,4))
    assert counts[0]<counts[1]<counts[2]
    assert {finish for _,finish,*_ in triangles}=={"Concrete","Glass","Metal","Paint"}
    # Use the full marked corridor, including the shoulders up to the
    # paint. Resolve sloping height in the longitudinal section at each vertex.
    lower, upper = xyz.min(axis=1), xyz.max(axis=1)
    for road in roads.values():
        for a,b in zip(road.points, road.points[1:]):
            a,b = np.array(a),np.array(b)
            nearby = ((upper>=np.minimum(a,b)-[7,7,.1]) &
                      (lower<=np.maximum(a,b)+[7,7,5.6])).all(axis=1)
            v = xyz[nearby]-a
            delta = b-a
            length = np.linalg.norm(delta[:2])
            x,y,z = delta/length
            along = v[:,:,0]*x+v[:,:,1]*y
            cross = v[:,:,1]*x-v[:,:,0]*y
            h = v[:,:,2]-along*z
            hit = ((along.max(axis=1)>=-.01) & (along.min(axis=1)<=length+.01) &
                   (cross.min(axis=1)<=HALF-.32) & (cross.max(axis=1)>=.32-HALF) &
                   (h.min(axis=1)<=5.5) & (h.max(axis=1)>=0))
            for i in np.flatnonzero(hit):
                poly = list(np.column_stack((along[i],cross[i],h[i])))
                # The bounds of a diagonal member near a bend can overlap
                # a lane even when all points of the member stay outside.
                for k,direction,limit in ((0,-1,.01),(0,1,length+.01),
                                          (1,-1,HALF-.32),(1,1,HALF-.32),
                                          (2,-1,0),(2,1,5.5)):
                    clipped = []
                    for j,q in enumerate(poly):
                        p = poly[j-1]
                        u,v = direction*p[k]-limit, direction*q[k]-limit
                        if (u>0)!=(v>0):
                            clipped.append(p+(q-p)*(u/(u-v)))
                        if v<=0:
                            clipped.append(q)
                    poly = clipped
                assert not poly,(a,xyz[nearby][i],poly)
    print("Both three-lane corridors clear from pavement to 5.5 m")
    # Probe the actual triangulated jambs and lintels after reopening.
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons(xyz.reshape(-1,3), np.arange(xyz.size//3).reshape(-1,3),
                                all_triangles=True)
    for s in TOWERS:
        for sign in (-1,1):
            for y,h,recess in ((-1.22,1.7,0),(1.22,1.7,0),(0,3.45,0),(0,1.7,2.89)):
                origin = at(s,sign*6,y,h)
                distance = tree.ray_cast(origin,-sign*frame(s)[1],6)[3]
                assert distance is not None and abs(distance-(6-size(h)[0]+recess))<.002
    print("All four portal jamb pairs, lintels and recessed backs present")
    print("PLACEMENT",json.dumps(dict(groundM=BASE,heightM=round(float(peak),5))))


def build():
    global roads
    check()
    data = json.loads((REPO/"public/decks.json").read_text())
    by_id = {w["id"]:w for w in data["ways"] if w["id"] in (147612784,147612785)}
    roads = {1:Axis(by_id[147612784],1), -1:Axis(by_id[147612785],-1)}
    frame.cache_clear()
    notices = data["source"]["copernicus"]
    kit.TITLE = "Puente Centenario | Z4"
    kit.BLEND = Path(__file__).resolve().with_suffix(".blend")
    kit.GLB = kit.BLEND.with_suffix(".glb")
    kit.CREDIT = ("Original art © Open PTY, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ "
                  "| Plan © OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright "
                  "| Estimated footing elevations. "+notices["credit"]+" "+notices["license"]+
                  " "+notices["disclaimer"])
    kit.LAT, kit.LON, kit.ANGLE = 8.97-ORIGIN[1]/110601, -79.52+ORIGIN[0]/109967, 0
    kit.PALETTE = PALETTE
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = "w974370432 v5 | w147612784/5 v18 | estimates, see centenariotorres.py"
    scene["BaseMetres"] = BASE
    scene["Origin"] = f"{BASE} m EGM2008 | X east | Y north | Z up"
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active
                view.clip_end = 4000
                view.region_3d.view_location = (-42,-49,80)
                view.region_3d.view_distance = 1020
    structure()
    supports()
    for s in TOWERS:
        pylon(s)
        for sign in (-1,1):
            fan(s,sign)
    fittings()
    fencing()
    check()
    kit.save_reopen()
    triangles = list(kit.geometry())
    verify(triangles)
    check()
    kit.export(triangles)


if __name__ == "__main__":
    build()
