"""Terrano Plaza. Two faceted curves over the visibly open first level."""
# SPDX-License-Identifier: CC0-1.0
from math import hypot
from shapely import Polygon, set_precision
from block_small import edges


def terrano(b,poly,top,levels):
    if b.ref!="r17719118" or int(levels)!=5:
        raise ValueError("Check the five levels in the Terrano survey")
    # Edge stations are measured from the west corner of the two balconies.
    x,z=1603.14,-5069.62
    u,v=1629.03-x,-5080.43-z
    width=hypot(u,v)
    u,v=u/width,v/width

    def xy(t,d):
        return (x+t*u-d*v,z+t*v+d*u)

    def frame(p):
        a,c=p[0]-x,p[1]-z
        return a*u+c*v,-a*v+c*u

    border=[]
    levels=5
    step=top/levels
    shell=set_precision(poly,0).buffer(.035)
    back=-2.18
    for p,q in edges(poly):
        a,c=frame(p),frame(q)
        if min(a[1],c[1])>-.09:
            border.append((a,c))
            continue
        length=hypot(q[0]-p[0],q[1]-p[1])
        b.wall(*p,*q,0,top,7)
        # Separate small grouped side windows from the tall balcony openings.
        if length<8.5:
            continue
        count=max(1,round(length/4.5))
        for n in range(count):
            t=length*(n+.5)/count
            for j in range(1,levels):
                y=j*step+1
                b.trim((*p,*q),t-.53,t+.53,y,y+1.1,.031,3)
                b.trim((*p,*q),t-.63,t+.63,y-.065,y,.068,2)
    border.sort(key=lambda e:e[0][0])
    if len(border)!=8:
        raise ValueError(("Check the projected curves",len(border)))
    # The two end edges use the mapped corner. Set the back wall just
    # inside the envelope and close the short returns to the end walls.
    l,r=.13,width-.13
    start,end=xy(r,back),xy(l,back)
    b.wall(*xy(width,0),*start,0,top,7)
    b.wall(*end,*xy(0,0),0,top,7)
    # Pull back the parking wall independently. Openings are continuous
    # through the front row of columns, with a soffit over the driveway.
    a,c=xy(r,-6.14),xy(l,-6.14)
    b.wall(*start,*a,0,step-.24,7)
    b.wall(*c,*end,0,step-.24,7)
    b.wall(*a,*c,0,step-.24,4)
    b.face(4,[(*start,step-.24),(*end,step-.24),(*c,step-.24),(*a,step-.24)])
    b.face(2,[(*a,.045),(*c,.045),(*end,.045),(*start,.045)])
    for j in range(1,5):
        t=j*width/5
        b.trim((*a,*c),t-.12,t+.12,.05,step-.26,.35,2)
        b.trim((*a,*c),t+.61,t+1.39,1,2.17,.11,6)
    b.wall(*start,*end,step,top,3)
    b.roof(poly,top,1)
    for t in (1,7.45,14.24,20.95,width-.99):
        post=Polygon([xy(t+u,-.38+v) for u,v in ((-.17,-.2),(.17,-.2),(.17,.2),(-.17,.2))])
        b.perimeter(post,0,step-.225,7)
    # Soften each surveyed bend from the inside. At the midpoint of
    # the two bows retain the full setback of the original outline.
    def return_at(t):
        for p,q in border:
            if q[0]-.005<=t<=p[0]+.005:
                a=(t-q[0])/(p[0]-q[0])
                return q[1]+a*(p[1]-q[1])
        return 0
    def rail(t):
        h=return_at(t)
        avg=sum(return_at(t+j*.63) for j in (-3,-2,-1,0,1,2,3))/7
        return t,min(h,avg)
    smooth=[]
    for p,q in border:
        n=max(3,round((p[0]-q[0])/.53))
        for i in range(n):
            xi=lambda k:p[0]+(q[0]-p[0])*k/n
            smooth.append((rail(xi(i)),rail(xi(i+1))))
    border=smooth

    # Use the OSM curve for the cantilevered floor ends. The coping and
    # metal guards track each segment. The underside stays open to view.
    for a,c in border:
        s,t=a[0],c[0]
        if s<t:
            raise ValueError("Check exterior winding")
        p,q=xy(*a),xy(*c)
        right=xy(min(s,r),back)
        left=xy(max(t,l),back)
        ring=Polygon([p,q,left,right])
        if not shell.covers(ring):
            raise ValueError("Check balcony return")
        for j in range(1,levels+1):
            y=step*j
            lo=y-(.48 if j==levels else .225)
            b.wall(*p,*q,lo,y,7)
            b.face(4,[(*p,lo),(*q,lo),(*left,lo),(*right,lo)])
            if j==levels:
                continue
            b.face(2,[(*right,y),(*left,y),(*q,y),(*p,y)])
            if (s+t)*.5<2.25 or (s+t)*.5>width-2.45:
                continue
            for high in (.2,.59,.99):
                b.wall(*p,*q,y+high,y+high+.06,5)
            slots=1
            for k in range(slots):
                f=(k+.5)/slots
                tx=s+(t-s)*f
                d=a[1]+(c[1]-a[1])*f
                b.wall(*xy(tx+.028,d-.012),*xy(tx-.028,d-.012),y,y+1.02,5)
    # The solid center post divides the two bays. The pale, perforated
    # service screens at the outside edges read as vertical strips.
    for t,w,grille in ((1.09,1.82,True),(11.62,.54,False),(13.93,1.26,True),
                       (16.63,.54,False),(width-1.23,1.88,True)):
        for j in range(1,levels):
            low=j*step
            hi=(j+1)*step-(.52 if j==levels-1 else .24)
            b.trim((*start,*end),t-w*.5,t+w*.5,low,hi,2.04,7)
            if grille:
                for k in range(7):
                    y=low+.22+k*.33
                    b.trim((*start,*end),t-w*.31,t+w*.31,y,y+.16,2.091,5,False)
