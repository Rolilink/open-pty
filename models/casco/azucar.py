"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/azucar.py."""
from collections import Counter
from math import radians, cos, sin, tau
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Pan de Azúcar"
ANGLE = radians(88.017274023)
HEIGHT = 23.5
# sRGB finishes. Share surface properties across colour variations on export.
FINISHES = {
    "Paint": (.75, 0, {"Warning":"efbd3e", "Blue":"17517a", "Pipe":"be3831", "Shell":"deddd5", "Buff":"ddc9a0"}),
    "Concrete": (.92, 0, {"Deck":"b2b1ac", "Pier":"c4c2ba", "Tread":"d6d4cc", "Soffit":"868889"}),
    "Glass": (.27, .12, {"Skylight":"64909c", "Tint":"30485b"}),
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
    scene["origin_lat_lon"] = [9.040977794052496, -79.50839651895568]
    scene["survey"] = "OSM contributors, ODbL 1.0. See azucar.md for sources and estimates."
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


# Roof-aligned coordinates (toward Los Andes, toward east, height).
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


# Station-aligned coordinates, metres. The roof way wraps each portal
# differently. Preserve all 36 PBF corners instead of mirroring an end.
OUTLINE = [
    (-42.666,-13.312), (-37.615,-14.247), (-29.612,-14.574), (-10.843,-14.924),
    (-0.409,-14.995), (7.488,-14.638), (13.997,-13.913), (20.271,-13.91),
    (32.238,-13.924), (36.702,-13.288), (43.072,-11.677), (48.393,-9.14),
    (52.614,-4.553), (54.185,-0.805), (54.47,-0.065), (54.383,4.341),
    (52.766,7.079), (48.222,11.368), (43.008,13.36), (37.409,14.364),
    (31.342,14.534), (20.413,14.462), (13.287,14.419), (6.162,14.405),
    (-34.028,12.775), (-40.241,12.22), (-44.152,11.124), (-48.001,9.486),
    (-51.483,6.595), (-53.778,3.293), (-54.475,-0.075), (-54.382,-2.01),
    (-54.303,-3.203), (-52.708,-6.54), (-50.289,-9.206), (-46.824,-11.747),
]
LEVEL = 6.65
COLUMNS = [(-43,-1.47),(-22,-1.88),(-1,-1.99),(28,-1.59),(44,-1.15)]


def substructure():
    group = collection("01 | Transístmica median")
    shafts = Part(group,"Round median shafts","Pier")
    caps = Part(group,"Rail bearings and crossheads","Deck")
    seats = Part(group,"Mid Platform support beams","Soffit")
    haunch = Part(group,"Mid Flared median capitals","Pier")
    for x,s in COLUMNS:
        shafts.pier(x,s,1.03,9.22)
        caps.box(x-1.02,x+1.02,-11.19,11.18,9.22,10.40)
        for sign in (-1,1):
            seats.box(x-.72,x+.72,*sorted((sign*6.0,sign*11.15)),10.40,11.91)
        if x!=28:
            haunch.solid(*[[local((x+u,v,h)) for u,v in
                           ((-.88,a),(.88,a),(.88,b),(-.88,b))]
                          for a,b,h in ((s-.94,s+.94,7.36),(-8.4,8.36,9.22))])
    for part in (shafts,caps,seats,haunch):
        part.finish()


def platforms():
    group = collection("02 | Two side platforms")
    for side,name,inner,outer,axis in [
            (-1,"West",-3.89,-11.34,-7.52),(1,"East",5.95,11.34,8.72)]:
        # Allow for the outward swing at the north end of w1434636876.
        end = 43.9
        edge = [(end,inner)]
        deck = Part(group,name+" platform and well","Deck")
        # Three closed slabs leave an open stairwell at x=0..14.
        deck.floor([(-44,inner),*edge,(end,axis-side*1.45),
                    (0,axis-side*1.45),(0,outer),(-44,outer)],11.91,13.04)
        deck.box(0,end,*sorted((axis+side*1.45,outer)),11.91,13.04)
        deck.box(14,end,axis-1.45,axis+1.45,11.91,13.04)
        deck.finish()
        tread = Part(group,"Mid "+name+" tactile strip","Warning")
        rim = [(-44,inner),*edge]
        tread.floor([(x,s+side*.14) for x,s in rim]+
                    [(x,s+side*.47) for x,s in reversed(rim)],13.04,13.064)
        tread.finish()
        boxes(group,"Mid "+name+" outer beam","Deck",(-44.02,end+.02,outer-.12,outer+.12,11.64,13.15))
        for prefix,kind,s in [(""," girder",outer-.48*side),("Mid "," underframe",axis-1.84*side)]:
            boxes(group,prefix+name+kind,"Soffit",(-44,end,s-.27,s+.27,10.4,11.91))
        boxes(group,"Mid "+name+" platform fascia","Blue",(-44.05,end+.05,outer-.15,outer+.15,12.41,12.91))
        boxes(group,"Mid "+name+" light screens","Tint",(-44,end,outer-.08,outer+.08,13.15,14.26))
        boxes(group,"Mid "+name+" stair cheek walls","Steel",
              *((0,14,s-.055,s+.055,13.04,14.1) for s in (axis-1.46,axis+1.46)),
              (13.93,14.04,axis-1.46,axis+1.46,13.04,14.1))
        stairs(group,name+" internal",(14,axis),(0,axis),LEVEL,13.04,2.78)
        fins = Part(group,"Near "+name+" solar louvres","Edge")
        for j in range(9):
            y = 14.54+j*.37
            fins.box(-43.9,43.84,outer-.15,outer+.15,y,y+.144)
        for j in range(23):
            x = -43.8+j*3.98
            fins.box(x-.055,x+.055,outer-.10,outer+.10,14.22,17.83)
        fins.finish()
        guards = Part(group,"Near "+name+" end guards","Truss")
        for x in (-43.86,43.76):
            for h in (13.55,14.11):
                guards.beam((x,inner,h),(x,outer,h),.086)
            for j in range(7):
                s = inner+(outer-inner)*j/6
                guards.beam((x,s,13.04),(x,s,14.11),.08)
        guards.finish()


def vault():
    group = collection("03 | Rounded canopy w581765112")
    vault = Part(group,"Rounded station vault","Roof")
    count = len(OUTLINE)
    for k,(along,across,z) in enumerate([
            (.81,.23,23.18),(.934,.735,21.57),(1,1,18.42),
            (1,1,18.14),(.84,.45,22.24)]):
        vault.verts.extend(local((u*along,v*across,z)) for u,v in OUTLINE)
        if k:
            for i in range(count):
                a,b = k*count+i,k*count+(i+1)%count
                vault.faces.append((a-count,b-count,b,a))
    vault.faces.extend([tuple(range(count)),tuple(reversed(range(4*count,5*count)))])
    vault.finish()
    boxes(group,"Central roof light","Skylight",(-39.6,39.6,-1.87,1.87,23.16,HEIGHT))
    boxes(group,"Mid Roof light channels","Steel",
          *((-39.7,39.7,s-.09,s+.09,23.16,HEIGHT) for s in (-1.89,1.89)))
    boxes(group,"Near Roof light clips","Truss",
          *((x-.083,x+.083,s-.08,s+.08,23.17,23.47)
            for x in range(-39,40,3) for s in (-2,2)))
    roll = Part(group,"Mid Rolled eaves","Steel")
    for a,b in zip(OUTLINE,OUTLINE[1:]+OUTLINE[:1]):
        roll.beam((*a,18.18),(*b,18.18),.15,.245)
    roll.finish()
    arches = Part(group,"Mid Steel portal chords","Steel")
    truss = Part(group,"Near Diagonal truss rods","Truss")
    main = Part(group,"Vault uprights","Steel")
    secondary = Part(group,"Mid Secondary posts","Steel")
    # Soffit levels at the post lines under the asymmetric shell.
    spring = [(19.49,18.84),(19.95,19.27),(20.03,19.50),(20.13,19.73),
              (20.14,19.87),(19.90,19.93),(19.73,19.95),(19.73,19.96),(18.87,19.51)]
    for i,x in enumerate(range(-40,41,10)):
        for side in (-1,1):
            s = side*10.95
            top = spring[i][int(side>0)]+.11
            (main if i in (1,7) else secondary).box(x-.23,x+.23,s-.25,s+.25,13.04,top)
            curve = [(x,s,17.44),(x,side*8.6,19.49),(x,side*5.17,21.55),(x,0,21.98)]
            for a,b in zip(curve,curve[1:]):
                arches.beam(a,b,.26,.26)
                u,v = (x,a[1],a[2]-.93),(x,b[1],b[2]-.93)
                truss.beam(u,v,.13)
                for p in (u,v):
                    truss.beam(p,(x,(a[1]+b[1])/2,(a[2]+b[2])/2),.103)
    for part in (arches,truss,main,secondary):
        part.finish()


def bridge():
    group = collection("04 | Under-track concourse")
    # Crossing w1327078377 at the north half of the station. The centre
    # is offset from the roof axis and the west service street stays open.
    boxes(group,"Transfer deck and lift lobbies","Deck",
          (14,31.34,-23.09,23.76,6.05,LEVEL))
    boxes(group,"Concourse roof","Shell",(14,31.34,-23.09,23.76,9.57,9.89))
    boxes(group,"Mid Outer island columns","Pier",
          (15.26,16.11,-21.23,-19.98,0,6.05),
          (28.2,29.07,16.98,18.21,0,6.05),
          (17.37,18.28,16.98,18.21,0,6.05),
          (26.75,27.63,-20.25,-18.71,0,6.05))
    boxes(group,"Mid Flat transverse beams","Soffit",
          *((x-.4,x+.4,-22.55,23.33,5.61,6.05) for x in (15.65,22.73,28.64)))
    ribs = Part(group,"Near Closely spaced underside ribs","Steel")
    for i in range(24):
        x = 14.36+i*.72
        ribs.box(x-.062,x+.062,-22.87,23.55,5.82,6.05)
    ribs.finish()
    pipe = Part(group,"Mid Exposed red utility main","Pipe")
    pipe.solid(*[[local((14.23+.121*cos(t*tau/8),s,5.58+.121*sin(t*tau/8)))
                  for t in range(8)] for s in (-22.85,23.4)])
    pipe.finish()
    boxes(group,"Near Pipe straps","Truss",
          *((14.17,14.29,s-.034,s+.034,5.43,6.05) for s in range(-22,24,3)))
    screens = Part(group,"Mid Glazed concourse edges","Tint")
    sill = Part(group,"Mid Concourse skirting","Shell")
    rails = Part(group,"Near Concourse mullions","Truss")
    for x,sections in [(14.10,[(-23.08,-22.12),(-16.82,-9.05),(-5.99,7.19),(10.25,23.74)]),
                       (31.24,[(-23.08,17.51),(23.23,23.74)])]:
        for lo,hi in sections:
            screens.box(x-.08,x+.08,lo,hi,7.48,9.57)
            sill.box(x-.10,x+.10,lo,hi,LEVEL,7.48)
            n = max(1,round((hi-lo)/2.4))
            for i in range(n+1):
                s = lo+(hi-lo)*i/n
                rails.box(x-.13,x+.13,s-.044,s+.044,7.46,9.59)
    for s in (-22.98,23.65):
        screens.box(14,31.34,s-.08,s+.08,7.48,9.57)
        sill.box(14,31.34,s-.10,s+.10,LEVEL,7.48)
        for i in range(9):
            x = 14.1+i*2.14
            rails.box(x-.056,x+.056,s-.12,s+.12,7.45,9.58)
    for part in (screens,sill,rails):
        part.finish()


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
        for j in range(9):
            pickets.beam(at(j/8,side,.035),at(j/8,side,1.06),.085)
    rail.finish()
    pickets.finish()
    treads.finish()


def approaches():
    group = collection("05 | Opposed entrances and lifts")
    for label,side,start,end,c,axis,width,ex,es in [
            ("West",-1,-7.616,14,-19.398,-19.98,5.89,31.008,-19.374),
            ("East",1,54.124,31.34,20.56,20.86,6.17,14.637,20.186)]:
        stairs(group,label+" street",(start,c),(end,c),0,LEVEL,4.53)
        roof = Part(group,label+" stair shell","Buff")
        slope(roof,(start,axis),(end,axis),3.24,9.89,width,.245)
        roof.finish()
        panels = Part(group,"Mid "+label+" dark side panels","Tint")
        wall = Part(group,"Mid "+label+" lower cheeks","Shell")
        frames = Part(group,"Near "+label+" canopy ribs","Edge")
        posts = Part(group,"Mid "+label+" stair frames","Steel")
        piers = Part(group,"Mid "+label+" stair supports","Pier")
        nosing = Part(group,"Near "+label+" centre handrail","Handrail")
        for s in (c-2.41,c+2.41):
            slope(panels,(start,s),(end,s),2.86,9.51,.13,1.72)
            slope(wall,(start,s),(end,s),1.16,7.81,.24,1.16)
            for i in range(7):
                x = start+(end-start)*i/6
                h = LEVEL*i/6
                posts.box(x-.077,x+.077,s-.136,s+.136,h,h+3.08)
        for i in range(11):
            x = start+(end-start)*i/10
            z = 3.24+LEVEL*i/10
            frames.box(x-.05,x+.05,axis-width/2,axis+width/2,z-.076,z+.052)
            nosing.box(x-.036,x+.036,c-.036,c+.036,z-3.2,z-2.14)
        nosing.beam((start,c,1.09),(end,c,LEVEL+1.09),.085)
        for t in (.37,.79):
            x = start+t*(end-start)
            piers.box(x-.44,x+.44,c-.66,c+.66,0,LEVEL*t-.25)
        for part in (panels,wall,frames,posts,piers,nosing):
            part.finish()
        # Ground doors face the mapped sidewalk. Landing doors look
        # along the elevated lobby, towards the crossing.
        boxes(group,label+" lift core","Shell",(ex-1.21,ex+1.21,es-1.26,es+1.26,0,10.04))
        boxes(group,"Mid "+label+" lift cap","Edge",(ex-1.32,ex+1.32,es-1.37,es+1.37,10.04,10.24))
        face = es-side*1.26
        upper = ex+side*1.21
        boxes(group,"Mid "+label+" lift portals","Shade",
              (ex-.86,ex+.86,face-.04,face+.04,0,2.54),
              (upper-.04,upper+.04,es-.86,es+.86,LEVEL,LEVEL+2.54))
        doors = Part(group,"Near "+label+" stainless doors","Truss")
        for u,v in [(-.72,-.024),(.024,.72)]:
            doors.box(ex+u,ex+v,face-.052,face+.052,.02,2.32)
            doors.box(upper-.052,upper+.052,es+u,es+v,LEVEL+.02,LEVEL+2.32)
        doors.finish()
        boxes(group,"Near "+label+" blue header","Blue",
              (ex-.84,ex+.84,face-.059,face+.059,2.39,2.51),
              (upper-.059,upper+.059,es-.84,es+.84,LEVEL+2.39,LEVEL+2.51))
        boxes(group,"Near "+label+" warning paving","Warning",
              (min(start,end),min(start,end)+.24,c-2.25,c+2.25,
               0 if side<0 else LEVEL,.045 if side<0 else LEVEL+.035))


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
    mat = paint("Pan de Azúcar | "+batch, (1,1,1,1), batch)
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
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. See azucar.md.")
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
    blend = HERE/"azucar.blend"
    glb = HERE/"azucar.glb"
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
    assert original[0] < 15000 and abs(signature(mid)[2][5]-HEIGHT)<.001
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
    assert not (HERE/"azucar.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
