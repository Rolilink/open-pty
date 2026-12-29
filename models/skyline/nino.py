"""Hospital del Niño · C1. Run with .venv-blender/bin/python -B.
© OpenStreetMap contributors ODbL-1.0. See nino.plan.json for revisions,
adjusted terrain and notices. Original estimated details only CC0 1.0.
"""
import json
from math import cos, dist, sin, tau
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
from point import Part, edges, wall

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
GROUND, FLOOR = D['groundM'], D['foundationDepthM']
DECK, PITCH = D['podiumHeightM'], D['pitchM']
ROOF, TOP = D['roofHeightM'], D['heightM']
E = D['entrance']
STORIES = D['levels'] - D['podiumLevels']
assert abs(DECK + PITCH*STORIES - ROOF) < 1e-6
assert abs(ROOF + D['roofScreenM'] - TOP) < 1e-6

COLLECTIONS = ('Cimientos y umbral', 'Pórtico de Calle 34 Este', 'Galería baja',
               'Ala alta', 'Retícula azul', 'Quiebrasoles y carpintería', 'Azotea')
PALETTE = {
    'Zócalo': ('Concrete','718089'), 'Terrazo': ('Concrete','d4c9b5'),
    'Marfil': ('Concrete','f4f1e3'), 'Niebla': ('Concrete','b3c2c5'),
    'Cubierta': ('Concrete','9faeb3'), 'Cobalto': ('Paint','125bc7'),
    'Ultramar': ('Paint','123e91'), 'Celeste': ('Paint','4d9ae0'),
    'Escarlata': ('Paint','ea3335'), 'Carmín': ('Paint','aa202f'),
    'Mango': ('Paint','ff8b2a'), 'Limón': ('Paint','ffd43d'),
    'Hoja': ('Paint','54b965'), 'Turquesa': ('Paint','00acae'),
    'Aluminio': ('Metal','d5e0e5'), 'Acero': ('Metal','859eae'),
    'Antracita': ('Metal','314860'), 'Perfil': ('Metal','57758a'),
    'Laguna': ('Glass','558fa4'), 'Cielo': ('Glass','78acbc'),
    'Azul gris': ('Glass','43677f'), 'Fondo': ('Glass','213d55'),
    'Reflejo': ('Glass','8ac7cf'),
}


def loop(key):
    p = PLAN['features'][PLAN[key]]['p']
    assert p[0] == p[-1]
    points = [(round(x-X,4),round(Z-z,4)) for x,z in p[:-1]]
    if not sh.Polygon(points).exterior.is_ccw:
        points[1:] = reversed(points[1:])
    return points


class Run:
    """Counterclockwise facade. Positive depth runs into the building."""
    def __init__(self, a, b):
        self.a = a
        self.length = dist(a,b)
        self.u, self.v = [(j-i)/self.length for i,j in zip(a,b)]

    def xy(self, s, depth):
        return (self.a[0]+s*self.u-depth*self.v, self.a[1]+s*self.v+depth*self.u)

    def pane(self, p, color, l, r, d, h, k):
        wall(p,color,self.xy(l,d),self.xy(r,d),h,k)

    def block(self, p, color, l, r, d, back, h, k, sides=None, ends=True):
        assert l < r and d < back and h < k
        ring = [self.xy(s,t) for s,t in ((l,d),(r,d),(r,back),(l,back))]
        for i in (3,0,1):
            wall(p,(sides or color) if i else color,ring[i],ring[(i+1)%4],h,k)
        if ends:
            p.face(color,*[(*q,k) for q in ring])
            p.face(sides or color,*[(*q,h) for q in reversed(ring)])


def runs(ring):
    return [Run(a,b) for _,(a,b) in edges(ring)]


def inset(ring, depth):
    # Equal offsets give a half-angle miter, even at almost straight joints.
    lines = runs(ring)
    result = []
    for i,b in enumerate(lines):
        a = lines[i-1]
        scale = depth/(1+a.u*b.u+a.v*b.v)
        result.append(b.xy(scale*(a.u*b.v-a.v*b.u),depth))
    assert sh.Polygon(ring).contains(sh.Polygon(result))
    return result


def belt(p, color, ring, h, k):
    for _,(a,b) in edges(ring):
        wall(p,color,a,b,h,k)


def cap(p, color, ring, z, down=False):
    for t in sh.constrained_delaunay_triangles(sh.Polygon(ring)).geoms:
        q = list(t.exterior.coords)[:-1]
        if t.exterior.is_ccw == down:
            q.reverse()
        p.face(color,*[(*a,z) for a in q])


LOT, HIGH, LOW = map(loop, ('baseFeature','towerFeature','podiumFeature'))
assert sh.Polygon(LOT).equals(sh.Polygon(HIGH).union(sh.Polygon(LOW)))
FRONT = runs(LOT)[9]
C, RUN, DOOR = E['stationM'], E['rampLengthM'], E['doorDepthM']
L, R = C-E['widthM']/2, C+E['widthM']/2
assert dist(FRONT.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-6
assert dist((-FRONT.v,-FRONT.u),E['inwardXZ']) < 1e-8
assert abs(GROUND+FLOOR-E['landingM']) < 1e-6


def base():
    p = Part(1,'Plinto con rampa y rellano continuo')
    f = FRONT
    cap(p,'Zócalo',LOT,0,True)
    for i,(a,b) in edges(LOT):
        if i != 9:
            wall(p,'Zócalo',a,b,0,FLOOR)
    a,b = f.xy(L,0),f.xy(R,0)
    c,d = f.xy(R,RUN),f.xy(L,RUN)
    wall(p,'Zócalo',LOT[9],a,0,FLOOR)
    wall(p,'Zócalo',b,LOT[0],0,FLOOR)
    # The cap continues through the door plane to the far side of the lot.
    cap(p,'Terrazo',LOT+[a,d,c,b],FLOOR)
    apron = PLAN['terrain']['apronXZHeightM']
    h,k = FLOOR,round(apron[2][2]-GROUND+.005,6)
    assert h > apron[0][2]-GROUND and 0 < FLOOR-k < .05*RUN
    p.face('Zócalo',(*a,0),(*b,0),(*b,k),(*a,h))
    p.face('Terrazo',(*a,h),(*b,k),(*c,FLOOR))
    p.face('Terrazo',(*a,h),(*c,FLOOR),(*d,FLOOR))
    p.face('Zócalo',(*b,k),(*b,FLOOR),(*c,FLOOR))
    p.finish()
    p = Part(3,'Losa de transición')
    ring = inset(LOT,.026)
    cap(p,'Niebla',ring,DECK-.32,True)
    belt(p,'Marfil',ring,DECK-.32,DECK)
    cap(p,'Cubierta',ring,DECK)
    p.finish()


def interface():
    # A flat return 12 mm behind the shared edge, in front of all slab ends.
    f = runs(LOT)[7]
    assert dist(f.a,HIGH[4]) < 1e-6 and dist(LOT[8],HIGH[5]) < 1e-6
    p = Part(4,'Paño liso entre juntas')
    f.block(p,'Marfil',.012,f.length-.012,.012,1.02,FLOOR,ROOF)
    p.finish()


def entrance():
    f = FRONT
    p = Part(2,'Vestíbulo retranqueado y marco escarlata')
    m,n = C-3.68,C+3.68
    ceiling = DECK-.32
    # Return walls enclose a deep, glazed recess. Leave the approach clear.
    inner = inset(LOT,1)
    wall(p,'Marfil',inner[9],f.xy(m,1),FLOOR,ceiling)
    wall(p,'Marfil',f.xy(n,1),inner[0],FLOOR,ceiling)
    for s,t in ((m,1),(n,DOOR)):
        wall(p,'Laguna',f.xy(s,t),f.xy(s,1+DOOR-t),FLOOR,ceiling)
    for j in range(6):
        l,r = m+j*(n-m)/6,m+(j+1)*(n-m)/6
        f.pane(p,'Azul gris' if j in (2,3) else 'Reflejo',l,r,DOOR,FLOOR,3.01)
        f.pane(p,'Laguna',l,r,DOOR,3.01,ceiling)
        if j and j != 3:
            f.block(p,'Aluminio',l-.033,l+.033,DOOR-.085,DOOR,FLOOR,ceiling,ends=False)
    f.block(p,'Aluminio',m,n,3.37,DOOR,2.96,3.07)
    f.block(p,'Escarlata',m-.45,n+.39,.055,1.14,3.08,ceiling,'Carmín')
    f.block(p,'Escarlata',n-.04,n+.39,.055,1.06,FLOOR,3.08,'Carmín',False)
    f.block(p,'Carmín',m-.45,m-.15,.055,1.06,2.48,3.08)
    post = [f.xy(m+.26+.198*cos(i*tau/24),.51+.198*sin(i*tau/24)) for i in range(24)]
    belt(p,'Aluminio',post,FLOOR,3.08)
    p.finish()
    p = Part(2,'Mid Hojas de vidrio y dinteles')
    for s in (m,n):
        for d in (1.08,2.22,3.43):
            f.block(p,'Aluminio',s-.045,s+.045,d-.04,d+.04,FLOOR,ceiling,ends=False)
    for s in (C-1.23,C+1.23):
        f.block(p,'Antracita',s-.08,s+.08,3.29,3.41,FLOOR,2.96)
    f.pane(p,'Aluminio',C-.026,C+.026,3.48,FLOOR,2.96)
    f.block(p,'Carmín',m-.44,n+.38,.035,.065,3.12,3.17)
    p.finish()
    p = Part(2,'Near Cercos y remate de aluminio')
    for s in (C-.14,C+.14):
        f.block(p,'Aluminio',s-.023,s+.023,3.34,3.49,1.32,1.96)
    for d in (1.45,2.04,2.63,3.22):
        f.block(p,'Aluminio',m,n,d,d+.05,ceiling-.07,ceiling)
    for z in (FLOOR,2.98):
        p.prism('Acero',[f.xy(m+.26+.223*cos(i*tau/24),.51+.223*sin(i*tau/24))
                         for i in range(24)],z,z+.09)
    p.finish()

def gallery():
    ceiling = DECK-.32
    inner = inset(LOT,1)
    p = Part(3,'Galería con pilares azules y lamas de color')
    q = Part(3,'Mid Celosías y montantes de la galería')
    r = Part(3,'Near Rejillas y marcos de la galería')
    for i,f in enumerate(runs(LOT)):
        if i == 7:
            # Behind the blank interface.
            wall(p,'Niebla',inner[i],inner[i+1],FLOOR,ceiling)
            continue
        a,b = .98,f.length-.98
        if i == 9:
            a = C+4.22
        else:
            wall(p,'Marfil',inner[i],inner[i+1],FLOOR,ceiling)
        count = max(1,round((b-a)/3.55))
        w = (b-a)/count
        for j in range(count+1):
            s = a+j*w
            bright = i == 9 or (i == 0 and j <= 4)
            f.block(p,'Cobalto' if bright else 'Marfil',s-.135,s+.135,.125,.57,
                    FLOOR,ceiling,'Ultramar' if bright else 'Niebla',False)
            f.pane(r,'Celeste' if bright else 'Niebla',s-.11,s+.11,.10,FLOOR,FLOOR+.24)
            if j == count:
                break
            l,h = s+.15,s+w-.15
            vent = (i+j)%4 == 2 and not bright
            f.pane(p,'Fondo' if vent else 'Laguna',l,h,.95,.88,3.44)
            f.block(p,'Niebla',l,h,.65,1,FLOOR,.88)
            f.block(p,'Ultramar',s+.135,s+w-.135,.16,.99,3.38,3.63)
            if bright:
                for k,color in enumerate(('Mango','Limón','Hoja')):
                    t = s+.23+k*(w-.46)/3
                    f.block(p,color,t,t+.28,.04,.97,3.04,3.38)
                    f.pane(q,'Marfil',t+.02,t+.26,.025,3.28,3.31)
            if vent:
                for k in range(6):
                    z = 1.04+.39*k
                    f.block(q,'Acero',l,h,.71,.94,z,z+.092)
                    f.pane(r,'Perfil',l,h,.75,z+.18,z+.24)
            else:
                f.pane(p,'Azul gris',l,h,.92,2.84,3.37)
                f.block(q,'Aluminio',l,h,.82,.95,2.77,2.86)
                for k in (1,2):
                    t = l+(h-l)*k/3
                    f.block(q,'Antracita',t-.031,t+.031,.81,.95,.88,3.38,ends=False)
                    f.pane(r,'Aluminio',t-.017,t+.017,.79,.9,3.36)
                for t in (l,h-.06):
                    f.block(r,'Perfil',t,t+.06,.76,.95,.88,3.38,ends=False)
                f.block(r,'Acero',l,h,.6,.94,.88,.94)
    for part in (p,q,r):
        part.finish()


def elevations():
    shell = inset(HIGH,.64)
    outer = inset(HIGH,.035)
    p = Part(4,'Fachadas claras y aleros de entrepiso')
    belt(p,'Marfil',shell,DECK,ROOF-.25)
    for level in range(STORIES):
        k = DECK+(level+1)*PITCH
        # Full slabs keep the silhouette and shadow line at every distance.
        cap(p,'Niebla',outer,k-.25,True)
        belt(p,'Marfil',outer,k-.25,k)
        cap(p,'Cubierta' if level == STORIES-1 else 'Niebla',outer,k)
    p.finish()
    for i,f in enumerate(runs(HIGH)):
        if i == 4:
            continue
        name = f' · frente {i+1}'
        grid = Part(5,'Retícula y vanos'+name)
        fins = Part(6,'Aletas primarias'+name)
        frames = Part(6,'Mid Perfiles y travesaños'+name)
        trim = Part(6,'Near Vierteaguas y respiraderos'+name)
        a,b = .85,f.length-.85
        count = round((b-a)/3.25)
        w = (b-a)/count
        for j in range(count+1):
            s = a+j*w
            f.block(grid,'Cobalto',s-.105,s+.105,.072,.64,DECK,ROOF-.25,'Ultramar',False)
        for level in range(STORIES):
            z = DECK+level*PITCH
            bottom,head = z+.69,z+2.79
            f.block(grid,'Cobalto',a-.105,b+.105,.045,.64,z+.14,z+.52,'Ultramar')
            f.pane(frames,'Celeste',a-.105,b+.105,.028,z+.48,z+.52)
            for j in range(count):
                s = a+j*w
                l,r = s+.105,s+w-.105
                # Recessed lights divided into unequal operable and fixed fields.
                glass = ('Laguna','Azul gris','Cielo','Laguna','Azul gris')[(i+2*j+level//2)%5]
                f.pane(grid,glass,l,r,.594,bottom,head)
                f.pane(grid,'Fondo',l,r,.57,head-.37,head)
                t = l+(r-l)*(.32 if j%2 else .68)
                if (j+level//2+i)%3 != 1:
                    color = ('Limón','Escarlata','Turquesa','Mango','Limón','Escarlata')[(j+2*i+level//2)%6]
                    f.block(fins,color,t-.071,t+.071,.091,.584,z+.52,z+3)
                else:
                    f.pane(fins,'Aluminio',t-.032,t+.032,.51,bottom,head)
                mid = (l+t)/2 if j%2==0 else (t+r)/2
                f.block(frames,'Aluminio',mid-.029,mid+.029,.479,.59,bottom,head,ends=False)
                f.block(frames,'Acero',l,r,.475,.59,head-.397,head-.333)
                f.block(frames,'Marfil',l,r,.265,.64,bottom-.135,bottom,'Niebla')
                for x in (l,r-.064):
                    f.block(trim,'Perfil',x,x+.064,.41,.59,bottom,head,ends=False)
                f.block(trim,'Antracita',l,r,.34,.64,head,head+.09)
                f.block(trim,'Aluminio',l,r,.24,.6,bottom,bottom+.049)
                left,right = (l+.07,t-.08) if j%2 else (t+.08,r-.07)
                for k in range(3):
                    y = head-.295+k*.097
                    f.block(trim,'Acero',left,right,.426,.57,y,y+.035)
        for part in (grid,fins,frames,trim):
            part.finish()


def roof():
    p = Part(7,'Pretil perimetral y recintos técnicos')
    q = Part(7,'Mid Persianas y bancadas')
    r = Part(7,'Near Sombreretes y nervios de cubierta')
    h = ROOF+D['parapetM']
    a,b = inset(HIGH,.085),inset(HIGH,.28)
    belt(p,'Marfil',a,ROOF,h)
    belt(p,'Niebla',b[::-1],ROOF,h)
    for i in range(len(a)):
        p.face('Aluminio',*[(x,y,h) for x,y in (a[i-1],a[i],b[i],b[i-1])])
    f = runs(HIGH)[0]
    for l,s,d,back,top in ((6,16,9,14,TOP),(9,14,14.2,18,ROOF+1.16),
                           (5,10,19.2,22.2,ROOF+.88),(12,17,19.2,22.2,ROOF+.88)):
        corners = [f.xy(x,y) for x,y in ((l,d),(s,d),(s,back),(l,back))]
        belt(p,'Niebla',corners,ROOF,top-.12)
        p.prism('Marfil',corners,top-.12,top,'Acero')
        for edge in runs(corners):
            w = edge.length
            edge.pane(p,'Perfil',.32,w-.32,-.025,ROOF+.18,top-.22)
            for i in range(int((top-ROOF-.4)/.14)):
                z = ROOF+.2+i*.14
                edge.block(q,'Acero',.32,w-.32,-.105,-.025,z,z+.045)
            for j in range(1,round(w)):
                x = w*j/round(w)
                edge.block(r,'Aluminio',x-.025,x+.025,-.134,0,ROOF+.18,top-.22)
    for j in range(3):
        x = 6.5+3.35*j
        ring = [f.xy(x+.82*cos(k*tau/16),5+.82*sin(k*tau/16)) for k in range(16)]
        q.prism('Acero',ring,ROOF,ROOF+.76,'Antracita')
        for k in range(-3,4):
            span = (.79**2-(.19*k)**2)**.5
            f.block(r,'Aluminio',x-span,x+span,5+k*.19-.025,5+k*.19+.025,ROOF+.76,ROOF+.82)
    for part in (p,q,r):
        part.finish()

def audit(triangles):
    counts,bounds = [],[]
    for tier in range(3):
        rows = [row for row in triangles if row[3]<=tier]
        counts.append(len(rows))
        assert {row[1] for row in rows} == set(kit.GROUPS)
        bounds.append([(min(axis),max(axis)) for axis in
                       zip(*(v for pts,*_ in rows for v in pts))])
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2][0]==0 and abs(bounds[0][2][1]-TOP)<.00001
    for ring,cut,margin in ((LOT,-1,.000005),(HIGH,DECK+.001,-.008)):
        region = sh.Polygon(ring).buffer(margin)
        sh.prepare(region)
        xy = [[v[:2] for v in pts] for pts,*_ in triangles if max(v[2] for v in pts)>cut]
        shapes = sh.convex_hull(sh.multipoints(xy))
        bad = shapes[~sh.covers(region,shapes)]
        assert not len(bad),(len(bad),bad[0])
    assert all(n<=limit for n,limit in zip(counts,(5500,11000,23000))),counts
    assert all(len({tuple(round(v*100) for v in pt) for pt in pts})==3
               for pts,*_ in triangles)
    a,b,c,d = sh.Polygon(LOT).bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=FLOOR,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = Path(__file__).with_suffix('.blend').resolve()
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    terrain = PLAN['terrain']
    kit.CREDIT = ' '.join((PLAN['credit'],terrain['credit'],terrain['disclaimer'],
                           PLAN['originalDetails'],'See nino.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w146800484 v4, w1583849108 and w1583849109 v1 | 5 and 1 total levels | height and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 34 Este threshold XZ ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,8),59
                view.view_rotation = Vector((-.29,-.96,-.18)).to_track_quat('-Z','Y')
    for make in (base,interface,entrance,gallery,elevations,roof):
        active()
        make()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    triangles = list(kit.geometry())
    assert audit(triangles)==placement
    kit.export(triangles)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
