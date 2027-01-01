"""Validate the committed research copy with the standard library.

Run python3 -m unittest discover -s scripts -p 'test_field_index.py' from the repo.
"""

# SPDX-License-Identifier: MIT
import csv
from collections import Counter
import json
import re
from pathlib import Path
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research"
FIELD = RESEARCH / "field"
REPO = "https://github.com/Rolilink/open-pty"


def read(src):
    return json.loads(src.read_text(encoding="utf-8"))


def entries(file):
    with file.open("r", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if None in row or None in row.values():
                raise ValueError(f"Broken CSV record in {file}")
            yield row


class FieldEdition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = read(FIELD / "inventory.json")
        cls.areas = {a["issue"]: a for a in read(RESEARCH / "areas.json")["corregimientos"]}
        cls.districts = {a["issue"]: a for a in cls.inventory["districts"]}

    def test_city_tree_and_places(self):
        rows = list(entries(FIELD / "locations.csv"))
        self.assertEqual(set(self.areas), set(self.districts))
        self.assertEqual(len(self.areas), 37)
        self.assertEqual(len(self.inventory["zones"]), 6)
        self.assertEqual(Counter(r["epic"] for r in rows), self.inventory["zones"])
        self.assertEqual(len(rows), 1394)
        self.assertEqual(len({x["row"] for x in rows}), 1394)
        self.assertEqual(len({x["issue"] for x in rows}), 1394)
        self.assertEqual(Counter(r["census_table"] for r in rows), {"2": 1201, "3": 193})
        self.assertEqual(sum(int(x["occupied_dwellings"] or 0) for x in rows), 446144)
        self.assertEqual(sum(not x["occupied_dwellings"] for x in rows), 4)
        self.assertEqual(sum(bool(x["candidate"]) for x in rows), 52)
        self.assertEqual(sum(bool(x["conflicts"]) for x in rows), 5)
        leads = Counter()
        for r in rows:
            area = int(r["area"])
            self.assertGreater(int(r["issue"]), 178)
            self.assertEqual(int(r["epic"]), self.areas[area]["epic"])
            self.assertIn(int(r["parent"]), {176, 177, 178} if area == 153 else {area})
            self.assertEqual(r["url"], REPO + "/issues/" + r["issue"])
            self.assertEqual(bool(r["lat"]), bool(r["locator"]))
            self.assertEqual(bool(r["lon"]), bool(r["locator"]))
            if r["locator"]:
                self.assertFalse(r["candidate"])
                self.assertTrue(8 < float(r["lat"]) < 10 and -81 < float(r["lon"]) < -78)
                leads[area] += 1
            if r["conflicts"]:
                self.assertTrue(r["candidate"])
        self.assertEqual(sum(leads.values()), 582)
        for n, a in self.areas.items():
            self.assertEqual(leads[n], a["leads"])
            self.assertEqual(self.districts[n]["leads"], leads[n])
            self.assertEqual(self.districts[n]["places"], a["barrios"] + a["localities"])

    def test_footprints_blocks_and_street_work(self):
        seen, blocks = set(), set()
        evidence, counts, tasks = Counter(), Counter(), Counter()
        short_shapes = spans = 0
        for n, area in self.districts.items():
            here = FIELD / str(n)
            membership, buildings = Counter(), Counter()
            totals = Counter()
            regional = Counter()
            for r in entries(here / "objects.csv"):
                ref = r["osm"]
                self.assertNotIn(ref, seen)
                seen.add(ref)
                self.assertTrue(8 < float(r["lat"]) < 10 and -81 < float(r["lon"]) < -78)
                totals["objects"] += 1
                if r["block"]:
                    membership[r["block"]] += 1
                proof = r["building_height_evidence"]
                if proof:
                    evidence[proof] += 1
                    totals["buildings"] += 1
                    if r["block"]:
                        buildings[r["block"]] += 1
                    self.assertEqual(bool(r["provisional_levels"]), proof == "inferred")
            for row in entries(here / "blocks.csv"):
                block = row["block"]
                self.assertNotIn(block, blocks)
                blocks.add(block)
                self.assertEqual(membership.pop(block, 0), int(row["assigned_objects"]))
                self.assertEqual(buildings.pop(block, 0), int(row["assigned_buildings"]))
                self.assertEqual(
                    row["first_task"] == "check_roofs", int(row["possible_roofs"]) > 0
                )
                a, p = float(row["area_m2"]), float(row["perimeter_m"])
                self.assertEqual(row["strip_check"] == "1", p * p >= 25 * a and 2 * a <= 12 * p)
                short_shapes += int(row["strip_check"])
                totals["blocks"] += 1
                regional[row["first_task"]] += 1
            self.assertFalse(membership)
            self.assertFalse(buildings)
            self.assertEqual(regional, area["steps"])
            tasks.update(regional)
            for r in entries(here / "streets.csv"):
                self.assertIn(r["osm"], seen)
                spans += int(r["cuts"])
                totals["streets"] += 1
            for key in ["crossings", "ramps", "shared-edges", "transit", "public-places"]:
                totals[key] = sum(1 for r in entries(here / (key + ".csv")))
            for k, v in totals.items():
                self.assertEqual(v, area[k], (n, k))
            counts.update(totals)
        self.assertEqual((len(seen), len(blocks), spans), (162753, 5673, 226427))
        self.assertEqual(
            evidence, {"height": 727, "levels": 47652, "inferred": 39, "unresolved": 20933}
        )
        self.assertEqual(counts.pop("buildings"), 69351)
        self.assertEqual(short_shapes, 753)
        self.assertEqual(tasks, self.inventory["steps"])
        for k, v in counts.items():
            self.assertEqual(self.inventory["totals"][k], v, k)

    def test_evidence_and_downloads(self):
        sources = FIELD / "sources"
        views = list(entries(sources / "reviewed-views.csv"))
        self.assertEqual(len(views), 1131)
        self.assertEqual(len({r["image"] for r in views}), len(views))
        tally = Counter()
        for row in views:
            n = int(row["district"])
            tally[n] += 1
            self.assertEqual(row["url"], "https://www.mapillary.com/app/?pKey=" + row["image"])
            self.assertEqual(row["license"], "CC-BY-SA-4.0")
            self.assertIn(row["status"], {"hold", "limited"})
            self.assertRegex(row["original_sha256"], r"^[a-f0-9]{64}$")
            self.assertTrue(row["author"] and row["profile"] and row["terms"])
            self.assertEqual(int(row["zone"]), self.areas[n]["epic"])
        for n, a in self.districts.items():
            self.assertEqual(tally[n], a["photos"])
        old = list(entries(sources / "earlier-evidence.csv"))
        self.assertEqual(len(old), 1462)
        self.assertTrue(all(r["license"].startswith(("CC-", "CC0-")) for r in old))
        self.assertEqual(len(list(entries(sources / "datasets.csv"))), 33)
        snapshot = read(RESEARCH / "snapshot.json")
        self.assertEqual(self.inventory["revision"], snapshot["datasetTag"])
        self.assertRegex(snapshot["kitManifestSha256"], r"^[a-f0-9]{64}$")
        assets = snapshot["files"]
        self.assertEqual(set(assets), {"open-pty-research-atlas.html", "open-pty-research.zip"})
        for name, v in assets.items():
            self.assertEqual(
                v["url"], REPO + "/releases/download/" + snapshot["datasetTag"] + "/" + name
            )
            self.assertGreater(v["bytes"], 0)
            self.assertRegex(v["sha256"], r"^[a-f0-9]{64}$")

    def test_examples_use_the_stated_areas_and_versions(self):
        guide = (RESEARCH / "examples.md").read_text(encoding="utf-8")
        tasks = re.findall(r"\x60(B[a-f0-9]+)\x60\]\(field/(\d+)/blocks\.csv\)", guide)
        self.assertEqual(len(tasks), 7)
        citations = {
            kind[0] + key: rev
            for kind, key, rev in re.findall(
                r"openstreetmap\.org/(node|way|relation)/(\d+)/history/(\d+)", guide
            )
        }
        self.assertTrue(citations)
        records = {}
        block_tallies = {}
        for task, owner in tasks:
            here = FIELD / owner
            group = next(row for row in entries(here / "blocks.csv") if row["block"] == task)
            block_tallies[task] = tuple(
                int(group[key])
                for key in ("assigned_objects", "assigned_buildings", "possible_roofs")
            )
            for r in entries(here / "objects.csv"):
                if r["osm"] in citations:
                    records[r["osm"]] = r["revision"]
        self.assertEqual(citations, records)
        self.assertEqual(block_tallies["B248088a08c10"], (134, 127, 0))
        self.assertEqual(block_tallies["B3071a42099dc"], (2, 0, 48))
        self.assertEqual(block_tallies["Bfc145020f368"], (0, 0, 0))
        crossing = next(r for r in entries(FIELD / "172/streets.csv") if r["osm"] == "w1294852347")
        self.assertEqual(crossing["start_node"], "11769201556")
        self.assertAlmostEqual(float(crossing["full_m"]), 7.5, delta=0.1)

    def test_research_navigation(self):
        for f in RESEARCH.rglob("*.md"):
            for url in re.findall(r"\]\(([^)\n]+)\)", f.read_text(encoding="utf-8")):
                u = urlsplit(url)
                if u.scheme:
                    self.assertEqual(u.scheme, "https", url)
                    self.assertFalse(u.username or u.password)
                elif u.path:
                    dest = (f.parent / u.path).resolve()
                    self.assertIn(ROOT, dest.parents, (f, url))
                    self.assertTrue(dest.exists(), (f, url))
        for n in [132, *range(133, 139)]:
            self.assertTrue((FIELD / "maps" / "zones" / f"{n}.png").is_file())
        for n in self.districts:
            self.assertTrue((FIELD / "maps" / "districts" / f"{n}.webp").is_file())
        pages = (RESEARCH / "README.md").read_text(encoding="utf-8")
        for n in self.districts:
            self.assertIn(f"](field/{n}/)", pages)
            self.assertTrue((FIELD / str(n) / "VISUAL.md").is_file())


if __name__ == "__main__":
    unittest.main()
