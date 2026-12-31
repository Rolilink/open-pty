"""Parque Omar. Mapped trees and two woods with sampled shade groups.
The additional plant positions and species are scenery estimates only.
The original source plan is immutable. See omarbosque.md for evidence.
"""
# SPDX-License-Identifier: CC0-1.0
from math import cos, dist, pi, sin, tau
from pathlib import Path
from random import Random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shapely import Point, prepare, union_all
from cinta import Part, Spine, bar, direction, disk, left, shift, taper
from cinta_host import build
from omar import PALETTE, PLAN, features, masks, shape, trace
from omarjuegos import GATE

GROUPS=["Mapped trees","Woodlots","Path shade","Slopes","Palms","Ground cover","Interpretation"]
GREEN={
    "Deep":("Paint","2c5a3a"), "Green":("Paint","428243"),
    "Linden":("Paint","649343"), "Amber":("Paint","969d4f"),
    "Litter":("Concrete","826949"), "Mulch":("Concrete","73604a"),
    "Shadow":("Paint","598449"), "Tufts":("Paint","91b465"),
    "Bromelia":("Paint","c46049"), "Olive bark":("Concrete","776449"),
}
SWATCH=[("Shade","Canopy","Young leaf"),("Deep","Green","Linden"),
        ("Understory","Mango","Moss"),("Deep","Linden","Amber"),
        ("Understory","Olive","Linden"),("Deep","Frond","Young leaf")]


def plants(e,rng):
    """Densest at woodlots, beside the circuit and in uneven lawn clusters."""
    reserve=[Point(e.local(GATE)).buffer(3.18)]
    for pt in ([1343.84,-3026.08],[1344.47,-3030.12]):
        reserve.append(Point(e.local(pt)).buffer(2.58))
    free=masks(e,extra=reserve)
    sites=[]
    def plant(p,group,radius,gap):
        if group>1 and (not free(p,1.457) or any(dist(p,q)<gap+.384*r for q,k,r in sites)):
            return
        sites.append((p,group,radius))
    for key in features(e,"natural","tree"):
        plant(e.node(key),1,rng.uniform(3.746,6.348),0)
    for key in features(e,"natural","wood"):
        woodland=shape(e,key).buffer(-1.448)
        x,y,u,v=woodland.bounds
        prepare(woodland)
        for j in range(326):
            p=rng.uniform(x,u),rng.uniform(y,v)
            if woodland.contains(Point(p)):
                plant(p,2,rng.uniform(4.524,7.992),5.09)
    # Intermittent verge trees outside the Vía Porras pickets. Preserve
    # the driveways and enough bare verge to see the masonry in between.
    for key in ("w1305138856","w1305138857","w1305138858"):
        line=Spine(trace(e,key))
        d=8.459
        while d<line.length-5.25:
            p=shift(line.at(d),(0,-1),rng.uniform(2.638,3.49))
            if free(p,.911):
                sites.append((p,3,rng.uniform(5.497,8.046)))
            d+=rng.uniform(9.763,18.282)
    # Strong foreground trees at the margin of the large play clearing.
    # Avoid both the equipment and the access paths.
    for coords,r in [((1072,-3219),8.624),((1064,-3238),7.826),
                     ((1096,-3251),7.597),((1105,-3221),6.863)]:
        sites.append((e.local(coords),3,r))
    park=shape(e,e.area["feature"]).buffer(-4.329)
    prepare(park)
    circuit=Spine(trace(e,"w48298501"))
    for j in range(546):
        d=circuit.length*(j+.27)/546
        side=(-1 if j%2 else 1)*rng.uniform(4.447,11.872)
        p=shift(circuit.at(d),left(circuit.tangent(d,3.277)),side)
        if park.contains(Point(p)):
            plant(p,3,rng.uniform(4.889,8.679),5.727)
    x,y,u,v=park.bounds
    for j in range(164):
        seed=rng.uniform(x,u),rng.uniform(y,v)
        if not park.contains(Point(seed)):
            continue
        for i in range(rng.randrange(8,24)):
            p=shift(seed,direction(rng.random()*tau),rng.uniform(0,58))
            if park.contains(Point(p)):
                plant(p,4,rng.uniform(4.77,8.447),7.589)
    print("MODEL trees",*[sum(k==group for _,k,_ in sites)for group in range(1,5)])
    return sites,free


def crown(part,rng,p,y,r,h,tone,n=6):
    """An irregular open fan of foliage over a darker pitched underside."""
    angle=rng.uniform(0,tau)
    peak=(*shift(p,direction(angle),r*.138),y+h)
    low=(*p,y-h*.578)
    rim=[(*shift(p,direction(angle+i*tau/n),r*rng.uniform(.857,1.132)),
          y+rng.uniform(-.417,.241)*h)for i in range(n)]
    for i,b in enumerate(rim):
        a=rim[i-1]
        part.face(tone[2 if i%5==2 else 1],a,b,peak)
        part.face(tone[0],b,a,low)


def mat(e,part,p,r,colour,dy,angle):
    hub=(*p,e.ground(p)+dy)
    ring=[(*q,e.ground(q)+dy)for q in disk(p,r,7,angle)]
    for i,q in enumerate(ring):
        part.face(colour,hub,ring[i-1],q)


def palm(part,fronds,p,y,theta,r):
    tip=shift(p,direction(theta),.985)
    top=y+1.43*r+1.87
    taper(part,"Olive bark",(*p,y-.181),(*tip,top),.29,.161,5)
    for i in range(10):
        a=theta+i*tau/10
        u=direction(a)
        v=left(u)
        h=top+r*(.296+.239*sin(3*a))
        bend=shift(tip,u,.383*r)
        end=(*shift(tip,u,.746*r),h-r*.312)
        mid=(*bend,h+.146)
        for sign in (-1,1):
            edge=(*shift(bend,v,sign*.109*r),h-.293)
            for t in [((*tip,top-.06),mid,edge),(mid,end,edge)]:
                fronds.face("Moss" if i%3 else "Frond",*(t if sign>0 else t[::-1]))


def assemble(e):
    rng=Random(204080447)
    sites,free=plants(e,rng)
    trunks=[Part(i,label)for i,label in enumerate(
        ["Mapped stems","Woodland clumps","Circuit canopy","Scattered hills"],1)]
    boughs=Part(3,"Mid Forks and uneven crowns")
    lobes=Part(4,"Near Secondary crowns")
    palms=Part(5,"Feather palms")
    mats=Part(6,"Near Mulch and shade on slopes")
    shrubs=Part(6,"Near Underplanting")
    markers=Part(7,"Near Botanical plaques")
    for j,(p,group,r) in enumerate(sites):
        y=e.ground(p)
        a=rng.random()*tau
        v=direction(a)
        mat(e,mats,p,min(r*.577,3.631),rng.choice(["Shadow","Shadow","Rough"]),.079,a)
        if j%4!=2:
            mat(e,mats,p,rng.uniform(.753,1.42),rng.choice(["Litter","Mulch"]),.137,a+.175)
        if group==4 and j%9==5:
            palm(palms,palms,p,y,a,r)
            continue
        trunk=trunks[group-1]
        tone=rng.choice(SWATCH)
        h=r*rng.uniform(.58,.982)+3.264
        q=shift(p,v,rng.uniform(.044,.294)*r)
        thickness=r*rng.uniform(.041,.082)
        taper(trunk,"Bark",(*p,y-.184),(*q,y+h),thickness,thickness*.535,5)
        crown(trunk,rng,q,y+h,r,rng.uniform(.324,.661)*r,tone,7)
        if j%4!=2 or group in (1,3):
            for sign in (-1,1):
                b=shift(q,direction(a+sign*rng.uniform(.89,1.94)),r*rng.uniform(.449,.822))
                step=rng.uniform(.328,.584)
                top=y+h+rng.uniform(-.205,.218)*r
                fork=shift(p,(q[0]-p[0],q[1]-p[1]),step)
                taper(boughs,"Bark",(*fork,y+step*h),(*b,top),thickness*.676,.094,5)
                crown(lobes,rng,b,top,r*rng.uniform(.598,.794),r*rng.uniform(.293,.546),tone,6)
            if group==3 or (group==2 and j%3==1):
                # Irregular crown carried across the end of another bough.
                b=shift(q,v,-r*.67)
                taper(lobes,"Bough",(*p,y+h*.472),(*b,y+h+.688),.185,.079,5)
                crown(lobes,rng,b,y+h+.632,r*.67,r*.454,tone,6)
        # Plaques are intentionally blank. No inferred species or dedications.
        if group==1 and free(shift(p,v,1.132),.492):
            m=shift(p,v,1.132)
            g=e.ground(m)
            taper(markers,"Steel",(*m,g-.071),(*m,g+1.283),.034,.032,6)
            for material,width,o in [("Slate",.094,.0),("Rain",.041,.062)]:
                b=shift(m,v,o)
                bar(markers,material,shift(b,left(v),-.346),shift(b,left(v),.346),width,g+.877+o,g+1.336-o)
        if j%3:
            continue
        for i in range(3):
            pt=shift(p,direction(a+i*.879),r*.472)
            if free(pt,.968):
                g=e.ground(pt)
                colour="Bromelia" if j%17==0 else "Tufts"
                crown(shrubs,rng,pt,g+.594,.967,.816,("Understory","Mango",colour),5)
    for part in [*trunks,boughs,lobes,palms,mats,shrubs,markers]:
        part.finish()


if __name__=="__main__":
    build("omarbosque",PLAN,assemble,{**PALETTE,**GREEN},GROUPS)
