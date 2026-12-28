"""The Point, Punta Paitilla. Blender Foundation bpy 5.3.1.
.venv-blender/bin/python -B models/skyline/point.py
Plan © OpenStreetMap contributors, ODbL 1.0. See point.md.
"""
from collections import Counter
from math import sin, cos, dist, radians
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "point.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "The Point"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See point.sources.json"
LAT, LON = 8.971139230206, -79.517835714351
ANGLE = radians(43)
HEIGHT, ROOF, DECK = 266., 246.3, 24.
# w336197255 v3 projected about (238,-126), rotated into the local frame,
# inset 0.45 m and reversed for outward normals. No mapped shaft part.
BASE = [(13.45,12.01),(33.11,17.29),(32.32,41.32),(5.31,37.08),
        (-18.90,8.39),(-20.40,-1.70),(-33.64,-21.80),(-34.30,-32.99),
        (-24.31,-32.77),(11.55,-34.61),(11.48,-3.79),(12.92,4.67)]
GROUPS = {"Paint": (.59, 0), "Glass": (.23,.14), "Metal": (.34,.55), "Concrete": (.83,0)}
PALETTE = {
    "Pearl": ("Paint","f4f2ec"), "Ice": ("Paint","dce6ef"),
    "Shadow": ("Concrete","858e9c"), "Slab": ("Concrete","c1c5c4"),
    "Ivory": ("Concrete","e2ded4"), "Stone": ("Concrete","aba599"),
    "Deep": ("Glass","233953"), "Sky": ("Glass","507492"),
    "Dusk": ("Glass","344e72"), "Smoke": ("Glass","47627b"),
    "Blue rail": ("Glass","7596ae"), "Lobby": ("Glass","25394b"),
    "Nickel": ("Metal","bdccd5"), "Aluminium": ("Metal","dae0e3"),
    "Screen": ("Metal","838e98"), "Grille": ("Metal","52606b")}
MATS = {}
COLS = {}


def active():
    if (ROOT.parents[1]/".cache/PAUSE").exists():
        raise SystemExit("Project pause")


def linear(channel):
    v = channel/255
    return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4


def material(label, group, rgb):
    mat = bpy.data.materials.new(label)
    mat.diffuse_color = (*rgb, 1)
    mat.roughness, mat.metallic = GROUPS[group]
    shader = mat.node_tree.nodes["Principled BSDF"].inputs
    for socket, value in (("Base Color",mat.diffuse_color), ("Metallic",mat.metallic),
                          ("Roughness",mat.roughness)):
        shader[socket].default_value = value
    return mat


def setup():
    active()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.name = TITLE
    scene.unit_settings.system = 'METRIC'
    scene.render.filepath = "//"
    scene["Credit"] = CREDIT
    scene["Survey"] = "OSM w336197255 v3 | 67 levels 266 m | massing estimated"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "Ground centre | X east | Y north | Z up"
    for i,name in enumerate(("Paitilla base","Podium screens","Apartments","Curved loggias",
                             "Window grid","Rooftop lantern","Arrival"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (0,0,133)
                area.spaces.active.region_3d.view_distance = 330
                area.spaces.active.shading.color_type = 'MATERIAL'


class Part:
    """Editable mesh assembly. Slender applied trims use outward-facing quads."""
    def __init__(self, collection, label):
        self.name = label
        self.collection = COLS[collection]
        self.points, self.faces, self.index, self.slots = {}, [], [], {}

    def face(self, color, *points):
        self.faces.append(tuple(self.points.setdefault(p,len(self.points)) for p in points))
        self.index.append(self.slots.setdefault(color,len(self.slots)))

    def prism(self, color, ring, bottom, top, cap=None):
        assert bottom < top
        base = [(x,y,bottom) for x,y in ring]
        roof = [(x,y,top) for x,y in ring]
        self.face(color,*reversed(base))
        self.face(cap or color,*roof)
        for i in range(len(ring)):
            self.face(color,base[i-1],base[i],roof[i],roof[i-1])

    def box(self, color, x1,x2,y1,y2,z1,z2,cap=None):
        assert x1<x2 and y1<y2
        self.prism(color,[(x1,y1),(x2,y1),(x2,y2),(x1,y2)],z1,z2,cap)

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        verts = [(x*cos(ANGLE)-y*sin(ANGLE),
                  x*sin(ANGLE)+y*cos(ANGLE), z)
                 for x,y,z in self.points]
        mesh.from_pydata(verts,[],self.faces)
        for color in self.slots:
            mesh.materials.append(MATS[color])
        mesh.polygons.foreach_set("material_index",self.index)
        mesh.update()
        assert not mesh.validate(), self.name
        obj = bpy.data.objects.new(self.name,mesh)
        self.collection.objects.link(obj)


def mix(a,b,f):
    return tuple(x+(y-x)*f for x,y in zip(a,b))


def wall(part,finish,p,q,bottom,top):
    part.face(finish,(*p,bottom),(*q,bottom),(*q,top),(*p,top))


def outward(p,q,d):
    dx,dy=q[0]-p[0],q[1]-p[1]
    length=dist(p,q)
    return [(x+d*dy/length,y-d*dx/length) for x,y in (p,q)]


def edges(ring):
    return enumerate(zip(ring,ring[1:]+ring[:1]))


# Narrow stepped glazing on the north, arc of projecting galleries around
# the SW point. All dimensions above the podium are design estimates.
FRONT=[(-18,0),(-18,-9),(-20.6,-9.8),(-20.6,-21),(-20,-23.7),
       (-18,-25.9),(-14.8,-27.2),(-10,-27.6),(2.7,-27.6),(6.8,-26.3),(8,-23)]
BACK=[(8,-14),(10,-14),(10,-2),(6,-2),(6,4),(-5,4),(-5,2),(-13,2),(-13,0)]
RIM=[(-18.7,0),(-18.7,-8.5),(-22.8,-9.6),(-23.2,-21),(-22.1,-24.9),
     (-19.1,-28.2),(-15.3,-29.83),(-10,-30.4),(3.4,-30.4),(8.2,-28.5),(9.65,-23)]


def strip(p,name,a,b,dist1,z,t):
    wall(p,name,*outward(a,b,dist1),z,t)


def facade():
    shell=Part(3,"Faceted apartment stack")
    frame=Part(4,"White bay piers")
    for _,(p,q) in edges(FRONT+BACK):
        wall(shell,"Dusk",p,q,DECK,ROOF)
    for x,y,r in [(-21,-18,.62),(-20.9,-12,.46),(-6,-28.5,.46),(8.14,-20,.48)]:
        frame.box("Pearl",x-r,x+r,y-.48,y+.48,DECK,ROOF+.4)
    frame.box("Ice",8.3,10.27,-12,-8,DECK,ROOF+.6)
    shell.finish()
    frame.finish()
    panes=Part(5,"Mid Contrasting vertical bays")
    bars=Part(5,"Near Full height mullions")
    grid=Part(5,"Mid Trabeated end frames")
    for i,(a,b) in edges(FRONT+BACK):
        n=max(1,round(dist(a,b)/1.53))
        for j in range(n):
            p,q=mix(a,b,j/n),mix(a,b,(j+1)/n)
            shade=("Sky","Smoke","Dusk","Deep","Smoke","Dusk")[(j+2*i)%6]
            if shade!="Dusk":
                strip(panes,shade,p,q,.028,DECK,ROOF)
            strip(bars,"Nickel",p,mix(p,q,.076),.052,DECK,ROOF)
            if j%4==0 and (i>9 or i==0):
                strip(grid,"Ice",p,mix(p,q,.22),.08,DECK,ROOF)
    for part in (panes,bars,grid):
        part.finish()
    for first in (0,20,40):
        ledge=Part(4,f"Mid Curved balcony bands {first+8}")
        guard=Part(4,f"Near Cobalt wind screens {first+8}")
        floors=Part(5,f"Mid Window spandrels {first+8}")
        for k in range(first,min(first+20,57)):
            z=DECK+k*3.9
            for j,(a,b) in enumerate(zip(RIM,RIM[1:])):
                p,q=FRONT[j:j+2]
                if k:
                    ledge.face("Shadow",(*a,z),(*p,z),(*q,z),(*b,z))
                wall(ledge,"Pearl",a,b,z,z+.49)
                ledge.face("Slab",(*a,z+.49),(*b,z+.49),(*q,z+.49),(*p,z+.49))
                strip(guard,"Blue rail",a,b,-.067,z+.49,z+1.22)
                strip(guard,"Aluminium",a,b,-.052,z+1.22,z+1.31)
            for a,b in ((FRONT[0],RIM[0]),(RIM[-1],FRONT[-1])):
                wall(ledge,"Pearl",a,b,z,z+.49)
                strip(guard,"Nickel",a,b,-.04,z+.49,z+1.31)
            path=FRONT[-1:]+BACK+FRONT[:1]
            for p,q in zip(path,path[1:]):
                strip(floors,"Ice",p,q,.112,z,z+.43)
        for part in (ledge,guard,floors):
            part.finish()


def lantern():
    cap=Part(6,"Setback penthouses and rooftop lantern")
    structure=Part(6,"Mid Open pergola and end frames")
    fine=Part(6,"Near Clerestory and crown louvres")
    cap.prism("Pearl",RIM+BACK,ROOF,ROOF+.74,"Slab")
    # Offset volumes below the floating upper cornice.
    cap.box("Sky",-17,6,-25,-8,ROOF+.74,259.5)
    cap.box("Deep",-13,4,-8,1.5,ROOF+.74,253.8)
    cap.box("Grille",-10,0,-6,.5,253.8,256.8)
    cap.box("Dusk",-14.5,5,-23.7,-10,259.5,263.1)
    cap.box("Pearl",-18.6,7,-26.4,-7.1,259.5,260.02,"Stone")
    cap.box("Ice",-15.87,5.72,-24.55,-9,263.1,263.48,"Screen")
    cap.box("Pearl",-16,6,-24.7,-8.85,265.1,HEIGHT,"Ivory")
    cap.box("Screen",-12,1,-20,-12,263.48,265.1)
    for z in (251.1,255.35):
        structure.prism("Pearl",RIM[2:]+[(7,-8),(-17,-8)],z,z+.53,"Slab")
    for x1,x2,y1,y2,z0,z1 in ((-17,6,-25,-8,247.04,259.5),(-14.5,5,-23.7,-10,260.02,263.1),
                              (-15.6,5.6,-24.42,-9.1,263.48,265.1)):
        for x in (x1,x2):
            for j in range(6):
                y=y1+(y2-y1)*j/5
                structure.box("Aluminium",x-.1,x+.1,y-.13,y+.13,z0,z1)
        for y in (y1,y2):
            for j in range(1,8):
                x=x1+(x2-x1)*j/8
                structure.box("Ice",x-.1,x+.1,y-.1,y+.1,z0,z1)
    # Pale jambs continue through the recessed upper galleries.
    for x,y in ((-19.7,-16),(-15,-26.5),(-6,-27.8),(5,-26.5)):
        structure.box("Pearl",x-.27,x+.27,y-.28,y+.28,247.04,255.35)
    for z in (251.1,255.35):
        for a,b in zip(RIM[2:],RIM[3:]):
            strip(fine,"Blue rail",a,b,-.13,z+.53,z+1.42)
            strip(fine,"Aluminium",a,b,-.1,z+1.42,z+1.53)
    for x in (-17.18,6.1):
        for j in range(1,12):
            y=-25+1.39*j
            fine.box("Nickel",x-.055,x+.055,y-.047,y+.047,247.04,259.5)
    for j in range(17):
        x=-12.9+.982*j
        fine.box("Ice",x-.05,x+.05,1.51,1.6,247.04,253.8)
    for i in range(3):
        z=253.98+.95*i
        fine.box("Aluminium",-10.07,.06,-6.06,.55,z,z+.085)
    for k in range(17):
        x=-10+.59*k
        fine.box("Nickel",x,x+.19,.51,.73,253.8,256.8)
    for x in (-13.1,4):
        for j in range(6):
            y=-7.76+j*1.74
            fine.box("Ice",x-.08,x+.08,y-.08,y+.08,247.04,253.8)
    for part in (cap,structure,fine):
        part.finish()


def podium():
    plinth=Part(1,"Twelve sided waterfront podium")
    plinth.face("Stone",*((x,y,0.) for x,y in reversed(BASE)))
    plinth.face("Slab",*((x,y,DECK) for x,y in BASE))
    for _,(p,q) in edges(BASE):
        wall(plinth,"Stone",p,q,0,.47)
        wall(plinth,"Lobby",p,q,.47,5.1)
        wall(plinth,"Ivory",p,q,5.1,DECK)
    bands=Part(2,"Mid Garage windows and pale string courses")
    fins=Part(2,"Near Garage fins and recessed joints")
    entry=Part(7,"Near Landward entrance glazing and piers")
    for i,(a,b) in edges(BASE):
        bays=max(2,round(dist(a,b)/2.65))
        for n in range(6):
            h=5.1+n*3.15
            strip(bands,"Pearl",a,b,.068,h,h+.54)
            if i in (0,2,3,5,8,10):
                strip(bands,"Smoke",a,b,.06,h+.57,h+2.97)
                for j in range(bays):
                    p=mix(a,b,j/bays)
                    strip(fins,"Ice",p,mix(a,b,(j+.12)/bays),.095,h+.57,h+2.97)
            else:
                strip(fins,"Slab",mix(a,b,.21),mix(a,b,.81),.08,h+.8,h+1.06)
        strip(bands,"Pearl",a,b,.08,DECK-.53,DECK+.11)
        strip(fins,"Blue rail",a,b,-.14,DECK+.11,DECK+.92)
        strip(fins,"Nickel",a,b,-.13,DECK+.92,DECK+1.01)
        for j in range(bays):
            p=mix(a,b,j/bays)
            strip(entry,"Ivory",p,mix(a,b,(j+.17)/bays),.085,.47,5.1)
            strip(entry,"Nickel",mix(a,b,(j+.6)/bays),mix(a,b,(j+.65)/bays),.07,.47,5.1)
        if i in (2,3):
            strip(entry,"Ice",a,b,.16,4.1,4.46)
            strip(entry,"Nickel",a,b,.09,3.41,3.52)
    for part in (plinth,bands,fins,entry):
        part.finish()


def scan(data):
    for marker in (b"/Users/",b"/home/",b"/private/",bytes(Path.home()),Path.home().name.encode()):
        assert marker not in data, "Unexpected local metadata"


def save_reopen():
    active()
    assert bpy.ops.wm.save_as_mainfile(filepath=str(BLEND),compress=False) == {"FINISHED"}
    # Clear the dormant factory file browser field including its entire tail.
    data=BLEND.read_bytes()
    assert data.startswith(b"BLENDER")
    home=bytes(Path.home())+b"\0"
    clean=data.replace(home,b"//".ljust(len(home),b"\0"))
    scan(clean)
    if clean!=data:
        BLEND.write_bytes(clean)
    assert not BLEND.with_suffix(".blend1").exists()
    bpy.ops.wm.open_mainfile(filepath=str(BLEND),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    assert scene.unit_settings.system=="METRIC" and scene.unit_settings.scale_length==1
    assert len(bpy.data.collections)==7 and not bpy.data.texts and not bpy.data.libraries
    assert not any(im.filepath or im.packed_file for im in bpy.data.images)
    for mat in bpy.data.materials:
        inputs=mat.node_tree.nodes["Principled BSDF"].inputs
        assert tuple(inputs["Base Color"].default_value)==tuple(mat.diffuse_color)
        assert mat.roughness==inputs["Roughness"].default_value
        assert mat.metallic==inputs["Metallic"].default_value
    print("Reopened",len(scene.objects),"parts,",len(bpy.data.materials),"materials")


def geometry(imported=False):
    bpy.context.view_layer.update()
    for obj in bpy.context.scene.objects:
        assert obj.type=="MESH" and not obj.modifiers
        m=obj.data
        level=2 if obj.name.startswith("Near ") else int(obj.name.startswith("Mid "))
        pos=[tuple(obj.matrix_world @ v.co) for v in m.vertices]
        m.calc_loop_triangles()
        if imported:
            color=m.color_attributes[0]
        for t in m.loop_triangles:
            assert t.area>1e-7,obj.name
            pts=tuple(pos[i] for i in t.vertices)
            mat=m.materials[t.material_index]
            if imported:
                group=mat.name
                indices=t.loops if color.domain=="CORNER" else t.vertices
                colors=[tuple(color.data[i].color) for i in indices]
                assert len(set(colors))==1, "Unexpected gradient"
                rgba=colors[0]
            else:
                group=PALETTE[mat.name][0]
                rgba=tuple(mat.diffuse_color)
            yield pts,group,rgba,level


def compare_key(record):
    pts,group,color,_=record
    q=[tuple(round(v*1000) for v in p) for p in pts]
    i=min(range(3),key=q.__getitem__)
    # Compare the cyclic order as well as location, finish and sRGB bytes.
    def srgb(v):
        return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
    return tuple(q[i:]+q[:i]),group,tuple(map(srgb,color))


def roof_cells(faces):
    """Sample the union of upward crown faces on a 0.5 m grid."""
    cells=set()
    for a,b,c in faces:
        if min(a[2],b[2],c[2])<ROOF-.02:
            continue
        dx,dy=b[0]-a[0],b[1]-a[1]
        ex,ey=c[0]-a[0],c[1]-a[1]
        det=dx*ey-ex*dy
        if det<1e-6:
            continue
        xs,ys,_=zip(a,b,c)
        for i in range(int(min(xs)*2)-1,int(max(xs)*2)+2):
            x=i*.5+.25-a[0]
            for j in range(int(min(ys)*2)-1,int(max(ys)*2)+2):
                y=j*.5+.25-a[1]
                s,t=x*ey-y*ex,y*dx-x*dy
                if s>=0 and t>=0 and s+t<=det:
                    cells.add((i,j))
    return cells


def levels(triangles):
    full=roof_cells([t[0] for t in triangles])
    assert len(full)>600
    for tier,name in enumerate(("far","mid","near")):
        faces=[pts for pts,_,_,lod in triangles if lod<=tier]
        heights=[p[2] for pts in faces for p in pts]
        ratio=len(roof_cells(faces) & full)/len(full)
        print(name,len(faces),"triangles, height",max(heights),"roof",round(100*ratio,2),"%")
        assert ratio>=.65
        assert min(heights)==0 and abs(max(heights)-HEIGHT)<.001
        if tier==0:
            assert len(faces)<750

        assert len(faces)<15000


def export(triangles):
    active()
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    mesh=bpy.data.meshes.new("The Point | grouped finishes")
    coords={}
    faces=[tuple(coords.setdefault(p,len(coords)) for p in pts) for pts,*_ in triangles]
    mesh.from_pydata(list(coords),[],faces)
    for group in GROUPS:
        mesh.materials.append(material(group,group,(1,1,1)))
    attr=mesh.color_attributes.new(name="Finish",type="BYTE_COLOR",domain="CORNER")
    mesh.color_attributes.active_color_index=0
    for i,(_,group,rgba,_) in enumerate(triangles):
        mesh.polygons[i].material_index=list(GROUPS).index(group)
        for j in range(3):
            attr.data[3*i+j].color=rgba
    mesh.update()
    assert not mesh.validate(), "Check duplicate faces in export"
    obj=bpy.data.objects.new(TITLE,mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    assert bpy.ops.export_scene.gltf(
        filepath=str(GLB),export_format="GLB",use_selection=True,export_yup=True,
        export_vertex_color="ACTIVE",export_all_vertex_colors=False,export_normals=True,
        export_texcoords=False,export_image_format="NONE",export_copyright=CREDIT,
        export_animations=False,export_extras=False) == {"FINISHED"}
    data=GLB.read_bytes()
    scan(data)
    doc=json.loads(data[20:20+int.from_bytes(data[12:16],"little")])
    assert doc["asset"]["copyright"]==CREDIT
    assert not doc.get("images") and not doc.get("textures") and not doc.get("extensionsRequired")
    assert len(doc["meshes"])==1 and len(doc["meshes"][0]["primitives"])==4
    assert all("COLOR_0" in p["attributes"] for p in doc["meshes"][0]["primitives"])
    print("GLB bytes",len(data))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(GLB))=={"FINISHED"}
    a=Counter(map(compare_key,triangles))
    b=Counter(map(compare_key,geometry(True)))
    assert a==b,(len(a-b),len(b-a),next(iter(a-b),None),next(iter(b-a),None))
    print("Oriented geometry, colours and finishes match after reimport")



def main():
    assert bpy.app.background and bpy.app.version[:3] == (5,3,1)
    print("Blender",bpy.app.version_string)
    setup()
    podium()
    facade()
    lantern()
    save_reopen()
    triangles=list(geometry())
    levels(triangles)
    export(triangles)


if __name__=="__main__":
    main()
