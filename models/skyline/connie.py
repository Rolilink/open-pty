"""P.H. Connie, C1. Illustrative architecture on OSM w297689217.
Rebuild from the sibling plan with .venv-blender/bin/python -B models/skyline/connie.py
"""
import json
from math import dist, isclose
from os import getenv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def active():
    local = HERE.parents[1] / '.cache/PAUSE'
    for path in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if path.is_symlink() or path.exists():
            raise SystemExit('Paused')


active()
import point as kit
from shapely import Polygon, MultiPoint

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
E = D['entrance']
BASE, SILL, POD = D['groundM'], D['foundationDepthM'], D['podiumHeightM']
PITCH, ROOF, TOP = D['pitchM'], D['roofM'], D['heightM']
COUNT = D['levels'] - D['podiumLevels']
SOURCE = PLAN['features'][PLAN['baseFeature']]
RING = [(x-X, Z-z) for x,z in SOURCE['p'][:-1]]
LOT = Polygon(RING)
assert LOT.is_valid and not LOT.exterior.is_ccw
assert int(SOURCE['t']['building:levels']) == COUNT+1
assert isclose(POD, SILL+D['lobbyHeightM']) and isclose(ROOF, POD+COUNT*PITCH)
assert isclose(TOP, ROOF+D['serviceHeightM'])

NAMES = ('Zócalo y rampa', 'Portal de madera', 'Galería y calados',
         'Losas y dinteles', 'Ventanales y alféizares', 'Balcones y celosías', 'Azotea')
COLORS = {
    'Tiza': ('Paint','FAF8EF'), 'Hueso': ('Paint','E4E1D3'),
    'Cal': ('Paint','D6D2C3'), 'Cerámica': ('Paint','427994'),
    'Añil': ('Paint','315D79'), 'Bruma': ('Paint','6899A9'),
    'Teca': ('Paint','BD5B29'), 'Ámbar': ('Paint','DE873E'),
    'Nogal': ('Paint','753E2B'), 'Arena': ('Concrete','CCBDA5'),
    'Basalto': ('Concrete','636262'), 'Grano': ('Concrete','A69C8D'),
    'Azotea': ('Concrete','AEAFA8'), 'Intrados': ('Concrete','BEB9AC'),
    'Peltre': ('Metal','717D7B'), 'Hierro': ('Metal','33444A'),
    'Aluminio': ('Metal','C9D0CB'), 'Latón': ('Metal','E2A455'),
    'Fondo': ('Glass','233942'), 'Sombra': ('Glass','304B58'),
    'Bahía': ('Glass','4F6B75'), 'Reflejo': ('Glass','64828C')
}
TILES = ('Cerámica','Bruma','Cerámica','Añil','Cerámica')
GLASS = ('Sombra','Bahía','Reflejo','Bahía','Sombra')


class Edge:
    """Measure along a clockwise edge, with positive depth towards the interior."""
    def __init__(self, a, b):
        self.a, self.b, self.w = a, b, dist(a,b)
        self.u, self.v = ((q-p)/self.w for p,q in zip(a,b))

    def at(self, s, d=0):
        return self.a[0]+self.u*s+self.v*d, self.a[1]+self.v*s-self.u*d

    def face(self, part, mat, a, b, depth, lo, hi):
        assert a < b and lo < hi
        kit.wall(part,mat,self.at(b,depth),self.at(a,depth),lo,hi)

    def side(self, part, mat, s, d1, d2, lo, hi):
        kit.wall(part,mat,self.at(s,d1),self.at(s,d2),lo,hi)

    def channel(self, part, mat, a, b, depth, back, lo, hi):
        self.face(part,mat,a,b,depth,lo,hi)
        self.side(part,mat,a,depth,back,lo,hi)
        self.side(part,mat,b,back,depth,lo,hi)

    def box(self, part, mat, a, b, depth, back, lo, hi):
        assert a < b and depth < back
        part.prism(mat,[self.at(a,depth),self.at(a,back),self.at(b,back),self.at(b,depth)],lo,hi)


EDGES = [Edge(a,b) for _,(a,b) in kit.edges(RING)]
F = EDGES[4]
C = E['stationM']
L, R = C-E['widthM']/2, C+E['widthM']/2
DOOR, RUN = E['doorDepthM'], E['rampRunM']
LAND = round(E['landingM']-BASE,6)
assert dist(F.at(C),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-7
assert dist((F.v,F.u),E['inwardXZ']) < 1e-10

# Keep both mapped vertices at the ends of the plain shared wall.
# Short returns set the entire shared face back without moving the corners.
P = EDGES[3]
RECESS = [P.at(.12,.08), P.at(P.w-.12,.08)]
OUTLINE = RING[:4] + RECESS + RING[4:]


def horizontal(part, mat, loop, h, down=False):
    order = loop if down else reversed(loop)
    part.face(mat,*[(*p,h) for p in order])


def base():
    part = kit.Part(1,'Plinto de grano y acceso en pendiente')
    lip = round(E['lipM']-BASE,6)
    assert max(row[2] for row in PLAN['terrain']['apronXZHeightM']) < E['lipM']
    horizontal(part,'Basalto',OUTLINE,0,True)
    for _,(a,b) in kit.edges(OUTLINE):
        if a != F.a:
            kit.wall(part,'Basalto',b,a,0,SILL)
    for a,b,h in ((0,L,SILL),(L,R,lip),(R,F.w,SILL)):
        F.face(part,'Basalto',a,b,0,0,h)
    end = DOOR+.18
    path = [(L,0,lip),(L,RUN,LAND),(L,end,LAND),(R,end,LAND),(R,RUN,LAND),(R,0,lip)]
    verts = [(*F.at(s,d),h) for s,d,h in path]
    horizontal(part,'Arena',OUTLINE[:-1]+[v[:2] for v in verts]+OUTLINE[-1:],SILL)
    part.face('Grano',verts[0],verts[1],verts[4],verts[5])
    part.face('Arena',*verts[1:5])
    for a,b in zip(verts,verts[1:]):
        part.face('Grano',b,a,(*a[:2],SILL),(*b[:2],SILL))
    part.finish()


def portal():
    frame = kit.Part(2,'Acceso retranqueado de Avenida Central')
    joinery = kit.Part(2,'Mid Doble hoja y travesaños')
    detail = kit.Part(2,'Near Listones de teca y tiradores')
    for a,b in ((L-.34,L),(R,R+.34)):
        F.channel(frame,'Hueso',a,b,.04,DOOR+.22,SILL,4.92)
        F.channel(frame,'Teca',a+.035,b-.035,.015,.04,SILL,3.58)
    F.box(frame,'Tiza',L-.42,R+.42,.01,DOOR+.25,3.58,3.81)
    F.face(frame,'Añil',L,R,.24,3.81,4.92)
    for k in range(8):
        y = 3.86+.135*k
        F.box(joinery,'Bruma',L,R,.08,.23,y,y+.052)
    F.face(frame,'Teca',L,R,DOOR,LAND,3.58)
    for a,b in ((L+.09,C-.055),(C+.055,R-.09)):
        F.face(frame,'Fondo',a,b,DOOR-.028,LAND+.39,3.08)
        F.face(joinery,'Bahía',a,b,DOOR-.032,3.19,3.48)
    F.face(joinery,'Nogal',C-.013,C+.013,DOOR-.014,LAND,3.58)
    for sign in (-1,1):
        x = C+sign*.17
        F.box(detail,'Latón',x-.017,x+.017,DOOR-.115,DOOR-.035,1.52,2.22)
        for y in (1.57,2.14):
            F.box(detail,'Latón',x-.014,x+.014,DOOR-.035,DOOR-.022,y,y+.03)
        s = L if sign<0 else R
        for i in range(17):
            d = .24+i*.215
            if sign<0:
                F.box(detail,'Ámbar' if i%3 else 'Teca',s,s+.033,d,d+.121,SILL,3.58)
            else:
                F.box(detail,'Ámbar' if i%3 else 'Teca',s-.033,s,d,d+.121,SILL,3.58)
    for obj in (frame,joinery,detail):
        obj.finish()


def gallery():
    core = kit.Part(3,'Galería baja y pilares')
    shade = kit.Part(3,'Lamas azules y retícula de sombra')
    bars = kit.Part(3,'Mid Bloques calados y bastidores')
    liners = kit.Part(3,'Near Derrames de los calados')
    # Glass sits behind open square cells and a separate clerestory louvre.
    for i,f in enumerate(EDGES):
        if i==3:
            continue
        sections = [(0,L-.34,3),(R+.34,f.w,5)] if i==4 else [(0,f.w,{0:3,1:1,2:5,5:6}[i])]
        for start,stop,n in sections:
            left = start + (1.38 if start==0 else 0)
            right = stop - (1.38 if stop==f.w else 0)
            if left>start:
                f.face(core,'Cal',start,left,0,SILL,4.92)
                f.side(core,'Arena',left,1.28,0,SILL,4.92)
            if stop>right:
                f.face(core,'Cal',right,stop,0,SILL,4.92)
                f.side(core,'Arena',right,0,1.28,SILL,4.92)
            if i==1:
                f.face(core,'Añil',left,right,1.28,SILL,4.92)
                for j in range(11):
                    f.channel(shade,'Cal',left,right,.23,.51,1.7+j*.28,1.82+j*.28)
                continue
            step = (right-left)/n
            f.face(core,'Fondo',left,right,1.28,SILL,4.92)
            f.face(shade,'Añil',left,right,.37,3.98,4.92)
            for j in range(5):
                z = 4.03+.18*j
                f.channel(shade if j%2==0 else bars,'Bruma' if j==0 else 'Cerámica',left,right,.11,.36,z,z+.072)
            for j in range(n):
                a,b = left+j*step, left+(j+1)*step
                if j:
                    f.channel(core,'Hueso',a-.14,a+.14,.04,1.28,SILL,4.92)
                f.face(core,'Sombra' if j%2 else 'Bahía',a+.17,b-.17,1.24,SILL+.18,3.87)
                for k in range(1,4):
                    s = a+k*step/4
                    f.channel(bars,'Peltre',s-.024,s+.024,1.16,1.24,SILL,3.98)
                # Half-bay panels alternate ends to leave deep shaded openings.
                a = a+.16 if (i+j)%2 else b-1.36
                b = a+1.20
                f.box(core,'Grano',a,b,.18,.49,SILL,1.86)
                for k in range(4):
                    s = a+.38*k
                    f.face(shade,'Arena',s,s+.06,.21,1.86,3.98)
                    if k in (0,3):
                        x,d1,d2 = (s,.21,.43) if k==0 else (s+.06,.43,.21)
                        f.side(bars,'Arena',x,d1,d2,1.86,3.98)
                for k in range(6):
                    z = 1.88+.4*k
                    f.face(shade,'Hueso',a,b,.18,z,z+.065)
                    for m in range(3):
                        s = a+.06+.38*m
                        f.box(liners,'Hueso',s,s+.32,.205,.43,z,z+.065)
                for k in range(5):
                    s = a+.35 if (k+j)%2 else a+.73
                    z = 1.945+.4*k
                    f.channel(bars,'Cerámica',s-.04,s+.04,.165,.205,z,z+.335)
    for part in (core,shade,bars,liners):
        part.finish()


def slabs():
    blank = kit.Part(4,'Medianera lisa retranqueada')
    # Close the narrow underside of the full roof along the inset wall.
    path = [P.a,*RECESS,P.b]
    rim = [(*p,ROOF if p in (P.a,P.b) else ROOF-.04) for p in path]
    for a,b in zip(rim,rim[1:]):
        blank.face('Cal',(*b[:2],SILL),(*a[:2],SILL),a,b)
    blank.face('Intrados',*reversed(rim))
    blank.finish()
    for k in range(COUNT+1):
        part = kit.Part(4,f'Losa continua {k+1:02}')
        h = round(POD+k*PITCH,4)
        horizontal(part,'Intrados',OUTLINE,h-.30,True)
        horizontal(part,'Azotea' if k==COUNT else 'Arena',RING if k==COUNT else OUTLINE,h)
        for i,f in enumerate(EDGES):
            if i==3:
                continue
            f.face(part,'Añil',0,f.w,0,h-.30,h-.235)
            f.face(part,'Tiza',0,f.w,0,h-.235,h)
        part.finish()


# Pairs of deep loggias flank the narrower, blue screened bay above the entrance.
def divisions(i,f):
    if i==4:
        return [1.12,5.16,9.2,12.30,15.50,19.61,23.72,27.83,31.94,f.w-1.12]
    n = {0:3,2:5,5:6}[i]
    return [1.12+(f.w-2.24)*j/n for j in range(n+1)]


def balcony(f,a,b,z,j,k,rail,mid,fine):
    # Opaque windbreak changes ends in a two-storey cadence.
    width = (b-a)*(.29+.055*((j+k)%3))
    left = (j+k//2)%2==0
    x,y = (a,a+width) if left else (b-width,b)
    u,v = (y,b) if left else (a,x)
    color = TILES[(j+2*k)%5]
    f.channel(rail,color,x,y,.075,.21,z,z+1.02)
    f.channel(rail,'Hueso',a,b,.055,.19,z+1.02,z+1.10)
    f.face(rail,'Hierro',u,v,.125,z+.11,z+.16)
    for m in range(1,4):
        s = u+(v-u)*m/4
        f.face(rail if m==2 else mid,'Hierro',s-.026,s+.026,.114,z,z+1.02)
    for m in range(4):
        s = u+(v-u)*(m+.5)/4
        f.face(mid,'Peltre',s-.017,s+.017,.128,z+.16,z+1.02)
    for m in range(8):
        for sign in (-1,1):
            s = u+(v-u)*(m+.5+sign*.16)/8
            f.face(fine,'Peltre',s-.012,s+.012,.134,z+.16,z+1.02)
            f.side(fine,'Hierro',s-.012,.134,.17,z+.16,z+1.02)
    for m in range(1,4):
        s = x+(y-x)*m/4
        f.face(fine,'Bruma',s-.009,s+.009,.068,z+.018,z+.99)
    for h in (.34,.68):
        f.face(fine,'Añil',x,y,.064,z+h,z+h+.014)
    f.box(mid,'Tiza',a,b,.045,.205,z+1.10,z+1.135)


def elevations():
    for i,f in enumerate(EDGES):
        if i==3:
            continue
        shell = kit.Part(5,f'Dinteles y paños · frente {i}')
        if i==1:
            for k in range(COUNT):
                z = round(POD+k*PITCH,4)
                f.face(shell,'Hueso',0,f.w,0,z,z+2.90)
            shell.finish()
            continue
        frames = kit.Part(5,f'Mid Marcos de aluminio · frente {i}')
        trim = kit.Part(5,f'Near Junquillos y goterones · frente {i}')
        rail = kit.Part(6,f'Antepechos de mosaico · frente {i}')
        mid = kit.Part(6,f'Mid Pasamanos y barrotes · frente {i}')
        fine = kit.Part(6,f'Near Herrería y juntas · frente {i}')
        grid = divisions(i,f)
        for k in range(COUNT):
            z = round(POD+k*PITCH,4)
            head = z+2.61
            f.face(shell,'Tiza',0,f.w,0,head,z+2.90)
            prev = 0
            for j,(start,stop) in enumerate(zip(grid,grid[1:])):
                loggia = (i,j) in {(0,1),(2,2),(5,0),(5,1),(5,4)} or (i==4 and j in (0,1,4,5,7,8))
                screen = i==4 and j==3
                margin = .15 if loggia or screen else .41
                a,b = start+margin,stop-margin
                deep = 1.08 if loggia else .48
                f.face(shell,'Hueso',prev,a,0,z,head)
                prev = b
                f.side(shell,'Cal',a,deep,0,z,head)
                f.side(shell,'Cal',b,0,deep,z,head)
                # Lower surface of the straight lintel.
                shell.face('Intrados',*[(*f.at(s,d),head) for s,d in ((a,0),(b,0),(b,deep),(a,deep))])
                if screen:
                    f.face(shell,'Fondo',a,b,deep,z,head)
                    f.channel(rail,'Añil',a,b,.09,.25,z,z+.53)
                    for t in range(7):
                        x = a+.17+t*(b-a-.44)/6
                        f.channel(rail,TILES[(k+t)%5],x,x+.1,.065,.45,z+.53,head)
                    for t in range(4):
                        h = z+.77+.48*t
                        f.face(mid,'Bruma',a,b,.3,h,h+.055)
                    continue
                foot = z+(.09 if loggia else .91)
                color = GLASS[(k+2*j+i)%5]
                f.face(shell,color,a,b,deep,foot,head)
                if loggia:
                    f.face(shell,'Grano',a,b,deep,z,foot)
                    balcony(f,a,b,z,j,k,rail,mid,fine)
                else:
                    f.channel(shell,TILES[(j+k//2+i)%5],a,b,.065,deep,z,foot-.08)
                    f.channel(frames,'Tiza',a,b,.025,deep,foot-.08,foot)
                    horizontal(shell,'Hueso',[f.at(a,.065),f.at(b,.065),f.at(b,deep),f.at(a,deep)],foot-.08)
                    horizontal(frames,'Tiza',[f.at(a,.025),f.at(b,.025),f.at(b,deep),f.at(a,deep)],foot)
                    f.face(shell,'Cal',a,b,deep,foot-.08,foot)
                center = (a+b)/2
                f.face(shell,'Aluminio',center-.032,center+.032,deep-.082,foot,head)
                for x in (a+.035,b-.035):
                    f.face(frames,'Peltre',x-.03,x+.03,deep-.068,foot,head)
                f.face(frames,'Hierro',a,b,deep-.055,head-.39,head-.34)
                for x in ((a+center)/2,(b+center)/2):
                    f.channel(trim,'Aluminio',x-.018,x+.018,deep-.044,deep,foot,head-.39)
                f.face(trim,'Peltre',a,b,deep-.052,foot,foot+.053)
                f.face(trim,'Hierro',a,b,.02,head-.065,head)
            f.face(shell,'Hueso',prev,f.w,0,z,head)
        for obj in (shell,frames,trim,rail,mid,fine):
            obj.finish()


def offset(d):
    loop = []
    for i,f in enumerate(EDGES):
        p = EDGES[i-1]
        t = d/(1+f.u*p.u+f.v*p.v)
        loop.append((f.a[0]+t*(f.v+p.v),f.a[1]-t*(f.u+p.u)))
    return loop


def roof():
    edge = kit.Part(7,'Pretil y albardilla continua')
    plant = kit.Part(7,'Caseta escalonada y ventilación')
    vents = kit.Part(7,'Mid Rejillas de servicio')
    ribs = kit.Part(7,'Near Aletas de extracción')
    outer,inner = offset(.105),offset(.315)
    h = ROOF+D['parapetM']
    for i,(a,b) in kit.edges(outer):
        c,d = inner[i], inner[(i+1)%6]
        kit.wall(edge,'Hueso',b,a,ROOF,h)
        kit.wall(edge,'Grano',c,d,ROOF,h)
        horizontal(edge,'Tiza',[a,b,d,c],h)
    F.box(plant,'Cal',10,16.45,8.55,12.85,ROOF,TOP-.21)
    F.box(plant,'Tiza',9.64,16.81,8.17,13.23,TOP-.21,TOP)
    F.box(plant,'Cerámica',16.45,20.24,9.16,12.54,ROOF,ROOF+1.53)
    F.box(plant,'Hueso',16.45,20.45,9.05,12.65,ROOF+1.53,ROOF+1.68)
    F.face(plant,'Hierro',10.38,16.07,8.51,ROOF+.51,TOP-.43)
    for j in range(10):
        z = ROOF+.57+j*.16
        F.box(vents,'Peltre',10.37,16.08,8.39,8.55,z,z+.062)
    for j in range(3):
        x = 22.2+1.72*j
        F.box(plant,'Peltre',x,x+1.23,11,12.3,ROOF,ROOF+1.12)
        F.box(vents,'Hierro',x+.08,x+1.15,11.08,12.22,ROOF+1.12,ROOF+1.16)
        for k in range(8):
            s = x+.13+.13*k
            F.box(ribs,'Aluminio',s,s+.043,11.08,12.22,ROOF+1.16,ROOF+1.22)
    for part in (edge,plant,vents,ribs):
        part.finish()


def audit(rows):
    counts, bounds = [], []
    for tier in range(3):
        tris = [r for r in rows if r[3]<=tier]
        counts.append(len(tris))
        assert {r[1] for r in tris}==set(kit.GROUPS)
        points = {v for tri,*_ in tris for v in tri}
        bounds.append([(min(axis),max(axis)) for axis in zip(*points)])
        if tier<2:
            assert all(len({tuple(round(c*100) for c in v) for v in tri})==3 for tri,*_ in tris)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and all(n<=cap for n,cap in zip(counts,(5500,11000,23000)))
    assert bounds[0]==bounds[1]==bounds[2] and bounds[0][2][0]==0 and isclose(bounds[0][2][1],TOP,abs_tol=.00001)
    assert LOT.buffer(.000005).covers(MultiPoint({v[:2] for v in points}))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=BASE,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = HERE/'connie.blend',HERE/'connie.glb'
    lon,lat = PLAN['projection']['originLonLat']
    dx,dz = PLAN['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,COLORS
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See connie.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w297689217 v3 | 7 niveles totales | altura, fachada y acceso ilustrativos'
    scene['Origin'] = f'{X}, {Z} | {BASE} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'Avenida Central | XZ estimado ' + str(E['xz'])
    scene['BaseMetres'] = BASE
    for i,label in enumerate(NAMES,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),58
    for assemble in (base,portal,gallery,slabs,elevations,roof):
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
