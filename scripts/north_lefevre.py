"""Individual forms at the Parque Lefevre edge of the northern study."""
# SPDX-License-Identifier: CC0-1.0
from math import hypot, pi, sin, cos
from shapely import Polygon, set_precision
from block_small import edges


def housing(b, back, span, depth, base, soffit, ground, lo, high):
    """Light stacked window bays or red projecting balcony fronts."""
    plaza = b.ref == "w1433928615"
    if not (plaza or b.ref == "w1433928611"):
        raise ValueError("Review the apartment frontage")
    if high < 8:
        b.wall(*back, ground, soffit, 3)
        if not plaza:
            b.trim(back,.05,span-.05,base,.57,depth*.74,7)
            b.trim(back,.05,span-.05,.59,soffit-.47,depth*.17,3)
            b.trim(back,.05,span-.05,soffit-.53,soffit-.38,depth*.98,6)
        b.trim(back, .04, span-.04, soffit-.42, soffit, depth*.94, 7)
        for j in range(1, max(2, round(span/3.1))):
            x = span*j/max(2, round(span/3.1))
            b.trim(back,x-.068,x+.068,base,soffit-.42,depth*.86,7)
        return
    if plaza and high != 38.4:
        raise ValueError("On-site height estimate needs review")
    # Two commercial levels front Plaza España. Preserve their glazing,
    # vehicle entrance and the small upper service panel against the shaft.
    h = 3.2
    count = 12 if plaza else 5
    b.wall(*back,ground,soffit,3 if plaza else 6)
    if plaza and base<6.3:
        upper = max(3, round(span/2.3))
        b.trim(back,0,span,3.04,3.39,depth*.87,7,False)
        for j in range(1,upper):
            x=span*j/upper
            b.trim(back,x-.057,x+.057,3.39,6.22,depth*.85,7)
        b.trim(back,0,span,6.22,6.55,depth*.96,7,False)
    if not plaza and base<3:
        b.trim(back,0,span,2.22,3.36,depth*.99,7,False)
    start = max(2 if plaza else 1, round(lo/h))
    bays = max(1,round(span/(5.5 if plaza else 8.2)))
    width=span/bays
    for j in range(bays):
        a,c=j*width+.06,(j+1)*width-.06
        if plaza:
            screen = .49*width if span<17 else min(width*.34,1.52)
            b.trim(back,a,a+screen,start*h+.15,soffit,depth*.96,7)
            b.trim(back,c-.14,c,start*h+.15,soffit,depth*.83,7)
            for k in range(start,count):
                y=k*h
                b.trim(back,a+screen,c-.14,y+.12,y+.95,depth*.62,7)
                b.trim(back,a+screen,c-.14,y+2.57,min(y+2.84,soffit),depth*.68,7)
                x=(a+screen+c-.14)/2
                b.trim(back,x-.048,x+.048,y+.95,y+2.57,depth*.34,2)
                for t in range(3):
                    u=y+1.19+t*.23
                    b.trim(back,a+.075,a+screen-.055,u,u+.097,depth*.989,5,False)
        else:
            # An inset between the two vivid returns should remain
            # visible even at an oblique angle from the sidewalk.
            margin=width*.073
            b.trim(back,a,a+margin,start*h+.18,soffit,depth*.94,7)
            b.trim(back,a+margin,a+margin+.112,start*h+.18,soffit,depth*.98,5)
            b.trim(back,c-margin-.112,c-margin,start*h+.18,soffit,depth*.98,5)
            b.trim(back,c-margin,c,start*h+.18,soffit,depth*.91,7)
            for k in range(start,count):
                y=k*h
                b.trim(back,a+margin,c-margin,y+.09,y+.31,depth*.98,4)
                b.trim(back,a+margin,c-margin,y+.32,y+1.27,depth,5)
                b.trim(back,a+margin,c-margin,y+1.29,y+1.38,depth*.99,6)
                b.trim(back,a+margin,c-margin,y+2.66,min(y+2.88,soffit),depth*.98,7)


def entry(b,back,width,depth,top):
    """Dark cross niche, inset glazing, red doorway and pale return."""
    b.palette.extend([0x353e45,0xf1eedd,0x8b9298,0x5c5052])
    dark,white,gray,band=range(len(b.palette)-4,len(b.palette))
    b.wall(*back,0,top,3)
    # Recess the blue curtain wall behind the end of the front frame.
    b.trim(back,0,width*.15,0,top-.38,depth*.85,gray)
    b.trim(back,0,width*.714,top*.73,top,depth*.88,band)
    crest = 11
    b.trim(back,width*.714,width,0,crest-.44,depth*.32,dark)
    b.trim(back,width*.714,width,top,crest,.06,gray)
    for a,c in ((.714,.744),(.972,1)):
        b.trim(back,a*width,c*width,0,crest,depth*.99,gray)
    b.trim(back,.744*width,.972*width,crest-.47,crest,depth*.98,gray)
    mid=width*.858
    for u,v in ((.18,.58),(.66,.81)):
        b.trim(back,mid-.39,mid+.39,u*crest,v*crest,depth*.68,white)
    b.trim(back,mid-2.25,mid+2.25,.58*crest,.66*crest,depth*.68,white)
    for a in (.25,.608):
        b.trim(back,a*width,(a+.049)*width,.01,top*.41,depth*.96,5)
    b.trim(back,.25*width,.657*width,top*.411,top*.517,depth*.96,5)
    for i in range(1,12):
        x=width*(.15+.564*i/12)
        b.trim(back,x-.037,x+.037,.01,top*.73,depth*.12,gray)
    for y in (.28,.51):
        b.trim(back,.15*width,.714*width,y*top,y*top+.075,depth*.19,gray)


def asuncion(b,poly,h):
    """A small belfry occupies a corner of the red, low nave."""
    if b.ref!="w385890681" or h!=13:
        raise ValueError("Review the location of the bell tower")
    b.palette[1]=0xb45d47
    eave=4.72
    b.pitch(poly,"gabled",eave,6)
    shell=set_precision(poly,0).buffer(.004)
    from north_fronts import colonnade
    for p,q in edges(poly):
        length=hypot(q[0]-p[0],q[1]-p[1])
        if length>14 and colonnade(b,(p,q),shell,eave,1,"chapel"):
            continue
        b.wall(*p,*q,0,eave,7)
    cx,cz=2972.4,-4220.85
    def point(x,z):
        return (cx+.996*x-.091*z, cz+.091*x+.996*z)
    shaft=Polygon([point(x,z) for x,z in ((-2,-2),(2,-2),(2,2),(-2,2))])
    if not poly.covers(shaft):
        raise ValueError("Check belfry corner")
    b.perimeter(shaft,eave,8.39,7)
    b.roof(shaft,8.39,4)
    b.roof(shaft,10.23,4,down=True)
    b.perimeter(shaft,10.23,10.61,7)
    for p,q in edges(shaft):
        # Leave the belfry open. Two arches, including their inner reveals,
        # span each face just under the hipped cap.
        def point(s,h,inset=0):
            return (p[0]+(q[0]-p[0])*s/4-(q[1]-p[1])*inset/4,
                    p[1]+(q[1]-p[1])*s/4+(q[0]-p[0])*inset/4,h)
        for a,c in ((0,.39),(1.79,2.21),(3.61,4)):
            for d in (0,.21):
                face=[point(a,8.39,d),point(c,8.39,d),point(c,10.23,d),point(a,10.23,d)]
                b.face(7,face[::-1] if not d else face)
            for i in (a,c):
                if 0<i<4:
                    face=[point(i,8.39),point(i,8.39,.21),point(i,9.42,.21),point(i,9.42)]
                    b.face(2,face if i==a else face[::-1])
        for center in (1.09,2.91):
            for j in range(8):
                angles=[pi*(1-t/8) for t in (j,j+1)]
                (a,y),(c,z)=[(center+.70*cos(t),9.42+.70*sin(t)) for t in angles]
                for d in (0,.21):
                    face=[point(a,y,d),point(c,z,d),point(c,10.23,d),point(a,10.23,d)]
                    b.face(7,face[::-1] if not d else face)
                b.face(2,[point(c,z),point(c,z,.21),point(a,y,.21),point(a,y)])
        b.face(1,[(*q,10.61),(*p,10.61),(cx,cz,h)])
