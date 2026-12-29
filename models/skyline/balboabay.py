"""P.H. Balboa Bay · C1. Run with .venv-blender/bin/python -B.

© OpenStreetMap contributors ODbL-1.0. See balboabay.plan.json for
way revisions, terrain samples and notices. Original estimated details
only CC0 1.0. Local metres, positive Z up.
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

COLLECTIONS = ('Cimiento y rampa', 'Soportal de Calle 40 Este', 'Filtros de cerámica',
               'Placas de plata', 'Torre escalonada', 'Galerías alternas', 'Cubierta plana')
PALETTE = {
    'Basalto': ('Concrete', '525964'), 'Piedra': ('Concrete', 'c9bdaa'),
    'Arena': ('Concrete', 'ded6c3'), 'Techo': ('Concrete', 'a8b1b6'),
    'Cal': ('Paint', 'f1ede1'), 'Sombra': ('Paint', '6d7d8b'),
    'Arcilla': ('Paint', 'be4b36'), 'Óxido': ('Paint', '813331'),
    'Cobre': ('Metal', 'dc9060'), 'Índigo': ('Metal', '29375c'),
    'Plata': ('Metal', 'd9e2e8'), 'Estaño': ('Metal', '94a8b6'),
    'Perfil': ('Metal', '526285'), 'Noche': ('Glass', '1d3349'),
    'Bahía': ('Glass', '375876'), 'Marea': ('Glass', '476e89'),
    'Bruma': ('Glass', '789dab'), 'Reflejo': ('Glass', '61849d'),
}


def outline(key):
    p = PLAN['features'][PLAN[key]]['p']
    assert p[0] == p[-1]
    loop = [(round(x-X, 4), round(Z-z, 4)) for x,z in p[:-1]]
    assert Polygon(loop).exterior.is_ccw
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
assert Polygon(LOT).equals(Polygon(outline('podiumFeature')))
FRONT = runs(LOT)[4]
CENTRE = FRONT.length/2
assert dist(FRONT.xy(CENTRE,0),(ENTRY['xz'][0]-X,Z-ENTRY['xz'][1])) < 1e-6
assert dist((-FRONT.v,-FRONT.u),ENTRY['inwardXZ']) < 1e-8
L, R = CENTRE-ENTRY['widthM']/2, CENTRE+ENTRY['widthM']/2
DOOR, RUN = ENTRY['doorDepthM'], ENTRY['rampLengthM']
assert abs(ENTRY['landingM']-GROUND-SILL) < 1e-6
LOBBY = offset(LOT, 1.15)


def foundation():
    p = Part(1, 'Losa continua y acceso en pendiente')
    f = FRONT
    cap(p,'Basalto',LOT,0,True)
    for i,(a,b) in edges(LOT):
        if i != 4:
            wall(p,'Basalto',a,b,0,SILL)
    a,b = f.xy(L,0), f.xy(R,0)
    c,d = f.xy(R,RUN), f.xy(L,RUN)
    wall(p,'Basalto',LOT[4],a,0,SILL)
    wall(p,'Basalto',b,LOT[5],0,SILL)
    cap(p,'Piedra',LOT[:5]+[a,d,c,b]+LOT[5:],SILL)
    samples = PLAN['terrain']['apronXZHeightM']
    # Start just proud of the estimated street grade across the full width.
    h,k = [round(samples[i][2]-GROUND+.004,6) for i in (0,2)]
    assert 0 < SILL-min(h,k) < RUN/20
    p.face('Basalto',(*a,0),(*b,0),(*b,k),(*a,h))
    p.face('Arena',(*a,h),(*b,k),(*c,SILL))
    p.face('Arena',(*a,h),(*c,SILL),(*d,SILL))
    p.face('Basalto',(*a,h),(*d,SILL),(*a,SILL))
    p.face('Basalto',(*b,k),(*b,SILL),(*c,SILL))
    p.finish()


def arcade():
    p = Part(2,'Galería de pilares y portal retranqueado')
    m = Part(2,'Mid Despiece de escaparates y montantes')
    n = Part(2,'Near Juntas de piedra y tapajuntas')
    f,top = FRONT,FIRST-.36
    for i,(a,b) in edges(LOBBY):
        e = runs(LOT)[i]
        if i == 4:
            wall(p,'Bahía',a,f.xy(L,1.15),SILL,top)
            wall(p,'Bahía',f.xy(R,1.15),b,SILL,top)
        else:
            wall(p,'Noche' if i in (0,3) else 'Bahía',a,b,SILL,top)
        count = max(1,round((e.length-3)/4.2))
        for j in range(count+1):
            s = 1.65+(e.length-3.3)*j/count
            if i == 4 and L-.85 < s < R+.85:
                continue
            e.rib(p,'Arena',s-.27,s+.27,.14,1.15,SILL,top,'Piedra')
            e.pane(m,'Basalto',s-.28,s+.28,.12,SILL,.62)
            e.pane(n,'Cobre',s-.21,s-.16,.11,.62,top)
        for j in range(1,int((e.length-2.8)/1.32)+1):
            s = 1.4+j*1.32
            if i != 4 or s<L or s>R:
                e.rib(m,'Índigo',s-.042,s+.042,1.02,1.15,SILL,top)
        for l,r in ([(1.3,L),(R,e.length-1.3)] if i==4 else [(1.3,e.length-1.3)]):
            e.pane(m,'Estaño',l,r,.995,3.01,3.13)
            e.pane(n,'Perfil',l,r,1.01,.35,.43)
            e.pane(n,'Bruma',l,r,1.12,3.2,top-.12)
    # Inset stone returns face the path. No glazing crosses the approach.
    wall(p,'Óxido',f.xy(L,1.15),f.xy(L,DOOR),SILL,top)
    wall(p,'Óxido',f.xy(R,DOOR),f.xy(R,1.15),SILL,top)
    f.pane(p,'Noche',L,R,DOOR,SILL,top)
    f.pane(p,'Marea',L+1.4,R-1.4,DOOR-.016,SILL,3.16)
    for s in (L-.32,R+.32):
        f.rib(p,'Arcilla',s-.32,s+.32,.24,1.15,SILL,top,'Óxido')
    for s in (L+1.4,CENTRE,R-1.4):
        f.rib(p,'Plata',s-.055,s+.055,DOOR-.12,DOOR,SILL,3.2)
    f.pane(p,'Cobre',L,R,DOOR-.13,3.15,3.28)
    f.rib(p,'Índigo',L-.72,R+.72,.045,DOOR,3.54,3.74,'Plata',True)
    f.pane(p,'Plata',L-.74,R+.74,.026,3.63,3.76)
    for j in range(19):
        s = L+.12+.32*j
        f.rib(m,'Cobre',s,s+.095,.15,DOOR-.2,3.475,3.54,closed=True)
    for s in (CENTRE-.23,CENTRE+.23):
        f.rib(n,'Cobre',s-.026,s+.026,DOOR-.19,DOOR-.02,1.06,1.84,closed=True)
    for s in (L,R):
        for j in range(8):
            d = 1.3+j*.33
            f.rib(n,'Arcilla',s-.06,s+.06,d,d+.095,SILL,3.475,closed=True)
    cap(p,'Sombra',LOT,top,True)
    for part in (p,m,n):
        part.finish()


def podium():
    p = Part(3,'Forjados y viseras de los cinco niveles superiores')
    m = Part(3,'Mid Lamas inclinadas de aluminio')
    n = Part(3,'Near Chapa calada y pliegues de barro')
    screens = offset(LOT,.78)
    for j in range(D['podiumLevels']):
        z = FIRST+j*PITCH
        belt(p,'Plata',LOT,z-.36,z)
        if j:
            rim(p,'Sombra',LOT,screens,z-.36,True)
        if j == D['podiumLevels']-1:
            cap(p,'Techo',LOT,z)
            break
        rim(p,'Piedra',LOT,screens,z)
        belt(p,'Noche',screens,z,z+PITCH-.36)
    for i,e in enumerate(runs(LOT)):
        count = max(1,round((e.length-2)/4.75))
        pitch = (e.length-2)/count
        for j in range(count+1):
            s = 1+j*pitch
            e.rib(p,'Arcilla',s-.18,s+.18,.065,.75,FIRST,DECK-.36,'Óxido')
            e.pane(m,'Cobre',s+.085,s+.15,.04,FIRST,DECK-.36)
            for t in (-.3,.3):
                e.rib(n,'Óxido',s+t-.045,s+t+.045,.12,.72,FIRST,DECK-.36,'Arcilla')
        for j in range(D['podiumLevels']-1):
            z = FIRST+j*PITCH
            l,r = .86,e.length-.86
            for k in range(3):
                h = z+.28+.84*k
                e.pane(p,'Estaño',l,r,.42,h,h+.57)
                e.pane(m,'Plata',l,r,.24,h+.46,h+.57)
                m.face('Sombra',(*e.xy(l,.42),h+.25),(*e.xy(r,.42),h+.25),
                       (*e.xy(r,.24),h+.46),(*e.xy(l,.24),h+.46))
                # Narrow webs perforate the horizontal gaps between blades.
                for b in range(count):
                    for t in range(1,6):
                        s = 1+(b+t/6)*pitch
                        e.pane(n,'Estaño',s-.085,s+.085,.43,h+.57,h+.84)
            e.pane(m,'Perfil',l,r,.39,z,z+.22)
    for part in (p,m,n):
        part.finish()


# Vary the setback only on the two long runs. All fourteen side facets,
# including the little doglegs, continue from the deck to the roof.
RIM = offset(SHAFT,.035)
WALL = offset(SHAFT,.36,{0:1.68,8:1.68})
ELEV = runs(SHAFT)


def terrace(i,j,z,hi,p,m,n):
    e = ELEV[i]
    w = e.length
    alt = (j//3 + (i==0))%2
    split = w*(.39 if alt else .27)
    end = split+w*.34
    # Project a central glazed bay between two genuinely recessed galleries.
    e.rib(p,'Marea' if alt else 'Bahía',split,end,.35,1.68,z,hi,'Índigo')
    # Return the balustrades to the glazing at the open ends.
    wall(p,'Reflejo',WALL[i],e.xy(.4,.16),z,z+1.08)
    wall(p,'Reflejo',e.xy(w-.4,.16),WALL[i+1],z,z+1.08)
    for l,r in ((.4,split),(end,w-.4)):
        e.pane(p,'Reflejo' if alt else 'Bruma',l,r,.16,z,z+.99)
        e.pane(p,'Índigo',l,r,.13,z+.99,z+1.08)
        e.pane(m,'Plata',l,r,.105,z+1.065,z+1.105)
        for k in range(1,round((r-l)/1.53)):
            s = l+(r-l)*k/round((r-l)/1.53)
            e.pane(n,'Perfil',s-.027,s+.027,.12,z,z+.99)
        # A folded ceramic blade marks the wider bank at each changeover.
        if r-l > .32*w:
            s = l+.85 if alt else r-.85
            e.rib(p,'Arcilla',s-.095,s+.095,.09,1.68,z,hi,'Óxido')
            for shift in (-.32,.32):
                t = s+shift
                e.rib(n,'Cobre',t-.032,t+.032,.19,1.62,z,hi,'Óxido')
        for k in range(1,round((r-l)/1.6)):
            s = l+(r-l)*k/round((r-l)/1.6)
            e.pane(m,'Índigo',s-.06,s+.06,1.61,z,hi)
        e.pane(n,'Estaño',l,r,1.55,hi-.46,hi-.39)
        # Reveal depth along the continuous top rail and its inner face.
        n.face('Plata',(*e.xy(l,.105),z+1.105),(*e.xy(r,.105),z+1.105),
               (*e.xy(r,.21),z+1.105),(*e.xy(l,.21),z+1.105))
        e.pane(n,'Perfil',r,l,.21,z+.99,z+1.105)
    for k in range(7):
        s = split+.09+(end-split-.18)*k/6
        e.rib(m,'Índigo',s-.066,s+.066,.12,.35,z,hi,'Perfil')
        e.pane(n,'Estaño',s-.023,s+.023,.095,z,hi)
    e.pane(n,'Noche',split,end,.32,hi-.43,hi-.08)
    for k in (1,4):
        s = split+(end-split)*k/6
        e.pane(n,'Reflejo',s+.09,s+(end-split)/6-.09,.31,z+.13,hi-.51)


def tower():
    for j in range(N):
        z = DECK+j*PITCH
        hi = z+PITCH-.26
        label = f' · planta {D["podiumLevels"]+j+1:02}'
        slab = Part(4,'Canto y vuelo'+label)
        p = Part(5,'Fachada'+label)
        m = Part(5,'Mid Perfiles y jambas'+label)
        g = Part(6,'Logias'+label)
        n = Part(6,'Near Barandas y divisores'+label)
        rim(slab,'Sombra',RIM,WALL,hi,True)
        belt(slab,'Plata',RIM,hi,z+PITCH)
        if j+1 < N:
            rim(slab,'Arena',RIM,WALL,z+PITCH)
        for i,(a,b) in edges(WALL):
            if i in (0,8):
                wall(p,'Noche',a,b,z,hi)
                terrace(i,j,z,hi,g,m,n)
                continue
            e = Edge(a,b)
            w = e.length
            if i in (1,7,9,15):
                wall(p,'Bahía' if i in (1,9) else 'Marea',a,b,z,hi)
                e.rib(m,'Cal',.16,.64,-.26,0,z,hi,'Perfil')
                for k in range(1,round(w/1.45)):
                    s = w*k/round(w/1.45)
                    e.rib(n,'Índigo',s-.055,s+.055,-.19,0,z,hi,'Perfil')
                e.pane(n,'Bruma',.67,w-.18,-.035,z+.08,z+.68)
            else:
                wall(p,'Cal' if i in (2,4,6,10,12,14) else 'Índigo',a,b,z,hi)
                if w>2:
                    e.pane(m,'Perfil',.28,w-.28,-.08,z+.72,hi-.18)
                    e.pane(n,'Marea',.37,w-.37,-.12,z+.82,hi-.27)
        for part in (slab,p,m,g,n):
            part.finish()


def roof():
    p = Part(7,'Pretil plano y casetas retranqueadas')
    m = Part(7,'Mid Respiraderos y tapas')
    n = Part(7,'Near Aletas de ventilación')
    inner = offset(SHAFT,.245)
    belt(p,'Cal',RIM,ROOF,ROOF+.81)
    rim(p,'Plata',RIM,inner,ROOF+.81)
    belt(p,'Sombra',inner[::-1],ROOF,ROOF+.81)
    cap(p,'Techo',inner,ROOF)
    f = ELEV[8]
    for l,r,d,b,h in ((7,17,5.2,10.4,TOP),(17.6,22,6.3,9.6,ROOF+1.76),
                      (4.4,6.4,6,9,ROOF+1.28),(11,15.8,11,12.6,ROOF+1.03)):
        f.rib(p,'Estaño',l,r,d,b,ROOF,h-.15,closed=True)
        f.rib(p,'Plata',l-.11,r+.11,d-.11,b+.11,h-.15,h,'Cal',True)
        f.pane(m,'Índigo',l+.2,r-.2,d-.03,ROOF+.22,h-.28)
        f.pane(m,'Perfil',r-.2,l+.2,b+.03,ROOF+.22,h-.28)
        for k in range(int((h-ROOF-.55)/.15)):
            z = ROOF+.28+.15*k
            f.pane(n,'Estaño',l+.23,r-.23,d-.07,z,z+.065)
            f.pane(n,'Plata',r-.23,l+.23,b+.07,z,z+.065)
        for k in range(1,int(r-l)):
            f.rib(m,'Perfil',l+k-.045,l+k+.045,d-.095,d,ROOF+.22,h-.22)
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
    assert bounds[0][2]==(0,TOP)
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
                           PLAN['originalDetails'],'See balboabay.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1568601734, w1568601735, w1568601736 v1 | 30 levels including 6 podium | height and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 40 Este threshold XZ ' + str(ENTRY['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),137
                view.view_rotation = Vector((-.498,-.867,-.11)).to_track_quat('-Z','Y')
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
