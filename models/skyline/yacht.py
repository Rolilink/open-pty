"""P.H. Yacht Club on Avenida Balboa. Independent Blender construction.
OSM w146641906, w1573432472 and w1573432473. See yacht.sources.json.
Use bpy 5.3.1 in background mode, as described in balboa.md.
"""
from math import dist, cos, sin, tau
from balboa import Part, build, edges, mix, outward, ring, wall

COLLECTIONS = ("Parking plinth","Balboa entrance","Leisure deck","Apartments",
               "Balcony edges","Fins and curtain wall","Raked glass crown")
PALETTE = {
    "Limestone": ("Concrete","d0cbc0"), "Soffit": ("Concrete","9ca8af"),
    "Plaster": ("Concrete","e5e5df"), "Slate": ("Concrete","697b89"),
    "White": ("Paint","f4f4ee"), "Mist": ("Paint","dcebee"),
    "Pale aqua": ("Paint","b7d9dd"), "Coping": ("Paint","e7edea"),
    "Teal": ("Glass","316076"), "Marine": ("Glass","294c62"),
    "Sea": ("Glass","456d7c"), "Recess": ("Glass","243e50"),
    "Shade": ("Glass","527785"), "Balustrade": ("Glass","6d929c"),
    "Pool": ("Glass","43a1b2"), "Lobby": ("Glass","344f5b"),
    "Nickel": ("Metal","b5c9d0"), "Steel": ("Metal","547182"),
    "Vent": ("Metal","354e5a"), "Graphite": ("Metal","283e49"),
    "Frame": ("Metal","d5dedd"), "Brass": ("Metal","ba9d68"),
    "Plant": ("Paint","547563"), "Leaf": ("Paint","75955d")}
BASE = [(x*.989,y*.996) for x,y in ring("yacht",1573432473)]
EDGE = ring("yacht",1573432472)
DECK = 22.4
PITCH = 3.2
ROOF = DECK + 50*PITCH

def cylinder(part, paint, x, y, radius, a, b, count=12):
    part.prism(paint, [(x+radius*cos(n*tau/count), y+radius*sin(n*tau/count))
                      for n in range(count)], a, b)

def strip(part, paint, p, q, d, z, h):
    wall(part, paint, *outward(p,q,d), z, z+h)

def podium():
    garage = Part(1,"Seven levels on Avenida Balboa")
    # Recess the south-east wall behind the outer podium edge.
    backing = [(x,max(y,-31.1)) for x,y in BASE]
    garage.prism("Recess",backing,0,DECK-.36,"Slate")
    garage.prism("Coping",BASE,DECK-.36,DECK,"Limestone")
    ribs = Part(1,"Mid Pale parking bands")
    shades = Part(1,"Near Louver blades and end caps")
    for i,(p,q) in edges(backing):
        if i == 3:
            continue
        n = round(dist(p,q)/5)
        for j in range(n):
            mid = (j+.5)/n
            strip(garage,"Plaster",mix(p,q,mid-.075/n),mix(p,q,mid+.075/n),
                  .04,0,DECK-.36)
        for level in range(1,7):
            z = 4.6+(level-1)*2.9
            strip(ribs,"Mist",p,q,.07,z,.42)
            for t in range(5):
                strip(shades,"Steel",p,q,.08,z+.65+.41*t,.11)
    garage.finish()
    ribs.finish()
    shades.finish()
    face = Part(1,"Limestone stripe and curved white cheek")
    cylinder(face,"White",-11.14,-31.43,2.02,0,DECK-.34,20)
    face.box("Plaster",-.2,10.3,-33.48,-31.04,9.45,DECK-.2)
    face.box("Limestone",11.38,12.39,-33.62,-31,0,DECK-.18)
    face.box("Slate",-13.09,-11.2,-31.47,-31,0,DECK-.15)
    face.box("Slate",12.32,13.07,-32.97,-31,0,DECK-.16)
    face.box("Vent",-9.18,11.42,-32.49,-30.98,4.75,9.47)
    face.box("Slate",-9.18,-.18,-32.68,-30.98,9.45,DECK-.35)
    face.finish()
    grille = Part(1,"Mid Bay lattice and sunscreen")
    screen = Part(1,"Near Bronze mullions and blade shadow")
    for i in range(28):
        z = 5.01+.58*i
        x = 11.36 if z<9.4 else -.15
        grille.box("Nickel",-9.2,x,-32.94,-32.42,z,z+.105)
        screen.box("Graphite",-9.2,x,-32.85,-32.46,z-.105,z-.01)
    for x in (-8.86,-6.04,-3.22,-.38,2.46,5.3,8.15,11.12):
        screen.box("Steel",x,x+.09,-32.98,-32.45,4.9,DECK-.32 if x<-.3 else 9.45)
    for i in range(1,11):
        x = -.18+i*.95
        wall(screen,"Mist",(x,-33.51),(x+.028,-33.51),9.61,21.86)
    grille.finish()
    screen.finish()

def entry():
    threshold = Part(2,"Sheltered entry court")
    threshold.box("Limestone",-9.67,11.55,-33.68,-30.79,.02,.14)
    threshold.box("Coping",-9.43,11.77,-33.74,-30.76,4.35,4.77)
    threshold.box("Lobby",-8.63,10.18,-31.29,-30.83,.13,4.36)
    for x in (-7.82,-3.67,4.37,8.54):
        cylinder(threshold,"Limestone",x,-33.01,.26,.08,4.38)
    threshold.finish()
    portals = Part(2,"Mid Balboa door and portal")
    portals.box("Graphite",-2.29,3.21,-33.59,-30.86,3.53,3.81)
    portals.box("Marine",-1.98,2.9,-31.84,-31.1,.13,3.55)
    for x in (-2.11,2.89):
        portals.box("Frame",x,x+.135,-31.99,-31.16,.15,3.57)
    for x in (-7.13,5.26):
        portals.box("Plaster",x,x+2.65,-33.51,-32.71,.13,.6)
        portals.box("Plant",x+.14,x+2.49,-33.4,-32.83,.59,.95)
    portals.finish()
    joinery = Part(2,"Near Divided lights and brushed brass pulls")
    for i in range(14):
        x = -8.6+i*1.425
        joinery.box("Steel",x,x+.06,-31.39,-31.24,.145,4.31)
    for x in (-1.06,.43,1.92):
        joinery.box("Frame",x,x+.064,-31.95,-31.79,.145,3.51)
    for x in (.24,.64):
        cylinder(joinery,"Brass",x,-32,.027,.95,1.84,8)
        for z in (1.,1.76):
            joinery.box("Brass",x-.02,x+.02,-32,-31.8,z,z+.036)
    for y,z in ((-31.41,3.06),(-31.98,2.77)):
        extent = (-8.59,10.15) if y>-31.5 else (-2,2.93)
        joinery.box("Nickel",*extent,y,y+.04,z,z+.06)
    for x in (-7.13,5.26):
        for i in range(5):
            cylinder(joinery,"Leaf",x+.39+i*.46,-33.1,.24,.9,1.12+.045*(i%3),8)
    joinery.finish()

def terrace():
    deck = Part(3,"East blue terrace and perimeter")
    deck.prism("Mist",[(-.4,-32.53),(11.61,-32.53),(11.61,-13.34),(8.67,-13.34),
                       (-.4,-26.81)],DECK-.03,DECK+.13,"Pool")
    for _,(p,q) in edges(BASE):
        wall(deck,"Balustrade",p,q,DECK,DECK+1.05)
        wall(deck,"Frame",p,q,DECK+1.05,DECK+1.15)
    deck.finish()
    edge = Part(3,"Near Pool surround and deck handrails")
    for x,y in [(3,-31.6),(5,-31.6),(7,-31.6),(9,-31.6)]:
        edge.box("Pale aqua",x-.26,x+.26,y-.06,y+.05,DECK+.12,DECK+.135)
    for _,(p,q) in edges(BASE):
        n = round(dist(p,q)/1.72)
        for j in range(n):
            strip(edge,"Nickel",mix(p,q,j/n),mix(p,q,(j+.042)/n),.025,DECK,1.11)
    edge.finish()



def tower():
    # The slab edges follow the mapped tapered footprint. Pull the curtain
    # wall inward, leaving the slab above and its shaded underside visible.
    inner = [(x*.835,y*.937) for x,y in EDGE]
    main = Part(4,"Glazed hull above the parking deck")
    main.prism("Marine",inner,DECK-.24,ROOF-.09,"Slate")
    main.finish()
    sail = Part(6,"White keel and inland cores")
    # These projected piers are estimates within the building plot.
    for n,u,v,width,paint in [(2,.46,.94,.85,"Mist"),(3,.03,.11,.62,"White"),
                              (5,.06,.96,.39,"White"),(11,.13,.83,1.03,"Mist"),
                              (12,.02,.99,.95,"White"),(13,.22,.77,.68,"White")]:
        a,b = EDGE[n],EDGE[(n+1)%len(EDGE)]
        p,q = mix(a,b,u),mix(a,b,v)
        r,s = outward(p,q,.29)
        t,l = outward(p,q,-width-1.45)
        sail.prism(paint,[r,s,l,t],DECK-.05,ROOF+.47)
    sail.finish()
    fins = Part(6,"Mid Vertical bays")
    reveal = Part(6,"Near Vertical screen channels")
    for i,(p,q) in edges(inner):
        n = max(1,round(dist(p,q)/2.84))
        for j in range(n):
            u,v = j/n,(j+.048)/n
            strip(fins,"Nickel",mix(p,q,u),mix(p,q,v),.05,DECK,ROOF-DECK-.2)
            strip(reveal,"Frame",mix(p,q,(j+.48)/n),mix(p,q,(j+.499)/n),
                  .04,DECK,ROOF-DECK-.2)
    fins.finish()
    reveal.finish()
    for group in range(5):
        mark = f"{8+group*10:02} to {17+group*10:02}"
        bands = Part(5,"Fifty courses | "+mark)
        returns = Part(5,"Mid Balcony soffits | "+mark)
        rails = Part(5,"Mid Blue rail fronts | "+mark)
        trim = Part(5,"Near Aluminium handrails | "+mark)
        lights = Part(4,"Near Glazing variation | "+mark)
        for floor in range(10*group,10*group+10):
            z = DECK+PITCH*floor
            for i,(p,q) in edges(EDGE):
                a,b = inner[i],inner[(i+1)%len(inner)]
                # The slab is continuous across transitions at the folded bow.
                wall(bands,"White" if i<11 else "Mist",p,q,z+.012,z+.34)
                returns.face("Soffit",(*q,z+.012),(*p,z+.012),(*a,z+.012),(*b,z+.012))
                returns.face("Plaster",(*p,z+.34),(*q,z+.34),(*b,z+.34),(*a,z+.34))
                rp,rq = mix(p,a,.085),mix(q,b,.085)
                wall(rails,"Balustrade" if i in (1,3,4,6,7,8,9,10) else "Sea",
                     rp,rq,z+.34,z+1.2)
                wall(trim,"Frame",rp,rq,z+1.2,z+1.265)
                count = max(1,round(dist(a,b)/2.84))
                for j in range(count):
                    # Consecutive tints share one recessed pane. The slab
                    # fronts already separate the individual storeys.
                    run = 4 if j%3==0 else 9
                    color = ("Teal","Sea","Marine","Teal","Shade","Teal","Recess")[
                        (3*i+2*j+floor//run)%7]
                    if color!="Marine" and (floor%10==0 or floor%run==0):
                        end = min(10*(group+1),(floor//run+1)*run)
                        strip(lights,color,mix(a,b,(j+.04)/count),mix(a,b,(j+.993)/count),
                              .019,z+.35,PITCH*(end-floor)-.361)
                    if j%2==1:
                        strip(trim,"Steel",mix(rp,rq,j/count),mix(rp,rq,(j+.027)/count),
                              .036,z+.34,.86)
        for part in (bands,returns,rails,trim,lights):
            part.finish()

def crown():
    lid = Part(7,"Curved deck and mechanical room")
    lid.prism("Coping",EDGE,ROOF-.19,ROOF+.13,"Soffit")
    lid.box("Mist",-3.43,6.32,4.1,17.99,ROOF+.09,ROOF+3.1,"Slate")
    lid.box("Plaster",-3,2.72,5.2,13,ROOF+3,ROOF+4.48,"Coping")
    lid.finish()
    crown = Part(7,"Glass prow rising to 196 m")
    panes = Part(7,"Mid Raked ridge and vertical fins")
    spandrel = Part(7,"Near Crown glazing seams")
    # A diagonal cut across the footprint leaves an exposed inland roof.
    blade = [(x*.914,y*.97) for x,y in EDGE[3:10]]
    start = min(y for _,y in blade)
    def crest(p):
        return 196.-.216*(p[1]-start)
    crown.face("Steel",*((x,y,crest((x,y))) for x,y in blade))
    for i,(p,q) in edges(blade):
        a,b = crest(p),crest(q)
        crown.face(("Teal","Marine","Shade","Marine","Sea","Teal","Recess")[i],
                   (*p,ROOF+.11),(*q,ROOF+.11),(*q,b),(*p,a))
        r,s = outward(p,q,.041)
        panes.face("Frame",(*r,a-.16),(*s,b-.16),(*s,b),(*r,a))
        n = max(1,round(dist(p,q)/1.65))
        for j in range(n):
            u,v = mix(p,q,j/n),mix(p,q,(j+.05)/n)
            t,l = outward(u,v,.022)
            panes.face("Steel",(*t,ROOF+.14),(*l,ROOF+.14),(*l,crest(v)-.17),
                       (*t,crest(u)-.17))
        for j in range(1,6):
            left = ROOF+.15+(a-ROOF-.15)*j/6
            right = ROOF+.15+(b-ROOF-.15)*j/6
            spandrel.face("Nickel",(*r,left),(*s,right),(*s,right+.061),(*r,left+.061))
    crown.finish()
    panes.finish()
    spandrel.finish()

def model():
    podium()
    entry()
    terrace()
    tower()
    crown()

if __name__ == "__main__":
    build("yacht",PALETTE,COLLECTIONS,model)
