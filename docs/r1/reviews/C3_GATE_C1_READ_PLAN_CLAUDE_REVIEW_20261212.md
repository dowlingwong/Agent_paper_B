# Tier-E review: C3 primary gate read and full C1 execution plan

**Reviewer.** Claude, independent tier-E reviewer. I did not write the candidate.
**Reviewed.** Branch `local-20261212-02-gate-read-prep` @ `cc27302671d83bd8e6fde7ea0e3687c641b026cf`.
The base is `main` `70ba7fcee49eb864c6e2a22463c60bade2f50821`, which equalled `origin/main` at review time.
The review covered `docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md`,
`r1/tests/test_gate_c1_read_prep.py`, `docs/r1/reports/gate_c1_read_prep_20261212/` and the worker review
`docs/r1/reviews/C3_GATE_C1_READ_PLAN_INDEPENDENT_REVIEW_20261212.md`.
**Mode.** I worked in a fresh clone under `/private/tmp/claude-501/`. I opened no label, evaluation, outcome,
gate-statistic, C1-rate or A4-score value. For the release record on `compute-20261212-268-release-record`
@ `c8d4a6e8`, I hashed the receipts as blobs and did not parse them. I read only the record's attempt and
deviation prose. The production-path checks in §1.1 read the published PLAN rows, the arms-frozen record's
pins and code hashes. They do not touch a partition.

## Verdict summary

The C1 BLOCKED diagnosis is correct. C1 and the gate are independent. The plan does not touch the 11
supersession-pinned files. The focused tests pass.

The gate lane is **not executable as written**. On the real signed rows, the production step-5/step-6
wrapper `r1/c3/d3_gate_output.py` refuses at its first check (§1.1). The synthetic tests never reached
that check because they monkeypatch `_release_record`. The plan also overstates the code's single-read
guarantee (§1.2). Remedy A for C1 is the right direction, but it needs four constraints the plan does not state (§3).

## 1. Gate lane against the preregistration

### 1.1 BLOCKING: the wrapper refuses the published T0/T1 rows (split v1 vs v2)

`d3_gate_output._release_record` requires `t0[key] == t1[key]` for every key in `BUILD_PINS`, and
`split_sha256` is one of those keys. It then requires `record["split_file"] == pin_of_sha(t0["split_sha256"])`.
`stage_inputs` also requires `g5.split_sha256 == row["split_sha256"]`, where `row` is the **T0** row.

The signed rows bind different splits. `R1-S2-LABELS-TEST-RELEASE` binds P3 v1 (`b5967dd7…`).
`R1-T1-LABELS-TEST-RELEASE` binds P3 v2 (`4dd46796…`) under `R1-G5-S9`. The arms-frozen record binds v2.

I ran a values-free check on this checkout. It used the real `release.release_row(T, "test")` for both
tiers, and `origin/main` was `70ba7fce`:

- `d3_gate_output._release_record()` raises `ValueError: test release rows differ on split_sha256`.
- Every other pin agrees across the tiers: arms-frozen path, prereg, gate and builder.
- Both rows match their unique published author rows.
- The noise, gate and builder pins pass. The D8 confirmation passes, and so do `gate._require_pins()` and the NumPy check.
- The record's split equals the T1 row's split. It does not equal the T0 row's split.

As a result, `stage_inputs`, every `capture` and `utility` all refuse before opening any input. This is an
input refusal before any statistic, so the preregistration (§4) allows it to be fixed and repeated.

The fix belongs in `d3_gate_output.py`, which is unpinned and unsigned. Its scope:

- Compare `arms_frozen_*`, `prereg`, `gate` and `builder` across tiers, but not the split.
- Require T0 = v1 and T1 = v2.
- Require the record's split = `pin_of_sha(t1["split_sha256"])`, and assert that v2's T0 assignment equals v1's.
- Check `g5.split_sha256` against the **T1** row.
- Record both splits in `build.json`.

The fix needs synthetic tests that use real-shaped v1/v2 rows. **Before dispatch**, it also needs one
values-free production-path run of `_release_record()` on published main, recorded as PASS. Neither the
plan's 36-test lane nor `test_d3_gate_output.py` can catch this defect, because both stub `_release_record`.

### 1.2 BLOCKING (plan text and operator rules): single read is per-checkout, not global

Plan §3.4 says `capture` makes a second primary capture "a refusal, not a rerun". That holds only inside one
checkout and only after the capture is published. I confirmed these paths with a scratch synthetic probe
using the repository's own `test_d3_gate_output` fixtures. All three probe cases passed. The probe is not committed.

1. **Fresh clone, or a deleted local directory, before the step-6 push.** `capture("primary")` runs the gate
   a second time. The local check finds no directory, and `ls-tree` on the *local*
   `refs/remotes/origin/main` finds no published path.
2. **Direct gate call on the published step-5 input.** `python -m r1.c3.gate
   results/r1/evidence/d8_gate_step5/primary.json`, or `gate._point` / `gate.evaluate`, computes and prints
   the statistics before the official capture. The capture then proceeds normally. Step 5 publishes the
   inputs on `main` *before* step 6, so anyone with repository access can do this. The existing test
   `test_capture_retains_exact_stdout_and_excludes_a_second_launch` itself calls `gate.main` on the staged
   input first.
3. **Stale `origin/main`.** The published-path check uses the local remote ref. Nothing fetches it first.
4. **Order.** The wrapper does not enforce the primary → dup_secondary → wdbc_sensitivity order.

PRE-STAGE A already says that a lock "cannot prevent a deliberate read, which is a STOP". So these paths
need procedural rules, not code. The plan and the execution card must say:

- One host and one checkout run steps 5 and 6, and the card names them.
- Nobody invokes `r1.c3.gate`, `gate._point`, `gate.evaluate` or `d3_gate_output._point_utilities` outside
  `capture`/`utility`. Any such call, or any second capture, is a STOP that is reported to the author.
- `git fetch origin` runs before each capture.
- `primary` is captured first.
- The capture directory is never moved or deleted. Any state other than a complete manifest is a STOP.
- The coordinator publishes each step-6 capture immediately. This closes the window in item 1.
- Nobody opens the step-5 inputs between publication and the primary capture. Any review of the step-5
  commit is values-free: it checks hashes and `build.json` pins only.

### 1.3 REQUIRED: bind the receipts the author rules on

`release.builder_source` calls `open_partition` without `receipt_sha256`. `stage_inputs`/`build.json`
records neither prediction hashes nor source-receipt hashes. Nothing in code therefore ties the step-5
export to the attempt-2 receipts under ruling, or to the frozen predictions: the template checks the
predictions, but the receipt does not record them.

I confirmed that the three committed test receipts on `c8d4a6e8` hash to the plan's §3.2 values
(`5cdc1989…`, `ac08fce0…` and `18f2fb90…`).

Extend the §3.3 template so that, before calling `builder_source`, it hashes
`<root>/{sweep2,g5}/{traindev,test}/RECEIPT.json` and refuses on any mismatch with §3.2 and with the
committed `RECEIPT_*_test.json` files. The run record must carry those hashes and the A3/A5 prediction
hashes. The template must also check the hash of the staged G.5 root's receipts before use. Gate staging
does not read sweep 1's receipts, because `sweep1` is a key-only source.

### 1.4 Agreement with the preregistration (no change needed)

- **Inputs and pins.** The gate (`a3f7d002…`), builder (`0feed789…`), prereg (`aa1a961b…`), arms-frozen
  record (`4818c70b…`), A4 record (`2a47a64e…`), noise source, and the A3/A5 prediction paths and hashes all
  agree with the record and the code. The NumPy 2.4.4 STOP lives in the gate.
- **Steps.** Steps 5 → 6 → utility follow prereg §4 steps 5–6 and D.3 §7.5(e).
- **STOP handling.** A statistical STOP is preserved with no verdict, and the empty report and STOP file are
  manifest-bound. Input checks run before `mkdir`, so the "fix and repeat" case of §4 does not collide with
  the fixed path.
- **Printing.** The report goes to file. On a statistical STOP, stderr carries the STOP reason, which holds
  node names and eligibility labels. Plan §3.4 should say this rather than "a short summary".
- **Scope.** PRE-SECONDARY step 7 is outside this plan. That covers g = 0.05/0.2, per-mode, LOSO, LONO and the
  per-node secondary-arm table including A4 (gate `ARMS = (A3, A5)`). The plan should say so in one line,
  with A4 carrying `R1-A4-CALIBRATION-DISCLOSURE`.

## 2. Authority by step

| Step | Signed authority on main | Line still needed |
|---|---|---|
| Release record and attempt-2 receipts | 12 Dec (c) rows | **Author:** a ruling on attempt 2 (`R1-TEST-RELEASE-ATTEMPT-2`, which is **not** on main yet). **Coordinator:** a one-push landing of `c8d4a6e8` plus that row. |
| Gate read (steps 5–6) | `R1-SWEEP2-PREREG`, `R1-BX-D8-CONFIRM-V31`, `R1-ARMS-FROZEN-CONFIRM`, both test rows, `R1-G5-TAILS-CODE-PIN-SUPERSESSION`, `R1-STEP-ORDER` (2)(b); author quote of 12 Dec (c), "主门槛读取待两层收据齐备后只读一次" ("the primary gate is read once, after both tiers' receipts are complete") | None for scope. `R1-AUTONOMY` (2) puts a test read at level 2, and the 12 Dec (c) quote covers it. The attempt-2 ruling should state that the read uses exactly those three receipts. |
| Wrapper fix (§1.1) | `R1-AUTONOMY` (2) level 1, because the file is unsigned and unpinned | **Coordinator:** review, the full suite with zero new failures, a merge, and disclosure in the digest that the read path changed after release. |
| Proof checks before the read | `R1-STEP-ORDER` (2)(b), `R1-MINSUB-CHOICES`, `R1-PROOF-POLICY` | **Coordinator:** a record that the checks and spot checks are complete. |
| Publishing step-5, step-6 and utility commits to `main` | Prereg §4 step 6 requires the commit. `R1-AUTONOMY` (3) covers only *reviewed* units, and anything else waits for the author's "推 main" ("push main"). | **Author (recommended inside the ruling line):** pre-authorize the coordinator to push these exact paths after values-free hash checks, without a content review. A content review of step 5 before capture would itself be a peek, and step 6 must land quickly (§1.2). Without this line, every one of these pushes needs its own "推 main". |
| Execution | — | **Coordinator:** an execution card with HEAD, the `d3_gate_output.py` sha, host, checkout, the operator rules of §1.2, the receipt preflight of §1.3, and who opens `gate_report.json` (Compute does not). |

## 3. Full C1

**Diagnosis: correct.** These checks were values-free.

- `c1_rates.py` = `b74551a4…` (the signed hash).
- Current main differs from the signed chain map (attempt-06 `code_bindings`, receipt `c96994c6…`) in
  `audit` (`efab80b2…` vs `31feb07a…`), `dataset` (`60e8ac92…` vs `30a195e2…`) and `release` (`df803881…` vs
  `5b5f6d4f…`). The other seven match.
- `dataset.py` at the sweep-2 release commit `a9d8ff5e` = `30a195e2…` ≠ HEAD, so `_assert_sweep2_builder`
  refuses. `features.py` matches.
- The chain commit `3c5d3597` is not an ancestor of main. Its `release.py` cannot parse the new rows,
  according to the committed grammar probe, which is consistent with the supersession.

There is an underlying conflict between two signed rows. `R1-POSTFREEZE-C1-UNIT5-CONFIRM` says full C1 runs
"from the same code bytes" (release `5b5f6d4f`). `R1-G5-TAILS-CODE-PIN-SUPERSESSION` applies `df803881` to
"all prospective partition access". No checkout satisfies both. Only the author can reconcile them.

**C1 does not block the gate.** The gate path reaches `release_row` in reading mode and `open_partition` →
`check_prerequisite_proof`. That function binds C1 dependencies to the receipt's `release_commit`, not to
HEAD. The HEAD-bound `_chain_status` runs only for `for_lock`/writing calls, and the gate path makes none of
those. The gate can and should go first.

**Remedy A is the right minimal route, with four conditions the plan lacks:**

1. **Restore dataset.py and audit.py.** Restore `dataset.py` (`30a195e2…`). Also restore `audit.py`
   (`31feb07a…`) if it imports cleanly against `df803881`. Then `release.py` becomes the single deviation from
   the signed map, and the supersession already governs it. Keep `c1_rates.py` at `b74551a4`. Remedy B would
   change a signed unit, so it is more invasive.
2. **Keep the C1 checkout on a published side branch, never on main.** The branch must descend from the
   test-row commit. If the restored `dataset.py` reached main, the pinned
   `release_prerequisites._chain_code_bindings` (execution = HEAD) would STOP every `test_released()` check
   ("dependency dataset changed after the test row"). That would re-lock raw-label guards on main and make
   main ineligible under plan §2.
3. **Require the replacement chain receipt to match attempt-06.** It must equal attempt-06 in `campaigns`,
   `counts`, `pass`, `mode`, the attestations and `input_bindings`, and differ only in `code_bindings`. Any
   other difference is a STOP and leads to remedy C. `_load_chain_receipt` recomputes the campaigns label-free
   at analysis time anyway. This condition keeps the A§7.4 (3) purpose — fixing the RB campaign set before
   any audit value is read — even though the check runs after the test row.
4. **The author row needs a new ID** (for example `R1-C1-CHAIN-REBIND`). Do not add a second
   `R1-POSTFREEZE-C1-UNIT5-CONFIRM` row: the pinned `_chain_status` requires that ID to be unique and would
   STOP. Do not alter the attempt-06 files either. The new row must explicitly:
   - supersede the C1 row's "same code bytes" clause for `release.py` (and `audit.py` if it is not restored);
   - scope A§7.4 (3)'s "before the test release row" timing to the replacement receipt under condition 3;
   - scope plan §2's unchanged-dependency condition to the gate/main checkouts;
   - bind the side-branch commit, the new code map and the receipt sha256.

   It is an amendment-type line (A§12 item 8 and A§7.4), not a plain CONFIRM.

Before the new chain check, add a values-free dry run on the side branch. It runs `release_row` in reading
mode and `check_prerequisite_proof` up to, but not including, the opening of partition rows. This proves that
no HEAD-bound STOP fires. C (omission) remains the fallback.

## 4. Tests

I used the worker's venv (Python 3.11.5, NumPy 2.4.4, SciPy 1.17.1) with a fresh `TMPDIR`, no `PYTHONPATH`
and one thread.

- The focused lane, run with the exact command in `synthetic_guard_tests.txt`: **36 passed, 0 skipped, 0 failed.**
- `r1/tests/test_d3_gate_output.py` in full: **16 passed.**
- `SHA256SUMS` in the report directory verifies.
- I did not rerun the full suite. Its recorded base/tip comparison has identical IDs for its 122 failures and errors.

## 5. Pinned files

All 11 effective pins match at `cc273026` (`gate`, `gate_input_builder`, `labels`, `arms_freeze`,
`arms_constants`, `train/sft_data`, `fold_analysis`, `release`, `a4_contract`, `a4_freeze`,
`release_prerequisites`). The branch diff is docs plus one new test file. Nothing in the plan, nor in the
fixes required here, edits a pinned file:

- `d3_gate_output.py` is unpinned.
- `dataset.py` and `audit.py` are restored only on a C1 side branch.
- Remedy B's `c1_rates.py` is a signed unit, but it is not one of the 11.

## 6. Minor

- **Typo in §7.** The plan's §7 "Step-6 wrapper" hash has 63 hex characters (a missing `f`). The correct
  value is `59d15d465edca1fb274cfe715653473949f8abeeb9d79adf9d8540ea471a77ab`.
- **Worker review is out of date.** The worker review accepted `398e0962`. The tip adds `4d5ca7f0` and
  `cc273026`, both documentation-only.
- **Fetch the chain branch on the gate host too.** The gate host must also fetch
  `origin/c1-chain-checkout-20261210`, because `check_prerequisite_proof` → `_published_chain_commit` runs
  inside every test `open_partition`. Plan §2 should name the gate checkout explicitly.
- **Step-5 handoff.** Spell out how the step-5 bytes reach `main` and come back into the execution checkout's
  HEAD. Before `git pull`, move the untracked staging directory aside and rehash it.

## Required before dispatch

1. Fix and review the `d3_gate_output.py` split handling (§1.1), and record a PASS from a values-free
   production-path run of `_release_record()`.
2. Add the operator rules of §1.2 to the plan and the execution card.
3. Add the receipt and prediction hash preflight of §1.3 to the template, and record the hashes.
4. Add conditions 1–4 of §3 to remedy A.
5. Fix the §7 hash typo.

FINAL VERDICT: CHANGES REQUIRED @ cc27302671d83bd8e6fde7ea0e3687c641b026cf
