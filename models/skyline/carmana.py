"""Condominio Carmana | C1. Rebuild with .venv-blender/bin/python -B models/skyline/carmana.py
Projected ways © OpenStreetMap contributors ODbL-1.0. See carmana.plan.json.
CC0 1.0 for original details only. Geometry above grade is an estimate.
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
ID, (X, Z), D = PLAN['id'], PLAN['base'], PLAN['design']
GROUND, DECK, PITCH = D['groundM'], D['podiumHeightM'], D['pitchM']
ROOF, TOP, ENTRY = D['roofSlabM'], D['heightM'], D['entrance']
FLOORS = D['levels'] - D['podiumLevels']
assert abs(DECK+FLOORS*PITCH-ROOF) < 1e-6 and ROOF+D['roofScreenM'] == TOP

COLLECTIONS = ('Zócalo de ladera', 'Portal de Avenida Central', 'Terraza y celosías',
               'Losas de marfil', 'Alas y patios', 'Balcones y parasoles', 'Azotea')
PALETTE = {
    'Lava': ('Concrete','585450'), 'Toba': ('Concrete','988675'),
    'Caliza': ('Concrete','d9c5aa'), 'Arena': ('Concrete','e2cda9'),
    'Nube': ('Concrete','b5b5a7'), 'Marfil': ('Paint','fff1d6'),
    'Albaricoque': ('Paint','e69b6e'), 'Teja': ('Paint','b56245'),
    'Salvia': ('Paint','94ae98'), 'Oliva': ('Paint','617d71'),
    'Vainilla': ('Paint','f1d6aa'), 'Café': ('Metal','483e35'),
    'Latón': ('Metal','c38d56'), 'Hueso': ('Metal','e2d6bf'),
    'Peltre': ('Metal','788784'), 'Sombra': ('Glass','263f44'),
    'Estuario': ('Glass','41646a'), 'Agua': ('Glass','638785'),
    'Cielo': ('Glass','86a3a0')
}


def outline(key):
    p = PLAN['features'][PLAN[key]]['p']
    assert p[0] == p[-1]
    return [(round(x-X,4),round(Z-z,4)) for x,z in p[:-1]]


class Face:
    """Read each original edge backwards so positive depth points indoors."""
    def __init__(self, start, end):
        self.a = end
        self.w = dist(start,end)
        self.u, self.v = ((b-a)/self.w for a,b in zip(end,start))

    def pt(self, s, d):
        return self.a[0]+s*self.u-d*self.v, self.a[1]+s*self.v+d*self.u

    def rect(self, l,r,d,b):
        assert l < r and d < b
        return [self.pt(l,d),self.pt(r,d),self.pt(r,b),self.pt(l,b)]

    def panel(self, part, color, l,r,d,lo,hi):
        assert lo < hi
        wall(part,color,self.pt(l,d),self.pt(r,d),lo,hi)

    def blade(self, part, color, l,r,d,b,lo,hi, side=None):
        # Three exposed faces between slabs, open at the embedded back.
        q = self.rect(l,r,d,b)
        for i in (-1,0,1):
            wall(part,side if i and side else color,q[i],q[i+1],lo,hi)

    def block(self, part, color, l,r,d,b,lo,hi, cap=None):
        part.prism(color,self.rect(l,r,d,b),lo,hi,cap)

    def plane(self, part, color, l,r,d,b,h,down=False):
        q = self.rect(l,r,d,b)
        part.face(color,*[(*a,h) for a in (q[::-1] if down else q)])


def faces(loop):
    return [Face(a,b) for _,(a,b) in edges(loop)]


def inset(loop, d):
    # Intersect shifted supporting lines. Retain all forty corners in order.
    fs = faces(loop)
    ring = []
    for i,(x,y) in enumerate(loop):
        a,b = fs[i-1],fs[i]
        k = d/(1+a.u*b.u+a.v*b.v)
        ring.append((x-k*(a.v+b.v),y+k*(a.u+b.u)))
    assert sh.Polygon(ring).is_valid and sh.Polygon(loop).contains(sh.Polygon(ring))
    return ring


def cap(part, color, loop, h, down=False):
    for tri in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        q = list(tri.exterior.coords)[:-1]
        if tri.exterior.is_ccw == down:
            q.reverse()
        part.face(color,*[(*a,h) for a in q])


def belt(part, color, loop, lo,hi):
    for _,(a,b) in edges(loop):
        wall(part,color,b,a,lo,hi)


def lip(part, color, outer, inner, h, down=False):
    for i,a in enumerate(outer):
        q = [a,outer[i-1],inner[i-1],inner[i]]
        part.face(color,*[(*p,h) for p in (q[::-1] if down else q)])


LOT, SHAFT = outline('baseFeature'), outline('towerFeature')
assert sh.Polygon(LOT).equals(sh.Polygon(outline('podiumFeature')))
assert not any(sh.Polygon(q).exterior.is_ccw for q in (LOT,SHAFT))
BASE = LOT.copy()
party = faces(LOT)[1]
BASE[1], BASE[2] = [party.pt(s,D['partyInsetM']) for s in (party.w,0)]
FRONT = faces(BASE)[ENTRY['edge']]
C = FRONT.w/2
assert dist(FRONT.pt(C,0),(ENTRY['xz'][0]-X,Z-ENTRY['xz'][1])) < 1e-6
assert dist((-FRONT.v,-FRONT.u),ENTRY['inwardXZ']) < 1e-8
L,R = C-ENTRY['widthM']/2,C+ENTRY['widthM']/2
DOOR,RUN,H = ENTRY['doorDepthM'],ENTRY['rampLengthM'],ENTRY['landingM']-GROUND
SOFFIT = 3.63


def base():
    p = Part(1,'Muro ciego y cimentación en pendiente')
    cap(p,'Lava',BASE,0,True)
    # Flush terrace coping and two-tone border keep the deck walkable.
    curb, field = inset(BASE,.32), inset(BASE,1.28)
    lip(p,'Marfil',BASE,curb,DECK)
    lip(p,'Toba',curb,field,DECK)
    cap(p,'Arena',field,DECK)
    for i,f in enumerate(faces(BASE)):
        if i in (4,5):
            f.panel(p,'Toba',0,f.w,0,0,2.89)
            f.panel(p,'Oliva',0,f.w,0,3.54,SOFFIT)
            for j in range(10):
                c = f.w*j/9
                f.panel(p,'Oliva',max(0,c-.3),min(f.w,c+.3),0,2.89,3.54)
        elif i != 6:
            for lo,hi,color in ((0,D['foundationDepthM'],'Toba'),
                                (D['foundationDepthM'],SOFFIT,'Oliva')):
                f.panel(p,color,0,f.w,0,lo,hi)
        for lo,hi,color in ((SOFFIT,3.76,'Teja'),(3.76,4.06,'Marfil'),(4.06,DECK,'Caliza')):
            f.panel(p,color,0,f.w,0,lo,hi)
    f = FRONT
    for a,b in ((0,L),(R,f.w)):
        f.panel(p,'Lava',a,b,0,0,.94)
        l,r = a+.56,b-.56
        f.plane(p,'Caliza',l,r,0,.48,.94)
        f.panel(p,'Estuario',l,r,.48,.94,SOFFIT)
        f.plane(p,'Toba',l,r,0,.48,SOFFIT,True)
        f.panel(p,'Caliza',a,l,0,.94,SOFFIT)
        f.panel(p,'Caliza',r,b,0,.94,SOFFIT)
        wall(p,'Toba',f.pt(l,0),f.pt(l,.48),.94,SOFFIT)
        wall(p,'Toba',f.pt(r,.48),f.pt(r,0),.94,SOFFIT)
    p.finish()


def entrance():
    f = FRONT
    p = Part(2,'Rampa transversal y umbral continuo')
    m = Part(2,'Mid Tapajuntas y puerta doble')
    n = Part(2,'Near Tiradores y listones del cielo raso')
    # The face runs opposite to the way order. Match the crossfall at the toe.
    low,mid,high = [round(y-GROUND+.016,2) for _,_,y in reversed(PLAN['terrain']['apronXZHeightM'])]
    for a,b,h,k in ((L,C,low,mid),(C,R,mid,high)):
        q,r,s,t = f.rect(a,b,0,RUN)
        p.face('Lava',(*q,0),(*r,0),(*r,k),(*q,h))
        p.face('Arena',(*q,h),(*r,k),(*s,H))
        p.face('Arena',(*q,h),(*s,H),(*t,H))
    f.plane(p,'Arena',L,R,RUN,DOOR+.14,H)
    f.plane(p,'Teja',L,R,0,DOOR,SOFFIT,True)
    for a,b in ((L,L+.24),(R,R-.24)):
        s,t = (0,DOOR) if a == L else (DOOR,0)
        wall(p,'Albaricoque',f.pt(a,s),f.pt(a,t),0,SOFFIT)
        f.blade(p,'Marfil',min(a,b)+.018,max(a,b)-.018,.04,DOOR,0,SOFFIT,'Caliza')
    f.panel(p,'Sombra',L,R,DOOR,H,SOFFIT)
    f.panel(p,'Agua',C-1.17,C+1.17,DOOR-.025,H,3.02)
    for s in (C-1.2,C+1.2):
        f.blade(m,'Latón',s-.05,s+.05,DOOR-.12,DOOR,H,SOFFIT)
    f.block(m,'Latón',L+.24,R-.24,DOOR-.14,DOOR,3.02,3.11)
    f.panel(m,'Café',C-.032,C+.032,DOOR-.05,H,3.02)
    for s in (C-.14,C+.14):
        f.block(n,'Hueso',s-.022,s+.022,DOOR-.14,DOOR-.06,1.43,2.05)
    for j in range(16):
        a = .15+.2*j
        f.block(n,'Latón',L+.24,R-.24,a,a+.067,SOFFIT-.065,SOFFIT)
    for part in (p,m,n):
        part.finish()


def screens():
    p = Part(3,'Pórtico y respiraderos altos')
    m = Part(3,'Mid Lamas de sombra')
    n = Part(3,'Near Marcos y perfiles de bronce')
    f = FRONT
    for a,b in ((.56,L-.56),(R+.56,f.w-.56)):
        span = (b-a)/5
        for j in range(5):
            s,t = a+j*span,a+(j+1)*span
            if j:
                f.blade(p,'Marfil',s-.14,s+.14,.045,.48,.94,SOFFIT,'Caliza')
            f.panel(p,'Sombra',s+.15,t-.15,.45,2.84,SOFFIT)
            for k in range(4):
                z = 2.89+.19*k
                f.block(m,'Latón',s+.15,t-.15,.14,.44,z,z+.055)
            for k in (1,2):
                u = s+span*k/3
                f.blade(m,'Café',u-.035,u+.035,.395,.48,.94,2.84)
            f.block(n,'Hueso',s+.15,t-.15,.36,.465,2.74,2.81)
            if j in (0,4):
                for k in range(11):
                    u = s+.3+k*(span-.6)/10
                    f.blade(n,'Salvia',u-.045,u+.045,.15,.43,.94,2.74,'Oliva')
    # High vents only on the two free elevations. The common side stays solid.
    for i in (4,5):
        f = faces(BASE)[i]
        for j in range(9):
            a,b = f.w*j/9+.3,f.w*(j+1)/9-.3
            # Recesses carved into the upper wall, with return jambs.
            f.panel(p,'Sombra',a,b,.22,2.89,3.54)
            f.plane(p,'Caliza',a,b,0,.22,2.89)
            f.plane(p,'Toba',a,b,0,.22,3.54,True)
            for s,d,e in ((a,0,.22),(b,.22,0)):
                wall(p,'Toba',f.pt(s,d),f.pt(s,e),2.89,3.54)
            for k in range(4):
                z = 2.96+.14*k
                f.panel(m,'Hueso',a,b,.06,z,z+.06)
                f.plane(n,'Peltre',a,b,.06,.19,z+.06)
    for part in (p,m,n):
        part.finish()


EDGE = inset(SHAFT,.024)
WALL = inset(SHAFT,.36)
BAYS = (0,6,7,11,12,18,26,27,31,32)
SPINES = (4,14,24,34)
ACCENTS = ('Albaricoque','Salvia','Vainilla','Salvia','Albaricoque')


def slabs():
    p = Part(4,'Nueve cantos continuos sobre cuarenta lados')
    m = Part(4,'Mid Goterones retranqueados')
    for j in range(1,FLOORS+1):
        z = DECK+j*PITCH
        belt(p,'Marfil',EDGE,z-.235,z)
        lip(p,'Caliza',EDGE,WALL,z-.235,True)
        if j < FLOORS:
            lip(p,'Arena',EDGE,WALL,z)
        for i,f in enumerate(faces(EDGE)):
            if i in BAYS or i in SPINES:
                f.panel(m,'Teja' if i in BAYS else 'Oliva',.04,f.w-.04,-.012,z-.206,z-.159)
    p.finish()
    m.finish()


def gallery(i,f,p,m,n,accent):
    # Pocket loggia. The slab wraps the jambs and extends to the back glass.
    a,b = .56,f.w-.56
    depth = 1.36
    f.panel(p,accent,0,a,0,DECK,ROOF)
    f.panel(p,accent,b,f.w,0,DECK,ROOF)
    wall(p,'Teja',f.pt(a,0),f.pt(a,depth),DECK,ROOF)
    wall(p,'Oliva',f.pt(b,depth),f.pt(b,0),DECK,ROOF)
    f.panel(p,'Sombra',a,b,depth,DECK,ROOF)
    for s in (.32,f.w-.32):
        f.blade(p,'Marfil',s-.095,s+.095,-.29,0,DECK,ROOF-.235,accent)
    for j in range(FLOORS):
        z = DECK+j*PITCH
        if j:
            f.plane(p,'Arena',a,b,0,depth,z)
        f.plane(p,'Toba',a,b,0,depth,z+PITCH-.235,True)
        # Solid apron, expressed cap and a slotted railing above.
        f.panel(p,accent,a,b,-.195,z,z+.78)
        f.plane(p,'Marfil',a,b,-.195,-.055,z+.78)
        f.panel(m,'Caliza',b,a,-.055,z,z+.78)
        for u in (a,b):
            d,e = (-.195,0) if u==b else (0,-.195)
            wall(p,accent,f.pt(u,d),f.pt(u,e),z,z+.78)
        f.panel(p,'Café',a,b,-.18,z+1.04,z+1.102)
        for s in (a+.06,b-.06):
            f.panel(p,'Café',s-.035,s+.035,-.16,z+.78,z+1.04)
        f.panel(n,'Peltre',b,a,-.10,z+1.04,z+1.102)
        f.panel(m,'Agua' if (j+i)%3 else 'Estuario',a+.16,b-.16,depth-.04,z+.12,z+2.56)
        for k in range(1,5):
            s = a+(b-a)*k/5
            f.panel(m,'Hueso',s-.042,s+.042,depth-.09,z+.08,z+2.66)
            f.blade(m,'Café',s-.025,s+.025,-.153,-.102,z+.78,z+1.04)
            f.blade(n,'Café',s-.032,s+.032,depth-.14,depth-.09,z+.12,z+2.39,'Hueso')
        f.plane(n,'Latón',a,b,-.18,-.10,z+1.102)
        f.panel(n,'Peltre',a+.12,b-.12,depth-.095,z+2.39,z+2.445)
        # Two slender sun blades cast a stronger shadow on one cheek.
        for k in range(2):
            s = a+.15+.24*k if i%2 else b-.15-.24*k
            f.blade(n,'Vainilla',s-.048,s+.048,-.245,.39,z+.78,z+PITCH-.235,'Teja')


def tower():
    for wing in range(4):
        p = Part(5,f'Ala {wing+1} | paños y retornos')
        m = Part(5,f'Mid Ala {wing+1} | antepechos y ejes')
        n = Part(5,f'Near Ala {wing+1} | carpinterías')
        g = Part(6,f'Galerías {wing+1} | huecos y petos')
        h = Part(6,f'Mid Galerías {wing+1} | barandas')
        k = Part(6,f'Near Galerías {wing+1} | aletas')
        for i,f in enumerate(faces(WALL)):
            if i//10 != wing:
                continue
            accent = ACCENTS[(i+wing)%len(ACCENTS)]
            if i in BAYS:
                gallery(i,f,g,h,k,accent)
                continue
            w = f.w
            if i in SPINES:
                f.panel(p,'Sombra',0,w,0,DECK,ROOF)
                for j in range(7):
                    s = .14+j*(w-.28)/6
                    f.blade(p,'Salvia',s-.065,s+.065,-.285,0,DECK,ROOF-.235,'Oliva')
                for j in range(FLOORS):
                    z = DECK+j*PITCH
                    for t in range(9):
                        y = z+.17+t*.31
                        f.panel(m if t%3==1 else n,'Vainilla',.06,w-.06,-.16,y,y+.09)
                        f.plane(n,'Toba',.06,w-.06,-.16,-.02,y+.09)
                continue
            if w < 2.3:
                f.panel(p,accent,0,w,0,DECK,ROOF)
                f.blade(m,'Marfil',w*.4,w*.4+.13,-.22,0,DECK,ROOF-.235)
                continue
            f.panel(p,'Estuario' if i%2 else 'Agua',0,w,0,DECK,ROOF)
            for a,b in ((0,.37),(w-.37,w)):
                f.blade(p,accent,a,b,-.17,0,DECK,ROOF-.235,'Toba')
            panes = max(2,round((w-.74)/1.24))
            for t in range(1,panes):
                s = .37+(w-.74)*t/panes
                if t%3==0:
                    f.blade(p,'Marfil',s-.075,s+.075,-.295,0,DECK,ROOF-.235,'Caliza')
                else:
                    f.blade(m,'Café',s-.034,s+.034,-.103,0,DECK,ROOF-.235,'Hueso')
            for j in range(FLOORS):
                z = DECK+j*PITCH
                f.panel(p,accent,.37,w-.37,-.068,z,z+.84)
                f.plane(m,'Caliza',.37,w-.37,-.068,0,z+.84)
                f.panel(m,'Sombra',.37,w-.37,-.03,z+2.48,z+2.965)
                f.panel(n,'Hueso',.37,w-.37,-.073,z+2.42,z+2.48)
                f.block(n,'Marfil',.35,w-.35,-.24,-.07,z+.84,z+.914)
                # Narrow awning lights and recessed, alternate opening leaves.
                span = (w-.74)/panes
                for t in range(panes):
                    a = .37+t*span+.085
                    b = a+span-.17
                    f.panel(n,'Cielo' if (i+t+j)%3 else 'Estuario',a,b,-.042,z+2.51,z+2.87)
                    if (i+t)%2:
                        f.panel(n,'Estuario' if (t+j)%2 else 'Agua',a,b,-.024,z+1.01,z+2.35)
                        f.panel(n,'Latón',a,a+.047,-.06,z+1.01,z+2.35)
        for part in (p,m,n,g,h,k):
            part.finish()


def roof():
    p = Part(7,'Pretil continuo y núcleos de servicio')
    m = Part(7,'Mid Rejillas y bancadas')
    n = Part(7,'Near Ventiladores y costillas')
    inner = inset(SHAFT,.21)
    belt(p,'Marfil',EDGE,ROOF,ROOF+.68)
    lip(p,'Hueso',EDGE,inner,ROOF+.68)
    belt(p,'Toba',inner[::-1],ROOF,ROOF+.68)
    cap(p,'Nube',inner,ROOF)
    f = Face((1,.79),(0,0))
    for a,b,d,e,h in ((-4,3,-2,2,TOP),(-3,.5,2.5,4.4,ROOF+1.18),
                      (3.6,5.8,-2,1.6,ROOF+1.36)):
        f.block(p,'Salvia',a,b,d,e,ROOF,h-.14)
        f.block(p,'Hueso',a-.09,b+.09,d-.09,e+.09,h-.14,h,'Marfil')
        f.panel(m,'Sombra',a+.23,b-.23,d-.035,ROOF+.18,h-.29)
        for j in range(6):
            z = ROOF+.22+(h-ROOF-.59)*j/5
            f.panel(n,'Peltre',a+.23,b-.23,d-.08,z,z+.058)
    for s in (-2.2,-.1,2):
        f.block(m,'Peltre',s-.82,s+.82,-4.5,-2.8,ROOF,ROOF+.81)
        f.plane(n,'Café',s-.68,s+.68,-4.34,-2.96,ROOF+.84)
        for j in range(9):
            t = s-.62+.15*j
            f.plane(n,'Hueso',t,t+.062,-4.34,-2.96,ROOF+.88)
    for part in (p,m,n):
        part.finish()


def audit(tris):
    counts, boxes = [], []
    for tier in range(3):
        rows = [t for t in tris if t[3]<=tier]
        counts.append(len(rows))
        assert {t[1] for t in rows} == set(kit.GROUPS)
        coords = {pt for pts,*_ in rows for pt in pts}
        boxes.append([(min(axis),max(axis)) for axis in zip(*coords)])
        assert all(len({tuple(round(c*100) for c in pt) for pt in pts})==3 for pts,*_ in rows)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and boxes[0]==boxes[1]==boxes[2]
    assert boxes[0][2][0]==0 and abs(boxes[0][2][1]-TOP)<.00001
    for loop,lower,tol in ((LOT,-1,.000005),(SHAFT,DECK+.001,-.008)):
        domain = sh.Polygon(loop).buffer(tol)
        sh.prepare(domain)
        xy = [[pt[:2] for pt in pts] for pts,*_ in tris if max(pt[2] for pt in pts)>lower]
        shapes = sh.convex_hull(sh.multipoints(xy))
        bad = shapes[~sh.covers(domain,shapes)]
        assert not len(bad),(len(bad),bad[0])
    assert all(n<=budget for n,budget in zip(counts,(5500,11000,23000))),counts
    a,b,c,d = sh.Polygon(LOT).bounds
    return dict(id=ID,x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=D['foundationDepthM'],
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT / (ID+'.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See carmana.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1568985181 v1, w1568985182 v1, w382572624 v2 | 10 levels including terrace | facade and height estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Avenida Central threshold XZ ' + str(ENTRY['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),86
                view.view_rotation = Vector((-.82,.56,-.14)).to_track_quat('-Z','Y')
    for assemble in (base,entrance,screens,slabs,tower,roof):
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
