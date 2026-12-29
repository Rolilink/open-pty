"""P.H. Bella Vista · C1. Run with .venv-blender/bin/python -B.
© OpenStreetMap contributors ODbL-1.0. See bellavista.plan.json for
revisions, estimated dimensions and DSM notices. Original details CC0 1.0.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for marker in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from point import Part, wall, edges
import shapely as sh

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
ID = PLAN['id']
X,Z = PLAN['base']
D = PLAN['design']
GROUND,SILL = D['groundM'],D['foundationDepthM']
DECK,PITCH = D['podiumHeightM'],D['pitchM']
TOP,ROOF = D['heightM'],D['roofSlabM']
N = D['levels'] - D['podiumLevels']
assert abs(DECK+N*PITCH-ROOF)<1e-6 and abs(TOP-ROOF-D['roofScreenM'])<1e-6
ENTRY = D['entrance']
LAND = round(ENTRY['landingM']-GROUND,6)
DOOR,RUN = ENTRY['doorDepthM'],ENTRY['rampLengthM']
COLLECTIONS = ('Basamento y rampa','Vestíbulo sur','Celosías del zócalo',
               'Losas y vuelos','Fachadas de jade','Barandas y aletas','Coronación')
PALETTE = {
    'Lava': ('Concrete','525e61'), 'Caliza': ('Concrete','d7d0be'),
    'Arena': ('Concrete','e9dfc7'), 'Cubierta': ('Concrete','b4bfba'),
    'Marfil': ('Paint','faf8ee'), 'Niebla': ('Paint','dbe5dc'),
    'Sofito': ('Paint','a4b8b3'), 'Ocre': ('Paint','d99a43'),
    'Petróleo': ('Metal','193b42'), 'Bronce': ('Metal','976539'),
    'Peltre': ('Metal','658182'), 'Aluminio': ('Metal','bfd1c9'),
    'Jade': ('Glass','8bc9bd'), 'Menta': ('Glass','afdbce'),
    'Laguna': ('Glass','549998'), 'Umbría': ('Glass','254b54'),
    'Ámbar': ('Glass','ffdb98'), 'Pino': ('Glass','366e72'),
}


def outline(key):
    p = PLAN['features'][PLAN[key]]['p']
    assert p[0]==p[-1]
    return [(round(x-X,4),round(Z-z,4)) for x,z in p[:-1]]


class Edge:
    """Local coordinates along a counterclockwise edge, positive depth inward."""
    def __init__(self,a,b):
        self.a = a
        self.w = dist(a,b)
        self.u,self.v = ((q-p)/self.w for p,q in zip(a,b))

    def xy(self,s,d):
        x,y = self.a
        return x+s*self.u-d*self.v,y+s*self.v+d*self.u

    def panel(self,p,c,l,r,d,lo,hi):
        assert l<r and lo<hi
        wall(p,c,self.xy(l,d),self.xy(r,d),lo,hi)

    def section(self,p,c,l,r,d,back,lo,hi,side=None,solid=False):
        assert l<r and d<back and lo<hi
        q = [self.xy(s,t) for s,t in ((l,d),(r,d),(r,back),(l,back))]
        if solid:
            p.prism(c,q,lo,hi,side)
        else:
            for i in (3,0,1):
                wall(p,side if i and side else c,q[i],q[(i+1)%4],lo,hi)


def inset(loop,d):
    # Intersect successive inward parallels without simplifying the little jog.
    lines = [Edge(a,b) for _,(a,b) in edges(loop)]
    result = []
    for i,e in enumerate(lines):
        f = lines[i-1]
        result.append(e.xy(d*(e.v*f.u-e.u*f.v)/(1+e.u*f.u+e.v*f.v),d))
    assert sh.Polygon(result).is_valid and sh.Polygon(loop).contains(sh.Polygon(result))
    return result


def belt(p,c,loop,lo,hi):
    for _,(a,b) in edges(loop):
        wall(p,c,a,b,lo,hi)


def rim(p,c,outer,inner,h,down=False):
    for i in range(len(outer)):
        q = outer[i-1],outer[i],inner[i],inner[i-1]
        p.face(c,*((*v,h) for v in (q[::-1] if down else q)))


def cap(p,c,loop,h,down=False):
    for tri in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        q = list(tri.exterior.coords)[:-1]
        p.face(c,*((*v,h) for v in (q[::-1] if tri.exterior.is_ccw==down else q)))


main = outline('baseFeature')
LOT = [main[1],main[0],*main[:1:-1]]
SHAFT = outline('towerFeature')
assert all(sh.Polygon(q).exterior.is_ccw for q in (LOT,SHAFT))
assert sh.Polygon(SHAFT).union(sh.Polygon(outline('podiumFeature'))).equals(sh.Polygon(LOT))
FRONT = Edge(*LOT[:2])
C = dist(LOT[0],(ENTRY['xz'][0]-X,Z-ENTRY['xz'][1]))
assert dist(FRONT.xy(C,0),(ENTRY['xz'][0]-X,Z-ENTRY['xz'][1]))<1e-7
assert dist((-FRONT.v,-FRONT.u),ENTRY['inwardXZ'])<1e-8
L,R = C-ENTRY['widthM']/2,C+ENTRY['widthM']/2


def foundation():
    p = Part(1,'Zapata y umbral continuo')
    f = FRONT
    cap(p,'Lava',LOT,0,True)
    for i,(a,b) in edges(LOT):
        if i:
            wall(p,'Lava',a,b,0,SILL)
    f.panel(p,'Lava',0,L,0,0,SILL)
    f.panel(p,'Lava',R,f.w,0,0,SILL)
    end = DOOR+.32
    a,b,c,d = (f.xy(s,t) for s,t in ((L,0),(L,end),(R,end),(R,0)))
    cap(p,'Caliza',[LOT[0],a,b,c,d,*LOT[1:]],SILL)
    samples = PLAN['terrain']['apronXZHeightM']
    # Course the lip to three adjusted surface samples. Flatten both halves
    # into a single landing well before the glass, continuing under the door.
    heights = [round(row[2]-GROUND+.014,2) for row in samples[2::-1]]
    for i,(l,r) in enumerate(((L,C),(C,R))):
        h,k = heights[i:i+2]
        x,y = f.xy(l,0),f.xy(r,0)
        u,v = f.xy(l,RUN),f.xy(r,RUN)
        p.face('Lava',(*x,0),(*y,0),(*y,k),(*x,h))
        p.face('Arena',(*x,h),(*y,k),(*v,LAND))
        p.face('Arena',(*x,h),(*v,LAND),(*u,LAND))
    p.face('Arena',*((*f.xy(s,t),LAND) for s,t in ((L,RUN),(R,RUN),(R,end),(L,end))))
    for i,s in ((0,L),(2,R)):
        q = [(*f.xy(s,0),heights[i]),(*f.xy(s,RUN),LAND),(*f.xy(s,RUN),SILL),(*f.xy(s,0),SILL)]
        p.face('Caliza',*(q if i==0 else q[::-1]))
    for x,y in ((f.xy(L,RUN),b),(b,c),(c,f.xy(R,RUN))):
        wall(p,'Caliza',x,y,LAND,SILL)
    p.finish()


def lobby():
    f = FRONT
    p = Part(2,'Pórtico de doble marco y puertas')
    m = Part(2,'Mid Travesaños del vestíbulo')
    n = Part(2,'Near Tapajuntas y plafón')
    soffit = DECK-.38
    # Wrap the whole one-storey plinth including both returns at the wing.
    inner = inset(LOT,.68)
    belt(p,'Marfil',LOT,soffit,DECK)
    cap(p,'Cubierta',LOT,DECK)
    cap(p,'Arena',LOT,soffit,True)
    for i,(a,b) in edges(inner):
        if not i:
            continue
        e = Edge(a,b)
        w = e.w
        e.panel(p,'Pino' if w>4 else 'Caliza',0,w,0,SILL,soffit)
        if w<4:
            continue
        e.panel(m,'Petróleo',.12,w-.12,-.07,SILL,SILL+.52)
        bays = round(w/3)
        for j in range(1,bays):
            s = w*j/bays
            e.section(p,'Niebla',s-.17,s+.17,-.59,0,SILL,soffit,'Sofito')
        for j in range(bays):
            s = w*(j+.5)/bays
            e.section(n,'Aluminio',s-.034,s+.034,-.1,0,SILL,soffit)
            e.panel(n,'Laguna',s-.54,s+.54,-.04,soffit-.65,soffit-.08)
    for a,b in ((inner[0],f.xy(L,.68)),(f.xy(R,.68),inner[1])):
        wall(p,'Jade',a,b,SILL,soffit)
    for i,s in enumerate((L,R)):
        a,b = f.xy(s,.68),f.xy(s,DOOR)
        wall(p,'Ámbar',*((b,a) if i else (a,b)),LAND,soffit)
        l,r = (s-.5,s) if not i else (s,s+.5)
        f.section(p,'Marfil',l,r,.06,.68,SILL,soffit,'Caliza')
        f.section(m,'Bronce',l+.1,r-.1,.025,.06,SILL,soffit)
        for t in (1.15,2.45,3.75):
            f.section(n,'Bronce',s-.045,s+.045,t,t+.08,LAND,soffit,solid=True)
    f.panel(p,'Ámbar',L,R,DOOR+.035,LAND,soffit)
    f.panel(p,'Laguna',C-1.28,C+1.28,DOOR,LAND,LAND+2.8)
    for s in (L+.045,C-1.28,C,C+1.28,R-.045):
        f.section(p,'Petróleo',s-.04,s+.04,DOOR-.019,DOOR+.035,LAND,soffit)
    for h in (LAND+2.8,soffit-.46):
        f.section(m,'Petróleo',L,R,DOOR-.12,DOOR,h,h+.09,solid=True)
    f.section(p,'Ocre',L-.5,R+.5,.045,1.12,soffit-.54,soffit,'Arena',True)
    for j in range(12):
        s = L+.12+j*.36
        f.section(n,'Caliza',s,s+.075,1.15,DOOR-.16,soffit-.09,soffit,solid=True)
    for l,r in ((.95,7.9),(8.3,L-.56),(R+.58,f.w-.96)):
        for j in range(5):
            s = l+(r-l)*j/4
            f.section(m,'Petróleo',s-.045,s+.045,.53,.68,SILL,soffit)
        f.section(p,'Caliza',l,r,.16,.68,SILL,SILL+.45,solid=True)
        f.panel(n,'Menta',l,r,.62,soffit-.61,soffit-.11)
    for part in (p,m,n):
        part.finish()


def screens():
    p = Part(3,'Bastidores del cuarto de servicio')
    m = Part(3,'Mid Lamas horizontales')
    n = Part(3,'Near Labios de aluminio')
    f = FRONT
    for s in (.9,4.4,7.9):
        f.section(p,'Marfil',s-.13,s+.13,.08,.53,SILL,DECK-.38,'Sofito')
    for l,r in ((1.04,4.26),(4.54,7.76)):
        f.panel(p,'Petróleo',l,r,.51,SILL+.46,DECK-.4)
        for j in range(16):
            h = SILL+.54+j*.208
            f.section(m if j%2 else p,'Peltre',l,r,.21,.5,h,h+.092,'Aluminio',True)
            f.panel(n,'Aluminio',l,r,.185,h+.067,h+.097)
    for part in (p,m,n):
        part.finish()


BROW = inset(SHAFT,.045)
SKIN = inset(SHAFT,1.04)
WINGS = (0,4,7,11)
ENDS = (6,12)


def gallery(i,j,e,z,hi,p,m,n):
    # Deep galleries on the two shoulders of each cleft. The divider
    # shifts every three floors and the outer fin picks up sparse ochre bands.
    w = e.w
    side = i in ENDS
    flip = i in (4,11,12)
    count = 12 if side else round(w/1.36)
    bay = w/count
    left = .22 if not flip else bay
    right = w-bay if not flip else w-.22
    post = left if flip else right
    accent = (j in (2,8,14) if flip else j in (5,11,17)) and not side
    e.section(p,'Ocre' if accent else 'Marfil',post-.16,post+.16,-.91,0,z,hi,'Sofito')
    if side:
        left,right = 3*bay,w-3*bay
    # Rail glazing, continuous dark coping and recessed lower channel.
    e.panel(p,'Laguna' if (i+j//3)%3 else 'Pino',left,right,-.84,z,z+.98)
    e.section(p,'Petróleo',left,right,-.925,-.79,z+.98,z+1.085,solid=True)
    e.panel(m,'Petróleo',left,right,-.92,z+.045,z+.115)
    for s in (left,right):
        if abs(s-post)>.18:
            e.section(n,'Petróleo',s-.035,s+.035,-.9,0,z,z+1.08,solid=True)
    e.panel(n,'Aluminio',left,right,-.94,z+1.052,z+1.083)
    e.panel(m,'Umbría',.04,w-.04,-.044,hi-.28,hi-.025)
    for k in range(1,count):
        s = k*bay
        if abs(s-post)<.18:
            continue
        target = p if i in (0,4) and k==count//2 else m if k%2==0 else n
        e.section(target,'Petróleo',s-.036,s+.036,-.145,0,z,hi,'Peltre')
        if left<s<right:
            e.panel(n,'Petróleo',s-.031,s+.031,-.895,z+.1,z+.99)
    for k in range(count):
        s = k*bay
        if (k+i+j//2)%3==0:
            e.panel(n,'Menta',s+.05,s+bay-.05,-.025,z+.16,hi-.32)
    # Vertical sun fins shade both ends of the shorter return galleries.
    if side:
        for k in (1,2,count-2,count-1):
            s = k*bay+.19
            e.section(m,'Marfil',s-.065,s+.065,-.79,0,z,hi,'Niebla')
            e.section(n,'Aluminio',s+.19,s+.24,-.62,0,z,hi,'Peltre')
    else:
        e.section(n,'Petróleo',left,right,-.89,-.8,z+.035,z+.112,solid=True)
        s = (left+right)/2 + (.42 if (j//3)%2 else -.42)
        e.section(n,'Niebla',s-.052,s+.052,-.76,0,z,hi,'Sofito')


def tower():
    for j in range(N):
        z = DECK+j*PITCH
        hi = z+PITCH-.275
        label = f' · nivel {j+2:02}'
        slab = Part(4,'Visera partida'+label)
        glass = Part(5,'Paños y juntas de sombra'+label)
        p = Part(6,'Antepechos y quiebrasoles'+label)
        m = Part(6,'Mid Pasamanos y jambas'+label)
        n = Part(5,'Near Perfiles y reflejos'+label)
        rim(slab,'Sofito',BROW,SKIN,hi,True)
        if j<N-1:
            rim(slab,'Caliza',BROW,SKIN,z+PITCH)
        for i,(a,b) in edges(SKIN):
            e = Edge(a,b)
            w = e.w
            seam = i in (2,9)
            color = 'Petróleo' if seam else 'Marfil'
            wall(slab,color,BROW[i],BROW[(i+1)%len(BROW)],hi,z+PITCH)
            if i in WINGS+ENDS:
                wall(glass,'Jade' if i in WINGS else 'Laguna',a,b,z,hi)
                gallery(i,j,e,z,hi,p,m,n)
                # The shadow groove stops at the vertical return.
                t = Edge(BROW[i],BROW[(i+1)%len(BROW)])
                t.panel(n,'Niebla',.16,t.w-.16,-.018,hi+.035,hi+.088)
            elif seam:
                wall(glass,'Umbría',a,b,z,hi)
                e.section(p,'Peltre',w/2-.15,w/2+.15,-.77,0,z,hi,'Petróleo')
                for s in (w*.25,w*.75):
                    e.panel(m,'Pino',s-.69,s+.69,-.06,z+.52,hi-.3)
                    e.section(n,'Aluminio',s-.03,s+.03,-.14,-.06,z+.52,hi-.3)
            else:
                wall(glass,'Niebla' if i==5 else 'Pino',a,b,z,hi)
                if w>2:
                    e.section(m,'Caliza',.16,.58,-.62,0,z,hi,'Sofito')
                    for s in (1.14,1.56,1.98):
                        e.section(n,'Peltre',s,s+.065,-.38,0,z,hi,'Petróleo')
        for part in (slab,glass,p,m,n):
            part.finish()


def roof():
    p = Part(7,'Pretil y espina de cubierta')
    m = Part(7,'Mid Bancadas de ventilación')
    n = Part(7,'Near Rejillas de extracción')
    cap(p,'Cubierta',BROW,ROOF)
    inner = inset(SHAFT,.285)
    belt(p,'Marfil',BROW,ROOF,ROOF+.81)
    belt(p,'Sofito',inner[::-1],ROOF,ROOF+.81)
    rim(p,'Niebla',BROW,inner,ROOF+.81)
    # A slim offset equipment screen and two lower vent banks in the
    # transverse strip linking the two lobes, clear of the central cuts.
    f = Edge(*SHAFT[:2])
    f.section(p,'Peltre',7.1,20.5,7.8,10.2,ROOF,TOP-.48,'Cubierta',True)
    f.section(p,'Petróleo',6.96,20.64,7.66,10.34,TOP-.48,TOP-.27,solid=True)
    f.section(p,'Marfil',6.7,20.9,7.4,10.6,TOP-.27,TOP,solid=True)
    for s in (4.35,21.9):
        f.section(p,'Sofito',s,s+1.72,6.7,11.7,ROOF,ROOF+1.25,'Aluminio',True)
        for j in range(3):
            d = 6.98+j*1.56
            f.section(m,'Petróleo',s+.18,s+1.54,d,d+1.3,ROOF+1.25,ROOF+1.41,solid=True)
            for k in range(7):
                u = s+.24+k*.192
                f.section(n,'Aluminio',u,u+.083,d+.05,d+1.25,ROOF+1.41,ROOF+1.48,solid=True)
    for j in range(12):
        s = 7.32+1.16*j
        f.section(m,'Niebla',s,s+.12,7.52,7.8,ROOF,TOP-.48,'Petróleo')
    for h in range(9):
        f.panel(n,'Petróleo',7.22,20.38,7.75,ROOF+.34+h*.2,ROOF+.42+h*.2)
    for part in (p,m,n):
        part.finish()


def audit(tris):
    counts, bounds = [], []
    for tier in range(3):
        rows = [t for t in tris if t[3]<=tier]
        counts.append(len(rows))
        coords = set(pt for pts,*_ in rows for pt in pts)
        bounds.append([(min(axis),max(axis)) for axis in zip(*coords)])
        assert {t[1] for t in rows} == set(kit.GROUPS)
        assert all(len({tuple(round(c*100) for c in pt) for pt in pts})==3 for pts,*_ in rows)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2]==(0,TOP)
    # Test whole projected triangles, including any bridge over a concavity.
    for loop,lower in ((LOT,-1),(SHAFT,DECK+.001)):
        domain = sh.Polygon(loop).buffer(.000005 if loop==LOT else -.008)
        sh.prepare(domain)
        xy = [[pt[:2] for pt in pts] for pts,*_ in tris if max(pt[2] for pt in pts)>lower]
        shapes = sh.convex_hull(sh.multipoints(xy))
        bad = shapes[~sh.covers(domain,shapes)]
        assert not len(bad),(len(bad),bad[0])
    assert all(n<=budget for n,budget in zip(counts,(5500,11000,23000))),counts
    a,b,c,d = sh.Polygon(LOT).bounds
    return dict(id=ID,x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT / (ID+'.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See bellavista.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w382572620 v3 total 20, w1431075073 v1 one level, w1431075072 v1 count unknown | height, floor allocation and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated south threshold XZ ' + str(ENTRY['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),101
                view.view_rotation = Vector((.065,.997,-.08)).to_track_quat('-Z','Y')
    for assemble in (foundation,lobby,screens,tower,roof):
        active()
        assemble()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris)==placement
    kit.export(tris)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
