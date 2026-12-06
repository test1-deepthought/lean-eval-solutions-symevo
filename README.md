# Lean-Eval submissions

This repository stores candidate Lean proofs and historical evaluation records. A problem directory, a successful Lean build, and a benchmark pass are different facts. Historical issue comments apply to the source and benchmark revisions evaluated at that time; they do not certify the current branch. In particular, historical `sturm_separation` results do not establish a proof of the distinct polynomial root-count problem `sturm`.

Historical issue links and reported results are retained in [HISTORY.md](./HISTORY.md). The historical GitHub Issue Form lane is retired; new results come from the submission service.

## Official submission

Official LeanEval acceptance is granted only by the upstream submission service. GitHub issues in `leanprover/lean-eval-submissions` are not submissions and are not evaluated, and this repository's own preflight is not an official result.

1. Install both read-only GitHub Apps on the repository you intend to submit:
   [LeanEval Source Reader](https://github.com/apps/lean-eval-source-reader/installations/new)
   verifies the repository and exact source commit during intake, and
   [lean-eval-bot](https://github.com/apps/lean-eval-bot/installations/new)
   lets the archive and evaluation workflow fetch that same commit. The service
   verifies both installations and exact-commit access before it records or
   dispatches a submission.
2. Submit through the [LeanEval submission service](https://lean-lang.org/eval/submit/).
   The service accepts the problem id, declared model, exact repository and
   commit, publication choice, production metadata, and acceptance of the
   current terms. It resolves the problem group and current statement revision
   from the protected LeanEval catalog; clients do not supply either field.
3. Choose publication. Scheduled publication is the default and is required for
   a public repository. A private repository may instead keep accepted source
   private and schedule it later. Accepted scheduled source is released under
   Apache License 2.0 exactly two UTC calendar months after acceptance.
4. Wait for the exact-commit evaluation. The service privately fetches,
   archives, builds and executes the selected repository snapshot; only results
   and submitted metadata are public during the embargo or when source is
   withheld. Do not include secrets in the submitted repository or metadata.

Submitting the same owner, repository, commit, problem and resolved statement
revision again returns the original submission instead of dispatching duplicate
work. An owner may have at most four active submissions; completed and terminal
submissions, and incomplete submissions older than 24 hours, do not occupy a
slot. The compressed source tarball is capped at 1 GB (10 GB for
`classification_finite_simple_groups`) and larger submissions are rejected
before evaluation.

The benchmark supports Lean v4.35.0 and v4.36.0-rc2. A submission selects one
approved configuration through the closest `lean-toolchain` file at or above the
submitted workspace; a missing file uses the benchmark default. All attempted
workspaces in one submission must select the same toolchain.

Headless clients first request a source-bound challenge from
`POST /api/v1/agent/challenges`, prove control through the returned exact tag and
secret Gist, and send the signed challenge to `POST /api/v1/agent/submissions`.
The submission object is the closed v2 shape:

```json
{
  "schema_version": 2,
  "problem_id": "two_plus_two",
  "declared_model": "Example Model",
  "source_repository": "owner/repository",
  "source_commit": "0123456789abcdef0123456789abcdef01234567",
  "publication_choice": "scheduled",
  "production_metadata": {},
  "terms_version": "lean-eval-intake-terms-v1",
  "terms_accepted": true
}
```

Unknown fields and older schema versions are rejected. Accepted results are
machine-written to `results/<github-login>.json` in
`leanprover/lean-eval-submissions`; successes are sticky per
`(user, declared model, problem, statement revision)`. Do not edit them by hand.

The pins in `benchmark-lock.json` are this repository's preflight pins. They are
not the official service's benchmark commit: the service resolves its own
benchmark commit and records it in the accepted result.

## Select and prepare

Use the machine-readable manifests at the approved benchmark revision in `benchmark-lock.json`. The human index in `problems/README.md` is navigation only. Never infer unsolved or solved status from directory presence or unchecked prose.

SYMEVO's `solve_lean_eval_problem stage=start` downloads the complete pinned generated workspace into local runtime storage. It does not publish files. Keep the returned workspace identifier and candidate revision for subsequent calls.

The immutable specification includes `Challenge.lean`, `Solution.lean`, optional `ChallengeDeps.lean`, `WorkspaceTest.lean`, `config.json`, `holes.json`, `lakefile.toml`, the dependency manifest and `lean-toolchain`. It determines the actual declarations, imports, namespaces, variables, definitions and instances. Preserve all text outside the holes in `Submission.lean`. Edit only those holes and Lean helper modules under `Submission/`. Helpers must be reachable through the imports or references already supported by the generated template. There is no general rule requiring every problem to import `Mathlib`, or permitting arbitrary new imports in the frozen main file.

## Develop and check

1. Bind `maths_problem` and `prove_problem start` to the prepared `workspace_id`. The mathematical plan and claim graph organize the proof; they are not proof acceptance.
2. Run `lean4_probe` with `workspace_id`, `candidate_revision`, purpose and strategy. Record the successful workspace probe with `prove_problem statement_skeleton`.
3. Stage complete edited file contents using `solve_lean_eval_problem stage=update_candidate`, `expected_revision` and `files`. Follow the returned revision. Use the shared proof frontier for registered helper lemmas. Pass the workspace identifier and revision to library discovery and checks so they use this problem's Lean and Mathlib versions.
4. Repeat probing and repair. A probe may contain temporary holes and never grants final acceptance.
5. Run `lean4_exec` with the workspace identifier and revision after filling every hole. The runtime checks the complete staged bundle and benchmark context using Lean and the approved comparator. Definition, instance and multiple-hole problems remain intact. `sorry`, `admit`, new axioms, `unsafe` and `native_decide` are not final solutions.

An ordinary code-only Lean check and `lean_eval_submission_check` structural mode cannot certify a benchmark. Missing dependencies, an unavailable checker or unsupported isolation produce a failure, not a pass. Candidate changes invalidate earlier acceptance, including changes only to helper files. A restored session retains draft source but must reverify it.

## Publish and run repository preflight

Publication requires explicit root-turn permission. `write_verified` takes the current full-workspace evidence identifier and `confirm=true`; it runs independent content review and publishes the exact accepted bundle in one commit. Do not supply fresh helpers at this stage. Concurrent branch movement fails the update. Use `reconcile_publication` for an uncertain branch update; it checks the exact intended commit through an authoritative read. An uncertain dispatch is reconciled by polling and authenticating its eventual CI receipt.

`ci_verify` or `preflight` polls by default. With publication permission, `dispatch=true` requests the targeted workflow with the exact source commit, problem identifier and attempt correlation identifier. The workflow code revision and submission source revision are separate identities.

Protocol 2 produces `lean-eval-preflight-results/receipt.json`. Acceptance requires an approved workflow and reporter implementation, completed successful run, exact source SHA, full bundle hash, problem, benchmark and evaluator pins, workflow SHA, run identifier, run attempt and correlation identifier. Missing, skipped, empty, stale or unrelated results are failures. A green badge alone is insufficient. Use `stage=logs` for diagnostics; reading logs does not change proof status.

## Official evaluation and incomplete attempts

Repository preflight is a repository evaluation route, not an official LeanEval result. An official result must identify the submission-service record and the exact evaluated source revision. Neither a local proof nor repository preflight creates an official submission; request official evaluation through the submission service with the exact repository and commit, and preserve its result locator. Do not open a GitHub issue as a substitute.

`save_attempt` with confirmation preserves incomplete source and diagnostics locally. `save_remote=true` additionally requires remote write permission. Saving a draft grants no proof or CI acceptance. Reports must state the remaining mathematical gap and distinguish verified helper results from an unfinished target.
