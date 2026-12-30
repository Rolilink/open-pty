"""Eastern Cinta Costera. Shared path cross-sections with the Calidonia park."""
# SPDX-License-Identifier: CC0-1.0
from math import sin, cos, pi, tau, ceil, dist
import json
from random import Random
from types import SimpleNamespace
from shapely import Polygon, LineString, Point, box, union_all, set_precision
from shapely import constrained_delaunay_triangles, get_parts
from cinta import (Part, ROOT, Spine, bar, blend, direction, disk, left, positive,
                   shift, taper, unit, promenade, coast, furniture, trees, kit)
from cinta_host import build
from cinta_boats import strap
import cinta_games
import cinta_bridges
import cinta_paths

PLAN=json.loads((ROOT/"cinta_east.plan.json").read_text())
FINISHES={"Silver":("Metal","b8c5c6"),"Sage":("Paint","85af62"),"Burgundy":("Metal","882e46"),
          "Bougainvillea":("Paint","d84277"),"Pool":("Glass","47b7be"),
          "Paving":("Concrete","cbc5b6"),"Laguna":("Paint","449a92"),
          "Silt":("Concrete","a5a6a0"),"Sky":("Glass","91dce7"),
          "Rose":("Concrete","dbab88"),"Basalt":("Concrete","667984"),
          "Plank":("Concrete","d2b58e"),"Foliage":("Paint","32623d"),
          "Tangerine":("Paint","e66a33")}
GROUPS=["Promenade and paths","Crossings","Sports and water",
        "Lawns and parking","Gardens","Seats and lighting","Shore and trees"]


def terrain_patch(e,part,shape,color,z,step=10):
    """Tile the surface to avoid long triangles crossing a grade change."""
    shape=set_precision(shape.buffer(0),.02)
    if shape.is_empty:return
    x1,y1,x2,y2=shape.bounds
    for i in range(ceil((x2-x1)/step)):
        for j in range(ceil((y2-y1)/step)):
            x,y=x1+i*step,y1+j*step
            patch=shape.intersection(box(x,y,x+step,y+step))
            for poly in get_parts(patch):
                if poly.area<.006:continue
                for tri in constrained_delaunay_triangles(poly).geoms:
                    if tri.area<.0008:continue
                    ring=positive(list(tri.exterior.coords)[:-1])
                    part.face(color,*[(*a,e.ground(a)+z) for a in ring])


def landscape(e):
    fields=Part(4,"Lawns · park polygons")
    # OSM parks can contain parking and paved spaces. Subtract those
    # polygons instead of placing grass on top of the apron.
    cut=[Polygon(e.way(k)).buffer(0) for k in e.area["parking"]]
    if e.id=="cintacanchas":
        cut.extend(Polygon(e.way(k)).buffer(0) for k in
                   (300885905,300885906,300885907,695647252,695647254,691263851))
    if e.id=="cintaplaza":
        cut.extend(Polygon(e.way(k)).buffer(0) for k in (553375374,696723212,553375375))
    used=union_all(cut)
    for i,k in enumerate(e.area["green"]):
        shape=Polygon(e.way(k)).buffer(0).difference(used)
        if "clip" in e.area:
            a,b=e.area["clip"]
            shape=shape.intersection(box(a-e.area["base"][0],-650,b-e.area["base"][0],650))
        if shape.is_empty:continue
        terrain_patch(e,fields,shape,("Meadow","Mint","Sage","Garden")[i%4],.118)
        used=used.union(shape)
    fields.finish()

    # Layout and colours are illustrative. Mask the winding service
    # lanes, with each painted stall contained by its parking polygon.
    if e.area["parking"]:
        asphalt=Part(4,"Parking aprons")
        paint=Part(4,"Mid Bay markings and wheel stops")
        details=Part(4,"Near Bollards and perimeter inlay")
        for k in e.area["parking"]:
            lot=Polygon(e.way(k)).buffer(0)
            terrain_patch(e,asphalt,lot,"Silt",.163)
            bounds=list(lot.minimum_rotated_rectangle.exterior.coords)
            a,b=max(zip(bounds,bounds[1:]),key=lambda t:dist(*t))
            u=unit(a,b)
            v=left(u)
            centre=tuple(lot.centroid.coords[0])
            if sum((c-d)*s for c,d,s in zip(centre,a,v))<0:v=(-v[0],-v[1])
            def at(x,y):return shift(shift(a,u,x),v,y)
            depth=lot.minimum_rotated_rectangle.area/dist(a,b)
            i=0
            for side in (-1,1):
                lo=.55 if side==1 else depth-.55
                if depth<12 and side==-1:continue
                for j in range(1,int(dist(a,b)/2.66)):
                    p,q=at(j*2.66,lo),at(j*2.66,lo+4.7*side)
                    if not lot.covers(LineString([p,q]).buffer(.29)):continue
                    strap(paint,"Chalk",(*p,e.ground(p)+.054+.163),(*q,e.ground(q)+.054+.163),.087)
                    t=at(j*2.66+1.33,lo+.68*side)
                    if not lot.covers(Point(t).buffer(.79)):continue
                    h=e.ground(t)
                    bar(details,"Block",shift(t,u,-.72),shift(t,u,.72),.145,h+.13,h+.287)
                    if j%6==0:
                        taper(details,"Ochre",(*t,h+.26),(*t,h+1.08),.091,.084,6)
                    i+=1
            if i==0:
                ring=list(lot.exterior.coords)
                for p,q in zip(ring,ring[1:]):
                    if dist(p,q)<.32:continue
                    strap(paint,"Chalk",(*p,e.ground(p)+.205),(*q,e.ground(q)+.205),.083)
        for part in (asphalt,paint,details):
            if part.faces:part.finish()


def flowers(e):
    rng=Random(7103)
    hedge=Part(5,"Mid Planting beds")
    fine=Part(5,"Near Hibiscus and flowering shrub clusters")
    for x,z,dx,dz in e.area["gardens"]:
        p=e.local((x,z))
        u=(dx,-dz)
        v=left(u)
        h=e.ground(p)
        bar(hedge,"Cut",shift(p,u,-1.75),shift(p,u,1.75),.78,h-.175,h+.238)
        for i in range(6):
            a=shift(shift(p,u,-1.43+i*.565),v,rng.uniform(-.07,.07))
            ht=h+rng.uniform(.47,.71)
            taper(hedge,("Foliage","Fern","Moss")[i%3],(*a,h+.185),(*a,ht),.411,.265,5)
            for j in range(3):
                b=shift(a,direction(i*.73+j*tau/3),.19)
                c=shift(b,v,.033)
                taper(fine,rng.choice(("Hibiscus","Bougainvillea","Petal")),(*b,ht-.07),(*c,ht+.055),.058,.093,5)
    for part in (hedge,fine):
        if part.faces:part.finish()


def vehicles(e):
    bodies=Part(4,"Mid Illustrative vehicles in marked spaces")
    glass=Part(4,"Near Wheels, windows and lamp lenses")
    for i,(x,z,dx,dz) in enumerate(e.area.get("cars",[])):
        c=e.local((x,z))
        u=(dx,-dz)
        v=left(u)
        def f(a,b):return shift(shift(c,u,a),v,b)
        h=e.ground(c)+.184
        paint=("Chalk","Plaster","Iron","Cap","Red","Block","Beam","Tangerine","Rain")[i%9]
        length=3.63+i%4*.175
        body=length/2
        top=h+1.29+.08*(i%4)
        if e.id=="cintamiramar":
            a,b=f(-2.16,-1.21),f(2.16,-1.21)
            strap(glass,"Chalk",(*a,e.ground(a)+.215),(*b,e.ground(b)+.215),.067)
        # Low angled hood, taller roof over the rear passengers.
        def ring(a,b,w,z):
            return [(*f(s,t),z) for s,t in [(a,-w),(b,-w),(b,w),(a,w)]]
        tire=ring(-body+.14,body-.12,.792,h+.106)
        sill=ring(-body,body,.91,h+.664)
        lights=ring(-body+.09,body-.096,.897,h+.799)
        boot=ring(-body+.24,body-.71,.832,h+.816)
        cap=ring(-body+.32+(i%3)*.13,body-1.33,.696,top)
        for a,b,color in ((tire,sill,paint),(sill,lights,paint),(lights,boot,paint),(boot,cap,"Recess")):
            for j in range(4):bodies.face(color,a[j-1],a[j],b[j],b[j-1])
        bodies.face(paint,*cap)
        bodies.face("Iron",*tire[::-1])
        for sign in (-1,1):
            for pos in (-body+.69,body-.64):
                p=f(pos,sign*.849)
                bar(glass,"Iron",shift(p,u,-.24),shift(p,u,.24),.142,h-.047,h+.378)
            for pos,color in ((-body,"Hibiscus"),(body,"Seat")):
                bar(glass,color,f(pos,sign*.56),f(pos,sign*.792),.076,h+.53,h+.699)
            strap(glass,paint,(*f(-.29,sign*.842),h+.799),(*f(-.29,sign*.698),top),.086)
    for part in (bodies,glass):
        if part.faces:part.finish()


def sports(e):
    cinta_games.build(e)
    # The unclassified outer pitch w695647252 is the surround.
    # Use the tagged inner w695647251 to orient one singles court.
    ring=e.way(695647252)
    inner=e.way(695647251)
    centre=tuple(Polygon(inner).centroid.coords[0])
    u=unit(blend(inner[0],inner[-1],.5),blend(inner[2],inner[3],.5))
    v=left(u)
    def p(x,y):return shift(shift(centre,u,x),v,y)
    grade=max(e.ground(a) for a in ring+[centre])+.24
    apron=Part(3,"Tennis · w695647251 and surround")
    lines=Part(3,"Mid Singles court, service boxes and net")
    net=Part(3,"Near Tennis net weave")
    apron.prism("Clay",positive(ring),min(map(e.ground,ring))-.066,grade,"Turf")
    bar(apron,"Lagoon",p(-10.7,0),p(10.7,0),7.49,grade,grade+.029)
    for y in (-3.62,0,3.62):
        end=5.7 if y==0 else 10.54
        bar(lines,"Chalk",p(-end,y),p(end,y),.064,grade+.026,grade+.049)
    for x in (-10.46,-5.7,5.7,10.46):
        bar(lines,"Chalk",p(x,-3.65),p(x,3.65),.063,grade+.026,grade+.052)
    def h(y):return grade+.941+.121*(y/4.45)**2
    for y in (-4.45,4.45):
        a=p(0,y)
        taper(lines,"Screen",(*a,grade),(*a,h(y)+.072),.085,.07)
    for j in range(14):
        y=-4.45+j*8.9/14
        y1=-4.45+(j+1)*8.9/14
        strap(lines,"Chalk",(*p(0,y),h(y)),(*p(0,y1),h(y1)),.043)
    for j in range(-35,36):
        y=j*.124
        taper(net,"Iron",(*p(0,y),grade+.085),(*p(0,y),h(y)),.012,.012,4)
    for j in range(8):
        z=grade+.093+.1*j
        bar(net,"Iron",p(0,-4.44),p(0,4.44),.016,z,z+.016)
    for part in (apron,lines,net):part.finish()
    # The tagged pool and pedestrian apron retain their separate outlines.
    pool=e.way(691263851)
    water=Part(3,"Pool · w691263851")
    paving=Part(3,"Mid Paving and coping")
    trim=Part(3,"Near Pool stair and shade")
    shell=Polygon(pool).buffer(0)
    surround=Polygon(e.way(695647254)).buffer(0)
    h=max(map(e.ground,pool))+.26
    terrain_patch(e,water,surround.difference(shell),"Paving",.227,5)
    water.prism("Block",positive(pool),min(map(e.ground,pool))-.13,h,"Pool")
    for (i,(a,b)) in kit.edges(pool):
        bar(paving,"Chalk",a,b,.48,h-.07,h+.19,"Plaster")
        if i%4:
            continue
        dx=left(unit(a,b))
        if shell.contains(Point(shift(a,dx,.28))):dx=(-dx[0],-dx[1])
        t=shift(a,dx,1.42)
        if not surround.contains(Point(t)):continue
        taper(trim,"Iron",(*t,e.ground(t)+.19),(*t,h+2.45),.061,.05)
        taper(trim,"Laguna" if i%8 else "Chalk",(*t,h+2.11),(*t,h+2.5),1.31,.11,8)
    a,b=pool[:2]
    for d in (.32,.52):
        t=blend(a,b,d)
        taper(trim,"Silver",(*t,h-.06),(*t,h+.76),.05,.05)
    for part in (water,paving,trim):part.finish()


def east(e):
    e.extension=True
    points=e.way
    e.way=lambda key:points(key if isinstance(key,str) and key.startswith(("w","n")) else "w"+str(key))
    e.node=lambda key:points("n"+str(key))[0]
    e.area["replace"]=e.area["replaces"]
    if "range" in e.area:
        promenade(e)
    cinta_paths.build(e)
    if e.area.get("bridge"):
        cinta_bridges.build(e)
    if e.id=="cintacanchas":sports(e)
    if e.id=="cintaplaza":
        from cinta_democracia import plaza, crossing
        crossing(e)
        plaza(e,terrain_patch)
    landscape(e)
    flowers(e)
    vehicles(e)
    if e.area["seats"]:furniture(e)
    trees(e)
    for key,a,b in e.area["shores"]:
        shore=SimpleNamespace(way=e.way,ground=e.ground,area=dict(shoreRef=key,shore=(a,b)))
        coast(shore)


def generate(name):
    build(name,PLAN,east,FINISHES,GROUPS)
