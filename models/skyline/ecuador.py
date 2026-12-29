"""Avenida Ecuador, from Avenida México to Avenida Balboa.

Plan © OpenStreetMap contributors, ODbL 1.0. Elevation from the processed
Copernicus GLO-30 surface. Planting and fittings informed by two Mapillary
captures by edward (CC BY-SA 4.0). See ecuador.sources.json and sur.md.
"""
from math import ceil, cos, dist, pi, sin, tau
import json
from pathlib import Path
import cinta as lib
from cinta import Part, bar, blend, disk, kit, left, shift, taper, unit

ROOT = Path(__file__).resolve().parent
PLAN = json.loads((ROOT/"ecuador.plan.json").read_text())
X,Z = PLAN["base"]
COLLECTIONS = ("Grass island", "Yellow kerbs", "Sidewalk",
               "Tapered palm trunks", "Fronds", "Lamps", "Bollards and drains")
COLORS = {
    "Ash": ("Concrete","cfc8b6"), "Warm ash": ("Concrete","d8d2c2"),
    "Bollard": ("Concrete","afaba1"), "Joint": ("Concrete","948f83"),
    "Kerb": ("Paint","f5bf39"), "Cut": ("Concrete","aea898"),
    "Iron": ("Metal","4a5559"), "Steel": ("Metal","8e9da0"),
    "Nickel": ("Metal","c6cfca"), "Lamp": ("Glass","fff4ce"),
    "Turf": ("Paint","80a759"), "Turf rim": ("Paint","759b4e"),
    "Deep": ("Paint","205941"), "Leaf": ("Paint","41814b"),
    "Lime": ("Paint","79ab51"), "Stem": ("Paint","729e40"),
    "Bark": ("Concrete","8d806c"), "Rings": ("Concrete","645d51"),
    "Boot": ("Concrete","ad9d80"), "Mulch": ("Concrete","685645")}


def way(n):
    return [(x-X,Z-z) for x,z in PLAN["features"]["w"+str(n)]["p"]]


# Section coordinate u runs from the paired México junctions to Balboa.
# Positive v points to the northbound side of the island.
north, south = way(380227014)[4::-1], way(384060298)[5:9]
A, B = blend(north[0],south[0],.5), blend(north[-1],south[-1],.5)
U, V = unit(A,B), left(unit(A,B))
START, END = 7.4, dist(A,B)-10.5


def project(p, direction):
    return sum((x-y)*d for x,y,d in zip(p,A,direction))


def offset(curve,u):
    for a,b in zip(curve,curve[1:]):
        s,t = project(a,U),project(b,U)
        if s<=u<=t:
            return project(blend(a,b,(u-s)/(t-s)),V)
    raise ValueError(u)


def point(u,v):
    return shift(shift(A,U,u),V,v)


def top(u,v,rise):
    p = point(u,v)
    return *p,ground(p)+rise


def strip(part,paint,a,b):
    for p,q,r,s in zip(a,a[1:],b,b[1:]):
        part.face(paint,p,r,s,q)


def edge(side,paint,p,q):
    side.face(paint,(*p[:2],p[2]-.75),(*q[:2],q[2]-.75),q,p)


def centre(u):
    return (offset(north,u)+offset(south,u))/2


def median():
    grass = Part(1,"Tapered island lawn")
    kerb = Part(2,"Continuous maize kerbs")
    previous = None
    length = END-START
    n = ceil((length-2.4)/1.8)
    fillet = [.0,.06,.2,.44,.77]
    sections = [START+k for k in fillet]
    sections += [START+1.2+i*(length-2.4)/n for i in range(n+1)]
    sections += [END-k for k in reversed(fillet)]
    for u in sections:
        # Ease the tips inwards. Cap both ends short of turning traffic.
        centreline = centre(u)
        half = offset(north,u)-centreline-3.54
        fillet = min(1,(u-START)/1.2,(END-u)/1.2)
        half *= .34+.66*max(0,1-(1-fillet)**2)**.5
        assert half>.27
        left_edge, right_edge = centreline+half, centreline-half
        row = [top(u,v,h) for v,h in (
            (right_edge,.585),(right_edge+.19,.585),(right_edge+.19,.543),
            (right_edge+.29,.543),(left_edge-.29,.543),(left_edge-.19,.543),
            (left_edge-.19,.585),(left_edge,.585))]
        if previous:
            edge(kerb,"Kerb",previous[0],row[0])
            edge(kerb,"Kerb",row[-1],previous[-1])
            for i,paint in enumerate(("Kerb","Kerb","Turf rim","Turf","Turf rim","Kerb","Kerb")):
                strip(kerb if paint=="Kerb" else grass,paint,previous[i:i+2],row[i:i+2])
        if u in (START,END):
            cap = row if u==END else row[::-1]
            for i in (0,2,3,4,6):
                edge(kerb,"Kerb",cap[i],cap[i+1])
        previous = row
    grass.finish()
    kerb.finish()


def pavement():
    deck = Part(3,"Concrete walk beside Destiny")
    seams = Part(3,"Mid Transverse slab joints")
    grilles = Part(7,"Near Recessed drain grilles")
    n = ceil((END-START)/1.55)
    def at(u,h=0):
        v = offset(south,u)
        ramp = min(1,(u-START)/2.8,(END-u)/2.8)
        z = .47+.12*ramp
        return [top(u,v-k,z+delta+h) for k,delta in
                ((6.48,-.059),(6.2,-.043),(3.81,-.014),(3.59,0))]
    a = at(START)
    for p,q in zip(a,a[1:]):
        edge(deck,"Cut",q,p)
    for j in range(1,n+1):
        u = START+j*(END-START)/n
        b = at(u)
        edge(deck,"Cut",a[0],b[0])
        edge(deck,"Kerb" if min(u-START,END-u)<13 else "Cut",b[-1],a[-1])
        for i,paint in enumerate(("Bollard","Ash" if j%4 else "Warm ash","Cut")):
            strip(deck,paint,a[i:i+2],b[i:i+2])
        if j<n:
            strip(seams,"Joint",at(u-.018,.007)[1:3],at(u+.018,.007)[1:3])
        if j%17==4:
            for i in range(8):
                v = u-.7+i*.076
                strip(grilles,"Iron",at(v,.012)[2:],at(v+.044,.012)[2:])
        a = b
    for p,q in zip(a,a[1:]):
        edge(deck,"Cut",p,q)
    for part in deck,seams,grilles:
        part.finish()


def crown(number,p,z,scale,phase):
    main = Part(5,f"Palm {number:02} · three whorls")
    tips = Part(5,f"Mid Palm {number:02} · pinnae")
    extra = Part(5,f"Near Palm {number:02} · feathered skirt")
    for k in range(14):
        angle = phase+2.4*k
        a = cos(angle),sin(angle)
        v = left(a)
        rise = .45 if k<6 else (1.16 if k<11 else 2.26)
        droop = 1.8 if k<6 else (.76 if k<11 else -.47)
        length = (3.24 if k<11 else 1.95)*scale*(1+.11*cos(k*7+phase))
        light = ("Deep","Leaf","Lime")[0 if k<5 else (1 if k<11 else 2)]

        def rib(t):
            h = rise*(2*t-t*t)-droop*t**3
            return *shift(p,a,t*length),z+scale*h

        def arc(t):
            r = rib(t)
            width = (.045+.31*sin(pi*t)**.69)*scale
            def side(sign):
                return *shift(r,v,sign*width),r[2]-width*(.7+sign*.16*sin(k))
            return [side(-1),r,side(1),(*r[:2],r[2]-width*1.05)]

        # A narrow closed lozenge keeps the shaded underside visible in
        # engines that cull back faces. Upper and lower leaves curve differently.
        previous = arc(0)
        for step in (0.23,.54,.81,1):
            row = arc(step)
            for j in range(4):
                main.face(light if j<2 else "Deep",previous[j-1],row[j-1],row[j],previous[j])
            previous = row
        main.face(light,*arc(0))
        main.face(light,*reversed(previous))
        for sign in (-1,1):
            for j in range(10):
                t = .12+j*.075
                r = rib(t)
                width = (.39+.32*sin(pi*t))*scale
                end = shift(shift(r,a,.17*length),v,sign*width)
                h = r[2]-(.42+.29*sin(k+j*.74)**2)*scale
                q = *end,h
                x,y = rib(t+.011),rib(t+.075)
                # Little folded, double-aspect leaflets with irregular tips.
                part = tips if j%2==0 else extra
                root = (*shift(x,v,sign*.12),x[2]-.099)
                shoulder = (*shift(y,v,sign*.12),y[2]-.104)
                if sign<0:
                    root,shoulder = shoulder,root
                belly = blend(blend(root,shoulder,.5),q,.36)
                b = (*belly[:2],belly[2]-.038)
                part.face(light,root,shoulder,q)
                for l,r in ((root,q),(q,shoulder),(shoulder,root)):
                    part.face("Leaf" if light=="Lime" else "Deep",l,r,b)
    for obj in main,tips,extra:
        obj.finish()


def palms():
    rings = Part(4,"Near Palm scars")
    wells = Part(1,"Mid Root wells")
    for i,(u,height) in enumerate(((13,9.6),(24.3,10.6),(37.4,8.4),(52,9.2),
                                  (67.4,8.7),(82,11.1),(93.2,10.4),
                                  (106.8,8.5),(120.3,10.2),(134.8,9.6)),1):
        phase = 4.38*i
        p = point(u,centre(u)+.17*sin(i*3.7))
        z = ground(p)+.54
        wells.prism("Mulch",disk(p,.55,10),z-.14,z+.067)
        trunk = Part(4,f"Palm {i:02} · bole and crownshaft")
        def at(t):
            return *shift(p,(cos(phase),sin(phase)),.52*t*(2-t)),z+height*t
        profile = ((-.035,.39),(.045,.295),(.32,.234),(.66,.2),
                   (.83,.204),(.94,.263),(1,.174))
        for j,((t,r),(s,d)) in enumerate(zip(profile,profile[1:])):
            tint = ("Boot","Bark","Bark","Bark","Stem","Stem")[j]
            taper(trunk,tint,at(t),at(s),r,d,8)
            if 1<=j<=3:
                for y in range(4):
                    f = .15+.23*y
                    q = t+f*(s-t)
                    radius = r+f*(d-r)
                    taper(rings,"Rings",at(q),at(q+.006),radius+.013,radius+.005,6)
        trunk.finish()
        crown(i,at(1)[:2],z+height-.06,.93+.14*sin(phase),phase)
    rings.finish()
    wells.finish()


def lights():
    poles = Part(6,"Roadside luminaires")
    housings = Part(6,"Mid Underslung lamps")
    flanges = Part(6,"Near Anchor plates")
    for u in (16,46,78,111,138):
        p = point(u,offset(south,u)-4.03)
        z = ground(p)+.57
        taper(poles,"Nickel",(*p,z-.17),(*p,z+8.72),.134,.057,8)
        poles.prism("Steel",disk(p,.178,8),z-.095,z+.3)
        q = shift(p,V,2.02)
        bar(poles,"Steel",p,q,.113,z+8.16,z+8.28)
        bar(poles,"Iron",shift(q,V,-.45),shift(q,V,.54),.41,z+8.045,z+8.235,"Nickel")
        bar(housings,"Lamp",shift(q,V,-.31),shift(q,V,.42),.31,z+7.985,z+8.066)
        flanges.prism("Iron",disk(p,.238,8),z+.012,z+.087)
        for a in disk(p,.199,4):
            flanges.prism("Steel",disk(a,.024,6),z+.082,z+.138)
    posts = Part(7,"Mid Concrete boundary posts")
    caps = Part(7,"Near Chamfered caps")
    for u in (10.7,12.5,14.3,17.7,19.5,34.1,35.9,37.7,39.5,
              124.8,126.6,128.4,130.2,132,139.8,141.6):
        p = point(u,offset(south,u)-4.06)
        z = ground(p)+.57
        taper(posts,"Bollard",(*p,z-.12),(*p,z+.53),.15,.118,8)
        taper(caps,"Ash",(*p,z+.527),(*p,z+.57),.12,.093,8)
    for part in poles,housings,flanges,posts,caps:
        part.finish()


def build():
    global ground
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    if (lib.REPO/".cache/PAUSE").exists():
        raise SystemExit("Paused")
    kit.active()
    ground = lib.environment(dict(base=PLAN["base"],id="ecuador")).ground
    kit.TITLE = "Avenida Ecuador · Calidonia"
    kit.BLEND = ROOT/"ecuador.blend"
    kit.GLB = ROOT/"ecuador.glb"
    kit.PALETTE,kit.ANGLE = COLORS,0
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. Grade from Copernicus GLO-30. Mapillary context © edward, CC BY-SA 4.0. See ecuador.sources.json."
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = "w380227014 and w384060298. Estimated median, southern pavement, palms and fittings."
    for i,s in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {s}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,3),273
    median()
    pavement()
    palms()
    lights()
    assert all(c.objects for c in kit.COLS.values())
    base = min(v.co.z for o in scene.objects for v in o.data.vertices)
    for obj in scene.objects:
        for v in obj.data.vertices:
            v.co.z -= base
        obj.data.update()
    scene["Origin"] = f"{base:.5f} m EGM2008 | X east | Y north | Z up"
    scene["BaseMetres"] = base
    kit.save_reopen()
    tris = list(kit.geometry())
    counts = []
    for i in range(3):
        z = [p[2] for tri,_,_,lod in tris if lod<=i for p in tri]
        counts.append(len(z)//3)
        assert abs(min(z))<.001
        if i==0:
            height = max(z)
        assert abs(max(z)-height)<.001
    print("PLACEMENT",json.dumps(dict(id="ecuador",groundM=round(base,5),
          heightM=round(height,5),triangles=counts,length=round(END-START,2))))
    kit.export(tris)

if __name__=="__main__":
    build()
