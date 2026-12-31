"""Victoriano Lorenzo. Sketch the station and the two wings of Paris."""
# SPDX-License-Identifier: CC0-1.0
from math import hypot
from shapely import Polygon, set_precision
from block_small import edges


def shops(b, poly, top):
    """Apply the two different public fronts to their own outer rings."""
    short = poly.bounds[2] < 1200
    mx, mz = (1186.38,-6187.68) if short else (1208.8,-6204.6)
    b.roof(poly,top)
    ready = False
    b.palette.append(0xead9af)
    warm = len(b.palette)-1
    for p,q in edges(poly):
        if hypot((p[0]+q[0])*.5-mx,(p[1]+q[1])*.5-mz) > .25:
            b.wall(*p,*q,0,top-.26,7)
            b.wall(*p,*q,top-.26,top,5)
            continue
        ready = True
        length = hypot(q[0]-p[0],q[1]-p[1])
        u,v=(q[0]-p[0])/length,(q[1]-p[1])/length

        def pt(t,d=0):
            return p[0]+u*t-v*d,p[1]+v*t+u*d

        d=.65
        shell=set_precision(poly,0).buffer(.003)
        for margin in (.24,.43,.65,.88,1.2):
            a,c=margin,length-margin
            r,s=pt(a,d),pt(c,d)
            if shell.covers(Polygon([pt(a),pt(c),s,r])):
                break
        else:
            raise ValueError(("Check the entrance reveal",short,p,q))
        b.wall(*p,*pt(a),0,top,5)
        b.wall(*pt(c),*q,0,top,5)
        b.wall(*pt(a),*r,0,top,2)
        b.wall(*s,*pt(c),0,top,2)
        b.wall(*r,*s,0,top,3)
        back=(*r,*s)
        span=c-a
        b.trim(back,0,span,top-.32,top,d,5,False)
        # The narrow wing has a cream gallery beside a broad blue drive.
        # The other has an arched blue street wall, a square return and a
        # short continuation of the cream gallery. Leave signs blank.
        share=0.76 if short else .38
        stop=span*share
        bays=6 if short else 7
        b.trim(back,0,stop,top-.82,top-.32,d*.94,7)
        for j in range(bays+1):
            x=.16+(stop-.32)*j/bays
            b.trim(back,x-.14,x+.14,0,top-.82,d*.93,7)
        if short:
            b.trim(back,stop,span,top-.82,top-.32,d*.93,5)
            b.trim(back,span-.48,span,0,top-.82,d*.99,5)
            continue
        stop2=span*.85
        b.trim(back,stop2,span,0,top-.32,d*.95,7)
        step=(stop2-stop)/7
        for j in range(7):
            l=stop+step*j
            b.trim(back,l,l+.20,0,top-.32,d*.98,5)
            b.trim(back,l+.2,l+.45,0,top*.54,d*.95,warm)
            b.trim(back,l+step-.25,l+step,0,top*.54,d*.95,warm)
            for k in range(10):
                def curve(i,reach,rise):
                    t=i/10
                    h=top*.54+.78*(1-(2*t-1)**2)**.5+rise
                    return (*pt(a+l+.45+(step-.70)*t,d*(1-reach)),h)
                f,g=curve(k,.95,0),curve(k+1,.95,0)
                x,y=curve(k,.95,.20),curve(k+1,.95,.20)
                b.face(warm,[f,x,y,g])
                b.face(5,[x,(*x[:2],top-.32),(*y[:2],top-.32),y])
                b.face(4,[g,f,curve(k,0,0),curve(k+1,0,0)])
    if not ready:
        raise ValueError("Check Paris facade map")


def station(b, poly, top):
    """Keep the road level open under the elevated San Miguelito station."""
    if b.ref!="r19661996" or not 15<=top<=22:
        raise ValueError("Check the station survey")
    # In local coordinates the long axis heads just south of east.
    def pt(x,z):
        return (1564.9+x-.012*z,-6707.7+.012*x+z)

    def piece(x0,x1,z0,z1,lo,hi,slot):
        p = Polygon([pt(x0,z0),pt(x1,z0),pt(x1,z1),pt(x0,z1)])
        if not poly.buffer(.02).covers(p):
            raise ValueError("Station outside outline", x0,x1,z0,z1)
        b.perimeter(p,lo,hi,slot)
        # Adjacent courses have one continuous shell. Capping both ends
        # of each band would add opposite, coplanar internal faces.
        band = (x0,x1)==(2,100)
        if not band or hi in (10.1,12.38,15):
            b.roof(p,hi,slot)
        if lo and not band:
            b.roof(p,lo,4,down=True)
    for x in (6,24,42,60,78,96):
        for z in (7,21):
            piece(x-.77,x+.77,z-.77,z+.77,0,6.55,7)
        piece(x-1.15,x+1.15,1,27,6.55,7.25,2)
    for z in (3,24):
        piece(0,102,z,z+1.1,7.25,8.25,7)
    piece(0,102,.55,27.45,8.25,8.8,2)
    # Each mapped track passes through the station at +12 m. Leave two
    # longitudinal openings above the mezzanine with a central platform.
    # Relative to pt(0,0) the axes lie near z=5 and z=22.6.
    # The portal clearances are visual approximations, not surveyed.
    piece(2,100,8.15,19.8,10.1,12.24,2)
    piece(2,100,8.37,19.58,12.24,12.38,7)
    for lo,hi,slot in ((8.8,9.7,7),(9.7,10.1,5),(10.1,11.85,7),
                       (11.85,12.37,5),(12.37,13.3,7),(13.3,13.65,3)):
        if hi<=10.1:
            piece(2,100,2,26,lo,hi,slot)
        else:
            for left,right in ((1.94,2.57),(25.23,26.1)):
                piece(2,100,left,right,lo,hi,slot)
    for j in range(11):
        x=5.2+j*9.16
        for z in (9.61,18.34):
            piece(x-.16,x+.16,z-.16,z+.16,12.38,16.4,2)
        piece(x-.17,x+.17,1.45,26.55,15.02,15.23,7)
    for i in range(19):
        x=4+i*5.2
        for z in (1.6,26.06):
            piece(x-.125,x+.125,z,z+.28,8.8,15.15,2)
    for z in (1.6,26.06):
        piece(1,101,z,z+.28,14.82,15.08,7)
    # Curved metal canopy with a dark underside and translucent side strips.
    def roof(x,i,offset):
        t=i/22
        return (*pt(x,.5+27*t),15.35+(top-15.35)*(1-(2*t-1)**2)+offset)
    for i in range(22):
        j = i+1
        b.face(5 if i in (2,19) else 1,[roof(0,i,0),roof(0,j,0),roof(102,j,0),roof(102,i,0)])
        b.face(4,[roof(0,i,-.35),roof(102,i,-.35),roof(102,j,-.35),roof(0,j,-.35)])
        for x in (0,102):
            f=[roof(x,i,0),roof(x,j,0),roof(x,j,-.35),roof(x,i,-.35)]
            b.face(7,f if x==102 else f[::-1])
    for i in (0,22):
        f=[roof(0,i,-.35),roof(0,i,0),roof(102,i,0),roof(102,i,-.35)]
        b.face(6,f if i==0 else f[::-1])
