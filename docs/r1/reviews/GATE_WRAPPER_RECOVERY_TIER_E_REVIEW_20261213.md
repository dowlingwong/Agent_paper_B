# Tier-E review: gate-wrapper recovery (local/20261213-01)

**Reviewer.** Claude, independent coordinator-side tier-E reviewer. I did not write the candidate.
**Reviewed.** Branch `local-20261213-01-gate-wrapper-recovery` @ `80a31224eac803a97f918b3f929c6e0e6f115d97`
(base `cc27302671d83bd8e6fde7ea0e3687c641b026cf`, which branches from main `70ba7fce`), and the worker review
`review-20261213-01-gate-wrapper-recovery` @ `2fe6f034` (ACCEPTED). The fixes reviewed are fixes 1–4 of my
earlier review `796e62ca`. The execution authority is published main `9e44891c`, PLAN §10 "13 December 2026 (a)".
**Mode.** I worked in separate worktrees under `~/.paperb-coordinator/rev-gate-20261213/`:
`branch`, `merge` (a local, unpushed merge of the branch onto `origin/main` `9e44891c`), `mainbase` and `review`.
I opened no label, evaluation, prediction, gate-input, gate-statistic, C1-rate or A4-score value. I hashed the
three committed test receipts as blobs and did not parse them. The only production-path call was the
values-free `_release_record()` probe, together with `release_row` in reading mode and the supersession,
release-pin and prereg checks. I touched no server and read no credential.

## Verdict

**ACCEPTED WITH MINORS.** The code change is correct and safe to merge. It touches only the unpinned wrapper,
its tests and docs. Every check it adds is stricter than before. It fixes the blocking split defect on the
real published rows.

The **plan is not yet a complete one-operator runbook.** The execution card has to close seven items before it
is issued (§7). None of them needs a code change. I also recommend four small code hardenings (§6). They
would turn procedural rules into refusals, and the coordinator can schedule them before or after merge.

## 1. Fix 1 — per-tier split (PASS)

`d3_gate_output.py:42,127-139,163-164,201-202,212,237`:

- Cross-tier equality now covers `arms_frozen_path` and the four `BUILD_PINS`, but not the split.
- The rows must bind T0 = P3 v1 `b5967dd7…` and T1 = P3 v2 `4dd46796…`.
- The v2 T0 assignment must equal the v1 T0 assignment. Both files are loaded through `p3_split.load_pinned`.
- The record split must be `SPLIT_FILES[2]`.
- G.5 must bind v2.
- `build.json` (schema `/v2`) records both splits.

`test_release_record_accepts_real_t0_v1_t1_v2_rows` calls the real `_release_record()` with no stub.

I ran a values-free probe on the merge. `HEAD` was `4b7d922f`, `origin/main` was `9e44891c`, and the environment
was the worker venv (Python 3.11.5, NumPy 2.4.4, SciPy 1.17.1):

| Check | Result |
|---|---|
| `_release_record()` | PASS (record split = v2, returned T0 row split = v1) |
| `release.release_row('T0','test')` | PASS, `R1-S2-LABELS-TEST-RELEASE`, split `b5967dd7` |
| `release.release_row('T1','test')` | PASS, `R1-T1-LABELS-TEST-RELEASE`, split `4dd46796` |
| `a4_freeze.check_supersession()` | PASS |
| `a4_freeze.release_pin_allowed()` | PASS (returns the supersession dict) |
| `release.prereg_frozen()` | PASS |

**Docs-only descendant.** Main moved from `70ba7fce` to `9e44891c`. The diff `70ba7fce..9e44891c` touches only
`canon/`, `docs/`, `papers/`, `README.md` and `coordinator.md`. It changes no file under `r1/`, `sweep2/` or `tools/`.
The wrapper never compares `HEAD` or `origin/main` with `70ba7fce`. It reads PLAN from `HEAD` and from
`refs/remotes/origin/main` and checks the unique author rows. The probe passed with `HEAD` ≠ `origin/main` ≠ `70ba7fce`.
Plan §2's "descending from `70ba7fce`" condition, which keeps the pinned files and C1 dependencies unchanged, holds for `9e44891c`.

## 2. Fix 2 — single read (PASS, with procedural residue)

**Code.**

- `capture` calls `_fetch_origin()` (`:305`) before the local-directory check (`:308`) and before the
  published-path `ls-tree` (`:311`).
- A failed fetch is a `CalledProcessError`. `main` reports it and returns 1 before any write.
- All capture writes use `mkdir(exist_ok=False)`, `open("x")` or `open("xb")`.

**Plan.** §3.4 now carries the mandatory operator rules from my §1.2: one host and one checkout, no direct
`r1.c3.gate`/`_point`/`evaluate`/`_point_utilities` call, `primary` first, no move or delete, publication before
the next capture, no step-5 peek, and an exclusive shared `ATTEMPT.json`.

**Their synthetic tests.** These cover a partial staging write, which is preserved and makes a second
`stage_inputs` refuse. They cover fetch before the published check, and a second checkout after publication,
which is refused.

**My adversarial variants.** I ran them on the merge with the repository's own fixtures. They are kept in the
scratchpad and not committed. **6/6 behaved as stated below.**

| # | Variant | Observed | Assessment |
|---|---|---|---|
| A | `capture dup_secondary` before any `primary` | succeeds | Order is procedural only (minor M1) |
| B | second checkout, primary captured but not yet published | runs the gate again | Procedural only, as already disclosed. The card must enforce one checkout and immediate publication |
| C | `stage_inputs` with arbitrary prediction contents and the constant pins | accepted; `build.json.predictions` echoes the constants | Wrapper does not hash predictions (M2). The template does |
| D | `receipt_pins[*].path` = the committed repository copy itself | accepted | The host partition receipt is not bound by the wrapper (M3). The template binds it by literal paths |
| E | `KeyboardInterrupt` inside `gate.main` mid-write | partial dir kept; retry → `FileExistsError` | Correct |
| F | `git fetch` fails | exit 1, no capture dir | Correct |

## 3. Fix 3 — receipt and prediction binding (PASS, two minors)

**Receipt checks.** `_verify_receipts` (`:93-113`) checks three things before the builder runs:

- the key set is exactly sweep1/sweep2/g5;
- the supplied sha equals the plan pin, the file bytes hash to that pin, and `source`/`stage` = `<source>`/`test`;
- the bytes equal the committed `docs/r1/reports/release_20261212/RECEIPT_*_test.json` at `HEAD`.

`stage_inputs` calls it after `_release_record` and before `gate_input_builder.runs` (`:194-196`). The template
in plan §3.3 calls it again before `builder_source`.

**Committed receipts.** On `origin/main`, `shasum -a 256` of the three committed files gives `5cdc1989…6248`
(sweep1), `ac08fce0…56be` (sweep2) and `18f2fb90…2465` (g5). These equal the wrapper `RECEIPT_PINS`, the
plan §3.2 values and PLAN row `R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH`.

**Prediction pins.** `PREDICTION_PINS` A3 `ba72b524…` and A5 `662991fa…` equal the arms-frozen record's
`arms.{A3,A5}.predictions.sha256`. I parsed the docs record only.

**`build.json`.** It records the receipts and the predictions, and `_build_receipt` (`:237-241`) refuses any
other value.

Minors M2 and M3 are in §6.

## 4. Fix 4 minors and pinned files (PASS)

- The plan §7 wrapper hash is now the full 64 characters: `2973deb8…1eb9`, which equals `shasum` of the candidate
  wrapper. The tests hash `28474605…e5e9` matches.
- The worker review is current: `2fe6f034` reviews `80a31224`.
- §2 requires a fetch of `origin/c1-chain-checkout-20261210` on the gate host.
- §3.1 step 2 spells out the step-5 handoff: move aside, pull, rehash.
- §4.3 remedy A carries all four of my conditions: restore `dataset.py`/`audit.py`, use a side branch only,
  require a replacement chain receipt equal to attempt-06 except `code_bindings`, and use the new row
  `R1-C1-CHAIN-REBIND`.
- §3.1 adds the step-7 scope line.
- §3.4 describes the statistical-STOP stderr.
- **Pinned files.** All 11 supersession-pinned files have identical blob ids on `origin/main`, the branch and the
  merge: `r1/c3/{gate,gate_input_builder,labels,arms_freeze,arms_constants,fold_analysis,release,release_prerequisites,a4_freeze,a4_contract}.py`
  and `r1/c3/train/sft_data.py`. Their effective hashes are `gate a3f7d002`, `builder 0feed789` and `release df803881`.
- **Diff scope.** The diff from `origin/main` to the merge touches exactly three non-doc files:
  `r1/c3/d3_gate_output.py`, `r1/tests/test_d3_gate_output.py` and `r1/tests/test_gate_c1_read_prep.py`.
- **Evidence and code tip.** `gate_c1_read_prep_20261212/SHA256SUMS` verifies all 37 entries.
  `dc1f709a..80a31224` is documentation and evidence only, so the worker's matched-suite tip is the code tip.

## 5. Merge simulation and tests (on the local merge `4b7d922f`)

Settings: worker venv, fresh `TMPDIR`, no `PYTHONPATH`, single-threaded BLAS, and
`AR_HARNESS_ROOT=~/.paperb-coordinator/harness9b`.

| Lane | Result |
|---|---|
| `test_d3_gate_output.py` + `test_gate_c1_read_prep.py` | **44 passed, 0 skipped, 0 failed** |
| Release-parser refusals (`test_c3_release.py -k 'release_row_and_freeze_refusals or test_row_text_round_trips or test_test_release_row_matches_the_review_clause_literally'`) | **29 passed, 31 deselected, 0 skipped** |
| Earlier 36-test guard lane (exact command in `synthetic_guard_tests.txt`) | **36 passed, 0 skipped** |
| `python3.11 -B -m pytest -q -p no:cacheprovider r1/tests/test_d3_gate_output.py` with system Python (NumPy 1.24.3) | 27 passed, 9 failed. All 9 are the gate's own `GateStop: NumPy 1.24.3 is not the pinned NumPy 2.4.4`. This is expected and is not a defect. |
| Full `r1/tests`, `origin/main` `9e44891c` vs merge (worker command; the two trees ran concurrently, each with a fresh `TMPDIR`) | main **87 failed / 5,604 passed / 179 skipped / 28 errors** (115 IDs); merge **86 failed / 5,633 passed / 179 skipped / 28 errors** (114 IDs). The diff is one merge-only ID, `test_t1_tasl_chain.py::test_the_seven_node_row_assembles_across_the_three_notes`, and two main-only IDs, `test_t1_g5_job.py::test_job_stops_and_refusals` and `test_t1_tasl_crosscheck.py::test_short_job_on_tasl7_then_compare_with_the_g1b_tasl2_attempt`. Rerun serially, twice on each tree, **all three pass on both**. They are load-dependent flakes from the concurrent run, not regressions. After that, the merge has **0 new failing IDs**. The +29 passes are the new wrapper tests and the two flakes. |

## 6. Minors (non-blocking; recommended before the card if cheap, otherwise covered by card rules)

- **M1 — order guard** (`d3_gate_output.py:301-312`). In `capture`, for `run != "primary"`, refuse unless
  `ls-tree origin/main CAPTURE_ROOT/primary` is non-empty, using the same post-fetch ref. This makes
  "primary first, published before the next capture" a refusal rather than a rule (variant A).
- **M2 — hash predictions in the wrapper** (`:116-124`). `_prediction_hashes` compares operator-supplied digests
  with constants and never sees file bytes, so `build.json.predictions` is a constant echo (variant C).
  Prefer `stage_inputs(..., prediction_files={arm: path})`: the wrapper reads the bytes, hashes them against
  `PREDICTION_PINS` and the arms-frozen record, and loads `["predictions"]` itself. Until then, the docstring
  (`:3-6,187-189`) and plan §3.3/§3.4 overstate this, because the template does the hashing.
- **M3 — bind the receipt path to the source root** (`:103`). Require
  `Path(path) == Path(release_root)/source/"test"/"RECEIPT.json"` and refuse any path under `REPO`. Otherwise the
  committed copy satisfies the check (variant D). `builder_source` is pinned and takes no `receipt_sha256`, so the
  wrapper should take the release roots and call `builder_source` itself, or at least receive the roots.
- **M4 — step-5 published-path guard** (`:191-193`). `stage_inputs` neither fetches nor checks
  `origin/main:STAGING_ROOT`. A checkout behind main could build a second step-5 export, and that build reads
  the test labels. Mirror `capture`: fetch, then refuse if the path exists on published main.
- **M5 — stale plan text.**
  - The header (`:3-5`) still says base `70ba7fce`.
  - §3.2 (`:96-99`) says the receipts "are to be committed". They are on main `9e44891c`.
  - §3.2 should cite `R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH` as the binding for "exactly these three receipts".
  - The step-7 line should name `R1-A4-CALIBRATION-DISCLOSURE` for A4.
- **M6 — `build.json` does not record the host receipt paths.** It records only the repository copy paths.
  Put them in `ATTEMPT.json`, which the plan already lists.

## 7. Is the plan executable by one operator? Not yet — the card must close these

The plan already has the following right:

- the entry points and the order primary → dup_secondary → wdbc_sensitivity (§3.1);
- the capture paths (§3.4 table);
- what is printed: nothing on success; on a statistical STOP, the STOP reason on stderr, which may name nodes
  and eligibility labels, as preregistered;
- the STOP classes.

Gaps:

1. **Conflict with `R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS`.** Plan §3.4 (`:221-223`) says an input refusal "is
   fixed and repeated". The 13 Dec (a) author row says: "From this row on, any refusal, including an operator
   invocation error, is a STOP". The card must state that every refusal, from `stage_inputs`, `capture` or
   `utility` (including a fetch failure or a template `SystemExit`), is a STOP that is reported. Any repeat needs
   a new coordinator line, and a new author line if a statistic may have been computed.
2. **Step-6 publication mechanics.**
   - The rules say never to move a capture directory, but `utility` → `_committed_capture` → `release._committed`
     needs every capture in the checkout's `HEAD`. A `git pull` over untracked capture directories fails.
   - The card must give the exact commands. For example, after each capture: `git add
     results/r1/evidence/d8_gate_step6/<run>`, `git commit`, then push to a named transfer branch. The coordinator
     verifies hashes only and fast-forwards main. The operator then runs `git fetch` and checks that `HEAD` equals
     the published commit before the next capture.
   - The same route applies to step 5, which avoids the move-aside, and to the utility.
3. **Hash-only publication checklist (`R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH`).** List exactly what the coordinator
   checks without opening content:
   - **Step 5:** the commit touches only `results/r1/evidence/d8_gate_step5/{primary,dup_secondary,wdbc_sensitivity,build.json}`.
     `sha256(<run>.json)` equals `build.json.inputs[run]`, and `build.json` pins/receipts/predictions equal the plan
     constants. Compare keys and hashes only, and never open `build.json.reports`.
   - **Step 6:** `shasum -c SHA256SUMS` passes in each capture dir, `sha256(input.json)` equals `build.json.inputs[run]`,
     and the file set is exactly the one in §3.4.
   - **Utility:** `shasum -c SHA256SUMS` passes.
   - The card must also say who first opens `gate_report.json` after publication, and that Compute does not.
4. **Host and paths.** Name the single gate host and checkout path. Replace `<staged-g5-release-root>`, and give the
   copy command and the source/destination hash record for staging G.5 from TASL-2 (§3.2 row). Give the exact
   `$PY` and the exact `git rev-parse` checks: `HEAD` equals the published main containing this merge, and the
   wrapper sha is `2973deb819d48171d31d6702e9eb90687c128587ea617b0932410119309c1eb9`.
5. **`ATTEMPT.json` exclusive creation.** Give a concrete command, for example
   `python -c 'open(P,"x")'` or `set -C; : > P`, plus its directory. "A second creator is refused" needs a mechanism.
6. **Values-free preflight of the receipt parse.** Before staging, run `d3_gate_output._verify_receipts` against
   the host receipt paths and print only PASS/FAIL. The receipts are parsed with the strict `_json` (no NaN,
   no duplicate keys), and under gap 1 a parse refusal at staging costs a STOP round-trip.
7. **Proof checks.** Record the proof checks and spot checks under `R1-MINSUB-CHOICES`/`R1-PROOF-POLICY`, which
   plan §1 lists as remaining.

## 8. Merge and dispatch

**Merge.** It is safe to merge `80a31224` to main now. The merge is clean, adds no new failing test IDs (§5), and
leaves the pinned files unchanged. Per my earlier §2, disclose in the digest that the read path changed after the
release. The merge itself needs no author line (`R1-AUTONOMY` (2) level 1, unpinned file).

**Preconditions for issuing the gate execution card.**

1. This branch is merged to main, and the card pins that main commit and wrapper sha `2973deb8…1eb9`.
2. The card closes §7 items 1–7, in particular "any refusal is a STOP" and the exact commit/push route for steps 5, 6 and utility.
3. Proof checks are recorded (§7.7).
4. The G.5 test partition and the frozen A3/A5 artefacts are staged to the named host and rehashed. The receipt
   preflight (§7.6) gives PASS.
5. Optionally, M1–M4 are landed with a short re-review and a focused-test rerun. If they are not landed, the card
   states the corresponding procedural rules verbatim.

FINAL VERDICT: ACCEPTED WITH MINORS @ 80a31224eac803a97f918b3f929c6e0e6f115d97

## Re-check 13 Dec — minors M1–M5 (`local-20261213-10-gate-wrapper-minors`)

**Reviewed.** Branch tip `2b85e8d499f77940aeaa30bbe30c1dee1e880758`. The code tip is `62c3ef44` and the suite
code tip is `27945454`; the later commits are docs and evidence only. Base main is `bc28e7230`. Wrapper
`d3_gate_output.py` = `bb4998f1323ebfc23016875c2cdcd5c85ee8025ebb0f5b484d5a5a834472ecc6`, tests =
`337cb298…2550`. The worker review `4bfbbe5c` is ACCEPTED, and report `e5fb27e93` is on `coord/local`.

I built a local, unpushed merge onto `origin/main` `28fdef104` (merge `d783d03e`). Same mode and rules as
above: synthetic fixtures plus the values-free authority calls only.

**Main delta.** `bc28e7230..28fdef104` adds the inert batch modules (`r1/batch/*`, `r1/c3/batch.py`,
`r1/tests/test_batch_*`) and docs. The gate path does not import any of them. None of them is one of the 11
pinned files or one of the ten C1 `_code_bindings` files (`c1_rates.py:160-164` is a fixed list).

### Verification

| Item | Result |
|---|---|
| **M1** (`:334-337`) | `capture(run≠primary)` refuses unless `origin/main` holds `d8_gate_step6/primary` after the fetch. Probe A1 (no primary) and probe A2 (primary captured locally but unpublished) both refuse, with no capture dir written. |
| **M2** (`:127-143`) | `stage_inputs(..., prediction_files=...)` reads the bytes and hashes them against `PREDICTION_PINS` before the builder runs. It applies a strict `_json` parse, which refuses NaN (probe C3); both writers use `allow_nan=False`. Schemas checked: A3 `{schema, arm, predictions}` (written by `arms_freeze.py:474`), A5 `{schema, predictions}` (written by `p4_predict_only.py:378`). The builder receives exactly the file's `predictions` (C1). Tampered bytes are refused before the builder (C2). `build.json.predictions` is now a hash of the file. |
| **M3** (`:93-124`) | Each host path must be absolute and must resolve to `<release_root>/<source>/test/RECEIPT.json`. It must not resolve inside `REPO`, and it must hash-match both the pin and the committed copy. The committed copy used as the host path is refused (D1). A symlink from the declared root into the repository is refused (D2). A relative root, or a root that does not match the path, is refused (D3). |
| **M4** (`:209-216`) | `stage_inputs` fetches first, then checks local and then published `STAGING_ROOT`. A published-but-locally-absent step 5 is refused before `_release_record` or the builder (G). A fetch failure is refused with nothing written (F). |
| **M5** (plan) | The plan now states that any refusal is a STOP (`R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS`). It gives a commit → push to a transfer branch → coordinator fast-forward → fetch → `HEAD==origin/main` route, with no move and no pull over untracked captures. I confirmed that none of the step-5/step-6/utility paths is git-ignored. It adds the exclusive `open("x")` `ATTEMPT.json`, the hash-only checks for each push, "the coordinator's reviewer first opens `gate_report.json`", and stale text fixed. |
| Earlier variants | Interruption inside `gate.main` and a partial `stage_inputs` both leave the scene, and the retry is refused (E, E2). A second checkout *before* primary publication still runs (B). This residue is procedural by design and is covered by the one-host/one-checkout and immediate-publication rules. |
| Adversarial probes | **14/14 behaved as stated** (scratch file, not committed). |
| Pinned files | All 11 have identical blobs on `9e44891c`, `28fdef104`, `2b85e8d4` and the merge. The diff touches only the wrapper and its tests among non-docs files. |
| Authority (on the merge) | `_release_record()` PASS (record v2, T0 row v1). `release_row` T0 PASS (`b5967dd7`) and T1 PASS (`4dd46796`). `check_supersession`, `release_pin_allowed` and `prereg_frozen` PASS. |
| Focused tests (gate-prep venv, NumPy 2.4.4) | `test_d3_gate_output` + `test_gate_c1_read_prep`: **50 passed, 0 skipped**. Parser matrix: **29 passed / 31 deselected**. Earlier 36-test lane: **36 passed**. |
| Full suite | Not rerun by me. The worker's matched suite `bc28e7230` → `27945454` has identical 122 IDs, 0 new (+6 passes). Minor: the new evidence dir has no `SHA256SUMS`. |

### Command block as the execution card

It is **not yet executable verbatim**. The card must add or replace the following:

1. **G.5 staged root.** Replace `<staged-g5-release-root>` with `/ceph/dwong/paperb_t1_release_20261206/release`.
   Before staging, run the guarded `tasl2 → deepthought` copy of `g5/test` and the `G5_SOURCE/G5_DEST.sha256`
   record from Compute report `2a758ef3` §3. Any mismatch, existing destination or extra file is a STOP.
2. **Interpreter.** Set `PY=/work/dwong/arms_t0_20261123/venv/bin/python` (3.13.15, NumPy 2.4.4). Use `"$PY"` in
   **every** command: the three `capture` lines, `utility` and the `ATTEMPT.json` snippet. The plan's bare
   `python` would hit the gate's NumPy STOP or a wrong interpreter. Include the §2 `export` line (fresh `TMPDIR`,
   BLAS threads 1, `CUDA_VISIBLE_DEVICES=`, `PYTHONDONTWRITEBYTECODE=1`, `unset PYTHONPATH`), and `cd` into the
   checkout root.
3. **Checkout pin.** Fill in `<FINAL_MAIN>`, the main that contains this merge.
   - `git fetch origin && git checkout --detach <FINAL_MAIN>`.
   - Check `HEAD == origin/main == <FINAL_MAIN>`, `git status --porcelain` empty, the wrapper sha `bb4998f1…2ecc6`,
     and the 11 pins.
   - Fetch `origin/c1-chain-checkout-20261210`.
4. **Main freeze.** No other push to `main` from the checkout until the utility is published. Today's batch merges
   show main moves. If main moves, the fast-forward and the `HEAD==origin/main` test fail, and that is a STOP.
5. **Split the publication block.** Run commit and push, then wait for the coordinator's "main = `<sha>`"
   confirmation, then `git fetch` and the `test`. As written, the `test` runs immediately after the push and fails.
   Also:
   - use `git -c user.name=… -c user.email=…` on deepthought;
   - verify push rights from deepthought beforehand with `git push --dry-run origin HEAD:refs/heads/<BRANCH>`;
   - name the transfer branch(es).
6. **Statistical-STOP handling.** On a statistical STOP, `capture` exits 1 with `gate output stopped: …` after
   writing a complete manifest, and that is a *valid* step-6 capture. The card must say: if exit ≠ 0 and the run
   dir holds `statistical_stop.txt` plus a `SHA256SUMS` that verifies, publish it by the same route and then STOP
   and report, with no secondary capture until the coordinator routes. Any other exit ≠ 0 is a STOP without
   publication.
7. **Utility.** Its publication uses the same route, with `REL=results/r1/evidence/d3_offline_online_utility`.

**Re-check verdict.** M1–M5 are closed. There are no code blockers, and it is safe to merge
`local-20261213-10-gate-wrapper-minors` to main. Issue the gate execution card once items 1–7 above are in it.

FINAL VERDICT (re-check): ACCEPTED @ 2b85e8d499f77940aeaa30bbe30c1dee1e880758 (code 62c3ef44)

## Re-check 13 Dec (2) — T1 δ_n fix for step-5 attempt 2 (`local-20261213-13-gate-t1-noise-fix`)

**Reviewed.**

- Branch `829a709de32814d38f130f3f9c043ff763509cdc`, base main `99abe5f2`. The wrapper `d3_gate_output.py` is now
  `f8ce6a4c11523c8cad8bb7143efe454fd3b4f8adf24d1a2580ce327866fe007d` and the tests are `ecdf343b…cb7d`.
- Worker review `bfe663e4` and report `546fc0423`.
- Authority: PLAN §10 13 Dec (b) `R1-GATE-STEP5-ATTEMPT-1-RULING` and (d) `R1-GATE-STEP5-ATTEMPT-2`.
- I built a local, unpushed merge onto `origin/main` `80431e48` (`a52e7764`). `99abe5f2..80431e48` changes only
  docs, canon and `coordinator.md`.

**Mode.** Same rules as above. I opened no label, evaluation, prediction or partition block. I did read the committed
G.1b `summary.json`/`ASSEMBLY.json`/`runs.jsonl` copies (noise-floor data, ENGINEERING_ONLY) to check their hashes,
and I printed booleans and hashes only.

### Verdict: CHANGES REQUIRED — one blocker in the staging template (§3.3)

The code fix is correct. The T1 δ_n derivation is the bound one, and every refusable check runs before the first
`builder_source`. The plan's command block as written will still refuse, before any partition is opened, at the
sweep-1 table. Under `R1-GATE-STEP5-ATTEMPT-2` ("any further refusal is a STOP"), that would consume the single
authorized attempt.

**B1 (blocking) — sweep-1 `table_dirs` is not the table the sweep-1 receipts bind.**

- **The check.** `_preflight_tables` (`d3_gate_output.py`, in the source loop) requires
  `sha256(<table>/proposals.jsonl) == test-receipt.inputs.proposals_sha256` for **every** source, sweep 1 included.
  That is new: pinned `builder_source` never hashes the key-only sweep-1 table.
- **What the template passes.** Plan §3.3 sets `table_dirs["sweep1"]` to the arms v3 feature table
  `/work/dwong/htcondor_prep_20261114/w2_3_rebuild_20261115/tables/c3_features_v3_20261115T232007Z`. Its
  `proposals.jsonl` is `d0048567…` (arms-frozen `feature_tables.sweep1.arms_proposals_sha256`;
  `trackp_p4_20261128.md` `table_pin`).
- **What the receipts bind.** The committed `RECEIPT_sweep1_test.json` has `inputs.proposals_sha256` = `b713c423…57c4`.
  I checked this as a hash equality only. This is the sealed table
  `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table` used by both sweep-1 releases (attempt-2 driver
  `run_t0_attempt2.sh`; arms-frozen `label_tables.sweep1`; runbook I-P6).
- **Consequence.** The run raises `ValueError: sweep1: inconsistent table or partition inputs` and stops. My probe 4
  reproduces this behaviour. The worker's synthetic preflight test stubs `_partition_metadata` with matching hashes,
  so it cannot catch the mismatch.

**Fix, one of:**

- **(a)** Set `table_dirs["sweep1"]` to the receipt-bound sealed table. First, Compute confirms read-only on
  deepthought that `sha256sum proposals.jsonl` = `b713c423…57c4` and that `build.json` is present.
  The FEAT-ONE identity record shows that the arms table carries the same proposals and configs, so the
  PRE-DUP repeat keys are unchanged.
- **(b)** Let the wrapper accept the arms-frozen `feature_tables.sweep1` pin for the key-only source.

Either way, add a test that binds the template's `table_dirs` to the receipt or record pins.

### What I verified (PASS)

1. **The T1 δ_n binding** is `R1-T1-FEAT-DECISIONS` D6 A + D6-σ B. In the reading of PRE-DELTA for T1, both σ_node
   and δ_n come from the `runs.jsonl` copies bound by sha256 to each G.1b summary. D18 is
   δ_n = max(0.002, 0.25 × median paired sd).
   - **The code.** `_gate_noise` takes the summary pins from the arms-frozen record's `g1b_summaries` (8 nodes, 2
     summary files). It hashes each committed summary and calls `g5_noise.node_delta`. That function enforces
     summary `assembly_sha256` → `ASSEMBLY.json` `runs_sha256` → `runs.jsonl`, and `n_edits`/`paired_joint_n`.
     It is the same primitive `g5_assemble.noise_by_node` uses, and `g5_noise.derive` calls `noise_by_node`.
   - **The hash chain, recomputed independently.** For both summaries: pin ✓, summary→assembly ✓, assembly→runs ✓,
     committed at HEAD ✓. For the seven-node summary, `g5_assemble.noise_by_node` (with the spec's
     REL-T1-G1B copy checks) gives δ_n and σ_node **exactly equal** to the wrapper's values. For `mlgym_titanic`,
     the addendum's `g1b_copy` binds the same summary, ASSEMBLY and runs hashes. I could not run `derive` end to end:
     it needs the signed v2 release-row context.
   - **The roster.** There are 16 nodes: 8 T0 including WDBC from pinned D28 (`load_noise` sha-checked), plus 8 T1
     equal to the record's suites. All values are finite and positive. The fingerprint `babce9ce…d9b8` equals the
     worker's.
2. **Order.** I ran a spy over real frozen noise and synthetic tables, with `builder_source`/`open_partition`
   stubbed and `builtins.open` spied for `label_block`/`evaluation_block`. Before the first `builder_source`, all
   of these had run: 6 `_partition_metadata` calls, receipts, predictions, noise and the complete
   `_preflight_tables`. No block was opened and no `open_partition` was called.
3. **Probes (4/4 as expected).**
   - Dropping the δ_n of `mlab_cifar10` → `mlab_cifar10: missing noise` with no source or partition opened.
   - A missing A5 prediction for one T1 test row → refused before any source.
   - A sweep-1 table hash differing from the receipt → refused before any source (B1).
   - Spy order as above.
   - My 14 earlier probes (M1–M4, partial write, interruption, fetch failure), adapted to the paths-only API: **14/14**.
4. **On the merge `a52e7764`:**
   - `_release_record`, `release_row` T0 (`b5967dd7`) and T1 (`4dd46796`), `check_supersession`,
     `release_pin_allowed` and `prereg_frozen` all PASS.
   - The 11 pinned files are identical on `9e44891c`, `829a709d` and the merge. The non-doc diff is the wrapper and
     its tests only.
   - Focused tests with the gate-prep venv (NumPy 2.4.4): `test_d3_gate_output` + `test_gate_c1_read_prep`
     **62 passed, 0 skipped**; parser matrix **29 passed / 31 deselected**; `test_gate_input_builder` +
     `test_d8_committed_gate_binding` **62 passed**.
   - I did not rerun the full suite. The worker reports 0 new failures.

**Residual (non-blocking; disclose).** Checks that depend on train/dev **label** content run only after
`builder_source`. They are label seeds and kinds, "labelled non-inert dev for A2", and no-op label rows. They cannot
run "before any partition is opened", because pinned `builder_source` opens both stages together and
`evaluation_block.all` lives in the test partition. `arms_freeze.training_rows` replicated `_prepare` on the same
train/dev label blocks at freeze time, so these checks have passed before.

### The execution card must add

- **B1 fix**, with the host hash check.
- **Interpreter.** Use `"$PY"` (`/work/dwong/arms_t0_20261123/venv/bin/python`) in plan §3.1's three `capture` lines
  and `utility`, which still say bare `python`. Add the §2 exports and the `cd` into the checkout root.
- **Exact attempt-02 sequence:**
  1. Create the exclusive `attempt-02/` directory and `ATTEMPT.json`, recording the attempt-1 hash `7e7028f6…`.
  2. `git clone --no-tags` into `attempt-02/checkout`, then `checkout --detach <FINAL_MAIN>` and fetch
     `c1-chain-checkout-20261210`.
  3. Check that `HEAD == origin/main`, the tree is clean, the wrapper is `f8ce6a4c…`, and the 11 pins hold.
  4. Run the push dry-run.
  5. Check that no step-5/6 output exists, locally or on main.
- **G.5 root.** Use `/ceph/dwong/paperb_t1_release_20261206/release` without recopying. Verify it by `sha256sum` of
  `g5/{traindev,test}/RECEIPT.json` (`aa65bceb…`/`18f2fb90…`) and diff against attempt 1's `G5_DEST.sha256`.
- **Main freeze** until `utility` is published.
- **Publication block.** Split it into commit + push, then wait for the coordinator's "main = sha", then fetch + test.
- **Statistical STOP.** Publish the complete capture, then stop before the secondaries.

FINAL VERDICT (re-check 2): CHANGES REQUIRED @ 829a709de32814d38f130f3f9c043ff763509cdc — one plan-template blocker (B1); wrapper fix otherwise ACCEPTED

## Re-check 13 Dec (3) — B1 template fix (`local-20261213-16-gate-template`)

**Reviewed.**

- Branch `0b4d75a91312dbfd87be6fc5d5e74978da2b8a01`, on top of `829a709d`. The wrapper is unchanged at `f8ce6a4c…007d`.
- Worker review `0983a587` and report `35f73fec6`. Compute's read-only host inventory is `67441f059`, committed as
  `docs/r1/reports/gate_template_20261213/deepthought-hashes.txt` (`bbb5cfe8…`).
- I built a local, unpushed merge onto `origin/main` `db57e6ef3` (merge `e9528631`). It contains both -13 and -16.
- Since `80431e48`, main has changed `r1/c3/d3c_*` and docs only. Nothing on the gate path imports those files.

### Verdict: ACCEPTED — B1 closed

1. **Template paths match their pins.**
   - §3.3 `table_dirs["sweep1"]` is now the sealed table `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table`.
   - The host inventory gives these hashes, and they equal each committed test receipt's
     `inputs.proposals_sha256` and the arms-frozen `label_tables[*].proposals_sha256`:

     | Source | `proposals.jsonl` |
     |---|---|
     | sweep 1 | `b713c423…` |
     | sweep 2 | `379b17ca…` |
     | g5 | `e00dcaaa…` |

   - The arms-frozen `feature_tables.sweep1.sealed_proposals_sha256` equals the label-table hash; `arms_proposals`
     (`d0048567…`) differs, as Compute found.
   - Release roots, receipt paths and receipt pins equal `RECEIPT_PINS`. `TRAINDEV_PINS` equal `label_tables[*].receipt_sha256`.
   - `PREDICTION_PINS` equal the record.
   - `test_gate_attempt2_template.py` parses the **actual** §3.3 call with `ast` and ties every table, root and receipt
     path to the inventory, the committed receipts and the frozen record. It stubs nothing, but it is a static check:
     the runtime comparison still happens in `_preflight_tables` on the host.
2. **`"$PY"`** is used in all three `capture` lines and in `utility`. The plan also now has the statistical-STOP rule
   ("publish the complete capture and stop") and the publication pause ("wait for the coordinator's main SHA; main
   frozen from the step-5 push through utility").
3. **The attempt-02 block** runs these steps in order:
   1. It refuses unless the attempt-1 `ATTEMPT.json` still hashes to `7e7028f6…`.
   2. It creates `attempt-02/` with `mkdir(exist_ok=False)` and writes `ATTEMPT.json` with `open("x")` and fsync.
   3. `clone --no-tags`, `checkout --detach $FINAL_MAIN`, and a fetch of main, `c1-chain-checkout-20261210` and `coord/compute`.
   4. It requires `HEAD == origin/main == FINAL_MAIN` and a clean tree.
   5. It checks the wrapper sha `f8ce6a4c…`, and `check_supersession()`, which covers all 11 effective pins.
      I confirmed `check_supersession` passes without `AR_HARNESS_ROOT`.
   6. `push --dry-run`.
   7. It requires all three output paths to be absent locally and on main.
   8. It checks the G.5 root by hash only: both receipts via `sha256sum -c`, plus the `RECEIPT.json` line of
      attempt 1's `G5_DEST.sha256`. That file is pinned at `13ea1ea5…`, which I verified on `coord/compute`, and its
      line for `RECEIPT.json` is `18f2fb90…`.

   `bash -n` passes. `set -euo pipefail` makes any failure end the attempt.
4. **Values-free walk up to the first `builder_source`.** On the merge, with no `AR_HARNESS_ROOT`:
   - These all PASS: `_release_record`, `release_row` for T0/T1 × traindev/test (all four rows), `check_supersession`,
     `release_pin_allowed`, `prereg_frozen` and `_gate_noise` (16 nodes, fingerprint `babce9ce…`).
   - The prediction and train/dev pins equal the record. The committed test receipts equal their pins.
   - `_partition_metadata` on the committed sweep2 and g5 test receipts passes every proof check and stops only at
     block presence, as it should without blocks.
   - My spy probes (4) and earlier probes (14) pass on the merge: **18/18**.
   - The content-level checks in `_preflight_tables` (modes, σ_node, PRE-DUP, prediction coverage) need the host
     tables and prediction files, so I cannot walk them here. If any of them refuses, it refuses before any partition opens.
5. **Merge `e9528631`.** The authority checks pass as above. The 11 pinned files are byte-identical to `9e44891c`. The
   non-doc diff from main is `d3_gate_output.py`, `test_d3_gate_output.py` and `test_gate_attempt2_template.py`.

**Tests** (gate-prep venv, NumPy 2.4.4):

| Lane | Result |
|---|---|
| `test_gate_attempt2_template` + `test_d3_gate_output` + `test_gate_c1_read_prep` | **64 passed, 0 skipped** |
| Parser matrix | **29 passed / 31 deselected** |
| `test_gate_input_builder` + `test_d8_committed_gate_binding` | **62 passed** |
| Full suite | not rerun; the worker's matched suite has 0 new IDs |

### Still required in the execution card

1. **Symlink-free host paths.** This is a new, required, values-free check. `_metadata_path`, added in -13, refuses
   any path whose `resolve()` differs from `absolute()`. A symlinked or automounted ancestor such as `/work`, `/ceph`
   or `/ceph/srv` would raise "redirected metadata path" and STOP attempt 2. I reproduced this on a symlinked root.
   Before §3.3, add:
   `for p in <6 RECEIPT.json under the three roots' {traindev,test}> <3 tables' proposals.jsonl and build.json> <2 prediction files> "$ATTEMPT_DIR/checkout"; do test "$(realpath -e "$p")" = "$p" || { echo "STOP: $p"; exit 1; }; done`
   Report 2a758ef3 shows `/ceph/dwong/...` resolving to itself. `/work/dwong` and `/ceph/srv/dwong` are not shown.
2. **Values to fill in.** `FINAL_MAIN` is the published main after the C1 freeze lifts and -13 and -16 are both
   merged. Also fill `BRANCH`, `OPERATOR` and `AUTHORITY`, and keep main frozen from the step-5 push through the
   `utility` publication.
3. **Record update before §3.3.** Update `ATTEMPT.json` with the six host receipt hashes and the realpath results.

FINAL VERDICT (re-check 3): ACCEPTED @ 0b4d75a91312dbfd87be6fc5d5e74978da2b8a01 (with -13 829a709d); card must add the realpath check
