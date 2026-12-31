"""Avenida Paseo del Mar at Río Matías Hernández, Costa del Este.
OSM plan © OpenStreetMap contributors, ODbL 1.0. Original geometry CC0-1.0.
The open photos describe the top of the bridge. Grade, soffits and pier
positions are estimates. See paseomar.md for the limits on interpretation.
"""
import json
import sys
from math import ceil, cos, dist, pi, sin, tau
from pathlib import Path
from random import Random

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shapely import LineString, Polygon, Point, union_all
from cinta import Part, Spine, bar, blend, direction, disk, left, shift, taper, unit
from cinta_host import build
from concordia import tube
from omar import trace, shape
from omarbosque import palm, crown
from atlapa import PAINT, grade_fn, band, solid, section

PLAN=json.loads(Path(__file__).with_suffix(".plan.json").read_text())
GROUPS=["Twin decks","Sidewalks","Approach roads","Girders and bents",
        "Cast balusters","Road markings","Banks and central gardens"]
FINISH={**PAINT,"Granite":("Concrete","aea18b"),"Warm rail":("Concrete","e7cba3"),
        "Kerb":("Paint","e4ad31"),"Sand":("Concrete","d3c6b1"),
        "Paseo":("Concrete","55575a"),"Broom finish":("Concrete","98938b"),
        "Median shade":("Paint","61833b"),"Face":("Concrete","b4a48c"),
        "Drain":("Metal","4c5050"),"Joint seal":("Concrete","49494a")}


def ease(t):
    u=max(0,min(1,t))
    return u*u*(3-2*u)


def flat(e,key):
    pts=trace(e,key)
    return Spine(pts if pts[0][0]<pts[-1][0] else pts[::-1])


def yield_frame(spine,height):
    def frame(d,o,dy=0):
        p,v=section(spine,d)
        xy=shift(p,v,o)
        return (*xy,height(d,xy)+dy)
    return frame


def deck_profile(spine,north):
    length=spine.length
    # The northern walk meets higher soil on the city side. The two
    # carriageways each have their own landings and one gently raised crown.
    return grade_fn([(0,4.612 if north else 3.935,.012),
                     (length*.50,5.843 if north else 5.592,.001),
                     (length,4.89 if north else 4.61,-.009)])


def parapet(bulk,rail,detail,frame,L,sign):
    # Repeating groups of four genuine slots. Full piers at panel joints.
    # The openings remain visible from the paths and the lower shore.
    count=round(L/3.27)
    for j in range(count):
        a,b=L*j/count,L*(j+1)/count
        x=sign*1.068
        if sign<0 and a<53.53 and b>50.88:
            if a<50.88:
                b=50.88
            elif b>53.53:
                a=53.53
            else:
                continue
        ends=j==0,j==count-1
        solid(bulk,frame,a,b,x-.123,x+.123,-.174,.566,"Granite","Sand",ends)
        solid(bulk,frame,a,b,x-.151,x+.151,1.039,1.245,"Warm rail","Sand",ends)
        for i in range(4):
            mid=a+(b-a)*i/4
            r=.22 if not i else .142
            l,u=max(0,mid-r),min(L,mid+r)
            solid(rail,frame,l,u,x-.121,x+.121,.538,1.063,"Warm rail",ends=(True,True))
            solid(detail,frame,l-.041 if l else l,u+.041,x-.135,x+.135,
                  .934,1.071,"Face",ends=(True,True))
    solid(rail,frame,L-.254,L,x-.163,x+.163,.541,1.052,"Warm rail",ends=(True,True))


def carriageway(e,north,paint,small,metal,posts):
    k=e.area["spans"][0 if north else 1]
    label="Inland" if north else "Bay"
    deck=Part(1,label+" deck")
    route=flat(e,k)
    L=route.length
    h=deck_profile(route,north)
    frame=yield_frame(route,lambda d,p:h(d))
    sign=1 if north else -1
    out=sign*3.579
    inner=-sign*4.064
    for i in range(32):
        a,b=L*i/32,L*(i+1)/32
        ends=i==0,i==31
        solid(deck,frame,a,b,-4.22,4.22,-.483,0,"Granite","Paseo",ends)
        for s in (-1,1):
            z=s*(3.234 if s==sign else 3.596)
            band(paint,"Ivory" if s==sign else "Faded",frame,a,b,z-.066,z+.066,.026)
        solid(deck,frame,a,b,out-.169,out+.169,-.037,.619,"Granite","Sill",ends)
        solid(metal,frame,a,b,out-.114,out+.114,.617,.821,"Face","Sand",ends)
        solid(deck,frame,a,b,inner-.352,inner+.352,-.443,1.039,"Course","Sill",ends)
        solid(deck,frame,a,b,inner-.215,inner+.215,1.037,1.221,"Face","Sill",ends)
        solid(metal,frame,a,b,inner-.133,inner+.133,1.213,1.343,"Beam shadow","Granite",ends)
        for o in (-3.32,-1.107,1.107,3.32):
            solid(metal,frame,a,b,o-.182,o+.182,-1.329,-.462,"Beam shadow",ends=ends)
            solid(metal,frame,a,b,o-.287,o+.287,-1.412,-1.306,"Deck",ends=ends)
        if i%4==0:
            for z in (-3.783,3.783):
                band(small,"Drain",frame,a+.29,a+.79,z-.069,z+.069,.039)
    for j in range(2,16):
        d=j*L/17
        band(paint,"Line",frame,d-1.463,d+1.463,-.066,.066,.038)
    for d in (.45,L*.333,L*.67,L-.45):
        band(small,"Joint seal",frame,d-.068,d+.068,-3.791,3.791,.055)
    for t in (.15,.33,.665,.85):
        d=t*L
        solid(posts,frame,d-.595,d+.595,-4.316,4.316,-2.017,-1.411,"Granite",ends=(True,True))
        for o in (-2.39,2.39):
            x,y,H=frame(d,o)
            level=e.ground((x,y))
            taper(posts,"Deck",(x,y,level-.134),(x,y,H-1.921),.641,.631,10)
            taper(metal,"Sill",(x,y,H-2.383),(x,y,H-1.953),.674,.882,10)
    for d in (1.276,L-1.257):
        # Set the seat into the bank, keeping its top below the deck.
        base=min(e.ground(frame(d,v)[:2]) for v in (-4.141,0,4.141))
        solid(posts,frame,d-.441,d+.441,-4.18,4.18,min(-.573,base-h(d)-.049),
              -.469,"Face",ends=(True,True))
    deck.finish()
    return route,h


def sidewalk(e,north,route,h,bulk,rail,detail):
    keys=e.area["walks"]
    if north:
        path=flat(e,keys[0])
    else:
        path=Spine(trace(e,keys[1])[::-1]+trace(e,keys[2])[1:])
    L=path.length
    sign=1 if north else -1
    frame=yield_frame(path,lambda d,p:h(d*route.length/L)+.157)
    for i in range(34):
        a,b=L*i/34,L*(i+1)/34
        ends=i==0,i==33
        solid(bulk,frame,a,b,-1.241,1.241,-.663,0,"Granite","Sand",ends)
        if i:
            band(detail,"Joint",frame,a,a+.026,-.906,.911,.013)
        # A lip under the outside edge casts a continuous horizontal shadow.
        v=1.18*sign
        solid(rail,frame,a,b,v-.142,v+.142,-.717,-.523,"Face",ends=ends)
    parapet(bulk,rail,detail,frame,L,sign)
    return path,frame

def road(e,key,north,east,h,part,paint,trim,near):
    # Keep both end elevations exact. Blend off the estimated deck profiles
    # on the eastern bank where the coarse grid runs down into the water.
    route=flat(e,key)
    total=route.length
    join=0 if east else total
    run=77 if east else 14
    def level(d,p):
        t=ease(abs(join-d)/run)
        return (1-t)*h+t*(e.ground(p)+.455)
    frame=yield_frame(route,level)
    stations=list(route.between(0,total,3.49))
    for j,(a,b) in enumerate(zip(stations,stations[1:])):
        mid=(a+b)/2
        approach=abs(mid-join)
        plan=route.at(mid)[0]+5580
        for sign in (-1,1):
            l,r=sorted([sign*4.125,0])
            band(part,"Paseo",frame,a,b,l,r,0)
            narrow=north and east and sign==1 and approach<16
            v=sign*(3.214 if narrow else 3.728)
            if not (5455<plan<5495):
                median=(sign<0)==north
                band(paint,"Faded" if median else "Line",frame,a,b,v-.07,v+.07,.031)
            # A continuous retaining edge follows the bank down to grade.
            v=sign*4.117
            low=[]
            high=[]
            for d in (a,b):
                x,y,z=frame(d,v)
                low.append((x,y,e.ground((x,y))-.034))
                high.append((x,y,z+.004))
            face=[low[0],low[1],high[1],high[0]]
            part.face("Granite",*(face if sign<0 else face[::-1]))
            if narrow:
                v=sign*3.524
            if not (5666<plan<5680 or 5455<plan<5497 or 5353<plan<5379 or 5840<plan<5859):
                solid(trim,frame,a,b,v-.107,v+.107,-.104,.176,"Kerb","Kerb")
            if approach<(15 if east else 4) and not (narrow and plan>5666):
                solid(part,frame,a,b,v-.138,v+.138,.167,.669,"Kerb","Warm rail",
                      ends=(j==0,j==len(stations)-2))
        if j%3==2 and not (5457<plan<5496):
            band(paint,"Line",frame,a,b,-.066,.066,.032)
    if not east:
        offset=route.project(e.way("w1283365345")[1 if north else 2])
        for j in range(11):
            u=-3.848+.71*j
            band(near,"Ivory",frame,offset-1.714,offset+1.714,u,u+.398,.072)
    return route,frame


def walks(e,paths,entry):
    route=Part(2,"Park ramps and pedestrian connections")
    coping=Part(2,"Mid Kerb tops and sidewalk edges")
    detail=Part(2,"Near Expansion squares and bollards")
    center=paths[False][1]
    north=paths[True][1]
    branches=[]
    for i,key in enumerate(e.area["links"]):
        path=Spine(trace(e,key))
        length=path.length
        # In order, the western connector, seaside route, promenade,
        # two east park walks and their cross link, then the two returns.
        def level(d,p):
            g=e.ground(p)+.35
            if i==0:
                return g+(north(0,0)[2]-g)*ease(d/length)
            if i in (1,2):
                at=0 if i==1 else length
                u=0 if i==1 else paths[False][0].d[1]
                a=0 if i==1 else path.project(e.way(e.area["links"][1])[-1])
                travel=length if i==1 else length-a
                return g+(center(u,0)[2]-g)*ease(1-abs(at-d)/travel)
            if i in (3,4,5,7):
                tip=north(paths[True][0].length,0)
                # Two paths meet before one turns to follow Paseo del Río.
                drop=max(0,dist(p,tip[:2])-10.3)
                y=g+(tip[2]-g)*ease(1-drop/69)
                if i==7 and length-d<6.95:
                    axis,high=entry
                    # This spur ends on the carriageway, not at the curb.
                    z=high(axis.project(p),0)[2]+.03
                    return z+(y-z)*ease((length-d-1.33)/4.334)
                return y
            tip=center(paths[False][0].length,0)
            delta=length-d
            return g+(tip[2]-g)*ease(1-(delta+(branches[6].length if i==8 else 0))/68)
        frame=yield_frame(path,level)
        stations=list(path.between(0,length,1.572))
        for j,(a,b)in enumerate(zip(stations,stations[1:])):
            # Large bends at the park use shorter chords, shared vertices
            # and a continuous width across the joint.
            band(route,"Sand",frame,a,b,-1,1,.003*i)
            for s in (-1,1):
                low=[]
                high=[]
                for d in (a,b):
                    x,y,Y=frame(d,s,.003*i)
                    low.append((x,y,e.ground((x,y))-.042))
                    high.append((x,y,Y))
                ring=[*low,*high[::-1]]
                route.face("Granite",*(ring if s<0 else ring[::-1]))
                if min(high[0][2]-low[0][2],high[1][2]-low[1][2])>1.09:
                    v=.953*s
                    if (i==3 and a<17) or (i==4 and a<3) or (i==7 and b>length-10):
                        continue
                    solid(coping,frame,a,b,v-.064,v+.064,-.048,.158,"Face","Sill")
                    if i!=7:
                        solid(coping,frame,a,b,v-.061,v+.061,.925,1.039,"Warm rail","Sand")
                        tube(coping,"Steel",frame(a,v,.131),frame(a,v,1.031),.06,5)
            if j%2==1:
                band(detail,"Joint",frame,a,a+.022,-.891,.891,.041)
        if i in (2,8):
            for side in (-1,1):
                d=length*.486
                p=frame(d,side*.832)
                taper(detail,"Kerb",p,(*p[:2],p[2]+.746),.069,.069,6)
        branches.append(path)
    for p in (route,coping,detail):
        p.finish()

def plant(e,approaches):
    from cinta_east import terrain_patch
    from shapely import box as window
    green=Part(7,"Medians and riverside verge")
    canopy=Part(7,"Mid Mapped trees and estimated palms")
    high=Part(7,"Distant palm silhouettes")
    lamps=Part(7,"Paired lamp arms")
    shrubs=Part(7,"Near Low plantings")
    rng=Random(81107465)
    busy=union_all([LineString(trace(e,k)).buffer(
        1.137 if f["tags"]["highway"]=="footway" else 4.419)
        for k,f in e.features.items() if f["tags"].get("highway")])
    occupied=[]
    count=0
    def tree(q,royal,pinned=False):
        nonlocal count
        if not pinned and (busy.distance(Point(q))<1.05 or
                           any(dist(q,p)<6.577 for p in occupied)):
            return
        y=e.ground(q)
        if royal:
            a=rng.uniform(0,tau)
            r=rng.uniform(3.365,6.041)
            target=high if pinned or r>5.42 or count%6==1 else canopy
            palm(target,target,q,y,a,r)
            count+=1
        else:
            h=y+rng.uniform(4.575,7.357)
            p=shift(q,direction(rng.uniform(0,tau)),.835)
            taper(canopy,"Bark",(*q,y-.113),(*p,h),.298,.175,6)
            crown(canopy,rng,p,h+.324,4.477,3.672,("Understory","Mango","Moss"),7)
            for s in (-1,1):
                tip=shift(p,(1,0),s*2.19)
                crown(canopy,rng,tip,h-.884,3.612,2.684,("Understory","Leaf","Frond"),6)
        occupied.append(q)
    for k in e.area["trees"]:
        tree(e.node(k),True,True)
    # Trees clear both carriageways and footpaths. Only the first six
    # positions are individually mapped. Other planting follows the views.
    for key in e.area["gardens"]:
        garden=shape(e,key)
        terrain_patch(e,green,garden,"Lawn",.148,4.928)
        inside=garden.buffer(-1.641)
        x,y,X,Y=inside.bounds
        for _ in range(84):
            p=rng.uniform(x,X),rng.uniform(y,Y)
            if inside.contains(Point(p)) and busy.distance(Point(p))>1.531:
                crown(shrubs,rng,p,e.ground(p)+.626,rng.uniform(.773,1.56),.637,
                      ("Median shade","Moss","Young leaf"))
        # A low clipped bed follows each long edge of the mapped island.
        border=list(garden.buffer(-1.37,join_style="mitre").exterior.coords)
        for a,b in zip(border,border[1:]):
            if dist(a,b)<7:
                continue
            n=ceil(dist(a,b)/2.6)
            for j in range(n):
                u,v=blend(a,b,(j+.075)/n),blend(a,b,(j+.931)/n)
                p=blend(u,v,.5)
                if busy.distance(Point(p))<.1:
                    continue
                g=e.ground(p)
                bar(canopy,"Median shade",u,v,.695,g+.076,g+.932,"Moss")
                bar(shrubs,"Understory",u,v,.766,g+.253,g+.582,"Mango")
        center=inside.representative_point().coords[0]
        for j in range(10):
            t=(j+.51)/10
            P=(x+t*(X-x),center[1])
            link=LineString([(P[0],y),(P[0],Y)]).intersection(inside)
            if not link.is_empty:
                tree(link.interpolate(.477,normalized=True).coords[0],True)
    # Approach greenery with a separate gap over open water.
    grove=shape(e,"w551721345").intersection(window(48,14,142,122))
    if not grove.is_empty:
        terrain_patch(e,green,grove,"Rough",.119,4.512)
    for key in ("w225936319","w225937131","w1580209891","w551721345"):
        coast=shape(e,key).intersection(window(-223,-64,207,109))
        if coast.is_empty:
            continue
        x,y,X,Y=coast.bounds
        for i in range(151):
            p=rng.uniform(x,X),rng.uniform(y,Y)
            if coast.contains(Point(p)) and abs(p[1])>18.302:
                tree(p,key=="w551721345" or i%3==1)
    for j in range(16):
        x=105+j*10
        t=approaches[2]
        q=t.at(t.project((x,0)))
        u=approaches[3].at(approaches[3].project(q))
        if j%4!=2:
            tree(blend(q,u,.5),True)
        if j<10:
            tree(shift(q,(0,-1),10.34+rng.uniform(2,4)),True)
    for x in [-309,-247,-185,-128,106,125,165,205,245,286,326]:
        pair=0 if x<0 else 2
        sides=[t.at(t.project((x,0))) for t in approaches[pair:pair+2]]
        p=blend(*sides,.5)
        if any(dist(p,v)<1.134 for v in occupied) or busy.distance(Point(p))<.55:
            continue
        y=e.ground(p)
        taper(lamps,"Sill",(*p,y-.091),(*p,y+1.07),.322,.196,6)
        taper(lamps,"Steel",(*p,y+1.044),(*p,y+9.532),.106,.071,6)
        for v in (-1,1):
            tip=shift(p,(0,v),4.026)
            tube(lamps,"Steel",(*p,y+9.445),(*tip,y+10.229),.069)
            bar(lamps,"Lamp glass",tip,shift(tip,(0,v),.861),.248,y+10.103,y+10.248)
    print("PLANTED",len(occupied),"including",count,"palms")
    for part in (green,canopy,high,lamps,shrubs):
        part.finish()


def assemble(e):
    pavement=Part(2,"Walkway deck and edge beams")
    paint=Part(6,"Mid Road stripes and kerbs")
    near=Part(6,"Near Drain covers, zebra crossings and seams")
    metal=Part(4,"Mid Girders and pier pads")
    posts=Part(4,"Paired piers and seats")
    fabric=Part(5,"Mid Cast rail openings")
    trim=Part(5,"Near Capitals and joints")
    land=Part(3,"All four shore approaches")
    profiles={}
    paths={}
    for north in (True,False):
        route,h=carriageway(e,north,paint,near,metal,posts)
        paths[north]=sidewalk(e,north,route,h,pavement,fabric,trim)
        profiles[north]=[h(0),h(route.length)]
    approaches=[]
    for i,k in enumerate(e.area["leads"]):
        north=i in (0,3)
        east=i>=2
        route,frame=road(e,k,north,east,profiles[north][int(east)],land,paint,fabric,near)
        approaches.append(route)
    walks(e,paths,(route,frame))
    plant(e,approaches)
    for p in (pavement,paint,near,metal,posts,fabric,trim,land):
        p.finish()


if __name__=="__main__":
    build("paseomar",PLAN,assemble,FINISH,GROUPS)
