import json
from pathlib import Path
import tempfile
import unittest

from scripts.scores import report, summarize


class TestScores(unittest.TestCase):
    def test_timeout_can_have_valid_partial_reward(self):
        row = summarize({
            "task_name": "example", "reward_valid": True,
            "verifier_result": {"rewards": {"reward": 0.25}},
            "agent_execution": {"started_at": "2026-01-01T00:00:00Z",
                                "finished_at": "2026-01-01T00:00:01.750Z"},
            "agent_result": {"n_input_tokens": 11, "n_output_tokens": 4, "n_cache_tokens": 5},
            "exception_info": {"exception_type": "AgentTimeoutError", "exception_message": "private"},
        })
        self.assertEqual((row["reward"], row["tokens"], row["agent_s"]), (0.25, 15, 1.75))
        self.assertEqual(row["exception"], "AgentTimeoutError")
        self.assertNotIn("private", str(row))

    def test_zero_is_scored_and_invalid_is_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp)
            (job / "result.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "No completed trials"):
                report(job)
            for name, valid, score in [("a", True, 0), ("b", False, 1), ("c", True, 1)]:
                (job / name).mkdir()
                (job / name / "result.json").write_text(json.dumps({
                    "task_name": name, "reward_valid": valid,
                    "verifier_result": {"rewards": {"reward": score}},
                }))
            summary = report(job)
            self.assertIn("0.5000 (2/3 scored)", summary)
            self.assertIn("tokens - (0/3 reported)", summary)
