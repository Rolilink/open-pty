# SPDX-License-Identifier: GPL-3.0-or-later
"""Miraflores gallery house, Z3. Run with Blender's Python module and -B.

Original geometry © Open PTY contributors, CC BY 4.0.
Plan © OpenStreetMap contributors, ODbL 1.0, way 516775942 v1 (2017-08-19).
https://www.openstreetmap.org/way/516775942/history/1
No height tags. Heights, finishes and relief estimated from the NE elevation
in Commons 69917227, 69917237, 69917244 and 36463936. The other elevations,
stair runs, rail extent and roof depth are inferred. No photo data included.
Mesh authoring and export adapted from the Open PTY pedro.py helpers.
"""
from collections import Counter
import json
from math import cos, dist, pi, sin
import os
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


BLEND = Path(__file__).resolve().with_suffix(".blend")
GLB = BLEND.with_suffix(".glb")
TITLE = "Miraflores | Casa de control"
CREDIT = ("Miraflores gallery house © Open PTY contributors, CC BY 4.0. "
          "Plan © OpenStreetMap contributors, ODbL 1.0, w516775942 v1.")
ORIGIN = (-7867.518, -2932.746)
RING = ((-7876.507, -2950.326), (-7850.423, -2922.720),
        (-7858.528, -2915.166), (-7884.612, -2942.772))
L = dist(RING[0], RING[1]) / 2
D = dist(RING[1], RING[2]) / 2
# Looking at the NE face, u increases to the viewer's right (NW), v into
# the wall (SW). Preserve the slight skew and sub-mm origin offset.
A, B, C, F = [Vector((e-ORIGIN[0], ORIGIN[1]-s, 0)) for e, s in RING]
U, V, CENTRE = (A-B)/(2*L), (C-B)/(2*D), (A+C)/2
BASIS = Matrix((U, V, (0, 0, 1))).transposed()
INVERSE = BASIS.inverted()
FRONT, NW, REAR, SE = range(4)
SIDES = ("Visitors", "Northwest", "Opposite", "Southeast")
ARCHES = (-13.90, .45, 14.45)
RADIUS, SPRING, PLINTH = 1.45, 4.44, .86
BLIND = .19
SLAB, GALLERY, PARAPET = 10.32, 10.64, 11.96
SOFFIT, EAVE, VENT, CAP, RIDGE, HEIGHT = 14.30, 15.48, 18.36, 19.38, 20.68, 21.02
LEDGE, OVERHANG = 1.54, 2.08
COLLECTIONS = ("Vaults and piers", "Gallery", "Joinery", "Service stair",
               "Eaves and monitor", "Clay roofs", "Metalwork and fittings")
GROUPS = {"Concrete": (.84, 0), "Paint": (.71, 0),
          "Glass": (.26, .15), "Metal": (.42, .48)}
PALETTE = {
    "Lime": ("Concrete", "f4f3ef"), "Plaster": ("Concrete", "e9e9e4"),
    "Ash": ("Concrete", "d7d7d1"), "Drip": ("Concrete", "b5b4ac"),
    "Cornice": ("Concrete", "eeeee9"), "Soffit": ("Concrete", "c2bcad"),
    "Ochre": ("Concrete", "d5be94"), "Vault": ("Concrete", "bab19d"),
    "Blush": ("Concrete", "e4d6b9"), "Plinth": ("Concrete", "203d72"),
    "Deep blue": ("Concrete", "1c3153"), "Floor": ("Concrete", "928d81"),
    "Clay": ("Paint", "9b5043"), "Roll": ("Paint", "af6050"),
    "Fired": ("Paint", "a25644"), "Sun": ("Paint", "b76954"),
    "Joint": ("Paint", "844536"), "Hip": ("Paint", "894337"),
    "Pane": ("Glass", "323a40"), "Reflection": ("Glass", "464749"),
    "Dark": ("Glass", "222930"), "Screen": ("Concrete", "403d36"),
    "Frame": ("Metal", "cbc8bc"), "Steel": ("Metal", "888b86"),
    "Iron": ("Metal", "43494d"), "Yellow": ("Metal", "e4a431"),
    "Conduit": ("Metal", "765044"), "Lens": ("Glass", "a04836"),
}
MATS, COLS = {}, {}


def active():
    if (BLEND.parents[2]/".cache/PAUSE").exists() or (
            os.getenv("OPEN_PTY_PAUSE") and Path(os.environ["OPEN_PTY_PAUSE"]).exists()):
        raise SystemExit("Paused")


def xyz(u, v, z):
    return CENTRE + BASIS @ Vector((u, v, z))


def linear(channel):
    c = channel / 255
    return c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4


def material(label, group, rgb):
    mat = bpy.data.materials.new(label)
    mat.diffuse_color = (*rgb, 1)
    mat.roughness, mat.metallic = GROUPS[group]
    shader = mat.node_tree.nodes["Principled BSDF"].inputs
    shader["Base Color"].default_value = mat.diffuse_color
    shader["Metallic"].default_value = mat.metallic
    shader["Roughness"].default_value = mat.roughness
    return mat


def setup():
    active()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    files = bpy.context.preferences.filepaths
    files.save_version = 0
    files.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.name = TITLE
    scene.unit_settings.system = 'METRIC'
    scene.render.filepath = "//"
    scene["Credit"] = CREDIT
    scene["OriginES"] = ORIGIN
    scene["Axes"] = "X east, Y north, Z up. Local zero on engineered deck at 19.4 m."
    scene["Evidence"] = "w516775942 v1. Height, relief, hidden elevations and finishes estimated."
    for i, name in enumerate(COLLECTIONS, 1):
        col = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(col)
        COLS[i] = col
    for label, (group, color) in PALETTE.items():
        MATS[label] = material(label, group, tuple(map(linear, bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location = (0, 0, 10)
                view.view_distance = 52
                view.view_rotation = Vector((-.91, -.44, -.24)).to_track_quat('-Z', 'Y')
                area.spaces.active.shading.color_type = 'MATERIAL'


class Part:
    """One editable assembly in a face-local frame with its outside at -y."""
    def __init__(self, collection, label, side=FRONT):
        self.name = label
        self.collection = COLS[collection]
        self.side = side
        self.points, self.faces, self.index, self.slots = {}, [], [], {}

    def face(self, color, *points):
        self.faces.append(tuple(self.points.setdefault(tuple(p), len(self.points)) for p in points))
        self.index.append(self.slots.setdefault(color, len(self.slots)))

    def strip(self, color, a, b):
        for i in range(1, len(a)):
            self.face(color, a[i-1], a[i], b[i], b[i-1])

    def wall(self, color, a, b, y, bottom, top):
        self.face(color, (a,y,bottom), (b,y,bottom), (b,y,top), (a,y,top))

    def box(self, color, a, b, y, w, bottom, top, cap=None, *, base=True):
        assert a < b and y < w and bottom < top, self.name
        foot = [(a,y,bottom), (b,y,bottom), (b,w,bottom), (a,w,bottom)]
        roof = [(x,v,top) for x,v,_ in foot]
        if base:
            self.face(color, *reversed(foot))
        if cap is not False:
            self.face(cap or color, *roof)
        self.strip(color, foot+foot[:1], roof+roof[:1])

    def bar(self, color, start, end, width, depth=None):
        axis = (Vector(end)-Vector(start)).normalized()
        across = axis.orthogonal() if abs(axis.z) > .999 else Vector((-axis.y,axis.x,0))
        a = across.normalized() * (width/2)
        b = axis.cross(across).normalized() * ((depth or width)/2)
        rings = [[Vector(p)+i*a+j*b for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                 for p in (start, end)]
        self.face(color, *reversed(rings[0]))
        self.face(color, *rings[1])
        self.strip(color, rings[0]+rings[0][:1], rings[1]+rings[1][:1])

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        verts = [xyz(*((x,y), (-y,x), (-x,-y), (y,-x))[self.side], z)
                 for x,y,z in self.points]
        mesh.from_pydata(verts, [], self.faces)
        for color in self.slots:
            mesh.materials.append(MATS[color])
        mesh.polygons.foreach_set("material_index", self.index)
        mesh.update()
        assert not mesh.validate(), self.name
        self.collection.objects.link(bpy.data.objects.new(self.name, mesh))


def arch(x, y, r=RADIUS, base=PLINTH):
    arc = [(x-r*cos(i*pi/16),y,SPRING+r*sin(i*pi/16)) for i in range(17)]
    return [(x-r,y,base), *arc, (x+r,y,base)]


def arcade():
    # Continuous jambs and soffits with open bottoms. The southeast bay
    # terminates in a shallow blind recess on each side instead.
    p = Part(1, "Full width wall | four piers")
    left = -L
    for i,right in enumerate([x-RADIUS for x in ARCHES]+[L]):
        for color,low,high in (("Plinth",0,PLINTH), ("Plaster",PLINTH,8.84)):
            p.wall(color,left,right,-D,low,high)
            p.wall(color,right,left,D,low,high)
            for x,d,end,blind in ((left,D,i==0,i==1),(right,-D,i==3,i==0)):
                if blind and not low:
                    continue
                z = high if end else min(high,SPRING)
                finish = color if end else ("Vault" if low else "Deep blue")
                inner = d*(1-BLIND/D)
                runs = [(d,-d)] if not blind else [(d,inner),(-inner,-d)]
                for a,b in runs:
                    p.face(finish,(x,a,low),(x,b,low),(x,b,z),(x,a,z))
        left = right+2*RADIUS
    p.finish()
    for i,x in enumerate(ARCHES):
        p = Part(1, ("Blind arch", "Centre barrel", "Northwest barrel")[i])
        # Fill just the spandrels over the semicircular soffit.
        front, back = arch(x,-D), arch(x,D)
        for a,b in zip(front[1:-2], front[2:-1]):
            p.face("Plaster", a,b,(b[0],-D,8.84),(a[0],-D,8.84))
            p.face("Plaster", (b[0],D,b[2]),(a[0],D,a[2]),(a[0],D,8.84),(b[0],D,8.84))
        if i:
            # The piers already carry the straight jambs.
            p.strip("Vault", back[1:-1], front[1:-1])
        else:
            for sign in (-1,1):
                p.wall("Plinth",x-sign*RADIUS,x+sign*RADIUS,-sign*D,0,PLINTH)
                p.face("Plinth",(x-sign*RADIUS,-sign*D,PLINTH),(x+sign*RADIUS,-sign*D,PLINTH),
                       (x+sign*RADIUS,sign*(BLIND-D),PLINTH),(x-sign*RADIUS,sign*(BLIND-D),PLINTH))
            for side in (-1,1):
                inset = arch(x, side*(D-BLIND))
                p.face("Ash", *(reversed(inset) if side < 0 else inset))
                if side < 0:
                    p.strip("Soffit", inset[1:-1], front[1:-1])
                else:
                    p.strip("Soffit", back[1:-1], inset[1:-1])
        p.finish()
    for side in (FRONT, REAR):
        sign = 1 if side == FRONT else -1
        outer = Part(1, "Mid "+SIDES[side]+" | raised archivolts", side)
        inner = Part(1, "Near "+SIDES[side]+" | stepped plaster beads", side)
        for x in ARCHES:
            # Traverse left foot, crown, right foot. A series of moulded
            # profiles steps out from the reveal and falls back to the wall.
            for p,profile in (
                (outer, ((0,0,None),(0,.085,"Ash"),(.54,.085,"Cornice"),(.54,0,"Drip"))),
                (inner, ((.02,.085,None),(.05,.144,"Ash"),(.16,.144,"Lime"),
                         (.20,.085,"Drip"),(.42,.085,"Cornice"),(.46,.154,"Ash"),
                         (.58,.154,"Lime"),(.61,0,"Drip")))):
                last = None
                for dr, relief, color in profile:
                    line = arch(sign*x, -D-relief, RADIUS+dr)
                    if last and (p is outer or color != "Cornice"):
                        p.strip(color, last, line)
                    last = line
                for zside in (1,-1):
                    cap = [(sign*x+zside*(RADIUS+dr),-D-relief,PLINTH)
                           for dr,relief,_ in profile]
                    for end in (cap[:4],cap[4:]) if p is inner else (cap,):
                        p.face("Ash", *(end if zside<0 else reversed(end)))
        outer.finish()
        inner.finish()
    p = Part(1, "Near Flush panel latch and weather strip")
    p.box("Drip", -12.72,-12.61,-D+.105,-D+.2,2.41,2.78)
    p.box("Steel", -12.7,-12.65,-D+.054,-D+.12,2.47,2.72)
    p.finish()
    p = Part(7, "Near Stainless passage rails")
    for x in ARCHES[1:]:
        for sign in (-1,1):
            y = sign*(D-.24)
            for v in (y, y-sign*1.12):
                p.box("Steel",x+.74,x+.80,v-.03,v+.03,0,1.01)
            p.bar("Frame",(x+.77,y,1),(x+.77,y-sign*1.12,1),.058)
            p.bar("Steel",(x+.77,y,.18),(x+.77,y-sign*1.12,.97),.037)
            p.bar("Frame",(x+.77,y,1),(x+1.45,y,1),.052)
    p.finish()


def openings(side, high):
    """Bay centres read along the long NE face. Keep the blank sixth bay."""
    if side in (NW, SE):
        return [(-2.28, 1.72, False), (0, 1.36, True), (2.28, 1.72, False)] if high else []
    sign = 1 if side == FRONT else -1
    if not high:
        return sorted((sign*x, 1.7, False) for x in ARCHES)
    return sorted((sign*x, width, door) for x,width,door in (
        (-13.9,1.78,True), (-10.30,1.73,False), (-6.69,1.73,False),
        (-3.10,1.73,False), (.45,1.72,True), (7.52,1.68,False),
        (11.01,1.68,False), (14.45,1.23,True)))


def windows(side, high):
    # Each band is built around its apertures. The inset pane and all four
    # returns survive even when frames and sills drop out at a distance.
    h, y = (L, -D) if side%2 == 0 else (D, -L)
    bottom, top = (GALLERY,SOFFIT) if high else (8.84,SLAB)
    label = SIDES[side]+(" | gallery" if high else " | transoms")
    wall = Part(2 if high else 1, label, side)
    bays = openings(side, high)
    start = -h
    if bays:
        mid = Part(3, "Mid "+label+" frames", side)
        near = Part(3, "Near "+label+" glazing bars", side)
        head = 13.71 if high else 9.84
        recess = .37 if high else .30
        back = y+recess
        wall.wall("Plaster", -h,h,y,head,top)
        for j,(x,width,door) in enumerate(bays):
            a,b = x-width/2, x+width/2
            sill = bottom if door else (11.79 if high else 9.08)
            wall.wall("Plaster",start,a,y,bottom,head)
            if sill > bottom:
                wall.wall("Plaster",a,b,y,bottom,sill)
            pane = "Dark" if door else ("Reflection" if high and j%3 == 2 else "Pane")
            wall.wall(pane,a,b,back,sill,head)
            perimeter = [(a,sill),(a,head),(b,head),(b,sill),(a,sill)]
            for k,((x0,z0),(x1,z1)) in enumerate(zip(perimeter,perimeter[1:])):
                wall.face(("Ochre","Vault","Blush","Ash")[k],
                          (x0,y,z0),(x0,back,z0),(x1,back,z1),(x1,y,z1))
            mid.box("Frame",a-.054,b+.054,y-.083,back+.018,sill-.055,sill+.043)
            if door:
                # Asymmetric side light on the two wider doors.
                hinge = b-1.15 if width>1.45 else a+.04
                mid.box("Cornice",hinge,hinge+.09,back-.127,back+.01,sill,head)
                mid.box("Cornice",a,b,back-.102,back+.01,head-.39,head-.30)
                near.box("Frame",hinge+.18,hinge+.22,back-.21,back-.105,sill+.91,sill+1.22)
                for z in (sill+.93,sill+1.2):
                    near.box("Steel",hinge+.18,hinge+.22,back-.13,back,z,z+.035)
                near.box("Frame",hinge+.09,b,back-.079,back+.01,sill+.05,sill+.21)
            elif high:
                mid.box("Steel",a,b,back-.091,back+.01,sill+.17,sill+.23)
                near.box("Iron",x-.025,x+.025,back-.043,back+.008,sill+.23,head)
            for u in (a+.035,b-.035):
                near.box("Frame",u-.035,u+.035,back-.08,back+.01,sill+.043,head)
            near.box("Steel",a,b,back-.06,back+.015,head-.071,head)
            if high:
                near.box("Drip",a-.037,b+.037,y-.024,y+.02,head,head+.047)
            start = b
        mid.finish()
        near.finish()
    wall.wall("Plaster",start,h,y,bottom,head if bays else top)
    wall.finish()


def gallery():
    p = Part(2,"Gallery slab | stair opening",SE)
    l,d = L+LEDGE,D+LEDGE
    outline = [(-d,-l),(1,-l),(1,-L-.86),(3.6,-L-.86),(3.6,-l),
               (3.6,-L-2.02),(4.85,-L-2.02),(4.85,-l),(d,-l),(d,l),(-d,l)]
    lower = [(x,y,SLAB) for x,y in outline]
    upper = [(x,y,GALLERY) for x,y in outline]
    p.face("Ash",*reversed(lower))
    p.face("Floor",*upper)
    p.strip("Ash",lower+lower[:1],upper+upper[:1])
    p.finish()
    for side in range(4):
        windows(side, False)
        windows(side, True)
        name = SIDES[side]
        h,y = (l,-d) if side%2 == 0 else (d-.19,-l)
        runs = [(-h,h)] if side != SE else [(-h,1),(4.85,h)]
        p = Part(2,name+" | gallery parapet",side)
        mid = Part(2,"Mid "+name+" | copings and string courses",side)
        near = Part(2,"Near "+name+" | scored plaster",side)
        for a,b in runs:
            p.box("Plaster",a,b,y,y+.19,GALLERY,PARAPET,base=False)
            mid.box("Lime",a-.021,b+.021,y-.043,y+.225,PARAPET-.06,PARAPET+.025)
            for z in (10.78,11.59):
                near.wall("Drip",a+.30,b-.30,y-.012,z,z+.019)
                near.wall("Lime",a+.30,b-.30,y-.012,z-.022,z)
            for x in (a+.30,b-.32):
                near.wall("Ash",x,x+.02,y-.012,10.78,11.59)
        p.finish()
        h,y = (L,-D) if side%2 == 0 else (D,-L)
        mid.box("Cornice",-h-.065,h+.065,y-.094,y+.025,8.68,8.82)
        start = -h-.05
        for x in sorted((1 if side==FRONT else -1)*u for u in ARCHES[1:]) if side%2==0 else ():
            mid.box("Ash",start,x-RADIUS,y-.058,y+.02,PLINTH,PLINTH+.087)
            start = x+RADIUS
        mid.box("Ash",start,h+.05,y-.058,y+.02,PLINTH,PLINTH+.087)
        for z in (8.60,8.88):
            near.box("Drip",-h,h,y-.036,y+.014,z,z+.034)
        # Narrow splayed concrete knees in the gallery shadow.
        for x in ((-17.3,-10.3,-6.7,4.0,7.52,11.01,17.3) if side%2 == 0 else (-3.3,0,4.45)):
            mid.bar("Soffit",(x,y+.04,9.92),(x,y-1.28,SLAB+.02),.18,.16)
        mid.finish()
        near.finish()
    p = Part(3,"Near Visitors | closed upper bay")
    for x in (3.15,4.83):
        p.box("Ash",x,x+.035,-D-.035,-D+.03,11.79,13.71)
    p.finish()
    p = Part(7,"Near Visitors | mineral cases and downlights")
    for i,x in enumerate(ARCHES):
        p.box("Iron",x-.131,x+.131,-D-.24,-D,8.93,9.0)
        p.box("Frame",x-.083,x+.083,-D-.215,-D-.067,9.0,9.086)
        p.box("Lens",x-.062,x+.062,-D-.204,-D-.092,9.086,9.157)
        if i != 1:
            p.box("Ash",x-.27,x-.13,-D-.128,-D+.01,8.50,8.81)
            p.bar("Steel",(x-.21,-D-.095,8.5),(x-.08,-D-.10,8.40),.027)
            p.bar("Steel",(x-.08,-D-.10,8.40),(x,-D-.132,8.93),.027)
    p.box("Steel",-7.09,-6.94,-D-.14,-D,9.56,9.99)
    p.box("Iron",-7.12,-6.91,-D-.19,-D,9.50,9.62)
    p.box("Blush",-7.08,-6.95,-D-.158,-D-.04,9.46,9.50)
    p.finish()


def service_stair():
    # The exposed yellow stair is visible in profile. Estimate two flights
    # along the SE return with a break in the gallery parapet at the head.
    y = -L
    p = Part(4,"Mid Southeast | landing brackets",SE)
    landings = ((-4.85,-3.55,4.76),(-.83,.36,7.19),(3.60,4.85,GALLERY))
    for lo,hi,z in landings:
        if z < GALLERY:
            p.box("Ash",lo,hi,y-2.02,y,z-.17,z,"Floor")
        for x in (lo+.13,hi-.13):
            p.bar("Cornice",(x,y+.02,z-.97),(x,y-1.89,z-.12),.126,.14)
    p.finish()
    rails = Part(4,"Mid Southeast | safety rails",SE)
    steps = Part(4,"Near Southeast | grated treads and guards",SE)
    for a,b,z in landings:
        for h in (.49,1.03):
            rails.box("Yellow",a,b,y-2.02,y-1.96,z+h,z+h+.052)
        for i in range(7):
            x = a+.03+(b-a-.06)*i/6
            steps.box("Yellow",x-.022,x+.022,y-2.01,y-1.97,z,z+1.04)
    for a,b,z,t,count in ((-3.55,-.83,4.76,7.19,12),(.36,3.60,7.19,GALLERY,17)):
        for outside in (y-1.99,y-.99):
            rails.bar("Iron",(a,outside,z-.09),(b,outside,t-.09),.079,.14)
            rails.bar("Yellow",(a,outside,z+1.06),(b,outside,t+1.06),.055)
            for i in [*range(0,count,2),count]:
                x,low = a+(b-a)*i/count,z+(t-z)*i/count
                steps.box("Yellow",x-.022,x+.022,outside-.022,outside+.022,low-.1,low+1.08)
        for i in range(count):
            x,high = a+(b-a)*i/count,z+(t-z)*(i+1)/count
            steps.box("Steel",x-.05,x+(b-a)/count,y-1.99,y-.99,high-.052,high)
    for i in range(11):
        v = y-.05-i*.19
        steps.box("Yellow",-4.85,-4.80,v-.022,v+.022,4.76,SLAB)
    for z in (5.78,8.23,10.21):
        rails.box("Yellow",-4.86,-4.79,y-2,y,z,z+.055)
    for z in (GALLERY+.47,GALLERY+1.06):
        rails.box("Yellow",1,3.60,y-.86,y-.805,z,z+.054)
        rails.box("Yellow",4.80,4.85,y-1.97,y-1.48,z,z+.054)
    for x in (1,2.30,3.57):
        steps.box("Yellow",x-.025,x+.025,y-.86,y-.81,GALLERY,GALLERY+1.06)
    steps.box("Ash",-4.72,-3.62,y-.083,y+.005,4.76,6.97)
    steps.box("Steel",-4.64,-3.70,y-.095,y-.081,4.79,6.88)
    steps.box("Iron",-3.83,-3.77,y-.171,y-.091,5.73,5.92)
    steps.finish()
    rails.finish()


def eaves():
    l,d = L+OVERHANG,D+OVERHANG
    p = Part(5,"Deep eaves | shaded soffit")
    p.face("Soffit",(-l,-d,SOFFIT),(-l,d,SOFFIT),(l,d,SOFFIT),(l,-d,SOFFIT))
    for h in (-1,1):
        p.wall("Cornice",-h*l,h*l,-h*d,SOFFIT,EAVE)
        p.face("Cornice",(h*l,-h*d,SOFFIT),(h*l,h*d,SOFFIT),(h*l,h*d,EAVE),(h*l,-h*d,EAVE))
    p.finish()
    p = Part(5,"Ventilated monitor and upper fascia")
    p.box("Screen",-13.71,13.71,-1.95,1.95,VENT,CAP-.34,cap=False,base=False)
    p.box("Cornice",-14.72,14.72,-2.62,2.62,CAP-.34,CAP,cap=False)
    p.finish()
    for side,name in enumerate(SIDES):
        h,depth = (l,d) if side%2 == 0 else (d,l)
        mid = Part(5,"Mid "+name+" | eave brackets",side)
        near = Part(5,"Near "+name+" | soffit battens",side)
        mid.box("Lime",-h,h,-depth-.035,-depth+.065,SOFFIT+.10,SOFFIT+.19)
        mid.box("Ash",-h,h,-depth-.025,-depth+.045,EAVE-.12,EAVE)
        stops = (-18.1,-14.76,-13.04,-9.38,-6.02,-3.86,-.86,2.42,4.95,
                 8.01,10.5,13.42,15.08,18.1) if side%2 == 0 else (-4.86,-2.35,0,2.35,4.86)
        for x in stops:
            mid.box("Lime",x-.125,x+.125,-depth-.091,-depth+.03,SOFFIT+.25,EAVE)
            near.box("Soffit",x-.117,x+.117,-depth+.06,-depth+OVERHANG+.04,SOFFIT-.125,SOFFIT+.04)
            near.bar("Ash",(x,-depth+.18,EAVE-.035),(x,-depth-.086,EAVE+.027),.18,.108)
        # Narrow service pipe below the cornice and hanging straps.
        pos = -depth+OVERHANG-.24
        near.box("Conduit",-h+OVERHANG-.24,h-OVERHANG+.24,pos-.034,pos+.034,13.92,13.98)
        for x in stops[::2]:
            near.box("Steel",x-.016,x+.016,pos-.023,pos+.023,13.95,SOFFIT)
        mid.finish()
        near.finish()
        mid = Part(5,"Mid "+name+" | monitor piers",side)
        near = Part(5,"Near "+name+" | ventilation slot dividers",side)
        h,y,n = (13.71,-1.95,5) if side%2 == 0 else (1.95,-13.71,1)
        mid.box("Ash",-h,h,y-.114,y+.03,VENT,VENT+.109)
        for j in range(n+1):
            x = -h+.23+(2*h-.46)*j/n
            mid.box("Cornice",x-.23,x+.23,y-.187,y+.02,VENT+.025,CAP-.305)
            if j<n:
                for k in (1,2):
                    v = x+k*(2*h-.46)/(3*n)
                    near.box("Soffit",v-.052,v+.052,y-.093,y+.01,VENT+.09,CAP-.32)
        near.box("Soffit",-h,h,y-.254,y+.06,CAP-.43,CAP-.33)
        near.box("Lime",-h,h,y-.71,y-.59,CAP-.23,CAP-.15)
        mid.finish()
        near.finish()


def tiles(label, side, h, depth, end, run, low, high):
    """Barrel tile rolls clipped to the four hips, with a scalloped drip edge."""
    p = Part(6, "Near "+label+" | "+SIDES[side]+" pantiles", side)
    count = round(2*h/.27)
    for i in range(count):
        x = -h+(2*i+1)*h/count
        frac = min(1, (h-abs(x)-.097)/(h-end))
        def course(t):
            y = -depth+run*t
            z = low+t*(high-low)
            return [(x+dx,y,z+dz) for dx,dz in
                    ((-.082,0),(-.037,.061),(.037,.061),(.082,0))]
        toe, head = course(-.064/run), course(frac)
        color = ("Roll","Fired","Roll","Sun","Roll","Fired","Roll")[i%7]
        p.strip(color, toe, head)
        p.face("Joint", *reversed(toe))
        p.face("Hip", *head)
    # Shallow horizontal joints between courses remain below the raised tiles.
    rows = round(dist((0,low),(run,high))/.39)
    for i in range(1,rows):
        edges = []
        for t in (i/rows,i/rows+.016/run):
            reach = h+(end-h)*t
            edges.append([(sign*reach,-depth+run*t,low+(high-low)*t+.009) for sign in (-1,1)])
        p.strip("Joint", *edges)
    p.finish()


def roof():
    tiers = (("Apron", L+OVERHANG,D+OVERHANG,13.71,1.95,EAVE,VENT),
             ("Lantern",14.72,2.62,11.83,0,CAP,RIDGE))
    for label,l,d,tl,td,z,t in tiers:
        p = Part(6,label+" | hipped roof")
        mid = Part(6,"Mid "+label+" | hip covers")
        for side in range(4):
            h,depth,end,top = (l,d,tl,td) if side%2 == 0 else (d,l,td,tl)
            # Rotate the pitch into the common roof frame.
            corners = [(-h,-depth,z),(h,-depth,z),(end,-top,t)]
            if end:
                corners.append((-end,-top,t))
            p.face("Clay", *[((x,y),(-y,x),(-x,-y),(y,-x))[side]+(a,) for x,y,a in corners])
            tiles(label, side, h, depth, end, depth-top, z, t)
        p.finish()
        for i in (-1,1):
            for j in (-1,1):
                mid.bar("Hip",(i*l,j*d,z+.047),(i*tl,j*td,t+.045),.182,.158)
        mid.finish()
    p = Part(6,"Ridge and terminal finials")
    p.box("Hip",-11.91,11.91,-.148,.148,RIDGE-.079,RIDGE+.12)
    for x in (-11.83,11.83):
        p.box("Hip",x-.115,x+.115,-.121,.121,RIDGE+.12,HEIGHT,base=False)
    p.finish()
    p = Part(6,"Near Ridge | saddle joints and finial collars")
    for i in range(-26,27):
        x = i*.437
        p.box("Fired",x-.022,x+.022,-.158,.158,RIDGE-.052,RIDGE+.14)
    for x in (-11.83,11.83):
        p.box("Fired",x-.155,x+.155,-.158,.158,RIDGE+.119,RIDGE+.188)
    p.finish()


def scan(data):
    for pattern in (b"/Users/",b"/home/",b"/private/",bytes(Path.home()),Path.home().name.encode(),
                    b"MLY|",b"github_pat_",b"access_token="):
        assert pattern not in data, "Unexpected private metadata"


def save_reopen():
    active()
    assert bpy.ops.wm.save_as_mainfile(filepath=str(BLEND),compress=False) == {"FINISHED"}
    data = BLEND.read_bytes()
    assert data.startswith(b"BLENDER")
    # Replace only the factory browser's NUL-terminated home directory.
    home = bytes(Path.home())+b"\0"
    clean = data.replace(home,b"//".ljust(len(home),b"\0"))
    scan(clean)
    if clean != data:
        BLEND.write_bytes(clean)
    assert not BLEND.with_suffix(".blend1").exists()
    bpy.ops.wm.open_mainfile(filepath=str(BLEND),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    assert scene.unit_settings.system=="METRIC" and scene.unit_settings.scale_length==1
    assert len(bpy.data.scenes)==1 and not bpy.data.libraries and not bpy.data.texts
    assert not any(im.filepath or im.packed_file for im in bpy.data.images)
    assert len(bpy.data.collections)==len(COLLECTIONS)
    for mat in bpy.data.materials:
        shader = mat.node_tree.nodes["Principled BSDF"].inputs
        assert tuple(shader["Base Color"].default_value)==tuple(mat.diffuse_color)
    print("Reopened",len(scene.objects),"parts,",len(bpy.data.materials),"materials")


def geometry(imported=False):
    bpy.context.view_layer.update()
    for obj in bpy.context.scene.objects:
        assert obj.type=="MESH" and not obj.modifiers and obj.matrix_world==Matrix.Identity(4)
        mesh = obj.data
        tier = 2 if obj.name.startswith("Near ") else int(obj.name.startswith("Mid "))
        points = [tuple(v.co) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            assert tri.area > 1e-7, obj.name
            mat = mesh.materials[tri.material_index]
            if imported:
                colors = mesh.color_attributes[0]
                indices = tri.loops if colors.domain=="CORNER" else tri.vertices
                rgba, = {tuple(colors.data[i].color) for i in indices}
                group = mat.name
            else:
                group = PALETTE[mat.name][0]
                rgba = tuple(mat.diffuse_color)
            yield tuple(points[i] for i in tri.vertices),group,rgba,tier


def signature(faces):
    # Preserve the triangle winding, material class and sRGB colour.
    def srgb(v):
        return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
    result = Counter()
    for points,group,rgba,_ in faces:
        first = points.index(min(points))
        result[points[first:]+points[:first],group,tuple(map(srgb,rgba))] += 1
    return result


def verify(label, faces, budget):
    assert len(faces)<=budget, (label,len(faces))
    points = {}
    indices = [tuple(points.setdefault(p,len(points)) for p in tri) for tri,*_ in faces]
    extent = [INVERSE @ (Vector(p)-CENTRE) for p in points]
    assert min(p.z for p in extent)==0 and abs(max(p.z for p in extent)-HEIGHT)<.001
    over = (max(abs(p.x) for p in extent)-L, max(abs(p.y) for p in extent)-D)
    assert max(over)<=2.2, over
    feet = [Vector(p) for p in points if p[2]==0]
    for corner in (A,B,C,F):
        assert min((p-corner).length for p in feet)<.0001
    assert all(abs(p.x)<=L+.0001 and abs(p.y)<=D+.0001 for p in extent if p.z==0)
    tree = BVHTree.FromPolygons(list(points),indices,all_triangles=True)
    for sign in (-1,1):
        def sight(x,z):
            return tree.ray_cast(xyz(x, -sign*(D+3), z), sign*V, 2*D+6)[3]
        for x in ARCHES[1:]:
            for dx in (-1.24,0,1.24):
                for z in (.03,.89,1.65,4.25):
                    assert sight(x+dx,z) is None,(label,x+dx,z)
            assert sight(x,SPRING+RADIUS-.04) is None
            assert sight(x,SPRING+RADIUS+.04) is not None
            for dx in (-1.54,1.54):
                assert sight(x+dx,1.65) is not None
        assert abs(sight(ARCHES[0],1.65)-3-BLIND)<.001
        assert abs(sight(.45,12.55)-3-.37)<.001
        assert abs(sight(-4.72,12.55)-3)<.001
    print(label, len(faces), "triangles | max projections", *(round(f,3) for f in over),
          "| corners, two clear passages, blind arch and glazing checked")


def export(triangles):
    active()
    bpy.ops.object.select_all(action="DESELECT")
    mesh = bpy.data.meshes.new(TITLE)
    points = {}
    faces = [tuple(points.setdefault(p,len(points)) for p in tri) for tri,*_ in triangles]
    mesh.from_pydata(list(points),[],faces)
    for group in GROUPS:
        mesh.materials.append(material(group,group,(1,1,1)))
    colors = mesh.color_attributes.new(name="Finish",type="BYTE_COLOR",domain="CORNER")
    mesh.color_attributes.active_color_index = 0
    for i,(_,group,rgba,_) in enumerate(triangles):
        mesh.polygons[i].material_index = list(GROUPS).index(group)
        for j in range(3):
            colors.data[3*i+j].color = rgba
    mesh.update()
    assert not mesh.validate(verbose=True), "Duplicate export geometry"
    obj = bpy.data.objects.new(TITLE,mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    assert bpy.ops.export_scene.gltf(
        filepath=str(GLB), export_format="GLB", use_selection=True, export_yup=True,
        export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_normals=True,
        export_texcoords=False, export_image_format="NONE", export_copyright=CREDIT,
        export_animations=False, export_extras=False) == {"FINISHED"}
    data = GLB.read_bytes()
    scan(data)
    doc = json.loads(data[20:20+int.from_bytes(data[12:16],"little")])
    assert doc["asset"]["copyright"]==CREDIT
    assert not doc.get("images") and not doc.get("textures") and not doc.get("extensionsRequired")
    assert all("uri" not in b for b in doc["buffers"])
    assert len(doc["meshes"])==1 and len(doc["meshes"][0]["primitives"])==4
    print("GLB bytes",len(data))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(GLB))=={"FINISHED"}
    imported = list(geometry(True))
    verify("GLB",imported,20000)
    assert signature(triangles)==signature(imported)
    print("Reimport matches oriented triangles, colours and finishes")


def main():
    assert bpy.app.background
    setup()
    arcade()
    gallery()
    service_stair()
    eaves()
    roof()
    save_reopen()
    triangles = list(geometry())
    for tier,(name,budget) in enumerate((("Far",1000),("Mid",5000),("Near",20000))):
        verify(name,[f for f in triangles if f[3]<=tier],budget)
    export(triangles)


if __name__=="__main__":
    main()
