# Compute 20261211-202 — HPO-REF analysis PASS: four descriptive reference rows, D.3a/D.3b reproduce exactly; result review accepted with minors

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF reference rows (the single later
`d3_analysis analyse --hpo-ref` run of `R1-HPO-REF-STAGE-B`, unchanged by
`R1-HPO-REF-STAGE-COMPLETION-B`).
**Base.** `origin/main` `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c`.
**Queue.** `origin/coord/coordinator` `60de0069ddde367605ae5f7b499896c111edf721`.
**Report parent.** `origin/coord/compute` `373bcb281` (report 201).

**Deliverable branch.** `compute-20261211-round200` — this report, the compact reproduction
record, the full analysis output and the updated `reports/SHA256SUMS-200` — on top of report
201; pushed as `origin/compute-20261211-round200` and fast-forwarded to
`origin/coord/compute`. Publication to `main` remains the coordinator's.

## Result (six lines)

- **The single held analysis ran once and exited 0.** The detached session
  `tmux:hpo-ref-analyse-20261211a` started `2026-12-11T01:44:36Z` from the full, clean
  `39914c8f5` checkout (`STATUS_LINES 0`) and finished `01:44:40Z`; `report.json` is
  **85,070 bytes**, sha256 `6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a`.
  The output path was fresh; no second run and no overwrite.
- **The reproduction check is exact.** All of `families["D.3a"]`, `families["D.3b"]`,
  both `usage`, both `secondary`, `readings` and `design` are **byte-equal** (JSON-equal)
  to `docs/r1/reports/d3b_final_20261210/analysis.json`; the D.3a family is also equal to
  `docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json`. No difference, so no STOP.
- **Four descriptive HPO-REF reference rows** were produced: RS−A0, SMAC3−A0, RS−A2,
  SMAC3−A2, over 7 nodes × 18 instances = 126 paired instances each; they carry estimates,
  unadjusted 95 % t intervals and bootstrap intervals, **no p-value, no Holm, no verdict**.
- **The reference direction is small and uncertain** (descriptive only): RS−A0
  **−0.209 σ_node [−0.656, +0.237]**, SMAC3−A0 **+0.053 [−0.330, +0.436]**, RS−A2
  **−0.169 [−0.615, +0.277]**, SMAC3−A2 **+0.093 [−0.273, +0.459]** (unadjusted 95 % t; the
  bootstrap intervals are in the output). Nothing here is a verdict on the HPO proposers.
- **The independent result review accepted the completion with minors; no blocker.** Review
  branch `review-20261211-hpo-completion2-result` @
  `1862b3d317bb2b9c0e09f77e21139a9b5cd7813f`, file sha256
  `1cfba766f82d10966d5cbe1cc830dae839adfbfc4333573e0f93c556283baa61`; the analysis was
  allowed to proceed and did.
- **No code, note, pin or sealed file changed.** The run read D.3a/D.3b, the signed D.3b
  note, the signed rev-7 pre-declaration and the sealed HPO-REF table; it wrote only the
  analysis directory outside the sealed tree.

## Job record

| Field | Value |
|---|---|
| Stable remote name | `tmux:hpo-ref-analyse-20261211a` |
| Host / account | `deepthought` (`deepthought.etp.kit.edu`, `dwong`) |
| Kind | detached `tmux`, pane PID `1154523` |
| Started / ended | `2026-12-11T01:44:36Z` / `01:44:40Z` (4 s) |
| Script / log | `/work/dwong/hpo_ref_stage_20261210/run_analysis_20261211a.sh` / `…/analysis-20261211a/analysis-20261211a.log` |
| Output | `/work/dwong/hpo_ref_stage_20261210/analysis-20261211a/report.json`, 85,070 bytes, `6547c280…` |
| RC | `0` (`analysis-20261211a.rc`) |
| Command | `python -m r1.c3.d3_analysis analyse --d3a … --d3b … --d3b-note … --hpo-ref … --predeclaration … --out …` |
| Interpreter / threads | `/ceph/dwong/r1_prepare_20261025/venv/bin/python` (Python 3.13.15, NumPy 2.4.4, SciPy 1.17.1); `OMP/MKL/OPENBLAS/NUMEXPR_NUM_THREADS=1`; `PYTHONDONTWRITEBYTECODE=1` |
| Session / checkout after | no `tmux` server; checkout still 0 status lines, no new `__pycache__` |

The journal `intent` and `submitted` records use the same task/host/kind/key; `remote_id`
carries pane `1154523`, the script, log, output path, code `39914c8f`, analysis `e10118d3`
and note `13e3e8ab`.

## HPO-REF reference rows (descriptive; differences only)

| Contrast | Estimate (σ_node) | Unadjusted 95 % t interval | Bootstrap 95 % interval | Paired instances |
|---|---:|---|---|---:|
| RS − A0 | −0.209338 | [−0.655910, +0.237233] | [−0.662367, +0.177813] | 126 |
| SMAC3 − A0 | +0.053277 | [−0.329511, +0.436064] | [−0.338682, +0.395096] | 126 |
| RS − A2 | −0.169163 | [−0.615022, +0.276695] | [−0.620298, +0.220622] | 126 |
| SMAC3 − A2 | +0.093452 | [−0.272563, +0.459466] | [−0.280642, +0.421844] | 126 |

Each row also carries `se`, `df = 119`, `n_nodes = 7`, `n_instances = 126` and `per_node`;
none has `p_two_sided`, `p_holm`, `reject_holm` or `holm_direction`. The family status is
`descriptive (R1-D3-HPO-REF; outside the Holm families; no verdict)`. These are reference
rows, not a Holm family and not a claim about the HPO proposers.

## Reproduction check

`reports/20261211-202-reproduction.json` records the exact comparison:

| Item | Result |
|---|---|
| `families["D.3a"]` vs `d3b_final_20261210/analysis.json` | **exact** |
| `families["D.3b"]` vs `d3b_final_20261210/analysis.json` | **exact** |
| `families["D.3a"]` vs `d3a_analysis_20261201/d3_analysis_20261201.json` | **exact** |
| `usage` D.3a / D.3b | **exact** / **exact** |
| `secondary` D.3a / D.3b | **exact** / **exact** |
| `readings` / `design` | **exact** / **exact** |
| `inputs` | D.3a `85c28272…`, D.3b `81be8b5a…`, D.3b note `3410b8dd…`, pre-declaration `25960536…`, analysis `e10118d3…`, HPO table `cdd4f29f…` |

No mismatch, so the analysis is not a STOP. The only additions are the HPO-REF
`reference_rows` and `secondary["HPO-REF"]`; the previously published D.3a/D.3b numbers are
unchanged.

## Tests and review

- **No repository code or test changed this round.** The analysis is the frozen rev-7 §9
  script at `e10118d3…`; the result is the reproduction check above.
- **Independent result review:** `review-20261211-hpo-completion2-result` @
  `1862b3d317bb2b9c0e09f77e21139a9b5cd7813f`, **ACCEPTED WITH MINORS**, no blocking finding.
  The completion's six success criteria, the sealed scene, the 252-row table, the 36 audits
  and the D1–D2 conditions were all independently re-derived; the review explicitly allowed
  this single analysis to proceed.
- **Minors and disposition:** m1 (wording) — report 200's "in plan order" is the frozen
  builder's canonical `(arm, node, instance_seed, repetition)` order, which is the plan grid
  sorted by that key; the table is valid. m2 (process) — `coord/compute` advanced to
  `373bcb281` (report 201) after the review; the reviewed 200 tip `7567bd594` and its
  2-entry manifest are intact. m3 (process) — the pre-created empty `analysis-20261211a/`
  directory was not treated as a fresh file; the output file was exclusive-create and fresh.
  All three are closed or noted; none changes a number.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` base | `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c` |
| Queue `coord/coordinator` | `60de0069ddde367605ae5f7b499896c111edf721` |
| Report parent `coord/compute` | `373bcb281` |
| HPO-REF table | `cdd4f29fa3920dc66a1f603e42284b1ca934eb433504031db99f72def0d6e4bc` |
| Analysis output | `6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a` |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| D.3a / D.3b table | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` / `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5` |
| D.3b note / frozen rev 7 | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` / `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed attempt-2 note | `13e3e8ab159087cb1418a6fa11d2fef69c42a7642a077de3a755aa6c27cbc77e` |
| Result review branch / file | `1862b3d317bb2b9c0e09f77e21139a9b5cd7813f` / `1cfba766f82d10966d5cbe1cc830dae839adfbfc4333573e0f93c556283baa61` |
| Reproduced D3b analysis (target) | `docs/r1/reports/d3b_final_20261210/analysis.json` |

## What happens next

1. **Coordinator:** verify this report and the two reviews; publish/merge the HPO-REF
   reference rows and the analysis output, and update the PLAN/state. Publication to `main`
   is the coordinator's.
2. **Writer:** the four descriptive rows can enter the HPO-REF reference table with their
   denominators and unadjusted intervals; no p-value and no verdict. HPO-REF remains
   optional for submission under R1-D3-HPO-REF.
3. **A4 is still blocked on Local:** the Sweep 1 table has 653 `openml_wdbc` rows outside
   `t0_nodes` (report 201), in addition to the NaN reader; `build-inputs` will refuse until
   the reader filters them or the population is widened. The A4 Ada preflight resumes only
   from a new reviewed `code_commit`.
4. **`compute/20261211-01` theory diagnostics** is next once HPO is published and the A4 Ada
   steps are done; C1 waits on the T0 test/evaluation release; D.3c and Gemma attempt 3 stay
   blocked/deferred.

## Idle, running elsewhere, blocked

| Item | State |
|---|---|
| HPO-REF completion + analysis | **DONE/PASS** — completion `tmux:hpo-completion2-20261211b` ended `01:30:29Z`; analysis `tmux:hpo-ref-analyse-20261211a` ended `01:44:40Z`; no live session, no `dwong` Condor job |
| A4 Ada preflight | **blocked** — Local's Sweep 1 NaN + `openml_wdbc` filter fix, then a new reviewed `code_commit` |
| `compute/20261211-01` theory diagnostics | **waits** behind HPO publication + A4 Ada steps |
| D.3c smoke | **blocked** — Local/Design units and signed engineering scope |
| C1 full analysis | **waits** on the T0 test/evaluation release |
| Gemma attempt 3 | **deferred** |
| Other hosts | TASL-2 / TASL-7 / Ada not used this round; deepthought idle after the run |

## Decided alone

Ran the one analysis the note authorises, once, from the full `39914c8f5` checkout, with the
pinned analysis interpreter, after the independent result review; wrote only the fresh output
directory; did not read a label or test/evaluation partition; did not touch another user's
process; did not change code, note, pin, table or sealed file.

## Worktree inspection

The report was built in `.wt-r200` on `compute-20261211-round200` from
`origin/coord/compute` `373bcb281`; the assigned worktree stays parked on
`compute-20261209-round155` (`b787b04b9`) with no un-pushed deliverable.
