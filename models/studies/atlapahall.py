"""Atlapa · South arcade, tall hall and three open canopies.
See evidence/studies/atlapahall.json for source versions and interpretation.
"""
# SPDX-License-Identifier: CC0-1.0
from math import hypot
from pathlib import Path
import sys
from shapely.geometry.polygon import orient

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
from block_study import library
from centro_blender import make_poly


def build(b):
    h=b.row["height"]
    outline=make_poly(b.row["outline"])
    hall=b.ref=="w72925454"
    toll=b.ref=="w254084122"
    long=b.ref=="w1585020223"
    assert hall or toll or long or b.ref=="w1585020224"
    b.palette[:]=[0xf5f0e5,0xc3c5bf,0xd6cdbf,0x314554,0x202c37,0xcd794e,
                  0x17599b,0x65747b,0xeab735,0x9aabaa,0x6594a1,0xa65634,0x618052]

    if hall or toll:
        origin,c=b.row["outline"][0][1:3] if hall else b.row["outline"][0][:2]
        dx,dz=c[0]-origin[0],c[1]-origin[1]
        k=hypot(dx,dz)
        def at(x,v,y):
            return origin[0]+(dx*x+dz*v)/k,origin[1]+(dz*x-dx*v)/k,lift(y) if hall else y
    else:
        # A sheared parking roof fits its four surveyed corners.
        p,q,r,s=b.row["outline"][0]
        k=84 if long else 11.93
        def at(x,v,y):
            t=x/k
            u=v/10
            return (*((1-u)*(q[i]*(1-t)+r[i]*t)+u*(p[i]*(1-t)+s[i]*t) for i in (0,1)),y)

    def prism(low,high,m,top=None,skip=()):
        # The district renderer accepts triangles and quads. Split the
        # convex tapered caps before export so it renders every corner.
        if len(low)==8:
            for j in range(1,7):
                b.face(m,[low[0],low[j+1],low[j]])
                b.face(m if top is None else top,[high[0],high[j],high[j+1]])
        else:
            b.face(m,low[::-1])
            b.face(m if top is None else top,high)
        for j in range(len(low)):
            if j in skip:
                continue
            b.face(m,[low[j-1],low[j],high[j],high[j-1]])

    def box(a,c,u,v,y,H,m,top=None,shear=0):
        ring=[(a,u),(c,u),(c,v),(a,v)]
        prism([at(x,z,y) for x,z in ring],[at(x+shear,z,H) for x,z in ring],m,top)

    def shell(poly,y,Y,m,cap):
        y,Y=lift(y),lift(Y)
        ring=list(orient(poly,sign=1).exterior.coords)
        for a,c in zip(ring,ring[1:]):
            b.wall(*a,*c,y,Y,m)
        if y:
            b.roof(poly,y,4,True)
        b.roof(poly,Y,cap)

    def close(key,Y,basis,n=None):
        b.groups.append([key,Y,basis,0,n,len(b.faces)])

    if hall:
        assert h==6.4
        # Two gallery levels, four at the hall. No surveyed height in the
        # OSM tags. Estimate from the rectilinear south views and bay width.
        gallery=12.8
        crown=b.row["observed"]["visualPeak"]
        assert crown==30
        def lift(y):
            return y*gallery/6.4 if y<=6.4 else gallery+(y-6.4)*(crown-gallery)/6.4
        # Set both window walls back behind a continuous walkable portico.
        shell(outline.buffer(-5.2,join_style="mitre"),0,6.08,3,1)
        shell(outline.buffer(-.57,join_style="mitre"),2.94,3.21,2,7)
        shell(outline,3.054,3.49,0,2)
        box(131.38,194.51,.116,2.29,3.395,3.836,0)
        shell(outline.buffer(-1.55,join_style="mitre"),6.03,6.27,0,1)
        inner=outline.buffer(-2.46,join_style="mitre")
        shell(inner,6.21,6.4,2,1)
        for j in range(38):
            x=1.18+5.2*j
            box(x-.614,x+.614,.94,2.11,0,3.025,0)
            box(x-.731,x+.731,.832,2.186,2.66,3.173,0)
            if 5<x<189:
                box(x-.11,x+.11,5.023,5.32,.05,2.967,7)
                box(x-.61,x+.61,3.66,5.56,0,3.13,2)
            if 1<j<36 and j not in (7,13,18,26,30,31):
                box(x+.485,x+4.735,1.233,4.243,0,.283,2,0)
                box(x+.53,x+4.672,1.187,3.04,2.633,3.047,0)
            if j in (7,13,18,26,30,31):
                box(x+2.54,x+2.69,4.88,5.4,0,2.89,1)
                box(x+.41,x+4.636,4.903,5.32,1.994,2.097,1)
        for i in range(1,19):
            v=i*5.091
            for x in (1.05,193.88):
                box(x-.318,x+.318,v-.282,v+.282,0,3.03,0)
            if i%2:
                box(190.34,193.69,v-.47,v+.47,3.39,6.153,0,shear=-1.35)
                box(1.06,4.079,v-.43,v+.43,3.41,6.162,0,shear=1.45)
        # Cantilevered ochre screen. Stepped, splayed jambs at both ends.
        box(24,131,1.65,5.71,3.47,6.11,5)
        for i in range(43):
            x=24.57+i*2.471
            box(x,x+.074,1.601,1.69,3.5,6.01,11)
        box(22.8,132.28,1.125,2.126,3.42,3.68,0)
        box(24.3,130.96,1.09,2.01,5.935,6.232,0)
        for x,d in ((22.86,1.64),(130.17,-1.64)):
            box(x,x+1.88,1.03,4.91,3.455,6.211,0,shear=d)
        for x in (1.87,11.72,133.1,144.9,157.02,169.14,181.26,193.37):
            a=x-1.4 if x>140 else x+1.45
            prism([at(i,v,3.447) for i,v in ((x-.615,.92),(x+.615,.92),(x+.615,4.01),(x-.615,4.01))],
                  [at(i,v,6.118) for i,v in ((a-.493,1.816),(a+.493,1.816),(a+.493,5.13),(a-.493,5.13))],0)
        for a,c in ((2.08,22.93),(131.9,193.71)):
            box(a,c,2.126,2.365,3.62,3.715,7)
            for j in range(round((c-a)/2)):
                x=a+j*2
                box(x,x+.058,2.196,2.302,3.4,3.68,7)
        close(b.ref,gallery,"levels",2)
        key="w1328509084"
        tower=make_poly(b.row["parts"][key]["shapes"][0])
        shell(tower,6.34,12.73,0,2)
        shell(tower.buffer(-.57,join_style="mitre"),12.685,12.8,1,1)
        for i in range(14):
            x=137.97+i*3.01
            box(x,x+.084,20.946,21.277,6.514,12.654,2)
        # Blue triangular relief on the blank white face, no lettering.
        for a,d,m in ((154.86,2.04,6),(159.23,-2.035,10)):
            box(a,a+.725,20.319,21.361,6.62,11.69,m,shear=d)
        box(155.88,158.81,20.28,21.209,7.596,8.141,10)
        # Slot zero requests synthetic storey glazing from addCentro.
        # Keep the white plaster, sill faces and fins opaque at every LOD.
        white=len(b.palette)
        b.palette.append(0xf9f6ee)
        b.faces_meta[:]=[m or white for m in b.faces_meta]
        close(key,crown,"levels",4)
        return "atlapahall",crown

    def kiosk(x,v,y):
        box(x-.755,x+.755,v-1.129,v+1.129,y-.13,y+1.026,6)
        box(x-.71,x+.71,v-1.075,v+1.075,y+.992,y+2.039,4)
        for a in (-.677,.677):
            for t in (-1.061,1.061):
                box(x+a-.062,x+a+.062,v+t-.065,v+t+.065,y+.94,y+2.17,6)
        box(x-.806,x+.806,v-1.211,v+1.211,y+2.022,y+2.593,6,7)
        box(x-.515,x+.515,v-1.225,v-1.183,y+2.193,y+2.415,10)
        box(x-.766,x+.766,v-1.154,v+1.154,y+.941,y+1.051,7)
    if toll:
        assert h==9.6
        def curve(v):
            return h-1.78*((v-6.2)/6.03)**2
        def segment(l,r,u,v,low,high,m,skip=()):
            prism([at(l,u,low[0]),at(r,u,low[0]),at(r,v,low[1]),at(l,v,low[1])],
                  [at(l,u,high[0]),at(r,u,high[0]),at(r,v,high[1]),at(l,v,high[1])],m,skip=skip)
        def seams(i,n):
            return ([1] if i>0 else [])+([3] if i<n-1 else [])
        for j in range(16):
            u=.17+6.03*j/8
            v=.17+6.03*(j+1)/8
            H=[curve(u),curve(v)]
            segment(.15,k-.17,u,v,[i-.151 for i in H],H,7,seams(j,16))
        for v in (.39,2.97,6.2,9.43,12.017):
            Y=curve(v)
            box(.18,k-.25,v-.125,v+.125,Y-.417,Y-.109,4)
        # Local deck heights vary along the length of the toll line.
        # Keep the two trunk axes and the ramp free of piers and kiosks.
        islands=[(1.46,1.177),(10.24,.952),(14.06,.934),(26.45,.94),
                 (31.56,.923),(37.46,.64),(43.14,-.803),(47.5,-1.797),
                 (55.87,-1.876),(69.16,-1.883),(75.21,-1.918),(87.14,-2.45)]
        for i,(x,y) in enumerate(islands):
            ring=[(x-.473,.232),(x+.473,.232),(x+.952,1.791),(x+.952,10.466),
                  (x+.473,12.092),(x-.473,12.092),(x-.952,10.466),(x-.952,1.791)]
            prism([at(a,v,0) for a,v in ring],[at(a,v,y+.242) for a,v in ring],7,1)
            box(x-.715,x+.715,1.78,4.76,y+.165,y+.285,12)
            box(x-.715,x+.715,7.66,10.43,y+.165,y+.285,12)
            for v in (.98,11.411):
                box(x-.677,x+.677,v-.115,v+.115,y+.172,y+.651,8)
            for s in (-1,1):
                a=x+s*.821
                box(a-.101,a+.101,1.726,10.532,y+.173,y+.83,8)
                for j in range(14):
                    t=1.882+j*.59
                    u=a+s*.114
                    q=[at(u,t,y+.254),at(u,t+.272,y+.254),
                       at(u,t+.53,y+.74),at(u,t+.258,y+.74)]
                    b.face(4,q if s==1 else q[::-1])
            kiosk(x,6.2,y+.234)
            for v in (2.183,10.217):
                box(x-.221,x+.221,v-.22,v+.22,y+.175,curve(v)-.667,7)
                box(x-.318,x+.318,v-.312,v+.312,y+.183,y+1.362,1)
                box(x-.534,x+.534,v-.389,v+.389,curve(v)-1.137,curve(v)-.145,7)
                box(x-.629,x+.629,v-.274,v+.274,4.706,6.75,3)
                box(x-.516,x+.516,v-.301,v+.301,4.844,6.599,6)
            for j in range(12):
                u=.18+j
                v=u+1
                H=[curve(u)-.868,curve(v)-.868]
                segment(x-.101,x+.101,u,v,[p-.132 for p in H],H,7,seams(j,12))
                R=[H[0] if j%2 else H[0]+.741,H[1]+.741 if j%2 else H[1]]
                segment(x-.067,x+.067,u,v,[p-.113 for p in R],R,1,seams(j,12))
            if i:
                c=(x+islands[i-1][0])/2
                for v in (.41,11.97):
                    box(c-1.211,c+1.211,v-.105,v+.105,6.284,7.731,4)
                    box(c-1.118,c+1.118,v-.122,v+.122,6.395,7.61,9)
        for j in range(26):
            u=.34+j*.468
            y=curve(u)
            box(.219,k-.28,u-.039,u+.039,y-.237,y-.106,7)
        # Longitudinal triangular lattice visible at the lip.
        for v in (.79,11.61):
            box(.152,k-.182,v-.082,v+.082,6.409,6.562,1)
            for i in range(54):
                x=.172+(k-.4)*i/54
                X=.172+(k-.4)*(i+1)/54
                y,Y=(6.513,7.965) if i%2 else (7.965,6.513)
                prism([at(x,v-.045,y-.11),at(X,v-.045,Y-.11),at(X,v+.045,Y-.11),at(x,v+.045,y-.11)],
                      [at(x,v-.045,y),at(X,v-.045,Y),at(X,v+.045,Y),at(x,v+.045,y)],1,skip=([0] if i>0 else [])+([2] if i<53 else []))
    else:
        assert h==4
        box(.003,k-.003,.007,9.993,3.592,h,0,1)
        for v in (.58,4.917,9.495):
            box(.047,k-.047,v-.14,v+.14,3.413,3.637,7)
        for x in ([1.57+8.98*j for j in range(10)] if long else [1.76,9.92]):
            box(x-.969,x+.969,.57,9.24,0,.238,1)
            for v in (1.79,8.13):
                box(x-.112,x+.112,v-.147,v+.147,.19,3.603,7)
                box(x-.155,x+.155,v-.19,v+.19,.222,1.16,6)
            box(x-.112,x+.112,.18,9.88,3.304,3.616,7)
            kiosk(x,5.04,.257)
    close(b.ref,h,b.row["basis"])
    return "atlapahall",h


if __name__=="__main__":
    library("atlapahall","Atlapa · Galería, peaje y accesos",refinements=True)
