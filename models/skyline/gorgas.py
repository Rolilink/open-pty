"""C1 · Gorgas. Estimated architecture, generated from the sibling plan in metres."""
import json
from math import dist, isclose, cos, sin, tau
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1] / '.cache/PAUSE'
    for path in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if path.is_symlink() or path.exists():
            raise SystemExit('Paused')


active()
import point as kit
from shapely import Polygon, MultiPoint

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
WAY = PLAN['features'][PLAN['baseFeature']]
RING = [(x-X, Z-z) for x,z in WAY['p'][:-1]]
LOT = Polygon(RING)
assert LOT.is_valid and LOT.exterior.is_ccw
D = PLAN['design']
E = D['entrance']
BASE, SILL = D['groundM'], D['foundationDepthM']
POD, PITCH, ROOF = D['podiumHeightM'], D['pitchM'], D['roofM']
TOP = D['heightM']
FLOORS = D['levels']-D['podiumLevels']
assert isclose(SILL+D['lobbyHeightM'], POD)
assert isclose(POD+FLOORS*PITCH, ROOF) and isclose(ROOF+D['serviceHeightM'], TOP)

COLLECTIONS = ('Zócalo y pendiente','Pórtico acanalado','Planta baja y celosías',
               'Forjados y aleros','Pórticos y ventanales','Parasoles de arcilla','Azotea y ventilación')
PALETTE = {
    'Piedra': ('Concrete','8D887B'), 'Grava': ('Concrete','ADA99B'),
    'Terrazo': ('Concrete','D4C4A8'), 'Caliza': ('Concrete','E8DDC5'),
    'Prefabricado': ('Concrete','F0E9D6'), 'Dintel': ('Concrete','B6A98D'),
    'Marfil': ('Paint','FBF1DA'), 'Junta': ('Paint','807466'),
    'Teja': ('Paint','C05C3D'), 'Barro': ('Paint','AD472D'),
    'Canto': ('Paint','E18A58'), 'Cocido': ('Paint','873C2D'),
    'Botella': ('Glass','1C4943'), 'Jade': ('Glass','2F6059'),
    'Selva': ('Glass','24554E'), 'Umbría': ('Glass','153735'),
    'Sombra': ('Metal','293734'), 'Latón': ('Metal','B18A58'),
    'Óxido': ('Metal','6B4C3D'), 'Aluminio': ('Metal','A4B4A8'),
    'Zinc': ('Metal','75867F')
}


class Edge:
    """Stations follow the way. Positive depth is left of each edge in Blender."""
    def __init__(self, a, b):
        self.a, self.w = a, dist(a,b)
        self.u, self.v = ((j-i)/self.w for i,j in zip(a,b))

    def xy(self, s, d):
        x,y = self.a
        return x+self.u*s-self.v*d, y+self.v*s+self.u*d

    def panel(self, part, mat, a,b,d,lo,hi):
        assert a<b and lo<hi
        kit.wall(part,mat,self.xy(a,d),self.xy(b,d),lo,hi)

    def rib(self, part, mat, a,b,d,e,lo,hi):
        self.panel(part,mat,a,b,d,lo,hi)
        kit.wall(part,mat,self.xy(b,d),self.xy(b,e),lo,hi)
        kit.wall(part,mat,self.xy(a,e),self.xy(a,d),lo,hi)

    def loop(self, a,b,d,e):
        assert a<b and d<e
        return [self.xy(s,t) for s,t in ((a,d),(b,d),(b,e),(a,e))]

    def box(self, part, mat, a,b,d,e,lo,hi,cap=None):
        part.prism(mat,self.loop(a,b,d,e),lo,hi,cap)

    def rake(self, part, mat, a,b,d,lo,hi):
        part.face(mat,(*self.xy(a,d),lo[0]),(*self.xy(b,d),lo[1]),
                  (*self.xy(b,d),hi[1]),(*self.xy(a,d),hi[0]))


SIDES = [Edge(a,b) for _,(a,b) in kit.edges(RING)]
F = SIDES[0]
C = F.w/2
L, R = C-E['widthM']/2, C+E['widthM']/2
DOOR, RUN = E['doorDepthM'], E['rampRunM']
LAND, LIP = round(E['landingM']-BASE,6), round(E['lipM']-BASE,6)
assert dist(F.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-6
assert dist((-F.v,-F.u),E['inwardXZ']) < 1e-10


def inset(d):
    loop = []
    for i,f in enumerate(SIDES):
        p = SIDES[i-1]
        k = d/(1+p.u*f.u+p.v*f.v)
        loop.append((f.a[0]-k*(f.v+p.v), f.a[1]+k*(f.u+p.u)))
    return loop


def lid(part, mat, loop, height, down=False):
    part.face(mat,*[(*p,height) for p in (reversed(loop) if down else loop)])


def plinth():
    stone = kit.Part(1,'Basamento escalonado en el acceso')
    lid(stone,'Piedra',RING,0,True)
    heights = [row[2]-BASE for row in PLAN['terrain']['samplesXZHeightM']]
    for i,f in enumerate(SIDES):
        for a,b in ([(0,L),(R,f.w)] if not i else [(0,f.w)]):
            def course(s):
                return min(SILL-.12,heights[i]+(heights[(i+1)%6]-heights[i])*s/f.w+.18)
            seam = [course(a),course(b)]
            bevel = [z+.055 for z in seam]
            f.rake(stone,'Piedra',a,b,0,(0,0),seam)
            f.rake(stone,'Junta',a,b,0,seam,bevel)
            f.rake(stone,'Dintel',a,b,0,bevel,(SILL,SILL))
    back = DOOR+.12
    notch = [F.xy(s,d) for s,d in ((L,0),(L,back),(R,back),(R,0))]
    lid(stone,'Terrazo',[RING[0],*notch,*RING[1:]],SILL)
    stone.finish()

    ramp = kit.Part(1,'Explanada con bombeo y descanso continuo')
    # The crossfall at the kerb dies out at the level landing. Split the
    # approach down its axis so the centre run survives centimetre baking.
    fall = E['lipCrossfallM']/2
    for a,b,ha,hb in [(L,C,LIP-fall,LIP),(C,R,LIP,LIP+fall)]:
        F.rake(ramp,'Piedra',a,b,0,(0,0),(ha,hb))
        u,v = (*F.xy(a,0),ha),(*F.xy(b,0),hb)
        w,t = (*F.xy(b,RUN),LAND),(*F.xy(a,RUN),LAND)
        ramp.face('Terrazo',u,v,w)
        ramp.face('Terrazo',u,w,t)
        # Carry the threshold below the jambs through centimetre rounding.
        lid(ramp,'Terrazo',F.loop(a,b,RUN,back),LAND)
    for s,h,k in [(L,LIP-fall,1),(R,LIP+fall,-1)]:
        loop = [(0,h),(RUN,LAND),(back,LAND),(back,SILL),(0,SILL)]
        ramp.face('Piedra',*[(*F.xy(s,d),z) for d,z in loop[::k]])
    ramp.finish()


def portico():
    hall = kit.Part(2,'Galería de Justo Arosemena')
    flutes = kit.Part(2,'Mid Estrías y bastidores de bronce')
    fine = kit.Part(2,'Near Juntas de piedra y artesonado')
    ceiling = POD-.55
    for a,b in ((L,C-1.65),(C+1.65,R)):
        F.panel(hall,'Botella',a,b,DOOR,LAND,ceiling)
        for j in range(1,4):
            s = a+(b-a)*j/4
            F.rib(flutes,'Latón',s-.025,s+.025,DOOR-.08,DOOR,LAND,ceiling)
    for a,b in ((C-1.65,C),(C,C+1.65)):
        F.panel(hall,'Umbría',a,b,DOOR,LAND,3.24)
        F.panel(hall,'Jade',a,b,DOOR,3.24,ceiling)
        F.box(flutes,'Óxido',a+.05,b-.05,DOOR-.075,DOOR,LAND,LAND+.16)
        F.box(fine,'Latón',a+.05,b-.05,DOOR-.08,DOOR-.075,LAND+.14,LAND+.16)
    for s in (C-1.65,C,C+1.65):
        F.rib(hall,'Latón',s-.043,s+.043,DOOR-.085,DOOR,LAND,ceiling)
    for s in (C-.19,C+.19):
        F.box(fine,'Latón',s-.022,s+.022,DOOR-.14,DOOR-.09,1.08,2.08)
        for z in (1.15,1.97):
            F.box(fine,'Óxido',s-.018,s+.018,DOOR-.09,DOOR,z,z+.04)
    F.box(hall,'Óxido',L,R,DOOR-.16,DOOR,3.17,3.31)
    lid(hall,'Dintel',F.loop(L,R,0,DOOR),ceiling,True)
    F.panel(hall,'Caliza',L,R,0,ceiling,POD-.36)
    for i in range(18):
        d = .14+i*.214
        F.box(fine,'Óxido' if i%3 else 'Latón',L,R,d,d+.055,ceiling-.07,ceiling)
    for sign in (-1,1):
        s = C+sign*E['widthM']/2
        depths = (0,DOOR) if sign<0 else (DOOR,0)
        kit.wall(hall,'Caliza',*(F.xy(s,d) for d in depths),SILL,ceiling)
        kit.wall(hall,'Caliza',*(F.xy(s,d) for d in ((.16,0) if sign<0 else (0,.16))),ceiling,POD-.36)
        for z in (2.12,2.72,3.32,3.92):
            kit.wall(fine,'Junta',*(F.xy(s-sign*.012,d) for d in depths),z,z+.018)
        s = C+sign*3.25
        F.box(hall,'Prefabricado',s-.44,s+.44,.11,1.1,.14,ceiling)
        F.box(hall,'Dintel',s-.5,s+.5,.06,1.15,.13,.63)
        F.box(hall,'Caliza',s-.5,s+.5,.06,1.15,4.25,ceiling)
        for j in range(-3,4):
            x = s+j*.12
            F.rib(flutes,'Marfil',x-.038,x+.038,.048,.11,.63,4.25)
            d = .6+j*.125
            for k in (-1,1):
                a,b = sorted((s+k*.44,s+k*.493))
                F.box(fine,'Caliza',a,b,d-.04,d+.04,.63,4.25)
    for p in (hall,flutes,fine):
        p.finish()


def slabs():
    for j in range(FLOORS+1):
        z = POD+j*PITCH
        slab = kit.Part(4,f'Alero continuo {j+1}')
        detail = kit.Part(4,f'Mid Goterón {j+1}')
        lid(slab,'Dintel',RING,z-.36,True)
        lid(slab,'Grava' if j==FLOORS else 'Caliza',RING,z)
        for i,f in enumerate(SIDES):
            f.panel(slab,'Marfil',0,f.w,0,z-.29,z)
            f.panel(slab,'Junta',0,f.w,0,z-.36,z-.29)
            f.box(detail,'Dintel',.25,f.w-.25,.03,.085,z-.402,z-.36)
        slab.finish()
        detail.finish()


def shell(part, lo,hi, lobby=False):
    """Opaque corners, closed party wall and deep window reveals."""
    corners = inset(.16)
    for i,f in enumerate(SIDES):
        a,b = corners[i],corners[(i+1)%len(corners)]
        if i>=4:
            kit.wall(part,'Caliza',a,b,lo,hi)
            continue
        corner = 1.4 if lobby else 1.22
        kit.wall(part,'Caliza',a,f.xy(corner,.16),lo,hi)
        kit.wall(part,'Caliza',f.xy(f.w-corner,.16),b,lo,hi)
    f = SIDES[4]
    for j in range(1,6):
        s = j*f.w/6
        f.rib(part,'Prefabricado',s-.12,s+.12,.07,.16,lo,hi)


def bays(f, a,b,n):
    width = (b-a)/n
    for j in range(n):
        yield j,a+j*width,a+(j+1)*width


def lobby():
    shell_part = kit.Part(3,'Planta baja de piedra y vidrio')
    structure = kit.Part(3,'Soportes y dinteles')
    slats = kit.Part(3,'Mid Celosías de ventilación')
    frame = kit.Part(3,'Near Carpintería y parteluces bajos')
    hi = POD-.36
    shell(shell_part,SILL,hi,True)
    for i,f in enumerate(SIDES[:4]):
        spans = [(1.4,L,3),(R,f.w-1.4,3)] if i==0 else [(1.4,f.w-1.4,(0,8,7,2)[i])]
        for start,end,count in spans:
            for j,a,b in bays(f,start,end,count):
                f.panel(shell_part,'Botella' if j%2 else 'Selva',a,b,1.18,SILL,3.82)
                f.panel(shell_part,'Sombra',a,b,1.18,3.82,hi)
                for s in ([a,b] if j==0 else [b]):
                    left = s if s==start else s-.21
                    right = s if abs(s-end)<.001 else s+.21
                    # The two portal jambs already have full-depth returns.
                    f.panel(structure,'Caliza',left,right,.16,SILL,hi)
                    if i or not isclose(right,L):
                        kit.wall(structure,'Caliza',f.xy(right,.16),f.xy(right,1.18),SILL,hi)
                    if i or not isclose(left,R):
                        kit.wall(structure,'Caliza',f.xy(left,1.18),f.xy(left,.16),SILL,hi)
                    f.rib(frame,'Dintel',left+.045,right-.045,.13,.16,SILL,SILL+.36)
                l,r = a+.21,b-.21
                f.box(structure,'Dintel',l,r,.28,1.18,3.71,3.83)
                f.rib(structure,'Latón',(a+b)/2-.04,(a+b)/2+.04,.99,1.18,SILL,3.71)
                for k in range(5):
                    h = 3.91+.174*k
                    f.box(slats if k%2==0 else structure,'Teja' if k%2 else 'Barro',l,r,.38,.78,h,h+.067,'Canto')
                for s in (l+.11,r-.11):
                    f.rib(frame,'Óxido',s-.03,s+.03,.755,1.18,3.83,hi)
                for s in ((3*l+r)/4,(l+3*r)/4):
                    f.rib(frame,'Zinc',s-.024,s+.024,1.11,1.18,SILL,3.71)
                f.box(frame,'Óxido',l,r,1.09,1.18,SILL,SILL+.15)
    for part in (shell_part,structure,slats,frame):
        part.finish()


def visor(f, part, a,b,h, reverse, smaller=False):
    """A folded clay hood. The deepest facet alternates on successive storeys."""
    shift = .18 if smaller else 0
    p = [(a,.39+shift),(a+.32*(b-a),.035+shift),(b,.19+shift)]
    if reverse:
        p = [(a+b-s,d) for s,d in reversed(p)]
    loop = [f.xy(s,d) for s,d in p+[(b,1.18),(a,1.18)]]
    t = .092 if smaller else .19
    lid(part,'Cocido',loop,h,True)
    lid(part,'Canto',loop,h+t)
    for i,(x,y) in kit.edges(loop):
        if i!=3:
            kit.wall(part,'Barro' if smaller else 'Teja',x,y,h,h+t)


def upper(level):
    lo = POD+level*PITCH
    hi = lo+PITCH-.36
    def piece(group,name):
        return kit.Part(group,f'{name} · nivel {level+2}')
    wall = piece(5,'Fachada de hormigón y vidrio')
    clay = piece(6,'Viseras alternas')
    secondary = piece(6,'Mid Aletas y segunda visera')
    frames = piece(5,'Mid Marcos y antepechos')
    fine = piece(5,'Near Despiece de huecos')
    braces = piece(6,'Near Ménsulas y lamas')
    shell(wall,lo,hi)
    for i,f in enumerate(SIDES[:4]):
        for j,a,b in bays(f,1.4,f.w-1.4,(7,8,7,2)[i]):
            for s in ([a,b] if not j else [b]):
                f.rib(wall,'Prefabricado',s-.18,s+.18,.16,1.18,lo,hi)
                f.panel(fine,'Dintel',s-.045,s+.045,.145,lo,hi)
                for k in (-1,1):
                    x = s+k*.073
                    f.rib(fine,'Marfil',x-.018,x+.018,.116,.16,lo,hi)
            # A high/low pair of staggered sunshades above each green light.
            l,r = a+.18,b-.18
            c = (l+r)/2
            flip = (level+j+i)%2
            h = lo+(1.79 if flip else 2.14)
            f.panel(wall,('Jade','Selva','Botella')[(i+j+level)%3],l,r,1.18,lo,hi)
            f.panel(wall,'Aluminio',c-.035,c+.035,1.08,lo,hi)
            visor(f,clay,l,r,h,flip)
            visor(f,secondary,l,r,h+.38,flip,True)
            u = l+.25 if flip else r-.25
            f.rib(clay,'Barro',u-.057,u+.057,.31,1.18,lo,h)
            f.panel(frames,'Umbría',l,r,1.14,lo,lo+.43)
            f.box(frames,'Dintel',l,r,.64,1.14,lo+.43,lo+.51,'Caliza')
            f.panel(frames,'Zinc',l,r,1.07,h-.025,h+.043)
            for s in ((l+c)/2,(r+c)/2):
                f.rib(fine,'Aluminio',s-.023,s+.023,1.095,1.18,lo+.51,hi)
                f.box(braces,'Óxido',s-.033,s+.033,.46,1.16,h-.09,h)
            f.box(braces,'Óxido',c-.033,c+.033,.62,1.16,h+.29,h+.38)
            for s in (l+.018,r-.018):
                f.panel(fine,'Sombra',s-.018,s+.018,1.1,lo+.51,hi)
            f.panel(fine,'Latón',l,r,1.09,lo+.84,lo+.877)
            f.box(braces,'Teja',u-.088,u+.088,.21,.31,lo+.02,h-.01,'Canto')
            f.box(braces,'Canto',l,r,.49,1.07,h-.32,h-.253)
    for part in (wall,clay,secondary,frames,fine,braces):
        part.finish()


def roof():
    parapet = kit.Part(7,'Pretil y vierteaguas')
    plant = kit.Part(7,'Casetón y tomas de aire')
    vents = kit.Part(7,'Mid Rejillas y conductos')
    fins = kit.Part(7,'Near Ventiladores y remates')
    rim = ROOF+D['parapetM']
    for offset,width,lo,hi,mat in [(.14,.22,ROOF,rim-.09,'Caliza'),(.1,.3,rim-.09,rim,'Marfil')]:
        outer,inner = inset(offset),inset(offset+width)
        for i,(a,b) in kit.edges(outer):
            k = (i+1)%len(inner)
            kit.wall(parapet,mat,a,b,lo,hi)
            kit.wall(parapet,mat,inner[k],inner[i],lo,hi)
            lid(parapet,mat,[a,b,inner[k],inner[i]],hi)
    F.box(plant,'Caliza',C-4,C+4,14,18,ROOF,TOP-.22)
    F.box(plant,'Prefabricado',C-4.25,C+4.25,13.74,18.26,TOP-.22,TOP,'Grava')
    for s in (C-2.45,C,C+2.45):
        F.panel(plant,'Sombra',s-.95,s+.95,13.98,ROOF+.27,TOP-.47)
        for k in range(8):
            z = ROOF+.33+k*.19
            F.box(vents,'Zinc',s-.95,s+.95,13.82,14,z,z+.074)
    for sign in (-1,1):
        s = C+sign*7.3
        F.box(plant,'Piedra',s-1.3,s+1.3,11,17,ROOF,ROOF+.27)
        F.box(plant,'Zinc',s-1.13,s+1.13,11.15,16.85,ROOF+.27,ROOF+1.27,'Aluminio')
        a,b = sorted((s,C+sign*4))
        F.box(vents,'Aluminio',a,b,15,16,ROOF+.37,ROOF+.97)
        for k in range(3):
            d = 12.2+k*1.8
            def circle(radius):
                return [F.xy(s+radius*cos(tau*j/16),d+radius*sin(tau*j/16)) for j in range(16)]
            z = ROOF+1.27
            vents.prism('Zinc',circle(.78),z,z+.12,'Sombra')
            fins.prism('Aluminio',circle(.18),z+.12,z+.23)
            for j in range(-4,5):
                x = .15*j
                y = (.78**2-x*x)**.5
                F.box(fins,'Zinc',s+x-.014,s+x+.014,d-y,d+y,z+.12,z+.16)
    for p in (parapet,plant,vents,fins):
        p.finish()


def audit(rows):
    counts, bounds = [], []
    for tier,limit in enumerate((5500,11000,23000)):
        selected = [r for r in rows if r[3]<=tier]
        assert {r[1] for r in selected}==set(kit.GROUPS)
        counts.append(len(selected))
        print('Tier',tier,len(selected))
        assert counts[-1]<=limit
        points = {p for tri,*_ in selected for p in tri}
        bounds.append([(min(a),max(a)) for a in zip(*points)])
        if tier<2:
            assert all(len({tuple(round(v*100) for v in p) for p in tri})==3 for tri,*_ in selected)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2]==(0,TOP)
    assert LOT.buffer(.000005).covers(MultiPoint({p[:2] for p in points}))
    x,y,u,v = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=BASE,heightM=TOP,foundationDepthM=SILL,
                bounds=[round(a,4) for a in (X+x,Z-v,X+u,Z-y)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND, kit.GLB = ROOT/'gorgas.blend', ROOT/'gorgas.glb'
    lon,lat = PLAN['projection']['originLonLat']
    dx,dz = PLAN['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See gorgas.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w385872851 v4 | 5 niveles totales | altura, fachada y acceso estimados'
    scene['Origin'] = f'{X}, {Z} | {BASE} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = E['edge']+' | XZ estimado '+str(E['xz'])
    scene['BaseMetres'] = BASE
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),56
    plinth()
    portico()
    lobby()
    slabs()
    for level in range(FLOORS):
        active()
        upper(level)
    roof()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    rows = list(kit.geometry())
    assert audit(rows)==placement
    kit.export(rows)
    print('PLACEMENT',json.dumps(placement))


if __name__=='__main__':
    build()
