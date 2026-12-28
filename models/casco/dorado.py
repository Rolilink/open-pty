"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/dorado.py."""
from collections import Counter
from math import radians
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Supercentro El Dorado"
ANGLE = radians(13.85301753)
HEIGHT = 15.6
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Paint": (.77, 0, {"Warm panels":"e0dcd0", "Sand":"bf9672", "Fascia red":"b7292f",
                     "Deep red":"78222b", "Sill":"edeae0", "Brick red":"b74d41"}),
    "Concrete": (.91, 0, {"Deck":"b0aea7", "Precast":"c2c1bc", "Kerbs":"929596",
                         "Recess":"333e46", "Pier":"a5a5a0"}),
    "Glass": (.24, .12, {"Atrium teal":"397b7b", "Atrium light":"5b918c",
                         "Shop blue":"31546b", "Blue reflection":"477086", "Door":"203f4d"}),
    "Metal": (.46, .32, {"Pewter":"687f93", "Silver":"c9d4d5", "Mullion":"334553",
                        "Louvres":"435667", "Canopy":"303d48", "Oxide":"bb6052",
                        "Roof":"dddeda", "Standing seam":"b8c1c4"}),
}
materials = {}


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


def check_active():
    if (ROOT / ".cache/PAUSE").exists():
        raise RuntimeError("Open PTY paused")


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.name = NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    scene.unit_settings.scale_length = 1
    scene["origin_lat_lon"] = [9.008839839, -79.535471187]
    scene["survey"] = "OSM contributors, ODbL 1.0. See dorado.md for sources and estimates."
    scene["datum"] = "Ground at origin. X east, Y north, Z up. Heights estimated from 2 retail and 3 parking levels."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 375
                view.region_3d.view_location = (15, 0, 6)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Roof-aligned coordinates (toward entrance, toward south garage, height).
# Rotate to geographic east/north on each editable object.
def local(p):
    x, s, h = p
    return Vector((x, -s, h))


class Part:
    def __init__(self, group, name, material):
        self.group, self.name, self.material = group, name, material
        self.verts, self.faces = [], []

    def solid(self, start, end):
        n, base = len(start), len(self.verts)
        self.verts.extend(start)
        self.verts.extend(end)
        self.faces.append(tuple(range(base, base+n)))
        self.faces.append(tuple(reversed(range(base+n, base+2*n))))
        for i in range(n):
            a, b = base+i, base+(i+1) % n
            self.faces.append((a, b, b+n, a+n))

    def floor(self, ring, low, high):
        self.solid(*[[local((x, s, y)) for x, s in ring] for y in (low, high)])

    def box(self, x0, x1, s0, s1, low, high):
        self.floor([(x0,s0), (x1,s0), (x1,s1), (x0,s1)], low, high)

    def beam(self, a, b, width, depth=None):
        a, b = local(a), local(b)
        axis = (b-a).normalized()
        ref = Vector((0,0,1)) if abs(axis.z) < .99 else Vector((1,0,0))
        u = axis.cross(ref).normalized() * (width/2)
        v = axis.cross(u).normalized() * ((depth or width)/2)
        self.solid(*[[p-u-v, p+u-v, p+u+v, p-u+v] for p in (a, b)])

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        centre = sum(self.verts, Vector((0,0,0))) / len(self.verts)
        mesh.from_pydata([v-centre for v in self.verts], [], self.faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        mesh.materials.append(materials[self.material])
        obj = bpy.data.objects.new(self.name, mesh)
        self.group.objects.link(obj)
        obj.matrix_world = Matrix.Rotation(ANGLE, 4, "Z") @ Matrix.Translation(centre)


def boxes(group, name, material, *bounds):
    part = Part(group, name, material)
    for b in bounds:
        part.box(*b)
    part.finish()


def shell():
    group = collection("01 | Retail volume and service courts")
    # w152179816, simplified locally to reserve the two loading cut-outs,
    # recess the doors and clear the 4 m wide mapped service alley.
    plan = [(-71.54,-115.81),(12.49,-115.55),(12.48,-92.37),(22.77,-92.35),
            (22.78,-115.41),(72.61,-115.26),(72.60,-48.39),(113.68,-48.26),
            (113.68,-8.64),(110.32,-8.64),(110.32,19.36),(113.68,19.36),
            (113.68,58.13),(77.41,58.02),(77.40,107.83),(76.11,110.29),
            (73.47,111.96),(28.16,111.81),(28.16,104.23),(11.91,104.18),
            (11.91,115.55),(-72.61,115.26),(-72.59,66.73),(-73.85,66.72),
            (-73.85,-49.08),(-71.54,-49.07)]
    hall = Part(group,"Retail hall w152179816","Warm panels")
    hall.floor(plan,0,9.68)
    hall.finish()
    boxes(group,"Street gallery","Sand",(76,113.72,-48.19,58,9.68,11.86))
    boxes(group,"West gallery overhang","Pewter",(-75.99,-73.5,-49,66.65,4.72,9.79))
    boxes(group,"West upper glazing","Atrium teal",(-71.88,-71.5,-114,-50,4.25,9.35))
    boxes(group,"West roof trim","Fascia red",(-76.12,-71.42,-49.08,66.7,9.76,10.35),
          (-72,-71.22,-115.3,-49.08,9.32,9.86))
    boxes(group,"Mid West ground arcade","Shop blue",(-74.03,-73.82,-48.9,66.5,.28,4.31),
          (-71.86,-71.5,-114,-50,.28,4.16))
    boxes(group,"Mid West red fascia","Fascia red",(-75.88,-73.74,-49,66.65,4.03,4.73))
    boxes(group,"Mid West recessed stripes","Louvres",
          *((-76.09,-75.96,-48.8,66.5,h,h+.64) for h in (5.42,6.85,8.32)))
    boxes(group,"Near West mesh posts","Mullion",
          *((-72.03,-71.81,s,s+.16,.23,9.31) for s in range(-114,-49,3)),
          *((-74.19,-74,s,s+.17,.23,4.03) for s in range(-48,66,4)))
    boxes(group,"Mid West ground columns","Precast",
          *((-74.54,-73.78,s,s+.64,0,4.03) for s in range(-48,67,8)))
    # Blank service elevations with expansion joints and inset door bays.
    for end, s, sign, x0, x1 in (("North",-115.52,-1,-70,11),("South",115.37,1,-71,10)):
        def band(x, u, out, low, high):
            return (x,u,min(s-sign*.42,s+sign*out),max(s-sign*.42,s+sign*out),low,high)
        boxes(group,"Mid "+end+" masonry reveals","Precast",
              *(band(x,x+.48,.44,.12,9.53) for x in range(x0,x1,9)))
        boxes(group,"Mid "+end+" plinth","Pier",band(x0,x1,.45,.04,.65))
        boxes(group,"Near "+end+" panel joints","Kerbs",
              *(band(x,x+.08,.34,.71,9.12) for x in range(x0+3,x1,3)))
        boxes(group,"Mid "+end+" dock door","Recess",band(x1-8,x1-2,.54,.12,4.34))
        boxes(group,"Near "+end+" dock hood","Fascia red",band(x1-8.4,x1-1.6,1.81,4.31,4.56))


def roofs():
    group = collection("02 | Folded roof spans")
    # Only broad colour zones are resolved by the 10 m Sentinel samples.
    # Ridges, seams and the changes of height are illustrative.
    spans = [
        ("North west",-71.26,-23,-115.46,-49.3,10.02,11.27,"Oxide"),
        ("North spine",-22.9,12.18,-115.28,-49.28,10.2,11.74,"Roof"),
        ("North east",23.08,72.35,-115.1,-48.4,10.12,11.66,"Brick red"),
        ("West",-73.55,-27.5,-48.84,66.41,10.52,11.57,"Roof"),
        ("Central",-27.3,27,-48.85,66.45,11.52,13.1,"Roof"),
        ("East",27.16,75.94,-48.12,57.73,10.33,11.51,"Standing seam"),
        ("South west",-72.35,11.6,66.84,115.06,9.94,11.02,"Oxide"),
        ("South east",28.51,76.4,58.32,109.96,10.04,11.42,"Brick red")]
    for label, x0,x1,s0,s1,eave,peak,finish in spans:
        x = (x0+x1)/2
        section=[(x0,9.68),(x1,9.68),(x1,eave),(x,peak),(x0,eave)]
        roof = Part(group,label+" roof pitch",finish)
        roof.solid(*[[local((u,s,h)) for u,h in section] for s in (s0,s1)])
        roof.finish()
        cap = "Standing seam" if finish=="Roof" else "Deep red" if finish in ("Oxide","Brick red") else "Silver"
        boxes(group,"Mid "+label+" ridge",cap,(x-.29,x+.29,s0,s1,peak-.07,peak+.14))
        seams = Part(group,"Near "+label+" roof seams",cap)
        for j in range(1,int((s1-s0)/4)):
            s=s0+j*4
            for side in (x0,x1):
                seams.beam((side,s,eave+.03),(x,s,peak+.03),.085,.07)
        seams.finish()
    boxes(group,"Pale eastern roof","Roof",(76.1,113.55,-48,57.96,11.86,12.13))
    boxes(group,"Mid Street roof rim","Sill",(76,113.7,-48.19,-47.8,11.86,12.51),
          (76,113.7,57.65,58,11.86,12.51),(76,76.38,-47.8,57.65,11.86,12.51))
    boxes(group,"Near East roof panels","Standing seam",
          *((76.5,113.46,s,s+.11,12.12,12.2) for s in range(-46,58,4)))


def entrance():
    group = collection("03 | East atrium and n12195578380")
    c = 5.36
    # Mapped doorway axis. Keep a clear strip to the crossing at x=119.26.
    boxes(group,"Raised atrium","Warm panels",(86.7,113.68,c-14,c+14,12.1,15.21))
    boxes(group,"Atrium parapet","Silver",(86.49,114.63,c-14.36,c+14.36,15.21,HEIGHT))
    boxes(group,"Deep door portals","Door",(110.3,110.49,c-14,c+14,.09,4.68))
    boxes(group,"Atrium curtain wall","Atrium teal",(113.59,114.08,c-14,c+14,4.68,15.2))
    boxes(group,"Mid Atrium header","Canopy",(110.32,113.69,c-14,c+14,4.66,4.85))
    boxes(group,"Portal returns","Atrium teal",(110.36,114.04,c-14,c-13.7,.1,4.67),
          (110.36,114.04,c+13.7,c+14,.1,4.67))
    boxes(group,"Mid Atrium reflection panes","Atrium light",
          *((114.06,114.12,c+i,c+i+1.98,4.9,15.17) for i in (-12,-10,-4,4,10)))
    boxes(group,"Mid Vertical silver blades","Silver",
          *((114.03,114.52,c+i-.11,c+i+.11,4.83,15.26) for i in range(-14,15,2)))
    boxes(group,"Near Atrium transoms","Mullion",
          *((114.11,114.21,c-14,c+14,h,h+.095) for h in (6.92,9.02,11.12,13.22)))
    boxes(group,"Mid Entrance paving","Precast",(110.29,116.76,c-14,c+14,.005,.1))
    boxes(group,"Mid Recessed entrance leaves","Shop blue",
          *((110.49,110.62,c+i-2.4,c+i+2.4,.12,3.3) for i in (-7,0,7)))
    doors = Part(group,"Near Sliding door frames","Silver")
    for s in (c-7,c,c+7):
        for j in range(-2,3):
            doors.box(110.6,110.71,s+1.2*j-.055,s+1.2*j+.055,.1,3.38)
        for h in (.14,1.03,3.28):
            doors.box(110.61,110.74,s-2.44,s+2.44,h,h+.1)
    doors.finish()
    # Two shallow canopy falls from the centre. The front fascia is kept
    # dark, with a narrower lower lip and a recessed soffit.
    def canopy(name,material,x0,x1,z,thickness):
        shape = [(c-15.45,z),(c,z+.53),(c+15.45,z),
                 (c+15.45,z-thickness),(c,z+.53-thickness),(c-15.45,z-thickness)]
        part = Part(group,name,material)
        part.solid(*[[local((x,s,h)) for s,h in shape] for x in (x0,x1)])
        part.finish()
    canopy("Portico canopy","Canopy",110.37,116.62,4.73,.48)
    canopy("Mid Portico drip edge","Silver",116.62,116.73,4.33,.08)
    boxes(group,"Mid Portal supports","Silver",
          *((114.76,115.08,c+i-.21,c+i+.21,.1,4.32) for i in (-13.38,13.38)))
    boxes(group,"Near Portico soffit ribs","Louvres",
          *((110.58,116.54,c+i-.063,c+i+.063,4.12+.034*(15-abs(i)),
             4.29+.034*(15-abs(i))) for i in range(-14,15,2)))


def retail_front():
    group = collection("04 | Shopfront bays")
    for label,lo,hi in (("North",-48.19,-8.64),("South",19.36,58)):
        bay=(hi-lo)/5
        boxes(group,label+" gallery glass","Shop blue",(113.65,113.96,lo,hi,.32,10.85))
        boxes(group,label+" upper grille","Louvres",(113.94,114.04,lo,hi,8.84,11.8))
        boxes(group,label+" top fascia","Fascia red",(113.48,114.75,lo,hi,11.8,12.61))
        boxes(group,"Mid "+label+" floor band","Sand",(113.97,114.45,lo,hi,4.44,5.66))
        boxes(group,"Mid "+label+" shop piers","Sand",
              *((113.89,114.63,lo+bay*i-.55,lo+bay*i+.55,.08,11.83) for i in range(6)))
        boxes(group,"Mid "+label+" upper window infill","Blue reflection",
              *((113.95,114.02,lo+bay*i+.61,lo+bay*(i+1)-.61,5.7,8.83) for i in (1,3)))
        boxes(group,"Near "+label+" louvre blades","Mullion",
              *((114.04,114.21,lo,hi,9.02+i*.31,9.14+i*.31) for i in range(9)))
        frames=Part(group,"Near "+label+" shopfront mullions","Silver")
        for i in range(5):
            for j in range(1,4):
                s=lo+bay*(i+j/4)
                for y,h in ((.28,4.44),(5.64,8.85)):
                    frames.box(113.96,114.12,s-.054,s+.054,y,h)
        frames.finish()
        boxes(group,"Near "+label+" lower rails","Mullion",
              *((113.95,114.15,lo,hi,h,h+.125) for h in (.36,3.14,5.7,8.69)))
        boxes(group,"Mid "+label+" arcade sill","Precast",(113.64,114.42,lo,hi,0,.32))
        boxes(group,"Near "+label+" shade shelf","Sill",(114.1,115.27,lo,hi,4.45,4.61))
    boxes(group,"Cinema banner field","Deep red",(114.66,114.86,-39.3,-32.85,4.72,11.78))
    boxes(group,"Mid Blank red banner","Fascia red",(114.85,114.93,-39.16,-32.99,4.89,11.58))
    boxes(group,"Mid East walkway","Deck",(113.66,116.12,-48.2,-8.65,0,.085),
          (113.66,116.12,19.37,58,0,.085))
    boxes(group,"Near Street kerb","Kerbs",(116.12,116.32,-48.19,-8.65,0,.17),
          (116.12,116.32,19.37,58,0,.17))


def garages():
    group = collection("05 | Parking wings")
    # The three-storey garages have independent PBF outlines sharing walls
    # with the shopping hall. Inset the two mapped vehicle portals.
    north = [(44.53,-115.36),(44.54,-147.91),(114.52,-147.66),
             (114.49,-70.04),(114.48,-48.26),(72.6,-48.39),(72.61,-115.26)]
    south = [(28.16,111.81),(28.14,152.63),(81.4,152.81),(114.45,152.91),
             (114.46,58.13),(77.41,58.02),(77.4,107.83),(76.11,110.29),(73.47,111.96)]
    for label,ring,lo,hi in (("North",north,-147.66,-48.26),("South",south,58.13,152.91)):
        ground = ring.copy()
        if label=="North":
            ground[3:4]=[(114.49,-73.4),(110.2,-73.4),(110.2,-66.5),(114.49,-66.5)]
        else:
            ground[2:3]=[(78,152.8),(78,148.2),(84.8,148.2),(84.8,152.82)]
        body = Part(group,label+" parking mass","Recess")
        body.floor(ground,0,3.46)
        body.floor(ring,3.46,10.26)
        body.finish()
        slab = Part(group,label+" parking roof","Deck")
        slab.floor(ring,10.26,10.49)
        slab.finish()
        # Continuous blue-grey spandrels with recessed dark openings.
        boxes(group,label+" parking bands","Pewter",
              *((114.38,114.92,lo,hi,h,h+1.41) for h in (3.47,6.81,9.65)))
        boxes(group,label+" parking coping","Fascia red",(114.36,115,lo,hi,11.06,11.42))
        boxes(group,"Mid "+label+" ground fascia","Fascia red",(114.42,115.06,lo,hi,3.23,3.82))
        boxes(group,"Near "+label+" shadow joints","Louvres",
              *((114.92,115.02,lo,hi,h,h+.075) for h in (4.52,7.11,7.84,10.01,10.65)))
        n=13
        step=(hi-lo)/n
        posts = Part(group,"Mid "+label+" parking piers","Pier")
        for i in range(n+1):
            s=lo+i*step
            if label=="North" and -74.0 < s < -66.1:
                continue
            posts.box(114.26,114.76,s-.32,s+.32,0,10.27)
        posts.finish()
        rails=Part(group,"Near "+label+" ventilation rails","Pewter")
        for h in (1.24,5.43,8.64):
            if label=="North" and h<2:
                rails.box(114.5,114.65,lo,-73.4,h,h+.12)
                rails.box(114.5,114.65,-66.5,hi,h,h+.12)
            else:
                rails.box(114.5,114.65,lo,hi,h,h+.12)
        rails.finish()
        # Short elevations return at the corners of the two wings.
        s = lo if label=="North" else hi
        x = 44.6 if label=="North" else 28.3
        boxes(group,"Mid "+label+" deck returns","Pewter",
              *((x,114.59,s-.68,s+.68,h,h+1.31) for h in (3.45,6.75,9.66)))
        boxes(group,"Mid "+label+" corner caps","Fascia red",
              (x,114.84,s-.72,s+.72,10.97,11.32))
        boxes(group,"Near "+label+" end piers","Precast",
              *((u-.32,u+.32,s-.46,s+.46,0,10.3) for u in range(int(x)+2,115,8)
                if label=="North" or not 77<=u<=85))
        boxes(group,"Mid "+label+" inner parapets","Precast",
              (x,x+.42,min(s,s*.77),max(s,s*.77),10.46,11.08))
        # Repeated cast joints on the exposed top surface, simplified at
        # the interface with the retail roof.
        joints = Part(group,"Near "+label+" roof joints","Kerbs")
        for i in range(1,n):
            row=lo+step*i
            inner = (45 if row < -116 else 73) if label=="North" else (29 if row>112 else 78)
            joints.box(inner,114.36,row,row+.1,10.48,10.53)
        joints.finish()
    boxes(group,"Mid North portal jambs","Sill",(114.41,114.91,-74,-73.4,0,3.3),
          (114.41,114.91,-66.5,-65.9,0,3.3))
    boxes(group,"Mid South portal jambs","Sill",(77.4,78,152.73,153.22,0,3.45),
          (84.8,85.4,152.73,153.22,0,3.45))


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
    # Bake only the viewer copy. The saved .blend retains editable objects,
    # their own local origins, named collections, materials and polygon faces.
    verts, faces, colors = [], [], []
    for obj in objects:
        mesh = obj.data
        start = len(verts)
        mesh.calc_loop_triangles()
        verts.extend(obj.matrix_world @ v.co for v in mesh.vertices)
        faces.extend(tuple(start+i for i in tri.vertices) for tri in mesh.loop_triangles)
        colors.extend([tuple(mesh.materials[0].diffuse_color)]*len(mesh.vertices))
    mesh = bpy.data.meshes.new(batch)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    color = mesh.color_attributes.new(name="Finish",type="BYTE_COLOR",domain="POINT")
    for item, rgba in zip(color.data,colors):
        item.color = rgba
    mat = paint("El Dorado | "+batch, (1,1,1,1), batch)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(batch,mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj



def export(objects, path):
    bpy.ops.object.select_all(action="DESELECT")
    for batch in FINISHES:
        batch_mesh([o for o in objects if o.data.materials[0]["finish"] == batch], batch)
    check_active()
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_yup=True, export_normals=True, export_texcoords=False,
        export_vertex_color="ACTIVE", export_animations=False, export_extras=False,
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. See dorado.md.")
    assert result == {"FINISHED"}


def scrub(path):
    # Inactive UI spaces may retain a filename or account name outside
    # their currently visible string. Blank only the matching field bytes.
    data = path.read_bytes()
    cleaned = data
    for pattern in (bytes(Path.home()), Path.home().name.encode()):
        if len(pattern)>3:
            cleaned = cleaned.replace(pattern, b"_" * len(pattern))
    if data != cleaned:
        path.write_bytes(cleaned)


def main():
    check_active()
    print("Blender", bpy.app.version_string, "background", bpy.app.background)
    setup()
    shell()
    roofs()
    entrance()
    retail_front()
    garages()
    bpy.context.view_layer.update()
    blend = HERE/"dorado.blend"
    glb = HERE/"dorado.glb"
    check_active()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=False)
    # Factory workspaces can serialize the home folder in a dormant file
    # browser. Clear only that exact, NUL-terminated default directory in
    # the uncompressed file, preserving the length of its fixed-size field.
    data = blend.read_bytes()
    home = bytes(Path.home()) + b"\0"
    if home in data:
        blend.write_bytes(data.replace(home, b"//".ljust(len(home), b"\0")))
    scrub(blend)
    bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False, use_scripts=False)
    objects = list(bpy.context.scene.objects)
    assert len(bpy.data.collections)==5 and len(objects)>25
    assert bpy.context.scene.unit_settings.scale_length == 1
    for obj in objects:
        assert obj.type=="MESH" and len(obj.data.materials)==1
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        assert all(e.is_manifold for e in bm.edges), obj.name
        bm.free()
    for m in bpy.data.materials:
        color = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        assert not color.is_linked and tuple(color.default_value)==tuple(m.diffuse_color)
    far = [o for o in objects if not o.name.startswith(("Near ","Mid "))]
    mid = [o for o in objects if not o.name.startswith("Near ")]
    far_count, _, far_box = signature(far)
    print("Far / mid triangles",far_count,signature(mid)[0])
    assert far_count < 1000 and abs(far_box[5]-HEIGHT)<.01
    original = signature(objects)
    expected = triangles(objects)
    palette = [tuple(m.diffuse_color) for m in bpy.data.materials]
    print("Native objects", len(objects), "materials", len(bpy.data.materials), original)
    assert abs(original[2][2]) < .0001 and abs(original[2][5]-HEIGHT)<.001
    export(objects,glb)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    baked = [o for o in bpy.context.scene.objects if o.type=="MESH"]
    assert len(baked)==4 and all(len(o.data.color_attributes)==1 for o in baked)
    final = signature(baked)
    print("GLB reimport",final)
    assert original[0]==final[0]
    assert expected==triangles(baked)
    swatches = {tuple(item.color) for o in baked for item in o.data.color_attributes[0].data}
    assert len(swatches)==len(palette)
    for color in palette:
        assert any(max(abs(a-b) for a,b in zip(color,s))<.005 for s in swatches)
    assert abs(original[1]-final[1]) < .01
    assert max(abs(a-b) for a,b in zip(original[2],final[2])) < .0001
    assert not (HERE/"dorado.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
