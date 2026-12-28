"""Author P.H. Rivage in Blender 5.3.1.
.venv-blender/bin/python -B models/skyline/rivage.py
Plan © OpenStreetMap contributors, ODbL 1.0. Dated references in rivage.md.
"""
from collections import Counter
from math import sin, cos, dist
from pathlib import Path
import json
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "rivage.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "P.H. Rivage"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See rivage.sources.json"
# Local +X points to Avenida Balboa, +Y along it toward Calle 33.
LAT, LON = 8.96730275, -79.5337388
ANGLE = -.516
HEIGHT = 233.0
DECK, PITCH = 26.88, 3.12
STEP, SHOULDER, ROOF = [DECK+n*PITCH for n in (34,53,62)]
# Projected w1571457448 and w1571457449. Keep the shared edge once.
PLINTH = [(-40.32,-12.95),(9.28,-12.95),(9.43,12.95),(-40.18,12.95)]
RIM = [(9.28,-12.95),(40.18,-12.95),(40.32,12.95),(9.43,12.95)]

GROUPS = {"Paint": (.67, 0), "Glass": (.26, .14),
          "Concrete": (.84, 0), "Metal": (.38, .48)}
PALETTE = {
    "Chalk": ("Paint","f1eee4"), "Pearl": ("Paint","dcded9"),
    "Mist": ("Paint","c5cdd1"), "Parchment": ("Paint","d4caba"),
    "Leaf": ("Paint","476e54"), "Sage": ("Paint","749363"),
    "Teal": ("Glass","38626b"), "Reflection": ("Glass","577980"),
    "Cobalt": ("Glass","405c71"), "Dusk": ("Glass","304555"),
    "Rain": ("Glass","77929e"), "Sky": ("Glass","98b0b2"),
    "Shadow": ("Glass","182b3d"), "Smoke": ("Glass","344450"),
    "Paving": ("Concrete","c6bdb0"), "Kerb": ("Concrete","aaa599"),
    "Shell": ("Concrete","ced0c8"), "Soffit": ("Concrete","939b9b"),
    "Recess": ("Concrete","3d464a"), "Granite": ("Concrete","61717a"),
    "Silver": ("Metal","b2c4c8"), "Nickel": ("Metal","84989f"),
    "Pewter": ("Metal","556771"), "Champagne": ("Metal","b1966e"),
    "Cap": ("Metal","e4e7e3"), "Graphite": ("Metal","384852"),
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
    scene["Survey"] = "w146809911 | w1571457449 70 levels 233 m | w1571457448 8 levels"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "Ground centre | X east | Y north | Z up"
    for i,name in enumerate(("Balboa frontage","Podium","Apartments","Loggias",
                             "Window walls","Transition frames","Crown"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (17,-10,114)
                area.spaces.active.region_3d.view_distance = 286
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


def beam(part,finish,start,end,width):
    """Rectangular steelwork with a constant square cross-section."""
    a,b=Vector(start),Vector(end)
    axis=(b-a).normalized()
    u=axis.cross(Vector((0,0,1)))
    if u.length<.01:
        u=axis.cross(Vector((0,1,0)))
    u.normalize()
    v=axis.cross(u)
    corners=[(i*u+j*v)*(width/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    base=[tuple(a+p) for p in corners]
    top=[tuple(b+p) for p in corners]
    part.face(finish,*reversed(base))
    part.face(finish,*top)
    for i in range(4):
        part.face(finish,base[i-1],base[i],top[i],top[i-1])


def long_face(part,color,side,x1,x2,y,z1,z2):
    p,q=(x1,y*side),(x2,y*side)
    wall(part,color,*( (q,p) if side>0 else (p,q) ),z1,z2)


def section(upper):
    # Mirrored side loggias and the separate, deeper seaward balcony.
    if upper:
        half=[(10.06,-9.18),(14.92,-9.18),(14.92,-11.28),
              (19.38,-11.28),(19.38,-12.38)]
        corner=[(33.40,-10.65),(36.34,-8.1)]
    else:
        half=[(10.06,-11.76),(13.62,-11.76),(13.62,-12.38)]
        corner=[(35.68,-12.38),(39.91,-8.1)]
    half.extend([(23.68,-12.38),(23.68,-10.44),(32.06,-10.44),
                 (32.06,-12.38),*corner,(37.80,-8.1)])
    # The upper corner meets the balcony return from inland.
    return half+[(x,-y) for x,y in reversed(half)]


def residential():
    # The 70 levels include the eight base levels. Upper stage in crown().
    for first,last,upper in ((0,34,False),(34,53,True)):
        a,b=DECK+first*PITCH,DECK+last*PITCH
        stage="shoulder" if upper else "lower"
        ring=section(upper)
        mass=Part(3,"Residential "+stage)
        mass.face("Shell",*((x,y,b) for x,y in ring))
        if upper:
            mass.face("Soffit",*((x,y,a) for x,y in reversed(ring)))
        for k,(p,q) in edges(ring):
            x=(p[0]+q[0])/2
            color="Pearl"
            if x>37.5 or abs(p[1])==abs(q[1])==10.44:
                color="Shadow"
            elif x>32.1:
                color="Teal"
            elif abs(p[1])==abs(q[1])==12.38:
                color="Reflection"
            elif upper and abs(p[1])==abs(q[1])==11.28:
                color="Cobalt"
            elif x==10.06:
                color="Mist"
            wall(mass,color,p,q,a,b)
        # Deep, continuous white piers on either side of each side loggia.
        for side in (-1,1):
            for x,width in ((23.35,.70),(31.76,.75)):
                mass.box("Chalk",x,x+width,*sorted((side*10.40,side*12.89)),a,b)
            for x in ((19.35,) if upper else (13.6,18.54)):
                long_face(mass,"Chalk",side,x,x+.58,12.56,a,b)
        mass.box("Pearl",37.78,40.13,-.32,.32,a,b)
        for side in (-1,1):
            mass.box("Chalk",39.84,40.21,*sorted((side*7.80,side*8.22)),a,b)
        if upper:
            mass.box("Pearl",36.24,40.17,-8.24,8.24,b-.47,b+.04,"Shell")
        mass.finish()
        bands=Part(5,"Mid White floor bands "+stage)
        trim=Part(5,"Near Glazing grid "+stage)
        windows=Part(5,"Near Window shades "+stage)
        rear=Part(5,"Mid Inland spine "+stage)
        for y in (-7.04,-1.94,1.94,7.04):
            wall(rear,"Dusk",(9.99,y+.87),(9.99,y-.87),a,b)
        for i in range(first,last):
            z=DECK+i*PITCH
            wall(rear,"Pearl",(9.93,8.02),(9.93,-8.02),z,z+.82)
            for side in (-1,1):
                x1=19.36 if upper else 13.65
                long_face(bands,"Chalk",side,x1,23.32,12.51,z,z+.69)
                long_face(trim,"Silver",side,x1,23.32,12.48,z+1.96,z+2.04)
                if upper:
                    long_face(bands,"Pearl",side,14.95,19.33,11.34,z,z+.42)
                    long_face(windows,"Dusk",side,11.55,12.86,9.26,z+.65,z+2.44)
                else:
                    long_face(windows,"Smoke",side,11.02,12.28,11.82,z+.67,z+2.49)
                if i%5!=1:
                    j=(i*7+side*3)%(3 if upper else 7)
                    x=x1+.07+j*1.32
                    long_face(windows,("Sky","Dusk","Teal","Cobalt","Rain")[i%5],
                              side,x,x+1.19,12.409,z+.72,z+3.08)
        for side in (-1,1):
            # Enclose the short returns where the stepped corner pulls away
            # from the projecting bay balconies.
            if upper:
                long_face(bands,"Cobalt",side,36.31,37.81,8.16,a,b-.48)
                for i in range(first,last):
                    z=DECK+i*PITCH
                    long_face(bands,"Pearl",side,36.34,40.11,8.24,z,z+.38)
                    long_face(bands,"Cobalt",side,37.81,40.07,8.10,z+.38,z+1.32)
                    long_face(trim,"Cap",side,37.81,40.07,8.10,z+1.32,z+1.42)
                for x in (36.45,37.75):
                    long_face(trim,"Silver",side,x-.08,x+.08,8.21,a,b-.48)
            for j in range(1,3 if upper else 7):
                x=(19.36 if upper else 13.65)+1.32*j
                long_face(trim,"Silver",side,x-.05,x+.05,12.46,a,b)
            # Wrap corner glass round the diagonal facet on both shoulders.
            p,q=((33.40,-10.65),(36.34,-8.1)) if upper else ((35.68,-12.38),(39.91,-8.1))
            if side>0:
                p,q=(q[0],-q[1]),(p[0],-p[1])
            for j in range(5):
                u,v=outward(p,q,.08)
                wall(trim,"Silver",mix(u,v,j*.2),mix(u,v,j*.2+.022),a,b)
            u,v=outward(p,q,.135)
            for i in range(first,last):
                z=DECK+i*PITCH
                wall(bands,"Chalk",u,v,z,z+.36)
                if not upper:
                    long_face(bands,"Pearl",side,32.54,35.69,12.5,z,z+.36)
            wall(bands,"Chalk",u,mix(u,v,.075),a,b)
        for part in (bands,trim,windows,rear):
            part.finish()
        for j in range(first,last,10):
            loggias(j,min(last,j+10))


def loggias(start,end):
    # Actual open-air recesses, split into editable ranges of levels.
    slabs=Part(4,f"Mid Balcony slabs {start+9} to {end+8}")
    rails=Part(4,f"Mid Balcony guards {start+9} to {end+8}")
    detail=Part(4,f"Near Balcony rails {start+9} to {end+8}")
    a,b=DECK+start*PITCH,DECK+end*PITCH
    for p,q,depth in [((40.15,-8.04),(40.15,8.04),2.34),
                      ((24.07,-12.82),(31.74,-12.82),2.37),
                      ((31.74,12.82),(24.07,12.82),2.37)]:
        r,t=outward(p,q,-depth)
        u,v=outward(p,q,-.08)
        sea=p[0]==q[0]
        n=10 if sea else 5
        for j in range(1,n):
            k,l=outward(r,t,.055)
            wall(detail,"Nickel",mix(k,l,(j-.038)/n),mix(k,l,(j+.038)/n),a,b)
        for i in range(start,end):
            z=DECK+i*PITCH
            wall(slabs,"Pearl" if sea else "Chalk",p,q,z,z+.38)
            slabs.face("Soffit",(*q,z),(*p,z),(*r,z),(*t,z))
            slabs.face("Shell",(*p,z+.38),(*q,z+.38),(*t,z+.38),(*r,z+.38))
            glass="Cobalt" if sea else "Mist"
            wall(rails,glass,u,v,z+.38,z+1.32)
            wall(detail,"Smoke",*outward(v,u,.045),z+.38,z+1.32)
            wall(detail,"Nickel",*outward(r,t,.072),z+2.81,z+2.93)
            wall(detail,"Silver",u,v,z+1.32,z+1.42)
            for j in range(1,n,2):
                c,d=outward(u,v,.037)
                wall(detail,"Silver",mix(c,d,(j-.025)/n),mix(c,d,(j+.025)/n),z+.39,z+1.31)
            if i%4!=1:
                j=(i*3)% (n-1)
                c,d=outward(r,t,.027)
                wall(detail,"Teal" if sea else "Dusk",mix(c,d,j/n),mix(c,d,(j+1)/n),z+.42,z+3.09)
    for part in (slabs,rails,detail):
        part.finish()


def transitions():
    # The two changes of section read as open steel frames from the bay.
    ribs=Part(6,"Paired diagonal outriggers")
    struts=Part(6,"Mid Shoulder crossbars")
    seams=Part(6,"Near Frame plates")
    for side in (-1,1):
        for x,y in ((35.66,12.46),(39.96,8.15)):
            apex=(32.74,12.41*side,STEP+9.1)
            foot=(x,y*side,STEP)
            beam(ribs,"Chalk",foot,apex,.39)
            for t in (.31,.64):
                ref=mix(foot,apex,t)
                beam(struts,"Cap",ref,(32.31,10.83*side,ref[2]),.20)
        beam(ribs,"Pearl",(13.53,12.34*side,STEP),(14.98,11.22*side,STEP+7.2),.35)
        peak=(23.98,12.77*side,SHOULDER+8.66)
        for base in [(14.88,11.36*side,SHOULDER),(32.4,12.76*side,SHOULDER)]:
            beam(ribs,"Cap",base,peak,.43)
            point=mix(base,peak,.34)
            beam(struts,"Cap",point,(23.98,12.77*side,point[2]),.31)
        beam(struts,"Cap",(23.98,12.77*side,SHOULDER),peak,.39)
        a=(40.06,8.1*side,SHOULDER)
        b=(36.77,9.2*side,SHOULDER+8.66)
        beam(ribs,"Chalk",a,b,.43)
        beam(ribs,"Chalk",peak,b,.43)
        for z in (SHOULDER+2.93,SHOULDER+5.95):
            t=(z-SHOULDER)/8.66
            beam(struts,"Cap",mix((32.4,12.76*side,SHOULDER),peak,t),
                 mix(a,b,t),.26)
        for p in (a,b,peak):
            x,y,z=p
            seams.box("Silver",x-.3,x+.3,y-.29,y+.29,z-.32,z+.32)
    for side in (-1,1):
        for p,q in [((32.4,12.76*side,SHOULDER),(40.06,8.1*side,SHOULDER)),
                    ((14.88,11.36*side,SHOULDER),(32.4,12.76*side,SHOULDER))]:
            beam(struts,"Cap",p,q,.39)
    for z in (SHOULDER+2.93,SHOULDER+5.95):
        x=40.06-3.29*(z-SHOULDER)/8.66
        beam(struts,"Chalk",(x,-8.62,z),(x,8.62,z),.27)
    for part in (ribs,struts,seams):
        part.finish()


def crown():
    core=Part(7,"High white spine")
    crown=Part(7,"Penthouse and open roof frame")
    screens=Part(7,"Mid Upper glazed bands")
    panes=Part(7,"Near Penthouse frames")
    # The service blade stands proud of the glass and climbs above the roof.
    core.box("Pearl",12.4,21.15,-9.05,9.05,SHOULDER,ROOF+7.1,"Shell")
    core.box("Chalk",15.13,21.45,-9.33,9.33,SHOULDER,HEIGHT,"Cap")
    crown.box("Dusk",21.15,36.44,-8.76,8.76,SHOULDER,ROOF,"Granite")
    crown.box("Pewter",36.4,36.73,-.40,.40,SHOULDER,ROOF)
    for side in (-1,1):
        sy=lambda a,b: sorted((side*a,side*b))
        core.box("Chalk",21.37,25.87,*sy(8.64,9.40),SHOULDER,ROOF+.95)
        crown.box("Silver",35.84,36.60,*sy(8.54,8.94),SHOULDER,ROOF+.12)
        for i in range(9):
            z=SHOULDER+i*PITCH
            y=side*5.84
            wall(screens,"Dusk",(12.33,y+.66),(12.33,y-.66),z+.88,z+2.62)
            for x in (17.71,22.01,23.85):
                y=9.39 if x<21 else 9.47
                long_face(screens,"Smoke",side,x,x+1.22,y,z+.73,z+2.95)
                long_face(panes,"Nickel",side,x,x+1.22,y+.038,z+1.72,z+1.83)
            long_face(screens,"Pearl",side,25.89,35.87,8.89,z,z+.57)
            if i%3!=0:
                long_face(panes,"Cobalt",side,28.65,33.42,8.79,z+.58,z+2.97)
        for x in (27.53,29.2,30.87,32.54,34.21):
            long_face(panes,"Silver",side,x,x+.11,8.83,SHOULDER,ROOF)
        long_face(panes,"Pewter",side,19.32,20.17,9.41,ROOF+9.62,ROOF+10.61)
    for i in range(9):
        z=SHOULDER+i*PITCH
        wall(screens,"Nickel",(36.57,-8.57),(36.57,8.57),z,z+.55)
        wall(panes,"Graphite",(36.54,-8.57),(36.54,8.57),z+.55,z+.7)
    for j in range(-5,6):
        y=j*1.48
        wall(panes,"Pewter",(36.51,y-.046),(36.51,y+.046),SHOULDER,ROOF)
    # Open triangular trusses above the penthouse. Keep their edges at far.
    for side in (-1,1):
        apex=(29.45,side*1.16,HEIGHT-.41)
        eave=(35.98,side*8.51,ROOF+.12)
        beam(crown,"Silver",eave,apex,.48)
        beam(crown,"Cap",(21.34,side*8.91,HEIGHT-.61),apex,.41)
        beam(crown,"Chalk",(21.34,side*8.91,ROOF+.39),apex,.43)
        for t in (.33,.67):
            x,y,z=mix(eave,apex,t)
            beam(screens,"Graphite",(23.15,y,z),(x,y,z),.31)
            beam(screens,"Silver",(x,y,ROOF),(x,y,z),.28)
    beam(crown,"Cap",(29.45,-1.16,HEIGHT-.41),(29.45,1.16,HEIGHT-.41),.46)
    for i in range(3):
        x=22.45+i*3.57
        screens.box("Soffit",x,x+2.74,-4.48,4.48,ROOF,ROOF+2.4,"Pewter")
        for j in range(4):
            z=ROOF+.52+j*.47
            wall(panes,"Silver",(x+2.78,-4.31),(x+2.78,4.31),z,z+.17)
    for part in (core,crown,screens,panes):
        part.finish()


def podium():
    body=Part(2,"Eight level podium")
    garage=Part(2,"Mid Parking screens")
    detail=Part(2,"Near Ventilation blades")
    roof=Part(2,"Mid Roof garden and stair")
    trim=Part(2,"Near Terrace borders")
    # Use both OSM rings as control edges at the common deck.
    body.prism("Shell",PLINTH,0,DECK,"Paving")
    body.prism("Chalk",RIM,DECK-.52,DECK,"Shell")
    body.box("Teal",9.18,39.79,-12.46,12.46,5.42,DECK-.52)
    for side in (-1,1):
        for i in range(7):
            z=5.46+i*3.06
            long_face(garage,"Recess",side,-39.27,8.61,13.01,z+.62,z+2.31)
            for j in range(3):
                a=z+.89+j*.48
                long_face(detail,"Nickel",side,-39.27,8.61,13.052,a,a+.115)
            long_face(garage,"Chalk",side,9.43,39.83,12.58,z,z+.66)
            if side<0:
                wall(garage,"Pearl",(39.92,-12.46),(39.92,12.46),z,z+.61)
        for x in (-38.62,-32.34,-26.05,-19.77,-13.49,-7.21,-.93,5.35):
            long_face(garage,"Chalk",side,x,x+.72,13.12,5.5,DECK-.08)
        for x in (10.01,14.33,18.70,23.35,31.76,39.12):
            garage.box("Pearl",x,x+.62,*sorted((12.32*side,12.84*side)),5.42,DECK-.52)
        for j in range(17):
            x=11.44+j*1.68
            long_face(detail,"Silver",side,x,x+.08,12.54,5.45,DECK-.53)
        roof.box("Pearl",-39.94,9.24,*sorted((12.45*side,12.79*side)),DECK,DECK+1.05)
        for x in (-31.56,-16.40,-1.2):
            planter(trim,x,side*10.47,10.21,1.44,DECK)
        long_face(garage,"Dusk",side,-38.73,8.22,13.005,.5,4.39)
        for x in range(-38,9,4):
            long_face(detail,"Shell",side,x,x+.47,13.09,.48,4.41)
    for j in range(-7,8):
        y=j*1.66
        wall(detail,"Silver",(39.86,y-.05),(39.86,y+.05),5.42,DECK-.53)
    roof.box("Shell",-39.85,-39.51,-12.4,12.4,DECK,DECK+1.07)
    roof.box("Mist",-35.5,-25.72,-6.53,4.95,DECK,DECK+3.52,"Pewter")
    trim.box("Pearl",-35.82,-25.39,-6.85,5.28,DECK+3.52,DECK+3.84,"Paving")
    for j in range(7):
        y=-5.68+j*1.41
        wall(trim,"Dusk",(-25.64,y),(-25.64,y+1.14),DECK+.45,DECK+2.61)
    for j in range(12):
        x=-22+j*2.62
        trim.face("Kerb",(x,-8.7,DECK+.036),(x+.065,-8.7,DECK+.036),
                  (x+.065,8.7,DECK+.036),(x,8.7,DECK+.036))
    for part in (body,garage,detail,roof,trim):
        part.finish()


def planter(part,x,y,w,d,z):
    part.box("Kerb",x-w/2,x+w/2,y-d/2,y+d/2,z,z+.47)
    for j,finish in enumerate(("Leaf","Sage","Leaf")):
        a=x-w*.46+j*w*.312
        part.box(finish,a,a+w*.298,y-d*.42,y+d*.42,z+.47,z+(.98,1.28,.91)[j])


def arrival():
    lobby=Part(1,"Recessed lobby")
    portico=Part(1,"Mid Balboa entry canopy")
    grid=Part(1,"Near Entry glass and door hardware")
    ground=Part(1,"Mid Pedestrian arcade")
    plants=Part(1,"Near Planters and pavement joints")
    lobby.box("Shadow",9.20,36.77,-10.92,10.92,0,5.42)
    ground.prism("Paving",RIM,0,.135)
    for side in (-1,1):
        for x in (10.03,18.75,23.38,31.77,39.09):
            portico.box("Pearl",x,x+.68,*sorted((11.76*side,12.48*side)),.135,5.42)
        long_face(portico,"Cobalt",side,9.65,36.73,10.99,.31,5.15)
        for i in range(16):
            x=9.81+i*1.71
            long_face(grid,"Nickel",side,x,x+.11,11.06,.3,5.17)
        long_face(grid,"Silver",side,9.59,36.64,11.07,3.27,3.39)
        planter(plants,35.14,side*11.89,4.19,1.18,.135)
        planter(plants,38.51,side*8.75,2.24,3.35,.135)
        for i in range(4):
            x=37.58+i*.7
            plants.face("Kerb",(x,side*6.04,.16),(x+.05,side*6.04,.16),
                        (x+.05,side*6.04+4.9,.16),(x,side*6.04+4.9,.16))
    portico.box("Graphite",36.54,40.07,-6.91,6.91,4.39,4.86,"Silver")
    grid.box("Champagne",40.06,40.15,-6.96,6.96,4.47,4.63)
    for y in (-6.61,6.61):
        portico.prism("Silver",[(39.35+.28*cos(i*.785398),y+.28*sin(i*.785398))
                                for i in range(8)],.135,4.39)
    for j in range(12):
        y=-9.80+1.77*j
        grid.box("Silver",36.77,36.86,y-.04,y+.04,.135,5.42)
        if abs(y)<6.1:
            grid.box("Cap",37.94,39.53,y-.10,y+.10,4.32,4.39)
    grid.box("Teal",36.72,37.41,-3.56,3.56,.143,4.39)
    for y in (-3.78,3.78):
        grid.box("Parchment",36.78,37.55,y-.16,y+.16,.135,4.39)
    for i in range(7):
        y=-3.56+i*7.12/6
        grid.box("Cap",37.41,37.5,y-.043,y+.043,.143,4.38)
    grid.box("Nickel",37.51,37.55,-3.59,3.59,3.21,3.32)
    for y in (-.21,.21):
        grid.box("Champagne",37.41,37.61,y-.032,y+.032,.93,1.83)
    for y in (-5.35,-4.55,4.55,5.35):
        grid.box("Pewter",39.42,39.6,y-.09,y+.09,.135,.94,"Silver")
        grid.box("Cap",39.41,39.61,y-.10,y+.10,.71,.78)
    for part in (lobby,portico,grid,ground,plants):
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
    mesh=bpy.data.meshes.new("Rivage | grouped finishes")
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
    arrival()
    residential()
    transitions()
    crown()
    save_reopen()
    triangles=list(geometry())
    levels(triangles)
    export(triangles)


if __name__=="__main__":
    main()
