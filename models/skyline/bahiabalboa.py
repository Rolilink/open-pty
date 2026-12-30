"""PH Bahía Balboa. Model estimated from the elevated street sequence.

The OSM parent describes the full site. Keep the tower, podium, solid
service spine, side galleries and two crown steps in every silhouette.
The dated ad visible in the photographs is deliberately omitted.
Map data © OpenStreetMap contributors, ODbL 1.0. See bahiabalboa.md.
"""
# SPDX-License-Identifier: CC0-1.0
from shapely import Polygon
from balboa_kit import Part, Edge, edges
from balboa_rectangles import AvenueBlock


class Bahia(AvenueBlock):
    def __init__(self,filename):
        super().__init__(filename)
        self.p=self.d['facadeProfile']
        self.street_edge=max((e for e in edges(self.base) if e.length>24),key=lambda e:e.v*.877-e.u*.481)
        self.axis=self.street_edge
        assert 29<self.axis.length<32
        p=self.p
        a,b=p['left'],p['right']
        c=(a+b)*.5
        l,r=c-p['coreWidth']*.5,c+p['coreWidth']*.5
        f,g,h=p['front'],p['wing'],p['back']
        self.a,self.b,self.c,self.l,self.r=a,b,c,l,r
        # Both ends of the spine stop in front of the gallery glazing.
        self.upper=Polygon([self.pt(x,z) for x,z in (
            (a,g),(l,g),(l,f),(r,f),(r,g),(b,g),(b,h),(a,h))])
        if not self.base.covers(self.upper.buffer(1.57,join_style='mitre')):
            raise ValueError('Check balcony returns against the site')
        self.tiers=[(0,self.podium,self.base),(self.podium,self.tall,self.upper)]

    def pt(self,s,d):
        return self.axis.xy(s,-d)

    def ring(self,x,y,d,e):
        return [self.pt(s,q) for s,q in ((x,d),(y,d),(y,e),(x,e))]

    def apron(self):
        e=self.axis
        w,z,h=e.length,self.sill,self.transfer
        shell=Part(2,'Podio · antepechos y paños')
        blades=Part(3,'Mid Pantalla de ventilación')
        mesh=Part(4,'Near Cerco de azotea')
        for wall in edges(self.base):
            if wall.length<1.6:
                continue
            n=wall.length
            wall.bar(shell,'Alero',.018,n-.018,.209,-.046,h-.84,h+.08)
            wall.bar(shell,'Pintura',.016,n-.016,.203,-.038,self.head-.117,self.head+.42)
            for j in range(max(2,round(n/2.81))):
                x=n*(j+.5)/max(2,round(n/2.81))
                wall.bar(blades,'Lino',x-.109,x+.109,.119,-.016,self.head+.415,h-.828)
        # A pale comb of vertical slats shades the low deck. The dark
        # recessed lobby is visible between the two groups.
        for i,j in ((.4,10.06),(20.72,w-.4)):
            e.bar(shell,'Pintura',i,j,.19,-2.689,self.head-.37,self.head-.134)
            e.bar(shell,'Acento',i,j,.155,-2.684,z-.39,z+.059)
            for s in (i+.112,j-.112):
                e.bar(shell,'Pintura',s-.11,s+.11,.178,-.55,0,self.head-.361)
            count=max(2,round((j-i)/.386))
            for k in range(count):
                t=i+(j-i)*(k+.5)/count
                e.bar(blades,'Lino',t-.073,t+.073,.13,-.257,z+.032,self.head-.35)
        e.bar(shell,'Titanio',.41,14.66,-.31,-.55,h+.06,h+.272)
        for m in range(9):
            s=.53+m*1.737
            e.bar(blades,'Acero',s-.043,s+.043,-.31,-.46,h+.02,h+2.064)
        for j in range(10):
            y=h+.275+j*.195
            e.bar(mesh,'Titanio',.53,14.42,-.303,-.335,y,y+.022,False)
        for group in (shell,blades,mesh):
            group.finish()
        self.entrance_gallery(10.3,20.51,[])

    def front(self):
        p=self.p
        f,g=p['front'],p['wing']
        c,l,r=self.c,self.l,self.r
        a,b=self.a,self.b
        spine=Edge(self.pt(0,f),self.pt(42,f))
        side=Edge(self.pt(0,g),self.pt(42,g))
        frame=Part(2,'Núcleo central · retornos y pilares')
        bands=Part(4,'Forjados de las galerías')
        panes=Part(3,'Mid Ranuras verticales y huecos laterales')
        metal=Part(4,'Near Jambas de las galerías')
        lo,hi=self.transfer,self.top
        spine.bar(frame,'Pintura',l,r,.106,-.036,lo,hi)
        for i in (l,r):
            spine.bar(frame,'Alero',i-.072,i+.072,.122,f-g-.026,lo,hi)
        for i in (a,b):
            side.bar(frame,'Lino',i-.133,i+.133,1.97,-.035,lo,hi)
        for n in range(self.podium,self.tall):
            y,t=self.level(n),self.level(n+1)
            spine.panel(panes,'Humo',c-.36,c+.36,.129,y+.72,t-.82)
            spine.bar(metal,'Cornisa',c-.442,c+.442,.195,.074,y+.643,y+.738)
            for j,k in ((a+.12,l-.073),(r+.073,b-.12)):
                side.bar(bands,'Acento',j,k,2.04,-.027,y-.05,y+.203)
                side.bar(bands,'Lino',j,k,1.967,1.795,y+.2,y+1.05)
                side.bar(panes,'Alero',j+.01,k-.01,2.01,1.751,y+1.05,y+1.14)
                side.bar(panes,'Acento',j+.012,k-.015,.127,-.016,y+.18,y+1.302)
                side.bar(panes,'Lino',j+.031,k-.028,.108,-.021,t-.554,t-.047)
                v=j+(k-j)*.61
                side.bar(panes,'Acento',v-.28,v+.28,.103,-.04,y+1.28,t-.512)
                for x in (j+.104,k-.104):
                    side.bar(metal,'Aluminio',x-.033,x+.033,.139,.024,y+1.28,t-.474)
        for group in (frame,bands,panes,metal):
            group.finish()

    def returns(self):
        """Visible outer strips return around the corners onto the long faces."""
        a,b=self.a,self.b
        g,h=self.p['wing'],self.p['back']
        rims=Part(2,'Balcones · losas y esquinas')
        rails=Part(3,'Mid Cerramiento de balcones')
        frames=Part(4,'Near Carpinterías')
        for side in (Edge(self.pt(b,g),self.pt(b,h)),
                     Edge(self.pt(a,h),self.pt(a,g)),
                     Edge(self.pt(b,h),self.pt(a,h))):
            w=side.length
            rear=w>24
            # Keep the rear quieter than the observed side profiles.
            count=4 if rear else 3
            bay=(w-.46)/count
            depth=.51 if rear else 1.31
            for i in range(count+1):
                x=.23+i*bay
                side.bar(rims,'Pintura',x-.103,x+.103,.213,-.041,self.transfer,self.top)
            for n in range(self.podium,self.tall):
                y=self.level(n)
                for j in range(count):
                    i=.23+bay*j
                    k=i+bay
                    d=depth if not j%2 else depth*.755
                    side.bar(rims,'Pintura',i+.029,k-.029,d,-.051,y+.001,y+.233)
                    side.bar(rails,'Lino',i+.101,k-.101,d-.046,d-.175,y+.231,y+.887)
                    side.bar(rails,'Acero',i+.075,k-.075,d-.025,d-.131,y+1.047,y+1.108)
                    for t in (i+.136,k-.136):
                        side.bar(rails,'Titanio',t-.026,t+.026,d-.057,d-.094,y+.86,y+1.071)
                    for step in range(1,4):
                        t=i+step*bay*.25
                        side.bar(frames,'Aluminio',t-.036,t+.036,.091,-.02,y+.213,self.level(n+1))
        for group in (rims,rails,frames):
            group.finish()

    def crown(self):
        c=self.c
        f=self.p['front']
        top=self.top
        end=self.d['heightM']
        roof=Part(7,'Torreón escalonado de servicio')
        vents=Part(6,'Mid Ventilación y escalera')
        small=Part(6,'Near Peldaños y tapajuntas')
        # The tower opens out slightly at the pale horizontal roof lip.
        roof.prism('Pintura',self.ring(self.l,self.r,f-.106,24.12),top,top+2.94)
        roof.prism('Lino',self.ring(c-5.42,c+5.42,f-.029,22.8),top+2.94,end-.57)
        roof.prism('Marfil',self.ring(c-5.76,c+5.76,f-.441,23.06),end-.57,end)
        roof.prism('Acento',self.ring(self.a-.091,self.b+.091,15.29,38.34),
                   top-.081,top+.202)
        for j in range(2):
            x=c-4.67+j*5.24
            roof.prism('Titanio',self.ring(x,x+3.92,26.13,30.69),top+.19,top+1.786)
            roof.prism('Alero',self.ring(x-.079,x+4.,26.,30.77),top+1.786,top+1.989)
            for i in range(6):
                z=top+.465+i*.201
                self.axis.bar(vents,'Acero',x+.29,x+3.61,-26.098,-26.173,z,z+.083)
        self.axis.panel(vents,'Humo',c-.36,c+.36,-f+.129,top+.657,top+2.289)
        for x in (c+5.62,c+6.24):
            self.axis.bar(vents,'Aluminio',x-.046,x+.046,-f-.161,-f-.25,top+2.94,end-.17)
        for j in range(13):
            z=top+3.168+j*.314
            self.axis.bar(small,'Acero',c+5.62,c+6.24,-f-.112,-f-.189,z,z+.046)
        for group in (roof,vents,small):
            group.finish()

    def build(self):
        self.setup()
        self.envelope()
        self.apron()
        self.front()
        self.returns()
        self.crown()
        self.finish()


if __name__=='__main__':
    Bahia(__file__).build()
