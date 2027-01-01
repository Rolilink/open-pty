# SPDX-License-Identifier: GPL-3.0-or-later
"""Pedro Miguel, Z3 #1584 | static equipment for the released pedro deck.

Original artwork © Open PTY, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
Plan © OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright
Track geometry and engineering estimates as in pedro.py and pedro.sources.json.
Run with bpy 5.3.1 from the project root. No reference media needed.

The parked positions, sizes, mechanical details and paint are illustrative.
Combine the low chassis and offset cab in 92135448 with a raised working
attitude as in 45256263. Omit temporary staging. The night views 45185740,
60357061 and 60357137 inform double-ended tractors and deck furniture.
45330570 gives scale context and 77615343 the striped post treatment.
The different dates do not document simultaneous operations or a fleet count.

2027-01-01 revision: deepen the boom lattice, expose the hoist and build
out the tractor end cases and buffers. Bay spacing, reeving, shaft seats
and the profiles behind the end rails are visual estimates.
"""
from collections import Counter
import json
from math import atan, cos, pi, sin, tau
import os
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import pedro as lock

BLEND = Path(__file__).resolve().with_suffix(".blend")
GLB = BLEND.with_suffix(".glb")
TITLE = "Pedro Miguel | Rail equipment and apron shelters"
CREDIT = ("Art © Open PTY, CC BY 4.0. Plan © OpenStreetMap contributors, ODbL 1.0. "
          "https://www.openstreetmap.org/copyright")
EAST, SOUTH = -10173, -5178
GROUND = 19.32
HEAD = 8.55  # crane crown above upper rail
HEIGHT = 28.65 + HEAD - GROUND
SIDES = (-1, 1)
PALETTE = {
    "Metal": dict(ink="192126", iron="323a43", slate="505d66", cable="202128",
                  zinc="848e96", silver="b5c0c6", edge="dfe5e2", bronze="86563a"),
    "Glass": dict(pane="234355", corner="365c70", lamp="fff5ce", signal="bb342b",
                  green="33c392"),
    "Paint": dict(ivory="e8e9e1", enamel="c8d1d1", gold="efad22", lemon="ffcf44",
                  vermilion="bb3528", blue="225480", rubber="141b20", clay="ad5440"),
    "Concrete": dict(pad="979487", lip="cecbb9"),
}
FINISH = {name: group for group, colors in PALETTE.items() for name in colors}
MATS = {}
CONTACTS = []
SHARED = {}


def active():
    lock.active()
    marker = os.getenv("OPEN_PTY_PAUSE")
    if marker and Path(marker).exists():
        raise SystemExit("Shared project pause")


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.render.filepath = "//"
    scene.name = TITLE
    scene["Credit"] = CREDIT
    scene["LatLon"] = [lock.LAT, lock.LON]
    scene["Project east south"] = [EAST, SOUTH]
    scene["groundM"], scene["heightM"] = GROUND, HEIGHT
    scene["Basis"] = "Illustrative static equipment. Engineered deck 28.50 / 19.32 m, rail +0.15 m."
    for group, colors in PALETTE.items():
        for name, value in colors.items():
            MATS[name] = lock.material(name, group, tuple(map(lock.linear, bytes.fromhex(value))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_location = (-28, 56, 8)
                view.region_3d.view_distance = 300
                view.shading.color_type = "MATERIAL"


def location(u, v, h):
    c, s = cos(lock.ANGLE), sin(lock.ANGLE)
    return Vector((c*u-s*v, s*u+c*v, h-GROUND))


class Station:
    """Group parts at a shared pivot. Local X follows travel, Z starts at the tread."""
    def __init__(self, label, u, v=None, way=None, reverse=False):
        self.label = label
        self.collection = bpy.data.collections.new(label)
        bpy.context.scene.collection.children.link(self.collection)
        theta = 0
        h = lock.grade(u)
        if way:
            line = lock.TRACKS[way]
            v = lock.at(line, u)
            theta = atan(lock.at(line, u+1)-v)
            h += .15
            self.collection["Rail"] = f"w{way}"
        self.collection["Station u v elevation"] = [float(u), v, h]
        self.pivot = location(u, v, h)
        self.angle = lock.ANGLE + theta + (pi if reverse else 0)

    def contact(self, kind, x, y, z):
        c, s = cos(self.angle), sin(self.angle)
        CONTACTS.append((self.label, kind, self.pivot + Vector((x*c-y*s, x*s+y*c, z))))

    def part(self, label, tier=0):
        return Part(self, ("", "Mid ", "Near ")[tier] + self.label + " | " + label)


class Part:
    def __init__(self, station, label):
        self.station, self.label = station, label
        self.points, self.faces, self.slots, self.indices = {}, [], {}, []

    def face(self, color, *points):
        self.faces.append(tuple(self.points.setdefault(tuple(p), len(self.points)) for p in points))
        self.indices.append(self.slots.setdefault(color, len(self.slots)))

    def skins(self, color, base, roof, caps=True):
        if caps is True or caps == "base":
            self.face(color, *reversed(base))
        if caps is True or caps == "top":
            self.face(color, *roof)
        for i in range(len(base)):
            self.face(color, base[i-1], base[i], roof[i], roof[i-1])

    def block(self, color, x, y, bottom, top, length, width, bevel=0, flare=0, caps=True):
        """Loft between two clipped rectangles. Flare controls cab rake and hood slope."""
        def outline(h, a, b):
            if bevel:
                d = bevel
                return [(x+i, y+j, h) for i, j in (
                    (-a+d,-b), (a-d,-b), (a,-b+d), (a,b-d),
                    (a-d,b), (-a+d,b), (-a,b-d), (-a,-b+d))]
            return [(x-a,y-b,h), (x+a,y-b,h), (x+a,y+b,h), (x-a,y+b,h)]
        a, b = length/2, width/2
        assert bottom < top and min(a,b)+min(flare,0) > bevel
        self.skins(color, outline(bottom,a,b), outline(top,a+flare,b+flare), caps)

    def rod(self, color, p, q, radius, count=4, caps=True, end=None):
        """Prismatic metalwork. Axis-aligned wheel profiles use a bottom vertex."""
        p, q = Vector(p), Vector(q)
        axis = (q-p).normalized()
        ref = Vector((0,0,-1)) if abs(axis.z) < .95 else Vector((1,0,0))
        b = axis.cross(ref).normalized()
        a = b.cross(axis)
        delta = [cos(tau*i/count)*a + sin(tau*i/count)*b for i in range(count)]
        self.skins(color, [p+radius*d for d in delta],
                   [q+(radius if end is None else end)*d for d in delta], caps)

    def path(self, color, points, r, count=3):
        """Transport a section across bends with one radius or a radius per point."""
        pts = list(map(Vector,points))
        dirs = [(b-a).normalized() for a,b in zip(pts,pts[1:])]
        last = None
        for i,p in enumerate(pts):
            axis = (dirs[max(0,i-1)]+dirs[min(i,len(dirs)-1)]).normalized()
            if last is None:
                ref = Vector((0,0,1)) if abs(axis.z)<.9 else Vector((1,0,0))
            else:
                ref = prev.rotation_difference(axis) @ a
            b = axis.cross(ref).normalized()
            a = b.cross(axis)
            radius = r[i] if isinstance(r,tuple) else r
            ring = [p+radius*(cos(tau*j/count)*a+sin(tau*j/count)*b) for j in range(count)]
            if last is not None:
                self.skins(color,last,ring,False)
            last,prev = ring,axis
        self.face(color,*last)

    def finish(self, share=None):
        mesh = SHARED.get(share)
        if mesh is None:
            mesh = bpy.data.meshes.new(self.label)
            mesh.from_pydata(list(self.points), [], self.faces)
            for color in self.slots:
                mesh.materials.append(MATS[color])
            mesh.polygons.foreach_set("material_index", self.indices)
            mesh.update()
            assert not mesh.validate(), self.label
            if share:
                SHARED[share] = mesh
        obj = bpy.data.objects.new(self.label, mesh)
        obj.location = self.station.pivot
        obj.rotation_euler.z = self.station.angle
        self.station.collection.objects.link(obj)


def running_gear(site, crane=False):
    wheels = site.part("Treads and truck beams")
    drive = site.part("Axles and spring hangers", 1)
    hubs = site.part("Bearing caps and spring leaves", 2)
    # The host has only horizontal ribbons here, absent entirely at Far.
    # Two thin uncapped webs back the rail head below each parked truck.
    # Split at every existing surface so no triangle crosses a host face.
    chairs = site.part("Rail seats below trucks")
    r = .34
    for sign in SIDES:
        pivot = sign * (2.16 if crane else 2.24)
        wheels.block("iron",pivot,0,.41,.72,1.98,1.428,caps="base")
        drive.block("ink",pivot,0,.12,.43,1.14,.48,caps="base")
        for side in SIDES:
            y = side*.762
            for d in SIDES:
                v = y+d*.046
                f,g = pivot+d*.90,pivot-d*.90
                for bottom, top, color in ((-.15,-.119,"slate"),(-.119,-.044,"iron"),
                                          (-.044,0,"zinc")):
                    # Put vertices directly beneath the tread lines.
                    xs = (f,pivot+d*.53,pivot-d*.53,g) if top == 0 else (f,g)
                    for a,b in zip(xs,xs[1:]):
                        chairs.face(color,(a,v,bottom),(b,v,bottom),(b,v,top),(a,v,top))
                site.contact("seat",pivot,v,-.15)
            drive.block("slate",pivot,side*.881,.31,.56,1.54,.092)
            for j in range(3):
                z = .35+.062*j
                a,b = pivot-side*(.24+.06*j),pivot+side*(.24+.06*j)
                hubs.face("zinc",(a,side*.956,z),(a,side*.956,z+.033),
                          (b,side*.956,z+.033),(b,side*.956,z))
                hubs.face("silver",(a,side*.956,z+.033),(a,side*.926,z+.033),
                          (b,side*.926,z+.033),(b,side*.956,z+.033))
        for dx in (-.53,.53):
            x = pivot+dx
            drive.rod("iron",(x,-.89,r),(x,.89,r),.126,5,False)
            for side in SIDES:
                wheels.rod("ink",(x,side*.662,r),(x,side*.851,r),r,8)
                hubs.rod("zinc",(x,side*.823,r),(x,side*.977,r),.151,6,"top",.133)
                hubs.rod("iron",(x,side*.976,r),(x,side*1.003,r),.081,5,"top")
                site.contact("wheel",x,side*.762,0)
    for i, part in enumerate((wheels,drive,hubs,chairs)):
        part.finish(("truck",crane,i))


def stripes(part, side, back, front, z, count, pitch=.21, h=.165):
    """Partition the actual beam face so hazard stripes have no offset."""
    x = side*front
    y = pitch*count/2
    low = [(side*back,-y,z),(x,-y,z),(x,y,z),(side*back,y,z)]
    high = [(u,v,z+h) for u,v,_ in low]
    def panel(color,*points):
        part.face(color,*(points if side>0 else reversed(points)))
    panel("gold",*reversed(low))
    panel("gold",*high)
    for i in (1,3):
        panel("gold",low[i-1],low[i],high[i],high[i-1])
    a,b = low[1],high[1]
    for j in range(count*2):
        v = -y+(j+.5)*pitch*.5
        c,d = (x,v,z),(x,v+.23*pitch,z+h)
        panel("gold" if j%2==0 else "rubber",a,c,d,b)
        a,b = c,d
    panel("gold",a,low[2],high[2],b)


def tractor(site, variant):
    running_gear(site)
    body = site.part("Chassis and opposed winch hoods")
    cab = site.part("Raked cab glazing and visor")
    ends = site.part("Buffer beams and tow couplings", 1)
    posts = site.part("Windscreen posts and sill rails", 1)
    lights = site.part("Marker lamps and work lights", 2)
    cages = site.part("Return rails at end platforms", 2)
    vents = site.part("Louvre banks and hood straps", 2)
    access = site.part("Cab steps grabs and fairleads", 2)
    paint = ("silver","enamel","zinc","silver")[variant]
    body.block("slate",0,0,.68,1.05,7.92,2.35,.16,caps="base")
    body.block("silver",0,0,1.05,1.16,7.92,2.35,.16,.035,"top")
    body.block("silver",0,0,1.16,2.15,2.12,2.25,.18,caps=False)
    cab.block("pane",0,0,2.15,3.19,2.12,2.25,.18,.075,False)
    cab.block("iron",0,0,3.19,3.26,2.55,2.60,.14,caps="base")
    cab.block("ivory",0,0,3.26,3.38,2.55,2.60,.14,-.05,"top")
    cab.block("enamel",-.24,0,3.38,3.61,1.17,1.33,flare=-.11,caps="top")
    for side in SIDES:
        # Long side of the cab. Inset door between projecting corner jambs.
        posts.block("edge",0,side*1.14,2.07,2.18,1.91,.075)
        posts.rod("slate",(-.32,side*1.12,2.15),(-.32,side*1.20,3.2),.042,4,False)
        posts.block("iron",0,side*1.104,.77,1.06,1.08,.255)
        access.block("zinc",0,side*1.144,1.16,2.07,.81,.049)
        access.block("ink",.29,side*1.18,1.85,1.89,.145,.038)
        for k in range(3):
            z = .36+.267*k
            access.block("gold" if k==0 else "edge",0,side*1.25,z,z+.055,.79,.22)
        for i in SIDES:
            access.path("silver",[(i*.37,side*1.16,.93),(i*.37,side*1.32,.36),
                                  (i*.37,side*1.32,.91),(i*.37,side*1.15,1.04)],.034)
            access.path("lemon",[(i*.52,side*1.12,1.22),(i*.52,side*1.23,1.31),
                                 (i*.52,side*1.23,1.96),(i*.52,side*1.12,2.04)],.028)
            posts.rod("edge",(i*.89,side*1.114,2.15),(i*.965,side*1.19,3.19),.066,4,False)
            posts.rod("silver",(i*1.064,side*.94,2.15),(i*1.14,side*1.015,3.2),.06,4,False)
        # Each end has a sloped hood, open platform and recessed draft gear.
        x = side*2.075
        body.block(paint,x,0,1.16,1.73,2.03,2.15,.10,caps=False)
        body.block(paint,x,0,1.73,2.06,2.03,2.15,.10,-.175,caps="top")
        posts.block("edge",x,0,2.06,2.115,1.67,1.79,caps="top")
        # Lower, full-width equipment case inside the three-sided rail.
        # Leave the upper rails open above the sloping lid (60357137).
        body.block(paint,side*3.425,0,1.16,1.61,.73,1.815,.056,caps=False)
        body.block("silver",side*3.425,0,1.61,1.735,.73,1.815,.056,-.084,"top")
        ends.block("edge",side*3.425,0,1.735,1.77,.51,1.55,caps="top")
        cages.block("iron",side*3.796,0,1.27,1.47,.024,.083)
        posts.rod("iron",(side*1.067,0,2.15),(side*1.145,0,3.2),.037,4,False)
        posts.block("slate",side*1.19,0,3.04,3.20,.17,1.88)
        lights.block("iron",side*.76,0,3.38,3.44,.25,1.96)
        for k, color in enumerate(("signal","gold","green")):
            y = (k-1)*.35
            lights.rod(color,(side*.76,y,3.44),(side*.76,y,3.59),.095,5,"top")
        for i in SIDES:
            y = i*.876
            lights.block("signal",side*1.286,y,3.09,3.18,.046,.14)
            lights.block("lamp",side*1.075,i*1.001,2.16,2.31,.12,.17)
            vents.block("iron",x,i*1.08,1.23,1.685,1.63,.022)
            for k in range(5):
                z = 1.254 + .085*k
                a,b = x-i*.788,x+i*.788
                vents.face("edge",(a,i*1.151,z),(a,i*1.09,z+.052),
                           (b,i*1.09,z+.052),(b,i*1.151,z))
                vents.face("zinc",(a,i*1.151,z-.018),(a,i*1.151,z),
                           (b,i*1.151,z),(b,i*1.151,z-.018))
            vents.block("slate",x,i*1.14,1.215,1.707,.056,.044)
            access.rod("slate",(side*1.52,i*1.095,.84),(side*1.52,i*1.255,.84),.206,7,"top")
            access.rod("zinc",(side*1.52,i*1.255,.84),(side*1.52,i*1.289,.84),.105,5,"top")
            # Stepped sockets tie the projecting discs into the draft beam.
            for color,a,b,r,tip,cap in (
                    ("iron",3.88,4.09,.215,.191,True),
                    ("gold",4.09,4.32,.153,.126,False),
                    ("slate",4.32,4.39,.185,.307,"base"),
                    ("gold",4.39,4.48,.307,.296,"top")):
                ends.rod(color,(side*a,y,.68),(side*b,y,.68),r,8,cap,tip)
            ends.block("silver",side*3.87,i*.997,1.16,2.16,.061,.061,caps=False)
            cages.path("edge",[(side*3.12,i*.997,1.16),(side*3.12,i*.997,2.04),
                               (side*3.22,i*.997,2.16),(side*3.87,i*.997,2.16)],.032)
            cages.rod("silver",(side*3.13,i*.997,1.65),(side*3.87,i*.997,1.65),.027,4,False)
        ends.block("iron",side*3.84,0,.51,.70,.26,1.93)
        stripes(ends,side,3.957,4.003,.82,8)
        ends.block("iron",side*4.134,0,.565,.735,.38,.25)
        ends.block("zinc",side*4.32,0,.54,.76,.16,.37)
        ends.rod("edge",(side*3.87,-.997,2.16),(side*3.87,.997,2.16),.035,4,False)
        for z in (1.53,1.83):
            cages.rod("silver",(side*3.87,-.997,z),(side*3.87,.997,z),.028,4,False)
        cages.rod("zinc",(side*3.87,0,1.16),(side*3.87,0,2.16),.03,4,False)
    body.finish(("body",paint))
    for i, part in enumerate((cab,ends,posts,lights,cages,vents,access)):
        part.finish(("tractor",i))


def crane(site):
    running_gear(site, True)
    base = site.part("Low frame and slew ring")
    house = site.part("Ballast motor case and offset cab")
    grille = site.part("Cooling fins and service panels",2)
    trim = site.part("Cab seals visor wiper and work lamps",2)
    steps = site.part("Service ladders drawbars and hoses",2)
    base.block("iron",0,0,.675,1.014,7.26,2.50,.13,caps="base")
    base.block("slate",0,0,1.014,1.09,7.26,2.50,.13,.015,"top")
    base.rod("ink",(-.62,0,1.09),(-.62,0,1.28),1.16,12,False)
    # Extend the rotating bed beneath the winch bearings and boom foot.
    base.block("slate",-.065,0,1.28,1.43,5.03,2.48,.16)
    house.block("zinc",-2,0,1.43,3.04,1.16,2.38,.11,caps="top")
    house.block("silver",-1.95,.48,3.04,3.41,1.06,1.29,.09,-.07)
    house.block("silver",-.32,-.783,1.43,2.62,2.53,.977,.085,caps="top")
    house.block("corner",-.39,-.783,2.62,3.84,2.29,.954,.11,-.064,False)
    house.block("ivory",-.39,-.783,3.84,3.95,2.47,1.09,.087,-.044)
    # Raked nose below the front glass, with a return into the door jamb.
    house.skins("silver",[(.84,-1.173,1.43),(1.139,-1.173,1.43),
                          (1.139,-.389,1.43),(.84,-.389,1.43)],
                         [(.742,-1.173,2.615),(.937,-1.173,2.615),
                          (.937,-.389,2.615),(.742,-.389,2.615)],False)
    # Asymmetric machinery space on the other side of the operator.
    house.block("iron",-.96,.485,1.43,1.85,.99,1.30,caps="top")
    house.block("zinc",-1.227,.47,1.85,2.77,.45,1.29)
    for i in SIDES:
        trim.rod("edge",(i*1.03-.39,-1.26,2.62),(i*.977-.39,-1.20,3.85),.055)
        trim.rod("silver",(.757,-.783+i*.37,2.62),(.689,-.783+i*.304,3.85),.048)
        trim.block("iron",.855,-.78+i*.32,3.76,3.927,.11,.205)
        trim.block("lamp",.92,-.78+i*.32,3.788,3.903,.03,.156)
        grille.block("ink",-2.02,i*1.194,1.76,2.91,.797,.03)
        for k in range(9):
            z = 1.79+k*.124
            grille.rod("zinc",(-2.40,i*1.224,z),(-1.65,i*1.224,z),.047,3,False)
        for x in (-2.84,2.84):
            for j in SIDES:
                steps.rod("gold",(x+j*.22,i*1.249,.727),(x+j*.22,i*1.292,.186),.033)
            for k in range(3):
                z = .19+.212*k
                steps.rod("lemon",(x-.22,i*1.28,z),(x+.22,i*1.28,z),.03,4,False)
        steps.block("slate",i*3.54,0,.36,.68,.18,1.94)
        steps.block("ink",i*3.778,0,.499,.70,.35,.29)
        steps.block("zinc",i*3.994,0,.475,.72,.18,.386,.042)
        stripes(steps,i,3.625,3.686,.765,10)
        steps.path("rubber",[(i*3.624,.35,.63),(i*3.75,.35,.24),
                             (i*3.745,.62,.24),(i*3.62,.69,.62)],.033)
        steps.path("gold",[(3.42,i*.88,1.09),(3.42,i*.88,1.46),
                           (3.29,i*.88,1.59),(2.95,i*.88,1.59),(2.26,i*.88,1.09)],.032)
    trim.rod("iron",(.75,-.78,2.62),(.695,-.78,3.84),.027)
    trim.rod("ink",(.754,-.84,2.71),(.717,-1.07,3.44),.022)
    trim.rod("silver",(-.63,-1.26,2.62),(-.63,-1.2,3.85),.056)
    trim.block("edge",-.34,-1.262,2.56,2.663,2.31,.069)
    trim.block("zinc",-1.041,-1.285,1.51,2.56,.751,.047)
    trim.block("pane",-1.041,-1.313,1.873,2.459,.48,.032)
    trim.path("edge",[(-.61,-1.27,1.67),(-.61,-1.365,1.73),
                      (-.61,-1.365,2.39),(-.61,-1.27,2.47)],.024)
    trim.block("vermilion",-.066,-1.286,1.586,1.69,.292,.046)
    for k in range(4):
        trim.block("slate",1.075-.017*k,-.768,1.79+k*.1,1.844+k*.1,.051,.52)
    for part in (base,house,grille,trim,steps):
        part.finish()
    winch(site)
    jib(site)


def winch(site):
    drums = site.part("Twin exposed winches and shaft supports",1)
    bridle = site.part("A frame and pendant cables",1)
    reels = site.part("Cable wraps and flanged guides",2)
    # Put both drums just forward of the cab, on one transverse shaft.
    # Three bearing stands keep the barrels clear of the rotating bed.
    x,z = 1.22,2.14
    drums.rod("zinc",(x,-.354,z),(x,1.158,z),.118,10)
    for y in (-.238,.402,1.042):
        drums.block("slate",x,y,1.43,1.56,.51,.14,caps="top")
        drums.block("iron",x,y,1.56,2.26,.287,.092,caps="top")
        drums.rod("slate",(x,y-.073,z),(x,y+.073,z),.184,8)
    bridle.rod("slate",(-.45,-.25,4.21),(-.45,1.16,4.21),.105,8)
    for i in SIDES:
        y = .402+i*.32
        drums.rod("bronze",(x,y-.211,z),(x,y+.211,z),.443,12,False)
        for j in SIDES:
            a = y+j*.211
            drums.rod("ink",(x,a,z),(x,a+j*.048,z),.565,12)
            a = y+j*.052
            reels.rod("zinc",(-.45,a,4.21),(-.45,a+j*.038,4.21),.216,10)
        for k in range(7):
            a = y-.209+.06*k
            reels.rod("cable",(x,a,z),(x,a+.029,z),.439,12,False,.469)
            reels.rod("cable",(x,a+.029,z),(x,a+.058,z),.469,12,False,.439)
        # The lines leave the rear quadrants of the reels, wrap the high
        # guides between the legs and run out to the raised head.
        leg = .45+i*.61
        bridle.path("slate",[(-1.88,leg,3.38 if i>0 else 3.04),
                             (-.45,leg,4.21),(.37,leg,1.43)],.081,4)
        drums.rod("iron",(-.45,y-.062,4.21),(-.45,y+.062,4.21),.17,10)
        bridle.path("cable",[(.835,y,1.886),(-.602,y,4.11),(-.63,y,4.21),
                             (-.579,y,4.339),(-.45,y,4.392),(-.385,y,4.38),
                             (10.41,.25+i*.115,8.395)],.038,5)
    for part in (drums,bridle,reels):
        part.finish()


def jib(site):
    spars = site.part("Tapered open boom and heel pin")
    head = site.part("Ochre nose and pulley axle")
    web = site.part("Alternating truss diagonals",1)
    tackle = site.part("Reeved hoist and suspended hook",1)
    ties = site.part("Upper and lower lattice and cheek plates",2)
    # Four continuous chords. Keep a broad working section through the
    # first two thirds, then draw the sides in to the sheave (92135448).
    # Section depth is measured perpendicular to the raised boom.
    bays = 18
    def node(k, side, level):
        t = k/bays
        neck = max(0,3*t-2)
        d = level*(.52-.09*t-.19*neck)
        width = .78-.18*t-.31*neck
        return (2.05+8.5*t-.576*d, .25+side*width, 2.04+5.99*t+.817*d)

    for i in SIDES:
        y = .25+i*.78
        spars.block("slate",2.05,y,1.43,2.113,.52,.224,caps="top")
        spars.rod("iron",node(0,i,-1),node(0,i,1),.112)
        for level in SIDES:
            spars.path("ink",[node(k,i,level) for k in (0,12,bays)],(.096,.072,.06),4)
        # Opposed side webs, with a lighter triangulated top and bottom.
        # Carry the cross frames at Mid so the two trusses read together.
        for k in range(bays):
            j = 1 if k%2 else -1
            web.rod("iron",node(k,i,j*i),node(k+1,i,-j*i),.064-.001*k,4,False)
            ties.rod("iron",node(k,j*i,i),node(k+1,-j*i,i),.043,4,False)
        for k in range(0,bays+1,3):
            web.rod("slate",node(k,-1,i),node(k,1,i),.054,4,False)
        web.rod("cable",(-.45,.45+i*.61,4.21),node(7,i,1),.046,5,False)
        y = .25+i*.29
        head.block("gold",10.55,y,7.787,8.371,.67,.116,.044)
        ties.rod("lemon",(10.55,y,8.161),(10.55,y+i*.081,8.161),.197,8)
        ties.rod("iron",(10.55,y+i*.081,8.161),(10.55,y+i*.113,8.161),.073,8)
        tackle.rod("cable",(10.78,.25+i*.111,8.18),(10.78,.25+i*.111,4.546),.027,4,False)
        ties.block("ink",10.78,.25+i*.153,4.31,4.779,.39,.047,.022)
    ties.rod("lemon",(10.78,.064,4.536),(10.78,.436,4.536),.127,8)
    spars.rod("zinc",(2.05,-.704,2.04),(2.05,1.204,2.04),.149,10)
    head.rod("slate",(10.55,-.01,8.161),(10.55,.51,8.161),.263,12)
    head.block("lemon",10.39,.25,8.334,HEAD,.56,.571,.064,-.038)
    tackle.block("gold",10.78,.25,4.236,4.8,.494,.284,.063)
    tackle.path("iron",[(10.78,.25,4.258),(10.78,.25,4.09),(10.624,.25,3.969),
                        (10.633,.25,3.791),(10.788,.25,3.692),(10.938,.25,3.764),
                        (10.997,.25,3.931)],.066,6)
    for part in (spars,head,web,tackle,ties):
        part.finish()


def shelter(site, roof):
    slab = site.part("Apron and open canopy")
    bay = site.part("Counter and low weather screen",1)
    fittings = site.part("Folded eaves drain and service doors",2)
    guards = site.part("Banded corner guards",1)
    slab.block("pad",0,0,0,.09,3.95,1.86,.132,caps="top")
    slab.block("lip",0,0,.09,.14,3.79,1.75,.095)
    site.contact("pad",0,.93,0)
    for i in SIDES:
        for j in SIDES:
            x,y = i*1.09,j*.609
            site.contact("pad",i*1.81,j*.93,0)
            slab.block("ivory",x,y,.14,2.46,.119,.119,caps=False)
            bay.block("blue",x,y,.14,.36,.151,.151)
        bay.block("enamel",i*1.09,0,.14,1.05,.084,1.19)
        bay.block("blue",i*1.09,0,1.05,1.114,.173,1.212)
        x = i*1.62
        for a,b,color in ((.14,.25,"ink"),(.25,.59,"gold"),(.59,.71,"ink"),(.71,.83,"gold")):
            guards.rod(color,(x,-.55,a),(x,-.55,b),.103,6,"top" if b==.83 else False)
        fittings.rod("lemon",(x,-.55,.83),(x,-.55,.91),.101,6,"top",.023)
        fittings.block("edge",0,i*.862,2.344,2.467,2.72,.06)
        for j in SIDES:
            fittings.rod("silver",(i*1.09,j*.61,2.019),(i*.757,j*.61,2.38),.042)
    bay.block("ivory",0,.609,.14,1.05,2.14,.085)
    bay.block("blue",0,.554,1.05,1.14,2.14,.29)
    bay.block("enamel",.553,.368,.14,1.021,.849,.39)
    fittings.block("slate",.553,.158,.23,.937,.748,.052)
    for x in (.379,.729):
        fittings.block("zinc",x,.123,.263,.902,.321,.025)
        fittings.block("iron",x,.095,.745,.78,.19,.034)
    fittings.block("vermilion",-.778,.462,.23,.868,.341,.235,.032)
    fittings.block("edge",-.778,.341,.686,.771,.247,.03)
    fittings.path("zinc",[(-1.03,.768,.14),(-1.03,.768,2.106),(-1.03,.845,2.388)],.049)
    fittings.rod("slate",(-1.03,.577,.37),(-1.03,.768,.37),.037)
    slab.block("ink",0,0,2.377,2.46,2.65,1.677)
    slab.block(roof,0,0,2.46,2.553,2.78,1.81,.051,-.044)
    slab.finish()
    for i,part in enumerate((bay,fittings,guards)):
        part.finish(("shelter",i))


def moorings(site, xs):
    # Isolated mushroom heads between the released rectangular bitts
    # and beyond their last station. Clearance from coping and track bed.
    root = site.part("Mushroom feet and caps")
    loops = site.part("Bent guards and anchor shoes")
    for x in xs:
        site.contact("bitt",x,.2105,0)
        root.block("slate",x,0,0,.062,.598,.421,.045,caps="top")
        root.rod("iron",(x,0,.062),(x,0,.287),.139,7,False)
        root.rod("gold",(x,0,.287),(x,0,.405),.218,7,True,.183)
        for s in SIDES:
            y = s*.173
            loops.path("lemon",[(x-.247,y,.061),(x-.163,y,.469),
                                 (x+.163,y,.469),(x+.247,y,.061)],.021)
            for j in SIDES:
                loops.block("zinc",x+j*.25,y,.062,.093,.061,.058)
    root.finish()
    loops.finish()


def assemble():
    crane(Station("Spur crane", -101, way=1115779042))
    # Each pair flanks the same chamber, clear of the switch, grade break and masts.
    for i, (label,u,way) in enumerate((
            ("Upper median",-54,1115779044), ("Upper bank",-52,1201833020),
            ("Lower median",209,1115779044), ("Lower bank",208,1201833020))):
        tractor(Station(label,u,way=way,reverse=i in (1,2)), i)
    shelter(Station("Upper station",-62,6.26),"clay")
    shelter(Station("Lower station",207,-7.93,reverse=True),"blue")
    moorings(Station("Upper edge",-55,7.165),(-1,5))
    moorings(Station("Lower edge",209,7.165),(-4,5))


def triangles(imported=False):
    bpy.context.view_layer.update()
    for obj in bpy.context.scene.objects:
        assert obj.type == "MESH" and not obj.modifiers
        mesh = obj.data
        level = 2 if obj.name.startswith("Near ") else int(obj.name.startswith("Mid "))
        points = [tuple(obj.matrix_world @ v.co) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            assert tri.area > 1e-7, obj.name
            mat = mesh.materials[tri.material_index]
            if imported:
                attr = mesh.color_attributes[0]
                keys = tri.loops if attr.domain == "CORNER" else tri.vertices
                colors = {tuple(attr.data[i].color) for i in keys}
                assert len(colors) == 1
                color, group = colors.pop(), mat.name
            else:
                color, group = tuple(mat.diffuse_color), FINISH[mat.name]
            yield tuple(points[i] for i in tri.vertices), group, color, level


def native():
    active()
    assert bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=False) == {"FINISHED"}
    data = BLEND.read_bytes()
    assert data.startswith(b"BLENDER")
    home = bytes(Path.home()) + b"\0"
    clean = data.replace(home,b"//".ljust(len(home),b"\0"))
    lock.scan(clean)
    if clean != data:
        BLEND.write_bytes(clean)
    assert not BLEND.with_suffix(".blend1").exists()
    bpy.ops.wm.open_mainfile(filepath=str(BLEND),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    assert scene.unit_settings.system == "METRIC" and scene.unit_settings.scale_length == 1
    assert not bpy.data.libraries and not bpy.data.texts
    assert not any(i.filepath or i.packed_file for i in bpy.data.images)
    assert all(tuple(m.diffuse_color) == tuple(m.node_tree.nodes["Principled BSDF"].inputs[
        "Base Color"].default_value) for m in bpy.data.materials)
    print("Reopened",len(scene.objects),"parts",len(bpy.data.meshes),"meshes")
    return list(triangles())


def export(records):
    active()
    bpy.ops.object.select_all(action="DESELECT")
    mesh = bpy.data.meshes.new(TITLE)
    coords = {}
    faces = [tuple(coords.setdefault(p,len(coords)) for p in pts) for pts,*_ in records]
    mesh.from_pydata(list(coords),[],faces)
    groups = list(lock.GROUPS)
    for group in groups:
        mesh.materials.append(lock.material(group,group,(1,1,1)))
    attr = mesh.color_attributes.new(name="Finish",type="BYTE_COLOR",domain="CORNER")
    mesh.color_attributes.active_color_index = 0
    for i,(_,group,color,_) in enumerate(records):
        mesh.polygons[i].material_index = groups.index(group)
        for j in range(3):
            attr.data[i*3+j].color = color
    mesh.update()
    assert not mesh.validate()
    obj = bpy.data.objects.new(TITLE,mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    assert bpy.ops.export_scene.gltf(
        filepath=str(GLB),export_format="GLB",use_selection=True,export_yup=True,
        export_vertex_color="ACTIVE",export_all_vertex_colors=False,export_normals=True,
        export_texcoords=False,export_image_format="NONE",export_copyright=CREDIT,
        export_animations=False,export_extras=False) == {"FINISHED"}
    data = GLB.read_bytes()
    lock.scan(data)
    doc = json.loads(data[20:20+int.from_bytes(data[12:16],"little")])
    assert doc["asset"]["copyright"] == CREDIT
    assert not doc.get("images") and not doc.get("textures") and not doc.get("extensionsRequired")
    assert all("uri" not in b for b in doc["buffers"])
    assert len(doc["meshes"]) == 1 and len(doc["meshes"][0]["primitives"]) == 4
    print("GLB bytes",len(data))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(GLB)) == {"FINISHED"}
    loaded = list(triangles(True))
    a,b = (Counter(map(lock.compare_key,rows)) for rows in (records,loaded))
    assert a == b, (len(a-b),len(b-a))
    print("Reimport matches oriented geometry, colours and finishes")
    return loaded


def tree(faces):
    pts = [p for face in faces for p in face]
    return BVHTree.FromPolygons(pts,[(i,i+1,i+2) for i in range(0,len(pts),3)],all_triangles=True)


def project(p):
    return tuple(round(c,4) for c in (EAST+p.x,SOUTH-p.y,GROUND+p.z))


def check_site(records, loaded):
    # Compare in the translated project frame, retaining local precision.
    # Both exports share east/north. Shift only the released bed datum.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(lock.GLB)) == {"FINISHED"}
    shift = Vector((0,0,lock.BASE-GROUND))
    host = tree([tuple(Vector(p)+shift for p in pts) for pts,*_ in triangles(True)])
    for label,kind,p in CONTACTS:
        q = host.ray_cast(p+Vector((0,0,.005)),Vector((0,0,-1)),.01)[0]
        assert q is not None and abs(q.z-p.z)<.00005,(label,kind,project(p),q)
        if kind == "wheel":
            print(label,"wheel",project(p))
    for tier,name in enumerate(("Far","Mid","Near")):
        faces = [pts for pts,_,_,level in records if level<=tier]
        assert {group for _,group,_,level in records if level<=tier} == set(lock.GROUPS)
        heights = [p[2] for pts in faces for p in pts]
        assert abs(min(heights))<.0001 and abs(max(heights)-HEIGHT)<.0001
        mesh = tree(faces)
        for label,kind,p in CONTACTS:
            assert mesh.find_nearest(p)[3]<.00005,(name,label,kind,project(p))
        print(name,len(faces),"triangles",len(CONTACTS),"contacts")
    # The movable silhouettes must remain over dry deck with clear
    # gate passages. Compare the projected vertices with the host below.
    footprint = {p[:2] for pts,*_ in loaded for p in pts}
    for x,y in footprint:
        u = x*cos(lock.ANGLE)+y*sin(lock.ANGLE)
        v = y*cos(lock.ANGLE)-x*sin(lock.ANGLE)
        assert lock.NW < u < lock.SE and abs(v) < 50 and abs(u)>9
        assert abs(v+.64)>1.72, (u,v)
        deck = lock.grade(u)-GROUND
        down = host.ray_cast((x,y,HEIGHT+1),(0,0,-1))[0]
        assert down is not None and deck-.0001 <= down.z <= deck+.1501, (u,v,down)
    print(len(footprint),"positions over dry deck")
    # Shrink each triangle inwards by 0.1% to ignore edge-only contact.
    # Check every remaining face against the entire released lock surface.
    interiors = []
    for pts,*_ in loaded:
        a,b,c = map(Vector,pts)
        centre = (a+b+c)/3
        interiors.append([p.lerp(centre,.001) for p in (a,b,c)])
    overlaps = tree(interiors).overlap(host)
    assert not overlaps, (len(overlaps),[project(p) for p in interiors[overlaps[0][0]]])
    print("Host clear. Origin",EAST,SOUTH,"groundM",GROUND,"heightM",round(HEIGHT,3))


if __name__ == "__main__":
    active()
    assert bpy.app.background and bpy.app.version[:3] == (5,3,1)
    print("Blender",bpy.app.version_string)
    setup()
    assemble()
    source = native()
    check_site(source,export(source))
