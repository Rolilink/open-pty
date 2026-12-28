"""Author Torre Global Bank in Blender 5.3.1.
.venv-blender/bin/python -B models/skyline/globalbank.py
Plan © OpenStreetMap contributors, ODbL 1.0. Dated references in globalbank.md.
"""
from collections import Counter
from math import sin, cos, dist
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parent
BLEND = ROOT / "globalbank.blend"
GLB = BLEND.with_suffix(".glb")
TITLE = "Torre Global Bank"
CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. See globalbank.sources.json"
# Tower-centred plan, +Y toward Calle 50, +X along the avenue.
# The delivered origin is halfway between north and south plan extremities.
LAT, LON = 8.983801280415175, -79.51653568811798
ANGLE, SHIFT = .55, 33.37
ROOF, HEIGHT = 172.5, 176.0
# Both ways clockwise in the extract. Each ring below is counterclockwise.
TOWER = list(reversed([(-4.71,22.57),(7.31,22),(10.64,19.52),(13.68,16.55),
    (16.29,11.44),(17.17,4.97),(17.35,-3.02),(16.41,-9.25),(11.94,-16.16),
    (6.25,-23.09),(-5.06,-23.38),(-9.86,-16.38),(-13.65,-7.49),(-14.37,1.45),
    (-14.60,9.33),(-12.85,15.05),(-8.72,19.98)]))
# Rear portion of w385324956. The bank shares the tower volume in front.
GARAGE = [(-5.06,-23.38),(-6.08,-31.87),(-12.52,-31.22),(-13.44,-44.25),
    (-6.03,-48.35),(-6.70,-53.43),(-16.86,-54.88),(-17.79,-88.08),
    (-9.71,-89.31),(-5.52,-88.59),(-1.65,-87.67),(2.78,-85.13),(8.65,-80.60),
    (11.80,-77.26),(14.30,-73.54),(14.75,-69.21),(12.76,-63.81),(9.99,-59.70),
    (10.13,-51.90),(11.84,-51.63),(12.84,-37.76),(12.97,-33.24),
    (6.07,-32.96),(6.25,-23.09)]
# Estimated changes of section above the full mapped plan.
SPINE = [(-5.06,-23.38),(6.25,-23.09),(6.34,-14),(9.60,-9.8),(10.40,-3),
         (10.22,4.8),(9.0,10.8),(7.17,13.8),(7.31,22),(-4.71,22.57),
         (-4.82,13.86),(-7.20,10.77),(-8.13,4.48),(-8.03,-3.8),
         (-7.08,-10.15),(-4.94,-14.04)]

GROUPS = {"Paint": (.67, 0), "Glass": (.26, .14),
          "Concrete": (.84, 0), "Metal": (.38, .48)}
PALETTE = {
    "Chalk": ("Paint","e5e6df"), "Fog": ("Paint","c3ced0"),
    "Stone": ("Paint","afb9bd"), "Ink": ("Paint","133450"),
    "Hedge": ("Paint","4c7055"), "Fern": ("Paint","658960"),
    "Petrol": ("Glass","214451"), "Reflection": ("Glass","417384"),
    "Cobalt": ("Glass","456686"), "Dusk": ("Glass","325363"),
    "Rain": ("Glass","65899b"), "Sky": ("Glass","83a6b6"),
    "Shadow": ("Glass","182f42"), "Gulf": ("Glass","305768"),
    "Glare": ("Glass","9db4b9"), "Louvre": ("Metal","817658"),
    "Paving": ("Concrete","c8c0b2"), "Kerb": ("Concrete","989892"),
    "Shell": ("Concrete","d1d3ce"), "Soffit": ("Concrete","969c9d"),
    "Recess": ("Concrete","343e42"), "Granite": ("Concrete","626e77"),
    "Silver": ("Metal","b5c4c6"), "Nickel": ("Metal","899fa5"),
    "Pewter": ("Metal","596c75"), "Champagne": ("Metal","c2ae86"),
    "Cap": ("Metal","dfe6e5"), "Graphite": ("Metal","364853"),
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
    scene["Survey"] = "w894389293 | 176 m | w385324956 bank and garage"
    scene["LatLon"] = [LAT, LON]
    scene["Origin"] = "Ground centre | X east | Y north | Z up"
    for i,name in enumerate(("Calle 50","Lobby","Office shaft","Glazing",
                             "Parking structure","Decks","Crown"),1):
        collection = bpy.data.collections.new(f"{i:02} {name}")
        scene.collection.children.link(collection)
        COLS[i] = collection
    for label,(group,color) in PALETTE.items():
        MATS[label] = material(label,group,tuple(map(linear,bytes.fromhex(color))))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                area.spaces.active.region_3d.view_location = (-10,18,82)
                area.spaces.active.region_3d.view_distance = 233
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
        verts = [(x*cos(ANGLE)-(y+SHIFT)*sin(ANGLE),
                  x*sin(ANGLE)+(y+SHIFT)*cos(ANGLE), z)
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


def narrow(ring,x_factor,y_factor):
    return [(1.2+(x-1.2)*x_factor,y*y_factor) for x,y in ring]


def offices():
    # A full-height flat end on either side of a pair of convex elevations.
    # The lower and upper shoulders interrupt the curtain wall twice.
    shoulder=[(x if abs(y)>21 else 1.2+(x-1.2)*.89,y) for x,y in TOWER]
    for level,(ring,a,b,floors) in enumerate(((TOWER,7.4,103.4,24),
                       (shoulder,103.4,127.4,6),(SPINE,127.4,155.4,7)),1):
        shell=Part(3,f"Lens {level} | glass and end bays")
        strips=Part(4,f"Mid Transoms {level}")
        framing=Part(4,f"Mid Joint caps {level}")
        highlights=Part(4,f"Near Glazing bars {level}")
        panes=Part(4,f"Near Window tints {level}")
        shell.face("Shell",*((x,y,b) for x,y in ring))
        if level==1:
            shell.face("Soffit",*((x,y,a) for x,y in reversed(ring)))
        for k,(p,q) in edges(ring):
            length=dist(p,q)
            flat=min(p[1],q[1])>21 or max(p[1],q[1])< -21
            if flat:
                tint="Glare" if level==3 else "Rain"
            elif level==3 and abs((p[1]+q[1])/2)>14:
                tint="Fog" if p[1]>0 else "Pewter"
            else:
                light=("Gulf","Cobalt","Reflection") if level==1 else (
                       "Reflection","Rain","Cobalt")
                tint=light[k%3] if abs(p[1]-q[1])>4 else "Dusk"
            wall(shell,tint,p,q,a,b)
            u,v=outward(p,q,.105)
            wall(shell,"Cap" if level>1 else "Silver",u,v,b-.48,b)
            # Wider metal sightlines at the shoulders and on flat ends.
            u,v=outward(p,q,.087)
            wall(framing,"Silver" if flat else "Pewter",u,
                 mix(u,v,(.42 if flat else .14)/length),a,b-.48)
            n=max(2,round(length/1.7))
            u,v=outward(p,q,.058)
            for j in range(1,n):
                wall(highlights,"Nickel" if flat else "Graphite",
                     mix(u,v,(j-.022)/n),mix(u,v,(j+.022)/n),a,b-.49)
            for i in range(floors):
                z=a+4*i
                if flat and p[1]<0 and z<33.76:
                    continue
                # Doubled metal rails frame the blue-green spandrels.
                u,v=outward(p,q,.075)
                wall(strips,"Nickel" if i%6==0 else "Petrol",u,v,z+.025,z+.52)
                wall(strips,"Cap" if i%6==0 else "Silver",u,v,z+.52,z+.62)
                if length>5:
                    wall(highlights,"Graphite",u,v,z+.62,z+.69)
                # Shallow colour changes, without baked reflections or images.
                if (k*5+i*7)%9<6:
                    j=(k*3+i*5)%n
                    u,v=outward(p,q,.024)
                    wall(panes,("Rain","Gulf","Dusk","Cobalt","Reflection")[(i+k)%5],
                         mix(u,v,j/n),mix(u,v,(j+1)/n),z+.7,min(z+3.98,b-.49))
                if flat and i%4<2:
                    u,v=outward(p,q,.036)
                    wall(panes,"Glare" if i%2 else "Reflection",mix(u,v,.18),
                         mix(u,v,.63),z+.71,z+3.46)
        for part in (shell,strips,framing,highlights,panes):
            part.finish()
    # Vertical polished reveal at each end of the visible office bays.
    frames=Part(3,"Mid North and south reveals")
    for p,q in ((TOWER[-2],TOWER[-1]),(TOWER[6],TOWER[7])):
        u,v=outward(p,q,.17)
        for j in (0,.91):
            wall(frames,"Silver",mix(u,v,j),mix(u,v,j+.09),7.4,155.4)
    frames.finish()


def crown():
    cap=Part(7,"Silver crown and rooftop beacons")
    rim=Part(7,"Mid Recessed plant room")
    vents=Part(7,"Near Champagne fins and parapets")
    # Inboard plant screen, pale flanking blades and long sign head.
    cap.box("Louvre",-4.66,6.97,-21.60,20.33,155.4,166.3,"Pewter")
    for x in (-5.25,6.93):
        for y in (-22.93,14.82):
            cap.box("Fog",x,x+.69,y,y+7.38,155.4,166.33,"Cap")
    cap.box("Chalk",-5.44,7.71,-23.34,22.21,166.3,ROOF,"Silver")
    cap.box("Granite",-2.81,5.04,-13.78,12.07,ROOF,173.65,"Nickel")
    for x,y,h in ((-.84,-19.78,HEIGHT),(3.96,16.53,175.14)):
        cap.box("Pewter",x-.122,x+.122,y-.122,y+.122,ROOF,h,"Chalk")
        rim.box("Graphite",x-.59,x+.59,y-.57,y+.57,ROOF,ROOF+.58)
    cap.finish()
    for side,x in ((-1,-4.73),(1,7.04)):
        p,q=(x,-15.55*side),(x,14.8*side)
        wall(rim,"Champagne",p,q,155.48,159.57)
        for j in range(10):
            y=-15.62+j*3.29
            rim.box("Silver",x-.18,x+.18,y,y+.28,159.57,166.3)
        for j in range(12):
            z=159.65+j*.53
            u,v=outward(p,q,.07)
            wall(vents,"Champagne",u,v,z,z+.16)
        for j in range(20):
            y=-15.57+j*1.54
            u,v=outward(p,q,.06)
            wall(vents,"Louvre",(u[0],y),(v[0],y+.05*side),155.53,159.48)
    for y,side in ((20.44,1),(-21.69,-1)):
        wall(rim,"Nickel",(1.16+5.76*side,y),(1.16-5.76*side,y),155.53,166.24)
    for i in range(4):
        rim.box("Fog",-1.83,4.19,-12+i*6.28,-7.95+i*6.28,173.65,174.58,"Pewter")
    rim.finish()
    for tier,ring,z in ((1,TOWER,103.4),(2,[(x if abs(y)>21 else 1.2+(x-1.2)*.89,y)
                                         for x,y in TOWER],127.4),(3,SPINE,155.4)):
        for k,(p,q) in edges(ring):
            if abs(p[1]+q[1])>34:
                continue
            u,v=outward(p,q,.09)
            wall(vents,"Silver",u,v,z,z+.52)
            wall(vents,"Pewter",*outward(v,u,.08),z,z+.52)
            wall(vents,"Cap",u,v,z+.52,z+.64)
    vents.finish()
    lettering()


def lettering():
    # Plain original stick lettering. No bank device, font or image.
    strokes={
        "G":[[(.91,.87),(.73,1),(.23,1),(0,.8),(0,.18),(.2,0),(.97,0),(.97,.49),(.53,.49)]],
        "L":[[(0,1),(0,0),(1,0)]],
        "O":[[(.2,0),(0,.2),(0,.8),(.2,1),(.8,1),(1,.8),(1,.2),(.8,0),(.2,0)]],
        "B":[[(0,0),(0,1),(.78,1),(.96,.88),(.96,.64),(.77,.5),(0,.5)],
             [(.77,.5),(1,.38),(1,.14),(.8,0),(0,0)]],
        "A":[[(0,0),(.43,1),(.57,1),(1,0)],[(.22,.41),(.78,.41)]],
        "N":[[(0,0),(0,1),(1,0),(1,1)]],
        "K":[[(0,0),(0,1)],[(1,1),(0,.44)],[(.41,.65),(1,0)]],
    }
    for side,x in ((-1,-5.52),(1,7.79)):
        letters=Part(7,"Near Plain bank lettering "+("east" if side>0 else "west"))
        for index,char in enumerate("GLOBAL BANK"):
            for path in strokes.get(char,[]):
                for a,b in zip(path,path[1:]):
                    u=(index-5)*3.19-1.10+2.20*a[0]
                    v=167.72+a[1]*3.33
                    dx,dy=(b[0]-a[0])*2.20,(b[1]-a[1])*3.33
                    r=.18/dist((0,0),(dx,dy))
                    def point(t,j):
                        return (x,side*(u+t*dx-j*dy*r),v+t*dy+j*dx*r)
                    letters.face("Ink",point(-.018,-1),point(1.018,-1),
                                 point(1.018,1),point(-.018,1))
        letters.finish()


def garage():
    # Two parking volumes joined at the throat of the longer OSM way.
    deck=Part(5,"Parking plinth and roof")
    body=Part(5,"Shadow behind parking slots")
    ribs=Part(5,"Mid Garage columns")
    bands=Part(6,"Mid Parking spandrels")
    reveals=Part(6,"Near Parking returns")
    parapet=Part(6,"Near Roof edge")
    deck.face("Paving",*((x,y,.38) for x,y in GARAGE))
    for _,(p,q) in edges(GARAGE):
        wall(deck,"Granite",p,q,0,.38)
    # Intersect adjacent inset edge lines, closing the shadow core even
    # when the individual columns and reveals are omitted at distance.
    inner=[]
    for k,p in enumerate(GARAGE):
        prev,nxt=GARAGE[k-1],GARAGE[(k+1)%len(GARAGE)]
        dx,dy=(p[0]-prev[0])/dist(p,prev),(p[1]-prev[1])/dist(p,prev)
        ex,ey=(nxt[0]-p[0])/dist(nxt,p),(nxt[1]-p[1])/dist(nxt,p)
        m=1.03/(1+dx*ex+dy*ey)
        inner.append((p[0]-(dy+ey)*m,p[1]+(dx+ex)*m))
    body.box("Granite",-4.68,5.8,-25.55,-17.59,0,7.39)
    # Keep both ends of the bridge tied to the tower at every detail level.
    inner[0]=mix(GARAGE[0],GARAGE[-1],.08)
    inner[-1]=mix(GARAGE[0],GARAGE[-1],.92)
    deck.prism("Chalk",GARAGE,33.08,33.76,"Shell")
    for k,(p,q) in edges(GARAGE):
        if k==len(GARAGE)-1:
            continue
        width=dist(p,q)
        # The deep edge of a parking bay catches very little light.
        u,v=inner[k:k+2]
        wall(body,"Recess",u,v,.36,33.08)
        wall(ribs,"Soffit",p,u,.38,33.08)
        if k==len(GARAGE)-2:
            wall(ribs,"Soffit",v,q,.38,33.08)
        n=max(1,round(width/5.55))
        solid=k in (0,4,5,17,22)
        if solid:
            wall(body,"Shell",p,q,.38,33.08)
        else:
            for j in range(n):
                w=min(.20,.55*n/width)
                wall(ribs,"Chalk",mix(p,q,j/n),mix(p,q,(j+w)/n),.38,33.08)
                r,t=mix(p,q,(j+w)/n),mix(u,v,(j+w)/n)
                wall(reveals,"Soffit",r,t,.38,33.08)
            for i in range(10):
                z=.38+i*3.27
                f,g=outward(p,q,.04)
                if k==6 and i==0:
                    # Estimated vehicle opening along Calle 58. Leave two
                    # structural bays open to the dark, recessed entry.
                    wall(bands,"Chalk",f,mix(f,g,2/n),z,z+1.31)
                    wall(bands,"Chalk",mix(f,g,4/n),g,z,z+1.31)
                    continue
                wall(deck if i in (3,8) else bands,"Chalk",f,g,z,z+1.31)
                # Sills, soffits and recessed crash rail across each opening.
                reveals.face("Shell",(*f,z+1.31),(*g,z+1.31),(*v,z+1.31),(*u,z+1.31))
                reveals.face("Soffit",(*g,z+3.27),(*f,z+3.27),(*u,z+3.27),(*v,z+3.27))
                wall(reveals,"Pewter",*outward(p,q,-.32),z+1.48,z+1.59)
        wall(parapet,"Shell",p,q,33.76,34.42)
        wall(parapet,"Soffit",*outward(q,p,.11),33.76,34.42)
        wall(parapet,"Silver",p,q,34.42,34.55)
    p,q=GARAGE[6:8]
    f,g=outward(p,q,.36)
    for j in (2,3):
        a,b=mix(f,g,j/6+.015),mix(f,g,(j+1)/6)
        wall(reveals,"Silver",a,b,3.47,3.96)
        a,b=outward(a,b,-.98)
        for i in range(9):
            wall(reveals,"Graphite",a,b,.48+i*.316,.64+i*.316)
    for part in (deck,body,ribs,bands,reveals,parapet):
        part.finish()
    roof=Part(6,"Mid Garage lift overruns")
    roof.box("Fog",-9.6,1.28,-42.11,-35.66,33.76,37.02,"Granite")
    roof.box("Shell",-13.83,-5.85,-67.02,-57.46,33.76,36.51,"Paving")
    roof.finish()
    equipment=Part(6,"Near Roof equipment and stall dividers")
    for y in (-61.65,-64.45):
        for x in (-12.8,-10.32,-7.84):
            equipment.box("Silver",x,x+1.42,y,y+1.85,36.51,37.44,"Pewter")
    for j in range(9):
        y=-84.5+j*2.49
        equipment.face("Chalk",(-15.91,y,33.8),(-10.8,y,33.8),
                       (-10.8,y+.12,33.8),(-15.91,y+.12,33.8))
    for y in (-41,-39.86,-38.72,-37.58):
        equipment.box("Pewter",-9.23,.53,y,y+.82,37.02,37.77,"Silver")
    equipment.finish()


def arrival():
    # Cut the ground floor back behind the Calle 50 kerb. Keep the upper
    # cantilever and columns at full-size, outside the traffic envelope.
    ring=narrow(TOWER,.78,.77)
    lobby=Part(2,"Recessed banking hall")
    lobby.prism("Shadow",ring,0,7.4,"Soffit")
    lobby.finish()
    facade=Part(2,"Mid Double height lobby glazing")
    bars=Part(2,"Near Lower mullions and clerestory")
    for k,(p,q) in edges(ring):
        if k==6:
            continue
        f,g=outward(p,q,.05)
        wall(facade,"Gulf" if k%2 else "Cobalt",f,g,.33,6.96)
        wall(facade,"Granite",f,g,.14,.33)
        wall(facade,"Graphite",f,g,6.96,7.38)
        u,v=outward(p,q,.10)
        for z in (3.29,5.12):
            wall(bars,"Silver",u,v,z,z+.105)
        n=max(2,round(dist(p,q)/1.52))
        for j in range(n):
            wall(bars,"Silver",mix(u,v,j/n),mix(u,v,(j+.079)/n),.33,6.95)
    facade.finish()
    bars.finish()
    footing=Part(1,"Mid Arcade pavement")
    footing.prism("Paving",[(x,min(y,20.02)) for x,y in TOWER],0,.14)
    footing.box("Paving",-20.88,-10.12,-13.62,12.53,0,.141)
    footing.box("Paving",-11.2,12.42,12.44,20.44,0,.142)
    footing.finish()
    portico=Part(2,"Mid Bank portico")
    trim=Part(2,"Near Entry doors and downlights")
    portico.box("Silver",-5.1,7.66,16.65,20.42,4.66,5.08,"Nickel")
    portico.box("Granite",-17.96,-9.42,-6.26,6.25,4.72,5.18,"Pewter")
    trim.box("Cap",-18.04,-17.95,-6.31,6.31,4.78,4.91)
    trim.box("Champagne",-5.14,7.69,20.42,20.5,4.71,4.81)
    for j in range(9):
        x=-4.42+1.42*j
        trim.box("Soffit",x,x+.14,17.6,20.24,4.56,4.66)
        trim.box("Chalk",x+.025,x+.113,19.56,19.87,4.53,4.56)
    for x,y in [(-15.98,-5.77),(-15.98,5.77),(-4.47,19.53),(7.02,19.53)]:
        col=[(x+.29*cos(j*.785398),y+.29*sin(j*.785398)) for j in range(8)]
        portico.prism("Silver",col,.14,4.72 if x<-12 else 4.66)
    for k in (0,2,4,5,8,10,12,14):
        x,y=TOWER[k]
        x,y=.926*x,.902*y
        portico.box("Fog",x-.42,x+.42,y-.45,y+.45,.14,7.4)
    portico.box("Dusk",-2.38,4.91,16.96,17.87,.15,4.66)
    portico.box("Gulf",-11.92,-10.41,-3.65,3.65,.15,4.72)
    for j in range(7):
        x=-2.38+j*1.215
        trim.box("Cap",x-.048,x+.048,17.85,17.97,.15,4.65)
        y=-3.65+j*1.215
        trim.box("Silver",-12.05,-11.90,y-.05,y+.05,.15,4.71)
    trim.box("Silver",-2.41,4.94,17.88,17.97,3.16,3.3)
    trim.box("Silver",-12.05,-11.90,-3.65,3.65,3.16,3.3)
    for x in (.99,1.57):
        trim.box("Champagne",x-.04,x+.04,17.95,18.12,.93,1.83)
    portico.finish()
    trim.finish()
    plants=Part(1,"Near Raised beds and kerbs")
    for y in (-12.6,7.38):
        plants.box("Kerb",-20.37,-18.14,y,y+4.16,.141,.62)
        for j in range(3):
            plants.box("Fern" if j==1 else "Hedge",-20.22,-18.31,
                       y+.14+j*1.30,y+1.39+j*1.30,.62,1.18+.17*(j%2))
    for x in (-10.5,8.65):
        plants.box("Shell",x,x+3.27,18.8,19.94,.142,.72)
        plants.box("Hedge",x+.12,x+3.15,18.93,19.77,.72,1.19)
    for j in range(8):
        y=-11.65+j*3.2
        plants.face("Kerb",(-20.8,y,.154),(-14.8,y,.154),(-14.8,y+.045,.154),
                    (-20.8,y+.045,.154))
    plants.finish()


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
    mesh=bpy.data.meshes.new("Global Bank | grouped finishes")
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
    arrival()
    offices()
    crown()
    garage()
    save_reopen()
    triangles=list(geometry())
    levels(triangles)
    export(triangles)


if __name__=="__main__":
    main()
