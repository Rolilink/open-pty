"""Five mapped floors on the hospital's Balboa frontage.

See evidence/streets/abeja.json. The northeast curtain wall, pier relief
and segmented west arch are estimates inferred from a street sequence.
Map data © OpenStreetMap contributors, ODbL 1.0.
"""
# SPDX-License-Identifier: CC0-1.0
from math import cos, hypot, pi, sin
from shapely import Polygon
from shapely.geometry.polygon import orient
from centro_blender import Builder, make_poly

BANDS, ROOF, PALE, GLASS, DARK, BLUE, RED, ORANGE, GOLD, GREEN, RAIL, PANE, WALL = range(13)
PALETTE = [0xe7e7dd, 0xbdbfbd, 0xf5f5e9, 0x53646a, 0x233941, 0x315c98,
           0x9f383b, 0xda6534, 0xe7bc36, 0x77ac56, 0x819296, 0x8ea2a0, 0xe7e7dc, 0x886845, 0x638944, 0x347458]


class Elevation:
    """Along the outside edge, positive depth into the outline."""
    def __init__(self,mesh,a,b):
        self.mesh = mesh
        self.x,self.z = a
        self.length = hypot(b[0]-a[0],b[1]-a[1])
        self.u,self.v = (b[0]-a[0])/self.length,(b[1]-a[1])/self.length

    def point(self,x,depth):
        return self.x+self.u*x-self.v*depth,self.z+self.v*x+self.u*depth

    def wall(self,a,b,bottom,top,mat):
        Builder.wall(self.mesh,*self.point(*a),*self.point(*b),bottom,top,mat)

    def bar(self,x,y,left,right,lo,hi,mat):
        p=Polygon([self.point(t,d) for t,d in ((x,left),(y,left),(y,right),(x,right))])
        self.prism(p,lo,hi,mat)

    def prism(self,poly,lo,hi,mat):
        p=orient(poly,sign=1)
        ring=list(p.exterior.coords)
        for a,b in zip(ring,ring[1:]):
            Builder.wall(self.mesh,*a,*b,lo,hi,mat)
        self.mesh.roof(p,hi,mat)
        self.mesh.roof(p,lo,mat,True)

    def shaft(self,x,d,r,lo,hi,material):
        points=[self.point(x+r*cos(pi*i/8),d+r*sin(pi*i/8)) for i in range(16)]
        self.prism(Polygon(points),lo,hi,material)

    def arch(self,a,b):
        # Radial joints follow the opening. The red base pier carries the
        # horizontal color courses up to the yellow spandrel and blue cap.
        m=self.mesh
        mid=(a+b)/2
        rad=(b-a)/2-.88
        spring=3.65
        rise=3.68
        x=[a,mid-rad]+[mid-rad*cos(pi*i/20) for i in range(1,20)]+[mid+rad,b]
        sill=[0,spring]+[spring+rise*sin(pi*i/20) for i in range(1,20)]+[spring,0]
        def pt(t,y,d):
            return (*self.point(t,d),y)
        def strip(lo,hi,p,q,mat):
            if q-p<.009:
                return
            m.face(mat,[pt(lo,p,.079),pt(lo,q,.079),pt(hi,q,.079),pt(hi,p,.079)])
        for l,r in ((a,mid-rad),(mid+rad,b)):
            for lo,hi,c in ((0,1.94,BLUE),(1.94,3.65,RED)):
                strip(l,r,lo,hi,c)
            for t in (l,r):
                self.wall((t,.079),(t,1.45),0,spring,RED)
            self.wall((l,1.45),(r,1.45),0,spring,RED)
        for i in range(1,len(x)-2):
            l,r=x[i],x[i+1]
            y,z=sill[i],sill[i+1]
            # The bevel catches light on the underside of each arch segment.
            col=RED if i<=3 or i>17 else ORANGE if i<8 or i>13 else GOLD
            m.face(col,[pt(l,y,.078),pt(l,y+.21,-.097),
                        pt(r,z+.21,-.097),pt(r,z,.078)])
            m.face(col,[pt(l,y+.21,-.097),pt(l,y+.51,.078),
                        pt(r,z+.51,.078),pt(r,z+.21,-.097)])
            # The opening and the two returned surfaces are real geometry.
            m.face(PALE,[pt(l,y,.079),pt(r,z,.079),pt(r,z,1.45),pt(l,y,1.45)])
        for i,(l,r) in enumerate(zip(x,x[1:])):
            y,z=(max(spring,t) for t in sill[i:i+2])
            mat=RED if i<4 or i>17 else ORANGE if i<8 or i>13 else GOLD
            m.face(mat,[pt(l,y,.079),pt(l,8.44,.079),pt(r,8.44,.079),pt(r,z,.079)])
            m.face(DARK,[pt(r,z,1.45),pt(r,8.44,1.45),pt(l,8.44,1.45),pt(l,y,1.45)])
            if 2<=i<=20 and i%2==0:
                t=(l-mid)
                v=mid+1.05*t
                m.face(ORANGE if mat==GOLD else RED,
                       [pt(l-.017,y,.066),pt(v-.017,8.44,.066),
                        pt(v+.017,8.44,.066),pt(l+.017,y,.066)])
        for t in (a,b):
            self.wall((t,.079),(t,1.45),spring,8.44,GOLD)
        self.bar(a-.04,b+.04,.01,1.34,8.44,8.77,BLUE)

    def bands(self,a,b,d,lo,hi,n,pier=False):
        for i in range(n):
            x=a+(b-a)*i/n
            y=a+(b-a)*(i+1)/n
            self.wall((x,d),(y,d),lo,hi,GLASS if i%4 else DARK)
            self.bar(x,x+.058,d-.092,d+.025,lo+.03,hi-.02,RAIL)
        if pier:
            self.bar(a+.05,b-.05,d-.115,d+.032,lo+.38,lo+.47,RAIL)

    def curved(self):
        # Approach from the east. A concave ribbon of glazing separates
        # the service side from the end pier looking down Balboa.
        l,r=self.length-29.6,self.length-1.16
        n=18
        pts=[(l+(r-l)*k/n,.83+2.57*sin(pi*k/n)) for k in range(n+1)]
        self.wall((0,0),(l,0),0,16,WALL)
        self.wall((l,0),pts[0],0,16,PALE)
        self.wall(pts[-1],(r,0),0,16,PALE)
        self.wall((r,0),(self.length,0),0,16,WALL)
        for k,(a,b) in enumerate(zip(pts,pts[1:])):
            e=Elevation(self.mesh,self.point(*a),self.point(*b))
            w=e.length
            for lo,hi,c in ((0,1.2,DARK),(1.2,3.3,GLASS),(3.3,6.32,WALL),
                           (6.32,9.36,PANE),(9.36,12.42,GLASS),
                           (12.42,15.21,PANE),(15.21,16,WALL)):
                self.wall(a,b,lo,hi,c if k not in (0,17) else PALE)
            e.bar(.02,.089,-.092,.042,6.23,15.48,RAIL)
            for level,mat in [(6.28,GOLD),(9.37,ORANGE),(12.44,RED),(15.22,BLUE)]:
                e.bar(-.024,w+.024,-.37,.04,level-.18,level+.143,mat)
            if k in [1,5,11,16]:
                e.shaft(w*.46,-.36,.243,0,9.32,PALE)
        for y in (3.2,6.4,9.6,12.8,15.64):
            self.bar(.1,l-.31,-.09,.034,y-.18,y+.056,BLUE)
        self.porch(l+11.13)
        self.porch(l+17.81)
        return pts

    def porch(self,center):
        # A rounded white shade in front of the lower glazing.
        for i in range(20):
            x=center-3.2*cos(pi*i/20)
            y=center-3.2*cos(pi*(i+1)/20)
            a=3.57+.97*sin(pi*i/20)
            b=3.57+.97*sin(pi*(i+1)/20)
            points=[(*self.point(t,d),h) for t,d,h in
                    [(x,.27,a),(x,2.72,a),(y,2.72,b),(y,.27,b)]]
            self.mesh.face(PALE,points)
            self.mesh.face(WALL,[(*p[:2],p[2]-.118) for p in reversed(points)])
            self.mesh.face(PALE,[(*self.point(x,.27),a-.118),points[0],
                                 points[-1],(*self.point(y,.27),b-.118)])
        for x in (center-3.18,center+3.18):
            self.shaft(x,.47,.081,0,3.57,RAIL)

    def garden(self):
        # Visible perimeter fence and approach palms. The columns are
        # independent from the glass, and the west doors remain accessible.
        for i in range(7):
            a=1+i*3.62
            b=a+3.62
            self.bar(a,a+.24,-2.7,-2.39,0,1.77,WALL)
            self.bar(a-.05,a+.29,-2.75,-2.34,1.77,1.88,RAIL)
            self.bar(a+.24,b,-2.65,-2.42,-.91,-.042,RAIL)
            for y in (.04,1.32,1.51):
                self.bar(a+.237,b,-2.57,-2.51,y,y+.068,DARK)
            for j in range(14):
                t=a+.37+j*.239
                self.bar(t,t+.043,-2.561,-2.521,-.17,1.59,DARK)
        self.bar(b,b+.24,-2.7,-2.39,0,1.77,WALL)
        self.bar(b-.05,b+.29,-2.75,-2.34,1.77,1.88,RAIL)
        for k,(x,h) in enumerate([(3.43,7.7),(10.2,5.9),(21.4,8.27)]):
            self.shaft(x,-1.31,.169,0,h,13)
            self.shaft(x,-1.31,.22,h-.46,h+.208,15)
            for j in range(11):
                a=(j*2*pi/11)+k*1.713
                extent=1.87+.49*cos(4*a)
                height=.84+.74*sin(3*a)
                def tip(t,side):
                    w=.34*sin(pi*t)*side if 0<t<1 else 0
                    return (*self.point(x+t*extent*cos(a)-w*sin(a),
                                        -1.31+t*extent*sin(a)+w*cos(a)),
                            h+height*t+2.22*t*(1-t)-.97*t*t-.17*abs(w))
                for l in range(4):
                    for sign,slot in ((1,14),(-1,15)):
                        vs=[tip(l/4,0),tip(l/4,sign),tip((l+1)/4,sign),tip((l+1)/4,0)]
                        vs=list(dict.fromkeys(vs))
                        # The pointed tips share only a single vertex.
                        if sign<0:
                            vs.reverse()
                        self.mesh.face(slot,vs)
                        self.mesh.face(15,[(x,z,y-.05) for x,z,y in reversed(vs)])

    def frontage(self):
        # The street face steps behind the columns. The arch is an
        # attached portico at the west end, open to the entrance behind.
        n=self.length
        a,b=.92,n-10.45
        d=3.11
        self.wall((0,0),(a,0),0,16,PALE)
        self.wall((a,0),(a,d),0,12.52,WALL)
        self.wall((b,d),(b,0),0,12.52,WALL)
        self.wall((b,0),(b+.37,0),0,16,WALL)
        self.wall((b+.37,0),(b+.37,3.25),0,11.19,WALL)
        self.wall((n-.41,3.25),(n-.41,0),0,11.19,PALE)
        self.wall((n-.41,0),(n,0),0,16,PALE)
        for lo,hi in ((0,3.37),(3.37,6.4),(6.4,9.6),(9.6,12.52)):
            self.wall((a,d),(b,d),lo,lo+1.23,WALL if lo else DARK)
            self.bands(a,b,d,lo+1.23,hi-.17,18,not lo)
            self.wall((a,d),(b,d),hi-.17,hi,PALE)
            self.bar(a+.05,b-.05,d-.44,d+.044,lo+1.1,lo+1.29,PALE)
        for s in [1.97,7.78,13.61,19.46,25.22]:
            self.shaft(s,.72,.493,0,12.34,PALE)
            self.shaft(s,.72,.546,.16,.64,BLUE)
            for level in (3.72,6.91,10.01):
                self.bar(s-.624,s+.624,.096,1.34,level,level+.32,BLUE)
                self.shaft(s,.72,.518,level-.17,level+.08,BLUE)
            for i,c in enumerate((RED,GOLD,GREEN)):
                v=.595+i*.085
                self.bar(s-v,s+v,.82-v,.82+v,11.83+.23*i,12.09+.23*i,c)
        for j in range(1,4):
            self.bar(a+.05,b-.05,d-.53,d+.07,j*3.2-.21,j*3.2+.039,PALE)
        self.bar(a-.1,b+.16,.024,d+.13,12.52,12.98,PALE)
        self.bands(a,b,.28,12.98,15.35,18)
        self.bar(a-.08,b+.045,.032,.433,15.35,16,PALE)
        self.wall((b+.37,3.25),(n-.41,3.25),0,.81,DARK)
        self.bands(b+.37,n-.41,3.25,.81,4.02,7,True)
        for t in (n-7.35,n-5.48,n-3.59):
            self.bar(t-.087,t+.087,3.016,3.225,.1,3.94,PALE)
        self.bar(b+.35,n-.39,1.42,3.31,3.83,4.15,WALL)
        self.wall((b+.37,3.25),(n-.41,3.25),4.02,5.36,WALL)
        self.bands(b+.37,n-.41,3.25,5.36,7.89,7)
        self.wall((b+.37,3.25),(n-.41,3.25),7.89,11.19,PALE)
        self.wall((b+.37,0),(n-.41,0),11.19,16,WALL)
        self.arch(b+.49,n-.53)
        for i,j,w,y in ((a,b,d,12.52),(b+.37,n-.41,3.25,11.19)):
            p=Polygon([self.point(t,h) for t,h in ((i,0),(j,0),(j,w),(i,w))])
            self.mesh.roof(p,y,PALE,True)
            # Front grade lies about 60 cm below the tile datum.
            self.mesh.roof(p,-.538,RAIL)
            self.wall((i,0),(j,0),-.94,-.538,RAIL)
        for k in range(4):
            self.bar(n-7.86,n-3.08,1.31+k*.326,3.237,-.59,-.39+.16*k,PALE)
        for t in (3.22,6.43,9.61,12.75):
            self.bar(.022,a-.01,-.072,.045,t-.08,t+.12,BLUE)


def hospital(mesh):
    row=mesh.row
    points=row['outline'][0]
    assert (len(points),row['levels'],row['height'],row['basis'])==(17,5,16,'levels')
    p=make_poly(row['outline'])
    mesh.palette=PALETTE
    # Indexed against w913235074 v2 in the dated extract.
    assert row['tags']['version']==2 and not row['parts']
    for j,v in enumerate(points):
        e=Elevation(mesh,points[(j+1)%len(points)],v)
        if j==9:
            assert 37<e.length<38
            e.frontage()
            e.garden()
        elif j==13:
            assert 48<e.length<49
            curve=e.curved()
            # Carry the curved face through the eaves and the roof outline.
            p=Polygon([*points[:14],e.point(curve[-1][0],0),
                       *(e.point(*t) for t in reversed(curve)),
                       e.point(curve[0][0],0),*points[14:]])
            assert p.is_valid
        else:
            e.wall((0,0),(e.length,0),0,16,WALL if j in (10,11,12) else BANDS)
            if j in (10,11,12):
                for h in (3.18,6.35,9.53,12.72,15.74):
                    e.bar(.03,e.length-.03,-.113,.04,h-.11,h+.11,BLUE)
    # Pale parapet returns make the folded eaves readable from above.
    cap=p.difference(p.buffer(-.31,join_style="mitre"))
    flat=p.buffer(-.31,join_style="mitre")
    assert flat.geom_type=='Polygon'
    mesh.roof(cap,16,PALE)
    mesh.roof(flat,15.66,ROOF)
    ring=list(orient(flat,sign=-1).exterior.coords)
    for a,b in zip(ring,ring[1:]):
        Builder.wall(mesh,*a,*b,15.66,16,RAIL)
    mesh.groups.append([mesh.ref,16,'levels',0,5,len(mesh.faces)])
    return 'outline',16
