"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/lucre.py."""
from collections import Counter
from math import radians, cos, sin, tau
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Villa Lucre"
ANGLE = radians(31.470650573)
HEIGHT = 23.2
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Paint": (.75, 0, {"Warning":"efbd3e", "Blue":"17517a", "Clay":"b24639", "Lip":"822c28"}),
    "Concrete": (.92, 0, {"Deck":"b2b1ac", "Pier":"c4c2ba", "Tread":"d6d4cc", "Soffit":"868889"}),
    "Glass": (.27, .12, {"Skylight":"4f9fa7", "Tint":"427683"}),
    "Metal": (.45, .36, {"Roof":"d4d8d9", "Edge":"89939a", "Steel":"576571",
                         "Truss":"b2bfc3", "Handrail":"e2e5e3", "Shade":"354653"}),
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
    scene["origin_lat_lon"] = [9.03714035, -79.481395725]
    scene["survey"] = "OSM contributors, ODbL 1.0. See lucre.md for sources and estimates."
    scene["datum"] = "Ground at origin. X east, Y north, Z up. Rail +12 m by convention. Heights estimated."
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 130
                view.region_3d.view_location = (15, 0, 6)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


# Roof-aligned coordinates (toward El Crisol, toward SE, height).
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

    def pier(self, x, s, radius, height):
        self.solid(*[[local((x+radius*cos(t*tau/8), s+radius*sin(t*tau/8), h))
                      for t in range(8)] for h in (0, height)])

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


# (along the line, transverse distance) in the station frame. The two
# surveyed axes are neither parallel nor centred on the roof.
NORTH = [(-185.83,.26), (-3.60,.85), (112.04,-.50)]  # w684868237
SOUTH = [(-185.71,5.14), (-4.02,4.37), (113.47,4.49)]  # w618627370
CAPS = [-43, -21, -4, 21, 46.9]
LEVEL = 6.65


def offset(line, x):
    for (a,b),(c,d) in zip(line,line[1:]):
        if x <= c:
            return b+(x-a)*(d-b)/(c-a)
    raise ValueError(x)


def substructure():
    group = collection("01 | Median and load transfer")
    columns = Part(group, "Paired round columns", "Pier")
    caps = Part(group, "Deck crossheads to rail soffit", "Deck")
    arms = Part(group, "Mid Cantilever brackets", "Soffit")
    collars = Part(group, "Near Pier collars", "Deck")
    for x in CAPS:
        for s in (-3.55, 2.28):
            columns.pier(x, s, .86, 9.33)
            collars.box(x-1,x+1,s-1,s+1,8.88,9.34)
        caps.box(x-1.05,x+1.05,-12.9,13.05,9.33,10.4)
        if x < 45:
            for s, tip in [(-3.55,-12.3),(2.28,12.45)]:
                arms.beam((x,s,6.84),(x,tip,9.62),1.66,.79)
    for part in (columns,caps,arms,collars):
        part.finish()


def platforms():
    group = collection("02 | Platforms and vertical circulation")
    for label,axis,sign,outer,well in [
            ("NW",NORTH,-1,-13.35,-8.45), ("SE",SOUTH,1,13.55,10.05)]:
        deck = Part(group, label+" platform with stairwell", "Deck")
        frame = Part(group, "Mid "+label+" lower beams", "Soffit")
        band = Part(group, "Mid "+label+" edge strip", "Warning")
        screen = Part(group, "Mid "+label+" screen", "Shade")
        trim = Part(group, "Mid "+label+" sill", "Blue")
        fins = Part(group, "Near "+label+" angled fins", "Truss")
        # Three sections follow the changes in alignment. Keep a clear
        # opening over the stairs to the lower pedestrian concourse.
        for a,b in [(-47.3,axis[1][0]), (axis[1][0],29), (29,47.3)]:
            sa,sb = [offset(axis,x)+sign*1.88 for x in (a,b)]
            edge = outer if a<29 else well-sign*1.68
            deck.floor([(a,sa),(b,sb),(b,edge),(a,edge)],11.83,13.04)
            band.floor([(a,sa+.17*sign),(b,sb+.17*sign),
                        (b,sb+.49*sign),(a,sa+.49*sign)],13.04,13.06)
        deck.box(29,47.3,*sorted((well+sign*1.68,outer)),11.83,13.04)
        for s in (outer-sign*.63, well-sign*2.05):
            frame.box(-47,47,s-.34,s+.34,10.4,11.83)
        for x in CAPS[:-1]:
            frame.box(x-.83,x+.83,*sorted((outer,well-sign*2.6)),10.41,11.82)
        trim.box(-47.4,47.4,outer-.12,outer+.12,12.22,12.96)
        screen.box(-47.25,47.25,outer-.07,outer+.07,13.04,14.1)
        for i in range(66):
            x = -47.1+i*1.41
            fins.beam((x,outer,14.1),(x+1.72,outer,17.79),.16,.29)
        for part in (deck,frame,band,screen,trim,fins):
            part.finish()
        stairs(group, label+" platform", (45.1,well),(29,well),LEVEL,13.04,3.21)
        boxes(group, "Mid "+label+" well guarding", "Steel",
              *((29,47.3,s-.07,s+.07,13.04,14.09) for s in (well-1.63,well+1.63)))
        endrails = Part(group,"Near "+label+" platform end rails","Truss")
        for x in (-47.18,47.18):
            inner = offset(axis,x)+sign*2.13
            for h in (13.52,14.12):
                endrails.beam((x,inner,h),(x,outer,h),.085)
            for i in range(8):
                s = inner+(outer-inner)*i/7
                endrails.beam((x,s,13.04),(x,s,14.12),.09)
        endrails.finish()


# End corners and shoulders of w684868252. Interpolate separately along
# each edge to preserve the slight skew as the vault flares in plan.
STATIONS = [
    ((-49.34,-14.41),(-49.30,14.41)), ((-38.84,-16.49),(-38.98,16.01)),
    ((38.17,-17.19),(38.29,16.69)), ((49.37,-14.98),(49.27,14.98))]
PROFILE = [(-1,17.94),(-.76,20.38),(-.49,22.05),(-.35,22.58),
           (0,HEIGHT),(.35,22.58),(.49,22.05),(.76,20.38),(1,17.94)]


def vault():
    group = collection("03 | Flared station roof w684868252")

    def node(section, i, drop=0):
        (x,s),(y,t) = section
        k,z = PROFILE[i]
        return (x+(y-x)*(1+k)/2,s+(t-s)*(1+k)/2,z-drop)

    seam = Part(group,"Near Raised longitudinal seams","Edge")
    for i in range(8):
        sheet = Part(group,"Vault ribbon %02d"%(i+1), "Skylight" if i in (2,5) else "Roof")
        for a,b in zip(STATIONS,STATIONS[1:]):
            sheet.solid(*[[local(node(q,j,d)) for j,d in
                          ((i,0),(i+1,0),(i+1,.25),(i,.25))] for q in (a,b)])
            if i:
                seam.beam(node(a,i,.045),node(b,i,.045),.125,.072)
        sheet.finish()
    seam.finish()
    frames = Part(group,"Mid Portal arches","Steel")
    lattice = Part(group,"Near Open web bowstrings","Truss")
    glazing = Part(group,"Mid Window strip","Tint")
    posts = Part(group,"Vault supports","Steel")
    jambs = Part(group,"Mid Intermediate uprights","Steel")
    for x in [-46,-34,-22,-10,2,14,26,38,46]:
        a,b = next((a,b) for a,b in zip(STATIONS,STATIONS[1:]) if b[0][0]>=x)
        section = [(x,p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0])) for p,q in zip(a,b)]
        for i in range(8):
            frames.beam(node(section,i,.31),node(section,i+1,.31),.28,.25)
            lattice.beam(node(section,i,1.29),node(section,i+1,1.29),.16)
            for j in (i,i+1):
                lattice.beam(node(section,j,1.29),
                             tuple((u+v)/2 for u,v in zip(node(section,i,.31),node(section,i+1,.31))),.11)
        for s,i in [(-12.94,0),(13.14,8)]:
            (posts if x in (-46,-10,26,46) else jambs).box(x-.26,x+.26,s-.27,s+.27,13.04,18.78 if abs(x)>40 else 19.45)
            frames.beam((x,s,16.83),node(section,i,.32),.29)
            frames.beam((x,s,16.42),node(section,1 if i==0 else 7,1.27),.31)
    for s in (-13.36,13.56):
        glazing.box(-47.26,47.26,s-.09,s+.09,17.45,18.18)
    for part in (frames,lattice,glazing,posts,jambs):
        part.finish()


def bridge():
    group = collection("04 | East crossing w1324872922")
    deck = Part(group,"Crossing and stair landings","Deck")
    deck.floor([(49.55,-24.31),(57.46,-24.22),(57.81,35.32),(49.34,35.2),
                (49.34,12.25),(45.1,12.25),(45.1,-10.45),(49.55,-10.45)],6.03,LEVEL)
    deck.finish()
    boxes(group,"Bridge supports","Pier",(52,54,-22.54,-20.78,0,6.03),
          (52,54,-1.85,.05,0,6.03),(52,54,29.76,31.67,0,6.03))
    boxes(group,"Covered crossing","Roof",(49.45,57.63,-24.31,35.24,9.61,9.88))
    boxes(group,"Mid Landing returns","Roof",(45,49.45,-10.63,-6.5,9.61,9.88),
          (45,49.45,8.1,12.35,9.61,9.88))
    boxes(group,"Mid Tapered edge bands","Lip",
          (49.32,49.46,-24.29,35.22,9.43,9.89),(57.62,57.79,-24.29,35.22,9.43,9.89))
    supports = Part(group,"Mid Open gallery frames","Steel")
    panels = Part(group,"Mid Bridge lattice chords","Truss")
    braces = Part(group,"Near Warren web","Steel")
    handrail = Part(group,"Near Gallery balusters","Handrail")
    for x,runs in [(49.87,[(-24,-10.42),(-6.55,8.15),(12.22,27.56)]),
                   (57.09,[(-19.35,34.92)])]:
        for lo,hi in runs:
            cells = round((hi-lo)/3.8)
            step = (hi-lo)/cells
            for z in (6.74,7.72,9.51):
                panels.box(x-.115,x+.115,lo,hi,z-.08,z+.08)
            for j in range(cells+1):
                s = lo+step*j
                supports.box(x-.09,x+.09,s-.09,s+.09,LEVEL,9.61)
                if j==cells:
                    break
                for t in (s,s+step):
                    braces.beam((x,t,6.83),(x,s+step/2,9.48),.10)
                for k in range(1,6):
                    t = s+k*step/6
                    handrail.box(x-.025,x+.025,t-.03,t+.03,6.81,7.65)
    for part in (supports,panels,braces,handrail):
        part.finish()
    boxes(group,"Mid End parapets","Truss",(49.63,57.32,-24.18,-24.01,LEVEL,7.77),
          (49.59,57.55,34.93,35.12,LEVEL,7.77))
    boxes(group,"Mid Abutment heads","Soffit",
          *((50.1,56.61,s-1.23,s+1.23,5.58,6.03) for s in (-21.66,-.9,30.72)))


def slope(part, foot, head, low, high, width, depth):
    part.solid(*[[local((x,s+w,h-d)) for w,d in
                  ((-width/2,0),(width/2,0),(width/2,t),(-width/2,t))]
                 for (x,s),h,t in ((foot,low,min(depth,low)),(head,high,depth))])


def stairs(group, label, foot, head, low, high, width):
    # The base of the first riser terminates exactly on the ground pad.
    # A continuous waist slab survives simplification. Near adds the steps.
    waist = Part(group,label+" flight","Deck")
    slope(waist,foot,head,low or .045,high,width,.34)
    waist.finish()
    treads = Part(group,"Near "+label+" treads","Tread")
    rail = Part(group,"Mid "+label+" open rails","Handrail")
    pickets = Part(group,"Near "+label+" guard posts","Steel")
    count = 38 if low else 40

    def at(t, side, rise=0):
        return (foot[0]+(head[0]-foot[0])*t,foot[1]+(head[1]-foot[1])*t+side,
                low+(high-low)*t+rise)

    # Solid treads rest on the swept slab with a small embedded toe.
    for i in range(count):
        x,s,h = at(i/count,0)
        end,_,top = at((i+1)/count,0)
        treads.box(*sorted((x,end)),s-width/2+.016,s+width/2-.016,max(0,h-.04),top)
    for side in (-width/2+.06,width/2-.06):
        for h in (.5,1.06):
            rail.beam(at(0,side,h),at(1,side,h),.085)
        for j in range(13):
            pickets.beam(at(j/12,side,.035),at(j/12,side,1.06),.085)
    rail.finish()
    pickets.finish()
    treads.finish()


def approaches():
    group = collection("05 | Villa Lucre street entrances")
    # NW steps arrive lengthwise. SE turns at a short pavement apron.
    for label, start, end, centre, side in [
            ("NW w1324872923",82.83,57.46,-22.12,-1),
            ("SE w1324872924",28.36,49.34,31.05,1)]:
        s = centre-1.08*side
        stairs(group,label,(start,s),(end,s),0,LEVEL,2.38)
        ramp = Part(group,"Mid "+label+" inclined lane","Deck")
        r = centre+1.19*side
        slope(ramp,(start,r),(end,r),.045,LEVEL,2.01,.34)
        ramp.finish()
        roof = Part(group,label+" red cover","Clay")
        posts = Part(group,"Mid "+label+" portal frames","Steel")
        trim = Part(group,"Mid "+label+" rolled edges","Lip")
        ribs = Part(group,"Near "+label+" standing seams","Lip")
        rails = Part(group,"Near "+label+" ramp rail","Handrail")
        pier = Part(group,"Mid "+label+" piers","Pier")
        width = 4.93 if side<0 else 7.39
        slope(roof,(start,centre),(end,centre),3.16,9.88,width,.21)

        def point(t,d,z):
            return (start+t*(end-start),centre+side*d,3.16+t*6.72+z)

        for d in (-width/2,width/2):
            trim.beam(point(0,d,-.17),point(1,d,-.17),.14,.31)
        for j in range(7):
            t = j/6
            for d in (-2.3,2.3):
                posts.beam(point(t,d,-3.155-.07*t),point(t,d,-.16),.13)
            posts.beam(point(t,-width/2,-.24),point(t,width/2,-.24),.13)
            rails.beam(point(t,2.1,-3.08),point(t,2.1,-2.11),.08)
        for i in range(1,15):
            t = i/15
            ribs.beam(point(t,-width/2,0),point(t,width/2,0),.055)
        rails.beam(point(0,2.1,-2.11),point(1,2.1,-2.11),.09)
        for t in (.35,.71):
            x = start+(end-start)*t
            pier.pier(x,centre,.57,t*LEVEL-.24)
        for part in (roof,posts,trim,ribs,rails,pier):
            part.finish()
    boxes(group,"SE elbow apron","Tread",(24.21,28.36,27.02,34.9,0,.05))
    boxes(group,"Mid SE porch","Clay",(24.21,28.36,27.23,34.76,2.95,3.16))
    boxes(group,"Mid SE porch columns","Steel",
          *((24.49,24.65,s-.08,s+.08,.05,2.95) for s in (27.5,34.43)))
    boxes(group,"Near SE kerb","Deck",(24.22,24.4,27.2,34.9,.05,.19),
          (24.4,28.34,34.72,34.9,.05,.19))
    boxes(group,"Near NW sidewalk","Tread",(82.83,83.62,-24.13,-19.77,0,.04))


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
    mat = paint("Villa Lucre | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. See lucre.md.")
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
    substructure()
    platforms()
    vault()
    bridge()
    approaches()
    bpy.context.view_layer.update()
    blend = HERE/"lucre.blend"
    glb = HERE/"lucre.glb"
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
    assert far_count < 1000 and abs(far_box[5]-HEIGHT)<.01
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
    assert not (HERE/"lucre.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
