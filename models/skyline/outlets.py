"""Megapolis Outlets. Fresh mall-only plan (see outlets.md).
OSM data © OpenStreetMap contributors, ODbL 1.0. Original details CC0.
"""
import json
from pathlib import Path

from shapely import Polygon, difference
from balboa_kit import Part, Tower, cap, check, edges, wall


class Retail(Tower):
    def __init__(self):
        # These parts are horizontally adjacent. The smaller part has an
        # open underside, so a stack of full floorplates would be incorrect.
        check()
        self.code = Path(__file__).resolve()
        self.plan = json.loads(self.code.with_suffix('.plan.json').read_text())
        self.d = self.plan['design']
        self.id, self.tall = self.plan['id'], self.d['levels']
        self.x, self.z = self.plan['base']
        self.rise = self.d['raised']

        def footprint(key):
            coords = self.plan['features'][key]['p']
            return Polygon([(x-self.x,self.z-z) for x,z in coords])
        parent = footprint(self.plan['baseFeature'])
        part = footprint(self.rise['ref'])
        main = difference(parent,part,grid_size=.001)
        self.mall = main.buffer(-.81,join_style='mitre').simplify(.09)
        self.gallery = part.buffer(-.19,join_style='mitre').simplify(.08)
        assert parent.covers(self.mall) and part.covers(self.gallery)
        self.face = max(edges(self.mall),key=lambda e: e.u*e.length if e.u>.98 else 0)
        assert self.face.length>80
        self.deck = 21.17
        self.peak = self.d['heightM']

    def volumes(self):
        mass=Part(1,'Seis niveles y galería elevada')
        lower = self.rise['localGradeM']+self.rise['clearanceM']-self.d['groundM']
        upper = self.rise['roofM']-self.d['groundM']
        for p,low,top,color in [(self.mall,0,self.deck,'Sombra'),
                                (self.gallery,lower,upper,'Vidrio')]:
            cap(mass,p,low,'Base',True)
            cap(mass,p,top,'Cubierta')
            for e in edges(p):
                wall(mass,color,e.a,e.b,low,top)
        # The high bay steps forward of the roof service block.
        for coords,h,color in [
            ([(229,651),(308,651),(323,717),(229,717)],self.peak,'Pintura'),
            ([(106,757),(195,703),(204,753),(131,772)],23.18,'Cornisa'),
            ([(248,740),(315,740),(315,757),(248,757)],22.96,'Aluminio')]:
            p=Polygon([(x-self.x,y+self.z) for x,y in coords]).intersection(
                self.mall.buffer(-3.4,join_style='mitre'))
            cap(mass,p,h,'Lino')
            for e in edges(p):
                wall(mass,color,e.a,e.b,self.deck,h)
        mass.finish()
        trim = Part(2,'Mid Pasarela curva y frente de vidrio')
        frames = Part(3,'Near Montantes de esquina')
        for e in edges(self.gallery):
            w=e.length
            if w<.11:
                continue
            for j in range(5):
                z = lower+(upper-lower)*j/4
                e.bar(trim,'Aluminio' if j in (0,4) else 'Titanio',0,w,.125,0,
                      max(z-.105,lower),min(z+.13,upper),False)
            if e.v>.25 or e.u>.1:
                n=max(1,round(w/1.58))
                for i in range(n):
                    x=(i+.5)*w/n
                    e.bar(frames,'Aluminio',x-.03,x+.03,.114,0,lower,upper,False)
        trim.finish()
        frames.finish()

    def balboa(self):
        e = self.face
        major = Part(3,'Fachada costera de vidrio azul')
        grille = Part(3,'Mid Aletas verticales y celosía alta')
        glass = Part(4,'Near Trama de los escaparates')
        w = e.length
        # Adjacent planes at different depths. Stop the fins well above
        # the service entrance. The repeated metal pattern is estimated.
        e.bar(major,'Vidrio',1.61,47.33,.27,0,8.48,self.deck)
        e.bar(major,'Pintura',.08,1.65,.62,0,7.98,self.deck)
        e.bar(major,'Pintura',41.11,48.97,.56,0,8.23,self.deck)
        e.bar(major,'Cornisa',48.97,w-.08,.41,0,8.12,self.deck)
        e.bar(major,'Lino',.07,w-.08,.59,-.03,self.deck-.37,self.deck+.17)
        for j in range(5):
            h = 8.55+2.39*j
            e.bar(grille,'Humo',1.63,41.09,.336,.251,h,h+.09,False)
        e.bar(major,'Aluminio',.08,49.02,.767,-.1,self.deck-1.13,self.deck-.42)
        for j in range(22):
            t = 1.77+j*1.86
            e.bar(glass,'Aluminio',t,t+.078,.39,.244,8.54,self.deck-.37,False)
        for j in range(3):
            y=11.03+2.25*j
            e.bar(grille,'Reflejo',1.73,41.09,.298,.251,y,y+.45,False)
        for j in range(56):
            t=49.12+j*(w-49.61)/55
            e.bar(grille,'Acento',t,t+.209,.73,.36,9.59,self.deck-.41)
        # The glass turns the west corner. Treat it as one deep bay,
        # with an opaque return and through mullions behind the soffit.
        side=next(r for r in edges(self.mall) if r.b==e.a)
        assert side.length>19
        cut=side.length-16.8
        side.bar(major,'Vidrio',cut,side.length,.44,-.03,6.76,self.deck)
        for j in range(10):
            q=cut+.325+j*1.61
            side.bar(glass,'Titanio',q,q+.105,.53,.4,6.79,self.deck)
        for j in range(5):
            z=8.55+2.39*j
            side.bar(grille,'Reflejo',cut,side.length,.52,.417,z,z+.15)
        side.bar(major,'Aluminio',cut,side.length,.725,-.09,self.deck-1.13,self.deck-.41)
        side.bar(major,'Pintura',cut-1.5,cut,.702,-.09,5.04,self.deck)
        side.bar(major,'Lino',cut-1.5,side.length,.612,-.09,self.deck-.41,self.peak)
        for i in range(3):
            t=2.15+i*1.8
            e.bar(major,'Titanio',t,t+.202,.674,.21,7.23,self.deck-1.13)
        # A deep rectangular perimeter surrounds the cross-bracing.
        for t in (10.32,w-1.17):
            e.bar(major,'Pintura',t,t+.91,.693,-.53,self.deck,self.peak)
        e.bar(major,'Pintura',10.32,w-.26,.695,-.47,self.peak-.51,self.peak)
        e.bar(major,'Lino',10.32,w-.26,.684,-.14,self.deck-.09,self.deck+.43)
        e.bar(grille,'Pintura',10.32,w-.26,.48,-.09,self.deck+1.61,self.deck+1.75)
        for i in range(40):
            x=10.35+i*(w-10.64)/40
            u=x+(w-10.64)/40
            e.bar(grille,'Pintura',x,x+.084,.314,-.09,self.deck,self.peak-.23)
            for a,b in ((x,u),(u,x)):
                grille.face('Lino',(*e.xy(a,.34),self.deck+.03),(*e.xy(b,.34),self.peak-.52),
                            (*e.xy(b,.34),self.peak-.33),(*e.xy(a,.34),self.deck+.22))
        major.finish()
        grille.finish()
        glass.finish()

    def returns(self):
        belt=Part(2,'Frisos secundarios')
        stack=Part(4,'Mid Vanos de servicio y aparcamiento')
        detail=Part(4,'Near Lamas profundas y carpintería')
        for e in edges(self.mall):
            w=e.length
            if w<.47 or (e.u>.98 and w>80):
                continue
            if e.b==self.face.a:
                w-=18.31
            for i in range(1,6):
                z=self.level(i)
                e.bar(belt if i in (2,5) else stack,'Pintura' if i%2 else 'Cornisa',
                      .02,w-.02,.375,0,z-.46,z+.21,False)
            e.bar(belt,'Lino',.005,w-.005,.41,0,self.deck-.67,self.deck)
            if w<4:
                continue
            n=max(1,round(w/5.72))
            for i in range(n):
                x=i*w/n
                e.bar(stack,'Acento' if e.u>.62 else 'Aluminio',x,x+.54,.53,0,.18,self.deck-.16)
                if i%4==0:
                    e.bar(stack,'Cornisa',x+.59,x+w/n-.027,.31,.005,3.07,self.deck-.86)
                else:
                    for h in (9.23,13.12,17.13):
                        for j in range(3):
                            y=h+j*.36
                            e.bar(detail,'Aluminio',x+.52,x+w/n-.044,.281,0,y,y+.17,False)
        belt.finish()
        stack.finish()
        detail.finish()
        door=Part(5,'Mid Galería baja de acceso')
        frame=Part(5,'Near Puertas y dintel')
        e=self.face
        e.bar(door,'Titanio',3.22,30.42,.597,.003,8.94,9.48)
        e.bar(door,'Retranqueo',5.25,28.47,.15,0,6.81,8.94)
        for j in range(12):
            x=5.29+2.09*j
            e.bar(frame,'Aluminio',x,x+.081,.21,.11,6.75,8.94,False)
        for x in (4.1,16.56,29.31):
            e.bar(door,'Lino',x-.187,x+.187,.549,0,0,8.94)
        door.finish()
        frame.finish()

    def plant(self):
        units=Part(6,'Mid Equipos de cubierta y lucernarios')
        lines=Part(6,'Near Rejillas de ventilación')
        def unit(x,y,w,d,h,color):
            p=Polygon([(u-self.x,v+self.z) for u,v in
                       [(x,y),(x+w,y),(x+w,y+d),(x,y+d)]])
            assert self.mall.covers(p)
            cap(units,p,h,color)
            for e in edges(p):
                wall(units,'Titanio',e.a,e.b,self.deck,h)
                for j in range(3):
                    z=h-.28*(1+j)
                    e.bar(lines,'Aluminio',0,e.length,.069,0,z,z+.093,False)
        for i in range(5):
            unit(131+13*i,757,8,4,24.26,'Aluminio')
            unit(252+i*12,725,8,9,23.17,'Reflejo')
        for j in range(4):
            unit(332,739+j*7,22,3.83,22.53,'Pintura')
        units.finish()
        lines.finish()


if __name__ == '__main__':
    mall = Retail()
    mall.setup()
    mall.volumes()
    mall.balboa()
    mall.returns()
    mall.plant()
    mall.finish()
