"""Offline tests for the coordinator. No real token, agent or network access."""
# SPDX-License-Identifier: CC0-1.0
import argparse
import io
import json
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

import mapillary_refs as refs
from test_mapillary_refs import tile
import map_harness as h


class Harness(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.cache = self.root / ".cache"
        self.cache.mkdir()
        self.lat, self.lon = refs.CONTROL[2:]
        self.anchors = [refs.CONTROL]
        self.token = "MLY" + "|12|mock_private"
        for p in [patch.object(h, "ROOT", self.root), patch.object(refs, "ROOT", self.root),
                  patch.dict(os.environ, {"MAPILLARY_ACCESS_TOKEN": self.token,
                                          "OPEN_PTY_PAUSE": str(self.root / "stop")})]:
            p.start()
            self.addCleanup(p.stop)

        def fake(x, y, token):
            return tile(x, y, [(self.lat, self.lon, "123", "a"),
                               (self.lat, self.lon + 0.0001, refs.KNOWN_IMAGE, "a")])

        p = patch.object(refs, "fetch", side_effect=fake)
        self.fetch = p.start()
        self.addCleanup(p.stop)

    def test_image_lookup_survives_graph_400_without_substituting_nearest(self):
        body = {"error": {"code": 100, "error_subcode": 33, "message": self.token}}
        failure = urllib.error.HTTPError(self.token, 400, self.token, {}, io.BytesIO(json.dumps(body).encode()))
        with patch("urllib.request.build_opener") as client:
            request = client.return_value.open
            request.side_effect = failure
            rows, stats = h.coverage(self.anchors, 50, refs.KNOWN_IMAGE, probe=True)
            self.assertEqual(request.call_count, 1)
            self.assertEqual(stats["graph"], {"http": 400, "code": 100, "subcode": 33})
            self.assertNotIn(self.token, request.call_args.args[0].full_url)
            self.assertEqual(rows["control"]["match"]["id"], refs.KNOWN_IMAGE)
            self.assertFalse(rows["control"]["subject_verified"])
            self.assertNotIn(self.token, json.dumps([rows, stats]))
            self.assertEqual(h.coverage(self.anchors, 50, refs.KNOWN_IMAGE)[0], rows)
            self.assertEqual(request.call_count, 1)
        for file in self.cache.rglob("*"):
            if file.is_file():
                self.assertNotIn(self.token.encode(), file.read_bytes())

    def test_batch_deduplicates_and_reuses_only_current_positive_results(self):
        a = [("a", "Site A", self.lat, self.lon), ("b", "Site B", self.lat, self.lon)]
        cold, stats = h.coverage(a, 50)
        self.assertEqual(stats["requests"], 1)
        warm, stats = h.coverage(a[::-1], 50)
        self.assertEqual(stats["requests"], 0)
        self.assertEqual(warm, cold)
        self.assertEqual(h.coverage(a, 51)[1]["requests"], 1)
        self.assertEqual(h.coverage(a, 50, refresh=True)[1]["requests"], 1)
        with patch("map_harness.time.time", return_value=4_000_000_000):
            self.assertEqual(h.coverage(a, 50)[1]["requests"], 1)
        self.assertEqual(self.fetch.call_count, 4)

    def test_unknown_or_failed_coverage_never_cached_as_success(self):
        for _ in range(2):
            rows, stats = h.coverage(self.anchors, 50, "345")
            self.assertIsNone(rows["control"]["match"])
            self.assertEqual(stats["requests"], 1)
        self.fetch.side_effect = ValueError(self.token)
        for _ in range(2):
            rows, stats = h.coverage(self.anchors, 50)
            self.assertEqual(rows["control"]["status"], "incomplete")
            self.assertNotIn(self.token, json.dumps(rows))
            self.assertEqual(stats["requests"], 1)

    def test_pause_even_on_cache_hit_and_on_broken_symlink(self):
        h.coverage(self.anchors, 50)
        (self.root / "stop").symlink_to(self.root / "absent")
        with self.assertRaises(SystemExit):
            h.coverage(self.anchors, 50)
        self.assertEqual(self.fetch.call_count, 1)

    def test_auth_and_rate_errors_stop(self):
        for code in (401, 403, 429):
            self.fetch.side_effect = ValueError(f"HTTP {code}")
            with self.assertRaises(SystemExit):
                h.coverage(self.anchors, 50)

    def test_positive_graph_diagnostic_is_not_proof_of_a_subject(self):
        with patch("urllib.request.build_opener") as client:
            response = client.return_value.open.return_value.__enter__.return_value
            response.status = 200
            response.read.return_value = json.dumps({"id": refs.KNOWN_IMAGE}).encode()
            rows, stats = h.coverage(self.anchors, 50, refs.KNOWN_IMAGE, probe=True)
            self.assertTrue(stats["graph"]["matched"])
            self.assertFalse(rows["control"]["subject_verified"])
            self.assertNotIn("graph", h.coverage(self.anchors, 50, refs.KNOWN_IMAGE)[1])

    def test_invalid_requests_do_not_touch_network(self):
        with patch("urllib.request.build_opener") as client:
            for anchors, image in ((self.anchors, "../me"), ([("a", "A", 0, 0)], "1")):
                with self.assertRaises(ValueError):
                    h.coverage(anchors, 50, image, probe=True)
            client.assert_not_called()
            self.fetch.assert_not_called()

    def test_site_brief_reuses_block_and_preserves_unmatched_on_full_brief(self):
        models = self.root / "models"
        (models / "skyline").mkdir(parents=True)
        sites = [{"id": name, "name": name, "replaces": [key], "heightBasis": "estimate",
                  "heightM": 15, "groundM": 2, "lat": self.lat, "lon": self.lon}
                 for name, key in (("church", "w1"), ("shop", "w2"))]
        (models / "native.json").write_text(json.dumps(sites))
        r = models / "skyline/park-audit.json"
        r.write_text(json.dumps({"buildings": [{"outline": "w1"}, {"way": "w2"}, {"way": "w3"}]}))
        args = argparse.Namespace(block="park", coverage=False, only=None, image=None, probe=False,
                                  control=False, near=None, refresh=False, radius=50)
        self.assertEqual(h.brief(args)["unmatched_osm"], ["w3"])
        self.fetch.assert_not_called()
        args.coverage = True
        self.assertEqual(len(h.brief(args)["targets"]), 2)
        args.only = "shop"
        result = h.brief(args)
        self.assertEqual([s["id"] for s in result["targets"]], ["shop"])
        self.assertEqual(list(result["coverage"]), ["shop"])
        self.assertEqual(result["tiles"]["requests"], 0)
        args.only = "other"
        with self.assertRaises(ValueError):
            h.brief(args)
        self.assertEqual(self.fetch.call_count, 1)

    def test_corrupt_cache_is_ignored_and_symlink_refused(self):
        cache = self.cache / "map-screen.json"
        cache.write_text("{")
        self.assertEqual(h.coverage(self.anchors, 50)[1]["requests"], 1)
        cache.unlink()
        cache.symlink_to(self.root / "absent")
        with self.assertRaises(ValueError):
            h.coverage(self.anchors, 50)
        self.assertFalse((self.root / "absent").exists())

    def test_quick_failure_stops_before_next_command(self):
        with patch("map_harness.subprocess.run") as run, patch("map_harness.sys.stdout", io.StringIO()):
            run.return_value.returncode = 1
            run.return_value.stdout = b"no"
            with self.assertRaises(SystemExit):
                h.run_checks(None)
            self.assertEqual(run.call_count, 1)
            self.assertNotIn("MAPILLARY_ACCESS_TOKEN", run.call_args.kwargs["env"])

    def test_failed_suite_reports_only_local_test_locations(self):
        scripts = self.root / "scripts"
        scripts.mkdir()
        (scripts / "infante.test.js").touch()
        output = io.StringIO()
        failure = (b"test at scripts/infante.test.js:48:3\n"
                   b"  message must stay private\n"
                   b"  at TestContext (file:///private/scripts/infante.test.js:49:12)\n"
                   b"  at /tmp/scripts/unknown.test.js:3:5\n")
        with patch("map_harness.subprocess.run") as run, patch("map_harness.sys.stdout", output):
            run.return_value.returncode = 1
            run.return_value.stdout = failure
            with self.assertRaises(SystemExit):
                h.run_checks(None)
        lines = output.getvalue().splitlines()
        self.assertIn("scripts/infante.test.js:48", lines)
        self.assertEqual(len(lines), 2)
        self.assertNotIn("private", output.getvalue())
        self.assertNotIn("unknown", output.getvalue())
        self.assertEqual(run.call_count, 1)

    def test_only_exact_block_tests_and_one_full_suite_on_release(self):
        scripts = self.root / "scripts"
        scripts.mkdir()
        for name in ["park", "park_street", "parkway"]:
            (scripts / (name + ".test.js")).touch()
        quick = h.checks("park")
        self.assertEqual(quick[-1][-2:], ["scripts/park.test.js", "scripts/park_street.test.js"])
        self.assertEqual(h.checks(None), [["node", "scripts/check_sources.mjs"], ["npm", "test"],
                                          ["npm", "run", "build"]])
        for name in ("missing", "../park", "*"):
            with self.assertRaises(ValueError):
                h.checks(name)


if __name__ == "__main__":
    unittest.main()
