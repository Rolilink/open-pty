"""P.H. Nuovo · C1. Run with .venv-blender/bin/python -B.

Plan © OpenStreetMap contributors ODbL-1.0. See nuovo.plan.json for
the three ways, adjusted ground samples and notices. Architectural details,
heights and the north entrance are estimates. Dimensions in metres.
"""
import json
from math import dist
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
from shapely import Polygon, MultiPoint, constrained_delaunay_triangles

PLAN = json.loads((ROOT / 'nuovo.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
GROUND, PLINTH = D['groundM'], D['foundationDepthM']
FIRST, PITCH, DECK = D['firstSlabM'], D['pitchM'], D['podiumHeightM']
TOP = D['heightM']
ROOF = TOP - D['roofScreenM']
ENTRY = D['entrance']
LAND = round(ENTRY['landingM'] - GROUND, 6)
COLLECTIONS = ('Cimiento y umbral', 'Pórtico de calle 42', 'Celosías del podio',
               'Terraza y alero', 'Torre escalonada', 'Quiebrasoles y galerías',
               'Pretil y equipos')
PALETTE = {
    'Marfil': ('Paint', 'f6efdd'), 'Lino': ('Paint', 'e1d7c1'),
    'Concha': ('Paint', 'fff8e9'), 'Dintel': ('Paint', 'aaa394'),
    'Piedra': ('Concrete', 'b6a994'), 'Basalto': ('Concrete', '736e66'),
    'Loseta': ('Concrete', 'c9bfae'), 'Intrados': ('Concrete', '867e73'),
    'Azotea': ('Concrete', 'a09c90'), 'Umbral': ('Concrete', 'dacdb6'),
    'Humo': ('Glass', '436073'), 'Bahía': ('Glass', '547789'),
    'Bruma': ('Glass', '658495'), 'Tinta': ('Glass', '253e50'),
    'Zaguán': ('Glass', '172c38'), 'Antepecho': ('Glass', '78929a'),
    'Bronce': ('Metal', '9c6945'), 'Canto': ('Metal', 'd5a777'),
    'Pátina': ('Metal', '614534'), 'Óxido': ('Metal', '805838'),
    'Grafito': ('Metal', '343636'), 'Sombra': ('Metal', '252e32'),
    'Aluminio': ('Metal', 'aca69a')
}


def outline(key):
    points = [(x-X, Z-z) for x, z in PLAN['features'][PLAN[key]]['p'][:-1]]
    if not Polygon(points).exterior.is_ccw:
        points = points[:1] + points[:0:-1]
    return points


MAIN, SHAFT = outline('baseFeature'), outline('towerFeature')
LOT, UPPER = Polygon(MAIN), Polygon(SHAFT)
assert LOT.symmetric_difference(UPPER.union(Polygon(outline('podiumFeature')))).area < 1e-6
assert abs(FIRST + (D['podiumLevels']-1)*PITCH - DECK) < 1e-6
assert abs(DECK + (D['levels']-D['podiumLevels'])*PITCH - ROOF) < 1e-6


class Edge:
    """Positive distance follows the CCW outline. Positive depth goes inside."""
    def __init__(self, a, b):
        self.a = a
        self.w = dist(a, b)
        self.u, self.v = [(y-x)/self.w for x, y in zip(a, b)]

    def xy(self, s, d):
        return (self.a[0]+s*self.u-d*self.v, self.a[1]+s*self.v+d*self.u)

    def panel(self, part, mat, l, r, d, low, high):
        kit.wall(part, mat, self.xy(l,d), self.xy(r,d), low, high)

    def block(self, part, mat, l, r, d, back, low, high, side=None, cap=None):
        assert l < r and d < back and low < high
        corners = [self.xy(x,y) for x,y in ((l,d),(r,d),(r,back),(l,back))]
        if side is None:
            part.prism(mat, corners, low, high, cap)
        else:
            # Folded U sections terminate against the recessed wall.
            for i in (3,0,1):
                kit.wall(part, side if i else mat, corners[i], corners[(i+1)%4], low, high)
            if cap:
                part.face(cap, *((*p,high) for p in corners))
                part.face(side, *((*p,low) for p in reversed(corners)))


def frames(ring):
    return [Edge(a,b) for _,(a,b) in kit.edges(ring)]


BASE, TOWER = frames(MAIN), frames(SHAFT)
FRONT = BASE[5]
assert dist(FRONT.xy(FRONT.w/2,ENTRY['doorDepthM']),
            (ENTRY['xz'][0]-X,Z-ENTRY['xz'][1])) < 1e-5


def inset(edges, depth):
    # Intersect adjacent offset lines even at the four re-entrant corners.
    pts = []
    for i,e in enumerate(edges):
        prev = edges[i-1]
        scale = depth / (1+e.u*prev.u+e.v*prev.v)
        pts.append((e.a[0]-scale*(e.v+prev.v), e.a[1]+scale*(e.u+prev.u)))
    return pts


def wrap(part, mat, loop, lo, hi):
    for _,(a,b) in kit.edges(loop):
        kit.wall(part, mat, a,b,lo,hi)


def shelf(part, mat, outer, inner, h, down=False):
    for i in range(len(outer)):
        quad = (outer[i-1],outer[i],inner[i],inner[i-1])
        part.face(mat, *((*p,h) for p in (quad[::-1] if down else quad)))


def lid(part, mat, loop, h, down=False):
    for tri in constrained_delaunay_triangles(Polygon(loop)).geoms:
        ring = tri.exterior
        xy = list(ring.coords)[:-1]
        part.face(mat, *((*p,h) for p in (xy[::-1] if ring.is_ccw == down else xy)))


def slab(part, edges, depth, recess, lo, hi, mat='Marfil'):
    rim, inner = inset(edges,depth), inset(edges,recess)
    shelf(part,'Intrados',rim,inner,lo,True)
    wrap(part,mat,rim,lo,hi)
    shelf(part,'Loseta',rim,inner,hi)


def foundation():
    foot = kit.Part(1,'Zócalo continuo y paso rebajado')
    e, m, door = FRONT, FRONT.w/2, ENTRY['doorDepthM']
    l,r = m-1.8,m+1.8
    lid(foot,'Basalto',MAIN,0,True)
    for i,(a,b) in kit.edges(MAIN):
        if i != 5:
            kit.wall(foot,'Piedra',a,b,0,PLINTH)
    e.panel(foot,'Piedra',0,l,0,0,PLINTH)
    e.panel(foot,'Piedra',r,e.w,0,0,PLINTH)
    cut = [e.xy(s,d) for s,d in ((l,0),(l,door),(r,door),(r,0))]
    lid(foot,'Loseta',MAIN[:6]+cut+MAIN[6:],PLINTH)
    # A shallow approach meets the adjusted surface across its whole width.
    heights = [round(p[2]-GROUND+.025,6) for p in PLAN['terrain']['apronXZHeightM']]
    for j,s in enumerate((l,m)):
        a,b = e.xy(s,0),e.xy(s+1.8,0)
        u,v = e.xy(s,2.3),e.xy(s+1.8,2.3)
        foot.face('Basalto',(*a,0),(*b,0),(*b,heights[j+1]),(*a,heights[j]))
        foot.face('Umbral',(*a,heights[j]),(*b,heights[j+1]),(*v,LAND),(*u,LAND))
    foot.face('Umbral', *((*e.xy(s,d),LAND) for s,d in ((l,2.3),(r,2.3),(r,door),(l,door))))
    for s,h,sign in ((l,heights[0],1),(r,heights[-1],-1)):
        side = [(*e.xy(s,d),z) for d,z in ((0,h),(2.3,LAND),(door,LAND),(door,PLINTH),(0,PLINTH))]
        foot.face('Basalto',*side[::sign])
    foot.finish()


def arrival():
    wall = kit.Part(2,'Vestíbulo y soportales')
    trim = kit.Part(2,'Mid Montantes de calle')
    fine = kit.Part(2,'Near Despieces del pórtico')
    e, m, door = FRONT, FRONT.w/2, ENTRY['doorDepthM']
    lobby = inset(BASE,1.42)
    for i,(a,b) in kit.edges(lobby):
        if i == 5:
            kit.wall(wall,'Tinta',a,e.xy(m-4.2,1.42),PLINTH,FIRST)
            kit.wall(wall,'Tinta',e.xy(m+4.2,1.42),b,PLINTH,FIRST)
        else:
            kit.wall(wall,'Humo' if i in (0,3) else 'Tinta',a,b,PLINTH,FIRST)
        f = BASE[i]
        bays = max(1,round(f.w/4.2))
        for j in range(1,bays):
            s = f.w*j/bays
            if i == 5 and abs(s-m)<5:
                continue
            f.block(wall,'Lino',s-.23,s+.23,.38,1.43,PLINTH,FIRST-.46,'Piedra')
            for dx in (-1.37,1.37):
                f.block(trim,'Canto',s+dx-.04,s+dx+.04,1.31,1.43,PLINTH,FIRST-.46,'Bronce')
            f.panel(fine,'Aluminio',s-1.81,s+1.81,1.29,4.35,4.43)
    # Wide bronze-lined recess with a narrower flush threshold.
    for sign in (-1,1):
        s = m+sign*4.2
        a,b = e.xy(s,1.42),e.xy(s,door)
        kit.wall(wall,'Pátina',*( (a,b) if sign<0 else (b,a) ),PLINTH,FIRST)
        e.block(wall,'Marfil',s-.39,s+.39,.15,1.48,PLINTH,FIRST-.46,'Lino')
        for j in range(5):
            x = s+.12*(j-2)
            e.block(trim,'Canto',x-.029,x+.029,.10,.16,PLINTH+.1,FIRST-.51,'Bronce')
        for j in range(9):
            d = 1.57+j*.25
            e.block(fine,'Bronce',s-.055,s+.055,d,d+.06,PLINTH,FIRST-.5)
    for l,r,lo in ((-4.2,-1.8,PLINTH),(-1.8,1.8,LAND),(1.8,4.2,PLINTH)):
        e.panel(wall,'Zaguán',m+l,m+r,door,lo,FIRST)
    for x in (-3,-1.8,0,1.8,3):
        e.block(wall,'Canto',m+x-.055,m+x+.055,door-.16,door,
                LAND if abs(x)<=1.8 else PLINTH,FIRST-.49,'Bronce')
    e.block(wall,'Bronce',m-4.2,m+4.2,door-.19,door,LAND+2.85,LAND+3.02,'Pátina')
    e.block(wall,'Bronce',m-5.06,m+5.06,.035,door,4.84,5.21,'Pátina','Óxido')
    e.block(trim,'Canto',m-4.99,m+4.99,.018,.06,4.87,4.95,'Bronce')
    for j in range(-15,16):
        x = m+j*.26
        e.block(fine,'Óxido',x-.034,x+.034,.27,door-.21,4.78,4.85)
    for s in (m-.22,m+.22):
        e.block(fine,'Canto',s-.024,s+.024,door-.24,door,LAND+.78,LAND+1.83)
    for part in (wall,trim,fine):
        part.finish()


def podium():
    base = kit.Part(3,'Entrepiso y montantes de piedra')
    screens = kit.Part(3,'Lamas de bronce')
    secondary = kit.Part(3,'Mid Lamas intermedias y costillas')
    blades = kit.Part(3,'Near Retornos de lama y aletas')
    cornice = kit.Part(4,'Terraza sobre podio y vuelo perimetral')
    lip = kit.Part(4,'Mid Perfil de goterón')
    shadow = inset(BASE,1.06)
    wrap(base,'Sombra',shadow,FIRST,DECK-.62)
    slab(base,BASE,.09,1.42,FIRST-.46,FIRST)
    lid(base,'Intrados',inset(BASE,1.42),FIRST-.46,True)
    for j in range(1,D['podiumLevels']-1):
        h = FIRST+j*PITCH
        slab(base,BASE,.28,1.06,h-.30,h,'Lino')
    slab(cornice,BASE,.025,1.06,DECK-.62,DECK)
    lid(cornice,'Loseta',shadow,DECK)
    wrap(lip,'Bronce',inset(BASE,.016),DECK-.53,DECK-.44)
    slab(cornice,BASE,.17,1.06,DECK-.94,DECK-.78,'Lino')
    # Return the stone piers around the four external corners, leaving
    # continuous screens across the almost straight intermediate nodes.
    for j in (0,1,3,4):
        for f,x in ((BASE[j],1.01),(BASE[j-1],BASE[j-1].w-1.01)):
            f.block(base,'Lino',x-.19,x+.19,.155,1.08,FIRST,DECK-.62,'Piedra')
            f.block(secondary,'Bronce',x-.065,x+.065,.118,.17,FIRST,DECK-.63,'Pátina')
            f.block(base,'Piedra',x-.22,x+.22,.49,1.44,PLINTH,FIRST-.46,'Basalto')
    for i,e in enumerate(BASE):
        n = max(1,round(e.w/4.21))
        for j in range(1,n):
            s = j*e.w/n
            w = .19 if j%3 else .32
            e.block(base,'Marfil',s-w,s+w,.13,1.07,FIRST,DECK-.62,'Piedra')
            for x in (s-w-.11,s+w+.11):
                e.block(secondary,'Canto',x-.043,x+.043,.23,1.07,FIRST,DECK-.63,'Pátina')
        for j in range(n):
            s = (j+.5)*e.w/n
            e.block(secondary,'Óxido',s-.06,s+.06,.49,1.07,FIRST,DECK-.63,'Grafito')
            for dx in (-.93,.93):
                if 1.1 < s+dx < e.w-1.1:
                    e.block(blades,'Bronce',s+dx-.034,s+dx+.034,.56,1.07,FIRST,DECK-.95,'Grafito')
        l = 1.06 if i in (0,1,3,4) else 0
        r = e.w-(1.06 if i in (0,2,3,6) else 0)
        for j in range(D['podiumLevels']-1):
            floor = FIRST+j*PITCH
            for k in range(9 if j<7 else 7):
                h = floor+.23+k*.291
                part = (screens,secondary,blades)[k%3]
                # Inclined slats, with the upper edge turned back into shadow.
                d = .35 if k%3==0 else .41
                mat = ('Bronce','Óxido','Canto')[k%3]
                part.face(mat,(*e.xy(l,d),h),(*e.xy(r,d),h),
                          (*e.xy(r,d+.17),h+.16),(*e.xy(l,d+.17),h+.16))
                blades.face('Pátina',(*e.xy(l,d+.17),h-.04),(*e.xy(r,d+.17),h-.04),
                            (*e.xy(r,d),h),(*e.xy(l,d),h))
    for part in (base,screens,secondary,blades,cornice,lip):
        part.finish()


BAYS = (2,3,0,5,0,6,2,0,3,12,2,0)
RECESS = 1.12


def tower():
    glass = kit.Part(5,'Paños de vidrio y testeros')
    line = inset(TOWER,RECESS)
    for i,(a,b) in kit.edges(line):
        n = BAYS[i]
        if not n:
            kit.wall(glass,'Lino',a,b,DECK,ROOF)
            continue
        e = TOWER[i]
        seams = [a] + [e.xy(e.w*j/n,RECESS) for j in range(1,n)] + [b]
        for j,(p,q) in enumerate(zip(seams,seams[1:])):
            mat = ('Bahía','Humo','Bruma','Humo','Bahía','Tinta')[j%6]
            kit.wall(glass,mat,p,q,DECK,ROOF)
    glass.finish()
    # Five-storey groups. Every fifth lip extends beyond the bronze blades.
    for group in range(5):
        active()
        slabs = kit.Part(5,f'Losas {10+group*5} a {14+group*5}')
        reveal = kit.Part(5,f'Golas y sombra {group+1}')
        trim = kit.Part(5,f'Near Nervios de borde {group+1}')
        for j in range(5):
            h = DECK+(group*5+j+1)*PITCH
            d,t = (.045,.41) if j==4 else (.235,.265)
            slab(slabs,TOWER,d,RECESS,h-t,h,'Concha' if j==4 else 'Marfil')
            wrap(reveal,'Tinta',inset(TOWER,RECESS-.035),h-t-.26,h-t)
            wrap(trim,'Dintel',inset(TOWER,d-.015),h-t+.035,h-t+.09)
        for part in (slabs,reveal,trim):
            part.finish()


def shades():
    for i,e in enumerate(TOWER):
        n = BAYS[i]
        if not n:
            continue
        main = kit.Part(6,f'Parasoles y jambas {i}')
        frame = kit.Part(6,f'Mid Perfiles verticales {i}')
        detail = kit.Part(6,f'Near Tapetas y barandas {i}')
        w = e.w/n
        for j in range(1,n):
            s = w*j
            ivory = j%3==0
            a = .18 if ivory else .105
            d = .09 if ivory else (.14 if j%2 else .32)
            e.block(main,'Marfil' if ivory else 'Bronce',s-a,s+a,d,RECESS+.02,
                    DECK,ROOF-.41,'Lino' if ivory else 'Pátina')
            offset = -.46 if j%2 else .46
            x = s+offset
            e.block(frame,'Canto',x-.056,x+.056,d+.11,RECESS+.015,DECK,ROOF-.41,'Óxido')
            e.panel(detail,'Canto',s-a,s-a+.042,d-.018,DECK,ROOF-.41)
        # On the longer elevations, pairs of blades change hands at
        # the deep fifth-floor bands. Slim folded edges catch side light.
        if n >= 5:
            for j in range(1,n):
                if j%3 != 1:
                    continue
                for k in range(5):
                    sign = 1 if (k+j//3)%2 else -1
                    low = DECK+k*5*PITCH
                    high = low+5*PITCH-.41
                    x = j*w+sign*.73
                    e.block(main,'Bronce',x-.069,x+.069,.185,RECESS,low,high,'Pátina')
                    for a in (.17,.34):
                        s = x+sign*a
                        e.block(frame,'Canto',s-.037,s+.037,.255+a*.49,RECESS,low,high,'Óxido')
                    for floor in range(5):
                        z = low+floor*PITCH
                        for a in (.085,.255):
                            s = x+sign*a
                            e.block(detail,'Óxido',s-.028,s+.028,.48+a*.49,.92,z,z+2.74,'Pátina')
        for j in range(n):
            s = (j+.5)*w
            e.block(main,'Grafito',s-.055,s+.055,.91,RECESS+.01,DECK,ROOF-.41,'Bronce')
            for sign in (-1,1):
                x = s+sign*w*.23
                if 1.16 < x < e.w-1.16:
                    e.block(frame,'Aluminio',x-.033,x+.033,1.01,RECESS+.01,DECK,ROOF-.41,'Grafito')
        # Bronze cheek walls mark each return, with a fine vertical seam.
        for x in (1.28,e.w-1.28):
            e.block(main,'Lino',x-.135,x+.135,.165,RECESS+.01,DECK,ROOF-.41,'Dintel')
            e.panel(detail,'Bronce',x-.04,x+.04,.145,DECK,ROOF-.41)
        for k in range(D['levels']-D['podiumLevels']):
            h = DECK+k*PITCH
            e.panel(frame,'Antepecho',1.28,e.w-1.28,.56,h+.07,h+1.01)
            e.block(detail,'Canto',1.27,e.w-1.27,.51,.62,h+.99,h+1.065,'Pátina','Bronce')
            e.panel(detail,'Grafito',1.28,e.w-1.28,.53,h+.05,h+.145)
            e.panel(detail,'Aluminio',1.17,e.w-1.17,1.015,h+2.25,h+2.32)
            for j in range(n):
                x = (j+.5)*w
                e.panel(detail,'Pátina',x-.037,x+.037,.527,h+.12,h+1.01)
        for part in (main,frame,detail):
            part.finish()


def crown():
    roof = kit.Part(7,'Pretil continuo y caseta retranqueada')
    shade = kit.Part(7,'Mid Filtro de cubierta')
    grille = kit.Part(7,'Near Celosía superior y ventilación')
    lid(roof,'Azotea',inset(TOWER,RECESS),ROOF)
    outside, inside = inset(TOWER,.34),inset(TOWER,.56)
    wrap(roof,'Lino',outside,ROOF,ROOF+.87)
    wrap(roof,'Dintel',inside[::-1],ROOF,ROOF+.87)
    shelf(roof,'Concha',outside,inside,ROOF+.87)
    e = TOWER[9]
    m = e.w/2
    # Mechanical enclosure is set behind the parapet on all sides.
    e.block(roof,'Grafito',m-12,m+12,5.0,12.3,ROOF,TOP-.23,cap='Azotea')
    e.block(roof,'Marfil',m-12.55,m+12.55,4.53,12.77,TOP-.23,TOP,cap='Loseta')
    loop = [e.xy(m+x,d) for x,d in ((-12,5),(12,5),(12,12.3),(-12,12.3))]
    for f in frames(loop):
        n = round(f.w/1.5)
        for j in range(n+1):
            x = j*f.w/n
            f.block(shade,'Bronce',x-.075,x+.075,-.34,.02,ROOF,TOP-.23,'Pátina')
        for j in range(10):
            z = ROOF+.32+j*.185
            f.block(roof if j%3==0 else grille,'Canto',0,f.w,-.23,.01,z,z+.064,'Óxido','Bronce')
    for side in (-1,1):
        x = m+side*16.1
        e.block(roof,'Piedra',x-2.0,x+2.0,7,11,ROOF,ROOF+1.48,cap='Lino')
        for j in range(3):
            s = x-1.23+j*1.23
            e.block(shade,'Sombra',s-.47,s+.47,7.48,10.52,ROOF+1.48,ROOF+1.57)
            for k in range(8):
                d = 7.58+k*.39
                e.block(grille,'Aluminio',s-.48,s+.48,d,d+.065,ROOF+1.57,ROOF+1.625)
    for part in (roof,shade,grille):
        part.finish()


def audit(tris):
    boxes,counts = [],[]
    for tier,limit in enumerate((5500,11000,23000)):
        rows = [row for row in tris if row[3]<=tier]
        vertices = {p for pts,*_ in rows for p in pts}
        counts.append(len(rows))
        boxes.append([(min(axis),max(axis)) for axis in zip(*vertices)])
        assert {row[1] for row in rows} == set(kit.GROUPS)
        assert counts[-1] <= limit,counts
        assert all(len({tuple(round(c*100) for c in p) for p in row[0]})==3 for row in rows)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and boxes[0]==boxes[1]==boxes[2]
    assert boxes[0][2]==(0,TOP)
    assert LOT.buffer(.000005).covers(MultiPoint({p[:2] for p in vertices}))
    upper = {p[:2] for pts,*_ in tris if max(p[2] for p in pts)>DECK+.001 for p in pts}
    assert UPPER.contains(MultiPoint(upper))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=PLINTH,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/'nuovo.blend',ROOT/'nuovo.glb'
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See nuovo.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1319747677 v3, w1568657968 v1, w1568657969 v2 | 34 levels including 9 podium | height and facade estimated'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Estimated Calle 42 threshold XZ ' + str(ENTRY['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),147
    for assemble in (foundation,arrival,podium,tower,shades,crown):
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
