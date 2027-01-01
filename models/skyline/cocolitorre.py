# SPDX-License-Identifier: GPL-3.0-or-later
"""Cocolí | Z3 #1583 | 2027-01-01. Run with background bpy 5.3.1.

Original native artwork by Open PTY, CC BY 4.0. Projected plan and road
segments © OpenStreetMap contributors, ODbL 1.0 (Panama 2026-12-26).
Commons 169919323 and 169919238, factual observations only. The tower
identification, orientation, paired roofs, hidden returns, all heights,
openings and finishes are inferences. No observed height or access tags.
Second pass, 2027-01-01: terrace, service level, shaft finish and two
apron bays estimated from 169919323. No surveyed parking or stair layout.
Third pass, 2027-01-01. Open guards and lock-side walk from Terry Ott's
"Canal Watchtower.jpg" (169919323, CC BY 2.0). Recess, rise and tie-in
to the apron are estimates. The photograph does not establish access.
"""
from math import cos, sin
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from cocoli_site import civil, deck, world
import point as kit
from shapely import LineString, MultiPoint, Polygon, union_all
from mathutils.bvhtree import BVHTree

X, Z = -7748., -1423.
APRON, EMBED, TIP = 28.50, .16, 35.40

# East, south in project metres. All three ways v1, 2017-08-19, building=yes.
# Cyclic order from the upstream landward corner. The two roofs share an edge.
TOWER = ((-7752.750,-1423.291), (-7749.012,-1418.546),
         (-7743.623,-1422.738), (-7747.362,-1427.483))  # w516774940
LONG = ((-7763.340,-1398.340), (-7745.581,-1374.273),
        (-7730.493,-1385.278), (-7748.253,-1409.333))  # w516772989
SHORT = (LONG[1], (-7734.617,-1359.419),
         (-7719.529,-1370.424), LONG[2])                # w516773005

# Relevant centreline segments only. Widths for clearance are estimates.
ROADS = (
    (1008248690, 3.75, LineString([  # v3, 2024-09-05
        (-7702.650,-1343.537), (-7715.186,-1358.490), (-7717.561,-1361.598),
        (-7713.701,-1365.226), (-7714.152,-1368.444), (-7778.835,-1450.510)])),
    (1313594342, 2.75, LineString([  # v1, 2024-09-05
        (-7717.561,-1361.598), (-7727.524,-1356.035), (-7732.264,-1355.758),
        (-7735.893,-1357.141), (-7739.972,-1360.282), (-7792.844,-1428.666),
        (-7793.856,-1432.913), (-7793.581,-1436.607), (-7792.284,-1439.372),
        (-7778.835,-1450.510)])),
)
GROUPS = ("Concrete shaft and light slots", "Raised glass pavilion",
          "Observation room and skirt", "Roof screen and crown",
          "w516772989 long hall", "w516773005 short hall", "Folded metal roofs")
PALETTE = {
    "Cast": ("Concrete","aaa193"), "Lift": ("Concrete","b1a89a"),
    "Weather": ("Concrete","928c83"), "Pour": ("Concrete","a39c91"),
    "Reveal": ("Concrete","6e6962"), "Step": ("Concrete","d9cdbb"),
    "Plinth": ("Concrete","9d9c94"), "Undercroft": ("Paint","10439c"),
    "Indigo": ("Paint","0d2c66"), "Ochre": ("Paint","f6ac21"),
    "Loam": ("Concrete","544638"), "Frond": ("Paint","446336"),
    "Leaf": ("Paint","789143"), "Stain": ("Concrete","988e80"),
    "Patina": ("Concrete","82796f"),
    "Shell": ("Paint","f2efe6"), "Ivory": ("Paint","dfded4"),
    "Splay": ("Paint","bcb6ac"), "Shadow": ("Paint","4b5354"),
    "Inlet": ("Glass","243941"), "Canal": ("Glass","416f7e"),
    "Horizon": ("Glass","688e97"), "Pale": ("Glass","87a8ac"),
    "Return": ("Glass","365363"), "Grey": ("Metal","777f82"),
    "Frame": ("Metal","435259"), "Bright": ("Metal","d6dcd9"),
    "Zinc": ("Metal","a3afb1"), "Louvre": ("Metal","99a4a3"),
    "Reed": ("Metal","638fa7"), "Pacific": ("Metal","4c9bbd"),
    "Fold": ("Metal","8fc1d1"), "Cobalt": ("Metal","226485"),
}


def check():
    for path in (ROOT.parents[1]/".cache/PAUSE", Path(os.getenv("OPEN_PTY_PAUSE",".cache/PAUSE"))):
        if path.exists() or path.is_symlink():
            raise SystemExit("Project paused")


class Frame:
    """Local x follows u, y faces the basin (-v). Fit even slightly skew plans."""
    def __init__(self, corners, a, b):
        self.a, self.b = a, b
        self.corners = [civil(*p) for p in corners]
        assert all(deck(u) == APRON for u,v in self.corners)

    def native(self, x, y, h):
        s, t = .5+x/(2*self.a), .5+y/(2*self.b)
        weights = ((1-s)*(1-t), s*(1-t), s*t, (1-s)*t)
        u,v = (sum(w*d for w,d in zip(weights,axis)) for axis in zip(*self.corners))
        east,south = world(u,v)
        return east-X, Z-south, h+EMBED


SHAFT = Frame(TOWER,3.02,3.41)
HALLS = (Frame(LONG,14.95,9.34), Frame(SHORT,9.23,9.34))


class Part(kit.Part):
    def __init__(self, group, label, frame=SHAFT):
        super().__init__(group,label)
        self.frame = frame

    def face(self, color, *pts):
        super().face(color, *(self.frame.native(*p) for p in pts))


def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]


def skin(part, color, lower, upper, lo, hi, bottom=None, top=None):
    """Connect two rings with outward folds, retaining the underside."""
    p = [(*pt,lo) for pt in lower]
    q = [(*pt,hi) for pt in upper]
    if bottom:
        part.face(bottom,*reversed(p))
    for i in range(len(p)):
        part.face(color,p[i-1],p[i],q[i],q[i-1])
    if top:
        part.face(top,*q)


def beam(part, color, start, end, width, rise=None):
    """A narrow folded member, including raking rails and hip caps."""
    x,y,z = start
    u,v,h = end
    k = width*.5/((u-x)**2+(v-y)**2)**.5
    dx,dy = (y-v)*k,(u-x)*k
    low = [(x-dx,y-dy,z),(u-dx,v-dy,h),(u+dx,v+dy,h),(x+dx,y+dy,z)]
    high = [(a,b,c+(rise or width)) for a,b,c in low]
    part.face(color,*high)
    part.face(color,*reversed(low))
    for i in range(4):
        part.face(color,low[i-1],low[i],high[i],high[i-1])


def relief(part, color, p, q, bottom, top, depth, between_jambs=False):
    """Face and exposed returns. The mounting wall closes the back."""
    a,b = kit.outward(p,q,depth)
    kit.wall(part,color,a,b,bottom,top)
    if not between_jambs:
        kit.wall(part,color,p,a,bottom,top)
        kit.wall(part,color,b,q,bottom,top)
    part.face(color,(*a,top),(*b,top),(*q,top),(*p,top))
    part.face(color,(*p,bottom),(*q,bottom),(*b,bottom),(*a,bottom))


def shaft():
    core = Part(1,"w516774940 split shaft")
    strip = Part(1,"Mid Spandrels behind concrete cheeks")
    trim = Part(1,"Near Pour lines and recessed window frames")
    # Inset the two side faces from the mapped perimeter. Allow an extra
    # 0.24 m on the landward side for clearance at the road centreline.
    a,b = SHAFT.a,SHAFT.b-.25
    back = b-.24
    loop = [(-a,-back),(-.25,-back),(-.25,-2.42),(.86,-2.42),(.86,-back),(a,-back),
            (a,b),(.86,b),(.86,2.66),(-.25,2.66),(-.25,b),(-a,b)]
    for i,p in enumerate(loop):
        q = loop[(i+1)%len(loop)]
        glass = i in (2,8)
        kit.wall(core,"Inlet" if glass else "Cast",p,q,-EMBED,17.4)
    core.face("Reveal",*((x,y,-EMBED) for x,y in reversed(loop)))
    for sign in (-1,1):
        side = back if sign<0 else b
        def slot(part,color,x1,x2,z1,z2,offset):
            p,q = [(x,sign*(side-.50)) for x in (x2,x1)][::sign]
            relief(part,color,p,q,z1,min(17.39,z2),offset,x1<=-.25 and x2>=.86)
        for i in range(5):
            h = .7+i*3.66
            slot(strip,"Grey",-.25,.86,h,h+.65,.12)
            p,q = [(x,sign*(side-.46)) for x in (.86,-.25)][::sign]
            kit.wall(strip,"Horizon",p,q,h+.65,min(17.39,h+1.94))
            slot(trim,"Bright",-.26,.87,h+.59,h+.68,.20)
            slot(trim,"Zinc",.08,.135,h+.68,h+3.66,.10)
        # Break up the concrete at the lift lines. Dark recessed beds show
        # through the open joints even when the sun is behind the shaft.
        runs = [((r,side),(l,side)) for l,r in
                ((-a,-1.60),(-1.56,-.25),(.86,1.96),(2.,a))]
        runs = [((x,y*sign),(u,v*sign))[::sign] for (x,y),(u,v) in runs]
        span = (back+b)/4
        for j in range(4):
            y = -back+j*span
            runs.append(((sign*a,y),(sign*a,y+span-.04))[::sign])
        for i in range(5):
            h = i*3.66
            top = min(17.38,h+3.60)
            if i:
                for bank in (runs[:2],runs[2:4],runs[4:]):
                    ordered = bank[::sign]
                    p,q = kit.outward(ordered[0][0],ordered[-1][1],.012)
                    kit.wall(strip,"Reveal",p,q,h-.076,h+.014)
            for j,(p,q) in enumerate(runs):
                seed = (17*i+7*j+sign)%13
                shade = ("Lift","Pour","Cast","Cast","Pour","Cast","Lift")[seed%7]
                d = .042+.007*(seed%3)
                relief(trim,shade,p,q,h,top,d)
                # Short tapered runoff traces below selected horizontal seams.
                if seed<6:
                    a1,b1 = kit.outward(p,q,d+.006)
                    t = .06+.13*seed
                    trim.face("Stain" if seed%2 else "Weather",
                              (*kit.mix(a1,b1,t+.04),top-.28-.13*seed),
                              (*kit.mix(a1,b1,t+.13),top-.12),
                              (*kit.mix(a1,b1,t+.15),top),
                              (*kit.mix(a1,b1,t),top))
    for p in (core,strip,trim):
        p.finish()


LANDING = 2.34
RISERS, RUN = 13, .30
EDGE = -4.86
TOE = EDGE-RISERS*RUN
STAIR_SIDES = 2.33,8.04  # Leave the apron drain at v=35.40–36.15 clear.


# Keep the lower walk inside the existing slab, above the uncut apron.
FRONT, SILL = 8.48, 8.19
WALK_TOE, CREST, RISE = -4.76, -2.60, .15
DOORS = ((3.29,4.42),(.08,1.89),(-2.28,-1.16))


def upright(part,color,x1,x2,y1,y2,lo,hi):
    """Both ends seat inside slabs, beams or rails. Omit buried caps."""
    ring = rect(x1,x2,y1,y2)
    skin(part,color,ring,ring,lo,hi)


def service_walk():
    walk = Part(2,"Lock-side service walk and sloping apron tie-in")
    curb = Part(2,"Mid Retaining edge below terrace")
    rail = Part(2,"Near Raking steel rail and service return")
    # Along the blue wall the full width is level before the first jamb.
    # The sill continues into all three recesses. Leave the toe flush and
    # the adjacent drain uncovered. Only the outside lip rises above the walk.
    outer = 9.94
    end = 5.30

    def run(part,color,inner,edge,lo,hi):
        """Follow the slope and level stretch. A missing lower offset beds into the apron."""
        for x,u,h,k in ((WALK_TOE,CREST,0,RISE),(CREST,end,RISE,RISE)):
            part.face(color,(x,inner,h+hi),(u,inner,k+hi),(u,edge,k+hi),(x,edge,h+hi))
            a,b = (h+lo,k+lo) if lo is not None else (-.06,-.06)
            part.face(color,(x,inner,a),(u,inner,b),(u,inner,k+hi),(x,inner,h+hi))
            part.face(color,(u,edge,b),(x,edge,a),(x,edge,h+hi),(u,edge,k+hi))
            if lo is not None and lo>0:
                part.face(color,(x,edge,a),(u,edge,b),(u,inner,b),(x,inner,a))
        foot,head = (lo,lo+RISE) if lo is not None else (-.06,-.06)
        kit.wall(part,color,(WALK_TOE,edge),(WALK_TOE,inner),foot,hi)
        kit.wall(part,color,(end,inner),(end,edge),head,RISE+hi)

    run(walk,"Plinth",SILL,outer,None,0)
    run(curb,"Step",outer-.18,outer,0,.19)
    y = outer-.09
    for color,width,h in (("Frame",.075,.98),("Zinc",.044,.55)):
        run(rail,color,y-width/2,y+width/2,h,h+width)
        beam(rail,color,(end-.05,y-width/2,RISE+h),(end-.05,FRONT,RISE+h),width)
    posts = [WALK_TOE+.06]+[CREST+i*(end-.05-CREST)/6 for i in range(7)]
    for x in posts:
        h = RISE*min(1,(x-WALK_TOE)/(CREST-WALK_TOE))
        upright(rail,"Frame",x-.029,x+.029,y-.029,y+.029,h+.18,h+1.01)
    upright(rail,"Frame",end-.079,end-.021,FRONT,FRONT+.058,RISE,RISE+1.01)
    for part in (walk,curb,rail):
        part.finish()


def terrace():
    """Wrap the existing core on three sides. Keep the street side open."""
    base = Part(2,"Cobalt service storey and wraparound terrace")
    guards = Part(2,"Mid Open terrace rails")
    detail = Part(2,"Near Lower door casings and guard rails")

    def outline(left,right,front):
        return [(left,-2.60),(-3.02,-2.60),(-3.02,3.16),(3.02,3.16),
                (3.02,-2.60),(right,-2.60),(right,front),(left,front)]

    # The lock side is visible below the glass return. Cut the three shadowed
    # openings into the wall, leaving a continuous cobalt lintel above.
    wall = outline(WALK_TOE,5.30,FRONT)
    for i in range(2,7):
        color = "Step" if i in (4,5) else "Undercroft"
        kit.wall(base,color,wall[i-1],wall[i],-EMBED,2.23)
    end = [wall[-1],(WALK_TOE,2.30),(EDGE,2.30),(EDGE,-2.60),wall[1]]
    for i,(p,q) in enumerate(zip(end,end[1:])):
        kit.wall(base,"Undercroft" if not i else "Step",p,q,-EMBED,2.23)
    base.face("Indigo",*((x,y,-EMBED) for x,y in reversed(end+wall[2:7])))
    last = 5.30
    head = RISE+2.02
    kit.wall(base,"Undercroft",(last,FRONT),(WALK_TOE,FRONT),head,2.23)
    for l,r in DOORS:
        kit.wall(base,"Undercroft",(last,FRONT),(r,FRONT),-EMBED,head)
        kit.wall(base,"Indigo",(r,FRONT),(r,SILL),-EMBED,head)
        kit.wall(base,"Indigo",(l,SILL),(l,FRONT),-EMBED,head)
        kit.wall(base,"Grey",(r,SILL),(l,SILL),-EMBED,head)
        base.face("Indigo",*((x,y,head) for x,y in reversed(rect(l,r,SILL,FRONT))))
        detail.box("Indigo",l-.06,r+.06,SILL,FRONT+.05,head-.05,head+.04)
        # Two exposed folds per jamb, seated against the door and reveal.
        for x,d in ((l,.035),(r,-.035)):
            corner = (x+d,SILL+.09)
            path = [(x,SILL+.09),corner,(x+d,SILL)]
            if d>0:
                path.reverse()
            for p,q in zip(path,path[1:]):
                kit.wall(detail,"Frame",p,q,RISE,head-.03)
        if r-l>1.5:
            kit.wall(detail,"Frame",(1.01,SILL+.02),(.96,SILL+.02),RISE,head-.05)
        last = l
    kit.wall(base,"Undercroft",(last,FRONT),(WALK_TOE,FRONT),-EMBED,head)
    base.prism("Step",outline(EDGE,5.47,9.96),2.22,LANDING)
    # Thin open runs keep the landing, glass and planter visible. Return
    # both ends to the shaft without crossing the top of the broad stair.
    left,right = STAIR_SIDES
    for path in (((EDGE+.06,right+.08),(EDGE+.06,9.9),(5.41,9.9),
                  (5.41,-2.54),(3.01,-2.54)),
                 ((-3.01,-2.54),(EDGE+.06,-2.54),(EDGE+.06,left-.08))):
        # Mitred rails run continuously around the corners into the core.
        for part,color,radius,z,h in ((guards,"Bright",.035,3.29,.055),
                                      (detail,"Zinc",.019,2.79,.038)):
            band = LineString(path).buffer(radius,cap_style="flat",join_style="mitre")
            ring = list(band.exterior.coords)[:-1]
            part.prism(color,ring if band.exterior.is_ccw else ring[::-1],z,z+h)
        for x,y in path[1:-1]:
            upright(guards,"Zinc",x-.026,x+.026,y-.026,y+.026,LANDING,3.31)
        y = right+.12 if path[0][0]==EDGE+.06 else left-.12
        upright(guards,"Zinc",EDGE+.034,EDGE+.086,y-.026,y+.026,LANDING,3.31)
        for p,q in zip(path,path[1:]):
            spans = max(1,round((abs(p[0]-q[0])+abs(p[1]-q[1]))/1.62))
            for j in range(1,spans):
                x,y = kit.mix(p,q,j/spans)
                upright(detail,"Zinc",x-.022,x+.022,y-.022,y+.022,LANDING,3.31)
    for part in (base,guards,detail):
        part.finish()


def entrance():
    shell = Part(2,"Recessed glass lobby and splayed canopy")
    frame = Part(2,"Mid Glazed corner returns and entry frame")
    trim = Part(2,"Near Door pulls transoms and canopy edge")
    # Re-entrant double door between two projecting glazed sidelights.
    glass = [(-3.17,3.23),(3.74,3.23),(3.74,8.39),(-3.17,8.39),
             (-3.17,6.91),(-2.56,6.91),(-2.56,4.91),(-3.17,4.91)]
    for i,p in enumerate(glass):
        kit.wall(shell,("Return","Return","Canal","Return","Canal","Inlet",
                        "Canal","Return")[i],p,glass[(i+1)%8],LANDING,5.43)
    for y in (3.24,8.09):
        upright(shell,"Ivory",-3.52,-3.13,y,y+.29,LANDING,5.44)
    upright(shell,"Splay",3.26,3.93,3.24,3.76,LANDING,5.44)
    eave = rect(-4.58,4.66,3.21,9.48)
    skin(shell,"Splay",rect(-3.62,4.03,3.22,8.57),eave,5.40,5.82,"Return","Plinth")
    shell.box("Ivory",-4.60,4.68,3.20,9.50,5.81,5.95)
    for y in (4.21,7.51):
        upright(trim,"Frame",-3.32,-3.06,y-.10,y+.10,5.95,6.12)
        trim.box("Shadow",-3.42,-2.99,y-.16,y+.16,6.08,6.26)
    kit.wall(frame,"Horizon",(-3.17,6.91),(-3.17,4.91),4.76,5.40)
    trim.box("Zinc",-3.24,-3.11,4.91,6.91,4.71,4.78)
    trim.box("Zinc",-3.24,-3.14,5.88,5.94,4.78,5.40)
    for y in (4.91,5.91,6.91):
        upright(frame,"Zinc",-2.65,-2.54,y-.04,y+.04,LANDING,5.42)
    for y in (5.77,6.05):
        trim.box("Bright",-2.77,-2.56,y-.024,y+.024,3.21,3.74)
    for y in (4.09,4.91,6.91,7.52):
        upright(trim,"Zinc",-3.25,-3.14,y-.035,y+.035,LANDING,5.40)
    for i in range(7):
        x = -3.16+1.13*i
        post = frame if i%2==0 else trim
        upright(post,"Frame",x,x+.086,8.37,8.50,LANDING,5.41)
        if i in (0,3,4):
            kit.wall(frame,"Return",(x+1.13,8.41),(x+.08,8.41),LANDING,5.40)
    for z in (2.42,4.71,5.27):
        for a,b in ((3.49,4.94),(6.88,8.13)):
            relief(trim,"Grey",(-3.17,b),(-3.17,a),z,z+.066,.07,True)
        relief(trim,"Zinc",(-2.56,6.95),(-2.56,4.87),z,z+.066,.08,True)
        relief(trim,"Frame",(3.74,8.39),(-3.17,8.39),z,z+.066,.08)
    for part in (shell,frame,trim):
        part.finish()


def staircase():
    stair = Part(2,"Broad folded entrance stair")
    coping = Part(2,"Mid Sloping stair cheeks and rail")
    trim = Part(2,"Near Stair posts and nosings")
    left,right = STAIR_SIDES
    rise = LANDING/RISERS
    for i in range(RISERS):
        x,z = TOE+i*RUN,(i+1)*rise
        kit.wall(stair,"Splay",(x,right),(x,left),z-rise if i else -EMBED,z)
        stair.face("Step",*((u,v,z) for u,v in rect(x,x+RUN,left,right)))
        stair.face("Step",(x,left,z-rise),(x+RUN,left,z),(x,left,z))
        stair.face("Step",(x,right,z-rise),(x,right,z),(x+RUN,right,z))
        trim.face("Ivory",*((u,v,z+.006) for u,v in rect(x,x+.058,left,right)))
    kit.wall(stair,"Step",(EDGE,left),(EDGE,right),-EMBED,LANDING)
    for y in (left,right):
        cheek = [(TOE,y,-EMBED),(EDGE,y,-EMBED),(EDGE,y,LANDING),(TOE,y,0)]
        stair.face("Step",*(cheek if y==left else reversed(cheek)))
        beam(coping,"Step",(TOE,y,0),(EDGE,y,LANDING),.16,.24)
    for y in (left,4.12,right):
        rail = coping if y in (left,right) else trim
        beam(rail,"Bright",(TOE,y,.99),(EDGE,y,LANDING+.99),.062)
        beam(trim,"Bright",(EDGE-.014,y,LANDING+.99),(-4.26,y,LANDING+.99),.062)
        for j in (0,4,8,12):
            x = TOE+(j+.5)*RUN
            z = (j+1)*rise
            post = rail if j in (0,12) else trim
            upright(post,"Zinc",x-.025,x+.025,y-.025,y+.025,z-.015,z+.92)
        upright(trim,"Zinc",-4.30,-4.25,y-.025,y+.025,LANDING,LANDING+1.00)
    for part in (stair,coping,trim):
        part.finish()


def forecourt():
    """Estimated bays face the curb. Leave the stair approach unmarked."""
    apron = Part(2,"Mid Parking stops and painted curb")
    lines = Part(2,"Near Two bay outlines")
    apron.box("Ochre",-15.68,-10.30,-3.03,-2.82,-.04,.16,"Step")
    for x in (-15.62,-12.99,-10.36):
        lines.face("Shell",*((a,b,.026) for a,b in rect(x-.055,x+.055,-2.80,2.03)))
    for x in (-14.305,-11.675):
        skin(apron,"Ochre",rect(x-.86,x+.86,-2.09,-1.79),
             rect(x-.80,x+.80,-2.03,-1.85),-.02,.145,top="Ochre")
    apron.finish()
    lines.finish()


def planter():
    bed = Part(2,"Mid Terrace planter beside stair")
    foliage = Part(2,"Near Low arching leaves")
    bed.box("Step",-4.74,-3.27,-1.86,1.88,LANDING,2.74)
    bed.box("Loam",-4.62,-3.39,-1.73,1.75,2.73,2.765)
    # Only the low planted cluster is evident. Species and spread unknown.
    for j,y in enumerate((-1.12,0,1.13)):
        for i in range(7):
            a = i*2.4+j
            dx,dy = cos(a),sin(a)
            h = 3.32+.16*((i+2*j)%4)
            def tip(d,w,z):
                return -4+d*dx-w*dy,y+d*dy+w*dx,z
            root = tip(0,0,2.755)
            l,r = tip(.29,.12,h),tip(.29,-.12,h)
            end = tip(.63,0,h-.38)
            color = "Frond" if i%2 else "Leaf"
            foliage.face(color,root,r,l)
            foliage.face(color,l,r,end)
            keel = tip(.29,0,h-.095)
            for p,q in ((root,l),(l,end),(end,r),(r,root)):
                foliage.face("Frond",p,q,keel)
    bed.finish()
    foliage.finish()


def lantern():
    shell = Part(3,"Flared soffit and glazed control room")
    screen = Part(3,"Mid Return glazing and gallery guard")
    trim = Part(3,"Near Curtain joints and handrail")
    # Broad rectangular blades, visibly raked on both faces. Keep the
    # square corners of the photographed silhouette. The dark reveal wraps
    # behind the solid landward return at the right of the oblique view.
    edge = rect(-6.15,6.15,-9.69,10.10)
    ledge = rect(-5.39,5.39,-9.69,9.14)
    skin(shell,"Splay",rect(-3.07,3.07,-3.47,3.47),edge,17.36,19.65,"Reveal")
    skin(shell,"Ivory",edge,ledge,19.65,20.31,top="Grey")
    shell.box("Inlet",-4.77,4.77,-9.49,8.52,20.30,23.81)
    shell.box("Canal",-4.94,4.94,-4.55,8.64,20.31,23.80)
    shell.box("Shell",-4.97,4.97,-7.42,-4.48,20.31,23.81)
    shell.box("Splay",-6.12,6.12,-9.70,-9.38,19.66,25.16)
    rim = rect(-6.31,6.31,-9.76,10.26)
    skin(shell,"Splay",rect(-5.02,5.02,-9.61,8.81),rim,23.76,25.04,"Shadow")
    tray = rect(-6.16,6.16,-9.61,10.11)
    skin(shell,"Ivory",rim,rim,25.04,25.20)
    shell.face("Grey",*((x,y,25.075) for x,y in tray))
    for i,p in enumerate(rim):
        shell.face("Bright",(*rim[i-1],25.20),(*p,25.20),
                   (*tray[i],25.20),(*tray[i-1],25.20))
        kit.wall(shell,"Splay",tray[i],tray[i-1],25.075,25.20)
    for s in (-1,1):
        def side(part,color,a,b,y1,y2,lo,hi):
            part.box(color,*sorted((s*a,s*b)),y1,y2,lo,hi)
        side(screen,"Pale",5.27,5.34,-8.97,9.07,20.31,21.04)
        side(trim,"Bright",5.255,5.355,-8.98,9.09,21.04,21.11)
        side(screen,"Return",4.92,4.998,-4.47,8.63,23.46,23.78)
        for i in range(11):
            y = -4.44+i*1.302
            side(trim,"Frame",4.92,5.014,y,y+.052,20.31,23.66)
            if i in (0,3,4,8):
                side(screen,"Horizon",4.93,4.953,y+.052,y+1.302,20.33,23.46)
        side(trim,"Zinc",4.94,4.993,-4.42,8.65,22.24,22.278)
        for j in range(12):
            y = -8.95+j*1.63
            side(trim,"Grey",5.256,5.35,y,y+.038,20.31,21.06)
        side(screen,"Frame",4.96,4.992,-5.88,-5.08,20.31,22.56)
    screen.box("Pale",-5.31,5.31,9.015,9.09,20.31,21.04)
    trim.box("Bright",-5.36,5.36,9.01,9.11,21.04,21.11)
    for i in range(9):
        x = -4.90+i*1.22
        trim.box("Frame",x,x+.071,8.62,8.76,20.31,23.78)
    screen.box("Return",-4.94,4.94,8.626,8.69,23.46,23.78)
    trim.box("Zinc",-4.91,4.91,8.63,8.71,22.24,22.278)
    for i in range(1,7):
        x = -5.31+i*10.62/7
        relief(trim,"Grey",(x+.02,9.09),(x-.02,9.09),20.31,21.05,.016)
    for part in (shell,screen,trim):
        part.finish()


def crown():
    roof = Part(4,"Setback plant screen concrete spine and aerial")
    blades = Part(4,"Mid Louver banks and roof pins")
    trim = Part(4,"Near Flashing joints and aerial forks")
    roof.box("Louvre",-3.76,3.76,-6.34,6.67,25.07,26.42)
    roof.box("Weather",-3.02,.20,-3.41,3.41,26.42,33.44)
    roof.box("Pour",.18,.59,-3.39,3.39,26.42,30.78)
    roof.box("Frame",-2.87,-2.78,2.94,3.03,33.44,TIP)
    for s in (-1,1):
        x = s*3.76
        for i in range(10):
            y = -6.33+i*1.43
            blades.box("Bright",x-.044,x+.044,y,y+.066,25.20,26.46)
        for i in range(6):
            h = 25.28+i*.186
            trim.box("Zinc",x-.065,x+.065,-6.33,6.66,h,h+.043)
        for y in (-9.02,9.56):
            x = s*5.65
            blades.box("Grey",x-.032,x+.032,y-.032,y+.032,25.07,26.43)
            trim.box("Frame",x-.061,x+.061,y-.057,y+.057,26.41,26.55)
    for h in (26.39,28.50,30.56,32.46):
        blades.box("Reveal",-3.06,.226,-3.449,3.449,h,h+.053)
    # Keep the irregular darkening at the head within the flashing line.
    cuts = (-3.41,-1.22,1.09,3.41)
    for i,(lo,hi) in enumerate(((26.46,28.49),(28.56,30.55),
                                (30.62,32.45),(32.52,33.43))):
        for j,(l,r) in enumerate(zip(cuts,cuts[1:])):
            color = ("Stain","Weather","Pour","Weather","Patina")[i+j%2]
            relief(trim,color,(-3.02,r-.02),(-3.02,l+.02),lo,hi,.025)
    for x,y in ((-.17,3.08),(-2.81,-3.00)):
        blades.box("Grey",x-.041,x+.041,y-.041,y+.041,33.44,35.05)
        trim.box("Frame",x-.05,x+.05,y-.19,y+.19,34.67,34.73)
        for v in (y-.16,y+.16):
            trim.box("Bright",x-.027,x+.027,v-.028,v+.028,34.72,34.89)
    for part in (roof,blades,trim):
        part.finish()


def service_walls(index, frame):
    """A folded front wall. The deep apron overhang follows the road skew."""
    group = 5+index
    name = ("Long","Short")[index]
    wall = Part(group,name+" hall piers and recessed shutters",frame)
    metal = Part(group,"Mid "+name+" hall jambs and side vents",frame)
    trim = Part(group,"Near "+name+" hall blades and shutter ribs",frame)
    # At the shared seam the back walls meet, while the fronts step back
    # independently. Do not fill the narrow gap between the front ends.
    x1,x2 = ((-13.57,14.41),(-8.69,7.92))[index]
    rear,front = -8.12,(6.44,7.04)[index]
    bays = ([(-11.56,-10.44),(-7.31,-6.23),(-5.42,-2.23),(-1.60,-.52),
             (1.23,2.30),(3.03,6.22),(6.96,8.04),(9.42,10.50)],
            [(-7.58,-6.53),(-5.78,-2.49),(-1.61,-.64),(.02,.99),
             (1.85,5.14),(6.00,7.04)])[index]
    # Each opening has a separate rear face, lintel soffit and two returns.
    # A single front plane behind these openings would erase the reveals.
    sill,head = -EMBED,3.50
    perimeter = rect(x1,x2,rear,front)
    for j in (0,1,3):
        kit.wall(wall,"Shell",perimeter[j],perimeter[(j+1)%4],sill,5.16)
    kit.wall(wall,"Shell",(x2,front),(x1,front),head,5.16)
    last = x1
    for i,(l,r) in enumerate(bays):
        wide = r-l>2
        roller = wide or (index==0 and i in (0,3))
        y = front-(.40 if wide else .24)
        kit.wall(wall,"Shell",(l,front),(last,front),sill,head)
        kit.wall(wall,"Splay",(l,y),(l,front),sill,head)
        kit.wall(wall,"Splay",(r,front),(r,y),sill,head)
        kit.wall(wall,"Grey" if roller else "Inlet",(r,y),(l,y),sill,head)
        wall.face("Splay",*((x,v,head) for x,v in reversed(rect(l,r,y,front))))
        last = r
        for x in (l,r):
            metal.box("Ivory",x-.065,x+.065,y-.024,front+.054,0,head+.10)
            trim.box("Frame",x-.028,x+.028,y+.005,y+.063,.02,head-.02)
        metal.box("Shadow",l-.08,r+.08,y,front+.092,head-.096,head+.08)
        if wide:
            for j in range(1,19):
                h = .178*j
                # Open backs buried in the shutter, folded lip catches sun.
                trim.face("Zinc",(l,y,h),(r,y,h),(r,y+.041,h-.032),(l,y+.041,h-.032))
                kit.wall(trim,"Frame",(r,y+.041),(l,y+.041),h-.050,h-.032)
            metal.box("Frame",l,r,y-.01,y+.086,.013,.13)
        elif roller:
            metal.box("Ivory",l,r,y-.04,y+.06,2.22,head-.09)
            trim.box("Bright",l+.16,l+.21,y,y+.10,.93,1.18)
        else:
            for h in (.24,1.31,2.80):
                trim.box("Bright",l,r,y-.01,y+.045,h,h+.054)
    kit.wall(wall,"Shell",(x2,front),(last,front),sill,head)
    # Shallow base flashing and high vent boxes on the two exposed returns.
    x = (x1,x2)[index]
    sign = (-1,1)[index]
    metal.box("Plinth",x1-.045,x2+.045,rear-.04,front-.60,-.07,.31)
    for y in (-5.65,-3.76,3.32):
        metal.box("Frame",*sorted((x-.03*sign,x+.12*sign)),y,y+1.34,3.01,3.89)
        for k in range(5):
            z = 3.10+k*.157
            trim.box("Zinc",*sorted((x+.11*sign,x+.20*sign)),y+.05,y+1.29,z,z+.055)
    for j in range(1,(7,4)[index]):
        x = x1+j*(x2-x1)/(7,4)[index]
        metal.box("Ivory",x-.125,x+.125,rear-.14,rear+.02,.24,5.11)
        trim.box("Louvre",x+.58,x+1.92,rear-.071,rear+.02,3.34,4.08)
        for k in range(4):
            h = 3.39+.168*k
            trim.box("Bright",x+.61,x+1.89,rear-.105,rear-.06,h,h+.051)
    if index==0:
        wall.box("Ivory",14.40,14.95,rear+.35,2.13,-EMBED,5.16)
    else:
        wall.box("Ivory",-9.23,-8.68,rear+.36,2.14,-EMBED,5.11)
    for part in (wall,metal,trim):
        part.finish()


def hipped_roof(index, frame):
    name = ("Long","Short")[index]
    roof = Part(7,name+" hips and raised monitor",frame)
    caps = Part(7,"Mid "+name+" hip flashing and monitor panels",frame)
    folds = Part(7,"Near "+name+" standing seams and ridge vent",frame)
    # The two fascias meet on the shared way edge at different heights.
    a,b = frame.a,frame.b
    m,n = (7.37,2.34)[index],1.16
    base = (5.15,5.08)[index]
    lip,peak = base+.21,(8.21,7.80)[index]
    outer,inner = rect(-a,a,-b,b),rect(-m,m,-n,n)
    zinc = ("Reed","Pacific")[index]
    skin(roof,"Ivory",outer,outer,base,lip,"Splay")
    skin(roof,zinc,outer,inner,lip,peak)
    for s in (-1,1):
        kit.wall(roof,"Cobalt",(s*m,s*n),(-s*m,s*n),peak,peak+.94)
        x = s*m
        roof.face("Cobalt",(x,-s*n,peak),(x,s*n,peak),(x,s*n,peak+.94),
                  (x,0,peak+1.19),(x,-s*n,peak+.94))
    # Monitor has its own shallow pitched cover and open-looking shadow line.
    for s in (-1,1):
        y = s*(n+.22)
        beam(roof,zinc,(0,y,peak+.86),(0,-s*.018,peak+1.18),2*m+.49,.12)
        yy = s*n
        caps.box("Louvre",-m+.12,m-.12,yy-.035,yy+.035,peak+.16,peak+.72)
        for i in range(1,(12,4)[index]):
            x = -m+i*2*m/(12,4)[index]
            caps.box("Cobalt",x-.044,x+.044,yy-.07,yy+.07,peak+.14,peak+.74)
        for i in range(3):
            z = peak+.23+.168*i
            folds.box("Bright",-m+.14,m-.14,yy-.061,yy+.061,z,z+.035)
    for (x,y),(u,v) in zip(outer,inner):
        beam(caps,"Bright",(x*.992,y*.992,lip+.012),(u,v,peak-.043),.186,.104)
    # Clip the standing seams to the four hip lines. Each seam has two
    # outward faces and no hidden base. All four planes keep a plain border.
    for axis,(width,depth,top,half) in enumerate(((a,b,m,n),(b,a,n,m))):
        for s in (-1,1):
            def point(offset,t,h=0):
                d = s*(depth+(half-depth)*t)
                x,y = (offset,d) if axis==0 else (d,offset)
                return x,y,lip+(peak-lip)*t+h
            count = int(width/.36)
            for i in range(1,count):
                x = -width+i*2*width/count
                end = min(1.,(width-abs(x))/(width-top))-.012
                start = .006
                if end<=start:
                    continue
                for side in (-1,1):
                    q = [point(x+.025*side,start),point(x,start,.048),
                         point(x,end,.048),point(x+.025*side,end)]
                    if side*s*(-1 if axis else 1)<0:
                        q.reverse()
                    folds.face("Fold" if side==1 else "Cobalt",*q)
    for part in (roof,caps,folds):
        part.finish()


def verify(mesh):
    """Probe reopened triangles, including the meshes retained at distance."""
    names = ("tower","long","short")
    frames = [SHAFT,*HALLS]
    expected = [Polygon([(x+X,Z-y) for x,y,z in
                         (SHAFT.native(a,b,25.2) for a,b in rect(-6.31,6.31,-9.76,10.26))]),
                Polygon(LONG),Polygon(SHORT)]
    # Associate each triangle with its editable collection before grouping.
    building = {}
    for obj in kit.bpy.context.scene.objects:
        assert not obj.data.validate(),obj.name
        assert len(obj.users_collection)==1
        group = int(obj.users_collection[0].name[:2])
        building[obj.name] = (0 if group<5 else group-4 if group<7
                              else 1 if "Long" in obj.name else 2)
    owners = [building[obj.name] for obj in kit.bpy.context.scene.objects
              for t in obj.data.loop_triangles]
    assert len(owners)==len(mesh)
    previous = 0
    for level,budget in enumerate((750,3000,9000)):
        members = [(pts,idx) for (pts,group,color,lod),idx in zip(mesh,owners) if lod<=level]
        assert previous<len(members)<budget,(level,len(members))
        previous = len(members)
        assert {group for pts,group,color,lod in mesh if lod<=level}==set(kit.GROUPS)
        for i,frame in enumerate(frames):
            faces = [pts for pts,idx in members if idx==i]
            points = [p for tri in faces for p in tri]
            lo,hi = min(p[2] for p in points),max(p[2] for p in points)
            assert lo==0 and abs(hi-EMBED-(TIP,9.51,9.10)[i])<.001,(i,lo,hi)
            # The steps and parking now project beyond the high roof.
            # Check the original lantern envelope separately from the apron.
            outline = MultiPoint([(X+x,Z-y) for x,y,z in points
                                  if i or z>=17+EMBED]).convex_hull
            assert outline.hausdorff_distance(expected[i])<.002,(i,outline)
            if i==0:
                for x,y,z in points:
                    if z<17+EMBED:
                        u,v = civil(X+x,Z-y)
                        assert -331.01<u<-309.70 and 34.5<v<47.6 and deck(u)==APRON,(u,v)
            # The convex hull alone would miss a hole or an inverted hip.
            upward = []
            for tri in faces:
                if min(p[2] for p in tri)<(25 if not i else 5.25)+EMBED:
                    continue
                patch = Polygon([(X+x,Z-y) for x,y,z in tri])
                if patch.area>1e-7 and not patch.exterior.is_ccw:
                    upward.append(patch)
            assert expected[i].difference(union_all(upward)).area<.002
            low = MultiPoint([(X+x,Z-y) for tri in faces if min(p[2] for p in tri)<5+EMBED
                              for x,y,z in tri]).convex_hull
            gaps = [low.distance(road) for key,r,road in ROADS]
            assert all(gap>r for gap,(_,r,_) in zip(gaps,ROADS)),(i,gaps)
            print(level,names[i],len(faces),"centreline distances",*[round(d,3) for d in gaps])
            # Horizontal rays to the slots, pavilion, piers and shutter faces.
            tree = BVHTree.FromPolygons(points,[(k,k+1,k+2) for k in range(0,len(points),3)],
                                        all_triangles=True)
            def depth(x,y,h,dx,dy):
                p = frame.native(x,y,h)
                q = frame.native(x+dx,y+dy,h)
                hit = tree.ray_cast(p,tuple(b-a for a,b in zip(p,q)))
                assert hit[0] is not None
                return hit[3]
            if i==0:
                assert depth(.50,12,9,0,-1)-depth(1.44,12,9,0,-1)>.34
                assert depth(-10,5.3,3.6,1,0)-depth(-10,7.60,3.6,1,0)>.55
                assert depth(.5,12,1.3,0,-1)-depth(2.72,12,1.3,0,-1)>.27
                assert depth(-10,2,22,1,0)-depth(-10,2,25.12,1,0)>1.15
                # Across the toe and crest, then through each door reveal.
                samples = [(x,y) for x in (WALK_TOE+.01,-3.65,CREST-.01,CREST+.01,5.14)
                           for y in (FRONT+.05,9.1,9.71)]
                samples.extend((x,y) for l,r in DOORS for x in (l+.08,r-.08)
                               for y in (SILL+.05,FRONT,9.1,9.71))
                for x,y in samples:
                    h = RISE*min(1,(x-WALK_TOE)/(CREST-WALK_TOE))
                    p = frame.native(x,y,h+.1)
                    assert abs(tree.ray_cast(p,(0,0,-1))[3]-.1)<.002,(x,y)
                    assert tree.ray_cast(p,(0,0,1))[3]>1.86,(x,y)
                # From the lock, see through both guards to the glazing and
                # the service doors, with a solid top rail above each gap.
                assert depth(.50,11,3.05,0,-1)>2.4
                if level:
                    assert depth(.50,11,3.31,0,-1)<1.2
                if level==2:
                    assert depth(.50,11,.93,0,-1)>2.7
                    assert depth(.50,11,1.16,0,-1)<1.2
                soffit = tree.ray_cast(frame.native(0,-7,0),(0,0,1))
                assert 17.35<soffit[3]<20
                for y in (2.65,5.3,6.36,7.79):
                    for j in range(RISERS):
                        p = frame.native(TOE+(j+.5)*RUN,y,3)
                        h = tree.ray_cast(p,(0,0,-1))[3]
                        assert abs(3-h-(j+1)*LANDING/RISERS)<.002
                for y in (5.18,5.68,6.33,6.72):
                    for x in (-4.76,-4.1,-3.27,-2.82):
                        p = frame.native(x,y,LANDING+.1)
                        assert abs(tree.ray_cast(p,(0,0,-1))[3]-.1)<.002
                        assert tree.ray_cast(p,(0,0,1))[3]>2.2
                if level:
                    for x in (-14.305,-11.675):
                        p = frame.native(x,-1.94,1)
                        assert abs(tree.ray_cast(p,(0,0,-1))[3]-.855)<.002
            else:
                assert depth(-4,10,1.6,0,-1)-depth(-2,10,1.6,0,-1)>.31
    print("All levels preserve bounds, street clearance and recesses")


def main():
    check()
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    kit.BLEND,kit.GLB = (Path(__file__).with_suffix(ext) for ext in (".blend",".glb"))
    kit.ANGLE,kit.LAT,kit.LON = 0,8.97-Z/110601,-79.52+X/109967
    kit.TITLE = "Cocolí | Watchtower and service roofs"
    kit.CREDIT = ("Open PTY | Cocolí | Original artwork CC BY 4.0. "
                  "Plan © OpenStreetMap contributors, ODbL 1.0. See cocolitorre.sources.json")
    kit.PALETTE = PALETTE
    kit.setup()
    scene = kit.bpy.context.scene
    scene["BaseMetres"] = APRON-EMBED
    scene["Origin"] = "X east | Y north | Z up | estimated deck 28.50 m, embed 0.16 m"
    scene["Survey"] = ("Z3 #1583 | w516774940 v1, w516772989 v1, w516773005 v1 | "
                       "Commons 169919323, 169919238 | identity and dimensions inferred")
    for i,name in enumerate(GROUPS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location,view.view_distance = (5,-20,14),94
    shaft()
    terrace()
    service_walk()
    entrance()
    staircase()
    forecourt()
    planter()
    lantern()
    crown()
    for i,frame in enumerate(HALLS):
        service_walls(i,frame)
        hipped_roof(i,frame)
    check()
    kit.save_reopen()
    mesh = list(kit.geometry())
    verify(mesh)
    check()
    kit.export(mesh)
    print("PLACEMENT",dict(x=X,z=Z,groundM=APRON-EMBED,heightM=round(TIP+EMBED,2)))


if __name__=="__main__":
    main()
