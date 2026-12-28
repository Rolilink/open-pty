"""Author P.H. Vitri in Blender 5.3.1.
.venv-blender/bin/python -B models/skyline/vitri.py
Plan © OpenStreetMap contributors, ODbL 1.0. Dated references in vitri.md.
"""
from collections import Counter
from math import sin, cos, dist
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "vitri.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "P.H. Vitri"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See vitri.sources.json"
# Plan axes follow the seafront. Negative local Y looks out toward the bay.
LAT, LON = 9.01078435, -79.4637359
ANGLE = .1505683
DECK, PITCH, HEIGHT = 30.7, 3.61, 280.7
ROOF = DECK + 65*PITCH
# Clockwise OSM part w1317933094, rotated and rounded to centimetres.
PLAN = [(18.21,-38.32),(-5.73,-38.27),(-5.72,-26.95),(-7.32,-26.94),
        (-7.32,-25.16),(-8.68,-25.16),(-8.68,-21.45),(-2.64,-21.48),
        (-2.63,-16.83),(-.44,-16.84),(-.43,-12.81),(2.13,-12.81),
        (2.13,-11),(3.53,-11.01),(3.54,-8.12),(5.30,-8.13),
        (5.30,-5.25),(8.11,-5.26),(8.11,-10.71),(10.04,-10.71),
        (10.04,-11.37),(11.20,-11.38),(11.19,-12.82),(14.31,-12.84),
        (14.31,-16.90),(15.99,-16.90),(15.99,-21.53),(21.82,-21.54),
        (21.83,-25.28),(20.45,-25.27),(20.44,-27.06),(18.22,-27.05)]
TIERS = [(0,32),(32,47),(47,65)]

GROUPS = {"Paint": (.67, 0), "Glass": (.26, .14),
          "Concrete": (.84, 0), "Metal": (.38, .48)}
PALETTE = {
    "Porcelain": ("Paint","eeeae0"), "Ivory": ("Paint","d7d4c9"),
    "Sand": ("Paint","c4b8a6"), "Graphite": ("Paint","354450"),
    "Marine": ("Glass","294761"), "Slate": ("Glass","395b77"),
    "Sky": ("Glass","6488a0"), "Indigo": ("Glass","1d3247"),
    "Harbor": ("Glass","4a6d85"), "Turquoise": ("Glass","2e7188"),
    "Lagoon": ("Glass","4391a1"), "Mist": ("Glass","749ca8"),
    "Pewter": ("Glass","617c89"), "Shadow": ("Glass","202e38"),
    "Verge": ("Paint","678950"), "Wax leaf": ("Paint","345e44"),
    "Fern": ("Paint","538253"), "Paving": ("Concrete","c1b5a2"),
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
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.name = TITLE
    scene.unit_settings.system = 'METRIC'
    scene.render.filepath = "//"
    scene["Credit"] = CREDIT
    scene["Survey"] = "w482165280 | 74 levels | 280.7 m | w1317933094 + w1317933095"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "Ground centre | X east | Y north | Z up"
    for i,name in enumerate(("Arrival","Parking screens","Podium","Garden terrace",
                             "Apartments","Balconies","Crown"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (9,-21,140)
                area.spaces.active.region_3d.view_distance = 352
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


def mix(a,b,f):
    return tuple(x+(y-x)*f for x,y in zip(a,b))


def wall(part,finish,p,q,bottom,top):
    part.face(finish,(*p,bottom),(*q,bottom),(*q,top),(*p,top))


def outward(p,q,d):
    dx,dy=q[0]-p[0],q[1]-p[1]
    length=dist(p,q)
    return [(x+d*dy/length,y-d*dx/length) for x,y in (p,q)]


def plate(tier):
    # Inset the curtain wall behind the loggias. The open slab edge follows
    # the line between the first two PBF corners.
    if tier==0:
        west,east=PLAN[1],PLAN[0]
        rear=PLAN[2:]
    elif tier==1:
        west,east=(-3.55,-38.06),(16.08,-38.10)
        rear=[(-3.55,-26.95),(-5.72,-26.95),(-5.72,-21.48),
              *PLAN[7:27],(18.22,-21.53),(18.22,-27.05),(16.08,-27.05)]
    else:
        west,east=(-1.42,-37.64),(14.03,-37.67)
        rear=[(-1.42,-25.18),(-2.64,-25.18),*PLAN[8:23],
              (14.31,-12.84),(14.31,-21.54),(15.99,-21.54),
              (15.99,-25.27),(14.03,-25.27)]
    return [west,(2.12,west[1]),(2.12,-35.94),(10.46,-35.94),
            (10.46,east[1]),east,*reversed(rear)]


def tower():
    for tier,(start,end) in enumerate(TIERS):
        a,b=DECK+PITCH*start,DECK+PITCH*end
        ring=plate(tier)
        skin=Part(5,f"Stepped shaft {tier+1}")
        rails=Part(5,f"Mid Floor ribbons {tier+1}")
        grid=Part(5,f"Near Curtain wall frames {tier+1}")
        fins=Part(5,f"Mid Core and corner piers {tier+1}")
        if not tier:
            # The lowest terrace covers the full mapped tower part.
            skin.prism("Ivory",list(reversed(PLAN)),a-.16,a+.08,"Stone")
        skin.face("Precast",*((x,y,b) for x,y in ring))
        for k,p in enumerate(ring):
            q=ring[(k+1)%len(ring)]
            width=dist(p,q)
            front=k in (0,4)
            core=max(p[1],q[1])>-11.1
            glass=("Harbor","Pewter","Sky")[tier] if front else (
                "Indigo" if 1<=k<=3 else ("Ivory" if core else
                ("Marine" if abs(q[0]-p[0])<.2 else "Slate")))
            wall(skin,glass,p,q,a,b)
            if k in (1,2,3) or width<1:
                continue
            # Tall vertical reveals at the returns, slim glazing bars
            # between. Areas of the stair spine deliberately stay solid.
            u,v=outward(p,q,.055)
            jamb=min(.32,width*.17)/width
            if not core:
                wall(skin if front else fins,"Porcelain",u,mix(u,v,jamb),a,b)
                if width>3:
                    wall(skin if front else fins,"Ivory",mix(u,v,1-jamb),v,a,b)
            if core and width>2.5:
                u,v=outward(p,q,.045)
                # Separate stair-landing apertures in the pale inland spine.
                for level in range(start,end):
                    z=DECK+PITCH*level
                    wall(rails,"Marine",mix(u,v,.30),mix(u,v,.70),z+1.02,z+2.72)
                    wall(grid,"Zinc",mix(u,v,.29),mix(u,v,.71),z+.93,z+1.02)
            if core:
                continue
            n=max(1,round(width/1.48))
            u,v=outward(p,q,.04)
            for j in range(1,n):
                wall(grid,"Aluminium",mix(u,v,j/n-.035/width),
                     mix(u,v,j/n+.035/width),a,b)
            u,v=outward(p,q,.075)
            for level in range(start,end):
                z=DECK+PITCH*level
                wall(skin if front and level%4==0 else rails,
                     "Pearl" if front or width>5 else "Precast",u,v,z+.02,z+.30)
                if width>3.2:
                    wall(grid,"Graphite",u,v,z+.30,z+.43)
                    # Slightly varying curtain-wall tints and drawn shades.
                    if (level*7+3*k)%11<4:
                        r,t=outward(p,q,.018)
                        j=(level*3+k)%n
                        wall(grid,("Mist","Lagoon","Sky")[level%3],
                             mix(r,t,j/n),mix(r,t,(j+1)/n),z+.44,z+PITCH)
            if width>3:
                wall(fins,"Ivory",u,v,b-.36,b)
        for part in (skin,fins,rails,grid):
            part.finish()
        balconies(tier,ring,start,end,a,b)


def balconies(tier,ring,start,end,a,b):
    left,right=ring[1],ring[4]
    glass=Part(6,f"Mid Recessed loggias {tier+1}")
    trim=Part(6,f"Near Balcony handrails {tier+1}")
    coarse=Part(6,f"Bay shadow lines {tier+1}")
    soffit=[left,right,(10.46,-35.93),(2.12,-35.93)]
    # A central division and recessed sliders give the stack depth.
    for x in (3.38,5.01,6.29,7.57,9.20):
        half=.116 if x==6.29 else .038
        wall(glass,"Pearl" if half>.1 else "Zinc",(x-half,-35.97),(x+half,-35.97),a,b)
    for level in range(start,end):
        z=DECK+PITCH*level
        # Representative solid fascia strips remain visible at district scale.
        part=coarse if level%4==0 else glass
        wall(part,"Porcelain",left,right,z,z+.27)
        glass.face("Soffit",*((*p,z) for p in reversed(soffit)))
        glass.face("Stone",*((*p,z+.27) for p in soffit))
        u,v=outward(left,right,-.095)
        guard=("Turquoise","Lagoon","Harbor","Lagoon","Slate")[level%5]
        wall(glass,guard,u,v,z+.27,z+1.28)
        wall(trim,guard,*outward(v,u,.03),z+.27,z+1.28)
        wall(trim,"Pearl",u,v,z+1.28,z+1.36)
        wall(trim,"Zinc",*outward(v,u,.035),z+1.28,z+1.36)
        for j in range(1,6):
            r,t=outward(u,v,.04)
            wall(trim,"Aluminium",mix(r,t,j/6-.004),mix(r,t,j/6+.004),z+.28,z+1.30)
        wall(trim,"Shadow",left,right,z+.27,z+.34)
        if level%3:
            x=2.14 if level%2 else 7.62
            wall(trim,"Slate",(x,-35.95),(x+2.78,-35.95),z+.3,z+PITCH)
    glass.face("Soffit",*((*p,b) for p in reversed(soffit)))
    glass.face("Precast",*((*p,b+.08) for p in soffit))
    wall(coarse,"Ivory",left,right,b-.32,b+.08)
    for part in (glass,trim,coarse):
        part.finish()


def crown():
    # Recessed service house and projecting vertical screen blades.
    cap=Part(7,"Rooftop lantern")
    cap.box("Ivory",1.1,11.5,-32.3,-14.25,ROOF,ROOF+3.75,"Stone")
    cap.box("Pewter",2.95,9.8,-28.85,-16.25,ROOF+3.75,276.75,"Zinc")
    for i,x in enumerate((2.4,4.88,7.36,9.84)):
        top=(277.8,HEIGHT,HEIGHT,277.8)[i]
        cap.box("Porcelain",x,x+.44,-30.65+i*.35,-15.2,ROOF+3.75,top,"Pearl")
    cap.box("Ivory",4.42,8.85,-15.91,-10.85,ROOF,272.85,"Precast")
    cap.finish()
    rim=Part(7,"Mid Shoulder copings")
    detail=Part(7,"Near Mechanical screens")
    for tier,(_,end) in enumerate(TIERS):
        z=DECK+end*PITCH
        ring=plate(tier)
        for k,p in enumerate(ring):
            q=ring[(k+1)%len(ring)]
            if k in (1,2,3) or dist(p,q)<1.7:
                continue
            u,v=outward(p,q,.095)
            wall(rim,"Pearl",u,v,z-.06,z+.21)
            if tier==2 or p[0]<-4 or p[0]>16.5:
                wall(rim,"Lagoon",u,v,z+.21,z+.94)
                wall(detail,"Aluminium",u,v,z+.94,z+1.03)
                wall(detail,"Pewter",v,u,z+.21,z+.94)
    for j in range(14):
        z=ROOF+4.05+j*.51
        wall(detail,"Aluminium",(2.96,-28.90),(9.79,-28.90),z,z+.17)
        wall(detail,"Zinc",(9.79,-16.18),(2.96,-16.18),z,z+.17)
    for j in range(7):
        z=ROOF+.55+j*.91
        wall(detail,"Zinc",(8.4,-10.78),(4.92,-10.78),z,z+.36)
    for x in (-.2,12.1):
        detail.box("Precast",x,x+.72,-29,-16,ROOF,ROOF+.8,"Zinc")
    rim.finish()
    detail.finish()


def podium():
    # Keep the west return clear of the existing Ocean Two grille.
    base=Part(3,"Nine level podium")
    base.box("Indigo",-26.4,26.52,-35.75,37.22,0,5.15)
    base.box("Precast",-26.79,27.03,-37.64,37.65,5.15,DECK-.5)
    base.box("Ivory",-27.04,27.26,-38.07,37.84,DECK-.5,DECK,"Paving")
    base.box("Marine",-5.72,18.19,-38.23,-35.69,5.15,DECK-.16)
    base.finish()
    frame=Part(3,"Mid Paseo del Mar piers")
    glazing=Part(3,"Mid Bay elevation")
    bars=Part(3,"Near Podium mullions")
    for x in (-25.92,-19.25,-12.64,-5.53,1.68,10.52,17.76,25.96):
        frame.box("Ivory",x-.29,x+.29,-38.24,-35.65,.12,5.15)
        frame.box("Porcelain",x-.29,x+.29,-38.25,-37.6,5.15,DECK-.5)
    for l,r,y in [(-26.67,-5.81,-37.73),(-5.78,18.20,-38.25),(18.21,26.96,-37.73)]:
        if l!=-5.78:
            wall(glazing,"Harbor",(l,y),(r,y),5.32,DECK-.68)
        for i in range(8):
            z=5.15+i*3.13
            wall(glazing,"Pearl",(l,y-.018),(r,y-.018),z,z+.23)
            wall(bars,"Graphite",(l,y-.018),(r,y-.018),z+.23,z+.46)
        n=round((r-l)/1.68)
        for i in range(1,n):
            x=l+(r-l)*i/n
            wall(bars,"Aluminium",(x-.047,y-.03),(x+.047,y-.03),5.37,DECK-.54)
    for part in (frame,glazing,bars):
        part.finish()
    vents=Part(2,"Mid Eight garage bands")
    lattice=Part(2,"Near Vertical ventilation fins")
    for p,q in [((27.13,-37.34),(27.13,37.20)),((26.76,37.74),(-26.45,37.74)),
                ((-26.87,37.25),(-26.87,-37.34))]:
        for i in range(8):
            h=6.30+i*3.12
            wall(vents,"Graphite",p,q,h,h+1.78)
            a,b=outward(p,q,.04)
            for j in range(3):
                z=h+.29+j*.5
                wall(lattice,"Zinc",a,b,z,z+.11)
        a,b=outward(p,q,.08)
        n=round(dist(a,b)/5.8)
        for i in range(n+1):
            x=mix(a,b,max(0,i/n-.006))
            y=mix(a,b,min(1,i/n+.006))
            wall(vents,"Ivory",x,y,5.15,DECK-.5)
        # Project stone screens 50 mm beyond the piers at overlapping bays.
        a,b=outward(p,q,.13)
        for f in (.205,.705):
            wall(lattice,"Stone",mix(a,b,f),mix(a,b,f+.059),5.15,DECK-.5)
    vents.finish()
    lattice.finish()


def arrival():
    entry=Part(1,"Mid Recessed entry")
    paving=Part(1,"Mid Arcade paving")
    frames=Part(1,"Near Lobby doors")
    paving.box("Paving",-27,27.28,-38.19,-35.6,0,.12)
    for x in range(-25,27,2):
        paving.face("Stone",(x-.023,-38.22,.131),(x+.023,-38.22,.131),
                    (x+.023,-35.76,.131),(x-.023,-35.76,.131))
    entry.box("Indigo",-25.8,25.7,-35.91,-35.66,.12,4.95)
    for j in range(31):
        x=-25.6+j*1.66
        frames.box("Aluminium",x,x+.076,-36.01,-35.88,.12,4.96)
    entry.box("Ivory",-1.18,13.61,-38.28,-35.6,4.45,4.83,"Pearl")
    frames.box("Bronze",-1.20,13.63,-38.31,-38.27,4.39,4.58)
    entry.box("Slate",2.2,10.38,-36.42,-35.91,.13,4.42)
    for j in range(7):
        x=2.2+j*1.35
        frames.box("Pearl",x-.052,x+.052,-36.5,-36.38,.13,4.42)
    frames.box("Aluminium",2.2,10.38,-36.49,-36.41,3.08,3.19)
    for x in (6.05,6.56):
        frames.box("Bronze",x-.024,x+.024,-36.58,-36.42,.91,1.74)
    for x in (-1,13.3):
        col=[(x+.245*cos(i*.785398),-37.6+.245*sin(i*.785398)) for i in range(8)]
        entry.prism("Aluminium",col,.13,4.45)
    # Recessed bronze entrance surround and return soffit.
    for x in (1.85,10.65):
        frames.box("Bronze",x-.12,x+.12,-37.08,-36.16,.13,4.40)
    frames.box("Bronze",1.72,10.79,-37.08,-36.23,4.10,4.39)
    for j in range(10):
        x=-.42+j*1.44
        frames.box("Sand",x,x+.21,-38.09,-36.92,4.33,4.45)
    for j in range(9):
        x=-25.5+j*6.25
        frames.box("Stone",x,x+.43,37.09,37.55,0,5.15)
        wall(frames,"Zinc",(x+5.85,37.26),(x+.5,37.26),3.82,3.97)
    planters=Part(1,"Near Arcade planters")
    for x in (-22.58,-15.94,-9.18,21.88):
        planter(planters,x,-37.38,4.22,.93,.13)
    for part in (entry,paving,frames,planters):
        part.finish()


def planter(part,x,y,w,d,z):
    part.box("Sand",x-w/2,x+w/2,y-d/2,y+d/2,z,z+.46)
    for j,leaf in enumerate(("Fern","Wax leaf","Verge")):
        x1=x-w*.46+w*.31*j
        part.box(leaf,x1,x1+w*.30,y-d*.42,y+d*.42,z+.46,z+(.86,1.06,.94)[j])


def terrace():
    parapet=Part(4,"Mid Terrace edge")
    for x in (-26.75,26.92):
        parapet.box("Ivory",x-.12,x+.12,-37.78,37.68,DECK,DECK+1.08)
    parapet.box("Ivory",-26.65,26.82,37.41,37.68,DECK,DECK+1.08)
    for a,b in ((-26.62,-6.04),(18.46,26.79)):
        parapet.box("Turquoise",a,b,-37.89,-37.74,DECK,DECK+1.06)
    parapet.finish()
    garden=Part(4,"Near Terrace beds")
    paving=Part(4,"Near Terrace pavers")
    service=Part(4,"Mid Service pavilion")
    service.box("Stone",-22.38,-11.36,15.47,29.85,DECK,DECK+3.12)
    service.box("Ivory",-22.91,-10.87,14.88,30.39,DECK+3.12,DECK+3.49,"Precast")
    for i in range(7):
        z=DECK+.52+.31*i
        wall(paving,"Graphite",(-11.31,16.2),(-11.31,28.9),z,z+.17)
    for x in (-15,0,15):
        planter(garden,x,34,11,1.85,DECK)
    for y in (-29,-16,-3,10):
        planter(garden,-24.4,y,1.85,9,DECK)
    for x in (-5,3,11,19):
        paving.box("Stone",x,x+.15,1.4,30.9,DECK,DECK+.04)
    for y in (1.6,9,16.4,23.8,30.7):
        wall_strip=[(-7,y,DECK+.05),(22,y,DECK+.05),
                    (22,y+.11,DECK+.05),(-7,y+.11,DECK+.05)]
        paving.face("Stone",*wall_strip)
    for part in (garden,paving,service):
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
    assert len(full)>800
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
    mesh=bpy.data.meshes.new("Vitri | grouped finishes")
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
    terrace()
    tower()
    crown()
    save_reopen()
    triangles=list(geometry())
    levels(triangles)
    export(triangles)


if __name__=="__main__":
    main()
