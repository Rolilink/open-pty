"""C1 · Palacio Dr. Belisario Porras. Run with Blender Python from the project.
Projected w1283072522 v4 © OpenStreetMap contributors, ODbL-1.0.
See the sibling plan for the terrain notices, observations and design estimates.
"""
import json
from math import cos, sin, dist, pi, tau
from os import getenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ID = "gobernacion"


def active():
    local = ROOT.parents[1] / ".cache/PAUSE"
    for marker in (local, Path(getenv("OPEN_PTY_PAUSE", local))):
        if marker.exists() or marker.is_symlink():
            raise SystemExit("Project paused")


active()
import point as kit
from shapely.geometry import Polygon
from shapely import constrained_delaunay_triangles

PLAN = json.loads((ROOT / f"{ID}.plan.json").read_text())
X, Z = PLAN["base"]
D = PLAN["design"]
ENTRY = D["entrance"]
LOW, HIGH = D["levelsM"][1:]
RING = [(x-X, Z-z) for x,z in PLAN["features"]["w1283072522"]["p"][:-1]]
PLOT = Polygon(RING)
COLLECTIONS = ("Basamento y respiraderos", "Muros y vanos", "Carpintería y vidrios",
               "Escalinata y pórtico", "Toldos de lona", "Galería y balaustradas",
               "Cornisa, frontón y remates")
PALETTE = {
    "Cal": ("Paint", "f2efe6"), "Marfil": ("Paint", "fffaf0"),
    "Lienzo": ("Paint", "12513e"), "Paño": ("Paint", "196047"),
    "Caoba": ("Paint", "52291e"), "Madera": ("Paint", "78412a"),
    "Panel": ("Paint", "351d1b"), "Junta": ("Concrete", "ad9f8d"),
    "Piedra": ("Concrete", "82776d"), "Zócalo": ("Concrete", "615950"),
    "Alero": ("Concrete", "cdc4b2"), "Derrame": ("Concrete", "b4ab9b"),
    "Azotea": ("Concrete", "a49c90"), "Cristal": ("Glass", "30444a"),
    "Reflejo": ("Glass", "455e62"), "Ópalo": ("Glass", "eedfbb"),
    "Hierro": ("Metal", "263333"), "Latón": ("Metal", "be9860"),
    "Reja": ("Metal", "222927"),
}


def inset(extra):
    # Intersect adjacent parallel wall lines. Retain the two unequal returns.
    lines = []
    for (x,y),(u,v),offset in zip(RING, RING[1:]+RING[:1], D["wallInsetsM"]):
        k = (offset-extra)/dist((x,y),(u,v))
        lines.append((x-k*(v-y), y+k*(u-x), u-x, v-y))
    result = []
    for i,(a,b,c,d) in enumerate(lines):
        x,y,u,v = lines[i-1]
        t = ((a-x)*d-(b-y)*c)/(u*d-v*c)
        result.append((x+t*u,y+t*v))
    return result


WALL = inset(0)


def course(part, finish, lo, hi, start=0, end=0):
    a,b = inset(start),inset(end)
    for i in range(8):
        part.face(finish, (*a[i-1],lo), (*a[i],lo), (*b[i],hi), (*b[i-1],hi))


def cap(part, finish, ring, z, top=True):
    for tri in constrained_delaunay_triangles(Polygon(ring)).geoms:
        pts = list(tri.exterior.coords)[:-1]
        if tri.exterior.is_ccw != top:
            pts.reverse()
        part.face(finish, *((x,y,z) for x,y in pts))


class Bay:
    """Along the facade, up, out. The origin is the midpoint of each wall."""
    def __init__(self, index):
        a,b = WALL[index],WALL[(index+1)%8]
        self.width = dist(a,b)
        self.x,self.y = kit.mix(a,b,.5)
        self.u,self.v = [(q-p)/self.width for p,q in zip(a,b)]

    def xy(self, x, d):
        return self.x+x*self.u+d*self.v, self.y+x*self.v-d*self.u

    def face(self, part, color, *pts):
        part.face(color, *((*self.xy(x,d),h) for x,h,d in pts))

    def panel(self, part, color, l, r, b, t, d):
        self.face(part,color,(l,b,d),(r,b,d),(r,t,d),(l,t,d))

    def block(self, part, color, l, r, b, t, back, front, closed=False):
        self.panel(part,color,l,r,b,t,front)
        if closed:
            self.panel(part,color,r,l,b,t,back)
        self.face(part,color,(l,t,front),(r,t,front),(r,t,back),(l,t,back))
        self.face(part,color,(l,b,back),(r,b,back),(r,b,front),(l,b,front))
        self.face(part,color,(l,b,front),(l,t,front),(l,t,back),(l,b,back))
        self.face(part,color,(r,b,back),(r,t,back),(r,t,front),(r,b,front))

    def ribbon(self, part, color, path, back, front):
        for (x,h),(y,k) in zip(path,path[1:]):
            self.face(part,color,(x,h,back),(y,k,back),(y,k,front),(x,h,front))

    def mould(self, part, color, inner, outer, back, front):
        self.ribbon(part,color,inner,back,front)
        self.ribbon(part,color,outer,front,back)
        for a,b,c,d in zip(inner,inner[1:],outer[1:],outer):
            self.face(part,color,(*a,front),(*b,front),(*c,front),(*d,front))

    def turned(self, part, color, x, d, profile, sides):
        rings = [[(*self.xy(x+r*cos(tau*j/sides),d-r*sin(tau*j/sides)),h)
                  for j in range(sides)] for h,r in profile]
        for a,b in zip(rings,rings[1:]):
            for i in range(sides):
                part.face(color,a[i-1],a[i],b[i],b[i-1])
        part.face(color,*rings[0][::-1])
        part.face(color,*rings[-1])


def arch(x, spring, r, n=14):
    return [(x-r*cos(pi*i/n),spring+r*sin(pi*i/n)) for i in range(n+1)]


def opening(bay, shell, panes, trim, detail, x, r, sill, head, front, curved, door):
    depth = -.35 if door else -.24
    l,h = x-r,x+r
    spring = head-r if curved else head
    crown = arch(x,spring,r) if curved else [(l,head),(h,head)]
    # Real cut through the wall skin with a recessed closure and four returns.
    if sill>LOW and sill<HIGH:
        bay.panel(shell,"Cal",l,h,LOW,sill,0)
    if sill>HIGH:
        bay.panel(shell,"Cal",l,h,HIGH,sill,0)
    top = HIGH if sill<HIGH else 11.55
    for (u,z),(v,w) in zip(crown,crown[1:]):
        bay.face(shell,"Cal",(u,z,0),(v,w,0),(v,top,0),(u,top,0))
        if curved:
            bay.face(panes,"Reflejo",(x,spring,depth),(v,w,depth),(u,z,depth))
    bay.ribbon(shell,"Derrame",[(l,sill),*crown,(h,sill),(l,sill)],depth,0)
    bay.panel(panes,"Caoba" if door else "Cristal",l,h,sill,spring,depth)
    wood = "Madera" if door else "Alero"
    if front:
        for a in (l-.17,h):
            bay.block(trim,"Marfil",a,a+.17,sill,spring,0,.105)
            bay.block(detail,"Alero",a-.04,a+.21,spring-.12,spring,.105,.17)
        if curved:
            bay.mould(trim,"Marfil",crown,arch(x,spring,r+.17),0,.105)
            bay.mould(detail,"Alero",arch(x,spring,r+.17),arch(x,spring,r+.215),0,.14)
            bay.block(detail,"Marfil",x-.11,x+.11,head-.04,head+.28,.10,.205)
            bay.block(trim,wood,l,h,spring-.07,spring+.04,depth,depth+.09)
            for i in range(1,6):
                a = pi*i/6
                def ray(rad,shift):
                    return (x+rad*cos(a)-shift*sin(a),spring+rad*sin(a)+shift*cos(a),depth+.042)
                bay.face(detail,wood,ray(.08,-.019),ray(r,-.019),ray(r,.019),ray(.08,.019))
            bay.mould(detail,wood,arch(x,spring,.31,8),arch(x,spring,.36,8),depth,depth+.065)
        else:
            bay.block(trim,"Marfil",l-.26,h+.26,head,head+.19,0,.19)
            bay.block(detail,"Alero",l-.31,h+.31,head+.19,head+.26,0,.24)
        for a in (l,h-.085):
            bay.block(detail,wood,a,a+.085,sill,spring,depth,depth+.07)
    else:
        bay.block(detail,"Marfil",l-.12,h+.12,head,head+.12,0,.115)
    if not door:
        bay.block(trim,"Marfil",l-.20,h+.20,sill-.135,sill,0,.18)
        bay.block(trim,wood,x-.032,x+.032,sill,spring,depth,depth+.055)
        for f in (.36,.74):
            z = sill+(spring-sill)*f
            bay.block(detail,wood,l,h,z-.025,z+.025,depth,depth+.039)
        if front:
            for a in (x-r*.52,x+r*.52):
                bay.block(detail,wood,a-.017,a+.017,sill,spring,depth,depth+.036)
        return

    for s in (-1,1):
        centre = x+s*r*.5
        for a,b in ((1.96,2.64),(2.82,4.13),(4.31,spring-.19)):
            bay.block(detail,"Madera",centre-.405,centre+.405,a,b,depth,depth+.044)
            bay.panel(detail,"Panel",centre-.345,centre+.345,a+.065,b-.065,depth+.045)
            bay.block(detail,"Caoba",centre-.29,centre+.29,a+.12,b-.12,depth+.045,depth+.064)
        a = x+s*.115
        bay.block(detail,"Latón",a-.025,a+.025,2.73,3.15,depth,depth+.095)
    bay.block(trim,"Panel",x-.043,x+.043,sill,spring,depth,depth+.074)


def walls():
    for i in range(8):
        bay = Bay(i)
        front = i in (1,3,5)
        prefix = f"{i+1:02} "
        shell = kit.Part(2,prefix+"Paños y derrames")
        panes = kit.Part(3,prefix+"Hojas y lunetos")
        trim = kit.Part(3,"Mid "+prefix+"Recercos y parteluces")
        detail = kit.Part(3,"Near "+prefix+"Molduras y cuarterones")
        vents = kit.Part(1,"Mid "+prefix+"Respiraderos")
        n = [4,1,1,3,1,1,4,7][i]
        centres = [(k-(n-1)*.5)*(3.54 if i==3 else bay.width/n) for k in range(n)]
        for upper in (False,True):
            bottom,top = (HIGH,11.55) if upper else (LOW,HIGH)
            last = -bay.width/2
            for x in centres:
                door = i==3 and x==0 and not upper
                r = ENTRY["openingM"]/2 if door else (.96 if i==3 else 1.2) if front else .76
                sill = (7.06 if i==3 else 7.64) if upper else LOW if door else 2.41
                head = 10.78 if upper else (6.16 if door else 6.03)
                bay.panel(shell,"Cal",last,x-r,bottom,top,0)
                opening(bay,shell,panes,trim,detail,x,r,sill,head,front,front and not upper,door)
                last = x+r
                if not upper and not door:
                    bay.block(vents,"Junta",x-.59,x+.59,.92,1.48,0,.062)
                    bay.panel(vents,"Reja",x-.52,x+.52,.98,1.42,.064)
                    for j in range(-2,3):
                        a = x+j*.18
                        bay.block(detail,"Hierro",a-.021,a+.021,.98,1.42,.062,.105)
            bay.panel(shell,"Cal",last,bay.width/2,bottom,top,0)
        if front:
            for s in (-1,1):
                a = s*(bay.width/2-.46)
                for b,t in ((1.83,6.55),(7.05,11.35)):
                    bay.block(shell,"Marfil",a-.25,a+.25,b,t,0,.125)
                    bay.block(trim,"Alero",a-.34,a+.34,b,b+.21,.125,.23)
                    bay.block(trim,"Marfil",a-.36,a+.36,t-.21,t,.125,.25)
                    for u in (-.145,0,.145):
                        bay.panel(detail,"Alero",a+u-.025,a+u+.025,b+.36,t-.36,.127)
        for part in (shell,panes,trim,detail,vents):
            part.finish()


def masonry():
    stone = kit.Part(1,"Cimiento · w1283072522")
    cap(stone,"Zócalo",RING,0,False)
    for i in range(8):
        kit.wall(stone,"Zócalo",RING[i-1],RING[i],0,.32)
        stone.face("Piedra",(*RING[i-1],.32),(*RING[i],.32),(*WALL[i],.32),(*WALL[i-1],.32))
    course(stone,"Piedra",.32,LOW)
    stone.finish()
    fascia = kit.Part(7,"Entablamento y azotea")
    joints = kit.Part(7,"Mid Impostas y goterones")
    for z in (.83,1.56,6.64,11.25):
        for h,k,a,b,c in ((-.04,0,0,.15,"Junta"),(0,.09,.15,.15,"Alero"),
                          (.09,.13,.15,0,"Marfil")):
            course(joints,c,z+h,z+k,a,b)
    for h,k,a,b,c in ((11.55,11.70,0,.26,"Alero"),(11.70,11.83,.26,.26,"Cal"),
                      (11.83,11.93,.26,.4,"Derrame"),(11.93,12.14,.4,.4,"Marfil"),
                      (12.14,12.14,.4,-.08,"Alero"),(12.14,12.38,-.08,-.08,"Cal"),
                      (12.38,12.38,-.08,-.39,"Marfil"),(12.38,12.00,-.39,-.39,"Junta")):
        course(fascia,c,h,k,a,b)
    cap(fascia,"Azotea",inset(-.39),12,True)
    fascia.finish()
    joints.finish()


def awnings(index):
    bay = Bay(index)
    cloth = kit.Part(5,f"Toldos verdes · ala {index}")
    ribs = kit.Part(5,f"Near Costuras y festones · ala {index}")
    # Ellipsoidal quarter shell, open against the arch and below the valance.
    def pt(i,j,lining=0):
        a,b = i*pi/16,j*pi/12
        return (-(1.48-lining)*cos(a)*cos(b),4.86+(1.47-lining)*sin(b),
                .01+(.94-lining)*sin(a)*cos(b))

    for i in range(16):
        color = "Lienzo" if (i//2)%2 else "Paño"
        for j in range(5):
            bay.face(cloth,color,pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1))
            bay.face(cloth,"Lienzo",pt(i,j,.022),pt(i,j+1,.022),
                     pt(i+1,j+1,.022),pt(i+1,j,.022))
        bay.face(cloth,color,pt(i,5),pt(i+1,5),(0,6.33,.01))
        bay.face(cloth,"Lienzo",pt(i+1,5,.022),pt(i,5,.022),(0,6.308,.01))
        p,q = pt(i,0),pt(i+1,0)
        a,b = (p[0],4.71,p[2]),(q[0],4.71,q[2])
        bay.face(cloth,color,a,b,q,p)
        bay.face(cloth,"Lienzo",p,q,pt(i+1,0,.022),pt(i,0,.022))
        for k in range(4):
            u,v = k/4,(k+1)/4
            def hem(t):
                x,_,d = kit.mix(a,b,t)
                return x,4.71-.08*sin(pi*t),d
            edge = [hem(u),hem(v),kit.mix(a,b,v),kit.mix(a,b,u)]
            bay.face(ribs,color,*dict.fromkeys(edge))
    bay.block(cloth,"Lienzo",-1.52,1.52,10.04,10.25,.94,.98,True)
    for s in (-1,1):
        side = [(s*1.52,10.24,0),(s*1.52,11.08,0),(s*1.52,10.24,.97)]
        bay.face(cloth,"Lienzo",*side[::s])
    bay.face(cloth,"Lienzo",(-1.52,11.05,0),(1.52,11.05,0),
             (1.52,10.22,.95),(-1.52,10.22,.95))
    for j in range(10):
        a,b = -1.52+.304*j,-1.52+.304*(j+1)
        bay.face(cloth,"Paño" if j%2 else "Lienzo",(a,10.25,.98),(b,10.25,.98),
                 (b,11.08,0),(a,11.08,0))
        bay.block(ribs,"Paño",a+.035,b-.035,9.99,10.04,.945,.975)
    cloth.finish()
    ribs.finish()


def portico():
    bay = Bay(3)
    stair = kit.Part(4,"Escalera de piedra y umbral")
    fine = kit.Part(4,"Near Boceles y pasamanos")
    depth = ENTRY["landingDepthM"]
    w = ENTRY["stairWidthM"]/2
    for i in range(ENTRY["risers"]):
        d = depth+i*ENTRY["goingM"]
        h = LOW-i*ENTRY["riseM"]
        back = 0 if i==0 else d-ENTRY["goingM"]
        half = w if i else 2.02
        bay.block(stair,"Marfil",-half,half,.32,h,back,d)
        bay.block(fine,"Cal",-w-.01,w+.01,h-.05,h,d,d+.035)
    for s in (-1,1):
        for j in range(8):
            d = depth+j*.29
            top = LOW+.84-j*.17
            bay.block(fine,"Hierro",s*1.51-.025,s*1.51+.025,LOW-j*.17,top,d-.05,d-.005,True)
        x = s*1.51
        # Run the handrail down the nosings with a horizontal landing return.
        l,r = x-.044,x+.044
        d,e = depth-.05,depth+1.98
        bay.block(fine,"Hierro",l,r,2.62,2.685,1.1,d)
        bay.face(fine,"Hierro",(l,1.495,e),(r,1.495,e),(r,2.685,d),(l,2.685,d))
        bay.face(fine,"Hierro",(l,2.62,d),(r,2.62,d),(r,1.43,e),(l,1.43,e))
        bay.panel(fine,"Hierro",l,r,1.43,1.495,e)
        for a in (l,r):
            side = [(a,2.62,d),(a,2.685,d),(a,1.495,e),(a,1.43,e)]
            bay.face(fine,"Hierro",*side[::1 if a==r else -1])
    stair.finish()
    fine.finish()
    cols = kit.Part(4,"Columnas del acceso")
    collars = kit.Part(4,"Mid Basas y capiteles")
    for x in (-1.69,1.69):
        for h,k in ((1.78,2.24),(6.32,6.57)):
            bay.block(cols,"Marfil",x-.285,x+.285,h,k,.58,1.15,True)
        bay.turned(cols,"Cal",x,.865,[(2.24,.204),(6.32,.166)],12)
        for z in (2.24,6.15):
            bay.turned(collars,"Marfil",x,.865,[(z,.258),(z+.065,.267),(z+.12,.22),(z+.17,.215)],12)
    cols.finish()
    collars.finish()
    deck = kit.Part(6,"Vuelo de la galería")
    bay.block(deck,"Alero",-5.25,5.25,6.57,6.79,0,1.63)
    bay.block(deck,"Marfil",-5.32,5.32,6.79,HIGH,0,1.71)
    brackets = kit.Part(6,"Mid Cartelas escalonadas")
    for x in (-4.87,-2.42,2.42,4.87):
        for j,(z,d) in enumerate(((5.72,.31),(6.01,.51),(6.26,.88),(6.43,1.39))):
            a = .12+j*.024
            bay.block(brackets,"Marfil",x-a,x+a,z,[6.01,6.26,6.43,6.57][j],0,d)
    deck.finish()
    brackets.finish()
    rail(bay,5.19,HIGH,1.54,True)


def rail(bay, half, z, d, gallery=False):
    name = "Galería" if gallery else f"Pretil {half:.3f}"
    part = kit.Part(6,name+" · albardilla y pilares")
    mid = kit.Part(6,"Mid "+name+" · balaustres")
    near = kit.Part(6,"Near "+name+" · torneado")
    n = round(half*2/2.65)
    span = (2*half-.34)/n
    height = 1.04 if gallery else .85
    bay.block(part,"Marfil",-half,half,z+height-.13,z+height,d-.165,d+.165,True)
    bay.block(part,"Alero",-half,half,z,z+.105,d-.138,d+.138,True)
    if gallery:
        for a in (-half,half-.24):
            for b,t in ((0,.105),(height-.13,height)):
                bay.block(part,"Marfil",a,a+.24,z+b,z+t,0,d-.16)
            for j in range(1,5):
                bay.turned(mid,"Cal",a+.12,j*.29,[(z+.105,.063),(z+height-.13,.063)],6)
    for i in range(n+1):
        x = -half+.17+span*i
        bay.block(part,"Cal",x-.153,x+.153,z+.105,z+height-.13,d-.148,d+.148,True)
        bay.block(near,"Marfil",x-.18,x+.18,z+height-.21,z+height-.132,d-.18,d+.18,True)
        if i==n:
            break
        count = round((span-.30)/.27)
        for j in range(count):
            a = x+.15+(j+.5)*(span-.3)/count
            b,t = z+.105,z+height-.13
            bay.turned(mid,"Cal",a,d,[(b,.047),(t,.041)],5)
            bay.turned(near,"Marfil",a,d,[(b,.09),(b+.075,.09),(b+.145,.073),
                       (b+.225,.103),(b+.31,.085),(t-.075,.054),(t,.089)],6)
    for obj in (part,mid,near):
        obj.finish()


def crown():
    bay = Bay(3)
    body = kit.Part(7,"Frontón de arco rebajado")
    trim = kit.Part(7,"Mid Arquivolta del frontón")
    dentils = kit.Part(7,"Near Dentículos y filetes")
    # Segmental pediment, continuous pale field without inscriptions or emblem.
    def curve(width, start, rise):
        return [(width*(i/10-1),start+rise*(1-(i/10-1)**2)) for i in range(21)]
    inner = curve(3.19,13.23,.98)
    outer = curve(3.39,13.42,1.06)
    for (x,h),(y,k) in zip(inner,inner[1:]):
        bay.face(body,"Cal",(x,12.38,.11),(y,12.38,.11),(y,k,.11),(x,h,.11))
        bay.face(body,"Cal",(y,12.38,-.40),(x,12.38,-.40),(x,h,-.40),(y,k,-.40))
    bay.ribbon(body,"Alero",[(-3.19,12.38),*inner,(3.19,12.38)],.11,-.40)
    bay.mould(body,"Marfil",inner,outer,.11,.32)
    bay.ribbon(body,"Alero",outer,.11,-.40)
    for i in range(20):
        bay.face(body,"Alero",(*inner[i],-.40),(*outer[i],-.40),
                 (*outer[i+1],-.40),(*inner[i+1],-.40))
    for j in (0,-1):
        ends = [(*inner[j],-.40),(*outer[j],-.40),(*outer[j],.32),(*inner[j],.32)]
        bay.face(body,"Marfil",*ends[::1 if j else -1])
    bay.mould(trim,"Alero",curve(3.07,13.10,.98),curve(3.17,13.21,.98),.11,.20)
    for i in (1,3,5):
        face = Bay(i)
        n = int(face.width/.34)
        for j in range(n):
            a = face.width*((j+.5)/n-.5)
            face.block(dentils,"Marfil",a-.078,a+.078,11.40,11.605,0,.224)
        if i==3:
            for s in (-1,1):
                a = s*(face.width/2+3.19)*.5
                face.block(body,"Cal",a-1.2,a+1.2,12.38,13.23,-.39,-.08,True)
        else:
            rail(face,face.width/2-.075,12.38,-.232)
        for s in (-1,1):
            lamp(face,s*(face.width/2-.53),i,s)
    for i in (0,2,4,6,7):
        b = Bay(i)
        half = b.width/2
        b.block(body,"Cal",-half,half,12.38,13.08,-.39,-.08,True)
        b.block(body,"Marfil",-half,half,13.08,13.23,-.43,-.04,True)
    for part in (body,trim,dentils):
        part.finish()


def lamp(bay, x, i, s):
    base = kit.Part(7,f"Remate {i} {s}")
    arms = kit.Part(7,f"Mid Brazos y globos {i} {s}")
    bay.block(base,"Marfil",x-.21,x+.21,13.23,13.37,-.46,0,True)
    bay.turned(base,"Hierro",x,-.23,[(13.37,.133),(13.52,.091),(14.22,.061)],7)
    bay.block(arms,"Hierro",x-.31,x+.31,13.87,13.94,-.265,-.195,True)
    for j in (-1,0,1):
        z,r = (14.36,.19) if not j else (14.06,.137)
        part = arms if j else base
        bay.turned(part,"Ópalo",x+j*.29,-.23,
                   [(z+r*t,r*f) for t,f in [(-.93,.36),(-.4,.91),(.4,.91),(.93,.36)]],7)
    bay.turned(base,"Hierro",x,-.23,[(14.53,.075),(14.55,.05)],7)
    base.finish()
    arms.finish()


def audit(rows):
    counts,boxes = [],[]
    safe = PLOT.buffer(.000002)
    for tri,_,_,tier in rows:
        if tier < 2:
            # native_lod.py rounds local coordinates to centimetres.
            assert len({tuple(round(c*100) for c in p) for p in tri})==3
        shadow = Polygon([p[:2] for p in tri]).convex_hull
        assert safe.covers(shadow), tri
    for tier in range(3):
        visible = [row for row in rows if row[3]<=tier]
        assert {row[1] for row in visible} == set(kit.GROUPS)
        pts = [p for tri,*_ in visible for p in tri]
        boxes.append([(min(v),max(v)) for v in zip(*pts)])
        counts.append(len(visible))
    assert boxes[0]==boxes[1]==boxes[2]
    (a,b),(c,d),(bottom,top) = boxes[0]
    assert bottom==0 and abs(top-D["heightM"])<.00001
    assert counts[0]<counts[1]<counts[2] and all(n<=limit for n,limit in zip(counts,(5500,11000,22800))),counts
    bounds = [round(v,4) for v in (X+a,Z-d,X+b,Z-c)]
    return dict(id=ID,x=X,z=Z,groundM=D["groundM"],heightM=D["heightM"],bounds=bounds,triangles=counts)


def build():
    kit.active,kit.TITLE = active,PLAN["title"]
    kit.BLEND,kit.GLB = ROOT/f"{ID}.blend",ROOT/f"{ID}.glb"
    kit.ANGLE,kit.PALETTE = 0,PALETTE
    kit.LAT,kit.LON = PLAN["projection"]["anchorLatLon"]
    terrain = PLAN["terrain"]
    kit.CREDIT = " ".join((PLAN["credit"],terrain["credit"],terrain["disclaimer"],
                           PLAN["original"],"See gobernacion.plan.json."))
    kit.setup()
    for i,name in enumerate(COLLECTIONS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (0,0,6.4),34
    scene = kit.bpy.context.scene
    scene["Origin"] = f"{X}, {Z} | {D['groundM']} m EGM2008 | X east | Y north | Z up"
    scene["BaseMetres"] = D["groundM"]
    scene["Survey"] = "OSM w1283072522 v4 | 3 levels | height and details estimated"
    scene["Entrance"] = json.dumps(ENTRY)
    for d,key in ((0,"wallCentreXZ"),(-.35,"doorXZ"),(3.26,"stairFootXZ")):
        x,y = Bay(3).xy(0,d)
        assert dist((X+x,Z-y),ENTRY[key])<.0001
    masonry()
    walls()
    for i in (1,5):
        awnings(i)
    portico()
    crown()
    assert all(c.objects for c in kit.COLS.values())
    placement = audit(list(kit.geometry()))
    kit.save_reopen()
    rows = list(kit.geometry())
    assert audit(rows)==placement
    kit.export(rows)
    print("PLACEMENT",json.dumps(placement))


if __name__=="__main__":
    build()
