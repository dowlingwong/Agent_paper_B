# HPO-REF CPU stage: launcher, inert preflight and draft stage note (independent tier-E review, Claude)

**Reviewed.** `compute-20261210-hpo-ref` @ `b5bf358244b9464e91e54dffadcd9cf2f12681e2`, on main `76533ec88`.
Report 167 is on `coord/compute` @ `0ab17d3d`. Earlier worker-routed reviews: `review-20261210-hpo-ref-stage` NOT
ACCEPTED @ `14080a6c`, then r3 ACCEPTED @ `b5bf358`.

| File | SHA-256 |
| --- | --- |
| `docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md` (draft note) | `8a22c0bba6d3453b40c27b7798a63c003ae0141be8977e28551a9322a43c7986` |
| `r1/c3/d3/hpo_stage.py` (launcher) | `5ee0920142e311984e621952ba725c950e3aaed106ec15e0f478aa8663b27ff2` |
| `r1/c3/d3/hpo_audit_exec.py` | `f519f6f587c7f2ac590faf7debec79037ffd21a7b40e08f31fc696c8f14a9785` |
| `docs/r1/reports/hpo_ref_stage_20261210/preflight.json` / `plan.json` | `ddea02ee…` / `b7e8b4bd…` (`SHA256SUMS` verifies) |
| `r1/c3/d3_hpo_ref.py`, `r1/c3/d3/hpo_runner.py` (units on main, accepted at `ff7961b4`) | `769f9768…`, `bf317eec…` |

**Method.** Fresh clone, committed bytes only; nothing ran on deepthought. I checked the following against PLAN
R1-D3-HPO-REF and frozen rev 7 §§4.1, 5.8, 7.2, 8, 9, 10 and 11:
- the launcher and audit subprocess;
- the method units;
- the plan and preflight receipts;
- the D.3a sealed outcome table on main (`docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json`);
- the D.3 campaign manifest.

I read no label, metric or outcome value.

## What is right

- **Pins.** The pre-declaration and analysis files on the branch hash to the frozen rev 7 values (`25960536…`,
  `e10118d3…`). The launcher checks them against frozen constants, not only against the note. The launcher and
  SMAC pins (`f2362f0c…`) match the note.
- **(1) Method.**
  - **Grid:** 7 nodes × {RS, SMAC3} × 6201–6218 × 1 = 252 campaigns. Totals: 5,040 charged runs at most, 10,080 RS
    draws, 2,520 SMAC asks, 2,520 primary audit seed runs. `_check_constants` enforces all of these, and no smoke
    seed is in the grid.
  - **RS:** a PCG64 draw seeded with the instance seed plus 10⁶·rep, one draw per step. Each draw is canonicalised
    to its active keys. It is skipped and not charged if it equals the incumbent (a no-op) or any configuration
    already executed. This is rev 7 §5.8's rule, the same canonical-active-key de-duplication the rule layer uses.
    Otherwise it is kept iff Δ̂ > 0. RS stops at W or at 80 draws.
  - **SMAC3:** `HyperparameterOptimizationFacade`, `deterministic=True`, `seed = instance seed + rep`, an initial
    design of 4 configurations plus the default (5 in total), `crash_cost = 0`, the worst cost for −metric. Every
    ask is charged, and the incumbent is SMAC's.
  - **Validators:** `ENDED_ON_HPO`, `HPO_PROPOSAL_CAP = 80` and the validators in `d3_analysis.py` are the frozen
    ones. They refuse `proposal_cap` for SMAC3, LLM calls and a GPU model.
  - **Configuration spaces:** loaded from the pinned harness config and checked against the declared table. This was
    accepted in the unit review.
- **(2) Comparability.**
  - The plan's seven start-config hashes **equal the D.3a sealed table's `start_config_hash` per node**, which I
    checked against `d3a_g7_20261201`.
  - The instances 6201–6218 and audit seeds 6701–6880 (K = 10) are the same.
  - The OpenML cache (`3843b53c…`, manifest `1987cc00…`) is the D.3a production-route cache.
  - The audit runs `hpo_runner.audit_cpu_campaign` (G6) in a separate e1 subprocess whose interpreter is probed
    against §7.2 (3.13.15, scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1). The method is identical to
    Y's.
  - `check_pair` in the frozen analysis refuses a table whose noise, σ, repetitions or starts differ from D.3a's.
- **(3) Accounting.** `manager_calls` is 0 and RS/SMAC proposals are a separate `proposals` field. Worker runs come
  from the sealed `charged_runs.json`. The pooled failure gate is 18.53 % over all charged failures, which is rev 7
  §10.
- **(4) Inert preflight.** It only parses, hashes, imports and probes the interpreters with `-c` snippets. It writes
  only to a fresh absolute directory outside the checkout. Any FAIL is recorded and then raised, and an existing
  output directory is refused. The receipt records `inert: true`, 0 worker runs and 0 manager calls.
- **Production launcher.** Before anything runs it re-verifies:
  - the signed note: `approved: true`, `signed_by: author`;
  - the plan, receipt, launcher, analysis, pre-declaration, cache and SMAC hashes;
  - that the worker and audit interpreters re-probe identically;
  - that `paper_commit` is an ancestor of the launch commit with only `docs/` or `r1/tests/` changes since;
  - that `r1/` is clean, untracked files included;
  - that `run/` is fresh.

  On any exception it writes `STOP.json` plus a seal. Nothing resumes.

## Findings

**B1 (blocking): the campaign worker environment is not D.3's.**
- The bound campaign worker is `/home/dwong/anaconda3/bin/python3`. It runs Python 3.12.2 with
  **scikit-learn 1.5.1, NumPy 1.26.4, pandas 2.2.2, SciPy 1.13.1** (`preflight.json` → `worker`).
- D.3's campaign workers ran scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3 and SciPy 1.17.1. That is the Ada audit
  shim, recorded in the D.3 campaign manifest `route.environment.packages`.
- Rev 7 §7.2 item 4 states that campaigns and audits share exactly that package basis.

R1-D3-HPO-REF puts RS and SMAC3 "in place of the manager", with nothing else changed. But every worker run that
drives HPO-REF's keep and incumbent decisions would be computed under a different scikit-learn and NumPy, and an
MLP's convergence and the models' numerics differ across those versions. The declared contrasts RS−A0, SMAC3−A0,
RS−A2 and SMAC3−A2 (`CONTRASTS_HPO`) would then mix the proposer with the worker environment.

The launcher records the worker's identity but pins no versions for it. **Fix:**
- Run campaign workers under an interpreter with the D.3 package basis. The probed e1 venv
  `/ceph/dwong/r1_prepare_20261025/venv/bin/python` qualifies (same four packages; Python 3.13.15, which differs
  from Ada's 3.11.12 exactly as §7.2(4) already discloses).
- Add `WORKER_PINS` equal to the four §7.2 versions, checked at preflight and launch.
- Re-run the inert preflight and rebind the note.

**M1: no smoke, no real-path worker evidence and no CPU-hour budget.**
- Rev 7 §11 says "the HPO-REF unit projects [worker CPU] from its smoke". No HPO-REF smoke has run, and the
  preflight is inert by design.
- The note gives no CPU-hour figure, only "report CPU time".
- No real worker has run in the bound environment. An inert preflight cannot catch a broken worker path (compare the
  D.3b a02 chunk where every run failed).

**Required:**
- Before signature, run a short ENGINEERING smoke on the D.3 smoke seeds (6301–6302, outside the grid): one RS and
  one SMAC3 campaign per node type, or at least `digits_mlp` and one `openml_*`, in the exact production envelope.
- Report charged runs, **worker successes and failure classes per campaign** (rc 0 alone is not a pass), the audit
  completion, and a measured CPU-hour projection. Rev 7's basis is about 3.3 worker-h for the 2,520 audit runs plus
  the 5,040 campaign runs.
- Put the projection and the smoke receipt hash in the note.

**M2: no CPU lease, affinity or co-tenancy record on deepthought.** Rev 7 §7.2 makes the audit operator protocol "16
workers, at least 10 of 40 cores free, `cotenancy.log`". The D.3 audit launcher writes `cotenancy.log`
(`audit_launcher.py:444`); the HPO-REF stage writes none. The stage only checks `os.cpu_count() − workers ≥ 10` and
the load at preflight:
- There is no taskset and no lock file.
- Thread counts are unbounded: 8 concurrent campaigns, each with multithreaded BLAS.
- Nothing prevents overlap with later deepthought work (C1, the A4 gate, terminal audits).

**Required:**
- Run campaigns and audits under a declared CPU block and lock, for example a `cpus-<a>-<b>.lock` with taskset, as
  the D.3 route did on Ada.
- Write a co-tenancy log at the start and end of each campaign and audit (count and memory only).
- State in the note that HPO-REF does not overlap other deepthought evidence jobs.
- Reconcile `workers: 16` with the production `--jobs 8`.

**M3: the note's analysis section is missing.** The note never says how the table is analysed. Rev 7 §9 specifies:
- one later `python -m r1.c3.d3_analysis analyse --d3a <sealed D.3a table> --d3b <sealed D.3b table> --d3b-note
  <signed D.3b note> --hpo-ref <table> --predeclaration <rev 7>` at `e10118d3`;
- the reference contrasts RS/SMAC3 − A0/A2, as differences only, with no p-value and no verdict;
- the D.3a and D.3b families recomputed as a reproduction check that must equal the published families exactly,
  where a difference is a STOP;
- a STOP of HPO-REF stops only these rows.

The note must state this, with the input table paths and digests (D.3a `d3a_g7_20261201`, D.3b `d3b_final_20261210`)
and the exclusive-create output path.

**m1.** Both bash blocks in the note end their lines with `\\`. Copied into a shell, that passes a literal backslash
and breaks the command. Use single `\`.

**m2. Suite claim.** The full `r1/tests` comparison was collected at `4d0969cd`: base 147 failed / 5,413 passed;
branch 147 / 5,427, with identical IDs. The suite at the exact tip `b5bf3582` was still running when the report was
written. Collect it and compare its FAILED/ERROR IDs before merge. `test_d3_hpo_stage.py` (15 passed) covers the
launcher, but only with injected runners and audits.

**m3. Success criterion wording.** The note's "Success" should add worker-success counts per campaign. A campaign
with zero successful worker runs halts and is reported before the table is built.

**m4. Audit totals.** The note says `Y(w)` snapshots and every kept incumbent are audited "in addition". It should
give an upper bound on audit seed runs, so the CPU budget covers it: at most 4 snapshots plus keeps ≤ 20, times K,
per campaign.

## Answers to the brief

1. **Rev 7 conformance.** Yes for the methods, W, spaces, seeds, §8 validators, the RS de-duplication and the
   declared and deterministic SMAC configuration. The facade, initial design and log scales are rev 7's
   "proposed" values, and the author's signature adopts them.
2. **Same starts, instances, seeds, cache and audit method as Y.** Yes. **The campaign worker environment is not
   (B1).**
3. **Accounting.** Separated correctly.
4. **Preflight.** Inert and fails closed. **Lease and isolation are not adequate (M2).**
5. **Note.** Missing: the CPU-hour budget and smoke (M1), the analysis step (M3), the worker environment pin (B1),
   lease and co-tenancy (M2), and the success wording (m3). The question, data boundary, launch conditions and STOP
   rules are present.
6. **Tests.** Adequate for the launcher logic. The tip suite must still be collected (m2).

**Stage note accepted:** none at this tip. A re-review is needed after B1, M1–M3 and m1 are fixed and the inert
preflight is re-run, giving a new `plan_sha256`, receipt and note hash.

## What the author would approve (plain summary, once fixed)

The author would approve one descriptive CPU stage on deepthought. Random search (with the same duplicate-skipping
rule as the LLM arms) and SMAC3 each replace the LLM manager on D.3's seven T0 nodes, for the same 18 instances,
the same start configuration and the same 20-run budget. That makes 252 campaigns, at most 5,040 worker runs and no
LLM calls. Each final configuration is audited exactly as D.3's outcome Y is: 10 seeds, the e1 environment,
deepthought. The result is reported as differences against D.3a's A0 and A2, with no p-value and no verdict,
whichever way it falls. It changes no D.3a or D.3b result, which the analysis must reproduce exactly.

The cost is CPU only: about 5,000 short worker runs plus at least 2,520 audit seed runs, on the order of a few tens
of worker-hours. The exact figure comes from the required smoke, and there is no GPU. Production launches only from
the signed note, with the reviewed code at the exact commit, the bound inert preflight, matching worker and audit
environments, and a fresh stage directory. It stops on any pin mismatch, an unadmitted worker error, a pooled failure
rate above 18.53 %, a failed audit seed, or any read of a sealed or test partition.

FINAL VERDICT: NOT ACCEPTED — changes required (B1 campaign worker environment differs from D.3's scikit-learn 1.8.0 / NumPy 2.4.4 / pandas 3.0.3 / SciPy 1.17.1 basis; M1 real-path smoke and CPU-hour budget; M2 CPU lease, affinity and co-tenancy log on deepthought; M3 analysis section in the note; m1–m4) @ b5bf358244b9464e91e54dffadcd9cf2f12681e2
