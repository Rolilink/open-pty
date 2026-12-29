"""Escuela Americana, C1. Rebuild with .venv-blender/bin/python -B from the sibling plan."""
import json
from math import dist, isclose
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
from shapely import MultiPoint, Polygon

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
E = D['entrance']
GROUND, SILL, POD = D['groundM'], D['foundationDepthM'], D['podiumHeightM']
PITCH, ROOF, TOP = D['pitchM'], D['roofM'], D['heightM']
WAY = PLAN['features'][PLAN['baseFeature']]
RING = [(x-X, Z-z) for x,z in WAY['p'][:-1]]
LOT = Polygon(RING)
assert LOT.is_valid and not LOT.exterior.is_ccw and LOT.equals(LOT.convex_hull)
assert int(WAY['t']['building:levels']) == D['levels'] == 6 and D['podiumLevels'] == 1
assert isclose(SILL+D['lobbyHeightM'], POD) and isclose(POD+5*PITCH, ROOF)
assert isclose(TOP, ROOF+D['serviceHeightM']) and isclose(E['landingM'], GROUND+SILL)

COLLECTIONS = ('Zócalo y pendiente', 'Portal dorado', 'Planta baja y celosías',
               'Cintas de hormigón', 'Fachadas de cobalto', 'Parasoles de marfil', 'Cubierta técnica')
PALETTE = {
    'Piedra': ('Concrete','978C7B'), 'Andén': ('Concrete','CABFA9'),
    'Árido': ('Concrete','BAAE99'), 'Arena': ('Concrete','DFD3BC'),
    'Caliza': ('Concrete','EAE1CF'), 'Pátina': ('Concrete','CFC1A8'),
    'Sofito': ('Concrete','AD9F89'), 'Azotea': ('Concrete','BFB9AD'),
    'Marfil': ('Paint','FFF5D9'), 'Lino': ('Paint','ECDDBB'),
    'Ocre': ('Paint','B06D23'), 'Índigo': ('Paint','273E59'),
    'Cobalto': ('Glass','285590'), 'Azul': ('Glass','3469A0'),
    'Añil': ('Glass','244777'), 'Zaguán': ('Glass','203A50'),
    'Latón': ('Metal','E7A43C'), 'Canto': ('Metal','FFD37A'),
    'Junta': ('Metal','35424B'), 'Acero': ('Metal','829398'),
    'Aluminio': ('Metal','CEC9BA'), 'Bronce': ('Metal','91612D')
}


def cap(part, mat, loop, h, down=False):
    # Horizontal contours follow the clockwise source way.
    part.face(mat, *[(*p,h) for p in (loop if down else reversed(loop))])


class Edge:
    """Station along the way and positive depth into the building."""
    def __init__(self, a, b):
        self.a, self.w = a, dist(a,b)
        self.u, self.v = [(y-x)/self.w for x,y in zip(a,b)]

    def xy(self, s, d):
        x,y = self.a
        return x+s*self.u+d*self.v, y+s*self.v-d*self.u

    def wall(self, part, mat, a, b, d, lo, hi):
        assert a < b and lo < hi
        kit.wall(part,mat,self.xy(b,d),self.xy(a,d),lo,hi)

    def end(self, part, mat, s, d, e, lo, hi):
        kit.wall(part,mat,self.xy(s,d),self.xy(s,e),lo,hi)

    def shelf(self, part, mat, a, b, d, e, h, down=False):
        cap(part,mat,[self.xy(a,d),self.xy(b,d),self.xy(b,e),self.xy(a,e)],h,down)

    def rib(self, part, mat, a, b, d, e, lo, hi, side=None):
        self.wall(part,mat,a,b,d,lo,hi)
        self.end(part,side or mat,a,d,e,lo,hi)
        self.end(part,side or mat,b,e,d,lo,hi)

    def ledge(self, part, mat, a, b, d, e, lo, hi):
        self.rib(part,mat,a,b,d,e,lo,hi)
        self.shelf(part,mat,a,b,d,e,hi)
        self.shelf(part,mat,a,b,d,e,lo,True)

    def box(self, part, mat, a, b, d, e, lo, hi, top=None):
        part.prism(mat,[self.xy(a,d),self.xy(a,e),self.xy(b,e),self.xy(b,d)],lo,hi,top)


SIDES = [Edge(a,b) for _,(a,b) in kit.edges(RING)]
F = SIDES[0]
C = dist(F.a,(E['xz'][0]-X,Z-E['xz'][1]))
L, R = C-E['widthM']/2, C+E['widthM']/2
DOOR = E['doorDepthM']
assert dist(F.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-8
assert dist(E['inwardXZ'],(F.v,F.u)) < 1e-10


def inset(d):
    loop = []
    for i,f in enumerate(SIDES):
        prev = SIDES[i-1]
        t = d/(1+prev.u*f.u+prev.v*f.v)
        loop.append((f.a[0]+t*(prev.v+f.v),f.a[1]-t*(prev.u+f.u)))
    return loop


def course(part, mat, d, lo, hi):
    for _,(a,b) in kit.edges(inset(d)):
        kit.wall(part,mat,b,a,lo,hi)


def rim(part, mat, d, e, h, down=False):
    a,b = inset(d),inset(e)
    for i in range(len(a)):
        cap(part,mat,[a[i-1],a[i],b[i],b[i-1]],h,down)


def foundation():
    p = kit.Part(1,'Base continua y rampa de Calle 41')
    cap(p,'Piedra',RING,0,True)
    for i,(a,b) in kit.edges(RING):
        if i:
            kit.wall(p,'Piedra',b,a,0,SILL)
    for a,b in [(0,L),(R,F.w)]:
        F.wall(p,'Piedra',a,b,0,0,SILL)
    run = E['rampRunM']
    cut = [F.xy(L,0),F.xy(L,run),F.xy(R,run),F.xy(R,0)]
    cap(p,'Andén',[RING[0],*cut,*RING[1:]],SILL)
    # Ease out the street crossfall over the run, then leave a flat landing.
    rows = []
    for j in range(6):
        t = j/5
        row = []
        for s,k in [(L,.5),(C,0),(R,-.5)]:
            lip = E['lipM']-GROUND+k*E['lipCrossDropM']
            row.append((*F.xy(s,t*run),lip*(1-t)+SILL*t))
        rows.append(row)
    for a,b in zip(rows[0],rows[0][1:]):
        p.face('Piedra',(*b[:2],0),(*a[:2],0),a,b)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for k in (0,1):
            p.face('Andén',a[k],b[k],b[k+1])
            p.face('Andén',a[k],b[k+1],a[k+1])
        for k,sign in [(0,1),(2,-1)]:
            face = [a[k],(*a[k][:2],SILL)]
            if j < 4:
                face.append((*b[k][:2],SILL))
            face.append(b[k])
            p.face('Piedra',*face[::sign])
    p.finish()


def portal():
    p = kit.Part(2,'Portal retranqueado y umbral')
    m = kit.Part(2,'Mid Aletas de latón y dintel')
    n = kit.Part(2,'Near Perfiles del portal')
    head = SILL+2.82
    F.wall(p,'Zaguán',L,R,DOOR,SILL,head)
    F.wall(p,'Ocre',L,R,DOOR,head,POD-.26)
    F.end(p,'Arena',L,DOOR,.73,SILL,POD-.26)
    F.rib(p,'Latón',L-.09,L,.09,.73,SILL,POD-.26,'Bronce')
    F.end(p,'Arena',R,.73,DOOR,SILL,POD-.26)
    F.rib(p,'Latón',R,R+.09,.09,.73,SILL,POD-.26,'Bronce')
    F.shelf(p,'Lino',L,R,.09,DOOR,head,True)
    F.wall(p,'Latón',L,R,.09,head,POD-.26)
    for a,b in [(L-1.42,L),(R,R+1.42)]:
        F.wall(p,'Índigo',a,b,.73,SILL,POD-.26)
        F.end(p,'Índigo',a,.73,.85,SILL,POD-.26) if a<L else F.end(p,'Índigo',b,.85,.73,SILL,POD-.26)
        for j in range(5):
            s = a+.187+j*.2615
            F.rib(p,'Latón',s-.061,s+.061,.13,.73,SILL,POD-.26,'Ocre')
            F.wall(n,'Canto',s-.06,s-.03,.115,SILL,POD-.26)
        F.ledge(m,'Bronce',a,b,.074,.73,SILL,SILL+.12)
    for s in [L+.04,C-.86,C,C+.86,R-.04]:
        F.rib(p,'Latón',s-.032,s+.032,DOOR-.075,DOOR,SILL,head)
    F.ledge(m,'Latón',L,R,DOOR-.09,DOOR,SILL+2.31,SILL+2.39)
    for j in range(5):
        y = head+.06+j*.097
        F.ledge(m,'Canto',L,R,.025,.09,y,y+.032)
    for s in [C-.15,C+.15]:
        F.box(n,'Canto',s-.017,s+.017,DOOR-.15,DOOR-.1,SILL+.75,SILL+1.5)
        for h in [.78,1.44]:
            F.box(n,'Bronce',s-.015,s+.015,DOOR-.1,DOOR,SILL+h,SILL+h+.03)
    for part in (p,m,n):
        part.finish()


def podium():
    p = kit.Part(3,'Galería de pilares y paños ventilados')
    m = kit.Part(3,'Mid Celosías de aluminio')
    n = kit.Part(3,'Near Juntas de la planta baja')
    sill, head = SILL+.39, POD-.26
    edge = inset(.85)
    for i,f in enumerate(SIDES):
        a = dist(f.xy(0,.85),edge[i])
        b = f.w-dist(f.xy(f.w,.85),edge[(i+1)%5])
        if i==0:
            f.wall(p,'Árido',a,L,.85,SILL,head)
            a = R
        f.wall(p,'Árido',a,b,.85,SILL,sill)
        f.wall(p,'Zaguán',a,b,.85,sill,head)
        if i==0:
            a = R+1.42
        count = max(1,round((b-a)/3.4))
        span = (b-a)/count
        for j in range(count):
            u,v = a+j*span,a+(j+1)*span
            f.rib(p,'Arena',u,u+.38,.19,.85,SILL,head,'Pátina')
            f.ledge(m,'Piedra',u-.025,u+.405,.15,.84,SILL,sill)
            f.wall(n,'Caliza',u+.026,u+.078,.177,sill,head)
            low = sill if i==3 or (i and j==count-1) else head-.84
            f.wall(p,'Junta',u+.38,v,.81,low,head)
            f.ledge(p,'Lino',u+.36,v,.17,.84,low-.09,low)
            for k in range(round((head-low)/.15)):
                h = low+.04+.15*k
                f.ledge(m,'Aluminio',u+.39,v-.01,.39,.8,h,h+.045)
                f.wall(n,'Acero',u+.39,v-.01,.38,h,h+.018)
            if low>sill:
                for k in range(1,4):
                    s = u+.38+(span-.38)*k/4
                    f.rib(m if k==2 else n,'Acero',s-.027,s+.027,.76,.85,sill,low-.09)
                f.ledge(n,'Aluminio',u+.38,v,.68,.85,sill,sill+.04)
    for part in (p,m,n):
        part.finish()


def courses():
    p = kit.Part(4,'Forjados y antepechos corridos')
    m = kit.Part(4,'Mid Vierteaguas y sombra bajo losas')
    n = kit.Part(4,'Near Despiece de hormigón')
    cap(p,'Sofito',RING,POD-.26,True)
    for k in range(6):
        h = POD+k*PITCH
        nose = .06 if k else 0
        course(p,'Caliza',nose,h-.26,h-.045)
        if k:
            rim(p,'Sofito',.06,.16,h-.26,True)
        rim(p,'Arena',nose,.16,h-.045)
        course(p,'Pátina',.16,h-.045,h)
        if k==5:
            break
        course(p,'Arena',.16,h,h+.62)
        course(m,'Caliza',.115,h+.515,h+.62)
        rim(m,'Caliza',.115,.16,h+.62)
        rim(m,'Sofito',.115,.16,h+.515,True)
        for f in SIDES:
            for j in range(1,round(f.w/1.55)):
                s = f.w*j/round(f.w/1.55)
                f.wall(n,'Árido',s-.009,s+.009,.148,h+.02,h+.51)
    for part in (p,m,n):
        part.finish()


def openings(i,f):
    # Narrow punched slots in the end piers frame a bank of broad windows.
    if i==3:
        return [(1.12,2.4,True),(3.04,4.32,True)]
    count = [6,3,5,0,6][i]
    step = (f.w-5.8)/count
    return [(1.06,2.09,True), *[(2.9+j*step+.14,2.9+(j+1)*step-.14,False)
                                for j in range(count)], (f.w-2.09,f.w-1.06,True)]


def shade(f, p, s, lo, hi, mirrored):
    # A folded nose and a splayed inner edge give each blade a handed shadow.
    sign = -1 if mirrored else 1
    profile = [(s,.035),(s+.075,.035),(s+.075+sign*.115,.715),(s+sign*.115,.715)]
    p.prism('Marfil',[f.xy(u,v) for u,v in reversed(profile)],lo,hi,'Lino')


def elevations():
    corners = inset(.16)
    for i,f in enumerate(SIDES):
        face = ('Calle 41','Este','Sur','Chaflán','Oeste')[i]
        p = kit.Part(5,face+' · vanos y machones')
        m = kit.Part(5,'Mid '+face+' · bastidores')
        n = kit.Part(5,'Near '+face+' · junquillos')
        sun = kit.Part(6,face+' · parasoles')
        fins = kit.Part(6,'Mid '+face+' · aletas')
        trim = kit.Part(6,'Near '+face+' · lamas y goterones')
        start = dist(corners[i],f.xy(0,.16))
        end = f.w-dist(corners[(i+1)%5],f.xy(f.w,.16))
        bays = openings(i,f)
        if i!=3:
            for s in (.51,f.w-.51):
                f.rib(sun,'Caliza',s-.18,s+.18,.018,.16,POD-.045,ROOF-.26,'Pátina')
                f.shelf(sun,'Caliza',s-.18,s+.18,.018,.06,ROOF-.26)
                f.wall(trim,'Lino',s-.15,s-.11,.009,POD,ROOF-.26)
        for floor in range(5):
            h = POD+PITCH*floor
            lo,hi = h+.62,h+PITCH-.26
            last = start
            for j,(a,b,slot) in enumerate(bays):
                mid = (a+b)/2
                f.wall(p,'Caliza' if slot or j==1 else 'Arena',last,a,.16,lo,hi)
                last = b
                f.end(p,'Pátina',a,.82,.16,lo,hi)
                f.end(p,'Pátina',b,.16,.82,lo,hi)
                f.shelf(p,'Arena',a,b,.16,.82,lo)
                f.shelf(p,'Sofito',a,b,.16,.82,hi,True)
                tint = 'Añil' if slot else ('Azul' if (floor+2*j+i)%5==0 else 'Cobalto')
                f.wall(p,tint,a,b,.82,lo,hi)
                f.rib(p,'Acero',mid-.033,mid+.033,.742,.82,lo,hi)
                y = hi-(.59 if slot else .46)
                f.ledge(sun,'Marfil',a,b,.04 if slot else .015,.8,y,y+.105)
                f.wall(m,'Índigo',a,b,.805,y+.11,hi)
                f.wall(m,'Aluminio',a,b,.745,lo,lo+.069)
                for s in (a,b-.044):
                    f.wall(m,'Acero',s,s+.044,.754,lo+.069,hi)
                if not slot:
                    for k in (.25,.75):
                        s = a+(b-a)*k
                        f.rib(n,'Acero',s-.021,s+.021,.758,.82,lo+.07,y)
                    shade(f,fins,(a+.31 if j%2 else b-.385),lo,y,j%2==0)
                else:
                    f.ledge(fins,'Lino',a,b,.12,.74,lo+.16,lo+.245)
                f.ledge(n,'Aluminio',a+.045,b-.045,.721,.82,lo+.57,lo+.613)
                f.wall(n,'Junta',a+.045,b-.045,.798,lo+.075,lo+.135)
                f.wall(n,'Aluminio',a+.045,b-.045,.733,hi-.06,hi)
                f.ledge(trim,'Lino',a,b,.092,.72,y+.227,y+.277)
                f.wall(trim,'Pátina',a,b,.083,y+.227,y+.244)
                f.ledge(trim,'Marfil',a,b,.063,.737,lo+.026,lo+.082)
                f.wall(trim,'Lino',mid-.015,mid+.015,.729,lo+.11,y)
            f.wall(p,'Caliza',last,end,.16,lo,hi)
        for part in (p,m,n,sun,fins,trim):
            part.finish()


def roof():
    p = kit.Part(7,'Azotea continua, peto y caseta técnica')
    m = kit.Part(7,'Mid Remates y equipos')
    n = kit.Part(7,'Near Tapajuntas y rejillas')
    top = ROOF+D['parapetM']
    cap(p,'Azotea',inset(.35),ROOF)
    course(p,'Pátina',.16,ROOF,top-.13)
    for _,(a,b) in kit.edges(inset(.35)):
        kit.wall(p,'Árido',a,b,ROOF,top)
    rim(p,'Sofito',0,.16,top-.13,True)
    course(p,'Marfil',0,top-.13,top)
    rim(p,'Caliza',0,.35,top)
    course(m,'Índigo',.14,top-.22,top-.15)
    F.box(p,'Pátina',7.1,13.8,9.4,13.8,ROOF,TOP-.16)
    F.box(p,'Caliza',6.9,14,9.2,14,TOP-.16,TOP,'Azotea')
    F.wall(p,'Junta',7.52,13.38,9.35,ROOF+.45,TOP-.45)
    for j in range(10):
        h = ROOF+.47+j*.14
        F.ledge(m,'Acero',7.52,13.38,9.25,9.36,h,h+.05)
    for j in range(4):
        a = 7.5+1.95*j
        F.box(m,'Piedra',a,a+1.67,6.36,8.52,ROOF,ROOF+.18)
        F.box(m,'Aluminio',a+.09,a+1.58,6.45,8.43,ROOF+.18,ROOF+1.03,'Acero')
        for k in range(8):
            s = a+.18+k*.18
            F.box(n,'Junta',s,s+.075,6.65,8.23,ROOF+1.03,ROOF+1.067)
    for j in range(11):
        s = 7.06+j*.65
        F.box(n,'Aluminio',s,s+.041,9.19,14.01,TOP-.154,TOP-.012)
    for part in (p,m,n):
        part.finish()


def audit(rows):
    counts, bounds = [], []
    for level,budget in enumerate((5500,11000,23000)):
        tier = [r for r in rows if r[3]<=level]
        assert {r[1] for r in tier}==set(kit.GROUPS)
        pts = {p for tri,*_ in tier for p in tri}
        if level<2:
            assert all(len({tuple(round(c*100) for c in p) for p in tri})==3 for tri,*_ in tier)
        counts.append(len(tier))
        bounds.append([(min(axis),max(axis)) for axis in zip(*pts)])
        assert len(tier)<=budget, counts
    assert counts[0]<counts[1]<counts[2]
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2]==(0,TOP)
    assert LOT.buffer(.000002).covers(MultiPoint({p[:2] for p in pts}))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(q,4) for q in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND, kit.GLB = ROOT/'americana.blend', ROOT/'americana.glb'
    lon,lat = PLAN['projection']['originLonLat']
    dx,dz = PLAN['projection']['metresPerDegree']
    kit.LON,kit.LAT = lon+X/dx,lat-Z/dz
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join([PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See americana.plan.json.'])
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1568587192 v1 | 6 niveles | altura, fachada y acceso estimados'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Calle 41 | XZ estimado ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),49
    for assemble in (foundation,portal,podium,courses,elevations,roof):
        active()
        assemble()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    triangles = list(kit.geometry())
    assert audit(triangles)==placement
    kit.export(triangles)
    print('PLACEMENT',json.dumps(placement))


if __name__=='__main__':
    build()
