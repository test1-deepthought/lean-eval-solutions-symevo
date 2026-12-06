# Deploying the protocol update

These files are an overlay for `test1-deepthought/lean-eval-solutions-symevo`, derived from the original solutions repository reviewed at source revision `be3d5bad231f4fc4369a755ab56a4b5c63e4f4cb`. Apply them to a clean checkout, inspect the resulting diff, and commit them together. Preserve existing problem directories and historical submission records. This package does not overwrite or claim to solve any benchmark proof.

## Before deploying

- Install the read-only [LeanEval Source Reader](https://github.com/apps/lean-eval-source-reader/installations/new) and [lean-eval-bot](https://github.com/apps/lean-eval-bot/installations/new) GitHub Apps on this repository. The official submission service verifies both installations and exact-commit access before it accepts a submission.
- SYMEVO's publication path uses `GITHUB_TOKEN` with `contents: write` on this repository; its CI path uses the authenticated `gh` CLI for Actions reads and dispatch. Keep the Lean-Eval Preflight workflow active.
- The pins in `benchmark-lock.json` are this repository's preflight pins. They are not the official service's benchmark commit: the service resolves its own benchmark commit and records it in the accepted result.

Deploy the workflow and both Python reporters before using SYMEVO's protocol 2 CI verification. The runtime authenticates their exact bytes against `src/tools/lean-eval-ci.ts`; changing a reporter or workflow requires a reviewed runtime policy update. The benchmark lock must agree with runtime pins. Dispatch from the branch containing the approved workflow and pass the separately pinned submission SHA.

Validation before rollout: compile the Python files, run reporter tests (including empty, skipped, mismatched and successful selected results), and dispatch a targeted canary for a known valid benchmark submission. Verify the artifact's identities and full bundle hash against the source checkout. Repeat with a deliberately invalid candidate and confirm failure. Do not describe these live canaries as executed merely because local fixture tests passed.

Toolchain status: the current benchmark lock's generated `two_plus_two` workspace pins Lean 4.37.0-rc1, and that installed SDK contains the bundled `nanoda_bin` backend. The earlier 4.30.0-rc2 mismatch described a superseded benchmark revision and no longer applies to these pins. A native end-to-end canary is still required before claiming acceptance; a future pin migration that reintroduces a toolchain without the bundled backend must fail closed rather than substitute a weaker checker or treat a skipped evaluation as a pass.
