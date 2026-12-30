"""Hospital del Niño under construction, w1307997344. See infante.md.
Mapped geometry © OpenStreetMap contributors, ODbL 1.0. Original details CC0.
"""
from balboa_kit import Part, Tower, cap, edges, wall


class Construction(Tower):
    def __init__(self):
        super().__init__(__file__)
        # Pull the window line behind the outer face of the precast panels.
        self.low, self.high = [p.buffer(-.245, join_style='mitre') for _, _, p in self.tiers]
        self.low = self.low.simplify(.018)
        self.high = self.high.intersection(self.low).simplify(.018)
        self.entry = self.low.buffer(-3.25, join_style='mitre')
        self.road = max(edges(self.low), key=lambda e: e.u*.51+e.v*.86)

    def volume(self):
        shell = Part(1, 'Galería de obra y dos cuerpos escalonados')
        lintel, terrace, roof = self.level(1)-.5, self.level(6), self.level(16)
        for p, z, h, color in [(self.entry,0,lintel,'Retranqueo'),
                                (self.low,lintel,terrace,'Vidrio'),
                                (self.high,terrace,roof,'Sombra')]:
            for e in edges(p):
                wall(shell, color, e.a, e.b, z, h)
        cap(shell, self.entry, 0, 'Base', True)
        edge = self.low.difference(self.entry)
        cap(shell, edge, lintel, 'Titanio', True)
        cap(shell, edge, .41, 'Base')
        cap(shell, self.low.difference(self.high), terrace, 'Cubierta')
        cap(shell, self.high, roof, 'Cubierta')
        shell.finish()
        screen = Part(6, 'Remate técnico del ala de dieciséis niveles')
        plant = self.high.buffer(-6.38, join_style='mitre')
        for e in edges(plant):
            wall(screen,'Aluminio',e.a,e.b,roof,self.d['heightM'])
        cap(screen,plant,self.d['heightM'],'Lino')
        screen.finish()
        ribs = Part(6,'Mid Lamas y pretiles del remate')
        for p,h in ((self.high,roof),(self.low,terrace)):
            for e in edges(p):
                if e.length>2:
                    e.bar(ribs,'Cornisa',0,e.length,.11,-.17,h-.07,h+.42)
        for e in edges(plant):
            if e.length < .12:
                continue
            for i in range(4):
                e.bar(ribs,'Titanio',0,e.length,.06,0,roof+.19+i*.29,roof+.3+i*.29,False)
        ribs.finish()

    def panels(self):
        coarse = Part(2, 'Placas y montantes principales')
        piers = Part(3, 'Mid Machones de fachada y juntas profundas')
        seams = Part(3, 'Near Despiece y hojas de ventana')
        vents = Part(4, 'Mid Ventilación alta del cuerpo bajo')
        # Street views show a double row of upright slots with unfilled
        # reveals. Retain the rhythm on the return. Rear bays are estimated.
        for p, bottom, stop in ((self.low,1,6),(self.high,6,16)):
            for e in edges(p):
                w = e.length
                if w < 1.5:
                    continue
                n = max(1,round(w/3.15))
                pitch = w/n
                front = e.v>.8 and e.u>.45
                start = self.level(bottom)
                high = self.level(stop)
                for j in range(n+1):
                    x = pitch*j
                    a,b = max(.006,x-pitch*.291),min(w-.006,x+pitch*.291)
                    # The slatted service level wraps the street end only.
                    lo = start if p is self.low else start+.13
                    hi = high-3 if front and p is self.low else high
                    e.bar(coarse if j%5==0 else piers,'Pintura' if j%7 else 'Lino',
                          a,b,.56,0,lo,hi)
                    if j==n:
                        continue
                    cx=x+pitch*.5
                    e.bar(seams,'Acero',cx-.036,cx+.036,.075,0,lo,hi,False)
                    if (j+2*bottom)%7==0:
                        e.panel(seams,'Humo',x+pitch*.294,x+pitch*.705,.021,lo,hi)
                    elif (j+bottom)%5==0:
                        e.panel(seams,'Aluminio',x+pitch*.294,x+pitch*.705,.018,lo,hi)
                for k in range(bottom,stop+1):
                    h = self.level(k)
                    over = .31 if k<stop else .07
                    # Keep all major changes of section in the far view.
                    e.bar(coarse if k in (1,6,11,16) else piers,'Pintura',0,w,.59,-.006,
                          h-(.66 if k==1 else .51),h+over)
                    e.bar(seams,'Cornisa',.03,w-.03,.603,.577,h-.415,h-.378,False)
                if front and p is self.low:
                    for i in range(13):
                        h = high-2.68+i*.175
                        e.bar(vents,'Aluminio',.02,w-.02,.546,.09,h,h+.092,False)
        for part in (coarse,piers,seams,vents):
            part.finish()

    def works(self):
        column = Part(5,'Soportes del nivel abierto')
        walling = Part(5,'Mid Barrera de obra y vallado')
        cage = Part(4,'Mid Montacargas temporal junto al extremo de calle')
        brace = Part(4,'Near Arriostramiento del montacargas')
        wire = Part(5,'Near Paños de malla y baranda')
        for t in edges(self.low):
            if t.length<3:
                continue
            count=max(1,round(t.length/6.44))
            for k in range(count):
                x = (k+.5)*t.length/count
                t.bar(column,'Cornisa',x-.39,x+.39,-.33,-1.17,0,self.level(1)-.43)
        e=self.road
        w=e.length
        # The openings are construction access. No permanent lobby inferred.
        for a,b in ((.45,19.75),(25.29,w-.42)):
            e.bar(walling,'Cornisa',a,b,.69,.27,0,1.41)
            e.bar(walling,'Titanio',a,b,.45,.31,1.41,2.74)
            e.bar(wire,'Aluminio',a,b,.49,.31,2.74,2.84)
            n = int((b-a)/2.3)
            for j in range(n+1):
                x = a+(b-a)*j/n
                e.bar(wire,'Acero',x-.045,x+.045,.524,.39,1.39,3.06)
        # Vertical lifting rig just inside the street corner. Position and
        # dimensions are indicative. The geometry is independent of the wall.
        t = max(edges(self.high),key=lambda side: side.u*.51+side.v*.86)
        start, end = 1.84,4.47
        for x in (start,end):
            t.bar(cage,'Acero',x-.088,x+.088,.72,.52,0,self.level(16)+.71)
        for j in range(16):
            z,h = self.level(j),self.level(j+1)
            t.bar(cage,'Titanio',start,end,.71,.51,h-.18,h)
            for a,b in ((start,end),(end,start)):
                brace.face('Acero',(*t.xy(a,.728),z),(*t.xy(b,.728),h-.23),
                           (*t.xy(b,.728),h-.04),(*t.xy(a,.728),z+.19))
        t.bar(cage,'Titanio',start-.22,end+.21,.74,.47,7.98,10.53)
        for z in (8.05,10.34):
            t.bar(brace,'Ocre',start-.22,end+.21,.752,.68,z,z+.16)
        # The board and its two posts are temporary. Keep the face blank.
        for x in (4.65,10.92):
            e.bar(walling,'Acero',x-.114,x+.114,.59,.31,0,10.37)
        e.bar(walling,'Aluminio',3.92,11.68,.638,.45,3.39,10.54)
        e.bar(walling,'Lino',4.04,11.56,.693,.587,3.52,10.43)
        e.bar(wire,'Acento',4.04,11.56,.702,.675,5.67,5.84)
        e.bar(wire,'Cornisa',4.11,6.29,.709,.688,3.64,3.81)
        # Low rails flank the site access.
        for x in (21.08,22.9,24.69):
            e.bar(wire,'Aluminio',x-.113,x+.113,.49,.16,0,1.55)
        e.bar(wire,'Aluminio',21.02,24.76,.39,.24,.98,1.12)
        for part in (column,walling,cage,brace,wire):
            part.finish()


if __name__ == '__main__':
    site = Construction()
    site.setup()
    site.volume()
    site.panels()
    site.works()
    site.finish()
