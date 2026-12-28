"""Author Megapolis Hotel Panama in Blender 5.3.1.
.venv-blender/bin/python -B models/skyline/megapolis.py
Plan © OpenStreetMap contributors, ODbL 1.0. Dated references in megapolis.md.
"""
from collections import Counter
from math import sin, cos, pi
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "megapolis.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "Megapolis Hotel Panama"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See megapolis.md"
# w366748212, midpoint of bounds. Long walls rise slightly towards the east.
LAT, LON = 8.9774464, -79.51775005
ANGLE = 0.00393
FLOORS = [39 + i * (214-39)/51 for i in range(52)]
GROUPS = {"Paint": (.67, 0), "Glass": (.26, .14),
          "Concrete": (.84, 0), "Metal": (.38, .48)}
PALETTE = {
    "Porcelain": ("Paint","eeeae0"), "Ivory": ("Paint","d7d4c9"),
    "Sand": ("Paint","c4b8a6"), "Graphite": ("Paint","354450"),
    "Marine": ("Glass","294761"), "Slate": ("Glass","395b77"),
    "Sky": ("Glass","6488a0"), "Indigo": ("Glass","1d3247"),
    "Harbor": ("Glass","4a6d85"),
    "Precast": ("Concrete","b6b6b1"), "Soffit": ("Concrete","86898a"),
    "Stone": ("Concrete","98968e"),
    "Aluminium": ("Metal","b6c1c6"), "Pearl": ("Metal","e0e4e4"),
    "Zinc": ("Metal","718797"), "Bronze": ("Metal","a18d72"),
}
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
    scene = bpy.context.scene
    scene.name = TITLE
    scene.unit_settings.system = 'METRIC'
    scene.render.filepath = "//"
    scene["Credit"] = CREDIT
    scene["Survey"] = "w366748212 | 230 m | 63 levels | elevations estimated"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "Ground centre | X east | Y north | Z up"
    for i,name in enumerate(("Lobby and arrival","Podium","Hotel slab","North bays",
                             "South galleries","End walls","Crown"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (0,0,115)
                area.spaces.active.region_3d.view_distance = 335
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

    def wall(self, color, x1,x2,y,z1,z2):
        """Broad elevation with normal pointing away from the spine."""
        if y>0:
            x1,x2=x2,x1
        self.face(color,(x1,y,z1),(x2,y,z1),(x2,y,z2),(x1,y,z2))

    def end(self, color, x,y1,y2,z1,z2):
        if x<0:
            y1,y2=y2,y1
        self.face(color,(x,y1,z1),(x,y2,z1),(x,y2,z2),(x,y1,z2))

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        verts = [(x*cos(ANGLE)-y*sin(ANGLE), x*sin(ANGLE)+y*cos(ANGLE), z)
                 for x,y,z in self.points]
        mesh.from_pydata(verts,[],self.faces)
        for color in self.slots:
            mesh.materials.append(MATS[color])
        mesh.polygons.foreach_set("material_index",self.index)
        mesh.update()
        assert not mesh.validate(), self.name
        obj = bpy.data.objects.new(self.name,mesh)
        self.collection.objects.link(obj)


def lobby():
    core = Part(1,"Recessed lobby and terrace")
    core.box("Indigo",-49.95,49.95,-10.1,14.56,0,9.65)
    core.box("Stone",-50.12,50.12,-14.63,14.63,0,.18)
    core.box("Precast",-50.12,50.12,-14.63,14.63,9.65,10.35,"Ivory")
    for side in (-1,1):
        x=side*48
        core.box("Ivory",x-2,x+2,-14.42,-10,0,9.65)
    core.finish()

    posts = Part(1,"Mid Boulevard colonnade")
    for x in (-43,-34,-25,-18, -7,3,13,23,33,43):
        posts.prism("Aluminium",[(x+.81*cos(i*pi/6),-13.18+.81*sin(i*pi/6))
                                 for i in range(12)],.18,9.65)
    for x in range(-44,45,5):
        posts.box("Sand",x-.22,x+.22,-10.66,-10,.18,9.65)
    posts.finish()

    details = Part(1,"Near Entry transoms and door bays")
    for i in range(-36,37):
        x=i*1.25
        details.wall("Zinc",x-.04,x+.04,-10.13,.18,9.65)
    for z in (3.55,5.9,8.32):
        details.wall("Aluminium",-46,46,-10.16,z,z+.14)
    for x in (-31.5,6.5,26.5):
        details.box("Slate",x-3.1,x+3.1,-11.17,-10,.19,3.58)
        details.box("Bronze",x-3.4,x+3.4,-12.2,-10,3.58,3.82)
        for dx in (-3,0,3):
            details.wall("Pearl",x+dx-.06,x+dx+.06,-11.2,.2,3.58)
    # Preserve the mapped footbridge width at the south face.
    details.box("Marine",-16.17,-9.7,-14.67,-10,4.2,7.1)
    details.box("Aluminium",-16.22,-9.65,-14.67,-10,7.1,7.33)
    details.finish()


def podium():
    body = Part(2,"Podium and upper terrace")
    body.box("Slate",-49.9,49.9,-11.3,14.52,10.35,38.3)
    body.box("Ivory",-50.12,50.12,-12.26,14.6,38.3,39,"Precast")
    for side in (-1,1):
        x=side*48
        body.box("Ivory",x-2,x+2,-11.65,14.6,10.35,39.4)
        body.end("Marine",side*50.03,-4.2,9.1,11,37.5)
    body.finish()

    trim = Part(2,"Mid Podium spandrels and terrace rail")
    detail = Part(2,"Near Podium window bars and handrail")
    for i in range(8):
        z=10.35+i*3.5
        trim.box("Ivory",-46,46,-11.82,-11.25,z,z+.73)
        trim.wall("Zinc",-46,46,14.55,z,z+.55)
        for side in (-1,1):
            trim.end("Ivory",side*50.07,-4.2,9.1,z,z+.7)
    trim.box("Harbor",-46,46,-14.49,-14.34,10.35,11.36)
    detail.box("Pearl",-46,46,-14.53,-14.32,11.36,11.44)
    for i in range(-30,31):
        x=i*1.5
        detail.wall("Aluminium",x-.04,x+.04,-11.33,10.35,38.3)
        detail.wall("Aluminium",x-.04,x+.04,-14.53,10.35,11.36)
    trim.finish()
    detail.finish()

    # Tapered canopy. Individual projecting rafters sit behind a bowed fascia.
    canopy = Part(2,"Near Curved canopy lattice")
    ribs=[(-44+i*3.66, -14.6+1.2*((-44+i*3.66)/44)**2) for i in range(25)]
    for x,front in ribs:
        canopy.box("Aluminium",x-.11,x+.11,front,-11.26,23.77,24.11)
    for j in range(4):
        path=[(x,y+(-11.48-y)*j/4) for x,y in ribs]
        ring=path+[(x,y+.14) for x,y in reversed(path)]
        canopy.prism("Zinc",ring,23.78,24.12 if not j else 23.91,"Pearl")
    canopy.finish()

def hotel():
    slab = Part(3,"Guestroom slab")
    slab.box("Marine",-44.8,44.8,-9.64,11.8,39,214,"Precast")
    # Central bays are set between pairs of concrete blade walls.
    for side in (-1,1):
        x = side*33.65
        slab.box("Ivory",x-3.25,x+3.25,-11.6,13.16,39,223.5)
        slab.box("Porcelain",x-1.85,x+1.85,-12.18,14.04,39,226)
        slab.box("Precast",x-.84,x+.84,-12.42,14.26,39,227.2)
        x=side*45.6
        slab.box("Ivory",x-1.55,x+1.55,-10.46,12.1,39,212.7)
        slab.box("Porcelain",x-1.72,x+1.72,-8.35,9,39,215.5)
        slab.end("Indigo",side*47.35,-4.6,-2.65,39,214.5)
    slab.finish()

    north=Part(4,"North pilasters and central spine")
    for i in range(-3,3):
        x = i*10
        north.wall(("Slate","Marine","Harbor","Harbor","Marine","Slate")[i+3],
                   x,x+10,11.84,39,214)
    for x in (-20,-10,0,10,20):
        w=1.22 if x==0 else .49
        north.box("Porcelain",x-w,x+w,11.79,12.94,39,215 if x else 226)
        if x==0:
            north.box("Sand",-.61,.61,12.94,13.48,39,224)
    north.finish()
    south=Part(5,"Ocean elevation vertical bays")
    for x in (-25,-15,-5,5,15,25):
        south.box("Ivory",x-.42,x+.42,-12.53,-9.63,39,214.5)
    for x in (-20,20):
        south.wall("Slate",x-4.6,x+4.6,-9.68,39,214)
    south.box("Porcelain",-44.2,44.2,-13.42,-9.6,211.6,214.6)
    south.box("Soffit",-44,44,-13.42,-9.6,39,40.1)
    south.finish()

    fins = Part(6,"Mid Paired end-wall slots")
    sills = Part(6,"Near East and west stair reveals")
    for side in (-1,1):
        for a,b in ((-7.8,-5.14),(-2.21,4.17),(5.44,8.66)):
            fins.end("Porcelain",side*47.37,a,b,40,215.5)
        for z in FLOORS[:-1]:
            fins.end("Indigo",side*47.39,4.31,5.31,z+.85,z+2.69)
            sills.end("Zinc",side*47.41,-4.6,-2.65,z+.15,z+.36)
            sills.end("Sand",side*47.41,4.19,5.43,z+.59,z+.85)
        for h in (65,112,159,203):
            for k in (-1,1):
                x=side*33.65+k*2.49
                sills.wall("Graphite",x-.29,x+.29,13.19,h,h+9)
                sills.wall("Zinc",x-.29,x+.29,13.21,h+3.9,h+4.1)
    fins.finish()
    sills.finish()


def curtain():
    for group, label, sign, plane in [(4,"North",1,11.84),(5,"South",-1,-9.68)]:
        frame=Part(group,"Mid "+label+" floor bands")
        fine=Part(group,"Near "+label+" curtain wall grid")
        for j,z in enumerate(FLOORS[:-1]):
            for a,b in ((-44,-36.9),(-30.4,30.4),(36.9,44)):
                frame.wall("Zinc",a,b,plane+sign*.08,z,z+.46)
                fine.wall("Pearl",a,b,plane+sign*.105,z+.36,z+.51)
                fine.wall("Zinc",a,b,plane+sign*.1,z+2.45,z+2.52)
            for i in range(-3,3):
                if (i*11+j*13)%9<3:
                    x=i*10+2
                    fine.wall("Slate" if j%3 else "Marine",x,x+2,plane+sign*.034,z+.54,z+2.43)
        for a,b,divisions in ((-44,-36.9,5),(-30,30,36),(36.9,44,5)):
            for i in range(1,divisions):
                x=a+(b-a)*i/divisions
                fine.wall("Aluminium",x-.046,x+.046,plane+sign*.13,39,214)
        frame.finish()
        fine.finish()

    gallery=Part(5,"Mid Recessed balcony decks")
    rail=Part(5,"Near Balcony glass and rails")
    for z in FLOORS[1:-1]:
        if z>211:
            break
        gallery.box("Ivory",-14.95,14.95,-13.21,-9.63,z-.28,z,"Precast")
        rail.wall("Sky",-14.86,14.86,-13.12,z,z+1.04)
        rail.wall("Pearl",-14.86,14.86,-13.16,z+1.04,z+1.135)
        for x in (-14.84,14.84):
            rail.end("Harbor",x,-13.12,-9.7,z,z+1.04)
        for x in range(-14,15,2):
            rail.wall("Aluminium",x-.04,x+.04,-13.15,z,z+1.04)
    gallery.finish()
    rail.finish()


def crown():
    roof=Part(7,"Crown shoulders and rooftop screen")
    roof.box("Precast",-30.4,30.4,-8.82,9.05,214,218,"Ivory")
    roof.box("Ivory",-32,32,-2.35,2.35,218,225.4)
    roof.box("Porcelain",-5.35,5.35,-3.4,3.4,225.4,230,"Precast")
    for side in (-1,1):
        x=side*33.65
        roof.box("Sand",x-2,x+2,-5.1,6.1,226,228.45,"Ivory")
        x=side*40.2
        roof.box("Sky",x-3.28,x+3.28,-8.3,10,214,217.65,"Precast")
    roof.finish()
    lantern = Part(7,"Faceted sky lounge")
    lantern.prism("Slate",[(-17,-6),(0,-12.85),(17,-6),(17,6),(0,12.45),(-17,6)],
                  214.6,224.5,"Ivory")
    lantern.prism("Pearl",[(-17.4,-6.1),(0,-13.15),(17.4,-6.1),(17.4,6.1),
                           (0,12.76),(-17.4,6.1)],224.5,225.05)
    lantern.finish()
    grille=Part(7,"Mid Crown louvers and lantern bays")
    for side in (-1,1):
        for x in range(-16,17,2):
            y=(12.85 if side<0 else 12.45)
            y=side*(y-(y-6)*abs(x)/17)
            grille.box("Pearl",x-.115,x+.115,y-.18,y+.18,214.8,224.5)
        for z in (218.5,221.5):
            a=side*(13 if side<0 else 12.6)
            for x in (-17,17):
                p,q=(0,a),(x,side*6.12)
                if x*side>0:
                    p,q=q,p
                grille.face("Aluminium",(*p,z),(*q,z),(*q,z+.23),(*p,z+.23))
        for i in range(5):
            z=226+i*.67
            grille.wall("Zinc",-4.91,4.91,3.46*side,z,z+.31)
    grille.finish()
    edge=Part(7,"Near Roof terrace balustrades")
    for x in (-40.3,40.3):
        for y in (-9.29,11.31):
            for i in range(7):
                u=x-3+i
                edge.box("Zinc",u-.04,u+.04,y-.05,y+.05,214,215.35)
            edge.box("Aluminium",x-3.09,x+3.09,y-.065,y+.065,215.35,215.45)
    edge.finish()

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
        if min(a[2],b[2],c[2])<214:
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
    assert len(full)>6000
    for tier,name in enumerate(("far","mid","near")):
        faces=[pts for pts,_,_,lod in triangles if lod<=tier]
        heights=[p[2] for pts in faces for p in pts]
        ratio=len(roof_cells(faces) & full)/len(full)
        print(name,len(faces),"triangles, height",max(heights),"roof",round(100*ratio,2),"%")
        assert ratio>=.65
        assert min(heights)==0 and max(heights)==230
        if tier==0:
            assert len(faces)<1000
            # Upper parapet must survive even when all trims disappear.
            assert all(lod==0 for pts,_,_,lod in triangles if max(p[2] for p in pts)>229)
        assert len(faces)<16000


def export(triangles):
    active()
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    mesh=bpy.data.meshes.new("Hotel | grouped finishes")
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
    assert bpy.app.background
    print("Blender",bpy.app.version_string)
    setup()
    lobby()
    podium()
    hotel()
    curtain()
    crown()
    save_reopen()
    triangles=list(geometry())
    levels(triangles)
    export(triangles)


if __name__=="__main__":
    main()
