"""Author P.H. Yacht Club in Blender 5.3.1.
.venv-blender/bin/python -B models/skyline/yacht.py
Plan © OpenStreetMap contributors, ODbL 1.0. Dated references in yacht.md.
"""
from collections import Counter
from math import sin, cos, pi, dist
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "yacht.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "P.H. Yacht Club"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See yacht.md"
# Local X follows the long dimension towards Avenida Balboa and the bay.
# Local Y points toward Calle 40 Este. Distances in metres.
LAT, LON = 8.97175045, -79.53035495
ANGLE = -.506654
DECK, ROOF, HEIGHT = 25.80, 185.80, 196.0
# w1573432472. Counterclockwise in the local plan from stern to bow and back.
RIM = [(-30.35,1.35),(-28.45,-.50),(-21.43,-5.03),(-10.89,-8.09),
       (.55,-9.10),(13.80,-8.33),(28.74,-5.30),(31.11,-4.60),(18.01,4.97),
       (12.87,7.58),(4.03,10.49),(-5.77,11.32),(-17.10,10.58),
       (-25.22,10.15),(-26.88,5.67)]
# Estimated recessed glazing behind each balcony edge.
WALL = [(-28.41,1.65),(-26.79,.06),(-20.62,-3.39),(-10.27,-6.22),
        (.52,-7.19),(13.3,-6.45),(23.32,-4.45),(25.6,-3.49),(16.94,3.5),
        (12,5.97),(3.5,8.58),(-5.58,9.36),(-17,8.70),(-23.88,8.34),
        (-25.49,4.78)]
GROUPS = {"Paint": (.67, 0), "Glass": (.26, .14),
          "Concrete": (.84, 0), "Metal": (.38, .48)}
PALETTE = {
    "Porcelain": ("Paint","eeeae0"), "Ivory": ("Paint","d7d4c9"),
    "Sand": ("Paint","c4b8a6"), "Graphite": ("Paint","354450"),
    "Marine": ("Glass","294761"), "Slate": ("Glass","395b77"),
    "Sky": ("Glass","6488a0"), "Indigo": ("Glass","1d3247"),
    "Harbor": ("Glass","4a6d85"), "Turquoise": ("Glass","2e7188"),
    "Lagoon": ("Glass","4391a1"), "Mist": ("Glass","749ca8"),
    "Pool": ("Glass","60b3bd"), "Pool lining": ("Paint","358c98"),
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
    scene["Survey"] = "w146641906 | 57 levels | 196 m | nested parts 1573432472 and 1573432473"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "Ground centre | X east | Y north | Z up"
    for i,name in enumerate(("Avenida Balboa","Calle 40 Este","Podium","Pool terrace",
                             "Apartments","Balconies","Crown"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (0,0,98)
                area.spaces.active.region_3d.view_distance = 253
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


def mix(a,b,f):
    return tuple(x+(y-x)*f for x,y in zip(a,b))


def wall(part,finish,p,q,bottom,top):
    part.face(finish,(*p,bottom),(*q,bottom),(*q,top),(*p,top))


def inset(p,centre,f):
    return mix(p,centre,f)


def floor_plan(i):
    # A small recession of the upper terraces near the cutwater. The far
    # end of the slab stays fixed at the service core.
    recession=max(0,i-46)/4
    return [mix(a,b,.45*recession*max(0,(a[0]+8)/39.11))
            for a,b in zip(RIM,WALL)]


def tower():
    body=Part(5,"Residential hull | w1573432472")
    body.face("Soffit",*((x,y,DECK) for x,y in reversed(WALL)))
    body.face("Precast",*((x,y,ROOF-.46) for x,y in WALL))
    # The pale service walls return around the rear glazing.
    colors=["Turquoise","Ivory","Marine","Slate","Marine","Harbor","Lagoon",
            "Turquoise","Marine","Slate","Marine","Harbor","Slate","Ivory","Porcelain"]
    frames=Part(5,"Mid Window bay divisions")
    reveals=Part(5,"Near Curtain mullions and pale returns")
    for j,(a,b) in enumerate(zip(WALL,WALL[1:]+WALL[:1])):
        wall(body,colors[j],a,b,DECK,ROOF-.46)
        length=dist(a,b)
        outer_a,outer_b=RIM[j],RIM[(j+1)%len(RIM)]
        def line(t,f):
            return mix(mix(a,b,t),mix(outer_a,outer_b,t),f)
        if j in (1,13,14):
            wall(frames,"Turquoise",line(.24,.015),line(.65,.015),DECK,ROOF-.52)
            for k in range(1,50):
                level=DECK+3.2*k
                wall(reveals,"Pearl",line(.235,.024),line(.655,.024),level-.13,level+.05)
            continue
        # Every principal bay has a structural jamb and slimmer window bars.
        n=max(1,round(length/3.5))
        for k in range(n):
            t=k/n
            p,q=line(t,.076),line(t+.21/length,.076)
            wall(frames,"Ivory",p,q,DECK,ROOF-.46)
            wall(reveals,"Precast",line(t,0),p,DECK,ROOF-.46)
            wall(reveals,"Stone",q,line(t+.21/length,0),DECK,ROOF-.46)
            left=(k+.54)/n
            wall(reveals,"Aluminium",line(left,.023),line(left+.067/length,.023),DECK,ROOF-.46)
            # A limited number of recessed shades break up repeated reflections.
            for level in range((j*3+k*2)%8,49,8):
                z=DECK+3.2*level
                wall(reveals,"Sky" if (level+j)%3 else "Marine",
                     line(t+.34/length,.01),line(left-.03,.01),z+.32,z+2.85)
    body.finish()
    frames.finish()
    reveals.finish()

    # Tall chamfered white return and blue strip seen from the rear.
    spine=Part(5,"Stern return and vertical glass corner")
    spine.prism("Ivory",[(-29.23,1.5),(-26.9,-.65),(-25.02,1.55),
                          (-25.75,5.95),(-27.37,4.49)],DECK,ROOF+.8,"Stone")
    wall(spine,"Turquoise",(-29.29,1.48),(-27.61,-.07),DECK,ROOF+.75)
    spine.finish()
    glazing=Part(5,"Mid Stern blue glazing strip")
    divisions=Part(5,"Near Stern transoms")
    # Full-height glazing returns between the rear wall and the long facade.
    a,b=(-28.39,-.43),(-26.34,-1.74)
    glazing.prism("Turquoise",[a,b,(-25.8,1.30),(-27.45,2.17)],DECK,ROOF-.46)
    def project(t):
        x,y=mix(a,b,t)
        return x-.029,y-.044
    for i in range(1,50):
        z=DECK+i*3.2
        wall(divisions,"Aluminium",project(0),project(1),z-.075,z+.075)
    for t in (0,.5,.97):
        wall(divisions,"Pearl",project(t),project(t+.028),DECK,ROOF-.47)
    glazing.finish()
    divisions.finish()


def balconies():
    # Ribbons are built in ten-storey groups so a storey range can be edited
    # without selecting a tower-sized mesh. No arrays or modifiers at runtime.
    for start in range(0,50,10):
        tag=f"{start+8:02}–{start+17:02}"
        outline=Part(6,"Balcony datum "+tag)
        decks=Part(6,"Mid Projecting floor plates "+tag)
        panels=Part(6,"Mid Glass balcony rails "+tag)
        bars=Part(6,"Near Aluminium cap rails "+tag)
        posts=Part(6,"Near Screen separators "+tag)
        for i in range(start,start+10):
            rim=floor_plan(i)
            z=DECK+3.2*i
            for j,a in enumerate(rim):
                k=(j+1)%len(rim)
                b=rim[k]
                p,q=WALL[j],WALL[k]
                # Deck surface and soffit project from the recessed facade.
                plate=outline if i==start+5 else decks
                plate.face("Precast",(*a,z),(*b,z),(*q,z),(*p,z))
                plate.face("Soffit",(*p,z-.305),(*q,z-.305),(*b,z-.305),(*a,z-.305))
                wall(plate,"Porcelain",a,b,z-.305,z)
                if j in (0,14):
                    continue
                u,v=mix(a,p,.092),mix(b,q,.092)
                wall(panels,"Mist" if j in (6,7,8) else "Sky",u,v,z,z+.98)
                wall(bars,"Pearl",u,v,z+.98,z+1.056)
                n=max(1,round(dist(u,v)/3.8))
                for m in range(n):
                    t=m/n
                    s=mix(u,v,t)
                    e=mix(u,v,t+.065/dist(u,v))
                    wall(posts,"Aluminium",mix(s,mix(a,b,t),.19),
                         mix(e,mix(a,b,t+.065/dist(u,v)),.19),z,z+1.05)
        for part in (outline,decks,panels,bars,posts):
            part.finish()


def crown():
    roof=Part(7,"Upper roof plate | 185.8 m")
    roof.prism("Porcelain",floor_plan(50),ROOF-.46,ROOF,"Precast")
    roof.finish()
    # An asymmetric glazed blade rises toward the bay. Its upper surface
    # lies in a single inclined plane so the changing depth reads in profile.
    plan=[(-18,1.1),(-13,-2.27),(-4,-3.95),(5,-4.97),(15,-5.3),
          (23,-4.76),(26.48,-3.83),(20,.38),(12,3.88),(2,5.74),
          (-8,6.17),(-15,4.32)]
    def tip(x):
        return HEIGHT-(26.48-x)*.13
    cap=Part(7,"Tapered glazed crown")
    cap.face("Stone",*((x,y,ROOF) for x,y in reversed(plan)))
    cap.face("Ivory",*((x,y,tip(x)) for x,y in plan))
    glass=Part(7,"Mid Crown transoms and uprights")
    fins=Part(7,"Near Blade mullions")
    for i,a in enumerate(plan):
        b=plan[(i+1)%len(plan)]
        ha,hb=tip(a[0]),tip(b[0])
        cap.face(("Marine","Harbor","Turquoise")[i%3],
                 (*a,ROOF),(*b,ROOF),(*b,hb-.52),(*a,ha-.52))
        cap.face("Porcelain",(*a,ha-.52),(*b,hb-.52),(*b,hb),(*a,ha))
        def out(t,amount):
            p=mix(a,b,t)
            return mix(p,(1,0),-amount)
        for f in (.25,.5,.75):
            za=ROOF+(ha-.52-ROOF)*f
            zb=ROOF+(hb-.52-ROOF)*f
            u,v=out(0,.005),out(1,.005)
            glass.face("Pearl",(*u,za),(*v,zb),(*v,zb+.135),(*u,za+.135))
        count=max(1,round(dist(a,b)/1.75))
        for j in range(count):
            t=j/count
            u,v=out(t,.008),out(t+.082/dist(a,b),.008)
            wall(glass if j==0 else fins,"Aluminium",u,v,ROOF,ha+(hb-ha)*t-.42)
    cap.finish()
    glass.finish()
    fins.finish()

    lift=Part(7,"Stepped rear service head")
    lift.box("Ivory",-26.5,-19.2,.32,5.34,ROOF,192.05,"Precast")
    lift.box("Porcelain",-22.27,-15.43,-1.93,3.98,ROOF,193.96,"Stone")
    lift.box("Sand",-25.5,-23.36,1.23,4,192.05,192.80,"Ivory")
    lift.finish()
    slots=Part(7,"Near Roof service vents")
    for k in range(6):
        z=189.22+k*.31
        slots.end("Graphite",-26.53,1.72,3.96,z,z+.152)
        slots.wall("Zinc",-20.94,-17.3,-1.96,z,z+.18)
    slots.finish()



def podium():
    mass=Part(3,"Seven-level base | w1573432473")
    mass.box("Indigo",-33.58,28.9,-13.12,11.57,0,5.56)
    mass.box("Marine",-33.62,33.26,-13.13,12.84,5.56,25.22,"Precast")
    mass.box("Porcelain",-33.68,33.69,-13.18,13.15,25.22,DECK-.31,"Paving")
    # The long southwest party wall meets Torre Miramar.
    mass.wall("Precast",-33.61,33.26,-13.16,.14,25.22)
    ribs=Part(3,"Mid White horizontal podium bands")
    panes=Part(3,"Near Street glazing and narrow mullions")
    shading=Part(3,"Near Service screens facing Avenida 5a Sur")
    for i in range(6):
        z=5.56+i*(25.22-5.56)/6
        belt=mass if i in (1,4) else ribs
        belt.box("Porcelain",-33.65,33.68,-13.16,13.14,z-.12,z+.79,"Ivory")
        ribs.end("Slate" if i%2 else "Indigo",33.29,-13.12,12.84,z+.79,z+1.24)
        for j in range(4):
            h=z+1.26+j*.395
            shading.end("Zinc",-33.66,-11.45,10.35,h,h+.161)
    for i in range(17):
        y=-12.6+i*1.56
        panes.end("Aluminium",33.32,y-.047,y+.047,6,25.21)
    for i in range(40):
        x=-32.93+i*1.68
        panes.wall("Pearl",x-.064,x+.064,12.89,6,25.2)
    for x in (-31.9,-20.6,10,26.5):
        ribs.box("Precast",x-.38,x+.38,11.42,12.38,.1,5.52)
    for part in (mass,ribs,panes,shading):
        part.finish()


def lobby():
    front=Part(1,"Mid Recessed lobby and drop-off canopy")
    front.box("Graphite",28.87,33.68,-12.89,12.89,4.93,5.44)
    front.box("Ivory",29.06,34.6,-4.72,4.33,4.43,4.76,"Porcelain")
    front.box("Bronze",28.85,32.26,-3.58,3.01,4.76,4.95)
    for y in (-11.68,-5.96,5.28,11.49):
        front.box("Sand",31.65,32.59,y-.52,y+.52,.16,5.11)
    front.box("Harbor",28.74,29.37,-3.26,2.74,.2,4.43)
    front.finish()
    frames=Part(1,"Near Balboa doors and light strips")
    for i in range(18):
        y=-12.42+i*1.37
        frames.end("Bronze",28.96,y-.044,y+.044,.22,4.91)
    for y in (-3.18,-1.73,-.22,1.21,2.66):
        frames.box("Aluminium",29.36,29.47,y-.06,y+.06,.2,4.42)
    frames.box("Pearl",29.36,29.45,-3.2,2.72,3.21,3.34)
    for y in (-.38,-.05):
        frames.box("Bronze",29.43,29.55,y-.037,y+.037,1.06,2.11)
    for y in (-3.8,3.45):
        frames.box("Pearl",29.72,34.07,y-.055,y+.055,4.36,4.43)
    for i in range(24):
        x=-32+i*2.61
        frames.wall("Zinc",x-.086,x+.086,11.61,.26,5)
    frames.finish()

    # Lettering uses individual strokes on an editable mesh, with no font dependency.
    plaque=Part(1,"Near Yacht Club entry name")
    plaque.box("Graphite",33.49,33.81,-4.87,4.87,5.08,6.33)
    glyph={
        "Y":[[(0,6),(2,3),(4,6)],[(2,3),(2,0)]],
        "A":[[(0,0),(2,6),(4,0)],[(.7,2),(3.3,2)]],
        "C":[[(4,6),(1,6),(0,5),(0,1),(1,0),(4,0)]],
        "H":[[(0,6),(0,0)],[(4,0),(4,6)],[(0,3),(4,3)]],
        "T":[[(0,6),(4,6)],[(2,6),(2,0)]],
        "L":[[(0,6),(0,0),(4,0)]],
        "U":[[(0,6),(0,1),(1,0),(3,0),(4,1),(4,6)]],
        "B":[[(0,0),(0,6),(3,6),(4,5),(4,4),(3,3),(0,3)],
             [(3,3),(4,2),(4,1),(3,0),(0,0)]],
    }
    for j,ch in enumerate("YACHT CLUB"):
        for line in glyph.get(ch,[]):
            for a,b in zip(line,line[1:]):
                dx,dy=[(v-u)*.25/dist(a,b) for u,v in zip(a,b)]
                ring=[(a[0]-dx+dy,a[1]-dy-dx),(b[0]+dx+dy,b[1]+dy-dx),
                      (b[0]+dx-dy,b[1]+dy+dx),(a[0]-dx-dy,a[1]-dy+dx)]
                plaque.face("Ivory",*((33.83,(j*7+x-33.5)*.124,5.33+y*.124) for x,y in ring))
    plaque.finish()


def pavement():
    floor=Part(2,"Mid Balboa apron and Calle 40 return")
    floor.prism("Stone",[(-33.74,-13.17),(39.63,-13.17),(39.63,16.86),
                         (-33.74,16.86)],0,.21,"Paving")
    floor.box("Verge",38.53,39.63,-13.1,-3.72,.21,.28)
    floor.box("Verge",38.53,39.63,3.51,16.81,.21,.28)
    floor.box("Ivory",39.63,39.88,-13.17,16.86,0,.255)
    floor.box("Ivory",-33.74,39.88,16.86,17.08,0,.255)
    floor.finish()
    tiles=Part(2,"Near Pavement joints")
    for i in range(20):
        y=-12.74+i*1.5
        tiles.face("Stone",(29.4,y,.216),(38.52,y,.216),(38.52,y+.026,.216),(29.4,y+.026,.216))
    for i in range(46):
        x=-33.46+i*1.56
        tiles.face("Stone",(x,13.15,.216),(x+.024,13.15,.216),
                   (x+.024,16.82,.216),(x,16.82,.216))
    tiles.finish()
    beds=Part(1,"Near Entry planters and clipped shrubs")
    for y in (-10,-6.62,6.06,9.68):
        beds.box("Graphite",33.48,34.72,y-1.28,y+1.28,.21,.98,"Stone")
        for i in range(-1,2):
            ring=[(34.09+.56*cos(k*pi/3),y+.74*i+.52*sin(k*pi/3)) for k in range(6)]
            beds.prism("Wax leaf" if i else "Fern",ring,.98,1.66+.13*i,"Fern")
    beds.finish()


def terrace():
    # The amenity terrace is kept within the podium outline. Its layout is inferred.
    pool=Part(4,"Mid Leisure terrace and pool")
    pool.prism("Ivory",[(5,-12.55),(32.65,-12.55),(32.65,-6.2),(23,-7.52),
                       (13,-9.53),(5,-10.16)],25.49,25.72)
    pool.prism("Pool lining",[(6,-12.19),(32.24,-12.19),(32.24,-6.78),
                             (23,-8.05),(13,-10),(6,-10.63)],25.72,25.76,"Pool")
    pool.finish()
    guard=Part(4,"Near Terrace balustrade and planters")
    corners=[(-33.19,-12.85),(33.22,-12.85),(33.22,12.69),(-33.19,12.69)]
    for a,b in zip(corners,corners[1:]+corners[:1]):
        wall(guard,"Mist",a,b,25.49,26.54)
        wall(guard,"Pearl",a,b,26.54,26.63)
        count=round(dist(a,b)/3)
        for j in range(count):
            p=mix(a,b,j/count)
            guard.box("Zinc",p[0]-.047,p[0]+.047,p[1]-.047,p[1]+.047,25.49,26.59)
    for x in (17.51,22.67,27.83):
        guard.box("Ivory",x-2.25,x+2.25,9.01,10.56,25.49,26.05)
        guard.box("Wax leaf",x-2.10,x+2.1,9.11,10.45,26.05,26.68,"Fern")
    guard.finish()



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
    assert len(full)>2400
    for tier,name in enumerate(("far","mid","near")):
        faces=[pts for pts,_,_,lod in triangles if lod<=tier]
        heights=[p[2] for pts in faces for p in pts]
        ratio=len(roof_cells(faces) & full)/len(full)
        print(name,len(faces),"triangles, height",max(heights),"roof",round(100*ratio,2),"%")
        assert ratio>=.65
        assert min(heights)==0 and max(heights)==HEIGHT
        if tier==0:
            assert len(faces)<750

        assert len(faces)<15000


def export(triangles):
    active()
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    mesh=bpy.data.meshes.new("Yacht Club | grouped finishes")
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
    pavement()
    lobby()
    podium()
    terrace()
    tower()
    balconies()
    crown()
    save_reopen()
    triangles=list(geometry())
    levels(triangles)
    export(triangles)


if __name__=="__main__":
    main()
