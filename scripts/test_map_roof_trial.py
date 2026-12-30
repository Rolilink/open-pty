"""Exercise the numeric roof trial with no model, Blender or network."""
# SPDX-License-Identifier: CC0-1.0
import subprocess
import sys
import unittest
from pathlib import Path


class RoofTrial(unittest.TestCase):
    def run_trial(self, answer):
        return subprocess.run(
            [sys.executable, "-B", "scripts/roof_trial.py", "--check"],
            cwd=Path(__file__).resolve().parents[1], text=True, input=answer,
            capture_output=True, timeout=10,
        )

    def test_edge_positions_fail_before_any_rebuild(self):
        result = self.run_trial('[14.36, 1.94, 18.7, 21.1, 0.41, 0.108, 6, 0.164, 0.61]')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("fan1_d", result.stderr)
        self.assertIn("fan2_d", result.stderr)

    def test_reference_matches(self):
        result = self.run_trial('[14.36,1.94,19.34,20.46,0.41,0.108,6,0.164,0.61]')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("9/9", result.stdout)

    def test_unsafe_or_non_numeric_output_rejected(self):
        for answer in ('print(1)', '{}', '[]', '[true,1,2,3,4,5,6,7,8]',
                       '[NaN,1,2,3,4,5,6,7,8]', '["1",2,3,4,5,6,7,8,9]'):
            with self.subTest(answer=answer):
                self.assertNotEqual(self.run_trial(answer).returncode, 0)


if __name__ == "__main__":
    unittest.main()
