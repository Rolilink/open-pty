"""Author Los Andes · Línea 1 in Blender 5.3.1.
.venv-blender/bin/python -B models/skyline/andes.py
Plan © OpenStreetMap contributors, ODbL 1.0. Dated references in andes.md.
"""
from collections import Counter
from math import sin, cos, pi, asin
from pathlib import Path
import json
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "andes.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "Los Andes · Línea 1"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See andes.md"
# w533186421. Local x spans the tracks to NE and y runs along them to NW.
LAT, LON = 9.04919165, -79.50846525
ANGLE = asin(.519)
HEIGHT = 22.65
# (along, across), centred on station bounds, from Geofabrik Panama.
TRACKS = {
    -1: [(-54.02,-1.93),(-37.62,-2.07),(54.53,-2.10)],  # w1434636880
     1: [(-53.65,3.58),(39.15,3.56),(53.61,3.86)],       # w1434636883
}
# Sections of the rounded station outline. (along, west edge, east edge).
SECTIONS = [(-54.4,-1.93,.86),(-50.2,-8.87,8.4),(-43.6,-12.62,12.24),
            (-34.8,-13.79,13.79),(-12.2,-14.53,13.88),(0,-15.27,15.03),
            (11.9,-14.29,14.20),(29.8,-14.28,14.04),(40,-12.6,13.07),
            (49,-9,9.19),(54.55,-2.10,1.72)]
# The six stops along each sawtooth platform. Nodes n13120449168–179.
BAYS = {
    -1: [(-14.23,-25.95),(14.58,-25.71),(42.42,-25.54),(69.69,-25.03),
         (98.1,-25.54),(125.28,-25.43)],
     1: [(-42,23.45),(-14.76,23.76),(10,23.61),(39.89,23.49),
         (66.55,23.61),(95.12,23.71)]
}
# Perimeter of each bus shelter, from ways 533873216 and 533873217.
SHELTERS = {
    -1: [(24.92,-21.44),(30.54,-23.73),(52.58,-20.28),(57.92,-23.07),
         (80.04,-20.63),(85.72,-23.48),(108.72,-20.84),(113.98,-23.53),
         (136.09,-20.74),(137.26,-27),(113.99,-29.87),(109.1,-27.15),
         (86.42,-30.1),(81,-27.18),(58.89,-29.98),(54.06,-27.18),
         (31.53,-29.87),(25.07,-26.95),(4.13,-29.69),(-1.3,-27.11),
         (-24.56,-30.38),(-25.31,-23.93),(-2.33,-21.37),(3.57,-23.88)],
     1: [(106.05,28.3),(107.09,22.38),(83.38,19.15),(79.65,22.2),
         (56.32,18.9),(51.62,21.86),(30.64,19.75),(24.23,22.28),
         (.65,19.52),(-4.14,22.12),(-26.59,19.34),(-31.28,21.87),
         (-54.82,18.66),(-55.83,24.41),(-32.02,27.58),(-26.86,24.52),
         (-4.88,27.96),(.51,25.16),(24.34,28.04),(29.97,25.76),
         (50.6,28.2),(56.32,25.11),(77.5,28.33),(82.91,24.57)]
}
GROUPS = {"Paint": (.67, 0), "Glass": (.26, .14),
          "Concrete": (.84, 0), "Metal": (.38, .48)}
PALETTE = {
    "Porcelain": ("Paint","eeeae0"), "Ivory": ("Paint","d7d4c9"),
    "Sand": ("Paint","e9c990"), "Graphite": ("Paint","354450"),
    "Marine": ("Glass","406377"), "Slate": ("Glass","395b77"),
    "Sky": ("Glass","6488a0"), "Indigo": ("Glass","1d3247"),
    "Skylight": ("Glass","8cc1cb"), "Tactile": ("Paint","f0b83d"),
    "Metro": ("Paint","146599"),
    "Precast": ("Concrete","b6b6b1"), "Soffit": ("Concrete","86898a"),
    "Stone": ("Concrete","98968e"),
    "Aluminium": ("Metal","b6c1c6"), "Pearl": ("Metal","e0e4e4"),
    "Zinc": ("Metal","718797"), "Steel": ("Metal","4d626b"),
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
    scene["Survey"] = "w533186421 | L1 rail +12 | heights estimated"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "Ground centre | X east | Y north | Z up"
    for i,name in enumerate(("Piers and crossheads","Side platforms","Train shed",
                             "Mezzanine","Bridges and entrances","Zona Paga I","Zona Paga R"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (0,20,9)
                area.spaces.active.region_3d.view_distance = 165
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

    def prism(self, color, ring, bottom, top, cap=None, ground=False):
        assert bottom < top
        base = [(x,y,bottom) for x,y in ring]
        roof = [(x,y,top) for x,y in ring]
        if not ground:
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

    def beam(self, color, a,b,w,depth=None):
        """A rectangular member with its long axis between two joints."""
        p,q=Vector(a),Vector(b)
        direction=(q-p).normalized()
        axis=Vector((0,0,1)) if abs(direction.z)<.99 else Vector((0,1,0))
        r=direction.cross(axis).normalized()*w/2
        t=direction.cross(r).normalized()*(depth or w)/2
        corners=[-r-t,r-t,r+t,-r+t]
        self.join(color,[tuple(p+v) for v in corners],[tuple(q+v) for v in corners])

    def join(self,color,bottom,top):
        self.face(color,*reversed(bottom))
        self.face(color,*top)
        for i in range(len(top)):
            self.face(color,bottom[i-1],bottom[i],top[i],top[i-1])

    def slope(self,color,x1,x2,u,v,h,k,thick):
        base=[(x1,u,h),(x2,u,h),(x2,v,k),(x1,v,k)]
        if v<u:
            base.reverse()
        self.join(color,[(x,y,z-thick) for x,y,z in base],base)

    def post(self,color,x,y,r,z1,z2,n=8,ground=False):
        self.prism(color,[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n)) for i in range(n)],z1,z2,ground=ground)

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        verts = [(x*cos(ANGLE)-y*sin(ANGLE), x*sin(ANGLE)+y*cos(ANGLE), z)
                 for x,y,z in self.points]
        # Remove internal shared caps between contiguous solid flight sections.
        keep={}
        for i,face in enumerate(self.faces):
            key=tuple(sorted(face))
            if key in keep:
                prior=self.faces[keep.pop(key)]
                assert prior[0]==face[(face.index(prior[1])+1)%len(face)],self.name
            else:
                keep[key]=i
        mesh.from_pydata(verts,[],[self.faces[i] for i in keep.values()])
        for color in self.slots:
            mesh.materials.append(MATS[color])
        mesh.polygons.foreach_set("material_index",[self.index[i] for i in keep.values()])
        mesh.update()
        assert not mesh.validate(), self.name
        obj = bpy.data.objects.new(self.name,mesh)
        self.collection.objects.link(obj)


def cross_at(y, side):
    points=TRACKS[side]
    (a,x),(b,z)=points[:2] if y<=points[1][0] else points[1:]
    return x+(y-a)*(z-x)/(b-a)


def structure():
    # The pier pairs run parallel to the tracks inside the highway median.
    piers=Part(1,"Median pier pairs")
    seats=Part(1,"Guideway seats")
    knees=Part(1,"Mid Cantilever struts")
    for y in (-39,-13,13,39):
        for s in (-1,1):
            piers.post("Precast",.78,y+1.2*s,.88,0,9.43,6,ground=True)
            knees.post("Soffit",.78,y+1.2*s,1.01,0,.42,10)
            knees.beam("Precast",(.78,y+1.2*s,4.44),(.78+3.15*s,y+1.2*s,5.86),1.21,.68)
        piers.box("Soffit",-10.67,11.65,y-2.22,y+2.22,5.38,5.92)
        seats.box("Soffit",-10.5,11.58,y-1.47,y+1.47,9.43,10.4)
        for s in (-1,1):
            knees.beam("Precast",(.78,y,7.2),(.78+s*5.4,y,9.5),1.42,.81)
    piers.finish()
    seats.finish()
    knees.finish()
    mezz=Part(4,"Intermediate floor")
    mezz.box("Precast",-10.75,11.75,-43,43,5.92,6.50,"Stone")
    mezz.finish()
    girder=Part(1,"Mid Longitudinal bearing beams")
    for side in (-1,1):
        for (a,x),(b,z) in zip(TRACKS[side],TRACKS[side][1:]):
            left=max(-48,a)
            right=min(48,b)
            xi,xj=cross_at(left,side),cross_at(right,side)
            girder.prism("Precast",[(xi-.73,left),(xi+.73,left),(xj+.73,right),(xj-.73,right)],
                         9.61,10.39)
    girder.finish()


def platform(side):
    label="I" if side<0 else "R"
    deck=Part(2,"Platform "+label)
    lip=Part(2,"Mid "+label+" tactile paving and fascia")
    screens=Part(2,"Mid "+label+" wind screens")
    details=Part(2,"Near "+label+" louvers and glazing bars")
    edge=side*(10.65 if side<0 else 11.60)
    ys=[-46,TRACKS[side][1][0],46]
    # +1.80 m from the mapped rail centre leaves a 125 mm deck margin.
    def ribbon(offset):
        return [(cross_at(y,side)+side*offset,y) for y in ys]
    def mirrored(ring):
        return ring if side>0 else list(reversed(ring))
    deck.prism("Precast",mirrored([ribbon(1.8)[0],(edge,-46),(edge,46),
                                   *ribbon(1.8)[:0:-1]]),11.78,13,"Ivory")
    for a,b in ((1.82,2.05),(2.06,2.48)):
        lip.prism("Tactile" if a>2 else "Stone",mirrored(ribbon(a)[:1]+ribbon(b)+
                  ribbon(a)[:0:-1]),13,13.035)
    # Service panels set into the pale metal rainscreen.
    for y in (-36,-25,2,33):
        details.end("Steel",edge+.045*side,y,y+2.07,7.44,8.88)
        for k in range(7):
            z=7.52+k*.19
            details.end("Zinc",edge+.074*side,y,y+2.07,z,z+.073)
    # Side cladding, interrupted for the access bridges and stairs.
    def panel(part,color,x,w,a,b,z,h):
        part.box(color,min(x,x+side*w),max(x,x+side*w),a,b,z,h)
    panel(deck,"Stone",edge,-.35,-43,42,10.4,11.78)
    for a,b in [(-42,11.8),(29.8,42)]:
        panel(screens,"Soffit",edge,-.36,a,b,6.50,10.40)
        for y in range(int(a)+1,int(b),4):
            details.end("Precast",edge+side*.025,y,y+.08,6.5,10.4)
    panel(lip,"Graphite",edge,-.25,-43,42,12.28,12.77)
    for a,b in [(-42,-16),(-9,42)]:
        panel(screens,"Zinc",edge,-.23,a,b,15.54,16.98)
        panel(screens,"Sky",edge,-.12,a,b,13,13.93)
        for i in range(6):
            z=15.69+.212*i
            details.end("Steel",edge+.04*side,a,b,z,z+.089)
            details.end("Steel",edge-.26*side,a,b,z,z+.089)
        for k in range(0,int(b-a)+1,3):
            y=a+k
            panel(details,"Pearl",edge-.12*side,.17,y-.065,y+.065,13,17.1)
    for y in (-39,-13,13,39):
        panel(lip,"Precast",edge,-1.25,y-.95,y+.95,6.50,11.78)
        # Outer seat raises the platform above the guideway crosshead.
        panel(lip,"Soffit",side*6.65,-1.26,y-.82,y+.82,10.4,11.78)
    deck.finish()
    lip.finish()
    screens.finish()
    details.finish()


def arch(y):
    for a,b in zip(SECTIONS,SECTIONS[1:]):
        if a[0]<=y<=b[0]:
            f=(y-a[0])/(b[0]-a[0])
            left,right=[a[i]+(b[i]-a[i])*f for i in (1,2)]
            return [((left+right)/2+t*(right-left)/2,y,
                     HEIGHT-4.2*max(0,(abs(t)-.18)/.82)**1.65*((right-left)/30)**1.7)
                    for t in (-1,-.72,-.46,-.18,.18,.46,.72,1)]
    raise ValueError(y)


def lower(p,h):
    return (p[0],p[1],p[2]-h)


def train_shed():
    roof=Part(3,"Vault with daylight strip")
    rows=[arch(y) for y,_,_ in SECTIONS]
    for a,b in zip(rows,rows[1:]):
        for i in range(len(a)-1):
            quad=[a[i],a[i+1],b[i+1],b[i]]
            roof.face("Skylight" if i==3 else "Aluminium",*quad)
            roof.face("Sky" if i==3 else "Ivory",*(lower(p,.26) for p in reversed(quad)))
        for i in (0,-1):
            p,q=(b[i],a[i]) if i==0 else (a[i],b[i])
            roof.face("Steel",lower(p,.26),lower(q,.26),q,p)
    for row in (rows[0],rows[-1][::-1]):
        for a,b in zip(row,row[1:]):
            roof.face("Steel",lower(a,.26),lower(b,.26),b,a)
    roof.finish()

    posts=Part(3,"Portal columns")
    ribs=Part(3,"Mid Barrel ribs and splayed posts")
    web=Part(3,"Near Triangular steel webs")
    seams=Part(3,"Near Roof seams and skylight glazing bars")
    # Repeated ribs support two lower chords and a raised strip of roof lights.
    for y in range(-40,41,10):
        row=arch(y)
        for a,b in zip(row,row[1:]):
            ribs.beam("Pearl",lower(a,.47),lower(b,.47),.24,.4)
            web.beam("Zinc",lower(a,1.27),lower(b,1.27),.12)
            mid=tuple((x+z)/2 for x,z in zip(a,b))
            for p in (a,b):
                web.beam("Aluminium",lower(p,.45),lower(mid,1.27),.095)
        for s in (-1,1):
            x=-10.03 if s<0 else 10.98
            if abs(y)==30:
                posts.box("Aluminium",x-.19,x+.19,y-.19,y+.19,13,19.72)
            else:
                ribs.post("Aluminium",x,y,.22,13,17.24,8)
            for j in ((0,2) if s<0 else (-1,-3)):
                ribs.beam("Pearl",(x,y,16.72),lower(row[j],.50),.24)
    for a,b in zip(rows,rows[1:]):
        for i in (0,1,2,3,4,5,6,7):
            seams.beam("Steel" if i in (0,3,4,7) else "Pearl",
                       lower(a[i],.049),lower(b[i],.049),.12,.094)
    for y in range(-52,53,2):
        a,b=arch(y)[3:5]
        seams.beam("Zinc",lower(a,.041),lower(b,.041),.097,.08)
    posts.finish()
    ribs.finish()
    web.finish()
    seams.finish()



def steps(part,x1,x2,y,sign,z,run,rise,count=13):
    for i in range(count):
        a=y+sign*run*i/count
        b=y+sign*run*(i+1)/count
        level=z-rise*i/count
        part.box("Precast",x1,x2,min(a,b),max(a,b),max(0,level-rise/count-.03),level,"Ivory")


def gallery(side):
    tag="West" if side<0 else "East"
    x1,x2=(-14.02,-10.5) if side<0 else (11.41,14)
    outside=x1 if side<0 else x2

    floor=Part(4,"Mid "+tag+" gallery stringers")
    panes=Part(4,"Near "+tag+" corridor glazing")
    flights=Part(4,"Near "+tag+" transfer treads")
    # The upstairs landing projects from the platform at the screen opening.
    for i,(a,b,h,k) in enumerate([(-16,-9,13,13),(-9,-3.6,13,10+5/6),
                                 (-3.6,-1.8,10+5/6,10+5/6),(-1.8,3.6,10+5/6,8+2/3),
                                 (3.6,5.4,8+2/3,8+2/3),(5.4,10.8,8+2/3,6.5),
                                 (10.8,12.1,6.5,6.5)]):
        if h!=k:
            steps(flights,x1+.15,x2-.15,a,1,h,b-a,h-k)
        floor.slope("Precast",x1,x2,a,b,h,k,.47)
        floor.slope("Aluminium",x1-.08,x2+.08,a,b,h+3.18,k+3.18,.21)
        for x in (x1,x2):
            if i==0 and x!=outside:
                continue
            for shade,lo,hi in [("Graphite",0,.51),("Stone",.51,1.21),
                                ("Marine",1.21,2.77),("Aluminium",2.77,3.05)]:
                p=[(x,a,h+lo),(x,b,k+lo),(x,b,k+hi),(x,a,h+hi)]
                floor.face(shade,*(p if x==x2 else p[::-1]))
        for j in range(4):
            t=j/4
            y=a+t*(b-a)
            height=h+(k-h)*t
            panes.box("Pearl",outside-.053,outside+.053,y-.05,y+.05,height+1.12,height+2.94)
        panes.beam("Pearl",(outside,a,h+.94),(outside,b,k+.94),.1)
    # Projecting gallery seats spring off the side wall, above the road.
    for y,h in [(-13,13),(-2.5,10+5/6),(4.5,8+2/3)]:
        floor.box("Soffit",x1-.15,x2+.15,y-.41,y+.41,h-.98,h-.47)
        for f in (.22,.78):
            x=x1+f*(x2-x1)
            floor.post("Precast",x,y,.265,6.51,h-.94,8)
        floor.box("Precast",x1-.21,x2+.21,y-.57,y+.57,5.83,6.51)
    # Open the corridor into the side platform. A window closes the upper end.
    floor.face("Marine",(x1,-16,13),(x2,-16,13),(x2,-16,15.98),(x1,-16,15.98))
    floor.finish()
    panes.finish()
    flights.finish()


def wayfinding(side,label,x):
    sign=Part(5,"Near "+label+" Los Andes nameplate")
    sign.box("Metro",min(x,x+side*.18),max(x,x+side*.18),17.55,24.05,8.70,9.72)
    # Letter strokes in 4 by 6 cells, joined by their centre lines.
    glyphs={
        "L":[[(0,6),(0,0),(4,0)]],
        "O":[[(0,0),(0,6),(4,6),(4,0),(0,0)]],
        "S":[[(4,6),(0,6),(0,3),(4,3),(4,0),(0,0)]],
        "A":[[(0,0),(0,5),(1,6),(3,6),(4,5),(4,0)],[(0,3),(4,3)]],
        "N":[[(0,0),(0,6),(4,0),(4,6)]],
        "D":[[(0,0),(0,6),(3,6),(4,5),(4,1),(3,0),(0,0)]],
        "E":[[(4,6),(0,6),(0,0),(4,0)],[(0,3),(3,3)]],
    }
    for index,ch in enumerate("LOS ANDES"):
        for line in glyphs.get(ch,[]):
            for (a,b),(c,d) in zip(line,line[1:]):
                dx,dy=Vector((c-a,d-b)).normalized()*.36
                ring=[(a-dx+dy,b-dy-dx),(c+dx+dy,d+dy-dx),
                      (c+dx-dy,d+dy+dx),(a-dx-dy,b-dy+dx)]
                sign.face("Porcelain",*((x+.196*side,20.8+(index*6+u-26)*.109*side,
                                        8.88+v*.109) for u,v in ring))
    sign.finish()



def bridge(side):
    west=side<0
    label="West" if west else "East"
    a,b=(12.02,29.72) if west else (11.76,29.8)
    start=b if west else a
    d=1 if west else -1
    x=-34.52 if west else 33.25
    x1,x2=(-37.84,-10.7) if west else (11.68,36.92)
    core=Part(5,label+" transfer bridge")
    core.box("Precast",x1,x2,a,b,5.92,6.5,"Ivory")
    core.box("Aluminium",x1,x2,a-.12,b+.12,9.83,10.19)
    core.box("Precast",x-1.28,x+1.28,20,22.8,0,5.92)
    windows=Part(5,"Mid "+label+" transfer windows")
    frames=Part(5,"Near "+label+" clerestory")
    for y in (a,b):
        # The stair approach and descending gallery enter the same wall on R.
        p0,p1=x1,x2
        if y==a:
            if west:
                p1=-14.08
            else:
                p0=14.08
        openings=((p0,x-2.68),(x+2.68,p1)) if y==start else ((p0,p1),)
        for p,q in openings:
            if q<=p:
                continue
            windows.box("Stone",p,q,y-.11,y+.11,6.50,7.58)
            windows.box("Slate",p,q,y-.08,y+.08,7.58,8.81)
            windows.box("Zinc",p,q,y-.11,y+.11,8.81,9.83)
            for j in range(1,int((q-p)/1.6)+1):
                u=p+j*1.6
                frames.box("Aluminium",u-.049,u+.049,y-.129,y+.129,7.54,9.85)
            frames.box("Pearl",p,q,y-.15,y+.15,8.78,8.88)
    for v in ((x1+.12,) if west else (x2-.12,)):
        core.box("Sky",v-.10,v+.10,a,b,6.5,9.83)
        windows.box("Stone",v-.12,v+.12,a,b,6.5,7.44)
        for j in range(1,11):
            y=a+j*1.60
            frames.box("Aluminium",v-.15,v+.15,y-.045,y+.045,7.45,9.83)
        for j in range(5):
            z=8.75+j*.21
            frames.box("Steel",v-.17,v+.17,a,b,z,z+.095)
    for j in range(1,12):
        y=a+j*1.47
        frames.box("Zinc",x1,x2,y-.044,y+.044,10.19,10.28)
    windows.finish()
    frames.finish()
    stair=Part(5,"Mid "+label+" street stairs")
    slats=Part(5,"Near "+label+" stair treads")
    trim=Part(5,"Near "+label+" double handrails")
    archway=Part(5,"Mid "+label+" ochre barrel cover")
    # A simplified station name on each outward-facing clerestory.
    wayfinding(side,label, x1 if west else x2)
    # Three flights and two level rest platforms to the street.
    def cover(y,h):
        return [(x+2.77*cos(i*pi/8),y,h+2.59+1.21*sin(i*pi/8)) for i in range(9)]
    for j in range(5):
        flight=j%2==0
        run=5.4 if flight else 1.8
        y=start+d*(j//2*7.2+(5.4 if not flight else 0))
        h=6.5*(1-(j+1)//2/3)
        k=h-(6.5/3 if flight else 0)
        k=max(0,k)
        end=y+d*run
        if flight:
            steps(slats,x-2.47,x+2.47,y,d,h,run,h-k)
        if j==4:
            # End the slab at grade with a tapered last edge.
            stair.slope("Precast",x-2.51,x+2.51,y,end-d*1.1,h,.44,.44)
            stair.box("Precast",x-2.51,x+2.51,min(end,end-d*1.1),max(end,end-d*1.1),0,.115)
        else:
            stair.slope("Precast",x-2.51,x+2.51,y,end,h,k,.44)
        if not flight:
            stair.post("Precast",x,y+.9*d,.51,0,h-.44)
        for off in (-2.47,0,2.47):
            if off:
                stair.slope("Stone",x+off-.085,x+off+.085,y,end,h+.62,k+.62,.62)
            for height in (.85,1.08):
                trim.beam("Steel",(x+off,y,h+height),(x+off,end,k+height),.067)
            for t in ((0,.33,.66) if flight else (0,)):
                at=y+(end-y)*t
                z=h+(k-h)*t
                trim.box("Steel",x+off-.047,x+off+.047,at-.045,at+.045,z,z+1.1)
        r1,r2=cover(y,h),cover(end,k)
        for m in range(8):
            p=[r1[m],r2[m],r2[m+1],r1[m+1]]
            if d<0:
                p=p[::-1]
            (core if m in (3,4) else archway).face("Sand",*p)
            archway.face("Ivory",*(lower(w,.095) for w in reversed(p)))
            trim.beam("Zinc",r1[m],r1[m+1],.1)
            if j==4:
                trim.beam("Zinc",r2[m],r2[m+1],.13)
        for sign in (-1,1):
            v=x+2.47*sign
            stair.beam("Zinc",(v,y,h+.62),(x+sign*2.75,y,h+2.57),.13)
            if j==4:
                stair.beam("Zinc",(v,end,.62),(x+sign*2.75,end,2.57),.13)
    toe=start+d*19.8
    limit=51.94 if west else -11.51
    stair.box("Stone",x-2.74,x+2.74,min(toe,limit),max(toe,limit),0,.085)
    trim.box("Tactile",x-2.46,x+2.46,min(toe+d*.24,toe+d*.76),
             max(toe+d*.24,toe+d*.76),.085,.099)
    stair.finish()
    slats.finish()
    trim.finish()
    archway.finish()
    core.finish()


def zona_paga(side):
    group=6 if side<0 else 7
    name="Zona Paga "+("I" if side<0 else "R")
    shell=Part(group,name+" sawtooth canopy")
    rim=[(v,u) for u,v in SHELTERS[side]]
    shell.face("Zinc",*((v,u,4.53) for v,u in rim))
    shell.face("Steel",*((v,u,4.18) for v,u in reversed(rim)))

    legs=Part(group,"Mid "+name+" gate frames")
    blades=Part(group,"Near "+name+" slatted screens")
    for i,(x,y) in enumerate(rim):
        p,q=rim[i-1]
        legs.face("Steel",(p,q,4.18),(x,y,4.18),(x,y,4.53),(p,q,4.53))
    for u,v in BAYS[side]:
        for dy in (-8.5,0,8.5):
            x=v+dy*.12
            if dy:
                legs.box("Steel",x-.16,x+.16,u+dy-.16,u+dy+.16,0,4.18)
            else:
                shell.prism("Steel",[(v-.2,u+1.83),(v+.2,u+1.83),(v,u+2.22)],0,4.18,ground=True)
            at=u+(dy or 2)
            legs.box("Aluminium",x-2.55,x+2.55,at-.13,at+.13,3.91,4.18)
        # Keep the marked stop clear between the two frame assemblies.
        for p,q in [(-9,-5.45),(-3,3),(5.45,9)]:
            x1,x2=v+side*1.55+p*.12,v+side*1.55+q*.12
            for z in (.27,2.37,2.66,2.95,3.24,3.53):
                panel=[(x1,u+p,z),(x2,u+q,z),(x2,u+q,z+.14),(x1,u+p,z+.14)]
                blades.face("Steel",*panel)
                blades.face("Steel",*((x+.06,y,h) for x,y,h in reversed(panel)))
            for t in (0,.5,1):
                r=x1+(x2-x1)*t
                y=u+p+(q-p)*t
                blades.box("Zinc",r-.055,r+.055,y-.055,y+.055,0,4.18)
        legs.box("Metro",v-.91,v+.91,u+1.81,u+2.19,3.15,3.91)
    shell.finish()
    legs.finish()
    blades.finish()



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
    """Sample the union of upward station roof faces on a 0.5 m grid."""
    cells=set()
    for a,b,c in faces:
        if min(a[2],b[2],c[2])<17.8:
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
        assert min(heights)==0 and abs(max(heights)-HEIGHT)<.001
        if tier==0:
            assert len(faces)<1000
        assert len(faces)<22500


def export(triangles):
    active()
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    mesh=bpy.data.meshes.new("Los Andes | grouped finishes")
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
    structure()
    train_shed()
    for side in (-1,1):
        platform(side)
        gallery(side)
        bridge(side)
        zona_paga(side)
    save_reopen()
    triangles=list(geometry())
    levels(triangles)
    export(triangles)


if __name__=="__main__":
    main()
