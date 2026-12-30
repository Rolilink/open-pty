"""PH Waters on the Bay. Heights and outline from OSM. See waters.md."""
# SPDX-License-Identifier: CC0-1.0
from balboa_kit import Part, edges
from balboa_rectangles import AvenueBlock


class Waters(AvenueBlock):
    def screen(self):
        """Striped blue-gray wall. The lower part is obscured in the approach."""
        e = self.street_edge
        shell = Part(2, 'Pantalla de franjas alternas')
        bands = Part(2, 'Mid Hiladas y testa de vidrio')
        fins = Part(3, 'Near Aletas de la celosía')
        w = e.length
        # The opaque stripes outnumber the dark intervals by one.
        pitch = (self.transfer-self.head)/7
        for j in range(7):
            z = self.head+j*pitch
            e.bar(shell, 'Aluminio', .02,w-.02, .41,-.01, z,z+pitch*.636)
            e.bar(bands, 'Agua', .02,w-.02, .061,-.02, z+pitch*.636,z+pitch)
            e.bar(bands, 'Humo', .02,w-.02, .084,.049, z+pitch*.734,z+pitch*.796)
            for k in range(4):
                y = z+pitch*(.08+.151*k)
                e.bar(fins, 'Lino', .03,w-.03,.433,.37,y,y+.042)
        e.bar(shell, 'Aluminio', 0,w,.412,-.08,self.transfer,self.transfer+.71)
        # Offset piers and a narrow steel fascia separate the screen from
        # recessed glazing. Do not continue the grid over the entry.
        e.bar(shell,'Acero',.04,w-.04,.341,-.54,self.head-.46,self.head)
        for x in (1.1,6.88,w-6.47,w-1.19):
            e.bar(bands,'Titanio',x-.18,x+.18,-.37,-.81,0,self.head-.43)
        for j in range(64):
            x = .14+(w-.77)*j/63
            fins.face('Titanio', (*e.xy(x,.42),self.head), (*e.xy(x+.055,.447),self.head),
                      (*e.xy(x+.38,.447),self.transfer+.62), (*e.xy(x+.33,.42),self.transfer+.62))
        for p in (shell, bands, fins):
            p.finish()

    def bays(self):
        """Paired recesses. One tall outer frame and offset low crossbars."""
        e = self.bay
        c = e.length*.5
        width = e.length
        blades = Part(3, 'Tres nervaduras continuas hacia la bahía')
        decks = Part(2, 'Mid Balcones sobre ambas crujías')
        glazing = Part(4, 'Mid Antepechos azul verdoso')
        detail = Part(4, 'Near Carpintería y pasamanos')
        depth = self.d['facadeProfile']['projectionM']
        for x, radius, projection in [(.32,.42,1.48),(c-.62,.33,1.56),(width-.31,.41,1.48)]:
            e.bar(blades,'Marfil',x-radius,x+radius,projection,-.03,self.transfer,self.top+.39)
            e.bar(detail,'Cornisa',x-radius+.03,x-radius+.096,projection+.022,projection-.05,
                  self.transfer,self.top+.39)
        for side,(a,b) in enumerate([(.72,c-.945),(c-.294,width-.714)]):
            first = self.podium+1+2*side
            e.panel(blades,'Retranqueo',a,b,.019,self.transfer,self.level(first))
            e.bar(blades,'Lino',a,b,1.54,-.02,self.level(first)-.94,self.level(first)-.09)
            for j in range(1,6):
                x = a+(b-a)*j/6
                e.bar(detail,'Titanio',x-.049,x+.049,.125,-.018,self.transfer,self.top)
            for n in range(first,self.tall):
                h = self.level(n)
                e.bar(blades if n%6==0 else decks,'Pintura',a,b,depth,0,h-.12,h+.17)
                e.bar(glazing,'Agua' if (n+side)%4 else 'Reflejo',a+.035,b-.035,1.46,1.35,h+.17,h+1.21,False)
                e.bar(detail,'Aluminio',a,b,1.48,1.34,h+1.205,h+1.269,False)
                for j in range(1,5):
                    x = a+j*(b-a)/5
                    e.panel(detail,'Titanio',x-.024,x+.024,1.47,h+.167,h+1.22)
        e.bar(blades,'Marfil',-.08,width+.1,1.545,-.03,self.top-.66,self.top+.36)
        # The turquoise balcony returns stop short of the side walls.
        for end in edges(self.upper):
            if abs(end.v)<.85:
                continue
            start = 0 if end.v>0 else end.length-6.1
            end.bar(blades,'Marfil',start+(.1 if start else 5.6),
                    start+(.6 if start else 6.1),.64,-.05,self.transfer,self.top)
            for n in range(self.podium+3,self.tall):
                h = self.level(n)
                end.bar(decks,'Lino',start,start+6.1,.69,.29,h-.12,h+.17)
                end.panel(glazing,'Agua',start+.3,start+5.8,.595,h+.17,h+1.17)
        for p in (blades, decks, glazing, detail):
            p.finish()


def build():
    tower = Waters(__file__)
    tower.setup()
    tower.envelope()
    tower.secondary_walls(False)
    tower.screen()
    tower.entrance_gallery(9.17,17.58,[2.7,5.71,21.18,24.31])
    tower.bays()
    tower.plant()
    tower.finish()


if __name__ == '__main__':
    build()
