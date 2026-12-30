"""Blue glass building beside Plaza Paitilla. The name is positional only.

Map data © OpenStreetMap contributors, ODbL 1.0. See paitillanorte.md.
"""
# SPDX-License-Identifier: CC0-1.0
from balboa_kit import PALETTE, Part, edges
from plaza_kit import PlazaSite


class North(PlazaSite):
    def garage(self):
        deck = self.profile['deckM']
        sill = 6.07
        lower = Part(1,'Cocheras y vestíbulo')
        posts = Part(4,'Pórtico abierto')
        bands = Part(2,'Cuatro hileras de respiraderos')
        blind = Part(3,'Mid Rejillas de ventilación')
        metal = Part(4,'Near Cancelas y marcos')
        wall = self.lot.buffer(-.24,join_style='mitre')
        glass = self.lot.buffer(-7.42,join_style='mitre')
        self.mass(lower,glass,'Sombra',0,sill)
        self.mass(lower,self.lot.buffer(-.82,join_style='mitre'),'Acero',sill-.02,deck)
        self.mass(lower,wall,'Pintura',sill-.42,sill+.41)
        self.mass(lower,wall,'Lino',deck-.31,deck+.29)
        for e in edges(glass):
            if e.length>5:
                self.mullions(e,metal,1.37,sill-.32,0,1.78)
                e.bar(blind,'Titanio',.08,e.length-.08,.17,-.06,4.69,4.82)
        count = self.profile['vents']
        pitch = (deck-sill-.24)/count
        for e in edges(wall):
            if e.length<2:
                continue
            w = e.length
            bays = max(1,round(w/9.93))
            west = e.v<-.98 and w>28
            lead = .42 if not west else 1.03
            cutoff = w-.71 if not west else w-3.9
            dx = (cutoff-lead)/bays
            for j in range(count):
                h = sill+pitch*j
                lo = h+1.61
                hi = h+2.49
                e.bar(bands,'Pintura',0,w,.013,-.64,h-.03,lo)
                e.bar(bands,'Pintura',0,w,.014,-.65,hi,h+pitch+.01)
                e.bar(bands,'Pintura',.001,lead,.016,-.62,lo-.005,hi+.005)
                e.bar(bands,'Pintura',cutoff,w-.002,.016,-.62,lo-.005,hi+.005)
                for i in range(bays):
                    a,b = lead+i*dx,lead+(i+1)*dx
                    if i:
                        e.bar(bands,'Pintura',a-.42,a+.42,.011,-.62,lo-.004,hi+.004)
                    for k in range(6):
                        z = lo+.036+k*.144
                        e.bar(blind,'Aluminio',a+.17,b-.17,-.073,-.3,z,z+.082)
            if not west:
                for j in range(bays+1):
                    x = .71+(w-1.49)*j/bays
                    e.bar(posts,'Lino',x-.52,x+.52,-.78,-2.04,0,sill-.26)
        e = self.west(wall,25)[0]
        for x in (1.79,9.47,17.03,24.81):
            e.bar(posts,'Pintura',x-.63,x+.63,-.97,-2.78,0,sill-.31)
            e.bar(posts,'Base',x-.68,x+.68,-.93,-2.87,0,1.71)
        e.bar(posts,'Pintura',25.66,39.28,-1.05,-7.69,4.06,sill-.13)
        for a,b in ((25.65,26.8),(37.63,39.21)):
            e.bar(posts,'Lino',a,b,-.99,-7.57,0,4.1)
        e.bar(lower,'Acero',26.81,37.83,-3.04,-7.54,0,4.14)
        for j in range(55):
            a = 26.84+.199*j
            e.bar(metal,'Aluminio',a,a+.065,-2.91,-3.13,.38,4.16)
        for y in (1.27,3.29):
            e.bar(metal,'Titanio',26.79,37.66,-2.88,-3.19,y,y+.081)
        self.walk(e,lower,1.11,25.96,-7.53,-.36,.94,2.21,0,'Base')
        self.walk(e,posts,1.08,26.01,-.44,-.13,1.17,2.69,0,'Muro')
        self.walk(e,posts,26.05,37.65,-3.72,-.23,1.03,.41,0,'Titanio')
        for t in (26.36,37.11):
            e.bar(blind,'Borde',t,t+.11,-.41,-3.04,.74,.88)
        for part in (lower,posts,bands,blind,metal):
            part.finish()

    def office(self):
        glass = Part(1,'Paños de cristal azul')
        main = Part(2,'Parteluz principal y remates')
        spandrel = Part(3,'Mid Encuentros entre pisos')
        detail = Part(3,'Near Costuras de vidrio')
        roof = Part(7,'Coronación escalonada')
        trim = Part(6,'Mid Caja técnica y barandas')
        bottom,top = self.profile['deckM'],self.profile['shoulderM']
        end = self.d['heightM']
        shape = self.lot.buffer(-2.39,join_style='mitre').simplify(.04)
        self.mass(glass,shape,'Vidrio',bottom-.18,top)
        pitch = (top-bottom)/self.profile['windowLevels']
        for e in edges(shape):
            w = e.length
            if w<2:
                continue
            west = e.v<-.97 and w>24
            paired = e.u>.96 and w>17
            for j in range(self.profile['windowLevels']):
                y = bottom+j*pitch
                e.bar(spandrel,'Azul gris',.02,w-.02,.084,-.09,y+.19,y+.83)
                e.bar(spandrel,'Junta',.01,w-.01,.091,-.08,y+.73,y+.82)
                if w>12:
                    x = ((j*5+1)%7)*.117*w+1.16
                    e.bar(spandrel,'Cobalto',x,x+.141*w,.043,-.05,y+.87,y+pitch-.03)
            for i in range(1,round(w/1.55)):
                t = i*w/round(w/1.55)
                e.bar(detail,'Junta',t-.027,t+.027,.109,.01,bottom+.16,top+.17)
            if west:
                piers = [(.1,1.99),(w*.5-.66,w*.5+.68),(w-2.76,w-.09)]
            elif paired:
                piers = [(0,2.13),(w*.31,w*.31+2.52),(w*.65,w*.65+2.42),(w-1.94,w)]
            else:
                piers = [(.04,min(1.68,w*.3)),(w-min(1.52,w*.27),w-.04)]
            for a,b in piers:
                e.bar(main,'Pintura',a,b,.57,-.52,bottom+.04,top+1.11)
                e.bar(spandrel,'Cornisa',a+.13,a+.22,.601,.54,bottom+.27,top+.92)
            e.bar(main,'Pintura',-.05,w+.05,.59,-.79,top-.15,top+1.29)
            e.bar(trim,'Titanio',.03,w-.07,.62,.52,top+1.2,top+1.35)
            e.bar(main,'Lino',-.04,w+.04,.57,-.84,bottom+.18,bottom+.5)
            e.bar(trim,'Aluminio',.01,w-.01,1.67,1.57,bottom+1.29,bottom+1.37)
            for j in range(max(2,round(w/1.97))):
                x = .33+1.97*j
                e.bar(trim,'Titanio',x,x+.061,1.68,1.56,bottom+.26,bottom+1.36)
        self.mass(roof,shape.buffer(-.21,join_style='mitre'),'Cornisa',top-.05,top+1.08)
        roof.box('Pintura',-11.65,7.84,-11.83,3.22,top+.99,end-.21)
        roof.box('Marfil',-11.79,7.98,-11.97,3.35,end-.22,end)
        roof.box('Base',-9.12,-1.65,5.36,14.72,top+1.04,end-.55)
        for j in range(6):
            z = top+1.32+.217*j
            trim.box('Titanio',-11.74,-11.58,-11.31,2.66,z,z+.119)
        for part in (glass,main,spandrel,detail,roof,trim):
            part.finish()

    def build(self):
        PALETTE.update({'Muro':('Concrete','697584'),'Junta':('Metal','253548'),'Azul gris':('Glass','3a5065'),
                        'Cobalto':('Glass','385377')})
        self.setup()
        self.garage()
        self.office()
        self.finish()


if __name__ == '__main__':
    North(__file__).build()
