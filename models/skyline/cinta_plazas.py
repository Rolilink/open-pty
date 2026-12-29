"""Calidonia plaza details. Plan © OpenStreetMap contributors, ODbL 1.0,
Geofabrik Panama 2026-12-26. Original geometry from mapped outlines and
the supplied observations credited in the sector register. Heights, colours,
carving, emblem and fountain effects are estimates. Historical fountain
typology does not establish the equipment or operation at Fuente Anayansi.
"""


def build(env):
    if env.id != "cintabalboa":
        return

    from math import cos, dist, pi, sin, tau

    edges, mix = env.kit.edges, env.kit.mix

    def part(name):
        return env.Part(5, name)

    def shift(a, u, d):
        return a[0]+u[0]*d, a[1]+u[1]*d

    def unit(a, b):
        length = dist(a, b)
        return (b[0]-a[0])/length, (b[1]-a[1])/length

    def left(u):
        return -u[1], u[0]

    def frame(c, u):
        return lambda x, y: shift(shift(c, u, x), left(u), y)

    def ccw(ring):
        area = sum(a[0]*b[1]-b[0]*a[1] for _, (a,b) in edges(ring))
        return ring if area > 0 else ring[::-1]

    def inset(ring, d):
        # Intersect parallel offsets at each mapped bend, including the
        # re-entrant corners where the pools meet the connecting channels.
        result = []
        for i, (p,q) in edges(ring):
            a, b = left(unit(ring[i-1], p)), left(unit(p, q))
            result.append(shift(p, (a[0]+b[0], a[1]+b[1]), d/(1+a[0]*b[0]+a[1]*b[1])))
        return result

    def circle(c, r, n=12, phase=0):
        return [shift(c, (cos(t),sin(t)), r)
                for t in (phase+tau*i/n for i in range(n))]

    def rectangle(f, x, y, w, d):
        return [f(x+i*w/2,y+j*d/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]

    def level(ring, z):
        return [(*p,z) for p in ring]

    def join(obj, mat, low, high):
        for i in range(len(low)):
            obj.face(mat, low[i-1], low[i], high[i], high[i-1])

    def courses(obj, ring, z, rows):
        last = level(ring, z)
        for mat, outline, h in rows:
            row = level(outline, h)
            join(obj, mat, last, row)
            last = row
        obj.face(mat, *last)

    def spindle(obj, mat, c, z, profile, n):
        # Faceted solid of revolution, with an embedded foot.
        rings = [(mat, circle(c,r,n), z+h) for h,r in profile]
        courses(obj, rings[0][1], rings[0][2], rings[1:])

    def monument():
        c = env.node(6532623165)
        outer, inner = ccw(env.way(695702189)), ccw(env.way(695702190))
        # Follow the short edge of the inner stonework for the sculptural axes.
        start = min(edges(inner), key=lambda edge: dist(*edge[1]))[0]
        inner = inner[start:]+inner[:start]
        u = unit(inner[0], inner[1])
        f = frame(c, u)
        z = env.ground(c)
        mass = part("Balboa stepped plinth w695702189 w695702190")
        stone = part("Mid Balboa stone courses and four corbels")
        detail = part("Near Balboa carved folds and joints")
        crest = part("Balboa globe and bronze standard n6532623165")

        # The first tread and the die use the two mapped polygons.
        courses(mass, outer, z-.22, [("Plaster", outer, z+.24)])
        for i in range(2):
            a = inset(outer,.34+i*.4)
            b = inset(outer,.39+i*.4)
            h = z+.24+.17*i
            courses(stone, a, h-.014, [("Path", a, h+.125), ("Plaster", b, h+.17)])
            for _, (p,q) in edges(b):
                if dist(p,q) > 1.7:
                    t = unit(p,q)
                    m = mix(p,q,.5)
                    detail.face("Beam", *level(rectangle(frame(shift(m,left(t),.17),t),
                                                         0,0,.021,.32), h+.175))

        def square(r):
            return rectangle(f,0,0,2*r,2*r)

        courses(mass, inner, z+.22, [
            ("Path", inner, z+.79), ("Plaster", inset(inner,.16), z+.94),
            ("Seat", square(2.18), z+.94), ("Path", square(1.95), z+1.19),
            ("Plaster", square(1.88), z+2.75), ("Path", square(2.09), z+2.94),
            ("Seat", square(2.09), z+3.13), ("Plaster", square(1.87), z+3.29)])
        for h,r,thick in ((1.18,2.03,.115),(2.62,1.96,.105),(2.91,2.16,.09)):
            stone.prism("Path", square(r), z+h, z+h+thick, "Seat")
        spindle(mass,"Path",c,z,[(3.27,1.26),(3.54,1.07),(3.97,.78)],8)

        for direction in (u, left(u), (-u[0],-u[1]), (u[1],-u[0])):
            g = frame(c, direction)
            # Broad recessed panels and flanking stone piers, without text.
            stone.prism("Path", rectangle(g,1.91,0,.112,2.24), z+1.47,z+2.44)
            stone.prism("Plaster", rectangle(g,1.97,0,.048,2.07), z+1.55,z+2.36)
            for side in (-1,1):
                stone.prism("Seat", rectangle(g,1.88,side*1.56,.27,.35), z+1.28,z+2.64)
                detail.prism("Path", rectangle(g,2.014,side*1.56,.027,.087), z+1.38,z+2.53)
            # Four curving brackets cradle the globe. Each is cut as a
            # continuous chamfered section with a splayed foot and inward lip.
            def section(x, a, b):
                return [g(x+a*i,b*j) for i,j in
                        ((-.6,-1),(.6,-1),(1,-.6),(1,.6),(.6,1),(-.6,1),(-1,.6),(-1,-.6))]
            rows = [(3.48,1.38,.47,.62),(3.62,1.44,.36,.48),(3.99,1.59,.26,.31),
                    (4.31,1.66,.32,.43),(4.56,1.53,.33,.53),(4.72,1.32,.21,.34)]
            courses(stone,section(1.34,.52,.62),z+3.26,
                    [("Seat" if i in (1,4) else "Plaster",section(x,a,b),z+h)
                     for i,(h,x,a,b) in enumerate(rows)])
            for offset in (-.16,0,.16):
                for p,q in zip(rows,rows[1:]):
                    def fold(row):
                        h,x,a,_ = row
                        return [(*g(x+a+.009,offset+k),z+h) for k in (-.026,.026)]
                    a,b = fold(p)
                    d,e = fold(q)
                    detail.face("Path",a,b,e,d)

        # Pale, faceted globe and an abstract folded bronze finial. The
        # asymmetric fins suggest a crest without modelling a portrait.
        radius, equator = 1.51, z+5.17
        spindle(crest,"Seat",c,equator,
                [(radius*sin(t),radius*cos(t)) for t in
                 (-1.33,-.90,-.45,0,.45,.90,1.33)],12)
        spindle(crest,"Iron",c,z,[(6.55,.53),(6.75,.55),(6.84,.39)],8)
        def fin(x, y, w, d):
            return [f(x+w*i,y+d*j) for i,j in ((0,-1),(1,0),(0,1),(-1,0))]
        courses(crest,fin(0,0,.5,.39),z+6.81,[
            ("Iron",fin(-.1,0,.29,.23),z+7.33),
            ("Screen",fin(-.10,0,.79,.36),z+8.02),
            ("Iron",fin(.03,0,.37,.28),z+8.34),
            ("Screen",fin(.26,0,.082,.083),z+8.84)])
        pole = f(.67,0)
        crest.prism("Iron",rectangle(f,.67,0,.094,.094),z+6.42,z+9.73)
        spindle(detail,"Bark",pole,z,[(9.68,.07),(9.79,.105),(9.88,.024)],8)
        # Closed rippling pennant, visible from either walk.
        last = None
        for x,y,top,bottom in ((.67,0,9.61,8.83),(1.14,.16,9.54,8.79),
                              (1.74,-.095,9.67,8.97),(2.28,.08,9.48,9.01)):
            row = [(*f(x,y+j),z+h) for j,h in
                   ((-.025,bottom),(.025,bottom),(.025,top),(-.025,top))]
            if last:
                join(crest,"Screen",last,row)
            else:
                crest.face("Screen",*reversed(row))
            last = row
        crest.face("Screen",*last)
        for obj in (mass, stone, detail, crest):
            obj.finish()

    def fountain():
        ring = env.way(562871154)
        # The long channel's south edge defines the estimated jet layout.
        f = frame(ring[21], unit(ring[21],ring[22]))
        rim = ccw(ring)
        inner = inset(rim,.315)
        z = env.ground(f(-2.3,1.35))
        surface = z+.425
        basin = part("Fuente Anayansi basin w562871154")
        jets = part("Mid Anayansi cascades and channel nozzles")
        spray = part("Near Anayansi foam and ripples")

        # One uninterrupted sheet through both necks. The raised pale
        # coping follows every vertex of the mapped exterior wall.
        wall = level(rim,z+.535)
        edge = level(rim,z+.635)
        lip = level(inner,z+.635)
        water = level(inner,surface)
        join(basin,"Screen",level(rim,z-.22),wall)
        join(basin,"Plaster",wall,edge)
        join(basin,"Seat",edge,lip)
        join(basin,"Screen",lip,water)
        basin.face("Court",*water)
        join(jets,"Cap",level(inset(rim,.338),surface+.055),
             level(inset(rim,.338),surface+.006))
        join(jets,"Cap",level(inset(rim,.314),surface+.055),
             level(inset(rim,.338),surface+.055))

        def ripples(c, r, count):
            # Interrupted, staggered highlights on the water, nested around
            # the splash rather than a second solid disc over the basin.
            for k in range(count):
                radius = r+.134*k
                a = circle(c,radius,18,k*.53)
                b = circle(c,radius+.067-.012*k,18,k*.53)
                for i in range(18):
                    if (i+2*k)%6 < 4:
                        spray.face("Beam" if i%4 else "Seat",
                                   *level([a[i-1],b[i-1],b[i],a[i]],surface+.012+.003*k))

        def stream(c, angle, radius, height, end, width, steps):
            # Tapered parabolic jet, triangular section normal to its tangent.
            u = cos(angle),sin(angle)
            side = left(u)
            last = None
            for i in range(steps+1):
                t = i/steps
                pos = shift(c,u,radius+(end-radius)*t)
                h = surface-.035+4*height*t*(1-t)
                dx,dz = end-radius,4*height*(1-2*t)
                length = (dx*dx+dz*dz)**.5
                w = width*(1-.36*t)
                row = []
                for a in (0,tau/3,2*tau/3):
                    p = shift(shift(pos,side,w*cos(a)),u,-w*sin(a)*dz/length)
                    row.append((*p,h+w*sin(a)*dx/length))
                if last:
                    join(jets,"Seat" if i%4 else "Beam",last,row)
                last = row

        def drop(c,h,r):
            belt = level(circle(c,r,4),surface+h)
            for _, (a,b) in edges(belt):
                spray.face("Seat",a,b,(*c,surface+h+1.7*r))
                spray.face("Beam",b,a,(*c,surface+h-1.4*r))

        def plume(c, radius, height):
            spindle(basin,"Seat",c,surface,[(-.025,.29),(.36*height,.108),
                    (.88*height,.16),(height,.047)],4)
            ripples(c,.45,3)
            ripples(c,radius-.09,2)
            for i in range(8):
                t = i*tau/8
                stream(c,t,radius,1.08+.16*(i%2),.43,.049,8)
                if i%2 == 0:
                    stream(c,t+.31,.09,height*(.62+.14*cos(t)),.58,.07,9)
                for h in range(2):
                    d = .25+.128*h+.07*sin(3*t)
                    drop(shift(c,(cos(t),sin(t)),d),height*(.79+.12*h+.08*cos(t*3)),.051)
                spindle(spray,"Seat",shift(c,(cos(t),sin(t)),.29),surface,
                        [(-.02,.15),(.11,.13),(.19+.08*sin(3*t),.04)],5)
            spindle(jets,"Seat",c,surface,[(height-.22,.065),(height-.065,.145),
                                           (height+.12,.044)],7)

        def mushroom(c, size):
            spindle(jets,"Iron",c,surface,[(-.02,.16),(.13,.16),(.21,.07),
                     (.93*size,.07),(.98*size,.16)],8)
            # Bell-shaped spray with an open space beneath the overhang.
            # A small return lip gives the curtain a visible underside.
            n = 16
            last = None
            for r,h,mat in ((.035,1.04,"Seat"),(.23,1.01,"Seat"),(.49,.91,"Beam"),
                            (.66,.74,"Rain"),(.72,.54,"Beam"),(.69,.45,"Seat"),
                            (.62,.70,"Beam"),(.46,.86,"Rain"),(.09,.96,"Beam")):
                row = [(*p,surface+size*(h+(.042*sin(i*2.7) if h < .65 else 0)))
                       for i,p in enumerate(circle(c,r*size,n))]
                if last:
                    join(jets,mat,row,last)
                else:
                    jets.face("Seat",*row)
                last = row
            for i,p in enumerate(circle(c,.69*size,n)):
                q = shift(p,unit(c,p),.052)
                a,b = shift(p,left(unit(c,p)),-.024), shift(p,left(unit(c,p)),.024)
                spray.face("Beam",(*q,surface+.014),(*b,surface+.49*size),(*a,surface+.49*size))
                drop(q,.10+.17*(i%3)/3,.035)
            ripples(c,.72*size,2)

        # Broken highlights on the calmer reaches between the spray rings.
        for x,y in ((-2.5,1.68),(-2.89,-4.73),(.88,1.32),(5.17,1.34),(9.44,1.3)):
            for i in range(5):
                d = .31+.24*cos(2.3*i)
                a,b = x+.18*sin(3*i),y+(i-2)*.29
                strip = [f(a-d,b), f(a+.07,b-.048), f(a+d,b+.04), f(a-.06,b+.052)]
                spray.face("Cap" if i%2 else "Beam", *level(strip,surface+.009))

        plume(f(-4.74,5.84),1.84,3.4)
        plume(f(.39,-6.69),1.79,3.05)
        plume(f(12.05,1.55),1.42,2.46)
        mushroom(f(-2.29,-1.36),1.28)
        mushroom(f(2.82,1.36),1.)
        mushroom(f(7.46,1.39),1.)
        for obj in (basin,jets,spray):
            obj.finish()

    monument()
    fountain()
