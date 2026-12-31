"""Open-sided skate pavilion on the southern edge of Parque Omar.
The 2015 profile is estimated. Keep the 2018 OSM outline and one owner.
"""
# SPDX-License-Identifier: CC0-1.0
from pathlib import Path
from math import sin
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
from block_study import library
from centro_blender import make_poly


def build(b):
    assert b.ref=="w495835272" and b.row["height"]==9.85
    # Fit the four original corners rather than extending a rotated box
    # into the entrance drive. Local coordinates are east, north and up.
    ring=list(make_poly(b.row["outline"]).exterior.coords)[:-1]
    assert len(ring)==4
    sw,nw=sorted(sorted(ring)[:2],key=lambda q:-q[1])
    se,ne=sorted(sorted(ring)[2:],key=lambda q:-q[1])
    h=b.row["height"]
    b.palette[:]=[0x87bdc0,0x829397,0xf0eadb,0x486273,0x22373e,0xac4541,
                  0xe1d5c2,0xb0b9ae,0x40785c,0x889997,0x476d6e,0xbc815a]
    def at(a,v,y):
        u=a/40.4
        t=(v+12)/24
        return (*((1-t)*(sw[i]*(1-u)+se[i]*u)+t*(nw[i]*(1-u)+ne[i]*u) for i in (0,1)),y)
    def slab(a,c,l,r,z,y,side,top=None):
        xy=[(a,l),(c,l),(c,r),(a,r)]
        low=[at(i,j,z) for i,j in xy]
        high=[at(i,j,y) for i,j in xy]
        b.face(side,low[::-1])
        b.face(side if top is None else top,high)
        for j in range(4):
            b.face(side,[low[j-1],low[j],high[j],high[j-1]])
    slab(0,40.4,-12,12,0,.72,7,6)
    slab(.45,39.95,-10.584,10.584,.703,.76,7,9)
    # Double-skin curved sheet. Every arch has a real soffit and front lip.
    # Keep the two short ends open beneath the arch.
    def vault(a,c,dy,depth,top,edge):
        def p(x,j,d):
            t=j/20
            return at(x,(2*t-1)*11.989,h+dy+d-4.11*(2*t-1)**2)
        for j in range(20):
            ring=[(a,j),(c,j),(c,j+1),(a,j+1)]
            hi=[p(x,t,0) for x,t in ring]
            lo=[p(x,t,-depth) for x,t in ring]
            b.face(top,hi)
            b.face(4,lo[::-1])
            for i in [1,3]+([0] if j==0 else [])+([2] if j==19 else []):
                k=(i+1)%4
                b.face(edge,[lo[i],lo[k],hi[k],hi[i]])
    vault(.01,40.39,0,.133,1,10)
    for i in range(9):
        a=.4+i*4.95
        vault(a-.121,a+.121,-.119,.304,10,10)
        for s in (-1,1):
            t=11.513*s
            slab(a-.149,a+.149,t-.132,t+.132,.66,5.714,10)
            slab(a-.211,a+.211,t-.225,t+.225,.67,1.383,0,2)
    # A dark rim, edge beams and thin longitudinal members visible inside.
    for t in [-11.741,-7.258,-3.245,0,3.245,7.258,11.741]:
        y=h-4.11*(t/12)**2-.191
        slab(.05,40.35,t-.067,t+.067,y-.212,y+.094,4)
    for x in (5,15,25,35):
        for v in (-5,5):
            y=h-4.11*(v/12)**2-.346
            slab(x-1.051,x+1.051,v-.168,v+.168,y-.085,y+.114,10)
            slab(x-.955,x+.955,v-.151,v+.151,y-.111,y-.076,2)
    for sign in [-1,1]:
        def edge(x1,x2,v,w,z1,z2,side,cap=None):
            lo,hi=sorted((v*sign,w*sign))
            slab(x1,x2,lo,hi,z1,z2,side,cap)
        edge(.34,40.19,11.28,11.56,.68,1.48,0,2)
        edge(.5,40.1,10.212,10.347,.759,.789,2)
        edge(.51,40.17,11.38,11.49,1.897,2.029,10)
        for j in range(23):
            x=.477+j*1.797
            edge(x,x+.091,11.36,11.52,1.43,1.931,5)
        # Low perimeter planters and painted barrier segments stop short
        # of the passage. Signs are omitted.
        edge(38.87,40.28,4.33,10.798,.71,1.23,6,8)
        for j in range(6):
            r=4.509+j*1.027
            edge(39.9,40.035,r,r+.105,1.21,1.97,5 if j%2 else 2)
            edge(39.05,39.791,r,r+.868,1.2,1.394+.213*sin(2*j)**2,8)
        edge(39.908,40.04,4.49,9.79,1.863,1.983,2)
    # The blue return is off-centre in the arrival sequence.
    slab(39.29,39.54,-11.94,-6.9,1.27,5.38,0)
    slab(39.51,39.76,-11.98,-6.83,5.19,5.44,10)
    slab(39.475,39.632,-11.46,-7.4,1.414,1.63,5)
    b.groups.append([b.ref,h,"visual estimate",0,None,len(b.faces)])
    return "omarskate",h


if __name__=="__main__":
    library("omarskate","Parque Omar · Pista cubierta",refinements=True)
