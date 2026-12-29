"""Condominio Anayansi · C1. Estimated architecture on the single mapped outline."""
import json
from math import dist, isclose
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
from shapely import Polygon, MultiPoint

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
E = D['entrance']
GROUND, SILL = D['groundM'], D['foundationDepthM']
POD, PITCH, ROOF = D['podiumHeightM'], D['pitchM'], D['roofM']
TOP = D['heightM']
N = D['levels'] - D['podiumLevels']
assert isclose(POD, SILL + D['lobbyHeightM']) and isclose(ROOF, POD + N * PITCH)
assert isclose(TOP, ROOF + D['serviceHeightM'])
RING = [(x-X, Z-z) for x,z in PLAN['features'][PLAN['baseFeature']]['p'][:-1]]
LOT = Polygon(RING)
assert LOT.is_valid and LOT.exterior.is_ccw

COLLECTIONS = ('Cimiento y acceso', 'Zaguán y celosías', 'Losas de borde',
               'Muros y vanos', 'Carpintería', 'Balcones y quiebrasoles', 'Azotea técnica')
PALETTE = {
    'Marfil': ('Concrete','F8EFD4'), 'Intrados': ('Concrete','CDBFA7'),
    'Basalto': ('Concrete','605F58'), 'Arena': ('Concrete','D2BB96'),
    'Cubierta': ('Concrete','B4B2A2'), 'Piedra': ('Concrete','9C8E77'),
    'Crema': ('Paint','EADDBC'), 'Salvia': ('Paint','96AC95'),
    'Laurel': ('Paint','647F73'), 'Musgo': ('Paint','435F55'),
    'Ocre': ('Paint','D08B44'), 'Arcilla': ('Paint','A85B39'),
    'Miel': ('Paint','E7B264'), 'Bronce': ('Metal','584435'),
    'Grafito': ('Metal','34423E'), 'Latón': ('Metal','BC905A'),
    'Perla': ('Metal','E4DBBF'), 'Persiana': ('Metal','758378'),
    'Bahía': ('Glass','51747B'), 'Bruma': ('Glass','739392'),
    'Profundo': ('Glass','314F54'), 'Oliva': ('Glass','49685F')
}


class Edge:
    """Station along the way, then depth to its left in Blender XY."""
    def __init__(self, a, b):
        self.a, self.w = a, dist(a,b)
        self.u, self.v = [(y-x)/self.w for x,y in zip(a,b)]

    def xy(self, s, d):
        return self.a[0]+s*self.u-d*self.v, self.a[1]+s*self.v+d*self.u

    def panel(self, part, mat, a, b, d, lo, hi):
        assert a < b and lo < hi
        kit.wall(part,mat,self.xy(a,d),self.xy(b,d),lo,hi)

    def cheek(self, part, mat, s, d, e, lo, hi):
        kit.wall(part,mat,self.xy(s,d),self.xy(s,e),lo,hi)

    def shelf(self, part, mat, a, b, d, e, h):
        part.face(mat,*[(*self.xy(s,t),h) for s,t in ((a,d),(b,d),(b,e),(a,e))])

    def blade(self, part, mat, a, b, d, e, lo, hi):
        self.panel(part,mat,a,b,d,lo,hi)
        self.cheek(part,mat,a,e,d,lo,hi)
        self.cheek(part,mat,b,d,e,lo,hi)

    def block(self, part, mat, a, b, d, e, lo, hi, cap=None):
        part.prism(mat,[self.xy(a,d),self.xy(b,d),self.xy(b,e),self.xy(a,e)],lo,hi,cap)


SIDES = [Edge(a,b) for _,(a,b) in kit.edges(RING)]
F = SIDES[9]
C, DOOR = E['stationM'], E['doorDepthM']
L, R = C-E['widthM']/2, C+E['widthM']/2
assert dist(F.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-6
assert dist((-F.v,-F.u),E['inwardXZ']) < 1e-10


def inset(d):
    loop = []
    for i,f in enumerate(SIDES):
        prev = SIDES[i-1]
        k = d/(1+f.u*prev.u+f.v*prev.v)
        loop.append((f.a[0]-k*(prev.v+f.v), f.a[1]+k*(prev.u+f.u)))
    return loop


def limits(i, loop):
    f = SIDES[i]
    return tuple((x-f.a[0])*f.u+(y-f.a[1])*f.v for x,y in (loop[i],loop[(i+1)%len(loop)]))


def lid(part, mat, loop, h, down=False):
    part.face(mat,*[(*p,h) for p in (reversed(loop) if down else loop)])


def foundation():
    base = kit.Part(1,'Zapata y rampa de Avenida 5a Sur')
    lip, run = round(E['lipM']-GROUND,6), E['rampRunM']
    assert isclose(E['landingM'],GROUND+SILL)
    assert max(row[2] for row in PLAN['terrain']['apronXZHeightM']) < E['lipM']
    lid(base,'Basalto',RING,0,True)
    for i,(a,b) in kit.edges(RING):
        if i != 9:
            kit.wall(base,'Basalto',a,b,0,SILL)
    for a,b,h in [(0,L,SILL),(L,R,lip),(R,F.w,SILL)]:
        F.panel(base,'Basalto',a,b,0,0,h)
    # Cut only the rise. A single unbroken level slab continues under the door.
    cut = [F.xy(s,d) for s,d in [(L,0),(L,run),(R,run),(R,0)]]
    lid(base,'Arena',RING[:10]+cut+RING[10:],SILL)
    base.face('Arena',(*cut[0],lip),(*cut[3],lip),(*cut[2],SILL),(*cut[1],SILL))
    for s,sign in [(L,-1),(R,1)]:
        tri = [(*F.xy(s,0),lip),(*F.xy(s,0),SILL),(*F.xy(s,run),SILL)]
        base.face('Basalto',*tri[::sign])
    base.finish()


THICK = .26
HEAD = POD-THICK


def lobby():
    p = kit.Part(2,'Zaguán profundo y hojas de vidrio')
    m = kit.Part(2,'Mid Costillas de arcilla y paños laterales')
    n = kit.Part(2,'Near Juntas de bronce y listones de plafón')
    for s,t,sign in [(L,L-.38,1),(R,R+.38,-1)]:
        a,b = sorted((s,t))
        F.blade(p,'Ocre',a,b,.04,.36,.13,HEAD)
        F.cheek(p,'Salvia',s,*((.36,DOOR) if sign==1 else (DOOR,.36)),.13,HEAD)
        for j in range(6):
            d = .5+j*.85
            F.block(m,'Arcilla',s-.07,s+.07,d,d+.13,.14,HEAD)
            F.block(n,'Latón',s-.078,s+.078,d+.04,d+.07,.48,HEAD-.18)
        for j in range(3):
            F.blade(n,'Miel',a+.05+j*.10,a+.09+j*.10,.015,.04,.5,HEAD-.3)
    F.panel(p,'Profundo',L,R,DOOR,SILL,HEAD)
    for j in [-1,0,1]:
        s = C+1.08*j
        F.blade(p,'Latón',s-.042,s+.042,DOOR-.08,DOOR,SILL,HEAD)
    F.blade(p,'Bronce',L,R,DOOR-.1,DOOR,SILL+2.62,SILL+2.76)
    for j in [-1,1]:
        s = C+.16*j
        F.block(n,'Perla',s-.018,s+.018,DOOR-.16,DOOR,.99,1.82)
    F.block(p,'Arcilla',L,R,.08,DOOR-.12,3.53,HEAD)
    F.panel(m,'Miel',L,R,.055,3.56,3.64)
    for j in range(20):
        d = .18+j*.26
        F.block(n,'Bronce',L+.075,R-.075,d,d+.065,3.49,3.53)
    for obj in (p,m,n):
        obj.finish()


def podium():
    p = kit.Part(2,'Basamento estriado y paños retranqueados')
    m = kit.Part(2,'Mid Lamas horizontales y montantes')
    n = kit.Part(2,'Near Cantos de lamas y junquillos')
    loop = inset(.36)
    for i,f in enumerate(SIDES):
        start,end = limits(i,loop)
        spans = [(start,L),(R,end)] if i==9 else [(start,end)]
        for a,b in spans:
            if b-a < 2:
                f.panel(p,'Piedra',a,b,.36,SILL,HEAD)
                continue
            count = max(1,round((b-a)/3.35))
            step = (b-a)/count
            for k in range(count):
                x = a+step*k
                y = x+step
                grille = i==3 or (k+i)%3==0
                f.panel(p,'Basalto',x,y,.36,SILL,.78)
                f.panel(p,'Musgo' if grille else 'Profundo',x,y,.36,.78,3.48)
                f.panel(p,'Laurel',x,y,.36,3.48,HEAD)
                f.blade(p,'Arena',x+.04,x+.4,.07,.36,SILL,HEAD)
                f.blade(m,'Arcilla',x+.29,x+.36,.032,.07,.52,3.9)
                f.blade(p,'Intrados',x+.4,y,.13,.36,3.4,3.61)
                f.shelf(m,'Piedra',x+.4,y,.36,.13,3.4)
                if grille:
                    for j in range(15):
                        h = .86+j*.17
                        obj = p if j%4==0 else m
                        f.panel(obj,'Persiana',x+.4,y,.16,h,h+.087)
                        f.shelf(n,'Grafito',x+.4,y,.34,.16,h)
                        f.shelf(n,'Perla',x+.4,y,.16,.34,h+.087)
                else:
                    for j in (1,2):
                        s = x+.4+(step-.4)*j/3
                        f.blade(m,'Latón',s-.03,s+.03,.26,.36,.78,3.4)
                    f.block(n,'Bronce',x+.4,y,.19,.35,.74,.8)
                    f.blade(n,'Perla',x+.4,y,.23,.36,2.95,3.0)
    for obj in (p,m,n):
        obj.finish()


FACE = .20
WALL = inset(FACE)
# Station limits of individual recesses. Narrow jogs remain solid returns.
BAYS = {
    0: [(1.1,3.5), (4.25,6.3), (7.6,12.15,'gallery'), (13.15,15.65)],
    3: [(1.2,3.65), (4.35,6.6), (7.5,9.75), (11.55,12.85,'stair'),
        (14.65,16.9), (17.8,20.05), (20.75,23.2)],
    6: [(1.2,3.7), (4.7,9.25,'gallery'), (10.55,12.6), (13.35,15.75)],
    7: [(.94,4.25)],
    9: [(.72,5.12,'gallery'), (5.8,7.41), (8.36,9.97), (10.65,15.05,'gallery')],
    11: [(1,4.85)]
}


def slabs():
    for j in range(N+1):
        h = POD+j*PITCH
        p = kit.Part(3,f'Losa continua {j+1:02}')
        lid(p,'Intrados',RING,h-THICK,True)
        lid(p,'Cubierta' if j==N else 'Arena',RING,h)
        for _,(a,b) in kit.edges(RING):
            kit.wall(p,'Marfil',a,b,h-THICK,h)
        p.finish()


def opening(parts, f, a, b, kind, h, j, i, k):
    p,m,n = parts
    stair = kind=='stair'
    low = h+(.44 if stair else .86)
    high = h+2.59
    depth = .6 if stair else .46
    backing = 'Laurel' if stair else 'Salvia'
    glass = 'Profundo' if stair else ('Bahía','Oliva','Bruma','Bahía')[(k*3+i+j//3)%4]
    f.panel(p,backing,a,b,FACE,h,low)
    f.panel(p,backing,a,b,FACE,high,h+PITCH-THICK)
    f.panel(p,glass,a,b,depth,low,high)
    f.shelf(p,'Intrados',a,b,FACE,depth,low)
    f.shelf(p,'Musgo',a,b,depth,FACE,high)
    f.cheek(p,'Laurel',a,FACE,depth,low,high)
    f.cheek(p,'Laurel',b,depth,FACE,low,high)
    count = 2 if b-a<2 else 3 if b-a<3 else 4
    for l in range(1,count):
        s = a+(b-a)*l/count
        f.panel(m,'Perla',s-.027,s+.027,depth-.075,low,high)
        f.cheek(n,'Grafito',s-.027,depth,depth-.075,low,high)
        f.cheek(n,'Grafito',s+.027,depth-.075,depth,low,high)
    f.panel(m,'Grafito',a,b,depth-.09,high-.43,high-.38)
    f.blade(n,'Perla',a,b,.12,FACE,low-.09,low)
    f.shelf(n,'Marfil',a,b,.12,FACE,low)
    f.shelf(n,'Piedra',a,b,FACE,.12,low-.09)
    for s in [a,b-.047]:
        f.panel(n,'Grafito',s,s+.047,depth-.045,low,high)
    if stair:
        for l in range(7):
            z = low+.09+.29*l
            f.block(n,'Persiana',a,b,.26,.46,z,z+.082)
    elif i in (7,9,11):
        s = a if i==7 or (i==9 and k==1) else b-.115
        f.blade(m,'Ocre',s,s+.115,.04,FACE,h,h+PITCH-THICK)


def gallery(parts, rail, f, a, b, h, j, i, k):
    p,m,n = parts
    r,t,v = rail
    back,ceiling = 1.64,h+PITCH-THICK
    f.cheek(p,'Salvia',a,FACE,back,h,ceiling)
    f.cheek(p,'Laurel',b,back,FACE,h,ceiling)
    f.panel(p,'Profundo',a,b,back,h,ceiling)
    f.panel(m,'Musgo',a,b,back-.11,h+2.48,ceiling)
    for l in range(1,5):
        s = a+(b-a)*l/5
        f.panel(m,'Perla',s-.034,s+.034,back-.085,h,h+2.48)
        f.cheek(n,'Grafito',s-.034,back,back-.085,h,h+2.48)
        f.cheek(n,'Grafito',s+.034,back-.085,back,h,h+2.48)
    f.panel(n,'Latón',a,b,back-.1,h+2.06,h+2.12)
    for s in (a,b-.34):
        f.blade(n,'Laurel',s,s+.34,back-.16,back,h,ceiling)
    # Paired loggias exchange their shaded end every few storeys.
    left = ((j+1)//3+k+i)%2==0
    x,y = (a,a+.79) if left else (b-.79,b)
    f.panel(r,'Arcilla',x,y,.105,h,ceiling)
    f.cheek(t,'Arcilla',x,.19,.105,h,ceiling)
    f.cheek(t,'Arcilla',y,.105,.19,h,ceiling)
    kit.wall(v,'Ocre',f.xy(y,.19),f.xy(x,.19),h,ceiling)
    for l in range(5):
        s = x+.045+l*.15
        f.panel(t,'Miel' if l==0 else 'Ocre',s,s+.069,.028,h,ceiling)
        f.cheek(v,'Ocre',s,.105,.028,h,ceiling)
        f.cheek(v,'Arcilla',s+.069,.028,.105,h,ceiling)
    start,end = (y,b) if left else (a,x)
    f.panel(r,'Bronce',start,end,.087,h+1.02,h+1.11)
    f.panel(r,'Grafito',start,end,.105,h+.1,h+.16)
    f.shelf(t,'Latón',start,end,.087,.215,h+1.11)
    kit.wall(t,'Bronce',f.xy(end,.215),f.xy(start,.215),h+1.02,h+1.11)
    f.shelf(v,'Grafito',start,end,.215,.087,h+1.02)
    for l in range(33):
        s = start+.042+(end-start-.084)*l/32
        post = l%8==0
        width = .03 if post else .014
        obj = r if l%16==0 else t if l%2==0 else v
        f.panel(obj,'Bronce' if post else 'Perla',s-width,s+width,.125,h if post else h+.16,h+1.02)
        if post:
            f.cheek(v,'Grafito',s-width,.2,.125,h,h+1.02)
            f.cheek(v,'Grafito',s+width,.125,.2,h,h+1.02)
    f.shelf(v,'Perla',start,end,.105,.19,h+.16)
    for s in (start,end-.053):
        f.blade(v,'Bronce',s,s+.053,.05,.23,h,ceiling)


def elevations():
    for i,f in enumerate(SIDES):
        if i not in BAYS:
            p = kit.Part(4,f'Retorno {i:02}')
            for j in range(N):
                h = POD+j*PITCH
                f.panel(p,'Laurel' if i in (8,10) else 'Ocre',*limits(i,WALL),FACE,h,h+PITCH-THICK)
            p.finish()
            continue
        parts = [kit.Part(col,f'{level}{label} · frente {i:02}') for level,col,label in
                 [('',4,'Vanos'),('Mid ',5,'Montantes'),('Near ',5,'Vierteaguas')]]
        rail = [kit.Part(6,f'{level}Galerías · frente {i:02}') for level in ('','Mid ','Near ')] if any(len(b)>2 and b[2]=='gallery' for b in BAYS[i]) else []
        for j in range(N):
            h = POD+j*PITCH
            cursor,end = limits(i,WALL)
            for k,(a,b,*tag) in enumerate(BAYS[i]):
                kind = tag[0] if tag else 'window'
                mat = 'Ocre' if i==9 and k==2 else 'Crema'
                f.panel(parts[0],mat,cursor,a,FACE,h,h+PITCH-THICK)
                if kind=='gallery':
                    gallery(parts,rail,f,a,b,h,j,i,k)
                else:
                    opening(parts,f,a,b,kind,h,j,i,k)
                cursor = b
            f.panel(parts[0],'Crema',cursor,end,FACE,h,h+PITCH-THICK)
            if i==3:
                for s in (10.6,13.57):
                    f.blade(parts[1],'Arcilla',s,s+.23,.025,FACE,h,h+PITCH-THICK)
        for obj in parts+rail:
            obj.finish()


def roof():
    p = kit.Part(7,'Pretil continuo y caseta de escalera')
    m = kit.Part(7,'Mid Albardillas y bancos de ventilación')
    n = kit.Part(7,'Near Rejillas y tapas de mantenimiento')
    crest = ROOF+D['parapetM']
    outer,inner,trim = inset(.065),inset(.265),inset(.04)
    for i,(a,b) in kit.edges(outer):
        c,d = inner[i],inner[(i+1)%len(inner)]
        kit.wall(p,'Crema',a,b,ROOF,crest)
        kit.wall(p,'Piedra',d,c,ROOF,crest)
        lid(p,'Marfil',[a,b,d,c],crest)
        kit.wall(m,'Ocre',trim[i],trim[(i+1)%len(trim)],crest-.17,crest-.085)
    f = SIDES[3]
    f.block(p,'Laurel',9.85,14.55,1.6,7.6,ROOF,TOP-.24)
    f.block(p,'Marfil',9.62,14.78,1.37,7.83,TOP-.24,TOP,'Cubierta')
    f.panel(p,'Grafito',10.4,14,1.55,ROOF+.42,TOP-.58)
    for j in range(9):
        z = ROOF+.46+j*.15
        f.blade(m,'Persiana',10.4,14,1.43,1.55,z,z+.068)
        f.shelf(n,'Perla',10.4,14,1.43,1.55,z+.068)
    for x in (6.2,15.55):
        f.block(p,'Piedra',x,x+2.65,3,6.3,ROOF,ROOF+.38)
        for d in (3.17,4.79):
            f.block(m,'Persiana',x+.13,x+2.52,d,d+1.33,ROOF+.38,ROOF+1.44,'Grafito')
            for k in range(13):
                s = x+.22+k*.176
                f.block(n,'Perla',s,s+.065,d+.045,d+1.285,ROOF+1.44,ROOF+1.49)
    for obj in (p,m,n):
        obj.finish()


def audit(triangles):
    bounds, counts = [], []
    lot = LOT.buffer(.000005)
    for tier in range(3):
        rows = [row for row in triangles if row[3]<=tier]
        counts.append(len(rows))
        assert {r[1] for r in rows} == set(kit.GROUPS)
        vertices = {p for pts,*_ in rows for p in pts}
        bounds.append([(min(axis),max(axis)) for axis in zip(*vertices)])
        if tier<2:
            assert all(len({tuple(round(c*100) for c in p) for p in pts})==3 for pts,*_ in rows)
    print('Triangles', counts)
    assert counts[0]<counts[1]<counts[2] and all(n<=cap for n,cap in zip(counts,(5500,11000,23000)))
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2]==(0,TOP)
    assert lot.covers(MultiPoint({p[:2] for p in vertices}))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/'anayansi.blend',ROOT/'anayansi.glb'
    lon,lat = PLAN['projection']['originLonLat']
    dx,dz = PLAN['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See anayansi.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w386998665 v2 | 12 niveles totales | altura, fachada y acceso estimados'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Avenida 5a Sur | XZ estimado ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),69
    for assemble in (foundation,lobby,podium,slabs,elevations,roof):
        active()
        assemble()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    triangles = list(kit.geometry())
    assert audit(triangles)==placement
    kit.export(triangles)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
