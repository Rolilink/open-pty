# SPDX-License-Identifier: MIT
"""Offline acceptance checks for the Z4 tile. Run this file with Python -B."""

import unittest
from math import hypot

from shapely import Point, STRtree

import centenario_riberas as banks


class CentenarioRiberasTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if any(path.exists() for path in banks.PAUSE):
            raise SystemExit('Paused')
        cls.inputs = banks.load_inputs()
        cls.rows = banks.read(banks.TARGET)
        cls.points = [Point(x, z) for x, z, _, _ in cls.rows]

    def test_rebuilt_bytes_and_coverage(self):
        rows, stats = banks.generate(self.inputs)
        self.assertEqual(banks.TARGET.read_text(), banks.render_json(rows))
        self.assertGreater(stats['west'], 0)
        self.assertGreater(stats['east'], 0)
        self.assertGreater(stats['OSM'], 0)
        self.assertGreater(stats['class 10 only'], 0)
        self.assertEqual(stats['OSM'] + stats['class 10 only'], len(rows))

    def test_tile_format_frame_and_terrain(self):
        frame, _, _, land, woods, canopy, *_ = self.inputs
        ground = banks.terrain()
        self.assertTrue(0 < len(self.rows) <= banks.MAX_TREES)
        self.assertEqual(len(set(self.points)), len(self.rows))
        self.assertGreater(len({r for _, _, r, _ in self.rows}), 10)
        self.assertGreater(len({h for _, _, _, h in self.rows}), 20)
        for (x, z, r, h), point in zip(self.rows, self.points):
            self.assertTrue(all(type(v) is int for v in (x, z, r, h)))
            self.assertTrue(-13999 <= x <= -12001 and -7999 <= z <= -6001)
            self.assertTrue(0 < r <= 10 * banks.MAX_RADIUS and h > 0)
            self.assertTrue(frame.contains(point) and land.contains(point))
            self.assertGreaterEqual(frame.boundary.distance(point), r/10)
            self.assertTrue(canopy.covers(point) or any(g.covers(point) for g in woods.values()))
            for dx, dz in ((0, 0), (r/10, 0), (-r/10, 0), (0, r/10), (0, -r/10)):
                self.assertGreater(ground(x + dx, z + dz), banks.WATER_FLOOR)

    def test_clearances_and_neighbours(self):
        masks = self.inputs[-1]
        for ref in ('released routes', 'water and shore', 'old wood groups',
                    'released buildings', 'w147612784', 'w147612785', 'w974370432',
                    'power w1558626317', 'power w192747097'):
            self.assertTrue(masks.get(ref), ref)
        geoms = [g for parts in masks.values() for g in parts]
        objects = STRtree(geoms)
        stems = STRtree(self.points)
        for i, (point, (x, z, r, _)) in enumerate(zip(self.points, self.rows)):
            self.assertEqual(objects.query(point, predicate='intersects').size, 0, (x, z))
            for j in stems.query(point, predicate='dwithin', distance=9):
                if j > i:
                    u, v, s, _ = self.rows[j]
                    self.assertGreaterEqual(hypot(x-u, z-v), .075 * (r+s))


if __name__ == '__main__':
    unittest.main()
