"""Edificio Tarraco · C1. Estimated architecture on the single mapped ring."""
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
from shapely import Polygon, MultiPoint

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
D, T = PLAN['design'], PLAN['terrain']
X, Z = PLAN['base']
E = D['entrance']
GROUND, DEPTH = D['groundM'], D['foundationDepthM']
POD, PITCH, ROOF, TOP = (D[k] for k in ('podiumHeightM','pitchM','roofM','heightM'))
WAY = PLAN['features'][PLAN['baseFeature']]
RING = [(x-X,Z-z) for x,z in WAY['p'][:-1]]
LOT = Polygon(RING)
assert LOT.is_valid and not LOT.exterior.is_ccw
assert D['levels'] == int(WAY['t']['building:levels']) == 12
assert abs(POD+11*PITCH-ROOF) < 1e-6 and abs(TOP-ROOF-D['serviceHeightM']) < 1e-6
assert abs(T['rangeM'][0]-GROUND-D['baseBelowMinimumM']) < 1e-6
assert T['rangeM'][1] < GROUND+DEPTH

COLLECTIONS = ('Zócalo escalonado y rampa', 'Portal y carpintería', 'Galería y celosías',
               'Forjados de marfil', 'Paños de olivo', 'Escalera de arcilla', 'Cubierta técnica')
PALETTE = {
    'Marfil': ('Paint','F4E9D2'), 'Arena': ('Paint','DBCCB5'),
    'Arcilla': ('Paint','C56846'), 'Teja': ('Paint','954432'),
    'Sol': ('Paint','E89365'), 'Caliza': ('Concrete','D1BDA5'),
    'Piedra': ('Concrete','A58C77'), 'Basalto': ('Concrete','685E55'),
    'Alero': ('Concrete','EFE1C9'), 'Intrados': ('Concrete','B7A48C'),
    'Grava': ('Concrete','ABA79B'), 'Olivo': ('Metal','706F48'),
    'Salvia': ('Metal','A6A47C'), 'Bronce': ('Metal','524E38'),
    'Grafito': ('Metal','353834'), 'Aluminio': ('Metal','C3C3AF'),
    'Humo': ('Glass','405555'), 'Agua': ('Glass','526D70'),
    'Nube': ('Glass','678385'), 'Umbría': ('Glass','263D40')
}


def lid(part, mat, path, h, down=False):
    part.face(mat,*[(*p,h) for p in (reversed(path) if down else path)])


class Edge:
    """Stations increase in way order. Positive depth is to the right in Blender."""
    def __init__(self, a, b):
        self.a, self.w = a, dist(a,b)
        self.u, self.v = [(j-i)/self.w for i,j in zip(a,b)]

    def xy(self, s, d):
        return self.a[0]+s*self.u+d*self.v, self.a[1]+s*self.v-d*self.u

    def pane(self, part, mat, a,b,d,lo,hi):
        assert a < b and lo < hi
        kit.wall(part,mat,self.xy(b,d),self.xy(a,d),lo,hi)

    def side(self, part, mat, s,d,e,lo,hi):
        kit.wall(part,mat,self.xy(s,d),self.xy(s,e),lo,hi)

    def fin(self, part, mat, a,b,d,e,lo,hi):
        self.pane(part,mat,a,b,d,lo,hi)
        self.side(part,mat,a,d,e,lo,hi)
        self.side(part,mat,b,e,d,lo,hi)

    def path(self, a,b,d,e):
        return [self.xy(a,d),self.xy(a,e),self.xy(b,e),self.xy(b,d)]

    def block(self, part, mat, a,b,d,e,lo,hi,cap=None):
        part.prism(mat,self.path(a,b,d,e),lo,hi,cap)


EDGES = [Edge(a,b) for _,(a,b) in kit.edges(RING)]
F = EDGES[11]
C, DOOR = E['stationM'], E['doorDepthM']
L, R = C-E['widthM']/2, C+E['widthM']/2
LAND = round(E['landingM']-GROUND,6)
assert dist(F.xy(C,0),(E['xz'][0]-X,Z-E['xz'][1])) < 1e-7
assert dist((F.v,F.u),E['inwardXZ']) < 1e-10


def inset(d):
    path = []
    for i,f in enumerate(EDGES):
        g = EDGES[i-1]
        k = d/(1+f.u*g.u+f.v*g.v)
        path.append((f.a[0]+k*(f.v+g.v),f.a[1]-k*(f.u+g.u)))
    return path


def belt(part,mat,path,lo,hi):
    for _,(a,b) in kit.edges(path):
        kit.wall(part,mat,b,a,lo,hi)


def ledge(part,mat,outer,inner,h,down=False):
    for i,(a,b) in kit.edges(outer):
        lid(part,mat,[a,inner[i],inner[(i+1)%len(inner)],b],h,down)


def foundation():
    base = kit.Part(1,'Basamento adaptado a la pendiente')
    ramp = kit.Part(1,'Rampa compensada y meseta interior')
    lid(base,'Basalto',RING,0)
    # The variable stone cap follows the adjusted surface at the corners.
    heights = [round(h-GROUND+.41,5) for x,z,h in T['samplesXZHeightM']]
    for i,(a,b) in kit.edges(RING):
        if i == 11:
            continue
        h,k = heights[i:i+2]
        base.face('Piedra',(*b,0),(*a,0),(*a,h),(*b,k))
        base.face('Caliza',(*b,k),(*a,h),(*a,3.02),(*b,3.02))
    for a,b,h,k in [(0,L,heights[-1],1.04),(R,F.w,1.14,heights[0])]:
        p,q = F.xy(a,0),F.xy(b,0)
        base.face('Piedra',(*q,0),(*p,0),(*p,h),(*q,k))
        base.face('Caliza',(*q,k),(*p,h),(*p,1.42),(*q,1.42))
    # Two triangulated halves tied to the centreline. Fade out crossfall at the landing.
    run = E['rampRunM']
    lip = round(E['lipM']-GROUND,5)
    for a,b,h,k in [(L,C,lip-.04,lip),(C,R,lip,lip+.04)]:
        p,q,r,s = F.path(a,b,0,run)
        ramp.face('Piedra',(*s,0),(*p,0),(*p,h),(*s,k))
        # Keep the lip and the flat landing on distinct grades.
        ramp.face('Caliza',(*p,h),(*q,LAND),(*r,LAND))
        ramp.face('Caliza',(*p,h),(*r,LAND),(*s,k))
    # Carry the landing under the door frame, including centimetre rounding.
    lid(ramp,'Caliza',F.path(L,R,run,DOOR+.12),LAND)
    for s,h,sign in ((L,lip-.04,1),(R,lip+.04,-1)):
        points = [(*F.xy(s,0),h),(*F.xy(s,0),LAND),(*F.xy(s,run),LAND)]
        ramp.face('Basalto',*points[::sign])
    base.finish()
    ramp.finish()


def portal():
    hall = kit.Part(2,'Embocadura de arcilla y hojas retranqueadas')
    frame = kit.Part(2,'Mid Dintel y bastidores del portal')
    trim = kit.Part(2,'Near Juntas, tiradores y listones del cielo')
    head = 4.54
    for a,b in ((0,.32),(4.24,L),(R,R+.29),(F.w-.48,F.w)):
        F.pane(hall,'Arcilla' if a==4.24 else 'Marfil',a,b,0,1.42,POD-.30)
    for a,b in ((.32,4.24),(R+.29,F.w-.48)):
        h = POD-.30
        F.pane(hall,'Umbría',a,b,.48,1.42,h)
        F.side(hall,'Teja',a,.48,0,1.42,h)
        F.side(hall,'Teja',b,0,.48,1.42,h)
        lid(hall,'Caliza',F.path(a,b,0,.48),1.42)
        lid(hall,'Intrados',F.path(a,b,0,.48),h,True)
        n = 4 if a<L else 6
        for j in range(1,n):
            t = a+(b-a)*j/n
            F.fin(hall,'Olivo',t-.05,t+.05,.18,.48,1.42,h)
        F.pane(hall,'Salvia',a,b,.15,4.47,4.59)
        for j in range(7):
            y = 4.68+.19*j
            F.pane(hall,'Olivo',a,b,.075,y,y+.08)
            lid(frame,'Salvia',F.path(a,b,.075,.38),y,True)
        for j in range(1,2*n,2):
            t = a+(b-a)*j/(2*n)
            F.pane(trim,'Salvia',t-.02,t+.02,.44,1.42,4.47)
        if a<L:
            for j in range(15):
                t = a+.13+.26*j
                F.fin(frame,'Arcilla',t-.045,t+.045,.015,.17,1.42,4.47)
    F.pane(hall,'Arcilla',L,R,0,head,POD-.3)
    lid(hall,'Teja',F.path(L,R,0,DOOR),head,True)
    for s,sign in [(L,1),(R,-1)]:
        start,end = (DOOR,0) if sign==1 else (0,DOOR)
        F.side(hall,'Caliza',s,start,end,LAND,head)
        for k in range(1,6):
            h = LAND+.59*k
            F.side(trim,'Piedra',s+sign*.018,start,end,h,h+.022)
        for k in range(5):
            d = .24+k*.176
            a,b = sorted((s,s+sign*.085))
            F.block(frame,'Olivo',a,b,d,d+.067,LAND,head)
    F.pane(hall,'Umbría',L,R,DOOR,LAND,head)
    for s in (L+.055,C-1,C,C+1,R-.055):
        F.fin(hall,'Salvia',s-.04,s+.04,DOOR-.09,DOOR,LAND,head)
    F.pane(hall,'Bronce',L,R,DOOR-.105,LAND+2.56,LAND+2.68)
    F.pane(frame,'Olivo',L,R,DOOR-.11,LAND+.015,LAND+.13)
    for s in (C-.155,C+.155):
        F.block(trim,'Aluminio',s-.022,s+.022,DOOR-.19,DOOR-.15,LAND+.78,LAND+1.52)
        for h in (LAND+.83,LAND+1.43):
            F.block(trim,'Bronce',s-.018,s+.018,DOOR-.15,DOOR,h,h+.04)
    for k in range(17):
        a = L+.065+k*.196
        F.block(trim,'Arcilla',a,a+.082,.08,DOOR-.12,head-.07,head)
    for part in hall,frame,trim:
        part.finish()


def gallery():
    shell = kit.Part(3,'Galería y respiraderos del zócalo')
    ribs = kit.Part(3,'Mid Lamas y maineles de la galería')
    grille = kit.Part(3,'Near Perfiles plegados y ventilación')
    # Leave actual cavities alongside the portal by splitting the front wall.
    for i,f in enumerate(EDGES):
        if i == 11:
            continue
        a,b = .39,f.w-.39
        h = POD-.30
        if b-a < 1.4:
            f.pane(shell,'Arcilla',0,f.w,0,3.02,h)
            continue
        f.pane(shell,'Marfil',0,a,0,3.02,h)
        f.pane(shell,'Marfil',b,f.w,0,3.02,h)
        f.side(shell,'Piedra',a,.25,0,3.02,h)
        f.side(shell,'Piedra',b,0,.25,3.02,h)
        lid(shell,'Arena',f.path(a,b,0,.25),3.02)
        lid(shell,'Intrados',f.path(a,b,0,.25),h,True)
        f.pane(shell,'Humo',a,b,.25,3.02,h)
        n = max(2,round((b-a)/1.45))
        for j in range(1,n):
            s = a+(b-a)*j/n
            f.fin(shell,'Olivo',s-.048,s+.048,.065,.25,3.02,h)
        for j in range(4):
            y = 5.23+.21*j
            f.pane(shell,'Salvia',a,b,.046,y,y+.094)
            lid(ribs,'Olivo',f.path(a,b,.046,.24),y,True)
        for j in range(n):
            s = a+(b-a)*(j+.5)/n
            f.pane(grille,'Bronce',s-.026,s+.026,.218,3.02,5.19)
        f.pane(ribs,'Olivo',a,b,.06,5.08,5.2)
    for part in shell,ribs,grille:
        part.finish()


def floors():
    lip,wall,glass = inset(.065),inset(.19),inset(.55)
    for level in range(2,13):
        part = kit.Part(4,f'Forjado y antepecho {level:02}')
        fine = kit.Part(4,f'Near Goterón {level:02}')
        h = POD+(level-2)*PITCH
        outer = lip if level>2 else RING
        belt(part,'Alero',outer,h-.30,h)
        ledge(part,'Marfil',outer,wall,h)
        belt(part,'Arena' if level==8 else 'Marfil',wall,h,h+.69)
        ledge(part,'Caliza',wall,glass,h+.69)
        ledge(part,'Intrados',lip,glass,h+PITCH-.30,True)
        belt(fine,'Piedra',inset(.175),h+.60,h+.665)
        part.finish()
        fine.finish()
    fascia = kit.Part(4,'Coronación y junta del octavo piso')
    belt(fascia,'Alero',lip,ROOF-.30,ROOF)
    h = POD+6*PITCH
    belt(fascia,'Bronce',inset(.052),h-.265,h-.183)
    fascia.finish()


def bays(i,f):
    if i==11:
        return [(.36,3.02),(6.10,9.5),(9.5,12.9),(12.9,16.36)]
    n = (2,2,3,2,2,0,5,2,0,1,3)[i]
    margin = .81 if i==9 else .57
    return [(margin+(f.w-2*margin)*j/n,margin+(f.w-2*margin)*(j+1)/n)
            for j in range(n)]


def windows():
    glazing,returns = inset(.55),inset(.19)
    for i,f in enumerate(EDGES):
        sash = kit.Part(5,f'Ventanales y machones · tramo {i+1:02}')
        frames = kit.Part(5,f'Mid Cercos de olivo · tramo {i+1:02}')
        trim = kit.Part(5,f'Near Parteluces y viseras · tramo {i+1:02}')
        openings = bays(i,f)
        for j in range(11):
            h = POD+j*PITCH
            lo,hi = h+.69,h+PITCH-.30
            color = ('Humo','Agua','Agua','Nube','Agua')[(i+2*j)%5]
            a,b = glazing[i],glazing[(i+1)%12]
            kit.wall(sash,color if openings else 'Teja',b,a,lo,hi)
            if not openings:
                for k in range(4):
                    s = .08+k*.207
                    f.fin(frames,'Arcilla',s,s+.105,.21,.55,lo,hi)
                    f.pane(trim,'Sol',s+.018,s+.05,.19,lo,hi)
                continue
            # Miter the ends against the actual doglegs, leaving full-depth reveals.
            start,end = openings[0][0]+.08,openings[-1][1]-.08
            kit.wall(sash,'Marfil',f.xy(start,.19),returns[i],lo,hi)
            kit.wall(sash,'Marfil',returns[(i+1)%12],f.xy(end,.19),lo,hi)
            f.side(sash,'Arena',start,.55,.19,lo,hi)
            f.side(sash,'Arena',end,.19,.55,lo,hi)
            for k,(a,b) in enumerate(openings):
                w = b-a
                s = (a+b)/2
                if k and not (i==11 and k==1):
                    f.fin(sash,'Arena',a-.135,a+.135,.19,.55,lo,hi)
                f.pane(sash,'Olivo',s-.051,s+.051,.442,lo,hi)
                left,right = a+.135,b-.135
                for t in (left,right):
                    f.fin(frames,'Olivo',t-.042,t+.042,.37,.55,lo,hi)
                f.pane(frames,'Olivo',left,right,.405,lo,lo+.093)
                f.pane(frames,'Olivo',left,right,.405,hi-.115,hi)
                # Slim fixed lights, recessed transom and a folded hood.
                for t in (a+.25*w,b-.25*w):
                    f.fin(trim,'Bronce',t-.024,t+.024,.465,.55,lo+.093,hi-.115)
                f.pane(trim,'Olivo',left,right,.426,hi-.5,hi-.442)
                f.pane(trim,'Salvia',s-.018,s+.018,.427,lo+.093,hi-.50)
                f.pane(trim,'Olivo',left,right,.115,hi-.15,hi-.065)
                lid(trim,'Salvia',f.path(left,right,.115,.4),hi-.065)
                lid(trim,'Bronce',f.path(left,right,.115,.4),hi-.15,True)
                f.pane(trim,'Salvia',left,right,.16,lo+.31,lo+.36)
                for t in (left+.073,right-.073):
                    f.pane(trim,'Olivo',t-.027,t+.027,.17,lo,lo+.31)
                if i in (6,10,11):
                    for t in (left+.14,left+.295):
                        f.fin(trim,'Salvia',t-.027,t+.027,.082,.35,lo,hi-.15)
        for part in sash,frames,trim:
            part.finish()


def stair():
    spine = kit.Part(6,'Cuchilla de terracota y ranura vertical')
    slats = kit.Part(6,'Mid Pliegues de la caja de escalera')
    reveal = kit.Part(6,'Near Canto esmaltado y rejillas')
    # Blade and screen sit in front of every recessed course.
    F.fin(spine,'Arcilla',4.24,5.94,.015,.065,POD,ROOF+D['parapetM']-.14)
    F.pane(spine,'Teja',5.94,6.1,.032,POD,ROOF)
    F.pane(spine,'Grafito',3.04,4.24,.049,POD,ROOF)
    for j in range(11):
        h = POD+j*PITCH
        F.pane(spine,'Sol',4.24,4.31,.002,h,h+PITCH)
        for k in range(6):
            t = 3.08+k*.20
            F.fin(slats if k%2 else spine,'Sol' if k%2 else 'Arcilla',t,t+.086,.006,.049,h,h+PITCH)
        for k in range(6):
            y = h+.41+k*.405
            F.pane(reveal,'Bronce',3.04,4.24,.036,y,y+.044)
        for k in range(9):
            t = 4.34+k*.18
            F.pane(reveal,'Teja',t,t+.024,.005,h,h+PITCH)
    for part in spine,slats,reveal:
        part.finish()


def rooftop():
    parapet = kit.Part(7,'Azotea continua y pretil')
    plant = kit.Part(7,'Caseta y equipos elevados')
    vents = kit.Part(7,'Mid Rejillas y bancadas')
    fins = kit.Part(7,'Near Aletas y remates')
    outer,inner = inset(.065),inset(.31)
    high = ROOF+D['parapetM']
    lid(parapet,'Grava',inner,ROOF,True)
    belt(parapet,'Marfil',outer,ROOF,high-.14)
    ledge(parapet,'Intrados',RING,outer,high-.14,True)
    belt(parapet,'Alero',RING,high-.14,high)
    belt(parapet,'Arena',list(reversed(inner)),ROOF,high)
    ledge(parapet,'Alero',RING,inner,high)
    F.block(plant,'Arena',3.34,9.82,5.9,10.28,ROOF,TOP-.22)
    F.block(plant,'Marfil',3.15,10.01,5.71,10.47,TOP-.22,TOP,'Grava')
    F.block(plant,'Arcilla',4.24,5.94,5.71,5.90,ROOF,TOP-.22)
    for a in (6.32,8.04):
        F.pane(plant,'Grafito',a,a+1.41,5.87,ROOF+.46,TOP-.53)
        for j in range(9):
            h = ROOF+.52+.18*j
            F.pane(vents,'Olivo',a,a+1.41,5.78,h,h+.088)
            lid(fins,'Salvia',F.path(a,a+1.41,5.78,5.87),h+.088)
    for a in (-5.82,-3.2,-.58):
        F.block(plant,'Basalto',a,a+2.24,4.48,6.69,ROOF,ROOF+.29)
        F.block(plant,'Aluminio',a+.12,a+2.12,4.6,6.57,ROOF+.29,ROOF+1.71,'Grafito')
        for j in range(8):
            h = ROOF+.42+j*.15
            F.pane(vents,'Grafito',a+.24,a+2,4.57,h,h+.078)
            t = a+.20+j*.23
            F.block(fins,'Aluminio',t,t+.083,4.64,6.53,ROOF+1.71,ROOF+1.77)
    for part in parapet,plant,vents,fins:
        part.finish()


def audit(rows):
    bounds, counts = [], []
    for level in range(3):
        tier = [row for row in rows if row[3]<=level]
        assert {row[1] for row in tier} == set(kit.GROUPS)
        counts.append(len(tier))
        points = {p for tri,*_ in tier for p in tri}
        bounds.append([(min(axis),max(axis)) for axis in zip(*points)])
        if level<2:
            assert all(len({tuple(round(x*100) for x in p) for p in tri})==3 for tri,*_ in tier)
    print('Triangles',counts)
    assert counts[0]<counts[1]<counts[2] and all(n<=cap for n,cap in zip(counts,(5500,11000,23000)))
    assert bounds[0]==bounds[1]==bounds[2]
    assert bounds[0][2][0]==0 and abs(bounds[0][2][1]-TOP)<.00001
    assert LOT.buffer(.000005).covers(MultiPoint({p[:2] for p in points}))
    a,b,c,d = LOT.bounds
    return dict(id=PLAN['id'],x=X,z=Z,groundM=GROUND,heightM=TOP,foundationDepthM=DEPTH,
                bounds=[round(v,4) for v in (X+a,Z-d,X+c,Z-b)],triangles=counts)


def build():
    active()
    kit.active = active
    kit.BLEND,kit.GLB = ROOT/'tarraco.blend',ROOT/'tarraco.glb'
    kit.TITLE,kit.ANGLE,kit.PALETTE = PLAN['title'],0,PALETTE
    lon,lat = PLAN['projection']['originLonLat']
    dx,dz = PLAN['projection']['metresPerDegree']
    kit.LAT,kit.LON = lat-Z/dz,lon+X/dx
    kit.CREDIT = ' '.join((PLAN['credit'],T['credit'],T['disclaimer'],
                          PLAN['originalDetails'],'See tarraco.plan.json.'))
    kit.setup()
    kit.bpy.context.preferences.filepaths.use_auto_save_temporary_files = False
    scene = kit.bpy.context.scene
    scene['Survey'] = 'OSM w1086997954 v2 | 12 niveles | altura, fachada y entrada estimadas'
    scene['Origin'] = f'{X}, {Z} | {GROUND} m EGM2008 | X east, Y north, Z up'
    scene['Entrance'] = 'p11–p12 | XZ estimado ' + str(E['xz'])
    scene['BaseMetres'] = GROUND
    for i,label in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f'{i:02} {label}'
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,TOP/2),81
    for assemble in (foundation,portal,gallery,floors,windows,stair,rooftop):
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
