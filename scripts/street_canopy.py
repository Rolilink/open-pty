"""A shaded terrace and a stepped stone forecourt on the calibrated retail fronts."""
# SPDX-License-Identifier: CC0-1.0
from math import ceil, sin, pi


def canopy(model,point,slab,left,right,bottom,top,depth):
    # The road sequence shows a sagging shade above a dark terrace.
    # The curvature, mast count, panels and rails are illustrative.
    span=right-left
    slab(left,right,bottom,bottom+.49,.26,.022,2)
    slab(left,right,bottom+.98,bottom+1.052,.22,.076,8)
    for k in range(12):
        x=left+.12+(span-.24)*k/11
        slab(x-.026,x+.026,bottom+.49,bottom+.98,.19,.106,4)
    for k in range(4):
        x=left+.22+(span-.44)*k/3
        slab(x-.066,x+.066,bottom,top-.14,.62,.49,4)
    def p(t,u,lower=False):
        # Three tension spans with the corners pulled up to short posts.
        height=top-.14-.62*sin(pi*3*t)**2*(1-u)-.21*sin(pi*u)
        return (*point(left+.22+(span-.44)*t,.55+(depth-.55)*u),height-(.064 if lower else 0))
    for i in range(24):
        for j in range(5):
            corners=[(i/24,(j+1)/5),((i+1)/24,(j+1)/5),((i+1)/24,j/5),(i/24,j/5)]
            hi=[p(*q) for q in corners]
            lo=[p(*q,True) for q in corners]
            for a,b,c in ((0,1,2),(2,3,0)):
                model.face(9,[hi[a],hi[b],hi[c]])
                model.face(8,[lo[c],lo[b],lo[a]])
            for edge,on in enumerate((j==4,i==23,j==0,i==0)):
                if on:
                    k=(edge+1)%4
                    model.face(2,[hi[edge],lo[edge],lo[k],hi[k]])


def forecourt(model,point,grade,local,left,right,depth):
    # Walkable landing inside the recessed colonnade. The existing
    # service line is as close as 54 cm to the property boundary.
    count=ceil((right-left)/1.42)
    width=(right-left)/count
    def corner(t,d,y):
        return (*point(t,d),local(grade(t)+y))
    for j in range(count):
        a=left+j*width
        b=a+width
        # Fitted curb and joints, with the last 22 cm inside the narrow
        # gap between service pavement and facade.
        for f,r,y,slot in ((-.21,-.094,.612,7),(-.094,.065,.602,8),(.065,depth,.58,9)):
            p,q,s,t=corner(a,r,y),corner(b,r,y),corner(b,f,y),corner(a,f,y)
            model.face(slot,[p,q,s,t])
            model.face(8,[corner(a,f,-.10),t,s,corner(b,f,-.10)])
            if j==0:
                model.face(8,[corner(a,r,-.10),p,t,corner(a,f,-.10)])
            if j+1==count:
                model.face(8,[corner(b,f,-.10),s,q,corner(b,r,-.10)])
        model.face(8,[corner(a,depth-.04,.596),corner(a+.035,depth-.04,.596),
                      corner(a+.035,.08,.596),corner(a,.08,.596)])
