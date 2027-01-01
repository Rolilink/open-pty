# SPDX-License-Identifier: GPL-3.0-or-later
"""H4 · Santa Ana #1599. Run after scripts/peatonal_plan.py --write.

Original geometry CC BY 4.0. Projected data © OpenStreetMap contributors
ODbL 1.0. Quick study on the retained city wearing surfaces, no suppression.
The two Avenida Central Commons views show faded red and grey pavers,
plain slab seats, planted pots and dark disc lamps. santapaseo 0/1
show a deep frontage shadow, pale jointed walk and contrasting edge. The
first santacentral view and santashop 0 are obscured. santacentral 1 shows
slatted seats, a planted margin, palms and ochre curb paint. santashop 1
shows a broken edge beside a narrow frontage. These are local cues, not a
survey of finishes. Bond scale, planter and lamp positions, plant form and dimensions
are estimates. No tactile, drain or access inventory inferred.

Mesh and colour batching adapted from saberverde.py (GPL-3.0-or-later).
"""
from collections import Counter, defaultdict
import json
from math import ceil, cos, dist, sin, tau
from os import environ
from pathlib import Path
from random import Random
import subprocess

import bpy
from shapely import (LineString, MultiPoint, Point, Polygon, box,
                     constrained_delaunay_triangles, union_all)
from shapely.geometry.polygon import orient

ROOT = Path(__file__).resolve().parents[2]
FILE = Path(__file__).resolve()
PIN = '1edbd8f46cd30d4edc30226e229505e09a407c47c96eb37adcc298516842ed55'
CREDIT = 'Open PTY • La Peatonal CC BY 4.0 • © OpenStreetMap contributors ODbL 1.0'


def guard():
    for p in (ROOT / '.cache/PAUSE', Path(environ.get('OPEN_PTY_PAUSE', '.cache/PAUSE'))):
        if p.exists() or p.is_symlink():
            raise SystemExit('Paused')


def read(path):
    return json.loads((ROOT / path).read_bytes())


guard()
plan = read(FILE.with_suffix('.plan.json'))
assert plan['pin'] == PIN
area = plan['regions']['peatonal']
east, south = area['base']
data = plan['features']
paths = plan['display']
tile = read('public/city/-2_0.json')
route = union_all([LineString(r['points']) for r in paths.values()])
parts, counts = [], Counter()
rng = Random(1599)


def shift(p, a, along, across=0):
    return p[0]+a[0]*along-a[1]*across, p[1]+a[1]*along+a[0]*across


def axis(a, b):
    d = dist(a, b)
    return (b[0]-a[0])/d, (b[1]-a[1])/d


def tone(hexcode):
    return tuple(((int(hexcode[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (0, 2, 4)) + (1,)


class Part:
    """Named editable part. Construct in east, south, up and reflect on save."""
    def __init__(self, collection, name):
        self.collection, self.name = collection, name
        self.faces = []
        parts.append(self)

    def face(self, color, *points):
        self.faces.append((color, points))

    def solid(self, color, lo, hi, foot=True):
        if foot:
            self.face(color, *reversed(lo))
        self.face(color, *hi)
        for i in range(len(lo)):
            self.face(color, lo[i-1], lo[i], hi[i], hi[i-1])

    def post(self, color, p, q, bottom, top, r, tip, sides=6, foot=True):
        def section(c, h, radius):
            return [(c[0]+radius*cos(tau*i/sides), c[1]+radius*sin(tau*i/sides), h)
                    for i in range(sides)]
        self.solid(color, section(p, bottom, r), section(q, top, tip), foot)

    def bar(self, color, p, a, length, width, bottom, top):
        corners = [shift(p, a, i*length/2, j*width/2)
                   for i, j in ((-1,-1), (1,-1), (1,1), (-1,1))]
        self.solid(color, [(*q, bottom) for q in corners], [(*q, top) for q in corners])


def obstacles():
    # Collision envelopes only. Include projecting storefront geometry and
    # the complete city footprint even when a detailed shell replaces it.
    masks = []
    for _, _, _, rings, *_ in tile['buildings']:
        shape = Polygon(rings[0], rings[1:]).buffer(0)
        if route.distance(shape) < 30:
            masks.append(shape)
    for folder in ('streets', 'blocks/santa-ana', 'blocks/san-felipe',
                   'blocks/calidonia', 'centro'):
        for row in read(f'public/{folder}/-2_0.json').values():
            x, z = row['center']
            if route.distance(Point(x, z)) < 100:
                hull = MultiPoint([(x+a/100, z+b/100) for a, b, _ in row['vertices']]).convex_hull
                if hull.distance(route) < 30:
                    masks.append(hull)
    print('City and district envelopes', len(masks))
    streets, cuts = [], []
    for i, width, bridge, pts in tile['roads']:
        line = LineString(pts)
        if route.distance(line) > 30:
            continue
        key = f'w{i}'
        pad = line.buffer(width/2 + (1 if width >= 7 else 0))
        streets.append(pad)
        if key in paths:
            assert paths[key] == dict(width=width, points=pts) and not bridge
        else:
            cuts.append(pad.buffer(.14 if width == 2 else .65))
    for row in data.values():
        tags, points = row['tags'], row['points']
        if 'barrier' in tags or 'entrance' in tags or 'highway' in tags and len(points) == 1:
            cuts.append(Point(points[0]).buffer(4 if 'highway' in tags else 1.8))
    buildings = union_all(masks)
    greens = [Polygon(row['points']).buffer(0) for row in data.values() if 'landuse' in row['tags']]
    return buildings, union_all(streets), union_all([buildings.buffer(.45), *greens, *cuts])


buildings, streets, avoid = obstacles()
# Use display_grade at exactly the road vertices sampled by Batch.street.
# Terrain away from the strip uses the same display function.
def samples(points):
    code = """import {grade} from './scripts/display_grade.mjs'
import {readFileSync} from 'node:fs'
process.stdout.write(JSON.stringify(JSON.parse(readFileSync(0)).map(([x,z])=>grade(x,z))))"""
    return json.loads(subprocess.check_output(
        ['node', '--input-type=module', '-e', code], cwd=ROOT,
        input=json.dumps(points).encode()))


class Span:
    def __init__(self, key, a, b):
        self.key, self.a, self.dir = key, a, axis(a, b)
        self.length = dist(a, b)
        n = ceil(self.length/12)
        self.stations = [-.45] + [self.length*i/n for i in range(1, n)] + [self.length+.45]
        self.nodes = [(s, v) for s in self.stations for v in (-2.5, 2.5)]

    def xy(self, s, v):
        return shift(self.a, self.dir, s, v)

    def height(self, s, v):
        # SW-NE diagonal in strip coordinates, from (start,+) to (end,-).
        for a, b in zip(self.stations, self.stations[1:]):
            if s <= b:
                u, w = (s-a)/(b-a), (v+2.5)/5
                h = self.h
                if u+w <= 1:
                    return h[a,-2.5]*(1-u-w)+h[b,-2.5]*u+h[a,2.5]*w
                return h[b,2.5]*(u+w-1)+h[b,-2.5]*(1-w)+h[a,2.5]*(1-u)
        raise ValueError(s)

    def point(self, s, v, lift):
        return *self.xy(s, v), self.height(s, v)+lift

    def outline(self, lo, hi, width):
        return Polygon([self.xy(x, y) for x, y in rect(lo, hi, -width, width)])


def rect(a, b, c, d):
    return [(a,c), (b,c), (b,d), (a,d)]


spans = [Span(key, a, b) for key in plan['paths'] for a, b in
         zip(paths[key]['points'], paths[key]['points'][1:])]
anchors = {k: tuple(row['points'][0]) for k, row in data.items()
           if 'natural' in row['tags'] or 'amenity' in row['tags']}
ground = dict(zip(anchors.values(), samples(list(anchors.values()))))
heights = iter(samples([s.xy(*p) for s in spans for p in s.nodes]))
for span in spans:
    span.h = {p: next(heights)+.395 for p in span.nodes}


def panels(span):
    # Reserve cross streets, footway returns, gates and the inner corner
    # of each bend. Narrow the finish where the tile has parallel walks.
    # The existing 5 m walk stays in place through every omitted interval.
    free = LineString([(1.55, 0), (span.length-1.55, 0)])
    for w in (2.36, 2.02, 1.68, 1.32, .96, .86):
        for piece in list(getattr(free, 'geoms', [free])):
            if piece.is_empty:
                continue
            a, _, b, _ = piece.bounds
            n = ceil(b-a)
            start = None
            for j in range(n+1):
                u = a+(b-a)*j/n
                ok = j < n and not span.outline(u, u+(b-a)/n, w).intersects(avoid)
                if ok and start is None:
                    start = u
                if not ok and start is not None:
                    if u-start >= (6 if w > 1.4 else 2):
                        yield start+.02, u-.02, w
                        free = free.difference(box(start-.01, -1, u+.01, 1))
                    start = None


def surface(span, part, color, points, lift, bottom=.016, relief=True):
    # Split the top at each diagonal and station, including long ribbons.
    # Cut in strip space so the reveal stays constant even at a grade break.
    def clip(poly, signed):
        out = []
        for i, q in enumerate(poly):
            p = poly[i-1]
            a, b = signed(*p), signed(*q)
            if a*b < 0:
                out.append(tuple(x+(y-x)*a/(a-b) for x,y in zip(p,q)))
            if b >= 0:
                out.append(q)
        return out

    lo, hi = min(p[0] for p in points), max(p[0] for p in points)
    for a, b in zip(span.stations, span.stations[1:]):
        if lo >= b or hi <= a:
            continue
        ring = clip(clip(points, lambda x,y: x-a), lambda x,y: b-x)
        for sign in (-1,1):
            cut = clip(ring, lambda x,y: sign*((x-a)/(b-a)+(y-2.5)/5))
            if len(cut) < 3:
                continue
            top = [span.point(*p, lift) for p in cut]
            for i in range(2,len(top)):
                p, q, r = top[0], top[i-1], top[i]
                if (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]) > 2e-6:
                    part.face(('Concrete',color), p,q,r)
    if not relief:
        return
    # Only perimeter faces descend into the bed. Do not close internal
    # diagonals twice. Split each return where it crosses a plane boundary.
    for j, (x,y) in enumerate(points):
        u,v = points[j-1]
        dx,dy = x-u,y-v
        cuts = {0., 1.}
        for a,b in zip(span.stations, span.stations[1:]):
            if dx and 0 < (a-u)/dx < 1:
                cuts.add((a-u)/dx)
            slope = dx/(b-a)+dy/5
            if slope:
                t = ((a-u)/(b-a)+(2.5-v)/5)/slope
                if 0 < t < 1 and a < u+dx*t < b:
                    cuts.add(t)
        previous = None
        for t in sorted(cuts):
            p = u+dx*t, v+dy*t
            if previous is not None and dist(previous,p) > .0002:
                part.face(('Concrete','887464'), span.point(*previous,bottom),
                          span.point(*p,bottom), span.point(*p,lift), span.point(*previous,lift))
            previous = p


def finish(span, lo, hi, w, index):
    key = span.key
    name = f'{key} · {index:02}'
    base = Part('Bordes', 'Solera '+name)
    detail = Part('Despiece', 'Near Juntas '+name)
    stones = data[key]['tags'].get('surface') == 'paving_stones'
    # Untagged and asphalt sections keep their tile finish. Jointed pale
    # margins take their scale from the sheltered walk in santapaseo 1.
    if stones:
        surface(span, base, '796e6d', rect(lo,hi,-w,w), .016, -.003)
    for sign in (-1,1):
        def side(a,b,c,d):
            return rect(a,b,*sorted([sign*(w-c),sign*(w-d)]))
        if not stones:
            surface(span, base, '968678', side(lo,hi,0,.24), .016, -.003)
        n = ceil((hi-lo)/.82)
        for i in range(n):
            a,b = lo+i*(hi-lo)/n,lo+(i+1)*(hi-lo)/n
            surface(span, detail, rng.choice(['d5bd97','d2ba99','c9b596','ddc7a7']),
                    side(a+.009,b-.009,.012,.227), .028)
        if not stones:
            continue
        if w < 1.15:
            surface(span, base, '793f32', side(lo,hi,.245,.335), .029)
            continue
        surface(span, base, '956560', side(lo,hi,.245,.45), .029)
        surface(span, base, 'bfb5ab', side(lo,hi,.46,.535), .028)
    if not stones:
        return
    # Simplified herringbone. Two dominoes in each four-cell repeat.
    # Clip to the perimeter. Interior pavers use open top faces 6 mm above
    # the continuous joint bed, keeping the finer bond under the mesh limit.
    width = w-(.35 if w < 1.15 else .55)
    cols = max(2,round(2*width/.217))
    rows = max(2,round((hi-lo)/.219))
    a,b = (hi-lo)/rows,2*width/cols
    greys = ['998e8c','928684','a59994','948b8a','978a89']
    reds = ['af736f','a26f70','ad7371','b57e76','af7d7b']
    filled = 0
    for i in range(-1,rows):
        for j in range(-1,cols):
            turn = (i-j)%4
            if turn not in (0,3):
                continue
            u,t = max(0,i),min(rows,i+(2 if turn==0 else 1))
            v,r = max(0,j),min(cols,j+(2 if turn==3 else 1))
            if u >= t or v >= r:
                continue
            filled += (t-u)*(r-v)
            tone = rng.choice(reds if ((u+t)*.5*a)%5 < 1.62 else greys)
            surface(span,detail,tone,rect(lo+a*u+.004,lo+a*t-.004,
                                          -width+b*v+.004,-width+b*r-.004),
                    .022, relief=False)
            counts['ashlars'] += 1
    assert filled == rows*cols
    if w >= 2.02 and hi-lo >= 15:
        # Keep two clear strips at least 1.60 m wide even at the pot rim.
        # The reference has a much wider plaza. Use a longitudinal seat.
        n = max(1,int((hi-lo)/26))
        for i in range(n):
            furniture(span,lo+(i+.5)*(hi-lo)/n, w, name+f' · {i}')


def furniture(span,s,w,name):
    assert w-.41 >= 1.60 and span.outline(s-3.5,s+3.5,w).disjoint(avoid)
    p = span.xy(s,0)
    h = span.height(s,0)
    part = Part('Mobiliario','Estimado '+name)
    pale = 'Concrete','e3dbce'
    grey = 'Concrete','b7b3aa'

    def ring(d,dy):
        length = d if name.startswith('w140590574') else d*1.37
        return [(*span.xy(s+u,v),h+dy) for u,v in rect(-length,length,-d,d)]

    foot = .239 if name.startswith('w140590574') else .392
    bottom,lip = ring(foot,-.025),ring(.41,.862)
    inner,soil = ring(.329,.862),ring(.319,.79)
    for i in range(4):
        part.face(grey,bottom[i-1],bottom[i],lip[i],lip[i-1])
        part.face(pale,lip[i-1],lip[i],inner[i],inner[i-1])
        part.face(grey,inner[i-1],inner[i],soil[i],soil[i-1])
    part.face(('Paint','554137'),*soil)
    # Thin trunks and folded blades stay within the width of the pot.
    for j in range(3):
        d = cos(j*tau/3),sin(j*tau/3)
        q,t = shift(p,d,.076),shift(p,d,.128)
        y = h+1.46+j*.145
        part.post(wood('77583f'),q,t,h+.765,y,.035,.019,5,False)
        for i in range(7):
            a = (i+j*.33)*tau/7
            v = cos(a),sin(a)
            tip = shift(t,v,.273)
            l,r = (shift(t,v,.132,u) for u in (-.052,.052))
            color = wood(['628044','739343','436840'][i%3])
            part.face(color,(*t,y-.13),(*l,y+.12),(*tip,y+.053),(*r,y+.12))
    # A second set of broad, arching leaves reaches just beyond the stems.
    fan = Part('Mobiliario','Near Hojas '+name)
    for i in range(27):
        a = i*2.39996
        d = cos(a),sin(a)
        j = (i%7)/7
        r = .218+.175*j
        stem = shift(p,d,.052)
        mid = shift(p,d,r*.57)
        tip = shift(p,d,r)
        y = h+1.15+.43*(1-j)+.12*sin(a*3)
        for side in (-1,1):
            fold = shift(mid,d,0,.067*side)
            col = wood(['728948','5e8340','537538','749953'][i%4])
            fan.face(col,(*stem,h+.95),(*mid,y+.15),(*fold,y+.10))
            fan.face(col,(*fold,y+.10),(*mid,y+.15),(*tip,y-.192))
    # Embed the two feet at local grade and maintain a flat sitting surface.
    z = span.height(s+1.84,0)
    for u in (1.2,2.48):
        part.bar(grey,span.xy(s+u,0),span.dir,.265,.411,
                 span.height(s+u,0)-.041,z+.119)
    def slab(x,v,y):
        return [(*span.xy(s+1.84+a,b),y) for a,b in rect(-x,x,-v,v)]
    edge = slab(.955,.269,z+.442)
    inset = slab(.931,.245,z+.465)
    low = slab(.955,.269,z+.114)
    for i in range(4):
        part.face(pale,low[i-1],low[i],edge[i],edge[i-1])
        part.face(pale,edge[i-1],edge[i],inset[i],inset[i-1])
    part.face(pale,*inset)
    part.face(grey,*reversed(low))
    lamp = span.xy(s-2.32,0)
    y = span.height(s-2.32,0)
    dark = 'Metal','32343b'
    for a,b,r,t,color in [(-.06,.26,.126,.098,dark),(.25,4.07,.067,.047,dark),
                          (4.06,4.24,.066,.22,('Glass','ece6d1')),
                          (4.24,4.31,.31,.302,dark),(4.31,4.4,.302,.076,dark)]:
        part.post(color,lamp,lamp,y+a,y+b,r,t,8,False)
    counts['estimated planter, seat and lamp sets'] += 1
    print('Furniture',span.key,*(round(x,3) for x in p),round(h,3),round(w-.41,2))



def fit_returns(pads):
    """Fit quiet aprons to exposed tile ends without spanning a crossing."""
    closed = union_all([avoid, *pads])
    total = 0
    for i, span in enumerate(spans):
        if data[span.key]['tags'].get('surface') != 'paving_stones':
            continue
        # Stay within the existing strip, including its 45 cm end overlap.
        footprint = span.outline(-.40,span.length+.40,2.455)
        fill = footprint.difference(closed.buffer(.008,quad_segs=2))
        if fill.area < .01:
            continue
        part = Part('Bordes',f'Mid Empalme {i:02}')
        area = 0
        dx,dz = span.dir
        for a,b in zip(span.stations,span.stations[1:]):
            for vertices in ([(a,2.5),(a,-2.5),(b,-2.5)],
                             [(a,2.5),(b,-2.5),(b,2.5)]):
                tri = Polygon([span.xy(*uv) for uv in vertices])
                piece = fill.intersection(tri)
                if piece.area < .0005:
                    continue
                for t in constrained_delaunay_triangles(piece).geoms:
                    if t.area < .0003:
                        continue
                    points = []
                    for x,z in list(orient(t).exterior.coords)[:-1]:
                        u,v = x-span.a[0], z-span.a[1]
                        h = span.height(u*dx+v*dz,v*dx-u*dz)
                        points.append((x,z,h+.014))
                    assert len(points)==3
                    part.face(('Concrete','998987'), *points)
                    area += t.area
        assert fill.disjoint(avoid) and 0 <= fill.area-area+.00001 < .04
        closed = closed.union(fill)
        total += area
    print('Apron area',round(total,2))


def pave():
    done = []
    lengths = Counter()
    for s in spans:
        guard()
        for a,b,w in panels(s):
            pad = s.outline(a,b,w)
            assert pad.disjoint(avoid) and all(pad.disjoint(old) for old in done)
            done.append(pad)
            finish(s,a,b,w,len(done))
            lengths[s.key] += b-a
    fit_returns(done)
    print('Applied metres', {k: round(v,2) for k,v in lengths.items()},sum(lengths.values()))
    print('Minimum building reserve', min(p.distance(buildings) for p in done))
    assert set(lengths) == set(paths)


def wood(color):
    return 'Paint', color


iron = 'Metal', '30444a'
edge = 'Metal', '566663'
used = []


def seats():
    # Aim toward the closest path. The whole bench, not just its centre,
    # must be clear of the path, the planting trunks and previous seats.
    for key, p in anchors.items():
        if not data[key]['tags'].get('amenity'):
            continue
        q = streets.boundary.interpolate(streets.boundary.project(Point(p))).coords[0]
        dx, dz = axis(p,q)
        along = dz,-dx
        pad = Polygon([shift(p,along,x,z) for x,z in rect(-.94,.94,-.34,.28)])
        if (pad.distance(streets) < .08 or pad.distance(buildings) < 1 or
                any(pad.distance(other) < .25 for other in used)):
            print('Reserve footway', key)
            continue
        used.append(pad)
        counts['benches'] += 1
        part = Part('Bancas', 'Listones '+key)
        trim = Part('Bancas', 'Near Pernos '+key)
        h = ground[p]
        def bar(color, x, y, length, width, low, high):
            part.bar(color, shift(p,along,x,y), along,length,width,h+low,h+high)

        bar(iron,0,0,1.33,.06,.18,.235)
        slats = ['9f5134','b15c38','a54e2d','b46840','96472b']
        for j in range(5):
            bar(wood(slats[j]),0,.186-j*.092,1.81,.08,.413,.456)
        for j in range(3):
            bar(wood(slats[3-j]),0,-.196-.02*j,1.81,.046,.55+.126*j,.66+.126*j)
        for sign in (-1,1):
            x = sign*.63
            bar(iron,x,0,.105,.43,-.095,.095)
            bar(edge,x,0,.08,.19,.09,.37)
            bar(iron,x,0,.085,.47,.362,.413)
            # Raked back support and cast arm rests.
            a,b = [shift(p,along,x,v) for v in (-.202,-.273)]
            part.post(iron,a,b,h+.36,h+.89,.043,.034,8)
            bar(iron,x,.134,.042,.048,.45,.648)
            bar(edge,x,-.034,.061,.40,.637,.673)
            for j in range(3):
                a = shift(p,along,x,-.168-.02*j)
                trim.bar(('Metal','ad9765'),a,along,.017,.012,h+.596+j*.126,h+.613+j*.126)


def palm(key,p,radius):
    part = Part('Palmas','Estípite y corona '+key)
    detail = Part('Palmas','Near Pínnulas '+key)
    h = ground[p]
    top = h+rng.uniform(4.35,5.65)*min(1, .62+.32*radius)
    phi = rng.random()*tau
    angle = cos(phi),sin(phi)
    cap = shift(p,angle,.19)
    for i in range(9):
        u,v = i/9,(i+1)/9
        a,b = shift(p,angle,.19*u*u),shift(p,angle,.19*v*v)
        low,high = h-.16+(top-h+.16)*u,h-.16+(top-h+.16)*v
        part.post(wood('857158' if i%2 else '968063'),a,b,low,high,
                  .19 if not i else .136,.123,9,False)
        detail.post(wood('604b39'),b,b,high-.048,high+.006,.136,.147,9,False)
    part.post(wood('758338'),cap,cap,top-.28,top+.28,.17,.098,8)
    for i in range(14):
        t = phi+i*2.39996
        d = cos(t),sin(t)
        reach = radius*rng.uniform(.78,1) * (1 if i<10 else .62)
        rise = (.46+.083*i)*min(1, radius)
        drop = (1.65-.074*i)*min(1, radius)
        def leaf(u, v=0, fall=0):
            q = shift(cap,d,u*reach,v+.095*u*u)
            return *q, top+.13+rise*(2*u-u*u)-drop*u*u-fall

        shade = wood(rng.choice(['386746','5d8037','427349','698a3c','457945']))
        sun = wood(rng.choice(['779545','8caa52','5d8d4c','779636']))
        for j in range(8):
            a,b = j/8,(j+1)/8
            for side in (-1,1):
                width = side*(.019+.089*sin(tau*(a+b)/4))*min(1, radius)
                A,B = leaf(a),leaf(b)
                C,D = leaf(b,width,.04),leaf(a,width,.04)
                part.face(shade if side<0 else sun, *((A,B,C,D) if side>0 else (D,C,B,A)))
                # Swept, drooping leaflets. Leave narrow slits of daylight.
                for k in range(2):
                    u = a+k/16
                    if u < .12 or u > .93:
                        continue
                    w = side*reach*.157*sin(u*3.14)
                    detail.face(shade if k else sun,leaf(u),leaf(u+.057),
                                leaf(u+.13,w,.16+abs(w)*.49),leaf(u+.128,w*.81,.16+abs(w)*.49))
    envelope = MultiPoint([(x,z) for obj in (part,detail) for _,face in obj.faces
                           for x,z,_ in face]).convex_hull
    assert envelope.disjoint(streets) and envelope.disjoint(buildings), key
    counts['palms'] += 1


def island(key, outline):
    # Segmented, shallow ochre kerb inspired by the district intersection.
    # Follow only the inside of the mapped turf. Stop clear of the bend.
    part = Part('Jardines', 'Cordón '+key)
    ring = orient(outline.buffer(-.16, join_style='mitre'))
    outer = list(ring.exterior.coords)
    inner = list(orient(ring.buffer(-.17, join_style='mitre')).exterior.coords)
    assert len(inner) == len(outer)
    blocks = []
    for i in range(1,len(outer)):
        a,b = outer[i-1:i+1]
        c,d = inner[i-1:i+1]
        n = ceil(dist(a,b)/.82)
        def mix(p,q,t):
            return tuple(x+(y-x)*t for x,y in zip(p,q))
        for j in range(n):
            u,v = (j+.009)/n,(j+.991)/n
            poly = [mix(a,b,u),mix(a,b,v),mix(c,d,v),mix(c,d,u)]
            shape = Polygon(poly)
            if streets.distance(shape) > .20 and outline.contains(shape):
                blocks.append(poly)
    ground_y = iter(samples([p for block in blocks for p in block]))
    for quad in blocks:
        hs = [next(ground_y) for p in quad]
        low = [(*p,h-.05) for p,h in zip(quad,hs)]
        shoulder = [(*p,h+.118) for p,h in zip(quad,hs)]
        part.solid(('Concrete','aa8b54'),low,shoulder,False)
        top = [(*p,h+.156) for p,h in zip(quad,hs)]
        part.solid(('Concrete','dca94e'),shoulder,top,False)
    counts['kerb units'] = len(blocks)


def landscape():
    rng.seed(12297359281)
    for key,p in anchors.items():
        if 'natural' not in data[key]['tags']:
            continue
        pt = Point(p)
        if pt.distance(streets) < .55:
            print('Reserve crossing',key)
            continue
        r = min(2.75, pt.distance(streets)-.32, pt.distance(buildings)-.5)
        # Keep tall crowns separate while letting them shade adjacent seats.
        r = min([r]+[dist(p,q)*.45 for k,q in anchors.items()
                     if k != key and 'natural' in data[k]['tags']])
        palm(key,p,r)
        used.append(pt.buffer(.26))
    seats()
    # Plant only in the mapped beds and the grass island. Keep a shoulder
    # along every path, including those entirely inside the plaza polygon.
    clumps = []
    for key,row in data.items():
        if 'landuse' not in row['tags']:
            continue
        outline = Polygon(row['points'])
        bed = outline.difference(streets.buffer(.25)).difference(union_all(used)).buffer(-.32)
        if row['tags']['landuse'] == 'grass':
            bed = bed.intersection(outline.buffer(-.64))
        part = Part('Jardines','Mid Cubresuelo '+key)
        if row['tags']['landuse'] == 'grass':
            island(key, outline)
        x,z,u,v = outline.bounds
        existing = []
        for _ in range(int(outline.area*4)):
            p = rng.uniform(x,u),rng.uniform(z,v)
            if not bed.contains(Point(p)) or any(dist(p,q)<.82 for q in existing):
                continue
            existing.append(p)
            clumps.append((part,p,row['tags']['landuse']=='grass'))
    for (part,p,grass), h in zip(clumps,samples([p for _,p,_ in clumps])):
        r = rng.uniform(.16,.30)
        top = h+r*(.53 if grass else 1.25)
        shade = rng.choice(['47733c','628449','6e903d','587737','627731'])
        phase = rng.random()*tau
        for i in range(6):
            a = phase+i*tau/6
            d = cos(a),sin(a)
            q = shift(p,d,r*rng.uniform(.75,1))
            left,right = [shift(p,d,r*.57,r*k) for k in (-.24,.24)]
            tip = (*q,top-rng.uniform(.06,.13)*r)
            root = (*p,h-.06)
            ridge = (*shift(p,d,r*.45),top+.034)
            for side,base,col in ((-1,left,shade),(1,right,'90a64b')):
                flank = (*base,h+(top-h)*.61)
                face = root,flank,tip,ridge
                part.face(wood(col),*(face if side<0 else reversed(face)))
    counts['tufts'] = len(clumps)


def material(name, rgba):
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    mat.diffuse_color = rgba
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = rgba
    shader.inputs['Roughness'].default_value = .76
    mat.use_backface_culling = False
    return mat


def mesh_object(name, collection, vertices, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    assert not mesh.validate(), name
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return mesh


def build():
    guard()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene['credit'] = CREDIT
    scene['scope'] = 'Quick • Santa Ana #1599 • estimated paving and planting • access unverified'
    scene['base'] = area['base']
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'
    # Factory workspaces include a file browser with a machine-specific path.
    for screen in bpy.data.screens:
        for panel in screen.areas:
            for space in panel.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    space.params.directory = b'/' * len(space.params.directory)
                    space.params.directory = b'//'
    blend = FILE.with_suffix('.blend')
    export = FILE.with_suffix('.glb')
    assert not blend.is_symlink() and not export.is_symlink()
    heights = [y for part in parts for _, face in part.faces for _, _, y in face]
    datum = min(heights)
    scene['groundM'] = datum
    scene['heightM'] = max(heights)-datum
    materials, collections = {}, {}
    batches = defaultdict(list)
    lod = Counter()
    for part in parts:
        if not part.faces:
            continue
        if part.collection not in collections:
            coll = bpy.data.collections.new(part.collection)
            scene.collection.children.link(coll)
            collections[part.collection] = coll
        vertices, faces, slots = {}, [], {}
        for color, face in part.faces:
            slots.setdefault(color, len(slots))
            faces.append([vertices.setdefault((x-east, south-z, h-datum), len(vertices))
                          for x, z, h in reversed(face)])
        mesh = mesh_object(part.name, collections[part.collection], list(vertices), faces)
        for key in slots:
            if key not in materials:
                materials[key] = material(' '.join(key), tone(key[1]))
            mesh.materials.append(materials[key])
        for polygon, (key, _) in zip(mesh.polygons, part.faces):
            polygon.material_index = slots[key]
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            group, color = part.faces[tri.polygon_index][0]
            points = tuple(tuple(mesh.vertices[i].co) for i in tri.vertices)
            assert tri.area > 1e-7, part.name
            batches[group].append((points, tone(color)))
        n = len(mesh.loop_triangles)
        lod['near'] += n
        if not part.name.startswith('Near '):
            lod['mid'] += n
            if not part.name.startswith('Mid '):
                lod['far'] += n
    assert lod['near'] < 85000, lod
    guard()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=False, copy=True)
    # Group native triangles in memory only. The near GLB uses linear
    # vertex colours and has one primitive per material family.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert set(batches) == {'Concrete', 'Glass', 'Metal', 'Paint'}
    for group, triangles in sorted(batches.items()):
        vertices, faces, colors = {}, [], []
        for points, rgba in triangles:
            faces.append([vertices.setdefault(p, len(vertices)) for p in points])
            colors.extend(rgba*3)
        mesh = mesh_object(group, bpy.context.scene.collection, list(vertices), faces)
        mesh.materials.append(material(group, (1, 1, 1, 1)))
        attr = mesh.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='CORNER')
        attr.data.foreach_set('color', colors)
        mesh.color_attributes.active_color = attr
    guard()
    bpy.ops.export_scene.gltf(filepath=str(export), export_format='GLB',
                              export_copyright=CREDIT, export_vertex_color='ACTIVE',
                              export_texcoords=False, export_animations=False, export_yup=True)
    raw = export.read_bytes()
    doc = json.loads(raw[20:20+int.from_bytes(raw[12:16], 'little')])
    primitives = [p for m in doc['meshes'] for p in m['primitives']]
    assert len(primitives) == 4 and all('COLOR_0' in p['attributes'] for p in primitives)
    assert not doc.get('images') and not doc.get('textures')
    assert sum(doc['accessors'][p['indices']]['count'] for p in primitives) == lod['near']*3
    print('peatonal', area['base'], 'groundM', datum,
          'heightM', round(max(heights)-datum, 5), 'triangles', dict(lod))
    print(dict(counts))


if __name__ == '__main__':
    pave()
    landscape()
    build()
