"""Offline regression checks for the three fixed discovery sources."""
# SPDX-License-Identifier: CC0-1.0
import argparse
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import map_harness as harness
import mapillary_refs as refs
import source_discovery as sources


def image(pageid, license_name="CC BY-SA 4.0", lon=-79.535):
    return {"ns": 6, "pageid": pageid, "title": "File:Untrusted prose.jpg",
            "coordinates": [{"primary": True, "lat": 8.952, "lon": lon, "globe": "earth"}],
            "imageinfo": [{"mime": "image/jpeg", "extmetadata": {
                "LicenseShortName": {"value": license_name},
                "Artist": {"value": "<a href='https://example.org'>untrusted</a>"}}}]}


class Discovery(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.anchors = [("near", "Point", 8.952, -79.535)]
        self.args = argparse.Namespace(block=None, only=None, radius=85, refresh=False,
                                       image=None, near=self.anchors[0][2:])
        self.city = self.root / "public/city"
        self.city.mkdir(parents=True)
        self.manifest = {"sha256": sources.OSM_SHA, "origin": [-79.535, 8.952],
                         "scale": [109967, 110601], "size": 2000}
        (self.city / "manifest.json").write_text(json.dumps(self.manifest))
        p = patch.object(harness, "ROOT", self.root)
        p.start()
        self.addCleanup(p.stop)

    def test_fixed_endpoint_and_credentials_stay_separate(self):
        with patch("urllib.request.build_opener") as build:
            response = build.return_value.open.return_value.__enter__.return_value
            response.read.return_value = b'{"batchcomplete":true}'
            self.assertEqual(sources.fetch_commons(sources.commons_query(self.anchors, 85)), [])
            self.assertTrue(any(isinstance(h, refs.NoRedirect) for h in build.call_args.args))
            request = build.return_value.open.call_args.args[0]
            url = urlsplit(request.full_url)
            self.assertEqual((url.scheme, url.netloc, url.path),
                             ("https", "commons.wikimedia.org", "/w/api.php"))
            self.assertNotIn("access_token", url.query)
            self.assertFalse(request.has_header("Authorization"))
            self.assertEqual(parse_qs(url.query)["ggsnamespace"], ["6"])

    def test_no_external_links_or_incompatible_files_in_results(self):
        rows = [image(1), image(2, "CC BY-NC 4.0"), image(3, "CC BY-ND 4.0"),
                image(4, "unknown"), image(5, lon=-79.3), {}, image(6, "CC0")]
        lead = sources.screen_commons(self.anchors, 85, rows)["near"]
        self.assertEqual([f["pageid"] for f in lead], [1, 6])
        self.assertNotIn("untrusted", json.dumps(lead).lower())
        self.assertNotIn("http", json.dumps(lead))

    def test_local_osm_search_crosses_seam_and_deduplicates(self):
        for i in (-1, 0):
            tile = {"roads": [[9, 0, False, [[-5, 5], [5, 5]]]],
                    "buildings": [[f"w{2+i}", 10, "type",
                                   [[[i*10, 0], [i*10+5, 0], [i*10, 5], [i*10, 0]]]]]}
            (self.city / f"{i}_0.json").write_text(json.dumps(tile))
        r = sources.osm_records(self.root, None, self.anchors, 85)["near"]
        self.assertEqual(set(r["buildings"]), {"w1", "w2"})
        self.assertEqual(r["roads"], ["w9"])
        self.assertNotIn("type", json.dumps(r))

    def test_wrong_osm_snapshot_stops_before_network(self):
        (self.city / "manifest.json").write_text('{"sha256":"other"}')
        with patch("urllib.request.build_opener") as http, self.assertRaises(ValueError):
            harness.discover(self.args)
        http.assert_not_called()

    def test_missing_leads_hold_without_search_fallback(self):
        with patch.object(refs, "mapillary_token", return_value=None), \
             patch.object(sources, "fetch_commons", return_value=[]) as query, \
             patch("urllib.request.build_opener") as http:
            for _ in range(2):
                row = harness.discover(self.args)["sites"]["near"]
                self.assertEqual((row["visual"], row["geometry"]), ("hold", "hold"))
                self.assertEqual(row["mapillary"]["status"], "unconfigured")
            self.assertEqual(query.call_count, 1)
            http.assert_not_called()

    def test_transient_error_is_redacted_and_not_cached(self):
        with patch.object(refs, "mapillary_token", return_value=None), \
             patch.object(sources, "fetch_commons", side_effect=[OSError("private-value"), [image(1)]]) as api:
            result = harness.discover(self.args)
            self.assertEqual(result["sources"]["commons"]["status"], "unavailable")
            self.assertNotIn("private-value", json.dumps(result))
            self.assertEqual(harness.discover(self.args)["sites"]["near"]["visual"], "review")
            self.assertEqual(harness.discover(self.args)["sources"]["commons"]["requests"], 0)
            self.assertEqual(api.call_count, 2)

    def test_registered_revisions_require_verified_commons_host_and_file(self):
        p = self.root / "models/skyline"
        p.mkdir(parents=True)
        good = "https://commons.wikimedia.org/w/index.php?title=File:A.jpg&oldid=123"
        rows = [{"url": u, "verified": ok} for u, ok in [
            (good, True), (good.replace("123", "456"), False),
            (good.replace(".org", ".org.example").replace("123", "789"), True),
            (good.replace("File:", "Category:").replace("123", "999"), True)]]
        (p / "test.sources.json").write_text(json.dumps(rows))
        self.assertEqual(sources.registered_commons(self.root, "test"), [123])


if __name__ == "__main__":
    unittest.main()
