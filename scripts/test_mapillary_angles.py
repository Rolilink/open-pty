"""Offline tests using only synthetic capture metadata."""
import math
import unittest

from mapillary_angles import candidates, captured_date


CENTER = (0, 0)


def row(sequence="a", meters=25, camera=(0, -0.000225), **props):
    return meters, {"sequence_id": sequence, **props}, *camera


class Angles(unittest.TestCase):
    def test_north_wrap_and_public_fields(self):
        rows = {"42": row(meters=25.04, compass_angle=359, is_pano=0,
                          captured_at=86400001, extra="private")}
        self.assertEqual(candidates(rows, CENTER, 1), {
            "candidate_images": 1, "candidate_sequences": 1,
            "candidates": [{
                "id": "42", "url": "https://www.mapillary.com/app/?pKey=42",
                "distance_m": 25.0, "heading_deg": 359, "bearing_deg": 0.0,
                "difference_deg": 1.0, "panorama": False, "captured": "1970-01-02",
                "subject_verified": False,
            }],
        })

    def test_clockwise_bearings_and_wrong_direction(self):
        rows = {
            "1": row("west", camera=(-0.000225, 0), compass_angle=90),
            "2": row("east", camera=(0.000225, 0), compass_angle=270),
            "3": row("north", camera=(0, 0.000225), compass_angle=180),
            "4": row("away", camera=(0, 0.000225), compass_angle=0),
        }
        hits = candidates(rows, CENTER, 4)["candidates"]
        self.assertEqual([hit["bearing_deg"] for hit in hits], [90, 270, 180])

    def test_spherical_initial_bearing(self):
        # Due east in longitude at high latitude starts slightly north of east.
        rows = {"1": row(meters=19309, camera=(10, 80), compass_angle=89.5)}
        hit = candidates(rows, (11, 80), 1, tolerance=0.1)["candidates"][0]
        self.assertEqual(hit["bearing_deg"], 89.5)

    def test_tolerance_before_rounding(self):
        rows = {"1": row(compass_angle=35), "2": row(compass_angle=35.01)}
        self.assertEqual(candidates(rows, CENTER, 1)["candidate_images"], 1)
        self.assertEqual(candidates(rows, CENTER, 1, tolerance=34)["candidate_images"], 0)

    def test_panorama_needs_no_valid_heading(self):
        rows = {"1": row(is_pano=True, compass_angle=180),
                "2": row("b", is_pano=1, compass_angle=math.nan, captured_at=math.inf),
                "3": row("c", is_pano=True)}
        hits = candidates(rows, CENTER, 3)["candidates"]
        self.assertEqual([hit["heading_deg"] for hit in hits], [180, None, None])
        for hit in hits:
            self.assertIs(hit["panorama"], True)
            self.assertIsNone(hit["difference_deg"])
            self.assertIsNone(hit["captured"])
            self.assertIs(hit["subject_verified"], False)

    def test_non_panorama_flags(self):
        for flag in (None, 0, False, "true", "1", "false", 2, 1.0):
            with self.subTest(flag=flag):
                rows = {"1": row(is_pano=flag, compass_angle=180),
                        "2": row(is_pano=flag, compass_angle=0)}
                result = candidates(rows, CENTER, 2)
                self.assertEqual(result["candidate_images"], 1)
                self.assertIs(result["candidates"][0]["panorama"], False)

    def test_missing_and_malformed_headings(self):
        bad = (None, False, True, "0", [], -1, 360.1, 720, math.nan, math.inf, -math.inf)
        rows = {str(i): row(compass_angle=value) for i, value in enumerate(bad)}
        rows["99"] = row()
        self.assertEqual(candidates(rows, CENTER, 12),
                         {"candidate_images": 0, "candidate_sequences": 0, "candidates": []})

    def test_minimum_and_coincident_positions(self):
        rows = {"1": row(meters=11.99, is_pano=True), "2": row(meters=12, compass_angle=0),
                "3": row(meters=math.nan, is_pano=True), "4": row(meters=math.inf, compass_angle=0),
                "5": row(camera=CENTER, is_pano=True), "6": row(camera=(0, -1e-10), compass_angle=0)}
        self.assertEqual(candidates(rows, CENTER, 1)["candidate_images"], 1)
        self.assertEqual(candidates(rows, CENTER, 1, minimum=0)["candidate_images"], 2)
        self.assertEqual(candidates(rows, CENTER, 1, minimum=13)["candidate_images"], 0)

    def test_sequence_winners_and_deterministic_ties(self):
        rows = {"10": row("a", 40, compass_angle=2), "2": row("a", 40, compass_angle=358),
                "3": row("a", 15, compass_angle=25), "4": row("b", 30, compass_angle=2),
                "5": row("c", 60, compass_angle=1)}
        result = candidates(rows, CENTER, 3)
        self.assertEqual(result, candidates(dict(reversed(rows.items())), CENTER, 3))
        self.assertEqual(result["candidate_images"], 5)
        self.assertEqual(result["candidate_sequences"], 3)
        self.assertEqual([hit["id"] for hit in result["candidates"]], ["5", "4", "2"])

    def test_alternate_types_and_cycle_sectors_within_each(self):
        west = (-0.000225, 0)
        rows = {
            "1": row("p1", 20, is_pano=True),
            "2": row("p2", 21, camera=(0.00001, -0.0002), is_pano=True),
            "3": row("p3", 30, camera=west, is_pano=True),
            "4": row("d1", 24, compass_angle=1),
            "5": row("d2", 25, compass_angle=2),
            "6": row("d3", 26, camera=west, compass_angle=93),
            "7": row("p1", 15, compass_angle=5),
            "8": row("p4", 35, camera=west, is_pano=True),
            "9": row("p5", 40, is_pano=True),
        }
        # Both types visit north then east before repeating either sector.
        expected = ["1", "4", "3", "6", "2", "5", "8", "9"]
        for limit in (0, 1, 5, 12):
            with self.subTest(limit=limit):
                result = candidates(rows, CENTER, limit)
                self.assertEqual(result, candidates(dict(reversed(rows.items())), CENTER, limit))
                self.assertEqual(result["candidate_images"], 9)
                self.assertEqual(result["candidate_sequences"], 8)
                self.assertEqual([hit["id"] for hit in result["candidates"]], expected[:limit])

    def test_best_directional_starts_even_at_limit_one(self):
        rows = {"10": row("p", 25, is_pano=True),
                "2": row("d", 25, compass_angle=0),
                "3": row("other", 25, compass_angle=0)}
        for limit in (1, 2, 3):
            hits = candidates(rows, CENTER, limit)["candidates"]
            self.assertEqual([hit["id"] for hit in hits], ["2", "10", "3"][:limit])

    def test_captured_date(self):
        self.assertEqual(captured_date(86399999), "1970-01-01")
        self.assertEqual(captured_date(86400000), "1970-01-02")
        for bad in (None, True, "0", math.nan, math.inf, 10**30):
            self.assertIsNone(captured_date(bad))

    def test_limit_only_truncates_output(self):
        rows = {str(i): row(str(i), compass_angle=0) for i in range(14)}
        for limit, size in [(-1, 0), (0, 0), (3, 3), (12, 12), (14, 12)]:
            with self.subTest(limit=limit):
                result = candidates(rows, CENTER, limit)
                self.assertEqual(result["candidate_images"], 14)
                self.assertEqual(result["candidate_sequences"], 14)
                self.assertEqual(len(result["candidates"]), size)


if __name__ == "__main__":
    unittest.main()
