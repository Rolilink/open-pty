"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/white.py."""
from collections import Counter
from math import radians
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "P.H. White Tower"
ANGLE = radians(-14.3433683638)
HEIGHT = 218.0
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Concrete": (.86, 0, {"Shell":"c6c9c5", "Stone":"887e71", "Paving":"beb4a0",
                          "Shadow":"384852", "Limestone":"d6cfc1"}),
    "Paint": (.64, 0, {"Porcelain":"f4f2e9", "Pearl":"e5e7e3", "Fog":"bbc4c6",
                       "Flint":"74828c"}),
    "Glass": (.21, .20, {"Blue":"46738a", "Shade":"29485a", "Guard":"80a8b0",
                          "Doors":"354f5d", "Pool":"369d9f"}),
    "Metal": (.39, .48, {"Charcoal":"3b494f", "Steel":"a4b3b8", "Bronze":"b19164",
                         "Zinc":"71808b"}),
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
    scene["origin_lat_lon"] = [8.973355023443514, -79.52949173846517]
    scene["survey"] = "OSM contributors, ODbL 1.0. See white.md for sources and estimates."
    scene["datum"] = "Ground at origin. X east, Y north, Z up. 218 m OSM height. Floor spacing and architectural details estimated."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 280
                view.region_3d.view_location = (0, 0, 108)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Shaft frame (toward the bay, across the frontage, height).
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


# Projected PBF vertices in the shaft frame, rounded to 0.1 mm.
# The parent and the nine-level part share the same nodes.
SITE = [(-26.0299,-16.276), (-16.1667,-16.3665), (10.1888,-16.279),
        (32.8432,-16.2839), (23.098,16.8941), (14.4061,16.5937),
        (13.8266,17.7008), (-30.6326,15.8838), (-26.6389,-11.9992)]
SHAFT = [(-2.3067,-13.255), (19.7928,-13.255), (19.7632,-3.738),
         (21.8977,-3.7358), (21.8425,11.4958), (19.7108,11.5043),
         (19.7024,15.8217), (2.392,15.8186), (2.4225,6.8379),
         (-6.0672,6.8397), (-6.0377,-4.2756), (2.9643,-4.2714),
         (2.9766,-8.7953), (-2.3221,-8.7875)]
BASE = 30.6
COUNT = 53
PITCH = 3.42
ROOF = BASE + COUNT*PITCH


def inset(k):
    return [(x*k,s*k) for x,s in SITE]


def street(t,d):
    # Local t along the mapped Balboa edge. Positive d recedes into the lobby.
    return (27.9706-.28181*t-.95947*d, .3051+.95947*t-.28181*d)


def frontage(part,t0,t1,d0,d1,h0,h1):
    part.floor([street(t0,d0),street(t1,d0),street(t1,d1),street(t0,d1)],h0,h1)


def podium():
    group = collection("01 | Nine level base")
    plinth = Part(group,"White Tower parcel","Stone")
    plinth.floor(inset(.989),0,.37)
    plinth.finish()
    edge = Part(group,"Amenity deck","Limestone")
    edge.floor(inset(.986),BASE-.54,BASE)
    edge.finish()
    wall = Part(group,"Recessed base","Shadow")
    wall.floor(inset(.945),5.08,BASE-.20)
    wall.finish()
    bands = Part(group,"Mid Parking fascia","Pearl")
    blades = Part(group,"Near Ventilation blades","Zinc")
    trim = Part(group,"Mid Edge liner","Fog")
    for i in range(8):
        h = 5.10 + i*3.12
        bands.floor(inset(.979),h,h+1.1)
        trim.floor(inset(.983),h+.95,h+1.14)
        for k in range(4):
            z=h+1.28+.44*k
            frontage(blades,-16.25,16.21,.87,1.98,z,z+.12)
    for part in (bands,blades,trim):
        part.finish()
    blades = Part(group,"Mid Balboa screen","Porcelain")
    for t in (-15.6,-12,-8.4,-4.8,4.8,8.4,12,15.6):
        frontage(blades,t-.22,t+.22,.39,1.93,5.08,BASE-.29)
    blades.finish()
    lintel = Part(group,"Portico stripe","Shell")
    frontage(lintel,-4.56,4.56,.46,1.98,5.08,BASE-.46)
    lintel.finish()
    flutes = Part(group,"Near Bronze fluting","Bronze")
    for i in range(-10,11):
        frontage(flutes,.406*i-.05,.406*i+.05,.28,.58,5.3,BASE-.53)
    flutes.finish()
    boxes(group,"Mid North stair","Shell",(-19.7,-14.8,-15.98,-14.61,4.93,BASE-.12))
    boxes(group,"Mid Terrace paving","Paving",(-26.2,-6.39,-12.82,12.69,BASE-.06,BASE+.08))
    boxes(group,"Mid Pool coping","Porcelain",(-23.17,-14.03,-10.92,10.92,BASE+.04,BASE+.33))
    boxes(group,"Mid Open pool","Pool",(-22.83,-14.37,-10.58,10.58,BASE+.32,BASE+.36))
    boxes(group,"Near Pool steps","Guard",
          *((-22.7,-20.4,9.12+k*.45,9.47+k*.45,BASE+.35,BASE+.38) for k in range(3)))
    boxes(group,"Near Pergola supports","Steel",
          *((a,a+.16,b,b+.16,BASE+.04,BASE+3.02) for a in (-12.46,-8.33) for b in (-9,-3,3,9)))
    boxes(group,"Near Pergola sun blades","Limestone",
          *((-12.8,-7.92,s,s+.23,BASE+2.99,BASE+3.26)
            for s in (-9.57+.51*i for i in range(39))),
          (-12.52,-12.28,-9.59,10.08,BASE+2.83,BASE+3.02),
          (-8.42,-8.2,-9.59,10.08,BASE+2.83,BASE+3.02))
    rims = Part(group,"Mid Podium parapet","Pearl")
    ring = inset(.971)
    for a,b in zip(ring,ring[1:]+ring[:1]):
        rims.beam((*a,BASE+.46),(*b,BASE+.46),.19,1.02)
    rims.finish()


def lobby():
    group = collection("02 | Avenida Balboa arcade")
    base = Part(group,"Ground floor","Stone")
    base.floor([(-25.22,-15.63),(26.46,-15.60),(17.44,15.84),
                (-28.92,14.84)],.26,5.27)
    base.finish()
    portal = Part(group,"Lobby wall","Doors")
    frontage(portal,-11.9,13.6,4.18,6.54,.31,5.14)
    portal.finish()
    piers = Part(group,"Arcade piers","Limestone")
    shoes = Part(group,"Near Pier plinths","Stone")
    for t in (-14,-9,-5.35,5.35,9,14):
        frontage(piers,t-.48,t+.48,.94,4.47,.33,5.22)
        frontage(shoes,t-.52,t+.52,.87,4.52,.34,.96)
    piers.finish()
    shoes.finish()
    hood = Part(group,"Mid Entrance canopy","Bronze")
    frontage(hood,-5.85,5.85,.14,5,3.87,4.15)
    hood.finish()
    lip = Part(group,"Near Canopy fascia","Porcelain")
    frontage(lip,-5.94,5.94,.11,5.01,4.11,4.31)
    lip.finish()
    doors = Part(group,"Near Double doors","Blue")
    frame = Part(group,"Near Shopfront frames","Steel")
    pulls = Part(group,"Near Paired pulls","Bronze")
    for t in (-1,1):
        frontage(doors,t-.97,t+.97,3.97,4.25,.6,3.17)
        frontage(pulls,.17*t-.034,.17*t+.034,3.81,4,1.36,2.41)
    for t in range(-10,13,2):
        frontage(frame,t-.06,t+.06,3.93,4.25,.46,4.96)
    frontage(frame,-11.91,13.54,3.89,4.25,3.09,3.22)
    for part in (doors,frame,pulls):
        part.finish()
    paving = Part(group,"Mid Steps","Paving")
    for i in range(3):
        frontage(paving,-4.64+.14*i,4.64-.14*i,.44+i*.42,4.33,.34,.48+.1*i)
    paving.finish()
    roof = Part(group,"Near Suspended soffit","Charcoal")
    for i in range(-13,14):
        frontage(roof,i*.37-.05,i*.37+.05,.24,4.24,3.74,3.89)
    roof.finish()


def shaft():
    group = collection("03 | Residential shaft")
    # The projecting part of the actual outline is open on the bay side.
    # Close the volume behind its balcony edges and retain both rear returns.
    skin = Part(group,"Bay apartments","Blue")
    skin.floor([(-2.18,-13.08),(19.46,-13.08),(19.46,15.61),(2.55,15.61),
                (2.55,6.65),(-5.91,6.65),(-5.91,-4.11),(3.12,-4.11),
                (3.12,-8.96),(-2.18,-8.96)],BASE-.09,ROOF)
    skin.finish()
    boxes(group,"Vertical loggia recess","Shade",(19.41,19.59,-3.8,11.57,BASE,ROOF))
    boxes(group,"Rear spine","Pearl",(-6.02,-5.76,-4.20,6.74,BASE,ROOF),
          (-5.92,2.63,5.08,6.78,BASE,ROOF),(-5.94,2.66,-4.18,-2.74,BASE,ROOF))
    boxes(group,"Service light","Shade",(-6.10,-5.92,-.24,2.72,BASE+.36,ROOF-.35))
    boxes(group,"South end wall","Porcelain",(2.44,5.77,6.60,15.72,BASE,ROOF),
          (15.31,16.70,15.37,15.78,BASE,ROOF))
    boxes(group,"North end wall","Pearl",(-2.23,3.02,-13.19,-9.01,BASE,ROOF),
          (9.34,10.42,-13.19,-12.85,BASE,ROOF))
    boxes(group,"Bay fins","Porcelain",
          (19.42,21.72,-3.73,-3.28,BASE,ROOF),
          (19.42,21.72,11.11,11.47,BASE,ROOF),
          (19.44,20.46,3.56,4.18,BASE,ROOF))
    boxes(group,"Mid Loggia divides","Fog",
          (20.43,21.27,3.69,4.02,BASE,ROOF),
          (19.38,19.68,-12.96,-12.31,BASE,ROOF),
          (19.38,19.66,14.92,15.45,BASE,ROOF))
    boxes(group,"Mid Vertical frames","Steel",
          *((19.42,19.68,t-.062,t+.062,BASE,ROOF)
            for t in (-10.4,-8.1,-5.8,-1.45,.18,1.97,5.78,7.66,9.44,13.44)),
          *((x-.062,x+.062,-13.17,-12.94,BASE,ROOF)
            for x in (4.95,7.26,12.58,14.86,17.14)),
          *((x-.062,x+.062,15.54,15.74,BASE,ROOF)
            for x in (8.15,10.57,12.99,18.05)))
    boxes(group,"Mid Rear strip windows","Shade",
          (2.99,3.21,-8.86,-4.17,BASE,ROOF),
          (2.48,2.69,7.25,14.9,BASE,ROOF))
    boxes(group,"Near Rear mullions","Steel",
          *((2.41,2.55,t,t+.12,BASE,ROOF) for t in (9.36,11.71,13.79)))


def terraces():
    group = collection("04 | Balconies and slabs")
    band = Part(group,"Mid Mapped slab edges","Pearl")
    shadow = Part(group,"Near Spandrel returns","Flint")
    rail = Part(group,"Near Bay balustrades","Guard")
    trim = Part(group,"Near Rail caps","Steel")
    posts = Part(group,"Near Balcony uprights","Charcoal")
    back = Part(group,"Near Core bands","Fog")
    for i in range(COUNT):
        h = BASE + i*PITCH
        band.floor(SHAFT,h,h+.36)
        shadow.box(19.44,19.61,-13.02,-3.74,h+.35,h+1.04)
        shadow.box(19.44,19.61,11.49,15.55,h+.35,h+1.04)
        rail.box(21.64,21.77,-3.44,11.21,h+.34,h+1.42)
        trim.box(21.59,21.81,-3.46,11.25,h+1.40,h+1.50)
        for t in (-1.36,1.18,3.85,6.53,9.16):
            posts.box(21.62,21.8,t-.048,t+.048,h+.35,h+1.43)
        back.box(-6.13,-5.92,-.28,2.77,h+.28,h+1.12)
    for part in (band,shadow,rail,trim,posts,back):
        part.finish()


def crown():
    group = collection("05 | Roof screen")
    cornice = Part(group,"Shaft outline","Porcelain")
    cornice.floor(SHAFT,ROOF-.08,ROOF+.46)
    cornice.finish()
    boxes(group,"Recessed roof core","Shell",(3.57,15.18,-7.75,10.82,ROOF+.39,216.40))
    boxes(group,"Crown shadow","Shade",(14.94,17.42,-7.34,10.31,ROOF+.45,217.4))
    boxes(group,"Twin shoulders","Porcelain",(14.79,20.39,-3.45,-2.78,ROOF+.36,217.78),
          (14.79,20.39,10.53,11.19,ROOF+.36,217.78))
    boxes(group,"Roof blade 218 m","Pearl",(13.72,20.64,-3.68,11.45,217.32,HEIGHT))
    boxes(group,"Mid Upper coping","Porcelain",(3.25,15.34,-8.04,10.93,216.30,216.67))
    boxes(group,"Mid Crown louvres","Zinc",
          *((17.39,17.8,-6.96,10.32,213+i*.56,213.17+i*.56) for i in range(8)))
    boxes(group,"Near Vertical vanes","Porcelain",
          *((17.41,18.89,t,t+.145,ROOF+.44,217.46) for t in (-2.06+i*.94 for i in range(13))))
    lip = Part(group,"Near Roof parapet","Fog")
    for a,b in zip(SHAFT,SHAFT[1:]+SHAFT[:1]):
        lip.beam((*a,ROOF+.87),(*b,ROOF+.87),.14,.96)
    lip.finish()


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
    mat = paint("P.H. White Tower | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. Credits and licences in white.sources.json.")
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
    blend = HERE/"white.blend"
    glb = HERE/"white.glb"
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
    assert not (HERE/"white.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
