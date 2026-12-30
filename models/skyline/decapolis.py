"""Decapolis Hotel and the pedestrian crossing to Megapolis Outlets.

Local X east, Y north, Z up. Real plan in decapolis.plan.json.
Map data © OpenStreetMap contributors, ODbL 1.0. See decapolis.md.
"""
# SPDX-License-Identifier: CC0-1.0
from math import hypot, pi, sin, cos
from shapely import Polygon
from balboa_planters import planter

from balboa_kit import Part, Tower, Edge, edges


def diagonal(part, color, x, a, b, delta, width):
    """A closed diagonal in a vertical plane. Both ends land on transoms."""
    y, z = a
    u, v = b
    length = hypot(u-y, v-z)
    dy, dz = (v-z)*width/length, (y-u)*width/length
    front = [(x, s, h) for s, h in
             ((y+dy,z+dz), (u+dy,v+dz), (u-dy,v-dz), (y-dy,z-dz))]
    back = [(x-delta, s, h) for _, s, h in front]
    part.face(color, *front)
    part.face(color, *reversed(back))
    for i in range(4):
        part.face(color, back[i-1], back[i], front[i], front[i-1])


class Decapolis(Tower):
    def tower(self):
        top = self.level(self.tall)
        base = self.level(self.podium)
        shell = Part(1, 'Hotel · bloque verde y pantallas claras')
        ledge = Part(2, 'Líneas de forjado')
        end = Part(2, 'Laterales y núcleo este')
        grids = Part(3, 'Mid Montantes y ventanas profundas')
        fine = Part(3, 'Near Travesaños y perfiles')
        shell.box('Vidrio', -16.67, 6.18, -11.48, 10.32, base-.23, top, 'Cubierta')
        # A return in the pale side wall separates the main hotel from the
        # taller service bay. The windows on that bay are set farther back.
        for x in (-16.99, 5.77):
            shell.box('Pintura', x, x+.94, -11.93, 10.84, base-.61, top+.68)
        shell.box('Pintura', 6.27, 14.97, -.94, 14.47, base-.34, top+2.42)
        for y, length in [(-1.56,2.61),(1.68,8.08),(10.08,4.54)]:
            end.box('Pintura', 14.81, 15.39, y, y+length, base-.21, top+2.53)
        for y in (1.01,9.69):
            end.box('Titanio',14.96,15.05,y,y+.79,base-.17,top+2.42)
        end.box('Pintura', 6.45,14.99,-.56,8.88,top+2.36,top+3.97)
        end.box('Lino', 6.79,14.73,.1,6.31,top+3.93,top+5.52)
        end.box('Humo', 6.62,7.52,-1.31,-.93,55.93,top+1.73)
        shell.box('Titanio', 6.72, 13.82, -1.17, -.92, base, top+.63)
        shell.box('Marfil', 13.74, 15.36, -1.61, -.88, base-.21, top+2.54)
        # The east cantilever is small and half-way up the light spine.
        pod = 54.28
        end.box('Titanio', 15.25, 17.82, 2.1, 10.14, pod-.72, pod)
        end.box('Aluminio', 15.22, 17.91, 1.83, 10.46, pod, pod+5.23)
        for j in range(11):
            y = 1.97+j*.817
            fine.box('Acento', 17.90, 17.95, y, y+.047, pod+.05, pod+5.19)
        for i in range(self.podium, self.tall):
            z = self.level(i)
            # Alternating operable panes and a bright but thin slab edge.
            ledge.box('Pintura', -16.20, 5.86, -11.89, -11.43, z, z+.32)
            ledge.box('Acento', -16.25, 5.9, 10.28, 10.76, z, z+.41)
            grids.box('Aluminio', -16.10, 5.8, -11.66, -11.44, z+2.07, z+2.146)
            for k in range(12):
                x = -16.04+k*1.813
                if (i*13+k*17)%19 == 1:
                    grids.box('Sombra', x+.07, x+1.73, -11.51, -11.45, z+.34, z+2.05)
                fine.box('Aluminio', x+.016, x+.063, -11.624, -11.453, z+.31, z+3.23)
            # Pale side seam and a slit with actual jamb returns.
            grids.box('Acento', 15.30, 15.411, -1.44, 14.51, z+.02, z+.128)
            if i%7 != 5:
                grids.box('Humo', 15.33, 15.42, -.14, .76 if i%4 else .34, z+.68, z+1.68)
            if z > 53:
                end.box('Lino', 6.61, 13.88, -1.53, -1.15, z, z+.38)
            grids.box('Acento', -17.08, -16.93, -11.9, 10.79, z+.08, z+.19)
            for k in range(6):
                x = -14.73+k*3.63
                grids.box('Acero', x, x+.132, 10.3, 10.62, z+.34, z+3.23)
        for k in range(6):
            x = 6.72+k*1.36
            end.box('Pintura', x, x+.16, -1.48, -1.03, 53, top+1.38)
        for part in (shell, ledge, end, grids, fine):
            part.finish()

    def lobby(self):
        podium = Part(1, 'Planta baja y vestíbulo')
        porch = Part(5, 'Marquesina sur y galería')
        glass = Part(5, 'Mid Vestíbulo acristalado')
        doors = Part(5, 'Near Hojas y tiradores')
        base = self.level(self.podium)
        podium.box('Sombra', -16.67, 15.8, -9.42, 14.58, 0, 5.08)
        podium.box('Vidrio', -16.99, 15.98, -11.82, 14.72, 5.08, base, 'Cubierta')
        podium.box('Pintura', -17.08, 16.39, -12.16, 14.91, base-.84, base+.16)
        for x in (-16.67, -10.53, 1.69, 6.29):
            porch.box('Pintura', x, x+.66, -11.79, -9.36, 0, 5.14)
            porch.box('Lino', x+.08, x+.55, -12.04, -11.75, 5, base)
        porch.box('Titanio', -14.71, 6.93, -14.93, -9.36, 4.21, 4.68)
        porch.box('Lino', -14.84, 7.08, -15.01, -9.34, 4.68, 4.96)
        for x in (-13.62, 4.95):
            porch.box('Aluminio', x, x+.41, -14.61, -14.19, 0, 4.3)
        for j in range(14):
            x = -15.82+j*1.698
            glass.box('Aluminio', x, x+.112, -12.0, -11.8, 5.11, base-.72)
            glass.box('Aluminio', x, x+.13, -9.61, -9.36, 0, 4.25)
        for z in (6.57, 8.92, 10.75, 12.54):
            glass.box('Titanio', -16.91, 6.99, -12.08, -11.79, z, z+.16)
        for i in range(16):
            x = -14.45+i*1.31
            doors.box('Acero', x, x+.074, -14.91, -9.4, 4.13, 4.25)
        for j in range(2):
            x = -6.44+j*1.83
            glass.box('Humo', x, x+1.81, -9.57, -9.38, .11, 3.26)
            for a in (x, x+1.73):
                doors.box('Aluminio', a, a+.08, -9.65, -9.52, .09, 3.35)
            a = x+(1.52 if not j else .21)
            doors.box('Marfil', a, a+.057, -9.78, -9.53, 1.12, 2.39)
        porch.box('Base', -8.3, -.78, -10.92, -9.34, .04, .18)
        for part in (podium, porch, glass, doors):
            part.finish()

    def corner(self):
        glass = Part(4, 'Atrio verde escalonado')
        beams = Part(4, 'Retícula del mirador')
        steel = Part(4, 'Mid Cerchas de la esquina')
        frames = Part(4, 'Near Traviesas del muro cortina')
        top = self.d['facadeProfile']['atriumTopM']
        a, b, y = 7.07, 17.17, -14.74
        glass.box('Vidrio', a, b, y, -.87, 0, top)
        for x in (a-.13, b-.28):
            beams.box('Acero', x, x+.34, y-.25, -.72, top-.15, top+.47)
            beams.box('Aluminio', x, x+.34, y-.21, y+.23, 0, top+.46)
        for j in range(18):
            z = .34+(top-.51)*j/17
            beams.box('Aluminio', a-.14, b+.16, y-.17, y+.08, z, z+.101)
            beams.box('Aluminio', b-.02, b+.17, y-.16, -.74, z, z+.117)
            for h in (1.04, 2.19):
                if j==17:
                    break
                frames.box('Agua', a, b+.06, y-.08, y+.12, z+h, z+h+.061)
                frames.box('Agua', b-.03, b+.08, y, -.81, z+h, z+h+.061)
            if j<17:
                for k in range(2):
                    u = -14.62+6.79*k
                    left, right = (u,u+6.81) if j%2 else (u+6.81,u)
                    diagonal(steel,'Agua',b+.061,(left,z+.05),(right,z+3.34),.107,.042)
        for j in range(5):
            x = a+1.69*(j+1)
            steel.box('Aluminio', x, x+.087, y-.128, y+.08, 0, top+.05)
            u = y+2.30*(j+1)
            steel.box('Acero', b-.03, b+.14, u, u+.115, 0, top+.05)
        glass.box('Titanio', a-.15, b+.21, y-.25, -.72, top, top+.31)
        # A four-sided clerestory rises above the short glazed corner.
        ring = [(a,y), (b,y), (b,-.94), (a,-.94)]
        for i, v in enumerate(ring):
            glass.face('Reflejo', (*ring[i-1],top+.31), (*v,top+.31), (12.13,-7.82,top+3.72))
        for part in (glass, beams, steel, frames):
            part.finish()

    def crossing(self):
        d = self.d['facadeProfile']
        deck = d['bridgeUndersideM']
        top = d['bridgeRoofM']
        bridge = Part(4, 'Pasarela elevada · piso y cubierta')
        wall = Part(4, 'Galería suspendida')
        ribs = Part(4, 'Mid Lamas y diagonales de la pasarela')
        joints = Part(4, 'Near Uniones de la cercha')
        # The landing passes through the mapped mall line to meet the inset
        # façade of the existing model, without adding a second mall wall.
        y = self.z-self.plan['adjacent']['w1316005333']['p'][2][1]-d['bridgeContactM']
        x1,x2 = 11.32,17.7
        bridge.box('Acero', x1, x2, y, -14.52, deck, deck+.59)
        bridge.box('Lino', x1-.12, x2+.15, y, -14.49, deck+.52, deck+.76)
        bridge.box('Titanio', x1, x2, y, -14.45, top-.68, top-.37)
        for x in (x1,x2-.11):
            bridge.box('Aluminio', x, x+.13, y, -14.45, top-.4, top+.29)
        wall.box('Reflejo', x1+.37, x2-.33, y+.03, -14.51, deck+.74, top-.67)
        for f in (-17.31,-52.06):
            for x in (x1+.21,x2-.76):
                bridge.box('Pintura', x, x+.55, f, f+.61, 0, top+.34)
            bridge.box('Pintura', x1-.13, x2+.12, f-.31, f+.93, deck-.39, deck+.14)
        end = -14.84
        start = y+.21
        count = 12
        step = (end-start)/count
        for x in (x1+.19, x2-.49):
            for i in range(count+1):
                a = start+i*step
                wall.box('Aluminio', x, x+.28, a, a+.125, deck+.71, top-.41)
                if i==count:
                    continue
                left,right = (a,a+step) if i%2 else (a+step,a)
                diagonal(ribs, 'Aluminio', x+.25, (left,deck+.74), (right,top-.45), .113, .047)
            for h in (deck+1.63, top-1.05):
                joints.box('Titanio', x-.04, x+.34, y+.07, -14.59, h, h+.077)
        for x in (x1-.11,x2-.15):
            bridge.box('Lino', x, x+.26, y, -14.59, top-.15, top+.32)
        for i in range(42):
            a = start+i*(end-start)/42
            ribs.box('Aluminio', x1-.17, x2+.29, a, a+.219, top+.16, top+.53)
            for x in (x1-.14,x2-.06):
                joints.box('Lino', x, x+.26, a-.025, a+.22, top+.49, top+.584)
        for part in (bridge,wall,ribs,joints):
            part.finish()

    def street_corner(self):
        # A secondary frontage visible from two positions on the avenue.
        # Its envelope and the driveway planting are estimates, not OSM lots.
        wing = Part(5, 'Cuerpo auxiliar acristalado')
        silver = Part(5, 'Esquina curva de aluminio')
        fins = Part(5, 'Mid Celosía inclinada')
        seams = Part(5, 'Near Juntas de fachada')
        landscape = Part(5, 'Mid Palmeras de la entrada')
        wing.box('Pintura', 15.61, 45.2, -9.28, 8.13, 0, 6.13)
        wing.box('Vidrio', 15.64, 44.98, -9.22, 7.94, 6.13, 15.16, 'Cubierta')
        wing.box('Lino', 16.13, 41.24, -6.08, 6.89, 15.15, 15.62)
        for j in range(6):
            z = 6.25+1.72*j
            wing.box('Titanio', 16.77, 45.16, -9.4, -9.13, z, z+.15)
            wing.box('Titanio', 44.9, 45.18, -9.29, 8.01, z, z+.15)
        for i in range(9):
            x = 17.74+3.17*i
            fins.box('Aluminio', x, x+.14, -9.47, -9.10, 6.13, 15.19)
        # Quarter-circle courses return continuously into the shared low wing.
        def curve(r):
            return [(41.28+r*cos(a*pi/24), -11.61+r*sin(a*pi/24)) for a in range(-12,1)]
        def band(r):
            return [(34.5,-11.61-r), *curve(r), (41.28+r,-8.6), (34.50,-8.6)]
        silver.prism('Base',band(5.58),0,2.18)
        silver.prism('Aluminio',band(5.71),2.18,15.6,'Cubierta')
        silver.prism('Acento',band(5.54),15.6,16.66,'Cornisa')
        silver.box('Sombra', 34.63, 41.31, -17.47, -17.21, .04, 15.88)
        silver.box('Titanio', 34.26, 41.4, -18.04, -17.28, 3.12, 3.45)
        for j in range(11):
            z = 2.49+j*1.21
            for e in edges(Polygon(band(5.724))):
                if e.a[0]>41.1 and e.b[0]>41.1:
                    e.bar(seams,'Titanio',0,e.length,.019,-.036,z,z+.039)
        for j in range(35):
            z = 3.55+j*.343
            y = -18.21+j*.019
            # The bank of vents narrows towards its top.
            fins.box('Lino', 34.76+j*.078, 41.1, y, -17.37, z, z+.119)
        # The left edge leans into the grille, unlike a rectangular vent.
        silver.face('Aluminio', (34.49,-17.59,3.39),(37.51,-17.59,15.66),
                    (34.49,-17.59,15.66))
        for x in (34.72,38.84,41.02):
            silver.box('Pintura',x,x+.15,-17.58,-17.38,0,3.19)
        for x in (33.8,41.19):
            silver.box('Lino',x,x+.29,-17.57,-9.19,.03,15.81)
        street = Edge((0,0),(1,0))
        for i,(x,y,h,r) in enumerate([(23,-15.31,11.63,2.33),
                                      (29,-15.55,8.2,2.17),
                                      (49,-8,8.7,1.85),(49.3,-3.46,10.8,2.14)]):
            wing.box('Cornisa', x-.85, x+.85, y-.84, y+.84, 0, .51)
            planter(landscape,street,x,-y,.48,h,r,i*.67)
        # Keep the rolled curb inside the paved corner, clear of the
        # independently mapped footpath and the through drive.
        curb = [(18.56,-13.65),(20.18,-16.42),(22.63,-17.54),
                (25.11,-17.89),(32.84,-18.51),(42.24,-18.52)]
        for i in range(1,9):
            a = (-1+i/8)*pi/2
            curb.append((42.24+5.41*cos(a),-13.11+5.41*sin(a)))
        for a,b in zip(curb,curb[1:]):
            e = Edge(a,b)
            e.bar(wing,'Borde',-.024,e.length+.024,.17,-.15,0,.37)
        for j in range(4):
            planter(landscape,street,25.51+j*1.54,16.55,.12,1.14,.84,j*.86)
        for part in (wing,silver,fins,seams,landscape):
            part.finish()

    def roof(self):
        top = self.level(self.tall)
        peak = self.d['heightM']
        crown = Part(7, 'Dos aletas y pabellón')
        blades = Part(6, 'Mid Pantalla y equipos')
        metal = Part(6, 'Near Aberturas de la cubierta')
        crown.box('Titanio', -16.51, 5.92, -11.53, 10.42, top, top+.58)
        crown.box('Humo', -14.29, 3.88, -9.73, .35, top+.57, top+2.11)
        crown.box('Pintura', -14.61, 4.17, -10.34, 1.02, top+2.07, top+2.41)
        for i in range(11):
            x = -14.21+i*1.792
            blades.box('Aluminio', x, x+.139, -10.09, -9.53, top+.5, top+2.1)
        for j in range(2):
            x = 6.72+j*7.7
            crown.box('Pintura', x, x+.42, -.65, .16, top+2.28, peak)
            crown.box('Acento', x+.04, x+.36, .06, 3.57, top+2.35, peak-4.71)
            for i in range(2):
                y = 3.42+i*3.12
                a = -12.18+j*8.62
                blades.box('Aluminio', a, a+5.08, y, y+2.65, top+.53, top+1.86)
                for k in range(6):
                    z = top+.64+.18*k
                    metal.box('Acero', a+.13, a+4.96, y-.046, y+.09, z, z+.071)
        for part in (crown,blades,metal):
            part.finish()

    def build(self):
        self.setup()
        self.lobby()
        self.tower()
        self.corner()
        self.crossing()
        self.street_corner()
        self.roof()
        self.finish()


if __name__ == '__main__':
    Decapolis(__file__).build()
