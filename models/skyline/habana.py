"""P.H. Torre Habana, C1. Run with .venv-blender/bin/python -B.
© OpenStreetMap contributors ODbL-1.0. See habana.plan.json for the
revisions and DSM notices. Original estimated details only CC0 1.0.
"""
import json
from math import dist, ceil
from os import getenv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def active():
    local = HERE.parents[1] / '.cache/PAUSE'
    for marker in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Paused')


active()
import shapely as sh
import point as kit
from point import Part, edges, wall

P = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = P['base']
D = P['design']
G, PLINTH = D['groundM'], D['foundationDepthM']
FIRST, DECK, PITCH = D['firstSlabM'], D['podiumHeightM'], D['pitchM']
TOP = D['heightM']
ROOF = TOP - D['roofScreenM']
E = D['entrance']
LAND = round(E['landingM'] - G, 6)
DOOR, RUN = E['doorDepthM'], E['rampLengthM']
assert abs(FIRST + (D['podiumLevels']-1)*PITCH - DECK) < 1e-6
assert abs(DECK + (D['levels']-D['podiumLevels'])*PITCH - ROOF) < 1e-6

LABELS = ['Zócalo de cantera', 'Umbral de Avenida Cuba', 'Celosías del basamento',
          'Cornisas continuas', 'Paños escalonados', 'Logias en esquina', 'Linternas']
FINISH = {
    'Lava': ('Concrete','544e50'), 'Cantera': ('Concrete','997f70'),
    'Duna': ('Concrete','c3ab91'), 'Cubierta': ('Concrete','bcb4a6'),
    'Crema': ('Concrete','f3e5c9'), 'Porcelana': ('Paint','fff6e5'),
    'Arcilla': ('Paint','b56d60'), 'Concha': ('Paint','e1a28a'),
    'Rosa': ('Paint','edb6a0'), 'Sombra': ('Paint','75544b'),
    'Tinta': ('Metal','17383c'), 'Petróleo': ('Metal','206064'),
    'Jade': ('Metal','40847d'), 'Bronce': ('Metal','c99164'),
    'Marco': ('Metal','465352'), 'Vidrio': ('Glass','476571'),
    'Interior': ('Glass','253f48'), 'Reflejo': ('Glass','62828a'),
    'Bahía': ('Glass','365660')
}


def outline(key):
    pts = P['features'][P[key]]['p']
    assert pts[0] == pts[-1]
    ring = [(round(x-X,4), round(Z-z,4)) for x,z in pts[:-1]]
    return ring if sh.Polygon(ring).exterior.is_ccw else ring[:1]+ring[:0:-1]


class Bay:
    """s follows an anticlockwise facade. Depth increases into the building."""
    def __init__(self, a, b):
        self.a = a
        self.length = dist(a,b)
        self.u,self.v = [(y-x)/self.length for x,y in zip(a,b)]

    def at(self, s, d):
        x,y = self.a
        return x+s*self.u-d*self.v, y+s*self.v+d*self.u

    def station(self, p):
        return (p[0]-self.a[0])*self.u + (p[1]-self.a[1])*self.v

    def pane(self, part, mat, l,r,d,z,h):
        assert l < r and z < h
        wall(part,mat,self.at(l,d),self.at(r,d),z,h)

    def block(self, part, mat, l,r,d,b,z,h, cap=None):
        assert l < r and d < b
        part.prism(mat,[self.at(l,d),self.at(r,d),self.at(r,b),self.at(l,b)],z,h,cap)

    def fold(self, part, mat, l,r,d,b,z,h, side=None):
        self.pane(part,mat,l,r,d,z,h)
        wall(part,side or mat,self.at(l,b),self.at(l,d),z,h)
        wall(part,side or mat,self.at(r,d),self.at(r,b),z,h)


def bays(loop):
    return [Bay(a,b) for _,(a,b) in edges(loop)]


def inset(loop, depth, returns=None):
    lines = bays(loop)
    offsets = [(returns or {}).get(i,depth) for i in range(len(loop))]
    result = []
    for i,f in enumerate(lines):
        prev = lines[i-1]
        d = offsets[i]
        s = (offsets[i-1]-d*(prev.u*f.u+prev.v*f.v))/(prev.u*f.v-prev.v*f.u)
        result.append(f.at(s,d))
    assert sh.Polygon(result).is_valid and sh.Polygon(loop).contains(sh.Polygon(result))
    return result


def cap(part, mat, loop, z, reverse=False):
    for tri in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        pts = list(tri.exterior.coords)[:-1]
        if tri.exterior.is_ccw == reverse:
            pts.reverse()
        part.face(mat,*((*p,z) for p in pts))


def surround(part, loop, start, end, inside, outside, mat, lid):
    a,b = inset(loop,outside),inset(loop,inside)
    for i,(p,q) in edges(a):
        r,s = b[(i+1)%len(b)],b[i]
        wall(part,mat,p,q,start,end)
        wall(part,mat,r,s,start,end)
        part.face(lid,(*p,end),(*q,end),(*r,end),(*s,end))


LOT, TOWER = outline('baseFeature'),outline('towerFeature')
assert sh.Polygon(LOT).equals(sh.Polygon(outline('podiumFeature')))
FRONT = bays(LOT)[0]
C = FRONT.length/2
L, R = C-E['widthM']/2, C+E['widthM']/2
assert dist(FRONT.at(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-6
assert dist((-FRONT.v,-FRONT.u),E['inwardXZ']) < 1e-8


def base():
    p = Part(1,'Piedra escalonada sobre pendiente')
    m = Part(1,'Mid Juntas de la cantera')
    n = Part(1,'Near Despiece de basalto')
    f = FRONT
    cap(p,'Lava',LOT,0,True)
    # Continuous low sill. The notch is open from the edge to the door.
    a,b = f.at(L,0),f.at(R,0)
    c,d = f.at(R,RUN),f.at(L,RUN)
    cap(p,'Duna',[LOT[0],a,d,c,b]+LOT[1:],LAND)
    lip = round(P['terrain']['apronXZHeightM'][1][2] - G + .032, 2)
    apron = P['terrain']['apronXZHeightM']
    assert 0 < G+lip-max(row[2] for row in apron[:3]) < .02
    assert (LAND-lip)*DOOR*.05/RUN < .016
    wall(p,'Lava',a,b,0,lip)
    p.face('Crema',(*a,lip),(*b,lip),(*c,LAND),(*d,LAND))
    p.face('Cantera',(*a,lip),(*d,LAND),(*a,LAND))
    p.face('Cantera',(*b,lip),(*b,LAND),(*c,LAND))
    wall(p,'Lava',LOT[0],a,0,LAND)
    wall(p,'Lava',b,LOT[1],0,LAND)
    shell = inset(LOT,.48)
    for i,(u,v) in edges(LOT):
        if not i:
            continue
        wall(p,'Lava',u,v,0,LAND)
        j = (i+1)%len(LOT)
        g = Bay(shell[i],shell[j])
        w = g.length
        for k in range(5):
            z = LAND+(PLINTH-LAND)*k/5
            h = LAND+(PLINTH-LAND)*(k+1)/5
            g.pane(p,['Lava','Cantera','Cantera','Duna','Cantera'][k],0,w,0,z,h)
            g.pane(m,'Lava',.03,w-.03,-.018,h-.036,h)
            for t in range(ceil(w/1.6)):
                s = (t+.25+.5*(k%2))*w/ceil(w/1.6)
                g.pane(n,'Sombra',s,s+.026,-.018,z,h-.036)
        g.pane(p,'Interior',0,w,0,PLINTH,FIRST-.24)
        for k in range(ceil(w/3.6)):
            s = (k+.5)*w/ceil(w/3.6)
            g.fold(p,'Duna',s-.21,s+.21,-.37,0,LAND,FIRST-.24,'Cantera')
            for t in (-.63,.63):
                g.pane(m,'Bronce',s+t-.033,s+t+.033,-.04,PLINTH,FIRST-.24)
        g.pane(m,'Marco',.02,w-.02,-.032,FIRST-1,FIRST-.91)
        g.pane(n,'Bronce',.02,w-.02,-.047,PLINTH+.07,PLINTH+.11)
    p.finish()
    m.finish()
    n.finish()


def entrance():
    p = Part(2,'Pórtico y puertas retranqueadas')
    m = Part(2,'Mid Carpintería de bronce')
    n = Part(2,'Near Intradós y tiradores')
    f = FRONT
    shell = inset(LOT,.48)
    hi = FIRST-.24
    for l,r in ((f.station(shell[0]),L),(R,f.station(shell[1]))):
        f.pane(p,'Bahía',l,r,.48,LAND,hi)
        f.pane(p,'Cantera',l,r,.45,LAND,1.15)
        f.pane(p,'Tinta',l,r,.44,4.05,4.21)
        for k in range(1,6):
            s = l+(r-l)*k/6
            if k in (2,4):
                f.fold(p,'Crema',s-.19,s+.19,.08,.48,LAND,hi,'Concha')
                f.pane(n,'Bronce',s-.04,s+.04,.066,LAND,hi)
            else:
                f.fold(m,'Marco',s-.044,s+.044,.37,.48,1.15,hi)
    wall(p,'Concha',f.at(L,.48),f.at(L,DOOR),LAND,hi)
    wall(p,'Concha',f.at(R,DOOR),f.at(R,.48),LAND,hi)
    f.pane(p,'Interior',L,R,DOOR,LAND,hi)
    for s in (L,R):
        l,r = (s-.43,s) if s==L else (s,s+.43)
        f.block(p,'Arcilla',l,r,.03,.47,LAND,hi)
        f.pane(m,'Bronce',l+.06,r-.06,.016,LAND,hi)
    f.block(p,'Crema',L-.52,R+.52,.02,DOOR,3.79,4.08)
    f.pane(p,'Petróleo',L,R,.49,4.08,hi)
    for k in range(11):
        s = L+.15+k*.33
        f.fold(m,'Jade',s-.036,s+.036,.21,.49,4.08,hi)
    for s in (C-1.18,C,C+1.18):
        f.pane(p,'Bronce',s-.041,s+.041,DOOR-.04,LAND,3.15)
    f.pane(p,'Marco',L,R,DOOR-.05,3.15,3.27)
    for s in (C-.14,C+.14):
        f.block(n,'Bronce',s-.025,s+.025,DOOR-.15,DOOR-.06,1.28,2.06)
    for k in range(13):
        t = .16+k*.26
        f.block(n,'Cantera',L,R,t,t+.095,3.74,3.79)
    p.finish()
    m.finish()
    n.finish()


def podium():
    shell = inset(LOT,.52)
    for storey in range(D['podiumLevels']):
        h = FIRST + storey*PITCH
        slab = Part(4,f'Bandeja del podio {storey+1}')
        slab.prism('Crema',LOT,h-.24,h,'Cubierta')
        slab.finish()
        if not storey:
            continue
        z = h-PITCH
        p = Part(3,f'Galería ventilada {storey+1}')
        m = Part(3,f'Mid Lamas horizontales {storey+1}')
        n = Part(3,f'Near Dientes de sombra {storey+1}')
        for i,f in enumerate(bays(shell)):
            w = f.length
            count = ceil(w/4.7)
            f.pane(p,'Tinta',0,w,0,z,h-.24)
            f.pane(p,'Concha',0,w,-.12,z,z+.63)
            for k in range(count):
                l,r = k*w/count,(k+1)*w/count
                f.fold(p,'Crema',l+.03,l+.39,-.43,0,z,h-.24,'Duna')
                f.pane(m,'Marco',(l+r)/2+.16,(l+r)/2+.24,-.05,z+.63,h-.24)
                for j in (1,2,3):
                    s = l+.41+(r-l-.41)*j/4
                    f.pane(n,'Jade',s-.023,s+.023,-.061,z+.63,h-.24)
            for k in range(10):
                y = z+.74+k*.22
                mat = 'Petróleo' if (i+storey)%3 else 'Jade'
                f.pane(m if k%2 else p,mat,.025,w-.025,-.21,y,y+.108)
                n.face('Jade',(*f.at(.025,-.21),y+.108),(*f.at(w-.025,-.21),y+.108),
                       (*f.at(w-.025,-.065),y+.16),(*f.at(.025,-.065),y+.16))
        p.finish()
        m.finish()
        n.finish()


WALLS = inset(TOWER,.4,{7:1.6,8:1.6,9:1.6})
PLATE = inset(TOWER,.025)
EDGE = bays(TOWER)


def glazing(f,p,m,n,l,r,d,z,h,shade):
    """Inset window with splayed cheeks, projecting sill and fine transom."""
    f.pane(p,shade,l,r,d-.018,z+.66,h-.25)
    for s in (l,r):
        f.fold(m,'Duna',s-.065,s+.065,d-.24,d,z,h,'Arcilla')
    count = ceil((r-l)/1.45)
    for j in range(1,count):
        s = l+j*(r-l)/count
        f.pane(p if j==1 and r-l>2.2 else m,'Marco',s-.035,s+.035,d-.078,z+.66,h-.25)
        f.pane(n,'Bronce',s-.018,s+.018,d-.095,z+.66,h-.25)
    f.pane(n,'Marco',l,r,d-.069,h-.74,h-.68)
    f.block(n,'Crema',l-.08,r+.08,d-.29,d-.02,z+.57,z+.66)


def corner(i,f,p,m,n,z,h,floor):
    # Corner galleries turn around both ends of the Cuba elevation.
    # Set the shutter field on alternating sides of each loggia.
    rails = inset(TOWER,.155)
    inner = inset(TOWER,.265)
    a = f.station(rails[i])
    b = f.station(rails[(i+1)%10])
    w = f.length
    spans = {7:[(w-4.42,b)],8:[(a,4.79),(w-4.79,b)],9:[(a,4.42)]}[i]
    for j,(l,r) in enumerate(spans):
        outer_left = (i==9 or (i==8 and j==0))
        # Two mitred rails wrap the corner, tied back at the oriel jamb.
        v0,v1 = f.at(l,.155),f.at(r,.155)
        v2 = f.at(r,.49) if outer_left else inner[(i+1)%10]
        v3 = inner[i] if outer_left else f.at(l,.49)
        for low,high,mat in ((z,z+.82,'Porcelana'),(z+1.01,z+1.12,'Crema')):
            wall(p,mat,v0,v1,low,high)
            wall(p,'Duna',v2,v3,low,high)
            wall(p,mat,*( (v1,v2) if outer_left else (v3,v0) ),low,high)
            p.face(mat,(*v0,high),(*v1,high),(*v2,high),(*v3,high))
        m.face('Duna',*((v[0],v[1],z+1.01) for v in (v3,v2,v1,v0)))
        for k in range(6):
            s = l+(r-l)*(k+.5)/6
            f.pane(p if k in (0,3,5) else m,'Marco',s-.026,s+.026,.192,z+.82,z+1.01)
            f.pane(n,'Duna',s-.012,s+.012,.14,z+.045,z+.79)
        f.pane(n,'Concha',l,r,.136,z+.065,z+.105)
        s = l+.43 if outer_left else r-.43
        f.fold(p,'Crema',s-.14,s+.14,.27,.68,z,h,'Duna')
        centre = (l+r)/2 + (-.43 if (floor//2+j+i)%2 else .43)
        left,right = centre-.64,centre+.64
        f.fold(p,'Petróleo',left,right,.33,.47,z+1.12,h,'Tinta')
        f.pane(n,'Tinta',left,right,.311,z+1.12,z+1.16)
        f.pane(n,'Tinta',left,right,.311,h-.04,h)
        f.pane(m,'Tinta',left+.06,right-.06,.302,z+1.18,h-.06)
        for k in range(10):
            y = z+1.22+.169*k
            f.pane(n if k%2 else m,'Jade',left+.06,right-.06,.27,y,y+.063)
            n.face('Petróleo',(*f.at(left+.06,.27),y+.063),(*f.at(right-.06,.27),y+.063),
                   (*f.at(right-.06,.305),y+.103),(*f.at(left+.06,.305),y+.103))


def tower():
    for floor in range(D['podiumLevels'],D['levels']):
        z = DECK + (floor-D['podiumLevels'])*PITCH
        top = z+PITCH
        h = top-.235
        tag = f'{floor+1:02}'
        slab = Part(4,'Cornisa '+tag)
        slab.prism('Crema',PLATE,h,top,'Cubierta')
        slab.finish()
        p = Part(5,'Muros y vanos '+tag)
        m = Part(5,'Mid Jambas y perfiles '+tag)
        n = Part(5,'Near Vierteaguas '+tag)
        g = Part(6,'Logias y postigos '+tag)
        gm = Part(6,'Mid Barandas y bastidores '+tag)
        gn = Part(6,'Near Lamas y montantes '+tag)
        for i,f in enumerate(EDGE):
            a = f.station(WALLS[i])
            b = f.station(WALLS[(i+1)%10])
            shade = ('Bahía','Vidrio','Interior','Reflejo')[(floor+2*i)%4]
            if i<7:
                f.pane(p,'Rosa' if i%2 else 'Crema',a,b,.4,z,h)
                count = 2 if i==0 else 1
                for k in range(count):
                    s = a+(k+.5)*(b-a)/count
                    half = min(1.37,(b-a)/count*.31)
                    glazing(f,p,m,n,s-half,s+half,.4,z,h,shade)
                continue
            w = f.length
            f.pane(p,'Concha',a,b,1.6,z,h)
            corner(i,f,g,gm,gn,z,h,floor)
            # Recessed sliding doors behind the corner screens.
            for l,r in {7:[(w-4.35,b-.22)],8:[(a+.22,4.62),(w-4.62,b-.22)],
                        9:[(a+.22,4.35)]}[i]:
                f.pane(g,'Interior',l,r,1.575,z+.06,h-.21)
                for t in (0,.33,.67,1):
                    s = l+t*(r-l)
                    f.pane(gm,'Bronce',s-.033,s+.033,1.51,z+.06,h-.21)
                f.pane(gn,'Marco',l,r,1.53,h-.64,h-.58)
            l,r = {7:(a+.2,w-4.42),8:(4.79,w-4.79),9:(4.42,b-.23)}[i]
            f.fold(p,'Rosa',l,r,.43,1.6,z,h,'Arcilla')
            count = {7:1,8:2,9:4}[i]
            step = (r-l)/count
            for k in range(count):
                u,v = l+k*step,l+(k+1)*step
                glazing(f,p,m,n,u+.31,v-.31,.43,z,h,shade if k%2==0 else 'Vidrio')
                if i==8 or k%2==0:
                    f.fold(p,'Porcelana',u+.03,u+.21,.07,.43,z,h,'Duna')
                else:
                    f.fold(m,'Crema',u+.03,u+.21,.07,.43,z,h,'Duna')
                f.pane(n,'Petróleo',u+.32,v-.32,.38,z+.28,z+.48)
            f.fold(p,'Porcelana',r-.21,r-.03,.07,.43,z,h,'Duna')
        for part in (p,m,n,g,gm,gn):
            part.finish()


def crown():
    p = Part(7,'Pretil y linternas escalonadas')
    m = Part(7,'Mid Persianas de cubierta')
    n = Part(7,'Near Rejillas y albardillas')
    surround(p,TOWER,ROOF,ROOF+.87,.32,.09,'Crema','Porcelana')
    f = EDGE[9]
    for i,(l,r,d,b,rise) in enumerate(((4,9.4,4,8.6,2.5),(9.65,13.4,4.35,8.2,1.91),
                                       (13.65,16.25,4.7,7.6,1.46))):
        h = ROOF+rise
        f.block(p,'Concha',l,r,d,b,ROOF,h-.48)
        f.block(p,'Tinta',l+.18,r-.18,d+.18,b-.18,h-.48,h-.15)
        f.block(p,'Crema',l-.12,r+.12,d-.12,b+.12,h-.15,h,'Cubierta')
        loop = [f.at(l,d),f.at(r,d),f.at(r,b),f.at(l,b)]
        for e in bays(loop):
            for j in range(3):
                y = h-.44+j*.096
                e.pane(m,'Jade',.2,e.length-.2,.094,y,y+.042)
            for j in range(5):
                s = .21+j*(e.length-.42)/4
                e.fold(n,'Bronce',s-.032,s+.032,.05,.18,h-.48,h-.15)
        if i==0:
            f.pane(p,'Petróleo',l+.48,l+1.57,d-.024,ROOF,h-.56)
    for i in range(3):
        l = 5+i*1.58
        f.block(p,'Marco',l,l+1.34,10,11.08,ROOF,ROOF+.98,'Duna')
        for k in range(6):
            s = l+.12+.2*k
            f.block(n,'Tinta',s,s+.12,10.1,10.98,ROOF+.98,ROOF+1.01)
    p.finish()
    m.finish()
    n.finish()


def audit(tris):
    counts, limits = [], []
    for tier in range(3):
        rows = [row for row in tris if row[3]<=tier]
        counts.append(len(rows))
        coords = {p for pts,*_ in rows for p in pts}
        limits.append([(min(ax),max(ax)) for ax in zip(*coords)])
        assert {row[1] for row in rows} == set(kit.GROUPS)
        assert all(len({tuple(round(c*100) for c in p) for p in pts})==3 for pts,*_ in rows)
    print('Triangles',counts)
    assert limits[0]==limits[1]==limits[2] and limits[0][2]==(0,TOP)
    for ring,lo,tolerance in ((LOT,-1,.000005),(TOWER,DECK+.001,-.009)):
        domain = sh.Polygon(ring).buffer(tolerance)
        sh.prepare(domain)
        xy = [[p[:2] for p in pts] for pts,*_ in tris if max(p[2] for p in pts)>lo]
        shapes = sh.convex_hull(sh.multipoints(xy))
        bad = shapes[~sh.covers(domain,shapes)]
        assert not len(bad),(len(bad),bad[0])
    assert counts[0]<counts[1]<counts[2]
    assert all(a<=b for a,b in zip(counts,(5500,11000,23000))),counts
    (l,r),(s,t),_ = limits[0]
    return dict(id=P['id'],x=X,z=Z,groundM=G,heightM=TOP,foundationDepthM=PLINTH,
                bounds=[round(v,4) for v in (X+l,Z-t,X+r,Z-s)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = HERE / (P['id']+'.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = P['title'],0,FINISH
    kit.CREDIT = ' '.join((P['credit'],P['terrain']['credit'],P['terrain']['disclaimer'],
                           P['originalDetails'],'See habana.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1086997955 v2, w1570972064 and w1570972065 v1 | 16 levels including 3 podium | height and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {G} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Avenida Cuba threshold XZ ' + str(E['xz'])
    scene['BaseMetres'] = G
    for i,label in enumerate(LABELS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),82
                view.view_rotation = Vector((-.70,.71,-.15)).to_track_quat('-Z','Y')
    for assemble in (base,entrance,podium,tower,crown):
        active()
        assemble()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris)==placement
    kit.export(tris)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
