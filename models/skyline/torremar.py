"""Edificio Torre Miramar, Avenida Balboa, Calidonia.

.venv-blender/bin/python -B models/skyline/torremar.py
Plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
Observation only: Dronepicr, Panama City financial district.jpg, CC BY 3.0,
Wikimedia Commons revision 1322651543, photographed 2016-03-22.
The 48 and 16 m heights use 3.2 m per mapped level. Glazing modules,
entrance, side and back elevations, parking tiers and plant are estimates.
"""
from math import dist, pi, cos, sin
from balboa import Part, ring, build, wall, edges, mix, outward

SITE = "torremar"
COLLECTIONS = ("Office shell", "Triple glazing banks", "Paired facade piers",
               "Avenida entrance", "Cornice and penthouse", "Roof plant",
               "Five parking levels")
PALETTE = {
    "Ivory": ("Paint", "f4efe1"), "Linen": ("Paint", "dfded4"),
    "Claret": ("Paint", "793c42"), "Oxide": ("Paint", "9e5148"),
    "Chalk": ("Concrete", "cac7ba"), "Ash": ("Concrete", "a5a49d"),
    "Undercroft": ("Concrete", "736e6c"), "Paving": ("Concrete", "b5aca1"),
    "Membrane": ("Concrete", "807f7a"), "Terra": ("Concrete", "986f62"),
    "Void": ("Paint", "262932"), "Graphite": ("Metal", "303c4c"),
    "Pewter": ("Metal", "7c858a"), "Pearl": ("Metal", "c0c1b9"),
    "Bronze": ("Metal", "b18761"), "Blue steel": ("Metal", "394f62"),
    "Onyx": ("Glass", "1c2937"), "Slate": ("Glass", "324152"),
    "Marine": ("Glass", "354e60"), "Smoke": ("Glass", "465563"),
    "Cloud": ("Glass", "596b77"), "Lobby": ("Glass", "436472"),
}

parent = ring(SITE, 386567271)
office = ring(SITE, 1573432470)
garage = ring(SITE, 1573432471)
assert office == [parent[i] for i in (4,5,0,1)]
assert garage == parent[1:5]
# Work in metres across the avenue frontage and back from its street line.
# Interpolate the actual mapped widths and skew independently on each part.
W = dist(office[1], office[2])
JOIN = dist(office[1], office[0])
END = JOIN + dist(garage[3], garage[2])


def xy(x, y):
    if y <= JOIN:
        a,b,c,d = office
        t = y/JOIN
    else:
        c,d,a,b = garage
        t = (y-JOIN)/(END-JOIN)
    return mix(mix(b,a,t), mix(c,d,t), .5+x/W)


def footprint(x1, x2, y1, y2):
    return [xy(x1,y1), xy(x2,y1), xy(x2,y2), xy(x1,y2)]


def block(part, color, x1, x2, y1, y2, low, high, cap=None):
    assert x1 < x2 and y1 < y2
    part.prism(color, footprint(x1,x2,y1,y2), low, high, cap)


def plane(part, color, path, z, down=False):
    part.face(color, *((x,y,z) for x,y in (path[::-1] if down else path)))


def strip(part, color, a, b, depth, low, high):
    wall(part, color, *outward(a,b,depth), low, high)


def front(part, color, x1, x2, y, low, high):
    wall(part, color, xy(x1,y), xy(x2,y), low, high)


def interval(a,b,u,v):
    return mix(a,b,u), mix(a,b,v)


def bars(part, color, a,b,n,width,depth,low,high):
    r = width/(2*dist(a,b))
    for j in range(1,n):
        strip(part,color,*interval(a,b,j/n-r,j/n+r),depth,low,high)


def ledge(part, color, outer, inner, z, down=False):
    """Both open paths run CCW and end on the tower/garage dividing line."""
    plane(part, color, outer+inner[::-1], z, down)


def run(part, color, path, bottom, top):
    for a,b in zip(path,path[1:]):
        wall(part,color,a,b,bottom,top)


SIDE = 15.14
THROAT = 13.42
FACE = 1.43
COLUMNS = (-13.35,-4.45,4.45,13.35)
BANKS = (-8.90,0,8.90)
SILL = 4.96
PITCH = 2.74
HEAD = SILL+13*PITCH


def shell():
    body = Part(1, "Office walls and recessed street floor")
    base = footprint(-SIDE,SIDE,2.8,JOIN)
    upper = footprint(-SIDE,SIDE,FACE,JOIN)
    plane(body,"Undercroft",base,0,True)
    for i in (1,3):
        a,b = base[i],base[(i+1)%4]
        wall(body,"Chalk",a,b,0,2.21)
        wall(body,"Onyx",a,b,2.21,3.42)
        wall(body,"Linen",upper[i],upper[(i+1)%4],3.42,41.76)
    wall(body,"Lobby",base[0],base[1],0,3.42)
    plane(body,"Ash",upper[:2]+base[1::-1],3.42,True)
    a,b = upper[:2]
    wall(body,"Onyx",a,b,3.42,SILL)
    wall(body,"Graphite",a,b,SILL,HEAD)
    wall(body,"Void",a,b,HEAD,41.76)

    # Share a closed exterior at the join. There is no buried party wall
    # between the two mapped parts and no repeated ground or deck faces.
    for x1,x2 in ((SIDE,THROAT),(-THROAT,-SIDE)):
        wall(body,"Chalk",xy(x1,JOIN),xy(x2,JOIN),0,16)
    a,b = upper[2:]
    wall(body,"Linen",a,b,16,41.76)
    body.finish()

    returns = Part(1, "Side blades and outer shoulder walls")
    ribs = Part(1, "Mid Vertical return joints and inset raceways")
    joints = Part(1, "Near Aggregate panel seams")
    for sign in (-1,1):
        x1,x2 = sorted((sign*14.55,sign*15.31))
        block(returns,"Ivory",x1,x2,.74,3.55,3.38,41.6)
        # Mostly blind returns as seen above the garage. Model recessed
        # service glazing in the back third, away from the frontage.
        a,b = xy(sign*SIDE,3.6),xy(sign*SIDE,JOIN-.25)
        if sign < 0:
            a,b = b,a
        for j in range(9):
            u,v = interval(a,b,j/9,(j+1)/9)
            strip(ribs,"Ash",*interval(u,v,.935,.993),.018,3.54,41.7)
            strip(joints,"Ivory",*interval(u,v,.917,.935),.033,3.54,41.7)
            if j == (6 if sign > 0 else 2):
                strip(returns,"Graphite",u,v,.039,4.19,41.25)
                for k in range(13):
                    z = SILL+k*PITCH
                    strip(ribs,"Slate",*interval(u,v,.08,.92),.053,z,z+1.91)
                    bars(joints,"Pewter",u,v,3,.042,.071,z,z+1.91)
        for j in range(13):
            z = SILL+j*PITCH
            strip(joints,"Chalk",a,b,.026,z-.16,z-.13)
    returns.finish()
    ribs.finish()
    joints.finish()

    rear = Part(1, "Rear office ribbons above the parking roof")
    frames = Part(1, "Mid Rear glazing and ventilation slots")
    sills = Part(1, "Near Rear sills and mullions")
    for x in (9.65,0,-9.65):
        a,b = xy(x+3.91,JOIN),xy(x-3.91,JOIN)
        for j in range(4,13):
            z = SILL+j*PITCH+.34
            strip(rear,"Onyx",a,b,.022,z,z+1.53)
            strip(frames,"Marine",a,b,.039,z+.11,z+1.3)
            bars(frames,"Graphite",a,b,6,.078,.06,z,z+1.53)
            strip(sills,"Pearl",a,b,.067,z-.08,z+.025)
            bars(sills,"Pewter",a,b,6,.021,.076,z,z+1.53)
    rear.finish()
    frames.finish()
    sills.finish()


def glazing():
    # Thirteen repeated office courses between the lobby and upper strip.
    for center, name in zip(BANKS, ("Southwest","Central","Northeast")):
        bank = Part(2, name+" bank | recessed glass and bridge beams")
        grid = Part(2, "Mid "+name+" bank | five lights and double transoms")
        detail = Part(2, "Near "+name+" bank | glazing stops and vent sashes")
        x1,x2 = center-3.42,center+3.42
        for low,high in ((4.06,SILL),(HEAD,41.58)):
            block(bank,"Ivory",x1-.08,x2+.08,.66,1.58,low,high,"Chalk")
            front(grid,"Ash",x1,x2,.64,low+.09,low+.17)
        for j in range(13):
            z = SILL+j*PITCH
            front(bank,"Slate",x1,x2,1.395,z,z+1.87)
            front(bank,"Onyx",x1,x2,1.395,z+1.87,z+PITCH)
            front(bank,"Pewter",x1,x2,1.356,z+1.825,z+1.93)
            for i in range(5):
                a = x1+i*1.368
                b = a+1.368
                tint = ("Marine","Slate","Smoke","Slate","Marine","Slate","Onyx")[(i+2*j+int(center))%7]
                front(grid,tint,a+.04,b-.04,1.375,z+.08,z+1.8)
                front(detail,"Smoke" if (i+j)%4 else "Marine",a+.075,b-.075,
                      1.368,z+2.03,z+2.55)
                front(detail,"Pearl",a+.055,b-.055,1.297,z+.075,z+.101)
                if (3*i+7*j+int(center))%11 == 1:
                    front(detail,"Cloud",a+.058,b-.058,1.344,z+1.23,z+1.81)
                    front(detail,"Graphite",a+.05,b-.05,1.323,z+1.2,z+1.25)
            front(grid,"Pewter",x1,x2,1.32,z+2.57,z+2.69)
            front(detail,"Pearl",x1,x2,1.304,z+1.91,z+1.95)
            front(detail,"Graphite",x1,x2,1.311,z+2.69,z+PITCH)
        for i in range(6):
            x = x1+i*1.368
            front(bank,"Graphite",x-.054,x+.054,1.27,SILL,HEAD)
            front(grid,"Pewter",x-.036,x+.036,1.25,SILL,HEAD)
            front(detail,"Pearl",x-.036,x-.012,1.231,SILL,HEAD)
        bank.finish()
        grid.finish()
        detail.finish()


def piers():
    pair = Part(3, "Four paired ivory piers with folded claret reveals")
    caps = Part(3, "Mid Pier joints and bronze returns")
    seams = Part(3, "Near Pier cladding courses and cover strips")
    for x in COLUMNS:
        # A deep central spine joins two pale leaves with shaded side cheeks.
        block(pair,"Claret",x-1.015,x+1.015,.49,1.56,3.37,41.73)
        block(pair,"Graphite",x-.72,x+.72,.32,2.77,0,41.8)
        for direction in (-1,1):
            u,v = sorted((x+direction*.048,x+direction*.684))
            block(pair,"Ivory",u,v,.21,.56,.035,41.72)
            c,d = sorted((x+direction*.736,x+direction*.975))
            front(caps,"Oxide",c,d,.47,3.48,41.67)
            front(caps,"Bronze",c,c+.036,.45,3.49,41.66)
            for k in range(14):
                z = SILL-.09+k*PITCH
                front(seams,"Chalk",u,v,.191,z,z+.026)
            front(seams,"Linen",u,u+.075,.179,.18,41.64)
        front(caps,"Ash",x-.04,x+.04,.306,.16,41.68)
        block(caps,"Undercroft",x-.755,x+.755,.165,2.72,.012,.32,"Chalk")
        block(seams,"Pearl",x-.776,x+.776,.145,2.69,.285,.36)
    pair.finish()
    caps.finish()
    seams.finish()


def entrance():
    lobby = Part(4, "Recessed lobby and limestone shopfronts")
    canopy = Part(4, "Low entrance canopy and bronze jambs")
    doors = Part(4, "Mid Lobby doors and display bays")
    trim = Part(4, "Near Pulls, kick plates and canopy soffit")
    for x in BANKS:
        a,b = xy(x-3.66,2.8),xy(x+3.66,2.8)
        strip(lobby,"Onyx",a,b,.06,2.58,3.42)
        bars(doors,"Graphite",a,b,6,.115,.092,.08,3.36)
        bars(trim,"Pearl",a,b,6,.033,.116,.08,3.36)
        strip(doors,"Pewter",a,b,.138,2.55,2.63)
        if x:
            block(lobby,"Chalk",x-3.63,x+3.63,.86,2.89,.04,1.72,"Ivory")
            block(lobby,"Undercroft",x-3.51,x+3.51,1.07,2.77,0,.23)
            block(doors,"Linen",x-3.67,x+3.67,.81,2.96,1.66,1.79)
            for j in range(1,6):
                t = x-3.63+j*1.21
                front(trim,"Ash",t-.013,t+.013,.836,.08,1.64)
            for j in range(6):
                u,v = interval(a,b,j/6,(j+1)/6)
                strip(doors,"Marine" if j%3 else "Smoke",u,v,.04,1.79,2.51)
    block(canopy,"Paving",-3.37,3.37,.44,2.74,0,.115,"Chalk")
    block(canopy,"Graphite",-3.48,3.48,.145,2.94,2.91,3.18,"Pewter")
    block(canopy,"Ivory",-3.54,3.54,.11,2.69,3.115,3.34,"Ash")
    block(canopy,"Onyx",-2.57,2.57,2.29,2.9,.1,3.06)
    for x in (-2.52,2.52):
        block(canopy,"Bronze",x-.095,x+.095,2.09,2.97,.08,3.12)
    for i in range(4):
        x = (i-1.5)*1.204
        front(doors,"Lobby" if i in (1,2) else "Slate",x-.565,x+.565,2.263,.16,2.46)
        front(trim,"Pewter",x-.566,x+.566,2.24,.16,.315)
        front(doors,"Marine",x-.565,x+.565,2.26,2.54,2.85)
    for x in (-.16,.16):
        block(trim,"Bronze",x-.026,x+.026,2.145,2.34,.82,1.66)
    for i in range(13):
        x = (i-6)*.51
        block(trim,"Pewter",x-.03,x+.03,.25,2.31,2.872,2.94)
    front(trim,"Bronze",-3.4,3.4,.12,2.97,3.027)
    for part in (lobby,canopy,doors,trim):
        part.finish()


def cornice():
    crown = Part(5, "Overhanging cornice and dark recessed top floor")
    fins = Part(5, "Four upper mullions on cornice")
    detail = Part(5, "Mid Wraparound top glazing and fascia")
    drips = Part(5, "Near Cornice drips and sash rails")

    def rim(w,y):
        return [xy(-w,JOIN),xy(-w,y),xy(w,y),xy(w,JOIN)]

    shaft = rim(SIDE,FACE)
    slab = rim(15.48,.14)
    inset = rim(14.38,1.94)
    fascia = rim(15.19,.68)
    inside = rim(14.87,1.0)
    ledge(crown,"Undercroft",slab,shaft,41.76,True)
    run(crown,"Ivory",slab,41.76,42.36)
    ledge(crown,"Chalk",slab,inset,42.36)
    run(crown,"Onyx",inset,42.36,44.95)
    ledge(crown,"Void",fascia,inset,44.95,True)
    run(crown,"Blue steel",fascia,44.95,46.32)
    ledge(crown,"Pewter",fascia,inside,46.32)
    run(crown,"Ash",inside[::-1],45.71,46.32)
    plane(crown,"Membrane",inside,45.71)
    for path,z,h,color in ((slab,41.76,42.36,"Ivory"), (inset,42.36,44.95,"Onyx"),
                            (fascia,44.95,45.71,"Blue steel")):
        wall(crown,color,path[-1],path[0],z,h)
    # A low continuous upstand along the back edge of the inset roof.
    for l,r in ((fascia[-1],inside[-1]),(inside[0],fascia[0])):
        wall(crown,"Blue steel",l,r,45.71,46.32)
    block(fins,"Ash",-14.9,14.9,JOIN-.32,JOIN-.065,45.69,46.29,"Pearl")
    for x in COLUMNS:
        block(fins,"Graphite",x-.31,x+.31,.51,2.19,42.29,45.11)
        front(detail,"Claret",x-.19,x+.19,.49,42.38,44.94)
    for i,(a,b) in edges(inset):
        n = (15,20,15,20)[i]
        bars(detail,"Graphite",a,b,n,.099,.047,42.4,44.9)
        bars(drips,"Pewter",a,b,n,.028,.064,42.4,44.9)
        strip(detail,"Slate",a,b,.022,42.44,42.91)
        strip(drips,"Pewter",a,b,.073,44.37,44.415)
    for a,b in zip(slab,slab[1:]):
        strip(detail,"Ash",a,b,.022,41.81,41.92)
        strip(drips,"Pearl",a,b,.04,42.26,42.32)
    for a,b in zip(fascia,fascia[1:]):
        strip(detail,"Graphite",a,b,.023,44.98,45.12)
        bars(drips,"Graphite",a,b,14,.026,.041,45.12,46.29)
    for part in (crown,fins,detail,drips):
        part.finish()


def plant():
    box = Part(6, "Low offset plant room and roof cowl")
    vents = Part(6, "Mid Plant grilles and condenser housings")
    slats = Part(6, "Near Louvre blades and condenser guards")
    block(box,"Chalk",-7.15,6.18,10.83,17.18,45.67,47.84)
    block(box,"Linen",-7.31,6.34,10.69,17.32,47.74,48,"Ash")
    block(box,"Ivory",7.88,12.43,16.85,20.32,45.65,46.77,"Chalk")
    for x in (-5.28,-2.18,.92,4.02):
        front(vents,"Graphite",x-1.14,x+1.14,10.79,46.08,47.43)
        for j in range(7):
            z = 46.17+j*.17
            front(slats,"Pewter",x-1.12,x+1.12,10.744,z,z+.055)
    for y in (9,12.7,16.4):
        block(vents,"Ash",-12.93,-9.86,y-1.37,y+1.37,45.63,46.68,"Pearl")
        def fan(r):
            return [xy(-11.395+r*cos(i*pi/8),y+r*sin(i*pi/8)) for i in range(16)]
        vents.prism("Pewter",fan(1.11),46.64,46.825,"Graphite")
        slats.prism("Ash",fan(.225),46.79,46.91,"Pearl")
        for j in range(-5,6):
            x = j*.19
            half = (1.09**2-x*x)**.5
            plane(slats,"Pewter",footprint(-11.412+x,-11.378+x,y-half,y+half),46.853)
    box.finish()
    vents.finish()
    slats.finish()


def parking():
    # Short doglegs at the tower and chamfered rear corners. Keep identical
    # endpoints at the common seam as the open sides step in at each level.
    def path(step, throat=THROAT):
        w = 14.91-step
        back = END-.27-step
        return [xy(throat,JOIN),xy(throat,JOIN+2.1+step*.36),
                xy(w,JOIN+3.46),xy(w,back-1.6),xy(w-1.57,back),
                xy(-w+1.57,back),xy(-w,back-1.6),xy(-w,JOIN+3.46),
                xy(-throat,JOIN+2.1+step*.36),xy(-throat,JOIN)]

    bands = Part(7, "Garage | five continuous pale deck edges")
    shadows = Part(7, "Garage | recessed openings and roof parapet")
    supports = Part(7, "Mid Garage | concrete uprights and steel guards")
    screen = Part(7, "Near Garage | barrier rails and expansion joints")
    outer, inner, rim = path(0),path(.78),path(.28,THROAT-.28)
    # Illustrative rear vehicle entry. Keep the parking slots clear of the
    # two gates and carry the overhanging first deck over the whole recess.
    def entry(path, step):
        y = END-.27-step
        right, left = .24+step,-8.64-step
        return path[:5]+[xy(right,y),xy(right,END-2.57-step),
                         xy(left,END-2.57-step),xy(left,y)]+path[5:]

    drive = entry(outer,0)
    throat = entry(inner,.78)
    plane(bands,"Undercroft",drive,0,True)
    for k in range(5):
        z = k*3.2
        lower = drive if k == 0 else outer
        slots = throat if k == 0 else inner
        run(bands,"Linen",lower,z,z+1.34)
        # The throat sections stay on one line. Use the exposed portion
        # only when closing the short ledges at the two ends.
        ledge(bands,"Chalk",lower[1:-1],slots[1:-1],z+1.34)
        run(shadows,"Void",slots,z+1.34,z+2.84)
        ledge(bands,"Undercroft",outer[1:-1],slots[1:-1],z+2.84,True)
        run(bands,"Chalk",outer,z+2.84,z+3.2)
        for i,n in ((2,9),(4,6),(6,9)):
            if k == 0 and i == 4:
                continue
            a,b = inner[i:i+2]
            c,d = outer[i:i+2]
            strip(supports,"Graphite",a,b,.026,z+1.35,z+1.64)
            for j in range(n+1):
                t = .012+.976*j/n
                u,v = interval(a,b,t-.006,t+.006)
                supports.prism("Ash",outward(u,v,.57)+outward(v,u,.04),z+1.31,z+2.87)
            for h in (1.51,1.74,1.97):
                strip(screen,"Pewter",a,b,.607,z+h,z+h+.047)
            strip(supports,"Ash",c,d,.017,z+.08,z+.15)
            bars(screen,"Ash",c,d,n,.023,.032,z+.21,z+1.31)
            strip(screen,"Ivory",c,d,.041,z+1.265,z+1.325)
    gates = Part(7, "Recessed twin vehicle gates")
    for x in (-6.29,-2.11):
        block(gates,"Graphite",x-1.96,x+1.96,END-3.41,END-2.44,.02,2.91)
        a,b = xy(x+1.85,END-2.44),xy(x-1.85,END-2.44)
        strip(supports,"Ash",a,b,.025,.1,2.45)
        bars(supports,"Graphite",a,b,17,.07,.048,.1,2.45)
        for j in range(8):
            strip(screen,"Pewter",a,b,.064,.26+j*.28,.302+j*.28)
    for x in (-8.42,-4.2,.02):
        block(gates,"Chalk",x-.19,x+.19,END-2.56,END-.48,0,2.89)
        wall(supports,"Claret",xy(x+.18,END-.46),xy(x-.18,END-.46),.42,.68)
    gates.finish()
    # Roof behind the upper fascia. Recess a flat, weathered deck.
    ledge(bands,"Ivory",outer,rim,16)
    run(shadows,"Ash",rim[::-1],15.74,16)
    plane(shadows,"Terra",rim,15.74)
    wall(shadows,"Chalk",rim[0],rim[-1],15.74,16)
    for part in (bands,shadows,supports,screen):
        part.finish()


def model():
    shell()
    glazing()
    piers()
    entrance()
    cornice()
    plant()
    parking()


if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
