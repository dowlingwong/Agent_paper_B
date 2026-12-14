# `compute/20261213-10` — D.3c route 1: data-link fix and harness-commit supersession (B-1 fixed; independent review still CHANGES REQUIRED on B-2)

**Task.** `compute/20261213-10` (D.3c engineering smoke), coordinator route ruling of 14 Dec ~13:00
(`origin/coord/coordinator` `a9d851856`): harness accepts exactly one declared top-level `data`
symlink pinned by its data manifest; driver accepts a prior STOP whose harness_commit differs only
through a recorded `pin_supersessions.harness_commit` entry and codes the allowlist.
**Status: CHANGES REQUIRED from independent tier-E review — B-1 fixed and re-checked closed;
B-2 (launch-integration note/tooling hardcoding) remains open for coordinator disposition.
Corrected paper matched suite PASS (0 new FAILED/ERROR ids); harness matched suite still running.
No lease, GPU, model load, sidecar, campaign, release, protected read or attempt 6.**

**Base SHAs at delivery start.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`;
`origin/coord/coordinator` `a9d851856` (route-1 ruling; at resume `d7bddc432` arrived 12:08 UTC);
`origin/coord/compute` `62847c2def4f2c969bcb153a5a006cbcf6ca79c4`.
**Next action stated before the work.** Resume the existing route-1 delivery: verify the running
value-free suite job, obtain independent tier-E review, fix any blocking finding, produce focused
and matched receipts with zero skips / zero new FAILED/ERROR ids, then deliver for tier-E. No lease,
GPU, model or launch.

## Result (five lines)

- **Harness route 1 implemented and B-1 fixed** (`compute-20261214-d3c-data-link` @
  `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`, tree `932aabe52a243091b8e284d0622c6fb8e632e849`;
  base `100dd560a3819853aebe2d366eca581e0bd3014a`): `pin_tree`/`controller_v2_diff` accept exactly
  one top-level `data` symlink to an external target only when the target's `data_manifest.json`
  sha256 equals the pinned manifest and every manifest file hash/size matches; the link stays a link;
  no nested symlink/special/missing/unexpected/tampered file is accepted; when a data pin is supplied
  a missing or non-symlink `data` entry is refused (B-1); the dataset pin is threaded through
  `campaign_v2_diff`, `pin_tree` and `prepare_e1`.
- **Driver route 1 implemented** (`compute-20261214-10-data-link` @
  `6cfa88bf8e66f50972851a72717f9cf3fb72c59f`, base `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`):
  `pin_supersessions` allowlist is exactly `{sidecar, worker_runtime, harness_commit}`, `plan_row`
  must be `R1-…`; a prior STOP/summary/run record may have a different harness commit only when
  `harness_commit` is listed with exact from/to and the launch harness descends from it
  (`git merge-base --is-ancestor` in the runtime harness checkout); `d3c_runner` passes the dataset
  manifest pin only when the staged node has a top-level `data` symlink.
- **Focused lanes: 0 skips.** On the original harness tip `fe04114` (TASL-2) 12 focused lanes total
  **207 passed, 0 failed, 0 skipped**; after B-1 on `51c4a16` the harness C1 lane passed **68/68**
  locally (Mac venv) and the reviewer independently reproduced 68/68 plus paper focused
  `test_d3c_runner.py` + `test_d3c_smoke.py` **75 passed, 1 Linux-only skip**.
- **Paper matched suite corrected PASS; harness suite still running.** Original job
  `d3c-route1-suites-20261214a` completed paper base/tip with 2 new IDs, both diagnosed as
  environment/flake (below), and is still running the harness full suite (long CPU `test_synthetic_smoke`).
  Corrected paper-tip rerun `d3c-route1-paper-tip-b-20261214a` finished DONE 2026-12-14T12:26:40Z,
  EXIT_CODE=0: base 58 failed/6 errors/5,959 passed/145 skipped; tip 58 failed/6 errors/6,367
  passed/140 skipped; **new FAILED/ERROR ids `[]`, missing `[]`** (`corrected-paper-compare.json`).
  B-1 changed harness files after these jobs started, so harness matched receipts still need a
  rerun at `51c4a16` (or the next driver commit after the B-2 ruling).
- **Independent review: CHANGES REQUIRED** (`review-20261214-route1` @
  `0f32d7fa3296f5343a0876cda93c63a761c9291b`; `REVIEW.md` sha256
  `6498f899e8ea927707bb4e1d62a26a7a77f7a2ba8459a1a18fdfc690de859531`). **B-1 CLOSED; B-2 open.**

## Blocking issue B-2 (open, requires coordinator disposition)

Route 1 cannot yet be launched with the new harness commit because unchanged driver/tooling still
pin the old harness `100dd560a3819853aebe2d366eca581e0bd3014a`:

1. `r1/c3/d3c_smoke.py` `validate_bindings` still requires
   `spec.harness_commit == note["harness_commit"]`; the signed note binds `100dd560…`. A launch spec
   with `fe04114…`/`51c4a16…` therefore STOPs unless the addendum's `pin_supersessions.harness_commit`
   is honoured here too (or the note is superseded/re-signed).
2. `r1/c3/d3c_smoke.py` `_validate_matched_suite_receipt` hardcodes the launch fixture lane and
   `outputs.launch_harness_commit` to `100dd560…` (static lane `0af0a49c…`); `r1/tests/test_d3c_smoke_harness.py`
   and `r1/tests/test_d3c_smoke.py` fixture data also hardcode `100dd560…`.
3. `tools/d3c_final_fixture_receipt.py` hardcodes `LAUNCH_HARNESS = 100dd560…` and refuses any other
   harness; `r1/tests/test_d3c_final_fixture_receipt.py` module-skips unless the harness HEAD is
   `100dd560…`. A final-fixture receipt for the new harness cannot be generated without updating
   these files/tests (and the launch commit will need new receipts).

**No code was changed for B-2.** The route ruling asked for a minimal prior-attempt/allowlist change;
resolving B-2 touches launch pin/time-management contracts and signed-note/PLAN supersession, so it is
routed to the coordinator for a follow-up ruling before any launch-06 preparation. No attempt 6.

## What changed

### Harness — `compute-20261214-d3c-data-link` (`3 files` over base `100dd560`)

| File | Change |
|---|---|
| `src/autoresearch/trackg/controller_v2_diff.py` | `_SHA256_RE`; `_validate_declared_data_link` validates the single top-level `data` symlink target (outside pinned tree, regular `data_manifest.json`, pinned manifest sha256, parsed files map, every path/size/sha256, recursive walk refuses nested symlinks/special files, rejects missing/unexpected files); `_tree_manifest` accepts the declared link only when `data_manifest_sha256` is supplied, otherwise old escaping refusal applies; **B-1:** after the walk, if a data pin is supplied and top-level `data` is missing or not a symlink, refuse; `TreeSnapshot` carries the pin and re-verifies with it; `pin_tree`/`prepare_e1` thread it. |
| `src/autoresearch/trackg/campaign_v2_diff.py` | `data_manifest_sha256` option threaded to every `pin_tree` call (private execution copy, incumbent, base result, prepared E1, promoted candidate). |
| `tests/trackg/test_trackg_d3c_c1.py` | Positive accepted-link test; refusal tests for a second escaping link, nested escaping link, nested link inside target, manifest pin mismatch, tampered target file, missing/extra target files, **missing/non-symlink data (B-1)**, **symlink into tree (B-1)**. |

Commits: `fe04114254b839a9160ea8b80d9803b6cad10814` (initial), `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`
(B-1 fix), tree `932aabe52a243091b8e284d0622c6fb8e632e849`.
Final file sha256: `campaign_v2_diff.py` `2abe6e06905c74a81372ceab8fddfcb60df5e6e7b8e867af90dfa0a433e57b74`;
`controller_v2_diff.py` `3be5418ab4edc8d5ea0757ed06ca315b8f9925f0126aa669bfac1815cb747f6d`;
`tests/trackg/test_trackg_d3c_c1.py` `8e3e7872952a014b328c2035432d7c7bfe25fc914fcd29d83af8e0eade88c27c`.
Pushed to `origin` (`autoresearch_harness`).

### Paper driver — `compute-20261214-10-data-link` (`4 files, +212/−17`)

| File | Change |
|---|---|
| `r1/c3/d3c_smoke.py` | `PIN_SUPERSESSION_KEYS = {sidecar, worker_runtime, harness_commit}`, `PLAN_ROW` format; `_pin_supersessions` enforces allowlist/format and 40-hex harness commits; `_check_pin_supersessions` takes `spec` and checks `harness_commit.to_sha256 == spec.harness_commit`; `_validate_prior_attempts(..., harness_root=...)` verifies descendant ancestry via `git merge-base --is-ancestor`, accepts a prior STOP/summary/run record's `harness_commit` only if equal to spec or the recorded supersession `from`; `run_smoke` passes `runtime["harness_root"]`. |
| `r1/c3/d3c_runner.py` | Passes `data_manifest_sha256=launch.pins["dataset"]` into the harness `run_v2_diff_campaign` kwargs only when `(node_dir / "data").is_symlink()`. |
| `r1/tests/test_d3c_smoke.py` | Five regression tests: recorded ancestor harness supersession PASS, unrecorded harness difference STOP, non-ancestor/missing harness_root STOP, completed run-record harness check, allowlist/plan-row/harness-to mismatch checks. |
| `r1/tests/test_d3c_runner.py` | Dataset manifest pin passed only for declared data link; absent for ordinary nodes. |

Commit `6cfa88bf8e66f50972851a72717f9cf3fb72c59f`, tree `1beb3af7d18bdd8ac9fd8fd4febce5cadda02417`.
File sha256: `d3c_smoke.py` `d230a55bb78d5e20969be7a899e67e6df7e73855f5045e6f8c2e01d7f5ff0121`
(supersedes `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525`);
`d3c_runner.py` `01dbac1380350e405aeccb9c6707a2ccd800a24c387888916e2b30ee3fabecd0`
(supersedes `e71b294856151965b3049bd7af8be1b5be539cf46c141a1f349296d07cdcc375`);
`test_d3c_smoke.py` `1665a34810a2adaae72a970b2a4f6451211e46037542268e586b1084b5a5bbd9`;
`test_d3c_runner.py` `2b1f42b13cf27f9556de42167b48c93b7b544800d63f0cd8bc0fcbb61c0ea2f5`.
Pushed to `origin` (`Agent_paper_B`).

## Tests

Focused lanes on TASL-2 (Python 3.12.16, NumPy 2.4.4, original harness `fe04114`, `PYTHONDONTWRITEBYTECODE=1`,
`pytest -q -p no:cacheprovider -rfE`), all zero skips: fixture-static 5, fixture-launch-new 1,
fixture-launch-old 1, final-fixture-old 8, feature-bytes 18, audit-readiness 12, smoke-driver 56,
smoke-runner 20, harness-c1 66, harness-integration 16, noise-floor 2, t0-identity 2 =
**207 passed, 0 failed, 0 skipped**. After B-1 (`51c4a16`) harness `test_trackg_d3c_c1.py` = **68 passed**
locally (reproduced by reviewer). Independent reviewer also ran paper
`test_d3c_runner.py` + `test_d3c_smoke.py` = **75 passed, 1 Linux-only skip** at paper tip.
New harness tests fail on base (7 failed, reviewer); new driver tests fail on base (5 failed, reviewer).

### Full suites

- Original job `d3c-route1-suites-20261214a` (TASL-2; interpreter Python 3.12.16 / NumPy 2.4.4):
  - paper base `8d7b1a3e`: 58 failed, 6 errors, 5,959 passed, 145 skipped, 28 warnings, 71 subtests.
  - paper tip `6cfa88bf8` (harness `fe04114`): 60 failed, 6 errors, 6,365 passed, 140 skipped,
    28 warnings, 71 subtests. **2 new IDs vs base, both diagnosed as environment/flake:**
    (a) `r1/tests/test_c3_release_prerequisites.py::test_actual_signed_c1_row_and_committed_receipt_shape`
    failed because the fresh clone lacked the `origin/c1-chain-checkout-20261210` remote ref;
    after fetching that pre-existing branch ref (commit `3c5d359779cd903bf1a280ca828fec8743137e49`) the
    test passed (1 passed in 0.61 s) with no code/tree change.
    (b) `r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process` failed with the
    documented fork/exec race (`IndexError` empty `/proc/<pid>/cmdline`; PLAN
    R1-D3C-M9-RACE-EXCLUSION: 17/20 at base, 19/20 at tip); 5/5 targeted reruns passed just now.
  - corrected paper-tip rerun `d3c-route1-paper-tip-b-20261214a` **DONE `2026-12-14T12:26:40Z`, EXIT_CODE=0**: base `8d7b1a3e` 58 failed/6 errors/5,959 passed/145 skipped; tip `6cfa88bf8` (tree `1beb3af7…`, harness `fe04114`) **58 failed/6 errors/6,367 passed/140 skipped**; **new FAILED/ERROR ids `[]`, missing `[]`** (`evidence/corrected-paper-compare.json` sha256 `a0fa98984bd1fb7aa6d900f1622d969dd5d9157f425e387345f630d86b690b26`). This is the clean paper matched-suite receipt.
  - harness base/tip full suites **running at report time** in the original job
    (`test_synthetic_smoke` CPU training is long). B-1 changed harness after the job's clones were
    made, so this harness suite covers `fe04114`, not final `51c4a16`; a rerun at `51c4a16` is required
    next round. No harness matched-suite receipt is claimed complete in this report.

## Independent review

Reviewer `reviewer-route1` (fresh agent; wrote no code), branch **`review-20261214-route1`** @ `0f32d7fa3296f5343a0876cda93c63a761c9291b`
(pushed to `origin`), `REVIEW.md` sha256 `6498f899e8ea927707bb4e1d62a26a7a77f7a2ba8459a1a18fdfc690de859531`.
Verdict: **CHANGES REQUIRED**, solely B-2. B-1 was confirmed closed after re-check on `51c4a16`
(harness C1 68 passed; scratch probes refuse missing `data`, non-symlink `data/`, and symlink into
the tree). B-2 remains open as detailed above.

## Pins for the next change set / addendum G

Only pinned paper files changed: `r1/c3/d3c_smoke.py` and `r1/c3/d3c_runner.py`.
Only pinned harness files changed: `campaign_v2_diff.py` and `controller_v2_diff.py`.
Canonical pin-map digests from runtime-05 with the new hashes:
`paper_file_pins_sha256` `7962155e8c01cf8d9d0ac348a243f96907b9afef5f495c91a4efe1303185ef6c`
(old `2a286481…`); `harness_file_pins_sha256`
`9b389949e9c219824cc0ecd06b17045a84c7073be7a4d918c9162fdbb810194d` (old `77475347…`).
New driver pin `d230a55bb78d5e20969be7a899e67e6df7e73855f5045e6f8c2e01d7f5ff0121`.
New harness commit `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` (tree `932aabe5…`).
These will change again if B-2 requires further driver/tool changes. Any addendum G needs
`pin_supersessions.harness_commit = {from 100dd560a3819853aebe2d366eca581e0bd3014a, to 51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09, plan_row <published R1 row>}`
and the coordinator's harness/driver supersession rows before launch-06 preparation.

## Evidence

| Item | Value |
|---|---|
| Paper code branch / tip / tree | `compute-20261214-10-data-link` @ `6cfa88bf8e66f50972851a72717f9cf3fb72c59f` / `1beb3af7d18bdd8ac9fd8fd4febce5cadda02417` |
| Harness branch / tip / tree | `compute-20261214-d3c-data-link` @ `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` / `932aabe52a243091b8e284d0622c6fb8e632e849` |
| Previous paper base | `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5` |
| Previous harness base | `100dd560a3819853aebe2d366eca581e0bd3014a` |
| Review branch / tip | `review-20261214-route1` @ `0f32d7fa3296f5343a0876cda93c63a761c9291b` (pushed) |
| `REVIEW.md` sha256 | `6498f899e8ea927707bb4e1d62a26a7a77f7a2ba8459a1a18fdfc690de859531` |
| Review verdict | **CHANGES REQUIRED** (B-1 closed; B-2 open) |
| Original remote job | `d3c-route1-suites-20261214a` (TASL-2, tmux session same name, pane pid 2206636; root `/home/dowling/r1_tracks/d3c_route1_suites_20261214a`; script sha256 `5378024182a405338b59cc9e770fb44bbd6e30f1e70c19ac7c4018fa2c31a2f3`; journal submitted `2026-12-14T11:54:43Z`) — **running** |
| Corrected remote job | `d3c-route1-paper-tip-b-20261214a` (TASL-2, pane %15 pid 2317412; root `/home/dowling/r1_tracks/d3c_route1_paper_tip_b_20261214a`; script sha256 `eb1cf88bd95b036732444143d70d3b1819db9653b0d5655a95f2dfa30d4f6c70`; journal submitted `2026-12-14T12:16Z`) — **DONE 2026-12-14T12:26:40Z, EXIT_CODE=0** |
| Evidence directory | `reports/20261214-10-route1-data-link/evidence/` |
| Evidence seal | `SHA256SUMS` `30349aaac8e1ae9732b25031a3b7658789ac06f8bec709d70bf20a21d00a6ee5` |

## Decided alone

Resumed the inherited route-1 delivery without re-submitting the original suite job; fixed the
reviewer's B-1 fail-open finding on a new harness commit and reran the harness focused lane (68
passed); created one corrected paper-tip rerun because the fresh clone lacked only the pre-existing
`origin/c1-chain-checkout-20261210` remote ref; did not change B-2 tooling or the signed note;
kept all prior attempts/worktrees untouched; no lease/GPU/model/campaign.

## Idle, running elsewhere and blocked

- **Running elsewhere:** `d3c-route1-suites-20261214a` (original paper base/tip done, harness full
  suite still in long `test_synthetic_smoke`). Corrected `d3c-route1-paper-tip-b-20261214a` finished
  DONE 12:26:40Z (see above). Do not resubmit the running harness suite. No GPU lease is held.
- **Idle:** TASL-7 (no server/proposer), Ada (no Paper B job), deepthought/ETP (no Paper B job;
  foreign job untouched), TASL-2 GPU (no Paper B GPU job).
- **Blocked:** `compute/20261213-10` launch-06 waits on coordinator disposition of B-2 (signed-note
  harness pin / tooling updates), published pin-supersession rows and a clean matched receipt at the
  final harness commit; `compute/20261213-13` Ada service half still waits on the unsigned declaration
  pins and Local's accepted runner, no pilot campaign. Stale boot items `compute/20261126-00`,
  `compute/20261126-04` (kit c1) and G.1b remain superseded; nothing to apply.

## What the next round should check

1. `origin/coord/coordinator` for the coordinator's B-2 ruling / any follow-up card or published
   supersession rows; do not start launch-06 before B-2 is resolved and launch commit/addendum G
   are published. No attempt 6.
2. Collect the terminal state of the still-running harness full suite `d3c-route1-suites-20261214a`
   (do not duplicate it); rerun the harness focused/full matched suites (and paper matched suite if
   needed) at final harness commit `51c4a16` or its successor, with `origin/c1-chain-checkout-20261210`
   ref present, and report clean receipts. Corrected paper matched suite already has 0 new IDs.
3. `compute/20261213-13` Ada dependencies and occupancy; no pilot campaign.
4. Standing pool watch; foreign jobs untouched.

Branch: `compute-report-20261214-10-route1`.
