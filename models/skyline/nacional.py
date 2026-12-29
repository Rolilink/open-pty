"""Hospital Nacional · C1 · .venv-blender/bin/python -B models/skyline/nacional.py

© OpenStreetMap contributors ODbL-1.0. See nacional.plan.json for source
revisions, adjusted DSM samples and notices. Estimated original details CC0 1.0.
"""
import json
from math import cos, dist, sin, tau
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for path in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if path.is_symlink() or path.exists():
            raise SystemExit('Paused')


active()
import point as kit
from point import Part, wall, edges
import shapely as sh

P = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
D = P['design']
E = D['entrance']
X, Z = P['base']
GROUND, BASE = D['groundM'], D['foundationDepthM']
FIRST, PITCH = D['podiumHeightM'], D['pitchM']
ROOF, TOP = D['roofSlabM'], D['heightM']
PORTAL, WALK = E['widthM']/2, E['walkWidthM']/2
DOOR, RUN = E['doorDepthM'], E['rampLengthM']
START = round(E['startM']-GROUND, 6)
assert abs(BASE+GROUND-E['landingM']) < 1e-6
assert abs(FIRST + (D['levels']-1)*PITCH - ROOF) < 1e-6

NAMES = ('Zócalo y acceso', 'Pórtico de Cuba', 'Fachadas de estuco',
         'Ventanas pareadas', 'Pilastras de coral', 'Marquesina', 'Azotea')
COLORS = {
    'Zócalo': ('Concrete','97877a'), 'Junta': ('Concrete','72655e'),
    'Caliza': ('Concrete','d8cabb'), 'Loseta': ('Concrete','c8b8aa'),
    'Estuco': ('Paint','c6b2a1'), 'Marfil': ('Paint','f6f0e3'),
    'Sal': ('Paint','fffcf5'), 'Coral': ('Paint','d9775e'),
    'Terracota': ('Paint','984737'), 'Umbría': ('Paint','87786e'),
    'Cielo': ('Glass','354b5d'), 'Tinta': ('Glass','1e2e3a'),
    'Humo': ('Glass','2b3c4a'), 'Vestíbulo': ('Glass','142733'),
    'Zinc': ('Metal','c2cbd0'), 'Acero': ('Metal','69777d'),
    'Grafito': ('Metal','414d53'), 'Plata': ('Metal','e3e7e5'),
    'Cubierta': ('Concrete','b0a99f'),
}
ring = P['features'][P['outerFeature']]['p']
LOT = [(round(x-X,4), round(Z-z,4)) for x,z in ring[:-1]]
assert ring[0] == ring[-1] and not sh.Polygon(LOT).exterior.is_ccw


class Face:
    """Centred facade frame. Reverse each mapped edge for outward winding."""
    def __init__(self, a, b):
        self.x, self.y = [(i+j)/2 for i,j in zip(a,b)]
        self.length = dist(a,b)
        self.u, self.v = [(i-j)/self.length for i,j in zip(a,b)]

    def xy(self, s, d):
        return self.x+s*self.u-d*self.v, self.y+s*self.v+d*self.u

    def quad(self,p,c,*pts):
        p.face(c,*[(*self.xy(s,d),z) for s,d,z in pts])

    def panel(self,p,c,l,r,d,z,h):
        wall(p,c,self.xy(l,d),self.xy(r,d),z,h)

    def deck(self,p,c,l,r,d,b,z,down=False):
        q = [(l,d,z),(r,d,z),(r,b,z),(l,b,z)]
        self.quad(p,c,*(q[::-1] if down else q))

    def block(self,p,c,l,r,d,b,z,h):
        assert l<r and d<b and z<h
        p.prism(c,[self.xy(s,t) for s,t in ((l,d),(r,d),(r,b),(l,b))],z,h)

    def ends(self,p,c,l,r,d,b,z,h):
        wall(p,c,self.xy(l,b),self.xy(l,d),z,h)
        wall(p,c,self.xy(r,d),self.xy(r,b),z,h)


FACES = [Face(a,b) for _,(a,b) in edges(LOT)]
F = FACES[1]
assert dist(F.xy(0,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-6
assert dist((-F.v,-F.u),E['inwardXZ']) < 1e-7


def inset(d):
    loop = []
    for i,(x,y) in enumerate(LOT):
        a,b = FACES[i-1],FACES[i]
        k = d/(1+a.u*b.u+a.v*b.v)
        loop.append((x-k*(a.v+b.v),y+k*(a.u+b.u)))
    return loop


def cap(p,c,loop,z,down=False):
    for tri in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        q = list(tri.exterior.coords)[:-1]
        p.face(c,*[(*a,z) for a in (q[::-1] if tri.exterior.is_ccw == down else q)])


def course(p,c,d,z,h):
    for _,(a,b) in edges(inset(d)):
        wall(p,c,b,a,z,h)


def ledge(p,c,outer,inner,z,down=False):
    a,b = inset(outer),inset(inner)
    for i in range(len(a)):
        q = [a[i],a[i-1],b[i-1],b[i]]
        p.face(c,*[(*v,z) for v in (q[::-1] if down else q)])


def opening(loop,front,back):
    return loop[:2]+[F.xy(s,d) for s,d in ((PORTAL,front),(PORTAL,back),
                                           (-PORTAL,back),(-PORTAL,front))]+loop[2:]


def plinth():
    p = Part(1,'Basamento continuo con umbral retranqueado')
    cap(p,'Zócalo',LOT,0,True)
    for i,(a,b) in edges(LOT):
        if i == 1:
            wall(p,'Zócalo',b,F.xy(-PORTAL,0),0,BASE)
            wall(p,'Zócalo',F.xy(PORTAL,0),a,0,BASE)
        elif i in (0,2):
            # Recess the long downhill returns between solid corner piers.
            f = FACES[i]
            l,r = 1-f.length/2,f.length/2-1
            wall(p,'Zócalo',b,f.xy(l,0),0,BASE)
            wall(p,'Zócalo',f.xy(r,0),a,0,BASE)
            z = 0
            for h in (.77,1.54,2.31,3.08):
                f.panel(p,'Zócalo',l,r,0,z,h)
                f.deck(p,'Caliza',l,r,0,.085,h)
                f.panel(p,'Junta',l,r,.085,h,h+.065)
                f.deck(p,'Junta',l,r,0,.085,h+.065,True)
                wall(p,'Junta',f.xy(l,0),f.xy(l,.085),h,h+.065)
                wall(p,'Junta',f.xy(r,.085),f.xy(r,0),h,h+.065)
                z = h+.065
            f.panel(p,'Caliza',l,r,0,z,BASE)
        else:
            wall(p,'Zócalo',b,a,0,BASE)
    # The landing continues past the glazing. No seam at the door line.
    cap(p,'Caliza',opening(LOT,0,DOOR+.32),BASE)
    F.panel(p,'Zócalo',-PORTAL,PORTAL,0,0,START)
    F.deck(p,'Caliza',-PORTAL,PORTAL,RUN,DOOR+.32,BASE)
    F.quad(p,'Loseta',(-WALK,0,START),(WALK,0,START),(WALK,RUN,BASE),(-WALK,RUN,BASE))
    step = .68
    for l,r in ((-PORTAL,-WALK),(WALK,PORTAL)):
        F.deck(p,'Loseta',l,r,0,step,START)
        F.panel(p,'Junta',l,r,step,START,BASE)
        F.deck(p,'Caliza',l,r,step,RUN,BASE)
    wall(p,'Zócalo',F.xy(-PORTAL,0),F.xy(-PORTAL,step),START,BASE)
    wall(p,'Zócalo',F.xy(PORTAL,step),F.xy(PORTAL,0),START,BASE)
    for s in (-WALK,WALK):
        at_step = START+(BASE-START)*step/RUN
        q = [(s,0,START),(s,step,START),(s,step,at_step)]
        t = [(s,step,at_step),(s,RUN,BASE),(s,step,BASE)]
        F.quad(p,'Junta',*(q if s>0 else q[::-1]))
        F.quad(p,'Junta',*(t if s<0 else t[::-1]))
    p.finish()
    p = Part(1,'Mid Narices y juntas de loseta')
    for l,r in ((-PORTAL,-WALK),(WALK,PORTAL)):
        F.deck(p,'Acero',l,r,step,step+.065,BASE+.012)
        for i in range(1,6):
            s = l+i*(r-l)/6
            F.deck(p,'Umbría',s-.012,s+.012,step+.07,DOOR-.1,BASE+.01)
    p.finish()


def shell():
    p = Part(3,'Planta baja y bandas entre pisos')
    # A continuous blank party wall faces the neighbouring volume on edge 4.
    for _,(a,b) in edges(opening(inset(.68),.68,DOOR+.10)):
        wall(p,'Caliza',b,a,BASE,FIRST-.39)
    cap(p,'Umbría',inset(.035),FIRST-.39,True)
    course(p,'Marfil',.035,FIRST-.39,FIRST)
    ledge(p,'Sal',.035,.44,FIRST)
    for k in range(3):
        z = FIRST+k*PITCH
        course(p,'Estuco',.44,z,z+PITCH-.38)
        d = (.29,.065,.12)[k]
        lo = z+PITCH-(.32 if k else .17)
        course(p,'Umbría',.44,z+PITCH-.38,lo)
        ledge(p,'Caliza',d,.44,lo,True)
        course(p,'Marfil',d,lo,z+PITCH)
        if k<2:
            ledge(p,'Sal',d,.44,z+PITCH)
    p.finish()
    p = Part(3,'Mid Goterones continuos')
    for k,d in enumerate((.035,.29,.065,.12)):
        z = FIRST+k*PITCH
        course(p,'Caliza',d-.018,z-.082,z-.046)
        ledge(p,'Marfil',d-.018,d,z-.046)
        ledge(p,'Umbría',d-.018,d,z-.082,True)
    p.finish()


def buttress(f,p,s):
    # Triangular solid with a long sloping soffit.
    a,b = s-.16,s+.16
    z,h = FIRST-1.63,FIRST-.39
    side = [(.10,h),(.68,h),(.68,z)]
    f.quad(p,'Marfil',(a,.68,z),(b,.68,z),(b,.10,h),(a,.10,h))
    for x,points in ((a,side),(b,side[::-1])):
        f.quad(p,'Caliza',*((x,d,t) for d,t in points))


def windows(f,label,centres,k):
    low = k<0
    p = Part(4,label)
    m = Part(4,'Mid '+label)
    n = Part(4,'Near '+label)
    d = .68 if low else .44
    z = BASE+1.18 if low else FIRST+k*PITCH+.78
    h = z+(1.39 if low else 1.79)
    width = .86 if low else 1.035
    for j,s in enumerate(centres):
        l,r = s-width,s+width
        tone = ('Tinta','Humo','Cielo','Humo','Tinta')[(j+2*k)%5]
        # White reveal, two inset panes, projecting head and sill.
        f.panel(p,'Marfil',l,r,d-.04,z,h)
        f.panel(p,tone,l+.10,s-.048,d-.065,z+.10,h-.10)
        f.panel(p,tone,s+.048,r-.10,d-.065,z+.10,h-.10)
        for a,b,t in ((z-.07,z+.07,d-.24),(h-.055,h+.11,d-.32)):
            f.panel(p,'Sal',l-.09,r+.09,t,a,b)
            f.deck(p,'Marfil',l-.09,r+.09,t,d,a,True)
            f.deck(p if a<z else m,'Sal',l-.09,r+.09,t,d,b)
            f.ends(m,'Marfil',l-.09,r+.09,t,d,a,b)
        for x in (l,r-.10):
            f.panel(m,'Sal',x,x+.10,d-.14,z+.07,h-.055)
            f.ends(n,'Marfil',x,x+.10,d-.14,d-.035,z+.07,h-.055)
        f.panel(m,'Sal',s-.042,s+.042,d-.114,z+.07,h-.055)
        f.ends(n,'Marfil',s-.042,s+.042,d-.114,d-.037,z+.07,h-.055)
        for a,b in ((l+.10,s-.048),(s+.048,r-.10)):
            f.panel(n,'Zinc',a,b,d-.094,h-.45,h-.415)
            f.deck(n,'Acero',a,b,d-.096,d-.06,h-.45,True)
            f.panel(n,'Acero',a,b,d-.082,z+.10,z+.13)
            f.panel(n,'Grafito',a,b,d-.084,h-.13,h-.10)
        if low:
            f.panel(m,'Marfil',l-.31,r+.31,d-.024,BASE+.22,FIRST-.57)
            f.panel(n,'Estuco',l-.27,r+.27,d-.046,BASE+.30,z-.15)
            for v in (.45,.58,.71):
                f.panel(n,'Umbría',l-.19,r+.19,d-.061,BASE+v,BASE+v+.025)
    for part in (p,m,n):
        part.finish()


def elevations():
    # Six central pairs, four on each flank. Gentler rhythm on the returns.
    flank = [-24.05,-20.35,-16.65,-12.95]
    centre = [(j-2.5)*3.15 for j in range(6)]
    outer = flank+[-s for s in reversed(flank)]
    for i,centres in enumerate(([3.42*(j-8.5) for j in range(18)],
                                flank+centre+outer[4:],
                                [3.42*(j-8.5) for j in range(18)],[],
                                [3.31*(j-7) for j in range(15)])):
        if not centres:
            continue
        f = FACES[i]
        for k in range(3):
            windows(f,f'Fachada {i} · nivel {k+2}',centres,k)
        if i == 4:
            continue
        windows(f,f'Fachada {i} · nivel 1',outer if i==1 else centres,-1)
        p = Part(3,f'Cartelas de planta baja {i}')
        for s in ([-26,-22.2,-18.5,-14.8,-10.9,-6.15,6.15,10.9,14.8,18.5,22.2,26]
                  if i==1 else [j*3.42 for j in range(-9,10)]):
            buttress(f,p,s)
        p.finish()


def pilasters():
    for i,positions in ((1,[-26.47,-10.47,10.47,26.47]),
                        (0,[-31.46,31.46]),(2,[-31.46,31.46])):
        f = FACES[i]
        p = Part(5,f'Pilastras dobles {i}')
        m = Part(5,f'Mid Molduras escalonadas {i}')
        n = Part(5,f'Near Fondos de coral {i}')
        for s in positions:
            lo,hi = FIRST+.86,ROOF-.32
            # Stop above the fascia and step the corbel out in three stages.
            for j,(w,d) in enumerate(((.41,.28),(.65,.18),(.89,.085))):
                a = FIRST+.14+j*.24
                f.panel(p,'Marfil',s-w,s+w,d,a,a+.24)
                f.ends(p if i==1 else m,'Caliza',s-w,s+w,d,.44,a,a+.24)
                f.deck(p if i==1 else m,'Caliza',s-w,s+w,d,.44,a,True)
            # Split the recesses around the strong upper belt.
            for a,b in ((lo,FIRST+2*PITCH-.32),(FIRST+2*PITCH,hi)):
                f.panel(p,'Marfil',s-.86,s+.86,.174,a,b)
                for x in (s-.389,s+.389):
                    f.panel(p,'Coral',x-.208,x+.208,.145,a+.14,b-.15)
                    f.panel(m,'Terracota',x-.208,x-.152,.12,a+.14,b-.15)
                    f.panel(m,'Terracota',x-.152,x+.208,.12,b-.27,b-.15)
                    for y in (x-.17,x+.17):
                        f.block(n,'Terracota',y-.017,y+.017,.093,.16,a+.14,b-.15)
                for l,r in ((-.86,-.597),(-.181,.181),(.597,.86)):
                    f.panel(p,'Sal',s+l,s+r,.04,a,b)
                    f.ends(m,'Marfil',s+l,s+r,.04,.44,a,b)
                    f.deck(m,'Marfil',s+l,s+r,.04,.18,a,True)
                    f.deck(m,'Marfil',s+l,s+r,.04,.18,b)
                for z in (a,b-.09):
                    f.block(n,'Marfil',s-.88,s+.88,.017,.197,z,z+.09)
        for part in (p,m,n):
            part.finish()


def portico():
    p = Part(2,'Vestíbulo bajo el soportal')
    m = Part(2,'Mid Paños de vidrio y lamas')
    n = Part(2,'Near Montantes y juntas del umbral')
    F.panel(p,'Grafito',-PORTAL,PORTAL,DOOR+.075,BASE,FIRST-.39)
    F.panel(p,'Vestíbulo',-4.62,4.62,DOOR,BASE,BASE+2.99)
    for j in range(-3,4):
        x = j*1.51
        F.block(p,'Zinc',x-.044,x+.044,DOOR-.065,DOOR+.04,BASE,BASE+3.01)
        if j<3:
            F.panel(m,'Humo',x+.06,x+1.45,DOOR-.018,BASE+2.39,BASE+2.93)
            F.panel(n,'Acero',x+.06,x+1.45,DOOR-.03,BASE+.025,BASE+.14)
    F.block(p,'Plata',-4.62,4.62,DOOR-.105,DOOR+.04,BASE+2.29,BASE+2.38)
    for sign in (-1,1):
        x = sign*4.84
        F.block(p,'Marfil',x-.19,x+.19,.73,1.22,BASE,FIRST-.39)
        F.block(m,'Caliza',x-.25,x+.25,.66,1.27,BASE+.01,BASE+.31)
        F.block(n,'Plata',sign*.17-.022,sign*.17+.022,DOOR-.147,DOOR-.08,BASE+.82,BASE+1.45)
        a,b = sorted((sign*6.86,sign*9.91))
        F.panel(p,'Grafito',a,b,.61,BASE+.78,FIRST-.92)
        for j in range(13):
            z = BASE+.84+j*.18
            F.panel(m,'Zinc',a,b,.52,z,z+.075)
            F.quad(n,'Acero',(a,.52,z+.075),(b,.52,z+.075),(b,.645,z+.14),(a,.645,z+.14))
        for s in (a,(a+b)/2,b):
            F.block(n,'Marfil',s-.03,s+.03,.48,.68,BASE+.72,FIRST-.85)
    for j in range(6):
        z = BASE+3.06+.10*j
        F.panel(m,'Acero',-4.55,4.55,DOOR-.04,z,z+.042)
    for part in (p,m,n):
        part.finish()


def canopy():
    p = Part(6,'Marquesina a dos aguas')
    m = Part(6,'Mid Cercha y tirantes')
    n = Part(6,'Near Nervios de chapa')
    def ridge(s):
        return BASE+3.53-.072*abs(s)
    def sheet(part,c,l,r,d,b,offset,down=False):
        a,h = ridge(l)+offset,ridge(r)+offset
        q = [(l,d,a),(r,d,h),(r,b,h),(l,b,a)]
        F.quad(part,c,*(q[::-1] if down else q))
    def stripe(part,c,l,r,d,lo,hi):
        a,b = ridge(l),ridge(r)
        F.quad(part,c,(l,d,a+lo),(r,d,b+lo),(r,d,b+hi),(l,d,a+hi))
    for l,r in ((-5.87,0),(0,5.87)):
        sheet(p,'Zinc',l,r,.052,4.93,0)
        sheet(p,'Acero',l,r,.052,4.93,-.11,True)
        stripe(p,'Plata',l,r,.052,-.11,0)
        stripe(p,'Zinc',l,r,.081,-.39,-.33)
        sheet(m,'Acero',l,r,.08,.21,-.39,True)
        for j in range(14):
            a,b = l+j*(r-l)/14,l+(j+1)*(r-l)/14
            x,y = (a,b) if j%2 else (b,a)
            w = .029
            q = [(x-w,.091,ridge(x)-.34),(x+w,.091,ridge(x)-.34),
                 (y+w,.091,ridge(y)-.10),(y-w,.091,ridge(y)-.10)]
            F.quad(p,'Plata',*q)
            for d in (.22,2.31,4.54):
                F.quad(n,'Acero',*((s,d,z) for s,_,z in q))
        for j in range(18):
            x = l+(j+.5)*(r-l)/18
            F.block(n,'Plata',x-.024,x+.024,.05,4.9,ridge(x)-.012,ridge(x)+.034)
    for s in (-5.87,5.87):
        q = [(s,.052,ridge(s)-.11),(s,4.93,ridge(s)-.11),
             (s,4.93,ridge(s)),(s,.052,ridge(s))]
        F.quad(p,'Zinc',*(q if s>0 else q[::-1]))
    for s in (-4.35,-2.18,0,2.18,4.35):
        F.block(p,'Acero',s-.032,s+.032,.145,.22,ridge(s),FIRST-.39)
        for d in (1.55,3.95):
            F.block(m,'Zinc',s-.027,s+.027,d,d+.06,ridge(s),FIRST-.39)
    for part in (p,m,n):
        part.finish()


def roof():
    p = Part(7,'Losa, pretil y albardilla')
    cap(p,'Cubierta',inset(.57),ROOF)
    course(p,'Estuco',.12,ROOF,ROOF+.62)
    for _,(a,b) in edges(inset(.57)):
        wall(p,'Caliza',a,b,ROOF,ROOF+.62)
    for i in (.05,.63):
        for _,(a,b) in edges(inset(i)):
            wall(p,'Marfil',*( (b,a) if i<.5 else (a,b) ),ROOF+.62,ROOF+.86)
    ledge(p,'Sal',.05,.63,ROOF+.86)
    ledge(p,'Caliza',.05,.12,ROOF+.62,True)
    ledge(p,'Caliza',.57,.63,ROOF+.62,True)
    p.finish()
    p = Part(7,'Cajas de ventilación y bancadas')
    m = Part(7,'Mid Tomas de aire y conductos')
    n = Part(7,'Near Rejillas de cubierta')
    for j in (-1,1):
        x = 9*j
        F.block(p,'Caliza',x-4.7,x+4.7,28,33,ROOF,ROOF+.19)
        for s in (x-2.25,x+2.25):
            F.block(p,'Zinc',s-1.81,s+1.81,28.41,32.59,ROOF+.19,TOP-.09)
            F.block(p,'Plata',s-1.85,s+1.85,28.35,32.65,TOP-.09,TOP-.05)
            F.block(p,'Acero',s-1.84,s+1.84,30.45,30.55,TOP-.064,TOP)
            for t in (29.57,31.43):
                # Low raised collars with separate fine grilles.
                def circle(radius):
                    return [F.xy(s+radius*cos(k*tau/20),t+radius*sin(k*tau/20))
                            for k in range(20)]
                rim = circle(.81)
                p.face('Grafito',*((*v,TOP-.024) for v in rim))
                for _,(a,b) in edges(rim):
                    wall(m,'Acero',a,b,TOP-.05,TOP-.024)
                for u in range(-6,7):
                    w = (.76**2-(u*.11)**2)**.5
                    F.deck(n,'Zinc',s-w,s+w,t+u*.11-.016,t+u*.11+.016,TOP)

            F.panel(m,'Grafito',s-1.55,s+1.55,28.37,ROOF+.31,TOP-.21)
            for k in range(5):
                h = ROOF+.37+k*.112
                F.block(n,'Acero',s-1.55,s+1.55,28.32,28.40,h,h+.043)
        F.block(m,'Zinc',x-.62,x+.62,33,39.5,ROOF+.07,ROOF+.63)
        for k in range(5):
            t = 33.6+k*1.27
            F.block(n,'Acero',x-.66,x+.66,t,t+.05,ROOF+.04,ROOF+.67)
    F.block(m,'Zinc',-8.38,8.38,38.25,39.5,ROOF+.07,ROOF+.63)
    for part in (p,m,n):
        part.finish()

def audit(records):
    counts, extents = [], []
    for tier in range(3):
        batch = [r for r in records if r[3]<=tier]
        points = {p for tri,*_ in batch for p in tri}
        extents.append([(min(a),max(a)) for a in zip(*points)])
        counts.append(len(batch))
        assert {r[1] for r in batch} == set(kit.GROUPS)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and extents[0]==extents[1]==extents[2]
    assert all(n<=maxn for n,maxn in zip(counts,(5500,11000,23000)))
    assert extents[0][2][0]==0 and abs(extents[0][2][1]-TOP)<1e-5
    for tri,*_ in records:
        assert len({tuple(round(v*100) for v in a) for a in tri})==3,tri
    domain = sh.Polygon(LOT).buffer(.000005)
    sh.prepare(domain)
    hulls = sh.convex_hull(sh.multipoints([[p[:2] for p in tri] for tri,*_ in records]))
    outside = hulls[~sh.covers(domain,hulls)]
    assert not len(outside),outside[0]
    a,b,c,d = sh.Polygon(ring).bounds
    return dict(id=P['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=BASE,
                bounds=[a,b,c,d],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT / 'nacional.blend'
    kit.GLB = ROOT / 'nacional.glb'
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = P['title'],0,COLORS
    kit.CREDIT = ' '.join((P['credit'],P['terrain']['credit'],P['terrain']['disclaimer'],
                           P['originalDetails'],'See nacional.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM r18042490 v2, w385872848 v7, w1569293684 v1 | 4 levels total | height and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Avenida Cuba approach XZ '+str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,name in enumerate(NAMES,1):
        kit.COLS[i].name = f'{i:02} {name}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (*F.xy(0,1),9),51
                view.view_rotation = Vector((-F.v,F.u,-.085)).to_track_quat('-Z','Y')
    for make in (plinth,shell,elevations,pilasters,portico,canopy,roof):
        active()
        make()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    records = list(kit.geometry())
    assert audit(records)==placement
    kit.export(records)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
