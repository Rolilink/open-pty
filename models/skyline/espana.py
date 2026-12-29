"""C1 · Palacio de España. Run with .venv-blender/bin/python -B.
OSM w157402115 v8 © OpenStreetMap contributors, ODbL-1.0.
See espana.plan.json for the geometry, elevation notices and design assumptions.
"""
import json
from math import cos, sin, pi, dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ID = 'espana'


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for marker in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from shapely.geometry import Polygon, MultiPoint

PLAN = json.loads((ROOT / 'espana.plan.json').read_text())
D = PLAN['design']
ENTRY = D['entrance']
BASE = D['groundM']
LAND = round(ENTRY['landingM'] - BASE, 6)
FLOOR = round(ENTRY['innerFloorM'] - BASE, 6)
W = D['wallInsetM']
X, Z = PLAN['base']
WAY = PLAN['features']['w157402115']
RING = [(x-X, Z-z) for x, z in WAY['p'][:-1]]
PLOT = Polygon(RING)
COLLECTIONS = ('Zócalo y acceso', 'Muros y arcadas', 'Carpintería y cristales',
               'Pilastras y molduras', 'Toldos y balcones', 'Herrería', 'Coronación')
PALETTE = {
    'Cal': ('Paint', 'f6f3e9'), 'Nieve': ('Paint', 'fffdf5'),
    'Perla': ('Paint', 'e0e0d9'), 'Gola': ('Paint', 'bcbdbb'),
    'Piedra': ('Concrete', 'c4bdb1'), 'Basa': ('Concrete', 'a69e91'),
    'Intrados': ('Concrete', 'bbb7ae'), 'Porche': ('Concrete', '918b82'),
    'Cubierta': ('Concrete', 'b8afa0'), 'Loseta': ('Concrete', 'dfd5c0'),
    'Azul': ('Paint', '17449e'), 'Indigo': ('Paint', '102b68'),
    'Ribete': ('Paint', '356aca'), 'Cielo': ('Glass', '496170'),
    'Sombra': ('Glass', '2c4351'), 'Vestibulo': ('Glass', '1c2a33'),
    'Hierro': ('Metal', '202c32'), 'Grafito': ('Metal', '364047'),
    'Laton': ('Metal', 'c79e60'), 'Cedro': ('Paint', '634439')
}


def unit(a, b):
    return tuple((y-x)/dist(a, b) for x, y in zip(a, b))


def along(p, v, d):
    return tuple(x+y*d for x, y in zip(p, v))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def delta(p, q):
    return tuple(x-y for x, y in zip(p, q))


def pairs(points):
    return zip(points, points[1:])


class Elevation:
    """Counterclockwise wall. Stations increase towards the viewer's right."""
    def __init__(self, i, a, b, name):
        self.i, self.name = i, name
        self.front = i == 2
        self.u = unit(RING[a], RING[b])
        self.v = -self.u[1], self.u[0]
        self.o = RING[4] if self.front else along(RING[a], self.u, dist(RING[a], RING[b])/2)
        self.pitch = D['bayPitchM'][i % 2]
        self.n = D['bays'][i % 2] // 2
        self.parts = {}

    def point(self, x, d, h):
        return (*along(along(self.o, self.u, x), self.v, d), h)

    def limit(self, side, d):
        other = WALLS[(self.i+side) % 4]
        return (d-dot(delta(self.point(0,d,0)[:2], other.o), other.v))/dot(self.u, other.v)

    def face(self, key, mat, *pts):
        if key not in self.parts:
            self.parts[key] = kit.Part(key[0], key[1]+' · '+self.name)
        self.parts[key].face(mat, *(self.point(*p) for p in pts))

    def flat(self, k, m, a, b, d, l, h):
        self.face(k,m,(a,d,l),(b,d,l),(b,d,h),(a,d,h))

    def sweep(self, k, m, a, b, profile):
        for (d,l),(e,h) in pairs(profile):
            self.face(k,m,(a,d,l),(b,d,l),(b,e,h),(a,e,h))

    def block(self, k, m, x, width, d, e, l, h, ends=True):
        a, b = x-width/2, x+width/2
        self.sweep(k,m,a,b,[(e,l),(d,l),(d,h),(e,h)])
        if ends:
            for s, t, u in ((a,e,d),(b,d,e)):
                self.face(k,m,(s,t,l),(s,u,l),(s,u,h),(s,t,h))

    def band(self, key, sections):
        for (_,d,l),(mat,e,h) in pairs(sections):
            self.face(key,mat,(self.limit(-1,d),d,l),(self.limit(1,d),d,l),
                      (self.limit(1,e),e,h),(self.limit(-1,e),e,h))


WALLS = [Elevation(i,a,b,name) for i,(a,b,name) in enumerate((
    (0,1,'Posterior'),(1,2,'Este'),(2,6,'Parque'),(6,0,'Oeste')))]
HALF = 1.5*WALLS[2].pitch


def foundation():
    # Carry every surveyed edge through the skirt. The entrance apron follows
    # both segments meeting at node 14300169529, including their slight kink.
    base = kit.Part(1,'Cimentación · w157402115')
    for a,b in pairs(RING+[RING[0]]):
        base.face('Basa',(*b,0),(*a,0),(0,0,0))
    for f in WALLS:
        indices = ((0,1),(1,2),(2,3,4,5,6),(6,0))[f.i]
        line = [RING[j] for j in indices]
        for p,q in pairs(line):
            left,right = [dot(delta(v,f.o),f.u) for v in (p,q)]
            cuts = [left]+[x for x in (-HALF,HALF) if f.front and left<x<right]+[right]
            for a,b in pairs(cuts):
                def edge(s):
                    return along(p,delta(q,p),(s-left)/(right-left))

                def inset(s):
                    return f.limit(-1,.32) if s==left and p==line[0] else (
                        f.limit(1,.32) if s==right and q==line[-1] else s)

                entry = f.front and -HALF <= a and b <= HALF
                h = LAND if entry else 1.52
                base.face('Piedra',(*edge(a),0),(*edge(b),0),(*edge(b),h),(*edge(a),h))
                if entry:
                    base.face('Loseta',(*edge(a),h),(*edge(b),h),f.point(b,W,h),f.point(a,W,h))
                else:
                    base.face('Perla',(*edge(a),h),(*edge(b),h),f.point(inset(b),.32,1.62),
                              f.point(inset(a),.32,1.62))
                    f.sweep((1,'Imposta basal'),'Perla',inset(a),inset(b),[(.32,1.62),(.32,FLOOR)])
                    u = f.limit(-1,W) if p==line[0] and a==left else a
                    v = f.limit(1,W) if q==line[-1] and b==right else b
                    base.face('Cal',f.point(inset(a),.32,FLOOR),f.point(inset(b),.32,FLOOR),
                              f.point(v,W,FLOOR),f.point(u,W,FLOOR))
                for x in (a,b):
                    if not entry and f.front and abs(x)==HALF:
                        pts = [(*edge(x),LAND),(*edge(x),1.52),f.point(x,.32,1.62),
                               f.point(x,.32,FLOOR),f.point(x,W,FLOOR),f.point(x,W,LAND)]
                        base.face('Piedra',*(pts if x>0 else reversed(pts)))
    base.finish()


def opening(f, x, j, upper):
    gate = not upper and f.front and abs(j)<=1
    r = .69 if upper else ENTRY['archWidthM']/2 if gate else .89
    sill = 6.96 if upper else LAND if gate else 2.22
    spring = 9.94 if upper else 4.535 if gate else 4.69
    low,high = (6.56,10.65) if upper else (LAND if gate else FLOOR,6.20)
    depth = ENTRY['doorDepthM'] if gate else 1.22 if upper else 1.30
    a,b = x-r,x+r
    left = f.limit(-1,W) if j==-f.n else x-f.pitch/2
    right = f.limit(1,W) if j==f.n else x+f.pitch/2
    k = (2,'Piano noble' if upper else 'Arcada')
    for u,v in ((left,a),(b,right)):
        f.flat(k,'Cal',u,v,W,low,high)
    if low<sill:
        f.flat(k,'Cal',a,b,W,low,sill)
        f.sweep(k,'Piedra',a,b,[(W,sill),(depth,sill)])
    arc = [(b,spring),(a,spring)] if upper else [
        (x+r*cos(i*pi/12),spring+r*sin(i*pi/12)) for i in range(13)]
    for (s,l),(t,h) in pairs(arc):
        f.face(k,'Cal',(t,W,h),(s,W,l),(s,W,high),(t,W,high))
    reveal = [(b,sill),*arc,(a,sill)]
    for (s,l),(t,h) in pairs(reveal):
        f.face(k,'Porche' if gate else 'Intrados',(s,W,l),(t,W,h),(t,depth,h),(s,depth,l))
    glass = (3,'Puertas' if gate else 'Vidrios altos' if upper else 'Lunetos')
    f.face(glass,'Vestibulo' if gate else 'Cielo' if upper else 'Sombra',
           *((s,depth,max(h,FLOOR)) for s,h in reveal))
    if gate:
        steps = [(W,LAND),(ENTRY['landingDepthM'],LAND),
                 (ENTRY['landingDepthM'],LAND+ENTRY['stepRiseM']),
                 (ENTRY['secondRiserDepthM'],LAND+ENTRY['stepRiseM']),
                 (ENTRY['secondRiserDepthM'],FLOOR),(depth,FLOOR)]
        f.sweep((1,'Descansos interiores'),'Loseta',a,b,steps)
        doors(f,x,r,depth)
    if upper:
        balcony(f,x,j)
    else:
        archivolt(f,x,r,spring,sill,gate)
        grille(f,x,r,spring,sill,gate,depth)


def doors(f,x,r,d):
    k = (3,'Mid Carpintería del pórtico')
    for s in (-1,0,1):
        f.block(k,'Cedro',x+.84*s,.105,d-.14,d,FLOOR,4.41,False)
    for h in (1.99,3.98,4.41):
        f.block(k,'Cedro',x,2*r,d-.17,d,h,h+.105,False)
    k = (3,'Near Hojas y tiradores')
    for s in (-1,1):
        f.block(k,'Cedro',x+s*.42,.72,d-.07,d,FLOOR,1.99)
        f.block(k,'Laton',x+s*.13,.038,d-.23,d-.12,2.48,2.89)
        for h in (2.49,2.84):
            f.block(k,'Laton',x+s*.13,.04,d-.18,d,h,h+.04)
        for i in range(3):
            f.block(k,'Grafito',x+s*(.97+i*.14),.037,d-.06,d,2.095,3.98,False)


def archivolt(f,x,r,spring,sill,gate):
    k = (4,'Mid Roscas y jambas')
    width = .205 if gate else .142
    d = .64 if gate else .76

    def line(radius):
        return [(x+radius,sill)]+[(x+radius*cos(i*pi/12),spring+radius*sin(i*pi/12))
                                  for i in range(13)]+[(x-radius,sill)]

    inner,outer = line(r),line(r+width)
    for i,((a,h),(b,l)) in enumerate(pairs(inner)):
        (u,v),(s,t) = outer[i:i+2]
        f.face(k,'Perla' if i in (0,13) else 'Nieve',(a,d,h),(u,d,v),(s,d,t),(b,d,l))
        f.face(k,'Intrados',(a,d,h),(b,d,l),(b,W,l),(a,W,h))
        f.face((4,'Near Trasdós'),'Perla',(s,d,t),(u,d,v),(u,W,v),(s,W,t))
    detail = (4,'Near Claves y arranques')
    for side in (-1,1):
        f.block(detail,'Nieve',x+side*(r+width/2),width+.13,d-.085,W,spring-.12,spring+.015)
    # Splayed keystone with a narrow return casting a shadow on the arch.
    t = spring+r
    profile = [(-.085,t-.07),(.085,t-.07),(.16,t+width+.11),(-.16,t+width+.11)]
    f.face(detail,'Cal',*((x+a,d-.08,h) for a,h in profile))
    for (a,h),(b,l) in pairs(profile+profile[:1]):
        f.face(detail,'Perla',(x+b,d-.08,l),(x+a,d-.08,h),(x+a,W,h),(x+b,W,l))
    if not gate:
        f.block((4,'Mid Alféizares'),'Nieve',x,2*r+.46,.57,W,sill-.135,sill)


def grille(f,x,r,spring,sill,gate,depth):
    d = depth-.24 if gate else 1.06
    k = (6,'Mid Rejas y travesaños')
    f.flat(k,'Hierro',x-r,x+r,d,spring-.05,spring+.03)
    if not gate:
        for i in range(-3,4):
            s = x+i*.235
            f.flat(k,'Hierro',s-.021,s+.021,d,sill,spring-.05)
            for u,v,w in ((s-.021,d+.042,d),(s+.021,d,d+.042)):
                f.face((6,'Near Canto de reja'),'Grafito',(u,v,sill),(u,w,sill),
                       (u,w,spring-.05),(u,v,spring-.05))
        for h in (2.68,4.26):
            f.block((6,'Near Pletinas'),'Grafito',x,2*r,d-.055,d,h,h+.046,False)
    k = (6,'Near Abanicos')
    for i in range(1,8):
        a = pi*i/8
        c,s = cos(a),sin(a)
        f.face(k,'Hierro',*((x+c*t-s*b,d-.025,spring+s*t+c*b)
                            for t,b in ((.04,-.018),(r,-.018),(r,.018),(.04,.018))))
    f.block(k,'Laton' if gate else 'Grafito',x,.145,d-.07,d,spring-.045,spring+.10)


def balcony(f,x,j):
    # A triangular section, with a narrow folded valance and darker returns.
    k = (5,'Toldos de cuña')
    a,b = x-.96,x+.96
    f.sweep(k,'Indigo',a,b,[(W,9.94),(.085,9.54),(.085,9.68)])
    f.sweep(k,'Azul',a,b,[(.085,9.68),(W,10.11)])
    for t in (a,b):
        cheek = [(t,W,9.94),(t,.085,9.54),(t,.085,9.68),(t,W,10.11)]
        f.face(k,'Indigo',*(cheek if t==a else reversed(cheek)))
    f.flat((5,'Near Vivo del toldo'),'Ribete',a,b,.073,9.56,9.59)
    k = (4,'Mid Dinteles')
    f.block(k,'Nieve',x,2.08,.60,W,10.11,10.265)
    for side in (-1,1):
        s = x+side*.762
        f.flat(k,'Perla',s-.072,s+.072,.77,6.96,9.94)
        f.block((4,'Near Marcos'),'Nieve',s,.105,.68,.79,6.96,9.94,False)
    k = (3,'Near Parteluces')
    f.block(k,'Perla',x,.058,1.14,1.22,6.96,9.94,False)
    f.block(k,'Perla',x,1.38,1.125,1.22,9.23,9.30,False)
    iron = f.i%2 and j==0
    width = 2.36 if iron else 1.81
    f.block((5,'Peanas'),'Perla',x,width+.16,.16 if iron else .39,W,6.81,6.96)
    k = (5,'Pasamanos')
    d = .22 if iron else .46
    finish = 'Hierro' if iron else 'Nieve'
    f.block(k,finish,x,width,d,d+.15,7.72,7.78 if iron else 7.84)
    f.flat((5,'Near Dorsos'),finish,x+width/2,x-width/2,d+.15,7.72,7.78 if iron else 7.84)
    k = (5,'Mid Guardas')
    for sign in (-1,1):
        s = x+sign*(width/2-.073)
        f.block(k,finish,s,.065 if iron else .146,d,W,7.72,7.78 if iron else 7.84,False)
        f.block((5,'Montantes'),finish,s,.065 if iron else .146,d+.004,d+.146,6.96,7.72,False)
    if iron:
        for i in range(-6,7):
            f.block((6,'Near Forja lateral'),'Hierro',x+i*.16,.034,d+.056,d+.094,6.96,7.72,False)
        for h in (7.03,7.55):
            f.block(k,'Grafito',x,width,d+.018,d+.114,h,h+.04,False)
    else:
        for i in range(-2,3):
            s = x+i*.286
            f.flat(k,'Perla',s-.039,s+.039,d+.10,6.96,7.72)
            # Turned profile in silhouette, with a perpendicular return.
            for l,h,u,v in ((6.96,7.10,.073,.073),(7.10,7.32,.048,.088),
                                          (7.32,7.61,.088,.039),(7.61,7.72,.071,.071)):
                f.face((5,'Near Balaustres'),'Cal',(s-u,d+.04,l),(s+u,d+.04,l),
                       (s+v,d+.04,h),(s-v,d+.04,h))
            f.face((5,'Near Balaustres'),'Perla',(s,d+.04,6.96),(s,d+.134,6.96),
                   (s,d+.134,7.72),(s,d+.04,7.72))


def pilasters(f):
    for i in range(-f.n-1,f.n+1):
        x = (i+.5)*f.pitch
        gate = f.front and abs(i+.5)<2
        corner = abs(i+.5)>f.n
        wide = gate or corner
        if corner:
            sign = 1 if i>=0 else -1
            x = f.limit(sign,W)-sign*.435
        w = .51 if wide else .35
        for upper,l,h in ((False,LAND if gate else FLOOR,6.20),(True,6.56,10.65)):
            d = .54 if wide else .65
            k = (4,'Pilastras mayores' if wide and (f.front or not upper) else 'Mid Pilastras')
            f.block(k,'Nieve',x,w,d,W,l,h-.24)
            f.block(k,'Perla',x,w+.17,d-.11,W,h-.24,h-.012)
            k = (4,'Near Ábacos y basas')
            f.block(k,'Nieve',x,w+.24,d-.16,W,h-.102,h)
            f.block(k,'Perla',x,w+.12,d-.085,W,l+.008,l+.235)
            f.flat(k,'Gola',x-w/2,x+w/2,d-.012,h-.323,h-.265)


def crown(f):
    f.band((4,'Cornisa de entrepiso'),[(None,W,6.20),('Gola',.53,6.20),
           ('Perla',.47,6.30),('Cal',.21,6.37),('Nieve',.21,6.51),('Perla',W,6.56)])
    f.band((7,'Entablamento'),[(None,W,10.65),('Perla',.46,10.65),
           ('Nieve',.46,10.78),('Gola',.58,10.79),('Cal',.58,11.08),
           ('Perla',.25,11.22),('Nieve',.10,11.25),('Nieve',.10,11.40),
           ('Perla',.38,11.44),('Cal',.38,11.56),('Cal',.88,11.56),
           ('Piedra',.88,11.21)])
    f.band((7,'Baranda de azotea'),[(None,.42,12.39),('Nieve',.42,12.55),
           ('Cal',.83,12.55),('Perla',.83,12.39),('Gola',.42,12.39)])
    a,b = f.limit(-1,.625),f.limit(1,.625)
    k = (7,'Pilares de baranda')
    spans = 2*f.n+1
    pitch = (b-a)/spans
    for i in range(spans):
        start = a+i*pitch
        f.block(k,'Cal',start,.375,.4375,.8125,11.56,12.39,False)
        f.flat((7,'Near Interior de baranda'),'Perla',start+.1875,start-.1875,.8125,11.56,12.39)
        for j in range(1,10):
            x = start+.13+(pitch-.26)*j/10
            f.flat((7,'Mid Balaustrada'),'Nieve',x-.075,x+.075,.53,11.56,12.39)
            f.flat((7,'Near Interior de baranda'),'Perla',x+.075,x-.075,.72,11.56,12.39)
            for s in (-1,1):
                u = x+s*.075
                d,e = (.53,.72) if s>0 else (.72,.53)
                f.face((7,'Near Retornos'),'Cal',(u,d,11.56),(u,e,11.56),(u,e,12.39),(u,d,12.39))
        for j in range(8):
            f.block((7,'Near Dentículos'),'Nieve',start+(j+.5)*pitch/8,.193,.32,.58,10.92,11.085,False)
    x = a+.02
    k = (7,'Remates de esquina')
    f.block(k,'Grafito',x,.24,.505,.745,12.55,12.68)
    f.block(k,'Hierro',x,.075,.585,.665,12.68,13.24)
    f.block(k,'Hierro',x,.62,.585,.665,12.89,12.955)
    for i in (-1,0,1):
        t = x+.27*i
        h = D['heightM']-.18*abs(i)
        if i:
            f.block(k,'Hierro',t,.057,.598,.652,12.955,h-.14)
        f.block(k,'Grafito',t,.134,.558,.692,h-.14,h)


def model():
    foundation()
    roof = kit.Part(7,'Cubierta retranqueada')
    roof.face('Cubierta',*(f.point(f.limit(-1,W),W,11.21) for f in WALLS))
    roof.finish()
    for f in WALLS:
        active()
        for j in range(-f.n,f.n+1):
            for upper in (False,True):
                opening(f,f.pitch*j,j,upper)
        pilasters(f)
        crown(f)
        for part in f.parts.values():
            part.finish()


def audit(tris):
    counts, boxes = [], []
    for tier in range(3):
        rows = [row for row in tris if row[3]<=tier]
        pts = {p for tri,*_ in rows for p in tri}
        counts.append(len(rows))
        boxes.append([(min(axis),max(axis)) for axis in zip(*pts)])
        assert {row[1] for row in rows} == set(kit.GROUPS)
    print('Triangles',counts)
    assert boxes[0]==boxes[1]==boxes[2] and boxes[0][2][0]==0
    assert abs(boxes[0][2][1]-D['heightM'])<1e-5
    assert PLOT.buffer(.000005).covers(MultiPoint({p[:2] for p in pts}))
    assert counts[0]<counts[1]<counts[2] and all(n<=m for n,m in zip(counts,(5500,11000,22800)))
    return counts


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/f'{ID}.blend',ROOT/f'{ID}.glb'
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See espana.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w157402115 v8 | 2 levels | height and details estimated'
    scene['Origin'] = f'{X}, {Z} | {BASE} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'n14300169529 | ' + str(ENTRY['landingM']) + ' m EGM2008'
    scene['BaseMetres'] = BASE
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {name}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,6),52
    model()
    assert all(c.objects for c in kit.COLS.values())
    kit.save_reopen()
    tris = list(kit.geometry())
    counts = audit(tris)
    kit.export(tris)
    p = WAY['p']
    print('PLACEMENT',json.dumps(dict(id=ID,x=X,z=Z,groundM=BASE,heightM=D['heightM'],
          foundationDepthM=D['foundationDepthM'],bounds=[min(x for x,z in p),min(z for x,z in p),
          max(x for x,z in p),max(z for x,z in p)],triangles=counts)))


if __name__ == '__main__':
    build()
