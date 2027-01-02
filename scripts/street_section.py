# SPDX-License-Identifier: GPL-3.0-or-later
"""Street cross-sections shared by the centre's street scenes.

Lanes, kerbs, sidewalks, medians and rows of furniture are laid along mapped
centre lines. Offsets are metres from the line, positive to its left in map
coordinates (east, south). Widths and spacing are estimates from street photos.
"""
from math import dist

from shapely import LineString, Point, Polygon, STRtree, union_all

from street_kit import Frame, axis, polygons, shift

KERB = ('Ground', 'c4beb0', 'plain')
YELLOW = ('Ground', 'd0a437', 'plain')
WHITE = ('Ground', 'e6e3d8', 'plain')


def beside(line, d):
    """One line parallel to a street. Keeps the longest piece when a tight bend splits it."""
    side = line.offset_curve(d, join_style='mitre', mitre_limit=2) if d else line
    return max(side.geoms, key=lambda g: g.length) if hasattr(side, 'geoms') and len(side.geoms) else side


def strip(line, a, b):
    """Polygon between two offsets of a line."""
    sides = [beside(line, d) for d in (a, b)]
    return Polygon([*sides[0].coords, *reversed(sides[1].coords)]).buffer(0)


def across(line, s, a, b, width):
    """Rectangle across a street at distance s, between offsets a and b."""
    frame = Frame(line)
    p, d = frame.at(s)
    return Polygon([shift(p, d, i*width/2, v) for i, v in ((-1, a), (1, a), (1, b), (-1, b))])


def kerb(scene, part, shape, keep=None, width=.15, color=KERB, skirt=None, lift=0):
    """Kerb stones inside the edge of a raised area, with their face to the road.

    keep limits the kerb to edges inside a geometry, e.g. near the road.
    Returns the raised area left inside the kerb.
    """
    low = skirt or (lambda x, z: scene.road_y(x, z)-.03)
    high = (lambda x, z: scene.walk_y(x, z)+lift) if lift else scene.walk_y
    for poly in polygons(shape):
        inner = poly.buffer(-width, join_style='mitre')
        ring = poly.difference(inner)
        edge = poly.boundary
        if keep is not None:
            ring, edge = ring.intersection(keep), edge.intersection(keep)
        scene.sheet(part, color, ring, high, fine=scene.detail)
        scene.riser(part, color, edge, low, high)
    inner = shape.buffer(-width, join_style='mitre')
    return inner if keep is None else shape.difference(shape.difference(inner).intersection(keep))


class Row:
    """Evenly spaced places along an offset line that avoid obstacles."""
    def __init__(self, scene, line, offset):
        self.scene = scene
        self.curve = beside(line, offset)
        # offset_curve keeps the direction of the source line in GEOS 3.11+.
        self.frame = Frame(self.curve)

    def places(self, step, start=0, stop=None, clear=None, radius=.3, jitter=0, chance=1):
        stop = self.frame.length if stop is None else min(stop, self.frame.length)
        s = start+step/2
        while s < stop:
            u = s+self.scene.rng.uniform(-jitter, jitter)
            (x, z), a = self.frame.at(min(stop, max(start, u)))
            lucky = self.scene.rng.random() < chance
            if lucky and (clear is None or not clear.hits(x, z, radius)):
                yield x, z, a
            s += step


class Clear:
    """Occupied places. Add items as they are set to keep them apart."""
    def __init__(self, *shapes):
        self.shapes = [g for s in shapes for g in (polygons(s) if hasattr(s, 'geom_type') else s)]
        self.tree, self.spots = STRtree(self.shapes), []

    def hits(self, x, z, r):
        p = Point(x, z)
        return any(dist((x, z), (u, v)) < r+q for u, v, q in self.spots) or \
            bool(len(self.tree.query(p, 'dwithin', r)))

    def add(self, x, z, r):
        self.spots.append((x, z, r))

    def take(self, x, z, r):
        """Reserve a place if it is free."""
        if self.hits(x, z, r):
            return False
        self.add(x, z, r)
        return True


def tree_pit(scene, part, x, z, a, size=1.2, edge=KERB, fill=('Ground', '6a5238', 'soil')):
    """Square opening in the sidewalk. Returns its polygon so the paving can skip it."""
    ring = Polygon([shift((x, z), a, i*size/2, j*size/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    inner = ring.buffer(-.1, join_style='mitre')
    scene.sheet(part, edge, ring.difference(inner), scene.walk_y, offset=.02)
    scene.sheet(part, fill, inner, scene.walk_y, offset=-.035)
    scene.riser(part, edge, inner.exterior, lambda u, v: scene.walk_y(u, v)-.04, lambda u, v: scene.walk_y(u, v)+.02)
    return ring


def dashes(scene, part, line, offset, start, stop, color=WHITE, width=.11, dash=2, gap=3):
    """Painted lane line. gap=0 makes it continuous."""
    frame, s = Frame(line), start
    while s < stop-.2:
        e = min(stop, s+dash)
        (p, _), (q, _) = frame.at(s, offset), frame.at(e, offset)
        scene.sheet(part, color, LineString([p, q]).buffer(width/2, cap_style='flat'), scene.road_y, offset=.012)
        s = e+gap


def arrow(scene, part, p, a, color=WHITE, size=3.2):
    """Straight-ahead lane arrow."""
    pts = [(0, -.07), (size*.55, -.07), (size*.55, -.32), (size, 0), (size*.55, .32), (size*.55, .07), (0, .07)]
    scene.sheet(part, color, Polygon([shift(p, a, u, v) for u, v in pts]), scene.road_y, offset=.012)


def merge(*shapes):
    return union_all([s for s in shapes if s is not None and not s.is_empty])


__all__ = ['KERB', 'YELLOW', 'WHITE', 'strip', 'across', 'kerb', 'Row', 'Clear', 'tree_pit',
           'dashes', 'arrow', 'merge', 'axis']
