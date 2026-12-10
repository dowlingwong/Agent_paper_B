# Recheck: A4 code after the split (tier E, independent)

## Targets and method

**Prior review.** `A4_CODE_CLAUDE_REVIEW_20261210.md`, NOT ACCEPTED @ `ab439328` (this branch, `e05e0ab6`).

**Coordinator choice.** Split option (b).

**Targets.**

| Branch | Tip | Contents | Base |
|---|---|---|---|
| Runner | `c33271d9aa2427ee7c9da63a1f93387adae398bd` | `a4_contract.py`, `a4_freeze.py`, `a4_run.py`, tests, authorization draft, dry-run record | main `13697601` |
| Release | `e2575bb277600efef8889fb06495bf4962a3f6d2` | the runner tip plus `release.py`, `release_prerequisites.py` and tests | the runner tip |

**Method.** I used committed bytes only, in separate worktrees, and read no label or host file.

## (2) The runner keeps every train/dev reader on the original pins: pass

- Every `G5_TAILS_CODE_PINS` file at `c33271d9a` is byte-identical to main (`0b303864`):

  | File | SHA-256 prefix |
  |---|---|
  | `gate.py` | `a3f7d002` |
  | `gate_input_builder.py` | `0feed789` |
  | `labels.py` | `8f2d5569` |
  | `arms_freeze.py` | `2676cff8` |
  | `arms_constants.py` | `ec0c8aa5` |
  | `sft_data.py` | `148d4ab3` |
  | `fold_analysis.py` | `95479910` |
  | **`release.py`** | **`5b5f6d4f`** |

- At the runner tip, `release.prereg_frozen()` **passes** (prereg `aa1a961b`, tail amendment `edcd696a`), so the A4
  `build-inputs`/`score` label path and C1 stay runnable.
- `check_amendment()` accepts the signed amendment `139339a6…`, and `test_release_rows()` is empty.
- The runner merges cleanly into current main.

## (3) The release branch is a clean superset: pass, for staging only

- The runner tip is an ancestor of `e2575bb27`.
- Relative to the runner, the release branch touches only `release.py` (+269/−32), `release_prerequisites.py`
  (+1036) and tests. The `a4_*` modules are unchanged, and the branch merges cleanly into main.
- **Its `release.py` is substantially reworked beyond my earlier review.** Historical receipts now bind authority
  to the receipt's release commit (`_committed_at`, `expected=`). `prereg_frozen(expected_builder_sha256=…)` returns
  early, skipping the current-checkout builder and amendment checks. A new `for_lock` path runs the prerequisite
  checks.
- These changes alter the partition-read lock for **every** reader once merged. They need a full independent
  tier-E review at the supersession implementation tip, together with its pins, before that branch lands.
- I checked structure and tests only. I did not read the 1,036-line prerequisite checker in depth.

## (1) Fixes on the runner

| Finding | Fix at `c33271d9a` | Result |
|---|---|---|
| **B1** | New `admit` step runs before llama-server loads. It is the only free-floor check: `max(signed floor, 34 GiB, measured peak + 4 GiB rounded up)`. It refuses a card that already holds a `llama-server` and records co-tenants. Post-load `preflight` and pre-seal checks are isolation-only: the server's `/proc/<pid>/environ` has `CUDA_VISIBLE_DEVICES` equal to the leased UUID; the PID appears exactly once, on the leased UUID; a loopback listener is bound. Fixtures use 49,140 MiB with a 20,000 MiB peak (`test_c3_a4_run.py:289–316, 469–470`) | Closed |
| **B2** | The `/props` settings comparison is gone. `preflight` checks the full argv (now with `-m`, `--host 127.0.0.1`, `--port` equal to the endpoint, `--no-webui`), GGUF, server executable and template digests, `n_ctx` = 32768 and `total_slots` = 1, and stores `/props` verbatim. Requests carry the signed settings. Per-reply `finish_reason`, `reasoning_content` and usage are validated, and malformed envelopes are protocol STOPs. The fixture loads the committed real capture (`d3a_driverfix_20261129/captures/success/props.json`) | Closed |
| **B3** | `predict` and `replay` load admission and run `preflight` **before** `storage.mkdir(attempt-NN)`. Tests assert that a refused admission or preflight leaves `attempt-01` absent (`test_c3_a4_run.py:486–497, 537, 609, 629`). The replay needs its own distinct admission receipt | Closed |
| **B4** | `is_noop` is used in the runner (`a4_run.py`) and checker (`a4_freeze.py:927–928`). Duplicates get model calls and replay. The authorization draft records that duplicates stay outside the label-gated populations because the signed train/dev reader carries no audit labels for them, as for A3/A5 | Closed |
| **B5** | `_builder_primary_dev` calls `gate_input_builder.primary_dev_population` (sweep2, g5 with the signed split SHA, sweep1; no node filter). PRE-SELECT `dev_rows` are all labelled rows of `loaded.primary_dev`, inert included. The isotonic fit stays on non-inert valid-answer rows | Closed |
| m1 | The replay `comparison` text now relies on raw-reply identity | Closed |
| m2 | `_check_runtime_authorization` cross-checks the signed model, server and template fields, admission floor, code commits, A1 digest, `run_id` and measurement pin against the manifest and lease before host or label work. Model and server are pinned to `2959c1b0…` / `1d01aca7…` (`a4_contract.DECIDED_*`) | Closed |
| m3 | The contract requires exactly one `-ctk`/`--cache-type-k` and `-ctv`/`--cache-type-v` `q8_0` | Closed |
| m4 | The peak is a pinned values-free `r1_c3_a4_preflight_measurement/v1` receipt bound in the lease and in the signed note (`preflight_measurement_path`/`_sha256`). `--preflight-peak-mib` must equal it | Closed (see n1) |
| m5 | Realistic fixtures as above | Closed |

## (4) Test claims

**Runner focused suite (my run at `c33271d9a`).** `test_c3_a4_freeze.py`, `test_c3_a4_run.py` and
`test_c3_release.py` give **136 passed, 7 skipped (release-branch tests), 1 failed**.

- The failure is `test_c3_release.py::test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan`.
- It also fails on base `13697601`, where the test file is unchanged. That makes it a **pre-existing** real-PLAN
  failure, not a regression.
- The runner's own record reports 78 to 80 passed and 7 skipped for its narrower selection. That is consistent.

**Release branch (my run at `e2575bb27`).** `test_c3_a4_freeze.py`, `test_c3_release.py` and
`test_c3_release_prerequisites.py`: **118 passed**.

**Full suite.** No matched full-suite comparison for either split tip is committed. `coord/local` @ `a19c7200` still
reports the superseded combined tree, and both worker reviews defer to it. The claim of zero new failures is
**unverified** for `c33271d9a` and `e2575bb27` and must be committed before the merge and the run authorization
(n2).

## New minors

- **n1. No tool or procedure produces the measured-peak receipt.** `validate_measurement` requires a
  `r1_c3_a4_preflight_measurement/v1` receipt with `peak_mib`, the derived floor, the model, server and template
  digests and `checked_utc`, but nothing in `a4_run` writes one. Before the Ada preflight, add a reviewed
  `measure` subcommand, or a Compute-card procedure, that defines how the peak is sampled. It should take the
  server PID's maximum `used_memory` over the load and a fixed set of synthetic or train/dev prompts at the signed
  cap, with no labels, then emit the receipt.
- **n2.** Matched full-suite comparisons against main for both split tips are missing, as described in (4).
- **n3.** The runner's `a4_freeze.secondary_predictions` imports `release_prerequisites`, which exists only on the
  release branch. That fails closed (`ImportError`) and is unreachable before a test release. Note it, or guard it
  with an explicit `A4FreezeError`.
- **n4.** `_builder_primary_dev` gives the sweep2 source no `split_sha256`, so it uses the builder default, while
  `arms_freeze` passes per-source split digests. T0 assignments are the same under v1 and v2, but passing the
  record's split digest for both gate sources would make the identity with A3/A5 explicit.

## (5) What is left before the Ada preflight and the run authorization

| # | Item | Owner |
|---|---|---|
| 1 | Merge the runner branch `c33271d9a` to main after a committed matched full-suite comparison with zero new failure IDs (n2). Fix n1 (measure step) and optionally n3/n4 first; a re-check of only those deltas is enough | Local; coordinator |
| 2 | Values-free Ada preflight at the merged commit: `admit` before load; server start with the pinned argv (fixes the `--port` and absolute `-m` values); the measured-peak receipt (n1); maximum reply length on synthetic or train/dev prompts, which sets `max_tokens` at ≥ 2× (proposed 256); template path and digest (embedded or separate); verbatim `/props` | Compute (coordinator admission) |
| 3 | 6,658-ID roster digest. Compute the A5 roster digest and pass it as `--roster-sha256`; `build-inputs` then verifies it and writes the inputs manifest, whose SHA goes into the note | Compute (host) / Local |
| 4 | Production train/dev dry-run (R2-M2, open) | Compute |
| 5 | Signed run note. `run_id`; `code_commit` (the merged runner); `code_review_commit` (a later review-only commit); `inputs_manifest_sha256`; `template_path`/`_sha256`; `admission_min_free_mib` and `preflight_measurement_path`/`_sha256` from item 2; `signed_utc` | Author; coordinator publishes |
| 6 | Release branch: a full tier-E review at the supersession implementation tip (see §3), the signed supersession with final digests, then merge, all before any test release. This is **not** needed for the A4 run | Reviewer; author; coordinator |

FINAL VERDICT: ACCEPTED WITH MINORS @ c33271d9aa2427ee7c9da63a1f93387adae398bd

Release branch: ACCEPTED WITH MINORS @ e2575bb277600efef8889fb06495bf4962a3f6d2 — accepted only as the staged clean
superset. It is not accepted for merge until a full tier-E review of its reworked reader lock and prerequisite
checker at the supersession implementation tip.
