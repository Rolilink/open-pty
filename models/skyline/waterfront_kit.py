"""Avenida Balboa frontage variations and estimated upper profiles."""
# SPDX-License-Identifier: CC0-1.0
from math import cos, pi, sin
from shapely import Polygon

from balboa_kit import Tower, Part, components, edges, wall


class Waterfront(Tower):
    def __init__(self, filename):
        super().__init__(filename)
        # Where OSM has no sections, model a reversible setback within its
        # outline. These values are estimates in the building's plan.
        if 'upperInsetM' in self.d:
            assert len(self.tiers)==1
            shape = self.tiers[0][2]
            upper = shape.buffer(-self.d['upperInsetM'], join_style='mitre')
            if 'upperClipXZ' in self.d:
                mask = Polygon([(x-self.x,self.z-z) for x,z in self.d['upperClipXZ']])
                upper = upper.intersection(mask)
            upper = upper.simplify(.02)
            assert shape.covers(upper) and upper.is_valid and upper.area>60
            self.tiers = [(0,self.podium,shape),(self.podium,self.tall,upper)]

    def arcade(self):
        """Deep blue-green arch windows echo the street-facing hotel arcade."""
        frames = Part(3,'Mid Arcadas y paños de vidrio')
        small = Part(3,'Near Dovelas y travesaños')
        for e in edges(self.tiers[0][2]):
            if e.length<5.5 or e.u<.35:
                continue
            count = max(1,round(e.length/5.4))
            period = (e.length-.72)/count
            low = self.level(1)+.24
            high = self.level(4)-.23
            for i in range(count):
                t = .36+period*(i+.5)
                r = period*.405
                spring = high-r
                def p(theta,radius,depth):
                    return (*e.xy(t+radius*cos(theta),depth),spring+radius*sin(theta))
                e.panel(frames,'Vidrio',t-r,t+r,.225,low,spring)
                for j in range(12):
                    u,v = j*pi/12,(j+1)*pi/12
                    frames.face('Vidrio',(*e.xy(t,.225),spring),p(u,r,.225),p(v,r,.225))
                    frames.face('Marfil',p(u,r,.31),p(u,r+.19,.31),p(v,r+.19,.31),p(v,r,.31))
                    small.face('Alero',p(u,r,.225),p(u,r,.31),p(v,r,.31),p(v,r,.225))
                for a in (t-r-.19,t+r):
                    e.bar(frames,'Marfil',a,a+.19,.32,.17,low,spring)
                for v in (-.57,0,.57):
                    x=t+r*v
                    e.panel(small,'Aluminio',x-.035,x+.035,.26,low,spring+r*(1-v*v)**.5)
                for h in (low+1.73,spring):
                    e.panel(small,'Marfil',t-r,t+r,.28,h,h+.11)
                e.bar(small,'Marfil',t-r-.2,t+r+.2,.46,.15,low-.12,low+.06)
        frames.finish()
        small.finish()

    def public_office(self):
        bands = Part(3,'Mid Alero azul y brise-soleil')
        fins = Part(3,'Near Pórticos blancos')
        for e in edges(self.tiers[0][2]):
            if e.length>2.4 and e.u>.33:
                e.bar(bands,'Acento',.06,e.length-.06,.46,.06,self.level(1)-.82,self.level(1)+.42)
        for e in edges(self.tiers[-1][2]):
            if e.length<4:
                continue
            n = max(2,round((e.length-1)/1.44))
            for i in range(n+1):
                x = .5+(e.length-1)*i/n
                e.bar(fins,'Marfil',x-.061,x+.061,.47,.25,self.level(self.podium)+.22,self.level(self.tall)-.25)
            for i in range(self.podium+1,self.tall+1):
                z = self.level(i)
                e.bar(bands,'Cornisa',.15,e.length-.15,.485,.135,z-.31,z-.17,False)
        bands.finish()
        fins.finish()

    def glass_spine(self):
        ribs = Part(3,'Mid Nervios de cristal y metal')
        pace = Part(3,'Near Montantes del muro cortina')
        for e in edges(self.tiers[-1][2]):
            if e.length<12:
                continue
            lo,hi = self.level(self.podium),self.level(self.tall)
            w = e.length
            for side in (.045,.25,.75,.955):
                x = side*w
                e.bar(ribs,'Aluminio',x-.13,x+.13,.326,.04,lo,hi-.26)
            for j in range(-3,4):
                x = w/2+j*.69
                e.bar(pace,'Acento' if self.id=='bicsa68' else 'Titanio',
                      x-.15,x+.15,.395,.11,lo+.27,hi-.32)
            e.panel(ribs,'Sombra',w*.5-2.6,w*.5+2.6,.28,lo+.22,hi-.24)
            if self.id=='bicsa68':
                e.bar(ribs,'Acento',w*.5-.47,w*.5+.47,.47,.41,lo+.12,hi-.17)
        ribs.finish()
        pace.finish()

    def balconies(self):
        fins = Part(4,'Mid Escaleras y machones')
        rail = Part(4,'Near Aletas y divisiones')
        for e in edges(self.tiers[-1][2]):
            if e.length<7:
                continue
            start = self.level(self.tiers[-1][0])
            end = self.level(self.tall)
            if self.id=='waters':
                for x in (.17,.43,.57,.83):
                    t = e.length*x
                    e.bar(fins,'Pintura',t-.26,t+.26,.495,.11,start+.17,end-.28)
                for z in (self.level(i)-.18 for i in range(10,self.tall,6)):
                    e.bar(rail,'Marfil',.12,e.length-.12,.509,.23,z,z+.36,False)
            elif self.id.startswith('delfines'):
                t = e.length*(.69 if self.id.endswith('mar') else .31)
                e.bar(fins,'Acento',t-.95,t+.95,.483,.31,start+.15,end-.25)
                for i in range(self.podium,self.tall):
                    z = self.level(i)
                    e.panel(rail,'Vidrio',t-.63,t+.63,.502,z+.62,z+2.3)
            else:
                n=max(1,int(e.length/5.7))
                for i in range(1,n+1):
                    t=e.length*i/(n+1)
                    e.bar(fins,'Pintura',t-.16,t+.16,.47,.04,start+.14,end-.29)
                    for k in range(self.podium,self.tall,4):
                        z=self.level(k)
                        e.panel(rail,'Acento',t-.125,t+.125,.487,z+.27,z+2.61)
        for obj in (fins,rail):
            if obj.faces:
                obj.finish()
