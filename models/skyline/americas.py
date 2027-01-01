# SPDX-License-Identifier: CC0-1.0
"""Puente de las Américas over the Pacific entrance of the Panama Canal.

.venv-blender/bin/python -B models/skyline/americas.py
Chainage and grade come from public/decks.json, the released record of
© OpenStreetMap contributors, ODbL 1.0: carriageways w863696429 v7 and
w147612377 v23, walkways w1294803418 v1 and w1294803421 v1.
The viewer keeps drawing that carriageway. This scene supplies the steel,
piers, parapets and fittings around it and never adds a second road surface.
Panel counts come from open photographs listed in americas.sources.json. Node
heights follow a camera fit to three of them. See americas.md for residuals and
for every dimension that remains an estimate.
"""
import json
from bisect import bisect_right
from math import cos, dist, hypot, pi, sin

import balboa
from balboa import ROOT, SITES, Part, build

SITE = "americas"
GROUND = -2.                      # Scene zero, below the drawn water at -1.4
CROWN = 117.                      # Published height above the sea
PANEL = 1128*.3048/32             # Main span over 32 equal panels
WEST = 535.
PIERS = {"W2": WEST-16*PANEL, "W1": WEST, "E1": WEST+32*PANEL, "E2": WEST+48*PANEL}
SPAN = 384*.3048                  # Approach trusses, 16 panels of 24 ft
PLANE, INNER = 8.3, 4.45          # Truss planes either side of the axis
SLAB = .72                        # Matches the deck drawn by src/roadway.js
MID = WEST+16*PANEL
NODES = range(-16, 49)            # West pier 0, east pier 32
SIDES = (1, -1)

COLLECTIONS = ("Piers and abutments", "Main trusses", "Bracing", "Floor system",
               "Suspended deck", "Approach spans", "Parapets and fittings")
PALETTE = {
    "Steel": ("Paint","d0d4cf"), "Steel light": ("Paint","dcdfd9"),
    "Steel shade": ("Paint","a7aeac"), "Underside": ("Paint","7f8685"),
    "Steel warm": ("Paint","cbccc3"), "Steel cool": ("Paint","c8cfcd"),
    "Steel shade warm": ("Paint","a6a9a1"), "Steel shade cool": ("Paint","9da6a6"),
    "Steel low": ("Paint","aeb4b0"), "Steel shade low": ("Paint","8b9391"),
    "Perforation": ("Paint","2b3133"), "Tube": ("Paint","b8a283"),
    "Rail post": ("Paint","8d7c66"),
    "Fence": ("Metal","b6bbb7"), "Cable": ("Metal","d0d4d2"),
    "Lamp pole": ("Metal","c3c8c8"), "Bearing": ("Metal","5a6163"),
    "Pier": ("Concrete","b7a68f"), "Pier stain": ("Concrete","937f69"),
    "Pier cap": ("Concrete","a08e79"), "Tide": ("Concrete","6b6052"),
    "Parapet": ("Concrete","c6b79f"), "Kerb": ("Concrete","cabfaa"),
    "Fascia": ("Concrete","9d9689"), "Soffit": ("Concrete","838177"),
    "Gutter": ("Asphalt","565a5c"),
    "Lens": ("Metal","dfe6e2"),
}

# Bridge scenes carry an asphalt finish in place of glass.
balboa.writer.GROUPS = {"Paint": (.59,0), "Asphalt": (.93,0), "Metal": (.34,.55), "Concrete": (.83,0)}
_ways = {w["id"]: w for w in json.loads((ROOT.parents[1]/"public/decks.json").read_text())["ways"]}
LINE = _ways[863696429]["points"] + _ways[147612377]["points"][-2::-1]
CHAIN = [0.]
for _a, _b in zip(LINE, LINE[1:]):
    CHAIN.append(CHAIN[-1]+hypot(_b[0]-_a[0], _b[2]-_a[2]))

# The carriageway node over the channel lies a metre off the straight line
# between both walkways. Steelwork is straight, so centre it on the walks.
_walks = [_ways[k]["points"] for k in (1294803418,1294803421)]
START,END = ([sum(w[i][j] for w in _walks)/2 for j in (0,2)] for i in (-1,0))
RUN = dist(START,END)
DX,DZ = ((b-a)/RUN for a,b in zip(START,END))


def road(s):
    i = max(0, min(len(LINE)-2, bisect_right(CHAIN, s)-1))
    y,v = LINE[i][1],LINE[i+1][1]
    return y+(v-y)*(s-CHAIN[i])/(CHAIN[i+1]-CHAIN[i])


X0,Z0 = START[0]+MID*DX, START[1]+MID*DZ


def at(p):
    """Chainage, offset to the north and elevation, to scene metres."""
    s, n, y = p
    return round((s-MID)*DX+n*DZ, 4), round(n*DX-(s-MID)*DZ, 4), round(y-GROUND, 4)


def tone(color, p):
    """Neighbouring members never age alike. Position picks one of three close paints."""
    if color not in ("Steel","Steel shade"):
        return color
    return color+("", " warm", " cool")[int(abs(p[0]*1.7+p[1]*5.3+p[2]*3.1))%3]


def lower(color, points):
    """Faces that look down at the water carry a darker, dirtier paint."""
    base = color.removesuffix(" warm").removesuffix(" cool")
    if base not in ("Steel","Steel shade"):
        return color
    a,b,c = points[:3]
    u,v = [[q-r for q,r in zip(p,a)] for p in (b,c)]
    n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
    return base+" low" if n[2] < -.6*hypot(*n) else color


class Steel(Part):
    def quad(self, color, *points):
        self.face(lower(color, points), *map(at, points))

    def member(self, color, p, q, w, d, axis=(0,1,0), ends=False):
        """Rectangular bar. Width along axis, depth across it."""
        color = tone(color, p)
        run = dist(p,q)
        t = [(b-a)/run for a,b in zip(p,q)]
        k = sum(a*b for a,b in zip(axis,t))
        u = [a-k*b for a,b in zip(axis,t)]
        k = hypot(*u)
        u = [a/k for a in u]
        v = (t[1]*u[2]-t[2]*u[1], t[2]*u[0]-t[0]*u[2], t[0]*u[1]-t[1]*u[0])
        ring = [[tuple(c+i*w/2*a+j*d/2*b for c,a,b in zip(o,u,v))
                 for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for o in (p,q)]
        for i in range(4):
            j = (i+1)%4
            self.quad(color, ring[0][i], ring[0][j], ring[1][j], ring[1][i])
        if ends is True:
            self.quad(color, *ring[0][::-1])
        if ends:
            self.quad(color, *ring[1])

    def sweep(self, color, stations, profile, ends=False):
        """Carry an anticlockwise (offset, rise) profile along (s, y) stations."""
        rings = [[(s,n,y+h) for n,h in profile] for s,y in stations]
        last = len(profile)
        shades = [color]*last if isinstance(color,str) else color
        for a,b in zip(rings,rings[1:]):
            for i in range(last):
                if shades[i]:
                    j = (i+1)%last
                    self.quad(tone(shades[i], a[0]), a[i], a[j], b[j], b[i])
        if ends:
            self.quad(next(filter(None,shades)), *rings[0][::-1])
            self.quad(next(filter(None,shades)), *rings[-1])

    def column(self, color, s, n, levels, chamfer=.18):
        """Stacked eight-sided sections: (elevation, length, width[, colour])."""
        rings = []
        for y,a,b,*_ in levels:
            c = chamfer*min(a,b)
            rings.append([(s+i,n+j,y) for i,j in (
                (-a/2+c,-b/2),(a/2-c,-b/2),(a/2,-b/2+c),(a/2,b/2-c),
                (a/2-c,b/2),(-a/2+c,b/2),(-a/2,b/2-c),(-a/2,-b/2+c))])
        for k,(a,b) in enumerate(zip(rings,rings[1:])):
            shade = levels[k][3] if len(levels[k])>3 else color
            for i in range(8):
                j = (i+1)%8
                self.quad(shade, a[i], a[j], b[j], b[i])
        self.quad(color, *rings[0][::-1])
        self.quad(color, *rings[-1])


def box(n0, h0, w, d):
    return [(n0-w/2,h0-d/2),(n0+w/2,h0-d/2),(n0+w/2,h0+d/2),(n0-w/2,h0+d/2)]


def flip(profile):
    return [(-n,h) for n,h in reversed(profile)]


def hermite(a, b, da, db, t):
    return (a*(1+2*t)+da*t)*(1-t)**2 + (b*(3-2*t)-db*(1-t))*t*t


# Node heights. Two parabolas describe the arch, a cubic carries the upper
# chord down over each pier until it passes below the deck, seven or eight
# panels out. The lower chord of each anchor arm follows the solved nodes.
def station(k):
    return WEST+k*PANEL


ANCHOR = (35.5,36.9,38.2,39.2,39.9,40.8,41.6,42.1,42.4,42.6,42.8,42.9,42.9,42.8,42.6,42.3,42.)
SEAT = 1.6                        # Upper chord centre below the road grade


def top(k):
    j = abs(k-16)
    crown = CROWN-.5
    drop = (crown-92.2)/144
    if j <= 12:
        return crown-drop*j*j
    if j <= 16:
        return hermite(crown-drop*144, 78.1, -96*drop, -12.8, (j-12)/4)
    s = station(k)
    if j >= 24:
        return road(s)-SEAT
    end = station(-8 if k<0 else 40)
    slope = (road(end+(-1 if k<0 else 1)*PANEL)-road(end))*8
    return hermite(78.1, road(end)-SEAT, -25.6, slope, (j-16)/8)


def bottom(k):
    j = abs(k-16)
    if j <= 16:
        return 100.9-(100.9-35.5)/256*j*j
    # The mapped grade falls more steeply to the west than the photographs.
    return ANCHOR[j-16]-(1.6*(j-16)/16 if k<0 else 0)


def node(k, high, side):
    return station(k), side*PLANE, top(k) if high else bottom(k)


def web(k):
    """Main diagonals as (start, end) nodes, west half mirrored to the east."""
    rows = []
    for a in range(16,-6,-2):
        # Lower nodes on the pier and every fourth panel from it.
        low = a%4 == 0
        rows.append(((a,not low),(a-2,low)))
    for a in range(-6,-16,-1):
        rows.append(((a,a%2!=0),(a-1,a%2==0)))
    return rows if k<0 else [((32-a,h),(32-b,g)) for (a,h),(b,g) in rows]


def perforate(part, p, q, depth, floor=-1e9):
    """Oval access holes on both cover plates, drawn as dark raised lozenges."""
    run = dist(p,q)
    t = [(b-a)/run for a,b in zip(p,q)]
    v = (t[2],0,-t[0])
    count = int((run-2.6)/1.3)
    for i in range(count):
        c = [a+b*(run/2+(i-(count-1)/2)*1.3) for a,b in zip(p,t)]
        if c[2] < floor:
            continue
        for side in SIDES:
            ring = [(.05,-.31),(.13,-.2),(.13,.2),(.05,.31),(-.05,.31),(-.13,.2),(-.13,-.2),(-.05,-.31)]
            pts = [(c[0]+t[0]*e+side*v[0]*(depth/2+.012), c[1]+o,
                    c[2]+t[2]*e+side*v[2]*(depth/2+.012)) for o,e in ring]
            part.quad("Perforation", *(pts if side<0 else pts[::-1]))


def punch(part, p, q, depth, pitch=1.):
    """Oval holes on both faces of a bar that lies across the bridge."""
    run = dist(p,q)
    n,y = (q[1]-p[1])/run,(q[2]-p[2])/run
    count = int((run-1.6)/pitch)
    for i in range(count):
        g = run/2+(i-(count-1)/2)*pitch
        for face in SIDES:
            x = p[0]+face*(depth/2+.012)
            ring = [(-.28,.04),(-.18,.11),(.18,.11),(.28,.04),(.28,-.04),(.18,-.11),(-.18,-.11),(-.28,-.04)]
            pts = [(x,p[1]+n*(g+e)-y*o,p[2]+y*(g+e)+n*o) for e,o in ring]
            part.quad("Perforation", *(pts if face<0 else pts[::-1]))


def gusset(part, k, high, side, a, b):
    """Plates flush with the outer edge of the chord, reaching into the web."""
    s,n,y = node(k,high,side)
    f = top if high else bottom
    lo,hi = max(k-1,-16),min(k+1,48)
    slope = (f(hi)-f(lo))/(station(hi)-station(lo))
    for face in SIDES:
        reach,edge = (-2*b+.5,.505) if high else (2*b-.52,-.53)
        ring = [(-a,edge),(a,edge),(a,edge*-.7),(.5*a,reach),(-.5*a,reach),(-a,edge*-.7)]
        if high:
            ring.reverse()
        pts = []
        for x,z in ring:
            x = max(station(-16)-s-.4, min(station(48)-s+.4, x))
            pts.append((s+x, n+face*.415, min(CROWN,y+x*slope+z)))
        part.quad("Steel light", *(pts if face<0 else pts[::-1]))


def rivets(part, k, high, side, a, b):
    """Rivet field on the roadside face, only where a driver can see it."""
    s,n,y = node(k,high,side)
    f = top if high else bottom
    slope = (f(k+1)-f(k-1))/(2*PANEL)
    way = -1 if high else 1
    for row in range(6):
        d = -.36+row*.3
        half = a-.12 if d<.45 else a-.12-(a*.5)*(d-.45)/(2*b-.95)
        if d > 2*b-.62 or half < .1:
            break
        count = int(half/.17)
        for i in range(-count,count+1):
            x = i*half/max(1,count)
            u,v = s+x,y+x*slope+way*d
            pts = [(u+p,n-side*.424,v+q) for p,q in ((-.035,0),(0,-.035),(.035,0),(0,.035))]
            part.quad("Steel shade", *(pts if side>0 else pts[::-1]))


def trusses():
    chord = Steel(2,"Upper and lower chords")
    posts = Steel(2,"Main posts at principal nodes")
    braces = Steel(2,"Principal diagonals")
    minor = Steel(2,"Mid Intermediate posts and subdiagonals")
    plates = Steel(2,"Mid Gusset plates")
    holes = Steel(2,"Near Perforated cover plates")
    heads = Steel(2,"Near Rivet fields beside the roadway")
    for side in SIDES:
        n = side*PLANE
        for f,d in ((top,1.),(bottom,1.05)):
            chord.sweep("Steel", [(station(k),f(k)) for k in NODES], box(n,0,.8,d), True)
        for k in NODES:
            s,a,b = station(k),bottom(k),top(k)
            major = k in (0,32)
            principal = k%2 == 0
            part = posts if principal else minor
            wide = 1.2 if major else .72 if principal else .52
            part.member("Steel", (s,n,a),(s,n,b), .74 if major else .64, wide)
            perforate(holes, (s,n,a),(s,n,b), wide, road(s)-1)
            if major or k%4 == 0 and 0<k<32:
                gusset(plates,k,False,side,1.9,1.35)
            else:
                gusset(plates,k,False,side,1.25 if principal else .85,.95 if principal else .75)
            size = (1.7,1.2) if major else (1.3,.95) if principal else (.8,.7)
            gusset(plates,k,True,side,*size)
            if -7<=k<=3 or 29<=k<=39:
                rivets(heads,k,True,side,*size)
        for half in (-1,1):
            for a,b in web(half):
                p,q = node(*a,side),node(*b,side)
                double = abs(a[0]-b[0]) == 2
                depth = .86 if double else .72
                braces.member("Steel", p,q, .64, depth)
                perforate(holes, p,q, depth, road((p[0]+q[0])/2)-3)
                if double:
                    # Subdiagonal from midlength to the foot below the upper node.
                    foot = a[0] if a[1] else b[0]
                    mid = tuple((x+y)/2 for x,y in zip(p,q))
                    minor.member("Steel", mid, node(foot,False,side), .5,.5)
    for part in (chord,posts,braces,minor,plates,holes,heads):
        part.finish()


def across(part, color, k, y, w=.42, d=.5, s=None):
    s = station(k) if s is None else s
    part.member(color, (s,-PLANE,y),(s,PLANE,y), w,d, (1,0,0))


def bracing():
    upper = Steel(3,"Mid Upper lateral system")
    lower = Steel(3,"Mid Lower lateral system")
    sway = Steel(3,"Mid Sway frames below the deck")
    portal = Steel(3,"Mid Portals above the roadway")
    holes = Steel(3,"Near Portal access holes")
    for k in range(0,33):
        across(upper,"Steel",k,top(k)-.1)
        if k < 32:
            for side in SIDES:
                upper.member("Steel", (station(k),-side*PLANE,top(k)-.1),
                             (station(k+1),side*PLANE,top(k+1)-.1), .34,.34, (1,0,0))
    for k in NODES:
        y,deck = bottom(k),road(station(k))
        clear = y<deck-2.4 or y>deck+6.4
        if clear:
            across(lower,"Steel shade",k,y)
        if k < 48:
            z,grade = bottom(k+1),road(station(k+1))
            if clear and (z<deck-2.4 or z>grade+6.4) and (y<deck)==(z<grade):
                # K pattern opening toward midspan.
                a,b = (k,k+1) if k<16 else (k+1,k)
                for side in SIDES:
                    lower.member("Steel shade", (station(a),0,bottom(a)),
                                 (station(b),side*PLANE,bottom(b)), .4,.36, (1,0,0))
        room = deck-3.-y
        s = station(k)
        if room > 4:
            mid = y+room*.5
            across(sway,"Steel shade",k,mid,.32,.36)
            for side in SIDES:
                sway.member("Steel shade", (s,side*PLANE,y+room),(s,0,mid), .3,.3, (1,0,0))
                sway.member("Steel shade", (s,0,mid),(s,side*PLANE,y+.3), .3,.3, (1,0,0))
    for k in range(0,33,2):
        s,deck = station(k),road(station(k))
        foot = max(bottom(k), deck+6.6)
        head = top(k)-.1
        if foot > bottom(k)+1:
            across(portal,"Steel",k,foot,.4,.6)
        for side in SIDES:
            portal.member("Steel", (s,-side*PLANE,foot),(s,side*PLANE,head), .32,.32, (1,0,0))
        if k in (0,2,4,28,30,32):
            # Curved knees below the strut frame the traffic envelope.
            for side in SIDES:
                arc = [(s,side*(PLANE-.3-2.6*(1-cos(a))),foot-2.6*(1-sin(a)))
                       for a in (0,pi/8,pi/4,3*pi/8,pi/2)]
                for p,q in zip(arc,arc[1:]):
                    portal.member("Steel", p,q, .4,.34, (1,0,0))
                # Solid haunch between the post, the strut and the curve.
                corner = (s,side*(PLANE-.2),foot+.1)
                for face in SIDES:
                    x = s+face*.14
                    for p,q in zip(arc,arc[1:]):
                        tri = [(x,*corner[1:]),(x,*p[1:]),(x,*q[1:])]
                        portal.quad("Steel light", *(tri if side*face<0 else tri[::-1]))
            punch(holes,(s,-PLANE+2.4,foot),(s,PLANE-2.4,foot),.4)
            for side in SIDES:
                punch(holes,(s,-side*PLANE,foot),(s,side*PLANE,head),.32)
    for part in (upper,lower,sway,portal,holes):
        part.finish()


def grade(a, b, lift=0., step=12.):
    """Straight grades need few stations, the crest needs regular ones."""
    marks = {a,b}
    s = a
    while s < b:
        if 470 < s < 990:
            marks.add(s)
        s += step
    marks |= {m for m in (470.,CHAIN[len(_ways[863696429]["points"])-1],990.) if a<m<b}
    return [(s,road(s)+lift) for s in sorted(marks)]


def slab():
    """Concrete below the drawn asphalt. The exported model then has a deck of its
    own, 0.36 m under the road surface that the viewer supplies."""
    part = Steel(4,"Structural deck slab")
    part.sweep("Gutter", grade(.3,RUN-.3), box(0,-.52,11.,.32), True)
    part.finish()


def floor():
    beams = Steel(4,"Mid Floor beams between the main trusses")
    lines = Steel(4,"Mid Longitudinal stringers")
    pipes = Steel(4,"Near Service pipes and inspection rails")
    for k in NODES:
        s = station(k)
        y = road(s)-SLAB
        ring = [(-PLANE,-1.),(-5.2,-2.),(5.2,-2.),(PLANE,-1.),(PLANE,-.02),(-PLANE,-.02)]
        a = [(s-.2,n,y+h) for n,h in ring]
        b = [(s+.2,n,y+h) for n,h in ring]
        for i in range(6):
            j = (i+1)%6
            beams.quad("Underside", a[i],a[j],b[j],b[i])
        beams.quad("Underside", *a[::-1])
        beams.quad("Underside", *b)
    a,b = station(-16),station(48)
    for n in (-5.4,-2.7,0,2.7,5.4):
        lines.sweep(["Underside","Underside",None,"Underside"], grade(a,b,-SLAB), box(n,-.45,.34,.9))
    for n,h,w in ((-3.6,-2.75,.42),(-2.9,-2.75,.3),(2.2,-2.9,.12),(3.4,-2.9,.12)):
        pipes.sweep("Bearing", grade(a,b,-SLAB), box(n,h,w,w))
    for part in (beams,lines,pipes):
        part.finish()


def suspended():
    girder = Steel(5,"Edge girders of the suspended deck")
    cable = Steel(5,"Mid Paired suspenders")
    socket = Steel(5,"Near Suspender sockets and node lights")
    run = grade(station(4),station(28),-1.2)
    for side in SIDES:
        n = side*PLANE
        girder.sweep("Steel light", run, box(n,0,.6,2.), True)
        for k in range(5,28):
            s = station(k)
            low = road(s)-.25
            for shift in (-.21,.21):
                cable.member("Cable", (s+shift,n,low),(s+shift,n,bottom(k)-.4), .085,.085)
            socket.member("Steel light", (s,n,low-.1),(s,n,low+1.05), .5,.7, ends=True)
            socket.member("Steel light", (s,n,bottom(k)-1.25),(s,n,bottom(k)-.5), .42,.62, ends=True)
            for shift in (-.55,.55):
                socket.member("Bearing", (s+shift,n+side*.75,bottom(k)-.72),
                              (s+shift+.32,n+side*.95,bottom(k)-.95), .26,.26, ends=True)
            socket.member("Bearing", (s-.75,n+side*.6,bottom(k)-.62),(s+.9,n+side*.6,bottom(k)-.62), .07,.07)
    for part in (girder,cable,socket):
        part.finish()


# Approach trusses sit inside the piers, below the overhanging deck.
WEST_SPANS = [PIERS["W2"]-SPAN*i for i in range(4)][::-1]
EAST_SPANS = [PIERS["E2"]+SPAN*i for i in range(3)]
ABUTMENT = 1666.
SHORT = [EAST_SPANS[-1]+(ABUTMENT-EAST_SPANS[-1])*i/6 for i in range(7)]


def approaches():
    chord = Steel(6,"Approach truss chords")
    webs = Steel(6,"Approach truss diagonals")
    posts = Steel(6,"Mid Approach truss posts")
    frames = Steel(6,"Mid Approach bracing")
    beams = Steel(6,"Mid Approach floor beams and brackets")
    lines = Steel(6,"Mid Approach stringers")
    girder = Steel(6,"Short east girders")
    ribs = Steel(6,"Near Girder stiffeners")
    for spans,anchor in ((WEST_SPANS,bottom(-16)-road(station(-16))),
                         (EAST_SPANS,bottom(48)-road(station(48)))):
        a,b = spans[0],spans[-1]
        count = 16*(len(spans)-1)
        rows = [a+(b-a)*i/count for i in range(count+1)]
        high = [road(s)-2.25 for s in rows]
        low = [road(s)+anchor for s in rows]
        for side in SIDES:
            n = side*INNER
            chord.sweep("Steel shade", [(rows[0],high[0]),(rows[-1],high[-1])], box(n,0,.5,.7), True)
            chord.sweep("Steel shade", [(rows[0],low[0]),(rows[-1],low[-1])], box(n,0,.5,.75), True)
            for i,s in enumerate(rows):
                posts.member("Steel shade", (s,n,low[i]),(s,n,high[i]), .44,.4)
                if i < count:
                    p,q = (low,high) if i%2==0 else (high,low)
                    webs.member("Steel shade", (s,n,p[i]),(rows[i+1],n,q[i+1]), .44,.5)
        for i,s in enumerate(rows):
            y,z = low[i],high[i]
            mid = (y+z)/2
            frames.member("Steel shade", (s,-INNER,y),(s,INNER,y), .28,.3, (1,0,0))
            if i%2 == 0:
                frames.member("Steel shade", (s,-INNER,mid),(s,INNER,mid), .26,.26, (1,0,0))
                for side in SIDES:
                    frames.member("Steel shade", (s,side*INNER,z-.4),(s,0,mid), .22,.22, (1,0,0))
                    frames.member("Steel shade", (s,0,mid),(s,side*INNER,y+.3), .22,.22, (1,0,0))
            if i < count:
                for side in SIDES:
                    frames.member("Steel shade", (s,-side*INNER,y),(rows[i+1],side*INNER,low[i+1]), .24,.24, (1,0,0))
            bracket(beams, s)
        for n in (-5.6,-3.,0,3.,5.6):
            lines.sweep(["Underside","Underside",None,"Underside"],
                        grade(a,b,-SLAB), box(n,-.38,.3,.76))
    # Trees hide this stretch in the photographs that frame it. Plain girders
    # fill the published total length. They are not an observed form.
    a,b = SHORT[0],SHORT[-1]
    for n in (-5.2,-1.75,1.75,5.2):
        girder.sweep(["Steel shade","Steel shade",None,"Steel shade"], grade(a,b,-SLAB), box(n,-1.2,.5,2.4), False)
    for s,t in zip(SHORT,SHORT[1:]):
        for i in range(1,9):
            x = s+(t-s)*i/9
            y = road(x)-SLAB
            for side in SIDES:
                ribs.member("Steel shade", (x,side*5.52,y-2.35),(x,side*5.52,y-.05), .14,.09)
    for part in (chord,webs,posts,frames,beams,lines,girder,ribs):
        part.finish()


def bracket(part, s):
    y = road(s)-SLAB
    ring = [(-7.7,-.35),(-INNER,-1.2),(INNER,-1.2),(7.7,-.35),(7.7,-.02),(-7.7,-.02)]
    a = [(s-.16,n,y+h) for n,h in ring]
    b = [(s+.16,n,y+h) for n,h in ring]
    for i in range(6):
        j = (i+1)%6
        part.quad("Underside", a[i],a[j],b[j],b[i])
    part.quad("Underside", *a[::-1])
    part.quad("Underside", *b)


SHORT_PIERS = ("E5","E6","E7","E8","E9")


def piers():
    body = Steel(1,"Tapered pier columns and cross beams")
    stain = Steel(1,"Mid Weathering on the channel piers")
    shoes = Steel(1,"Mid Bearings below the trusses")
    deck = Steel(1,"Near Navigation light platforms")
    ends = Steel(1,"Concrete abutments")
    rows = [("W1",WEST,bottom(0)-2.5,PLANE,3.3,4.8,5.),("E1",PIERS["E1"],bottom(32)-2.5,PLANE,3.3,4.8,5.),
            ("W2",PIERS["W2"],bottom(-16)-1.5,PLANE,2.9,4.3,4.4),("E2",PIERS["E2"],bottom(48)-1.5,PLANE,2.9,4.3,4.4)]
    west,east = (bottom(k)-road(station(k))-1.4 for k in (-16,48))
    rows += [(f"W{4-i}",s,road(s)+west,INNER,2.2,3.,2.7) for i,s in enumerate(WEST_SPANS[1:3])][::-1]
    rows += [(f"E{3+i}",s,road(s)+east,INNER,2.2,3.,2.7) for i,s in enumerate(EAST_SPANS[1:])]
    rows += [(f"E{5+i}",s,road(s)-SLAB-2.75,INNER,2.,2.4,1.6) for i,s in enumerate(SHORT[1:-1])]
    for name,s,head,n,w,l,beam in rows:
        wide = n == PLANE
        foot = head-GROUND
        grow = lambda y: 2*(head-y)/(80 if wide else 60)
        cuts = [(GROUND,l+grow(GROUND),w+grow(GROUND),"Tide" if wide else "Pier")]
        if wide:
            cuts.append((2.4,l+grow(2.4),w+grow(2.4)))
        cuts += [(head-.6,l,w),(head-.6,l+.3,w+.3,"Pier cap"),(head,l+.3,w+.3)]
        for side in SIDES:
            body.column("Pier", s, side*n, cuts)
            shoe = n if wide else INNER
            gap = {"W1":2.5,"E1":2.5}.get(name, 1.5 if wide else 1.4)
            if name in SHORT_PIERS:
                for n0 in (1.75,5.2):
                    shoes.column("Bearing", s, side*n0, [(head-.02,.9,.5),(head+.35,.7,.45)], .1)
            else:
                shoes.column("Bearing", s, side*shoe, [(head,1.9,1.5),(head+gap*.35,1.5,1.2),(head+gap,.55,.7)], .1)
            if name == "E4":
                # Estimated bent that carries the first plain girders beside the truss.
                seat = road(s+1.)-SLAB-2.4
                shoes.member("Steel shade", (s+1.,side*INNER,head-.02),(s+1.,side*INNER,seat-.6), .6,.6)
                if side > 0:
                    shoes.member("Steel shade", (s+1.,-5.6,seat-.3),(s+1.,5.6,seat-.3), .7,.6, (1,0,0), True)
            if wide:
                # Rain streaks below the bearings on the outer faces.
                for shift,half,drop in ((-1.1,.28,.72),(.15,.2,.5),(1.2,.34,.88)):
                    y = head-.7-(head-3)*drop
                    outer = lambda z: side*(n+(w+grow(z))/2+.03)
                    pts = [(s+shift-half,outer(y),y),(s+shift+half,outer(y),y),
                           (s+shift+half,outer(head-.7),head-.7),(s+shift-half,outer(head-.7),head-.7)]
                    stain.quad("Pier stain", *(pts if side<0 else pts[::-1]))
        # The cross beam is set back from both column faces.
        body.member("Pier cap", (s,-n+w/2-.4,head-beam/2),(s,n-w/2+.4,head-beam/2), l*.72,beam, (1,0,0))
        if wide:
            for way in SIDES:
                platform(deck, s+way*(l/2+.15), way, head)
    for s,t,low in ((3.,12.4,24.),(ABUTMENT-.4,ABUTMENT+7.6,22.)):
        y = min(road(s),road(t))-SLAB-.02
        ring = [(s,-8),(t,-8),(t,8),(s,8)]
        a,b = [(*p,low) for p in ring],[(*p,y) for p in ring]
        for i in range(4):
            j = (i+1)%4
            ends.quad("Pier", a[i],a[j],b[j],b[i])
        ends.quad("Pier", *a[::-1])
        ends.quad("Pier cap", *b)
    for part in (body,stain,shoes,deck,ends):
        part.finish()


def platform(part, s, way, y):
    """Bracketed gallery carrying the canal floodlights at a pier head."""
    reach = s+way*2.1
    a,b = sorted((s,reach))
    for lo,hi in ((-PLANE-1.9,-PLANE+1.9),(PLANE-1.9,PLANE+1.9)):
        for n in (lo,(lo+hi)/2,hi):
            part.member("Steel light", (s,n,y-.05),(reach,n,y-.05), .1,.14, (0,1,0), True)
            part.member("Steel light", (s,n,y-1.3),(reach,n,y-.12), .1,.1, (0,1,0))
        for x in (s+way*.7,s+way*1.4,reach):
            part.member("Steel light", (x,lo,y),(x,hi,y), .12,.1, (1,0,0), True)
        for h in (.55,1.1):
            part.member("Steel light", (reach,lo,y+h),(reach,hi,y+h), .05,.05, (1,0,0), True)
        for n in (lo,(lo+hi)/2,hi):
            part.member("Steel light", (reach,n,y),(reach,n,y+1.1), .06,.06)
        for n in (lo+.6,(lo+hi)/2,hi-.6):
            part.member("Bearing", (reach-way*.1,n,y+1.15),(reach+way*.35,n,y+1.0), .42,.36, (0,1,0), True)


OUTER = 8.02
CURVED = (PIERS["W2"], PIERS["E2"])  # Straight fence between, curved outside


def parapets():
    wall = Steel(7,"Kerbs, walls and deck fascias")
    tubes = Steel(7,"Mid Double tube railings")
    posts = Steel(7,"Near Railing posts")
    fence = Steel(7,"Near Security fence posts")
    wires = Steel(7,"Mid Security fence rails")
    lamps = Steel(7,"Mid Roadway lights")
    rope = Steel(7,"Near Chord walkway handlines")
    first,last = .3,RUN-.3        # The whole mapped deck, past both abutments
    run = grade(first,last)
    section = [(5.5,-.3),(6.75,-SLAB),(OUTER,-SLAB),(OUTER,.1),(7.5,.1),(7.5,.62),(7.2,.62),(7.2,.12),(6.1,.12),(6.1,-.02),(5.5,-.02)]
    shades = [None,"Soffit","Fascia","Kerb","Parapet","Parapet","Parapet","Kerb","Kerb","Gutter",None]
    for side in SIDES:
        if side > 0:
            wall.sweep(shades,run,section)
        else:
            wall.sweep([shades[(9-i)%11] for i in range(11)],run,flip(section))
        for h,d in ((1.12,.17),(.86,.12)):
            tubes.sweep("Tube",run,[(side*7.35+d/2*cos(a),h+d/2*sin(a)) for a in (i*pi/3 for i in range(6))])
        count = round((last-first)/2.9)
        for i in range(count+1):
            s = first+.2+(last-first-.4)*i/count
            y = road(s)
            posts.member("Rail post", (s,side*7.42,y+.6),(s,side*7.36,y+1.2), .1,.22, (1,0,0), "far")
        count = round((last-first)/2.44)
        for i in range(count+1):
            s = first+.2+(last-first-.4)*i/count
            y = road(s)
            path = [(7.72,.1),(7.72,2.95)] if CURVED[0]<=s<=CURVED[1] else [(7.72,.1),(7.72,2.1),(7.3,3.05)]
            for (n,h),(m,g) in zip(path,path[1:]):
                fence.member("Fence", (s,side*n,y+h),(s,side*m,y+g), .065,.065, (1,0,0))
        for lo,hi,curve in ((first,CURVED[0],True),(*CURVED,False),(CURVED[1],last,True)):
            for n,h in ((7.72,.22),(7.72,1.15),(7.72,2.05),(7.3 if curve else 7.72,3.05 if curve else 2.95)):
                wires.sweep("Fence",grade(lo,hi),box(side*n,h,.05,.05))
        for i in range(34):
            s = 36.+48.*i
            if i%2 == (side>0) and not 545<s<870:
                lamp(lamps,s,side)
    for s,side in ((580.,1),(655.,-1),(730.,1),(805.,-1)):
        lamp(lamps,s,side)
    for side in SIDES:
        for a,b in ((-6,13),(19,38)):
            for k in range(a,b):
                p,q = node(k,True,side),node(k+1,True,side)
                for i in range(3):
                    f = i/3
                    c = [x+(y-x)*f for x,y in zip(p,q)]
                    rope.member("Fence", (c[0],c[1],c[2]+.45),(c[0],c[1],c[2]+1.3), .04,.04)
                rope.member("Fence", (p[0],p[1],p[2]+1.28),(q[0],q[1],q[2]+1.28), .03,.03)
    for part in (wall,tubes,posts,fence,wires,lamps,rope):
        part.finish()


def lamp(part, s, side):
    y = road(s)
    n = side*7.6
    part.member("Lamp pole", (s,n,y+.1),(s,n,y+5.), .2,.2, (1,0,0))
    part.member("Lamp pole", (s,n,y+5.),(s,n,y+9.), .14,.14, (1,0,0))
    arc = [(s,n,y+9.),(s,n-side*.5,y+9.7),(s,n-side*1.5,y+9.95),(s,n-side*2.4,y+9.95)]
    for p,q in zip(arc,arc[1:]):
        part.member("Lamp pole", p,q, .1,.1, (1,0,0))
    part.member("Lamp pole", (s,n-side*2.1,y+9.98),(s,n-side*2.9,y+9.98), .34,.14, (1,0,0), True)
    part.member("Lens", (s,n-side*2.2,y+9.89),(s,n-side*2.8,y+9.89), .24,.05, (1,0,0), True)


def model():
    piers()
    trusses()
    bracing()
    slab()
    floor()
    suspended()
    approaches()
    parapets()


SITES[SITE] = {
    "title": "Puente de las Américas", "origin": (X0,Z0), "angle": 0., "heightM": CROWN-GROUND,
    "heightBasis": "Published 117 m crown above the sea, node heights solved from photographs",
    "parent": "w147612377", "footprints": {"w147612377": {"v": 23, "t": {}}},
}

if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
