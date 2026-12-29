"""P.H. Vista Balboa, C1. Run with .venv-blender/bin/python -B.

Plan © OpenStreetMap contributors ODbL-1.0. See vista.plan.json for
the three ways, terrain samples and notices. Height, façades, rooftop
services and Calle 40 Este entrance are estimates. All lengths in metres.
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

PLAN = json.loads((ROOT / 'vista.plan.json').read_text())
X, Z = PLAN['base']
D, TERRAIN = PLAN['design'], PLAN['terrain']
GROUND, SILL = D['groundM'], D['foundationDepthM']
FIRST, PITCH, DECK = D['firstSlabM'], D['pitchM'], D['podiumHeightM']
ROOF, TOP = D['roofM'], D['heightM']
N = D['levels'] - D['podiumLevels']
ENTRY = D['entrance']
LAND = ENTRY['landingM'] - GROUND
COLLECTIONS = ('Cimiento y rampa', 'Pórtico de calle 40 Este', 'Podio calado',
               'Losas y balcones', 'Vidrios y parteluces', 'Aletas y barandas',
               'Pretiles y equipos')
PALETTE = {
    'Marfil': ('Paint', 'f6f2df'), 'Cal': ('Paint', 'fffaed'),
    'Celadón': ('Paint', 'a1cdbf'), 'Salvia': ('Paint', '649f95'),
    'Intrados': ('Concrete', 'b6bdb2'), 'Piedra': ('Concrete', 'ded5bf'),
    'Piso': ('Concrete', 'c4c6b9'), 'Zócalo': ('Concrete', '707f7c'),
    'Sombra': ('Concrete', '32484d'), 'Laguna': ('Glass', '255364'),
    'Azul': ('Glass', '336c79'), 'Agua': ('Glass', '73aeac'),
    'Humo': ('Glass', '183d49'), 'Champán': ('Metal', 'dcb780'),
    'Bronce': ('Metal', '9b734b'), 'Aluminio': ('Metal', 'd7e5dc'),
    'Pizarra': ('Metal', '44646a'), 'Lamas': ('Metal', 'd2dfcb'),
}


def outline(key):
    # Preserve source indices. Clockwise in Blender, with depth to the right.
    pts = [(x-X, Z-z) for x, z in PLAN['features'][PLAN[key]]['p'][:-1]]
    assert not Polygon(pts).exterior.is_ccw
    return pts


class Edge:
    def __init__(self, a, b):
        self.a, self.w = a, dist(a, b)
        self.u, self.v = [(y-x)/self.w for x, y in zip(a, b)]

    def xy(self, s, d=0):
        return self.a[0]+self.u*s+self.v*d, self.a[1]+self.v*s-self.u*d

    def panel(self, part, mat, l, r, d, lo, hi):
        assert l < r and lo < hi
        kit.wall(part, mat, self.xy(r,d), self.xy(l,d), lo, hi)

    def box(self, part, mat, l, r, d, back, lo, hi, cap=None):
        assert l < r and d < back
        ring = [self.xy(s,t) for s,t in ((r,d),(l,d),(l,back),(r,back))]
        part.prism(mat, ring, lo, hi, cap)

    def fold(self, part, mat, side, l, r, d, back, lo, hi):
        self.panel(part,mat,l,r,d,lo,hi)
        kit.wall(part,side,self.xy(l,d),self.xy(l,back),lo,hi)
        kit.wall(part,side,self.xy(r,back),self.xy(r,d),lo,hi)


def edges(loop):
    return [Edge(a,b) for _,(a,b) in kit.edges(loop)]


def inset(loop, d):
    fs = edges(loop)
    result = []
    for i,f in enumerate(fs):
        p = fs[i-1]
        k = d / (1 + p.u*f.u + p.v*f.v)
        result.append((f.a[0]+k*(p.v+f.v), f.a[1]-k*(p.u+f.u)))
    assert Polygon(result).is_valid and Polygon(loop).contains(Polygon(result))
    return result


def skin(part, mat, loop, lo, hi, reverse=False):
    for _,(a,b) in kit.edges(loop):
        p,q = (a,b) if reverse else (b,a)
        kit.wall(part,mat,p,q,lo,hi)


def cap(part, mat, loop, h, down=False):
    for tri in constrained_delaunay_triangles(Polygon(loop)).geoms:
        ring = tri.exterior
        pts = list(ring.coords)[:-1]
        if ring.is_ccw == down:
            pts.reverse()
        part.face(mat,*((*p,h) for p in pts))


def ledge(part, mat, outer, inner, h, down=False):
    for i in range(len(outer)):
        strip = [outer[i],outer[i-1],inner[i-1],inner[i]]
        part.face(mat,*((*p,h) for p in (strip[::-1] if down else strip)))


def slab(part, outer, inner, h, thickness, mat='Marfil'):
    ledge(part,'Intrados',outer,inner,h-thickness,True)
    skin(part,mat,outer,h-thickness,h)
    ledge(part,'Piso',outer,inner,h)


MAIN, SHAFT = outline('baseFeature'), outline('towerFeature')
LOT, UPPER = Polygon(MAIN), Polygon(SHAFT)
# Both parts leave a small gap along the street. Use MAIN at every podium level.
FRONT = edges(MAIN)[4]
M = dist(FRONT.a, (ENTRY['xz'][0]-X,Z-ENTRY['xz'][1]))
DOOR, RUN = ENTRY['doorDepthM'], ENTRY['rampRunM']
L, R = M-ENTRY['widthM']/2, M+ENTRY['widthM']/2
assert dist(FRONT.xy(M), (ENTRY['xz'][0]-X,Z-ENTRY['xz'][1])) < 1e-7
assert dist((FRONT.v,FRONT.u),ENTRY['inwardXZ']) < 1e-7
assert abs(FIRST+(D['podiumLevels']-1)*PITCH-DECK) < 1e-6
assert abs(DECK+N*PITCH-ROOF) < 1e-6 and abs(ROOF+D['serviceRiseM']-TOP) < 1e-6


def foundation():
    part = kit.Part(1,'Cimiento continuo y acceso en pendiente')
    f = FRONT
    cap(part,'Zócalo',MAIN,0,True)
    for i,e in enumerate(edges(MAIN)):
        spans = [(0,L),(R,e.w)] if i==4 else [(0,e.w)]
        for a,b in spans:
            e.panel(part,'Zócalo',a,b,0,0,SILL)
    notch = [f.xy(s,d) for s,d in ((L,0),(L,DOOR),(R,DOOR),(R,0))]
    cap(part,'Piedra',MAIN[:5]+notch+MAIN[5:],SILL)
    # Follow the crossfall at the street, then transition to a level landing.
    h = [p[2]+.022-GROUND for p in TERRAIN['apronXZHeightM']]
    assert max(abs(LAND-v)/RUN for v in h) < .06
    for j,(a,b) in enumerate(((L,M),(M,R))):
        p,q = f.xy(a),f.xy(b)
        part.face('Zócalo',(*q,0),(*p,0),(*p,h[j]),(*q,h[j+1]))
        part.face('Piso',(*q,h[j+1]),(*p,h[j]),(*f.xy(a,RUN),LAND),(*f.xy(b,RUN),LAND))
    cap(part,'Piedra',[f.xy(s,d) for s,d in ((L,RUN),(L,DOOR),(R,DOOR),(R,RUN))],LAND)
    for s,v,sign in ((L,h[0],-1),(R,h[-1],1)):
        side = [(*f.xy(s,d),z) for d,z in ((0,v),(RUN,LAND),(DOOR,LAND),(DOOR,SILL),(0,SILL))]
        part.face('Zócalo',*side[::sign])
    f.panel(part,'Humo',L,R,DOOR,LAND,SILL)
    part.finish()


def arrival():
    part = kit.Part(2,'Galería de piedra y portal remetido')
    bars = kit.Part(2,'Mid Marcos del vestíbulo y columnas')
    trim = kit.Part(2,'Near Juntas, manillones y plafón')
    f = FRONT
    ceil = FIRST-.36
    # Cut the entrance out of the recessed glazing, including its two returns.
    glass = inset(MAIN,1.42)
    back = [f.xy(s,d) for s,d in ((L,1.42),(L,DOOR),(R,DOOR),(R,1.42))]
    skin(part,'Humo',glass[:5]+back+glass[5:],SILL,ceil)
    for s,side in ((L,-1),(R,1)):
        for k in range(4):
            t = 1.49+.7*k
            a,b = sorted((s,s-side*.05))
            f.box(trim,'Bronce',a,b,t,t+.055,SILL,3.47)
    for i,e in enumerate(edges(glass)):
        n = max(1,round(e.w/1.55))
        for j in range(1,n):
            s = j*e.w/n
            if i==4 and L-.1 < s < R+.1:
                continue
            e.fold(bars,'Aluminio','Pizarra',s-.04,s+.04,-.09,0,SILL,ceil)
        if i!=4:
            e.panel(bars,'Champán',0,e.w,-.045,3.02,3.12)
        if i==3:
            continue
        for j in range(0,n,3):
            s = j*e.w/n+.34
            if i==4 and L-1.5 < s < R+1.5:
                continue
            e.box(part,'Piedra',s-.23,s+.23,-1.23,-.22,SILL,ceil)
            e.panel(trim,'Bronce',s-.14,s-.06,-1.245,SILL,ceil)
    for a,b in ((L-.68,L),(R,R+.68)):
        f.box(part,'Celadón',a,b,.22,1.42,SILL,ceil)
        for j in range(4):
            s = a+.08+.16*j
            f.box(trim,'Champán',s,s+.036,.15,.23,SILL,3.53)
    for s in (L+.04,M-1.14,M,M+1.14,R-.04):
        f.box(part,'Champán',s-.04,s+.04,DOOR-.095,DOOR,LAND,3.08)
    for a,b in ((L+.09,M-1.19),(M+1.19,R-.09)):
        f.panel(part,'Azul',a,b,DOOR-.02,SILL,2.96)
    f.box(part,'Champán',L,R,DOOR-.12,DOOR,2.97,3.11)
    for s in (M-.145,M+.145):
        f.box(trim,'Aluminio',s-.025,s+.025,DOOR-.18,DOOR-.09,1.04,1.91)
    # Splayed champagne canopy, narrow at the door, with a floating upper lip.
    for h,w,d,t,mat in ((3.48,4.75,.13,.19,'Champán'),(3.67,4.49,.28,.09,'Bronce'),
                        (3.76,4.86,.065,.10,'Marfil')):
        lip = [f.xy(M+s,r) for s,r in ((w,d),(-w,d),(-2.04,4.26),(2.04,4.26))]
        part.prism(mat,lip,h,h+t)
    for j in range(-12,13):
        s = j*.33
        z = 3.463
        trim.face('Bronce', *((*f.xy(M+u,v),z) for u,v in
                  ((s-.03,.22),(s+.03,.22),(s*.44+.03,4.15),(s*.44-.03,4.15))))
    for p in (part,bars,trim):
        p.finish()


def podium():
    structure = kit.Part(3,'Forjados y machones del podio')
    fins = kit.Part(3,'Mid Lamas horizontales en relieve')
    lattice = kit.Part(3,'Near Malla de ranuras escalonadas')
    rim, core = inset(MAIN,.065), inset(MAIN,.98)
    cap(structure,'Intrados',MAIN,FIRST-.36,True)
    skin(structure,'Marfil',MAIN,FIRST-.36,FIRST)
    ledge(structure,'Piso',MAIN,core,FIRST)
    skin(structure,'Sombra',core,FIRST,DECK-.48)
    ledge(structure,'Intrados',MAIN,core,DECK-.48,True)
    skin(structure,'Marfil',MAIN,DECK-.48,DECK)
    cap(structure,'Piso',MAIN,DECK)
    for j in range(1,D['podiumLevels']-1):
        slab(structure,rim,core,FIRST+j*PITCH,.24)
    for i,e in enumerate(edges(core)):
        n = (3,3,7,1,6,7)[i]
        bay = e.w/n
        for k in range(n):
            a,b = bay*k,bay*(k+1)
            e.fold(structure,'Marfil','Intrados',a,a+.24,-.77,0,FIRST,DECK-.48)
            # Stagger the apertures in successive rows. The backing is set
            # behind both layers, so oblique views see into the slots.
            for j in range(D['podiumLevels']-1):
                h = FIRST+j*PITCH
                e.panel(structure,'Celadón',a+.24,b,-.38,h+.03,h+.77)
                for row in range(4):
                    z = h+.84+.475*row
                    tier = structure if row in (0,2) or i==4 else fins
                    e.panel(tier,'Lamas',a+.25,b,-.51,z,z+.245)
                    count = 5 if row%2 else 6
                    span = (bay-.25)/count
                    for col in range(count):
                        s = a+.25+col*span
                        e.panel(lattice,'Marfil',s,s+.42*span,-.515,z+.245,z+.475)
                    if i in (4,5):
                        lattice.face('Cal',*((*e.xy(s,d),z+.245) for s,d in
                                     ((b,-.51),(a+.25,-.51),(a+.25,-.28),(b,-.28))))
        if i in (2,4,5):
            for k in range(n):
                s = k*bay+.12
                e.fold(fins,'Cal','Celadón',s-.065,s+.065,-.89,-.76,FIRST,DECK-.48)
                e.panel(lattice,'Champán',s-.022,s+.022,-.905,FIRST,DECK-.48)
    for p in (structure,fins,lattice):
        p.finish()


RIM, CORE = inset(SHAFT,.18), inset(SHAFT,1.32)
RAIL = inset(SHAFT,.27)
BAYS = (12,9,1,4,3,1,3,1,2,6,1,4,1,3)


def balconies():
    # Follow all fourteen edges, including the short returns at the rear.
    for j in range(N):
        h = DECK+j*PITCH
        deck = kit.Part(4,f'Galería continua · planta {j+7:02}')
        slab(deck,RIM,CORE,h+PITCH,.27 if j%4==3 else .215)
        skin(deck,'Agua' if j%4!=3 else 'Celadón',RAIL,h,h+.89)
        deck.finish()
    bars = kit.Part(6,'Mid Pasamanos y canto de cristal')
    posts = kit.Part(6,'Near Apoyos del pasamanos y perfiles')
    lip = inset(SHAFT,.24)
    sill = inset(SHAFT,.32)
    for j in range(N):
        h = DECK+j*PITCH
        skin(bars,'Aluminio',RAIL,h+.89,h+.95)
        skin(bars,'Cal',lip,h+1.055,h+1.12)
        ledge(posts,'Aluminio',lip,sill,h+1.12)
        for i,e in enumerate(edges(RAIL)):
            n = BAYS[i]
            for k in range(n):
                s = k*e.w/n
                e.panel(bars if n>1 else posts,'Aluminio',s,s+.052,-.024,h+.015,h+1.07)
            if i in (0,1,6,9,13):
                e.panel(bars,'Salvia',0,e.w,-.018,h+.035,h+.16)
    bars.finish()
    posts.finish()


def tower():
    panes = kit.Part(5,'Muro cortina y huecos profundos')
    divs = kit.Part(5,'Mid Parteluces y paños alternos')
    trim = kit.Part(5,'Near Traviesas y montantes de ventana')
    blades = kit.Part(6,'Costillas de marfil y espina central')
    for i,e in enumerate(edges(CORE)):
        color = 'Laguna' if i in (0,1,4,9,13) else 'Azul'
        e.panel(panes,color,0,e.w,0,DECK,ROOF-.215)
        n = BAYS[i]
        w = e.w/n
        for j in range(n):
            s = j*w
            if j%3==1:
                e.panel(divs,'Azul' if color=='Laguna' else 'Laguna',s,s+w,-.017,DECK,ROOF-.215)
            if j:
                e.fold(panes,'Aluminio','Pizarra',s-.037,s+.037,-.132,0,DECK,ROOF-.215)
            if n>1:
                e.panel(trim,'Pizarra',s+w*.5-.027,s+w*.5+.027,-.056,DECK,ROOF-.215)
        if n==1:
            e.panel(panes,'Salvia',.03,e.w-.03,-.04,DECK,ROOF-.215)
        for j in range(N):
            h = DECK+j*PITCH
            e.panel(trim,'Humo',0,e.w,-.062,h+2.52,h+2.96)
            e.panel(trim,'Aluminio',0,e.w,-.082,h+2.46,h+2.52)
    # Narrow paired blades stand just proud of the slab edge. Recessed
    # champagne returns flank a darker central stack on the street elevation.
    for i,e in enumerate(edges(RIM)):
        if i not in (0,1,3,6,9,11,13):
            continue
        fractions = {0:(.08,.394,.606,.92),1:(.18,.68),6:(.14,.86)}.get(i,(.44,))
        for u in fractions:
            s = e.w*u
            wide = i==0 and .3<u<.7
            r = .21 if wide else .115
            e.box(blades,'Marfil',s-r,s+r,-.14,.98,DECK,ROOF+.12)
            e.panel(divs,'Celadón',s-r+.03,s+r-.03,-.153,DECK,ROOF)
            if wide:
                e.fold(trim,'Champán','Bronce',s-.044,s+.044,-.167,-.15,DECK,ROOF)
        if i==0:
            for j in range(N):
                h = DECK+j*PITCH
                e.panel(blades,'Salvia',e.w*.394,e.w*.606,.055,h,h+.89)
                # A pair of open-ended sill trims return into each outer bay.
                for a,b in ((.08,.394),(.606,.92)):
                    left,right = a*e.w+.13,b*e.w-.13
                    e.fold(trim,'Cal','Intrados',left,right,-.052,.004,h-.15 if j else h,h+.055)
                    trim.face('Cal',*((*e.xy(s,d),h+.055) for s,d in
                              ((right,-.052),(left,-.052),(left,.03),(right,.03))))
                for k in range(-3,4):
                    s = e.w/2+k*.45
                    e.fold(trim,'Champán','Bronce',s-.035,s+.035,.31,.65,h,h+2.96)
    for p in (panes,divs,trim,blades):
        p.finish()


def crown():
    roof = kit.Part(7,'Pretil escalonado y cajas de servicio')
    vents = kit.Part(7,'Mid Conductos y rejillas de ventilación')
    detail = kit.Part(7,'Near Aletas de extracción y vierteaguas')
    cap(roof,'Piso',CORE,ROOF)
    inner = inset(SHAFT,.44)
    skin(roof,'Celadón',RIM,ROOF,ROOF+.94)
    skin(roof,'Intrados',inner,ROOF,ROOF+.94,True)
    ledge(roof,'Cal',RIM,inner,ROOF+.94)
    coping = inset(SHAFT,.15)
    skin(vents,'Marfil',coping,ROOF+.78,ROOF+.96)
    ledge(vents,'Cal',coping,inner,ROOF+.96)
    skin(vents,'Marfil',inner,ROOF+.94,ROOF+.96,True)
    f = FRONT
    for a,b,d,t,h in ((4,15.8,6,9.2,1.68),(6.1,14.5,9.2,15.4,2.85),
                      (7.7,13.2,15.4,18.1,1.92)):
        top = ROOF+h
        f.box(roof,'Salvia',a,b,d,t,ROOF,top-.19)
        f.box(roof,'Marfil',a-.16,b+.16,d-.17,t+.17,top-.19,top,'Piso')
        for e in edges([f.xy(s,v) for s,v in ((a,d),(b,d),(b,t),(a,t))]):
            e.panel(vents,'Sombra',.29,e.w-.29,-.04,top-1.12,top-.29)
            for j in range(5):
                z = top-1.07+j*.155
                e.panel(detail,'Aluminio',.29,e.w-.29,-.095,z,z+.068)
    for k in range(4):
        s = 16.7
        d = 4.2+2.75*k
        f.box(vents,'Pizarra',s,s+1.57,d,d+2.13,ROOF,ROOF+1.16,'Intrados')
        for j in range(6):
            u = s+.15+j*.23
            f.box(detail,'Aluminio',u,u+.095,d+.15,d+1.98,ROOF+1.16,ROOF+1.24)
    roof.finish()
    vents.finish()
    detail.finish()


def audit(tris):
    boxes, counts = [], []
    for tier in range(3):
        rows = [t for t in tris if t[3]<=tier]
        pts = {p for tri,*_ in rows for p in tri}
        counts.append(len(rows))
        boxes.append([(min(axis),max(axis)) for axis in zip(*pts)])
        assert {row[1] for row in rows} == set(kit.GROUPS)
        assert all(len({tuple(round(100*v) for v in p) for p in tri})==3 for tri,*_ in rows)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and boxes[0]==boxes[1]==boxes[2]
    assert boxes[0][2]==(0,TOP)
    # Test whole faces, including those spanning re-entrant corners.
    plot = LOT.buffer(.000005)
    for tri,*_ in tris:
        face = MultiPoint([p[:2] for p in tri]).convex_hull
        assert plot.covers(face), ('main',tri)
        if max(p[2] for p in tri)>DECK+.00001:
            assert UPPER.contains(face), ('shaft',tri)
    assert all(n<=limit for n,limit in zip(counts,(5500,11000,23000)))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,
                foundationDepthM=SILL,bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],
                triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND, kit.GLB = ROOT/'vista.blend', ROOT/'vista.glb'
    kit.TITLE, kit.ANGLE, kit.PALETTE = PLAN['title'], 0, PALETTE
    kit.LAT, kit.LON = 8.97-Z/110601, -79.52+X/109967
    kit.CREDIT = ' '.join((PLAN['credit'],TERRAIN['credit'],TERRAIN['disclaimer'],
                           PLAN['originalDetails'],'See vista.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w386993453 v2, w1585276870 v1, w1585276871 v1 | 32 levels including 6 podium'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['BaseMetres'] = GROUND
    scene['Estimates'] = 'Height, façades, services, ground and Calle 40 Este entrance XZ '+str(ENTRY['xz'])
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),143
    for assemble in (foundation,arrival,podium,balconies,tower,crown):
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
