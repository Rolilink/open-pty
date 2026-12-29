"""Calidonia plaza infill. Plan © OpenStreetMap contributors, ODbL 1.0,
Geofabrik Panama 2026-12-26. Jointing, colours, bed layouts, planting,
walkway clearances and heights are design estimates.
"""


def build(env):
    if env.id != "cintabalboa":
        return

    from math import cos, dist, pi, radians, sin, tau
    from random import Random
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt

    edges, mix = env.kit.edges, env.kit.mix
    rng = Random(695702189)
    paving = env.Part(5, "Balboa and Anayansi · plaza paving")
    inlay = env.Part(5, "Mid Plaza borders and stone inlay")
    cuts = env.Part(5, "Near Plaza paver joints")
    beds = env.Part(5, "Mid Curved beds and pale coping")
    shrubs = env.Part(5, "Mid Massed foliage")
    flowers = env.Part(5, "Near Flower clusters and leaf fans")

    def add(p, u, d):
        return p[0]+u[0]*d, p[1]+u[1]*d

    def left(u):
        return -u[1], u[0]

    def unit(a,b):
        d = dist(a,b)
        return (b[0]-a[0])/d, (b[1]-a[1])/d

    def direction(t):
        return cos(t), sin(t)

    def frame(o,u):
        return lambda x,y: add(add(o,u,x),left(u),y)

    def cross(p,q):
        return p[0]*q[1]-p[1]*q[0]

    def ccw(ring):
        return ring if sum(cross(p,q) for _,(p,q) in edges(ring))>0 else ring[::-1]

    def inset(ring,d):
        ring = ccw(ring)
        result = []
        for i,(p,q) in edges(ring):
            a,b = left(unit(ring[i-1],p)),left(unit(p,q))
            result.append(add(p,(a[0]+b[0],a[1]+b[1]),d/(1+a[0]*b[0]+a[1]*b[1])))
        return result

    def strip(a,b,w):
        v = left(unit(a,b))
        return [add(a,v,-w/2),add(b,v,-w/2),add(b,v,w/2),add(a,v,w/2)]

    def at(p,h):
        return (*p,env.ground(p)+h)

    def clearance(p,ring):
        def gap(a,b):
            u = unit(a,b)
            s = (p[0]-a[0])*u[0]+(p[1]-a[1])*u[1]
            return dist(p,add(a,u,max(0,min(s,dist(a,b)))))
        return min(gap(a,b) for _,(a,b) in edges(ring))

    def tessellate(part, layers, height, samples=()):
        # Each later material takes priority. A None polygon cuts out the
        # underlying paving. Split at all crossings before emitting triangles.
        verts, lines, masks = [], [], []
        for mat,ring in layers:
            first = len(verts)
            for i,(a,b) in edges(ring):
                lines.append((first+i,first+(i+1)%len(ring)))
                verts.append(Vector(a))
            xs,ys = zip(*ring)
            masks.append((min(xs),max(xs),min(ys),max(ys),ring,mat))
        verts.extend(Vector(p) for p in samples)
        verts,_,faces,*_ = delaunay_2d_cdt(verts,lines,[],0,.0002,False)
        def material(x,y):
            for l,r,b,t,ring,mat in reversed(masks):
                if l<x<r and b<y<t:
                    hits = sum(x < p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1])
                               for _,(p,q) in edges(ring) if (p[1]>y)!=(q[1]>y))
                    if hits%2:
                        return mat
        for face in faces:
            a,b,c = (verts[i] for i in face)
            mat = material(*((a+b+c)/3))
            if mat and (b-a).cross(c-a) > .00001:
                part.face(mat,at(a,height),at(b,height),at(c,height))

    def memorial():
        walk = env.way(300746726)
        base = env.way(695702189)
        lawns = [env.way(k) for k in (695702202,695702204,695702205,695702206)]
        # The four radial paths terminate at shared vertices of the loop
        # and the first step. Leave the transverse stub open on both sides.
        voids = [(None,inset(base,-.52))]+[(None,inset(r,-.05)) for r in lawns]
        for i,j in ((18,18),(13,12),(7,5),(2,24)):
            voids.append((None,strip(walk[i],base[j],2.32)))
        stub = env.way(695702203)
        for a,b in zip(stub,stub[1:]):
            u = unit(a,b)
            voids.append((None,strip(add(a,u,-1.12),add(b,u,1.12),2.28)))

        # Terrace only the exposed shoulders. The planted quadrants and
        # central steps remain voids even where the survey is asymmetric.
        edge = inset(walk,1.12)
        tessellate(paving,[("Paver",edge),("Walk",inset(walk,1.52))]+voids,.24)
        centre = tuple(sum((a[i]+b[i])*cross(a,b) for _,(a,b) in edges(walk)) /
                       (3*sum(cross(a,b) for _,(a,b) in edges(walk))) for i in (0,1))
        inner = env.way(695702190)
        f = frame(centre,unit(inner[1],inner[0]))
        radius = sum(dist(centre,p) for p in walk)/len(walk)
        # Cut the radial joints short of the loop and exclude every lawn.
        joints = []
        for i in range(64):
            a = direction(tau*i/64)
            joints.append(("Cut",strip(add(centre,a,4),add(centre,a,radius-1.53),.034)))
        tessellate(cuts,joints+voids,.264)
        for start,end in ((42,68),(110,156),(205,249),(295,313)):
            def polar(t,d):
                angle = radians(start+(end-start)*t)
                r = radius-3.53+d
                return f(r*cos(angle),r*sin(angle))
            planter(polar)

    def anayansi():
        walk = env.way(562871141)
        basin = env.way(562871154)
        f = frame(basin[21],unit(basin[21],basin[22]))
        # The perimeter walk pinches against one bowl. Intersect
        # the two offset contours so even the narrow returns stop cleanly.
        edge = inset(walk,1.13)
        band = inset(walk,1.55)
        border = inset(basin,-.65)
        limit = inset(basin,-.23)
        def subdivide(ring):
            return [mix(p,q,i/n) for _,(p,q) in edges(ring)
                    for n in [int(dist(p,q)/2)+1] for i in range(n)]
        edge,band = subdivide(edge),subdivide(band)
        samples = [f(x,y) for x in range(-6,18,3) for y in range(-11,9,3)]
        # Clip the apron to the inside of the path, including the two
        # places where the basin's collar runs out of room.
        def exclude_walk(width):
            return [(None,strip(a,b,width)) for _,(a,b) in edges(walk)]

        field = [("Paver",edge),("Walk",band),("Paver",border),(None,limit)]
        tessellate(paving,field+exclude_walk(2.24),.24,samples)
        trim = [("Seat",band),("Tile",subdivide(inset(walk,1.72))),(None,subdivide(inset(walk,1.84))),
                ("Plaster",inset(basin,-.82)),(None,border)]
        tessellate(inlay,trim+exclude_walk(2.28),.26)

        # Sandstone slabs with a darker diamond in alternate panels.
        # Use the long axis of the channel as the setting-out line.
        joints,keys = [],[]
        for i in range(-3,8):
            x = 2.25*i
            joints.append(("Cut",strip(f(x,-11.5),f(x,7.55),.032)))
            for j in range(-5,3):
                if (i+j)%2:
                    continue
                a,y = x+1.125,2.25*j+1.125
                if clearance(f(a,y),basin)<1.32 or clearance(f(a,y),walk)<2.32:
                    continue
                for r,mat in ((.39,"Seat"),(.245,"Paver")):
                    keys.append((mat,[f(a+r,y),f(a,y+r),f(a-r,y),f(a,y-r)]))
        for j in range(-5,4):
            y = 2.25*j
            joints.append(("Cut",strip(f(-6.8,y),f(16.65,y),.032)))
        voids = [(None,inset(basin,-.83))]+exclude_walk(3.72)
        tessellate(cuts,joints+keys+voids,.269)

        # Splayed mortar joints follow the bends of each bowl. The long
        # straight runs get additional evenly spaced brick divisions.
        for i,(a,b) in edges(limit):
            p,q = border[i],border[(i+1)%len(border)]
            n = max(1,round(dist(a,b)/.66))
            for j in range(n):
                one,two = mix(a,b,j/n),mix(p,q,j/n)
                if (j==0 and dist(border[i-1],p)<.12) or min(clearance(one,walk),clearance(two,walk))<1.72:
                    continue
                bar = strip(mix(one,two,.08),mix(one,two,.92),.036)
                cuts.face("Path",*(at(v,.265) for v in bar))

        # Grass starts beyond the plaza paths. Keep both short beds inside
        # those mapped edges and leave the four approaches uninterrupted.
        for number,i,lo,hi in ((695132639,7,5,15),(695229773,37,6,16)):
            ring = env.way(number)
            g = frame(ring[i],unit(ring[i],ring[i+1]))
            def crescent(t,d):
                return g(lo+(hi-lo)*t,-1.44+.22*sin(t*pi)+d*.86)
            planter(crescent)

    def planter(point):
        # A continuous pale cap around a low red masonry edge.
        # Follow local grade independently at each station along the curve.
        n = 8
        def outline(margin):
            ts = [margin*.1+(1-.2*margin)*i/n for i in range(n+1)]
            return ccw([point(t,1-margin) for t in ts]+
                       [point(t,margin-1) for t in reversed(ts)])
        outer,inner = outline(0),outline(.24)
        for i,(a,b) in edges(outer):
            p,q = inner[i],inner[(i+1)%len(inner)]
            beds.face("Paver",at(a,-.055),at(b,-.055),at(b,.51),at(a,.51))
            beds.face("Curb",at(a,.51),at(b,.51),at(b,.61),at(a,.61))
            beds.face("Seat" if i%3 else "Path",at(a,.61),at(b,.61),at(q,.61),at(p,.61))
            beds.face("Cut",at(q,.43),at(p,.43),at(p,.61),at(q,.61))
        for i in range(n):
            row = [inner[i],inner[i+1],inner[-2-i],inner[-1-i]]
            beds.face("Shade",*(at(p,.43) for p in row))

        for i in range(n):
            t = (i+.5)/n
            p = point(t,rng.uniform(-.26,.26))
            z = env.ground(p)
            h = rng.uniform(.88,1.19)
            r = rng.uniform(.39,.56)
            phase = rng.uniform(0,tau)
            rim = [(*add(p,direction(phase+j*tau/5),r*rng.uniform(.83,1.08)),z+.7)
                   for j in range(5)]
            top = (*add(p,direction(phase),.12),z+h)
            for j,(a,b) in edges(rim):
                shrubs.face("Mango" if j%2 else "Leaf",(*p,z+.32),b,a)
                shrubs.face(rng.choice(("Frond","Olive","Moss")),a,b,top)
            tuft = point(t,.38 if i%2 else -.38)
            # A lower second layer trails along the other side of the bed.
            low = point(t,-.37 if i%2 else .37)
            sprigs = [at(add(low,direction(phase+j*pi/2),.33),.64) for j in range(4)]
            for j,(a,b) in edges(sprigs):
                shrubs.face("Shade",at(low,.32),b,a)
                shrubs.face("Grass" if j%2 else "Olive",a,b,at(low,.85+.08*sin(phase)))
            root = at(tuft,.40)
            for j in range(6):
                axis = direction(phase+j*tau/6)
                tip = add(tuft,axis,rng.uniform(.28,.53))
                centre = add(tuft,axis,.18)
                a,b = (add(centre,left(axis),d) for d in (-.105,.105))
                mat = ("Lime","Grass","Leaf")[j%3]
                flowers.face(mat,root,at(a,.76),at(tip,rng.uniform(.78,1.09)),at(b,.76))
            if i%3 != 1:
                tone = rng.choice(("Ochre","Key","Clay","Chalk"))
                for j in range(3):
                    bud = add(p,direction(phase+j*tau/3),.125)
                    ring = [(*add(bud,direction(phase+k*pi/2),.105),z+h+.018) for k in range(4)]
                    for _,(a,b) in edges(ring):
                        flowers.face(tone,(*bud,z+h-.25),b,a)
                    flowers.face("Ochre" if j==0 else tone,*ring)

    memorial()
    anayansi()
    for part in (paving,inlay,cuts,beds,shrubs,flowers):
        part.finish()
