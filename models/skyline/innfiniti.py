"""Hotel Innfiniti · C1 · .venv-blender/bin/python -B models/skyline/innfiniti.py
© OpenStreetMap contributors ODbL-1.0. Terrain and way revisions in
innfiniti.plan.json. Original estimated details only CC0 1.0.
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
from shapely import Polygon, constrained_delaunay_triangles

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
ID = PLAN['id']
X, Z = PLAN['base']
D = PLAN['design']
GROUND, SILL = D['groundM'], D['foundationDepthM']
FIRST, PITCH, DECK = D['firstSlabM'], D['pitchM'], D['podiumHeightM']
TOP = D['heightM']
ROOF = TOP - D['roofScreenM']
ENTRY = D['entrance']
N = D['levels'] - D['podiumLevels']
assert abs(DECK + N*PITCH - ROOF) < 1e-6
assert abs(FIRST + (D['podiumLevels']-1)*PITCH - DECK) < 1e-6


COLLECTIONS = ('Basamento y umbral', 'Portal de Calle 33', 'Celosías del podio',
               'Losas y balcones', 'Paños de cristal', 'Espina de sombra', 'Coronación')
PALETTE = {
    'Roca': ('Concrete','536272'), 'Caliza': ('Concrete','d2c6ac'),
    'Piedra': ('Concrete','acada5'), 'Azotea': ('Concrete','9eacb3'),
    'Marfil': ('Paint','faf3de'), 'Perla': ('Paint','e5e5db'),
    'Alero': ('Paint','a5b8c1'), 'Abismo': ('Paint','1c3042'),
    'Pizarra': ('Paint','344d5c'), 'Caoba': ('Paint','98482b'),
    'Cobre': ('Metal','de9353'), 'Latón': ('Metal','efbf80'),
    'Plata': ('Metal','c3d4d7'), 'Grafito': ('Metal','283946'),
    'Zinc': ('Metal','708b96'), 'Noche': ('Glass','17314a'),
    'Azul': ('Glass','306085'), 'Bahía': ('Glass','487da1'),
    'Cielo': ('Glass','73a4ba'), 'Turquesa': ('Glass','478496'),
}


def outline(key):
    p = PLAN['features'][PLAN[key]]['p']
    assert p[0] == p[-1]
    loop = [(round(x-X, 4), round(Z-z, 4)) for x,z in p[:-1]]
    if not Polygon(loop).exterior.is_ccw:
        loop.reverse()
    return loop


class Edge:
    """s follows the CCW outline, d runs inward from it."""
    def __init__(self, a, b):
        self.a = a
        self.length = dist(a,b)
        self.u, self.v = ((y-x)/self.length for x,y in zip(a,b))

    def xy(self, s, d):
        x,y = self.a
        return (x + s*self.u - d*self.v, y + s*self.v + d*self.u)

    def pane(self, part, mat, l, r, d, lo, hi):
        wall(part, mat, self.xy(l,d), self.xy(r,d), lo, hi)

    def rib(self, part, mat, l, r, d, back, lo, hi, side=None, closed=False):
        assert l < r and d < back and lo < hi
        pts = [self.xy(s,t) for s,t in ((l,d),(r,d),(r,back),(l,back))]
        if closed:
            part.prism(mat, pts, lo, hi, side)
        else:
            # Open-backed section between consecutive horizontal planes.
            for i in (3,0,1):
                wall(part, side if i and side else mat, pts[i], pts[(i+1)%4], lo, hi)


def runs(loop):
    return [Edge(a,b) for _,(a,b) in edges(loop)]


def offset(loop, depth, extra=None):
    """Intersect consecutive offset lines, retaining all the small returns."""
    lines = runs(loop)
    starts = []
    for i,e in enumerate(lines):
        f = lines[i-1]
        a = (extra or {}).get(i,depth)
        b = (extra or {}).get((i-1)%len(loop),depth)
        starts.append(e.xy((b-a*(e.u*f.u+e.v*f.v))/(e.v*f.u-e.u*f.v), a))
    assert Polygon(starts).is_valid and Polygon(loop).contains(Polygon(starts))
    return starts


def belt(part, mat, loop, lo, hi):
    for _,(a,b) in edges(loop):
        wall(part, mat, a,b,lo,hi)


def rim(part, mat, outer, inner, h, down=False):
    for i in range(len(outer)):
        q = (outer[i-1],outer[i],inner[i],inner[i-1])
        part.face(mat, *((*p,h) for p in (q[::-1] if down else q)))


def cap(part, mat, loop, h, down=False):
    for tri in constrained_delaunay_triangles(Polygon(loop)).geoms:
        q = list(tri.exterior.coords)[:-1]
        part.face(mat, *((*p,h) for p in (q[::-1] if tri.exterior.is_ccw == down else q)))


LOT, SHAFT = outline('baseFeature'), outline('towerFeature')

LOW = Polygon(outline('podiumFeature'))
assert LOW.union(Polygon(SHAFT)).equals(Polygon(LOT))
# All edges touching another building retain a solid party wall.
TOE = .009
PLINTH = offset(LOT,.12,{3:TOE,4:TOE,5:TOE})
FRONT = runs(LOT)[4]
C = FRONT.length/2
assert dist(FRONT.xy(C,0),(ENTRY['xz'][0]-X,Z-ENTRY['xz'][1])) < 1e-6
assert dist((-FRONT.v,-FRONT.u),ENTRY['inwardXZ']) < 1e-8
L,R = C-ENTRY['widthM']/2,C+ENTRY['widthM']/2
DOOR,RUN = ENTRY['doorDepthM'],ENTRY['rampLengthM']
LAND = round(ENTRY['landingM']-GROUND,5)


def foundation():
    p = Part(1,'Talud de piedra y rampa transversal')
    f = FRONT
    cap(p,'Roca',PLINTH,0,True)
    for i,(a,b) in edges(PLINTH):
        if i != 4:
            wall(p,'Roca',a,b,0,SILL)
    back = DOOR+.20
    a,b = f.xy(L,TOE),f.xy(R,TOE)
    c,d = f.xy(R,back),f.xy(L,back)
    wall(p,'Roca',PLINTH[4],a,0,SILL)
    wall(p,'Roca',b,PLINTH[5],0,SILL)
    cap(p,'Caliza',PLINTH[:5]+[a,d,c,b]+PLINTH[5:],SILL)
    wall(p,'Piedra',d,c,LAND,SILL)
    heights = [round(row[2]-GROUND+.012,5) for row in PLAN['terrain']['apronXZHeightM'][:3]]
    # Three stations preserve the street crossfall at the toe. The
    # central seam terminates on a level landing behind the door.
    for i,(s,t) in enumerate(((L,C),(C,R))):
        h,k = heights[i:i+2]
        u,v = f.xy(s,TOE),f.xy(t,TOE)
        w,y = f.xy(t,RUN),f.xy(s,RUN)
        p.face('Roca',(*u,0),(*v,0),(*v,k),(*u,h))
        p.face('Piedra',(*u,h),(*v,k),(*w,LAND))
        p.face('Piedra',(*u,h),(*w,LAND),(*y,LAND))
    cap(p,'Caliza',[f.xy(L,RUN),f.xy(R,RUN),c,d],LAND)
    for s,h,reverse in ((L,heights[0],False),(R,heights[2],True)):
        q = [(*f.xy(s,r),z) for r,z in ((TOE,h),(RUN,LAND),(RUN,SILL),(TOE,SILL))]
        p.face('Piedra',*(q[::-1] if reverse else q))
        edge = [f.xy(s,RUN),f.xy(s,back)]
        wall(p,'Piedra',*(edge[::-1] if reverse else edge),LAND,SILL)
    p.finish()


def arcade():
    f = FRONT
    p = Part(2,'Zaguán profundo y pilares gemelos')
    m = Part(2,'Mid Aletas de cobre y carpintería')
    n = Part(2,'Near Cercos, travesaños y juntas')
    lobby = offset(LOT,.28,{3:1.05,4:1.05,5:1.05})
    h = FIRST-.28
    for i,(a,b) in edges(lobby):
        if i!=4:
            wall(p,'Caliza' if i in (0,1,2,6) else 'Pizarra',a,b,SILL,h)
    wall(p,'Noche',lobby[4],f.xy(L,1.05),SILL,h)
    wall(p,'Noche',f.xy(R,1.05),lobby[5],SILL,h)
    for s,side in ((L,-1),(R,1)):
        jamb = [f.xy(s,1.05),f.xy(s,DOOR)][::-side]
        wall(p,'Caoba',*jamb,SILL,h)
        j = s+side*.47
        f.rib(p,'Marfil',j-.47,j+.47,.14,1.05,SILL,h,'Piedra')
        f.rib(p,'Cobre',j-.32,j+.32,.08,.15,SILL,h,'Caoba')
        for i in range(-3,4):
            k = j+i*.088
            f.rib(n,'Latón',k-.015,k+.015,.05,.081,SILL,h)
        for i in range(7):
            k = s+side*(1.14+i*.64)
            f.rib(p,'Plata',k-.04,k+.04,.92,1.06,SILL,h)
            if i<3:
                f.rib(m,'Cobre',k-.065,k+.065,.32,.93,SILL,h,'Caoba')
            for lo in (1.6,4.16,4.91):
                f.pane(n,'Zinc',k-.31,k+.31,1.034,lo,lo+.055)
        for i in range(9):
            k = 1.19+i*.244
            end = s-side*.075
            wall(m,'Cobre',f.xy(end,k),f.xy(end,k+.095),SILL,h)
    f.pane(p,'Azul',L,R,DOOR,LAND,h)
    for k in (L+.06,C-1.1,C+1.1,R-.06):
        f.rib(p,'Latón',k-.045,k+.045,DOOR-.1,DOOR,LAND,h)
    f.pane(m,'Grafito',L,R,DOOR-.04,LAND+2.59,LAND+2.72)
    f.pane(n,'Zinc',C-.022,C+.022,DOOR-.018,LAND,h)
    for k in (C-.13,C+.13):
        f.rib(n,'Latón',k-.02,k+.02,DOOR-.13,DOOR,LAND+.72,LAND+1.53,closed=True)
    f.rib(p,'Abismo',L,R,.13,DOOR,4.26,h,closed=True)
    f.rib(p,'Cobre',L-.97,R+.97,.045,.14,4.26,4.43,closed=True)
    for i in range(17):
        k = C+(i-8)*.205
        f.rib(m,'Caoba',k-.043,k+.043,.19,DOOR-.14,4.17,4.265,closed=True)
        f.rib(n,'Cobre',k-.032,k+.032,.085,.134,4.46,h)
    for part in (p,m,n):
        part.finish()


def podium():
    p = Part(3,'Cintas continuas y paños ciegos')
    m = Part(3,'Mid Brise-soleil de bronce')
    n = Part(3,'Near Lamas y montantes de sombra')
    core = offset(LOT,.51)
    for i in range(3):
        z = FIRST+i*PITCH
        belt(p,'Marfil',PLINTH,z-.28,z)
        if i==0:
            cap(p,'Alero',PLINTH,z-.28,True)
        else:
            rim(p,'Alero',PLINTH,core,z-.28,True)
        if i==2:
            cap(p,'Azotea',PLINTH,z)
            break
        rim(p,'Piedra',PLINTH,core,z)
        hi = z+PITCH-.28
        for j,e in enumerate(runs(core)):
            a = e.length
            if j!=4 and (i==0 or j in (3,5)):
                e.pane(p,'Perla',0,a,0,z,hi)
                continue
            e.pane(p,'Abismo',0,a,0,z,hi)
            count = max(2,round(a/2.1))
            for k in range(count):
                l,r = k*a/count+.11,(k+1)*a/count-.11
                e.rib(p,'Caliza',l-.09,l+.075,-.32,.01,z,hi,'Piedra')
                e.pane(p,'Bahía',l+.08,r,-.025,z+.26,hi-.26)
                for y in (.38,1.24,2.1):
                    e.pane(p,'Cobre' if j==4 else 'Zinc',l+.08,r,-.22,z+y,z+y+.145)
                    for dy in (.29,.57):
                        e.rib(m,'Latón' if j==4 else 'Plata',l+.08,r,-.185,-.04,
                              z+y+dy,z+y+dy+.07)
                for s in (l+.12,(l+r)/2,r-.04):
                    e.rib(n,'Grafito',s-.025,s+.025,-.12,0,z,hi)
                for y in range(9):
                    h = z+.29+y*.285
                    e.pane(n,'Zinc',l+.08,r,-.16,h,h+.045)
    for part in (p,m,n):
        part.finish()


# Side 3 looks down on the portal. Sawtooth fascias and the railing
# follow the same four bays at each short end, with a straight back wall.
SLAB = offset(SHAFT,.21,{1:.36,3:.36})
WALL = offset(SHAFT,.66,{1:1.84,3:1.84})
GLASS = runs(WALL)
SIDE = runs(SHAFT)[0]


def contour(inset):
    loop = []
    for j,e in enumerate(runs(SLAB)):
        loop.append(e.a)
        if j in (1,3):
            for k in range(1,8):
                loop.append(e.xy(k*e.length/8,-.315 if k%2 else 0))
    return offset(loop,inset) if inset else loop


FACETS = contour(0)
RAIL = contour(.095)
LINER = runs(contour(.165))


def balconies(i,lo,hi):
    p = Part(4,f'Balcón plegado {i+4:02}')
    m = Part(4,f'Mid Pasamanos continuos {i+4:02}')
    n = Part(4,f'Near Remates del balcón {i+4:02}')
    belt(p,'Marfil',FACETS,hi-.25,hi)
    cap(p,'Alero',FACETS,hi-.25,True)
    cap(p,'Azotea' if i==N-1 else 'Piedra',FACETS,hi)
    for j,e in enumerate(runs(RAIL)):
        if j in (0,9):
            intervals = [(0,1.59),(e.length-1.59,e.length)]
        else:
            intervals = [(0,e.length)]
        for a,b in intervals:
            e.pane(p,'Turquesa' if j%2 else 'Bahía',a,b,0,lo,lo+.96)
            # Miter the inside faces at every fold. Return the open
            # ends into the side walls just past the glazing line.
            f = LINER[j]
            u = f.a if a==0 else e.xy(a,.07)
            v = LINER[(j+1)%len(RAIL)].a if b==e.length else e.xy(b,.07)
            wall(p,'Azul',v,u,lo,lo+.96)
            for r,s in ((e.xy(a,0),e.xy(b,0)),(v,u)):
                wall(m,'Plata',r,s,lo+.96,lo+1.04)
            cap(n,'Plata',[e.xy(a,0),e.xy(b,0),v,u],lo+1.04)
            if j in (0,9):
                t = b if a==0 else a
                ends = [e.xy(t,0),e.xy(t,.39)]
                wall(n,'Zinc',*(ends if a==0 else ends[::-1]),lo,lo+1.04)
            e.pane(n,'Grafito',a,b,-.025,lo+.06,lo+.14)
            e.pane(n,'Plata',a+.018,a+.058,-.04,lo,lo+1.04)
            e.pane(n,'Perla',a,b,-.02,lo+.915,lo+.955)
            e.pane(n,'Abismo',a,b,0,hi-.34,hi-.25)
            wall(n,'Pizarra',v,u,hi-.34,hi-.25)
            cap(n,'Abismo',[e.xy(a,0),e.xy(b,0),v,u],hi-.34,True)
    for part in (p,m,n):
        part.finish()


def windows(i,lo,hi):
    p = Part(5,f'Cristales retranqueados {i+4:02}')
    m = Part(5,f'Mid Parteluces y dinteles {i+4:02}')
    n = Part(5,f'Near Junquillos y hojas {i+4:02}')
    for j,e in enumerate(GLASS):
        end = j in (1,3)
        count = 4 if end else 6
        step = e.length/count
        e.pane(p,'Abismo',0,e.length,0,hi-.32,hi)
        e.pane(p,'Pizarra',0,e.length,0,lo,lo+.15 if end else lo+.72)
        bottom = lo+(.15 if end else .72)
        for k in range(count):
            a,b = k*step,(k+1)*step
            tone = ('Azul','Bahía','Azul','Noche','Bahía')[(k+2*j+i//3)%5]
            e.pane(p,tone,a,b,0,bottom,hi-.32)
            if k:
                e.rib(p,'Perla' if not end else 'Pizarra',a-.125,a+.125,
                      -(.42 if not end else .59),.015,lo,hi,'Alero')
            for f in (.34,.68):
                s = a+step*f
                e.pane(m,'Plata',s-.032,s+.032,-.1,bottom,hi-.32)
            e.pane(m,'Zinc',a,b,-.055,hi-.47,hi-.39)
            e.pane(n,'Grafito',a,b,-.035,bottom+.04,bottom+.115)
            e.pane(n,'Cielo',a+.14,a+step*.34-.05,-.025,hi-.39,hi-.325)
            for s in (a+.15,b-.15):
                e.pane(n,'Zinc',s-.021,s+.021,-.075,bottom,hi-.32)
            if end:
                e.pane(n,'Grafito',a+.16,b-.16,-.038,hi-.92,hi-.865)
                if k:
                    e.rib(m,'Marfil',a-.07,a+.07,-1.38,-.57,lo,hi,'Piedra')
                    e.rib(n,'Cobre',a-.036,a+.036,-1.435,-1.37,lo,hi)
            else:
                e.rib(n,'Alero',a+.125,b-.125,-.28,.01,bottom-.09,bottom)
                e.pane(m,'Perla',a+.125,b-.125,-.06,lo+.18,bottom-.1)
        for s in (.075,e.length-.075):
            e.rib(m,'Perla',s-.07,s+.07,-.31,.01,lo,hi,'Alero')
    for part in (p,m,n):
        part.finish()


def tower():
    for i in range(N):
        lo = DECK+i*PITCH
        balconies(i,lo,lo+PITCH)
        windows(i,lo,lo+PITCH-.25)
    p = Part(6,'Espina escalonada y ranura vertical')
    m = Part(6,'Mid Nervaduras de la espina')
    n = Part(6,'Near Acanalado metálico')
    e = SIDE
    # Keep a narrow continuous shadow slot between the unequal blades.
    for a,b,d,h in ((2.53,4.12,.052,TOP-.16),(4.56,7.83,.092,TOP-.74)):
        e.rib(p,'Abismo',a,b,d,.72,DECK,h,'Pizarra',True)
        e.rib(p,'Marfil',a,a+.16,d-.03,d+.03,DECK,h,closed=True)
        for k in range(1,5):
            s = a+.13+(b-a-.13)*k/5
            e.rib(m,'Pizarra',s-.04,s+.04,d-.032,d+.01,DECK,h,closed=True)
        for k in range(1,12):
            s = a+.17+(b-a-.17)*k/12
            e.pane(n,'Zinc',s-.012,s+.012,d-.016,DECK,h-.14)
    e.rib(p,'Noche',4.12,4.56,.15,.73,DECK,TOP-.78,closed=True)
    for i in range(N):
        z = DECK+i*PITCH
        e.pane(m,'Cobre',4.12,4.56,.13,z+.48,z+.6)
        e.pane(n,'Grafito',4.56,7.83,.068,z+.04,z+.115)
    for part in (p,m,n):
        part.finish()


def roof():
    p = Part(7,'Pretil y corona asimétrica')
    m = Part(7,'Mid Lamas de ventilación y equipos')
    n = Part(7,'Near Marcos del recinto técnico')
    outer,inner = contour(.13),contour(.29)
    belt(p,'Perla',outer,ROOF,ROOF+.68)
    belt(p,'Alero',inner[::-1],ROOF,ROOF+.68)
    rim(p,'Marfil',outer,inner,ROOF+.68)
    e = SIDE
    # Two heights of open white frame return over a smaller screened box.
    e.rib(p,'Marfil',2.44,2.78,.03,8.94,TOP-.29,TOP,closed=True)
    e.rib(p,'Marfil',2.45,2.77,8.58,8.94,ROOF,TOP-.29,closed=True)
    e.rib(p,'Marfil',2.78,5.06,8.58,8.94,TOP-.29,TOP,closed=True)
    e.rib(p,'Marfil',4.74,5.06,8.58,8.94,ROOF,TOP-.29,closed=True)
    e.rib(p,'Marfil',4.74,7.95,.05,.49,TOP-.79,TOP-.52,closed=True)
    e.rib(p,'Pizarra',3.04,9.1,1.07,8.12,ROOF,ROOF+1.97,'Zinc',True)
    screen = [e.xy(s,d) for s,d in ((3.04,1.07),(9.1,1.07),(9.1,8.12),(3.04,8.12))]
    for f in runs(screen):
        for i in range(5):
            z = ROOF+.24+i*.36
            f.pane(p,'Zinc',0,f.length,-.07,z,z+.12)
            f.rib(m,'Plata',0,f.length,-.105,.01,z+.17,z+.235)
        for i in range(7):
            s = f.length*(i+.5)/7
            f.rib(n,'Grafito',s-.037,s+.037,-.14,.01,ROOF,ROOF+1.97,closed=True)
    for s in (11.2,13.76,16.32):
        e.rib(p,'Alero',s,s+1.94,5.4,8.47,ROOF,ROOF+.83,'Perla',True)
        e.rib(m,'Grafito',s+.19,s+1.75,5.66,8.21,ROOF+.82,ROOF+.9,closed=True)
        for i in range(10):
            t = 5.74+i*.26
            e.rib(n,'Zinc',s+.19,s+1.75,t,t+.074,ROOF+.9,ROOF+.95,closed=True)
    for part in (p,m,n):
        part.finish()


def audit(tris):
    import shapely as sh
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
    assert bounds[0][2][0]==0 and abs(bounds[0][2][1]-TOP)<.00001
    # Test whole projected triangles, including any bridge over a concavity.
    for loop,lower in ((LOT,-1),(SHAFT,DECK+.001)):
        domain = Polygon(loop).buffer(.000005 if loop==LOT else -.008)
        sh.prepare(domain)
        xy = [[pt[:2] for pt in pts] for pts,*_ in tris if max(pt[2] for pt in pts)>lower]
        shapes = sh.convex_hull(sh.multipoints(xy))
        bad = shapes[~sh.covers(domain,shapes)]
        assert not len(bad),(len(bad),bad[0])
    assert all(n<=budget for n,budget in zip(counts,(5500,11000,23000))),counts
    a,b,c,d = Polygon(LOT).bounds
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
                           PLAN['originalDetails'],'See innfiniti.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1572284574 v2, w1572284575 v1, w1572284576 v2 | 15 levels including 3 podium | estimated height and facade'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 33 threshold XZ ' + str(ENTRY['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),88
                view.view_rotation = Vector((-.18,-.96,-.23)).to_track_quat('-Z','Y')
    for assemble in (foundation,arcade,podium,tower,roof):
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
