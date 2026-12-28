"""Author Autopista Panamá–Colón · Río Chagres in Blender 5.3.1.
.venv-blender/bin/python -B models/skyline/chagres.py
Plan © OpenStreetMap contributors, ODbL 1.0. Dated references in chagres.md.
"""
from collections import Counter
from math import dist
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "chagres.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "Autopista Panamá–Colón · Río Chagres"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See chagres.md"
# One origin at the joint plan bounds, projected with the host city scale.
X, Z, GRADE = -14578.845, -24658.40, 25
LAT, LON = 8.97-Z/110601, -79.52+X/109967
AXES = {  # Tile -8_-13, ordered NW to SE, metres east and south.
    299929521: [(-14712.50,-24748.25),(-14575.53,-24662.77),(-14437.60,-24577.81)],
    299929522: [(-14720.09,-24737.86),(-14582.32,-24654.14),(-14444.91,-24568.55)]
}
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
    "White": ("Paint","eeeadd"), "Ceramic": ("Paint","dedccd"),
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
    scene["Survey"] = "w299929521 and w299929522 | highway decks | all elevations estimated"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "25 m ASL at origin | X east | Y north | Z up"
    for i,name in enumerate(("NW carriageway","SE carriageway","Girder spans",
                             "Pier bents","Parapet finishes","Road paint","Bearings and joints"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (0,0,6)
                area.spaces.active.region_3d.view_distance = 317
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


def profile(t):
    """Estimated local pavement elevation, t measured from NW along each axis."""
    q=t-.375
    # Cubic with horizontal tangent at +36 m ASL and prescribed ends.
    return 36-GRADE-q*q*(5.102222222222222+4.124444444444444*q)


def unit(p,q):
    length=dist(p,q)
    return ((q[0]-p[0])/length,(q[1]-p[1])/length)


class Road:
    """Distance along a surveyed axis, positive transverse offsets to NE."""
    def __init__(self,way):
        self.way=way
        self.side=1 if way==299929521 else -1
        self.name="NW" if self.side==1 else "SE"
        self.points=[(x-X,Z-z) for x,z in AXES[way]]
        a,b,c=self.points
        self.length=dist(a,b)+dist(b,c)
        self.turn=dist(a,b)/self.length
        self.directions=[unit(a,b),unit(b,c)]
        self.bents=[.125,.25,.375,self.turn,.625,.75,.875]
        self.rows=sorted([0,*self.bents,.8125,.9375,1])

    def point(self,t,w=0,h=0):
        i=int(t>self.turn)
        vx,vy=self.directions[i]
        x,y=self.points[i]
        u=(t-i*self.turn)*self.length
        x,y=x+vx*u,y+vy*u
        # Blend the transverse frame over the adjacent spans. The axis still
        # passes directly through the unsmoothed middle tile point. This keeps
        # the short joint strips on opposite sides of that point in order.
        if .375<t<.625:
            alpha=.5*(t-.375)/(self.turn-.375) if i==0 else .5+.5*(t-self.turn)/(.625-self.turn)
            (ax,ay),(bx,by)=self.directions
            vx,vy=unit((0,0),(ax+alpha*(bx-ax),ay+alpha*(by-ay)))
        return (x-vy*w,y+vx*w,self.z(t)+h)

    def z(self,t):
        # Markings and joints follow exactly the same facets as the deck.
        for a,b in zip(self.rows,self.rows[1:]):
            if a<=t<=b:
                return profile(a)+(profile(b)-profile(a))*((t-a)/(b-a))
        raise ValueError(t)

    def bias(self,t):
        # The mapped axes pinch to 10.91 m. Borrow 38 cm from the median
        # shoulder on each deck. The lanes and girder lines never shift.
        return self.side*.38*min(t/self.turn,(1-t)/(1-self.turn))

    def between(self,a,b):
        return [a,*(t for t in self.rows if a<t<b),b]

    def ribbon(self,part,color,lo,hi,h,a=0,b=1,edge=False):
        rows=self.between(a,b)
        def p(t,w):
            return self.point(t,w+(self.bias(t) if edge else 0),h)
        for start,end in zip(rows,rows[1:]):
            part.face(color,p(start,lo),p(end,lo),p(end,hi),p(start,hi))


def solid(part, sections, colors, cap, ends=True):
    """Sweep a counterclockwise section along the alignment."""
    if ends:
        part.face(cap,*reversed(sections[0]))
        part.face(cap,*sections[-1])
    for a,b in zip(sections,sections[1:]):
        for i,color in enumerate(colors):
            j=(i+1)%len(a)
            part.face(color,a[i],a[j],b[j],b[i])


def deck(r):
    part=Part(1 if r.side>0 else 2,f"{r.name} deck and parapets | w{r.way}")
    # Cross section includes the two tapered solid barriers and a central
    # downstand girder. A vertex on the lane divider preserves every OSM node.
    ring=[(-5.70,-.42),(-.46,-.42),(-.46,-2.04),(.46,-2.04),(.46,-.42),
          (5.70,-.42),(5.70,1.05),(5.46,1.05),(5.19,0),(0,0),
          (-5.19,0),(-5.46,1.05),(-5.70,1.05)]
    sections=[[r.point(t,w+(r.bias(t) if abs(w)>5 else 0),h) for w,h in ring]
              for t in r.rows]
    solid(part,sections,["Soffit","Girder","Shadow","Girder","Soffit","Slab",
                         "Sunlit lip","Parapet","Road","Road","Parapet",
                         "Sunlit lip","Slab"],"Soffit")
    part.finish()

    girders=Part(3,"Mid "+r.name+" flanged concrete beams")
    # Four companions to the spine. Web and flanges form one continuous solid.
    for offset in (-4.16,-2.08,2.08,4.16):
        shape=[(-.39,-2.04),(.39,-2.04),(.39,-1.81),(.14,-1.63),
               (.14,-.76),(.54,-.56),(.54,-.42),(-.54,-.42),
               (-.54,-.56),(-.14,-.76),(-.14,-1.63),(-.39,-1.81)]
        sections=[[r.point(t,offset+w,h) for w,h in shape] for t in r.rows]
        solid(girders,sections,["Shadow","Girder","Slab","Girder","Soffit","Slab",
                                "Soffit","Slab","Soffit","Girder","Slab","Girder"],"Girder")
    girders.finish()


def bent(r,i,t):
    """Two rectangular columns on grade, topped by a shared transverse cap."""
    label=f"{r.name} bent {i:02}"
    body=Part(4,label)
    shoes=Part(7,"Mid "+label+" bearings")
    details=Part(4,"Near "+label+" collars and haunches")
    x,y,z=r.point(t)
    vx,vy=unit(r.point(t-.0001)[:2],r.point(t+.0001)[:2])

    def pt(u,w,h):
        return x+vx*u-vy*w,y+vy*u+vx*w,h

    def block(obj,col,along,across,bottom,top,closed=True):
        ring=[(-along,across[0]),(along,across[0]),(along,across[1]),(-along,across[1])]
        solid(obj,[[pt(u,w,h) for u,w in ring] for h in (bottom,top)],
              [col]*4,col,closed)

    for w in (-2.88,2.88):
        block(body,"Pier",.78,(w-.69,w+.69),0,z-3.25,False)
        block(details,"Weathering",.805,(w-.715,w+.715),.01,1.24)
        block(details,"Soffit",.84,(w-.75,w+.75),z-3.82,z-3.61)
        lower=[(-.78,w-.69),(.78,w-.69),(.78,w+.69),(-.78,w+.69)]
        upper=[(-.91,w-1.37),(.91,w-1.37),(.91,w+1.37),(-.91,w+1.37)]
        solid(details,[[pt(u,q,z+h) for u,q in pts] for pts,h in
                       ((lower,-3.61),(upper,-3.25))],["Pier"]*4,"Pier",False)
    block(body,"Girder",.96,(-5.08,5.08),z-3.25,z-2.04)
    for w in (-4.16,-2.08,0,2.08,4.16):
        block(shoes,"Bearing",.62,(w-.46,w+.46),z-2.06,z-1.89)
    block(shoes,"Soffit",.19,(-4.21,4.21),z-1.74,z-.43)
    body.finish()
    details.finish()
    shoes.finish()


def paint(r):
    edges=Part(6,"Mid "+r.name+" white edge lines")
    dashes=Part(6,"Mid "+r.name+" lane divider")
    wear=Part(6,"Near "+r.name+" pavement wear")
    for side in (-1,1):
        w=side*3.67
        r.ribbon(edges,"White",w-.074,w+.074,.018)
        for offset in (.94,2.7):
            w=side*offset
            r.ribbon(wear,"Wear",w-.17,w+.17,.006)
        w=side*5.04
        r.ribbon(wear,"Gutter",w-.122,w+.122,.01,edge=True)
    for i in range(3,int(r.length)-3,12):
        r.ribbon(dashes,"White",-.077,.077,.019,i/r.length,(i+3.95)/r.length)
    edges.finish()
    dashes.finish()
    wear.finish()
    seams=Part(7,"Near "+r.name+" transverse joints")
    for t in r.bents:
        for w,col,h in [(.106,"Joint",.011),(.044,"Steel",.014)]:
            r.ribbon(seams,col,-5.16,5.16,h,t-w/r.length,t+w/r.length,True)
    seams.finish()


def finishes(r):
    # Longitudinal drip edges, cast-panel seams, uneven rain marks and reflectors.
    trim=Part(5,"Mid "+r.name+" concrete fascia courses")
    panels=Part(5,"Near "+r.name+" weathered panels")
    markers=Part(5,"Near "+r.name+" shoulder delineators")
    for side in (-1,1):
        def outside(obj,col,w,a,b,h0,h1):
            def p(t,h):
                return r.point(t,side*w+r.bias(t),h)
            rows=r.between(a,b)
            for u,v in zip(rows,rows[1:]):
                quad=[p(u,h0),p(u,h1),p(v,h1),p(v,h0)]
                obj.face(col,*(quad if side>0 else quad[::-1]))
        outside(trim,"Shadow",5.7015,0,1,-.28,-.18)
        outside(trim,"Sunlit lip",5.7015,0,1,.935,1.04)
        for i in range(1,64):
            t=i/64
            outside(panels,"Shadow",5.704,t-.021/r.length,t+.021/r.length,-.15,1.035)
            h=.26+((i*19)%17)*.037
            outside(panels,"Weathering",5.7025,t-.115/r.length,t-.023/r.length,h,.93)
            if i%4==2:
                # Follow the sloping inner face, clear of the traffic envelope.
                q=[]
                for offset,k in ((-.095,.6),(.095,.6),(.095,.75),(-.095,.75)):
                    u=t+offset/r.length
                    q.append(r.point(u,side*(5.19+.27*k/1.05-.012)+r.bias(u),k))
                markers.face("Ceramic",*(q if side>0 else q[::-1]))
    trim.finish()
    panels.finish()
    markers.finish()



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
    mesh=bpy.data.meshes.new("Río Chagres | grouped finishes")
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
        heights=[p[2] for pts in faces for p in pts]
        print(name,len(faces),"triangles, height",max(heights))
        assert min(heights)==0 and abs(max(heights)-12.05)<.001
        assert len(faces)<(1000 if tier==0 else 9000)
        if tier==0:
            for way in AXES:
                road=Road(way)
                for t in road.rows:
                    assert min(dist(road.point(t),p) for pts in faces for p in pts)<.001
            # Fourteen bents, each with two four-corner column bases.
            assert len({p for pts in faces for p in pts if p[2]==0})==112
    for pts,_,_,_ in triangles:
        a,b,c=pts
        assert len({tuple(round(v*100) for v in p) for p in (a,b,c)})==3


def main():
    assert bpy.app.background
    print("Blender",bpy.app.version_string)
    setup()
    for way in AXES:
        r=Road(way)
        print(way,"NW to SE length",round(r.length,3),"m")
        deck(r)
        paint(r)
        finishes(r)
        for i,t in enumerate(r.bents,1):
            bent(r,i,t)
    save_reopen()
    triangles=list(geometry())
    verify(triangles)
    export(triangles)


if __name__=="__main__":
    main()
