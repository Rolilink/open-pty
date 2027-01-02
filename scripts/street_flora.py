# SPDX-License-Identifier: GPL-3.0-or-later
"""Trees and planting for the centre's street scenes.

Habit, proportion and colour follow street photographs of Vía Argentina and
Calle Uruguay. Nothing is measured: heights, spreads, trunk sizes, colours and
species are estimates read by eye against bollards, kerbs and doors.

Points are (east, south, up) as in street_kit. All variation comes from
scene.rng, so a seed always grows the same plants. UVs stay local to each
plant because the finish shader's hash degrades on map-sized coordinates.
Trees take two parts: near holds leaf cards and twigs, core holds the trunk
and a few closed crown volumes that stand in for the tree from afar.
"""
from math import ceil, cos, dist, hypot, pi, sin, tau

from shapely import (LineString, MultiPoint, Point, constrained_delaunay_triangles,
                     delaunay_triangles, get_parts, segmentize)

from street_kit import blend, planar, polygons, shift

UP = (0, 0, 1)
GOLDEN = 2.39996
PALE_BARK, DARK_BARK, LIME = '9a8a72', '6b5d4c', 'e2dfd5'
# Shade to sun.
FEATHERY = '3f6323', '557d2a', '6d9632', '86a93c', '9fba4a'
BROAD = '2f4b21', '40622a', '527631', '678c38', '82a145'
CLIPPED = '3d6522', '55852a', '6b9c31', '86b23c'
FRONDS = '3f6a28', '52802f', '6b963a'
HELICONIA = '3d6b26', '528630', '6f9f3c'
BUSHY = '33551f', '456d27', '5a8530', '74a03a'


# Vectors --------------------------------------------------------------------
def add(p, *terms):
    """p plus any number of (vector, length) terms."""
    return tuple(p[k]+sum(v[k]*t for v, t in terms) for k in range(3))


def cross(a, b):
    return a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]


def unit(v):
    size = hypot(*v) or 1
    return tuple(c/size for c in v)


def heading(azimuth, rise):
    """Unit vector at an azimuth, lifted by an angle above the horizon."""
    return cos(azimuth)*cos(rise), sin(azimuth)*cos(rise), sin(rise)


def pick(rng, tones, light):
    """One of the tones, shade to sun, for a light level 0 to 1 with scatter."""
    i = light*(len(tones)-1)+rng.uniform(-.8, .8)
    return tones[round(min(len(tones)-1, max(0, i)))]


# Pieces ---------------------------------------------------------------------
def limb(part, color, path, radii, sides=5):
    """Open tapered pipe with bark UVs. A final radius of 0 closes to a point."""
    rings, along, ref = [], [0], (1, .31, .07)
    for i, p in enumerate(path):
        a, b = path[max(0, i-1)], path[min(len(path)-1, i+1)]
        d = unit([v-u for u, v in zip(a, b)])
        ref = unit(cross(cross(d, ref), d))
        up = cross(d, ref)
        rings.append([add(p, (ref, radii[i]*cos(tau*j/sides)), (up, radii[i]*sin(tau*j/sides))) for j in range(sides)])
        if i:
            along.append(along[-1]+dist(path[i-1], p))
    girth = tau*max(radii)/sides
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(sides):
            u, v, s, t = girth*j, girth*(j+1), along[i], along[i+1]
            k = (j+1) % sides
            if radii[i+1]:
                part.face(color, a[j], a[k], b[k], b[j], uv=[(u, s), (v, s), (v, t), (u, t)])
            else:
                part.face(color, a[j], a[k], path[i+1], uv=[(u, s), (v, s), (u, t)])


def lobe(part, color, rng, c, radius, rise, drop, sides=6, rings=((0, 1),), rough=.14, scale=1):
    """Closed irregular crown volume. rings are (level -1 to 1, width 0 to 1)."""
    turn, grid = rng.uniform(0, tau), []
    for level, width in rings:
        h = level*(rise if level > 0 else drop)
        grid.append([add(c, (heading(turn+tau*i/sides, 0), radius*width*rng.uniform(1-rough, 1+rough)),
                         (UP, h+rise*rng.uniform(-rough, rough))) for i in range(sides)])
    shift_ = rng.uniform(0, 9), rng.uniform(0, 9)

    def face(*points):
        local = planar([add(p, (c, -1)) for p in points])
        part.face(color, *points, uv=[(u*scale+shift_[0], v*scale+shift_[1]) for u, v in local])
    low, high = add(c, (UP, -drop)), add(c, (UP, rise))
    for i in range(sides):
        j = (i+1) % sides
        face(low, grid[0][j], grid[0][i])
        for a, b in zip(grid, grid[1:]):
            face(a[i], a[j], b[j], b[i])
        face(grid[-1][i], grid[-1][j], high)


def card(part, color, rng, c, n, size, roll=None):
    """Leaf cluster centred on c and facing n. Leaves grow with the card.

    Cards sit at u -48 to -8, one per 8 m cell, so the finish shader can tell
    where a cluster ends. Closed volumes stay on positive u.
    """
    a = unit(cross(n, heading(rng.uniform(0, tau) if roll is None else roll, .3)))
    b = cross(n, a)
    u, v = -12-8*rng.randrange(5), 4+8*rng.randrange(5)
    flat = [(x*rng.uniform(.5, .62), y*rng.uniform(.5, .62)) for x, y in ((-1, -.8), (.8, -1), (1, .8), (-.8, 1))]
    part.face(color, *[add(c, (a, x*size), (b, y*size)) for x, y in flat], uv=[(u+x, v+y) for x, y in flat])


def spray(part, color, p, d, n, length, width, sag=.3, widest=.5, scale=.5):
    """Pointed frond or leaf from p along d, creased where its tip starts to hang."""
    s = unit(cross(d, n))
    n = cross(s, d)
    flat = [(0, 0, 0), (widest, .5, 0), (1, 0, -sag), (widest, -.5, 0)]
    q = [add(p, (d, a*length), (s, b*width), (n, c*length)) for a, b, c in flat]
    uv = [(a*length*scale, b*width*scale) for a, b, _ in flat]
    for i, j, k in ((0, 1, 3), (1, 2, 3)):
        part.face(color, q[i], q[j], q[k], uv=[uv[i], uv[j], uv[k]])


# Trees ----------------------------------------------------------------------
def feathery_tree(scene, near, core, x, z, h, height=8, spread=4.5):
    """Airy pinnate shade tree in drooping layers. spread is the crown radius."""
    rng = scene.rng
    bark = ('Foliage', blend(PALE_BARK, DARK_BARK, rng.uniform(0, .4)), 'bark')
    k, turn = height/8, rng.uniform(0, tau)
    lean, fork = heading(turn, 0), min(3, max(2.2, height*.31))
    root = (x, z, h)
    top = add(root, (lean, .38*k), (UP, fork))
    limb(core, bark, [add(root, (UP, -.15)), add(root, (lean, .05), (UP, .45)), top],
         [.25*k, .17*k, .14*k], 6)
    # Three leaders each carry one upper and two lower leaf pads.
    pads = [(add(root, (lean, .4*k), (UP, height*.86)), spread*.42, 1, None)]
    for i in range(3):
        a = turn+pi+tau*i/3+rng.uniform(-.3, .3)
        elbow = add(top, (heading(a, .95), 1.3*k))
        high = add(root, (heading(a+rng.uniform(-.3, .3), 0), spread*.44), (UP, height*rng.uniform(.68, .76)))
        end = tuple(u*.35+v*.65 for u, v in zip(elbow, high))
        limb(core, bark, [add(top, (UP, -.12)), elbow, end], [.11*k, .075*k, .04*k], 3)
        pads.append((high, spread*.42, .7, end))
        for side in (-.52, .52):
            pads.append((add(root, (heading(a+side, 0), spread*rng.uniform(.60, .74)),
                             (UP, max(2.1+.4*spread, height*rng.uniform(.47, .59)))), spread*.38, .35, elbow))
    for c, radius, _, start in pads:
        if start:
            limb(near, bark, [start, add(c, (UP, -.1*radius))], [.04*k, 0], 3)
    for level, reach in (.56, .60), (.805, .44):
        lobe(core, ('Foliage', FEATHERY[1], 'feather'), rng, add(root, (lean, .3*k), (UP, height*level)),
             spread*reach, height*.11, height*.07, 5, ((-.3, .85), (.35, .8)), .16, .8)
    for c, radius, light, _ in pads:
        # Flat clusters fill a pad and pointed fronds hang from its rim.
        for i in range(8):
            t, a = ((i+.5)/8)**.5, i*GOLDEN+rng.uniform(-.3, .3)
            p = add(c, (heading(a, 0), radius*t*.78), (UP, radius*(.24-.42*t*t)+rng.uniform(-.1, .1)))
            tone = pick(rng, FEATHERY, light*.55+.45*(1-t))
            card(near, ('Foliage', tone, 'feather'), rng, p, heading(a, pi/2-.75*t+rng.uniform(-.3, .3)),
                 radius*rng.uniform(.95, 1.2))
        for i in range(6):
            a = tau*i/6+rng.uniform(-.4, .4)
            rise, size = rng.uniform(-.75, .15), radius*rng.uniform(.62, .85)
            p = add(c, (heading(a, 0), radius*rng.uniform(.45, .62)), (UP, -radius*rng.uniform(0, .25)))
            spray(near, ('Foliage', pick(rng, FEATHERY, light*.6+.15), 'palm'), p, heading(a, rise),
                  heading(a, rise+pi/2),
                  size, size*.44, rng.uniform(.2, .5), scale=.7)


def crown(near, rng, lobes, tones, count, size, lift=.35, tilt=.5, drop=.5):
    """Leaf cards over the outer faces of several (centre, radius, rise) lobes.
    drop is how far they hang below a centre, as a share of its rise."""
    total = sum(r*r for _, r, _ in lobes)
    bottom = min(c[2]-.4*t for c, _, t in lobes)
    top = max(c[2]+t for c, _, t in lobes)
    for c, radius, rise in lobes:
        n = round(count*radius*radius/total)
        for i in range(n):
            # Even spread from the top to just under the equator.
            level = 1-1.45*(i+.5)/n
            flat, a = (1-level*level)**.5, i*GOLDEN+rng.uniform(-.25, .25)
            p = add(c, (heading(a, 0), radius*flat*rng.uniform(.9, 1.08)),
                    (UP, rise*(level if level > 0 else level*drop/.45)*rng.uniform(.92, 1.05)))
            if any(q is not c and hypot((p[0]-q[0])/r, (p[1]-q[1])/r, (p[2]-q[2])/t) < .8 for q, r, t in lobes):
                continue
            out = unit((cos(a)*flat+rng.uniform(-tilt, tilt), sin(a)*flat+rng.uniform(-tilt, tilt),
                        level*radius/rise+lift+rng.uniform(-tilt, tilt)))
            light = (p[2]-bottom)/(top-bottom)
            card(near, ('Foliage', pick(rng, tones, light), 'leaf'), rng, p, out, size*rng.uniform(.8, 1.2))


def broad_tree(scene, near, core, x, z, h, height=9, spread=4.2, painted=False):
    """Dense dark broadleaf on heavy stems. painted adds the limewashed base."""
    rng = scene.rng
    k, turn = height/9, rng.uniform(0, tau)
    bark = ('Foliage', DARK_BARK, 'bark')
    root, fork = (x, z, h), 2.9*k if painted else 1.3*k
    lean = heading(turn, 0)
    top = add(root, (lean, .15*k), (UP, fork))
    if painted:
        line = add(root, (lean, .07*k), (UP, 1.65))
        limb(core, ('Foliage', LIME, 'bark'), [add(root, (UP, -.15)), add(root, (UP, .35)), line],
             [.56*k, .39*k, .34*k], 6)
        limb(core, bark, [line, top], [.34*k, .29*k], 6)
    else:
        limb(core, bark, [add(root, (UP, -.15)), add(root, (UP, .4)), top], [.35*k, .23*k, .20*k], 7)
    lobes = [(add(root, (lean, -.3*k), (UP, height*.74)), spread*.62, height*.26)]
    for i in range(3):
        a = turn+tau*i/3+rng.uniform(-.25, .25)
        c = add(root, (heading(a, 0), spread*rng.uniform(.42, .5)), (UP, height*rng.uniform(.56, .66)))
        lobes.append((c, spread*rng.uniform(.52, .6), height*rng.uniform(.17, .21)))
        elbow = add(top, (heading(a, 1.05), (height*.56-fork)*.55))
        limb(core, bark, [add(top, (UP, -.35), (heading(a, 0), .07*k)), elbow, c], [(.23 if painted else .17)*k, .12*k, .06*k], 3)
    lobe(core, ('Foliage', BROAD[0], 'leaf'), rng, add(root, (UP, height*.63)), spread*.70, height*.29, height*.12, 9,
         ((-.25, .95), (.45, .84)), .12)
    crown(near, rng, lobes, BROAD, 270, 1.35*(spread/4.2), drop=.6)


def banyan(scene, near, mid, core, x, z, h, height=12, spread=7.5):
    """Old fig with a fluted trunk, long boughs and curtains of aerial roots."""
    rng = scene.rng
    bark, root = ('Foliage', '5d5347', 'bark'), (x, z, h)
    # Several fused stems read as one fluted trunk.
    for i in range(6):
        a = tau*i/6+rng.uniform(-.2, .2)
        foot, waist = add(root, (heading(a, 0), rng.uniform(.95, 1.25)), (UP, -.2)), add(root, (heading(a, 0), .42), (UP, 1.1))
        limb(mid, bark, [foot, waist, add(root, (heading(a+.5, 0), .5), (UP, 3.1))], [.3, .36, .3], 5)
    lobes = [(add(root, (UP, height*.76)), spread*.6, height*.24)]
    for i in range(5):
        a = tau*i/5+rng.uniform(-.2, .2)
        c = add(root, (heading(a, 0), spread*rng.uniform(.52, .62)), (UP, height*rng.uniform(.56, .66)))
        lobes.append((c, spread*rng.uniform(.46, .54), height*rng.uniform(.16, .2)))
        fork, elbow = add(root, (heading(a, 0), .4), (UP, 2.7)), add(root, (heading(a, 0), spread*.3), (UP, height*.45))
        limb(mid, bark, [fork, elbow, c], [.3, .2, .09], 4)
        for _ in range(7):
            t = rng.uniform(.25, 1)
            top = add(root, (heading(a+rng.uniform(-.22, .22), 0), spread*(.2+.42*t)), (UP, height*(.4+.16*t)))
            low = rng.uniform(1.3, 3.2)
            near.tube(bark, [top, (top[0]+rng.uniform(-.12, .12), top[1]+rng.uniform(-.12, .12), h+low)], rng.uniform(.012, .03), 3)
    lobe(core, ('Foliage', BROAD[0], 'leaf'), rng, add(root, (UP, height*.64)), spread*.74, height*.3, height*.1, 10,
         ((-.25, .95), (.45, .84)), .12)
    crown(near, rng, lobes, BROAD, 480, 1.6, drop=.7)


def round_tree(scene, near, core, x, z, h, height=3.8, spread=1.8, clipped=True):
    """Clipped ball on short twisted stems, or a small rounded street tree."""
    rng = scene.rng
    turn, tones = rng.uniform(0, tau), CLIPPED if clipped else BROAD
    root = (x, z, h)
    rise = min(spread, height*.45) if clipped else height*.30
    c = add(root, (UP, height-rise))
    bark = ('Foliage', PALE_BARK if clipped else DARK_BARK, 'bark')
    fork = add(root, (heading(turn, 0), .08), (UP, (height-2*rise)*.5 if clipped else height*.36))
    limb(core, bark, [add(root, (UP, -.1)), fork], [.15, .11] if clipped else [.10, .075], 5)
    for i in range(3):
        a = turn+tau*i/3
        limb(core, bark, [add(fork, (UP, -.05)), add(c, (heading(a, 0), spread*.45), (UP, -rise*.25))], [.07, .03], 3)
    if clipped:
        lobe(core, ('Foliage', tones[1], 'leaf'), rng, c, spread, rise, rise*.35, 10,
             ((-.3, .97), (.2, 1), (.56, .84), (.86, .5)), .03, 1.6)
        crown(near, rng, [(c, spread, rise)], tones, 50, spread*.38, .1, .28, .33)
    else:
        lobe(core, ('Foliage', tones[0], 'leaf'), rng, c, spread*.85, rise*.85, rise*.45, 7, ((-.35, .88), (.45, .9)),
             .14, 1.4)
        crown(near, rng, [(c, spread*.9, rise)], tones, 62, spread*.62, .3, .55)


def palm(scene, near, core, x, z, h, height=7, fronds=15, reach=2.7):
    """Palm with a ringed pale trunk and green crownshaft. height is to the shaft top."""
    rng = scene.rng
    lean, root, k = heading(rng.uniform(0, tau), 0), (x, z, h), height/7
    shaft = height-.95*k
    spine = [add(root, (lean, .22*k*(t*t)), (UP, shaft*t if t else -.1)) for t in (0, .05, .28, .52, .76, 1)]
    radii = [.21*k, .16*k, .125*k, .12*k, .11*k, .10*k]
    for i, (a, b) in enumerate(zip(spine, spine[1:])):
        limb(core, ('Foliage', ('a9a294', 'b9b2a3')[i % 2], 'bark'), [a, b], radii[i:i+2], 6)
    top = add(spine[-1], (UP, .95*k))
    limb(core, ('Foliage', '7c9a45'), [spine[-1], add(spine[-1], (UP, .3*k)), top], [.12*k, .13*k, .06*k], 6)
    lobe(core, ('Foliage', FRONDS[0], 'feather'), rng, add(top, (UP, -.1)), reach*.5, .5*k, .28*k, 5)
    for i in range(fronds):
        a, t = i*GOLDEN+rng.uniform(-.15, .15), i/(fronds-1)
        rise, curl = 1.35-1.1*t, rng.uniform(.46, .60)
        size, tone = reach*rng.uniform(.9, 1.1)*(1-.12*(1-t)), pick(rng, FRONDS, 1-t)
        p, rib, along = top, [], 0
        for s, half in ((0, .03), (.26, .30), (.34, .34), (.40, 0)):
            along += s*size
            p = add(p, (heading(a, rise), s*size))
            rise -= curl*(1+s)
            rib.append((p, half*k, along, rise))
        side = (-sin(a), cos(a), 0)
        for sign in (1, -1):
            edge = [add(p, (side, sign*half), (UP, -.55*half)) for p, half, _, _ in rib]
            for (p, v, s, _), (q, w, t_, _), e, f in zip(rib, rib[1:], edge, edge[1:]):
                # Coarser leaflets than life, so they survive at street distance.
                points, uv = [p, q, f, e], [(s*.6, 0), (t_*.6, 0), (t_*.6, sign*w*.6), (s*.6, sign*v*.6)]
                if not w:
                    del points[2], uv[2]
                if sign < 0:
                    points, uv = points[::-1], uv[::-1]
                near.face(('Foliage', tone, 'palm'), *points, uv=uv)


# Clumps ---------------------------------------------------------------------
def fan(part, color, rng, p, azimuth, width, length, lean, curl=0, foot=.35, blade=.028):
    """Blades from a narrow foot. lean tilts the card out, curl bends its upper half."""
    side, out = (-sin(azimuth), cos(azimuth), 0), heading(azimuth, 0)
    u, span = .028*rng.randrange(40), width*.028/blade
    rows, q = [], add(p, (UP, -.03))
    steps = [(0, foot, lean), (1, 1, lean)] if not curl else [(0, foot, lean), (.55, .85, lean), (1, 1, lean+curl)]
    last = 0
    for v, w, tilt in steps:
        q = add(q, (out, sin(tilt)*(v-last)*length), (UP, cos(tilt)*(v-last)*length))
        last = v
        rows.append(([add(q, (side, -w*width/2)), add(q, (side, w*width/2))], v))
    for ((a, b), s), ((c, d), t) in zip(rows, rows[1:]):
        part.face(color, b, a, c, d, uv=[(u+span, s), (u, s), (u, t), (u+span, t)])


def heliconia(scene, part, x, z, h, size=1.5):
    """Clump of upright broad leaves with a few red bracts. size is its height."""
    rng = scene.rng
    p, turn = (x, z, h), rng.uniform(0, tau)
    for i in range(3):
        fan(part, ('Foliage', HELICONIA[0], 'blade'), rng, p, turn+pi*i/3, size*.8, size*rng.uniform(.6, .8), 0,
            foot=.25, blade=.1)
    for i in range(37):
        t, a = ((i+.5)/37)**.5, i*GOLDEN+turn
        lift = 1.4-.85*t+rng.uniform(-.25, .25)
        base = add(p, (heading(a, 0), size*.26*t), (UP, size*rng.uniform(.02, .5)))
        leaf = size*rng.uniform(.5, .74)
        spray(part, ('Foliage', pick(rng, HELICONIA, rng.random()), 'plain'), base, heading(a, lift),
              heading(a, lift+pi/2),
              leaf, leaf*.27, rng.uniform(.05, .35), .5)
    for i in range(2):
        a, lift = turn+i*GOLDEN, rng.uniform(1.15, 1.45)
        base = add(p, (heading(a, 0), size*rng.uniform(.04, .2)), (UP, size*.66))
        spray(part, ('Foliage', ('c2502c', 'd0662f')[i % 2], 'plain'), base, heading(a, lift), heading(a, lift+pi/2),
              size*rng.uniform(.2, .28), size*.06, -.05, .72)


def spider(scene, part, x, z, h, size=.45):
    """Arching strap leaves with pale margins. size is the clump height."""
    rng = scene.rng
    turn = rng.uniform(0, tau)
    for i in range(4):
        a = turn+tau*i/4+rng.uniform(-.25, .25)
        fan(part, ('Foliage', ('a6b577', '76954a')[i % 2], 'blade'), rng, (x, z, h), a, size*1.5,
            size*rng.uniform(1.15, 1.4),
            rng.uniform(.25, .45), .8, foot=.14, blade=.05)
    for i in range(4):
        a = turn+.8+tau*i/4+rng.uniform(-.3, .3)
        spray(part, ('Foliage', ('97ab68', 'b8c388')[i % 2], 'plain'), (x, z, h-.02), heading(a, 1.05),
              heading(a, 1.05+pi/2),
              size*rng.uniform(1, 1.25), size*.09, rng.uniform(.3, .5), .4)


def sansevieria(scene, part, x, z, h, size=.85):
    """Stiff upright swords with yellow margins. size is the clump height."""
    rng = scene.rng
    turn = rng.uniform(0, tau)
    for i in range(3):
        a = turn+pi/3*i
        fan(part, ('Foliage', ('5d7c3c', '4d6b34', '8b9a4a')[i], 'blade'), rng, (x, z, h), a, size*.6, size*.95, 0,
            foot=.75, blade=.055)
    for i in range(9):
        a, lift = turn+i*GOLDEN, 1.52-.045*i+rng.uniform(-.1, .1)
        base = add((x, z, h-.03), (heading(a, 0), size*.27*(i/8)**.5))
        spray(part, ('Foliage', ('c9c071', '6f8c42', 'a9ad5a')[i % 3], 'plain'), base, heading(a, lift),
              heading(a, lift+pi/2),
              size*rng.uniform(.85, 1.15), size*.085, rng.uniform(-.04, .06), .4)


def row(plant, scene, part, points, h_fn, spacing=.7, jitter=.12, **options):
    """Repeat a clump along a line."""
    line = LineString(points)
    n = max(1, round(line.length/spacing))
    for i in range(n):
        x, z = line.interpolate((i+.5)*line.length/n).coords[0]
        x, z = x+scene.rng.uniform(-jitter, jitter), z+scene.rng.uniform(-jitter, jitter)
        plant(scene, part, x, z, h_fn(x, z), **options)


def spider_row(scene, part, points, h_fn, spacing=.6, size=.45):
    row(spider, scene, part, points, h_fn, spacing, size=size)


def shrub(scene, part, x, z, h, size=1.2):
    """Loose rounded bush. size is its height."""
    rng = scene.rng
    c = (x, z, h+size*.45)
    lobe(part, ('Foliage', BUSHY[0], 'leaf'), rng, c, size*.48, size*.42, size*.5, 6, scale=1.7)
    crown(part, rng, [(c, size*.52, size*.5)], BUSHY, 23, size*.6, .25, .6)


# Beds -----------------------------------------------------------------------
def hedge(scene, part, line_points, h_fn, width=.7, height=.8, loose=False):
    """Low hedge along a line. loose raises and scatters the leaf cards."""
    rng, line = scene.rng, LineString(line_points)
    n = max(1, ceil(line.length/1.6))
    marks = sorted([line.project(Point(p)) for p in line.coords[1:-1]]+[line.length*i/n for i in range(1, n)])
    stops = [0]
    for s in marks:
        if s-stops[-1] > .12 and line.length-s > .12:
            stops.append(s)
    stops.append(line.length)
    rows = []
    for s in stops:
        a, b = (line.interpolate(min(line.length, max(0, s+t))).coords[0] for t in (-.05, .05))
        d = unit((b[0]-a[0], b[1]-a[1], 0))
        p = line.interpolate(s).coords[0]
        rows.append([(*shift(p, d, 0, side*width/2*f), h_fn(*p)+g) for side, f, g in
                     ((-1, 1, -.04), (-1, .94, height*.93), (1, .94, height*.93), (1, 1, -.04))])
    for inset, color, scale in ((.07, ('Foliage', '23391a', 'plain'), 1), (0, ('Foliage', BUSHY[1], 'leaf'), 2.2)):
        shells = []
        for r in rows:
            mid = [(r[0][k]+r[3][k])/2 for k in range(3)]
            f = 1-2*inset/width
            shells.append([(mid[0]+(x-mid[0])*f, mid[1]+(z-mid[1])*f, y-(inset if i in (1, 2) else 0)) for i,
                           (x, z, y) in enumerate(r)])
        for s, t, a, b in zip(stops, stops[1:], shells, shells[1:]):
            for i, v, w in ((0, 0, height), (1, height, height+width), (2, 0, height)):
                part.face(color, a[i+1], a[i], b[i], b[i+1], uv=[(s*scale, w*scale), (s*scale, v*scale),
                                                                 (t*scale, v*scale), (t*scale, w*scale)])
        for end, ring in ((0, shells[0]), (1, shells[-1])) if not inset else ():
            part.face(color, *(ring if end else ring[::-1]), uv=[(v*scale, w*scale) for v,
                                                                 w in ((0, 0), (0, height), (width, height), (width, 0))])
    # Whatever the shell leaves of 26 triangles per metre goes to leaf cards.
    n = max(0, int(min(6.5*line.length, 13*line.length-6*(len(stops)-1)-2)))
    for i in range(n):
        s = (i+rng.random())*line.length/n
        p, (a, b) = line.interpolate(s).coords[0], (line.interpolate(min(line.length,
                                                                         max(0, s+t))).coords[0] for t in (-.05, .05))
        d = unit((b[0]-a[0], b[1]-a[1], 0))
        side, face = (-1, 0, 1)[i % 3], i % 4 == 3
        lift = height*rng.uniform(.25, .7) if side and face else height*rng.uniform(.9, .97)
        c = (*shift(p, d, 0, side*width*.46+(0 if side else rng.uniform(-.2, .2)*width)), h_fn(*p)+lift)
        out = unit((-d[1]*side+rng.uniform(-.3, .3), d[0]*side+rng.uniform(-.3, .3), .2 if side and face else 3))
        card(part, ('Foliage', pick(rng, BUSHY, .36), 'leaf'), rng, c, out, .6 if loose else .42)


def groundcover(scene, part, shape, h_fn, height=.4):
    """Low bushy bed: a lumpy leafy top that rolls down to the ground at its edge."""
    rng = scene.rng
    for poly in polygons(shape):
        # A strip much narrower than the shoulder still gets a top.
        shoulder, points = min(.22, height*.5, .6*poly.area/poly.length), {}
        for shape_, level in ((poly, -.03), (poly.buffer(-shoulder), height*.72)):
            for piece in polygons(shape_):
                piece = segmentize(piece.simplify(.1), .8)
                for ring in (piece.exterior, *piece.interiors):
                    points.update(dict.fromkeys(ring.coords[:-1], level))
        west, north, east, south = poly.bounds
        inner = poly.buffer(-shoulder-.3)
        for i in range(ceil((east-west)/.9)):
            for j in range(ceil((south-north)/.9)):
                p = west+(i+rng.uniform(.2, .8))*.9, north+(j+rng.uniform(.2, .8))*.9
                if inner.contains(Point(p)):
                    points[p] = height*rng.uniform(.72, 1.05)
        for core in polygons(poly.buffer(-.55*shoulder)):
            for tri in get_parts(constrained_delaunay_triangles(core.simplify(.05))):
                ring = tri.exterior.coords[:3] if tri.exterior.is_ccw else tri.exterior.coords[2::-1]
                part.face(('Foliage', '23391a', 'plain'), *[(*p, h_fn(*p)+height*.5) for p in ring])
        for tri in get_parts(delaunay_triangles(MultiPoint(list(points)))):
            if tri.area < 1e-3 or not poly.buffer(.02).contains(tri.representative_point()):
                continue
            a, b, c = tri.exterior.coords[:3]
            if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) < 0:
                b, c = c, b
            q = [(*p, h_fn(*p)+points[p]) for p in (a, b, c)]
            local = planar([(x-west, z-north, y-q[0][2]) for x, z, y in q])
            part.face(('Foliage', BUSHY[1], 'leaf'), *q, uv=[(60+u*2, v*2) for u, v in local])
        for p, level in points.items():
            if level > 0:
                a = rng.uniform(0, tau)
                for dx, dz in ((0, 0), (.35, .2)):
                    q = p[0]+dx*cos(a), p[1]+dx*sin(a)+dz
                    if poly.contains(Point(q)):
                        card(part, ('Foliage', pick(rng, BUSHY, .42), 'leaf'), rng, (*q, h_fn(*q)+level-.01),
                             heading(a+dx, rng.uniform(.7, 1.3)), .5)


def tufts(scene, part, shape, h_fn, density=.5, height=.16):
    """Grass tufts, density per square metre."""
    rng = scene.rng
    for poly in polygons(shape):
        west, north, east, south = poly.bounds
        for _ in range(round(density*(east-west)*(south-north))):
            x, z = rng.uniform(west, east), rng.uniform(north, south)
            if poly.contains(Point(x, z)):
                a, s = rng.uniform(0, tau), height*rng.uniform(.6, 1.3)
                for turn in (0, 1.7):
                    fan(part, ('Foliage', pick(rng, ('57752c', '6f8c37', '8a9c48'), .5), 'blade'), rng,
                        (x, z, h_fn(x, z)), a+turn,
                        s*1.2, s, .2, foot=.4, blade=.03)
