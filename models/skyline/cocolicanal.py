# SPDX-License-Identifier: GPL-3.0-or-later
"""Cocolí · Z3 #1583 · central flight, from upper transition to tide.

Blender 5.3.1, python -B models/skyline/cocolicanal.py
Original Open PTY artwork CC BY 4.0. Plan © OpenStreetMap contributors,
ODbL 1.0. Projected Geofabrik Panamá 2026-12-26 coordinates in metres.
See cocolicanal.sources.json for the separate reference credits.

Commons 169919238 and 169919323 inform the apron, yellow bollards and
edges, grouped lamps, metal beds, posts and rails. Concealed gate faces,
openings, spacing, colours, all heights and static levels are artistic
estimates. No operating sequence, internal layout or access is implied.
"""
from math import ceil, cos, sin, tau
from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import point as kit
from cocoli_site import X, Z, JOIN, KNOTS, civil, deck, world

BASE = -1.0
GROUPS = ("Water stages and tapers", "Basin wall", "Southwest wall",
          "Rolling leaves", "Raised crossings", "Quay fittings", "Floodlights")
PALETTE = {
    "Upper": ("Glass", "437f83"), "Pool": ("Glass", "41797c"),
    "Lower": ("Glass", "447f84"), "Tide": ("Glass", "4a8390"),
    "Reflection": ("Glass", "356b70"),
    "Form": ("Concrete", "aba699"), "Salt": ("Concrete", "c0b8a8"),
    "Apron": ("Concrete", "a39d91"), "Joint": ("Concrete", "736e64"),
    "Damp": ("Concrete", "657271"), "Pocket": ("Concrete", "343e41"),
    "Lip": ("Concrete", "d2caba"), "Bed": ("Metal", "506063"),
    "Leaf": ("Paint", "417568"), "Reveal": ("Metal", "243938"),
    "Stiffener": ("Paint", "709887"), "Crown": ("Paint", "89ae97"),
    "Pavement": ("Concrete", "7c7974"), "Zinc": ("Metal", "bdc6c2"),
    "Rubber": ("Paint", "323b40"), "Ochre": ("Paint", "e49020"),
    "Safety": ("Paint", "ffbd23"), "Enamel": ("Paint", "eee9da"),
    "Lamp": ("Glass", "fff1c7"), "Red": ("Paint", "b0392d"),
}

# Exact east/south vertices of w424792996 v10, excluding the closing repeat.
RING = [civil(x,z) for x,z in (
    (-7984.352,-1753.889), (-7967.065,-1733.107), (-7694.270,-1384.183),
    (-7676.840,-1360.768), (-7402.506,-1012.906), (-7384.174,-990.056),
    (-7115.657,-643.786), (-7099.063,-623.801), (-7056.033,-565.658),
    (-7051.898,-560.072), (-7029.739,-578.642), (-7010.649,-594.635),
    (-7056.615,-657.689), (-7072.912,-677.542), (-7341.298,-1022.727),
    (-7359.410,-1045.887), (-7633.777,-1394.944), (-7651.174,-1417.750),
    (-7926.135,-1764.993), (-7943.983,-1785.111), (-7946.061,-1787.456),
    (-7946.644,-1785.631), (-7965.603,-1772.514), (-7985.364,-1757.129),
    (-7987.420,-1757.572))]
# Across v from the basin bank. At the head two ways bound one leaf.
HEAD = RING[20:25]  # w424792994 v4
TRACES = [
    [RING[19], civil(-7963.491,-1769.992), RING[0]],  # w1181212814 v1
    [RING[18], civil(-7946.248,-1749.321), RING[1]],  # w424792985 v3
    [RING[17], civil(-7673.211,-1400.585), RING[2]],  # w424792982 v3
    [RING[16], civil(-7655.287,-1377.878), RING[3]],  # w424792987 v3
    [RING[15], civil(-7380.677,-1029.607), RING[4]],  # w424792983 v3
    [RING[14], civil(-7362.500,-1006.569), RING[5]],  # w424792991 v3
    [RING[13], civil(-7093.817,-661.040), RING[6]],  # w424792989 v3
    [RING[12], RING[7]],                              # w846989478 v1
]
ROADS = [
    (civil(-7943.268,-1787.113), civil(-7987.882,-1752.595)),  # w1286110502 v1
    (civil(-7926.311,-1767.979), civil(-7972.992,-1731.326)),  # w1286110503 v1
]
# Illustrative levels between the leaves, including the short interspaces.
STAGES = (26., 24.5, 23., 19., 15., 10.5, 6., 3.4, .58)
# Display surface at the upstream cut is about 9.88–10.20 m across the
# flared throat (5 m project grid, modified Copernicus GLO-30). Leave a
# small allowance above it. The outermost strips keep the common grade.
APPROACH = [(-805., 30., 10.38), (-797., 29.6, 11.15), (-780., 28., 16.8),
            (-760., 26.8, 24.6), (-750., 26., STAGES[0])]
SIDES = (-1, 1)


def check():
    for p in (ROOT.parents[1]/".cache/PAUSE", Path(os.getenv("OPEN_PTY_PAUSE",".cache/PAUSE"))):
        if p.exists() or p.is_symlink():
            raise SystemExit("Project paused")


class Part(kit.Part):
    """Work in civil metres and reverse the south-positive plan for Blender."""
    def face(self, colour, *pts):
        def local(u,v,h):
            x,z = world(u,v)
            return x-X, Z-z, h-BASE
        super().face(colour, *(local(*p) for p in reversed(pts)))

    def block(self, colour, u,v, length,width, low,high, cap=None):
        self.box(colour,u-length/2,u+length/2,v-width/2,v+width/2,low,high,cap)

    def strip(self, colour, u,v, length,width, h):
        a,b = u-length/2,u+length/2
        l,r = v-width/2,v+width/2
        self.face(colour,(a,l,h),(b,l,h),(b,r,h),(a,r,h))

    def round(self, colour, u,v, bottom,top, r,s, n=6):
        def rim(h,radius):
            return [(u+radius*cos(i*tau/n),v+radius*sin(i*tau/n),h) for i in range(n)]
        lo,hi = rim(bottom,r),rim(top,s)
        for i in range(n):
            self.face(colour,lo[i-1],lo[i],hi[i],hi[i-1])
        self.face(colour,*hi)
        self.face(colour,*reversed(lo))


def along(trace,v):
    """Interpolate at a bank offset, extending the first or last tangent."""
    for a,b in zip(trace,trace[1:]):
        if v <= b[1]:
            break
    return a[0]+(b[0]-a[0])*(v-a[1])/(b[1]-a[1])


def bank(side):
    i = 0 if side < 0 else -1
    pts = [(u,side*w) for u,w,_ in APPROACH]
    pts += [t[i] for t in [HEAD,*TRACES]]
    pts += [RING[11]] if side < 0 else RING[8:10]
    return pts+[(800.,pts[-1][1])]


BANK = {s:bank(s) for s in SIDES}


def edge(s,u):
    return along([(v,x) for x,v in BANK[s]],u)


def faces_for_gate(i):
    """Fit both ends to the actual oblique banks, including the flared toe."""
    trace = TRACES[i]
    def shifted(d):
        line = [(u+d,v) for u,v in trace]
        for s,j in ((-1,0),(1,-1)):
            u = line[j][0]
            for _ in range(4):
                v = edge(s,u)
                u = along(trace,v)+d
            assert abs(v-edge(s,u))<1e-6
            line[j] = u,v
        return line
    if i==0:
        return HEAD,trace
    if i==1:
        return shifted(-4.9),trace
    return shifted(-3.15),shifted(3.15)


def water():
    part = Part(1,"Upper approach · taper above display grade")
    for (a,w,h),(b,t,k) in zip(APPROACH,APPROACH[1:]):
        part.face("Upper",(a,-w,h),(b,-t,k),(b,t,k),(a,w,h))
    a,w,h = APPROACH[0]
    kit.wall(part,"Reflection",(a,w),(a,-w),BASE,h)
    u,w,h = APPROACH[-1]
    part.face("Upper",(u,-w,h),*((*p,h) for p in HEAD),(u,w,h))
    part.finish()
    for i in range(1,len(TRACES)):
        left,right = faces_for_gate(i-1)[1],faces_for_gate(i)[0]
        h = STAGES[i]
        name = f"Chamber {i//2}" if i%2 == 0 else f"Between leaves {(i+1)//2}"
        pool = Part(1,name)
        # Shadow under each projection. The water meets both faces
        # exactly, so the higher surface never passes through the leaf.
        def inner(line,du):
            a,b = line[0][0]+du,line[-1][0]+du
            return [(a,edge(-1,a)),(b,edge(1,b))]
        a,b = inner(left,1.4),inner(right,-1.4)
        for start,end,finish in ((left,a,"Reflection"),
                                 (a,b,("Upper","Pool","Lower","Tide")[i//2]),
                                 (b,right,"Reflection")):
            ring = [*end,*reversed(start)]
            pool.face(finish,*((*p,h) for p in ring))
        pool.finish()
    tide = Part(1,"Tidal outlet · mapped cut and short return")
    h = STAGES[-1]
    tide.face("Tide",*( (*RING[i],h) for i in (12,11,10,9,8,7) ))
    for p,q in zip(RING[9:11],RING[10:12]):
        tide.face("Tide",(*q,h),(800.,q[1],.12),(800.,p[1],.12),(*p,h))
    kit.wall(tide,"Reflection",(800.,RING[11][1]),(800.,RING[9][1]),BASE,.12)
    tide.finish()


def wet(u):
    if u <= APPROACH[-1][0]:
        return along([(h,x) for x,_,h in APPROACH],u)
    return STAGES[sum(u >= t[0][0] for t in TRACES)]


def beam(part, colour, line, offset, low, high, width):
    """Continuous transverse section with caps only at the outer ends."""
    def section(u,v):
        l,r = u+offset-width/2,u+offset+width/2
        return [(l,v,low),(r,v,low),(r,v,high),(l,v,high)]
    a = section(*line[0])
    part.face(colour,*a)
    for p in line[1:]:
        b = section(*p)
        for j in range(4):
            part.face(colour,a[j-1],b[j-1],b[j],a[j])
        a = b
    part.face(colour,*reversed(a))


def span(part, colour, a,b, low,high, width):
    beam(part,colour,[a,b],0,low,high,width)


def rail(part, a,b, h, spacing=2.55):
    for lift,size in ((.59,.045),(1.08,.065)):
        if abs(b[1]-a[1]) < .001:
            part.box("Zinc",a[0],b[0],a[1]-size/2,a[1]+size/2,h+lift,h+lift+size)
        else:
            span(part,"Zinc",a,b,h+lift,h+lift+size,size)
    n = ceil(max(abs(a[0]-b[0]),abs(a[1]-b[1]))/spacing)
    for j in range(n+1):
        u,v = kit.mix(a,b,j/n)
        part.block("Zinc",u,v,.071,.071,h-.03,h+1.09)


def crossing(i, trace):
    road = Part(5,f"w{1286110502+i} · service pavement")
    kerb = Part(5,f"Mid Crossing {i+1} · kerbs and edge paint")
    trim = Part(5,f"Near Crossing {i+1} · stanchions and joints")
    def axis(v,d=0):
        return along(trace,v)+d,v
    # 4 m clear ribbon, 50 mm above the apron at v = ±34. Support the shoulders
    # over the leaf and keep the last metres free of obstructions.
    span(road,"Pavement",axis(-JOIN),axis(JOIN),28.5,28.55,4.)
    span(road,"Bed",axis(-29.5),axis(29.5),28.19,28.5,4.82)
    for s in SIDES:
        d = s*2.17
        span(kerb,"Safety",axis(-29.3,d),axis(29.3,d),28.48,28.73,.34)
        span(kerb,"Enamel",axis(-33.95,s*1.81),axis(33.95,s*1.81),28.55,28.568,.105)
        rail(trim,axis(-29.1,d),axis(29.1,d),28.73)
        for v in (-28.86,28.86):
            u,_ = axis(v,d)
            trim.block("Enamel",u,v,.24,.26,28.7,29.74)
            trim.block("Red",u,v,.25,.27,29.42,29.58)
        u,v = axis(s*26.5)
        trim.block("Bed",u,v,3.98,.19,28.54,28.58)
    for p in road,kerb,trim:
        p.finish()


def gate(i,trace):
    """One transverse slab per position. Preserve the bends of both head ways."""
    label = f"{1+i//2}{'AB'[i%2]}"
    body = Part(4,"Rolling gate "+label)
    web = Part(4,"Mid Gate "+label+" · frame and crown")
    fittings = Part(4,"Near Gate "+label+" · rails, guides and plate joints")
    road = i < 2
    level = deck(trace[0][0])
    top = level - (.28 if road else .11)
    low = min(STAGES[i:i+2])-.65
    start,end = trace[0][1],trace[-1][1]
    front,back = faces_for_gate(i)
    # Carry the end faces to the concrete returns. Keep the mapped
    # intermediate nodes, including the short jogs beneath bridge one.
    for s,line in zip(SIDES,(front,back)):
        h = STAGES[i+(s>0)]
        for p,q in zip(line,line[1:]):
            kit.wall(body,"Leaf",*( (p,q) if s>0 else (q,p) ),low,top)
        beam(body,"Crown",line,s*.065,top-.46,top+.04,.19)
        beam(web,"Reveal",line,s*.035,h-.11,h+.24,.10)
        if top-h > 4:
            beam(web,"Stiffener",line,s*.078,(top+h)/2-.14,(top+h)/2+.14,.18)
        # Deep vertical webs step out past the darker plate, with a
        # narrow outer flange. No radial hinges or central break.
        for j in range(13):
            v = start+1.9+(end-start-3.8)*j/12
            u = along(line,v)
            web.block("Stiffener",u+s*.145,v,.34,.24,h-.18,top-.15)
            fittings.block("Crown",u+s*.32,v,.065,.41,h-.12,top-.22)
    # Both wall lines can change tangent at the trace. Split the end
    # caps there too, closing even the small wedges along the quay.
    basin = [front[0],back[0]] if road else [front[0],trace[0],back[0]]
    west = [back[-1],front[-1]] if road else [back[-1],trace[-1],front[-1]]
    ring = basin+back[1:-1]+west+list(reversed(front[1:-1]))
    body.face("Bed",*((*p,top) for p in ring))
    body.face("Reveal",*((*p,low) for p in reversed(ring)))
    for ends in basin,west:
        for p,q in zip(ends,ends[1:]):
            kit.wall(body,"Bed",p,q,low,top)

    if not road:
        # Raised side walks flank one continuous recessed centre.
        for s in SIDES:
            beam(body,"Stiffener",trace,s*2.17,top-.035,top+.11,1.83)
            beam(web,"Safety",trace,s*2.93,top+.095,top+.265,.19)
            beam(web,"Zinc",trace,s*.97,top-.01,top+.052,.14)
        beam(web,"Reveal",trace,0,top-.018,top+.021,1.51)
        for s in SIDES:
            # Stop before the narrow southwest tail at the lower pair.
            v1,v2 = start+.48,min(29.84,end-.48)
            rail(fittings,(along(trace,v1)+s*2.93,v1),
                 (along(trace,v2)+s*2.93,v2),top+.265,3.15)
        for j in range(18):
            v = start+(end-start)*(j+.5)/18
            u = along(trace,v)
            fittings.block("Bed" if j%3 else "Zinc",u,v,1.32,1.99,top+.01,top+.06)
            for s in SIDES:
                fittings.strip("Bed",u+s*2.04,v,1.48,.062,top+.127)
        for v in (start+1.5,end-1.5):
            u = along(trace,v)
            web.block("Reveal",u,v,4.95,.79,top+.05,top+.30)
            web.block("Safety",u,v,4.42,.53,top+.30,top+.43)
            for s in SIDES:
                fittings.block("Bed",u+s*1.48,v,.74,.62,top+.41,top+.89,"Zinc")
    for part in body,web,fittings:
        part.finish()


# Bay centres deliberately avoid grade breaks, raised crossings and gates.
LADDERS = (-655.,-488.,-317.,-169.,41.,174.,309.,488.,637.,757.)
REACHES = ((-675.,-270.),(-204.,203.),(270.,670.))


def ladder(rungs, s,u):
    v = edge(s,u)
    h,k = wet(u),deck(u)
    for d in (-.31,.31):
        rungs.block("Zinc",u+d,v+s*.33,.066,.083,h-.15,k+.62)
        rungs.block("Safety",u+d,v+s*.58,.085,.58,k+.55,k+.64)
        rungs.block("Safety",u+d,v+s*.83,.082,.082,k-.03,k+.56)
    for j in range(ceil((k-h)/.325)):
        z = k-.23-j*.325
        rungs.block("Zinc",u,v+s*.32,.65,.076,z,z+.041)


def quay(s):
    """Section loft with vertical returns at real cuts in the coping."""
    ladders = [u for u in LADDERS if abs(edge(s,u)) < 29.]
    col = 2 if s < 0 else 3
    side = "basin" if s < 0 else "west"
    body = Part(col,"Retaining wall and apron · "+side)
    lip = Part(col,"Mid Capping and rubbing strips · "+side)
    steps = Part(col,"Near Ladder irons · "+side)
    detail = Part(col,"Near Joints and edge paint · "+side)
    cuts = sorted({-732.,-690.} | {u for u,v in BANK[s]} | {u for u,h in KNOTS} |
                  {u+d for u in ladders for d in (-.64,.64)})
    outer = s*JOIN
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
        h,k = deck(a),deck(b)
        notch = any(abs((a+b)/2-u)<.01 for u in ladders)
        d = .74 if notch else 0.
        p,q = edge(s,a)+s*d,edge(s,b)+s*d
        def skin(part,colour,*points):
            part.face(colour,*(points if s>0 else reversed(points)))
        skin(body,"Apron",(a,p,h),(b,q,k),(b,outer,k),(a,outer,h))
        skin(body,"Form",(a,outer,h),(b,outer,k),(b,outer,BASE),(a,outer,BASE))
        skin(body,"Pocket" if notch else ("Form" if i%3 else "Salt"),
             (a,p,BASE),(b,q,BASE),(b,q,k),(a,p,h))
        skin(body,"Damp",(a,outer,BASE),(b,outer,BASE),(b,q,BASE),(a,p,BASE))
        if i == 0:
            skin(body,"Form",(a,outer,BASE),(a,p,BASE),(a,p,h),(a,outer,h))
        if b == 800:
            skin(body,"Form",(b,q,BASE),(b,outer,BASE),(b,outer,k),(b,q,k))
        if notch:
            z = wet(a)
            skin(body,"Reflection",(a,p-s*d,z),(b,q-s*d,z),(b,q,z),(a,p,z))
            for x,y,f in ((a,p,1),(b,q,-1)):
                pts = [(x,y-s*d,BASE),(x,y,BASE),(x,y,h),(x,y-s*d,h)]
                skin(body,"Joint",*(pts if f>0 else reversed(pts)))
            ladder(steps,s,(a+b)/2)
            continue
        # Graded ribbons on the water face. Stop clear of both roads.
        if a < -690 and b > -732:
            continue
        def band(part,colour,inset,depth,lo,hi):
            va,vb = p+s*inset,q+s*inset
            skin(part,colour,(a,va,h+lo),(b,vb,k+lo),(b,vb,k+hi),(a,va,h+hi))
            skin(part,colour,(a,va,h+hi),(b,vb,k+hi),
                 (b,vb+s*depth,k+hi),(a,va+s*depth,h+hi))
            skin(part,colour,(a,va+s*depth,h+lo),(b,vb+s*depth,k+lo),
                 (b,vb,k+lo),(a,va,h+lo))
            if lo >= 0 or hi > 0:
                skin(part,colour,(a,va+s*depth,h+hi),(b,vb+s*depth,k+hi),
                     (b,vb+s*depth,k+lo),(a,va+s*depth,h+lo))
            for x,y,z,f in ((a,va,h,-1),(b,vb,k,1)):
                if x not in (-805.,-732.,-690.,800.) and not any(
                        abs(abs(x-u)-.64)<.001 for u in ladders):
                    continue
                pts = [(x,y,z+lo),(x,y+s*depth,z+lo),
                       (x,y+s*depth,z+hi),(x,y,z+hi)]
                skin(part,colour,*(pts if f>0 else reversed(pts)))
        band(lip,"Lip",-.13,.69,-.4,.074)
        band(lip,"Rubber",-.22,.24,-1.05,-.65)
        band(detail,"Safety",.38,.13,.074,.096)
        # Dark tide mark independent of the top grade.
        if a >= -690 and b < 800:
            z = wet((a+b)/2)
            skin(lip,"Damp",(a,p-s*.023,z-.06),(b,q-s*.023,z-.06),
                 (b,q-s*.023,z+.47),(a,p-s*.023,z+.47))
    for a,b in REACHES:
        for j in range(1,42):
            u = a+(b-a)*j/42
            v = edge(s,u)
            z = deck(u)
            if min(abs(u-x) for x in ladders) < 1.25:
                continue
            # Carry each form joint over the concrete cap return.
            # A clear margin at the outer seam leaves the deck grade exact.
            inner,outer = sorted((v+s*.62,s*(JOIN-.22)))
            detail.face("Joint",(u-.027,inner,deck(u-.027)+.014),
                        (u+.027,inner,deck(u+.027)+.014),
                        (u+.027,outer,deck(u+.027)+.014),
                        (u-.027,outer,deck(u-.027)+.014))
            kit.wall(detail,"Joint",(u-s*.026,v-s*.03),(u+s*.026,v-s*.03),wet(u)+.44,z-.36)
            if j%3 == 0:
                for d in (-.26,.26):
                    lip.block("Rubber",u+d,v-s*.095,.33,.29,wet(u)-.08,z-.53)
    for part in body,lip,steps,detail:
        part.finish()


def furniture():
    mooring = Part(6,"Mid Amber mooring heads")
    iron = Part(6,"Near Mooring shoes and bolts")
    beds = Part(6,"Mid Terminal beds and posts")
    rails = Part(6,"Near End barriers and rails")
    for s in SIDES:
        for a,b in REACHES:
            for j in range(10):
                u = a+(b-a)*j/9
                if min(abs(x-u) for x in LADDERS)<2:
                    u += 3.2
                v = edge(s,u)+s*1.04
                if abs(v)>29.58:
                    continue
                z = deck(u)
                mooring.round("Ochre",u,v,z-.07,z+.34,.29,.18)
                mooring.round("Safety",u,v-s*.06,z+.33,z+.49,.32,.26)
                iron.block("Safety",u,v,.84,.68,z-.045,z+.07)
                for d in SIDES:
                    iron.strip("Bed",u+d*.33,v,.09,.12,z+.087)
        for i,t in enumerate(TRACES):
            u = t[0 if s<0 else -1][0]
            z = deck(u)
            # Short rail sections return along the lip on either side
            # of the crossings. The southwest end narrows into the wall.
            for d in SIDES:
                a,b = sorted((u+d*5.6,u+d*10.4))
                v = edge(s,(a+b)/2)+s*.76
                if abs(v) < 29.88:
                    rail(rails,(a,v),(b,v),z)
            if i<2:
                continue
            v = edge(s,u)+s*1.61
            if abs(v)>29.24:
                continue
            beds.block("Bed",u,v,5.46,1.21,z-.04,z+.13)
            for d in SIDES:
                x = u+d*1.72
                beds.block("Pocket",x,v,.92,.78,z+.115,z+.53,"Zinc")
                beds.round("Enamel",x,v,z+.5,z+3.42,.154,.119)
                rails.round("Zinc",x,v,z+3.39,z+3.53,.16,.12)
                rails.block("Bed",x+.17,v,.055,.072,z+.43,z+3.34)
                for h in (.79,2.13,3.02):
                    rails.block("Zinc",x+.14,v,.19,.13,z+h,z+h+.069)
            for j in range(11):
                rails.strip("Zinc",u+.17*(j-5),v,.058,1.13,z+.15)
    for p in mooring,iron,beds,rails:
        p.finish()


def lights():
    masts = Part(7,"Floodlight columns and headstocks")
    heads = Part(7,"Mid Grouped shades and lenses")
    trim = Part(7,"Near Mast collars and lamp housings")
    # Fit clusters over the lip. Even the outboard arms stop before
    # the v=30 service corridor. Keep the entire silhouette at distance.
    for s in SIDES:
        for u in (-744.,-608.,-423.,-278.,-187.,-10.,144.,278.,472.,625.,737.):
            v = edge(s,u)+s*1.63
            if abs(v)>28.84:
                continue
            h = deck(u)
            z = h+17.8
            masts.round("Zinc",u,v,h-.05,z,.195,.093)
            masts.block("Bed",u,v,2.98,.22,z-.36,z-.18)
            masts.block("Zinc",u,v,.48,.39,z-.18,z+.18)
            heads.block("Joint",u,v,.71,.71,h-.06,h+.22)
            trim.round("Bed",u,v,h+.19,h+.39,.29,.23)
            trim.block("Bed",u,v+s*.18,.17,.12,h+.77,h+1.36)
            for d in (-1.34,-.76,.76,1.34):
                heads.round("Lamp",u+d,v,z-.65,z-.52,.204,.278)
                heads.round("Zinc",u+d,v,z-.52,z-.31,.285,.135)
                trim.round("Bed",u+d,v,z-.32,z-.09,.13,.115)
    for p in masts,heads,trim:
        p.finish()


def verify(mesh):
    """Check every tier against the civil frame after the native round trip."""
    from mathutils.bvhtree import BVHTree
    counts = []
    for tier in range(3):
        faces = [pts for pts,_,_,lod in mesh if lod<=tier]
        counts.append(len(faces))
        verts = [p for tri in faces for p in tri]
        plan = [civil(x+X,Z-y) for x,y,_ in verts]
        assert all(-805.001<=u<=800.001 and abs(v)<=JOIN+.001 for u,v in plan)
        assert all(h+BASE<=deck(u)+.28 for (u,v),(_,_,h) in zip(plan,verts)
                   if abs(v)>30.001)
        assert min(p[2] for p in verts)==0
        assert abs(max(p[2] for p in verts)+BASE-46.48)<.001
        assert all(any(abs(u-a)<.001 and abs(v-b)<.001 for u,v in plan)
                   for a,b in RING)
        tree = BVHTree.FromPolygons(verts,[(i,i+1,i+2) for i in range(0,len(verts),3)],
                                   all_triangles=True)
        def height(u,v):
            x,z = world(u,v)
            p,n,_,_ = tree.ray_cast((x-X,Z-z,80),(0,0,-1))
            assert p is not None and n.z>.5,(tier,u,v,p,n)
            return p.z+BASE
        for u in (-804.9,-787,-750,-712,-582,-239,-27,235,531,704,781):
            for v in (-19.,0.,19.):
                assert abs(height(u,v)-wet(u))<.002,(u,v,height(u,v))
        # Heights of the highest 5 m display samples in each envelope,
        # including cells touching the cut. Upstream maximum 10.26 at
        # (-7990,-1855). Elsewhere pad by one cell diagonal on all sides.
        for a,b,grade in ((-805,-797,10.26),(-797,-690,10.50),
                          (-690,-251,8.33),(-251,221,1.05),(221,800,0.)):
            for u in range(a,b):
                for v in (-20.,0.,20.):
                    assert height(u+.17,v)>grade+.075
        if tier==0:
            # With all raised trims absent there must still be complete
            # coverage right up to the wall and both ends of each leaf.
            for u in range(-805,800):
                for s in SIDES:
                    for d in (-.01,.01):
                        h = height(u+.137,edge(s,u+.137)+d)
                        assert h>0
            for i in range(8):
                front,back = faces_for_gate(i)
                for s,j in ((-1,0),(1,-1)):
                    for n in range(20):
                        u = kit.mix(front[j],back[j],(n+.5)/20)[0]
                        assert height(u,edge(s,u)-s*.005)>deck(u)-.31
        for s in SIDES:
            for u in range(-804,800,2):
                road = any(abs(u-along(t,s*JOIN))<2 for t in ROADS)
                assert abs(height(u,s*33.99)-deck(u)-(.05 if road else 0))<.002
            # Shoot from the channel into the cut, between the ladder
            # stiles. At the near tier a second ray hits the first rung.
            for u in LADDERS:
                v = edge(s,u)
                if abs(v)>=29:
                    continue
                x,z = world(u,v-s)
                dx,dz = world(u,v)
                def depth(drop):
                    origin = x-X,Z-z,deck(u)-BASE-drop
                    hit,_,_,distance = tree.ray_cast(origin,(dx-x,z-dz,0),3)
                    assert hit is not None
                    return distance-1
                assert abs(depth(.38)-.74)<.002
                assert abs(depth(.21)-(.282 if tier==2 else .74))<.002
        for t in ROADS:
            for v in (-33.99,-26,-11,0,15,27,33.99):
                for d in (-1.96,0,1.96):
                    assert abs(height(along(t,v)+d,v)-28.55)<.002
        for t in TRACES[2:]:
            for v in range(-23,24):
                assert abs(height(along(t,v),v)-deck(t[0][0]))<.6
    assert 0<counts[0]<counts[1]<counts[2]
    print("TRIANGLES",*counts)
    print("PLACEMENT",dict(x=X,z=Z,groundM=BASE,heightM=round(46.48-BASE,3)))


def main():
    check()
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    kit.LAT,kit.LON,kit.ANGLE = 8.97-Z/110601,-79.52+X/109967,0
    kit.BLEND,kit.GLB = Path(__file__).with_suffix(".blend"),Path(__file__).with_suffix(".glb")
    kit.TITLE = "Cocolí · Esclusas"
    kit.CREDIT = ("Open PTY · Cocolí CC BY 4.0. Plan © OpenStreetMap contributors, "
                  "ODbL 1.0. Grade from Copernicus GLO-30. See cocolicanal.sources.json.")
    kit.PALETTE = PALETTE
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Primary OSM feature"] = "w424792996 v10"
    scene["Survey"] = "Z3 #1583 · closed leaves, illustrative water stages, grades and fittings"
    scene["BaseMetres"] = BASE
    scene["Origin"] = f"{BASE} m project grade | X east | Y north | Z up"
    for i,name in enumerate(GROUPS,1):
        kit.COLS[i].name = f"{i:02} {name}"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active
                view.clip_end = 5000
                view.region_3d.view_location = (0,0,17)
                view.region_3d.view_distance = 1140
    water()
    for s in SIDES:
        quay(s)
    for i,t in enumerate(TRACES):
        gate(i,t)
    for i,t in enumerate(ROADS):
        crossing(i,t)
    furniture()
    lights()
    check()
    kit.save_reopen()
    mesh = list(kit.geometry())
    verify(mesh)
    check()
    kit.export(mesh)


if __name__=="__main__":
    main()
