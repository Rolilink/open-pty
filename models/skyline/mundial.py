"""P.H. Torre Mundial · C1. Run with .venv-blender/bin/python -B.

© OpenStreetMap contributors ODbL-1.0. See mundial.plan.json for
projected ways, terrain and notices. CC0 1.0 for original details only.
All architectural dimensions and the entrance are estimates.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    here = ROOT.parents[1] / '.cache/PAUSE'
    for marker in (here, Path(getenv('OPEN_PTY_PAUSE', here))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from point import Part, wall, edges
import shapely as sh
from shapely import Polygon
from mathutils import Vector

P = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = P['base']
D = P['design']
E = D['entrance']
GROUND, SILL = D['groundM'], D['foundationDepthM']
DOOR, RUN = E['doorDepthM'], E['rampLengthM']
TOP, WEST = D['heightM'], D['podiumHeightM']
ROOF = TOP - D['roofScreenM']
FIRST, PITCH = D['firstSlabM'], D['pitchM']
SECOND = D['frontHeightsM']['w1586545397']
assert abs(GROUND+SILL-E['landingM']) < 1e-6
assert FIRST == D['frontHeightsM']['w1586545398']
assert all(abs(FIRST+(n-1)*PITCH-h)<1e-6 for n,h in
           [(2, SECOND), (D['podiumLevels'], WEST), (D['levels'], ROOF)])

COLLECTIONS = ('Cimiento y acceso', 'Portal de Balboa', 'Marcos inclinados',
               'Ala oeste', 'Forjados de la T', 'Retícula de oficinas', 'Cubierta técnica')
PALETTE = {
    'Basalto': ('Concrete','475461'), 'Granito': ('Concrete','ada89e'),
    'Nácar': ('Concrete','e5dfd4'), 'Pórfido': ('Concrete','908c86'),
    'Azotea': ('Concrete','a7afb2'), 'Lino': ('Paint','d3ccbe'),
    'Cal': ('Paint','faf7ed'), 'Humo': ('Paint','79828b'),
    'Azul': ('Paint','153e72'), 'Pacífico': ('Glass','183451'),
    'Estuario': ('Glass','29516b'), 'Brisa': ('Glass','466d81'),
    'Umbría': ('Glass','142739'), 'Cobalto': ('Glass','21435e'),
    'Cinc': ('Metal','7e939e'), 'Peltre': ('Metal','43576a'),
    'Champaña': ('Metal','c1a784'), 'Aluminio': ('Metal','c0cbd0'),
}


def way(key):
    ring = P['features'][key]['p']
    assert ring[0] == ring[-1]
    return [(round(x-X,4),round(Z-z,4)) for x,z in ring[:-1]]


class Bay:
    """Metres along a CCW edge and inward from its face."""
    def __init__(self, a, b):
        self.a = a
        self.w = dist(a,b)
        self.u, self.v = ((j-i)/self.w for i,j in zip(a,b))

    def xy(self, s, d=0):
        return (self.a[0]+s*self.u-d*self.v, self.a[1]+s*self.v+d*self.u)

    def foot(self, p):
        return self.xy((p[0]-self.a[0])*self.u+(p[1]-self.a[1])*self.v)

    def panel(self, part, mat, a,b,d,lo,hi, tilt=0):
        part.face(mat, (*self.xy(a,d),lo), (*self.xy(b,d),lo),
                  (*self.xy(b,d+tilt),hi), (*self.xy(a,d+tilt),hi))

    def post(self, part, mat, a,b,d,back,lo,hi, side='Humo', tilt=0, caps=False):
        assert b>a and back>d and hi>lo
        row = [(a,d),(b,d),(b,back),(a,back)]
        bot = [(*self.xy(s,r),lo) for s,r in row]
        top = [(*self.xy(s,r+tilt),hi) for s,r in row]
        for i in (0,1,3):
            j = (i+1)%4
            part.face(mat if not i else side,bot[i],bot[j],top[j],top[i])
        if caps:
            part.face(side,*bot[::-1])
            part.face(mat,*top)
            part.face(side,bot[2],bot[3],top[3],top[2])


def bays(loop):
    return [Bay(a,b) for _,(a,b) in edges(loop)]


def inset(loop, d):
    lines = bays(loop)
    pts = []
    for i,e in enumerate(lines):
        f = lines[i-1]
        pts.append(e.xy(d*(f.u*e.v-f.v*e.u)/(1+e.u*f.u+e.v*f.v),d))
    assert Polygon(pts).is_valid and Polygon(loop).covers(Polygon(pts))
    return pts


def belt(p, mat, loop, lo, hi):
    for _,(a,b) in edges(loop):
        wall(p,mat,a,b,lo,hi)


def cap(p, mat, loop, h, down=False):
    for tri in sh.constrained_delaunay_triangles(Polygon(loop)).geoms:
        pts = list(tri.exterior.coords)[:-1]
        if tri.exterior.is_ccw == down:
            pts.reverse()
        p.face(mat,*[(*a,h) for a in pts])


def ledge(p, mat, outer, inner, h, down=False):
    for i in range(len(outer)):
        row = [outer[i-1],outer[i],inner[i],inner[i-1]]
        p.face(mat,*[(*a,h) for a in (row[::-1] if down else row)])


LOT = way(P['baseFeature'])
t = way(P['towerFeature'])
w = way(P['podiumFeature'])
SHAFT = t[1::-1]+t[:1:-1]
WING = w[:1]+w[:0:-1]
left,right = way('w1586545397')[:2]
assert [right,left] == way('w1586545398')[::3]
# Only the mesh uses the perpendicular feet of the two common endpoints.
A = Bay(LOT[6],LOT[7]).foot(left)
B = Bay(LOT[8],LOT[9]).foot(right)
INNER = [A,B,LOT[9],LOT[6]]
OUTER = [LOT[7],LOT[8],B,A]
PARTS = [SHAFT,WING,INNER,OUTER]
assert all(Polygon(loop).exterior.is_ccw for loop in PARTS)
assert abs(sum(Polygon(r).area for r in PARTS)-Polygon(LOT).area) < 1e-7
assert sh.union_all(list(map(Polygon,PARTS))).symmetric_difference(Polygon(LOT)).area < 1e-7
FRONT = Bay(*OUTER[:2])
C = FRONT.w/2
assert dist(FRONT.xy(C),(E['xz'][0]-X,Z-E['xz'][1]))<1e-7
assert dist((-FRONT.v,-FRONT.u),E['inwardXZ'])<1e-9


def foundation():
    p = Part(1,'Zócalo de basalto y umbral continuo')
    f = FRONT
    l,r = C-E['widthM']/2,C+E['widthM']/2
    a,b,c,d = f.xy(l),f.xy(r),f.xy(r,RUN),f.xy(l,RUN)
    cap(p,'Basalto',LOT,0,True)
    for i,(u,v) in edges(LOT):
        if i != 7:
            wall(p,'Basalto',u,v,0,SILL)
    wall(p,'Basalto',LOT[7],a,0,SILL)
    wall(p,'Basalto',b,LOT[8],0,SILL)
    # The unbroken plate continues through the door and under the rear glazing.
    cap(p,'Granito',LOT[:8]+[a,d,c,b]+LOT[8:],SILL)
    samples = P['terrain']['apronXZHeightM']
    low,high = (round(samples[i][2]-GROUND+.018,2) for i in (0,2))
    assert 0 < low < high < SILL and DOOR-RUN>.1
    p.face('Basalto',(*a,0),(*b,0),(*b,high),(*a,low))
    p.face('Nácar',(*a,low),(*b,high),(*c,SILL))
    p.face('Nácar',(*a,low),(*c,SILL),(*d,SILL))
    p.face('Pórfido',(*a,low),(*d,SILL),(*a,SILL))
    p.face('Pórfido',(*b,high),(*b,SILL),(*c,SILL))
    p.finish()


def portal():
    f = FRONT
    p = Part(2,'Vestíbulo retranqueado y dintel azul')
    m = Part(2,'Mid Paños laterales y bastidores del portal')
    n = Part(2,'Near Juntas del soportal y herrajes')
    h = FIRST-.43
    # The first storey continues behind the recessed storefront, under the
    # two-level strip. Its side walls turn back to meet the office base.
    f.panel(p,'Estuario',.4,f.w-.4,DOOR,SILL,h)
    f.panel(p,'Basalto',.4,f.w-.4,9.05,SILL,h)
    cap(p,'Granito',INNER,h,True)
    cap(p,'Azotea',INNER,FIRST)
    for i,(a,b) in edges(INNER):
        if i:
            wall(p,'Nácar',a,b,h,FIRST)
    for s,k in ((.4,1),(f.w-.4,-1)):
        edge = [f.xy(s,DOOR),f.xy(s,9.05)]
        wall(p,'Cobalto',*(edge[::-1] if k==1 else edge),SILL,h)
        for j in range(5):
            u = 4.51+j*1.08
            f.post(p if j in (0,4) else m,'Nácar',s-.14,s+.14,u,u+.18,SILL,h,'Lino',caps=True)
        for y in (SILL+.32,h-.58):
            f.post(n,'Cinc',s-.095,s+.095,DOOR,9.05,y,y+.075,caps=True)
    # Split the glazed leaves and the transom so the depth of the lobby
    # reads even with the opaque four-finish interchange palette.
    for i,(a,b) in enumerate(((C-1.52,C-.036),(C+.036,C+1.52))):
        f.panel(p,'Pacífico' if i else 'Cobalto',a,b,DOOR-.025,SILL,SILL+2.53)
        f.panel(m,'Brisa' if i else 'Estuario',a,b,DOOR-.043,SILL+1.05,SILL+2.46)
        f.post(m,'Cinc',a,b,DOOR-.079,DOOR-.025,SILL+.95,SILL+1.035,caps=True)
        f.post(m,'Peltre',a,b,DOOR-.08,DOOR-.025,SILL,SILL+.16,caps=True)
        f.post(n,'Aluminio',a+.055,b-.055,DOOR-.086,DOOR-.066,SILL+.94,SILL+.97,caps=True)
        f.panel(p,'Brisa',a,b,DOOR-.06,SILL+2.63,h-.13)
    f.post(p,'Cinc',C-.045,C+.045,DOOR-.14,DOOR,SILL+2.63,h-.12)
    for sign in (-1,1):
        s = C+sign*1.58
        f.post(m,'Champaña',s-.052,s+.052,DOOR-.23,DOOR-.145,SILL,SILL+2.63,caps=True)
        for j in range(3):
            t = C+sign*(2.31+1.18*j)
            f.panel(m,'Pacífico' if j==1 else 'Brisa',t-.55,t+.55,DOOR-.03,SILL+.93,h-.52)
            f.post(n,'Cinc',t-.55,t+.55,DOOR-.105,DOOR-.025,SILL+.86,SILL+.93,caps=True)
    for s in (C-1.55,C,C+1.55):
        f.post(p,'Aluminio',s-.045,s+.045,DOOR-.14,DOOR,SILL,SILL+2.56)
    f.post(p,'Champaña',C-1.63,C+1.63,DOOR-.19,DOOR,SILL+2.51,SILL+2.63,caps=True)
    for sign in (-1,1):
        s = C+sign*2.22
        f.post(p,'Lino',s-.16,s+.16,DOOR-.82,DOOR,SILL,h,'Granito')
        f.post(n,'Champaña',s-.045,s+.045,DOOR-.86,DOOR-.82,SILL,h)
        s = C+sign*.22
        f.post(n,'Champaña',s-.028,s+.028,DOOR-.17,DOOR-.02,1.32,2.16,caps=True)
        for j in range(3):
            s = C+sign*(2.9+1.18*j)
            f.post(m,'Cinc',s-.04,s+.04,DOOR-.085,DOOR,SILL,h)
    for j in range(-4,5):
        s = C+j*1.04
        f.post(m,'Lino',s-.055,s+.055,.39,DOOR,h-.12,h,'Granito',caps=True)
    for j in range(6):
        f.post(n,'Cinc',C-4.83,C+4.83,.62+j*.59,.66+j*.59,h-.16,h-.12,caps=True)
    p.finish()
    m.finish()
    n.finish()


def frontage(loop, upper):
    idx = 3 if upper else 2
    label = 'Planta alta' if upper else 'Galería'
    p = Part(idx,label+' | marquesina y costillas oblicuas')
    m = Part(idx,'Mid '+label+' | perfiles de aluminio')
    n = Part(idx,'Near '+label+' | juntas y junquillos')
    f = Bay(*loop[:2])
    lo,top = (FIRST,SECOND) if upper else (SILL,FIRST)
    h = top-.43
    cap(p,'Azotea',loop,top)
    cap(p,'Granito',loop,h,True)
    belt(p,'Nácar',loop,h,top)
    if not upper:
        f.post(p,'Azul',.35,f.w-.35,.03,.38,h-.32,h,'Peltre',caps=True)
        f.post(m,'Aluminio',.36,f.w-.36,.018,.08,h-.345,h-.31,caps=True)
    # The glazing tips back behind broad white raking fins and narrow pressure bars.
    # Align each lower group with four of the sixteen upper bays.
    quarter = (f.w-.8)/4
    spans = [(.4,f.w-.4,16)] if upper else [(.4,C-quarter,4),(C+quarter,f.w-.4,4)]
    toe,tilt = (.59,1.13) if upper else (.78,1.30)
    for a,b,count in spans:
        for j in range(count):
            s,t = a+j*(b-a)/count,a+(j+1)*(b-a)/count
            mat = ('Pacífico','Cobalto','Estuario','Cobalto')[j%4]
            f.panel(p,mat,s,t,toe,lo,h,tilt)
        for j in range(count+1):
            s = a+j*(b-a)/count
            if j in (0,count) or upper and j%4==0:
                f.post(p,'Cal',s-.21,s+.21,.055,toe+.08,lo,h,'Lino',tilt,caps=True)
                f.panel(m,'Nácar',s-.13,s+.13,.035,lo,h,tilt)
                f.panel(n,'Humo',s-.025,s+.025,.018,lo,h,tilt)
            else:
                f.post(p,'Aluminio',s-.033,s+.033,toe-.105,toe,lo,h,'Peltre',tilt)
                f.panel(n,'Peltre',s-.013,s+.013,toe-.127,lo,h,tilt)
            if j<count:
                u = s+(b-a)/count/2
                f.post(m,'Cinc',u-.021,u+.021,toe-.06,toe,lo,h,'Peltre',tilt)
        for frac in (.16,.79):
            y = lo+(h-lo)*frac
            f.post(n,'Cinc',a,b,toe+tilt*frac-.085,toe+tilt*frac+.01,y,y+.047,caps=True)
        for s,k in ((a,1),(b,-1)):
            back = 4.5 if upper else DOOR
            pts = [(*f.xy(s,toe),lo),(*f.xy(s,back),lo),
                   (*f.xy(s,back),h),(*f.xy(s,toe+tilt),h)]
            p.face('Estuario',*(pts[::-1] if k==1 else pts))
            for j in range(4):
                u = 2.22+j*.55
                f.post(m,'Aluminio',s-.06,s+.06,u,u+.07,lo,h,caps=True)
    if upper:
        f.panel(p,'Basalto',.4,f.w-.4,4.5,lo,h)
        for s in (.64,f.w-.64):
            f.post(p,'Cal',s-.23,s+.23,2.2,4.5,lo,h,'Lino',caps=True)
    for obj in (p,m,n):
        obj.finish()


def slabs():
    # Horizontal flashings close the joint at each neighbour's own roof
    # height. The tall parapet and slab stay strictly inside the T.
    seal = Part(5,'Encuentros del ala oeste y la franja alta')
    lip = inset(SHAFT,.135)
    for i,(a,b) in edges(SHAFT):
        h = SECOND if i==7 else WEST
        seal.face('Cinc',(*a,h),(*b,h),(*lip[(i+1)%8],h),(*lip[i],h))
    seal.finish()
    # The two rear volumes have independent spandrels, including their returns.
    for tower,loop,levels,col in ((True,SHAFT,D['levels'],5),(False,WING,D['podiumLevels'],4)):
        p = Part(col,'Placas y antepechos '+('de oficinas' if tower else 'del ala oeste'))
        glass = inset(loop,.49)
        nose = inset(loop,.135)
        for i in range(levels):
            h = FIRST+i*PITCH
            z = SILL if not i else h-PITCH
            rim = nose
            if i == levels-1:
                rim = inset(loop,.01) if tower else loop
            belt(p,'Pacífico' if tower else 'Umbría',glass,z,h-.48)
            ledge(p,'Basalto',rim,glass,h-.48,True)
            belt(p,'Granito',rim,h-.48,h-.37)
            belt(p,'Nácar',rim,h-.37,h)
            if i == levels-1:
                cap(p,'Azotea',rim,h)
            else:
                ledge(p,'Granito',rim,glass,h)
        p.finish()


def offices():
    p = Part(6,'Pilastras y parteluces de la T')
    m = Part(6,'Mid Bandas de sombra y aletas verticales')
    n = Part(6,'Near Bastidores, vierteaguas y paños de oficina')
    # Paired light piers mark the ends of each elevation.
    for i,e in enumerate(bays(SHAFT)):
        count = (4,2,2,2,2,2,4,6)[i]
        a,b = .58,e.w-.58
        for s in (a,b):
            e.post(p,'Lino',s-.18,s+.18,.038,.5,SILL,ROOF-.48,'Granito')
            e.post(m,'Cal',s-.092,s+.092,.017,.042,FIRST,ROOF-.48,'Lino')
        # Recessed soffit shade, projecting head and narrow drip edge.
        for floor in range(1,D['levels']):
            z = FIRST+(floor-1)*PITCH
            top = z+PITCH-.48
            e.panel(p,'Umbría',a,b,.434,top-.21,top)
            e.post(m,'Peltre',a,b,.34,.49,z+.47,z+.55,'Cinc',caps=True)
            e.post(m,'Lino',a,b,.103,.45,top-.42,top-.35,'Humo',caps=True)
            e.panel(n,'Aluminio',a,b,.085,top-.404,top-.37)
        for j in range(count):
            l,r = a+j*(b-a)/count,a+(j+1)*(b-a)/count
            if j:
                size = .14 if i==7 and j in (2,4) else .093
                e.post(p,'Lino',l-size,l+size,.042,.49,SILL,ROOF-.48,'Granito')
                e.panel(m,'Cal',l-.038,l+.038,.02,FIRST,ROOF-.48)
            # Two intermediate metal blades per bay, one retained at district scale.
            for k in (1,2):
                s = l+(r-l)*k/3
                e.post(p if k==1 else m,'Cinc',s-.033,s+.033,.225,.49,SILL,ROOF-.48,'Peltre')
            for floor in range(1,D['levels']):
                z = FIRST+(floor-1)*PITCH
                top = z+PITCH-.48
                # Pale horizontal caps against a recessed opaque blue apron.
                e.panel(m,'Umbría',l,r,.452,z,z+.51)
                e.panel(n,'Aluminio',l,r,.315,z+.5,z+.535)
                for k in range(3):
                    u,v = l+(r-l)*k/3,l+(r-l)*(k+1)/3
                    tone = ('Estuario','Cobalto','Estuario','Pacífico','Cobalto','Brisa')
                    color = tone[(j*3+i+floor//3+k)%len(tone)]
                    e.panel(n,color,u,v,.464,z+.55,top-.42)
                    s = (u+v)/2
                    e.post(n,'Cinc',s-.021,s+.021,.398,.47,z+.55,top-.42,'Peltre')
                    e.panel(n,'Cobalto',u,v,.461,top-.35,top)
    for obj in (p,m,n):
        obj.finish()


def west():
    p = Part(4,'Celosías y machones de la calle lateral')
    m = Part(4,'Mid Lamas profundas y cabezales')
    n = Part(4,'Near Pliegues de celosía y divisiones de cristal')
    for i,e in enumerate(bays(WING)):
        if i<7:
            continue
        a,b = .55,e.w-.55
        count = max(1,round((b-a)/3.75))
        for j in range(count+1):
            s = a+(b-a)*j/count
            e.post(p,'Lino',s-.14,s+.14,.035,.49,SILL,WEST-.48,'Granito')
            e.post(m,'Nácar',s-.065,s+.065,.017,.04,FIRST,WEST-.48)
            if j<count:
                x = s+(b-a)/count/2
                e.post(m,'Cinc',x-.042,x+.042,.215,.49,SILL,WEST-.48)
                for sign in (-1,1):
                    t = x+sign*(b-a)/count/4
                    e.post(n,'Peltre',t-.025,t+.025,.37,.49,SILL,FIRST-.48)
        e.panel(p,'Estuario',a,b,.455,SILL+.28,FIRST-.48)
        e.post(m,'Granito',a,b,.21,.49,SILL,SILL+.28,caps=True)
        e.post(n,'Cinc',a,b,.29,.49,2.91,2.98,caps=True)
        for k in range(3):
            z = FIRST+k*PITCH
            for j in range(12):
                y = z+.13+j*.221
                obj = (p,n,m,n)[j%4]
                e.panel(obj,'Lino' if j%4==0 else 'Cinc',a,b,.17,y,y+.104,.056)
                e.panel(obj,'Peltre',a,b,.226,y+.104,y+.148,.202)
            for j in range(count):
                x = a+(b-a)*(j+.5)/count
                e.post(n,'Aluminio',x-.035,x+.035,.085,.265,z,z+PITCH-.48)
    for obj in (p,m,n):
        obj.finish()


def plant():
    p = Part(7,'Pretil, casetón y recintos de ventilación')
    m = Part(7,'Mid Ventilación protegida y coronamientos')
    n = Part(7,'Near Rejillas y aros de los extractores')
    outside,inside = inset(SHAFT,.06),inset(SHAFT,.27)
    belt(p,'Nácar',outside,ROOF,ROOF+.68)
    belt(p,'Humo',inside[::-1],ROOF,ROOF+.68)
    ledge(p,'Cal',outside,inside,ROOF+.68)
    f = bays(SHAFT)[7]
    c = f.w/2
    f.post(p,'Granito',c-3.25,c+3.25,8.6,15.4,ROOF,TOP-.16,caps=True)
    f.post(p,'Nácar',c-3.39,c+3.39,8.48,15.52,TOP-.16,TOP,caps=True)
    for j in range(7):
        y = ROOF+.19+j*.147
        f.post(m,'Peltre',c-2.8,c+2.8,8.47,8.61,y,y+.078,caps=True)
    from math import cos,sin,tau
    for k in range(4):
        s = c+(k-1.5)*3.85
        f.post(p,'Humo',s-1.35,s+1.35,3.3,5.9,ROOF,ROOF+.85,caps=True)
        for j in range(5):
            y = ROOF+.12+j*.136
            f.post(m,'Aluminio',s-1.21,s+1.21,3.22,3.31,y,y+.058,caps=True)
        def circle(r):
            return [f.xy(s+r*cos(j*tau/20),4.6+r*sin(j*tau/20)) for j in range(20)]
        belt(n,'Cinc',circle(1),ROOF+.85,ROOF+1)
        ledge(n,'Aluminio',circle(1),circle(.88),ROOF+1)
        cap(n,'Basalto',circle(.88),ROOF+1)
        for j in range(-5,6):
            length = (.87**2-(.15*j)**2)**.5
            f.post(n,'Cinc',s-length,s+length,4.58+j*.15,4.62+j*.15,ROOF+1,ROOF+1.055,caps=True)
    for obj in (p,m,n):
        obj.finish()


def audit(triangles):
    counts,bounds = [],[]
    for tier in range(3):
        rows = [t for t in triangles if t[3]<=tier]
        counts.append(len(rows))
        coords = {p for pts,*_ in rows for p in pts}
        bounds.append([(min(axis),max(axis)) for axis in zip(*coords)])
        assert {t[1] for t in rows} == set(kit.GROUPS)
        assert all(len({tuple(round(c*100) for c in pt) for pt in pts})==3 for pts,*_ in rows)
    print('Triangles',counts)
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2]==(0,TOP)
    assert counts[0]<counts[1]<counts[2]
    assert all(n<=b for n,b in zip(counts,[5500,11000,23000]))
    for n,h in ((4,-1),(3,FIRST+.001),(2,SECOND+.001),(1,WEST+.001)):
        footprint = sh.union_all([Polygon(r) for r in PARTS[:n]])
        domain = footprint.buffer(-.008 if n==1 else .000004)
        sh.prepare(domain)
        xy = [[p[:2] for p in pts] for pts,*_ in triangles if max(p[2] for p in pts)>h]
        shapes = sh.convex_hull(sh.multipoints(xy))
        bad = shapes[~sh.covers(domain,shapes)]
        assert not len(bad),(len(bad),bad[0])
    a,b,c,d = Polygon(LOT).bounds
    return dict(id=P['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(q,4) for q in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT / 'mundial.blend'
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = P['title'],0,PALETTE
    kit.CREDIT = ' '.join((P['credit'],P['terrain']['credit'],P['terrain']['disclaimer'],
                           P['originalDetails'],'See mundial.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w386567270 and four parts | heights, facade and entrance estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Balboa XZ ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP*.45),77
                view.view_rotation = Vector((-.96,.24,-.16)).to_track_quat('-Z','Y')
    foundation()
    portal()
    frontage(OUTER,False)
    frontage(INNER,True)
    active()
    slabs()
    offices()
    west()
    plant()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris)==placement
    kit.export(tris)
    print('PLACEMENT',json.dumps(placement))


if __name__=='__main__':
    build()
