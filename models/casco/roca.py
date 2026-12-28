"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/roca.py."""
from collections import Counter
from math import radians
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "PH Punta Roca"
ANGLE = radians(42.7565243380986)
HEIGHT = 138.0
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Concrete": (.86, 0, {"Shell":"c8b8a3", "Piers":"aea599", "Apron":"9d998c",
                          "Shadow":"41494c", "Stone":"766957"}),
    "Paint": (.65, 0, {"Clay":"bb694d", "Terra":"954d3e", "Sand":"dca582",
                       "Pearl":"e4ded0", "Ivory":"d6c7b6"}),
    "Glass": (.22, .19, {"Blue":"486577", "Shade":"354a59", "Silver":"71909e",
                          "Transom":"527986", "Doors":"263e4b"}),
    "Metal": (.4, .42, {"Charcoal":"404e56", "Steel":"99a6a5", "Bronze":"987554",
                        "Zinc":"667981"}),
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
    scene["origin_lat_lon"] = [8.971181746484897, -79.51752949430094]
    scene["survey"] = "OSM contributors, ODbL 1.0. See roca.md for sources and estimates."
    scene["datum"] = "Ground at origin. X east, Y north, Z up. 138 m published tip. Floor spacing and architectural details estimated."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 190
                view.region_3d.view_location = (0, 0, 68)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Calle Alberto Boyd frame (northeast along frontage, southeast, height).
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



def twin(part, x0, x1, a, b, low, high):
    # Return identical depths on the street and seaward elevations.
    part.box(x0, x1, a, b, low, high)
    part.box(x0, x1, -b, -a, low, high)


def reflect(lo, hi):
    return [(-hi, -lo), (lo, hi)]


def cut(x, s, d):
    return [(-x+d,-s), (x-d,-s), (x,-s+d), (x,s-d),
            (x-d,s), (-x+d,s), (-x,s-d), (-x,-s+d)]


def podium():
    group = collection("01 | Inset podium")
    # Three shared lot lines. Leave room for The Point's built mesh at -X.
    boxes(group,"Alberto Boyd base","Piers",(-14.70,15.13,-10.55,15.10,.02,5.0))
    boxes(group,"Recessed garage","Shadow",(-14.59,15.01,-13.80,14.92,4.86,15.73))
    boxes(group,"Podium perimeter","Shell",(-14.88,15.35,-14.91,15.29,15.44,15.90))
    boxes(group,"Mid Upper paving","Apron",(-14.68,15.16,-14.70,15.08,15.89,15.96))
    boxes(group,"Mid Parking courses","Ivory",
          *((-14.78,15.18,-14.28,15.16,z,z+.79) for z in (4.77,7.43,10.10,12.77)))
    fins = Part(group,"Garage pilasters","Clay")
    grille = Part(group,"Near Garage ventilation","Steel")
    lintel = Part(group,"Mid Perforated screen headers","Sand")
    for x in (-14.1,-9.32,-4.54,.24,5.02,9.8,14.58):
        fins.box(x-.36,x+.36,-14.52,-13.71,4.74,15.47)
    for z in (5.6,8.27,10.94,13.61):
        lintel.box(-14.57,15,-14.07,-13.69,z+1.50,z+1.79)
        for i in range(5):
            h = z+.13+.27*i
            grille.box(-14.49,14.94,-14.14,-13.78,h,h+.09)
    for part in (grille, fins, lintel):
        part.finish()
    boxes(group,"Mid Side risers","Terra",
          *((x0,x1,-10.40,11.2,4.87,15.55) for x0,x1 in [(-14.75,-14),(14.8,15.2)]))


def lobby():
    group = collection("02 | Street entrance")
    boxes(group,"Threshold","Apron",(-14.89,15.4,-15.5,15.32,0,.29))
    boxes(group,"Foyer","Doors",(-6.58,6.58,-12.29,-10.51,.23,4.9))
    boxes(group,"Mid Canopy","Bronze",(-5.30,5.30,-15.46,-12.21,3.32,3.55))
    boxes(group,"Near Canopy return","Pearl",(-5.37,5.37,-15.50,-12.15,3.53,3.66))
    boxes(group,"Near Door transom","Transom",(-2.3,2.3,-12.36,-12.25,2.74,3.31))
    boxes(group,"Near Door glazing","Blue",
          *((x0,x1,-12.39,-12.20,.54,2.76) for x0,x1 in reflect(.02,1.54)))
    boxes(group,"Near Paired pulls","Bronze",
          *((x0,x1,-12.47,-12.37,1.18,2.02) for x0,x1 in reflect(.15,.205)))
    boxes(group,"Near Shopfront frames","Steel",
          *((x-.055,x+.055,-12.43,-12.24,.43,3.36)
            for x in (-5.9,-4.65,-3.1,-1.55,0,1.55,3.1,4.65,5.9)),
          (-6.48,6.48,-12.45,-12.27,2.69,2.78))
    boxes(group,"Near Entry steps","Shell",
          *((-4.8+i*.2,4.8-i*.2,-15.40+.38*i,-12.24,.28,.38+.095*i) for i in range(3)))
    boxes(group,"Mid Garage doors","Charcoal",
          *((a,b,-10.69,-10.49,.29,4.45) for a,b in reflect(7.11,13.72)))
    boxes(group,"Near Roller ribs","Zinc",
          *((a,b,-10.76,-10.66,z,z+.055) for a,b in reflect(7.11,13.72)
            for z in (.49+.29*i for i in range(13))))
    boxes(group,"Street colonnade","Stone",
          *((x-.52,x+.52,-14.27,-10.28,.28,4.89) for x in (-14.1,-6.60,6.60,14.58)))
    boxes(group,"Near Façade reveals","Sand",
          *((x-.33,x+.33,-14.33,-14.22,.71,4.68) for x in (-14.1,-6.60,6.60,14.58)))
    boxes(group,"Near Canopy rods","Charcoal",
          *((x-.06,x+.06,-15.03,-14.91,.35,3.39) for x in (-4.3,4.3)))
    boxes(group,"Near Soffit battens","Stone",
          *((x-.042,x+.042,-15.33,-12.35,3.22,3.34) for x in (.46*i for i in range(-10,11))))


BASE, PITCH, N = 15.9, 2.9, 37
SHOULDER = BASE + PITCH*N


def shaft():
    group = collection("03 | Apartment elevations")
    core = Part(group,"Windowed shaft","Blue")
    core.floor(cut(11.48,10.52,2.20), BASE, SHOULDER)
    core.finish()
    cheeks = Part(group,"Clay cheek walls","Clay")
    rhythm = Part(group,"End bays","Shade")
    trims = Part(group,"Mid Sandstone margins","Sand")
    centre = Part(group,"Recessed loggias","Shade")
    face = Part(group,"Window bays","Transom")
    reveals = Part(group,"Mid Fluted pilasters","Pearl")
    glazing = Part(group,"Near Patio doors","Silver")
    frames = Part(group,"Near Window frames","Charcoal")
    for sign in (-1,1):
        def side(part,x0,x1,s0,s1,h0=BASE,h1=SHOULDER):
            part.box(*sorted((sign*x0,sign*x1)),s0,s1,h0,h1)
        side(cheeks,11.13,12.05,-2.95,2.95)
        side(rhythm,12.04,12.18,-1.07,1.07,BASE+.26,SHOULDER-.52)
        for a,b in reflect(2.72,2.96):
            side(trims,11.82,12.14,a,b)
        for a,b in reflect(3.15,8.24):
            side(face,11.34,11.71,a,b,BASE+.07,SHOULDER-.18)
        for s in (-6.76,-4.93,4.93,6.76):
            side(frames,11.68,11.78,s-.056,s+.056)
    twin(centre,-4.92,4.92,10.49,10.69,BASE,SHOULDER)
    for a,b in reflect(4.66,5.84):
        twin(cheeks,a,b,10.26,12.26,BASE,SHOULDER)
        twin(reveals,a+.11,b-.11,12.20,12.38,BASE+.32,SHOULDER-.42)
    for a,b in reflect(8.51,9.28):
        twin(cheeks,a,b,10.11,11.39,BASE,SHOULDER)
    for a,b in reflect(6,8.36):
        twin(face,a,b,10.48,10.85,BASE+.24,SHOULDER-.24)
    for a,b in reflect(.15,4.38):
        twin(glazing,a,b,10.65,10.73,BASE+.15,SHOULDER-.29)
    for x in (-7.18,-3.10,-1.58,0,1.58,3.10,7.18):
        twin(frames,x-.064,x+.064,10.66,10.92,BASE+.14,SHOULDER-.14)
    for part in (cheeks,rhythm,trims,centre,face,reveals,glazing,frames):
        part.finish()


def terraces():
    group = collection("04 | Balcony bands")
    slab = Part(group,"Mid Chamfered floor edges","Ivory")
    decks = Part(group,"Mid Projecting terraces","Shell")
    rail = Part(group,"Near Grey blue guard panels","Silver")
    trim = Part(group,"Near Balcony handrails","Steel")
    posts = Part(group,"Near Balcony stanchions","Charcoal")
    spandrel = Part(group,"Near End bay spandrels","Sand")
    for i in range(N):
        h = BASE + PITCH*i
        slab.floor(cut(11.91,11.01,2.38),h,h+.27)
        twin(decks,-4.8,4.8,10.63,12.86,h+.015,h+.245)
        twin(rail,-4.64,4.64,12.63,12.75,h+.235,h+1.21)
        twin(trim,-4.72,4.72,12.59,12.79,h+1.2,h+1.29)
        for a,b in reflect(12.12,12.24):
            spandrel.box(a,b,-1.11,1.11,h+.08,h+.58)
        for x in (-4.55,-1.52,1.52,4.55):
            twin(posts,x-.04,x+.04,12.59,12.78,h+.23,h+1.22)
        for a,b in reflect(4.54,4.68):
            twin(rail,a,b,12.10,12.65,h+.26,h+1.18)
    for part in (slab,decks,rail,trim,posts,spandrel):
        part.finish()
    # The far mesh keeps a readable cantilever profile at the projecting bays.
    proxy = Part(group,"Terrace ends","Terra")
    for a,b in reflect(4.68,4.85):
        twin(proxy,a,b,12.18,12.63,BASE,SHOULDER)
    proxy.finish()


def crown():
    group = collection("05 | Roof and lantern")
    boxes(group,"Shoulder cornice","Pearl",(-12.28,12.28,-12.87,12.87,SHOULDER-.12,SHOULDER+.32))
    boxes(group,"Penthouse","Shade",(-9.56,9.56,-9.74,9.74,SHOULDER+.24,128.65))
    boxes(group,"Mid Penthouse band","Shell",(-10.42,10.42,-10.67,10.67,125.95,126.27))
    boxes(group,"Mid Corner posts","Clay",
          *((a,b,c,d,SHOULDER+.26,128.76) for a,b in reflect(8.88,9.89)
            for c,d in reflect(9.03,10.12)))
    boxes(group,"Near Lantern windows","Steel",
          *((x-.07,x+.07,c,d,SHOULDER+.28,128.72)
            for x in range(-8,9,2) for c,d in reflect(9.66,9.88)))
    boxes(group,"Near Terrace parapets","Ivory",
          *((-12.08,12.08,c,d,SHOULDER+.30,SHOULDER+1.12) for c,d in reflect(12.49,12.72)),
          *((a,b,-12.53,12.53,SHOULDER+.30,SHOULDER+1.12) for a,b in reflect(11.85,12.04)))
    boxes(group,"Roof 129 m","Pearl",(-10.4,10.4,-10.5,10.5,128.58,129))
    boxes(group,"Lantern plinth","Clay",(-4.75,4.75,-4.75,4.75,128.98,130.45))
    boxes(group,"Lantern vents","Charcoal",(-3.95,3.95,-3.95,3.95,130.40,132.13))
    boxes(group,"Mid Cap eave","Sand",(-4.41,4.41,-4.41,4.41,132.03,132.32))
    boxes(group,"Near Vent blades","Steel",
          *((-4.02,4.02,-4.02,4.02,h,h+.065) for h in (130.68,131.03,131.38,131.73)))
    cap = Part(group,"Tapered crown","Zinc")
    cap.solid(*[[local((x,s,h)) for x,s in cut(w,w,.19*w)]
               for h,w in ((132.10,4.23),(136.82,.33))])
    cap.finish()
    boxes(group,"Finial","Bronze",(-.18,.18,-.18,.18,136.81,HEIGHT))
    ribs = Part(group,"Near Cap seams","Steel")
    for k in (-1,1):
        ribs.beam((4.21*k,0,132.16),(.31*k,0,136.83),.09)
        ribs.beam((0,4.21*k,132.16),(0,.31*k,136.83),.09)
    ribs.finish()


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
    mat = paint("PH Punta Roca | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. Credits and licences in roca.sources.json.")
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
    blend = HERE/"roca.blend"
    glb = HERE/"roca.glb"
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
    assert not (HERE/"roca.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
