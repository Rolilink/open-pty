"""C1 · Hotel Latino. Six mapped levels, estimated elevations and entrance."""
import json
from math import dist, isclose
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for marker in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if marker.is_symlink() or marker.exists():
            raise SystemExit('Paused')


active()
import point as kit
from shapely import Polygon, MultiPoint

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
E = D['entrance']
GROUND, SILL = D['groundM'], D['foundationDepthM']
POD, PITCH, ROOF, TOP = (D[k] for k in ('podiumHeightM','pitchM','roofM','heightM'))
WAY = PLAN['features'][PLAN['baseFeature']]
RING = [(x-X,Z-z) for x,z in WAY['p'][:-1]]
LOT = Polygon(RING)
assert LOT.is_valid and LOT.exterior.is_ccw
assert D['levels'] == int(WAY['t']['building:levels'])
assert isclose(POD, SILL + D['lobbyHeightM'])
assert isclose(ROOF, POD + (D['levels']-D['podiumLevels'])*PITCH)
assert isclose(TOP, ROOF+D['serviceHeightM'])

COLLECTIONS = ('Zócalo y rampa','Portal de madera','Galerías y celosías',
               'Losas escalonadas','Fachadas y vanos','Balcones y aleros','Azotea técnica')
PALETTE = {
    'Piedra': ('Concrete','86776D'), 'Arena': ('Concrete','DBBEA1'),
    'Cal': ('Concrete','FFF0D7'), 'Techo': ('Concrete','B3ABA0'),
    'Sofito': ('Concrete','C7AC93'), 'Terrazo': ('Concrete','E2CEB4'),
    'Coral': ('Paint','D67861'), 'Durazno': ('Paint','F4AB87'),
    'Crema': ('Paint','F3DCC1'), 'Cedro': ('Paint','AD5F39'),
    'Caña': ('Paint','E09A5E'), 'Caoba': ('Paint','743E31'),
    'Laguna': ('Metal','197E7C'), 'Agua': ('Metal','43ADA5'),
    'Petróleo': ('Metal','155156'), 'Bronce': ('Metal','493D37'),
    'Aluminio': ('Metal','D4D6C9'), 'Zinc': ('Metal','797C78'),
    'Vidrio': ('Glass','486C77'), 'Bruma': ('Glass','678B91'),
    'Sombra': ('Glass','273D46'), 'Portal': ('Glass','32535A')
}


class Edge:
    """Station s follows the way. Positive depth d runs into the building."""
    def __init__(self,a,b):
        self.a, self.w = a, dist(a,b)
        self.u, self.v = [(j-i)/self.w for i,j in zip(a,b)]

    def xy(self,s,d):
        x,y = self.a
        return x+s*self.u-d*self.v, y+s*self.v+d*self.u

    def face(self,p,m,a,b,d,lo,hi):
        assert a < b and lo < hi
        kit.wall(p,m,self.xy(a,d),self.xy(b,d),lo,hi)

    def end(self,p,m,s,d,e,lo,hi):
        kit.wall(p,m,self.xy(s,d),self.xy(s,e),lo,hi)

    def quad(self,a,b,d,e):
        assert a < b and d < e
        return [self.xy(a,d),self.xy(b,d),self.xy(b,e),self.xy(a,e)]

    def box(self,p,m,a,b,d,e,lo,hi,cap=None):
        p.prism(m,self.quad(a,b,d,e),lo,hi,cap)

    def rib(self,p,m,a,b,d,e,lo,hi):
        self.face(p,m,a,b,d,lo,hi)
        self.end(p,m,a,e,d,lo,hi)
        self.end(p,m,b,d,e,lo,hi)


SIDES = [Edge(a,b) for _,(a,b) in kit.edges(RING)]
F = SIDES[E['edge']]
C, DOOR = E['stationM'], E['doorDepthM']
assert dist(F.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-7
assert dist((-F.v,-F.u),E['inwardXZ']) < 1e-10


def inset(d):
    corners = []
    for i,f in enumerate(SIDES):
        g = SIDES[i-1]
        t = d/(1+f.u*g.u+f.v*g.v)
        corners.append((f.a[0]-t*(f.v+g.v),f.a[1]+t*(f.u+g.u)))
    return corners


def lid(p,m,ring,h,down=False):
    p.face(m,*[(*v,h) for v in (reversed(ring) if down else ring)])


def belt(p,m,ring,lo,hi,inside=False):
    for _,(a,b) in kit.edges(ring):
        kit.wall(p,m,*( (b,a) if inside else (a,b) ),lo,hi)


def ledge(p,m,outer,inner,h,down=False):
    for i,(a,b) in kit.edges(outer):
        lid(p,m,[a,b,inner[(i+1)%4],inner[i]],h,down)


def foundation():
    p = kit.Part(1,'Zapata continua y rampa de Calle 36')
    lip,run = E['lipM']-GROUND,E['rampRunM']
    a,b = C-E['rampWidthM']/2,C+E['rampWidthM']/2
    assert isclose(GROUND+SILL,E['landingM']) and run < DOOR
    assert max(row[2] for row in PLAN['terrain']['apronXZHeightM']) < E['lipM']
    lid(p,'Piedra',RING,0,True)
    for i,(v,w) in kit.edges(RING):
        if i:
            kit.wall(p,'Piedra',v,w,0,SILL)
    for l,r,h in ((0,a,SILL),(a,b,lip),(b,F.w,SILL)):
        F.face(p,'Piedra',l,r,0,0,h)
    cut = [F.xy(s,d) for s,d in ((a,0),(a,run),(b,run),(b,0))]
    lid(p,'Terrazo',[RING[0],*cut,*RING[1:]],SILL)
    p.face('Arena',(*cut[0],lip),(*cut[3],lip),(*cut[2],SILL),(*cut[1],SILL))
    for s,sign in ((a,1),(b,-1)):
        tri = [(*F.xy(s,0),lip),(*F.xy(s,run),SILL),(*F.xy(s,0),SILL)]
        p.face('Piedra',*tri[::sign])
    p.finish()


def lobby():
    p = kit.Part(2,'Vestíbulo profundo y puertas de dos hojas')
    q = kit.Part(2,'Mid Marcos de bronce y dinteles')
    r = kit.Part(2,'Near Tapajuntas y entrepaños del portal')
    h = SILL+2.55
    # The glazing steps back again between the paired reveals.
    for a,b in ((1.7,C-1.86),(C+1.86,F.w-1.7)):
        F.face(p,'Portal',a,b,2.55,SILL,POD-.32)
        F.face(p,'Bronce',a,b,2.51,h,h+.09)
        n = round((b-a)/1.35)
        for k in range(n+1):
            s = a+k*(b-a)/n
            F.rib(q,'Bronce',s-.033,s+.033,2.46,2.55,SILL,POD-.32)
        F.rib(q,'Arena',a,b,2.42,2.55,SILL,SILL+.28)
        F.face(r,'Caña',a,b,2.405,SILL+.24,SILL+.27)
    for side in (-1,1):
        s = C+side*1.86
        F.end(p,'Cedro',s,*((2.55,DOOR) if side<0 else (DOOR,2.55)),SILL,POD-.32)
        F.rib(p,'Caoba',s-.105,s+.105,2.31,2.56,SILL,POD-.32)
        for k in range(6):
            t = 2.61+k*.17
            F.box(r,'Caña',s-.025,s+.025,t,t+.044,SILL,h)
    F.face(p,'Sombra',C-1.86,C+1.86,DOOR,SILL,POD-.32)
    for ds in (-1.19,0,1.19):
        s = C+ds
        F.rib(p,'Aluminio',s-.033,s+.033,DOOR-.065,DOOR,SILL,h)
    F.rib(p,'Laguna',C-1.86,C+1.86,DOOR-.105,DOOR,h,h+.16)
    F.box(p,'Petróleo',C-2.3,C+2.3,.24,3.61,h+.31,h+.49)
    F.rib(q,'Agua',C-2.32,C+2.32,.18,.27,h+.38,h+.5)
    for j in range(-7,8):
        s = C+j*.28
        F.rib(r,'Cedro',s-.04,s+.04,.33,3.51,h+.24,h+.32)
        lid(r,'Caña',F.quad(s-.04,s+.04,.33,3.51),h+.24,True)
    for part in (p,q,r):
        part.finish()


def arcade():
    p = kit.Part(3,'Columnata de cedro y paños de sombra')
    q = kit.Part(3,'Mid Celosías y capiteles')
    r = kit.Part(3,'Near Estrías de madera y lamas intermedias')
    hi = POD-.32
    for i,f in enumerate(SIDES):
        if i:
            a,b = (2.55 if i==1 else 1.7),f.w-(2.55 if i==3 else 1.7)
            f.face(p,'Portal',a,b,1.7,SILL,hi)
            # Close the very slightly skewed corners on their exact stations.
            start = SIDES[i-1].xy(SIDES[i-1].w-1.7,2.55 if i==1 else 1.7)
            kit.wall(p,'Bronce',start,f.xy(a,1.7),SILL,hi)
            if i==3:
                kit.wall(p,'Bronce',f.xy(b,1.7),F.xy(1.7,2.55),SILL,hi)
            n = (7 if i!=2 else 5)
            stations = [1.6+j*(f.w-3.2)/n for j in range(n+1)]
            f.rib(p,'Arena',a,b,1.52,1.7,SILL,SILL+.4)
            for j in range(1,n*2):
                s = a+(b-a)*j/(2*n)
                f.rib(q,'Bronce',s-.04,s+.04,1.57,1.7,SILL+.4,hi)
            f.face(q,'Bronce',a,b,1.56,hi-.69,hi-.61)
        else:
            stations = [1.56,C-2.55,C+2.55,12.35,15.6,f.w-1.56]
        for s in stations:
            f.box(p,'Cedro',s-.245,s+.245,.4,1.02,SILL,hi)
            f.box(q,'Caoba',s-.29,s+.29,.35,1.07,SILL,SILL+.32)
            f.box(q,'Durazno',s-.34,s+.34,.3,1.14,hi-.23,hi)
            for off in (-.17,-.085,0,.085,.17):
                f.rib(r,'Caña',s+off-.014,s+off+.014,.368,.4,SILL+.32,hi-.23)
        for j,(a,b) in enumerate(zip(stations,stations[1:])):
            if not i and j==1:
                continue
            a,b = a+.245,b-.245
            low = SILL+.49 if (i+j)%3==0 else hi-.86
            f.face(p,'Petróleo',a,b,.88,low,hi)
            for k in range(int((hi-low)/.115)):
                h = hi-.1-k*.115
                blade = q if k%2==0 else r
                f.face(blade,'Laguna' if k%2 else 'Agua',a,b,.6,h,h+.048)
                lid(blade,'Petróleo',f.quad(a,b,.6,.88),h,True)
                lid(blade,'Agua',f.quad(a,b,.6,.88),h+.048)
    for part in (p,q,r):
        part.finish()


def slabs():
    p = kit.Part(4,'Seis losas de borde escalonado')
    q = kit.Part(4,'Mid Goterones y filetes turquesa')
    for j in range(6):
        h = POD+j*PITCH
        foot,step,rim = inset(.12),inset(.068),inset(.025)
        lid(p,'Sofito',foot,h-.32,True)
        belt(p,'Coral',foot,h-.32,h-.235)
        ledge(p,'Sofito',step,foot,h-.235,True)
        belt(p,'Durazno',step,h-.235,h-.105)
        ledge(p,'Cal',rim,step,h-.105,True)
        belt(p,'Cal',rim,h-.105,h)
        lid(p,'Techo' if j==5 else 'Terrazo',rim,h)
        belt(q,'Petróleo',inset(.098),h-.313,h-.28)
        belt(q,'Crema',inset(.054),h-.155,h-.133)
    p.finish()
    q.finish()


def elevations():
    # Alternate full-height sliding lights behind loggias with raised sills.
    for level in range(1,6):
        z = POD+(level-1)*PITCH
        h = z+PITCH-.32
        tag = f' · piso {level+1}'
        p = kit.Part(5,'Vanos profundos y machones'+tag)
        q = kit.Part(5,'Mid Cercos y travesaños'+tag)
        r = kit.Part(5,'Near Junquillos y montantes'+tag)
        shade = kit.Part(6,'Viseras y antepechos'+tag)
        rail = kit.Part(6,'Mid Pasamanos y aletas'+tag)
        bars = kit.Part(6,'Near Barrotes y cantos'+tag)
        corners = inset(.34)
        for i,f in enumerate(SIDES):
            n = 5 if i%2==0 else 7
            bay = (f.w-1.56)/n
            prev = corners[i]
            for j in range(n):
                a,b = .78+j*bay+.19,.78+(j+1)*bay-.19
                c = (a+b)/2
                balcony = (j+level+i)%2==1
                d = 1.78 if balcony else .82
                sill = z+.095 if balcony else z+.78
                kit.wall(p,'Crema',prev,f.xy(a,.34),z,h)
                prev = f.xy(b,.34)
                f.end(p,'Sofito',a,.34,d,z,h)
                f.end(p,'Sofito',b,d,.34,z,h)
                f.face(p,'Coral' if balcony else 'Durazno',a,b,d,z,sill)
                f.face(p,'Vidrio' if (j+2*i+level)%3 else 'Bruma',a,b,d,sill,h-.42)
                f.face(p,'Petróleo',a,b,d,h-.42,h)
                f.face(p,'Bronce',c-.035,c+.035,d-.05,sill,h-.42)
                # A folded nose, dark soffit and a narrow highlight at the drip.
                front = .045 if balcony else .105
                f.face(shade,'Laguna',a-.15,b+.15,front,h-.36,h-.2)
                lid(shade,'Petróleo',f.quad(a-.15,b+.15,front,d),h-.36,True)
                lid(shade,'Agua',f.quad(a-.15,b+.15,front,d),h-.2)
                for s,back in ((a-.15,True),(b+.15,False)):
                    f.end(rail,'Laguna',s,*((.34,front) if back else (front,.34)),h-.36,h-.2)
                f.rib(bars,'Agua',a-.16,b+.16,front-.022,front,h-.26,h-.21)
                for s in (a+.04,b-.04):
                    f.face(q,'Bronce',s-.04,s+.04,d-.095,sill,h-.42)
                for y in (sill,h-.51):
                    f.face(q,'Bronce',a,b,d-.084,y,y+.068)
                for s in ((a+c)/2,(b+c)/2):
                    f.rib(r,'Aluminio',s-.021,s+.021,d-.066,d,sill+.068,h-.51)
                f.rib(r,'Bronce',a,b,d-.077,d,h-.93,h-.885)
                f.face(r,'Aluminio',c-.014,c+.014,d-.075,sill+.068,h-.51)
                if balcony:
                    f.face(shade,'Durazno',a,b,.34,z,z+.52)
                    kit.wall(shade,'Crema',f.xy(b,.5),f.xy(a,.5),z,z+.52)
                    lid(shade,'Cal',f.quad(a,b,.34,.5),z+.52)
                    f.box(shade,'Petróleo',a,b,.35,.455,z+1.015,z+1.085)
                    for s in (a+.08,c,b-.08):
                        f.face(shade,'Laguna',s-.027,s+.027,.37,z+.52,z+1.015)
                    for k in range(1,18):
                        if k==9:
                            continue
                        s = a+.08+(b-a-.16)*k/18
                        f.face(bars,'Petróleo',s-.015,s+.015,.391,z+.52,z+1.015)
                        kit.wall(bars,'Petróleo',f.xy(s+.015,.416),f.xy(s-.015,.416),z+.52,z+1.015)
                else:
                    f.box(rail,'Cal',a,b,.29,d,sill-.11,sill)
                    for y in (z+.2,z+.33,z+.46):
                        f.rib(bars,'Coral',a,b,d-.065,d,y,y+.035)
                if j:
                    s = a-.19
                    f.rib(rail,'Cal',s-.065,s+.065,.175,.34,z,h)
                    f.face(bars,'Durazno',s-.022,s+.022,.15,z+.05,h-.08)
            kit.wall(p,'Crema',prev,corners[(i+1)%4],z,h)
        for part in (p,q,r,shade,rail,bars):
            part.finish()


def roof():
    p = kit.Part(7,'Pretil y caseta retranqueada')
    q = kit.Part(7,'Mid Remates y conductos')
    r = kit.Part(7,'Near Rejillas y juntas de cubierta')
    h = ROOF+D['parapetM']
    outer,inner = inset(.25),inset(.48)
    belt(p,'Crema',outer,ROOF,h)
    belt(p,'Sofito',inner,ROOF,h,True)
    ledge(p,'Cal',outer,inner,h)
    belt(q,'Coral',inset(.225),h-.18,h-.09)
    belt(q,'Cal',inset(.21),h-.09,h)
    ledge(q,'Cal',inset(.21),outer,h)
    F.box(p,'Arena',6,12.4,13,18.4,ROOF,TOP-.21)
    F.box(p,'Cal',5.77,12.63,12.77,18.63,TOP-.21,TOP,'Techo')
    for a in (6.55,9.6):
        F.face(p,'Petróleo',a,a+2.2,12.98,ROOF+.45,TOP-.46)
        for k in range(10):
            y = ROOF+.49+.13*k
            F.rib(q,'Zinc',a,a+2.2,12.87,12.98,y,y+.055)
    for j in range(3):
        a = 6.1+2.37*j
        F.box(p,'Piedra',a,a+1.9,9.7,11.6,ROOF,ROOF+.22)
        F.box(p,'Zinc',a+.13,a+1.77,9.83,11.47,ROOF+.22,ROOF+1.16,'Aluminio')
        F.box(q,'Aluminio',a+.63,a+1.27,11.47,13.1,ROOF+.32,ROOF+.85)
        for k in range(9):
            s = a+.27+.16*k
            F.rib(r,'Bronce',s,s+.062,9.79,9.83,ROOF+.35,ROOF+1.03)
            F.box(r,'Zinc',s,s+.068,10,11.3,ROOF+1.16,ROOF+1.18)
    for j in range(7):
        a = 6.18+j*.98
        F.rib(r,'Sofito',a,a+.044,12.74,12.77,TOP-.21,TOP)
    for part in (p,q,r):
        part.finish()


def audit(triangles):
    bounds, counts = [], []
    lot = LOT.buffer(.000005)
    for tier in range(3):
        rows = [row for row in triangles if row[3]<=tier]
        counts.append(len(rows))
        assert {r[1] for r in rows} == set(kit.GROUPS)
        vertices = {p for pts,*_ in rows for p in pts}
        bounds.append([(min(axis),max(axis)) for axis in zip(*vertices)])
        if tier<2:
            assert all(len({tuple(round(c*100) for c in p) for p in pts})==3 for pts,*_ in rows)
    print('Triangles', counts)
    assert counts[0]<counts[1]<counts[2] and all(n<=cap for n,cap in zip(counts,(5500,11000,23000)))
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2][0]==0 and abs(bounds[0][2][1]-TOP)<1e-5
    assert lot.covers(MultiPoint({p[:2] for p in vertices}))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/'latino.blend',ROOT/'latino.glb'
    lon,lat = PLAN['projection']['originLonLat']
    dx,dz = PLAN['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See latino.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1570975111 v1 | 6 niveles totales | altura, fachada y acceso estimados'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Calle 36 | XZ estimado ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),51
    for assemble in (foundation,lobby,arcade,slabs,elevations,roof):
        active()
        assemble()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    triangles = list(kit.geometry())
    assert audit(triangles)==placement
    kit.export(triangles)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
