"""C1 · Antiguo Palacio de Arte. Metres. See artes.plan.json for evidence and estimates.
Footprint © OpenStreetMap contributors ODbL-1.0. Original detail only CC0 1.0.
Run .venv-blender/bin/python -B models/skyline/artes.py from the project root.
"""
import json
from math import atan2, cos, dist, pi, sin, tau
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for marker in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Project paused')


active()
import point as kit
from mathutils import Euler
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely import constrained_delaunay_triangles, get_parts

PLAN = json.loads((ROOT / 'artes.plan.json').read_text())
D = PLAN['design']
X, Z = PLAN['base']
WAY = PLAN['features']['w255532416']['p']
LABELS = ('Zócalo y sótano', 'Muros y cubierta', 'Arquería y carpintería',
          'Pilastras y cornisas', 'Escalinata doble', 'Galería y antepechos', 'Remates y reloj')
PALETTE = {
    'Salvia': ('Paint', 'd1d6b8'), 'Crema': ('Paint', 'e9e4ca'),
    'Cal': ('Paint', 'fff9ed'), 'Marfil': ('Paint', 'f4efdf'),
    'Sombra': ('Concrete', 'ada995'), 'Piedra': ('Concrete', 'c4bda8'),
    'Escalón': ('Concrete', 'd9ceba'), 'Basamento': ('Concrete', '9b9586'),
    'Cubierta': ('Concrete', 'f6f5ef'), 'Jamba': ('Concrete', '857f72'),
    'Vino': ('Paint', '72263b'), 'Ribete': ('Paint', '491928'),
    'Cristal': ('Glass', '293e41'), 'Cielo': ('Glass', '435b60'),
    'Nogal': ('Paint', '543a30'), 'Caoba': ('Paint', '805043'),
    'Hierro': ('Metal', '303132'), 'Latón': ('Metal', 'cba462'),
    'Esfera': ('Metal', '14161b')
}

# Facade coordinates along 3→4, positive depth into the building.
CX, CZ = [(a+b)/2 for a,b in zip(WAY[3], WAY[4])]
C, S = [(b-a)/dist(WAY[3], WAY[4]) for a,b in zip(WAY[3], WAY[4])]
OUTLINE = Polygon([((x-CX)*C+(z-CZ)*S, (x-CX)*S-(z-CZ)*C) for x,z in WAY[:-1]])
HULL = Polygon([(-12.91,12.98),(-12.91,-2.32),(-5.36,-2.32),(-5.36,2.92),
                (5.36,2.92),(5.36,-2.32),(12.91,-2.32),(12.91,12.98)])
PARTS = []


class Part(kit.Part):
    def __init__(self, section, name):
        super().__init__(section, name)
        PARTS.append(self)

    def face(self, color, *points):
        super().face(color, *((CX-X+C*x+S*y, Z-CZ-S*x+C*y, h) for x,y,h in points))


def slab(part, color, inset, low, high, cap=None):
    shape = orient(HULL.buffer(-inset, join_style='mitre'))
    part.prism(color, list(shape.exterior.coords)[:-1], low, high, cap)


def foundation():
    base = Part(1, 'Huella w255532416 · v5')
    # Light crossfall on the apron between the paired stair feet.
    def top(x,y):
        return (x,y,.36-.018*x)
    for tri in get_parts(constrained_delaunay_triangles(OUTLINE)):
        a,b,c = list(orient(tri).exterior.coords)[:3]
        base.face('Piedra', top(*a), top(*b), top(*c))
        base.face('Basamento', (*c,0), (*b,0), (*a,0))
    ring = list(orient(OUTLINE).exterior.coords)
    for a,b in zip(ring,ring[1:]):
        base.face('Basamento', (*a,0), (*b,0), top(*b), top(*a))
    slab(base, 'Basamento', -.24, .09, .81)
    slab(base, 'Piedra', -.09, .81, 1.87)
    slab(base, 'Marfil', -.26, 1.87, 2.12)
    ribs = Part(1, 'Mid Cintas del basamento')
    slab(ribs, 'Sombra', -.16, 1.77, 1.87)
    slab(ribs, 'Escalón', -.19, .81, .92)


def panel(part, color, points, front, back=None, closed=True):
    """Vertical profile in x,h, with front towards decreasing depth."""
    a = [(x,front,h) for x,h in points]
    part.face(color, *a)
    if back is not None:
        b = [(x,back,h) for x,h in points]
        if closed:
            part.face(color, *reversed(b))
        for i in range(len(a)):
            part.face(color, a[i-1], b[i-1], b[i], a[i])


def rect(p, color, x1, x2, y, lo, hi):
    panel(p, color, [(x1,lo),(x2,lo),(x2,hi),(x1,hi)], y)


def arc(x,h,r,n=16,angle=pi):
    return [(x+r*cos(i*angle/n), h+r*sin(i*angle/n)) for i in range(n+1)]


def ribbon(p, color, inner, outer, y, back, rear=False):
    # Pierced panels abut on their outer edges. Only the bore needs a reveal.
    for i in range(1,len(inner)):
        a,b,c,d = inner[i-1],outer[i-1],outer[i],inner[i]
        def at(q,t):
            return (q[0],t,q[1])
        p.face(color, *(at(q,y) for q in (a,b,c,d)))
        if rear:
            p.face(color, *(at(q,back) for q in (d,c,b,a)))
        for u,v in ([(d,a)] if rear else [(b,c),(d,a)]):
            p.face(color, at(u,y),at(u,back),at(v,back),at(v,y))


def bar(p, color, a, b, width, y, back):
    u,v = [(j-i)*width/(2*dist(a,b)) for i,j in zip(a,b)]
    panel(p,color,[(a[0]+v,a[1]-u),(b[0]+v,b[1]-u),
                   (b[0]-v,b[1]+u),(a[0]-v,a[1]+u)],y,back)


def dentils(p, x1, x2, y, top, count):
    pitch = (x2-x1)/count
    for i in range(count):
        x = x1+(i+.5)*pitch
        p.box('Cal',x-.068,x+.068,y-.23,y-.09,top-.16,top)


def front(name, left, right, y, bays, wing):
    body = Part(2, 'Paño · '+name)
    frames = Part(3, 'Arcos y toldos · '+name)
    trim = Part(3, 'Mid Guardapolvos · '+name)
    joinery = Part(3, 'Near Abanicos y bastidores · '+name)
    r = 1.23 if wing else .94
    spring = 5.25 if wing else 5.41
    cursor = left
    for x in bays:
        door = x == 0
        sill = 2.12 if door else 2.76
        a,b = x-r,x+r
        rect(body,'Salvia',cursor,a,y,2.12,12.36)
        cursor = b
        if not door:
            rect(body,'Salvia',a,b,y,2.12,sill)
            frames.box('Cal',a-.25,b+.25,y-.26,y+.25,sill-.15,sill)
            trim.box('Sombra',a-.15,b+.15,y-.15,y,sill-.23,sill-.15)
        # True opening with a vaulted soffit and a recessed fanlight.
        curve = arc(x,spring,r)
        for (u,h),(v,k) in zip(curve,curve[1:]):
            panel(body,'Salvia',[(v,k),(u,h),(u,7.32),(v,7.32)],y)
            body.face('Jamba',(u,y,h),(v,y,k),(v,y+.24,k),(u,y+.24,h))
        for u,v in ((a-.17,a),(b,b+.17)):
            frames.box('Marfil',u,v,y-.125,y,sill,spring)
        body.face('Jamba',(a,y,sill),(a,y+.24,sill),(a,y+.24,spring),(a,y,spring))
        body.face('Jamba',(b,y,sill),(b,y,spring),(b,y+.24,spring),(b,y+.24,sill))
        ribbon(frames,'Cal',curve,arc(x,spring,r+.205),y-.15,y)
        ribbon(trim,'Marfil',arc(x,spring,r+.215),arc(x,spring,r+.278),y-.105,y)
        panel(trim,'Cal',[(x-.115,spring+r-.05),(x+.115,spring+r-.05),
                          (x+.185,spring+r+.37),(x-.185,spring+r+.37)],y-.225,y)
        panel(frames,'Cielo',curve,y+.24)
        rect(frames,'Nogal' if door else 'Cristal',a,b,y+.24,sill,spring)
        trim.box('Marfil',a-.255,b+.255,y-.19,y+.235,spring-.075,spring+.045)
        for i in range(1,8):
            bar(joinery,'Marfil',(x,spring),curve[i*2],.036,y+.155,y+.227)
        ribbon(joinery,'Marfil',arc(x,spring,.32,8),arc(x,spring,.37,8),y+.12,y+.16)
        if door:
            doors = Part(3,'Near Portón de dos hojas')
            for side in (-1,1):
                u = x+side*.455
                doors.box('Caoba',u-.413,u+.413,y+.17,y+.24,sill+.09,spring-.09)
                for low,high in ((2.37,2.98),(3.15,5.01)):
                    doors.box('Nogal',u-.337,u+.337,y+.129,y+.17,low,high)
                    rect(doors,'Cristal' if low>3 else 'Caoba',u-.28,u+.28,y+.117,low+.06,high-.06)
                pull = x+side*.16
                doors.box('Latón',pull-.026,pull+.026,y+.035,y+.139,3.24,3.72)
        else:
            for i in (-1,0,1):
                u = x+i*r*.5
                joinery.box('Marfil',u-.025,u+.025,y+.137,y+.239,sill,spring-.08)
            for h in (3.59,4.42):
                joinery.box('Marfil',a,b,y+.115,y+.213,h,h+.046)
        # Square upper light, boxed reveals and sloping fabric canopy.
        lo,hi = 8.35,8.35+2*r
        rect(body,'Salvia',a,b,y,7.32,lo)
        rect(body,'Salvia',a,b,y,hi,12.36)
        rect(frames,'Cristal',a,b,y+.26,lo,hi)
        for u,v in ((a-.156,a),(b,b+.156)):
            trim.box('Marfil',u,v,y-.095,y,lo,hi)
        # Reveal cheeks are structural at distance too.
        body.face('Sombra',(a,y,lo),(a,y+.26,lo),(a,y+.26,hi),(a,y,hi))
        body.face('Sombra',(b,y,lo),(b,y,hi),(b,y+.26,hi),(b,y+.26,lo))
        frames.box('Cal',a-.22,b+.22,y-.18,y+.28,lo-.14,lo)
        frames.box('Jamba',a,b,y,y+.26,hi,hi+.13)
        for u in (x-r/3,x+r/3):
            trim.box('Crema',u-.03,u+.03,y+.14,y+.24,lo,hi)
        joinery.box('Marfil',a,b,y+.125,y+.233,hi-.53,hi-.475)
        aw = .82 if wing else .72
        # Triangular cheeks, canopy pitched down to the plaza.
        l,f = a-.23,b+.23
        ridge,hem = hi+.26,hi-.32
        frames.prism('Ribete',[(l,y-aw),(f,y-aw),(f,y),(l,y)],hem-.14,hem)
        frames.face('Vino',(l,y-aw,hem),(f,y-aw,hem),(f,y,ridge),(l,y,ridge))
        frames.face('Vino',(l,y-aw,hem),(l,y,ridge),(l,y,hem))
        frames.face('Vino',(f,y-aw,hem),(f,y,hem),(f,y,ridge))
        joinery.box('Vino',l,f,y-aw-.023,y-aw+.03,hem-.125,hem-.052)
        for i in range(1,5):
            u = l+(f-l)*i/5
            joinery.face('Ribete',(u-.011,y-aw,hem+.008),(u+.011,y-aw,hem+.008),
                         (u+.011,y,ridge+.008),(u-.011,y,ridge+.008))
    rect(body,'Salvia',cursor,right,y,2.12,12.36)
    if wing:
        for u in (x-2.14,x+2.14):
            ribbon(trim,'Cal',arc(u,5.56,.278,16,tau),arc(u,5.56,.4,16,tau),y-.17,y)
            ribbon(joinery,'Piedra',arc(u,5.56,.22,16,tau),arc(u,5.56,.272,16,tau),y-.07,y)
            frames.box('Jamba',u-.57,u+.57,y-.125,y-.085,1.08,1.61)
            for i in range(-3,4):
                v = u+i*.143
                joinery.box('Hierro',v-.02,v+.02,y-.165,y-.122,1.08,1.61)
        pilasters(left,right,y,name)
    dentils(Part(4,'Near Dentículos · '+name), left+.08,right-.08,y,11.99,round((right-left)/.286))


def pilasters(left,right,y,name):
    order = Part(4, 'Orden gigante · '+name)
    detail = Part(4, 'Near Capiteles y estrías · '+name)
    for x in (left+.52,right-.52):
        for lo,hi,w,d in ((2.12,2.64,.45,.24),(2.64,11.22,.33,.145),(11.22,11.64,.46,.22)):
            order.box('Marfil',x-w,x+w,y-d,y,lo,hi)
        for lo,hi,w,d in ((2.57,2.69,.48,.29),(2.7,2.8,.405,.195),
                          (11.1,11.2,.382,.21),(11.46,11.59,.51,.26)):
            detail.box('Cal',x-w,x+w,y-d,y-.13,lo,hi)
        for dx in (-.18,0,.18):
            detail.box('Crema',x+dx-.037,x+dx+.037,y-.158,y-.143,2.96,11.01)


class Return(Part):
    """Local wall frame for side and courtyard bays."""
    def __init__(self, section, name, a, b):
        super().__init__(section,name)
        self.a = a
        self.dx,self.dy = [(v-u)/dist(a,b) for u,v in zip(a,b)]

    def face(self, color, *points):
        super().face(color,*((self.a[0]+self.dx*x-self.dy*y,
                              self.a[1]+self.dy*x+self.dx*y,z) for x,y,z in points))


def secondary(a,b,count,name):
    w = dist(a,b)
    wall = Return(2,name,a,b)
    trim = Return(4,'Mid Recercos · '+name,a,b)
    if count==1:
        rect(wall,'Crema',0,w,0,2.12,12.36)
        # Blind panels on inward faces flank the balcony.
        for h in (2.9,8.1):
            rect(trim,'Salvia',.76,3.8,-.014,h,h+2.88)
            for u in (.66,3.8):
                trim.box('Marfil',u,u+.1,-.08,0,h,h+2.88)
            trim.box('Marfil',.56,4,-.14,0,h-.13,h)
        return
    fine = Return(3,'Near Hojas · '+name,a,b)
    for lo,hi in ((2.12,2.96),(6.01,8.31),(10.76,12.36)):
        rect(wall,'Salvia',0,w,0,lo,hi)
    for i in range(count):
        x = w*(i+.5)/count
        l,r = x-.76,x+.76
        for lo,hi in ((2.96,6.01),(8.31,10.76)):
            rect(wall,'Salvia',0 if i==0 else x-w/count+.76,l,0,lo,hi)
            if i==count-1:
                rect(wall,'Salvia',r,w,0,lo,hi)
            rect(wall,'Cristal',l,r,.176,lo,hi)
            for u in (l,r):
                cheek = [(u,0,lo),(u,.176,lo),(u,.176,hi),(u,0,hi)]
                wall.face('Jamba',*(cheek if u==l else reversed(cheek)))
            wall.face('Piedra',(l,0,lo),(r,0,lo),(r,.176,lo),(l,.176,lo))
            wall.face('Jamba',(l,0,hi),(l,.176,hi),(r,.176,hi),(r,0,hi))
            fine.box('Marfil',l-.15,r+.15,-.16,0,lo-.135,lo)
            fine.box('Cal',l-.18,r+.18,-.13,0,hi,hi+.16)
            rect(trim,'Crema',x-.033,x+.033,.108,lo,hi)
            fine.box('Crema',l,r,.091,.155,hi-.65,hi-.6)
            for u in (l-.115,r):
                fine.box('Marfil',u,u+.115,-.075,0,lo,hi)
        rect(trim,'Jamba',l+.18,r-.18,-.11,1.09,1.59)
        for u in range(-2,3):
            rect(fine,'Hierro',x+u*.2-.02,x+u*.2+.02,-.134,1.09,1.59)
    dentils(fine,0,w,0,11.99,round(w/.39))


def envelope():
    front('Poniente',-12.91,-5.36,-2.32,[-9.135],True)
    front('Oriente',5.36,12.91,-2.32,[9.135],True)
    front('Logia',-5.36,5.36,2.92,[-3.28,0,3.28],False)
    ring = list(HULL.exterior.coords)
    for i,n,label in ((0,5,'Oeste'),(2,1,'Retorno oeste'),(4,1,'Retorno este'),
                      (6,5,'Este'),(7,8,'Fondo')):
        secondary(ring[i],ring[i+1],n,label)
    belts = Part(4,'Entablamento y faja de piso')
    for color,d,lo,hi in [('Marfil',.2,7.07,7.32),('Crema',.096,11.59,11.99),
                          ('Marfil',.255,11.99,12.19)]:
        slab(belts,color,-d,lo,hi)
    slab(Part(2,'Azotea blanca plana'),'Cal',-.26,12.19,12.36,'Cubierta')
    trim = Part(4,'Mid Filetes y goterones')
    for color,d,lo,hi in [('Sombra',.16,6.995,7.07),('Cal',.255,7.32,7.405),
                          ('Marfil',.185,11.57,11.68),('Sombra',.235,12.19,12.235)]:
        slab(trim,color,-d,lo,hi)
    parapet = Part(6,'Petos laterales')
    for i in (0,2,4,6,7):
        a,b = ring[i],ring[i+1]
        p = Return(6,'Peto lateral '+str(i),a,b)
        w = dist(a,b)
        p.box('Crema',0,w,-.085,.155,12.36,13.27)
        p.box('Cal',-.05,w+.05,-.127,.196,13.27,13.45)
    for a,b,y in ((-12.91,-5.36,-2.32),(5.36,12.91,-2.32),(-5.36,5.36,2.92)):
        parapet.box('Piedra',a,b,y-.12,y+.18,12.36,12.56)


def railing(label,l,r,y,h,n):
    p = Part(6,'Pasamanos · '+label)
    p.box('Marfil',l,r,y-.12,y+.12,h,h+.115)
    p.box('Cal',l,r,y-.16,y+.16,h+.64,h+.89)
    for x in (l+.155,r-.155):
        p.box('Marfil',x-.155,x+.155,y-.139,y+.139,h+.115,h+.64)
    # Phase the twelve sectors to meet all four corners of the rectangular tile.
    holes = Part(6,'Mid Óculos · '+label)
    pitch = (r-l-.62)/n
    if label == 'Galería':
        for i in (3,6,11,14):
            u = l+.31+i*pitch
            p.box('Marfil',u-.092,u+.092,y-.135,y+.135,h+.104,h+.655)
    for i in range(n):
        x = l+.31+(i+.5)*pitch
        inner = []
        outer = []
        for j in range(13):
            a,b = cos((j+.5)*tau/12),sin((j+.5)*tau/12)
            inner.append((x+.194*a,h+.3775+.194*b))
            f = max(abs(a),abs(b))
            outer.append((x+a/f*pitch*.5,h+.3775+b/f*.2625))
        ribbon(holes,'Marfil',inner,outer,y-.087,y+.087,True)


def gallery():
    deck = Part(6,'Balcón sobre ménsulas')
    deck.box('Marfil',-5.36,5.36,1.32,2.91,7.045,7.32)
    deck.box('Cal',-5.36,5.36,1.275,1.67,7.32,7.44)
    for x in (-4.81,-1.64,1.64,4.81):
        profile = [(1.55,7.045),(1.55,6.88),(1.72,6.68),(2.09,6.62),
                   (2.39,6.32),(2.59,5.86),(2.92,5.86),(2.92,7.045)]
        deck.prism('Marfil',[(x-.235,1.47),(x+.235,1.47),(x+.235,2.9),(x-.235,2.9)],6.925,7.04)
        # Extrude the bracket in the direction along the facade.
        cheek = Return(6,'Ménsula '+str(x),(x+.19,0),(x+.19,1))
        panel(cheek,'Cal',profile,0,.38)
        fillet = Return(6,'Near Medallón '+str(x),(x+.19,0),(x+.19,1))
        ribbon(fillet,'Piedra',arc(1.94,6.82,.063,12,tau),arc(1.94,6.82,.133,12,tau),-.022,0)
    railing('Galería',-5.28,5.28,1.51,7.44,17)
    for s,label in ((-1,'izquierda'),(1,'derecha')):
        l,r = sorted([s*2.57,s*5.36])
        railing('Ático '+label,l,r,2.92,12.56,4)
        for j in (-1,1):
            l,r = sorted((s*9.135+j*2.04,s*9.135+j*3.775))
            railing('Ala '+label+str(j),l,r,-2.32,12.56,2)


def stairs():
    landing = Part(5,'Descanso central')
    landing.box('Piedra',-1.18,1.18,1.28,2.85,.18,2.01)
    landing.box('Escalón',-1.18,1.18,1.25,2.93,2.01,2.12)
    railing('Descanso',-1.18,1.18,1.39,2.12,3)
    for s,name in ((-1,'oeste'),(1,'este')):
        flight = Part(5,'Peldaños · '+name)
        rails = Part(5,'Pasamanos curvo · '+name)
        posts = Part(5,'Near Balaustres · '+name)

        def xy(i,d):
            a = i*.097
            return s*(1.18+(3.39+d)*sin(a)), -1.41+(3.39+d)*cos(a)

        rise = (2.12-(.36-.018*xy(10,0)[0]))/10
        for i in range(10):
            h = 2.12-i*rise
            def strip(a,b):
                points = [xy(i,a),xy(i+1,a),xy(i+1,b),xy(i,b)]
                return points[::s]
            flight.prism('Piedra',strip(-.695,.695),.16,h,'Escalón')
            for side in (-1,1):
                d = side*.615
                # Continuous pitched coping above the winders.
                for lift,depth in ((.13,.105),(.94,.108)):
                    top = [(*xy(j,k),2.12-j*rise+lift) for j,k in
                           [(i,d-.076),(i+1,d-.076),(i+1,d+.076),(i,d+.076)][::s]]
                    bottom = [(u,v,w-depth) for u,v,w in top]
                    rails.face('Cal',*top)
                    rails.face('Marfil',*reversed(bottom))
                    for j in range(4):
                        if (j==0 and i>0) or (j==2 and i<9):
                            continue
                        rails.face('Marfil',bottom[j-1],bottom[j],top[j],top[j-1])
                x,y = xy(i+.5,d)
                upright = rails if i in (2,5,8) else posts
                upright.box('Marfil',x-.047,x+.047,y-.047,y+.047,h-.069,h+.821)
                posts.box('Cal',x-.068,x+.068,y-.068,y+.068,h+.555,h+.67)
        for i in (0,10):
            for side in (-1,1):
                x,y = xy(i,side*.615)
                h = 2.12-i*rise
                flight.box('Marfil',x-.119,x+.119,y-.119,y+.119,h-.12,h+.92)
                flight.box('Cal',x-.145,x+.145,y-.145,y+.145,h+.92,h+1.025)


def orb(p,x,y,h,r):
    for j in range(6):
        a,b = -pi/2+j*pi/6,-pi/2+(j+1)*pi/6
        def v(t,i):
            return (x+r*cos(t)*cos(i*tau/10), y+r*cos(t)*sin(i*tau/10), h+r*sin(t))
        for i in range(10):
            ring = [v(a,i),v(a,i+1),v(b,i+1),v(b,i)]
            p.face('Marfil',*(ring[1:] if j==0 else ring[:3] if j==5 else ring))


def pediments():
    for x,name in ((-9.135,'Oeste'),(9.135,'Este')):
        gable = Part(7,'Remate · '+name)
        fine = Part(7,'Near Volutas · '+name)
        half = [(2.04,13.44),(1.94,13.54),(1.62,13.57),(1.39,13.51),
                (1.15,13.55),(.9,13.73),(.68,14.04),(.51,14.19),(.3,14.27),(0,14.31)]
        profile = [(x+2.04,12.56)]+[(x+u,h) for u,h in half]
        profile += [(x-u,h) for u,h in reversed(half[:-1])]+[(x-2.04,12.56)]
        panel(gable,'Marfil',profile,-2.53,-2.05)
        for s in (-1,1):
            path = [(x+s*u,h) for u,h in half][::s]
            for a,b in zip(path,path[1:]):
                bar(fine,'Cal',a,b,.103,-2.64,-2.51)
            u = x+1.59*s
            ribbon(fine,'Piedra',arc(u,13.24,.154,16,tau),arc(u,13.24,.249,16,tau),-2.58,-2.52)
            panel(fine,'Cal',arc(u,13.24,.094,12,tau)[:-1],-2.63,-2.52)
        gable.box('Cal',x-.31,x+.31,-2.62,-2,14.19,14.37)
        gable.box('Piedra',x-.16,x+.16,-2.48,-2.14,14.37,14.52)
        orb(Part(7,'Bola · '+name),x,-2.31,14.72,.245)
        panel(fine,'Salvia',[(x-.96,12.81),(x+.96,12.81),(x+.96,13.25),
                            (x+.46,13.76),(x,13.9),(x-.46,13.76),(x-.96,13.25)],-2.546)
    crown = Part(7,'Corona semicircular')
    z = D['clockSpringM']
    panel(crown,'Crema',[(2.65,12.37)]+arc(0,z,2.65,32)+[(-2.65,12.37)],2.52,3.15)
    for j,(r,t,y) in enumerate(((2.47,2.65,2.215),(2.29,2.46,2.305),(2.17,2.285,2.39))):
        p = crown if not j else Part(7,'Mid Arquivolta '+str(j))
        ribbon(p,'Cal' if j!=1 else 'Marfil',arc(0,z,r,32),arc(0,z,t,32),y,2.52)
        for s in (-1,1):
            l,u = sorted((s*r,s*t))
            p.box('Cal',l,u,y,2.52,12.56,z)
    clock = Part(7,'Reloj de plaza')
    h = 14.035
    panel(clock,'Esfera',arc(0,h,1.19,40,tau)[:-1],2.285,2.53)
    ribbon(clock,'Marfil',arc(0,h,1.195,40,tau),arc(0,h,1.39,40,tau),2.205,2.52)
    dial = Part(7,'Mid Índices y manecillas')
    ribbon(dial,'Latón',arc(0,h,1.146,40,tau),arc(0,h,1.193,40,tau),2.234,2.29)

    def tick(i,r):
        return r*sin(i*tau/12),h+r*cos(i*tau/12)
    hands = Part(7,'Agujas')
    for i in range(12):
        bar(dial,'Marfil',tick(i,.825 if i%3==0 else .91),tick(i,1.065),
            .078 if i%3==0 else .045,2.238,2.286)
    bar(hands,'Cal',tick(10.17,-.126),tick(10.17,.646),.092,2.155,2.285)
    bar(hands,'Cal',tick(2,-.165),tick(2,.863),.061,2.111,2.285)
    panel(dial,'Latón',arc(0,h,.109,12,tau)[:-1],2.075,2.221)


def build():
    active()
    kit.active = active
    kit.TITLE = PLAN['title']
    kit.BLEND = ROOT / 'artes.blend'
    kit.GLB = ROOT / 'artes.glb'
    kit.LAT,kit.LON = PLAN['projection']['anchorLatLon']
    kit.ANGLE,kit.PALETTE = 0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'], PLAN['terrain']['credit'],
                           PLAN['terrain']['disclaimer'], PLAN['original']))
    kit.setup()
    scene = kit.bpy.context.scene
    for i,label in enumerate(LABELS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                v = area.spaces.active.region_3d
                v.view_location,v.view_distance = (0,0,7.45),41
                v.view_rotation = Euler((1.37,0,-atan2(S,C)+.12)).to_quaternion()
    foundation()
    envelope()
    gallery()
    stairs()
    pediments()
    for p in PARTS:
        assert p.faces and p.slots, p.name
        p.finish()
    scene['Survey'] = 'OSM w255532416 v5 | tres niveles | altura y detalles estimados'
    scene['BaseMetres'] = D['groundM']
    scene['Origin'] = f'{X}, {Z} | EGM2008 | X east | Y north | Z up'
    scene['Entrance'] = json.dumps(D['entrance'])
    assert all(c.objects for c in kit.COLS.values())
    kit.save_reopen()
    tris = list(kit.geometry())
    bounds,counts = [],[]
    for level in range(3):
        rows = [t for t in tris if t[3]<=level]
        pts = [p for tri,*_ in rows for p in tri]
        bounds.append([(min(axis),max(axis)) for axis in zip(*pts)])
        counts.append(len(rows))
        assert {row[1] for row in rows} == set(kit.GROUPS)
    print('Native triangles',counts)
    assert bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2][0]==0 and abs(bounds[0][2][1]-D['heightM'])<1e-5
    assert counts[0]<counts[1]<counts[2] and all(n<=m for n,m in zip(counts,(5500,11000,22800)))
    # Include edges spanning the concave returns. Allow float32 storage error only.
    outline = Polygon([(x-X,Z-z) for x,z in WAY]).buffer(.000005)
    for tri,*_ in tris:
        assert outline.covers(LineString([p[:2] for p in (*tri,tri[0])])),tri
    kit.export(tris)
    (a,b),(c,d),_ = bounds[0]
    print('PLACEMENT',json.dumps(dict(id='artes',x=X,z=Z,groundM=D['groundM'],heightM=D['heightM'],
          bounds=[round(v,4) for v in (X+a,Z-d,X+b,Z-c)],triangles=counts)))


if __name__ == '__main__':
    build()
