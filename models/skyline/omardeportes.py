"""Parque Omar. Ten locally graded playing surfaces, seating and small nets.
Original geometry CC0-1.0. See omardeportes.md for sources and limits.
"""
from math import ceil, cos, dist, pi, sin, tau
from pathlib import Path
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shapely import LineString, Point, Polygon, constrained_delaunay_triangles, get_parts
from cinta import (Part, bar, blend, direction, disk, left, positive, shift,
                   taper, unit)
from cinta_host import build
from concordia import tube
from omar import PALETTE, PLAN, shape, trace

GROUPS=["Football","Baseball","Tennis","Basketball","Pools","Stands","Fencing"]
GRADES={p["key"]:p["grade"]for p in json.loads(
    Path(__file__).with_name("omar.grades.json").read_text())["pads"]}


def surface(part,mat,g,y):
    for p in get_parts(g):
        if p.area<.004:
            continue
        for tri in constrained_delaunay_triangles(p).geoms:
            if tri.area>.0005:
                part.face(mat,*[(*q,y)for q in positive(list(tri.exterior.coords)[:-1])])


class Field:
    def __init__(self,e,key,poly=None):
        self.key=key
        self.g=shape(e,key) if poly is None else poly
        box=self.g.minimum_rotated_rectangle
        self.center=box.centroid.coords[0]
        points=list(box.exterior.coords)
        a,b=max(zip(points,points[1:]),key=lambda edge:dist(*edge))
        self.u=unit(a,b)
        self.v=left(self.u)
        self.l=dist(a,b)
        self.w=box.area/self.l
        self.y=GRADES.get(key,e.ground(self.center))+.229
        self.exclusion=None

    def at(self,x=0,z=0):
        return shift(shift(self.center,self.u,x),self.v,z)

    def pad(self,part,col):
        g=self.g
        if self.exclusion is not None:
            g=g.difference(self.exclusion)
        surface(part,col,g,self.y)
        ring=positive(list(self.g.exterior.coords)[:-1])
        for a,b in zip(ring,ring[1:]+ring[:1]):
            if self.exclusion is not None and self.exclusion.intersects(LineString([a,b])):
                continue
            part.face("Block",(*a,self.y-.316),(*b,self.y-.316),(*b,self.y),(*a,self.y))

    def stripe(self,part,a,b,material="Line",w=.116,lift=.039):
        s=LineString([self.at(*a),self.at(*b)]).buffer(w/2,cap_style=2)
        if self.exclusion is not None:
            s=s.difference(self.exclusion)
        surface(part,material,s.intersection(self.g),self.y+lift)

    def rect(self,part,x,z,l,w,d=0):
        points=[(x+i*l/2,z+j*w/2)for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
        for i in range(4):
            self.stripe(part,points[i-1],points[i],lift=.033+.009*(i%2)+d)

    def hoop(self,part,x,z,r,start=0,end=tau,n=24):
        for i in range(n):
            def p(j):return (x+r*cos(start+(end-start)*j/n),z+r*sin(start+(end-start)*j/n))
            self.stripe(part,p(i),p(i+1),w=.121,lift=.056)


def pole(part,p,bottom,top,rad=.056,tint="Line"):
    taper(part,tint,(*p,bottom),(*p,top),rad,rad,6)


def soccer(e):
    turf=Part(1,"Three small pitches and shared grass field")
    chalk=Part(1,"Mid Goals and field markings")
    nets=Part(1,"Near Goal nets and stakes")
    for key in ("w204080444","w204080451","w204080455","w495835273"):
        f=Field(e,key)
        # A service way enters the polygon tagged for American football.
        # Preserve the open route and omit equipment across the road.
        shared=key=="w495835273"
        if shared:
            f.exclusion=LineString(trace(e,"w1264218047")).buffer(2.403)
        f.pad(turf,"Field")
        a,b=f.l*.441,f.w*.433
        count=12 if shared else 8
        for i in range(0,count,2):
            x0,x1=[-a+2*a*j/count for j in (i,i+1)]
            f.stripe(turf,(x0,0),(x1,0),"Mown",2*b,.021)
        if shared:
            for i in range(1,12):
                x=a*(i/6-1)
                f.stripe(chalk,(x,-b),(x,b),w=.169)
            f.rect(chalk,0,0,2*a,2*b)
            continue
        f.rect(chalk,0,0,2*a,2*b)
        f.stripe(chalk,(0,-b),(0,b))
        f.hoop(chalk,0,0,2.86)
        for side in (-1,1):
            x=a*side
            f.rect(chalk,x-2.193*side,0,4.387,10.407,.017)
            for sign in [-1,1]:
                p,q=f.at(x,1.93*sign),f.at(x+1.11*side,1.93*sign)
                pole(chalk,p,f.y,f.y+2.217,.071)
                tube(chalk,"Line",(*p,f.y+2.19),(*q,f.y+.066),.043)
                tube(chalk,"Line",(*p,f.y+.031),(*q,f.y+.031),.039)
            l,r=[f.at(x,1.93*u) for u in [-1,1]]
            tube(chalk,"Line",(*l,f.y+2.192),(*r,f.y+2.192),.073)
            for i in range(-6,7):
                u=i*.277
                tube(nets,"Path light",(*f.at(x,u),f.y+2.176),
                     (*f.at(x+1.096*side,u),f.y+.058),.014,4)
            for i in range(8):
                h=i*.26+.061
                q=x+1.11*side*(1-(h-.061)/2.127)
                tube(nets,"Path light",(*f.at(q,-1.93),f.y+h),(*f.at(q,1.93),f.y+h),.015,4)
    for obj in (turf,chalk,nets):
        obj.finish()


def baseball(e):
    f=Field(e,"w204080457")
    pitch=Part(2,"Ballpark · diamond and outfield")
    shelter=Part(2,"Mid Covered benches behind the wire")
    cage=Part(2,"Near Baseball fence cables")
    f.exclusion=shape(e,"w569029838").buffer(.31).union(shape(e,"w560133155").buffer(.22))
    f.pad(pitch,"Mown")
    home=e.local([1135.08,-3380.86])
    u=direction(2.745)
    v=left(u)
    def at(x,y):
        return shift(shift(home,u,x),v,y)
    infield=Polygon([at(x,y)for x,y in ((-3,-3),(22,-3),(22,22),(-3,22))])
    base=f.g.difference(f.exclusion)
    surface(pitch,"Infield",infield.intersection(base),f.y+.029)
    lawn=Polygon([at(x,y) for x,y in ((1.44,1.44),(16.6,1.44),(16.6,16.6),(1.44,16.6))])
    surface(pitch,"Field",lawn.intersection(base),f.y+.046)
    surface(pitch,"Infield",Point(at(9,9)).buffer(1.99,quad_segs=4),f.y+.064)
    for q in [home,at(18,0),at(0,18),at(18,18)]:
        pitch.prism("Line",disk(q,.453,4),f.y+.02,f.y+.112)
    for end in [at(60,0),at(0,53)]:
        g=LineString((home,end)).buffer(.084)
        surface(pitch,"Line",g.intersection(base),f.y+.082)
    # One low red kick wall faces the road. Leave the entry open.
    a,b=e.way(f.key)[:2]
    inward=unit(a,b)
    n=left(inward)
    if not f.g.contains(Point(shift(blend(a,b,.5),n,2))):
        n=shift((0,0),n,-1)
    def q(x,d=0):return shift(shift(a,inward,x),n,d)
    for start,end in [(2,21),(24,dist(a,b)-1.14)]:
        a0,b0=q(start),q(end)
        bar(shelter,"Fire clay",a0,b0,.238,f.y-.106,f.y+.523)
        for h in [.58,1.378,2.236,2.849]:
            bar(shelter,"Steel",a0,b0,.049,f.y+h,f.y+h+.057)
        count=ceil((end-start)/3.186)
        for j in range(count+1):
            p=blend(a0,b0,j/count)
            pole(shelter,p,f.y+.393,f.y+2.932,.058,"Iron")
        for j in range(ceil((end-start)/.491)):
            p=shift(a0,inward,j*.491)
            pole(cage,p,f.y+.491,f.y+2.872,.013,"Steel")
    for x in (5.8,14.7):
        pole(shelter,q(x,3.52),f.y,f.y+2.565,.088,"Steel")
        pole(shelter,q(x,1.16),f.y,f.y+2.565,.088,"Steel")
    # A slim cantilever reads from the path above the red plinth.
    bar(shelter,"Fire clay",q(4.37,1.959),q(16.16,1.959),4.677,f.y+2.468,f.y+2.715,"Cap")
    bar(shelter,"Masonry",q(4.335,-.401),q(16.195,-.401),.152,f.y+2.416,f.y+2.749)
    for x in (5.8,8.76,11.74,14.7):
        bar(cage,"Iron",q(x,-.39),q(x,4.25),.1,f.y+2.323,f.y+2.487)
        tube(cage,"Steel",(*q(x,1.165),f.y+1.804),(*q(x,.028),f.y+2.405),.055,5)
        if 7<x<14:
            pole(cage,q(x,1.16),f.y,f.y+2.479,.079,"Steel")
    for d in (1.452,2.396):
        bar(shelter,"Block",q(5.53,d),q(15.08,d),.491,f.y+.17,f.y+.538,"Timber")
        for x in (5.99,10.18,14.62):
            bar(shelter,"Steel",q(x,d-.219),q(x,d+.219),.13,f.y,f.y+.31)
    for part in (pitch,shelter,cage):
        part.finish()


def tennis(e):
    play=Part(3,"Tennis · paired and single apron")
    paint=Part(3,"Mid Baselines and nets")
    weave=Part(3,"Near Tennis weave")
    def court(f,at,l,w):
        # Leave real alleys around the central service building.
        apron=Polygon([at(x*l,y*w)for x,y in ((1,-1),(1,1),(-1,1),(-1,-1))])
        assert f.g.covers(apron)
        if f.exclusion is not None:
            assert apron.disjoint(f.exclusion)
        surface(play,"Court",apron,f.y+.028)
        u,v=l*.855,w*.851
        def line(a,b,d=.05):
            g=LineString([at(*a),at(*b)]).buffer(.051,cap_style=2)
            surface(paint,"Line",g,f.y+d)
        for sign in [-1,1]:
            for x in (u,.547*u):
                line((x*sign,-v),(x*sign,v),.074)
            for z in (v,v*.747):
                line((-u,z*sign),(u,z*sign))
        line((-u*.547,0),(u*.547,0))
        for q in (at(0,w*.945),at(0,-w*.945)):
            pole(paint,q,f.y,f.y+1.206,.047,"Iron")
        def strand(part,h,r,tint):
            for sign in (-1,1):
                tube(part,tint,(*at(0,w*.945*sign),f.y+h+.102),
                     (*at(0,0),f.y+h),r,4)
        strand(paint,1.021,.045,"Line")
        for j in range(5):
            strand(weave,.179+j*.171,.014,"Iron")
        for j in range(-15,16):
            p=at(0,w*.059*j)
            pole(weave,p,f.y+.119,f.y+1.024+abs(j)*.006,.013,"Iron")
    f=Field(e,"w204080449")
    f.exclusion=shape(e,"w562318525").buffer(.346)
    f.pad(play,"Shade cloth")
    for sign in (-1,1):
        def at(x,z):return f.at(sign*11.448+z,x)
        court(f,at,16.789,6.921)
    single=Field(e,"w495835281")
    single.pad(play,"Shade cloth")
    court(single,single.at,10.73,6.681)
    # Three tiny outlines have sport=tennis only. Preserve them as small
    # equipment pads. Do not scale them up to lie over the adjacent field.
    for key in ("w562318510","w562318515","w562318545"):
        pad=Field(e,key)
        pad.pad(play,"Turf")
        bar(paint,"Steel",pad.at(-1.23),pad.at(1.23),1.325,
            pad.y+.675,pad.y+.854,"Court")
        for x in (-.862,.862):
            bar(paint,"Iron",pad.at(x,-.516),pad.at(x,.516),.101,pad.y,pad.y+.737)
        bar(weave,"Curb",pad.at(0,-.674),pad.at(0,.674),.049,pad.y+.842,pad.y+1.002)
    for part in (play,paint,weave):
        part.finish()


def basketball(e):
    f=Field(e,"w314210135")
    slab=Part(4,"Basketball · keys and midcourt")
    posts=Part(4,"Mid Lane paint and backboards")
    hoops=Part(4,"Near Hoops and nets")
    f.pad(slab,"Court")
    a,b=f.l*.449,f.w*.449
    f.stripe(slab,(0,-b),(0,b))
    f.rect(posts,0,0,2*a,2*b)
    f.hoop(posts,0,0,1.694)
    for sign in (-1,1):
        x=a*sign
        f.stripe(slab,(x,0),(x-5.632*sign,0),"Key",4.571,.022)
        f.rect(posts,x-2.815*sign,0,5.611,4.571,.013)
        f.hoop(posts,x-5.631*sign,0,1.719)
        start=pi/2 if sign>0 else -pi/2
        f.hoop(posts,x-sign*1.478,0,6.028,start,start+pi)
        p=f.at(x+.696*sign)
        pole(posts,p,f.y,f.y+3.426,.109,"Iron")
        q=f.at(x-1.187*sign)
        tube(posts,"Steel",(*p,f.y+3.32),(*q,f.y+3.24),.084)
        c,d=[shift(q,f.v,v)for v in (-.917,.917)]
        bar(posts,"Masonry",c,d,.126,f.y+2.921,f.y+4.117)
        center=f.at(x-1.51*sign)
        ring=disk(center,.254,12)
        for i,pt in enumerate(ring):
            tube(hoops,"Rim",(*pt,f.y+3.058),(*ring[i-1],f.y+3.058),.032,5)
            tube(hoops,"Line",(*pt,f.y+3.059),(*blend(pt,center,.418),f.y+2.663),.012,4)
    for part in (slab,posts,hoops):
        part.finish()


def pools(e):
    lining=Part(5,"Pool surrounds · water and coping")
    lanes=Part(5,"Mid Lane ropes and ladders")
    floats=Part(5,"Near Alternating lane floats")
    for key,count in (("w562318532",5),("w603502631",2)):
        f=Field(e,key)
        f.pad(lining,"Seat")
        basin=f.g.buffer(-.392,join_style=2)
        surface(lining,"Pool",basin,f.y+.012)
        for j in range(1,count):
            v=f.w*(j/count-.5)
            c=LineString([f.at(-f.l,v),f.at(f.l,v)]).intersection(basin)
            a,b=c.coords[0],c.coords[-1]
            tube(lanes,"Line",(*a,f.y+.039),(*b,f.y+.039),.049,5)
            for i in range(1,int(c.length),2):
                pt=c.interpolate(i).coords[0]
                tube(floats,"Enamel" if 2<i<c.length-2 else "Rim",
                     (*shift(pt,f.u,-.259),f.y+.039),(*shift(pt,f.u,.259),f.y+.039),.068)
        for sign in (-1,1):
            u=(f.l/2-1.426)*sign
            for d in (-.331,.331):
                a,b=[f.at(u+d,t*sign)for t in (f.w/2-.617,f.w/2+.03)]
                for pt in a,b:
                    pole(lanes,pt,f.y-.072,f.y+.805,.042,"Chrome")
                tube(lanes,"Chrome",(*a,f.y+.803),(*b,f.y+.803),.045)
    for part in (lining,lanes,floats):
        part.finish()


def bleachers(e):
    stairs=Part(6,"Three mapped banks of seating")
    guard=Part(6,"Mid Back rails and aisles")
    for number in range(1305138859,1305138862):
        f=Field(e,"w"+str(number))
        field=Field(e,"w204080451" if number==1305138861 else "w204080444")
        if dist(f.at(0,-1),field.center)>dist(f.at(0,1),field.center):
            f.v=shift((0,0),f.v,-1)
        floor=field.y
        for i in range(5):
            d=f.w*((i+.5)/5-.5)
            a,b=f.at(-f.l*.499,d),f.at(f.l*.499,d)
            top=floor+.324*(i+1)
            bottom=min(e.ground(a),e.ground(b),floor)-.067
            bar(stairs,"Block",a,b,f.w*.2,bottom,top,"Curb")
            for sign in (-1,1):
                x=f.at(sign*.58,d-.203)
                q=f.at(sign*(f.l*.49-.429),d-.203)
                bar(guard,"Fire clay" if i%2 else "Shade cloth",x,q,.399,top,top+.098)
        v=f.w*.487
        for i in range(8):
            p=f.at(f.l*(i/7-.5)*.976,v)
            pole(guard,p,floor+1.487,floor+2.685,.053,"Steel")
        for h in (2.224,2.653):
            tube(guard,"Steel",(*f.at(-f.l*.491,v),floor+h),
                 (*f.at(f.l*.491,v),floor+h),.052)
    stairs.finish()
    guard.finish()


def fences(e):
    link=Part(7,"Open court borders")
    fine=Part(7,"Near Mesh bands and caps")
    for key in ("w204080449","w495835281","w314210135"):
        f=Field(e,key)
        ring=trace(e,key)
        for i,(a,b)in enumerate(zip(ring,ring[1:])):
            # Gaps for access on both long runs.
            for start,end in [(0,.411),(.589,1)] if dist(a,b)>f.l*.92 else [(0,1)]:
                x,z=blend(a,b,start),blend(a,b,end)
                count=ceil(dist(x,z)/3.72)
                # The next side owns the common corner post.
                for j in range(count+(end<1)):
                    p=blend(x,z,j/count)
                    pole(link,p,f.y-.162,f.y+2.897,.053,"Screen")
                    fine.prism("Curb",disk(p,.079,5),f.y+2.885,f.y+2.965)
                for h in (.02,1.39,2.812):
                    tube(link,"Screen",(*x,f.y+h),(*z,f.y+h),.042,5)
                for h in (.491,.951,1.856,2.311):
                    tube(fine,"Steel",(*x,f.y+h),(*z,f.y+h),.015,4)
    link.finish()
    fine.finish()


def assemble(e):
    soccer(e)
    baseball(e)
    tennis(e)
    basketball(e)
    pools(e)
    bleachers(e)
    fences(e)


if __name__=="__main__":
    build("omardeportes",PLAN,assemble,PALETTE,GROUPS)
