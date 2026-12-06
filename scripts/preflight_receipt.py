#!/usr/bin/env python3
"""Build a fail-closed receipt from the pinned evaluator's real result files."""
import argparse
import hashlib
import json
import os
from pathlib import Path


def make_receipt(output, source, problem, submission_sha, correlation_id, generated_root=None):
    summary = json.loads((output / "summary.json").read_text())
    results = json.loads((output / "results.json").read_text())
    records = summary.get("overlay_records") or []
    selected = [row for row in records if row.get("problem_id") == problem]
    if len(selected) != 1 or selected[0].get("skip_reason"):
        raise ValueError("Selected problem was missing, duplicated, or skipped")
    if results.get("passed") != [problem]:
        raise ValueError("Expected exactly the selected problem to pass")
    directory = source / problem
    files = {}
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise ValueError("Symlinks are not candidate source")
        if path.is_file():
            relative = path.relative_to(directory).as_posix()
            files[relative] = path.read_bytes().decode("utf-8")
    encoded = json.dumps(sorted(files.items()), ensure_ascii=False, separators=(",", ":")).encode()
    specification = (generated_root or source) / problem
    config = json.loads((specification / "config.json").read_text())
    declarations = list(dict.fromkeys(config["theorem_names"] + (config.get("definition_names") or [])))
    if not declarations or any(not isinstance(name, str) or not name for name in declarations):
        raise ValueError("Required declaration coverage is unavailable")
    return {
        "protocol": 2, "problem_id": problem, "submission_sha": submission_sha,
        "correlation_id": correlation_id,
        "bundle_sha256": hashlib.sha256(encoded).hexdigest(),
        "benchmark_sha": os.environ["LEAN_EVAL_REF"],
        "evaluator_sha": os.environ["LEAN_EVAL_SUBMISSIONS_REF"],
        "workflow_sha": os.environ["WORKFLOW_SHA"],
        "run_id": os.environ["GITHUB_RUN_ID"],
        "run_attempt": int(os.environ["GITHUB_RUN_ATTEMPT"]),
        "comparator_accepted": True,
        "passed": [problem],
        "required_declarations": declarations,
        "toolchain": (specification / "lean-toolchain").read_text().strip(),
        "required_holes_sha256": hashlib.sha256((specification / "holes.json").read_bytes()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--problem", required=True)
    parser.add_argument("--submission-sha", required=True)
    parser.add_argument("--correlation-id", required=True)
    parser.add_argument("--generated-root", type=Path, required=True)
    args = parser.parse_args()
    receipt = make_receipt(args.output_dir, args.source_dir, args.problem,
                           args.submission_sha, args.correlation_id, args.generated_root)
    (args.output_dir / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
