"""Offline coverage tests. These use synthetic vector tiles, never an access token."""
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mapbox_vector_tile import encode

import mapillary_refs as refs


def tile(x, y, records, layer="image"):
    features = []
    for idx, (lat, lon, image, seq) in enumerate(records):
        u, v = refs.tile_xy(lon, lat)
        coords = [round((u - x) * 4096), round((v - y) * 4096)]
        features.append({
            "id": idx + 1,
            "geometry": {"type": "Point", "coordinates": coords},
            "properties": {"id": int(image), "sequence_id": seq,
                           "captured_at": 1596645153944, "is_pano": False},
        })
    return encode({"name": layer, "features": features}, default_options={"y_coord_down": True})


class Coverage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = patch.object(refs, "ROOT", Path(tmp.name))
        root.start()
        self.addCleanup(root.stop)
        _, _, self.lat, self.lon = refs.CONTROL

    def test_known_point_and_tile_orientation(self):
        u, v = refs.tile_xy(self.lon, self.lat)
        self.assertEqual((math.floor(u), math.floor(v)), (4572, 7782))
        lon, lat = refs.point(u, v)
        self.assertAlmostEqual(self.lat, lat)
        self.assertAlmostEqual(self.lon, lon)
        records = [(self.lat, self.lon, refs.KNOWN_IMAGE, "abc")]
        result = refs.sample([refs.CONTROL], 50, 1, lambda x, y: tile(x, y, records))["control"]
        self.assertTrue(result["known_image_found"])
        self.assertIs(result["subject_verified"], False)
        self.assertIs(result["examples"][0]["subject_verified"], False)
        example = result["examples"][0]
        self.assertLess(example["distance_m"], 0.6)
        self.assertEqual(example["captured"], "2020-08-05")
        self.assertTrue(example["url"].endswith("pKey=" + refs.KNOWN_IMAGE))
        self.assertEqual(result["status"], "observed")

    def test_duplicates_and_distinct_sequences(self):
        records = [
            (self.lat + 0.00016, self.lon, 700, "a"),
            (self.lat + 0.00004, self.lon, 701, "a"),
            (self.lat + 0.00001, self.lon, 701, "a"),
            (self.lat - 0.00020, self.lon, 702, "b"),
            (self.lat + 0.00040, self.lon + 0.00040, 703, "c"),
        ]
        get = lambda x, y: tile(x, y, records)
        result = refs.sample([refs.CONTROL], 50, 3, get)["control"]
        self.assertEqual((result["image_ids"], result["sequences"]), (3, 2))
        self.assertEqual([i["id"] for i in result["examples"]], ["701", "702"])
        self.assertFalse(result["known_image_found"])
        self.assertLess(result["examples"][0]["distance_m"], 2)
        square = refs.sample([refs.CONTROL], 50, 0, get, refs.bounds(self.lon, self.lat, 50))
        self.assertEqual(square["control"]["image_ids"], 4)
        self.assertEqual(square["control"]["examples"], [])

    def test_crossing_seam_and_overlapping_samples(self):
        lon, lat = refs.point(4573, 7782.5)
        targets = [("a", "West", lat, lon - 0.00002), ("b", "East", lat, lon + 0.00002)]
        calls = []

        def get(x, y):
            calls.append((x, y))
            dx = -0.0001 if x == 4572 else 0.0001
            return tile(x, y, [(lat, lon, 400, "a"), (lat, lon + dx, x, "b")])

        results = refs.sample(targets, 50, 1, get)
        self.assertEqual(calls, [(4572, 7782), (4573, 7782)])
        for data in results.values():
            self.assertEqual(data["image_ids"], 3)
            self.assertEqual(data["sequences"], 2)
            self.assertEqual(len(data["examples"]), 1)

    def test_empty_and_missing_are_not_absence(self):
        def empty(x, y):
            return tile(x, y, [(self.lat + 0.001, self.lon, 42, "far")])

        data = refs.sample([refs.CONTROL], 10, 1, empty)["control"]
        self.assertEqual(data["status"], "inconclusive")
        self.assertIs(data["subject_verified"], False)
        for get in (lambda x, y: tile(x, y, [], "water"), lambda x, y: b"broken"):
            data = refs.sample([refs.CONTROL], 10, 1, get)["control"]
            self.assertEqual(data["status"], "incomplete")
            self.assertTrue(data["errors"])

    def test_no_query_in_errors_and_stop_on_denial(self):
        def fail(x, y):
            raise ValueError("url?access_token=DO_NOT_LOG")

        data = refs.sample([refs.CONTROL], 50, 1, fail)["control"]
        self.assertNotIn("DO_NOT_LOG", json.dumps(data))
        self.assertEqual(data["status"], "incomplete")
        for code in [401, 403, 429]:
            def denied(x, y):
                raise ValueError(f"HTTP {code}")
            with self.assertRaisesRegex(SystemExit, f"HTTP {code}"):
                refs.sample([refs.CONTROL], 50, 1, denied)

    def test_geographic_limits_and_pause(self):
        with self.assertRaises(ValueError):
            refs.tiles([self.lat, self.lon, self.lat + 0.001, self.lon + 0.001])
        with self.assertRaises(ValueError):
            refs.tiles([-79.6, 8.9, -79.1, 9.2])
        with self.assertRaises(ValueError):
            refs.sample([refs.CONTROL] * 2, 50, 1, lambda x, y: b"")
        (refs.ROOT / ".cache").mkdir()
        (refs.ROOT / ".cache/PAUSE").touch()
        with self.assertRaisesRegex(SystemExit, "Paused"):
            refs.sample([refs.CONTROL], 50, 1, lambda x, y: self.fail("unexpected request"))

    def test_optional_timestamp(self):
        for bad in (None, "", float("nan"), 10**30):
            self.assertIsNone(refs.captured_date(bad))


if __name__ == "__main__":
    unittest.main()
