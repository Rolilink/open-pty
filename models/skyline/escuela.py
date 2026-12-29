"""Escuela Latinoamericana, C1. Original estimated architecture on w385872850."""
import json
from math import dist, isclose
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for flag in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if flag.is_symlink() or flag.exists():
            raise SystemExit('Paused')


active()
import point as kit
from shapely import MultiPoint, Polygon

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
WAY = PLAN['features'][PLAN['baseFeature']]
RING = [(x-X, Z-z) for x, z in WAY['p'][:-1]]
LOT = Polygon(RING)
D = PLAN['design']
E = D['entrance']
BASE, PLINTH = D['groundM'], D['foundationDepthM']
POD, ROOF, TOP = D['podiumHeightM'], D['roofM'], D['heightM']
C, DOOR = E['stationM'], E['doorDepthM']
L, R = C-E['widthM']/2, C+E['widthM']/2
assert LOT.is_valid and LOT.exterior.is_ccw
assert int(WAY['t']['building:levels']) == D['levels'] == 2 and D['podiumLevels'] == 1
assert isclose(POD, PLINTH+D['pitchM']) and isclose(ROOF, POD+D['pitchM'])
assert isclose(TOP, ROOF+D['serviceHeightM'])

COLLECTIONS = ('Zócalo y rampa', 'Portal de Justo Arosemena', 'Losas y goterones',
               'Indigo y marfil', 'Celosías de mostaza', 'Carpintería', 'Azotea')
PALETTE = {
    'Piedra': ('Concrete','8C8275'), 'Grano': ('Concrete','BCAD96'),
    'Umbral': ('Concrete','D6CCB7'), 'Alero': ('Concrete','F2E7CF'),
    'Techo': ('Concrete','B6B3A9'), 'Sombra': ('Concrete','776D64'),
    'Marfil': ('Paint','FFF2D6'), 'Lino': ('Paint','EADABC'),
    'Arena': ('Paint','CEB893'), 'Mostaza': ('Paint','DB9C25'),
    'Azafrán': ('Paint','F2BC42'), 'Ocre': ('Paint','A5651F'),
    'Añil': ('Glass','35446D'), 'Tinta': ('Glass','273658'),
    'Aciano': ('Glass','526991'), 'Bruma': ('Glass','687FA1'),
    'Grafito': ('Metal','293441'), 'Estaño': ('Metal','849196'),
    'Aluminio': ('Metal','CAD0CB'), 'Latón': ('Metal','AF7730')
}


class Edge:
    """Coordinates along a mapped side, then perpendicular towards the building."""
    def __init__(self, a, b):
        self.a, self.w = a, dist(a, b)
        self.u, self.v = ((y-x)/self.w for x, y in zip(a, b))

    def xy(self, s, d):
        return self.a[0]+self.u*s-self.v*d, self.a[1]+self.v*s+self.u*d

    def wall(self, part, mat, a, b, d, low, high):
        assert a < b and low < high
        kit.wall(part, mat, self.xy(a,d), self.xy(b,d), low, high)

    def box(self, part, mat, a, b, d, back, low, high, cap=None):
        assert a < b and d < back
        part.prism(mat, [self.xy(a,d), self.xy(b,d), self.xy(b,back), self.xy(a,back)],
                   low, high, cap)

    def rib(self, part, mat, a, b, d, back, low, high):
        # Vertical extrusions terminating in the surrounding frame.
        self.wall(part,mat,a,b,d,low,high)
        for s,i,j in [(a,back,d),(b,d,back)]:
            kit.wall(part,mat,self.xy(s,i),self.xy(s,j),low,high)

    def rail(self, part, mat, a, b, d, back, low, high):
        self.wall(part,mat,a,b,d,low,high)
        for h,i,j in [(low,back,d),(high,d,back)]:
            part.face(mat,*( (*self.xy(s,t),h) for s,t in [(a,i),(b,i),(b,j),(a,j)] ))


SIDES = [Edge(a,b) for _,(a,b) in kit.edges(RING)]
F = SIDES[E['edge']]
assert dist(F.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-7
assert dist((-F.v,-F.u),E['inwardXZ']) < 1e-10


def offset(d):
    # Meet at the bisectors of the original, slightly skew corners.
    out = []
    for i,f in enumerate(SIDES):
        g = SIDES[i-1]
        k = d/(1+f.u*g.u+f.v*g.v)
        out.append((f.a[0]-k*(f.v+g.v), f.a[1]+k*(f.u+g.u)))
    return out


def foundation():
    p = kit.Part(1,'Basamento y plano inclinado')
    run, lip = E['rampRunM'], round(E['lipM']-BASE,6)
    assert max(row[2] for row in PLAN['terrain']['apronXZHeightM']) < BASE+lip
    assert isclose(E['landingM'],BASE+PLINTH)
    p.face('Piedra',*[(x,y,0) for x,y in reversed(RING)])
    for f in SIDES[:3]:
        f.wall(p,'Piedra',0,f.w,0,0,PLINTH)
    for a,b,h in [(0,L,PLINTH),(L,R,lip),(R,F.w,PLINTH)]:
        F.wall(p,'Piedra',a,b,0,0,h)
    # Cut the ramp out of the top face. Keep the landing level through the door.
    notch = [F.xy(s,d) for s,d in [(L,0),(L,run),(R,run),(R,0)]]
    p.face('Umbral',*[(x,y,PLINTH) for x,y in RING+notch])
    p.face('Grano',(*notch[0],lip),(*notch[3],lip),(*notch[2],PLINTH),(*notch[1],PLINTH))
    for s,sign in [(L,1),(R,-1)]:
        tri = [(*F.xy(s,0),lip),(*F.xy(s,run),PLINTH),(*F.xy(s,0),PLINTH)]
        p.face('Piedra',*tri[::sign])
    p.finish()


def portal():
    p = kit.Part(2,'Pórtico vaciado y puerta doble')
    head = PLINTH+2.32
    for i,j in [(L-.22,L),(R,R+.22)]:
        F.box(p,'Mostaza',i,j,.055,DOOR,PLINTH,POD-.25)
    F.box(p,'Ocre',L,R,.085,DOOR,head+.28,POD-.25)
    F.box(p,'Azafrán',L-.27,R+.27,.012,.17,head+.24,head+.41)
    F.wall(p,'Tinta',L,R,DOOR,PLINTH,head+.28)
    F.rail(p,'Grafito',L,R,DOOR-.085,DOOR,head-.05,head+.05)
    for s in (L+.035,C-.89,C,C+.89,R-.035):
        F.rib(p,'Estaño',s-.032,s+.032,DOOR-.07,DOOR,PLINTH,head-.05)
    p.finish()
    p = kit.Part(2,'Mid Retornos y bastidores de acceso')
    for a,b in [(C-.86,C-.04),(C+.04,C+.86)]:
        F.box(p,'Grafito',a,b,DOOR-.055,DOOR-.006,PLINTH,PLINTH+.16)
        F.rail(p,'Aluminio',a,b,DOOR-.075,DOOR,PLINTH+.93,PLINTH+.975)
    for s in (L+.016,R-.016):
        for j in range(7):
            d = .17+j*.27
            F.box(p,'Lino',s-.016,s+.016,d,d+.205,PLINTH,head+.26)
    p.finish()
    p = kit.Part(2,'Near Tiradores y nervios del intradós')
    for s in (C-.12,C+.12):
        F.box(p,'Latón',s-.014,s+.014,DOOR-.156,DOOR-.12,1.44,2.08)
        for h in (1.51,1.99):
            F.box(p,'Latón',s-.011,s+.011,DOOR-.126,DOOR,h,h+.023)
    for j in range(14):
        d = .23+j*.175
        F.box(p,'Arena',L+.03,R-.03,d,d+.062,head+.235,head+.28)
    p.finish()


def floors():
    for h,label in [(POD,'Entrepiso'),(ROOF,'Cubierta continua')]:
        p = kit.Part(3,label)
        p.prism('Sombra',offset(.065),h-.25,h-.18)
        p.prism('Alero',RING,h-.18,h,'Techo' if h==ROOF else 'Alero')
        p.finish()
        p = kit.Part(3,'Mid Goterón de '+label.lower())
        p.prism('Arena',offset(.025),h-.21,h-.18)
        p.finish()


def bays(i):
    w = SIDES[i].w
    if i==3:
        return [.60,L-.10,R+.10]+[8.10+j*(w-8.70)/7 for j in range(8)]
    if i==1:
        return [.60+j*(w-1.20)/10 for j in range(11)]
    return [1.12,w/2,w-1.12]


def elevation(i, level):
    f = SIDES[i]
    a0, top = (POD,ROOF-.25) if level else (PLINTH,POD-.25)
    sill, head = a0+(.79 if level else .87), top-.24
    transom = head-.43
    cuts = bays(i)
    name = ('Norte','Posterior','Sur','Avenida')[i]+(' alta' if level else ' baja')
    p = kit.Part(4,'Vanos y aletas | '+name)
    m = kit.Part(6,'Mid Marcos y vierteaguas | '+name)
    n = kit.Part(6,'Near Junquillos y juntas | '+name)
    corner = offset(.52)
    for a,b in [(corner[i],f.xy(cuts[0],.52)),(f.xy(cuts[-1],.52),corner[(i+1)%4])]:
        kit.wall(p,'Lino',a,b,a0,top)
    for j,s in enumerate(cuts):
        if i==3 and not level and j in (1,2):
            continue
        # Wide bearing face with a narrower chamfered nose.
        d = .17 if i==3 and level and j<=3 else (.045 if i==3 else .11)
        profile = [(-.115,.55),(-.115,d+.09),(-.077,d),(.077,d),(.115,d+.09),(.115,.55)]
        p.prism('Marfil',[f.xy(s+x,y) for x,y in profile],a0,top)
        f.wall(n,'Lino',s-.048,s+.048,d-.006,a0+.08,top-.06)
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        if i==3 and not level and j==1:
            continue
        left,right = a+.115,b-.115
        if i==3 and not level:
            if j==0:
                right = L-.22
            if j==2:
                left = R+.22
        glass = ('Añil','Tinta','Añil','Aciano')[(j+level+2*i)%4]
        f.wall(p,'Lino',a,b,.52,a0,sill)
        f.wall(p,glass,a,b,.52,sill,transom)
        f.wall(p,'Bruma' if j%3 else 'Aciano',a,b,.52,transom,head)
        f.wall(p,'Arena',a,b,.52,head,top)
        f.rail(p,'Marfil',left,right,.18,.525,sill-.112,sill+.018)
        f.rail(p,'Grafito',left,right,.432,.52,transom-.032,transom+.032)
        width = (right-left)/3
        for k in (1,2):
            s = left+k*width
            f.rib(p,'Estaño',s-.024,s+.024,.447,.52,sill+.018,head)
            f.rib(n,'Aluminio',s-.009,s+.009,.431,.447,sill+.018,transom-.032)
        for s in (left+.024,right-.024):
            f.rib(m,'Grafito',s-.024,s+.024,.42,.52,sill+.018,head)
        f.rail(m,'Estaño',left,right,.415,.52,sill+.018,sill+.075)
        f.rail(m,'Grafito',left,right,.38,.52,head-.04,head+.035)
        f.rail(m,'Lino',left,right,.233,.52,head+.035,head+.123)
        f.rail(n,'Sombra',left,right,.257,.52,sill-.142,sill-.112)
        for k in range(3):
            x,y = left+k*width+.048,left+(k+1)*width-.048
            for h in (transom+.048,head-.073):
                f.rail(n,'Aluminio',x,y,.466,.52,h,h+.017)
            for s in (x,y-.017):
                f.rib(n,'Estaño',s,s+.017,.472,.52,transom+.065,head-.073)
        for h in (a0+.24,a0+.48):
            f.wall(n,'Arena',left,right,.512,h,h+.014)
    for part in (p,m,n):
        part.finish()


def shade():
    p = kit.Part(5,'Bastidor de mostaza sobre el portal')
    m = kit.Part(5,'Mid Trama escalonada de azafrán')
    n = kit.Part(5,'Near Pliegues y anclajes de la celosía')
    bottom,top = POD+.41,ROOF-.38
    for h in (bottom,top-.11):
        F.box(p,'Mostaza',.46,8.24,.014,.316,h,h+.11,'Azafrán')
    for s in bays(3)[:4]:
        F.box(p,'Mostaza',s-.086,s+.086,.015,.169,bottom+.11,top-.11)
    for j,(a,b) in enumerate(zip(bays(3)[:3],bays(3)[1:4])):
        # Offset folds across the three bays vary the shade without an applied graphic.
        for k in range(1,9):
            s = a+k*(b-a)/9
            flip = (-1)**(k+j)
            F.box(p,'Mostaza',s-.033,s+.033,.071,.156,bottom+.11,top-.11)
            for row in range(4):
                h = bottom+.11+row*(top-bottom-.22)/4
                h2 = bottom+.11+(row+1)*(top-bottom-.22)/4
                sign = flip*(-1)**row
                start,end = sorted((s,s+sign*.085))
                F.box(m,'Azafrán',start,end,.032,.074,h+.01,h2-.012)
                F.box(n,'Ocre',start,end,.153,.17,h+.082,h2-.08)
        for row in (1,2,3):
            h = bottom+.11+row*(top-bottom-.22)/4
            F.rail(p,'Mostaza',a+.086,b-.086,.019,.16,h-.021,h+.021)
            for s in (a+.135,b-.135):
                F.box(n,'Latón',s-.023,s+.023,.01,.176,h-.043,h+.043)
    for part in (p,m,n):
        part.finish()

    for i, indices in [(3,(0,2)),(1,(1,5,8)),(0,(0,)),(2,(1,))]:
        f = SIDES[i]
        p = kit.Part(5,f'Ventilación baja {i}')
        m = kit.Part(5,f'Mid Lamas intermedias {i}')
        n = kit.Part(5,f'Near Retornos de lamas {i}')
        for j in indices:
            a,b = bays(i)[j:j+2]
            a,b = a+.13,b-.13
            for k in range(10):
                h = PLINTH+1.01+.161*k
                f.box(m if k%2 else p,'Mostaza' if i==3 else 'Arena',
                      a,b,.205,.354,h,h+.047,'Azafrán' if i==3 else 'Lino')
                f.rail(n,'Ocre' if i==3 else 'Sombra',a,b,.314,.357,h-.03,h)
            for s in (a+.045,b-.045):
                f.box(p,'Latón',s-.025,s+.025,.349,.39,PLINTH+.88,POD-.25)
        for part in (p,m,n):
            part.finish()


def roof():
    p = kit.Part(7,'Pretil continuo y remate pálido')
    crown = ROOF+D['parapetM']
    for d,back,low,high,mat in [(.083,.25,ROOF,crown-.083,'Lino'),
                                (.04,.285,crown-.083,crown,'Marfil')]:
        outer,inner = offset(d),offset(back)
        for i,(a,b) in kit.edges(outer):
            c,e = inner[(i+1)%4],inner[i]
            kit.wall(p,mat,a,b,low,high)
            kit.wall(p,'Arena',c,e,low,high)
            p.face(mat,*[(*q,high) for q in (a,b,c,e)])
            if low>ROOF:
                p.face('Arena',*[(*q,low) for q in (e,c,b,a)])
    p.finish()
    p = kit.Part(7,'Zócalos y capotas de ventilación')
    m = kit.Part(7,'Mid Rejillas de cubierta y conducto')
    n = kit.Part(7,'Near Juntas alzadas y rejillas de retorno')
    for j,s in enumerate((6.32,8.54,20.4)):
        h = TOP-(.27 if j==2 else 0)
        F.box(p,'Piedra',s-.97,s+.97,3.94,5.66,ROOF,ROOF+.19)
        F.box(p,'Estaño',s-.85,s+.85,4.04,5.56,ROOF+.19,h-.085)
        F.box(p,'Aluminio',s-.92,s+.92,3.97,5.63,h-.085,h)
        F.wall(p,'Grafito',s-.73,s+.73,4.027,ROOF+.26,h-.15)
        for k in range(6):
            z = ROOF+.28+(h-ROOF-.47)*k/5
            F.rail(m,'Aluminio',s-.73,s+.73,3.99,4.035,z,z+.025)
        for k in range(14):
            x = s-.714+.107*k
            F.box(n,'Grafito',x,x+.039,5.555,5.586,ROOF+.25,h-.16)
    F.box(m,'Piedra',9.48,19.46,4.58,5.03,ROOF,ROOF+.24,'Aluminio')
    for j in range(10):
        s = 9.9+j
        F.box(n,'Estaño',s,s+.052,4.55,5.06,ROOF+.09,ROOF+.263)
    for j in range(21):
        s = 1.05+j*1.24
        F.box(n,'Grano',s,s+.025,.27,7.42,ROOF,ROOF+.018)
    for part in (p,m,n):
        part.finish()


def audit(tris):
    previous, counts = None, []
    for tier, limit in enumerate((5500,11000,23000)):
        rows = [r for r in tris if r[3]<=tier]
        assert set(r[1] for r in rows)==set(kit.GROUPS)
        vertices = {v for pts,*_ in rows for v in pts}
        bounds = [(min(axis),max(axis)) for axis in zip(*vertices)]
        assert previous is None or bounds==previous
        previous = bounds
        if tier<2:
            assert all(len({tuple(round(c*100) for c in v) for v in pts})==3 for pts,*_ in rows)
        counts.append(len(rows))
        assert len(rows)<=limit, counts
    assert counts[0]<counts[1]<counts[2]
    assert bounds[2][0]==0 and isclose(bounds[2][1],TOP,abs_tol=1e-6)
    assert LOT.buffer(.000002).covers(MultiPoint([p[:2] for p in vertices]))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=BASE,heightM=TOP,foundationDepthM=PLINTH,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = Path(__file__).with_suffix('.blend').resolve()
    kit.GLB = kit.BLEND.with_suffix('.glb')
    lon,lat = PLAN['projection']['originLonLat']
    dx,dz = PLAN['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.TITLE,kit.PALETTE,kit.ANGLE = PLAN['title'],PALETTE,0
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['terrain']['license'],PLAN['originalDetails'],'See escuela.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w385872850 v2 | 2 niveles totales | altura, fachada y acceso estimados'
    scene['Origin'] = f'{X}, {Z} | {BASE} m EGM2008 | X east, Y north, Z up'
    scene['BaseMetres'] = BASE
    scene['Entrance'] = 'Justo Arosemena | XZ estimado '+str(E['xz'])
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {name}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),32
                view.view_rotation = Vector((F.v,-F.u,.28)).to_track_quat('Z','Y')
    foundation()
    portal()
    floors()
    for i in range(4):
        active()
        for level in range(D['levels']):
            elevation(i,level)
    shade()
    roof()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    triangles = list(kit.geometry())
    assert audit(triangles)==placement
    kit.export(triangles)
    print('PLACEMENT',json.dumps(placement))


if __name__=='__main__':
    build()
