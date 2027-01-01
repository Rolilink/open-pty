# SPDX-License-Identifier: GPL-3.0-or-later
"""San Felipe #184 · Plaza de la Independencia, 2027-01-01.

Original geometry © Open PTY contributors CC BY 4.0. Projected locations
© OpenStreetMap contributors ODbL 1.0. Adjusted Copernicus GLO-30 display
grade (EGM2008), estimated, not surveyed ground. See SOURCES.md.

The supplied square views establish the open pavilion, red raised gardens,
mature branching shade and iron lanterns. The opposite curb views constrain
the open approaches only. The plinths are symbolic. No likenesses or text.
Paving patterns, tree forms, fixture locations and dimensions are estimates.
2027-01-01 revision from 319963532873742: garden ironwork, denser shade
and anonymous bust silhouettes. Rail runs, spacing and bust poses inferred.
"""
import json
from math import ceil, dist, tau
from pathlib import Path
from random import Random

from shapely import (LineString, Point, Polygon, constrained_delaunay_triangles,
                     get_parts, union_all)
from shapely.geometry.polygon import orient
from shapely.ops import split

from cinta import (REPO, Part, bar, blend, direction, disk, left,
                   shift, taper, unit)
from cinta_host import build

PLAN = json.loads(Path(__file__).with_suffix('.plan.json').read_text())
GROUPS = ['Court and stone borders', 'Raised gardens', 'Bandstand masonry',
          'Pavilion roof and columns', 'Abstract markers', 'Lights and seats',
          'Canopy and planting']
PAINT = {
    'Sandstone': ('Concrete', 'cfb596'), 'Ashlar': ('Concrete', 'eadac1'),
    'Warm grout': ('Concrete', '92745f'), 'Red border': ('Concrete', 'ab5940'),
    'Oxblood': ('Concrete', '8e3b30'), 'Raked joint': ('Concrete', '602e29'),
    'Coping': ('Concrete', 'd79b72'), 'Limestone': ('Concrete', 'ddceb5'),
    'Whitewash': ('Paint', 'fff8ea'), 'Return': ('Concrete', 'c6bba6'),
    'Hip tile': ('Concrete', 'a35138'), 'Clay rib': ('Concrete', 'cc7050'),
    'Cornice': ('Paint', 'e8e2cf'), 'Cast iron': ('Metal', '252e30'),
    'Verdigris': ('Metal', '41534c'), 'Opal': ('Glass', 'ffe4a5'),
    'Seat wood': ('Concrete', '995437'), 'Heartwood': ('Concrete', '634a37'),
    'Deep shade': ('Paint', '294d35'), 'Laurel': ('Paint', '497439'),
    'Sunlit': ('Paint', '799941'), 'Chartreuse': ('Paint', '98ad4e'),
    'Sward': ('Paint', '73954d'), 'Copperleaf': ('Paint', '9b4542'),
}
# Blender coordinates throughout are east and north. Absolute Z until export.
WALK = .32 + 2 * .015  # src/geometry.js, retained 2 m paths
TURF = WALK + .32


def edges(ring):
    return zip(ring, ring[1:] + ring[:1])


def ring_of(poly):
    return list(orient(poly).exterior.coords)[:-1]


def scaled(ring, center, factor):
    return [blend(center, p, factor) for p in ring]


def collar(part, color, bottom, top):
    for (a, b), (c, d) in zip(edges(bottom), edges(top)):
        part.face(color, a, b, d, c)


def shaft(part, color, p, z, profiles, sides=8):
    rings = [[(*a,z+h) for a in disk(p,r,sides)] for h,r in profiles]
    for lo, hi in zip(rings, rings[1:]):
        collar(part, color, lo, hi)
    part.face(color,*rings[-1])


def block(part, color, center, axis, length, depth, low, high, cap=None):
    bar(part, color, shift(center, axis, -length/2), shift(center, axis, length/2),
        depth, low, high, cap)


def retained(e):
    """Subtract the actual tile strips, including segment overlap and shoulders.
    Keep both simplified and source lines clear of above-grade objects.
    """
    tile = json.loads((REPO/'public/city/-1_0.json').read_text())
    widths = PLAN['widths']
    walks, roads, keepout = [], [], []
    park = Polygon(e.way(e.area['feature']))
    for key, width, raised, pts in tile['roads']:
        ref = f'w{key}'
        if ref not in widths:
            assert LineString(list(map(e.local, pts))).distance(park) > width/2 + 1, ref
            continue
        assert width == widths[ref] and not raised
        footway = e.features[ref]['tags']['highway'] == 'footway'
        if footway:
            assert .32 + width*.015 == WALK
        strips = walks if footway else roads
        span = width + (2 if width >= 7 else 0)
        line = list(map(e.local, pts))
        for a, b in zip(line, line[1:]):
            u = unit(a, b)
            end = .09 * span
            strips.append(LineString([shift(a, u, -end), shift(b, u, end)])
                          .buffer(span/2, cap_style='flat'))
        for points in [pts, e.features[ref]['points']]:
            keepout.append(LineString(list(map(e.local, points))).buffer(span/2))
    strips = walks + roads
    footprint = park.difference(union_all(strips))
    safe = park.difference(union_all(strips + keepout))
    assert safe.distance(Point(e.node('n11817370182'))) > 4
    # Outside the square, only the two flanks of the eastern curb cut
    # are exposed before the shoulder. Exclude the far side of the road.
    reveal = park.buffer(2).difference(park).difference(union_all(roads))
    returns = []
    for strip in get_parts(union_all(walks)):
        for line in get_parts(orient(strip).exterior.intersection(reveal)):
            returns.extend(zip(line.coords, line.coords[1:]))
    assert len(returns) == 2
    return footprint, safe, returns


CUTS = [LineString(line) for line in [
    [(21,-60),(21,60)], [(-60,-11),(60,-11)],
    [(-60,-42),(60,78)], [(-60,-92),(60,28)]]]


def grade_edges(a, b):
    spans = [LineString([a,b])]
    for cut in CUTS:
        spans = [q for line in spans for q in split(line,cut).geoms]
    for span in spans:
        if span.length > .001:
            yield tuple(span.coords)


def planes(shape):
    # Local 50 m display triangle boundaries. Split only at changes in
    # gradient, keeping even the district mesh seated on the same planes.
    pieces = [p for p in get_parts(shape) if p.area > .00001]
    for cut in CUTS:
        pieces = [q for p in pieces for q in split(p, cut).geoms if q.area > .00001]
    return pieces


def paving(e, part, shape, color, lift):
    for piece in planes(shape):
        for tri in constrained_delaunay_triangles(piece).geoms:
            if tri.area < .000001:
                continue
            pts = ring_of(tri)
            heights = [e.ground(p) for p in pts]
            assert abs(sum(heights)/3 - e.ground(tri.centroid.coords[0])) < .00005
            part.face(color, *((*p, h+lift) for p, h in zip(pts, heights)))


def court(e, footprint, lawns, gazebo, returns):
    surface = Part(1, 'w1571507728 | court between retained walks')
    border = Part(1, 'Flush stone bands')
    joints = Part(1, 'Near Staggered paving joints')
    apron = footprint.difference(union_all([*lawns, gazebo]))
    # Split color at flush joints. No walk triangles are exported here.
    inner = apron.buffer(-.30, join_style='mitre')
    paving(e, surface, apron.difference(inner), 'Red border', WALK)
    field = inner.buffer(-.12, join_style='mitre')
    paving(e, surface, field, 'Sandstone', WALK)
    paving(e, border, inner.difference(field), 'Ashlar', WALK)
    # A shallow perimeter return closes the exposed edge down to terrain.
    for piece in get_parts(footprint):
        if piece.area >= .00001:
            returns.extend(edges(ring_of(piece)))
    for start,end in returns:
        for a,b in grade_edges(start,end):
            z, h = e.ground(a), e.ground(b)
            surface.face('Warm grout', (*a,z-.035), (*b,h-.035), (*b,h+WALK), (*a,z+WALK))
    # Large local flags set parallel to the main walk. Score the bed
    # joints and alternate the stagger of the short head joints.
    walk = e.way('w600782158')
    u = unit(walk[0], walk[-1])
    v = left(u)
    for i in range(-36, 37):
        c = shift((0, 0), v, i*1.08)
        line = LineString([shift(c, u, -32), shift(c, u, 32)])
        stripes = [line.buffer(.012, cap_style='flat')]
        for j in range(-12, 13):
            a = shift(c, u, 2.16*j + (i%2)*1.08)
            stripes.append(LineString([shift(a,v,.012),shift(a,v,1.068)])
                           .buffer(.011, cap_style='flat'))
        paving(e, joints, field.intersection(union_all(stripes)), 'Warm grout', WALK+.006)
    for part in (surface, border, joints):
        part.finish()


def railing(e, ref, rim, inside):
    """Two mitred rails centred on the coping, with open space between rods."""
    frame = Part(2, 'Mid '+ref+' | garden rails and standards')
    rods = Part(2, 'Near '+ref+' | iron pickets')
    center = [blend(a,b,.5) for a,b in zip(rim,inside)]
    base = TURF+.065
    for height, half in [(.09,.014), (.43,.021)]:
        def rail_ring(side, dz):
            return [(*shift(p,unit(a,b),side), e.ground(p)+base+height+dz)
                    for p,a,b in zip(center,rim,inside)]
        profile = [rail_ring(s,t) for s,t in
                   [(-half,-half),(-half,half),(half,half),(half,-half)]]
        for lo,hi in edges(profile):
            collar(frame,'Cast iron',lo,hi)
    for a,b in edges(center):
        # A grade break can leave a short return needing only its post.
        count = ceil(dist(a,b)/.35)
        for i in range(count):
            p = blend(a,b,i/count)
            z = e.ground(p)+base
            if i%5 == 0:
                taper(frame,'Cast iron',(*p,z-.025),(*p,z+.49),.046,.035,4)
            else:
                # Both ends terminate inside the continuous rails.
                collar(rods,'Cast iron',[(*q,z+.09) for q in disk(p,.022,3)],
                       [(*q,z+.43) for q in disk(p,.017,3)])
    frame.finish()
    rods.finish()


def garden(e, ref, lawn):
    main = Part(2, ref+' | red masonry and turf')
    stone = Part(2, 'Mid '+ref+' | stone coping')
    joint = Part(2, 'Near '+ref+' | running bond')
    rim = ring_of(lawn)

    def level(ring, h):
        return [(*p, e.ground(p)+h) for p in ring]

    paving(e, main, lawn, 'Sward', TURF)
    inside = ring_of(lawn.buffer(-.20, join_style='mitre'))
    assert len(inside) == len(rim)
    inside = min((inside[i:]+inside[:i] for i in range(len(rim))),
                 key=lambda r: dist(r[0], rim[0]))
    # Match split positions on the two coping edges across each slope break.
    wall, lip = [], []
    for (a,b),(c,d) in zip(edges(rim), edges(inside)):
        for p,_ in grade_edges(a,b):
            wall.append(p)
            lip.append(blend(c,d,dist(a,p)/dist(a,b)))
    rim, inside = wall, lip
    railing(e, ref, rim, inside)
    collar(main, 'Oxblood', level(rim, WALK-.04), level(rim, TURF))
    collar(stone, 'Coping', level(rim, TURF), level(rim, TURF+.065))
    collar(stone, 'Limestone', level(rim, TURF+.065), level(inside, TURF+.065))
    collar(stone, 'Coping', level(inside, TURF+.065), level(inside, TURF))
    for a, b in edges(rim):
        u = unit(a,b)
        def point(d, h):
            p = shift(shift(a,u,d), left(u), -.005)
            return (*p, e.ground(p)+WALK+h)
        length = dist(a,b)
        joint.face('Raked joint', point(0,.153), point(length,.153),
                   point(length,.167), point(0,.167))
        n = ceil(length/.67)
        for i in range(1, 2*n):
            d = i*length/(2*n)
            h = .16 if i%2 else 0
            joint.face('Raked joint', point(d-.008,h), point(d+.008,h),
                       point(d+.008,h+.16), point(d-.008,h+.16))
    for part in (main, stone, joint):
        part.finish()


def pavilion(e, gazebo, reserve):
    base = Part(3, 'w600782162 | octagonal stage and north steps')
    trim = Part(3, 'Mid Stage courses and open balustrades')
    detail = Part(3, 'Near Stair nosings and tapered spindles')
    columns = Part(4, 'Eight bearing columns and white eaves')
    roof = Part(4, 'Pyramidal clay roof and ridge knob')
    capitals = Part(4, 'Mid Capitals, hip rolls and stepped fascia')
    tiles = Part(4, 'Near Tile rolls and radial soffit beams')
    rim = ring_of(gazebo)
    center = gazebo.centroid.coords[0]
    deck = e.ground(center) + WALK + .88
    floor = scaled(rim, center, 1.012)
    eaves = scaled(rim, center, 1.09)
    # The full stair footprint passes under the eave. Keep the approach
    # clear to the first retained transverse walk.
    base.prism('Whitewash', rim, min(e.ground(p) for p in rim)-.04, deck-.12)
    base.prism('Cornice', floor, deck-.12, deck, 'Limestone')
    trim.prism('Return', scaled(rim, center, 1.018), deck-.68, deck-.57)
    trim.prism('Cornice', scaled(rim, center, 1.007), deck-.27, deck-.19)
    # Opening on the first mapped edge. Set the first rise at the
    # terrain-fitted toe and keep all subsequent treads level.
    a, b = rim[:2]
    axis = unit(a,b)
    out = left(axis)
    start = blend(a,b,.5)
    at = lambda d: shift(start, out, -d)
    toe = at(1.40)
    rise = (deck - e.ground(toe) - WALK)/5
    flight = LineString([at(0), at(1.43)]).buffer(1.21, cap_style='flat')
    reserve(Polygon(scaled(eaves, center, 1.012)).union(flight), 'bandstand and flight')
    for i in range(4):
        d = 1.40 - i*.335
        z = deck-(4-i)*rise
        block(base, 'Whitewash', at((d-.01)/2), axis, 2.04, d+.01, z-rise-.055, z, 'Limestone')
        block(detail, 'Ashlar', at(d), axis, 2.055, .055, z-.045, z+.004)
        for sign in (-1,1):
            p = shift(at(d-.168), axis, sign*1.106)
            block(trim, 'Cornice', p, axis, .18, .34, e.ground(p)+.28, z+.26, 'Whitewash')
    # Top riser returns into the stage beneath its projecting lip.
    block(base, 'Cornice', at(.018), axis, 2.04, .055, deck-.25, deck-.121)
    print('STAIR toe', toe, 'rise', round(rise,3), 'deck', round(deck,3))
    posts = scaled(rim, center, .924)
    for i, (p,q) in enumerate(edges(posts)):
        u = unit(p,q)
        block(columns, 'Cornice', p, u, .48,.48,deck,deck+.92)
        taper(columns, 'Whitewash', (*p,deck+.91), (*p,deck+3.27), .183,.15,10)
        for h,r in [(.89,.265),(3.17,.236)]:
            capitals.prism('Cornice', disk(p,r,8),deck+h,deck+h+.074)
        block(capitals,'Whitewash',p,u,.49,.49,deck+3.235,deck+3.33)
        if i:
            bar(trim,'Cornice',p,q,.20,deck+.07,deck+.20)
            bar(trim,'Whitewash',p,q,.215,deck+.79,deck+.9)
            for j in range(1,9):
                s = blend(p,q,j/9)
                collar(detail,'Whitewash',[(*v,deck+.194) for v in disk(s,.076,4)],
                       [(*v,deck+.80) for v in disk(s,.048,4)])
        # Open undercroft to each projecting eave, with a deep edge beam.
        bar(columns,'Whitewash',p,q,.34,deck+3.255,deck+3.54)
        bar(tiles,'Whitewash',center,eaves[i],.14,deck+3.47,deck+3.59)
    columns.prism('Cornice', eaves, deck+3.54, deck+3.78, 'Hip tile')
    capitals.prism('Whitewash', scaled(eaves,center,1.012), deck+3.64, deck+3.73)
    peak = deck+5.56
    for a,b in edges(eaves):
        roof.face('Hip tile', (*a,deck+3.78), (*b,deck+3.78), (*center,peak))
        collar(capitals, 'Clay rib', [(*p,deck+3.765) for p in disk(a,.091,6)],
               [(*p,peak+.035) for p in disk(center,.065,6)])
        for j in range(1,12):
            p = blend(a,b,j/12)
            # Two sloping faces meet on each raised roll.
            end = blend(p,center,.90)
            v = left(unit(p,end))
            cross = lambda x,z,w: [(*shift(x,v,-w),z-.002), (*x,z+w), (*shift(x,v,w),z-.002)]
            lo, hi = cross(p,deck+3.78,.044), cross(end,peak-.178,.014)
            for k in (0,1):
                tiles.face('Clay rib',lo[k],hi[k],hi[k+1],lo[k+1])
    shaft(roof,'Cast iron',center,peak, [(-.06,.125),(.10,.115),(.28,.028)])
    for part in (base, trim, detail, columns, roof, capitals, tiles):
        part.finish()


def marker(e, ref, p):
    body = Part(5, ref+' | symbolic pedestal')
    cap = Part(5, 'Mid '+ref+' | stepped footing')
    z = e.ground(p)+TURF
    u = unit(p,(0,0))
    block(body,'Return',p,u,1.16,1.16,z-.04,z+.19,'Limestone')
    collar(body, 'Limestone', [(*a,z+.19) for a in disk(p,.615,4)],
           [(*a,z+1.63) for a in disk(p,.44,4)])
    body.prism('Ashlar',disk(p,.556,4),z+1.62,z+1.79)
    cap.prism('Cornice',disk(p,.664,4),z+.186,z+.30)
    # Keep a continuous bearing from the stone cap to the head at every LOD.
    # Elliptical sections describe a short socle, shoulders, neck and jaw.
    bust = Part(5, ref+' | anonymous bronze bust')
    last = None
    for h,depth,width,lean in [
            (1.785,.16,.19,0), (1.87,.115,.14,0), (1.93,.15,.27,0),
            (2.04,.16,.345,0), (2.12,.145,.30,-.012), (2.20,.10,.115,-.015),
            (2.26,.095,.095,0), (2.305,.132,.108,.045), (2.44,.157,.132,.022),
            (2.54,.128,.112,.01), (2.59,.064,.057,.01)]:
        ring = [(*shift(shift(p,u,lean+x*depth),left(u),y*width),z+h)
                for x,y in disk((0,0),1,8)]
        if last:
            collar(bust,'Verdigris',last,ring)
        last = ring
    bust.face('Verdigris',*last)
    bust.finish()
    body.finish()
    cap.finish()


def seat(e, p, u):
    base = Part(6,'Mid Slatted bench and iron feet')
    fine = Part(6,'Near Bench battens and arm rests')
    z = e.ground(p)+WALK
    v = left(u)
    for sign in (-1,1):
        end = shift(p,u,sign*.72)
        block(base,'Cast iron',end,u,.096,.44,e.ground(end)+WALK-.025,z+.415)
        upright = shift(end,v,.23)
        block(base,'Cast iron',upright,u,.066,.062,z+.35,z+.919)
        block(fine,'Cast iron',end,u,.053,.525,z+.64,z+.688)
        block(fine,'Cast iron',shift(end,v,-.186),u,.052,.059,z+.46,z+.65)
    for j in range(4):
        block(base,'Seat wood',shift(p,v,(j-1.5)*.131),u,1.84,.116,z+.41,z+.47)
    for j in range(3):
        h = z+.584+j*.115
        block(base,'Seat wood',shift(p,v,.18),u,1.84,.052,h,h+.096)
    base.finish()
    fine.finish()


def lantern(e, p, u):
    mast = Part(6, 'Iron lantern standard')
    glass = Part(6, 'Mid Three opal lanterns and arms')
    detail = Part(6, 'Near Iron ribs, finials and braces')
    z = e.ground(p)+WALK
    shaft(mast,'Cast iron',p,z,[(-.03,.206),(.22,.206),(.48,.102),(3.48,.061)],6)
    shaft(detail,'Verdigris',p,z,[(.39,.15),(.56,.144),(.68,.09)],5)
    bar(glass,'Cast iron',shift(p,u,-.62),shift(p,u,.62),.094,z+3.19,z+3.30)
    for i in (-1,0,1):
        q = shift(p,u,i*.62)
        h = z+3.39+(.19 if not i else 0)
        if i:
            taper(detail,'Cast iron',(*p,z+2.90),(*q,z+3.23),.035,.029)
        light = glass if i else mast
        shaft(light,'Cast iron',q,h,[(z+3.14-h,.043),(0,.135)],4)
        taper(light,'Opal',(*q,h),(*q,h+.405),.125,.196,4)
        shaft(light,'Cast iron',q,h,[(.395,.229),(.527,.058)],4)
        shaft(detail,'Cast iron',q,h,[(.51,.056),(.68,.008)],4)
        for a,b in zip(disk(q,.124,4),disk(q,.195,4)):
            v = left(unit(q,a))
            for sign in (-1,1):
                low = shift(a,v,.025*sign)
                high = shift(b,v,.025*sign)
                points = [(*low,h),(*a,h),(*b,h+.405),(*high,h+.405)]
                detail.face('Cast iron',*(points if sign < 0 else points[::-1]))
    for part in (mast, glass, detail):
        part.finish()


def foliage(part, rng, p, z, r, height, colors, n):
    """Unequal lobes with recessed undersides and broken sunlit ridges."""
    phase = rng.random()*tau
    vectors = [direction(phase+tau*i/n) for i in range(n)]
    waist = [(*shift(p,d,r*rng.uniform(.79,1.16)),z+rng.uniform(-.23,.17)*height)
             for d in vectors]
    upper = [(*shift(p,d,r*rng.uniform(.48,.85)),z+rng.uniform(.46,.85)*height)
             for d in vectors]
    # Break up the long inverted cones visible from the benches. Small
    # shrubs keep the buried tip, larger lobes have broad uneven skirts.
    skirt = [(*blend(p,a[:2],rng.uniform(.45,.79)), z-height*rng.uniform(.53,.87))
             for a in waist] if height > .8 else None
    if skirt:
        collar(part,colors[0],skirt,waist)
    for a,b in edges(skirt or waist):
        part.face(colors[0],b,a,(*p,z-height*.92))
    for (a,b),(c,d) in zip(edges(waist),edges(upper)):
        part.face(rng.choice(colors[:2]),a,b,d,c)
        part.face(rng.choice(colors[1:]),c,d,(*p,z+height))


def tree(e, key, p, h, r, rng, safe):
    trunk = Part(7, key+' | fork and shade crown')
    branch = Part(7, 'Mid '+key+' | spreading limbs')
    leaf = Part(7, 'Near '+key+' | fine sprays and roots')
    z = e.ground(p)+TURF
    colors = ('Deep shade','Laurel','Sunlit')
    phase = rng.random()*tau
    fork = shift(p,direction(phase),r*.11)
    upper = shift(fork,direction(phase+1.7),r*.18)
    assert safe.contains(LineString([p,fork,upper]).buffer(.45))
    taper(trunk,'Heartwood',(*p,z-.07),(*fork,z+.36*h),r*.074,r*.045,8)
    taper(trunk,'Heartwood',(*fork,z+.35*h),(*upper,z+.78*h),r*.048,r*.024,7)
    foliage(trunk,rng,upper,z+.78*h,r*.88,h*.22,colors,9)
    for j in range(5):
        angle = phase+j*tau/5
        u = direction(angle)
        root = shift(p,u,r*.175)
        taper(leaf,'Heartwood',(*root,e.ground(root)+TURF-.03),
              (*shift(blend(p,fork,.18),u,.026),z+.064*h),.118,r*.045,5)
        elbow = shift(fork,u,r*.38)
        tip = shift(fork,direction(angle+rng.uniform(-.1,.34)),r*rng.uniform(.70,.96))
        y = z+h*rng.uniform(.56,.75)
        # Carry the entire bearing crown into the distant mesh.
        taper(trunk,'Heartwood',(*fork,z+.35*h),(*elbow,z+.485*h),.152,.109)
        taper(trunk,'Heartwood',(*elbow,z+.48*h),(*tip,y),.113,.055)
        foliage(trunk,rng,tip,y,r*rng.uniform(.58,.78),h*.203,colors,7)
        twig = shift(tip,direction(angle+1.25),r*.46)
        taper(branch,'Heartwood',(*elbow,z+.48*h),(*twig,y+.31),.069,.033,5)
        foliage(branch,rng,twig,y+.31,r*.43,h*.14,('Laurel','Sunlit','Chartreuse'),6)
        fringe = shift(tip,direction(angle-.55),r*.45)
        foliage(leaf,rng,fringe,y-.045*h,r*.31,h*.105,colors,5)
    for part in (trunk,branch,leaf):
        part.finish()


def planting(e, lawns, occupied, rng):
    hedge = Part(7, 'Mid Clipped planting around the markers')
    accents = Part(7, 'Near Copperleaf and pale bracts')
    for lawn in lawns.values():
        ring = ring_of(lawn.buffer(-.91,join_style='mitre'))
        for a,b in edges(ring):
            n = ceil(dist(a,b)/1.05)
            for i in range(n):
                p = blend(a,b,(i+.5)/n)
                if occupied.distance(Point(p)) < .76 or rng.random() < .08:
                    continue
                h = rng.uniform(.28,.50)
                z = e.ground(p)+TURF
                foliage(hedge,rng,p,z+h*.65,.60,h,('Deep shade','Laurel','Sunlit'),4)
                if rng.random() < .18:
                    taper(accents,'Copperleaf',(*p,z+.48*h),(*p,z+1.73*h),.04,.094,4)
                    taper(accents,'Petal',(*p,z+1.72*h),(*p,z+1.85*h),.09,.031,4)
    hedge.finish()
    accents.finish()


def model(e):
    rng = Random(184)
    foot, safe, returns = retained(e)
    gazebo = Polygon(e.way('w600782162'))
    lawns = {k:Polygon(e.way(k)) for k,v in e.features.items()
             if v['tags'].get('landuse') == 'grass'}
    placed = []

    def reserve(shape, label):
        assert safe.contains(shape), (label, shape)
        for neighbor, name in placed:
            assert shape.disjoint(neighbor), (label,name)
        placed.append((shape,label))

    court(e,foot,list(lawns.values()),gazebo,returns)
    for ref,lawn in lawns.items():
        reserve(lawn,ref)
        garden(e,ref,lawn)
    pavilion(e,gazebo,reserve)
    plants = []
    sizes = [(10.4,4.3),(12.6,5.4),(11.8,4.65),(8.7,3.75),(12.3,5.2)]
    for i in range(12,24):
        ref = f'n143263442{i}'
        p = e.node(ref)
        pad = Point(p).buffer(.88)
        assert any(lawn.contains(pad) for lawn in lawns.values())
        assert all(pad.disjoint(other) for other in plants)
        plants.append(pad)
        if i < 19:
            marker(e,ref,p)
        else:
            tree(e,ref,p,*sizes[i-19],rng,safe)
    planting(e,lawns,union_all(plants),rng)

    # Estimated bays, on the court-facing side of the walls. Keep both
    # versions of the crossing axis free through their full width.
    rows = [
        ('w696169815',0,[.23,.68],[.91]),
        ('w696169815',1,[.52],[]),
        ('w696169816',0,[.30,.73],[.08]),
        ('w696169819',2,[.5],[.19]),
        ('w696169820',0,[.5],[.83]),
        ('w696169820',2,[.5],[.16]),
        ('w696169817',6,[.26,.74],[.52]),
        ('w1328293757',0,[.27,.73],[.49]),
        ('w1328293757',1,[.5],[]),
        ('w696169817',5,[.5],[])]
    for ref,index,seats,lamps in rows:
        a,b = list(edges(ring_of(lawns[ref])))[index]
        u = unit(a,b)
        for t in seats+lamps:
            p = shift(blend(a,b,t),left(u),-.56)
            if t in seats:
                bay = LineString([shift(p,u,-.96),shift(p,u,.96)])
                reserve(bay.buffer(.38,cap_style='flat'), 'seat '+ref)
                seat(e,p,u)
            else:
                reserve(Point(p).buffer(.27),'lamp '+ref)
                lantern(e,p,u)
    print('Minimum plan clearance to excluded strips or park edge',
          round(min(poly.distance(safe.boundary) for poly,_ in placed),3))
    for x,s in [(-1594.92,1954.16),(-1603.02,1952.54),(-1638.15,1921.4),
                (-1618.46,1924.06),(-1619,1930),(-1622.34,1950)]:
        print('CAMERA',x,s,round(e.ground(e.local((x,s)))+WALK+1.65,3))


if __name__ == '__main__':
    build('cascoplaza', PLAN, model, PAINT, GROUPS)
