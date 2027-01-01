# SPDX-License-Identifier: GPL-3.0-or-later
"""Miraflores, Z3. Static exterior, original geometry © Open PTY, CC BY 4.0.
Plan © OpenStreetMap contributors, ODbL 1.0, Panama 2026-12-26.
See SOURCES.md for modified Copernicus grade and notices. Rebuild from root
with bpy 5.3.1 and Shapely 2.1, python -B models/skyline/miracanal.py.

Factual observations from supplied Commons 51277 (parallel lanes),
69917227/69917237/69917244 and 36463936 (gallery, rails, coping and house clearance),
69917242/69917250 and 36463937 (ramps, lamps, wall returns), 69917231/69917243
(towing units). No image data. Widths outside mapped rings, all elevations,
finishes, equipment counts, poses, ramps and terminations are artistic estimates.
2027-01-01 revision: cast courses, steel landings and apron detailing.
The contrasting freeboards in 36463937 inform a static upper pool estimate.
"""
from bisect import bisect_right
from math import atan2, ceil, cos, dist, floor, hypot, sin, tau
from random import Random

from shapely import Polygon, Point, constrained_delaunay_triangles
from cinta_host import build
from cinta import blend, disk, left, shift, unit

# Gate ends also give the long walls of r11382234 and r11491019.
# Sorted from lake to outfall, each triplet goes from SW to NE.
BASE = [-7867.518, -2932.746]
NE = [
    ('w69545329', 7, (-8117.544, -3201.987), (-8109.033, -3220.48), (-8093.516, -3223.566)),
    ('w854668042', 1, (-8097.299, -3181.294), (-8089.425, -3200.848), (-8073.678, -3203.248)),
    ('w69546000', 5, (-7883.963, -2963.222), (-7876.749, -2980.409), (-7861.057, -2985.397)),
    ('w69963271', 5, (-7864.466, -2943.292), (-7859.111, -2961.375), (-7842.352, -2966.23)),
    ('w206283728', 4, (-7635.867, -2709.614), (-7629.917, -2726.658), (-7613.488, -2731.745)),
    ('w69545427', 7, (-7582.994, -2655.563), (-7574.703, -2672.706), (-7561.892, -2678.889)),
]
SW = [
    ('w69545345', 7, (-8154.735, -3169.117), (-8147.587, -3185.95), (-8129.19, -3190.629)),
    ('w854668044', 1, (-8134.644, -3148.49), (-8126.825, -3166.009), (-8108.714, -3170.046)),
    ('w69546001', 5, (-7918.053, -2926.193), (-7913.258, -2944.176), (-7895.213, -2950.038)),
    ('w206283729', 3, (-7901.36, -2909.05), (-7896.026, -2925.596), (-7877.838, -2931.369)),
    ('w206283727', 4, (-7672.343, -2674), (-7667.691, -2690.226), (-7649.063, -2695.944)),
    ('w69545326', 10, (-7618.503, -2618.733), (-7612.026, -2633.83), (-7597.488, -2642.49)),
]
# Adjacent canal nodes for the four approach tangents, upstream then downstream.
LINKS = {
    'w179053885': (6, (-8495.885, -3618.378)),
    'w472165609': (2, (-7257.646, -2361.298)),
    'w472165615': (3, (-8533.978, -3581.791)),
    'w179053886': (8, (-7297.355, -2324.789)),
}
HOUSE = [  # w516775942 v1
    (-7876.507, -2950.326), (-7850.423, -2922.72),
    (-7858.528, -2915.166), (-7884.612, -2942.772),
]
GALLERY = [  # w388289618 v2
    (-7799.926, -3022.239), (-7791.008, -3013.468),
    (-7794.318, -3010.139), (-7786.235, -3002.198),
    (-7815.487, -2972.822), (-7844.595, -3001.435),
    (-7819.05, -3027.094), (-7806.942, -3015.193),
]

# All other nodes of w472165613/612/611/610 and w472165616/617/618/619
# are gate mitres, in that order. Two additional ring nodes on the NE bank.
EXTRA = [(-7830.519, -2954.12), (-7632.678, -2751.609)]
ESTIMATE = ("Visual estimates in metres EGM2008. Water 16.82 / upper pool "
            "NE 12.1 or SW 14.9 / 14.9 / 10.2 / 6.35 / 4.18 to grade 3. "
            "Deck 19.4 / 13.55 / 9.05. No surveyed heights.")
PLAN = dict(regions=dict(miracanal=dict(
    title="Miraflores | Twin chambers", feature="r11382234", base=BASE,
    terrainBounds=[-8260, -3400, -7440, -2460])),
    features={k: dict(points=pts, version=v) for k, v, *pts in NE + SW},
    estimates=ESTIMATE)
COLLECTIONS = ["Water reaches", "Mooring walls", "Aprons and switches",
               "Paired leaves", "High lights", "Quay fittings", "Towing units"]
PAINT = {key: (kind, value) for kind, palette in {
    'Glass': dict(Lake='639a97', Jade='609496', Reed='60908b', Tide='588988',
                  Lee='456f72', Wind='78a6a2', Ripple='6f9e9c', Sun='a6c1af',
                  Tint='263e4a', Reflection='50717e', Lens='fff9df'),
    'Concrete': dict(Quay='aa9e89', Patch='b9af9b', Seal='8c8273', Coping='c8bda7',
                     Pour='756f64', Return='897f71', Wet='454c47', Damp='5b5b50',
                     Wash='656359', Tar='373c3b', Groove='292f2f', Salt='807a6d',
                     Silt='525650', Bloom='63635c', Runoff='494d48', Joint='393c38'),
    'Metal': dict(Gate='313b44', Plate='414e5b', Angle='556271', Seam='202b31',
                  Track='534e49', Bright='b2afa3', Rack='302f2d', Galvanized='929c9e',
                  Silver='c3ccce', Shell='d6d8d0', Steel='647176', Tire='333b41',
                  Vent='46555d', Grate='7d8988', Chrome='d8dfdd'),
    'Paint': dict(Yellow='ffb625', Lemon='ffce42', Ochre='c38425', Cream='f2eddb',
                  Signal='c3392e', Navy='254574', Black='232a30', Green='369678')
}.items() for key, value in palette.items()}

# Work in a right-handed frame u down the cut, v towards the visitor side.
C = 1 / hypot(1, 1.025)
S = 1.025 * C
START, END = -397, 460
# Preserve the original export datum after removing the hanging wall strips.
BED = 2.05


def uv(p):
    x, y = p
    return C*x - S*y, S*x + C*y


def xy(p):
    u, v = p
    return C*u + S*v, C*v - S*u


def at(points, u):
    i = min(len(points)-1, max(1, bisect_right(points, (u, 1e6))))
    (x, y), (s, t) = points[i-1:i+1]
    return y + (t-y)*(u-x)/(s-x)


def ramp(offset):
    # Rounded breaks and staggered crests on the three aisles.
    return [(START, 19.4), (29+offset, 19.4), (39+offset, 18.78),
            (72+offset, 14.17), (82+offset, 13.55), (332+offset, 13.55),
            (341+offset, 13.01), (370+offset, 9.59), (379+offset, 9.05),
            (END, 9.05)]


def channel(e, rows, first, last):
    gates = [[uv(p) for p in e.way(k)] for k, *_ in rows]
    lo, hi = [g[0] for g in gates], [g[2] for g in gates]
    if rows is NE:
        hi.extend(uv(e.local(p)) for p in EXTRA)
        hi.sort()
    for idx, key, u in [(0, first, START), (-1, last, END)]:
        p = gates[idx][1]
        q = uv(e.local(LINKS[key][1]))
        slope = (q[1]-p[1])/(q[0]-p[0])
        for edge in lo, hi:
            x, y = edge[idx]
            edge.insert(0 if idx == 0 else len(edge), (u, y+(u-x)*slope))
    return gates, lo, hi


def bar(part, mat, a, b, width, low, high, cap=None):
    v = left(unit(a, b))
    part.prism(mat, [shift(a, v, -width/2), shift(b, v, -width/2),
                     shift(b, v, width/2), shift(a, v, width/2)], low, high, cap)


def rod(part, mat, a, b, r, sides=3):
    """Open tube with its ends set into the supporting geometry."""
    dx, dy, dz = (q-p for p, q in zip(a, b))
    h, length = hypot(dx, dy), dist(a, b)
    x, y = (dx/h, dy/h) if h else (1, 0)
    def rim(p, i):
        m, n = r*cos(i*tau/sides), r*sin(i*tau/sides)/length
        return p[0]-y*m-x*n*dz, p[1]+x*m-y*n*dz, p[2]+h*n
    for i in range(sides):
        part.face(mat, rim(a, i-1), rim(a, i), rim(b, i), rim(b, i-1))


def rail(part, mat, a, b, z, r=.052):
    rod(part, mat, (*a, z), (*b, z), r)


# The apron at the lake is feathered by 25 mm over flat grade to avoid
# coplanar surfaces. The last short apron returns to the 3 m outfall.
def reaches(name):
    # Only the fully enclosed, visitor-side upper pool differs. Both
    # approaches and the short pool beside the gallery retain their grades.
    upper = (12.1, 'Reed') if name == 'NE' else (14.9, 'Jade')
    return [(16.82, 'Lake'), (16.82, 'Lake'), upper,
            (14.9, 'Jade'), (10.2, 'Reed'), (6.35, 'Tide'), (4.18, 'Tide')]


WATER = [(START, 16.82), (-396, 16.845), (-394, 16.82),
         (408, 4.18), (448, 3.04), (END, 3.)]


def lattice_points(slab):
    """Extrema against triangulated grade occur at vertices or edge crossings.

    Clip each plan edge against all three families of lines on the public
    5 m lattice. Include every enclosed terrain vertex. The water is planar
    within this slab, so the difference is linear on each clipped triangle.
    """
    ring = []
    for p in slab.exterior.coords:
        x,y = xy(p)
        ring.append((BASE[0]+x, BASE[1]-y))
    plan = Polygon(ring)
    def grid(a,b):
        return range(5*ceil(min(a,b)/5), 5*floor(max(a,b)/5)+1, 5)
    for p,q in zip(ring,ring[1:]):
        yield p
        for a,b in zip((*p,sum(p)), (*q,sum(q))):
            if a != b:
                for t in grid(a,b):
                    yield blend(p,q,(t-a)/(b-a))
    west,north,east,south = plan.bounds
    for x in grid(west,east):
        for y in grid(north,south):
            if plan.contains(Point(x,y)):
                yield x,y


def water(e, name, lane, pools, rng):
    gates, lo, hi = lane
    surface = e.Part(1, name + " | pools and wall reflections")
    wave = e.Part(1, "Mid " + name + " | wind lanes")
    glint = e.Part(1, "Near " + name + " | broken highlights")
    def section(u):
        return [(u, at(edge, u)) for edge in (lo, hi)]
    cuts = [section(START), *gates, section(END)]
    margin = []
    for i, ((level, mat), a, b) in enumerate(zip(pools, cuts, cuts[1:])):
        def z(u):
            return at(WATER[:3], u) if u < -394 else at(WATER[3:], u) if u > 408 else level
        edges = []
        for edge, p, q in [(lo, a[0], b[0]), (hi, a[-1], b[-1])]:
            edges.append([p, *[r for r in edge if p[0] < r[0] < q[0]], q])
        pool = Polygon(edges[0] + b[1:-1] + edges[1][::-1] + a[-2:0:-1])
        assert pool.is_valid
        # Split across grade changes so that each section is strictly planar.
        gap = 100
        breaks = [u for u, _ in WATER if pool.bounds[0] < u < pool.bounds[2]]
        for u, v in zip([START]+breaks, breaks+[END]):
            slab = pool.intersection(Polygon([(u,-60), (v,-60), (v,60), (u,60)]))
            area = 0
            for point in lattice_points(slab):
                p = e.local(point)
                u,_ = uv(p)
                delta = z(u) - e.ground(p)
                gap = min(gap,delta)
                if START+.001 < u < END-.001:
                    assert delta > 0, (name, point, delta)
            # Subdivide into narrow darker edge bands and the open pool.
            x0, x1 = slab.bounds[0], slab.bounds[2]
            knots = sorted({x0, x1, *(p[0] for edge in edges for p in edge if x0 < p[0] < x1)})
            left_bank = [(x, at(lo, x)+1.24) for x in knots]
            right_bank = [(x, at(hi, x)-1.24) for x in knots]
            strip = Polygon(left_bank + right_bank[::-1])
            for shape, finish in ((slab.intersection(strip), mat), (slab.difference(strip), 'Lee')):
                for tri in constrained_delaunay_triangles(shape).geoms:
                    if tri.area < 1e-5:
                        continue
                    area += tri.area
                    ring = list(tri.exterior.coords)[:-1]
                    surface.face(finish, *((x, y, z(x)) for x, y in
                                           (ring if tri.exterior.is_ccw else ring[::-1])))
            assert abs(area-slab.area) < .0001
        assert gap > (-1e-5 if i in (0, 6) else .1), (name, i, gap)
        margin.append(round(gap, 3))
        inner = pool.buffer(-1.7)
        for _ in range(int(pool.area/78)):
            x = rng.uniform(pool.bounds[0], pool.bounds[2])
            y = rng.uniform(at(lo, x), at(hi, x))
            for n in range(3):
                u, v = x+rng.uniform(-1, 1), y+rng.uniform(-.6,.6)
                w, d = rng.uniform(.35, 1.8), rng.uniform(.028,.121)
                if not inner.contains(Point(u, v)) or u < -393 or u > 405:
                    continue
                height = z(u) + .012 + .005*n
                (wave if n == 0 and int(x)%12 == 0 else glint).face(
                    'Ripple' if not n else 'Sun' if rng.random()<.14 else 'Wind',
                    (u-.57*w,v-.82*w,height), (u+d,v-d,height),
                    (u+.57*w,v+.82*w,height), (u-d,v+d,height))
    print(name, "min water above grade by reach (m)", margin)
    for part in surface, wave, glint:
        part.finish()


def stud(part, centre, radius, base, height, finish, cap, sides=6):
    """Seated extrusion with a closed top. The support covers the base."""
    ring = disk(centre,radius,sides)
    for p,q in zip(ring[-1:]+ring[:-1],ring):
        part.face(finish, (*p,base), (*q,base), (*q,base+height), (*p,base+height))
    part.face(cap, *((*q,base+height) for q in ring))


def landing(path, ribs, tip, direction, top):
    """Exterior steelwork at the wall end. All dimensions inferred."""
    def plate(mat, outline, z0, z1, cap=None):
        ring = [tip(d, r) for r, d in outline][::direction]
        path.face('Seam', *((*p,top+z0) for p in reversed(ring)))
        for p,q in zip(ring[-1:]+ring[:-1],ring):
            path.face(mat, (*p,top+z0), (*q,top+z0), (*q,top+z1), (*p,top+z1))
        if cap:
            path.face(cap, *((*p,top+z1) for p in ring))
    # A cheek bedded into the wall, a wider shelf above it and a clipped
    # steel tongue lapping the coping. Keep the centre of the walk clear.
    plate('Gate', [(-1.29,-.12),(1.29,-.12),(1.29,.47),
                   (.85,.92),(-.85,.92),(-1.29,.47)], -1.69, -.57)
    plate('Plate', [(-1.54,-.12),(1.54,-.12),(1.54,.69),
                    (1.16,1.27),(-1.16,1.27),(-1.54,.69)], -.57, -.21)
    plate('Angle', [(-1.57,0),(1.57,0),(1.57,.72),
                    (1.04,1.53),(-1.04,1.53),(-1.57,.72)], -.21, .035, 'Steel')
    for side in (-1, 1):
        axis = tip(.47, side*1.24)
        stud(ribs,axis,.224,top+.035,.057,'Seam','Angle')
        stud(ribs,axis,.138,top+.092,.072,'Plate','Bright')


def leaves(e, rows, gates, pools):
    for i, (row, gate) in enumerate(zip(rows, gates)):
        key = row[0]
        body = e.Part(4, key + " | twin steel leaves")
        path = e.Part(4, "Mid " + key + " | gallery and guards")
        ribs = e.Part(4, "Near " + key + " | returns and stiffeners")
        top = (19.4, 19.4, 19.4, 19.4, 13.55, 9.05)[i]
        levels = pools[i][0], pools[i+1][0]
        low = min(levels) - .7
        assert top > max(levels) + 1
        for leaf, (a, b) in enumerate(zip(gate, gate[1:])):
            length = dist(a, b)
            assert 14 < length < 22
            # Shear the return at the mitre, sharing one vertical edge.
            def p(d, r):
                x, y = a if d==0 else b if d==length else blend(a, b, d/length)
                return x+r, y
            def tip(d, r):
                return p(length-d if leaf else d, r)
            def cross(part, mat, half, z0, z1):
                ring = [p(0,-half), p(0,half), p(length,half), p(length,-half)]
                if mat == 'Gate':
                    part.face('Seam', *((*q,z0) for q in reversed(ring)))
                if mat == 'Plate':
                    # Keep each of the three surveyed vertices on the walk.
                    part.face('Grate', (*ring[0],z1), (*a,z1), (*b,z1), (*ring[3],z1))
                    part.face('Galvanized', (*a,z1), (*ring[1],z1), (*ring[2],z1), (*b,z1))
                for j in (1, 3):
                    q, r = ring[j], ring[(j+1)%4]
                    part.face(mat, (*q,z0), (*r,z0), (*r,z1), (*q,z1))
            cross(body, 'Gate', .82, low, top-.51)
            cross(body, 'Plate', .99, top-.51, top)
            # Close the two exposed ends, sharing vertices with the split
            # walk and its soffit. No internal face between the two leaves.
            end = [(0,top),(-.99,top),(-.99,top-.51),(-.82,top-.51),
                   (-.82,low),(.82,low),(.82,top-.51),(.99,top-.51),(.99,top)]
            body.face('Seam', *((*tip(0,r),z) for r,z in end[::-1 if leaf else 1]))
            # Follow the slightly skew bank into the wall below the shelf.
            jamb = [tip(d,r) for r,d in [(-1,-.12),(1,-.12),(1,.31),(-1,.31)]]
            body.prism('Plate',jamb[::-1 if leaf else 1],low-.05,top-.61,'Gate')
            cross(path, 'Yellow', 1.035, top-.44, top-.28)
            landing(path, ribs, tip, -1 if leaf else 1, top)
            for side in (-1, 1):
                # Down-facing gallery overhang and both edges of the trim.
                for part, mat, inner, outer, z in [
                        (body,'Seam',.82,.99,top-.51),
                        (path,'Ochre',.99,1.035,top-.44),
                        (path,'Lemon',1.035,.99,top-.28)]:
                    ring = [p(0,side*inner), p(length,side*inner),
                            p(length,side*outer), p(0,side*outer)]
                    part.face(mat, *((*q,z) for q in ring[::side]))
                def foot(d):
                    return tip(d, side*.87)
                # Set the first post on the tongue. The two runs meet
                # inside one shared terminal at the mapped mitre.
                first = .54
                for d in ([first] if leaf else [first,length]):
                    q = foot(d)
                    z = top if d == length else top+.035
                    stud(path,q,.084,z,top+1.106-z,'Yellow','Lemon')
                    stud(ribs,q,.116,z,.116,'Ochre','Yellow',5)
                for z, part in [(top+1.04, path), (top+.53, ribs)]:
                    rail(part, 'Yellow', foot(first), foot(length), z, .047)
                for j in range(1,8):
                    d = first+(length-first)*j/8
                    q = foot(d)
                    rod(path, 'Yellow', (*q, top), (*q, top+1.045), .048)
                for d, step in [(first,.94), ((first+length)/2,.76), (length,-.86)]:
                    rod(ribs, 'Ochre', (*foot(d+step),top), (*foot(d),top+.53), .042)
                for j in range(10):
                    d = (.5+j)*length/10
                    # The face projects into the light, with two shaded returns.
                    w = .12 if j not in (0, 9) else .2
                    ring = [p(d-w, side*.82), p(d-w, side*.96),
                            p(d+w, side*.96), p(d+w, side*.82)]
                    if side < 0:
                        ring.reverse()
                    for j, mat in enumerate(['Seam', 'Angle', 'Seam']):
                        q, r = ring[j:j+2]
                        ribs.face(mat, (*q,low), (*r,low), (*r,top-.51), (*q,top-.51))
                for dz in (1.2, 2.6, 4.2, 6.2, 8.2):
                    if top-dz > low:
                        q, r = p(0,.835*side), p(length,.835*side)
                        if side < 0:
                            q, r = r, q
                        ribs.face('Plate', (*q,top-dz), (*r,top-dz),
                                  (*r,top-dz+.09), (*q,top-dz+.09))
            for side in (-1, 1):
                rail(ribs, 'Bright', p(0,.62*side), p(length,.62*side), top+.012, .023)
        for part in body, path, ribs:
            part.finish()


def ribbon(part, mat, points, width, lift, thickness=0, side='Track'):
    """Follow apron cross-sections, including each change of slope."""
    def edge(p, sign, h=lift):
        u,v,z = p
        return u, v+sign*width/2, z+h
    for a, b in zip(points, points[1:]):
        part.face(mat, edge(a,-1), edge(b,-1), edge(b,1), edge(a,1))
        if thickness:
            for s in (-1,1):
                p,q = (a,b) if s == -1 else (b,a)
                part.face(side, edge(p,s,lift-thickness), edge(q,s,lift-thickness),
                          edge(q,s), edge(p,s))


def bullnose(e, u, direction, lower, upper, z):
    """Continue the median on the two approach tangents to a faceted nose."""
    main = e.Part(2, ("Lake" if direction<0 else "Outfall")+" | guide pier")
    detail = e.Part(2, "Mid "+main.name+" rubbing strakes")
    end = u + direction*(17 if direction<0 else 29)
    l,r = at(lower,end),at(upper,end)
    mid = (l+r)/2
    nose = end + direction*4
    outline = [(u,at(lower,u)),(end,l),(nose,l+2),
               (nose+direction,mid),(nose,r-2),(end,r),(u,at(upper,u))][::direction]
    main.face('Patch', *((*p,z) for p in outline))
    for a,b in zip(outline,outline[1:]):
        main.face('Wet',(*a,BED),(*b,BED),(*b,z-.77),(*a,z-.77))
        main.face('Pour',(*a,z-.77),(*b,z-.77),(*b,z),(*a,z))
        bar(detail,'Tar',a,b,.29,z-.72,z-.28)
        for j in range(max(1,round(dist(a,b)/3))):
            p = blend(a,b,(j+.5)/max(1,round(dist(a,b)/3)))
            rod(detail,'Wash',(*p,BED),(*p,z-.76),.26,5)
    for v in (l+1.65,r-1.65):
        main.box('Ochre',end-.43,end+.43,v-.43,v+.43,z,z+.12,'Yellow')
        detail.prism('Yellow',disk((end,v),.215,7),z+.12,z+.52)
        detail.prism('Lemon',disk((end,v),.34,7),z+.52,z+.65)
    main.finish()
    detail.finish()


def concrete(part, across, x, y, side, rng):
    """Narrow casts and low-contrast rain marks on continuous concrete."""
    def panel(a, b, start, end, finish, relief):
        part.face(finish, across(a,side,-end,-relief), across(b,side,-end,-relief),
                  across(b,side,-start,-relief), across(a,side,-start,-relief))

    # Vary the damp band and group broad, square-ended washes in patches.
    # Stagger their extents independently of the spacing of the apron joints.
    count = max(1, round(abs(y-x)/10))
    for i in range(count):
        a,b = (x+(y-x)*k/count for k in (i,i+1))
        span = b-a
        panel(a,b,.65,rng.uniform(2.3,3.3),rng.choice(('Wash','Bloom','Damp')), .012)
        if abs(span) < 2:
            continue
        start = rng.uniform(.04,.49)
        width = rng.uniform(.13,.39)
        h = rng.uniform(2.4,5.8)
        panel(a+span*start,a+span*(start+width),.65,h,rng.choice(('Silt','Damp')), .019)
        for j in range(rng.randint(1,3)):
            t = start+width*rng.uniform(-.05,.92)
            w = rng.uniform(.025,.085)
            panel(a+span*t,a+span*(t+w),rng.uniform(.65,1.6),rng.uniform(2,6.3),
                  rng.choice(('Runoff','Wet','Bloom')), .026+j*.004)
        if rng.random() < .48:
            # Short pale deposit under the coping, outside the damp patch.
            panel(a+.90*span,a+.97*span,.65,rng.uniform(.94,2.4),'Salt',.018)

    # Fixed horizontal pours even below sloping aprons. Stop at the
    # underside of the coping and omit courses buried deep below water.
    hx,hy = across(x,side)[2],across(y,side)[2]
    for z in (18.21,16.96,15.74,14.42,13.19,11.95,10.63,9.31,7.98,6.71,5.46,4.22):
        if z > max(hx,hy)-.70 or z < min(hx,hy)-8.4:
            continue
        a,b = x,y
        if z > min(hx,hy)-.70:
            cut = x+(y-x)*(z+.70-hx)/(hy-hx)
            if hx < hy:
                a = cut
            else:
                b = cut
        if abs(b-a) > .05:
            p,q = (across(t,side,0,-.041)[:2] for t in (a,b))
            part.face('Joint',(*p,z),(*q,z),(*q,z+.038),(*p,z+.038))


def quay(e, name, lower, upper, offset, rng):
    grade = ramp(offset)
    knots = sorted({u for curve in [grade, lower, upper] for u, _ in curve})
    core = e.Part(2, name+" | retaining walls and apron")
    lip = e.Part(2, "Mid "+name+" | cornice and shadow joint")
    weather = e.Part(2, "Near "+name+" | pour joints and damp courses")
    paving = e.Part(3, "Near "+name+" | repaired concrete bays")
    def across(u, side, dz=0, inset=0):
        v = at(lower if side == -1 else upper, u)
        return u, v-side*inset, at(grade, u)+dz
    for u, v in zip(knots, knots[1:]):
        assert at(upper,u)-at(lower,u) > 9
        core.face('Quay', across(u,-1), across(v,-1), across(v,1), across(u,1))
        for s in (-1,1):
            x,y = (u,v) if s == -1 else (v,u)
            p,q = across(x,s), across(y,s)
            core.face('Wet', (*p[:2],BED), (*q[:2],BED), across(y,s,-2.1), across(x,s,-2.1))
            core.face('Pour', across(x,s,-2.1), across(y,s,-2.1), q,p)
            # Cantilever coping and exposed underside over a deep dark reveal.
            for z0, z1, a, b, mat in [(-.64,-.31,0,0,'Groove'), (-.31,-.31,0,.16,'Tar'),
                                     (-.31,0,.16,.16,'Return'), (0,0,.16,0,'Coping')]:
                # Push the reveal just clear of the cast backing.
                d = .018 if mat == 'Groove' else 0
                lip.face(mat, across(x,s,z0,-a-d), across(y,s,z0,-a-d),
                         across(y,s,z1,-b-d), across(x,s,z1,-b-d))
            if name != "Median" and ((name=="East" and s==1) or (name=="West" and s==-1)):
                continue
            concrete(weather, across, x, y, s, rng)
        if v-u>2:
            count = max(1, round((v-u)/5.4))
            for i in range(count):
                x = u + i*(v-u)/count
                y = x + (v-u)/count
                if name == "Median" and abs(x) < 21:
                    continue
                paving.face('Seal', across(x,-1,.009), across(x+.055,-1,.009),
                            across(x+.055,1,.009), across(x,1,.009))
                if i%3 != 1 and (name != "Median" or y < -21 or x > 21):
                    s = (-1 if i%2 else 1) if name == "Median" else (1 if name == "East" else -1)
                    ribbon(paving, rng.choice(['Patch','Seal','Coping']),
                           [across(t,s,0,3.65 if name=="Median" else 2.4)
                            for t in (x+.15,y-.16)], 1.45,.012)
            if name != "Median":
                s = 1 if name=="East" else -1
                for d in (1.55, 4.65):
                    ribbon(paving,'Seal',[across(t,s,0,d) for t in (u,v)],.044,.014)
    if name == "Median":
        for u,s in [(START,-1),(END,1)]:
            bullnose(e, u, s, lower, upper, at(grade,u))
    else:
        for u,s in [(START,-1),(END,1)]:
            p,q = across(u,-s), across(u,s)
            core.face('Pour', (*p[:2],BED), (*q[:2],BED), q,p)
    for part in core, lip, weather, paving:
        part.finish()
    return grade


def roadbed(edge, side, u):
    return at(edge, u) + side*1.8


def access(part, point, u, size, round_lid):
    """Flush inspection plate in a yellow bay adjoining the apron stripe."""
    def strip(a,b,d,width,lift,finish):
        ribbon(part,finish,[point(u+t,d) for t in (a,b)],width,lift)
    strip(-size,size,2.54,1.31,.018,'Track')
    strip(.055-size,size-.055,2.54,1.20,.021,'Grate')
    strip(-size-.22,size+.22,3.40,.097,.017,'Lemon')
    for sign in (-1,1):
        end = sign*(size+.17)
        strip(end-.05,end+.05,2.51,1.69,.017,'Lemon')
        strip(sign*(size-.17)-.029,sign*(size-.17)+.029,2.54,.23,.024,'Rack')
    if round_lid:
        x,y,z = point(u+size+1.49,2.52)
        part.face('Ochre', *((a,b,z+.017) for a,b in disk((x,y),.42,10)))
        part.face('Lemon', *((a,b,z+.020) for a,b in disk((x,y),.366,10)))


def tow(e, name, edge, side, grade, median):
    bed = e.Part(3, name+" | rack beds")
    tracks = e.Part(3, "Mid "+name+" | running rails and turnout")
    teeth = e.Part(3, "Near "+name+" | rack cuts and paint")
    knots = sorted({u for u, _ in edge+grade} | {-62,-24,24,62})

    def centre(u):
        # The west rack hugs the coping by the house. Maintain a continuous
        # gauge and both running rails through this tight part of the median.
        if median and side == 1:
            return at(edge,u)+at([(-62,1.8),(-24,.74),(24,.74),(62,1.8)],
                                 min(62,max(-62,u)))
        return roadbed(edge,side,u)
    def point(u, d=0):
        return u, centre(u)+d*side, at(grade,u)
    def run(part, nodes, gauge, lift, depth):
        ribbon(part, 'Rack', nodes, .31, lift-.024, depth-.024, 'Black')
        for s in (-1,1):
            pts = [(x,y+s*gauge,h) for x,y,h in nodes]
            ribbon(part, 'Bright', pts, .108, lift, depth)
    switches = [(-305,-85), (grade[1][0]-2,207), (grade[5][0]-5,432)]
    for a,b in zip(knots,knots[1:]):
        nodes = [point(a),point(b)]
        ribbon(bed,'Track', nodes,1.46 if median else 1.95,.022)
        run(tracks,nodes,.63,.15,.13)
        # Run the teeth through every grade break without a blank interval.
        # Coarsen uniformly beyond the visitor gallery to limit near geometry.
        pitch = .26 if -62 <= a and b <= 62 else .48
        count = ceil((b-a)/pitch)
        for i in range(count):
            p,q = (a+(i+t)*(b-a)/count for t in (.27,.73))
            ribbon(teeth,'Grate',[point(p),point(q)],.30,.134)
        # Interrupt the paint at the diverging track and the house apron.
        cuts = sorted({a,b, *(x for first,last in switches
                              for x in (first,first+21,last-21,last) if a<x<b)})
        for x,y in zip(cuts,cuts[1:]):
            mid = (x+y)/2
            if (median and abs(mid)<24) or any(0<min(mid-f,l-mid)<21 for f,l in switches):
                continue
            d = 1.28 if median else 1.62
            ribbon(teeth,'Lemon',[point(x,d),point(y,d)],.105,.016)
            if median or at(grade,x)!=at(grade,y):
                continue
            # Offset the two aprons. Cover spacing, sizes and paint are
            # illustrative. Leave clear margins at ramp and turnout edges.
            spacing = 14 if abs(mid)<72 else 31
            bays = round((y-x)/spacing)
            for j in range(bays):
                u = x+(j+(.4 if side==1 else .6))*(y-x)/bays
                if x+2 < u < y-4:
                    access(teeth,point,u,1.35 if j%2 else .84, j%2==0)
    # S bends diverge from the tow road, climb the ramps and return.
    for first,last in switches:
        span = min(33,(last-first)*.39)
        def branch(u):
            t = min(1, (u-first)/span, (last-u)/span)
            return (3.52 if median else 5.45)*t*t*(3-2*t)
        samples = sorted(set([first+span*j/7 for j in range(8)]+
                             [last-span*j/7 for j in range(8)]+
                             [u for u in knots if first < u < last]))
        nodes = [point(u,branch(u)) for u in samples]
        ribbon(tracks,'Patch',nodes,1.84,.018)
        # Lower inset rail strips are buried where they meet the raised bed.
        for s in (-1,1):
            ribbon(tracks,'Rack',[(x,y+s*.63,h) for x,y,h in nodes], .105,.035)
        for s in (-1,1):
            u = first+span*.92 if s < 0 else last-span*.92
            ribbon(teeth,'Yellow',[point(u-.14,branch(u)),point(u+.14,branch(u))],2.32,.041)
    # Short gold handrails alongside the ramp crests, on the dry side
    # of each switch. Keep the shared median clear for the two tracks.
    if not median:
        for idx in (1,5):
            samples = [grade[idx][0]-4,grade[idx][0],grade[idx][0]+4,grade[idx][0]+8]
            pts = [point(u,8.18) for u in samples]
            for x,y,z in pts:
                rod(teeth,'Yellow',(x,y,z),(x,y,z+1),.057)
            for p,q in zip(pts,pts[1:]):
                for h in (.52,1):
                    rod(teeth,'Yellow',(*p[:2],p[2]+h),(*q[:2],q[2]+h),.057)
    for part in bed,tracks,teeth:
        part.finish()


def lanterns(e, name, grade, y):
    mast = e.Part(5, name+" | tapered light standards")
    crown = e.Part(5, "Mid "+name+" | radial brackets")
    lamps = e.Part(5, "Near "+name+" | hooded lights and lenses")
    for x in [-354,-259,-162,-73,96,191,282,389]:
        z = at(grade,x)
        h = z+22.6
        base = disk((x,y),.184,5)
        top = disk((x,y),.104,5)
        for j in range(5):
            mast.face('Galvanized', (*base[j-1],z), (*base[j],z),
                      (*top[j],h), (*top[j-1],h))
        mast.box('Steel',x-.6,x+.6,y-.6,y+.6,h-.23,h+.23,'Silver')
        crown.box('Yellow',x-.44,x+.44,y-.44,y+.44,z,z+.18)
        crown.prism('Steel',disk((x,y),.26,6),z+.18,z+1.2)
        for i in range(3):
            a,b = disk((x,y),1.18,6)[i::3]
            rail(crown, 'Grate', a,b,h,.095)
        for p in disk((x,y),1.18,6):
            base = disk(p,.345,6)
            rim = disk(p,.2,6)
            for j in range(6):
                lamps.face('Silver',(*base[j-1],h-.47), (*base[j],h-.47),
                           (*rim[j],h), (*rim[j-1],h))
            lamps.face('Lens', *((*q,h-.47) for q in base[::-1]))
            lamps.face('Steel', *((*q,h) for q in rim))
        rod(lamps,'Chrome',(x,y,h+.21),(x,y,h+.69),.055)
        lamps.prism('Signal',disk((x,y),.093,5),h+.66,h+.81)
    for part in mast,crown,lamps:
        part.finish()


def fittings(e, name, edge, side, grade, median):
    pads = e.Part(6, "Mid "+name+" | mooring shoes and service boxes")
    trim = e.Part(6, "Near "+name+" | painted caps and vented doors")
    # Quay-side shoes set between the gates, short of travelling envelopes.
    for u in range(-380,448,23):
        if abs(u)<25 or any(abs(u-x)<3 for x,_ in edge):
            continue
        x,y = u,at(edge,u)+side*.34
        z = at(grade,u)
        pads.box('Ochre',x-.32,x+.32,y-.238,y+.238,z-.06,z+.105,'Yellow')
        if (u+380)%46 == 0:
            # Dark return beneath the cap, with an inset yellow mooring shoe.
            v = at(edge,u)-side*.19
            trim.box('Groove',x-.51,x+.51,v-.06,v+.06,z-.74,z-.14)
            trim.box('Ochre',x-.37,x+.37,v-.14,v+.14,z-.68,z-.59,'Lemon')
            for t in (x-.33,x+.33):
                trim.box('Yellow',t-.042,t+.042,v-.135,v+.135,z-.59,z-.3)
        rod(trim,'Yellow',(x,y,z+.105),(x,y,z+.28),.136,5)
        trim.prism('Lemon',disk((x,y),.228,6),z+.28,z+.365)
    locations = [-325,-241,-134,-54,113,175,241,301,405]
    if median:
        locations = locations[int(side>0)::2]
    for x in locations:
        y = 0 if median else side*50.25
        # On outer quays side points outwards. Median boxes face opposite lanes.
        z = at(grade,x)
        pads.box('Navy',x-.62,x+.62,y-.46,y+.46,z,z+.26)
        pads.box('Cream',x-.61,x+.61,y-.45,y+.45,z+.26,z+1.36)
        trim.box('Galvanized',x-.68,x+.68,y-.51,y+.51,z+1.36,z+1.43,'Silver')
        trim.box('Vent',x-.45,x+.45,y-.46,y+.46,z+.91,z+1.19)
        for j in range(3):
            h=z+.93+j*.085
            trim.box('Silver',x-.45,x+.45,y-.48,y+.48,h,h+.036)
        q = x+1.42,y
        rod(trim,'Signal',(*q,z),(*q,z+1.2),.064,4)
        trim.box('Signal',q[0]-.18,q[0]+.18,y-.11,y+.11,z+.92,z+1.44)
    for part in pads,trim:
        part.finish()


def mule(e, num, track, side, grade, u):
    """A parked silver locomotive. Symmetric hoods flank a raised glazed cab."""
    label = f"Tow {num:02}"
    shape = e.Part(7, label+" | shoulders, skirting and cab")
    assembly = e.Part(7, "Mid "+label+" | frames and bogies")
    fine = e.Part(7, "Near "+label+" | handrails, grilles and lamps")
    assert at(grade,u-7) == at(grade,u+7)
    z = at(grade,u)+.15
    y = roadbed(track,side,u)

    def box(part, mat, x, v, width, depth, low, high, cap=None):
        part.box(mat,x-width/2,x+width/2,v-depth/2,v+depth/2,low,high,cap)
    def hood(x,d):
        # Tapered hood with folded corners and a sloping outer brow.
        def loop(w, end, h):
            return [(x+d*t,v,h) for t,v in
                    [(0,-w),(end-.21,-w),(end,-w+.21),(end,w-.21),(end-.21,w),(0,w)]][::d]
        lower = loop(1.35,3.43,1.19)
        upper = loop(1.35,3.43,2.06)
        cap = loop(1.18,3.16,2.42)
        for j in range(6):
            shape.face('Silver',lower[j-1],lower[j],upper[j],upper[j-1])
            shape.face('Shell',upper[j-1],upper[j],cap[j],cap[j-1])
        shape.face('Silver', *cap)
    box(shape,'Steel',0,0,11.72,2.76,.39,1.19,'Grate')
    box(shape,'Silver',0,0,2.16,2.64,1.19,2.6)
    box(shape,'Tint',0,0,2.08,2.51,2.6,3.78)
    box(shape,'Silver',0,0,2.42,2.91,3.78,3.99,'Chrome')
    box(assembly,'Shell',0,.25,1.42,1.22,3.99,4.35)
    # Louvered rooftop cooler, inset coloured lenses.
    for s in (-1,1):
        for j in range(4):
            h = 4.04+j*.073
            box(fine,'Vent',0,.25+s*.613,1.19,.016,h,h+.034)
    for j,mat in enumerate(('Green','Signal','Lemon')):
        fine.prism(mat,disk((-.4+j*.4,-.78),.103,6),3.99,4.21)
    for d in (-1,1):
        hood(1.08*d,d)
        box(shape,'Silver',5.18*d,0,1.34,2.65,1.19,1.52,'Chrome')
        # Yellow buffers above the rack. Solid axle barrels under the skirting.
        box(shape,'Tire',2.93*d,0,2.25,2.88,.21,.84)
        rod(assembly,'Steel',(2.93*d,-1.43,.49),(2.93*d,1.43,.49),.29,8)
        box(assembly,'Black',1.26*d,0,.46,2.92,3.59,3.7)
        box(assembly,'Reflection',1.047*d,0,.02,2.26,2.72,3.5)
        box(fine,'Signal',1.15*d,0,.14,.19,3.77,3.92)
        box(fine,'Cream',4.53*d,0,.07,.28,1.61,1.86)
        for s in (-1,1):
            x,v = 2.93*d,1.33*s
            a,b = 1.01*d,1.23*s
            box(assembly,'Silver',a,b,.13,.137,2.58,3.78)
            box(assembly,'Chrome',.61*d,b,.088,.14,2.58,3.78)
            box(fine,'Tire',.58*d,1.323*s,.018,.015,1.2,2.59)
            box(fine,'Vent',.38*d,1.347*s,.36,.075,2.18,2.245)
            box(assembly,'Grate',x,v,2.86,.075,1.59,1.99)
            for i in range(6):
                for j in range(3):
                    k = 1.6+.46*i
                    h=1.64+.128*j
                    # Individual angled aluminium louvres cast deep slits.
                    p,q = sorted((k*d,(k+.35)*d))[::-s]
                    fine.face('Chrome',(p,1.417*s,h),(q,1.417*s,h),
                              (q,1.365*s,h+.057),(p,1.365*s,h+.057))
            for i in range(2):
                wx = x + (.57 if i else -.57)
                rod(shape,'Tire',(wx,.48*s,.43),(wx,.78*s,.43),.43,8)
                ring = disk((wx,.43),.43,8)
                fine.face('Steel', *((t,.78*s,h) for t,h in ring[::-s]))
                # Recessed wheel hubs with raised bearing covers.
                for radius, start, end, mat in [(.355,1.35,1.46,'Tire'),(.208,1.46,1.52,'Steel')]:
                    rod(fine,mat,(wx,start*s,.43),(wx,end*s,.43),radius,8)
                    ring = disk((wx,.43),radius,8)
                    fine.face(mat, *((t,end*s,h) for t,h in ring[::-s]))
            rod(assembly,'Yellow',(5.86*d,.91*s,.77),(6.11*d,.91*s,.77),.14,6)
            rod(fine,'Yellow',(6.11*d,.91*s,.77),(6.15*d,.91*s,.77),.246,10)
            ring = disk((.91*s,.77),.246,10)
            fine.face('Lemon', *((6.15*d,t,h) for t,h in ring[::d]))
            for x0 in (4.65,5.76):
                rod(fine,'Chrome',(x0*d,1.27*s,1.5),(x0*d,1.27*s,2.57),.038,4)
            for h in (1.88,2.21,2.56):
                rail(fine,'Chrome',(4.55*d,1.27*s),(5.76*d,1.27*s),h,.036)
            # Cab steps and a continuous side sill.
            box(assembly,'Shell',2.91*d,1.376*s,5.7,.054,1.08,1.17)
            rod(fine,'Chrome',(.45*d,1.49*s,.17),(.45*d,1.49*s,1.36),.044)
            rail(fine,'Chrome',(.45*d,1.49*s),(.45*d,1.31*s),1.36,.044)
        for h in (1.88,2.21,2.56):
            rail(fine,'Chrome',(5.76*d,-1.27),(5.76*d,1.27),h,.036)
        for j in range(4):
            h=.23+j*.31
            box(fine,'Chrome',0,1.49*d,.92,.15,h,h+.05)
    # Orient along the local rack tangent before the site's rotation.
    angle = atan2(at(track,u+5)-at(track,u-5),10)
    for part in shape,assembly,fine:
        part.finish()
        mesh = e.kit.bpy.data.objects[part.name].data
        for vertex in mesh.vertices:
            x,v = uv(vertex.co[:2])
            vertex.co = (*xy((u+x*cos(angle)-v*sin(angle),y+x*sin(angle)+v*cos(angle))),
                         z+vertex.co.z)
        mesh.update()


def model(e):
    e.kit.ANGLE = -atan2(S,C)
    e.kit.CREDIT = ("Miraflores, Open PTY, original geometry CC BY 4.0. "
                    "Plan © OpenStreetMap contributors, ODbL 1.0. "
                    "Grade from Copernicus GLO-30. See miracanal.md.")
    scene = e.kit.bpy.context.scene
    scene["Credit"] = e.kit.CREDIT
    scene["Map base"] = BASE
    rng = Random(1913)
    ne = channel(e, NE, 'w179053885', 'w472165609')
    sw = channel(e, SW, 'w472165615', 'w179053886')
    for name,rows,lane in [('NE',NE,ne), ('SW',SW,sw)]:
        pools = reaches(name)
        water(e,name,lane,pools,rng)
        leaves(e,rows,lane[0],pools)
    for name,l,h,offset in [('Median',sw[2],ne[1],0),
                            ('East',ne[2],[(START,53),(END,53)],5),
                            ('West',[(START,-53),(END,-53)],sw[1],-6)]:
        grade = quay(e,name,l,h,offset,rng)
        lanterns(e,name,grade,dict(Median=0,East=50,West=-50)[name])
        for side,edge in [(1,l),(-1,h)]:
            if (name,side) in [('East',-1),('West',1)]:
                continue
            label = name + (" south" if side>0 else " north")
            tow(e,label,edge,side,grade,name=="Median")
            fittings(e,label,edge,side,grade,name=="Median")
        clearance = min(at(grade,u)-e.ground(xy((u,v))) for u in range(START,END+1)
                        for v in (at(l,u),at(h,u),(at(l,u)+at(h,u))/2))
        print(name,"minimum deck above grade (m)",round(clearance,3))
        assert clearance > 2
    for i,(track,side,offset,u) in enumerate([
            (ne[2],1,5,-46), (ne[2],1,5,129), (ne[1],-1,0,-89),
            (sw[1],-1,-6,-185), (sw[2],1,0,154)],1):
        mule(e,i,track,side,ramp(offset),u)
    house = Polygon([uv(e.local(p)) for p in HOUSE])
    gallery = Polygon([uv(e.local(p)) for p in GALLERY])
    assert all(at(sw[2],u)+1 < v < at(ne[1],u)-1 and at(ramp(0),u)==19.4
               for u,v in house.exterior.coords)
    clear = 10
    for obj in scene.objects:
        for p in obj.data.vertices:
            u,v = uv(p.co[:2])
            if -42 < u < 15 and v>50:
                assert gallery.distance(Point(u,v)) > 10, obj.name
        # Face distances catch long rails crossing between clear vertices.
        for face in obj.data.polygons:
            vertices = [obj.data.vertices[i].co for i in face.vertices]
            if max(p.z for p in vertices) <= 19.4001:
                continue
            pts = [uv(p[:2]) for p in vertices]
            if min(u for u,v in pts)>22 or max(u for u,v in pts)<-22:
                continue
            if min(v for u,v in pts)>9 or max(v for u,v in pts)<-9:
                continue
            gap = house.distance(Polygon(pts).convex_hull)
            assert gap > 1, (obj.name,gap)
            clear = min(clear,gap)
    print("House seat 19.4 m, clearance (m)", round(clear,3), "Visitor footprint clear.")


if __name__ == "__main__":
    build("miracanal", PLAN, model, PAINT, COLLECTIONS)
