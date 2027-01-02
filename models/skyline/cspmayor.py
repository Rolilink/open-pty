# SPDX-License-Identifier: GPL-3.0-or-later
"""Casco Antiguo · Streets round Plaza Mayor: paving, kerbs, covers, tram rails and street furniture.

Mapped (OpenStreetMap): centre lines, the edge of the square, building outlines, gates, two trees.
Observed (Mapillary 2015 to 2026, Wikimedia Commons): dull red pavers laid across the street with
herringbone at the junctions, chipped yellow kerbs, white and bare runs, concrete walks, the slate
ring of the square with its brick course, collared covers and grates, the old tram rails, ball
bollards, iron lanterns, lift gates, the striped barrier, the steel gate of Calle 6ta, the block
planters, bed and white wall of the apron, the amber lamp in the passage of Calle 7a, zinc canopies,
and the two roofless fronts of Avenida B that have no mapped outline: one of thin brick and rubble
courses with a stone portal, one lime-washed with arched heads, paired brackets and scrolled rails.
Inferred: every width and height, positions within a few metres, hidden stretches of sidewalk, the
passage of Calle 7a beyond its mouth and its second lamp, the openings of the corner house, upper
floors and back sides of the ruins, planter spacing, width of the museum ramp, plant species.
Kerbs follow one smooth carriageway drawn over this plan and its neighbours, so none crosses a street.
No lettering, brand or vehicle is reproduced.
"""
from math import atan2, ceil, cos, dist, floor, hypot, pi, sin, tau
from pathlib import Path
from random import Random
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from shapely import (LineString, MultiLineString, MultiPoint, Point, Polygon, STRtree, box,  # noqa: E402
                     constrained_delaunay_triangles, get_parts, line_merge, polygonize, prepare,
                     unary_union, union_all, voronoi_polygons)

import street_flora as flora  # noqa: E402
import street_furniture as kit  # noqa: E402
from street_kit import ROAD, WALK, Frame, Scene, axis, blend, lines, newell, polygons, shift, smooth  # noqa: E402
from street_section import merge  # noqa: E402

scene = Scene(__file__, 1598)
rng = scene.rng
points = {k: [tuple(p) for p in scene.data[k]['points']] for k in scene.plan['streets']}


def shapes(rows):
    return union_all([Polygon(r[0], r[1:]).buffer(0) for r in rows])


# Colours ---------------------------------------------------------------------
PAVER = '8a5a4d'
LAID = ('Ground', PAVER, 'block')                # running bond, long side across the street
FISH = ('Ground', '865749', 'brick')             # 45 degree herringbone
BAND = ('Ground', '74483f', 'block')             # closing courses at each junction arm
GUTTER = ('Ground', '5f4640', 'block')           # damp, mossy foot of the kerb
FRESH = [('Ground', c, 'block') for c in ('9a5f4f', '7d5247', '93655a')]
CEMENT = [('Ground', c, 'broom') for c in ('97948b', '8d8a82', 'a09c92', '85837b', '928d82')]
COLLAR, IRON = ('Ground', '827d78', 'plain'), ('Ground', '55544f', 'tactile')
GRATE, STEEL = ('Ground', '5a5954', 'grate'), ('Ground', '6e6a66', 'plain')
SLATE = [('Ground', c, 'paver') for c in ('93958e', '8a8d87', '9c9d95', '84867f')]
CLAY = ('Ground', '8f5244', 'block')
YELLOW = ('c89a36', 'c0933c', 'b48b44', 'a47f4a', '8d744d')
WHITE = ('c9c5ba', 'bdb9ae', 'b0aca2')
BARE = ('8a857b', '807b72', '938e84')
DIRT, GRAVEL = ('Ground', '655847', 'soil'), ('Ground', '716c62', 'asphalt')
BLACK, DARK, GALV = ('Metal', '1f2122'), ('Metal', '2c2f31'), ('Metal', '85898a')
ORANGE, RED, LAMP = ('Metal', 'd6562a'), ('Metal', 'a8322b'), ('Metal', 'e6dcb8')
MAROON = ('Metal', '6e2f2c')

# Plan ------------------------------------------------------------------------
layout = scene.plan['layout']
# Needle tips of neighbour plans that would cut the carriageway and the tram rails. A straight seam replaces them.
TIPS = merge(Polygon([(-1627.25, 1978.55), (-1626.3, 1974.9), (-1624.8, 1978.75)]),
             Polygon([(-1650.45, 1950.5), (-1646.5, 1951.2), (-1646.5, 1951.9), (-1650.45, 1952.7)]),
             Polygon([(-1646.3, 1857.75), (-1645.5, 1859.5), (-1644.2, 1859.5), (-1643.9, 1857.9)]),
             Polygon([(-1786.25, 1843.3), (-1785.9, 1846.9), (-1785.4, 1846.9), (-1784.2, 1843.5)])).buffer(.12)
road0, walk0 = merge(shapes(layout['road']), TIPS), shapes(layout['walk']).difference(TIPS)
whole = merge(road0, walk0.buffer(.002)).buffer(.01).buffer(-.01)
plaza = max((Polygon(r) for p in get_parts(whole) for r in p.interiors if 1900 < r.centroid.y < 1980), key=lambda p: p.area)


def below(x0, z0, slope, west, north, east, south):
    """Part of a box south of a street wall line."""
    f = lambda x: z0+slope*(x-x0)
    return Polygon([(west, f(west)), (east, f(east)), (east, south), (west, south)]).intersection(box(west, north, east, south))


def above(x0, z0, slope, west, north, east, south):
    return box(west, north, east, south).difference(below(x0, z0, slope, west, north, east, south))


# Ground behind the walks that the map leaves open.
yard = whole.intersection(above(-1631, 1859, .105, -1643, 1850, -1630.7, 1860))             # open gravel lot
ruin_north = whole.intersection(above(-1570, 1864.62, .055, -1569.6, 1856, -1531.9, 1868))  # roofless front
ruin_south = whole.intersection(below(-1780, 1847.66, .09, -1781.2, 1846, -1753.7, 1857))
passage = whole.intersection(below(-1660, 1859.52, .095, -1661, 1858, -1644.9, 1890.8))     # Calle 7a on foot
house = Polygon([(-1659.3, 1859.75), (-1649.7, 1860.55), (-1648.6, 1872.5), (-1648.3, 1876.2), (-1654.0, 1875.7), (-1654.1, 1865.9),
                 (-1659.6, 1865.3)]).intersection(whole)
lots = merge(yard, ruin_north, ruin_south, passage)
street = whole.difference(lots.buffer(.01))
# The plans of the neighbour streets, so that kerbs run on across a seam and never along it.
near_ = whole.buffer(9)
others = [json.loads((Path(__file__).parent/f'{n}.plan.json').read_bytes())['layout']
          for n in ('csava', 'csavb', 'cssur', 'csalfaro', 'csbolivar', 'csherrera', 'cscentral')]
next_road = merge(*[shapes(o['road']) for o in others]).intersection(near_)
next_walk = merge(*[shapes(o['walk']) for o in others]).intersection(near_)
around = merge(street.buffer(.03), next_road.buffer(.03), next_walk.buffer(.03)).buffer(-.03).difference(lots.buffer(.01))
# Carriageway at the seams. Corners of the raw outlines with notches are redrawn first.
mapped = merge(road0, next_road).buffer(.03).buffer(-.03)
mapped = mapped.difference(merge(
    Polygon([(-1653.4, 1888), (-1652.35, 1893.3), (-1649, 1893.9), (-1645.2, 1894.7), (-1644.6, 1888)]),               # passage mouth
    Polygon([(-1652, 1859.45), (-1643.5, 1860.25), (-1643.5, 1862), (-1652, 1862)]),
    Polygon([(-1606.4, 2040), (-1601.35, 2039), (-1601.55, 2041.5), (-1602.2, 2043), (-1603.4, 2044), (-1604.9, 2044.25), (-1606.4, 2044.6)])))
mapped = merge(mapped, Polygon([(-1652.5, 1954.3), (-1655.6, 1954.35), (-1654.2, 1955.8), (-1654.95, 1957.7), (-1655.15, 1960.4),
                                (-1654.95, 1963.3), (-1655.5, 1968.7), (-1652.5, 1965)]),                                # slim south-west corner
               Polygon([(-1772, 1839.55), (-1776.3, 1839.2), (-1778.9, 1839.85), (-1780.5, 1840.95), (-1781.6, 1841.45), (-1781, 1844), (-1772, 1845)]),
               Polygon([(-1740, 1842.55), (-1736, 1842.9), (-1733.5, 1843.7), (-1731.8, 1844.8), (-1730.5, 1845.6), (-1729.6, 1847.6), (-1735, 1848), (-1740, 1847)]),
               Polygon([(-1725.3, 1849.2), (-1724.5, 1849.95), (-1723.3, 1850.15), (-1720, 1850.3), (-1720, 1852.4), (-1723, 1852.15), (-1724.4, 1852),
                        (-1725.2, 1852.15)]))
# Corners and the passage mouths, where no wall gives the sidewalk its width.
corners = [Polygon(c) for c in (
    [(-1652.6, 1890), (-1652.4, 1893.3), (-1650, 1893.6), (-1647.5, 1893.95), (-1643.5, 1894.2), (-1643.5, 1892)],
    [(-1615.45, 1857.7), (-1615.5, 1858.6), (-1615.9, 1859.6), (-1616.6, 1860.4), (-1617.6, 1860.9), (-1618.5, 1860.85), (-1617.8, 1857.7)],
    [(-1601.6, 2039.3), (-1601.68, 2041.5), (-1602.05, 2042.8), (-1602.9, 2043.7), (-1604, 2044.15), (-1605, 2044.2), (-1605.4, 2041), (-1602.5, 2039.8)],
    [(-1651.5, 1859.5), (-1647.5, 1859.85), (-1643.5, 1860.25), (-1643.5, 1861.2), (-1651.5, 1860.4)],
    [(-1776.3, 1838), (-1776.3, 1839.1), (-1778.5, 1839.6), (-1780.4, 1840.9), (-1781.7, 1841.5), (-1782.2, 1838)],
    [(-1738, 1841.5), (-1738, 1842.7), (-1735.6, 1842.9), (-1733.3, 1843.65), (-1731.7, 1844.8), (-1730.4, 1845.8), (-1729.5, 1843)])]
seam = whole.boundary.intersection(around.buffer(-.06))
prepare(seam)


def chord(x, z):
    """Width of Avenida B from wall to wall at an easting."""
    hits = [g for g in get_parts(street.intersection(LineString([(x, 1838), (x, 1882)]))) if g.length > .2]
    return min((g.length for g in hits), key=lambda v: abs(v-4), default=5)


def target(x, z):
    """Sidewalk width in metres, read from photos and scaled to the room the map leaves."""
    if z > 1984:
        # The museum side is the wider one and widens again beside the ramp.
        west = x < -1597-(z-1985)*.0984
        return .74+.36*smooth((z-2000)/6)*smooth((2030-z)/6) if west else .6
    if -1590 < x < -1581.8 and 1868.6 < z < 1899.6:
        return .78 if x < -1584.9-(z-1868)*.09 else .6
    if z > 1892 or (x < -1642 and z > 1880):
        if x > -1590 and z < 1907:
            return .6+.65*smooth((z-1898.5)/6)
        return 2.0 if x < -1645 and z < 1950 else 1.25 if x > -1600 else 1.35
    if x < -1727:
        return .95
    w = min(1.12, max(.52, .18*chord(x, z)))
    return w+(1.3-w)*smooth((z-1866.6)/5) if -1622 < x < -1606 and z > 1866 else w


def ring_width(x, z):
    """Slate walk round the square, on top of the part inside the mapped edge."""
    north, south = smooth((1918-z)/10), smooth((z-1962)/8)
    side = 2.3 if x < -1620 else 1.9
    return side*(1-north-south)+2.1*north+1.15*south


def margin(ring, width):
    """Strip inside a wall line whose width follows a function of position."""
    line, parts, last = LineString(ring), [], None
    n = max(3, ceil(line.length/.5))
    for i in range(n+1):
        p = line.interpolate(line.length*i/n)
        if width is target:
            # The mapped width at a seam changes to the photographed one over a few metres.
            gap = seam.distance(p)
            reach = 9 if p.x < -1646 and p.y > 1898 else 7 if 1965 < p.y < 1985 else 4.5
            t = smooth((gap-.8)/reach) if street.distance(p) < .05 else 0
            w = min(4.6, mapped.distance(p))*(1-t)+(target(p.x, p.y)*t if t else 0)
        else:
            w = width(p.x, p.y)
        if w < .02:
            last = None
            continue
        disc = p.buffer(w, quad_segs=8)
        parts.append(merge(last, disc).convex_hull if last is not None else disc)
        last = disc
    return union_all(parts)


outer = list(corners)
for g in get_parts(around):
    outer.append(margin(g.exterior.coords, target))
    outer += [margin(r.coords, target) for r in g.interiors if not Polygon(r).contains(plaza.centroid)]
ring = margin(plaza.exterior.coords, ring_width).intersection(street)
# One smooth carriageway over all the plans: first every spur, then every notch is rounded off.
deck = around.difference(merge(*outer, ring))
deck = deck.buffer(-.8).buffer(1.9).buffer(-1.1).intersection(around).difference(ring)
deck = merge(*[g for g in polygons(deck) if g.area > 6 and g.distance(street) < .1]).simplify(.018)
road = deck.intersection(street)
walk = street.difference(road)
ring = merge(*[g for g in polygons(walk) if g.distance(plaza) < .2]).intersection(plaza.buffer(6))
walk = merge(*[g for g in polygons(walk.difference(ring)) if g.area > .02 and g.buffer(-.03).area > .01])
# The slate goes on inside the mapped edge until it meets the floor of cascoplaza.
tile_ = json.loads((Path(__file__).resolve().parents[2]/'public/city/-1_0.json').read_bytes())
verge = []
for way, width_, _, pts in tile_['roads']:
    if way in (45788517, 147097594, 387438771, 45788520):
        for p, q in zip(pts, pts[1:]):
            a = axis(p, q)
            span = width_+2
            verge.append(LineString([shift(p, a, -.09*span), shift(q, a, .09*span)]).buffer(span/2, cap_style='flat'))
inside = merge(*[g for g in polygons(plaza.intersection(union_all(verge))) if g.area > .05])
ring = merge(ring.buffer(.01), inside.buffer(.01)).buffer(-.01)
# Open ground north of the apron, up to the school and the garden wall.
patio = Polygon([(-1777.35, 1838.2), (-1776.9, 1834.95), (-1760.95, 1836.3), (-1760.95, 1836.8), (-1739.85, 1838.4), (-1739.85, 1841.62)])
patio = patio.difference(whole.buffer(.005))
for g in (road, walk, ring):
    prepare(g)
solid_walk = merge(walk, ring)
kerb_edge = merge(*[line_merge(g.boundary) for g in polygons(deck)]).intersection(street.buffer(-.012))

# One straight paving axis per street segment -----------------------------------
STREETS = dict(avb=['w299168016'], sexta=['w1256096112', 'w82930616'], quinta=['w1582298381', 'w140590579', 'w1194029726'],
               sosa=['w1169334587', 'w45788520'], septima=['w387438771'], central=['w45788517'],
               hotel=['w147097594'], museo=['w140590581'])
seeds, owners, axes = [], [], {}
for name, refs in STREETS.items():
    joined = line_merge(union_all([LineString(points[r]) for r in refs]))
    for part_ in get_parts(joined):
        pts = list(part_.simplify(.45).coords)
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            key = name, len(axes)
            axes[key] = LineString([p, q])
            n = max(1, round(dist(p, q)/2))
            for k in range(n):
                seeds.append(axes[key].interpolate((k+.5)/n, normalized=True))
                owners.append(key)
tree = STRtree(seeds)
cells = {k: [] for k in axes}
for cell in get_parts(voronoi_polygons(MultiPoint(seeds), extend_to=whole.buffer(30))):
    cells[owners[int(tree.query_nearest(cell.representative_point())[0])]].append(cell)
zones = {k: union_all(v).buffer(.0005) for k, v in cells.items() if v}


def heading(x, z):
    """Direction of the nearest street."""
    a = axes[owners[int(tree.nearest(Point(x, z)))]].coords
    return axis(a[0], a[1])


class Weave:
    """Paving coordinates with the long side of the unit along or across the street."""
    def __init__(self, line, across=False, scale=1):
        self.frame, self.across, self.scale = Frame(line), across, scale

    def unwrap(self, face):
        uv = [(u*self.scale, v*self.scale) for u, v in self.frame.unwrap(face)]
        return [(v, u) for u, v in uv] if self.across else uv


def lay(part, color, shape, height, weave=None, offset=0, fine=None, size=5):
    """Scene.sheet with any paving direction."""
    for poly in polygons(shape):
        west, north, east, south = poly.bounds
        for i in range(int(west//size), int(east//size)+1):
            for j in range(int(north//size), int(south//size)+1):
                cell = box(i*size, j*size, i*size+size, j*size+size)
                if not poly.intersects(cell):
                    continue
                n = 4 if fine is not None and fine.intersects(cell) else 1
                for a in range(n):
                    for b in range(n):
                        s, x, z = size/n, (i+a/n)*size, (j+b/n)*size
                        for tri in ([(x, z), (x+s, z), (x, z+s)], [(x+s, z), (x+s, z+s), (x, z+s)]):
                            for piece in polygons(Polygon(tri).intersection(poly)):
                                scene._facets(part, color, piece, height, weave, offset)


def quad(x, z, a, length, width, u=0, v=0):
    """Rectangle centred on a point, length along a."""
    return Polygon([shift((x, z), a, u+i*length/2, v+j*width/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def pieces(shape, cuts):
    """Cut a polygon by lines. Returns its parts."""
    out = []
    for poly in polygons(shape):
        near = [c for c in cuts if c.intersects(poly)]
        if not near:
            out.append(poly)
            continue
        net = unary_union([poly.boundary, *near])
        out += [g for g in polygonize(list(get_parts(net))).geoms if poly.contains(g.representative_point())]
    return out


# Levels ----------------------------------------------------------------------
# Kerbs follow the carriageway's own outline. A seam or the end of a street never carries one.
edge_lines = [g for g in lines(kerb_edge) if g.length > .3]
edge = union_all(edge_lines)
# Only the passage of Calle 7a lies behind a kerb. Every other street stays open from end to end.
for ref in scene.plan['streets']:
    assert ref == 'w49703439' or not LineString(points[ref]).intersects(edge), 'Kerb across '+ref
# The blue access panel on the apron and the garage of the Art Deco block lower the kerb.
def kerbspot(x, z, inset=.3):
    """Point set back from the nearest kerb. The axis turns +v to the carriageway."""
    p = Point(x, z)
    line = min(edge_lines, key=p.distance)
    s = line.project(p)
    q, a = Frame(line).at(s)
    for d in (a, (-a[0], -a[1])):
        if road.distance(Point(shift(q, d, 0, .12))) < .02:
            a = d
            break
    return shift(q, a, 0, -inset), a


for spot, flat in (((-1763, 1838), .9), ((-1601.5, 1867.5), 1.5)):
    scene.ramp(kerbspot(*spot, 0)[0], flat, 1)
scene.detail = merge(*[Point(p).buffer(r+f) for p, r, f in scene.ramps])


def ring_y(x, z):
    """The ring falls gently from the kerb to the older floor of the square."""
    p = Point(x, z)
    a, b = plaza.distance(p), road.distance(p)
    return scene.ground(x, z)+.45+(WALK-.45)*(a/(a+b) if a+b > 1e-6 else 1)


def level(x, z):
    """Finished floor anywhere in the scene."""
    p = Point(x, z)
    if ring.distance(p) < .02:
        return ring_y(x, z)
    return scene.road_y(x, z) if road.distance(p) < .005 else scene.walk_y(x, z)


lot_y = lambda x, z: scene.ground(x, z)+.52

# Carriageway -----------------------------------------------------------------
calzada = scene.part('Suelo', 'Near Calzada de adoquín')
remiendos = scene.part('Suelo', 'Near Remiendos y cunetas')
avb = LineString(points['w299168016'])


def along_avb(x0, x1, half=6.5):
    a, b = (avb.project(avb.intersection(LineString([(x, 1800), (x, 1900)]))) for x in (x0, x1))
    mid = LineString([avb.interpolate(a), avb.interpolate(b)])
    return mid.buffer(half, cap_style='flat')


JUNCTIONS = [along_avb(-1587.6, -1579.6), along_avb(-1617.2, -1608.6), along_avb(-1650.6, -1642.4),
             along_avb(-1793.9, -1727.9, 9), along_avb(-1725.6, -1722.6),
             box(-1612, 2036.5, -1595, 2049), box(-1610, 1955.5, -1588, 1959.5).intersection(box(-1596, 1950, -1588, 1965))]
fish = merge(*JUNCTIONS).intersection(road)
bands = merge(*[j.boundary.buffer(.2, cap_style='flat', join_style='mitre') for j in JUNCTIONS]).intersection(road)
bands = bands.difference(solid_walk.buffer(.16)).difference(seam.buffer(.5))
gutter = road.intersection(solid_walk.buffer(.15))
mends = []
for _ in range(230):
    west, north, east, south = road.bounds
    x, z = rng.uniform(west, east), rng.uniform(north, south)
    if len(mends) >= 46 or not road.contains(Point(x, z)) or fish.contains(Point(x, z)):
        continue
    a = heading(x, z)
    shape = quad(x, z, a, *(rng.choice(((2.2, 1.2), (1.2, .9), (3.4, .7), (.9, 2.1), (4.6, .5))))).intersection(road).difference(gutter)
    if all(shape.distance(m) > 2 for m, _ in mends):
        mends.append((shape, rng.choice(FRESH)))
# Long thin concrete strips over old trenches.
trench = [(quad(x, z, heading(x, z), n, w), ('Ground', '8b8078', 'broom')) for x, z, n, w in
          ((-1545.5, 1868.6, 5.5, .35), (-1624.5, 1861, 4.5, .3), (-1700, 1853.4, 4, .32), (-1595.5, 1938, 6, .3), (-1597.6, 2012, 5, .28))]
mends = [(s, c) for s, c in mends if all(s.distance(t) > .3 for t, _ in trench)]
mends += [(s.intersection(road).difference(gutter), c) for s, c in trench]
patched = merge(*[s for s, _ in mends])
# Dark bedding under the pavers, kerbs and slabs closes the joints between pieces.
fondo = scene.part('Suelo', 'Near Cama de asiento')
bedding = ('Ground', '4d3d38', 'plain')
lay(fondo, bedding, road.simplify(.04), scene.road_y, offset=-.018)
lay(fondo, ('Ground', '6b665c', 'plain'), merge(walk, patio).buffer(-.02), scene.walk_y, offset=-.022, fine=scene.detail)
lay(fondo, ('Ground', '6b665c', 'plain'), ring.buffer(-.02), ring_y, offset=-.09, size=2.5)
for (name, _), zone in zones.items():
    line = axes[name, _]
    flat = road.intersection(zone)
    if flat.is_empty:
        continue
    across, lengthwise = Weave(line, True), Weave(line)
    # The tips belong to neighbour plans. They lie a hair higher, so a second floor there never flickers.
    for some, up in ((flat.difference(TIPS), 0), (flat.intersection(TIPS), .008)):
        lay(calzada, LAID, some.difference(merge(fish, bands, gutter, patched)), scene.road_y, across, up)
        lay(calzada, FISH, some.intersection(fish).difference(merge(bands, gutter, patched)), scene.road_y, lengthwise, up)
    lay(calzada, BAND, flat.intersection(bands), scene.road_y, lengthwise)
    lay(remiendos, GUTTER, flat.intersection(gutter), scene.road_y, lengthwise)
    for shape, color in mends:
        lay(remiendos, color, flat.intersection(shape), scene.road_y, lengthwise if color[2] == 'broom' else across)

# Sidewalks and kerbs -----------------------------------------------------------
aceras = scene.part('Suelo', 'Near Aceras')
bordillos = scene.part('Suelo', 'Near Bordillos')
solar = scene.part('Suelo', 'Near Solares y pasaje')
slate_part = scene.part('Suelo', 'Near Anillo de lajas')
KERB = .17


def grain(x, z, size, seed):
    """Smooth value between 0 and 1 over the plan."""
    u, v = x/size, z/size
    i, j = floor(u), floor(v)
    a, b = smooth(u-i), smooth(v-j)
    w = lambda m, n: Random(f'{seed}:{m}:{n}').random()
    return (w(i, j)*(1-a)+w(i+1, j)*a)*(1-b)+(w(i, j+1)*(1-a)+w(i+1, j+1)*a)*b


def ramp_of(tones, t):
    """Colour on a soft scale of tones, in steps too small to see."""
    t = min(.9999, max(0, round(t*18)/18))*(len(tones)-1)
    return blend(tones[int(t)], tones[int(t)+1], t-int(t))


def kerb_tone(x, z, old=0):
    """Paint of a kerb. Yellow wears to grey in soft runs, some are white or were never painted."""
    wear = .62*grain(x, z, 2.3, 'a')+.38*grain(x, z, .55, 'b')+old
    gap = plaza.distance(Point(x, z))
    if z > 2041 and x < -1603.4:
        return ramp_of(WHITE+BARE[:1], wear)
    if -1611 < x < -1589.5 and 1894 < z < 1906 and gap > 5.5:
        return ramp_of(BARE, wear)
    if x < -1650.5 and 1953 < z < 1967:
        return ramp_of(('8d8a82', '8a857b', '938e84', '9c8b62', 'a88f52'), wear*1.15)
    if z > 1976 and -1651 < x < -1633.5:
        return ramp_of(WHITE+BARE[:1], wear)
    if gap < 3.5 and ((z < 1910 and -1632 < x < -1610) or (x > -1600 and 1926 < z < 1944)):
        return ramp_of(WHITE+BARE[:1], wear)
    if -1641.5 < x < -1631 and z < 1861:
        return ramp_of(('8a7c58', '7f745b', '807b72'), wear)
    if x < -1614 and 1863 < z < 1894:
        return ramp_of(YELLOW[:3], wear*.9)        # the fresh west kerb of Calle 6ta
    return ramp_of(YELLOW+BARE[:1], max(0, wear*1.25-.18))


cuts, joints_ = [], []
for line in edge_lines:
    frame, s, stone = Frame(line), rng.uniform(.3, 1), 0
    while s < line.length-.12:
        p, a = frame.at(s)
        cuts.append(LineString([shift(p, a, 0, -.3), shift(p, a, 0, .3)]))
        stone -= 1
        if stone < 1:
            joints_.append((p, a))
            stone = rng.randint(3, 5)
        s += rng.uniform(.3, .4)
strip = solid_walk.intersection(edge.buffer(KERB, join_style='mitre'))
for line in edge_lines:
    for side in (1, -1):
        back = line.offset_curve(side*.014)
        if solid_walk.buffer(-.004).contains(back.interpolate(.5, normalized=True)):
            scene.riser(bordillos, ('Ground', '8a6f45', 'plain'), back, lambda x, z: scene.road_y(x, z)-.03, lambda x, z: level(x, z)-.006, 5)
for p, a in joints_:
    side = 1 if solid_walk.distance(Point(shift(p, a, 0, .08))) < .01 else -1
    groove = Polygon([shift(p, a, u, side*v) for u, v in ((-.007, -.004), (.007, -.004), (.007, KERB), (-.007, KERB))])
    high = ring_y if ring.distance(Point(p)) < .02 else scene.walk_y
    lay(bordillos, ('Ground', '4f4a40', 'plain'), groove, high, offset=.005)
    u, v = shift(p, a, -.007, -side*.006), shift(p, a, .007, -side*.006)
    bordillos.face(('Ground', '4f4a40', 'plain'), (*u, scene.road_y(*p)), (*v, scene.road_y(*p)), (*v, high(*p)+.005), (*u, high(*p)+.005))
for piece in pieces(strip, cuts):
    c = piece.representative_point()
    tone_ = kerb_tone(c.x, c.y)
    color = 'Ground', tone_, 'plain'
    on_ring = ring.distance(c) < .01
    high = ring_y if on_ring else scene.walk_y
    lay(bordillos, color, piece, high, fine=scene.detail)
    face = edge.intersection(piece.buffer(.012))
    scene.riser(bordillos, color, face, lambda x, z: scene.road_y(x, z)-.03, high, 5)
    # Chips that bare the concrete on the arris.
    if int(tone_[:2], 16)-int(tone_[4:], 16) > 50 and rng.random() < .13:
        for g in lines(face):
            if g.length < .25:
                continue
            s, n = rng.uniform(.01, g.length*.3), g.length*rng.uniform(.4, .68)
            p, q = g.interpolate(s).coords[0], g.interpolate(s+n).coords[0]
            d = axis(p, q)
            side = 1 if solid_walk.distance(Point(shift(p, d, .05, .06))) < .01 else -1
            chip = Polygon([shift(p, d, 0, -side*.004), shift(q, d, 0, -side*.004), shift(q, d, -.05, side*rng.uniform(.04, .09)),
                            shift(p, d, .04, side*rng.uniform(.05, .11))])
            lay(bordillos, ('Ground', '8b857a', 'plain'), chip.convex_hull.intersection(solid_walk.buffer(.01)), high, offset=.006)
            drop = rng.uniform(.04, .09)
            o = [shift(t, d, 0, -side*.006) for t in (p, q)]
            bordillos.face(('Ground', '8b857a', 'plain'), (*o[0], high(*p)-drop), (*o[1], high(*q)-drop*.7), (*o[1], high(*q)+.005),
                           (*o[0], high(*p)+.005))

plain = walk.difference(edge.buffer(KERB, join_style='mitre'))
flags = quad(-1541, 1871.4, heading(-1541, 1871), 6.5, 3).intersection(plain)      # crazy paving by San Felipe Neri
apron = plain.intersection(box(-1783, 1836, -1731, 1845.5))                        # paver strip in front of the school
cathedral = plain.intersection(box(-1656, 1906, -1645, 1951.5))                     # grey slabs before the cathedral
for key, zone in zones.items():
    flat = plain.intersection(zone).difference(merge(flags, apron, cathedral))
    if flat.is_empty:
        continue
    line, lines_ = axes[key], []
    s = -12
    frame = Frame(line)
    while s < line.length+12:
        s += rng.uniform(2.8, 7.5)
        p, a = shift(line.coords[0], axis(*line.coords), s), axis(*line.coords)
        lines_.append(LineString([shift(p, a, 0, -14), shift(p, a, 0, 14)]))
    for piece in pieces(flat, lines_):
        lay(aceras, rng.choice(CEMENT), piece, scene.walk_y, Weave(line), fine=scene.detail)
    lay(aceras, ('Ground', '7c5549', 'brick'), apron.intersection(zone), scene.walk_y, Weave(line), fine=scene.detail)
    for piece in pieces(cathedral.intersection(zone), lines_ if not plain.intersection(zone).is_empty else []):
        lay(aceras, rng.choice(SLATE), piece, scene.walk_y, Weave(line, scale=.76), fine=scene.detail)
# Paver walk north of the apron, then concrete before the school.
avb_way = Weave(LineString([(-1777, 1838.2), (-1740, 1841.6)]))
school = box(-1760.95, 1830, -1735, 1845)
lay(aceras, ('Ground', '7c5549', 'brick'), patio.difference(school), scene.walk_y, avb_way)
for x in range(-1761, -1739, 3):
    lay(aceras, rng.choice(CEMENT), patio.intersection(box(x, 1830, x+3, 1845)).intersection(school), scene.walk_y, avb_way)
scene.riser(aceras, ('Ground', '7a756a', 'plain'), patio.exterior.difference(whole.buffer(.05)), lambda x, z: scene.ground(x, z)+.1, scene.walk_y)
# Irregular slabs: a Voronoi net over dark mortar.
lay(aceras, ('Ground', '5d5a52', 'plain'), flags, scene.walk_y)
if not flags.is_empty:
    west, north, east, south = flags.bounds
    net = MultiPoint([(rng.uniform(west, east), rng.uniform(north, south)) for _ in range(70)])
    for cell in get_parts(voronoi_polygons(net, extend_to=flags)):
        slab = cell.intersection(flags).buffer(-.016, join_style='mitre')
        lay(aceras, ('Ground', rng.choice(('8f9089', '85877f', '9a9a92', '7b7d77')), 'plain'), slab, scene.walk_y, offset=.008)

# Slate ring: one red soldier course behind the kerb, then running slabs, then a brick edge to the old floor.
inner = ring.difference(edge.buffer(KERB, join_style='mitre'))
soldier = inner.intersection(edge.buffer(KERB+.2, join_style='mitre'))
old_floor = plaza.difference(ring.buffer(.02)).buffer(.02)
rim = inner.intersection(old_floor.buffer(.2, join_style='mitre')).difference(soldier)
field = inner.difference(merge(soldier, rim))
for key, zone in zones.items():
    line = axes[key]
    lay(slate_part, CLAY, soldier.intersection(zone), ring_y, Weave(line, True), size=2.5)
    lay(slate_part, CLAY, rim.intersection(zone), ring_y, Weave(line), size=2.5)
    a, s, lines_ = axis(*line.coords), -14, []
    while s < line.length+14:
        s += rng.uniform(1.6, 4.2)
        p = shift(line.coords[0], a, s)
        lines_.append(LineString([shift(p, a, 0, -14), shift(p, a, 0, 14)]))
    for piece in pieces(field.intersection(zone), lines_):
        lay(slate_part, rng.choice(SLATE), piece, ring_y, Weave(line, scale=.76), size=2.5)
scene.riser(slate_part, CLAY, inner.boundary.intersection(plaza.difference(ring).buffer(.03)), lambda x, z: scene.ground(x, z)+.25, ring_y)

lay(solar, GRAVEL, yard, lot_y)
for shape in (ruin_north, ruin_south):
    lay(solar, DIRT, shape, lot_y)
way = passage.difference(house)
lay(solar, ('Ground', '77756f', 'broom'), way, scene.walk_y, Weave(LineString(points['w49703439'])))
side_lots = merge(yard, ruin_north, ruin_south)
scene.riser(solar, ('Ground', '7a756a', 'plain'), side_lots.boundary.intersection(walk.buffer(.04)), lot_y, scene.walk_y)
weeds = scene.part('Arbolado', 'Near Hierbas')
flora.tufts(scene, weeds, yard.buffer(-.2), lot_y, .5, .22)
flora.tufts(scene, weeds, merge(ruin_north, ruin_south).buffer(-.3), lot_y, .25, .4)

# Covers, grates and rails --------------------------------------------------------
tapas = scene.part('Suelo', 'Near Tapas y rejillas')


def cover(color, shape, x, z, a, offset, turn=False):
    on = road if road.contains(Point(x, z)) else merge(walk, ring, way)
    line = LineString([(x, z), shift((x, z), a, 1)])
    lay(tapas, color, shape.intersection(on), level if on is not road else scene.road_y, Weave(line, turn), offset)


def manhole(x, z, collar=1.3, r=.34, second=False):
    a = heading(x, z)
    if collar:
        cover(COLLAR, quad(x, z, a, collar, collar), x, z, a, .010)
    for u in ((0,) if not second else (-.3, .42)):
        c = shift((x, z), a, u)
        size = r if not u or u < 0 else r*.6
        cover(('Ground', '3f3e3b', 'plain'), Point(c).buffer(size, quad_segs=4), x, z, a, .018)
        cover(IRON, Point(c).buffer(size*.86, quad_segs=3), x, z, a, .025)
    scene.counts['tapas'] += 1


def grate(x, z, length=.9, width=.6, collar=.22, turn=False, cells_=1, plate=0, a=None):
    """Bar grates in a concrete collar. cells_ grates stand side by side with an optional plate between."""
    a = a or heading(x, z)
    if turn:
        a = -a[1], a[0]
    total = cells_*width+(cells_-1)*plate
    if collar:
        cover(COLLAR, quad(x, z, a, length+2*collar, total+2*collar), x, z, a, .010)
    for i in range(cells_):
        v = -total/2+width/2+i*(width+plate)
        cover(GRATE, quad(x, z, a, length, width, 0, v), x, z, a, .018)
        if plate and i < cells_-1:
            cover(STEEL, quad(x, z, a, length*.94, plate*.9, 0, v+width/2+plate/2), x, z, a, .018)
    scene.counts['rejillas'] += 1


def hatch(x, z, length, width, color=('Ground', '4b4844', 'tactile')):
    a = heading(x, z)
    cover(COLLAR, quad(x, z, a, length+.14, width+.14), x, z, a, .010)
    cover(color, quad(x, z, a, length, width), x, z, a, .018)


for x, z, size in ((-1522.5, 1871.4, 0), (-1528.3, 1870.6, 1.45), (-1540, 1869.1, 1.4), (-1584.2, 1866.3, 1.3), (-1584.6, 1869.9, 1.3),
                   (-1612.6, 1862.4, 1.4), (-1646.9, 1859.0, 0), (-1703, 1853.6, 1.2), (-1712, 1852.7, 1.2), (-1718, 1852.0, 1.2),
                   (-1733, 1849.1, 1.3), (-1729.4, 1848.2, 1.2), (-1780.3, 1843.6, 1.3),
                   (-1592.5, 1905.4, 0), (-1589.2, 1902.3, 0), (-1615.5, 1900.1, 1.3), (-1601.5, 1902.2, 1.3), (-1619.3, 1901.0, 0),
                   (-1650.5, 1955.3, 1.5), (-1648.8, 1961.5, 1.3), (-1650.9, 1960.0, 1.2), (-1640.6, 1974.4, 1.5), (-1617.0, 1979.6, 1.2),
                   (-1596.2, 1965.4, 1.4), (-1597.0, 1973.8, 1.4), (-1594.0, 1934.5, 1.2), (-1645.5, 1921.3, 1.2), (-1601.4, 2043.4, 1.3),
                   (-1596.2, 1998, 1.1)):
    manhole(x, z, size)
for args in ((-1579.9, 1865.0, .9, .6), (-1642.3, 1858.6, 1.9, .5, .15), (-1586.9, 1908.2, 2.2, .4, .12, True),
             (-1617.2, 1901.0, .9, .6), (-1648.6, 1949.6, 1.1, .8, .3), (-1594.5, 1951.5, .9, .7, .28), (-1606.5, 1977.4, .9, .6)):
    grate(*args)
# Double plaza grates: two bar grates with a steel plate between.
for x, z, l_, w_ in ((-1596.0, 1947.0, 2.0, .55), (-1592.9, 1941.6, 1.9, .5), (-1643.3, 1900.6, 2.1, .5), (-1590.6, 1905.9, 2.0, .5),
                     (-1615.4, 1876.5, 2.0, .55)):
    grate(x, z, l_, w_, .24, cells_=2, plate=.5)
manhole(-1645.6, 1902.2, .9, .3)
# Grate, plates and grate in a strip across the mouth of Sosa.
for v, kind in ((-1.5, 'g'), (-.5, 'p'), (.5, 'p'), (1.5, 'g')):
    a = heading(-1648, 1897)
    x, z = shift((-1648.2, 1897.3), a, 0, v)
    cover(GRATE if kind == 'g' else STEEL, quad(x, z, a, .5, .96), x, z, a, .014, True)
hatch(-1731.6, 1847.6, 2.0, 1.2, ('Ground', '55524c', 'tactile'))
for x, z, l_, w_ in ((-1543, 1867.2, 1.2, .8), (-1562, 1866.5, 1.2, .8), (-1667, 1856.6, .9, .6), (-1697, 1853.1, .9, .6),
                     (-1605.6, 2045.2, 1.25, 1.2), (-1602.4, 2046.1, 1.2, 1.2), (-1647.1, 1862.6, 1.1, .7)):
    hatch(x, z, l_, w_)
for x, z, w in ((-1624, 1862.4, .5), (-1633, 1861.6, .5), (-1776.2, 1842, .35), (-1768, 1841.2, .35), (-1757, 1843.6, .35), (-1748, 1844.5, .35)):
    hatch(x, z, w, w, ('Ground', '4e4c48', 'plain'))
# Concrete service strip across the north arm of Calle 6ta, just behind the booms, with its lids in a row.
a = heading(-1613.8, 1858.7)
a = -a[1], a[0]
mid = -1613.85, 1858.75
cover(COLLAR, quad(*mid, a, 2.55, .66), *mid, a, .009)
for u in (-.9, 0):
    c = shift(mid, a, u)
    cover(('Ground', '35342f', 'plain'), Point(c).buffer(.25, quad_segs=4), *c, a, .016)
    cover(IRON, Point(c).buffer(.2, quad_segs=4), *c, a, .022)
c = shift(mid, a, .88)
cover(('Ground', '9a958c', 'plain'), quad(*c, a, .62, .58), *c, a, .014)
cover(('Ground', '3f3e3b', 'plain'), Point(c).buffer(.22, quad_segs=4), *c, a, .02)
# One bar grate at each kerb foot beside the gate posts.
for x, z in ((-1616.9, 1860.9), (-1611.95, 1861.15)):
    q, a = kerbspot(x, z, -.4)
    cover(('Ground', '3a3733', 'plain'), quad(*q, a, 1.0, .68), *q, a, .010)
    cover(GRATE, quad(*q, a, .9, .58), *q, a, .018)
    scene.counts['rejillas'] += 1
p, a = kerbspot(-1763, 1838, .62)
cover(('Ground', '2f4f96', 'plain'), quad(*p, a, 1.5, .95), *p, a, .012)


def chaikin(pts, rounds=3):
    for _ in range(rounds):
        pts = [pts[0]]+[q for a, b in zip(pts, pts[1:]) for q in
                        ((a[0]*.75+b[0]*.25, a[1]*.75+b[1]*.25), (a[0]*.25+b[0]*.75, a[1]*.25+b[1]*.75))]+[pts[-1]]
    return pts


rails = scene.part('Suelo', 'Near Rieles del tranvía')
tram = LineString(chaikin([(-1658, 1955.8), (-1651.8, 1957.8), (-1649.3, 1965.5), (-1645.6, 1972.2), (-1638.5, 1975.7), (-1625, 1977.1),
                           (-1611.5, 1978.7), (-1603.3, 1977.8), (-1598.3, 1972.6), (-1596.6, 1965.5), (-1594.4, 1960.2), (-1588, 1957.4)]))
bed = road.difference(edge.buffer(.1))
for side in (-.535, .535):
    rail = tram.offset_curve(side).simplify(.012)
    for width, color, up in ((.075, ('Ground', '3c3733', 'plain'), .010), (.026, ('Ground', '8d8a84', 'plain'), .016)):
        lay(rails, color, rail.buffer(width, cap_style='flat', join_style='mitre').intersection(bed), scene.road_y, offset=up)

# Furniture of the old town --------------------------------------------------------
faroles = scene.part('Mobiliario', 'Mid Postes de farol')
linternas = scene.part('Mobiliario', 'Near Faroles de hierro')
bolardos = scene.part('Mobiliario', 'Near Bolardos de bola')
muebles = scene.part('Mobiliario', 'Near Mobiliario')


def lantern(f, u, v, w, size=1.0, glass=LAMP):
    """Four-sided street lantern: glass widening upward, iron edges, hipped cap and finial."""
    k = size
    f.lathe(BLACK, [(.05*k, w-.07*k), (.11*k, w)], 4, u, v, cap=False)
    f.lathe(glass, [(.10*k, w), (.19*k, w+.36*k)], 4, u, v, cap=False)
    for i in range(4):
        t = tau*(i+.5)/4
        lo, hi = (u+.108*k*cos(t), v+.108*k*sin(t)), (u+.2*k*cos(t), v+.2*k*sin(t))
        n = -sin(t)*.014*k, cos(t)*.014*k
        f.facing(BLACK, (cos(t), sin(t), 0), (lo[0]-n[0], lo[1]-n[1], w), (lo[0]+n[0], lo[1]+n[1], w),
                 (hi[0]+n[0], hi[1]+n[1], w+.37*k), (hi[0]-n[0], hi[1]-n[1], w+.37*k))
    f.lathe(BLACK, [(.19*k, w+.35*k), (.235*k, w+.37*k), (.09*k, w+.53*k), (.09*k, w+.58*k), (.03*k, w+.63*k), (0, w+.72*k)], 4, u, v, cap=False)


def farol(x, z, kind='brazo', h=None, a=None, height=3.7):
    """Cast iron post with fluted foot. 'brazo': lantern on a scroll arm over +v. 'remate': lantern on top.
    'doble': taller plaza post with two lanterns."""
    h = level(x, z) if h is None else h
    a = a or kerbspot(x, z)[1]
    post, f = kit.Local(faroles, x, z, h, a), kit.Local(linternas, x, z, h, a)
    top = height if kind != 'doble' else 4.3
    f.box(BLACK, -.19, .19, -.19, .19, -.05, .07)
    f.lathe(BLACK, [(.16, .07), (.165, .2), (.11, .3)], 8, cap=False)
    post.lathe(BLACK, [(.11, .3), (.125, .72), (.085, .86), (.062, 1.0), (.045, top)], 7, cap=kind == 'brazo')
    for lo, hi in ((.84, .92), (top-.5, top-.42)):
        f.lathe(BLACK, [(.05, lo-.03), (.1 if lo < 1 else .078, lo), (.1 if lo < 1 else .078, hi), (.05, hi+.03)], 8, cap=False)
    if kind == 'remate':
        lantern(f, 0, 0, top, 1.15)
    elif kind == 'brazo':
        # A heavier head on the post, then the scroll and the lantern at its tip.
        f.lathe(BLACK, [(.07, top-.34), (.085, top-.06), (.05, top), (0, top+.09)], 6, cap=False)
        f.bend(BLACK, [(0, top-.72), (.2, top-.86), (.4, top-.8), (.5, top-.62)], [.03, .022, .022, .03], 4)
        f.bend(BLACK, [(0, top-.3), (.24, top-.34), (.5, top-.62)], .018, 4)
        lantern(f, 0, .5, top-.58, .95)
    else:
        f.bend(BLACK, [(-.52, top-.2), (-.4, top-.42), (-.16, top-.2), (0, top-.06), (.16, top-.2), (.4, top-.42), (.52, top-.2)], .026, 4)
        for v in (-.52, .52):
            lantern(f, 0, v, top-.16, 1.15)
        f.lathe(BLACK, [(.05, top), (.02, top+.16), (0, top+.34)], 5, cap=False)
    scene.counts['faroles'] += 1


def bollard(x, z, tilt=0, turn=0, band='c9362c', h=None):
    """Dark cast post with a ball on top and one reflective ring. Some lean."""
    h = scene.road_y(x, z) if h is None else h
    k = rng.uniform(.97, 1.03)
    rows = [(.115, -.03), (.115, .05), (.072, .09), (.066, .6), (.072, .61), (.072, .69), (.066, .7), (.062, .77), (.078, .79), (.05, .82),
            (.088, .9), (.07, .97), (0, 1.0)]
    colors = [DARK]*12
    colors[4] = ('Metal', band)
    lean = cos(turn)*tilt, sin(turn)*tilt
    rings = [[(x+lean[0]*w+r*cos(tau*i/7), z+lean[1]*w+r*sin(tau*i/7), h+w*k) for i in range(7)] for r, w in rows[:-1]]
    for color, lo, hi in zip(colors, rings, rings[1:]):
        for i in range(7):
            bolardos.face(color, lo[i-1], lo[i], hi[i], hi[i-1])
    tip = x+lean[0], z+lean[1], h+rows[-1][1]*k
    for i in range(7):
        bolardos.face(DARK, rings[-1][i-1], rings[-1][i], tip)
    scene.counts['bolardos'] += 1


def hydrant(x, z, paint=RED):
    f = kit.Local(muebles, x, z, level(x, z), kerbspot(x, z)[1])
    f.lathe(paint, [(.17, 0), (.17, .05), (.11, .07), (.11, .48), (.15, .5), (.15, .55), (.12, .57), (.1, .68), (.04, .74), (.035, .8), (0, .81)], 8, cap=False)
    for v in (-1, 1):
        f.bend(paint, [(v*.09, .4), (v*.2, .4)], .055, 6)
        f.panel(paint, '+v' if v > 0 else '-v', v*.2, -.05, .05, .35, .45)
    f.bend(paint, [(.09, .36), (.22, .36)], .07, 6, plane='u')
    f.panel(('Metal', blend(paint[1], '201814', .25)), '+u', .22, -.06, .06, .3, .42)


def lift_gate(x, z, toward, reach):
    """Orange barrier post with a white boom and red marks, closed."""
    h, a = level(x, z), axis((x, z), toward)
    f = kit.Local(muebles, x, z, h, a)
    f.box(ORANGE, -.16, .16, -.15, .15, 0, 1.02)
    f.box(('Metal', 'b9451f'), -.18, .18, -.17, .17, 1.02, 1.07, foot=True)
    f.box(DARK, .1, .24, -.2, -.13, .78, .96, foot=True)
    f.box(('Metal', 'e5e4de'), .2, reach, -.2, -.14, .84, .93, foot=True)
    for u in (.3, .62, .9):
        f.panel(RED, '-v', -.204, reach*u, reach*u+.3, .85, .92)
        f.panel(RED, '+v', -.136, reach*u, reach*u+.3, .85, .92)


def bars(part, p, q, h0, h1, rise=0, step=.13, frame=True):
    """Steel bar leaf between two plan points, with the top curved by rise."""
    a, size = axis(p, q), dist(p, q)
    f = kit.Local(part, *p, 0, a)
    f.h = 0
    crest = lambda u: h1+rise*sin(pi*u/size)
    n = max(2, round(size/step))
    for i in range(n+1):
        u = size*i/n
        r = .032 if i in (0, n) else .011
        f.box(BLACK, u-r, u+r, -r, r, h0, crest(u)+(.09 if 0 < i < n else 0), top=i in (0, n))
    if frame:
        for lo in (h0+.1, h0+(h1-h0)*.52):
            f.box(BLACK, 0, size, -.02, .02, lo, lo+.05, foot=True)
        m = 6 if rise else 1
        for i in range(m):
            u, v = size*i/m, size*(i+1)/m
            f.part.face(BLACK, f.p(u, -.022, crest(u)-.06), f.p(v, -.022, crest(v)-.06), f.p(v, -.022, crest(v)), f.p(u, -.022, crest(u)))
            f.part.face(BLACK, f.p(v, .022, crest(v)-.06), f.p(u, .022, crest(u)-.06), f.p(u, .022, crest(u)), f.p(v, .022, crest(v)))
            f.part.face(BLACK, f.p(u, -.022, crest(u)), f.p(v, -.022, crest(v)), f.p(v, .022, crest(v)), f.p(u, .022, crest(u)))


# Lanterns, snapped to the kerb.
for x, z, kind in ((-1530.6, 1868, 'brazo'), (-1538.4, 1867, 'brazo'), (-1518.5, 1874, 'brazo'), (-1578.2, 1865.3, 'remate'), (-1594.3, 1863.4, 'remate'),
                   (-1664, 1858.5, 'brazo'), (-1688, 1853.6, 'brazo'), (-1706, 1855, 'remate'), (-1755.3, 1850, 'brazo'), (-1777.2, 1848.5, 'remate'),
                   (-1611.0, 1897.5, 'brazo'), (-1620.6, 1897, 'remate'), (-1640.5, 1895, 'remate'), (-1589.6, 1950.4, 'brazo'), (-1588.3, 1930, 'brazo'),
                   (-1593.0, 1972.5, 'remate'), (-1592.9, 1966.2, 'remate'), (-1646.5, 1979, 'remate'), (-1634.5, 1980, 'remate'),
                   (-1595.5, 2014, 'remate'), (-1597.9, 2035, 'remate'), (-1652.0, 1906.5, 'remate'), (-1614.5, 1889, 'brazo')):
    q, a = kerbspot(x, z, .24)
    farol(*q, kind, a=a)
q, a = kerbspot(-1603.3, 2043, .48)
kit.Local(muebles, *q, level(*q), a).box(('Concrete', 'cfcdc5'), -.27, .27, -.27, .27, -.05, .14)
farol(*q, 'remate', level(*q)+.12, a, 4.0)
for x, z in ((-1637.5, 1906.2), (-1600.6, 1908.6), (-1603.6, 1972.6), (-1643.6, 1967.5)):
    q, a = kerbspot(x, z, .95)
    farol(*q, 'doble', a=a)

# Ball bollards on the carriageway round the square.
inner_edge = [g for g in edge_lines if g.distance(ring) < .1]
run = max(inner_edge, key=lambda g: g.length)
frame = Frame(run)
s = 1.0
blocked = merge(*[Point(x, z).buffer(1.1) for x, z in ((-1596.0, 1947.0), (-1643.3, 1900.6))], tram.buffer(1))
while s < run.length:
    (x, z), a = frame.at(s)
    wanted = (x > -1604 and 1914 < z < 1950) or (z < 1912 and -1620 < x < -1604) or (x < -1638 and 1924 < z < 1957)
    if wanted:
        q, _ = kerbspot(x, z, -.45)
        if not blocked.contains(Point(q)):
            lean = rng.random() < .25
            bollard(*q, rng.uniform(.04, .13) if lean else rng.uniform(0, .02), rng.uniform(0, tau))
    s += rng.uniform(3.1, 3.7)
# Two rows on the apron of Avenida B. The gap at -1757.5 is in the photos.
lane = lambda x: 1848.35+(x+1752)*.094
for x in (-1766.4, -1764.3, -1762.3, -1760, -1758.3, -1754.2, -1752):
    z = lane(x)-.9
    bollard(x, z, rng.choice((.02, .07, .14, .2)), rng.uniform(0, tau), rng.choice(('d6d4cc', 'c9362c')))
for x in (-1770, -1768.5, -1765.5, -1761.5, -1759.5, -1755.5, -1753.5, -1745.5, -1743):
    q, _ = kerbspot(x, 1839.5+(x+1770)*.1, -1.45)
    bollard(*q, rng.choice((.01, .03, .1, .15)), rng.uniform(0, tau), rng.choice(('d6d4cc', 'c9362c')))
for x in (-1517.6, -1519.4):
    q, _ = kerbspot(x, 1874, -.35)
    bollard(*q, .03, 1, 'd6d4cc')

for x, z in ((-1600.2, 1944.5), (-1641, 1905.8), (-1637, 1972.2)):
    hydrant(*kerbspot(x, z, .55)[0])
hydrant(-1611.25, 1858.75, ('Metal', 'd6a82c'))
for x, z, color, shape in ((-1606, 1867.2, 'd9d7cf', 'square'), (-1638.5, 1858.2, 'b33a33', 'round'), (-1723.2, 1852.9, 'b33a33', 'round'),
                           (-1651.5, 1905.2, 'b33a33', 'round'), (-1591.9, 1963.8, 'd9d7cf', 'square'), (-1600.0, 1968, 'd9d7cf', 'square')):
    q, a = kerbspot(x, z, .3)
    kit.sign_post(muebles, *q, level(*q), heading(*q), color, shape, 2.5)
# Green slatted bins and iron benches stand on the ring, backs to the garden.
for x, z in ((-1602.3, 1969.6), (-1630.5, 1905.4), (-1642.3, 1930)):
    q, a = kerbspot(x, z, 1.25)
    f = kit.Local(muebles, *q, level(*q), a)
    f.lathe(('Metal', '24503a'), [(.2, .06), (.25, .78), (.27, .8), (.27, .86), (.2, .86)], 10, cap=False)
    f.face(BLACK, *f.ring(.21, .7, 10))

# Gates and barriers at the closed arms of Calle 5a and Calle 6ta.
verjas = scene.part('Mobiliario', 'Near Verjas')
p, q = (-1620.45, 1895.0), (-1613.25, 1896.55)
floor_ = max(level(*p), level(*q), level(-1617, 1895.8))
for t0, t1 in ((0, .16), (.16, .5), (.5, .84), (.84, 1)):
    u, v = (tuple(p[k]+(q[k]-p[k])*t for k in (0, 1)) for t in (t0, t1))
    bars(verjas, u, v, floor_+.04, floor_+2.35, .28 if .1 < (t0+t1)/2 < .9 else 0)
m = tuple(p[k]+(q[k]-p[k])*.66 for k in (0, 1))
kit.Local(verjas, *m, floor_, axis(p, q)).box(('Metal', 'dcdad2'), -.24, .24, .03, .05, 1.25, 1.95, foot=True)
# Open leaf of Calle 5a, folded along the east walk, with a blank plate.
q, a = kerbspot(-1584.9, 1897, .22)
r, _ = kerbspot(-1584.5, 1893.9, .22)
bars(verjas, q, r, level(*q)+.06, level(*q)+2.5)
kit.Local(verjas, *q, level(*q), axis(q, r)).box(('Metal', 'dcdad2'), .9, 1.35, -.05, -.03, 1.3, 2.0, foot=True)
# Calle 7a passage: one open leaf at each mapped gate.
for u, v in (((-1645.55, 1862.1), (-1645.75, 1863.3)), ((-1647.72, 1888.9), (-1647.62, 1887.7))):
    bars(verjas, u, v, level(*u)+.05, level(*u)+2.3)

kerb5, _ = kerbspot(-1585.3, 1863.9, .3)
lift_gate(*kerb5, (-1580.9, 1863.9), 2.9)
west6, _ = kerbspot(-1617, 1859.4, .28)
east6, _ = kerbspot(-1610.9, 1860.4, .28)
reach = dist(west6, east6)/2-.25
lift_gate(*west6, east6, reach)
lift_gate(*east6, west6, reach)
# Striped concrete barrier on the corner.
q, a = kerbspot(-1618.9, 1860.9, .42)
h = level(*q)
f = kit.Local(muebles, *q, h, a)
profile = [(-.24, 0), (.24, 0), (.22, .12), (.1, .34), (.08, .78), (-.08, .78), (-.1, .34), (-.22, .12)]
stripes = [('Concrete', c) for c in ('d9d6cb', '2b2b2a', 'd9d6cb', 'c79430')]
for i in range(7):
    # Slanted bands: each section leans along the barrier with height.
    cut = lambda v, w, k: (min(.95, max(-.95, -1.15+k*.34-(w-.39)*.62)), v, w)
    for p, q in zip(profile, profile[1:]+profile[:1]):
        pts = [cut(*p, i), cut(*q, i), cut(*q, i+1), cut(*p, i+1)]
        f.face(stripes[i % 4], *pts)
for u in (-.95, .95):
    f.face(stripes[0], *[(u, *p) for p in (profile if u > 0 else profile[::-1])])
q, a = kerbspot(-1586.2, 1863.6, .25)

# Passive protection canopies of corrugated sheet on posts ------------------------------
toldos = scene.part('Mobiliario', 'Mid Cubiertas de zinc')


def canopy(x0, x1, z0, side, color, tin, step=2.3, drop=.5, reach=1.0, props=True):
    """Lean-to over a walk of Avenida B. side -1 is the north walk."""
    xs = [x0+(x1-x0)*i/max(1, round((x1-x0)/step)) for i in range(max(1, round((x1-x0)/step))+1)]
    row = []
    for x in xs:
        q, a = kerbspot(x, z0(x), .13)
        h = level(*q)
        row.append((q, h))
        f = kit.Local(toldos, *q, h, (1, 0))
        f.box(color, -.045, .045, -.045, .045, 0, 2.62, top=False)
    for (p, h), (q, k) in zip(row, row[1:]):
        d = axis(p, q)
        up = lambda s, out: (*shift(p if not s else q, d, 0, side*out), (h if not s else k)+2.62)
        # Edge beam, two purlins and the sheet, rising to the wall.
        size = dist(p, q)
        out = lambda s, v, w: (*shift(p if not s else q, d, 0, v*(-side)), (h if not s else k)+w)
        toldos.face(color, out(0, -.03, 2.55), out(1, -.03, 2.55), out(1, -.03, 2.67), out(0, -.03, 2.67))
        sheet = [out(0, -.38, 2.5), out(1, -.38, 2.5), out(1, reach-.25, 2.5+drop+.25), out(0, reach-.25, 2.5+drop+.25)]
        if newell(list(sheet))[2] < 0:
            order = [3, 2, 1, 0]
        else:
            order = [0, 1, 2, 3]
        uv = [(0, 0), (size, 0), (size, 1.5), (0, 1.5)]
        shade = ('Ground', rng.choice(tin), 'zinc')
        toldos.face(shade, *[sheet[i] for i in order], uv=[uv[i] for i in order])
    if props:
        # Raking struts to the gutter.
        for (p, h) in row[::2]:
            d = axis(row[0][0], row[-1][0])
            o = shift(p, d, 0, side*.34)
            toldos.tube(('Metal', '6f7273'), [(*p, h+1.7), (*o, h+2.5)], .018, 3)


SHEET = ('7d7f7b', '74756f', '86867f', '6b6760')
canopy(-1581.5+12.3, -1547, lambda x: 1865.2+(x+1560)*.06, -1, DARK, SHEET)
canopy(-1578.5, -1545.5, lambda x: 1870+(x+1560)*.09, 1, DARK, SHEET)
canopy(-1671.5, -1650.2, lambda x: 1855.3+(x+1660)*.1, -1, MAROON, SHEET, 2.6)
canopy(-1658.8, -1650.6, lambda x: 1859+(x+1660)*.1, 1, MAROON, SHEET, 2.6)
# Tall bar gates standing open at the east end.
for x, z, side in ((-1546.2, 1866, -1), (-1544.6, 1871.4, 1)):
    q, a = kerbspot(x, z, .2)
    r, _ = kerbspot(x+2.1, z+.12, .2)
    bars(verjas, q, r, level(*q)+.08, level(*q)+2.75)
    kit.Local(verjas, *r, 0, (1, 0)).part.tube(BLACK, [(*r, level(*r)+1.5), (*shift(r, (1, 0), 1.0), level(*r)+.02)], .03, 4)

# Roofless fronts that the map leaves out ------------------------------------------------
ruinas = scene.part('Ruinas', 'Muros de fachada')
ruina_fina = scene.part('Ruinas', 'Near Vanos y revoques')


def wall(part, p, q, profile, holes, skins, depth=.5, back=('Ground', '84705a', 'stone'), toward=1, side=('Ground', '7a6a58', 'stone')):
    """Free-standing front between plan points p and q.

    profile is the outline (s, height above sea), holes are (s0, s1, y0, y1) or polygons,
    skins are (polygon or None, colour) painted in order on the street face.
    toward 1 puts the street to the right of p to q in map coordinates.
    Returns the point function at(s, height, depth) and the street face's outline.
    """
    a = axis(p, q)
    n = (-a[1]*toward, a[0]*toward)
    openings = [h if isinstance(h, Polygon) else box(h[0], h[2], h[1], h[3]) for h in holes]
    shape = Polygon(profile).difference(union_all(openings)) if openings else Polygon(profile)
    at = lambda s, y, d=0: (p[0]+a[0]*s-n[0]*d, p[1]+a[1]*s-n[1]*d, y)
    at.look = n

    def face(color, pts, look):
        xyz = [at(*t) for t in pts]
        if sum(i*j for i, j in zip(newell(xyz), look)) < 0:
            xyz, pts = xyz[::-1], pts[::-1]
        part.face(color, *xyz, uv=[(t[0]+(t[2] if len(t) > 2 else 0), t[1]) for t in pts] if color[0] == 'Ground' else None)
    left = shape
    for region, color in reversed(skins):
        piece = left if region is None else left.intersection(region)
        left = Polygon() if region is None else left.difference(region)
        for g in polygons(piece):
            for tri in get_parts(constrained_delaunay_triangles(g)):
                if tri.area > 2e-4:
                    face(color, [(*c, 0) for c in tri.exterior.coords[:3]], (*n, 0))
    for g in polygons(shape):
        for tri in get_parts(constrained_delaunay_triangles(g)):
            if tri.area > 2e-4:
                face(back, [(*c, depth) for c in tri.exterior.coords[:3]], (-n[0], -n[1], 0))
        for r in (g.exterior, *g.interiors):
            for c, d in zip(r.coords, r.coords[1:]):
                if dist(c, d) > .02:
                    u, v = d[0]-c[0], d[1]-c[1]
                    look = (a[0]*v, a[1]*v, -u) if r is g.exterior and r.is_ccw else (-a[0]*v, -a[1]*v, u)
                    face(side, [(*c, 0), (*d, 0), (*d, depth), (*c, depth)], look)
    return at, shape


def put(part, color, at, pts, d=0):
    """Flat shape on a front. pts are (s, height), d is the depth behind the street face."""
    xyz = [at(*t, d) for t in pts]
    if sum(i*j for i, j in zip(newell(xyz), (*at.look, 0))) < 0:
        xyz, pts = xyz[::-1], pts[::-1]
    part.face(color, *xyz, uv=[tuple(t) for t in pts] if color[0] == 'Ground' else None)


def spread(part, color, at, region, d=0, rim=0):
    """Any polygon on a front, with an optional broken edge that reaches back to the wall."""
    for g in polygons(region):
        for tri in get_parts(constrained_delaunay_triangles(g)):
            if tri.area > 1e-4:
                put(part, color, at, tri.exterior.coords[:3], d)
        if rim:
            for ring__ in (g.exterior, *g.interiors):
                for c, e in zip(ring__.coords, ring__.coords[1:]):
                    if dist(c, e) < .012:
                        continue
                    part.face((*color[:1], blend(color[1], '3a342c', .35), *color[2:]), at(*c, d), at(*e, d), at(*e, d+rim), at(*c, d+rim))


def away(part, color, pts, c):
    """Face turned away from a centre point."""
    look = [sum(p[k] for p in pts)/len(pts)-c[k] for k in range(3)]
    part.face(color, *(pts if sum(i*j for i, j in zip(newell(list(pts)), look)) >= 0 else pts[::-1]))


def relief(part, color, at, pts, out, back=0):
    """Convex block that stands out of a front."""
    lo, hi = [at(*t, back) for t in pts], [at(*t, -out) for t in pts]
    c = [sum(p[k] for p in lo+hi)/len(lo+hi) for k in range(3)]
    away(part, color, hi, c)
    for i in range(len(pts)):
        away(part, color, [lo[i-1], lo[i], hi[i], hi[i-1]], c)


def slab_(part, color, at, s0, s1, y0, y1, out, back=0):
    relief(part, color, at, [(s0, y0), (s1, y0), (s1, y1), (s0, y1)], out, back)


def corbel(part, color, at, s, y, width=.24, size=1.0):
    """Heavy two-step bracket under a balcony."""
    for prof in ([(0, 0), (.68, 0), (.68, -.13), (.55, -.26), (0, -.3)], [(0, -.3), (.43, -.3), (.42, -.4), (.25, -.56), (0, -.68)]):
        ends = [[at(s+k*width/2, y+h*size, -o*size) for o, h in prof] for k in (-1, 1)]
        c = [sum(p[k] for p in ends[0]+ends[1])/(2*len(prof)) for k in range(3)]
        for e in ends:
            away(part, color, e, c)
        for i in range(1, len(prof)):
            away(part, color, [ends[0][i-1], ends[0][i], ends[1][i], ends[1][i-1]], c)


def fill(part, at, s0, s1, y0, y1, depth, color):
    """Panel set back inside an opening."""
    put(part, color, at, [(s0, y0), (s1, y0), (s1, y1), (s0, y1)], depth)


def arched(s0, s1, y0, spring, rise, n=8):
    """Opening with a segmental head."""
    return Polygon([(s0, y0), (s1, y0)]+[(s1+(s0-s1)*i/n, spring+rise*(1-(2*i/n-1)**2)) for i in range(n+1)])


def flake(s, y, w, h, n=13):
    """Broken patch of plaster: many angular bits grown together."""
    bits = []
    for _ in range(n):
        r, t = rng.random()**.7*.5, rng.uniform(0, tau)
        c, e = (s+w*r*cos(t), y+h*r*sin(t)), rng.uniform(.14, .3)
        bits.append(Polygon([(c[0]+w*e*cos(tau*k/5+t)*rng.uniform(.6, 1.2), c[1]+h*e*sin(tau*k/5+t)*rng.uniform(.6, 1.2)) for k in range(5)]).convex_hull)
    return max(polygons(union_all(bits).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre').simplify(.015)), key=lambda g: g.area)


def ragged(s0, s1, y, top_, step=.34, rough=.34):
    """Plaster above a torn lower edge."""
    rim, s, h = [], s0, y
    while s < s1:
        rim.append((s, h))
        if rng.random() < .4:
            h = y+rng.uniform(-rough, rough)*1.3
            rim.append((s+.03, h))
        h = max(y-1.6*rough, min(y+1.6*rough, h+rng.uniform(-.5, .5)*rough))
        s += rng.uniform(.3, 1.3)*step
    return Polygon(rim+[(s1, h), (s1, top_), (s0, top_)]).buffer(0)


def drips(part, at, region, tones, s, y, length, width, d=-.008):
    """Thin rain mark with a soft, paler border."""
    for k, tone__ in zip((1, .5), tones):
        w, n = width*k, length*(.72+.28*k)
        j = [rng.uniform(.75, 1.15) for _ in range(6)]
        mark = Polygon([(s-w/2, y), (s-w/2*j[0], y-n*.4), (s-w*.46*j[1], y-n*.8), (s-w*.4, y-n*.97), (s-w*.1, y-n*j[4]*.98), (s+w*.34, y-n*.95), (s+w*.44*j[2], y-n*.7),
                        (s+w/2*j[3], y-n*.35), (s+w/2, y)]).buffer(0)
        spread(part, ('Ground', tone__, 'plain'), at, mark.intersection(region), d-.004*(k < 1))


BRICKS = ('8d5542', '9b6049', '7b4a3b', 'a56b50', '85513f')
SLABS = ('8f6d4e', 'a07c58', '7a5c44', 'ab8862', '6c513e', '94765a')
STONES = ('7f7466', '8b7a60', '6b6053', '968060', '77654e', '80705c')


def courses(part, at, area):
    """Thin flat brick and stone laid in uneven courses, with some bigger rubble, over dark mortar."""
    prepare(area)
    west, low_, east, high_ = area.bounds
    s0 = west
    while s0 < east:
        s1 = min(east, s0+rng.uniform(1.6, 3.4))
        y, run_ = low_, 0
        while y < high_:
            if run_ <= 0:
                kind, run_ = rng.choices('bsr', (5, 5, 1.6))[0], rng.randint(2, 6)
            run_ -= 2 if kind == 'r' else 1
            h, (l0, l1), tones = {'b': (rng.uniform(.055, .075), (.2, .42), BRICKS), 's': (rng.uniform(.06, .12), (.28, .75), SLABS),
                                  'r': (rng.uniform(.13, .22), (.16, .46), STONES)}[kind]
            s = s0+rng.uniform(-.2, .05)
            while s < s1:
                n = rng.uniform(l0, l1)
                e = lambda k: rng.uniform(-k, k)
                stone = [(s+.008, y+.006+e(.006)), (s+n-.008, y+.006+e(.006)), (s+n-.01+e(.012), y+h-.007+e(.006)), (s+.01+e(.012), y+h-.007+e(.006))]
                if kind == 'r':
                    # Field stones of uneven size: one corner knocked off, never a regular net.
                    b, t, k = y+e(.03), y+h+e(.035), rng.uniform(.06, .3)
                    stone = [(s+.01+e(.02), b+.02), (s+n*rng.uniform(.4, .7), b), (s+n-.01+e(.02), b+.02+e(.02)), (s+n-.01+e(.03), t-h*k)]
                    stone += [(s+n*(1-k), t-.01), (s+.015+e(.03), t-.015+e(.02))]
                    stone = list(Polygon(stone).convex_hull.exterior.coords)[:-1]
                g = Polygon(stone)
                if g.is_valid and rng.random() > .045:
                    if not area.contains(g):
                        g = max(polygons(g.intersection(area).simplify(.006)) or [Polygon()], key=lambda g: g.area)
                        stone = list(g.exterior.coords)[:-1] if g.area > .003 and g.area > .96*g.convex_hull.area else None
                    if stone:
                        tone__ = blend(rng.choice(tones), rng.choice(SLABS), rng.uniform(0, .35))
                        out = rng.uniform(.008, .034)
                        put(part, ('Ground', tone__, 'plain'), at, stone, -out)
                        if rng.random() < .3 and len(stone) == 4:
                            # Underside in shade of the stones that stand out most.
                            b, c = sorted(stone, key=lambda t: t[1])[:2]
                            part.face(('Ground', blend(tone__, '241c16', .6), 'plain'), at(*b, -out), at(*c, -out), at(*c, 0), at(*b, 0))
                s += n
            y += h
        s0 = s1


def brick_head(part, at, s0, s1, y, h=.42):
    """Flat arch of bricks on edge, leaning to the middle."""
    n = max(6, round((s1-s0+.3)/.115))
    for i in range(n):
        lean = lambda t: (t-.5)*.34
        u, v = i/n, (i+1)/n
        w = s1-s0+.24
        pts = [(s0-.12+w*u+.008, y), (s0-.12+w*v-.008, y), (s0-.12+w*v-.008+lean(v), y+h*rng.uniform(.9, 1.03)), (s0-.12+w*u+.008+lean(u), y+h*rng.uniform(.9, 1.03))]
        relief(part, ('Ground', rng.choice(BRICKS), 'plain'), at, pts, rng.uniform(.03, .05))


OLD_LIME, CMU = ('Ground', '98938a', 'plain'), ('Ground', '8b8a84', 'paver')
CEMENT_ = ('Ground', '837f79', 'plain')

# North side, x -1568 to -1536. Brick and rubble front of three floors with blocked openings.
p, q = (-1569.45, 1864.32), (-1535.6, 1866.2)
size = dist(p, q)
base = [scene.ground(*shift(p, axis(p, q), size*i/8, 0))+WALK for i in range(9)]
floor_at = lambda s: base[min(7, int(s/size*8))]*(1-(s/size*8) % 1)+base[min(8, int(s/size*8)+1)]*((s/size*8) % 1) if s < size else base[8]
low, top = min(base)-.5, max(base)
profile = [(0, low), (size, low), (size, top+8.6), (size-1.6, top+9.1), (size-4, top+8.9), (size-5.2, top+8.3), (size-9, top+8.5), (size-10.5, top+8.3),
           (size-14, top+8.5), (size-15, top+7.7), (size-19, top+7.9), (size-20.2, top+7.0), (size-24, top+7.2), (size-26, top+6.3), (2.5, top+6.5), (0, top+5.9)]
blocks, holes = [], []
# The order from the east end is in the photos: wide opening, narrow one, stone portal, barred door, small window.
for s0, s1, sill, head, kind in ((2.2, 3.4, .02, 2.7, 'bloque'), (5.9, 7.1, .5, 2.7, 'bloque'), (9.6, 10.8, .02, 2.75, 'reja'), (13.2, 14.4, .02, 2.7, 'ladrillo'),
                                 (16.8, 18.0, .55, 2.7, 'bloque'), (20.1, 21.0, 1.05, 2.45, 'bloque'), (22.2, 23.5, .12, 2.75, 'reja'), (25.0, 26.8, .22, 3.55, 'portal'),
                                 (28.5, 29.7, .02, 2.6, 'ladrillo'), (30.7, 33.0, .02, 2.75, 'ladrillo')):
    y = floor_at((s0+s1)/2)
    holes.append((s0, s1, y+sill, y+head))
    blocks.append((s0, s1, y+sill, y+head, kind))
windows = [(s, s+1.05, top+3.75, top+5.75) for s in (2.3, 6.0, 9.7, 13.3, 17.1, 20.5)]+[(28.7, 29.75, top+3.9, top+5.6)]
windows += [(s, s+1.05, top+6.45, top+h) for s, h in ((20.5, 8.0), (24.7, 7.9), (28.7, 7.9), (17.1, 7.5))]
holes += windows
# Grey and white plaster holds on to the upper floors in the west and centre, torn along its foot.
plaster = merge(ragged(-.2, 23.2, top+3.55, top+10, rough=.42), ragged(23.1, 27.4, top+5.2, top+10, rough=.5), box(23.9, top+3.4, 24.4, top+5.6))
for s, y, w, h in ((4.6, 5.0, 1.5, 1.2), (12.0, 4.5, 1.3, 1.5), (15.4, 6.3, 2.0, 1.2), (19.3, 4.4, 1.2, 1.5), (8.4, 6.2, 1.5, 1.0), (22.6, 6.6, 1.7, 1.5), (25.6, 7.6, 1.7, .9)):
    plaster = plaster.difference(flake(s, top+y, w, h))
patches = [flake(*t) for t in ((31.9, top+3.5, 1.9, .65), (30.2, top+1.0, .8, 1.7), (33.5, top+1.5, .6, 1.0), (27.6, top+1.0, .7, 1.1), (27.5, top+3.3, .9, 1.2),
                               (24.1, top+.9, .9, .8), (21.6, top+1.9, .5, 1.1), (19.0, top+1.1, 1.0, 1.2), (15.3, top+1.6, 1.2, 1.9), (12.0, top+1.0, 1.1, 1.4),
                               (8.3, top+1.4, 1.1, 1.8), (4.5, top+1.2, 1.3, 1.5), (31.3, top+6.9, 1.4, 1.0), (1.0, top+2.0, .9, 1.7))]
at, shape = wall(ruinas, p, q, profile, holes, [(None, ('Ground', '6d5543', 'plain')), (plaster, OLD_LIME), (merge(*patches), CEMENT_)], .55, back=('Ground', '745f4c', 'plain'),
                 side=('Ground', '6a5444', 'plain'))
frame_ = box(24.45, low, 27.35, floor_at(26)+4.35)
bare = shape.difference(merge(plaster, frame_, *[g.buffer(.02) for g in patches])).buffer(-.01)
courses(ruina_fina, at, bare)
spread(ruina_fina, OLD_LIME, at, plaster.intersection(shape).difference(frame_), -.045, .045)
for g in patches:
    spread(ruina_fina, CEMENT_, at, g.intersection(shape).difference(frame_), -.05, .05)
# Weathering of the plaster: pale and dark clouds, then rain marks below the sills.
for _ in range(20):
    s, y = rng.uniform(.5, 26), top+rng.uniform(4, 7.6)
    spread(ruina_fina, ('Ground', rng.choice(('a8a49b', '8d8880', 'b0aca3')), 'plain'), at,
           flake(s, y, rng.uniform(.7, 1.6), rng.uniform(.9, 2.0)).intersection(plaster).intersection(shape).buffer(-.02), -.052-rng.random()*.006)
for s0, s1, y0, _ in windows:
    for _ in range(3):
        drips(ruina_fina, at, plaster.intersection(shape), ('86817a', '726d66'), rng.uniform(s0-.1, s1+.1), y0-.02, rng.uniform(.5, 1.5), rng.uniform(.07, .17), -.062)
for s0, s1, y0, y1, kind in blocks:
    if kind == 'reja':
        for i in range(9):
            s = s0+(i+.5)*(s1-s0)/9
            slab_(ruina_fina, BLACK, at, s-.011, s+.011, y0, y1, -.18, .2)
        for y in (y0+.08, y0+1.0, y0+1.8, y1-.12):
            slab_(ruina_fina, BLACK, at, s0, s1, y, y+.045, -.17, .21)
        slab_(ruina_fina, ('Ground', '8d8679', 'plain'), at, s0-.12, s1+.12, y0-.6, y0, .16)
    elif kind == 'portal':
        fill(ruina_fina, at, s0, s1, y0, y1, .22, CMU)
        for s, w in ((25.6, .5), (25.9, .8), (26.2, .4)):
            spread(ruina_fina, ('Ground', 'b9b5ab', 'plain'), at, flake(s, y0+1.75-(s-25.6), w, 1.3).intersection(box(s0+.05, y0, s1-.05, y1)), .205)
    else:
        y = y0 if kind == 'bloque' else y1-.62
        fill(ruina_fina, at, s0, s1, y, y1, .2, CMU)
        if y > y0:
            # Salmon render over block below, the last courses bare. White splashes of paint.
            fill(ruina_fina, at, s0, s1, y0, y, .18, ('Ground', 'a86f50', 'paver'))
            u, v, k = (s0+s1)/2, y0+(y-y0)*.58, (s1-s0)/2.3
            for du, dv, w, h in ((-.1, .1, 1.3, .42), (-.3, -.2, .5, .5), (.1, -.62, 1.0, .3)):
                spread(ruina_fina, ('Ground', 'cbc5ba', 'plain'), at, flake(u+du*k, v+dv, w*k, h, 16).intersection(box(s0+.04, y0+.05, s1-.04, y-.04)), .165)
    if kind != 'portal':
        brick_head(ruina_fina, at, s0, s1, y1)
# Tall portal of brown stone: piers in courses, capitals, lintel and a worn cornice.
y, warm = floor_at(25.9), ('8a6149', '7a5340', '946a50', '83604c')
for s in (24.5, 26.8):
    for i in range(7):
        slab_(ruina_fina, ('Ground', warm[(i*3+int(s)) % 4], 'plain'), at, s+.02*(i == 0), s+.5, y-.3+i*.56, y-.3+(i+1)*.56-.012, .12 if i else .17)
    slab_(ruina_fina, ('Ground', warm[2], 'plain'), at, s-.05, s+.55, y+3.45, y+3.6, .19)
for i in range(5):
    slab_(ruina_fina, ('Ground', warm[i % 4], 'plain'), at, 24.5+i*.56, 24.5+(i+1)*.56-.012, y+3.6, y+4.0, .13)
for w, h0, h1, out in ((.02, 4.0, 4.1, .18), (.1, 4.1, 4.22, .26), (.17, 4.22, 4.31, .33)):
    slab_(ruina_fina, ('Ground', warm[1], 'plain'), at, 24.5-w, 27.3+w, y+h0, y+h1, out)
slab_(ruina_fina, ('Ground', '8d8679', 'plain'), at, 24.9, 26.9, y-.5, y+.2, .2)
# Grey timber posts still stand in some windows.
for s0, s1, y0, y1 in windows[::2]:
    for s in (s0+.03, s1-.13):
        slab_(ruina_fina, ('Concrete', '7d766b'), at, s, s+.1, y0, y1-.05, -.16, .28)
# Return wall at the recess beside the old hotel.
side_, side_shape = wall(ruinas, (-1535.6, 1866.2), (-1535.25, 1860.9), [(0, low), (5.3, low), (5.3, top+5.2), (3.2, top+6.1), (1.5, top+8.2), (0, top+8.6)], [],
     [(None, ('Ground', '6d5543', 'plain'))], .5, back=('Ground', '745f4c', 'plain'), toward=1, side=('Ground', '6a5444', 'plain'))
lime_ = merge(ragged(.5, 5.3, top+1.2, top+4.0), flake(1.6, top+5.4, 1.6, 2.2))
courses(ruina_fina, side_, side_shape.intersection(box(0, top-.9, 5.3, top+9)).difference(lime_).buffer(-.01))
spread(ruina_fina, OLD_LIME, side_, lime_.intersection(side_shape), -.045, .045)

# South side, x -1780 to -1754. Lime-washed front: light balconies in the west, heavy arches in the east.
p, q = (-1781.0, 1847.95), (-1753.5, 1850.4)
size = dist(p, q)
base = [scene.ground(*shift(p, axis(p, q), size*i/8, 0))+WALK for i in range(9)]
low, top = min(base)-.5, sum(base)/9
LIMED = ('Ground', 'd2cfc4', 'plain')
profile = [(0, low), (size, low), (size, top+9.2), (size-7.5, top+9.2), (size-7.5, top+8.9), (size-10.4, top+8.6), (size-10.4, top+7.0), (size-12, top+7.2), (size-12.1, top+6.1),
           (size-14, top+6.3), (size-14.2, top+7.1), (size-16, top+7.0), (size-16.2, top+5.9), (size-18, top+6.2), (size-18.2, top+7.3), (4.3, top+7.5), (4.2, top+8.2), (0, top+8.0)]
doors = ((1.7, 3.9, 2.9, 'bloque'), (5.7, 6.75, 2.6, 'puerta'), (8.3, 9.7, 2.8, 'bloque'), (11.5, 12.6, 2.65, 'puerta'), (14.0, 15.1, 2.5, 'bloque'),
         (17.6, 19.0, 2.95, 'arco'), (20.7, 22.5, 3.3, 'reja'), (24.6, 26.2, 2.95, 'arco'))
holes = []
for s0, s1, h, kind in doors:
    y = floor_at((s0+s1)/2)
    holes.append(arched(s0, s1, y+.02, y+h-.38, .38) if kind in ('arco', 'reja') else (s0, s1, y+.02, y+h))
upper = [(1.9, 3.7, 6.7), (5.8, 7.0, 6.4), (8.5, 9.8, 6.3), (11.3, 12.5, 6.1), (14.1, 15.2, 6.0)]
holes += [(s0, s1, top+3.9, top+h) for s0, s1, h in upper]
holes += [arched(s0, s1, top+3.9, top+5.95, .36) for s0, s1 in ((17.7, 18.9), (20.9, 22.1), (24.8, 26.0))]
holes += [arched(s0, s1, top+7.3, top+8.2, .25) for s0, s1 in ((20.9, 22.1), (24.8, 26.0))]
# The foot is damp up to an uneven line. Larger bare areas are close in tone to the wash.
foot_ = Polygon([(-.1, low)]+[(size+.1, low)]+[(size+.1-i*.55, top+.34+.3*grain(i, 0, 2.2, 'pie')+.12*grain(i, 0, .9, 'pi')) for i in range(51)]+[(-.1, top+.5)]).buffer(0)
at, shape = wall(ruinas, p, q, profile, holes, [(None, LIMED), (foot_, ('Ground', 'a8a499', 'plain'))], .5, back=('Ground', '979387', 'plain'), toward=-1, side=('Ground', 'a19c8f', 'plain'))
for s, y, w, h in ((.9, 1.6, .9, 2.2), (4.8, 2.0, 1.2, 1.9), (7.5, 1.3, 1.1, 1.4), (10.6, 2.3, 1.3, 1.3), (13.2, 1.2, 1.0, 1.8), (16.1, 2.1, 1.2, 2.2), (19.9, 1.4, 1.0, 1.6), (23.5, 2.4, 1.4, 1.5),
                   (26.8, 1.3, .9, 2.0), (5.0, 5.6, 1.1, 1.6), (10.5, 5.1, 1.0, 1.1), (16.3, 5.4, 1.1, 1.9), (19.9, 5.7, 1.3, 2.1), (23.4, 6.4, 1.6, 2.4), (.9, 6.0, 1.0, 1.7), (26.8, 6.6, 1.0, 2.2)):
    spread(ruina_fina, ('Ground', rng.choice(('cac6ba', 'c5c2b6', 'c8c9bb', 'ccc8bb')), 'plain'), at, flake(s, top+y, w, h).intersection(shape), -.006)
    spread(ruina_fina, ('Ground', rng.choice(('bbb7aa', 'b8b2a4', 'babcad')), 'plain'), at, flake(s+rng.uniform(-.2, .2), top+y-.2, w*.5, h*.42, 9).intersection(shape), -.010)
# Brick shows in one broken spot, in real courses.
courses(ruina_fina, at, flake(16.15, top+6.3, .9, .8).intersection(shape))
for s0, s1, h, kind in doors:
    y = floor_at((s0+s1)/2)
    if kind in ('bloque', 'arco'):
        over = y+h-(.62 if kind == 'arco' else 0)
        fill(ruina_fina, at, s0, s1, y+.02, over, .16, ('Ground', 'bdb9ae', 'paver'))
        if kind == 'arco':
            # Barred light over the block fill, dark behind.
            put(ruina_fina, ('Ground', '26241f', 'plain'), at, [(s0, over), (s1, over), (s1, y+h), (s0, y+h)], .36)
            for i in range(9):
                u = s0+(i+.5)*(s1-s0)/9
                slab_(ruina_fina, BLACK, at, u-.011, u+.011, over, y+h-.38+.38*(1-(2*(i+.5)/9-1)**2), -.1, .12)
            slab_(ruina_fina, BLACK, at, s0, s1, over+.28, over+.31, -.09, .13)
            slab_(ruina_fina, ('Ground', 'b5b1a5', 'plain'), at, s0, s1, over-.04, over+.03, -.02, .2)
    elif kind == 'puerta':
        fill(ruina_fina, at, s0, s1, y+.02, y+h, .22, ('Metal', '33302c'))
        for k in range(2):
            u = s0+.06+k*(s1-s0)/2
            for lo, hi in ((.15, .8), (.95, h-.25)):
                slab_(ruina_fina, ('Metal', '413c36'), at, u, u+(s1-s0)/2-.12, y+lo, y+hi, -.2, .22)
        slab_(ruina_fina, ('Concrete', 'aaa69a'), at, s0-.05, s1+.05, y-.5, y+.03, .1)
    else:
        # Boarded light over a tall bar gate.
        put(ruina_fina, ('Ground', '1f1d1a', 'plain'), at, [(s0, y), (s1, y), (s1, y+h), (s0, y+h)], .42)
        fill(ruina_fina, at, s0+.05, s1-.45, y+1.95, y+3.12, .14, ('Concrete', 'b4b1a5'))
        spread(ruina_fina, ('Concrete', '5b574f'), at, flake((s0+s1)/2-.2, y+2.45, 1.2, .3).intersection(box(s0+.05, y+1.95, s1-.45, y+3.12)), .13)
        for i in range(13):
            u = s0+(i+.5)*(s1-s0)/13
            slab_(ruina_fina, BLACK, at, u-.011, u+.011, y+.05, y+1.85, -.14, .16)
        for w in (.12, 1.0, 1.85):
            slab_(ruina_fina, BLACK, at, s0, s1, y+w, y+w+.05, -.13, .17)
        slab_(ruina_fina, ('Concrete', '9c988c'), at, s0-.05, s1+.05, y-.5, y+.03, .1)
    if kind in ('arco', 'reja'):
        # Thin raised band along the jambs and the segmental head.
        for u in (s0-.16, s1):
            slab_(ruina_fina, ('Ground', 'c6c2b6', 'plain'), at, u, u+.16, y+.3, y+h-.38, .05)
        rim = list(arched(s0, s1, y, y+h-.38, .38).exterior.coords)[2:11]
        for c, d in zip(rim, rim[1:]):
            relief(ruina_fina, ('Ground', 'c6c2b6', 'plain'), at, [c, d, (d[0], d[1]+.18), (c[0], c[1]+.18)], .05)
# String courses, pilasters and the cornice that is left in the east.
for s0, s1, y0, y1, out in ((0, 7.4, 3.44, 3.56, .07), (7.6, size, 3.42, 3.56, .08), (17.35, size, 6.95, 7.08, .09), (20.2, size, 8.98, 9.1, .12), (20.15, size+.03, 9.1, 9.24, .22)):
    slab_(ruina_fina, ('Ground', 'bcb8ab', 'plain'), at, s0, s1, top+y0, top+y1, out)
for s0, s1, h in ((.05, .75, 7.9), (16.6, 17.2, 6.9), (27.0, size, 8.95)):
    slab_(ruina_fina, ('Ground', 'ccc8bc', 'plain'), at, s0, s1, top-.6, top+h, .055)
balcones = scene.part('Ruinas', 'Mid Balcones apuntalados')
rejas = scene.part('Ruinas', 'Near Barandas de volutas')


def curl(c, r, start, turns, n=11):
    """Spiral from its rim to its eye."""
    return [(c[0]+r*(1-.82*i/n)*cos(start+tau*turns*i/n), c[1]+r*(1-.82*i/n)*sin(start+tau*turns*i/n)) for i in range(n+1)]


def ribbon(part, at, path, d, w=.011):
    for a_, b_ in zip(path, path[1:]):
        k = dist(a_, b_)
        if k > .004:
            n = -(b_[1]-a_[1])/k*w, (b_[0]-a_[0])/k*w
            part.face(BLACK, *[at(x, y, d) for x, y in ((a_[0]-n[0], a_[1]-n[1]), (b_[0]-n[0], b_[1]-n[1]), (b_[0]+n[0], b_[1]+n[1]), (a_[0]+n[0], a_[1]+n[1]))])


for s0, s1, heavy in ((1.0, 5.4, False), (7.7, 13.0, False), (16.9, 20.0, True), (23.7, 27.1, True)):
    y, n = top+3.72, s1-s0
    grey = ('Concrete', 'a6a397')
    slab_(balcones, grey, at, s0, s1, y, y+.14, .72)
    if heavy:
        slab_(ruina_fina, ('Concrete', '9c998d'), at, s0+.08, s1-.08, y-.1, y, .64)
        slab_(ruina_fina, ('Concrete', 'b1ada1'), at, s0-.04, s1+.04, y+.14, y+.22, .78)
        for s in (s0+.28, s0+.68, s1-.68, s1-.28):
            corbel(ruina_fina, ('Concrete', 'b3afa3'), at, s, y-.1)
    else:
        for s in (s0+.3, s0+.62, s1-.62, s1-.3):
            corbel(ruina_fina, ('Concrete', 'aaa69a'), at, s, y, .16, .62)
    y += .22 if heavy else .14
    for w in (.07, .9):
        slab_(balcones, BLACK, at, s0, s1, y+w, y+w+.03, .7, -.67)
        for s in (s0, s1-.025):
            slab_(rejas, BLACK, at, s, s+.025, y+w, y+w+.03, .68, 0)
    m = round(n/.56)
    for i in range(m+1):
        s = s0+.012+(n-.024)*i/m
        slab_(rejas, BLACK, at, s-.009, s+.009, y-.01, y+.93, .695, -.677)
        if i == m:
            break
        k, c = n/m, s+n/m/2
        flip = 1 if i % 2 else -1
        for e in (1, -1):
            # An S of two opposed spirals, with small scrolls in the corners.
            ribbon(rejas, at, curl((c+flip*e*.1, y+.5+e*.2), .165, pi*(0 if flip*e < 0 else 1), 1.35*flip), -.686)
            ribbon(rejas, at, curl((c-flip*e*k*.3, y+.5+e*.3), .07, pi*(0 if flip*e > 0 else 1), -1.1*flip, 7), -.686, .008)
    if not heavy:
        # Steel props stand on the walk just inside the kerb, with a rusted sheet over the doors.
        for u in (s0+.25, (s0+s1)/2, s1-.25):
            x, z = at(u, 0, -.62)[:2]
            g = level(x, z)
            kit.Local(balcones, x, z, g, axis(p, q)).box(GALV, -.03, .03, -.03, .03, 0, top+3.72-g, top=False)
        y = top+3.2
        balcones.face(('Ground', '77706a', 'zinc'), at(s0, y, 0), at(s1, y, 0), at(s1, y-.3, -.66), at(s0, y-.3, -.66), uv=[(0, .7), (n, .7), (n, 0), (0, 0)])
    # Rain marks start at the balcony ends and under the slab.
    for s in (s0-.06, s0+.1, s1-.1, s1+.07):
        drips(ruina_fina, at, shape, ('c0bdb1', 'b0ada1'), s, top+3.7, rng.uniform(1.0, 2.4), rng.uniform(.08, .16), -.012)
for s0, s1, _ in [*upper, (17.7, 18.9, 0), (20.9, 22.1, 0), (24.8, 26.0, 0)]:
    for _ in range(3):
        drips(ruina_fina, at, shape, ('c2bfb3', 'b2afa3'), rng.uniform(s0-.1, s1+.1), top+3.88, rng.uniform(.3, 1.1), rng.uniform(.05, .13), -.012)
for _ in range(30):
    s = rng.uniform(.2, size-.2)
    y = next((t for t in (top+9.0, top+8.4, top+7.9, top+7.0, top+6.2, top+5.6) if shape.contains(Point(s, t))), 0)
    if y:
        drips(ruina_fina, at, shape, ('bfbcb0', 'adaa9f'), s, y+.2, rng.uniform(.5, 1.9), rng.uniform(.05, .15), -.014)

# Corner house at the passage: white walls, yellow foot and surrounds, zinc roof.
casa = scene.part('Ruinas', 'Casa de la esquina')
ring_ = list(polygons(house)[0].simplify(.15).exterior.coords)[:-1]
if Polygon(ring_).exterior.is_ccw:
    ring_ = ring_[::-1]
low = min(scene.ground(*c) for c in ring_)
high = max(scene.ground(*c) for c in ring_)+WALK
YOLK, MILK = ('Ground', 'c2a04a', 'plain'), ('Ground', 'cbc7bb', 'plain')
corner_ = max(ring_, key=lambda c: c[0]-c[1])
AMBER = ('Metal', 'f2a63a')


def leaf(at, s0, s1, y0, y1, tone__, kind):
    """Set-back leaf with real panels, slats or bars."""
    fill(ruina_fina, at, s0, s1, y0, y1, .13, ('Concrete', blend(tone__, '100c0a', .35)))
    mid_ = (s0+s1)/2
    for a_, b_ in ((s0+.03, mid_-.01), (mid_+.01, s1-.03)):
        for lo, hi in (((.05, .34), (.37, .68), (.71, .97)) if kind == 'panel' else ((.04, .48), (.52, .97)) if kind == 'vidrio' else ((.03, .97),)):
            u, v = y0+(y1-y0)*lo, y0+(y1-y0)*hi
            slab_(ruina_fina, ('Concrete', tone__), at, a_, b_, u, v, -.105, .13)
            if kind == 'panel':
                slab_(ruina_fina, ('Concrete', blend(tone__, 'ffffff', .1)), at, a_+.09, b_-.09, u+.08, v-.08, -.09, .11)
            elif kind == 'vidrio' and lo > .5:
                put(ruina_fina, ('Metal', '20282a'), at, [(a_+.07, u+.07), (b_-.07, u+.07), (b_-.07, v-.07), (a_+.07, v-.07)], .1)
            elif kind == 'persiana':
                for i in range(int((v-u-.1)/.1)):
                    slab_(ruina_fina, ('Concrete', blend(tone__, '000000', .25*(i % 2))), at, a_+.06, b_-.06, u+.06+i*.1, u+.14+i*.1, -.085, .11)


def surround(at, s0, s1, y0, y1, sill):
    w = .15
    for a_, b_, c_, d_ in ((s0-w, s0, y0, y1), (s1, s1+w, y0, y1), (s0-w, s1+w, y1, y1+w+.03)):
        slab_(ruina_fina, YOLK, at, a_, b_, c_, d_, .035)
    if sill:
        slab_(ruina_fina, ('Concrete', 'b3ada0'), at, s0-w-.04, s1+w+.04, y0-.1, y0, .09)
    else:
        slab_(ruina_fina, ('Concrete', 'a29d92'), at, s0-w, s1+w, y0-.5, y0, .12)


def wall_lantern(at, s, y):
    """Small black lantern with amber glass on a short scrolled arm."""
    f = kit.Local(ruina_fina, *at(s, 0)[:2], y, (at.look[1], -at.look[0]))
    f.box(BLACK, -.045, .045, 0, .025, -.06, .34, foot=True)
    f.bend(BLACK, [(.02, .26), (.16, .34), (.3, .3), (.32, .2)], .014, 4)
    f.bend(BLACK, [(.02, .0), (.12, .04), (.2, .16), (.22, .3)], .01, 4)
    lantern(f, 0, .32, -.2, .62, AMBER)


for i, (c, d) in enumerate(zip(ring_, ring_[1:]+ring_[:1])):
    n = dist(c, d)
    mid = ((c[0]+d[0])/2, (c[1]+d[1])/2)
    front = n > 3 and (street.distance(Point(mid)) < .6 or way.distance(Point(mid)) < .3)
    if not front:
        for y0, y1, color in ((low, high+1.05, YOLK), (high+1.05, high+6.4, MILK)):
            casa.face(color, (*d, y0), (*c, y0), (*c, y1), (*d, y1), uv=[(0, y0), (n, y0), (n, y1), (0, y1)])
        continue
    # Distances run from the white corner.
    p, q = (c, d) if dist(c, corner_) < dist(d, corner_) else (d, c)
    a = axis(p, q)
    side = 1 if not house.contains(Point(shift(mid, a, 0, .2))) else -1
    fl = lambda s: level(*shift(p, a, s, side*.2))
    to_street = abs(a[0]) > .7 and n > 8
    if to_street:
        plan_ = [(1.5, 2.55, 0, 2.55, 'panel', '4c392d'), (4.1, 5.9, 0, 2.7, 'persiana', '3c4a40'), (7.3, 8.3, 0, 2.5, 'panel', '574234')]
        over = [(1.5, 2.5, 'persiana', '4c392d'), (4.5, 5.55, 'vidrio', '574234'), (7.2, 8.2, 'persiana', '4c392d')]
    elif n > 8:
        plan_ = [(2.1, 3.1, 0, 2.5, 'panel', '4a382c'), (5.3, 6.2, .95, 2.35, 'persiana', '5a4433'), (7.9, 8.8, 0, 2.45, 'vidrio', '3f3028'), (10.6, 11.3, 1.2, 2.2, 'persiana', '5a4433')]
        over = [(2.2, 3.1, 'persiana', '4c392d'), (5.6, 6.5, 'vidrio', '574234'), (9.4, 10.3, 'persiana', '4c392d')]
    else:
        plan_, over = [(n/2-.45, n/2+.45, .9, 2.2, 'persiana', '574234')], []
    rows = [(s0, s1, fl((s0+s1)/2)+(w0 or .1), fl((s0+s1)/2)+w1, kind, tone__, bool(w0)) for s0, s1, w0, w1, kind, tone__ in plan_ if s1 < n-.2]
    rows += [(s0, s1, high+3.55, high+5.5, kind, tone__, True) for s0, s1, kind, tone__ in over if s1 < n-.2]
    at, shape = wall(casa, p, q, [(0, low), (n, low), (n, high+6.4), (0, high+6.4)], [r_[:4] for r_ in rows],
                     [(None, MILK), (box(0, low, n, high+1.05), YOLK)], .15, back=('Ground', '8d887c', 'plain'), toward=side, side=YOLK)
    for s0, s1, y0, y1, kind, tone__, sill in rows:
        leaf(at, s0, s1, y0, y1, tone__, kind)
        surround(at, s0, s1, y0, y1, sill)
    slab_(ruina_fina, ('Ground', 'b5b0a3', 'plain'), at, 0, n, high+3.0, high+3.14, .06)
    upper_ = shape.intersection(box(0, high+1.05, n, high+7))
    # Dark damp on the white corner, thin marks elsewhere.
    for s, y, h, w in ((.35, 2.9, 1.5, .16), (.62, 2.6, 1.0, .1), (.95, 2.95, .8, .09), (.2, 5.9, 2.2, .14), (n*.45, 2.9, 1.2, .09), (n*.8, 5.6, 1.3, .1), (n*.62, 2.95, .7, .07)):
        drips(ruina_fina, at, upper_, ('bcb8ac', 'aba79c'), s, high+y, h, w, -.01)
    for s, y, w, h in ((.55, 1.75, .5, .7), (.9, 1.35, .7, .35), (n*.5, 1.25, .8, .3)):
        spread(ruina_fina, ('Ground', 'b7b3a6', 'plain'), at, flake(s, high+y, w, h).intersection(upper_), -.008)
    if not to_street and n > 8:
        # The first lamp is in the photos, the second keeps the same distance further in.
        for s in (4.2, 11.9):
            if s < n-.1:
                wall_lantern(at, s, fl(s)+2.85)
cap = Polygon(ring_).buffer(.35, join_style='mitre')
ridge = high+7.5
for tri in get_parts(constrained_delaunay_triangles(cap)):
    c = tri.exterior.coords[:3]
    c = c if tri.exterior.is_ccw else c[::-1]
    casa.face(('Ground', '77635a', 'zinc'), *[(*t, high+6.4) for t in c])
rim_ = list(cap.exterior.coords)[:-1]
for c, d in zip(rim_, rim_[1:]+rim_[:1]):
    casa.face(('Ground', '77635a', 'plain'), (*c, high+6.2), (*d, high+6.2), (*d, high+6.4), (*c, high+6.4))

# Long broken concrete edge of the gravel lot.
a = (1/hypot(1, .105), .105/hypot(1, .105))
start = (-1641.3, 1857.75)
u, h1 = 0, .3
while u < 10:
    n = rng.uniform(.8, 1.9)
    h0, h1 = h1+rng.uniform(-.05, .05), min(.5, max(.2, h1+rng.uniform(-.14, .14)))
    q = shift(start, a, u+n/2, 0)
    if yard.buffer(.15).contains(Point(q)):
        k = rng.uniform(.3, .7)
        kit.Local(muebles, *q, lot_y(*q), a).prism(('Concrete', rng.choice(('a9a69a', '9f9b8f', 'b3afa2'))),
            [(-n/2, -.1), (n/2, -.1), (n/2, h1), (-n/2+n*k, (h0+h1)/2+rng.uniform(-.05, .09)), (-n/2, h0)], -.12, .12, along=False)
    u += n+rng.choice((.01, .02, .03, .22))
for _ in range(16):
    x, z = rng.uniform(-1640, -1632), rng.uniform(1855.5, 1857.8)
    if yard.contains(Point(x, z)):
        s = rng.uniform(.08, .22)
        kit.Local(muebles, x, z, lot_y(x, z), flora.heading(rng.uniform(0, tau), 0)[:2]).box(('Concrete', '9a958a'), -s, s, -s*.7, s*.7, -.02, s*.8)
# Loose slabs at the broken corner of the lot.
for u, v in ((0, 0), (.5, .2), (.95, -.1), (1.3, .25)):
    x, z = shift((-1641.6, 1858.5), a, u, v)
    if whole.contains(Point(x, z)):
        kit.Local(muebles, x, z, level(x, z), flora.heading(u*3, 0)[:2]).box(('Concrete', '7d7a72'), -.24, .24, -.17, .17, 0, .06)

# Recess beside the hotel: wheelie bins, planters, blank blue phone panel.
for i, x in enumerate((-1534.6, -1533.9, -1533.2)):
    z = 1864.1+i*.05
    if ruin_north.contains(Point(x, z)):
        f = kit.Local(muebles, x, z, lot_y(x, z), (1, .05))
        f.prism(('Metal', '1f5a3d'), [(-.28, .1), (.24, .1), (.34, .96), (-.32, .96)], -.27, .27)
        f.box(('Metal', '174a31'), -.3, .3, -.36, .4, .96, 1.05)
        f.box(BLACK, -.3, .3, -.34, -.2, 0, .18)
for x, z in ((-1534.4, 1866.0), (-1532.9, 1866.1)):
    f = kit.Local(muebles, x, z, lot_y(x, z), (1, .055))
    f.box(('Concrete', '3b3029'), -.6, .6, -.24, .24, 0, .62)
    flora.shrub(scene, weeds, x-.25, z, lot_y(x, z)+.5, .6)
    flora.shrub(scene, weeds, x+.3, z, lot_y(x, z)+.5, .5)
f = kit.Local(muebles, -1535.0, 1865.2, lot_y(-1535, 1865.2), (0, 1))
f.box(('Metal', '24508f'), -.28, .28, -.34, -.1, 1.0, 2.05, foot=True)
f.panel(('Metal', 'aab4bd'), '-v', -.345, -.2, .2, 1.15, 1.85)

class YoungPalm:
    """Part that skips the closed crown core of flora.palm, which reads as a flat disc on a small plant."""
    def __init__(self, part):
        self.part = part

    def __getattr__(self, name):
        return getattr(self.part, name)

    def face(self, color, *points, **extra):
        if 'feather' not in color:
            self.part.face(color, *points, **extra)


# Apron in front of the school: block planters, bed, garden wall and young palms.
jardin = scene.part('Arbolado', 'Near Palmas y follaje')
young = YoungPalm(jardin)
BLUEGREY = ('Concrete', '7d8587')
BLUEGREY = ('8d969b', '979fa4', '848d92', '9ca3a6')
along_ = axis((-1776.9, 1834.95), (-1760.95, 1836.3))
origin = shift((-1776.9, 1834.95), along_, 0, .12)
far_end = 15.95
garden = lambda u, v=0: shift(origin, along_, u, v)
WASHED = ('Ground', 'c9c7bf', 'plain')
# High white wall on the far side, with a grey door near the school and a return into the plot.
crest = scene.walk_y(*garden(0))+3.25
runs = [(garden(u), garden(min(far_end, u+4))) for u in (0, 4, 8, 12)]+[((-1775.95, 1829.6), garden(0))]
for u, v in runs:
    a, n = axis(u, v), dist(u, v)
    f = kit.Local(muebles, *u, 0, a)
    foot_y = min(scene.ground(*u), scene.ground(*v))
    f.box(WASHED, 0, n, -.08, .08, foot_y, crest)
    f.box(('Concrete', 'aaa79d'), -.02, n+.02, -.11, .11, crest, crest+.07, foot=True)
    # Thin coil of wire on short angled pins.
    coil, k = [], round(n*2.2)
    for i in range(k*9+1):
        t = tau*i/9
        coil.append((*shift(u, a, n*i/(k*9), .14*cos(t)), crest+.24+.14*sin(t)))
    for c, d in zip(coil, coil[1:]):
        muebles.face(GALV, c, d, (*d[:2], d[2]+.008), (*c[:2], c[2]+.008))
    for i in range(int(n/2)+1):
        c = shift(u, a, min(n, i*2+.3))
        muebles.tube(GALV, [(*c, crest), (*c, crest+.44)], .012, 3)
f = kit.Local(muebles, *garden(13.2, .085), scene.walk_y(*garden(13.2, .3)), along_)
f.box(('Concrete', 'a9a69c'), -.56, .56, 0, .05, -.1, 2.12)
f.box(('Metal', '8f979b'), -.46, .46, .05, .075, .02, 2.02)
f.box(('Metal', '4a4d4e'), .32, .36, .075, .12, .95, 1.1)
for s, h in ((2.1, 1.6), (5.4, 1.1), (8.8, 1.9), (11.3, 1.2), (14.9, 1.5)):
    c = garden(s, .086)
    f = kit.Local(muebles, *c, 0, along_)
    f.panel(('Ground', 'b2afa4', 'plain'), '+v', 0, -.05, .05, crest-h, crest-.01)
# Low blue-grey bed wall before it, with a planted strip between.
bed_end, soil = 12.2, 0
for u in [i*3.05 for i in range(4)]:
    c, d = garden(u, 1.02), garden(u+3.05, 1.02)
    h = min(scene.walk_y(*c), scene.walk_y(*d))
    f = kit.Local(muebles, *c, h, along_)
    tone__ = ('Concrete', rng.choice(BLUEGREY))
    f.box(tone__, 0, 3.05, -.09, .09, -.15, .62)
    f.box(('Concrete', 'a3aaad'), 0, 3.05, -.12, .12, .62, .68, foot=True)
    top_ = h+.58
    jardin.face(DIRT, (*garden(u, .05), top_), (*garden(u+3.05, .05), top_), (*garden(u+3.05, .96), top_), (*garden(u, .96), top_))
    for i, s in enumerate((.45, 1.45, 2.5)):
        c = garden(u+s, .5+rng.uniform(-.1, .12))
        if (i+round(u)) % 3 == 1:
            flora.heliconia(scene, jardin, *c, top_, rng.uniform(1.2, 1.7))
        else:
            flora.palm(scene, young, young, *c, top_, rng.uniform(.7, 1.5), 15, 1.25)
        if i != 1:
            flora.shrub(scene, jardin, *garden(u+s+.5, .62), top_-.05, rng.uniform(.45, .7))
for u in (0, bed_end):
    c = garden(u, .55)
    kit.Local(muebles, *c, scene.walk_y(*c), along_).box(('Concrete', BLUEGREY[0]), -.09, .09, -.5, .5, -.2, .66)
# Separate planters of rough painted blocks near the kerb, with paver walk left behind them.
for x, w, plant in ((-1774.9, .5, 'mata'), (-1771.7, .82, 'mata'), (-1768.4, .46, 'palma'), (-1764.95, .74, 'papaya'), (-1760.9, .42, 'palma')):
    q, _ = kerbspot(x, 1839.4+(x+1776)*.09, .72)
    a = along_
    h = min(scene.walk_y(*shift(q, a, u)) for u in (-w, w))
    f = kit.Local(muebles, *q, h, a)
    for k in range(4):
        cuts_ = [-w]+[u+(.11 if k % 2 else -.11)+rng.uniform(-.03, .03) for u in [-w+2*w*i/max(2, round(w*4.4)) for i in range(1, max(2, round(w*4.4)))]]+[w]
        for u, v in zip(cuts_, cuts_[1:]):
            d, e = rng.uniform(0, .03), rng.uniform(0, .03)
            f.box(('Concrete', rng.choice(BLUEGREY)), u+.006-d*(u == -w), v-.006+d*(v == w), -.4-d, .4+e, k*.19-.06*(k == 0), k*.19+.182)
    f.flat(('Concrete', '4a3b2c'), [(-w+.1, -.3), (w-.1, -.3), (w-.1, .3), (-w+.1, .3)], .775)
    if plant == 'palma':
        flora.palm(scene, young, young, *q, h+.72, .55, 12, .8)
    else:
        for u in (-w*.55, 0, w*.55) if w > .6 else (-.15, .2):
            flora.shrub(scene, jardin, *shift(q, a, u, rng.uniform(-.1, .1)), h+.68, rng.uniform(.5, .72))
    if plant == 'papaya':
        flora.palm(scene, young, young, *shift(q, a, .3, -.1), h+.7, 1.3, 9, .8)
# Blue box with a white head, blank on every side.
q, _ = kerbspot(-1766.75, 1840.2, .85)
f = kit.Local(muebles, *q, scene.walk_y(*q), along_)
f.box(('Metal', '2d6cab'), -.62, .62, -.38, .38, .06, .72)
f.box(('Metal', 'e3e5e2'), -.63, .63, -.39, .39, .72, 1.0)
f.box(('Metal', 'd3d6d4'), -.68, .68, -.44, .44, 1.0, 1.06, foot=True)
f.box(DARK, -.55, .55, -.32, .32, -.05, .06)
f.panel(('Metal', 'e3e5e2'), '+v', .385, -.3, .1, .22, .6)
for u in (-.2, .2):
    f.panel(('Metal', '9aa4aa'), '+v', .395, u-.01, u+.01, .74, .98)

# Access ramp to a side door of the museum, with its dark rail, a landing at the top and two steps down. Width inferred.
a = axis((-1596.97, 1985.4), (-1602.38, 2040.6))
foot = (-1596.97, 1985.4)
RAMP, SIDE = ('Ground', '97948b', 'broom'), ('Ground', '85827a', 'plain')
inner_, outer_ = -.05, -.89
deck_y = lambda u: scene.walk_y(*shift(foot, a, u, -.5))
summit = deck_y(24.6)+.5
stations = [(22.3, 22.9, None, .34), (22.9, 23.5, None, .67), (23.5, 24.6, None, 1)]
stations += [(24.6+i*1.25, 24.6+(i+1)*1.25, True, 0) for i in range(8)]


def ramp_y(u):
    """Straight slope from the landing to the walk."""
    t = (u-24.6)/10
    return summit*(1-t)+(deck_y(34.6)+.02)*t


rail_ = []
for u, v, slope, share in stations:
    h0, h1 = (ramp_y(u), ramp_y(v)) if slope else [deck_y(u)+(summit-deck_y(u))*share]*2
    c = [shift(foot, a, *t) for t in ((u, inner_), (v, inner_), (v, outer_), (u, outer_))]
    lo = [scene.walk_y(*t)-.06 for t in c]
    hi = [h0, h1, h1, h0]
    muebles.face(RAMP, *[(*t, h) for t, h in zip(c, hi)][::-1])
    for i, j in ((2, 3), (0, 1), (3, 0), (1, 2)):
        if slope and (i, j) in ((3, 0), (1, 2)):
            continue
        muebles.face(SIDE, (*c[i], lo[i]), (*c[j], lo[j]), (*c[j], hi[j]), (*c[i], hi[i]))
    if u > 23:
        rail_.append((shift(foot, a, u, outer_+.06), h0))
rail_.append((shift(foot, a, 34.6, outer_+.06), ramp_y(34.6)))
for c, h in rail_:
    muebles.tube(BLACK, [(*c, h-.02), (*c, h+.94)], .018, 4)
for (c, h), (d, k) in zip(rail_, rail_[1:]):
    for w in (.5, .92):
        muebles.tube(BLACK, [(*c, h+w), (*d, k+w)], .016, 4)

# Camera pole at the cathedral corner, two white bowls by the town hall, potted palms of the cafés.
q, a = kerbspot(-1651, 1903.2, .6)
f = kit.Local(faroles, *q, level(*q), a)
f.lathe([('Concrete', 'd5d3cb'), ('Concrete', 'a9a69d')], [(.2, 0), (.19, 1.1), (.11, 8.6)], 8)
f.box(('Metal', 'd7d8d4'), -.2, .2, .1, .4, 4.9, 5.7, foot=True)
f.box(GALV, -.05, .05, -.5, .5, 8.1, 8.2, foot=True)
for v in (-.5, .5):
    f.lathe(('Metal', 'd7d8d4'), [(.12, 7.8), (.13, 8.0), (.05, 8.1)], 7, 0, v)
for x, z in ((-1644.2, 1979.5), (-1637.6, 1980.1)):
    q, a = kerbspot(x, z, .75)
    f = kit.Local(muebles, *q, level(*q), a)
    f.lathe(('Concrete', 'c9c6bc'), [(.2, 0), (.16, .12), (.3, .2), (.52, .5), (.55, .56), (.47, .56)], 12, cap=False)
    f.face(('Concrete', '4a3b2c'), *f.ring(.48, .52, 12))
    flora.shrub(scene, jardin, *q, level(*q)+.48, .75)
for x, z in ((-1624.2, 1895.4), (-1627.6, 1895.1), (-1634.2, 1894.5)):
    q, a = kerbspot(x, z, .95)
    f = kit.Local(muebles, *q, level(*q), a)
    f.lathe(('Concrete', 'a2583f'), [(.15, 0), (.23, .36), (.26, .37), (.26, .43), (.2, .43)], 10, cap=False)
    flora.palm(scene, young, young, *q, level(*q)+.36, .75, 9, .8)

# Strings of lamps over the west end of Avenida B -------------------------------------------
luces = scene.part('Mobiliario', 'Near Guirnaldas de luces')


def walls_at(x):
    hit = [g for g in get_parts(street.intersection(LineString([(x, 1838), (x, 1872)]))) if g.length > 2]
    g = min(hit, key=lambda g: abs(g.length-4))
    return sorted((c[1] for c in g.coords))


zig = [(-1724.5+i*4.6, i % 2) for i in range(9)]
ends = []
for x, side in zig:
    z = walls_at(x)[side]
    ends.append((x, z+(.06 if not side else -.06), scene.ground(x, z)+5.3))
for p, q in zip(ends, ends[1:]):
    kit.wires(luces, [p, q], .35, .008)
    for i in range(1, 8):
        t = i/8
        x, z, y = (p[k]+(q[k]-p[k])*t for k in range(3))
        y -= .35*4*t*(1-t)
        kit.Local(luces, x, z, y-.1, (1, 0)).lathe(('Metal', 'f0dfae'), [(.018, 0), (.032, .04), (.012, .09)], 4, cap=False)

# The two mapped trees grow behind the roofless front.
for i, ref in enumerate(('n7951635157', 'n7951635158')):
    (x, z), = scene.data[ref]['points']
    near, core = scene.part('Arbolado', f'Near Copa {i+1}'), scene.part('Arbolado', f'Mid Árbol {i+1}')
    flora.broad_tree(scene, near, core, x, z, scene.ground(x, z)+.3, (9.5, 8.2)[i], (4.2, 3.7)[i])
for x, z, size in ((-1764, 1853.2, 1.8), (-1772.5, 1851.9, 1.5), (-1776.5, 1851.4, 2.1), (-1759, 1853.2, 1.3), (-1560, 1863.2, 1.8), (-1551, 1863.6, 2.2),
                   (-1543, 1864.1, 1.7), (-1632.6, 1855.5, 1.6), (-1631.9, 1857.2, 1.0)):
    flora.shrub(scene, weeds, x, z, lot_y(x, z), size)

if __name__ == '__main__':
    scene.build('Streets round Plaza Mayor in Casco Antiguo. Paving, kerbs, covers, tram rails, lanterns, bollards and two '
                'unmapped roofless fronts follow open street photos. Widths, heights and hidden stretches are estimates.', 190000, 9000, 18)
