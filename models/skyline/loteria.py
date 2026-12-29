"""Edificio de la Lotería Nacional de Beneficencia · Calidonia.
Run .venv-blender/bin/python -B models/skyline/loteria.py
Plans © OpenStreetMap contributors, ODbL 1.0. See loteria.sources.json.
"""
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, sin, pi, dist
from pathlib import Path

# Shared mesh, material, native save and checked four-finish export utilities.
spec = spec_from_file_location("loteria_tools", Path(__file__).with_name("point.py"))
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
Part, edges, wall, mix = kit.Part, kit.edges, kit.wall, kit.mix
kit.BLEND = Path(__file__).resolve().with_suffix(".blend")
kit.GLB = kit.BLEND.with_suffix(".glb")
kit.TITLE = "Edificio de la Lotería Nacional de Beneficencia"
kit.CREDIT = ("Plans © OpenStreetMap contributors, ODbL 1.0. "
              "Observations © Ayaita and ADelBarrioB, CC BY-SA 3.0. See loteria.sources.json")
X, Z = -1895.7198913673194, 178.9886148422141
kit.LAT, kit.LON = 8.97-Z/110601, -79.52+X/109967
kit.ANGLE = 0
kit.DECK, kit.ROOF, kit.HEIGHT = 8.2, 90., 94.6
kit.PALETTE = {
    "Enamel": ("Paint","11509b"), "Marine": ("Paint","103668"),
    "Ultramarine": ("Paint","1466bb"), "Flute": ("Paint","237dcb"),
    "Porcelain": ("Paint","fffdf2"), "Mist": ("Paint","dae9f1"),
    "Canopy": ("Paint","36a9bb"), "Saffron": ("Paint","f5b74c"),
    "Clay": ("Paint","9d3300"), "Oxide": ("Paint","bd582f"),
    "Stone": ("Concrete","ddd6c5"), "Coping": ("Concrete","b7c7ce"),
    "Underside": ("Concrete","839baa"), "Paving": ("Concrete","aea99e"),
    "Recess": ("Concrete","33485b"), "Membrane": ("Concrete","a4b0b4"),
    "Ribbon": ("Glass","183249"), "Atlantic": ("Glass","284d69"),
    "Sky": ("Glass","416686"), "Teal": ("Glass","367688"),
    "Lobby": ("Glass","183f50"), "Transom": ("Glass","6c98a7"),
    "Rail": ("Metal","f4f6f2"), "Brass": ("Metal","dfb369"),
    "Aluminium": ("Metal","a4b8c4"), "Vent": ("Metal","445d71"),
}

# Pinned OSM in project metres. Flip south to north for CCW Blender plans.
def plan(points):
    return [(x-X,Z-z) for x,z in points]


T = plan([(-1890.454,213.891),(-1874.750,222.717),(-1866.404,220.494),
          (-1857.442,205.176),(-1859.685,196.737),(-1875.234,187.789),
          (-1883.592,190.013),(-1892.675,205.430)])  # w894389291 v3
P = (plan([(-1923.939,130.896),(-1951.727,178.831)]) +
     [T[i] for i in (0,7,6,5,4,3,2)] +
     plan([(-1858.706,218.172),(-1849.172,201.769),(-1850.855,194.602),
           (-1841.320,178.156)]))  # w1568313840 v1
PUBLIC = (0,1,8,9,10,11,12)
# Estimated service panels on the southwest and northeast clipped faces.
SERVICE = (7,3)
SHADED = tuple(i for i in range(8) if i not in SERVICE)


def direction(a,b):
    length = dist(a,b)
    return (b[0]-a[0])/length, (b[1]-a[1])/length


def inset(ring,d):
    result = []
    for i,(p,q) in edges(ring):
        a,b = direction(ring[i-1],p)
        c,e = direction(p,q)
        k = d/(1+a*c+b*e)
        result.append((p[0]-k*(b+e),p[1]+k*(a+c)))
    return result


def ribbon(part,colour,r1,h1,r2,h2,indices=None):
    """Connect two CCW contours. Outside goes up, top goes in."""
    for i,(a,b) in edges(r1):
        if indices is None or i in indices:
            part.face(colour,(*a,h1),(*b,h1),(*r2[(i+1)%len(r2)],h2),(*r2[i],h2))


class Bay:
    """Coordinates along an edge, then toward the interior."""
    def __init__(self,a,b):
        self.a, self.length = a, dist(a,b)
        self.u,self.v = direction(a,b)

    def p(self,x,y):
        return self.a[0]+self.u*x-self.v*y, self.a[1]+self.v*x+self.u*y

    def rect(self,x,end,y,back):
        return [self.p(x,y),self.p(end,y),self.p(end,back),self.p(x,back)]

    def block(self,part,col,x,end,y,back,z,top,cap=None):
        part.prism(col,self.rect(x,end,y,back),z,top,cap)

    def panel(self,part,col,x,end,y,z,top):
        wall(part,col,self.p(x,y),self.p(end,y),z,top)

    def fin(self,part,col,x,w,y,back,z,top,edge):
        # Three visible sides. Ends meet the slabs or coping.
        a,b,c,d = self.rect(x-w/2,x+w/2,y,back)
        wall(part,edge,a,b,z,top)
        wall(part,col,b,c,z,top)
        wall(part,col,d,a,z,top)


def shaft():
    glass = Part(4,"Octagon · recessed ribbon glazing")
    corners = Part(4,"Chamfers · blue returns")
    panels = Part(4,"Mid Corrugated enamel panels")
    bands = Part(4,"Mid Spandrels · 23 upper storeys")
    grid = Part(4,"Near Deep blue glazing bars")
    blades = Part(5,"Mid Recessed blue ribs")
    inner, outer = inset(T,1.22), inset(T,.46)
    low, high = 8.2, 86.4
    for i,(a,b) in edges(inner):
        side = Bay(a,b)
        w = side.length
        if i%2:
            c,d = outer[i],outer[(i+1)%8]
            for p,q in ((a,c),(c,d),(d,b)):
                wall(corners,"Marine" if i in SERVICE else "Enamel",p,q,low,high)
            front = Bay(c,d)
            if i in SERVICE:
                for x in (.32,front.length-.32):
                    front.fin(panels,"Marine",x,.18,-.09,.01,low,high,"Enamel")
                continue
            for k in range(10):
                x = (k+.5)*front.length/10
                front.fin(panels,"Marine",x,.43,-.13,.01,low,high,
                          "Ultramarine" if k in (0,9) else "Enamel")
            continue
        wall(glass,"Ribbon",a,b,low,high)
        for k in range(23):
            z = low+k*(high-low)/23
            side.panel(bands,"Marine",0,w,-.035,z,z+.66)
            side.panel(bands,("Atlantic","Sky","Atlantic","Ribbon")[k%4],
                       0,w,-.018,z+.68,z+2.92)
            side.panel(grid,"Enamel",0,w,-.055,z+.63,z+.74)
        for j in range(1,18):
            x = j*w/18
            if j%3:
                side.fin(grid,"Marine",x,.155,-.32,0,low,high,"Enamel")
            else:
                side.fin(blades,"Marine",x,.19,-.49,0,low,high,"Enamel")
                side.fin(grid,"Marine",x-.18,.16,-.4,0,low,high,"Ultramarine")
        for x in (.18,w-.18):
            side.fin(blades,"Marine",x,.21,-.46,0,low,high,"Enamel")
    for part in (glass,corners,panels,bands,grid,blades):
        part.finish()

    # Two runs per blade. Skew the end cuts slightly away from the panel
    # returns so the caps never share a plane with the blue walls.
    root, lip = inset(T,1.25), inset(T,.075)
    starts = tuple((i+1)%8 for i in SERVICE)
    for i in starts+SERVICE:
        u,v = direction(T[i],T[i+1 if i in starts else i-1])
        for ring,depth in ((root,1.25),(lip,.075)):
            x,y = ring[i]
            ring[i] = (x+.16*depth*u,y+.16*depth*v)
    for k in range(34):
        h = low+(k+.5)*(high-low)/34
        part = Part(5,("Mid " if k%4 else "")+f"Brise-soleil {k+1:02}")
        ribbon(part,"Porcelain",T,h,T,h+.212,SHADED)
        if k%4==0:
            part.finish()
            part = Part(5,f"Mid Blade surfaces {k+1:02}")
        ribbon(part,"Mist",T,h+.212,root,h+.212,SHADED)
        ribbon(part,"Underside",root,h-.076,lip,h-.076,SHADED)
        ribbon(part,"Mist",lip,h-.076,T,h,SHADED)
        for i in starts+SERVICE:
            cap = [(*T[i],h),(*T[i],h+.212),(*root[i],h+.212),
                   (*root[i],h-.076),(*lip[i],h-.076)]
            part.face("Mist",*(cap if i in starts else cap[::-1]))
        part.finish()


def crown():
    cap = Part(6,"Marine crown · sloping shoulders and flat roof")
    seam = Part(6,"Mid Cap seams and trim")
    rim = inset(T,.15)
    top = inset(T,1.04)
    # Broaden the cut across the four chamfers as the cap rises.
    top = [mix(p,top[i+(1 if i%2==0 else -1)],.082) for i,p in enumerate(top)]
    ribbon(cap,"Underside",inset(T,1.3),86.4,rim,86.4)
    ribbon(cap,"Marine",rim,86.4,rim,86.87)
    ribbon(cap,"Enamel",rim,86.87,rim,88.48)
    ribbon(cap,"Ultramarine",rim,88.48,top,89.74)
    ribbon(cap,"Marine",top,89.74,top,90)
    inside = inset(top,.41)
    ribbon(cap,"Marine",top,90,inside,90)
    field = inset(inside,.18)
    ribbon(cap,"Oxide",inside,90,field,90)
    # Flush standing joints across the rectangular middle of the roof.
    for j in range(10):
        lo,hi = j/10,(j+1)/10
        for l,r,c in ((lo,hi-.004,"Clay"),(hi-.004,hi,"Oxide")):
            quad = [mix(field[0],field[1],l),mix(field[0],field[1],r),
                    mix(field[5],field[4],r),mix(field[5],field[4],l)]
            cap.face(c,*((*p,90) for p in quad))
    for ids in ((1,2,3,4),(5,6,7,0)):
        cap.face("Clay",*((*field[i],90) for i in ids))
    for i,(a,b) in edges(rim):
        side = Bay(a,b)
        side.panel(seam,"Flute",0,side.length,-.02,86.85,87)
        n = 12 if i%2==0 else 6
        for j in range(1,n):
            x = side.length*j/n
            side.panel(seam,"Marine",x-.034,x+.034,-.014,87,88.48)
    cap.finish()
    seam.finish()
    roof = Part(6,"Near Inset deck · mast shoes")
    axis = Bay(T[0],T[1])
    masts = Part(6,"Pair of tapered aerials · estimated tips")
    for x,y,h in ((3,11,94.6),(14,19,93.45)):
        a,b = axis.p(x,y)
        axis.block(roof,"Marine",x-.62,x+.62,y-.62,y+.62,90,90.35,"Coping")
        def pole(r):
            return [(a+r*cos(k*pi/3),b+r*sin(k*pi/3)) for k in range(6)]
        ribbon(masts,"Aluminium",pole(.2),90,pole(.094),h-.8)
        masts.prism("Marine",pole(.095),h-.8,h)
        for z in (91.2,h-1.25):
            axis.block(roof,"Rail",x-.48,x+.48,y-.045,y+.045,z,z+.08)
    roof.finish()
    masts.finish()


def base(ring,exposed,label):
    shell = Part(1,label+" · two levels")
    slab = Part(1,"Mid "+label+" · balcony nosing and soffits")
    rail = Part(3,"Near "+label+" · continuous white balustrade")
    # Recess street elevations only. Carry the cutout along shared edges.
    def setback(d):
        points, regular = [], inset(ring,d)
        for i,(a,b) in edges(ring):
            u,v = direction(ring[i-1],a)
            s,t = direction(a,b)
            left = d if (i-1)%len(ring) in exposed else 0
            right = d if i in exposed else 0
            if left==right:
                points.append(regular[i] if left else a)
            else:
                det = u*t-v*s
                points.append((a[0]+(s*left-u*right)/det,a[1]+(t*left-v*right)/det))
        return points
    # The boundary at the foot of the tower is shared, not a second wall.
    inner = setback(1.65)
    shelf = setback(.16)
    shell.face("Recess",*((x,y,0) for x,y in reversed(ring)))
    for col,a,z,b,h in [
        ("Stone",ring,0,ring,.16), ("Paving",ring,.16,inner,.16),
        ("Lobby",inner,.16,inner,3.75), ("Underside",inner,3.75,shelf,3.75),
        ("Enamel",shelf,3.75,shelf,4.4), ("Stone",shelf,4.4,inner,4.4),
        ("Atlantic",inner,4.4,inner,7.49), ("Underside",inner,7.49,ring,7.49),
        ("Ultramarine",ring,7.49,ring,7.96), ("Porcelain",ring,7.96,ring,8.09),
        ("Marine",ring,8.09,ring,8.2)]:
        ribbon(shell,col,a,z,b,h,exposed)
    if ring is P:
        shell.face("Membrane",*((x,y,8.2) for x,y in ring))
    else:
        ribbon(shell,"Marine",ring,8.2,inset(ring,1.24),8.2)
    ribbon(slab,"Porcelain",setback(.13),4.25,setback(.13),4.38,exposed)
    for z in (4.67,4.98,5.29,5.52):
        front,back = setback(.25),setback(.35)
        h = z+(.094 if z==5.52 else .062)
        part = slab if z==5.52 else rail
        ribbon(part,"Rail",front,z,front,h,exposed)
        ribbon(part,"Mist",front,h,back,h,exposed)
        ribbon(part,"Coping",back,h,back,z,exposed)
        ribbon(part,"Mist",back,z,front,z,exposed)
    for i in exposed:
        edge = Bay(front[i],front[(i+1)%len(front)])
        n = max(1,round(edge.length/1.55))
        for k in range(n):
            edge.fin(rail,"Mist",(k+.5)*edge.length/n,.075,.017,.09,4.4,5.52,"Rail")
    rail.finish()
    shell.finish()
    slab.finish()
    return setback


def join_base(podium,tower):
    # Small returns close the two places where unequal plan angles meet.
    joint = Part(1,"Base · shared reveals")
    for i,j in ((2,0),(8,2)):
        for d,z,h in ((1.65,.16,3.75),(.16,3.75,4.4),(1.65,4.4,7.49)):
            a,b = podium(d)[i],tower(d)[j]
            if i==8:
                a,b = b,a
            wall(joint,"Marine",a,b,z,h)
    joint.finish()


def awning(part,side,x,end,colour):
    # Slanted fabric, solid end cheeks, shallow hanging valance.
    a,b,c,d = side.rect(x,end,.075,1.62)
    part.face(colour,(*a,2.83),(*b,2.83),(*c,3.48),(*d,3.48))
    wall(part,colour,a,b,2.62,2.83)
    part.face("Underside",*((x,y,2.83) for x,y in (d,c,b,a)))
    part.face("Mist",(*b,2.83),(*c,2.83),(*c,3.48))
    part.face("Mist",(*d,2.83),(*a,2.83),(*d,3.48))
    side.panel(part,"Rail",x,end,.066,2.62,2.684)


def frontage(ring,i,label,door=False):
    side = Bay(ring[i],ring[(i+1)%len(ring)])
    piers = Part(2,"Mid "+label+" · arcade and lintels")
    shops = Part(2,"Near "+label+" · glass and transoms")
    shades = Part(2,"Mid "+label+" · awnings")
    # The acute join at the narrow end needs more room behind its return.
    start = 3.82 if ring is P and i==8 else 1.83
    end = side.length-(3.4 if ring is P and i==1 else 1.82)
    n = max(1,round((end-start)/4.65))
    dx = (end-start)/n
    main = int(n*.78) if door else -1
    side.panel(piers,"Marine",start,end,1.58,3.35,3.75)
    side.panel(piers,"Enamel",start,end,1.58,4.4,5.01)
    side.panel(piers,"Enamel",start,end,1.58,7.12,7.49)
    for k in range(n+1):
        x = start+k*dx
        side.block(piers,"Mist",x-.17,x+.17,.46,.94,.16,3.75)
        side.panel(shops,"Ultramarine",x-.09,x+.09,.45,.36,3.57)
        side.fin(shops,"Enamel",x,.21,.7,1.65,4.4,7.49,"Flute")
        side.panel(shops,"Rail",x-.064,x+.064,1.532,.16,3.4)
        if k==n:
            continue
        e = x+dx
        side.panel(shops,("Teal","Atlantic","Lobby")[k%3],x+.08,e-.08,1.625,.36,2.43)
        side.panel(shops,"Transom",x+.08,e-.08,1.63,2.52,3.24)
        side.panel(shops,"Coping",x,e,1.59,2.43,2.52)
        side.panel(shops,"Sky" if k%3 else "Atlantic",x+.11,e-.11,1.632,5.02,7.1)
        for f in (1/3,2/3):
            t = x+f*dx
            side.panel(shops,"Aluminium",t-.04,t+.04,1.57,.36,2.43)
            side.panel(shops,"Marine",t-.06,t+.06,1.57,5,7.12)
        if k==main:
            entrance(side,x,e,label)
        else:
            awning(shades,side,x+.2,e-.2,("Canopy","Enamel","Enamel","Canopy")[k%4])
    for obj in (piers,shops,shades):
        if obj.faces:
            obj.finish()


def entrance(side,a,b,label):
    hood = Part(2,"Mid "+label+" · entrance canopy")
    doors = Part(2,"Near "+label+" · paired doors and pulls")
    x = (a+b)/2
    side.block(hood,"Marine",a-.23,b+.23,.035,1.64,3.12,3.52,"Porcelain")
    side.panel(hood,"Saffron",a-.23,b+.23,.021,3.14,3.23)
    side.block(doors,"Stone",a+.2,b-.2,.06,1.55,.16,.215)
    side.block(doors,"Lobby",a+.28,b-.28,1.43,1.6,.215,3.12)
    for t in (a+.31,x-1.04,x,x+1.04,b-.31):
        side.block(doors,"Brass",t-.045,t+.045,1.34,1.436,.215,3.12)
    for z in (.24,2.49):
        side.block(doors,"Brass",a+.26,b-.26,1.32,1.43,z,z+.084)
    for s in (-1,1):
        t = x+s*.153
        side.block(doors,"Rail",t-.034,t+.034,1.21,1.29,.96,1.73)
        for z in (1.01,1.62):
            side.block(doors,"Brass",t-.028,t+.028,1.29,1.44,z,z+.046)
    for k in range(7):
        t = x+(k-3)*.43
        side.block(doors,"Saffron",t-.12,t+.12,.32,1.24,3.085,3.125)
    hood.finish()
    doors.finish()


def terrace():
    parapet = Part(3,"Mid Podium parapet · blue upstand and white coping")
    seams = Part(7,"Near Terrace · standing joints")
    plant = Part(7,"Mid Terrace · roof monitors")
    trim = Part(7,"Near Terrace · shaded vents and skylight bars")
    for a,z,b,h,c in [(0,8.2,0,8.86,"Enamel"),(0,8.86,.27,8.86,"Porcelain"),
                      (.27,8.86,.27,8.2,"Coping")]:
        ribbon(parapet,c,inset(P,a),z,inset(P,b),h,PUBLIC)
    # Work in the long rear edge frame. Stay clear of the tower notch.
    side = Bay(P[-1],P[0])
    for j in range(9):
        x = 44+5.6*j
        side.block(seams,"Coping",x,x+.075,1.35,53.6,8.2,8.25)
    for j in range(3):
        x = 53+j*12
        side.block(plant,"Underside",x,x+5,14,41,8.2,8.59,"Stone")
        side.block(plant,"Vent",x+.28,x+4.72,14.3,40.7,8.59,8.88,"Sky")
        for k in range(12):
            y = 14.31+k*2.385
            side.block(trim,"Rail",x+.24,x+4.76,y,y+.105,8.88,8.97)
    for j in range(3):
        x = 16+7*j
        side.block(plant,"Coping",x,x+5,6,11,8.2,9.16,"Mist")
        side.block(trim,"Vent",x+.41,x+4.59,6.45,10.55,9.16,9.24)
        for k in range(7):
            y = 6.65+k*.59
            side.block(trim,"Aluminium",x+.36,x+4.64,y,y+.135,9.24,9.38)
    for part in (parapet,seams,plant,trim):
        part.finish()


def main():
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = "w157402109 v8 | w894389291 v3 roof 90 m, 25 levels | w1568313840 v1 two levels"
    scene["Origin"] = "Parent area centroid | X east | Y north | Z up | aerials estimated"
    for i,name in enumerate(("Base volumes","Retail arcade","Gallery and parapet",
                             "Octagonal shaft","Sun control","Crown","Podium roof"),1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (6,-12,38),152
    podium = base(P,PUBLIC,"Podium w1568313840")
    tower = base(T,(0,1),"Tower w894389291")
    join_base(podium,tower)
    for i in PUBLIC:
        frontage(P,i,f"Gallery {i:02}",i in (1,12))
    frontage(T,0,"Tower lobby",True)
    frontage(T,1,"Corner")
    terrace()
    shaft()
    crown()
    kit.save_reopen()
    triangles = list(kit.geometry())
    kit.levels(triangles)
    kit.export(triangles)


if __name__=="__main__":
    main()
