"""Edificio Central · C1. Offline build with .venv-blender/bin/python -B.
© OpenStreetMap contributors ODbL-1.0. See central34.plan.json for the
terrain notices and estimates. Original architectural details CC0 1.0.
"""
import json
from math import cos, dist, pi, sin
from os import getenv
from pathlib import Path

HERE = Path(__file__).resolve()


def active():
    local = HERE.parents[2] / '.cache/PAUSE'
    for marker in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from point import Part, edges, wall
from shapely import Polygon, constrained_delaunay_triangles

PLAN = json.loads(HERE.with_suffix('.plan.json').read_text())
D = PLAN['design']
X, Z = PLAN['base']
G, B = D['groundM'], D['foundationDepthM']
FIRST, STEP, ROOF, TOP = (D[k] for k in ('podiumHeightM', 'pitchM', 'roofCapM', 'heightM'))
ENTRY = D['entrance']
RUN, DOOR = ENTRY['rampLengthM'], ENTRY['doorDepthM']
assert abs(FIRST + (D['levels'] - 1)*STEP - ROOF) < 1e-6
assert abs(TOP - ROOF - D['roofScreenM']) < 1e-6 and TOP - ROOF <= 2.8
assert abs(G + B - ENTRY['landingM']) < 1e-6
NAMES = ('Basamento y descanso', 'Portal de Calle Basilica', 'Soportales y vitrinas',
         'Losas y aleros', 'Miradores y parasoles', 'Patios y servicios', 'Azotea')
COLORS = {
    'Pizarra': ('Concrete', '474950'), 'Terrazo': ('Concrete', 'c3b49c'),
    'Lino': ('Concrete', 'e3d6bc'), 'Tiza': ('Paint', 'fff2d6'),
    'Trigo': ('Paint', 'd1b993'), 'Índigo': ('Paint', '343869'),
    'Noche': ('Paint', '222747'), 'Ámbar': ('Paint', 'e29932'),
    'Azafrán': ('Paint', 'ffc263'), 'Carbón': ('Paint', '3b3d38'),
    'Aluminio': ('Metal', 'a1a6a7'), 'Grafito': ('Metal', '32353c'),
    'Latón': ('Metal', 'be8039'), 'Marino': ('Metal', '444981'),
    'Humo': ('Glass', '273444'), 'Cielo': ('Glass', '627d91'),
    'Sombra': ('Glass', '35465c'), 'Lluvia': ('Glass', '455e75'),
}


class Axis:
    """Stations along a CCW edge, positive depth into the building."""
    def __init__(self, a, b):
        self.x, self.y = a
        self.length = dist(a, b)
        self.u, self.v = (c/self.length for c in (b[0]-self.x, b[1]-self.y))

    def pt(self, s, d):
        return self.x + s*self.u - d*self.v, self.y + s*self.v + d*self.u

    def station(self, pt):
        return (pt[0]-self.x)*self.u + (pt[1]-self.y)*self.v

    def panel(self, part, color, a, b, d, z, h):
        assert b > a and h > z
        wall(part, color, self.pt(a,d), self.pt(b,d), z, h)

    def bar(self, part, color, a, b, d, e, z, h, omit=''):
        # Omit contact faces at the backing wall or adjoining slab.
        assert a < b and d < e and z < h
        ring = [self.pt(a,d), self.pt(b,d), self.pt(b,e), self.pt(a,e)]
        for i,(p,q) in edges(ring):
            if 'frbl'[i] not in omit:
                wall(part, color, p, q, z, h)
        if '-' not in omit:
            part.face(color, *((*v,z) for v in reversed(ring)))
        if '+' not in omit:
            part.face(color, *((*v,h) for v in ring))


outline = PLAN['features'][PLAN['baseFeature']]['p']
LOT = [(round(x-X,4), round(Z-z,4)) for x,z in reversed(outline[:-1])]
assert Polygon(LOT).exterior.is_ccw
E = [Axis(a,b) for _,(a,b) in edges(LOT)]
F = E[0]
C = F.station((ENTRY['xz'][0]-X, Z-ENTRY['xz'][1]))
assert dist(ENTRY['inwardXZ'], (-F.v,-F.u)) < 1e-8
L, R = C-ENTRY['widthM']/2, C+ENTRY['widthM']/2
MARGIN = .018
SHOP = [1.46, .46, .54, 3.65]
BAYS = [1.22, .54, .76, 1.58]


def offsets(depths):
    result = []
    for i,e in enumerate(E):
        prev = E[i-1]
        s = (depths[i-1] - depths[i]*(e.u*prev.u + e.v*prev.v))/(prev.u*e.v - prev.v*e.u)
        result.append(e.pt(s,depths[i]))
    assert Polygon(LOT).contains(Polygon(result))
    return result


OUT, POD, UPPER = [offsets(ds) for ds in ([MARGIN]*4, SHOP, BAYS)]


def fan(part, color, ring, z, down=False):
    for tri in constrained_delaunay_triangles(Polygon(ring)).geoms:
        q = list(tri.exterior.coords)[:-1]
        if tri.exterior.is_ccw == down:
            q.reverse()
        part.face(color, *((*v,z) for v in q))


def tiers(group, label):
    return [Part(group, prefix+label) for prefix in ('','Mid ','Near ')]


def finish(*parts):
    for part in parts:
        part.finish()


def foundation():
    part = Part(1, 'Plinto · terrazo y pendiente continua')
    a,b,c,d = [F.pt(s,v) for s,v in ((L,MARGIN),(R,MARGIN),(R,RUN),(L,RUN))]
    toe = round(PLAN['terrain']['apronXZHeightM'][1][2] - G + .02, 2)
    assert 0 < toe < B and (B-toe)*DOOR/20/(RUN-MARGIN) < .016
    fan(part,'Pizarra',OUT,0,True)
    for j,(p,q) in edges(OUT):
        if j:
            wall(part,'Pizarra',p,q,0,B)
    wall(part,'Pizarra',OUT[0],a,0,B)
    wall(part,'Pizarra',b,OUT[1],0,B)
    wall(part,'Pizarra',a,b,0,toe)
    part.face('Lino',(*a,toe),(*b,toe),(*c,B),(*d,B))
    part.face('Pizarra',(*a,toe),(*d,B),(*a,B))
    part.face('Pizarra',(*b,toe),(*b,B),(*c,B))
    fan(part,'Terrazo',[OUT[0],a,d,c,b,*OUT[1:]],B)
    part.finish()


def portal():
    p,m,n = tiers(2,'Vestíbulo · jambas, puertas y plafón')
    ceil = FIRST-.38
    for a,b,side in ((L-.32,L,'l'),(R,R+.32,'r')):
        F.bar(p,'Índigo',a,b,.12,SHOP[0],B,ceil,'b+-')
        F.bar(m,'Ámbar',a+.04,b-.04,.06,.12,B,ceil,'b+-')
        edge = b if side=='l' else a
        v,w = F.pt(edge,SHOP[0]),F.pt(edge,DOOR)
        wall(p,'Trigo',*( (v,w) if side=='l' else (w,v) ),B,ceil)
        for i in range(8):
            s = SHOP[0]+.18+.59*i
            l,r = (edge,edge+.06) if side=='l' else (edge-.06,edge)
            F.bar(n,'Latón',l,r,s,s+.04,B,3.31,side+'-')
    F.panel(p,'Humo',L,R,DOOR,B,3.31)
    F.panel(p,'Cielo',L,R,DOOR,3.31,ceil)
    F.bar(p,'Grafito',L,R,DOOR-.13,DOOR,3.2,3.31,'blr')
    for s in (L+.16,C-.79,C+.79,R-.16):
        F.bar(m,'Aluminio',s-.035,s+.035,DOOR-.08,DOOR,B,3.2,'b+-')
    for s in (C-.32,C+.32):
        F.bar(n,'Latón',s-.025,s+.025,DOOR-.19,DOOR-.13,1.28,2.23)
        for z in (1.37,2.1):
            F.bar(n,'Latón',s-.02,s+.02,DOOR-.13,DOOR,z,z+.045,'fb')
    F.bar(p,'Noche',L,R,.12,DOOR,3.63,ceil,'+lrb')
    F.bar(m,'Azafrán',L+.09,R-.09,.069,.12,3.69,3.8,'b')
    for i in range(19):
        s = .19+i*.33
        F.bar(n,'Azafrán' if i%5==2 else 'Latón',L+.04,R-.04,s,s+.084,3.54,3.63,'+')
    finish(p,m,n)


def colonnade():
    e = E[3]
    p,m,n = tiers(3,'Pilares octogonales y capiteles abiertos')
    ceil = FIRST-.38
    for i in range(7):
        s = .96+i*4.30
        def loop(r,z):
            return [(*e.pt(s+r*sin(a),.79-r*cos(a)),z)
                    for a in ((j+.5)*pi/4 for j in range(8))]
        for r,t,z,h,color in ((.40,.40,B,.87,'Pizarra'),(.40,.31,.87,1.03,'Terrazo'),
                              (.31,.31,1.03,3.46,'Tiza'),(.31,.72,3.46,ceil,'Lino')):
            lo,hi = loop(r,z),loop(t,h)
            for j in range(8):
                p.face(color,lo[j-1],lo[j],hi[j],hi[j-1])
        e.bar(m,'Índigo',s-.09,s+.09,.443,.5035,1.08,3.39,'b')
        for z in (1.18,1.30,3.22):
            e.bar(n,'Ámbar',s-.09,s+.09,.417,.443,z,z+.052,'b')
        if i<6:
            e.bar(m,'Trigo',s+1.95,s+2.35,.13,3.65,3.86,ceil,'+b')
            for d in (.54,1.92):
                e.bar(n,'Tiza',s+2.03,s+2.27,d,d+.95,3.81,3.86,'+')
    finish(p,m,n)


def storefront(i,a,b,count,label):
    p,m,n = tiers(3,label)
    e,d = E[i],SHOP[i]
    w = (b-a)/count
    for j in range(count):
        l,r = a+j*w,a+(j+1)*w
        e.panel(p,'Pizarra',l,r,d,B,.76)
        e.panel(p,['Humo','Lluvia','Sombra'][j%3],l,r,d,.76,3.17)
        e.panel(p,'Cielo',l,r,d,3.17,3.83)
        e.panel(p,'Índigo',l,r,d,3.83,FIRST-.38)
        e.bar(p,'Lino',l+.04,l+.31,d-.33,d,B,FIRST-.38,'+-b')
        e.bar(m,'Grafito',l+.31,r-.035,d-.13,d,3.12,3.21,'bl')
        e.bar(m,'Latón',l+.31,r-.035,d-.18,d,.72,.79,'bl')
        for f in (.36,.71):
            s = l+w*f
            e.bar(m,'Grafito',s,s+.065,d-.085,d,.79,3.12,'b+-')
        for k in range(5):
            s = l+.37+(w-.42)*k/5
            e.bar(n,'Aluminio',s,s+.035,d-.046,d,3.21,3.83,'b-')
        for k in range(3):
            z = 3.88+k*.085
            e.bar(n,'Ámbar' if k==0 else 'Marino',l+.32,r-.035,d-.15,d,z,z+.043,'b')
    finish(p,m,n)


def podium():
    portal()
    colonnade()
    storefront(0,F.station(POD[0]),L-.32,1,'Vitrina de esquina')
    storefront(0,R+.32,F.station(POD[1]),4,'Vitrinas de Calle Basilica')
    e = E[3]
    storefront(3,e.station(POD[3]),e.station(POD[0]),6,'Galería comercial de Avenida Central')
    p,m,n = tiers(6,'Zócalo de servicio y persianas')
    for i in (1,2):
        e,d = E[i],SHOP[i]
        wall(p,'Pizarra',POD[i],POD[i+1],B,FIRST-.38)
        for j in range(4 if i==1 else 3):
            s = 2.4+j*6
            e.bar(p,'Índigo',s,s+3.74,d-.14,d,.48,3.72,'b')
            e.panel(m,'Grafito',s+.17,s+3.57,d-.16,.55,3.55)
            for k in range(14):
                z = .66+k*.203
                e.bar(n,'Aluminio' if k==13 else 'Pizarra',s+.2,s+3.54,d-.22,d-.16,z,z+.062,'b')
    finish(p,m,n)


def slabs():
    p,m,n = tiers(4,'Cintas horizontales y goterones')
    for k in range(D['levels']):
        h = FIRST+k*STEP
        z = h-(.27 if k else .38)
        fan(p,'Lino',OUT,z,True)
        fan(p,'Carbón' if k==4 else 'Terrazo',OUT,h)
        for i,(a,b) in edges(OUT):
            wall(p,'Índigo' if not k else 'Tiza',a,b,z,h)
            if i in (0,3):
                e = E[i]
                e.bar(m,'Grafito',.24,e.length-.24,.061,.129,z-.055,z,'+')
                e.panel(n,'Ámbar' if not k else 'Trigo',.22,e.length-.22,.011,z+.052,z+.099)
    finish(p,m,n)


def street(i,k,z,h):
    avenue = i==3
    e,d = E[i],BAYS[i]
    p,m,n = tiers(5,('Avenida · parteluces oblicuos ' if avenue else 'Basilica · bahías profundas ')+str(k+2))
    count = 8 if avenue else 7
    start = e.station(UPPER[i])
    end = e.station(UPPER[(i+1)%4])
    width = (end-start)/count
    for j in range(count):
        l,r = start+j*width,start+(j+1)*width
        apron = z+(.79 if avenue else .94)
        tint = ('Lluvia','Sombra','Cielo','Sombra')[(j+2*k+i)%4]
        accent = j in ((1,5) if avenue else (2,3))
        e.panel(p,'Índigo' if accent else 'Lino',l,r,d,z,apron)
        e.panel(p,tint,l,r,d,apron,h-.21)
        e.panel(p,'Noche',l,r,d,h-.21,h)
        # Splayed full-storey blades, paired along the corner avenue.
        a = l+.15
        tip = .19 if avenue else .29
        shift = .43 if avenue else (.29 if j<3 else -.33)
        s = a+max(0,-shift)
        b = s+shift
        q = [e.pt(b,tip),e.pt(b+.19,tip),e.pt(s+.19,d),e.pt(s,d)]
        for u,v,c in ((0,1,'Ámbar' if accent else 'Tiza'),(1,2,'Trigo'),(3,0,'Tiza')):
            wall(p,c,q[u],q[v],z,h)
        e.bar(m,'Latón' if accent else 'Lino',b+.04,b+.15,tip-.042,tip,z,h,'b+-')
        # Cantilevered sill and split transom. Clear the entire swept fin.
        left = max(s,b)+.28
        right = r-.11
        e.bar(p,'Tiza',left,right,.48 if avenue else .39,d,apron-.13,apron,'b')
        e.bar(m,'Grafito',left,right,d-.10,d,h-.79,h-.71,'b')
        for frac in (.31,.68):
            x = left+(right-left)*frac
            e.bar(m,'Grafito',x,x+.068,d-.088,d,apron+.05,h-.79,'b+-')
            e.bar(n,'Aluminio',x,x+.045,d-.063,d,h-.71,h-.21,'b-')
        e.bar(m,'Grafito',left,right,d-.07,d,apron,apron+.05,'b-')
        if avenue:
            # Inclined blades with an amber leading edge above the clerestory.
            for t in range(3):
                v = .41+t*.32
                y = h-.63+t*.11
                corners = [(v,y),(v+.26,y+.09),(v+.26,y+.145),(v,y+.055)]
                for u,((a1,y1),(a2,y2)) in edges(corners):
                    n.face('Ámbar' if u==3 and accent else 'Marino',
                           (*e.pt(left,a1),y1),(*e.pt(left,a2),y2),
                           (*e.pt(right,a2),y2),(*e.pt(right,a1),y1))
            for x in (left-.055,right):
                e.bar(m,'Grafito',x,x+.055,.34,1.39,h-.69,h,'+')
        else:
            # Projecting perforated guard across the lower portion of each bay.
            e.bar(m,'Marino',left+.06,right-.06,.49,.58,apron+.38,apron+.46,'lr')
            for x in (left,right-.06):
                e.bar(m,'Marino',x,x+.06,.48,.59,apron,apron+.46,'-')
            for t in range(9):
                x = left+.09+t*(right-left-.23)/8
                e.bar(n,'Latón' if accent else 'Grafito',x,x+.043,.51,.56,apron,apron+.38,'+-')
    finish(p,m,n)


def service(i,k,z,h):
    e,d = E[i],BAYS[i]
    p,m,n = tiers(6,('Este · ventanas altas ' if i==1 else 'Norte · huecos pareados ')+str(k+2))
    start,end = e.station(UPPER[i]),e.station(UPPER[i+1])
    count = 5 if i==1 else 6
    w = (end-start)/count
    for j in range(count):
        a,b = start+j*w,start+(j+1)*w
        l = a+(.68 if i==1 else 1.2)
        r = l+(2.93 if i==1 else 1.84)
        y = z+(1.43 if i==1 else .93)
        e.panel(p,'Lino',a,l,d,z,h)
        e.panel(p,'Trigo' if j==2 else 'Tiza',r,b,d,z,h)
        e.panel(p,'Lino',l,r,d,z,y)
        e.panel(p,'Humo' if (j+k)%2 else 'Lluvia',l,r,d,y,h-.45)
        e.panel(p,'Lino',l,r,d,h-.45,h)
        e.bar(p,'Índigo',l-.11,r+.11,.18,d,h-.45,h-.32,'b')
        e.bar(m,'Grafito',l-.06,r+.06,d-.16,d,y-.075,y,'b')
        x = (l+r)/2
        e.bar(m,'Aluminio',x-.04,x+.04,d-.08,d,y,h-.45,'b+-')
        for a1 in (l,r-.057):
            e.bar(n,'Grafito',a1,a1+.057,d-.09,d,y,h-.45,'b+-')
        if i==1:
            for t in range(3):
                v = y+.18+.29*t
                e.bar(n,'Aluminio',l+.06,x-.04,d-.14,d,v,v+.058,'br')
        else:
            e.bar(n,'Ámbar' if j==2 else 'Terrazo',l+.06,x-.04,d-.15,d,y+.16,y+.47,'br')
    finish(p,m,n)


def corner(k,z,h):
    p,m,n = tiers(5,'Esquina · abanico de sombra '+str(k+2))
    # Radial vertical baffles at the open corner, inset from both street lines.
    for j in range(6):
        angle = (j+.5)*pi/12
        a,b = cos(angle),sin(angle)
        def pt(r,t):
            return F.pt(1.59-r*a+t*b,1.22-r*b-t*a)
        ring = [pt(1.09,-.047),pt(1.09,.047),pt(.53,.047),pt(.53,-.047)]
        for i,(u,v) in edges(ring):
            wall(p,'Ámbar' if i==0 else 'Índigo',u,v,z,h)
        wall(m,'Azafrán',pt(1.11,-.02),pt(1.11,.02),z,h)
        for y in (z+.49,h-.52):
            wall(n,'Latón',pt(1.12,-.042),pt(1.12,.042),y,y+.08)
    finish(p,m,n)


def roof():
    p,m,n = tiers(7,'Pretiles, escalera y celosía')
    inner = offsets([.24]*4)
    for i,(a,b) in edges(OUT):
        j = (i+1)%4
        wall(p,'Tiza',a,b,ROOF,ROOF+.63)
        wall(p,'Terrazo',inner[j],inner[i],ROOF,ROOF+.63)
        p.face('Lino',*(( *v,ROOF+.63) for v in (a,b,inner[j],inner[i])))
    F.bar(p,'Índigo',8.55,12.81,15.4,21.02,ROOF,TOP-.21,'+-')
    F.bar(p,'Tiza',8.3,13.06,15.14,21.28,TOP-.21,TOP)
    F.panel(m,'Grafito',9,10.14,15.36,ROOF,TOP-.48)
    F.panel(m,'Humo',10.48,12.44,15.36,ROOF+.56,TOP-.52)
    for j in range(9):
        y = ROOF+.61+j*.164
        F.bar(n,'Aluminio',10.5,12.42,15.21,15.36,y,y+.063,'b')
    finish(p,m,n)
    p,m,n = tiers(7,'Condensadores · bancadas, ventiladores y rejillas')
    for i in range(5):
        s = 14.36+i*1.94
        F.bar(p,'Pizarra',s-.8,s+.8,18.7,21.1,ROOF,ROOF+.25,'-+')
        F.bar(p,'Aluminio',s-.8,s+.8,18.7,21.1,ROOF+.25,ROOF+1.42,'-')
        F.panel(m,'Grafito',s-.72,s+.72,18.67,ROOF+.36,ROOF+1.32)
        for j in range(8):
            y = ROOF+.41+.108*j
            F.bar(n,'Aluminio',s-.68,s+.68,18.61,18.67,y,y+.036,'b')
        for d in (19.34,20.46):
            def circle(r):
                return [F.pt(s+r*cos(j*pi/8),d+r*sin(j*pi/8)) for j in range(16)]
            m.prism('Grafito',circle(.49),ROOF+1.44,ROOF+1.53,'Humo')
            n.prism('Aluminio',circle(.11)[::2],ROOF+1.55,ROOF+1.61)
            for j in range(6):
                a = j*pi/3
                q = [F.pt(s+r*cos(a+t),d+r*sin(a+t)) for r,t in
                     ((.13,0),(.43,.28),(.4,.74),(.13,.46))]
                n.face('Pizarra',*((*v,ROOF+1.56) for v in q))
    finish(p,m,n)


def audit(tris):
    from mathutils import Vector
    limit = (5400,10800,22700)
    counts, bounds, seen = [], [], set()
    for face,group,color,lod in tris:
        rounded = [tuple(round(v,2) for v in p) for p in face]
        def normal(q):
            a,b,c = map(Vector,q)
            return (b-a).cross(c-a)
        assert normal(face).dot(normal(rounded)) > 0, face
        key = tuple(sorted(rounded))
        assert key not in seen, key
        seen.add(key)
    for lod in range(3):
        rows = [row for row in tris if row[3]<=lod]
        assert {row[1] for row in rows} == {'Concrete','Glass','Metal','Paint'}
        counts.append(len(rows))
        pts = {v for face,*_ in rows for v in face}
        bounds.append([(min(q),max(q)) for q in zip(*pts)])
        for x,y,z in pts:
            for e in E:
                assert (y-e.y)*e.u-(x-e.x)*e.v > .008, (x,y,z)
    print('Cumulative triangles',counts)
    assert counts[0]<counts[1]<counts[2] and all(a<b for a,b in zip(counts,limit))
    assert bounds[0]==bounds[1]==bounds[2]
    (a,c),(b,d),(lo,hi) = bounds[0]
    assert lo==0 and abs(hi-TOP)<1e-5
    return dict(id=PLAN['id'], x=X, z=Z, groundM=G, heightM=TOP,
                foundationDepthM=B, triangles=counts,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)])


def build():
    active()
    kit.active = active
    kit.BLEND, kit.GLB = HERE.with_suffix('.blend'), HERE.with_suffix('.glb')
    kit.TITLE,kit.PALETTE,kit.ANGLE = PLAN['title'],COLORS,0
    kit.LAT,kit.LON = 8.97-Z/110601, -79.52+X/109967
    kit.CREDIT = ' '.join([PLAN['credit'], PLAN['terrain']['credit'], PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'], 'See central34.plan.json.'])
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w255532410 v4 | 5 levels, flat roof | height and design estimated'
    scene['BaseMetres'] = G
    scene['Origin'] = f'{X}, {Z} | {G} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle Basilica threshold XZ ' + str(ENTRY['xz'])
    for i,name in enumerate(NAMES,1):
        kit.COLS[i].name = f'{i:02} {name}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,9),47
                view.view_rotation = Vector((.91,.32,-.20)).to_track_quat('-Z','Y')
    foundation()
    podium()
    slabs()
    for k in range(D['levels']-1):
        active()
        z = FIRST + k*STEP
        h = z+STEP-.27
        corner(k,z,h)
        for i in (0,3):
            street(i,k,z,h)
        for i in (1,2):
            service(i,k,z,h)
    roof()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris)==placement
    kit.export(tris)
    print('PLACEMENT',json.dumps(placement))


if __name__=='__main__':
    build()
