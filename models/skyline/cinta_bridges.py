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
        "cintacanchas": ((300746763,300746755,300746760),2.7,123,.024,None,
                         (15,28,47,62,73,94,108,135,148,161,175,188,202,216,231)),
        "cintamarbella": ((300746744,300746727,300746745),5.5,142,.031,277.2,
                          (16,29,43,56,70,84,98,110,126,151,164,177,191,207,222,237,251,263)),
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
    east=env.id in ("cintacanchas","cintamarbella")
    if east:
        # Include the secondary driveway where it is uphill from the
        # arterial. All controls are stations along the OSM approaches.
        begin,finish=(78,131) if env.id=="cintacanchas" else (113,149)
        road=max(env.ground(point(s)) + max(0,s-crest)*fall
                 for s in range(begin,finish+1))+.11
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

    # Original detail estimates for the straight southern bay. The two
    # fascia joints align with the existing supports that bracket it.
    fascia_joints = {}
    if env.id == "cintasur":
        for s in (294, 326):
            i = bisect_right(cuts, s)-1
            fascia_joints[i] = (s-cuts[i])/(cuts[i+1]-cuts[i])

    def fascia_joint(part, color, face, fraction):
        a, b, c, d = face
        half = .09/dist(a[:2], b[:2])
        opening = []
        for u, v in ((fraction-half, .22), (fraction+half, .22),
                     (fraction+half, .78), (fraction-half, .78)):
            opening.append(mix(mix(a, b, u), mix(d, c, u), v))
        # The second edge of the face points down on the left fascia
        # and up on the right. Move the pocket back against its normal.
        tx, ty = unit(a[:2], b[:2])
        inward = (-ty, tx) if d[2] > a[2] else (ty, -tx)
        recess = [(*move(p, inward, .045), p[2]) for p in opening]
        for i in range(4):
            j = (i+1) % 4
            part.face(color, face[i], face[j], opening[j], opening[i])
            part.face(color, opening[i], opening[j], recess[j], recess[i])
        part.face("Beam", *recess)

    # Sections run clockwise in the (left, up) plane. Stitch with no
    # internal end faces, and close the two exposed ends of each run.
    def sweep(part, rings, colors, joints=None):
        part.face(colors[-1], *rings[0])
        for k, (a, b) in enumerate(zip(rings, rings[1:])):
            for i, color in enumerate(colors):
                j = (i+1) % len(a)
                face = (a[i], b[i], b[j], a[j])
                if joints and k in joints and i in (2, 5):
                    fascia_joint(part, color, face, joints[k])
                else:
                    part.face(color, *face)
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
    sweep(deck, slab, ("Path", "Path", "Plaster", "Beam", "Beam", "Plaster"), fascia_joints)
    deck.finish()

    girders = env.Part(2, "Twin tapered box girders")
    rails = env.Part(2, "Mid Painted chords and kerbs")
    screen = env.Part(2, "Near Folded open pickets" if env.id == "cintasur"
                      else "Near Folded diagonal screens")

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
        if env.id == "cintasur":
            profile(rails, sign*1.23,
                    ((-.072, 1.105), (-.052, 1.148), (.052, 1.148), (.072, 1.105),
                     (.072, 1.065), (.052, 1.045), (-.052, 1.045), (-.072, 1.065)),
                    ("Chalk", "Chalk", "Chalk", "Chalk", "Plaster", "Plaster",
                     "Plaster", "Chalk"))
        else:
            profile(rails, sign*1.23, ((-.075, 1.14), (-.043, 1.18), (.043, 1.18),
                                  (.075, 1.14), (.075, 1.045), (-.075, 1.045)),
                    ("Burgundy" if east else "Chalk",)*6)

        # Space the infill on each actual rail edge and bury its ends
        # inside the raised kerb and grip.
        edge = [(*move(p, n, sign*1.23), h) for p, n, h, s in ramp]
        for i, (a, b) in enumerate(zip(edge, edge[1:])):
            t = unit(a[:2], b[:2])
            n = (-t[1], t[0])
            bays = max(1, round(dist(a[:2], b[:2])/2.35))
            for j in range(bays + (i == len(edge)-2)):
                x, y, z = mix(a, b, j/bays)
                post = [move(move((x, y), t, f), n, g)
                        for f, g in ((-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05))]
                rails.prism("Burgundy" if east else "Chalk", post, z+.145, z+1.065)
            if env.id == "cintasur":
                for j in range(bays):
                    for k in range(1, 5):
                        x, y, z = mix(a, b, (j+k/5)/bays)
                        ring = [move(move((x, y), t, f), n, g)
                                for f, g in ((-.022, -.018), (.022, -.018),
                                             (.022, .018), (-.022, .018))]
                        for u, v in zip(ring[-1:] + ring[:-1], ring):
                            screen.face("Chalk", (*u, z+.14), (*v, z+.14),
                                        (*v, z+1.064), (*u, z+1.064))
                continue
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

    if env.id == "cintasur":
        cross = env.Part(2, "Mid Sheltered cross-members")
        for s in (294, 304.7, 315.3, 326):
            rings = []
            for edge in (s-.15, s+.15):
                p = point(edge)
                tx, ty = unit(point(edge-.1), point(edge+.1))
                n = (-ty, tx)
                h = height(edge)
                # Bury the top in the slab and the lateral ends in the
                # inner webs. The bottom stays above the girder soffit.
                rings.append([(*move(p, n, d), h+z) for d, z in
                              ((-.62, -.27), (.62, -.27), (.67, -.64), (-.67, -.64))])
            sweep(cross, rings, ("Beam", "Beam", "Iron", "Beam"))
        cross.finish()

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

    if east:
        # Cream swan-neck lamps and maroon rails from the park photo.
        # Spacing and dimensions are estimates.
        from cinta import taper, disk
        from cinta_boats import strap
        from math import sin,cos,pi
        lamps=env.Part(6,"Mid Cinta bridge lights")
        caps=env.Part(6,"Near Luminaire heads")
        d=start+14
        while d<end-10:
            p=point(d)
            u=unit(point(d-.3),point(d+.3))
            n=(-u[1],u[0])
            z=height(d)
            a=move(p,n,1.21)
            taper(lamps,"Plaster",(*a,z+.09),(*a,z+3.72),.094,.061)
            lastp=(*a,z+3.72)
            for j in range(1,7):
                theta=j*pi/12
                q=move(a,n,-1.06*(1-cos(theta)))
                nextp=(*q,z+3.72+sin(theta))
                strap(lamps,"Chalk",lastp,nextp,.077)
                lastp=nextp
            caps.prism("Iron",disk(lastp,.29,10),z+4.55,z+4.742,"Plaster")
            caps.prism("Petal",disk(lastp,.245,10),z+4.51,z+4.561)
            d+=24
        lamps.finish()
        caps.finish()
