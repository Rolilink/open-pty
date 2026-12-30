"""Hotel Las Américas Golden Tower Panamá, Via Italia.

A curved bronze shell steps forward over a darker curtain wall. A diagonal
joint cuts across the courses without stretching the opening behind each rib.
Map data © OpenStreetMap contributors, ODbL 1.0. See goldentower.md.
"""
# SPDX-License-Identifier: CC0-1.0
from bisect import bisect_right
from math import dist
from shapely import Polygon, box, orient_polygons
from balboa_kit import PALETTE, Edge, Part, Tower, edges, cap, wall
from balboa_planters import planter


class Golden(Tower):
    def __init__(self, filename):
        super().__init__(filename)
        self.p = self.d['facadeProfile']
        # Between the two back corners the front follows the broad east
        # curve and rounds the much tighter northwestern nose.
        points = self.p['controlXY']
        self.path = [points[0]]
        for a,b in zip(points,points[1:]):
            for t in (.25,.75):
                self.path.append(tuple((1-t)*x+t*y for x,y in zip(a,b)))
        self.path.append(points[-1])
        self.ticks = [0.]
        for a,b in zip(self.path,self.path[1:]):
            self.ticks.append(self.ticks[-1]+dist(a,b))
        self.length = self.ticks[-1]
        self.skin = Polygon(self.path)
        assert self.skin.is_valid and self.lot.covers(self.skin)
        self.core = self.skin.buffer(-1.76,join_style='mitre')
        self.normals = []
        for i,q in enumerate(self.path):
            a = self.path[max(0,i-1)]
            b = self.path[min(len(self.path)-1,i+1)]
            self.normals.append(((b[1]-a[1])/dist(a,b), (a[0]-b[0])/dist(a,b)))

    def xy(self, s, push):
        assert -.001<=s<=self.length+.001, (s,self.length)
        i = max(0,min(len(self.path)-2,bisect_right(self.ticks,s)-1))
        f = (s-self.ticks[i])/(self.ticks[i+1]-self.ticks[i])
        a,b = self.path[i:i+2]
        u,v = self.normals[i:i+2]
        return tuple((1-f)*(x+push*n)+f*(y+push*m) for x,y,n,m in zip(a,b,u,v))

    def panel(self, part, material, a, b, rise, back, lo, hi):
        """Wrap a band around each change of tangent. Close both returns."""
        marks = [a]+[t for t in self.ticks if a+.006<t<b-.006]+[b]
        assert a<b and lo<hi and back<rise
        outer = [self.xy(t,rise) for t in marks]
        inner = [self.xy(t,back) for t in marks]
        for j in range(1,len(marks)):
            f,g = outer[j-1:j+1]
            u,v = inner[j-1:j+1]
            wall(part,material,f,g,lo,hi)
            part.face(material,(*f,hi),(*g,hi),(*v,hi),(*u,hi))
            part.face(material,(*u,lo),(*v,lo),(*g,lo),(*f,lo))
        wall(part,material,inner[0],outer[0],lo,hi)
        wall(part,material,outer[-1],inner[-1],lo,hi)

    def volume(self, part, p, lo, hi, color):
        for e in edges(p):
            wall(part,color,e.a,e.b,lo,hi)
        cap(part,p,lo,'Base',True)
        cap(part,p,hi,'Cubierta')

    def upper(self):
        p = self.p
        base,h = p['shaftStartM'],p['roofHeightM']
        count,dy = p['slotCount'],p['slotPitchM']
        left,right = p['blueDepthM'],p['bronzeDepthM']
        volume = Part(1,'Torre · fondo continuo de vidrio')
        wrap = Part(2,'Piel de bronce y cristal')
        joint = Part(2,'Banda diagonal de transición')
        recess = Part(3,'Mid Dinteles y ranuras')
        frames = Part(3,'Near Juntas verticales')
        self.volume(volume,self.skin,base-.17,h,'Sombra')
        self.panel(wrap,'Bronce',p['lowerSeam'],self.length,right,-.094,base-1.32,base)
        self.panel(wrap,'Titanio',p['lowerSeam'],self.length,right+.075,-1.69,base-1.43,base-1.28)
        # The diagonal is a true sloped surface. Each course ends against it.
        def seam(z):
            return p['lowerSeam']+(p['upperSeam']-p['lowerSeam'])*(z-base)/(h-base)

        def strip(z1,z2,a,b,coat,outer,inner,color):
            # Clip the ruled section at each bend in the plan. The
            # diagonal reaches a new plan segment at exactly the same
            # height in both adjoining materials.
            outer_ring = Polygon([(a(z1),z1),(b(z1),z1),(b(z2),z2),(a(z2),z2)])
            for start,stop in zip(self.ticks,self.ticks[1:]):
                clipped = outer_ring.intersection(box(start,z1-.1,stop,z2+.1))
                if clipped.is_empty or clipped.area<.0001:
                    continue
                poly = list(orient_polygons(clipped).exterior.coords)[:-1]
                bits = [(*self.xy(s,outer),z) for s,z in poly]
                # The outer bounds of the jambs and the top and bottom
                # edges have real faces. Interior segment joins stay open.
                for k in range(1,len(bits)-1):
                    coat.face(color,bits[0],bits[k],bits[k+1])
                for k,(s,z) in enumerate(poly):
                    t,w = poly[k-1]
                    if abs(s-t)<1e-6 and .001<s<self.length-.001:
                        continue
                    p1,p2 = (*self.xy(t,inner),w),(*self.xy(s,inner),z)
                    coat.face(color,p1,p2,bits[k],bits[k-1])

        def rim(z):
            return seam(z)+p['solidReturnM']

        strip(base,h,seam,rim,joint,right+.059,-.022,'Bronce')
        for j in range(count):
            z = base+j*dy
            end = z+dy
            # A narrow dark break reads at the distance of the whole block.
            strip(z,end-p['slotHeightM']*.76,lambda z:0,seam,wrap,left,-.01,'Cristal azul')
            strip(z,end-p['slotHeightM'],rim,lambda z:self.length,wrap,right,-.016,'Bronce')
            self.panel(recess,'Acero',rim(end)+.19,self.length-.14,.206,-.031,end-.17,end-.04)
            self.panel(recess,'Aluminio',.11,seam(end)-.109,.152,-.03,end-.136,end-.036)
            # Fine vertical joints stay on the actual curved surface.
            for i in range(1,22):
                s = self.length*i/22
                if seam(end)-.24<s<rim(z)+.14:
                    continue
                metal = s>rim(z)
                d = right if metal else left
                self.panel(frames,'Junta' if metal else 'Acero',s,s+.035,
                           d+.019,d-.016,z+.02,end-(.82 if metal else .65))
            # The flat elevation faces Decapolis. Only the visible south
            # return is constrained by the avenue photographs.
            wrap.box('Acero',-15.1,21.09,-9.82,-9.47,z,z+.38)
            recess.box('Titanio',-14.92,20.72,-9.86,-9.62,z+2.21,z+2.31)
        for i,(x,w) in enumerate(((-15.25,1.41),(-9.23,.61),(-1.11,2.49),
                                    (9.54,1.37),(19.52,1.71))):
            volume.box('Aluminio',x,x+w,-10.19,-8.96,base-.6,h+(.81 if i==4 else .22))
        for x in range(-13,20,2):
            recess.box('Aluminio',x,x+.097,-9.94,-9.43,base,h)
        for part in (volume,wrap,joint,recess,frames):
            part.finish()

    def entrance_floor(self):
        p = self.p
        podium = Part(1,'Galería inferior del hotel')
        band = Part(2,'Pantalla ciega y friso del acceso')
        tower = Part(1,'Vestíbulo alto y columnas exentas')
        canopy = Part(5,'Visera de vidrio')
        grille = Part(5,'Mid Vigas del alero')
        thin = Part(5,'Near Cancelería y pasamanos')
        top = self.level(self.podium)
        base = p['shaftStartM']
        # Leave room under the entry screen for a genuinely set back door.
        self.volume(podium,self.core,0,top,'Sombra')
        self.volume(podium,self.skin.buffer(-.87,join_style='mitre'),5.34,top,'Cristal azul')
        self.volume(tower,self.skin.buffer(-1.17,join_style='mitre'),top,base-.03,'Humo')
        self.panel(tower,'Cristal azul',0,26.27,.279,-1.77,top-.11,base+.04)
        self.panel(tower,'Vidrio',46.72,self.length,.278,-1.77,top-.07,base+.05)
        self.panel(band,'Granito',0,self.length,-.277,-1.05,5.32,top-2.83)
        self.panel(tower,'Vidrio',26.02,47.1,-.579,-1.67,top-2.85,top+.37)
        self.panel(band,'Titanio',27.71,47.78,-.18,-1.03,top-3.01,top-2.81)
        # The advertising screen is a quiet curved surface without artwork.
        self.panel(band,'Acero',1.23,27.78,1.09,-1.1,4.74,top+.16)
        self.panel(band,'Aluminio',1.16,27.86,1.15,-1.02,top+.14,top+.35)
        self.panel(band,'Acero',1.25,27.78,1.19,-1.94,4.47,4.76)
        for s in [3.4,10.9,18.4,25.92,32.26,38.68,44.87,49.37]:
            self.panel(podium,'Titanio',s,s+.64,.32,-2.09,0,5.44)
        for s in (27.43,33.74,40.03,46.1):
            self.panel(tower,'Pintura',s,s+1.15,.34,-1.73,top-2.97,base+.06)
        for i in range(27):
            s = 1.36+i*.977
            self.panel(grille,'Junta',s,s+.051,1.142,1.04,4.68,top+.09)
        for s in [1.1+j*1.776 for j in range(35)]:
            if 26.3<s<46.6:
                continue
            self.panel(grille,'Titanio',s,s+.074,.368,.198,top,base)
        for h in (top+2.59,top+5.32,top+7.91):
            self.panel(grille,'Titanio',.12,26.31,.332,.257,h,h+.108)
            self.panel(grille,'Titanio',46.78,self.length-.06,.329,.249,h,h+.108)
        # The mapped boundary limits the canopy reach on the outside.
        # The recessed vestibule supplies the rest of the shelter.
        self.panel(canopy,'Reflejo',27.93,49.8,1.87,-2.17,4.92,5.14)
        self.panel(canopy,'Aluminio',27.9,49.82,1.935,1.76,4.8,5.24)
        for j in range(10):
            s = 28.1+j*2.38
            self.panel(grille,'Titanio',s,s+.259,1.977,-2.16,4.38,5.35)
        for i in range(4):
            d = -1.12+i*.791
            self.panel(thin,'Aluminio',27.96,49.78,d+.07,d-.085,4.68,4.96)
        for i in range(10):
            s = 28.96+i*1.964
            self.panel(grille,'Aluminio',s,s+.126,-1.52,-2.3,0,4.99)
        for j in range(3):
            s = 34.07+j*1.36
            self.panel(canopy,'Vidrio',s,s+1.31,-1.44,-2.024,.11,3.35)
            self.panel(thin,'Lino',s+.15,s+.218,-1.16,-1.51,1.16,2.46)
        self.panel(canopy,'Base',32.53,39.59,.204,-2.12,0,.21)
        self.panel(canopy,'Cornisa',32.62,39.49,-.062,-2.12,.19,.32)
        for group in (podium,band,tower,canopy,grille,thin):
            group.finish()

    def lettering(self):
        # Original stroke geometry spells the public name on the door band.
        # No font file, logo outline or advertising graphic is copied.
        words = Part(5,'Mid Nombre sobre el acceso')
        paths = {
            'G':['45361605011030414323'],
            'O':['103041453616050110'],
            'L':['060040'],
            'D':['00063645413000'],
            'E':['46060040','0333'],
            'N':['00064046'],
            'T':['0646','2620'],
            'W':['0610233046'],
            'R':['00063645443303','2340'],
        }
        for i,letter in enumerate('GOLDEN TOWER'):
            for path in paths.get(letter,[]):
                pts = [(29.55+1.46*i+.243*int(x),9.23+.257*int(z))
                       for x,z in zip(path[::2],path[1::2])]
                for (x,z),(a,b) in zip(pts,pts[1:]):
                    length = dist((x,z),(a,b))
                    if length<.001:
                        continue
                    u,v = (a-x)/length, (b-z)/length
                    corners = [(x-u*.04+.085*v,z-v*.04-.085*u),
                               (a+u*.04+.085*v,b+v*.04-.085*u),
                               (a+u*.04-.085*v,b+v*.04+.085*u),
                               (x-u*.04-.085*v,z-v*.04+.085*u)]
                    def plate(depth):
                        return [(*self.xy(t,depth),h) for t,h in corners]
                    front,back = plate(-.173),plate(-.318)
                    words.face('Marfil',*front)
                    for k in range(4):
                        words.face('Aluminio', back[k-1],back[k],front[k],front[k-1])
        words.finish()

    def crown(self):
        top = self.p['roofHeightM']
        end = self.d['heightM']
        shell = Part(7,'Coronación y aleta')
        rib = Part(6,'Mid Rejillas y barras')
        fine = Part(6,'Near Tapajuntas')
        self.panel(shell,'Aluminio',.01,self.length-.01,.49,-.42,top-.15,top+1.46)
        self.volume(shell,self.skin.buffer(-.74,join_style='mitre'),top,top+1.53,'Titanio')
        shell.box('Aluminio',-11.29,4.29,-6.27,3.41,top+1.53,top+4.32)
        shell.box('Cornisa',-11.47,4.45,-6.46,3.58,top+4.29,top+4.54)
        shell.box('Pintura',-12.14,-11.07,-6.22,3.29,top+1.26,end)
        shell.box('Bronce',-11.48,-8.56,2.41,3.16,top+1.5,end-1.05)
        for i in range(10):
            z = top+1.72+i*.233
            rib.box('Titanio',-9.93,2.94,3.34,3.59,z,z+.126)
        for i in range(4):
            x = -9.81+3.98*i
            fine.box('Aluminio',x,x+.12,3.55,3.67,top+1.56,top+4.39)
        for j in range(3):
            y = -8.54+j*2.44
            rib.box('Aluminio',5.28,10.67,y,y+1.77,top+1.49,top+2.74)
            for k in range(5):
                z = top+1.72+k*.167
                fine.box('Acero',5.4,10.55,y+1.71,y+1.86,z,z+.076)
        for part in (shell,rib,fine):
            part.finish()

    def screens(self):
        # The planted strip bends with the pavement, stopping short of the door.
        long = Part(5,'Jardineras del frente')
        shrubs = Part(5,'Mid Follaje sobre el zócalo')
        detail = Part(5,'Near Lamas de ventilación')
        self.panel(long,'Titanio',1.88,26.53,1.4,.13,0,1.13)
        self.panel(long,'Base',1.81,26.61,1.45,.12,1.11,1.26)
        for j in range(17):
            s = 2.47+j*1.41
            e = Edge(self.xy(s-.5,.82),self.xy(s+.5,.82))
            planter(shrubs,e,.5,0,1.23,1.47+.21*(j%3),.69,j*.73)
        for i in range(21):
            z = 6.18+i*.37
            self.panel(detail,'Titanio',51.25,60.29,-.13,-.39,z,z+.142)
        for part in (long,shrubs,detail):
            part.finish()

    def build(self):
        PALETTE.update({'Bronce':('Metal','897761'),
                        'Junta':('Metal','534b43'), 'Cristal azul':('Glass','7792a1'),
                        'Granito':('Concrete','413e3b')})
        self.setup()
        self.entrance_floor()
        self.upper()
        self.crown()
        self.lettering()
        self.screens()
        self.finish()


if __name__ == '__main__':
    Golden(__file__).build()
