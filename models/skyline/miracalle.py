# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright 2027 Open PTY contributors. Authored 2027-01-01.
"""Miraflores lower arrival streets, Z3 #1578.

Plan © OpenStreetMap contributors, ODbL 1.0. Original art CC BY 4.0.
The pinned OSM plan fixes the alignment. Supplied cleared approaches,
in brief order, inform paving, paint, drainage, planting and furniture.
Dimensions, parked vehicles and street fittings are illustrative estimates.
"""
from bisect import bisect_right
from math import ceil, cos, dist, floor, hypot, pi, sin, tau
import json
from pathlib import Path
from random import Random

from shapely import constrained_delaunay_triangles, set_precision, union_all
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient

import cinta_host
from cinta import Spine, bar, blend, disk, left, positive, shift, unit

NAME = "miracalle"
ROADS = ("w85687021", "w85687175", "w620717638", "w620717639",
         "w1113407522", "w1113428801", "w1223807381", "w1307971691")
PARKING = ("w1113428800", "w1113407523")
STOPS = ("n11711578330", "n2694731965")
# The four-metre service roads continue in the released tile at grade
# + .32 + .015 * width. Rise from a 13 cm curb to the raised stair toe.
ROAD, WALK, KERB = .38, .60, .13
AXIS = hypot(1, 1.025)
COLLECTIONS = ("Lower network", "Visitor parking", "Bank foot and crossings",
               "Cinema approach", "Stops and lighting", "Parking vehicles",
               "Setback planting")
ART = "Original art © Open PTY contributors, CC BY 4.0"
PAINT = {
    "Asphalt": ("Concrete", "53585a"), "Resurfacing": ("Concrete", "484f52"),
    "Wear": ("Concrete", "626769"), "Parking concrete": ("Concrete", "8a9090"),
    "Stone paving": ("Concrete", "a7a49a"), "Paving light": ("Concrete", "b2aea4"),
    "Paving dark": ("Concrete", "999990"), "Joint": ("Concrete", "777872"),
    "Gutter": ("Concrete", "727673"), "Curb concrete": ("Concrete", "aba99b"),
    "Traffic yellow": ("Paint", "ddae38"), "Worn yellow": ("Paint", "ad8d47"),
    "Road white": ("Paint", "deded0"), "Worn white": ("Paint", "a7ada9"),
    "Boarding blue": ("Paint", "638d9c"), "Tactile": ("Paint", "cfac50"),
    "Drain": ("Metal", "333c3d"), "Post": ("Metal", "485254"),
    "Reflector": ("Paint", "ece9d9"), "Rubber": ("Concrete", "24292b"),
    "Alloy": ("Metal", "a2aaae"), "Vehicle glass": ("Glass", "34505a"),
    "Pale car": ("Paint", "dfdfdb"), "Grey car": ("Paint", "758389"),
    "Blue car": ("Paint", "405969"), "Dark car": ("Paint", "313837"),
    "Red car": ("Paint", "8f5145"), "Tail light": ("Paint", "a32e26"),
}


class Part(cinta_host.Part):
    """Keep editable and exported geometry on the same millimetre grid."""

    def face(self, color, *points):
        snapped = tuple(tuple(round(c, 3) for c in p) for p in points)
        if len(set(snapped)) == len(points):
            super().face(color, *snapped)

    def finish(self):
        if self.faces:
            super().finish()


def absolute(u, v):
    return (-7867.518 + (u + 1.025*v)/AXIS, -2932.746 + (1.025*u-v)/AXIS)


def uv(area, p):
    x = area["base"][0] + p[0] + 7867.518
    s = area["base"][1] - p[1] + 2932.746
    return (x + 1.025*s)/AXIS, (1.025*x-s)/AXIS


def line_buffer(points, half):
    return LineString(points).buffer(half, quad_segs=3, cap_style="flat", join_style="round")


def polygons(geometry):
    if geometry.geom_type == "Polygon":
        if geometry.area > 1e-6:
            yield geometry
    elif hasattr(geometry, "geoms"):
        for child in geometry.geoms:
            yield from polygons(child)


def triangles(shape):
    for region in polygons(set_precision(shape, .001)):
        for triangle in constrained_delaunay_triangles(region).geoms:
            if triangle.area > 1e-6:
                yield list(orient(triangle).exterior.coords)[:-1]


def terrain_patches(e, shape):
    """Cut on the host's terrain triangles so every sample between knots fits."""
    xmin, ymin, xmax, ymax = shape.bounds
    west, _, _, south = e.area["terrainBounds"]
    x0, y0 = e.local((west, south))
    for i in range(floor((xmin-x0)/5), ceil((xmax-x0)/5)):
        x = x0+5*i
        for j in range(floor((ymin-y0)/5), ceil((ymax-y0)/5)):
            y = y0+5*j
            a, b, c, d = (x,y), (x+5,y), (x+5,y+5), (x,y+5)
            for cell in (Polygon([a,b,c]), Polygon([a,c,d])):
                patch = shape.intersection(cell)
                if patch.area > 1e-6:
                    yield i, j, patch


def surface(e, part, shape, material, height, tile=False):
    if shape.is_empty:
        return
    if not tile:
        for ring in triangles(shape):
            part.face(material, *((*p, height(p)) for p in ring))
        return
    for i, j, patch in terrain_patches(e, shape):
        finish = material(i,j) if callable(material) else material
        for ring in triangles(patch):
            part.face(finish, *((*p, height(p)) for p in ring))


def rect(p, heading, a, b, c, d):
    across = left(heading)
    return [shift(shift(p, heading, x), across, y) for x,y in
            [(a,c), (b,c), (b,d), (a,d)]]


def strip(a, b, width):
    return Polygon(rect(a, unit(a,b), 0, dist(a,b), -width/2, width/2))


def box_uv(at, u0, u1, v0, v1):
    return Polygon([at(u0,v0), at(u1,v0), at(u1,v1), at(u0,v1)])


def tile_road_plan(points):
    # The retained four-metre tile road uses individual straight ribbons,
    # extended by 9% of the width at both ends of each segment.
    return union_all([Polygon(rect(a,unit(a,b),-.36,dist(a,b)+.36,-2,2))
                      for a,b in zip(points,points[1:])])


def road_model(e, at, lines, retained):
    p = Part(1, "Lower routes | eight pinned service ways")
    mid = Part(1, "Mid Asphalt | resurfacing, lane paint and arrows")
    near = Part(1, "Near Asphalt | patched edges, covers and drains")
    road = union_all([line_buffer(p, 2.7) for p in lines.values()])
    neighbourhood = lambda q: e.ground(q)+ROAD
    areas = [
        Polygon([at(-267,165),at(-259,159),at(-173,148),at(-173,151),at(-259,164)]),
        box_uv(at,-68,-7.9,153.1,155.8),
        box_uv(at,39.5,45.2,169,203),
    ]
    areas = road.intersection(union_all(areas))
    surface(e, p, road.difference(areas), "Asphalt", neighbourhood, True)
    surface(e, p, areas, "Resurfacing", neighbourhood, True)
    # The tile owns the long access road. Carry a thin wearing course
    # across its first four segments past both parking junctions so the
    # surface does not flip between light aggregate and dark asphalt.
    shared = retained
    finish_height = lambda q: neighbourhood(q)+.008
    surface(e,p,shared.difference(areas),"Asphalt",finish_height,True)
    surface(e,p,shared.intersection(areas),"Resurfacing",finish_height,True)
    # Lane paint is kept clear of service junctions and the boarding crossing.
    main = Spine(lines["w85687021"])
    for start, end in [(9,56),(66,146),(150,192)]:
        marks = list(main.between(start,end,3.5))
        for a, b in zip(marks,marks[1:]):
            shape = strip(main.at(a),main.at(b),.10).intersection(road)
            surface(e, mid, shape, "Traffic yellow", lambda q: neighbourhood(q)+.009, True)
    for u,v,direction in [(-49,152.2,1),(-89,176,1),(40.6,193,-1),
                          (-151,163.1,1),(2,162.1,1)]:
        angle = unit(at(u,v),at(u+direction,v)) if u != 40.6 else unit(at(u,v),at(u,v+1))
        anchor = at(u,v)
        normal = left(angle)
        shape = Polygon([shift(shift(anchor,angle,a),normal,b) for a,b in
                         [(-1.12,-.075),(.35,-.075),(.35,-.31),(1.05,0),
                          (.35,.31),(.35,.075),(-1.12,.075)]])
        surface(e, mid, shape.intersection(road), "Worn white",
                lambda q: neighbourhood(q)+.012, True)
    for i,(u,v) in enumerate([(-254,161),(-200,151),(-150,149.7),(-101,149.9),
                               (-64,151.2),(-37,154),(-14,155.8),(-56,163.9),
                               (8,162),(42,177),(40,205),(-29,199)]):
        center = at(u,v)
        lid = Polygon(disk(center,.31,14))
        surface(e, near, lid.intersection(road), "Gutter", lambda q: neighbourhood(q)+.011, True)
        for row in (-.14,-.07,0,.07,.14):
            grate = box_uv(at,u-.18,u+.18,v+row-.012,v+row+.012)
            surface(e, near, grate.intersection(road), "Drain", lambda q: neighbourhood(q)+.015, True)
        patch = box_uv(at,u+.72,u+2.9,v-.72,v-.27)
        surface(e, near, patch.intersection(road), "Wear", lambda q: neighbourhood(q)+.005, True)
    for part in (p,mid,near):
        part.finish()
    return road


PARKING_THROATS = [(-58,-50,163.5,169),(-7,1,161,169),(17,24,160,170),
                   (-70,-61,175,183),(-187,-181,164,172)]


def parking_model(e, at, road, lots, raised):
    paving = Part(2, "Lower parking | w1113428800 and w1113407523")
    marking = Part(2, "Mid Parking | stall rows and yellow wheel stops")
    detail = Part(2, "Near Parking | worn stripes, concrete joints and wheel-stop reflectors")
    # Short paved throats connect the mapped lot edges to the mapped aisles.
    for u0,u1,v0,v1 in PARKING_THROATS:
        shape = box_uv(at,u0,u1,v0,v1).difference(union_all([road,*lots,raised]))
        surface(e,paving,shape,"Asphalt",lambda p:e.ground(p)+ROAD,True)
    for i,lot in enumerate(lots):
        surface(e,paving,lot.difference(road),"Parking concrete" if i==0 else "Asphalt",
                lambda p:e.ground(p)+ROAD,True)
    cars = []
    for lot_index, u0, count, v0, slope, inward, step in [
        (0,-49,9,168.15,.005,1,2.65), (0,2,5,168.34,.005,1,2.65),
        (0,-57,33,190.95,.203,-1,2.68),
        (1,-182,38,156.35,.0043,1,2.68),
        (1,-179,37,173.60,.0043,-1,2.68),
    ]:
        lot = lots[lot_index]
        for i in range(count):
            u = u0+step*i
            v = v0+slope*(u-u0)
            outline = box_uv(at,u,u+step,*sorted((v+.4*inward,v+4.9*inward)))
            if not lot.covers(outline) or road.intersection(outline).area>.04:
                continue
            w = .09 if i%6 else .064
            shape = box_uv(at,u,u+w,*sorted((v+.5*inward,v+4.9*inward)))
            surface(e,marking,shape,"Worn white" if i%5==0 else "Road white",
                    lambda p:e.ground(p)+ROAD+.01,True)
            a,b = at(u+.58,v+.88*inward),at(u+step-.54,v+.88*inward)
            h = e.ground(blend(a,b,.5))+ROAD
            bar(marking,"Worn yellow" if i%4==0 else "Traffic yellow",a,b,.15,h-.04,h+.11)
            for f in (.11,.83):
                c,d = blend(a,b,f),blend(a,b,f+.065)
                bar(detail,"Reflector",c,d,.063,h+.111,h+.116)
            if (i+lot_index*2)%5==2:
                center = at(u+step*.53,v+2.98*inward)
                heading = unit(at(u,v),at(u,v-inward))
                envelope = Polygon(rect(center,heading,-2.05,2.08,-.94,.94))
                if lot.covers(envelope) and not road.intersects(envelope):
                    cars.append((center,heading,envelope))
    for lot in lots:
        for i in range(54):
            u = -182+i*4
            seam = box_uv(at,u,u+.022,156,211).intersection(lot).difference(road)
            surface(e,detail,seam,"Joint",lambda p:e.ground(p)+ROAD+.004,True)
    for part in (paving,marking,detail):
        part.finish()
    return cars


def frontage(e, at, lines, road):
    stone = Part(3, "Bank-foot sidewalk | w85687021 / w1223807381")
    curb = Part(3, "Mid Sidewalk | yellow curbs, gutters and bus crossing")
    detail = Part(3, "Near Sidewalk | scored concrete, tactile bands and drain bars")
    approach = Part(4, "Cinema footway | flush sill at 8.46 m")
    arrivals = Part(4, "Mid Cinema footway | stone edges and threshold mat")
    scoring = Part(4, "Near Cinema footway | paving joints")
    station = [uv(e.area,p) for p in reversed(lines["w85687021"])]
    station += [uv(e.area,p) for p in lines["w1223807381"][1:]]
    station += [uv(e.area,p) for p in e.way("w263956805")[1:3]]
    abscissa = [u for u,_ in station]

    def center(u):
        i = min(max(bisect_right(abscissa,u)-1,0),len(station)-2)
        a,b = station[i:i+2]
        return a[1]+(b[1]-a[1])*(u-a[0])/(b[0]-a[0])

    def point(u, offset):
        return at(u,center(u)-offset)

    cuts = [uv(e.area,e.node(key))[0] for key in STOPS]
    west, east = -266.7, 20.8
    knots = sorted({west,east,-6.35,-3.85,*[u for u in abscissa if west<u<east],
                    *[u+k for u in cuts for k in (-2.55,-1.2,1.2,2.55)]})

    def band(a,b,lo,hi):
        return Polygon([point(a,lo),point(b,lo),point(b,hi),point(a,hi)])

    def pavement(p):
        u,v = uv(e.area,p)
        offset = center(u)-v
        cut = min(1,max(0,(2.55-min(abs(u-k) for k in cuts))/1.35))
        across = min(1,max(0,(4.3-offset)/2.0))
        slope = min(1,max(0,(offset-2.6)/.85))
        return e.ground(p)+ROAD+KERB*(1-cut*across)+(WALK-ROAD-KERB)*slope

    # The back edge previously passed through the last metre of the
    # descending landing on w263823744. The flight owns that surface.
    landing = box_uv(at,-21.7,-6.85,149.1,151.48)
    ramp = line_buffer(e.way("w839514983"),3.1)
    walks = []
    for a,b in zip(knots,knots[1:]):
        walk = band(a,b,2.3,5).difference(ramp)
        edge = band(a,b,2.3,2.48).difference(ramp)
        # Split at the end of the crossfall so the back of a cut stays level.
        for lo,hi in [(2.48,2.6),(2.6,3.45),(3.45,4.3),(4.3,5)]:
            paving = band(a,b,lo,hi).difference(ramp).difference(landing)
            surface(e,stone,paving,
                    lambda i,j: ("Stone paving","Paving light","Stone paving","Paving dark")[(i+3*j)%4],
                    pavement,True)
        surface(e,curb,edge,"Traffic yellow" if a<-72 else "Curb concrete",pavement,True)
        # Match the unsuppressed road edge at the second boarding island.
        # Retain concrete lip and drain even at the most distant tier.
        surface(e,stone,band(a,b,1.94 if a>=-8.09 else 2.02,2.3),"Gutter",
                lambda p:e.ground(p)+ROAD+.006,True)
        for u in (a+(b-a)*i/ceil((b-a)/2.8) for i in range(ceil((b-a)/2.8))):
            joint = band(u+.004,min(u+.024,b),2.55,4.91).difference(ramp)
            surface(e,detail,joint.difference(landing),"Joint",lambda p:pavement(p)+.004,True)
        # Narrow, terrain-following face meets the asphalt at the foot.
        n = max(1,ceil((b-a)/2))
        for i in range(n):
            c,d = a+(b-a)*i/n,a+(b-a)*(i+1)/n
            x,y = point(c,2.3),point(d,2.3)
            if ramp.intersects(LineString([x,y])):
                continue
            # At the center of a curb cut the throat is flush.
            if max(pavement(t)-e.ground(t)-ROAD for t in (x,y))>.002:
                floor_x, floor_y = e.ground(x)+ROAD,e.ground(y)+ROAD
                if min(pavement(x)-floor_x,pavement(y)-floor_y)<.002:
                    if pavement(x)-floor_x>.002:
                        curb.face("Curb concrete",(*x,floor_x),(*y,floor_y),(*x,pavement(x)))
                    else:
                        curb.face("Curb concrete",(*x,floor_x),(*y,pavement(y)),(*y,floor_y))
                else:
                    curb.face("Curb concrete",(*x,floor_x),(*y,floor_y),(*y,pavement(y)),(*x,pavement(x)))
        walks.append(walk)
    walk_union = union_all(walks)
    for u in cuts:
        mat = band(u-.76,u+.76,2.63,3.19)
        surface(e,curb,mat,"Tactile",lambda p:pavement(p)+.012,True)
        for i in range(9):
            for j in range(3):
                q = point(u-.64+i*.16,2.72+j*.18)
                h = pavement(q)+.013
                detail.prism("Tactile",disk(q,.031,6),h,h+.018)
    for u in (-244,-205,-165,-121,-78,-55,-36,-28,-13):
        drain = band(u-.31,u+.31,2.04,2.27).intersection(road)
        surface(e,detail,drain,"Drain",lambda p:e.ground(p)+ROAD+.016,True)
        for i in range(5):
            shape = band(u-.24+i*.11,u-.215+i*.11,2.046,2.264).intersection(road)
            surface(e,detail,shape,"Gutter",lambda p:e.ground(p)+ROAD+.019,True)

    # The connector starts exactly on the uphill edge of the sidewalk. Its
    # last 4.8 m of sill spans the door opening, beyond the clear turn.
    a,b = -6.35,-3.85
    turn = 132.30
    footway = Polygon([point(a,5),point(b,5),at(b,turn),at(a,turn)])
    pad = box_uv(at,a,-2.30,127.50,turn)

    def foot_height(p):
        u,v = uv(e.area,p)
        mouth = center(u)-5
        h = pavement(point(u,5))
        t = min(1,max(0,(v-turn)/(mouth-turn)))
        return 8.46+(h-8.46)*t

    surface(e,approach,footway,"Stone paving",foot_height,True)
    surface(e,approach,pad,"Paving light",lambda _:8.46)
    # A narrow recessed sill backing closes centimetre quantization gaps
    # between the two independent export origins without overlapping tops.
    surface(e,approach,box_uv(at,-2.34,-2.26,127.50,turn),"Curb concrete",lambda _:8.451)
    surface(e,arrivals,box_uv(at,-2.73,-2.39,127.58,132.22),"Tactile",lambda _:8.469)
    for v in (134,136.7,139.4,142.1,144.8,147.5):
        joint = box_uv(at,a+.05,b-.05,v,v+.026).intersection(footway)
        surface(e,scoring,joint,"Joint",lambda p:foot_height(p)+.005,True)
    # Two exposed side faces; no uprights or obstructions in the walk.
    for u,v0 in ((a,127.5),(b,132.3)):
        top_v = center(u)-5
        end = top_v
        n = ceil((end-v0)/.75)
        for i in range(n):
            v,w = v0+(end-v0)*i/n,v0+(end-v0)*(i+1)/n
            p,q = at(u,v),at(u,w)
            ring = [(*p,e.ground(p)-.025),(*q,e.ground(q)-.025),
                    (*q,foot_height(q)),(*p,foot_height(p))]
            approach.face("Curb concrete",*(ring if u==a else ring[::-1]))
    for part in (stone,curb,detail,approach,arrivals,scoring):
        part.finish()

    assert footway.intersection(walk_union).area < 1e-7
    assert all(walk_union.covers(Point(at(u,151.5))) for u in (-10.6,-18.1))
    assert footway.distance(ramp)>1 and walk_union.intersection(ramp).area<1e-6
    assert all(abs(pavement(at(u,151.5))-e.ground(at(u,151.5))-WALK)<1e-7
               for u in (-10.6,-18.1))
    assert abs(foot_height(at(-4.9,turn))-8.46)<1e-7
    for label,u,v,z in [
        ("stair toe A",-10.6,151.5,WALK),("stair toe B",-18.1,151.5,WALK),
        ("stop position",*uv(e.area,e.node("n2694731971")),ROAD),
        ("cinema sidewalk",a,center(a)-5,WALK),("cinema sidewalk",b,center(b)-5,WALK),
    ]:
        print("JOIN",label,round(u,4),round(v,4),round(e.ground(at(u,v))+z,4))
    print("Cinema sill span u=-2.30, v=127.50–132.30, z=8.46; ramp clearance",round(footway.distance(ramp),2))
    return walk_union, footway.union(pad), pavement, center


def arrival_edges(e, at, pavement, center, road, retained, lots):
    median = Part(3, "Raised arrival median | continuous concrete walk")
    parking = Part(2, "Parking-side walk | yellow curb and flush breaks")
    crossings = Part(3, "Flush parking and boarding links")
    paint = Part(3, "Mid Arrival links | crossing paint, joints and tactile")
    cuts = [uv(e.area,e.node(key))[0] for key in STOPS]
    throat_shapes = [box_uv(at,*throat) for throat in PARKING_THROATS]
    grade = lambda p: e.ground(p)+ROAD
    near_road = road.union(retained)
    raised = []

    def raised_band(part, lo, hi, knots, ramps, edge_color, occupied):
        def height(p):
            u,_ = uv(e.area,p)
            run = min(max(abs(u-k)-half,0) for k,half in ramps)
            return grade(p)+KERB*min(1,run/1.35)

        pieces = []
        for a,b in zip(knots,knots[1:]):
            patch = Polygon([at(a,lo(a)),at(b,lo(b)),at(b,hi(b)),at(a,hi(a))])
            patch = patch.difference(occupied)
            surface(e,part,patch,"Stone paving",height,True)
            pieces.append(patch)
        plan = union_all(pieces)
        # Split the reveal where it crosses terrain triangles or a ramp break.
        x0,y0 = e.local((e.area["terrainBounds"][0],e.area["terrainBounds"][3]))
        for region in polygons(plan):
            for ring in (region.exterior,*region.interiors):
                for p,q in zip(ring.coords,list(ring.coords)[1:]):
                    stops = {0,1}
                    for axis in (lambda pt:pt[0]-x0,lambda pt:pt[1]-y0,
                                 lambda pt:pt[0]-x0-pt[1]+y0,uv_axis):
                        start,end = axis(p),axis(q)
                        if abs(end-start)<1e-8:
                            continue
                        # The last axis uses the model's longitudinal knots.
                        if axis is uv_axis:
                            breaks = knots
                        else:
                            low,high = sorted((start,end))
                            breaks = range(5*(floor(low/5)+1),ceil(high),5)
                        stops.update(t for k in breaks if 0<(t:=(k-start)/(end-start))<1)
                    stations_on_edge = sorted(stops)
                    for a,b in zip(stations_on_edge,stations_on_edge[1:]):
                        x,y = blend(p,q,a),blend(p,q,b)
                        base_x,base_y = (*x,grade(x)),(*y,grade(y))
                        top_x,top_y = (*x,height(x)),(*y,height(y))
                        color = edge_color(x,y)
                        part.face(color,base_x,base_y,top_y)
                        part.face(color,base_x,top_y,top_x)
        raised.append(plan)
        return plan,height

    def uv_axis(p):
        return uv(e.area,p)[0]

    def stations(start,end,ramps,extra=()):
        return sorted({start,end,*[u for u in extra if start<u<end],
                       *[u+d for u,h in ramps for d in (-h-1.35,-h,h,h+1.35)
                         if start<u+d<end]})

    ramps = [(u,1.2) for u in cuts]+[(-64,0),(3,0)]
    along = stations(-64,3,ramps,(-50.92,-18.2,-10.72,-8.08))
    outer = lambda u: min(center(u)+5.25,161.55-.0286*(u-22.99)-2.7)
    median_reservation = road.union(line_buffer(e.way("w263956805")[:4],2.7))
    island,island_height = raised_band(median,lambda u:center(u)+2.65,outer,
                                       along,ramps,lambda *_:"Curb concrete",median_reservation)

    front = lambda u:168.01+(168.51-168.01)*(u+61.56)/(36.35+61.56)
    ramps = [(u,1.2) for u in cuts]+[(a+(b-a)/2,(b-a)/2)
             for a,b,_,_ in PARKING_THROATS[:3]]+[(-61,0),(35,0)]
    apron,apron_height = raised_band(parking,lambda u:front(u)-1.7,front,
                                    stations(-61,35,ramps),ramps,
                                    lambda *_:"Traffic yellow",road)
    # Yellow parking curb continues on the western lot's bank-facing edge.
    west_edge = lambda u:156.31+(156.79-156.31)*(u+184.83)/(184.83-74.23)
    ramps = [(-184,0),(-75,0)]
    west_curb,west_height = raised_band(parking,west_edge,lambda u:west_edge(u)+.18,
                                       stations(-184,-75,ramps),ramps,
                                       lambda *_:"Traffic yellow",road)
    surface(e,paint,west_curb,"Worn yellow",lambda p:west_height(p)+.004,True)

    built = union_all([near_road,*lots,*raised,*throat_shapes])
    # The tile narrows to 4 m beside the 5.4 m reservation. Close the
    # exposed shoulder up to the median's face, then return the paving
    # at the nose into the joining parking aisle.
    shoulder_knots = (-10.72,-8.08,3,8.91,11)
    toe = [(u,center(u)+1.75) for u in shoulder_knots]
    back = [(u,center(u)+2.72) for u in shoulder_knots[:3]]+[(3,161.5),(11,161.5)]
    shoulder = Polygon([at(*p) for p in toe+back[::-1]]).difference(built)
    surface(e,crossings,shoulder,"Asphalt",grade,True)
    for u in cuts:
        a,b = u-1.2,u+1.2
        start = lambda t:center(t)-2.3
        bank = [at(t,start(t)) for t in sorted({a,b,*[k for k in (-18.2,-10.72,-8.08)
                                                       if a<k<b]})]
        link = Polygon([*bank,at(b,front(b)),at(a,front(a))])
        gap = link.difference(built)
        # Fill the flat gap from the cut to the refuge at road grade. Keep
        # concrete beyond the aisle for the pedestrian landing.
        lane = Polygon([*bank,at(b,outer(b)),at(a,outer(a))])
        lane_gap = gap.intersection(lane).difference(shoulder)
        surface(e,crossings,lane_gap,"Asphalt",grade,True)
        surface(e,crossings,gap.difference(lane.union(shoulder)),"Stone paving",grade,True)
        # Asphalt markings stop at each refuge and at the two upper walks.
        crossing_asphalt = union_all([near_road,lane_gap,shoulder]).difference(union_all(raised))
        for j in range(5):
            x = a+.10+j*.46
            zebra = box_uv(at,x,x+.27,150,169).intersection(link).intersection(crossing_asphalt)
            surface(e,paint,zebra,"Road white",lambda p:grade(p)+.017,True)
        for shape,height,edge in ((island,island_height,outer),(apron,apron_height,front)):
            assert shape.intersection(link).area>.2
            for t in (a,u,b):
                assert abs(pavement(at(t,start(t)))-grade(at(t,start(t))))<1e-8
                assert abs(height(at(t,front(t)))-grade(at(t,front(t))))<1e-8
            m,n = a+.12,b-.12
            mat = shape.intersection(Polygon([at(m,edge(m)-1.18),at(n,edge(n)-1.18),
                                              at(n,edge(n)-.78),at(m,edge(m)-.78)]))
            surface(e,paint,mat,"Tactile",lambda p:height(p)+.01,True)
        print("FLUSH LINK",round(u,3),"clear m",2.4,"length m",round(front(u)-start(u),2))
    for part in (median,parking,crossings,paint):
        part.finish()
    return union_all(raised)


def street_furniture(e, at, pavement, center, roads):
    posts = Part(5, "Mid Street fittings | slim lamp standards and mapped stop poles")
    detail = Part(5, "Near Stops and street fittings | blank plates, bands and lamp heads")
    for i,key in enumerate(STOPS):
        p = e.node(key)
        u,v = uv(e.area,p)
        # Align the poles to the back edge even when a mapped point is near its center.
        q = at(u,min(v,center(u)-4.55))
        h = pavement(q)
        posts.prism("Post",disk(q,.036,8),h-.04,h+2.88)
        heading = unit(at(u,v),at(u+1,v))
        posts.prism("Post",rect(q,heading,-.155,.155,-.032,.032),h+2.36,h+2.83)
        detail.prism("Reflector",rect(q,heading,-.127,.127,.032,.043),h+2.40,h+2.79)
        detail.prism("Boarding blue",rect(q,heading,-.126,.126,.042,.054),h+2.67,h+2.78)
        print("STOP",key,"pole shift m",round(dist(p,q),3),"platform m",round(h,3))
    for u,v,tall,twin in [(-238,159.8,5.8,False),(-183,155.7,6.5,False),
                           (-138,175.1,6.9,True),(-104,175.3,6.4,True),
                           (-77,175.0,6.6,True),(-57,158.8,6.6,False),
                           (-37,159.0,6.2,False),(-2,159.3,5.9,False),
                           (12,164.4,7,True),(39,184,6.7,True),(38,201,6.9,True)]:
        q = at(u,v)
        if roads.distance(Point(q))<.42:
            continue
        h = e.ground(q)+(ROAD if (u,v) in [(-138,175.1),(-104,175.3),(-77,175.0)] else .05)
        posts.prism("Post",disk(q,.066,8),h-.07,h+tall)
        detail.prism("Curb concrete",disk(q,.16,8),h-.10,h+.15)
        heading = unit(q,at(u,v+1))
        bar(posts,"Post",shift(q,heading,-.54),shift(q,heading,.54) if twin else q,
            .075,h+tall-.13,h+tall-.058)
        for sign in ((-1,1) if twin else (-1,)):
            tip = shift(q,heading,.54*sign)
            lamp = rect(tip,heading,-.20,.20,-.105,.105)
            detail.prism("Post",lamp,h+tall-.065,h+tall+.026)
            detail.prism("Reflector",rect(tip,heading,-.16,.16,-.083,.083),h+tall-.078,h+tall-.065)
    posts.finish()
    detail.finish()


def vehicles(e, spaces):
    body = Part(6, "Mid Parked vehicles | compact, hatchback and crossover profiles")
    trim = Part(6, "Near Parked vehicles | hubs, lamps, bumpers and mirrors")
    palettes = ("Pale car","Grey car","Dark car","Blue car","Red car","Pale car")
    clearance = []
    for i,(center,forward,envelope) in enumerate(spaces):
        side = left(forward)
        material = palettes[i%len(palettes)]
        scale = (1,.93,.99,1.02)[i%4]
        tall = (1.42,1.47,1.64,1.51)[i%4]
        length, width = 2.00*scale,.84
        radius = .29 if i%4!=2 else .32

        def xy(a,b):
            return shift(shift(center,forward,a),side,b)

        def z(position):
            return e.ground(position)+ROAD

        def at(a,b,h):
            p = xy(a,b)
            return (*p,z(p)+h)

        def beveled(back,front,w,bevel,h):
            return [at(x,y,h) for x,y in [(back,-w+bevel),(back+bevel,-w),
                    (front-bevel,-w),(front,-w+bevel),(front,w-bevel),
                    (front-bevel,w),(back+bevel,w),(back,w-bevel)]]

        frames = [
            beveled(-length+.09,length-.07,width-.04,.16,.27),
            beveled(-length,length,width,.22,.65),
            beveled(-length+.1,length-.18,width-.04,.23,.86),
            beveled(-1.29*scale,.70*scale,.70,.20,1.04),
            beveled((-1.18 if i%4==2 else -.97)*scale,.42,.59,.16,tall),
        ]
        body.face("Rubber",*frames[0][::-1])
        for j,(lo,hi) in enumerate(zip(frames,frames[1:])):
            for k in range(len(lo)):
                material_at_face = "Vehicle glass" if j==3 else material
                body.face(material_at_face,lo[k-1],lo[k],hi[k],hi[k-1])
        body.face(material,*frames[-1])

        for axle in (-1.26*scale,1.22*scale):
            for sign in (-1,1):
                wheel_y = sign*.735

                ground = z(xy(axle,wheel_y))

                def wheel_ring(y,r,lift=0):
                    ring = []
                    for j in range(12):
                        angle = pi/2+tau*j/12
                        p = xy(axle+cos(angle)*r,y)
                        ring.append((*p,ground+lift+radius+sin(angle)*r))
                    return ring

                inner_y,outer_y = wheel_y-sign*.099,wheel_y+sign*.099
                inner,outer = wheel_ring(inner_y,radius),wheel_ring(outer_y,radius)
                # Sample the tread quads against the parking finish before
                # seating each hub and tread together on the highest contact.
                underside = [
                    blend(blend(inner[j],inner[j+1],t),blend(outer[j],outer[j+1],t),width)
                    for j in range(5,8) for t in (0,.25,.5,.75,1) for width in (0,.5,1)
                ]
                lift = max(z(p[:2])-p[2] for p in underside)
                inner,outer = wheel_ring(inner_y,radius,lift),wheel_ring(outer_y,radius,lift)
                for j in range(len(inner)):
                    ring = (inner[j-1],inner[j],outer[j],outer[j-1])
                    body.face("Rubber",*(ring if sign>0 else ring[::-1]))
                body.face("Rubber",*(outer[::-1] if sign>0 else outer))
                body.face("Rubber",*(inner if sign>0 else inner[::-1]))
                hub = wheel_ring(wheel_y+sign*.105,radius*.58,lift)
                trim.face("Alloy",*(hub[::-1] if sign>0 else hub))
                assert all(envelope.covers(Point(p[:2])) for p in underside)
                clearance.append(min(p[2]+lift-z(p[:2]) for p in underside))
        for sign in (-1,1):
            front = shift(center,forward,length-.065)
            rear = shift(center,forward,-length+.045)
            for q,paint,h in [(front,"Reflector",.66),(rear,"Tail light",.72)]:
                p = shift(q,side,.58*sign)
                trim.prism(paint,rect(p,forward,-.062,.062,-.139,.139),z(p)+h,z(p)+h+.085)
            mirror = xy(.49,.88*sign)
            trim.prism(material,rect(mirror,forward,-.09,.09,-.043,.043),z(mirror)+1.085,z(mirror)+1.16)
        for end in (-length+.02,length-.02):
            p = xy(end,0)
            trim.prism("Rubber",rect(p,forward,-.045,.045,-.52,.52),z(p)+.407,z(p)+.470)
    body.finish()
    trim.finish()
    assert clearance and max(map(abs,clearance))<1e-8
    print("Parking",len(spaces),"cars,",len(clearance),"treads contact the sampled pavement")


def plants(e, at, exclusion, lots):
    silhouettes = Part(7, "Setback shade trees | principal crowns")
    recesses = Part(7, "Mid Setback trees and hedges | branches and foliage masses")
    foliage = Part(7, "Near Setback planting | foliage clusters")
    rng = Random(1578)

    def cloud(part, p, z, r, depth, material, n):
        phase = rng.random()*tau
        angles = [phase+i*tau/n for i in range(n)]
        low = [(*shift(p,(cos(a),sin(a)),r*rng.uniform(.76,.97)),z-depth*.22) for a in angles]
        high = [(*shift(p,(cos(a+.12),sin(a+.12)),r*rng.uniform(.54,.79)),z+depth*.38) for a in angles]
        bottom = (*p,z-depth*.62)
        top = (*shift(p,(.24,-.14),r),z+depth*.67)
        for i in range(n):
            part.face("Shade",bottom,low[i],low[i-1])
            part.face(material,low[i-1],low[i],high[i])
            part.face(material,low[i-1],high[i],high[i-1])
            part.face("Moss" if i%3==0 else material,high[i-1],high[i],top)

    # Broad shade follows the lot perimeter. Smaller upright crowns and clear
    # gaps mark the ends of the groups, leaving the stop frontage open.
    for u,v,h,r,count,form in [
        (-236,169,6.9,3.3,4,1),(-220,166,7.8,3.65,4,1),
        (-137,180,6.5,3.1,5,.82),(-127,181.5,6.0,2.86,4,.90),
        (-117.5,181.7,7.1,3.4,5,.72),(-112,181,8.0,3.85,5,1),
        (-104.5,181.5,5.9,2.68,4,.79),(-98,182.1,5.5,2.0,3,1.16),
        (-65,189,7.2,3.5,4,.74),(0,210.3,5.9,2.8,4,.82),
        (7,211,5.4,2.32,4,.84),(46,189,7.6,3.5,4,.91),
    ]:
        p = at(u,v)
        if exclusion.distance(Point(p))<.65 or any(lot.covers(Point(p)) for lot in lots):
            continue
        z = e.ground(p)
        silhouettes.prism("Bark",disk(p,.125+r*.022,7),z-.09,z+h-.74)
        cloud(silhouettes,p,z+h,r*.77,r*.84*form,"Leaf",9)
        for i in range(count):
            angle = i*tau/count+u
            direction = cos(angle),sin(angle)
            q = shift(p,direction,r*rng.uniform(.47,.65))
            top = z+h+rng.uniform(-.95,.12)
            radius = r*rng.uniform(.48,.64)
            # The branch joints are deep inside the crown silhouette.
            ring_a,ring_b = disk(p,.052,5),disk(q,.035,5)
            for k in range(5):
                recesses.face("Bough",(*ring_a[k-1],z+h-2.2),(*ring_a[k],z+h-2.2),
                              (*ring_b[k],top),(*ring_b[k-1],top))
            cloud(recesses,q,top,radius,radius*form,"Mango" if i%3 else "Frond",8)
            for j in range(3):
                k = shift(q,(cos(j*2.4),sin(j*2.4)),radius*.64)
                cloud(foliage,k,top+rng.uniform(-.6,.3),radius*.43,radius*.62,"Frond",6)
    for u,v in [(-62.6,158.2),(-61.7,158.5),(-60.9,158.6),(-60,158.7),
                (-59.2,158.9),(-58.4,159.1),(-57.5,159.15),(-56.8,159.4)]:
        p = at(u,v)
        if exclusion.distance(Point(p))<.55:
            continue
        z = e.ground(p)
        cloud(recesses,p,z+.78,.59,.55,"Frond",7)
        cloud(foliage,shift(p,(.1,.15)),z+1.02,.38,.48,"Leaf",6)
    for part in (silhouettes,recesses,foliage):
        part.finish()


def model(e):
    def at(u,v):
        return e.local(absolute(u,v))

    lines = {key:e.way(key) for key in ROADS}
    lots = [Polygon(e.way(key)) for key in PARKING]
    retained = tile_road_plan(e.way("w263956805")[:5])
    road = road_model(e,at,lines,retained)
    walk,cinema,pavement,center = frontage(e,at,lines,road)
    raised = arrival_edges(e,at,pavement,center,road,retained,lots)
    cars = parking_model(e,at,road,lots,raised)
    street_furniture(e,at,pavement,center,road)
    vehicles(e,cars)
    plants(e,at,union_all([walk,cinema,road,raised]),lots)
    scene = e.kit.bpy.context.scene
    e.kit.CREDIT += " "+ART+"."
    scene["Credit"] = e.kit.CREDIT
    scene["Survey"] = ("Roads and parking at fitted grade +0.38 m. Rear of the approach walk at +0.60 m, "
                       "with 2.4 m flush boarding links. Cinema sill 8.46 m absolute. "
                       "Curb runs, parking layout and individual crown locations are visual estimates.")
    for label,u,v,offset in [("median upstream",-49,153.2,2.07),("boarding from parking",-20,169.8,2.07),
                              ("parking shade",-111,169.2,2.07),("arrival overview",-33,185,26)]:
        print("CAMERA",label,*(round(k,3) for k in (*absolute(u,v),e.ground(at(u,v))+offset)))
    endpoints = {
        "w85687021": ("w1223807381","w1280703670"),
        "w85687175": ("w620717639","w85687021"),
        "w620717638": ("w263956805","w1307971691"),
        "w620717639": ("w85687175","w85687021"),
        "w1113407522": ("w85687175","w1113407523"),
        "w1113428801": ("w620717639","w263956805"),
        "w1223807381": ("w85687021","w263956805"),
        "w1307971691": ("w620717638","w620717639"),
    }
    for key,targets in endpoints.items():
        for p,target in zip((lines[key][0],lines[key][-1]),targets):
            shape = Polygon(e.way(target)) if target in PARKING else LineString(e.way(target))
            assert shape.distance(Point(p))<.001 and road.distance(Point(p))<.001
    print("All 16 road endpoints meet a mapped way or terminate in mapped parking")
    neighbor = LineString(e.way("w263956805")[:4])
    for key in ("w1223807381","w1113428801","w620717638"):
        end = min((lines[key][0],lines[key][-1]),key=lambda p:neighbor.distance(Point(p)))
        assert neighbor.distance(Point(end))<.001
        print("ROAD JOIN",key,"w263956805",round(e.ground(end)+ROAD,4))


if __name__ == "__main__":
    cinta_host.check()
    plan = json.loads(Path(__file__).with_name("miraloma.plan.json").read_text())
    plan["regions"][NAME].setdefault("feature", "w1223807381")
    cinta_host.build(NAME,plan,model,PAINT,COLLECTIONS)
