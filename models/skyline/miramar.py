"""P.H. Miramar Plaza, Bella Vista. Run with bpy 5.3.1 and -B.
Plans © OpenStreetMap contributors, ODbL 1.0. See miramar.sources.json.
"""
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, sin, dist, radians
from pathlib import Path

# Reuse the project's Blender mesh, privacy and export helpers in isolation.
spec = spec_from_file_location("miramar_tools", Path(__file__).with_name("point.py"))
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
Part, wall, edges, mix, outward = kit.Part, kit.wall, kit.edges, kit.mix, kit.outward
kit.BLEND = Path(__file__).resolve().with_suffix(".blend")
kit.GLB = kit.BLEND.with_suffix(".glb")
kit.TITLE = "P.H. Miramar Plaza"
kit.CREDIT = ("Plan © OpenStreetMap contributors, ODbL 1.0. "
              "Visual observation: Torres Miramar.jpg by 123Hollic, CC BY-SA 4.0. "
              "See miramar.sources.json")
kit.LAT, kit.LON = 8.97496023131536, -79.52670440071265
kit.ANGLE = radians(28.77153399564093)
C, S = cos(kit.ANGLE), sin(kit.ANGLE)
# Estimated heights include the shared nine storeys and rooftop services.
DECK, ROOF, HEIGHT = 28.8, 172.8, 176.
kit.HEIGHT, kit.ROOF, kit.DECK = HEIGHT, ROOF, DECK
PITCH = (ROOF-DECK)/46
kit.PALETTE = {
    "Porcelain": ("Paint","f9f6ec"), "Salt": ("Paint","dce6e7"),
    "Sand": ("Concrete","d8cfc0"), "Limestone": ("Concrete","eee7d9"),
    "Terrace": ("Concrete","a3afb4"), "Soffit": ("Concrete","7e939e"),
    "Haze": ("Glass","557e98"), "Gulf": ("Glass","42647e"),
    "Spandrel": ("Glass","273f59"), "Sea rail": ("Glass","87b5c6"),
    "Vestibule": ("Glass","234358"), "Slot": ("Metal","304250"),
    "Pewter": ("Metal","849ba9"), "Silver": ("Metal","c2d1d5"),
    "Bronze": ("Metal","b89568"),
}

# Projected east/north metres about w1568902542 v1's area centroid.
# Keep the two independent PBF rings, including the tiny differences in returns.
def local(ring):
    return [(C*x+S*y, -S*x+C*y) for x,y in ring]


BASE = local([  # w1568902543 v1, identical to the parent
    (-49.7160023,-9.2054667), (-34.7384969,-36.0040890),
    (51.9814793,11.8197834), (39.3022842,34.5151086),
    (14.3067851,20.7342240), (12.0084748,24.8485812)])
WEST = local([  # w1258625492 v3
    (-43.6238305,-14.7908172), (-6.0591033,5.8362693), (1.4186527,-7.5906921),
    (-3.1339811,-10.0902747), (-.8356708,-14.2267521), (-3.2109580,-15.5318439),
    (-2.0453078,-17.6332629), (-25.6882128,-30.6178203), (-26.8538630,-28.5164013),
    (-29.2841337,-29.8546734), (-31.5824440,-25.7181960), (-36.1460745,-28.2177786)])
EAST = local([  # w1568902544 v1
    (1.1987187,10.0280472), (38.7634459,30.6551337), (46.2302052,17.2281723),
    (41.6775714,14.7285897), (43.9758817,10.5921123), (41.6005945,9.2870205),
    (42.7662447,7.1856015), (19.1233397,-5.7989559), (17.9576895,-3.6975369),
    (15.5274188,-5.0358090), (13.2291085,-.8993316), (8.6654780,-3.3989142)])


def linked(part, anchors):
    """Finish a local detail once. All occurrences share one editable mesh."""
    part.finish()
    first = kit.bpy.data.objects[part.name]
    for label,(x,y) in anchors:
        obj = first if label == anchors[0][0] else first.copy()
        if obj != first:
            part.collection.objects.link(obj)
        obj.name = part.name+" · "+label
        obj.location = (C*x-S*y,S*x+C*y,0)


def inset(ring, depth):
    # Intersect adjacent parallel offsets, preserving the re-entrant plan.
    result = []
    for i,b in enumerate(ring):
        a,c = ring[i-1],ring[(i+1)%len(ring)]
        p = outward(a,b,-depth)[1]
        q = outward(b,c,-depth)[0]
        u,v = b[0]-a[0], b[1]-a[1]
        s,t = c[0]-b[0], c[1]-b[1]
        f = ((q[0]-p[0])*t-(q[1]-p[1])*s)/(u*t-v*s)
        result.append((p[0]+u*f,p[1]+v*f))
    return result


def soft(ring):
    result = []
    for i,b in enumerate(ring):
        if i == 4:
            result.append(b)
            continue
        a,c = ring[i-1],ring[(i+1)%len(ring)]
        r = 1.25 if i == 5 else 2.2
        p,q = mix(b,a,r/dist(a,b)),mix(b,c,r/dist(c,b))
        for f in (0,.33,.67,1):
            result.append(mix(mix(p,b,f),mix(b,q,f),f))
    return result


def pier(part, material, a,b, fraction,width,depth,low,high):
    d = width*.5/dist(a,b)
    p,q = mix(a,b,fraction-d),mix(a,b,fraction+d)
    u,v = outward(p,q,depth)
    # The host wall and slab close the back and foot of each applied blade.
    for s,t in ((p,u),(u,v),(v,q)):
        wall(part,material,s,t,low,high)
    part.face(material,*((*r,high) for r in (p,u,v,q)))


def podium():
    base = Part(1,"Far · w1568902543 · shared nine-storey base")
    base.prism("Sand",BASE,0,.22)
    base.prism("Vestibule",soft(inset(BASE,1.35)),.22,4.46)
    base.prism("Slot",soft(inset(BASE,1.05)),4.46,DECK-.55)
    base.prism("Limestone",BASE,DECK-.55,DECK,"Terrace")
    base.finish()
    trim = Part(2,"Mid · eight slotted ribbons with curved returns")
    ribs = Part(2,"Near · garage reveal piers and shadow lines")
    skirt = soft(BASE)
    for j in range(8):
        h = 4.46+j*3
        trim.prism("Limestone",skirt,h-.24,h+.96,"Salt")
        ribs.prism("Silver",soft(inset(BASE,.18)),h+.98,h+1.10)
    for _,(a,b) in edges(inset(BASE,1.05)):
        n = round(dist(a,b)/6.2)
        for j in range(n):
            pier(ribs,"Soffit",a,b,(j+.5)/n,.44,.46,4.6,28.1)
    trim.finish()
    ribs.finish()


def street():
    frame = Part(3,"Mid · perimeter arcade")
    glass = Part(3,"Near · storefront jambs and transoms")
    doors = Part(3,"Near · paired street vestibules and pulls")
    entries = {3:(36.8,9.96),5:(-23.9,14.56)}
    for i,(a,b) in edges(inset(BASE,1.35)):
        length = dist(a,b)
        if length < 6:
            continue
        n = round((length-4)/5.8)
        for j in range(1,3*n):
            f = (2+j*(length-4)/(3*n))/length
            if i in entries and abs(mix(a,b,f)[0]-entries[i][0]) < 1.9:
                continue
            if j%3 == 0:
                pier(frame,"Sand",a,b,f,.54,1.21,.22,4.22)
            else:
                pier(glass,"Silver",a,b,f,.085,.085,.22,4.22)
        for h in (.48,3.16):
            wall(glass,"Pewter",*outward(mix(a,b,.03),mix(a,b,.97),.06),h,h+.11)
    # Avenida Balboa side, one arrival in each of the two staggered runs.
    for x,y in entries.values():
        frame.box("Limestone",x-4.9,x+4.9,y-.2,y+2.72,3.48,3.81,"Terrace")
        doors.box("Bronze",x-4.78,x+4.78,y+2.72,y+2.81,3.5,3.61)
        for s in (-1,1):
            u = x+s*4.25
            doors.box("Bronze",u-.1,u+.1,y+1.02,y+1.23,.22,3.48)
            u = x+s*.74
            doors.box("Haze",u-.7,u+.7,y+.12,y+.21,.22,2.92)
            u = x+s*.16
            doors.box("Bronze",u-.035,u+.035,y+.21,y+.3,1.02,1.94)
        for u in (x-1.5,x,x+1.5):
            doors.box("Silver",u-.05,u+.05,y-.04,y+.24,.22,2.92)
        doors.box("Silver",x-1.55,x+1.55,y,y+.24,2.92,3.05)
    for part in (frame,glass,doors):
        part.finish()


def tower(name, ring, collection):
    shell = Part(collection,"Far · "+name+" · stepped glazing")
    plan = ring[::-1]
    shell.prism("Haze",plan,DECK,ROOF-.39)
    shell.prism("Salt",inset(plan,-.12),ROOF-.39,ROOF,"Terrace")
    shell.finish()
    bands = Part(collection,"Mid · "+name+" · 46 spandrels")
    fins = Part(collection,"Far · "+name+" · vertical blades")
    seams = Part(collection,"Near · "+name+" · window divisions")
    for i,(a,b) in edges(plan):
        length = dist(a,b)
        for j in range(46):
            h = DECK+j*PITCH
            wall(bands,"Spandrel",*outward(a,b,.046),h+.05,h+.68)
            if length > 12:
                wall(seams,"Sea rail",*outward(a,b,.051),h+.68,h+.79)
        if length < 4:
            continue
        n = max(2,round(length/1.78))
        for j in range(1,n):
            wall(seams,"Gulf",*outward(mix(a,b,(j-.035)/n),mix(a,b,(j+.035)/n),.065),
                 DECK,ROOF-.4)
        if length > 12:
            for f in ([.025,.255,.46,.54,.745,.975] if length>20 else [.065,.935]):
                pier(fins,"Porcelain",a,b,f,.48,.34,DECK,ROOF+.32)
            for f in (.32,.68):
                pier(seams,"Silver",a,b,f,.14,.18,DECK,ROOF-.41)
    for part in (bands,fins,seams):
        part.finish()


def balconies():
    # The four recessed shoulders have room for shallow projecting arcs.
    anchors = [(name+" "+side,mix(ring[i],ring[i+1],.5))
               for name,ring in (("West",WEST),("East",EAST))
               for side,i in (("left",10),("right",2))]
    lip = Part(6,"Mid · curved balcony lips")
    rail = Part(6,"Near · swept decks and smoky balustrades")
    arc = [(-2.38,.04),(-2.24,-1.04),(-1.43,-1.64),(0,-1.85),
           (1.43,-1.64),(2.24,-1.04),(2.38,.04)]
    for j in range(46):
        h = DECK+j*PITCH
        rail.face("Sand",*((x,y,h+.32) for x,y in arc))
        rail.face("Porcelain",*((x,y,h+.035) for x,y in reversed(arc)))
        for p,q in zip(arc,arc[1:]):
            wall(lip,"Porcelain",p,q,h+.035,h+.32)
            wall(rail,"Sea rail",p,q,h+.32,h+1.23)
    linked(lip,anchors)
    linked(rail,anchors)


def roof():
    anchors = [(name,mix(ring[0],ring[1],.5)) for name,ring in (("West",WEST),("East",EAST))]
    plant = Part(7,"Far · rooftop lift enclosures")
    trim = Part(7,"Mid · ventilated roof screens")
    rim = Part(7,"Near · parapets and equipment")
    plant.box("Pewter",-7,7,-11,-3,ROOF,175.65)
    plant.box("Porcelain",-7.35,7.35,-11.35,-2.65,175.65,HEIGHT,"Salt")
    for j in range(6):
        h = 173.11+j*.41
        for y in (-11.06,-2.94):
            trim.box("Slot",-6.72,6.72,y-.052,y+.052,h,h+.19)
    for s in (-1,1):
        x = s*11.2
        trim.box("Soffit",x-2.7,x+2.7,-9.6,-4.4,ROOF,174.32,"Silver")
        for j in range(5):
            v = x-2+j
            rim.box("Pewter",v-.21,v+.21,-9,-5,174.32,174.54)
    linked(plant,anchors)
    linked(trim,anchors)
    for ring in (WEST,EAST):
        # Clockwise plans have positive offsets toward their exterior.
        outer,inner = inset(ring,-.15),inset(ring,-.36)
        for i in range(len(ring)):
            a,b,c,d = outer[i],outer[i-1],inner[i-1],inner[i]
            wall(rim,"Salt",a,b,ROOF,ROOF+.63)
            wall(rim,"Soffit",c,d,ROOF,ROOF+.63)
            rim.face("Porcelain",*((x,y,ROOF+.63) for x,y in (a,b,c,d)))
    rim.finish()


if __name__ == "__main__":
    assert kit.bpy.app.background and kit.bpy.app.version[:3] == (5,3,1)
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = "w1568902542 v1 | 55 levels including nine shared | heights and design estimated"
    for i,label in enumerate(("Shared podium","Garage","Street","West w1258625492",
                              "East w1568902544","Linked galleries","Roof"),1):
        kit.COLS[i].name = f"{i:02} {label}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,88),235
    podium()
    street()
    tower("West",WEST,4)
    tower("East",EAST,5)
    balconies()
    roof()
    kit.save_reopen()
    triangles = list(kit.geometry())
    kit.levels(triangles)
    kit.export(triangles)
