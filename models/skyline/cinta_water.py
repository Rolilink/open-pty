"""Cinta Costera marine landmarks. See clubdeyates.md and puertofiscal.md."""
# SPDX-License-Identifier: CC0-1.0
import json
import random
from math import ceil, dist
from shapely import Polygon, box, union_all, set_precision, constrained_delaunay_triangles
from cinta import bar, blend, disk, left, positive, shift, taper, unit, Part, ROOT, kit
from cinta_boats import FINISHES, fleet, strap
from cinta_host import build

PLAN=json.loads((ROOT/"cinta_water.plan.json").read_text())
GROUPS=["Landing decks","Pilework","Vessel hulls","Wheelhouses","Rails and fittings",
        "Protective apron","Port structures"]


def slanted(part,mat,a,b,width,z1,z2,thickness,close_end=True):
    v=left(unit(a,b))
    top=[(*shift(p,v,width*f),z) for p,z,f in
         [(a,z1,-.5),(b,z2,-.5),(b,z2,.5),(a,z1,.5)]]
    bottom=[(x,y,z-thickness) for x,y,z in top]
    part.face(mat,*top)
    part.face('Wire',*bottom[::-1])
    for i in range(4):
        if i==2 and not close_end:continue
        part.face(mat,bottom[i-1],bottom[i],top[i],top[i-1])


def arm(e,ref):
    shape=Polygon(e.way(ref))
    if ref=="w1579460424":
        # Stop before the viaduct. Do not pave the highway above the arm.
        shape=shape.intersection(box(*e.local((-1742,1402)),*e.local((-1360,1200))))
    apron=Part(6,"Armor stone · "+ref)
    stones=Part(6,"Mid Rubble shelves · "+ref)
    blocks=Part(6,"Near Rough block edges · "+ref)
    rng=random.Random(int(ref[1:]))
    for poly in getattr(shape,"geoms",[shape]):
        if poly.area<1:continue
        outline=positive(list(poly.exterior.coords)[:-1])
        apron.prism('Waterline',outline,-1.82,-.28,'Break')
        # Fit rock clusters inside the OSM area. A second, finer field
        # keeps a broken edge without displacing the mapped waterline.
        x1,y1,x2,y2=poly.bounds
        for part,size in [(stones,3.4),(blocks,1.88)]:
            for i in range(ceil((x2-x1)/size)):
                for j in range(ceil((y2-y1)/size)):
                    p=(x1+(i+.51+rng.uniform(-.24,.24))*size,y1+(j+.54+rng.uniform(-.24,.24))*size)
                    r=size*rng.uniform(.38,.82)
                    ring=positive(disk(p,r,5,rng.random()))
                    if not poly.covers(Polygon(ring)):continue
                    top=min(.8,-.22+r*.37+rng.uniform(-.38,.37))
                    if top<-.23:continue
                    material=rng.choice(['Break','Stone','Block','Cut','Waterline'])
                    cap=shift(p,(rng.uniform(-.2,.2),rng.uniform(-.2,.2)),r)
                    taper(part,material,(*p,-.52),(*cap,top),r,.46*r,5)
    for part in (apron,stones,blocks):
        if part.faces:part.finish()


def gangway(e,base,small,p,q,w):
    a,b=e.local(p),e.local(q)
    start,end=e.ground(a)+.075,-.284
    slanted(base,'Block',a,b,w,start,end,.186)
    for side in [-1,1]:
        v=left(unit(a,b))
        u=shift(a,v,w*.46*side)
        t=shift(b,v,w*.46*side)
        strap(base,'Iron',(*u,start+.91),(*t,end+.91),.095)
        for f in (0,.25,.5,.75,1):
            point=blend(u,t,f)
            z=start*(1-f)+end*f
            taper(small,'Silver',(*point,z),(*point,z+.94),.046,.046,5)


def docks(e):
    bed=Part(1,"Pontoons · 16 mapped pier outlines")
    piles=Part(2,"Mid Piles and black fenders")
    details=Part(2,"Near Mooring bollards and deck joints")
    walks=Part(1,"Three landing ramps and slip")
    placed=[]
    # Dissolve shared edges between the finger piers and the main walks.
    # Keep the 16 original polygons untouched in the plan.
    decks=union_all([set_precision(Polygon(e.way(ref)),.01) for ref in e.area["refs"]
                     if e.features[ref]["tags"].get("man_made")=="pier"])
    for poly in getattr(decks,"geoms",[decks]):
        assert not poly.interiors
        edge=positive(list(poly.exterior.coords)[:-1])
        for tri in constrained_delaunay_triangles(poly).geoms:
            pts=positive(list(tri.exterior.coords)[:-1])
            bed.face('Deck',*[(x,y,-.46) for x,y in pts])
            bed.face('Bilge',*[(x,y,-1.54) for x,y in pts[::-1]])
        for j,(p,q) in kit.edges(edge):
            kit.wall(bed,'Bilge',p,q,-1.54,-.46)
            if dist(p,q)<.32:continue
            count=max(1,round(dist(p,q)/8))
            bar(piles,'Timber',p,q,.142,-.66,-.41,'Sandal')
            for i in range(count):
                a=blend(p,q,i/count)
                if any(dist(b,a)<2.8 for b in placed):continue
                placed.append(a)
                high=1.26 if len(placed)%4==0 else .16
                piles.prism('Wire',disk(a,.157,7),-1.85,high,'Salt')
                details.prism('Salt',disk(a,.171,7),high-.18,high+.06)
                details.prism('Rubber',disk(a,.218,7),-1.15,-.54)
            if dist(p,q)>6:
                normal=left(unit(p,q))
                for i in range(1,ceil(dist(p,q)/1.25)):
                    a=blend(p,q,i/ceil(dist(p,q)/1.25))
                    bar(details,'Timber',a,shift(a,normal,.48),.047,-.47,-.439)
    for a,b,w in [((-927.8,-143.9),(-916.3,-137),1.92),
                  ((-924.1,.4),(-916.5,-11.1),1.83),
                  ((-529.7,-282.2),(-538.4,-277.7),1.71)]:
        gangway(e,walks,details,a,b,w)
    # The slip is a node. Its run and the parallel guides are estimates.
    pt=e.node('n1600443710')
    a,b=shift(pt,(-.27,-.96),5.5),shift(pt,(.27,.96),12)
    top=e.ground(a)+.06
    slanted(walks,'Block',a,b,7,top,-1.63,.23)
    for i in (-1,1):
        d=left(unit(a,b))
        slanted(details,'Silver',shift(a,d,i*1.7),shift(b,d,i*1.7),.22,top+.08,-1.55,.13)
    for part in (bed,piles,details,walks):part.finish()
    arm(e,'w890013917')


def wharf(e):
    jetty=e.way('w1294996031')
    wharf=Part(1,"Fiscal wharf · w1294996031")
    piles=Part(2,"Pier bents and terminal fenders")
    braces=Part(2,"Mid Pile collars and stair")
    rails=Part(2,"Near Jetty rails and bollards")
    cover=Part(7,"Roof · w1294996030 and canopy columns")
    beams=Part(7,"Mid Market pier canopy frame")
    trim=Part(7,"Near Market pier ridge and roof seams")
    deck=.945
    wharf.prism('Block',positive(jetty),.38,deck,'Curb')
    origin=jetty[0]
    u=unit(origin,jetty[1])
    v=left(u)
    def at(x,y):
        return shift(shift(origin,u,x),v,-y)
    end=dist(origin,jetty[1])
    for y in (.93,13.97):
        bar(piles,'Stone',at(1.25,y),at(end-1.4,y),.52,.05,.425)
    for i in range(19):
        x=1.25+(end-2.65)*i/18
        bar(piles,'Break',at(x,.28),at(x,14.52),.84,.025,.44)
        if i:
            for y in (.93,13.97):
                strap(braces,'Stone',(*at(prev,y),-1.09),(*at(x,y),.078),.244)
                if i%2:
                    strap(braces,'Timber',(*at(prev,y+.36),.078),(*at(x,y+.36),-1.09),.174)
        prev=x
        for y in (1,7.3,13.9):
            a=at(x,y)
            piles.prism('Stone',disk(a,.42,7),-1.935,.28)
            braces.prism('Break',disk(a,.506,7),-.766-.08*(i%4),-.44)
            braces.prism('Waterline',disk(a,.458,7),-1.52,-1.019-.027*(i%5))
            if y==7.3:continue
            if i%2==1:
                taper(braces,'Rubber',(*a,-1.6),(*a,deck+.36),.28,.27,7)
                rails.prism('Sandal',disk(a,.31),deck+.29,deck+.43)
        if 0<i<=16:
            for y in (6.74,11.74):
                a=at(max(3,x),y)
                cover.prism('Iron',disk(a,.145,5),deck,deck+2.87)
                braces.prism('Ochre',disk(a,.166,5),deck,deck+.82)
            bar(beams,'Silver',at(x,6.2),at(x,12.56),.19,deck+2.52,deck+2.74)
            for s in [1,-1]:
                strap(beams,'Iron',(*at(x,9.2),deck+2.82),(*at(x,9.2+s*2.45),deck+2.29),.104)
        if i%2==0:
            for y in (1.35,14.24):
                a=at(x,y)
                rails.prism('Iron',disk(a,.16),deck,deck+.35)
                rails.prism('Silver',disk(a,.23),deck+.31,deck+.39)
    # OSM describes the roof as a 3 m structure on layer 1. Use that
    # local height above the working deck, keeping the shed open below it.
    cover.prism('Roof',positive(e.way("w1294996030")),deck+2.77,deck+3,'Block')
    for i in range(1,30):
        x=6.3+i*2.94
        bar(trim,'Silver',at(x,6.31),at(x,12.23),.058,deck+2.98,deck+3.049)
    for i in range(8):
        x=9+i*11.75
        a=at(x,2.24)
        taper(beams,'Silver',(*a,deck),(*a,deck+3.82),.103,.06,6)
        bar(trim,'Salt',shift(a,u,-.35),shift(a,u,.35),.22,deck+3.7,deck+3.86)
    for sector in [24,65]:
        for step in range(7):
            a=at(sector+step*.36,15.82)
            b=at(sector+step*.36,17.24)
            z=deck-step*.266
            bar(braces,'Block',a,b,.381,z-.24,z)
    for obj in (wharf,piles,braces,rails,cover,beams,trim):obj.finish()
    arm(e,"w1579460424")
def port_shed(e):
    """Open landing and truss screen on the land end of the fishing pier."""
    ring=e.way("w1294996029")
    a=ring[0]
    u=unit(a,ring[1])
    v=left(u)
    def p(x,y):return shift(shift(a,u,x),v,-y)
    base=Part(7,"Shore landing · w1294996029")
    frame=Part(7,"Mid Port hall trusses")
    detail=Part(7,"Near Port shed slats and safety paint")
    base.prism('Stone',positive(ring),.37,1.056,'Deck')
    # The ground rises on the inland side. Meet it with an inset room.
    bar(base,'Block',p(.32,13),p(16,13),25.36,1.056,4.22)
    bar(base,'Stone',p(1.12,13),p(35.56,13),25.42,4.21,4.79)
    bar(base,'Iron',p(1.32,13),p(20,13),24.42,4.79,7.69)
    for side in (-1,1):
        slanted(base,'Block',p(18.05,13+side*13.18),p(18.05,13),
                36.39,7.87,9.57,.31,close_end=False)
    for i in range(8):
        y=1.01+i*3.45
        a1=p(34.92,y)
        frame.prism('Stone',disk(a1,.295,6),1,4.24)
        detail.prism('Ochre',disk(a1,.305,6),1.74,2.27)
        h=9.21-abs(13-y)*.13
        frame.prism('Iron',disk(a1,.13,5),4.79,h)
        if i:
            q=p(34.92,y-3.45)
            strap(frame,'Silver',(*q,4.83),(*a1,h-.12),.17)
    for z in (5.22,5.72):
        bar(detail,'Iron',p(34.92,1.01),p(34.92,25.16),.094,z,z+.12)
    for x in (18,24,30):
        for y in (1,25):
            bar(frame,'Stone',p(x,y),p(x+.45,y),.47,1.0,7.57)
    for i in range(14):
        x=1.3+i*2.58
        for side in (-1,1):
            strap(detail,'Silver',(*p(x,13),9.58),(*p(x,13+side*13.16),7.885),.062)
    for part in (base,frame,detail):part.finish()


def access(e,base):
    deck=Part(7,"Market bridge · w695719448 and w1315437692")
    stair=Part(7,"Mid Market stair flights and piers")
    rail=Part(7,"Near Footbridge truss and rails")
    lo,hi=base+4.05,base+5.69
    def span(a,b,z,covered=False):
        bar(deck,'Stone',a,b,2.81,z-.48,z,'Block')
        left_side=left(unit(a,b))
        for j in (-1,1):
            c,d=[shift(s,left_side,1.303*j) for s in (a,b)]
            bar(stair,'Block',c,d,.185,z,z+.35)
            for dz in (.56,.85,1.065):
                bar(rail,'Iron',c,d,.065,z+dz,z+dz+.077)
            count=round(dist(a,b)/2.21)
            for i in range(count):
                q=blend(c,d,i/count)
                r=blend(c,d,(i+1)/count)
                taper(stair,'Silver',(*q,z+.31),(*q,z+(2.31 if covered else 1.12)),.074,.074,4)
                if covered:
                    strap(rail,'Iron',(*q,z+.46),(*r,z+2.23),.124)
        if covered:
            bar(deck,'Wire',a,b,3.08,z+2.25,z+2.49,'Silver')
    def run(a,b,za,zb,n):
        for j in range(n):
            t=za+(zb-za)*(j+1)/n
            bar(stair,'Stone',blend(a,b,j/n),blend(a,b,(j+1)/n),1.76,t-.47,t,'Block')
        for s in (1,-1):
            v=left(unit(a,b))
            c,d=shift(a,v,s*.82),shift(b,v,s*.82)
            strap(stair,'Wire',(*c,za+.91),(*d,zb+.91),.088)
            for i in range(5):
                t=za+(zb-za)*i/4
                q=blend(c,d,i/4)
                taper(rail,'Silver',(*q,t-.08),(*q,t+.96),.056,.056,4)
    a,b=e.way("w695719448")
    c,d=e.way("w1315437692")
    span(a,b,hi,True)
    span(c,d,lo)
    run(c,b,lo,hi,11)
    q,r,s,t=e.way("w1256129964")
    run(q,r,e.ground(q)+.036,base+2.24,16)
    bar(stair,'Block',r,s,1.83,base+1.84,base+2.24)
    run(s,t,base+2.24,lo,12)
    q,_=e.way("w1256129965")
    run(q,a,e.ground(q)+.06,hi,36)
    for q,level in ((a,hi),(b,hi),(c,lo)):
        deck.prism('Stone',disk(q,.38,8),e.ground(q)-.17,level-.29)
    for part in (deck,stair,rail):part.finish()



def market(e):
    """Two storeys, low side roofs and a raised central ridge from the photos."""
    ring=e.way("w146827049")
    foot=Part(7,"Mercado de Mariscos · w146827049")
    bays=Part(7,"Mid Arcades and clerestory")
    hardware=Part(7,"Near Screens and roof trim")
    u=unit(ring[1],ring[4])
    v=left(u)
    def p(x,y):
        return shift(shift(ring[1],u,x),v,y)
    def shell(part,mat,x1,x2,y1,y2,lo,hi,top=None):
        part.prism(mat,[p(x1,y1),p(x2,y1),p(x2,y2),p(x1,y2)],lo,hi,top)
    base=max(map(e.ground,ring))+.06
    foot.prism('Stone',positive(ring),min(map(e.ground,ring))-.11,base,'Plaster')
    # Recessed dark floor and tall overhang, with actual clearance at the arcades.
    shell(foot,'Cabin',2.76,35.65,1.72,33.32,base,base+3.34)
    shell(foot,'Plaster',.21,36.89,.35,35.35,base+3.34,base+4.16)
    shell(foot,'Sky glass',1.2,36.48,.93,34.9,base+4.16,base+6.25)
    shell(foot,'Plaster',.35,36.89,.35,35.35,base+6.25,base+7.17)
    # OSM tags a flat roof. Preserve the lower flat wings. The photograph
    # shows a higher blue ridge over the middle of the hall.
    shell(foot,'Indigo',.18,37.01,.19,35.54,base+7.17,base+7.53,'Beam')
    for x in [.76,36.5]:
        for i in range(8):
            y=1.04+4.8*i
            shell(bays,'Plaster',x-.29,x+.295,y-.26,y+.26,base,base+3.38)
            shell(hardware,'Stone',x-.34,x+.34,y-.3,y+.3,base,base+.62)
    for i in range(8):
        x=2.35+i*4.64
        for y in (1,34.8):
            shell(bays,'Plaster',x-.25,x+.25,y-.325,y+.325,base,base+7.1)
            for j in (1.12,2.25,3.37):
                if x+j>36.2:continue
                shell(hardware,'Beam',x+j-.048,x+j+.048,y-.31,y+.31,base+4.04,base+6.4)
    mid=18.99
    shell(foot,'Plaster',.16,36.6,mid-8.9,mid+8.9,base+7.53,base+9.8)
    # Side piers run from the ground to the soffit. The central bay
    # projects forward of the recessed upper window bands.
    for sign in (-1,1):
        y=mid+sign*7.85
        shell(bays,'Plaster',-.145,2.86,y-1.14,y+1.14,base,base+9.78)
        shell(bays,'Plaster',-.17,.48,mid+sign*3.79-.455,mid+sign*3.79+.455,base,base+9.8)
        for z0,z1 in [(4.16,6.33),(7.18,9.45)]:
            shell(bays,'Cabin',-.19,-.125,y-.67,y+.67,base+z0,base+z1)
        shell(bays,'Indigo',-.49,36.89,y-.164,y+.164,base+9.27,base+9.58)
    for z0,z1 in [(0,3.36),(4.04,6.29),(7.15,9.44),(9.84,10.65)]:
        shell(bays,'Cabin',.015,.49,mid-3.53,mid+3.53,base+z0,base+z1)
        for j in (-1.21,1.21):
            shell(bays,'Plaster',-.16,.14,mid+j-.084,mid+j+.084,base+z0,base+z1)
        for j in range(1,6):
            z=z0+(z1-z0)*j/6
            shell(hardware,'Silver',-.061,.09,mid-3.51,mid+3.51,base+z,base+z+.053)
    for z in (3.34,6.27,9.43):
        shell(bays,'Plaster',-.243,.49,mid-4.12,mid+4.12,base+z,base+z+.57)
    for x in (.15,36.5):
        h=.07 if x<1 else -.07
        fa,fb,fc=(*p(x,mid+9.1),base+9.74),(*p(x,mid-9.1),base+9.74),(*p(x,mid),base+12.86)
        foot.face('Plaster',*( [fa,fb,fc] if h>0 else [fb,fa,fc] ))
    for side in (-1,1):
        a,b=p(17.61,mid+side*10.04),p(17.61,mid)
        slanted(foot,'Indigo',a,b,38.92,base+9.83,base+13.09,.402,close_end=False)
        for j in range(1,5):
            y=mid+side*2*j
            z=base+13.09-3.26*(2*j/10.04)
            shell(hardware,'Sky glass',-1.79,37.06,y-.047,y+.047,z-.05,z+.04)
        strap(bays,'Indigo',(*p(-1.89,mid+side*10.04),base+9.55),
              (*p(-1.89,mid),base+12.81),.44)
    for i in range(7):
        x=2.3+5.32*i
        hardware.prism('Wire',disk(p(x,mid),.36,9),base+12.79,base+13.44)
        hardware.prism('Silver',disk(p(x,mid),.54,9),base+13.41,base+13.65,'Iron')
    ann=e.way('w1315437690')
    foot.prism('Plaster',positive(ann),min(map(e.ground,ann))-.15,base+3.07)
    bays.prism('Indigo',positive(ann),base+3.06,base+3.42,'Indigo')
    for i in range(4):
        q,r=blend(ann[0],ann[1],(i+.08)/4),blend(ann[0],ann[1],(i+.86)/4)
        bar(bays,'Cabin',q,r,.11,base+.31,base+2.59)
    for part in (foot,bays,hardware):part.finish()
    access(e,base)


def waterfront(e):
    if e.id=='clubdeyates':
        docks(e)
    else:
        wharf(e)
        port_shed(e)
        market(e)
    fleet(e)


def generate(name):
    build(name,PLAN,waterfront,FINISHES,GROUPS)
