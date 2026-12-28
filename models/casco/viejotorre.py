"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/viejotorre.py."""
from collections import Counter
from math import radians, sin, cos, pi
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Torre de la Catedral de Panamá Viejo"
ANGLE = radians(9.0)
HEIGHT = 30.0
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Concrete": (.95, 0, {"Masonry":"93836e", "Ochre":"a08b6e", "Basalt":"6b6254",
                          "Edge":"b1a28b", "Lintel":"796e60", "Lime":"c1b296"}),
    "Paint": (.81, 0, {"Deck":"836147", "Tread":"a78460"}),
    "Glass": (.24, .16, {"Panel":"425c61"}),
    "Metal": (.54, .45, {"Iron":"46423b", "Rail":"716a59"}),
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
    scene["origin_lat_lon"] = [9.006701071087436, -79.48525558235049]
    scene["survey"] = "OSM contributors, ODbL 1.0. See viejotorre.md for sources and estimates."
    scene["datum"] = "Ground at origin. X east, Y north, Z up. 30 m estimated height. OSM plan, estimated openings and access."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 42
                view.region_3d.view_location = (0, 0, 15)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Tower frame (across site toward east, south, height).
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


# Rectified inside the five PBF vertices. The irregular parapet stays open.
X, S, D = 3.79, 4.16, 1.07
FACES = [(1,0), (0,1), (-1,0), (0,-1)]


def frame(side):
    dx, ds = side
    radius = X if dx else S
    return lambda t,d,h: (dx*(radius+d)-ds*t, ds*(radius+d)+dx*t, h)


def extent(side):
    return S if side[0] else X


def course(part, f, a,b,low,high,inner=-D,outer=0):
    part.floor([f(u,v,0)[:2] for u,v in [(a,inner),(b,inner),(b,outer),(a,outer)]],
               low,high)


def voussoir(part,f,outline,inner,outer):
    part.solid(*[[local(f(t,v,h)) for t,h in outline] for v in (inner,outer)])


def arc(r,h,i,n):
    return (r*cos(pi*i/n),h+r*sin(pi*i/n))


def walls():
    g = collection("01 | Load bearing masonry")
    for a,b in [(-X,-X+D),(X-D,X)]:
        for c,d in [(-S,-S+D),(S-D,S)]:
            label=("North" if c<0 else "South")+("west" if a<0 else "east")
            p = Part(g,label+" pier","Masonry")
            p.box(a,b,c,d,0,29.21)
            p.finish()
    # Every opening is clear through the wall. Split the jambs at the spring.
    # A single continuous face per wall keeps all twelve openings at distance.
    for side,label in zip(FACES,("East","South","West","North")):
        wall=Part(g,label+" pierced wall","Masonry")
        f,w=frame(side),extent(side)-D
        outline=[(-w,0),(-w,29.21),(w,29.21),(w,0)]
        if side[0]:
            outline += [(1.18,0)]+[arc(1.18,3.23,i,5) for i in range(6)]+[(-1.18,0)]
        holes=[[(-r,a),(r,a),(r,b),(-r,b)] for r,a,b in
               [(.69,8.13,11.56),(.92,15.45,19.35)]]
        for centre in CENTRES:
            hole=[(centre-R,22.42),(centre+R,22.42)]
            for i in range(5):
                u,z=arc(R,SPRING,i,4)
                hole.append((centre+u,z))
            holes.append(hole)
        pierced(wall,f,[outline]+holes)
        wall.finish()


CENTRES=(-1.61,0,1.61)
R=.55
SPRING=26+1.33*sin(3*pi/7)-R  # Preserve the original clear apex.


def pierced(part,f,rings):
    from mathutils.geometry import tessellate_polygon
    loops=[[Vector((x,y,0)) for x,y in ring] for ring in rings]
    points=[p for loop in loops for p in loop]
    size=len(points)
    for d in (-D,0):
        part.verts.extend(local(f(p.x,d,p.y)) for p in points)
    for tri in tessellate_polygon(loops):
        part.faces.append(tuple(tri))
        part.faces.append(tuple(i+size for i in reversed(tri)))
    start=0
    for ring in rings:
        for i in range(len(ring)):
            a,b=start+i,start+(i+1)%len(ring)
            part.faces.append((a,b,b+size,a+size))
        start+=len(ring)


def arches():
    g = collection("02 | Open arcades")
    stone = Part(g,"Mid Arch stones","Edge")
    key = Part(g,"Mid Projecting keys","Lime")
    reveals = Part(g,"Mid Reveal returns","Lintel")
    for side in FACES:
        f=frame(side)
        openings=[(t,R,SPRING,4,.165) for t in CENTRES]
        if side[0]:
            openings.append((0,1.18,3.23,5,.38))
        for t,r,h,n,width in openings:
            def bay(u,v,z):
                return f(t+u,v,z)
            for i in range(n):
                central = abs(i+.5-n/2)<1
                rr=r+width*(1.46 if central else .97)
                ring=[arc(radius,h,index,n) for radius,index in [
                      (r,i+.015),(rr,i+.015),(rr,i+.985),(r,i+.985)]]
                voussoir(key if central else stone,bay,ring,-.065,.14 if central else .085)
            for sign in [-1,1]:
                a,b=sorted([sign*(r-.032),sign*(r+width)])
                course(reveals,bay,a,b,22.43 if h>10 else .12,h,-.21,.058)
                course(stone,bay,a-.06,b+.06,h-.16,h+.04,-.29,.115)
    for part in (stone,key,reveals):
        part.finish()


def masonry():
    from random import Random
    rng=Random(669457331)
    g = collection("03 | Weathered courses")
    palette=[Part(g,"Near Rubble "+m,m) for m in ["Basalt","Edge","Ochre","Lintel"]]
    corners=Part(g,"Mid Bonded quoins","Lintel")
    dress=Part(g,"Near Dressing stones","Edge")
    sills=Part(g,"Mid Sills and string courses","Edge")
    for side in FACES:
        f,w = frame(side),extent(side)
        for y in (6.83,14.16,21.24,28.26):
            course(sills,f,-w-.03,w+.03,y,y+.24,-.06,.115)
        for h,r in [(8.13,.69),(15.45,.92),(22.42,2.16)]:
            course(sills,f,-r-.25,r+.25,h-.22,h+.03,-D-.02,.139)
        for y,r in [(11.56,.69),(19.35,.92)]:
            for i in range(3):
                t=(r+.31)*(2*i-3)/3
                course(dress,f,t+.01,t+2*(r+.31)/3-.01,y,y+.38,-.18,.093)
        for sign in (-1,1):
            for i in range(33):
                y=i*.854+.15
                width=.48 if (i+(sign>0))%2 else .83
                a,b=sorted([sign*(w-.018),sign*(w-width)])
                course(corners if i%3==0 else dress,f,a,b,y,y+.77,-.11,rng.uniform(.025,.084))
        # Small independent chipped stones on solid wall areas only.
        for i in range(138):
            y=rng.uniform(.22,28.08)
            x=rng.uniform(-w+.91,w-.91)
            if (abs(x)<1.91 and (y>21.65 or (side[0] and y<4.93))) or (
                    abs(x)<1.31 and (7.47<y<12.13 or 14.92<y<19.97)):
                continue
            width=min(rng.uniform(.14,.48),w-.86-abs(x))
            r=rng.uniform(.10,.235)
            if y>22.12 and y<27.82 and abs(x)<2.38+width:
                rng.choice(palette)
                rng.uniform(.012,.047)
                continue
            outline=[(x-width,y-r*.72),(x-width*.82,y+r),(x+width*.69,y+r*.84),
                     (x+width,y-r*.42),(x+width*.5,y-r)]
            voussoir(rng.choice(palette),f,outline,-.028,rng.uniform(.012,.047))
    for part in palette+[corners,dress,sills]:
        part.finish()


def crown():
    g=collection("04 | Broken parapet")
    edge=Part(g,"Parapet shoulders","Ochre")
    coping=Part(g,"Mid Worn coping","Edge")
    for j,side in enumerate(FACES):
        f,w=frame(side),extent(side)
        a,b=(-w,w) if side[0] else (-w+D,w-D)
        heights=[29.97,29.68,29.42,29.61,29.99]
        # Broad asymmetric facets preserve the roofless skyline in the far mesh.
        top=[(a+(b-a)*i/4,h-.045*j) for i,h in enumerate(heights)]
        if j==0:
            top[0]=(a,HEIGHT)
        voussoir(edge,f,[(a,29.21),(b,29.21)]+top[::-1],-D,0)
        for (u,h),(v,k) in zip(top,top[1:]):
            voussoir(coping,f,[(u+.015,h-.22),(v-.015,k-.22),(v-.015,k),(u+.015,h)],-.2,.048)
    edge.finish()
    coping.finish()


def access():
    g=collection("05 | Lookout interpretation")
    bearers=Part(g,"Mid Interior steel","Iron")
    deck=Part(g,"Mid Observation deck","Deck")
    platform=Part(g,"Lookout platform","Deck")
    steps=Part(g,"Near Timber treads","Tread")
    rails=Part(g,"Near Guardrails","Rail")
    infill=Part(g,"Near Lookout screens","Panel")
    for x in (-2.48,2.48):
        for s in (-2.81,2.81):
            bearers.box(x-.09,x+.09,s-.09,s+.09,0,22.30)
    # Switchback runs inside the shell. Each landing is level with the last tread.
    for i in range(8):
        h=i*2.775
        x=.68 if i%2 else -.68
        sign=(-1)**i
        for j in range(16):
            s=sign*(-2.08+(j+.5)*.26)
            z=h+(j+1)*2.775/16
            steps.box(x-.64,x+.64,s-.135,s+.135,z-.085,z)
        for u in (x-.56,x+.56):
            bearers.beam((u,-sign*2.08,h+.07),(u,sign*2.08,h+2.845),.12,.15)
            rails.beam((u,-sign*2.08,h+1.08),(u,sign*2.08,h+3.855),.056)
            for j in range(5):
                s=sign*(j*1.04-2.08)
                z=h+j*2.775/4
                rails.box(u-.022,u+.022,s-.022,s+.022,z,z+1.09)
        if i<7:
            deck.box(-2.76,2.76,*sorted([sign*2.06,sign*3.12]),h+2.6,h+2.775)
    platform.floor([(-2.76,-3.12),(2.76,-3.12),(2.76,3.12),(-2.76,3.12),
                    (-2.76,1.21),(1.39,1.21),(1.39,-2.06),(-2.76,-2.06)],22.03,22.2)
    platform.box(-2.76,-.015,-2.06,1.21,22.03,22.2)
    platform.finish()
    for side in FACES:
        f=frame(side)
        course(infill,f,-2.2,2.2,22.28,23.31,-D-.11,-D-.07)
        course(rails,f,-2.28,2.28,23.28,23.36,-D-.15,-D)
    for part in (bearers,deck,steps,rails,infill):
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
    mat = paint("Torre de la Catedral de Panamá Viejo | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. Credits and licences in viejotorre.sources.json.")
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
    walls()
    arches()
    masonry()
    crown()
    access()
    bpy.context.view_layer.update()
    blend = HERE/"viejotorre.blend"
    glb = HERE/"viejotorre.glb"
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
    assert not (HERE/"viejotorre.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
