# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2027 Open PTY contributors. Created 2027-01-01.
"""Z3 #1578 Miraflores raised terrace, provisional quick pass.

Original geometry and finishes © Open PTY contributors, CC BY 4.0.
Pinned plan © OpenStreetMap contributors, ODbL 1.0.
The eight plan rings have no tagged heights. Roof heights, unseen returns,
openings and terrace contact are estimates. See the coordinator's evidence
register for the cleared approaches and lock-side reference photographs.
The crest approach photos support deep pale eaves and grouped vents. The
distant bridge view shows a red roof edge. The roof field finish is provisional.
"""
import json
from itertools import combinations
from math import dist, hypot, isfinite
from pathlib import Path

import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

from cinta import blend, shift, unit
from cinta_host import ROOT, build, check


TERRACE = 20.21
CREDIT = ("Original art © Open PTY contributors, CC BY 4.0 | 2027-01-01. "
          "Plan © OpenStreetMap contributors, ODbL 1.0.")
COLLECTIONS = ("Lawn crest pavilion", "Lockward pavilion", "West compact hut",
               "Small square hut", "Long service hut", "Stepped plan pavilion",
               "Two museum-side utility buildings")
PAINT = {
    "Cream render": ("Paint", "e1ded0"),
    "Cool render": ("Paint", "e4e7e3"),
    "Grey lower render": ("Paint", "a7b1ae"),
    "Chalk render": ("Paint", "efece1"),
    "Slate blue plinth": ("Paint", "4f6d81"),
    "Cool grey plinth": ("Paint", "9aabae"),
    "Foundation concrete": ("Concrete", "8d9187"),
    "Threshold concrete": ("Concrete", "b9b7a8"),
    "Warm red roof": ("Paint", "85524d"),
    "Red brown roof": ("Paint", "754340"),
    "Pale seam roof": ("Metal", "aeb6b0"),
    "Grey roof": ("Paint", "707978"),
    "Eave underside": ("Paint", "9da39b"),
    "Pale trim": ("Paint", "e9e8df"),
    "Deep glazing": ("Glass", "42585d"),
    "Door blue": ("Paint", "486675"),
    "Door grey": ("Paint", "656e68"),
    "Recess black": ("Paint", "383f3c"),
    "Grille metal": ("Metal", "89978f"),
    "Rain trim": ("Metal", "53666a"),
    "Unlettered plate": ("Paint", "beaa7b"),
    "Crest enclosure": ("Metal", "87979d"),
    "Crest enclosure ribs": ("Metal", "a4afb0"),
}


def exterior(poly, inset=0):
    outline = poly.buffer(-inset, join_style="mitre") if inset else poly
    assert outline.geom_type == "Polygon" and outline.is_valid and not outline.interiors
    return list(orient(outline, sign=1).exterior.coords)[:-1]


def crossfall(ring):
    long_side = max(zip(ring, ring[1:] + ring[:1]), key=lambda edge: dist(*edge))
    tangent = unit(*long_side)
    across = (-tangent[1], tangent[0])
    def project(p):
        return p[0]*across[0]+p[1]*across[1]
    values = list(map(project,ring))
    low,high = min(values),max(values)
    return long_side, lambda p: (project(p)-low)/(high-low), high-low


def envelope(part, ring, finish, plinth, height, roof, profile, rise):
    _, slope, _ = crossfall(roof)
    foot = [(*p,TERRACE) for p in ring]
    band = [(*p,TERRACE+.27) for p in ring]
    top = [(*p,TERRACE+height+(rise*slope(p) if profile=="shed" else 0)) for p in ring]
    part.face(plinth,*reversed(foot))
    part.face(finish,*top)
    for i in range(len(ring)):
        part.face(plinth,foot[i-1],foot[i],band[i],band[i-1])
        part.face(finish,band[i-1],band[i],top[i],top[i-1])


def roof_shell(part, ring, rim, color, rise=0, profile="flat"):
    """Closed roof with a separate underside and a ridge on pitched rectangular plans."""
    long_side, slope, span = crossfall(ring)
    upper = [(*p,rim+(rise*slope(p) if profile=="shed" else 0)) for p in ring]
    lower = [(x, y, z-.17) for x,y,z in upper]
    if profile == "gable":
        start = ring.index(long_side[0])
        a,b,c,d = upper[start:] + upper[:start]
        left_ridge = (*blend(a[:2],d[:2],.5), rim+rise)
        right_ridge = (*blend(b[:2],c[:2],.5), rim+rise)
        for face in ((a,b,right_ridge,left_ridge),(right_ridge,c,d,left_ridge)):
            underside = [(x,y,z-.17) for x,y,z in face]
            part.face(color,*face)
            part.face("Eave underside",*reversed(underside))
            for j in range(4):
                k = (j+1)%4
                # The two pitches meet directly at the ridge.
                if face[j] in (left_ridge,right_ridge) and face[k] in (left_ridge,right_ridge):
                    continue
                part.face("Pale trim",underside[j],underside[k],face[k],face[j])
        return
    part.face("Eave underside", *reversed(lower))
    for i in range(len(ring)):
        part.face("Pale trim", lower[i-1], lower[i], upper[i], upper[i-1])
    if profile == "hip":
        assert len(ring) == 4
        start = ring.index(long_side[0])
        a, b, c, d = upper[start:] + upper[:start]
        pull = min(.30, .43*span/dist(a,b))
        left_ridge = (*blend(blend(a[:2],d[:2],.5),blend(b[:2],c[:2],.5),pull), rim+rise)
        right_ridge = (*blend(blend(a[:2],d[:2],.5),blend(b[:2],c[:2],.5),1-pull), rim+rise)
        part.face(color, a,b,right_ridge,left_ridge)
        part.face(color, b,c,right_ridge)
        part.face(color, c,d,left_ridge,right_ridge)
        part.face(color, d,a,left_ridge)
    else:
        part.face(color, *upper)


def skirt(part, outer, inner, low, high):
    """Sloping lower roof line around the recessed clerestory."""
    assert len(outer) == len(inner) == 4
    # Pick the matching start corner after offsetting the surveyed outline.
    start = min(range(4), key=lambda i: dist(outer[0], inner[i]))
    inner = inner[start:] + inner[:start]
    bottom = [(*p,low) for p in outer]
    crown = [(*p,high) for p in inner]
    thin = .12
    for i in range(4):
        a,b,c,d = bottom[i-1],bottom[i],crown[i],crown[i-1]
        drop = [(x,y,z-thin) for x,y,z in (a,b,c,d)]
        part.face("Pale seam roof",a,b,c,d)
        part.face("Eave underside",*reversed(drop))
        part.face("Pale trim",drop[0],drop[1],b,a)
        part.face("Pale trim",drop[2],drop[3],d,c)


def faces(ring):
    for a,b in zip(ring,ring[1:]+ring[:1]):
        normal = unit(a,b)
        yield a,b,(normal[1],-normal[0])


def frontage(ring):
    # The first pavilion presents its long elevation to the northeast approach.
    return max(faces(ring), key=lambda f: dist(*f[:2]) * (1.2 + f[2][0]+f[2][1]))


def frontage_box(part, color, edge, x0, x1, d0, d1, z0, z1):
    a,b,outward = edge
    tangent = unit(a,b)
    def point(x, depth):
        return shift(shift(a,tangent,x),outward,depth)
    part.prism(color,[point(x0,d1),point(x1,d1),point(x1,d0),point(x0,d0)],
               TERRACE+z0,TERRACE+z1)


def entry(mid, near, edge, center, depth, width, door, canopy):
    left,right = center-width/2,center+width/2
    frontage_box(mid, "Threshold concrete", edge, left-.10,right+.10,-.02,depth,-.12,.012)
    frontage_box(mid, "Pale trim", edge, left,right,-.02,.14,.009,.025)
    frontage_box(mid, door, edge, left,right,-.02,.047,.024,2.05)
    for x in (left-.09,right):
        frontage_box(mid, "Pale trim", edge, x,x+.09,-.02,.11,.009,2.14)
    frontage_box(mid, "Pale trim", edge, left-.09,right+.09,-.02,.11,2.05,2.14)
    if canopy:
        frontage_box(mid, "Eave underside", edge, left-.20,right+.20,-.04,depth,2.27,2.43)
        # Cantilever angles stay outside the clear opening and weld into the canopy.
        for x in (left-.17,right+.10):
            frontage_box(mid,"Rain trim",edge,x,x+.07,-.03,.055,2.06,2.29)
            frontage_box(mid,"Rain trim",edge,x,x+.07,.035,depth-.035,2.22,2.29)
    frontage_box(near, "Rain trim", edge, right-.20,right-.12,.048,.085,.96,1.02)
    frontage_box(near, "Unlettered plate", edge, center-.14,center+.14,.049,.069,1.58,1.71)


def grille(mid, near, edge, center, width, z, slats):
    left,right = center-width/2,center+width/2
    frontage_box(mid,"Pale trim",edge,left-.05,right+.05,.008,.076,z-.05,z+.56)
    frontage_box(mid,"Recess black",edge,left,right,.077,.093,z,z+.51)
    for i in range(slats):
        y = z+.045+i*.42/slats
        frontage_box(near,"Grille metal",edge,left+.025,right-.025,.094,.125,y,y+.025)


def crest(poly, cover, shell, mid, near, wall):
    # Pale faces and deep eaves are clearest in the low approach views.
    roof = exterior(poly,.055)
    roof_shell(cover,roof,TERRACE+4.53,"Pale seam roof",1.25,"gable")
    skirt(cover,exterior(poly,.085),exterior(poly,1.57),TERRACE+2.76,TERRACE+3.32)
    # Set the dark band behind the separate crest enclosure and under the skirt.
    backing = exterior(poly,2.07)
    shell.prism("Recess black",backing,TERRACE+.24,TERRACE+3.35)
    for edge in faces(wall):
        length = dist(*edge[:2])
        for x in (.15,length*.33,length*.67,length-.15):
            frontage_box(shell,"Rain trim",edge,x-.06,x+.06,-.16,-.03,2.19,3.25)

    ring = exterior(poly,1.53)
    shell.prism("Deep glazing",ring,TERRACE+3.25,TERRACE+4.48)
    # Upper and lower continuous spandrels meet the bay piers and grille returns.
    for edge in faces(ring):
        length = dist(*edge[:2])
        frontage_box(shell,"Cream render",edge,0,length,-.04,.15,3.29,3.47)
        frontage_box(shell,"Cream render",edge,0,length,-.04,.15,4.31,4.64)

    long_side, _, _ = crossfall(ring)
    _, pitch_position, _ = crossfall(roof)
    start = ring.index(long_side[0])
    a,b,c,d = ring[start:] + ring[:start]
    for p,q in ((b,c),(d,a)):
        # The gable end closes at the inner wall line under the projecting roof.
        t = unit(p,q)
        inward = (-t[1],t[0])
        profile = [p,q,q,blend(p,q,.5),p]
        heights = [4.43,4.43,0,0,0]
        for j in range(2,5):
            heights[j] = 4.38+1.25*(1-abs(2*pitch_position(profile[j])-1))
        front = [(*point,TERRACE+z) for point,z in zip(profile,heights)]
        rear = [(*shift(point,inward,.12),z) for point,(_,_,z) in zip(profile,front)]
        shell.face("Cream render",*front)
        shell.face("Cream render",*reversed(rear))
        for j in range(5):
            shell.face("Cream render",front[j-1],rear[j-1],rear[j],front[j])

    for edge in faces(ring):
        length = dist(*edge[:2])
        count = max(3,round(length/4.0))
        spacing = length/count
        for index in range(count):
            left = index*spacing
            right = left+spacing
            frontage_box(shell,"Rain trim",edge,left+.035,left+.15,-.025,.22,3.41,4.46)
            frontage_box(shell,"Cream render",edge,left+.14,left+.37,-.025,.16,3.43,4.37)
            frontage_box(shell,"Cream render",edge,right-.30,right,-.025,.16,3.43,4.37)
            for z in (3.46,4.25):
                frontage_box(mid,"Pale trim",edge,left+.35,right-.29,-.015,.18,z,z+.07)
            for j in range(5):
                z = 3.56+j*.135
                frontage_box(mid,"Pale trim",edge,left+.35,right-.29,.092,.145,z,z+.037)
            for j in range(1,12):
                x = left+.37+(spacing-.67)*j/12
                frontage_box(near,"Pale trim",edge,x-.016,x+.016,.088,.154,3.51,4.27)

    edge = frontage(wall)
    length = dist(*edge[:2])
    entries = ((.18,1.05),(.58,1.42),(.83,1.14))
    for face in faces(wall):
        span = dist(*face[:2])
        frontage_box(mid,"Crest enclosure ribs",face,.16,span-.16,-.01,.06,2.18,2.26)
        sections = round(span/1.9)
        for j in range(1,sections):
            x = j*span/sections
            if face == edge and any(abs(x-length*f)<w/2+.15 for f,w in entries):
                continue
            frontage_box(near,"Crest enclosure ribs",face,x-.018,x+.018,-.01,.035,.30,2.20)
    for fraction,width in entries:
        entry(mid,near,edge,length*fraction,.72,width,"Door blue",False)


def utility(poly, cover, mid, near, wall, wall_height, profile, color, rise, variant):
    roof_shell(cover,exterior(poly,.06),TERRACE+wall_height+.12,color,rise,profile)
    edge = frontage(wall)
    length = dist(*edge[:2])
    center = length*(.48 if variant in (1,3,7) else .32)
    width = min(length*.50,1.62 if variant in (1,5,6) else 1.03)
    entry(mid,near,edge,center,.44,width,
          "Door blue" if variant in (2,3,4,6) else "Door grey",variant in (1,4,5,7))
    if length > 5:
        grille(mid,near,edge,length*.79,min(length*.18,1.6),1.48,4+variant%4)
    if variant in (1,4,5,6,7):
        opposite = max(faces(wall),key=lambda f: -sum(a*b for a,b in zip(f[2],edge[2])))
        span = dist(*opposite[:2])
        grille(mid,near,opposite,span*.50,min(span*.32,1.48),1.59,5+variant%2)
    if variant in (5,7):
        # Shaded second entry on the end return. Keep its handrail to one side.
        for flank in sorted(faces(wall), key=lambda f: abs(sum(a*b for a,b in zip(f[2],edge[2])))):
            span = dist(*flank[:2])
            if span>3.2:
                entry(mid,near,flank,span*.53,.47,1.12,"Door grey",True)
                rail_x = span*.53+.59
                for depth in (.16,.40):
                    frontage_box(near,"Rain trim",flank,rail_x,rail_x+.045,depth,depth+.045,0,.90)
                frontage_box(near,"Rain trim",flank,rail_x,rail_x+.045,.155,.45,.90,.945)
                break


# Way, collection, estimated eave/wall height, profile, roof finish and rise.
BUILDINGS = (
    ("w1113407513",1,2.23,"gable","Pale seam roof",1.25),
    ("w1113407514",2,3.80,"hip","Red brown roof",1.32),
    ("w1113415339",3,2.68,"hip","Red brown roof",.65),
    ("w1113432894",4,2.47,"shed","Pale seam roof",.33),
    ("w1113432895",5,3.08,"hip","Warm red roof",.82),
    ("w477886487",6,3.46,"shed","Grey roof",.54),
    ("w477886489",7,3.63,"flat","Grey roof",0),
    ("w477886492",7,3.12,"hip","Pale seam roof",.91),
)


def model(e):
    e.kit.CREDIT = CREDIT
    scene = e.kit.bpy.context.scene
    scene["Credit"] = CREDIT
    scene["Survey"] = ("Z3 #1578 | quick | 20.21 m EGM2008 designed terrace threshold. "
                       "Roof heights, unseen openings and foundation depths are estimates.")
    scene["Artwork licence"] = "https://creativecommons.org/licenses/by/4.0/"
    scene["Plan licence"] = "https://opendatacommons.org/licenses/odbl/1-0/"
    polygons = {way: Polygon(e.way(way)) for way,*_ in BUILDINGS}
    for (way,a),(other,b) in combinations(polygons.items(),2):
        assert not a.intersects(b), (way,other)
    min_clearance = min(a.distance(b) for a,b in combinations(polygons.values(),2))
    counts = [0,0,0]
    for variant,(way,col,height,profile,roof,rise) in enumerate(BUILDINGS):
        poly = polygons[way]
        assert poly.is_valid
        ring = exterior(poly)
        east,south = e.area["base"]
        edge_v = min((1.025*(east+x+7867.518)-(south-y+2932.746))/hypot(1,1.025)
                     for x,y in ring)
        foundation = 16.9 if edge_v<58 else 17.75 if edge_v<68 else 18.5
        baseline = e.ground(tuple(poly.centroid.coords[0]))
        assert isfinite(baseline)
        wall = exterior(poly,1.41 if variant==0 else .63)
        shell = e.Part(col,way+" · foundation and walls")
        cover = e.Part(col,way+" · roofs and eaves")
        mid = e.Part(col,"Mid "+way+" · surrounds and entries")
        near = e.Part(col,"Near "+way+" · grilles and hardware")
        shell.prism("Foundation concrete",ring,foundation,TERRACE)
        envelope(shell,wall,("Crest enclosure" if variant==0 else
                             ("Cream render","Cool render","Chalk render")[variant%3]),
                 "Cool grey plinth" if variant in (0,1,5) else "Slate blue plinth",
                 height,exterior(poly,.06),profile,rise)
        if variant==0:
            crest(poly,cover,shell,mid,near,wall)
        else:
            utility(poly,cover,mid,near,wall,height,profile,roof,rise,variant)
        bounds = poly.buffer(.00005)
        for lod,part in ((0,shell),(0,cover),(1,mid),(2,near)):
            part.finish()
            obj = scene.objects[part.name]
            obj["OSM way"] = way
            obj["Part attribution"] = CREDIT
            obj["Threshold EGM2008"] = TERRACE
            obj["Baseline sample EGM2008"] = round(baseline,3)
            mesh = obj.data
            mesh.calc_loop_triangles()
            counts[lod] += len(mesh.loop_triangles)
            for tri in mesh.loop_triangles:
                xy = [tuple(mesh.vertices[i].co[:2]) for i in tri.vertices]
                # Vertical triangles project to a segment.
                footprint = Polygon(xy).convex_hull
                assert bounds.covers(footprint), (part.name,xy)
                assert tri.area>1e-7, (part.name,xy)
        print(way,"foundation",foundation,"baseline sample",round(baseline,2),
              "roof crown",round(TERRACE+(5.78 if variant==0 else height+.12+rise),2))
    cumulative = [sum(counts[:i+1]) for i in range(3)]
    assert all(n<=limit for n,limit in zip(cumulative,(2600,9000,28000))), cumulative
    print("Footprint containment and pairwise separation passed. Minimum gap",
          round(min_clearance,2),"m")
    for east,south in ((-7897.02,-3178.5),(-7861.53,-3064.96),(-7925.15,-3129.71)):
        xyz = e.local((east,south))
        print("Approach camera",east,south,round(e.ground(xyz)+1.65,2),
              "(baseline road + eye height)")


def main():
    check()
    assert shapely.__version__ == "2.1.2"
    plan = json.loads((ROOT/"miraloma.plan.json").read_text(encoding="utf-8"))
    # Supply the host’s scene metadata without changing the pinned plan file.
    plan["regions"]["mirataller"]["feature"] = BUILDINGS[0][0]
    build("mirataller",plan,model,PAINT,COLLECTIONS)


if __name__ == "__main__":
    main()
