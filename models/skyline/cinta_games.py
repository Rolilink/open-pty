"""Cinta Costera, Calidonia. Plan © OpenStreetMap contributors, ODbL 1.0.
Geofabrik Panama 2026-12-26, see SOURCES.md. Only the ways, uses and play
node are mapped. Node extent, layouts, counts, dimensions, colours, ramps
and slab grades are illustrative estimates.
"""


def build(env):
    from math import asin, atan2, ceil, cos, dist, hypot, pi, sin, tau

    if env.id == "cintapaseo":
        return

    Part, mix, edges = env.Part, env.kit.mix, env.kit.edges

    def plus(p, u, d):
        return p[0]+u[0]*d, p[1]+u[1]*d

    def axis(p, q):
        d = dist(p, q)
        return (q[0]-p[0])/d, (q[1]-p[1])/d

    def left(u):
        return -u[1], u[0]

    def frame(c, u):
        return lambda x, y: plus(plus(c, u, x), left(u), y)

    def aligned(ring, i):
        # Centre the layout on the oriented bounds, independent of extra
        # vertices along the short ends of the southern pitches.
        u = axis(ring[i], ring[i+1])

        def middle(v):
            dots = [x*v[0]+y*v[1] for x, y in ring]
            return (min(dots)+max(dots))/2

        return frame(frame((0, 0), u)(middle(u), middle(left(u))), u)

    def circle(c, r, n=12):
        return [plus(c, (cos(tau*i/n), sin(tau*i/n)), r) for i in range(n)]

    def slab(group, label, color, ring, centre, entry, offset, run):
        # Entry is measured from a particular uphill corner towards its
        # neighbour. Cut the ramp into the apron, keeping the mapped edge.
        part = Part(group, label)
        a, b = (ring[i] for i in entry)
        u = axis(a, b)
        p, q = plus(a, u, offset-.85), plus(a, u, offset+.85)
        if sum(x[0]*y[1]-y[0]*x[1] for _, (x, y) in edges(ring)) < 0:
            ring = ring[::-1]
        if ring[(ring.index(a)+1) % len(ring)] != b:
            a, b, p, q = b, a, q, p
        inward = left(axis(a, b))
        r, s = plus(p, inward, run), plus(q, inward, run)
        samples = [mix(x, y, j/n) for _, (x, y) in edges(ring)
                   for n in [ceil(dist(x, y)/1.5)] for j in range(n)]
        top = max(map(env.ground, samples+[centre]))+.15
        # Recessed cheeks and a flush toe. No buried horizontal cap.
        def panel(x, y, hx, hy):
            part.face("Beam", (*x, env.ground(x)-.12), (*y, env.ground(y)-.12),
                      (*y, hy), (*x, hx))

        perimeter = []
        for _, (x, y) in edges(ring):
            perimeter.append(x)
            spans = [(x, y)]
            if x == a:
                perimeter.extend((p, r, s, q))
                spans = [(a, p), (q, b)]
            for start, end in spans:
                n = ceil(dist(start, end)/1.5)
                for j in range(n):
                    panel(mix(start, end, j/n), mix(start, end, (j+1)/n), top, top)
        part.face(color, *((*x, top) for x in perimeter))
        hp, hq = env.ground(p)+.015, env.ground(q)+.015
        panel(p, q, hp, hq)
        part.face("Path", (*p, hp), (*q, hq), (*s, top), (*r, top))
        part.face("Beam", (*p, hp), (*r, top), (*p, top))
        part.face("Beam", (*s, top), (*q, hq), (*q, top))
        part.finish()
        return top

    def rect(f, x, y, w, d):
        return [f(x+i*w/2, y+j*d/2) for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))]

    def paint(part, mat, z, ring):
        part.face(mat, *((*p, z) for p in ring))

    def block(part, mat, f, x, y, w, d, z, h):
        part.prism(mat, rect(f, x, y, w, d), z, z+h)

    def beam(part, mat, a, b, w):
        # Four-sided strut with square ends perpendicular to its axis.
        dx, dy, dz = (y-x for x, y in zip(a, b))
        length, span = dist(a, b), hypot(dx, dy)
        x, y = (dx/span, dy/span) if span else (1, 0)
        u, v = (-y, x, 0), (-x*dz/length, -y*dz/length, span/length)
        def section(c):
            return [tuple(t+(i*l+j*m)*w/2 for t, l, m in zip(c, u, v))
                    for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        base, tip = section(a), section(b)
        part.face(mat, *reversed(base))
        part.face(mat, *tip)
        for i in range(4):
            part.face(mat, base[i-1], base[i], tip[i], tip[i-1])

    def arc(part, mat, z, c, radius, width, start=0, end=tau, n=32):
        prev = None
        for i in range(n+1):
            t = start+(end-start)*i/n
            row = [(*plus(c, (cos(t), sin(t)), radius+k*width), z) for k in (-.5,.5)]
            if prev:
                part.face(mat, prev[0], prev[1], row[1], row[0])
            prev = row

    def basket(frame_at_end, z, steel, detail):
        # Local +X points into play. The rim and board stay full size on
        # the reduced courts. Slender flared cords form the hanging net.
        f = frame_at_end
        block(steel, "Iron", f, -.66, 0, .19, .19, z-.02, 3.56)
        block(steel, "Red", f, -.66, 0, .31, .31, z-.01, 1.88)
        block(steel, "Iron", f, .22, 0, 1.78, .14, z+3.4, .14)
        beam(steel, "Iron", (*f(-.66, 0), z+2.46), (*f(.59, 0), z+3.44), .105)
        block(steel, "Plaster", f, 1.15, 0, .10, 1.8, z+2.9, 1.05)
        for side in (-1, 1):
            block(detail, "Iron", f, 1.205, side*.86, .022, .05, z+2.92, 1.)
            block(detail, "Red", f, 1.21, side*.27, .027, .05, z+3.05, .45)
            for y, h, width, mat in ((.49, 3.42, 1.76, "Iron"), (.20, 3.275, .50, "Red")):
                block(detail, mat, f, 1.21, 0, .024, width, z+h+side*y-.025, .05)
        block(steel, "Red", f, 1.285, 0, .18, .14, z+2.98, .07)
        c = f(1.575, 0)
        h = z+3.05
        outer, inner = circle(c, .25, 16), circle(c, .21, 16)
        for i, (a, b) in edges(outer):
            d, e = inner[i], inner[(i+1)%16]
            steel.face("Red", (*a,h), (*b,h), (*e,h), (*d,h))
            steel.face("Red", (*d,h-.04), (*e,h-.04), (*b,h-.04), (*a,h-.04))
            env.kit.wall(steel, "Red", a, b, h-.04, h)
            env.kit.wall(steel, "Red", e, d, h-.04, h)
        for i in range(10):
            for twist in (-1, 1):
                t = tau*i/10
                def cord(angle, radius, level):
                    return [(*plus(c, (cos(angle+k), sin(angle+k)), radius), level)
                            for k in (-.045,.045)]
                a, b = cord(t, .23, h-.03)
                d, e = cord(t+twist*tau/10, .135, h-.43)
                detail.face("Chalk", d, e, b, a)
        for _, (a, b) in edges(circle(c, .135, 10)):
            env.kit.wall(detail, "Chalk", a, b, h-.44, h-.416)

    def basketball(number, small):
        ring = env.way(number)
        site = aligned(ring, 0)
        z = slab(3, f"Basketball apron w{number}", "Clay", ring, site(0,0),
                 (0, 3 if small else 5), 1.95, 2.6 if small else 3.55)
        # Allow for the recessed entry, tapered edges and standards.
        centre = site(.61, -.35) if small else site(.25, 0)
        u = axis(site(0,0), site(1,0))
        f = frame(centre, u)
        length, width = (18.5, 10.35) if small else (27.25, 14.75)
        scale = width/15
        base = Part(3, f"Teal court and keys w{number}")
        lines = Part(3, f"Mid Basketball lines w{number}")
        steel = Part(3, f"Mid Baskets w{number}")
        detail = Part(3, f"Near Nets and lane ticks w{number}")
        paint(base, "Court", z+.014, rect(f, 0, 0, length, width))
        paint(base, "Key", z+.025, circle(centre, 1.8*scale, 32))
        arc(lines, "Chalk", z+.039, centre, 1.8*scale, .078)
        def stripe(g, x, y, w, d):
            paint(lines, "Chalk", z+.037, rect(g, x, y, w, d))
        stripe(f, 0, 0, .075, width-.08)
        for side in (-1, 1):
            stripe(f, 0, side*width/2, length-.08, .08)
            forward = -side*u[0], -side*u[1]
            heading = atan2(forward[1], forward[0])
            g = frame(f(side*length/2, 0), forward)
            basket(g, z, steel, detail)
            key, lane, radius = 5.8*scale, 2.45*scale, 6.75*scale
            paint(base, "Key", z+.026, rect(g, key/2, 0, key, 2*lane))
            stripe(g, 0, 0, .08, width+.08)
            stripe(g, key, 0, .075, 2*lane+.075)
            angle = asin(6.6/6.75)
            corner = 1.575+radius*cos(angle)
            arc(lines, "Chalk", z+.041, g(1.575,0), radius, .08,
                heading-angle, heading+angle, 30)
            arc(lines, "Chalk", z+.042, g(1.575,0), 1.25*scale, .066,
                heading-pi/2, heading+pi/2, 14)
            arc(lines, "Chalk", z+.041, g(key,0), 1.8*scale, .074,
                heading-pi/2, heading+pi/2, 18)
            for i in range(8):
                start = heading+pi/2+(i+.2)*pi/8
                arc(detail, "Chalk", z+.042, g(key,0), 1.8*scale, .07,
                    start, start+pi/13, 3)
            # Start at the inside edge of the baseline and butt the lane
            # stripes against the free throw stripe without stacking paint.
            start, stop = .08/2, key-.075/2
            for sign in (-1, 1):
                stripe(g, (start+stop)/2, sign*lane, stop-start, .075)
                stripe(g, (start+corner)/2, sign*6.6*scale, corner-start, .08)
                for t in (1.75, 2.6, 3.55, 4.4):
                    paint(detail, "Chalk", z+.04, rect(g, t*scale, sign*(lane+.1), .065, .2))
        for part in (base, lines, steel, detail):
            part.finish()

    def ribbon(part, mat, f, profile, y, width, height):
        # Continuous bent rectangular section, with no caps at internal bends.
        prev = None
        for x, z in profile:
            row = [(*f(x, y+i*width/2), z+j*height)
                   for i, j in ((-1,0),(1,0),(1,1),(-1,1))]
            if prev:
                for i in range(4):
                    part.face(mat, prev[i-1], prev[i], row[i], row[i-1])
            else:
                part.face(mat, *reversed(row))
            prev = row
        part.face(mat, *prev)

    def tennis(number, side, entry):
        ring = env.way(number)
        f = aligned(ring, side)
        z = slab(3, f"Tennis surround w{number}", "Turf", ring, f(0,0), entry, 2.3, 4.)
        base = Part(3, f"Doubles court w{number}")
        lines = Part(3, f"Mid Service boxes and net w{number}")
        mesh = Part(3, f"Near Tennis weave w{number}")
        paint(base, "Lagoon", z+.015, rect(f, 0, 0, 23.77, 10.97))
        def line(x, y, w, d):
            paint(lines, "Chalk", z+.034, rect(f, x, y, w, d))
        line(0, 0, 12.72, .065)
        for s in (-1, 1):
            for y in (4.115, 5.485):
                line(0, s*y, 23.67, .07)
            line(s*11.885, 0, .1, 11.04)
            line(s*11.76, 0, .15, .065)
            line(s*6.4, 0, .08, 8.16)
            post = f(0, s*6.4)
            lines.prism("Screen", circle(post, .068, 8), z-.01, z+1.11, "Chalk")
            mesh.prism("Iron", circle(post, .115, 8), z-.01, z+.09)

        # A shallow sag, bright binding, centre strap and an open dark mesh.
        across = lambda x, y: f(-y, x)
        def height(x):
            return .914+.156*(x/6.4)**2
        xs = [i*1.6 for i in range(-4,5)]
        ribbon(lines, "Chalk", across, [(x,z+height(x)-.06) for x in xs], 0, .036, .06)
        block(lines, "Chalk", f, 0, 0, .05, .066, z+.01, .92)
        for i in range(9):
            ribbon(mesh, "Iron", across,
                   [(x,z+.04+i*(height(x)-.12)/8) for x in xs], 0, .012, .015)
        for i in range(-63, 64):
            if i:
                x = i*.1
                # Diamond section for a thread visible from either baseline.
                c = f(0, x)
                for _, (p, q) in edges(circle(c, .009, 4)):
                    env.kit.wall(mesh, "Iron", p, q, z+.04, z+height(x)-.045)
        for part in (base, lines, mesh):
            part.finish()

    def play(number, node=False):
        if node:
            centre = env.node(number)
            ring = circle(centre, 5., 12)
            f = frame(centre, (.6, .8))
            entry, offset = (4, 5), dist(ring[4], ring[5])/2
        else:
            ring = env.way(number)
            if number == 562871151:
                f, entry, offset = aligned(ring, 15), (29, 30), 1.95
            else:
                f, entry, offset = aligned(ring, 1), (4, 0), 2.6
            centre = f(0, 0)
        tag = ("n" if node else "w")+str(number)
        z = slab(4, "Play surface "+tag, "Sand", ring, centre, entry, offset, 2.05 if node else 2.5)
        pads = Part(4, "Rubber islands "+tag)
        playset = Part(4, "Mid Play frames "+tag)
        trim = Part(4, "Near Grips and fittings "+tag)

        def mat(g, x, y, radius, color):
            paint(pads, color, z+.018, circle(g(x,y), radius, 32))
            arc(pads, "Chalk", z+.026, g(x,y), radius-.21, .083)

        def station(g, roof, slide):
            # A vented hip canopy, open timber deck and low wave slide.
            for x in (-.63,.63):
                for y in (-.58,.58):
                    c = g(x,y)
                    playset.prism("Screen", circle(c,.073,8), z-.04, z+2.99)
                    trim.prism("Iron", circle(c,.11,8), z-.02, z+.17)
            block(playset, "Bark", g, 0, 0, 1.45, 1.36, z+1.09, .16)
            for y in (-.58,.58):
                for h in (1.4,2.06):
                    block(playset, roof, g, 0, y, 1.26, .086, z+h, .088)
                for j in range(-2,3):
                    block(playset, "Ochre", g, j*.216, y, .108, .056, z+1.47, .62)
            eaves = rect(g, 0, 0, 2.03, 1.92)
            crown = rect(g, 0, 0, .43, .41)
            for i, (a, b) in edges(eaves):
                d, e = crown[i], crown[(i+1)%4]
                col = roof if i%2 else "Ochre"
                env.kit.wall(playset, col, a, b, z+2.88, z+2.98)
                playset.face(col, (*a,z+2.98), (*b,z+2.98), (*e,z+3.56), (*d,z+3.56))
                playset.face("Key", (*b,z+2.88), (*a,z+2.88), (*d,z+3.46), (*e,z+3.46))
            block(playset, "Screen", g, 0, 0, .44, .42, z+3.41, .27)
            for i, (a, b) in edges(rect(g, 0, 0, .66, .63)):
                playset.face(roof, (*a,z+3.68), (*b,z+3.68), (*g(0,0),z+3.97))
            # Sloping ladder with raised grabs and inset treads.
            for side in (-1,1):
                y = side*.42
                beam(playset, "Iron", (*g(-1.6,y),z-.035), (*g(-.66,y),z+1.22), .09)
                beam(playset, roof, (*g(-1.52,y),z+.08), (*g(-1.52,y),z+.8), .062)
                beam(playset, roof, (*g(-1.53,y),z+.78), (*g(-.63,y),z+1.91), .066)
                beam(playset, roof, (*g(-.63,y),z+1.91), (*g(-.63,side*.58),z+1.91), .066)
                beam(playset, "Screen", (*g(2.58,y*.78),z-.04), (*g(2.58,y*.78),z+.35), .074)
            for j in range(1,6):
                block(playset, "Ochre", g, -1.6+j*.16, 0, .187, .87, z+j*.21-.07, .07)
            curve = [(.69,1.24),(1,1.22),(1.25,1.14),(2.21,.50),
                     (2.50,.36),(2.78,.31),(3.13,.31)]
            ribbon(playset, slide, g, [(x,z+h-.08) for x,h in curve], 0, .78, .08)
            for y in (-.408,.408):
                ribbon(playset, roof, g, [(x,z+h-.092) for x,h in curve], y, .076, .23)

        def swings(g):
            mat(g, 0, 0, 3.74, "Court")
            for side in (-1,1):
                x = side*2.39
                for y in (-1.21,1.21):
                    beam(playset, "Red", (*g(x,y),z-.048), (*g(x,0),z+2.8), .127)
                    trim.prism("Iron", circle(g(x,y),.133,8), z-.02, z+.14)
                block(playset, "Ochre", g, x, 0, .165, 1.45, z+1.21, .126)
            block(playset, "Screen", g, 0, 0, 5.19, .16, z+2.71, .16)
            for i, color in enumerate(("Ochre","Key","Lime")):
                x = (i-1)*1.46
                block(playset, color, g, x, 0, .58, .33, z+.46, .085)
                for side in (-1,1):
                    a, b = g(x+side*.245,0), g(x+side*.36,0)
                    beam(playset, "Iron", (*a,z+.51), (*b,z+2.75), .032)
                    block(trim, "Ochre", g, x+side*.36, 0, .088, .19, z+2.64, .25)

        def crossing(g):
            # Staggered stepping drums leading under a rainbow climbing arch.
            mat(g, 0, 0, 3.28, "Clay")
            for i in range(7):
                t = pi*i/6
                c = g((i-3)*.79, -1.18-.72*sin(t))
                h = z+.21+.24*sin(t)
                playset.prism("Screen", circle(c,.105,8), z-.03, h)
                playset.prism("Lime" if i%2 else "Ochre", circle(c,.305), h-.055, h+.034)
            for i in range(11):
                x, h = -2.04*cos(pi*i/10), z+1.69*sin(pi*i/10)
                if 0 < i < 10:
                    block(playset, "Chalk", g, x, 1, .076, 1.08, h-.038, .076)
                for y in (.48,1.52):
                    if i:
                        beam(playset, "Lagoon", (*g(last,y),prev), (*g(x,y),h), .114)
                    trim.prism("Ochre", circle(g(x,y),.087,8), h-.074, h+.074)
                last, prev = x, h

        def at(x, y, turn=0):
            return frame(f(x,y), axis(f(x,y), f(x+cos(turn), y+sin(turn))))

        if node:
            mat(f, 0, 0, 2.67, "Court")
            station(at(-.85,0), "Red", "Ochre")
        elif number == 562871151:
            mat(f, -.4, -1.2, 5.1, "Court")
            station(at(-1.4,-1.2), "Red", "Ochre")
            mat(f, -12, -6, 4.3, "Lagoon")
            station(at(-11,-6,pi), "Lime", "Key")
            swings(at(11,6))
            swings(at(-9.1,1.9))
            crossing(at(10,-5))
        else:
            mat(f, -2, 0, 4.08, "Lagoon")
            station(at(-3,0), "Red", "Ochre")
            swings(at(6.27,0,pi/2))
            crossing(at(-8.35,-4.0,pi/2))
        for part in (pads, playset, trim):
            part.finish()

    if env.id == "cintacanchas":
        for number in (300885905,300885906,300885907):
            basketball(number, True)
    elif env.id == "cintanorte":
        for number in (495813249, 495813250, 495813251):
            basketball(number, True)
        play(4707611490, node=True)
    elif env.id == "cintabalboa":
        play(562871151)
    elif env.id == "cintasur":
        tennis(695054634, 2, (3,4))
        tennis(695054646, 1, (1,0))
        basketball(605386934, False)
        play(695712705)
