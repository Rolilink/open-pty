# SPDX-License-Identifier: GPL-3.0-or-later
"""Biomuseo, Amador • Z1 #1238. Build with bpy 5.3.1, shapely 2.1.2.

Independent architectural study. The envelope, access nodes and site frame
are map facts. Wing divisions, roof folds, height, colour sequence, concealed
returns, structure and fenestration are estimates, see biomuseo.sources.json.
Open PTY, 2027-01-01. Material, verification and batch export helpers adapted
from models/casco/mirador.py for per-face finishes and folded surfaces.
"""
from collections import Counter
import json
from math import ceil, cos, pi, sin
from pathlib import Path
import os

import bpy
from mathutils import Vector
from shapely import Polygon, LineString, Point, constrained_delaunay_triangles, union_all
from shapely.geometry.polygon import orient

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Biomuseo • Amador"
NOTICE = ("Plan © OpenStreetMap contributors, ODbL 1.0, openstreetmap.org/copyright. "
          "Original geometry © Open PTY, CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. "
          "See biomuseo.sources.json.")
DECK = 3.10
# https://www.openstreetmap.org/way/74450873/history/18 (2024-09-05)
# [east + 2724, 4211 - south], metres, clockwise from the east notch.
RING = [
    (27.785, -12.023), (26.982, -10.463), (20.406, -10.806), (20.835, -16.9),  # 0
    (22.991, -15.827), (24.981, -16.06), (26.553, -16.978), (28.082, -19.201),  # 4
    (27.961, -24.023), (34.636, -29.321), (31.887, -35.149), (32.602, -37.516),  # 8
    (35.362, -46.309), (21.792, -53.775), (17.195, -54.029), (11.587, -42.04),  # 12
    (7.243, -39.452), (6.484, -32.594), (4.318, -30.825), (3.559, -28.679),  # 16
    (3.911, -26.058), (1.041, -27.053), (-2.896, -25.969), (-6.558, -24.952),  # 20
    (-7.701, -24.642), (-9.274, -29.122), (-20.71, -24.941), (-19.149, -20.362),  # 24
    (-16.587, -16.226), (-15.278, -13.693), (-16.927, -12.399), (-14.057, -9.357),  # 28
    (-20.084, -2.821), (-28.221, -10.651), (-28.815, -10.01), (-37.029, -13.87),  # 32
    (-37.777, -10.707), (-39.691, -4.48), (-38.965, 4.335), (-29.035, 9.567),  # 36
    (-26.231, 6.492), (-23.394, 16.291), (-13.09, 14.002), (-15.212, 17.729),  # 40
    (-17.807, 36.863), (-15.993, 37.206), (-19.589, 50.942), (-5.403, 54.858),  # 44
    (-1.466, 42.216), (1.723, 42.913), (2.097, 37.659), (4.967, 36.454),  # 48
    (5.363, 28.513), (10.74, 26.887), (12.962, 30.459), (9.52, 31.477),  # 52
    (9.575, 45.003), (22.749, 41.143), (20.747, 32.782), (18.427, 29.464),  # 56
    (24.431, 26.157), (25.553, 25.537), (20.956, 18.127), (21.462, 17.397),  # 60
    (16.942, 13.371), (20.494, 8.56), (24.189, 3.561), (39.936, 4.778),  # 64
    (40.321, -2.776), (39.299, -2.865), (39.706, -7.742),  # 68
]
SITE = Polygon(RING)
EAST = RING[65]
NORTH = (20.967, 31.886)
SOUTH = RING[23]
Z = Vector((0, 0, 1))
FINISHES = {
    "Concrete": (.83, 0, {"Pier":"c4b8a7", "Ash":"a39c91", "Stone":"ddd3c2",
                      "Pebble":"907c65", "Joint":"716861"}),
    "Paint": (.46, .12, {"Poppy":"e23837", "Berry":"b62640", "Mango":"ee7524",
                         "Gold":"ffba1c", "Lemon":"ffdc38", "Lime":"98be3c",
                         "Leaf":"4c9e51", "Lagoon":"0ba7cf", "Ocean":"1762bf",
                         "Marine":"164588"}),
    "Metal": (.39, .35, {"Pearl":"eee9de", "Satin":"b2b9b7", "Web":"858f93",
                        "Graphite":"3d494f", "Flute":"505a61", "Shadow":"212c32"}),
    "Glass": (.2, .22, {"Sky":"268aa7", "Teal":"12617a", "Dusk":"254453"}),
}
materials = {}
parts = {}


def check_active():
    shared = os.getenv("OPEN_PTY_PAUSE")
    if (ROOT / ".cache/PAUSE").exists() or (shared and Path(shared).exists()):
        raise RuntimeError("Open PTY paused")


def paint(name, rgba, batch):
    rough, metallic, _ = FINISHES[batch]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.roughness = rough
    mat.metallic = metallic
    mat["finish"] = batch
    mat.use_backface_culling = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metallic
    return mat



def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.name = NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    scene.unit_settings.scale_length = 1
    scene["survey"] = NOTICE
    scene["datum"] = "X east, Y north, Z world height, origin [-2724,4211], deck +3.10 m"
    scene["envelope"] = "OSM w74450873 v18. All architectural heights estimated."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 112
                view.region_3d.view_location = (0, 0, 8)
                view.shading.color_type = "MATERIAL"


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


def at(p, z):
    return Vector((p[0], p[1], z))


class Part:
    """Editable solids and surface trim. CCW lower ring seen from above."""
    def __init__(self, group, name):
        self.group, self.name = group, name
        self.verts, self.faces, self.colors = [], [], []

    def solid(self, bottom, top, color, sides=None, caps=None, underside=None):
        n, i = len(bottom), len(self.verts)
        self.verts.extend(bottom)
        self.verts.extend(top)
        for face in [range(n)] if caps is None else caps:
            if underside is not False:
                self.faces.append(tuple(i+k for k in reversed(face)))
                self.colors.append(underside or color)
            self.faces.append(tuple(i+n+k for k in face))
            self.colors.append(color)
        for k in range(n):
            if sides and not sides[k]:
                continue
            a, b = i+k, i+(k+1)%n
            self.faces.append((a, b, b+n, a+n))
            self.colors.append(sides[k] if sides else color)

    def slab(self, points, low, high, color, sides=None, underside=None):
        # Vertical extrusion with explicit cap diagonals for all concave
        # plans. The streaming reader also accepts these triangular caps.
        poly = Polygon(points)
        assert poly.is_valid and poly.exterior.is_ccw, (self.name, points)
        index = {tuple(p): i for i,p in enumerate(points)}
        caps = [[index[p] for p in orient(t).exterior.coords[:-1]]
                for t in constrained_delaunay_triangles(poly).geoms]
        def layer(h):
            return [at(p, h(p) if callable(h) else h) for p in points]
        self.solid(layer(low), layer(high), color, sides, caps, underside)

    def beam(self, a, b, width, color, depth=None, tri=False, bearing=None, caps=True):
        a, b = Vector(a), Vector(b)
        axis = (b-a).normalized()
        ref = Z if abs(axis.z)<.995 else Vector((1,0,0))
        u = axis.cross(ref).normalized() * (width/2)
        v = axis.cross(u).normalized() * ((depth or width)/2)
        section = (-u-v, u-v, v) if tri else (-u-v, u-v, u+v, -u+v)
        end = [b+d for d in section]
        if bearing:
            # Cope each head to the inclined steel skin. Stop within it.
            for i,pt in enumerate(end):
                lo,hi = -2.,1.
                for _ in range(18):
                    t = (lo+hi)*.5
                    sample = pt+axis*t
                    if sample.z < bearing.height(sample.xy)-.17:
                        lo = t
                    else:
                        hi = t
                assert -1.99<lo<.99, (bearing.name,pt)
                end[i] = pt+axis*lo
        self.solid([a+d for d in section], end, color, caps=None if caps else [])

    def face(self, color, *points):
        i = len(self.verts)
        self.verts.extend(points)
        self.faces.append(tuple(range(i,i+len(points))))
        self.colors.append(color)

    def strip(self, a, b, width, color, normal, rise=0):
        # Single-sided pressed trim on a solid substrate. Raise the crown
        # of the standing seam. The soffit joint only needs its dark face.
        u = normal.cross(b-a).normalized()*(width*.5)
        i = len(self.verts)
        self.verts.extend([a-u,b-u,b+u,a+u])
        if rise:
            self.verts.extend([a+rise*normal,b+rise*normal])
            self.faces.extend([(i,i+1,i+5,i+4),(i+4,i+5,i+2,i+3)])
            self.colors.extend([color,color])
        else:
            self.faces.append((i,i+1,i+2,i+3))
            self.colors.append(color)

    def finish(self):
        if not self.faces:
            return
        mesh = bpy.data.meshes.new(self.name)
        centre = sum(self.verts, Vector((0,0,0))) / len(self.verts)
        mesh.from_pydata([v-centre for v in self.verts], [], self.faces)
        slots = list(dict.fromkeys(self.colors))
        for name in slots:
            mesh.materials.append(materials[name])
        for f,c in zip(mesh.polygons,self.colors):
            f.material_index = slots.index(c)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        self.group.objects.link(obj)
        obj.location = centre


def part(group, name):
    key = (group, name)
    if key not in parts:
        parts[key] = Part(group, name)
    return parts[key]


def arc(i, j):
    return RING[i:j+1] if j>=i else RING[i:]+RING[:j+1]


def ring(poly):
    return list(orient(poly).exterior.coords[:-1])


def pieces(geom, kind):
    if not geom.is_empty:
        if geom.geom_type == kind:
            yield geom
        elif hasattr(geom, 'geoms'):
            for item in geom.geoms:
                yield from pieces(item, kind)


class Fold:
    """A continuous sheet bent at oblique crease lines, with its own fall.

    Across the creases t = a*x+b*y controls the pitches. Along them u runs
    in metres. Adjacent sheets can have different elevations at a cut.
    """
    def __init__(self, name, plan, direction, profile, fall, colors, public=False):
        self.name, self.plan = name, Polygon(plan)
        assert self.plan.is_valid, name
        a,b = direction
        self.t = Vector((a,b))
        self.u = Vector((b,-a)).normalized()
        self.fall, self.public = fall, public
        self.profile = profile
        self.origin = self.u.dot(self.plan.centroid.coords[0])
        self.plates = []
        for (lo,_),(hi,_),color in zip(profile[:-1],profile[1:],colors,strict=True):
            strip = Polygon([self.xy(t,u) for t,u in ((lo,-100),(hi,-100),(hi,100),(lo,100))])
            for poly in pieces(self.plan.intersection(strip), "Polygon"):
                if poly.area>.001:
                    self.plates.append(poly)
                    self.panel(poly, color)
        assert abs(sum(p.area for p in self.plates)-self.plan.area)<.001, name

    def xy(self,t,u):
        # Use double precision here to keep strip boundaries coincident.
        a,b = self.t
        return (a*t/(a*a+b*b)+u*self.u.x, b*t/(a*a+b*b)+u*self.u.y)

    def height(self,p):
        t = self.t.dot(p)
        for (x,h),(y,k) in zip(self.profile,self.profile[1:]):
            if t<=y+.0001:
                return h+(k-h)*(t-x)/(y-x)+self.fall*(self.u.dot(p)-self.origin)
        raise ValueError((p,self.name))

    def seat(self,p,d=.22):
        return at(p,self.height(p)-d)

    def panel(self, poly, color):
        pts = ring(poly)
        part(roofs,self.name+" • "+color).slab(
            pts,lambda p:self.height(p)-.22,self.height,color,[None]*len(pts),"Web")
        # Keep both skins at every scale. Omit the narrow vertical closure
        # at district scale and omit invisible faces inside folds entirely.
        lip = part(roofs,"Mid "+self.name+" • eave returns")
        # A visible recess between the metal lip and the lower flange.
        frame = part(trusses,"Mid "+self.name+" • edge girders")
        trim = part(trusses,"Near "+self.name+" • folded flashings")
        for p,q in zip(pts,pts[1:]+pts[:1]):
            d = (Vector(q)-Vector(p)).normalized()
            # Shared fold beams belong to one panel only.
            shared = self.plan.boundary.distance(Point((Vector(p)+Vector(q))*.5))>.001
            if not shared:
                lip.face("Pearl",self.seat(p),self.seat(q),self.seat(q,0),self.seat(p,0))
            if shared and self.u.dot(d)<0:
                continue
            if (Vector(q)-Vector(p)).length<.55:
                continue
            a,b = self.seat(p,.43),self.seat(q,.43)
            girder = frame if self.public or (not shared and (Vector(q)-Vector(p)).length>5) else trim
            girder.beam(a,b,.19,"Satin",.48)
            down = (b-a).normalized().cross((b-a).cross(Z).normalized())
            trim.strip(a+.246*down,b+.246*down,.34,"Pearl",down)
            if not shared:
                out = at(d,0).cross(Z)
                trim.strip(a+.3*Z+.105*out,b+.3*Z+.105*out,.095,"Graphite",out)

        # Standing ribs run down each pitch. Shorter, closer flutes above
        # the pedestrian route read against the deep silver truss webs.
        ribs = part(roofs,"Near "+self.name+" • seams and soffit corrugation")
        u0,u1 = min(self.u.dot(p) for p in pts),max(self.u.dot(p) for p in pts)
        top = [self.seat(p,0) for p in pts]
        normal = (top[1]-top[0]).cross(top[2]-top[0]).normalized()
        if normal.z<0:
            normal.negate()
        count = max(1,ceil((u1-u0)/(1.18 if self.public else 1.55)))
        for i in range(count):
            u = u0+(i+.5)*(u1-u0)/count
            for p,q in self.section(poly,u):
                a,b = self.seat(p,.008),self.seat(q,.008)
                d = (b-a).normalized()*.128
                ribs.strip(a+d,b-d,.085,color,normal,.062)
            for j in range(3 if self.public else 1):
                v = u+(j-1)*(u1-u0)/count/3 if self.public else u
                for r,s in self.section(poly,v):
                    ribs.strip(self.seat(r,.238),self.seat(s,.238),.072,"Flute",-normal)
        bays = max(1,ceil((u1-u0)/(4.8 if self.public else 7)))
        for i in range(1,bays):
            for p,q in self.section(poly,u0+i*(u1-u0)/bays):
                trim.beam(self.seat(p,.405),self.seat(q,.405),.16,"Pearl",.43)
                a,b = self.seat(p,.405),self.seat(q,.405)
                down = (b-a).normalized().cross((b-a).cross(Z).normalized())
                trim.strip(a+.222*down,b+.222*down,.28,"Satin",down)

    def section(self,poly,u):
        axis = LineString([self.xy(t,u) for t in (-100,100)])
        for line in pieces(poly.intersection(axis),"LineString"):
            if line.length>.32:
                yield line.coords[0],line.coords[-1]


def envelope():
    # Set out the long arms from the exterior corners. Short internal
    # joins and the offset sheets around the central skylight are inferred.
    A,B,C,D = (6,-12),(15,-8),(7,-21),(15,-33)
    E,F,G = (-10,-5),(-9,11),(-16,7)
    H,I,J = (4,18),(10,14),(12,6)
    K,L = (0,37),(0,-6)
    W = {}
    def add(key,*args):
        W[key] = Fold(*args)

    add("tail","Southern point",arc(10,15)+[D],(1,-.32),
        [(20,10),(27,14.5),(34,11.7),(45,16.2),(55,11)],.13,
        ["Gold","Mango","Ocean","Marine"])
    add("red","Scarlet gallery", [A,B]+arc(2,10)+[D]+arc(15,20)+[C],(.27,1),
        [(-40,10),(-22,14.4),(-16.6,11.9),(-11.5,19.6),(-4,14),(2,15)],.078,
        ["Berry","Poppy","Poppy","Berry","Mango"],True)
    add("south","Garden court",arc(20,31)+[E,L,A,C],(1,-.21),
        [(-20,10.1),(-4,14),(3,10.5),(14,15.5)],-.13,
        ["Leaf","Lime","Gold"])
    add("west","Canal prow",arc(32,40)+[G],(-.48,1),
        [(-4,9.1),(9,15.8),(16,12.6),(30,15.1)],.146,
        ["Ocean","Lagoon","Leaf"])
    add("elbow","West cleft",[G]+arc(40,42)+[F,E,RING[31],RING[32]],(1,.46),
        [(-35,13),(-15,12),(-8,17.2),(2,10.2)],.135,["Mango","Gold","Lemon"])
    add("tip","High north return",arc(45,48)+[K],(1,-.55),
        [(-52,10),(-41,14.7),(-25,10),(-19,12)],-.10,["Leaf","Lime","Gold"])
    add("spine","Northern spine",arc(42,45)+[K]+arc(48,52)+[H,F],(1,.18),
        [(-16,10.7),(-11,12.1),(-5,17.8),(4,12.4),(13,14)],.18,
        ["Marine","Ocean","Poppy","Berry"])
    add("cafe","Terrace lantern",arc(54,59),(.5,1),
        [(34,10),(39,13.6),(45,10.6),(54,11.3)],-.12,
        ["Mango","Poppy","Gold"])
    add("north","North portico",arc(52,54)+arc(59,63)+[I,H],(-.36,1),
        [(8,8.8),(14,10.9),(18,10.3),(22,14.1),(30,10)],-.07,
        ["Lagoon","Ocean","Poppy","Berry"],True)
    add("link","Blue saddle",[RING[63],RING[64],RING[65],J,I],(.75,1),
        [(14,10.7),(21.2,8.9),(26,12.4),(35,10)],.12,
        ["Lagoon","Ocean","Marine"],True)
    add("east","East butterfly",[J]+arc(65,2)+[B],(.14,1),
        [(-10,10.6),(-3,13.7),(.6,9.8),(6,10.3),(12,7.1)],-.062,
        ["Berry","Poppy","Poppy","Mango"],True)
    # Vary the plan and the height of the laps independently. Leave
    # daylight slots between the fans looking up from the concourse.
    add("sun","Atrium sunbreak",[E,F,(4.8,18),(2,4.8),(-1.5,1.4),(1,-7),L],(1,.32),
        [(-14,14),(-6,21.4),(-2,18),(12,23.1)],.116,
        ["Mango","Gold","Lemon"],True)
    add("crest","Atrium crest",[(1,3.8),(3.5,18.4),I,J,(14,0),(5,1.9)],(-.33,1),
        [(-6,15),(3,21.8),(9,19.2),(14.5,23.6),(20,15)],-.16,
        ["Poppy","Berry","Poppy","Gold"],True)
    add("kite","Atrium kite",[L,(-2,1.9),(3.2,-.45),(13.7,1.8),B,A],(.36,1),
        [(-11,12.5),(-4,18),(.3,15),(7,17.9)],.23,["Marine","Lagoon","Ocean"],True)

    canopy = union_all([w.plan for w in W.values()])
    print("Roof plan m², centroid XY, openings m²", canopy.area,
          canopy.centroid.coords[0], SITE.difference(canopy).area)
    assert canopy.difference(SITE).area<.01 and SITE.difference(canopy).area<28
    return W


def facade(roof, plan, finish, lights, entrance=None):
    """Continuous perimeter rising to the folded roof.

    Each opening cuts through the exterior plane. Four reveal faces carry
    the recess back to the glass. Indices follow the CCW wall schedule.
    """
    assert Polygon(plan).exterior.is_ccw and roof.plan.covers(Polygon(plan)), roof.name
    body = part(walls,roof.name+" • shell")
    joins = part(walls,"Near "+roof.name+" • formwork and panel joints")
    frame = part(walls,"Mid "+roof.name+" • window surrounds")
    detail = part(walls,"Near "+roof.name+" • window fittings")
    for i,(p,q) in enumerate(zip(plan,plan[1:]+plan[:1])):
        delta = Vector(q)-Vector(p)
        width,axis = delta.length,delta.normalized()
        out = at(axis,0).cross(Z)

        def point(t,h,depth=0):
            return at(Vector(p)+axis*t,h)+out*depth

        def panel(x,y,base,top,color,d=0):
            body.face(color,point(x,base,d),point(y,base,d),point(y,top,d),point(x,top,d))

        # Continue the enclosure through the sloping head and each
        # intermediate fold. No wall extends above the corrugated lining.
        cuts = [0,width]
        t0,dt = roof.t.dot(p),roof.t.dot(axis)
        if abs(dt)>.0001:
            cuts += [(t-t0)/dt for t,_ in roof.profile if .01<(t-t0)/dt<width-.01]
        cuts.sort()
        def head(t):
            return roof.height(point(t,0).xy)-.215

        door = i==entrance
        sill,lintel = (DECK,6.62) if door else {
            "Poppy":(4.94,8.08), "Lime":(6.28,7.92), "Mango":(4.34,7.1),
            "Ocean":(5.6,8.38), "Marine":(5.84,8.2), "Leaf":(4.7,6.72)
        }[finish]
        if i not in lights and not door:
            lintel = DECK
        assert min(map(head,cuts))>lintel+.12, (roof.name,i)
        if not door:
            panel(0,width,0,DECK,"Pier")
        section = Polygon([(0,lintel),(width,lintel)]+[(x,head(x)) for x in reversed(cuts)])
        for tri in constrained_delaunay_triangles(section).geoms:
            body.face(finish,*(point(*v) for v in ring(tri)))
        divisions = ceil(width/2.08)
        for j in range(1,divisions):
            x = width*j/divisions
            if not door:
                joins.strip(point(x,.15,.012),point(x,DECK,.012),.038,"Ash",out)
            joins.strip(point(x,lintel+.05,.012),point(x,head(x)-.05,.012),.027,"Shadow",out)
        for h in (() if door else (1.34,2.71)):
            joins.strip(point(0,h,.014),point(width,h,.014),.028,"Joint",out)
        if lintel==DECK:
            continue

        a,b = (.9,width-.9) if door else (width*.17,width*.84)
        depth = 1.04 if door else .46
        if not door:
            panel(0,width,DECK,sill,finish)
        panel(0,a,sill,lintel,finish)
        panel(b,width,sill,lintel,finish)
        opening = [(a,sill),(b,sill),(b,lintel),(a,lintel)]
        for j,(u,v) in enumerate(zip(opening,opening[1:]+opening[:1])):
            body.face("Ash" if j==0 else "Graphite",point(*u),point(*v),
                      point(*v,-depth),point(*u,-depth))
        panel(a,b,sill,lintel,"Dusk" if door else "Sky",-depth)
        for h in ((lintel-.06,) if door else (sill+.057,lintel-.06)):
            frame.beam(point(a,h,-.1),point(b,h,-.1),.36,"Satin",.112)
        n = max(4,ceil((b-a)/1.65))
        if door:
            n += n%2
        for j in range(n+1):
            x = a+(b-a)*j/n
            detail.beam(point(x,sill,-depth+.07),point(x,lintel,-depth+.07),.105,"Graphite")
            detail.strip(point(x,sill,-depth+.128),point(x,lintel,-depth+.128),.038,"Pearl",out)
            if j%3==1 and j<n:
                body_width = (b-a)/n
                detail.face("Teal",point(x,sill,-depth+.012),point(x+body_width,sill,-depth+.012),
                            point(x+body_width,lintel,-depth+.012),point(x,lintel,-depth+.012))
        if door:
            center = (a+b)*.5
            detail.beam(point(a,5.65,-depth+.1),point(b,5.65,-depth+.1),.105,"Satin")
            for offset in (-.14,.14):
                x = center+offset
                detail.beam(point(x,3.8,-depth+.2),point(x,4.6,-depth+.2),.056,"Pearl")
                for h in (3.85,4.55):
                    detail.beam(point(x,h,-depth),point(x,h,-depth+.2),.047,"Satin")
            detail.beam(point(a,3.19,-depth+.04),point(b,3.19,-depth+.04),.09,"Graphite",.17)


def galleries(w):
    facade(w["tail"],[(15,-42),(19,-51),(30.9,-45.6),(29,-36.6),(17,-35.5)],
           "Mango",{1,3})
    facade(w["red"],[(8,-30),(14,-32),(29.8,-32.7),(26,-26.7),(25.6,-18.4),
                     (18,-19),(16.6,-12),(8,-14)],"Poppy",{3,4},6)
    facade(w["south"],[(-17.5,-23.1),(-11.1,-25.6),(-9.4,-17),(-11,-10.8),(-14,-15)],
           "Leaf",{0,3},2)
    facade(w["west"],[(-35.8,-10.4),(-28,-8.2),(-21.6,-1.6),(-20.5,4.7),
                      (-29.1,6.7),(-36.7,3.3)],"Ocean",{3,5})
    facade(w["elbow"],[(-22,8.3),(-14,7.6),(-16.8,-3),(-14,-6),(-11,-3.6),
                       (-10.5,10),(-21.6,13.6)],"Mango",{5},4)
    facade(w["tip"],[(-14.5,38.7),(-3.4,39.6),(-7,52.3),(-16.6,49.2)],
           "Lime",{1,2})
    facade(w["spine"],[(-12.5,17),(-8.5,13.7),(1.9,18.8),(2.7,33.2),(-14.7,35.1)],
           "Marine",{2,4},1)
    facade(w["cafe"],[(10.8,33),(16,32.1),(19.6,40),(11.2,42.6)],"Mango",{1,2},0)


# Unrailed mouths. Stair runs and the approach ramp belong to the route
# layer. End the threshold on its side of each join.
DECK_PLAN = [
    RING[24],SOUTH,RING[22],RING[21],(5,-20),(8,-14),(16.6,-12),RING[2],
    RING[1],(37.8,-6.9),(38.4,3.1),RING[66],EAST,RING[64],RING[62],
    RING[61],RING[60],(21.45,28.2),(22.407,31.481),NORTH,(19.527,32.291),
    (16,32.1),(10.8,33),RING[54],RING[53],(5.8,27.4),(4.1,20),
    (1.9,18.8),(-8.5,13.7),(-10.5,10),(-11,-3.6),(-11,-10.8),(-9.4,-17)
]


def concourse():
    slab = part(foundation,"Atrium and east terrace • retaining walls")
    # Skip buried end faces where the foundations meet at the five doors.
    sides = [None if i in (5,21,27,29,31) else "Pier" for i in range(len(DECK_PLAN))]
    slab.slab(DECK_PLAN,0,DECK,"Stone",sides,False)
    fascia = part(foundation,"Near Slab lip and form ties")
    guard = part(terrace,"Mid Terrace handrails")
    rails = part(terrace,"Near Brushed rails and stanchions")
    for i,(a,b) in enumerate(zip(DECK_PLAN,DECK_PLAN[1:]+DECK_PLAN[:1])):
        if i in (0,5,15,18,19,21,27,29,31):
            continue
        p,q = at(a,DECK),at(b,DECK)
        axis = (q-p).normalized()
        out = axis.cross(Z)
        fascia.beam(p-.14*Z,q-.14*Z,.14,"Ash",.24)
        for j in range(1,ceil((q-p).length/2.25)):
            v = p.lerp(q,j/ceil((q-p).length/2.25))+.018*out
            fascia.strip(v-2.95*Z,v-.21*Z,.036,"Joint",out)
        # Leave each landing clear of the first rail post.
        if i==1:
            p,q = p+1.2*axis,q-1.1*axis
        elif i==2:
            p += 1.1*axis
        elif i==11:
            q -= 3*axis
        elif i==12:
            p += 3*axis
        elif i==16:
            p += 1.12*axis
        p,q = p-.09*out,q-.09*out
        guard.beam(p+1.09*Z,q+1.09*Z,.079,"Satin")
        for z in (.23,.4,.57,.74,.91):
            rails.beam(p+z*Z,q+z*Z,.034,"Web",tri=True)
        bays = ceil((q-p).length/1.8)
        for j in range(bays+1):
            c = p.lerp(q,j/bays)
            post = guard if j in (0,bays) else rails
            post.beam(c,c+Z*1.1,.062,"Satin",caps=False)

    # Set the low garden edge in board-formed concrete and recess the
    # pebble fill under the shoes. Keep it outside the circulation lines.
    for i,(x,y) in enumerate(BEDS):
        bed = part(terrace,f"Mid Atrium bed {i+1}")
        outline = [(x-1.8,y-.86),(x+1.68,y-1.16),(x+2.11,y+.6),(x-1.56,y+1)]
        bed.slab(outline,DECK,3.22,"Pebble")
        for p,q in zip(outline,outline[1:]+outline[:1]):
            bed.beam(at(p,3.31),at(q,3.31),.17,"Pier",.42)
        # Pair of recessed lights, in the aggregate on either side.
        light = part(terrace,"Near Bed uplight rings")
        for sign in [-1,1]:
            center = Vector((x+sign*1.12,y))
            light.slab(circle(center,.14,8),3.22,3.29,"Stone",["Graphite"]*8)


def circle(c,r,n):
    return [(c[0]+r*cos(2*pi*i/n),c[1]+r*sin(2*pi*i/n)) for i in range(n)]


BEDS = [(-4,4),(8,-5.1),(8,11.1)]

def trestle(roof, foot, targets):
    """Three inclined struts, each with a steel shoe and double rivet line."""
    name = roof.name
    base = at(foot,3.45)
    legs = part(structure,name+" • trestle")
    shoe = part(structure,"Mid "+name+" • sockets")
    plate = part(structure,"Near "+name+" • splice plates and rivets")
    # Bed tops are 3.22 m. Let the plate bear through the stone cap to
    # the 3.10 m concourse, including the coarser view without the fill.
    shoe.beam(at(foot,DECK),base+.055*Z,1.32,"Ash")
    shoe.beam(base+.055*Z,base+.131*Z,1.01,"Graphite")
    for i,p in enumerate(targets):
        assert roof.plan.contains(Point(p))
        head = roof.seat(p,.145)
        origin = base-.35*Z+at((Vector(p)-Vector(foot)).normalized(),0)*.3
        legs.beam(origin,head,.34,"Graphite",.44,bearing=roof,caps=False)
        axis = (head-origin).normalized()
        ref = Z if abs(axis.z)<.995 else Vector((1,0,0))
        u = axis.cross(ref).normalized()
        v = axis.cross(u).normalized()
        for sign in [-1,1]:
            edge = origin+axis*.49+u*sign*.184
            plate.beam(edge+axis*.12,edge+axis*1.26,.044,"Web",.425)
            if sign==1 or i==1:
                for j in range(6):
                    for k in (-.125,.125):
                        c = edge+axis*(.23+.177*j)+v*k
                        plate.beam(c,c+u*sign*.069,.056,"Graphite",tri=True)
            seam = origin+sign*v*.22
            plate.beam(seam,seam+axis*((head-origin).length-.65),.413,"Web",.04)
        shoe.beam(head-.91*axis,head-.52*axis,.46,"Satin",.52)


def pier(w, xy, height, seats, round_shaft=False):
    title = "Branch pier %g E %g N"%xy
    post = part(structure,title)
    joint = part(structure,"Near "+title+" • casting lines")
    cap = part(structure,"Mid "+title+" • capital")
    root = at(xy,height)
    if round_shaft:
        post.slab(circle(xy,.62,8),DECK,height,"Pier",underside=False)
    else:
        post.beam(at(xy,DECK),root,1.06,"Pier",caps=False)
        post.face("Pier",*(root+Vector((x,y,0)) for x,y in
                           [(-.53,-.53),(.53,-.53),(.53,.53),(-.53,.53)]))
        for d in (Vector((1,0,0)),Vector((0,1,0)),Vector((-1,0,0)),Vector((0,-1,0))):
            u = Z.cross(d)
            for k in range(1,ceil((height-DECK)/1.34)):
                c = at(xy,DECK+1.34*k)+d*.539
                joint.strip(c-.52*u,c+.52*u,.025,"Ash",d)
                for side in (-1,1):
                    tie = c-.22*Z+.34*side*u
                    joint.strip(tie-.024*u,tie+.024*u,.048,"Joint",d)
    cap.beam(root-.15*Z,root+.14*Z,.79,"Satin")
    for key,p in seats:
        roof = w[key]
        assert roof.plan.contains(Point(p)), (key,p)
        end = roof.seat(p,.13)
        post.beam(root,end,.34,"Satin",.39,tri=True,bearing=roof,caps=False)
        d = (end-root).normalized()
        joint.beam(root+d*.14,root+d*.85,.37,"Web",.39)
        joint.beam(end-d*1.4,end-d*.88,.36,"Pearl",.41)


def webbing(w):
    for key,bed,points in [
        ("sun",BEDS[0],[(-8.2,5),(-3.3,-2.4),(-1.8,9.2)]),
        ("kite",BEDS[1],[(2,-4.4),(9,-8.4),(12,-1.2)]),
        ("crest",BEDS[2],[(5.45,15),(9.1,11.4),(5.4,5.2)]),
    ]:
        trestle(w[key],bed,points)
    pier(w,(33,-2.4),6.58,[("east",(38,-4.2)),("east",(28,-2.9)),("east",(33,2))],True)
    pier(w,(19,-5),7.9,[("east",(16,-5)),("east",(23,-3)),("east",(20,-9))])
    pier(w,(12.8,9.6),6.55,[("link",(12,8)),("link",(14.5,9.7)),("link",(11.6,11.5))])
    pier(w,(8,19.8),7.65,[("north",(6.2,20)),("north",(10,16)),("north",(9,22))],True)
    pier(w,(17,23.5),6.8,[("north",(15,21)),("north",(21,23)),("north",(16,25.2))])
    pier(w,(-1.5,-20),7.3,[("south",(-6,-22)),("south",(1,-24)),("south",(1,-17))])

    # Crossing bottom chords and diagonal webs on each plane, including
    # outside the wall line. All contacts are defined on that plane.
    for key,roof in w.items():
        for poly in roof.plates:
            if poly.area<22:
                continue
            pts = ring(poly)
            a,b = max(((p,q) for p in pts for q in pts),
                      key=lambda pair:(Vector(pair[1])-Vector(pair[0])).length)
            length = (Vector(a)-Vector(b)).length
            if not poly.covers(LineString([a,b])):
                continue
            lattice = part(trusses,"Near "+roof.name+" • open web")
            x,y = roof.seat(a,.44),roof.seat(b,.44)
            node = x.lerp(y,.47)-Z*min(1.3,length*.062)
            for end in (x,y):
                lattice.beam(end,node,.18,"Pearl",.26)
            for c in pts:
                if c in (a,b) or not poly.covers(LineString([c,node.xy])):
                    continue
                end = roof.seat(c,.48)
                if (end-node).length<1.2:
                    continue
                lattice.beam(end,node,.128,"Satin",.19)
                if roof.public:
                    lattice.beam(end.lerp(node,.82),node,.17,"Pearl",.225)
            if roof.public:
                n = ceil(length/3.1)
                for j in range(1,n):
                    t = j/n
                    chord = x.lerp(node,2*t) if t<=.5 else node.lerp(y,2*t-1)
                    lattice.beam(chord,x.lerp(y,t)+Z*.29,.102,"Satin")

    # The orange drum beside the garden passage is estimated. A ring of
    # narrow shadow joints breaks the bent sheet cladding at its courses.
    drum = part(walls,"Garden • ochre drum")
    center = (1.25,-13.5)
    drum.slab(circle(center,2.68,14),DECK,9.7,"Mango",underside=False)
    flanges = part(walls,"Near Garden • drum joints")
    for z in (3.25,5.5,7.75,9.65):
        flanges.slab(circle(center,2.706,14),z,z+.042,"Berry")
    for x,y in [(1,-12),(2,-15)]:
        drum.beam((x,y,9.69),w["south"].seat((x,y),.13),.32,"Web",bearing=w["south"],caps=False)



def suspended(w):
    # Diagonals in the vertical steps between roofs are visible from the
    # road through the open sides of the atrium. Leave the gaps unglazed.
    for low,high,row in [
        ("link","crest",[(11.95,6.2),(11,10),(10.05,13.8)]),
        ("north","crest",[(9.7,14.2),(7,16),(4.3,17.8)]),
        ("east","kite",[(14.9,-7.55),(14.36,-5),(13.61,-1.5)]),
    ]:
        braces = part(trusses,"Mid "+w[low].name+" • stepped bracing")
        joint = part(trusses,"Near "+w[low].name+" • splice collars")
        lower = [w[low].seat(p,.28) for p in row]
        upper = [w[high].seat(p,.39) for p in row]
        for a,b in [(lower[0],upper[1]),(lower[1],upper[2]),
                    (lower[2],upper[1]),(lower[1],upper[0])]:
            braces.beam(a,b,.205,"Pearl",.275)
            axis = (b-a).normalized()
            joint.beam(a+.32*axis,a+.93*axis,.265,"Web",.32)
            joint.beam(b-.89*axis,b-.32*axis,.265,"Satin",.32)

    # Short, raking folded cheeks seen beneath the high red canopy. The
    # exact attachment points, plan angles and concealed backs are inferred.
    specs = [
        ("East", "Lagoon", "east", (23,-9.8),(24,-4.95), (24.8,-10.15,8.84),(26,-3.6,7.46)),
        ("North", "Ocean", "north", (18.4,17.2),(20.5,22.6), (20,17.8,6.85),(21.1,21,7.32)),
        ("Crown", "Poppy", "crest", (12.65,3.4),(11.45,7.6), (14.1,4.9,13.5),(14.4,8.3,12.1)),
    ]
    for label,color,key,u,v,lo,hi in specs:
        roof = w[key]
        assert all(roof.plan.contains(Point(p)) for p in (u,v))
        a,b,c,d = Vector(lo),Vector(hi),roof.seat(v,.43),roof.seat(u,.43)
        skin = part(roofs,label+" • folded cheek")
        offset = Vector((-.15,0,0))
        # The outer face points east. Keep the diagonal crease explicit.
        skin.solid([p+offset for p in (a,b,c,d)],[a,b,c,d],color,
                   ["Satin"]*4,[(0,1,2),(0,2,3)],"Web")
        sub = part(trusses,"Mid "+label+" • reverse brackets")
        for x,y in ((a,b),(a,d),(c,d),(b,c),(a,c)):
            sub.beam(x+offset,y+offset,.135,"Pearl")
        for top in (c,d):
            sub.beam(top,top+.31*Z,.15,"Satin",caps=False)
        for p,q in ((a,u),(b,v)):
            hanger = Vector(q)-Vector((2,0))
            sub.beam(p+offset,roof.seat(hanger,.19),.15,"Web",bearing=roof)


def walk(objects):
    """Test sight-height and foot clearance through the baked deck junctions."""
    from mathutils.bvhtree import BVHTree

    vertices,faces = [],[]
    for ob in objects:
        offset = len(vertices)
        vertices.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
        ob.data.calc_loop_triangles()
        faces.extend(tuple(offset+i for i in t.vertices) for t in ob.data.loop_triangles)
    tree = BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    routes = [
        [EAST,(16,6),(10,3),(0,2),(-7,2),(-10.55,3.2)],
        [NORTH,(20.03,28.55),(14,26.3),(13,19),(15,14),(16,6)],
        [SOUTH,(-6,-18),(-6,-10),(-6,2)],
        [(16,6),(14,0),(13,-9),(12,-12.47)],
    ]
    for path in routes:
        for a,b in zip(path,path[1:]):
            start,stop = at(a,DECK),at(b,DECK)
            delta = stop-start
            side = delta.normalized().cross(Z)
            n = ceil(delta.length/.18)
            for i in range(1,n+1):
                for off in (-.51,0,.51):
                    p = start+delta*(i/n)+off*side
                    hit,_,_,_ = tree.ray_cast(p+.04*Z,-Z,.08)
                    assert hit is not None and abs(hit.z-DECK)<.003, ("floor",a,b,p)
                    hit,_,_,_ = tree.ray_cast(p+.04*Z,Z,2.2)
                    assert hit is None, ("passage",a,b,hit)


def triangles(objects):
    # Account for the normal splits and vertex reordering of the GLB.
    result = Counter()
    for obj in objects:
        mesh = obj.data
        world = [tuple(round(c,4) for c in obj.matrix_world @ v.co) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        for triangle in mesh.loop_triangles:
            result[tuple(sorted(world[i] for i in triangle.vertices))] += 1
    return result


def signature(objects):
    """World bounds and tessellated surface invariants after Blender load."""
    count, area = 0, 0.
    bounds = [Vector((1e6,)*3), Vector((-1e6,)*3)]
    for obj in objects:
        mesh = obj.data
        mesh.calc_loop_triangles()
        world = [obj.matrix_world @ v.co for v in mesh.vertices]
        for point in world:
            for axis in range(3):
                bounds[0][axis] = min(bounds[0][axis],point[axis])
                bounds[1][axis] = max(bounds[1][axis],point[axis])
        for tri in mesh.loop_triangles:
            a,b,c = [world[i] for i in tri.vertices]
            size = (b-a).cross(c-a).length/2
            assert size > 1e-7, (obj.name, size)
            area += size
            count += 1
    return count, area, tuple(bounds[0])+tuple(bounds[1])


def batch_mesh(objects, batch):
    # Duplicate a vertex only where two finishes meet. Bake in world
    # coordinates without touching any linked part in the native file.
    verts,faces,colors = [],[],[]
    for ob in objects:
        mesh = ob.data
        mesh.calc_loop_triangles()
        index = {}
        for tri in mesh.loop_triangles:
            mat = mesh.materials[tri.material_index]
            if mat["finish"]!=batch:
                continue
            face = []
            for i in tri.vertices:
                key = (i,tri.material_index)
                if key not in index:
                    index[key] = len(verts)
                    verts.append(ob.matrix_world @ mesh.vertices[i].co)
                    colors.append(tuple(mat.diffuse_color))
                face.append(index[key])
            faces.append(face)
    mesh = bpy.data.meshes.new(batch)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    color = mesh.color_attributes.new(name="Finish",type="BYTE_COLOR",domain="POINT")
    for item, rgba in zip(color.data,colors):
        item.color = rgba
    mesh.materials.append(paint(NAME+" | "+batch,(1,1,1,1),batch))
    obj = bpy.data.objects.new(batch,mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def export(objects, path):
    bpy.ops.object.select_all(action="DESELECT")
    for batch in FINISHES:
        batch_mesh(objects,batch)
    check_active()
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_yup=True, export_normals=True, export_texcoords=False,
        export_vertex_color="ACTIVE", export_animations=False, export_extras=False,
        export_copyright=NOTICE)
    assert result == {"FINISHED"}


def main():
    global roofs,trusses,walls,foundation,structure,terrace
    check_active()
    print(NAME, bpy.app.version_string)
    setup()
    roofs,trusses,walls,foundation,structure,terrace = [
        collection(name) for name in ("01 • Folded roofs","02 • Roof steel","03 • Galleries",
                                      "04 • Substructure","05 • Atrium","06 • Terrace")]
    wings = envelope()
    galleries(wings)
    concourse()
    webbing(wings)
    suspended(wings)
    for p in parts.values():
        p.finish()
    bpy.context.view_layer.update()
    blend,glb = HERE/"biomuseo.blend",HERE/"biomuseo.glb"
    check_active()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=False)
    # A dormant factory file browser can retain the default home folder.
    data = blend.read_bytes()
    home = bytes(Path.home())+b"\0"
    cleaned = data.replace(home,b"//".ljust(len(home),b"\0"))
    for pattern in (bytes(Path.home()),Path.home().name.encode()):
        if len(pattern)>3:
            cleaned = cleaned.replace(pattern,b"_"*len(pattern))
    if cleaned!=data:
        blend.write_bytes(cleaned)
    bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)
    objects = list(bpy.context.scene.objects)
    assert len(bpy.data.collections)==6
    assert all(o.type=="MESH" and o.data.materials for o in objects)
    for m in bpy.data.materials:
        color = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        assert not color.is_linked and tuple(color.default_value)==tuple(m.diffuse_color)
    for label,skip,max_tris in (("Far",("Near ","Mid "),1300),("Mid",("Near ",),6000),("Near",(),28000)):
        subset = [o for o in objects if not o.name.startswith(skip)]
        original = signature(subset)
        print(label,len(subset),"parts, triangles, area, bounds",original)
        assert original[0]<=max_tris and abs(original[2][2])<.0001
        assert abs(original[2][5]-23.8214)<.001
        walk(subset)
    expected = triangles(objects)
    palette = {tuple(m.diffuse_color) for m in bpy.data.materials}
    export(objects,glb)
    data = glb.read_bytes()
    doc = json.loads(data[20:20+int.from_bytes(data[12:16],"little")])
    assert not doc.get("images") and not doc.get("extensionsRequired")
    assert all("uri" not in b for b in doc["buffers"])
    assert all(not {"scale","rotation","translation","matrix"}.intersection(n) for n in doc["nodes"])
    assert len(doc["meshes"])==4 and "OpenStreetMap" in doc["asset"]["copyright"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    baked = [o for o in bpy.context.scene.objects if o.type=="MESH"]
    assert len(baked)==4 and all(len(o.data.color_attributes)==1 for o in baked)
    final = signature(baked)
    print("GLB reimport",final)
    assert original[0]==final[0] and expected==triangles(baked)
    assert abs(original[1]-final[1])<.01
    assert max(abs(a-b) for a,b in zip(original[2],final[2]))<.0001
    walk(baked)
    swatches = {tuple(item.color) for o in baked for item in o.data.color_attributes[0].data}
    assert len(swatches)==len(palette)
    for color in palette:
        assert any(max(abs(a-b) for a,b in zip(color,s))<.005 for s in swatches)
    assert not (HERE/"biomuseo.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified GLB geometry, four baked meshes,",len(palette),"finishes and deck routes")


if __name__ == "__main__":
    main()
