"""Residencial Las Dunas · C1. Run with .venv-blender/bin/python -B.
© OpenStreetMap contributors ODbL-1.0. See dunas.plan.json for attribution,
DSM notices and estimates. CC0 1.0 for original architectural details only.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for path in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if path.exists() or path.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from point import Part, edges, wall
from shapely import Polygon, constrained_delaunay_triangles

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
D = PLAN['design']
X,Z = PLAN['base']
GROUND,BASE = D['groundM'],D['foundationDepthM']
FIRST,PITCH,ROOF,TOP = (D[k] for k in ('podiumHeightM','pitchM','roofCapM','heightM'))
ENTRY = D['entrance']
RUN,DOOR = ENTRY['rampLengthM'],ENTRY['doorDepthM']
assert FIRST + (D['levels']-1)*PITCH == ROOF == TOP-D['roofScreenM']
assert abs(ENTRY['landingM']-GROUND-BASE)<1e-6

COLLECTIONS = ('Zócalo y umbral', 'Pórtico de Calle 33', 'Losas y medianeras',
               'Escalera calada', 'Porches plegados', 'Vanos altos', 'Azotea')
PALETTE = {
    'Basalto': ('Concrete','49565a'), 'Piedra': ('Concrete','b39e87'),
    'Arena': ('Concrete','d9be98'), 'Cubierta': ('Concrete','afa99c'),
    'Cal': ('Paint','fff4dc'), 'Marfil': ('Paint','e8d8ba'),
    'Ocre': ('Paint','d79237'), 'Miel': ('Paint','efb659'),
    'Siena': ('Paint','99502e'), 'Barro': ('Paint','c65b3a'),
    'Sombra': ('Paint','5f4036'), 'Fondo': ('Paint','303e41'),
    'Petróleo': ('Metal','115153'), 'Bronce': ('Metal','c68849'),
    'Perfil': ('Metal','233e42'), 'Zinc': ('Metal','98aaa4'),
    'Índigo': ('Glass','223842'), 'Jade': ('Glass','376465'),
    'Velo': ('Glass','668484'), 'Agua': ('Glass','47757c'),
}


class Edge:
    """Local s follows the outline counterclockwise, d points into the lot."""
    def __init__(self,a,b):
        self.a = a
        self.length = dist(a,b)
        self.u,self.v = [(t-s)/self.length for s,t in zip(a,b)]

    def xy(self,s,d):
        return self.a[0]+s*self.u-d*self.v, self.a[1]+s*self.v+d*self.u

    def sd(self,p):
        x,y = (q-a for q,a in zip(p,self.a))
        return x*self.u+y*self.v, y*self.u-x*self.v

    def plane(self,p,c,l,r,d,z,h):
        wall(p,c,self.xy(l,d),self.xy(r,d),z,h)

    def bar(self,p,c,l,r,d,b,z,h,closed=True):
        assert l<r and d<b and z<h
        q = [self.xy(i,j) for i,j in ((l,d),(r,d),(r,b),(l,b))]
        if closed:
            p.prism(c,q,z,h)
        else:
            for i in (-1,0,1):
                wall(p,c,q[i],q[i+1],z,h)


ring = PLAN['features'][PLAN['baseFeature']]['p']
LOT = [(round(x-X,4),round(Z-z,4)) for x,z in ring[:-1]]
assert Polygon(LOT).exterior.is_ccw and ring[0]==ring[-1]
E = [Edge(a,b) for _,(a,b) in edges(LOT)]
F = E[0]
CENTRE,depth = F.sd((ENTRY['xz'][0]-X,Z-ENTRY['xz'][1]))
assert abs(depth)<1e-6 and dist((-F.v,-F.u),ENTRY['inwardXZ'])<1e-8
L,R = CENTRE-ENTRY['widthM']/2,CENTRE+ENTRY['widthM']/2


def inset(d,front=None,party=None):
    # Intersect consecutive offset lines even at the shallow change of bearing.
    # Equal offsets preserve the short return beside the party wall.
    side = party if party is not None else max(d,D['partyInsetM'])
    depths = [front if front is not None else d,d,d,d,side,side]
    loop = []
    for i,e in enumerate(E):
        f = E[i-1]
        s = (depths[i-1]-depths[i]*(e.u*f.u+e.v*f.v))/(e.v*f.u-e.u*f.v)
        loop.append(e.xy(s,depths[i]))
    assert Polygon(loop).is_valid and Polygon(LOT).contains(Polygon(loop))
    return loop


def cap(p,c,loop,z,down=False):
    for tri in constrained_delaunay_triangles(Polygon(loop)).geoms:
        q = list(tri.exterior.coords)[:-1]
        p.face(c,*((*v,z) for v in (q[::-1] if tri.exterior.is_ccw==down else q)))


def sides(p,c,loop,z,h,start=0):
    for i,(a,b) in edges(loop):
        if i>=start:
            wall(p,c,a,b,z,h)


def layers(k,name):
    return [Part(k,t+name) for t in ('','Mid ','Near ')]


def finish(parts):
    for p in parts:
        p.finish()


# The slight setback leaves all rounded corners inside the lot.
MARGIN = .012
OUT = inset(MARGIN)
SKIN = inset(.32,2.09,.19)


def foundation():
    p = Part(1,'Umbral continuo · pendiente y descansillo')
    cap(p,'Basalto',OUT,0,True)
    sides(p,'Basalto',OUT,0,BASE,1)
    line = [F.xy(s,MARGIN) for s in (L,CENTRE,R)]
    end = [F.xy(s,RUN) for s in (L,CENTRE,R)]
    wall(p,'Basalto',OUT[0],line[0],0,BASE)
    wall(p,'Basalto',line[-1],OUT[1],0,BASE)
    # One continuous slab beyond the slope, extending under the door.
    cap(p,'Arena',[OUT[0],line[0],*end,line[-1],*OUT[1:]],BASE)
    h = [round(row[2]-GROUND+.020,2) for row in PLAN['terrain']['apronXZHeightM'][:3]]
    for i in range(2):
        a,b = line[i:i+2]
        c,d = end[i:i+2]
        p.face('Basalto',(*a,0),(*b,0),(*b,h[i+1]),(*a,h[i]))
        # Triangulate toward the central seam, preserving the centre grade.
        q = [(*a,h[i]),(*b,h[i+1]),(*d,BASE),(*c,BASE)]
        p.face('Piedra',q[0],q[1],q[2+i])
        p.face('Piedra',q[i],q[2],q[3])
    for i in (0,2):
        a,b = line[i],end[i]
        q = [(*a,h[i]),(*b,BASE),(*a,BASE)]
        p.face('Basalto',*(q if i==0 else q[::-1]))
    p.finish()


def portico():
    parts = p,m,n = layers(2,'Portal profundo y celosías')
    bar = F.bar
    ceiling = FIRST-.23
    # Recessed door, with no raised sill or central stile in the walking line.
    wall(p,'Sombra',SKIN[0],F.xy(L,2.09),BASE,ceiling)
    wall(p,'Sombra',F.xy(R,2.09),SKIN[1],BASE,ceiling)
    for s,t in ((L,-.14),(R,.14)):
        bar(p,'Ocre',min(s,s+t),max(s,s+t),.09,DOOR+.08,BASE,ceiling,False)
    F.plane(p,'Índigo',L,R,DOOR,BASE,ceiling)
    for s in (L+.18,R-.18):
        bar(p,'Bronce',s-.045,s+.045,DOOR-.08,DOOR,BASE,ceiling,False)
    bar(p,'Perfil',L,R,DOOR-.08,DOOR,3.22,3.32)
    for s in (CENTRE-.57,CENTRE+.57):
        bar(m,'Petróleo',s-.03,s+.03,DOOR-.06,DOOR,BASE,3.22,False)
        bar(n,'Bronce',s-.02,s+.02,DOOR-.15,DOOR-.06,1.62,2.17)
    bar(p,'Cal',.19,3.49,.04,2.05,3.69,3.93)
    bar(m,'Barro',.24,3.44,.025,.09,3.72,3.79)
    for j in range(10):
        s=.37+j*.32
        bar(n,'Siena',s,s+.07,.12,1.99,3.62,3.69)
    for s,w,c in ((.21,.33,'Cal'),(3.1,.41,'Cal'),(6.59,.34,'Ocre'),(9.78,.27,'Cal')):
        bar(p,c,s,s+w,.14,2.09,BASE,ceiling,False)
        bar(m,'Piedra',s-.02,s+w+.02,.11,1.85,BASE,1.17)
        for j in range(5):
            F.plane(n,'Arena',s,s+w,.127,1.53+j*.44,1.56+j*.44)
    for l,r in ((3.51,6.59),(6.93,9.78)):
        F.plane(p,'Jade',l,r,2.07,BASE,3.84)
        bar(p,'Marfil',l,r,.58,2.09,BASE,1.34)
        for j in range(7):
            y=1.58+j*.345
            bar(p,'Barro',l,r,.66,.97,y,y+.085)
            bar(m,'Siena',l,r,.64,.69,y-.04,y+.019)
        for j in range(1,10):
            s=l+(r-l)*j/10
            bar(n,'Petróleo',s-.021,s+.021,1.01,1.09,1.34,3.96,False)
        bar(p,'Cal',l,r,.33,1.36,3.99,ceiling)
        for j in range(1,4):
            s=l+(r-l)*j/4
            bar(m,'Perfil',s-.03,s+.03,1.97,2.07,BASE,3.84,False)
    finish(parts)


def structure():
    p = Part(3,'Placas continuas y juntas de sombra')
    q = Part(3,'Medianeras y paños ciegos')
    for j in range(D['levels']):
        z = FIRST+j*PITCH
        low = BASE if not j else z-PITCH
        sides(q,'Marfil' if j else 'Piedra',SKIN,low,z-.23,1)
        cap(p,'Arena',OUT,z-.23,True)
        sides(p,'Cal',OUT,z-.23,z)
        cap(p,'Cubierta' if z==ROOF else 'Arena',OUT,z)
        sides(p,'Sombra',inset(.07,.07,.12),z-.31,z-.23)
        if j:
            wall(q,'Fondo',*SKIN[:2],low,z-.31)
    # Shallow pilasters and warm recessed panels on the lower blind walls.
    for i,count in ((1,5),(2,4),(3,3),(5,8)):
        e = E[i]
        for j in range(count):
            s = (j+.5)*e.length/count
            d = .15 if i==5 else .21
            e.bar(q,'Arena' if j%3 else 'Ocre',s-.12,s+.12,d,d+.11,BASE,FIRST-.31,False)
            if i==5 or j%2==0:
                e.bar(q,'Arena',s-1.13,s+1.13,d+.016,.20 if i==5 else .33,
                      FIRST+.21,FIRST+PITCH-.54)
    finish([p,q])


def stair(y,k):
    parts = p,m,n = layers(4,f'Escalera y faldón · {k}')
    bar = F.bar
    h = y+PITCH-.31
    # Deep, unequal reveals in the ochre spine. The diagonal flight shows
    # through the slot beside the narrower vertical ventilation fins.
    bar(p,'Ocre',.21,.61,.055,2.09,y,h,False)
    bar(p,'Ocre',2.57,3.32,.055,2.09,y,h,False)
    bar(p,'Miel',.61,2.57,.055,.64,y,y+.55)
    bar(p,'Ocre',.61,2.57,.055,.64,h-.21,h)
    for s in (2.06,2.30):
        bar(p,'Cal',s,s+.09,.092,.55,y+.55,h-.21,False)
    F.plane(p,'Índigo',.61,2.57,2.06,y,h)
    a,b = F.xy(.62,1.06),F.xy(2.56,1.06)
    p.face('Marfil',(*a,y+.36),(*b,y+1.93),(*b,y+2.09),(*a,y+.52))
    for j in range(10):
        s=.62+j*.194
        z=y+.608+j*.157
        bar(m,'Arena',s,s+.194,1.08,2.05,z-.14,z)
        bar(n,'Cal',s-.012,s+.194,1.025,2.05,z,z+.035)
        if j<8:
            bar(n,'Petróleo',s+.064,s+.099,.98,1.03,z,z+.79,False)
    for z in (.78,1.34):
        a,b = F.xy(.62,.96),F.xy(2.55,.96)
        m.face('Petróleo',(*a,y+z),(*b,y+z+1.56),(*b,y+z+1.62),(*a,y+z+.06))
    for j in range(7):
        z=y+.67+j*.28
        bar(n,'Barro',2.01,2.57,.081,.47,z,z+.054)
    finish(parts)


def gallery(y,k):
    parts = p,m,n = layers(5,f'Galerías en pliegue · {k}')
    high = y+PITCH-.31
    bar = F.bar
    # A pair of folded white returns frames two recessed gallery bays.
    for l,r,d,b,c in ((3.32,3.54,.11,.49,'Cal'),(6.43,6.65,.76,.15,'Miel'),
                      (9.72,9.96,.18,.54,'Cal')):
        q = [F.xy(l,d),F.xy(r,b),F.xy(r,2.09),F.xy(l,2.09)]
        sides(p,c,q,y,high)
    for j,(l,r,d,t) in enumerate(((3.54,6.43,.65,.96),(6.65,9.72,.96,.65))):
        length = r-l
        g = Edge(F.xy(l,d),F.xy(r,t))
        w = g.length
        # Folded solid upstand, open metal rail above.
        g.bar(p,'Cal',0,w,0,.16,y,y+.39)
        g.bar(p,'Petróleo',0,w,.03,.11,y+1.02,y+1.105)
        g.bar(p,'Petróleo',0,w,.05,.09,y+.45,y+.51)
        for i in range(1,16):
            a = w*i/16
            dest = p if i%4==0 else m if i%2==0 else n
            g.bar(dest,'Petróleo',a-.016,a+.016,.049,.091,y+.39 if i%4==0 else y+.51,
                  y+1.02,False)
        g.bar(m,'Bronce',.02,w-.02,.015,.119,y+1.105,y+1.132)
        g.plane(n,'Arena',.01,w-.01,-.015,y+.08,y+.13)
        # The blade banks follow the fold. Their ends seat in concrete cheeks.
        for i in range(3):
            z = high-.78+i*.26
            g.bar(p,'Barro',.02,w-.02,-.47,.08,z,z+.078)
            g.bar(m,'Siena',.02,w-.02,-.485,-.441,z-.027,z+.02)
        for a in (.03,w-.135):
            g.bar(p,'Marfil',a,a+.105,-.51,.17,high-.85,high)
        # Alternating shutter banks and glazed leaves behind the galleries.
        for i in range(4):
            s = l+length*i/4
            c = ('Jade','Velo','Agua','Índigo')[(k+i+j)%4]
            F.plane(p,c,s,s+length/4,2.048,y+.055,high-.22)
            if i:
                bar(m,'Perfil',s-.026,s+.026,1.977,2.05,y+.055,high-.22,False)
            F.plane(n,'Zinc',s+.041,s+.065,2.029,y+.19,high-.4)
        bar(p,'Perfil',l,r,1.96,2.05,y+2.17,y+2.245)
        centre = l+length*(.125 if (k+j)%2 else .875)
        for i in range(5):
            s = centre-.29+i*.134
            bar(m,'Ocre',s,s+.064,1.81,1.94,y+.05,y+2.17,False)
            bar(n,'Miel',s,s+.028,1.78,1.83,y+.05,y+2.17,False)
        for i in range(8):
            s=l+.22+i*.34
            bar(n,'Siena',s,s+.056,.84,1.88,high-.083,high)
    finish(parts)


def windows(y,k):
    parts = p,m,n = layers(6,f'Huecos altos y quiebrasoles · {k}')
    for i,count in ((1,5),(2,4),(3,3),(5,8)):
        if i==5 and y<11:
            continue
        e = E[i]
        for j in range(count):
            s = (j+.5)*e.length/count
            party = i==5
            half = .78 if party else 1.06 if j%3 else .86
            z = y+(1.36 if party else .92)
            h = y+2.54
            d,b = (.115,.174) if party else (.147,.301)
            l,r = s-half,s+half
            e.plane(p,('Jade','Índigo','Agua')[(i+j+k)%3],l,r,b,z,h)
            for a in (l-.108,r):
                e.bar(p,'Ocre' if j%3==0 else 'Cal',a,a+.108,d,b+.025,z,h,False)
            e.bar(p,'Cal',l-.108,r+.108,d-.021,b+.025,z-.101,z)
            e.bar(p,'Marfil',l-.108,r+.108,.09 if party else .036,b+.025,h,h+.129)
            e.plane(p,'Perfil',s-.036,s+.036,b-.026,z,h)
            for a in (s-half*.5,s+half*.5):
                e.bar(m,'Perfil',a-.021,a+.021,b-.036,b,z,h,False)
            e.bar(m,'Petróleo',l,r,b-.066,b-.021,h-.39,h-.34)
            for a in (l,r-.043):
                e.bar(n,'Zinc',a,a+.043,d+.022,b,z,h,False)
            for a in (l+.09,s+.09):
                e.plane(n,'Velo',a,a+.098,b-.017,z+.06,h-.425)
            if not party:
                for a in range(3):
                    v=h-.16-a*.16
                    e.bar(m if not a else n,'Barro',l,r,.068,.211,v,v+.049)
                for a in range(5):
                    t=l+.18+a*(r-l-.36)/4
                    e.bar(n,'Petróleo',t,t+.032,.12,.16,z,z+.44,False)
                e.bar(n,'Petróleo',l,r,.107,.175,z+.44,z+.49)
    finish(parts)


def roof():
    parts = p,m,n = layers(7,'Pretiles y servicios')
    inner = inset(.23,party=.28)
    sides(p,'Cal',OUT,ROOF,ROOF+.71)
    sides(p,'Marfil',inner[::-1],ROOF,ROOF+.71)
    for i in range(len(OUT)):
        p.face('Arena',*((*v,ROOF+.71) for v in (OUT[i-1],OUT[i],inner[i],inner[i-1])))
    bar = F.bar
    bar(p,'Ocre',1.08,4.45,4.71,9.37,ROOF,TOP-.18,False)
    wall(p,'Ocre',F.xy(4.45,9.37),F.xy(1.08,9.37),ROOF,TOP-.18)
    bar(p,'Cal',.91,4.62,4.46,9.54,TOP-.18,TOP)
    F.plane(p,'Perfil',1.49,3.98,4.68,ROOF+.32,TOP-.45)
    for j in range(8):
        v=ROOF+.37+j*.146
        bar(m,'Petróleo',1.42,4.05,4.57,4.69,v,v+.071)
        bar(n,'Zinc',1.42,4.05,4.54,4.59,v,v+.021)
    for s,d in ((5.25,10.2),(5.25,13.2),(2.8,21.6)):
        bar(p,'Basalto',s,s+1.59,d,d+2.04,ROOF,ROOF+.24)
        bar(p,'Zinc',s+.09,s+1.5,d+.13,d+1.91,ROOF+.24,ROOF+1.13)
        bar(m,'Perfil',s+.21,s+1.38,d+.24,d+1.8,ROOF+1.13,ROOF+1.17)
        for i in range(10):
            t=d+.29+i*.153
            bar(n,'Zinc',s+.22,s+1.37,t,t+.037,ROOF+1.17,ROOF+1.21)
    for s in (4.84,5.01):
        bar(m,'Zinc',s,s+.089,9.08,22.69,ROOF+.12,ROOF+.215)
        for j in range(7):
            d=9.3+j*2.16
            bar(n,'Basalto',s-.024,s+.113,d,d+.18,ROOF,ROOF+.12)
    finish(parts)


def audit(tris):
    import shapely as sh
    counts,bounds = [],[]
    for lod in range(3):
        rows = [t for t in tris if t[3]<=lod]
        counts.append(len(rows))
        assert {t[1] for t in rows}==set(kit.GROUPS)
        pts = {v for face,*_ in rows for v in face}
        bounds.append([(min(q),max(q)) for q in zip(*pts)])
        assert min(E[5].sd(v)[1] for v in pts)>.07999
        assert all(len({tuple(round(c*100) for c in v) for v in face})==3 for face,*_ in rows)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert all(n<=b for n,b in zip(counts,(5500,11000,23000)))
    assert bounds[0][2]==(0,TOP)
    domain = Polygon(LOT)
    sh.prepare(domain)
    shapes = sh.convex_hull(sh.multipoints([[p[:2] for p in face] for face,*_ in tris]))
    bad = shapes[~sh.covers(domain,shapes)]
    assert not len(bad),(len(bad),bad[0])
    (a,c),(b,d),_ = bounds[0]
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=BASE,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = Path(__file__).with_suffix('.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See dunas.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1572284577 v1 | 5 levels total | height and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 33 threshold XZ ' + str(ENTRY['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (*F.xy(5.2,1.6),9),31
                view.view_rotation = Vector((-F.v,F.u,.08)).to_track_quat('-Z','Y')
    foundation()
    portico()
    structure()
    for k in range(4):
        active()
        y = FIRST+k*PITCH
        stair(y,k+2)
        gallery(y,k+2)
        if k:
            windows(y,k+2)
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
