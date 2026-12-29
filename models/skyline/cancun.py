"""Residencial Turístico Cancún · C1 · .venv-blender/bin/python -B models/skyline/cancun.py

© OpenStreetMap contributors ODbL-1.0. See cancun.plan.json for elevation
notices and estimated dimensions. Original architectural details CC0 1.0.
"""
import json
from math import cos, sin, pi, dist, hypot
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
from point import wall

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
RING = PLAN['features'][PLAN['baseFeature']]['p']
D = PLAN['design']
GROUND, TOP = D['groundM'], D['heightM']
FIRST, PITCH, ROOF = D['firstSlabM'], D['pitchM'], D['roofCapM']
ENTRY = D['entrance']
DOOR = ENTRY['doorDepthM']
FLOOR = round(ENTRY['landingM'] - GROUND, 5)
START = round(ENTRY['startM'] - GROUND, 5)
SLABS = (FIRST, FIRST+PITCH, ROOF)
assert FIRST == D['podiumHeightM'] and FIRST + 2*PITCH == ROOF
assert TOP == ROOF + D['roofScreenM']

# Looking into the frontage from Calle 33, left to right from node 1 to 0.
A, B, C, E = RING[:4]
W = dist(A,B)
U, V = ((a-b)/W for a,b in zip(A,B))
CENTER = round(dist(B,ENTRY['xz']), 6)


def local(pt):
    x,z = pt[0]-B[0], pt[1]-B[1]
    return x*U+z*V, x*V-z*U


LX, LY = local(C)
RX, RY = local(E)
S = LX/LY
T = (RX-W)/RY
BACK = min(LY,RY)-.025
BAYS = (CENTER, 7.11)


def right(y):
    return W + T*y - D['partyWallInsetM']*hypot(1,T)


class Part(kit.Part):
    """Façade coordinates run along the wall and then into it."""
    def __init__(self, number, name, side='front'):
        super().__init__(number, name)
        self.side = side

    def vertex(self, s, d, z):
        if self.side == 'west':
            x,y = S*(BACK-s)+d, BACK-s
        elif self.side == 'rear':
            x,y = RX-s, BACK-d
        else:
            x,y = s,d
        return B[0]-X+U*x+V*y, Z-B[1]-V*x+U*y, z

    def face(self, mat, *pts):
        super().face(mat, *(self.vertex(*pt) for pt in pts))

    def flat(self, mat, path, z):
        self.face(mat, *((x,y,z) for x,y in path))

    def band(self, mat, path, lo, hi):
        for a,b in zip(path,path[1:]):
            wall(self,mat,a,b,lo,hi)

    def panel(self, mat, a, b, d, lo, hi):
        wall(self,mat,(a,d),(b,d),lo,hi)


COLLECTIONS = ('Zócalo y umbral','Arquería de Calle 33','Vanos y portales',
               'Losas y medianera','Balcones de hierro','Celosías de poniente','Azotea')
PALETTE = {
    'Concha': ('Paint','fff0ce'), 'Lino': ('Paint','eedaba'),
    'Laguna': ('Paint','318b7e'), 'Menta': ('Paint','83c5ae'),
    'Mangle': ('Paint','175653'), 'Sombra': ('Paint','685e53'),
    'Piedra': ('Concrete','a69a88'), 'Arena': ('Concrete','d2bea0'),
    'Caliza': ('Concrete','f3e6ca'), 'Azotea': ('Concrete','cbc7b8'),
    'Barro': ('Concrete','bd6546'), 'Teja': ('Concrete','de9264'),
    'Cacao': ('Concrete','81442d'), 'Hierro': ('Metal','233539'),
    'Bronce': ('Metal','b38452'), 'Zinc': ('Metal','74888a'),
    'Vidrio': ('Glass','29505b'), 'Cielo': ('Glass','63929a'),
    'Agua': ('Glass','41757a'), 'Fondo': ('Glass','192f36'),
}


def footprint(front, inset=.025):
    return [(inset+S*front,front),(right(front),front),
            (right(BACK),BACK),(inset+S*BACK,BACK)]


def threshold():
    p = Part(1,'Zócalo continuo y rampa a calle')
    a,b = (CENTER+i*ENTRY['widthM']/2 for i in (-1,1))
    run = ENTRY['rampLengthM']
    f = .012
    ring = footprint(f)
    # Notch the plinth for the slope. Its flat top runs under the doors.
    path = [ring[0],(a,f),(a,run),(b,run),(b,f),*ring[1:]]
    p.flat('Arena',path,FLOOR)
    p.flat('Piedra',ring[::-1],0)
    p.band('Piedra',path[4:]+path[:2],0,FLOOR)
    p.panel('Piedra',a,b,f,0,START)
    p.face('Caliza',(a,f,START),(b,f,START),(b,run,FLOOR),(a,run,FLOOR))
    p.face('Piedra',(a,f,START),(a,run,FLOOR),(a,f,FLOOR))
    p.face('Piedra',(b,f,FLOOR),(b,run,FLOOR),(b,f,START))
    p.finish()


def arcade():
    p = Part(2,'Arcos rebajados y machones')
    m = Part(2,'Mid Molduras de cal y capiteles')
    n = Part(2,'Near Filetes, claves y basas')
    spring, high, radius = 2.70, FIRST-.21, 1.88
    for a,b in ((.08,.67),(4.43,5.23),(8.99,9.62)):
        p.band('Laguna',[(a,.85),(a,.15),(b,.15),(b,.85),(a,.85)],FLOOR,high)
        m.box('Mangle',a-.02,b+.02,.095,.89,FLOOR-.02,.72)
        m.box('Concha',a-.025,b+.025,.085,.88,spring-.13,spring)
        n.box('Lino',a+.04,b-.04,.128,.165,.79,spring-.18)
        n.box('Menta',a-.03,b+.03,.062,.9,.72,.78)
        n.box('Mangle',a-.02,b+.02,.078,.86,spring-.19,spring-.13)
    for c in BAYS:
        def arch(i, extra=0):
            t = pi*i/16
            return c-(radius+extra)*cos(t),spring+(.53+extra)*sin(t)
        for i in range(16):
            a,z = arch(i)
            b,h = arch(i+1)
            p.face('Laguna',(a,.15,z),(b,.15,h),(b,.15,high),(a,.15,high))
            p.face('Lino',(b,.85,h),(a,.85,z),(a,.85,high),(b,.85,high))
            p.face('Concha',(a,.85,z),(b,.85,h),(b,.15,h),(a,.15,z))
            for part,low,up,d,col in ((m,0,.15,.093,'Concha'),(n,.16,.2,.119,'Menta')):
                l,r = arch(i,low),arch(i+1,low)
                u,v = arch(i,up),arch(i+1,up)
                part.face(col,(l[0],d,l[1]),(r[0],d,r[1]),(v[0],d,v[1]),(u[0],d,u[1]))
                part.face('Lino',(l[0],.15,l[1]),(r[0],.15,r[1]),(r[0],d,r[1]),(l[0],d,l[1]))
                part.face(col,(u[0],d,u[1]),(v[0],d,v[1]),(v[0],.15,v[1]),(u[0],.15,u[1]))
        n.box('Caliza',c-.115,c+.115,.06,.16,3.20,3.52)
    for part in p,m,n:
        part.finish()


def curve(c, inset=0):
    """Quarter-circle returns into a straight balcony front."""
    path = [(c-2.17+inset,1.38)]
    for sign in (-1,1):
        for i in range(6):
            t = (i if sign<0 else 5-i)*pi/10
            path.append((c+sign*(1.60+(.57-inset)*cos(t)),.63-(.57-inset)*sin(t)))
    return path+[(c+2.17-inset,1.38)]


def structure():
    for i,(lo,z) in enumerate(zip((FLOOR,*SLABS),SLABS)):
        p = Part(4,f'Placa y muros · nivel {i+1}')
        h = z-.21
        # Flat party wall runs up to the coping, with no openings.
        front = DOOR+.06 if not i else 1.68
        end = BACK-.38
        p.band('Lino',[(right(.91),.91),(right(end),end),
                       (.42+S*end,end),(.42+S*front,front)],lo,h)
        p.band('Laguna',[(9.28,front),(9.28,.91),(right(.91),.91)],lo,h)
        p.panel('Concha',.42+S*front,9.28,front,lo,h)
        if not i:
            p.box('Mangle',.08,9.62,.155,1.04,h-.06,h+.09)
        ring = footprint(.91)
        lip = [ring[0]]
        for c in BAYS:
            path = curve(c)
            lip.extend([(path[0][0],.91),*path[1:-1],(path[-1][0],.91)])
        lip.extend(ring[1:])
        # Carry the roof continuously over both curved balconies and
        # the spaces between their returns, up to the street edge.
        if i==2:
            lip = footprint(.025)
        p.flat('Caliza',lip[::-1],h)
        p.flat('Azotea' if i==2 else 'Arena',lip,z)
        p.band('Laguna',lip+[lip[0]],h,h+.065)
        p.band('Concha',lip+[lip[0]],h+.065,z)
        p.finish()


def portals():
    for i,(floor,z) in enumerate(zip((FLOOR,*SLABS),SLABS)):
        p = Part(3,f'Puertas y dinteles · {i+1}')
        m = Part(3,f'Mid Carpintería y lamas · {i+1}')
        n = Part(3,f'Near Junquillos y tiradores · {i+1}')
        depth = DOOR if not i else 1.62
        for j,c in enumerate(BAYS):
            a,b = c-1.57,c+1.57
            sill = floor+(.52 if not i and j else 0)
            head = floor+2.62
            # Glass is at the specified depth. Set the opaque back wall
            # behind it and carry the jambs forward into the arcade.
            d = depth
            p.panel(('Vidrio','Agua','Cielo')[(i+j)%3],a,b,d,sill,head)
            for x in (a,b):
                p.box('Laguna',x-.095,x+.095,d-.24,d+.08,floor,head+.12)
            p.box('Mangle',a-.16,b+.16,d-.27,d+.08,head,head+.13)
            p.box('Hierro',a,b,d-.08,d+.01,floor+2.12,floor+2.20)
            for k in (-1,0,1):
                x = c+k*.78
                p.panel('Hierro',x-.032,x+.032,d-.04,sill,floor+2.12)
                m.box('Hierro',x-.027,x+.027,d-.09,d-.03,sill,floor+2.12)
                n.panel('Bronce',x-.012,x+.012,d-.101,sill,floor+2.12)
            for k in range(4):
                m.panel('Zinc',a+.06,b-.06,d-.067,floor+2.24+k*.095,floor+2.28+k*.095)
            # Only openings reaching the floor have pulls. The sill is a display window.
            if sill == floor:
                for s in (-1,1):
                    x = c+s*.11
                    n.box('Bronce',x-.02,x+.02,d-.15,d-.105,floor+.85,floor+1.35)
                    for offset in (.90,1.3):
                        n.box('Hierro',x-.016,x+.016,d-.105,d+.01,floor+offset,floor+offset+.03)
            if sill>floor:
                p.box('Piedra',a,b,d-.16,d+.02,floor-.01,sill)
                for k in range(7):
                    n.panel('Laguna',a+.13+k*.42,a+.48+k*.42,d-.18,floor+.08,sill-.06)
        if i:
            for x in (.50,4.83,9.16):
                p.box('Menta',x-.18,x+.18,1.00,depth+.08,floor-.015,z-.19)
                m.box('Concha',x-.095,x+.095,.955,1.03,floor,z-.21)
                n.panel('Laguna',x-.04,x+.04,.93,floor+.11,z-.33)
        for part in p,m,n:
            part.finish()


def balconies():
    for i,z in enumerate(SLABS[:2]):
        p = Part(5,f'Baranda curva · {i+2}')
        m = Part(5,f'Mid Montantes · {i+2}')
        n = Part(5,f'Near Hierro y anillos · {i+2}')
        for c in BAYS:
            rail = curve(c,.11)
            p.band('Hierro',rail,z+.96,z+1.04)
            p.band('Mangle',rail,z+.10,z+.16)
            inn = curve(c,.18)
            m.band('Hierro',inn[::-1],z+.96,z+1.04)
            for k in range(len(rail)-1):
                m.flat('Bronce',[rail[k],rail[k+1],inn[k+1],inn[k]],z+1.04)
            for k,(a,b) in enumerate(zip(rail,rail[1:])):
                count = max(1,round(dist(a,b)/.13))
                for j in range(count):
                    x,y = kit.mix(a,b,j/count)
                    q = p if j%4==0 and (count>1 or k%2==1) else m if j%2==0 else n
                    r = .025 if q is p else .014
                    q.box('Hierro',x-r,x+r,y-r,y+r,z+.02,z+1)
                    if count>10 and j%4==0:
                        n.box('Bronce',x-.041,x+.041,y-.04,y+.04,z+.68,z+.75)
            n.band('Hierro',curve(c,.13),z+.79,z+.825)
        for part in p,m,n:
            part.finish()


def facades():
    for side,centres in (('west',[2,5,8,11,14,17,20,23]),
                         ('rear',[1.85,4.85,7.85])):
        p = Part(6,'Huecos y parasoles · '+side,side)
        m = Part(6,'Mid Aletas y aleros · '+side,side)
        n = Part(6,'Near Persianas y perfiles · '+side,side)
        for i,(floor,z) in enumerate(zip((FLOOR,*SLABS),SLABS)):
            for j,c in enumerate(centres):
                if side=='west' and j in (0,4):
                    lattice(p,m,n,c,floor,z)
                    continue
                lo = floor+(.74 if i else .89)
                hi = floor+2.42
                a,b = c-.97,c+.97
                glass = 'Fondo' if not i else ('Vidrio','Agua','Cielo')[(i+j)%3]
                p.panel(glass,a,b,.345,lo,hi)
                p.box('Laguna',a-.12,b+.12,.09,.45,hi,hi+.15)
                p.box('Caliza',a-.12,b+.12,.17,.45,lo-.13,lo)
                for x in (a,b):
                    p.box('Menta',x-.07,x+.07,.21,.44,lo-.01,hi+.01)
                p.panel('Hierro',c-.035,c+.035,.27,lo,hi)
                m.box('Mangle',a-.15,b+.15,.055,.43,hi+.15,hi+.21)
                m.box('Hierro',a,b,.24,.36,hi-.43,hi-.38)
                for x in (c-.47,c,c+.47):
                    m.box('Hierro',x-.022,x+.022,.23,.35,lo,hi-.43)
                    n.panel('Zinc',x-.012,x+.012,.215,lo+.03,hi-.45)
                for k in range(4 if i else 14):
                    h = hi-.095-k*.09 if k<4 else hi-.53-(k-4)*.145
                    n.box('Zinc' if i else 'Mangle',a+.08,b-.08,.15,.222,h,h+.048)
                if i:
                    n.box('Concha',a-.14,b+.14,.135,.40,lo-.16,lo-.115)
        for part in p,m,n:
            part.finish()


def lattice(p,m,n,c,lo,z):
    # Staggered open brickwork shading the deep west bays.
    p.panel('Fondo',c-1.2,c+1.2,.36,lo,z-.21)
    for x in (c-1.22,c+1.22):
        p.box('Cacao',x-.07,x+.07,.11,.44,lo,z-.21)
    for k in range(10):
        h = lo+.14+k*.30
        q = p if k%3==0 else m
        q.box('Barro',c-1.15,c+1.15,.105,.33,h,h+.085)
        if k==9:
            break
        for j in range(7):
            x = c-.99+j*.30+(k%2)*.15
            q = m if j%3==1 else n
            q.box('Teja' if (k+j)%3 else 'Barro',x,x+.138,.075,.31,h+.08,h+.305)
    p.box('Teja',c-1.15,c+1.15,.106,.32,lo+2.92,z-.21)


def roof():
    p = Part(7,'Pretil y caja de escalera')
    m = Part(7,'Mid Albardilla y respiraderos')
    n = Part(7,'Near Remates y lamas de ventilación')
    outside = footprint(.20,.08)
    inside = [(.26,.38),(right(.38)-.18,.38),
              (right(BACK-.18)-.18,BACK-.18),(.26+S*BACK,BACK-.18)]
    for k in range(4):
        a,b = outside[k-1],outside[k]
        u,v = inside[k-1],inside[k]
        wall(p,'Concha',a,b,ROOF,ROOF+.53)
        wall(p,'Arena',v,u,ROOF,ROOF+.53)
        p.flat('Caliza',[a,b,v,u],ROOF+.53)
        wall(m,'Laguna',a,b,ROOF+.53,ROOF+.60)
        wall(m,'Laguna',v,u,ROOF+.53,ROOF+.60)
        m.flat('Menta',[a,b,v,u],ROOF+.60)
    for a,b,y,end,h in ((1.36,4.71,21.04,25.7,TOP),(5.4,7.66,22.8,24.63,ROOF+1.12)):
        p.box('Lino',a,b,y,end,ROOF-.03,h-.16)
        p.box('Laguna',a-.14,b+.14,y-.14,end+.14,h-.18,h,'Caliza')
        p.panel('Mangle',a+.23,b-.23,y-.04,ROOF+.13,h-.29)
        m.box('Zinc',a+.24,b-.24,y-.12,y+.01,h-.34,h-.26)
        for j in range(1,int(b-a)):
            m.box('Hierro',a+j-.032,a+j+.032,y-.11,y+.02,ROOF+.13,h-.29)
        for j in range(int((h-ROOF-.53)/.135)):
            z = ROOF+.20+j*.135
            n.box('Zinc',a+.25,b-.25,y-.135,y-.05,z,z+.05)
    for part in p,m,n:
        part.finish()


def audit(tris):
    counts, bounds = [], []
    for tier in range(3):
        rows = [t for t in tris if t[3]<=tier]
        assert {r[1] for r in rows} == set(kit.GROUPS)
        pts = {v for tri,*_ in rows for v in tri}
        bounds.append([(min(axis),max(axis)) for axis in zip(*pts)])
        counts.append(len(rows))
        for x,y,z in pts:
            u,v = local((X+x,Z-y))
            # Convex outline, tested against all four half planes.
            assert 0 <= v <= min(LY,RY) and S*v <= u <= right(v)+.000002,(u,v,z)
        for tri,*_ in rows:
            assert len({tuple(round(c*100) for c in pt) for pt in tri})==3,tri
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2][0]==0 and abs(bounds[0][2][1]-TOP)<.00001
    assert all(n<=budget for n,budget in zip(counts,(5500,11000,23000))),counts
    xs,zs = zip(*RING)
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,
                foundationDepthM=D['foundationDepthM'],
                bounds=[min(xs),min(zs),max(xs),max(zs)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = Path(__file__).resolve().with_suffix('.blend')
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See cancun.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1572284578 v1 | 3 levels | height and facade estimated'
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
                view.view_location,view.view_distance = (0,0,5.3),33
                view.view_rotation = Vector((V+.25*U,U-.25*V,-.14)).to_track_quat('-Z','Y')
    for assemble in (threshold,arcade,structure,portals,balconies,facades,roof):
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
