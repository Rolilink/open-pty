"""Escuela Panamá · C1. Local metres, X east, Y north, Z up.

OSM w146800482 v4, two levels total. See escuelapanama.plan.json for the
outline, terrain and notices. Only original estimated details are CC0 1.0.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

import shapely as sh
import point as kit
from mathutils import Vector
from point import Part, edges, wall

ROOT = Path(__file__).resolve().parent
PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
ID = PLAN['id']
X, Z = PLAN['base']
D = PLAN['design']
E = D['entrance']
GROUND, DECK, ROOF, TOP = (D[k] for k in ('groundM','podiumHeightM','roofM','heightM'))
FLOOR = round(E['landingM'] - GROUND, 5)
LOT = [(round(x-X,4),round(Z-z,4)) for x,z in PLAN['features'][PLAN['baseFeature']]['p'][:-1]]
COLLECTIONS = ('Zócalo y acceso','Aulas y retornos','Celosías','Pórticos de Calle 33',
               'Galería alta','Umbral central','Azotea y desagües')
PALETTE = {
    'Marfil': ('Paint','fff1d2'), 'Miel': ('Paint','e4a141'),
    'Almagre': ('Paint','ad502d'), 'Azafrán': ('Paint','f3ba54'),
    'Cal': ('Concrete','e2d6b8'), 'Sombra': ('Concrete','897967'),
    'Piedra': ('Concrete','bba68b'), 'Terrazo': ('Concrete','d6c6a5'),
    'Cubierta': ('Concrete','c7bfae'), 'Fondo': ('Concrete','433e39'),
    'Vidrio': ('Glass','265157'), 'Cielo': ('Glass','497679'),
    'Bronce': ('Metal','344949'), 'Salvia': ('Metal','779990'),
    'Junco': ('Metal','b4bfa4'), 'Cobre': ('Metal','985538')
}


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for path in (local, Path(getenv('OPEN_PTY_PAUSE',local))):
        if path.exists() or path.is_symlink():
            raise SystemExit('Paused')


class Run:
    """Horizontal distances along a CCW edge and inward from its face."""
    def __init__(self,a,b):
        self.a, self.length = a, dist(a,b)
        self.u,self.v = ((q-p)/self.length for p,q in zip(a,b))

    def xy(self,s,d):
        return (self.a[0]+self.u*s-self.v*d, self.a[1]+self.v*s+self.u*d)

    def face(self,p,mat,l,r,d,lo,hi):
        wall(p,mat,self.xy(l,d),self.xy(r,d),lo,hi)

    def bar(self,p,mat,l,r,d,b,lo,hi):
        assert l<r and d<b
        p.prism(mat,[self.xy(i,j) for i,j in ((l,d),(r,d),(r,b),(l,b))],lo,hi)

    def blade(self,p,mat,l,r,d,z,width,rise):
        # A folded blade slopes down towards the street.
        p.face(mat,(*self.xy(l,d),z),(*self.xy(r,d),z),
               (*self.xy(r,d+width),z+rise),(*self.xy(l,d+width),z+rise))


def runs(loop):
    return [Run(a,b) for _,(a,b) in edges(loop)]


LINES = runs(LOT)
FRONT = LINES[1]
C = FRONT.length/2


def inset(d,front=None):
    depths = [d]*len(LOT)
    if front is not None:
        depths[1] = front
    ring = []
    for i,e in enumerate(LINES):
        prev = LINES[i-1]
        s = (depths[i-1]-depths[i]*(e.u*prev.u+e.v*prev.v))/(e.v*prev.u-e.u*prev.v)
        ring.append(e.xy(s,depths[i]))
    assert sh.Polygon(ring).is_valid and sh.Polygon(LOT).covers(sh.Polygon(ring))
    return ring


def notch(loop,w,d):
    return loop[:2]+[FRONT.xy(C+s,b) for s,b in
                     ((-w,depth(loop[1])),(-w,d),(w,d),(w,depth(loop[2])))]+loop[2:]


def depth(pt):
    return (pt[1]-FRONT.a[1])*FRONT.u-(pt[0]-FRONT.a[0])*FRONT.v


def belt(p,mat,ring,lo,hi):
    for _,(a,b) in edges(ring):
        wall(p,mat,a,b,lo,hi)


def cap(p,mat,ring,h,down=False):
    for tri in sh.constrained_delaunay_triangles(sh.Polygon(ring)).geoms:
        pts = list(tri.exterior.coords)[:-1]
        if tri.exterior.is_ccw == down:
            pts.reverse()
        p.face(mat,*[(*pt,h) for pt in pts])


def slab(p,mat,ring,lo,hi,finish):
    belt(p,mat,ring,lo,hi)
    cap(p,finish,ring,hi)
    cap(p,mat,ring,lo,True)


def foundation():
    p = Part(1,'Basamento continuo y meseta')
    h = round(E['rampStartM']-GROUND,5)
    d = E['rampEndDepthM']
    ring = inset(.015)
    belt(p,'Sombra',ring,0,h)
    cap(p,'Sombra',ring,0,True)
    raised = notch(ring,1.95,d)
    belt(p,'Piedra',raised,h,FLOOR)
    cap(p,'Terrazo',raised,FLOOR)
    p.finish()
    p = Part(1,'Plano inclinado a Calle 33')
    p.face('Cal',*((*FRONT.xy(C+s,t),z) for s,t,z in
                    ((-1.95,.015,h),(1.95,.015,h),(1.95,d,FLOOR),(-1.95,d,FLOOR))))
    p.finish()


def classrooms():
    # The long gallery is deeper upstairs. Both classroom walls follow
    # the small step between the two rear wings.
    p = Part(2,'Muros de ambas plantas y pasaje en sombra')
    lower = inset(.42,1.52)
    upper = inset(.42,2.12)
    belt(p,'Cal',notch(lower,1.65,5.35),FLOOR,DECK-.23)
    belt(p,'Marfil',upper,DECK,ROOF-.24)
    p.finish()
    p = Part(2,'Forjados con goterón')
    for z,t in ((DECK,.23),(ROOF,.24)):
        slab(p,'Marfil',inset(.012),z-t,z,'Cubierta' if z==ROOF else 'Terrazo')
        belt(p,'Almagre',inset(.008),z-t,z-t+.055)
    p.finish()
    for k,loop in enumerate((lower,upper)):
        for i,edge in enumerate(runs(loop)):
            if i==1:
                continue
            n = int((edge.length-.65)/2.9)
            if n:
                bay = (edge.length-.84)/n
                windows(edge,[.42+(j+.5)*bay for j in range(n)],min(2.35,bay-.58),k,i)
        centres = [C+sign*(3.62+(j+.5)*STEP) for sign in (-1,1) for j in range(7)]
        windows(Run(FRONT.xy(0,depth(loop[1])),FRONT.xy(2*C,depth(loop[1]))),
                centres,2.44,k,1)


STEP = (C-3.62-.82)/7


def windows(edge,centres,width,k,i):
    label = f' · planta {k+1} · tramo {i}'
    p = Part(3,'Vanos sombreados'+label)
    m = Part(3,'Mid Marcos y parteluces'+label)
    n = Part(3,'Near Lamas inclinadas y vierteaguas'+label)
    z = DECK if k else FLOOR
    low,high = z+.78,z+2.71
    for index,c in enumerate(centres):
        l,r = c-width/2,c+width/2
        edge.face(p,'Vidrio' if (i+index+k)%3 else 'Cielo',l,r,-.025,low,high)
        # Deep jambs, upper vent strip and three tall lights.
        for x in (l,r):
            edge.face(p,'Miel',x-.061,x+.061,-.205,low-.065,high+.06)
            for sign in (-1,1):
                a,b = edge.xy(x+sign*.061,-.205),edge.xy(x+sign*.061,.001)
                wall(p,'Piedra',*((a,b) if sign==1 else (b,a)),low-.065,high+.06)
        edge.face(p,'Bronce',l,r,-.06,high-.58,high-.52)
        edge.face(p,'Miel',l-.11,r+.11,-.27,high,high+.12)
        edge.blade(p,'Sombra',r+.11,l-.11,-.27,high,.27,0)
        for s in (-1,1):
            x = c+s*width/6
            edge.face(p,'Junco',x-.029,x+.029,-.135,low,high)
            for sign in (-1,1):
                a,b = edge.xy(x+sign*.029,-.135),edge.xy(x+sign*.029,-.026)
                wall(n,'Bronce',*((a,b) if sign==1 else (b,a)),low,high)
        edge.blade(m,'Cal',l-.11,r+.11,-.27,high+.12,.27,0)
        edge.face(p,'Cal',l-.105,r+.105,-.22,low-.10,low)
        edge.blade(p,'Piedra',l-.105,r+.105,-.22,low,.22,0)
        for j in range(4):
            edge.face(m,'Salvia',l+.062,r-.062,-.11,high-.5+j*.125,high-.455+j*.125)
        for j in range(10):
            y = low+.035+j*.131
            edge.blade(n,'Salvia' if j%2 else 'Junco',l+.062,r-.062,-.117,y,.081,.089)
            edge.face(n,'Bronce',l+.062,r-.062,-.117,y-.022,y)
        for y in (low,high-.02):
            edge.face(n,'Bronce',l+.062,r-.062,-.065,y,y+.02)
        for x in (l-.11,r+.11):
            a,b = edge.xy(x,-.27),edge.xy(x,0)
            wall(n,'Azafrán',*((a,b) if x>c else (b,a)),high,high+.12)
    for part in (p,m,n):
        part.finish()



def arcade():
    e = FRONT
    for k,(lo,hi) in enumerate(((FLOOR,DECK-.23),(DECK,ROOF-.24))):
        p = Part(4,f'Pilastras y cartelas · {k+1}')
        m = Part(4,f'Mid Capiteles y basas · {k+1}')
        n = Part(4,f'Near Estrías de las pilastras · {k+1}')
        for side in (-1,1):
            for j in range(8):
                x = C+side*(3.62+j*STEP)
                w = .31 if j in (0,7) else (.16 if k else .195)
                e.bar(p,'Miel' if j in (0,7) else 'Marfil',x-w,x+w,.16,.65,lo,hi)
                e.bar(m,'Cal',x-w-.04,x+w+.04,.12,.69,lo,lo+.32)
                e.bar(m,'Azafrán',x-w-.035,x+w+.035,.125,.68,hi-.61,hi-.49)
                for offset in (-.07,.07):
                    e.face(n,'Piedra',x+offset-.017,x+offset+.017,.15,lo+.33,hi-.62)
                if not k:
                    e.bar(p,'Miel',x-.085,x+.085,.6,1.54,lo,hi)
                for sign in (-1,1):
                    if j==7 and sign==side or j==0 and sign!=side:
                        continue
                    # Splayed springers bring the beam down into each pier.
                    a,b = x+sign*w,x+sign*(w+.5)
                    for d,reverse in ((.185,sign<0),(.59,sign>0)):
                        tri = [(*e.xy(a,d),hi-.55),(*e.xy(b,d),hi-.20),(*e.xy(a,d),hi-.20)]
                        p.face('Marfil',*(tri[::-1] if reverse else tri))

                    q = [(*e.xy(s,d),z) for s,d,z in
                         ((a,.185,hi-.55),(a,.59,hi-.55),(b,.59,hi-.20),(b,.185,hi-.20))]
                    p.face('Cal',*(q if sign>0 else q[::-1]))
            l,r = sorted((C+side*3.62,C+side*(C-.53)))
            e.bar(p,'Marfil',l,r,.14,.61,hi-.20,hi)
            e.face(m,'Piedra',l,r,.13,hi-.185,hi-.14)
        for part in (p,m,n):
            part.finish()

    p = Part(5,'Antepecho y pasamanos continuos')
    m = Part(5,'Mid Montantes de galería')
    n = Part(5,'Near Barrotes y collarines')
    for side in (-1,1):
        l,r = sorted((C+side*3.62,C+side*(C-.82)))
        e.bar(p,'Miel',l,r,.225,.51,DECK,DECK+.39)
        e.bar(p,'Bronce',l,r,.26,.37,DECK+.99,DECK+1.08)
        e.face(p,'Salvia',l,r,.28,DECK+.64,DECK+.70)
        for j in range(7):
            c = l+(j+.5)*STEP
            e.bar(p,'Bronce',c-.042,c+.042,.29,.35,DECK+.39,DECK+.99)
            for sign in (-1,1):
                x = c+sign*STEP/4
                e.bar(m,'Bronce',x-.027,x+.027,.30,.36,DECK+.39,DECK+.99)
                for a in (1,2,3,5,6,7):
                    x = c+sign*STEP*a/16
                    e.bar(n,'Salvia',x-.018,x+.018,.305,.345,DECK+.39,DECK+.99)
            e.face(m,'Azafrán',c-1.22,c+1.22,.21,DECK+.08,DECK+.31)
        # Wrap the railing back to the classroom wall at both open ends.
        x = C+side*(C-.82)
        e.bar(p,'Miel',x-.135,x+.135,.58,2.16,DECK,DECK+.39)
        e.bar(p,'Bronce',x-.058,x+.058,.59,2.16,DECK+.99,DECK+1.08)
        e.bar(p,'Salvia',x-.04,x+.04,.61,2.16,DECK+.64,DECK+.70)
        for j in range(1,10):
            y = .65+j*.146
            part = p if j==5 else (m if j in (2,8) else n)
            e.bar(part,'Bronce',x-.028,x+.028,y-.023,y+.023,DECK+.39,DECK+.99)
        l,r = sorted((C+side*3.12,C+side*3.62))
        e.bar(p,'Miel',l,r,.23,.51,DECK,DECK+.39)
        e.bar(p,'Bronce',l,r,.27,.37,DECK+.99,DECK+1.08)
    for part in (p,m,n):
        part.finish()


def entrance():
    e = FRONT
    p = Part(6,'Portal en doble altura y marquesina')
    m = Part(6,'Mid Brise soleil del portal')
    n = Part(6,'Near Marcos de bronce y dinteles')
    door = E['doorDepthM']
    # Open centre with substantial jambs. The common floor runs to the
    # back of the recess, well beyond the inner face of the doorway.
    e.face(p,'Fondo',C-1.65,C+1.65,5.32,FLOOR,DECK-.23)
    e.bar(p,'Bronce',C-1.65,C+1.65,door,door+.17,2.55,2.87)
    for side in (-1,1):
        def span(a,b):
            return sorted((C+side*a,C+side*b))
        e.bar(p,'Bronce',*span(1.32,1.65),door,door+.18,FLOOR,2.55)
        e.bar(p,'Almagre',*span(2.33,3.1),.28,1.56,FLOOR,DECK-.23)
        e.bar(p,'Miel',*span(2.33,3.1),.28,2.15,DECK,ROOF-.24)
        e.bar(p,'Marfil',*span(2.25,2.46),.105,.45,FLOOR,DECK-.23)
        e.bar(p,'Marfil',*span(2.25,2.46),.105,.45,DECK,ROOF-.24)
        e.face(m,'Vidrio',*span(1.68,2.27),1.49,FLOOR,2.86)
        for j in range(6):
            e.blade(n,'Junco',*span(1.7,2.25),1.33,1.1+j*.26,.13,.09)
        e.bar(n,'Cobre',*span(1.33,1.39),door-.055,door+.01,FLOOR,2.55)
        for j in range(3):
            a = 2.57+.17*j
            for lo,hi in ((.45,2.84),(3.56,6.35)):
                e.bar(m,'Azafrán',*span(a,a+.062),.212,.30,lo,hi)
    e.bar(p,'Marfil',C-3.23,C+3.23,.035,3.51,2.87,3.1)
    e.face(p,'Almagre',C-3.23,C+3.23,.025,2.89,2.97)
    e.bar(m,'Cobre',C-3.26,C+3.26,.065,.22,3.1,3.18)
    for j in range(-6,7):
        x = C+j*.32
        e.bar(n,'Piedra',x-.026,x+.026,.30,3.25,2.82,2.88)
    e.face(p,'Vidrio',C-2.24,C+2.24,2.08,DECK+.12,6.27)
    e.bar(p,'Marfil',C-2.34,C+2.34,.26,1.06,DECK,DECK+.5)
    e.bar(p,'Marfil',C-2.34,C+2.34,.26,1.06,6.08,6.46)
    for j in range(-5,6):
        x = C+j*.4
        e.bar(p,'Azafrán',x-.065,x+.065,.39,.94,DECK+.5,6.08)
        e.bar(m,'Almagre',x-.035,x+.035,.35,.40,DECK+.5,6.08)
        for y in (4.04,5.9):
            e.bar(n,'Cal',x-.085,x+.085,.34,.97,y,y+.065)
    # Folded brow above the central screen.
    e.bar(p,'Miel',C-3.12,C+3.12,.12,2.28,ROOF,7.38)
    e.bar(p,'Marfil',C-3.23,C+3.23,.059,2.38,7.38,7.52)
    e.bar(m,'Almagre',C-2.23,C+2.23,.092,.18,6.79,7.27)
    for j in range(-9,10):
        x = C+.224*j
        e.bar(n,'Azafrán',x-.051,x+.051,.065,.106,6.83,7.22)
    for part in (p,m,n):
        part.finish()


def roof():
    p = Part(7,'Pretiles y canalones')
    m = Part(7,'Mid Albardillas y bajantes')
    n = Part(7,'Near Juntas y abrazaderas')
    h = ROOF+D['parapetM']
    outer,inner = inset(.17),inset(.34)
    belt(p,'Cal',outer,ROOF,h)
    belt(p,'Sombra',inner[::-1],ROOF,h)
    for i,e in enumerate(LINES):
        j = (i+1)%len(LOT)
        p.face('Marfil',(*outer[i],h),(*outer[j],h),(*inner[j],h),(*inner[i],h))
        if e.length<3:
            continue
        e.bar(m,'Marfil',.16,e.length-.16,.13,.38,h,h+.065)
        e.bar(p,'Bronce',.18,e.length-.18,.04,.185,ROOF-.035,ROOF+.07)
        e.blade(m,'Fondo',.22,e.length-.22,.06,ROOF+.076,.094,0)
        for s in (.7,e.length-.7):
            if i==1:
                continue
            for lo,hi in ((FLOOR,DECK-.23),(DECK,ROOF-.24)):
                e.bar(p,'Miel',s-.19,s+.19,.235,.44,lo,hi)
                e.bar(m,'Cobre',s-.063,s+.063,.095,.245,lo,hi)
                for y in (lo+.32,hi-.37):
                    e.bar(n,'Bronce',s-.087,s+.087,.071,.25,y,y+.063)
        if i in (0,2):
            # A heavier end cornice and stepped returns frame each wing.
            e.bar(p,'Miel',1.18,e.length-1.18,.115,.58,ROOF+.075,h+.27)
            e.bar(p,'Marfil',1.1,e.length-1.1,.056,.64,h+.27,h+.38)
            for j in range(1,8):
                x = 1.4+(e.length-2.8)*j/8
                e.bar(n,'Almagre',x-.052,x+.052,.095,.13,h-.16,h+.21)
    for part in (p,m,n):
        part.finish()
    p = Part(7,'Linternón de servicio y respiraderos')
    m = Part(7,'Mid Rejillas cruzadas')
    n = Part(7,'Near Lamas del linternón')
    e = FRONT
    for c,d,w,top in ((C,9.1,3.5,TOP),(C-19,17,1.52,7.54),(C+19,17,1.52,7.54)):
        e.bar(p,'Piedra',c-w,c+w,d,d+3,ROOF,top-.16)
        e.bar(p,'Marfil',c-w-.19,c+w+.19,d-.19,d+3.19,top-.16,top)
        for x in (c-w/2,c+w/2):
            l,r = x-w*.41,x+w*.41
            e.face(p,'Bronce',l,r,d-.035,ROOF+.16,top-.26)
            for j in range(4):
                y = ROOF+.17+j*(top-ROOF-.44)/4
                e.blade(m,'Salvia',l,r,d-.115,y,.076,.048)
                e.face(n,'Junco',l,r,d-.115,y-.024,y)
    for part in (p,m,n):
        part.finish()



def audit(tris):
    counts, bounds = [], []
    for tier in range(3):
        rows = [t for t in tris if t[3]<=tier]
        assert {t[1] for t in rows}==set(kit.GROUPS)
        counts.append(len(rows))
        coords = set(v for tri,*_ in rows for v in tri)
        bounds.append([(min(axis),max(axis)) for axis in zip(*coords)])
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert all(n<=limit for n,limit in zip(counts,(5500,11000,23000)))
    assert abs(bounds[0][2][1]-TOP)<1e-5 and bounds[0][2][0]==0
    # Include faces over the re-entrant corners, even after centimetre rounding.
    domain = sh.Polygon(LOT)
    sh.prepare(domain)
    for digits in (None,2):
        xy = [[tuple(round(c,digits) if digits else c for c in v[:2]) for v in tri] for tri,*_ in tris]
        hulls = sh.convex_hull(sh.multipoints(xy))
        bad = hulls[~sh.covers(domain,hulls)]
        assert not len(bad),(len(bad),bad[0])
    (a,b),(c,d),_ = bounds[0]
    return dict(id=ID,x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=D['foundationDepthM'],
                bounds=[round(v,4) for v in (X+a,Z-d,X+b,Z-c)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT / (ID+'.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See escuelapanama.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w146800482 v4 | 2 levels | height, entrance and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 33 threshold XZ ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,3.6),54
                view.view_rotation = Vector((.32,.94,-.16)).to_track_quat('-Z','Y')
    for assemble in (foundation,classrooms,arcade,entrance,roof):
        active()
        assemble()
    assert len(kit.COLS)==7 and all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris)==placement
    kit.export(tris)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
