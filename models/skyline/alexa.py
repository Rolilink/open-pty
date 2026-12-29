"""P.H. Alexa | C1. Rebuild the editable scene and its grouped GLB from the plan."""
import json
from math import dist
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
GROUND, SILL = D['groundM'], D['foundationDepthM']
E = D['entrance']
POD, PITCH, ROOF = D['podiumHeightM'], D['pitchM'], D['roofM']
TOP = D['heightM']
N = D['levels'] - D['podiumLevels']
assert POD == SILL + D['lobbyHeightM'] and ROOF == POD + N * PITCH
assert TOP == ROOF + D['serviceHeightM']
RING = [(x-X, Z-z) for x,z in PLAN['features'][PLAN['baseFeature']]['p'][:-1]]
LOT = Polygon(RING)
assert LOT.is_valid and not LOT.exterior.is_ccw

COLLECTIONS = ('Cimiento y rampa', 'Vestíbulo de travertino', 'Celosías y soportales',
               'Losas y cornisas', 'Vanos y marcos de ocre', 'Parasoles y herrería', 'Azotea técnica')
PALETTE = {
    'Cal': ('Paint','F4E9CF'), 'Lino': ('Paint','E6D5B6'),
    'Ocre': ('Paint','CC7C33'), 'Miel': ('Paint','E49C48'),
    'Cacao': ('Paint','744633'), 'Nogal': ('Paint','935E40'),
    'Travertino': ('Concrete','D3B594'), 'Veta': ('Concrete','BFA082'),
    'Alero': ('Concrete','F2E5CD'), 'Intrados': ('Concrete','B59D82'),
    'Umbral': ('Concrete','CDBDA5'), 'Basalto': ('Concrete','69605B'),
    'Cubierta': ('Concrete','ADA699'), 'Sombra': ('Metal','383537'),
    'Cobre': ('Metal','B57F50'), 'Bronce': ('Metal','645045'),
    'Lama': ('Metal','937D69'), 'Humo': ('Glass','3F5961'),
    'Mar': ('Glass','54757C'), 'Cielo': ('Glass','6A8990'), 'Zaguán': ('Glass','30454B')
}


class Front:
    """Clockwise ring. Stations run in OSM order and depth increases inward."""
    def __init__(self, a, b):
        self.a, self.w = a, dist(a,b)
        self.u, self.v = [(y-x)/self.w for x,y in zip(a,b)]

    def xy(self, s, d):
        return self.a[0]+s*self.u+d*self.v, self.a[1]+s*self.v-d*self.u

    def panel(self, part, mat, a, b, d, lo, hi):
        assert a < b and lo < hi
        kit.wall(part,mat,self.xy(b,d),self.xy(a,d),lo,hi)

    def cheek(self, part, mat, s, start, end, lo, hi):
        kit.wall(part,mat,self.xy(s,start),self.xy(s,end),lo,hi)

    def shelf(self, part, mat, a, b, front, back, h, down=False):
        loop = [self.xy(a,front),self.xy(a,back),self.xy(b,back),self.xy(b,front)]
        lid(part,mat,loop,h,down)

    def blade(self, part, mat, a, b, front, back, lo, hi):
        self.panel(part,mat,a,b,front,lo,hi)
        self.cheek(part,mat,a,front,back,lo,hi)
        self.cheek(part,mat,b,back,front,lo,hi)

    def block(self, part, mat, a, b, front, back, lo, hi, cap=None):
        part.prism(mat,[self.xy(a,front),self.xy(a,back),self.xy(b,back),self.xy(b,front)],lo,hi,cap)


SIDES = [Front(a,b) for _,(a,b) in kit.edges(RING)]
F = SIDES[0]
CENTER = F.w/2
L, R = CENTER-2, CENTER+2
DOOR = E['doorDepthM']
assert dist(F.xy(CENTER,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-6
assert dist((F.v,F.u),E['inwardXZ']) < 1e-10


def inset(d):
    result = []
    for i,side in enumerate(SIDES):
        prev = SIDES[i-1]
        k = d/(1 + side.u*prev.u + side.v*prev.v)
        result.append((side.a[0]+k*(prev.v+side.v),side.a[1]-k*(prev.u+side.u)))
    return result


def lid(part, mat, loop, h, down=False):
    part.face(mat,*[(*p,h) for p in (reversed(loop) if down else loop)])


def foundation():
    base = kit.Part(1,'Zapata y acceso de calle 39 Este')
    lip,run = round(E['lipM']-GROUND,6),E['rampRunM']
    assert abs(E['landingM']-GROUND-SILL)<1e-6
    assert max(row[2] for row in PLAN['terrain']['apronXZHeightM']) < E['lipM']
    lid(base,'Basalto',RING,0)
    for i,(a,b) in kit.edges(RING):
        if i:
            kit.wall(base,'Basalto',b,a,0,SILL)
    for a,b,h in [(0,L,SILL),(L,R,lip),(R,F.w,SILL)]:
        F.panel(base,'Basalto',a,b,0,0,h)
    cut = [F.xy(s,d) for s,d in [(L,0),(L,run),(R,run),(R,0)]]
    lid(base,'Umbral',[RING[0],*cut,*RING[1:]],SILL,True)
    base.face('Umbral',(*cut[0],lip),(*cut[1],SILL),(*cut[2],SILL),(*cut[3],lip))
    for s,sign in [(L,1),(R,-1)]:
        tri = [(*F.xy(s,0),lip),(*F.xy(s,0),SILL),(*F.xy(s,run),SILL)]
        base.face('Basalto',*tri[::sign])
    base.finish()


def lobby():
    hall = kit.Part(2,'Pórtico profundo y puertas de dos hojas')
    joints = kit.Part(2,'Mid Despiece de piedra y montantes')
    trim = kit.Part(2,'Near Tiradores y cielo de listones')
    head = 3.56
    F.panel(hall,'Ocre',L,R,0,head,POD-.28)
    F.shelf(hall,'Nogal',L,R,0,DOOR,head,True)
    for s,k in [(L,1),(R,-1)]:
        F.cheek(hall,'Travertino',s,*((DOOR,0) if k==1 else (0,DOOR)),SILL,head)
        for h in (.45,1.25,2.05,2.85):
            F.cheek(joints,'Veta',s+k*.016,*((DOOR,0) if k==1 else (0,DOOR)),h,h+.025)
    F.panel(hall,'Zaguán',L,R,DOOR,SILL,head)
    for off in (-1.92,-1.08,0,1.08,1.92):
        s = CENTER+off
        F.blade(hall,'Bronce',s-.046,s+.046,DOOR-.1,DOOR,SILL,head)
    F.panel(hall,'Cobre',L,R,DOOR-.12,2.78,2.89)
    for off in (-.19,.19):
        F.block(trim,'Cobre',CENTER+off-.025,CENTER+off+.025,DOOR-.15,DOOR-.1,.94,1.81)
        for h in (.97,1.75):
            F.block(trim,'Cobre',CENTER+off-.02,CENTER+off+.02,DOOR-.1,DOOR,h,h+.04)
    for i in range(15):
        a = L+.2+i*.25
        F.block(trim,'Cobre',a,a+.04,.06,DOOR-.15,head-.044,head)
    for a,b in [(L-3.55,L-.62),(R+.62,R+3.55)]:
        for j in range(1,4):
            s = a+(b-a)*j/4
            F.blade(joints,'Bronce',s-.03,s+.03,.43,.55,.5,3.7)
    for part in hall,joints,trim:
        part.finish()


def screens():
    plinth = kit.Part(3,'Pilastras de piedra y vanos ventilados')
    slats = kit.Part(3,'Mid Lamas inclinadas de bronce')
    fins = kit.Part(3,'Near Costillas y zócalos')
    for i,f in enumerate(SIDES):
        if i==0:
            openings = [(1.2,L-4.4),(L-3.55,L-.62),(R+.62,R+3.55),(R+4.4,f.w-1.2)]
        else:
            count = (0,4,4,0,1,4)[i]
            openings = [(1+(f.w-1.35)*j/count,(f.w-1.35)*(j+1)/count+.35) for j in range(count)]
        start = 0
        for j,(a,b) in enumerate(openings):
            glass = i==0 and j in (1,2)
            if i==0 and j==2:
                f.panel(plinth,'Travertino',start,L,0,SILL,POD-.28)
                start = R
            f.panel(plinth,'Travertino',start,a,0,SILL,POD-.28)
            f.panel(plinth,'Veta',a,b,0,SILL,.5)
            f.panel(plinth,'Lino',a,b,0,3.7,POD-.28)
            f.cheek(plinth,'Nogal',a,.55,0,.5,3.7)
            f.cheek(plinth,'Nogal',b,0,.55,.5,3.7)
            f.shelf(plinth,'Umbral',a,b,0,.55,.5)
            f.shelf(plinth,'Intrados',a,b,0,.55,3.7,True)
            f.panel(plinth,'Mar' if glass else 'Sombra',a,b,.55,.5,3.7)
            if not glass:
                for k in range(12):
                    h = .61+.254*k
                    part = plinth if k%3==1 else slats
                    part.face('Lama',(*f.xy(b,.09),h),(*f.xy(a,.09),h),
                              (*f.xy(a,.23),h+.14),(*f.xy(b,.23),h+.14))
                    f.panel(fins,'Bronce',a,b,.09,h-.034,h)
                for k in range(1,4):
                    s = a+(b-a)*k/4
                    f.blade(fins,'Cobre',s-.032,s+.032,.024,.085,.5,3.7)
            start = b
        f.panel(plinth,'Travertino',start,f.w,0,SILL,POD-.28)
    for part in plinth,slats,fins:
        part.finish()


# Unequal bays put a double frame near each return of the street façade.
# The very short re-entrant edge remains solid.
WEIGHTS = ((1.06,.8,1,1.24,1,.8,1.06),(1,.84,1.18,.79,1),
           (.91,1.12,.8,1.12,.91),(),(1,),(1.12,.84,1,.79,1.08))
FRAMES = {0:(3,3),1:(0,1),5:(3,4)}


def bays(i):
    weights = WEIGHTS[i]
    if not weights:
        return []
    widths = [.58]*(len(weights)-1)
    if i in FRAMES:
        first,last = FRAMES[i]
        for j in (first-1,last):
            if 0 <= j < len(widths):
                widths[j] = .86
    unit = (SIDES[i].w-2.32-sum(widths))/sum(weights)
    a, result = 1.16,[]
    for w,pier in zip(weights,widths+[0]):
        b = a+w*unit
        result.append((a,b))
        a = b+pier
    return result


BAYS = [bays(i) for i in range(6)]
BACK = .81
FACE = .085
CORNERS = inset(FACE)


def stripe(i):
    j,k = FRAMES[i]
    spans = BAYS[i]
    return (spans[j-1][1] if j else .32,spans[k+1][0] if k+1<len(spans) else SIDES[i].w-.32)


def slabs():
    plates = kit.Part(4,'Dieciséis losas de borde y dinteles')
    for level in range(N+1):
        h = POD+level*PITCH
        lid(plates,'Intrados',RING,h-.28)
        lid(plates,'Cubierta' if level==N else 'Umbral',RING,h,True)
        for i,f in enumerate(SIDES):
            if i not in FRAMES:
                f.panel(plates,'Alero',0,f.w,0,h-.28,h)
                continue
            a,b = stripe(i)
            f.panel(plates,'Alero',0,a,0,h-.28,h)
            f.panel(plates,'Alero',b,f.w,0,h-.28,h)
            if level in (0,N):
                f.panel(plates,'Ocre',a,b,0,h-.28,h)
            else:
                j,k = FRAMES[i]
                f.panel(plates,'Ocre',a,BAYS[i][j][0],0,h-.28,h)
                f.panel(plates,'Lino',BAYS[i][j][0],BAYS[i][k][1],0,h-.28,h)
                f.panel(plates,'Ocre',BAYS[i][k][1],b,0,h-.28,h)
    plates.finish()


def elevations():
    for i,f in enumerate(SIDES):
        body = kit.Part(5,f'Fachada {i+1} | jambas y paños')
        spans = BAYS[i]
        left,right = CORNERS[i],CORNERS[(i+1)%len(CORNERS)]
        if not spans:
            kit.wall(body,'Lino',right,left,POD,ROOF-.28)
            body.finish()
            continue
        first,last = FRAMES.get(i,(-2,-2))
        # Piers continue behind the opaque fascia of each floor.
        edge = left
        for j in range(len(spans)+1):
            end = f.xy(spans[j][0],FACE) if j<len(spans) else right
            accent = j in (first,last+1)
            if accent and j==0:
                corner = f.xy(.32,FACE)
                kit.wall(body,'Cal',corner,edge,POD,ROOF-.28)
                edge = corner
            if accent and j==len(spans):
                corner = f.xy(f.w-.32,FACE)
                kit.wall(body,'Cal',end,corner,POD,ROOF-.28)
                end = corner
            kit.wall(body,'Ocre' if accent else 'Cal',end,edge,POD,ROOF-.28)
            if j<len(spans):
                edge = f.xy(spans[j][1],FACE)
        for j,(a,b) in enumerate(spans):
            f.cheek(body,'Cacao',a,BACK,FACE,POD,ROOF-.28)
            f.cheek(body,'Nogal',b,FACE,BACK,POD,ROOF-.28)
            for k in range(N):
                h = POD+k*PITCH
                sill = .37 if first<=j<=last else (.66 if j%2 else .48)
                tone = ('Mar','Humo','Mar','Cielo','Mar')[(j*2+i+k//5)%5]
                f.panel(body,'Lino' if j%2 else 'Travertino',a,b,BACK,h,h+sill)
                f.panel(body,tone,a,b,BACK,h+sill,h+PITCH-.28)
        body.finish()


def details():
    for i,f in enumerate(SIDES):
        if not BAYS[i]:
            continue
        rails = kit.Part(6,f'Barandas y montantes {i+1}')
        sun = kit.Part(6,f'Mid Parasoles y jambas {i+1}')
        sash = kit.Part(6,f'Near Carpintería y pasamanos {i+1}')
        first,last = FRAMES.get(i,(-2,-2))
        for j,(a,b) in enumerate(BAYS[i]):
            accent = first<=j<=last
            w = b-a
            m = a+w*(.38 if j%2 else .62)
            # A projecting concrete brow, a tall off-centre mullion and a
            # fine rail are separately legible against the inset glass.
            for k in range(N):
                h = POD+k*PITCH
                sill = .37 if accent else (.66 if j%2 else .48)
                shade = h+2.39
                lip = .10 if accent or j%2==0 else .26
                f.shelf(sun,'Intrados',a,b,lip,BACK,shade,True)
                f.panel(sun,'Alero',a,b,lip,shade,shade+.125)
                f.shelf(sun,'Alero',a,b,lip,BACK,shade+.125)
                f.panel(rails,'Bronce',m-.036,m+.036,.724,h+sill,shade)
                f.cheek(sun,'Bronce',m-.036,.724,BACK,h+sill,shade)
                f.cheek(sun,'Bronce',m+.036,BACK,.724,h+sill,shade)
                f.panel(rails,'Sombra',a,b,.21,h+1.015,h+1.08)
                f.panel(sun,'Sombra',a,b,.76,h+sill,h+sill+.06)
                f.panel(sash,'Bronce',a,b,.755,shade-.066,shade)
                f.panel(sash,'Bronce',a,b,.767,h+2.80,h+2.91)
                for s in (a+.052,b-.052):
                    f.panel(sash,'Bronce',s-.044,s+.044,.747,h+sill+.06,shade-.066)
                s = a+w*(.69 if j%2 else .31)
                f.panel(sash,'Bronce',s-.024,s+.024,.742,h+sill+.06,shade-.066)
                f.shelf(sash,'Bronce',a,b,.21,.29,h+1.08)
                f.panel(sash,'Sombra',a,b,.24,h+.135,h+.185)
                for t in range(1,10):
                    s = a+t*w/10
                    width = .027 if t==5 else .016
                    f.panel(sash,'Sombra',s-width,s+width,.255,h if t==5 else h+.185,h+1.06)
                if accent:
                    for t in range(3):
                        s = a+.14+t*.165 if i!=5 else b-.14-t*.165
                        f.blade(sash,'Cobre',s-.035,s+.035,.32,.56,h,shade)
        rails.finish()
        sun.finish()
        sash.finish()


def roof():
    rim = kit.Part(7,'Pretil perimetral y coronación')
    height = ROOF+D['parapetM']
    inner = inset(.255)
    for i,(a,b) in kit.edges(RING):
        c,d = inner[(i+1)%len(inner)],inner[i]
        kit.wall(rim,'Cal',b,a,ROOF,height)
        kit.wall(rim,'Lino',d,c,ROOF,height)
        lid(rim,'Alero',[a,b,c,d],height,True)
    plant = kit.Part(7,'Núcleo de servicios y bancadas')
    vents = kit.Part(7,'Mid Rejillas de ventilación')
    metal = kit.Part(7,'Near Remates y nervios de cubierta')
    m = CENTER
    F.block(plant,'Lino',m-4.1,m+3.2,10,15.6,ROOF,TOP-.24)
    F.block(plant,'Alero',m-4.28,m+3.38,9.82,15.78,TOP-.24,TOP,'Cubierta')
    F.block(plant,'Ocre',m-4.1,m-2.7,9.82,10,ROOF,TOP-.24)
    for a in (m-2.2,m+.46):
        F.panel(plant,'Sombra',a,a+2.17,9.96,ROOF+.48,TOP-.65)
        for k in range(10):
            h = ROOF+.52+k*.18
            F.panel(vents,'Lama',a,a+2.17,9.87,h,h+.08)
    for s in (m-3.6,m-.8,m+2):
        F.block(plant,'Basalto',s,s+2.16,6.48,8.37,ROOF,ROOF+.24)
        F.block(plant,'Lama',s+.13,s+2.03,6.61,8.24,ROOF+.24,ROOF+1.54,'Sombra')
        for k in range(8):
            a = s+.19+k*.22
            F.block(metal,'Lama',a,a+.085,6.66,8.19,ROOF+1.54,ROOF+1.605)
            F.panel(vents,'Sombra',s+.23,s+1.93,6.58,ROOF+.39+k*.13,ROOF+.46+k*.13)
    for part in rim,plant,vents,metal:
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
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2]==(0,TOP)
    assert lot.covers(MultiPoint({p[:2] for p in vertices}))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/'alexa.blend',ROOT/'alexa.glb'
    lon,lat = PLAN['projection']['originLonLat']
    dx,dz = PLAN['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See alexa.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1574243699 v1 | 16 niveles totales | altura, fachada y acceso estimados'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Calle 39 Este | XZ estimado ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),88
    for assemble in (foundation,lobby,screens,slabs,elevations,details,roof):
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
