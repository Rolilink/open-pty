"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/mirador.py."""
from collections import Counter
from math import radians
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Centro de Visitantes de Miraflores"
ANGLE = radians(-44.5078760863)
HEIGHT = 32.0
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Concrete": (.85,0,{"Plinth":"847d6f","Limestone":"d6c2a0","Soffit":"b7ab96",
                         "Paving":"beb29e","Stone":"9e9583"}),
    "Paint": (.72,0,{"Ivory":"eee4cc","Sand":"c6a276","Flint":"64666a"}),
    "Glass": (.24,.19,{"Blue":"365568","Shade":"243c48","Rail":"709097"}),
    "Metal": (.43,.44,{"Steel":"939c9f","Iron":"464e50","Zinc":"596a71"}),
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
    scene["origin_lat_lon"] = [8.997135280315572, -79.59106676152072]
    scene["survey"] = "OSM contributors, ODbL 1.0. See mirador.md for sources and estimates."
    scene["datum"] = "Ground at origin. X east, Y north, Z up. 32 m estimated height. Floor spacing and architectural details estimated."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 76
                view.region_3d.view_location = (0, 0, 13)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Site frame (along lock frontage toward southeast, toward locks, height).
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



# OSM frontage is along x. The stepped rear notch faces the approach.
# Hold the canal frontage at s <= 19.45 to clear the chamber obstacle.
PLAN = [(-3.8,-25.35),(8.26,-25.34),(8.24,-20.63),(19.46,-20.63),
        (19.23,19.35),(-20.98,19.35),(-20.77,-15.39),(-3.8,-15.39)]
DECKS = (12.35,16.55,20.75,24.95)


def podium():
    g=collection("01 | Foundation and arcades")
    base=Part(g,"Lockside foundation","Plinth")
    base.floor(PLAN,0,.48)
    base.finish()
    boxes(g,"Gallery base","Stone",(-20.39,18.95,-14.82,14.17,.4,12.11))
    boxes(g,"Entry wing","Limestone",(-3.48,18.96,-20.23,-14.51,.39,12.14))
    boxes(g,"Canal arcade","Shade",(-19.86,18.26,14.08,14.51,.43,12.17))
    boxes(g,"Structural bents","Soffit",
          *((x-.49,x+.49,15.91,18.31,.39,12.19) for x in range(-19,18,6)))
    boxes(g,"Mid Arcade beams","Limestone",
          *((-20.67,18.86,13.96,18.65,h,h+.55) for h in (3.82,7.67,11.52)))
    boxes(g,"Mid Low glazed returns","Blue",
          *((a,b,-12.45,12.51,h,h+2.28) for a,b in [(-20.5,-20.36),(18.85,19.11)]
            for h in (1.08,4.92,8.81)))
    boxes(g,"Near Basement fins","Sand",
          *((a,b,s-.13,s+.13,.51,11.98) for a,b in [(-20.65,-20.33),(18.89,19.19)]
            for s in range(-12,13,2)))
    boxes(g,"Near Arcade frames","Steel",
          *((x-.075,x+.075,14.44,14.63,.5,12.06) for x in range(-19,19,2)))


def lobby():
    g=collection("02 | Entrance")
    boxes(g,"Entrance glazing","Blue",(-3.19,7.74,-22.08,-20.15,.42,10.69))
    boxes(g,"Entrance lintel","Sand",(-3.4,7.98,-22.18,-20.02,10.61,12.49))
    boxes(g,"Mid Vestibule","Shade",(-.47,5.04,-22.65,-21.95,.61,3.88))
    boxes(g,"Mid Porte cochere","Ivory",(-3.64,8.08,-25.13,-21.84,3.78,4.21))
    boxes(g,"Mid Entrance stair","Paving",
          *((-2.85+.14*i,7.51-.14*i,-25.18+.34*i,-22.01,.46,.56+.125*i) for i in range(4)))
    boxes(g,"Mid Entry supports","Steel",
          *((x-.12,x+.12,-24.64,-24.41,.43,3.92) for x in (-3.15,7.73)))
    boxes(g,"Near Entry mullions","Iron",
          *((x-.067,x+.067,-22.23,-21.94,.51,10.69)
            for x in (-3.15,-1.58,0,1.54,3.08,4.62,6.16,7.7)),
          *((-3.18,7.75,-22.24,-22.01,h,h+.14) for h in (3.19,6.02,8.35)),
          *((x-.052,x+.052,-22.72,-22.54,.74,3.79) for x in (-.4,.93,2.28,3.61,4.97)))
    boxes(g,"Near Ceiling battens","Zinc",
          *((x,x+.097,-24.98,-22.24,3.64,3.81) for x in (-3.4+.39*i for i in range(29))))
    boxes(g,"Near Door pulls","Steel",
          *((x-.029,x+.029,-22.81,-22.58,1.52,2.61) for x in (2.12,2.44)))


def museum():
    g=collection("03 | Museum and circulation")
    boxes(g,"Exhibition hall","Limestone",(-20.02,18.39,-14.65,6.42,12,26.48))
    boxes(g,"North gallery","Sand",(-3.24,18.43,-19.97,-14.53,12.04,26.16))
    boxes(g,"Lift core","Ivory",(-3.27,7.87,-21.93,-16.7,12.01,29.69))
    boxes(g,"Rear ribbon windows","Blue",
          *((-19.67,-3.15,-14.79,-14.56,y,y+2.16) for y in (13.37,17.57,21.77)),
          *((7.83,17.61,-20.11,-19.85,y,y+2.16) for y in (13.37,17.57,21.77)))
    boxes(g,"Mid Lift glazing","Shade",(-1.99,6.59,-22.06,-21.84,12.59,28.46))
    boxes(g,"Mid Lift sunbreaks","Zinc",
          *((-2.12,6.71,-22.46,-21.92,y,y+.14) for y in (13.35+i*.94 for i in range(16))))
    boxes(g,"Mid End screens","Sand",(-20.4,-19.85,-13.51,4.65,12.12,26.56),
          (18.26,18.85,-13.51,4.65,12.12,26.56))
    boxes(g,"Near End lights","Blue",
          *((a,b,s,s+1.56,h,h+2.91) for a,b in [(-20.49,-20.36),(18.8,18.96)]
            for s in (-12.71,-9.9,-7.09,-4.28,-1.47,1.34) for h in (12.91,17.11,21.31)))
    boxes(g,"Near End shades","Ivory",
          *((a,b,-13.24,4.13,h,h+.14) for a,b in [(-20.73,-20.26),(18.71,19.18)]
            for h in (15.88,20.08,24.28)))
    boxes(g,"Near Rear frames","Steel",
          *((x,x+.105,s-.19,s+.07,h,h+2.17) for s,x0,n in [(-14.79,-19.42,10),(-20.11,8.02,6)]
            for x in (x0+i*1.77 for i in range(n)) for h in (13.37,17.57,21.77)))


def terraces():
    g=collection("04 | Lock observation galleries")
    boxes(g,"Canal glazing","Blue",(-19.85,18.17,6.25,9.13,12.16,26.08))
    boxes(g,"Viewing decks","Limestone",
          *((-20.67,18.93,5.99,19.34-.36*i,y-.46,y) for i,y in enumerate(DECKS)))
    boxes(g,"Gallery columns","Ivory",
          *((x-.31,x+.31,15.91,16.54,12.19,28.73) for x in range(-19,18,6)))
    boxes(g,"Mid Arcade doors","Shade",
          *((x-1.63,x+1.63,9.04,9.24,y-.01,y+2.95)
            for x in range(-16,16,6) for y in DECKS[:3]))
    boxes(g,"Mid Deck paving","Paving",
          *((-20.53,18.81,9.07,19.23-.36*i,h-.02,h+.04) for i,h in enumerate(DECKS)))
    glass=Part(g,"Mid Balustrade panels","Rail")
    cap=Part(g,"Near Handrails","Steel")
    posts=Part(g,"Near Guard uprights","Iron")
    for i,h in enumerate(DECKS):
        s=19.08-.36*i
        glass.box(-20.44,18.71,s-.09,s,h+.03,h+.97)
        cap.box(-20.55,18.79,s-.131,s+.04,h+.96,h+1.07)
        for k in range(27):
            x=-20.43+k*1.504
            posts.box(x-.034,x+.034,s-.13,s+.027,h,h+1.04)
        for x in (-20.44,18.69):
            glass.box(x-.05,x+.05,6.45,s-.02,h+.01,h+.96)
            cap.box(x-.08,x+.08,6.39,s,h+.95,h+1.07)
            for t in range(7,18,2):
                posts.box(x-.072,x+.072,t-.039,t+.039,h,h+1.04)
    for part in (glass,cap,posts):
        part.finish()
    boxes(g,"Near Curtain wall","Steel",
          *((x-.05,x+.05,9.08,9.32,12.3,24.68) for x in range(-19,19,2)))
    boxes(g,"Near Deck fascia","Flint",
          *((-20.63,18.89,19.3-.36*i,19.38-.36*i,y-.38,y-.27) for i,y in enumerate(DECKS)))


def canopy():
    g=collection("05 | Roof and shade")
    boxes(g,"Rear roof","Soffit",(-20.53,18.83,-15.12,6.59,26.4,26.84),
          (-3.39,18.91,-20.22,-14.8,26.14,26.67))
    boxes(g,"Main sun roof","Zinc",(-20.69,19.12,4.63,19.38,28.62,29.17))
    boxes(g,"Head house","Flint",(-3.43,8.02,-22.12,-15.53,29.56,31.56))
    boxes(g,"Roof cap","Ivory",(-3.69,8.21,-22.49,-15.78,31.51,HEIGHT))
    boxes(g,"Mid Clerestory","Shade",(-18.5,17.45,4.95,6.87,26.79,28.7))
    boxes(g,"Mid Edge channels","Ivory",(-20.73,19.17,19.24,19.46,28.38,29.23),
          (-20.73,-20.54,4.86,19.36,28.35,29.19),(18.99,19.2,4.86,19.36,28.35,29.19))
    rafters=Part(g,"Near Canopy ribs","Steel")
    for x in range(-19,18,3):
        rafters.box(x-.082,x+.082,6.49,19.29,28.31,28.67)
        if (x+19)%6==0:
            rafters.beam((x,16.21,27.22),(x,18.8,28.42),.118)
    rafters.finish()
    boxes(g,"Mid Roof girders","Zinc",(-20.55,18.96,16.04,16.39,28.09,28.64),
          (-20.53,18.93,6.43,6.72,28.18,28.64))
    boxes(g,"Near Balcony lights","Iron",
          *((x-.17,x+.17,13.42,13.76,h-.58,h-.44)
            for h in DECKS[1:] for x in range(-16,16,6)))
    boxes(g,"Near Roof seams","Steel",
          *((x-.034,x+.034,4.64,19.3,29.16,29.25) for x in range(-20,19)))
    boxes(g,"Near Vent blades","Iron",
          *((-3.22,7.84,-22.23,-22.08,h,h+.082) for h in (29.76+.21*i for i in range(8))))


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
    mat = paint("Centro de Visitantes de Miraflores | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. Credits and licences in mirador.sources.json.")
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
    museum()
    terraces()
    canopy()
    bpy.context.view_layer.update()
    blend = HERE/"mirador.blend"
    glb = HERE/"mirador.glb"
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
    assert not (HERE/"mirador.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
