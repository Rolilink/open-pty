"""Parque Omar. The seven play areas, boundary and Fuente sculpture.
All play equipment and its location inside each space are illustrative.
See omarjuegos.md and omarjuegos.sources.json for references.
"""
# SPDX-License-Identifier: CC0-1.0
from math import ceil, cos, dist, pi, sin, tau
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shapely import LineString, Point, Polygon, get_parts, maximum_inscribed_circle, union_all
from cinta import (Part, Spine, bar, blend, direction, disk, left, positive,
                   shift, taper, unit)
from cinta_host import build
from cinta_east import terrain_patch
from concordia import slab, tube
from omar import PALETTE, PLAN, features, shape, trace

GROUPS=["Playgrounds","Slides","Swings","Shelters","Fuente","Perimeter","Entrance"]
GATE=[1342.33,-3056.12]


def ground_pads(e):
    reserve=[shape(e,k).buffer(1.768)for k in PLAN["buildings"]]
    for k in features(e,"highway"):
        g=shape(e,k)
        reserve.append(g.buffer(2.435 if e.features[k]["tags"]["highway"]=="footway" else 3.916))
    crossing=union_all(reserve)
    for i,k in enumerate(e.area["toys"]):
        area=shape(e,k).difference(crossing).buffer(-.276)
        circle=maximum_inscribed_circle(area,tolerance=.066)
        yield i,k,area,circle.coords[0],circle.length


def frame(origin,angle):
    u=direction(angle)
    v=left(u)
    def at(x,z):
        return shift(shift(origin,u,x),v,z)
    return at


def tower(e,s,rails,p,angle,col,reverse):
    """Open play platform with stairs at one end and a curved chute."""
    at=frame(p,angle)
    y=e.ground(p)+.237
    for i in [-1,1]:
        for j in [-1,1]:
            pt=at(i*.758,j*.678)
            taper(s,"Timber",(*pt,e.ground(pt)-.153),(*pt,y+3.261),.083,.074,6)
        for z in (1.414,2.248):
            bar(s,col,at(-.743,.672*i),at(.747,.672*i),.088,y+z,y+z+.108)
        for x in (-.53,-.26,.017,.302,.552):
            q=at(x,i*.671)
            taper(rails,"Hazard",(*q,y+1.432),(*q,y+2.33),.042,.042,5)
    bar(s,"Dark timber",at(-.812,0),at(.812,0),1.479,y+1.274,y+1.479,"Timber")
    taper(s,col,(*p,y+3.094),(*p,y+3.838),1.519,.129,8)
    taper(rails,"Hazard",(*p,y+3.812),(*p,y+4.132),.112,.045,6)
    start=at(-2.445,0)
    base=e.ground(start)+.21
    for j in range(8):
        a,b=-2.448+j*.209,-2.448+(j+1)*.209
        h=base+(y+1.478-base)*(j+1)/8
        bar(rails,"Timber",at(a,0),at(b,0),.949,h-.231,h)
    for i in (-1,1):
        a,b=at(-2.444,i*.5),at(-.762,i*.5)
        slab(s,a,b,.093,base+.118,y+1.5,.224,"Timber",col)
        tube(rails,"Fire clay",(*a,base+.766),(*b,y+2.285),.049)
        taper(rails,col,(*a,base),(*a,base+.766),.048,.048)
    # Model a landing lip separate from the main downhill slope.
    path=[at(.799+t*3.261,reverse*.486*sin(t*pi/2))for t in (j/10 for j in range(11))]
    lo=e.ground(path[-1])+.462
    h0=y+1.49
    def edge(i,side):
        n=left(unit(path[max(0,i-1)],path[min(i+1,10)]))
        z=lo+(h0-lo)*(.5+.5*cos(pi*i/10))
        return (*shift(path[i],n,.456*side),z)
    for j in range(10):
        a,b,c,d=edge(j,-1),edge(j+1,-1),edge(j+1,1),edge(j,1)
        s.face("Hazard",a,b,c,d)
        for p,q in ((a,b),(c,d)):
            pa=(*p[:2],p[2]+.222)
            qa=(*q[:2],q[2]+.222)
            s.face("Rim",p,q,qa,pa)
            tube(rails,"Hazard",pa,qa,.036,5)
    end=path[-2]
    taper(rails,"Steel",(*end,e.ground(end)-.092),(*end,lo+.138),.073,.07)


def swings(e,s,trim,p,angle,width):
    at=frame(p,angle)
    y=e.ground(p)+3.02
    ends=[]
    for x in [-width,width]:
        top=at(x,0)
        ends.append((*top,y))
        for z in (-1.279,1.279):
            a=at(x,z)
            tube(s,"Timber",(*a,e.ground(a)-.09),(*top,y),.106)
        bar(s,"Fire clay",at(x,-.814),at(x,.814),.088,y-1.823,y-1.706)
        taper(trim,"Hazard",(*top,y-.147),(*top,y+.172),.129,.126)
    tube(s,"Timber",*ends,.142)
    for x in (-width*.463,width*.463):
        y0=e.ground(at(x,.061))+.698
        for i in (-1,1):
            t=x+i*.34
            tube(trim,"Steel",(*at(t,0),y-.04),(*at(t,.14),y0),.017,4)
        bar(s,"Play",at(x-.383,.14),at(x+.383,.14),.396,y0-.057,y0+.035)


def shelter(e,roof,trim,p,angle):
    at=frame(p,angle)
    y=e.ground(p)
    z=y+2.714
    for i in (-1,1):
        for j in (-1,1):
            q=at(i*1.814,j*1.362)
            taper(roof,"Timber",(*q,e.ground(q)-.128),(*q,z),.107,.101)
        bar(roof,"Dark timber",at(-1.97,i*1.37),at(1.97,i*1.37),.159,z-.185,z+.027)
        side=[(*at(x,1.983*i),z)for x in (-2.49,2.49)]
        top=[(*at(x,0),z+.912)for x in (-2.49,2.49)]
        ring=side+top[::-1]
        roof.face("Fire clay",*(ring if i<0 else ring[::-1]))
        tube(trim,"Masonry",*side,.073)
        for x in (-2.49,2.49):
            tube(trim,"Timber",(*at(x,1.983*i),z),(*at(x,0),z+.91),.069,5)
    bar(trim,"Seat",at(-1.392,0),at(1.392,0),.872,y+.771,y+.904)
    for i in (-1,1):
        bar(trim,"Timber",at(-1.47,i*.885),at(1.47,i*.885),.411,y+.416,y+.531)
        for j in (-1,1):
            a=at(j*.947,i*.885)
            taper(trim,"Steel",(*a,e.ground(a)-.098),(*a,y+.478),.084,.078)
        p0=at(i*.936,0)
        taper(trim,"Timber",(*p0,e.ground(p0)-.114),(*p0,y+.814),.129,.118)


def recreation(e):
    soil=Part(1,"Clearings at the seven mapped playgrounds")
    goals=Part(3,"Mid Small open goals in the broad clearing")
    towers=Part(2,"Mid Open play structures and chutes")
    steps=Part(2,"Near Slide lips, rails and colourful stairs")
    beam=Part(3,"Mid Timber swings and frames")
    chains=Part(3,"Near Chains and caps")
    picnic=Part(4,"Mid Low gabled shade roofs")
    trim=Part(4,"Near Tables under cover")
    for i,key,poly,p,r in ground_pads(e):
        assert r>2.4,(key,r)
        terrain_patch(e,soil,poly,("Lawn","Rough","Lawn","Lawn","Rough","Lawn","Lawn")[i],.123,8.601)
        theta=(.019,2.256,3.175,4.263,-.617,1.298,3.917)[i]
        n=left(direction(theta))
        if r<4.7:
            # A maze of mapped paths leaves a very small clearing here.
            swings(e,beam,chains,p,theta,1.428)
        elif i in (0,2,4,6):
            d=min(3.627,r*.305)
            q=shift(p,n,-d)
            tower(e,towers,steps,q,theta,("Play","Cap","Play","Enamel")[i//2],
                  1 if i%4==0 else -1)
            swings(e,beam,chains,shift(p,n,d),theta+.21,2.236)
            if r>17:
                shelter(e,picnic,trim,shift(p,n,12.78),theta+pi*.52)
                # The Commons lawn includes low open goals. Place a small
                # pair only in the largest clearing, clear of the slide.
                if r>27:
                    at=frame(shift(p,n,-15.102),theta)
                    for sign in (-1,1):
                        top=[]
                        for h in (-1,1):
                            base=at(sign*8.882,h*1.262)
                            back=at(sign*9.939,h*1.262)
                            point=(*base,e.ground(base)+1.586)
                            tube(goals,"Masonry",(*base,e.ground(base)-.045),point,.061,5)
                            tube(goals,"Masonry",(*back,e.ground(back)-.034),point,.049,5)
                            top.append(point)
                        tube(goals,"Seat",*top,.062,5)
                tower(e,towers,steps,shift(p,direction(theta),-11.23),theta+.6,"Rim",1)
        elif i==1:
            swings(e,beam,chains,p,theta,2.765)
        elif i==3:
            shelter(e,picnic,trim,shift(p,n,-3.332),theta)
            swings(e,beam,chains,shift(p,n,3.4),theta-.27,2.337)
        else:
            tower(e,towers,steps,p,theta,"Play",-1)
        # Compact bare patch under the most walked part of a lawn.
        worn=Point(p).buffer(min(r*.827,7.95),quad_segs=4)
        terrain_patch(e,soil,worn,"Sand" if i in (1,5) else "Rough",.184,3.793)
        print("MODEL play",key,*(round(q,2)for q in [p[0]+e.area["base"][0],e.area["base"][1]-p[1],r]))
    for part in (soil,towers,steps,beam,chains,picnic,trim,goals):
        part.finish()


def marker(e):
    # Fuente is tagged as a sculpture along a line. Do not infer operating
    # jets, pool depth or historical form from the name.
    stone=Part(5,"Fuente · schematic sculpture on mapped line")
    detail=Part(5,"Near Stone joints and bronze insets")
    line=Spine(e.way(e.area["feature"]))
    for a,b in zip(line.p,line.p[1:]):
        slab(stone,a,b,1.47,e.ground(a)+.413,e.ground(b)+.413,.515,"Block","Curb")
    for j in range(12):
        p=line.at(.384+j*(line.length-.768)/11)
        u=line.tangent(line.project(p))
        v=left(u)
        rise=.947+1.106*sin(pi*(j+.5)/12)
        y=e.ground(p)
        a,b=shift(p,v,-.396),shift(p,v,.396)
        bar(stone,"Seat",a,b,.356,y+.401,y+rise,"Masonry")
        for q in a,b:
            tube(detail,"Cap",(*q,y+.569),(*q,y+rise-.067),.047,6)
    stone.finish()
    detail.finish()


def boundary(e):
    limits=Part(6,"Masonry bases and perimeter walls")
    mesh=Part(6,"Mid Iron screens and pale piers")
    detail=Part(6,"Near Rails, coping and gate caps")
    reserve=union_all([shape(e,k).buffer(2.217 if e.features[k]["tags"].get("highway")
                      in ("footway","steps") else 3.927) for k in features(e,"highway")])
    south={"w1305138856","w1305138857","w1305138858"}
    for key in e.area["boundary"]:
        if key.startswith("n"):
            # Leave the opening physically clear. A drawn gate does not
            # change the access tag or imply permission to enter.
            origin=e.node(key)
            axis=direction({"n2140957099":.872,"n11702116875":.129,"n13746489839":.276}[key])
            for sign in (-1,1):
                p=shift(origin,axis,4.411*sign)
                if Point(p).within(reserve):
                    continue
                y=e.ground(p)
                limits.prism("Masonry",disk(p,.389,4,pi*.25),y-.163,y+2.636)
                detail.prism("Block",disk(p,.457,4,pi*.25),y+2.598,y+2.796)
            continue
        route=LineString(trace(e,key)).difference(reserve)
        for g in get_parts(route):
            if g.length<.604:
                continue
            path=Spine(list(g.coords))
            count=ceil(g.length/5.282)
            points=[path.at(g.length*j/count)for j in range(count+1)]
            for i,(a,b) in enumerate(zip(points,points[1:])):
                # Expansion joint and distinct slab end faces.
                a,b=blend(a,b,.0026),blend(b,a,.0026)
                y,z=e.ground(a),e.ground(b)
                h=.713 if key in south else 1.957
                color="Masonry" if key in south else "Block"
                slab(limits,a,b,.242,y+h,z+h,h+.243,color,color)
                slab(detail,a,b,.293,y+h+.063,z+h+.063,.084,"Curb","Curb")
                if key not in south:
                    continue
                for t in (.903,2.088):
                    tube(mesh,"Fire clay",(*a,y+t),(*b,z+t),.047,4)
                n=max(2,ceil(dist(a,b)/.306))
                for j in range(1,n):
                    q=blend(a,b,j/n)
                    yh=e.ground(q)
                    # Square iron pickets leave actual slots for light.
                    taper(detail,"Fire clay",(*q,yh+.612),(*q,yh+2.298),.043,.043,4)
            if key in south:
                for p in points:
                    y=e.ground(p)
                    mesh.prism("Masonry",disk(p,.285,4,pi/4),y-.114,y+2.403)
                    detail.prism("Curb",disk(p,.341,4,pi/4),y+2.386,y+2.529)
    for part in (limits,mesh,detail):
        part.finish()


def entrance(e):
    # A small turquoise booth visible beside the vault is a scene detail.
    # Its location and dimensions are estimates, without a new building ID.
    booth=Part(7,"Mid Small entrance booth and palm beds")
    fine=Part(7,"Near Window bars and roof trim")
    # Join the pavilion and entry booth along the mapped walk. Clip the
    # apron to the vault's eastern edge and stop at the entrance lane.
    edge=[(1342.93,-3027.56),(1340.62,-3051.39),(1337.73,-3051.114),
          (1336.52,-3061.38),(1355.91,-3064.28),(1355.91,-3051.12),
          (1349.64,-3038.68),(1351.34,-3025.21),(1343.41,-3024.27)]
    apron=Polygon([e.local(pt)for pt in edge])
    terrain_patch(e,booth,apron,"Joint",.203,2.837)
    a,b=[e.local(pt)for pt in [(1351.34,-3025.21),(1349.64,-3038.68)]]
    for j in range(12):
        u,v=[blend(a,b,(j+t)/12)for t in (.003,.997)]
        slab(fine,u,v,.234,e.ground(u)+.324,e.ground(v)+.324,.251,"Hazard","Hazard")
    p=e.local(GATE)
    at=frame(p,.108)
    y=e.ground(p)
    bar(booth,"Block",at(-1.684,0),at(1.684,0),2.837,y-.266,y+.297,"Seat")
    bar(booth,"Lagoon",at(-1.503,0),at(1.503,0),2.517,y+.262,y+1.246,"Seat")
    bar(booth,"Recess",at(-1.418,0),at(1.418,0),2.371,y+1.203,y+2.642)
    bar(booth,"Play",at(-1.538,0),at(1.538,0),2.596,y+2.574,y+2.893)
    for sign in (-1,1):
        for x in (-1.431,-.746,.014,.719,1.431):
            a=at(x,sign*1.222)
            taper(fine,"Masonry",(*a,y+1.223),(*a,y+2.632),.066,.064,4)
        for d in (-.644,0,.644):
            a=at(sign*1.435,d)
            taper(fine,"Masonry",(*a,y+1.211),(*a,y+2.641),.066,.061,4)
    ring=[at(x*1.94,z*1.692)for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for i in range(4):
        a,b=ring[i-1],ring[i]
        booth.face("Fire clay",(*a,y+2.849),(*b,y+2.849),(*p,y+3.84))
        tube(fine,"Clay",(*a,y+2.854),(*p,y+3.861),.064)
        bar(fine,"Dark timber",a,b,.087,y+2.724,y+2.853)
    for i in (-1,1):
        a,b=[at(i*x,1.891)for x in (.56,2.403)]
        bar(fine,"Curb",a,b,.417,y+.008,y+.347,"Soil bed")
    for q in (e.local([1343.84,-3026.08]),e.local([1344.47,-3030.12])):
        y=e.ground(q)
        booth.prism("Curb",disk(q,.807,10),y-.191,y+.357,"Soil bed")
        top=shift(q,(.17,-.28))
        taper(booth,"Bark",(*q,y+.341),(*top,y+3.186),.141,.096,7)
        for j in range(10):
            u=direction(j*tau/10)
            v=left(u)
            a=shift(top,u,.913)
            b=shift(top,u,1.646+.221*cos(j*3))
            h=y+3.414+.249*sin(j*3)
            inner=(*top,y+3.132)
            tip=(*b,h-.815)
            for sign in (1,-1):
                q0=(*shift(a,v,.197*sign),h-.183)
                r=(*a,h)
                col="Olive" if j%3 else "Frond"
                booth.face(col,*([inner,r,q0]if sign>0 else[inner,q0,r]))
                booth.face(col,*([r,tip,q0]if sign>0 else [r,q0,tip]))
    booth.finish()
    fine.finish()


def assemble(e):
    recreation(e)
    marker(e)
    boundary(e)
    entrance(e)


if __name__=="__main__":
    build("omarjuegos",PLAN,assemble,{**PALETTE,"Soil bed":("Concrete","796047")},GROUPS)
