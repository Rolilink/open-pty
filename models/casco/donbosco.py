"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/donbosco.py."""
from collections import Counter
from math import radians
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Don Bosco"
ANGLE = radians(23.9822609)
DECK = 6.65
PLATFORM = 13.0
ROOF = 22.65
PALETTE = {
    "Concrete": "b9b9b1", "Soffit": "8d979c", "Parapet": "e4e5de",
    "Zinc": "c6d0d2", "Fascia": "7d919a", "Truss": "566e79",
    "Skylight": "6bb8bb", "Screen": "497279", "Accent": "22766c",
    "Safety strip": "f5bc37", "Stair": "9fa9ad", "Handrail": "405459",
}
materials = {}


def paint(name, rgba):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.roughness = .82
    mat.use_backface_culling = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = .82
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
    scene["origin_lat_lon"] = [9.0631074, -79.4203761]
    scene["survey"] = "OSM contributors, ODbL 1.0. See donbosco.md for sources and estimates."
    scene["datum"] = "Station centre at grade. X east, Y north, Z up. Rail top +12 m."
    for name, value in PALETTE.items():
        rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
        materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0])
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 130
                view.region_3d.view_location = (-3, -7, 9)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Survey coordinates are (longitudinal eastbound, across towards the avenue,
# height). Preserve an editable local frame on each object in the native file.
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


def frame():
    group = collection("01 | Substructure")
    feet = Part(group, "Paired station piers", "Concrete")
    caps = Part(group, "Rail seats and transverse beams", "Soffit")
    for x in (-48, -26, -4, 18, 40):
        for s in (-7.7, 4.5):
            feet.box(x-.84, x+.84, s-.82, s+.82, 0, 9.3)
        caps.box(x-1.08, x+1.08, -12.9, 13.85, 9.22, 10.4)
    feet.finish()
    caps.finish()
    deck = Part(group, "West transfer landing", "Concrete")
    deck.box(-49.9, -44.95, -13.65, 13.9, DECK-.64, DECK)
    deck.finish()


def platforms():
    group = collection("02 | Side platforms")
    # Both mapped axes move slightly north within the station outline.
    # Set each platform edge 1.84 m from its own track centre.
    for sign, label in ((-1, "North"), (1, "South")):
        def edge(x):
            return .12-.0163*x if sign < 0 else 9.0-.0195*x

        floor = Part(group, label+" platform", "Concrete")
        tile = Part(group, label+" edge tiles", "Safety strip")
        parapet = Part(group, label+" parapet", "Parapet")
        frame = Part(group, label+" open screen", "Truss")
        stair_side, outer = (-6.1, -13.52) if sign < 0 else (11.63, 13.92)
        left, right = -48.5, 42
        # Leave a well at the west end for the stairs from the crossing.
        floor.floor([(left,edge(left)), (right,edge(right)),
                     (right,outer), (-31,outer), (-31,stair_side), (left,stair_side)],
                    10.4, PLATFORM)
        if sign < 0:
            floor.box(left,-31,-13.52,-8.55,10.4,PLATFORM)
        else:
            floor.box(left,-31,13.82,13.92,10.4,PLATFORM)
        tile.floor([(left,edge(left)), (right,edge(right)),
                    (right,edge(right)+sign*.49), (left,edge(left)+sign*.49)],
                   PLATFORM, PLATFORM+.05)
        parapet.box(left,right,outer-.13,outer+.13,PLATFORM,14.08)
        for i in range(8):
            x = left+i*11.25
            frame.box(x-.11,x+.11,outer-.12,outer+.12,14.08,16.26)
            frame.beam((x,outer,14.08),(x+5.625,outer,16.26),.14)
            frame.beam((x+5.625,outer,16.26),(x+11.25,outer,14.08),.14)
        for part in (floor,tile,parapet,frame):
            part.finish()
        # Schematic internal flights. Their location is a design estimate.
        stairs(group,label+" transfer",(-45,stair_side+sign*1.12),(-31,stair_side+sign*1.12),
               DECK,PLATFORM,2.05,False)


def canopy():
    group = collection("03 | Barrel canopy")
    # Longitudinal extrusions through the w684874791 roof envelope.
    panels = Part(group, "Metal vault", "Zinc")
    lights = Part(group, "Longitudinal roof lights", "Skylight")
    fascia = Part(group, "Curved end fascias", "Fascia")
    ribs = Part(group, "Transverse arch ribs", "Truss")
    columns = Part(group, "Canopy columns and stringers", "Concrete")
    trim = Part(group, "Eave bands", "Accent")
    profile = [(-14.71,16.1),(-13,18.35),(-10.4,20.36),(-8.9,21.03),
               (-6.1,21.94),(-3,22.49),(0,ROOF)]
    profile += [(-s,y) for s,y in reversed(profile[:-1])]
    for i, ((s,y),(t,h)) in enumerate(zip(profile,profile[1:])):
        part = lights if i in (2,5,6,9) else panels
        part.solid(*[[local((x,s,y)),local((x,t,h)),local((x,t,h-.24)),
                      local((x,s,y-.24))] for x in (-49.75,49.75)])

    def arch(part,x,width,inset,drop):
        curve = [(s,h-inset) for s,h in profile]
        curve += [(s,h-drop) for s,h in reversed(profile)]
        part.solid(*[[local((u,s,h)) for s,h in curve] for u in (x,x+width)])

    for x in (-47,-24,0,24,41):
        arch(ribs,x-.13,.26,.24,.6)
    for x in (-49.97,49.75):
        arch(fascia,x,.22,0,.5)
        arch(ribs,x,.22,1.03,1.18)
        for i, ((s,y),(t,h)) in enumerate(zip(profile,profile[1:])):
            ribs.beam((x+.11,s,y-(.47 if i%2 else 1.12)),
                      (x+.11,t,h-(1.12 if i%2 else .47)),.14)
    for side in (-1,1):
        s = side*14.5
        trim.box(-49.75,49.75,s-.18,s+.18,15.65,16.16)
        s = -11.3 if side<0 else 13.73
        columns.box(-48.5,42,s-.29,s+.29,16.14,16.56)
        for x in (-47,-24,0,24,41):
            columns.box(x-.31,x+.31,s-.29,s+.29,13,19.24 if side<0 else 16.78)
    for part in (panels,lights,fascia,ribs,columns,trim):
        part.finish()


def stairs(group, name, foot, head, y0, y1, width, covered):
    # The steps share an extruded sawtooth profile instead of overlapping
    # boxes. Step counts and tread depths are illustrative.
    def at(t, s, y):
        return (foot[0]+(head[0]-foot[0])*t, foot[1]+(head[1]-foot[1])*t+s, y)

    flight = Part(group, name+" | treads", "Stair")
    rails = Part(group, name+" | guardrails", "Handrail")
    count = 36
    # Use a strip on each side instead of tessellating all the collinear
    # corners of a long staircase in a single polygon.
    def pair(t, y):
        idx = len(flight.verts)
        flight.verts.extend(local(at(t,s,y)) for s in (-width/2,width/2))
        return idx

    def span(a,b):
        flight.faces.append((a,b,b+1,a+1))

    lower = pair(0,y0 if covered else y0-.32)
    tread = lower if covered else pair(0,y0)
    if lower != tread:
        span(lower,tread)
    for i in range(count):
        t = (i+1)/count
        y = y0+(y1-y0)*t
        rise = pair(i/count,y)
        end = pair(t,y)
        base = pair(t,max(0,y-.32))
        span(tread,rise)
        span(rise,end)
        span(base,lower)
        for j in (0,1):
            flight.faces.append((tread+j,rise+j,end+j))
            if lower != tread:
                flight.faces.append((lower+j,tread+j,end+j))
            flight.faces.append((lower+j,end+j,base+j))
        lower,tread = base,end
    span(tread,lower)
    for side in (-1,1):
        s = side*(width/2-.09)
        rails.beam(at(0,s,y0+1.07),at(1,s,y1+1.07),.115)
        for i in range(5):
            y = y0+(y1-y0)*i/4
            rails.beam(at(i/4,s,y),at(i/4,s,y+1.1),.105)
    flight.finish()
    rails.finish()
    if covered:
        roof = Part(group, name+" | sloped roof", "Zinc")
        posts = Part(group, name+" | side frames", "Truss")
        roof.beam(at(0,0,3.08),at(1,0,y1+3.08),width+.8,.26)
        for side in (-1,1):
            s = side*(width/2-.11)
            posts.beam(at(0,s,.23),at(1,s,y1+.23),.22,.42)
            for i in range(6):
                y = y1*i/5
                posts.beam(at(i/5,s,y),at(i/5,s,y+3.04),.18)
        for t in (.34,.68):
            x,s,h = at(t,0,y1*t-.18)
            posts.box(x-.48,x+.48,s-.6,s+.6,0,h)
        posts.finish()
        roof.finish()


def access():
    group = collection("04 | Covered crossing")
    # Upper and lower surfaces follow the mapped bridge polygon. The
    # station adjoins the east edge. The roof remains under the rail slabs.
    # Recess the west edge locally around the automatic approach pier
    # centred at (-58.22, 5.55), just outside the 58 m exclusion.
    plan = [(-57.87,41.02),(-57.68,11.8),(-57.02,11.15),
            (-57.02,-2.8),(-57.56,-3.4),(-57.45,-18.32),(-49.97,-18.29),
            (-49.83,-14.71),(-49.68,14.71),(-49.25,41.01)]
    deck = Part(group, "Footbridge deck", "Concrete")
    deck.floor(plan,DECK-.61,DECK)
    deck.finish()
    cover = Part(group, "Footbridge metal cover", "Zinc")
    cover.floor(plan,DECK+2.94,DECK+3.22)
    cover.finish()
    frames = Part(group, "Crossing diagonals", "Truss")
    rails = Part(group, "Crossing parapets", "Screen")
    for x0,x1 in ((-57.28,-57.69),(-50.15,-49.48)):
        def edge(i):
            if x0 < -55 and 3 <= i <= 6:
                return -56.84
            return x0+(x1-x0)*i/12

        for i in range(13):
            s, x = -18.17+4.92*i, edge(i)
            if x0>-55 and -14 < s < 14:
                continue
            frames.box(x-.1,x+.1,s-.1,s+.1,DECK,DECK+2.96)
            if i==12 or (x0>-55 and s<0):
                continue
            dx = edge(i+1)-x
            frames.beam((x,s,DECK+(.9 if i%2 else 2.92)),
                        (x+dx,s+4.92,DECK+(2.92 if i%2 else .9)),.15)
            rails.beam((x,s,DECK+.5),(x+dx,s+4.92,DECK+.5),.17,1)
    frames.finish()
    rails.finish()
    piers = Part(group, "Bridge verge and median piers", "Concrete")
    for s in (-13.8,4.95,22.12,38.45):
        piers.box(-54.46,-52.96,s-.62,s+.62,0,DECK-.6)
    piers.finish()

    group = collection("05 | Street entrances")
    for label,foot,head,end,low,high in (
            ("North",(-16.93,-21.81),(-49.96,-22.24),-59.12,-25.86,-18.32),
            ("South",(-77.53,45.32),(-57.87,45.78),-49.67,41.01,48.78)):
        x0,x1 = sorted((head[0],end))
        landing = Part(group, label+" landing", "Concrete")
        landing.box(x0,x1,low,high,DECK-.61,DECK)
        landing.box(x0,x1,low,high,DECK+2.94,DECK+3.22)
        landing.box(x0+.55,x0+1.49,low+1.45,low+2.48,0,DECK-.6)
        landing.box(x1-1.49,x1-.55,high-2.48,high-1.45,0,DECK-.6)
        landing.finish()
        screens = Part(group, label+" landing rails", "Screen")
        for x in (x0+.14,x1-.14):
            for s in (low+.14,high-.14):
                screens.box(x-.12,x+.12,s-.12,s+.12,DECK,DECK+2.94)
        rear = low+.1 if label=="North" else high-.1
        screens.box(x0,x1,rear-.1,rear+.1,DECK,DECK+1.1)
        screens.box(end-.1,end+.1,low,high,DECK,DECK+1.1)
        screens.finish()
        stairs(group,label+" entry",foot,head,0,DECK,5.88,True)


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


def export(objects, path):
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
    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    color = mesh.color_attributes.new(name="Finish",type="BYTE_COLOR",domain="POINT")
    for item, rgba in zip(color.data,colors):
        item.color = rgba
    mat = paint("Don Bosco | painted surfaces", (1,1,1,1))
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(NAME,mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    check_active()
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_yup=True, export_normals=True, export_texcoords=False,
        export_vertex_color="ACTIVE", export_animations=False, export_extras=False,
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. See donbosco.md.")
    assert result == {"FINISHED"}


def main():
    check_active()
    print("Blender", bpy.app.version_string, "background", bpy.app.background)
    setup()
    frame()
    platforms()
    canopy()
    access()
    bpy.context.view_layer.update()
    blend = HERE/"donbosco.blend"
    glb = HERE/"donbosco.glb"
    check_active()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=False)
    # Factory workspaces can serialize the home folder in a dormant file
    # browser. Clear only that exact, NUL-terminated default directory in
    # the uncompressed file, preserving the length of its fixed-size field.
    data = blend.read_bytes()
    home = bytes(Path.home()) + b"\0"
    if home in data:
        blend.write_bytes(data.replace(home, b"//".ljust(len(home), b"\0")))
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
    original = signature(objects)
    expected = triangles(objects)
    palette = [tuple(m.diffuse_color) for m in bpy.data.materials]
    print("Native objects", len(objects), "materials", len(bpy.data.materials), original)
    assert abs(original[2][2]) < .0001 and abs(original[2][5]-ROOF)<.001
    export(objects,glb)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    baked = [o for o in bpy.context.scene.objects if o.type=="MESH"]
    assert len(baked)==1 and len(baked[0].data.color_attributes)==1
    final = signature(baked)
    print("GLB reimport",final)
    assert original[0]==final[0]
    assert expected==triangles(baked)
    swatches = {tuple(item.color) for item in baked[0].data.color_attributes[0].data}
    assert len(swatches)==len(palette)
    for color in palette:
        assert any(max(abs(a-b) for a,b in zip(color,s))<.005 for s in swatches)
    assert abs(original[1]-final[1]) < .01
    assert max(abs(a-b) for a,b in zip(original[2],final[2])) < .0001
    assert not (HERE/"donbosco.blend1").exists()
    for file in (blend,glb):
        assert b"/Users/" not in file.read_bytes(), "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
