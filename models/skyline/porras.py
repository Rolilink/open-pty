"""Parque Belisario Porras · C1. Estimated landscape, no sculptural reconstruction.
Run .venv-blender/bin/python -B models/skyline/porras.py from the project root.
OSM, Copernicus notices and original detail scope in porras.plan.json.
"""
import json
from math import cos, sin, radians, tau, floor, dist
from os import getenv
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT.parents[1]/".cache/PAUSE"


def active():
    for p in (LOCAL, Path(getenv("OPEN_PTY_PAUSE", LOCAL))):
        if p.exists() or p.is_symlink():
            raise SystemExit("Open PTY paused")


active()
import point as kit
from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, Point, LineString, MultiPoint
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

PLAN = json.loads((ROOT/"porras.plan.json").read_text())
X, Z = PLAN["base"]
D, F, T = (PLAN[k] for k in ("design", "features", "terrain"))
STONE, LEAF, METAL, LIGHT = "Concrete", "Paint", "Metal", "Glass"
COLLECTIONS = ("Plaza y paseos", "Jardines y bordillos", "Escalinata y explanada",
               "Pilares y plintos", "Faroles y bancos", "Arboleda", "Palmas y sotobosque")
PALETTE = {
    STONE: dict(Plaza="b5ac9d", Paseo="d3c5ad", Faja="908573", Canto="e0cfb1",
                Basalto="655e58", Andesita="756f68", Adoquin="878079", Ceniza="696763",
                Sombra="504942", Caliza="d6c4a9", Marfil="efe1c5", Toba="ad9a83",
                Bisel="e4d3b7", Junta="847261", Zocalo="998774"),
    LEAF: dict(Prado="87a855", Grama="92ae5e", Borde="749349", Raiz="654e3b",
               Corteza="80654b", Anillo="b69569", Ipe="a96539", Miel="c58247",
               Umbria="2c553a", Laurel="40754a", Olivo="799644", Brote="98b94d",
               Guayacan="578539", Caoba="356946", Copa="64934c", Fronda="518345",
               Helecho="85a93b", Ocre="d8a047", Coral="bd5838"),
    METAL: dict(Bronce="835d35", Oro="cb9b53", Patina="42685e", Forja="303f3c"),
    LIGHT: dict(Opal="ffe6af"),
}
A = radians(D["angleDegrees"])
PAVE, SOD = D["pavingLiftM"], D["lawnLiftM"]
rng = Random(304803492)
Part = kit.Part


def local(p):
    return p[0]-X, Z-p[1]


def path(key):
    return [local(p) for p in F[key]["p"]]


def offset(p, u, v, a=A):
    return p[0]+u*cos(a)-v*sin(a), p[1]+u*sin(a)+v*cos(a)


def site(u, v):
    return offset((0, 0), u, v)


def rect(p, w, d, bevel=0, a=A):
    x, y, b = w/2, d/2, bevel
    pts = [(-x,-y), (x,-y), (x,y), (-x,y)]
    if b:
        pts = [(-x+b,-y), (x-b,-y), (x,-y+b), (x,y-b),
               (x-b,y), (-x+b,y), (-x,y-b), (-x,-y+b)]
    return [offset(p, u, v, a) for u, v in pts]


def circle(p, r, n, a=0):
    return [offset(p, r, 0, a+i*tau/n) for i in range(n)]


park = Polygon(path("w304803492"))
outer, *holes = F["r18213897"]["members"]
paving = Polygon(path(outer[0]), [path(k) for k, role in holes if role == "inner"])
lawns = {k: Polygon(path(k)) for k in F if F[k]["t"].get("landuse") == "grass"}
green = unary_union(list(lawns.values()))
walk = unary_union([LineString(path(k)) for k in PLAN["walks"]])
routes = unary_union([walk]+[LineString(path(k)) for k in PLAN["clearanceOnly"]])
centre = local(F["n12290861992"]["p"])
assert len(paving.interiors) == 4 and len(lawns) == 8 and paving.covers(walk)
assert park.equals(paving.union(green)) and paving.intersection(green).area == 0


def ground(p):
    west, north = T["northwest"]
    i, j = (p[0]+X-west)/50, (Z-p[1]-north)/50
    u, v = floor(i), floor(j)
    a, b = i-u, j-v
    grid = T["eastwardRowsSouth"]
    nw, ne = grid[v][u:u+2]
    sw, se = grid[v+1][u:u+2]
    if a+b <= 1:
        return nw*(1-a-b)+ne*a+sw*b
    return se*(a+b-1)+ne*(1-b)+sw*(1-a)


def planes():
    x, z = T["northwest"]
    for i in range(4):
        for j in range(3):
            a, b = local((x+50*i, z+50*j))
            nw, ne, sw, se = (a,b), (a+50,b), (a,b-50), (a+50,b-50)
            yield Polygon([nw, sw, ne])
            yield Polygon([ne, sw, se])


CELLS = [p for p in planes() if p.intersects(park)]


def patch(part, shape, color, lift, skirt=None):
    """Clip tops and retaining faces on exactly the same relief edges."""
    total = 0
    for cell in CELLS:
        region = cell.intersection(shape)
        if region.area == 0:
            continue
        for tri in constrained_delaunay_triangles(region).geoms:
            if tri.area < 1e-7:
                continue
            ring = list(orient(tri).exterior.coords)[:3]
            part.face(color, *((*p, ground(p)+lift) for p in ring))
            total += tri.area
        if skirt is not None:
            for poly in ([region] if region.geom_type == "Polygon" else region.geoms):
                if poly.geom_type != "Polygon":
                    continue
                for ring in [orient(poly).exterior, *orient(poly).interiors]:
                    for p, q in zip(ring.coords, list(ring.coords)[1:]):
                        if dist(p,q) < .0001 or shape.boundary.distance(Point(kit.mix(p,q,.5))) > 1e-7:
                            continue
                        if park.boundary.distance(Point(kit.mix(p,q,.5))) < 1e-7:
                            continue
                        lo, hi = ground(p), ground(q)
                        part.face("Junta", (*p,lo+skirt), (*q,hi+skirt), (*q,hi+lift), (*p,lo+lift))
    assert abs(total-shape.area) < .0001, (part.name, total, shape.area)


def landscape():
    # Buffer the intact rings before noding the intersections so each corner
    # remains mitred even where an approach meets the edge.
    def inset(width):
        return unary_union([LineString(path(k)).buffer(width, join_style="mitre",
                            cap_style="flat") for k in PLAN["walks"]])
    bands = inset(D["walkInlayWidthM"]/2)
    assert paving.covers(bands)
    frame = inset(1.035).intersection(paving)
    for name, poly, color, skirt in [
            ("Los seis paseos", bands, "Paseo", None),
            ("Encuadre de piedra", frame.difference(bands), "Faja", None),
            ("Plaza r18213897", paving.difference(frame), "Plaza", None)]:
        part = Part(1, name)
        patch(part, poly, color, PAVE, skirt)
        part.finish()
    for i, (key, poly) in enumerate(lawns.items()):
        lawn = Part(2, "Césped y remate "+key)
        inside = poly.buffer(-.21, join_style="mitre")
        patch(lawn, inside, ("Prado", "Grama")[i%2], SOD)
        patch(lawn, poly.difference(inside), "Canto", PAVE, SOD)
        lawn.finish()
    # Continuous retaining face around the entire park.
    edge = Part(2, "Cimiento perimetral")
    for cell in CELLS:
        pieces = park.boundary.intersection(cell)
        for line in getattr(pieces, "geoms", [pieces]):
            for p,q in zip(line.coords, list(line.coords)[1:]):
                if dist(p,q) < .001:
                    continue
                lo, hi = ground(p), ground(q)
                edge.face("Zocalo", (*p,lo), (*q,hi), (*q,hi+PAVE), (*p,lo+PAVE))
    edge.finish()


def stitch(part, color, a, b):
    for i in range(len(a)):
        part.face(color, a[i-1], a[i], b[i], b[i-1])


def band(part, color, low, high, z, h, cap=None, bottom=False):
    a = [(*p,z) for p in low]
    b = [(*p,h) for p in high]
    stitch(part, color, a, b)
    if cap:
        part.face(cap, *b)
    if bottom:
        part.face(color, *reversed(a))


def slab(part, color, p, w, d, z, h, bevel=0, cap=None, a=A, bottom=False):
    ring = rect(p,w,d,bevel,a)
    band(part,color,ring,ring,z,h,cap or color,bottom)


def post(part, color, p, z, h, r, s, n=6, cap=None, q=None):
    band(part,color,circle(p,r,n,A),circle(q or p,s,n,A),z,h,cap)


def monument():
    w,d = D["apronM"]
    apron = Polygon(rect(centre,w,d,.64))
    assert paving.covers(apron) and routes.distance(apron) > 1.5
    steps = Part(3, "Siete gradas · transición a nivel")
    joint = Part(3, "Mid Narices y juntas")
    detail = Part(3, "Near Despiece de los peldaños")
    z0 = ground(centre)+PAVE
    count, rise = D["riserCount"], D["meanRiseM"]
    # Each riser absorbs a seventh of the fall. Treads meet a level upper court.
    def tier(i,k):
        t = i*D["treadM"]
        return [(*p,z0+rise*k+(ground(p)-ground(centre))*(1-k/count))
                for p in rect(centre,w-2*t,d-2*t,.64-.045*i)]
    for i in range(count):
        base, top, inner = tier(i,i), tier(i,i+1), tier(i+1,i+1)
        if i == 0:
            base = [(x,y,h-.045) for x,y,h in base]
        stitch(steps,"Zocalo",base,top)
        stitch(steps,"Toba" if i%2 else "Caliza",top,inner)
        for j,p in enumerate(top):
            q, a, b = top[j-1], inner[j-1], inner[j]
            def up(v):
                return (*v[:2], v[2]+.012)
            joint.face("Bisel", up(q),up(p),up(kit.mix(p,b,.18)),up(kit.mix(q,a,.18)))
            n = round(dist(p,q)/1.1)
            for k in range(1,n):
                l,r = (k-.012)/n,(k+.012)/n
                s,t = kit.mix(q,p,l),kit.mix(q,p,r)
                u,v = kit.mix(a,b,l),kit.mix(a,b,r)
                detail.face("Junta",up(kit.mix(s,u,.2)),up(kit.mix(t,v,.2)),up(v),up(u))
    z = z0+count*rise
    steps.face("Sombra", *inner)
    steps.finish()
    joint.finish()
    detail.finish()
    cobbles = Part(3, "Near Adoquines alternados de la explanada")
    for row in range(24):
        y = (row-11.5)*.29
        for col in range(-9,10):
            x = (col+.25*(-1)**row)*.435
            if abs(x)<3.65 and abs(y)<1.95 or abs(x)+abs(y)>7.07:
                continue
            p = offset(centre,x,y)
            slab(cobbles,rng.choice(["Basalto","Andesita","Adoquin","Ceniza"]),
                 p,.412,.268,z,z+.024)
    cobbles.finish()

    body = Part(4, "Monumento n12290861992 · basamento y pilares")
    trim = Part(4, "Mid Coronaciones y perfiles de bronce")
    fine = Part(4, "Near Aristas e incisiones del fuste")
    for h,w,d,c in [(0,7.35,4.08,"Basalto"),(.19,6.92,3.68,"Toba"),(.4,6.54,3.32,"Caliza")]:
        slab(body,c,centre,w,d,z+h,z+h+.215,.16,"Bisel")
    for side in (-1,1):
        p = offset(centre,2.13*side,.22)
        slab(body,"Zocalo",p,1.99,2.48,z+.61,z+1.09,.14,"Caliza")
        slab(trim,"Bronce",p,1.82,2.28,z+1.09,z+1.22,.12,"Oro")
        top = z+D["piersAboveApronM"]
        def section(h, grow=0):
            t = (h-z-1.09)/(top-z-1.34)
            return rect(p,1.66-.49*t+grow,2.06-.52*t+grow,.115)
        band(body,"Caliza",section(z+1.09),section(top-.25),z+1.09,top-.25,"Toba")
        slab(body,"Bisel",p,1.36,1.74,top-.25,top,.11,"Marfil")
        slab(trim,"Bronce",p,1.26,1.62,top-.35,top-.25,.09,"Oro")
        for h in [z+1.6,z+3.35,z+5.1,z+6.85,z+8.6,top-.76]:
            band(fine,"Junta",section(h,.019),section(h+.029,.019),h,h+.029)
        for j in [0,2,4,6]:
            a,b = section(z+1.5,.036),section(top-.72,.036)
            def strip(part,c,l,r):
                part.face(c,(*kit.mix(a[j],a[j+1],l),z+1.5),(*kit.mix(a[j],a[j+1],r),z+1.5),
                          (*kit.mix(b[j],b[j+1],r),top-.72),(*kit.mix(b[j],b[j+1],l),top-.72))
            strip(trim,"Toba",.39,.61)
            strip(fine,"Bisel",.61,.65)
            strip(fine,"Marfil",.025,.074)
            strip(fine,"Junta",.36,.39)
    p = offset(centre,-.28,-.83)
    slab(body,"Toba",p,1.91,1.52,z+.615,z+2.34,.11,"Caliza")
    slab(body,"Bronce",p,2.02,1.61,z+2.34,z+2.48,.1,"Oro")
    slab(body,"Caliza",p,1.64,1.27,z+2.48,z+3.21,.09,"Bisel")
    slab(trim,"Patina",p,1.46,1.12,z+3.21,z+3.39,.09,"Oro")
    for part in (body,trim,fine):
        part.finish()


def furniture():
    for key in PLAN["markers"]:
        p = local(F[key]["p"])
        z = ground(p)+SOD
        base = Part(4,"Plinto abstracto "+key)
        slab(base,"Zocalo",p,1.38,1.38,z-.045,z+.19,cap="Bisel")
        slab(base,"Caliza",p,.87,.87,z+.19,z+1.32,cap="Toba")
        slab(base,"Toba",p,1.03,1.03,z+1.32,z+1.46,cap="Marfil")
        slab(base,"Patina",p,.59,.59,z+1.46,z+D["plinthsM"],cap="Bronce")
        base.finish()
        fillet = Part(4,"Mid Molduras "+key)
        slab(fillet,"Bisel",p,1.02,1.02,z+.19,z+.31,.075)
        slab(fillet,"Bronce",p,.92,.92,z+1.23,z+1.29,.05,"Oro")
        fillet.finish()

    for i,(u,v) in enumerate([(s*x,t*y) for s in (-1,1) for t in (-1,1)
                              for x,y in [(16.8,7.8),(42,7.5),(7.2,21.3)]]):
        p = site(u,v)
        z = ground(p)+SOD
        stem = Part(5,f"Farol {i+1:02}")
        post(stem,"Forja",p,z-.035,z+.49,.23,.17,6,"Patina")
        post(stem,"Forja",p,z+.49,z+2.89,.092,.059)
        post(stem,"Bronce",p,z+2.86,z+3.01,.075,.221)
        post(stem,"Opal",p,z+3.01,z+3.42,.205,.264)
        post(stem,"Forja",p,z+3.42,z+D["lampsM"],.313,.039,6,"Bronce")
        stem.finish()
        fittings = Part(5,f"Mid Aros de farol {i+1:02}")
        post(fittings,"Patina",p,z+.48,z+.72,.154,.102,6,"Oro")
        post(fittings,"Bronce",p,z+3.38,z+3.45,.283,.31,6,"Oro")
        post(fittings,"Oro",p,z+2.74,z+2.8,.091,.091,6,"Bronce")
        fittings.finish()
        cage = Part(5,f"Near Jaula de farol {i+1:02}")
        for a,b in zip(circle(p,.21,6,A),circle(p,.269,6,A)):
            post(cage,"Forja",a,z+3,z+3.41,.018,.018,4,q=b)
        cage.finish()

    for i,(u,v) in enumerate([(s*x,y) for s in (-1,1) for x in (22,36) for y in (6.72,-4.92)]):
        p = site(u,v)
        z = ground(p)+SOD
        a = A if v>0 else A+tau/2
        bench = Part(5,f"Banco {i+1:02}")
        rail = Part(5,f"Mid Respaldo {i+1:02}")
        slats = Part(5,f"Near Listones {i+1:02}")
        for side in (-1,1):
            q = offset(p,.77*side,0,a)
            slab(bench,"Toba",q,.21,.48,z-.046,z+.39,a=a)
            slab(rail,"Forja",offset(q,0,.216,a),.068,.07,z+.38,z+.91,a=a)
            slab(slats,"Forja",offset(q,0,-.175,a),.05,.05,z+.46,z+.69,a=a)
            slab(slats,"Forja",q,.065,.44,z+.69,z+.73,a=a,bottom=True)
        length = D["benchLengthM"]
        slab(bench,"Ipe",p,length,.52,z+.39,z+.46,a=a,bottom=True)
        for h in [.61,.77]:
            slab(rail,"Ipe",offset(p,0,.156,a),length,.065,z+h,z+h+.131,a=a,bottom=True)
        for k in range(4):
            slab(slats,"Miel",offset(p,0,-.195+k*.13,a),length,.114,z+.46,z+.483,a=a)
        bench.finish()
        rail.finish()
        slats.finish()


def cluster(part,p,z,r,h,n,colors):
    a = rng.uniform(0,tau)
    bottom = (*p,z-h*.72)
    top = (*offset(p,.11*r,-.08*r,a),z+h)
    lower,upper = [],[]
    for i in range(n):
        b = a+tau*i/n
        size = rng.uniform(.83,1.07)*r
        lower.append((*offset(p,size,0,b),z+h*rng.uniform(-.34,-.07)))
        upper.append((*offset(p,size*.8,0,b+.24),z+h*rng.uniform(.35,.66)))
    for j in range(n):
        part.face(colors[0],bottom,lower[j],lower[j-1])
        part.face(rng.choice(colors[:2]),lower[j-1],lower[j],upper[j],upper[j-1])
        part.face(rng.choice(colors[1:]),upper[j-1],upper[j],top)


def tree(i,u,v,r,h):
    p = site(u,v)
    z = ground(p)+SOD
    a = rng.random()*tau
    fork = offset(p,.37,0,a)
    body = Part(6,f"Árbol {i:02} · fuste y copa")
    limbs = Part(6,f"Mid Árbol {i:02} · ramificación")
    leaves = Part(6,f"Near Árbol {i:02} · brotes y raíces")
    post(body,"Raiz",p,z-.044,z+.68,.139*r,.084*r,7)
    post(body,"Corteza",p,z+.68,z+h*.44,.084*r,.058*r,7,q=fork)
    colors = [("Umbria","Caoba","Copa"),("Caoba","Laurel","Olivo"),
              ("Umbria","Guayacan","Copa"),("Laurel","Olivo","Brote")][i%4]
    cluster(body,fork,z+h*.74,.87*r,h*.26,8,colors)
    for j in range(3):
        b = a+j*tau/3
        q = offset(p,r*.55,0,b)
        height = z+h*(.57+.04*j)
        post(limbs if j==1 else body,"Corteza",fork,z+h*.42,height,.055*r,.029*r,4,q=q)
        cluster(limbs if j==1 else body,q,height+.07*h,r*.54,h*.165,5,colors)
        s = offset(p,r*.69,0,b+.88)
        post(limbs,"Raiz",fork,z+.43*h,height+.085*h,.047*r,.014*r,5,q=s)
        cluster(limbs,s,height+.08*h,.46*r,.15*h,6,colors)
        for k in range(2):
            t = offset(p,r*(.91 if k else .57),0,b+.37+k*.68)
            cluster(leaves,t,height+(.23 if not k else .15)*h,.321*r,.101*h,5,colors)
            root = offset(p,r*.24,0,b+k)
            post(leaves,"Raiz",root,z-.072,z+.84,.039*r,.043*r,4,q=p)
    for part in (body,limbs,leaves):
        part.finish()


def palm(i,u,v,h):
    p = site(u,v)
    z = ground(p)+SOD
    a = rng.random()*tau
    q = offset(p,.58,0,a)
    body = Part(7,f"Palma {i:02} · estípite y hojas")
    fan = Part(7,f"Mid Palma {i:02} · penacho")
    ribs = Part(7,f"Near Palma {i:02} · nervaduras y anillos")
    post(body,"Corteza",p,z-.028,z+h-.55,.224,.13,7,q=q)
    post(body,"Laurel",q,z+h-.55,z+h,.199,.137,7,"Fronda")
    for k in range(1,12):
        t = k/13
        y = z+(h-.55)*t
        r = .237-.094*t
        post(ribs,"Anillo",kit.mix(p,q,t),y,y+.07,r,r-.008,6)
    for k in range(17):
        b = a+k*2.4
        slope = k/17
        span = (3.54-slope*1.75)*rng.uniform(.89,1.06)
        lift = -.95+2.9*slope
        part = body if k in (0,2,4,6,10,12,16) else fan
        rows = []
        for t,width in [(0,.059),(.38,.361),(.73,.30),(1,.019)]:
            y = z+h+t*lift+3.89*t*(1-t)
            rows.append([(*offset(q,t*span,j*width,b),y-abs(j)*width*.52) for j in (-1,0,1)])
        color = ("Laurel","Fronda","Guayacan","Helecho")[k%4]
        for old,new in zip(rows,rows[1:]):
            for j in (0,1):
                pts = old[j],new[j],new[j+1],old[j+1]
                part.face(color if j else "Fronda",*pts)
                part.face("Caoba",*((x,y,h-.017) for x,y,h in reversed(pts)))
        for j in (-1,1):
            for t in (.47,.59,.71,.83):
                y = z+h+t*lift+3.89*t*(1-t)
                pts = [(*offset(q,t*span+l,j*w,b),y-dy) for l,w,dy in
                       [(0,.16,.025),(.27,.535,.303),(.165,.17,.089)]]
                ribs.face(color,*pts)
                ribs.face("Laurel",*((x,y,h-.012) for x,y,h in reversed(pts)))
    for part in (body,fan,ribs):
        part.finish()


def planting():
    trees = [(-39,17,5.3,11),(-29,12,4.8,9.5),(-21,17.85,5.04,12),(-12,19,3,7),
             (-39,-14,5.8,11.4),(-28,-17,5,10),(-21,-10,4.7,8.7),(-13,-19,3.6,7),
             (41,17,5.5,11.5),(32,21,3.3,7),(24,13,4.5,9.7),(14,19,4,8.5),
             (41,-15,5.6,11),(32,-8,3.4,7),(23,-16,5.25,11.8),(13,-18,3.8,8)]
    for i,args in enumerate(trees,1):
        tree(i,*args)
    for i,args in enumerate([(-34,10,8.2),(-32,20,9.4),(-33,-9,8.7),(-21,-19,8),
                             (35,10,9.2),(23,20,8.1),(35,-19,9.6),(19,-9,8.6)],1):
        palm(i,*args)
    # Low irregular drifts around specimen groups and along the four narrow verges.
    for i,(u,v,n) in enumerate([(-38,22,6),(-38,-21,6),(21,8,5),(26,-6,6),
                                (36,22,6),(36,-21,5),(-28,8,4),(-32,-21,4),
                                (-39,28.6,8),(-19,28.6,8),(18,28.8,7),(38,28.8,7),
                                (-38,-28.7,8),(-18,-28.6,7),(18,-28.65,7),(38,-28.65,7)]):
        hedge = Part(7,f"Mid Macizo {i:02}")
        tips = Part(7,f"Near Racimos {i:02}")
        for k in range(n):
            p = site(u+k-(n-1)/2,v+rng.uniform(-.145,.145))
            z = ground(p)+SOD
            r = rng.uniform(.53,.76)
            cluster(hedge,p,z+.24,r,r*.75,5,("Laurel","Copa","Olivo"))
            for j in (-1,1):
                q = offset(p,.24*j,.18*j)
                cluster(tips,q,z+.52,r*.35,.19,4,("Guayacan","Brote",("Coral","Ocre")[i%2]))
        hedge.finish()
        tips.finish()


def build():
    active()
    kit.active = active
    kit.BLEND, kit.GLB = ROOT/"porras.blend", ROOT/"porras.glb"
    kit.TITLE = PLAN["title"]
    kit.CREDIT = " ".join([PLAN["credit"], T["credit"], T["disclaimer"], PLAN["original"]])
    kit.LAT, kit.LON = PLAN["projection"]["anchorLatLon"]
    kit.ANGLE = 0
    kit.PALETTE = {name:(group,color) for group,items in PALETTE.items() for name,color in items.items()}
    kit.setup()
    scene = kit.bpy.context.scene
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,3),130
    landscape()
    monument()
    furniture()
    planting()
    # Horizontal clearance includes overhanging crowns and all fine details.
    minimum = 100
    for i,c in kit.COLS.items():
        assert c.objects
        if i < 3:
            continue
        for obj in c.objects:
            shape = MultiPoint([v.co[:2] for v in obj.data.vertices]).convex_hull
            clearance = routes.distance(shape)
            minimum = min(minimum,clearance)
            assert park.covers(shape) and clearance >= 1.5, (obj.name,clearance)
    print("Walk clearance",minimum)
    base = min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for v in obj.data.vertices:
            v.co.z -= base
        obj.data.update()
    scene["BaseMetres"] = base
    scene["Origin"] = f"{X}, {Z} | {base:.7f} m EGM2008 | X east | Y north | Z up"
    scene["Survey"] = "C1 · w304803492 v4 · r18213897 v1 · estimated landscape and abstract markers"
    scene["Terms"] = T["license"]
    tris = list(kit.geometry())
    bounds, counts = [], []
    for level in range(3):
        tier = [row for row in tris if row[3]<=level]
        pts = [p for tri,*_ in tier for p in tri]
        bounds.append([(min(axis),max(axis)) for axis in zip(*pts)])
        counts.append(len(tier))
        if level < 2:
            # Match native_lod.py's centimetre quantisation.
            for tri,*_ in tier:
                assert len({tuple(round(v*100) for v in p) for p in tri}) == 3, tri
        assert {row[1] for row in tier} == set(kit.GROUPS)
    print("Tier counts",counts)
    assert minimum >= 1.5
    assert bounds[0] == bounds[1] == bounds[2] and bounds[0][2][0] == 0
    assert counts[0]<counts[1]<counts[2] and all(n<=c for n,c in zip(counts,(7200,16000,28500)))
    kit.save_reopen()
    kit.export(list(kit.geometry()))
    x,y,h = bounds[0]
    print("PLACEMENT",json.dumps(dict(id="porras",x=X,z=Z,groundM=round(base,7),
          heightM=round(h[1],7),bounds=[round(v,4) for v in (X+x[0],Z-y[1],X+x[1],Z-y[0])],
          triangles=counts)))


if __name__ == "__main__":
    build()
