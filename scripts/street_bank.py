"""Avenida Central branch at the western end of the Balboa survey.

The five levels and red roof color are from w385160877 v8. The stepped
street wall, continuous canopy and vertical reveals use two open photographs.
All dimensions above the footprint are estimates. See STREETS.md.
Map data © OpenStreetMap contributors, ODbL 1.0.
"""
# SPDX-License-Identifier: CC0-1.0
from math import atan2, cos, hypot, sin
from shapely import Polygon
from shapely.geometry.polygon import orient
from centro_blender import Builder

# Slot zero is reserved for the default procedural glass in the street shader.
AUTO,ROOF,CREAM,LIME,STONE,JOINT,WINDOW,DARK,STEEL,BRONZE,RECESS,GLASS,SOFFIT = range(13)
PALETTE = [0xe3dfd2,0xa84742,0xf3eddf,0xe4d9c8,0x716f6b,0xc9c2b5,0x47454a,
           0x342f2e,0x646565,0x977957,0x504d49,0x646366,0xc8bfb1]


class Rotunda:
    def __init__(self,mesh):
        self.m=mesh
        ring=mesh.row['outline'][0]
        assert len(ring)==9
        self.rear=list(reversed(ring[1:4]))
        # The mapped edge of the pedestrian area and the side street
        # meet the two rear corners. Retract the end piers along the
        # party walls so the exposed stone stays off both walking routes.
        for end,setback in ((0,1.36),(2,1.58)):
            a,b=self.rear[end],self.rear[1]
            k=setback/hypot(b[0]-a[0],b[1]-a[1])
            self.rear[end]=tuple(p+k*(q-p) for p,q in zip(a,b))
        self.rear=[(x-.015,z-.045) for x,z in self.rear]
        # Fit the radius to the six turning vertices. The remaining three
        # points give the rear of the building. Keep the original OSM ring.
        arc=[ring[0],*reversed(ring[4:])]
        dx=sum(x for x,z in arc)/len(arc)
        dz=sum(z for x,z in arc)/len(arc)
        a=b=c=u=v=0
        for x,z in arc:
            x-=dx
            z-=dz
            a+=x*x
            b+=x*z
            c+=z*z
            u+=x*(x*x+z*z)/2
            v+=z*(x*x+z*z)/2
        self.x=dx+(c*u-b*v)/(a*c-b*b)
        self.z=dz+(a*v-b*u)/(a*c-b*b)
        self.r=sum(hypot(x-self.x,z-self.z) for x,z in arc)/len(arc)
        t=[atan2(z-self.z,x-self.x) for x,z in arc]
        assert sorted(t)==t and 10.9<self.r<11.1
        self.start=t[0]
        self.step=(t[-1]-t[0])/10

    def p(self,t,r):
        angle=self.start+t*self.step
        return self.x+r*cos(angle),self.z+r*sin(angle)

    def band(self,t0,t1,r,s,lo,hi,mat,n=1):
        # Slabs, faces and returns are separate. A shallow applied line
        # cannot substitute for the soffit of the main street canopy.
        a,b=self.p(t0,r),self.p(t0,s)
        Builder.wall(self.m,*a,*b,lo,hi,mat)
        for j in range(1,n+1):
            t=t0+(t1-t0)*j/n
            c,d=self.p(t,r),self.p(t,s)
            Builder.wall(self.m,*b,*d,lo,hi,mat)
            self.m.face(mat,[(*a,hi),(*c,hi),(*d,hi),(*b,hi)])
            self.m.face(SOFFIT,[(*a,lo),(*b,lo),(*d,lo),(*c,lo)])
            a,b=c,d
        Builder.wall(self.m,*b,*a,lo,hi,mat)

    def plane(self,t0,t1,r,lo,hi,mat,n=1):
        a=self.p(t0,r)
        for j in range(1,n+1):
            b=self.p(t0+(t1-t0)*j/n,r)
            Builder.wall(self.m,*a,*b,lo,hi,mat)
            a=b

    def footprint(self,r):
        return orient(Polygon([self.p(k/4,r) for k in range(41)]+self.rear),sign=1)

    def entrance(self):
        # Three entrance bays and two flanking windows. Do not reproduce signs.
        self.plane(0,10,8.44,0,3.78,RECESS,40)
        cuts=(0,1.24,3.13,5.72,8.31,10)
        for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
            x=(a+b)/2
            door=0<j<4
            w=(b-a)*.5-(.38 if j==1 else .322)
            self.band(x-w,x+w,8.41,8.64,.19 if door else .73,3.04,
                      WINDOW if door else GLASS,6)
            for offset in (-.92,-.46,0,.46,.92):
                t=x+offset*w
                self.band(t-.024,t+.024,8.58,8.72,.22 if door else .72,2.95,BRONZE)
            self.band(x-w-.048,x+w+.048,8.55,8.89,2.89,3.28,CREAM,6)
            if door:
                for k in range(3):
                    self.band(x-w-.07,x+w+.07,8.45,9.56-k*.255,0,.12+k*.145,JOINT,7)
            else:
                self.band(x-w-.07,x+w+.07,8.43,9.12,0,.77,STONE,6)
        for x in cuts:
            thickness=.333 if x==5.72 else .231
            a,b=max(0,x-thickness),min(10,x+thickness)
            self.band(a,b,8.4,9.34,0,3.73,STONE,2)
            for h in (.65,1.3,1.95,2.6,3.25):
                self.band(a+.011,b-.011,9.30,9.37,h-.024,h+.024,JOINT,2)
        self.band(0,10,8.30,11.64,3.702,3.856,RECESS,50)
        self.band(0,10,11.57,11.68,3.797,3.904,STEEL,50)
        self.plane(0,10,8.89,3.82,5.95,GLASS,40)
        for j in range(10):
            for x in (j+.094,j+.5):
                self.band(x-.04,x+.04,8.84,9.13,4.37,5.59,CREAM)
        self.band(0,10,8.8,9.64,3.89,4.47,DARK,40)
        self.band(0,10,8.81,9.47,5.49,5.99,CREAM,40)
        for j in range(6):
            x=j*2
            self.band(max(0,x-.12),min(10,x+.12),8.78,9.7,3.91,5.92,CREAM,3)

    def gallery(self):
        # The main facade has TWO tall rows and a lower clerestory,
        # even though the rear volume has five OSM levels.
        self.plane(0,10,9.26,5.86,13.47,CREAM,40)
        for j in range(10):
            for i in range(2):
                z=6.61+i*3.57
                self.band(j+.22,j+.78,9.18,9.34,z,z+2.24,WINDOW,3)
                for h in (.69,1.47,2.19):
                    self.band(j+.21,j+.79,9.31,9.4,z+h-.046,z+h+.036,DARK,3)
                self.band(j+.15,j+.85,9.28,9.68,z-.086,z+.056,LIME,4)
                self.band(j+.178,j+.242,9.19,9.55,z,z+2.31,CREAM)
                self.band(j+.758,j+.822,9.19,9.55,z,z+2.31,CREAM)
                self.band(j+.172,j+.828,9.22,9.54,z+2.24,z+2.39,LIME,4)
                if i==0:
                    self.band(j+.411,j+.589,9.24,9.5,z+2.72,z+3.12,JOINT)
                    self.band(j+.451,j+.549,9.48,9.55,z+2.81,z+3.05,LIME)
        for j in range(11):
            a,b=max(0,j-.16),min(10,j+.16)
            self.band(a,b,9.19,9.91,5.89,13.42,CREAM,3)
            self.band(a+.034,b-.034,9.86,9.96,6.16,13.34,STONE,2)
            for k in range(1,11):
                h=6.16+k*.64
                self.band(a+.032,b-.032,9.931,9.982,h,h+.029,JOINT,2)
            if j%2==0:
                self.band(a-.013,b+.013,9.23,10.07,5.76,6.01,CREAM,2)
        self.band(0,10,9.18,10.27,13.24,13.41,SOFFIT,50)
        self.band(0,10,9.17,11.82,13.4,13.62,CREAM,50)

    def side(self,start,end,left):
        # The approach photograph shows dark panels with pale joints,
        # deeply spaced vertical piers and a recessed ribbon above the eave.
        m=self.m
        length=hypot(end[0]-start[0],end[1]-start[1])
        n=7 if left else 6
        u=(end[0]-start[0])/length
        v=(end[1]-start[1])/length
        def pt(t,d):
            return start[0]+t*u-v*d,start[1]+t*v+u*d
        def strip(x,y,lo,hi,d,out,slot):
            a,b,c,f=pt(x,d),pt(y,d),pt(x,out),pt(y,out)
            Builder.wall(m,*c,*f,lo,hi,slot)
            Builder.wall(m,*a,*c,lo,hi,slot)
            Builder.wall(m,*f,*b,lo,hi,slot)
            m.face(slot,[(*a,hi),(*b,hi),(*f,hi),(*c,hi)])
            m.face(SOFFIT,[(*a,lo),(*c,lo),(*f,lo),(*b,lo)])
        Builder.wall(m,*start,*end,0,15.77,GLASS)
        for i in range(n):
            x=length*i/n
            y=length*(i+1)/n
            # Preserve the ends of the party wall at the rear.
            return_bay=i==0 if left else i==n-1
            d=-.09 if return_bay else -.49
            a=x+.031
            b=y-.027
            strip(a,b,0,1.06,.03,d,LIME)
            strip(a,b,3.61,4.28,.03,d-.04,CREAM)
            strip(a,b,5.4,6.05,.03,d-.033,LIME)
            strip(a,b,8.8,9.97,.03,d*.67,STONE)
            strip(a,b,12.41,13.41,.03,d*.66,CREAM)
            strip(a+.11,b-.11,13.38,13.61,.03,d-.238,CREAM)
            strip(a+.11,b-.11,15.43,16,.035,d,CREAM)
            for k in range(1,4):
                t=x+k*(y-x)/4
                strip(t-.044,t+.044,1.02,3.71,.04,-.09,STEEL)
                strip(t-.036,t+.036,13.55,15.48,.04,-.073,DARK)
            t=x+.26
            w=.76 if i%3 else 1.11
            strip(t,t+w,0,13.38,.033,d-.11,STONE)
            strip(t+w*.45,t+w*.49,.1,13.27,d-.092,d-.142,JOINT)
            for k in range(1,21):
                y=k*.635
                strip(t+.011,t+w-.016,y-.017,y+.017,d-.104,d-.14,JOINT)
        # The eave extends beyond the upper piers and wraps the corner.
        l,r=(3.05,length) if left else (0,length-3.05)
        strip(l,r,13.39,13.65,-.03,-1.31,CREAM)
        strip(l,r,13.59,13.72,-1.28,-1.48,SOFFIT)
        t=length if left else 0
        x=0 if left else 10
        p,q=pt(t,-1.48),self.p(x,11.82)
        hinge=Polygon([pt(t,0),p,q])
        if hinge.area>.0005:
            m.roof(hinge,13.62,CREAM)
            m.roof(hinge,13.4,SOFFIT,True)
            Builder.wall(m,*(p if left else q),*(q if left else p),13.4,13.62,CREAM)
        for t in (.26,length-.26):
            strip(max(t-.135,.11),min(t+.135,length-.11),13.5,15.69,.05,-.15,CREAM)

    def envelope(self):
        m=self.m
        rim=self.footprint(9.26)
        # Close the reveal at each transition between the curved facade
        # and the inset entrance. Both returns keep the mapped rear line.
        for t in (0,10):
            a,b,c=self.p(t,8.44),self.p(t,8.89),self.p(t,9.26)
            if t==0:
                Builder.wall(m,*c,*a,0,3.85,STONE)
                Builder.wall(m,*c,*b,3.85,5.95,STONE)
            else:
                Builder.wall(m,*a,*c,0,3.85,STONE)
                Builder.wall(m,*b,*c,3.85,5.95,STONE)
        self.side(self.p(10,9.26),self.rear[0],False)
        self.side(self.rear[-1],self.p(0,9.26),True)
        for a,b in zip(self.rear,self.rear[1:]):
            Builder.wall(m,*a,*b,0,15.68,LIME)
        # The stepped parapet screens the front windows of the top storey.
        self.plane(0,10,9.16,13.54,15.69,GLASS,40)
        self.band(.88,9.12,9.05,10.84,13.59,15.84,LIME,40)
        self.band(.83,9.17,10.76,10.98,15.79,16,CREAM,40)
        for i in range(1,9):
            t=.88+8.24*i/9
            self.band(t-.011,t+.011,10.77,10.874,13.84,15.59,JOINT)
        edge=rim.buffer(-.18,join_style='mitre')
        m.roof(edge,15.63,ROOF)
        m.roof(rim.difference(edge),15.77,CREAM)
        for a,b in zip(edge.exterior.coords,list(edge.exterior.coords)[1:]):
            Builder.wall(m,*a,*b,15.63,15.77,JOINT)
        for t in (0,10):
            a,b=self.p(t,9.16),self.p(t,9.26)
            Builder.wall(m,*(a if t else b),*(b if t else a),13.59,15.7,CREAM)


def bank(mesh):
    r=mesh.row
    assert (r['tags']['version'],r['levels'],r['height'],r['basis'])==(8,5,16,'levels')
    assert not r['parts'] and r['tags']['roof:colour']=='#a84742'
    mesh.palette=PALETTE
    m=Rotunda(mesh)
    m.entrance()
    m.gallery()
    m.envelope()
    mesh.groups.append([mesh.ref,16,'levels',0,5,len(mesh.faces)])
    return 'outline',16
