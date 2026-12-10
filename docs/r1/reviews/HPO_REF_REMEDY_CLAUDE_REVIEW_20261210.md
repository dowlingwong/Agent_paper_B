# HPO-REF remedy A after the compute 179 STOP: independent tier-E review (Claude)

**Reviewed.** `compute-20261210-hpo-remedy` @ `d098cf62246d34947148b286565233e59709e747` on main `f09d73f1`. The
signed note on main is `hpo_ref_20261210.md` (`b2c4fa1f…`). Earlier reviews: Compute's worker review
`review-20261210-hpo-remedy` ACCEPTED WITH MINORS, and my own `review-20261210-hpo-ref-claude` @ `6662ee1a`.

| File | SHA-256 |
| --- | --- |
| `r1/c3/d3/hpo_stage.py` (code fixed at `59bcae484`, identical at `f2e134ced` and the tip) | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| `docs/r1/authorizations/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md` | `273c796437a8ff7aa348909d436da140f2d38f5fd8b9f2f93047fad801e30e45` |
| `captures/preflight.json` / `captures/plan.json` (`SHA256SUMS` 4/4) | `f3bc87c1…` / `f78d6ffb…` (`plan_sha256` `7d831adc…`) |

**Method.** Fresh clone, committed bytes only. I ran the sigma computation locally from the committed D28 summary.
I read no label, metric, outcome or campaign output.

## (1) The fix

- **What `_sigma_table()` does now.**
  - It refuses a sealed path.
  - It hash-checks `results/r1/noise/D28_REPAIR_20261027/summary.json` against
    `d3_analysis.NOISE_SOURCE_SHA256` (`3d12ce05…`). The committed file hashes to that value.
  - It calls `noise_table(<that path>)` explicitly and refuses a missing D.3 node.
  - It hash-checks the frozen G2 constants file (`4f5f686b…`, which matches the committed file) and requires every
    value to be equal by `float.hex()`.
- **Independent check, run by me.** I ran `noise_table(D28)` from the committed bytes. All seven `sigma_node` values
  are **bit-identical** to the frozen G2 constants and to the D.3a sealed table's `sigma_node`. The D.3a table's
  `noise_source_sha256` equals the pin. The values are digits_mlp 0.006613322803772441, openml_climate
  0.005471612522515804, openml_sonar 0.046392368714306215, and so on.
- **Tests would have caught the original bug.**
  - `test_sigma_table_refuses_the_e1_default` feeds the E1 table, which has no `openml_climate`, and requires
    `StageStop`.
  - `test_preflight_records_a_sigma_source_failure` shows that a sigma failure makes the preflight FAIL.
  - The `sigma_source` check runs the real `_sigma_table()` inside the inert preflight. That preflight PASSed at
    `stage-20261210g` with the seven values recorded.
- **`run_stage` still recomputes `_sigma_table()` at audit time.** A drift between preflight and run is therefore a
  STOP, never a substituted value.

## (2) Other inputs audited for the same class of defect (a helper falling back to an unbound default)

The record's audit table is complete for the run path. I checked it independently:
- `hpo_runner.audit_cpu_campaign`, `hpo_audit_exec`, `d3/audit.py`, `r1/c3/audit.py` and `d3_hpo_ref.build_table`
  contain no `dataset`/`noise_table()`/E1 default.
- The remaining `noise_table()` default callers (`dataset.build`, `offline_eval`) are not on the HPO-REF path.
- `build_table` writes the pinned `NOISE_SOURCE_SHA256` with the now-verified sigma.
- **Analysis path (`d3_analysis analyse --hpo-ref`).**
  - `verify_sigma_against_noise_source` reads the pinned D28 path and sha (not E1) and checks the D.3a header.
  - `check_pair(d3a, hpo)` then requires the HPO header's `sigma_node` and `noise_source_sha256` to equal D.3a's
    exactly, so the HPO header is validated transitively.
  - The other analysis inputs are the D.3a table `85c28272…`, the D.3b table `81be8b5a…`, the signed D.3b note
    `3410b8dd…` and rev 7. All are hash-pinned in the note and match main.
  - The script is still the frozen `e10118d3…`.
- **Plan identity.** The new plan differs from the signed stage-f plan **only** in `code_commit`, `created_utc`,
  `launcher_sha256`, `note_path` and `plan_sha256`. The grid, node inputs, starts, cache, worker/audit pins, workers 8
  and CPU block 0–23 are byte-equal.

## (3) Why the preflight and smoke missed it, and what the new preflight covers

- **Why it was missed.** The preflight never called the stage-level `_sigma_table()`. The smoke ran only `digits_mlp`
  and `openml_breast_w`, and both have rows in the E1 table.
- **What the new preflight covers.** It now exercises the one node-keyed audit-phase input that failed, for **all
  seven** nodes, without running a campaign. It does **not** exercise the rest of the HPO audit glue
  (`audit_cpu_campaign`, `hpo_audit_exec`, real-row `build_table`) for the five nodes outside the smoke.
- **Residual risk is low.**
  - That glue is node-agnostic apart from the per-node cache hash and start hash. Both are present in the plan for
    all nodes and are checked at plan time.
  - G6 itself ran all seven nodes on deepthought under the same e1 interpreter and cache in the D.3 terminal audits.
  - `build_table` is tested with a full synthetic 252-row design.
- **Recommendation (non-blocking).** Before launch, run a re-run of the engineering smoke on the five remaining nodes
  (RS only, smoke seed 6301, engineering audit seeds, about 5 CPU-min), using an engineering driver that overrides
  `SMOKE_NODES` without changing the launcher bytes. A second audit-phase STOP would waste another ≈ 3.2 CPU-h of
  campaigns.

## (4) The re-issue note

- **Bindings.** The diff against the signed `hpo_ref_20261210.md` contains only:
  - the title and opening;
  - `approved: false` and `signed_by: <pending>`;
  - `paper_commit` `f2e134ced` (later commits change no `r1/` file);
  - launcher `b6babb5d…`;
  - preflight receipt `stage-20261210g` `f3bc87c1…`;
  - `plan_sha256` `7d831adc…`;
  - the new "Re-issue after the compute 179 STOP" disclosure (252 sealed, 5,040/5,040 successes, 3.2185 CPU-h
    charged, no audit, table or contrast, scene preserved 11,757/11,757, full fresh re-run, no resume);
  - the sigma preflight sentence;
  - the stage-g paths.

  Scope, nodes, seeds, W, cap, CPUs 0–23, workers 8, pins, analysis, STOPs and budget are otherwise unchanged.
- **The old signed note cannot launch the new stage.** The new launcher hash and plan hash differ, and stage f already
  has `run/`.
- **R1 (required): signed-copy filename.** The note tells the author to copy it to `hpo_ref_<YYYYMMDD>.md`. On
  10 Dec that is `hpo_ref_20261210.md`, the **already-signed original**, and copying would overwrite it. Sign to a
  distinct path, for example `docs/r1/authorizations/hpo_ref_20261210b.md`, keep the original byte-identical, and name
  the new path in the production `--note` and in the PLAN row.
- **R2 (required): supersession and attempt-1 outputs.** Neither the note nor the PLAN row says so explicitly. Both
  must state that the original signed note `b2c4fa1f…` is superseded for any launch. They must also state that the
  attempt-1 campaigns (`stage-20261210f/run`) are never audited, read for outcome or used in any table. They are a
  sealed, disclosed engineering loss under the STOP. The production launcher already cannot use them.
- **n1.** `RECORD.md` states the note sha as `387960d2…` "at the committed tip" in one paragraph and `273c7964…` in
  the hash table. The committed tip is **`273c7964…`**. Correct the stale value.

## (5) Suite

- `captures/suite-comparison.txt`: full `r1/tests`, base `f09d73f1` against the code tip. The same 136 FAILED/ERROR
  IDs appear in both, with zero new. Passed counts are 5,446 and 5,450 (the four new tests).
- `test_d3_hpo_stage.py` 22 passed; the related D.3 suites 127 passed, 2 skipped.
- **Code position.** The code is unchanged after `59bcae484`. `f2e134ced` and the tip carry the same `hpo_stage.py`
  bytes, and the later commits touch no `r1/` file.

## Accepted re-issue note and the PLAN row

**Accepted:** `docs/r1/authorizations/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md`, sha256
`273c796437a8ff7aa348909d436da140f2d38f5fd8b9f2f93047fad801e30e45`. The signed copy must go to a new path (R1) and
change only the title and opening sentence (as the note instructs), `approved: true` and `signed_by: author`.

**PLAN row to publish if the author delegates publication** (the author still chooses remedy A; fill `<signed path>`
and `<sha256>` from the signed copy):

| R1-HPO-REF-STAGE-B | **Remedy A after the compute 179 STOP (author).** The first HPO-REF production launch under R1-HPO-REF-STAGE sealed all 252 campaigns (5,040/5,040 worker successes, 3.2185 worker-CPU-h, charged and reported) and stopped before the first audit (`KeyError: 'openml_climate'`: the launcher read the 22 Oct E1 noise summary instead of the pinned D28 source). No audit, table or contrast exists. That attempt's campaigns (`stage-20261210f/run`) are a sealed, disclosed loss and are never audited, read for outcome or tabled. The signed note `docs/r1/authorizations/hpo_ref_20261210.md` (`b2c4fa1f…`) is superseded for any launch. Use the re-issued signed note `<signed path>` (sha256 `<sha256>`), signed from the reviewed draft `HPO_REF_STAGE_REISSUE_DRAFT_20261210.md` (`273c7964…`): paper commit `f2e134ced83e859811b4c505326794a7e9ea9fbf`, launcher `b6babb5d…` (the sigma table is read only from the pinned D28 summary `3d12ce05…` and equals the frozen D.3a values bit for bit), fresh stage `stage-20261210g` (plan `7d831adc…`, inert preflight `f3bc87c1…`), launched once with `--jobs 8`. A full fresh re-run of all 252 campaigns and their audits, with no resume. Scope, pins, CPUs 0–23, STOPs and the analysis are unchanged from R1-HPO-REF-STAGE: RS and SMAC3 replace the manager on the seven T0 nodes × 6201–6218 × 1, W = 20, zero LLM calls; expected ≈ 9.0–13.7 CPU-h for the re-run, bound ≈ 37.5 CPU-h; descriptive reference rows only (R1-D3-HPO-REF). |

FINAL VERDICT: ACCEPTED WITH CONDITIONS R1–R2 (fix reads only the hash-checked D28 summary and reproduces the D.3a sigma_node bit for bit; preflight now fails closed on it; input audit including the analysis path complete; re-issue note 273c7964… identical to R1-HPO-REF-STAGE except the remedy bindings; R1 sign to a new path, not over hpo_ref_20261210.md; R2 state supersession of b2c4fa1f… and that attempt-1 campaigns are never audited; n1 stale hash in RECORD; five-node smoke recommended) @ d098cf62246d34947148b286565233e59709e747

## Addendum (10 Dec 2026): recheck at `f31f1825220e8ad83819e65859f6cc452b98d49d`

**Reviewed.** `compute-20261210-hpo-remedy` @ `f31f18252` (report 181). This is one docs-only commit on
`d098cf622`: `git diff d098cf622 f31f18252 -- r1` is empty, so no code byte has changed. `hpo_stage.py` is still
`b6babb5d…`.

- **R1 closed.** The note now tells the signer to copy it to the **new path
  `docs/r1/authorizations/hpo_ref_20261210b.md`** and never to overwrite `hpo_ref_20261210.md`. The production
  `--note` names `…/hpo_ref_20261210b.md`.
- **R2 closed.** A new "Supersession (R2)" paragraph states three things:
  - `hpo_ref_20261210.md` (`b2c4fa1f…`) is superseded for any launch;
  - the attempt-1 campaigns under `stage-20261210f/run` are never audited, read for outcome or tabled;
  - only a launch bound to the signed `hpo_ref_20261210b.md` and a fresh stage may produce the table.
- **n1 closed.** `RECORD.md` now carries the final note hash and records the stale value as replaced.
- **Bindings unchanged.** The note's key block still reads `paper_commit f2e134ced…`, `launcher_sha256 b6babb5d…`,
  `plan_sha256 7d831adc…` and `preflight_receipt …/stage-20261210g/preflight.json` with
  `preflight_receipt_sha256 f3bc87c1…`, with `approved: false` and `signed_by: <pending>`.
- **The recommended five-node smoke passed.** The committed `smoke5-20261210a/smoke.json` hashes to `511e0891…`
  (its `SHA256SUMS` verifies).
  - It ran `code_commit f2e134ced` with the D.3 worker pins, on CPU block 0–23, with `engineering_only: true`.
  - All five campaigns passed: RS on `openml_climate`, `openml_credit_approval`, `openml_ionosphere`,
    `openml_sonar` and `tabular_mlp`, seed 6301.
  - Every campaign had 20/20 worker successes, no failure class, and 10/10 audits on engineering seeds 6311–6320
    with no audit error.
  - The driver overrides only the in-memory smoke selection and imports the frozen launcher unchanged.

  Together with smoke c, the audit stage has now run on all seven nodes in the production setup.
- **Minor (no action).** `run.sh` invokes the host copy `…/smoke5_driver_20261210.py`, while the committed copy is
  `smoke5_driver.py`. The committed bytes match the described override. Seed 6320 again sits outside rev 7's smoke
  replicate blocks; it is engineering-only, as disclosed earlier (n2 of the stage review).

**Final re-issue note:** `docs/r1/authorizations/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md`, sha256
`d3a620d8652b1769b0030fecd80d401baf3e614fcde2120d45290ee7b18e2f85`. The author signs it by copying it to
`docs/r1/authorizations/hpo_ref_20261210b.md` and changing only the title and opening sentence (as instructed),
`approved: true` and `signed_by: author`.

**Final PLAN row (if the author delegates publication):**

| R1-HPO-REF-STAGE-B | **Remedy A after the compute 179 STOP (author).** The first HPO-REF production launch under R1-HPO-REF-STAGE sealed all 252 campaigns (5,040/5,040 worker successes, 3.2185 worker-CPU-h, charged and reported) and stopped before the first audit (`KeyError: 'openml_climate'`: the launcher read the 22 Oct E1 noise summary instead of the pinned D28 source). No audit, table or contrast exists. That attempt's campaigns (`stage-20261210f/run`) are a sealed, disclosed loss and are never audited, read for outcome or tabled. The signed note `docs/r1/authorizations/hpo_ref_20261210.md` (`b2c4fa1f…`) is superseded for any launch. Use the re-issued signed note `docs/r1/authorizations/hpo_ref_20261210b.md` (sha256 = the sha256 of that signed copy, recorded when it is published), signed from the reviewed draft `HPO_REF_STAGE_REISSUE_DRAFT_20261210.md` (`d3a620d8…`): paper commit `f2e134ced83e859811b4c505326794a7e9ea9fbf`, launcher `b6babb5d…` (the sigma table is read only from the pinned D28 summary `3d12ce05…` and equals the frozen D.3a values bit for bit), fresh stage `stage-20261210g` (plan `7d831adc…`, inert preflight `f3bc87c1…`), launched once with `--jobs 8`. A full fresh re-run of all 252 campaigns and their audits, with no resume. The audit stage was checked beforehand on all seven nodes in engineering smokes (smoke c `3c66f110…`, five-node smoke `511e0891…`). Scope, pins, CPUs 0–23, STOPs and the analysis are unchanged from R1-HPO-REF-STAGE: RS and SMAC3 replace the manager on the seven T0 nodes × 6201–6218 × 1, W = 20, zero LLM calls; expected ≈ 9.0–13.7 CPU-h for the re-run, bound ≈ 37.5 CPU-h; descriptive reference rows only (R1-D3-HPO-REF). |

FINAL VERDICT: ACCEPTED — R1, R2 and n1 closed; no code change since d098cf62; note d3a620d8… binds launcher b6babb5d, plan 7d831adc, preflight f3bc87c1 and paper f2e134ce; five-node audit-path smoke PASS (511e0891…) @ f31f1825220e8ad83819e65859f6cc452b98d49d
