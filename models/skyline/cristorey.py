"""Iglesia Cristo Rey · C1. Exterior estimado desde Avenida Justo Arosemena."""
import json
from math import cos, sin, pi, dist, sqrt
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
from shapely import Polygon, MultiPoint, constrained_delaunay_triangles

P = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
D = P['design']
E = D['entrance']
X, Z = P['base']
OX, OZ = E['xz']
V, U = E['inwardXZ']
BASE = D['groundM']
TOP = D['heightM']
BAYS = ('Zócalos y acceso', 'Nave y crucero', 'Portada de la avenida',
        'Remate de la portada', 'Campanario', 'Ala y torre derecha', 'Cubiertas de teja')
COLORS = {
    'Cal': ('Paint','F8F3E6'), 'Marfil': ('Paint','EEE6D4'),
    'Crema': ('Paint','E2D6C2'), 'Luz': ('Paint','FFFBF2'),
    'Sillar': ('Concrete','C5B8A6'), 'Piedra': ('Concrete','AB9F92'),
    'Zócalo': ('Concrete','918679'), 'Sombra': ('Concrete','71665C'),
    'Fondo': ('Paint','443936'), 'Cedro': ('Paint','593D32'),
    'Caoba': ('Paint','382621'), 'Humo': ('Glass','253038'),
    'Azul': ('Glass','3D4C53'), 'Reja': ('Metal','28252A'),
    'Bronce': ('Metal','946A43'), 'Pátina': ('Metal','615749'),
    'Barro': ('Concrete','A74F39'), 'Teja': ('Concrete','B76448'),
    'Canal': ('Concrete','813E32'), 'Caballete': ('Concrete','E9CEAF'),
}


# Local stations run left to right, then inland. The frame is right-handed.
def local(q):
    x,z = q[0]-OX,q[1]-OZ
    return -U*x+V*z,V*x+U*z


def world(x,y,h):
    return OX-X-U*x+V*y,Z-OZ-V*x-U*y,h


def way(key):
    return [local(q) for q in P['features'][key]['p'][:-1]]


p = way(P['baseFeature'])
t = way('w1572458634')
r = way('w1572458635')
w = way('w1572458636')
LOT = Polygon(p)
CX,CY = local(D['bellCenterXZ'])
assert t[0:2] == p[20:22] and w[0] == r[4] and w[7] == r[0]


class Part(kit.Part):
    def face(self, mat, *pts):
        super().face(mat, *(world(*q) for q in pts))


def pairs(seq):
    return zip(seq,seq[1:])


def loop(seq):
    return pairs(seq+seq[:1])


def panel(o,m,l,h,y,b,a):
    o.face(m,(l,y,b),(h,y,b),(h,y,a),(l,y,a))


def lid(o,m,l,h,y,k,z):
    o.face(m,(l,y,z),(h,y,z),(h,k,z),(l,k,z))


def strip(o,m,path,y,k):
    # Soffit along a path from the left jamb, over the spring, to the right.
    for (x,a),(u,b) in pairs(path):
        o.face(m,(x,y,a),(x,k,a),(u,k,b),(u,y,b))


def arc(x,z,radius,n=16):
    return [(x-radius*cos(pi*i/n),z+radius*sin(pi*i/n)) for i in range(n+1)]


def arch(o,x,y,k,b,z,radius,top,n=16,wall='Marfil',reveal='Sombra',back='Humo'):
    path = arc(x,z,radius,n)
    for (s,a),(u,c) in pairs(path):
        o.face(wall,(s,y,a),(u,y,c),(u,y,top),(s,y,top))
    if back:
        o.face(back,(x-radius,k,b),(x+radius,k,b),*[(s,k,h) for s,h in reversed(path)])
    strip(o,reveal,[(x-radius,b)]+path+[(x+radius,b)],y,k)
    if b>0:
        lid(o,'Sillar',x-radius,x+radius,y,k,b)


def frame(o,x,y,k,b,z,ri,ro,n=16,m='Cal',blocks=False):
    inner,outer = arc(x,z,ri,n),arc(x,z,ro,n)
    for j,((l,a),(u,c)) in enumerate(pairs(inner)):
        s,d = outer[j]
        q,f = outer[j+1]
        mat = 'Sillar' if blocks and j%2 else m
        o.face(mat,(l,y,a),(u,y,c),(q,y,f),(s,y,d))
    strip(o,m,inner,y,k)
    strip(o,m,outer,k,y)
    for l,h in ((x-ro,x-ri),(x+ri,x+ro)):
        o.box(m,l,h,y,k,b,z)


def column(o,m,x,y,profile,n=8):
    rings = [[(x+rad*cos(i*2*pi/n),y+rad*sin(i*2*pi/n),z) for i in range(n)]
             for z,rad in profile]
    for a,b in pairs(rings):
        for j in range(n):
            o.face(m,a[j-1],a[j],b[j],b[j-1])
    o.face(m,*rings[-1])


def along(a,b,y):
    return kit.mix(a,b,(y-a[1])/(b[1]-a[1]))


# Split the residual church into roofs meeting along common edges. The three
# mapped parts are partial and never get stacked on a second full-footprint mass.
A = along(p[0],p[8],r[0][1])
L,R = along(p[21],t[2],1.6),along(p[0],p[8],1.6)
B = (-6.31,p[9][1])
CELLS = []


def cell(name,ring,axis,peak,pitch=0,center=0,front=None):
    assert Polygon(ring).exterior.is_ccw
    CELLS.append((name,ring,axis,peak,pitch,center,front))


cell('Portada',[p[21],p[0],R,L],0,D['parapetM'],front=(12.40,1.16))
cell('Nave',[L,R,A,p[8],p[9],B,t[2]],0,12.54,.31)
cell('Lateral',[p[19],t[2],B,p[18]],0,10.28,.40,-6.0)
cell('Crucero',[p[18],B]+p[9:13]+p[15:18],1,11.36,.38,27.25)
cell('Cabecera',p[12:16],0,10.92,.34,-1.7)
cell('Campana',[t[0],t[1],L,t[2],t[3]],0,14.12,front=(13.62,.32))
cell('Ala',[p[0],p[1],r[0],A,R],1,D['wingTopM'],.38,3.55,front=(8.60,.98))
cell('Retorno',[A,r[0],p[4],p[5],p[6],p[7],p[8]],1,9.94,.26,14.74)
cell('Torre',[p[1],p[2],p[3],p[4],r[0]],0,11.89,front=(11.58,.48))


def roof_height(c,q):
    _,_,axis,peak,pitch,center,_ = c
    return peak-pitch*max(0,abs(q[axis]-center)-.105)


def roofs():
    links = {(a,b):c for c in CELLS for a,b in loop(c[1])}
    assert abs(sum(Polygon(c[1]).area for c in CELLS)-LOT.area)<1e-6
    for c in CELLS:
        name,ring,axis,peak,pitch,center,front = c
        shell = Part(2,'Muros · '+name)
        plinth = Part(1,'Basamento · '+name)
        roof = Part(7,'Faldones · '+name)
        def h(q):
            return roof_height(c,q)
        # Carry the opposite ridge endpoints across each join. Both roof
        # edges must round to the same polyline in the centimetre meshes.
        perimeter = []
        for a,b in loop(ring):
            perimeter.append(a)
            other = links.get((b,a))
            if not other and dist(a,b)>12 and not (front and a==ring[0]):
                # Short end segments limit drift at the corners of long eaves.
                perimeter.extend(kit.mix(a,b,f) for f in (.2/dist(a,b),1-.2/dist(a,b)))
            if other and other[4]:
                k = other[2]
                if a[k]!=b[k]:
                    for offset in sorted((-.105,.105),reverse=a[k]>b[k]):
                        frac = (other[5]+offset-a[k])/(b[k]-a[k])
                        if 0<frac<1:
                            perimeter.append(kit.mix(a,b,frac))
        # Each slope is planar, including the narrow pale ridge.
        cuts = [center-.105,center+.105] if pitch else []
        for i,(low,high) in enumerate(pairs([-100]+cuts+[100])):
            mask = [(low,-100),(high,-100),(high,100),(low,100)]
            if axis:
                mask = [(y,x) for x,y in mask]
            region = Polygon(perimeter).intersection(Polygon(mask))
            if region.is_empty:
                continue
            for tri in constrained_delaunay_triangles(region).geoms:
                pts = list(tri.exterior.coords)[:-1]
                if not tri.exterior.is_ccw:
                    pts.reverse()
                mat = ['Barro','Caballete','Teja'][i] if pitch else 'Sillar'
                if name != 'Torre':
                    roof.face(mat,*[(*q,h(q)) for q in pts])
        for j,(a,b) in enumerate(loop(ring)):
            if front and not j:
                low,d = front
                l,u = along(a,ring[-1],d),along(b,ring[2],d)
                roof.face('Cal',(*a,low),(*b,low),(*b,h(b)),(*a,h(a)))
                roof.face('Sillar',(*a,low),(*l,low),(*u,low),(*b,low))
                for q,s,other in ((l,a,links.get((a,ring[-1]))),(b,u,links.get((ring[2],b)))):
                    if not other:
                        continue
                    other_low,other_depth = other[-1]
                    start = min(d,other_depth)
                    if d < other_depth:
                        reveal = (along(q,s,d),along(q,s,other_depth))
                        kit.wall(shell,'Crema',*(reveal if q==b else reveal[::-1]),0,min(low,other_low))
                    if low < other_low:
                        outer = b if q==b else a
                        inner = along(q,s,start)
                        edge = (outer,inner) if q==b else (inner,outer)
                        kit.wall(shell,'Sillar',*edge,low,min(other_low,h(outer)))
                continue
            adj = links.get((b,a))
            windows = not adj and dist(a,b)>5 and name not in ('Campana','Portada')
            if windows:
                elevation(name,j,a,b)
            spans = {0,1}
            if not adj and dist(a,b)>12:
                spans.update((.2/dist(a,b),1-.2/dist(a,b)))
            for other in (c,adj):
                if other and other[4]:
                    k = other[2]
                    for cut in (other[5]-.105,other[5]+.105):
                        if min(a[k],b[k])<cut<max(a[k],b[k]):
                            spans.add((cut-a[k])/(b[k]-a[k]))
            for s,e in pairs(sorted(spans)):
                q,u = kit.mix(a,b,s),kit.mix(a,b,e)
                def wall(o,m,f,g):
                    o.face(m,(*q,f[0]),(*u,f[1]),(*u,g[1]),(*q,g[0]))
                high = (h(q),h(u))
                if adj:
                    low = roof_height(adj,q),roof_height(adj,u)
                    g,f = high[0]-low[0],high[1]-low[1]
                    if g*f<0:
                        frac = g/(g-f)
                        end = (*kit.mix(q,u,frac),kit.mix(high[:1],high[1:],frac)[0])
                        if g>0:
                            shell.face('Marfil',(*q,low[0]),end,(*q,high[0]))
                        else:
                            shell.face('Marfil',end,(*u,low[1]),(*u,high[1]))
                    elif g+f>0:
                        wall(shell,'Marfil',low,high)
                else:
                    wall(plinth,'Zócalo',(0,0),(1.76,1.76))
                    wall(plinth,'Sillar',(1.76,1.76),(1.94,1.94))
                    wall(shell,'Marfil',(7.57,7.57) if windows else (1.94,1.94),tuple(z-.28 for z in high))
                    wall(roof,'Crema',tuple(z-.28 for z in high),tuple(z-.13 for z in high))
                    wall(roof,'Canal' if pitch else 'Cal',tuple(z-.13 for z in high),high)
        if name == 'Torre':
            apex = (24.78,3.54,D['turretTopM'])
            hips = Part(7,'Mid Limatesas de la torre')
            corners = [ring[i] for i in (0,1,2,4)]
            for j,a in enumerate(corners):
                left,right = [kit.mix(a,corners[(j+i)%4],.032) for i in (-1,1)]
                tip = (*a,peak+.075)
                hips.face('Caballete',(*left,peak),tip,apex)
                hips.face('Caballete',tip,(*right,peak),apex)
            hips.finish()
            for a,b in loop(perimeter):
                roof.face('Barro',(*a,peak),(*b,peak),apex)
        shell.finish()
        roof.finish()
        if plinth.faces:
            plinth.finish()


def opening(o,m,x,y,half,b,h,k):
    panel(o,m,x-half,x+half,y,b,h)
    strip(o,'Sombra',[(x-half,b),(x-half,h),(x+half,h),(x+half,b)],k,y)
    lid(o,'Piedra',x-half,x+half,k,y,b)


def balcony(c,name,x,span,y,k,z,count):
    a,b = x-span,x+span
    o = Part(c,'Balcón · '+name)
    o.box('Cal',a-.10,b+.10,y-.05,k,z-.26,z)
    o.box('Cal',a,b,y,y+.18,z+.86,z+1.02)
    for s in (a,b-.21):
        o.box('Cal',s,s+.21,y,k,z,z+.86)
        o.box('Cal',s,s+.21,y+.18,k,z+.86,z+1.02)
    for i in range(count):
        s = a+.20+(i+.5)*(span*2-.40)/count
        o.box('Marfil',s-.058,s+.058,y+.04,y+.14,z,z+.86)
    o.finish()
    o = Part(c,'Mid Modillones · '+name)
    o.box('Sillar',a,b,y,k,z-.36,z-.26)
    for i in range(5):
        s = x+(i-2)*span*.42
        o.box('Crema',s-.135,s+.135,y+.14,k,z-.51,z-.36)
        o.box('Sillar',s-.10,s+.10,y+.36,k,z-.69,z-.51)
    o.finish()
    o = Part(c,'Near Torneado · '+name)
    for i in range(count):
        s = a+.20+(i+.5)*(span*2-.40)/count
        column(o,'Cal',s,y+.09,[(z+.07,.10),(z+.17,.08),(z+.33,.113),
                                (z+.54,.071),(z+.73,.102),(z+.8,.10)],8)
    o.box('Luz',a-.035,b+.035,y-.03,y+.21,z+1.02,z+1.07)
    o.finish()


def portal():
    y,k = 1.16,E['doorDepthM']
    a = E['widthM']/2
    b = E['landingM']-BASE
    run = E['rampRunM']
    o = Part(1,'Rampa interior y descanso')
    lip = E['lipM']-BASE
    fall = E['lipCrossfallM']/2
    for side in (-1,1):
        q = [(0,0,lip),(side*a,0,lip+side*fall),(side*a,y,lip+(b-lip)*y/run+side*fall*(1-y/run)),
             (0,y,lip+(b-lip)*y/run)]
        end = [q[-1],q[-2],(side*a,run,b),(0,run,b)]
        for facet in (q,end):
            o.face('Piedra',*(facet if side>0 else facet[::-1]))
    lid(o,'Sillar',-a,a,run,k+.08,b)  # Continue under the door through the rounded plane.
    o.face('Zócalo',(-a,0,0),(a,0,0),(a,0,lip+fall),(-a,0,lip-fall))
    for side in (-1,1):
        q = [(side*a,0,0),(side*a,y,0),(side*a,y,lip+(b-lip)*y/run+side*fall*(1-y/run)),(side*a,0,lip+side*fall)]
        o.face('Piedra',*(q if side>0 else q[::-1]))
    o.finish()
    o = Part(3,'Arco mayor y zaguán')
    l = along(p[21],L,y)[0]
    u = along(p[0],R,y)[0]
    arch(o,0,y,k,0,4.23,a,6.7,24,'Marfil','Fondo','Caoba')
    for left,right in ((l,-a),(a,u)):
        panel(o,'Marfil',left,right,y,0,6.7)
    panel(o,'Cal',l,-1.44,y,6.7,12.40)
    panel(o,'Cal',1.44,u,y,6.7,12.40)
    panel(o,'Cal',-1.44,1.44,y,6.7,6.84)
    frame(o,0,.78,y,.76,4.23,a,2.18,24,'Crema',True)
    for x in (-4.59,4.59):
        opening(o,'Humo',x,1.105,.65,7.72,10.13,.96)
        o.box('Sillar',x-.78,x+.78,.86,y,7.55,7.72)
    arch(o,0,y,1.57,6.84,10.45,1.44,12.40,20,'Cal','Piedra','Humo')
    frame(o,0,.88,y,6.84,10.45,1.44,1.64,20,'Crema')
    o.box('Cal',-6.14,6.14,.41,y,12.03,12.40)
    o.box('Piedra',-6.14,6.14,.57,y,11.88,12.03)
    o.finish()
    balcony(3,'Portada',0,2.07,.16,y,6.86,13)
    o = Part(3,'Pilastras pareadas')
    for x in (-5.77,-3.28,-2.58,2.58,3.28,5.77):
        for b0,b1,width,d,mat in ((0,1.62,.34,.50,'Piedra'),(1.62,1.86,.337,.40,'Sillar'),
                                   (1.86,11.32,.256,.59,'Crema'),(11.32,11.64,.32,.50,'Sillar'),
                                   (11.64,11.88,.335,.39,'Cal')):
            o.box(mat,x-width,x+width,d,y,b0,b1)
    o.finish()
    o = Part(3,'Mid Dovelas y carpintería')
    for side in (-1,1):
        x = side*1.99
        for i in range(9):
            h = 1.03+.35*i
            o.box('Sillar' if i%2 else 'Crema',x-.18,x+.18,.73,.78,h,h+.32)
        o.box('Cal',x-.24,x+.24,.62,.94,4.05,4.25)
        x = side*.815
        panel(o,'Cedro',x-.78,x+.78,k-.035,b,4.18)
    for x in (-.96,-.48,0,.48,.96):
        o.box('Pátina',x-.032,x+.032,.99,1.14,6.85,10.45+sqrt(1.44**2-x*x))
    for h in (8.64,10.45):
        o.box('Bronce',-1.44,1.44,.975,1.14,h,h+.074)
    for x in (-4.59,4.59):
        o.box('Sillar',x-.78,x+.78,.88,y,10.13,10.29)
        for s in (-.71,.71):
            o.box('Crema',x+s-.06,x+s+.06,.93,y,7.72,10.13)
        panel(o,'Pátina',x-.04,x+.04,.95,7.72,10.13)
    o.finish()
    o = Part(3,'Near Relieves de piedra y cuarterones')
    for x in (-5.77,-3.28,-2.58,2.58,3.28,5.77):
        for s in (-.16,0,.16):
            o.box('Sillar',x+s-.032,x+s+.032,.552,.59,1.95,11.26)
        for h in (1.86,11.19):
            o.box('Cal',x-.29,x+.29,.51,.59,h,h+.13)
    for x in (-1.19,-.44,.44,1.19):
        for i in range(4):
            h = b+.17+i*.78
            o.box('Caoba',x-.30,x+.30,k-.085,k-.035,h,h+.63)
            panel(o,'Cedro',x-.245,x+.245,k-.09,h+.06,h+.57)
    for s in (-.14,.14):
        o.box('Bronce',s-.035,s+.035,k-.15,k-.09,1.86,2.28)
    for i in range(1,12):
        angle = i*pi/12
        def spoke(d,t):
            return (d*cos(angle)+t*sin(angle),k-.05,4.23+d*sin(angle)-t*cos(angle))
        o.face('Bronce',spoke(.19,-.025),spoke(.19,.025),spoke(1.76,.025),spoke(1.76,-.025))
    o.finish()


def gable():
    o = Part(4,'Frontón de volutas y cruz')
    left = [(-3.97,12.84),(-3.97,13.15),(-3.68,13.41),(-3.25,13.38),
            (-2.80,13.27),(-2.42,13.32),(-2.08,13.54),(-1.74,13.96),
            (-1.42,14.43),(-1.03,14.79),(-.56,15.03),(0,15.12)]
    path = left+[(-x,z) for x,z in left[-2::-1]]
    for (x,z),(u,v) in pairs(path):
        if x==u:
            continue
        for y,m in ((.35,'Cal'),(1.12,'Crema')):
            q = [(x,y,12.84),(u,y,12.84),(u,y,v),(x,y,z)]
            o.face(m,*(q if y<1 else q[::-1]))
    strip(o,'Crema',path,1.12,.35)
    o.box('Piedra',-.34,.34,.33,1.13,15.09,15.31)
    o.box('Pátina',-.071,.071,.58,.75,15.31,D['gableTopM'])
    o.box('Pátina',-.45,.45,.58,.75,15.95,16.09)
    for x in (-5.71,-4.44,4.44,5.71):
        o.box('Cal',x-.24,x+.24,.24,.72,12.84,13.09)
        column(o,'Crema',x,.48,[(13.09,.11),(13.42,.235),(13.65,.135),(13.77,.17)],8)
    o.finish()
    o = Part(4,'Mid Moldura del frontón')
    for (x,z),(u,v) in pairs(path[1:-1]):
        o.face('Piedra',(x,.25,z-.18),(u,.25,v-.18),(u,.25,v),(x,.25,z))
    strip(o,'Cal',path[1:-1],.36,.25)
    strip(o,'Sillar',[(x,z-.18) for x,z in path[1:-1]],.25,.35)
    o.finish()
    o = Part(4,'Near Filetes de las volutas')
    for side in (-1,1):
        for i in range(36):
            def spiral(k,radius):
                a = k*pi/18
                d = radius-.22*k/36
                return side*(3.59+d*cos(a)),.312,13.11+d*sin(a)
            pts = [spiral(i,.285),spiral(i+1,.285),spiral(i+1,.215),spiral(i,.215)]
            o.face('Sillar',*(pts if side>0 else pts[::-1]))
            strip(o,'Crema',[(q[0],q[2]) for q in pts[:2]],.35,.312)
    o.finish()


class Bay(Part):
    """Vertical face based on a counterclockwise edge, with positive depth inward."""
    def __init__(self,c,name,a,b):
        super().__init__(c,name)
        self.x,self.y = kit.mix(a,b,.5)
        self.length = dist(a,b)
        self.u,self.v = [(t-s)/self.length for s,t in zip(a,b)]

    def face(self,m,*pts):
        super().face(m,*[(self.x+self.u*x-self.v*y,self.y+self.v*x+self.u*y,z)
                         for x,y,z in pts])


def elevation(name,j,a,b):
    # Reveals cut into the shell. Even the outer fillets stay behind the
    # mapped line of the way, including around the re-entrant returns.
    label = f'{name} {j:02d}'
    o = Bay(2,'Vanos · '+label,a,b)
    m = Bay(2,'Mid Arcos · '+label,a,b)
    n = Bay(2,'Near Tracería simple · '+label,a,b)
    count = max(1,int(o.length/4.35))
    start = -o.length/2
    for i in range(count):
        x = o.length*((i+.5)/count-.5)
        l,u = x-.75,x+.75
        panel(o,'Marfil',start,l,0,1.94,7.57)
        panel(o,'Marfil',l,u,0,1.94,3.52)
        panel(o,'Marfil',l,u,0,6.96,7.57)
        opening(o,'Humo',x,.36,.75,3.52,6.96,0)
        start = u
        for (s,z),(q,h) in pairs(arc(x,6.12,.75,8)):
            m.face('Crema',(s,.02,z),(q,.02,h),(q,.02,6.96),(s,.02,6.96))
        strip(m,'Piedra',arc(x,6.12,.75,8),.02,.36)
        m.box('Sillar',l,u,.01,.36,3.52,3.70)
        panel(m,'Bronce',x-.045,x+.045,.22,3.70,6.80)
        for k in (-.48,-.24,.24,.48):
            top = 6.12+sqrt(.75**2-k*k)
            n.box('Pátina',x+k-.025,x+k+.025,.24,.35,3.70,top)
        for h in (4.42,5.26,6.08):
            n.box('Pátina',l,u,.19,.24,h,h+.064)
        frame(n,x,.04,.18,3.7,6.12,.66,.74,8,'Sillar')
    panel(o,'Marfil',start,o.length/2,0,1.94,7.57)
    for obj in (o,m,n):
        obj.finish()


def bell():
    o = Part(5,'Caña del campanario')
    x = CX
    y = .32
    l,u = along(t[0],t[3],y)[0],along(t[1],t[2],y)[0]
    for a,b in ((l,x-.81),(x+.81,u)):
        panel(o,'Cal',a,b,y,0,13.62)
    arch(o,x,y,1.05,0,3.54,.81,4.62,12,'Cal','Sombra','Caoba')
    panel(o,'Cal',x-.81,x+.81,y,4.62,8.12)
    for a,b in ((x-.81,x-.255),(x+.255,x+.81)):
        panel(o,'Cal',a,b,y,8.12,10.97)
    opening(o,'Humo',x,.74,.255,8.12,10.97,y)
    panel(o,'Cal',x-.81,x+.81,y,10.97,13.62)
    o.box('Sillar',l+.04,u-.04,.11,y,12.99,13.16)
    o.box('Cal',l+.04,u-.04,.06,y,13.38,13.62)
    o.box('Crema',x-.37,x+.37,.16,y,7.95,8.12)
    o.finish()
    o = Part(5,'Antepecho calado')
    for i in (-1,1):
        for j in (-1,1):
            a,b = x+i*1.83,CY+j*1.97
            o.box('Cal',a-.16,a+.16,b-.16,b+.16,14.12,15.19)
    for i in (-1,1):
        a,b = x+i*1.83,CY+i*1.97
        o.box('Cal',x-1.67,x+1.67,b-.11,b+.11,14.94,15.12)
        o.box('Cal',a-.11,a+.11,CY-1.81,CY+1.81,14.94,15.12)
        for j in range(-4,5):
            s = x+j*.36
            o.box('Crema',s-.07,s+.07,b-.072,b+.072,14.12,14.94)
            s = CY+j*.39
            o.box('Crema',a-.07,a+.07,s-.072,s+.072,14.12,14.94)
    o.finish()
    def octagon(rad):
        return [(x+rad*cos((i-2.5)*pi/4),CY+rad*sin((i-2.5)*pi/4)) for i in range(8)]
    outer,inner = octagon(1.75),octagon(1.43)
    o = Part(5,'Tambor y media naranja')
    o.prism('Sillar',outer,14.12,15.25)
    o.prism('Cal',octagon(1.82),15.25,15.48)
    o.prism('Crema',octagon(1.85),18.96,19.24)
    o.prism('Cal',octagon(1.76),19.24,19.48)
    column(o,'Marfil',x,CY,[(19.48+2.21*sin(i*pi/16),1.60*cos(i*pi/16)) for i in range(8)],24)
    column(o,'Piedra',x,CY,[(21.64,.32),(TOP,.14)],16)
    o.finish()
    for i,((a,b),(c,d)) in enumerate(zip(loop(outer),loop(inner))):
        o = Bay(5,'Arcada abierta %02d'%i,a,b)
        h = o.length/2
        g = dist(c,d)/2
        depth = .32*cos(pi/8)
        width = .447
        for s in (-1,1):
            panel(o,'Cal',*sorted([s*h,s*width]),0,15.48,18.96)
            panel(o,'Sombra',*sorted([s*g,s*width])[::-1],depth,15.48,18.96)
        arch(o,0,0,depth,15.48,18.12,width,18.96,10,'Cal','Piedra',None)
        for (l,z),(u,f) in pairs(arc(0,18.12,width,10)):
            o.face('Sombra',(l,depth,18.96),(u,depth,18.96),(u,depth,f),(l,depth,z))
        o.finish()
        o = Bay(5,'Mid Arquivolta %02d'%i,a,b)
        frame(o,0,-.075,0,15.49,18.12,width,.568,12,'Crema')
        for s in (-.525,.525):
            o.box('Cal',s-.115,s+.115,-.13,0,17.98,18.14)
            o.box('Piedra',s-.105,s+.105,-.10,0,15.49,15.72)
        o.finish()
        o = Bay(5,'Near Nervio y cornisa %02d'%i,a,b)
        o.box('Sillar',-h,h,-.056,0,18.78,18.89)
        for s in (-.592,.592):
            o.box('Marfil',s-.055,s+.055,-.115,0,15.72,17.98)
        for j in range(7):
            def rib(m,i):
                dr = .045 if m==0 else -.04
                return (.062*m,1.75*cos(pi/8)-(1.6+dr)*cos(i*pi/16),19.48+(2.21+dr)*sin(i*pi/16))
            for a,b in ((-1,0),(0,1)):
                o.face('Cal',rib(a,j),rib(b,j),rib(b,j+1),rib(a,j+1))
        o.finish()
    o = Part(5,'Mid Jambas del campanario')
    frame(o,x,.15,y,.70,3.54,.81,1,12,'Crema',True)
    for s in (-1,1):
        a = x+s*1.86
        o.box('Marfil',a-.135,a+.135,.21,y,0,12.99)
        a = x+s*.315
        o.box('Crema',a-.06,a+.06,.20,y,8.12,11.14)
    o.box('Crema',x-.255,x+.255,.20,y,10.97,11.14)
    o.finish()
    o = Part(5,'Near Dientes y reja')
    for j in range(14):
        a = x-1.95+.30*j
        o.box('Sillar',a-.075,a+.075,.14,y,13.22,13.38)
    for j in range(-3,4):
        a = x+j*.19
        o.box('Pátina',a-.02,a+.02,.47,.52,.67,3.54+sqrt(.81**2-(j*.19)**2))
    o.finish()


def wing():
    o = Part(6,'Torre con tres vanos')
    l,u = along(p[1],r[0],.48)[0],along(p[2],p[3],.48)[0]
    panel(o,'Marfil',l,u,.48,0,8.14)
    centers = [22.92,24.78,26.64]
    s = l
    for x in centers:
        panel(o,'Cal',s,x-.61,.48,8.14,11.58)
        arch(o,x,.48,1.04,8.14,10.24,.61,11.58,12)
        s = x+.61
    panel(o,'Cal',s,u,.48,8.14,11.58)
    for h in (7.84,11.28):
        o.box('Cal',l+.05,u-.05,.14,.48,h,h+.30)
    o.finish()
    o = Part(6,'Mid Arcos del ala')
    for x in centers:
        frame(o,x,.28,.48,8.14,10.24,.61,.76,12,'Crema')
    o.finish()
    o = Part(6,'Ala baja y alero de barro')
    l,u = along(p[0],A,.98)[0],along(p[1],r[0],.98)[0]
    panel(o,'Marfil',l,u,.98,0,8.60)
    o.box('Piedra',l+.04,u-.04,.74,.98,0,1.85)
    o.box('Cal',l+.04,u-.04,.58,.98,8.23,8.60)
    for x in (6.55,10.22,17.36,21.05):
        o.box('Crema',x-.18,x+.18,.68,.98,1.85,8.23)
    o.finish()
    balcony(6,'Ala',13.79,3.09,.19,.98,4.97,19)
    for name,xs,y in [('Ala',[8.33,11.98,13.79,15.60,19.25],.98),('Torre',centers,.48)]:
        o = Part(6,'Persianas · '+name)
        m = Part(6,'Near Postigos · '+name)
        n = Part(6,'Near Lamas · '+name)
        for x in xs:
            for j in range(2):
                lo = 1.97 if not j else 5.04
                hi = 4.01 if not j else 7.32
                if name=='Ala' and (not j or x in (11.98,13.79,15.60)):
                    lo -= .66 if not j else .07
                opening(o,'Humo',x,y-.032,.545,lo,hi,y-.15)
                o.box('Crema',x-.71,x+.71,y-.19,y,hi,hi+.16)
                for sign in (-1,1):
                    s = x+sign*.54
                    m.box('Sillar',s-.065,s+.065,y-.18,y,lo,hi)
                    s = x+sign*.26
                    m.box('Caoba',s-.225,s+.225,y-.097,y-.042,lo,hi)
                    for k in range(12):
                        h = lo+.12+(hi-lo-.23)*k/12
                        n.face('Pátina',(s-.20,y-.147,h),(s+.20,y-.147,h),
                               (s+.20,y-.099,h+.08),(s-.20,y-.099,h+.08))
                m.box('Sillar',x-.61,x+.61,y-.20,y,lo-.095,lo)
        o.finish()
        m.finish()
        n.finish()
    o = Part(6,'Mid Canecillos')
    for j in range(31):
        x = 6.45+.49*j
        o.box('Sillar',x-.065,x+.065,.25,.84,8.38,8.60)
    o.finish()
    o = Part(7,'Near Cobijas de teja')
    for j in range(87):
        x = 6.31+.174*j
        def tile(s,y):
            return (x+s,y,10.25-.38*(3.445-y)+(.048 if s==0 else -.01))
        for a,b in [(-.073,0),(0,.073)]:
            o.face('Teja' if j%3 else 'Barro',tile(a,.035),tile(b,.035),tile(b,3.425),tile(a,3.425))
    o.finish()


def audit(rows):
    bounds,counts = [],[]
    for tier in range(3):
        keep = [r for r in rows if r[3]<=tier]
        counts.append(len(keep))
        assert {r[1] for r in keep}==set(kit.GROUPS)
        pts = {v for tri,*_ in keep for v in tri}
        bounds.append([(min(v),max(v)) for v in zip(*pts)])
        if tier<2:
            assert all(len({tuple(round(x*100) for x in v) for v in tri})==3 for tri,*_ in keep)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and all(n<=cap for n,cap in zip(counts,(5500,11000,23000)))
    assert bounds[0]==bounds[1]==bounds[2] and abs(bounds[0][2][1]-TOP)<.00001 and bounds[0][2][0]==0
    lot = Polygon([world(*q,0)[:2] for q in p]).buffer(.000005)
    assert lot.covers(MultiPoint({v[:2] for v in pts}))
    (l,r0),(b,a),_ = bounds[0]
    return dict(id=P['id'],x=X,z=Z,groundM=BASE,heightM=TOP,foundationDepthM=D['foundationDepthM'],
                bounds=[round(n,4) for n in (X+l,Z-a,X+r0,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/'cristorey.blend',ROOT/'cristorey.glb'
    lon,lat = P['projection']['originLonLat']
    dx,dz = P['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.TITLE,kit.ANGLE,kit.PALETTE = P['title'],0,COLORS
    kit.CREDIT = ' '.join((P['credit'],P['terrain']['credit'],P['terrain']['disclaimer'],
                           P['originalDetails'],'See cristorey.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w385872844 v3 | Sin altura ni niveles totales. Fachada, partes, alturas y acceso estimados.'
    scene['Origin'] = f'{X}, {Z} | {BASE} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = E['edge']+' | XZ estimado '+str(E['xz'])
    scene['BaseMetres'] = BASE
    for i,label in enumerate(BAYS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,9),65
                view.view_rotation = Vector((V,-U,-.26)).to_track_quat('-Z','Y')
    for job in (roofs,portal,gable,bell,wing):
        active()
        job()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    rows = list(kit.geometry())
    assert audit(rows)==placement
    kit.export(rows)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
