"""Directional Mapillary search, isolated from live credentials and requests."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mapbox_vector_tile import encode

import mapillary_refs as refs


class FacadeViews(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "models").mkdir()
        self.addCleanup(patch.stopall)
        patch.object(refs, "ROOT", root).start()
        _, _, self.lat, self.lon = refs.CONTROL
        self.a = ("one", "Bank A", self.lat, self.lon)
        self.b = ("two", "Bank B", self.lat, self.lon + 0.00003)
        (root / "models/native.json").write_text(json.dumps([
            dict(zip(("id", "name", "lat", "lon"), a)) for a in [self.a, self.b]
        ]))
        self.calls = []

    def coverage(self, x, y):
        self.calls.append((x, y))
        features = []
        # Closest frame faces away. The next looks north at both anchors.
        # A second sequence has a panorama with no heading.
        for i, (south, heading, sequence) in enumerate([
                (0.00014, 180, "a"), (0.00020, 0, "a"), (0.00029, None, "b")]):
            u, v = refs.tile_xy(self.lon, self.lat - south)
            coords = [round((u - x) * 4096), round((v - y) * 4096)]
            props = {"id": 100 + i, "sequence_id": sequence, "is_pano": heading is None}
            if heading is not None:
                props["compass_angle"] = heading
            features.append({"id": i + 1, "properties": props,
                             "geometry": {"type": "Point", "coordinates": coords}})
        return encode({"name": "image", "features": features}, default_options={"y_coord_down": True})

    def test_nearby_and_directional_lists_are_independent(self):
        anchors = refs.site_anchors(["two", "one"])
        self.assertEqual(anchors, [self.b, self.a])
        results = refs.sample(anchors, 50, 2, self.coverage, facing=True)
        self.assertEqual(len(self.calls), 1)
        for row in results.values():
            self.assertEqual(row["image_ids"], 3)
            self.assertEqual(row["examples"][0]["id"], "100")
            self.assertEqual(row["candidate_images"], 2)
            self.assertEqual(row["candidate_sequences"], 2)
            self.assertEqual({x["id"] for x in row["candidates"]}, {"101", "102"})
            self.assertTrue(all(x["subject_verified"] is False for x in row["candidates"]))
            self.assertIs(row["subject_verified"], False)
            self.assertNotIn("sequence_id", json.dumps(row))

    def test_zero_examples_and_existing_output(self):
        counts = refs.sample([self.a], 50, 0, self.coverage, facing=True)["one"]
        self.assertEqual((counts["candidate_images"], counts["candidates"]), (2, []))
        old = refs.sample([self.a], 50, 2, self.coverage)["one"]
        self.assertNotIn("candidates", old)
        self.assertNotIn("candidate_images", old)
        self.assertEqual([p["id"] for p in old["examples"]], ["100", "102"])

    def test_no_candidates_does_not_change_coverage_status(self):
        result = refs.sample([self.a], 18, 2, self.coverage, facing=True)["one"]
        self.assertEqual(result["status"], "observed")
        self.assertEqual((result["candidate_images"], result["candidates"]), (0, []))
        broken = refs.sample([self.a], 50, 2, lambda x, y: b"broken", facing=True)["one"]
        self.assertEqual(broken["status"], "incomplete")
        self.assertTrue(broken["errors"])
        self.assertEqual(broken["candidates"], [])

    def test_invalid_registry_and_heading_values(self):
        p = refs.ROOT / "models/native.json"
        p.unlink()
        with self.assertRaisesRegex(ValueError, "Missing or invalid"):
            refs.site_anchors(["one"])
        for data in ("?", "[{}]", "null", '[{"id":"one","name":"Test","lat":"north","lon":0}]'):
            p.write_text(data)
            with self.assertRaisesRegex(ValueError, "Missing or invalid"):
                refs.site_anchors(["one"])
        for heading, expected in [(float("nan"), None), (float("inf"), None), (360, 0)]:
            props = {"compass_angle": heading, "sequence_id": "a"}
            sample = refs.summarize({"1": (20, props)}, 1)
            json.dumps(sample, allow_nan=False)
            self.assertEqual(sample["examples"][0]["heading_deg"], expected)
            subset = refs.candidates({"1": (20, props, 0, -0.00018)}, (0, 0), 1)
            self.assertEqual(subset["candidate_images"], int(expected == 0))

    def test_invalid_sites_and_mixed_modes_stop_before_auth(self):
        with patch.object(refs, "mapillary_token", side_effect=AssertionError("Unexpected auth")):
            for args in (["--sites", "one", "one"], ["--sites", "ghost"],
                         ["--sites"] + list(map(str, range(13))),
                         ["--facing", "--control"], ["--facing", "--packages"],
                         ["--sites", "one", "--radius", "10"],
                         ["--near", "8.9", "-79.5", "--facing", "--radius", "11"],
                         ["--bbox", "-79.55", "8.9", "-79.54", "8.91", "--facing"]):
                with self.subTest(args=args), patch.object(sys, "argv", ["refs", *args]):
                    with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                        refs.main()
        with self.assertRaises(ValueError):
            refs.sample([self.a], 50, 2, self.coverage, [-79.55, 8.9, -79.54, 8.91], facing=True)
        self.assertFalse(self.calls)


if __name__ == "__main__":
    unittest.main()
