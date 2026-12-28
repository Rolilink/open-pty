"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/transistmica.py."""
from collections import Counter
from math import atan2, hypot, floor
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Puente Transístmica • Río Chagres"
# City coordinates from tile -6_-13. The deck runs from south to north.
SOUTH = (-11703.99, -25826.85)
NORTH = (-11689.16, -26016.76)
DX, DN = NORTH[0]-SOUTH[0], SOUTH[1]-NORTH[1]
ANGLE = atan2(DN, DX)
LENGTH = hypot(DX, DN)
STEP = LENGTH/24
HEIGHT = 10.10
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Asphalt": (.93, 0, {"Road":"595d61", "Patch":"42464b"}),
    "Concrete": (.86, 0, {"Formwork":"a3a39d", "Fascia":"b6b6ad", "Beam":"979a96",
                         "Cap":"b7b3a8", "Coping":"d7d4ca", "Barrier":"bcb9ae",
                         "Haunch":"898c87", "Stain":"777d73"}),
    "Metal": (.53, .37, {"Steel":"697078", "Joint":"343941"}),
    "Paint": (.69, 0, {"Yellow":"efbc3a", "White":"e7e6d9"}),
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
    scene["origin_lat_lon"] = [9.204372247990525, -79.62636440932279]
    scene["survey"] = "OSM contributors, ODbL 1.0. See transistmica.md for sources and estimates."
    scene["datum"] = "Estimated pier toe at 25 m ASL. X east, Y north, Z up. Deck profile estimated."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 168
                view.region_3d.view_location = (0, 0, 5)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Axis coordinates (toward north end, across to east, height from pier toes).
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

    def run(self, stations, left, right, low, high):
        # Sweep one closed section along a sampled vertical profile. Keep
        # shared rings between intervals so the editable faces are quads.
        start = len(self.verts)
        for j,x in enumerate(stations):
            h = grade(x)
            for s,z in ((left,low),(right,low),(right,high),(left,high)):
                self.verts.append(local((x,s,h+z)))
            base = start+j*4
            if j == 0:
                self.faces.append(tuple(range(base,base+4)))
            else:
                for k in range(4):
                    a,b = base+k,base+(k+1)%4
                    self.faces.append((a-4,b-4,b,a))
        self.faces.append(tuple(reversed(range(base,base+4))))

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


# A half smoothstep on each side of the central crest. The bridge is
# polygonal between the 25 control sections, including for the paint.
def level(i):
    t = abs(i)/12
    return 9-(1 if i<0 else .5)*t*t*(3-2*t)


def grade(x):
    u = max(-12.,min(12.,x/STEP))
    i = min(11,floor(u))
    return level(i)+(level(i+1)-level(i))*(u-i)


STATIONS = [i*STEP for i in range(-12,13)]
BENTS = STATIONS[4:-1:4]
BEAMS = [-4.24,-2.12,0,2.12,4.24]


def roadway():
    group = collection("01 | Route 3 carriageway")
    deck = Part(group,"Traffic deck w177689218","Road")
    deck.run(STATIONS,-5.46,5.46,-.39,0)
    deck.finish()
    fascia = Part(group,"Mid Slab edges","Fascia")
    soffit = Part(group,"Mid Slab soffit","Formwork")
    soffit.run(STATIONS,-5.39,5.39,-.44,-.38)
    for side in (-1,1):
        fascia.run(STATIONS,*sorted([5.38*side,5.50*side]),-.44,-.045)
    fascia.finish()
    soffit.finish()
    # End seals sit inside the two mapped limits. Nothing extends onto
    # either approach and the joints sit below the painted lane markings.
    strips = Part(group,"Near Asphalt joint recesses","Patch")
    joints = Part(group,"Near Expansion gaps","Joint")
    plates = Part(group,"Near Steel nosing angles","Steel")
    for x in [STATIONS[0]+.19,*BENTS,STATIONS[-1]-.19]:
        strips.run((x-.14,x+.14),-5.18,5.18,-.01,.003)
        joints.run((x-.03,x+.03),-5.18,5.18,-.015,.007)
        for d in (-.052,.052):
            plates.run((x+d-.02,x+d+.02),-5.18,5.18,-.003,.006)
    for part in (strips,joints,plates):
        part.finish()


def girders():
    group = collection("02 | Longitudinal girders")
    diaphragms = Part(group,"Mid End and bent diaphragms","Haunch")
    ties = Part(group,"Near Intermediate cross beams","Beam")
    for j,s in enumerate(BEAMS):
        label = "Girder %d"%(j+1)
        web = Part(group,("" if j in (0,4) else "Mid ")+label,"Beam")
        web.run(STATIONS[::4],s-.155,s+.155,-1.86,-.27)
        web.finish()
        flange = Part(group,"Mid "+label+" flanges","Formwork")
        flange.run(STATIONS,s-.38,s+.38,-1.77,-1.51)
        flange.run(STATIONS,s-.45,s+.45,-.61,-.43)
        flange.finish()
    for i,x in enumerate(STATIONS[::2]):
        if i in (0,12):
            x += .18 if i==0 else -.18
        if i%2==0:
            diaphragms.run((x-.15,x+.15),-4.23,4.23,-1.48,-.43)
        else:
            ties.run((x-.11,x+.11),-4.18,4.18,-1.23,-.45)
    diaphragms.finish()
    ties.finish()


def bents():
    group = collection("03 | Five estimated pier bents")
    shoes = Part(group,"Near Bearing plates","Steel")
    collars = Part(group,"Near Waterline discolouration","Stain")
    braces = Part(group,"Mid Flared concrete heads","Haunch")
    for i,x in enumerate(BENTS,1):
        h = grade(x)-1.86
        shafts = Part(group,"Pier pair %02d"%i,"Formwork")
        cap = Part(group,"Crosshead %02d"%i,"Cap")
        # Web reaches the cap at every detail level. Bearing plates
        # project on either side under the wider lower flange.
        cap.box(x-.89,x+.89,-4.87,4.87,h-1.11,h)
        for s in (-2.86,2.86):
            shafts.box(x-.69,x+.69,s-.65,s+.65,0,h-1.11)
            collars.box(x-.697,x+.697,s-.657,s+.657,.57,1.22)
            braces.solid(*[[local((x+u,s+v,z)) for u,v in
                          ((-a,-b),(-a,b),(a,b),(a,-b))]
                          for a,b,z in [(.695,.66,h-1.94),(.83,1.52,h-1.11)]])
        for s in BEAMS:
            shoes.box(x-.46,x+.46,s-.43,s+.43,h,h+.10)
        shafts.finish()
        cap.finish()
    for part in (collars,braces,shoes):
        part.finish()


def parapets():
    group = collection("04 | Open concrete rails")
    for side,name in ((-1,"West"),(1,"East")):
        s = side*5.35
        wall = Part(group,name+" parapet","Barrier")
        wall.run(STATIONS[::2],s-.15,s+.15,-.095,.69)
        coping = Part(group,name+" top rail","Coping")
        coping.run(STATIONS[::2],s-.135,s+.135,.92,1.10)
        anchors = Part(group,name+" rail anchors","Barrier")
        uprights = Part(group,"Mid "+name+" rail dividers","Barrier")
        slots = Part(group,"Near "+name+" slot dividers","Barrier")
        drains = Part(group,"Near "+name+" scupper recesses","Joint")
        for i in range(97):
            x = (i-48)*STEP/4
            if i in (0,96):
                x *= 1-.25/(LENGTH/2)
            post = anchors if i%32==0 else uprights if i%2==0 else slots
            half = .25 if post==anchors else .155
            post.run((x-half,x+half),s-.127,s+.127,.654,.947)
            if i%4==2:
                inner = 5.20*side
                drains.run((x-.19,x+.19),inner-.011,inner+.011,.021,.132)
        for part in (wall,coping,anchors,uprights,slots,drains):
            part.finish()


def markings():
    group = collection("05 | Two-way traffic markings")
    lines = Part(group,"Mid Double yellow centre lines","Yellow")
    edges = Part(group,"Mid White edge lines","White")
    for side in (-1,1):
        s = .133*side
        lines.run(STATIONS,s-.062,s+.062,-.008,.009)
        s = 3.55*side
        edges.run(STATIONS,s-.075,s+.075,-.008,.009)
    lines.finish()
    edges.finish()
    stripes = Part(group,"Near West shoulder hatching","White")
    # Each diagonal lies on one planar deck interval.
    for x in STATIONS[:-1]:
        for k in (.25,.75):
            a = x+k*STEP
            plan = [(a-.83,-5.09),(a-.54,-5.09),(a+.83,-3.72),(a+.54,-3.72)]
            stripes.solid(*[[local((u,s,grade(u)+offset)) for u,s in plan]
                            for offset in (-.008,.009)])
    stripes.finish()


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
    mat = paint("Transístmica | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. See transistmica.md.")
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
    roadway()
    girders()
    bents()
    parapets()
    markings()
    bpy.context.view_layer.update()
    blend = HERE/"transistmica.blend"
    glb = HERE/"transistmica.glb"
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
    assert far_count < 1000 and abs(far_box[5]-HEIGHT)<.001 and abs(far_box[2])<.0001
    assert len([o for o in far if o.name.startswith("Pier pair")]) == 5
    assert abs(signature(mid)[2][5]-HEIGHT)<.001
    for obj in far:
        if obj.name.startswith("Pier pair"):
            assert abs(signature([obj])[2][2]) < .00001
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
    assert not (HERE/"transistmica.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
