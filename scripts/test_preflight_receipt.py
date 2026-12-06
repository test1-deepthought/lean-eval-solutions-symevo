"""Offline protocol tests; these do not claim a live evaluator pass."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from preflight_receipt import make_receipt


class ReceiptTests(unittest.TestCase):
    def test_only_exact_nonempty_unskipped_result_is_accepted(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output, source = root / "output", root / "source"
            output.mkdir()
            (source / "fixture").mkdir(parents=True)
            text = "-- Unicode: α\r\nexample : True := by trivial\r\n"
            (source / "fixture" / "Submission.lean").write_bytes(text.encode())
            (source / "fixture" / "config.json").write_text(json.dumps({"theorem_names": ["answer"]}))
            (source / "fixture" / "lean-toolchain").write_text("fixture-toolchain\n")
            (source / "fixture" / "holes.json").write_text("[]\n")
            environment = {"LEAN_EVAL_REF": "benchmark", "LEAN_EVAL_SUBMISSIONS_REF": "evaluator",
                           "WORKFLOW_SHA": "workflow", "GITHUB_RUN_ID": "99", "GITHUB_RUN_ATTEMPT": "2"}
            with patch.dict(os.environ, environment):
                for records, passed, valid in [
                    ([{"problem_id": "fixture"}], ["fixture"], True),
                    ([], [], False),
                    ([{"problem_id": "fixture", "skip_reason": "no candidate"}], ["fixture"], False),
                    ([{"problem_id": "fixture"}] * 2, ["fixture"], False),
                    ([{"problem_id": "fixture"}], ["other"], False),
                    ([{"problem_id": "fixture"}], [], False),
                ]:
                    (output / "summary.json").write_text(json.dumps({"overlay_records": records}))
                    (output / "results.json").write_text(json.dumps({"passed": passed}))
                    if not valid:
                        with self.assertRaises(ValueError):
                            make_receipt(output, source, "fixture", "source-sha", "attempt")
                        continue
                    receipt = make_receipt(output, source, "fixture", "source-sha", "attempt")
                    files = {p.name: p.read_bytes().decode() for p in (source / "fixture").iterdir()}
                    encoded = json.dumps(sorted(files.items()), ensure_ascii=False, separators=(",", ":")).encode()
                    self.assertEqual(receipt["bundle_sha256"], hashlib.sha256(encoded).hexdigest())
                    self.assertEqual(receipt["submission_sha"], "source-sha")
                    self.assertEqual(receipt["workflow_sha"], "workflow")
                    self.assertEqual(receipt["run_attempt"], 2)
                (source / "fixture" / "link.lean").symlink_to("Submission.lean")
                (output / "results.json").write_text(json.dumps({"passed": ["fixture"]}))
                with self.assertRaises(ValueError):
                    make_receipt(output, source, "fixture", "source-sha", "attempt")


if __name__ == "__main__":
    unittest.main()
