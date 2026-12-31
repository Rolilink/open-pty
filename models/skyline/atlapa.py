"""Atlapa interchange. Local coordinates east, north, up.
OpenStreetMap plan under ODbL 1.0. Original geometry CC0-1.0.
See atlapa.md for source limits and assumptions about the structure.
"""
from math import ceil, cos, dist, floor, pi, sin, tau
from pathlib import Path
from random import Random
import sys
import json

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shapely import LineString, Point, Polygon, union_all
from cinta import Part, Spine, bar, blend, direction, disk, left, positive, shift, taper, unit
from cinta_host import build
from concordia import tube
from omar import PALETTE, trace

PLAN=json.loads(Path(__file__).with_suffix(".plan.json").read_text())
GROUPS=["Paired span","Northern exit","Ocean approach","Loop and approaches",
        "Supports","Edge and paint","Lamps and landscape"]
PAINT={
    **PALETTE,"Surface":("Concrete","777977"),"Shade road":("Concrete","595d60"),
    "Olive bark":("Concrete","776449"),"Deck":("Concrete","898886"), "Seal":("Concrete","514f4d"),
    "Lane":("Concrete","818282"), "Patch":("Concrete","838583"),
    "Course":("Concrete","9e9993"), "Sill":("Concrete","bab7ae"),
    "Spandrel":("Concrete","aca99e"), "Beam shadow":("Concrete","5d5d59"),
    "Faded":("Paint","ecce73"), "Rubber":("Paint","393b3d"),
    "Flex":("Paint","ffbd31"), "Screen frame":("Metal","543e4b"),
    "Rose":("Paint","983346"), "Ivory":("Paint","e5e5da"),
    "Wire":("Metal","454947"), "Reflector":("Glass","f8d65a"),
    "Side lamp":("Glass","e1eff2"),
}


def grade_fn(data):
    """Cubic Hermite grades. Each knot is chainage, level and slope."""
    def grade(d):
        for (a,y,u),(b,z,v) in zip(data,data[1:]):
            if d<=b+.001:
                r=min(1,max(0,(d-a)/(b-a)))
                return y+(z-y)*(3-2*r)*r*r+(b-a)*r*(1-r)*(u*(1-r)-v*r)
        return data[-1][1]
    return grade


def section(path,d):
    return path.at(d),left(path.tangent(d,1.841))


def band(part,tint,frame,a,b,l,r,dy):
    part.face(tint,frame(a,l,dy),frame(b,l,dy),frame(b,r,dy),frame(a,r,dy))


def solid(part,frame,a,b,l,r,bottom,top,color,cap=None,ends=(False,False)):
    """Contiguous strips have no internal transverse faces."""
    ring=[(a,l),(b,l),(b,r),(a,r)]
    p=[frame(d,u,bottom)for d,u in ring]
    q=[frame(d,u,top)for d,u in ring]
    part.face("Soffit",*reversed(p))
    part.face(cap or color,*q)
    for i in [1,3]+([0]if ends[0]else[])+([2]if ends[1]else[]):
        part.face(color,p[i-1],p[i],q[i],q[i-1])


def rail(part,detail,frame,a,b,v,sign,concrete=False,first=False,last=False):
    ends=(first,last)
    if concrete:
        solid(part,frame,a,b,v-.219,v+.219,-.04,.354,"Course","Sill",ends)
        solid(part,frame,a,b,v-.153,v+.153,.352,1.039,"Spandrel","Sill",ends)
        return
    solid(part,frame,a,b,v-.079,v+.079,.477,.787,"Chrome","Steel",ends)
    for y in (.511,.709):
        k=v-sign*.076
        band(detail,"Steel",frame,a,b,k-.026,k+.026,y)
    p=frame(a,v+sign*.076,0)
    taper(detail,"Steel",(*p[:2],p[2]-.03),(*p[:2],p[2]+.823),.092,.069,4)


def beams(part,frame,a,b,left_edge,right_edge,n,ends):
    """Longitudinal girders project below a separately colored soffit."""
    for j in range(n):
        v=left_edge+(right_edge-left_edge)*(j+.5)/n
        solid(part,frame,a,b,v-.218,v+.218,-1.242,-.349,"Beam shadow","Block",ends)
        solid(part,frame,a,b,v-.347,v+.347,-1.303,-1.225,"Block","Block",ends)


def paired(e):
    """Pair the two opposing one-way axes along each surveyed bend."""
    a=trace(e,"w172112251")[::-1]
    b=trace(e,"w254084157")[-2:-1]+trace(e,"w77176058")
    inner=Spine(a)
    outer=Spine(b)
    end=inner.length
    # A common transversal connects both exterior parapets to the lanes.
    # Include the original points on both axes in the resampling.
    pairs=[(0,0),(end,outer.length)]
    for p,d in zip(inner.p[1:-1],inner.d[1:-1]):
        pairs.append((d,outer.project(p)))
    for p,d in zip(outer.p[1:-1],outer.d[1:-1]):
        pairs.append((inner.project(p),d))
    pairs.sort()
    assert all(s<t and u<v for(s,u),(t,v)in zip(pairs,pairs[1:]))
    def align(d):
        for (s,u),(t,v)in zip(pairs,pairs[1:]):
            if d<=t+.001:
                return u+(v-u)*(d-s)/(t-s)
        return outer.length
    grade=grade_fn([(0,6.372,.016),(34,7.482,.053),(104,11.608,.034),
                    (149,12.096,0),(195,11.59,-.027),(end,4.936,-.039)])
    def frame(d,o,dy=0):
        p=inner.at(d)
        q=outer.at(align(d))
        # Normalized to a nominal 11 m apron. The variable centre gap is
        # taken from the two ways instead of splitting into parallel ribbons.
        w=dist(p,q)
        return (*shift(blend(p,q,.5),unit(q,p),o*(w+5.39)/11),grade(d)+dy)
    return frame,inner,outer,pairs


def paint_axis(e,frame,stations,deck,lanes,body,ends,width,dual=False):
    half=width*.5
    for j,(a,b)in enumerate(zip(stations,stations[1:])):
        close=(j==0,j==len(stations)-2)
        solid(deck,frame,a,b,-half,half,-.371,0,"Spandrel","Deck",close)
        # The overhanging longitudinal beam edges remain visible from below.
        if a>=ends[0] and b<=ends[1]:
            beams(body,frame,a,b,-half+.207,half-.207,6 if dual else 3,close)
        for sign in (-1,1):
            i=sign*(half-.654)
            band(lanes,"Ivory",frame,a,b,i-.071,i+.071,.034)
        if dual:
            band(lanes,"Faded",frame,a,b,-.059,.059,.038)


def delineators(frame,length,paint):
    for j in range(10,floor(length-15),9):
        p=frame(j,0,.045)
        taper(paint,"Rubber",p,frame(j,0,.119),.157,.137)
        taper(paint,"Flex",frame(j,0,.116),frame(j,0,.919),.055,.048)
        for y in (.636,.813):
            taper(paint,"Reflector",frame(j,0,y),frame(j,0,y+.062),.058,.057,5)
    for j in range(2,floor(length-3),6):
        for sign in (1,-1):
            v=sign*5.109
            t=[frame(j,v,.652),frame(j+1.039,v,.652),
               frame(j+1.039,v,.747),frame(j,v,.747)]
            paint.face("Reflector",*(t if sign==1 else t[::-1]))
        band(paint,"Seal",frame,j,j+.036,-5.161,5.161,.016)


def fence(frame,far,near,a,b,v):
    """An open mesh above a concrete plinth. Do not close the sea view."""
    h=2.982
    n=ceil((b-a)/3.071)
    for i in range(n):
        x=a+i*(b-a)/n
        y=x+(b-a)/n
        p=frame(x,v,.887)
        taper(far,"Wire",p,frame(x,v,h+.087),.064,.06,4)
        for u in (1.036,h):
            tube(far,"Steel",frame(x,v,u),frame(y,v,u),.047,4)
        for j in range(1,6):
            d=x+(y-x)*j/6
            tube(near,"Steel",frame(d,v,.868),frame(d,v,h),.014,4)
        for z in (1.685,2.334):
            tube(near,"Wire",frame(x,v,z),frame(y,v,z),.014,4)
    taper(far,"Wire",frame(b,v,.885),frame(b,v,h+.083),.066,.06,4)


def panel(frame,shell,trim,a,b,o,color):
    """Unlettered billboard panels and their projecting catwalk brackets."""
    sign=1 if o>0 else -1
    n=ceil((b-a)/3.16)
    for i in range(n):
        x=a+(b-a)*i/n
        y=a+(b-a)*(i+1)/n
        solid(shell,frame,x,y,o-.082,o+.082,-.92,.801,"Screen frame",color,
              (i==0,i==n-1))
        face=o+sign*.092
        points=[frame(d,face,z)for d,z in ((x,-.865),(x,.746),(y,.746),(y,-.865))]
        shell.face(color,*(points if sign==1 else points[::-1]))
        for z in (-1.129,.936):
            tube(trim,"Wire",frame(x,o,z),frame(y,o,z),.046,5)
        for d in (x+.203,):
            tube(trim,"Steel",frame(d,o-sign*.981,-1.226),frame(d,o+sign*.362,-1.197),.056)
            tube(trim,"Steel",frame(d,o-sign*.16,.922),frame(d,o-sign*.16,-1.121),.041,4)


def protect(e,k):
    axes=e.area["retained"]+e.area["groundLinks"]+["w29407642","w1585020222","w1585020226"]
    roads=[]
    for key in axes:
        if key==k:
            continue
        r=5.921 if key in ("w890560340","w890560341","w254084166")else 4.31
        if key.startswith("w1585"):
            r=2.61
        roads.append(LineString(trace(e,key)).buffer(r))
    return union_all(roads)


def pier(e,frame,d,part,detail,half,clear,slender=False):
    # Avoid the edges of the road below as well as its centreline.
    clearance=.607 if slender else .846
    cant=half-.716
    cap=frame(d,0,-1.265)[2]
    count=0
    # The lanes run obliquely across the bridge. Align the trestle
    # with the median instead of projecting a pier into either lane.
    skew=1.02 if not slender and 120<d<140 else 0
    for o in ([-1.064,1.064]if slender else [-3.345,0,3.345]):
        p=frame(d+skew*o,o)[:2]
        if clear.distance(Point(p))<clearance or cap-e.ground(p)<1.803:
            continue
        count+=1
        base=e.ground(p)-.134
        radius=.71 if slender else .756
        taper(part,"Spandrel",(*p,base),(*p,cap-.884),radius,radius,10)
        taper(detail,"Block",(*p,base+.072),(*p,base+.349),radius+.062,radius+.016,10)
        taper(part,"Course",(*p,cap-1.238),(*p,cap-.873),radius,radius+.135,10)
    if count:
        a,b=[frame(d+skew*o,o)[:2]for o in (-cant,cant)]
        bar(part,"Block",a,b,1.697,cap-.976,cap+.071,"Spandrel")
        for o in (-cant+.72,cant-.72):
            p=frame(d+skew*o,o)[:2]
            part.prism("Rubber",disk(p,.376,4,pi/4),cap+.068,cap+.181)
    return count


def viaduct(e,edge,metal,paint,detail,structure,girder,studs):
    deck=Part(1,"Two lanes over the crossing")
    frame,a,b,pairs=paired(e)
    knots=[]
    for (x,_),(y,_)in zip(pairs,pairs[1:]):
        n=ceil((y-x)/3.728)
        knots.extend(x+(y-x)*j/n for j in range(n))
    knots.append(a.length)
    paint_axis(e,frame,knots,deck,paint,girder,[38,a.length],11,True)
    for sign in (1,-1):
        v=sign*5.269
        for i,(x,y)in enumerate(zip(knots,knots[1:])):
            rail(edge,detail,frame,x,y,v,sign,True,i==0,i==len(knots)-2)
    fence(frame,metal,detail,135.818,170.117,-5.297)
    fence(frame,metal,detail,95.818,196.435,5.297)
    panel(frame,metal,detail,131,166,-5.793,"Rose")
    panel(frame,metal,detail,147,184,5.792,"Rose")
    delineators(frame,a.length,studs)
    clear=protect(e,None)
    groups=[]
    for d in (49,74,100,128.48,170,215,244,270,296,322):
        for i in (0,2,-2,4,-4,6,-6):
            if n:=pier(e,frame,d+i,structure,detail,5.5,clear):
                groups.append((d+i,n))
                break
    print("MODEL main piers",groups)
    deck.finish()
    return frame,a,b


def connector(e,part,key,profile,dy,extras,*,joined=None,extent=None,unfenced=(),kind="solid"):
    """Profile a single link. Fitted cross sections land on each shared end."""
    edge,metal,paint,detail,structure,girder,studs=extras
    route=Spine(trace(e,key))
    L=route.length
    lo,hi=extent or (0,L)
    def frame(d,o,h=0):
        p,v=section(route,d)
        g=e.ground(p)
        y=max(g+.375,profile(d) if profile else g+dy)
        if joined:
            # Blend the span and approach transversals over a short taper.
            for t,pt,side,width in joined:
                weight=max(0,1-abs(t-d)/8.318)
                if weight:
                    v=blend(v,side,weight)
                    v=shift((0,0),v,1+weight*(width/2.844-1))
                    p=shift(p,(pt[0]-route.at(t)[0],pt[1]-route.at(t)[1]),weight)
                    y=y*(1-weight)+pt[2]*weight
        return (*shift(p,v,o),y+h)
    knots=list(route.between(lo,hi,3.394))
    over=(lo,hi)if kind=="fly"else(1,0)
    paint_axis(e,frame,knots,part,paint,girder,over,5.688)
    for i,(x,y)in enumerate(zip(knots,knots[1:])):
        for sign in (-1,1):
            if any(a<=(x+y)/2<=b and s in (0,sign)for a,b,s in unfenced):
                continue
            v=sign*2.627
            rail(edge,detail,frame,x,y,v,sign,kind=="fly" or kind=="wall",i==0,i==len(knots)-2)
            # Thin retaining face on elevated approach fills.
            if kind!="fly":
                r=[frame(t,sign*2.844,-.352)for t in (x,y)]
                foot=[(*p[:2],min(p[2]-.042,e.ground(p[:2])-.069))for p in r]
                wall=[foot[0],foot[1],r[1],r[0]]
                part.face("Course",*(wall if sign<0 else wall[::-1]))
    if kind=="fly":
        clear=protect(e,key)
        places=[]
        for d in (8,29,43,94,111):
            for delta in (0,-3,3,-6,6):
                if pier(e,frame,d+delta,structure,detail,2.844,clear,True):
                    places.append(d+delta)
                    break
        panel(frame,metal,detail,44,58,-3.156,"Ivory")
        panel(frame,metal,detail,60.144,77,-3.156,"Ivory")
        panel(frame,metal,detail,52,64,3.156,"Ivory")
        panel(frame,metal,detail,66.378,80,3.156,"Ivory")
        print("MODEL exit piers",places)
    # Contraction joints end inside the parapets.
    for i in range(ceil(lo+1.),int(hi-1.),6):
        band(studs,"Seal",frame,i,i+.044,-2.42,2.42,.022)
    return frame,route


def meet(frame,d,o,width=2.695,reverse=False):
    center=frame(d,o)
    u=unit(frame(d,o-.1)[:2],frame(d,o+.1)[:2])
    return center,shift((0,0),u,-1 if reverse else 1),width


def approaches(e,extras,frame,inner,outer):
    edge,metal,paint,detail,structure,girder,studs=extras
    ramps=Part(4,"Loop and approach pavements with retaining walls")
    sea=Part(3,"Sea-edge road and tidal channel")
    north=Part(2,"Short exit and branching approach")
    def road(k):
        return Spine(trace(e,k))
    def lifted(path,base,rise,from_start=True):
        def y(d):
            p=path.at(d)
            t=d if from_start else path.length-d
            return max(e.ground(p)+.439,base+rise*t)
        return y
    def join(d,other,o,reverse=False):
        # Match the actual axis rather than a fixed offset.
        t=0 if d==0 else other.length
        p=other.at(t)
        offset=5.5*dist(frame(d,0)[:2],p)/dist(frame(d,0)[:2],frame(d,5.5)[:2])
        return meet(frame,d,o*offset,reverse=reverse)
    end=inner.length
    nw=join(0,inner,1,True)
    ne=join(end,inner,1,True)
    sw=join(0,outer,-1)
    se=join(end,outer,-1)
    # Western approaches. The outer way includes the beginning of a
    # bend on the previous link so there is no step between directions.
    a=road("w254084157")
    to=a.d[-2]
    connector(e,ramps,"w254084157",None,.422,extras,joined=[(to,*sw)],
                    extent=(0,to),unfenced=[(0,25,0),(0,200,1),(to-24,to,-1)])
    connector(e,ramps,"w1257548194",None,.449,extras,joined=[(0,*nw)],
                    unfenced=[(0,250,1),(128,250,-1)])
    # The loop passes under the main span before turning back onto it.
    a=road("w29407642")
    loop,_=connector(e,ramps,"w29407642",lifted(a,4.936,-.037,False),.435,
                     extras,joined=[(a.length,*ne)],unfenced=[(0,225,0)])
    # The tidal opening lies on an independent southbound exit.
    a=road("w172112252")
    y=grade_fn([(0,4.936,-.039),(55,3.076,-.02),(a.length,3.218,.007)])
    east,_=connector(e,sea,"w172112252",y,.431,extras,joined=[(0,*se)])
    p=road("w890560337")
    tidal,_=connector(e,sea,"w890560337",grade_fn([(0,3.218,.007),(p.length,3.267,-.004)]),
                       .44,extras,kind="wall",joined=[(0,*meet(east,a.length,0,2.844))])
    outlet=road("w29407633")
    back=grade_fn([(0,3.267,-.004),(58,3.147,0),(outlet.length,e.ground(outlet.p[-1])+.41,0)])
    coast,_=connector(e,sea,"w29407633",back,.441,extras,
                      joined=[(0,*meet(tidal,p.length,0,2.844))],unfenced=[(120,190,0)])
    # Short span over both branches of Avenida Cincuentenario. Retain
    # room for the concrete beam soffit over each through lane.
    a=road("w1124512414")
    y=grade_fn([(0,10.682,.046),(52,12.913,.021),(72,13.097,0),(a.length,11.694,-.048)])
    exitway,_=connector(e,north,"w1124512414",y,.431,extras,kind="fly")
    a=road("w1124512405")
    y=grade_fn([(0,e.ground(a.p[0])+.428,.023),(a.length,10.682,.046)])
    branch,_=connector(e,ramps,"w1124512405",y,.43,extras,
                       joined=[(a.length,*meet(exitway,0,0,2.844))],unfenced=[(0,45,0)],kind="wall")
    slip=road("w29407826")
    start=branch(a.d[1],0,0)
    y=grade_fn([(0,start[2]+.011,.035),(11,start[2]+.318,.012),(slip.length,e.ground(slip.p[-1])+.449,.018)])
    connector(e,ramps,"w29407826",y,.426,extras,unfenced=[(0,25,0),(65,110,0)])
    a=road("w29407831")
    y=grade_fn([(0,11.694,-.048),(76,7.931,-.042),(142,6.331,-.002),(a.length,6.216,0)])
    west,_=connector(e,ramps,"w29407831",y,.429,extras,
                    joined=[(0,*meet(exitway,road("w1124512414").length,0,2.844))],
                    unfenced=[(168,265,0)])
    # Design cues from the approach, without text or traffic instructions.
    # Chevron panel is attached to the left barrier at the fork.
    solid(metal,east,6.69,10.953,2.286,2.471,.151,.917,"Rubber","Rubber",(True,True))
    for d in range(5):
        x=6.849+d*.804
        metal.face("Hazard",east(x,2.273,.211),east(x+.368,2.273,.211),
                   east(x+.68,2.273,.865),east(x+.314,2.273,.865))
    # Prominent tapered nose before the island splits. The approach to
    # the point remains clear and the stripes face incoming traffic.
    for j in range(17):
        x=end-14.86+j*.745
        w=(j+1)*.056
        h=.555+.028*j
        solid(metal,frame,x,x+.743,-w,w,.047,h,
              "Rubber" if j%2==0 else "Hazard","Hazard" if j%2 else "Rubber",(True,True))
    for obj in (ramps,sea,north):
        obj.finish()
    return loop,east,tidal,coast,west


def lamps(e,frame,loop,east,tidal,coast,west):
    posts=Part(7,"Shoulder lights and mast arms")
    lenses=Part(7,"Near Light housings and service collars")
    for i,(fn,ds,side)in enumerate(((frame,[26,72,116,162,209,252,298],5.247),
                                    (east,[22,63,104],-2.673),
                                    (coast,[29,74,116],-2.641),
                                    (west,[28,68,114,162],2.662))):
        for r,d in enumerate(ds):
            p=fn(d,side)
            y=p[2]
            bottom=(*p[:2],y+.02)
            top=(*p[:2],y+8.317)
            taper(posts,"Steel",bottom,top,.126,.075,6)
            taper(lenses,"Chrome",(*p[:2],y+.06),(*p[:2],y+.953),.179,.157,6)
            tip=fn(d,side*.392,8.776)
            tube(posts,"Steel",(*p[:2],y+7.788),tip,.063)
            u=fn(d,side*.641)
            bar(posts,"Iron",u[:2],tip[:2],.368,y+8.589,y+8.813,"Steel")
            bar(lenses,"Side lamp",u[:2],tip[:2],.276,y+8.536,y+8.613)
    posts.finish()
    lenses.finish()



def avenue(e,extras):
    """Follow the two Cincuentenario ground links below both flyovers."""
    edge,metal,paint,detail,structure,girder,studs=extras
    road=Part(4,"Two-lane ground approaches")
    borders=Part(7,"Mid Ground guardrails and baseplates")
    lamps=Part(7,"Near High-mast details")
    tree=Part(7,"Mid Palms at the low western approaches")
    grass=Part(7,"Low grassy verges")
    shade=union_all([LineString(trace(e,k)).buffer(3.411)
                     for k in ("w172112251","w77176058","w1124512414")])
    busy=union_all([LineString(trace(e,k)).buffer(5.984 if k in e.area["retained"]
                    else 4.083 if k in e.area["groundLinks"] else 3.544)
                    for k in e.features if "highway" in e.features[k]["tags"]])
    rng=Random(254084166)
    for index,key in enumerate(e.area["groundLinks"]):
        route=Spine(trace(e,key))
        total=route.length
        stations=list(route.between(0,total,2.248))
        def frame(t,o,h=0):
            p,v=section(route,t)
            a=shift(p,v,o)
            return (*a,e.ground(a)+.428+.041*index+h)
        for j,(a,b)in enumerate(zip(stations,stations[1:])):
            d=(a+b)*.5
            material="Shade road" if shade.contains(Point(route.at(d)))else "Surface"
            for side in (-1,1):
                l,r=sorted((0,3.838*side))
                band(road,material,frame,a,b,l,r,0)
                k=side*3.436
                band(paint,"Ivory",frame,a,b,k-.067,k+.067,.041)
                # Thin, closed shoulder. Follow the actual DEM under the
                # shoulder instead of dropping the centreline elevation.
                l,r=sorted((3.821*side,4.037*side))
                solid(road,frame,a,b,l,r,-.516,.004,"Block","Sill")
                if (index==0 and not 61<d<368)or(index==1 and not 43<d<290):
                    continue
                k=3.866*side
                if side==1 or index==1:
                    rail(borders,detail,frame,a,b,k,side)
            if j%4==1:
                band(paint,"Line",frame,a,b,-.094,.094,.053)
        # A high-mast light has its own location and circular head.
        for d in ([94,216,354] if index==0 else [165,273]):
            p=frame(d,-6.388)[:2]
            if busy.contains(Point(p)) or shade.distance(Point(p))<4:
                continue
            y=e.ground(p)
            top=y+12.94
            taper(borders,"Block",(*p,y-.083),(*p,y+1.13),.266,.249,6)
            taper(borders,"Chrome",(*p,y+1.026),(*p,top),.149,.075,6)
            borders.prism("Iron",disk(p,.678,8),top-.252,top)
            for j in range(6):
                u=direction(tau*j/6)
                a0,b0=shift(p,u,.568),shift(p,u,1.114)
                bar(lamps,"Iron",a0,b0,.466,top-.126,top+.121)
                bar(lamps,"Side lamp",a0,b0,.367,top-.176,top-.116)
    # Only plant in open pockets screened against traffic and buildings.
    from omarbosque import palm, crown
    from cinta_east import terrain_patch
    reserve=union_all([Polygon(trace(e,k)).buffer(3.972)for k in e.features
                       if "building"in e.features[k]["tags"]])
    stems=[]
    palms=0
    for i,k in enumerate(e.area["grass"]):
        poly=Polygon(trace(e,k)).buffer(0)
        terrain_patch(e,grass,poly,("Lawn","Rough","Hillside")[i%3],.107,5.431)
        inner=poly.buffer(-2.527)
        if inner.is_empty:
            continue
        x,y,a,b=inner.bounds
        limit=min(18,ceil(poly.area/393))
        placed=0
        for j in range(180):
            pt=rng.uniform(x,a),rng.uniform(y,b)
            p=Point(pt)
            if not inner.contains(p)or busy.distance(p)<2.797 or reserve.intersects(p):
                continue
            if shade.distance(p)<5.226 or any(dist(pt,q)<8.673 for q in stems):
                continue
            g=e.ground(pt)
            angle=rng.uniform(0,tau)
            if placed%4!=2:
                palm(tree,tree,pt,g,angle,rng.uniform(3.32,5.34))
                palms+=1
            else:
                q=shift(pt,direction(angle),.82)
                taper(tree,"Bark",(*pt,g-.123),(*q,g+6.637),.361,.166,6)
                crown(tree,rng,q,g+6.776,4.973,2.946,("Understory","Mango","Moss"),7)
                for sign in (-1,1):
                    tip=shift(q,left(direction(angle)),sign*2.92)
                    taper(tree,"Bark",(*pt,g+2.894),(*tip,g+5.891),.184,.105,5)
                    crown(tree,rng,tip,g+6.12,2.782,2.163,("Understory","Frond","Moss"))
            stems.append(pt)
            placed+=1
            if placed>=limit:
                break
    print("MODEL verge planting",len(stems),palms)
    for obj in (road,borders,lamps,tree,grass):
        obj.finish()

def assemble(e):
    extras=(Part(6,"Parapets and rails"),Part(6,"Mid Fences and panels"),
            Part(6,"Mid Continuous lane edges"),Part(6,"Near Rails and brackets"),
            Part(5,"Circular columns and caps"),Part(5,"Mid Concrete girders"),
            Part(6,"Near Expansion joints and flexible dividers"))
    frame,inner,outer=viaduct(e,*extras)
    sections=approaches(e,extras,frame,inner,outer)
    lamps(e,frame,*sections)
    avenue(e,extras)
    for part in extras:
        part.finish()


if __name__=="__main__":
    build("atlapa",PLAN,assemble,PAINT,GROUPS)
