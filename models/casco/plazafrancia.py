"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/plazafrancia.py."""
from collections import Counter
from math import acos, atan2, cos, dist, hypot, pi, radians, sin, sqrt, tau
from pathlib import Path
import json

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Plaza de Francia"
PLAN = json.loads((HERE/"plazafrancia.plan.json").read_text())
LEVEL, HALF, FLOOR = PLAN["levels"], PLAN["halfWidths"], PLAN["floor"]
HEIGHT = LEVEL["top"]
BAND, COURT = LEVEL["band"], LEVEL["sunken"]
INNER, RADIUS = FLOOR["inner"]["centre"], FLOOR["inner"]["radius"]
# sRGB finishes. Share surface properties across colour variations on export.
# Every scene uses these four group names. Glass holds the smooth plates here.
FINISHES = {
    "Concrete": (.84, 0, {"Stone":"86705a", "Plinth":"a9a59d", "Court":"b9b0a6", "Strip":"b3ada0",
                          "Joint":"cdbd9f", "Seam":"968d83", "Brick":"a0604c"}),
    "Paint": (.7, 0, {"White":"f1f0ea", "Marble":"ddd6cf"}),
    "Metal": (.45, .35, {"Bronze":"3d4a45", "Verdigris":"6f9484"}),
    "Glass": (.5, 0, {"Dark":"2c2f30", "Tan":"a98358"}),
}
materials = {}


def paint(name, rgba, batch):
    rough, metallic, _ = FINISHES[batch]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.roughness = rough
    mat.metallic = metallic
    mat["finish"] = batch
    mat.use_backface_culling = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metallic
    return mat


def check_active():
    if (ROOT / ".cache/PAUSE").exists():
        raise RuntimeError("Open PTY paused")


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.name = NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    scene.unit_settings.scale_length = 1
    scene["origin_lat_lon"] = [PLAN["origin"]["lat"], PLAN["origin"]["lon"]]
    scene["survey"] = ("OSM contributors, ODbL 1.0. Positions from mapped nodes. "
                       "See plazafrancia.plan.json and plazafrancia.sources.json for sources and estimates.")
    scene["datum"] = (f"Terrain sample at 0. X east, Y north, Z up. {HEIGHT} m estimated height. "
                      "Every height and width is an estimate. Plain markers stand in for the sculptures.")
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 38
                view.region_3d.view_location = (0, 2, 5)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


class Part:
    def __init__(self, group, name, material):
        self.group, self.name, self.material = group, name, material
        self.verts, self.faces = [], []

    def loft(self, rings, loop=False):
        """Join equal rings into one closed solid. A single point closes to a tip."""
        starts = []
        for ring in rings:
            starts.append(len(self.verts))
            self.verts.extend(Vector(p) for p in ring)
        for k in range(len(rings) if loop else len(rings)-1):
            j = (k+1) % len(rings)
            a, b, m, n = starts[k], starts[j], len(rings[k]), len(rings[j])
            for i in range(max(m, n)):
                u = (i+1) % max(m, n)
                if m == 1:
                    self.faces.append((a, b+u, b+i))
                elif n == 1:
                    self.faces.append((a+i, a+u, b))
                else:
                    self.faces.append((a+i, a+u, b+u, b+i))
        if not loop:
            for start, ring in ((starts[0],rings[0]), (starts[-1],rings[-1])):
                if len(ring) > 1:
                    self.faces.append(tuple(range(start, start+len(ring))))

    def stack(self, shape, *sections):
        """Loft a plan shape through (size, height) sections."""
        self.loft([at(shape(size), z) for size, z in sections])

    def pierced(self, low, high, hole, z0, z1):
        """Slab with a hole. The rings run anticlockwise around the hole."""
        n, m, base = len(low), len(hole), len(self.verts)
        self.verts.extend(Vector(p) for p in at(low,z0)+at(high,z1)+at(hole,z0)+at(hole,z1))
        turn = min(range(m), key=lambda j: dist(low[0],hole[j]))
        i = j = 0
        while i < n or j < m:
            a, b = low[i % n], hole[(turn+j) % m]
            step = i < n and (j == m or dist(low[(i+1) % n],b) <= dist(a,hole[(turn+j+1) % m]))
            tri = [i % n, (i+1) % n] if step else [i % n]
            inside = [(turn+j) % m] if step else [(turn+j+1) % m, (turn+j) % m]
            for outer, inner, ring in ((base, base+2*n, low), (base+n, base+2*n+m, high)):
                p = [ring[k] for k in tri] + [hole[k] for k in inside]
                area = (p[1][0]-p[0][0])*(p[2][1]-p[0][1]) - (p[1][1]-p[0][1])*(p[2][0]-p[0][0])
                assert area > 1e-4, "Fold in the floor"
                self.faces.append(tuple([outer+k for k in tri] + [inner+k for k in inside]))
            i, j = i+step, j+(not step)
        for start, count in ((base,n), (base+2*n,m)):
            for k in range(count):
                u = (k+1) % count
                self.faces.append((start+k, start+u, start+u+count, start+k+count))

    def finish(self, smooth=0):
        mesh = bpy.data.meshes.new(self.name)
        centre = sum(self.verts, Vector((0,0,0))) / len(self.verts)
        mesh.from_pydata([v-centre for v in self.verts], [], self.faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        if smooth:
            # Shade round forms evenly. Corners above this angle stay crisp.
            mesh.shade_smooth()
            mesh.set_sharp_from_angle(angle=radians(smooth))
        mesh.update()
        mesh.materials.append(materials[self.material])
        obj = bpy.data.objects.new(self.name, mesh)
        self.group.objects.link(obj)
        obj.matrix_world = Matrix.Translation(centre)


# Plan shapes. Pairs are east, north.
def at(points, z):
    return [(x, y, z) for x, y in points]


def ring(centre, radius, n):
    return [(centre[0]+radius*cos(tau*i/n), centre[1]+radius*sin(tau*i/n)) for i in range(n)]


def square(s):
    return [(-s,-s), (s,-s), (s,s), (-s,s)]


def octagon(size):
    a, k = size
    return [(a,-k), (a,k), (k,a), (-k,a), (-a,k), (-a,-k), (-k,-a), (k,-a)]


def between(a, b, t):
    return a+(b-a)*t


# A vertical face seen from outside. t runs right, d outward, h up.
# Its reach follows the taper of the solid behind it.
def facade(centre, bearing, reach):
    a = radians(bearing)
    def place(t, d, h):
        out = reach(h)+d
        return (centre[0]+out*sin(a)-t*cos(a), centre[1]+out*cos(a)+t*sin(a), h)
    return place


def panel(part, F, t0, t1, h0, h1, depth, sink=.04):
    part.loft([[F(t,d,h) for t,h in ((t0,h0),(t1,h0),(t1,h1),(t0,h1))] for d in (-sink,depth)])


def border(part, F, loops, depth, sink=.04):
    """Raised frame between an outer and an inner outline of (t, h) points."""
    outer, inner = loops
    part.loft([[F(t,d,h) for t,h in line] for line, d in
               ((outer,-sink), (outer,depth), (inner,depth), (inner,-sink))], loop=True)


def frame(part, F, t, h0, h1, width, depth):
    border(part, F, [[(-t+w,h0+w), (t-w,h0+w), (t-w,h1-w), (-t+w,h1-w)] for w in (0,width)], depth, .02)


# The wall's mapped inner edge, drawn from its east end round the south.
def wall_edge():
    line, gap = FLOOR["wall"]["en"], FLOOR["wall"]["inset"]
    edges = []
    for (a,b), (c,d) in zip(line, line[1:]):
        n = hypot(c-a, d-b)
        # Right-hand side of the direction of travel is the plaza.
        edges.append((a+gap*(d-b)/n, b-gap*(c-a)/n, (c-a)/n, (d-b)/n))
    def meet(p, q):
        x, y, u, v = p
        s, t, k, m = q
        r = ((s-x)*m-(t-y)*k)/(u*m-v*k)
        return (x+r*u, y+r*v)
    return edges, [meet(p,q) for p, q in zip(edges, edges[1:])]


def north_edge(lean, steps):
    """Outer kerb line, from the east end of the wall to the west end.

    The outer circle misses both ends of the wall. Straight runs leave it at
    a tangent and close the gaps without a corner.
    """
    (cx,cy), r = FLOOR["outer"]["centre"], FLOOR["outer"]["radius"]-lean
    edges, _ = wall_edge()
    ends, turns = [], []
    for (x,y,u,v), (_,n), side in ((edges[0],FLOOR["wall"]["en"][0],1),
                                   (edges[-1],FLOOR["wall"]["en"][-1],-1)):
        n -= lean
        ends.append((x+(n-y)/v*u, n))
        e, f = ends[-1][0]-cx, n-cy
        turns.append(atan2(f, e) + side*acos(r/hypot(e, f)))
    # A vertex due north gives every detail level the same bounds.
    angles = ([between(turns[0],pi/2,i/steps) for i in range(steps)] +
              [between(pi/2,turns[1],i/steps) for i in range(steps+1)])
    return [ends[0]] + [(cx+r*cos(a), cy+r*sin(a)) for a in angles] + [ends[1]]


def outline(lean, steps):
    _, corners = wall_edge()
    return north_edge(lean, steps) + corners[::-1]


def floor():
    g = collection("01 | Raised floor")
    slab = Part(g,"Pedestal strip slab","Strip")
    # The hidden edge of the hole stays coarse. The kerb ring covers it.
    hole = ring(INNER, (RADIUS+.02)/cos(pi/16), 16)
    # Lean the outer side in by 4 cm so the kerb stands proud of it.
    slab.pierced(outline(0,7), outline(.04,7), hole, 0, BAND)
    slab.finish()
    court = Part(g,"Sunken round court","Court")
    # Runs under the slab, so no gap opens where the hole has corners.
    court.stack(lambda r: ring(INNER,r,10), *[((RADIUS+.155)/cos(pi/10),z) for z in (.1,COURT)])
    court.finish()

    kerb = Part(g,"Mid Outer kerb","White")
    lines = [north_edge(w,14) for w in (0,FLOOR["outer"]["kerb"])]
    for line in lines:
        line[0] = (line[0][0]+.015, line[0][1])
        line[-1] = (line[-1][0]-.015, line[-1][1])
    kerb.loft([[(*p,0), (*p,BAND+.01), (*q,BAND+.01), (*q,0)] for p, q in zip(*lines)])
    kerb.finish(40)
    rim = Part(g,"Mid Inner kerb ring","White")
    circles = [ring(INNER,RADIUS+w,40) for w in (0,FLOOR["inner"]["kerb"])]
    rim.loft([at(c,z) for c, z in ((circles[0],.3), (circles[0],BAND+.01),
                                  (circles[1],BAND+.01), (circles[1],.3))], loop=True)
    rim.finish(40)

    # A regular pattern of our own. The photos show joints fanning from the
    # obelisk and one ring about halfway across the court.
    def reach(a):
        along = INNER[0]*cos(a)+INNER[1]*sin(a)
        across = INNER[0]*sin(a)-INNER[1]*cos(a)
        return along+sqrt(RADIUS**2-across**2)
    seams = Part(g,"Near Court radial joints","Seam")
    for i in range(24):
        a = tau*i/24
        seams.loft([[(r*cos(a)-s*sin(a), r*sin(a)+s*cos(a), z) for s, z in
                     ((-.01,COURT-.05), (.01,COURT-.05), (.01,COURT+.012), (-.01,COURT+.012))]
                    for r in (FLOOR["platform"]["radius"]-.05, reach(a)+.05)])
    seams.finish()
    arc = Part(g,"Near Court ring joint","Seam")
    middle = 5.0
    angles = [a for a in (tau*i/360 for i in range(-90,270,5)) if reach(a) > middle-.04]
    arc.loft([[(r*cos(a), r*sin(a), z) for r, z in
               ((middle-.01,COURT-.05), (middle+.01,COURT-.05),
                (middle+.01,COURT+.02), (middle-.01,COURT+.02))] for a in angles])
    arc.finish(40)


def verge():
    """Brick paving outside the kerb, eased down to the flat terrain.

    The real paving is level. The project ground lies below the paths the
    viewer draws, so this strip hides most of that step.
    """
    (cx,cy), radius = FLOOR["outer"]["centre"], FLOOR["outer"]["radius"]+FLOOR["verge"]["width"]
    line = north_edge(.08,7)
    pairs = []
    for x, y in line[1:-1]:
        reach = radius/hypot(x-cx, y-cy)
        pairs.append(((x,y), (cx+(x-cx)*reach, cy+(y-cy)*reach)))
    # Narrow to a point against the wall ends.
    for index, (x,y), side in ((0,line[0],-1), (len(pairs)+1,line[-1],1)):
        x += side*.17
        pairs.insert(index, ((x,y), (x,y+.2)))
    strip = Part(bpy.data.collections["01 | Raised floor"],"Brick verge","Brick")
    strip.loft([[(*p,0), (*p,FLOOR["verge"]["high"]), (*q,0)] for p, q in pairs])
    strip.finish()


def dado(h):
    top = (HALF["dado"]+HALF["frieze"])/2
    return between(HALF["dado"], top, (h-LEVEL["mouldTop"])/(LEVEL["friezeFoot"]-LEVEL["mouldTop"]))


def base():
    g = collection("02 | Platform and base")
    radius, lip = FLOOR["platform"]["radius"], FLOOR["platform"]["rim"]
    disc = Part(g,"Round platform","Plinth")
    disc.stack(lambda r: ring((0,0),r,16), (radius-.015,.3), (radius-.015,LEVEL["platform"]))
    disc.finish(40)
    rim = Part(g,"Mid Platform rim","White")
    circles = [ring((0,0),r,40) for r in (radius,radius-lip)]
    top = LEVEL["platform"]+.02
    rim.loft([at(c,z) for c, z in ((circles[0],.3), (circles[0],top), (circles[1],top), (circles[1],.3))], loop=True)
    rim.finish(40)
    # Fills the round edge that the 16-sided disc below leaves open.
    cover = Part(g,"Mid Platform top","Plinth")
    cover.stack(lambda r: ring((0,0),r,40), (radius-.02,.3), (radius-.02,LEVEL["platform"]+.01))
    cover.finish(40)
    a, k = FLOOR["plinth"]["half"], FLOOR["plinth"]["corner"]
    step = Part(g,"Eight-sided plinth","White")
    step.stack(octagon, ((a,k),.45), ((a,k),LEVEL["plinthEdge"]))
    step.finish()
    slope = Part(g,"Plinth sloping top","Plinth")
    b = HALF["block"]-.01
    slope.stack(octagon, ((a-.03,k-.012),LEVEL["plinthEdge"]-.01), ((b,b-.2),LEVEL["baseFoot"]))
    slope.finish()

    body = Part(g,"Base volumes","White")
    body.stack(square, (HALF["block"],LEVEL["plinthEdge"]+.03), (HALF["block"],LEVEL["blockTop"]))
    body.stack(square, (1.04,LEVEL["blockTop"]-.03), (.95,LEVEL["mouldTop"]-.01))
    low, high = LEVEL["mouldTop"]-.03, LEVEL["friezeFoot"]+.02
    body.stack(square, (dado(low),low), (dado(high),high))
    body.stack(square, (HALF["frieze"],LEVEL["friezeFoot"]-.02), (HALF["frieze"],LEVEL["corniceFoot"]+.03))
    crown = HALF["cornice"]
    # Flat band, then a flared crown whose top slopes up to the seat block.
    body.stack(square, (crown-.09,LEVEL["corniceFoot"]), (crown-.09,LEVEL["corniceFoot"]+.085),
               (crown,LEVEL["corniceTop"]-.035), (crown,LEVEL["corniceTop"]),
               (HALF["seat"]-.02,LEVEL["corniceTop"]+.055))
    body.stack(square, (HALF["seat"],LEVEL["corniceTop"]), (HALF["seat"],LEVEL["shaftFoot"]))
    body.finish()

    trim = Part(g,"Mid Base mouldings","White")
    z, m = LEVEL["blockTop"], HALF["mould"]
    trim.stack(square, (1.08,z-.02), (1.08,z+.045), (1.055,z+.06), (1.055,z+.08),
               (m+.02,z+.155), (m,z+.17), (m,LEVEL["mouldTop"]))
    trim.stack(square, (.927,LEVEL["friezeFoot"]-.025), (.927,LEVEL["friezeFoot"]+.012))
    z = LEVEL["friezeTop"]
    trim.stack(square, (.9,z-.01), (.915,z+.02), (.945,z+.08), (.985,z+.14))
    z = LEVEL["corniceFoot"]
    trim.stack(square, (crown-.065,z+.075), (crown-.065,z+.1))
    trim.finish()

    faces = [facade((0,0),bearing,dado) for bearing in (0,90,180,270)]
    sill, head = LEVEL["panelSill"], LEVEL["panelHead"]
    frames = Part(g,"Near Panel frames","White")
    for F in faces:
        frame(frames, F, .6, sill-.05, head+.06, .05, .045)
        frame(frames, F, .555, sill-.005, head+.015, .035, .025)
    frames.finish()
    middle = (sill+head)/2
    plates = Part(g,"Mid Dark plates","Dark")
    for F, (width, height) in zip(faces, (NORTH_PLATE,EAST_PLATE)):
        panel(plates, F, -width/2, width/2, middle-height/2, middle+height/2, .03)
    plates.finish()
    # Its west edge lines up with the plate above.
    note = Part(g,"Mid Tan plate","Tan")
    right = NORTH_PLATE[0]/2
    panel(note, faces[0], right-TAN_PLATE[0], right, sill-.065-TAN_PLATE[1], sill-.065, .025)
    note.finish()

    z0, z1 = LEVEL["friezeFoot"], LEVEL["friezeTop"]
    discs = Part(g,"Near Frieze discs","White")
    flutes = Part(g,"Near Frieze fluted blocks","White")
    for bearing in (0,90,180,270):
        F = facade((0,0),bearing,lambda h: HALF["frieze"])
        for t in (-.5,0,.5):
            discs.loft([[F(t+r*cos(tau*i/16),d,(z0+z1)/2+.005+r*sin(tau*i/16)) for i in range(16)]
                        for r, d in ((.15,-.03), (.15,.022), (.135,.042))])
        for t in (-.75,-.25,.25,.75):
            panel(flutes, F, t-.085, t+.085, z0+.03, z1-.025, .012)
            for i in range(4):
                c = t+(i-1.5)*.044
                panel(flutes, F, c-.013, c+.013, z0+.045, z1-.04, .028)
            panel(flutes, facade((0,0),bearing,dado), t-.085, t+.085, z0-.06, z0-.02, .012)
    discs.finish(40)
    flutes.finish()


# Plate sizes, width by height. Estimated from the two solved photo cameras.
NORTH_PLATE, EAST_PLATE, TAN_PLATE = (.95,.8), (.96,.76), (.75,.23)


def shaft(h):
    return between(HALF["shaftFoot"], HALF["shoulder"],
                   (h-LEVEL["shaftFoot"])/(LEVEL["shoulder"]-LEVEL["shaftFoot"]))


def obelisk():
    g = collection("03 | Shaft and finial")
    body = Part(g,"Tapered shaft and tip","Stone")
    foot, neck = LEVEL["shaftFoot"]-.05, LEVEL["shoulder"]
    body.loft([at(square(shaft(foot)),foot), at(square(shaft(neck)),neck), [(0,0,LEVEL["apex"])]])
    body.finish()
    lines = Part(g,"Near Shaft joints","Joint")
    for z in PLAN["shaftJoints"]:
        lines.stack(square, (shaft(z-.009)+.012,z-.009), (shaft(z+.009)+.012,z+.009))
    lines.finish()

    spec = PLAN["medallion"]
    assert spec["face"] == "north"
    F = facade((0,0),0,shaft)
    def oval(trim):
        return [((spec["halfWidth"]-trim)*cos(tau*i/20), spec["centre"]+(spec["halfHeight"]-trim)*sin(tau*i/20))
                for i in range(20)]
    medal = Part(g,"Mid Plain oval medallion","Stone")
    medal.loft([[F(t,d,h) for t, h in oval(.02)] for d in (-.04,.03)])
    border(medal, F, [oval(0),oval(.05)], .06)
    medal.finish(40)

    # Our own cockerel shape. It faces west, with no face, comb or feathers.
    bird = Part(g,"Plain cockerel finial","Bronze")
    apex = LEVEL["apex"]
    # Legs as one post, then body and neck rising toward the west.
    bird.loft([[(x+.02,y,z) for x, y in square(w)] for w, z in ((.055,apex-.1), (.04,apex+.24))])
    bird.loft([[(x+wide*cos(tau*i/6), deep*sin(tau*i/6), z) for i in range(6)] for x, wide, deep, z in
               ((.02,.05,.045,apex+.15), (.01,.13,.085,apex+.26), (-.02,.2,.12,apex+.4), (-.06,.17,.105,apex+.52),
                (-.1,.095,.075,apex+.64), (-.125,.062,.052,apex+.78), (-.135,.055,.045,HEIGHT-.05), (-.145,.025,.022,HEIGHT))])
    # One flat arched fan for the tail.
    fan = [(.05,.36), (.2,.4), (.33,.54), (.43,.49), (.47,.6), (.42,.73), (.32,.81), (.2,.8), (.12,.7), (.08,.54)]
    bird.loft([[(x,y,apex+z) for x, z in fan] for y in (-.04,.04)])
    bird.finish(40)


def stand(centre, bearing):
    """Plan frame of one pedestal. x runs across its front, y toward its front."""
    a = radians(bearing)
    def turn(points):
        return [(centre[0]+x*cos(a)+y*sin(a), centre[1]-x*sin(a)+y*cos(a)) for x, y in points]
    return turn


# Plain post, shoulders and egg-shaped head, as fractions of the marker size:
# half width, half depth and height. The same form stands on all five.
SHOULDERS = [(.2,.17,-.025), (.2,.17,.13), (.37,.25,.155), (.45,.28,.31), (.5,.3,.49),
             (.465,.28,.58), (.29,.2,.642), (.135,.145,.67), (.12,.135,.74)]
HEAD = [(0,0,.68), (.12,.14,.72), (.185,.2,.8), (.2,.215,.88), (.135,.15,.965), (0,0,1)]
# Four-sided core for the distant view, at least 1 cm inside the full form.
CORE = [(.15,.11,-.175), (.15,.11,.12), (.45,.24,.45), (.09,.09,.67), (.165,.17,.86), (0,0,.98)]


def marker(part, turn, z, profile, n):
    wide, tall = PLAN["marker"]["width"], PLAN["marker"]["height"]
    # Slightly squared ovals, so the shoulders read broad from the front.
    def oval(x, y):
        round_off = lambda v: (abs(v)**.8)*(1 if v>0 else -1)
        return [(x*wide*round_off(cos(tau*i/n)), y*wide*round_off(sin(tau*i/n))) for i in range(n)]
    part.loft([at(turn(oval(x,y) if x else [(0,0)]),z+h*tall) for x, y, h in profile])


def pedestals():
    g = collection("04 | Pedestals and markers")
    for key, spec in PLAN["busts"].items():
        title, tall = key.capitalize(), spec.get("tall")
        turn = stand(spec["en"], spec["bearing"])
        def block(s):
            return turn(square(s))
        size = PLAN["tallPedestal" if tall else "pedestal"]
        foot, top = size["foot"]/2, BAND+size["height"]
        body = Part(g,title+" pedestal","Marble")
        trim = Part(g,"Mid "+title+" mouldings and cap","Marble")
        z = BAND
        if tall:
            cap = top-.12
            body.stack(block, (foot,z-.04), (foot,z+.16))
            body.stack(block, (size["shaftFoot"]/2,z+.13), (size["shaftTop"]/2,cap))
            trim.stack(block, (size["shaftTop"]/2-.02,cap-.03), (size["shaftTop"]/2-.02,cap+.025))
            trim.stack(block, (size["cap"]/2,cap), (size["cap"]/2,top))
        else:
            s, step, cap = size["shaft"]/2, size["step"]/2, size["cap"]/2
            body.stack(block, (foot,z-.04), (foot,z+.17))
            body.stack(block, (s,z+.1), (s,top-.06))
            trim.stack(block, (foot-.02,z+.15), (foot-.02,z+.175), (step,z+.21), (step,z+.35),
                       (s+.03,z+.42), (s+.03,z+.45), (s-.02,z+.46))
            trim.stack(block, (s-.02,top-.28), (s+.03,top-.265), (s+.03,top-.225), (s+.015,top-.21),
                       (s+.015,top-.165), (s+.05,top-.125), (s+.055,top-.105), (cap,top-.075), (cap,top-.035))
            plate = Part(g,"Mid "+title+" bronze plate","Verdigris")
            plate.stack(block, (s-.02,top-.06), (s-.02,top))
            plate.finish()
            lines = Part(g,"Near "+title+" shaft frames","Marble")
            for quarter in range(4):
                F = facade(spec["en"], spec["bearing"]+90*quarter, lambda h: s)
                frame(lines, F, s-.035, z+.49, top-.315, .02, .014)
            lines.finish()
        body.finish()
        trim.finish()
        core = Part(g,title+" marker core","Bronze")
        marker(core, turn, top, CORE, 4)
        core.finish()
        form = Part(g,"Mid "+title+" plain marker","Bronze")
        marker(form, turn, top, SHOULDERS, 10)
        marker(form, turn, top, HEAD, 10)
        form.finish(75)


def triangles(objects):
    # Account for the normal splits and vertex reordering of the GLB.
    result = Counter()
    for obj in objects:
        mesh = obj.data
        world = [tuple(round(c,4) for c in obj.matrix_world @ v.co) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        for triangle in mesh.loop_triangles:
            result[tuple(sorted(world[i] for i in triangle.vertices))] += 1
    return result


def signature(objects):
    """World bounds and tessellated surface invariants after Blender load."""
    count, area = 0, 0.
    bounds = [Vector((1e6,)*3), Vector((-1e6,)*3)]
    for obj in objects:
        mesh = obj.data
        mesh.calc_loop_triangles()
        world = [obj.matrix_world @ v.co for v in mesh.vertices]
        for point in world:
            for axis in range(3):
                bounds[0][axis] = min(bounds[0][axis],point[axis])
                bounds[1][axis] = max(bounds[1][axis],point[axis])
        for tri in mesh.loop_triangles:
            a,b,c = [world[i] for i in tri.vertices]
            size = (b-a).cross(c-a).length/2
            assert size > 1e-7, (obj.name, size)
            area += size
            count += 1
    return count, area, tuple(bounds[0])+tuple(bounds[1])


def batch_mesh(objects, batch):
    # Bake only the viewer copy. The saved .blend retains editable objects,
    # their own local origins, named collections, materials and polygon faces.
    # Rotations are zero, so the local corner normals already hold.
    verts, faces, colors, normals = [], [], [], []
    for obj in objects:
        mesh = obj.data
        start = len(verts)
        mesh.calc_loop_triangles()
        normals.extend(tuple(mesh.corner_normals[i].vector) for tri in mesh.loop_triangles for i in tri.loops)
        verts.extend(obj.matrix_world @ v.co for v in mesh.vertices)
        faces.extend(tuple(start+i for i in tri.vertices) for tri in mesh.loop_triangles)
        colors.extend([tuple(mesh.materials[0].diffuse_color)]*len(mesh.vertices))
    mesh = bpy.data.meshes.new(batch)
    mesh.from_pydata(verts, [], faces, shade_flat=False)
    mesh.normals_split_custom_set(normals)
    mesh.update()
    color = mesh.color_attributes.new(name="Finish",type="BYTE_COLOR",domain="POINT")
    for item, rgba in zip(color.data,colors):
        item.color = rgba
    mat = paint(NAME+" | "+batch, (1,1,1,1), batch)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(batch,mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def export(objects, path):
    bpy.ops.object.select_all(action="DESELECT")
    for batch in FINISHES:
        batch_mesh([o for o in objects if o.data.materials[0]["finish"] == batch], batch)
    check_active()
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_yup=True, export_normals=True, export_texcoords=False,
        export_vertex_color="ACTIVE", export_animations=False, export_extras=False,
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. Credits and licences in plazafrancia.sources.json.")
    assert result == {"FINISHED"}


def scrub(path):
    # Inactive UI spaces may retain a filename or account name outside
    # their currently visible string. Blank only the matching field bytes.
    data = path.read_bytes()
    cleaned = data
    for pattern in (bytes(Path.home()), Path.home().name.encode()):
        if len(pattern)>3:
            cleaned = cleaned.replace(pattern, b"_" * len(pattern))
    if data != cleaned:
        path.write_bytes(cleaned)


def main():
    check_active()
    print("Blender", bpy.app.version_string, "background", bpy.app.background)
    setup()
    floor()
    verge()
    base()
    obelisk()
    pedestals()
    bpy.context.view_layer.update()
    blend = HERE/"plazafrancia.blend"
    glb = HERE/"plazafrancia.glb"
    check_active()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=False)
    # Factory workspaces can serialize the home folder in a dormant file
    # browser. Clear only that exact, NUL-terminated default directory in
    # the uncompressed file, preserving the length of its fixed-size field.
    data = blend.read_bytes()
    home = bytes(Path.home()) + b"\0"
    if home in data:
        blend.write_bytes(data.replace(home, b"//".ljust(len(home), b"\0")))
    scrub(blend)
    bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False, use_scripts=False)
    objects = list(bpy.context.scene.objects)
    assert len(bpy.data.collections)==4 and len(objects)>25
    assert bpy.context.scene.unit_settings.scale_length == 1
    assert not bpy.data.images
    for obj in objects:
        assert obj.type=="MESH" and len(obj.data.materials)==1
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        assert all(e.is_manifold for e in bm.edges), obj.name
        assert bm.calc_volume(signed=True) > 0, obj.name
        bm.free()
    for m in bpy.data.materials:
        color = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        assert not color.is_linked and tuple(color.default_value)==tuple(m.diffuse_color)
    far = [o for o in objects if not o.name.startswith(("Near ","Mid "))]
    mid = [o for o in objects if not o.name.startswith("Near ")]
    # native_lod.py stores the two lighter levels in whole centimetres.
    for corners in triangles(mid):
        assert len({tuple(round(c*100) for c in p) for p in corners}) == 3, corners
    levels = [signature(tier) for tier in (far,mid,objects)]
    counts = [count for count, _, _ in levels]
    print("Far / mid / full triangles", *counts)
    assert counts[0] < counts[1] < counts[2]
    assert all(n < most for n, most in zip(counts,(1000,4300,12000)))
    # The distant level keeps the full outline and the full height.
    original = levels[2]
    for _, _, box in levels:
        assert max(abs(a-b) for a,b in zip(box,original[2])) < .001
    expected = triangles(objects)
    palette = [tuple(m.diffuse_color) for m in bpy.data.materials]
    print("Native objects", len(objects), "materials", len(bpy.data.materials), original)
    assert abs(original[2][2]) < .0001 and abs(original[2][5]-HEIGHT)<.0001
    export(objects,glb)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    baked = [o for o in bpy.context.scene.objects if o.type=="MESH"]
    assert len(baked)==len(FINISHES)==4 and all(len(o.data.color_attributes)==1 for o in baked)
    final = signature(baked)
    print("GLB reimport",final)
    assert original[0]==final[0]
    assert expected==triangles(baked)
    swatches = {tuple(item.color) for o in baked for item in o.data.color_attributes[0].data}
    assert len(swatches)==len(palette)
    for color in palette:
        assert any(max(abs(a-b) for a,b in zip(color,s))<.005 for s in swatches)
    assert abs(original[1]-final[1]) < .01
    assert max(abs(a-b) for a,b in zip(original[2],final[2])) < .0001
    assert not (HERE/"plazafrancia.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
