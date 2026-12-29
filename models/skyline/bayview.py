"""P.H. Bay View, Marañón. Local metres, Avenida Haití toward +Y.

Plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
w386567273 v3 and w1310777929–34 v2. Tagged 24 and 7 levels, flat roofs.
Visual observations from Makelelecba, Panama City panorama.jpg (2020-02-04,
Commons page 92939937, CC BY-SA 4.0): pale curved bands, recessed lights,
fine rails, twin service stacks, closely divided oval and dark upper screen.
The raised oval is a silhouette estimate. Five additional facade repeats
carry the existing rhythm upward without implying extra occupied levels.
Original mesh. Heights, setbacks within the outlines, floor spacing, colours,
unseen elevations, podium, entrance, terrain allowance and roof details
are design estimates. See bayview.sources.json for the site register.
"""
from math import dist
from maranon import Part, ring, build, wall, outward, mix, edges, SITES

SITE = "bayview"
LOT = ring(SITE, 386567273)
WEST, EAST, OVAL, LEFT, RIGHT, COURT = (
    ring(SITE, way) for way in range(1310777929, 1310777935)
)
PLINTH, SOFFIT, DECK = 1.52, 5.28, 22.4
FIRST_TREAD = .88  # Frontage grade .77101–.84131 m above local zero
WING_TOP = SITES[SITE]["wingHeightM"]
OVAL_TOP = SITES[SITE]["heightM"]
FLOORS = 24 - 7
COLLECTIONS = (
    "Perimeter and deck", "Podium galleries", "Avenida Haití arrival",
    "West apartments", "East apartments", "Oval curtain wall", "Roof terraces",
)
PALETTE = {
    "Porcelain": ("Paint", "f6f6f1"), "Lime": ("Paint", "e9ebe7"),
    "Pearl": ("Paint", "d6dcda"), "Fog": ("Paint", "bdc8cb"),
    "Chalk": ("Paint", "fefefe"), "Shade": ("Concrete", "8c9aa0"),
    "Shell": ("Concrete", "d9d1c3"), "Travertine": ("Concrete", "c4b8a6"),
    "Sand": ("Concrete", "e0cbb0"), "Apricot": ("Concrete", "eeceb4"),
    "Basalt": ("Concrete", "535f64"), "Lava": ("Concrete", "34434c"),
    "Roof": ("Concrete", "e5e6df"), "Ochre": ("Concrete", "cdb59e"),
    "Abyss": ("Glass", "162c38"), "Deep": ("Glass", "243d4b"),
    "Fjord": ("Glass", "344f5e"), "Harbour": ("Glass", "456477"),
    "Breeze": ("Glass", "5e7988"), "Haze": ("Glass", "758f9d"),
    "Lagoon": ("Glass", "2d5361"), "Surf": ("Glass", "537e8a"),
    "Blue aluminium": ("Metal", "a4bdce"),
    "Nickel": ("Metal", "afbec2"), "Silver": ("Metal", "d5ddde"),
    "Pewter": ("Metal", "798b92"), "Steel": ("Metal", "4b606b"),
    "Bronze": ("Metal", "aa7350"), "Honey": ("Metal", "dbb17c"),
    "Ink": ("Metal", "243540"), "Crown": ("Metal", "244844"),
}


def inset(path, depth):
    """Mitre consecutive offsets, retaining every mapped break."""
    normals = []
    for _, (a,b) in edges(path):
        x,y = outward(a,b,-1)[0]
        normals.append((x-a[0], y-a[1]))
    result = []
    for i,(x,y) in enumerate(path):
        a,b = normals[i-1]
        c,d = normals[i]
        k = depth/(1+a*c+b*d)
        result.append((x+k*(a+c), y+k*(b+d)))
    return result


def cap(part, finish, path, z, down=False):
    part.face(finish, *((x,y,z) for x,y in (path[::-1] if down else path)))


def fold(part, finish, path, z, other, h, run=None):
    for i,(a,b) in edges(path):
        if run is None or i in run:
            j = (i+1) % len(path)
            part.face(finish, (*a,z), (*b,z), (*other[j],h), (*other[i],h))


def span(line, l, r, d=0):
    p,q = outward(*line,d)
    w = dist(p,q)
    return mix(p,q,l/w), mix(p,q,r/w)


def trim(part, finish, line, l,r, z,t, d):
    wall(part,finish,*span(line,l,r,d),z,t)


def beam(part, finish, line, l,r, z,t, d, back=-.03):
    a,b = span(line,l,r,d)
    c,e = span(line,l,r,back)
    part.prism(finish,[a,b,e,c],z,t)


def pier(part, finish, line, x, width, z,t, d):
    """Three sides, embedded in the wall and both bounding slabs."""
    a,b = span(line,x-width/2,x+width/2,d)
    c,e = span(line,x-width/2,x+width/2,-.015)
    for side in ((c,a),(a,b),(b,e)):
        wall(part,finish,*side,z,t)


def podium():
    body = Part(1,"Continuous basalt footing and cantilevered plinth")
    deck = Part(1,"Three mapped terraces around the apartment plans")
    street = inset(LOT,.94)
    screen = inset(LOT,.67)
    cap(body,"Basalt",LOT,0,True)
    # The only interruption in the upper course is the entrance approach.
    ordinary = set(range(len(LOT))) - {20}
    fold(body,"Basalt",LOT,0,LOT,PLINTH,ordinary)
    fold(body,"Travertine",LOT,PLINTH,street,PLINTH,ordinary)
    fold(body,"Shade",street,SOFFIT,LOT,SOFFIT)
    fold(body,"Shell",LOT,SOFFIT,LOT,5.74)
    fold(body,"Pearl",LOT,5.74,screen,5.74)
    fold(body,"Shade",screen,21.79,LOT,21.79)
    fold(body,"Porcelain",LOT,21.79,LOT,DECK)
    # A low, solid upstand protects the entire podium terrace.
    guard = Part(1,"Mid Perimeter terrace wall")
    curb = inset(LOT,.22)
    fold(guard,"Lime",LOT,DECK,LOT,DECK+1.04)
    fold(guard,"Porcelain",LOT,DECK+1.04,curb,DECK+1.04)
    fold(guard,"Pearl",curb,DECK+1.04,curb,DECK)
    guard.finish()
    for path in (LEFT,RIGHT):
        cap(deck,"Apricot",path,DECK)
    # Two bridges between corresponding vertices split the annulus. The
    # inner ring winds clockwise, leaving the entire oval footprint open.
    cap(deck,"Sand",COURT[5:18]+OVAL[10:1:-1],DECK)
    cap(deck,"Sand",COURT[17:]+COURT[:6]+OVAL[2::-1]+OVAL[:9:-1],DECK)
    body.finish()
    deck.finish()
    galleries(screen)
    storefront(street)


def galleries(path):
    backing = Part(2,"Six recessed podium levels")
    frame = Part(2,"Mid Gallery returns and intermediate bands")
    detail = Part(2,"Near Vent blades and split apron reveals")
    edge,back = inset(LOT,.28),inset(LOT,.72)
    face,groove = inset(LOT,.63),inset(LOT,.254)
    for i,line in edges(path):
        w = dist(*line)
        n = max(1,round(w/5.35))
        for k in range(n):
            l,r = k*w/n,(k+1)*w/n
            solid = i in (2,5,12,15,18) or (n>=7 and k%7==3)
            trim(backing,"Pearl" if solid else ("Deep","Fjord","Deep")[k%3],
                 line,l,r,5.74,21.79,0)
            x = l+.29
            if w/n>1.2:
                pier(frame,"Lime",line,x,.36,5.71,21.82,.56)
                if not solid:
                    pier(detail,"Steel",line,(l+r)/2,.095,5.70,21.83,.18)
                    for j in range(6):
                        z = 5.74+j*2.675
                        for u in (.42,.78):
                            trim(detail,"Pewter",line,l+.48,r-.04,z+u,z+u+.105,.12)
    for j in range(1,6):
        z = 5.74+j*2.675
        fold(backing if j==3 else frame,"Fog",face,z-.28,face,z+.56)
        ribbon(detail,edge,back,range(len(path)),z-.24,z+.48)
        fold(detail,"Shade",groove,z+.29,groove,z+.335)
    backing.finish()
    frame.finish()
    detail.finish()


def storefront(path):
    shops = Part(2,"Street bays and service doors")
    uprights = Part(2,"Mid Limestone jambs")
    glazing = Part(2,"Near Shopfront transoms and aluminium fins")
    for i,line in edges(path):
        if i==20:
            arrival(line)
            continue
        w = dist(*line)
        n = max(1,round(w/5.2))
        for k in range(n):
            l,r = k*w/n,(k+1)*w/n
            service = (i==17 and k in (2,3)) or (i==0 and k==5)
            finish = "Steel" if service else ("Lagoon","Fjord","Deep")[k%3]
            trim(shops,finish,line,l,r,PLINTH,SOFFIT,0)
            if r-l<1.35:
                continue
            pier(uprights,"Shell",line,l+.34,.46,PLINTH-.03,SOFFIT+.02,.61)
            if service:
                for j in range(15):
                    z = PLINTH+.18+.225*j
                    trim(glazing,"Pewter",line,l+.58,r-.02,z,z+.04,.065)
                continue
            beam(glazing,"Basalt",line,l+.46,r-.02,PLINTH-.05,1.88,.22,-.06)
            trim(glazing,"Nickel",line,l+.5,r-.01,4.29,4.39,.15)
            for f in (.33,.66,.98):
                pier(glazing,"Silver",line,l+.56+f*(r-l-.57),.074,1.82,5.33,.093)
            trim(glazing,"Breeze",line,l+.53,r-.01,4.4,5.25,.039)
            trim(glazing,"Nickel",line,l+.57,r-.015,2.65,2.69,.046)
    for part in (shops,uprights,glazing):
        part.finish()


def arrival(line):
    hall = Part(3,"Haití splayed vestibule and floating-edge canopy")
    doors = Part(3,"Mid Bronze portal with paired door leaves")
    detail = Part(3,"Near Pulls fanlights floor joints and slatted soffit")
    w = dist(*line)
    a,b = line
    c,d = span(line,(w-6)/2,(w+6)/2,-3.58)
    court = [a,b,d,c]
    # Cut the stair directly into the footing. The single notched face
    # keeps the full bottom edge shared with the continuous basement.
    front = LOT[20],LOT[21]
    centre = dist(*front)/2
    rows = [span(front,centre-2.16,centre+2.16,-2.64*i/4) for i in range(5)]
    p,q = rows[0]
    u,v = rows[-1]
    hall.face("Basalt",(*front[0],0),(*front[1],0),(*front[1],PLINTH),
              (*q,PLINTH),(*q,FIRST_TREAD),(*p,FIRST_TREAD),
              (*p,PLINTH),(*front[0],PLINTH))
    cap(hall,"Travertine",[front[0],p,u,v,q,front[1],b,d,c,a],PLINTH)
    left,right = [(*p,FIRST_TREAD)],[(*q,FIRST_TREAD)]
    rise = (PLINTH-FIRST_TREAD)/4
    for i,((l,r),(s,t)) in enumerate(zip(rows,rows[1:])):
        z,h = FIRST_TREAD+i*rise,FIRST_TREAD+(i+1)*rise
        cap(hall,"Shell",[l,r,t,s],z)
        wall(hall,"Travertine",s,t,z,h)
        left.extend([(*s,z),(*s,h)])
        right.extend([(*t,z),(*t,h)])
    hall.face("Travertine",*left,(*p,PLINTH))
    hall.face("Travertine",(*q,PLINTH),*reversed(right))
    cap(hall,"Shade",court,SOFFIT,True)
    for side in ((a,c),(d,b)):
        width = dist(*side)
        wall(hall,"Lagoon",*side,PLINTH,SOFFIT)
        for j in range(1,4):
            pier(doors,"Honey",side,width*j/4,.065,1.49,5.32,.105)
        beam(doors,"Lava",side,.04,width-.04,1.46,1.85,.16,-.08)
        trim(detail,"Breeze",side,.06,width-.1,4.16,5.25,.044)
    rear = c,d
    for l,r,finish in ((0,1.8,"Surf"),(1.8,4.2,"Abyss"),(4.2,6,"Surf")):
        wall(hall,finish,*span(rear,l,r),PLINTH,4.07)
    wall(hall,"Harbour",c,d,4.07,SOFFIT)
    for x in (.9,1.8,3,4.2,5.1):
        pier(doors,"Silver",rear,x,.067,1.48,5.31,.085)
    for x in (1.71,4.29):
        beam(doors,"Bronze",rear,x-.09,x+.09,1.45,4.15,.26,-.12)
    beam(doors,"Bronze",rear,1.59,4.41,4.06,4.27,.28,-.17)
    beam(detail,"Nickel",rear,.07,5.93,4.03,4.12,.13,-.05)
    for z in (1.55,2.56,2.65):
        trim(detail,"Silver",rear,.09,5.91,z,z+.046,.041)
    for x in (2.82,3.18):
        beam(detail,"Honey",rear,x-.026,x+.026,2.14,3.27,.21,.15)
        for z in (2.22,3.14):
            beam(detail,"Bronze",rear,x-.021,x+.021,z,z+.046,.175,-.07)
    # The leading bevel and columns remain inside the cadastral edge.
    nose = [*span(line,.42,w-.42,.84),span(line,0,w-.09,.51)[1],
            *reversed(span(line,.76,w-.76,-3.69)),span(line,.09,1,.51)[0]]
    hall.prism("Bronze",nose,4.51,4.82,"Steel")
    beam(doors,"Honey",line,.46,w-.46,4.65,4.76,.862,.81)
    for x in (.42,w-.42):
        beam(doors,"Shell",line,x-.205,x+.205,1.43,4.57,.4,-.49)
        beam(detail,"Lava",line,x-.235,x+.235,1.4,1.88,.44,-.53)
    for k in range(23):
        x = w/2+(k-11)*.24
        beam(detail,"Honey" if k%6==2 else "Bronze",line,x-.047,x+.047,
             4.439,4.54,.52,-3.43)
    for k in range(-2,3):
        x = w/2+k*.94
        beam(detail,"Basalt",line,x-.012,x+.012,1.5,1.529,-1.76,-3.56)
    for part in (hall,doors,detail):
        part.finish()


def ribbon(part, path, back, run, z, t):
    """Continuous slab edge, including the soffit, top and two end returns."""
    fold(part,"Shade",back,z,path,z,run)
    fold(part,"Porcelain",path,z,path,t,run)
    fold(part,"Pearl",path,t,back,t,run)
    if len(run)<len(path):
        i,j = run.start,run.stop % len(path)
        wall(part,"Lime",back[i],path[i],z,t)
        wall(part,"Lime",path[j],back[j],z,t)


def apartments(group, name, path, top, arc, inner, core):
    oval = path is OVAL
    roof = top-(3.55 if oval else 5.45)
    rise = top-WING_TOP if oval else 0
    pitch = (roof-rise-DECK-.14)/FLOORS
    # Retain the original bay spacing. Absorb the fractional remainder
    # of the estimated rise in the oval's white head below the screen.
    extra = round(rise/pitch)
    repeats = FLOORS+extra
    eave = roof-.69-(rise-extra*pitch)
    # One continuous curtain per wing behind the slab returns. A shallow
    # recess at the oval keeps its many upright divisions close to the rim.
    depth = .48 if oval else 1.22
    glass = inset(path,depth)
    back = inset(path,depth+.07)
    sill = inset(path,depth-.065)
    mass = Part(group,name+" | inset facade and threshold")
    bands = Part(group,name+" | principal horizontal spandrels")
    infill = Part(group,"Mid "+name+" | intermediate spandrels")
    decks = Part(group,("Near " if oval else "Mid ")+name+" | wraparound ribbons")
    fins = Part(group,"Mid "+name+" | bay dividers")
    frames = Part(group,"Near "+name+" | window mullions and blinds")
    fold(mass,"Shell",path,DECK,glass,DECK)
    for i,line in edges(glass):
        w = dist(*line)
        if i in core:
            wall(mass,"Lime",*line,DECK,eave)
            if w>2:
                trim(fins,"Fog",line,.24,.47,DECK,eave,.045)
            continue
        n = max(1,round(w/(1.1 if oval else 3.1)))
        for j in range(n):
            l,r = w*j/n,w*(j+1)/n
            colors = ("Harbour","Fjord","Breeze","Fjord","Harbour") if oval else (
                "Fjord","Harbour","Deep","Fjord","Breeze","Deep","Harbour")
            tone = colors[(j+3*i+group)%len(colors)]
            trim(mass,tone,line,l,r,DECK,eave,0)
            if oval:
                pier(fins,"Blue aluminium",line,l+.086,.125,DECK-.02,eave+.02,.128)
                pier(frames,"Blue aluminium",line,(l+r)/2,.055,DECK-.03,eave+.03,.093)
            else:
                pier(fins,"Pearl" if j%3 else "Lime",line,l+.185,.26,
                     DECK-.04,eave+.04,.36 if j%3 else .57)
                for f in (.39,.7):
                    pier(frames,"Silver",line,l+(r-l)*f,.068,DECK-.02,eave+.02,.13)
                for k in range(FLOORS):
                    seed = (i*23+j*7+k*11+group)%17
                    if seed<3 and r-l>1.2:
                        z = DECK+k*pitch
                        trim(frames,("Haze","Deep","Breeze")[seed],line,l+.34,
                             l+(r-l)*.69,z+.81,z+pitch-.58,.028)
        # Keep every fourth band in the distance. The additive tiers
        # restore the intervening bands without covering a second skin.
        for k in range(1,repeats):
            z = DECK+k*pitch
            part = bands if k%4==0 and k<repeats-1 else infill
            wall(part,"Lime",sill[i],sill[(i+1)%len(sill)],z-.38,z+.81)
    for k in range(1,repeats):
        z = DECK+k*pitch
        ribbon(decks,path,back,arc,z-.23,z+(.55 if oval else .71))
    for part in (mass,bands,infill,decks,fins,frames):
        part.finish()
    if not oval:
        terraces(group,name,path,back,arc,inner,pitch)
    crown(name,path,glass,eave,roof,top)


def terraces(group,name,path,back,arc,inner,pitch):
    rooms = Part(group,"Near "+name+" | courtyard galleries")
    rails = Part(group,"Near "+name+" | continuous balcony rails")
    # Low opaque parapets are integral to the ribbon. The open handrail
    # above is seated on short metal uprights at the facade divisions.
    outside,inside = inset(path,.105),inset(path,.195)
    for k in range(1,FLOORS):
        z = DECK+k*pitch
        ribbon(rooms,path,back,inner,z-.23,z+1.03)
        ribbon(rails,outside,inside,arc,z+1.01,z+1.085)
        fold(rails,"Silver",inside,z+1.085,inside,z+1.01,arc)
        for i in arc:
            line = outside[i],outside[(i+1)%len(path)]
            w = dist(*line)
            n = max(1,round(w/3.1))
            for m in range(n):
                # Triangular stanchions socketed into parapet and handrail.
                x = (m+.5)*w/n
                a,b = span(line,x-.036,x+.036,-.016)
                c = span(line,x,x,-.072)[0]
                for _,side in edges([a,b,c]):
                    wall(rails,"Silver",*side,z+.69,z+1.04)
    rooms.finish()
    rails.finish()


def crown(name,path,glass,eave,roof,top):
    oval = path is OVAL
    rim = Part(7,name+" | cornice and recessed flat roof")
    plant = Part(7,name+" | stepped rooftop enclosure")
    lip = Part(7,("" if oval else "Mid ")+name+" | roof fascias")
    vents = Part(7,"Near "+name+" | parapets and vents")
    inner = inset(path,.36)
    fold(rim,"Shade",glass,eave,path,eave)
    fold(rim,"Porcelain",path,eave,path,roof)
    cap(rim,"Ochre" if oval else "Chalk",path,roof)
    fold(vents,"Porcelain",path,roof,path,roof+.43)
    fold(vents,"Chalk",path,roof+.43,inner,roof+.43)
    fold(vents,"Fog",inner,roof+.43,inner,roof)
    if oval:
        # A dark, stepped screen sits behind an open perimeter rail.
        plant.box("Ink",-7.5,2.5,-9.8,.7,roof-.08,roof+1.62,"Steel")
        plant.box("Crown",-6.48,1.38,-8.2,-2.45,roof+1.57,top)
        lip.box("Pewter",-7.79,2.79,-10.08,1,roof+1.39,roof+1.56)
        lip.box("Ink",-6.66,1.56,-8.39,-2.27,top-.22,top-.084)
        for j in range(17):
            x = -7.16+j*.58
            vents.box("Nickel",x,x+.085,-9.92,-9.72,roof-.04,roof+1.43)
        for j in range(4):
            z = roof+1.89+j*.32
            vents.box("Steel",-6.42,1.32,-8.33,-8.16,z,z+.092)
        rail = inset(path,.14)
        rail_back = inset(path,.23)
        ribbon(vents,rail,rail_back,range(len(path)),roof+1,roof+1.083)
        fold(vents,"Nickel",rail_back,roof+1.083,rail_back,roof+1)
        for _,line in edges(rail):
            w = dist(*line)
            for x in (.25*w,.75*w):
                beam(vents,"Silver",line,x-.032,x+.032,roof+.4,roof+1.04,-.014,-.07)
    else:
        x = -31 if path is WEST else 25.8
        plant.box("Lime",x-2.1,x+2.1,3.1,8.46,roof-.05,top,"Chalk")
        plant.box("Pearl",x-3.35,x+3.35,8.4,13.15,roof-.12,roof+2.38,"Chalk")
        lip.box("Porcelain",x-2.23,x+2.23,2.97,8.59,top-.29,top-.08)
        lip.box("Fog",x-3.47,x+3.47,8.28,13.27,roof+2.08,roof+2.27)
        for y in (3.24,7.93):
            vents.box("Pearl",x-2.18,x+2.18,y,y+.22,roof-.07,top-.21)
        for j in range(6):
            z = roof+.49+j*.19
            vents.box("Steel",x-.87,x+.87,3.01,3.23,z,z+.094)
            vents.box("Pewter",x-2.76,x+2.76,13.11,13.24,z,z+.115)
    for part in (rim,plant,lip,vents):
        part.finish()


def model():
    podium()
    apartments(4,"West",WEST,WING_TOP,range(3,15),range(16,21),
               {0,2,22,23,26,27,30})
    apartments(5,"East",EAST,WING_TOP,range(17,29),range(9,16),
               {2,3,6,7,8,29,31,32})
    apartments(6,"Oval",OVAL,OVAL_TOP,range(len(OVAL)),None,set())


if __name__ == "__main__":
    build(SITE,PALETTE,COLLECTIONS,model)
