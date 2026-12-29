"""The Sands Apartments & Mall · .venv-blender/bin/python -B models/skyline/sands.py

Plan and level counts © OpenStreetMap contributors, ODbL 1.0. Geofabrik
Panama 2026-12-26, w1285239577 v3, w1309931598 v1 and w1285239578 v4.
Likely visual match reported by contributor: Virpana, Mercado de Mariscos
de la Ciudad de Panamá, 26 Oct 2025, Commons revision 1285449685, CC0.
Paired dark openings, pale walls, end balconies, roof step and dark attic
informed by those observations. No image data. All heights, divisions,
finishes, hidden elevations, terrace, equipment and retail design estimated.
"""
from math import dist

from oeste import Part, ring, build, wall, outward, mix, edges

SITE = "sands"
PARENT = ring(SITE, 1285239577)
BASE = ring(SITE, 1309931598)
L = ring(SITE, 1285239578)
PLINTH, DECK, TOP = .51, 25.6, 121.6
PITCH = 3.2
ATTIC = DECK + 29*PITCH
EAVE = TOP - .86
COLLECTIONS = (
    "Mall and parking structure", "Ventilated screens", "Avenue gallery",
    "Terrace court", "Apartment wings", "Corner balconies", "Roof and plant",
)
PALETTE = {
    "Limewash": ("Paint", "f6f5ef"), "Porcelain": ("Paint", "e5e9e9"),
    "Shade": ("Paint", "aabac4"), "Lagoon": ("Paint", "396268"),
    "Leaf": ("Paint", "517564"), "Sage": ("Paint", "799378"),
    "Limestone": ("Concrete", "d3c7b4"), "Paving": ("Concrete", "c0b6a5"),
    "Basalt": ("Concrete", "585d61"), "Soffit": ("Concrete", "a2a6a6"),
    "Roof": ("Concrete", "b5bcbc"), "Void": ("Concrete", "293940"),
    "Night": ("Glass", "1b3043"), "Slate": ("Glass", "2c4559"),
    "Sea": ("Glass", "3b596d"), "Teal": ("Glass", "305362"),
    "Smoke": ("Glass", "789ba9"), "Cloud": ("Glass", "a2b8c0"),
    "Pewter": ("Metal", "75858d"), "Silver": ("Metal", "cfdbdb"),
    "Graphite": ("Metal", "35444e"), "Bronze": ("Metal", "b28a60"),
    "Brass": ("Metal", "d5b480"),
}


def inset(path, depth):
    """Intersect adjacent parallel offsets, retaining the re-entrant corner."""
    offsets = [depth]*len(path) if isinstance(depth, (int, float)) else depth
    lines = [outward(a,b,-offsets[i]) for i,(a,b) in edges(path)]
    result = []
    for i,((x,y),(u,v)) in enumerate(lines):
        (a,b),(c,d) = lines[i-1]
        f = ((a-x)*(d-b)-(b-y)*(c-a))/((u-x)*(d-b)-(v-y)*(c-a))
        result.append(mix((x,y),(u,v),f))
    return result


def section(line, start, end, depth=0):
    """Distances along a CCW edge, positive depth into the building."""
    a,b = outward(*line,-depth)
    length = dist(a,b)
    return mix(a,b,start/length), mix(a,b,end/length)


def flat(part, color, path, z, down=False):
    part.face(color, *((x,y,z) for x,y in (reversed(path) if down else path)))


def sides(part, color, path, z, t):
    for a,b in zip(path,path[1:]):
        wall(part,color,a,b,z,t)


def shelf(part, color, outer, inner, z, down=False):
    for a,b,c,d in zip(outer,outer[1:],inner,inner[1:]):
        flat(part,color,[a,b,d,c],z,down)


def loop(path):
    return path + path[:1]


def block(part, color, path, z, t, lid=None, underside=None, *, backed=False):
    """Omit contact faces on supported or full-height elements."""
    sides(part,color,[path[-1],*path[:3]] if backed else loop(path),z,t)
    if lid:
        flat(part,lid,path,t)
    if underside:
        flat(part,underside,path,z,True)


def rect(line, a, b, front, back):
    return [*section(line,a,b,front), *reversed(section(line,a,b,back))]


def panel(part, color, line, a, b, depth, z, t):
    wall(part,color,*section(line,a,b,depth),z,t)


def podium():
    base = Part(1,"Continuous stone plinth and eight storey podium")
    shade = Part(2,"Mid Parking blades and retail bays")
    fine = Part(2,"Near Folded aluminium screens and reveals")
    rim = loop(BASE)
    shops = inset(BASE,[.64,.64,4.35,.64,.64])
    upper = loop(inset(BASE,.75))
    garage = loop(inset(BASE,.58))
    flat(base,"Basalt",BASE,0,True)
    sides(base,"Basalt",rim,0,PLINTH)
    # Recess the vestibule a further 1.35 m into the shaded gallery.
    front = shops[2:4]
    pitch = dist(*front)/18
    left, right = 5*pitch, 7*pitch
    portal = rect(front,left,right,0,1.35)
    shopline = shops[:3]+[portal[i] for i in (0,3,2,1)]+shops[3:]
    for z,down,color in ((PLINTH,False,"Paving"),(4.62,True,"Limestone")):
        for i,(a,b) in edges(BASE):
            path = [a,b,shops[(i+1)%5]]
            if i == 2:
                path.extend(reversed(shopline[3:7]))
            flat(base,color,path+[shops[i]],z,down)
    sides(base,"Teal",loop(shopline),PLINTH,4.62)
    sides(base,"Limewash",rim,4.62,5.06)
    shelf(base,"Roof",rim,upper,5.06)
    sides(base,"Slate",upper,5.06,8.04)
    shelf(base,"Soffit",rim,upper,8.04,True)
    for floor in range(6):
        z = 8.04+2.85*floor
        sides(base,"Porcelain",rim,z,z+.46)
        shelf(base,"Roof",rim,garage,z+.46)
        sides(base,"Void",garage,z+.46,z+2.85)
        shelf(base,"Soffit",rim,garage,z+2.85,True)
    sides(base,"Limewash",rim,25.14,DECK)
    flat(base,"Paving",BASE,DECK)
    for i,line in edges(BASE):
        length = dist(*line)
        n = 18 if i==2 else max(1,round(length/5.5))
        module = (length-2.4)/n
        for k in range(6):
            z = 8.50+2.85*k
            panel(shade,"Graphite",line,1.2,length-1.2,.53,z,z+1.01)
            panel(fine,"Pewter",line,1.2,length-1.2,.48,z+.95,z+1.01)
            if i!=2:
                for h in (1.32,1.71,2.1):
                    panel(fine,"Pewter",line,1.2,length-1.2,.21,z+h,z+h+.095)
        for j in range(n):
            a = 1.2+j*module
            b = a+module
            panel(shade,"Sea" if j%3 else "Teal",line,a+.08,b-.08,.70,5.12,7.93)
            block(shade,"Limestone",rect(line,a,a+.29,.16,.75),5.06,8.04,backed=True)
            for k in range(1,4):
                x = a+.29+(module-.29)*k/4
                panel(fine,"Silver",line,x-.035,x+.035,.66,5.06,8.04)
            if i != 2:
                panel(shade,"Basalt",line,a,a+.38,.56,PLINTH,4.62)
                panel(fine,"Pewter",line,a+.4,b,.58,3.57,3.69)
            # Folded blades sit between adjacent plates.
            for k in range(6):
                z = 8.50+2.85*k
                if i==2:
                    for m in range(5):
                        x = a+m*module/5
                        face = "Bronze" if j in (5,6) else ("Limewash" if m==0 else "Silver")
                        p,q = section(line,x,x+.16,.085)
                        r = section(line,x+.43,x+.5,.58)[0]
                        part = shade if m==0 and j in (5,6) else fine
                        wall(part,face,p,q,z,z+2.39)
                        wall(part,"Shade" if face!="Bronze" else "Brass",q,r,z,z+2.39)
                        wall(part,"Pewter",r,p,z,z+2.39)
                else:
                    panel(shade,"Shade",line,a,a+.34,.11,z,z+2.39)
    for part in (base,shade,fine):
        part.finish()
    gallery(front,pitch,left,right)


def gallery(line, pitch, left, right):
    arcade = Part(3,"Colonnade and recessed mall portal")
    frames = Part(3,"Mid Shopfronts and bronze canopy")
    detail = Part(3,"Near Door rails lighting and soffit battens")
    for j in range(19):
        x = j*pitch
        if j!=6:
            w = .46 if j in (5,7) else .29
            block(arcade,"Limestone",rect(line,x-w,x+w,-3.74,-3.09),PLINTH,4.62)
            panel(detail,"Bronze",line,x-.07,x+.07,-3.76,.79,4.44)
            block(frames,"Basalt",rect(line,x-w-.055,x+w+.055,-3.8,-3.03),
                  PLINTH,.79,"Pewter")
        if j in (5,6,18):
            continue
        panel(frames,"Sea" if j%2 else "Slate",line,x+.19,x+pitch-.19,-.028,.74,3.39)
        panel(frames,"Silver",line,x,x+.14,-.093,PLINTH,4.62)
        panel(detail,"Bronze",line,x+.14,x+pitch,-.081,3.39,3.53)
        for k in range(1,4):
            u = x+pitch*k/4
            panel(detail,"Silver",line,u-.039,u+.039,-.061,.72,4.62)
        panel(detail,"Graphite",line,x+.14,x+pitch,-.052,PLINTH,.74)
        block(detail,"Brass",rect(line,x+1,x+pitch-1,-2.36,-2.16),4.55,4.62,None,"Limewash")
    # A deep bronze-lined slot between paired stone jambs. The outer lip
    # stops inside the mapped plinth, ahead of the regular column line.
    block(arcade,"Bronze",rect(line,left+.5,right-.5,-4.21,1.35),
          3.69,4.02,"Pewter","Brass",backed=True)
    panel(frames,"Graphite",line,left+.54,right-.54,-4.23,3.75,3.84)
    for x in (left-.035,right-.435):
        block(arcade,"Limestone",rect(line,x,x+.47,-.64,1.34),PLINTH,4.62)
    for j in range(24):
        x = left+.57+j*(right-left-1.14)/24
        block(detail,"Bronze",rect(line,x,x+.09,-3.97,.73),3.63,3.69,None,"Bronze")
    span = (right-left-1.04)/8
    for j in range(8):
        x = left+.52+span*j
        panel(frames,"Night" if 1<j<6 else "Sea",line,x,x+span,1.31,PLINTH,3.22)
        panel(frames,"Brass",line,x,x+.087,1.23,PLINTH,3.69)
        panel(detail,"Pewter",line,x+.087,x+span,1.26,.52,.68)
        if 1<j<6:
            u = x+(.21 if j%2 else span-.14)
            block(detail,"Brass",rect(line,u,u+.046,1.12,1.32),1.34,2.11,"Brass","Bronze")
    panel(frames,"Brass",line,left+.51,right-.51,1.19,3.19,3.34)
    for part in (arcade,frames,detail):
        part.finish()


LINES = [line for _,line in edges(L)]
LEN = [dist(*line) for line in LINES]
# Balcony breaks along edges 8 -> 3 (west) and 4 -> 7 (east).
WEST = (8,LEN[8]-5.25,3,5.4)
EAST = (4,LEN[4]-4.75,7,6.2)


def run(spec, depth):
    i,a,j,b = spec
    offset = inset(L,depth)
    corners = [offset[k%9] for k in range(i+1,j+1+(9 if j<i else 0))]
    return [section(LINES[i],0,a,depth)[1],*corners,section(LINES[j],0,b,depth)[1]]


def apartments():
    frame = Part(5,"Raked elbow and solid end cheeks")
    bars = Part(5,"Pale spandrels and paired window piers")
    reveals = Part(5,"Mid Window reveals and slot returns")
    glazing = Part(5,"Near Aluminium sashes and tinted opening lights")
    # Keep a solid arris between the two grids, especially at the reflex
    # corner where the two wings look into the same terrace.
    for i,j in ((3,4),(7,8)):
        sides(frame,"Limewash",run((i,LEN[i]-1.34,j,1.34),0),DECK,EAVE)
    for i,start,end,count in ((3,WEST[3],LEN[3],6),(4,0,EAST[1],14),
                              (7,EAST[3],LEN[7],16),(8,0,WEST[1],7)):
        line = LINES[i]
        a = start+(.85 if start else 1.34)
        b = end-(1.34 if end==LEN[i] else .85)
        width = b-a
        if start:
            wall(frame,"Limewash",*section(line,start,a),DECK,EAVE)
        if end!=LEN[i]:
            wall(frame,"Limewash",*section(line,b,end),DECK,EAVE)
        for x,sign in ((a,1),(b,-1)):
            p,q = (section(line,0,x,d)[1] for d in (0,.34))
            wall(frame,"Porcelain",*([p,q] if sign==1 else [q,p]),DECK,EAVE)
        panel(frame,"Night",line,a,b,.34,DECK,EAVE)
        # Horizontal aprons are continuous. Jambs sit 55 mm behind them.
        # One dark clerestory occupies the final level below the roof.
        face,back = (section(line,a,b,d) for d in (.045,.34))
        for k in range(30):
            z = DECK+k*PITCH
            low = z-(.78 if k else 0)
            high = z+(.84 if k<29 else .12)
            wall(bars,"Limewash",*face,low,high)
            if k:
                shelf(bars,"Shade",face,back,low,True)
            shelf(bars,"Porcelain",face,back,high)
        step = width/count
        last = a
        for j in range(count):
            center = a+(j+.5)*step
            if i in (3,8):
                # Narrow vertical window stacks cut through broad side walls.
                slots = [(center-.67,center+.67)]
            else:
                w = 1.57 if i==4 else 1.51
                slots = [(center-w-.13,center-.13),(center+.13,center+w+.13)]
            for n,(u,v) in enumerate(slots):
                panel(bars,"Porcelain" if i==7 else "Limewash",line,last,u,.10,DECK,ATTIC)
                last = v
                for x in (u,v):
                    p,q = (section(line,0,x,d)[1] for d in (.10,.34))
                    wall(reveals,"Shade",*([p,q] if x==u else [q,p]),DECK,ATTIC)
                if (2*j+n+i)%3:
                    panel(reveals,"Slate" if (j+i)%2 else "Sea",line,u,v,.311,DECK,ATTIC)
                panel(glazing,"Graphite",line,u+.065,u+.13,.277,DECK,ATTIC)
                for k in range(29):
                    z = DECK+k*PITCH
                    if (7*k+3*j+n+i)%5==0:
                        panel(glazing,"Teal" if n else "Night",line,u+.14,v-.04,.29,z+.84,z+2.42)
                    panel(glazing,"Pewter",line,u+.03,v-.03,.215,z+2.03,z+2.081)
            panel(reveals,"Silver",line,center-.056,center+.056,.23,ATTIC+.12,EAVE)
        panel(bars,"Porcelain" if i==7 else "Limewash",line,last,b,.10,DECK,ATTIC)
    for part in (frame,bars,reveals,glazing):
        part.finish()


def balcony(spec, name):
    body = Part(6,name+" glazed corner and return walls")
    slabs = Part(6,"Mid "+name+" wraparound white plates")
    rail = Part(6,"Mid "+name+" recessed balustrades")
    trim = Part(6,"Near "+name+" sliders handrails and glass joints")
    rim,outer,inner,glass = [run(spec,d) for d in (0,.12,.19,1.38)]
    sides(body,"Slate",[rim[0],*glass,rim[-1]],DECK,EAVE)
    # The returns close the plate ends. No stacked caps against the cheeks.
    for i,(p,q) in enumerate(zip(glass,glass[1:])):
        n = max(1,round(dist(p,q)/1.38))
        for j in range(n):
            a,b = mix(p,q,j/n),mix(p,q,(j+1)/n)
            if j%3!=1:
                wall(trim,"Sea" if (i+j)%2 else "Night",*outward(a,b,.028),DECK,EAVE)
            wall(trim,"Silver",*outward(a,mix(a,b,.062),.057),DECK,EAVE)
    for k in range(30):
        z = DECK+k*PITCH
        if k:
            shelf(slabs,"Soffit",rim,glass,z-.235,True)
            sides(slabs,"Limewash",rim,z-.235,z+.10)
            shelf(slabs,"Porcelain",rim,glass,z+.10)
        bottom = z+(.1 if k else 0)
        sides(rail,"Smoke",outer,bottom,z+1.15)
        sides(rail,"Cloud",inner[::-1],bottom,z+1.15)
        shelf(rail,"Silver",outer,inner,z+1.15)
        for p,q in zip(outer,outer[1:]):
            length = dist(p,q)
            count = max(1,round(length/1.85))
            panel(trim,"Silver",(p,q),.012,length-.012,-.022,z+1.084,z+1.15)
            for j in range(1,count):
                x = j*length/count
                panel(trim,"Cloud",(p,q),x-.021,x+.021,-.014,bottom,z+1.084)
    for part in (body,slabs,rail,trim):
        part.finish()


def roof():
    cap = Part(7,"Low parapet and stepped west head")
    service = Part(7,"Mid Recessed rooftop enclosures")
    vents = Part(7,"Near Condenser banks and louvres")
    flat(cap,"Soffit",L,EAVE,True)
    sides(cap,"Limewash",loop(L),EAVE,121.04)
    west = run((8,LEN[8]-8.6,3,8.9),0)
    main = [west[-1],*L[4:9],west[0]]
    flat(cap,"Roof",main,121.04)
    well = inset(west,.34)
    sides(cap,"Porcelain",loop(west),121.04,TOP)
    shelf(cap,"Limewash",loop(west),loop(well),TOP)
    sides(cap,"Soffit",loop(well[::-1]),121.11,TOP)
    flat(cap,"Roof",well,121.11)
    for edge,a,b,d,f,z,t in ((3,1.68,6.86,2.65,6.42,121.11,121.48),
                             (3,13,22,3.1,6.5,121.04,121.41),
                             (4,6,17,3.0,6.8,121.04,121.45),
                             (4,31,38,2.8,6.2,121.04,121.34),
                             (4,53,61,3.2,6.6,121.04,121.42)):
        line = LINES[edge]
        block(service,"Shade",rect(line,a,b,d,f),z,t,"Porcelain")
        for j in range(3):
            u = a+.42+j*(b-a-.42)/3
            v = u+(b-a-.42)/3-.23
            block(vents,"Graphite",rect(line,u,v,d+.43,f-.4),t,t+.084,"Pewter")
            for k in range(5):
                y = d+.53+k*(f-d-1.19)/5
                flat(vents,"Silver",rect(line,u+.1,v-.1,y,y+.097),t+.101)
    for part in (cap,service,vents):
        part.finish()


def court():
    rim = Part(4,"Terrace parapet along the avenue and west return")
    trellis = Part(4,"Mid Garden pergola and raised beds")
    battens = Part(4,"Near Sun blades seating and planting")
    # The narrowest passage between slab and podium edge is at the west
    # balconies. Stop both ends before the inland wing meets the boundary.
    paths = []
    for d in (.048,.165):
        r = inset(BASE,d)
        paths.append([mix(r[0],r[4],.027),*r[:4],mix(r[3],r[4],.915)])
    p,q = paths
    sides(rim,"Porcelain",p,DECK,DECK+.38)
    sides(rim,"Smoke",p,DECK+.38,DECK+1.08)
    sides(rim,"Cloud",q[::-1],DECK,DECK+1.08)
    shelf(rim,"Silver",p,q,DECK+1.08)
    for a,b in ((q[0],p[0]),(p[-1],q[-1])):
        wall(rim,"Silver",a,b,DECK,DECK+1.08)
    line = BASE[2:4]
    for a,b,d in ((21,31,1.4),(34,49,1.4),(52,66,1.4),(69,82,1.4),
                  (28,43,14.3),(50,59,12.2)):
        block(trellis,"Limestone",rect(line,a,b,d,d+1.55),DECK,26.18,"Basalt")
        for j in range(6):
            u = a+.15+(b-a-.3)*j/6
            v = u+(b-a-.3)/6-.04
            block(battens,"Leaf",rect(line,u,v,d+.13,d+1.42),26.18,
                  26.55+.13*((j+int(a))%3),"Sage")
        block(battens,"Bronze",rect(line,a+.4,b-.4,d+1.54,d+2.03),
              25.99,26.09,"Brass","Bronze")
    for a,b,d in ((28,42,7.55),(49,60,6.15)):
        for y in (d,d+4.05):
            for j in range(4):
                x = a+(b-a)*j/3
                block(trellis,"Porcelain",rect(line,x-.14,x+.14,y-.14,y+.14),DECK,28.36)
            block(trellis,"Limewash",rect(line,a-.37,b+.37,y-.18,y+.18),
                  28.36,28.71,"Porcelain","Shade")
        for j in range(30):
            x = a+(b-a)*j/29
            block(battens,"Bronze",rect(line,x-.084,x+.084,d-.46,d+4.51),
                  28.68,28.92,"Brass","Bronze")
    for part in (rim,trellis,battens):
        part.finish()


def model():
    podium()
    court()
    apartments()
    balcony(WEST,"West")
    balcony(EAST,"East")
    roof()


if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
