"""C1 · P.H. Marina Terraces. Run .venv-blender/bin/python -B models/skyline/marina.py.
Plan © OpenStreetMap contributors ODbL-1.0. Heights, entrance and façade estimated.
See marina.plan.json for the pinned outlines, elevation notices and design assumptions.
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
from point import Part, wall, mix, edges
from shapely.geometry import Polygon, MultiPoint

PLAN = json.loads((ROOT / 'marina.plan.json').read_text())
D = PLAN['design']
X, Z = PLAN['base']
SILL = D['foundationDepthM']
LOBBY = SILL + D['lobbyHeightM']
STEP = D['pitchM']
POD = D['podiumHeightM']
ROOF = D['roofM']
N = D['levels'] - D['podiumLevels']
assert abs(LOBBY + STEP*(D['podiumLevels']-1) - POD) < 1e-6
assert abs(POD + N*STEP - ROOF) < 1e-6

COLLECTIONS = ('Basamento', 'Vestíbulo norte', 'Celosías del podio', 'Losas y retranqueos',
               'Ventanales y aletas', 'Galerías diagonales', 'Cubierta técnica')
PALETTE = {
    'Perla': ('Concrete', 'f4f2e9'), 'Marfil': ('Paint', 'e8e1cf'),
    'Cal': ('Paint', 'fffdf6'), 'Niebla': ('Concrete', 'c2ccca'),
    'Intrados': ('Concrete', '9aa9a8'), 'Azotea': ('Concrete', 'aeb7b4'),
    'Piedra': ('Concrete', 'b49a7e'), 'Arena': ('Concrete', 'd6bd99'),
    'Bronce': ('Metal', '917458'), 'Champan': ('Metal', 'd3c4a9'),
    'Aluminio': ('Metal', 'bccbc8'), 'Pizarra': ('Metal', '384e52'),
    'Grafito': ('Metal', '26393c'), 'Laguna': ('Glass', '41747a'),
    'Estuario': ('Glass', '345961'), 'Marea': ('Glass', '58858a'),
    'Bruma': ('Glass', '83a9a9'), 'Portal': ('Glass', '203d44')
}


def outline(key, order):
    p = PLAN['features'][PLAN[key]]['p']
    return [(p[i][0]-X, Z-p[i][1]) for i in order]


# Both rings start at the east end of the shared Calle 42 edge and run CCW.
LOT = outline('baseFeature', (5,6,7,0,1,2,3,4))
TOWER = outline('towerFeature', (1,0,9,8,7,6,5,4,3,2))


def sub(a, b):
    return a[0]-b[0], a[1]-b[1]


def cross(a, b):
    return a[0]*b[1]-a[1]*b[0]


class Bay:
    """Metres along the wall and inward, relative to its first corner."""
    def __init__(self, a, b):
        self.a = a
        self.length = dist(a,b)
        self.u = tuple(v/self.length for v in sub(b,a))

    def p(self, x, d):
        u,v = self.u
        return self.a[0]+u*x-v*d, self.a[1]+v*x+u*d

    def panel(self, part, color, x, y, d, low, high):
        wall(part,color,self.p(x,d),self.p(y,d),low,high)

    def block(self, part, color, x, y, d, back, low, high, cap=None):
        assert x < y and d < back
        part.prism(color,[self.p(x,d),self.p(y,d),self.p(y,back),self.p(x,back)],low,high,cap)

    def blade(self, part, color, x, y, d, back, low, high):
        # Three exposed sides of a vertical extrusion set into the backing.
        a,b = self.p(x,d),self.p(y,d)
        wall(part,color,self.p(x,back),a,low,high)
        wall(part,color,a,b,low,high)
        wall(part,color,b,self.p(y,back),low,high)


def inset(ring, depths):
    """Intersect offset lines to keep the two west returns and tapered tip."""
    sides = [Bay(a,b) for _,(a,b) in edges(ring)]
    result = []
    for i,s in enumerate(sides):
        t = sides[i-1]
        d = depths[i] if isinstance(depths,list) else depths
        e = depths[i-1] if isinstance(depths,list) else depths
        x = cross(sub(t.p(0,e),s.p(0,d)),t.u)/cross(s.u,t.u)
        result.append(s.p(x,d))
    assert Polygon(result).is_valid
    return result


def rim(part, outer, inner, bottom, top, color, cap):
    for i,(a,b) in edges(outer):
        c,d = inner[(i+1)%len(inner)],inner[i]
        wall(part,color,a,b,bottom,top)
        wall(part,'Intrados',c,d,bottom,top)
        part.face(cap,*[(*p,top) for p in (a,b,c,d)])


def podium():
    edge = inset(LOT,.04)
    base = Part(1,'Zapata continua')
    base.prism('Piedra',edge,0,SILL,'Arena')
    base.finish()
    plates = Part(1,'Siete niveles y antepecho')
    for i in range(D['podiumLevels']-1):
        z = LOBBY+i*STEP
        plates.prism('Perla',edge,z-.26,z,'Niebla')
    plates.prism('Marfil',edge,POD-1.04,POD-.76,'Azotea')
    rim(plates,inset(LOT,.10),inset(LOT,.29),POD-.76,POD-.01,'Perla','Cal')
    plates.finish()

    # The two small changes in alignment at the front remain in the slabs.
    # Extend the shared frontage line to meet the ends of the recessed walls.
    walls = [LOT[0],LOT[1],*LOT[3:7]]
    west,east = Bay(*LOT[2:4]),Bay(*LOT[6:8])
    front = Bay(*LOT[:2])
    for i,side in [(0,east),(1,west)]:
        walls[i] = front.p(cross(sub(side.a,front.a),side.u)/cross(front.u,side.u),0)
    ground = inset(walls,[D['entrance']['doorDepthM'],.94,.52,.52,.52,.94])
    upper = inset(walls,.74)
    hall = Part(2,'Paños retranqueados')
    hall.prism('Portal',ground,SILL-.01,LOBBY-.24)
    hall.finish()
    shell = Part(3,'Fondo de ventilación')
    shell.prism('Grafito',upper,LOBBY-.08,POD-1)
    shell.finish()
    entry(front,ground)
    screens(upper)


def entry(f, ground):
    portal = Part(2,'Pórtico de piedra y marquesina')
    glazing = Part(2,'Mid Marcos y puertas de dos hojas')
    lining = Part(2,'Near Juntas y tiradores')
    axis = D['entrance']['axisXZ']
    center = dist(f.a,(axis[0]-X,Z-axis[1]))
    a,b = center-1.2,center+1.2
    for x in (-.38,3.2,7.1,center-3.6,center+3.6,19.8):
        f.block(portal,'Arena',x-.33,x+.33,.55,2.46,.045,3.62)
        f.block(portal,'Piedra',x-.36,x+.36,.50,2.48,.045,.36)
        for j in range(1,6):
            f.panel(lining,'Piedra',x-.33,x+.33,.538,j*.56,j*.56+.018)
    f.block(portal,'Bronce',center-4.24,center+4.24,.13,2.45,2.91,3.07)
    f.block(portal,'Marfil',center-4.38,center+4.38,.08,2.5,3.07,3.27)
    f.panel(portal,'Laguna',a,b,2.389,SILL,2.61)
    for x in (a-.12,b):
        f.block(portal,'Champan',x,x+.12,2.13,2.41,SILL,2.91)
    f.block(portal,'Champan',a,b,2.13,2.41,2.62,2.72)
    f.blade(glazing,'Aluminio',center-.026,center+.026,2.32,2.395,SILL,2.62)
    for x in (center-.14,center+.14):
        f.block(lining,'Champan',x-.018,x+.018,2.24,2.39,.83,1.51)
    for x in (center-2.92,center+2.92):
        f.block(glazing,'Bronce',x-.067,x+.067,.84,2.42,SILL,2.92)
        for i in range(6):
            d = 1+i*.23
            f.block(lining,'Champan',x-.087,x+.087,d,d+.046,.21,2.90)
    for j in range(24):
        x = center-4.05+j*.35
        f.block(lining,'Piedra',x,x+.075,.32,2.36,2.86,2.915)
    for i,(p,q) in edges(ground):
        g = Bay(p,q)
        m = max(2,round(g.length/1.4))
        for j in range(m):
            x,y = j*g.length/m,(j+1)*g.length/m
            if i==0 and (a-1 < x < b+1 or a-1 < y < b+1):
                continue
            if i in (1,5) and j%4==0:
                g.block(portal,'Piedra',x,x+.50,-.64,.02,.045,3.63)
            elif j:
                g.blade(glazing,'Bronce',x-.035,x+.035,-.10,.01,SILL,3.60)
                g.panel(lining,'Champan',x-.019,x+.019,-.11,SILL,3.59)
            if j%3==1:
                g.panel(glazing,'Estuario',x,y,-.016,.26,2.77)
        g.panel(glazing,'Champan',.01,g.length-.01,-.055,2.78,2.86)
    for part in (portal,glazing,lining):
        part.finish()


def screens(upper):
    piers = Part(3,'Machones y celosías de arenisca')
    bars = Part(3,'Mid Lamas intermedias y montantes')
    detail = Part(3,'Near Pliegues de aluminio marfil')
    for i,(p,q) in edges(upper):
        f = Bay(p,q)
        count = max(1,round(f.length/4.1))
        pitch = f.length/count
        for j in range(count):
            x = j*pitch+.22
            f.block(piers,'Arena',x-.16,x+.16,-.64,.02,LOBBY-.18,POD-.99)
            for k in (1,2):
                u = x+k*pitch/3
                f.blade(bars,'Bronce',u-.035,u+.035,-.21,.01,LOBBY,POD-1)
        for level in range(6):
            z = LOBBY+level*STEP
            h = 2.83 if level<5 else 2.05
            for j in range(5):
                v = z+.12+j*h/5
                color = 'Arena' if j==0 else 'Marfil'
                f.block(piers,color,.10,f.length-.10,-.46,-.26,v,v+.15,'Perla')
                f.panel(bars,'Piedra',.11,f.length-.11,-.36,v+.22,v+.305)
                for k in range(count):
                    x,y = k*pitch+.38,min((k+1)*pitch+.06,f.length-.10)
                    detail.face('Champan',(*f.p(x,-.50),v+.11),(*f.p(y,-.50),v+.11),
                                (*f.p(y,-.26),v+.21),(*f.p(x,-.26),v+.21))
    for part in (piers,bars,detail):
        part.finish()


DECK = inset(TOWER,[.32,.10,.10,.10,.10,.10,.10,.10,.10,.08])
CORE = inset(TOWER,[1.04,.48,.48,.48,.48,.48,.48,.48,.55,1.58])


def tower():
    slabs = Part(4,'Forjados de perla y voladizo oblicuo')
    slabs.prism('Intrados',inset(TOWER,.42),POD-.77,POD-.19)
    for j in range(N+1):
        z = POD+j*STEP
        slabs.prism('Perla',DECK,z-.22,z,'Azotea' if j==N else 'Niebla')
    slabs.finish()

    panes = Part(5,'Cristal turquesa en sombra')
    fins = Part(5,'Aletas del frente norte')
    mid = Part(5,'Mid Parteluces continuos y dinteles')
    fine = Part(5,'Near Tapetas y travesaños')
    shades = ('Laguna','Estuario','Laguna','Marea','Laguna','Estuario','Marea')
    for i,(a,b) in edges(CORE):
        f = Bay(a,b)
        # Paired curtain wall lights within each structural bay.
        bays = [6,2,1,6,1,1,1,2,1,8][i]
        pitch = f.length/bays
        for k in range(bays):
            x,y = k*pitch,(k+1)*pitch
            color = shades[(i+k)%len(shades)]
            if i in (2,4,6) or (i==5 and k==0):
                color = 'Niebla'
            f.panel(panes,color,x,y,0,POD-.01,ROOF-.20)
            if i in (2,4,6):
                continue
            if k:
                f.blade(panes,'Marfil',x-.083,x+.083,-.22,.02,POD,ROOF-.21)
            for fraction in (.25,.5,.75):
                u = x+fraction*pitch
                if fraction==.5:
                    f.blade(mid,'Pizarra',u-.041,u+.041,-.086,.01,POD,ROOF-.21)
                else:
                    f.blade(fine,'Aluminio',u-.024,u+.024,-.06,.01,POD,ROOF-.21)
            if i==0:
                # Alternating double blades, with the deeper one proud of the slab.
                for dx,width,depth in ((.16,.22,.96),(.59,.11,.83)):
                    f.block(fins,'Cal',x+dx,x+dx+width,-depth,.035,POD-.20,ROOF+.58)
                    f.panel(mid,'Niebla',x+dx+.035,x+dx+width-.035,-depth-.012,POD,ROOF+.53)
        if i==0:
            f.block(fins,'Cal',f.length-.32,f.length-.06,-.96,.02,POD-.2,ROOF+.58)
        if i in (0,1,3,5,7,8,9):
            for j in range(N):
                z = POD+j*STEP
                f.panel(mid,'Pizarra',0,f.length,-.02,z+2.56,z+2.89)
                if i in (1,3,7,8):
                    f.block(mid,'Niebla',.12,f.length-.12,-.34,.01,z+2.47,z+2.55)
                    for k in range(bays):
                        x = k*pitch+.18
                        f.block(fine,'Pizarra',x,x+.055,-.31,.02,z+2.35,z+2.48)
                f.panel(fine,'Aluminio',0,f.length,-.039,z+2.50,z+2.56)
                f.panel(fine,'Estuario',0,f.length,-.014,z,z+.29)
                if i==5:
                    f.panel(panes,'Grafito',.26,f.length-.26,-.03,z+.58,z+2.28)
                    for k in range(7):
                        v = z+.66+k*.22
                        f.panel(fine,'Aluminio',.26,f.length-.26,-.095,v,v+.055)
    for part in (panes,fins,mid,fine):
        part.finish()


def galleries():
    rails = Part(6,'Labios y pasamanos de la diagonal')
    screens = Part(6,'Mid Divisiones y paños de baranda')
    joints = Part(6,'Near Herrajes y cortasoles')
    f = Bay(DECK[-1],DECK[0])
    width = (f.length-1.52)/8
    for j in range(N):
        z = POD+j*STEP
        x,y = .49,f.length-1.03
        f.block(rails,'Perla',x,y,.025,.17,z-.016,z+.32)
        f.block(rails,'Aluminio',x,y,.054,.13,z+1.025,z+1.095)
        # A continuous tinted guard is interrupted at the deeper party screens.
        f.panel(rails,'Bruma',x,y,.105,z+.32,z+1.03)
        for k in range(9):
            a = x+k*width
            # Close the gallery at both ends. Anchor the top rail to each bay.
            f.panel(screens,'Aluminio',a-.026,a+.026,.023,z+.30,z+1.05)
            if k in (0,8):
                f.block(screens,'Bruma',a-.04,a+.04,.105,1.51,z,z+.94)
                f.block(screens,'Aluminio',a-.05,a+.05,.086,1.51,z+1.025,z+1.095)
            if k in (2,4,6):
                f.block(screens,'Marfil',a-.064,a+.064,.17,1.52,z,z+2.88)
                f.panel(joints,'Champan',a-.034,a+.034,.15,z+.03,z+2.85)
            if k==8:
                break
            if (k+j//4)%4==1:
                f.panel(screens,'Marea',a+.05,a+width-.05,.09,z+.34,z+.93)
            for t in (.333,.667):
                u = a+t*width
                f.blade(joints,'Aluminio',u,u+.04,.038,.14,z+.31,z+1.04)
            f.panel(screens,'Pizarra',a+.02,a+width-.02,.10,z+.95,z+.99)
            f.block(joints,'Niebla',a+.11,a+width-.11,.66,1.53,z+2.57,z+2.65)
    for part in (rails,screens,joints):
        part.finish()


def roof():
    crown = Part(7,'Pretil y núcleo técnico')
    trim = Part(7,'Mid Coronación y equipos')
    grilles = Part(7,'Near Rejillas y condensadores')
    rim(crown,inset(TOWER,.38),inset(TOWER,.58),ROOF,ROOF+.82,'Marfil','Cal')
    rim(trim,inset(TOWER,.35),inset(TOWER,.61),ROOF+.82,ROOF+.90,'Perla','Cal')
    f = Bay(*TOWER[:2])
    f.block(crown,'Niebla',9.6,16.8,4.3,9.6,ROOF,95.76)
    f.block(crown,'Perla',9.37,17.03,4.07,9.83,95.76,D['heightM'],'Marfil')
    for k in range(3):
        x = 10.1+k*2.17
        f.block(trim,'Pizarra',x,x+1.73,4.23,4.36,94.1,95.54)
        for j in range(9):
            z = 94.18+.15*j
            f.block(grilles,'Aluminio',x,x+1.73,4.14,4.25,z,z+.045)
        x = 13.1+k*1.53
        f.block(crown,'Intrados',x,x+1.32,11,13.22,ROOF,94.72,'Grafito')
        f.block(trim,'Aluminio',x-.05,x+1.37,10.95,13.27,94.72,94.83,'Pizarra')
        for j in range(12):
            v = 11.07+j*.18
            f.block(grilles,'Niebla',x+.06,x+1.26,v,v+.064,94.83,94.89)
    for part in (crown,trim,grilles):
        part.finish()


def audit(tris):
    counts,boxes = [],[]
    for tier in range(3):
        rows = [row for row in tris if row[3]<=tier]
        pts = {p for tri,*_ in rows for p in tri}
        counts.append(len(rows))
        boxes.append([(min(axis),max(axis)) for axis in zip(*pts)])
        assert {row[1] for row in rows} == set(kit.GROUPS)
    print('Triangles',counts)
    assert boxes[0]==boxes[1]==boxes[2] and boxes[0][2][0]==0
    assert abs(boxes[0][2][1]-D['heightM'])<1e-5
    for ring,low in ((LOT,-1),(TOWER,POD)):
        poly = Polygon(ring)
        points = MultiPoint({p[:2] for p in pts if p[2]>low+.001})
        assert poly.contains_properly(points),points.difference(poly).bounds
    assert counts[0]<counts[1]<counts[2] and all(n<=m for n,m in zip(counts,(5500,11000,23000)))
    return counts


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/'marina.blend',ROOT/'marina.glb'
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See marina.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w146645041 v3, w1568657979 v1, w1568657980 v1 | 30 incl. 7 | height, entrance and façade estimated'
    scene['Origin'] = f"{X}, {Z} | {D['groundM']} m EGM2008 | X east, Y north, Z up"
    scene['BaseMetres'] = D['groundM']
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {name}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,46),144
    podium()
    tower()
    galleries()
    roof()
    assert all(c.objects for c in kit.COLS.values())
    kit.save_reopen()
    tris = list(kit.geometry())
    counts = audit(tris)
    kit.export(tris)
    p = PLAN['features'][PLAN['baseFeature']]['p']
    print('PLACEMENT',json.dumps(dict(id=PLAN['id'],x=X,z=Z,groundM=D['groundM'],heightM=D['heightM'],
          foundationDepthM=SILL,bounds=[min(x for x,z in p),min(z for x,z in p),
          max(x for x,z in p),max(z for x,z in p)],triangles=counts)))


if __name__ == '__main__':
    build()
