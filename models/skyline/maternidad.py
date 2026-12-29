'''Hospital Maternidad · C1 · .venv-blender/bin/python -B models/skyline/maternidad.py

© OpenStreetMap contributors ODbL-1.0. See maternidad.plan.json for
terrain notices and estimates. CC0 1.0 for original details only.
'''
import json
from math import dist
from os import getenv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def active():
    local = HERE.parents[1] / '.cache/PAUSE'
    for path in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if path.exists() or path.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from point import Part, wall
import shapely as sh

P = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = P['base']
D = P['design']
E = D['entrance']
GROUND, F, DECK = D['groundM'], D['foundationDepthM'], D['podiumHeightM']
PITCH, ROOF, TOP = D['pitchM'], D['roofSlabM'], D['heightM']
COUNT = D['levels'] - D['podiumLevels']
assert DECK + COUNT*PITCH == ROOF
OUT = [(round(x-X, 4), round(Z-z, 4)) for x,z in P['features'][P['baseFeature']]['p'][:-1]]
assert sh.Polygon(OUT).exterior.is_ccw

LABELS = ('Zócalo y umbral', 'Portal de Calle 35 Este', 'Galería de planta baja',
          'Losas y marcos', 'Galerías y parasoles', 'Escalera de ladrillo', 'Azotea')
FINISH = {
    'Cal': ('Paint','f0f5f3'), 'Hielo': ('Concrete','d7e3e6'),
    'Sombra': ('Concrete','81979f'), 'Pizarra': ('Concrete','556674'),
    'Terrazo': ('Concrete','e1d6bd'), 'Cubierta': ('Concrete','b5c1c3'),
    'Ladrillo': ('Paint','b34e39'), 'Canto': ('Paint','db7550'),
    'Óxido': ('Paint','84372f'), 'Laguna': ('Metal','087983'),
    'Agua': ('Metal','31aca9'), 'Fondo': ('Metal','134956'),
    'Aluminio': ('Metal','adbec1'), 'Marfil': ('Metal','f3e4c8'),
    'Antracita': ('Metal','263b49'), 'Profundo': ('Glass','193643'),
    'Azul': ('Glass','376075'), 'Cielo': ('Glass','7294a2'),
    'Mar': ('Glass','477889'), 'Nube': ('Glass','93b2bc'),
}


def pairs(loop):
    return zip(loop, loop[1:]+loop[:1])


class Bay:
    # Along the original way, then inward. Positive local Y points north.
    def __init__(self, a, b):
        self.a, self.length = a, dist(a,b)
        self.u,self.v = [(q-p)/self.length for p,q in zip(a,b)]

    def pt(self, s, d):
        return self.a[0]+self.u*s-self.v*d, self.a[1]+self.v*s+self.u*d

    def along(self, q):
        return (q[0]-self.a[0])*self.u+(q[1]-self.a[1])*self.v

    def panel(self, p, mat, a,b,d,lo,hi):
        wall(p,mat,self.pt(a,d),self.pt(b,d),lo,hi)

    def rib(self, p, mat, a,b,d,k,lo,hi, cap=None):
        assert a<b and d<k and lo<hi
        q = [self.pt(s,t) for s,t in ((a,d),(b,d),(b,k),(a,k))]
        if cap:
            p.prism(mat,q,lo,hi,cap)
        else:
            # Joined to a backing wall and the slabs above and below.
            for i in (3,0,1):
                wall(p,mat,q[i],q[i+1 if i<3 else 0],lo,hi)

    def shade(self, p, a,b,d,z,depth,mat):
        # Folded aluminium sun blade with sloping top and visible nose.
        l,r = self.pt(a,d),self.pt(b,d)
        x,y = self.pt(a,d+depth),self.pt(b,d+depth)
        wall(p,mat,l,r,z,z+.085)
        p.face('Agua',(*l,z+.085),(*r,z+.085),(*y,z+.17),(*x,z+.17))
        p.face('Fondo',(*r,z),(*l,z),(*x,z+.085),(*y,z+.085))
        p.face(mat,(*x,z+.085),(*l,z),(*l,z+.085),(*x,z+.17))
        p.face(mat,(*r,z),(*y,z+.085),(*y,z+.17),(*r,z+.085))


SIDES = [Bay(a,b) for a,b in pairs(OUT)]


def inset(d):
    q = []
    for i,e in enumerate(SIDES):
        last = SIDES[i-1]
        s = d*(e.u*last.v-e.v*last.u)/(1+e.u*last.u+e.v*last.v)
        q.append(e.pt(-s,d))
    assert sh.Polygon(OUT).contains(sh.Polygon(q))
    return q


def lid(p, mat, loop, h, down=False):
    for t in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        pts = list(t.exterior.coords)[:-1]
        if t.exterior.is_ccw == down:
            pts.reverse()
        p.face(mat,*[(*q,h) for q in pts])


def belt(p, mat, loop, lo,hi):
    for a,b in pairs(loop):
        wall(p,mat,a,b,lo,hi)


def ledge(p, mat, outer, inner, h, down=False):
    for (a,b),(c,d) in zip(pairs(outer),pairs(inner)):
        p.face(mat,*[(*q,h) for q in ((c,d,b,a) if down else (a,b,d,c))])


FRONT = SIDES[E['edge']]
S,W = E['alongM'],E['widthM']/2
A,B = S-W,S+W
RUN,DOOR = E['rampLengthM'],E['doorDepthM']
assert dist(FRONT.pt(S,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-7
assert dist((-FRONT.v,-FRONT.u),E['inwardXZ']) < 1e-9
assert abs(GROUND+F-E['landingM']) < 1e-7
GLASS = inset(.92)
EDGE = inset(.035)


def base():
    p = Part(1,'Plinto continuo y rampa de terrazo')
    f = FRONT
    a,b,c,d = [f.pt(s,t) for s,t in ((A,0),(B,0),(B,RUN),(A,RUN))]
    lid(p,'Pizarra',OUT,0,True)
    for i,(x,y) in enumerate(pairs(OUT)):
        if i != 3:
            wall(p,'Pizarra',x,y,0,F)
    wall(p,'Pizarra',OUT[3],a,0,F)
    wall(p,'Pizarra',b,OUT[4],0,F)
    # One continuous top behind the ramp, including under and beyond the doors.
    lid(p,'Terrazo',OUT[:4]+[a,d,c,b]+OUT[4:],F)
    samples = P['terrain']['apronXZHeightM']
    h,k = [round(samples[i][2]-GROUND+.009,5) for i in (0,2)]
    assert 0 < F-max(h,k) and F-min(h,k) < RUN*.05
    p.face('Pizarra',(*a,0),(*b,0),(*b,k),(*a,h))
    p.face('Terrazo',(*a,h),(*b,k),(*c,F))
    p.face('Terrazo',(*a,h),(*c,F),(*d,F))
    p.face('Sombra',(*a,h),(*d,F),(*a,F))
    p.face('Sombra',(*b,k),(*b,F),(*c,F))
    p.finish()


def portal():
    p = Part(2,'Embocadura y puertas retranqueadas')
    m = Part(2,'Mid Carpintería y dintel')
    n = Part(2,'Near Sofito de perfiles y juntas')
    e,h = FRONT,DECK-.32
    wall(p,'Hielo',e.pt(A,.92),e.pt(A,DOOR),F,h)
    wall(p,'Hielo',e.pt(B,DOOR),e.pt(B,.92),F,h)
    e.panel(p,'Mar',A,B,DOOR,F,F+2.52)
    e.panel(p,'Profundo',A,B,DOOR,F+2.52,h)
    e.rib(p,'Laguna',A-.32,B+.32,.055,.94,h-.63,h,'Agua')
    e.rib(p,'Fondo',A,B,.94,DOOR,h-.51,h,'Laguna')
    for s in (A-.15,B+.15):
        e.rib(p,'Cal',s-.15,s+.15,.1,.92,F,h-.63)
        e.panel(m,'Agua',s-.08,s+.08,.085,F+.15,h-.66)
    for s in (A+.05,S-1.18,S+1.18,B-.05):
        e.rib(p,'Marfil',s-.05,s+.05,DOOR-.1,DOOR,F,h-.51)
    e.rib(m,'Aluminio',A,B,DOOR-.13,DOOR,F+2.46,F+2.56,'Marfil')
    e.panel(m,'Antracita',S-.024,S+.024,DOOR-.02,F+.01,F+2.46)
    for j in range(14):
        x = A+.08+.32*j
        e.rib(n,'Agua',x,x+.045,1,DOOR-.15,h-.57,h-.51,'Laguna')
    for s in (S-.14,S+.14):
        e.rib(n,'Marfil',s-.02,s+.02,DOOR-.14,DOOR,F+.84,F+1.45,'Marfil')
    for part in (p,m,n):
        part.finish()

def lobby():
    p = Part(3,'Pórticos y celosías bajas')
    m = Part(3,'Mid Traviesas y estribos de sombra')
    n = Part(3,'Near Vidrios y palas de ventilación')
    h = DECK-.32
    for i,e in enumerate(SIDES):
        a,b = e.along(GLASS[i]),e.along(GLASS[(i+1)%6])
        spans = [(a,A),(B,b)] if i==3 else [(a,b)]
        for l,r in spans:
            e.panel(p,'Profundo',l,r,.92,F,h)
            e.panel(p,'Azul',l,r,.91,F+.36,h-.65)
            e.panel(m,'Aluminio',l,r,.89,h-.72,h-.65)
        start = B+.45 if i==3 else 1.15
        end = e.length-1.15
        count = max(1,round((end-start)/4.75))
        span = (end-start)/count
        for j in range(count+1):
            s = start+j*span
            e.rib(p,'Hielo',s-.17,s+.17,.16,.92,F,h)
            e.panel(m,'Cal',s-.14,s+.14,.15,F+.23,h)
            if j==count:
                break
            l,r = s+.19,s+span-.19
            if i in (1,5) or (i!=2 and j%3==1):
                for k in range(4):
                    e.shade(p,l,r,.32,F+.48+.68*k,.46,'Laguna')
                    e.shade(n,l,r,.32,F+.82+.68*k,.46,'Laguna')
                for u in (l,r-.06):
                    e.rib(m,'Fondo',u,u+.06,.7,.91,F,h)
            else:
                for k in range(1,4):
                    u = l+(r-l)*k/4
                    e.rib(m if k==2 else n,'Aluminio',u-.03,u+.03,.82,.91,F,h)
                e.panel(n,'Mar',l+.03,l+(r-l)*.25-.04,.9,F+.42,h-.75)
    for part in (p,m,n):
        part.finish()


def stair():
    # Deep brick cheeks frame paired half-flight slots on short side 1.
    p = Part(6,'Caja de escalera y ventanas corridas')
    m = Part(6,'Mid Retornos de ladrillo')
    n = Part(6,'Near Jambas y vierteaguas')
    e = SIDES[1]
    for a,b in ((1.18,1.96),(5.85,6.34)):
        e.rib(p,'Ladrillo',a,b,.09,.92,DECK,ROOF-.28)
        e.panel(m,'Canto',a,a+.09,.075,DECK,ROOF-.28)
    for j in range(COUNT):
        z = DECK+PITCH*j
        h = z+PITCH-.28
        for k in range(2):
            lo = z+.6+1.48*k
            hi = lo+.39
            e.panel(p,'Profundo',1.96,5.85,.47,lo,hi)
            e.rib(p,'Ladrillo',1.96,5.85,.13,.5,z if k==0 else z+.99,lo,'Óxido')
            e.rib(m,'Canto',1.96,5.85,.11,.45,lo-.09,lo,'Canto')
            for x in (3.23,4.54):
                e.rib(n,'Antracita',x,x+.055,.35,.47,lo,hi)
        e.rib(p,'Ladrillo',1.96,5.85,.13,.5,hi,h,'Óxido')
    for part in (p,m,n):
        part.finish()


def galleries():
    p = Part(4,'Cantos continuos y marcos de hormigón')
    g = Part(5,'Galerías en sombra y viseras alternas')
    m = Part(5,'Mid Segunda hilera y montantes principales')
    n = Part(5,'Near Palas bajas y paños de vidrio')
    trim = Part(4,'Near Juntas y perfiles de antepecho')
    for j in range(COUNT+1):
        z = DECK+PITCH*j
        bottom = z-(.32 if not j else .28)
        belt(p,'Cal',EDGE,bottom,z)
        if not j:
            lid(p,'Sombra',EDGE,bottom,True)
        else:
            ledge(p,'Sombra',EDGE,GLASS,bottom,True)
        if j==COUNT:
            lid(p,'Cubierta',EDGE,z)
            break
        ledge(p,'Hielo',EDGE,GLASS,z)
        h = z+PITCH-.28
        for i,e in enumerate(SIDES):
            a,b = e.along(GLASS[i]),e.along(GLASS[(i+1)%6])
            e.panel(g,'Azul' if (i+j//2)%2 else 'Mar',a,b,.92,z,h)
            e.panel(g,'Hielo',a,b,.86,z,z+.64)
            e.panel(g,'Profundo',a,b,.89,h-.38,h)
            start = (1.12,6.55,.44,.33,1.1,1.1)[i]
            end = e.length-(.36 if i==2 else 1.12)
            count = (7,3,1,2,7,6)[i]
            step = (end-start)/count
            for k in range(count+1):
                s = start+step*k
                e.rib(p,'Cal',s-.1,s+.1,.14,.92,z,h)
                if k==count:
                    break
                l,r = s+.11,s+step-.11
                # A two-storey shift in the shade banks leaves longer open views.
                screened = (i==3 and k==j//2%2) or (i!=3 and (k+i+j//2)%3==0)
                e.panel(g,'Fondo' if screened else 'Sombra',l,r,.84,z+.64,z+.76)
                if screened:
                    e.shade(g,l,r,.18,z+2.27,.59,'Laguna')
                    e.shade(m,l,r,.18,z+1.85,.59,'Laguna')
                    e.shade(n,l,r,.18,z+1.43,.59,'Laguna')
                    e.shade(n,l,r,.18,z+1.01,.59,'Laguna')
                else:
                    e.panel(m,'Aluminio',l,r,.8,z+2.24,z+2.3)
                for t in (1,2,3):
                    u = l+(r-l)*t/4
                    e.rib(m if t==2 else n,'Aluminio',u-.027,u+.027,.79,.92,z+.76,h)
                x = l+(r-l)*((k+j)%4)/4
                e.panel(n,('Cielo','Nube','Azul')[(i+k+j)%3],
                        x+.035,x+(r-l)/4-.035,.9,z+.79,h-.4)
                e.panel(trim,'Cal',l,r,.82,z+.56,z+.62)
                if screened:
                    for x in (l+.02,r-.08):
                        e.rib(trim,'Fondo',x,x+.06,.62,.8,z+.76,h)
    for part in (p,g,m,n,trim):
        part.finish()


def roof():
    p = Part(7,'Pretil y núcleo longitudinal')
    m = Part(7,'Mid Ventilación y albardilla')
    n = Part(7,'Near Rejillas de cubierta')
    h = ROOF+D['parapetM']
    inner = inset(.37)
    belt(p,'Hielo',EDGE,ROOF,h)
    belt(p,'Sombra',inner[::-1],ROOF,h)
    ledge(p,'Cal',EDGE,inner,h)
    belt(m,'Cal',inset(.022),h-.16,h)
    e = SIDES[0]
    e.rib(p,'Pizarra',9,29,12,17,ROOF,ROOF+.29,'Sombra')
    e.rib(p,'Hielo',9.2,28.8,12.2,16.8,ROOF+.29,TOP-.18,'Cal')
    e.rib(p,'Cal',8.95,29.05,12,17,TOP-.18,TOP,'Cubierta')
    for j in range(4):
        s = 10+j*4.6
        e.panel(p,'Fondo',s,s+3.45,12.18,ROOF+.53,TOP-.42)
        for k in range(6):
            z = ROOF+.57+.22*k
            e.shade(m if k%2 else n,s,s+3.45,11.94,z,.2,'Aluminio')
        e.rib(p,'Sombra',s,s+2.7,18,19.9,ROOF,ROOF+.87,'Hielo')
        e.rib(m,'Antracita',s+.21,s+2.49,18.2,19.7,ROOF+.87,ROOF+.95,'Fondo')
        for k in range(10):
            u = s+.27+.22*k
            e.rib(n,'Aluminio',u,u+.06,18.23,19.67,ROOF+.95,ROOF+1.01,'Aluminio')
    for part in (p,m,n):
        part.finish()

def audit(rows):
    lot = sh.Polygon(OUT)
    mask = lot.buffer(.000005)
    sh.prepare(mask)
    hulls = sh.convex_hull(sh.multipoints([[v[:2] for v in pts] for pts,*_ in rows]))
    bad = hulls[~sh.covers(mask,hulls)]
    assert not len(bad), (len(bad),bad[0])
    counts,boxes = [],[]
    for level in range(3):
        tier = [r for r in rows if r[3]<=level]
        counts.append(len(tier))
        assert {r[1] for r in tier} == set(kit.GROUPS)
        boxes.append([(min(c),max(c)) for c in zip(*(v for pts,*_ in tier for v in pts))])
        assert all(len({tuple(round(c*100) for c in v) for v in pts})==3 for pts,*_ in tier)
    assert boxes[0]==boxes[1]==boxes[2] and boxes[0][2]==(0,TOP)
    assert counts[0]<counts[1]<counts[2] and all(a<=b for a,b in zip(counts,(5500,11000,23000))),counts
    a,b,c,d = lot.bounds
    return dict(id=P['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=F,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = HERE / (P['id']+'.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = P['title'],0,FINISH
    kit.CREDIT = ' '.join((P['credit'],P['terrain']['credit'],P['terrain']['disclaimer'],
                           P['originalDetails'],'See maternidad.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w146800483 v4 | 9 levels total, flat roof | heights and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 35 Este XZ ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(LABELS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),76
                view.view_rotation = Vector((-.19,-.98,-.07)).to_track_quat('-Z','Y')
    for assemble in (base,portal,lobby,galleries,stair,roof):
        active()
        assemble()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    rows = list(kit.geometry())
    assert audit(rows)==placement
    kit.export(rows)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
