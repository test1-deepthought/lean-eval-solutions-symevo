# Problem catalogue

The authoritative catalogue is `manifests/problems/*.toml` in `leanprover/lean-eval` at the benchmark revision in `benchmark-lock.json`. Generated Lean declarations, not informal titles or difficulty ratings, define each obligation. Use `lean_eval_problem operation=list_problems` for identifiers and `inspect_problem` or a prepared workspace for exact files.

Acceptance status is **unknown** until a result authenticates the problem, full source bundle, source commit, benchmark and evaluator revisions. Directory presence, an entry in an old issue, and historical totals cannot establish current acceptance. The compatibility operation `list_unsolved` returns catalogue membership with unknown status; it does not filter by solved status.

`sturm` is the polynomial root-count theorem (Sturm sequences). It is distinct from the second-order ODE theorem `sturm_separation`. Do not transfer result claims or proof strategies between them merely because their identifiers share a word.

To maintain an acceptance index, record receipt locators and exact evaluated revisions separately from the catalogue. Authenticate each receipt before displaying a pass. This repository currently makes no regenerated all-problems solved total.
