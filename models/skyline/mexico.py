"""Residencial México, C1. Run .venv-blender/bin/python -B models/skyline/mexico.py.
© OpenStreetMap contributors ODbL-1.0. Original estimated details only CC0 1.0.
See mexico.plan.json for the way, level count and adjusted DSM samples.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

SOURCE = Path(__file__).resolve()


def active():
    local = SOURCE.parents[2] / '.cache/PAUSE'
    for marker in local, Path(getenv('OPEN_PTY_PAUSE', local)):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from point import Part, edges, wall
import shapely as sh

PLAN = json.loads(SOURCE.with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
E = D['entrance']
GROUND, BASE = D['groundM'], D['foundationDepthM']
DECK, PITCH, CAP, TOP = (D[k] for k in ('podiumHeightM', 'pitchM', 'roofCapM', 'heightM'))
assert abs(DECK + (D['levels'] - 1) * PITCH - CAP) < 1e-6
assert abs(GROUND + BASE - E['landingM']) < 1e-6
NAMES = ('Zócalo y acceso', 'Portal de Ecuador', 'Persianas de planta baja',
         'Losas y cornisas', 'Ventanas y paños', 'Galerías y calados', 'Cubierta')
FINISH = {
    'Lava': ('Concrete', '58504d'), 'Travertino': ('Concrete', 'd2b798'),
    'Alero': ('Concrete', 'b59b87'), 'Celosía': ('Concrete', 'edd7ad'),
    'Azotea': ('Concrete', 'aca99e'), 'Marfil': ('Paint', 'fff0cf'),
    'Carmín': ('Paint', 'a0322a'), 'Granate': ('Paint', '70212a'),
    'Teja': ('Paint', 'c65739'), 'Café': ('Paint', '513233'),
    'Bronce': ('Metal', 'a3714c'), 'Latón': ('Metal', 'edb577'),
    'Grafito': ('Metal', '333b42'), 'Aluminio': ('Metal', 'c2ccc3'),
    'Umbría': ('Glass', '192e39'), 'Laguna': ('Glass', '375866'),
    'Bahía': ('Glass', '486e76'), 'Jade': ('Glass', '78a1a1'),
    'Aire': ('Glass', '94b8b2')
}


class Axis:
    """Station along a CCW façade, positive depth into the building."""
    def __init__(self, a, b):
        self.a = a
        self.length = dist(a, b)
        self.u, self.v = ((y-x)/self.length for x, y in zip(a, b))

    def xy(self, s, d):
        return self.a[0]+self.u*s-self.v*d, self.a[1]+self.v*s+self.u*d

    def panel(self, p, c, a, b, d, low, high):
        assert a < b and low < high
        wall(p, c, self.xy(a, d), self.xy(b, d), low, high)

    def rib(self, p, c, a, b, d, back, low, high, ends=False, reveal=None):
        # Open back against the envelope. Return the top and underside on free ledges.
        assert a < b and d < back and low < high
        q = [self.xy(s, t) for s, t in ((a,d), (b,d), (b,back), (a,back))]
        for i in (-1, 0, 1):
            wall(p, reveal if i and reveal else c, q[i], q[i+1], low, high)
        if ends:
            p.face(c, *((*v, high) for v in q))
            p.face(c, *((*v, low) for v in reversed(q)))


points = PLAN['features'][PLAN['baseFeature']]['p']
# Retain the short fifth return in every plate, including at the touching corner.
LOT = [(round(points[i][0]-X, 4), round(Z-points[i][1], 4)) for i in (3,2,1,0,4)]
DOMAIN = sh.Polygon(LOT)
assert DOMAIN.exterior.is_ccw and DOMAIN.equals(DOMAIN.convex_hull)
AXES = [Axis(a,b) for _, (a,b) in edges(LOT[:4])]
F = AXES[0]
C = F.length/2
L, R = C-E['widthM']/2, C+E['widthM']/2
RUN, DOOR = E['rampLengthM'], E['doorDepthM']
assert dist(F.xy(C,0), (E['xz'][0]-X, Z-E['xz'][1])) < 1e-6
assert dist((-F.v,-F.u), E['inwardXZ']) < 1e-8


def inset(depth):
    line = DOMAIN.buffer(-depth, join_style='mitre').exterior
    q = list(line.coords)[:-1]
    assert len(q) == len(LOT)
    if not line.is_ccw:
        q.reverse()
    i = min(range(len(q)), key=lambda j: dist(q[j], LOT[0]))
    return q[i:]+q[:i]


OUT = inset(.01)


def horizontal(p, c, ring, z, down=False):
    for tri in sh.constrained_delaunay_triangles(sh.Polygon(ring)).geoms:
        coords = list(tri.exterior.coords)[:-1]
        if tri.exterior.is_ccw == down:
            coords.reverse()
        p.face(c, *((*v,z) for v in coords))


def belt(p, c, ring, lo, hi):
    for _, (a,b) in edges(ring):
        wall(p,c,a,b,lo,hi)


def plinth():
    p = Part(1, 'Basamento continuo y rampa a cota de calle')
    horizontal(p,'Lava',OUT,0,True)
    for i,(a,b) in edges(OUT):
        if i:
            wall(p,'Lava',a,b,0,BASE)
    # The centre seam keeps the crossfall from changing the longitudinal grade.
    samples = PLAN['terrain']['apronXZHeightM'][:3][::-1]
    lip = [round(row[2]-GROUND+.017, 2) for row in samples]
    nose = [F.xy(s,.01) for s in (L,C,R)]
    end = [F.xy(s,RUN) for s in (L,C,R)]
    for i in (0,1):
        a,b = nose[i:i+2]
        c,d = end[i:i+2]
        h,k = lip[i:i+2]
        p.face('Lava',(*a,0),(*b,0),(*b,k),(*a,h))
        p.face('Travertino',(*a,h),(*b,k),(*d,BASE),(*c,BASE))
    for i in (0,2):
        a,b = nose[i],end[i]
        face = [(*a,lip[i]), (*b,BASE), (*a,BASE)]
        p.face('Alero',*(face if i==0 else face[::-1]))
    wall(p,'Lava',OUT[0],nose[0],0,BASE)
    wall(p,'Lava',nose[-1],OUT[1],0,BASE)
    # Single surrounding floor extends under and behind the entire door.
    horizontal(p,'Travertino',[OUT[0],nose[0],*end,nose[-1],*OUT[1:]],BASE)
    p.finish()


def portal():
    p = Part(2,'Embocadura de carmín y vestíbulo profundo')
    mid = Part(2,'Mid Paños laterales y dinteles de bronce')
    near = Part(2,'Near Tapajuntas y nervios del cielo raso')
    hi = DECK-.24
    F.panel(p,'Umbría',L,R,DOOR,BASE,hi)
    for s in (L+.34,C,R-.34):
        F.rib(p,'Bronce',s-.036,s+.036,DOOR-.08,DOOR,BASE,hi)
    F.rib(p,'Latón',L,R,DOOR-.09,DOOR,BASE+2.35,BASE+2.43,True)
    for side,s in ((-1,L),(1,R)):
        a,b = sorted((s,s+side*.46))
        F.rib(p,'Carmín',a,b,.07,DOOR,BASE,hi,reveal='Café')
        F.rib(mid,'Marfil',a+.08,b-.08,.036,.07,BASE,hi)
        for j in range(5):
            u = .52+j*1.15
            v = s-side*.025
            wall(mid,'Teja' if j==0 else 'Granate',F.xy(v,u if side==-1 else u+1.08),
                 F.xy(v,u+1.08 if side==-1 else u),BASE+.12,hi-.4)
            F.rib(near,'Latón',v-.025,v+.025,u-.04,u,BASE+.12,hi-.4)
        F.rib(mid,'Latón',C+.13*side-.017,C+.13*side+.017,DOOR-.15,DOOR-.01,
              BASE+.82,BASE+1.42,True)
    F.rib(p,'Granate',L-.46,R+.46,.07,DOOR,hi-.46,hi,True)
    F.rib(p,'Marfil',L-.58,R+.58,.025,.55,hi-.21,hi,True)
    F.panel(mid,'Latón',L-.36,R+.36,.056,hi-.43,hi-.39)
    for j in range(11):
        a = L+.07+j*.235
        F.rib(near,'Bronce',a,a+.048,.19,DOOR,hi-.52,hi-.46,True)
    for obj in p,mid,near:
        obj.finish()


def span(i, depths):
    # Intersect the four estimated wall lines well behind the plate edges.
    f = AXES[i]
    def station(g, other):
        return (other-depths[i]*(f.u*g.u+f.v*g.v))/(f.v*g.u-f.u*g.v)
    return (station(AXES[i-1],depths[i-1]),
            f.length+station(AXES[(i+1)%4],depths[(i+1)%4]))


def street():
    depths = (1.08,.66,.66,.66)
    hi = DECK-.24
    for i,f in enumerate(AXES):
        p = Part(3,f'Zaguán y pórticos {i+1}')
        m = Part(3,f'Mid Persianas de bronce {i+1}')
        n = Part(3,f'Near Lamas con retorno {i+1}')
        x,y = span(i,depths)
        d = depths[i]
        spans = [(x,L-.46,3),(R+.46,y,3)] if not i else [(x,y,6 if i==2 else 8)]
        for start,stop,count in spans:
            w = (stop-start)/count
            for j in range(count):
                a,b = start+j*w,start+(j+1)*w
                glass = i==0 and j==1
                f.panel(p,'Laguna' if glass else 'Umbría',a,b,d,BASE,hi)
                f.rib(p,'Travertino',a,a+.27,.105,d,BASE,hi,reveal='Alero')
                f.rib(p,'Lava',a+.27,b,.27,d,BASE,BASE+.42,True)
                f.panel(p,'Carmín',a+.27,b,.39,hi-.52,hi)
                f.panel(p,'Latón',a+.27,b,.34,hi-.57,hi-.52)
                if glass:
                    for k in range(1,4):
                        s = a+.27+(w-.27)*k/4
                        f.rib(m,'Bronce',s-.028,s+.028,.82,d,BASE+.42,hi-.57)
                else:
                    for k in range(5):
                        z = BASE+.53+k*.43
                        f.panel(p,'Bronce',a+.27,b,.48,z,z+.115)
                        f.panel(m,'Alero',a+.27,b,.46,z+.21,z+.295)
                        f.rib(n,'Grafito',a+.29,b-.02,.413,.58,z-.04,z,True)
                f.rib(m,'Marfil',a+.035,a+.12,.067,.105,BASE+.16,hi)
                f.rib(n,'Granate',a+.14,a+.235,.075,.105,BASE+.16,hi)
        for obj in p,m,n:
            obj.finish()

def plates():
    for j in range(D['levels']):
        z = DECK+j*PITCH
        p = Part(4,f'Losa con goterón {j+1}')
        horizontal(p,'Alero',OUT,z-.24,True)
        belt(p,'Marfil',OUT,z-.24,z-.055)
        belt(p,'Teja' if j==0 else 'Alero',OUT,z-.055,z)
        horizontal(p,'Azotea' if j==4 else 'Travertino',OUT,z)
        p.finish()


def lattice(f, parts, a, b, z, top):
    """Alternating angled webs in an open terracotta and concrete screen."""
    p,m,n = parts
    width = (b-a)/5
    h = (top-z)/6
    for k in range(6):
        s = a+width*k
        f.rib(p,'Celosía',s-.048,s+.048,.065,.325,z,top,reveal='Alero')
    for j in range(6):
        lo = z+j*h
        # Long crossbars are immediately behind the uprights.
        f.rib(p,'Celosía',a-.048,b+.048,.096,.31,lo,lo+.083,True)
        for k in range(5):
            s = a+width*k+.048
            t = s+width-.096
            front,back = (.104,.265) if (k+j)%2 else (.265,.104)
            u,v = f.xy(s,front),f.xy(t,back)
            m.face('Teja' if (j+k)%3==0 else 'Marfil',(*u,lo+.083),(*v,lo+.083),
                   (*v,lo+.164),(*u,lo+.164))
            # A diagonal cheek leaves a triangular light opening in each cell.
            u,v = f.xy(s,.105),f.xy(t,.105)
            ll,hh = lo+.164,lo+h
            q = [(*u,ll),(*v,ll),(*v,hh)] if (k+j)%2 else [(*v,hh),(*u,hh),(*u,ll)]
            n.face('Celosía',*q)
            r = [(*f.xy(s,.268),ll), (*f.xy(t,.268),hh)]
            cheek = [q[0],q[2],*r[::-1]] if (k+j)%2 else [q[0],q[2],*r]
            n.face('Alero',*cheek)


def glass_blades(f, parts, a, b, d, h, tint):
    p,m,n = parts
    # The fixed lights and narrow jalousies sit on different glazing planes.
    f.panel(p,tint,a,b,d-.048,h+.69,h+2.62)
    f.panel(p,'Aluminio',b-.051,b,d-.155,h+.67,h+2.64)
    for k in range(8):
        low = h+.71+k*.236
        u,v = f.xy(a,d-.20), f.xy(b-.055,d-.20)
        w,x = f.xy(b-.055,d-.074), f.xy(a,d-.074)
        m.face('Jade' if k%2 else 'Bahía',(*u,low),(*v,low),(*w,low+.203),(*x,low+.203))
        f.panel(n,'Aire',a,b-.055,d-.206,low-.012,low+.014)
    for s in (a,b-.055):
        f.rib(n,'Aluminio',s,s+.029,d-.216,d-.052,h+.68,h+2.63)


def gallery(f, parts, a,b,z,top):
    p,m,n = parts
    f.rib(p,'Marfil',a,a+.19,.076,1.54,z,top,reveal='Alero')
    f.rib(p,'Granate',a+.19,b,.16,.36,z,z+.27,True)
    f.rib(p,'Bronce',a+.19,b,.105,.225,z+.98,z+1.06,True)
    for k in range(1,6):
        s = a+.19+(b-a-.19)*k/6
        f.panel(p,'Marfil',s-.022,s+.022,.18,z+.27,z+.98)
    for k in range(6):
        s = a+.19+(b-a-.19)*(k+.5)/6
        f.rib(m,'Aluminio',s-.016,s+.016,.153,.205,z+.27,z+.98)
    f.rib(m,'Latón',a+.19,b,.123,.202,z+.42,z+.464,True)
    for k in range(12):
        s = a+.19+(b-a-.19)*(k+.5)/12
        f.rib(n,'Bronce',s-.012,s+.012,.164,.193,z+.27,z+.98)
    f.rib(n,'Marfil',a+.19,b,.115,.24,z+1.06,z+1.085,True)


def upper():
    depth = (1.54,.9,.9,.9)
    for floor in range(4):
        z = DECK+floor*PITCH
        top = z+PITCH-.24
        shade = tuple(Part(6,prefix+f'Galería y calado · {floor+2}')
                      for prefix in ('','Mid ','Near '))
        for i,f in enumerate(AXES):
            start,stop = span(i,depth)
            d = depth[i]
            count = (5,8,5,8)[i]
            w = (stop-start)/count
            p,m,n = (Part(5,prefix+f'Fachada {i+1} · piso {floor+2}')
                     for prefix in ('','Mid ','Near '))
            for j in range(count):
                a,b = start+w*j,start+w*(j+1)
                tone = ('Laguna','Bahía','Laguna','Umbría')[(j+floor+i)%4]
                screened = (i==0 and j==0) or (i==3 and j>=6)
                balcony = i==0 and 1<=j<=3
                corner = j in (0,count-1)
                f.panel(p,tone,a,b,d,z,top)
                if screened:
                    lattice(f,shade,a+.06,b-.06,z,top)
                    continue
                if balcony:
                    gallery(f,shade,a,b,z,top)
                # A deep red breast wall folds up beside each recessed opening.
                red = 'Granate' if (i+j)%3==1 else 'Carmín'
                sill = .26 if balcony else .67
                f.panel(p,red,a,b,d-.285,z,z+sill)
                f.panel(p,'Alero',a,b,d-.25,z+2.65,top)
                f.rib(p,'Marfil',a,a+.15,.26 if not balcony else .88,d,z,top,reveal='Alero')
                side = .32 if corner else (.6 if (floor+j)%2 else .83)
                f.rib(p,red,a+.15,a+side,d-.32,d,z,top,reveal='Café')
                left = a+side+.038
                glass_blades(f,(p,m,n),left,left+.86,d,z,'Jade' if j%2 else 'Bahía')
                u = (left+.86+b)*.5
                f.panel(p,'Aluminio',u-.023,u+.023,d-.10,z+sill,z+2.65)
                f.panel(p,'Bronce',left,b,d-.218,z+2.25,z+2.30)
                f.rib(m,'Marfil',a+side,b,d-.42,d,z+sill-.07,z+sill,True)
                f.rib(m,'Marfil',a+side,b,d-.46,d,z+2.63,z+2.70,True)
                f.rib(n,'Bronce',a+.174,a+.215,d-.356,d-.32,z,top)
                f.rib(n,'Aluminio',u-.019,u+.019,d-.143,d,z+sill,z+2.63)
                for k in (1,2,3):
                    s = a+.15+(side-.15)*k/4
                    f.rib(n,'Teja',s-.011,s+.011,d-.346,d-.32,z+.09,top-.08)
                for k in (0,1):
                    v = z+2.36+k*.13
                    f.rib(n,'Bronce',left+.86,b,d-.21,d-.045,v,v+.033,True)
                f.rib(n,'Grafito',b-.065,b-.022,d-.12,d,z+sill,z+2.63)
            for obj in p,m,n:
                obj.finish()
        for obj in shade:
            obj.finish()


def roof():
    p = Part(7,'Pretil con albardilla y caseta')
    m = Part(7,'Mid Bancadas y ventilación')
    n = Part(7,'Near Rejillas y juntas de cubierta')
    for lo,hi,d,c in ((0,.69,.09,'Marfil'),(.69,.77,.055,'Travertino')):
        outer,inner = inset(d),inset(.34-d)
        belt(p,c,outer,CAP+lo,CAP+hi)
        belt(p,'Alero',inner[::-1],CAP+lo,CAP+hi)
        for i in range(len(outer)):
            q = [outer[i-1],outer[i],inner[i],inner[i-1]]
            p.face(c,*((*v,CAP+hi) for v in q))
    F.rib(p,'Carmín',C-3,C+2,13,17.6,CAP,TOP-.16,True,reveal='Granate')
    wall(p,'Granate',F.xy(C+2,17.6),F.xy(C-3,17.6),CAP,TOP-.16)
    F.rib(p,'Marfil',C-3.17,C+2.17,12.8,17.8,TOP-.16,TOP,True)
    wall(p,'Marfil',F.xy(C+2.17,17.8),F.xy(C-3.17,17.8),TOP-.16,TOP)
    for j in range(3):
        a = C-2.66+j*1.48
        F.panel(p,'Grafito',a,a+1.16,12.975,CAP+.38,CAP+1.51)
        for k in range(7):
            z = CAP+.44+k*.15
            F.rib(m,'Aluminio',a,a+1.16,12.89,12.98,z,z+.045,True)
        b = 9+j*1.92
        ring = [F.xy(s,t) for s,t in ((13,b),(14.6,b),(14.6,b+1.5),(13,b+1.5))]
        belt(m,'Alero',ring,CAP,CAP+.21)
        m.prism('Aluminio',ring,CAP+.21,CAP+1.04,'Grafito')
        for k in range(9):
            d = b+.09+k*.155
            F.rib(n,'Aluminio',13.08,14.52,d,d+.048,CAP+1.04,CAP+1.085,True)
    for obj in p,m,n:
        obj.finish()

def validate(tris):
    counts, bounds = [], []
    for lod in range(3):
        rows = [t for t in tris if t[3] <= lod]
        counts.append(len(rows))
        coords = {v for pts,*_ in rows for v in pts}
        bounds.append([(min(axis),max(axis)) for axis in zip(*coords)])
        assert {t[1] for t in rows} == set(kit.GROUPS)
        assert all(len({tuple(round(x*100) for x in v) for v in pts}) == 3 for pts,*_ in rows)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2][0]==0 and abs(bounds[0][2][1]-TOP)<1e-5
    # Convex containment also covers edges, including the short corner return.
    for scale in (None,100):
        xy = [(round(x*scale)/scale,round(y*scale)/scale) if scale else (x,y) for x,y,z in coords]
        assert sh.contains_xy(DOMAIN,*zip(*xy)).all()
    assert all(n<=b for n,b in zip(counts,(5500,11000,23000)))
    (x0,x1),(y0,y1),_ = bounds[0]
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=BASE,
                bounds=[round(v,4) for v in (X+x0,Z-y1,X+x1,Z-y0)],triangles=counts)


def build():
    kit.active = active
    kit.BLEND,kit.GLB = SOURCE.with_suffix('.blend'),SOURCE.with_suffix('.glb')
    kit.TITLE,kit.PALETTE,kit.ANGLE = PLAN['title'],FINISH,0
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.CREDIT = ' '.join((PLAN['credit'], PLAN['terrain']['credit'], PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See mexico.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1572284583 v2 | 5 levels | estimated height, facade and entrance'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Avenida Ecuador (estimated) XZ '+str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,name in enumerate(NAMES,1):
        kit.COLS[i].name = f'{i:02} {name}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,8.6),43
                view.view_rotation = Vector((-.72,-.69,-.14)).to_track_quat('-Z','Y')
    for fn in plinth,portal,street,plates,upper,roof:
        active()
        fn()
    assert all(c.objects for c in kit.COLS.values())
    result = validate(list(kit.geometry()))
    kit.save_reopen()
    triangles = list(kit.geometry())
    assert validate(triangles)==result
    kit.export(triangles)
    print('PLACEMENT',json.dumps(result))


if __name__ == '__main__':
    build()
