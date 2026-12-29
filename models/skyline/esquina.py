"""C1 · esquina. Run with .venv-blender/bin/python -B.
© OpenStreetMap contributors ODbL-1.0. Original details only CC0 1.0.
See esquina.plan.json for way versions, estimated dimensions and DSM notices.
"""
import json
from math import dist, isclose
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
from point import Part, edges, wall, mix
import shapely as sh

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
ID = PLAN['id']
X, Z = PLAN['base']
D = PLAN['design']
ENTRY = D['entrance']
GROUND, PLINTH = D['groundM'], D['foundationDepthM']
DECK, LOW, TOP = D['firstSlabM'], D['podiumHeightM'], D['heightM']
EAVE = TOP - D['roofTrimM']
assert isclose(DECK, PLINTH + D['pitchM'])
assert isclose(EAVE, DECK + D['pitchM'])
assert isclose(LOW, DECK + D['podiumTrimM'])

COLLECTIONS = ('Zócalo continuo', 'Umbral de Calle 36', 'Muros y dinteles',
               'Ventanas pareadas', 'Celosías y aleros', 'Cubiertas de arcilla',
               'Remates y ventilación')
PALETTE = {
    'Piedra': ('Concrete','998271'), 'Laja': ('Concrete','cfb99b'),
    'Umbral': ('Concrete','e0ceaf'), 'Sombra': ('Concrete','715748'),
    'Crema': ('Paint','f3e3be'), 'Marfil': ('Paint','fff3d8'),
    'Ocre': ('Paint','d9b686'), 'Nogal': ('Paint','77432e'),
    'Miel': ('Paint','ac6843'), 'Café': ('Paint','4c3129'),
    'Barro': ('Concrete','b94d34'), 'Arcilla': ('Concrete','cc6242'),
    'Óxido': ('Concrete','993e30'), 'Teja': ('Concrete','dc7851'),
    'Fondo': ('Glass','203239'), 'Verde': ('Glass','324c4d'),
    'Cielo': ('Glass','4c6666'), 'Bronce': ('Metal','574438'),
    'Latón': ('Metal','cf9961'), 'Zinc': ('Metal','827c72')
}


def ring(key):
    p = PLAN['features'][PLAN[key]]['p']
    assert p[0] == p[-1]
    loop = [(round(x-X,4),round(Z-z,4)) for x,z in p[:-1]]
    assert sh.Polygon(loop).exterior.is_ccw
    return loop


class Run:
    """Distances along each mapped edge, then inward, in local Blender metres."""
    def __init__(self, a, b):
        self.a = a
        self.length = dist(a,b)
        self.u, self.v = ((q-p)/self.length for p,q in zip(a,b))

    def xy(self, s, d):
        return self.a[0]+s*self.u-d*self.v, self.a[1]+s*self.v+d*self.u

    def along(self, p):
        return (p[0]-self.a[0])*self.u + (p[1]-self.a[1])*self.v

    def pane(self, part, mat, a, b, d, lo, hi):
        wall(part,mat,self.xy(a,d),self.xy(b,d),lo,hi)

    def bar(self, part, mat, a, b, d, back, lo, hi, cap=None):
        assert a < b and d < back
        part.prism(mat,[self.xy(a,d),self.xy(b,d),self.xy(b,back),self.xy(a,back)],lo,hi,cap)


def inset(loop, depth):
    # Preserve the slight changes of bearing on the back wall.
    runs = [Run(a,b) for _,(a,b) in edges(loop)]
    result = []
    for i,e in enumerate(runs):
        f = runs[i-1]
        shift = depth*(e.v*f.u-e.u*f.v)/(1+e.u*f.u+e.v*f.v)
        result.append(e.xy(shift,depth))
    assert sh.Polygon(loop).contains(sh.Polygon(result))
    return result


def cap(p, mat, loop, h, down=False):
    for tri in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        pts = list(tri.exterior.coords)[:-1]
        if tri.exterior.is_ccw == down:
            pts.reverse()
        p.face(mat,*[(*q,h) for q in pts])


def band(p, mat, outer, inner, lo, hi):
    for i,(a,b) in edges(outer):
        p.face(mat,(*a,lo),(*b,lo),(*inner[(i+1)%len(inner)],hi),(*inner[i],hi))


LOT, HIGH, REAR = map(ring,('baseFeature','towerFeature','podiumFeature'))
assert sh.Polygon(HIGH).union(sh.Polygon(REAR)).equals(sh.Polygon(LOT))
assert [HIGH[5],HIGH[0]] == REAR[:2][::-1]
F = Run(LOT[1],LOT[2])
CENTRE = F.length/2
A, B = CENTRE-ENTRY['widthM']/2, CENTRE+ENTRY['widthM']/2
assert dist(F.xy(CENTRE,0),(ENTRY['xz'][0]-X,Z-ENTRY['xz'][1])) < 1e-7
assert dist((-F.v,-F.u),ENTRY['inwardXZ']) < 1e-8
RUN, DOOR = ENTRY['rampLengthM'], ENTRY['doorDepthM']
BACK = DOOR+.12  # Keep the level threshold under the door after centimetre rounding.
START, LAND = [round(ENTRY[k]-GROUND,4) for k in ('startM','landingM')]
assert START < LAND < PLINTH and 0 < RUN < DOOR
FACE = .20


def foundation():
    p = Part(1,'Cimiento único con recorte del portal')
    a,b,c,d = [F.xy(s,t) for s,t in ((A,0),(B,0),(B,BACK),(A,BACK))]
    footprint = LOT[:2]+[a,d,c,b]+LOT[2:]
    cap(p,'Piedra',LOT,0,True)
    cap(p,'Laja',footprint,PLINTH)
    for i,(u,v) in edges(LOT):
        if i != 1:
            wall(p,'Piedra',u,v,0,PLINTH)
    wall(p,'Piedra',LOT[1],a,0,PLINTH)
    wall(p,'Piedra',b,LOT[2],0,PLINTH)
    wall(p,'Piedra',a,b,0,START)
    p.finish()

    p = Part(2,'Rampa y descanso continuos')
    for t,r,h,k in ((0,RUN,START,LAND),(RUN,BACK,LAND,LAND)):
        l,u = F.xy(A,t), F.xy(B,t)
        v,w = F.xy(B,r), F.xy(A,r)
        p.face('Umbral' if t else 'Laja',(*l,h),(*u,h),(*v,k),(*w,k))
        p.face('Piedra',(*l,h),(*w,k),(*w,PLINTH),(*l,PLINTH))
        p.face('Piedra',(*v,k),(*u,h),(*u,PLINTH),(*v,PLINTH))
    wall(p,'Sombra',d,c,LAND,PLINTH)
    p.finish()


def portal():
    p = Part(2,'Portal profundo y hojas de nogal')
    m = Part(2,'Mid Marcos y luz superior del portal')
    n = Part(2,'Near Listones del cielo y tiradores')
    top = DECK-.46
    for s in (A,B):
        a,b = F.xy(s,FACE),F.xy(s,BACK)
        wall(p,'Ocre',*( (a,b) if s==A else (b,a) ),PLINTH,top)
    p.face('Nogal',*[(*F.xy(s,d),top) for s,d in ((A,FACE),(A,BACK),(B,BACK),(B,FACE))])
    F.pane(p,'Fondo',A,B,BACK,PLINTH,top)
    for x in (A-.19,B+.19):
        F.bar(p,'Marfil',x-.19,x+.19,.025,FACE,PLINTH,top)
        F.bar(m,'Laja',x-.19,x+.19,.012,.035,PLINTH,PLINTH+.37)
        F.bar(n,'Miel',x-.037,x+.037,.007,.03,PLINTH+.41,top-.05)
    F.bar(p,'Nogal',A-.56,B+.56,.015,.24,top,top+.19)
    F.bar(m,'Miel',A-.55,B+.55,.006,.025,top+.13,top+.17)
    for x in (CENTRE-.47,CENTRE+.47):
        F.bar(p,'Nogal',x-.465,x+.465,DOOR,DOOR+.08,LAND,LAND+2.34)
        F.pane(p,'Verde',x-.35,x+.35,DOOR-.01,LAND+.45,LAND+2.20)
        F.bar(m,'Miel',x-.39,x+.39,DOOR-.04,DOOR,LAND+.4,LAND+.46)
        h = x+(.33 if x<CENTRE else -.33)
        F.bar(n,'Latón',h-.02,h+.02,DOOR-.08,DOOR-.005,LAND+.8,LAND+1.38)
    for x in (A+.06,B-.06,CENTRE-1,CENTRE+1):
        F.bar(p,'Café',x-.052,x+.052,DOOR-.02,BACK,LAND,top)
    F.bar(m,'Miel',A,B,DOOR-.03,BACK,LAND+2.34,LAND+2.42)
    for j in range(7):
        x = A+.15+j*.51
        F.bar(m,'Bronce',x-.018,x+.018,DOOR+.03,BACK,LAND+2.42,top)
    for i in range(15):
        d = .26+i*.18
        F.bar(n,'Miel',A,B,d,d+.054,top-.046,top)
    for obj in p,m,n:
        obj.finish()


def pair(e, parts, x, w, z, upper, number):
    p,m,n,shade,detail = parts
    a,b = x-w/2,x+w/2
    y,t = z+(.62 if upper else .71),z+2.69
    glass = .55
    # Plaster returns and soffit meet the inset glazing on all four sides.
    for s in a,b:
        u,v = e.xy(s,FACE),e.xy(s,glass)
        wall(p,'Ocre',*((u,v) if s==a else (v,u)),y,t)
    sill = [e.xy(a,FACE),e.xy(b,FACE),e.xy(b,glass),e.xy(a,glass)]
    p.face('Laja',*[(*q,y) for q in sill])
    p.face('Sombra',*[(*q,t) for q in reversed(sill)])
    e.pane(p,'Verde' if number%3 else 'Fondo',a,x,glass,y,t)
    e.pane(p,'Fondo' if number%3 else 'Verde',x,b,glass,y,t)
    e.bar(p,'Nogal',x-.054,x+.054,.31,glass,y,t)
    e.bar(p,'Marfil',a-.10,b+.10,.047,.205,y-.12,y,'Laja')
    e.bar(p,'Café',a,b,.33,glass,t-.47,t-.41)
    # Deep blades read as dark horizontal slits from below.
    blades = 3 if not upper else 2
    for j in range(blades):
        h = t-.38+j*.142
        e.bar(p,'Nogal' if j%2==0 else 'Miel',a,b,.175,.36,h,h+.072)
        e.bar(detail,'Miel',a,b,.15,.19,h-.024,h+.016)
    for s in (a+.044,b-.044):
        e.bar(m,'Nogal',s-.044,s+.044,.29,glass,y,t-.47)
    e.bar(m,'Café',a,b,.34,glass,y,y+.069)
    e.bar(m,'Bronce',a,b,.44,glass,y+.62,y+.665)
    e.bar(m,'Marfil',a-.14,b+.14,.028,.21,t,t+.112,'Ocre')
    for s in ((a+x)/2,(x+b)/2):
        e.bar(m,'Bronce',s-.021,s+.021,.45,glass,y+.069,t-.47)
        e.bar(n,'Miel',s-.011,s+.011,.429,.45,y+.08,t-.49)
        e.pane(n,'Cielo',s-.12,s+.12,glass-.008,t-.395,t-.04)
    for s in (a+.12,b-.12):
        e.bar(shade,'Nogal',s-.038,s+.038,.067,.20,t-.16,t)
        e.bar(detail,'Latón',s-.025,s+.025,.055,.075,t-.115,t-.068)
    e.bar(n,'Miel',x-.026,x+.026,.288,.315,y+.02,t-.48)
    e.bar(n,'Sombra',a-.08,b+.08,.066,.20,y-.157,y-.12)
    for s in (a+.018,b-.018):
        e.bar(n,'Marfil',s-.024,s+.024,.167,.26,y,t)
    if upper or e is F:
        # Paired walnut fins frame the bays facing the street.
        for s in (a-.16,b+.16):
            e.bar(shade,'Nogal',s-.046,s+.046,.07,.205,y-.04,t)
            e.bar(detail,'Miel',s-.024,s+.024,.048,.08,y+.02,t-.04)
            for h in (y+.12,t-.25):
                e.bar(detail,'Bronce',s-.055,s+.055,.036,.11,h,h+.038)


def storey(loop, upper):
    z,top = (DECK,EAVE) if upper else (PLINTH,DECK)
    name = 'planta alta' if upper else 'planta baja'
    p = Part(3,'Paños de crema · '+name)
    slab = Part(3,'Losa y goterón · '+name)
    lining = inset(loop,FACE)
    lip = inset(loop,.016)
    # The entire intermediate floor spans both parts, including the portal.
    band(slab,'Sombra',lining,lining,top-.33,top-.265)
    band(slab,'Laja',lining,lip,top-.265,top-.265)
    band(slab,'Marfil',lip,lip,top-.265,top-.085)
    band(slab,'Café',lip,lip,top-.085,top)
    cap(slab,'Laja',lip,top)
    slab.finish()
    parts = (Part(4,'Pares y travesaños · '+name),Part(4,'Mid Montantes delgados · '+name),
             Part(4,'Near Junquillos · '+name),Part(5,'Mid Aletas de nogal · '+name),
             Part(5,'Near Bordes de lamas · '+name))
    counts = (1,0,0,4,4,0) if upper else (4,6,4,7,1,0,0,4)
    for i,(u,v) in edges(loop):
        entry = not upper and i==1
        e = F if entry else Run(u,v)
        l = e.along(lining[i])
        r = e.along(lining[(i+1)%len(loop)])
        sections = [(l,A,3),(B,r,3)] if entry else [(l,r,counts[i])]
        if entry:
            e.pane(p,'Crema',A,B,FACE,top-.46,top-.33)
        for left,right,num in sections:
            cursor = left
            for j in range(num):
                pitch = (right-left)/num
                x,w = left+(j+.5)*pitch,min(2.23,pitch-.99)
                a,b = x-w/2,x+w/2
                e.pane(p,'Crema',cursor,a,FACE,z,top-.33)
                e.pane(p,'Crema',a,b,FACE,z,z+(.62 if upper else .71))
                e.pane(p,'Crema',a,b,FACE,z+2.69,top-.33)
                pair(e,parts,x,w,z,upper,i+j)
                cursor = b
            e.pane(p,'Crema',cursor,right,FACE,z,top-.33)
    p.finish()
    for obj in parts:
        obj.finish()


def roof(loop, upper):
    name = 'alta' if upper else 'baja'
    p = Part(6,'Faldones de barro · cubierta '+name)
    m = Part(6,'Mid Limatesas · cubierta '+name)
    n = Part(6,'Near Canales de teja · cubierta '+name)
    h = EAVE if upper else DECK
    peak = TOP-.45 if upper else LOW
    outer = inset(loop,.027)
    if upper:
        centre = sh.Polygon(loop).centroid.coords[0]
        inner = [mix(q,centre,.705) for q in outer]
    else:
        inner = inset(loop,.687)
    band(p,'Óxido',outer,outer,h,h+.065)
    if upper:
        cap(p,'Laja',inner,peak)
    else:
        # Flush clay courses between the pitched perimeter sections.
        a,b,c,d = inner
        for j in range(22):
            l,r = mix(b,a,j/22),mix(c,d,j/22)
            u,v = mix(b,a,(j+1)/22),mix(c,d,(j+1)/22)
            for k in range(8):
                color = ('Barro','Barro','Arcilla','Barro')[(j+2*k)%4]
                q = mix(l,r,k/8),mix(l,r,(k+1)/8),mix(u,v,(k+1)/8),mix(u,v,k/8)
                p.face(color,*[(*pt,peak) for pt in q])
    for i,(a,b) in edges(outer):
        c,d = inner[(i+1)%len(inner)],inner[i]
        mat = ('Arcilla','Barro','Óxido','Barro','Arcilla','Barro')[i]
        p.face(mat,(*a,h+.065),(*b,h+.065),(*c,peak),(*d,peak))
        count = max(2,round(dist(a,b)/.245))
        # Convex ridge tiles taper with each hip. All ribs stop below the crest.
        for j in range(count):
            part = m if j==0 else n
            f = (j+.5)/count
            w = (.32 if j==0 else .17)/count
            def rib(t, lift):
                v = .68 if not upper else .94
                u = mix(a,b,t)
                return (*u,h+.065+lift), (*mix(u,mix(d,c,t),v),h+.065+v*(peak-h-.065)+lift)
            l,r = rib(f-w,.002)
            u,v = rib(f,.037)
            s,t = rib(f+w,.002)
            part.face('Teja' if j%4 else 'Arcilla',l,u,v,r)
            part.face('Óxido',u,s,t,v)
        for j in range(1,10 if upper else 2):
            f = j/(10 if upper else 2)
            height = h+.065+f*(peak-h-.065)
            a1,b1 = mix(a,d,f),mix(b,c,f)
            a2,b2 = mix(a,d,f+.014),mix(b,c,f+.014)
            m.face('Óxido',(*a1,height+.013),(*b1,height+.013),
                   (*b2,height+.018),(*a2,height+.018))
    for obj in p,m,n:
        obj.finish()
    if upper:
        services(inner,peak)


def services(loop,h):
    p = Part(7,'Pretil y ventilación de cubierta')
    m = Part(7,'Mid Rejillas y tapas')
    n = Part(7,'Near Nervios de zinc')
    inner = inset(loop,.12)
    band(p,'Arcilla',loop,loop,h,h+.16)
    band(p,'Teja',loop,inner,h+.16,h+.16)
    band(p,'Óxido',inner,inner,h+.16,h)
    e = Run(loop[4],loop[5])
    x = e.length/2
    for s in (x-.73,x+.73):
        e.bar(p,'Sombra',s-.57,s+.57,1.14,2.42,h,h+.11)
        e.bar(p,'Bronce',s-.50,s+.50,1.21,2.35,h+.11,TOP-.065)
        e.bar(p,'Zinc',s-.55,s+.55,1.16,2.40,TOP-.065,TOP,'Laja')
        for j in range(3):
            y = h+.14+j*.085
            e.bar(m,'Zinc',s-.49,s+.49,1.17,1.215,y,y+.033)
        for j in range(9):
            t = s-.44+j*.11
            e.bar(n,'Zinc',t,t+.031,2.34,2.38,h+.13,TOP-.07)
    for obj in p,m,n:
        obj.finish()


def audit(tris):
    counts, bounds = [], []
    for tier,budget in enumerate((5500,11000,23000)):
        rows = [t for t in tris if t[3]<=tier]
        counts.append(len(rows))
        coords = set(pt for pts,*_ in rows for pt in pts)
        bounds.append([(min(axis),max(axis)) for axis in zip(*coords)])
        assert {t[1] for t in rows} == set(kit.GROUPS)
        assert len(rows)<=budget,counts
        if tier<2:
            assert all(len({tuple(round(c*100) for c in pt) for pt in pts})==3 for pts,*_ in rows)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2][0]==0 and abs(bounds[0][2][1]-TOP)<1e-5
    for loop,lower in ((LOT,-1),(HIGH,LOW+.001)):
        domain = sh.Polygon(loop).buffer(.000005)
        sh.prepare(domain)
        xy = [[pt[:2] for pt in pts] for pts,*_ in tris if max(pt[2] for pt in pts)>lower]
        shapes = sh.convex_hull(sh.multipoints(xy))
        bad = shapes[~sh.covers(domain,shapes)]
        assert not len(bad),(len(bad),bad[0])
    a,b,c,d = sh.Polygon(LOT).bounds
    return dict(id=ID,x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=PLINTH,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT / (ID+'.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = ID,0,PALETTE
    terrain = PLAN['terrain']
    kit.CREDIT = ' '.join((PLAN['credit'],terrain['credit'],terrain['license'],terrain['disclaimer'],
                           PLAN['originalDetails'],'See esquina.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    del scene['Survey']
    scene['OSM'] = ', '.join(k+' v'+str(v['v']) for k,v in PLAN['features'].items())
    scene['Estimates'] = D['estimates']
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 36 threshold XZ ' + str(ENTRY['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),43
                view.view_rotation = Vector((.65,.76,-.16)).to_track_quat('-Z','Y')
    foundation()
    portal()
    storey(LOT,False)
    storey(HIGH,True)
    roof(REAR,False)
    roof(HIGH,True)
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris)==placement
    kit.export(tris)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
