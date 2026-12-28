"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/francisco.py."""
from collections import Counter
from math import radians, sin, cos, pi
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Iglesia San Francisco de Asís"
ANGLE = radians(-5.7354691718)
HEIGHT = 35.0
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Concrete": (.84, 0, {"Stone":"a28e76", "Plinth":"736858", "Eaves":"c6b399",
                          "Tiles":"bc5535", "Hip":"d7754d", "Patina":"768a85", "Flat":"bfc1b2"}),
    "Paint": (.74, 0, {"Lime":"ebe3cc", "Cream":"fcf3dd", "Ochre":"ceab78",
                       "Door":"644331", "Reveal":"826d5e"}),
    "Glass": (.25, .14, {"Shade":"263944", "Light":"577176"}),
    "Metal": (.42, .45, {"Iron":"343738", "Brass":"c59b53", "Bell":"8d6841"}),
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
    scene["origin_lat_lon"] = [8.953173217157286, -79.5327651452701]
    scene["survey"] = "OSM contributors, ODbL 1.0. See francisco.md for sources and estimates."
    scene["datum"] = "Ground at origin. X east, Y north, Z up. 35 m estimated height. OSM levels and mapped roof types."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 117
                view.region_3d.view_location = (0, 0, 9)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Church frame (along the nave toward the wing, toward the theatre, height).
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


# The six OSM parts meet at these local grid lines. Pull back the exposed
# faces for architectural trim, particularly the last bay along the shore.
NORTH = [(-52.36,-18.55),(-46.04,-18.55),(-46.04,-15.86),
         (-21.8,-15.86),(-21.8,-9.55),(-52.36,-9.55)]
REAR = [(-11.29,-15.86),(14.06,-15.86),(14.06,-1.13),(7.14,-1.13),
        (7.14,4.10),(-.48,4.10),(-.48,10.56),(-11.29,10.56)]
EAST = [(-.54,12.62),(-.54,4.05),(7.07,4.05),(7.07,-1.17),
        (71.04,-1.17),(71.04,12.62)]


def volume(group, name, material, polygon, a, b):
    part = Part(group,name,material)
    part.floor(polygon,a,b)
    part.finish()


def fabric():
    g = collection("01 | Church volumes")
    boxes(g,"Nave","Lime",(-52.26,-4.85,-9.73,1.96,0,13.61))
    boxes(g,"Transept","Lime",(-22.04,-11.1,-15.85,10.34,0,13.58))
    boxes(g,"South aisle","Lime",(-44.35,-21.96,1.78,10.53,0,8.63))
    boxes(g,"Belfry connection","Lime",(-52.24,-44.37,1.89,2.34,0,12.73))
    volume(g,"North aisle","Lime",NORTH,0,8.63)
    volume(g,"Rear rooms","Ochre",REAR,0,8.34)
    volume(g,"Eastern wing","Lime",EAST,0,11.25)
    volume(g,"North terrace","Patina",NORTH,8.61,8.93)
    volume(g,"Rear terrace","Flat",REAR,8.32,8.65)
    boxes(g,"South terrace","Flat",(-44.36,-21.94,1.75,10.57,8.6,8.96))
    boxes(g,"Mid Side plinths","Stone",(-43.88,-22,10.46,10.75,0,.81),
          (-45.88,-21.98,-16.07,-15.74,0,.81),(-10.98,14.08,-16.04,-15.74,0,.78),
          (-11.18,-1.14,10.41,10.74,0,.78))
    boxes(g,"Mid Parapet","Cream",(-43.88,-21.97,10.4,10.74,8.27,9.19),
          (-45.88,-21.98,-16.06,-15.74,8.27,9.17),(-11.18,14.08,-16.04,-15.72,8.17,8.92),
          (-11.18,-1.15,10.41,10.72,8.19,8.92))


def roofs():
    g = collection("02 | Pitched roofs")
    # Extrude a triangular section so the crossed ridges have distinct peaks.
    for across,a,b,name,mid,rise,span in [
            (False,-52.53,-4.59,"Nave",-3.88,17.64,6.08),
            (True,-15.95,10.62,"Transept",-16.57,17.48,5.74)]:
        def xyz(t,u,h):
            return (mid+u,t,h) if across else (t,mid+u,h)
        part = Part(g,name+" gable","Tiles")
        part.solid(*[[local(xyz(t,u,h)) for u,h in
                      [(-span,13.45),(span,13.45),(0,rise)]] for t in (a,b)])
        part.finish()
        trim = Part(g,"Mid "+name+" cornice","Cream")
        for t in (a,b):
            for u in (-span,span):
                trim.beam(xyz(t,u,13.47),xyz(t,0,rise+.03),.31 if u<0 else .30,.33)
        for u in (-span,span):
            trim.beam(xyz(a,u,13.4),xyz(b,u,13.4),.26,.44)
        trim.finish()
        ridge = Part(g,"Mid "+name+" ridge","Hip")
        ridge.beam(xyz(a,0,rise),xyz(b,0,rise),.24,.2)
        ridge.finish()
    # Hipped roof with a narrow ridge, including the offset first bay.
    hip = Part(g,"Eastern hip","Tiles")
    hip.solid(*[[local((x,s,h)) for x,s in ring] for h,ring in [
        (11.18,[(6.92,-1.43),(71.31,-1.43),(71.31,12.93),(6.92,12.93)]),
        (14.49,[(13.94,5.64),(64.21,5.64),(64.21,5.86),(13.94,5.86)])]])
    hip.finish()
    small = Part(g,"Wing return","Tiles")
    small.solid(*[[local((x,s,h)) for x,s in ring] for h,ring in [
        (11.18,[(-.74,3.89),(12,3.89),(12,12.89),(-.74,12.89)]),
        (13.22,[(3.48,8.28),(10.6,8.28),(10.6,8.51),(3.48,8.51)])]])
    small.finish()
    tile = Part(g,"Mid Hip capping","Hip")
    tile.beam((13.94,5.75,14.49),(64.21,5.75,14.49),.32,.21)
    for x,u in [(6.98,13.94),(71.25,64.21)]:
        for s in (-1.4,12.9):
            tile.beam((x,s,11.21),(u,5.75,14.51),.2)
    tile.finish()
    boxes(g,"Mid Wing eaves","Eaves",(-.61,71.18,12.51,12.89,10.85,11.21),
          (7.04,71.17,-1.41,-1.03,10.85,11.21),(70.97,71.26,-1.27,12.66,10.85,11.21))


# A vertical façade frame. Positive depth is outward.
def facade(x,s,dx,ds):
    return lambda t,d,h: (x-ds*t+dx*d, s+dx*t+ds*d, h)


def panel(part,F,a,b,c,d,lo,hi):
    part.floor([F(t,v,0)[:2] for t,v in [(a,c),(b,c),(b,d),(a,d)]],lo,hi)


def arch(part,F,t,base,spring,r,d,depth,steps=10):
    points = [(-r,base),(r,base)]+[(r*cos(pi*i/steps),spring+r*sin(pi*i/steps))
                                     for i in range(steps+1)]
    part.solid(*[[local(F(t+u,v,h)) for u,h in points] for v in (d,d+depth)])


def portals():
    g = collection("03 | Portals and windows")
    for name,F,reach in [("West",facade(-52.26,-3.896,-1,0),5.8),
                         ("South",facade(-16.57,10.34,0,1),5.37)]:
        pediment = Part(g,"Mid "+name+" tympanum","Lime")
        pediment.solid(*[[local(F(t,d,h)) for t,h in
                          [(-reach,13.46),(reach,13.46),(0,17.43)]]
                         for d in (.18,.35)])
        pediment.finish()
        for mat,r,d in [("Ochre",.94,.38),("Light",.70,.42)]:
            eye = Part(g,"Near "+name+" oculus "+mat,mat)
            eye.solid(*[[local(F(r*cos(i*pi/8),v,14.98+r*sin(i*pi/8)))
                        for i in range(16)] for v in (.32,d)])
            eye.finish()
        trim = Part(g,"Mid "+name+" pilasters","Cream")
        foot = Part(g,"Near "+name+" bases","Stone")
        for x in (-reach+.62,-2.48,2.48,reach-.62):
            panel(trim,F,x-.32,x+.32,-.04,.32,0,13.25)
            for h,b in [(0,.94),(5.93,.26),(12.71,.33)]:
                panel(foot,F,x-.46,x+.46,.04,.46,h,h+b)
        for h in (6.31,12.98):
            panel(trim,F,-reach,reach,.02,.48,h,h+.32)
        trim.finish()
        foot.finish()
        door = Part(g,name+" timber doors","Door")
        arch(door,F,0,0,3.45,1.63,.01,.19)
        door.finish()
        frame = Part(g,"Mid "+name+" archivolt","Ochre")
        arch(frame,F,0,0,3.45,2.09,-.06,.19)
        frame.finish()
        panels = Part(g,"Near "+name+" door panels","Reveal")
        studs = Part(g,"Near "+name+" hardware","Brass")
        for x in (-.79,.79):
            for h in (.48,1.94):
                panel(panels,F,x-.54,x+.54,.18,.25,h,h+1.19)
            panel(studs,F,x*.23-.055,x*.23+.055,.19,.34,1.2,1.71)
        panels.finish()
        studs.finish()
        light = Part(g,"Mid "+name+" choir window","Shade")
        arch(light,F,0,7.45,9.37,1.41,-.02,.12)
        for x in (-3.71,3.71):
            arch(light,F,x,2.16,3.66,.62,-.01,.08)
            arch(light,F,x,8.34,9.57,.59,-.01,.08)
        light.finish()
        tracery = Part(g,"Near "+name+" tracery","Eaves")
        for x in (-.72,0,.72):
            panel(tracery,F,x-.055,x+.055,.08,.19,7.46,10.74-.45*abs(x))
        panel(tracery,F,-1.54,1.54,.08,.2,9.28,9.45)
        panel(tracery,F,-1.68,1.68,.01,.27,7.22,7.47)
        tracery.finish()
        cross = Part(g,"Mid "+name+" gable cross","Iron")
        panel(cross,F,-.105,.105,.17,.39,16.97,19.3)
        panel(cross,F,-.71,.71,.17,.39,18.36,18.54)
        cross.finish()
    panes = Part(g,"Mid Clerestory","Light")
    lower = Part(g,"Mid Aisle windows","Shade")
    ribs = Part(g,"Near Aisle pilasters","Cream")
    for s,sign in [(-9.73,-1),(1.96,1)]:
        for i in range(7):
            arch(panes,facade(-49.68+4.22*i,s,0,sign),0,10.04,11.63,.73,-.03,.14,7)
    for s,sign in [(-15.86,-1),(10.53,1)]:
        for i in range(5):
            F=facade(-41.84+4.27*i,s,0,sign)
            arch(lower,F,0,1.86,5.33,.89,-.03,.12,8)
            panel(ribs,F,1.79,2.13,-.08,.24,.62,8.43)
    for F in (facade(-52.36,-14.02,-1,0),facade(-16.55,-15.85,0,-1)):
        arch(lower,F,0,2.06,5.08,1.05,-.01,.11)
    for part in (panes,lower,ribs):
        part.finish()


def tower():
    g = collection("04 | Southwest bell tower")
    x,s = -48.46,6.44
    body = Part(g,"Brick bell tower","Lime")
    ledges = Part(g,"Belfry cornices","Cream")
    for bottom,top,w in [(0,12.94,4.16),(12.84,19.43,3.88),(19.34,25.58,3.54)]:
        body.box(x-w,x+w,s-w,s+w,bottom,top)
        ledges.box(x-w-.21,x+w+.21,s-w-.21,s+w+.21,top-.51,top+.08)
    body.finish()
    ledges.finish()
    lights = Part(g,"Belfry openings","Shade")
    rings = Part(g,"Mid Bell arches","Ochre")
    keys = Part(g,"Mid Corner piers","Cream")
    bells = Part(g,"Near Cast bells","Bell")
    bars = Part(g,"Near Grilles","Iron")
    for dx,ds in [(1,0),(-1,0),(0,-1),(0,1)]:
        if dx==-1 or ds==1:
            F=facade(x+4.16*dx,s+4.16*ds,dx,ds)
            for t in (-3.37,3.37):
                panel(keys,F,t-.38,t+.38,-.08,.22,0,12.65)
            for h in (1.72,7.71):
                arch(rings,F,0,h,h+2.22,1.4,-.03,.15)
                arch(lights,F,0,h+.24,h+2.22,1.09,-.02,.20,6)
            panel(keys,F,-4.24,4.24,-.03,.25,6.31,6.63)
        for level,w in [(13.1,3.88),(19.59,3.54)]:
            F=facade(x+w*dx,s+w*ds,dx,ds)
            arch(rings,F,0,level+.53,level+3.43,1.79,-.02,.16)
            arch(lights,F,0,level+.76,level+3.43,1.39,-.02,.22,6)
            for t in (-w+.53,w-.53):
                panel(keys,F,t-.32,t+.32,-.03,.17,level,level+5.51)
            for j in range(4):
                panel(bars,F,-1.36,1.36,.18,.31,level+.88+.2*j,level+.96+.2*j)
            for t in (-1.21,-.62,0,.62,1.21):
                panel(bars,F,t-.033,t+.033,.19,.32,level+.76,level+1.58)
            bells.solid(*[[local(F(t,d,h)) for t,h in [
                (-.77,level+2.17),(.77,level+2.17),(.5,level+2.59),(.34,level+3.48),
                (-.34,level+3.48),(-.5,level+2.59)]] for d in (.19,.27)])
            panel(bells,F,-.14,.14,.19,.31,level+1.95,level+2.2)
            panel(bars,F,-.08,.08,.16,.26,level+3.46,level+4.84)
    for p in (lights,rings,keys,bells,bars):
        p.finish()
    pyramid = Part(g,"Pyramidal roof","Patina")
    pyramid.solid(*[[local((x+u,s+v,h)) for u,v in [(-r,-r),(r,-r),(r,r),(-r,r)]]
                     for r,h in [(3.87,25.64),(.18,33.12)]])
    pyramid.finish()
    boxes(g,"Summit cross","Brass",(x-.1,x+.1,s-.1,s+.1,33.09,HEIGHT),
          (x-.09,x+.09,s-.61,s+.61,34.27,34.45))
    seams = Part(g,"Near Spire ribs","Brass")
    for i in (-1,1):
        for j in (-1,1):
            seams.beam((x+i*3.84,s+j*3.84,25.68),(x+i*.18,s+j*.18,33.1),.09)
    seams.finish()


def wing():
    g = collection("05 | Three storey eastern wing")
    frames = Part(g,"Mid Wing reveals","Reveal")
    panes = Part(g,"Near Wing panes","Light")
    sills = Part(g,"Near Wing sills","Cream")
    courses = Part(g,"Mid Wing string courses","Eaves")
    jambs = Part(g,"Near Wing mullions","Iron")
    for F,n,pitch in [(facade(35.35,12.62,0,1),16,4.39),
                      (facade(39.03,-1.17,0,-1),14,4.48),
                      (facade(71.04,5.73,1,0),3,4.35)]:
        for i in range(n):
            t=(i-(n-1)/2)*pitch
            for h in (.88,4.39,7.88):
                panel(frames,F,t-.87,t+.87,-.04,.072,h,h+2.24)
                panel(panes,F,t-.68,t+.68,.06,.11,h+.11,h+2.09)
                panel(sills,F,t-1,t+1,.02,.24,h-.12,h+.08)
                panel(jambs,F,t-.044,t+.044,.09,.16,h+.11,h+2.09)
        for h in (.1,3.53,7.02):
            panel(courses,F,-n*pitch/2,n*pitch/2,-.04,.157,h,h+.21)
    for p in (frames,panes,sills,courses,jambs):
        p.finish()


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
    mat = paint("Iglesia San Francisco de Asís | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. Credits and licences in francisco.sources.json.")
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
    fabric()
    roofs()
    portals()
    tower()
    wing()
    bpy.context.view_layer.update()
    blend = HERE/"francisco.blend"
    glb = HERE/"francisco.glb"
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
    assert far_count < 850 and abs(far_box[5]-HEIGHT)<.01
    original = signature(objects)
    assert original[0]<15000 and abs(signature(mid)[2][5]-HEIGHT)<.001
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
    assert not (HERE/"francisco.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
