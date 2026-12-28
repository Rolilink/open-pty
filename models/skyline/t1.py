"""Native Tocumen Terminal 1. Run from the standalone repository root.
.venv-blender/bin/python -B models/skyline/t1.py
Plan © OpenStreetMap contributors, ODbL 1.0. See t1.md for credits and estimates.
"""
import sys
from pathlib import Path
from math import cos, sin, radians, pi, hypot, ceil
from collections import Counter
import json
import struct

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t1survey import OUTLINES, BRIDGES, CURB

import bpy
from mathutils import Vector, Matrix

NAME = "Aeropuerto Internacional de Tocumen · Terminal 1"
CENTER = (14610.506, -10848.442)
S, C = sin(radians(29.6)), cos(radians(29.6))
PALETTE = {
    "Limestone": "d9d7cd", "Silver fascia": "b5bfc3", "Ivory trim": "eff0e9",
    "Seamed roof": "bfc7c6", "Pale roof": "d6d9d4", "Roof shadow": "929e9e",
    "Smoke glass": "395561", "Sea glass": "427e8a", "Aqua": "74b7bb",
    "Frames": "747f83", "Undercroft": "434e52", "Concrete": "abaeaa",
    "Apron yellow": "f1bd41", "Pavement": "62686b", "Navy": "234b79",
    "Boarding blue": "277496", "Tyres": "2b3538", "White paint": "f7f3e4",
}
materials = {}
collections = {}


def check_pause():
    if (HERE.parents[1] / ".cache/PAUSE").exists():
        raise SystemExit("Paused by project owner")


def metric(u, v, h):
    """From shared T2 survey axes to local Blender east, north, up."""
    return (0.129*109967 - CENTER[0] + S*u + C*v,
            0.093*110601 + CENTER[1] + C*u - S*v, h)


def mix(a, b, t):
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def move(p, d, length):
    return p[0]+d[0]*length, p[1]+d[1]*length


def axis(a, b):
    dx, dz = b[0]-a[0], b[1]-a[1]
    length = hypot(dx, dz)
    return length, (dx/length, dz/length), (-dz/length, dx/length)


def circle(p, r, n):
    return [(p[0]+r*cos(i*2*pi/n), p[1]+r*sin(i*2*pi/n)) for i in range(n)]


def initialise():
    check_pause()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.render.filepath = "//"
    scene.name = NAME
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene["Attribution"] = "© OpenStreetMap contributors, ODbL 1.0. Visual sources in t1.md"
    scene["Datum"] = "Ground at origin. X east, Y north, Z up. Host pad 10.65 m."
    scene["City X / Z"] = list(CENTER)
    for label, value in PALETTE.items():
        def linear(v):
            v /= 255
            return v/12.92 if v <= 0.04045 else ((v+0.055)/1.055)**2.4
        mat = bpy.data.materials.new(label)
        mat.diffuse_color = (*map(linear, bytes.fromhex(value)), 1)
        mat.roughness = 0.36 if "glass" in label else 0.77
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = mat.diffuse_color
        shader.inputs["Roughness"].default_value = mat.roughness
        materials[label] = mat
    for label in ("01 Departures hall", "02 Tower", "03 Concourse A", "04 Concourse B",
                  "05 North pier", "06 T2 interface", "07 Curbside", "08 Boarding bridges"):
        collection = bpy.data.collections.new(label)
        scene.collection.children.link(collection)
        collections[int(label[:2])] = collection


class Part:
    """One editable Blender object per assembly, with shared local mesh vertices."""
    def __init__(self, group, name):
        self.group = group
        self.name = name
        self.vertices = {}
        self.faces = []
        self.tints = []

    def face(self, color, *corners):
        ids = tuple(self.vertices.setdefault(p, len(self.vertices)) for p in corners)
        assert len(set(ids)) == len(ids), self.name
        self.faces.append(ids)
        self.tints.append(color)

    def wall(self, color, a, b, low, top):
        self.face(color, (*a, low), (*a, top), (*b, top), (*b, low))

    def plate(self, color, path, low, high, lid=None, underside=None):
        # Clockwise in native XY, with a reversed top and an outward wall loop.
        for a, b in zip(path, path[1:]+path[:1]):
            self.wall(color, a, b, low, high)
        self.face(lid or color, *((*p, high) for p in reversed(path)))
        if low > 0:
            self.face(underside or color, *((*p, low) for p in path))

    def box(self, color, u, v, w, d, low, high, lid=None):
        x, z = w/2, d/2
        self.plate(color, [(u-x,v-z),(u+x,v-z),(u+x,v+z),(u-x,v+z)], low, high, lid)

    def strip(self, color, a, b, width, low, high, lid=None):
        _, _, n = axis(a, b)
        r = width/2
        self.plate(color, [move(a,n,-r),move(b,n,-r),move(b,n,r),move(a,n,r)], low, high, lid)

    def post(self, color, p, radius, low, high, sides=8, top=None):
        lower = circle(p, radius, sides)
        upper = circle(p, top or radius, sides)
        for i in range(sides):
            j = (i+1) % sides
            self.face(color, (*lower[i],low), (*upper[i],high), (*upper[j],high), (*lower[j],low))
        self.face(color, *((*q, high) for q in reversed(upper)))
        if low:
            self.face(color, *((*q, low) for q in lower))

    def finish(self, ref=None):
        mesh = bpy.data.meshes.new(self.name)
        points = [Vector(metric(*p)) for p in self.vertices]
        origin = Vector(tuple((min(p[j] for p in points)+max(p[j] for p in points))/2
                              for j in range(3)))
        # Drop paired contact faces of solids stacked within an assembly.
        counts = Counter(frozenset(ids) for ids in self.faces)
        visible = [i for i,f in enumerate(self.faces) if counts[frozenset(f)] == 1]
        mesh.from_pydata([p-origin for p in points], [], [self.faces[i] for i in visible])
        for tint in dict.fromkeys(self.tints):
            mesh.materials.append(materials[tint])
        slots = {mat.name:i for i,mat in enumerate(mesh.materials)}
        for poly, i in zip(mesh.polygons, visible):
            poly.material_index = slots[self.tints[i]]
        assert not mesh.validate(), self.name
        mesh.update()
        ob = bpy.data.objects.new(self.name, mesh)
        collections[self.group].objects.link(ob)
        ob.location = origin
        if ref:
            ob["OSM"] = ref
        return ob


def facade(group, label, way, top, ring=None, base=0, glass="Smoke glass"):
    ring = ring or OUTLINES[way]
    ref = 'r17981614' if way == 255540291 else 'w'+str(way)
    shell = Part(group, label+' | envelope')
    # The link is elevated over w1329439518. Its two ends link to other
    # structures, leaving only the long outside walls exposed below the eaves.
    floors = [(base,"Concrete"), (1.1,"Undercroft"), (5.45,"Limestone"),
              (6.25,glass), (top-1.3,"Silver fascia"), (top-0.32,"Ivory trim")]
    if base:
        floors = [(base,"Concrete"),(6.25,glass),(top-1.3,"Silver fascia"),
                  (top-0.32,"Ivory trim")]
    if way == 255540291:
        floors[4:4] = [(11.05,"Limestone"),(11.95,"Sea glass")]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        for (low,tint),(high,_) in zip(floors, floors[1:]+[(top,None)]):
            shell.wall(tint,a,b,low,high)
    shell.face("Seamed roof", *((*p,top) for p in reversed(ring)))
    if base:
        shell.face("Concrete", *((*p,base) for p in ring))
    shell.finish(ref)
    frame = Part(group, label+' | curtain frames')
    for a,b in zip(ring,ring[1:]+ring[:1]):
        length, _, n = axis(a,b)
        if length < 3:
            continue
        # Flush mullions and intermediate transoms rather than separate panes.
        for j in range(ceil(length/5.8)):
            f = j/ceil(length/5.8)
            left = move(mix(a,b,f),n,-0.075)
            right = move(mix(a,b,min(1,f+0.19/length)),n,-0.075)
            frame.wall("Silver fascia",left,right,6.24,top-1.28)
        for y in ([8.85,14] if top > 16 else [8.35]):
            frame.wall("Frames",move(a,n,-0.05),move(b,n,-0.05),y,y+0.14)
    frame.finish(ref)


def terminal():
    # Keep the connector roof coincident with T2's +12.86 m throat.
    west = OUTLINES[255540287]
    facade(6, "South link", 255540287, 12.86, west[:15]+west[20:])
    facade(6, "T2 seam | road overhang", 255540287, 12.86, west[14:21], 5.35)
    facade(1, "Terminal 1", 255540291, 18.4)
    facade(3, "A | pier", 255540290, 11.65)
    facade(4, "B | pier", 255540289, 11.65)
    facade(5, "Muelle Norte", 309951624, 13.9, glass="Sea glass")
    for group,letter,way,center in [(3,'A',255540286,(796,273)), (4,'B',255540285,(407,275))]:
        facade(group, letter+" | satellite", way, 12.4, glass="Sea glass")
        roof = Part(group, letter+" | radial cap")
        roof.post("Roof shadow",center,18.2,12.38,12.95,24)
        roof.post("Pale roof",center,18.2,12.95,14.05,24,8.5)
        roof.post("Silver fascia",center,8.55,14.05,14.45,24)
        roof.post("Aqua",center,6.1,14.45,14.68,16)
        roof.finish()
    north = Part(5, "Muelle Norte | blue clerestory and gate bays")
    north.box("Boarding blue",984.5,103,249,25.6,13.89,14.58,"Pale roof")
    for i in range(10):
        x = 874+i*24
        north.box("Roof shadow",x,103,0.25,25.3,14.58,14.74)
    for x in (905,967,1026,1089):
        north.box("Limestone",x,89.5,22,2.6,4.35,12.25)
        north.box("Smoke glass",x,88.13,18,0.19,8.15,10.55)
    north.finish()
    roof = Part(1, "T1 | roof monitors and expansion joints")
    # A low set-back roof over the check-in volume.
    roof.box("Roof shadow",585,171,175,62,18.37,18.83,"Pale roof")
    for x in range(506,671,18):
        roof.box("Silver fascia",x,171,0.31,61.8,18.83,19.01)
    for x in (534,582,630):
        roof.box("Frames",x,173,31,7.4,18.83,19.21,"Aqua")
        for dx in range(-12,13,6):
            roof.box("Ivory trim",x+dx,173,0.24,7.45,19.21,19.32)
    roof.finish()


def tower():
    # Position and height inferred from the relative scale of the main facade.
    x, z = 661, 187
    core = Part(2,"Control tower | lift core")
    core.box("Silver fascia",x,z,19,17,18.8,39.1,"Concrete")
    for h in (21.15,25.65,30.15,34.65):
        core.box("Smoke glass",x,z-8.53,17.4,0.22,h,h+2.15)
        core.box("Sea glass",x+9.54,z,0.22,15.4,h,h+2.15)
        core.box("Ivory trim",x,z,19.4,17.4,h-0.3,h)
    core.box("Limestone",x,z,20,18,38.95,39.8)
    core.finish()
    cab = Part(2,"Control tower | flared cab and aerials")
    cab.post("Frames",(x,z),6.25,39.8,40.8,12)
    cab.post("Smoke glass",(x,z),6.25,40.8,44.65,12,7.85)
    cab.post("Ivory trim",(x,z),8,44.65,45.25,12)
    cab.post("Frames",(x,z),4.6,45.25,45.85,12)
    for u,v in circle((x,z),6.9,8):
        cab.post("Frames",(u,v),0.093,45.25,46.85,5)
    cab.post("Frames",(x,z),0.15,45.85,48.2,6)
    cab.finish()


def curb():
    a,b = CURB
    length, d, n = axis(a,b)
    def point(s,t):
        return move(move(a,d,s),n,t)
    def strip(part,mat,start,end,l,r,low,top,lid=None):
        part.plate(mat,[point(start,l),point(end,l),point(end,r),point(start,r)],
                   low,top,lid)
    deck = Part(7,"Departures | w885494031")
    strip(deck,"Concrete",0,length,-5,5,5.54,6.32,"Pavement")
    strip(deck,"Limestone",0,length,5,12.8,5.54,6.47)
    strip(deck,"Concrete",0,length,-5.36,-5,5.54,7.18,"Ivory trim")
    for z in (-4.5,4.55):
        deck.face("Apron yellow",(*point(0,z),6.35),(*point(0,z+0.16),6.35),
                  (*point(length,z+0.16),6.35),(*point(length,z),6.35))
    for i in range(2,171,10):
        deck.face("White paint",(*point(i,-0.09),6.36),(*point(i,0.09),6.36),
                  (*point(i+3.9,0.09),6.36),(*point(i+3.9,-0.09),6.36))
    deck.finish("w885494031")
    canopy = Part(7,"Departures | flat portico")
    strip(canopy,"Silver fascia",0,length,-7.6,12.6,16.05,18.13,"Seamed roof")
    strip(canopy,"Navy",0,length,-7.68,-7.55,17.85,18.21)
    for j in range(14):
        # First outer bent is set back from the w1258814497 merge.
        s = 10+j*(length-11)/13
        strip(canopy,"Silver fascia",s-0.46,s+0.46,-7.57,-6.65,0,16.05)
        strip(canopy,"Limestone",s-0.42,s+0.42,6.1,7.1,0,16.05)
        strip(canopy,"Frames",s-0.29,s+0.29,-7.32,11.9,15.59,16.05)
        strip(canopy,"Concrete",s-0.43,s+0.43,-7.11,7.06,5.05,5.54)
    canopy.finish()
    # The lower pedestrian crossings span two separate service lanes.
    walk = Part(7,"Arrivals | two covered walks")
    for u in (504.2,590.0):
        # Arched translucent-colour cover, supported on the median between
        # the covered ground lanes, never down the centre of either lane.
        xvals = [u+5.35*i/4 for i in range(-4,5)]
        def arch(x):
            return 5.75-1.1*((x-u)/5.35)**2
        for l,r in zip(xvals,xvals[1:]):
            y,z = arch(l),arch(r)
            walk.face("Aqua",(l,94.7,y),(l,112.9,y),(r,112.9,z),(r,94.7,z))
            walk.face("Sea glass",(l,94.7,y-.15),(r,94.7,z-.15),
                      (r,112.9,z-.15),(l,112.9,y-.15))
            for v in (94.7,103.8,112.9):
                walk.face("Ivory trim",(l,v,y-.18),(l,v,y+.05),
                          (r,v,z+.05),(r,v,z-.18))
        for x in (u-4.75,u+4.75):
            walk.post("Frames",(x,103.8),0.19,0,arch(x),6)
            walk.box("Ivory trim",x,103.8,0.14,18.25,arch(x)-.24,arch(x)+.05)
    walk.finish()
    doors = Part(7,"Glazed vestibules | departures and arrivals")
    for u in (503,548,593,636):
        for h in (0,6.47):
            doors.box("Frames",u,132.6,9,1.8,h,h+3.9,"Limestone")
            doors.box("Smoke glass",u,131.66,8.6,0.13,h+0.1,h+3.44)
            for offset in (-2.15,0,2.15):
                doors.box("Silver fascia",u+offset,131.55,0.12,0.14,h+0.1,h+3.44)
            doors.box("Boarding blue",u,131.51,7.8,0.18,h+3.35,h+3.84)
    doors.finish()
    # Editable built-in type. No downloaded fonts or logo graphics.
    text = bpy.data.curves.new("Terminal identification", 'FONT')
    text.body = "TOCUMEN"
    text.align_x = 'CENTER'
    text.align_y = 'CENTER'
    text.size = 3.45
    text.space_character = 1.16
    text.extrude = 0.085
    text.resolution_u = 3
    text.materials.append(materials["Navy"])
    sign = bpy.data.objects.new("Tocumen | canopy lettering",text)
    collections[7].objects.link(sign)
    sign.rotation_euler = Matrix(((-S,0,-C),(-C,0,S),(0,1,0))).to_euler()
    sign.location = metric(*point(length/2,-7.94),17.5)


def boarding_bridges():
    for way, node, path in BRIDGES:
        arm = Part(8,"Gate n%d | w%d" % (node,way))
        for i,(start,end) in enumerate(zip(path,path[1:])):
            length,d,n = axis(start,end)
            a,b = move(start,d,-0.14),move(end,d,0.14)
            arm.strip("Silver fascia",a,b,3.32,4.65,5.19)
            arm.strip("Sea glass",a,b,3.14,5.19,7.22)
            arm.strip("Ivory trim",a,b,3.35,7.22,7.58)
            if length > 6:
                for j in range(1,ceil(length/6)):
                    p = mix(start,end,j/ceil(length/6))
                    for side in [-1,1]:
                        q = move(p,n,1.59*side)
                        arm.box("Frames",*q,0.16,0.16,5.19,7.22)
            if i > 0:
                arm.post("Silver fascia",start,1.92,4.62,7.68,8)
        # Articulated head and a wheeled undercarriage near the outer end.
        arm.post("Undercroft",path[-1],1.77,4.77,7.4,8)
        arm.post("Boarding blue",path[-1],1.8,7.4,7.64,8)
        joint = path[-2]
        arm.post("Concrete",joint,0.43,0.5,4.68,6)
        arm.post("Apron yellow",joint,0.52,0.5,1.32,6)
        arm.box("Tyres",*joint,2.7,0.9,0,0.61)
        if len(path) > 3:
            arm.post("Frames",path[1],0.33,0,4.65,6)
        arm.finish("w%d" % way)


def author():
    initialise()
    terminal()
    tower()
    curb()
    boarding_bridges()
    bpy.context.view_layer.update()


def evaluated_triangles():
    """Read geometry including Blender's editable font and triangulated n-gons."""
    deps = bpy.context.evaluated_depsgraph_get()
    for ob in bpy.context.scene.objects:
        if ob.type not in {'MESH','FONT'}:
            continue
        evaluated = ob.evaluated_get(deps)
        mesh = evaluated.to_mesh()
        try:
            mesh.calc_loop_triangles()
            world = [tuple(evaluated.matrix_world @ v.co) for v in mesh.vertices]
            for tri in mesh.loop_triangles:
                assert tri.area > 1e-8, ob.name
                mat = mesh.materials[tri.material_index] if mesh.materials else None
                yield tuple(world[i] for i in tri.vertices), mat
        finally:
            evaluated.to_mesh_clear()


def signature(triangles):
    # Triangle order and the starting vertex of a face can change in glTF.
    def canonical(face):
        q = [tuple(round(c,3) for c in p) for p in face]
        i = min(range(3),key=q.__getitem__)
        return tuple(q[i:]+q[:i])
    return Counter(canonical(face) for face,_ in triangles)


def export_batch(triangles, path):
    # This transient, flat-shaded export mesh is never written to the .blend.
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    mesh = bpy.data.meshes.new("T1 | baked vertex colours")
    corners = {}
    faces = [tuple(corners.setdefault(p,len(corners)) for p in points)
             for points,_ in triangles]
    mesh.from_pydata(list(corners),[],faces)
    attr = mesh.color_attributes.new(name="T1 palette",type='BYTE_COLOR',domain='CORNER')
    mesh.color_attributes.active_color_index = 0
    for i,(_,mat) in enumerate(triangles):
        for j in range(3):
            attr.data[i*3+j].color = mat.diffuse_color
    tint = bpy.data.materials.new("T1 | satin metal and painted concrete")
    tint.diffuse_color = (1,1,1,1)
    tint.roughness = 0.74
    if not tint.node_tree:
        tint.use_nodes = True
    shader = tint.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (1,1,1,1)
    shader.inputs["Roughness"].default_value = 0.74
    mesh.materials.append(tint)
    mesh.update()
    batch = bpy.data.objects.new(NAME,mesh)
    bpy.context.scene.collection.objects.link(batch)
    batch.select_set(True)
    bpy.context.view_layer.objects.active = batch
    check_pause()
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format='GLB', use_selection=True,
        export_copyright='Plan © OpenStreetMap contributors, ODbL 1.0. See t1.md.',
        export_yup=True, export_texcoords=False, export_normals=True,
        export_vertex_color='ACTIVE', export_all_vertex_colors=False,
        export_image_format='NONE', export_animations=False, export_cameras=False,
        export_lights=False, export_extras=False)
    assert result == {'FINISHED'}
    data = path.read_bytes()
    meta = json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
    assert not meta.get('images') and not meta.get('textures')
    assert meta["materials"][0]["pbrMetallicRoughness"].get("baseColorFactor",[1]*4) == [1]*4
    assert len(meta['meshes']) == 1
    prim, = meta['meshes'][0]['primitives']
    assert 'COLOR_0' in prim['attributes']
    assert meta['accessors'][prim['indices']]['count'] == 3*len(triangles)
    print("GLB position accessor",meta['accessors'][prim['attributes']['POSITION']])


def main():
    print("Authoring with Blender",bpy.app.version_string)
    assert bpy.app.background
    native = HERE / "t1.blend"
    glb = HERE / "t1.glb"
    author()
    check_pause()
    bpy.context.preferences.filepaths.save_version = 0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(native),compress=False,
                                      relative_remap=True) == {'FINISHED'}
    # Scrub dormant file-browser defaults before checking the complete
    # uncompressed scene and reopening it.
    home=bytes(Path.home())+b"\0"
    data=native.read_bytes().replace(home,b"//".ljust(len(home),b"\0"))
    assert data.startswith(b"BLENDER") and b"/Users/" not in data and b"/home/" not in data
    native.write_bytes(data)
    bpy.ops.wm.open_mainfile(filepath=str(native),load_ui=False,use_scripts=False)
    assert bpy.context.scene.unit_settings.system == 'METRIC'
    assert len(bpy.context.scene.collection.children) == 8
    assert len(bpy.data.collections["08 Boarding bridges"].objects) == 34
    assert bpy.data.objects["Tocumen | canopy lettering"].type == 'FONT'
    assert not any(img.filepath for img in bpy.data.images)
    assert not bpy.data.libraries
    assert not any(path.startswith(("/Users/", "/private/")) for path in bpy.utils.blend_paths())
    print("Native objects",len(bpy.context.scene.objects),"materials",len(bpy.data.materials))
    triangles = list(evaluated_triangles())
    native_sig = signature(triangles)
    export_batch(triangles,glb)
    del triangles
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(glb)) == {'FINISHED'}
    mesh, = [ob.data for ob in bpy.context.scene.objects if ob.type == 'MESH']
    assert len(mesh.color_attributes) > 0
    colors = {tuple(round(v,2) for v in q.color[:3]) for q in mesh.color_attributes[0].data}
    assert len(colors) >= 14
    imported = signature(evaluated_triangles())
    assert native_sig == imported, (len(native_sig-imported),len(imported-native_sig))
    print("Native and GLB match at 1 mm:",sum(native_sig.values()),"triangles,",len(colors),"colours")


if __name__ == "__main__":
    main()
