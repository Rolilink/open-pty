"""Sky Residences, Avenida Balboa. Run with the project's Blender Python.

Local plan w146701241 v3 and four v1 parts, Geofabrik Panama 2026-12-26,
© OpenStreetMap contributors (ODbL 1.0). Heights estimated at 3.2 m/level.
Visual observations only from 123Hollic, Sky Residence.JPG, 2010-01-06,
Commons oldid 1257726941 (CC BY-SA 4.0). No photographic material embedded.
Bay dimensions, transition floors, colors, obscured elevations and doors
are interpretations. See skyres.sources.json for provenance.
"""
from math import cos, sin, tau, dist
from balboa import Part, ring, build, wall, outward, mix, edges

SITE = "skyres"
STEP = 3.2
DECK = 8 * STEP
SINGLE = 11  # Estimated number of single-height bays above the podium.
CHANGE = (8 + SINGLE) * STEP
TOP = 51 * STEP
EAVE = TOP - .96
SHAFT = ring(SITE, 1586513763)
RIGHT = ring(SITE, 1586513765)
LEFT = ring(SITE, 1586513766)
REAR = ring(SITE, 1586513767)

COLLECTIONS = (
    "Eight level plinth", "Avenue gardens", "Entrance gallery",
    "Residential wings", "Side terraces", "Bayfront duplexes", "Stepped rim",
)
PALETTE = {
    "Porcelain": ("Paint", "f7f6ef"), "Pearl": ("Paint", "e2e6e5"),
    "Reveal": ("Paint", "a3b4bc"), "Fern": ("Paint", "416958"),
    "Myrtle": ("Paint", "64865d"), "Recess": ("Concrete", "34424c"),
    "Paving": ("Concrete", "b8afa0"), "Granite": ("Concrete", "57626a"),
    "Shell": ("Concrete", "c9c5ba"), "Roof": ("Concrete", "acb6b9"),
    "Indigo": ("Glass", "1d3755"), "Cobalt": ("Glass", "234968"),
    "Reflection": ("Glass", "3b6581"), "Smoke": ("Glass", "416174"),
    "Mist": ("Glass", "95b4c2"), "Pool": ("Glass", "567e99"),
    "Silver": ("Metal", "c9d5d6"), "Graphite": ("Metal", "354957"),
    "Champagne": ("Metal", "c3a579"),
}


def solid(part, path, low, high, sides, top="Roof", bottom="Pearl"):
    """Closed volume with separate soffit, lid and facade finishes."""
    assert low < high
    if isinstance(sides, str):
        sides = [sides] * len(path)
    assert len(sides) == len(path)
    assert sum(a*d-b*c for _, ((a,b),(c,d)) in edges(path)) > 0
    part.face(bottom, *((x,y,low) for x,y in reversed(path)))
    part.face(top, *((x,y,high) for x,y in path))
    for i, (a,b) in edges(path):
        wall(part, sides[i], a,b, low,high)


def mirror(path, sign):
    return path if sign > 0 else [(-x,y) for x,y in reversed(path)]


def panel(part, color, line, z, t, depth=.035, start=0, end=1):
    a,b = outward(*line, depth)
    wall(part, color, mix(a,b,start), mix(a,b,end), z,t)


def divisions(part, color, line, z,t, n, width=.065, depth=.065):
    half = width / (2*dist(*line))
    for i in range(1,n):
        panel(part,color,line,z,t,depth,i/n-half,i/n+half)


def column(part, color, x,y, radius, z,t, count=10):
    part.prism(color, [(x+radius*cos(tau*i/count), y+radius*sin(tau*i/count))
                       for i in range(count)], z,t)


def guard(part, trim, path, z, color):
    """Folded glass guard embedded in slab, with a narrow metal top edge."""
    offsets = [outward(a,b,-.085) for a,b in zip(path,path[1:])]
    inner = [offsets[0][0]] + [mix(a[1],b[0],.5) for a,b in zip(offsets,offsets[1:])]
    inner.append(offsets[-1][1])
    solid(part, path+inner[::-1], z-.045,z+1.03, color,"Silver")
    for line in zip(path,path[1:]):
        panel(trim,"Silver",line,z+.973,z+1.03,.018)
        divisions(trim,"Silver",line,z,z+.978,round(dist(*line)/1.25),.044,.016)


def plinth():
    # Set perimeter back from shared lot lines. The front corners belong
    # to the two eight-storey wedges. The rear stop comes from w1586513767.
    l,r = LEFT[1], RIGHT[2]
    back_l,back_r = REAR[1], REAR[0]
    a,b = l[0]+.52, r[0]-.52
    ya,yb = l[1]+.53, r[1]+.53
    rear = [(b,back_r[1]-.5),(a,back_l[1]-.5)]
    path = [(a,ya),(-10.88,ya-.45),(-10.88,-14.8),(10.88,-14.8),
            (10.88,yb-.45),(b,yb)] + rear
    base = Part(1,"Parking wings and rear court")
    solid(base,path,0,DECK-.22,["Shell","Shell","Recess","Shell","Shell",
                                  "Shell","Pearl","Shell"])
    rim = [(a-.09,ya),(LEFT[2][0],LEFT[2][1]+.43),
           (RIGHT[1][0],RIGHT[1][1]+.43),(b+.09,yb)] + [(x,y+.12) for x,y in rear]
    solid(base,rim,DECK-.36,DECK,"Porcelain")
    base.finish()

    screens = Part(1,"Mid Recessed garage bays")
    blades = Part(1,"Near Aluminium screen blades and jambs")
    for i,n in [(5,5),(6,4),(7,5)]:
        line = path[i], path[(i+1)%len(path)]
        panel(screens,"Granite",line,.02,.52)
        for j in range(n):
            left,right = (j+.115)/n,(j+.885)/n
            cell = [mix(*line,f) for f in (left,right)]
            for k in range(8):
                z = k*STEP
                panel(screens,"Recess",cell,z+.92,z+2.68)
                panel(screens,"Pearl",cell,z+.78,z+.955,.06)
                for dy in (1.16,1.58,2,2.42):
                    panel(blades,"Granite",cell,z+dy,z+dy+.105,.067)
                divisions(blades,"Reveal",cell,z+.96,z+2.68,3,.087,.085)
    screens.finish()
    blades.finish()


def gardens():
    col = Part(2,"Round piers and planter decks")
    leaves = Part(2,"Near Trailing planter foliage")
    rails = Part(2,"Mid Gallery rails")
    for s in (-1,1):
        column(col,"Pearl",s*8.23,-16.22,.51,0,DECK-.24,12)
        edge = [(4.15,-19.22),(9.98,-17.12),(10.35,-16.72),(10.35,-14.63),
                (4.15,-14.63)]
        bay = mirror(edge,s)
        for k in range(2,8):
            z = STEP*k
            solid(col,bay,z-.31,z+.07,"Pearl","Granite")
            lip = mirror([(4.19,-19.16),(9.95,-17.08),(10.31,-16.67),
                          (10.1,-16.1),(4.19,-18.34)],s)
            solid(rails,lip,z+.03,z+.75,"Porcelain","Fern")
            a,b = mirror(edge[:2],s)
            panel(rails,"Silver",(a,b),z+.745,z+.85,-.16)
            divisions(rails,"Silver",(a,b),z+.72,z+.85,5,.058,-.14)
            for i in range(15):
                f = (i+.5)/15
                h = .07+((i*7+k*3)%11)*.013
                color = "Fern" if (i+k)%3 else "Myrtle"
                p,q = (mix(a,b,f+d) for d in (-.034,.034))
                u,v = outward(p,q,.025)
                r,w = outward(p,q,-.36)
                # Clumps root in the bed, with occasional longer hanging tips.
                leaves.face(color,(*u,z+.69),(*v,z+.69),(*w,z+.75+h),(*r,z+.8+h))
                if (3*i+k)%7 < 4:
                    root = mix(u,v,.53)
                    end = mix(u,v,.31)
                    height = z+.65-((i*i+7*k)%13)*.062
                    left,right = outward(mix(u,v,.28),mix(u,v,.73),.034)
                    leaves.face(color,(*end,height-.09),(*right,height+.08),
                                (*root,z+.89),(*left,height+.12))
    col.finish()
    leaves.finish()
    rails.finish()


def gallery():
    lobby = Part(3,"Recessed vestibule and curved marquee")
    frame = Part(3,"Mid Entrance portals and curtain wall")
    detail = Part(3,"Near Lobby handles transoms and stone joints")
    bow = [(-4.44,-18.96),(-3.62,-19.34),(-1.86,-19.54),(1.86,-19.54),
           (3.62,-19.34),(4.44,-18.96)]
    solid(lobby,bow+[(4.44,-14.59),(-4.44,-14.59)],6.25,DECK-.27,
          ["Reflection","Cobalt","Indigo","Cobalt","Reflection","Smoke",
           "Indigo","Smoke"])
    walk = [(-10.6,-16.65),(-4.17,-19.51),(4.17,-19.59),(10.6,-16.65),
            (10.6,-14.7),(-10.6,-14.7)]
    solid(lobby,walk,.005,.108,"Granite","Paving")
    vestibule = [(-6.6,-16.39),(-4.25,-17.4),(4.25,-17.4),(6.6,-16.39),
                 (6.6,-14.72),(-6.6,-14.72)]
    solid(lobby,vestibule,.08,6.32,"Cobalt")
    solid(lobby,[(x*1.06,y-.14) for x,y in bow]+[(4.71,-15.2),(-4.71,-15.2)],
          6.07,6.38,"Pearl","Roof","Granite")
    for i,(p,q) in edges(bow):
        if i==5:
            continue
        for k in range(3,8):
            panel(frame,"Reveal",(p,q),STEP*k-.055,STEP*k+.05)
        divisions(detail,"Graphite",(p,q),6.39,DECK-.37,round(dist(p,q)/1.05))
        panel(detail,"Silver",(p,q),6.4,DECK-.37,.059,0,.024)
    for s in (-1,1):
        column(frame,"Shell",s*3.92,-18.29,.36,.086,6.15,12)
        column(detail,"Granite",s*3.92,-18.29,.41,.088,.54,12)
        column(detail,"Champagne",s*3.92,-18.29,.38,.53,.62,12)
        jamb = s*1.72
        frame.box("Granite",jamb-.17,jamb+.17,-17.76,-17.28,.098,3.56)
        for x in (.11,1.47,2.87,4.2):
            x *= s
            detail.box("Silver",x-.032,x+.032,-17.47,-17.38,.10,6.08)
        x = .29*s
        detail.box("Champagne",x-.038,x+.038,-17.64,-17.57,.7,2.08)
        for z in (.76,1.94):
            detail.box("Champagne",x-.029,x+.029,-17.59,-17.38,z,z+.046)
        for i in range(4):
            x = s*(i+.5)
            detail.box("Granite",x-.009,x+.009,-19.46,-17.39,.103,.114)
    frame.box("Granite",-1.94,1.94,-17.79,-17.36,3.34,3.67)
    line = vestibule[1:3]
    for z in (.17,2.96,4.64,5.92):
        panel(detail,"Silver",line,z,z+.086,.043)
    for i in (0,2,3,5):
        p,q = vestibule[i],vestibule[(i+1)%6]
        divisions(detail,"Silver",(p,q),.11,6.06,2)
        panel(detail,"Silver",(p,q),2.96,3.046)
    panel(frame,"Indigo",line,.14,2.96,.022,.327,.673)
    for z in (1.16,1.25):
        panel(detail,"Mist",line,z,z+.032,.049)
    lobby.finish()
    frame.finish()
    detail.finish()


def wings():
    # Front arrises follow the splayed sides of the mapped projecting stack.
    # Recess the actual glazing behind the balcony line. Keep the rear
    # elevation within the shaft even where the party lines skew slightly.
    x = min(-SHAFT[0][0],SHAFT[5][0])-.94
    y = min(SHAFT[6][1], SHAFT[7][1])-.47
    shell = [(-x,-10.05),(0,-13.57),(x,-10.05),(x,y),(-x,y)]
    body = Part(4,"Splayed apartment wings and landings")
    solid(body,shell,DECK-.12,EAVE+.08,["Cobalt","Cobalt","Porcelain",
                                         "Pearl","Porcelain"])
    body.box("Porcelain",-2.43,2.43,y-.21,y+.34,DECK-.055,EAVE+.12)
    body.finish()

    rear = Part(4,"Inland window stacks")
    shades = Part(4,"Mid Rear fins and landing windows")
    grid = Part(4,"Near Inland casements")
    for s in (-1,1):
        for dx in (2.68,7.33,11.51):
            cx = dx*s
            shades.box("Porcelain",cx-.105,cx+.105,y-.12,y+.28,DECK-.04,EAVE+.09)
        for i in range(43):
            z = DECK+STEP*i
            for j,(u,v) in enumerate(((7.65,11.18),(2.96,7.02))):
                line = mirror([(v,y),(u,y)],s)
                start = z+(.83 if j else .43)
                panel(rear,"Smoke" if (i+j)%5 else "Reflection",line,start,min(z+2.81,EAVE-.13))
                panel(shades,"Porcelain",line,start-.145,start,.11)
                divisions(grid,"Silver",line,start,min(z+2.81,EAVE-.13),3)
            if i%2 == 0:
                panel(shades,"Smoke",mirror([(1.74,y+.34),(.94,y+.34)],s),z+.71,min(z+2.57,EAVE-.19))
    rear.finish()
    shades.finish()
    grid.finish()

    for s,name in ((-1,"Southwest"),(1,"Northeast")):
        floors = Part(4,name+" balcony plates")
        glass = Part(4,"Mid "+name+" glass balustrades")
        trim = Part(4,"Near "+name+" handrails and sliding doors")
        side = Part(5,name+" corner glazing")
        curves = Part(5,"Mid "+name+" curved side terraces")
        side_trim = Part(5,"Near "+name+" terrace inserts and mullions")
        front = mirror([(4.15,-13.57+4.15*3.52/x),(x,-10.05)],s)
        corner = mirror([(x,-10.05),(x,-6.32)],s)
        inset = mirror([(x,-4.26),(x,1.46)],s)
        for i in range(43):
            z = DECK+i*STEP
            top = z+.095
            lower = i < SINGLE
            head = min(z+2.96,EAVE-.07)
            shift = .18 if i%2 and not lower else 0
            lip = [(4.09,-14.02+shift),(11.82,-11.67+shift),
                   (12.5,-10.93+shift),(12.5,-6.24),(11.8,-6.24),(4.09,-12.08)]
            rail = [(4.13,-13.91+shift),(11.77,-11.59+shift),(12.39,-10.9+shift)]
            if i <= SINGLE:
                # The last broad plate caps the piers at the change in rhythm.
                # The lower galleries wrap the sides of the projecting stack.
                lip[:1] = [(3.98,-17.49),(8.84,-15.98),(9.7,-12.35)]
                rail[:1] = [(4.04,-17.36),(8.74,-15.89),(9.61,-12.25)]
            if lower:
                rail.append((12.17,-10.63))
            else:
                rail.append((12.39,-6.33))
            solid(floors,mirror(lip,s),z-.16,top,"Porcelain","Pearl","Pearl")
            guard(glass,trim,mirror(rail,s),top,"Pool" if lower else "Mist")
            divisions(trim,"Silver",front,top,min(z+3.05,EAVE),5)
            panel(side,"Reflection" if i%5 else "Cobalt",corner,
                  top+(.62 if lower else 0),head)
            divisions(side_trim,"Silver",corner,top+(.62 if lower else 0),head,2)
            if lower:
                # Dark corner rooms project out of the lower loggias.
                bay = [(9.64,-11.91),(11.65,-11.35),(12.21,-10.79),
                       (12.21,-9.01),(11.71,-9.01),(9.64,-10.33)]
                solid(glass,mirror(bay,s),z+.03,z+3.08,"Indigo")
                divisions(trim,"Silver",mirror(bay[:2],s),top,z+3.03,2)
                cx = s*8.31
                glass.box("Pearl",cx-.22,cx+.22,-15.68,-15.22,z+.04,z+3.08)
            # The rounded trays are set between a solid pier and the rear return.
            panel(side,"Smoke" if i%3 else "Reflection",inset,z+.59,min(z+2.77,head))
            divisions(side_trim,"Pearl",inset,z+.59,min(z+2.77,head),4,.14)
            tray = [(x-.11,-4.82),(12.4,-4.82),(12.57,-3.4),
                    (12.55,-.41),(12.32,1.26),(x-.11,1.84)]
            solid(curves,mirror(tray,s),z-.16,top,"Porcelain","Pearl","Pearl")
            screen = [(12.39,-4.71),(12.53,-3.39),(12.52,-.52),
                      (12.36,-.52),(12.35,-3.36),(12.21,-4.71)]
            solid(curves,mirror(screen,s),z+.06,z+.99,"Pearl","Porcelain")
            for line in (screen[:2],screen[1:3]):
                panel(side_trim,"Smoke",mirror(line,s),z+.52,z+.82,.023,.04,.96)
        for part in (floors,glass,trim,side,curves,side_trim):
            part.finish()


def bow_path(extent, tip):
    return [(-extent,tip+.68),(-extent*.51,tip+.17),
            (0,tip),(extent*.51,tip+.17),(extent,tip+.68)]


def prow():
    half = (SHAFT[3][0]-SHAFT[2][0])*.5-.19
    tip = max(SHAFT[2][1],SHAFT[3][1])+.25
    core = Part(6,"Projecting glazed bays and white spine")
    core.box("Indigo",-4.01,4.01,-17.42,-11.71,DECK-.18,EAVE+.06)
    for s in (-1,1):
        cx = s*4.04
        core.box("Porcelain",cx-.18,cx+.18,-18.17,-12.02,CHANGE-.135,TOP-.66)
        core.box("Indigo",cx-.14,cx+.14,-17.67,-13.12,DECK-.145,CHANGE+.04)
    core.finish()
    plates = Part(6,"Single and double height curved decks")
    glass = Part(6,"Mid Blue gallery fronts and returns")
    grid = Part(6,"Near Handrails and duplex window grid")
    for i in range(43):
        z = DECK+STEP*i
        lower = i < SINGLE
        line = [(-3.88,-17.42),(3.88,-17.42)]
        divisions(grid,"Silver",line,z+.09,min(z+3.08,TOP-1.06),6,.07)
        if not lower and (i-SINGLE)%2:
            panel(glass,"Graphite",line,z-.14,z+.16)
            panel(grid,"Silver",line,z-.019,z+.045,.058)
            continue
        front = bow_path(half,tip+(.14 if lower else 0))
        path = front+[(half,-17.17),(-half,-17.17)]
        solid(plates,path,z-.19,z+.12,"Porcelain","Pearl","Pearl")
        rail = bow_path(half-.105,tip+(.25 if lower else .112))
        y = -17.54 if lower else -18.12
        guard(glass,grid,[(rail[0][0],y)]+rail+[(rail[-1][0],y)],z+.12,
              "Pool" if lower else "Mist")
        for a,b in zip(rail,rail[1:]):
            panel(grid,"Silver",(a,b),z+.118,z+1.11,.024,0,.035)
    plates.finish()
    glass.finish()
    grid.finish()


def crown():
    rim = Part(7,"Setback roof and stepped flying cornice")
    accents = Part(7,"Mid Roof shadow lines")
    detail = Part(7,"Near Rim reveals")
    parapet = [(-12.49,-10.87),(-11.8,-11.66),(0,-15.22),(11.8,-11.66),
               (12.49,-10.87),(12.49,-6.09),(12.19,3.07),(-12.19,3.07),(-12.49,-6.09)]
    solid(rim,parapet,EAVE,EAVE+.24,"Porcelain")
    setback = [(-11.58,-9.97),(0,-13.39),(11.58,-9.97),
               (11.58,2.47),(-11.58,2.47)]
    solid(rim,setback,EAVE+.19,EAVE+.52,"Smoke")
    solid(rim,[(x*1.027,y*1.022) for x,y in setback],
          EAVE+.47,EAVE+.62,"Porcelain")
    roof = bow_path(4.25,-19.76)+[(4.25,-13.12),(-4.25,-13.12)]
    solid(rim,roof,TOP-1.06,TOP-.71,"Porcelain","Roof","Pearl")
    solid(rim,bow_path(3.84,-18.85)+[(3.84,-12.5),(-3.84,-12.5)],
          TOP-.78,TOP-.14,"Smoke")
    cap = bow_path(4.15,-19.52)+[(4.15,-12.36),(-4.15,-12.36)]
    solid(rim,cap,TOP-.22,TOP,"Porcelain")
    for s in (-1,1):
        cx = s*4.04
        accents.box("Pearl",cx-.105,cx+.105,-18.58,-13.79,TOP-.76,TOP-.17)
        for line in (parapet[1:3],parapet[5:7]):
            panel(detail,"Silver",mirror(line,s),EAVE+.07,EAVE+.129)
    rim.finish()
    accents.finish()
    detail.finish()


def model():
    plinth()
    gardens()
    gallery()
    wings()
    prow()
    crown()


if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
