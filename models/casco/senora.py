"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/senora.py."""
from collections import Counter
from math import atan2, hypot, floor
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Panamericana • Río Señora"
# Two end points of w603137820 in tile 16_-9, expressed as city X,Z.
WEST = (32234.11, -16955.31)
EAST = (32290.39, -16976.44)
DX, DN = EAST[0]-WEST[0], WEST[1]-EAST[1]
ANGLE = atan2(DN, DX)
LENGTH = hypot(DX, DN)
STEP = LENGTH/12
HEIGHT = 8.15
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Asphalt": (.96, 0, {"Road":"656564", "Repair":"5b5c5c", "Abrasion":"6c6b69"}),
    "Concrete": (.88, 0, {"Shaft":"a7a69e", "Soffit":"969b96", "Beam":"898d86",
                         "Cap":"b6b4aa", "Pale":"d1cbbd", "Aged":"c5bfb0",
                         "Chalk":"d8d3c8", "Damp":"b4ae9d", "Toe":"aaa794"}),
    "Metal": (.58, .31, {"Bearing":"5e6661", "Seal":"40413f"}),
    "Paint": (.91, 0, {"Ochre":"9e8b64", "Ivory":"a7a398", "Worn":"878377"}),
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
    scene["origin_lat_lon"] = [9.123397121183354, -79.22661880382296]
    scene["survey"] = "OSM contributors, ODbL 1.0. See senora.md for sources and estimates."
    scene["datum"] = "Estimated pier toe at 18 m ASL. X east, Y north, Z up. Deck profile estimated."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 58
                view.region_3d.view_location = (0, 0, 5)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Axis coordinates (toward east end, across to south, height from pier toes).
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


# Estimated symmetric road profile, sampled at six stations per half.
def level(i):
    u = abs(i)/6
    return 7.3-.30*u*u*(3-2*u)


def grade(x):
    u = max(-6., min(6., x/STEP))
    i = min(5, floor(u))
    return level(i)+(level(i+1)-level(i))*(u-i)


STATIONS = [i*STEP for i in range(-6,7)]
PIERS = (-2*STEP, 2*STEP)
BEAMS = (-3.72,-1.24,1.24,3.72)


def roadway():
    group = collection("01 | Panamericana")
    deck = Part(group,"Traffic deck w603137820","Road")
    deck.run(STATIONS,-4.95,4.95,-.31,0)
    deck.finish()
    fascia = Part(group,"Mid Concrete slab edge","Cap")
    underside = Part(group,"Mid Slab underside","Soffit")
    underside.run(STATIONS,-4.92,4.92,-.37,-.30)
    for sign in (-1,1):
        fascia.run(STATIONS,*sorted((sign*4.90,sign*5)),-.37,-.035)
    fascia.finish()
    underside.finish()
    seals = Part(group,"Near Transverse joint seals","Seal")
    margins = Part(group,"Near Paved joint margins","Repair")
    for x in [STATIONS[0]+.16,*PIERS,STATIONS[-1]-.16]:
        margins.run((x-.13,x+.13),-4.665,4.665,-.01,.003)
        seals.run((x-.028,x+.028),-4.67,4.67,-.01,.006)
    seals.finish()
    margins.finish()


def girders():
    group = collection("02 | Three estimated spans")
    for i,s in enumerate(BEAMS):
        name = "Longitudinal web %d"%(i+1)
        web = Part(group,("" if i in (0,3) else "Mid ")+name,"Beam")
        web.run(STATIONS[::4],s-.17,s+.17,-1.52,-.18)
        web.finish()
        flanges = Part(group,"Mid Flanges %d"%(i+1),"Shaft")
        flanges.run(STATIONS[::4],s-.39,s+.39,-1.53,-1.30)
        flanges.run(STATIONS,s-.48,s+.48,-.51,-.36)
        flanges.finish()
    frames = Part(group,"Mid Transverse diaphragms","Soffit")
    for x in [STATIONS[0]+.19,*PIERS,STATIONS[-1]-.19]:
        frames.run((x-.15,x+.15),-3.72,3.72,-1.18,-.36)
    frames.finish()


def bents():
    group = collection("03 | Río Señora supports")
    seats = Part(group,"Near Girder bearings","Bearing")
    collars = Part(group,"Near Water marks","Damp")
    haunches = Part(group,"Mid Haunched pier heads","Soffit")
    for i,x in enumerate(PIERS,1):
        z = grade(x)-1.52
        pair = Part(group,"Pier pair %02d"%i,"Shaft")
        beam = Part(group,"Crosshead %02d"%i,"Cap")
        beam.box(x-.76,x+.76,-4.39,4.39,z-.86,z)
        for s in (-2.53,2.53):
            pair.box(x-.54,x+.54,s-.58,s+.58,0,z-.86)
            collars.box(x-.55,x+.55,s-.59,s+.59,.84,1.19)
            haunches.solid(*[[local((x+u,s+v,h)) for u,v in
                              ((-a,-b),(a,-b),(a,b),(-a,b))]
                            for a,b,h in ((.55,.59,z-1.54),(.72,1.42,z-.86))])
        for s in BEAMS:
            seats.box(x-.39,x+.39,s-.425,s+.425,z,z+.127)
        pair.finish()
        beam.finish()
    for part in (seats,collars,haunches):
        part.finish()


def parapets():
    group = collection("04 | Low solid concrete rails")
    # Tone shifts between pours, a darker lower strip and tapered rain
    # streaks on the traffic faces suggest aged concrete without textures.
    for sign,label in [(-1,"North"),(1,"South")]:
        def bounds(a,b):
            return sorted((sign*a,sign*b))

        toe = Part(group,"Mid "+label+" parapet foot","Toe")
        toe.run(STATIONS,*bounds(4.68,4.97),-.02,.135)
        toe.finish()
        streaks = Part(group,"Near "+label+" runoff marks","Damp")
        edges = Part(group,"Near "+label+" vertical joints","Toe")
        for i in range(6):
            finish = ("Pale","Aged","Pale","Chalk","Pale","Aged")[(i+sign)%6]
            wall = Part(group,label+" solid rail %d"%(i+1),finish)
            section = STATIONS[i*2:i*2+3]
            wall.run(section,*bounds(4.69,5),-.05,.85)
            wall.finish()
            if i:
                x = section[0]
                edges.run((x-.028,x+.028),*bounds(4.684,4.697),.13,.84)
            for j,d in enumerate((.42,1.22,6.53,9.17)):
                x = section[0]+d+sign*.18
                w = (.036,.095,.059,.115)[(i+j)%4]
                z = grade(x)
                bottom = z+.16+.091*((i*3+j+sign)%6)
                top = z+.823-.02*((i+j)%3)
                patch = [(x-w,top),(x+w,top),(x+w*.68,bottom+.08),
                         (x+w*.13,bottom),(x-w*.35,bottom+.04),(x-w*.74,bottom+.13)]
                streaks.solid(*[[local((u,s,h)) for u,h in patch]
                                 for s in bounds(4.683,4.694)])
        streaks.finish()
        edges.finish()


def markings():
    group = collection("05 | Worn surface and faint paint")
    centre = Part(group,"Mid Faded centre paint","Ochre")
    edges = Part(group,"Mid Faded edges","Ivory")
    wear = Part(group,"Near Paint remnants","Worn")
    repair = Part(group,"Near Surface repairs","Repair")
    scuff = Part(group,"Near Aggregate wear","Abrasion")
    # All patch corners sit on one linear interval to follow the crown.
    for i,a in enumerate(STATIONS[:-1]):
        # Match the host's two-way approach offsets. Both centre lines
        # share breaks so the paint fades across the same worn patches.
        for s in (-3.55,-.133,.133,3.55):
            j = 1 if abs(s)<1 else (0 if s<0 else 2)
            part = centre if j==1 else edges
            width = .062 if j==1 else .09
            gap = .38+.17*((i*3+j*2)%5)
            x = a+1.14+.54*((i+2*j)%4)
            part.run((a,x),s-width,s+width,-.004,.008)
            part.run((x+gap,a+STEP),s-width,s+width,-.004,.008)
            if (i+j)%3:
                wear.run((x,x+.8*gap),s-width*.73,s+width*.61,-.003,.007)
        side = -1 if i%5 in (0,2,3) else 1
        s = side*(.97+.38*((i*3)%5))
        x = a+.4+.33*((i*5)%7)
        r = .74+.27*(i%4)
        w = .19+.07*((i*5)%4)
        ring = [(x,s-w*.71),(x+.37*r,s-w),(x+.85*r,s-w*.84),
                (x+r,s-w*.67),(x+.95*r,s+w*.84),(x+.7*r,s+w),
                (x+.14*r,s+w*.77),(x-.06,s+w*.49)]
        part = repair if i%3==0 else scuff
        part.solid(*[[local((u,v,grade(u)+offset)) for u,v in ring]
                     for offset in (-.012,.004)])
    for part in (centre,edges,wear,repair,scuff):
        part.finish()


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
    mat = paint("Río Señora | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. See senora.md.")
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
    blend = HERE/"senora.blend"
    glb = HERE/"senora.glb"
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
    assert far_count < 480 and abs(far_box[5]-HEIGHT)<.001 and abs(far_box[2])<.0001
    assert len([o for o in far if o.name.startswith("Pier pair")]) == 2
    assert abs(signature(mid)[2][5]-HEIGHT)<.001
    for obj in far:
        if obj.name.startswith("Pier pair"):
            assert abs(signature([obj])[2][2]) < .00001
    original = signature(objects)
    assert original[0] < 5000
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
    assert not (HERE/"senora.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
