"""Edificio La Granja · C1. Run with .venv-blender/bin/python -B.
See granja.plan.json for © OpenStreetMap contributors ODbL 1.0,
Copernicus notices and estimates. Original design details only CC0 1.0.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

FILE = Path(__file__).resolve()


def active():
    marker = FILE.parents[2]/'.cache/PAUSE'
    for path in (marker, Path(getenv('OPEN_PTY_PAUSE', marker))):
        if path.exists() or path.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from point import Part, wall, mix
import shapely as sh

PLAN = json.loads(FILE.with_suffix('.plan.json').read_text())
D = PLAN['design']
X, Z = PLAN['base']
GROUND, BASE = D['groundM'], D['foundationDepthM']
FIRST, PITCH = D['podiumHeightM'], D['pitchM']
SOFFIT, EAVE, RIDGE, TOP = (D[k] for k in ('roofSoffitM','eavesHeightM','ridgeHeightM','heightM'))
ENTRY = D['entrance']
RUN, DOOR = ENTRY['rampLengthM'], ENTRY['doorDepthM']
assert abs(FIRST+PITCH*(D['levels']-1)-SOFFIT)<1e-6
assert abs(ENTRY['landingM']-GROUND-BASE)<1e-6

GROUPS = ('Cimientos en pendiente','Zaguán de Avenida Central','Losas y aleros',
          'Galerías de Calle V','Balcones de la avenida','Patio y testeros','Cubierta en L')
COLORS = {
    'Pizarra': ('Concrete','485955'), 'Óxido': ('Concrete','98836c'),
    'Árido': ('Concrete','b4a68a'), 'Caliza': ('Concrete','e0cfaa'),
    'Leche': ('Paint','fff0ce'), 'Vainilla': ('Paint','f3dbac'),
    'Salvia': ('Paint','a5bb92'), 'Lima': ('Paint','d3dd94'),
    'Laurel': ('Paint','718e74'), 'Musgo': ('Paint','425f54'),
    'Arcilla': ('Paint','bb6947'), 'Ámbar': ('Metal','d79b56'),
    'Latón': ('Metal','926441'), 'Pino': ('Metal','233e38'),
    'Zinc': ('Metal','738783'), 'Estaño': ('Metal','899892'),
    'Laguna': ('Glass','3e6867'), 'Humo': ('Glass','274448'),
    'Brisa': ('Glass','648688'), 'Sombra': ('Glass','1e3436'),
}


class Axis:
    """Station along an OSM edge, then depth towards the interior."""
    def __init__(self,a,b):
        self.a, self.length = a, dist(a,b)
        self.u, self.v = ((y-x)/self.length for x,y in zip(a,b))

    def xy(self,s,d):
        return (self.a[0]+self.u*s-self.v*d, self.a[1]+self.v*s+self.u*d)

    def station(self,q):
        return (q[0]-self.a[0])*self.u+(q[1]-self.a[1])*self.v

    def panel(self,p,c,l,r,d,z,h):
        assert l<r and z<h
        wall(p,c,self.xy(l,d),self.xy(r,d),z,h)

    def beam(self,p,c,l,r,d,b,z,h,ends=True,caps=True,back=True,lean=0):
        """Omit contact faces. A lateral offset at the back turns a sun blade."""
        assert l<r and d<b and z<h
        a,f,g,j = [self.xy(s,y) for s,y in ((l,d),(r,d),(r+lean,b),(l+lean,b))]
        wall(p,c,a,f,z,h)
        if ends:
            wall(p,c,f,g,z,h)
            wall(p,c,j,a,z,h)
        if back:
            wall(p,c,g,j,z,h)
        if caps:
            p.face(c,*( (*q,h) for q in (a,f,g,j) ))
            p.face(c,*( (*q,z) for q in (j,g,f,a) ))


ring = PLAN['features'][PLAN['baseFeature']]['p']
LOT = [(round(x-X,4),round(Z-z,4)) for x,z in ring[:-1]]
domain = sh.Polygon(LOT)
assert domain.exterior.is_ccw and ring[0]==ring[-1]
E = [Axis(a,b) for a,b in zip(LOT,LOT[1:]+LOT[:1])]
F = E[ENTRY['edge']]
centre = F.station((ENTRY['xz'][0]-X,Z-ENTRY['xz'][1]))
assert dist((-F.v,-F.u),ENTRY['inwardXZ'])<1e-9
L,R = centre-ENTRY['widthM']/2,centre+ENTRY['widthM']/2


def inset(ds):
    result = []
    for i,e in enumerate(E):
        f = E[i-1]
        along = (ds[i-1]-ds[i]*(e.u*f.u+e.v*f.v))/(e.v*f.u-e.u*f.v)
        result.append(e.xy(along,ds[i]))
    assert domain.contains(sh.Polygon(result))
    return result


MARGIN = .025
OUT = inset([MARGIN]*6)
RIM = inset([.13]*6)
DEPTH = [1.24,.52,.80,.72,1.02,1.39]
SKIN = inset(DEPTH)


def sheet(p,c,loop,z,down=False):
    for t in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        abc = list(t.exterior.coords)[:3]
        if down==t.exterior.is_ccw:
            abc.reverse()
        p.face(c,*[(*q,z) for q in abc])


def layers(group,name):
    return [Part(group,prefix+name) for prefix in ('','Mid ','Near ')]


def finish(*parts):
    for part in parts:
        part.finish()


def foundation():
    p,m,n = layers(1,'Basamento ventilado de la cuesta')
    sheet(p,'Pizarra',OUT,0,True)
    for i in (1,2,3,4):
        wall(p,'Árido' if i==2 else 'Óxido',OUT[i],OUT[i+1],0,BASE)
    # Inset ventilation grilles only on the exposed downhill stretch.
    e = E[0]
    a,b = e.station(OUT[0]),e.station(OUT[1])
    e.panel(p,'Árido',a,b,MARGIN,0,2.62)
    e.panel(p,'Caliza',a,b,MARGIN,3.38,BASE)
    for j in range(6):
        s = 33+3.65*j
        e.panel(p,'Óxido',a,s,MARGIN,2.62,3.38)
        a = s+2.38
        opening(e,p,'Sombra',s,a,MARGIN,2.62,3.38,.21)
        for k in range(4):
            y = 2.72+.16*k
            e.beam(m,'Pino',s,a,.086,.20,y,y+.065,ends=False)
        for k in range(1,6):
            x = s+k*2.38/6
            e.beam(n,'Latón',x-.018,x+.018,.03,.065,2.62,3.38,caps=False)
    e.panel(p,'Óxido',a,b,MARGIN,2.62,3.38)
    finish(p,m,n)

    p = Part(1,'Acceso en rampa y descansillo')
    front = [F.xy(s,MARGIN) for s in (L,centre,R)]
    end = [F.xy(s,RUN) for s in (L,centre,R)]
    wall(p,'Árido',OUT[5],front[0],0,BASE)
    wall(p,'Árido',front[2],OUT[0],0,BASE)
    sheet(p,'Caliza',OUT+[front[0],*end,front[2]],BASE)
    grade = [round(z-GROUND+.018,2) for x,y,z in PLAN['terrain']['apronXZHeightM'][:3]]
    for i in (0,1):
        a,b = front[i:i+2]
        u,v = end[i:i+2]
        lo,hi = (*a,grade[i]),(*b,grade[i+1])
        p.face('Árido',(*a,0),(*b,0),hi,lo)
        quad = [lo,hi,(*v,BASE),(*u,BASE)]
        p.face('Caliza',lo,hi,quad[2+i])
        p.face('Caliza',quad[i],*quad[2:])
        k = 2*i
        side = [(*front[k],grade[k]),(*end[k],BASE),(*front[k],BASE)]
        p.face('Árido',*(side[::-1] if i else side))
    p.finish()


def opening(e,p,c,l,r,d,y,h,setback=.12):
    # Four reveals between plaster and glass, with no hidden wall behind.
    b = d+setback
    e.panel(p,c,l,r,b,y,h)
    a,f,g,j = [e.xy(s,t) for s,t in ((l,d),(r,d),(r,b),(l,b))]
    wall(p,'Caliza',a,j,y,h)
    wall(p,'Caliza',g,f,y,h)
    p.face('Caliza',*[(*q,y) for q in (a,f,g,j)])
    p.face('Laurel',*[(*q,h) for q in (j,g,f,a)])


def slabs():
    for k in range(4):
        z = FIRST+k*PITCH
        p = Part(3,f'Losa volada · {k+2}')
        sheet(p,'Caliza',RIM,z-.19,True)
        sheet(p,'Árido',RIM,z)
        for i,a in enumerate(RIM):
            wall(p,'Leche',a,RIM[(i+1)%6],z-.19,z)
        p.finish()


def portal():
    p,m,n = layers(2,'Pórtico · jambas abocinadas y puertas dobles')
    d = DEPTH[5]
    top = FIRST-.19
    # Splayed walls terminate beside the door. The approach remains open.
    for sign in (-1,1):
        a = F.xy(centre+sign*1.95,d)
        b = F.xy(centre+sign*1.40,DOOR)
        wall(p,'Laurel',*( (a,b) if sign<0 else (b,a) ),BASE,top)
        c = centre+sign*2.16
        F.beam(p,'Caliza',c-.13,c+.13,.30,d,BASE,BASE+2.87,caps=False,back=False)
        for off in (-.065,0,.065):
            F.beam(n,'Leche',c+off-.016,c+off+.016,.255,.30,BASE,BASE+2.87,
                   caps=False,back=False)
    F.panel(p,'Humo',L,R,DOOR,BASE,BASE+2.38)
    F.panel(p,'Brisa',L,R,DOOR,BASE+2.38,top)
    F.beam(p,'Vainilla',centre-2.45,centre+2.45,.09,d,BASE+2.87,BASE+3.07,back=False)
    wall(p,'Vainilla',F.xy(centre+1.95,d),F.xy(centre-1.95,d),BASE+2.87,BASE+3.07)
    for i in (-.92,0,.92):
        s = centre+i
        F.beam(m,'Latón',s-.035,s+.035,DOOR-.085,DOOR,BASE,BASE+2.34,caps=False,back=False)
    F.beam(m,'Latón',L,R,DOOR-.085,DOOR,BASE+2.34,BASE+2.42,back=False)
    for j in range(-6,7):
        s = centre+j*.21
        F.beam(n,'Ámbar',s-.018,s+.018,DOOR-.06,DOOR,BASE+2.42,top,
               caps=False,back=False)
    for side in (-.16,.16):
        s = centre+side
        F.beam(n,'Ámbar',s-.024,s+.024,DOOR-.15,DOOR-.11,BASE+.8,BASE+1.46)
        for h in (.86,1.35):
            F.beam(n,'Latón',s-.018,s+.018,DOOR-.11,DOOR,BASE+h,BASE+h+.04,back=False)
    for j in range(-7,8):
        s = centre+.29*j
        F.beam(m,'Musgo',s-.032,s+.032,.21,d-.05,BASE+3.07,top,caps=False,lean=.12)
    finish(p,m,n)


# Station ranges are inset independently at the two ends of each façade.
# The second bay on the avenue is reserved for the splayed entrance below.
BAYS = [(1.94,54.46,12),(1.52,8.08,2),(.91,45.68,11),(.45,12.13,3),
        (1.23,7.81,2),(1.13,21.96,5)]
NAMES = ('Calle V','Escalera oeste','Patio largo','Retorno','Balcón sur','Avenida')
GLASS = ('Laguna','Humo','Brisa','Laguna','Humo')


def balcony(e,parts,i,j,k,l,r,d,z,h):
    p,m,n = parts
    # A deep party blade alternates with a slim frame at the paired bays.
    wide = j%2==0
    a,b = l+.17,r-.17
    e.beam(p,'Leche' if wide else 'Vainilla',l-.115,l+.115,.20,d,z,h,
           caps=False,back=False)
    # Cast solid guard with an open rail above and a shorter return at one end.
    c = 'Lima' if (j//2+k)%3==0 else 'Salvia'
    e.beam(p,c,a,b,.20,.33,z,z+.73,caps=False)
    e.beam(p,'Leche',a-.035,b+.035,.165,.36,z+.73,z+.815)
    e.beam(m,'Pino',a,b,.225,.29,z+1.035,z+1.105)
    for s in (a+.08,b-.08):
        e.beam(m,'Pino',s-.025,s+.025,.232,.282,z+.815,z+1.035,caps=False)
    for t in range(1,8):
        s = a+(b-a)*t/8
        if t%2:
            e.beam(n,'Latón',s-.014,s+.014,.24,.27,z+.815,z+1.035,caps=False)
    # Shadow gap at the head, ochre nosing and angled cream privacy screen.
    e.beam(n,'Ámbar',a+.03,b-.03,.145,.165,z+.754,z+.788,back=False)
    for t in range(3 if i!=5 else 4):
        s = (a+.09+t*.205) if wide else (b-.17-t*.205)
        blade = m if t==0 else n
        e.beam(blade,'Leche',s,s+.082,.40,.79,z,h,caps=False,lean=.11 if wide else -.11)
    e.beam(n,'Musgo',l+.115,r-.115,.30,.38,h-.135,h-.055,ends=False)


def facade(i,k):
    e = E[i]
    d = DEPTH[i]
    z = FIRST+(k-1)*PITCH if k else BASE
    h = SOFFIT if k==4 else FIRST+k*PITCH-.19
    start,stop,count = BAYS[i]
    pitch = (stop-start)/count
    parts = layers(4 if i==0 else 5 if i==5 else 6,f'{NAMES[i]} · planta {k+1}')
    p,m,n = parts
    a,b = e.station(SKIN[i]),e.station(SKIN[(i+1)%6])
    gallery = k>0 and i in (0,4,5)
    plaster = ('Salvia','Laurel','Salvia','Lima','Laurel','Salvia')[i] if k else 'Musgo'
    # Continuous sills and heads, interrupted by the entrance at street level.
    sill = z+(.08 if gallery else .94 if k else .54)
    head = h-(.48 if i!=1 else .24)
    spans = [(a,b)] if i!=5 or k else [(a,centre-1.95),(centre+1.95,b)]
    for left,right in spans:
        e.panel(p,plaster,left,right,d,z,sill)
        e.panel(p,'Lima' if i==3 else plaster,left,right,d,head,h)
        cursor = left
        for j in range(count):
            l,r = start+j*pitch,start+(j+1)*pitch
            s = (l+r)/2
            if not left<s<right:
                continue
            w = pitch*(.68 if gallery else .54 if i==2 else .57)
            if not k and i==5:
                w = min(w,2*min(s-left,right-s)-.32)
            u,v = s-w/2,s+w/2
            e.panel(p,plaster,cursor,u,d,sill,head)
            cursor = v
            opening(e,p,GLASS[(j+2*k+i)%5],u,v,d,sill,head)
            # Meeting stile, sliding track and offset fanlight.
            st = s + (.16 if j%2 else -.16)
            e.beam(m,'Pino',st-.04,st+.04,d+.025,d+.12,sill,head,caps=False,back=False)
            for x,y in ((u,st-.04),(st+.04,v)):
                e.beam(n,'Pino',x,y,d+.055,d+.12,head-.37,head-.31,ends=False,back=False)
            if gallery:
                balcony(e,parts,i,j,k,l,r,d,z,h)
            elif i==1:
                # West stair windows sit behind an open horizontal sunscreen.
                for t in range(6):
                    y = sill+.12+t*(head-sill-.25)/5
                    shade = m if t%2 else n
                    e.beam(shade,'Vainilla',u-.14,v+.14,.16,d,y,y+.082,back=False)
                    wall(shade,'Caliza',e.xy(v,d),e.xy(u,d),y,y+.082)
            elif i in (2,3):
                # Short service shades and split casements on the inside of the L.
                e.beam(m,'Leche',u-.19,v+.19,.21,d,head+.025,head+.145,back=False)
                e.beam(n,'Caliza',u-.13,v+.13,d-.24,d,sill-.095,sill,back=False)
                x = u-.105 if (j+k)%2 else v+.035
                e.beam(n,'Vainilla',x,x+.07,d-.23,d,sill,head+.025,caps=False,back=False)
            else:
                # Ground floor arcade on both public faces.
                if i!=5 or j!=2:
                    e.beam(p,'Caliza',l-.105,l+.105,.29,d,z,h,caps=False,back=False)
                e.beam(n,'Leche',u-.05,v+.05,.40,d,head,head+.09,back=False)
                for t in range(4):
                    x = u+.12+.22*t
                    e.beam(n,'Leche',x,x+.075,.44,.76,sill,head,caps=False,lean=.13)
                e.beam(m,'Arcilla',u-.13,v+.13,.36,d,sill-.12,sill,back=False)
        e.panel(p,plaster,cursor,right,d,sill,head)
    if gallery:
        e.beam(p,'Leche',stop-.115,stop+.115,.20,d,z,h,caps=False,back=False)
    finish(*parts)


def roof():
    # The line between the re-entrant corner and the opposite eave carries
    # a valley and a hip. Each wing tapers, so split each pitch explicitly.
    p = Part(7,'Faldones · limahoya y dos hastiales')
    sheet(p,'Caliza',OUT,SOFFIT,True)
    for i,a in enumerate(OUT):
        wall(p,'Vainilla',a,OUT[(i+1)%6],SOFFIT,EAVE)
    edge = [(*q,EAVE) for q in OUT]
    joint = (*mix(OUT[0],OUT[3],.5),RIDGE)
    for i,j,k,l in ((1,2,3,0),(4,5,0,3)):
        tip = (*mix(OUT[i],OUT[j],.5),TOP)
        # Slightly raised end folds stop short of the main ridge.
        toe = (*mix(tip[:2],joint[:2],.045 if i==1 else .12),RIDGE)
        p.face('Lima',edge[i],edge[j],tip)
        for a,b,r,s,c in ((edge[l],edge[i],tip,joint,'Zinc'),
                          (edge[j],edge[k],joint,tip,'Estaño')):
            # Partition the sheet for a contrasting narrow standing ridge.
            outer = [a,b]
            ridge = [s,r]
            inner = [mix(x,y,.953) for x,y in zip(outer,ridge)]
            p.face(c,a,b,inner[1])
            p.face(c,a,inner[1],inner[0])
            p.face('Pino',inner[0],inner[1],toe)
            p.face('Pino',inner[1],r,toe)
            p.face('Pino',inner[0],toe,s)
    p.finish()


def audit(tris):
    counts,bounds = [],[]
    for tier in range(3):
        rows = [r for r in tris if r[3]<=tier]
        counts.append(len(rows))
        assert {r[1] for r in rows}==set(kit.GROUPS)
        pts = {v for face,*_ in rows for v in face}
        bounds.append([(min(q),max(q)) for q in zip(*pts)])
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert all(c<limit for c,limit in zip(counts,(5400,10800,22700)))
    assert bounds[0][2][0]==0 and abs(bounds[0][2][1]-TOP)<1e-5
    sh.prepare(domain)
    for cm in (False,True):
        faces = [tuple(tuple(round(c,2) for c in v) for v in face) if cm else face
                 for face,*_ in tris]
        assert len({tuple(sorted(f)) for f in faces})==len(faces)
        assert all(len(set(f))==3 for f in faces)
        hulls = sh.convex_hull(sh.multipoints([[v[:2] for v in f] for f in faces]))
        bad = hulls[~sh.covers(domain,hulls)]
        assert not len(bad),(len(bad),bad[0])
    (a,c),(b,d),_ = bounds[0]
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=BASE,
                triangles=counts,bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)])


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = FILE.with_suffix('.blend'),FILE.with_suffix('.glb')
    kit.TITLE,kit.PALETTE,kit.ANGLE = PLAN['title'],COLORS,0
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See granja.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w255532413 v4 | 5 levels, gabled | architecture and heights estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Avenida Central threshold XZ '+str(ENTRY['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(GROUPS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,11),61
                view.view_rotation = Vector((-.64,-.76,-.32)).to_track_quat('-Z','Y')
    foundation()
    portal()
    slabs()
    for k in range(D['levels']):
        active()
        for i in range(6):
            facade(i,k)
    roof()
    assert all(c.objects for c in kit.COLS.values())
    result = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert result==audit(tris)
    kit.export(tris)
    print('PLACEMENT',json.dumps(result))


if __name__=='__main__':
    build()
