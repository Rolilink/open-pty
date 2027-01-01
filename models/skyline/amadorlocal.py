# SPDX-License-Identifier: GPL-3.0-or-later
"""Amador #1238, three thresholds on the west side of Avenida Amador.

Original artwork © 2027 Open PTY contributors, CC BY 4.0.
Outlines © OpenStreetMap contributors (ODbL 1.0), Panama 2026-12-26.
Terrain is the viewer's adjusted Copernicus GLO-30 surface, EGM2008.
See SOURCES.md and amadorlocal.sources.json for separate layer notices.
No height or level tags. All section dimensions, back elevations, internal
layouts and fittings are illustrative estimates from the street approaches.
2027-01-01: revised opaque gable, stone returns and Pencas gallery section.
"""
from math import ceil, cos, dist, floor, sin, tau
from random import Random

from shapely import MultiPoint, box, voronoi_polygons
from shapely.geometry import Polygon
from cinta import Part, blend, disk, left, positive, shift, unit
from cinta_host import build
from concordia import tube


SHADE, PENCAS, MOSES = "w387009647", "w387009648", "w387009649"
ORIGIN = (-2800, 3860)
# The level return and both door leaves share the same sill.
PENCAS_SILL = 5.255
COMMON = {"addr:street": "Avenida Amador", "building": "yes"}
PLAN = {
    "regions": {"amadorlocal": {
        "title": "Amador | Galerías de la Calzada", "feature": SHADE,
        "base": ORIGIN, "terrainBounds": [-2980, 3650, -2620, 4000]}},
    "estimates": ("w387009647 v1, w387009648 v1, w387009649 v3. Estimated "
                  "grades and heights. Unseen elevations and fit-out interpreted."),
    "features": {
        SHADE: {"rev": 1, "date": "2015-12-21", "tags": dict(COMMON, amenity="restaurant"),
                "points": [(-2779.812,3775.044), (-2783.859,3827.845),
                           (-2813.649,3825.600), (-2810.493,3784.280), (-2786.366,3766.340)]},
        PENCAS: {"rev": 1, "date": "2015-12-21",
                 "tags": dict(COMMON, amenity="restaurant", name="Pencas"),
                 "points": [(-2812.626,3845.696), (-2805.148,3840.620),
                            (-2793.987,3844.082), (-2790.743,3849.855),
                            (-2793.525,3859.787), (-2813.319,3873.336),
                            (-2803.873,3887.050), (-2811.966,3892.558),
                            (-2837.764,3855.086), (-2816.222,3840.465)]},
        MOSES: {"rev": 3, "date": "2023-01-15",
                "tags": dict(COMMON, amenity="bicycle_rental", shop="rental", name="Alquileres Moses"),
                "points": [(-2793.602,3903.983), (-2794.767,3917.454),
                           (-2809.448,3916.193), (-2808.271,3902.722)]},
    },
}
GROUPS = ["647 | Stone gallery", "647 | Gabled portico", "648 | Hillside arcade",
          "648 | Pencas dining terraces", "649 | Moses pavilion",
          "649 | Rental workshop", "Avenida | Thresholds"]
PAINT = {
    "Porcelain": ("Paint","f9f3e7"), "Vanilla": ("Paint","e5ceab"),
    "Saffron": ("Paint","f6b841"), "Butter": ("Paint","ffdb75"),
    "Vermilion": ("Paint","b33228"), "Tangerine": ("Paint","fe7938"),
    "Pool": ("Paint","57c2ec"), "Surf": ("Paint","9ae2ee"),
    "Ocean": ("Paint","187caa"), "Spearmint": ("Paint","21bfa2"),
    "Ebon": ("Paint","262529"), "Walnut": ("Paint","6e4131"),
    "Cedar": ("Paint","a65936"), "Rattan": ("Paint","dba56a"),
    "Stucco": ("Concrete","dad1bb"), "Basalt": ("Concrete","615952"),
    "Umber": ("Concrete","94745c"), "Travertine": ("Concrete","b99c7f"),
    "Greywacke": ("Concrete","80766a"), "Pumice": ("Concrete","aeaaa0"),
    "Ochre stone": ("Concrete","a2856b"), "Shell": ("Concrete","c4ac93"),
    "Lava": ("Concrete","786455"), "Fawn": ("Concrete","ab937b"),
    "Motor court": ("Concrete","858581"), "Salt": ("Concrete","cec6b9"),
    "Pasta": ("Concrete","d28661"), "Earthenware": ("Concrete","c65a36"),
    "Cotto": ("Concrete","dd7446"), "Pan": ("Concrete","b84b2e"),
    "Sun edge": ("Concrete","f29560"), "Steel": ("Metal","384247"),
    "Night": ("Metal","243039"), "Zinc": ("Metal","7b8588"),
    "Eave": ("Metal","52656b"), "Chrome": ("Metal","c7d4d5"),
    "Sky": ("Glass","559bb1"), "Cyan": ("Glass","468491"),
    "Mangrove": ("Glass","366562"), "Bottle": ("Glass","203e40"),
    "Pool shade": ("Glass","316777"),
}


class Front:
    """Right-handed local frame. U runs to the right as seen from the street,
    V goes into the building. The third coordinate is absolute elevation.
    """
    def __init__(self, env, way, start, end):
        pts = env.way(way)
        self.env, self.key, self.origin = env, way, pts[start]
        self.u = unit(pts[start], pts[end])
        self.v = left(self.u)
        self.ring = [self.uv(p) for p in pts]
        assert max(dist(p, self.world(q)) for p,q in zip(pts,self.ring)) < 1e-7
        self.parts = []

    def world(self, p):
        return shift(shift(self.origin, self.u, p[0]), self.v, p[1])

    def uv(self, p):
        x, y = (a-b for a,b in zip(p,self.origin))
        return tuple(x*i+y*j for i,j in (self.u,self.v))

    def ground(self, p):
        return self.env.ground(self.world(p))

    def part(self, index, name):
        p = Part(index, name)
        self.parts.append(p)
        return p

    def finish(self, aim):
        x,y = self.world(aim)
        print(self.key, "aim E S H", round(x+ORIGIN[0],3), round(ORIGIN[1]-y,3), aim[2])
        for p in self.parts:
            p.points = [(*self.world(v),v[2]) for v in p.points]
            p.finish()

    def pavement(self, p, mat, outline, offset=.038):
        # Clip to the very same 5 m triangles as the viewer. Avoid spanning
        # grade breaks with a flat patch, particularly under the garage.
        shape = Polygon([self.world(a) for a in outline])
        assert shape.is_valid
        x,y,r,t = shape.bounds
        for i in range(5*floor(x/5),ceil(r),5):
            for j in range(5*floor(y/5),ceil(t),5):
                a,b,c,d = (i,j),(i+5,j),(i+5,j+5),(i,j+5)
                for triangle in ((a,b,c),(a,c,d)):
                    cut = shape.intersection(Polygon(triangle))
                    for tile in getattr(cut, "geoms", [cut]):
                        if tile.area < 1e-5:
                            continue
                        ring = positive(list(tile.exterior.coords)[:-1])
                        p.face(mat, *((*self.uv(q),self.env.ground(q)+offset) for q in ring))

    def skirt(self, p, color, a, b, top):
        # Split a vertical retaining face at all grid and diagonal crossings.
        steps = {0.,1.}
        def grid(q):
            x,y = self.world(q)
            return x/5,y/5,(x-y)/5
        for u,v in zip(grid(a),grid(b)):
            for i in range(floor(min(u,v))+1, ceil(max(u,v))):
                steps.add((i-u)/(v-u))
        prev = None
        for t in sorted(steps):
            q = blend(a,b,t)
            foot = (*q,self.ground(q)-.045)
            assert foot[2] < top
            if prev and dist(prev,foot) > .001:
                p.face(color,prev,foot,(*q,top),(*prev[:2],top))
            prev = foot


def edges(ring):
    return zip(ring, ring[1:]+ring[:1])


def sheet(p, mat, ring, thick=.16, fascia="Walnut", underside="Basalt", omit=()):
    """A folded roof leaf with independent eave and shaded soffit."""
    bottom = [(x,y,z-thick) for x,y,z in ring]
    p.face(mat,*ring)
    p.face(underside,*bottom[::-1])
    for i,((a,b),(c,d)) in enumerate(zip(edges(bottom),edges(ring))):
        if i not in omit:
            p.face(fascia,a,b,d,c)


def hip(p, trim, x, r, y, t, h, rise, inset, mat="Earthenware", *, opening=None):
    # Each corner drains to its own hip. The two upper points form a ridge.
    corners = [(x,y,h),(r,y,h),(r,t,h),(x,t,h)]
    if r-x > t-y:
        a,b = (x+inset,(t+y)/2,h+rise),(r-inset,(t+y)/2,h+rise)
        peaks = [a,b,b,a]
    else:
        a,b = ((x+r)/2,y+inset,h+rise),((x+r)/2,t-inset,h+rise)
        peaks = [a,a,b,b]
    tile_fan(p,trim,corners,peaks,mat,opening=opening)
    tube(trim,"Cotto",a,b,.115)


def tile_fan(p, trim, corners, peaks, mat, *, opening=None):
    # Shared hips, a closed horizontal underside and a vertical barge.
    soffit = [(x,y,h-.21) for x,y,h in corners]
    if opening:
        # Stop the lower roof and its soffit inside the taller cross gable.
        # The notch stays entirely within the first hip plane.
        l,r,back = opening
        _,y,h = corners[0]
        _,v,z = peaks[0]
        rise = (z-h)*(back-y)/(v-y)
        notch = [(l,y,h),(l,back,h+rise),(r,back,h+rise),(r,y,h)]
        soffit[1:1] = [(u,w,h-.21) for u,w,_ in notch]
    for i,((a,b),(c,d)) in enumerate(zip(edges(corners),edges(peaks))):
        p.face(mat if i%2 == 0 else "Pan",a,*(notch if opening and i==0 else []),
               b,d,*([c] if c!=d else []))
        tube(trim,"Cotto",a,c,.094,5)
    p.face("Basalt",*soffit[::-1])
    rim = corners[:1]+notch+corners[1:] if opening else corners
    for (a,b),(c,d) in zip(edges(soffit),edges(rim)):
        p.face("Walnut",a,b,d,c)


def post(p, mat, a, radius, z, h, n=8):
    p.prism(mat,disk(a,radius,n),z,h)


def guard(p, a, b, z, height=1.03, spacing=1.75, mat="Steel", *, end_post=True):
    n = ceil(dist(a,b)/spacing)
    for i in range(n+int(end_post)):
        q = blend(a,b,i/n)
        tube(p,mat,(*q,z),(*q,z+height),.044,4)
    for dh in (.28,.61,height):
        tube(p,mat,(*a,z+dh),(*b,z+dh),.055 if dh==height else .028,5)


def stair(f, body, rail, x, r, y, length, top, count, *, datum=None):
    # Bottom tread lands on the sloping paving, last tread flush to deck.
    low = min(f.ground((u,y)) for u in (x,r))+.038 if datum is None else datum
    run,rise = length/count,(top-low)/count
    for i in range(count):
        a = y+run*i
        body.box("Stucco",x,r,a,a+run,low+rise*i-.13,low+rise*(i+1),"Pasta")
    for u in (x+.09,r-.09):
        tube(rail,"Steel",(u,y,low+1),(u,y+length,top+1),.047)
        for i in range(0,count,3):
            v = (i+.5)/count
            z = low+v*(top-low)
            tube(rail,"Steel",(u,y+length*v,z),(u,y+length*v,z+1),.041,5)


def doors(p, x, y, z, w=2.6, *, head=None):
    """Twin entrance leaves, inset lights, a fixed transom and paired pulls."""
    head = z+2.78 if head is None else head
    assert head-.10 > z+2.31
    p.box("Night",x-w/2,x+w/2,y-.17,y,z,head)
    for s in (-1,1):
        c = x+s*w*.25
        p.box("Pool shade",c-w*.225,c+w*.225,y-.208,y-.165,z+.20,z+2.21)
        p.box("Cyan",c-w*.225,c+w*.225,y-.20,y-.162,z+2.31,head-.10)
        u = x+s*.125
        tube(p,"Chrome",(u,y-.29,z+.78),(u,y-.29,z+1.45),.028)
        for h in (.8,1.43):
            tube(p,"Chrome",(u,y-.29,z+h),(u,y-.19,z+h),.022,4)


def table(p, x, y, z, umbrella=False):
    post(p,"Walnut",(x,y),.09,z,z+.74,5)
    post(p,"Rattan",(x,y),.63,z+.73,z+.81)
    for s in (-1,1):
        u = x+s*.82
        p.box("Cedar",u-.22,u+.22,y-.26,y+.26,z+.41,z+.48)
        p.box("Walnut",u-.12,u+.12,y-.15,y+.15,z,z+.41)
        u += s*.20
        p.box("Rattan",u-.035,u+.035,y-.26,y+.26,z+.48,z+.89)
    if umbrella:
        tube(p,"Walnut",(x,y,z+.81),(x,y,z+2.97),.068)
        for a,b in edges(disk((x,y),1.83,12)):
            p.face("Rattan",(*a,z+2.27),(*b,z+2.27),(x,y,z+2.97))
            p.face("Umber",(*a,z+2.06),(*b,z+2.06),(*b,z+2.27),(*a,z+2.27))


def fieldstone(p, a, b, low, high, seed):
    """Irregular split stone on a mortar bed. Estimated joints and relief."""
    rng = Random(seed)
    width, height = dist(a,b), high-low
    along = unit(a,b)
    inward = left(along)
    nx, nz = ceil(width/.34), ceil(height/.29)
    sites = MultiPoint([((i+rng.uniform(.08,.92))*width/nx,
                         (j+rng.uniform(.08,.92))*height/nz)
                        for i in range(nx) for j in range(nz)])
    bed = box(0,0,width,height)
    for cell in voronoi_polygons(sites,extend_to=bed,ordered=True).geoms:
        rock = cell.intersection(bed).buffer(-.009,join_style="mitre").simplify(.01)
        if rock.area < .002:
            continue
        tint = rng.choice(("Lava","Umber","Ochre stone","Fawn","Travertine","Shell"))
        relief = rng.uniform(.018,.042)
        rim = positive(list(rock.exterior.coords)[:-1])
        def layer(depth):
            return [(*shift(shift(a,along,x),inward,-depth),low+h) for x,h in rim]
        face, back = layer(relief), layer(0)
        p.face(tint,*face)
        for (u,v),(s,t) in zip(edges(face),edges(back)):
            p.face(tint,v,u,s,t)


def restaurant(env):
    f = Front(env,SHADE,1,0)
    hall = f.part(1,"647 | Dining hall and cut north end")
    porch = f.part(1,"647 | Shaded verandas")
    front = f.part(2,"647 | Red lintel and mezzanine")
    gable = f.part(2,"647 | Recessed solid gable")
    frieze = f.part(2,"647 | Pale frieze and piers")
    base = f.part(1,"647 | Retaining walls and terrace")
    frame = f.part(1,"Mid 647 | Veranda orders")
    cap = f.part(2,"Mid 647 | Portico and copings")
    entry = f.part(2,"Near 647 | Stair and lobby")
    glazing = f.part(2,"Near 647 | Rectangular window joinery")
    iron = f.part(1,"Near 647 | Welded rails and rain pipes")
    stone = f.part(1,"Near 647 | Fieldstone and slate returns")
    mesh = f.part(1,"Near 647 | Pierced diamond screens")
    detail = f.part(1,"Near 647 | Rafter tails and ridge tiles")
    inside = f.part(1,"Near 647 | Recessed dining rooms")
    walk = f.part(7,"Near 647 | Entry paving")
    h = 4.08
    a,b,c,d,e = f.ring
    # Level gallery wraps the hill. A full-depth slot receives eight risers.
    plan = [b,(20.7,0),(20.7,2.88),(24.3,2.88),(24.3,0),a,e,(52,11.1),blend(b,c,.37)]
    hall.face("Pasta",*((*q,h) for q in plan))
    for i,j in edges(plan):
        f.skirt(base,"Stucco",i,j,h)
    rear = [blend(b,c,9/c[1]),(49,9),(49,19.91),d,c]
    hall.prism("Vanilla",rear,3.28,9.74)
    hall.box("Bottle",.6,48.7,8.92,9.03,h,7.74)
    # Main pitched roof, folded north return and low metal shades.
    hip(hall,detail,-.04,41.4,4.6,29.9,9.82,3.36,9.2,opening=(20.09,31.91,9.18))
    north = [(41.4,4.6,9.83),(52.9,4.6,9.83),(*e,9.83),(*d,9.83)]
    tile_fan(hall,detail,north,[(46,12.4,11.89)]*4,"Cotto")
    sheet(porch,"Eave",[(-.02,.03,8.10),(20,.03,8.10),(20,9.2,9.34),(-.02,9.2,9.34)],.22,"Zinc")
    sheet(porch,"Steel",[(32,0,8.15),(*a,8.15),(*e,9.1),(52,9.15,9.36),(32,9.15,9.36)],.18,"Night")
    porch.box("Night",32.15,52.85,.38,.79,7.08,7.99)
    porch.box("Basalt",.18,19.77,.25,.64,h,h+1.30)
    porch.box("Basalt",.18,.57,.64,3.12,h,h+.46)
    porch.box("Greywacke",32.6,52.68,.25,.64,h,h+.65)
    for x in (1,10,18.9,33,42.7,52.2):
        porch.box("Stucco",x-.17,x+.17,.83,1.18,h,8.12)
    for x in (5.6,14.6,37.7,47.6):
        post(frame,"Stucco",(x,1.22),.203,h,8.14)
    for x in (2,9,16,33,41,48):
        post(frame,"Vanilla",(x,6.4),.21,h,8.83)
    for u,v,top in ((55.1,4.17,8.56),(59.47,7.26,8.97),(52.29,10.37,9.63)):
        post(frame,"Stucco",(u,v),.197,h,top)
    tube(detail,"Night",(52.4,.49,7.91),(60.37,7.11,8.77),.145,4)
    tube(detail,"Night",(60.37,7.11,8.77),(52.29,10.37,8.73),.145,4)
    for x in (32.58,40.08,47.58,52.67):
        tube(frame,"Night",(x,.08,f.ground((x,.08))-.04),(x,.08,8.07),.078,6)
        frame.box("Night",x-.13,x+.13,0,.24,7.80,8.10)
    for i in range(3):
        for x in (32.8,52.35):
            tube(iron,"Zinc",(x,.14,h-.3*i),(x,.74,h-.3*i),.046,5)
    tube(iron,"Pumice",(32.8,.13,h-.6),(52.35,.13,h-.6),.065)
    for i in range(53):
        x = .4+i
        if x<20 or x>32:
            tube(detail,"Walnut" if x<20 else "Night",(x,.05,7.86),(x,9,9.05),.10,4)
    fieldstone(stone,(.18,.25),(19.77,.25),h,h+1.30,647)
    fieldstone(stone,(19.77,.25),(19.77,.64),h,h+1.30,648)
    fieldstone(stone,(.18,.64),(.18,.25),h,h+1.30,649)
    fieldstone(stone,(.18,3.12),(.18,.64),h,h+.46,650)
    # Low stone face below the open rail beside the entry. Keep the slot free.
    fieldstone(stone,(24.38,0),(32.52,0),h-.56,h,651)
    frame.box("Umber",.14,.61,.64,3.15,h+.46,h+.52)
    frame.box("Basalt",.15,19.8,.19,.69,h+1.3,h+1.37)
    guard(iron,(.26,.43),(19.71,.43),h+1.37,.66)
    for x in (.34,5.12,9.9,14.68):
        frame.box("Mangrove",x,x+4.64,.48,.55,h+1.37,h+1.85)
    # Open white trellis on a dark steel ladder. Narrow strips are clipped
    # inside each clear opening so the diagonal pattern has actual holes.
    frame.box("Night",32.55,52.71,.18,.69,h+.65,h+.76)
    frame.box("Basalt",32.55,52.71,.16,.66,h-.09,h+.045)
    # Thin projecting slate slips with broken vertical joints below the screen.
    slate = ("Umber","Basalt","Greywacke","Travertine","Greywacke","Basalt")
    for row in range(3):
        x = 32.63
        z = h+.057+.197*row
        i = row*7
        while x<52.6:
            r = min(52.66,x+.32+.088*((i*7+row)%5))
            v = .232-.005*(i%3)
            stone.face(slate[(i+i//4+row)%6],(x,v,z),(r-.013,v,z),
                       (r-.013,v,z+.186),(x,v,z+.186))
            x = r
            i += 1
    frame.box("Night",32.55,52.71,.25,.51,h+1.53,h+1.62)
    for i in range(9):
        x = 32.63+2.5*i
        frame.box("Basalt",x-.099,x+.099,.23,.6,h+.73,h+1.54)
        if i==8:
            continue
        for s in (-1,1):
            for k in range(-5,15):
                start = k*.164
                lo,hi = max(.04,start),min(2.26,start+.77)
                if hi-lo < .032:
                    continue
                def point(u,w):
                    return (x+.1+u+w,.329+s*.014,h+1.145+s*(u-start-.385))
                corners = [point(lo,-.03),point(lo,.03),point(hi,.03),point(hi,-.03)]
                outward = corners if s>0 else corners[::-1]
                mesh.face("Porcelain",*outward)
                mesh.face("Stucco",*((u,v+.012,z) for u,v,z in reversed(outward)))
    # A second, high, street-facing gable intersects the long rear hip.
    for x,r,z,w in ((18.7,26,10.97,14.21),(26,33.3,14.21,10.97)):
        sheet(front,"Cotto",[(x,0,z),(r,0,w),(r,15.5,w),(x,15.5,z)],.24,omit=(1 if x<26 else 3,))
        tube(cap,"Cotto",(x,0,z),(r,0,w),.117,6)
        for i in range(1,14):
            y = .2+i
            tube(detail,"Earthenware",(x,y,z),(r,y,w),.053,4)
    # The dark cheeks return behind two pale end piers. The central support
    # sits back from the projecting canopy, outside both stair openings.
    for x in (20.09,31.91):
        post(frieze,"Porcelain",(x,1.5),.24,h,7.52,12)
        frieze.box("Porcelain",x-.24,x+.24,1.17,1.79,8.22,11.24)
        front.box("Night",x-.24,x+.24,1.79,9.18,8.22,11.24)
    post(frieze,"Porcelain",(27.98,2.45),.22,h,7.52,12)
    # Build the mezzanine around the stairwell with an open landing behind
    # the last riser. Only a thin glass screen spans the east side of it.
    front.box("Vermilion",19.85,32.15,1.05,1.83,7.52,8.22,"Pasta")
    front.box("Vermilion",19.85,29.29,1.83,9.18,7.52,8.22,"Pasta")
    front.box("Vermilion",31.10,32.15,1.83,9.18,7.52,8.22,"Pasta")
    front.box("Vermilion",29.29,31.10,7.84,9.18,7.52,8.22,"Pasta")
    front.box("Sky",20.33,29.20,2.49,9.15,8.22,10.84)
    front.box("Sky",29.20,31.67,2.49,2.57,8.22,10.84)
    entry.box("Night",29.17,29.255,7.78,8.97,8.22,10.61)
    entry.box("Cyan",29.244,29.283,7.87,8.89,8.45,10.52)
    cap.face("Cedar",(26,15.48,13.97),(32.46,15.48,11.04),(19.54,15.48,11.04))
    # Match the underside of both rakes. The opaque panel is recessed
    # behind the pale band, with a separate glazed rectangle below it.
    spring = 11.38
    span = (13.97-spring)*7.3/3.24
    triangle = [(26-span,spring),(26+span,spring),(26,13.97)]
    outer, inner = [[(x,y,z) for x,z in triangle] for y in (2.72,2.94)]
    gable.face("Ebon",*outer)
    gable.face("Ebon",*inner[::-1])
    for (u,v),(s,t) in zip(edges(outer),edges(inner)):
        gable.face("Ebon",v,u,s,t)
    frieze.box("Porcelain",26-span,26+span,2.14,3.02,10.84,spring)
    cap.box("Night",20.33,31.67,2.31,2.58,10.72,10.84)
    cap.box("Night",20.33,31.67,2.31,2.58,8.22,8.33)
    for i in range(10):
        l = 20.37+1.126*i
        r = l+1.126
        if i%3:
            glazing.face("Cyan" if i%2 else "Pool shade",(l,2.45,8.33),(r,2.45,8.33),
                         (r,2.45,10.72),(l,2.45,10.72))
        glazing.box("Night",l-.04,l+.04,2.36,2.52,8.33,10.72)
    glazing.box("Night",31.59,31.67,2.36,2.52,8.33,10.72)
    guard(glazing,(20.28,1.21),(31.72,1.21),8.22,.98)
    cap.box("Night",19.55,26.9,.03,4.3,7.28,7.49)
    for x in (19.66,26.77):
        tube(entry,"Walnut",(x,.16,h),(x,.16,7.35),.082)
    for i in range(11):
        x = 19.68+.71*i
        entry.box("Cedar",x-.062,x+.062,0,4.22,7.13,7.29)
    stair(f,entry,iron,20.7,24.3,0,2.88,h,8)
    doors(entry,22.5,8.93,h,3.56)
    guard(iron,(24.36,.54),(32.46,.54),h)
    for i in range(18):
        v = 1.9+i*.33
        z = h+(i+1)*.23
        entry.box("Stucco",29.3,31.09,v,v+.33,z-.245,z,"Paver")
    tube(iron,"Steel",(29.3,1.9,h+1),(29.3,7.84,9.15),.055)
    for i in (0,4,8,12,16):
        v = 2.07+i*.33
        z = h+(i+1)*.23
        tube(iron,"Steel",(29.31,v,z),(29.31,v,z+.89),.038,5)
    for u in (29.47,30.92):
        tube(entry,"Walnut",(u,1.9,h-.18),(u,7.84,8.04),.126,4)
    for x in (3.7,10.9,16.7,36.7,44.1,50):
        table(inside,x,4.55,h)
    for i in range(17):
        x = 1.19+2.88*i
        if 20.6<x<24.4:
            continue
        inside.box("Cedar",x-.07,x+.07,8.67,8.97,h,7.8)
    # Return walls and service openings are a restrained interpretation.
    for x,sign in ((0,-1),(49,1)):
        for y in (10.6,14.2,17.8):
            u = x+sign*.055
            inside.box("Mangrove",u-.086,u+.086,y,y+1.94,6.05,8.36)
            inside.box("Walnut",u-.26,u+.26,y-.08,y+2.02,8.36,8.53)
    for x,r in ((1,8),(10,20),(24,30),(31,40)):
        frame.box("Bottle",x,r,29.77,29.93,6.85,8.57)
        inside.box("Zinc",x-.18,r+.18,29.85,29.98,6.69,6.86)
    guard(iron,(.25,.83),(.25,8.91),h,1.12)
    guard(iron,(52.8,.68),(57.82,6),h,1.12)
    f.pavement(walk,"Salt",[(17,-1.42),(28,-1.42),(28,0),(17,0)])
    for i in range(7):
        x = 17.58+1.53*i
        f.pavement(walk,"Greywacke",[(x,-1.42),(x+.025,-1.42),(x+.025,0),(x,0)],.044)
    f.finish((25.8,1.5,8.22))


def inset_corners(ring, depth):
    """Keep mitred corners paired with the original slab vertices."""
    normals = [left(unit(a,b)) for a,b in edges(ring)]
    for i,p in enumerate(ring):
        a,b = normals[i-1],normals[i]
        yield shift(p,shift(a,b),depth/(1+a[0]*b[0]+a[1]*b[1]))


def pencas(env):
    f = Front(env,PENCAS,5,4)
    deck = f.part(3,"648 | Wraparound white ribbon")
    core = f.part(4,"648 | Yellow lantern and kitchen")
    roofs = f.part(4,"648 | Splayed pavilion and offset hips")
    beams = f.part(3,"Mid 648 | Parking bays and capitals")
    wall = f.part(3,"Mid 648 | Uphill retaining walls")
    arcade = f.part(4,"Mid 648 | Open galleries")
    trim = f.part(4,"Mid 648 | Roof margins")
    tile = f.part(4,"Near 648 | Clay rolls and hips")
    rail = f.part(4,"Near 648 | Turned balustrade")
    cafe = f.part(4,"Near 648 | Dining and parasols")
    windows = f.part(4,"Near 648 | Sashes and deep shutters")
    stairway = f.part(3,"Near 648 | Open stair to gallery")
    lower = f.part(3,"Near 648 | Lower door and transom")
    park = f.part(3,"Near 648 | Stall markers and bollards")
    drive = f.part(7,"Mid 648 | Inclined parking and motor court")
    path = f.part(7,"Near 648 | Pedestrian apron")
    a,b,c,d,e,g,j,k,l,m = f.ring
    z = 8.13
    # The painted fascia overhangs a recessed band at the soffit. Keep the
    # full projection inside the mapped rim, ending flush at the last tread.
    outline = positive(f.ring)
    soffit = z-.39
    reveal = list(inset_corners(outline,.12))
    deck.face("Paver",*((*q,z) for q in outline))
    deck.face("Pumice",*((*q,soffit) for q in reversed(reveal)))
    for (a1,b1),(a2,b2) in zip(edges(outline),edges(reveal)):
        lip = soffit+.08
        deck.face("Porcelain",(*a1,lip),(*b1,lip),(*b1,z),(*a1,z))
        deck.face("Stucco",(*b1,lip),(*a1,lip),(*a2,lip),(*b2,lip))
        deck.face("Basalt",(*a2,soffit),(*b2,soffit),(*b2,lip),(*a2,lip))
    # The southwest tail extends toward Moses. Its retaining box stops
    # short of the white lip, leaving the corner open to parking.
    rear = [(-9.51,-15.97),(-4.96,-15.97),(-4.96,6),(11,6),
            (11,16.4),(19.6,16.4),(19.6,21.97),(15.8,21.97),(15.8,28.48),(-9.51,28.48)]
    for p,q in edges(rear):
        f.skirt(wall,"Pumice",p,q,soffit)
    # Exterior supports leave through-views into and across the undercroft.
    for i,(u,v) in enumerate([(1.1,.65),(6.6,.65),(12.1,.65),(17.6,.65),(23.56,.65),
                              (27.35,3.73),(31.25,6.96),(31.74,13.03),(28.26,17.58),
                              (24.86,21.75),(-.57,-5),(-.57,-10.33),(-.57,-16),
                              (-4.47,-.52),(13,8.73),(19,8.73),(25,8.73),
                              (14,15),(21,15),(25,15)]):
        h = f.ground((u,v))
        obj = deck if i in (1,3,4,6,7,10,12) else beams
        obj.box("Steel",u-.205,u+.205,v-.205,v+.205,h-.048,z-.37)
        beams.box("Basalt",u-.32,u+.32,v-.32,v+.32,z-.65,z-.38)
        for dh in (.32,.57,1.56):
            park.box("Zinc",u-.218,u+.218,v-.218,v+.218,h+dh,h+dh+.046)
    for u in (6.6,12.1,17.6,23.56):
        beams.box("Basalt",u-.17,u+.17,.54,15.93,7.43,7.76)
    for i in (1,2,3,4):
        u = 1.1+i*5.5
        f.pavement(park,"Porcelain",[(u,.88),(u+.08,.88),(u+.08,5.7),(u,5.7)],.059)
    for v in (-15,-11,-7):
        wall.box("Bottle",-5.1,-4.89,v,v+2.43,5.47,7.56)
    # A single unbroken ramp surface fills the mapped recess, ending well
    # before the carriageway. Leave the outside of the northern point clear.
    court = [(-4.94,-16.5),(.06,-16.5),(.06,-11),(11,-10),(23.9,-5),
             (26.5,-1.6),(33.7,6),(34.1,13.7),(25.4,23),(11,22),(11,6),(-4.94,6)]
    f.pavement(drive,"Motor court",court)
    f.pavement(path,"Salt",[(2.5,-8),(6,-8),(6,-6.1),(2.5,-6.1)],.061)
    f.pavement(path,"Salt",[(5.65,-6.1),(7.4,-6.1),(7.4,.06),(5.65,.06)],.061)
    for u in (2.55,5.93):
        f.pavement(path,"Saffron",[(u,-8),(u+.055,-8),(u+.055,-6.1),(u,-6.1)],.075)
    # Climb outside the edge beam. Last tread meets the open rail interval.
    # Use the paseo toe datum across the sloping apron. Keep the stringers
    # parallel to the flight and below the back edge of every tread.
    toe = f.ground((4.27,-6.12))+.038
    stair(f,stairway,rail,2.95,5.6,-6.12,6.12,z,20,datum=toe)
    for u in (3.16,5.39):
        tube(stairway,"Steel",(u,-6.12,toe-.23),(u,0,z-.23),.17,4)
    # The sloping court would bury the previous left leaf. Place a narrower
    # pair on the landing between the two parking bays, clear of the beam.
    doors(lower,5.41,6,PENCAS_SILL,1.88,head=soffit-.06)
    # Three separate interiors shelter the dining terraces.
    core.box("Saffron",-.62,11.76,7.94,19.58,z,14.29)
    core.box("Vanilla",-8.75,-1.44,1.44,22.8,z,11.63)
    core.box("Butter",-.65,14.66,19.31,27.7,z,11.61)
    core.box("Bottle",12.86,24.9,8.21,16.7,z,11.67)
    core.box("Walnut",-.63,11.83,7.87,8.09,z,z+.68)
    hip(roofs,tile,-1.21,12.38,7.29,20.12,14.34,1.89,4.52,"Cotto")
    hip(roofs,tile,-9.49,15.96,18.67,28.64,11.69,2.02,5.46)
    hip(roofs,tile,-9.53,-.27,-1.34,19.13,11.73,2.13,4.28,"Cotto")
    # Corner roof follows the faceted east bay instead of a rectangular cap.
    rim = [(10.84,.49,11.81),(23.72,.49,11.81),(31.56,6.93,11.81),
           (32.03,13.02,11.81),(24.92,21.98,11.81),(10.84,21.98,11.81)]
    p,q,r = (17.27,10.51,14.52),(23.7,10.51,14.52),(23.7,11.58,14.52)
    peaks = [p,q,q,r,r,(17.27,11.58,14.52)]
    tile_fan(roofs,tile,rim,peaks,"Cotto")
    roofs.face("Cotto",p,q,r,peaks[-1])
    tube(tile,"Sun edge",p,q,.122)
    # Slender raised pantile seams along the visible planes and lantern.
    for (a1,b1),(a2,b2) in zip(edges(rim),edges(peaks)):
        count = ceil(dist(a1,b1)/.42)
        for i in range(1,count):
            t = i/count
            tube(tile,"Earthenware",blend(a1,b1,t),blend(a2,b2,t),.046,4)
    for i in range(1,31):
        x = -1.21+13.59*i/31
        tube(tile,"Pan",(x,7.29,14.34),(3.31+4.55*i/31,13.705,16.23),.037,4)
    trim.box("Vanilla",-.81,12.02,7.72,19.72,14.00,14.23)
    for x in (.33,1.28,8.92,9.87,10.82):
        windows.box("Walnut",x,x+.43,7.82,8,13.21,13.72)
        windows.box("Bottle",x+.053,x+.38,7.79,7.84,13.27,13.66)
    windows.box("Cyan",3.01,7.62,7.83,8,10.83,12.34)
    for i in range(13):
        x = 3.01+i*.38
        windows.box("Stucco",x,x+.048,7.79,7.85,10.81,12.37)
    for h in (10.81,11.19,11.57,11.95,12.33):
        windows.box("Stucco",3,7.67,7.77,7.86,h,h+.043)
    doors(windows,4.5,7.94,z,head=10.75)  # Below the glass-block sill at 10.81.
    for x in (1.21,8.55,11.44):
        arcade.box("Cedar",x-.2,x+.2,7.35,7.95,z,10.96)
    # West and north returns have different service opening rhythms.
    for v in (3,6.4,14.2,17.6):
        windows.box("Mangrove",-8.84,-8.65,v,v+2,9.19,10.92)
        windows.box("Walnut",-9.24,-8.7,v-.1,v+2.1,10.87,11.04)
    for u in (.5,3.71,6.92,10.13):
        arcade.box("Bottle",u,u+2.35,27.61,27.81,9.12,11.18)
    for u in (13.1,15.8,18.5,21.2,23.9):
        windows.box("Rattan",u,u+.115,8.02,8.29,z,11.59)
        windows.box("Rattan",u,u+.115,16.6,16.83,z,11.59)
    # Open pergola at the projecting end and white ribbon around the deck.
    sheet(roofs,"Night",[(-9.34,-16.21,11.42),(-.47,-16.21,11.09),
                          (-.47,-1.02,11.09),(-9.34,-1.02,11.42)],.14,"Steel")
    for i in range(7):
        v = -15.88+i*2.41
        tube(rail,"Walnut",(-9.25,v,11.22),(-.5,v,10.89),.112,4)
    for u,v in [(-.67,-15.87),(-.67,-9),(-.67,-2.06),(-8.94,-15.87),(-8.94,-8.3),
                (-.65,2.03),(11.5,1.43),(17.6,1.43),(23.26,1.43),(27.2,4.42),
                (30.86,7.3),(31.26,12.35),(28,16.61),(24.62,20.96),(16.9,20.71),
                (14.98,27.92),(-8.82,27.95)]:
        h = (10.96 if u>-4 else 11.26) if v<0 else 11.60
        arcade.box("Cedar",u-.158,u+.158,v-.158,v+.158,z,h)
        rail.box("Walnut",u-.285,u+.285,v-.285,v+.285,z,z+.87)
        rail.box("Rattan",u-.32,u+.32,v-.32,v+.32,z+.87,z+.98)
    # Return continuously around the faceted bay and the re-entrant corner.
    # A setback leaves a visible strip of deck in front of the painted curb.
    corner = outline.index(g)
    def cut_line(depth):
        line = list(inset_corners(outline,depth))
        return [(5.68,depth)]+line[corner+1:]+line[:corner+1]+[(2.87,depth)]

    inset = .29
    line = cut_line(inset)
    outer,inner = cut_line(inset-.095),cut_line(inset+.095)
    for i,(x,y) in enumerate(zip(line,line[1:])):
        a,b = outer[i:i+2]
        c,d = inner[i:i+2]
        arcade.face("Porcelain",(*a,z),(*b,z),(*b,z+.18),(*a,z+.18))
        arcade.face("Porcelain",(*d,z),(*c,z),(*c,z+.18),(*d,z+.18))
        arcade.face("Porcelain",(*a,z+.18),(*b,z+.18),(*d,z+.18),(*c,z+.18))
        guard(rail,x,y,z+.18,.93,1.94,"Walnut",end_post=y==line[-1])
    for a,b in ((inner[0],outer[0]),(outer[-1],inner[-1])):
        arcade.face("Porcelain",(*a,z),(*b,z),(*b,z+.18),(*a,z+.18))
    for u,v in ((3.04,2.87),(5.51,5.68)):
        tube(rail,"Steel",(u,0,z+1),(v,inset,z+1.11),.047)
    for u,v in ((15,4),(21,4),(26,7.6),(27.8,12),(22,18.85),(-5.7,-12),(-4.8,-6)):
        table(cafe,u,v,z)
    for u,v in ((1.61,4.4),(8.48,3.62)):
        table(cafe,u,v,z,True)
    f.finish((17.6,.65,8.25))


def bicycle(p, x, y, z, angle, paint):
    """Low-poly rental cycle with open rims, dropped top bar and a rear rack."""
    def pt(u,h,v=0):
        return x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z+h
    def rod(a,b,r=.027,m=paint):
        tube(p,m,pt(*a),pt(*b),r,5)
    for u in (-.55,.55):
        def wheel(i,r=.302,w=0):
            return pt(u+r*cos(i*tau/16),.341+r*sin(i*tau/16),w)
        # Four facets across the tyre profile, with a pale inner rim.
        for i in range(16):
            profile = [(.341,0),(.31,-.037),(.269,0),(.31,.037)]
            for j,(a,b) in enumerate(edges(profile)):
                p.face("Ebon" if j in (0,3) else "Chrome",wheel(i,*a),wheel(i+1,*a),
                       wheel(i+1,*b),wheel(i,*b))
        for i in range(0,16,2):
            p.face("Zinc",pt(u,.341),wheel(i,.28),wheel(i+.14,.28))
        rod((u,.341,-.06),(u,.341,.06),.046,"Zinc")
    for a,b in [((-.55,.341),(-.05,.29)),((-.55,.341),(-.17,.73)),
                ((-.05,.29),(-.19,.86)),((-.05,.29),(.41,.68)),
                ((-.13,.58),(.38,.82)),((.55,.341),(.361,.91))]:
        rod(a,b)
    rod((.361,.91),(.32,1.04),.023,"Chrome")
    rod((.32,1.04,-.255),(.32,1.04,.255),.022,"Night")
    rod((-.30,.88),(-.1,.88),.052,"Ebon")
    rod((-.05,.29,-.094),(-.05,.29,.094),.078,"Night")
    rod((-.76,.727),(-.28,.727),.019,"Steel")
    rod((-.55,.341),(-.69,.727),.016,"Zinc")


def moses(env):
    f = Front(env,MOSES,1,0)
    deck = f.part(5,"649 | Sky blue plinth")
    roof = f.part(5,"649 | High shed and lower lean-to")
    piers = f.part(5,"649 | Perimeter canopy supports")
    screen = f.part(5,"Mid 649 | Curved parapet and return")
    truss = f.part(5,"Mid 649 | Vent strip and purlins")
    kiosk = f.part(6,"Mid 649 | Open workshop counter")
    rafters = f.part(5,"Near 649 | Standing seams and braces")
    gates = f.part(5,"Near 649 | Gates and rails")
    joinery = f.part(6,"Near 649 | Workshop shelves")
    entry = f.part(7,"Near 649 | Poured entrance and stair")
    pad = 4.56
    a,b,c,d = f.ring
    deck.face("Salt",*((*q,pad) for q in [b,a,d,c]))
    for u,v in edges([b,a,d,c]):
        f.skirt(deck,"Pool",u,v,pad if max(u[1],v[1])<1 else 5.08)
    # Service block and raised solid knee walls on the two returns.
    deck.box("Ocean",.09,13.43,8.72,14.64,4.48,7.91)
    deck.box("Pool",.02,.29,.09,9.78,pad,5.39)
    deck.box("Pool",13.22,13.51,.09,10.52,pad,5.92)
    deck.box("Pool",4.66,13.39,.09,.36,pad,5.20)
    deck.box("Pool",.05,1.38,.09,.36,pad,5.22)
    # Profile in short arcs, with a separate light-coloured coping.
    wave = [(4.66,5.20),(5.23,5.22),(5.82,5.28),(6.27,5.54),
            (6.94,5.94),(7.53,5.97),(8.64,5.91),(9.51,5.72),(10.75,5.59),
            (11.31,5.66),(12.07,5.96),(12.48,6.34),(12.68,6.64),
            (12.77,6.96),(12.77,7.35),(13.39,7.35)]
    for (x,h),(r,t) in zip(wave,wave[1:]):
        if r>x:
            for v in (.09,.36):
                side = [(x,v,5.19),(r,v,5.19),(r,v,t),(x,v,h)]
                screen.face("Pool",*(side if v<.2 else side[::-1]))
        screen.face("Surf",(x,.09,h),(r,.09,t),(r,.36,t),(x,.36,h))
    screen.face("Pool",(13.39,.09,5.19),(13.39,.36,5.19),(13.39,.36,7.35),(13.39,.09,7.35))
    # The upper deck drains east. Its high edge shades an open louvred slot.
    sheet(roof,"Steel",[(0,0,8.27),(13.52,0,8.27),(13.52,9.8,9.68),(0,9.8,9.68)],.165,"Night","Zinc")
    sheet(roof,"Eave",[(0,9.02,8.74),(13.52,9.02,8.74),(13.52,14.71,8.05),(0,14.71,8.05)],.18,"Steel")
    roof.box("Night",0,13.52,.025,.26,7.78,8.23)
    for x in (.34,4.89,9.28,13.12):
        piers.box("Night",x-.094,x+.094,.43,.62,pad,8.13)
        truss.box("Steel",x-.098,x+.098,8.44,8.64,pad,9.38)
        tube(truss,"Steel",(x,.53,8.01),(x,9.66,9.33),.13,4)
        for v in (.48,8.54):
            truss.box("Ocean",x-.17,x+.17,v-.17,v+.17,pad,5.01)
        for s in (-1,1):
            if 0<x+1.09*s<13.5:
                tube(rafters,"Night",(x,.53,7.01),(x+1.09*s,.53,8.05),.075,4)
    for x in (.34,13.12):
        for y in (3.36,6.24):
            truss.box("Night",x-.085,x+.085,y-.085,y+.085,5.27,8.11+.144*y)
        guard(gates,(x,.57),(x,8.45),5.38 if x<1 else 5.91,.77)
    for i in range(5):
        z = 8.68+i*.16
        truss.box("Zinc",.17,13.35,9.12,9.37,z,z+.081)
    for i in range(26):
        x = .13+i*.53
        tube(rafters,"Zinc",(x,0,8.27),(x,9.8,9.68),.029,4)
        tube(rafters,"Steel",(x,9.4,8.696),(x,14.71,8.05),.028,4)
    for i in range(7):
        y = .57+i*1.46
        z = 7.93+.144*y
        rafters.box("Night",.12,13.39,y,y+.095,z,z+.13)
    for x in (1.42,4.67,9.31,12.72):
        tube(gates,"Night",(x,.41,pad),(x,.41,7.98),.052)
    guard(gates,(4.81,.41),(12.69,.41),5.64,.94,1.96)
    # Leave the sight line to the bikes open between the shaded columns.
    doors(joinery,3.1,8.72,pad,2.34)
    kiosk.box("Saffron",5.1,11.89,6.64,7.48,pad,5.56)
    kiosk.box("Rattan",4.93,12.05,6.51,7.59,5.56,5.69)
    kiosk.box("Bottle",5.31,11.63,8.61,8.78,5.25,7.35)
    for h in (5.85,6.51,7.12):
        joinery.box("Rattan",5.22,11.72,8.23,8.73,h,h+.06)
    for i in range(12):
        x = 5.5+i*.52
        h = 5.91 if i%3 else 6.57
        post(joinery,("Tangerine","Pool","Butter","Spearmint")[i%4],(x,8.46),.126,h,h+.225,6)
    for x in (1.34,6.45,9.6):
        kiosk.box("Bottle",x,x+2.63,14.56,14.68,6.12,7.49)
        joinery.box("Surf",x-.08,x+2.71,14.56,14.72,6.08,6.18)
    for i in range(6):
        h = 5.66+i*.27
        joinery.box("Steel",13.36,13.48,10.32,13.63,h,h+.164)
    joinery.box("Night",.026,.14,10.35,12.34,4.92,7.35)
    for i,(x,y,angle,mat) in enumerate([(1.44,2.11,.22,"Tangerine"),(5.55,2.04,.68,"Saffron"),
                                         (7.43,2.04,.76,"Spearmint"),(9.35,2.04,.82,"Vermilion"),
                                         (11.28,2.04,.86,"Butter"),(1.51,5.06,-.28,"Surf")]):
        bicycle(f.part(6,f"Near 649 | Rental cycle {i+1}"),x,y,pad,angle,mat)
    # Let the display cycle follow the crossfall at both tyre contacts.
    demo = f.part(6,"Near 649 | Forecourt cycle")
    bicycle(demo,6.31,-1.16,0,0,"Tangerine")
    demo.points = [(x,y,z+f.ground((x,y))+.038) for x,y,z in demo.points]
    f.pavement(entry,"Salt",[(.02,-3.28),(8.2,-3.28),(8.2,0),(.02,0)])
    for x in (1.1,4.95,7.35):
        f.pavement(entry,"Greywacke",[(x,-3.28),(x+.027,-3.28),(x+.027,0),(x,0)],.043)
    stair(f,entry,gates,1.41,4.62,-1.48,1.48,pad,4)
    f.finish((3.41,1.8,5.46))


def model(env):
    env.kit.CREDIT += " Original artwork © Open PTY contributors, CC BY 4.0."
    env.kit.bpy.context.scene["Credit"] = env.kit.CREDIT
    restaurant(env)
    pencas(env)
    moses(env)


if __name__ == "__main__":
    build("amadorlocal",PLAN,model,PAINT,GROUPS)
