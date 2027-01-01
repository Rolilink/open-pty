# SPDX-License-Identifier: GPL-3.0-or-later
"""Z1 #1592 | Bosque de Naos and Punta Culebra | quick | 2027-01-01.

Original art © 2027 Open PTY contributors, CC BY 4.0. naos.plan.json
© OpenStreetMap contributors, ODbL 1.0, Geofabrik Panama 2026-12-26.
Ground uses the modified Copernicus GLO-30 display lattice, EGM2008.
See SOURCES.md for the separate data and terrain notices.

The approved street and entrance photos show dark, irregular hill canopy,
lighter shade trees and palms, low flowering plants, mown openings and
warm sand. Interior density, tree forms, untagged heights and surface
tones are estimates. The zero-grade Punta wood relies on its mapped land
ring with an inland setback. Indeterminate zero-grade beach and grass
edges stay open. The project display surface is used as supplied.
"""
from collections import Counter
from itertools import pairwise
import json
from math import ceil, cos, dist, floor, sin, tau
from pathlib import Path
from random import Random

from shapely import (LineString, Point, Polygon, constrained_delaunay_triangles,
                     get_parts, prepare, union_all)
from shapely.geometry.polygon import orient

import cinta_host
from cinta import Part, disk, shift, unit
from cinta_host import build, check

NAME = "naosbosque"
PLAN = json.loads(Path(__file__).with_name("naos.plan.json").read_text())
assert PLAN["pin"] == "1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55"
COLLECTIONS = ["Woodland floor | Naos and Punta", "Mown openings",
               "Coastal sand", "Mapped trees", "Estimated woodland",
               "Estimated shade and palms", "Flowering understory"]
FINISHES = {"Ground": (.92, 0), "Vegetation": (.76, 0),
            "Bark": (.85, 0), "Blossoms": (.66, 0)}
COLORS = {
    "Ground": {"Litter": "596443", "Fern floor": "5b6e47", "Humus": "535d40",
               "Lawn": "819953", "Dry lawn": "899855", "Cool lawn": "748d4d",
               "Sand": "c9b088", "Dry sand": "d1b993", "Firm sand": "bea581"},
    "Vegetation": {"Forest shade": "283f28", "Forest": "3b5530", "Forest sun": "4e6639",
                   "Deep green": "2d5037", "Hill olive": "526638", "Young leaf": "637a45",
                   "Shade crown": "416340", "Canopy light": "65854e", "Palm green": "56743e",
                   "Palm light": "879553", "Palm shade": "365439", "Understory": "496d3f"},
    "Bark": {"Trunk": "665c47", "Grey bark": "777263", "Palm stem": "8c8371",
             "Palm sheath": "647245", "Branch": "5b5545"},
    "Blossoms": {"Coral": "cb5546", "Vermilion": "ac4336", "Warm tip": "df7251"},
}
PAINT = {label: (group, color) for group, palette in COLORS.items()
         for label, color in palette.items()}
# The median polygons follow the paired alignments used by the road owner.
PAIRS = (("w661298078", "w661298079"), ("w661298076", "w661285146"),
         ("w168306100", "w661298075"))
CIRCLES = (("w700669421", "w700669422", "w661298077", "w700671803"),
           ("w700669423", "w700669424", "w661298074", "w700671802"))
PUNTA_WOOD = "w225912334"
GRID = .0001
LIFT = .028


def polygons(shape):
    return (p for p in get_parts(shape) if p.geom_type == "Polygon" and p.area > 1e-6)


def reserve(e):
    masks = {}
    for key, entry in e.features.items():
        tags = entry["tags"]
        pts = [e.local(p) for p in entry["points"]]
        highway = tags.get("highway")
        if len(pts) == 1:
            if highway == "bus_stop":
                masks[key] = ("stop", Point(pts[0]).buffer(14))
            elif highway in ("crossing", "street_lamp") or tags.get("entrance"):
                masks[key] = ("node", Point(pts[0]).buffer(5))
            continue
        if key in PLAN["widths"]:
            width = PLAN["estimatedWidths"].get(key, PLAN["widths"][key])
            path = highway in ("cycleway", "footway", "path", "steps")
            margin = 1.3 if path else 4.15
            # End overlaps in the tile road mesh extend .09 of its width.
            segment_masks = []
            for a, b in pairwise(pts):
                if a == b:
                    continue
                u = unit(a, b)
                segment_masks.append(LineString([shift(a,u,-.09*width), shift(b,u,.09*width)])
                                     .buffer(width/2, cap_style="flat"))
            masks[key] = ("path" if path else "road",
                          union_all([*segment_masks, LineString(pts).buffer(width/2)]).buffer(margin))
        elif highway:
            masks[key] = ("path", LineString(pts).buffer(2.6))
        elif "building" in tags or "building:part" in tags:
            masks[key] = ("roof", Polygon(pts).buffer(0).buffer(2))
        elif (tags.get("amenity") == "parking" or tags.get("leisure") in ("park", "swimming_pool")
              or tags.get("man_made") in ("pier", "breakwater", "storage_tank")):
            masks[key] = ("site", Polygon(pts).buffer(0).buffer(1.3))
        elif "barrier" in tags:
            masks[key] = ("barrier", LineString(pts).buffer(.8))
    for i, (a, b) in enumerate(PAIRS):
        masks[f"pair{i}"] = ("median", Polygon(e.way(a)+e.way(b)).buffer(0))
    for i, circle in enumerate(CIRCLES):
        rim = Polygon([p for k in circle for p in e.way(k)]).buffer(0)
        masks[f"circle{i}"] = ("median", rim)
    # The park owner's small grass plot extends beyond the formal park.
    masks["w1350910036"] = ("site", Polygon(e.way("w1350910036")).buffer(1.3))
    totals = Counter(kind for kind, _ in masks.values())
    assert totals["stop"] == 5
    combined = union_all([shape for _, shape in masks.values()], grid_size=GRID)
    print("EXCLUSIONS", dict(sorted(totals.items())))
    return combined, masks


def dry_piece(triangle, height, minimum):
    """Clip a display triangle to the supported side of a grade contour."""
    pts = []
    for a, b, za, zb in zip(triangle, triangle[1:]+triangle[:1], height, height[1:]+height[:1]):
        if za >= minimum:
            pts.append(a)
        if (za < minimum) != (zb < minimum):
            t = (minimum-za)/(zb-za)
            pts.append((a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])))
    return Polygon(pts) if len(pts)>2 else Polygon()


def tint(x, y, palette, seed):
    # Broad, broken color transitions follow slope-scale patches.
    wave = sin(x*.078+y*.041+seed)+.55*sin(y*.15-x*.083)
    return palette[0] if abs(wave)<.48 else palette[1 if wave>0 else 2]


def drape(e, part, shape, key, kind):
    palette = {"wood": ("Litter","Fern floor","Humus"),
               "grass": ("Lawn","Dry lawn","Cool lawn"),
               "sand": ("Sand","Dry sand","Firm sand")}[kind]
    # Local origin is a multiple of 5 in both axes. In north-positive
    # coordinates the viewer's diagonal runs southwest to northeast.
    assert all(v % 5 == 0 for v in e.area["base"])
    threshold = {"wood": .24, "grass": .18, "sand": .16}[kind]
    if key == PUNTA_WOOD:
        threshold = -.001
    prepare(shape)
    xmin, ymin, xmax, ymax = shape.bounds
    area = 0
    for x in range(5*floor(xmin/5), ceil(xmax), 5):
        for y in range(5*floor(ymin/5), ceil(ymax), 5):
            a, b, c, d = (x,y),(x+5,y),(x+5,y+5),(x,y+5)
            color = tint(x+2.5,y+2.5,palette,int(key[1:])%11)
            for triangle in ((a,b,c),(a,c,d)):
                cell = Polygon(triangle)
                if not shape.intersects(cell):
                    continue
                dry = dry_piece(triangle, tuple(map(e.ground, triangle)), threshold)
                if dry.is_empty:
                    continue
                for poly in polygons(shape.intersection(dry, grid_size=GRID)):
                    for face in get_parts(constrained_delaunay_triangles(poly)):
                        if face.area < .00006:
                            continue
                        ring = list(orient(face).exterior.coords)[:-1]
                        assert len(ring) == 3
                        part.face(color, *((*p,e.ground(p)+LIFT) for p in ring))
                        area += face.area
    return area


def ground_cover(e, exclusion):
    rows = []
    for key in e.area["refs"]:
        tags = e.features[key]["tags"]
        if key.startswith("n"):
            continue
        kind = {"wood": "wood", "beach": "sand"}.get(tags.get("natural"), "grass")
        rows.append((key, kind, Polygon(e.way(key)).buffer(0)))
    # Sand first, then grass clearings, then woodland between the openings.
    claimed = exclusion
    woodland = {}
    for kind, group in (("sand",3), ("grass",2), ("wood",1)):
        for key, category, raw in rows:
            if category != kind:
                continue
            inland = raw.buffer(-3 if key == PUNTA_WOOD else -.45 if kind == "sand" else 0)
            clipped = inland.difference(claimed, grid_size=GRID)
            assert clipped.intersection(exclusion).area < .02
            part = Part(group, f"{key} | {kind.title()} on display grade")
            area = drape(e, part, clipped, key, kind) if not clipped.is_empty else 0
            print("RING", key, kind, f"raw={raw.area:.1f}",
                  f"clear={clipped.area:.1f}", f"draped={area:.1f}", f"faces={len(part.faces)}")
            if part.faces:
                part.finish()
            if kind == "wood":
                woodland[key] = clipped
            claimed = union_all([claimed, raw], grid_size=GRID)
    return woodland, union_all([raw for _, kind, raw in rows if kind == "sand"]).buffer(.55)


def ring(center, radius, sides, phase, z):
    return [(*p,z) for p in disk(center, radius, sides, phase)]


def join_levels(part, low, high, colors, phase=0):
    for i in range(len(low)):
        part.face(colors[(i+phase)%len(colors)], low[i-1],low[i],high[i],high[i-1])


def trunk(e, part, xy, h, radius, lean, phase, palm=False):
    z = e.ground(xy)
    sides = 4
    bottom = [(*p,e.ground(p)-.055) for p in disk(xy,radius,sides,phase)]
    top = ring(lean,radius*(.46 if palm else .25),sides,phase,z+h)
    colors = ("Palm stem","Grey bark") if palm else ("Trunk","Grey bark","Branch")
    join_levels(part,bottom,top,colors)
    part.face(colors[0],*top)


def crown(part, center, z, r, h, colors, rng, sides=6):
    """Two broken rings and skewed poles give an opaque, faceted crown."""
    phase = rng.random()*tau
    waist = []
    for i in range(sides):
        angle = phase+tau*i/sides
        direction = (cos(angle),sin(angle))
        f = rng.uniform(.77,1)
        waist.append((*shift(center,direction,r*f),z+h*rng.uniform(.49,.68)))
    apex = (*shift(center,(cos(phase),sin(phase)),r*.19),z+h)
    keel = (*center,z)
    for i in range(sides):
        dark, middle, light = colors
        part.face(dark if i%3 else middle,waist[i],waist[i-1],keel)
        part.face(light if i%3 else middle,waist[i-1],waist[i],apex)


def frond(part, root, angle, length, rise, fan=False, coarse=False):
    u = (cos(angle),sin(angle))
    v = (-u[1],u[0])
    x, y, z = root
    prev = None
    profile = ((0,.027,0),(.28,.16,.14),(.60,.31,.11),(.83,.23,-.021),
               (1,.009,-.21)) if fan else (
               (0,.022,0),(.31,.098,.18),(.65,.128,.16),(.87,.084,.02),(1,.007,-.22))
    for run, flare, bend in (profile[::2] if coarse else profile):
        center = shift((x,y),u,run*length)
        w = flare*length
        h = z+bend*length+rise*run
        row = ((*shift(center,v,-w),h-w*.38),(*center,h),(*shift(center,v,w),h-w*.53))
        if prev:
            a,b,c = prev
            l,m,r = row
            part.face("Palm green",a,l,m,b)
            part.face("Palm light",b,m,r,c)
        prev = row


class Planting:
    def __init__(self, e, exclusion, sand, masks):
        self.e = e
        self.masks = masks
        self.exclusion = union_all([exclusion,sand], grid_size=GRID)
        prepare(self.exclusion)
        self.rng = Random(1592)
        self.trees = []
        self.counts = Counter()
        self.parts = {}
        self.gaps = {}
        self.limits = []

    def part(self, group, label):
        index = (group,label)
        if index not in self.parts:
            self.parts[index] = Part(group,label)
        return self.parts[index]

    def clear_radius(self, xy):
        return Point(xy).distance(self.exclusion)

    def tree(self, xy, h, r, style, key, phase, group):
        assert self.clear_radius(xy) >= r
        rng = Random(f"1592|{xy[0]:.2f}|{xy[1]:.2f}")
        z = self.e.ground(xy)
        is_palm = style in ("fan palm","arched palm")
        stem_h = h*(.82 if is_palm else .67)
        lean = shift(xy,(cos(phase),sin(phase)),r*.13)
        base = self.part(group, key)
        middle = self.part(group, "Mid "+key+" | Secondary crowns and fronds")
        near = self.part(group, "Near "+key+" | Leaf tips and boughs")
        trunk(self.e,base,xy,stem_h,min(r*.24,h*(.039 if is_palm else .054)),lean,phase,is_palm)
        if is_palm:
            root = (*lean,z+stem_h)
            fan = style == "fan palm"
            for i in range(5):
                angle = phase+i*tau/5
                frond(base,root,angle,r*.83,(h-stem_h)*(.68 if i%2 else .47),fan,coarse=True)
            for i in range(3):
                frond(middle,(*lean,z+stem_h-.09),phase+.38+i*tau/3,r*.73,
                      (h-stem_h)*.24,fan)
            tip = (*shift(lean,(cos(phase),sin(phase)),r*.19),z+h)
            spear = ring(lean,r*.085,4,phase,z+stem_h-.10)
            for i,a in enumerate(spear):
                base.face("Palm shade" if i%2 else "Palm light",spear[i-1],a,tip)
            for i in range(3):
                u = cos(phase+i*tau/3),sin(phase+i*tau/3)
                center = shift(lean,u,r*.16)
                frond(near,(*center,z+stem_h+.02),phase+.64+i*tau/3,r*.36,
                      (h-stem_h)*.14,fan,coarse=True)

        else:
            shades = (("Forest shade","Forest","Forest sun"), ("Deep green","Hill olive","Young leaf"),
                      ("Deep green","Shade crown","Canopy light"))
            colors = shades[2 if style=="shade" else rng.randrange(2)]
            crown(base,lean,z+h*.49,r*.80,h*.51,colors,rng)
            for i in range(1 if style=="forest" else 2):
                angle = phase+i*2.7
                center = shift(xy,(cos(angle),sin(angle)),r*(.44+i*.10))
                crown(middle,center,z+h*(.39+i*.07),r*.44,h*.43,colors,rng,5)
            for i in range(2):
                angle = phase+.95+i*2.82
                u = cos(angle),sin(angle)
                center = shift(xy,u,r*.58)
                origin = shift(xy,u,r*.075)
                start = ring(origin,r*.091,4,angle,z+h*.40)
                end = ring(center,r*.028,4,angle,z+h*.62)
                join_levels(near,start,end,("Branch",))
                crown(near,center,z+h*.60,r*.31,h*.25,colors,rng,5)
        self.trees.append((xy,r))
        self.limits.append((z,h))
        self.counts[style] += 1

    def mapped(self):
        tagged = 0
        for key in self.e.area["refs"]:
            f = self.e.features[key]
            if f["tags"].get("natural") != "tree":
                continue
            xy = self.e.node(key)
            available = self.clear_radius(xy)
            if available < .75:
                site = Point(xy)
                self.gaps[key] = ",".join(k for k, (_, mask) in self.masks.items()
                                          if mask.distance(site)<.75) or "beach edge"
                continue
            t = f["tags"]
            h = float(t["height"]) if "height" in t else self.rng.uniform(4.8,9.8)
            style = self.rng.choice(("shade","shade","fan palm","arched palm"))
            r = min(h*(.30 if style=="shade" else .34),available-.12)
            self.tree(xy,h,r,style,f"{key} v{f['v']} | {style}",self.rng.random()*tau,4)
            tagged += 1
            print("TREE",key, f"ground={self.e.ground(xy):.5f}",f"height={h:.5f}", style)
        return tagged

    def estimated(self, wood):
        for key, shape in wood.items():
            fit = shape.difference(self.exclusion,grid_size=GRID)
            if fit.is_empty:
                continue
            prepare(fit)
            rng = self.rng
            x0,y0,x1,y1 = fit.bounds
            step = 11 if key == PUNTA_WOOD else 12
            before = len(self.trees)
            for i in range(floor(x0/step),ceil(x1/step)):
                for j in range(floor(y0/step),ceil(y1/step)):
                    xy = ((i+rng.uniform(.12,.88))*step,(j+rng.uniform(.12,.88))*step)
                    site = Point(xy)
                    if not fit.contains(site):
                        continue
                    edge = fit.boundary.distance(site)
                    g = self.e.ground(xy)
                    if edge < 2 or (key != PUNTA_WOOD and g < .35):
                        continue
                    # Retain open sightlines and irregular holes within the wood.
                    density = sin(xy[0]*.078)+cos(xy[1]*.064)
                    if rng.random() < (.33 if density < -.6 else .06):
                        continue
                    h = rng.uniform(9,16) if edge>8 and density>-.45 else rng.uniform(5,10.5)
                    r = min(edge-.14,h*rng.uniform(.28,.41))
                    if any(dist(xy,p)<max(3.5,.65*(r+s)) for p,s in self.trees):
                        continue
                    style = ("forest" if edge>5.5 else
                             rng.choice(("shade","shade","fan palm","arched palm")))
                    sector = f"{key} | {'Hill' if edge>8 else 'Fringe'}"
                    self.tree(xy,h,r,style,sector,rng.random()*tau,5 if style=="forest" else 6)
                    if edge<11 and rng.random()<.62:
                        self.flowers(xy,fit,key)
            print("ESTIMATED",key,len(self.trees)-before)

    def flowers(self, xy, fit, key):
        rng = self.rng
        angle = rng.random()*tau
        center = shift(xy,(cos(angle),sin(angle)),rng.uniform(2.2,3.2))
        if (not fit.covers(Point(center).buffer(.85))
                or any(dist(center,p)<1.25 for p,_ in self.trees)):
            return
        z = self.e.ground(center)+LIFT
        h = rng.uniform(.42,.83)
        radius = rng.uniform(.48,.72)
        label = f"{key} | Flowering fringe"
        base = self.part(7,label)
        near = self.part(7,"Near "+label)
        trunk(self.e,base,center,h*.48,.075,center,angle)
        crown(base,center,z,radius,h,("Deep green","Understory","Young leaf"),rng,5)
        for i in range(5):
            angle += tau/5
            p = shift(center,(cos(angle),sin(angle)),radius*rng.uniform(.32,.61))
            level = z+h*rng.uniform(.76,.96)
            rim = ring(p,.092,4,angle,level)
            tip = (*p,level+.09)
            color = ("Coral","Vermilion","Warm tip")[i%3]
            bottom = (*center,z+h*.31)
            for j in range(4):
                near.face("Understory",rim[j],rim[j-1],bottom)
                near.face(color,rim[j-1],rim[j],tip)
        self.counts["flowers"] += 1

    def finish(self):
        for part in self.parts.values():
            if part.faces:
                part.finish()


def model(e):
    assert not e.area["suppress"]
    e.kit.CREDIT += " Original artwork © 2027 Open PTY contributors, CC BY 4.0."
    scene = e.kit.bpy.context.scene
    scene["Credit"] = e.kit.CREDIT
    scene["Survey"] = ("Z1 Isla Naos #1592 | Quick terrain and vegetation context. "
                       "Tagged tree positions and heights where clearance permits. "
                       "Canopy forms, interior spacing, grass and sand tones estimated. "
                       "Zero-grade Punta woodland uses the interior mapped land ring.")
    scene["Plan"] = "naos.plan.json | "+", ".join(f"{k} v{e.features[k]['v']}" for k in e.area["refs"])
    scene["City origin (east, south)"] = e.area["base"]
    exclusion, masks = reserve(e)
    wood, sand = ground_cover(e, exclusion)
    check()
    planting = Planting(e,exclusion,sand,masks)
    tagged = planting.mapped()
    planting.estimated(wood)
    planting.finish()
    scene["Tagged tree clearance holds"] = ", ".join(planting.gaps)
    print("PLANTING",dict(planting.counts),"tagged",tagged,"omitted",planting.gaps)
    print("TREE GROUND / HEIGHT RANGE",
          [tuple(round(i,5) for i in (min(v),max(v))) for v in zip(*planting.limits)])
    assert len(planting.trees) == sum(v for k,v in planting.counts.items() if k != "flowers")
    for label, eye, target, lift in (
        ("Overview",(-1755,5680),(-1260,6125),150),
        ("Calzada approach",(-1446.65,5832.09),(-1438,5902),1.7),
        ("Culebra gate",(-1098.81,6194.46),(-1087.4,6204.67),1.65),
        ("Culebra track to wood",(-988.13,6334.21),(-967.48,6401.56),1.7),
    ):
        xyz = lambda p,h: (*p,round(e.ground(e.local(p))+h,3))
        print("CAMERA",label,xyz(eye,lift),xyz(target,4 if lift>10 else 1.4))


if __name__ == "__main__":
    cinta_host.PAINT = {}
    cinta_host.kit.GROUPS = FINISHES
    build(NAME, PLAN, model, PAINT, COLLECTIONS)
