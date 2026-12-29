"""Balboa frontage and Calle 39 Este stop. Rebuild as in balboa.md.

Mapped geometry © OpenStreetMap contributors, ODbL 1.0. Ground from
Copernicus WorldDEM-30. Fittings and all grades are illustrative.
"""
from math import ceil, cos, dist, pi, sin
import json
from pathlib import Path
import cinta as lib
from cinta import Part, Spine, bar, blend, disk, kit, left, shift, taper, unit

ROOT = Path(__file__).resolve().parent
PLAN = json.loads((ROOT/"acera.plan.json").read_text())
X,Z = PLAN["base"]
COLLECTIONS = ("Calle 41 to 40 Este","Calle 40 Este to 38",
               "Two carriageway crossings","Calle 39 Este stop",
               "Gate and fence","Lanterns","Street planting")
COLORS = {
    "Limestone": ("Concrete","ddd5c6"), "Cream": ("Concrete","e9e1cf"),
    "Pavers": ("Concrete","cfbda4"), "Slate": ("Concrete","8b8780"),
    "Clay": ("Concrete","bd7f64"), "Cap": ("Paint","f0eee1"),
    "Joint": ("Concrete","aea597"), "Kerb": ("Concrete","b5ac9f"),
    "Road": ("Concrete","848584"), "Dark": ("Metal","334950"),
    "Steel": ("Metal","657983"), "Frame": ("Metal","ccd6d3"),
    "Ochre": ("Paint","e5ae4f"), "Teal": ("Paint","1f7c82"),
    "Stripe": ("Paint","fff6ce"), "Milk": ("Glass","fcf4ca"),
    "Turf": ("Paint","718e5e"), "Deep leaf": ("Paint","31654c"),
    "Leaf": ("Paint","4f8858"), "Lime": ("Paint","76a65e"),
    "Bark": ("Concrete","815e45"), "Soil": ("Concrete","624c3d")}

def coords(key):
    return PLAN["features"][key]["p"]

def node(n):
    x,z = coords("n"+str(n))
    return x-X,Z-z

def way(n):
    return [(x-X,Z-z) for x,z in coords("w"+str(n))]

AVENUE = Spine(way(860209444))
PATH = Spine(way(300746751))
STOP = node(12753677143)
CROSS = AVENUE.project(node(3048489750))
assert dist(PATH.p[1],node(3048489750))<.0001
assert dist(PATH.p[2],node(3048489749))<.0001
assert dist(way(1573188747)[1],node(14329743944))<.0001

def along(d, offset):
    # Station increases toward Casco. Positive offsets point inland.
    return shift(AVENUE.at(d),left(AVENUE.tangent(d,1.5)),-offset)

def top(d, offset, rise=0.):
    p = along(d,offset)
    # Slope from the 0.47 m rendered street lift back toward the doors.
    ramp = max(0,min(1,(abs(d-CROSS)-1.6)/1.9))
    edge = .548+.065*ramp
    h = edge-.014*min(3.6,offset-5.1)-max(0,offset-8.7)*.128
    return *p,ground(p)+max(.063,h)+rise

def band(part,paint,a,b,u,v,rise=0):
    part.face(paint,top(a,u,rise),top(a,v,rise),top(b,v,rise),top(b,u,rise))

def side(part,paint,p,q,depth=.68):
    part.face(paint,(*p[:2],p[2]-depth),(*q[:2],q[2]-depth),q,p)

def pavement(collection,a,b):
    main = Part(collection,"Two-tone footway")
    tiles = Part(collection,"Mid Contrasting edge and joints")
    lines = Part(collection,"Near Paver seams and drain slots")
    n = ceil((b-a)/1.38)
    pieces = [a+i*(b-a)/n for i in range(n+1)]
    def width(z):
        # Maintain a setback from the last frontage and gate.
        return 13.26 if collection==1 else 12.44-.64*max(0,min(1,(z-232)/17))
    for j,(lo,hi) in enumerate(zip(pieces,pieces[1:])):
        local_end = (width(lo),width(hi))
        front = "Limestone" if j%5 else "Cream"
        for u,v,color in ((5.12,5.42,"Cream"),(5.42,6.15,"Pavers"),
                          (6.15,8.7,front),(8.7,9.43,"Pavers")):
            band(main,color,lo,hi,u,v)
        p,q = top(lo,local_end[0]),top(hi,local_end[1])
        main.face("Limestone",top(lo,9.43),p,q,top(hi,9.43))
        side(main,"Kerb",p,q)
        side(main,"Kerb",top(hi,5.12),top(lo,5.12))
        for x in (6.11,8.67):
            band(tiles,"Clay",lo,hi,x-.065,x+.065,.023)
        band(tiles,"Joint",lo,lo+.032,5.52,9.42,.014)
        for offset in (5.46,6.92,7.77,9.37):
            band(lines,"Joint",lo+.032,hi,offset,offset+.024,.016)
        if j%12==3:
            band(tiles,"Steel",lo+.14,lo+.96,5.51,5.93,.034)
            for i in range(8):
                u = lo+.17+.097*i
                band(lines,"Dark",u,u+.041,5.56,5.88,.052)
    for i,z in enumerate((a,b)):
        ends = [5.12,5.42,6.15,8.7,9.43,width(z)]
        if i:
            ends.reverse()
        for l,r in zip(ends,ends[1:]):
            side(main,"Kerb",top(z,l),top(z,r))
    main.finish()
    tiles.finish()
    lines.finish()



def crossings():
    path = Part(3,"Four-node connection w300746751")
    paint = Part(3,"Two crossings and landing panels")
    grip = Part(3,"Near Tactile rows")
    # Match the two different rendered road lifts. Taper back to the
    # park at the outer shoulder. The paint clears the highest lane mark.
    def tread(d,s,add=0):
        t = max(0,min(d,PATH.length))
        axis = PATH.tangent(t,1.9)
        p = shift(shift(PATH.at(t),axis,d-t),left(axis),s)
        h = .531+.062*min(1,max(0,(d-9.6)/1.46))
        h += .047*max(0,min(1,(2-d)/.8))
        h -= .211*min(1,max(0,(d-26.48)/(PATH.length-26.48)))
        return *p,ground(p)+h+add
    def slab(obj,material,a,b,w,add=0):
        lo,hi = tread(a,-w,add),tread(b,-w,add)
        up,back = tread(b,w,add),tread(a,w,add)
        obj.face(material,lo,hi,up,back)
        if not add:
            side(obj,"Slate",lo,hi,.68)
            side(obj,"Slate",up,back,.68)
    # Short returns overlap adjacent surfaces even after rounding the
    # distant geometry to centimetres. Keep all four OSM vertices.
    ds = [-.17,*PATH.between(0,PATH.length,.68),PATH.length+.19]
    for a,b in zip(ds,ds[1:]):
        slab(path,"Road" if 1<b<25.7 else "Cream",a,b,1.23)
    for n,d in enumerate((ds[0],ds[-1])):
        p,q = tread(d,1.23),tread(d,-1.23)
        side(path,"Kerb",q if n else p,p if n else q,.67)
    for center,n in ((PATH.d[1],5),(PATH.d[2],6)):
        for i in range(-n,n+1):
            d = center+i*.91
            slab(paint,"Stripe",d-.209,d+.209,1.13,.04)
    for d in (26.62,27.18):
        slab(paint,"Ochre",d-.24,d+.24,1.14,.035)
    for a in (CROSS-1.06,CROSS-.4,CROSS+.26,CROSS+.92):
        band(paint,"Ochre",a-.25,a+.25,5.63,6.023,.078)
        for i in range(4):
            for j in range(3):
                x,y,h = top(a-.183+.12*i,5.69+.13*j)
                grip.prism("Stripe",disk((x,y),.034,6),h+.068,h+.103)
    for obj in (path,paint,grip):
        obj.finish()

def stop():
    d = AVENUE.project(STOP)
    v = AVENUE.tangent(d)
    mast = Part(4,"Calle 39 Este platform marker n12753677143")
    symbol = Part(4,"Mid Bus pictogram")
    trim = Part(4,"Near Framed windows and indicator lights")
    z = ground(STOP)
    mast.prism("Dark",disk(STOP,.09),z-.14,z+3.16)
    mast.prism("Steel",disk(STOP,.18),z-.04,z+.43)
    def point(u,v_off=0):
        return shift(shift(STOP,v,u),left(v),v_off)
    def panel(part,mat,u,w,a,b,forward=0,thick=.085):
        bar(part,mat,point(u-w*.5,forward),point(u+w*.5,forward),thick,z+a,z+b)
    panel(mast,"Frame",0,.91,2.24,3.46,0,.102)
    panel(mast,"Teal",0,.84,2.3,3.4,.065,.041)
    panel(symbol,"Cap",0,.61,2.64,3.19,.096,.038)
    panel(symbol,"Teal",0,.48,2.881,3.12,.126,.024)
    panel(trim,"Cap",0,.025,2.875,3.136,.145,.019)
    for s in (-1,1):
        panel(symbol,"Dark",.184*s,.091,2.537,2.663,.116,.048)
        panel(trim,"Ochre",.21*s,.092,2.724,2.783,.126,.022)
    for obj in (mast,symbol,trim):
        obj.finish()

def fence():
    wall = Part(5,"Fence beside La Ensenada")
    metal = Part(5,"Mid Gate piers and pickets")
    tips = Part(5,"Near Cap strips")
    def section(a,b):
        low,high = ground(a),ground(b)
        def rail(obj,paint,c,t,radius):
            v = unit(a,b)
            p,q = shift(a,v,.032),shift(b,v,-.032)
            # Use a sequence of short bays to follow the ground profile.
            bar(obj,paint,p,q,radius,c,t)
        z = .5*(low+high)
        wall.prism("Steel",disk(a,.058,6),low-.15,low+1.88)
        rail(wall,"Limestone",z-.26,z+.34,.213)
        rail(wall,"Steel",z+1.698,z+1.813,.098)
        rail(tips,"Frame",z+1.818,z+1.855,.09)
        n = ceil(dist(a,b)/.2)
        for i in range(n):
            p = blend(a,b,(i+.5)/n)
            metal.box("Steel",p[0]-.018,p[0]+.018,p[1]-.018,p[1]+.018,z+.32,z+1.71)
    a,gate,b = way(1573188747)
    for p in (a,b):
        q = shift(gate,unit(gate,p),1.9)
        count = ceil(dist(p,q)/2.03)
        for j in range(count):
            section(blend(p,q,j/count),blend(p,q,(j+1)/count))
        metal.prism("Cream",disk(q,.17),ground(q)-.25,ground(q)+1.97)
    for obj in (wall,metal,tips):
        obj.finish()



def lamps():
    posts = Part(6,"Tapered kerb lights")
    shade = Part(6,"Mid Lamp heads")
    collars = Part(6,"Near Banded post collars")
    for d in (72.5,100.5,130,147.3,177.9,206,235,263,282.5):
        x,y,z = top(d,5.79)
        p = x,y
        q = along(d,5.43)
        taper(posts,"Steel",(*p,z-.15),(*p,z+6.08),.113,.062,9)
        posts.prism("Dark",disk(p,.183,10),z-.12,z+.32)
        posts.prism("Dark",disk(q,.325,9),z+6.01,z+6.205,"Steel")
        bar(posts,"Steel",p,q,.13,z+5.948,z+6.058)
        shade.prism("Milk",disk(q,.275,9),z+5.941,z+6.02)
        for i in range(3):
            collars.prism("Frame",disk(p,.122,9),z+.36+.078*i,z+.391+.078*i)
    for part in (posts,shade,collars):
        part.finish()

def canopy(part,p,z,r,height,phase):
    rings = []
    for n,(level,width) in enumerate(((0,.45),(.31,.97),(.72,1),(.96,.67))):
        cell = []
        for i in range(9):
            a = phase+2*pi*i/9+.128*n
            w = width*r*(1+.097*sin(5*a+phase))
            cell.append((p[0]+cos(a)*w,p[1]+sin(a)*w,
                         z+(level+.036*sin(3*a+phase))*height))
        rings.append(cell)
    for layer,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for i in range(9):
            paint = ("Deep leaf","Leaf","Lime" if i%3 else "Leaf")[layer]
            part.face(paint,lo[i-1],lo[i],hi[i],hi[i-1])
    for i in range(9):
        part.face("Deep leaf",rings[0][i],rings[0][i-1],(*p,z-.034))
        part.face("Lime",rings[-1][i-1],rings[-1][i],(*p,z+height*1.11))

def planting():
    masses = Part(7,"Clipped street trees")
    wells = Part(7,"Mid Inset wells")
    clusters = Part(7,"Near Rounded lateral boughs")
    for i,d in enumerate((76.2,94,110,132.2,151.6,170.6,190,202.3,218,245.3,255.9,275.8)):
        x,y,z = top(d,9.48)
        p = x,y
        r = 1.36+.17*(i%3)
        h = 2.13+.15*(i%4)
        masses.prism("Bark",disk(p,.145,8),z-.17,z+h+.68)
        canopy(masses,p,z+h,r,2.6+.34*sin(i),i*1.4)
        wells.prism("Pavers",disk(p,.73,9),z-.14,z+.14,"Soil")
        for j in range(3):
            a = 2*pi*j/3+i*.72
            q = shift(p,(cos(a),sin(a)),.77*r)
            taper(clusters,"Bark",(*p,z+h-.42),(*q,z+h+.82),.08,.045)
            canopy(clusters,q,z+h+.044*j,.65,1.11+.19*sin(i+j),i+j)
    for obj in (masses,wells,clusters):
        obj.finish()

def build():
    global ground
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    kit.active()
    ground = lib.environment(dict(base=PLAN["base"],id="acera")).ground
    kit.TITLE = "Avenida Balboa · Acera de Calidonia"
    kit.BLEND = ROOT/"acera.blend"
    kit.GLB = ROOT/"acera.glb"
    kit.PALETTE,kit.ANGLE = COLORS,0
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. Grade from Copernicus GLO-30. See acera.md."
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = "w300746751, two crossings and Calle 39 Este platform. Estimated grades, fittings and paving."
    for i,s in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {s}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,3),273
    start = AVENUE.project(way(28878447)[0])
    gap = AVENUE.project(way(28878111)[-1])
    end = AVENUE.project(way(28878128)[-1])
    assert start<CROSS<gap<AVENUE.project(STOP)<end
    pavement(1,start+5.97,gap-5.1)
    pavement(2,gap+5.42,end-6.1)
    crossings()
    stop()
    fence()
    lamps()
    planting()
    assert all(c.objects for c in kit.COLS.values())
    base = min(v.co.z for o in scene.objects for v in o.data.vertices)
    for obj in scene.objects:
        for v in obj.data.vertices:
            v.co.z -= base
        obj.data.update()
    scene["Origin"] = f"{base:.5f} m EGM2008 | X east | Y north | Z up"
    scene["BaseMetres"] = base
    kit.save_reopen()
    tris = list(kit.geometry())
    counts = []
    for i in range(3):
        z = [p[2] for tri,_,_,lod in tris if lod<=i for p in tri]
        counts.append(len(z)//3)
        assert abs(min(z))<.001
        if i==0:
            height = max(z)
        assert abs(max(z)-height)<.001
    print("PLACEMENT",json.dumps(dict(id="acera",groundM=round(base,5),
          heightM=round(height,5),triangles=counts,length=round(end-start-22.59,2),crossing=round(PATH.length,2))))
    kit.export(tris)

if __name__=="__main__":
    build()
