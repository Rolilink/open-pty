# SPDX-License-Identifier: GPL-3.0-or-later
"""#1592, Z1 | Isla Naos, Avenida Amador. 2027-01-01.

Original art © Open PTY contributors, CC BY 4.0. Plan © OpenStreetMap
contributors, ODbL 1.0, Geofabrik Panama 2026-12-26. Metres EGM2008 on
the project's modified Copernicus GLO-30 display surface (see SOURCES.md).

The approved pasaje, muelle, STRI, marina, calzada, sendero and bici views
inform the twin lights, palms, flowers, stripes, yellow kerbs and shelter
profile. Dimensions, intervals, obscured returns and repetition of the
calzada-0 waiting shelter at other stops are estimates. No route signs,
individual access claims or changes to the retained pavement.

2027-01-01 correction: fit pads to the retained shoulders and cycleway,
reserve a cycle landing and retain roadside markings at the shelters.
2027-01-01 crossing review: align the park turn and flare the retained
paths into the crossings. Landing widths, finish, grades and the short
Perico-R connection are estimates. No onward access inferred.
2027-01-01: fit the first refuge and park entry to the retained strips
and clear the park kerb from the turn into the zebra.
"""
import json
import subprocess
from math import ceil, dist, tau
from pathlib import Path
from random import Random

from shapely import (LineString, Point, Polygon, STRtree,
                     constrained_delaunay_triangles, union_all)
from shapely.geometry.polygon import orient

from cinta import Part, REPO, Spine, bar, blend, direction, disk, left, shift, taper, unit
from cinta_host import build, check

NAME = "naoscalzada"
PLAN = json.loads(Path(__file__).with_name("naos.plan.json").read_text())
assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
PAIRS = (("w661298078", "w661298079"), ("w661298076", "w661285146"),
         ("w168306100", "w661298075"))
AVENUE = tuple(k for pair in PAIRS for k in pair)
CIRCLES = (("w700669421", "w700669422", "w661298077", "w700671803"),
           ("w700669423", "w700669424", "w661298074", "w700671802"))
BEND = "w700669425"
CROSSINGS = (
    ("w1053826534", PAIRS[0]),
    ("w863562492", PAIRS[0]),
    ("w1053826535", PAIRS[1]),
    ("w863562493", (*PAIRS[1], "w863562487")),
    ("w863562488", PAIRS[2]),
    ("w198549291", ("w661613314", "w661613315")),
)
COLLECTIONS = ["Amador | Lane markings", "Walk | Crossings", "Verge | Yellow returns",
               "Islands | Grass", "Waiting | Five stops", "Lights | Twin lanterns",
               "Planting | Palms and flowering hedges"]
PAINT = {
    "Traffic white": ("Paint", "ffffff"), "Paint edge": ("Paint", "797d79"),
    "Butter yellow": ("Paint", "f4b735"), "Kerb light": ("Paint", "ffd360"),
    "Grass strip": ("Paint", "84a350"),
    "Lamp black": ("Metal", "212727"), "Milk glass": ("Glass", "dfebdf"),
    "Zinc": ("Metal", "adb9b6"), "Canopy": ("Metal", "425251"),
    "Pad": ("Concrete", "c1b9aa"), "Slat": ("Concrete", "e7e3d5"),
    "Landing": ("Concrete", "b76c57"),
    "Palm grey": ("Concrete", "96826b"), "Sheath": ("Paint", "758554"),
    "Fan shadow": ("Paint", "22523c"), "Fan green": ("Paint", "38754a"),
    "Sun leaf": ("Paint", "659545"), "Hedge": ("Paint", "416236"),
    "Coral": ("Paint", "e33d31"), "Petal red": ("Paint", "b92d24"),
}
YELLOW, WHITE, BLACK = "Butter yellow", "Traffic white", "Lamp black"

# These are ordinary tile streets. buildRoad gives the viewer's mitered
# paint layout, but its deck is NOT the pavement drawn at this location.
# Use the actual Float32 tile triangles, including the lower shoulder and
# overlapping path strips, as the final receiving surface. No mesh is saved
# from this probe, and the only road inputs are IDs from the Naos plan.
PROBE = """
import * as T from 'three'
import {readFileSync as read} from 'node:fs'
import {buildRoad} from './src/roadway.js'
import {tileMeshes} from './src/geometry.js'
import {grade,guard} from './scripts/display_grade.mjs'
import plan from './models/skyline/naos.plan.json' with {type:'json'}
const groups=JSON.parse(process.argv[1]), result={}, tiles={}

for (const [key,width] of Object.entries(plan.widths)) {
  guard()
  if(key in plan.estimatedWidths) continue
  const tile=plan.tiles[key]
  tiles[tile]??=JSON.parse(read('public/city/'+tile+'.json')).roads
  const row=tiles[tile].find(([id])=>'w'+id===key)
  if (!row || row[1]!==width || row[2]) throw Error(key)
  const points=row[3]
  const [mesh]=tileMeshes({roads:[row],buildings:[],land:[]},new Set(),grade)
  const pos=mesh.geometry.attributes.position.array
  // geometry.js emits equal numbers of triangles for shoulder and
  // carriageway for these ways. Keep the shoulder in the height test.
  result[key]={points, triangles:Array.from(pos),start:width>=7?pos.length/18:0}
}
const paint=[]
for (const group of groups) {
  const points=group.flatMap((key,i)=>result[key].points.slice(i?1:0))
  const way={width:plan.widths[group[0]],lanes:2,oneway:true,
    points:points.map(([x,z])=>[x,grade(x,z)+.47,z])}
  const mesh=buildRoad(T,[way]).getObjectByName('Lane markings')
  const pos=mesh.geometry.attributes.position.array
  const colors=mesh.geometry.attributes.color.array
  for (let i=0;i<pos.length;i+=12) {
    const quad=[0,3,6,9].map(j=>[pos[i+j],pos[i+j+2]])
    paint.push([group,colors[i+2]<.5,quad])
  }
}
// Check the host's 5 m samples against the larger display triangles
// in this corridor (SW-NE diagonal, as in relief.js groundGeometry).
const g=grade.vertex
for(let x=-2100;x<-850;x+=50)for(let z=5100;z<6150;z+=50){
  const n=grade.step(x,z)
  for(let a=x;a<x+50;a+=n)for(let b=z;b<z+50;b+=n){
    const q=g(a,b),r=g(a+n,b),s=g(a,b+n),t=g(a+n,b+n)
    for(let i=0;i<=n;i+=5)for(let j=0;j<=n;j+=5){
      const h=(i+j<=n?q*(n-i-j)+r*i+s*j:t*(i+j-n)+r*(n-j)+s*(n-i))/n
      if(Math.abs(h-grade(a+i,b+j))>1e-5)throw Error('Grade mismatch')
    }
  }
}
process.stdout.write(JSON.stringify({roads:result,paint}))
"""


def parts(shape, kind="Polygon"):
    if shape.is_empty:
        return
    if shape.geom_type == kind:
        yield shape
    elif hasattr(shape, "geoms"):
        for item in shape.geoms:
            yield from parts(item, kind)


def triangles(shape):
    for p in parts(shape):
        if p.area < .00005:
            continue
        for t in constrained_delaunay_triangles(p).geoms:
            if t.area > .000012:
                yield tuple(orient(t).exterior.coords)[:3]


def rect(p, u, length, width):
    return Polygon(shift(shift(p, u, a*length/2), left(u), b*width/2)
                   for a, b in ((-1,-1), (1,-1), (1,1), (-1,1)))


def offset(p, u, a, b):
    return shift(shift(p, u, a), left(u), b)


class Facet:
    """One projected viewer triangle with affine height interpolation."""
    def __init__(self, points):
        a, b, c = self.verts = points
        self.shape = Polygon(p[:2] for p in points)
        u, v, h = (b[i]-a[i] for i in range(3))
        s, t, k = (c[i]-a[i] for i in range(3))
        det = u*t-v*s
        self.slope = (h*t-k*v)/det, (u*k-s*h)/det

    def z(self, p):
        x, y, h = self.verts[0]
        return h+(p[0]-x)*self.slope[0]+(p[1]-y)*self.slope[1]

    def above(self, other, tie):
        # Clip at the exact intersection of two inclined carrier planes.
        delta = [p[2]-other.z(p) for p in self.verts]
        if max(map(abs, delta)) < 1e-7:
            return self.shape if tie else Polygon()
        if min(delta) >= 0:
            return self.shape
        if max(delta) <= 0:
            return Polygon()
        ring = []
        for i, p in enumerate(self.verts):
            if (delta[i-1] > 0) != (delta[i] > 0):
                t = delta[i-1]/(delta[i-1]-delta[i])
                ring.append(blend(self.verts[i-1][:2], p[:2], t))
            if delta[i] > 0:
                ring.append(p[:2])
        return Polygon(ring)


class Street:
    def __init__(self, e):
        check()
        data = json.loads(subprocess.check_output(
            ["node", "--input-type=module", "-e", PROBE,
             json.dumps([[k] for k in (*AVENUE, BEND)]+list(CIRCLES))], cwd=REPO))
        self.e = e
        self.paint = data["paint"]
        self.axis, self.area, self.facets = {}, {}, []
        self.visible = {}
        for key, row in data["roads"].items():
            # Retained simplification, checked against the pinned plan.
            assert all(q in e.features[key]["points"] for q in row["points"]), key
            self.axis[key] = Spine([e.local(q) for q in row["points"]])
            pos = row["triangles"]
            road = []
            for i in range(0, len(pos), 9):
                vertices = [(*e.local((pos[j], pos[j+2])), pos[j+1]) for j in range(i, i+9, 3)]
                facet = Facet(vertices)
                self.facets.append(facet)
                if i//9 >= row["start"]:
                    road.append(facet.shape)
            self.area[key] = union_all(road)
        self.tree = STRtree([f.shape for f in self.facets])
        self.reserved = {}
        for k, width in PLAN["widths"].items():
            original = LineString(e.way(k)).buffer(width/2, quad_segs=4)
            self.reserved[k] = original.union(self.area.get(k, Polygon()))
        self.paved = union_all(list(self.reserved.values()))
        self.roofs = union_all([Polygon(e.way(k)).buffer(1.4) for k, v in e.features.items()
                                if "building" in v["tags"]])
        self.blocks = [self.paved, self.roofs]
        self.pads = []
        self.openings = []
        self.no_lines = []
        self.crossed = set()
        self.paint_clearance = []

    def surface(self, p):
        pt = Point(p)
        return max([self.e.ground(p)] + [self.facets[i].z(p)
                    for i in self.tree.query(pt, predicate="intersects")])

    def exposed(self, i):
        if i not in self.visible:
            f = self.facets[i]
            shape = f.shape
            for j in sorted(self.tree.query(shape, predicate="intersects")):
                if i != j:
                    other = self.facets[j].above(f, j<i)
                    if not other.is_empty:
                        shape = shape.difference(other)
            self.visible[i] = shape
        return self.visible[i]

    def stripe(self, part, shape, color=WHITE, outline=None):
        # Every face follows a single visible triangle. A narrow contrast
        # edge makes white legible over the light retained tile material.
        # The edge and core partition the same surface, with no underlay.
        for poly in parts(shape):
            if poly.area < .008:
                continue
            outer = poly.buffer(.042, join_style="mitre", mitre_limit=1.8) if color==WHITE else poly
            # Remove unnecessary seams along the flat causeway. Keep
            # different planes separate even on one continuous stripe.
            planes = {}
            for i in sorted(self.tree.query(outer, predicate="intersects")):
                f = self.facets[i]
                key = (*f.slope, f.z((0,0)))
                carrier = self.exposed(i).intersection(outer)
                if carrier.area > .00001:
                    planes.setdefault(key, (f, []))[1].append(carrier)
            for f, panes in planes.values():
                carrier = union_all(panes).simplify(.00005)
                fields = [(color, carrier.intersection(poly))]
                if color == WHITE:
                    fields.append(("Paint edge", carrier.difference(poly)))
                for finish, field in fields:
                    for tri in triangles(field):
                        center = tuple(sum(v)/3 for v in zip(*tri))
                        delta = f.z(center)+.032-self.surface(center)
                        if delta < .012:  # terrain breakthrough
                            continue
                        self.paint_clearance.append(delta)
                        destination = outline if outline and finish=="Paint edge" else part
                        destination.face(finish, *((*p, f.z(p)+.032) for p in tri))


def landing(s, label, envelope):
    """Fill only bare ground. Retain even the lower shoulder and path strips."""
    nearby = s.tree.query(envelope, predicate="dwithin", distance=.01)
    paving = union_all([s.facets[i].shape for i in nearby])
    part = Part(2, "Landing | "+label)

    def panels():
        # Close the 8 mm joints at the first refuge and the park entrance.
        # Split inside the carriageways so the other verges stay unchanged.
        field = envelope
        if label == "w863562492":
            refuge = LineString(s.e.way(label)[1:3]).buffer(2)
            field = envelope.difference(refuge)
            for panel in parts(envelope.intersection(refuge).difference(paving)):
                yield panel, 0
        if label == "w863562488":
            for panel in parts(field.difference(paving)):
                yield panel, 0
        else:
            for panel in parts(field.difference(paving.buffer(.008, join_style="mitre"))):
                yield panel.simplify(.0002), .008

    def level(q, joint):
        # At a joint use the uppermost adjoining plane. Continue the nearest
        # plane out to a free corner, preserving the local cross slope.
        point = Point(q)
        close = s.tree.query(point, predicate="dwithin", distance=.014)
        if not len(close):
            close = [s.tree.nearest(point)]
        return (*q, max(s.facets[i].z(q) for i in close)+joint)

    for panel, joint in panels():
        if panel.area < .025:
            continue
        panel = orient(panel).segmentize(1.2)
        if joint:
            assert panel.distance(paving) > .0075, label
        else:
            assert panel.intersection(paving).area < 1e-8, label
        assert panel.disjoint(s.roofs), label
        assert all(panel.disjoint(pad) for pad in s.pads), label
        for tri in triangles(panel):
            part.face("Landing", *(level(q, joint) for q in tri))
        for border in [panel.exterior, *panel.interiors]:
            ring = list(border.coords)[:-1]
            side_face(part, "Stone", [(*q,s.e.ground(q)-.025) for q in ring],
                      [level(q, joint) for q in ring])
    if part.faces:
        part.finish()


def crossings(s):
    e = s.e
    tagged = {k for k in e.area["refs"] if e.features[k]["tags"]["highway"] == "crossing"}
    for key, ways in CROSSINGS:
        path = Spine(e.way(key))
        nodes = [k for k in sorted(tagged) if e.node(k) in path.p]
        s.crossed.update(nodes)
        # Crossing stripes anchor both sides of the road from a distance.
        layer = Part(2, "Zebra | "+key)
        stop = Part(2, "Near Approach lines | "+key)
        chain, limits = {}, []
        for way in ways:
            road = s.axis[way]
            shared = [p for p in path.p if p in e.way(way)]
            assert len(shared)==1, (key, way, shared)
            p = shared[0]
            chain[path.d[path.p.index(p)]] = way
            d = road.project(p)
            if way in AVENUE:
                # Transverse limit ahead of the zebra, clear of the median.
                u = road.tangent(d-3.55, 1.5)
                limit = rect(road.at(d-3.55), u, .24, 7.4)
                limits.append(limit.intersection(s.area[way]))
        a, b = min(chain), max(chain)
        # Extrapolate only to the road edge at truncated cycle crossings.
        # The two Culebra branches retain the cycleway through the middle.
        u, v = path.tangent(a, 2), path.tangent(b, 2)
        start, end = shift(path.at(a), u, -7), shift(path.at(b), v, 7)
        link = Spine([start]+[p for p,d in zip(path.p,path.d) if a<=d<=b]+[end])
        # Preserve the existing cutbacks for kerbs, planting and lane paint.
        reserve = LineString(link.p)
        s.openings.append(reserve.buffer(2.55))
        s.no_lines.append(reserve.buffer(4.6))
        if key == "w863562488":
            # The park spur turns at the first carriageway node. Projecting
            # the median leg straight through it misses the park pavement.
            spur = e.way("w1293537767")
            assert spur[-1] == path.at(a)
            start = shift(path.at(a), unit(*spur[-2:]), -7)
        if key in ("w863562488", "w863562492"):
            end = shift(path.at(b), unit(*path.p[-2:]), 7)
            link = Spine([start, *link.p[1:-1], end])
        line = LineString(link.p)
        s.stripe(stop, union_all(limits).difference(line.buffer(1.85)))
        # Allow 1 m beyond a shoulder, less where the track turns or
        # meets the through path. Never extend past that junction.
        through = e.way("w198549291")
        def reach(d, step):
            length = 7 if chain[d] in AVENUE else 3.5
            index = path.d.index(d)+step
            if 0 <= index < len(path.p) and path.p[index] in through:
                length = min(length, abs(path.d[index]-d))
            return length
        entry = link.at(7-reach(a, -1))
        exit_point = link.at(link.length-7+reach(b, 1))
        walk = LineString([entry, *link.p[1:-1], exit_point])
        landing(s, key, walk.buffer(1.59, cap_style="flat"))
        mask = union_all([s.area[k] for k in ways]).buffer(-.28)
        bars = []
        stations = [j+.5 for j in range(ceil(link.length))]
        if key == "w863562493":
            # Leave the through cycleway and a 1.1 m landing free of paint.
            # Fit the same ten bars across the last 10 m carriageway only.
            assert path.p[-1] in e.way("w198549291")
            width = PLAN["widths"]["w661298076"]
            first = round(link.project(path.at(b))-width/2)
            last = link.project(path.p[-1])-PLAN["widths"]["w198549291"]/2-1.1
            count = round(width)  # nominal one bar per metre
            pitch = (last-first)/count
            stations[first:] = [first+(j+.5)*pitch for j in range(count)]
        for d in stations:
            heading = link.tangent(d,.6)
            if key == "w863562488":
                # Parallel bars through each turn leave clear joints even
                # at the sharp change of heading halfway across the lanes.
                station = a if d < link.length/2 else b
                road = s.axis[chain[station]]
                heading = left(road.tangent(road.project(path.at(station)), 5))
            stripe = rect(link.at(d), heading, .46, 3.18)
            bars.append(stripe.intersection(mask))
        zebra = union_all(bars)
        if key == "w863562493":
            assert zebra.distance(s.area["w198549291"]) > 1.1 + .042  # include paint border
        assert all(zebra.distance(Point(e.node(k))) < .55 for k in nodes)
        s.stripe(layer, zebra)
        print("CROSS", key, *nodes, round(zebra.area, 2))
        layer.finish()
        if stop.faces:
            stop.finish()
    assert s.crossed == tagged


def markings(s):
    # Pair the two directions only where the tile widths overlap. A single
    # yellow separator follows the midpoint there instead of crossed lines.
    shared = []
    for a,b in PAIRS:
        axis, other = s.axis[a], s.axis[b]
        points = []
        for d in axis.between(0, axis.length, 4):
            p = axis.at(d)
            points.append(blend(p, other.at(other.project(p)), .5))
        overlap = s.area[a].buffer(.04).intersection(s.area[b].buffer(.04))
        shared.append(LineString(points).buffer(.083).intersection(overlap))
    gaps = union_all(s.no_lines)
    side = union_all([a for k,a in s.area.items() if PLAN["widths"][k]==4]).buffer(.65)
    edges, white, yellow = [], [], shared
    groups = {}
    for group, gold, quad in s.paint:
        key = tuple(group)
        if key not in groups:
            area = union_all([s.area[k] for k in group])
            rest = union_all([s.area[k] for k in (*AVENUE, BEND, *sum(CIRCLES, ()))
                              if k not in group])
            groups[key] = area.buffer(-.065), rest
        own, rest = groups[key]
        field = Polygon(s.e.local(p) for p in quad)
        if not field.is_valid:
            field = field.buffer(0)
        center = field.centroid
        divider = min(LineString(s.axis[k].p).distance(center) for k in group)<1.4
        if divider:
            field = field.difference(rest.buffer(.85))
        else:
            field = field.difference(side).difference(rest.buffer(.31))
        target = yellow if gold else white if divider else edges
        target.append(field.intersection(own))
    # Keep complete edge segments on the stop approaches, including their
    # contrast border. Avoid splitting a stripe at a distance threshold.
    approaches = union_all(s.pads).buffer(12)
    for label, regions, finish in (("Mid Lane dashes",white,WHITE),
                                    ("Near Outer lines",edges,WHITE),
                                    ("Median lines",yellow,YELLOW)):
        part = Part(1, label)
        field = union_all(regions).difference(gaps)
        field = field.simplify(.001, preserve_topology=True)
        outline = Part(1, "Near Lane line contrast") if label=="Mid Lane dashes" else None
        if label == "Near Outer lines":
            retained = Part(1, "Outer lines | Stop approaches")
            for poly in parts(field):
                s.stripe(retained if poly.intersects(approaches) else part, poly)
            print(retained.name, len(retained.faces), "triangles")
            retained.finish()
        else:
            s.stripe(part, field, finish, outline)
        if outline:
            outline.finish()
        print(label, round(field.area,2), len(part.faces))
        part.finish()


def side_face(part, mat, bottom, top):
    for i in range(len(top)):
        part.face(mat, bottom[i-1], bottom[i], top[i], top[i-1])


def stops(s):
    e = s.e
    for key in e.area["refs"]:
        tags = e.features[key]["tags"]
        if tags["highway"] != "bus_stop":
            continue
        node = e.node(key)
        road = s.axis[min(AVENUE, key=lambda k: LineString(s.axis[k].p).distance(Point(node)))]
        d = road.project(node)
        u = road.tangent(d, 3)
        # Two stops have a cycle track flush against the traffic lane.
        # Put their structures on the far side of that track.
        behind = key in ("n3578426447","n11727008293")
        # The 10 m street also has a 1 m shoulder on each side. Allow
        # for the overlapping ends of its segments on the Perico bend.
        depth = 8.05 if behind else 6.93
        p = shift(road.at(d), left(u), -depth)
        xy = lambda a,b: offset(p,u,a,b)
        # Cut the front to the actual Float32 strip edges. The 8 mm joint
        # allows for centimetre rounding in the lightweight meshes.
        blank = rect(xy(0,.31),u,5.24,2.38)
        paving = union_all([s.facets[i].shape for i in s.tree.query(blank, predicate="intersects")])
        pad = orient(blank.difference(paving.buffer(.008, join_style="mitre")).simplify(.0002))
        assert pad.contains(rect(p,u,4.95,1.7)) and pad.disjoint(s.roofs), key
        assert pad.distance(paving)>.0075 and pad.disjoint(s.paved), key
        s.pads.append(pad)
        s.blocks.append(pad.buffer(1.35))
        s.openings.append(rect(road.at(d),u,8,21))
        name = key+" "+tags["name"]
        shell = Part(5, name+" | Waiting canopy")
        mid = Part(5, "Mid "+name+" | Bench")
        trim = Part(5, "Near "+name+" | Eaves and joints")
        # Follow the adjacent grade along the pad and keep the front free.
        def paving_edge(a):
            ray = LineString([xy(a,0),xy(a,1.5)])
            return Point(xy(a,0)).distance(ray.intersection(paving))

        def edge_grade(a):
            return s.surface(xy(a,paving_edge(a)+.002))

        # A small reveal survives rounding. Drain toward the actual edge,
        # including where the apron reaches beyond the canopy.
        front = paving_edge(0)
        z = edge_grade(0)+.008
        slope = (edge_grade(2.62)-edge_grade(-2.62))/5.24
        def level(a,b):
            return z+slope*a + .012*(front-b)
        def block(part, color, x, y, w, depth, lo, hi, cap=None):
            ring = [(x+i*w/2,y+j*depth/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            bottom = [(*xy(a,b), level(a,b)+lo) for a,b in ring]
            top = [(*xy(a,b), level(a,b)+hi) for a,b in ring]
            side_face(part,color,bottom,top)
            part.face(cap or color,*top)
            part.face(color,*reversed(bottom))
        for a in (-2.62,-1.31,0,1.31,2.62):
            assert .005 < level(a,paving_edge(a))-edge_grade(a) < .012, key
        def pad_top(q):
            a,b = (sum((q[i]-p[i])*v[i] for i in range(2)) for v in (u,left(u)))
            return (*q,level(a,b))
        # Edge skirts reach below the local terrain, including the high end.
        ring = list(pad.exterior.coords)[:-1]
        base = [(*q, e.ground(q)-.055) for q in ring]
        top = [pad_top(q) for q in ring]
        side_face(shell, "Stone", base, top)
        for tri in triangles(pad):
            shell.face("Pad", *map(pad_top,tri))
        if key == "n3578426448":
            # Isla Perico-R has an unpaved gap behind the bench. Take the
            # west end around the posts from the shoulder to the shared path.
            walk = rect(xy(-3.36,-1.25),u,1.46,5)
            assert walk.intersects(s.area["w198549291"])
            landing(s, key, walk)
        block(shell,"Canopy",0,0,4.95,1.7,2.5,2.604,"Zinc")
        for a in (-2.13, .12, 2.13):
            block(shell,BLACK,a,-.676,.094,.104,-.018,2.526)
            block(mid,BLACK,a,-.02,.082,1.57,2.39,2.505)
            block(trim,"Zinc",a,-.676,.152,.154,-.012,.102)
        for b in (-.838,.838):
            block(mid,"Zinc",0,b,5.0,.05,2.456,2.629)
        for i in range(-11,12):
            block(trim,"Zinc",i*.206,0,.023,1.634,2.601,2.623)
        for a in (-1.59,-.23,1.15):
            block(mid,BLACK,a,-.3,.086,.41,-.015,.432)
            block(trim,BLACK,a,-.516,.066,.066,.364,.938)
            block(trim,"Zinc",a,-.27,.073,.48,.525,.593)
            block(trim,"Zinc",a,-.055,.052,.053,.43,.55)
        for j in range(4):
            block(mid,"Slat",-.22,-.45+j*.116,3.38,.104,.404,.466)
        for h in (.638,.779,.92):
            block(trim,"Slat",-.22,-.478,3.36,.043,h-.061,h+.061)
        for a in (-1.96,-.66,.66,1.96):
            block(trim,"Stone",a,0,.016,1.737,-.002,.009)
        for part in (shell,mid,trim):
            part.finish()
        print("STOP",key,"offset",round(dist(node,p),2),"pad joint",round(pad.distance(paving),4),
              "city",round(p[0]-1490,3),round(5670-p[1],3),round(z,3))


def rim_height(s, p):
    # Allow for the 12 m chord of the retained lower shoulder across
    # terrain breaks. The crest sits about 14 cm above traffic grade.
    return max(s.e.ground(p)+.61, s.surface(p)+.135)


def islands(s):
    e = s.e
    reserve = union_all([s.paved, *s.openings]).buffer(.105, quad_segs=3)
    masks = []
    for a,b in PAIRS:
        masks.append(Polygon(s.axis[a].p+s.axis[b].p).buffer(0))
    for circle in CIRCLES:
        ring = Polygon([p for k in circle for p in s.axis[k].p[:-1]])
        # Only the inner street margin of the roundabouts is ours.
        masks.append(ring.difference(ring.buffer(-6.83)))
    grass = Part(4,"Naos | Raised central grass")
    curb = Part(3,"Mid Rounded median returns")
    areas, plots = [], []
    for shape in masks:
        space = shape.difference(reserve)
        rounded = space.buffer(-.48,quad_segs=3).buffer(.465,quad_segs=3)
        for plot in parts(rounded):
            if plot.area < 3:
                continue
            plot = plot.simplify(.043,preserve_topology=True)
            if plot.intersects(s.paved):
                continue
            interior = plot.buffer(-.197,quad_segs=2)
            if interior.is_empty:
                continue
            areas.append(interior)
            plots.append(plot)
            # Use the same contour for both materials and a short reveal.
            for region,part,color,h in ((interior,grass,"Grass strip",-.039),
                                         (plot.difference(interior),curb,YELLOW,0)):
                for tri in triangles(region.segmentize(4.5)):
                    part.face(color,*[(*p,rim_height(s,p)+h) for p in tri])
            for outline in [plot, *parts(interior)]:
                border = orient(outline).segmentize(4.5)
                for ring in [border.exterior,*border.interiors]:
                    pts = list(ring.coords)[:-1]
                    top = [(*p,rim_height(s,p)) for p in pts]
                    if outline is plot:
                        bottom = [(*p,e.ground(p)-.025) for p in pts]
                        side_face(curb,YELLOW,bottom,top)
                    else:
                        bottom = [(x,y,z-.039) for x,y,z in top]
                        side_face(curb,"Kerb light",top,bottom)
                        side_face(grass,"Grass strip",[(*p,e.ground(p)-.02) for p in pts],bottom)
    grass.finish()
    curb.finish()
    s.islands = union_all(areas)
    s.plots = union_all(plots).buffer(.26)
    print("MEDIANS", len(areas), round(s.islands.area,2), "m2 grass")


def kerbs(s):
    e = s.e
    blocked = union_all([*s.blocks,*s.openings,s.plots]).buffer(.195,quad_segs=3)
    strips = []
    for keys in [(k,) for k in (*AVENUE, BEND)]+list(CIRCLES):
        part = Part(3,"Kerb | "+keys[0])
        axis = LineString([p for i,k in enumerate(keys) for p in s.axis[k].p[int(i>0):]])
        # Rotaries here run anticlockwise, with their insides to the left.
        side = axis.offset_curve(-5.235, join_style="mitre")
        keep = blocked.union(union_all(strips).buffer(.42)) if len(keys)>1 else blocked
        if keys == ("w661298075",):
            # The park spur turns at the lane node. Walkers approach the
            # kerb on the spur bearing, not the projected median axis.
            spur = LineString(e.way("w1293537767")[-2:])
            keep = keep.union(spur.buffer(2.55))
        for run in parts(side.difference(keep), "LineString"):
            if run.length<2.6:
                continue
            spine = Spine(list(run.coords))
            # Blunt, lowered ends curl into the verge at crossings, stops
            # and access lanes. Test the whole return before including it.
            samples = [0, .34, .82, *list(spine.between(.82,spine.length-.82,5.7))[1:],
                       spine.length-.34,spine.length]
            rows = []
            for d in samples:
                t = min(d,spine.length-d)
                u = spine.tangent(d,.18)
                p = offset(spine.at(d),u,0,-.22*max(0,1-t/.62)**2)
                h = rim_height(s,p)-.117*max(0,1-t/.82)
                row = []
                for a,b in ((-.105,None),(-.093,0),(.093,0),(.105,None)):
                    q = offset(p,u,0,a)
                    row.append((*q,e.ground(q)-.025 if b is None else h+b))
                rows.append(row)
            band = Polygon([r[0][:2] for r in rows]+[r[-1][:2] for r in reversed(rows)])
            if not band.is_valid or band.intersects(s.paved):
                # A flared tip can enter a neighbouring road. Trim just
                # that tip instead of sacrificing an uninterrupted run.
                for end in (0,-1):
                    if Point(rows[end][0][:2]).distance(s.paved)<.24:
                        rows.pop(end)
                band = Polygon([r[0][:2] for r in rows]+[r[-1][:2] for r in reversed(rows)])
                if not band.is_valid or band.intersects(s.paved):
                    continue
            if keys == ("w661298075",):
                assert band.distance(spur) > 1.59
            strips.append(band)
            for a,b in zip(rows, rows[1:]):
                for i in range(3):
                    part.face("Kerb light" if i==1 else YELLOW, a[i],b[i],b[i+1],a[i+1])
            # Extrusion along u, cross-section rises on the right.
            part.face(YELLOW,*rows[0])
            part.face(YELLOW,*reversed(rows[-1]))
        if part.faces:
            part.finish()
    s.blocks.append(union_all(strips))
    print("KERBS",len(strips),"runs",round(sum(p.area for p in strips)/.21,1),"m")


def lamp(parts, p, u, z, ground):
    body, fittings, detail = parts
    # One continuous shaft and crossbar, hipped square caps, pairs of
    # splayed glass boxes. The arms follow the verge, clear of traffic.
    taper(body, BLACK, (*p,ground-.05), (*p,z+3.83), .078,.043,4)
    taper(fittings, BLACK, (*p,ground-.025), (*p,z+.52), .154,.102,6)
    taper(detail, BLACK, (*p,z+.468), (*p,z+.586), .124,.078,6)
    bar(body, BLACK, shift(p,u,-.788),shift(p,u,.788),.064,z+3.682,z+3.741)
    for sign in (-1,1):
        q = shift(p,u,sign*.698)
        # The two small triangular webs sit below the crossarm.
        r = shift(p,u,sign*.5)
        for side in (-1,1):
            t = left(u)
            a,b = shift(p,t,side*.015),shift(r,t,side*.015)
            vertices = [(*a,z+3.485),(*b,z+3.683),(*b,z+3.711),(*a,z+3.537)]
            detail.face(BLACK,*(vertices if sign*side<0 else vertices[::-1]))
        taper(detail, BLACK, (*q,z+3.612),(*q,z+3.764),.041,.092,4)
        def rim(radius,h):
            return [(*offset(q,u,a*radius,b*radius),z+h)
                    for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        lo, hi = rim(.093,3.736), rim(.16,4.103)
        roof = rim(.205,4.096)
        side_face(body,"Milk glass",lo,hi)
        body.face(BLACK,*lo[::-1])
        body.face(BLACK,*roof[::-1])
        for i in range(4):
            body.face(BLACK,roof[i-1],roof[i],(*q,z+4.237))
            # Two folded black faces wrap each corner of the glass.
            a,b = blend(lo[i],lo[i-1],.096),blend(hi[i],hi[i-1],.065)
            c,d = blend(lo[i],lo[(i+1)%4],.096),blend(hi[i],hi[(i+1)%4],.065)
            def out(v):
                return (*shift(v[:2],unit(q,v[:2]),.009),v[2])
            detail.face(BLACK,out(a),out(lo[i]),out(hi[i]),out(b))
            detail.face(BLACK,out(lo[i]),out(c),out(d),out(hi[i]))
        taper(detail,BLACK,(*q,z+4.20),(*q,z+4.293),.037,.019,4)


def palm(parts, p, u, base, ground, rng):
    trunk, leaves, tips = parts
    height = rng.uniform(5.97,6.93)
    angle = rng.uniform(0,tau)
    top = shift(p,u,rng.uniform(-.10,.10))
    h = base+height
    foot = disk(p,.171,5,angle)
    neck = disk(top,.101,5,angle)
    side_face(trunk,"Palm grey",[(*q,ground-.11) for q in foot],[(*q,h-.84) for q in neck])
    crown = [(*q,h+.026) for q in disk(top,.065,5,angle)]
    side_face(trunk,"Sheath",[(*q,h-.84) for q in neck],crown)
    trunk.face("Sheath",*crown)
    # Swollen foot and short leaf scars below the pale green crownshaft.
    taper(tips,"Bark",(*p,ground-.048),(*p,base+.32),.205,.151,6)
    for j in range(3):
        r = .115+j*.003
        taper(tips,"Bark",(*top,h-.875-j*.135),(*top,h-.847-j*.135),r,r+.004,5)
    # Separate arched blades have a lighter ridge, folded undersides and
    # short diverging leaflets. Keep the taller upright sprays in all LODs.
    for i in range(12):
        a = angle+i*2.39996
        v = direction(a)
        spread = rng.uniform(1.73,2.23) if i<9 else rng.uniform(.85,1.28)
        dz = rng.uniform(-1.03,-.29) if i<9 else rng.uniform(.43,1.08)
        root = (*top,h-.06+i*.006)
        crest = (*shift(top,v,.49*spread),h+(.49+.37*dz)+rng.uniform(.08,.35))
        end = (*shift(top,v,spread),h+dz)
        body = trunk if i in (0,1,2,3,9,10) else leaves
        for side in (-1,1):
            edge = (*shift(crest[:2],left(v),side*.142*spread),crest[2]-.21)
            mat = "Fan green" if (i+side)%3 else "Sun leaf"
            for tri in ((root,crest,edge),(crest,end,edge)):
                body.face(mat,*(tri if side==1 else tri[::-1]))
            body.face("Fan shadow",*((root,edge,end) if side==1 else (root,end,edge)))
            # Splits at the drooping outer halves of the fronds.
            for j, t in enumerate((.025,.205,.385,.565)):
                a1 = blend(crest,end,t)
                a2 = blend(edge,end,t)
                b = offset(a2[:2],v,spread*(.18-.045*t),side*(.118-.08*t))
                tip = (*b,a2[2]-.255+.054*t)
                # Scoop each leaflet down so its shaded lower face reads
                # from the crossing without a coincident reverse triangle.
                inside = blend(edge,end,t+.127)
                face = [a1,tip,a2]
                tips.face("Sun leaf" if j%3==0 else "Fan green",
                          *(face if side==1 else face[::-1]))
                face = [a1,tip,inside]
                tips.face("Fan shadow",*(face[::-1] if side==1 else face))


def planter(mass, flowers, p, u, s, rng):
    # A low clipped hedge with scattered flower heads, set directly into
    # the verge. Vary each end rather than repeating identical silhouettes.
    rows = []
    for x in (-1.24,0,1.24):
        q = shift(p,u,x)
        z = max(s.surface(q), s.e.ground(q)+.18)
        h = z+rng.uniform(.43,.57)
        rows.append([(*shift(q,left(u),b),level) for b,level in
                     ((-.24,s.e.ground(q)-.11),(-.32,h-.19),(-.18,h),
                      (.15,h+.022),(.31,h-.16),(.22,s.e.ground(q)-.11))])
    for a,b in zip(rows,rows[1:]):
        for i in range(5):
            mass.face("Hedge" if i!=2 else "Moss",a[i],b[i],b[i+1],a[i+1])
        for i in range(6):
            t = (rng.uniform(.15,.8)+i)/6
            mid = blend(a[2],b[2],t)
            q = shift(mid[:2],left(u),rng.uniform(.012,.31))
            h = mid[2]+rng.uniform(.052,.122)
            ring = disk(q,rng.uniform(.066,.114),5,t)
            for k in range(5):
                flowers.face("Coral" if (k+i)%3 else "Petal red",
                             (*ring[k-1],mid[2]-.038),(*ring[k],mid[2]-.038),(*q,h))
    mass.face("Hedge",*rows[0])
    mass.face("Hedge",*rows[-1][::-1])


def greenery(s):
    e = s.e
    rng = Random(1592)
    for k, v in e.features.items():
        tags = v["tags"]
        if tags.get("amenity")=="parking" or tags.get("man_made")=="pier":
            s.blocks.append(Polygon(e.way(k)))
        elif tags.get("natural")=="tree":
            s.blocks.append(Point(e.node(k)).buffer(1.7))
    forbidden = union_all([*s.blocks, *s.openings])
    taken = []
    palms = [Part(7,t) for t in ("Naos | Palm silhouettes","Mid Inner fronds","Near Divided tips")]
    lights = [Part(6,t) for t in ("Naos | Twin lanterns","Mid Lamp bases","Near Lantern frames")]
    hedges = [Part(7,t) for t in ("Mid Flower beds","Near Coral clusters")]
    counts = dict(median=0, verge=0, lantern=0, planter=0)

    def place(p,u,kind):
        if any(dist(p,other)<3.75 for other in taken):
            return False
        point = Point(p)
        shape = rect(p,u,2.68,.8) if kind=="planter" else point.buffer(.32)
        if forbidden.intersects(shape):
            return False
        if kind=="lantern" and forbidden.intersects(rect(p,u,1.94,.39)):
            return False
        ground = e.ground(p)
        z = max(ground+.3,s.surface(p))
        if kind=="lantern":
            lamp(lights,p,u,z,ground)
        elif kind=="planter":
            planter(*hedges,p,u,s,rng)
        else:
            if kind=="median":
                if not s.islands.contains(shape):
                    return False
                z = rim_height(s,p)-.039
            palm(palms,p,u,z,ground,rng)
        taken.append(p)
        counts[kind]+=1
        return True

    for a,b in PAIRS:
        axis,other = s.axis[a],s.axis[b]
        for d in range(8,int(axis.length)-6,14):
            for delta in (0,2,-2,4,-4):
                q = axis.at(d+delta)
                p = blend(q,other.at(other.project(q)),.5)
                if place(p,axis.tangent(d+delta),"median"):
                    break
    assert counts["median"] > 0
    forbidden = forbidden.union(s.plots)
    for k in AVENUE:
        axis = s.axis[k]
        for kind,initial,step in (("lantern",10,34),("verge",23,34),("planter",16,39)):
            for d in range(initial,int(axis.length)-8, step):
                for delta in (0,2,-2,4,-4):
                    u = axis.tangent(d+delta)
                    p = shift(axis.at(d+delta),left(u),-6.34)
                    if place(p,u,kind):
                        break
    for part in palms+lights+hedges:
        if part.faces:
            part.finish()
    print("FITTINGS",counts)


def model(e):
    e.kit.CREDIT += " Original artwork © Open PTY contributors, CC BY 4.0."
    scene = e.kit.bpy.context.scene
    scene["Credit"] = e.kit.CREDIT
    scene["Survey"] = ("Z1 Isla Naos #1592 | Retained Avenida Amador, both directions. "
                       "OSM crossing and stop nodes. Paint, planting, street lights, "
                       "shelter design and kerb grades estimated. No surface suppression.")
    scene["Plan"] = "naos.plan.json | "+", ".join(
        f"{k} v{e.features[k]['v']}" for k in e.area["refs"])
    assert not e.area["suppress"]
    s = Street(e)
    stops(s)
    crossings(s)
    markings(s)
    check()
    islands(s)
    kerbs(s)
    greenery(s)
    print("PAINT",len(s.paint_clearance),"triangles, clearance",
          round(min(s.paint_clearance),5),round(max(s.paint_clearance),5))
    assert min(s.paint_clearance)>.011 and max(s.paint_clearance)<.034


if __name__=="__main__":
    build(NAME, PLAN, model, PAINT, COLLECTIONS)
