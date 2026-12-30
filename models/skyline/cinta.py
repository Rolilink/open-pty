"""Shared Blender host for Calidonia's five waterfront scenes.

Plan © OpenStreetMap contributors, ODbL 1.0. Elevation from the processed
Copernicus WorldDEM-30 grid. See cinta.md and SOURCES.md for notices.
"""
from bisect import bisect_right
from math import atan2, ceil, cos, dist, floor, hypot, pi, radians, sin, tau
from pathlib import Path
from types import SimpleNamespace
import importlib.util
import json
import random
import subprocess

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
PLAN = json.loads((ROOT/"cinta.plan.json").read_text(encoding="utf-8"))


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT/(name+".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


kit = module("point")
Part = kit.Part
PAINT = {
    "Flagstone": ("Concrete","e3d5b9"), "Brick": ("Concrete","bf886c"),
    "Meadow": ("Paint","82b370"), "Garden": ("Paint","73ad70"),
    "Mint": ("Paint","87b97b"), "Fern": ("Paint","528643"),
    "Hibiscus": ("Paint","ce463e"), "Petal": ("Paint","ffd598"),
    "Clay": ("Concrete","c86a50"), "Chalk": ("Paint","fff5d7"),
    "Path": ("Concrete","e6d7b9"), "Court": ("Paint","28898b"),
    "Key": ("Paint","e69262"), "Grass": ("Paint","76a862"),
    "Turf": ("Paint","62975e"), "Infield": ("Concrete","cf9868"),
    "Lime": ("Paint","9dc259"), "Frond": ("Paint","53894c"),
    "Shade": ("Paint","226552"), "Leaf": ("Paint","367748"),
    "Bark": ("Concrete","745141"), "Screen": ("Metal","286662"),
    "Iron": ("Metal","445760"), "Rain": ("Glass","5389a3"),
    "Beam": ("Concrete","a5b4b5"), "Plaster": ("Concrete","f1e8d1"),
    "Cap": ("Metal","418788"), "Seat": ("Concrete","f5edd9"),
    "Ochre": ("Paint","edac3c"), "Sand": ("Concrete","e5c588"),
    "Lagoon": ("Paint","3183ae"), "Red": ("Paint","c65336"),
    "Walk": ("Concrete","e0be94"), "Cycle": ("Paint","318d80"),
    "Paver": ("Concrete","ba765a"), "Cut": ("Concrete","a3927e"),
    "Curb": ("Concrete","e6e4d3"), "Timber": ("Concrete","a16b46"),
    "Louvre": ("Metal","79abb0"), "Recess": ("Glass","284a5a"),
    "Olive": ("Paint","729743"), "Mango": ("Paint","407a43"),
    "Moss": ("Paint","56883f"), "Bough": ("Concrete","896348"),
    "Waterline": ("Concrete","5c7778"), "Block": ("Concrete","9daaa7"),
    "Break": ("Concrete","7b8e8d"), "Stone": ("Concrete","bdc1b5"),
    "Tile": ("Concrete","bc5637"), "Roof": ("Metal","4d737c")
}


def shift(a, v, s=1):
    return a[0]+s*v[0], a[1]+s*v[1]


def unit(a, b):
    r = dist(a, b)
    return (b[0]-a[0])/r, (b[1]-a[1])/r


def left(v):
    return -v[1], v[0]


def direction(angle):
    return cos(angle), sin(angle)


def blend(a, b, t):
    return tuple(u+(v-u)*t for u, v in zip(a, b))


def disk(p, r, n=8, phase=0):
    return [shift(p, direction(phase+i*tau/n), r) for i in range(n)]


def positive(ring):
    signed = sum(p[0]*q[1]-q[0]*p[1] for _, (p, q) in kit.edges(ring))
    return ring if signed > 0 else ring[::-1]


def bar(part, material, a, b, width, low, high, cap=None):
    v = left(unit(a,b))
    part.prism(material, [shift(a,v,-width/2), shift(b,v,-width/2),
                          shift(b,v,width/2), shift(a,v,width/2)], low, high, cap)


def taper(part, material, a, b, r, s, n=6):
    """Square or polygonal tapered mast, including tilted trunks."""
    lo, hi = disk(a[:2],r,n), disk(b[:2],s,n)
    for i in range(n):
        part.face(material, (*lo[i-1],a[2]), (*lo[i],a[2]),
                  (*hi[i],b[2]), (*hi[i-1],b[2]))
    part.face(material, *((*p,b[2]) for p in hi))


class Spine:
    def __init__(self, points):
        self.p = [points[0]]
        self.d = [0.]
        for p in points[1:]:
            seg = dist(p,self.p[-1])
            if seg > .001:
                self.d.append(self.d[-1]+seg)
                self.p.append(p)
        self.length = self.d[-1]

    def at(self, d):
        if d <= 0:
            return self.p[0]
        if d >= self.length:
            return self.p[-1]
        i = bisect_right(self.d, d)
        return blend(self.p[i-1], self.p[i], (d-self.d[i-1])/(self.d[i]-self.d[i-1]))

    def tangent(self, d, span=1):
        return unit(self.at(d-span), self.at(d+span))

    def project(self, p):
        def near(i):
            a, b = self.p[i-1], self.p[i]
            u = unit(a,b)
            d = (p[0]-a[0])*u[0]+(p[1]-a[1])*u[1]
            d = max(0,min(d,self.d[i]-self.d[i-1]))
            return dist(p,shift(a,u,d)), self.d[i-1]+d
        return min(near(i) for i in range(1,len(self.p)))[1]

    def between(self, start, end, spacing):
        knots = [start]+[d for d in self.d if start+.16<d<end-.16]+[end]
        yield start
        for a, b in zip(knots,knots[1:]):
            n = ceil((b-a)/spacing)
            for i in range(n):
                yield a+(b-a)*(i+1)/n


def environment(area):
    g = json.loads(subprocess.check_output(["node", "scripts/cinta_ground.mjs"], cwd=REPO))
    x, z = area["base"]
    def local(p):
        return p[0]-x, z-p[1]

    def way(num):
        q = PLAN["features"][f"w{num}"]["p"]
        return [local(p) for p in (q[:-1] if q[0]==q[-1] else q)]

    def node(num):
        return local(PLAN["features"][f"n{num}"]["p"])

    def ground(p):
        u = (x+p[0]-g["west"])/g["step"]
        v = (z-p[1]-g["north"])/g["step"]
        i, j = floor(u), floor(v)
        assert 0<=i<len(g["heights"][0])-1 and 0<=j<len(g["heights"])-1, (x+p[0],z-p[1])
        a,b = u-i,v-j
        row,nxt = g["heights"][j],g["heights"][j+1]
        return (row[i]*(1-a-b)+row[i+1]*a+nxt[i]*b if a+b<1
                else nxt[i+1]*(a+b-1)+nxt[i]*(1-a)+row[i+1]*(1-b))

    return SimpleNamespace(id=area["id"], area=area, way=way, node=node, ground=ground,
                           kit=kit, Part=Part, local=local)


def build(name):
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    if (REPO/".cache/PAUSE").exists():
        raise SystemExit("Paused")
    area = next(s for s in PLAN["areas"] if s["id"]==name)
    env = environment(area)
    x,z = area["base"]
    kit.LAT,kit.LON,kit.ANGLE = 8.97-z/110601,-79.52+x/109967,0
    kit.BLEND,kit.GLB = ROOT/(name+".blend"),ROOT/(name+".glb")
    kit.TITLE = area["title"]
    kit.CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. Grade from Copernicus GLO-30. See cinta.md."
    kit.PALETTE = PAINT
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Survey"] = "City grid. Heights, fittings, pier positions and planting infill are estimates."
    for i,label in enumerate(("Promenade","Footbridge","Sports","Playgrounds",
                              "Civic structures","Furniture","Coast and canopy"),1):
        kit.COLS[i].name=f"{i:02} {label}"
    for screen in kit.bpy.data.screens:
        for zone in screen.areas:
            if zone.type=="VIEW_3D":
                v=zone.spaces.active.region_3d
                v.view_location,v.view_distance=(0,0,3),395
    if name=="cintamirador":
        module("cinta_overlook").build(env)
    else:
        promenade(env)
        module("cinta_bridges").build(env)
        module("cinta_games").build(env)
        if name=="cintabalboa":
            module("cinta_plazas").build(env)
            module("cinta_gardens").build(env)
    module("cinta_green").build(env)
    module("cinta_paths").build(env)
    module("cinta_structures").build(env)
    coast(env)
    furniture(env)
    trees(env)
    # All models use the lowest foundation point as the local origin.
    base = min(v.co.z for obj in scene.objects for v in obj.data.vertices)
    for obj in scene.objects:
        for v in obj.data.vertices:
            v.co.z -= base
        obj.data.update()
    scene["Origin"] = f"{base:.5f} m EGM2008 | X east | Y north | Z up"
    scene["BaseMetres"] = base
    kit.save_reopen()
    mesh = list(kit.geometry())
    counts = []
    for level in range(3):
        pts = [p for tri,_,_,lod in mesh if lod<=level for p in tri]
        counts.append(len(pts)//3)
        print(name, "LOD", level, counts[-1], min(p[2] for p in pts), max(p[2] for p in pts))
    print("PLACEMENT", json.dumps(dict(id=name,groundM=round(base,5),
          heightM=round(max(p[2] for p in pts),5),triangles=counts)))
    kit.export(mesh)



def promenade(e):
    """Follow both mapped paths, joining their interfaces without cracks.

    The mapped footway runs in reverse. Directions here increase southward.
    The left side of travel is towards the bay in this sector. The ending
    paths share one OSM node and a short unmarked paving apron.
    """
    cycle = Spine(e.way(499546982))
    walk = Spine(e.way(147097595)[::-1])
    begin,end = e.area["range"]
    length = cycle.length
    paving = Part(1,"Promenade · footway w147097595 and asphalt w499546982")
    curb = Part(1,"Mid Promenade · curb returns and border")
    paint = Part(1,"Near Cycle strip · dashes and paving joints")
    along = Part(1,"Mid Asphalt edge and pale separator")

    def station(d):
        p = cycle.at(d)
        q = walk.at(walk.project(p))
        seam = abs(d-PLAN["areas"][0]["range"][0])<.002
        if seam:
            # Use the actual cut as the first cross-section. Its angle
            # differs slightly from the tangent of the cycling axis.
            q=e.local(PLAN["clip"]["walkTo"])
        n = unit(q,p) if seam else left(cycle.tangent(d,2.4))
        separation = max(0,(p[0]-q[0])*n[0]+(p[1]-q[1])*n[1])
        # Keep a two-metre strip on either side of the median. The
        # contrasting median broadens between the diverging mapped axes.
        centre = blend(p,q,.5)
        if seam:
            centre = shift(centre,left(n),.026)  # overlap the tile apron
        gap = max(.065,separation-2.04)
        half = 2.06+gap/2
        off = [-half,-gap/2,gap/2,half]
        def v(offset,lift=0):
            u = shift(centre,n,offset)
            return (*u,e.ground(u)+.35+lift)
        return v,off

    last=None
    for d in cycle.between(begin,end,3.8):
        v,s=station(d)
        profile=[v(t) for t in s]
        pins=[v(s[0],-.34),v(s[3],-.34)]
        if last:
            prev,old,lower,pin = last
            for i,mat in enumerate(("Walk","Curb","Cycle" if d<length-5 else "Path")):
                paving.face(mat,old[i],profile[i],profile[i+1],old[i+1])
            curb.face("Cut",pin[0],pins[0],profile[0],old[0])
            curb.face("Cut",pins[1],pin[1],old[3],profile[3])
            if d<length-7:
                for a,b in [(0,.11),(2,.073),(3,-.095)]:
                    lo,hi=sorted((0,b))
                    along.face("Chalk",prev(lower[a]+lo,.022),v(s[a]+lo,.022),
                               v(s[a]+hi,.022),prev(lower[a]+hi,.022))
                if d<length-19 and int((d-begin)/5)%2==0:
                    near,far=(lower[2]+lower[3])/2,(s[2]+s[3])/2
                    t = .54
                    a,b=-.046,.046
                    p0,p1=prev(near+a,.029),prev(near+b,.029)
                    paint.face("Chalk",p0,blend(p0,v(far+a,.029),t),
                               blend(p1,v(far+b,.029),t),p1)
                # Paving bands are a visual estimate, placed only on footways.
                if int(d/5)!=int(prev.distance/5):
                    a,b=lower[0]+.13,lower[1]-.045
                    c,f=s[0]+.13,s[1]-.045
                    t=max(.28,1-.065/max(.1,d-prev.distance))
                    paint.face("Cut",blend(prev(a,.016),v(c,.016),t),v(c,.016),
                               v(f,.016),blend(prev(b,.016),v(f,.016),t))
        v.distance=d
        last=v,profile,s,pins
    for part in (paving,curb,along,paint):
        part.finish()



def coast(e):
    """A continuous coping with an exposed face down to the sea plane.

    The numerical height field continues across the bay. The clipped land
    mesh stops at w834011716 and the water plane is at −1.4 m. Only the
    narrow sea side of this strip extends through that virtual field.
    """
    if not e.area.get("shore"):
        return
    key=e.area.get("shoreRef",834011716)
    line=Spine(e.way(key))
    lo,hi=sorted(e.area["shore"])
    base=Part(7,f"Rompe Olas w{key} · shore to water")
    blocks=Part(7,"Mid Breakwater · staggered upper stones")
    toe=Part(7,"Near Breakwater · sloped rubble and tide mark")
    rng=random.Random(int(lo*31))
    def section(d):
        p=line.at(d)
        # The coast is digitised northwards with land to the left.
        n=left(line.tangent(d,3.2))
        h=e.ground(p)
        def point(off,y):
            return (*shift(p,n,-off),y)
        return [point(-.65,h-.25),point(-.61,h+.37),
                point(.08,h+.37),point(.22,h+.04),
                point(1.8,-.91),point(2.83,-1.58)]
    last=None
    for d in line.between(lo,hi,5.5):
        row=section(d)
        if last:
            for k,mat in enumerate(("Break","Stone","Block","Break","Waterline")):
                base.face(mat,last[k],last[k+1],row[k+1],row[k])
        last=row

    def stone(part,pos,width,length,h,low,mat):
        u=direction(rng.random()*tau)
        v=left(u)
        ring=[shift(shift(pos,u,x*width),v,y*length) for x,y in
              [(-.45,-.48),(.38,-.55),(.57,.36),(-.39,.48)]]
        cap=[(*blend(pos,b,.82),h+rng.uniform(-.18,.15)) for b in ring]
        for i,q in enumerate(ring):
            part.face(mat,(*ring[i-1],low),(*q,low),cap[i],cap[i-1])
        part.face(mat,*cap)

    for sub,off,step in [(blocks,.81,1.75),(toe,1.84,1.32)]:
        d=lo+.6
        while d<hi-.5:
            p=line.at(d)
            q=shift(p,left(line.tangent(d,2.8)),-off-rng.uniform(-.17,.17))
            h=e.ground(p)
            if sub is blocks:
                stone(sub,q,rng.uniform(1.1,1.7),rng.uniform(1.45,2.04),
                      h*.85+rng.uniform(-.09,.23),-1.51,
                      rng.choice(("Block","Break","Stone","Cut","Break")))
            else:
                stone(sub,q,rng.uniform(.8,1.55),rng.uniform(1.03,1.65),
                      .22*h+rng.uniform(-.94,-.32),-1.56,
                      rng.choice(("Block","Break","Break","Waterline")))
            d+=step*rng.uniform(.9,1.22)
    for part in (base,blocks,toe):
        part.finish()


def furniture(e):
    benches=Part(6,"Mid Seats at mapped nodes")
    trim=Part(6,"Near Seat slats and back rails")
    for ref,deg,*setback in e.area["seats"]:
        u=direction(radians(deg))
        v=left(u)
        # Retain the map node, setting one bench back from the road edge.
        p=shift(e.node(int(ref[1:])),v,-setback[0] if setback else 0)
        h=e.ground(p)+.35
        def at(a,b):
            return shift(shift(p,u,a),v,b)
        bar(benches,"Curb",at(-1.11,0),at(1.11,0),1.13,h-.53,h+.015)
        for a in (-.65,.65):
            bar(benches,"Beam",at(a,-.22),at(a,.19),.15,h-.075,h+.415)
            bar(trim,"Screen",at(a,-.26),at(a,-.16),.07,h+.36,h+.88)
            bar(trim,"Iron",at(a,-.2),at(a,.21),.052,h+.64,h+.684)
            bar(trim,"Iron",at(a,.17),at(a,.23),.045,h+.42,h+.675)
        bar(benches,"Seat",at(-.92,0),at(.92,0),.48,h+.40,h+.48)
        for height in (.578,.748):
            bar(trim,"Timber",at(-.89,-.15),at(.89,-.15),.08,h+height,h+height+.12)
    for part in (benches,trim):
        part.finish()
    if e.area["lamps"]:
        pole=Part(6,"Mid Walk lighting · estimated centres")
        lamps=Part(6,"Near Twin arms and shaded luminaires")
        for x,z,angle in e.area["lamps"]:
            p=e.local((x,z))
            h=e.ground(p)
            u=direction(radians(angle))
            taper(pole,"Iron",(*p,h-.13),(*p,h+5.45),.102,.06,6)
            taper(lamps,"Screen",(*p,h),(*p,h+.62),.187,.135)
            for side in (1,-1):
                q=shift(p,u,side*.96)
                taper(lamps,"Beam",(*p,h+4.69),(*q,h+5.68),.064,.055,5)
                bar(lamps,"Rain",shift(q,u,-.26),shift(q,u,.26),.28,h+5.52,h+5.645)
                bar(lamps,"Plaster",shift(q,u,-.285),shift(q,u,.285),.30,h+5.635,h+5.71)
        pole.finish()
        lamps.finish()
    if e.id=="cintanorte":
        fountain=Part(6,"Near Water point n12498798091")
        p=e.node(12498798091)
        h=e.ground(p)
        taper(fountain,"Iron",(*p,h-.19),(*p,h+.82),.16,.124)
        taper(fountain,"Beam",(*p,h+.8),(*p,h+.94),.12,.27,9)
        fountain.prism("Rain",disk(p,.21,9),h+.935,h+.951)
        fountain.finish()
        # OSM gives a location and dedication only. An unlettered marker,
        # deliberately without a portrait or a reproduction of any artwork.
        plaque=Part(5,"Mid Homenaje n14331656433 · location marker")
        p=e.node(14331656433)
        h=e.ground(p)
        plaque.prism("Stone",disk(p,1.38,10),h-.13,h+.31)
        plaque.prism("Plaster",disk(p,.55,4,pi/4),h+.29,h+1.73)
        plaque.prism("Iron",disk(p,.62,4,pi/4),h+1.73,h+1.83)
        plaque.finish()


def split_frond(part, b, d, tip, i):
    """Tapered outer leaflets, only on the seven longest southern fronds.

    Canopy form is an estimate. Baviere's Cinta Costera photograph
    (2017-03-19, CC BY-SA 2.0) shows narrow drooping tips. No species,
    individual tree positions or dimensions inferred. See cintasur.sources.json.
    """
    for edge,side in ((b,1),(d,-1)):
        # Root the strips on the actual linear rim, including the different
        # lengths of the two edges of the folded leaf.
        for j in range(4):
            t=.035+.205*j
            a,c=blend(edge,tip,t),blend(edge,tip,t+.143)
            delta=.18*(1-.54*t)
            end=blend(edge,tip,t+.246)
            # Sweep the tip forward and bend it outward and down.
            axis=unit(edge,tip)
            n=left(axis)
            x,y=shift(end,n,-side*delta)
            point=(x,y,end[2]-.11-.16*(1-t))
            front="Leaf" if (i+j)%3==0 else "Frond"
            if side<0:
                a,c=c,a
            part.face(front,a,point,c)


def trees(e):
    """OSM tree centres plus separately identified, estimated lawn planting."""
    canopy=Part(7,"Street trees · trunks and principal crowns")
    branch=Part(7,"Mid Branches, second crowns and palm fans")
    detail=Part(7,"Near Looser foliage, rachis and rings")
    for ref,x,z in e.area["trees"]:
        p=e.node(int(ref[1:])) if ref else e.local((x,z))
        h=e.ground(p)
        rng=random.Random(ref or f"{x}/{z}")
        angle=rng.random()*tau
        east=getattr(e,"extension",False)
        palm=rng.uniform(0,1)<(.64 if east else .42)
        tall=rng.uniform(5.9,9.45) if palm else rng.uniform(4.6,7.05)
        if east:tall+=1.67 if palm else .96
        q=shift(p,direction(angle),rng.uniform(.08,.88))
        taper(canopy,"Bark" if not palm else "Bough",(*p,h-.14),
              (*q,h+tall),.19 if palm else .25,.108 if palm else .165,5)
        if palm:
            # Folded leaves arch up then fall away on long outer whorls.
            for i in range(12):
                outer=i<7
                part=canopy if i<4 else branch if i<9 else detail
                u=direction(angle+tau*i*.381966)
                side=left(u)
                length=rng.uniform(2.45,3.48) if outer else rng.uniform(1.3,2.65)
                if east:length*=1.22
                drop=rng.uniform(.65,1.84) if outer else rng.uniform(-1.02,.26)
                mat=rng.choice(("Frond","Leaf","Moss") if outer else ("Olive","Frond","Lime"))
                def v(t,s):
                    radius=length*t
                    r=shift(shift(q,u,radius),side,s)
                    return (*r,h+tall-.065+sin(pi*t)*length*.285-t*drop-.37*abs(s))
                w=rng.uniform(.31,.52)
                a,b,c,d,f=v(0,0),v(.5,-w),v(.53,0),v(.53,w),v(1,0)
                if e.id=="cintasur" and outer:
                    split_frond(detail,b,d,f,i)
                for tri in ((a,b,c),(a,c,d),(b,f,c),(c,f,d)):
                    part.face(mat,*tri)
                if i<8:
                    # Lower surfaces are visible from the footpath.
                    mid=(*c[:2],c[2]-.11)
                    for tri in ((a,mid,b),(a,d,mid),(b,mid,f),(mid,d,f)):
                        part.face("Leaf" if i%3 else "Shade",*tri)
            for j in range(4):
                t=.69+j*.072
                a=blend(p,q,t)
                taper(detail,"Bark",(*a,h+t*tall),(*a,h+t*tall+.095),.158,.134,5)
        else:
            radius=rng.uniform(2.3,3.6)
            def crown(part,centre,layer,r,shade,phase,n):
                def pt(i,m,z):
                    u=direction(phase+tau*i/n)
                    a=shift(centre,u,r*m*rng.uniform(.82,1.13))
                    return (*a,layer+r*z+rng.uniform(-.23,.24))
                bottom=(*centre,layer-.58*r)
                top=(*shift(centre,direction(phase),.22*r),layer+.89*r)
                rim=[pt(i,1,-.036) for i in range(n)]
                upper=[pt(i+.25,.78,.50) for i in range(n)]
                for i in range(n):
                    part.face("Shade" if i%2==0 else "Leaf",bottom,rim[i],rim[i-1])
                    part.face(shade,rim[i-1],rim[i],upper[i],upper[i-1])
                    part.face("Moss" if i%3==0 else shade,upper[i-1],upper[i],top)
            c=h+tall+.33
            crown(canopy,q,c,radius,rng.choice(("Mango","Moss","Frond","Leaf")),angle,7)
            for i in range(3):
                a=angle+i*tau/3
                b=shift(q,direction(a),radius*rng.uniform(.55,.91))
                layer=c+rng.uniform(-.63,.45)
                taper(branch if i<2 else detail,"Bough",(*blend(p,q,.52),h+tall*.52),
                      (*b,layer),.124,.065,4)
                crown(branch if i<2 else detail,b,layer,radius*rng.uniform(.53,.69),
                      rng.choice(("Moss","Frond","Mango","Leaf")),a,5)
    for part in (canopy,branch,detail):
        part.finish()
