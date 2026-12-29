"""C1 · Referencia. Native exterior in metres, rebuilt from the sibling plan."""
import json
from math import dist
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
from shapely import Polygon, MultiPoint

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
D = PLAN['design']
E = D['entrance']
X, Z = PLAN['base']
GROUND, SILL = D['groundM'], D['foundationDepthM']
POD, PITCH, ROOF, TOP = [D[k] for k in ('podiumHeightM','pitchM','roofM','heightM')]
WAY = PLAN['features'][PLAN['baseFeature']]
RING = [(x-X,Z-z) for x,z in WAY['p'][:-1]]
LOT = Polygon(RING)
assert LOT.is_valid and LOT.exterior.is_ccw
assert ROOF == SILL + int(WAY['t']['building:levels'])*PITCH == POD + 2*PITCH
assert TOP == ROOF + D['serviceHeightM']

COLLECTIONS = ('Zócalo y umbral', 'Portal de Calle 36', 'Celosías bajas',
               'Cintas de losa', 'Marcos gemelos', 'Brise-soleil', 'Pretil y cubierta')
PALETTE = {
    'Tiza': ('Paint','F6F5EA'), 'Marfil': ('Paint','E7E6D8'),
    'Junco': ('Paint','CAD6CE'), 'Turquesa': ('Paint','46BCB4'),
    'Laguna': ('Paint','238A8A'), 'Musgo': ('Paint','19656A'),
    'Menta': ('Paint','94DCCE'), 'Sofito': ('Concrete','ACBDB5'),
    'Caliza': ('Concrete','D7D2BE'), 'Grano': ('Concrete','8B958D'),
    'Pizarra': ('Concrete','526367'), 'Azotea': ('Concrete','BBC4BD'),
    'Sombra': ('Metal','24383E'), 'Peltre': ('Metal','456068'),
    'Estaño': ('Metal','8AA3A1'), 'Plata': ('Metal','CFDBD4'),
    'Bahía': ('Glass','436778'), 'Nube': ('Glass','69909B'),
    'Tinta': ('Glass','253F4C'), 'Índigo': ('Glass','375667')
}


class Edge:
    """OSM station, inward offset and local elevation, in that order."""
    def __init__(self, a, b):
        self.a = a
        self.length = dist(a,b)
        self.u, self.v = [(q-p)/self.length for p,q in zip(a,b)]

    def xy(self, s, d):
        return self.a[0]+s*self.u-d*self.v, self.a[1]+s*self.v+d*self.u

    def face(self, part, mat, a,b,d,lo,hi):
        assert a < b and lo < hi
        kit.wall(part, mat, self.xy(a,d), self.xy(b,d), lo, hi)

    def side(self, part, mat, s,d,e,lo,hi):
        kit.wall(part, mat, self.xy(s,d), self.xy(s,e), lo, hi)

    def shelf(self, part, mat, a,b,d,e,h):
        part.face(mat, *((*self.xy(s,t),h) for s,t in ((a,d),(b,d),(b,e),(a,e))))

    def block(self, part, mat, a,b,d,e,lo,hi,cap=None):
        assert a < b and d < e
        part.prism(mat,[self.xy(s,t) for s,t in ((a,d),(b,d),(b,e),(a,e))],lo,hi,cap)

    def recess(self, part, a,b,d,lo,hi):
        self.side(part,'Junco',a,0,d,lo,hi)
        self.side(part,'Junco',b,d,0,lo,hi)
        self.shelf(part,'Marfil',a,b,0,d,lo)
        self.shelf(part,'Sofito',a,b,d,0,hi)


EDGES = [Edge(a,b) for _,(a,b) in kit.edges(RING)]
F = EDGES[5]
C = F.length/2
A, B = C-E['widthM']/2, C+E['widthM']/2
assert dist(F.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-6
assert dist((-F.v,-F.u),E['inwardXZ']) < 1e-9


def entry():
    base = kit.Part(1,'Plano inclinado y descanso')
    port = kit.Part(2,'Pórtico excavado')
    jamb = kit.Part(2,'Mid Tapajuntas y paños fijos')
    ribs = kit.Part(2,'Near Nervios del intradós')
    lip, level = E['lipM']-GROUND, E['landingM']-GROUND
    run, depth = E['rampRunM'], E['doorDepthM']
    ceiling = POD-.52
    F.face(base,'Grano',A,B,0,0,lip)
    base.face('Caliza', *((*F.xy(s,d),h) for s,d,h in
                         ((A,0,lip),(B,0,lip),(B,run,level),(A,run,level))))
    F.shelf(base,'Caliza',A,B,run,depth+.08,level)
    F.side(port,'Musgo',A,0,depth,0,ceiling)
    F.side(port,'Musgo',B,depth,0,0,ceiling)
    F.shelf(port,'Sofito',A,B,depth,0,ceiling)
    F.face(port,'Tiza',A,B,0,ceiling,POD-.27)
    F.face(port,'Tinta',A,B,depth,level,ceiling)
    for s in (A,B-.33):
        F.block(port,'Turquesa',s,s+.33,.025,.72,0,ceiling)
        F.block(port,'Marfil',s+.04,s+.29,1.25,1.56,0,ceiling)
        for k in range(4):
            t = s+.04+.07*k
            F.face(jamb,'Menta',t,t+.028,.01,.8,ceiling-.05)
    for offset in (-2.16,-1.12,0,1.12,2.16):
        s = C+offset
        F.block(port,'Plata',s-.034,s+.034,depth-.075,depth,level,ceiling)
    F.block(port,'Estaño',A,B,depth-.08,depth-.01,level+2.3,level+2.39)
    for a,b in ((A+.19,C-1.17),(C+1.17,B-.19)):
        F.face(jamb,'Bahía',a,b,depth-.02,level+.21,level+2.25)
    for k in range(17):
        s = A+.51+.22*k
        F.block(ribs,'Plata',s,s+.045,.15,depth-.15,ceiling-.065,ceiling)
    for part in (base,port,jamb,ribs):
        part.finish()


def structure():
    plinth = kit.Part(1,'Basamento continuo')
    bands = kit.Part(4,'Cantos blancos y juntas oscuras')
    walls = kit.Part(4,'Medianeras ciegas')
    for i,f in enumerate(EDGES):
        w = f.length
        for a,b in ([(0,A),(B,w)] if i==5 else [(0,w)]):
            f.face(plinth,'Pizarra',a,b,0,0,SILL+.16)
            f.face(plinth,'Grano',a,b,0,SILL+.16,SILL+.29)
        for h in (POD,POD+PITCH,ROOF):
            f.face(bands,'Peltre',0,w,0,h-.27,h-.20)
            f.face(bands,'Tiza',0,w,0,h-.20,h)
        if i in (1,2,3):
            for lo,hi in ((SILL+.29,POD),(POD,POD+PITCH),(POD+PITCH,ROOF)):
                f.face(walls,'Marfil',0,w,0,lo,hi-.27)
    plinth.face('Grano',*((x,y,0) for x,y in reversed(RING)))
    for h in (POD,ROOF):
        bands.face('Azotea',*((x,y,h) for x,y in RING))
    for part in (plinth,bands,walls):
        part.finish()


def spans(start,end,count,gap):
    step = (end-start)/count
    return [(start+i*step+gap/2,start+(i+1)*step-gap/2) for i in range(count)]


def upper(index):
    f = EDGES[index]
    w = f.length
    frame = kit.Part(5,f'Marcos dobles · {index}')
    sun = kit.Part(6,f'Parasoles de agua · {index}')
    bars = kit.Part(5,f'Mid Montantes · {index}')
    tips = kit.Part(6,f'Mid Aletas · {index}')
    detail = kit.Part(5,f'Near Galces · {index}')
    trim = kit.Part(6,f'Near Vierteaguas · {index}')
    for floor,h in enumerate((POD,POD+PITCH)):
        low, high = h+.62, h+2.82
        f.face(frame,'Marfil',0,w,0,h,h+.14)
        f.face(frame,'Junco',0,w,0,h+.14,low)
        f.face(frame,'Tiza',0,w,0,high,h+PITCH-.27)
        prev = 0
        for j,(a,b) in enumerate(spans(.54,w-.54,8 if index==5 else 2,.34)):
            m = (a+b)/2
            f.face(frame,'Tiza',prev,a,0,low,high)
            prev = b
            f.recess(frame,a,b,.69,low,high)
            f.block(frame,'Marfil',m-.09,m+.09,.075,.69,low,high)
            for k,(left,right) in enumerate(((a,m-.09),(m+.09,b))):
                shade = ('Bahía','Nube','Índigo','Bahía')[(j+k+floor)%4]
                f.face(frame,shade,left,right,.69,low,high)
                u = (left+right)/2
                f.block(bars,'Peltre',u-.026,u+.026,.59,.685,low,high)
                f.block(bars,'Peltre',left,right,.57,.59,h+2.14,h+2.2)
                f.face(bars,'Tinta',left,right,.584,h+2.2,high)
                for s in (left,right-.048):
                    f.block(detail,'Plata',s,s+.048,.57,.69,low,h+2.14)
                for y in (low+.07,h+2.06):
                    f.block(detail,'Estaño',left+.048,right-.048,.54,.575,y,y+.045)
                for s in (left+.19,right-.24):
                    f.block(trim,'Peltre',s,s+.05,.42,.48,h+2.23,high)
            f.block(sun,'Laguna',a,b,.015,.68,h+2.35,h+2.47,'Menta')
            f.block(sun,'Turquesa',a,b,.015,.68,h+2.61,h+2.74,'Menta')
            f.block(tips,'Musgo',a,b,.08,.68,low+.02,low+.11,'Turquesa')
            for s in (a,b-.085):
                f.block(tips,'Marfil',s,s+.085,.09,.56,low+.11,h+2.35)
            for y in (h+2.35,h+2.61):
                f.block(trim,'Menta',a,b,.002,.018,y+.066,y+.092)
        f.face(frame,'Tiza',prev,w,0,low,high)
    for part in (frame,sun,bars,tips,detail,trim):
        part.finish()


def podium(index):
    f = EDGES[index]
    w = f.length
    core = kit.Part(3,f'Vanería baja · {index}')
    screen = kit.Part(3,f'Mid Lamas de zócalo · {index}')
    bead = kit.Part(3,f'Near Cercos y costillas · {index}')
    lo, hi = SILL+.29, POD-.27
    fields = [(0,A,4),(B,w,4)] if index==5 else [(0,w,2)]
    for left,right,count in fields:
        prev = left
        for j,(a,b) in enumerate(spans(left+.54,right-.54,count,.42)):
            f.face(core,'Caliza',prev,a,0,lo,hi)
            prev = b
            f.recess(core,a,b,.78,lo,hi)
            # The grille faces the nearest end of the bar.
            m = a+(b-a)*(.35 if left==0 else .65)
            (g,r),(x,y) = ((a,m),(m,b)) if left==0 else ((m,b),(a,m))
            f.face(core,'Sombra',g,r,.78,lo,hi)
            f.face(core,'Índigo' if j%2 else 'Bahía',x,y,.78,lo,hi)
            f.block(core,'Tiza',m-.075,m+.075,.03,.76,lo,hi)
            f.block(core,'Peltre',x,y,.61,.74,hi-.60,hi-.51)
            f.block(core,'Plata',(x+y)/2-.032,(x+y)/2+.032,.64,.78,lo,hi-.60)
            for k in range(6):
                z = lo+.16+k*.40
                f.block(core,'Laguna',g+.08,r-.08,.11,.44,z,z+.12,'Turquesa')
                f.block(screen,'Turquesa',g+.08,r-.08,.16,.46,z+.20,z+.285,'Menta')
                for s in (g+.10,r-.15):
                    f.block(bead,'Peltre',s,s+.05,.44,.75,z+.01,z+.09)
            for s in (g,r-.08):
                f.block(screen,'Musgo',s,s+.08,.085,.68,lo,hi)
            f.block(screen,'Pizarra',x,y,.44,.76,lo,lo+.22)
            f.block(screen,'Tiza',x,y,.035,.63,hi-.48,hi-.35)
            for s in (x+.08,y-.13):
                f.block(bead,'Plata',s,s+.05,.59,.74,lo+.22,hi-.60)
            for k in range(5):
                s = x+.11+k*(y-x-.25)/4
                f.block(bead,'Estaño',s,s+.032,.53,.67,hi-.35,hi)
        f.face(core,'Caliza',prev,right,0,lo,hi)
    for part in (core,screen,bead):
        part.finish()


def roof():
    rim = kit.Part(7,'Pretil escalonado')
    plant = kit.Part(7,'Volúmenes de cubierta')
    vent = kit.Part(7,'Mid Rejillas y juntas')
    cap = kit.Part(7,'Near Tapas y lamas de cubierta')
    h = ROOF+D['parapetM']
    inset = list(LOT.buffer(-.23,join_style='mitre').exterior.coords)[:-1]
    assert len(inset)==len(RING)
    inner = [min(inset,key=lambda q:dist(p,q)) for p in RING]
    for i,(a,b) in kit.edges(RING):
        u,v = inner[i-1], inner[i]
        kit.wall(rim,'Junco',a,b,ROOF,h-.12)
        kit.wall(rim,'Tiza',a,b,h-.12,h)
        kit.wall(rim,'Grano',v,u,ROOF,h)
        rim.face('Tiza',(*a,h),(*b,h),(*v,h),(*u,h))
    a,b = C-3.8,C+2.2
    F.block(plant,'Marfil',a,b,3.55,6.43,ROOF,TOP-.2)
    F.block(plant,'Tiza',a-.28,b+.28,3.27,6.71,TOP-.2,TOP)
    for s in (a+.43,a+3.23):
        F.face(plant,'Sombra',s,s+2.34,3.53,ROOF+.18,TOP-.35)
        for k in range(6):
            z = ROOF+.23+.13*k
            F.block(vent,'Estaño',s,s+2.34,3.44,3.53,z,z+.048)
    for s in (C+4,C+6.1,C+8.2):
        F.block(plant,'Grano',s,s+1.8,4.25,5.87,ROOF,ROOF+.15)
        F.block(plant,'Plata',s+.11,s+1.69,4.36,5.76,ROOF+.15,ROOF+1.07,'Sombra')
        for k in range(8):
            t = s+.19+k*.184
            F.block(cap,'Estaño',t,t+.077,4.45,5.67,ROOF+1.07,ROOF+1.13)
            z = ROOF+.25+.094*k
            F.face(vent,'Peltre',s+.21,s+1.59,4.35,z,z+.048)
    for part in (rim,plant,vent,cap):
        part.finish()


def audit(rows):
    bounds, counts = [], []
    lot = LOT.buffer(.000005)
    for tier in range(3):
        subset = [row for row in rows if row[3]<=tier]
        counts.append(len(subset))
        assert {row[1] for row in subset} == set(kit.GROUPS)
        pts = {p for tri,*_ in subset for p in tri}
        bounds.append([(min(axis),max(axis)) for axis in zip(*pts)])
        if tier<2:
            assert all(len({tuple(round(x*100) for x in p) for p in tri})==3 for tri,*_ in subset)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and all(n<=cap for n,cap in zip(counts,(5500,11000,23000)))
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2][0]==0 and abs(bounds[0][2][1]-TOP)<1e-5
    assert lot.covers(MultiPoint([p[:2] for p in pts]))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(x,4) for x in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/'referencia.blend',ROOT/'referencia.glb'
    lon,lat = PLAN['projection']['originLonLat']
    dx,dz = PLAN['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See referencia.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w385871401 v2 | 3 niveles totales | altura, fachada y acceso estimados'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Calle 36 | XZ estimado ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),46
    structure()
    entry()
    for index in (0,4,5,6):
        active()
        podium(index)
        upper(index)
    roof()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    rows = list(kit.geometry())
    assert audit(rows)==placement
    kit.export(rows)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
