"""Basílica Don Bosco · C1. Offline build with .venv-blender/bin/python -B.
Plan © OpenStreetMap contributors ODbL 1.0. See basilica.plan.json for
DSM notices and assumptions. Original architectural details CC0 1.0.
"""
import json
from math import cos, sin, pi, dist, hypot
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    here = ROOT.parents[1]/'.cache/PAUSE'
    for marker in (here, Path(getenv('OPEN_PTY_PAUSE', here))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
import shapely as sh
from shapely import Polygon, LineString, constrained_delaunay_triangles

P = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
D = P['design']
E = D['entrance']
X, Z = P['base']
BASE = D['groundM']
FLOOR = round(E['landingM']-BASE, 4)
TOP = D['heightM']
FRONT = E['xz']
GALLERY, TOWER, SW, NE, NAVE, RIGHT, LEFT, APSE = D['roofM']
H = D['roofM']
NAMES = ('Cimientos y acceso', 'Galería blanca', 'Puerta de cedro',
         'Rosetón y hastial', 'Torre de ladrillo', 'Naves laterales', 'Crucero y ábside')
PALETTE = {
    'Gris': ('Concrete','887D70'), 'Basalto': ('Concrete','665D55'),
    'Sillar': ('Concrete','B5A58D'), 'Toba': ('Concrete','A69784'),
    'Alero': ('Concrete','746A5F'), 'Caliza': ('Concrete','D8C6AB'),
    'Miel': ('Concrete','CEAB80'), 'Arena': ('Concrete','E6D4B5'),
    'Marfil': ('Paint','F1E8D5'), 'Cal': ('Paint','FCF9F0'),
    'Ocre': ('Paint','BD744D'), 'Arcilla': ('Concrete','A4563E'),
    'Terracota': ('Concrete','B56141'), 'Ladrillo': ('Concrete','994F39'),
    'Umbría': ('Concrete','784D3B'), 'Sombra': ('Paint','473731'),
    'Celosía': ('Metal','302C29'), 'Pizarra': ('Metal','514B42'),
    'Verde': ('Paint','8F9A7C'), 'Junta': ('Metal','65735F'),
    'Zinc': ('Metal','B4B79C'), 'Cobre': ('Metal','966F4E'),
    'Latón': ('Metal','D1A362'), 'Nogal': ('Paint','613720'),
    'Cedro': ('Paint','995532'), 'Caoba': ('Paint','814026'),
    'Ébano': ('Paint','3F291F'), 'Humo': ('Glass','25262A'),
    'Azul': ('Glass','39444A'), 'Vidrio': ('Glass','536566'),
    'Índigo': ('Glass','303849'), 'Ámbar': ('Glass','9D683C')
}

# Station x goes to the right as seen from the street, y runs into the nave.
main = P['features'][P['baseFeature']]
ux, uz = [(b-a)/dist(main['p'][19], main['p'][18])
          for a,b in zip(FRONT, main['p'][18])]


def station(q):
    a,b = (v-o for v,o in zip(q, FRONT))
    return a*ux+b*uz, a*uz-b*ux


def local(x,y,z):
    return FRONT[0]-X+ux*x+uz*y, Z-FRONT[1]-uz*x+ux*y, z


def ring(key):
    return [station(q) for q in P['features'][key]['p'][:-1]]


site = ring(P['baseFeature'])
lot = Polygon(site)
assert lot.symmetric_difference(sh.union_all([Polygon(ring(k)) for k in H])).area < 1e-7
CX, DOOR = station([o+E['doorDepthM']*v for o,v in zip(FRONT,E['inwardXZ'])])
PARTY = LineString(site[21:23])


def loop(q):
    return zip(q, q[1:]+q[:1])


def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def ccw(q):
    return q if sh.is_ccw(sh.LinearRing(q)) else q[::-1]


def const(x):
    return lambda p: x


def level(h,p):
    return h(p) if callable(h) else h


class Piece(kit.Part):
    """Coordinates in a right-handed bay frame. Negative depth projects out."""
    def __init__(self, group, name, frame=None):
        super().__init__(group,name)
        self.a, self.u = frame or ((0,0),(1,0))

    def xy(self,x,y):
        a,b = self.a
        u,v = self.u
        return a+u*x-v*y, b+v*x+u*y

    def face(self,m,*pts):
        super().face(m,*(local(*self.xy(x,y),z) for x,y,z in pts))

    def plate(self,m,poly,y,back=False):
        # Cut arches and glazing out of the actual masonry faces.
        for tri in constrained_delaunay_triangles(poly).geoms:
            q = ccw(list(tri.exterior.coords)[:-1])
            self.face(m,*[(x,y,z) for x,z in (q[::-1] if back else q)])

    def edge(self,m,path,y,k):
        for (x,z),(u,w) in zip(path,path[1:]):
            self.face(m,(u,y,w),(x,y,z),(x,k,z),(u,k,w))

    def slab(self,m,q,y,k,back=True,side=None):
        q = ccw(q)
        self.plate(m,Polygon(q),y)
        self.edge(side or m,q+[q[0]],y,k)
        if back:
            self.plate(m,Polygon(q),k,True)

    def panel(self,m,l,r,y,b,h):
        self.face(m,(l,y,b),(r,y,b),(r,y,h),(l,y,h))

    def cap(self,m,poly,h,down=False):
        for t in constrained_delaunay_triangles(poly).geoms:
            q = ccw(list(t.exterior.coords)[:-1])
            self.face(m,*[(*v,level(h,v)) for v in (q[::-1] if down else q)])

    def trim(self,m,l,r,y,k,b,h,caps='bt'):
        # Attached rails and plinths have no buried back or mating faces.
        self.panel(m,l,r,y,b,h)
        self.face(m,(l,k,b),(l,y,b),(l,y,h),(l,k,h))
        self.face(m,(r,y,b),(r,k,b),(r,k,h),(r,y,h))
        if 'b' in caps:
            self.face(m,(l,k,b),(r,k,b),(r,y,b),(l,y,b))
        if 't' in caps:
            self.face(m,(l,y,h),(r,y,h),(r,k,h),(l,k,h))

    def jamb(self,m,q,y,k,glass):
        self.edge(m,q[::-1]+[q[-1]],y,k)
        self.plate(glass,Polygon(q),k)


def layers(g,name,a=None,b=None):
    frame = None if a is None else (a,tuple((v-u)/dist(a,b) for u,v in zip(a,b)))
    return [Piece(g,s+name,frame) for s in ('','Mid ','Near ')]


def done(*parts):
    for o in parts:
        if o.faces:
            o.finish()


def surround(o,m,a,b,y,k,inner=None,outer=None):
    # Both profiles run counterclockwise, from right spring to left spring.
    for i in range(1,len(a)):
        o.face(m if isinstance(m,str) else m[i%len(m)],
               *[(x,y,z) for x,z in (a[i-1],b[i-1],b[i],a[i])])
    if inner:
        o.edge(inner,a[::-1],y,k)
    if outer:
        o.edge(outer,b,y,k)


def arc(x,h,r,n=8,rise=None,angle=pi):
    return [(x+r*cos(i*angle/n),h+(rise or r)*sin(i*angle/n)) for i in range(n+1)]


def opening(x,b,h,r,n=8,rise=None):
    return [(x+r,b),*arc(x,h,r,n,rise),(x-r,b)]


def mould(o,m,x,b,h,r,w,y,k,n=8,side='Sillar',outer=True):
    surround(o,m,opening(x,b,h,r,n),opening(x,b,h,r+w,n),y,k,side,side if outer else None)


def circle(x,h,r,n=24):
    return arc(x,h,r,n,angle=2*pi)[:-1]


def donut(o,m,x,h,r,w,y,k,n=24,inner='Toba',outer='Caliza'):
    inside,outside = inner,outer
    inner,outer = [circle(x,h,t,n) for t in (r,r+w)]
    surround(o,m,inner+[inner[0]],outer+[outer[0]],y,k,inside,outside)


def beam(o,m,a,b,w,y,k):
    u,v = [(s-t)*w/(2*dist(a,b)) for s,t in zip(b,a)]
    o.slab(m,[(x+v*i,z-u*i) for (x,z),i in ((a,1),(b,1),(b,-1),(a,-1))],y,k,False)


def column(o,m,x,y,profile,n=8):
    for (b,r),(h,s) in zip(profile,profile[1:]):
        for i in range(n):
            a,t = [2*pi*j/n for j in (i,i+1)]
            o.face(m,*[(x+q*cos(v),y+q*sin(v),z)
                       for v,q,z in ((a,r,b),(t,r,b),(t,s,h),(a,s,h))])


def wall(o,m,a,b,bot,top):
    o.face(m,(*a,level(bot,a)),(*b,level(bot,b)),(*b,level(top,b)),(*a,level(top,a)))


def offset(d):
    # The outer mitres retain every mapped turn. Node 19 lies on a straight.
    def shift(i):
        a,b = site[i],site[(i+1)%len(site)]
        t = (.102 if i==21 and d<.102 else d)/dist(a,b)
        return (b[1]-a[1])*t,(a[0]-b[0])*t
    out = []
    for i,(x,y) in enumerate(site):
        a,b = shift(i-1),shift(i)
        p,q = [v[0]/dist((0,0),v)**2 for v in (a,b)]
        r,s = [v[1]/dist((0,0),v)**2 for v in (a,b)]
        det = p*s-q*r
        dx,dy = ((s-r)/det,(p-q)/det) if abs(det)>1e-6 else b
        out.append((x+dx,y+dy))
    return out


foot = offset(.02)
skin = dict(zip(site,offset(.42)))
rim = dict(zip(site,offset(.085)))


def undercroft(a,b,index):
    # Thin stone courses and grilles where the slope reveals the plinth.
    # Leave a full-centimetre margin before quantisation on the mid tier.
    o,m,n = layers(1,'Basamento posterior · tramo '+str(index),a,b)
    w = dist(a,b)
    m.panel('Toba',.13,w-.13,-.01,3.27,3.47)
    count = max(1,int(w/3.15))
    for i in range(count):
        x = (i+.5)*w/count
        l,r = x-.392,x+.392
        n.trim('Basalto',l-.085,r+.085,-.008,.013,2.35,2.888)
        n.panel('Celosía',l,r,-.011,2.416,2.83)
        n.trim('Sillar',l-.159,r+.159,-.012,.011,2.92,3.036)
        for j in range(4):
            s = l+.112+j*.185
            n.panel('Gris',s,s+.047,-.015,2.416,2.83)
    done(o,m,n)


def foundation():
    o,m,n = layers(1,'Zócalo continuo · acceso n13663758892')
    o.cap('Basalto',Polygon(foot),0,True)
    # A gently lifted right-hand end keeps the gallery floor above the high corner.
    def deck(p):
        return FLOOR+max(0,p[0]-7)*.015
    line = [(x,.02) for x in (-1.35,0,1.35)]
    run = E['rampLengthM']/E['doorDepthM']
    end = [(x+CX*run,DOOR*run) for x,y in line]
    h = [round(row[2]-BASE+.018,2) for row in P['terrain']['apronXZHeightM'][:3]]
    outline = ccw(foot[:19]+line[::-1]+foot[20:])
    for a,b in loop(outline):
        if min(a[1],b[1])>30:
            undercroft(a,b,foot.index(b))
        if a in line and b in line:
            continue
        if a[0]<7<b[0]:
            t = mix(a,b,(7-a[0])/(b[0]-a[0]))
            wall(o,'Gris',a,t,0,deck)
            wall(o,'Gris',t,b,0,deck)
        else:
            wall(o,'Gris',a,b,0,deck)
    # Clip the deck along the change of crossfall, leaving a continuous
    # foundation below the sloped threshold and the level door reveal.
    floor = Polygon(foot[:19]+[line[-1],*end[::-1],line[0]]+foot[20:])
    for l,r in ((-25,7),(7,25)):
        o.cap('Caliza',floor.intersection(sh.box(l,-1,r,60)),deck)
    for i in range(2):
        a,b = line[i:i+2]
        c,d = end[i:i+2]
        o.face('Gris',(*a,0),(*b,0),(*b,h[i+1]),(*a,h[i]))
        q = [(*a,h[i]),(*b,h[i+1]),(*d,FLOOR),(*c,FLOOR)]
        o.face('Arena',q[0],q[1],q[2+i])
        o.face('Arena',q[i],q[2],q[3])
    for i in (0,2):
        v = [(*line[i],h[i]),(*end[i],FLOOR),(*line[i],FLOOR)]
        o.face('Toba',*(v if i==0 else v[::-1]))
    done(o,m,n)


# Each roof is bounded by the same shared nodes as its neighbours. Exterior
# edges alone carry a projecting fascia, set inside the surveyed outline.
parts = {key: ccw(ring(key)) for key in H}
joints = {(a,b): k for k,q in parts.items() for a,b in loop(q)}
eave = {LEFT:15.55, RIGHT:15.7, APSE:14.85}
titles = {LEFT:'Crucero SO', RIGHT:'Crucero NE', APSE:'Cabecera',
          NAVE:'Nave mayor', SW:'Nave SO', NE:'Nave NE'}


def height(key,p):
    x,y = p
    if key==NAVE:
        return H[key]-.32*abs(x-CX)
    if key in eave:
        return eave[key]
    a,b = ring(GALLERY)[5 if key==SW else 8]
    direction = int(P['features'][key]['t']['roof:direction'])*pi/180
    u,v = sin(direction),-cos(direction)
    return H[key]-.32*((x-a)*(u*ux+v*uz)+(y-b)*(u*uz-v*ux))


def flashing(o,m,a,b,c,d,h,rise):
    # Parallel folded roof edges, with the upper edge towards the ridge.
    o.face(m,(*a,h(a)),(*b,h(b)),(*d,h(d)+rise),(*c,h(c)+rise))


def shell(key):
    g = 7 if key in eave else 6
    o,m,n = layers(g,titles[key]+' · cubierta '+key)
    q = parts[key]
    border = [skin.get(p,p) for p in q]
    roof = Polygon(border)
    high = lambda p: height(key,p)
    low = lambda p: high(p)-.27
    if key in eave:
        center = tuple(roof.centroid.coords[0])
        for a,b in loop(border):
            o.face('Verde',(*a,high(a)),(*b,high(b)),(*center,H[key]))
            # Raised hip folds sweep from every corner to the common apex.
            for p,t in ((a,b),(b,a)):
                u = mix(p,t,.075/dist(p,t))
                tri = [(*p,high(p)+.09),(*u,high(u)),(*center,H[key]+.09)]
                m.face('Junta',*(tri if p==a else tri[::-1]))
            for j in range(1,int(dist(a,b)/.85)+1):
                x = mix(a,b,j/(int(dist(a,b)/.85)+1))
                y = mix(x,b,.047/dist(x,b))
                n.face('Junta',(*x,high(x)+.022),(*y,high(y)+.022),(*center,H[key]+.022))
    elif key==NAVE:
        for l,r in ((-12,CX),(CX,12)):
            o.cap('Verde',roof.intersection(sh.box(l,0,r,55)),high)
        m.box('Junta',CX-.19,CX+.19,4.25,45.99,21.23,21.39)
        for j in range(1,43):
            y = 4.24+j*.96
            segment = roof.intersection(LineString([(-15,y),(15,y)]))
            a,b = segment.coords[0],segment.coords[-1]
            for l,r in ((a[0],CX),(CX,b[0])):
                n.face('Junta',*[(s,t,high((s,t))+.023)
                                for s,t in ((l,y),(r,y),(r,y+.047),(l,y+.047))])
    else:
        o.cap('Verde',roof,high)
        # Folded seams parallel to the tagged fall line.
        for j in range(31):
            y = 5.4+j*.88
            seg = LineString([(-20,y+5.25),(20,y-5.25)]).intersection(roof)
            if seg.length<.2:
                continue
            a,b = seg.coords[0],seg.coords[-1]
            c,d = [(x,t+.054) for x,t in (a,b)]
            flashing(n,'Junta',a,b,c,d,lambda p: high(p)+.024,0)
    for i,(p,r) in enumerate(loop(q)):
        other = joints.get((r,p))
        a,b = skin.get(p,p),skin.get(r,r)
        if other and other!=GALLERY:
            if other==NAVE or (other in eave and key in (SW,NE)):
                continue
            bot = lambda t: height(other,t)
        else:
            bot = const(FLOOR)
        exposed = other is None
        if not exposed:
            # Close the fascia above shared walls too, splitting at the ridge.
            edge = [a,b]
            if key==NAVE and min(a[0],b[0])<CX<max(a[0],b[0]):
                edge.insert(1,mix(a,b,(CX-a[0])/(b[0]-a[0])))
            for l,r0 in zip(edge,edge[1:]):
                wall(o,'Alero',l,r0,low,high)
        if exposed:
            c,d = rim[p],rim[r]
            wall(o,'Alero',c,d,low,high)
            # A flush soffit meets the recessed masonry.
            o.face('Toba',(*a,low(a)),(*b,low(b)),(*d,low(d)),(*c,low(c)))
            o.face('Verde',(*c,high(c)),(*d,high(d)),(*b,high(b)),(*a,high(a)))
            m.face('Zinc',(*c,low(c)+.04),(*d,low(d)+.04),
                   (*mix(d,b,.32),high(mix(d,b,.32))+.04),
                   (*mix(c,a,.32),high(mix(c,a,.32))+.04))
        span = dist(a,b)
        if key==NAVE and other==GALLERY and span>14:
            facade(a,b)
            continue
        if key==NAVE and min(a[0],b[0])<CX<max(a[0],b[0]):
            j = mix(a,b,(CX-a[0])/(b[0]-a[0]))
            wall(o,'Arena',a,j,bot,low)
            wall(o,'Arena',j,b,bot,low)
        elif key==NAVE and other in (SW,NE):
            bays(g,titles[key]+str(i),a,b,bot,low,'alto',7)
        elif key in (SW,NE) and exposed and span>20:
            bays(g,titles[key]+str(i),a,b,bot,low,'bajo',6)
        elif key in (SW,NE) and other==GALLERY:
            bays(g,titles[key]+str(i),a,b,bot,low,'frente',3)
        elif key in eave and exposed and span>2.5:
            bays(g,titles[key]+str(i),a,b,bot,low,
                 'ábside' if key==APSE else 'brazo',3 if span>5.85 else 1)
        else:
            wall(o,'Arena',a,b,bot,low)
    done(o,m,n)


def bays(g,name,a,b,bot,top,style,count):
    o,m,n = layers(g,name+' · vanos',a,b)
    w = dist(a,b)
    wallface = Polygon([(0,bot(a)),(w,bot(b)),(w,top(b)),(0,top(a))])
    high = style=='alto'
    front = style=='frente'
    aisle = style=='bajo'
    back = style=='ábside'
    margin = .52 if not front else .23
    pitch = (w-2*margin)/count
    base = max(bot(a),bot(b))
    sill = {'alto':base+.47,'frente':9.13,'brazo':6.4,'ábside':7.35,'bajo':5.68}[style]
    r = min(pitch*.29,.42 if front else .61 if high else 1.02 if aisle else .83)
    # Vary the spring line across the cut corners of the transept.
    for i in range(count):
        x = margin+(i+.5)*pitch
        crown = top(mix(a,b,x/w))-(.65 if high else 1.12 if aisle else 1.55)
        if not (front or high or aisle) and count==3 and i!=1:
            crown -= 1.56 if back else 1.12
        h = crown-r
        assert h>sill,(name,h,sill)
        cut = opening(x,sill,h,r,6)
        hole = Polygon(cut)
        assert wallface.contains(hole)
        wallface = wallface.difference(hole)
        o.jamb('Umbría' if high else 'Toba',cut,0,.24,'Humo' if front or high else 'Azul')
        mould(n if high or front else m,'Miel' if high else 'Terracota',x,sill,h,r,.13,-.085,0,6,outer=high or front)
        m.trim('Caliza',x-r-.19,x+r+.19,-.18,0,sill-.14,sill)
        if not high and not front:
            # Recessed paired lights and a radial fan under the arched hood.
            n.trim('Caliza',x-.052,x+.052,.048,.241,sill,h+r-.03,'t')
            n.trim('Sillar',x-r+.01,x+r-.01,.06,.227,h-.07,h+.045)
            for j in range(1,5):
                t = sill+(h-sill)*j/5
                n.panel('Cobre',x-r,x+r,.176,t-.027,t+.027)
            for angle in (pi/3,2*pi/3):
                beam(n,'Miel',(x+.14*cos(angle),h+.14*sin(angle)),(x+r*cos(angle),h+r*sin(angle)),.067,.085,.19)
            mould(n,'Caliza',x,sill,h,r+.13,.12,-.145,-.085,6)
            n.trim('Arena',x-.13,x+.13,-.193,-.075,crown+.045,crown+.34)
            if aisle or count==1:
                n.trim('Sillar',x-r-.22,x+r+.22,-.13,.01,4.17,4.35)
                for j in range(-2,3):
                    l = x+j*.24
                    n.panel('Ladrillo',l-.072,l+.072,-.025,4.56,5.06)
        else:
            n.panel('Latón',x-.036,x+.036,.094,sill,h+r-.06)
            n.panel('Toba',x-r,x+r,.12,h-.06,h+.04)
        if i and (aisle or high):
            u = x-pitch/2
            roof = top(mix(a,b,u/w))
            z = bot(mix(a,b,u/w))
            m.trim('Caliza',u-.19,u+.19,-.195,.01,z,roof-.27,'t')
            if aisle:
                # Stepped battered buttress with a chamfered weathering course.
                n.trim('Sillar',u-.35,u+.35,-.345,.01,z,5.11,'t')
                n.trim('Miel',u-.29,u+.29,-.31,-.18,5.11,7.55,'t')
                n.slab('Arena',[(u-.25,7.536),(u+.25,7.536),(u+.25,7.8),(u-.25,7.8)],-.33,-.195,False)
                n.trim('Caliza',u-.29,u+.29,-.27,.01,roof-.46,roof-.16)
    o.plate('Marfil' if high or front else 'Arena' if back else 'Caliza',wallface,0)
    if not high and not front:
        m.trim('Sillar',.13,w-.13,-.11,.01,3.69,4.11)
    elif high:
        z = min(top(a),top(b))-.25
        n.trim('Miel',.12,w-.12,-.18,.01,z,z+.13)
    if front:
        x = w/2
        m.trim('Nogal',x-.86,x+.86,-.105,.01,3.6,6.55,'')
        n.box('Miel',x-1,x+1,-.17,.01,6.538,6.74)
        for j in range(7):
            v = x-.72+.24*j
            n.panel('Cedro',v-.09,v+.09,-.123,3.87,6.39)
    done(o,m,n)


def facade(a,b):
    # Work in the slightly skewed frame of the mapped nave frontage.
    w = dist(a,b)
    x = CX-a[0]
    o,m,n = layers(4,'Hastial · trece calles de barro',a,b)
    peak = H[NAVE]
    e = peak-.32*w/2
    panel = Polygon([(0,FLOOR),(w,FLOOR),(w,height(NAVE,b)-.27),
                     (x,peak-.27),(0,height(NAVE,a)-.27)])
    z = 14.51
    rose = circle(x,z,1.76,36)
    panel = panel.difference(Polygon(rose))
    o.jamb('Sombra',rose,0,.33,'Humo')
    door = opening(x,FLOOR,7.19,1.74,16)
    panel = panel.difference(Polygon(door))
    depth = DOOR-mix(a,b,x/w)[1]+.007
    o.edge('Ébano',door[::-1],0,depth)
    o.plate('Nogal',Polygon(door),depth)
    for j in range(-6,7):
        u = x+j*1.207
        h = 19.87-.38*abs(j)
        btm = 8.84 if abs(j)>=3 else 10.46 if abs(j)==2 else 16.75
        q = opening(u,btm,h,.457,8)
        assert panel.contains(Polygon(q))
        panel = panel.difference(Polygon(q))
        o.jamb('Umbría',q,0,.207,('Terracota','Arcilla','Ladrillo','Arcilla')[j%4])
        mould(n,'Arena',u,btm,h,.457,.092,-.086,0)
        n.trim('Miel',u-.51,u+.51,-.134,.19,btm+.01,btm+.14)
        for s in (-1,1):
            n.panel('Ocre',u+s*.386-.024,u+s*.386+.024,.17,btm+.14,h)
        for i in range(1,round((h-btm)/.64)):
            l = btm+i*.64
            n.panel('Umbría',u-.452,u+.452,.186,l,l+.023)
    o.plate('Caliza',panel,0)
    for i in (0,w-.77):
        o.box('Sillar',i,i+.77,-.26,.002,8.35,e-.4)
        m.box('Arena',i-.047,i+.817,-.31,.01,e-.84,e-.47)
        for j in range(8):
            t = 9.01+j*1.05
            n.box('Toba' if j%3 else 'Caliza',i+.045,i+.725,-.293,-.25,t,t+.88)
    profile = [(0,e),(x,peak),(w,e)]
    for i in range(2):
        p,q = profile[i:i+2]
        beam(o,'Sillar',p,q,.64,-.42-i*.014,.02)
        for j,(col,off,th) in enumerate((('Alero',.25,.13),('Arena',-.14,.14),('Miel',-.42,.105))):
            beam(m,col,(p[0],p[1]+off),(q[0],q[1]+off),th,-.54-i*.013,-.22)
    # Plain architectural cross on a short square stone socket.
    o.box('Caliza',x-.34,x+.34,-.36,.18,21.24,21.634)
    cross = [(-.085,0),(.085,0),(.085,1.1),(.63,1.1),(.63,1.26),(.085,1.26),
             (.085,1.85),(-.085,1.85),(-.085,1.26),(-.63,1.26),(-.63,1.1),(-.085,1.1)]
    o.slab('Pizarra',[(x+i,21.62+j) for i,j in cross],-.22,-.047)
    done(o,m,n)
    o,m,n = layers(4,'Rosa · doce lóbulos y anillos',a,b)
    donut(o,'Marfil',x,z,1.76,.23,-.26,0,36)
    donut(m,['Arena','Miel','Caliza'],x,z,1.99,.195,-.177,0,36,None)
    donut(m,'Arena',x,z,.284,.129,-.09,.18,24)
    donut(n,'Latón',x,z,1.67,.09,-.143,.01,36,outer=None)
    n.plate('Ámbar',Polygon(circle(x,z,.28,18)),.15)
    # Twelve hollow lancets with curved shoulders, cast in relief over dark glass.
    for i in range(12):
        t = i*pi/6
        def petal(width,length):
            return [(x+(1.035+length*cos(j*pi/6))*cos(t)-width*sin(j*pi/6)*sin(t),
                     z+(1.035+length*cos(j*pi/6))*sin(t)+width*sin(j*pi/6)*cos(t))
                    for j in range(12)]
        q,r = petal(.143,.548),petal(.207,.635)
        surround(m,'Caliza',q+[q[0]],r+[r[0]],-.02,.14,'Toba',None)
        n.plate(('Azul','Índigo','Humo')[i%3],Polygon(q),.23)
        v = t+pi/12
        beam(n,'Cobre',(x+.41*cos(v),z+.41*sin(v)),(x+1.67*cos(v),z+1.67*sin(v)),.043,.165,.26)
    done(o,m,n)


def portal():
    o,m,n = layers(3,'Puerta mayor · archivoltas')
    x = CX
    spring = 7.19
    for i,(r,w,y,c) in enumerate(((1.74,.18,4.02,'Miel'),(1.92,.14,3.88,'Arena'),
                                 (2.06,.22,3.76,'Caliza'),(2.28,.17,3.58,'Arena'),
                                 (2.45,.14,3.48,'Miel'))):
        mould(o if i==0 else m,c,x,FLOOR,spring,r,w,y,4.19 if i==0 else (4.02,3.88,3.76,3.58)[i-1],16,'Toba',i==4)
    for s in (-1,1):
        u = x+s*2.78
        column(m,'Marfil',u,3.78,[(3.94,.235),(4.16,.184),(6.91,.178),(7.21,.265)],12)
        o.box('Sillar',u-.295,u+.295,3.41,4.129,FLOOR-.016,3.94)
        m.box('Caliza',u-.32,u+.32,3.365,4.17,7.21,7.48)
    done(o,m,n)
    o,m,n = layers(3,'Doble hoja · casetones en rombo')
    # Door plane runs just behind the nominal threshold. Relief starts above
    # the toe board to keep the approach clear at walker height.
    cap = arc(x,spring,1.67,16)
    o.plate('Ébano',Polygon(cap),4.385)
    m.box('Cedro',x-1.73,x+1.73,4.30,4.399,6.99,7.19)
    for j in range(1,12):
        t = j*pi/12
        beam(n,'Cobre',(x+.233*cos(t),spring+.233*sin(t)),(x+1.64*cos(t),spring+1.64*sin(t)),.05,4.31,4.375)
    for i in range(2):
        c = x+1.71*(i-.5)
        m.panel('Caoba',c-.806,c+.806,4.387,3.73,6.99)
        for s in (-1,1):
            m.box('Cedro',c+s*.745-.064,c+s*.745+.064,4.325,4.392,3.73,6.997)
        for j in range(4):
            z = 3.91+j*.962
            m.trim('Nogal',c-.69,c+.69,4.311,4.389,z,z+.092)
            if j==3:
                continue
            for s in (-1,1):
                u,v = c+s*.337,z+.53
                diamond = [(u+.31,v),(u,v+.412),(u-.31,v),(u,v-.412)]
                for l,r in loop(diamond):
                    n.face('Cedro' if l[1]>=v else 'Nogal',
                           (l[0],4.374,l[1]),(r[0],4.374,r[1]),(u,4.272,v))
        j = c+(.57 if not i else -.57)
        n.box('Latón',j-.036,j+.036,4.206,4.32,4.65,5.27)
    done(o,m,n)
    o,m,n = layers(3,'Pórtico · frontón a dos aguas')
    # The paired arch rings carry an open, vaulted passage below the pediment.
    q = [(x+3.25,7.52),(x+3.25,9.72),(x,11.63),(x-3.25,9.72),(x-3.25,7.52)]
    q += arc(x,7.52,2.42,18)[::-1]
    o.slab('Arena',q,.449,3.465,True,'Miel')
    for j in range(3):
        r = 2.42+j*.157
        surround((m,m,n)[j],('Caliza','Marfil','Miel')[j],arc(x,7.52,r,18),
                 arc(x,7.52,r+.157,18),.32-j*.109,.449 if j==0 else .32-(j-1)*.109,'Toba','Toba' if j==2 else None)
    # A recessed triangular tympanum with sloped, double stone coping.
    m.slab('Sillar',[(x-2.28,10.22),(x+2.28,10.22),(x,11.515)],.354,.451,False)
    n.slab('Caliza',[(x-1.81,10.32),(x+1.81,10.32),(x,11.337)],.297,.358,False)
    outline = [(x-3.46,9.72),(x,11.774),(x+3.46,9.72)]
    o.slab('Toba',outline+[(u,v-.17) for u,v in outline[::-1]],.154,4.171,True,'Junta')
    for s in (-1,1):
        a,b = (x+s*3.46,9.72),(x,11.774)
        # True roof planes and soffits span the entire porch.

        beam(m,'Marfil',a,b,.137,.076,.172)
        u = x+s*2.91
        o.box('Caliza',u-.333,u+.333,.327,3.463,7.26,7.533)
        for y in (.752,2.76):
            o.box('Sillar',u-.307,u+.307,y-.293,y+.293,FLOOR-.013,4.11)
            column(o,'Marfil',u,y,[(4.11,.227),(7.26,.21)],8)
            column(n,'Miel',u,y,[(4.11,.289),(4.21,.289),(4.26,.236)],12)
            column(n,'Arena',u,y,[(6.81,.215),(6.9,.263),(7.04,.263),(7.13,.216)],12)
    done(o,m,n)


def gallery():
    for i,(l,r) in enumerate(((-13.97,CX-3.235),(CX+3.235,13.767))):
        o,m,n = layers(2,('Pórtico SO','Pórtico NE')[i])
        step = (r-l-.48)/3
        q = [(l,7.02)]
        for j in range(4):
            x = l+.24+j*step
            o.box('Cal',x-.183,x+.183,.296,.778,4.03,6.86)
            o.box('Caliza',x-.238,x+.238,.211,.86,3.58,4.039)
            o.box('Marfil',x-.231,x+.231,.187,.86,6.85,7.032)
            m.box('Cal',x-.223,x+.223,.25,.813,4.025,4.17)
            n.box('Arena',x-.206,x+.206,.257,.839,6.661,6.792)
            if j==3:
                break
            u = x+step/2
            radius = step/2-.214
            q += arc(u,7.02,radius,10,.647)[::-1]
            surround(m,'Marfil',arc(u,7.02,radius,10,.647),
                     arc(u,7.02,radius+.121,10,.792),.129,.216,'Caliza','Cal')
            for v in (.955,2.28,3.56):
                n.box('Miel',x+.047,x+step-.047,v,v+.124,7.796,7.945)
        q.extend([(r,7.02),(r,7.95),(l,7.95)])
        o.plate('Cal',Polygon(q),.216)
        o.plate('Arena',Polygon(q),.863,True)
        # The slab itself provides the top of the arched spandrel.
        o.edge('Arena',q[-1:]+q[:-1],.216,.863)
        # Flat walk roof returns to the three exact rear edges of each wing.
        A,B,C,J = ring(GALLERY)[5:9]
        outline = ([(l,.22),(r,.22),(r,B[1]),B,A,skin[site[23]]] if not i else
                   [(l,.22),(r,.22),(r,5.29),skin[site[17]],J,C,(l,C[1])])
        if not i:
            outline.append((l,5.31))
        outline = ccw(outline)
        o.cap('Miel',Polygon(outline),7.95,True)
        o.cap('Sillar',Polygon(outline),8.24)
        for a,b in loop(outline):
            if min(a[1],b[1])<4:
                wall(o,'Marfil',a,b,7.95,8.24)
        o.trim('Cal',l,r,.19,.455,8.24,8.8,'t')
        o.face('Marfil',(r,.455,8.24),(l,.455,8.24),(l,.455,8.8),(r,.455,8.8))
        m.box('Sillar',l-.019,r+.019,.11,.53,8.68,8.761)
        m.box('Marfil',l-.026,r+.026,.081,.55,7.931,8.067)
        n.box('Caliza',l+.04,r-.04,.174,.224,8.22,8.287)
        if not i:
            # The mapped aisle, portico and tower meet on shared edges.
            # Return the plaster to the aisle behind the first pier.
            o.box('Marfil',l+.058,l+.266,.809,5.852,3.6,7.95)
        else:
            o.box('Cal',r-.27,r-.011,.447,5.276,8.22,8.784)
            # Return arch across the exposed end of the gallery.
            q = [(.849,7.048),*arc(3.045,7.048,1.96,10,.65)[::-1],(5.27,7.048),(5.27,7.962),(.849,7.962)]
            side = Piece(2,'Arco de retorno',((r-.018,0),(0,1)))
            side.slab('Cal',q,0,.364,True,'Arena')
            side.box('Marfil',4.99,5.281,-.009,.374,3.6,7.035)
            done(side)
        done(o,m,n)


def tower():
    plan = parts[TOWER]
    polygon = Polygon(plan)
    def inset(d):
        return ccw(list(polygon.buffer(-d,join_style='mitre').exterior.coords)[:-1])
    o,m,n = layers(5,'Campanario · cornisas de remate')
    # Continuous stepped profiles around the actual quadrilateral. Each
    # change of width produces a soffit or an exposed drip course.
    def stack(profile):
        for (z,d,col),(h,t,_) in zip(profile,profile[1:]):
            a,b = inset(d),inset(t)
            for i in range(len(a)):
                o.face(col,(*a[i-1],z),(*a[i],z),(*b[i],h),(*b[i-1],h))
    stack([(3.6,.136,'Caliza'),(4.06,.136,'Marfil'),(4.18,.236,'Cal'),
           (4.35,.236,'Marfil'),(4.35,.32,None)])
    stack([(7.91,.32,'Marfil'),(7.91,.18,'Cal'),(8.22,.18,'Caliza'),
           (8.45,.338,'Sillar'),(8.55,.338,None)])
    stack([(25.46,.338,'Toba'),(25.46,.193,'Sillar'),(25.74,.193,'Caliza'),
           (25.93,.303,'Alero'),(26.12,.303,None)])
    stack([(31.51,.303,'Sillar'),(31.66,.222,'Toba'),(31.84,.222,'Pizarra'),
           (31.84,.118,'Celosía'),(32.03,.118,'Sillar'),(32.03,.272,'Sillar'),
           (32.36,.272,'Alero'),(32.55,.102,'Pizarra'),(32.79,.102,'Celosía'),
           (32.79,.188,'Pizarra'),(TOP,.188,None)])
    o.cap('Pizarra',Polygon(inset(.188)),TOP)
    done(o,m,n)
    for i,(a,b) in enumerate(loop(inset(.32))):
        w = dist(a,b)
        o,m,n = layers(5,'Campanario · basamento '+str(i),a,b)
        q = sh.box(0,4.35,w,7.91)
        if max(a[1],b[1])<1:
            x = w/2
            hole = [(x-.375,5.63),(x+.375,5.63),(x+.375,6.215),(x-.375,6.215)]
            q = q.difference(Polygon(hole))
            o.jamb('Sillar',hole,0,.18,'Celosía')
            for j in range(3):
                n.box('Pizarra',x-.369,x+.369,.043,.169,5.69+j*.17,5.766+j*.17)
            m.trim('Caliza',x-.446,x+.446,-.1,0,5.51,5.63)
        o.plate('Cal',q,0)
        done(o,m,n)
    for i,(a,b) in enumerate(loop(inset(.338))):
        w = dist(a,b)
        o,m,n = layers(5,'Campanario · machones '+str(i),a,b)
        panel = sh.box(0,8.55,w,25.46)
        pitch = (w-1.04)/3
        for j in range(3):
            x = .52+pitch*(j+.5)
            r = pitch*.36
            strip = [(x-r,8.92),(x+r,8.92),(x+r,25.12),(x-r,25.12)]
            panel = panel.difference(Polygon(strip))
            o.jamb('Umbría',strip,0,.181,('Arcilla','Terracota','Ladrillo')[(i+j)%3])
            # Staggered alabaster vent hoods rise in a different rhythm on each face.
            for k in range(5):
                z = 9.38+k*2.957+((j+2*i)%3)*.54
                c = .175
                m.trim('Marfil',x-c,x+c,.108,.181,z,z+.86)
                n.panel('Sombra',x-.101,x+.101,.096,z+.121,z+.746)
                n.trim('Cal',x-.205,x+.205,.063,.118,z-.022,z+.128)
                for off in (.29,.51):
                    n.panel('Caliza',x-.104,x+.104,.084,z+off,z+off+.044)
        o.plate('Toba',panel,0)
        for x in (.27,w-.27):
            m.trim('Sillar',x-.234,x+.234,-.102,.001,8.57,25.44)
            for k in range(11):
                z = 8.72+1.51*k
                n.panel(('Toba','Sillar','Caliza','Sillar')[(i+k)%4],x-.229,x+.229,-.122,z,z+1.43)
        done(o,m,n)
    for i,(a,b) in enumerate(loop(inset(.303))):
        w = dist(a,b)
        o,m,n = layers(5,'Campanario · trífora '+str(i),a,b)
        panel = sh.box(0,26.12,w,31.51)
        pitch = (w-.75)/3
        for j in range(3):
            x = .375+pitch*(j+.5)
            r = pitch*.383
            q = opening(x,26.76,30.12,r,8)
            panel = panel.difference(Polygon(q))
            o.jamb('Umbría',q,0,.357,'Celosía')
            mould(n,'Caliza',x,26.76,30.12,r,.116,-.078,0)
            n.trim('Arena',x-r-.13,x+r+.13,-.128,0,26.61,26.76)
            for k in range(11):
                z = 26.873+.304*k
                # Angled folded louvres, open below, above a deep shadow well.
                l,u = x-r+.012,x+r-.012
                n.face('Pizarra',(l,.071,z),(u,.071,z),(u,.23,z+.161),(l,.23,z+.161))
                n.panel('Toba',l,u,.071,z-.035,z)
                n.face('Alero',(l,.23,z+.143),(u,.23,z+.143),(u,.071,z-.035),(l,.071,z-.035))
        o.plate('Sillar',panel,0)
        done(o,m,n)



def audit(rows):
    counts,bounds = [],[]
    lot_xy = Polygon([local(*p,0)[:2] for p in site])
    joint = LineString([local(*p,0)[:2] for p in site[21:23]])
    sh.prepare(lot_xy)
    for tier,limit in enumerate((5400,10800,22700)):
        keep = [r for r in rows if r[3]<=tier]
        counts.append(len(keep))
        assert {r[1] for r in keep}==set(kit.GROUPS)
        pts = {v for tri,*_ in keep for v in tri}
        bounds.append([(min(v),max(v)) for v in zip(*pts)])
        shapes = sh.convex_hull(sh.multipoints([[(round(x,2),round(y,2)) if tier<2 else (x,y)
                                               for x,y,z in tri] for tri,*_ in keep]))
        bad = shapes[~sh.covers(lot_xy,shapes)]
        gap = min(sh.distance(joint,shapes))
        print('Tier',tier,len(keep),'triangles. Party clearance',round(gap,4),'outside',len(bad))
        assert not len(bad),bad[0]
        assert gap>=.06
        assert len(keep)<=limit
        assert all(len({tuple(round(x*100) for x in v) for v in tri})==3 for tri,*_ in keep)
    assert bounds[0]==bounds[1]==bounds[2] and abs(bounds[0][2][1]-TOP)<.00001 and bounds[0][2][0]==0
    (l,r),(b,a),_ = bounds[0]
    return dict(id=P['id'],x=X,z=Z,groundM=BASE,heightM=TOP,foundationDepthM=D['foundationDepthM'],
                bounds=[round(v,4) for v in (X+l,Z-a,X+r,Z-b)],triangles=counts)


def scene():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/'basilica.blend',ROOT/'basilica.glb'
    lon,lat = P['projection']['originLonLat']
    dx,dz = P['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.TITLE,kit.ANGLE,kit.PALETTE = P['title'],0,PALETTE
    kit.CREDIT = ' '.join((P['credit'],P['terrain']['credit'],P['terrain']['disclaimer'],
                           P['originalDetails'],'See basilica.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    s = kit.bpy.context.scene
    s['Survey'] = 'OSM w255532408 v10 | Torre w1490874655 de 30 m. Otras alturas estimadas.'
    s['Origin'] = f'{X}, {Z} | {BASE} m EGM2008 | X east, Y north, Z up'
    s['Entrance'] = E['node']+' · XZ '+str(FRONT)+' · pendiente y profundidad estimadas'
    s['BaseMetres'] = BASE
    for i,name in enumerate(NAMES,1):
        kit.COLS[i].name = f'{i:02} {name}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = local(0,10,13),58
                view.view_rotation = Vector((uz-.17*ux,ux+.17*uz,-.18)).to_track_quat('-Z','Y')
    foundation()
    for key in (SW,NE,NAVE,LEFT,RIGHT,APSE):
        active()
        shell(key)
    gallery()
    portal()
    tower()
    assert all(c.objects for c in kit.COLS.values())


def build():
    scene()
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris)==placement
    kit.export(tris)
    print('PLACEMENT',json.dumps(placement))


if __name__=='__main__':
    build()
