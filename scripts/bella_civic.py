"""University, church and station details for the Bella Vista passes."""
# SPDX-License-Identifier: CC0-1.0
from math import cos, sin, pi
from shapely import Polygon
from shapely.ops import orient
from calidonia_studies import revolve
from calidonia_fronts import metro as station_canopy
from block_towers import inset, shelf, street_piers
from east_parts import face, section, shade, hedge, line_piers
from facade_parts import fronts
from bella_studies import vault, railing


# End midpoints sampled on the same grade grid as centro_grade.mjs.
# The first is the south-west end. Relative to the local fitted datum.
STATION_ENDS={
    "w383631565":(.073,-.062),"w383631564":(.061,-.100),
    "w382577617":(.015,-.003),"w383631566":(.070,-.079),
    "w382561035":(-.258,.254),"w382561030":(-.134,.087),
    "w382548129":(-.231,.242)
}


def metro(b,p,h,bearing):
    station_canopy(b,p,h,bearing,floor=station_floor)


def station_floor(b,p,bearing):
    # Carry the floor down to the pavement at both ends. Positions are
    # illustrative, not a survey of ramp slopes or accessibility.
    a,c=STATION_ENDS[b.ref]
    corners=[f for f in fronts(b,p,4)if f.length<9]
    assert len(corners)==2
    start=max(corners,key=lambda f:f.aspect(bearing))
    end=min(corners,key=lambda f:f.aspect(bearing))
    # Build transverse strips. Keep a level centre under the supports.
    lo=(start.point(0,0),start.point(1,0))
    hi=(end.point(1,0),end.point(0,0))
    def line(t,y):
        return [(x+(u-x)*t,z+(w-z)*t,y)for (x,z),(u,w)in zip(lo,hi)]
    bands=[line(0,a+.04),line(.22,.19),line(.78,.19),line(1,c+.04)]
    for lower,upper in zip(bands,bands[1:]):
        b.face(7,[lower[0],upper[0],upper[1],lower[1]])
        for i in (0,1):
            u,v=lower[i],upper[i]
            b.face(11,[u,v,(*v[:2],0),(*u[:2],0)])
    for left,right in [bands[0],bands[-1]]:
        b.face(7,[left,right,(*right[:2],0),(*left[:2],0)])


def steps(b,f,a,c,length,high,count):
    for j in range(count):
        shelf(b,section(f,a,c,.124+length*j/count,.124+length*(j+1)/count),
              0,(count-j)*high/count,11 if j%2==0 else 2)


def chapel(b,p,h,base):
    if base:
        # Narrow stepped cupola. Only its position and silhouette are observed.
        b.palette[13]=0xf1f0e8
        def ring(d,sides=8):
            return [(-1216.68+d*cos(2*pi*i/sides),-551.65+d*sin(2*pi*i/sides)) for i in range(sides)]
        revolve(b,[(y,ring(r))for y,r in [(base,1.68),(8.06,1.68),(8.16,1.97),
                  (8.48,1.971),(8.51,.97),(9.91,.97),(10.02,1.09),(10.35,1.09),
                  (10.39,.602),(h-.44,.083),(h,0)]],[13,2,13,11,13,2,13,11,13,2])
        for j in range(8):
            a,c=ring(1.016)[j],ring(1.016)[(j+1)%8]
            b.wall(*a,*c,8.826,9.61,11)
        return
    # Arched openings in a warm wall, smaller paired windows on the wings.
    body=inset(p,1.831)
    b.perimeter(body,0,h-1.21,7)
    for f in fronts(b,body,5.87):
        short=f.aspect(166)>.78
        n=max(1,round(f.length/4.72))
        f.strip(.009,.989,.06,.681,.48,12)
        f.strip(.007,.993,4.59,4.931,1.34,2)
        for j in range(n):
            a=(j+.244)/n
            c=(j+.739)/n
            if short:
                a+=.092/n
                c-=.092/n
                f.strip(a-.043/n,c+.041/n,1.968,4.12,.42,2)
                f.strip(a,c,2.087,3.751,.491,3)
                vault(f,a,c,4.02,3.443,4.19,.546,.383,2)
                f.strip((a+c)/2-.018/n,(a+c)/2+.018/n,2.041,4.041,.612,2)
                f.strip(a-.054/n,c+.054/n,1.889,2.018,.608,2)
            else:
                f.strip(a,c,2.52,3.99,.221,7)
                f.glazing(a+.014/n,c-.014/n,2.56,3.99,1,2,depth=.311,gap=.191,apron=.083)
                f.strip(a-.03/n,c+.037/n,2.323,2.552,.47,2)
            if j:
                f.strip((j-.062)/n,(j+.062)/n,.35,4.64,.37,12)
        if f.length>17:
            line_piers(f,n,.027,1.37,1.399,6,width=.097)
            for v in [.261,1.16]:
                f.strip(.035,.965,v,v+.067,1.431,6)
    shelf(b,inset(p,.315),h-1.266,h-1.033,2,True)
    # Clip the hipped roof against each of the three returns.
    b.palette[1]=b.palette[5]
    b.pitch(inset(p,.344),"hipped",h-1.033,h)
    shelf(b,orient(Polygon([(-1218.11,-553.03),(-1215.21,-553.03),(-1215.21,-550.17),(-1218.11,-550.17)]),sign=1),4.99,h,7)


def tiled_front(b,p,h):
    body=inset(p,2.13)
    b.perimeter(body,0,h-.182,7)
    f=face(b,body,240)
    b.palette[13]=0x859cbe
    # Large rectangular panels across the upper screen. One darker vertical stripe.
    for i in range(7):
        for j in range(3):
            material=([5,13,5][j] if i in {1,5} else [11,7,13,7][(i+2*j)%4])
            f.strip(.007+.141*i,.147+.141*i,2.43+1.24*j,3.652+1.24*j,1.64,material)
    f.strip(.011,.982,2.261,2.491,1.782,11)
    f.strip(.071,.937,.204,2.27,.196,8)
    line_piers(f,5,.021,2.324,.893,1,width=.286)
    f.glazing(.12,.86,.168,2.281,1,5,hue=3,depth=.264,gap=.063,apron=.044)
    steps(b,f,.163,.743,1.87,.51,4)
    for t in fronts(b,body,4):
        if t.aspect(240)<.4:
            t.glazing(.06,.91,1.61,4.93,1,4,hue=6)
            t.strip(.053,.961,4.76,5.146,.641,13)
    shelf(b,inset(p,.211),h-.21,h,7)


def halls(b,p,h,temple):
    body=inset(p,1.421)
    y=h-(1.02 if temple else .61)
    b.perimeter(body,0,y,7)
    for f in fronts(b,body,4):
        n=max(2,round(f.length/3.63))
        f.strip(.006,.982,y-.32,y-.05,1.109,2)
        f.strip(.011,.97,.04,.386,.31,12)
        f.glazing(.025,.971,.59,min(y,2.61),1,n,hue=6,gap=.334,apron=.131)
        if temple:
            f.glazing(.071,.953,3.06,5.12,1,n,hue=3,gap=.182,apron=.051)
            f.strip(.015,.985,2.477,2.811,.622,5)
            f.strip(.011,.957,2.783,3.044,.861,5)
            if f.aspect(150)>.59:
                f.strip(.137,.864,2.331,2.656,1.387,5)
                f.strip(.168,.836,2.647,2.934,1.16,5)
                steps(b,f,.218,.731,1.181,.524,4)
                f.piers([(.172,.21),(.765,.827)],0,2.542,1.087,7)
                f.strip(.274,.696,.431,2.42,.414,6)
        elif f.aspect(342)>.62:
            f.strip(.012,.993,2.171,2.432,1.236,7)
            hedge(f,.086,.36,0,4,1.123,.84)
    shelf(b,inset(p,.183),y-.081,y+.146,2,True)
    for j in range(5):
        shelf(b,inset(p,.23+j*.793),y+.119+j*(h-y-.119)/5,y+.119+(j+1)*(h-y-.119)/5,5)


def faculty(b,p,h):
    shade(b,p,2.874,setback=2.16,step=5.39)
    body=inset(p,2.443)
    b.perimeter(body,2.872,h-.36,7)
    for t in fronts(b,body,5.53):
        n=max(2,round(t.length/3.98))
        t.strip(.009,.992,3.041,5.569,.16,8)
        t.glazing(.031,.969,3.19,5.66,1,2*n,hue=3,gap=.091,apron=.138,depth=.181)
        t.strip(.007,.993,5.351,5.757,.772,12)
        if t.aspect(240)>.65 or t.length>16.514:
            t.strip(.021,.987,2.886,3.36,2.023,5)
            railing(t,.041,.953,3.31,1.994,3*n)
            line_piers(t,n,2.896,h-.34,2.18,2,width=.321)
            t.strip(.013,.982,5.747,6.07,2.301,5)
        else:
            t.strip(.052,.913,4.239,4.39,.441,2)
    shelf(b,inset(p,.041),h-.368,h,7,True)


def open_theatre(b,p,h):
    # Low roofed stage in a small clearing. No invented arena or seating stands.
    body=inset(p,2.027)
    f=face(b,body,137)
    b.perimeter(body,0,h-.369,7)
    shelf(b,inset(p,1.83),0,.605,11)
    f.strip(.113,.893,.371,2.578,.324,8)
    f.strip(.107,.89,2.479,2.7,1.716,5)
    f.piers([(.029,.117),(.891,.974)],0,2.809,1.72,7)
    steps(b,f,.126,.881,1.884,.752,5)
    for a in (.059,.896):
        shelf(b,section(f,a,a+.047,.316,1.957),0,.794,7)
    shelf(b,p,h-.397,h,6,True)
