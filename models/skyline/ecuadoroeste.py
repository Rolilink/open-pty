"""Estimated C1 median west of Avenida México. See ecuadoroeste.plan.json.
Rebuild with .venv-blender/bin/python -B models/skyline/ecuadoroeste.py
"""
import json
from math import cos, dist, pi, sin, tau
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT.parents[1] / ".cache/PAUSE"


def active():
    for path in (LOCAL, Path(getenv("OPEN_PTY_PAUSE", LOCAL))):
        if path.exists() or path.is_symlink():
            raise SystemExit("Project paused")


active()
import point as kit
from shapely.geometry import LineString, Point, Polygon

PLAN = json.loads(Path(__file__).with_suffix(".plan.json").read_text())
D, T = PLAN["design"], PLAN["terrain"]
X, Z = PLAN["base"]
BASE = D["groundM"]
A, B = D["ringXZ"][0], D["ringXZ"][-2]
START = tuple((a+b)/2 for a,b in zip(A,B))
LENGTH = D["stationsM"][-1][0]
END = tuple((a+b)/2 for a,b in zip(*D["ringXZ"][len(D["stationsM"])-1:len(D["stationsM"])+1]))
UX, UZ = ((b-a)/dist(START,END) for a,b in zip(START,END))
COLLECTIONS = ("Tapiz de césped", "Bordillos amarillos", "Setos recortados",
               "Estípites", "Capiteles y lanzas", "Raquis arqueados", "Folíolos")
FINISHES = {"Turf": (.94,0), "Concrete": (.82,0), "Trunk": (.87,0), "Leaf": (.59,0)}
PALETTE = {
    "Grass": ("Turf","80a757"), "Meadow": ("Turf","87ac59"), "Soil": ("Turf","65543d"),
    "Ochre": ("Concrete","c08a28"), "Yellow": ("Concrete","ecb631"),
    "Sun": ("Concrete","ffd158"), "Joint": ("Concrete","97723c"),
    "Foot": ("Trunk","736354"), "Bole": ("Trunk","a69c87"), "Ivory": ("Trunk","bdb49c"),
    "Scar": ("Trunk","877b69"), "Neck": ("Trunk","758b43"), "Sheath": ("Trunk","92aa50"),
    "Shade": ("Turf","28583a"), "Hedge": ("Turf","477739"), "Sprout": ("Turf","76a340"),
    "Tip": ("Turf","90b44c"), "Rib": ("Leaf","879e45"), "Forest": ("Leaf","24593c"),
    "Jade": ("Leaf","34744a"), "Fern": ("Leaf","528d43"), "Lime": ("Leaf","79a948"),
    "New": ("Leaf","9cbc54")
}


def plane(tri):
    (x,z,h),(a,b,c),(d,e,f) = tri
    det = (a-x)*(e-z)-(d-x)*(b-z)
    u = ((c-h)*(e-z)-(f-h)*(b-z))/det
    v = ((f-h)*(a-x)-(c-h)*(d-x))/det
    return lambda i,j: h + u*(i-x) + v*(j-z)


def facets():
    for face in T["faces"]:
        tri = [T["vertices"][i] for i in face]
        yield Polygon([p[:2] for p in tri]), plane(tri)


GROUND = list(facets())


def grade(x,z):
    for poly,h in GROUND:
        if poly.distance(Point(x,z)) < 1e-7:
            return h(x,z)
    raise ValueError((x,z))


def local(x,z,y):
    return x-X,Z-z,max(0,y-BASE)


def station(s,v,rise):
    x,z = START[0]+UX*s-UZ*v,START[1]+UZ*s+UX*v
    return local(x,z,grade(x,z)+rise)


def stitch(part, color, lo, hi):
    for i in range(len(lo)):
        part.face(color,lo[i-1],lo[i],hi[i],hi[i-1])


def island():
    # Sweep a closed section. Right is south of the bisector. The narrow
    # return at either end closes the kerb across the full width.
    lawn = kit.Part(1,"Turf and embedded bed")
    kerb = kit.Part(2,"Painted concrete perimeter")
    rows = []
    for i,(s,w) in enumerate(D["stationsM"]):
        edge = min(.083,.034+.0012*s,w*.55)
        bottom = T["plotHeights"][0]-BASE+.00001
        cap = i in (0,len(D["stationsM"])-1)
        def half(sign):
            return [station(s,sign*v,h) for v,h in (
                (w,-bottom),(w,.535),(w-.016,.575),(w-edge,.575),(w-edge,.54))]
        row = half(1)+half(-1)[::-1]
        if rows:
            prev = rows[-1]
            for j in range(10):
                k = (j+1)%10
                color = ("Yellow","Sun","Yellow","Ochre","Meadow" if i%4==1 else "Grass",
                         "Ochre","Yellow","Sun","Yellow","Soil")[j]
                if j==4 and (i==1 or cap):
                    color = "Yellow"
                part = lawn if color in ("Grass","Meadow","Soil") else kerb
                part.face(color,prev[j],row[j],row[k],prev[k])
        rows.append(row)
    for i,row in enumerate((rows[0],rows[-1])):
        end = row if i==0 else row[::-1]
        for j in (1,5):
            kerb.face("Sun",*end[j:j+4])
        rim = [end[j] for j in (0,1,4,5,8,9)]
        hub = station(LENGTH*i,0,.23)
        for j in range(len(rim)):
            kerb.face("Yellow",rim[j-1],rim[j],hub)
    lawn.finish()
    kerb.finish()


def shrub(part,s,l,w,h,color):
    def outline(scale,rise):
        a,b = l*.5*scale,w*.5*scale
        r = min(.11,b*.52)
        return [station(s+u,v,rise) for u,v in (
            (-a+r,b),(a-r,b),(a,b-r),(a,-b+r),(a-r,-b),(-a+r,-b),(-a,-b+r),(-a,b-r))]
    root = outline(.82,.496)
    shoulder = outline(1,.54+h*.78)
    top = outline(.92,.54+h)
    part.face("Shade",*root[::-1])
    stitch(part,"Hedge",root,shoulder)
    stitch(part,"Sprout",shoulder,top)
    part.face(color,*top)


def hedges():
    for n,(s,l,w,h) in enumerate(D["hedges"],1):
        part = kit.Part(3,f"Clipped hedge {n}")
        shrub(part,s,l,w,h,"Tip" if n%2 else "Sprout")
        part.finish()
        # A few uneven clipped shoots just break the long upper planes.
        tips = kit.Part(3,f"Near Hedge flush {n}")
        for i in range(6):
            c = s + l*(i-2.5)/7
            v = w*.22*sin(i*3.7+n)
            foot = [station(c+cos(a)*.106,v-sin(a)*w*.19,.54+h-.018)
                    for a in (0,pi/2,pi,pi*1.5)]
            tip = station(c+.036,v,.54+h+.026+.024*cos(i*4)**2)
            for j in range(4):
                tips.face("Tip" if j%2 else "Sprout",foot[j-1],foot[j],tip)
        tips.finish()


def palm(n,p):
    s,h,phase = p["stationM"],p["crownM"],p["phase"]
    r,root = p["trunkRadiusM"],p["rootRadiusM"]
    assert abs(grade(*p["xz"])-p["gradeM"]) < .00001
    base = p["gradeM"] + .54 - BASE

    def axis(t):
        # The bole bows mostly along the street, straightening at the neck.
        u = (.38*cos(phase*2)*t + .31*sin(phase+1)*sin(pi*t)**2)
        v = .018*sin(pi*t+phase)*sin(pi*t)
        return p["xz"][0]-X+UX*u-UZ*v, Z-p["xz"][1]-UZ*u-UX*v, base+h*t

    def ring(t,radius,count=9):
        x,y,z = axis(t)
        return [(x+radius*cos(a*tau/count),y+radius*sin(a*tau/count),z) for a in range(count)]

    def lathe(part,profile,count=9):
        prev = None
        for t,radius,color in profile:
            row = ring(t,radius,count)
            if prev is None:
                part.face(color,*row[::-1])
            else:
                stitch(part,color,prev,row)
            prev = row
        part.face(color,*prev)

    stem = kit.Part(4,f"Bowed palm {n}")
    profile = [(-.024,root*.92,"Foot"),(.009,root,"Foot"),(.052,r,"Scar"),
               (.18,.92*r,"Bole"),(.36,r*1.025,"Bole"),(.55,r*1.10,"Ivory"),
               (.71,r*.96,"Ivory"),(.82,r*.81,"Bole"),(.874,r*.83,"Scar")]
    lathe(stem,profile)
    stem.finish()
    crown = kit.Part(5,f"Green crownshaft and spear {n}")
    lathe(crown,[(.855,.74*r,"Neck"),(.89,.94*r,"Neck"),(.96,1.05*r,"Sheath"),
                 (1,1.12*r,"Neck"),(1.038,r*.46,"Neck")])
    lathe(crown,[(1,.41*r,"Neck"),(1+1.9/h,r*.32,"Lime"),(1+3.6/h,.024,"New")],5)
    crown.finish()
    scars = kit.Part(4,f"Near Leaf scars {n}")
    for i in range(16):
        t = .07+i*.048+.007*sin(i*2.3+phase)
        (a,ra,_),(b,rb,_) = next((u,v) for u,v in zip(profile,profile[1:]) if u[0]<=t<v[0])
        radius = ra+(rb-ra)*(t-a)/(b-a)
        stitch(scars,"Scar",ring(t,radius-.007),ring(t+.003,radius+.012))
    scars.finish()
    for tier,(prefix,lo,hi) in enumerate((("",0,9),("Mid ",9,14),("Near ",14,16))):
        spines = kit.Part(6,f"{prefix}Arching ribs {n}")
        leaves = kit.Part(7,f"{prefix}Divided blades {n}")
        for i in range(hi):
            frond(spines if i>=lo else None,leaves,axis(1),p,i,tier)
        spines.finish()
        leaves.finish()


def frond(spines,leaves,origin,p,i,tier):
    phase = p["phase"]
    # Three whorls, with older, hanging fronds below the new growth.
    level,k = ((0,i) if i<5 else (1,i-5) if i<8 else (2,0) if i==8 else
               (0,i-4) if i<11 else (1,i-8) if i<13 else (2,i-12))
    angle = phase + (tau/5*k if i<5 else
                     .53+tau/3*k if i<8 else
                     .96+1.61*k if level==2 else
                     (k-4.5)*tau/5 if level==0 else (k-2.5)*tau/3+.53)
    dx,dy = cos(angle),sin(angle)
    variation = sin(phase+i*7.38)
    length = p["radiusM"]*(.949,.825,.456)[level]*(1+.045*variation)*(1 if i<9 else .895)
    drop = (-1.54,.24,2.67)[level]+.31*variation
    arch = (1.21,1.36,.69)[level]+.13*cos(i+phase)
    sweep = .27*sin(i*3.1+phase)

    def at(t,a=0,b=0):
        u = length*t
        v = a+sweep*t*t
        z = origin[2]+(level-1)*.13+t*drop+4*arch*t*(1-t)+b
        return origin[0]+dx*u-dy*v,origin[1]+dy*u+dx*v,z

    palette = ("Forest","Jade","Fern","Lime","New")
    color = palette[level+1]
    # Attach to the actual polygonal spine, including on its steep downturn.
    def blade(t,a=0,b=0):
        j = min(5,int(6*t))
        f = t*6-j
        return tuple(x+(y-x)*f for x,y in zip(at(j/6,a,b),at((j+1)/6,a,b)))

    if spines:
        for j in range(7):
            t = j/6
            w = .116*sin(pi*t)**.65 + .061*(1-t) + .026*t
            row = [at(t,w,-.018),at(t,0,.047-.027*t),at(t,-w,-.018)]
            if j:  # Butt embedded in the crownshaft
                for m in range(3):
                    spines.face((palette[level],color,"Rib")[m],prev[m-1],prev[m],row[m],row[m-1])
            prev = row
        spines.face(color,*prev)

    def leaflet(t,side,fine,terminal):
        span = (.33+.40*sin(pi*t))*(1-.16*level)*(1-.49*t*t)
        span *= min(1,(1.024-t)*4.8)
        span *= 1+.085*sin(42*t+phase+side)
        lean = (.17+.21*t)*span
        reach = min(.94 if terminal else 1.012,t+lean/length+.033)
        fall = span*(.43+.27*t+.15*sin(17*t+i))
        spread = (.018 if fine else .041)*(1-.37*t)
        a,b = blade(t-spread),blade(t+spread)
        point = blade(reach,side*span,-fall)
        if side<0:
            a,b = b,a
        shade = palette[level+int(sin(54*t+i)>-.36)]
        if not fine:
            ridge = blade(t+(reach-t)*.46,side*span*.46,-fall*.27+.042)
            leaves.face(color,a,b,ridge)
            leaves.face(shade,a,ridge,point)
            leaves.face(color,ridge,b,point)
            leaves.face(palette[level],a,point,b)
        else:
            mid = t+(reach-t)*.49
            l = blade(mid-side*spread*.76,side*span*.58,-fall*.29)
            r = blade(mid+side*spread*.76,side*span*.58,-fall*.29)
            keel = blade(mid,side*span*.55,-fall*.29-.061)
            leaves.face(color,a,b,r,l)
            leaves.face(palette[level+2] if t<.5 else color,l,r,point)
            for u,v in ((a,l),(l,point),(point,r),(r,b),(b,a)):
                leaves.face(shade,u,v,keel)

    for j in range(20):
        # Two more leaflet pairs per frond hold the crown silhouette at distance.
        stage = 0 if j%4==0 or j in (6,14) else 1 if j%2==0 else 2
        if stage==tier or (spines and stage<tier):
            for side in (-1,1):
                leaflet(.143+.042*j+.008*side,side,stage==2,j>=17)


def audit(tris):
    # Solid geometry is constrained by two nearly parallel road segments.
    # A hull also covers every triangle interior, including after cm rounding.
    from shapely.geometry import MultiPoint
    from shapely import get_coordinates
    displayed = [LineString(p) for p in D["displayedSegmentsXZ"]]
    survey = [LineString(f["p"]) for f in PLAN["features"].values()]
    for tier in range(3):
        solids,canopy,top,bed = [],[],[],[]
        for tri,finish,_,lod in tris:
            if lod>tier:
                continue
            if tier<2:
                tri = [tuple(round(v*100)/100 for v in p) for p in tri]
            (x,y,z),(a,b,c),(d,e,f) = tri
            area = ((a-x)*(e-y)-(d-x)*(b-y))
            assert max(abs(area),abs((a-x)*(f-z)-(d-x)*(c-z)),
                       abs((b-y)*(f-z)-(e-y)*(c-z)))>1e-8
            world = [(X+u,Z-v,BASE+w) for u,v,w in tri]
            if finish=="Leaf":
                canopy.extend(world)
                continue
            solids.extend(p[:2] for p in world)
            if abs(area)<1e-9 or finish not in ("Concrete","Turf"):
                continue
            rises = [w-grade(u,v) for u,v,w in world]
            if max(rises)<0:
                bed.append(world)
            elif min(rises)>.49 and max(rises)<.61:
                top.append(world)
        hull = MultiPoint(solids).convex_hull
        offsets = [round(hull.distance(axis),6) for axis in displayed+survey]
        assert min(offsets)>4.05
        def range_over(tiles):
            values = []
            for tri in tiles:
                poly = Polygon([p[:2] for p in tri])
                height = plane(tri)
                covered = 0
                for region,surface in GROUND:
                    if not region.intersects(poly):
                        continue
                    overlap = poly.intersection(region)
                    covered += overlap.area
                    for u,v in get_coordinates(overlap):
                        values.append(height(u,v)-surface(u,v))
                assert abs(covered-poly.area)<1e-7
            return min(values),max(values)
        under,over = range_over(bed),range_over(top)
        assert under[1]<-.10 and over[0]>.47
        # Conservative even at opposite ends of the island.
        foliage = min(p[2] for p in canopy)-T["plotHeights"][1]-.425
        assert foliage>4.8
        print("Tier",tier,"axis offsets (display / OSM)",offsets,"bed and top",under,over,
              "foliage above highest plot grade + road lift",round(foliage,3))


def build():
    active()
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    kit.active = active
    kit.TITLE,kit.ANGLE = PLAN["title"],0
    kit.LAT,kit.LON = PLAN["projection"]["anchorLatLon"]
    kit.BLEND,kit.GLB = Path(__file__).with_suffix(".blend"),Path(__file__).with_suffix(".glb")
    kit.PALETTE,kit.GROUPS = PALETTE,FINISHES
    kit.CREDIT = " ".join((PLAN["credit"],T["credit"],T["disclaimer"],"See ecuadoroeste.plan.json."))
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = D["estimate"]
    scene["BaseMetres"] = BASE
    scene["Origin"] = f"{X}, {Z} | {BASE} m EGM2008 | X east | Y north | Z up"
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {label}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (22,-12,7),56
    island()
    hedges()
    for n,p in enumerate(D["palms"],1):
        palm(n,p)
    assert all(c.objects and all(o.data.polygons for o in c.objects) for c in kit.COLS.values())
    kit.save_reopen()
    tris = list(kit.geometry())
    counts,bounds = [],[]
    for tier in range(3):
        axes = list(zip(*(p for tri,_,_,lod in tris if lod<=tier for p in tri)))
        counts.append(len(axes[0])//3)
        bounds.append([[round(min(v),5),round(max(v),5)] for v in axes])
    audit(tris)
    assert counts[0]<counts[1]<counts[2] and all(a<b for a,b in zip(counts,(5500,11500,23500)))
    assert bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2]==[0,D["heightM"]]
    kit.export(tris)
    active()
    print("PLACEMENT",json.dumps(dict(id=PLAN["id"],x=X,z=Z,groundM=BASE,heightM=D["heightM"],
                                      triangles=counts,bounds=bounds[0])))


if __name__=="__main__":
    build()
