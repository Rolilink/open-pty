"""P.H. Bonanza Plaza | C1 | estimated envelope, facade and threshold.
Run .venv-blender/bin/python -B models/skyline/bonanza.py from the project root.
OSM outlines and level totals © OpenStreetMap contributors, ODbL 1.0.
See bonanza.plan.json for the terrain notices and scope of original details.
"""
import json
from math import dist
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
from point import Part, edges, mix, wall

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
ID = PLAN['id']
X, Z = PLAN['base']
D = PLAN['design']
GROUND, PLINTH = D['groundM'], D['foundationDepthM']
FIRST, PITCH, DECK = D['firstSlabM'], D['pitchM'], D['podiumHeightM']
TOP = D['heightM']
ROOF = TOP - D['roofScreenM']
FLOORS = D['levels'] - D['podiumLevels']
assert abs(FIRST + (D['podiumLevels']-1)*PITCH - DECK) < 1e-6
assert abs(DECK + FLOORS*PITCH - ROOF) < 1e-6

COLLECTIONS = ('Basamento escalonado', 'Portal de Calle 41', 'Celosías en V',
               'Losas de la torre', 'Vidrios y antepechos', 'Aletas y perfiles', 'Azotea técnica')
PALETTE = {
    'Andesita': ('Concrete','505966'), 'Ceniza': ('Concrete','91969a'),
    'Marfil': ('Concrete','e6dcc6'), 'Caliza': ('Concrete','c4b699'),
    'Crema': ('Paint','fff1d4'), 'Pizarra': ('Paint','384857'),
    'Humo': ('Paint','71808b'), 'Lino': ('Paint','decaa3'),
    'Tinta': ('Metal','233241'), 'Aluminio': ('Metal','a4b6bf'),
    'Latón': ('Metal','bd9059'), 'Estaño': ('Metal','586b78'),
    'Océano': ('Glass','436578'), 'Nube': ('Glass','7595a5'),
    'Acero': ('Glass','577d92'), 'Sombra': ('Glass','243c50'),
    'Umbral': ('Glass','305467'),
}


def outline(key):
    points = PLAN['features'][PLAN[key]]['p']
    assert points[0] == points[-1]
    ring = [(round(x-X,4), round(Z-z,4)) for x,z in points[:-1]]
    return ring if sh.Polygon(ring).exterior.is_ccw else ring[:1]+ring[:0:-1]


def inset(loop, depth):
    # Preserve the correspondence of every corner across successive mitres.
    poly = sh.Polygon(loop).buffer(-depth, join_style='mitre')
    pts = list(poly.exterior.coords)[:-1][::-1]
    assert len(pts) == len(loop)
    start = min(range(len(pts)), key=lambda i: dist(loop[0],pts[i]))
    return pts[start:] + pts[:start]


def cap(part, mat, loop, h, down=False):
    for t in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        pts = list(t.exterior.coords)[:-1]
        if t.exterior.is_ccw == down:
            pts.reverse()
        part.face(mat, *((*p,h) for p in pts))


def belt(part, mat, loop, lo, hi):
    for _,(a,b) in edges(loop):
        wall(part,mat,a,b,lo,hi)


def rim(part, mat, outer, inner, h, down=False):
    for i in range(len(outer)):
        pts = [outer[i-1],outer[i],inner[i],inner[i-1]]
        part.face(mat, *((*p,h) for p in (pts[::-1] if down else pts)))


class Run:
    """Length along a counterclockwise facade and depth into the building."""
    def __init__(self, a, b):
        self.a = a
        self.length = dist(a,b)
        self.u, self.v = [(q-p)/self.length for p,q in zip(a,b)]

    def xy(self, s, depth):
        x,y = self.a
        return x + s*self.u - depth*self.v, y + s*self.v + depth*self.u

    def screen(self, part, color, l, r, depth, lo, hi):
        wall(part,color,self.xy(l,depth),self.xy(r,depth),lo,hi)

    def block(self, part, color, l, r, d, back, lo, hi, side=None, caps=True):
        assert l < r and d < back and lo < hi
        pts = [self.xy(s,t) for s,t in ((l,d),(r,d),(r,back),(l,back))]
        if caps:
            part.prism(color,pts,lo,hi,side)
        else:
            for i in (3,0,1):
                wall(part,(side or color) if i else color,pts[i],pts[(i+1)%4],lo,hi)


LOT, SHAFT = outline('baseFeature'), outline('towerFeature')
assert sh.Polygon(LOT).equals(sh.Polygon(outline('podiumFeature')))
# A centimetre of clearance also contains the quantised silhouettes.
BASE = inset(LOT,.01)
SIDES = [Run(a,b) for _,(a,b) in edges(LOT)]
F = SIDES[1]  # p6 to p5 after changing handedness
E = D['entrance']
C = F.length/2
assert dist(F.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-6
assert dist((-F.v,-F.u),E['inwardXZ']) < 1e-8
L,R = C-E['widthM']/2,C+E['widthM']/2
RUN,DOOR = E['rampLengthM'],E['doorDepthM']
LAND = round(E['landingM']-GROUND,6)


def foundation():
    p = Part(1,'Zócalo y corte de la explanada')
    # Retain the street lip while setting back the longer wall faces.
    # The bevel gives the exposed stone courses room after cm rounding.
    stone = inset(LOT,.075)
    for i in (1,2):
        x,y = stone[i]
        stone[i] = (x+.065*F.v,y-.065*F.u)
    a,b = F.xy(L,.01),F.xy(R,.01)
    c,d = F.xy(R,DOOR),F.xy(L,DOOR)
    cap(p,'Andesita',stone,0,True)
    cap(p,'Caliza',BASE[:2]+[a,d,c,b]+BASE[2:],PLINTH)
    shoulder = PLINTH-.1
    for i,(u,v) in edges(stone):
        if i == 1:
            continue
        wall(p,'Andesita',u,v,0,shoulder)
        p.face('Caliza',(*u,shoulder),(*v,shoulder),
               (*BASE[(i+1)%len(BASE)],PLINTH),(*BASE[i],PLINTH))
    for u,v,w,t in ((stone[1],a,BASE[1],a),(b,stone[2],b,BASE[2])):
        p.face('Andesita',(*u,0),(*v,0),(*v,shoulder),(*t,PLINTH),
               (*w,PLINTH),(*u,shoulder))
    # Five measured-in-model lip samples. Resolve the crossfall into a flat landing.
    lip = []
    for i,(x,z,h) in enumerate(PLAN['terrain']['apronXZHeightM'][:5][::-1]):
        s = L+(R-L)*i/4
        assert dist(F.xy(s,0),(x-X,Z-z)) < 1e-6
        lip.append((*F.xy(s,.01),round(h-GROUND+.012,6)))
    sill = [(*F.xy(L+(R-L)*i/4,RUN),LAND) for i in range(5)]
    for i in range(4):
        u,v = lip[i:i+2]
        p.face('Andesita',(*u[:2],0),(*v[:2],0),v,u)
        p.face('Marfil',u,v,sill[i+1])
        p.face('Marfil',u,sill[i+1],sill[i])
    p.face('Marfil',sill[0],sill[-1],(*c,LAND),(*d,LAND))
    for i,pt in ((0,d),(-1,c)):
        u,v = lip[i],sill[i]
        q = [u,v,(*pt,LAND),(*pt,PLINTH),(*u[:2],PLINTH)]
        p.face('Andesita',*(q if i==0 else q[::-1]))

    p.finish()
    m = Part(1,'Mid Hiladas de piedra sobre el desnivel')
    n = Part(1,'Near Rejillas bajas y juntas')
    for i,f in enumerate(SIDES):
        if i == 1:
            continue
        for h in (1.08,1.72,2.24):
            f.screen(m,'Ceniza',.14,f.length-.14,.045,h,h+.055)
        for j in range(1,int(f.length/2)):
            f.screen(n,'Tinta',j*2,j*2+.035,.025,.22,2.34)
        if i >= 4:
            for j in range(5):
                f.screen(n,'Estaño',.45,f.length-.45,.045,.6+j*.08,.64+j*.08)
    m.finish()
    n.finish()


def arcade():
    p = Part(2,'Pórtico retranqueado y vitrales')
    m = Part(2,'Mid Carpintería y dinteles')
    n = Part(2,'Near Tapajuntas y tiradores')
    ceiling = FIRST-.35
    lobby = inset(LOT,1.28)
    for i,(a,b) in edges(lobby):
        f = SIDES[i]
        if i == 1:
            wall(p,'Acero',a,F.xy(L,1.28),PLINTH,ceiling)
            wall(p,'Acero',F.xy(R,1.28),b,PLINTH,ceiling)
        else:
            wall(p,'Sombra' if i>=4 else 'Océano',a,b,PLINTH,ceiling)
        count = max(1,round(f.length/4.1))
        for j in range(count):
            s = (j+.5)*f.length/count
            if i==1 and L-.8 < s < R+.8:
                continue
            f.block(p,'Marfil',s-.24,s+.24,.23,1.29,PLINTH,ceiling,'Caliza',False)
            f.screen(m,'Lino',s-.13,s+.13,.21,PLINTH+.22,ceiling-.22)
            f.block(n,'Latón',s-.026,s+.026,.18,.23,PLINTH+.22,ceiling-.22)
        for j in range(1,int(f.length/1.14)):
            s = j*1.14
            if 1.4<s<f.length-1.4 and (i!=1 or s<L-.1 or s>R+.1):
                f.block(m,'Estaño',s-.034,s+.034,1.18,1.28,PLINTH,ceiling,caps=False)
                f.screen(n,'Aluminio',s-.019,s+.019,1.16,PLINTH,ceiling)
        for l,r in ([(1.34,L),(R,f.length-1.34)] if i==1 else [(1.34,f.length-1.34)]):
            f.screen(m,'Tinta',l,r,1.17,ceiling-.62,ceiling-.53)
            f.screen(n,'Latón',l,r,1.15,PLINTH+.11,PLINTH+.16)
    for l,r in ((L-.62,L),(R,R+.62)):
        F.block(p,'Pizarra',l,r,.08,DOOR,PLINTH,ceiling)
        F.block(m,'Latón',l+.08,r-.08,.05,.09,PLINTH+.1,ceiling-.23)
        for j in range(4):
            s = l+.14+j*.11
            F.block(n,'Tinta',s,s+.028,.025,.055,PLINTH+.12,ceiling-.28)
    F.screen(p,'Umbral',L,R,DOOR,LAND,ceiling)
    F.block(p,'Marfil',L-.86,R+.86,.025,DOOR,ceiling-.29,ceiling,'Lino')
    F.block(p,'Tinta',L,R,DOOR-.15,DOOR,LAND+2.42,LAND+2.54)
    for s in (C-1.28,C,C+1.28):
        F.block(p,'Aluminio',s-.043,s+.043,DOOR-.12,DOOR,LAND,LAND+2.42,caps=False)
    for s in (C-.14,C+.14):
        F.block(n,'Latón',s-.024,s+.024,DOOR-.21,DOOR,LAND+.72,LAND+1.53)
    for j in range(14):
        s = L+.2+.4*j
        F.block(m,'Caliza',s-.041,s+.041,.16,DOOR-.16,ceiling-.37,ceiling-.29)
    for q in (p,m,n):
        q.finish()


def podium():
    p = Part(3,'Bandas de borde y celosías partidas')
    m = Part(3,'Mid Retornos de las lamas y montantes')
    n = Part(3,'Near Lamas intermedias y cantos')
    back = inset(LOT,.78)
    cap(p,'Caliza',BASE,FIRST-.35,True)
    for k in range(D['podiumLevels']):
        h = FIRST+k*PITCH
        belt(p,'Marfil',BASE,h-.35,h)
        if k:
            rim(p,'Pizarra',BASE,back,h-.35,True)
        if k < D['podiumLevels']-1:
            rim(p,'Ceniza',BASE,back,h)
            belt(p,'Tinta',back,h,h+PITCH-.35)
    cap(p,'Ceniza',BASE,DECK)
    # Broad folded corner piers shade the ends of the slat banks.
    corners = inset(LOT,.035)
    for i in (0,1,2,4):
        a,b = corners[i],back[i]
        for k in (-1,1):
            j = (i+k)%len(BASE)
            c,d = corners[j],back[j]
            u = mix(a,c,.53/dist(a,c))
            v = mix(b,d,.53/dist(b,d))
            pts = [a,u,v,b] if k==1 else [b,v,u,a]
            for _,(s,t) in edges(pts):
                if {s,t}!={a,b} and {s,t}!={b,v}:
                    wall(p,'Marfil',s,t,FIRST,DECK-.35)

    def blade(part, f, l, r, left, right, width, color, detail):
        # Sloped front face, folded return at the upper lip.
        a,b = f.xy(l,.16),f.xy(r,.16)
        part.face(color,(*a,left),(*b,right),(*b,right+width),(*a,left+width))
        detail.face('Estaño',(*a,left+width),(*b,right+width),
                    (*f.xy(r,.73),right+width+.04),(*f.xy(l,.73),left+width+.04))

    for i,f in enumerate(SIDES):
        bays = max(1,round(f.length/6))
        length = (f.length-.96)/bays
        for j in range(bays):
            l,r = .48+j*length,.48+(j+1)*length
            s = (l+r)/2
            f.block(p,'Crema',l-.1,l+.1,.04,.82,FIRST,DECK-.35,'Caliza',False)
            f.block(m,'Estaño',s-.05,s+.05,.34,.79,FIRST,DECK-.35,caps=False)
            for k in range(3):
                h = FIRST+k*PITCH
                for row in range(7):
                    inner = h+.13+row*.326
                    outer = inner+.45
                    for a,b,y,z in ((l+.11,s-.08,outer,inner),(s+.08,r-.11,inner,outer)):
                        if row%2:
                            blade(n,f,a,b,y,z,.095,'Aluminio',n)
                        else:
                            blade(p,f,a,b,y,z,.173,'Lino' if i==1 else 'Humo',m)
                f.screen(n,'Latón',s-.064,s+.064,.31,h+.14,h+2.62)
        if (i+1)%len(BASE) not in (0,1,2,4):
            f.block(p,'Marfil',f.length-.48,f.length-.17,.07,.86,FIRST,DECK-.35,'Caliza',False)
    for q in (p,m,n):
        q.finish()


def tower():
    slabs = Part(4,'Dieciséis losas plegadas')
    skin = Part(5,'Paños azul gris de las facetas')
    fins = Part(6,'Aletas crema de altura completa')
    edges_mid = Part(4,'Mid Goterones bajo los vuelos')
    mid = Part(5,'Mid Vidrios de antepecho')
    near = Part(5,'Near Travesaños y reflejos')
    blades = Part(6,'Mid Aletas secundarias en tramos de cuatro pisos')
    frames = Part(6,'Near Perfiles en los huecos de cada planta')
    lip,glass = inset(SHAFT,.125),inset(SHAFT,.59)
    outer = inset(SHAFT,.026)
    for k in range(FLOORS):
        lo = DECK+k*PITCH
        hi = lo+PITCH
        belt(slabs,'Marfil',lip,hi-.225,hi)
        rim(slabs,'Pizarra',lip,glass,hi-.225,True)
        if k < FLOORS-1:
            rim(slabs,'Ceniza',lip,glass,hi)
        for i,(a,b) in edges(glass):
            tint = ('Acero','Nube','Océano','Acero','Océano')[(i*3+k//4)%5]
            if i in (3,6,9,13,19):
                tint = 'Pizarra'
            wall(skin,tint,a,b,lo,hi-.225)
    # Interpolate between matching mitres. Wide and narrow facets keep
    # their own bay counts even at the re-entrant corners.
    for i,(a,b) in edges(glass):
        j = (i+1)%len(glass)
        length = dist(a,b)
        bays = max(1,round(length/1.42))
        def pt(t,d):
            return mix(mix(outer[i],outer[j],t),mix(a,b,t),d)
        def pane(part,mat,l,r,d,z,h):
            wall(part,mat,pt(l,d),pt(r,d),z,h)
        def fin(part,mat,t,width,d,z,h,shade):
            l,r = t-width/length/2,t+width/length/2
            assert 0 < l < r < 1
            wall(part,shade,pt(l,1),pt(l,d),z,h)
            pane(part,mat,l,r,d,z,h)
            wall(part,shade,pt(r,d),pt(r,1),z,h)
        front = i >= 15
        for q in range(0,bays,2):
            t = (q+.22)/bays
            width = .205 if front else .18
            fin(fins,'Crema',t,width,0,DECK,ROOF,'Caliza')
            # Slate cuffs line up every fourth storey across the faceted front.
            if front:
                for storey in (4,8,12):
                    z = DECK+storey*PITCH
                    fin(blades,'Pizarra',t,width+.024,-.021,z-.46,z+.1,'Estaño')
        for group in range(4):
            z = DECK+group*4*PITCH
            for q in range(1,bays,2):
                fin(blades,'Lino' if (group+i)%3 else 'Estaño',(q+.22)/bays,
                    .14,.1,z,z+4*PITCH-.225,'Humo')
        for k in range(FLOORS):
            lo = DECK+k*PITCH
            hi = lo+PITCH-.225
            pane(mid,'Sombra' if (k+i)%4 else 'Estaño',0,1,.956,lo,lo+.62)
            pane(edges_mid,'Humo',0,1,.14,hi+.015,hi+.065)
            pane(near,'Aluminio',0,1,.82,hi-.54,hi-.49)
            for q in range(bays):
                t = (q+.72)/bays
                fin(frames,'Tinta',t,.062,.71,lo,hi,'Estaño')
                pane(near,'Aluminio',q/bays,(q+1)/bays,.86,lo+.61,lo+.67)
                if (q+i+k//2)%4==0:
                    pane(near,'Nube',(q+.31)/bays,(q+.68)/bays,.972,lo+.68,hi-.56)
    for q in (slabs,skin,fins,edges_mid,mid,near,blades,frames):
        q.finish()


def rooftop():
    p = Part(7,'Cornisa fina y cámara de instalaciones')
    m = Part(7,'Mid Pretil y persianas de la cubierta')
    n = Part(7,'Near Rejillas de ventilación y marcos')
    lip = inset(SHAFT,.125)
    cap(p,'Ceniza',lip,ROOF)
    out,inn = inset(SHAFT,.018),inset(SHAFT,.32)
    belt(p,'Crema',out,ROOF,ROOF+.24)
    rim(p,'Pizarra',out,lip,ROOF,True)
    rim(p,'Marfil',out,inn,ROOF+.24)
    belt(p,'Humo',inn[::-1],ROOF,ROOF+.24)
    belt(m,'Pizarra',inn,ROOF+.24,ROOF+.84)
    belt(m,'Humo',inset(SHAFT,.44)[::-1],ROOF+.24,ROOF+.84)
    rim(m,'Aluminio',inn,inset(SHAFT,.44),ROOF+.84)
    def xy(a,b):
        return -a*F.u-b*F.v,-a*F.v+b*F.u
    box = [xy(a,b) for a,b in [(-5,-7.5),(4,-7.5),(4,-1.4),(-5,-1.4)]][::-1]
    belt(p,'Pizarra',box,ROOF,TOP-.22)
    belt(p,'Marfil',box,TOP-.22,TOP)
    cap(p,'Humo',box,TOP)
    for _,(a,b) in edges(box):
        f = Run(a,b)
        for j in range(5):
            h = ROOF+.23+j*.45
            f.screen(p,'Estaño',.12,f.length-.12,-.08,h,h+.19)
            f.block(m,'Aluminio',.12,f.length-.12,-.15,-.06,h+.16,h+.21)
        for j in range(1,round(f.length/.38)):
            s = j*.38
            f.block(n,'Tinta',s-.036,s+.036,-.2,.01,ROOF+.06,TOP-.22)
    for j in range(3):
        a = -4.92+j*2.35
        pts = [xy(a,-.4),xy(a+1.88,-.4),xy(a+1.88,1.5),xy(a,1.5)][::-1]
        m.prism('Estaño',pts,ROOF,ROOF+1.23,'Aluminio')
        f = Run(pts[0],pts[1])
        for k in range(8):
            f.block(n,'Tinta',.1,1.78,.12+k*.21,.22+k*.21,ROOF+1.23,ROOF+1.29)
    for q in (p,m,n):
        q.finish()


def audit(tris):
    counts, bounds = [], []
    for tier in range(3):
        rows = [t for t in tris if t[3]<=tier]
        counts.append(len(rows))
        coords = {p for pts,*_ in rows for p in pts}
        bounds.append([(min(a),max(a)) for a in zip(*coords)])
        assert {t[1] for t in rows} == set(kit.GROUPS)
        assert all(len({tuple(round(c*100) for c in p) for p in pts})==3 for pts,*_ in rows)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2]==(0,TOP)
    for loop,lower in ((LOT,-1),(SHAFT,DECK+.001)):
        domain = sh.Polygon(loop).buffer(-.0071)
        sh.prepare(domain)
        xy = [[pt[:2] for pt in pts] for pts,*_ in tris if max(pt[2] for pt in pts)>lower]
        shapes = sh.convex_hull(sh.multipoints(xy))
        bad = shapes[~sh.covers(domain,shapes)]
        assert not len(bad),(len(bad),bad[0])
    assert all(n<=budget for n,budget in zip(counts,(5500,11000,23000))),counts
    (a,c),(b,d),_ = bounds[0]
    return dict(id=ID,x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=PLINTH,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT / (ID+'.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See bonanza.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1315833798 v3, w1568393504 v1, w1568393505 v2 | '+D['estimates']
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 41 threshold XZ ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),102
                view.view_rotation = Vector((F.v,-F.u,-.18)).to_track_quat('Z','Y')
    for assemble in (foundation,arcade,podium,tower,rooftop):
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
