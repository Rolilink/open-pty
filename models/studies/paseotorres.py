"""Matisse and Regalia · Paseo del Mar.
Preserve tagged overall heights, floor counts and every original part ID.
Seaward relief is inferred from dated public photos. Side and back details,
floor intervals, profile depths, and planting are illustrative.
"""
# SPDX-License-Identifier: CC0-1.0
from pathlib import Path
from math import cos, hypot, pi, sin
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
from block_study import library
from centro_blender import make_poly
from shapely.geometry.polygon import orient
from shapely.geometry import Polygon


def build(b):
    mat=b.ref=="w894389297"
    assert mat or b.ref=="w894389296"
    assert b.row["height"]==(240 if mat else 215)
    # District slot zero applies procedural window bands. Reserve it here.
    b.palette[:]=[0x969c9c,0xf6f2e8,0xd0c4ae,0x344959,0x162736,0x8a9caa,
                  0x2e6891,0xb3c6cb,0xb5aba1,0x1e364a,0x426245,0x7a9a5e,
                  0x566a76,0x4b89ae,0xeee6d2,0x243443]
    if mat:
        origin,end=b.row["outline"][0][1:3]
    else:
        origin,end=b.row["outline"][0][2:4]
    dx,dz=end[0]-origin[0],end[1]-origin[1]
    span=hypot(dx,dz)
    def point(x,v,y):
        return (origin[0]+(dx*x+dz*v)/span,origin[1]+(dz*x-dx*v)/span,y)
    def loft(a,c,y,Y,m,cap=None,ends=(True,True)):
        low=[point(*p,y)for p in a]
        high=[point(*p,Y)for p in c]
        if ends[0]:
            b.face(m,low[::-1])
        if ends[1]:
            b.face(m if cap is None else cap,high)
        for i in range(4):
            b.face(m,[low[i-1],low[i],high[i],high[i-1]])
    def rect(a,c,v,w):
        return [(a,v),(c,v),(c,w),(a,w)]
    def box(a,c,v,w,y,Y,m,cap=None):
        xy=rect(a,c,v,w)
        loft(xy,xy,y,Y,m,cap)
    def body(poly,y,Y,m,roof,soffit=4):
        ring=list(orient(poly,sign=1).exterior.coords)
        for p,q in zip(ring,ring[1:]):
            b.wall(*p,*q,y,Y,m)
        if y>0:
            b.roof(poly,y,soffit,True)
        b.roof(poly,Y,roof)
    def part(k):
        return make_poly(b.row["parts"][k]["shapes"][0])
    def register(k,h,basis,base,n):
        b.groups.append([k,h,basis,base,n,len(b.faces)])
    def hedge(a,c,z,y):
        box(a,c,z,z+.81,y,y+.5,2)
        for i in range(int((c-a)/1.18)):
            x=a+.09+1.18*i
            box(x,x+1.169,z+.044,z+.763,y+.489,y+.913+.21*sin(i*1.62),10,11)
    def balcony(x,z,w,y,advance,glass,cap,split):
        # Four chords at different depths. A return and a shaded underside
        # give each floor a real silhouette from an oblique street camera.
        bow=.6 if split else .965
        corners=[(x,z+.637),(x+w*.211,z+.135-bow*.73),(x+w*.519,z-bow),
                 (x+w*.82,z+.114-bow*.69),(x+w,z+.538)]
        for i,((a,v),(c,u)) in enumerate(zip(corners,corners[1:])):
            lo=[(a,v),(c,u),(c,z+advance),(a,z+advance)]
            q=[point(*s,y) for s in lo]
            t=[point(*s,y+.349) for s in lo]
            b.face(12,q[::-1])
            b.face(cap,t)
            for j in [0,2]+([3]if not i else[])+([1]if i==3 else[]):
                k=(j+1)%4
                b.face(cap,[q[j],q[k],t[k],t[j]])
            for material,dy,height in ((glass,.347,.924),(cap,1.254,.133)):
                b.face(material,[point(a,v+.086,y+dy),point(c,u+.086,y+dy),
                       point(c,u+.086,y+dy+height),point(a,v+.086,y+dy+height)])
        for a,v in (corners[0],corners[-1]):
            box(a-.054,a+.054,v+.086,z+advance,y+.229,y+1.254,glass)
        if split:
            u=corners[2][0]
            box(u-.061,u+.061,z-bow+.07,z+advance,y+.248,y+1.216,1)
    if mat:
        tower,podium,low="w1309963785","w1309963786","w1309963787"
        body(part(low),0,3.2,8,12)
        register(low,3.2,"levels",0,1)
        # A deep open vehicle court and a screened seven-storey podium.
        box(.334,41.191,17.906,50.613,0,22.279,4,12)
        box(.31,41.247,9.366,18.088,4.536,22.27,9,12)
        box(.573,41.058,.419,18.31,.024,.112,5)
        box(8.554,35.007,15.878,17.93,.108,4.562,6)
        for x in (6.12,12.452,19.122,25.612,31.902,37.883):
            box(x,x+.65,10.18,10.996,.107,4.626,2)
            box(x,x+.187,15.638,16.296,.112,4.526,14)
        box(.272,41.378,1.462,9.676,4.799,22.34,9,5)
        box(.193,41.46,.57,10.276,4.53,4.93,2,12)
        for x in (2.144,9.803,18.712,31.415,39.869):
            box(x-.34,x+.34,2.401,3.122,0,4.655,14)
        for v in (10,16,22,28,34,40,46):
            for x in (.104,41.185):
                box(x,x+.214,v,v+.51,0,22.301,2)
        for i in range(6):
            y=4.914+i*2.865
            box(.116,41.466,1.31,50.627,y,y+.285,8,12)
        # The pale wave reads through slim, projecting graphite mullions.
        for i in range(54):
            x=.384+i*.763
            box(x,x+.106,.431,1.612,4.881,22.4,12,5)
            if i==53:
                continue
            for k in range(3):
                def wave(t):
                    return 8.02+k*5.302+1.025*sin(t*.132+.484+k*1.815)
                a,c=x+.095,x+.771
                v=.608
                Y,H=wave(i),wave(i+1)
                b.face(7,[point(a,v,Y),point(c,v,H),point(c,v,H+.491),point(a,v,Y+.491)])
        for i in range(29):
            z=.577+i*.666
            box(40.763,41.489,z,z+.158,4.882,22.36,5,1)
        box(41.414,41.51,.473,19.665,21.968,22.411,1)
        # Outer walls keep the side parking slots open above the piers.
        box(.164,41.436,1.1,50.491,22.183,22.4,8,2)
        hedge(.504,7.951,1.839,.06)
        hedge(31.416,40.677,1.294,.05)
        register(podium,22.4,"levels",0,7)
        footprint=part(tower)
        body(footprint.buffer(-.307,join_style="mitre"),22.36,237.17,3,5)
        # The main glass screen stands behind the balcony stack.
        box(7.589,40.91,18.905,20.44,22.382,237.29,9)
        for x in (8.094,9.721,11.348,12.975,34.933,36.54,38.147,39.754):
            box(x,x+.087,18.672,19.216,22.394,237.581,5)
        for x in (7.263,40.501):
            box(x,x+.652,19.185,39.94,22.323,238.195,1)
        for x in (7.135,40.925):
            box(x,x+.452,21.093,23.807,22.338,237.31,4)
        for i in range(48):
            y=22.4+i*(214.64/48)
            # A flat service strip in the west return and inset openings.
            for x in (7.151,41.056):
                box(x,x+.157,25.09,26.06,y+.956,y+2.77,4)
                box(x,x+.157,31.577,32.523,y+1.104,y+2.826,9)
            box(7.336,41.192,18.543,20.928,y,y+.207,5)
            balcony(13.354,16.221+.118*sin(i*.151),20.89,y+.031,2.948,12,1,True)
            for x in (13.124,23.839,34.162):
                box(x,x+.211,18.115,19.294,y+.195,y+4.481,14)
            box(7.306,15.226,39.872,40.254,y+.194,y+.414,5)
            box(29.2,39.3,39.633,40.095,y+.187,y+.417,5)
        body(footprint.buffer(-.212,join_style="mitre"),237.1,237.622,1,8)
        box(11.87,38.697,20.547,26.51,237.398,239.416,12)
        box(24.116,33.418,24.97,35.08,237.35,240,5,2)
        register(tower,240,"height",22.4,55)
        return "paseotorres",240

    # Regalia's two ribbons meet along a 45/50-storey split. Scale the
    # unmeasured shorter return to the height-tagged 215 m main volume.
    tall,wing,base="w1310967228","w1310967229","w1310967230"
    box(.142,44.889,17.24,71.567,0,15.778,9,12)
    for i in range(5):
        y=2.451+i*2.69
        box(.114,44.858,17.064,71.666,y,y+.39,8)
    for j in range(8):
        v=17.346+7.602*j
        for x in (.097,44.603):
            box(x,x+.359,v,v+.68,0,15.898,1)
    box(.144,44.878,17.066,71.683,15.659,16,2,8)
    for x in (3.97,8.063,37.991,42.13):
        box(x,x+.514,2.27,18.062,0,15.889,14)
    hedge(.48,6.84,.85,.093)
    hedge(38.599,44.497,2.159,.081)
    register(base,16,"levels",0,5)
    # The parent remains pickable at the warm front panel and open portal.
    box(10.192,36.758,10.24,17.94,0,16.067,4)
    for x in (12.135,15.971,30.63,35.266):
        box(x,x+.472,1.011,2.706,0,6.14,1)
    box(15.595,31.504,-3.524,10.58,5.673,15.823,2,9)
    box(15.664,31.427,-3.688,-3.475,5.71,5.968,1)
    box(15.684,31.431,-3.691,-3.456,15.392,15.726,1)
    # Shadow gaps between the leading blades of the entrance.
    box(15.692,31.428,-3.808,2.436,15.623,15.962,1,12)
    box(15.812,31.305,-3.892,2.363,16.721,17.073,1,12)
    box(15.849,31.299,-2.933,2.387,15.953,16.737,4)
    box(31.607,32.235,-1.465,2.397,5.713,16.56,8)
    # Narrow abstract shadow grooves. Never bake sign graphics into the model.
    for i in range(3):
        box(22.726+i*.354,24.669+i*.354,-3.641,-3.452,
            10.92-i*.394,11.125-i*.394,12)
    register(b.ref,215,"height",0,50)
    pitch=215/50
    for east,key,count in ((False,wing,45),(True,tall,50)):
        end=count*pitch
        poly=part(key)
        # Cut the front of the solid core back behind the balcony glazing.
        # A full part extrusion would swallow the curved terrace fronts.
        recess=Polygon([point(x,v,0)[:2] for x,v in rect(8,39,-5,2.511)])
        core=poly.buffer(-.249,join_style="mitre").difference(recess)
        assert core.geom_type=="Polygon" and core.is_valid
        body(core,15.941,end-.613,14,8)
        # Dark side glazing between the warm concrete blades.
        if east:
            box(37.372,37.739,2.514,13.927,13.826,end-.52,1)
            box(34.271,34.877,15.262,23.819,15.942,end-.633,9)
            box(37.829,38.169,24.854,39.547,14.786,end-.505,1)
            box(37.684,38.144,6.102,7.253,15.823,end-.684,9)
        else:
            box(8.898,9.351,.268,39.562,12.397,end-.539,14)
            box(8.817,9.4,13.892,18.679,15.74,end-.636,6)
        a,c=(31.806,37.711) if east else (9.148,15.176)
        lo=-2.453 if east else .193
        for i in range(count):
            y=i*pitch
            def ribbon(j):
                t=j/count
                # A slight variation in both setback and the outside edge.
                s=.413+.368*sin(t*pi*2.19-.831)
                k=.492+.432*cos(t*pi*2.48+.731)
                return rect(a if east else a+s,c-s if east else c,lo+k,2.87)
            if i:
                bottom,top=ribbon(i),ribbon(i+1)
                loft(bottom,top,y,y+pitch,6 if i%4!=2 else 13,ends=(i==1,i==count-1))
                for j in (1,2,3):
                    u=a+(c-a)*j/4
                    box(u,u+.071,bottom[0][1]-.097,top[0][1]+.256,y+.228,y+pitch-.081,5)
                box(a+.113,c-.031,lo+.015,2.944,y,y+.186,1)
                u=c-.55 if east else a+.03
                box(u,u+.366,lo+.036,2.998,y+.02,y+pitch-.018,14)
            if i>=5:
                lateral=37.97 if east else 8.764
                box(lateral,lateral+.171,9.58,10.373,y+1.25,y+2.823,4)
                box(lateral,lateral+.171,30.568,31.534,y+1.34,y+2.891,5)
        body(poly.buffer(-.119,join_style="mitre"),end-.742,end,1,8)
        if not east:
            box(15.62,19.282,-1.508,2.897,15.676,end-.209,4)
        else:
            box(19.204,31.613,-1.423,2.892,15.651,end-.218,3)
            for j in range(6):
                x=19.69+1.824*j
                box(x,x+.094,-1.541,-1.326,15.632,213.54,5)
            for i in range(4,50):
                y=i*pitch
                x=15.719 if i<45 else 19.52
                width=31.446-x
                balcony(x,-2.855+.073*sin(i*.407),width,y,2.177,12,1,False)
                if i<7:
                    hedge(x+.134,x+width-.142,-2.277,y+.274)
            box(21.51,30.847,-2.866,1.702,213.052,215,14,1)
        register(key,round(end,2),"height" if east else "levels",0,count)
    return "paseotorres",215


if __name__=="__main__":
    library("paseotorres","Matisse y Regalia · Paseo del Mar",refinements=True)
