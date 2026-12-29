"""Clínica Bella Vista · C1. Regenerate with .venv-blender/bin/python -B.
© OpenStreetMap contributors ODbL-1.0. See clinicabv.plan.json for
the two ways, adjusted DSM samples and notices. CC0 1.0 original details only.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1]/'.cache/PAUSE'
    for path in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if path.exists() or path.is_symlink():
            raise SystemExit('Paused')


active()
import shapely as sh
import point as kit
from point import Part, edges, wall

P = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = P['base']
D = P['design']
E = D['entrance']
GROUND, FIRST, PITCH = D['groundM'], D['firstSlabM'], D['pitchM']
DECK, ROOF, TOP = D['podiumHeightM'], D['roofSlabM'], D['heightM']
assert abs(FIRST + PITCH*(D['podiumLevels']-1) - DECK) < 1e-6
assert abs(FIRST + PITCH*(D['levels']-1) - ROOF) < 1e-6
assert abs(TOP - ROOF - D['roofScreenM']) < 1e-6

LAYERS = ('Zócalo en pendiente', 'Umbral de Calle 39 Este', 'Galería baja',
          'Losas y retornos', 'Paños de vidrio', 'Quiebrasoles', 'Azotea')
COLORS = {
    'Marfil': ('Paint','f6edd6'), 'Lino': ('Paint','ddceb3'),
    'Pistacho': ('Paint','afc68e'), 'Salvia': ('Paint','769679'),
    'Pino': ('Paint','41685c'), 'Sombra': ('Paint','334948'),
    'Crema': ('Concrete','e6d9bf'), 'Pórfido': ('Concrete','746e64'),
    'Grano': ('Concrete','b8ae9b'), 'Cubierta': ('Concrete','bdc6bd'),
    'Grafito': ('Metal','314953'), 'Aluminio': ('Metal','d3d9cd'),
    'Latón': ('Metal','bb9961'), 'Zinc': ('Metal','829492'),
    'Hielo': ('Glass','a4c8d5'), 'Cielo': ('Glass','82b1c6'),
    'Azul': ('Glass','6193ac'), 'Tinta': ('Glass','386177'),
    'Umbría': ('Glass','264450'),
}


def local(points):
    assert points[0] == points[-1]
    ring = [(round(x-X,4), round(Z-z,4)) for x,z in points[:-1]]
    assert sh.Polygon(ring).exterior.is_ccw
    return ring


LOT = local(P['features'][P['baseFeature']]['p'])
UP = local(P['upperXZ'])
STRIP = local(P['features'][P['podiumFeature']]['p'])
assert sh.Polygon(LOT).difference(sh.Polygon(STRIP)).equals(sh.Polygon(UP))


class Span:
    """Metres along a counterclockwise edge and inward from it."""
    def __init__(self, a, b):
        self.a = a
        self.n = dist(a,b)
        self.u, self.v = [(q-p)/self.n for p,q in zip(a,b)]

    def xy(self, s, d):
        return self.a[0]+self.u*s-self.v*d, self.a[1]+self.v*s+self.u*d

    def panel(self, part, color, a, b, d, lo, hi):
        assert a < b and lo < hi
        wall(part,color,self.xy(a,d),self.xy(b,d),lo,hi)

    def block(self, part, color, a, b, d, back, lo, hi, side=None, caps=True):
        assert a < b and d < back and lo < hi
        q = [self.xy(s,t) for s,t in ((a,d),(b,d),(b,back),(a,back))]
        for i in (3,0,1):
            wall(part,side if side and i else color,q[i],q[(i+1)%4],lo,hi)
        if caps:
            wall(part,side or color,q[2],q[3],lo,hi)
            for h,r in ((hi,q),(lo,q[::-1])):
                part.face(color,*[(*p,h) for p in r])


def spans(ring):
    return [Span(*ab) for _,ab in edges(ring)]


def inset(ring,d):
    lines = spans(ring)
    pts = []
    for i,e in enumerate(lines):
        f = lines[i-1]
        k = (f.u*e.v-f.v*e.u)/(1+f.u*e.u+f.v*e.v)
        pts.append(e.xy(k*d,d))
    assert sh.Polygon(pts).is_valid and sh.Polygon(ring).covers(sh.Polygon(pts))
    return pts


def lid(part,color,ring,h,down=False):
    for t in sh.constrained_delaunay_triangles(sh.Polygon(ring)).geoms:
        pts = list(t.exterior.coords)[:-1]
        if t.exterior.is_ccw == down:
            pts.reverse()
        part.face(color,*[(*p,h) for p in pts])


def profile(part,ring,d,z,steps):
    # Trace a section upwards, including undersides and sill shelves.
    a = inset(ring,d)
    for color,depth,h in steps:
        b = inset(ring,depth)
        for j in range(len(ring)):
            part.face(color,(*a[j-1],z),(*a[j],z),(*b[j],h),(*b[j-1],h))
        a,z = b,h


F = spans(LOT)[E['edge']]
centre = round(dist(F.a,(E['xz'][0]-X,Z-E['xz'][1])),6)
L,R = centre-E['widthM']/2,centre+E['widthM']/2
LAND = round(E['landingM']-GROUND,5)
DOOR = E['doorDepthM']


def threshold():
    base = Part(1,'Placa continua bajo rasante')
    lid(base,'Pórfido',LOT,0,True)
    profile(base,LOT,0,0,[('Pórfido',0,.19),('Grano',.55,.24)])
    lid(base,'Grano',inset(LOT,.55),.24)
    base.finish()

    p = Part(1,'Acceso inclinado y descanso')
    # The crossfall at the toe eases out at the landing. Split on both
    # sides of the centre strip to keep its longitudinal grade constant.
    toe,run = round(E['apronM']-GROUND,5),E['rampRunM']
    for a,b,ha,hb in [(L,centre-.16,toe+.10,toe),(centre-.16,centre+.16,toe,toe),
                      (centre+.16,R,toe,toe-.10)]:
        A,B = (*F.xy(a,0),ha),(*F.xy(b,0),hb)
        C,H = (*F.xy(b,run),LAND),(*F.xy(a,run),LAND)
        p.face('Crema',A,B,C)
        p.face('Crema',C,H,A)
        p.face('Pórfido',(*A[:2],.19),(*B[:2],.19),B,A)
    p.face('Crema',*[(*F.xy(s,d),LAND) for s,d in
                     ((L,run),(R,run),(R,DOOR+.16),(L,DOOR+.16))])
    p.finish()

    p = Part(2,'Portal retranqueado y alero')
    m = Part(2,'Mid Tapajuntas y celosía del dintel')
    n = Part(2,'Near Junquillos y nervios del plafón')
    for a,sign in ((L,1),(R,-1)):
        q = [F.xy(a,d) for d in (.035,DOOR)]
        wall(p,'Lino',*q[::sign],.19,3.53)
        F.block(p,'Marfil',min(a,a-sign*.35),max(a,a-sign*.35),.035,.55,.19,3.53,'Crema',False)
        for j in range(10):
            d = .21+j*.318
            q = [F.xy(a+sign*.018,t) for t in (d,d+.036)]
            wall(n,'Latón',*q[::sign],.71,3.47)
    F.panel(p,'Tinta',L,R,DOOR,LAND,3.53)
    for a in (L+.05,centre-.97,centre,centre+.97,R-.05):
        F.block(p,'Grafito',a-.038,a+.038,DOOR-.09,DOOR,LAND,3.49,caps=False)
    F.block(p,'Aluminio',L,R,DOOR-.11,DOOR,2.96,3.06)
    for j in (-1,1):
        a = centre+j*.14
        F.block(m,'Latón',a-.023,a+.023,DOOR-.17,DOOR-.12,1.41,2.12)
        for h in (1.46,2.02):
            F.block(m,'Grafito',a-.02,a+.02,DOOR-.12,DOOR,h,h+.04)
    F.block(p,'Pistacho',L-.55,R+.55,.021,DOOR+.03,3.51,3.77,'Salvia')
    F.block(p,'Pino',L-.55,R+.55,.025,.55,3.77,FIRST-.32,caps=False)
    for j in range(16):
        a = L-.38+j*.27
        F.block(m,'Aluminio',a,a+.05,.055,DOOR,3.45,3.51)
    for j in range(7):
        a = L+.12+j*.46
        F.block(n,'Zinc',a,a+.025,DOOR-.05,DOOR,3.06,3.45,caps=False)
    for part in (p,m,n):
        part.finish()


def gallery():
    p = Part(3,'Galería de zócalo escalonado')
    m = Part(3,'Mid Montantes de planta baja')
    n = Part(3,'Near Lamas de ventilación y vierteaguas')
    inner = inset(LOT,.55)
    for i,e in enumerate(spans(LOT)):
        a,b = inner[i],inner[(i+1)%len(LOT)]
        if i == E['edge']:
            wall(p,'Umbría',a,F.xy(L,.55),.24,FIRST-.32)
            wall(p,'Umbría',F.xy(R,.55),b,.24,FIRST-.32)
            runs = [(.68,L-.37,1.31),(R+.37,e.n-.68,.79)]
        else:
            wall(p,'Umbría',a,b,.24,FIRST-.32)
            runs = [(.66,e.n-.66,1.12 if i==0 else 2.54 if i<=5 else 1.92)]
        for a,b,sill in runs:
            if b-a < .9:
                e.panel(p,'Grano',a-.25,b+.25,.53,.24,FIRST-.32)
                continue
            count = max(1,round((b-a)/3.15))
            pitch = (b-a)/count
            e.block(p,'Grano',a,b,.24,.55,.20,sill,'Pórfido')
            e.block(p,'Sombra',a,b,.27,.55,3.23,3.88)
            e.block(m,'Crema',a-.04,b+.04,.18,.53,sill,sill+.08)
            for j in range(count+1):
                s = a+j*pitch
                e.block(p,'Marfil',s-.13,s+.13,.08,.54,.20,FIRST-.32,'Lino',False)
                if j==count:
                    continue
                e.panel(p,'Tinta' if j%2 else 'Azul',s+.14,s+pitch-.14,.53,sill,3.21)
                for t in (1/3,2/3):
                    q = s+pitch*t
                    e.block(m,'Aluminio',q-.024,q+.024,.44,.54,sill+.08,3.23,caps=False)
                for k in range(6):
                    h = 3.27+k*.098
                    e.block(n,'Pistacho',s+.13,s+pitch-.13,.15,.29,h,h+.034,'Salvia')
                for h in (sill+.19,3.07):
                    e.panel(n,'Grafito',s+.13,s+pitch-.13,.49,h,h+.045)
            for h in (3.19,3.83):
                e.block(p,'Salvia',a,b,.19,.31,h,h+.065)
    for part in (p,m,n):
        part.finish()


def casing():
    # Full strip roof at DECK. Upper fascia has a small allowance for
    # horizontal centimetre rounding without filling the western notches.
    for floor in range(1,D['levels']+1):
        h = round(FIRST+(floor-1)*PITCH,5)
        ring = LOT if floor<=2 else UP
        d = 0 if floor<=2 else .016
        p = Part(4,f'Banda de forjado {floor}')
        steps = [('Sombra',.13,h-.32),('Pino',.13,h-.25),
                 ('Crema',d,h-.25),('Marfil',d,h)]
        if floor==D['podiumLevels']:
            # The exposed coping is part of the cap, flush with the strip roof.
            lid(p,'Cubierta',UP,h)
            profile(p,STRIP,0,h,[('Crema',.29,h)])
            lid(p,'Cubierta',inset(STRIP,.29),h)
        elif floor==D['levels']:
            lid(p,'Cubierta',inset(ring,d),h)
        else:
            steps.append(('Crema',.55,h))
        profile(p,ring,.55,h-.32,steps)
        p.finish()


def elevation(floor):
    ring = LOT if floor==2 else UP
    lo = round(FIRST+(floor-2)*PITCH,5)
    hi = round(lo+PITCH-.32,5)
    sill,head = lo+.71,hi-.40
    glass = Part(5,f'Cristal opalino {floor}')
    blades = Part(6,f'Parasoles de canto verde {floor}')
    grid = Part(5,f'Mid Retícula de aluminio {floor}')
    shade = Part(6,f'Mid Aletas secundarias {floor}')
    detail = Part(5,f'Near Contravidrios {floor}')
    slats = Part(6,f'Near Peines y goterones {floor}')
    profile(glass,ring,.55,lo,[('Lino',.55,hi)])
    for i,e in enumerate(spans(ring)):
        front = i==len(ring)-1
        bay = 5.4 < e.n < 5.9
        if e.n<3:
            if e.n>2.4:
                e.block(blades,'Pistacho',.71,e.n-.71,.13,.55,lo,hi,'Salvia',False)
            continue
        a,b = (.80,e.n-.80) if not bay else (.66,e.n-.66)
        count = 5 if front else max(2,round((b-a)/2.7))
        w = (b-a)/count
        # A deep frame below each window and a lighter floating eyebrow.
        e.block(blades,'Marfil',a-.10,b+.10,.12,.55,lo,sill,'Lino')
        e.block(blades,'Pistacho',a-.10,b+.10,.046,.55,head,hi,'Salvia')
        e.block(shade,'Pino',a-.06,b+.06,.089,.47,sill-.13,sill-.065)
        e.block(slats,'Aluminio',a-.10,b+.10,.075,.54,sill,sill+.043)
        for j in range(count+1):
            s = a+j*w
            heavy = j in (0,count) or (front and j==2)
            width = .115 if heavy else .056
            e.block(blades,'Marfil' if heavy else 'Pistacho',s-width,s+width,
                    .027 if heavy else .095,.55,sill,head,'Salvia',False)
            if j==count:
                continue
            vent = (front and j==1) or (i==1 and j==count-1)
            tint = ('Cielo','Hielo','Azul','Cielo')[(j+floor//2+i)%4]
            e.panel(glass,'Sombra' if vent else tint,s,s+w,.53,sill,head)
            if vent:
                # A vertically aligned stack of screened bays on the street.
                for k in range(12):
                    z = sill+.065+k*.153
                    part = blades if k%3==0 else shade if k%3==1 else slats
                    e.block(part,'Pistacho',s+.07,s+w-.07,.15,.42,z,z+.060,'Salvia')
                continue
            mid = s+w*.5
            e.block(grid,'Grafito',mid-.028,mid+.028,.43,.54,sill,head,caps=False)
            e.panel(grid,'Tinta',s,s+w,.507,head-.37,head)
            e.panel(grid,'Aluminio',s,s+w,.42,head-.405,head-.36)
            e.block(shade,'Pistacho',mid-.032,mid+.032,.20,.44,sill+.05,head,'Salvia')
            for t in (.25,.75):
                q = s+t*w
                e.block(detail,'Aluminio',q-.018,q+.018,.465,.535,sill+.04,head-.405,caps=False)
            for h in (sill+.11,head-.51):
                e.panel(detail,'Grafito',s,s+w,.46,h,h+.035)
            for k in range(2 if floor==2 or front else 1):
                h = head-.14-k*.145
                e.block(slats,'Salvia' if k else 'Pistacho',s+.06,s+w-.06,.067,.43,h,h+.048)
            if front or bay:
                for t in (.25,.75):
                    q = s+t*w
                    e.block(slats,'Pistacho',q-.024,q+.024,.28,.46,sill+.05,head-.42,'Salvia')
    for part in (glass,blades,grid,shade,detail,slats):
        part.finish()


def roof():
    p = Part(7,'Pretil y recinto técnico')
    m = Part(7,'Mid Equipos sobre bancadas')
    n = Part(7,'Near Rejillas y juntas de cubierta')
    profile(p,UP,.016,ROOF,[('Marfil',.016,ROOF+.43),('Salvia',.016,ROOF+.53),
                            ('Crema',.25,ROOF+.53),('Grano',.25,ROOF)])
    def box(part,color,a,b,c,d,h,k,top=None):
        q = [F.xy(s,t) for s,t in ((a,c),(b,c),(b,d),(a,d))]
        part.prism(color,q,h,k,top)
    box(p,'Grano',5.2,10.9,12.6,20.3,ROOF,TOP-.21)
    box(p,'Marfil',5.03,11.07,12.43,20.47,TOP-.21,TOP,'Crema')
    for i in range(3):
        a = 5.57+i*1.73
        F.panel(p,'Sombra',a,a+1.29,12.57,ROOF+.17,TOP-.41)
        for k in range(8):
            h = ROOF+.24+k*.12
            F.block(n,'Zinc',a,a+1.29,12.49,12.58,h,h+.046)
    for j in range(3):
        c = 6.30+1.86*j
        box(p,'Pórfido',8.5,11.4,c,c+1.38,ROOF,ROOF+.18)
        box(m,'Zinc',8.64,11.26,c+.08,c+1.3,ROOF+.18,ROOF+.92,'Grafito')
        for i in range(12):
            a = 8.69+.218*i
            box(n,'Aluminio',a,a+.074,c+.10,c+1.28,ROOF+.92,ROOF+.97)
    for j in range(5):
        a = 1.35+j*2.85
        box(n,'Grano',a,a+.055,1.1,5.9,ROOF,ROOF+.033)
    for part in (p,m,n):
        part.finish()


def audit(tris):
    counts,bounds = [],[]
    for tier in range(3):
        rows = [r for r in tris if r[3]<=tier]
        counts.append(len(rows))
        pts = {pt for face,*_ in rows for pt in face}
        bounds.append([(min(c),max(c)) for c in zip(*pts)])
        assert {r[1] for r in rows}==set(kit.GROUPS)
        assert all(len({tuple(round(v*100) for v in p) for p in face})==3 for face,*_ in rows)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert abs(bounds[0][2][1]-TOP)<.00001 and bounds[0][2][0]==0
    for ring,h,margin in ((LOT,-1,.000005),(UP,DECK+.00001,-.008)):
        domain = sh.Polygon(ring).buffer(margin)
        sh.prepare(domain)
        xy = [[p[:2] for p in face] for face,*_ in tris if max(p[2] for p in face)>h]
        hulls = sh.convex_hull(sh.multipoints(xy))
        bad = hulls[~sh.covers(domain,hulls)]
        assert not len(bad),(len(bad),bad[0])
    assert all(a<=b for a,b in zip(counts,[5500,11000,23000])),counts
    a,b,c,d = sh.Polygon(LOT).bounds
    return dict(id=P['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,
                foundationDepthM=D['foundationDepthM'],
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = Path(__file__).resolve().with_suffix('.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = P['title'],0,COLORS
    kit.CREDIT = ' '.join((P['credit'],P['terrain']['credit'],P['terrain']['disclaimer'],
                           P['originalDetails'],'See clinicabv.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w611285973 v6, w1568120388 v1 | 5 and 2 total levels | estimated height and façade'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 39 Este XZ '+str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(LAYERS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,9),39
                view.view_rotation = Vector((.77,.63,-.22)).to_track_quat('-Z','Y')
    threshold()
    gallery()
    casing()
    for floor in range(2,D['levels']+1):
        active()
        elevation(floor)
    roof()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris)==placement
    kit.export(tris)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
