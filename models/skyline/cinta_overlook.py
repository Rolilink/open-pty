"""Mirador de Pacífico, Cinta Costera. Plan © OpenStreetMap contributors,
Geofabrik Panama 2026-12-26, ODbL 1.0. Grade from processed Copernicus GLO-30.
Park vocabulary per JAVR2020, Cinta Costera de Panamá.jpg, Commons revision
861160029, CC BY-SA 4.0. Original estimated geometry. Rail and telescope
locations, dimensions, materials and playground design are illustrative.
"""


def build(env):
    from math import ceil, cos, dist, hypot, pi, sin

    Part, ground, mix = env.Part, env.ground, env.kit.mix

    def shift(p, v, d=1):
        return tuple(a+d*b for a, b in zip(p, v))

    def unit(a, b):
        length = dist(a, b)
        return tuple((y-x)/length for x, y in zip(a, b))

    def left(t):
        return -t[1], t[0]

    def oval(p, rx, ry, count=32):
        return [(p[0]+rx*cos(i*2*pi/count), p[1]+ry*sin(i*2*pi/count))
                for i in range(count)]

    def edges(ring):
        return zip(ring, ring[1:]+ring[:1])

    def tube(part, color, a, b, r, count=8, tip=None):
        # Right-handed section about the shaft, including vertical posts.
        x, y, z = unit(a, b)
        length = hypot(x, y)
        u = (-y/length, x/length, 0) if length else (1, 0, 0)
        v = (-z*u[1], z*u[0], x*u[1]-y*u[0])
        radii = [shift(tuple(cos(i*2*pi/count)*c for c in u), v, sin(i*2*pi/count))
                 for i in range(count)]
        base = [shift(a, w, r) for w in radii]
        top = [shift(b, w, tip if tip is not None else r) for w in radii]
        part.face(color, *reversed(base))
        part.face(color, *top)
        for (p, q), (s, t) in zip(edges(base), edges(top)):
            part.face(color, p, q, t, s)

    # Looking along w314352673 the sea is to the right. Keep its buff
    # promenade on that side. A shallow crossfall leaves the surveyed
    # centre at the same lift as the retained footways, even on level cells.
    paving = Part(1, "Headland shared ways and promenade apron")
    paint = Part(1, "Mid Cycle dashes and paving joints")
    offsets = (-2.55, -2.39, -.58, -.47, 0, 2.36, 2.47, 2.55)
    bands = ("Sand", "Path", "Chalk", "Clay", "Clay", "Chalk", "Infield")

    def paved(q, fall):
        return (*q, ground(q)+.35-fall)

    def ribbon(points, branch=False):
        chain = [points[0]]
        for i, (a, b) in enumerate(zip(points, points[1:])):
            length = dist(a, b)
            cuts = [length]
            # Two exact cuts on the inside verge receive the flared spur.
            if not branch and i == 2:
                cuts.insert(0, length-1.2)
            if not branch and i == 3:
                cuts.insert(0, 8.6)
            start = 0
            for stop in cuts:
                count = ceil((stop-start)/3.6)
                for j in range(1, count):
                    chain.append(mix(a, b, (start+(stop-start)*j/count)/length))
                chain.append(b if stop == length else mix(a, b, stop/length))
                start = stop
        rows = []
        for i, p in enumerate(chain):
            t = unit(chain[i-1], p) if i else unit(p, chain[1])
            u = unit(p, chain[i+1]) if i+1 < len(chain) else t
            k = 1+t[0]*u[0]+t[1]*u[1]
            n = left(((t[0]+u[0])/k, (t[1]+u[1])/k))
            flare = 1.22 if branch and not i else 1
            # A 2.5 cm return keeps the first station covered when the
            # distant levels round the ends of the angled cross section.
            if not branch and not i:
                p = shift(p, t, -.025)
            rows.append([paved(shift(p, n, d*flare), abs(d)*.012) for d in offsets])

        # Paint lies on the local cross section. Break the rhythm before
        # pedestrian crossings, the merge and the service road.
        junctions = (0, 3, 4, 5, 9, 11, 14, 21, 23, 24, 26, 27, 31, 32)
        quiet = points[:1]+points[-1:] if branch else [points[j] for j in junctions]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            for j, mat in enumerate(bands):
                paving.face(mat, a[j], b[j], b[j+1], a[j+1])
            centre = mix(chain[i], chain[i+1], .5)
            if min(dist(centre, q) for q in quiet) < 3.7:
                continue
            for j, lo, hi, run, mat in ((4, .375, .425, .40, "Chalk"),
                                        (1, 0, 1, .014, "Sand")):
                corners = []
                for f, g in ((.5-run/2, lo), (.5+run/2, lo),
                             (.5+run/2, hi), (.5-run/2, hi)):
                    q = mix(mix(a[j], b[j], f), mix(a[j+1], b[j+1], f), g)
                    corners.append(shift(q, (0, 0, .021)))
                paint.face(mat, *corners)
        return chain, rows

    main, spur = env.way(314352673), env.way(583575374)
    assert main[3] == spur[-1]
    chain, route = ribbon(main)
    merge = chain.index(main[3])
    # Stop the parallel bands before the acute junction. The shared
    # apron terminates on the actual miter, with no superimposed strips.
    tip = shift(spur[-1], unit(spur[-1], spur[-2]), 10)
    _, link = ribbon(spur[:-1]+[tip], True)
    verge = [row[-1] for row in route[merge-1:] if dist(row[4][:2], main[3]) < 9]
    rim = [*verge, *reversed(link[-1])]
    centre = paved(mix(main[3], tip, .72), .012)
    for a, b in edges(rim):
        paving.face("Path", centre, a, b)

    # A generous half-round landing faces the two promenade approaches.
    t = unit(*spur[:2])
    n = left(t)
    cap = [link[0][0]]
    for j in range(1, 16):
        angle = pi*j/16
        q = shift(shift(spur[0], t, -3.1*sin(angle)), n, -2.55*1.22*cos(angle))
        cap.append(paved(q, .033))
    cap.append(link[0][-1])
    # Share all eight vertices along the diameter, including the narrow
    # shoulder stripes, so rounding cannot open a seam at the cap.
    hub = paved(shift(spur[0], t, -1.2), .014)
    for a, b in edges(cap + link[0][-2:0:-1]):
        paving.face("Path", hub, b, a)
    paving.finish()
    paint.finish()

    # A low, sloped fan meets the end of the retained path. Keep the
    # southern arc open at the west entrance and rail only the ocean edge.
    view = env.node(14443533404)
    entry = env.way(1588385499)[-1]
    floor = ground(entry)+.35
    terrace = Part(4, "Pacific lookout fan and inset border")
    outer = oval(view, 7.55, 5.65, 48)
    inner = oval(view, 7.18, 5.28, 48)

    def level(q):
        return floor+.009*(q[0]-entry[0])+.004*(q[1]-entry[1])

    def surface(q, h=0):
        return (*q, level(q)+h)

    for i, ((a, b), (p, q)) in enumerate(zip(edges(outer), edges(inner))):
        terrace.face("Path" if i % 6 else "Sand", surface(entry), surface(p), surface(q))
        terrace.face("Plaster", surface(a), surface(b), surface(q), surface(p))
        terrace.face("Beam", (*a, ground(a)-.04), (*b, ground(b)-.04), surface(b), surface(a))
    terrace.finish()

    rail = Part(4, "Mid White ocean parapet")
    lattice = Part(4, "Near Crossed sea rail infill")
    arc = oval(view, 7.37, 5.47, 48)
    arc = arc[34:]+arc[:3]
    for q in arc:
        tube(rail, "Chalk", surface(q, -.015), surface(q, 1.09), .06, 6)
    for a, b in zip(arc, arc[1:]):
        for h, r in ((1.08, .067), (.16, .035)):
            tube(rail, "Chalk", surface(a, h), surface(b, h), r, 6)
        for sign in (-1, 1):
            tube(lattice, "Chalk", surface(a, .62+.46*sign),
                 surface(b, .62-.46*sign), .024, 5)
    rail.finish()
    lattice.finish()

    scopes = Part(4, "Coin viewers and pivot sockets")
    fittings = Part(4, "Near Eyepieces lenses and coin slots")
    for dx, dy, angle in ((-.7, -3.43, -.18), (3.37, -2.95, .49)):
        c = shift(view, (dx, dy))
        z = level(c)
        for low, high, r, mat in ((-.04, .065, .39, "Beam"), (.062, .13, .25, "Iron"),
                                  (.125, 1.12, .095, "Iron"), (1.08, 1.21, .16, "Cap")):
            scopes.prism(mat, oval(c, r, r, 12), z+low, z+high)
        axis = (sin(angle), -cos(angle), .075)
        side = (cos(angle), sin(angle), 0)
        pivot = (*c, z+1.48)
        for sign in (-1, 1):
            cheek = shift(pivot, side, sign*.176)
            tube(scopes, "Iron", (*c, z+1.16), cheek, .046)
            tube(fittings, "Ochre", cheek, shift(cheek, side, sign*.054), .063)
        for low, high, r, tip, mat in ((-.32, .28, .111, .168, "Beam"),
                                        (.27, .36, .179, .179, "Iron"),
                                        (-.44, -.306, .065, .08, "Iron")):
            tube(scopes, mat, shift(pivot, axis, low), shift(pivot, axis, high), r, 12, tip)
        tube(fittings, "Rain", shift(pivot, axis, .359), shift(pivot, axis, .365), .136, 12)
        tube(fittings, "Screen", shift(pivot, axis, -.441), shift(pivot, axis, -.446), .05)
        cbox = shift(c, axis, -.121)
        x, y = cbox
        scopes.box("Cap", x-.09, x+.09, y-.09, y+.09, z+.79, z+1.035)
        fittings.box("Iron", x-.057, x+.057, y+.088, y+.1, z+.954, z+.974)
    scopes.finish()
    fittings.finish()

    # One paved play island, recorded twice with the same perimeter.
    boundary = env.way(583575372)
    assert boundary == env.way(696151098)
    origin = tuple((min(c)+max(c))/2 for c in zip(*boundary))

    def at(x, y):
        return shift(origin, (x, y))

    def skin(q, lift):
        return (*q, ground(q)+lift)

    def mat(part, centre, ring, lift, color, trim):
        # Follow the change of slope across the island with radial courses.
        last = None
        for f in (.25, .5, .75, .94, 1):
            row = [skin(mix(centre, v, f), lift) for v in ring]
            for i, (a, b) in enumerate(edges(row)):
                if last is None:
                    part.face(color, skin(centre, lift), a, b)
                else:
                    part.face(trim if f == 1 else color, last[i], a, b, last[(i+1) % len(row)])
            last = row
        drop = (0, 0, -lift-.03 if ring is boundary else -.12)
        for a, b in edges(last):
            part.face(trim, shift(a, drop), shift(b, drop), b, a)

    play = Part(5, "Play island w583575372 and resilient inlays")
    # This off-centre fan sees both recesses on the west side.
    mat(play, at(2, 2), boundary, .29, "Sand", "Infield")
    for x, y, rx, ry, color, trim in ((0, 4.86, 3.85, 4.32, "Court", "Lime"),
                                      (2.36, -3.56, 6.8, 3.94, "Lagoon", "Court"),
                                      (-6.98, -5.18, 2.26, 2.03, "Key", "Red")):
        p = at(x, y)
        mat(play, p, oval(p, rx, ry), .35, color, trim)
    play.finish()

    castle = Part(5, "Twin play towers and shade canopies")
    trim = Part(5, "Mid Battlements ladder and stepping pods")
    detail = Part(5, "Near Bridge pickets and tread caps")
    deck = ground(origin)+1.84

    def block(part, color, x, y, w, d, lo, hi):
        cx, cy = at(x, y)
        part.box(color, cx-w/2, cx+w/2, cy-d/2, cy+d/2, deck+lo, deck+hi)

    for y, color, accent in ((-3.56, "Red", "Key"), (3.56, "Lagoon", "Court")):
        block(castle, "Ochre", 0, y, 2.86, 2.86, -.18, 0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                p = at(1.24*sx, y+1.24*sy)
                tube(castle, "Cap", skin(p, .19), (*p, deck+2.38), .109)
                tube(trim, "Iron", skin(p, .33), skin(p, .48), .149)
        # The ladder, bridge and chute each get a clear opening.
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            opening = (dy*y < 0 or (y > 0 and dy > 0) or (y < 0 and dx > 0))
            spans = ((-.94, .53), (.94, .53)) if opening else ((0, 2.42),)
            for pos, length in spans:
                x, yy = dx*1.24+dy*pos, y+dy*1.24+dx*pos
                block(castle, accent, x, yy, .13 if dx else length,
                      length if dx else .13, -.025, .87)
                for k in range(1 if opening else 4):
                    off = 0 if opening else (k-1.5)*.62
                    block(trim, color, x+dy*off, yy+dx*off, .16 if dx else .33,
                          .33 if dx else .16, .855, 1.09)

        peak = (*at(0, y), deck+3.14)
        corners = [at(x, y+v) for x, v in ((-1.78, -1.78), (1.78, -1.78),
                                            (1.78, 1.78), (-1.78, 1.78))]
        for i, (a, b) in enumerate(edges(corners)):
            m = mix(a, b, .5)
            eave = [(*a, deck+2.14), (*m, deck+1.99), (*b, deck+2.14)]
            for j, (p, q) in enumerate(zip(eave, eave[1:])):
                u, v = shift(p, (0, 0, -.105)), shift(q, (0, 0, -.105))
                castle.face(color if (i+j) % 2 else "Ochre", p, q, peak)
                castle.face("Sand", v, u, shift(peak, (0, 0, -.105)))
                castle.face("Chalk", u, v, q, p)
        tube(trim, "Ochre", peak, shift(peak, (0, 0, .22)), .109, 8, .05)

    block(castle, "Bark", 0, 0, 1.52, 4.26, -.15, -.035)
    for i in range(16):
        block(trim, "Infield" if i % 2 else "Key", 0, (i-7.5)*.265, 1.5, .25, -.04, 0)
    for side in (-1, 1):
        block(trim, "Cap", .716*side, 0, .1, 4.7, .89, .99)
        for i in range(21):
            block(detail, "Chalk", .716*side, (i-10)*.212, .045, .045, -.08, .91)
        for y in (-2.2, 2.2):
            block(trim, "Cap", side*.716, y, .09, .09, -.125, .93)

    # Inclined ladder on the northern mat and a shallow run-out on the
    # eastern one. Each slide section includes a physical underside.
    for s in (-1, 1):
        a, b = at(.51*s, 6.37), at(.51*s, 4.89)
        tube(trim, "Iron", skin(a, .25), (*b, deck+.06), .055)
        tube(trim, "Ochre", skin(a, .28), (*b, deck+.86), .058)
        tube(trim, "Cap", (*b, deck+.86), (*at(.76*s, 4.8), deck+.8), .049)
    for i in range(1, 7):
        f = i/7
        c = mix(skin(at(0, 6.37), .35), (*at(0, 4.89), deck), f)
        tube(trim, "Key", shift(c, (-.53, 0, 0)), shift(c, (.53, 0, 0)), .06)

    chute = Part(5, "Curved sun yellow chute")
    end = ground(at(6.16, -3.56))+.58
    previous = None
    for i, f in enumerate((0, .06, .14, .25, .4, .55, .7, .82, .92, 1)):
        h = deck-.01+(end-deck)*f*f*(3-2*f)
        x = 1.37+4.79*f
        row = [(*at(x, -3.56+d), h+z) for d, z in
               ((-.58, .22), (-.48, .22), (-.46, 0), (.46, 0),
                (.48, .22), (.58, .22), (.58, -.1), (-.58, -.1))]
        if previous is None:
            chute.face("Key", *row)
        else:
            for j in range(8):
                k = (j+1) % 8
                chute.face("Ochre" if j == 2 else "Key", previous[j], row[j], row[k], previous[k])
        previous = row
        if i in (4, 8):
            for side in (-1, 1):
                q = at(x, -3.56+.36*side)
                tube(chute, "Cap", skin(q, .23), (*q, h-.075), .063)
    chute.face("Key", *reversed(previous))
    chute.finish()

    for i, (x, y) in enumerate(((-8.25, -5.67), (-7.5, -4.54),
                                (-6.43, -5.61), (-5.66, -4.59))):
        c = at(x, y)
        z = ground(c)+.57+.12*(i % 3)
        tube(trim, "Cap", skin(c, .25), (*c, z), .21)
        tube(trim, ("Lime", "Court")[i % 2], (*c, z-.05), (*c, z+.05), .46, 12)
        tube(detail, "Chalk", (*c, z+.048), (*c, z+.065), .28, 12)
    castle.finish()
    trim.finish()
    detail.finish()
