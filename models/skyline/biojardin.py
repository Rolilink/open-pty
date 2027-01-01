"""Amador. Trace each museum walk between the street and the garden.

Plan © OpenStreetMap contributors, ODbL 1.0. World elevations in metres.
The garden and entrance levels are reconstructions. See biojardin.md.
"""
# SPDX-License-Identifier: GPL-3.0-or-later
import json
from math import ceil, cos, dist, pi, sin, tau
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely import LineString, Point, Polygon, box, union_all, prepare
from cinta import Part, Spine, bar, blend, direction, disk, left, shift, taper, unit
from cinta_host import build
from cinta_east import terrain_patch
from concordia import tube
from omar import PALETTE, shape
from omarbosque import GREEN, SWATCH, crown, palm
from amador_avenue import PAINT, avenue, Road

PLAN = json.loads(Path(__file__).with_suffix(".plan.json").read_text())
GROUPS = ["Garden routes", "Access to gallery", "Planting and shade",
          "Avenida Amador", "Road markings and edges", "Street lighting and transport",
          "Promenade planting"]
COLORS = {**PALETTE, **GREEN, **PAINT,
          "Grit": ("Concrete", "cebfab"), "Slag": ("Concrete", "958877"),
          "Seam": ("Concrete", "a49782"), "Rose": ("Concrete", "b07661"),
          "Aggregate": ("Concrete", "d3c9bb"), "Formwork": ("Concrete", "bab7ad"),
          "Heel": ("Concrete", "a3a198"), "Satin": ("Metal", "a8b7b9"),
          "Sandstone": ("Concrete","e6d7bb"), "Basalt": ("Concrete", "576067"),
          "Tactile": ("Paint", "d9b269"), "Beacon": ("Glass", "fff0c2"),
          "Call": ("Paint", "cc5338"), "Bay": ("Paint","3b7193"),
          "Night": ("Glass", "3b626c"), "Ochre reed": ("Paint", "b8a951"),
          "Amber bed": ("Paint", "738644"), "Canna": ("Paint", "96ae54"),
          "Koi": ("Glass", "509389"), "Dune": ("Paint", "8fa968")}
# The landing is common to three independent paths, in absolute metres.
LANDING = 3.10
# Surface width, top material. Each full path replaces its survey ribbon.
ROUTES = {
    608734679: (2.16, "Sandstone"), 608734680: (2.22, "Aggregate"),
    1313553713: (2.36, "Aggregate"), 1313553715: (1.99, "Grit"),
    1313553716: (1.97, "Grit"), 1313553717: (1.77, "Grit"),
    1313553718: (1.82, "Grit"), 487831631: (2.04, "Path"),
    487831632: (2.12, "Path"), 487831633: (2.45, "Grit"),
    373567712: (2.59, "Rose"), 373567713: (2.25, "Grit"),
    1039351407: (3.36, "Aggregate"), 387009650: (5.15, "Aggregate"),
    1313553711: (4.62, "Aggregate")
}


def trace(e, key):
    return e.way("w"+str(key))


def walk_shapes(e):
    ways = [LineString(trace(e,k)).buffer(w/2+.31, quad_segs=3)
            for k,(w,_) in ROUTES.items()]
    other = [(k,1.43) for k in e.area["steps"]]
    other += [(k,5.3 if k in (661286087,661286088) else 2.15)
              for k in e.area["street"]]
    other += [(487831634,1.2), (74450868,2.4)]
    for k,r in other:
        ways.append(LineString(trace(e,k)).buffer(r,quad_segs=3))
    return union_all(ways)


def plaza_masks(e):
    buildings=union_all([shape(e,"w"+str(i)).buffer(.16)
                         for i in (74450873,580974586,1313553719)])
    walk=walk_shapes(e)
    pond=shape(e,"w1262131309")
    square=shape(e,"w1113724895")
    # The paved apron widens toward the inner curve of the drive. Stop at
    # the footway and keep the tree lawn on its eastern side.
    apron=Polygon([(7,67),(13,55),(24,45),(29,42),(27,36),
                   (21,32),(12,37),(6,51),(3,66)]).difference(buildings)
    hard=union_all((walk,buildings,apron,square,pond.buffer(.44)))
    garden=shape(e,"w687411132").difference(hard).buffer(0)
    return garden,buildings,walk,hard,pond,square,apron


def level(e,k,s,d,p):
    # Heights are relative to the sampled triangle, except for the three
    # absolute museum landings. Both corners share each terminal grade.
    ground=e.ground(p)
    base=ground+.122
    if k==608734679:
        return LANDING
    if k==608734680:
        # Start flush with the red path and cycle track. Carry their
        # crossfall across the full toe before flattening to the gallery.
        u=max(0,min(1,(d-1.37)/(s.length-1.37)))
        return max(base,(ground+.35)*(1-u)+LANDING*u)
    if k in (1313553715,1313553716,487831632):
        rise=min(1,d/s.length)
        return max(base,(e.ground(s.p[0])+.122)*(1-rise)+LANDING*rise)
    if k in (387009650,1313553711,373567712):
        # The drives share the asphalt rim but not its full grade. Lower
        # the apron over 1.8 m at the cut, then blend into the park.
        from_edge=Point(p).distance(e.inland_edge)
        lift=.35+.12*max(0,1-from_edge/1.8)
        outer=max(0,min(1,(from_edge-6.1)/6.8))
        return ground+lift*(1-outer)+.122*outer-(.019 if from_edge<.01 else 0)
    return base


def guardrail(rails,posts,L,R):
    for pts in (L,R):
        for a,b in zip(pts,pts[1:]):
            if dist(a,b)<.04:
                continue
            for dh,r in ((1.01,.035),(.58,.019),(.28,.017)):
                tube(rails,"Satin",(*a[:2],a[2]+dh),(*b[:2],b[2]+dh),r,4)
            for i in range(ceil(dist(a,b)/1.83)):
                x,y,z=blend(a,b,i/ceil(dist(a,b)/1.83))
                taper(posts,"Satin",(x,y,z-.034),(x,y,z+1.025),.028,.025,4)
        x,y,z=pts[-1]
        taper(posts,"Satin",(x,y,z-.034),(x,y,z+1.025),.028,.025,4)


def path(e,k,parts):
    road,edge,detail,rails,posts=parts
    s=Spine(trace(e,k))
    w,top=ROUTES[k]
    ramp=k in (608734679,608734680,1313553715,1313553716)
    drive=k in e.area["drives"]
    L,R=[],[]
    def pair(d):
        p=s.at(d)
        n=left(s.tangent(d,min(w*.49,.93)))
        def corner(sign):
            point=shift(p,n,sign*w/2)
            return (*point,level(e,k,s,d,point))
        return corner(1),corner(-1)
    spacing=1.1 if drive or k==373567712 else 2.42 if ramp else 4.8
    ds=list(s.between(0,s.length,spacing))
    if k==608734680:
        ds=sorted([*ds,1.37])
    for d in ds:
        l,r=pair(d)
        L.append(l)
        R.append(r)
    for i,(l,r,a,b) in enumerate(zip(L,R,L[1:],R[1:])):
        road.face(top,l,r,b,a)
        for start,end in ((a,l),(r,b)):
            # The angled wall is anchored independently of the elevated deck.
            low=lambda p:(*p[:2],e.ground(p[:2])-.084)
            wall=road if ramp else edge
            wall.face("Formwork" if ramp else "Heel",low(start),low(end),end,start)
        # Shallow panel grooves run across the surface. Use the original
        # quad so steep bends cannot push a seam outside the pavement.
        on_road=any(Point(pt[:2]).distance(e.inland_edge)<.12 for pt in (l,r,a,b))
        if i and not on_road and dist(l,a)>.23 and dist(r,b)>.23:
            f=lambda p:(*p[:2],p[2]+.008)
            width=.043/max(dist(l,a),dist(r,b))
            detail.face("Seam",f(l),f(r),f(blend(r,b,width)),f(blend(l,a,width)))
        if k==1039351407:
            for u,v in ((.54,.572),(.018,.039)):
                row=[blend(l,r,u),blend(l,r,v),blend(a,b,v),blend(a,b,u)]
                edge.face("Chalk",*[(*p[:2],p[2]+.012)for p in row])
        if drive and all(Point(pt[:2]).distance(e.inland_edge)>.16 for pt in (l,r,a,b)):
            # Paint only on the drive. Leave both apron entries unblocked.
            row=[blend(l,r,.036),blend(l,r,.066),blend(a,b,.066),blend(a,b,.036)]
            detail.face("Tactile",*[(*p[:2],p[2]+.012)for p in row])
        if ramp:
            for r0,r1 in ((a,l),(r,b)):
                if dist(r0,r1)<.09:continue
                for dh in (.29,.85,1.43,2.01):
                    if min(o[2]-e.ground(o[:2])for o in (r0,r1))>dh+.09:
                        tube(detail,"Heel",(*r0[:2],r0[2]-dh),(*r1[:2],r1[2]-dh),.011,4)
    if ramp:
        # Keep entry and exit clear for the turns. Skip a short flat lead.
        lo=1 if k!=608734679 else 0
        guardrail(rails,posts,L[lo:],R[lo:])
    return s


def stair(e,k,deck,treads,rails,posts):
    a,b=trace(e,k)
    if k==1313553714:
        a,b=b,a
    lo=e.ground(a)+.122
    h=LANDING-lo
    n=round(h/.162)
    assert .134<h/n<.194
    v=left(unit(a,b))
    width=2.16 if k==1313553714 else 2.62
    corners=lambda p,y:[(*shift(p,v,j*width/2),y)for j in (1,-1)]
    l,r=corners(a,lo)
    L,R=corners(b,LANDING)
    # Keep the continuous stair solid at all distances. Place the stepped
    # top slightly above the slope, with exposed nosing and a contrasting lip.
    deck.face("Formwork",l,r,R,L)
    for q,s in ((L,l),(r,R)):
        deck.face("Formwork",(*q[:2],e.ground(q[:2])-.08),
                  (*s[:2],e.ground(s[:2])-.08),s,q)
    for j in range(n):
        start,end=blend(a,b,j/n),blend(a,b,(j+1)/n)
        y=lo+h*j/n
        u,v1=corners(start,y)
        u1,v2=corners(start,y+h/n)
        u2,v3=corners(end,y+h/n)
        treads.face("Heel",u,v1,v2,u1)
        treads.face("Sandstone",u1,v2,v3,u2)
        treads.face("Formwork",u,u1,u2)
        treads.face("Formwork",v1,v3,v2)
        bar(rails,"Tactile",blend(u1[:2],u2[:2],.14),blend(v2[:2],v3[:2],.14),
            .043,u1[2]+.002,u1[2]+.009)
    guardrail(rails,posts,[l,L],[r,R])
    print('STAIR',k,n,'rise',round(h,3),'m')

def interpret(e,feet,p,u,display="Night"):
    """A free-standing panel with no inferred text or branding."""
    h=e.ground(p)
    v=left(u)
    for a in (-.58,.58):
        c=shift(p,u,a)
        taper(feet,"Iron",(*c,h-.16),(*c,h+2.02),.049,.044,5)
    for offset,mat,z0,z1 in ((0,"Basalt",.53,2.07),(.067,display,.59,1.89),
                             (.068,"Call",1.89,2.04)):
        s=shift(p,v,offset)
        bar(feet,mat,shift(s,u,-.62),shift(s,u,.62),
            .123 if offset==0 else .019,h+z0,h+z1)
    for i in range(3):
        s=shift(p,v,.083)
        bar(feet,"Chalk",shift(s,u,-.46),shift(s,u,.23+.076*i),
            .016,h+1.59-i*.117,h+1.63-i*.117)


def street_edge(e,mid,fine):
    # Two ledges cap the concrete garden return visible from the avenue.
    # Leave the drive and the branching approach to the door clear.
    spine=Spine(trace(e,608734680))
    for i in range(9):
        start=spine.at(5.9+i*1.66)
        end=spine.at(5.9+(i+1)*1.66)
        v=unit(start,end)
        for sign in (1,-1):
            off=left(v)
            p,q=shift(start,off,sign*1.37),shift(end,off,sign*1.37)
            h=level(e,608734680,spine,spine.project(end),end)-.094
            low=min(e.ground(p),e.ground(q))-.12
            if h<low+.19:continue
            bar(mid,"Formwork",p,q,.39,low,h,"Formwork")
            bar(fine,"Formwork",p,q,.444,h,h+.074,"Sandstone")
            for j in range(2):
                point=shift(blend(p,q,.19+j*.59),off,.209*sign)
                taper(fine,"Heel",(*point,h-.152),(*point,h-.105),.026,.026,4)

    # Check the bus sign against the mapped stop. The parking node by
    # the separate building is not evidence of a second parking deck.
    stop=e.node("n11727008282")
    lane=Spine(trace(e,387009650))
    d=lane.project(stop)
    p=shift(lane.at(d),left(lane.tangent(d)),3.36)
    h=e.ground(p)
    taper(mid,"Iron",(*p,h-.144),(*p,h+2.824),.059,.041,6)
    bar(fine,"Bay",shift(p,(1,0),-.24),shift(p,(1,0),.24),
        .07,h+2.11,h+2.8,"Curb")
    for j in range(2):
        q=shift(p,(0,1),.047 if j else -.047)
        bar(fine,"Seat",shift(q,(1,0),-.137),shift(q,(1,0),.137),
            .025,h+2.41,h+2.588)
    # The photographic barrier is inside the spur, where it can stop
    # vehicles without closing the parallel garden walk.
    p=e.node("n12158288501")
    axis=Spine(trace(e,1313553711))
    u=left(axis.tangent(axis.project(p)))
    for o in (-1.07,1.07):
        c=shift(p,u,o)
        y=e.ground(c)
        a,b=shift(c,u,-.91),shift(c,u,.91)
        bar(mid,"Call",a,b,.51,y-.055,y+.265)
        bar(mid,"Call",a,b,.32,y+.262,y+.669)
        for t in (.16,.82):
            x=blend(a,b,t)
            bar(fine,"Sandstone",shift(x,u,-.064),shift(x,u,.064),.344,y+.38,y+.61)

    # Two short blades and a long shaft mark the direction of the turnout.
    for d in (17.9,48.8):
        c=lane.at(d)
        u=lane.tangent(d)
        p,q=shift(c,u,-1.48),shift(c,u,1.15)
        for a,b in ((p,q),(q,shift(c,left(u),-.68)),(q,shift(c,left(u),.68))):
            y=level(e,387009650,lane,d,blend(a,b,.5))
            bar(fine,"Chalk",a,b,.166,y+.004,y+.029)


def rosette(part,p,y,r,angle):
    # Low tropical foliage. All individual positions except the one tree
    # node are estimates within the surveyed park.
    for j in range(8):
        u=direction(angle+j*2.4)
        m=shift(p,u,r*.54)
        L,R=[(*shift(m,left(u),sign*r*.124),y+r*.53)for sign in (1,-1)]
        tip=(*shift(p,u,r*(.81+.14*sin(j))),y+r*(.52+.32*cos(j)))
        high=(*m,y+r*.66)
        for a,b in ((L,(*p,y)),((*p,y),R),(R,tip),(tip,L)):
            part.face(("Amber bed","Canna","Leaf","Ochre reed")[j%4],a,b,high)


def shade(e,parts,garden,hard,rng):
    timber,leaf,finer,groundcover=parts
    seen=[]
    clear=hard.buffer(.96,quad_segs=3)
    prepare(clear)
    places=garden.buffer(-.87,quad_segs=3)
    prepare(places)
    # Keep the east and northeast views of the folded roof open. Packs
    # of broadleaf trees shelter the garden paths to the south and west.
    def add(p,radius,force=False,is_palm=False):
        t=Point(p)
        if not force and (not places.contains(t) or clear.intersects(t)):
            return False
        if any(dist(p,q)<.87*(radius+r)for q,r in seen):return False
        y=e.ground(p)
        seen.append((p,radius))
        a=rng.random()*tau
        if is_palm:
            palm(leaf,leaf,p,y,a,radius)
            return True
        u=direction(a)
        r=radius
        peak=shift(p,u,r*.168)
        h=y+r*.83+rng.uniform(1.54,3.62)
        tone=rng.choice(SWATCH)
        taper(timber,"Olive bark",(*p,y-.228),(*peak,h-.21),r*.084,r*.04,5)
        crown(timber,rng,peak,h+.72,r,r*.615,tone,n=6)
        for j in range(3):
            v=direction(a+j*tau/3)
            q=shift(peak,v,r*rng.uniform(.49,.79))
            ht=h+r*rng.uniform(-.023,.37)
            # Preserve high forks that break the skyline even at the far tier.
            fork=timber if ht+.446*r>=14.8 else leaf
            taper(fork,"Bough",(*shift(p,u,.23),h-r*.475),(*q,ht),
                  r*.046,r*.019,4)
            crown(fork,rng,q,ht,r*.644,r*.446,tone,n=6)
            tip=shift(q,left(v),rng.uniform(-.34,.34)*r)
            crown(finer,rng,tip,ht+r*.143,r*.52,r*.473,tone,n=5)
        if garden.contains(t.buffer(1.45,quad_segs=2)):
            t0=(*p,y+.066)
            rim=disk(p,1.27,9,phase=a)
            for j,b in enumerate(rim):
                c=rim[j-1]
                groundcover.face("Mulch",t0,(*c,e.ground(c)+.064),(*b,e.ground(b)+.064))
        return True
    assert add(e.node('n6060035162'),4.23,True)
    for p in ((36,-18),(42,-23),(43,-32),(31,35),(6,48),(-11,70),
              (-62,-8),(-48,114),(-79,68),(12,-58),(34,-75),(27,-62)):
        add(p,rng.uniform(2.42,3.55))
    for i in range(720):
        if len(seen)>=76:break
        p=rng.uniform(-121,80),rng.uniform(-130,130)
        if p[0]>-39 and -18<p[1]<57:continue
        if p[1]<-54 and p[0]<17 and rng.random()>.43:continue
        add(p,rng.uniform(2.64,5.91),is_palm=(i%7==1))
    shrubs=0
    for i in range(700):
        if shrubs>=98:break
        p=rng.uniform(-107,67),rng.uniform(-108,105)
        if places.contains(Point(p)) and hard.distance(Point(p))<3.68:
            rosette(finer,p,e.ground(p)+.02,rng.uniform(.4,.94),i*2.14)
            shrubs+=1
    print("GARDEN",len(seen),"trees,",shrubs,"low plants")

def garden_seats(e,piece,u,point,h):
    n=left(u)
    for i in range(4):
        a=shift(point,n,.095*i)
        bar(piece,"Timber",shift(a,u,-.986),shift(a,u,.986),.083,h+.43,h+.484)
    for i in range(2):
        a=shift(point,n,-.064-i*.022)
        bar(piece,"Timber",shift(a,u,-.987),shift(a,u,.987),.075,h+.622+i*.15,h+.751+i*.15)
    for v in (-.75,.75):
        a=shift(point,u,v)
        bar(piece,"Iron",shift(a,n,-.075),shift(a,n,.304),.085,h-.128,h+.426)
        tube(piece,"Iron",(*a,h+.33),(*shift(a,n,-.15),h+.88),.046,4)


def frontage(e,built,things,ground,trim,rng):
    # Keep the gallery silhouette above planting. The path approaches
    # and the full wall envelope remain free of trunks and low leaves.
    green=shape(e,"w687411132").intersection(box(11,-36,48,38))
    pad=things.buffer(.23,quad_segs=3)
    ramp=LineString(trace(e,608734680)).buffer(1.84)
    green=green.difference(pad.union(ramp))
    strip=built.buffer(5.28,quad_segs=4).intersection(green)
    terrain_patch(e,ground,strip,"Mulch",.064,6)
    n=0
    # Group plantings in drifts of three rather than a regular row.
    for i in range(880):
        if n==89:break
        c=Point(rng.uniform(12,44),rng.uniform(-34,33))
        if not strip.contains(c):continue
        for j in range(3):
            r=rng.uniform(.38,.92)
            p=shift(c.coords[0],direction(j*2.1+rng.random()),.88)
            if n==89 or not green.contains(Point(p).buffer(r*.84,quad_segs=3)):continue
            rosette(trim,p,e.ground(p)+.049,r*(1.20 if j==1 else .97),rng.random()*tau)
            n+=1
    print('FRONTAGE',n,'plants')
    assert n>=30


def assemble(e):
    assert set(ROUTES)==set(e.area["walks"]+e.area["drives"])
    park,built,walk,hard,pond,plaza,apron=plaza_masks(e)
    road=Part(1,"Museum paths · concrete and paving")
    area=Part(1,"Park lawns on sampled terrain")
    margin=Part(1,"Mid Pavement and cycle boundaries")
    trim=Part(2,"Near Drive markings and formwork")
    step=Part(2,"Mid Stair treads")
    rail=Part(2,"Near Brushed steel rails and nosing")
    posts=Part(2,"Near Posts and furnishings")
    timber=Part(3,"Shade trees and forks")
    greenery=Part(3,"Mid Secondary branches and palms")
    tops=Part(3,"Near Understory rosettes and crown breaks")
    edging=Part(3,"Near Plant beds and pond reeds")
    shells=Part(1,"Southern plaza and pond")
    e.inland_edge=Road(e,trace(e,661286088),trace(e,661286087)).shape
    for key in ROUTES:
        path(e,key,(road,margin,trim,rail,posts))
    for key in e.area["steps"]:
        stair(e,key,road,step,rail,posts)
    street_edge(e,margin,trim)
    # The paved square, isolated pond and spill of the access drive have
    # different mapped edges. Avoid grass under either route.
    terrain_patch(e,area,park,"Dune",.04,12)
    terrain_patch(e,shells,plaza,"Aggregate",.069,10)
    terrain_patch(e,shells,pond,"Koi",.082,8)
    terrain_patch(e,shells,apron,"Sandstone",.061,6)
    terrain_patch(e,margin,pond.buffer(.52,quad_segs=3).difference(pond),
                  "Slag",.126,10)
    terrain_patch(e,trim,plaza.boundary.buffer(.45,quad_segs=2).intersection(plaza),
                  "Rose",.106,8)
    # Terrace drainage slots and paving joints break up the paved square.
    for i in range(14):
        strip=box(27,-208+6*i,105,-207.94+6*i).intersection(plaza)
        terrain_patch(e,trim,strip,"Seam",.107,6)
    for i in range(9):
        strip=box(38+i*6,-216,38.06+i*6,-117).intersection(plaza)
        terrain_patch(e,trim,strip,"Seam",.113,8)
    rng=Random(687411132)
    shade(e,(timber,greenery,tops,edging),park,hard,rng)
    frontage(e,built,hard,margin,edging,Random(608734680))
    for i in range(14):
        p=pond.exterior.interpolate((i+.3)/14,normalized=True)
        a=(p.x,p.y)
        rosette(edging,a,e.ground(a)+.101,.754+rng.random()*.55,i*2.4)
    # Assign seats only on open level ground beside a clear public path.
    for k,ds in ((487831633,[17,72,163]),(373567713,[39,75]),
                 (1039351407,[180,265]),(373567712,[104])):
        line=Spine(trace(e,k))
        for d in ds:
            u=line.tangent(d)
            for side in (1,-1):
                p=shift(line.at(d),left(u),side*(ROUTES[k][0]*.5+1.37))
                if not park.contains(Point(p).buffer(1.03,quad_segs=3)):continue
                if abs(e.ground(shift(p,u))-e.ground(shift(p,u,-1)))>.155:continue
                face=u if side<0 else (-u[0],-u[1])
                garden_seats(e,posts,face,p,e.ground(p)+.071)
                break
    interpret(e,posts,(32.96,37.11),(-.96,.28))
    for i,d in enumerate([11,41,74,108,154,191]):
        spine=Spine(trace(e,487831633))
        p=shift(spine.at(d),left(spine.tangent(d)),1.84)
        if hard.distance(Point(p))<.14: continue
        h=e.ground(p)
        taper(posts,"Basalt",(*p,h-.12),(*p,h+3.36),.081,.04,6)
        taper(posts,"Beacon",(*p,h+3.34),(*p,h+3.79),.132,.219,4)
        taper(posts,"Basalt",(*p,h+3.78),(*p,h+3.95),.267,.03,4)
    for part in (road,area,margin,trim,step,rail,posts,timber,greenery,tops,edging,shells):
        part.finish()
    avenue(e)


if __name__ == "__main__":
    build("biojardin",PLAN,assemble,COLORS,GROUPS)
