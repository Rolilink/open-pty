"""P.H. Hatillo, C1 · local metres. Run with .venv-blender/bin/python -B.
Plan © OpenStreetMap contributors ODbL-1.0. See hatillo.plan.json for
terrain, evidence limits and notices. Original details only CC0 1.0.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for path in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if path.exists() or path.is_symlink():
            raise SystemExit('Paused')


active()
import shapely as sh
import point as kit
from point import Part, edges, wall, mix

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
GRADE, DECK, TOP = D['groundM'], D['podiumHeightM'], D['heightM']
FIRST, PITCH = D['firstSlabM'], D['pitchM']
E, SLOT = D['entrance'], D['passage']
LAND, DOOR, RUN = round(E['landingM']-GRADE, 3), E['doorDepthM'], E['rampLengthM']
BRIDGE, ROOF = SLOT['topM'], round(TOP-D['roofScreenM'], 3)
assert DECK == FIRST + (D['podiumLevels']-1)*PITCH == SLOT['bottomM']
assert DECK + (D['levels']-D['podiumLevels'])*PITCH == ROOF == BRIDGE+PITCH

NAMES = ('Zócalo escalonado', 'Umbral de Avenida Cuba', 'Galería y patio',
         'Celosías del basamento', 'Alas de oficinas', 'Planta puente', 'Azoteas')
COLORS = {
    'Pórfido': ('Concrete','726760'), 'Adoquín': ('Concrete','bfb3a2'),
    'Patio': ('Concrete','aba399'), 'Azotea': ('Concrete','babdbc'),
    'Visera': ('Paint','f6efda'), 'Lino': ('Paint','edece2'),
    'Marfil': ('Paint','f1e4cd'), 'Piedra': ('Paint','b29886'),
    'Topo': ('Paint','c4afa0'),
    'Tierra': ('Paint','876e62'), 'Niebla': ('Paint','b3bdbe'),
    'Aluminio': ('Metal','becacc'), 'Bronce': ('Metal','a17a53'),
    'Perfil': ('Metal','36424a'), 'Lama': ('Metal','798488'),
    'Umbría': ('Glass','192f39'), 'Tinta': ('Glass','243f50'),
    'Acero': ('Glass','405e6d'), 'Turquesa': ('Glass','35555a'),
    'Cielo': ('Glass','577586')
}


def outline(key):
    p = PLAN['features'][key]['p']
    assert p[0] == p[-1]
    return [(round(x-X, 4), round(Z-z, 4)) for x,z in p[:-1]]


class Edge:
    """Along a directed facade, positive depth points into the building."""
    def __init__(self, a, b):
        self.a, self.b, self.length = a, b, dist(a,b)
        self.u, self.v = ((q-p)/self.length for p,q in zip(a,b))

    def at(self, s, d=0):
        x,y = self.a
        return x+s*self.u-d*self.v, y+s*self.v+d*self.u

    def project(self, p):
        return sum((b-a)*v for a,b,v in zip(self.a,p,(self.u,self.v)))

    def pane(self, p, mat, l, r, d, low, high):
        wall(p,mat,self.at(l,d),self.at(r,d),low,high)

    def rib(self, p, mat, l, r, face, back, low, high, side=None, solid=False):
        assert r>l and back>face and high>low
        q = [self.at(s,t) for s,t in ((l,face),(r,face),(r,back),(l,back))]
        if solid:
            p.prism(mat,q,low,high)
        else:
            for j in (3,0,1):
                wall(p,side if side and j else mat,q[j],q[(j+1)%4],low,high)


def runs(q):
    return [Edge(a,b) for _,(a,b) in edges(q)]


def inset(q, depth):
    # Intersect adjoining parallel lines. Also works on clockwise courtyard edges.
    lines = runs(q)
    result = []
    for i,e in enumerate(lines):
        f = lines[i-1]
        s = depth*(1-e.u*f.u-e.v*f.v)/(e.v*f.u-e.u*f.v)
        result.append(e.at(s,depth))
    assert sh.Polygon(result).is_valid
    return result


def belt(p, mat, q, low, high):
    for _,(a,b) in edges(q):
        wall(p,mat,a,b,low,high)


def rim(p, mat, outer, inner, h, down=False):
    for i,b in enumerate(outer):
        face = [outer[i-1],b,inner[i],inner[i-1]]
        p.face(mat,*[(*q,h) for q in (face[::-1] if down else face)])


def cap(p, mat, q, h, down=False, holes=()):
    domain = sh.Polygon(q,holes)
    assert domain.is_valid
    for t in sh.constrained_delaunay_triangles(domain).geoms:
        pts = list(t.exterior.coords)[:-1]
        p.face(mat,*[(*v,h) for v in (pts[::-1] if t.exterior.is_ccw == down else pts)])


# Start at p1 and walk towards p0 so that the interior is on the left.
raw = outline(PLAN['outerWay'])
LOT = raw[1::-1]+raw[:1:-1]
COURT = outline(PLAN['courtyardWay'])
SHAFT = outline(PLAN['towerFeature'])
for key in ('baseFeature','podiumFeature'):
    (outer,_),(inner,_) = PLAN['features'][PLAN[key]]['members']
    assert sh.Polygon(LOT).equals(sh.Polygon(outline(outer))) and outline(inner)==COURT
assert all(sh.Polygon(q).exterior.is_ccw for q in (LOT,SHAFT))
assert not sh.Polygon(COURT).exterior.is_ccw
OUT, GLASS = inset(LOT,.025), inset(LOT,1.12)
VOID = inset(COURT,.025)
F = Edge(*LOT[:2])
C = F.length/2
L,R = C-E['widthM']/2,C+E['widthM']/2
assert dist(F.at(C),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-6
assert dist((-F.v,-F.u),E['inwardXZ']) < 1e-8


def threshold():
    p = Part(1,'Anillo de cimentación y bisel de piedra')
    cap(p,'Pórfido',OUT,0,True,[VOID])
    # Sloping stone sill follows the sampled corner heights. Split the west
    # face at both jambs to leave the approach completely open.
    heights = [round(s[2]-GRADE+.48,4) for s in PLAN['terrain']['samplesXZHeightM']]
    heights = heights[1::-1]+heights[:1:-1]
    for i,e in enumerate(runs(LOT)):
        j = (i+1)%len(LOT)
        a,b = (OUT[i],GLASS[i],heights[i]),(OUT[j],GLASS[j],heights[j])
        spans = [(a,b)] if i else [(a,(F.at(L,.025),F.at(L,1.12),LAND+.38)),
                                    ((F.at(R,.025),F.at(R,1.12),LAND+.38),b)]
        for (u,w,h),(v,y,k) in spans:
            p.face('Pórfido',(*u,0),(*v,0),(*v,k-.18),(*u,h-.18))
            p.face('Adoquín',(*u,h-.18),(*v,k-.18),(*y,k),(*w,h))
            p.face('Umbría',(*w,h),(*y,k),(*y,FIRST-.48),(*w,FIRST-.48))
    belt(p,'Patio',VOID,0,D['foundationDepthM'])
    p.finish()

    p = Part(2,'Rampa transversal, descansillo y umbral continuo')
    # Split the crossfall into two wings with a narrow central approach.
    apron = PLAN['terrain']['apronXZHeightM']
    start = [round(s[2]-GRADE+.012,3) for s in apron]
    ss = [L,C-.3,C+.3,R]
    hh = [start[0],start[1],start[1],start[2]]
    for l,r,h,k in zip(ss,ss[1:],hh,hh[1:]):
        a,b,c,d = F.at(l,0),F.at(r,0),F.at(r,RUN),F.at(l,RUN)
        p.face('Pórfido',(*a,0),(*b,0),(*b,k),(*a,h))
        p.face('Adoquín',(*a,h),(*b,k),(*c,LAND))
        p.face('Adoquín',(*a,h),(*c,LAND),(*d,LAND))
    cap(p,'Adoquín',[F.at(L,RUN),F.at(R,RUN),F.at(R,DOOR+.18),F.at(L,DOOR+.18)],LAND)
    p.finish()

    p = Part(2,'Portal profundo y marquesina flotante')
    m = Part(2,'Mid Marcos de bronce y foseado')
    n = Part(2,'Near Tapajuntas, nervios y tiradores')
    for s,sign in [(L,-1),(R,1)]:
        a,b = sorted([s,s+sign*.52])
        F.rib(p,'Piedra',a,b,.014,DOOR+.05,0,FIRST-.48,solid=True)
        F.rib(m,'Bronce',a+.055,b-.055,.008,.045,LAND+.5,FIRST-.55)
    F.pane(p,'Tinta',L,R,DOOR,LAND,FIRST-.48)
    F.rib(p,'Visera',L-.92,R+.92,.08,DOOR-.025,LAND+3.28,LAND+3.54,solid=True)
    F.rib(m,'Bronce',L-.85,R+.85,.04,.10,LAND+3.32,LAND+3.39)
    F.pane(p,'Perfil',L,R,DOOR-.09,LAND+2.64,LAND+2.8)
    for j in range(-5,5):
        s = C+(j+.5)*1.15
        F.rib(p,'Aluminio',s-.049,s+.049,DOOR-.156,DOOR,LAND,LAND+3.28)
        if j in (-1,0):
            t = C+(.085 if j==0 else -.085)
            F.rib(n,'Bronce',t-.023,t+.023,DOOR-.125,DOOR,LAND+.84,LAND+1.73,solid=True)
        F.pane(m,'Bronce',s-.025,s+.025,DOOR-.183,LAND+.08,LAND+2.64)
    for s in (C-3.45,C,C+3.45):
        F.pane(m,'Turquesa',s-.51,s+.51,DOOR-.042,LAND+.12,LAND+2.59)
        F.pane(n,'Aluminio',s-.011,s+.011,DOOR-.062,LAND+.12,LAND+2.59)
        F.rib(m,'Aluminio',s-.56,s+.56,DOOR-.084,DOOR,LAND+.01,LAND+.14,solid=True)
    for j in range(-14,15):
        s = C+j*.39
        F.rib(n,'Marfil',s-.036,s+.036,.28,DOOR-.22,LAND+3.20,LAND+3.28,solid=True)
    for p0 in (p,m,n):
        p0.finish()


def arcade():
    p = Part(3,'Pilares y dinteles del primer nivel')
    m = Part(3,'Mid Parteluces del vestíbulo')
    n = Part(3,'Near Sobreluces y zócalos metálicos')
    cap(p,'Patio',OUT,FIRST-.48,True,[VOID])
    belt(p,'Tierra',OUT,FIRST-.48,FIRST)
    belt(p,'Umbría',VOID,D['foundationDepthM'],FIRST)
    for i,e in enumerate(runs(LOT)):
        a,b = e.project(GLASS[i]),e.project(GLASS[(i+1)%len(LOT)])
        for l,r in ([(a,L-.52),(R+.52,b)] if not i else [(a,b)]):
            bays = max(1,round((r-l)/4.45))
            step = (r-l)/bays
            for j in range(bays):
                s = l+step*(j+.5)
                e.rib(p,'Piedra',s-.23,s+.23,.22,1.13,.16,FIRST-.48,'Tierra')
                e.rib(p,'Marfil',s-.14,s+.14,.16,.23,D['foundationDepthM'],FIRST-.48)
                for t in (s-step/4,s+step/4):
                    e.rib(m,'Perfil',t-.038,t+.038,1.01,1.12,.35,FIRST-.48)
                    e.pane(n,'Aluminio',t-.019,t+.019,.99,.4,FIRST-.5)
            for h in (4.46,6.51,7.18):
                e.rib(n,'Perfil',l,r,1.034,1.12,h,h+.074,solid=True)
    for o in (p,m,n):
        o.finish()


def bands(p, q, low, levels, podium=False):
    """Opaque slab noses, soffits, back-set continuous lights and sill returns."""
    fascia,back = (.29,.86) if podium else (.16,.52)
    a,b = inset(q,fascia),inset(q,back)
    for j in range(levels):
        h = low+j*PITCH
        k = h+PITCH
        mid = k-(.88 if podium else .77)
        belt(p,('Umbría','Turquesa','Tinta')[j%3] if podium else
             ('Tinta','Acero','Tinta','Turquesa')[j%4],b,h,mid)
        rim(p,'Tierra' if podium else 'Niebla',a,b,mid,True)
        belt(p,'Piedra' if podium else 'Lino',a,mid,k)
        if j+1 < levels:
            rim(p,'Marfil' if podium else 'Lino',a,b,k)


def west_screen(p):
    '''Estimated Avenida Cuba screen, independent of the three floors behind.'''
    top = DECK-.20
    half = .40*E['widthM']
    # One uninterrupted panel from the entrance lintel to the parapet.
    F.rib(p,'Topo',C-half,C+half,.035,.86,FIRST,top,'Tierra')
    middle = (FIRST+top)/2-.20
    rails = [(FIRST,FIRST+.42),(middle-.46,middle+.46),(top-.94,top)]
    for left,right in ((.55,C-half),(C+half,F.length-.55)):
        a,b = left+.64,right-.64
        for l,r in ((left,a),(b,right)):
            F.rib(p,'Piedra',l,r,.065,.86,FIRST,top,'Tierra')
        for low,high in rails:
            F.pane(p,'Piedra',a,b,.065,low,high)
            # Sill and soffit returns close the openings around the fin ends.
            for h,mat in ((low,'Tierra'),(high,'Topo')):
                if FIRST < h < top:
                    q = [F.at(a,.065),F.at(b,.065),F.at(b,.86),F.at(a,.86)]
                    p.face(mat,*[(*v,h) for v in (q if h==high else q[::-1])])

        # Keep the recessed slab noses in shadow between the blades.
        for j in range(1,D['podiumLevels']-1):
            h = FIRST+j*PITCH
            F.pane(p,'Perfil',a,b,.27,h-.88,h)
        count = round((b-a)/1.16)
        step = (b-a)/count
        for low,high in ((rails[0][1],rails[1][0]),(rails[1][1],rails[2][0])):
            for j in range(count):
                s = a+(j+.5)*step
                # Chamfered ivory noses catch light even straight on.
                profile = [(-.26,.86),(-.26,.19),(-.18,.10),
                           (.18,.10),(.26,.19),(.26,.86)]
                finishes = ('Piedra','Visera','Marfil','Adoquín','Piedra')
                for mat,(x,d),(y,t) in zip(finishes,profile,profile[1:]):
                    wall(p,mat,F.at(s+x,d),F.at(s+y,t),low,high)


def podium():
    p = Part(4,'Cintas de tierra y parasoles de marfil')
    m = Part(4,'Mid Lamas intermedias y esquinas')
    n = Part(4,'Near Aletas de sombra y perfiles de antepecho')
    for q in (LOT,COURT):
        rim(p,'Piedra',inset(q,.025),inset(q,.86),FIRST)
    levels = D['podiumLevels']-1
    bands(p,LOT,FIRST,levels,True)
    bands(p,COURT,FIRST,levels,True)
    for i,e in enumerate(runs(LOT)+runs(COURT)):
        if i==0:
            west_screen(p)
            continue
        count = max(1,round((e.length-1.94)/6.3))
        bay = (e.length-1.94)/count
        for j in range(count):
            start = .97+j*bay
            for k in range(12):
                s = start+bay*(.095+.81*k/11)
                target = (p,m,n)[k%3]
                w = .087 if k%3==0 else .055
                e.rib(target,'Marfil',s-w,s+w,.045,.86,FIRST,DECK-.20,'Piedra')
                if k%3==0:
                    e.pane(n,'Visera',s-w+.018,s-w+.048,.026,FIRST+.09,DECK-.27)
            s = start
            for k in range(levels):
                h = FIRST+k*PITCH
                e.pane(m,'Tinta' if (j+k)%2 else 'Turquesa',start+.16*bay,start+.87*bay,.82,h+.02,h+2.31)
                e.pane(n,'Aluminio',start+.11*bay,start+.89*bay,.77,h+1.72,h+1.79)
            e.rib(m,'Tierra',s-.11,s+.11,.20,.86,FIRST,DECK)
        for k in range(levels):
            h = FIRST+k*PITCH
            e.pane(n,'Tierra',.85,e.length-.85,.26,h+2.38,h+2.49)
            e.pane(n,'Marfil',.85,e.length-.85,.25,h+3.02,h+3.17)
    for o in (p,m,n):
        o.finish()


WEST = Edge(SHAFT[3],SHAFT[0])
M = WEST.length/2
assert dist((-WEST.v,-WEST.u),SLOT['axisXZ']) < 1e-8
assert abs(WEST.project((SLOT['centerXZ'][0]-X,Z-SLOT['centerXZ'][1]))-M)<1e-5
HALF = SLOT['widthM']/2+.06


def cut(l,r):
    stripe = sh.Polygon([WEST.at(M+s,d) for s,d in ((l,-1),(r,-1),(r,30),(l,30))])
    wing = sh.Polygon(SHAFT).intersection(stripe)
    return list(sh.orient_polygons(wing).exterior.coords)[:-1]


WINGS = [cut(-23,-HALF),cut(HALF,23)]


def wings():
    levels = D['levels']-D['podiumLevels']-1
    for name,q in zip(('norte','sur'),WINGS):
        p = Part(5,'Frentes de losas y quiebrasoles · ala '+name)
        m = Part(5,'Mid Montantes y machones · ala '+name)
        n = Part(5,'Near Junquillos y dinteles · ala '+name)
        bands(p,q,DECK,levels)
        for e in runs(q):
            # The two internal elevations stop against the continuous soffit.
            inside = abs(abs(WEST.project(e.at(e.length/2))-M)-HALF)<.01
            high = BRIDGE if inside else ROOF
            count = round((e.length-1.4)/2.12)
            step = (e.length-1.4)/count
            for k in range(count+1):
                s = .7+k*step
                w = .135 if k in (0,count) else .083
                e.rib(p,'Lino',s-w,s+w,.025,.52,DECK,high,'Niebla')
                if k==count:
                    break
                t = s+step/2
                e.rib(m,'Aluminio',t-.043,t+.043,.31,.52,DECK,high)
                # A slightly lighter spandrel reflection behind selected lights.
                for j in range(levels):
                    h = DECK+j*PITCH
                    if (3*k+j)%5 in (0,3):
                        e.pane(m,'Acero' if j%2==0 else 'Turquesa',s+.09,t-.04,.49,h+.09,h+1.94)
                    e.pane(n,'Acero' if (j+k)%3 else 'Cielo',s+.09,s+step-.09,.465,h+2.01,h+2.39)
                    e.pane(n,'Aluminio',t-.022,t+.022,.286,h+.05,h+2.42)
                for j in range(levels+int(not inside)):
                    h = DECK+j*PITCH
                    for f in (.25,.75):
                        a = s+step*f
                        e.pane(n,'Perfil',a-.024,a+.024,.485,h+.04,h+2.39)
            for j in range(levels+int(not inside)):
                h = DECK+j*PITCH
                e.pane(p,'Perfil',.55,e.length-.55,.44,h+1.92,h+2.00)
                e.pane(n,'Niebla',.18,e.length-.18,.132,h+2.46,h+2.54)
                e.pane(n,'Aluminio',.56,e.length-.56,.425,h+.09,h+.15)
                e.pane(n,'Lino',.17,e.length-.17,.127,h+2.97,h+3.10)
        for o in (p,m,n):
            o.finish()


def bridge():
    p = Part(6,'Planta corrida y mirador curvo')
    m = Part(6,'Mid Nervios del arco y perfiles del puente')
    n = Part(6,'Near Juntas del vidrio curvo y lamas altas')
    # Full floor plate and ceiling across the void. Recess the glass arc
    # behind the straight slab noses and close both cheeks to the wing glass.
    edge,glass = inset(SHAFT,.08),inset(SHAFT,.52)
    cap(p,'Marfil',edge,BRIDGE,True)
    belt(p,'Lino',edge,BRIDGE,BRIDGE+.35)
    rim(p,'Niebla',edge,inset(SHAFT,1.64),BRIDGE+.35)
    belt(p,'Lino',edge,ROOF-.77,ROOF)
    rim(p,'Niebla',edge,inset(SHAFT,1.64),ROOF-.77,True)
    for i,e in enumerate(runs(glass)[:3]):
        wall(p,'Tinta',e.a,e.b,BRIDGE+.35,ROOF-.77)
        if i==1:
            s = e.project(WEST.at(M,26.7))
            for j in range(-4,5):
                t = s+j*1.05
                e.rib(p,'Lino',t-.067,t+.067,-.44,0,BRIDGE+.35,ROOF-.77,'Niebla')
            e.pane(m,'Aluminio',s-4.64,s+4.64,-.07,BRIDGE+1.92,BRIDGE+2)
    def bay(t):
        return WEST.at(M+4.46*t,.34+1.05*t*t)

    for sign,end in [(-1,glass[3]),(1,glass[0])]:
        a = WEST.at(M+sign*4.46,.52)
        points = [end,a,bay(sign)]
        if sign==1:
            points.reverse()
        wall(p,'Tinta',points[0],points[1],BRIDGE+.35,ROOF-.77)
        wall(p,'Tinta',points[1],points[2],BRIDGE+.35,ROOF-.77)
    # Three pale arched blades and a darker recessed backing at the crown.
    for j in range(12):
        t,u = j/6-1,(j+1)/6-1
        e = Edge(bay(t),bay(u))
        wall(p,'Acero' if j in (0,1,5,6,7,10) else 'Tinta',e.a,e.b,BRIDGE+.35,ROOF-.77)
        e.rib(p,'Aluminio',-.035,.035,-.12,.01,BRIDGE+.35,ROOF-.77)
        e.pane(m,'Aluminio',0,e.length,-.043,BRIDGE+1.92,BRIDGE+2)
        for h in (.51,.63,2.27):
            e.pane(n,'Perfil',0,e.length,-.035,BRIDGE+h,BRIDGE+h+.04)
        a,b = ROOF+.90*(1-t*t),ROOF+.90*(1-u*u)
        # Return the arched screen to the roof, including its back and coping.
        v,w = e.at(0,.105),e.at(e.length,.105)
        p.face('Lama',(*e.a,ROOF-.04),(*e.b,ROOF-.04),(*e.b,b),(*e.a,a))
        p.face('Niebla',(*w,ROOF),(*v,ROOF),(*v,a+.79),(*w,b+.79))
        p.face('Lino',(*e.a,a+.79),(*e.b,b+.79),(*w,b+.79),(*v,a+.79))
        def arc(obj,mat,d,l,r,h):
            v,w = e.at(0,d),e.at(e.length,d)
            obj.face(mat,(*v,l),(*w,r),(*w,r+h),(*v,l+h))
        arc(p,'Lama',0,a,b,.79)
        for k in range(5):
            h = .17*k
            arc(p if k%2==0 else m,'Marfil',-.14,a+h,b+h,.108)
            v,w = e.at(0,-.14),e.at(e.length,-.14)
            n.face('Lino',(*v,a+h+.108),(*w,b+h+.108),(*e.b,b+h+.108),(*e.a,a+h+.108))
        e.rib(m,'Niebla',-.04,.04,-.045,.12,ROOF,a+.79,solid=True)
    for o in (p,m,n):
        o.finish()


def roofs():
    p = Part(7,'Cubiertas, petos y cuerpos técnicos')
    m = Part(7,'Mid Albardillas y cajas de ventilación')
    n = Part(7,'Near Rejillas, remates y vierteaguas')
    # The entire terrace stays at the recorded deck height, even in the slot.
    cap(p,'Azotea',OUT,DECK,holes=[VOID])
    for q in (LOT,COURT):
        a,b = inset(q,.025),inset(q,.29)
        belt(p,'Piedra',a,DECK-.20,DECK)
        rim(p,'Tierra',a,b,DECK-.20,True)
        belt(p,'Marfil',inset(q,.018),DECK-.14,DECK-.045)
    edge = inset(SHAFT,.08)
    cap(p,'Azotea',edge,ROOF)
    # Keep the front parapet low behind the arched louvres.
    for i,e in enumerate(runs(SHAFT)):
        spans = [(0,e.length)] if i!=3 else [(0,M-4.46),(M+4.46,e.length)]
        for l,r in spans:
            e.rib(p,'Lino',l+.19,r-.19,.09,.31,ROOF,ROOF+.61,solid=True)
            e.rib(m,'Aluminio',l+.18,r-.18,.05,.36,ROOF+.61,ROOF+.69,solid=True)
    for sign in (-1,1):
        s = M+sign*10.52
        WEST.rib(p,'Niebla',s-3.8,s+3.8,10.6,17.8,ROOF,TOP-.24,solid=True)
        WEST.rib(p,'Lino',s-3.97,s+3.97,10.42,17.98,TOP-.24,TOP,solid=True)
        for side in (1,-1):
            y = 10.6 if side==1 else 17.8
            e = Edge(WEST.at(s-side*3.45,y),WEST.at(s+side*3.45,y))
            e.rib(m,'Perfil',.25,6.65,-.053,.02,ROOF+.34,TOP-.5,solid=True)
            for j in range(11):
                h = ROOF+.39+j*.15
                e.rib(n,'Lama',.29,6.61,-.16,-.05,h,h+.079,solid=True)
        for k in range(3):
            l = s-3.5+k*2.48
            WEST.rib(m,'Patio',l,l+1.91,19.1,21.7,ROOF,ROOF+.89,solid=True)
            WEST.rib(n,'Perfil',l+.1,l+1.81,19.2,21.6,ROOF+.89,ROOF+.97,solid=True)
            for j in range(8):
                d = 19.27+j*.30
                WEST.rib(n,'Aluminio',l+.14,l+1.77,d,d+.085,ROOF+.97,ROOF+1.04,solid=True)
    for o in (p,m,n):
        o.finish()


def audit(rows):
    counts,limits = [],[]
    plot = sh.Polygon(LOT,[COURT]).buffer(.000005)
    part = sh.Polygon(SHAFT).buffer(-.008)
    width = SLOT['widthM']/2
    void = sh.Polygon([WEST.at(M+s,d) for s,d in
                       ((-width,-5),(width,-5),(width,32),(-width,32))])
    for region in (plot,part,void):
        sh.prepare(region)
    for tier,max_count in enumerate((5500,11000,23000)):
        active()
        subset = [t for t in rows if t[3]<=tier]
        assert {r[1] for r in subset} == set(kit.GROUPS)
        xyz = [t[0] for t in subset]
        limits.append([(min(a),max(a)) for a in zip(*(v for q in xyz for v in q))])
        if tier!=2:
            xyz = [[tuple(round(c*100)/100 for c in v) for v in q] for q in xyz]
        assert all(len(set(q))==3 for q in xyz)
        counts.append(len(xyz))
        print('Tier',tier,len(xyz),'of',max_count)
        shapes = sh.convex_hull(sh.multipoints([[v[:2] for v in q] for q in xyz]))
        above = [max(v[2] for v in q)>DECK+.001 for q in xyz]
        slot = [a and min(v[2] for v in q)<BRIDGE-.001 for a,q in zip(above,xyz)]
        for region,items in ((plot if tier==2 else plot.buffer(.00708),shapes),(part,shapes[above])):
            bad = items[~sh.covers(region,items)]
            assert not len(bad),(len(bad),bad[0])
        assert not sh.intersects(void,shapes[slot]).any()
        assert not sh.intersects(sh.Polygon(COURT),shapes).any()
    assert limits[0]==limits[1]==limits[2] and limits[0][2][0]==0
    assert abs(limits[0][2][1]-TOP)<1e-5
    assert counts[0]<counts[1]<counts[2]
    assert all(n<=b for n,b in zip(counts,(5500,11000,23000))),counts
    a,b,c,d = sh.Polygon(LOT).bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GRADE,heightM=TOP,
                foundationDepthM=D['foundationDepthM'],
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT/'hatillo.blend'
    kit.GLB = ROOT/'hatillo.glb'
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,COLORS
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.CREDIT = ' '.join([PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See hatillo.plan.json.'])
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM r17955847 v5 | 12 levels including 4 podium | height and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {GRADE} m EGM2008 | X east, Y north, Z up'
    scene['BaseMetres'] = GRADE
    scene['Entrance'] = 'Estimated Avenida Cuba threshold XZ '+str(E['xz'])
    for i,label in enumerate(NAMES,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (-12,10,21),128
                view.view_rotation = Vector((.89,-.45,-.11)).to_track_quat('-Z','Y')
    for assemble in (threshold,arcade,podium,wings,bridge,roofs):
        active()
        assemble()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    rows = list(kit.geometry())
    assert audit(rows)==placement
    kit.export(rows)
    print('PLACEMENT',json.dumps(placement))


if __name__=='__main__':
    build()
