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
    def brief(self, *args, expected=0):
        # Leave both production pause checks in force. Isolate the worker from
        # user packages, credentials and executables on the contributor's PATH.
        with tempfile.TemporaryDirectory() as home:
            env = {k: os.environ[k] for k in ("OPEN_PTY_PAUSE", "SYSTEMROOT") if k in os.environ}
            env.update(HOME=home, USERPROFILE=home, PATH=home)
            result = subprocess.run(
                [sys.executable, "-I", "-S", "-B", "scripts/map_harness.py", "brief", *args],
                cwd=ROOT, env=env, capture_output=True, text=True, timeout=15,
            )
        self.assertEqual(result.returncode, expected, result.stderr)
        if expected:
            self.assertFalse(result.stdout)
            return None
        return json.loads(result.stdout)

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
