"""Parque Urracá, Bella Vista. Run in the project Blender 5.3.1 environment.
Plan © OpenStreetMap contributors, ODbL 1.0. See urraca.md for sources and grade.
"""
from math import ceil, cos, dist, floor, hypot, pi, sin
from pathlib import Path
from struct import unpack_from
import importlib.util
import json

# Use the existing mesh batching, colour management and round-trip checks.
root = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("park_tools", root / "point.py")
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)
Part = kit.Part
X, Z, BASE = -887., -591., 4.2
kit.ANGLE = 0
kit.LAT, kit.LON = 8.97-Z/110601, -79.52+X/109967
kit.BLEND, kit.GLB = root/"urraca.blend", root/"urraca.glb"
kit.TITLE = "Parque Urracá"
kit.CREDIT = "Plan © OpenStreetMap contributors, ODbL 1.0. Grade derived from Copernicus GLO-30. See urraca.md"
kit.PALETTE = {
    "Clay": ("Concrete","c86a50"), "Chalk": ("Paint","fff5d7"),
    "Path": ("Concrete","e6d7b9"), "Court": ("Paint","28898b"),
    "Key": ("Paint","e69262"), "Grass": ("Paint","76a862"),
    "Turf": ("Paint","62975e"), "Infield": ("Concrete","cf9868"),
    "Lime": ("Paint","9dc259"), "Frond": ("Paint","53894c"),
    "Shade": ("Paint","226552"), "Leaf": ("Paint","367748"),
    "Bark": ("Concrete","745141"), "Screen": ("Metal","286662"),
    "Iron": ("Metal","445760"), "Rain": ("Glass","5389a3"),
    "Beam": ("Concrete","a5b4b5"), "Plaster": ("Concrete","f1e8d1"),
    "Cap": ("Metal","418788"), "Seat": ("Concrete","f5edd9"),
    "Ochre": ("Paint","edac3c"), "Sand": ("Concrete","e5c588"),
    "Lagoon": ("Paint","3183ae"), "Red": ("Paint","c65336")
}
features = json.loads((root/"urraca.plan.json").read_text())["features"]
relief = root.parents[1]/"public/relief"
info = json.loads((relief/"grid.json").read_text())
data = (relief/"heights.bin").read_bytes()
assert info["step"] == 50 and info["bounds"][:2] == [-24000,-42000]


def local(p):
    return p[0]-X, Z-p[1]


def way(number):
    return list(map(local,features[f"w{number}"]["p"]))


def ground(p):
    """Uncut grid inside this block. The scene test checks the edited grade."""
    u, v = (p[0]+X+24000)/50, (Z-p[1]+42000)/50
    i, j = floor(u), floor(v)
    a, b, n = u-i, v-j, info["columns"]
    k = j*n+i

    def sample(d):
        return unpack_from("<H",data,2*(k+d))[0]/10

    h = (sample(0)*(1-a-b)+sample(1)*a+sample(n)*b if a+b < 1 else
         sample(n+1)*(a+b-1)+sample(1)*(1-b)+sample(n)*(1-a))
    return h-BASE


def shift(a,b,f=1):
    return a[0]+b[0]*f, a[1]+b[1]*f


def direction(a,b):
    d = dist(a,b)
    return (b[0]-a[0])/d, (b[1]-a[1])/d


def left(t):
    return -t[1], t[0]


def ccw(ring):
    return ring if sum(a[0]*b[1]-b[0]*a[1] for _,(a,b) in kit.edges(ring))>0 else ring[::-1]


def circle(c,r,n=10):
    return [shift(c,(cos(i*2*pi/n),sin(i*2*pi/n)),r) for i in range(n)]


def bar(part,mat,a,b,width,bottom,top):
    n = left(direction(a,b))
    part.prism(mat,[shift(a,n,-width/2),shift(b,n,-width/2),
                    shift(b,n,width/2),shift(a,n,width/2)],bottom,top)


def track(points,step=7):
    """Subdivide without moving the mapped bends or the ramp end nodes."""
    line = [points[0]]
    for a,b in zip(points,points[1:]):
        count = max(1,ceil(dist(a,b)/step))
        line.extend(kit.mix(a,b,j/count) for j in range(1,count+1))
    return line


def sections(line):
    d = 0
    for i,p in enumerate(line):
        u = direction(line[i-1],p) if i else direction(p,line[1])
        v = direction(p,line[i+1]) if i < len(line)-1 else u
        n = left(shift(u,v))
        scale = max(.65,1+u[0]*v[0]+u[1]*v[1])
        if i:
            d += dist(p,line[i-1])
        yield p,(n[0]/scale,n[1]/scale),d


def path(part,mat,points,width,above,step=7):
    previous = None
    for p,n,_ in sections(track(points,step)):
        a,b = shift(p,n,-width/2),shift(p,n,width/2)
        row = (*a,ground(a)+above),(*b,ground(b)+above)
        if previous:
            part.face(mat,previous[0],*row,previous[1])
        previous = row


def walkways():
    # Both halves share a seam, so miter the complete loop in one pass.
    loop = way(575690046)+way(575690057)[1:]
    lane = Part(1,"Terracotta circuit")
    path(lane,"Clay",loop,2.8,.39)
    lane.finish()
    stripe = Part(1,"Near Centre dashes")
    for a,b in zip(loop,loop[1:]):
        length = dist(a,b)
        for i in range(ceil(length/5)):
            if length-i*5 > 1.6:
                path(stripe,"Chalk",[kit.mix(a,b,i*5/length),kit.mix(a,b,(i*5+1.5)/length)],.09,.425)
    stripe.finish()
    for i in (575690045,575690047,575690051,575690056,585771596,585771597,
              585771598,585771599,585771600,585771601,585771604,585771605,
              586397334,586743467,586743469,586743470):
        walk = Part(1,f"Walk w{i}")
        p = way(i)
        if i == 586397334:
            # Enter at the open toe on w1229740827. The retained w989194045
            # already connects this junction to the last bend of the walk.
            path(walk,"Path",p[-2:],2.1,.32)
            p = [p[0],local((-904,-506.5)),local((-896,-503.9)),local((-886,-504.4)),
                 local((-881,-505.9)),local((-877.35,-507.2)),local((-875.623,-510.401))]
        if i == 575690047:
            # Ease the walk around mapped tree n5597297859.
            p.insert(7,local((-820.8,-592.0)))
        if i in (585771596,585771601):
            p.append(shift(p[-1],direction(*p),1.1))
        path(walk,"Path",p+[p[0]] if i==585771604 else p,2.1,.32 if i==586397334 else .35)
        walk.finish()
    for i,mat,h in ((586743468,"Path",.23),(585771595,"Leaf",.22),(585771602,"Lime",.26)):
        bed = Part(1,f"Courtyard w{i}")
        ring = ccw(way(i))
        bed.face(mat,*[(*p,ground(p)+h) for p in ring])
        bed.finish()


def bridge():
    """Continuous twin curved approaches, slab, fascias, handrails and columns."""
    west,span,east = way(300746728)[::-1],way(300746738),way(300746729)[::-1]
    assert west[-1]==span[0] and span[-1]==east[0]
    a,b,c = (sum(dist(p,q) for p,q in zip(line,line[1:])) for line in (west,span,east))
    # Place the two main piers outside both directions of motor traffic.
    line = west+[kit.mix(*span,8/b),kit.mix(*span,1-8/b)]+east
    h0,h1 = ground(west[0])+.37,ground(east[-1])+.37
    deck = 13.05-BASE

    def height(d):
        return min(deck,h0+(deck-h0)*d/a,h1+(deck-h1)*(a+b+c-d)/c)

    slab = Part(2,"Footbridge over Avenida Balboa")
    piers = Part(2,"Pier bents and abutments")
    rail = Part(2,"Mid Handrails")
    balusters = Part(2,"Near Vertical pickets")
    prev = None
    for i,(p,n,d) in enumerate(sections(line)):
        h = height(d)
        def v(offset,dz):
            return (*shift(p,n,offset),h+dz)
        row = v(-1.46,0),v(1.46,0),v(1.46,-.38),v(-1.46,-.38)
        if i==0 or i==len(line)-1:
            # Small tapered lip extends onto the retaining footway. Avoid
            # leaving a crack at a shared node rounded to tile precision.
            run = direction(line[1],p) if i==0 else direction(line[-2],p)
            tip = shift(p,run,.38)
            left_end,right_end = shift(tip,n,1.05),shift(tip,n,-1.05)
            edge = [(*q,ground(q)+.36) for q in (right_end,left_end)]
            if i==0:
                slab.face("Path",edge[0],row[0],row[1],edge[1])
            else:
                slab.face("Path",row[0],*edge,row[1])
        if prev:
            # A diagonal across the whole mitered quad adds a false bump
            # at bends. Split along the measured profile centreline.
            slab.face("Path",prev[0],row[0],(*p,h),centre)
            slab.face("Path",centre,(*p,h),row[1],prev[1])
            for k,mat in ((1,"Plaster"),(2,"Beam"),(3,"Plaster")):
                j = (k+1)%4
                slab.face(mat,prev[k],row[k],row[j],prev[j])
        prev,centre = row,(*p,h)
        # Anchor a footing at the asset datum on the lowest seaward arc.
        if (i in (4,7,10,13,len(west),len(west)+1) or
            i-len(west) in (3,5,7,9,11)):
            low = 0 if i-len(west)==5 else ground(p)-.32
            assert h-.4 > low
            piers.prism("Beam",circle(p,.46,6),low,h-.36)
            bar(piers,"Plaster",shift(p,n,-1.26),shift(p,n,1.26),.67,h-.77,h-.375)
    slab.finish()
    piers.finish()
    for side in (-1,1):
        previous = None
        for p,n,d in sections(line):
            if d==0:
                # Let pedestrians turn onto the deck before the first picket.
                d = 1.85
                p = shift(p,direction(line[0],line[1]),d)
            h = height(d)
            edge = shift(p,n,side*1.34)
            row = [(*shift(edge,n,f),h+g) for f,g in
                   ((-.065,1.14),(.065,1.14),(.065,1.04),(-.065,1.04),
                    (-.1,.17),(.1,.17),(.1,-.015),(-.1,-.015))]
            if previous:
                for k in range(8):
                    j = (k//4)*4+(k+1)%4
                    rail.face("Cap" if k<4 else "Plaster",previous[k],row[k],row[j],previous[j])
                nposts = ceil(dist(last,edge)/1.75)
                for j in range(nposts):
                    t = j/nposts
                    x,y = kit.mix(last,edge,t)
                    z = last_h+(h-last_h)*t
                    balusters.box("Screen",x-.045,x+.045,y-.045,y+.045,z+.14,z+1.09)
            previous,last,last_h = row,edge,h
    rail.finish()
    balusters.finish()


def fence(part,line,h,r,mat="Screen",spacing=5):
    """Posts rooted individually. Sparse rails leave the park open in profile."""
    prev = None
    for p in track(line,spacing):
        g = ground(p)
        x,y = p
        if (x-r,y-r,g-.12) not in part.points:
            part.box(mat,x-r,x+r,y-r,y+r,g-.12,g+h)
        if prev:
            a,b = prev
            for dy in (.39,h-.09):
                # Avoid a second copy of the whole fence for the back side.
                u,v = shift(a,left(direction(a,p)),.038),shift(p,left(direction(a,p)),.038)
                part.face(mat,(*a,b+dy),(*p,g+dy),(*v,g+dy+.065),(*u,b+dy+.065))
                part.face(mat,(*a,b+dy),(*a,b+dy+.065),(*p,g+dy+.065),(*p,g+dy))
        prev = p,g


def diamond():
    outline = way(575690049)
    turf = Part(3,"Ball field and base paths")
    home = local((-923,-668))
    # Orient the infield between the two straight sides of the mapped fan.
    u = direction(home,local((-871,-644)))
    v = (u[1],-u[0])
    def at(x,y):
        return shift(shift(home,u,x),v,y)
    center = at(18,18)
    ring = ccw(outline)
    for _,(p,q) in kit.edges(ring):
        turf.face("Turf",(*center,ground(center)+.16),(*p,ground(p)+.16),(*q,ground(q)+.16))
    arc = [at(29*cos(i*pi/24),29*sin(i*pi/24)) for i in range(13)]
    turf.face("Infield",*[(*p,ground(p)+.31) for p in ccw([home]+arc)])
    inner = [at(2,2),at(16,2),at(16,16),at(2,16)]
    turf.face("Grass",*[(*p,ground(p)+.39) for p in ccw(inner)])
    turf.finish()
    layout = Part(3,"Mid Bases and foul lines")
    for p in (at(0,0),at(18,0),at(18,18),at(0,18)):
        x,y = p
        layout.box("Chalk",x-.34,x+.34,y-.34,y+.34,ground(p)+.31,ground(p)+.53)
    mound = at(9,9)
    layout.prism("Infield",circle(mound,2.8,12),ground(mound)+.27,ground(mound)+.57)
    for q in (at(55,0),at(0,60)):
        path(layout,"Chalk",[home,q],.17,.44)
    layout.finish()
    screen = Part(3,"Near Backstop and outfield fence")
    fence(screen,outline[:8],1.86,.055,spacing=6)
    fence(screen,[at(-3,8),at(-3,-1),at(-1,-3),at(8,-3)],4.3,.08)
    screen.finish()


def court():
    ring = way(383642879)
    center = kit.mix(ring[0],ring[2],.5)
    u = direction(ring[0],ring[1])
    v = left(u)
    def at(x,y):
        return shift(shift(center,u,x),v,y)
    h = max(map(ground,ring))+.14
    pad = Part(3,"Basketball court")
    pad.prism("Beam",ccw(ring),min(map(ground,ring))-.12,h,"Court")
    pad.finish()
    lines = Part(3,"Mid Court markings")
    goals = Part(3,"Near Basketball standards")
    def stripe(a,b):
        bar(lines,"Chalk",a,b,.10,h+.008,h+.045)
    def arc(c,r):
        pts = circle(c,r,16)
        for _,(a,b) in kit.edges(pts):
            stripe(a,b)
    stripe(at(0,-6),at(0,6))
    arc(center,1.65)
    for side in (-1,1):
        bar(lines,"Key",at(side*12.7,0),at(side*7.4,0),4.6,h+.001,h+.006)
        stripe(at(side*12.7,-6),at(side*12.7,6))
        stripe(at(-12.7,side*6),at(12.7,side*6))
        arc(at(side*7.4,0),1.65)
        pole = at(13.0*side,0)
        goals.prism("Iron",circle(pole,.12,6),h,h+3.56)
        bar(goals,"Iron",pole,at(11.9*side,0),.13,h+3.42,h+3.54)
        bar(goals,"Chalk",at(11.9*side,-.93),at(11.9*side,.93),.085,h+2.94,h+4.06)
        rim = circle(at(11.59*side,0),.255,10)
        for _,(a,b) in kit.edges(rim):
            bar(goals,"Red",a,b,.048,h+3.03,h+3.1)
    lines.finish()
    goals.finish()


def pavilion():
    ring = ccw(way(575690053))
    h = max(map(ground,ring))+.19
    shell = Part(4,"Pavilion w575690053")
    low = min(map(ground,ring))-.15
    shell.face("Beam",*[(*p,low) for p in reversed(ring)])
    shell.face("Cap",*[(*p,h+3.47) for p in ring])
    for _,(a,b) in kit.edges(ring):
        kit.wall(shell,"Beam",a,b,low,h)
        kit.wall(shell,"Rain",a,b,h,h+3.18)
        kit.wall(shell,"Plaster",a,b,h+3.18,h+3.47)
    shell.finish()
    shade = Part(4,"Mid Pavilion fins")
    for _,(a,b) in kit.edges(ring):
        n = left(direction(a,b))
        length = dist(a,b)
        for i in range(ceil(length/2.6)):
            p = kit.mix(a,b,i/ceil(length/2.6))
            bar(shade,"Plaster",shift(p,n,-.16),shift(p,n,.05),.17,h-.06,h+3.33)
        bar(shade,"Seat",shift(a,n,-.17),shift(b,n,-.17),.52,h+3.07,h+3.24)
    shade.finish()


def play():
    for i,number in enumerate((575690044,575690054)):
        pad = Part(5,f"Playground w{number}")
        ring = ccw(way(number))
        pad.face(("Sand","Key")[i],*[(*p,ground(p)+.16) for p in ring])
        pad.finish()
        x,y = local(((-959,-540),(-933,-536))[i])
        h = ground((x,y))+.16
        part = Part(5,f"Near Play deck w{number}")
        for u in (-1.,1.):
            for v in (-1.,1.):
                part.box("Iron",x+u-.07,x+u+.07,y+v-.07,y+v+.07,h-.32,h+3.3)
        part.box("Lagoon",x-1.16,x+1.16,y-1.16,y+1.16,h+1.35,h+1.52)
        for _,(p,q) in kit.edges(circle((x,y),2.05,4)):
            part.face(("Red","Lagoon")[i],(*p,h+3.29),(*q,h+3.29),(x,y,h+4.25))
        for step in range(6):
            z = h+step*.25
            x0 = x-2.96+.3*step
            part.box("Ochre",x0,x0+.302,y-.68,y+.68,z+.15,z+.25)
        for dy in (-.62,.62):
            part.box("Iron",x-2.9,x-2.77,y+dy-.055,y+dy+.055,h-.2,h+.21)
        part.face("Ochre",(x+1,y-.57,h+1.52),(x+4.65,y-.57,h+.12),
                  (x+4.65,y+.57,h+.12),(x+1,y+.57,h+1.52))
        part.finish()
    ring = way(575690048)
    lawn = Part(5,"Dog run")
    lawn.face("Grass",*[(*p,ground(p)+.09) for p in ccw(ring)])
    lawn.finish()
    rail = Part(5,"Near Dog run with path entrances")
    entries = [way(j)[-1] for j in (585771596,585771601)]
    openings = 0
    for _,(p,q) in kit.edges(ring):
        # The two paths terminate on a single fence segment.
        axis = direction(p,q)
        gates = []
        for e in entries:
            along = (e[0]-p[0])*axis[0]+(e[1]-p[1])*axis[1]
            if 0<along<dist(p,q) and dist(e,shift(p,axis,along))<.45:
                gates.append(along)
        gates.sort()
        start = 0
        for gate in gates:
            assert start < gate-1.4 and gate+1.4 < dist(p,q)
            fence(rail,[shift(p,axis,start),shift(p,axis,gate-1.4)],1.25,.04)
            start = gate+1.4
            openings += 1
        fence(rail,[shift(p,axis,start),q],1.25,.04)
    assert openings==2
    rail.finish()


def furniture():
    s = local(features["n2472924950"]["p"])
    u = (.788,.616)
    v = left(u)
    h = ground(s)
    shelter = Part(6,"Mid Parque Urracá bus stop")
    def at(a,b=0):
        return shift(shift(s,u,a),v,b)
    bar(shelter,"Path",at(-3),at(3),2.05,h-.19,h+.38)
    bar(shelter,"Cap",at(-3),at(3),2.2,h+3.11,h+3.3)
    bar(shelter,"Rain",at(-2.32,.82),at(2.32,.82),.13,h+.61,h+2.98)
    for x in (-2.35,0,2.35):
        bar(shelter,"Iron",at(x,.7),at(x,.89),.14,h+.34,h+3.16)
    bar(shelter,"Seat",at(-1.8,.36),at(1.8,.36),.49,h+.75,h+.89)
    for x in (-1.45,1.45):
        bar(shelter,"Iron",at(x,.15),at(x,.58),.13,h+.36,h+.79)
    shelter.finish()
    street = Part(6,"Near Paving, bin and stop furniture")
    bar(street,"Ochre",at(-2.79,-.78),at(2.79,-.78),.28,h+.38,h+.402)
    street.prism("Screen",circle(at(-2.6,.11),.24,7),h+.38,h+1.18,"Iron")
    street.prism("Iron",circle(at(2.64,-.2),.07,6),h+.38,h+3.1)
    bar(street,"Lagoon",at(2.36,-.2),at(2.92,-.2),.1,h+2.27,h+2.88)
    for number in (585771597,575690045,586743469,585771598,585771605,575690051):
        line = way(number)
        p,q = max(zip(line,line[1:]),key=lambda ends:dist(*ends))
        axis = direction(p,q)
        m = shift(kit.mix(p,q,.5),left(axis),2.0)
        y = ground(m)
        bar(street,"Seat",shift(m,axis,-1.28),shift(m,axis,1.28),.56,y+.42,y+.57)
        for d in (-.87,.87):
            c = shift(m,axis,d)
            bar(street,"Beam",shift(c,axis,-.1),shift(c,axis,.1),.45,y-.14,y+.43)
    street.finish()


def trees():
    # The first six trunk centres are OSM nodes. These extra positions are
    # illustrations in open grass, chosen after buffering paths and courts.
    extra = [(-912,-564),(-928,-561),(-883,-563),(-876,-557),(-844,-570),
             (-925,-587),(-956,-564),(-840,-580),(-887,-551),(-867,-586),
             (-913.8,-583),(-841.7,-558.9),(-821.7,-574.3),(-859.6,-605.7),
             (-856.9,-643.6),(-860.4,-553.6),(-873,-533.4),(-849.4,-621.4),
             (-968.2,-520.4),(-949.2,-515.7),(-925.5,-683.8),(-936.3,-512.5),
             (-874.3,-573.9),(-889.7,-600.5),(-811.5,-592.5),(-914.5,-678.2),
             (-851.4,-578.6),(-923.9,-509.4),(-873.2,-608.4),(-843.1,-635.6),
             (-949.7,-546.5),(-920.1,-538.8)]
    mapped = [f["p"] for k,f in features.items() if k.startswith("n") and k!="n2472924950"]
    assert len(mapped)==6
    for i,pt in enumerate(mapped+extra):
        p = local(pt)
        g = ground(p)
        size = 1 if i==2 else .52+.453*((i*7)%13)/13
        tier = "" if i<6 or i%3==0 else "Mid "
        tree = Part(7,tier+("Mapped" if i<6 else "Inferred")+f" tree {i+1:02}")
        tree.prism("Bark",circle(p,.32*size,5),g-.12,g+6.8*size)
        crown(tree,p,size,g,i)
        tree.finish()
        twigs = Part(7,f"Near Split crown {i+1:02}")
        for j in (0,1):
            angle = i*1.12+j*2.83
            arm = (cos(angle),sin(angle))
            centre = shift(p,arm,3*size)
            crown(twigs,centre,.54*size,g+(2.6+j*.89)*size,i+j+2)
            for _,(a,b) in kit.edges(circle(p,.18*size,4)):
                twigs.face("Bark",(*a,g+2.8*size),(*b,g+2.8*size),(*centre,g+6.4*size))
        twigs.finish()


def crown(tree,p,r,g,i):
    ring = circle(p,4.35*r,7)
    top = circle(shift(p,(.54,-.58),r),2.82*r,7)
    mat = ("Leaf","Frond","Shade","Leaf","Frond")[i%5]
    for j in range(7):
        a,b = ring[j-1],ring[j]
        u,v = top[j-1],top[j]
        z = g+7.15*r
        tree.face("Shade",(*b,z),(*a,z),(*p,g+4.62*r))
        tree.face(mat,(*a,z),(*b,z),(*v,z+2.6*r),(*u,z+2.6*r))
        tree.face("Lime" if i%5==0 else "Frond",(*u,z+2.6*r),(*v,z+2.6*r),(*p,g+11.32*r))


def build():
    assert kit.bpy.app.background and kit.bpy.app.version[:3]==(5,3,1)
    kit.setup()
    scene = kit.bpy.context.scene
    scene["Origin"] = "Local datum 4.20 m EGM2008 | X east | Y north | Z up"
    scene["Survey"] = "OSM w73319743 v4 | paths on estimated terrain | heights illustrative"
    for screen in kit.bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location, view.view_distance = (0,-8,4),290
    for i,label in enumerate(("Paths","Balboa crossing","Sports","Pavilion",
                              "Play and dog run","Street furniture","Canopy"),1):
        kit.COLS[i].name=f"{i:02} {label}"
    for builder in (walkways,bridge,diamond,court,pavilion,play,furniture,trees):
        builder()
    kit.save_reopen()
    mesh = list(kit.geometry())
    for level in range(3):
        pts = [p for tri,_,_,lod in mesh if lod<=level for p in tri]
        print("LOD",level,len(pts)//3,"triangles",min(p[2] for p in pts),max(p[2] for p in pts))
    kit.export(mesh)


if __name__=="__main__":
    build()
