# SPDX-License-Identifier: GPL-3.0-or-later
"""Amador #1238 courtyard infill, quick / provisional, for Blender 5.3.1.

Original model artwork © Rolilink / Open PTY contributors, CC BY 4.0.
Footprints and path endpoints © OpenStreetMap contributors, ODbL 1.0,
Geofabrik Panama 2026-12-26. See SOURCES.md for the pinned data and grade.
Coordinator-supplied credited views support roadside planting character.
All hidden forms, dimensions, materials, doors, bay markings and tree
placements are design estimates. Abandonment comes from the extract.
2027-01-01 revision: tire contacts, garden path joins and roadside canopy.
"""

import json
from math import ceil, cos, dist, floor, sin, tau
from random import Random

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, unary_union

from amador_avenue import path_band
from biojardin import PLAN as GARDEN_PLAN, ROUTES as GARDEN_ROUTES, level as garden_level
from cinta import ROOT, Spine, bar, blend, kit
from cinta import left, positive, shift, taper, unit
from cinta_host import build, check


NAME = "amadorpatio"
ORIGIN = [-2830, 4050]
PARKING = "w580974586"
SHEDS = ("w580974587", "w580974588", "w580974589")
GALLERY = "w1313553719"
BUILDINGS = (PARKING, *SHEDS, GALLERY)
COLLECTIONS = (
    "w580974586 Shaded parking",
    "w580974587 Gabled shed",
    "w580974588 Lean-to shed",
    "w580974589 Hipped shed",
    "w1313553719 Garden gallery",
    "Parking bays and vehicles",
    "Courtyard broadleaf grove",
)
SURVEY = (
    "Quick / provisional, Amador #1238. Five OSM footprints. "
    "w580974587–589 tagged abandoned; n11146516105 tagged parking. "
    "No known hidden elevations. Roofs, openings, materials, parking treatment, "
    "threshold links and tree placements estimated. Supplied views inform roadside vegetation only."
    " Parking vehicle and pedestrian connections beyond the mapped cover remain on hold."
)
CREDIT = (
    "Original artwork © Rolilink / Open PTY contributors, CC BY 4.0 "
    "(https://creativecommons.org/licenses/by/4.0/). "
    "© OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright). "
    "Adjusted Copernicus GLO-30 grade, see Open PTY SOURCES.md."
)
PAINT = {
    "Parking slab": ("Concrete", "827f75"), "Warm fascia": ("Concrete", "d4c7ab"),
    "Flat roof": ("Concrete", "a29b8b"), "Soffit": ("Concrete", "bab19e"),
    "Pier base": ("Concrete", "737976"), "Bay line": ("Paint", "e3ded0"),
    "Stop block": ("Concrete", "b8a479"), "Rubber": ("Concrete", "24292a"),
    "Car teal": ("Paint", "477776"), "Car pearl": ("Paint", "dedad0"),
    "Car glass": ("Glass", "35454c"), "Tail lens": ("Paint", "943b35"),
    "Lamp lens": ("Paint", "e4ddd0"), "Wheel hub": ("Metal", "92988f"),
    "Aged lime": ("Concrete", "ada68e"), "Muted sage": ("Concrete", "8b9382"),
    "Washed ochre": ("Concrete", "b29c7b"), "Damp plinth": ("Concrete", "6f7562"),
    "Dry patina": ("Concrete", "968e79"), "Deep weathering": ("Concrete", "747761"),
    "Old red sheet": ("Metal", "87534b"), "Oxidized zinc": ("Metal", "7b8280"),
    "Brown sheet": ("Metal", "736357"), "Dark gutter": ("Metal", "626967"),
    "Board grain": ("Concrete", "887966"), "Dark screen": ("Metal", "464c43"),
    "Gallery wall": ("Concrete", "d4ccaf"), "Gallery canopy": ("Metal", "526861"),
    "Gallery shade": ("Glass", "425652"), "Threshold stone": ("Concrete", "b6b1a0"),
    "Garden connector": ("Concrete", "cebfab"),
    "Canopy deep": ("Paint", "285638"), "Canopy mid": ("Paint", "397043"),
    "Canopy lit": ("Paint", "56874b"), "New foliage": ("Paint", "658f4b"),
    "Understory": ("Paint", "38683e"), "Branch": ("Concrete", "635a44"),
}
SLAB_LIFT = .028


def ring(polygon):
    return positive(list(polygon.exterior.coords)[:-1])


def polygon(e, key):
    shape = Polygon(e.way(key))
    assert shape.is_valid and shape.area > 0, key
    return shape


def rectangle(a, b, width):
    n = left(unit(a, b))
    return [shift(a, n, -width/2), shift(b, n, -width/2),
            shift(b, n, width/2), shift(a, n, width/2)]


def walls(part, material, boundary, low, high):
    for _, (a, b) in kit.edges(boundary):
        part.face(material, (*a, low(a)), (*b, low(b)), (*b, high(b)), (*a, high(a)))


def drape(e, part, shape, material, offset, skirt=None):
    """Clip to the 5 m terrain triangles so surface height follows actual grade."""
    x0, y0, x1, y1 = shape.bounds
    offset_x, offset_y = ORIGIN[0] % 5, ORIGIN[1] % 5
    rim = shape.boundary.buffer(.00001) if skirt else None
    surface = lambda p: e.ground(p)+offset
    for i in range(floor((x0+offset_x)/5), ceil((x1+offset_x)/5)):
        for j in range(floor((y0-offset_y)/5), ceil((y1-offset_y)/5)):
            x, y = i*5-offset_x, j*5+offset_y
            a, b, c, d = (x,y), (x+5,y), (x+5,y+5), (x,y+5)
            # NW to SE in the host's east/south lattice after the Y flip.
            for triangle in ((a,b,c), (a,c,d)):
                block = shape.intersection(Polygon(triangle))
                for patch in getattr(block, "geoms", (block,)):
                    if patch.geom_type == "Polygon" and patch.area > .00001:
                        boundary = ring(patch)
                        part.face(material, *((*p, surface(p)) for p in boundary))
                        if skirt:
                            finish, lift = skirt
                            for _, (a, b) in kit.edges(boundary):
                                if rim.covers(LineString((a,b))):
                                    part.face(finish, (*a,e.ground(a)+lift), (*b,e.ground(b)+lift),
                                              (*b,surface(b)), (*a,surface(a)))


def column(e, part, p, size, top, material="Soffit"):
    x, y = p
    xy = [(x-size,y-size),(x+size,y-size),(x+size,y+size),(x-size,y+size)]
    low = min(e.ground(q) for q in xy)-.10
    part.prism(material, xy, low, top)


def parking(e, shape):
    boundary = ring(shape)
    slab = e.Part(1, PARKING+" · terrain-fitted parking apron")
    drape(e, slab, shape, "Parking slab", SLAB_LIFT, ("Pier base", -.065))
    slab.finish()
    inner = shape.buffer(-.08, join_style=2)
    roof = max(e.ground(p) for p in boundary)+2.84
    canopy = e.Part(1, PARKING+" · flat roof and open pier bays")
    canopy.face("Flat roof", *((*p,roof) for p in boundary))
    canopy.face("Soffit", *((*p,roof-.30) for p in reversed(boundary)))
    walls(canopy,"Warm fascia",boundary,lambda p: roof-.30,lambda p: roof)

    anchor = e.node("n11146516105")
    assert shape.contains(Point(anchor))
    across = unit((0,0), (.803,.596))
    along = left(across)
    # Along-roof axis and two open parking rows with a central maneuvering aisle.
    def at(s, t):
        return shift(shift(anchor, across, s), along, t)

    columns = []
    for t in (-10.4, 9.6):
        row = [at(s,t) for s in (-27,-20,-12,-4,4,12,20,27)]
        row = [p for p in row if shape.buffer(-.68).covers(Point(p))]
        for p in row:
            column(e, canopy, p, .22, roof-.56)
            columns.append(p)
        beam = rectangle(row[0], row[-1], .48)
        assert shape.covers(Polygon(beam))
        canopy.prism("Soffit", beam, roof-.56, roof-.30)
    assert len(columns) >= 8
    aisle = [at(s,t) for s in range(-24,28,2) for t in (-2,0,2)]
    assert all(shape.covers(Point(p)) for p in aisle)
    assert min(roof-.30-e.ground(p)-SLAB_LIFT for p in aisle) > 2.3
    assert all(Point(p).distance(LineString((at(-24,0),at(26,0))))>8 for p in columns)
    canopy.finish()

    mid = e.Part(6, "Mid "+PARKING+" · bay marking and wheel stops")
    near = e.Part(6, "Near "+PARKING+" · pier shoes, joints and lighting")
    for p in columns:
        column(e, near, p, .275, e.ground(p)+.30, "Pier base")
    painted = {}
    stops = {}
    for side in (-1, 1):
        for s in range(-24, 26, 3):
            a, b = at(s,side*4.5), at(s,side*9)
            stripe = Polygon(rectangle(a,b,.095))
            if inner.covers(stripe):
                drape(e, mid, stripe, "Bay line", .040)
                painted[side,s] = True
            if (side,s) in painted and (side,s-3) in painted:
                a, b = at(s-2.3,side*8.7), at(s-.7,side*8.7)
                stop = Polygon(rectangle(a,b,.16))
                stops[side,s] = stop
                drape(e, near, stop, "Stop block", .140, ("Stop block", SLAB_LIFT))
    for s in (-16,-8,0,8,16,24):
        a, b = at(s-.68,0), at(s+.68,0)
        if inner.covers(Polygon(rectangle(a,b,.14))):
            bar(near, "Lamp lens", a,b,.14,roof-.37,roof-.31)
    for s in (-15, -5, 5, 15):
        joint = Polygon(rectangle(at(s,-3.7),at(s,3.7),.037))
        if inner.covers(joint):
            drape(e, near, joint, "Pier base", .035)
    mid.finish()
    near.finish()

    cars = e.Part(6, PARKING+" · two original parked cars with tires")
    detail = e.Part(6, "Near "+PARKING+" · hubs and lamps")
    for side,s,paint in ((-1,-6,"Car teal"), (1,6,"Car pearl")):
        p = at(s-1.5,side*6.43)
        body, tires = car(e, cars, detail, p, shift((0,0),along,side), paint)
        envelope = body.union(tires)
        assert inner.covers(envelope)
        shoes = (Point(pier).buffer(.275, cap_style="square") for pier in columns)
        pier_gap = min(envelope.distance(shoe) for shoe in shoes)
        stop_gap = envelope.distance(stops[side,s])
        assert pier_gap >= .62 and stop_gap >= .14
        print("CAR CLEARANCE", paint, "pier/stop m", round(pier_gap,3), round(stop_gap,3))
    cars.finish()
    detail.finish()
    print("PARKING", len(columns), "piers", round(roof,3), "m estimated roof EGM2008")
    # The closest mapped drive and the modeled promenade-side walk stop
    # short of the cover. Keep both projections within the mapped envelope.
    access = Spine(e.way("w74450868"))
    road = LineString(access.p).buffer(3.2, quad_segs=5)
    walk = path_band(access, 3.18, 5.42, spacing=4).difference(road)
    print("PARKING HOLD", "distance to Transversal F road/walk edges, m",
          round(shape.distance(road),3), round(shape.distance(walk),3))


def car(e, part, detail, center, forward, paint):
    sideways = left(forward)
    outline = [(-1.92,-.71),(-1.70,-.86),(1.62,-.86),(2.04,-.58),
               (2.04,.58),(1.62,.86),(-1.70,.86),(-1.92,.71)]

    def xy_at(s,t):
        return shift(shift(center,forward,s),sideways,t)

    def vertex(s,t,h):
        xy = xy_at(s,t)
        return (*xy,e.ground(xy)+h)

    def hull(lower, upper, sides, cap):
        part.face(cap,*upper)
        part.face(sides,*reversed(lower))
        for i in range(len(lower)):
            part.face(sides,lower[i-1],lower[i],upper[i],upper[i-1])

    hull([vertex(s,t,.23) for s,t in outline],
         [vertex(s*.98,t,.77) for s,t in outline], paint, paint)
    hull([vertex(s,t,.77) for s,t in ((-1.35,-.73),(1.12,-.73),(1.12,.73),(-1.35,.73))],
         [vertex(s,t,1.38) for s,t in ((-.89,-.59),(.59,-.59),(.59,.59),(-.89,.59))],
         "Car glass",paint)
    tire_bounds = []
    for sign in (-1,1):
        for s in (-1.20,1.25):
            def tire(t,r):
                return [vertex(s+r*sin(i*tau/8), sign*t,
                               SLAB_LIFT+.31+r*cos(i*tau/8)) for i in range(8)]
            inner, outer, hub = tire(.77,.31), tire(.90,.31), tire(.902,.15)
            tire_bounds.append(Polygon([xy_at(u,sign*t) for u,t in
                                       ((s-.31,.77),(s+.31,.77),(s+.31,.902),(s-.31,.902))]))
            if sign == -1:
                inner, outer, hub = inner[::-1], outer[::-1], hub[::-1]
            for i in range(8):
                part.face("Rubber",inner[i-1],inner[i],outer[i],outer[i-1])
            part.face("Rubber",*outer)
            part.face("Rubber",*reversed(inner))
            detail.face("Wheel hub",*hub)
        detail.face("Tail lens",vertex(-1.918,.69*sign,.48),vertex(-1.918,.39*sign,.48),
                    vertex(-1.911,.39*sign,.65),vertex(-1.911,.69*sign,.65))
        detail.face("Lamp lens",vertex(2.032,.52*sign,.48),vertex(2.032,.24*sign,.48),
                    vertex(2.021,.24*sign,.67),vertex(2.021,.52*sign,.67))
    return Polygon([xy_at(s,t) for s,t in outline]), unary_union(tire_bounds)


def facade(part, detail, a, b, base, top, material, openings, back="Dark screen"):
    """Make actual reveals by splitting the exterior around each opening."""
    inward = left(unit(a,b))

    def loc(t, depth=0):
        return shift(blend(a,b,t),inward,depth)

    def panel(t1,t2,lo,hi,mat,depth=0):
        if t2 > t1 and hi > lo:
            p,q = loc(t1,depth),loc(t2,depth)
            part.face(mat,(*p,lo),(*q,lo),(*q,hi),(*p,hi))

    start = 0
    for s,t,low,high,boarded in openings:
        panel(start,s,base,top,material)
        panel(s,t,base,low,material)
        panel(s,t,high,top,material)
        panel(s,t,low,high,"Board grain" if boarded else back,.19)
        p,q,r,u = loc(s),loc(t),loc(t,.19),loc(s,.19)
        if low > base:
            part.face(material,(*p,low),(*q,low),(*r,low),(*u,low))
        part.face(material,(*q,high),(*p,high),(*u,high),(*r,high))
        part.face(material,(*p,high),(*p,low),(*u,low),(*u,high))
        part.face(material,(*q,low),(*q,high),(*r,high),(*r,low))
        if boarded:
            for k in (.21,.48,.74):
                z = low+(high-low)*k
                bar(detail,"Dry patina",loc(s,.145),loc(t,.145),.048,z,z+.085)
        else:
            for k in range(1,12):
                p = loc(s+(t-s)*k/12,.145)
                detail.box("Dark gutter",p[0]-.011,p[0]+.011,p[1]-.011,p[1]+.011,low,high)
            for k in (.32,.67):
                z = low+(high-low)*k
                bar(detail,"Dark gutter",loc(s,.145),loc(t,.145),.027,z,z+.023)
        start = t
    panel(start,1,base,top,material)


def shed(e, shape, key, index):
    boundary = ring(shape)
    longest = max(kit.edges(boundary), key=lambda edge: LineString(edge[1]).length)[0]
    a,b,c,d = boundary[longest:]+boundary[:longest]
    core = ring(shape.buffer(-.29,join_style=2))
    i = min(range(4),key=lambda i: Point(core[i]).distance(Point(a)))
    core = core[i:]+core[:i]
    base = max(e.ground(p) for p in core)+.14
    eave = base+(2.65,2.45,2.72)[index]
    style = ("gabled","lean-to","hipped")[index]
    wall = ("Aged lime","Muted sage","Washed ochre")[index]
    metal = ("Old red sheet","Oxidized zinc","Brown sheet")[index]
    part = e.Part(2+index,key+" · "+style+" roof and recessed masonry")
    detail = e.Part(2+index,"Near "+key+" · weathering, boards and screens")
    trim = e.Part(2+index,"Mid "+key+" · gutters, downpipes and roof seams")
    walls(part,"Damp plinth",core,lambda p: e.ground(p)-.12,lambda p: base)
    for i,(p,q) in kit.edges(core):
        openings = {
            0: [(.13,.26,base+.85,eave-.56,False),
                (.43,.57,base+.042,eave-.36,True),(.72,.87,base+.96,eave-.56,index==1)],
            1: [(.32,.62,base+1.0,eave-.52,index!=0)],
            2: [(.20,.34,base+.98,eave-.66,True),(.62,.76,base+1.09,eave-.53,False)],
            3: [],
        }[i]
        facade(part,detail,p,q,base,eave,wall,openings)
        rng = Random(300+index*9+i)
        for _ in range(21):
            s = rng.uniform(.025,.94)
            t = min(.978,s+rng.uniform(.008,.04))
            v,w = (shift(blend(p,q,k),left(unit(p,q)),-.002) for k in (s,t))
            low,high = base+rng.uniform(.003,.09),base+rng.uniform(.11,.31)
            detail.face(rng.choice(("Deep weathering","Dry patina")),
                        (*v,low),(*w,low),(*w,high-.055),(*v,high))

    def at(u,v):
        return blend(blend(a,b,u),blend(d,c,u),v)

    def z(v):
        if index==1:
            return eave+.14+.85*v
        return eave+.14+(1.42 if index==0 else 1.10)*(1-abs(2*v-1))

    hip = .18 if index==2 else 0
    ea,eb,ec,ed = ((*p,z(v)) for p,v in zip((a,b,c,d),(0,0,1,1)))
    if index==1:
        panels = [(ea,eb,ec,ed)]
    else:
        r1,r2 = (*at(hip,.5),z(.5)),(*at(1-hip,.5),z(.5))
        panels = [(ea,eb,r2,r1),(r1,r2,ec,ed)]
        if hip:
            panels.extend(((eb,ec,r2),(ed,ea,r1)))
        else:
            part.face(wall,ed,ea,r1)
            part.face(wall,eb,ec,r2)
    for panel in panels:
        part.face(metal,*panel)
    lower = [(*p,eave) for p in (a,b,c,d)]
    outer = [ea,eb,ec,ed]
    part.face(wall,*reversed(lower))
    for i in range(4):
        part.face(metal,lower[i-1],lower[i],outer[i],outer[i-1])

    for v in (0,1):
        p,q = (at(u,v*.97+.015) for u in (.012,.988))
        bar(trim,"Dark gutter",p,q,.12,z(v)-.045,z(v)+.033)
        pipe = at(.038,v*.95+.025)
        taper(trim,"Dark gutter",(*pipe,e.ground(pipe)+.18),(*pipe,z(v)-.02),.046,.046,6)
    for u in [k/26 for k in range(1,26)]:
        if hip and (u < hip+.015 or u > 1-hip-.015):
            continue
        breaks = (0,1) if index==1 else (0,.5,1)
        for v,w in zip(breaks,breaks[1:]):
            half = .0024
            trim.face("Dark gutter",(*at(u-half,v),z(v)+.014),(*at(u+half,v),z(v)+.014),
                      (*at(u+half,w),z(w)+.014),(*at(u-half,w),z(w)+.014))
    part.finish()
    detail.finish()
    trim.finish()
    print(key, style, "estimated roof EGM2008", round(max(z(0),z(.5),z(1)),3))


THRESHOLD_OFFSET = .122


def world(p):
    return tuple(round(v,3) for v in (p[0]+ORIGIN[0], ORIGIN[1]-p[1], p[2]))


def gallery(e, shape):
    boundary = ring(shape)
    core = ring(shape.buffer(-.78,join_style=2))
    entrance_edges = {}
    joins = []
    for route,at_end in ((1313553717,True),(1313553718,False)):
        key = f"w{route}"
        axis = Spine(e.way(key))
        station = axis.length if at_end else 0
        p = axis.at(station)
        width, _ = GARDEN_ROUTES[route]
        # Mirror biojardin.path's terminal row, including both edge heights.
        normal = left(axis.tangent(station,min(width*.49,.93)))
        corners = [shift(p,normal,sign*width/2) for sign in (-1,1)]
        path_row = [(*q,garden_level(e,route,axis,station,q)) for q in corners]
        idx, (a,b) = min(kit.edges(core),key=lambda item: LineString(item[1]).distance(Point(p)))
        assert idx not in entrance_edges
        edge = LineString((a,b))
        span = 1.28/edge.length
        t = max(span,min(1-span,edge.project(Point(p),normalized=True)))
        entrance_edges[idx] = (t-span/2,t+span/2)
        door = blend(a,b,t)
        join = tuple(nearest_points(shape.boundary,LineString((p,door)))[0].coords[0])
        _,(c,d) = min(kit.edges(boundary),key=lambda item: LineString(item[1]).distance(Point(join)))
        tangent = unit(c,d)
        if dist(corners[0],c)>dist(corners[1],c):
            path_row.reverse()
        join_row = [shift(join,tangent,sign*width/2) for sign in (-1,1)]
        assert all(LineString((c,d)).distance(Point(q)) < .001 for q in join_row)
        joins.append((key,path_row,join_row,door))
    base = sum(e.ground(blend(*row,.5)) for _,_,row,_ in joins)/len(joins)+THRESHOLD_OFFSET
    top = base+2.88
    part = e.Part(5,GALLERY+" · shaded garden gallery and thresholds")
    trim = e.Part(5,"Mid "+GALLERY+" · door framing and shade screen")
    part.prism("Gallery canopy",boundary,top,top+.16)
    walls(part,"Threshold stone",boundary,lambda p: e.ground(p)-.09,lambda p: base)
    part.face("Threshold stone",*((*p,base) for p in boundary))
    for idx,(a,b) in kit.edges(core):
        span = entrance_edges.get(idx)
        if span:
            left_edge,right_edge = span
            openings = [(left_edge,right_edge,base,base+2.28,False)]
        else:
            openings = [(.19,.81,base+.92,base+2.22,False)]
        facade(part,trim,a,b,base,top,"Gallery wall",openings,"Gallery shade")
    for p in ring(shape.buffer(-.26,join_style=2)):
        column(e,part,p,.10,top,"Soffit")
    for key,path_row,join_row,door in joins:
        walk = e.Part(5,GALLERY+" · threshold join to "+key)
        landing = [(*q,base) for q in join_row]
        edge = [*path_row,*reversed(landing)]
        patch = Polygon([q[:2] for q in edge])
        assert patch.is_valid and patch.intersection(shape).area < .00001
        if not patch.exterior.is_ccw:
            edge.reverse()
        a,b,c,d = edge
        walk.face("Garden connector",a,b,c)
        walk.face("Garden connector",a,c,d)
        for _, (a,b) in kit.edges(edge):
            low_a = min(e.ground(a[:2])-.025,a[2]-.14)
            low_b = min(e.ground(b[:2])-.025,b[2]-.14)
            walk.face("Damp plinth",(*a[:2],low_a),(*b[:2],low_b),b,a)
        walk.finish()
        path_center = blend(*path_row,.5)
        join_center = blend(*landing,.5)
        grades = [(b[2]-a[2])/dist(a[:2],b[:2])*100 for a,b in
                  zip([path_row[0],path_center,path_row[1]],
                      [landing[0],join_center,landing[1]])]
        print("JOIN",key,"path L/C/R",*[world(q) for q in (path_row[0],path_center,path_row[1])],
              "apron",world(join_center),"door",world((*door,base)),
              "grade L/C/R %",*[round(g,2) for g in grades])
    part.finish()
    trim.finish()


# Additional mapped cycleway segment west of the service loop. The full way
# is outside the paseo plan. Coordinates are from the same pinned extract.
WEST_CYCLEWAY = ((-3011.666,3963.973),(-2941.122,4027.878),
                 (-2917.809,4057.663),(-2885.710,4099.614))


def grove_keepouts(e):
    blocked = []
    for key,feature in e.features.items():
        tags = feature["tags"]
        path = tags.get("highway")
        points = e.way(key)
        if len(points) < 2:
            continue
        if path:
            width = {"footway":2.4,"steps":2.4,"cycleway":3.2,
                     "track":9,"service":9}.get(path,11)
            blocked.append(LineString(points).buffer(width))
        elif any(k in tags for k in ("building","amenity","leisure","landuse","barrier")):
            closed = feature["points"][0] == feature["points"][-1]
            blocked.append((Polygon(points).buffer(0) if closed else LineString(points)).buffer(1.1))
    blocked.append(LineString([e.local(p) for p in WEST_CYCLEWAY]).buffer(3.2))
    return unary_union(blocked)


def crown(part, center, width, depth, height, rng, sides, tiers, palette):
    """Irregular closed foliage volume with real silhouette and tinted facets."""
    x,y,z = center
    phase = rng.random()*tau
    rings = []
    for j in range(tiers):
        t = (j+1)/(tiers+1)
        bulge = sin(t*tau/2)**.72
        points = []
        for i in range(sides):
            theta = phase+(i+.33*(j%2))*tau/sides
            radius = rng.uniform(.81,1.05)*bulge
            points.append((x+cos(theta)*width*radius,y+sin(theta)*depth*radius,
                           z+(2*t-1)*height+rng.uniform(-.08,.08)*height))
        rings.append(points)
    bottom,top = (x,y,z-height*.94),(x,y,z+height)
    for i in range(sides):
        next_i = (i+1)%sides
        part.face(palette[0],bottom,rings[0][next_i],rings[0][i])
        for j,(lo,hi) in enumerate(zip(rings,rings[1:])):
            pigment = palette[min(j,len(palette)-2)+rng.randrange(2)]
            part.face(pigment,lo[i],lo[next_i],hi[i])
            part.face(pigment,lo[next_i],hi[next_i],hi[i])
        part.face(palette[-1],rings[-1][i],rings[-1][next_i],top)


def grove(e):
    keepouts = grove_keepouts(e)
    candidates = Polygon([(-90,66),(-85,45),(-65,31),(-50,22),(-21,21),
                          (2,13),(17,8),(31,15),(41,34),(39,55),(25,67),
                          (5,72),(-27,76),(-63,91),(-82,91)])
    permitted = candidates.difference(keepouts)
    rng = Random(1238)
    trees = []
    for row,y in enumerate(range(17,88,10)):
        for x in range(-86+5*(row%2),42,11):
            p = (x+rng.uniform(-1.6,1.6),y+rng.uniform(-2,2))
            r = rng.uniform(3.65,5.20)
            if permitted.covers(Point(p).buffer(r)):
                trees.append((p,r,rng.uniform(8.2,13.8)))
    shrubs = []
    for _ in range(240):
        p = rng.uniform(-87,41),rng.uniform(13,87)
        r = rng.uniform(.65,1.42)
        if permitted.covers(Point(p).buffer(r)) and all(Point(p).distance(Point(q))>1.75 for q,_ in shrubs):
            shrubs.append((p,r))
            if len(shrubs)==36:
                break
    assert len(trees)>=18 and len(shrubs)>=30
    existing = len(trees)
    roadside = Random(1577)
    # Stagger larger crowns behind the roadside path where the supplied
    # views show a continuous backdrop. Locations and heights are estimates.
    for p in ((29,30),(31,38),(36,44),(37,55),(34,64),(28,73)):
        radius = roadside.uniform(4.8,5.25)
        if Point(p).distance(keepouts) >= radius and all(dist(p,q)>7.1 for q,_,_ in trees):
            trees.append((p,radius,roadside.uniform(10.0,11.75)))
    for i,(p,r,h) in enumerate(trees,1):
        foliage = rng if i <= existing else roadside
        stem = e.Part(7,f"Broadleaf {i:02} · trunk and crown")
        branch = e.Part(7,f"Mid Broadleaf {i:02} · boughs and lobes")
        leaf = e.Part(7,f"Near Broadleaf {i:02} · outer sprays")
        x,y = p
        g = e.ground(p)
        root = (*p,g-.12)
        fork = (x+.11*r,y-.06*r,g+h*.64)
        taper(stem,"Branch",root,fork,r*.081,r*.029,5)
        palette = ("Canopy deep","Canopy mid","Canopy lit","New foliage")
        crown(stem,(x,y,g+h*.77),r*.64,r*.59,h*.23,foliage,6,1,palette)
        phase = foliage.random()*tau
        for j in range(3):
            theta = phase+j*tau/3
            bx,by = x+cos(theta)*r*.43,y+sin(theta)*r*.43
            z = g+h*foliage.uniform(.70,.88)
            taper(branch,"Branch",blend(root,fork,.75), (bx,by,z),r*.034,r*.012,4)
            crown(branch,(bx,by,z),r*.48,r*.43,h*.145,foliage,5,2,palette)
            for _ in range(2+(i+j)%2):
                phi = foliage.random()*tau
                spread = foliage.uniform(.13,.25)*r
                center = (bx+cos(phi)*spread,by+sin(phi)*spread,z+h*foliage.uniform(-.11,.09))
                crown(leaf,center,r*.22,r*.19,h*.073,foliage,6,2,palette)
        for part in (stem,branch,leaf):
            part.finish()
    for i,(p,r) in enumerate(shrubs,1):
        base = e.ground(p)
        mid = e.Part(7,f"Mid Understory {i:02}")
        near = e.Part(7,f"Near Understory {i:02} · leaf masses")
        palette = ("Canopy deep","Understory","Canopy lit","New foliage")
        crown(mid,(*p,base+r*.61),r*.79,r*.68,r*.66,rng,5,1,palette)
        for j in range(3):
            angle = j*tau/3
            center = (p[0]+r*.41*cos(angle),p[1]+r*.41*sin(angle),base+r*.66)
            crown(near,center,r*.42,r*.39,r*.48,rng,5,2,palette)
        mid.finish()
        near.finish()
    print("GROVE",len(trees),"broadleaf crowns including",len(trees)-existing,
          "new roadside crowns;",len(shrubs),"understory clumps; buffered keepouts checked")


def model(e):
    e.kit.CREDIT = CREDIT
    scene = e.kit.bpy.context.scene
    scene["Credit"] = CREDIT
    scene["Projected origin (east, south)"] = ORIGIN
    scene["Coverage"] = "quick"
    scene["Features"] = ", ".join(BUILDINGS)
    scene["OSM extract SHA-256"] = e.area["pin"]
    shapes = {key: polygon(e,key) for key in BUILDINGS}
    parking(e, shapes[PARKING])
    for index,key in enumerate(SHEDS):
        shed(e, shapes[key],key,index)
    gallery(e, shapes[GALLERY])
    grove(e)
    # Check actual editable mesh coordinates against mapped envelopes.
    for obj in scene.objects:
        key = next((key for key in BUILDINGS if key in obj.name), None)
        if key and "join to" not in obj.name:
            footprint = shapes[key].buffer(.003)
            assert all(footprint.covers(Point(v.co.x,v.co.y)) for v in obj.data.vertices), obj.name
    print("FOOTPRINTS", "five OSM envelopes checked")


def main():
    check()
    plan = json.loads((ROOT/"amadorpaseo.plan.json").read_text(encoding="utf-8"))
    assert plan["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    assert GARDEN_PLAN["pin"] == plan["pin"]
    for key in ("w1313553717","w1313553718"):
        plan["features"][key] = GARDEN_PLAN["features"][key]
    plan["regions"][NAME] = {
        "title":"Amador · Patio y jardín (provisional)",
        "feature":PARKING,
        "base":ORIGIN,
        "terrainBounds":[-2945,3950,-2765,4175],
        "pin":plan["pin"],
    }
    plan["estimates"] = SURVEY
    build(NAME,plan,model,PAINT,COLLECTIONS)


if __name__ == "__main__":
    main()
