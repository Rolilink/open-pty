# SPDX-License-Identifier: GPL-3.0-or-later
"""Z3 #1584 · Avenida Omar Torrijos Herrera, Pedro Miguel. Quick pass.

Original artwork by Open PTY contributors, CC BY 4.0.
Plan © OpenStreetMap contributors, ODbL 1.0, Geofabrik Panamá 2026-12-26.
Grade is the public estimate from the 1 arcsecond Copernicus GLO-30 DSM
(WGS84, EGM2008 metres), processed and locally adjusted. See SOURCES.md
and public/relief/grid.json for terms, modified-product credit and disclaimer.

The supplied pmiguel, pmruta and pmnorte views suggest open metal frames,
a shallow roof, a bench, grass and a bin. The association with the two
uphill stops is provisional. The short vista fence and striped posts use
the fence and bollards visible in pmnorte and 77615343. Positions,
dimensions, finishes and uses are estimates. No image data, lettering,
traffic directions, service or access information are represented.

2027-01-01 · Estimated verge planting. pmruta suggests a mostly open
grassy slope. pmiguel, pmespera and pmnorte suggest taller grass, shade
in irregular groups and a lower, cut margin. Bank profiles, all plants
and the occasional palm forms are illustrative, with no species, surveyed
positions or changes to the underlying terrain or pedestrian routes.

2027-01-01 · Esclusas approach paint. The double yellow and white edge
treatment follows pmruta-0 (kaart_4, 1767541947104979). Widths, offsets
and limits are visual estimates, with no traffic or access claims.

2027-01-01 · Join the Esclusas grass behind the shelter and keep the
opposite verge low, with a break for the uncertain entrance. One white
bar is visible on the canal side before the zebra in the same pmruta-0
view. Its extent and the bank profiles are estimates.
"""
from hashlib import sha256
import json
from math import dist, sin, tau
from pathlib import Path
from random import Random
import subprocess
import sys

from shapely.geometry import LineString, MultiPoint, Point, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cinta import REPO, ROOT, Part, Spine, bar, direction, disk, left, shift, taper
from cinta_host import build

NAME = "pedroparadas"
PLAN = json.loads((ROOT / "pedromiguel.plan.json").read_text())
GROUPS = ["Esclusas", "Mirador", "Bomberos", "Calle Manzanillo",
          "Sheet shelters", "Verges and fence", "Mapped crossing"]
COLORS = {
    "Apron": ("Concrete", "c6beb0"), "Footing": ("Concrete", "958f80"),
    "Joint": ("Concrete", "827e74"), "Zebra": ("Paint", "ecebe0"),
    "Centre yellow": ("Paint", "efb642"), "Edge white": ("Paint", "e3e4db"),
    "Frame": ("Metal", "334945"), "Sheet": ("Metal", "c5cdc8"),
    "Fold": ("Metal", "798984"), "Post": ("Metal", "899693"),
    "Panel": ("Paint", "20595c"), "Reflector": ("Glass", "acd4d2"),
    "Basket": ("Paint", "266148"), "Shadow": ("Metal", "233332"),
    "Band": ("Paint", "e7ae50"), "Rush": ("Paint", "9eae54"),
    "Cut grass": ("Concrete", "949555"), "Bank": ("Concrete", "81944e"),
    "Sward": ("Concrete", "748947"), "Hollow": ("Concrete", "657947"),
    "Seed": ("Concrete", "adab69"), "Reed": ("Concrete", "879d52"),
    "Cork": ("Concrete", "706052"), "Lichen": ("Concrete", "8d8269"),
    "Deep leaf": ("Concrete", "304c37"), "Underleaf": ("Concrete", "435d39"),
    "Laurel": ("Concrete", "426842"), "Crown": ("Concrete", "567944"),
    "Shoot": ("Concrete", "718b49"), "New leaf": ("Concrete", "889d55"),
}
CROSSING = "n11718293935"
# Collection, half length, depth from shoulder, shift along kerb.
# Narrow Manzanillo R and draw it back from the side street w62161229.
STOPS = {
    "n4365601534": (1, 2.60, 2.10, 0),
    "n4365601533": (1, 3.62, 2.66, 0),
    "n4200926890": (2, 2.30, 1.94, 0),
    "n4365601520": (2, 3.15, 2.98, 0),
    "n4365601535": (3, 3.44, 2.55, 0),
    "n4365601536": (3, 2.46, 2.04, 0),
    "n13046794625": (4, 2.08, 1.84, -1.29),
    "n13046794626": (4, 2.37, 2.01, 0),
}
COVERED = {"n4365601533", "n4365601535"}
VISTA = "n4365601520"

# Local metres from each pad front. Stations (along kerb, toe, back, rise)
# taper into the display grade. Leave the crossing landings clear and the
# fenced sightline low. No inferred planting at the Manzanillo junction.
VERGES = {
    # Canal side. Keep the gap opposite the crossing open all the way
    # back to the sheds. The exact limits of the entrance are unknown.
    "n4365601534": [
        [(-10.6, 3.2, 7.6, 0), (-9, 2.15, 9.4, .26), (-6, 1.94, 10.2, .41),
         (-4, 2.18, 10.7, .47), (-2.9, 2.93, 10.4, .42), (.6, 2.84, 10, .35),
         (3, 2.89, 9.6, .39), (4.6, 2.12, 9.7, .44), (8, 1.94, 10.8, .49),
         (12, 2.13, 10.2, .37), (16, 2.24, 8.9, .26), (19, 3.3, 6.5, 0)],
        [(-40, 4.1, 7, 0), (-37, 2.6, 9.2, .26), (-33, 2.24, 10.8, .37),
         (-29, 2.17, 11.2, .46), (-25, 2.25, 10.9, .41), (-22, 2.47, 9, .29),
         (-20, 3.6, 6.7, 0)]],
    # Uphill side. Pull the toe back behind the pad and bin, then carry
    # the crest behind the crossing without interrupting the walking strip.
    "n4365601533": [
        [(-24, 3.8, 8, 0), (-21, 2.35, 10.2, .63), (-17, 1.94, 11, .97),
         (-13, 1.83, 11.6, 1.16), (-9, 1.94, 11.3, 1.28), (-6.1, 2.2, 11, 1.39),
         (-4, 3.44, 11.7, 1.51), (-1, 3.52, 12, 1.63), (2, 3.48, 11.8, 1.7),
         (4.45, 3.39, 11.3, 1.81), (6.6, 2.26, 11, 1.95), (9, 2.05, 11.5, 2.03),
         (12, 2.28, 12.2, 1.96), (15, 2.14, 12, 1.82), (18, 1.95, 11.8, 1.86),
         (22, 1.88, 12.6, 1.98), (26, 2.03, 12.8, 1.87), (30, 1.96, 12.5, 1.63),
         (35, 2.14, 12.9, 1.39), (39, 2.21, 13, 1.13), (43, 2.44, 12, .74),
         (46, 3.6, 9.2, 0)]],
    "n4200926890": [
        [(-16, 4.6, 9.8, 0), (-13, 2.6, 11.3, .84), (-10, 2.1, 10.9, 1.23),
         (-6, 2.7, 11.1, 1.08), (-3, 3.3, 10.4, .81), (1, 3, 11, 1.15),
         (5, 2.7, 10.9, 1.23), (9, 2.2, 10.5, .73), (12, 3.3, 8.8, 0)]],
    VISTA: [
        [(-12, 4.3, 7.5, 0), (-9, 2.5, 9.6, .31), (-5, 3.1, 9.4, .42),
         (-2, 4, 8.6, .24), (2.8, 4.2, 8.9, .18), (6, 3, 7.6, .33),
         (9.3, 3.7, 6.8, 0)]],
    "n4365601535": [
        [(-18, 3.5, 10, 0), (-15, 2.7, 13, .76), (-12, 2.2, 14, 1.56),
         (-8, 2.4, 13.6, 1.87), (-5, 3, 14.5, 2.15), (-1, 3.5, 14, 2.3),
         (3.5, 3.6, 14.8, 1.96), (7, 2.55, 13.5, 1.82), (11, 2.3, 12.6, 1.23),
         (14, 2.65, 12, .67), (17, 4.5, 10.2, 0)]],
    "n4365601536": [
        [(-8, 3.8, 6.9, 0), (-5, 2.55, 8.5, .38), (-1, 3, 8, .53),
         (3.4, 3.2, 9.6, .73), (7, 2.45, 8.7, .52), (10.7, 4.1, 7.7, 0)]],
}

# Along, setback, height to crown centre, spread radius. A zero radius
# denotes a palm measured to its crownshaft. Keep the foreground open.
PLANTING = {
    "n4200926890": [(-10.7, 6.8, 5.25, 2.62), (-7, 7.9, 4.2, 1.75),
                    (3.8, 6.55, 4.85, 2.58), (8.5, 6.4, 5.85, 0)],
    "n4365601535": [(-12.2, 8.5, 6.7, 3.65), (-8.8, 5.8, 4.9, 2),
                    (-5.2, 7.25, 8.1, 4.18), (3.65, 7, 6.5, 3.42),
                    (8.3, 6.35, 6.6, 0), (11.9, 6.9, 5.55, 2.62)],
}


def road_surfaces(e):
    """Read the retained street triangles, including the separate grey lip.

    The Esclusas pair and the crossing are beyond the NW end of w620917934.
    Use their actual city tile for contact. No road geometry is exported.
    """
    assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
    for name, digest in (
        ("city/-6_-4.json", "19189ed22aed13837ade83b83394318a359ce09b4be00f3d1da6431adfb887c8"),
        ("city/-6_-3.json", "8c3885c6a989f348cf1a8603083233698917a466f1a673ee64cfcebad1ef19bd"),
        ("city/-5_-3.json", "03020abc96797bf25864419e1ca8e1cdec20c15eabd26934b11bd81318df3190"),
        ("corridors.json", "bafbb8d3a70faae7c4980436fc0058aebb8159e761c56a5b118fcbc35bbc5bdf"),
        ("relief/heights.bin", "5f90b64baddbd9aaa1abb8e2cce21f91092c22d3f0b7d96c83f9ce3bff14377e"),
        ("relief/districts.bin", "e715ed41e20666520d333ddb78a3c04f2ea9497f21fea79339790d72012baa5d"),
    ):
        assert sha256((REPO / "public" / name).read_bytes()).hexdigest() == digest, name
    script = """
import {readFileSync as read} from 'node:fs'
import {grade} from './scripts/display_grade.mjs'
import {tileMeshes} from './src/geometry.js'
import {makeTerrain} from './src/relief.js'
const bytes=read('public/relief/heights.bin')
const raw=makeTerrain(JSON.parse(read('public/relief/grid.json')),
  bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength))
const nodes=JSON.parse(process.argv[1])
const roads=[]
for(const [key,id] of [['-6_-4',1256119013],['-5_-3',620917934]]){
  const road=JSON.parse(read('public/city/'+key+'.json')).roads.find(r=>r[0]===id)
  if(road[1]!==11||road[2])throw Error('Recheck road profile')
  const data={roads:[road],buildings:[],lockSite:key==='-5_-3'?'east':null,lockBase:raw}
  const [site]=tileMeshes(data,new Set(),grade)
  const {position:p}=site.geometry.attributes, tris=[]
  for(let i=0;i<p.count;i+=3){
    // Keep the whole short Esclusas way for the painted approaches.
    if(id===1256119013 || nodes.some(([x,z])=>Math.hypot(x-p.getX(i),z-p.getZ(i))<25))
      tris.push(Array.from(p.array.slice(i*3,i*3+9)))
  }
  roads.push([road[3],tris])
}
console.log(JSON.stringify(roads))
"""
    nodes = [e.features[k]["points"][0] for k in e.area["refs"]]
    result = subprocess.check_output(["node", "--input-type=module", "-e", script,
                                      json.dumps(nodes)], cwd=REPO)
    return [(Spine([e.local(p) for p in line]),
             [[(*e.local((x, z)), h) for x, h, z in zip(t[::3], t[1::3], t[2::3])]
              for t in tris]) for line, tris in json.loads(result)]


def surface(tris, p):
    """Topmost retained triangle at p, including overlaps at bends."""
    x, y = p
    hits = []
    for (a, b, h), (c, d, j), (f, g, k) in tris:
        den = (c-a)*(g-b) - (f-a)*(d-b)
        s = ((x-a)*(g-b) - (y-b)*(f-a))/den
        t = ((c-a)*(y-b) - (d-b)*(x-a))/den
        if min(s, t, 1-s-t) >= -1e-6:
            hits.append(h + s*(j-h) + t*(k-h))
    assert hits, p
    return max(hits)


def crossing(e, road, tris):
    # The mapped point is on the main surface. Keep both shoulders unmarked.
    p = e.node(CROSSING)
    d = road.project(p)
    assert dist(p, road.at(d)) < .01
    u = road.tangent(d)

    def vertex(x, y):
        q = shift(shift(p, u, x), left(u), y)
        return (*q, surface(tris, q)+.016)

    paint = Part(7, "Zebra · " + CROSSING)
    for i in range(10):
        y = i*1.04 - 4.68
        for x in (-1.55, 0):
            paint.face("Zebra", vertex(x, y-.245), vertex(x+1.55, y-.245),
                       vertex(x+1.55, y+.245), vertex(x, y+.245))
    paint.finish()

    # pmruta-0 looks southeast past the shelter. Only the right-hand
    # transverse marking is clear. Stay inside both longitudinal lines.
    bar_paint = Part(7, "Transverse white · estimated · " + CROSSING)
    bar_paint.face("Edge white", vertex(-4.16, -4.12), vertex(-3.84, -4.12),
                   vertex(-3.84, -.28), vertex(-4.16, -.28))
    bar_paint.finish()


def approach(e, road, tris):
    """Follow the bend once, sampling the upper tread where sections overlap."""
    d = road.project(e.node(CROSSING))
    # Keep the NW end inside the planted scene bounds and stop over 10 m
    # before the SE junction with w62161701. Leave the zebra clear by .70 m.
    assert d > 17 and road.length-d > 65
    for color, offset in (("Centre yellow", .14), ("Edge white", 4.25)):
        paint = Part(7, color + " · Esclusas · estimated · w1256119013")
        for start, end in ((-17, -2.25), (2.25, 55)):
            for side in (-1, 1):
                previous = None
                for s in road.between(d+start, d+end, 1):
                    normal = left(road.tangent(s, .05))
                    row = []
                    for edge in (-.07, .07):
                        p = shift(road.at(s), normal, side*offset+edge)
                        row.append((*p, surface(tris, p)+.016))
                    if previous:
                        paint.face(color, previous[0], row[0], row[1], previous[1])
                    previous = row
        paint.finish()


def slab(part, side, top, a, b):
    """Solid with a planar fall and separate soffit."""
    part.face(side, *reversed(a))
    part.face(top, *b)
    for i in range(len(a)):
        part.face(side, a[i-1], a[i], b[i], b[i-1])


def stop(e, key, road, tris):
    group, length, depth, offset = STOPS[key]
    node = e.node(key)
    d = road.project(node)
    u = road.tangent(d, .25)
    if dist(shift(road.at(d), left(u)), node) > dist(node, road.at(d)):
        u = (-u[0], -u[1])
    v = left(u)
    # Front sits just inside the *shoulder* edge at 6.5 m, leaving
    # the entire 11 m running surface clear, even at the Esclusas bend.
    origin = shift(shift(road.at(d), v, 6.41), u, offset)

    def at(x, y):
        return shift(shift(origin, u, x), v, y)

    h0, h1 = [surface(tris, at(x, 0)) + .115 for x in (-length, length)]
    slope = (h1-h0)/(2*length)

    def level(x, y):
        return (h0+h1)/2 + slope*x + .012*y

    title = e.features[key]["tags"]["name"] + " · " + key
    base = Part(group, "Pad and kerb · " + title)
    frame = Part(group, "Seat and pole · " + key)
    trim = Part(group, "Mid Edges and fittings · " + key)
    fine = Part(group, "Near Joints and hardware · " + key)
    outline = [(-length, 0), (length, 0), (length, depth-.24), (length-.24, depth),
               (-length+.24, depth), (-length, depth-.24)]
    floor = min(e.ground(at(x, y)) for x, y in outline) - .12
    slab(base, "Footing", "Apron", [(*at(x,y), floor) for x,y in outline],
         [(*at(x,y), level(x,y)) for x,y in outline])
    for i in range(17):
        x = length*(i/8-1)
        assert .08 < level(x, 0)-surface(tris, at(x, 0)) < .155
        for y in (0, depth/2, depth):
            assert floor < e.ground(at(x, y)) < level(x, y)-.08

    def strip(part, mat, x0, x1, y0, y1, dz):
        part.face(mat, *((*at(x, y), level(x, y)+dz)
                         for x, y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))))

    strip(trim, "Curb", -length, length, 0, .17, .012)
    for side in (-1, 1):
        x = side*(length-.083)
        strip(trim, "Curb", x-.083, x+.083, .17, .77, .012)
    for x in (-length*.5, 0, length*.5):
        strip(fine, "Joint", x-.011, x+.011, .18, depth, .007)

    # The pole, seat and both bearings stay together at every distance.
    # Leave the road-facing strip open. No schedule, insignia or text.
    x, y = length-.39, .87
    foot = at(x, y)
    h = level(x, y)
    taper(frame, "Post", (*foot, h-.055), (*foot, h+2.52), .042, .034, 6)
    bar(frame, "Panel", at(x-.205,y), at(x+.205,y), .082, h+1.94, h+2.56)
    bar(trim, "Reflector", at(x-.168,y-.044), at(x+.168,y-.044), .018, h+2.38, h+2.5)
    trim.prism("Frame", disk(foot,.094,8), h-.025, h+.086)
    for z in (2.015, 2.29):
        bar(fine, "Sheet", at(x-.135,y+.045), at(x+.135,y+.045), .016, h+z, h+z+.035)

    covered = key in COVERED
    back = depth - (.83 if covered else .51)
    span = 1.32 if covered else .91
    seat = level(0, back) + .465
    for x in (-span*.72, span*.72):
        bar(frame, "Frame", at(x,back-.16), at(x,back+.16), .095,
            level(x,back)-.046, seat-.063)
        bar(trim, "Fold", at(x,back-.212), at(x,back+.212), .19,
            level(x,back)-.035, level(x,back)+.04)
    bar(frame, "Fold", at(-span,back), at(span,back), .442, seat-.078, seat, "Sheet")
    for y in (back-.079, back+.079):
        strip_y = (y-.009, y+.009)
        fine.face("Frame", *((*at(x,b),seat+.004) for x,b in
                             ((-span,strip_y[0]),(span,strip_y[0]),
                              (span,strip_y[1]),(-span,strip_y[1]))))
    if covered:
        shelter(e, key, at, level, length, depth)
    if key == VISTA:
        fence(e, at, depth)
    for part in (base, frame, trim, fine):
        part.finish()
    verge(e, key, at)
    print(key, "kerb", round(h0,3), round(h1,3), "bearing", round(floor,3))


def shelter(e, key, at, level, length, depth):
    body = Part(5, "Sheet and uprights · " + key)
    rails = Part(5, "Mid Rafters and rails · " + key)
    seams = Part(5, "Near Folds and sockets · " + key)
    half = 2.49 if key == "n4365601533" else 2.31
    rear = depth-.21
    datum = level(0, 0)
    # A single shallow fall toward the bank. Open ends and a projecting
    # front edge over the bench, with no inferred wall or display case.
    def roof(y):
        return datum+2.59-.076*y

    def sheet(part, mat, cap, x0, x1, y0, y1, low, top):
        points = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        slab(part, mat, cap, [(*at(x,y),roof(y)+low) for x,y in points],
             [(*at(x,y),roof(y)+top) for x,y in points])

    sheet(body, "Fold", "Sheet", -half, half, .13, depth-.03, 0, .057)
    span = half-.23
    for x in (-span, -span/3, span/3, span):
        sheet(rails, "Frame", "Frame", x-.034, x+.034, .21, depth-.08, -.09, .005)
        for y in ((.63, rear) if abs(x)==span else (rear,)):
            z = level(x,y)
            bar(body, "Frame", at(x-.037,y), at(x+.037,y), .074, z-.04, roof(y)+.016)
            bar(seams, "Post", at(x-.09,y), at(x+.09,y), .175, z-.017, z+.041)
    for z in (.28, 1.05, 2.16):
        bar(rails, "Frame", at(-span,rear), at(span,rear), .048, datum+z, datum+z+.05)
    for i in range(-8,9):
        x = half*i/9
        sheet(seams, "Fold", "Sheet", x-.014, x+.014, .15, depth-.06, .051, .078)
    sheet(seams, "Sheet", "Sheet", -half, half, .11, .145, -.024, .063)

    # Set the little basket separately on grass beyond the end of the pad.
    basket = Part(6, "Mid Verge bin · " + key)
    p = at(length+.44, depth-.52)
    h = e.ground(p)
    taper(basket, "Basket", (*p,h-.09), (*p,h+.74), .175, .245, 8)
    basket.prism("Frame", disk(p,.267), h+.725, h+.804, "Shadow")
    seams.prism("Basket", disk(p,.275), h+.785, h+.828)
    seams.face("Shadow", *((*q,h+.832) for q in disk(p,.212)))
    for i in range(8):
        q = shift(p,direction(tau*i/8),.189)
        r = shift(p,direction(tau*i/8),.24)
        taper(seams, "Frame", (*q,h+.065), (*r,h+.74), .015, .014, 4)

    grass = Part(6, "Near Bank grasses · " + key)
    for i in range(19):
        root = at((i-9)*.36, depth+.46+.23*sin(4*i))
        bottom = e.ground(root)-.044
        for j in range(7):
            axis = direction(i+j*2.4)
            tip = shift(root, axis, .14+.08*sin(i+j))
            middle = shift(root, axis, .064)
            a, b = [(*shift(middle,left(axis),s),bottom+.148) for s in (-.035,.035)]
            grass.face(("Rush","Olive","Moss")[j%3], (*root,bottom), a,
                       (*tip,bottom+.245+.085*sin(3*i+j)), b)
    for part in (body, rails, seams, basket, grass):
        part.finish()


def fence(e, at, depth):
    """Short estimated perimeter fragment behind the canal-facing Mirador."""
    edge = Part(6, "Mirador · perimeter posts and guards")
    rail = Part(6, "Mid Mirador · lower rail and painted bands")
    wire = Part(6, "Near Mirador · diamond infill and caps")
    y = depth+.32
    h = e.ground(at(0,y))
    for x in (-2.76, 0, 2.76):
        p = at(x,y)
        taper(edge, "Post", (*p,e.ground(p)-.13), (*p,h+2.08), .046, .042, 6)
        taper(wire, "Sheet", (*p,h+2.062), (*p,h+2.115), .055, .023, 6)
    for part, z in ((rail, .16), (edge, 1.96)):
        bar(part, "Fold", at(-2.76,y), at(2.76,y), .054, h+z-.028, h+z+.028)
    for sign in (-1, 1):
        p = at(sign*3.47,depth-.43)
        z = e.ground(p)
        edge.prism("Band", disk(p,.124), z-.096, z+.85)
        for dh in (.14,.58):
            rail.prism("Shadow", disk(p,.129), z+dh, z+dh+.153)
        taper(wire, "Band", (*p,z+.84), (*p,z+.936), .126, .022, 8)
        # Clip both directions of the open mesh to the two rails.
        for i in range(-19, 13):
            a = .24*i
            lo, hi = max(a,-2.76), min(a+1.8,2.76)
            if hi-lo < .04:
                continue
            # A triangular wire section leaves the diamonds visible
            # from either side, even with back face culling.
            def section(x):
                return [(*at(sign*x+dx, y+sign*.009+dy), h+.16+x-a)
                        for dx,dy in ((-.009,-.005),(.009,-.005),(0,.008))]
            start, end = section(lo), section(hi)
            for j in range(3):
                wire.face("Post", start[j-1], start[j], end[j], end[j-1])
    for part in (edge, rail, wire):
        part.finish()


def foliage(part, rng, center, r, angle, light):
    """Asymmetric leaf mass around the end of a branch."""
    x, y, z = center
    axis = direction(angle)
    low, high = [], []
    for i in range(7):
        a = i*tau/7 + rng.uniform(-.14, .14)
        p = shift((x,y), axis, r*sin(a)*.82)
        p = shift(p, left(axis), r*sin(a-tau/4)*rng.uniform(.84, 1.22))
        low.append((*p, z-r*rng.uniform(.08, .34)))
        q = shift(p, direction(a+angle+tau/4), r*rng.uniform(.1, .37))
        high.append((*q, z+r*rng.uniform(.25, .55)))
    base = (x, y, z-.71*r)
    tip = (*shift((x,y), axis, .18*r), z+.74*r)
    tones = ("Deep leaf", "Underleaf", "Laurel", "Crown", "Shoot", "New leaf")
    for i in range(7):
        part.face(tones[light-2], base, low[i], low[i-1])
        part.face(tones[light-rng.randrange(2)], low[i-1], low[i], high[i], high[i-1])
        part.face(tones[light+rng.randrange(2)], high[i-1], high[i], tip)


def shade(part, rng, p, h, height, spread):
    """Flared root, leaning bole and a staggered fan of spreading limbs."""
    phase = rng.random()*tau
    axis = direction(phase)
    radius = .046*spread
    knee = (*shift(p, axis, .06*spread), h+.27*height)
    fork = (*shift(p, axis, .15*spread), h+.51*height)
    taper(part, "Cork", (*p, h-.22), (*p, h+.38), 1.65*radius, radius, 7)
    taper(part, "Cork", (*p, h+.38), knee, radius, .88*radius, 7)
    taper(part, "Cork", knee, fork, .88*radius, .67*radius, 7)
    leader = (*shift(p, axis, .11*spread), h+height)
    taper(part, "Cork", fork, leader, .68*radius, .19*radius)
    light = rng.choice((2, 3))
    foliage(part, rng, leader, spread*.63, phase, light+1)
    count = 5 if spread < 3 else 7
    for i in range(count):
        angle = phase + i*2.4 + rng.uniform(-.18,.18)
        arm = direction(angle)
        start = knee if i == 0 else fork
        elbow = (*shift(start, arm, .32*spread), start[2]+height*rng.uniform(.10,.155))
        end = (*shift(p, arm, spread*rng.uniform(.45,.74)),
               h+height*rng.uniform(.69,.96))
        taper(part, "Cork", start, elbow, .54*radius, .36*radius, 5)
        taper(part, "Cork", elbow, end, .36*radius, .12*radius, 5)
        foliage(part, rng, end, spread*rng.uniform(.35,.59), angle, light+rng.randrange(2))


def palm(part, rng, p, h, height):
    """Slender curved stem and two tiers of folded, arching fronds."""
    phase = rng.random()*tau
    axis = direction(phase)
    bend = (*shift(p, axis, .29), h+.56*height)
    head = (*shift(p, axis, .38), h+height)
    taper(part, "Lichen", (*p,h-.18), bend, .135, .09, 7)
    taper(part, "Lichen", bend, head, .09, .078, 7)
    for i in range(13):
        u = direction(phase+2.4*i)
        length = rng.uniform(1.8,2.55) if i<8 else rng.uniform(1.1,1.7)
        rise = rng.uniform(1.25,1.8) if i<8 else rng.uniform(2.35,2.8)
        tone = "Crown" if i<8 else "Shoot"
        def rib(t):
            return (*shift(head,u,length*t), head[2]+t*(rise-2.31*t))

        for j in range(6):
            a, b = j/6, (j+1)/6
            root, tip = rib(a), rib(b)
            # Sweep each pair of leaflets down from a shared midrib.
            for sign in (-1,1):
                width = .25*sin((a+.09)*tau/2)
                q = shift(rib(a+.15), left(u), sign*width)
                r = shift(rib(b+.10), left(u), sign*width*.74)
                edge = (*q, rib(a+.15)[2]-width*.76)
                end = (*r, rib(b+.10)[2]-width*.81)
                blade = (root, tip, end, edge) if sign>0 else (tip, root, edge, end)
                part.face(tone, *blade)
                # A thin lower fold keeps the leaf visible from below.
                underside = [(*p[:2], p[2]-.025) for p in blade[:2]]
                part.face("Underleaf", blade[3], blade[2], *reversed(underside))
                part.face(tone, blade[0], blade[3], underside[0])
                part.face(tone, blade[2], blade[1], underside[1])


def grass_bank(e, part, at, stations, esclusas):
    """Triangulate the slope explicitly so every root uses the same skin."""
    triangles = []
    profile = [(0,0), (.12,.13), (.33,.56), (.55,1), (.74,.64), (1,0)]
    tones = ("Cut grass", "Bank", "Sward", "Bank", "Hollow")
    if esclusas:
        # Short cut margin, rounded crest and a fall back to grade before
        # the railway or sheds. Keep both outer edges buried.
        profile = [(0,0), (.07,.09), (.19,.27), (.39,.79), (.51,.96),
                   (.61,1), (.72,.92), (.88,.41), (1,0)]
        tones = ("Cut grass", "Bank", "Sward", "Bank", "Bank", "Sward", "Bank", "Hollow")
    for i, (x, near, far, rise) in enumerate(stations):
        row = []
        for j, (t, factor) in enumerate(profile):
            if 0 < t < 1:
                t += .031*sin(x*.63+j)
            p = at(x, near+(far-near)*t)
            lift = rise*factor
            row.append((*p, e.ground(p)+(lift if lift else -.046)))
            if i and j:
                a,b,c,d = prev[j-1],row[j-1],row[j],prev[j]
                mat = tones[j-1]
                if j in (2,3,4) and i%3 == 1:
                    mat = "Sward"
                # Use the shorter diagonal along the tapered ends.
                cells = ((a,b,c),(a,c,d)) if dist(a,c)<dist(b,d) else ((a,b,d),(b,c,d))
                for tri in cells:
                    part.face(mat, *tri)
                    triangles.append(tri)
        prev = row
    return triangles


def understory(part, rng, triangles, stations, at, tall):
    """Small clumps of folded blades, thicker on the uphill banks."""
    for a,b in zip(stations, stations[1:]):
        for i in range(5 if tall else 2):
            f = rng.uniform(.18,.82)
            x, near, far, _ = [u+f*(v-u) for u,v in zip(a,b)]
            p = at(x, near+(far-near)*rng.uniform(.26,.8))
            h = surface(triangles,p)
            size = rng.uniform(.31,.73) if tall else rng.uniform(.16,.36)
            for j in range(7):
                axis = direction(2.4*j+x)
                length = size*rng.uniform(.65,1.15)
                middle = shift(p,axis,length*.34)
                tip = (*shift(p,axis,length*.77), h+length*rng.uniform(.5,1.1))
                root = (*p,h-.052)
                ridge = (*middle,h+.55*length)
                for sign in (-1,1):
                    edge = (*shift(middle,left(axis),sign*.093*length), h+.46*length)
                    mat = ("Reed","Shoot","Sward","Seed")[j%4]
                    if sign == 1:
                        part.face(mat, root, ridge, tip, edge)
                    else:
                        part.face(mat, root, edge, tip, ridge)


def rosette(part, p, h, size):
    """Broad folded leaves at the foot of the shade trees, as in pmnorte."""
    for i in range(9):
        u = direction(2.4*i)
        span = size*(.88-.059*i)
        rise = size*(.5+.092*i)
        root = (*p,h-.08)
        neck = (*shift(p,u,.22*span), h+.38*rise)
        ridge = (*shift(p,u,.65*span), h+.87*rise)
        tip = (*shift(p,u,span), h+rise)
        for side in (-1,1):
            a = (*shift(neck,left(u),side*.055*size), neck[2]-.03)
            b = (*shift(ridge,left(u),side*.126*size), ridge[2]-.07)
            tone = "Laurel" if i<5 else "Shoot"
            for face in ((root,neck,a),(neck,ridge,b,a),(ridge,tip,b)):
                part.face(tone, *(face if side>0 else reversed(face)))


def planting_limits(e):
    """Allow for the 1 m shoulder as well as the mapped running width."""
    rails = json.loads((REPO/"public/corridors.json").read_text())
    for tile in ("-6_-4", "-6_-3", "-5_-3"):
        city = json.loads((REPO/"public/city"/(tile+".json")).read_text())
        for ref, _, _, rings, *_ in city["buildings"]:
            yield ref, Polygon(list(map(e.local,rings[0]))), 2
        for ref, width, _, line, *_ in city["roads"]:
            yield ref, LineString(list(map(e.local,line))), width/2+2.5
        for kind, ref, width, line, *_ in rails.get(tile, []):
            if kind == "rail":
                yield ref, LineString(list(map(e.local,line))), width/2+1.5


def check_planting(e, key, at, parts, stations):
    """Conservative plan clearance, including tips and the buried toes."""
    points = [p[:2] for part in parts for p in part.points]
    hull = MultiPoint(points).convex_hull
    length, depth = STOPS[key][1:3]
    pad = Polygon([at(x,y) for x,y in ((-length,0),(length,0),(length,depth),(-length,depth))])
    outline = ([at(x,near) for x,near,_,_ in stations] +
               [at(x,far) for x,_,far,_ in reversed(stations)])
    assert Polygon(outline).distance(pad) > .6, key
    for part in parts[1:]:
        assert MultiPoint([p[:2] for p in part.points]).convex_hull.distance(pad) > .5, key
    assert hull.distance(Point(e.node(CROSSING))) > 8, key
    for ref, feature, gap in e.planting_limits:
        assert hull.distance(feature) > gap, (key, ref)


def verge(e, key, at):
    rng = Random(key)
    for index, stations in enumerate(VERGES.get(key, [])):
        tag = f"Estimated · {key} · {index+1}"
        bank = Part(6, "Grass slope · " + tag)
        low = Part(6, "Mid Understory · " + tag)
        triangles = grass_bank(e, bank, at, stations, STOPS[key][0] == 1)
        understory(low, rng, triangles, stations, at, key in PLANTING)
        parts = [bank, low]
        for i, (x, y, height, spread) in enumerate(PLANTING.get(key, [])):
            p = at(x,y)
            h = surface(triangles,p)
            assert h > e.ground(p)
            tree = Part(6, ("Broadleaf" if spread else "Palm") + f" {i+1} · " + tag)
            if spread:
                shade(tree, rng, p, h, height, spread)
                if i%2 == 0:
                    foot = at(x+.94, y-.83)
                    rosette(low, foot, surface(triangles,foot), .32*spread)
            else:
                palm(tree, rng, p, h, height)
            parts.append(tree)
        check_planting(e, key, at, parts, stations)
        for part in parts:
            part.finish()


def assemble(e):
    refs = e.area["refs"]
    assert len(refs) == 9 and set(refs) == set(STOPS) | {CROSSING}
    e.kit.CREDIT += " Original artwork © Open PTY contributors, CC BY 4.0."
    scene = e.kit.bpy.context.scene
    scene["Credit"] = e.kit.CREDIT
    scene["Coverage"] = "Quick · estimated boarding edges, shelters, furniture and planting"
    roads = road_surfaces(e)
    e.planting_limits = list(planting_limits(e))
    for key in refs:
        p = e.node(key)
        road, tris = min(roads, key=lambda row: dist(p, row[0].at(row[0].project(p))))
        kind = e.features[key]["tags"]["highway"]
        if key == CROSSING:
            assert kind == "crossing"
            crossing(e, road, tris)
        else:
            assert kind == "bus_stop"
            stop(e, key, road, tris)

    # Preserve the placement and bounds of the existing stops and verges.
    bounds = [(min(axis), max(axis)) for axis in zip(*(
        v.co[:] for obj in scene.objects for v in obj.data.vertices))]
    approach(e, *roads[0])
    # Origin shared with pedro.md. Even the closest footprint is beyond
    # the v=95 m edge of the adjusted bank and outside its rail approaches.
    for part in scene.objects:
        for point in part.data.vertices:
            x, y, _ = point.co
            assert all(lo <= coord <= hi for coord, (lo, hi) in zip(point.co, bounds))
            assert .6658839626*x + .7460553253*y > 95


if __name__ == "__main__":
    build(NAME, PLAN, assemble, COLORS, GROUPS)
