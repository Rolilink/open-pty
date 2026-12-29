"""Cinta Costera pedestrian crossings. Plans © OpenStreetMap contributors,
Geofabrik Panama 2026-12-26, ODbL 1.0. Processed Copernicus GLO-30 grade.
Only the routes and bridge tags are mapped. All dimensions, structural
details, rail designs and vertical profiles are estimates.
"""


def build(env):
    from bisect import bisect_right
    from math import ceil, dist

    # Stations in metres from the land end. Keep the lower walks through
    # the loops free of columns, including both passes under the south span.
    ids, start, crest, fall, end, supports = {
        "cintanorte": ((300746725, 300746742, 300746733), 1.8, 106, .063, None,
                       (14, 31, 45, 58, 71, 92, 103, 125, 145, 157, 169, 181, 194)),
        "cintabalboa": ((300746730, 300746741, 300746734), 1.8, 110, .046, 228,
                        (11, 23, 37, 49, 61, 79, 90, 106, 129, 150, 163, 175, 187, 200, 212, 221)),
        "cintapaseo": ((300746761, 264349670, 264349666), 1.6, 78, .092, None,
                       (10, 22, 34, 46, 58, 74, 98, 110, 123, 134, 146, 158, 167)),
        "cintasur": ((300746723, 300746756, 300746759), 201, 306, .017, 416,
                     (212, 224, 242, 255, 267, 279, 294, 326, 334, 347, 360, 373, 386, 399)),
    }[env.id]
    west, span, east = map(env.way, ids)
    if east[-1] == span[-1]:  # w300746734 starts at the promenade side.
        east = east[::-1]
    assert west[-1] == span[0] and span[-1] == east[0]
    line = west[:-1] + span + east[1:]
    stations = [0.]
    for a, b in zip(line, line[1:]):
        stations.append(stations[-1] + dist(a, b))
    first, last = stations[len(west)-1], stations[-len(east)]
    if env.id == "cintanorte":
        end = stations[-5]  # Open, at-grade turn out of the loop
    elif end is None:
        end = stations[-1]

    mix = env.kit.mix

    def point(s):
        i = min(bisect_right(stations, s)-1, len(line)-2)
        t = (s-stations[i])/(stations[i+1]-stations[i])
        return mix(line[i], line[i+1], t)

    def move(p, n, d):
        return p[0]+d*n[0], p[1]+d*n[1]

    def unit(a, b):
        length = dist(a, b)
        return (b[0]-a[0])/length, (b[1]-a[1])/length

    def walk(p):
        return env.ground(p)+.35

    # Compensate for the deck fall across both edges of the 13 m
    # carriageway. The governing edge changes with the northern pad.
    # On the short Paseo loop share the climb with the tagged span.
    depth = .94 if env.id == "cintasur" else .72
    road = max(env.ground(point(crest+d)) + d*fall for d in (0, 7, 14))
    high = road + .32 + 13*.015 + 5.23 + depth
    low = high - fall*(last-crest)
    h0, h1 = walk(point(start)), walk(point(end))
    summit = first + 6 if env.id == "cintapaseo" else first

    def height(s):
        if s <= start or s >= end:
            return walk(point(s))
        if s < summit:
            return h0+(high-h0)*(s-start)/(summit-start)
        if s <= crest:
            return high
        if s <= last:
            return high-fall*(s-crest)
        return low+(h1-low)*(s-last)/(end-last)

    # Miter each bend once across all swept profiles. Sample the long
    # street-level links separately so they follow the relief grid.
    # Haunch the deep southern girders onto a shallow seat over the
    # final five metres at each foot. Preserve the complete top grade.
    haunch = [start+5, end-5] if env.id == "cintasur" else []
    breaks = sorted(set(stations + [start, summit, crest, end] + haunch))
    cuts = [0.]
    for a, b in zip(breaks, breaks[1:]):
        count = ceil((b-a)/5) if b <= start or a >= end else 1
        cuts.extend(a+(b-a)*j/count for j in range(1, count))
        cuts.append(b)
    rows = []
    for i, s in enumerate(cuts):
        p = point(s)
        u = unit(point(cuts[i-1]), p) if i else unit(p, point(cuts[1]))
        v = unit(p, point(cuts[i+1])) if i+1 < len(cuts) else u
        scale = 1 + u[0]*v[0] + u[1]*v[1]
        n = (-(u[1]+v[1])/scale, (u[0]+v[0])/scale)
        rows.append((p, n, height(s), s))
    ramp = [row for row in rows if start <= row[3] <= end]

    # Sections run clockwise in the (left, up) plane. Stitch with no
    # internal end faces, and close the two exposed ends of each run.
    def sweep(part, rings, colors):
        part.face(colors[-1], *rings[0])
        for a, b in zip(rings, rings[1:]):
            for i, color in enumerate(colors):
                j = (i+1) % len(a)
                part.face(color, a[i], b[i], b[j], a[j])
        part.face(colors[-1], *reversed(rings[-1]))

    deck = env.Part(2, f"Crossing w{ids[1]} and walks")
    slab = []
    for p, n, h, s in rows:
        flare = min(1, 1+(s-start)/min(start, 4), 1-(s-end)/4)
        half = 1 + .35*max(0, flare)
        if env.id == "cintanorte" and s == stations[-1]:
            half = .82  # Stop short of cycleway w499546982
        # w300746723 hugs the west curb. Give the walk its width on
        # the land side, retaining the mapped line and both end nodes.
        offset = 0
        if env.id == "cintasur":
            verge = max(0, min(1, (s-17)/12, (107-s)/16))
            offset = -.99*verge
            half += .23*verge
        top = []
        for d in (offset-half, 0, offset+half):
            q = move(p, n, d)
            # Small crossfall on ground links avoids coplanar overlaps
            # at w562871138 and the junction with w300746748.
            z = h if start <= s <= end else walk(q)-.015*abs(d)
            top.append((*q, z))
        slab.append(top + [(x, y, z-.29) for x, y, z in reversed(top)])
    sweep(deck, slab, ("Path", "Path", "Plaster", "Beam", "Beam", "Plaster"))
    deck.finish()

    girders = env.Part(2, "Twin tapered box girders")
    rails = env.Part(2, "Mid White chords and kerbs")
    screen = env.Part(2, "Near Folded diagonal screens")

    def profile(part, offset, section, colors):
        def level(s, z):
            if part is girders and haunch:
                return max(z, -.58-.072*min(s-start, end-s))
            return z
        rings = [[(*move(p, n, offset+d), h+level(s, z)) for d, z in section]
                 for p, n, h, s in ramp]
        sweep(part, rings, colors)

    for sign in (-1, 1):
        profile(girders, sign*.83, ((-.23, -.28), (.23, -.28), (.14, -depth), (-.14, -depth)),
                ("Beam", "Cap", "Iron", "Cap"))
        profile(rails, sign*1.23, ((-.10, .16), (.10, .16), (.10, -.012), (-.10, -.012)),
                ("Chalk", "Plaster", "Beam", "Plaster"))
        profile(rails, sign*1.23, ((-.075, 1.14), (-.043, 1.18), (.043, 1.18),
                              (.075, 1.14), (.075, 1.045), (-.075, 1.045)),
                ("Chalk",)*6)

        # Stations on each actual rail edge keep the pattern even on
        # the inner and outer arcs. The triangular blades bury their
        # ends inside the raised kerb and the chamfered handrail.
        edge = [(*move(p, n, sign*1.23), h) for p, n, h, s in ramp]
        for i, (a, b) in enumerate(zip(edge, edge[1:])):
            t = unit(a[:2], b[:2])
            n = (-t[1], t[0])
            bays = max(1, round(dist(a[:2], b[:2])/2.35))
            for j in range(bays + (i == len(edge)-2)):
                x, y, z = mix(a, b, j/bays)
                post = [move(move((x, y), t, f), n, g)
                        for f, g in ((-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05))]
                rails.prism("Chalk", post, z+.145, z+1.065)
            for j in range(6*bays):
                ends = []
                for k in (j, j+1):
                    x, y, z = mix(a, b, k/(6*bays))
                    z += 1.064 if k % 2 else .14
                    ends.append([(*move(move((x, y), t, f), n, g), z)
                                 for f, g in ((-.023, -.019), (.023, -.019), (0, .023))])
                bottom, top = reversed(ends) if j % 2 else ends
                for k in range(3):
                    screen.face("Chalk", bottom[k-1], bottom[k], top[k], top[k-1])
    girders.finish()
    rails.finish()
    screen.finish()

    piers = env.Part(2, "Flared piers with blue bearing bands")
    for s in supports:
        p = point(s)
        t = unit(point(s-.2), point(s+.2))
        n = (-t[1], t[0])
        seat = height(s)-depth+.055
        base = env.ground(p)-.24

        # A narrow stem fans out to carry both webs. Keep the bearing
        # within the girders even on a pitched section.
        def rim(width, z):
            return [(*move(move(p, t, a), n, b), z) for a, b in
                    ((-.34, -width), (.34, -width), (.34, width), (-.34, width))]

        stem = rim(.39, base)
        neck = rim(.32, max(base+.08, seat-.91))
        assert neck[0][2] < seat-.22
        cap = rim(1.10, seat-.22)
        piers.face("Beam", *reversed(stem))
        for lower, upper, color in ((stem, neck, "Beam"), (neck, cap, "Plaster"),
                                    (cap, rim(1.10, seat-.12), "Rain")):
            for i in range(4):
                piers.face(color, lower[i-1], lower[i], upper[i], upper[i-1])
        piers.prism("Beam", [v[:2] for v in rim(1.13, seat)], seat-.12, seat)
    piers.finish()
