"""Run with plain Python. No token, model provider or optional GIS packages."""
# SPDX-License-Identifier: CC0-1.0
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class OfflineHandoff(unittest.TestCase):
    def cli(self, action, *args, expected=0):
        # Leave both production pause checks in force. Isolate the worker from
        # user packages, credentials and executables on the contributor's PATH.
        with tempfile.TemporaryDirectory() as home:
            env = {k: os.environ[k] for k in ("OPEN_PTY_PAUSE", "SYSTEMROOT") if k in os.environ}
            env.update(HOME=home, USERPROFILE=home, PATH=home)
            result = subprocess.run(
                [sys.executable, "-I", "-S", "-B", "scripts/map_harness.py", action, *args],
                cwd=ROOT, env=env, capture_output=True, text=True, timeout=15,
            )
        self.assertEqual(result.returncode, expected, result.stderr)
        if expected:
            self.assertFalse(result.stdout)
            return None
        return result.stdout

    def brief(self, *args, expected=0):
        value = self.cli('brief', *args, expected=expected)
        return json.loads(value) if value else None

    def test_focus_returns_the_requested_function_and_review_boundaries(self):
        result = self.cli("focus", "--block", "basilica", "--only", "central34", "--part", "roof")
        self.assertIn("models/skyline/central34.py", result)
        self.assertIn("w255532410", result)
        self.assertIn("Model estimate", result)
        self.assertIn("def roof():", result)
        self.assertIn("Condensadores", result)
        self.assertNotIn("def audit(", result)
        self.assertNotIn("def street(", result)
        self.assertNotIn("def foundation(", result)
        self.assertIn("quick basilica", result)
        self.assertLessEqual(len(result.encode()), 6144)

    def test_focus_index_has_no_source_and_rejects_cross_site_requests(self):
        args = ("focus", "--block", "basilica", "--only", "central34")
        names = self.cli(*args)
        self.assertIn("roof", names.split())
        self.assertNotIn("def ", names)
        self.cli(*args, "--part", "missing_part", expected=2)
        self.cli(*args, "--part", "../street", expected=2)
        self.cli("focus", "--block", "perejil", "--only", "central34", expected=2)
        self.cli("focus", "--block", "../basilica", "--only", "central34", expected=2)

    def test_worker_receives_only_its_building(self):
        block = self.brief("--block", "perejil")
        self.assertNotIn("coverage", block)
        sites = {site["id"]: site for site in block["targets"]}
        self.assertIn("bellavista", sites)
        self.assertGreater(len(sites), 1)
        worker = self.brief("--block", "perejil", "--only", "bellavista")
        self.assertEqual(worker, {"audit": block["audit"], "targets": [sites["bellavista"]]})

    def test_out_of_scope_assignment_returns_no_packet(self):
        self.brief("--block", "perejil", "--only", "basilica", expected=2)


if __name__ == "__main__":
    unittest.main()
