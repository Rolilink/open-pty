"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/yoo.py."""
from collections import Counter
from math import radians
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "YOO Panamá"
ANGLE = radians(11.077244697)
HEIGHT = 247.0
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Concrete": (.87, 0, {"Limestone":"c9c6bd", "Soffit":"858e92", "Base":"777976",
                         "Paving":"b6b1a8", "Shadow":"353e46"}),
    "Glass": (.23, .18, {"Gulf":"426678", "Sky":"6393a4", "City":"476473",
                         "Marine":"294652", "Balustrade":"6996a1", "Lobby":"264550"}),
    "Metal": (.42, .43, {"Graphite":"3b4c59", "Aluminium":"a7b2b6", "Champagne":"a99373",
                         "Louvre":"53636a"}),
    "Paint": (.67, 0, {"Porcelain":"e6e6df", "Ivory":"d3d6d4", "Slate":"546a7e"}),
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
    scene["origin_lat_lon"] = [8.97647278633964, -79.52350474464468]
    scene["survey"] = "OSM contributors, ODbL 1.0. See yoo.md for sources and estimates."
    scene["datum"] = "Ground at origin. X east, Y north, Z up. 247 m OSM height. Substructure and details estimated."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 330
                view.region_3d.view_location = (0, 0, 122)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Balboa frontage frame (east along the bay, towards water, height).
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


# Four mapped building corners in the Balboa frontage frame.
# This is the only mapped envelope. All offsets above the podium are
# modelling estimates, including the distribution of the 78 tagged levels.
PLAN = [(-21.279,-46.172),(-21.075,46.157),(21.295,46.158),(21.069,-46.165)]
START, PITCH, COUNT = 30.0, 3.0, 68
UPPER = START+PITCH*COUNT


def podium():
    group = collection("01 | Mapped podium w387006638")
    base = Part(group,"Avenida Balboa footprint","Base")
    base.floor(PLAN,0,.32)
    base.finish()
    boxes(group,"Podium plinth","Limestone",(-20.82,20.89,-45.69,43.28,.32,7.8))
    boxes(group,"Recessed parking floors","Shadow",(-20.28,20.34,-45.28,43.18,7.8,27.52))
    boxes(group,"Setback terrace","Paving",(-20.81,20.84,-45.75,43.86,27.52,28.47))
    boxes(group,"Residential transfer floor","Soffit",(-17.8,17.8,-32,37.42,28.47,START))
    bands = Part(group,"Mid Parking spandrels","Limestone")
    louvers = Part(group,"Near Parking louvres","Louvre")
    for i in range(7):
        z = 7.8+i*2.8
        bands.box(-20.64,20.72,-45.5,43.56,z,z+.56)
        for k in range(3):
            h = z+.94+.57*k
            louvers.box(-20.44,20.44,43.17,43.42,h,h+.14)
            for side in (-1,1):
                x = 20.31*side
                louvers.box(x-.115,x+.115,-45.25,43.32,h,h+.14)
    bands.finish()
    louvers.finish()
    mullions = Part(group,"Mid Parking fins","Ivory")
    facade = Part(group,"Near Folded frontage screens","Aluminium")
    for x in range(-20,21,4):
        mullions.box(x-.14,x+.14,43.16,43.65,7.7,27.59)
    for i in range(40):
        x = i-20
        facade.floor([(x,43.49),(x+.79,44.03),(x+.77,44.12),(x-.02,43.55)],8.1,27.56)
    for side in (-1,1):
        x = side*20.54
        for i in range(15):
            s = -44.4+6.16*i
            mullions.box(x-.18,x+.18,s-.19,s+.19,7.56,27.52)
    facade.finish()
    mullions.finish()
    boxes(group,"Mid Terrace parapets","Ivory",
          (-20.79,20.82,43.6,43.85,28.47,29.46),(-20.79,20.82,-45.73,-45.48,28.47,29.46),
          (-20.79,-20.55,-45.47,43.59,28.47,29.46),(20.58,20.82,-45.47,43.59,28.47,29.46))
    boxes(group,"Mid Rear lift enclosure","Soffit",(-5.8,5.8,-41.8,-31.64,28.47,31.22))


def lobby():
    group = collection("02 | Bay entrance and street edge")
    boxes(group,"Entrance curtain wall","Lobby",(-19.7,19.7,43.26,43.42,.32,7.77))
    boxes(group,"Cantilevered entrance canopy","Graphite",(-10.7,10.7,43.39,46.08,5.36,5.70))
    boxes(group,"Mid Soffit reveals","Champagne",(-10.64,10.64,43.38,46.01,5.25,5.37))
    boxes(group,"Mid Entrance transom","Champagne",(-19.8,19.8,43.39,43.61,5.72,5.92))
    piers = Part(group,"Mid Street arcade piers","Limestone")
    frame = Part(group,"Near Lobby framing","Aluminium")
    steps = Part(group,"Mid Approach paving","Paving")
    for x in (-19.6,-14.7,-9.8,9.8,14.7,19.6):
        piers.box(x-.33,x+.33,43.32,44.37,.32,7.8)
    for i in range(-12,13):
        x = i*1.62
        frame.box(x-.038,x+.038,43.39,43.50,.32,7.79)
    for i in range(8):
        steps.box(-7.9,7.9,43.42+i*.31,43.42+(i+1)*.31,.32,.32+.18*(8-i))
    for sign in (-1,1):
        lo,hi = sorted((.18*sign,3.07*sign))
        boxes(group,"Near Entry leaf "+str(sign),"City",(lo,hi,43.40,43.59,1.76,5.14))
        frame.box(lo,hi,43.58,43.67,4.92,5.10)
        frame.box(sign*.49-.037,sign*.49+.037,43.57,43.75,3.06,4.18)
        for i in range(4):
            s = 44.86
            x = sign*(8.82+i*2.06)
            frame.box(x-.074,x+.074,s-.074,s+.074,.32,1.14)
    for part in (piers,frame,steps):
        part.finish()
    openings = Part(group,"Mid Street return windows","Marine")
    for sign in (-1,1):
        x = -20.83 if sign<0 else 20.90
        for i in range(9):
            s = 38.3-i*7.95
            openings.box(x-.043,x+.043,s-5.71,s,2.2,6.89)
    openings.finish()


def shaft():
    group = collection("03 | Connected residential volume")
    # Recessed service spine links the bay and city faces of one building.
    boxes(group,"Shared central spine","Graphite",(-9.2,9.2,-12.6,13.2,START,239.8))
    boxes(group,"Bay glazing","Gulf",(-16.07,16.07,6.7,35.21,START,UPPER))
    boxes(group,"City glazing","City",(-15.38,15.38,-28.28,-6.14,START,UPPER-6))
    boxes(group,"Bay centre reveal","Marine",(-4.28,4.28,35.17,36.49,START,UPPER+3.1))
    boxes(group,"Rear centre reveal","Marine",(-3.9,3.9,-29.48,-28.2,START,UPPER-2))
    sides = Part(group,"Outer blade walls","Porcelain")
    returns = Part(group,"Mid Tall flank windows","Sky")
    fins = Part(group,"Mid Vertical blades","Ivory")
    bars = Part(group,"Near Façade mullions","Aluminium")
    ribs = Part(group,"Near Recessed core mullions","Louvre")
    for side in (-1,1):
        def bounds(a,b):
            return sorted((side*a,side*b))
        sides.box(*bounds(15.89,16.71),7.3,11.88,START,239.8)
        sides.box(*bounds(15.09,16.06),-10.49,-6.4,START,233.9)
        sides.box(*bounds(4.23,4.91),34.88,37.25,START,240.72)
        returns.box(*bounds(16.03,16.17),14.3,23.26,START,UPPER)
        returns.box(*bounds(15.35,15.48),-21.14,-13.24,START,UPPER-6)
        for a,b,z in [(13.48,14.31,UPPER),(23.22,23.85,UPPER),
                      (31.36,32.08,UPPER),(-21.88,-21.10,UPPER-6),(-13.26,-12.62,UPPER-6)]:
            fins.box(*bounds(15.29 if b<0 else 16.05,15.84 if b<0 else 16.65),a,b,START,z)
        for i in range(6):
            x=side*(5.27+i*2.06)
            bars.box(x-.052,x+.052,35.18,35.41,START,UPPER)
            bars.box(x-.052,x+.052,-28.47,-28.23,START,UPPER-6)
        for i in range(6):
            s = -5.34+2.23*i
            ribs.box(*bounds(9.16,9.52),s-.12,s+.12,START,238.36)
        for x in (1.32,3.0):
            bars.box(*bounds(x,x+.11),36.43,36.68,START,UPPER+3.06)
        for s in (15.9,17.99,20.1,22.14,26.3,28.31,30.3):
            bars.box(*bounds(16.05,16.24),s-.045,s+.045,START,UPPER)
    for part in (sides,returns,fins,bars,ribs):
        part.finish()


def terraces():
    group = collection("04 | Repeating balcony bays")
    bay = Part(group,"Mid Bay wraparound slabs","Porcelain")
    city = Part(group,"Mid City terrace slabs","Ivory")
    glass = Part(group,"Near Bay balcony glass","Balustrade")
    back = Part(group,"Near City balcony glass","Sky")
    accent = Part(group,"Bay slab rhythm","Porcelain")
    rear = Part(group,"City slab rhythm","Ivory")
    rails = Part(group,"Near Bay handrail caps","Aluminium")
    belt = Part(group,"Mid Central spandrels","Slate")
    recess = Part(group,"Near Recess spandrels","Louvre")
    for i in range(COUNT):
        z = START+PITCH*i
        # The reveal and blades divide the apron into two balcony bays.
        (accent if i%6==0 else bay).floor([(-17.42,7.02),(17.42,7.02),(17.42,36.67),
                   (16.32,37.81),(-16.32,37.81),(-17.42,36.67)],z,z+.265)
        for side in (-1,1):
            glass.floor([(side*x,s) for x,s in
                         [(4.87,37.52),(16.22,37.52),(17.17,36.56),
                          (17.17,23.86),(17.07,23.86),(17.07,36.48),
                          (16.15,37.42),(4.87,37.42)]],z+.265,z+1.31)
            rails.box(*sorted((4.85*side,16.23*side)),37.40,37.55,z+1.31,z+1.38)
        belt.box(-4.23,4.23,36.45,36.74,z+1.99,z+2.38)
        if i<COUNT-2:
            (rear if i%6==0 else city).box(-16.81,16.81,-30.58,-6.27,z,z+.27)
            back.box(-16.52,16.52,-30.39,-30.28,z+.27,z+1.29)
        if not i%2:
            recess.box(-9.56,9.56,-6.07,6.67,z+.02,z+.37)
    for part in (bay,city,glass,back,rails,belt,recess,accent,rear):
        part.finish()


def crown():
    group = collection("05 | Setbacks and crown")
    boxes(group,"Upper terrace slabs","Porcelain",(-17.48,17.48,6.78,37.63,UPPER,UPPER+.59),
          (-16.79,16.79,-30.57,-6.12,UPPER-6,UPPER-5.42))
    boxes(group,"Recessed penthouses","Gulf",(-15.23,15.23,8.24,34.98,UPPER+.59,240.1),
          (-14.57,14.57,-27.2,-7.22,UPPER-5.42,234.8))
    boxes(group,"Upper cornices","Ivory",(-16.79,16.79,7.28,36.91,240.1,240.78),
          (-15.32,15.32,-28.05,-6.62,234.8,235.33))
    boxes(group,"Stepped roof screens","Louvre",(-10.52,10.52,10.16,29.6,240.78,244.52),
          (-9.74,9.74,-24.55,-9.55,235.33,238.09))
    boxes(group,"Crest","Porcelain",(-8.8,8.8,11.72,20.93,244.52,HEIGHT),
          (-10.83,10.83,9.86,29.87,244.52,245.02))
    boxes(group,"Mid Upper window bands","Sky",(-15.17,15.17,34.96,35.12,235.3,239.84),
          (-14.48,14.48,-27.37,-27.17,229.12,234.49))
    crown = Part(group,"Mid Projecting fin pairs","Porcelain")
    louvers = Part(group,"Near Roof grille blades","Aluminium")
    for side in (-1,1):
        for x,s,t,z,h in [(15.36,9.04,13.22,234.59,243.18),(14.64,-13,-7.46,228.58,237.47),
                          (10.28,10.02,17.12,240.78,246.52)]:
            crown.box(*sorted((side*x,side*(x+.58))),s,t,z,h)
        for i in range(8):
            x = side*(1.02+i*1.93)
            louvers.box(x-.059,x+.059,35.09,35.32,234.59,240.1)
    for i in range(7):
        z = 241.08+.48*i
        louvers.box(-10.52,10.52,29.58,29.81,z,z+.13)
    for i in range(5):
        z = 235.58+.51*i
        louvers.box(-9.74,9.74,-24.73,-24.53,z,z+.12)
    crown.finish()
    louvers.finish()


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
    mat = paint("YOO Panamá | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. Credits and licences in yoo.sources.json.")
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
    podium()
    lobby()
    shaft()
    terraces()
    crown()
    bpy.context.view_layer.update()
    blend = HERE/"yoo.blend"
    glb = HERE/"yoo.glb"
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
    assert not (HERE/"yoo.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
