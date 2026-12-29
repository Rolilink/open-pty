"""C1 · w300746748. Original additions CC0 1.0, sources in crucebalboa.plan.json."""
import hashlib
import json
import os
import subprocess
from math import ceil, cos, dist, floor, pi, sin, tau
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SITE = "crucebalboa"


def active():
    local = REPO/".cache/PAUSE"
    for p in (local, Path(os.getenv("OPEN_PTY_PAUSE", local))):
        if p.exists() or p.is_symlink():
            raise SystemExit("Project pause")


active()
import point as kit
from point import Part, mix

PLAN = json.loads((HERE/f"{SITE}.plan.json").read_text())
X, Z = PLAN["base"]
F = PLAN["features"]
NAMES = ("Paso interior", "Paso costero", "Refugio", "Giro hacia la cinta",
         "Juntas y baldosas", "Postes y viseras", "Pulsadores y ópticas")
PALETTE = {
    "Marfil": ("Paint","fff4d7"), "Sal": ("Concrete","ede6d6"),
    "Arena": ("Concrete","d6c9b5"), "Cal": ("Concrete","e1dacc"),
    "Sombra": ("Concrete","988f82"), "Junta": ("Concrete","766f67"),
    "Arcilla": ("Concrete","ba7051"), "Borde": ("Concrete","b5aa98"),
    "Ocre": ("Concrete","e0a24d"), "Relieve": ("Concrete","ffcf79"),
    "Mar": ("Paint","227670"), "Ámbar": ("Paint","ffb439"),
    "Grafito": ("Metal","263a40"), "Acero": ("Metal","637678"),
    "Níquel": ("Metal","bfd0cd"), "Bronce": ("Metal","bd8140"),
    "Interior": ("Metal","14252a"), "Granate": ("Glass","702f32"),
    "Jade": ("Glass","19524e"), "Reflejo": ("Glass","96beba"),
}


def local(p):
    return p[0]-X, Z-p[1]


def unit(a,b):
    return tuple((y-x)/dist(a,b) for x,y in zip(a,b))


def move(p,d,s):
    return p[0]+s*d[0], p[1]+s*d[1]


def along(p,a,d):
    return (p[0]-a[0])*d[0]+(p[1]-a[1])*d[1]


def left(d):
    return -d[1],d[0]


def intersection(a,b,p,n,value=0):
    return mix(a,b,(value-along(a,p,n))/along(b,a,n))


P = list(map(local,F["w300746748"]["p"]))


def terrain():
    data = (REPO/"public/relief/heights.bin").read_bytes()
    assert hashlib.sha256(data).hexdigest() == PLAN["terrain"]["releasedGridSha256"]
    g = json.loads(subprocess.check_output(["node","scripts/cinta_ground.mjs"],cwd=REPO))

    def grade(p):
        u,v = (X+p[0]-g["west"])/g["step"], (Z-p[1]-g["north"])/g["step"]
        i,j = floor(u),floor(v)
        a,b = u-i,v-j
        top,bot = g["heights"][j:j+2]
        return (top[i]*(1-a-b)+top[i+1]*a+bot[i]*b if a+b<=1 else
                bot[i+1]*(a+b-1)+bot[i]*(1-a)+top[i+1]*(1-b))
    return grade


class Avenue:
    """Centimetre road axes and dense Batch.street triangles. v positive inland."""
    def __init__(self,key,width,index):
        self.a,b = [local(tuple(round(c,2) for c in p)) for p in F[key]["p"]]
        self.axis = unit(self.a,b)
        self.inland = self.axis[1],-self.axis[0]
        self.n = -self.axis[0],-self.axis[1]
        self.length = dist(self.a,b)
        self.count = ceil(self.length/3)
        self.width,self.index = width,index
        self.lift = .32+.015*width

    def v(self,p):
        return along(p,self.a,self.inland)

    def at(self,v):
        i = self.index
        j = i-1 if v>self.v(P[i]) else i+1
        return intersection(P[i],P[j],self.a,self.inland,v)

    def height(self,p):
        # Same diagonal as the viewer, from high v to low v with increasing u.
        u = along(p,self.a,self.axis)
        step = self.length/self.count
        bands = ceil(self.width/3)
        span = self.width/bands
        t = (.5-self.v(p)/self.width)*bands
        i,j = floor(u/step),min(bands-1,max(0,floor(t)))
        a,b = u/step-i,t-j

        def sample(k,l):
            q = move(self.a,self.axis,(i+k)*step)
            return grade(move(q,self.inland,self.width/2-(j+l)*span))

        h = sample(0,0)*(1-max(a,b))+sample(1,1)*min(a,b)
        return self.lift+h+(sample(1,0)*(a-b) if a>b else sample(0,1)*(b-a))

    def paint(self):
        bars = Part(self.index,"Marfil | n"+str(F["w300746748"]["nodes"][self.index]))
        per_lane = 3 if self.width==10 else 4
        pitch = self.width/(3*per_lane)
        for k in range(3*per_lane):
            v = self.width/2-(k+.5)*pitch
            # Separate the two half-bars at the mapped change of bearing.
            cuts = [v+.26*pitch,v-.26*pitch]
            bend = self.v(P[self.index])
            if cuts[1]+.03 < bend < cuts[0]-.03:
                cuts.insert(1,bend)
            for x,y in zip(cuts,cuts[1:]):
                for i in range(5):
                    pts = []
                    for r,s in ((x,i),(y,i),(y,i+1),(x,i+1)):
                        q = move(self.at(r),self.n,(s-2.5)*.48)
                        assert min(abs(self.v(q)-d*self.width/6) for d in (-1,1))>.23
                        pts.append((*q,self.height(q)+.024))
                    bars.face("Marfil",*pts)
        bars.finish()


def row(p,n,half,lift,crown=0,level=None):
    # Facing the bridge, course order is right to left.
    out = []
    for v in (-half,.15-half,.23-half,0,half-.23,half-.15,half):
        q = move(p,n,v)
        h = level(q) if level else grade(q)+lift-crown*abs(v)
        out.append((*q,h))
    return out


def patch(part,mat,a,b,u,v,w,t,h):
    # Bilinear patch on a narrow strip of a panel, ordered in travel direction.
    def pt(s,f):
        p = mix(mix(a[0],b[0],s),mix(a[1],b[1],s),f)
        return (*p[:2],p[2]+h)
    part.face(mat,pt(u,w),pt(v,w),pt(v,t),pt(u,t))


def paving(group,label,rows,warnings=(),drains=()):
    body = Part(group,label)
    joints = Part(5,"Mid "+label+" | juntas")
    studs = Part(5,"Near "+label+" | botones de relieve") if warnings else None
    slots = Part(5,"Near "+label+" | ranuras") if drains else None
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        tone = ("Cal","Arena","Cal","Sal","Cal")[j%5]
        if j in warnings:
            tone = "Ocre"
        for i,mat in enumerate(("Sal","Arcilla",tone,tone,"Arcilla","Sal")):
            s,t = a[i:i+2],b[i:i+2]
            body.face(mat,s[0],t[0],t[1],s[1])
            if j and i in (2,3):
                patch(joints,"Junta",s,t,0,.032/dist(s[0],t[0]),0,1,.013)
            if i in (2,3) and j in warnings:
                for k in range(6):
                    for f in (.31,.70):
                        p = mix(mix(*s,(k+.5)/6),mix(*t,(k+.5)/6),f)
                        rings = [[(p[0]+r*cos(m*tau/8),p[1]+r*sin(m*tau/8),p[2]+h)
                                  for m in range(8)] for r,h in ((.038,-.003),(.029,.009))]
                        join(studs,"Ocre",*rings)
                        studs.face("Relieve",*rings[1])
            if j in drains and i==0:
                patch(joints,"Acero",s,t,.30,.70,.08,.92,.013)
                for k in range(9):
                    u = .32+k*.043
                    patch(slots,"Interior",s,t,u,u+.021,.21,.79,.019)
        for u,v in ((a[0],b[0]),(b[-1],a[-1])):
            def low(pt):
                return (*pt[:2],grade(pt)-.035)
            body.face("Sombra",low(u),low(v),v,u)
    for part in (body,joints,studs,slots):
        if part and part.faces:
            part.finish()


def miter(i):
    u,v = unit(P[i-1],P[i]),unit(P[i],P[i+1])
    k = 1+u[0]*v[0]+u[1]*v[1]
    return left(((u[0]+v[0])/k,(u[1]+v[1])/k))


def approaches(a,b):
    # Narrow threshold only between the existing lowered return and asphalt.
    lip = a.at(5.21)
    def curb(p):
        return grade(p)+.477
    # balboaoeste clamps its lowering factor on the 5.21 m lip.
    paving(1,"Encuentro con Calle 25",[row(lip,a.n,1.22,0,level=curb),
           row(a.at(5),a.n,1.22,0,level=a.height)])
    p,q = a.at(-5),b.at(6.5)
    tree = local(F["n6553414863"]["p"])
    rows = []
    for t,w in ((0,1.18),(.06,1.31),(.18,1.45),(.27,1.51),(.5,1.51),
                (.73,1.51),(.82,1.45),(.94,1.31),(1,1.18)):
        h = a.height if t==0 else b.height if t==1 else None
        rows.append(row(mix(p,q,t),mix(a.n,b.n,t),w,.47+.045*t+.046*sin(pi*t),
                        .011*sin(pi*t),h))
    assert min(dist(tree,r[-1][:2]) for r in rows) > .85
    paving(3,"Isleta central",rows,(1,6))
    # Curbside posts flank the path, with controls turned towards the landing.
    d = unit(p,q)
    signal(1,move(a.at(5.83),a.n,-1.51),unit(P[0],P[1]),a.n,.515)
    signal(2,move(mix(p,q,.28),a.n,-1.19),unit(q,p),a.n,.50)
    signal(3,move(mix(p,q,.72),b.n,-1.19),d,b.n,.53)
    p = b.at(-6.5)
    signal(4,move(move(p,b.inland,-.88),b.n,-1.055),b.inland,b.n,.50)
    rows = [row(p,b.n,1.18,0,level=b.height)]
    for s,w in ((.15,1.24),(.63,1.29),(.98,1.29)):
        rows.append(row(move(p,unit(p,P[3]),s),b.n,w,.515-.029*s,.009))
    rows.append(row(P[3],miter(3),1,.455,.012))
    for i in range(3,7):
        count = ceil(dist(P[i],P[i+1])/1.52)
        for k in range(1,count+1):
            t = k/count
            axis = miter(i+1) if k==count else left(unit(P[i],P[i+1]))
            rows.append(row(mix(P[i],P[i+1],t),axis,1,
                            .35+(.105*max(0,1-2*t) if i==3 else 0),.015))
    # The existing deck carries the final metre to n3048489172. Intersect
    # each course with its actual outside edge and interpolate its crossfall.
    ends = PLAN["design"]["bridgeEdgeXZHeight"]
    u,v = [local(e) for e in ends]
    norm = left(unit(u,v))
    n = left(unit(P[7],P[8]))
    last = []
    for i in range(1,4):
        rows.append(row(mix(P[7],P[8],i/5),n,1,.35,.015))
    for r in rows[-1]:
        off = along(r,P[8],n)
        edge = intersection(r[:2],move(P[8],n,off),u,norm)
        t = dist(edge,u)/dist(v,u)
        assert t<1 and abs(dist(edge,u)+dist(edge,v)-dist(u,v))<1e-6
        last.append((*edge,ends[0][2]*(1-t)+ends[1][2]*t))
    assert abs(grade(P[-1])+.35-4.7316)<.001
    paving(4,"Baldosas del giro",rows+[last],(1,),(6,11,16,21))


def join(part,mat,a,b):
    for i in range(len(a)):
        part.face(mat,a[i-1],a[i],b[i],b[i-1])


def cap(part,mat,loop):
    # A fan avoids thin ears when circular caps are rounded to centimetres.
    center = tuple(sum(c)/len(loop) for c in zip(*loop))
    for i in range(len(loop)):
        part.face(mat,center,loop[i-1],loop[i])


def signal(index,p,facing,button,lift):
    name = f"{index:02} | "
    pole = Part(6,name+"Columna y cabezal")
    trim = Part(6,"Mid "+name+"Collarines y viseras")
    bolts = Part(6,"Near "+name+"Anclajes y tapas")
    optics = Part(7,name+"Lentes y pulsador")
    rings = Part(7,"Mid "+name+"Aros y protector")
    fine = Part(7,"Near "+name+"Cristales y tornillería")
    z = grade(p)+lift

    def shaft(part,profile,sides=12,center=p):
        prev = None
        for h,r,mat in profile:
            loop = [(center[0]+r*cos(tau*k/sides),center[1]+r*sin(tau*k/sides),z+h)
                    for k in range(sides)]
            if prev:
                join(part,mat,prev,loop)
            else:
                cap(part,mat,loop[::-1])
            prev = loop
        cap(part,mat,loop)

    shaft(pole,[(-.09,.163,"Grafito"),(.07,.163,"Acero"),(.103,.112,"Grafito"),
                (.31,.112,"Grafito"),(.375,.072,"Acero"),(2.84,.072,"Mar"),
                (2.865,.052,"Níquel")])
    for h,col in ((.41,"Ámbar"),(.49,"Níquel"),(1.94,"Níquel"),(2.75,"Ámbar")):
        shaft(trim,[(h,.079,col),(h+.042,.079,col)])
    for i in range(6):
        a = tau*i/6
        shaft(bolts,[(.063,.014,"Interior"),(.094,.014,"Níquel")],6,
              move(p,(cos(a),sin(a)),.137))

    def point(axis,h,x,y):
        return (*move(move(p,axis,x),left(axis),y),z+h)

    def faceplate(part,d,h,profile,w,b,r):
        # Rounded die-cast housings, axis outward, y transverse.
        old = None
        for x,bevel,mat in profile:
            loop = []
            for k,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for i in range(3):
                    a = (k+i/2)*pi/2
                    loop.append(point(d,h+v*(b-r)+(r-bevel)*sin(a),x,
                                      u*(w-r)+(r-bevel)*cos(a)))
            if old:
                join(part,mat,old,loop)
            else:
                cap(part,mat,loop[::-1])
            old = loop
        cap(part,mat,loop)

    def disk(part,axis,h,x,r,mat,y=0,sides=16,depth=0):
        def circle(s):
            return [point(axis,h+r*sin(i*tau/sides),s,y+r*cos(i*tau/sides))
                    for i in range(sides)]
        face = circle(x)
        if depth:
            join(part,"Interior",circle(x-depth),face)
        cap(part,mat,face)

    def bezel(part,axis,h,x,r,inner,depth,color,count=20):
        def circle(s,rad):
            return [point(axis,h+rad*sin(i*tau/count),s,rad*cos(i*tau/count))
                    for i in range(count)]
        rim = circle(x+depth,r)
        join(part,color,circle(x,r),rim)
        join(part,color,rim,circle(x+depth,inner))
        join(part,"Interior",circle(x+depth,inner),circle(x,inner))

    faceplate(pole,facing,2.365,[(.045,.018,"Acero"),(.072,0,"Acero"),
              (.238,0,"Grafito"),(.256,.018,"Interior")],.19,.34,.05)
    for h,color in ((2.217,"Jade"),(2.513,"Granate")):
        disk(optics,facing,h,.268,.107,color,depth=.024)
        bezel(rings,facing,h,.254,.131,.103,.026,"Acero")
        bezel(fine,facing,h,.266,.099,.09,.008,"Interior")
        # Open projecting half-hood with a tapered lip and a dark underside.
        def section(t):
            a = pi*t/12
            def at(x,r):
                return point(facing,h+r*sin(a),x,r*cos(a))
            reach = .32+.106*sin(a)
            return [at(.251,.141),at(reach,.141),at(reach,.124),at(.251,.124)]
        for i in range(12):
            s,t = section(i),section(i+1)
            for j,mat in enumerate(("Grafito","Acero","Interior")):
                trim.face(mat,s[j],t[j],t[j+1],s[j+1])
            if i==0:
                trim.face("Grafito",*s)
            if i==11:
                trim.face("Grafito",*reversed(t))
        for k in range(7):
            disk(fine,facing,h+.06*sin(.65+.19*k),.272,.0055,"Reflejo",
                 .06*cos(.65+.19*k),8)
    for side in (-1,1):
        for h in (2.079,2.651):
            disk(fine,facing,h,.26,.009,"Níquel",side*.139,8)
    # Each request pad points across its verge into the clear waiting area.
    faceplate(optics,button,1.04,[(.044,.016,"Grafito"),(.074,0,"Grafito"),
              (.152,0,"Ámbar"),(.171,.015,"Ámbar")],.109,.174,.038)
    disk(optics,button,1.04,.183,.066,"Interior",depth=.024)
    bezel(rings,button,1.04,.169,.077,.060,.026,"Bronce",16)
    bezel(fine,button,1.04,.181,.049,.039,.022,"Acero")
    disk(rings,button,1.04,.201,.043,"Níquel",depth=.022)
    for h in (.925,1.155):
        for y in (-.055,.055):
            disk(fine,button,h,.175,.008,"Acero",y,8)
    for part in (pole,trim,bolts,optics,rings,fine):
        part.finish()


def check(tris):
    counts,bounds = [],[]
    for tier,limit in enumerate((4800,8800,15900)):
        faces = [(pts,group) for pts,group,_,level in tris if level<=tier]
        assert set(mat for _,mat in faces)==set(kit.GROUPS)
        coords = list(zip(*(p for face,_ in faces for p in face)))
        bounds.append([(min(c),max(c)) for c in coords])
        seen = set()
        for face,_ in faces:
            # Check the actual centimetre precision of the two viewer bakes.
            a,b,c = [tuple(round(x*100) for x in p) if tier<2 else p for p in face]
            key = tuple(sorted((a,b,c)))
            assert key not in seen, (tier,key)
            seen.add(key)
            u,v = [[x-y for x,y in zip(p,a)] for p in (b,c)]
            normal = [u[i-1]*v[i]-u[i]*v[i-1] for i in range(3)]
            assert sum(n*n for n in normal)>0,(tier,face)
        counts.append(len(faces))
        assert counts[-1]<=limit,counts
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2][0]==0
    assert counts[0]<counts[1]<counts[2]
    return counts,bounds[0]


def build():
    global grade
    active()
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    grade = terrain()
    for pt,sample in zip(P,PLAN["terrain"]["pathGroundM"],strict=True):
        assert abs(grade(pt)-sample)<.0001, "Review viewer terrain"
    kit.TITLE = PLAN["title"]
    kit.BLEND,kit.GLB = HERE/(SITE+".blend"),HERE/(SITE+".glb")
    kit.LAT,kit.LON = PLAN["projection"]["anchorLatLon"]
    kit.ANGLE,kit.PALETTE = 0,PALETTE
    kit.CREDIT = (PLAN["credit"]+" "+PLAN["terrain"]["credit"]+
                  " Original additions CC0 1.0. Estimates and notices in crucebalboa.plan.json.")
    active()
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = "w300746748 v2 | estimated grades, markings, static signals and buttons"
    for i,name in enumerate(NAMES,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,1),52
    a,b = Avenue("w265170931",10,1),Avenue("w82306606",13,2)
    a.paint()
    b.paint()
    approaches(a,b)
    base = min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for v in obj.data.vertices:
            v.co.z -= base
        obj.data.update()
    scene["BaseMetres"] = base
    scene["Origin"] = f"{base:.6f} m EGM2008 | X east | Y north | Z up"
    active()
    kit.save_reopen()
    assert all(col.objects for col in kit.bpy.data.collections)
    tris = list(kit.geometry())
    counts,((w,e),(s,n),(_,height)) = check(tris)
    print("PLACEMENT",json.dumps(dict(id=SITE,base=[X,Z],groundM=base,heightM=height,
          bounds=[X+w,Z-n,X+e,Z-s],triangles=counts)))
    active()
    kit.export(tris)
    active()


if __name__=="__main__":
    build()
