"""P.H. Plaza del Pacifico, Calidonia. Local metres, Avenida Haití to +Y.

maranon.plan.json, © OpenStreetMap contributors, ODbL 1.0, 2026-12-26.
Mapped outlines, levels and flat off-white wing roofs. All vertical
dimensions (3.2 m per level), colours except those roofs, entrances,
facades and services are design estimates. No photographic inputs.
"""
from math import dist
from maranon import Part, ring, build, wall, outward, mix, edges

SITE = "plazapacifico"
LOT = ring(SITE, 1383572850)
HAITI = ring(SITE, 179079692)
BELICE = ring(SITE, 1310777928)
LINK = ring(SITE, 1383572851)
STEP, BASE = 3.2, .70
DECK, TOP = 2*STEP, 5*STEP
# Opening fractions, going and tread elevations including the landing.
# First treads use the supplied doorway grade probes relative to 4.47 m.
FLIGHTS = {
    (HAITI[6],HAITI[7]): (.402,.598,.30,(.585,.720,.855,.990)),
    (LINK[26],LINK[27]): (.375,.575,.28,(.150,.318,.486,.654,.822,.990)),
}
COLLECTIONS = (
    "Perimeter and low link", "Avenida Haití wing", "Belice wing",
    "Corner loggias", "Apartment windows and stairs",
    "Recessed entrances", "Flat roofs and drainage",
)
PALETTE = {
    "Limewash": ("Paint","f4efe3"), "Shell": ("Paint","e4daca"),
    "Sage": ("Paint","88a69e"), "Lagoon": ("Paint","417671"),
    "Clay": ("Paint","c57a55"), "Shade": ("Paint","abafa5"),
    "Membrane": ("Paint","fffffd"),
    "Skirt": ("Concrete","77776f"), "Terrazzo": ("Concrete","beb8aa"),
    "Soffit": ("Concrete","999d95"), "Pumice": ("Concrete","cfcdc1"),
    "Court": ("Concrete","babdb6"),
    "Pool": ("Glass","325660"), "Reflection": ("Glass","56747c"),
    "Storm": ("Glass","3c5b69"), "Deep": ("Glass","233f48"),
    "Reed": ("Glass","719593"), "Foyer": ("Glass","19353c"),
    "Graphite": ("Metal","30464b"), "Pewter": ("Metal","677978"),
    "Enamel": ("Metal","dbe1db"), "Copper": ("Metal","c78f5e"),
}


def cap(part, color, path, z, down=False):
    part.face(color, *((x,y,z) for x,y in (path[::-1] if down else path)))


def span(line, l, r, projection=0):
    a,b = outward(*line, projection)
    length = dist(a,b)
    return mix(a,b,l/length), mix(a,b,r/length)


def strip(part, color, line, l, r, z, t, d):
    wall(part,color,*span(line,l,r,d),z,t)


def beam(part, color, line, l, r, z, t, d, back=0, lid=None):
    """Returned sill or blade with buried back and a closed underside."""
    a,b = span(line,l,r,d)
    c,e = span(line,l,r,back)
    for p,q in ((c,a),(a,b),(b,e)):
        wall(part,color,p,q,z,t)
    cap(part,color,[a,b,e,c],z,True)
    cap(part,lid or color,[a,b,e,c],t)


def foundation():
    base = Part(1,"Continuous stone skirt to 700 mm")
    cap(base,"Skirt",LOT,0,True)
    for _,line in edges(LOT):
        if line in FLIGHTS:
            l,r,_,levels = FLIGHTS[line]
            length = dist(*line)
            a,b = span(line,l*length,r*length)
            wall(base,"Skirt",line[0],a,0,BASE)
            wall(base,"Skirt",a,b,0,levels[0])
            wall(base,"Skirt",b,line[1],0,BASE)
        else:
            wall(base,"Skirt",*line,0,BASE)
    base.finish()


def roof(name, path):
    rim = Part(7,name+" | scalloped parapet and white roof")
    normals = []
    for _,(a,b) in edges(path):
        x,y = outward(a,b,-1)[0]
        normals.append((x-a[0],y-a[1]))
    inner = []
    for i,(x,y) in enumerate(path):
        a,b = normals[i-1]
        c,d = normals[i]
        k = .19/(1+a*c+b*d)
        inner.append((x+k*(a+c),y+k*(b+d)))
    for i,(a,b) in edges(path):
        p,q = inner[i],inner[(i+1)%len(path)]
        cap(rim,"Membrane",[a,b,q,p],TOP)
        wall(rim,"Pumice",q,p,15.62,TOP)
    cap(rim,"Membrane",inner,15.62)
    rim.finish()

    drains = Part(7,"Near "+name+" | roof sumps and low vent cowls")
    for i in (0,6,12,len(path)-6):
        line = (path[i],path[i+1])
        x = dist(*line)*.5
        a,b = span(line,x-.23,x+.23,-.57)
        c,d = span(line,x-.23,x+.23,-1.03)
        cap(drains,"Pumice",[a,b,d,c],15.628)
        for j in range(5):
            u = x-.15+.065*j
            p,q = span(line,u,u+.042,-.68)
            r,s = span(line,u,u+.042,-.92)
            cap(drains,"Graphite",[p,q,s,r],15.638)
    for offset in (-6.5,5.4):
        x,y = mix(path[0],path[1],.5)
        x -= 19
        y += offset
        drains.box("Pumice",x-1.1,x+1.1,y-.56,y+.56,15.6,15.74)
        for u in (x-.46,x+.46):
            drains.box("Graphite",u-.31,u+.31,y-.34,y+.34,15.71,15.88)
            drains.box("Pewter",u-.37,u+.37,y-.4,y+.4,15.84,15.94,"Enamel")
    drains.finish()


def entry(front, back, name, going, levels):
    """Each tread closes against the next riser and both portal cheeks."""
    steps = Part(6,name+" | stone treads and entry portal")
    doors = Part(6,"Mid "+name+" | paired doors and sidelights")
    detail = Part(6,"Near "+name+" | pulls, intercom and shade fins")
    width = dist(*front)
    m = width/2
    a,b = front
    for i,(h,t) in enumerate(zip(levels,levels[1:]),1):
        c,d = outward(*front,-going*i)
        cap(steps,"Terrazzo",[a,b,d,c],h)
        wall(steps,"Shell",c,d,h,t)
        wall(steps,"Clay",a,c,h,3.23)
        wall(steps,"Clay",d,b,h,3.23)
        a,b = c,d
    h = levels[-1]
    c,d = back
    cap(steps,"Terrazzo",[a,b,d,c],h)
    wall(steps,"Clay",a,c,h,3.23)
    wall(steps,"Clay",d,b,h,3.23)
    wall(steps,"Foyer",c,d,h,3.23)
    cap(steps,"Soffit",[*front,d,c],3.23,True)
    wall(steps,"Lagoon",*front,3.23,3.42)
    # Wall brackets follow the rise of the treads on both sides.
    for side in ((front[0],back[0]),(back[1],front[1])):
        left = side[0]==front[0]
        length = dist(*side)
        l,r = (.12,1.16) if left else (length-1.16,length-.12)
        a,b = span(side,l,r,.123)
        c,d = span(side,l,r,.075)
        heights = (1.55,1.96) if left else (1.96,1.55)
        foot = [(x,y,z) for (x,y),z in zip((a,b,d,c),heights+heights[::-1])]
        head = [(x,y,z+.05) for x,y,z in foot]
        detail.face("Copper",*reversed(foot))
        detail.face("Copper",*head)
        for i,(v,w) in edges(foot):
            detail.face("Copper",v,w,head[(i+1)%4],head[i])
        for f in (.12,.88):
            u = l+(r-l)*f
            z = heights[0]+(heights[1]-heights[0])*f
            beam(detail,"Graphite",side,u-.02,u+.02,z+.009,z+.041,.098)
    # Bronze drip and downlights under the canopy.
    beam(doors,"Copper",front,.08,width-.08,3.19,3.24,-.035,-.093)
    for u in (m-.83,m+.83):
        a,b = span(front,u-.19,u+.19,-.69)
        c,d = span(front,u-.19,u+.19,-.87)
        detail.prism("Enamel",[a,b,d,c],3.20,3.245)
    for l,r in ((.14,m-.99),(m+.99,width-.14)):
        strip(doors,"Pool",back,l,r,h+.24,3.17,.022)
        for i in range(5):
            u = l+.09+i*(r-l-.18)/4
            beam(detail,"Copper",back,u-.026,u+.026,h-.012,3.245,.18)
    for x in (m-.96,m,m+.96):
        beam(doors,"Enamel",back,x-.034,x+.034,h-.021,3.25,.067)
    for z in (h,3.11):
        strip(doors,"Pewter",back,m-.925,m+.925,z,z+.09,.027)
    for x in (m-.13,m+.13):
        for z in (1.76,2.18):
            beam(detail,"Pewter",back,x-.016,x+.016,z,z+.025,.094)
        p,q = span(back,x-.02,x+.02,.117)
        r,s = span(back,x-.02,x+.02,.083)
        detail.prism("Copper",[p,q,s,r],1.68,2.29)
    beam(detail,"Graphite",back,m+1.01,m+1.14,2.03,2.29,.22)
    strip(detail,"Reed",back,m+1.03,m+1.12,2.18,2.25,.231)
    for part in (steps,doors,detail):
        part.finish()


def balcony(body, rails, fine, front, back, first, seed):
    """Corner cuts have solid slab noses, deep sliding doors and open guards."""
    width = dist(*front)
    for k in range(first,5):
        z = k*STEP
        floor = BASE if k==0 else (DECK if k==first else z+.22)
        ceiling = z+(2.61 if k==4 else 2.9)
        sill = floor+.34
        # Fill the band from the previous soffit to the top of the low curb.
        bottom = floor if k==first else z-.30
        wall(body,"Limewash",*front,bottom,sill)
        a,b = outward(*front,-.18)
        cap(body,"Shell",[*front,b,a],sill)
        wall(body,"Shade",b,a,floor,sill)
        c,d = back
        cap(body,"Terrazzo",[a,b,d,c],floor)
        cap(body,"Soffit",[*front,d,c],ceiling,True)
        wall(body,"Shade",front[0],c,floor,ceiling)
        wall(body,"Shade",d,front[1],floor,ceiling)
        wall(body,"Lagoon",c,d,floor,ceiling)
        strip(body,"Deep" if (k+seed)%3 else "Pool",back,.29,width-.29,
              floor+.04,ceiling-.14,.022)
        for u in (.29,width*.43,width-.29):
            strip(rails,"Enamel",back,u-.032,u+.032,floor,ceiling-.12,.056)
        strip(fine,"Pewter",back,.26,width-.26,ceiling-.51,ceiling-.47,.061)
        # The guard spans between the side walls. Ends are embedded.
        for j in range(4):
            u = .14+(width-.28)*j/3
            p,q = span(front,u-.022,u+.022,-.065)
            r,s = span(front,u-.022,u+.022,-.118)
            for _,line in edges([p,q,s,r]):
                wall(rails,"Graphite",*line,sill,floor+1.025)
        for j in range(5):
            h = floor+.46+.141*j
            part = rails if j==4 else fine
            a,b = outward(*front,-.045 if j==4 else -.108)
            c,d = outward(*front,-.14 if j==4 else -.154)
            t = h+(.061 if j==4 else .027)
            wall(part,"Graphite",a,b,h,t)
            wall(part,"Graphite",d,c,h,t)
            cap(part,"Graphite",[a,b,d,c],h,True)
            cap(part,"Enamel" if j==4 else "Pewter",[a,b,d,c],t)


def windows(parts, line, kind, first, last, seed):
    """Groups of casements alternate with utility screens and stair lights."""
    glass, shades, trim = parts
    w = dist(*line)
    stair = kind=="stair"
    count = 1 if stair else max(1,round(w/3.27))
    pitch = w/count
    for j in range(count):
        x = pitch*(j+.5)
        utility = kind=="service" or (kind=="end" and j==1)
        size = min(1.83,w*.65) if stair else pitch*(.46 if utility else .71)
        l,r = x-size/2,x+size/2
        for k in range(first,last):
            h = k*STEP
            key = (seed*7+j*5+k*3+k*j)%13
            if stair:
                z,t = h+.20,h+(2.48 if k==4 else 2.85)
                if k==1 and first==1:
                    z = 3.65
                color = "Reed"
            else:
                z = h+(1.47 if utility else 1.03)
                if k==0:
                    z += .32
                t = h+(2.74 if k<4 else 2.58)
                color = ("Pool","Storm","Pool","Reflection","Deep")[key%5]
            strip(glass,"Graphite" if utility else color,line,l,r,z,t,.019)
            if utility:
                for n in range(6):
                    u = z+.06+n*(t-z-.1)/6
                    if k<2:
                        beam(trim,"Pewter",line,l+.04,r-.04,u,u+.068,.096)
                    else:
                        strip(trim,"Pewter",line,l+.04,r-.04,u,u+.068,.051)
            elif stair:
                for n in range(1,4):
                    u = z+n*(t-z)/4
                    strip(shades,"Enamel",line,l,r,u-.027,u+.027,.045)
                for u in (l+.09,r-.09):
                    beam(trim,"Shell",line,u-.05,u+.05,z,t,.26)
            else:
                split = x+size*(.13 if (j+seed)%2 else -.13)
                strip(shades,"Enamel",line,split-.032,split+.032,z,t,.047)
                strip(trim,"Pewter",line,l,r,t-.39,t-.34,.041)
                if k==0:
                    # Narrow fixed lower lights on the street side.
                    strip(trim,"Enamel",line,l,r,z+.32,z+.37,.055)
                    beam(trim,"Enamel",line,x-.029,x+.029,z+.034,z+.35,.063)
                    strip(trim,"Pewter",line,l,r,z,z+.045,.054)
                if key in (0,3,6,10):
                    strip(trim,"Reed" if key==6 else "Storm",line,
                          l,split-.032,z+.05,t-.39,.031)
            if not stair:
                beam(shades,"Limewash",line,l-.115,r+.115,t+.01,t+.126,.308,0,"Shell")
                beam(trim,"Pumice",line,l-.05,r+.05,z-.085,z,.147,0,"Shell")
                for u in (l,r):
                    strip(trim,"Enamel",line,u-.025,u+.025,z,t,.044)


def elevation(body, parts, line, first, last, layout, seed, name):
    """Cut niches out of each edge, retaining the exact perimeter at the rim.

    Fractions locate the limits of a recess on its own projected edge.
    The only cut going through two storeys is the entrance stair bay.
    """
    length = dist(*line)
    bottom = DECK if first==2 else BASE
    top = TOP if last==5 else DECK
    paint = "Shell" if last==2 else "Limewash"
    ceiling = top-(.59 if last==5 else .28)
    if layout:
        wall(body,paint,*line,ceiling,top)
    else:
        ceiling = top
    cursor = 0
    for idx,(left,right,kind) in enumerate(layout):
        l,r = left*length,right*length
        strip(body,paint,line,cursor,l,bottom,ceiling,0)
        front = span(line,l,r)
        if kind=="loggia":
            back = outward(*front,-1.29)
            balcony(body,*parts[1],front,back,first,seed)
        else:
            z = bottom
            if kind=="door":
                entry(front,outward(*front,-2.04),name,*FLIGHTS[line][2:])
                z = 3.42
                first_window = 1
                kind = "stair"
            else:
                first_window = first
            back = outward(*front,-.36)
            a,b = front
            c,d = back
            cap(body,"Pumice", [a,b,d,c],z)
            cap(body,"Soffit",[a,b,d,c],ceiling,True)
            wall(body,"Shade",a,c,z,ceiling)
            wall(body,"Shade",d,b,z,ceiling)
            color = {"stair":"Lagoon", "service":"Sage", "end":"Shell",
                     "rooms":"Shell", "court":"Sage"}[kind]
            wall(body,color,c,d,z,ceiling)
            windows(parts[0],back,kind,first_window,last,seed+idx)
        cursor = r
    strip(body,paint,line,cursor,length,bottom,ceiling,0)


def wing(number, name, path, parts):
    body = Part(number,name+" | five floors and stepped reveals")
    shared = {(b,a) for _,(a,b) in edges(LINK)}
    for i,line in edges(path):
        first = 2 if line in shared else 0
        length = dist(*line)
        layout = []
        if i in (0,12):
            layout = [(.055,.945,"end")]
        elif i in (3,9,15,len(path)-3):
            # Diagonals on the eastern end are wider. A slim service
            # window takes the spare width beside the loggia.
            if length>6.5:
                layout = [(.075,.64,"loggia"),(.72,.945,"service")]
            else:
                layout = [(.148,.852,"loggia")]
        elif length>18:
            middle = (*FLIGHTS[line][:2],"door") if line in FLIGHTS else (.402,.598,"stair")
            layout = [(.026,.37,"rooms"),middle,(.63,.974,"rooms")]
        elif length>4:
            layout = [(.10,.90,"court")]
        elevation(body,parts,line,first,5,layout,i+number,name)
    body.finish()
    roof(name,path)


def model():
    foundation()
    panes = Part(5,"Apartment lights and reeded stair glazing")
    sun = Part(5,"Mid Paired casements and returned sun hoods")
    frames = Part(5,"Near Transoms, sills and laundry grilles")
    rails = Part(4,"Mid Sliding frames and balcony handrails")
    wires = Part(4,"Near Horizontal rail infill and fanlights")
    parts = (panes,sun,frames),(rails,wires)
    wing(2,"Haití",HAITI,parts)
    wing(3,"Belice",BELICE,parts)
    link = Part(1,"Two storey link and lightwell floor")
    cap(link,"Court",LINK,DECK)
    for i,line in edges(LINK):
        if i==26:
            layout = [(.025,.34,"rooms"),(*FLIGHTS[line][:2],"door"),(.61,.975,"rooms")]
        elif i==28:
            layout = [((j+.045)/6,(j+.955)/6,"service" if j in (1,4) else "rooms")
                      for j in range(6)]
        elif i in (25,27,29):
            layout = [(.16,.84,"service")]
        elif i in (11,30):
            layout = [(.065,.935,"court")]
        else:
            continue
        elevation(link,parts,line,0,2,layout,i,"Belice")
    for part in (link,panes,sun,frames,rails,wires):
        part.finish()


if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
