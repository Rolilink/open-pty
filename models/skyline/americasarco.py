# SPDX-License-Identifier: GPL-3.0-or-later
# 2027-01-01: revised walk protection, approach lamps, steel and footing relief.
"""Puente de las Américas | Z2 #1580 | original artwork CC BY 4.0.

Run with bpy 5.3.1 from the project root. Uses point's Blender host and
four-finish exporter only. Plan © OpenStreetMap contributors, ODbL 1.0.
See americasarco.sources.json for evidence and the project terrain notices.
The two under-span views constrain the profile and depth. The ten road
views inform the transverse portals, suspension rods, screens and lamps.
All structural dimensions and panel counts are visual estimates.
"""
from bisect import bisect_right
from math import ceil
import json
import os
from pathlib import Path

import bpy
from mathutils import Vector
import point as kit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
X, Z = -4939.12, 2960.62
BASE = -1.5  # illustrative embedment below scene zero
SIDES = (-1, 1)  # south, north in Blender's east/north frame
COLLECTIONS = (
    "Concrete bents and rocker seats", "Floor beams and stringers",
    "Approach trusses", "Cantilevers and suspended arch",
    "Wind lattice and through portals", "Hangers and sockets",
    "Lights and perimeter screens",
)
PALETTE = {
    "Pier": ("Concrete", "998977"), "Chamfer": ("Concrete", "b0a18b"),
    "Head": ("Concrete", "a89c88"), "Foot": ("Concrete", "817969"),
    "Rocker": ("Metal", "454f52"), "Soffit": ("Metal", "536063"),
    "Web": ("Metal", "859190"), "Tie": ("Metal", "738080"),
    "Cable": ("Metal", "8d9590"), "Wire": ("Metal", "727b79"),
    "Aluminium": ("Metal", "bac2c0"), "Socket": ("Metal", "696f6e"),
    "Zinc": ("Paint", "b6bbb4"), "Pearl": ("Paint", "d2d1c6"),
    "Edge": ("Paint", "e0dfd2"), "Plate": ("Paint", "9fa8a4"),
    "Lens": ("Glass", "fff2ce"),
}

# Columns: station from road crown, estimated depth to bottom node,
# minimum local filtered surface, number of panels to the following bent.
# Terrain contacts: modified Copernicus WorldDEM-30 (see SOURCES.md).
# Min of nearest 5 m grid samples at s + (-3,0,3), both sides at offsets
# 5,8,10,12 m. Floor to decimetres. Embed 1.5 m for slope and water.
# The long final truss keeps w623106687, w1491022810 and w180437267 open.
BENTS = (
    (-692, 4.5, 27.1, 8), (-614, 11.5, 5.1, 8), (-527, 13, 0, 8),
    (-440, 14, 0, 8), (-352, 15, 0, 16), (-176, 32, 0, 32),
    (176, 32, 0, 16), (352, 15, .8, 9), (450, 14, 8.2, 9),
    (548, 13, 12, 9), (645, 11.8, 11.9, 16), (810, 6.2, 19.9, 5),
    (850, 3.2, 25.8, 0),
)
SILLS = ((-708,30.9), (895,27.9))  # same terrain sample rule as the bents


def active():
    kit.active()
    marker = os.getenv("OPEN_PTY_PAUSE")
    if marker and Path(marker).exists():
        raise SystemExit("Project pause")


def lerp(a, b, t):
    return a + (b-a)*t


class Axis:
    """Piecewise linear XYZ in metres. Index by horizontal arc length."""
    def __init__(self, points):
        self.points = [Vector((x-X, Z-z, h-BASE)) for x,h,z in points]
        self.stations = [0.]
        for p,q in zip(self.points, self.points[1:]):
            self.stations.append(self.stations[-1] + (q-p).xy.length)
        crown = self.stations[max(range(len(points)), key=lambda i: points[i][1])]
        self.stations = [s-crown for s in self.stations]

    def at(self, s, left=0, lift=0):
        i = max(0, min(len(self.points)-2, bisect_right(self.stations, s)-1))
        p, q = self.points[i:i+2]
        a, b = self.stations[i:i+2]
        return p.lerp(q, (s-a)/(b-a)) + Vector(((p.y-q.y)*left/(b-a),
                                                (q.x-p.x)*left/(b-a), lift))


def align():
    data = json.loads((ROOT/"public/decks.json").read_text())
    ids = (863696429, 147612377, 1294803418, 1294803421)
    ways = {r["id"]: r for r in data["ways"] if r["id"] in ids}
    assert [ways[k]["width"] for k in ids] == [13.5, 13.5, 2, 2]
    west,east,south,north = [ways[k]["points"] for k in ids]
    assert west[-1] == east[-1]
    axis = Axis(west + east[-2::-1])
    assert abs(axis.at(0).z + BASE - 67) < .001
    return axis, {-1: Axis(south[::-1]), 1: Axis(north[::-1])}


class Assembly:
    """Sweep closed sections and thin plates in the four double-sided finishes."""
    def __init__(self, collection, name):
        self.name, self.collection = name, collection
        self.vertices, self.faces, self.colors = [], [], []

    def sweep(self, color, rings, sides=()):
        n = len(rings[0])
        start = len(self.vertices)
        self.faces.append(tuple(reversed(range(start, start+n))))
        self.colors.append(color)
        for j,ring in enumerate(rings):
            k = len(self.vertices)
            self.vertices.extend(ring)
            if j:
                for i in range(n):
                    a, b = k+i, k+(i+1)%n
                    self.faces.append((a-n, b-n, b, a))
                    self.colors.append(sides[i] if sides else color)
        self.faces.append(tuple(range(k, k+n)))
        self.colors.append(color)

    def beam(self, color, path, width, depth=None, edge=None):
        # Cross sections normal to the member. Bisect internal joints so
        # chord flanges turn continuously without exposed segment end caps.
        tangents = [(b-a).normalized() for a,b in zip(path, path[1:])]
        if abs(tangents[0].z)<.98:
            up = Vector((0,0,1))
        else:
            # Keep upright faces parallel to the rib, including the
            # recessed channels between the flanges of the web posts.
            up = (road.at(1)-road.at(0)).xy.to_3d()
        rings = []
        for i,p in enumerate(path):
            t = (tangents[max(0,i-1)] + tangents[min(i,len(tangents)-1)]).normalized()
            x = up.cross(t).normalized() * (width/2)
            y = t.cross(x).normalized() * ((depth or width)/2)
            rings.append((p-x-y, p+x-y, p+x+y, p-x+y))
        self.sweep(color, rings, (edge,color,edge,color) if edge else ())

    def strip(self, color, path, across):
        # One quad per span for sheet steel or wire seen from either side.
        half = across * .5
        for i,p in enumerate(path):
            k = len(self.vertices)
            self.vertices.extend((p-half,p+half))
            if i:
                self.faces.append((k-2,k-1,k+1,k))
                self.colors.append(color)

    def finish(self):
        if not self.faces:
            return
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        slots = {}
        mesh.polygons.foreach_set("material_index",
                                  [slots.setdefault(c,len(slots)) for c in self.colors])
        for c in slots:
            mesh.materials.append(kit.MATS[c])
        mesh.update()
        assert not mesh.validate(), self.name
        obj = bpy.data.objects.new(self.name, mesh)
        kit.COLS[self.collection].objects.link(obj)


def raised(p, dz):
    return p + Vector((0,0,dz))


def spacing(s):
    # Spread the ribs clear of both walkway envelopes before they rise.
    return 7.25 + 2.55*min(1, max(0, (440-abs(s))/154))


def node(s, side, upper):
    """Parabolic ribs meet over the bearings, then sweep into deck trusses."""
    a = abs(s)
    p = road.at(s, side*spacing(s))
    if a <= 176:
        spring = road.at(176 if s>=0 else -176).z + (15.5 if upper else -32)
        p.z = lerp((116 if upper else 98)-BASE, spring, (a/176)**2)
    elif upper:
        p.z += -1.35 + 16.85*max(0,(286-a)/110)**2.6
    elif a <= 352:
        p.z -= 15 + 17*((352-a)/176)**2.5
    else:
        for (l,d,*_), (r,e,*_) in zip(BENTS, BENTS[1:]):
            if l<=s<=r:
                p.z -= lerp(d,e,(s-l)/(r-l))
                break
    return p


def piers():
    sills = Assembly(1, "Bank abutments under approach girders")
    for s,ground in SILLS:
        bottom = ground-road.at(s).z
        top = -1.79
        sills.beam("Pier", [road.at(s,d*8.12,(top+bottom)/2) for d in SIDES],
                   2.7,top-bottom)
    sills.finish()
    for s,_,ground,_ in BENTS:
        key = f"{s:+d} m"
        main = abs(s)==176
        shaft = Assembly(1, "Twin tapered shafts "+key)
        caps = Assembly(1, "Transom and bearings "+key)
        shoes = Assembly(1, "Mid Bearing plinths "+key)
        half = spacing(s)
        h = node(s,1,False).z-road.at(s).z
        head = h-1.48
        size = 1. if main else .78 if abs(s)<=352 else .46 if s==850 else .61
        for side in SIDES:
            d = side*half

            def level(z, length, width):
                # Level each octagonal ring despite the local road gradient.
                a, b = length*size/2, width*size/2
                c = min(a,b)*.24
                ring = [road.at(s+x,d+y,z) for x,y in (
                    (-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),
                    (a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c))]
                for p in ring:
                    p.z = road.at(s).z + z
                return ring

            base = ground - road.at(s).z
            shaft.sweep("Pier", [level(base, 6.7,5.3),level(head-.12, 5.1,4.25)],
                        ("Pier","Chamfer")*4)
            if main:
                # 28033411 and 51970144: exposed shoulder at the waterline.
                # Estimate a stepped cap inside the existing contact footprint.
                shaft.sweep("Foot", [level(base, 8.2,6.5),level(base+1.98, 8.2,6.5),
                                     level(base+2.12, 7.95,6.3)])
                shoes.sweep("Chamfer", [level(base+2.1, 7.6,6.05),
                                         level(base+2.65, 7.6,6.05),
                                         level(base+2.79, 7.25,5.8)])
            else:
                shaft.sweep("Foot", [level(base, 8.2,6.5),level(base+2.05, 8.2,6.5),
                                     level(base+2.4, 7.4,5.9)])
            caps.beam("Rocker", [road.at(s,d,head-.03),road.at(s,d,h-.31)], 1.48,1.6)
            for dz, width in ((head+.14,2.3),(h-.58,1.98)):
                shoes.beam("Plate", [road.at(s,d,dz-.13),road.at(s,d,dz+.13)], width,2.16)
        caps.beam("Head", [road.at(s,d*(half+2.6*size),head-1.82*size)
                           for d in SIDES], 4.95*size, 3.64*size)
        for part in shaft,caps,shoes:
            part.finish()


def divide(a, b, n):
    return [lerp(a,b,i/n) for i in range(n)] + [b]


def panel_grid():
    grid = []
    for (a,_,_,n),(b,*_) in zip(BENTS,BENTS[1:]):
        grid.extend(divide(a,b,n)[:-1])
    return grid + [BENTS[-1][0]]


def floor_system(grid):
    # Only bearing steel below the existing slab and walks. The shallow
    # terminal girders disappear into the estimated approach embankments.
    west,east = road.stations[0],road.stations[-1]
    spans = divide(west+.5, grid[0], 4)[:-1]+grid+divide(grid[-1],east-.5,10)[1:]
    beams = Assembly(2, "Transverse floor beams")
    stringers = Assembly(2, "Longitudinal plate girders")
    edges = Assembly(2, "Walk edge bearers")
    seats = Assembly(2, "Mid Cantilever brackets")
    for s in spans:
        half = max(8.75,spacing(s)+.37)
        beams.beam("Tie", [road.at(s,d*half,-1.22) for d in SIDES], .52,1.12,"Web")
        if abs(s)<280:
            for d in SIDES:
                seats.beam("Web", [road.at(s,d*6.33,-1.96),road.at(s,d*9.68,-1.04)],.32,.34)
    for d in SIDES:
        walk = walks[d]
        for offset in (2.21,6.36):
            stringers.beam("Soffit", [road.at(s,d*offset,-1.32) for s in spans],
                            .52,1.34,"Tie")
        edges.beam("Web", [walk.at(s,d*.91,-.59) for s in spans], .48,.73,"Zinc")
    for part in beams,stringers,edges,seats:
        part.finish()


def open_section(web, lips, a, b, side, width, depth):
    # 51970144, americavista-0. Fold the flanges back towards a recessed
    # web. Section depths and the brighter exposed edges are estimates.
    axis = (b-a).normalized()
    normal = axis.cross(side).normalized()
    across = normal.cross(axis).normalized()
    if depth>=.65:
        # The central web on the larger arch diagonals has real gaps. Two
        # continuous edges and short battens reveal the sky between them.
        for sign in SIDES:
            h = normal*(sign*(depth-.15)/2)
            web.strip("Web", [a+h,b+h], normal*.15)
        count = max(2,round((b-a).length/1.65))
        for j in range(count+1):
            p = a.lerp(b,j/count)
            web.strip("Web", [p-axis*.29,p+axis*.29], normal*(depth-.30))
            if j%3==0:
                # A slight offset prevents the lap plate fighting the web.
                for sign in SIDES:
                    q = p + across*(sign*.034)
                    lips.strip("Plate", [q-axis*.095,q+axis*.095], normal*(depth-.025))
    else:
        web.strip("Web", [a,b], normal*depth)
    for sign in SIDES:
        p = normal*(sign*depth/2)
        web.strip("Zinc", [a+p,b+p], across*width)
        for edge in SIDES:
            q = p + across*(edge*width/2) - normal*(sign*.035)
            lips.strip("Pearl", [a+q,b+q], normal*.07)


def trusses(grid):
    for side,label in ((1,"north"),(-1,"south")):
        posts = Assembly(4, "Arch uprights "+label)
        fillets = Assembly(4, "Near Built-up post flanges "+label)
        plates = Assembly(4, "Mid Rib splices "+label)
        rods = Assembly(6, "Suspension rods "+label)
        sockets = Assembly(6, "Mid Hanger shoes "+label)
        for s in grid:
            bot,top = node(s,side,False),node(s,side,True)
            if abs(s)<=121:
                # Each rod picks up a projecting floor beam. Provide the
                # heavier sleeve and the attachment at the arch intrados.
                foot = road.at(s,side*spacing(s),-1.26)
                rods.beam("Cable",[foot,bot],.145)
                sockets.beam("Aluminium",[foot, raised(foot, min(2.84,bot.z-foot.z))],.43,.54)
                sockets.beam("Socket",[raised(bot,-.86),bot],.37)
            if abs(s)<=286:
                posts.beam("Web",[bot,top],.55,.62,"Pearl")
                for p in (bot,top):
                    plates.beam("Plate",[raised(p,-.72),raised(p,.58)],1.14,1.22)
                # Flanges stand proud of the darker centre, with short
                # transverse battens. Openings are suggested in relief.
                for sign in SIDES:
                    shift = road.at(s+sign*.30,side*spacing(s))-road.at(s,side*spacing(s))
                    fillets.beam("Edge",[bot+shift,top+shift],.78,.105)
                count = max(2,round((top.z-bot.z)/2.35))
                for j in range(1,count):
                    p = bot.lerp(top,j/count)
                    fillets.beam("Plate",[raised(p,-.125),raised(p,.125)],.755,.58)
        for part in posts,fillets,plates,rods,sockets:
            part.finish()

        for (a,_,_,n),(b,*_) in zip(BENTS,BENTS[1:]):
            arch = abs(a)<=352 and abs(b)<=352
            index = 4 if arch else 3
            key = f"{label} {a:+d} to {b:+d}"
            chords = Assembly(index,"Chords "+key)
            lattice = Assembly(index,"Web "+key)
            doubles = Assembly(index,"Mid Counterbracing "+key)
            lips = Assembly(index,"Near Flange returns and gussets "+key)
            length = divide(a,b,n)
            inner = min(range(n+1), key=lambda i: abs(length[i]))
            lo = [node(s,side,False) for s in length]
            hi = [node(s,side,True) for s in length]
            for path in lo,hi:
                chords.beam("Zinc" if arch else "Web",path,
                            1.05 if arch else .82, 1.2 if arch else .91,
                            "Pearl" if arch else "Zinc")
            for i,s in enumerate(length):
                across = road.at(s,1)-road.at(s)
                if abs(s)>286 and (i<n or s==grid[-1]):
                    open_section(lattice,lips,lo[i],hi[i],across,.55,.52)
                    if i==0 or i==n or i==n//2:
                        for p in (lo[i],hi[i]):
                            lips.beam("Plate",[raised(p,-.63),raised(p,.62)],.94,1.08,"Zinc")
                if i==n:
                    break
                j = i+1
                # Mirrored zigzags and secondary knee braces in the high
                # haunches. Nothing crosses between ribs at traffic level.
                # Number panels outward from the crown. The two diagonals
                # touching its lower node form a V in both side elevations.
                inside, outside = (j,i) if s<0 else (i,j)
                panel = abs(inside-inner)
                k,l = (inside,outside) if panel%2==0 else (outside,inside)
                if min(abs(s),abs(length[j]))>=121:
                    open_section(lattice,lips,lo[k],hi[l],across,
                                 .52 if arch else .42,.68 if arch else .47)
                else:
                    lattice.beam("Pearl",[lo[k],hi[l]],.52,.68,"Web")
                if max(hi[m].z-lo[m].z for m in (i,j))>27:
                    joint = lo[k].lerp(hi[l],.5)
                    doubles.beam("Zinc",[lo[l],joint],.38,.46)
                    doubles.beam("Zinc",[hi[k],joint],.39,.47)
                elif not arch and i in (0,n-1):
                    doubles.beam("Tie",[lo[l],hi[k]],.33,.37)
            for part in chords,lattice,doubles,lips:
                part.finish()


def transverse(grid):
    wind = Assembly(5, "Bottom wind lattice")
    returns = Assembly(5, "Mid Diagonal returns")
    ties = Assembly(5, "Cross girders at panel points")
    portals = Assembly(5, "Through arch portal frames")
    roof = Assembly(5, "Upper wind truss")
    trim = Assembly(5, "Mid Portal knees and splice plates")
    detail = Assembly(5, "Near Portal flange lips")
    for i,s in enumerate(grid):
        span = abs(s)
        low = [node(s,d,False) for d in SIDES]
        high = [node(s,d,True) for d in SIDES]
        # Leave a window where the intrados runs up past the road.
        if span>=143 or span<=99:
            ties.beam("Tie" if span>=143 else "Zinc",low,.48,.64,"Pearl")
        if span<=198:
            roof.beam("Pearl",high,.72,.81,"Edge")
            # From the driving line the portals read as repeated shallow
            # chevrons, swept up from each transverse lower tie.
            lower = low if span<=99 else [raised(p,-min(5.,p.z-road.at(s).z-6.9))
                                         for p in high]
            apex = raised(lower[0].lerp(lower[1],.5),4.4 if span<=187 else 1.1)
            if span>99:
                portals.beam("Zinc",lower,.57,.66,"Pearl")
            for foot in lower:
                portals.beam("Pearl",[foot,apex],.55,.58,"Zinc")
                # Recessed transverse eye plates and a narrow secondary
                # lattice at driving height. Keep the tested clearance.
                if span<=176:
                    x = (road.at(s+1)-road.at(s)).normalized()
                    seat = foot.lerp(apex,.48)
                    chord = foot.lerp(lower[0].lerp(lower[1],.5),.48)
                    detail.beam("Web",[chord,seat],.17,.16)
                    detail.beam("Zinc",[seat,lower[0].lerp(lower[1],.5)],.115,.14)
                    for sign in SIDES:
                        p = seat+x*(sign*.303)
                        detail.strip("Plate",[raised(p,-.34),raised(p,.34)],
                                     (apex-foot).normalized()*.52)
                trim.beam("Plate",[raised(foot,-.33),raised(foot,.75)],.95,.89)
            trim.beam("Plate",[raised(apex,-.5),raised(apex,.28)],.78,1.05)
            if span<=99:
                trim.beam("Zinc",[apex,high[0].lerp(high[1],.5)],.28)
                for end in high:
                    trim.beam("Web",[apex,end],.36,.41)
            # Thin lips above and below frame webs cast separate shadows.
            for sign in SIDES:
                detail.beam("Edge",[raised(p,sign*.29) for p in lower],.78,.083)
        if i==len(grid)-1:
            continue
        t = grid[i+1]
        d = 1 if i%2 else -1
        if max(span,abs(t))<=198:
            roof.beam("Zinc",[node(s,d,True),node(t,-d,True)],.48,.52)
            returns.beam("Web",[node(s,-d,True),node(t,d,True)],.32,.34)
        if max(span,abs(t))<=99 or min(span,abs(t))>=143:
            wind.beam("Tie",[node(s,d,False),node(t,-d,False)],.41,.47,"Web")
            returns.beam("Web",[node(s,-d,False),node(t,d,False)],.29,.31)
    for part in wind,returns,ties,portals,roof,trim,detail:
        part.finish()


def screens():
    for d,label in ((1,"north"),(-1,"south")):
        walk = walks[d]
        bows = Assembly(7,"Near Curved stanchions "+label)
        posts = Assembly(7,"Mid Screen standards "+label)
        barrier = Assembly(7,"Mid Edge plinth, upper guard and crown "+label)
        rails = Assembly(7,"Near Lower guard and screen rails "+label)
        mesh = Assembly(7,"Near Screen wires "+label)

        # americalado-2, americanorte-3, americacosta-1. The walk axes
        # overlap the roadway. Measure from each OUTER walk edge, with
        # the stacked tubes inboard of the screen but clear of the walk.
        def pt(s, offset, lift):
            return walk.at(s,d*(1+offset),lift)

        start, stop = walk.stations[0]+.55, walk.stations[-1]-.55
        # Follow the grade more closely at the crown and end transitions.
        knots = [start] + [s for i,s in enumerate(walk.stations) if start<s<stop
                           and (min(s-start,stop-s)<21 or
                                i % (4 if abs(s)<260 else 16)==0)] + [stop]

        def run(offset, h):
            return [pt(s,offset,h) for s in knots]

        barrier.beam("Foot",run(.17,-.04),.28,.66,"Head")
        barrier.beam("Soffit",run(.125,1.06),.18,.15,"Web")
        rails.beam("Rocker",run(.125,.54),.16,.125,"Tie")
        barrier.beam("Web",run(-.15,2.86),.075)
        # Estimated rib pitch. Only the final return reaches over the walk,
        # keeping the full width open through 2.63 m above the walk surface.
        stations = divide(start,stop,ceil((stop-start)/3.7))
        for i,s in enumerate(stations):
            part = posts if i%6==0 or s==stop else bows
            along = (walk.at(s+1)-walk.at(s)).xy.to_3d().normalized()
            out = (walk.at(s,d)-walk.at(s)).normalized()
            stem = [pt(s,.19,.18),pt(s,.19,1.1)]
            part.strip("Soffit",stem,out*.21)
            part.strip("Tie",[p-out*.085 for p in stem],along*.18)
            rib = [pt(s,.245,1.02),pt(s,.245,2.08),pt(s,.20,2.41),
                   pt(s,.135,2.62),pt(s,-.15,2.86)]
            part.strip("Aluminium",rib,out*.075)
            part.strip("Zinc",[p-out*.0375 for p in rib],along*.07)
            # A coarse open wire grid suggests the finer weave without
            # an opaque sheet or full box sections for individual wires.
            if i:
                for t in divide(stations[i-1],s,14 if abs(s)<245 else 8)[1:-1]:
                    mesh.strip("Wire",[pt(t,.21,1.06),pt(t,.21,2.41)],along*.022)
        for h in divide(1.06,2.41,14)[1:-1]:
            mesh.strip("Wire",run(.21,h),Vector((0,0,.018)))
        for offset,h in ((.21,2.41),(.135,2.62),(-.005,2.74)):
            rails.strip("Tie",run(offset,h),Vector((0,0,.038)))
        for part in bows,posts,barrier,rails,mesh:
            part.finish()


def lights():
    poles = Assembly(7,"Mid Swept lamp columns")
    fittings = Assembly(7,"Near Lamp pedestals and housings")
    # americas-0 and americanorte-0: staggered single arms with a swept
    # tip beyond the branch. Estimated pitch, stopping before the portals.
    for i,s in enumerate([*range(-707,-200,38), *range(213,940,38)]):
        d = 1 if i%2 else -1
        walk = walks[d]

        def lamp(offset,h):
            return walk.at(s,d*(1+offset),h)
        poles.beam("Pearl",[lamp(.32,.12),lamp(.34,3.5),lamp(.12,6.2),
                            lamp(-.35,8.55),lamp(-.93,10.35),lamp(-1.66,12.02)],.19,edge="Edge")
        poles.beam("Aluminium",[lamp(-.93,10.35),lamp(-3.23,10.79)],.15)
        poles.beam("Rocker",[lamp(-2.96,10.79),lamp(-3.92,10.79)],.44,.235)
        fittings.beam("Plate",[lamp(.27,-.43),lamp(.27,.68)],.39)
        fittings.beam("Lens",[lamp(-3.07,10.65),lamp(-3.83,10.65)],.35,.085)
    poles.finish()
    fittings.finish()

    # Outboard triangular lamp brackets visible below the side spans.
    # Repeat at the four high bents. Fixture count and aiming are inferred.
    frames = Assembly(7,"Mid Outrigger brackets")
    lamps = Assembly(7,"Near Paired bent lights")
    for s in (-352,-176,176,352):
        for side in SIDES:
            outer = spacing(s) + (2.6 if abs(s)==176 else 2.03)
            h = node(s,side,False).z-road.at(s).z-1.47

            def point(x, offset, lift):
                p = road.at(s+x,side*(outer+offset))
                p.z = road.at(s).z+h+lift
                return p

            for x in (-.76,.76):
                tip = point(x,2.43,0)
                frames.beam("Tie",[point(x,-.35,0),tip],.14,.19)
                frames.beam("Web",[point(x,-.15,-1.11),tip],.12)
                lamps.beam("Socket",[tip,point(x,2.43,.73)],.09)
                lamps.beam("Rocker",[point(x,2.5,.72),point(x,2.24,.88)],.46,.38)
                lamps.beam("Lens",[point(x,2.24,.88),point(x,2.196,.91)],.39,.31)
            frames.beam("Web",[point(x,2.43,0) for x in (-.84,.84)],.16)
    frames.finish()
    lamps.finish()


def check_clearance(tris):
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v for face,*_ in tris for v in face],
                                [(3*i,3*i+1,3*i+2) for i in range(len(tris))],
                                all_triangles=True)
    for axis,width,steps,minimum in ((road,6.75,28,5.5),
                                     (walks[1],1,8,2.4), (walks[-1],1,8,2.4)):
        a,b = axis.stations[0],axis.stations[-1]
        low = 200
        for s in divide(a,b,ceil(b-a)):
            for d in divide(-width,width,steps):
                p = axis.at(s,d)
                hit = tree.ray_cast(p,(0,0,1))[3]
                if hit is not None:
                    assert hit>minimum, (s,d,hit)
                    low = min(low,hit)
        print("Sampled headroom",width*2,"m wide, minimum",round(low,3),"m")


def build():
    global road, walks
    active()
    assert bpy.app.background and bpy.app.version[:3]==(5,3,1)
    road,walks = align()
    kit.TITLE = "Puente de las Américas | Z2"
    kit.BLEND = HERE/"americasarco.blend"
    kit.GLB = HERE/"americasarco.glb"
    kit.PALETTE = PALETTE
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.CREDIT = ("Open PTY | Puente de las Américas | artwork CC BY 4.0. "
                  "Plan © OpenStreetMap contributors, ODbL 1.0. "
                  "Modified Copernicus WorldDEM-30 contacts. "
                  "See americasarco.sources.json and TERRAIN.md.")
    kit.setup()
    scene = bpy.context.scene
    scene["Survey"] = ("OSM w863696429, w147612377, w1294803418, w1294803421. "
                       "Estimated arch, panel spacing, pier contacts and equipment.")
    scene["Origin"] = f"East {X} south {Z} | X east, Y north, Z up"
    scene["BaseMetres"] = BASE
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {label}"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,56),580
    grid = panel_grid()
    piers()
    floor_system(grid)
    trusses(grid)
    transverse(grid)
    screens()
    lights()
    active()
    kit.save_reopen()
    tris = list(kit.geometry())
    counts = []
    for tier in range(3):
        heights = [p[2] for face,_,_,level in tris if level<=tier for p in face]
        counts.append(len(heights)//3)
        if tier==0:
            height = max(heights)
        assert abs(min(heights))<.001 and abs(max(heights)-height)<.001
    assert counts[0]<counts[1]<counts[2]
    print("PLACEMENT",json.dumps(dict(id="americasarco",x=X,z=Z,groundM=BASE,
                                      heightM=round(height,5),triangles=counts)))
    check_clearance(tris)
    active()
    kit.export(tris)


if __name__=="__main__":
    build()
