"""C1 · Centro Médico Integral de Alta Especialidad. Run with .venv-blender/bin/python -B.
© OpenStreetMap contributors ODbL-1.0. See integral.plan.json for data and notices.
Original estimated details only CC0 1.0.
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
X, Z = PLAN['base']
D = PLAN['design']
E = D['entrance']
G, PLINTH = D['groundM'], D['foundationDepthM']
DECK, PITCH, TOP = D['podiumHeightM'], D['pitchM'], D['heightM']
N = D['levels'] - D['podiumLevels']
ROOF = DECK + N*PITCH
assert abs(TOP - ROOF - D['roofScreenM']) < 1e-6

COLLECTIONS = ('Zócalo y cubierta baja', 'Umbral y vestíbulo', 'Fachada baja',
               'Forjados y vidrio', 'Aletas y montantes', 'Espina técnica', 'Coronación')
PALETTE = {
    'Basalto': ('Concrete','516575'), 'Grano': ('Concrete','93a8b2'),
    'Loseta': ('Concrete','c9d0ca'), 'Cubierta': ('Concrete','9cabb1'),
    'Marfil': ('Paint','edf1e6'), 'Niebla': ('Paint','bbd3d7'),
    'Petróleo': ('Paint','13636a'), 'Laguna': ('Paint','248388'),
    'Junta': ('Metal','193846'), 'Aluminio': ('Metal','abc4cb'),
    'Canto': ('Metal','e3ebeb'), 'Grafito': ('Metal','37566a'),
    'Profundo': ('Glass','183946'), 'Azul': ('Glass','32607e'),
    'Agua': ('Glass','337887'), 'Cielo': ('Glass','6095b2'),
    'Bruma': ('Glass','84afc1'), 'Mar': ('Glass','436f93')
}


class Run:
    """Horizontal station along a counterclockwise wall, depth positive inward."""
    def __init__(self, a, b):
        self.a = a
        self.w = dist(a,b)
        self.u, self.v = ((j-i)/self.w for i,j in zip(a,b))

    def xy(self, s, d):
        return self.a[0]+s*self.u-d*self.v, self.a[1]+s*self.v+d*self.u

    def panel(self, p, m, a, b, d, lo, hi):
        wall(p,m,self.xy(a,d),self.xy(b,d),lo,hi)

    def section(self, p, m, a, b, d, back, lo, hi, side=None, solid=False):
        assert a < b and d < back and lo < hi
        q = [self.xy(s,t) for s,t in ((a,d),(b,d),(b,back),(a,back))]
        if solid:
            p.prism(m,q,lo,hi,side)
        else:
            for i in (-1,0,1):
                wall(p,side if side and i else m,q[i],q[i+1],lo,hi)


def inset(loop, depth, shared=False):
    lines = [Run(a,b) for _,(a,b) in edges(loop)]
    widths = [depth]*len(lines)
    if shared:
        widths[4] = D['commonEdgeSetbackM']
    ring = []
    for i,e in enumerate(lines):
        f = lines[i-1]
        # Retain even the two almost collinear returns on the upper outline.
        s = (widths[i-1]-widths[i]*(e.u*f.u+e.v*f.v))/(f.u*e.v-f.v*e.u)
        ring.append(e.xy(s,widths[i]))
    assert sh.Polygon(loop).contains(sh.Polygon(ring))
    return ring


def cap(p, mat, loop, h, down=False):
    for tri in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        ring = sh.orient_polygons(tri,exterior_cw=down).exterior
        p.face(mat,*[(*v,h) for v in list(ring.coords)[:-1]])


def band(p, mat, loop, lo, hi):
    for _,(a,b) in edges(loop):
        wall(p,mat,a,b,lo,hi)


def ledge(p, mat, outside, inside, h, down=False):
    for i in range(len(outside)):
        q = [outside[i-1],outside[i],inside[i],inside[i-1]]
        p.face(mat,*[(*v,h) for v in (q[::-1] if down else q)])


def local(ring):
    return [(x-X,Z-z) for x,z in ring[:-1]]


raw = local(PLAN['features'][PLAN['baseFeature']]['p'])
LOT = [raw[i] for i in (2,1,0,7,6,5,4,3)]
UP = [raw[i] for i in (2,1,0,7,4,3)]
strip = local(PLAN['features'][PLAN['podiumFeature']]['p'])
assert sh.Polygon(LOT).difference(sh.Polygon(strip)).equals(sh.Polygon(UP))
assert sh.Polygon(local(PLAN['upperXZ'])).equals(sh.Polygon(UP))
OUT = inset(LOT,.009,True)
F = Run(*LOT[:2])
C = F.w/2
L, R = C-E['widthM']/2,C+E['widthM']/2
DOOR = E['doorDepthM']
LAND = round(E['landingM']-G,6)
assert dist(F.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-7
assert dist((-F.v,-F.u),E['inwardXZ']) < 1e-8


def foundation():
    # A single U-shaped plinth leaves the approach clear to below the door.
    p = Part(1,'Basamento escalonado y medianera ciega')
    throat = [F.xy(s,d) for s,d in ((L,.009),(L,DOOR+.16),(R,DOOR+.16),(R,.009))]
    loop = OUT[:1]+throat+OUT[1:]
    cap(p,'Basalto',loop,0,True)
    band(p,'Basalto',loop,0,PLINTH)
    cap(p,'Grano',loop,PLINTH)
    # Edge 5 has no trim. Its blank face stays back for its full length.
    for i,(a,b) in edges(OUT):
        if i in (2,3,4,5,6):
            wall(p,'Grano',a,b,PLINTH,DECK-.28)
    # Front and end walls meet behind the projecting sides of the slab.
    for i in (1,7):
        e = Run(LOT[i],LOT[(i+1)%8])
        if i==1:
            q = [e.xy(e.w-.78,.74),e.xy(e.w-.78,.009),OUT[2]]
        else:
            q = [OUT[7],e.xy(.78,.009),e.xy(.78,.74)]
        for a,b in zip(q,q[1:]):
            wall(p,'Niebla',a,b,PLINTH,DECK-.28)
    band(p,'Niebla',OUT,DECK-.28,DECK)
    cap(p,'Cubierta',OUT,DECK)
    cap(p,'Basalto',OUT,DECK-.28,True)
    p.finish()


def entrance():
    p = Part(2,'Rampa, descanso y puerta retranqueada')
    m = Part(2,'Mid Pórtico y hojas de vidrio')
    n = Part(2,'Near Juntas del intradós y perfiles')
    a,b = .009,E['rampLengthM']
    toe = round(E['toeM']-G,6)
    assert 0 < LAND-toe < b*.05
    for d,t,h,k in ((a,b,toe,LAND),(b,DOOR+.16,LAND,LAND)):
        q = [(L,d,h),(R,d,h),(R,t,k),(L,t,k)]
        p.face('Loseta',*[(*F.xy(s,v),z) for s,v,z in q])
    F.panel(p,'Grano',L,R,a,0,toe)
    F.panel(p,'Profundo',L,R,DOOR,LAND,4.97)
    for s in (L,R):
        left = s==L
        u,v = (s-.34,s) if left else (s,s+.34)
        F.section(p,'Marfil',u,v,.04,DOOR+.1,PLINTH,4.97,'Petróleo',True)
        F.panel(p,'Niebla',u,v,.026,.15,PLINTH)
        for j in range(1,6):
            d = j*.64
            F.section(m,'Aluminio',u-.024,v+.024,d,d+.048,PLINTH,4.96)
    # No door rail crosses the walking plane. Landing runs 160 mm under it.
    for i in range(4):
        s = L+1.4*i
        F.panel(p,'Agua' if i in (1,2) else 'Azul',s+.04,s+1.36,DOOR-.015,LAND+.025,3.16)
        F.panel(m,'Cielo',s+.04,s+1.36,DOOR-.015,3.29,4.91)
        F.section(m,'Aluminio',s,s+.055,DOOR-.07,DOOR,LAND,4.97)
    F.section(p,'Canto',L,R,DOOR-.11,DOOR,3.16,3.29,solid=True)
    F.section(p,'Junta',L,R,.11,DOOR,3.68,3.93,solid=True)
    F.section(p,'Laguna',L-.48,R+.48,.02,.15,3.72,4.02,solid=True)
    for j in range(16):
        s = L+.12+j*.35
        F.section(n,'Aluminio',s,s+.045,.17,DOOR-.1,3.62,3.69,solid=True)
    for j in (-1,1):
        s = C+j*.16
        F.section(n,'Canto',s-.025,s+.025,DOOR-.16,DOOR-.01,1.27,2.12,solid=True)
    for part in (p,m,n):
        part.finish()


def lobby():
    for i in (0,1,7):
        e = Run(LOT[i],LOT[(i+1)%8])
        p = Part(3,f'Galería baja {i}')
        m = Part(3,f'Mid Celosía y pilares {i}')
        n = Part(3,f'Near Lamas y tapetas {i}')
        spans = [(.78,L-.34),(R+.34,e.w-.78)] if i==0 else [(.78,e.w-.78)]
        for a,b in spans:
            count = round((b-a)/4)
            w = (b-a)/count
            e.panel(p,'Profundo',a,b,.74,PLINTH,4.97)
            for j in range(count):
                s = a+j*w
                e.section(p,'Niebla',s,s+.33,.12,.76,PLINTH,4.97,'Grano')
                e.panel(p,'Agua' if j%3==0 else 'Azul',s+.35,s+w,.71,1.36,3.97)
                e.section(p,'Grafito',s+.33,s+w,.34,.74,3.97,4.11,solid=True)
                for k in (1,2):
                    f = s+.33+k*(w-.33)/3
                    e.section(m,'Aluminio',f-.032,f+.032,.59,.74,1.31,3.97)
                for k in range(5):
                    h = 4.18+k*.155
                    e.panel(p,'Aluminio',s+.34,s+w,.42,h,h+.064)
                    e.section(n,'Grafito',s+.34,s+w,.43,.72,h+.005,h+.057,solid=True)
                e.section(m,'Marfil',s-.025,s+.355,.075,.47,1.24,1.53,solid=True)
        for part in (p,m,n):
            part.finish()
    p = Part(3,'Esquinas y retornos del vestíbulo')
    for s in (.04,F.w-.78):
        F.section(p,'Marfil',s,s+.74,.04,.82,PLINTH,4.97,'Niebla',True)
    for i in (1,7):
        e = Run(LOT[i],LOT[(i+1)%8])
        a = e.w-1.04 if i==1 else .12
        e.section(p,'Niebla',a,a+.86,.06,.84,PLINTH,4.97,'Grano',True)
    p.finish()

def tower():
    # Deep continuous floor edges. The glass plane is 610 mm inside the lot.
    glass = inset(UP,.61)
    lip = inset(UP,.24)
    p = Part(4,'Diez forjados y retornos de esquina')
    for floor in range(N):
        z = DECK+floor*PITCH
        h = z+PITCH
        band(p,'Azul' if floor%3 else 'Mar',glass,z,h-.32)
        ledge(p,'Grafito',lip,glass,h-.32,True)
        band(p,'Petróleo',lip,h-.32,h-.115)
        band(p,'Niebla',lip,h-.115,h)
        if floor<N-1:
            ledge(p,'Grano',lip,glass,h)
    p.finish()
    for i,count in ((0,14),(1,7),(3,13),(5,7)):
        e = Run(UP[i],UP[(i+1)%len(UP)])
        a = .84 if i!=3 else .15
        w = (e.w-2*a)/count
        p = Part(5,f'Aletas y paños {i}')
        m = Part(5,f'Mid Vidrios y parteluces {i}')
        n = Part(5,f'Near Perfiles de sombra {i}')
        for j in range(count+1):
            s = a+j*w
            # Alternating pairs of broad and narrow fins turn the corners.
            e.section(p,'Marfil',s-.082,s+.082,.035 if j%3 else .115,.62,
                      DECK,ROOF,'Niebla',True)
            if j==count:
                break
            if i==0 and j==10:
                spine(e,s+.082,s+w-.082)
                continue
            portal = i==0 and j in (6,7)
            for floor in range(N):
                z = DECK+floor*PITCH
                h = z+PITCH-.32
                l,r = s+.084,s+w-.084
                tone = 'Agua' if j%4==1 else ('Cielo' if (j+floor//3)%4==0 else 'Mar')
                if portal and not floor:
                    tone = 'Profundo'
                e.panel(p,tone,l,r,.58,z,h-.48)
                e.panel(p,'Profundo',l,r,.565,h-.48,h)
                # Split lights with a deeper blade on alternating thirds.
                f = s+w*(1 if (j+i)%2 else 2)/3
                e.section(m,'Canto',f-.041,f+.041,.28,.605,z,h,'Aluminio')
                e.panel(m,'Laguna' if j%4==1 else 'Grafito',l,r,.53,z,z+.21)
                e.panel(m,'Aluminio',l,r,.52,h-.52,h-.467)
                k = s+w-(f-s)
                e.section(n,'Grafito',k-.03,k+.03,.445,.606,z,h,'Aluminio')
                e.panel(n,'Bruma' if (floor+j)%4==0 else 'Cielo',k+.054,
                        k+w/3-.13,.555,h-1.08,h-.55)
                e.panel(n,'Junta',l,r,.50,z+.215,z+.27)
                e.panel(n,'Canto',l,r,.51,h-.12,h-.078)
        for part in (p,m,n):
            part.finish()
    # Two-storey frame around the dark centre pair, open at the pavement.
    p = Part(2,'Marco de doble altura')
    for j in (-1,1):
        x = C+j*4.23
        F.section(p,'Marfil',x-.22,x+.22,.016,.49,PLINTH,DECK+PITCH+.18,'Niebla',True)
    F.section(p,'Marfil',C-4.45,C+4.45,.016,.49,DECK+PITCH+.18,DECK+PITCH+.46,solid=True)
    p.finish()


def spine(e,a,b):
    p = Part(6,'Nervio vertical verde petróleo')
    m = Part(6,'Mid Ranuras verticales')
    n = Part(6,'Near Deflectores de la espina')
    e.section(p,'Petróleo',a,b,.15,.63,DECK,ROOF+1.52,'Laguna',True)
    e.section(p,'Marfil',a,a+.39,.025,.22,DECK,ROOF+1.52,solid=True)
    e.section(p,'Profundo',b-1.32,b-.24,.125,.16,DECK,ROOF+1.38,solid=True)
    for j in range(5):
        s = a+.66+j*.33
        e.section(m,'Laguna',s,s+.075,.068,.154,DECK,ROOF+1.46,solid=True)
    for j in range(N):
        z = DECK+j*PITCH
        e.section(p,'Aluminio',b-1.32,b-.24,.06,.16,z+3.15,z+3.27,solid=True)
        for k in range(13):
            h = z+.15+k*.23
            e.section(n,'Grafito',b-1.31,b-.25,.076,.135,h,h+.067,solid=True)
    for part in (p,m,n):
        part.finish()


def roof():
    p = Part(7,'Losa continua y pretil')
    m = Part(7,'Mid Albardillas y registros')
    n = Part(7,'Near Rejillas y remates')
    lip,edge,inner = (inset(UP,d) for d in (.24,.009,.22))
    ledge(p,'Grafito',edge,lip,ROOF-.08,True)
    band(p,'Marfil',edge,ROOF-.08,ROOF+.58)
    ledge(p,'Marfil',edge,inner,ROOF+.58)
    band(p,'Grano',inner[::-1],ROOF,ROOF+.58)
    cap(p,'Cubierta',edge,ROOF)
    # Folded parapet wings taper towards the centre of the avenue elevation.
    for end in (False,True):
        stations = [(1,1.16),(7,1.16),(15,.58)]
        if end:
            stations = [(F.w-s,h) for s,h in reversed(stations)]
        for (a,h),(b,k) in zip(stations,stations[1:]):
            for d in (.025,.205):
                pts = [(*F.xy(s,d),ROOF+t) for s,t in ((a,.58),(b,.58),(b,k),(a,h))]
                pts = list(dict.fromkeys(pts))
                p.face('Marfil' if d<.1 else 'Grano',*(pts if d<.1 else pts[::-1]))
            p.face('Canto',*[(*F.xy(s,d),ROOF+t) for s,d,t in
                             ((a,.025,h),(b,.025,k),(b,.205,k),(a,.205,h))])
        s = F.w-1 if end else 1
        d1,d2 = (.025,.205) if end else (.205,.025)
        wall(p,'Niebla',F.xy(s,d1),F.xy(s,d2),ROOF+.58,ROOF+1.16)
    for i,(a,b) in enumerate(((10,20),(23,36),(39,47))):
        d = 15 if i==1 else 18
        h = TOP if i==1 else ROOF+1.34
        F.section(p,'Grano',a,b,d,d+6,ROOF,h-.17,solid=True)
        F.section(p,'Niebla',a-.14,b+.14,d-.14,d+6.14,h-.17,h,solid=True)
        for j in range(4):
            s = a+.26+j*(b-a)/4
            r = s+(b-a)/4-.49
            F.section(m,'Junta',s,r,d-.095,d+.03,ROOF+.14,h-.3,solid=True)
            for k in range(5):
                y = ROOF+.2+k*.167
                F.section(n,'Aluminio',s,r,d-.14,d-.09,y,y+.035,solid=True)
        for j in range(2):
            s = a+.65+3.7*j
            F.section(m,'Grano',s,s+2.83,d-4,d-1,ROOF,ROOF+.84,'Grafito',True)
            for k in range(9):
                x = s+.12+k*.31
                F.section(n,'Aluminio',x,x+.085,d-3.96,d-1.04,ROOF+.84,ROOF+.9,solid=True)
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
    assert all(n<=budget for n,budget in zip(counts,(5500,11000,23000))),counts
    # Audit entire triangles against both outlines, also after LOD rounding.
    for ring,minimum in ((LOT,-1),(UP,DECK+.001)):
        domain = sh.Polygon(ring)
        sh.prepare(domain)
        for rounded in (False,True):
            xy = [[tuple(round(c*100)/100 for c in v[:2]) if rounded else v[:2]
                   for v in pts] for pts,_,_,level in tris
                  if max(pt[2] for pt in pts)>minimum and (not rounded or level<2)]
            hulls = sh.convex_hull(sh.multipoints(xy))
            bad = hulls[~sh.covers(domain,hulls)]
            assert not len(bad),(len(bad),bad[0])
            if ring is LOT:
                assert sh.distance(sh.LineString(raw[5:7]),hulls).min()>=.06
    (a,c),(b,d),_ = bounds[0]
    return dict(id=ID,x=X,z=Z,groundM=G,heightM=TOP,foundationDepthM=PLINTH,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT / (ID+'.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See integral.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1569293686 and w1569293685 v1 | 11 levels, low strip 1 | height and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {G} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Avenida Justo Arosemena threshold XZ ' + str(E['xz'])
    scene['BaseMetres'] = G
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),94
                view.view_rotation = Vector((-.97,.22,-.23)).to_track_quat('-Z','Y')
    for assemble in (foundation,entrance,lobby,tower,roof):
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
