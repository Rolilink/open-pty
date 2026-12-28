"""Author Carretera Panamericana · Río Pacora in Blender 5.3.1.
.venv-blender/bin/python -B models/skyline/pacora.py
Plan © OpenStreetMap contributors, ODbL 1.0. Dated references in pacora.md.
"""
from collections import Counter
from math import dist
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "pacora.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "Carretera Panamericana · Río Pacora"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See pacora.md"
# One origin at the joint plan bounds, projected with the host city scale.
X, Z, GRADE = 26678.165, -14568.735, 6
LAT, LON = 8.97-Z/110601, -79.52+X/109967
EB, WB, WALK = 173470530, 473924313, 1454375273
AXES = {  # Tile 13_-8. All chains run west to east in city X, Z metres.
    EB: ((26622.09,-14541.57),(26734.54,-14589.67)),
    WB: ((26619.50,-14554.39),(26725.54,-14600.96)),
    WALK: ((26623.42,-14536.51),(26736.83,-14583.67)),
}
ROWS = tuple(i/8 for i in range(9))
GROUPS = {"Concrete": (.84,0), "Pavement": (.93,0),
          "Metal": (.44,.55), "Paint": (.61,0)}
PALETTE = {
    "Slab": ("Concrete","b4b1a7"), "Parapet": ("Concrete","aca99d"),
    "Sunlit lip": ("Concrete","d0ccbf"), "Pier": ("Concrete","aaa89f"),
    "Soffit": ("Concrete","88877f"), "Girder": ("Concrete","98988e"),
    "Shadow": ("Concrete","6c706c"), "Weathering": ("Concrete","878579"),
    "Road": ("Pavement","828383"), "Joint": ("Pavement","414440"),
    "Gutter": ("Pavement","6f7270"), "Wear": ("Pavement","7c7e7e"),
    "Steel": ("Metal","69716f"), "Bearing": ("Metal","484f52"),
    "Faded white": ("Paint","c3c1b6"), "Chalk": ("Paint","dad8c9"),
    "Handrail": ("Metal","303937"), "Sidewalk": ("Concrete","c3bcad"),
    "Rail shoe": ("Metal","56615e"), "Runoff": ("Concrete","939086"),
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
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.name = TITLE
    scene.unit_settings.system = 'METRIC'
    scene.render.filepath = "//"
    scene["Credit"] = CREDIT
    scene["Survey"] = "w173470530 w473924313 w1454375273 | twin bridges and footway | all elevations estimated"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "6 m ASL at origin | X east | Y north | Z up"
    for i,name in enumerate(("Eastbound","Westbound","Girders and diaphragms",
                             "Pier bents","Pedestrian deck","Road markings","Barriers and fittings"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (0,0,4)
                area.spaces.active.region_3d.view_distance = 137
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

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(list(self.points),[],self.faces)
        for color in self.slots:
            mesh.materials.append(MATS[color])
        mesh.polygons.foreach_set("material_index",self.index)
        mesh.update()
        assert not mesh.validate(), self.name
        obj = bpy.data.objects.new(self.name,mesh)
        self.collection.objects.link(obj)


def solid(part, sections, colors, cap, ends=True):
    """Sweep a counterclockwise section along the alignment."""
    if ends:
        part.face(cap,*reversed(sections[0]))
        part.face(cap,*sections[-1])
    for a,b in zip(sections,sections[1:]):
        for i,color in enumerate(colors):
            j=(i+1)%len(a)
            part.face(color,a[i],a[j],b[j],b[i])


def crown(t):
    """Height over the 6 m datum. Prescribed ends with a mild crest at 3/4."""
    d=t-.75
    return 13.10-GRADE-d*d*(76/45-16*d/45)


def grade(t):
    i=min(7,int(8*t))
    a,b=ROWS[i:i+2]
    return crown(a)+(t-a)*8*(crown(b)-crown(a))


class Axis:
    """One surveyed axis. Positive lateral distance points to the north bank side."""
    def __init__(self,way):
        self.way=way
        self.tag={EB:"Eastbound",WB:"Westbound",WALK:"Footway"}[way]
        (x,z),(u,v)=AXES[way]
        self.o=(x-X,Z-z)
        self.length=dist((x,z),(u,v))
        self.e,self.n=(u-x)/self.length,(z-v)/self.length

    def point(self,t,w=0,h=0):
        return (self.o[0]+self.length*t*self.e-w*self.n,
                self.o[1]+self.length*t*self.n+w*self.e,grade(t)+h)

    def shoulder(self,t):
        # Reserve a metre between the mapped footway centre and the southern
        # barrier at the west tie. Move only the shoulder edges, never a lane.
        return .425*(1-t) if self.way==EB else 0

    def prism(self,obj,color,t,w,along,across,bottom,top,ends=True):
        """Local box with absolute heights, aligned to this axis."""
        x,y,_=self.point(t,w)
        ring=[(x+a*self.e-b*self.n,y+a*self.n+b*self.e)
              for a,b in [(-along,-across),(along,-across),(along,across),(-along,across)]]
        solid(obj,[[(u,v,z) for u,v in ring] for z in (bottom,top)],[color]*4,color,ends)

    def strip(self,obj,color,a,b,left,right,h):
        knots=[a,*(t for t in ROWS if a<t<b),b]
        for u,v in zip(knots,knots[1:]):
            obj.face(color,self.point(u,left,h),self.point(v,left,h),
                     self.point(v,right,h),self.point(u,right,h))


def carriageway(r):
    deck=Part(1 if r.way==EB else 2,f"{r.tag} deck | w{r.way}")
    # Solid sloped barriers, running surface, slab and central longitudinal web.
    ring=[(-4.6,-.34),(-.4,-.34),(-.4,-1.59),(.4,-1.59),(.4,-.34),
          (4.6,-.34),(4.6,.91),(4.37,.91),(4.2,0),(0,0),
          (-4.2,0),(-4.37,.91),(-4.6,.91)]
    sections=[[r.point(t,w+(r.shoulder(t) if abs(w)>4 else 0),h)
               for w,h in ring] for t in ROWS]
    solid(deck,sections,["Soffit","Girder","Shadow","Girder","Soffit","Slab",
                         "Sunlit lip","Parapet","Road","Road","Parapet",
                         "Sunlit lip","Slab"],"Soffit")
    deck.finish()

    beams=Part(3,"Mid "+r.tag+" concrete I girders")
    girder=[(-.36,-1.59),(.36,-1.59),(.36,-1.4),(.135,-1.24),
            (.135,-.66),(.48,-.48),(.48,-.34),(-.48,-.34),
            (-.48,-.48),(-.135,-.66),(-.135,-1.24),(-.36,-1.4)]
    for w in (-3.12,-1.56,1.56,3.12):
        sections=[[r.point(t,w+v,z) for v,z in girder] for t in ROWS]
        solid(beams,sections,["Shadow","Girder","Slab","Girder","Soffit","Slab",
                              "Soffit","Slab","Soffit","Girder","Slab","Girder"],"Girder")
    beams.finish()


def bent(r,j):
    t=j/4
    h=grade(t)
    name=f"{r.tag} bent {j}"
    body=Part(4,name)
    braces=Part(4,"Mid "+name+" splayed heads")
    shoe=Part(3,"Near "+name+" bearing blocks")
    # The longer southern cap also picks up the attached pedestrian deck.
    outside=-5.77 if r.way==EB else -4.11
    r.prism(body,"Girder",t,(outside+4.11)/2,.87,(4.11-outside)/2,h-2.56,h-1.59)
    for w in ((-2.91,2.18) if r.way==EB else (-2.25,2.25)):
        r.prism(body,"Pier",t,w,.66,.59,0,h-2.56,False)
        r.prism(braces,"Weathering",t,w,.675,.605,.006,1.13)
        sections=[]
        for a,b,z in [(.66,.59,h-3.14),(.81,1.24,h-2.56)]:
            sections.append([r.point(t+u/r.length,w+v,z-h)
                             for u,v in [(-a,-b),(a,-b),(a,b),(-a,b)]])
        solid(braces,sections,["Pier"]*4,"Pier",False)
        r.prism(braces,"Soffit",t,w,.715,.655,h-3.26,h-3.13)
    for w in (-3.12,-1.56,0,1.56,3.12):
        r.prism(shoe,"Bearing",t,w,.49,.44,h-1.61,h-1.48)
    r.prism(braces,"Soffit",t,0,.18,3.2,h-1.34,h-.34)
    body.finish()
    braces.finish()
    shoe.finish()


def footway(eb):
    f=Axis(WALK)
    walk=Part(5,"South cantilever | w1454375273")
    rail=Part(5,"Pedestrian single top rail")
    uprights=Part(5,"Mid Dark railing uprights")
    fine=Part(5,"Near Railing collars and sole plates")
    sections=[]
    for t in ROWS:
        # One edge follows the road, the other the independent footway.
        # The survey ends are slightly staggered, so the ties are skewed.
        inner=eb.shoulder(t)-4.6
        sections.append([f.point(t,-1.03,-.27),eb.point(t,inner,-.27),
                         eb.point(t,inner,.14),f.point(t,0,.14),
                         f.point(t,-.81,.14),f.point(t,-.84,.93),
                         f.point(t,-1.03,.93)])
    solid(walk,sections,["Soffit","Pier","Sidewalk","Sidewalk","Parapet",
                         "Sunlit lip","Slab"],"Slab")
    # Tie the skewed slab to the 2 m host path end cross-sections. The east
    # approach turns sharply north and already covers the inside corner.
    for t,dx,dy in ((0,10.47,-.77),(1,4.19,8.88)):
        x,y,z=f.point(t,0,.14)
        length=dist((dx,dy),(0,0))
        for side in ((-1,1) if t==0 else (-1,)):
            edge=(x-side*dy/length,y+side*dx/length,z)
            end=(f.point(t,-.81,.14) if side<0 else
                 eb.point(t,eb.shoulder(t)-4.60,.14))
            tri=[(x,y,z),edge,end]
            if (edge[0]-x)*(end[1]-y)<(end[0]-x)*(edge[1]-y):
                tri.reverse()
            walk.face("Sidewalk",*tri)
    walk.finish()
    solid(rail,[[f.point(t,x,z) for x,z in [(-.987,1.215),(-.884,1.215),
                                            (-.884,1.30),(-.987,1.30)]] for t in ROWS],
          ["Handrail"]*4,"Handrail")
    # The low concrete wall supports one dark metal top rail. Keep the
    # quarter-point posts at distance along with the complete rail.
    for i in range(49):
        t=.0015+.997*i/48
        h=grade(t)
        far=i in (12,24,36)
        f.prism(rail if far else uprights,"Handrail",t,-.936,.04,.04,h+.925,h+1.221,False)
        f.prism(fine,"Rail shoe",t,-.936,.093,.078,h+.925,h+.96)
        f.prism(fine,"Steel",t,-.936,.058,.055,h+1.182,h+1.218)
    rail.finish()
    uprights.finish()
    fine.finish()

    ledge=Part(5,"Mid Sidewalk edge rib and brackets")
    slab=[(-.22,-1.59),(.22,-1.59),(.22,-1.43),(.11,-1.32),
          (.11,-.27),(-.11,-.27),(-.11,-1.32),(-.22,-1.43)]
    solid(ledge,[[eb.point(t,w-4.99,h) for w,h in slab] for t in ROWS],
          ["Soffit","Girder","Slab","Girder","Soffit","Girder","Slab","Girder"],"Girder")
    for i in range(1,16):
        t=i/16
        x0=-4.6+eb.shoulder(t)
        x1=x0-1.47-.72*t
        outline=[(x1,-.54),(x0,-1.36),(x0,-.27),(x1,-.27)]
        solid(ledge,[[eb.point(t+dt/eb.length,w,h) for w,h in outline]
                     for dt in (-.12,.12)],["Soffit","Girder","Soffit","Girder"],"Girder")
    ledge.finish()


def markings(r):
    paint=Part(6,"Mid "+r.tag+" faded lane lines")
    joint=Part(6,"Near "+r.tag+" paving joints")
    patch=Part(6,"Near "+r.tag+" traffic wear")
    for side in (-1,1):
        x=3.49*side
        for j in range(8):
            r.strip(paint,"Faded white" if j%3 else "Chalk",j/8,(j+1)/8,x-.06,x+.06,.013)
        for q in (.82,2.66):
            r.strip(patch,"Wear",0,1,side*q-.16,side*q+.16,.004)
    for i in range(2,int(r.length)-3,10):
        r.strip(paint,"Faded white",i/r.length,(i+3.34)/r.length,-.068,.068,.014)
    # Shorter visible slab joints on the eastbound concrete:plates carriageway.
    for j in range(1,24 if r.way==EB else 4):
        t=j/(24 if r.way==EB else 4)
        expansion=abs(t*4-round(t*4))<.001
        width=.077 if expansion else .016
        d=width/r.length
        bias=r.shoulder(t)
        r.strip(joint,"Joint" if expansion else "Gutter",t-d,t+d,bias-4.18,bias+4.18,.006)
        if expansion:
            r.strip(joint,"Steel",t-.33*d,t+.33*d,bias-4.18,bias+4.18,.009)
    paint.finish()
    joint.finish()
    patch.finish()


def fittings(r):
    bands=Part(7,"Mid "+r.tag+" drip edges")
    panels=Part(7,"Near "+r.tag+" shutter joints and runoff")
    drains=Part(7,"Near "+r.tag+" shoulder scuppers")
    for side in (-1,1):
        def outer(part,color,a,b,bottom,top,offset):
            def p(t,h):
                return r.point(t,side*(4.6+offset)+r.shoulder(t),h)
            pts=[p(a,bottom),p(a,top),p(b,top),p(b,bottom)]
            part.face(color,*(pts if side>0 else reversed(pts)))
        for a,b in zip(ROWS,ROWS[1:]):
            outer(bands,"Sunlit lip",a,b,.804,.906,.002)
            if side>0 or r.way!=EB:
                outer(bands,"Shadow",a,b,-.24,-.154,.002)
        for j in range(1,32):
            t=j/32
            outer(panels,"Weathering",t-.0009,t-.00017,.28+(j%7)*.053,.81,.0026)
            outer(panels,"Shadow",t-.00017,t+.00017,.15 if side<0 and r.way==EB else -.15,.9,.003)
        for j in range(8):
            t=(j+.5)/8
            d=.285/r.length
            w=3.986*side+r.shoulder(t)
            r.strip(drains,"Bearing",t-d,t+d,w-.126,w+.126,.007)
            for i in range(-3,4):
                q=t+i*.065/r.length
                r.strip(drains,"Steel",q-.012/r.length,q+.012/r.length,w-.123,w+.123,.011)
    bands.finish()
    panels.finish()
    drains.finish()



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
            assert t.area>1e-8,obj.name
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


def export(triangles):
    active()
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    mesh=bpy.data.meshes.new("Río Pacora | grouped finishes")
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




def verify(triangles):
    for tier,name in enumerate(("far","mid","near")):
        faces=[pts for pts,_,_,lod in triangles if lod<=tier]
        points={p for pts in faces for p in pts}
        low=min(p[2] for p in points)
        high=max(p[2] for p in points)
        print(name,len(faces),"triangles, height",high)
        assert low==0 and abs(high-8.4)<.001
        assert len(faces)<(850 if tier==0 else 12000)
        assert sum(p[2]==0 for p in points)==48
        for way in AXES:
            axis=Axis(way)
            for t in ROWS:
                station=axis.point(t,0,.14 if way==WALK else 0)
                assert min(dist(station,p) for p in points)<.001
    for pts,_,_,_ in triangles:
        assert len({tuple(round(v*100) for v in p) for p in pts})==3


def main():
    assert bpy.app.background
    print("Blender",bpy.app.version_string)
    setup()
    for way in (EB,WB):
        axis=Axis(way)
        print(way,"length",round(axis.length,3),"m")
        carriageway(axis)
        markings(axis)
        fittings(axis)
        for j in (1,2,3):
            bent(axis,j)
    footway(Axis(EB))
    save_reopen()
    triangles=list(geometry())
    verify(triangles)
    export(triangles)


if __name__=="__main__":
    main()
