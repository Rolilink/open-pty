"""Author Esclusas de Pedro Miguel in Blender 5.3.1.
.venv-blender/bin/python -B models/skyline/pedro.py
Plan © OpenStreetMap contributors, ODbL 1.0. Dated references in pedro.md.
"""
from collections import Counter
from math import sin, cos, dist, pi
from pathlib import Path
import json
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "pedro.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "Esclusas de Pedro Miguel"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See pedro.sources.json"
# All working heights use the host model datum. Part.finish removes BASE.
LAT, LON = 9.016816936555728, -79.61250957105312
ANGLE = -.7286780409702214
BASE, HEIGHT, ROOF = 15.0, 27.0, 39.0-15.0
NW, SE = -195.,220.
# u points to Miraflores, v toward the NE bank. Gate endpoints and
# knuckles are projected from the 2026-12-26 PBF, ordered by increasing v.
GATES = {
    69545333: [(-174.985,8.428),(-183.224,25.239),(-175.166,42.452)],
    854668031:[(-145.122,8.427),(-153.612,25.651),(-145.966,42.468)],
    854668037:[(162.509,8.430),(153.980,25.649),(162.345,42.618)],
    69545361: [(188.280,8.424),(179.501,25.642),(189.820,42.635)],
    854668035:[(203.603,8.432),(211.050,25.900),(199.793,42.641)],
    854668030:[(-172.842,-43.681),(-181.529,-25.758),(-173.689,-8.235)],
    69545377: [(-146.899,-43.534),(-155.551,-25.831),(-146.378,-8.364)],
    854668038:[(162.301,-41.804),(154.873,-26.331),(160.808,-9.811)],
    69545391: [(184.448,-41.680),(178.003,-26.351),(184.941,-9.915)],
    854668036:[(203.001,-41.576),(209.395,-26.529),(201.212,-9.995)],
}
# Additional wall vertices from w834061615 and w854668040.
LANES = [
    ("NE",472165622,(8.43,42.45),(8.43,42.64),list(GATES)[:5],
     [26,25,23.2,21,18.8,16.82], [[],[(85.201,42.580)]]),
    ("SW",472165625,(-43.68,-8.24),(-41.58,-10),list(GATES)[5:],
     [26,24,19.8,18.5,17.4,16.82], [[(-104.543,-43.296),(121.734,-42.032)],[]])
]
TRACKS = {
    1115779041:[(NW,-47.150),(SE,-48.166)],
    1115779042:[(NW,48.269),(8.871,48.220),(SE,48.164)],
    1115779043:[(NW,-4.734),(176.679,-4.836),(SE,-5.015)],
    1115779044:[(NW,3.213),(175.895,3.937),(SE,3.733)],
    1201833019:[(8.871,48.220),(23.299,50.)],
    1201833020:[(NW,45.316),(SE,44.330)]
}

GROUPS = {"Paint": (.67, 0), "Glass": (.26, .14),
          "Concrete": (.84, 0), "Metal": (.38, .48)}
PALETTE = {
    "High water": ("Glass","467f81"), "North pool": ("Glass","4c8585"),
    "South pool": ("Glass","417879"), "Lake": ("Glass","4d8284"),
    "Forebay": ("Glass","477e7f"), "Lower pound": ("Glass","467779"),
    "Observation glass": ("Glass","243e4c"),
    "Deck": ("Concrete","b9b6a9"), "Coping": ("Concrete","dbd7cb"),
    "Wall": ("Concrete","928f84"), "Stain": ("Concrete","716f63"),
    "Paving": ("Concrete","a7a59c"), "Anchor": ("Concrete","70726c"),
    "Iron": ("Metal","363f43"), "Gate": ("Metal","41494b"),
    "Gunmetal": ("Metal","526167"), "Rail": ("Metal","adb6b4"),
    "Black": ("Metal","202929"), "Champagne": ("Metal","a59269"),
    "Porcelain": ("Paint","f0efe6"), "Pearl": ("Paint","d5d8d6"),
    "Tile": ("Paint","994c39"), "Ridge": ("Paint","bb6451"),
    "Ochre": ("Paint","dda64b"), "Indigo": ("Paint","2d5465"),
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
    scene["Survey"] = "OSM r11382235 and r11711879 | illustrative stages | local zero at model 15 m"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "Ground centre | X east | Y north | Z up"
    for i,name in enumerate(("Water levels","Concrete walls","Mitre gates","Rack tracks",
                             "Control house","Lighting","Quays"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (0,0,11)
                area.spaces.active.region_3d.view_distance = 470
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
                  x*sin(ANGLE)+y*cos(ANGLE), z-BASE)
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


def grade(u):
    return 28.5-9.18*min(1,max(0,(u-145)/55))


def at(line,u):
    for (a,x),(b,y) in zip(line,line[1:]):
        if a<=u<=b:
            return x+(y-x)*(u-a)/(b-a)
    raise ValueError(u)


def cuts(*lines):
    lo=max(l[0][0] for l in lines)
    hi=min(l[-1][0] for l in lines)
    return sorted({x for line in lines for x,_ in line if lo<=x<=hi} |
                  {x for x in (145,200) if lo<x<hi})


def surface(part,finish,l,r,a,b,h=0):
    part.face(finish,(a,at(l,a),grade(a)+h),(b,at(l,b),grade(b)+h),
              (b,at(r,b),grade(b)+h),(a,at(r,a),grade(a)+h))


def raised(part,finish,line,lo,hi,h):
    xs=cuts(line)
    for a,b in zip(xs,xs[1:]):
        strip=[(a,at(line,a)+lo),(b,at(line,b)+lo),
               (b,at(line,b)+hi),(a,at(line,a)+hi)]
        # Trim each turnout strip independently at the host cut plane.
        ring=[]
        for i,q in enumerate(strip):
            p=strip[i-1]
            if (p[1]<=50)!=(q[1]<=50):
                ring.append(mix(p,q,(50-p[1])/(q[1]-p[1])))
            if q[1]<=50:
                ring.append(q)
        if len(ring)>=3:
            part.face(finish,*((x,y,grade(x)+h) for x,y in ring))


def quay(label,l,r):
    mass=Part(2,label+" lock wall")
    sill=Part(2,"Mid "+label+" coping")
    detail=Part(7,"Near "+label+" facing joints")
    xs=cuts(l,r)
    for a,b in zip(xs,xs[1:]):
        surface(mass,"Deck",l,r,a,b)
        for line,side in [(l,1),(r,-1)]:
            p=(a,at(line,a))
            q=(b,at(line,b))
            if side<0:
                p,q=q,p
            za,zb=grade(p[0]),grade(q[0])
            mass.face("Wall",(*p,BASE),(*q,BASE),(*q,zb),(*p,za))
            if abs(p[1])==50:
                continue
            t=(p[0],p[1]+side*.66)
            u=(q[0],q[1]+side*.66)
            sill.face("Coping",(*p,za+.15),(*q,zb+.15),(*u,zb+.15),(*t,za+.15))
            sill.face("Coping",(*p,za),(*q,zb),(*q,zb+.15),(*p,za+.15))
            sill.face("Wall",(*u,zb),(*t,za),(*t,za+.15),(*u,zb+.15))
            for h1,h2,col in ((-.65,0,"Anchor"),(-1.07,-.65,"Stain")):
                i,j=outward(p,q,.038)
                detail.face(col,(*i,za+h1),(*j,zb+h1),(*j,zb+h2),(*i,za+h2))
    for x,a,b in ((NW,r,l),(SE,l,r)):
        wall(mass,"Wall",(x,at(a,x)),(x,at(b,x)),BASE,grade(x))
    for part in (mass,sill,detail):
        part.finish()


def chambers():
    outlines=[]
    for name,axis,start,end,ids,levels,extra in LANES:
        boundaries=[[(NW,start[0]),(NW,start[1])]]+[GATES[i] for i in ids]+[
                    [(SE,end[0]),(SE,end[1])]]
        banks=[sorted([p[k] for p in boundaries]+add) for k,add in zip((0,-1),extra)]
        outlines.extend(banks)
        water=Part(1,f"{name} water w{axis}")
        for i,(p,q) in enumerate(zip(boundaries,boundaries[1:])):
            sides=[[v for v in line if p[k][0]<v[0]<q[k][0]]
                   for k,line in zip((0,-1),banks)]
            ring=[p[0],*sides[0],*q,*reversed(sides[1]),*reversed(p[1:])]
            colors=("High water","Forebay","North pool" if name=="NE" else "South pool",
                    "Forebay","Lower pound","Lake")
            water.face(colors[i],*((x,y,levels[i]) for x,y in ring))
        water.finish()
        for i,k in enumerate(ids):
            gate(k,levels[i],levels[i+1])
    a,b,c,d=outlines
    quay("SW",[(NW,-50),(SE,-50)],c)
    quay("Median",d,a)
    quay("NE",b,[(NW,50),(SE,50)])
    return c,d,a,b


def gate(key,high,low):
    # The unusual downstream-pointing final pair follows the actual way.
    root=Part(3,f"Mitre w{key}")
    cap=Part(3,f"Mid Tread and hinges w{key}")
    steel=Part(3,f"Near Bracing and handrail w{key}")
    z=high+1.06
    line=GATES[key]
    for p,q in zip(line,line[1:]):
        f,g=outward(p,q,.58)
        h,j=outward(p,q,-.58)
        wall(root,"Gate",f,g,low-.32,z)
        wall(root,"Iron",j,h,low-.32,z)
        root.face("Gunmetal",(*f,z),(*g,z),(*j,z),(*h,z))
        for sign in (-1,1):
            a,b=outward(p,q,.64*sign)
            if sign<0:
                a,b=b,a
            for k in range(7):
                t=k/7
                wall(steel,"Gunmetal",mix(a,b,t),mix(a,b,t+.011),low,z-.21)
            wall(cap,"Black",a,b,z-.21,z-.045)
            wall(cap,"Ochre",a,b,z-.045,z+.038)
            # Slender bars above the leaves keep the gate walkway open.
            wall(steel,"Rail",a,b,z+.82,z+.92)
            for k in range(9):
                t=k/9
                wall(steel,"Rail",mix(a,b,t),mix(a,b,t+.006),z,z+.85)
        for k in range(7):
            c,d=outward(p,q,.69)
            a,b=mix(c,d,k/7),mix(c,d,(k+1)/7)
            steel.face("Iron",(*a,low+.13),(*b,z-.36),(*b,z-.21),(*a,low+.28))
    for x,y in line:
        root.box("Iron",x-.83,x+.83,y-.47,y+.47,low-.27,z+.05,"Anchor")
        steel.box("Gunmetal",x-.41,x+.41,y-.35,y+.35,z+.05,z+.34,"Rail")
    for part in (root,cap,steel):
        part.finish()


def trackage():
    for way,line in TRACKS.items():
        rails=Part(4,f"Mid 1524 mm rack track w{way}")
        track=Part(4,f"Near Track bed w{way}")
        # Extend for clipping. Separate the coincident switch surfaces at the toe.
        lift=0
        if way==1201833019:
            line=[line[0],mix(*line,2)]
            lift=.009
        for offset in (-.762,.762):
            raised(rails,"Iron",line,offset-.127,offset+.127,.106+lift)
            raised(rails,"Rail",line,offset-.066,offset+.066,.15+lift)
        raised(rails,"Gunmetal",line,-.149,.149,.132+lift)
        raised(track,"Paving",line,-1.08,1.08,.031 if way!=1201833019 else .044)
        for offset in (-.36,.36):
            raised(track,"Anchor",line,offset-.037,offset+.037,.065+lift)
        rails.finish()
        track.finish()


def hip(part,finish,x,y,dx,dy,z,top):
    footprint=[(x+i*dx,y+j*dy,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    crest=[(x+i*(dx-dy),y,top) for i in (-1,1)]
    a,b,c,d=footprint
    part.face("Iron",d,c,b,a)
    part.face(finish,a,b,crest[1],crest[0])
    part.face(finish,b,c,crest[1])
    part.face(finish,c,d,crest[0],crest[1])
    part.face(finish,d,a,crest[0])


def control():
    # Central control house. The arch and rooflines are visual estimates.
    base=Part(5,"Control house and hip roof")
    gallery=Part(5,"Mid Arched passage and watch gallery")
    mullions=Part(5,"Near White sash bars and lintels")
    y=-.64
    for side in (-1,1):
        a,b=sorted((y+side*1.72,y+side*2.93))
        base.box("Porcelain",-7,7,a,b,28.50,34.08)
        gallery.box("Indigo",-7.035,7.035,a-.03,b+.03,28.50,29.02)
        for x in (-5.94,-3.27,2.12,4.79):
            p,q=(x,y+side*2.96),(x+1.12,y+side*2.96)
            wall(mullions,"Observation glass",*((q,p) if side>0 else (p,q)),31.55,33.05)
    arc=[(y+1.72*cos(i*pi/12),32.02+1.72*sin(i*pi/12)) for i in range(13)]
    for (v,z),(w,h) in zip(arc,arc[1:]):
        gallery.face("Anchor",(-7,v,z),(7,v,z),(7,w,h),(-7,w,h))
        for x in (-7,7):
            face=[(x,w,h),(x,v,z),(x,v,34.08),(x,w,34.08)]
            gallery.face("Porcelain",*(face if x>0 else reversed(face)))
    base.box("Porcelain",-7,7,y-2.93,y+2.93,34.08,36.02)
    base.box("Pearl",-7.73,7.73,y-3.87,y+3.87,36.02,36.52)
    base.box("Observation glass",-7.26,7.26,y-3.36,y+3.36,36.52,38.79)
    base.box("Porcelain",-8,8,y-4.12,y+4.12,38.79,39.12)
    hip(base,"Tile",0,y,8.28,4.29,39.12,41.31)
    base.box("Pearl",-2.34,2.34,y-1.35,y+1.35,40.58,41.39)
    hip(base,"Ridge",0,y,2.46,1.48,41.39,42.)
    for x in (-7.32,7.32):
        for i in range(6):
            v=y-3.31+i*1.315
            gallery.box("Pearl",x-.072,x+.072,v-.061,v+.061,36.52,38.79)
    for i in range(11):
        x=-7.16+i*1.432
        for side in (-1,1):
            v=y+side*3.39
            gallery.box("Pearl",x-.059,x+.059,v-.061,v+.061,36.52,38.79)
    for part in (base,gallery,mullions):
        part.finish()


def fixtures(banks):
    lamps=Part(6,"Mid High mast lighting")
    clusters=Part(6,"Near Cluster reflectors")
    for x in (-187,-129,-71,-13,45,103,152,215):
        for y in (-45.34,46.77):
            z=grade(x)
            lamps.box("Anchor",x-.43,x+.43,y-.42,y+.42,z,z+.64)
            lamps.box("Gunmetal",x-.124,x+.124,y-.124,y+.124,z+.64,z+12.58)
            lamps.box("Iron",x-1.18,x+1.18,y-.32,y+.32,z+11.72,z+11.88)
            for i in (-1,0,1):
                a=x+i*.88
                clusters.box("Porcelain",a-.26,a+.26,y-.34,y+.34,z+11.38,z+11.72)
            clusters.box("Ochre",x-.16,x+.16,y-.16,y+.16,z+12.58,z+12.82)
    lamps.finish()
    clusters.finish()
    bollards=Part(7,"Near Mooring bitts and fairleads")
    for x in range(-132,146,22):
        # Follow the actual quays, including the narrowing SW lane.
        for line,side in zip(banks,(-1,1,-1,1)):
            y=at(line,x)+side*.95
            assert all((y-at(line,x+dx))*side-.25>.66 for dx in (-.37,.37))
            z=grade(x)
            bollards.box("Black",x-.24,x+.24,y-.19,y+.19,z,z+.57)
            bollards.box("Ochre",x-.37,x+.37,y-.25,y+.25,z+.57,z+.71)
    bollards.finish()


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
    assert len(full)>90
    for tier,name in enumerate(("far","mid","near")):
        faces=[pts for pts,_,_,lod in triangles if lod<=tier]
        heights=[p[2] for pts in faces for p in pts]
        ratio=len(roof_cells(faces) & full)/len(full)
        print(name,len(faces),"triangles, height",max(heights),"roof",round(100*ratio,2),"%")
        assert ratio>=.65
        assert min(heights)==0 and abs(max(heights)-HEIGHT)<.001
        if tier==0:
            assert len(faces)<1000

        assert len(faces)<15000


def export(triangles):
    active()
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    mesh=bpy.data.meshes.new("Pedro Miguel | grouped finishes")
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
    banks=chambers()
    trackage()
    control()
    fixtures(banks)
    save_reopen()
    triangles=list(geometry())
    levels(triangles)
    export(triangles)


if __name__=="__main__":
    main()
