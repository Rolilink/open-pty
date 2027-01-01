# SPDX-License-Identifier: GPL-3.0-or-later
"""Cocolí service buildings, Z3 #1583. Blender 5.3.1, metres.

Original Open PTY artwork © Rolando Perez, CC BY 4.0.
Plan © OpenStreetMap contributors, ODbL 1.0. Exact footprint revisions
and service-way widths live in the pinned cocoli.plan.json.
Public display grade uses the project-processed Copernicus WorldDEM-30.
Approved frames, in order: Commons 169919238 and 169919323, Cocolí norte
0–1 and Cocolí oeste 0–1. Factual visual observations only.

Quick pass. Blue folded roofs, light wall finishes, utility louvers and
grouped shutters are local patterns. Family matching, roof profiles,
foundations, and door positions are estimates. No access or use implied.
2027-01-01: second pass on service returns, thresholds and folded metalwork.
"""
import json
from math import ceil, dist
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import nearest_points

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cinta_host import build, kit
from cocoli_site import X, Z, civil, deck, plaza, world

NAME = "cocolitaller"
PLAN = json.loads((HERE / "cocoli.plan.json").read_text())
CREDIT = (
    "Open PTY / Rolando Perez, CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. "
    "Footprints © OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. "
    "Grade: modified Copernicus WorldDEM-30, DLR, Airbus Defence and Space, EU and ESA."
)
PAINT = {
    "Footing": ("Concrete", "aba99f"), "Precast": ("Concrete", "d0cfc3"),
    "Wall ivory": ("Paint", "eeebe0"), "Wall white": ("Paint", "e8edf0"),
    "Wall sand": ("Paint", "dbd6c5"), "Wall grey": ("Paint", "ccd5d1"),
    "Blue band": ("Paint", "326886"), "Base band": ("Paint", "9ea9a6"),
    "Cool reveal": ("Paint", "a9b5ba"), "Maintenance yellow": ("Paint", "d9a93d"),
    "Glazing": ("Glass", "345362"), "Clerestory glass": ("Glass", "819da6"),
    "Roof marine": ("Metal", "519fc1"), "Roof mist": ("Metal", "8ebaca"),
    "Roof slate": ("Metal", "658b9e"), "Roof zinc": ("Metal", "d3d8d6"),
    "Roof warm": ("Concrete", "bd6756"), "Roof membrane": ("Concrete", "9eaaa5"),
    "Fold": ("Metal", "accbd5"), "Edge white": ("Paint", "f6f4e8"),
    "Clay cap": ("Concrete", "dd8c74"),
    "Sill": ("Concrete", "bbc1c1"), "Apron": ("Concrete", "8f999c"),
    "Shadow": ("Paint", "475860"), "Louvre": ("Metal", "84979e"),
    "Enamel": ("Metal", "336789"), "Roller": ("Metal", "838889"),
    "Pale door": ("Metal", "a7b9bd"), "Dark glass": ("Glass", "1c333e"),
    "Galvanized": ("Metal", "c3ccd0"), "Shutter": ("Metal", "626d73"),
    "Steel": ("Metal", "3b525d"), "Door blue": ("Metal", "476a7d"),
}
FAMILIES = (
    "Equipment shelters", "Utility sheds", "Low switchgear houses",
    "Hipped service offices", "Clerestory workshops", "Long maintenance halls",
    "Stepped service block",
)


def mix(a, b, t):
    return tuple(x + (y-x)*t for x, y in zip(a, b))


def ring(poly):
    return list(orient(poly).exterior.coords)[:-1]


def panel(part, color, point, left, right, low, high, depth, thickness):
    part.prism(color, [point(left, depth), point(right, depth),
                       point(right, depth+thickness), point(left, depth+thickness)], low, high)


def jamb_frame(part, at, left, right, low, high, width, depth):
    """Folded bevel from the outside of the frame down to the infill."""
    outer = [(left,low),(right,low),(right,high),(left,high)]
    inner = [(left+width,low+width),(right-width,low+width),
             (right-width,high-width),(left+width,high-width)]
    for i in range(4):
        j = (i+1)%4
        part.face("Galvanized",at(*outer[i],depth-.063),at(*outer[j],depth-.063),
                  at(*inner[j],depth),at(*inner[i],depth))


def family(key, poly, lengths):
    if len(lengths) > 4:
        return 7
    if max(lengths) > 35:
        return 6
    if poly.area > 250:
        return 5 if max(lengths) >= 27 else 4
    if poly.area <= 49:
        return 1
    if key in {"w818916826", "w818916840", "w818916841", "w1008242866",
               "w818916825", "w818916827", "w818916836", "w818916838", "w818916839"}:
        return 3
    if poly.area > 115:
        return 4
    return 2


def front_edge(rim, roads, other_buildings):
    """Prefer a clear edge whose outward normal points toward a plan way."""
    choices = []
    for i, (a, b) in kit.edges(rim):
        width = dist(a, b)
        mid = Point(mix(a, b, .5))
        nx, ny = (b[1]-a[1])/width, (a[0]-b[0])/width
        obstructed = any(mid.distance(poly) < 1.25 for poly in other_buildings)
        for key, line, half_width in roads:
            target = nearest_points(mid, line)[1]
            dx, dy = target.x-mid.x, target.y-mid.y
            distance = max(.01, mid.distance(target))
            facing = (dx*nx + dy*ny)/distance
            score = max(0, distance-half_width) + 28*(1-facing) - .18*width
            choices.append((score+100*obstructed, i, key))
    _, edge, way = min(choices)
    return edge, way


def aperture_layout(kind, width, height, side, seed):
    """Distance along the wall, lower/upper elevations and infill type."""
    if width < 2:
        return []
    front = side == 0
    if kind == 1:
        # Separate the low intake from the high exhaust. Both ends of
        # the little lockside boxes can be seen along the approach.
        if front or (side == 3 and width >= 5):
            pair = [(width*.43, min(1.82, width*.45), .10, height-.32, "cabinet")]
            if width >= 4:
                pair.append((width*.8, min(1.24, width*.22), height*.48, height-.38, "vent"))
            return pair
        return [(width*.55, min(1.65,width*.45), .36, .93, "vent")] if width >= 4 else []
    if front and kind in (5, 6, 7):
        # Keep a personnel entrance between banks of vehicle openings.
        count = max(2, int(width / (6.6 if seed%2 else 5.8)))
        pitch = width/count
        result = []
        for i in range(count):
            center = pitch*(i+.5)
            if count >= 4 and i == count//2:
                result.extend([(center-1.05, 1.25, .14, 2.57, "door"),
                               (center+.92, 1.35, .92, 2.57, "window")])
            else:
                top = height*(.76 if kind == 6 else .80)
                result.extend([(center-.52, min(3.55,pitch*.59), .065, top, "shutter"),
                               (center+pitch*.344, .72, .28, top, "sidelight")])
        return result
    if kind == 6 and side == 2:
        return [(width*.20, 1.96, 1.54, 2.67, "vent"),
                (width*.46, 2.76, .075, 3.48, "shutter"),
                (width*.68, 1.21, .14, 2.48, "door"),
                (width*.85, 1.39, 2.40, 3.44, "vent")]
    if front:
        if kind == 3 and width > 9:
            return [(width*.23, 2.85, .065, 2.85, "shutter"),
                    (width*.54, 1.18, .14, 2.28, "door"),
                    (width*.80, 1.86, 1.32, 2.48, "vent")]
        count = min(4, int(width / 3.4))
        bays = [(width*.23, 1.38 if kind == 4 else 1.12, .15, 2.35, "door")]
        pitch = width*.5/count
        for i in range(count):
            center = width*.43+pitch*(i+.5)
            bays.append((center, min(1.74, pitch*.77), 1.02 if kind == 4 else 1.32,
                         min(2.53,height-.44), "window" if kind == 4 else "vent"))
        if seed%3 == 0:
            return [(width-x,*rest) for x,*rest in reversed(bays)]
        return bays
    spacing = 5.8 if side == 2 else 4.7
    count = max(1, min(6, int(width / spacing)))
    pitch = width/count
    bays = []
    for i in range(count):
        center = pitch*(i+.5)
        if side == 1 and kind in (3,5,7) and i == seed%count:
            bays.append((center, 1.10, .13, 2.28, "door"))
        elif kind == 4 or (kind == 5 and side != 2):
            sill = 1.12 if kind == 4 else height*.49
            bays.append((center, min(1.84,pitch*.52), sill, sill+1.24, "window"))
        else:
            sill = height*(.32 if kind == 2 and side == 2 else .58)
            bays.append((center, min(1.52,pitch*.48), sill, sill+min(1.1,height*.24), "vent"))
    return bays


def facade(shell, mid, near, a, b, base, rise, color, openings, door_finish, eave, seed):
    length = dist(a, b)
    # Positive depth is toward the interior on every CCW wall edge.
    nx, ny = (a[1]-b[1])/length, (b[0]-a[0])/length

    def point(along, depth):
        x, y = mix(a, b, along/length)
        return x+nx*depth, y+ny*depth

    def corner(along, height, depth=0):
        return (*point(along, depth), base+height)

    def face(l, r, lo, hi, finish=color):
        if r-l > .001 and hi-lo > .001:
            shell.face(finish, corner(l,lo), corner(r,lo), corner(r,hi), corner(l,hi))

    def wall(l, r, sill, top):
        if sill == 0:
            face(l,r,0,min(.24,top),"Apron" if top < .24 else "Base band")
        face(l,r,max(sill,.24),top)

    def shelter(l, r, high, depth, loading):
        # Boxed head behind the wall line, even on a tight frontage.
        lip = min(.11 if loading else .16, depth*.34)
        reach = .92*eave
        fascia = "Galvanized" if loading else "Enamel"
        panel(mid,"Shadow",point,l,r,base+high-.135,base+high,lip,depth-lip)
        panel(mid,fascia,point,l,r,base+high-.11,base+high,lip-.05,.05)
        if reach < .05:
            return
        panel(mid,fascia,point,l-.14,r+.14,base+high+.02,base+high+.095,-reach,reach)
        if not loading and eave > .075:
            # A pair of triangular gussets under the overhang.
            for x in (l-.075,r+.075):
                cheeks = [(corner(t,high-.24,-.062),corner(t,high+.02,-reach*.92),
                           corner(t,high+.02,-.062)) for t in (x-.023,x+.023)]
                near.face("Steel",*cheeks[0])
                near.face("Steel",*reversed(cheeks[1]))
                near.face("Steel",cheeks[0][0],cheeks[1][0],cheeks[1][1],cheeks[0][1])

    def threshold(l, r, low, depth, use):
        # Form the entire step or shallow vehicle bevel inside the cut.
        if use == "door":
            profile = [(0,.075),(.29,.075),(.29,low),(depth,low)]
        elif use == "shutter":
            profile = [(0,.028),(.24,low),(depth,low)]
        else:
            profile = [(0,low),(depth,low)]
        for i,((d,z),(dd,zz)) in enumerate(zip(profile,profile[1:])):
            shell.face("Sill" if i == 0 else "Apron",corner(l,z,d),corner(r,z,d),
                       corner(r,zz,dd),corner(l,zz,dd))
        return profile[0][1]

    # Share the lintel and plinth across a run of high vents or windows.
    lintel = max((item[3] for item in openings), default=rise)
    sill = min((item[2] for item in openings), default=.24)
    face(0,length,lintel,rise)
    if sill >= .24:
        face(0,length,0,.24,"Base band")
        face(0,length,.24,sill)
    else:
        sill = 0.
    if openings and eave > .09:
        # Drip edge below the fascia and a downpipe on a clear end pier.
        panel(mid,"Blue band" if seed%3 else "Galvanized",point,.04,length-.04,
              base+rise-.215,base+rise-.12,-.058,.058)
        if length > 6 and openings[0][0]-openings[0][1]/2 > .58:
            panel(near,"Louvre",point,.24,.335,base,base+rise-.215,-.083,.083)
            for h in (.38,rise-.52):
                panel(near,"Galvanized",point,.221,.354,base+h,base+h+.068,-.093,.093)
        if length > 12 and sill > 0:
            # Shallow concrete piers between groups of high openings.
            for i in range(1,len(openings),2):
                x = (openings[i-1][0]+openings[i][0])/2
                panel(mid,"Precast",point,x-.135,x+.135,base,base+rise-.215,-.09,.09)
    previous = 0.
    for center, width, low, high, use in openings:
        l, r = center-width/2, center+width/2
        assert previous <= l < r <= length and 0 < low < high < rise
        wall(previous,l,sill,lintel)
        depth = {"cabinet":.34, "door":.78, "shutter":.53,
                 "sidelight":.29, "window":.23, "vent":.215}[use]
        toe = threshold(l,r,low,depth,use)
        wall(l,r,sill,toe)
        face(l,r,high,lintel)
        o, p, q, s = (corner(l,toe),corner(r,toe),corner(r,high),corner(l,high))
        j, k, m, n = (corner(l,low,depth),corner(r,low,depth),
                      corner(r,high,depth),corner(l,high,depth))
        # Carry the returns down behind the treads to the outer toe.
        shell.face("Cool reveal",p,q,m,corner(r,toe,depth))
        shell.face("Cool reveal",s,o,corner(l,toe,depth),n)
        shell.face("Shadow",q,s,n,m)
        finish = {"cabinet": door_finish, "door": door_finish,
                  "shutter": "Roller" if seed%2 else "Shutter",
                  "window": "Glazing", "sidelight": "Dark glass", "vent": "Steel"}[use]
        shell.face(finish, j,k,m,n)
        frame = .045 if use in ("door","cabinet","shutter") else .068
        bottom, top = base+low, base+high
        jamb_frame(mid,corner,l,r,low,high,frame,depth)
        if use in ("door","cabinet","shutter"):
            shelter(l,r,high,depth,use=="shutter")
            # Recessed guides and pilasters. Keep the clear width at the toe.
            for x in (l+.048,r-.048):
                panel(mid,"Precast" if use == "door" else "Steel",point,
                      x-.048,x+.048,base+toe,top-.135,.045,.105)
            if eave > .075 and use != "shutter":
                for x in (l-.09,r+.09):
                    panel(mid,"Edge white",point,x-.084,x+.084,base,top+.02,-.062,.062)
        if use in ("shutter", "vent"):
            if use == "shutter":
                panel(near,"Steel",point,l+frame,r-frame,bottom+frame,bottom+.12,depth-.056,.056)
            elif eave > .08:
                panel(near,"Galvanized",point,l-.055,r+.055,bottom-.064,bottom,-.075,.075)
            step = .16 if use == "shutter" else .125
            levels = int((high-low-frame*2)/step)
            for i in range(1,levels+1):
                z = low+frame+i*(high-low-2*frame)/(levels+1)
                blade = "Steel" if use == "shutter" else "Louvre"
                throw = .023 if use == "shutter" else .095
                a1,b1 = (corner(x,z,depth) for x in (l+frame,r-frame))
                a2,b2 = (corner(x,z+.012,depth-throw) for x in (l+frame,r-frame))
                a3,b3 = (corner(x,z+.056,depth) for x in (l+frame,r-frame))
                near.face(blade,a1,b1,b2,a2)
                near.face(finish if use == "shutter" else "Galvanized",a2,b2,b3,a3)
        elif use in ("window","sidelight"):
            if use == "window":
                panel(near,"Galvanized",point,center-.024,center+.024,bottom+frame,top-frame,
                      depth-.055,.055)
            for frac in ((.26,.76) if use == "sidelight" else (.37,)):
                y = bottom+(top-bottom)*frac
                panel(near,"Galvanized",point,l+frame,r-frame,y,y+.038,depth-.058,.058)
        else:
            if use == "cabinet":
                panel(mid,"Steel",point,center-.025,center+.025,bottom+frame,top-frame,
                      depth-.041,.041)
                for x in (center-width*.22,center+width*.22):
                    for i in range(4):
                        h = top-.26-.065*i
                        panel(near,"Shadow",point,x-width*.13,x+width*.13,h,h+.032,depth-.03,.03)
            else:
                panel(near,"Steel",point,l+frame,r-frame,bottom+.05,bottom+.22,depth-.022,.022)
                if seed%2:
                    panel(near,"Dark glass",point,l+.20,r-.20,top-.85,top-.22,depth-.025,.025)
            y = min(bottom+.94,top-.17)
            x = center-.13 if use == "cabinet" else r-.19
            panel(near,"Galvanized",point,x-.07,x+.07,y,y+.045,depth-.075,.075)
        previous = r
    wall(previous,length,sill,lintel)


def roof_field(shell, near, color, a, b, k, j, inset):
    """Clip standing seams against the hips and the diagonal of a skew pitch."""
    shell.face(color,a,b,k)
    shell.face(color,a,k,j)
    if color == "Roof warm":
        return
    span = dist(a,b)
    count = round(span/.77)
    dx,dy = ((s-t)*.026/span for s,t in zip(b[:2],a[:2]))

    def fold(point):
        x,y,z = point
        return (x-dx,y-dy,z), (x,y,min(z+.037,j[2])), (x+dx,y+dy,z)

    for i in range(1,count):
        u = i/count
        start = mix(a,b,u)
        if u < inset:
            end = mix(a,j,u/inset)
        elif u > 1-inset:
            end = mix(b,k,(1-u)/inset)
        else:
            end = mix(j,k,(u-inset)/(1-2*inset))
        # On the far triangle the line bends just enough to keep bearing.
        run = [start]
        if u < 1-inset:
            diagonal = mix(a,k,u/(1-inset))
            t = (diagonal[2]-start[2])/(end[2]-start[2])
            if dist(diagonal,mix(start,end,t)) > .004 and dist(diagonal,end) > .08:
                run.append(diagonal)
        run.append(end)
        for p,q in zip(run,run[1:]):
            left,peak,right = fold(p)
            l,h,r = fold(q)
            near.face("Fold",left,peak,h,l)
            near.face("Roof slate",peak,right,r,h)


def hip(shell, mid, near, roof, eaves, elevation, rise, gable=False):
    """Closed-thickness eave with sloped faces and a true high ridge."""
    if dist(roof[0],roof[1]) < dist(roof[1],roof[2]):
        roof = roof[1:]+roof[:1]
    a,b,c,d = [(*pt,elevation) for pt in roof]
    left,right = mix(d,a,.5)[:2],mix(b,c,.5)[:2]
    inset = 0. if gable else min(.33, .46*dist(a,d)/dist(left,right))
    j,k = (*mix(left,right,inset),elevation+rise),(*mix(right,left,inset),elevation+rise)
    underside = [(x,y,elevation-.12) for x,y in roof]
    shell.face("Galvanized",*reversed(underside))
    for i,(p,q) in kit.edges([a,b,c,d]):
        shell.face("Galvanized",underside[i],underside[(i+1)%4],q,p)
    roof_field(shell,near,eaves,a,b,k,j,inset)
    roof_field(shell,near,eaves,c,d,j,k,inset)
    for before,p,q,after,tip in ((a,b,c,d,k),(c,d,a,b,j)):
        shell.face("Wall white" if gable else eaves,p,q,tip)
        if not gable:
            cap = "Clay cap" if eaves == "Roof warm" else "Edge white"
            for x,y,other in ((p,q,before),(q,p,after)):
                toe = mix(x,y,.16/dist(p,q))
                crest = (x[0],x[1],elevation+.053)
                # The raised fold tapers into the ridge at its original level.
                points = (crest,toe,tip) if x == p else (toe,crest,tip)
                mid.face(cap,*points)
                inner = mix(x,other,.17/dist(x,other))
                mid.face(cap,*((inner,crest,tip) if x == p else (crest,inner,tip)))
    return j,k


def rooftop(shell, mid, near, center, direction, length, width, bottom, height, cap, glass):
    """Roof plant or stepped raised monitor with short overhanging cap."""
    ex,ey = direction

    def pt(x,y):
        return center[0]+x*ex-y*ey, center[1]+x*ey+y*ex

    def rim(x,y):
        return [pt(-x,-y),pt(x,-y),pt(x,y),pt(-x,y)]

    l,w = length/2,width/2
    shell.prism("Blue band" if glass else "Precast",rim(l,w),bottom,bottom+height-.09)
    shell.prism(cap,rim(l+.085,w+.08),bottom+height-.09,bottom+height)
    bays = max(1, min(9, round(length/1.7)))
    for sign in (-1,1):
        for i in range(bays):
            a,b = -l+length*(i+.13)/bays, -l+length*(i+.87)/bays
            lo,hi = sorted((sign*w,sign*(w+.038)))
            mid.prism("Clerestory glass" if glass else "Steel",
                      [pt(a,lo),pt(b,lo),pt(b,hi),pt(a,hi)],
                      bottom+height*.51,bottom+height-.18)
            if not glass:
                for frac in (.57,.66,.75):
                    lo,hi = sorted((sign*(w+.038),sign*(w+.058)))
                    elev = bottom+height*frac
                    near.prism("Galvanized",[pt(a,lo),pt(b,lo),pt(b,hi),pt(a,hi)],
                               elev,elev+.025)
            else:
                lo,hi = sorted((sign*(w+.038),sign*(w+.06)))
                x = (a+b)/2
                near.prism("Galvanized",[pt(x-.025,lo),pt(x+.025,lo),
                                        pt(x+.025,hi),pt(x-.025,hi)],
                           bottom+height*.51,bottom+height-.18)


def build_building(env, key, poly, other, roads, stats):
    row = env.features[key]
    rim = ring(poly)
    lengths = [dist(a,b) for _,(a,b) in kit.edges(rim)]
    kind = family(key,poly,lengths)
    seed = int(key[1:])
    title = f"{key} v{row['v']} | {FAMILIES[kind-1]}"
    shell = env.Part(kind,title)
    mid = env.Part(kind,"Mid "+title)
    near = env.Part(kind,"Near "+title)

    def grade(p):
        x,z = X+p[0],Z-p[1]
        return plaza(*civil(x,z),env.ground(p))

    center = tuple(poly.centroid.coords[0])
    u,v = civil(X+center[0],Z-center[1])
    base = deck(u)
    samples = [grade(mix(a,b,j/ceil(dist(a,b)))) for _,(a,b) in kit.edges(rim)
               for j in range(ceil(dist(a,b)))]
    bottom = min(base,min(samples))-.68
    assert all(bottom < value for value in samples)
    stats["apron_edge"] = max(stats["apron_edge"],max(abs(y-base) for y in samples))
    stats["foundation"] = max(stats["foundation"],base-bottom)
    shell.prism("Footing",rim,bottom,base)
    rise = (0,2.35,2.85,3.52,3.75,4.65,5.1,4.35)[kind]+.07*(seed%5)
    roof_z = base+rise
    walls = ("Wall ivory","Wall white","Wall sand","Wall grey")
    wall = walls[seed%4] if kind <= 3 else walls[seed%2]
    door = ("Door blue","Pale door","Maintenance yellow","Enamel")[seed%4]
    front,way = front_edge(rim, roads,other)

    nearest_building = min(poly.distance(n) for n in other)
    nearest_road = min(poly.distance(line)-half for _,line,half in roads)
    eave = max(0.,min((0,.15,.24,.23,.43,.52,.46,.31)[kind],
                      .32*nearest_building,.45*nearest_road))
    roof_poly = poly.buffer(eave,join_style=2)
    # A miter at a skewed corner can extend beyond its normal offset.
    while eave > .001 and (
        any(roof_poly.distance(n)<.20 for n in other)
        or any(roof_poly.distance(l)<half+.06 for _,l,half in roads)
    ):
        eave *= .5
        roof_poly = poly.buffer(eave,join_style=2)
    if eave <= .001:
        eave = 0.
        roof_poly = poly
    for i,(a,b) in kit.edges(rim):
        apertures = aperture_layout(kind,lengths[i],rise,(i-front)%len(rim),seed)
        if any(Point(mix(a,b,.5)).distance(n)<.30 for n in other):
            apertures = []  # Shared party edges and close returns have no mock access.
        facade(shell,mid,near,a,b,base,rise,wall,apertures,door,eave,seed)
    roof_ring = ring(roof_poly)
    color = ("Roof marine","Roof mist","Roof slate","Roof zinc")[seed%4]
    if kind == 4 and v > 0 and u < -600:
        color = "Roof warm"
    if kind in (2,4,5,6):
        j,k = hip(shell,mid,near,roof_ring,color,roof_z,
                  (0,0,.57,0,1.28,1.62,1.27)[kind]+.05*(seed%4),
                  gable=kind in (2,6))
        if kind in (5,6):
            direction = tuple((b-a)/dist(j[:2],k[:2]) for a,b in zip(j[:2],k[:2]))
            rooftop(shell,mid,near,mix(j,k,.5)[:2],direction,
                    min(max(lengths)*.54,dist(j[:2],k[:2])*.91),min(lengths)*.15,
                    j[2]-.42,1.13,color,True)
    else:
        shell.prism("Roof membrane",roof_ring,roof_z-.13,roof_z+.11,"Roof membrane")
        inner = ring(roof_poly.buffer(-.11,join_style=2))
        inner = [min(inner,key=lambda q:dist(p,q)) for p in roof_ring]
        assert len(set(inner)) == len(roof_ring)
        lip = roof_z+(.22 if kind == 1 else .33)
        for i,(a,b) in kit.edges(roof_ring):
            c,d = inner[(i+1)%len(inner)],inner[i]
            shell.face("Galvanized",(*a,lip),(*b,lip),(*c,lip),(*d,lip))
            shell.face("Galvanized",(*a,roof_z+.11),(*b,roof_z+.11),(*b,lip),(*a,lip))
            shell.face("Galvanized",(*c,roof_z+.11),(*d,roof_z+.11),(*d,lip),(*c,lip))
        if kind != 1 or seed%3 == 0:
            anchor = poly.representative_point().coords[0] if kind == 7 else center
            a,b = max((edge for _,edge in kit.edges(rim)),key=lambda edge:dist(*edge))
            length = dist(a,b)
            direction = ((b[0]-a[0])/length,(b[1]-a[1])/length)
            size = min(3.8,poly.boundary.distance(Point(anchor))*1.3)
            rooftop(shell,mid,near,anchor,direction,size,size*.58,
                    roof_z+.11,.68 if kind != 7 else 1.26,"Roof zinc",False)

    outline = roof_poly.buffer(.0001)
    for part in (shell,mid,near):
        if part.faces:
            assert all(outline.covers(Point(x,y)) for x,y,_ in part.points), title
            assert max(z for _,_,z in part.points) <= max(z for _,_,z in shell.points), title
            part.finish()
    obj = kit.bpy.data.objects[title]
    obj["OSM"] = f"https://www.openstreetmap.org/way/{key[1:]}/history/{row['v']}"
    obj["Front reference (estimated)"] = way
    obj["Deck M"] = base
    obj["Foundation bottom M"] = bottom


def model(env):
    scene = kit.bpy.context.scene
    scene["Credit"] = CREDIT
    scene["Pass"] = "Quick | assignments, profiles and approach orientation estimated"
    scene["Evidence"] = "Commons 169919238, 169919323 | Cocolí norte 0–1, oeste 0–1"
    assert tuple(env.area["base"]) == (X,Z)
    refs = env.area["refs"]
    assert len(refs) == len(set(refs)) == 57
    buildings = {k:Polygon(env.way(k)) for k,row in env.features.items()
                 if "building" in row["tags"]}
    roads = [(k,LineString([env.local(p) for p in env.features[k]["points"]]),width/2)
             for k,width in PLAN["widths"].items()]
    conflicts = {}
    stats = {"apron_edge": 0., "foundation": 0.}
    for key in refs:
        poly = buildings[key]
        assert poly.is_valid and poly.area > 10
        others = [p for k,p in buildings.items() if k != key]
        assert all(poly.intersection(p).area < .002 for p in others), key
        clips = [(k,round(poly.intersection(line.buffer(half)).area,2))
                 for k,line,half in roads if poly.intersection(line.buffer(half)).area > .01]
        if clips:
            conflicts[key] = clips
        build_building(env,key,poly,others,roads,stats)
    print("Existing estimated road overlaps",conflicts)
    print("Maximum edge difference and foundation depth",stats)
    cameras = ((650,35,2.2),(610,-10,14),(-337,38,2.2),(-25,0,325))
    print("CAMERAS (east,south,Y)",[(round(x,2),round(z,2),round(deck(u)+h,2))
                                     for u,v,h in cameras for x,z in [world(u,v)]])


# Keep all named editable objects in the Blender source. Strip per-building
# draw calls only in the runtime mesh, preserving all three named LODs.
grouped_export = kit.export


def export(triangles):
    counts = [sum(lod<=i for *_,lod in triangles) for i in range(3)]
    assert 0 < counts[0] < 14000 and counts[0] < counts[1] < 35000
    assert counts[1] < counts[2] < 100000
    shell = [obj for obj in kit.bpy.context.scene.objects if obj.name.startswith("w")]
    refs = PLAN["regions"][NAME]["refs"]
    assert {obj.name.split()[0] for obj in shell} == set(refs) and len(shell) == len(refs)
    assert all(len(obj.data.polygons) > 12 for obj in shell)
    assert {obj.name.split(" | ")[-1] for obj in shell} == set(FAMILIES)
    # Verifies ordered triangles, four finishes and vertex colours on reimport.
    grouped_export(triangles)


if __name__ == "__main__":
    kit.export = export
    PLAN["regions"][NAME]["feature"] = "57 pinned service building ways | Z3 #1583"
    build(NAME,PLAN,model,PAINT,FAMILIES)
