"""Plaza Paitilla • two apartment stacks on a common commercial frontage.

Original architectural interpretation, no copied storefront graphics.
Map data © OpenStreetMap contributors, ODbL 1.0. See plazapaitilla.md.
"""
# SPDX-License-Identifier: CC0-1.0
from math import dist
from balboa_kit import PALETTE, Part, Edge, cap, edges
from balboa_planters import planter
from plaza_kit import PlazaSite


class Plaza(PlazaSite):
    def retail(self):
        q = self.profile
        lot = self.lot.union(self.footprint(self.plan['adjacent']['w919360748'])).simplify(.015)
        assert lot.is_valid and lot.geom_type == 'Polygon'
        slab,lintel,roof = q['frontSlabM'],q['shopHeadM'],q['shopTopM']
        frontage = lot.buffer(-.23,join_style='mitre')
        core = lot.buffer(-4.74,join_style='mitre')
        mass = Part(1,'Galería comercial y zócalo elevado')
        beam = Part(2,'Vigas y franja corrida de ventanas')
        piers = Part(4,'Soportales y entrada')
        panels = Part(3,'Mid Locales y mamparas')
        ribs = Part(3,'Near Montantes y ventanas')
        trim = Part(2,'Mid Albardillas y viseras')
        self.mass(mass,lot.buffer(-2.31,join_style='mitre'),'Carbón',0,slab,'Rampa')
        self.mass(mass,core,'Humo',slab-.01,lintel+.05)
        self.mass(mass,lot.buffer(-.81,join_style='mitre'),'Vidrio',lintel-.02,roof-.06)
        for lo,hi,mat in ((lintel,lintel+.71,'Pintura'),(lintel+2.98,roof-1.96,'Pintura'),
                          (roof-1.68,roof,'Pintura')):
            self.mass(beam,frontage,mat,lo,hi)
        self.mass(beam,lot.buffer(-.35,join_style='mitre'),'Sombra',roof-1.98,roof-1.65)
        for e in edges(frontage):
            if e.length<4:
                continue
            n = max(1,round(e.length/6.8))
            for i in range(n+1):
                x = 1.63+(e.length-3.26)*i/n
                d = -2.17 if e.v<-.96 and e.length>36 and x<22 else -.38
                e.bar(piers,'Lino',x-.4,x+.4,d,d-1.82,0,lintel+.17)
                e.bar(piers,'Base',x-.45,x+.45,d+.07,d-1.91,0,slab+.14)
            self.mullions(e,ribs,lintel+.68,lintel+3.04,-.56,1.05)
            e.bar(trim,'Cornisa',.02,e.length-.03,.088,-.23,roof-.12,roof+.098)
            e.bar(trim,'Titanio',.09,e.length-.09,-.19,-.64,lintel+2.78,lintel+2.91)
            for i in range(1,n):
                t = i*e.length/n
                e.bar(beam,'Pintura',t-.16,t+.16,-.014,-.64,lintel+.69,lintel+3.02)
        for e in edges(core):
            if e.length<6:
                continue
            self.mullions(e,panels,slab,lintel,.007,1.46)
            e.bar(panels,'Aluminio',.06,e.length-.06,.061,-.03,slab+3.02,slab+3.13)
            for j in range(round(e.length/6)):
                x = (j+.5)*e.length/round(e.length/6)
                e.bar(panels,('Teja','Pino','Marfil','Acero')[j%4],x-2.57,x+2.57,.194,-.16,slab+3.23,slab+3.89)
                e.bar(ribs,'Aluminio',x-.043,x+.043,.122,.01,slab+.08,slab+3.01)
                e.bar(ribs,'Marfil',x+.19,x+.251,.17,.016,slab+.96,slab+1.52)
        north,west = sorted(self.west(frontage,18),key=lambda e:e.length)
        for e,begin,end in ((north,1.11,22.7),(west,21.49,45.71)):
            e.bar(piers,'Carbón',begin,end,-.064,-2.33,0,slab-.17)
            e.bar(piers,'Rampa',begin,end,-.028,-2.34,slab-.18,slab)
            for y in (.18,.56,1.03):
                e.bar(ribs,'Aluminio',begin,end,-.16,-.24,slab+y,slab+y+.069)
            for j in range(13):
                x = begin+.05+(end-begin-.1)*j/12
                e.bar(panels,'Aluminio',x-.04,x+.04,-.14,-.26,slab,slab+1.12)
        e = west
        e.bar(piers,'Titanio',16.71,28.89,.125,-4.8,lintel-.43,lintel-.12)
        e.bar(trim,'Marfil',16.67,28.92,.148,-4.8,lintel-.15,lintel+.04)
        for j in range(37):
            x = 16.87+j*.33
            e.bar(ribs,'Aluminio',x,x+.088,.172,-.08,lintel-.44,lintel+.09)
        for part in (mass,beam,piers,panels,ribs,trim):
            part.finish()
        self.ramp(e,slab)
        self.name(e,roof)

    def ramp(self,e,z):
        base = Part(5,'Rampa y canteros')
        rails = Part(5,'Mid Barandales de la galería')
        garden = Part(5,'Near Plantas')
        a,b,low = 1.14,17.78,.48
        self.walk(e,base,a,b,-1.92,-.17,low,z,0,'Carbón')
        e.bar(base,'Carbón',a,b,-1.93,-2.38,0,z)
        e.bar(base,'Carbón',b,21.58,-.17,-2.53,0,z)
        for h in (.18,.6,1.04):
            for depth in (-.18,-1.85):
                a1,a2 = e.xy(a,depth),e.xy(b,depth)
                b1,b2 = e.xy(a,depth+.076),e.xy(b,depth+.076)
                rails.face('Aluminio',(*b1,low+h),(*b2,z+h),(*b2,z+h+.073),(*b1,low+h+.073))
                rails.face('Aluminio',(*b1,low+h+.073),(*b2,z+h+.073),(*a2,z+h+.073),(*a1,low+h+.073))
        for i in range(13):
            x = a+(b-a)*i/12
            y = low+(z-low)*i/12
            for d in (-.18,-1.85):
                e.bar(rails,'Titanio',x-.044,x+.044,d+.085,d-.02,y-.08,y+1.16)
        for x in (25.6,29.8,36.94,41.71):
            e.bar(base,'Carbón',x-1.24,x+1.24,-.26,-1.88,z-.03,z+.54)
            planter(garden,e,x,-1.06,z+.49,2.22,.68,x*.81)
        for part in (base,rails,garden):
            part.finish()

    def name(self,e,top):
        # Original stroke lettering. The geometric name belongs on the
        # high fascia, above the row of narrow windows.
        letters = Part(5,'Mid Nombre de la plaza')
        paths = {'P':['00063645443303'],'L':['060040'],'A':['002640','1333'],
                 'Z':['06460040'],'I':['0646','2620','0040'],'T':['0646','2620']}
        for i,c in enumerate('PLAZA PAITILLA'):
            for path in paths.get(c,[]):
                pts = [(9.52+2.14*i+.359*int(x),top-3.88+.289*int(z))
                       for x,z in zip(path[::2],path[1::2])]
                for (x,z),(a,b) in zip(pts,pts[1:]):
                    length = dist((x,z),(a,b))
                    u,v = (a-x)/length,(b-z)/length
                    quad = [(x-.046*u+.106*v,z-.046*v-.106*u),(a+.046*u+.106*v,b+.046*v-.106*u),
                            (a+.046*u-.106*v,b+.046*v+.106*u),(x-.046*u-.106*v,z-.046*v+.106*u)]
                    fr,bk = [[(*e.xy(k,d),h) for k,h in quad] for d in (.197,-.017)]
                    letters.face('Carbón',*fr)
                    for j in range(4):
                        letters.face('Titanio',bk[j-1],bk[j],fr[j],fr[j-1])
        letters.finish()

    def apartment(self,r,index):
        a,b,c,d = [r[k] for k in ('minX','maxX','minY','maxY')]
        dy = self.profile['apartmentPitchM']
        n = r['tiers']
        z0 = self.profile['shopTopM']
        top = z0+n*dy
        west = index==0
        name = ' · oeste' if west else ' · este'
        mass = Part(1,'Núcleo y testeros'+name)
        walls = Part(2,'Antepechos y aleros'+name)
        openbay = Part(4,'Balcones profundos'+name)
        bounds = Part(3,'Mid Retornos y puertas'+name)
        iron = Part(4,'Near Barandales'+name)
        caps = Part(7,'Caseta de ascensores'+name)
        vents = Part(6,'Mid Ventilación de azotea'+name)
        # Two separated solid ends project beyond the south wall on the
        # near stack. Keep their slotted inner returns and the gap between.
        mass.box('Vidrio',a,b,c+1.23 if west else c,d,z0-.13,top)
        m = (a+b)/2
        y0 = c-4.31 if west else c-2.2
        for x1,x2 in ((a-.62,m-4.35),(m+3.24,b+.49)) if west else ((a+.13,a+6.38),):
            mass.box('Pintura',x1,x2,y0,c+1.63,z0-.56,top+.72)
            mass.box('Marfil',x1+.19,x2-.19,y0-.175,y0+.07,z0-.13,top-.15)
            caps.box('Cornisa',x1-.13,x2+.14,y0-.18,c+1.73,top+.67,top+.94)
            for i in range(n):
                z = z0+i*dy+.18
                walls.box('Base',x1-.053,x2+.053,y0+.46,c+1.13,z,z+.138)
        if west:
            mass.box('Cornisa',m-1.54,m+1.36,c+.47,c+1.48,z0-.21,top+.66)
            for x in (m-4.22,m+2.88):
                mass.box('Titanio',x,x+.27,c-1.59,c+1.59,z0-.07,top+.41)
            mass.box('Lino',b-.45,b+.56,c+3.82,d-.21,z0-.03,top+.43)
        else:
            mass.box('Lino',a-.57,a+.48,c+2.08,c+12.86,z0-.05,top+.44)
        mass.box('Pintura',a+6.47,b-5.34,d-.64,d+.41,z0-.1,top+.45)
        # Local coordinates run south on the west wall. Enclosed projecting
        # bays and the open half of the facade have different depths.
        w = Edge((a,d),(a,c))
        south = Edge((a,c),(b,c))
        north = Edge((b,d),(a,d))
        width = 12.71 if west else 10.28
        for i in range(n):
            z = z0+i*dy
            front = (4.2,4.2,3.49,3.49,3.49)[(i+index)%5] if west else 2.39
            cover = ('Humo','Vidrio','Vidrio','Reflejo','Sombra','Humo')[i%6]
            w.bar(openbay,cover,-1.63,width,front-.56,-.09,z+.11,z+dy-.13)
            w.bar(walls,'Pintura',-1.99,width+.11,front,-.09,z-.028,z+1.04)
            w.bar(walls,'Marfil',-2.01,width+.17,front+.047,-.11,z+dy-.49,z+dy-.019)
            w.bar(bounds,'Titanio',-1.59,width-.12,front-.49,front-.72,z+1.09,z+1.21)
            for j in range(6):
                t = -1.47+j*(width+1.3)/5
                w.bar(bounds,'Aluminio',t-.055,t+.055,front-.43,front-.68,z+1.04,z+dy-.45)
            end = w.length-1.04 if west else w.length-12.6
            depth = 2.77 if west else 2.61
            w.bar(openbay,'Lino',width-.32,end,depth,-.07,z+.01,z+.38)
            w.bar(openbay,'Pintura',width-.27,end,depth+.061,depth-.32,z+.36,z+.68)
            for j in range(3):
                x = width+(end-width)*j/2
                w.bar(walls,'Lino',x-.24,x+.24,depth-.13,-.07,z+.19,z+dy+.12)
            for j in range(6):
                t = width+.47+j*(end-width-.94)/5
                w.bar(bounds,'Aluminio',t-.074,t+.074,.15,-.12,z+.26,z+dy+.09)
            for h in (.83,1.19,1.41):
                w.bar(iron,'Aluminio',width,end,depth+.025,depth-.076,z+h,z+h+.059)
            for j in range(11):
                t = width+.12+j*(end-width-.24)/10
                w.bar(iron,'Aluminio',t-.034,t+.034,depth+.032,depth-.063,z+.59,z+1.46)
            # Balcony cutbacks can also be read from the side street.
            lip = -.04 if west else 1.59
            south.bar(walls,'Pintura',.05,b-a-.05,lip,-1.37,z+.01,z+.37)
            south.bar(bounds,'Lino',.48,b-a-.48,lip-.04,lip-.26,z+.34,z+1.09)
            if not west:
                south.bar(openbay,'Lino',6.39,b-a+1.31,3.33,-.03,z-.04,z+.35)
                south.bar(openbay,'Marfil',6.36,b-a+1.33,3.44,3.09,z+.29,z+.84)
                for j in (6.79,12.14,b-a-.24):
                    south.bar(walls,'Pintura',j,j+.39,2.93,-.02,z+.26,z+dy+.02)
                for h in (.96,1.32):
                    south.bar(iron,'Titanio',6.4,b-a+1.19,3.31,3.21,z+h,z+h+.087)
            for x in (0,b-a-6.29):
                north.bar(walls,'Lino',x-.14,x+6.5,2.2,-.12,z,z+.64)
                north.bar(bounds,'Reflejo',x+.03,x+6.28,2.11,1.96,z+.61,z+1.27)
            bounds.box('Lino',b-.21,b+.88,c+1.86,d,z,z+.57)
            # Staggered enclosed vents along the service return.
            north.bar(bounds,'Humo',5.91,b-a-7.56,.5,.34,z+1.14,z+2.19)
        caps.box('Marfil',a-3.59,b+.94,c-1.37,d+2.47,top-.16,top+.38)
        caps.box('Cubierta',a-3.31,b+.67,c-1.07,d+2.19,top+.35,top+.51)
        end = r['capM']
        caps.box('Pintura',m-6.66,m+4.16,c+6.84,d-6.26,top+.49,end-.22)
        caps.box('Lino',m-6.86,m+4.38,c+6.63,d-6.09,end-.23,end)
        caps.box('Base',a-2.76,a+1.85,d-8.82,d+.16,top+.48,end-.69)
        for k in range(6):
            z = top+.73+k*(end-top-1.15)/6
            vents.box('Titanio',m-6.85,m-6.59,c+7.68,d-7.17,z,z+.16)
        for part in (mass,walls,openbay,bounds,iron,caps,vents):
            part.finish()

    def build(self):
        PALETTE.update({'Carbón':('Concrete','343838'),'Teja':('Paint','9d4835'),
                        'Pino':('Paint','586e65')})
        self.setup()
        self.retail()
        for i,r in enumerate(self.profile['stacks']):
            self.apartment(r,i)
        self.finish()


if __name__ == '__main__':
    Plaza(__file__).build()
