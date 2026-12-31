"""Street profiles of the Costa del Este towers. Never select these by height."""
# SPDX-License-Identifier: CC0-1.0
from math import cos, sin, radians
from shapely import Polygon, set_precision
from shapely.ops import orient

from block_towers import inset, shelf, street_piers
from centro_blender import make_poly, pieces
from east_parts import deck, face, hedge, line_piers, shade
from facade_parts import crown, fronts


def pearl(b,p,h):
    # Use the actual 27 corners of the bowed shaft. Carry the metre-wide
    # perimeter posts through groups of terraces. Avoid a cylindrical proxy.
    y, end = 20.3,h-3.26
    shade(b,p,4.67,setback=2.13)
    low = inset(p,.46)
    b.perimeter(low,4.67,y,6)
    for f in fronts(b,low,1.02):
        n = max(1,round(f.length/2.58))
        f.glazing(.017,.983,4.67,y,5,n,gap=.036,apron=.074)
        if f.length>3:
            f.strip(.032,.078,4.67,y,.34,2)
    shelf(b,p,y-.56,y,2,True)
    shell = inset(p,2.27)
    b.perimeter(shell,y,end,3)
    lip = inset(p,.27)
    rail = inset(p,.38)
    lines = fronts(b,shell,1.24)
    for f in lines:
        if f.length>4.2:
            line_piers(f,round(f.length/5.08),y,end,2.18,7,width=.63)
        else:
            f.strip(.035,.157,y,end,2.09,7)
    # Dark setbacks continue behind transparent-looking but opaque tinted rails.
    step = (end-y)/63
    for i in range(63):
        v = y+i*step
        transfer = i in {8,18,29,40,51,61}
        slab = p if transfer else lip
        rise = .94 if transfer else (.5 if i%3==0 else .29)
        b.perimeter(slab,v,v+rise,7)
        b.roof(slab,v+rise,7)
        b.roof(slab,v,4,down=True)
        if transfer:
            b.perimeter(rail,v+rise,v+1.28,8)
            b.perimeter(lip,v+1.28,v+1.57,7)
        else:
            b.perimeter(rail,v+rise,v+1.08,3)
            b.perimeter(lip,v+1.08,v+1.19,7)
        for f in lines:
            if f.length>3.65:
                f.pane(.14,.916,v+1.15,v+step-.13,.06,8 if i%5 else 14)
    shelf(b,lip,end-.22,end+.19,7,True)
    street_piers(b,shell,end+.19,h-.78,4.5,.5,.68,7)
    shelf(b,inset(p,3.24),end+.19,h-.58,6)
    shelf(b,inset(p,.67),h-.8,h,2,True)


def blue_wing(b,p,h):
    # The small vertical blue block is separate from the tall rounded shaft.
    shade(b,p,3.18,setback=1.4)
    mid = inset(p,.83)
    b.perimeter(mid,3.18,h-.51,3)
    for t in fronts(b,mid,2.35):
        line_piers(t,max(2,round(t.length/2.72)),3.18,h-.44,.18,6,width=.1)
        for j in range(6):
            v = 3.18+j*(h-3.65)/6
            t.strip(.011,.989,v,v+.17,.13,14)
    f = face(b,mid,9)
    f.piers([(.018,.072),(.468,.531),(.93,.984)],0,h,.76,7)
    shelf(b,p,h-.53,h,7,True)


def zeus_arrival(b,p,h):
    # The car court reads as two pale bands above an open, planted entry.
    shade(b,p,3.5,setback=3.32,step=8.84)
    screen=inset(p,2.58)
    b.perimeter(screen,3.5,h-.31,8)
    for y in [3.5,6.65]:
        shelf(b,inset(p,.19),y,y+1.76,7,True)
    shelf(b,p,h-.52,h,7,True)
    t=face(b,screen,9)
    for lo in [5.26,8.41]:
        for i in range(3):
            t.strip(.013,.989,lo+.14+.19*i,lo+.21+.19*i,1.59,14)
    t.piers([(.01,.041),(.945,.98)],3.5,h-.51,2.43,7)
    t.strip(.089,.854,3.16,3.54,2.54,7)
    for a,c in [(.051,.219),(.713,.919)]:
        hedge(t,a,c,0,8,2.37,1.1)


def zeus(b,p,h):
    # The parent is the complement of the three-storey parking outline.
    # The uncounted subpart is not a second tower.
    shelf(b,p,0,9.6,7)
    mid = inset(p,1.93)
    y,end = 9.6,h-3.17
    b.perimeter(mid,y,end,7)
    front = face(b,mid,9)
    front.gallery(.024,.46,y,end,32,1.68,rail=3)
    front.gallery(.482,.962,y,end,32,1.8,rail=13)
    front.piers([(.003,.023),(.462,.481),(.964,.996)],y,h-.38,1.88,7)
    for f in fronts(b,mid,2.64):
        if f.aspect(9)>.82:
            continue
        if f.length>10:
            f.strip(.06,.96,y,end,.1,8)
            f.glazing(.08,.953,y,end,32,5,depth=.15,gap=.05,apron=.08)
            for i in range(32):
                z = y+(end-y)*i/32
                f.strip(.045,.962,z,z+.32,.55,7)
            f.piers([(.012,.071),(.62,.657),(.925,.987)],y,end+.78,.85,7)
        else:
            f.glazing(.1,.78,y,end,32,1,gap=.28)
    shelf(b,mid,end-.2,end+.24,7)
    crown(b,mid,end+.24,h,depth=1.54)


def waterfront(b,p,h,offsets):
    # Two adjacent mapped slabs with different balcony and superframe sections.
    start,end = 4.5,h-2.32
    count = 48 if offsets else 38
    step = (end-start)/count
    shade(b,p,start,step=5.6)
    shaft = inset(p,3.02 if offsets else 2.02)
    b.perimeter(shaft,start,end,7)
    f = face(b,shaft,9)
    for a,c in [(.018,.227),(.244,.479),(.521,.756),(.774,.982)]:
        if offsets or a<.2 or a>.76:
            f.strip(a,c,start,end,.14,6)
            f.glazing(a,c,start,end,count,3,depth=.18,gap=.044,apron=.05)
            for j in range(count):
                y=start+j*step
                f.strip(a,c,y,y+.23,.45 if offsets else .36,7)
        else:
            f.gallery(a,c,start,end,count,1.68,rail=13,sill=7)
    f.piers([(.007,.019),(.228,.243),(.48,.52),(.757,.773),(.983,.997)],
            start,h-.57,.94 if offsets else 1.59,7)
    if offsets:
        # Alternate stepped frames rather than displacing the whole storey.
        for i,x in enumerate([.035,.269,.506,.269,.035,.269]):
            y = start+i*8*step
            top = y+8*step
            for a in [x,x+.413]:
                f.strip(a,a+.042,y,top,2.47,7)
            f.strip(x-.011,x+.459,top-1.14,top,2.94,7)
            f.strip(x+.014,x+.442,top-1.48,top-1.14,2.76,8)
    else:
        f.piers([(.112,.129),(.873,.89)],start,h-.36,.97,7)
        f.strip(.224,.775,end-1,end,1.85,2)
    for t in fronts(b,shaft,3):
        if t.aspect(9)>.71:
            continue
        n=max(1,round(t.length/2.93))
        t.glazing(.059,.94,start,end,count,n,gap=.25 if t.aspect(189)>.7 else .46)
        if n>=3:
            t.piers([(.038,.072),(.566,.595)],start,end+.57,.43,2)
    shelf(b,inset(p,.59),end-.28,end+.23,7,True)
    crown(b,shaft,end+.23,h,depth=1.9)


def greenbay(b,p,h):
    # One tower has an explicit, uncounted part. Its companion is visible at
    # another angle on the same stepped base. Never mint a feature ID for it.
    base,end = 6.13,h-1.6
    b.palette[5] = 0xaac49c
    shade(b,p,2.93,setback=1.64)
    deck_edge = inset(p,.85)
    b.perimeter(deck_edge,2.93,base-.22,1)
    for f in fronts(b,deck_edge,5):
        f.strip(.074,.934,3.36,4.84,.24,6)
    shelf(b,p,base-.26,base,7,True)
    part = make_poly(b.row["parts"]["w1310972867"]["shapes"][0])
    x,z=4793.53,-4923.74
    angle=radians(82)
    def point(a,c):
        return x+a*cos(angle)-c*sin(angle),z+a*sin(angle)+c*cos(angle)
    other=Polygon([point(a,c)for a,c in [(-13,-9),(13,-9),(13,9),(-13,9)]])
    other=max(pieces(other.intersection(inset(p,1.12))),key=lambda g:g.area)
    assert other.area>380 and other.distance(part)>6
    for plate in (part,other):
        shaft=inset(orient(set_precision(plate,0),1),1.87)
        b.perimeter(shaft,base,end,7)
        for t in fronts(b,shaft,3.03):
            if t.length<13:
                t.strip(.419,.655,base,end,.42,5)
                t.glazing(.432,.648,base,end,20,1,gap=.36,depth=.49)
                continue
            t.gallery(.046,.279,base,end,20,1.7,rail=3,sill=7,rise=.36)
            t.gallery(.707,.948,base,end,20,1.67,rail=3,sill=7,rise=.36)
            t.piers([(.006,.048),(.28,.321),(.651,.706),(.952,.996)],base,end+.72,1.78,7)
            t.strip(.415,.589,base,end,.4,5)
            t.glazing(.42,.58,base,end,20,2,depth=.47,gap=.19)
            t.glazing(.343,.404,base,end,20,1,gap=.3)
        shelf(b,shaft,end-.31,end+.18,2)
        crown(b,shaft,end+.18,h,depth=1.32)


def build_tower(b,p,h,key):
    if key=="w1310746022":
        pearl(b,p,h)
    elif key=="w1310746024":
        deck(b,p,h,6,front=99)
    elif key=="w1310746026":
        blue_wing(b,p,h)
    elif key=="w1310746025":
        zeus_arrival(b,p,h)
    elif key=="w1310746023":
        zeus(b,p,h)
    elif key in {"w1309963776","w1309963766"}:
        waterfront(b,p,h,key=="w1309963776")
    elif key=="w386061551":
        greenbay(b,p,h)
    else:
        raise ValueError(("Unknown tower section",key))
