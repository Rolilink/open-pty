"""P.H. South Beach · C1. Run with .venv-blender/bin/python -B.

See southbeach.plan.json for the OSM outlines, total levels, adjusted terrain
and notices. Original façade, dimensions and entrance are estimates.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ID = 'southbeach'


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for path in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if path.exists() or path.is_symlink():
            raise SystemExit('Paused')


active()
import point as kit
from shapely import Polygon, MultiPoint, constrained_delaunay_triangles

PLAN = json.loads((ROOT / f'{ID}.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
GROUND, SILL = D['groundM'], D['foundationDepthM']
PITCH, FIRST, DECK = D['pitchM'], D['firstSlabM'], D['podiumHeightM']
TOP = D['heightM']
ROOF = round(TOP - D['roofScreenM'], 6)
COUNT = D['levels'] - D['podiumLevels']
ENTRY = D['entrance']
LAND = round(ENTRY['landingM'] - GROUND, 6)
DOOR = ENTRY['doorDepthM']
assert abs(FIRST + (D['podiumLevels']-1)*PITCH - DECK) < 1e-6
assert abs(DECK + COUNT*PITCH - ROOF) < 1e-6

COLLECTIONS = ('Cimiento y rampa', 'Portal de Calle 39 Este', 'Podio ventilado',
               'Forjados y balcones', 'Fachada retranqueada', 'Aletas y núcleos',
               'Azotea y equipos')
PALETTE = {
    'Cal': ('Paint', 'fff2d9'), 'Arena': ('Paint', 'e9ca9f'),
    'Coral': ('Paint', 'dc8469'), 'Terracota': ('Paint', 'ad5846'),
    'Hueso': ('Paint', 'd8cbb2'), 'Petróleo': ('Paint', '21424b'),
    'Laja': ('Concrete', '877c70'), 'Piso': ('Concrete', 'c4b49b'),
    'Duna': ('Concrete', 'd0bea5'), 'Sofito': ('Concrete', '968471'),
    'Grava': ('Concrete', '8f8b81'), 'Basalto': ('Concrete', '544f49'),
    'Océano': ('Glass', '344e60'), 'Niebla': ('Glass', '496577'),
    'Sombra': ('Glass', '1a3040'), 'Laguna': ('Glass', '61808c'),
    'Humo': ('Glass', '263b49'), 'Vestíbulo': ('Glass', '284954'),
    'Cedro': ('Metal', 'b57142'), 'Miel': ('Metal', 'd39a62'),
    'Cobre': ('Metal', '80482e'), 'Latón': ('Metal', 'cc9c62'),
    'Hierro': ('Metal', '222e34'), 'Pizarra': ('Metal', '465052'),
    'Aluminio': ('Metal', 'b3b7b2'), 'Rejilla': ('Metal', '182327')
}


def local(xz):
    return xz[0]-X, Z-xz[1]


def outline(key):
    return list(map(local, PLAN['features'][PLAN[key]]['p'][:-1]))


MAIN, TOWER = outline('baseFeature'), outline('towerFeature')
LOT, UPPER = Polygon(MAIN), Polygon(TOWER)
assert LOT.symmetric_difference(UPPER.union(Polygon(outline('podiumFeature')))).area < 1e-6


class Edge:
    """Left side of each directed line is indoors. s and depth in metres."""
    def __init__(self, a, b):
        self.a, self.w = a, dist(a,b)
        self.u, self.v = ((j-i)/self.w for i,j in zip(a,b))

    def xy(self, s, d):
        return self.a[0]+self.u*s-self.v*d, self.a[1]+self.v*s+self.u*d

    def along(self, p):
        return (p[0]-self.a[0])*self.u + (p[1]-self.a[1])*self.v

    def panel(self, part, mat, l, r, d, lo, hi):
        kit.wall(part, mat, self.xy(l,d), self.xy(r,d), lo, hi)

    def rect(self, l, r, d, back):
        assert l < r and d < back
        return [self.xy(s,b) for s,b in ((l,d),(r,d),(r,back),(l,back))]

    def bar(self, part, mat, l, r, d, back, lo, hi, side=None, caps=False):
        # Three exposed faces for extrusions embedded in wall or slab.
        assert lo < hi
        a,b,c,e = self.rect(l,r,d,back)
        for color,p,q in ((mat,a,b),(side or mat,b,c),(side or mat,e,a)):
            kit.wall(part,color,p,q,lo,hi)
        if caps:
            kit.wall(part,side or mat,c,e,lo,hi)
            lid(part,mat,[a,b,c,e],hi)
            lid(part,side or mat,[a,b,c,e],lo,True)


def frame(loop):
    assert Polygon(loop).exterior.is_ccw
    return [Edge(a,b) for _,(a,b) in kit.edges(loop)]


def inset(edges, depths):
    """Intersect displaced wall lines, allowing alternating balcony depths."""
    if isinstance(depths,(float,int)):
        depths = [depths]*len(edges)
    points = []
    for i,e in enumerate(edges):
        prev = edges[i-1]
        a,b = prev.xy(0,depths[i-1]), e.xy(0,depths[i])
        s = ((a[0]-b[0])*prev.v-(a[1]-b[1])*prev.u)/(e.u*prev.v-e.v*prev.u)
        points.append(e.xy(s,depths[i]))
    return points


def lid(part, mat, loop, h, down=False):
    part.face(mat,*[(*p,h) for p in (loop[::-1] if down else loop)])


def cap(part, mat, loop, h, down=False):
    for tri in constrained_delaunay_triangles(Polygon(loop)).geoms:
        coords = list(tri.exterior.coords)[:-1]
        lid(part,mat,coords,h,down == tri.exterior.is_ccw)


def wrap(part, mat, ring, lo, hi):
    for _,(a,b) in kit.edges(ring):
        kit.wall(part,mat,a,b,lo,hi)


def rim(part, mat, outer, inner, h, down=False):
    for i,a in enumerate(outer):
        lid(part,mat,[outer[i-1],a,inner[i],inner[i-1]],h,down)


def band(part, mat, outer, inner, lo, hi):
    rim(part,'Sofito',outer,inner,lo,True)
    wrap(part,mat,outer,lo,hi)
    rim(part,'Piso',outer,inner,hi)


# Use the three short collinear frontage segments individually at the base.
# Above grade the four inset podium faces span those intermediate nodes.
POD = frame([MAIN[i] for i in (0,6,3,2)])
SHAFT = frame(TOWER)
FRONT = SHAFT[2]
M = FRONT.w/2
assert dist(FRONT.xy(M,0),local(ENTRY['xz'])) < 1e-6
assert dist((-FRONT.v,-FRONT.u),ENTRY['inwardXZ']) < 1e-6


def foundation():
    p = kit.Part(1,'Laja perimetral y acceso continuo')
    e, run = FRONT, ENTRY['rampRunM']
    half = ENTRY['widthM']/2
    l,r = M-half,M+half
    loop = MAIN[::-1]
    cap(p,'Basalto',loop,0,True)
    for i,(a,b) in kit.edges(loop):
        if i == 1:  # p5 to p4
            e.panel(p,'Laja',0,l,0,0,SILL)
            e.panel(p,'Laja',r,e.w,0,0,SILL)
        else:
            kit.wall(p,'Laja',a,b,0,SILL)
    notch = [e.xy(s,d) for s,d in ((l,0),(l,DOOR),(r,DOOR),(r,0))]
    cap(p,'Piso',loop[:2]+notch+loop[2:],SILL)
    samples = PLAN['terrain']['apronXZHeightM'][::-1]
    heights = [round(h-GROUND+ENTRY['lipM'],6) for x,z,h in samples]
    for j,s in enumerate((l,M)):
        a,b = e.xy(s,0),e.xy(s+half,0)
        assert dist(a,local(samples[j])) < 1e-5
        p.face('Laja',(*a,0),(*b,0),(*b,heights[j+1]),(*a,heights[j]))
        p.face('Duna',(*a,heights[j]),(*b,heights[j+1]),
               (*e.xy(s+half,run),LAND),(*e.xy(s,run),LAND))
    lid(p,'Duna',e.rect(l,r,run,DOOR),LAND)
    for s,z,sign in ((l,heights[0],1),(r,heights[-1],-1)):
        face = [(*e.xy(s,d),h) for d,h in ((0,z),(run,LAND),(DOOR,LAND),(DOOR,SILL),(0,SILL))]
        p.face('Laja',*face[::sign])
    p.finish()


def arrival():
    base = kit.Part(2,'Soportales y vidrio en sombra')
    trim = kit.Part(2,'Mid Marcos del vestíbulo')
    fine = kit.Part(2,'Near Lamas del techo y herrajes')
    e = FRONT
    lobby = inset(POD,1.58)
    head = FIRST-.52
    for i,(a,b) in kit.edges(lobby):
        f = Edge(a,b)
        if i == 1:
            kit.wall(base,'Humo',a,e.xy(M-3.3,1.58),SILL,head)
            kit.wall(base,'Humo',e.xy(M+3.3,1.58),b,SILL,head)
        else:
            kit.wall(base,'Vestíbulo',a,b,SILL,head)
        bays = round(f.w/4)
        for j in range(bays+1):
            s = f.w*j/bays
            if i == 1 and abs(e.along(f.xy(s,0))-M)<3.9:
                continue
            if j != bays:
                f.bar(base,'Hueso',s-.27,s+.27,-1.24,.06,SILL,head,'Laja')
                f.bar(trim,'Latón',s-.08,s+.08,-1.3,-1.23,SILL,head,'Cobre')
            if j < bays:
                for k in (1,2):
                    u = s+k*f.w/(3*bays)
                    if i == 1 and abs(e.along(f.xy(u,0))-M)<3.4:
                        continue
                    f.bar(trim,'Aluminio',u-.035,u+.035,-.09,.01,SILL,head,'Pizarra')
                    f.panel(fine,'Hierro',u-.6,u+.6,-.05,3.12,3.19)
    # Deep jambs flank a four metre apron. Keep its entire centre open.
    for sign in (-1,1):
        s = M+sign*3.3
        a,b = e.xy(s,1.58),e.xy(s,DOOR)
        kit.wall(base,'Cobre',*([a,b] if sign<0 else [b,a]),SILL,head)
        e.bar(base,'Cal',s-.35,s+.35,.18,1.62,SILL,head,'Arena')
        for k in range(5):
            u = s+.12*(k-2)
            e.bar(trim,'Cedro',u-.032,u+.032,.1,.19,SILL,head,'Cobre')
        for k in range(10):
            u = s-sign*.06
            d = 1.69+k*.245
            e.bar(fine,'Miel',u-.065,u+.065,d,d+.065,SILL,head,'Cedro',True)
        e.bar(base,'Arena',M+sign*2.09-.09,M+sign*2.09+.09,DOOR-.36,DOOR,SILL,head,'Laja')
    e.panel(base,'Sombra',M-3.3,M+3.3,DOOR,LAND,head)
    e.panel(base,'Niebla',M-1.34,M+1.34,DOOR-.02,LAND,3.16)
    for s in (M-1.35,M,M+1.35):
        e.bar(base,'Latón',s-.045,s+.045,DOOR-.13,DOOR,LAND,3.24,'Cobre')
    e.bar(base,'Latón',M-3.3,M+3.3,DOOR-.16,DOOR,3.16,3.28,'Cobre',True)
    e.bar(base,'Terracota',M-3.72,M+3.72,.065,DOOR,3.94,head,'Cobre',True)
    e.panel(base,'Arena',M-3.69,M+3.69,.045,4.15,4.25)
    for j in range(-12,13):
        s = M+j*.23
        e.bar(fine,'Miel',s-.043,s+.043,.23,DOOR-.08,3.85,3.95,'Cedro',True)
    for s in (M-.16,M+.16):
        e.bar(fine,'Latón',s-.026,s+.026,DOOR-.15,DOOR-.015,1.1,2.07,'Cobre',True)
    for part in (base,trim,fine):
        part.finish()


def podium():
    body = kit.Part(3,'Losas y cámaras de ventilación')
    slats = kit.Part(3,'Mid Celosía de cedro')
    blades = kit.Part(3,'Near Cantos plegados y sombras')
    wall = inset(POD,.86)
    outer = inset(POD,.085)
    lid(body,'Sofito',outer,FIRST-.52,True)
    wrap(body,'Cal',outer,FIRST-.52,FIRST)
    rim(body,'Piso',outer,wall,FIRST)
    for k in range(4):
        h = FIRST+k*PITCH
        end = h+PITCH-(.64 if k==3 else .32)
        wrap(body,'Rejilla',wall,h,end)
        if k < 3:
            band(body,'Arena',inset(POD,.18),wall,end,h+PITCH)
        else:
            lid(body,'Sofito',outer,end,True)
            wrap(body,'Cal',outer,end,DECK)
            lid(body,'Grava',outer,DECK)
            wrap(body,'Coral',inset(POD,.052),end+.13,end+.36)
        for i,(a,b) in kit.edges(wall):
            f = Edge(a,b)
            # Interleaved rows of deep vertical vanes. A rising cut at the
            # foot of the screen opens a chevron over the entrance.
            bays = round(f.w/4)
            for j in range(bays):
                s = f.w*j/bays
                f.bar(body,'Hueso',s-.17,s+.17,-.65,.01,h,end,'Sofito')
                for q in range(1,10):
                    u = s+q*f.w/(10*bays)
                    dx = abs(FRONT.along(f.xy(u,0))-M)
                    taper = max(0,1-dx/5.8) if i==1 else 0
                    lo = h+.08+taper*(1.75 if k==0 else .39)
                    d = -.51+.15*taper
                    tone = 'Miel' if (j+q)%4==0 else 'Cedro'
                    if q%3==2:
                        f.bar(body,tone,u-.089,u+.089,d,.01,lo,end-.07,'Cobre')
                    else:
                        f.bar(slats,tone,u-.078,u+.078,d+.045,.01,lo,end-.07,'Cobre')
                    lip = d if q%3==2 else d+.045
                    f.panel(blades,'Miel',u-.065,u-.03,lip-.02,lo,end-.07)
                    lid(blades,'Cobre',f.rect(u-.078,u+.078,lip,.01),lo,True)
                for v in (.29,1.44,2.43):
                    f.panel(slats,'Pizarra',s,s+f.w/bays,-.025,h+v,h+v+.07)
    for part in (body,slats,blades):
        part.finish()


RECESS = (1.34,1.05,1.64,1.05)
GLASS = inset(SHAFT,RECESS)


def galleries():
    for j in range(COUNT):
        h = DECK+j*PITCH
        order = j%2
        mat = 'Coral' if order else 'Arena'
        offset = (.19,.36,.15,.37) if order else (.34,.13,.32,.13)
        edge = inset(SHAFT,offset)
        rail = inset(SHAFT,[v+.105 for v in offset])
        inside = inset(SHAFT,[v+.18 for v in offset])
        p = kit.Part(4,f'Balcón {j+6:02} · {mat}')
        trim = kit.Part(4,f'Mid Pasamanos {j+6:02}')
        detail = kit.Part(4,f'Near Juntas y balaustres {j+6:02}')
        # Alternating projections produce a stepped line at each corner.
        if j:  # The lowest balcony sits directly on the podium roof.
            rim(p,'Sofito',edge,GLASS,h,True)
        wrap(p,mat,edge,h,h+.305)
        rim(p,'Piso',edge,GLASS,h+.305)
        wrap(p,'Laguna' if order else 'Niebla',rail,h+.305,h+1.23)
        wrap(p,'Humo',inside[::-1],h+.305,h+1.23)
        rim(p,'Aluminio',rail,inside,h+1.23)
        wrap(trim,'Cal',inset(SHAFT,[v+.08 for v in offset]),h+1.17,h+1.25)
        wrap(trim,'Terracota' if order else 'Hueso',
             inset(SHAFT,[v-.025 for v in offset]),h+.045,h+.109)
        for i,f in enumerate(SHAFT):
            num = 14 if i%2 else 7
            for n in range(1,num):
                s = f.w*n/num
                f.panel(detail,'Pizarra',s-.023,s+.023,offset[i]+.079,h+.305,h+1.17)
            f.panel(detail,'Sombra',1.79,f.w-1.79,RECESS[i]-.034,h+2.69,h+2.75)
        for part in (p,trim,detail):
            part.finish()


def facade():
    p = kit.Part(5,'Paños de vidrio y dinteles')
    framebars = kit.Part(5,'Mid Montantes verticales')
    reveals = kit.Part(5,'Near Juntas de carpintería')
    fins = kit.Part(6,'Costillas de cal y columna de circulación')
    ribs = kit.Part(6,'Mid Perfiles de bronce')
    veil = kit.Part(6,'Near Parasoles alternos')
    for i,(a,b) in kit.edges(GLASS):
        e, f = Edge(a,b), SHAFT[i]
        long = i%2
        bays = 7 if long else 3
        pitch = e.w/bays
        for j in range(bays):
            s = pitch*j
            mat = ('Océano','Niebla','Humo','Océano')[(j+i)%4]
            e.panel(p,mat,s,s+pitch,0,DECK,ROOF)
            if j and (long or j!=1):
                e.bar(fins,'Cal',s-.088,s+.088,-RECESS[i]+.48,.01,DECK,ROOF,'Hueso')
                e.bar(ribs,'Arena',s-.034,s+.034,-RECESS[i]+.425,-RECESS[i]+.49,DECK,ROOF,'Sofito')
            for n in (1,2):
                u = s+pitch*n/3
                e.bar(framebars,'Aluminio',u-.031,u+.031,-.104,.01,DECK,ROOF,'Pizarra')
                e.panel(reveals,'Hierro',u-.014,u+.014,-.126,DECK,ROOF)
        for k in range(COUNT):
            h = DECK+k*PITCH
            e.panel(p,'Sombra',0,e.w,-.016,h+2.76,h+PITCH)
            # Staggered bronze screens at opposing ends of the loggias.
            side = (k+i//2)%2
            bay = (1 if long else 0) if not side else bays-1
            start = bay*pitch + (.24 if side else pitch-1.05)
            for n in range(5):
                u = start+n*.165
                e.bar(veil,'Miel' if n==0 else 'Cedro',u-.033,u+.033,
                      -RECESS[i]+.59,-RECESS[i]+.88,h+.305,h+PITCH,'Cobre')
        if long:
            # Narrow projecting circulation strip with a recessed slit.
            c = f.w*(.43 if i==1 else .57)
            f.bar(fins,'Petróleo',c-1.12,c+1.12,.087,1.07,DECK,ROOF+.91,'Pizarra',True)
            f.bar(fins,'Cal',c-.99,c-.67,.036,.11,DECK,ROOF+.91,'Arena',True)
            f.bar(fins,'Terracota',c+.71,c+.97,.037,.11,DECK,ROOF+.91,'Coral',True)
            f.panel(fins,'Sombra',c-.46,c+.47,.062,DECK,ROOF+.9)
            for k in range(COUNT):
                h = DECK+k*PITCH
                f.panel(ribs,'Laguna',c-.41,c+.42,.045,h+.81,h+2.75)
                f.panel(veil,'Latón',c-.415,c+.425,.026,h+.78,h+.87)
            for n in (-1,0,1):
                s = c+.21*n
                f.panel(ribs,'Pizarra',s-.024,s+.024,.018,DECK,ROOF+.9)
        else:
            # A single asymmetric pale blade reads through the balcony bands.
            u = f.along(e.xy(pitch,0))
            f.bar(fins,'Cal',u-.155,u+.155,.042,RECESS[i],DECK,ROOF+1,'Arena',True)
            f.bar(ribs,'Coral',u+.21,u+.30,.075,.63,DECK,ROOF+.95,'Terracota',True)
    for part in (p,framebars,reveals,fins,ribs,veil):
        part.finish()


def roof():
    p = kit.Part(7,'Pretil y caseta de ascensores')
    trim = kit.Part(7,'Mid Pantalla de cubierta')
    fine = kit.Part(7,'Near Ventilas técnicas')
    edge, inner = inset(SHAFT,.115), inset(SHAFT,.38)
    rim(p,'Sofito',edge,GLASS,ROOF,True)
    wrap(p,'Cal',edge,ROOF,ROOF+1)
    wrap(p,'Hueso',inner[::-1],ROOF+.26,ROOF+1)
    rim(p,'Arena',edge,inner,ROOF+1)
    lid(p,'Grava',inner,ROOF+.26)
    e = FRONT
    p.prism('Hueso',e.rect(2.85,8.19,9.5,15.75),ROOF+.26,TOP-.18,'Grava')
    p.prism('Cal',e.rect(2.61,8.43,9.26,15.99),TOP-.18,TOP,'Piso')
    for s in (2.65,5.9):
        p.prism('Pizarra',e.rect(s,s+2.42,5.23,8.43),ROOF+.26,ROOF+1.68,'Aluminio')
        for k in range(11):
            d = 5.42+k*.265
            lid(fine,'Hierro',e.rect(s+.19,s+2.23,d,d+.135),ROOF+1.71)
    screen = e.rect(2.18,8.96,4.7,16.64)
    wrap(p,'Petróleo',screen,ROOF+.26,ROOF+2.24)
    wrap(p,'Pizarra',inset(frame(screen),.13)[::-1],ROOF+.26,ROOF+2.24)
    rim(p,'Latón',screen,inset(frame(screen),.13),ROOF+2.24)
    for f in frame(screen):
        for k in range(7):
            h = ROOF+.37+k*.265
            f.bar(trim,'Cedro',0,f.w,-.085,.015,h,h+.106,'Cobre',True)
        for k in range(round(f.w)):
            s = (k+.5)*f.w/round(f.w)
            f.bar(fine,'Arena',s-.041,s+.041,-.13,.01,ROOF+.26,ROOF+2.24,'Sofito',True)
    for part in (p,trim,fine):
        part.finish()


def audit(tris):
    boxes,counts = [],[]
    for tier in range(3):
        rows = [r for r in tris if r[3] <= tier]
        vertices = {p for pts,*_ in rows for p in pts}
        counts.append(len(rows))
        boxes.append([(min(a),max(a)) for a in zip(*vertices)])
        assert {r[1] for r in rows} == set(kit.GROUPS)
        assert all(len({tuple(round(100*c) for c in p) for p in row[0]})==3 for row in rows)
    print('Triangles',counts)
    assert all(n<=limit for n,limit in zip(counts,(5500,11000,23000)))
    assert counts[0]<counts[1]<counts[2] and boxes[0]==boxes[1]==boxes[2]
    assert boxes[0][2][0]==0 and abs(boxes[0][2][1]-TOP)<.00001
    assert LOT.buffer(.000004).covers(MultiPoint({p[:2] for p in vertices}))
    upper = {p[:2] for pts,*_ in tris if max(p[2] for p in pts)>DECK+.001 for p in pts}
    assert UPPER.contains(MultiPoint(upper))
    a,b,c,d = LOT.bounds
    return dict(id=ID,x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND, kit.GLB = ROOT/f'{ID}.blend', ROOT/f'{ID}.glb'
    kit.LAT, kit.LON = 8.97-Z/110601, -79.52+X/109967
    kit.TITLE, kit.ANGLE, kit.PALETTE = PLAN['title'], 0, PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],f'See {ID}.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w386998669 v2, w1585293522 v1, w1585293523 v1 | 30 levels including 5 podium'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['BaseMetres'] = GROUND
    scene['Estimates'] = 'Ground, height, façade, services and Calle 39 Este entrance at XZ '+str(ENTRY['xz'])
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),135
    for assemble in (foundation,arrival,podium,galleries,facade,roof):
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
