"""Plaza Concordia, covered crossing and the two pedestrian approaches.

XY in this file is local east and north. Z is estimated metres above EGM2008.
Routes © OpenStreetMap contributors. See concordia.md for sources and scope.
"""
# SPDX-License-Identifier: CC0-1.0
from math import ceil, cos, dist, pi, sin, tau
from pathlib import Path
import sys
import json

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shapely import LineString, Point, Polygon
from cinta import (Part, Spine, bar, blend, direction, disk, left, positive, shift,
                   taper, unit)
from cinta_host import build
from cinta_east import terrain_patch

PLAN=json.loads(Path(__file__).with_suffix(".plan.json").read_text())
GROUPS=["Crossing","Pedestrian stairs","Mall landing","Vía España",
        "Footpaths","Street furniture","Planting"]
FINISHES={
    "Old concrete":("Concrete","b9b7aa"), "White edge":("Paint","e4e3d9"),
    "Soffit":("Concrete","727575"), "Inlay":("Concrete","ab9281"),
    "Teal steel":("Metal","2b676a"), "Dark inside":("Metal","34484b"),
    "Roof zinc":("Metal","70898d"), "Tread":("Concrete","bdb6a5"),
    "Anti-slip":("Concrete","dbcfa5"), "Pale paver":("Concrete","d2c1a6"),
    "Road":("Concrete","666965"), "Stripe":("Paint","f1e6c7"),
    "Safety":("Paint","d2a054"), "Soil":("Concrete","77614d"),
    "Street glass":("Glass","548084"), "Lamp":("Paint","faf3cf"),
    "Hydrant":("Metal","ba4c39"), "Wet edge":("Concrete","555a54")
}
DECK=22.57
WIDTH=2.84


def slab(part,a,b,width,lo,hi,thick,side,cap):
    """Closed straight span with a sloping soffit and two end returns."""
    n=left(unit(a,b))
    def edge(d):
        return [(*shift(p,n,u*width/2),y+d)for p,y,u in
                ((a,lo,-1),(b,hi,-1),(b,hi,1),(a,lo,1))]
    base,top=edge(-thick),edge(0)
    part.face("Soffit",*reversed(base))
    part.face(cap,*top)
    for i in range(4):
        part.face(side,base[i-1],base[i],top[i],top[i-1])


def tube(part,material,p,q,r,n=6):
    """Faceted tube perpendicular to its axis, including horizontal rails."""
    dx,dy,dz=[(c-a)/dist(p,q) for a,c in zip(p,q)]
    d=(dx*dx+dy*dy)**.5
    u=(-dy/d,dx/d,0.) if d>.000001 else (1.,0.,0.)
    v=(dy*u[2]-dz*u[1],dz*u[0]-dx*u[2],dx*u[1]-dy*u[0])
    def point(a,i):
        t=tau*i/n
        return tuple(c+r*(x*cos(t)+y*sin(t))for x,y,c in zip(u,v,a))
    for j in range(n):
        part.face(material,point(p,j-1),point(p,j),point(q,j),point(q,j-1))


def parapet(part,fine,a,b,low,high,width):
    side=left(unit(a,b))
    for sign in (-1,1):
        c,d=[shift(p,side,sign*(width-.174)/2)for p in (a,b)]
        slab(part,c,d,.172,low+.911,high+.911,.958,"White edge","Old concrete")
        tube(fine,"Teal steel",(*c,low+1.058),(*d,high+1.058),.042)
        n=max(2,ceil(dist(a,b)/1.78))
        for j in range(n):
            t=(j+.35)/n
            p=blend(c,d,t)
            y=low+(high-low)*t
            taper(fine,"Teal steel",(*p,y+.88),(*p,y+1.06),.028,.028,5)


def flight(structure,steps,rail,a,b,lo,hi,n,width=2.31):
    assert lo<hi and .128<(hi-lo)/n<.204
    # Each flight has a sloped underside. Sawtooth returns close only the
    # step up to the slope. No solid wall is filled under the flight.
    slab(structure,a,b,width,lo,hi,.247,"Old concrete","Tread")
    axis=unit(a,b)
    normal=left(axis)
    h=(hi-lo)/n
    for i in range(n):
        p,q=[blend(a,b,j/n)for j in (i,i+1)]
        y=lo+h*i
        l,r=[shift(p,normal,s*(width-.16)/2)for s in (-1,1)]
        L,R=[shift(q,normal,s*(width-.16)/2)for s in (-1,1)]
        steps.face("Tread",(*r,y),(*l,y),(*l,y+h),(*r,y+h))
        steps.face("Pale paver",(*l,y+h),(*L,y+h),(*R,y+h),(*r,y+h))
        steps.face("Old concrete",(*l,y),(*L,y+h),(*l,y+h))
        steps.face("Old concrete",(*r,y),(*r,y+h),(*R,y+h))
        bar(rail,"Anti-slip",shift(l,axis,.056),shift(r,axis,.056),
            .049,y+h+.002,y+h+.012)
    parapet(structure,rail,a,b,lo,hi,width)


def hood(roof,ribs,detail,a,b,y,span,arch,count,*,portal=False):
    """Light vaulted sheet with curved metal hoops and a dark underside."""
    u=unit(a,b)
    v=left(u)
    radius=span/2
    def vertex(t,j,r=0):
        t0=pi*j/14
        c=shift(blend(a,b,t),v,-(radius+r)*cos(t0))
        return (*c,y+(arch+r)*sin(t0))
    for j in range(14):
        col="Street glass" if portal else "Roof zinc"
        roof.face(col,vertex(0,j),vertex(1,j),vertex(1,j+1),vertex(0,j+1))
        roof.face("Dark inside",vertex(0,j,-.075),vertex(0,j+1,-.075),
                  vertex(1,j+1,-.075),vertex(1,j,-.075))
        for end in [0,1]:
            roof.face("Teal steel",vertex(end,j),vertex(end,j+1),
                      vertex(end,j+1,-.076),vertex(end,j,-.076))
        if portal:
            # A second curved metal edge and shallow pale dividers
            # enclose real openings beneath the dark fascia of the hood.
            tube(ribs,"Teal steel",vertex(-.031,j,-.412),
                 vertex(-.031,j+1,-.412),.079,6)
            tube(ribs,"Dark inside",vertex(-.024,j,-.019),vertex(-.024,j+1,-.019),.086,6)
            for k in [j+.12,j+.84]:
                tube(ribs,"White edge",vertex(-.027,k,-.045),
                     vertex(-.027,k,-.381),.046,6)
            if j in (0,13):
                side=0 if j==0 else 14
                tube(detail,"Iron",vertex(0,side),vertex(-.026,side,-.418),.061)
    for j in [0,14]:
        bar(roof,"Dark inside",vertex(0,j)[:2],vertex(1,j)[:2],.096,y-.161,y+.017)
    for i in range(count+1):
        t=i/count
        for j in range(14):
            tube(ribs,"Teal steel",vertex(t,j,.026),vertex(t,j+1,.026),
                 .068 if portal else .047,5)
        if portal:
            continue
        for sign in (-1,1):
            # The first and last hoops span open side passages to the
            # stairs. No curled post may intrude into either passage.
            if i in (0,count) and sign==-1:
                continue
            # Inward curl along the outside edge of each solid parapet.
            coords=[(1.407,.266),(1.648,.679),(1.779,1.14),(1.789,1.609),
                    (1.693,1.987),(1.497,2.243),(1.326,2.339)]
            pts=[(*shift(blend(a,b,t),v,sign*side),DECK+h)for side,h in coords]
            for p,q in zip(pts,pts[1:]):
                tube(ribs,"Teal steel",p,q,.082)
    for j in (3,7,11):
        tube(detail,"Louvre",vertex(0,j,.041),vertex(1,j,.041),.025,4)


def bridge(e):
    start,node,end=e.way("w158536972")
    u=unit(start,end)
    n=left(u)
    span=dist(start,end)
    assert abs(dist(start,node)+dist(node,end)-span)<.001 and 36<span<37
    s=Part(1,"Covered walk · deck, concrete girders and piers")
    roof=Part(1,"Barrel roof · curved skin and eaves")
    ribs=Part(1,"Mid Green framing · curved outside returns")
    detail=Part(1,"Near Railings, seams and portal fins")
    def at(x,y=0):
        return shift(shift(start,u,x),n,y)
    slab(s,start,end,WIDTH,DECK,DECK,.362,"Old concrete","Tread")
    for sign in (-1,1):
        bar(s,"Soffit",at(.136,sign*.849),at(span-.027,sign*.849),.362,DECK-.719,DECK-.35)
    # The bus side of the span is an open junction with the side branch.
    branch=dist(start,node)
    parapet(s,detail,at(1.337),at(branch-1.348),DECK,DECK,WIDTH)
    for pos in [2.22,25.88,branch+.07]:
        p=at(pos)
        assert LineString(e.way("w557053863")).distance(Point(p))>8.1
        bar(s,"White edge",at(pos,-.63),at(pos,.63),.875,e.ground(p)-.08,DECK-.724)
        bar(s,"Old concrete",at(pos,-1.251),at(pos,1.251),1.23,DECK-1.023,DECK-.597)
        for sign in (-1,1):
            bar(ribs,"Soffit",at(pos+.455,sign*.51),at(pos+.455,sign*.617),.057,
                e.ground(p)+.497,DECK-1.038)
    hood(roof,ribs,detail,at(.081),at(branch-.873),DECK+2.29,2.948,.51,14)
    hood(roof,ribs,detail,at(branch-.932),at(span+.29),DECK+2.346,4.313,.922,3,portal=True)
    # Broad turn in front of the arch, matching the opening on the mall face.
    landing=Part(3,"Concordia · rounded turn to the gallery")
    landing.prism("Old concrete",disk(node,2.075,18),DECK-.316,DECK+.022,"Pale paver")
    landing.finish()
    for sign in (-1,1):
        a=at(branch+1.221 if sign<0 else branch-1.403,1.793*sign)
        b=at(span+.182,1.793*sign)
        bar(s,"White edge",a,b,.221,DECK-.08,DECK+.775)
        tube(detail,"Teal steel",(*a,DECK+.996),(*b,DECK+.996),.05)
        for p in (a,b):
            taper(ribs,"Teal steel",(*p,DECK+.71),(*p,DECK+2.664),.073,.073)
    for part in (s,roof,ribs,detail):
        part.finish()


def doorways(e):
    """Glazing at the two receiving sills. The mall shell stays separate."""
    entry=Part(3,"Mid Upper door frames and broad street entrance")
    trim=Part(3,"Near Hand pulls, shallow bands and recessed lighting")
    a,_,p=e.way("w158536972")
    prev,q=e.way("w1316497266")
    for upper,back,front,y,h,opening in [
            (True,p,a,DECK,2.204,1.723),
            (False,q,prev,e.ground(prev)+1.243,2.414,2.876)]:
        u=unit(front,back)
        v=left(u)
        def at(x,t):
            return shift(shift(back,u,x),v,t)
        bar(entry,"Old concrete",at(.281,-opening),at(.281,opening),.684,
            y-.218,y+.011,"Tread")
        bar(entry,"Dark inside",at(.318,-opening),at(.318,opening),.263,
            y-.05,y+h)
        # Upper level gets two glazed leaves and two narrower sidelights.
        for sign in (-1,1):
            for t0,t1 in ((.046,.876),(.947,opening-.058)):
                bar(entry,"Street glass",at(.172,t0*sign),at(.172,t1*sign),
                    .078,y+.156,y+h-.118)
                for t in (t0,t1):
                    x,z=at(.112,t*sign)
                    taper(entry,"Teal steel",(x,z,y+.066),(x,z,y+h-.043),.045,.045,5)
                bar(trim,"White edge",at(.121,t0*sign),at(.121,t1*sign),
                    .024,y+.928,y+.973)
            x,z=at(.061,.218*sign)
            tube(trim,"Lamp",(x,z,y+.736),(x,z,y+1.24),.026)
            for z0 in (y+.812,y+1.166):
                tube(trim,"Iron",(x,z,z0),(*at(.14,.218*sign),z0),.024)
        bar(entry,"Old concrete",at(-.046,-opening),at(-.046,opening),
            .613,y+h-.026,y+h+.173,"White edge")
        bar(trim,"Lamp",at(-.176,-.587*opening),at(-.176,.587*opening),
            .112,y+h-.059,y+h-.02)
    # Slim lights and stiffeners visible when looking along the barrel.
    u=unit(a,p)
    v=left(u)
    for i in range(5):
        c=shift(a,u,3.052+6.12*i)
        bar(trim,"Dark inside",shift(c,u,-.739),shift(c,u,.739),
            .331,DECK+2.573,DECK+2.732)
        bar(trim,"Lamp",shift(c,u,-.646),shift(c,u,.646),.214,
            DECK+2.528,DECK+2.607)
    entry.finish()
    trim.finish()


def stairs(e):
    far,start=e.way("w1266570258")
    node,corner,turn=e.way("w1316497270")
    p,foot=e.way("w1316497269")
    low,high=e.way("w1316497266")
    assert p==turn and start==e.way("w158536972")[0] and node==e.way("w158536972")[1]
    s=Part(2,"Sloping structure · two stair approaches")
    mid=Part(2,"Mid Individual concrete treads and risers")
    rail=Part(2,"Near Stair rails and nosings")
    base=e.ground(far)+.573
    axis=unit(far,start)
    stop=shift(start,axis,-1.42)
    flight(s,mid,rail,far,stop,base,DECK,34,2.597)
    slab(s,stop,shift(start,axis,1.394),2.613,DECK,DECK,.261,"Old concrete","Pale paver")
    # Close the back of the turn, with openings only to stairs and span.
    rear=shift(start,axis,1.359)
    outside=left(unit(start,far))
    p=shift(rear,outside,-1.243)
    for a,b in [(p,shift(rear,outside,1.243)),(p,shift(stop,outside,-1.21))]:
        bar(s,"White edge",a,b,.18,DECK-.26,DECK+.817)
        tube(rail,"Teal steel",(*a,DECK+.996),(*b,DECK+.996),.05)
    slab(s,node,corner,2.513,DECK,DECK,.342,"Old concrete","Pale paver")
    u=unit(node,corner)
    parapet(s,rail,shift(node,u,1.394),shift(corner,u,-1.113),DECK,DECK,2.513)
    for q,y in ((corner,DECK),(turn,19.792)):
        # Trim the circular slab perpendicular to the first tread so
        # the rounded edge cannot overhang a descending step.
        pad=Polygon(disk(q,1.683,24))
        for dest in ([turn] if q==corner else [corner,foot]):
            t=unit(q,dest)
            v=left(t)
            block=[shift(shift(q,t,a),v,b)for a,b in
                   ((1.14,-2),(3,-2),(3,2),(1.14,2))]
            pad=pad.difference(Polygon(block))
        ring=positive(list(pad.exterior.coords)[:-1])
        s.prism("Old concrete",ring,y-.267,y+.008,"Tread")
        bar(s,"Old concrete",shift(q,axis,-.397),shift(q,axis,.397),.512,
            e.ground(q)-.16,y-.251)
    # The short link is a footway in the source. Its descent to the
    # turning landing is inferred from the visible stair silhouette.
    # End each parapet before the turning circle. A flight all the
    # way to either OSM node would close the next flight with a wall.
    u,v=unit(turn,corner),unit(foot,turn)
    flight(s,mid,rail,shift(turn,u,1.14),shift(corner,u,-1.14),19.792,DECK,16)
    flight(s,mid,rail,foot,shift(turn,v,-1.14),e.ground(foot)+.571,19.792,16)
    flight(s,mid,rail,low,high,e.ground(low)+.577,e.ground(low)+1.243,4,2.36)
    # Curved concrete return around the change of direction.
    for center,r,y,first,last in ((corner,1.583,DECK,.133,3.38),(turn,1.566,19.792,-1.322,1.789)):
        for j in range(12):
            x=shift(center,direction(first+(last-first)*j/12),r)
            z=shift(center,direction(first+(last-first)*(j+1)/12),r)
            bar(s,"White edge",x,z,.162,y-.246,y+.771)
            tube(rail,"Teal steel",(*x,y+.926),(*z,y+.926),.052)
    for part in (s,mid,rail):
        part.finish()

def strip(e,part,edge,x0,x1,a,b,color,rise,interval=3.8):
    # Vary terrain across the section too. Loose triangles on a broad
    # flat ribbon would sink into the bank near the service drive.
    def point(x,y):
        p=edge(x,y)
        return (*p,e.ground(p)+rise)
    n=max(1,ceil((x1-x0)/interval))
    for j in range(n):
        u=x0+(x1-x0)*j/n
        v=x0+(x1-x0)*(j+1)/n
        part.face(color,point(u,a),point(v,a),point(v,b))
        part.face(color,point(u,a),point(v,b),point(u,b))


def street(e):
    road=Spine(e.way("w557053863"))
    anchor=road.project(e.way("w1316497268")[-1])
    def edge(along,offset):
        d=anchor+along
        return shift(road.at(d),left(road.tangent(d,4)),offset)
    floor=Part(4,"Four lanes · Vía España")
    paint=Part(4,"Mid Lane divisions and gutters")
    joints=Part(4,"Near Edge inlays and drain grates")
    walk=Part(5,"Footpaths · slab, bus bay and gallery forecourt")
    curb=Part(5,"Mid Raised curbs, steps and service access")
    # Retain the underlying continuous mapped road at either end.
    # The dressing overlays its central 145 m only. Leave the crossing
    # itself and both curb cuts free of lamp columns and tree bowls.
    for i in range(4):
        a=-6.46+3.23*i
        strip(e,floor,edge,-72,73,a,a+3.23,"Road",.543)
    for y in [-3.23,0,3.23]:
        for x in range(-70,70,8):
            strip(e,paint,edge,x,x+3.32,y-.065,y+.065,"Stripe",.613)
    for sign in [-1,1]:
        def sides(a,b):
            return sorted([a*sign,b*sign])
        strip(e,paint,edge,-71,72,*sides(6.18,6.277),"Stripe",.601)
        strip(e,paint,edge,-72,73,*sides(6.36,6.831),"Wet edge",.552)
        strip(e,walk,edge,-72,73,*sides(6.69,9.844),"Pale paver",.636)
        strip(e,walk,edge,-69,68,*sides(9.82,12.18),"Inlay",.619)
        for x in [-64,-47,-25,-11,9,28,39,59]:
            for j in range(6):
                t=x+j*.142
                strip(e,joints,edge,t,t+.062,*sides(6.385,6.669),"Iron",.631)
        for x in range(-71,72,2):
            if (-21<x<-12 or 40<x<47) and sign>0:continue
            if (17<x<28 or -57<x<-42) and sign<0:continue
            p,q=edge(x,sign*6.784),edge(x+1.98,sign*6.784)
            slab(curb,p,q,.233,e.ground(p)+.704,e.ground(q)+.704,.195,
                 "Old concrete","Safety" if sign<0 and 6<x<20 else "Curb")
        for i in range(-67,68,3):
            strip(e,joints,edge,i,i+.042,*sides(6.93,9.684),"Soffit",.658)
        strip(e,joints,edge,-68,68,*sides(8.888,9.012),"Anti-slip",.664)
    for a,c in [(-68,-51),(-50,22),(25,64)]:
        strip(e,walk,edge,a,c,-21.18,-12.05,"Inlay",.581)
        strip(e,walk,edge,a,c,-22.31,-21.16,"Pale paver",.601)
    strip(e,walk,edge,-18.6,18.19,12.17,20.442,"Pale paver",.59)
    # Plinth and apron begin at the original OSM endpoints.
    for key in ["w1316497267","w1316497268","w1266570259"]:
        link=LineString(e.way(key)).buffer(1.152,cap_style=2)
        surface=link.difference(LineString(road.p).buffer(6.96))
        # The broad paving comes right up to the first risers. Trim the
        # thinner coloured strip before it can slice through a nosing.
        for point in [e.way("w1266570258")[0],e.way("w1316497269")[-1]]:
            surface=surface.difference(Point(point).buffer(1.46))
        terrain_patch(e,curb,surface,"Flagstone",.693,step=2.98)
    # Separate the first street tread from the door above. The footway and
    # street apron share the same low pad at the entrance landing.
    p,q=e.way("w1316497266")
    u=unit(p,q)
    t=left(u)
    for i in range(4):
        m=shift(p,u,dist(p,q)*(i+.5)/4)
        for sign in (-1,1):
            bar(curb,"Tread",shift(m,t,sign*1.24),shift(m,t,sign*3.03),
                dist(p,q)/4+.006,e.ground(p)+.414,e.ground(p)+.578+(i+1)*.1665)
    for part in (floor,paint,joints,walk,curb):
        part.finish()
    return edge


def service(e,edge):
    frame=Part(6,"Mid Light standards and bus stop")
    lights=Part(6,"Near Lamp heads, fixed bollards and hydrant")
    for i,(x,mult) in enumerate([(-61,-1),(-47,1),(-29,-1),(-22,1),
                                 (7,-1),(19,1),(38,-1),(52,1),(65,-1)]):
        p=edge(x,7.507*mult)
        v=unit(p,edge(x,0))
        y=e.ground(p)+.663
        a=shift(p,v,1.923)
        taper(frame,"Old concrete",(*p,y-.114),(*p,y+.408),.162,.14)
        taper(frame,"Curb",(*p,y+.311),(*p,y+8.326),.109,.055,7)
        tube(frame,"Iron",(*p,y+6.922),(*a,y+7.316),.052)
        bar(frame,"Iron",a,shift(a,v,.851),.321,y+7.231,y+7.393)
        bar(lights,"Lamp",a,shift(a,v,.731),.265,y+7.182,y+7.242)
        taper(lights,"Teal steel",(*p,y+3.09),(*p,y+3.158),.119,.119)
    # The mapped bus stop fixes the side. It does not establish a shelter.
    p=e.node("n2718982682")
    u=unit(p,edge(13.814,0))
    v=left(u)
    y=e.ground(p)+.615
    taper(frame,"Iron",(*p,y-.088),(*p,y+3.134),.052,.055)
    bar(frame,"Teal steel",shift(p,v,-.326),shift(p,v,.326),.074,y+2.413,y+3.218)
    for j in range(2):
        c=shift(p,u,.053)
        bar(lights,"Lamp",shift(c,v,-.251),shift(c,v,.25),.032,
            y+2.618+j*.231,y+2.688+j*.231)
    for x in (-39,-37,-35,-33,15,17,19,21,26,28):
        a=edge(x,-10.32)
        z=e.ground(a)+.605
        taper(frame,"Old concrete",(*a,z-.039),(*a,z+.517),.174,.154,8)
        lights.prism("Curb",disk(a,.15,8),z+.505,z+.559)
    p=edge(-31.5,-9.516)
    y=e.ground(p)+.625
    taper(lights,"Hydrant",(*p,y),(*p,y+.728),.125,.121,8)
    for z in [.061,.54,.725]:
        lights.prism("Hydrant",disk(p,.169,8),y+z,y+z+.069)
    tube(lights,"Hydrant",(*shift(p,v,-.238),y+.527),(*shift(p,v,.238),y+.527),.091,8)
    frame.finish()
    lights.finish()


def planting(e,edge):
    trunks=Part(7,"Mid Shade trees in curb beds")
    leaves=Part(7,"Near Leaf sprays over soil pockets")
    planter=Part(7,"Planters and soil")
    for ix,(x,d) in enumerate([(-58,-10.796),(-42,-10.791),(-28,-10.718),(-15,-9.25),
                            (19,-12.194),(33,-10.648),(58,-10.887),
                            (11,11.38),(-36,11.38),(39,10.89)]):
        p=edge(x,d)
        u=unit(p,edge(x+1,d))
        v=left(u)
        base=e.ground(p)+.622
        # Small soil pockets with a darker recessed base at the curb.
        a,b=shift(p,u,-1.117),shift(p,u,1.117)
        bar(planter,"Wet edge",shift(a,u,.097),shift(b,u,-.097),1.211,
            base-.209,base+.08)
        bar(planter,"Old concrete",a,b,1.392,base+.057,base+.147,"Curb")
        bar(planter,"Soil",shift(a,u,.124),shift(b,u,-.124),1.136,base+.13,base+.151)
        for sign in [-1,1]:
            bar(planter,"Curb",shift(a,v,.648*sign),shift(b,v,.648*sign),
                .134,base+.13,base+.194,"Old concrete")
        h=base+3.44+1.567*abs(sin(ix*5.25))
        q=shift(p,u,.362*sin(7*ix+.38))
        taper(trunks,"Bark",(*p,base+.128),(*q,h),.158,.079,7)
        def crown(center,y,r,phase,part,tint):
            top=(*center,y+r*.986)
            bottom=(*center,y-r*.667)
            def ring(f,dy):
                return [(*shift(center,direction(phase+tau*j/7),r*f*(1+.12*sin(j*6.74+ix))),
                        y+r*(dy+.09*sin(ix+j))) for j in range(7)]
            low,high=ring(1,-.007),ring(.794,.567)
            for j in range(7):
                part.face("Shade",bottom,low[j],low[j-1])
                part.face(tint,low[j-1],low[j],high[j],high[j-1])
                part.face("Moss" if j%2 else tint,high[j-1],high[j],top)
        crown(q,h,.966+.204*(ix%4),ix,trunks,("Leaf","Moss","Frond")[ix%3])
        for j in range(3):
            angle=ix*.516+j*tau/3
            r=shift(q,direction(angle),.968)
            mid=h+.326*cos(angle)
            taper(leaves,"Bough",(*blend(p,q,.61),base+(h-base)*.61),(*r,mid),.087,.04,5)
            crown(r,mid,.872+.189*sin(angle),angle,leaves,("Frond","Mango","Moss")[j])
    for part in (trunks,leaves,planter):
        part.finish()


def assemble(e):
    bridge(e)
    stairs(e)
    doorways(e)
    edge=street(e)
    service(e,edge)
    planting(e,edge)
    # Pedestrian clearance is a model check only. Never infer road design
    # limits from the terrain grid or these estimated deck dimensions.
    a,_,c=e.way("w158536972")
    road=LineString(e.way("w557053863"))
    samples=[blend(a,c,i/160)for i in range(161)]
    gap=min(DECK-.719-e.ground(q)-.614 for q in samples if road.distance(Point(q))<6.6)
    assert 4.8<gap<5.35,gap
    print("MODEL GAP",round(gap,3))


if __name__=="__main__":
    build("concordia",PLAN,assemble,FINISHES,GROUPS)
