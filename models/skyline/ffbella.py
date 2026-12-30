"""F&F Tower, Calle 50. Map data © OpenStreetMap contributors, ODbL 1.0.
The signed turn and the split between podium and upper storeys are visual
estimates. See ffbella.md and ffbella.sources.json for image observations.
"""
# SPDX-License-Identifier: CC0-1.0
from math import cos, sin, radians
from shapely import Polygon
from balboa_kit import PALETTE, Edge, Part, Tower, edges, components, wall


def square(degrees, span):
    a = radians(degrees)
    u, v = cos(a)*span/2, sin(a)*span/2
    return [(u*x-v*y, v*x+u*y) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]


def solid(part, color, shape, bottom, top, cap=None):
    ring, = components(shape)
    part.prism(color, list(ring.exterior.coords)[:-1], bottom, top, cap)


class Spiral(Tower):
    def arcade(self):
        # Keep all projections, including the leading edge of the glass
        # canopy, within the surveyed plan. The lobby sits behind the drive.
        mass = Part(1, 'Galería y basamento')
        frame = Part(5, 'Pilastras y marquesina')
        doors = Part(5, 'Mid Vestíbulo retranqueado')
        rails = Part(5, 'Near Herrajes de acceso')
        self.base = self.tiers[0][2]
        h = self.level(1)
        solid(mass,'Base',self.base,0,2.08)
        solid(mass,'Sombra',self.base.buffer(-4.6,join_style='mitre'),2.04,h+.04)
        solid(mass,'Cornisa',self.base,h-.54,h+.03,'Base')
        for e in edges(self.base):
            w=e.length
            for i in range(6):
                s=.94+(w-1.88)*i/5
                e.bar(frame,'Pintura',s-.59,s+.59,-.055,-1.54,2.02,h-.49)
            for i in range(1,18):
                s=4.7+(w-9.4)*i/18
                e.bar(rails,'Titanio',s-.05,s+.05,-4.49,-4.63,2.07,h-.51)
        e=self.entrance
        m=e.length/2
        # Suspended translucent canopy, bright projecting rim and beams.
        e.bar(frame,'Reflejo',m-5.55,m+5.55,.33,-4.64,4.98,5.27)
        e.bar(frame,'Marfil',m-5.64,m+5.64,.43,-.01,4.78,5.34)
        e.bar(frame,'Titanio',m-5.55,m+5.55,.448,.32,4.8,4.92)
        # A blank, raised fascia occupies the sign's location.
        e.bar(frame,'Humo',m-3.82,m+3.82,.415,-.39,5.3,6.11)
        e.bar(doors,'Aluminio',m-3.88,m+3.88,.441,-.34,6.07,6.18)
        for i in range(-5,6):
            s=m+i*1.06
            e.bar(doors,'Titanio',s-.067,s+.067,-.02,-4.6,4.78,5)
        for i in (-1,1):
            s=m+i*4.37
            e.bar(doors,'Aluminio',s-.18,s+.18,-.18,-.54,2.06,4.97)
        for a,b in ((-4,-1.7),(-1.64,-.06),(.06,1.64),(1.7,4)):
            e.bar(doors,'Humo',m+a,m+b,-4.37,-4.61,2.14,4.66)
            e.bar(doors,'Aluminio',m+a,m+a+.083,-4.315,-4.42,2.12,4.67)
        for i in (-1,1):
            s=m+i*.25
            e.bar(rails,'Marfil',s-.036,s+.036,-4.25,-4.39,2.95,3.82)
        for part in (mass,frame,doors,rails):
            part.finish()

    def lower(self):
        block=Part(1,'Cuerpo bajo de vidrio')
        shelf=Part(2,'Aletas sobre los vanos laterales')
        trim=Part(3,'Mid Paños y vigas del basamento')
        lines=Part(3,'Near Montantes del zócalo')
        depth=self.p['bladeDepthM']
        low,high=self.level(1),self.level(self.podium)
        inset=self.base.buffer(-depth,join_style='mitre')
        solid(block,'Vidrio',inset,low,high,'Cubierta')
        solid(block,'Lino',self.base,high-.48,high+.02,'Base')
        for e in edges(self.base):
            w=e.length
            x,y=e.xy(w/2)
            # Southwest flank is mostly opaque. Keep its top glazing clear.
            if x < -13:
                e.bar(block,'Pintura',.4,w-.4,.04,-depth-.04,low-.1,high-8.2)
                e.bar(trim,'Lino',.24,w-.24,.13,-depth,high-8.35,high-8.02)
            for a,b in ((.14,1.04),(w-1.04,w-.14)):
                e.bar(shelf,'Lino',a,b,.08,-depth-.18,low-.12,high+.22)
            a,b=w*.265,w*.665
            for i in range(1,self.podium):
                z=self.level(i)
                if x < -13 and z<high-8.3:
                    continue
                e.bar(shelf,'Aluminio',a+.16,b-.16,-depth+.14,-depth-.02,z+.64,z+1.64)
                # A vertical strip of flush glass interrupts the bright band.
                e.bar(trim,'Agua',w*.453,w*.491,-depth+.31,-depth-.06,z+.025,z+4.085)
                for l,r in ((.09,a),(b,w-.09)):
                    e.bar(shelf,'Marfil',l,r,.24,-depth-.14,z+.06,z+.41)
                    e.panel(trim,'Humo',l+1,r-.03,-depth+.05,z+.51,z+1.12)
                for j in range(1,19):
                    s=1.23+(w-2.46)*j/19
                    e.panel(lines,'Titanio',s-.037,s+.037,-depth+.08,z+.53,z+4.09)
        e=self.entrance
        m=e.length/2
        e.bar(shelf,'Acento',m-5.86,m+5.86,-.23,-depth-.18,low-.37,low+7.92)
        for i in range(-3,4):
            l=m+i*1.61
            e.panel(lines,'Cornisa',l-.02,l+.02,-.194,low-.32,low+7.9)
        for i in range(6):
            z=low+.72+i*1.25
            e.panel(lines,'Cornisa',m-5.81,m+5.81,-.185,z,z+.04)
        for part in (block,shelf,trim,lines):
            part.finish()

    def upper(self):
        # The visible triangular undersides come from discrete overhanging
        # plates. A ruled surface between the plans would lose these wedges.
        body=Part(1,'Cuarenta plantas giradas')
        trim=Part(2,'Mid Cantos de los forjados')
        fins=Part(3,'Near Juntas de acristalamiento')
        p=self.p
        pitch=p['shaftPitchM']
        base=self.level(self.podium)
        for i in range(self.tall-self.podium):
            angle=p['startDegrees']+p['turnDegrees']*i
            width=p['shaftSideM']-max(0,i-p['taperStart'])*3.22
            ring=square(angle,width)
            assert self.lot.covers(Polygon(ring))
            z=base+i*pitch
            for j,q in enumerate(ring):
                e=Edge(ring[j-1],q)
                # Distinct glass values retain the corners at flat lighting.
                color='Vidrio' if j%2 else 'Océano'
                wall(body,color,e.a,e.b,z,z+pitch)
                e.bar(trim,'Canto',0,width,.082,-.012,z+.023,z+.23)
                # Fine corner return reveals successive tips in grazing light.
                e.bar(trim,'Reflejo',width-.185,width+.021,.113,-.025,z+.29,z+pitch-.05)
                e.panel(trim,'Antepecho',.02,width-.02,.052,z+.3,z+.92)
                for k in range(1,round(width/1.72)):
                    s=k*width/round(width/1.72)
                    e.panel(fins,'Costura',s-.029,s+.029,.039,z+.93,z+pitch-.04)
            body.face('Sombra',*((*q,z) for q in reversed(ring)))
            body.face('Titanio',*((*q,z+pitch) for q in ring))
        for part in (body,trim,fins):
            part.finish()
        tip=Part(7,'Coronación y aguja')
        roof=base+(self.tall-self.podium)*pitch
        foot=p['spireFootM']
        tip.prism('Humo',square(angle,10.5),roof-.05,foot,'Aluminio')
        rim=square(angle,p['spireWidthM'])
        for i,a in enumerate(rim):
            tip.face('Marfil' if i%2 else 'Aluminio',(*rim[i-1],foot),(*a,foot),(0,0,self.d['heightM']))
        tip.finish()

    def build(self):
        PALETTE.update({'Océano':('Glass','548f96'),'Canto':('Metal','456673'),
                        'Antepecho':('Glass','4d7884'),'Costura':('Metal','638793')})
        self.p=self.d['facadeProfile']
        self.setup()
        self.arcade()
        self.lower()
        self.upper()
        self.finish()


if __name__=='__main__':
    Spiral(__file__).build()
