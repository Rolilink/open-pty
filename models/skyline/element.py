"""P.H. Element, Calidonia. Run with .venv-blender/bin/python -B models/skyline/element.py.

Plan and counts © OpenStreetMap contributors, ODbL 1.0, Panama 2026-12-26.
Observations from the supplied crop of Guillaume Baviere's 19 March
2017 waterfront photography (Commons CC BY-SA 2.0, grants 1195159055
and 932743802) and the probable neighbour in Ayaita's 21 July 2012
Atalaya view (Commons CC0, page revision 1223640201). Identification
by skyline order is tentative. No image content is used in the meshes.

The pale shaft, punctuated flank, grey bands, paired terrace rhythm and
blade above the flying eave inform this interpretation. Height, proportions,
colours, podium, arrival, inland elevations and construction are estimates.
"""
from math import cos, dist, sin, tau
from sur import Part, ring, build, wall, outward, mix, edges

SITE = "element"
PARENT = ring(SITE, 352060994)
TOWER = ring(SITE, 1583834310)
LOW = ring(SITE, 1583834311)
GROUND, PARK, STEP = 4.7, 2.7, 3.
DECK = GROUND + 6*PARK
EAVE = DECK + 30*STEP
TOP = 118.4
COLLECTIONS = (
    "Seven storey plinth", "Ventilated galleries", "Avenida entrance",
    "Apartment shaft", "Southwest casements", "Folded terraces", "Roof sail",
)
PALETTE = {
    "Chalk": ("Paint", "faf7ef"), "Porcelain": ("Paint", "e7e9e6"),
    "Fog": ("Paint", "a6afb3"), "Mango": ("Paint", "d69c50"),
    "Papaya": ("Paint", "ce6454"), "Lagoon": ("Paint", "48a3b2"),
    "Guava": ("Paint", "b95b78"), "Lime": ("Paint", "acb969"),
    "Myrtle": ("Paint", "38614f"), "Sage": ("Paint", "7b9b68"),
    "Stone": ("Concrete", "c7bca9"), "Soffit": ("Concrete", "b6b9b7"),
    "Cement": ("Concrete", "929b9e"), "Slate": ("Concrete", "535d65"),
    "Shade": ("Concrete", "303b45"), "Atlantic": ("Glass", "264259"),
    "Blue": ("Glass", "42657a"), "Reef": ("Glass", "64899a"),
    "Deep": ("Glass", "1c3344"), "Haze": ("Glass", "8fabb7"),
    "Pewter": ("Metal", "748391"), "Silver": ("Metal", "cad2d3"),
    "Bronze": ("Metal", "b28b5b"), "Graphite": ("Metal", "364654"),
    "Charcoal": ("Metal", "414451"), "Smoke": ("Glass", "546073"),
    "Sky": ("Glass", "58aac4"), "Citron": ("Glass", "cbd566"),
    "Coral": ("Glass", "d87c68"), "Berry": ("Glass", "a66086"),
}


def plate(part, path, z, t, side="Chalk", top="Cement", under="Soffit"):
    assert t > z and sum(x*v-y*u for _, ((x,y),(u,v)) in edges(path)) > 0
    part.face(under, *((x,y,z) for x,y in reversed(path)))
    part.face(top, *((x,y,t) for x,y in path))
    for _, (a,b) in edges(path):
        wall(part, side, a,b,z,t)


def strip(part, color, line, z,t, depth, start=0, end=1):
    a,b = outward(*line,depth)
    wall(part,color,mix(a,b,start),mix(a,b,end),z,t)


def bars(part, color, line, z,t, n, depth=.07, width=.065):
    half = width/(2*dist(*line))
    for i in range(1,n):
        strip(part,color,line,z,t,depth,i/n-half,i/n+half)


def ribbon(part, path, z,t, width, color, lid="Silver"):
    """Continuous solid parapet, mitred at changes of direction."""
    pairs = [outward(a,b,-width) for a,b in zip(path,path[1:])]
    inner = [pairs[0][0]]
    for (_,a),(b,_) in zip(pairs,pairs[1:]):
        inner.append(mix(a,b,.5))
    inner.append(pairs[-1][-1])
    plate(part,path+inner[::-1],z,t,color,lid,color)


def parking_screen(base,mid,fine):
    # The dark panel turns the corner towards Atalaya. Both ends of the
    # folded screen run back into the recessed parking enclosure.
    a,b = (-3.96,-17.52),(14.13,-21.53)
    top = GROUND+5*PARK+.08
    plate(base,[a,b,(14.09,-16.16),(13.28,-16.16),(13.28,-20.47),
                (-3.28,-16.81),(-3.28,-14.32),(-3.96,-14.32)],
          GROUND-.3,top,"Charcoal","Slate","Shade")
    # Narrow coloured lights in a mostly unbroken field. The number and
    # spacing are estimates where the planting obscures the lower screen.
    for k in range(5):
        z = GROUND+k*PARK
        for j in range(4):
            u = .075+j*.126
            line = (mix(a,b,u),mix(a,b,u+.087))
            strip(mid,"Deep",line,z+.4,z+2.38,.025)
            strip(mid,("Sky","Citron","Coral","Smoke")[(j+2*k)%4],
                  line,z+.45,z+2.33,.04,.12,.39)
            bars(fine,"Graphite",line,z+.4,z+2.38,3,.062,.078)
        for line in ((mix(a,b,.59),b),(b,(14.09,-16.16))):
            for i in range(6):
                h = z+.12+i*.45
                strip(fine,"Slate",line,h,h+.034,.02,.015,.985)


def plinth():
    # The shared deck follows all survey corners. Both part polygons tile
    # the lid. Pull the walls back behind the outline at the two doglegs.
    base = Part(1,"Mapped deck and six recessed parking floors")
    base.face("Stone", *((x,y,DECK) for x,y in LOW))
    base.face("Cement", *((x,y,DECK) for x,y in TOWER))
    base.face("Soffit", *((x,y,DECK-.42) for x,y in reversed(PARENT)))
    for _,(a,b) in edges(PARENT):
        wall(base,"Chalk",a,b,DECK-.42,DECK)
    line = [(-15.02,-9.61),(-13.12,-9.61),(-13.10,-13.94),
            (-3.46,-13.94),(-3.45,-17.05),(13.55,-20.81),
            (13.46,17.02),(-15.09,17.)]
    rim = [(-15.44,-10.02),(-13.55,-10.02),(-13.53,-14.41),
           (-3.91,-14.41),(-3.89,-17.45),(14.04,-21.42),
           (13.89,17.48),(-15.53,17.46)]
    mid = Part(2,"Mid Limestone uprights and divided vents")
    fine = Part(2,"Near Recessed bronze and aluminium slats")
    for k in range(6):
        z = GROUND+k*PARK
        plate(base,rim,z-.34,z+.07,"Porcelain" if k else "Stone")
        for i,(a,b) in edges(line):
            wall(base,"Slate" if i in (1,3) else "Shade",a,b,z+.07,z+PARK-(.42 if k==5 else .34))
            if i==4 and k<5:
                continue  # Behind the uninterrupted dark street screen.
            wall(base,"Fog" if i in (5,6,7) else "Stone",*outward(a,b,.025),z+.07,z+.76)
            n = max(1, round(dist(a,b)/3.65))
            for j in range(n):
                span = [mix(a,b,f/n) for f in (j+.06,j+.94)]
                strip(mid,"Pewter",span,z+.77,z+.88,.05)
                if i in (2,4):
                    for m in range(1,9):
                        s = m/9
                        strip(fine,"Bronze" if m in (3,4) else "Silver",
                              span,z+.88,z+2.21,.13,s-.021,s+.021)
                else:
                    for h in (1.,1.34,1.68,2.02):
                        strip(fine,"Pewter",span,z+h,z+h+.09,.095)
                    bars(fine,"Graphite",span,z+.89,z+2.23,3,.13,.10)
                if not k and i not in (0,1,3):
                    p,q = mix(a,b,(j+.012)/n), mix(a,b,(j+.083)/n)
                    mid.prism("Porcelain",[*outward(p,q,.26),*reversed(outward(p,q,-.06))],
                              GROUND-.05,DECK-.24)
    parking_screen(base,mid,fine)
    # Low protective wall around the exposed courtyard and angled street tip.
    ribbon(base,[(-3.82,-14.54),(-3.8,-17.33),(13.95,-21.26),
                 (13.8,17.36),(-15.44,17.32),(-15.4,3.6)],DECK-.08,DECK+.94,.19,"Porcelain")
    for part in (base,mid,fine):
        part.finish()


def benches():
    """Estimated planted seats flanking the clear route to the lobby."""
    seats = Part(3,"Mid Stone planter benches")
    detail = Part(3,"Near Folded foliage and slatted seats")
    for sign in (-1,1):
        x = 2.6+sign*3.38
        seats.box("Slate",x-.36,x+.36,-15.21,-12.95,.10,.34)
        seats.box("Porcelain",x-.45,x+.45,-15.31,-12.86,.28,.77,"Myrtle")
        seats.box("Bronze",x-.462,x+.462,-15.322,-12.848,.685,.725)
        b = x-sign*.649
        for y in (-15.,-13.2):
            seats.box("Slate",b-.16,b+.16,y-.08,y+.08,.11,.56)
        for j in range(4):
            u = b-.209+j*.109
            detail.box("Bronze",u,u+.094,-15.14,-13.04,.535,.61)
        for i in range(6):
            # Alternating rosettes with solid triangular-section leaves.
            cx,cy = x+.132*(-1)**i,-15.06+i*.39
            for j in range(6):
                angle = tau*(j+.325*i+.17*sign)/6
                dx,dy = cos(angle),sin(angle)
                r = .26+.035*((i+2*j)%4)
                h = 1.04+.088*((3*i+j)%5)
                foot = (cx+.035*dx,cy+.035*dy,.73)
                tip = (cx+r*dx,cy+r*dy,h)
                outline = [(cx+.53*r*dx-t*dy,cy+.53*r*dy+t*dx,.76+.62*(h-.76))
                           for t in (-.092,.092)]
                ridge = (cx+.35*r*dx,cy+.35*r*dy,.79+.62*(h-.76))
                tint = "Myrtle" if (i+j)%3==0 else "Sage"
                for _,(a,b) in edges(outline+[ridge]):
                    detail.face(tint,foot,b,a)
                    detail.face(tint,a,b,tip)
    seats.finish()
    detail.finish()


def arrival():
    lobby = Part(3,"Recessed entrance court and splayed portico")
    frame = Part(3,"Mid Travertine piers and bronze door surround")
    fine = Part(3,"Near Paired pulls transoms and soffit inlays")
    path = [(-14.93,-9.34),(-12.94,-9.34),(-12.94,-13.33),
            (-4.88,-13.33),(-3.18,-12.09),(8.38,-12.09),
            (10.04,-14.81),(13.21,-14.81),(13.16,16.76),(-14.94,16.76)]
    lobby.face("Slate", *((x,y,0.) for x,y in reversed(path)))
    for i,(a,b) in edges(path):
        glass = i in (2,3,4,5,6)
        wall(lobby,"Atlantic" if glass else "Stone",a,b,0,GROUND-.34)
        if glass:
            bars(frame,"Silver",(a,b),.12,4.36,round(dist(a,b)/1.45))
            for h in (.16,2.86,3.88):
                strip(fine,"Pewter",(a,b),h,h+.09,.045)
            for h in (1.08,1.19):
                strip(fine,"Haze",(a,b),h,h+.034,.041)
        else:
            strip(frame,"Slate",(a,b),.01,.58,.045)
            bars(fine,"Cement",(a,b),.58,4.36,round(dist(a,b)/1.7),.036,.033)
    walk = [(-3.64,-17.24),(13.47,-21.02),(13.47,-14.65),
            (10.19,-14.65),(8.46,-11.91),(-3.64,-11.91)]
    plate(lobby,walk,.006,.125,"Slate","Stone")
    hood = [(-2.16,-15.91),(5.78,-17.64),(7.24,-16.36),(7.24,-11.94),(-2.16,-11.94)]
    plate(lobby,hood,3.43,3.73,"Porcelain","Cement","Bronze")
    for a,b in zip(hood,hood[1:]):
        strip(frame,"Graphite",(a,b),3.49,3.56,.024)
    for x,y in ((-2.88,-16.14),(8.19,-17.73),(12.32,-19.44)):
        lobby.box("Stone",x-.34,x+.34,y-.48,y+.48,.1,4.43)
        frame.box("Slate",x-.37,x+.37,y-.51,y+.51,.09,.64)
        fine.box("Bronze",x-.36,x+.36,y-.50,y+.50,.61,.69)
    for x in (-1.55,6.54):
        frame.box("Graphite",x-.09,x+.09,-15.68,-15.46,.11,3.51)
    for j in range(12):
        x = -1.2+.643*j
        fine.box("Stone",x,x+.058,-15.71,-12.04,3.395,3.45)
    for s in (-1,1):
        x = 2.6+s*1.48
        frame.box("Bronze",x-.105,x+.105,-12.53,-12.01,.09,3.13)
        x = 2.6+s*.16
        fine.box("Bronze",x-.033,x+.033,-12.37,-12.31,.79,1.99)
        for h in (.85,1.87):
            fine.box("Bronze",x-.022,x+.022,-12.35,-12.12,h,h+.044)
    frame.box("Bronze",.97,4.23,-12.56,-12.04,3.,3.21)
    frame.box("Pewter",2.56,2.64,-12.24,-12.15,.11,2.99)
    strip(frame,"Blue",path[4:6],.13,3.,.105,.375,.625)
    for i in range(11):
        x = -3.1+1.48*i
        fine.box("Cement",x,x+.024,-17.17-.221*(x+3.1),-14.87,.106,.132)
    # Slatted vehicle gate beside the pedestrian court.
    strip(frame,"Shade",path[2:4],.02,3.56,.11,.08,.92)
    for j in range(19):
        z = .14+j*.178
        strip(fine,"Pewter",path[2:4],z,z+.09,.14,.09,.91)
    for part in (lobby,frame,fine):
        part.finish()


# Front and back curtain walls are set well inside the mapped terrace edges.
# SW wall runs from the rear corner towards the avenue (TOWER[4:6]).
FRONT = [(-13.32,-10.45),(8.97,-10.45)]
BACK = [(8.97,6.7),(-9.17,6.7),(-12.48,2.26),(-13.48,2.26)]
SHELL = FRONT + BACK + [(-13.48,TOWER[4][1]),TOWER[4],TOWER[5],
                        (-13.32,TOWER[6][1]+.001)]
ACCENTS = ("Lagoon","Papaya","Guava","Lime","Mango","Lagoon","Guava")


def punched(part, line, low, high, glass):
    """Four returns into a genuine opening, with the pane at the back."""
    c,d = outward(*line,-.235)
    wall(part,glass,c,d,low,high)
    def loop(a,b):
        return [(*a,low),(*b,low),(*b,high),(*a,high)]
    outer,inner = loop(*line),loop(c,d)
    for i,(a,b) in edges(outer):
        part.face("Soffit" if i==0 else "Fog",a,b,inner[(i+1)%4],inner[i])


def casements():
    side = Part(5,"Punched southwest wall and two smoke grey belts")
    sashes = Part(5,"Mid Staggered coloured lights and clerestories")
    detail = Part(5,"Near Aluminium sashes and projecting window heads")
    a,b = TOWER[4:6]
    for k in range(30):
        z = DECK + k*STEP
        color = "Fog" if k in (15,18,29) else "Chalk"
        # A deep pair of lights beside a wide high vent and narrow drop light.
        cursor = a
        for j,(start,end,h) in enumerate(((.085,.309,.82),(.35,.582,1.49),(.596,.636,.87))):
            start += .019 if not j and k%5 in (1,2) else 0
            p,q = mix(a,b,start),mix(a,b,end)
            lo,hi = z+h,z+2.44
            wall(side,color,cursor,p,z,z+STEP)
            wall(side,color,p,q,z,lo)
            wall(side,color,p,q,hi,z+STEP)
            punched(side,(p,q),lo,hi,("Deep","Blue","Atlantic")[(k+j)%3])
            if not j:
                if k%7 not in (0,3):
                    left = .035 if k%4<2 else .713
                    strip(sashes,ACCENTS[k%7],(p,q),lo,hi,-.19,left,left+.25)
                bars(detail,"Silver",(p,q),lo,hi,3,-.144,.074)
                strip(detail,"Pewter",(p,q),lo+.085,lo+.16,-.101)
            elif j==1:
                strip(detail,"Silver",(p,q),hi-.19,hi-.125,-.15)
                u,v = mix(p,q,.014),mix(p,q,.986)
                plate(detail,[*outward(u,v,-.04),*reversed(outward(u,v,-.29))],
                      hi-.09,hi+.05,"Porcelain")
            cursor = q
        wall(side,color,cursor,b,z,z+STEP)
    for part in (side,sashes,detail):
        part.finish()


def corner_lights():
    # Local +X faces Atalaya. Keep this narrow glazed return separate
    # from the earlier punched elevation on the opposite end.
    bay = Part(4,"Northeast corner casements and pale spandrels")
    fine = Part(4,"Near Corner meeting stiles and transoms")
    bay.box("Smoke",8.12,9.09,-10.59,-9.12,DECK,EAVE,"Porcelain")
    for line in ([(8.12,-10.59),(9.09,-10.59)],[(9.09,-10.59),(9.09,-9.12)]):
        for u in (0,.94):
            strip(bay,"Silver",line,DECK,EAVE,.022,u,u+.06)
        bars(fine,"Silver",line,DECK,EAVE,2,.028,.054)
        for k in range(30):
            z = DECK+k*STEP
            strip(bay,"Porcelain",line,z,z+.27,.031)
            strip(fine,"Silver",line,z+1.12,z+1.18,.026)
            strip(fine,"Graphite",line,z+.28,z+1.12,.012,.065,.475)
    bay.finish()
    fine.finish()


def shaft():
    skin = Part(4,"Thirty residential levels and shadowed sliding walls")
    mid = Part(4,"Mid Corner pilasters and inland lights")
    trim = Part(4,"Near Divided panes and deep jambs")
    east = [FRONT[1],BACK[0]]
    for i,(a,b) in edges(SHELL):
        if i == 7:
            continue  # Perforated wall modelled separately.
        color = "Atlantic" if i in (0,2,3) else "Porcelain" if i==1 else "Chalk"
        wall(skin,color,a,b,DECK,EAVE)
    skin.face("Cement", *((x,y,EAVE) for x,y in SHELL))
    for line in (FRONT,BACK[:2],BACK[1:3]):
        n = round(dist(*line)/1.33)
        bars(mid,"Porcelain",line,DECK,EAVE,max(2,n//4),.115,.28)
        bars(trim,"Silver",line,DECK,EAVE,n,.07,.077)
    for k in range(30):
        z = DECK+k*STEP
        for j,line in enumerate((FRONT,BACK[:2],BACK[1:3])):
            strip(mid,"Shade",line,z+2.63,z+2.97,.04)
            n = (8,6,2)[j]
            for i in range(n):
                shade = ("Blue","Atlantic","Deep","Reef","Atlantic")[(3*k+i*2+j)%5]
                if shade!="Atlantic":
                    strip(trim,shade,line,z+.12,z+2.63,.03,i/n,(i+1)/n)
            strip(trim,"Pewter",line,z+2.51,z+2.58,.052)
        if k in (15,18,29):
            strip(mid,"Fog",east,z,z+STEP,.018)
        for j,(u,v) in enumerate(((.19,.226),(.235,.447),(.552,.68),(.766,.957))):
            p,q = mix(*east,u),mix(*east,v)
            lo,hi = z+(.74 if j in (0,3) else 1.73 if j==1 else 1.16),z+2.46
            strip(skin,"Deep" if (j+k)%3 else "Blue",(p,q),lo,hi,.04)
            if j==1:
                # Short shade over the high light beside the drop sash.
                plate(trim,[*outward(p,q,.19),q,p],hi-.06,hi+.04,"Fog","Silver","Slate")
            elif j==3:
                strip(mid,("Sky","Coral","Citron","Berry")[k%4],(p,q),lo,hi,
                      .058,.02 if k%2 else .78,.22 if k%2 else .98)
            else:
                strip(mid,"Pewter",(p,q),lo-.102,lo,.11)
            if j>=2:
                bars(trim,"Silver",(p,q),lo,hi,3,.075)
            strip(trim,"Silver",(p,q),hi-.32,hi-.263,.076)
    for part in (skin,mid,trim):
        part.finish()


def haunch(part,x,shift,z):
    # The deep edge folds down to the shorter slab one level below.
    # Leave the alternate end open, with the guard visible in the reveal.
    left = [(x,-13.93,z-.1),(x+shift,-11.84,z-STEP+.04),
            (x+shift,-10.37,z-STEP+.04),(x,-10.37,z-.1)]
    right = [(u+.28,v,w) for u,v,w in left]
    part.face("Porcelain",*reversed(left))
    part.face("Chalk",*right)
    for i,(a,b) in edges(left):
        part.face("Porcelain" if i==0 else "Soffit",a,b,right[(i+1)%4],right[i])


def street_guard(slabs,glass,trim,z,k):
    # A closed front band survives at distance. Fit the short returns to
    # its inside face and bury their other ends in the sliding wall.
    wide = k%2==0
    x1,x2,y = (-13.18,8.68,-14.34) if wide else (-12.51,8.04,-12.6)
    line = [(x1,y),(x2,y)]
    base = "Reef" if wide else "Smoke"
    slabs.box(base,x1,x2,y,y+.1,z+.04,z+1.02,"Silver")
    hues = ("Sky","Berry","Coral","Citron","Sky","Coral","Berry","Citron")
    offset = (k//2+3*(k%2))%len(hues)
    for i in range(10):
        if i in (2,5,8):
            continue
        strip(glass,hues[(offset+i)%len(hues)],line,z+.095,z+1.,.012,i/10,(i+1)/10)
    strip(trim,"Silver",line,z+.978,z+1.025,.021)
    bars(trim,"Silver",line,z+.09,z+.978,10,.02,.043)
    for x,side in ((x1,1),(x2,-1)):
        u,v = sorted((x,x+.1*side))
        glass.box(hues[(offset+side)%len(hues)],u,v,y+.1,-10.39,z+.04,z+1.02,"Silver")
        edge = [(x,y+.1),(x,-10.46)]
        if side==1:
            edge.reverse()
        strip(trim,"Silver",edge,z+.978,z+1.025,.015)
        bars(trim,"Pewter",edge,z+.09,z+.978,2,.016,.04)


def terraces():
    # The oblique view suggests recessed fins but doesn't resolve their
    # spacing. Follow the three existing front pilasters. The slabs divide
    # these continuous solids into bays, ending below the open roof gallery.
    screens = Part(6,"Near Recessed gallery privacy screens")
    for i in (1,2,3):
        x,y = mix(*FRONT,i/4)
        screens.box("Soffit",x-.09,x+.09,y-1.51,y+.04,DECK+.05,EAVE-STEP-.04)
    screens.finish()
    for first in (0,10,20):
        label = f" L{first+8:02} to L{first+17:02}"
        slabs = Part(6,"Paired brise soleil and return slabs"+label)
        glass = Part(6,"Mid Mitred wind screens and white returns"+label)
        trim = Part(6,"Near Balcony stanchions and cap rails"+label)
        for k in range(first,first+10):
            z = DECK + k*STEP
            wide = k%2 == 0
            if wide:
                front = [(-13.61,-10.27),(-13.61,-13.98),(-13.18,-14.52),
                         (8.68,-14.52),(9.12,-13.98),(9.12,-10.26)]
                if k:
                    haunch(slabs,-13.57,.67,z)
                    haunch(slabs,8.79,-.64,z)
            else:
                front = [(-12.94,-10.27),(-12.94,-12.18),(-12.51,-12.78),
                         (8.04,-12.78),(8.48,-12.18),(8.48,-10.26)]
            rear = TOWER[:4]+[(-13.55,3.55),(-13.55,2.08),
                              (-12.26,2.08),(-8.98,6.38),(9.06,6.38)]
            plate(slabs,front,z-(.145 if wide else .115),z+.09,
                  "Chalk" if wide else "Porcelain","Stone")
            plate(slabs,rear,z-.21,z+.076,"Porcelain","Soffit")
            street_guard(slabs,glass,trim,z,k)
            rail = [mix(p,(-2,0),.011) for p in rear[:6]]
            rail.insert(0,(8.86,6.56))
            rail[-1] = (-13.38,2.19)
            ribbon(glass,rail,z+.031,z+1.105,.107,"Porcelain")
            for a,b in zip(rail,rail[1:]):
                strip(trim,"Silver",(a,b),z+1.045,z+1.105,.016)
                strip(trim,"Fog",(a,b),z+.82,z+.93,.024,.02,.98)
        for part in (slabs,glass,trim):
            part.finish()


def wedge(part, path, height, thickness, finish, top, bottom):
    """Closed tapered roof element with planar sloping upper face."""
    lid = [(x,y,height(x,y)) for x,y in path]
    base = [(x,y,z-thickness(x,y)) for x,y,z in lid]
    part.face(top,*lid)
    part.face(bottom,*reversed(base))
    for i,(a,b) in edges(base):
        part.face(finish,a,b,lid[(i+1)%len(path)],lid[i])


def sail():
    cap = Part(7,"Chamfered overhang and rising white sail")
    recess = Part(7,"Mid Roof shadow joint and lift housing")
    ribs = Part(7,"Near Bronze soffit ribs and plant louvers")
    # The crest is a screen above the thirtieth apartment, not another floor.
    blade = [(-15.42,.16),(.42,.16),(.42,3.32),(-15.42,3.32)]
    def crest(x,y):
        return TOP-.148*(x+15.42)
    wedge(cap,blade,crest,lambda x,y: crest(x,y)-EAVE+.14,
          "Chalk","Porcelain","Soffit")
    cap.box("Porcelain",-10.77,-3.85,-5.86,.26,EAVE-.16,EAVE+3.1,"Cement")
    recess.box("Graphite",-10.22,-4.3,-5.32,-.51,EAVE+3.02,EAVE+3.7)
    for i in range(5):
        z = EAVE+3.16+i*.112
        strip(ribs,"Silver",[(-10.21,-5.32),(-4.31,-5.32)],z,z+.055,.04)
    for j in range(3):
        x = -13.36+j*2.78
        strip(recess,"Slate",[(x,.16),(x+.35,.16)],EAVE+4.12,EAVE+4.56,.03)
    # Upturned sea edge with tapering underside and two bearing fins.
    wing = [(-13.52,-7.45),(-13.52,-13.38),(-11.58,-14.53),
            (7.46,-14.53),(9.07,-12.91),(8.94,-6.52),(-7.85,-5.54)]
    def plane(x,y):
        return EAVE+.65-.178*(y+6)-.017*(x+3)
    def gauge(x,y):
        return .62+.036*(y+6)
    wedge(cap,wing,plane,gauge,"Chalk","Porcelain","Stone")
    for x in (-12.5,6.25):
        support = [(x,-10.14),(x+.43,-10.14),(x+.43,-7.87),(x,-7.87)]
        wedge(cap,support,lambda x,y: plane(x,y)-gauge(x,y)+.11,
              lambda x,y: plane(x,y)-gauge(x,y)-EAVE+.25,
              "Porcelain","Fog","Soffit")
    for a,b in zip(wing,wing[1:]):
        p,q = outward(a,b,.022)
        recess.face("Pewter",(*p,plane(*p)-.152),(*q,plane(*q)-.152),
                    (*q,plane(*q)-.093),(*p,plane(*p)-.093))
    for i in range(19):
        x = -11.56+i*1.02
        path = [(x,-14.12),(x+.083,-14.12),(x+.083,-10.53),(x,-10.53)]
        wedge(ribs,path,lambda x,y: plane(x,y)-gauge(x,y)+.026,
              lambda x,y:.104,"Bronze","Soffit","Bronze")
    ribbon(recess,[(8.83,-6.19),(8.83,6.56),(-9.06,6.56),(-12.33,2.11)],
           EAVE-.09,EAVE+.56,.18,"Porcelain")
    for part in (cap,recess,ribs):
        part.finish()


def model():
    plinth()
    arrival()
    benches()
    shaft()
    corner_lights()
    casements()
    terraces()
    sail()


if __name__ == "__main__":
    build(SITE, PALETTE, COLLECTIONS, model)
