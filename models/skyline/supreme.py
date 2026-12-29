"""Supreme Storage · C1 · Avenida 5a Sur. Run with .venv-blender/bin/python -B.
Plan © OpenStreetMap contributors ODbL-1.0. Original estimated details only
CC0 1.0. See supreme.plan.json for revisions and terrain notices.
"""
import json
from math import dist
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def active():
    local = ROOT.parents[1]/'.cache/PAUSE'
    for marker in (local, Path(getenv('OPEN_PTY_PAUSE', local))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit('Paused')


active()
import shapely as sh
import point as kit
from point import Part, edges, wall

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
X, Z = PLAN['base']
D = PLAN['design']
GROUND, SILL = D['groundM'], D['foundationDepthM']
FIRST, PITCH = D['firstSlabM'], D['pitchM']
DECK, TOP = D['podiumHeightM'], D['heightM']
ROOF = TOP-D['roofScreenM']
ENTRY = D['entrance']
assert abs(FIRST+(D['podiumLevels']-1)*PITCH-DECK) < 1e-6
assert abs(DECK+(D['levels']-D['podiumLevels'])*PITCH-ROOF) < 1e-6

LAYERS = ('Cimiento y pendientes', 'Accesos de Avenida 5a Sur', 'Zócalo ventilado',
          'Losas y cerramientos', 'Aletas de arcilla', 'Rejillas de torre', 'Azotea técnica')
PALETTE = {
    'Lava': ('Concrete','524d49'), 'Grano': ('Concrete','a89c89'),
    'Duna': ('Concrete','c9bba3'), 'Marfil': ('Concrete','e2d8c4'),
    'Cal': ('Paint','f4ead8'), 'Cacao': ('Paint','62342b'),
    'Barro': ('Paint','a44e36'), 'Teja': ('Paint','ba6245'),
    'Siena': ('Paint','8b402f'), 'Junta': ('Paint','8e7e6b'),
    'Bronce': ('Metal','bd8260'), 'Grafito': ('Metal','252d30'),
    'Pizarra': ('Metal','435054'), 'Zinc': ('Metal','818988'),
    'Aluminio': ('Metal','c8c7bc'), 'Umbral': ('Glass','25404a'),
    'Luz': ('Glass','54737a')
}


def outline(key):
    f = PLAN['features'][PLAN[key]]
    assert f['p'][0] == f['p'][-1]
    return [(round(x-X,4),round(Z-z,4)) for x,z in f['p'][:-1]]


# CCW in Blender. Start on the south end of the long street edge.
raw = outline('baseFeature')
LOT = [raw[i] for i in (3,2,1,0,7,6,5,4)]
shaft = outline('towerFeature')
SHAFT = shaft[1:]+shaft[:1]
assert SHAFT[:2] == LOT[:2]
parts = [sh.Polygon(outline(k)) for k in ('towerFeature','podiumFeature','additionalPodiumFeature')]
assert sh.union_all(parts).equals(sh.Polygon(LOT))


class Edge:
    def __init__(self,a,b):
        self.a = a
        self.length = dist(a,b)
        self.u,self.v = ((t-s)/self.length for s,t in zip(a,b))

    def xy(self,s,d):
        x,y = self.a
        return x+s*self.u-d*self.v, y+s*self.v+d*self.u

    def panel(self,p,color,l,r,d,lo,hi):
        wall(p,color,self.xy(l,d),self.xy(r,d),lo,hi)

    def rib(self,p,color,l,r,d,b,lo,hi,side=None,solid=False):
        assert l < r and d < b and lo < hi
        path = [self.xy(x,y) for x,y in ((l,d),(r,d),(r,b),(l,b))]
        if solid:
            p.prism(color,path,lo,hi,side)
        else:
            for j in (-1,0,1):
                wall(p,side if side and j else color,path[j],path[j+1],lo,hi)


def inset(loop,d):
    # Bisectors preserve the slight turns at all four strip junctions.
    sides = [Edge(a,b) for _,(a,b) in edges(loop)]
    result = []
    for i,f in enumerate(sides):
        e = sides[i-1]
        result.append(f.xy(d*(e.u*f.v-e.v*f.u)/(1+e.u*f.u+e.v*f.v),d))
    assert sh.Polygon(loop).contains(sh.Polygon(result))
    return result


def band(p,color,loop,lo,hi):
    for _,(a,b) in edges(loop):
        wall(p,color,a,b,lo,hi)


def flange(p,color,outer,inner,z,down=False):
    for i in range(len(outer)):
        q = [outer[i-1],outer[i],inner[i],inner[i-1]]
        p.face(color,*[(*a,z) for a in (q[::-1] if down else q)])


def lid(p,color,loop,z,down=False):
    for t in sh.constrained_delaunay_triangles(sh.Polygon(loop)).geoms:
        tri = list(t.exterior.coords)[:3]
        if t.exterior.is_ccw == down:
            tri.reverse()
        p.face(color,*[(*a,z) for a in tri])


FRONT = Edge(*LOT[:2])
sx,sz = ENTRY['xz']
centre = (sx-X-LOT[0][0])*FRONT.u + (Z-sz-LOT[0][1])*FRONT.v
assert dist(FRONT.xy(centre,0),(sx-X,Z-sz)) < 1e-7
assert dist(ENTRY['inwardXZ'],(-FRONT.v,-FRONT.u)) < 1e-8
assert abs(GROUND+SILL-ENTRY['landingM']) < 1e-7
half = ENTRY['widthM']/2
# Each ramp ends before its recessed door. The continuous slab extends
# from that break to the back of the building, including under both doors.
BAYS = [(5,11,3.85,4.3,'serviceXZHeightM'),
        (centre-half,centre+half,ENTRY['rampLengthM'],ENTRY['doorDepthM'],'apronXZHeightM')]


def foundation():
    p = Part(1,'Plinto completo y dos rampas interiores')
    f = FRONT
    lid(p,'Lava',LOT,0,True)
    for i,(a,b) in edges(LOT):
        if i:
            wall(p,'Lava',a,b,0,SILL)
    path = [LOT[0]]
    for l,r,run,depth,key in BAYS:
        a,b,c,d = [f.xy(s,t) for s,t in ((l,0),(r,0),(r,run),(l,run))]
        wall(p,'Lava',path[-1],a,0,SILL)
        path.extend([a,d,c,b])
        samples = PLAN['terrain'][key]
        h,k = [round(samples[i][2]+.017-GROUND,6) for i in (0,2)]
        assert min(h,k)>0 and max(h,k)<SILL and depth>run+.06
        p.face('Lava',(*a,0),(*b,0),(*b,k),(*a,h))
        p.face('Duna',(*a,h),(*b,k),(*c,SILL))
        p.face('Duna',(*a,h),(*c,SILL),(*d,SILL))
        p.face('Lava',(*a,h),(*d,SILL),(*a,SILL))
        p.face('Lava',(*b,k),(*b,SILL),(*c,SILL))
    wall(p,'Lava',path[-1],LOT[1],0,SILL)
    lid(p,'Grano',path+LOT[1:],SILL)
    p.finish()


def arrivals():
    p = Part(2,'Pórticos profundos y cortina de carga')
    m = Part(2,'Mid Marcos, dinteles y guías')
    n = Part(2,'Near Lamas, juntas y tiradores')
    f = FRONT
    ceiling = FIRST-.38
    core = inset(LOT,.64)
    for i,(a,b) in edges(core):
        if i:
            wall(p,'Grano',a,b,SILL,ceiling)
    start = core[0]
    for i,(l,r,run,depth,key) in enumerate(BAYS):
        wall(p,'Duna',start,f.xy(l,.64),SILL,ceiling)
        start = f.xy(r,.64)
        wall(p,'Cacao',f.xy(l,.64),f.xy(l,depth),SILL,ceiling)
        wall(p,'Siena',f.xy(r,depth),start,SILL,ceiling)
        f.panel(p,'Umbral' if i else 'Pizarra',l,r,depth,SILL,ceiling)
        for x in (l-.24,r+.24):
            f.rib(p,'Teja',x-.24,x+.24,.07,.64,SILL,ceiling,'Siena')
            f.rib(m,'Bronce',x-.075,x+.075,.035,.07,SILL,ceiling)
        f.rib(p,'Barro',l,r,.07,depth,ceiling-.42,ceiling,'Cacao',True)
        f.rib(m,'Grafito',l,r,.04,.15,ceiling-.48,ceiling-.42,solid=True)
        for x in (l+.07,r-.07):
            f.rib(p,'Grafito',x-.07,x+.07,depth-.16,depth,SILL,ceiling-.42)
        for j in range(1,5):
            y = .65+(depth-.7)*j/5
            for x,dx in ((l,.065),(r,-.065)):
                f.rib(m,'Bronce',min(x,x+dx),max(x,x+dx),y,y+.07,SILL,ceiling-.42)
        if i:
            for x in (-1.04,1.04):
                f.rib(p,'Aluminio',centre+x-.045,centre+x+.045,depth-.1,depth,SILL,3.15)
            f.panel(p,'Luz',l+.14,r-.14,depth-.03,3.15,ceiling-.42)
            f.rib(p,'Zinc',l+.14,r-.14,depth-.11,depth,3.05,3.15,solid=True)
            joint = centre+.27
            f.rib(m,'Zinc',joint-.028,joint+.028,depth-.06,depth,SILL,3.05)
            for x in (joint-.16,joint+.16):
                f.rib(n,'Aluminio',x-.022,x+.022,depth-.19,depth-.12,1.27,1.98,solid=True)
                for z in (1.31,1.89):
                    f.rib(n,'Zinc',x-.02,x+.02,depth-.12,depth,z,z+.045,solid=True)
        else:
            f.rib(p,'Grafito',l+.14,r-.14,depth-.085,depth,SILL,SILL+.18,solid=True)
            for j in range(23):
                z = .72+.13*j
                f.panel(n,'Zinc',l+.14,r-.14,depth-.03,z,z+.035)
    wall(p,'Duna',start,core[1],SILL,ceiling)
    for l,r in ((.3,3.95),(12.1,17.9),(23.65,25.18)):
        f.rib(p,'Lava',l,r,.42,.64,SILL,.83,solid=True)
        f.panel(p,'Grafito',l,r,.60,2.65,3.67)
        for j in range(7):
            z = 2.69+j*.135
            f.rib(m,'Pizarra',l,r,.48,.61,z,z+.054,solid=True)
        for j in range(1,round((r-l)/.7)):
            x = l+j*.7
            f.rib(n,'Junta',x-.018,x+.018,.61,.64,.84,2.63)
    for idx in (2,4,6):
        e = Edge(LOT[idx],LOT[idx+1])
        for j in range(1,round(e.length/3)):
            x = e.length*j/round(e.length/3)
            e.rib(p,'Duna',x-.2,x+.2,.16,.65,SILL,ceiling,'Junta')
            e.rib(m,'Lava',x-.21,x+.21,.13,.16,SILL,.91,solid=True)
    for obj in (p,m,n):
        obj.finish()


def floors():
    for upper,loop,count,first,layer in (
        (False,LOT,D['podiumLevels'],FIRST,3),
        (True,SHAFT,D['levels']-D['podiumLevels'],DECK+PITCH,4)
    ):
        core = inset(loop,.58)
        lip = inset(loop,.245)
        for j in range(count):
            level = j+1+(D['podiumLevels'] if upper else 0)
            p = Part(layer,f'Nivel {level:02} · losa y ranura de sombra')
            m = Part(layer,f'Mid Goterón {level:02}')
            z = round(first+j*PITCH,3)
            # Full coverage at both steps. Intermediate ledges recede
            # behind the vertical blades, leaving each floor edge legible.
            last = j==count-1
            lobby = level==1
            edge = (inset(loop,.02) if upper else loop) if last or lobby else lip
            h = z-(.38 if lobby else .32 if last else .235)
            if not lobby:
                bottom = round(z-PITCH,3)
                split = h-(.54 if upper else 1.95)
                band(p,'Marfil' if upper else 'Duna',core,bottom,split)
                band(p,'Grafito',core,split,h)
            if lobby:
                lid(p,'Lava',edge,h,True)
            else:
                flange(p,'Junta',edge,core,h,True)
            band(p,'Cal' if upper else 'Marfil',edge,h,z)
            if last:
                lid(p,'Grano' if upper else 'Duna',edge,z)
            else:
                flange(p,'Duna',edge,core,z)
            track = inset(loop,.275 if not last and not lobby else .065)
            band(m,'Junta',track,h-.055,h)
            flange(m,'Lava',track,core,h-.055,True)
            p.finish()
            m.finish()


def screens(upper):
    loop = SHAFT if upper else LOT
    layer = 6 if upper else 3
    start = DECK if upper else FIRST
    stop = (ROOF if upper else DECK)-.32
    count = D['levels']-D['podiumLevels'] if upper else D['podiumLevels']-1
    for i in range(4):
        # Continue podium screens over the narrow strips at both ends.
        idx = i if upper else 2*i
        e = Edge(loop[idx],loop[(idx+1)%len(loop)])
        a,b = (.82,e.length-.82)
        if not upper and i%2==0:
            a,b = (-.98,e.length+.04) if i==0 else (-.04,e.length+.98)
        bays = (10 if upper else 9) if i%2==0 else (7 if upper else 6)
        pitch = (b-a)/bays
        name = ('torre ' if upper else 'basamento ')+str(i+1)
        p = Part(5,'Pliegues de barro · '+name)
        gr = Part(layer,'Filtros verticales · '+name)
        m = Part(layer,'Mid Visores y parteluces · '+name)
        n = Part(layer,'Near Rejillas y anclajes · '+name)
        # Group the vents asymmetrically. Narrow folded blades have a
        # brighter leading arris and a deep, darker return toward the slot.
        vents = (1,2,7) if bays==10 else (4,5)
        if i>=2:
            vents = tuple(bays-1-j for j in vents)
        for j in range(bays+1):
            x = a+j*pitch
            broad = j in (0,bays) or j in vents or j-1 in vents
            w = (.34 if broad else .145) if upper else .36
            l,r = x-w/2,x+w/2
            d = .048 if broad else .115
            path = [e.xy(l,.59),e.xy(l,d+.055),e.xy(l+w*.28,d),
                    e.xy(r,d),e.xy(r,.59)]
            for k,color in enumerate(('Siena','Teja','Barro' if broad else 'Teja','Cacao')):
                wall(p,color,path[k],path[k+1],start,stop)
            if broad and j<bays:
                e.rib(m,'Teja',r+.115,r+.192,.106,.58,start,stop,'Cacao')
            e.panel(n,'Bronce',r-.038,r-.012,d-.016,start,stop)
        for k in range(count):
            z = round(start+k*PITCH,3)
            h = round(z+PITCH-(.32 if k==count-1 else .235),3)
            sill = h-(.54 if upper else 1.95)
            # Continuous pitched louvre blades behind the fins.
            for t in range(2 if upper else 6):
                y = sill+.08+t*(.24 if upper else .31)
                e.rib(gr,'Pizarra' if t%2==0 else 'Zinc',a,b,.415,.585,y,y+.086,solid=True)
            for j in range(bays):
                l,r = a+pitch*j+.065,a+pitch*(j+1)-.065
                x = (l+r)/2
                if upper and j in vents:
                    e.panel(gr,'Siena',l,r,.55,z,sill)
                    e.panel(gr,'Grafito',l+.28,r-.28,.53,z+.21,sill)
                    for t in range(3):
                        s = x+(t-1)*.36
                        e.rib(m,'Barro',s-.042,s+.042,.295,.54,z+.21,sill,'Cacao')
                    for t in range(10):
                        y = z+.31+t*.195
                        e.panel(n,'Pizarra',l+.28,r-.28,.496,y,y+.057)
                elif upper:
                    e.panel(m,'Duna',l,r,.555,z+.12,z+.28)
                    e.rib(m,'Junta',x-.018,x+.018,.524,.58,z,sill)
                    for side in (-1,1):
                        s = x+side*.49
                        e.panel(n,'Duna',s-.023,s+.023,.54,z+.3,sill)
                    e.panel(n,'Grano',l,r,.54,sill-.085,sill-.035)
                else:
                    e.rib(m,'Zinc',x-.042,x+.042,.323,.58,sill,h,'Grafito')
                    e.panel(m,'Barro',l,r,.55,z+.19,sill-.15)
                # Fine inclined blades between the coarse ventilation rails.
                for t in range(3 if upper else 6):
                    y = sill+(.04+.19*t if upper else .247+.31*t)
                    n.face('Zinc',(*e.xy(l,.46),y),(*e.xy(r,.46),y),
                           (*e.xy(r,.566),y+.063),(*e.xy(l,.566),y+.063))
                if upper:
                    e.rib(n,'Pizarra',x-.03,x+.03,.37,.58,sill,h,'Grafito')
                else:
                    for s in (x-.69,x+.69):
                        e.rib(n,'Pizarra',s-.03,s+.03,.38,.58,sill,h,'Grafito')
        for obj in (p,gr,m,n):
            obj.finish()


def roof():
    p = Part(7,'Pretil y volúmenes de servicio')
    m = Part(7,'Mid Coronas de ventilación y conductos')
    n = Part(7,'Near Lamas de extracción en cubierta')
    rim,inner = inset(SHAFT,.02),inset(SHAFT,.29)
    band(p,'Marfil',rim,ROOF,ROOF+.83)
    flange(p,'Cal',rim,inner,ROOF+.83)
    band(p,'Junta',inner[::-1],ROOF,ROOF+.83)
    f = FRONT
    for l,r,d,b,h in ((8.1,16.5,7,12.6,TOP),(17.5,20.7,7,10.2,ROOF+1.62),
                      (4.1,7.1,7,10.2,ROOF+1.62),(9,13.5,4.3,6.1,ROOF+1.14)):
        f.rib(p,'Zinc',l,r,d,b,ROOF,h-.15,solid=True)
        f.rib(p,'Aluminio',l-.1,r+.1,d-.1,b+.1,h-.15,h,'Marfil',True)
        f.panel(p,'Grafito',l+.19,r-.19,d-.02,ROOF+.2,h-.28)
        f.panel(m,'Grafito',r-.19,l+.19,b+.02,ROOF+.2,h-.28)
        for j in range(int((h-ROOF-.5)/.14)):
            y = ROOF+.25+.14*j
            f.panel(n,'Pizarra',l+.2,r-.2,d-.07,y,y+.065)
            f.panel(n,'Pizarra',r-.2,l+.2,b+.07,y,y+.065)
        for j in range(1,int(r-l)):
            f.rib(m,'Aluminio',l+j-.04,l+j+.04,d-.085,d,ROOF+.2,h-.28)
    for x,d in ((5.98,10.9),(5.15,11.6)):
        duct = [(x,10.2),(x+.43,10.2),(x+.43,d),(8.1,d),(8.1,d+.43),(x,d+.43)]
        m.prism('Pizarra',[f.xy(s,t) for s,t in duct],ROOF+.15,ROOF+.57,'Zinc')
    for obj in (p,m,n):
        obj.finish()


def audit(tris):
    counts,bounds = [],[]
    for tier in range(3):
        rows = [row for row in tris if row[3]<=tier]
        counts.append(len(rows))
        assert {row[1] for row in rows} == set(kit.GROUPS)
        vertices = {v for pts,*_ in rows for v in pts}
        bounds.append([(min(axis),max(axis)) for axis in zip(*vertices)])
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and bounds[0]==bounds[1]==bounds[2]
    assert all(n<=limit for n,limit in zip(counts,(5500,11000,23000)))
    assert abs(bounds[0][2][1]-TOP)<.00001 and bounds[0][2][0]==0
    for loop,z,margin in ((LOT,-1,.000004),(SHAFT,DECK+.001,-.008)):
        region = sh.Polygon(loop).buffer(margin)
        sh.prepare(region)
        xy = [[v[:2] for v in pts] for pts,*_ in tris if max(v[2] for v in pts)>z]
        hulls = sh.convex_hull(sh.multipoints(xy))
        bad = hulls[~sh.covers(region,hulls)]
        assert not len(bad),(len(bad),bad[0])
    assert all(len({tuple(round(c*100) for c in v) for v in pts})==3 for pts,*_ in tris)
    a,b,c,d = sh.Polygon(LOT).bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,
                foundationDepthM=SILL,bounds=[round(q,4) for q in (X+a,Z-d,X+c,Z-b)],
                triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND = ROOT/'supreme.blend'
    kit.GLB = kit.BLEND.with_suffix('.glb')
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    kit.LAT,kit.LON = 8.97-Z/110601,-79.52+X/109967
    kit.CREDIT = ' '.join((PLAN['credit'],PLAN['terrain']['credit'],PLAN['terrain']['disclaimer'],
                           PLAN['originalDetails'],'See supreme.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    del scene['Survey']
    scene['Geometry'] = ' '.join(k+' v'+str(v['v']) for k,v in PLAN['features'].items())
    scene['Estimates'] = D['estimates']
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['BaseMetres'] = GROUND
    scene['Entrance'] = 'Estimated Avenida 5a Sur threshold XZ '+str(ENTRY['xz'])
    for i,label in enumerate(LAYERS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    from mathutils import Vector
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),85
                view.view_rotation = Vector((-.65,.76,-.13)).to_track_quat('-Z','Y')
    for step in (foundation,arrivals,floors,lambda: screens(False),lambda: screens(True),roof):
        active()
        step()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    tris = list(kit.geometry())
    assert audit(tris)==placement
    kit.export(tris)
    print('PLACEMENT',json.dumps(placement))


if __name__ == '__main__':
    build()
