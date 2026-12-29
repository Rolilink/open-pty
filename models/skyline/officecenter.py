"""Balboa Office Center, Calle 27 Este. Local metres, bay toward -Y.

Plan © OpenStreetMap contributors, Geofabrik Panama 2026-12-26, ODbL 1.0.
w383708460 v4 and w1328644311–13 v1. Heights estimated at 3.2 m/level.
Reported observations from Virpana, Mercado de Mariscos de la Ciudad de
Panamá (2025-10-26, Commons rev 1285449685, CC0) and RB Photo (2025-01-20,
CC BY 2.0) inform the pale core, dark reveal, glass bands and roof boxes.
Identification and proportions approximate. Original geometry throughout.
Street elevations, hidden sides, roof layout, colours and details estimated.
See officecenter.sources.json for site credits.
"""
from math import dist
from oeste import Part, ring, build, wall, outward, mix, edges

SITE = "officecenter"
BASE = ring(SITE, 383708460)
TOWER = ring(SITE, 1328644311)
CORNER = ring(SITE, 1328644312)
WING = ring(SITE, 1328644313)
STEP = 3.2
DECK, TOP = 10*STEP, 40*STEP
EAVE, ROOF = 126.98, 126.48
COLLECTIONS = (
    "Ten level plinth", "Ventilated screens", "Street glazing",
    "Avenue entrance", "Office wings and core", "Curtain wall", "Roof plant",
)
PALETTE = {
    "Chalk": ("Paint", "eaece9"), "Mist": ("Paint", "d7dfe0"),
    "Core": ("Paint", "dfe2e1"), "Return": ("Paint", "bdc9ce"),
    "Soffit": ("Concrete", "929fa4"), "Shell": ("Concrete", "d6d3c9"),
    "Basalt": ("Concrete", "505d65"), "Pavers": ("Concrete", "b4afa4"),
    "Deck": ("Concrete", "a2adb1"), "Joint": ("Concrete", "bfc6c6"),
    "Reveal": ("Glass", "12242d"), "Tide": ("Glass", "163a44"),
    "Lagoon": ("Glass", "28505b"), "Bay": ("Glass", "325e6d"),
    "Surf": ("Glass", "396675"), "Cloud": ("Glass", "486f80"),
    "Slate": ("Glass", "415e75"), "Rain": ("Glass", "344f64"),
    "Lobby": ("Glass", "223e4b"), "Transom": ("Glass", "527687"),
    "Ink": ("Metal", "223646"), "Steel": ("Metal", "566f7d"),
    "Zinc": ("Metal", "8fa3ac"), "Silver": ("Metal", "c5d0d1"),
    "Bronze": ("Metal", "ae8053"), "Brass": ("Metal", "dfb477"),
    "Louvre": ("Metal", "6f838b"), "Plant": ("Metal", "2a435a"),
}


def inset(path, depth):
    """Intersect parallel offsets, including at the shallow parent bends."""
    normals = []
    for _, (a,b) in edges(path):
        x,y = outward(a,b,-1)[0]
        normals.append((x-a[0],y-a[1]))
    result = []
    for i,(x,y) in enumerate(path):
        u,v = normals[i-1]
        s,t = normals[i]
        k = depth/(1+u*s+v*t)
        result.append((x+k*(u+s), y+k*(v+t)))
    return result


def lid(part, color, path, z, down=False):
    part.face(color, *((x,y,z) for x,y in (path[::-1] if down else path)))


def fold(part, color, path, z, other, h):
    """Outside to inside makes a coping, inside to outside a soffit."""
    for i,(a,b) in edges(path):
        part.face(color, (*a,z), (*b,z), (*other[(i+1)%len(path)],h), (*other[i],h))


def span(line, start, end, depth=0):
    a,b = outward(*line,depth)
    length = dist(a,b)
    return mix(a,b,start/length), mix(a,b,end/length)


def trim(part, color, line, l,r, z,t, depth):
    wall(part,color,*span(line,l,r,depth),z,t)


def bar(part, color, line, l,r, z,t, depth, back=None, cap=None):
    if back is None:
        # Stagger buried faces where applied members cross.
        back = -.027-.13*depth
    a,b = span(line,l,r,depth)
    c,d = span(line,l,r,back)
    part.prism(color,[a,b,d,c],z,t,cap)


def post(part, color, line, l,r, z,t, depth):
    """Three visible sides of a member embedded at the head, foot and back."""
    a,b = span(line,l,r,depth)
    c,d = span(line,l,r,-.02)
    for u,v in ((c,a),(a,b),(b,d)):
        wall(part,color,u,v,z,t)


def plinth():
    # The three parts share a continuous perimeter. Only the two lower
    # footprints need exposed deck faces outside the tall part at 32 m.
    body = Part(1,"Continuous foundation and two setback roofs")
    street = inset(BASE,.64)
    garage = inset(BASE,.54)
    lid(body,"Basalt",BASE,0,True)
    # Opaque through .86 m except for the solid stair profile at the door.
    # First tread .18 m above datum, above the estimated .01–.13 m soil.
    fold(body,"Basalt",BASE,0,BASE,.18)
    for i,(a,b) in edges(BASE):
        c,d = street[i],street[(i+1)%len(street)]
        if i==1:
            stairs(body,(a,b),(c,d))
        else:
            wall(body,"Basalt",a,b,.18,.86)
            lid(body,"Pavers",[a,b,d,c],.86)
    fold(body,"Soffit",street,4.72,BASE,4.72)
    fold(body,"Shell",BASE,4.72,BASE,5.27)
    fold(body,"Mist",BASE,5.27,garage,5.27)
    fold(body,"Soffit",garage,31.44,BASE,31.44)
    fold(body,"Chalk",BASE,31.44,BASE,DECK)
    for path in (CORNER,WING):
        lid(body,"Deck",path,DECK)
    body.finish()
    shops(street)
    screens(garage)


def stairs(body, front, shop):
    x = dist(*shop)/2
    low = span(shop,x-2.15,x+2.15,.64)
    # The entrance axis follows the second mapped bay edge exactly.
    for a,b,c,d in ((front[0],low[0],shop[0],mix(*shop,(x-2.15)/dist(*shop))),
                    (low[1],front[1],mix(*shop,(x+2.15)/dist(*shop)),shop[1])):
        wall(body,"Basalt",a,b,.18,.86)
        lid(body,"Pavers",[a,b,d,c],.86)
    steps = Part(4,"Recessed four riser stone flight")
    # Each cheek closes the difference between landing and tread.
    a,b = span(low,0,4.3,-.36)
    lid(steps,"Pavers",[low[0],low[1],b,a],.18)
    wall(steps,"Basalt",low[0],a,.18,.86)
    wall(steps,"Basalt",b,low[1],.18,.86)
    for j in range(4):
        z = .18+.17*j
        a,b = span(low,0,4.3,-.36*(j+1))
        c,d = span(low,0,4.3,-.36*(j+2))
        wall(steps,"Shell",a,b,z,z+.17)
        lid(steps,"Pavers",[a,b,d,c],z+.17)
        if j<3:
            wall(steps,"Basalt",a,c,z+.17,.86)
            wall(steps,"Basalt",d,b,z+.17,.86)
    steps.finish()


def screens(path):
    field = Part(2,"Nine tiers of shadow slots and pale spandrels")
    ribs = Part(2,"Mid Screen piers and bronze entrance blades")
    blades = Part(2,"Near Folded exhaust louvres and drip edges")
    pitch = (31.44-5.27)/9
    for i,line in edges(path):
        w = dist(*line)
        bays = max(1,round(w/4.55))
        for j in range(9):
            z = 5.27+j*pitch
            wall(field,"Mist",*line,z,z+.96)
            wall(field,"Ink",*line,z+.96,z+pitch)
            bar(blades,"Silver",line,.092,w-.092,z+.84,z+.97,.26)
            # Sloped metal blades fold down to a short vertical nose.
            for k in range(5):
                h = z+1.16+.36*k
                a,b = span(line,.07,w-.07)
                c,d = span(line,.07,w-.07,.195)
                blades.face("Louvre",(*c,h),(*d,h),(*b,h+.115),(*a,h+.115))
                wall(blades,"Zinc",c,d,h-.054,h)
                blades.face("Steel",(*a,h+.065),(*b,h+.065),(*d,h-.054),(*c,h-.054))
                blades.face("Steel",(*a,h+.065),(*c,h-.054),(*c,h),(*a,h+.115))
                blades.face("Steel",(*d,h-.054),(*b,h+.065),(*b,h+.115),(*d,h))
        for j in range(bays):
            x = (j+.5)*w/bays
            if i==1 and j==bays//2:
                for k in range(-4,5):
                    u = x+k*.45
                    post(ribs,"Bronze",line,u-.055,u+.055,5.24,31.48,.49)
            else:
                post(blades,"Steel",line,x-.05,x+.05,5.23,31.47,.225)
            x = j*w/bays
            post(ribs,"Chalk",line,x+.035,x+.39,5.2,31.52,.48)
        if i in (1,2,4,6):
            post(ribs,"Core",line,w-.39,w-.035,5.22,31.49,.46)
    for part in (field,ribs,blades):
        part.finish()


def shops(path):
    shell = Part(3,"Shopfronts and service bays")
    frame = Part(3,"Mid Stone arcades and shop windows")
    fine = Part(3,"Near Retail transoms kick plates and shutter slats")
    for i,line in edges(path):
        w = dist(*line)
        runs = [line]
        if i==1:
            x = w/2
            entrance(span(line,x-4.8,x+4.8))
            runs = [span(line,0,x-4.8),span(line,x+4.8,w)]
        for run in runs:
            width = dist(*run)
            count = max(1,round(width/4.6))
            service = i in (3,4,5)
            wall(shell,"Steel" if service else "Lobby",*run,.86,4.72)
            trim(frame,"Rain" if service else "Transom",run,0,width,3.44,4.72,.036)
            trim(fine,"Basalt",run,0,width,.86,1.04,.03)
            for j in range(count):
                bay = span(run,width*j/count,width*(j+1)/count)
                b = dist(*bay)
                post(frame,"Shell",bay,.03,.45,.83,4.77,.5)
                bar(fine,"Basalt",bay,.018,.465,.82,1.25,.535)
                bar(fine,"Ink",bay,.42,b,3.35,3.5,.17)
                if service:
                    for k in range(11):
                        h = 1.13+k*.2
                        trim(fine,"Ink",bay,.45,b-.05,h,h+.037,.04)
                else:
                    for k in range(1,4):
                        x = .45+(b-.45)*k/3
                        bar(fine,"Zinc",bay,x-.034,x+.034,1.02,4.74,.095)
                    trim(fine,"Silver",bay,.45,b,1.04,1.115,.045)
                    for h in (1.88,1.98):
                        trim(fine,"Cloud",bay,.45,b,h,h+.034,.035)
    for part in (shell,frame,fine):
        part.finish()


def entrance(line):
    lobby = Part(4,"Splayed lobby and folded marquee")
    portal = Part(4,"Mid Stone jambs and bronze door surround")
    detail = Part(4,"Near Paired pulls floor inlay and canopy lighting")
    a,b = line
    c,d = span(line,1.2,8.4,-2.62)
    court = [a,b,d,c]
    l,r = span(line,2.65,6.95)
    u,v = span(line,2.65,6.95,-1.16)
    lid(lobby,"Pavers",[a,l,u,v,r,b,d,c],.86)
    lid(lobby,"Soffit",court,4.72,True)
    for side in ((a,c),(d,b)):
        wall(lobby,"Lagoon",*side,.86,4.72)
        w = dist(*side)
        bar(portal,"Shell",side,.08,w-.08,.82,1.19,.115)
        for f in (.05,.5,.95):
            bar(detail,"Silver",side,f*w-.04,f*w+.04,.84,4.75,.09)
        trim(detail,"Zinc",side,.04,w-.04,3.32,3.42,.058)
    doors = c,d
    for l,r,finish in ((0,2.4,"Bay"),(2.4,4.8,"Lobby"),(4.8,7.2,"Bay")):
        wall(lobby,finish,*span(doors,l,r),.86,3.36)
    wall(lobby,"Transom",*doors,3.36,4.72)
    for x in (1.2,2.4,3.6,4.8,6):
        bar(portal,"Silver",doors,x-.04,x+.04,.81,4.74,.08)
    for l,r in ((2.21,2.38),(4.82,4.99)):
        bar(portal,"Bronze",doors,l,r,.82,3.53,.245)
    bar(portal,"Bronze",doors,2.19,5.01,3.34,3.55,.26)
    bar(detail,"Steel",doors,.015,7.185,3.32,3.42,.12,-.068)
    trim(detail,"Silver",doors,.06,7.14,.87,1.0,.051)
    for h in (1.87,1.97):
        trim(detail,"Cloud",doors,.06,7.14,h,h+.035,.048)
    for x in (3.42,3.78):
        bar(detail,"Brass",doors,x-.027,x+.027,1.52,2.57,.196,.14)
        for h in (1.58,2.47):
            bar(detail,"Bronze",doors,x-.02,x+.02,h,h+.045,.17)
    # Cantilever back into the vestibule, with a chamfered leading edge.
    nose = [*span(line,.54,9.06,.57),span(line,0,9.42,.24)[1],
            *reversed(span(line,.93,8.67,-2.74)),span(line,.18,1,.24)[0]]
    lobby.prism("Bronze",nose,3.63,3.9,"Zinc")
    bar(portal,"Brass",line,.57,9.03,3.8,3.86,.592,.51)
    for x in (.32,9.28):
        bar(portal,"Shell",line,x-.225,x+.225,.815,3.66,.282,-.36)
        bar(detail,"Basalt",line,x-.247,x+.247,.81,1.2,.31,-.39)
    for k in range(25):
        x = 1.2+k*.3
        bar(detail,"Brass" if k in (6,18) else "Bronze",line,
            x-.057,x+.057,3.56,3.67,.41,-2.51)
    for x in (2.4,3.6,4.8,6,7.2):
        bar(detail,"Basalt",line,x-.013,x+.013,.835,.877,-1.18,-2.61)
    for part in (lobby,portal,detail):
        part.finish()


def tower():
    path = inset(TOWER,.46)
    mass = Part(5,"Pale southwest core and stepped blue office wings")
    piers = Part(5,"Mid Framed corner slit and wing piers")
    joints = Part(5,"Near Core edge reveals and precast joints")
    belts = Part(6,"Mid Slate shadow bands and flush bay spandrels")
    mullions = Part(6,"Near Curtain wall pressure caps and transoms")
    panes = Part(6,"Near Tinted vision lights and blinds")
    fold(mass,"Deck",TOWER,DECK,path,DECK)
    for i,line in edges(path):
        w = dist(*line)
        # Runs measured from the inland end on the long southwest face.
        # Leave the central field intact even at the closest distance.
        if i==4:
            left,right = .16*w,.855*w
            wall(mass,"Core",*span(line,left,right),DECK,EAVE)
            wall(mass,"Reveal",*span(line,right,right+.86),DECK,EAVE)
            for x in (left+.15,right-.15):
                post(piers,"Chalk",line,x-.14,x+.14,31.98,EAVE+.02,.4)
            for x in (left+.56,right-.56):
                trim(joints,"Joint",line,x-.024,x+.024,DECK,EAVE,.018)
            for j in range(1,10):
                z = DECK+j*3*STEP
                trim(joints,"Joint",line,left+.3,right-.3,z,z+.035,.021)
            runs = [(0,left,1),(right+.86,w,1)]
        else:
            runs = [(0,w,(2,2,3,1,0,1,1,5,11,3)[i])]
        for start,end,n in runs:
            width = (end-start)/n
            aft = i in (0,1,2,3,9) or (i==4 and start==0)
            slit = i in (5,6) or (i==4 and start>0)
            for k in range(n):
                x = start+k*width
                accent = i==8 and k in (3,7)
                if slit or (i==7 and k==0):
                    color = "Tide"
                elif aft:
                    color = ("Slate","Rain","Slate")[k%3]
                elif accent:
                    color = "Lagoon"
                else:
                    color = ("Bay","Surf","Bay","Bay","Surf")[k%5]
                cell = span(line,x,x+width)
                wall(mass,color,*cell,DECK,EAVE)
                if k:
                    solid = i==8 and k in (3,4,7,8)
                    radius = .205 if solid else .068
                    post(piers,"Mist" if solid else "Zinc",line,x-radius,x+radius,
                        31.96,EAVE+.04,.42 if solid else .215)
                count = max(2,round(width/1.46))
                for m in range(count):
                    l,r = x+width*m/count,x+width*(m+1)/count
                    if m:
                        post(mullions,"Steel" if not slit else "Ink",line,
                            l-.032,l+.032,31.97,EAVE+.03,.085)
                    # Sparse shade variations within the continuous glass.
                    for floor in range(30):
                        sample = (37*m+23*i+floor*floor*3+floor*(k+11)+k*7)%29
                        if sample>4 or slit or color=="Tide":
                            continue
                        z = DECK+floor*STEP
                        tint = ("Rain" if sample<3 else "Slate") if aft else (
                            "Bay" if sample<2 else "Cloud")
                        if tint!=color:
                            trim(panes,tint,line,l+.025,r-.025,z+.76,
                                 min(z+3.08,EAVE-.06),.021)
            if slit or i==7:
                for x in (start+.28,end-.28):
                    post(piers,"Chalk",line,x-.24,x+.24,31.95,EAVE+.06,.445)
            # Deep, returned eyebrows across the rear. The wider bay
            # elevation has only fine dark floor lines and steel caps.
            for j in range(30):
                z = DECK+j*STEP
                if aft:
                    trim(belts,"Ink",line,start,end,z+.09,z+.81,.048)
                    bar(mullions,"Return",line,start+.38,end-.38,
                        z+.68,z+.84,.35,-.045,"Silver")
                else:
                    trim(belts,"Tide" if not slit else "Reveal",line,start,end,
                         z+.08,z+(.43 if i==7 else .59),.044)
                    trim(mullions,"Steel",line,start,end,z+.08,z+.152,.062)
                if j<29:
                    trim(mullions,"Ink" if aft else "Lagoon",line,start,end,
                         z+2.98,z+3.052,.052)
    for part in (mass,piers,joints,belts,mullions,panes):
        part.finish()


def roof():
    rim = Part(7,"Flat stepped parapet and offset mechanical rooms")
    trimwork = Part(7,"Mid Mechanical fascias and roof service spine")
    vents = Part(7,"Near Intake grilles and standing seams")
    inside = inset(TOWER,.72)
    fold(rim,"Soffit",inset(TOWER,.46),EAVE,TOWER,EAVE)
    fold(rim,"Mist",TOWER,EAVE,TOWER,127.22)
    fold(rim,"Chalk",TOWER,127.22,inside,127.22)
    fold(rim,"Return",inside,127.22,inside,ROOF)
    lid(rim,"Deck",inside,ROOF)
    for x,y,w,d,h in ((-9.8,-12.4,11.9,13.6,TOP),(2.9,-8.7,6.8,15.4,127.77),
                      (-4.7,3.2,6.4,9.2,127.66)):
        rim.box("Plant",x,x+w,y,y+d,ROOF-.05,h,"Rain")
        trimwork.box("Ink",x-.085,x+w+.085,y-.085,y+d+.085,h-.22,h-.065)
        for j in range(1,round(w) if h<TOP else 1):
            u = x+j*w/round(w)
            vents.box("Steel",u-.026,u+.026,y+.09,y+d-.09,h-.04,h+.034)
        for _,line in edges([(x,y),(x+w,y),(x+w,y+d),(x,y+d)]):
            length = dist(*line)
            for k in range(4):
                z = ROOF+.17+.16*k
                trim(vents,"Steel",line,.5,length-.5,z,z+.057,.046)
    trimwork.box("Steel",-.96,.16,-25,-12.31,ROOF-.09,126.83,"Zinc")
    trimwork.box("Steel",3.2,4.06,6.61,22.6,ROOF-.09,126.89,"Zinc")
    for part in (rim,trimwork,vents):
        part.finish()


def model():
    plinth()
    tower()
    roof()


if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
