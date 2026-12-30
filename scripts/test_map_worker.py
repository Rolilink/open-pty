"""Exercise the worker planner, paid-call boundary and cache with no actual model."""
# SPDX-License-Identifier: CC0-1.0
import argparse
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import map_worker as w

original_ask = w.ask


class Worker(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name).resolve()
        self.cache = root / ".cache"
        self.cache.mkdir()
        self.file = root / "models/skyline/site.py"
        self.file.parent.mkdir(parents=True)
        self.file.write_text("raise RuntimeError()\ndef roof():\n    return 1\n")
        (root / "models/native.json").write_text(json.dumps([{
            "id": "site", "generator": "models/skyline/site.py", "replaces": ["w1"],
            "groundM": 1, "heightM": 8, "heightBasis": "estimate",
        }]))
        (self.file.parent / "block-audit.json").write_text('{"buildings":{"w1":{}}}')
        self.held = root / "models/held.json"
        self.held.write_text("{}")
        self.enterContext(patch.object(w.h, "ROOT", root))
        self.ask = self.enterContext(patch.object(w, "ask", return_value={
            "answer": "candidate only", "usage": {"input_tokens": 350, "output_tokens": 30},
        }))

    def args(self, job="model", **overrides):
        fields = dict(job=job, block="block", only="site", task="Check scale",
                      part="roof" if job in ("model", "fix") else None, image=[], run=True)
        return argparse.Namespace(**{**fields, **overrides})

    def test_model_routes_and_preview(self):
        expected = {"model": ("gpt-6.2-sol", "low"), "fix": ("gpt-6.2-sol", "medium"),
                    "evidence": ("gpt-6-luna", "low"), "visual": ("gpt-6.1-terra", "low"),
                    "trial": ("gpt-6.2-sol", "low")}
        self.assertEqual(w.ROUTES, expected)
        self.assertEqual(w.dispatch(self.args(run=False))["calls"], 0)
        self.ask.assert_not_called()
        self.assertFalse(list(self.cache.iterdir()))
        cmd = w.command(*expected["model"], [])
        for word in ("--ephemeral", "--no-subagents", "read-only", 'model_provider="openai"',
                     'web_search="disabled"', 'model_reasoning_effort="low"'):
            self.assertIn(word, cmd)

    def test_repeat_is_free_and_change_invalidates(self):
        a = self.args()
        first = w.dispatch(a)
        self.assertEqual(first["calls"], 1)
        other = w.dispatch(a)
        self.assertEqual(other["calls"], 0)
        self.assertEqual(other["answer"], first["answer"])
        self.assertNotIn("usage", other)
        self.file.write_text("def roof():\n    return 2\n")
        self.assertNotEqual(first["key"], w.dispatch(a)["key"])
        self.assertEqual(self.ask.call_count, 2)

    def test_evidence_stays_in_block(self):
        with patch.object(w.h, "block_targets", return_value={
            "targets": [{"id": str(i)} for i in range(6)]
        }):
            w.dispatch(self.args("evidence", only="0,1,2,3,4"))
            self.assertEqual(self.ask.call_count, 1)
            self.assertIn('{"id":"4"}', self.ask.call_args.args[2])
            for ids in ("0,0", "0,1,2,3,4,5", "0,6"):
                with self.assertRaises(ValueError):
                    w.dispatch(self.args("evidence", only=ids))
            self.assertEqual(self.ask.call_count, 1)

    def test_facade_briefs_include_physical_checks_without_calls(self):
        frame = self.cache / "model.jpg"
        frame.write_bytes(b"\xff\xd8\xfffixture")
        model, _ = w.prepare(self.args("model"))
        visual, _ = w.prepare(self.args("visual", image=[str(frame)]))
        for detail in ("silhouette", "undersides", "returns", "estimated dimensions"):
            self.assertIn(detail, model)
        for detail in ("podium", "balcony projection", "window reveals", "corner returns",
                       "painted bands", "untextured", "unseen sides"):
            self.assertIn(detail, visual)
        self.ask.assert_not_called()

    def test_visual_key_tracks_image_bytes(self):
        frame = self.cache / "test.png"
        a = self.args("visual", image=[str(frame)])
        with self.assertRaises(ValueError):
            w.dispatch(a)
        frame.write_bytes(b"\x89PNG\r\n\x1a\none")
        self.assertEqual(w.dispatch(a)["calls"], 1)
        frame.write_bytes(b"\x89PNG\r\n\x1a\ntwo")
        self.assertEqual(w.dispatch(a)["calls"], 1)
        with self.assertRaises(ValueError):
            w.dispatch(self.args("visual", image=[str(self.file)]))
        with self.assertRaises(ValueError):
            w.dispatch(self.args("visual"))

    def test_no_retry_after_a_worker_failure_or_pause(self):
        self.ask.side_effect = ValueError("rejected")
        with self.assertRaises(ValueError):
            w.dispatch(self.args())
        self.assertFalse(list(self.cache.iterdir()))
        (self.cache / "PAUSE").touch()
        with self.assertRaises(SystemExit):
            w.dispatch(self.args())
        self.ask.assert_called_once()

    def test_bad_briefs_never_launch(self):
        for changes in ({"part": None}, {"only": "../site"}, {"task": "X" * 1501},
                        {"task": "access_token=example"}, {"job": "trial"}):
            with self.assertRaises(ValueError):
                w.dispatch(self.args(**changes))
        self.file.write_text('def roof():\n    return "' + "á" * 3200 + '"\n')
        with self.assertRaisesRegex(ValueError, "6 KiB"):
            w.dispatch(self.args())
        self.held.write_text('{"models/skyline/site.glb": "hold"}')
        with self.assertRaisesRegex(ValueError, "hold"):
            w.dispatch(self.args())
        self.ask.assert_not_called()

    def test_an_api_key_session_cannot_launch_a_worker(self):
        with patch.object(w.subprocess, "run") as status, patch.object(w.subprocess, "Popen") as launch:
            status.return_value = w.subprocess.CompletedProcess([], 0, "Logged in using an API key", "")
            with self.assertRaisesRegex(ValueError, "ChatGPT"):
                original_ask(*w.ROUTES["trial"], w.PROMPT, [])
            launch.assert_not_called()

    def test_parse_events_discards_non_answer_items_and_rejects_tools(self):
        msg = '{"type":"item.completed","item":{"type":"agent_message","text":"done"}}'
        done = '{"type":"turn.completed","usage":{"input_tokens":111,"output_tokens":6}}'
        result = w.parse_events(msg + "\n" + done)
        self.assertEqual(result, {"answer": "done", "usage": {"input_tokens": 111, "output_tokens": 6}})
        for event in ('{"type":"turn.failed"}', '{"type":"error"}', done,
                      '{"type":"item.started","item":{"type":"command_execution"}}'):
            with self.assertRaises(ValueError):
                w.parse_events("\n".join((event, msg, done)))
        with self.assertRaises(ValueError):
            w.parse_events(msg)


if __name__ == "__main__":
    unittest.main()
