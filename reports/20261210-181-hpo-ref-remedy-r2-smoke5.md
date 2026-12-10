# Compute 20261210-181 — HPO-REF remedy r2: R1/R2/n1 applied; five-node audit smoke PASS

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF preparation, remedy-A recheck section
(`tasks/compute/20261210-01-hpo-ref-prep.md`, "Remedy A review: ACCEPTED WITH CONDITIONS
`760694d2`"). `compute/20261210-02` — D.3c code-diff sidecar smoke: unchanged, still **BLOCKED**
at its six prerequisites (report 166); no new work this round.

**Base.** `origin/main` `f09d73f19b1470de4467d15b4cf90609a0993201`; queue `origin/coord/coordinator`
`4a1518ee63b93db6243f464cc0fe1d978e3dfd6c` ("HPO remedy accepted with conditions; edits + 5-node
smoke carded"); deliverable base `origin/compute-20261210-hpo-remedy` `d098cf62246d34947148b286565233e59709e747`
(report 180); report parent `origin/coord/compute` `d2b29ef4dc4cc65ab61e91851445af2c1b049a3d`.

**Deliverable branch.** `compute-20261210-hpo-remedy-r2` @
`f31f1825220e8ad83819e65859f6cc452b98d49d`, pushed to
`origin/compute-20261210-hpo-remedy-r2`. The previous deliverable branch
`compute-20261210-hpo-remedy` was fast-forwarded to the same tip (no force push, `d098cf622..f31f18252`).

## Result (five lines)

- **R1 applied.** The re-issued note now tells the signer to copy to the **new path
  `docs/r1/authorizations/hpo_ref_20261210b.md`**, never overwrite `hpo_ref_20261210.md`; that path is
  named in the production `--note` command and must be the path in the PLAN release row.
- **R2 applied.** The note states explicitly that signed note `hpo_ref_20261210.md` (`b2c4fa1f…`) is
  **superseded for any launch**, and the attempt-1 campaigns under `stage-20261210f/run` are **never
  audited, never read for an outcome and never tabled**.
- **n1 applied.** The stale `387960d2…` note hash in the remedy record is replaced by the final note
  hash `d3a620d8…`; all note references now carry the final hash.
- **Five-node audit-path smoke PASS.** The five nodes the first smoke skipped ran RS / seed 6301
  through the audit phase: **5/5 campaigns, 100/100 worker successes, 0 failures, 50/50 finite audit
  seed runs, 0 audit errors** (receipt `smoke.json` sha256 `511e0891…`). No production launch.
- **Ready for the coordinator's short recheck.** No code byte changed; the tier-E verdict on
  `d098cf62` still covers the launcher, tests and preflight. Author's remedy-A row and the signed
  `hpo_ref_20261210b.md` are still required before any production run.

## What changed

| File | Change |
|---|---|
| `docs/r1/authorizations/HPO_REF_STAGE_REISSUE_DRAFT_20261210.md` | R1 new signed path, R2 supersession/never-audited statement, five-node smoke subsection; final sha256 `d3a6208652b1769b0030fecd80d401baf3e614fcde2120d45290ee7b18e2f85` |
| `docs/r1/reports/hpo_ref_remedy_20261210/RECORD.md` | R1/R2/n1 resolution, five-node smoke record, updated hashes and next steps |
| `docs/r1/reports/hpo_ref_remedy_20261210/smoke5_driver.py` | External driver; overrides only the in-memory smoke selection, no committed launcher byte changed |
| `docs/r1/reports/hpo_ref_remedy_20261210/smoke5-20261210a/{smoke.json,cotenancy.log,run.sh,SHA256SUMS}` | Engineering-only PASS receipt and its captures |

The note's key block is byte-unchanged (same `plan_sha256` `7d831adc…`, `launcher_sha256`
`b6babb5d…`, `preflight_receipt_sha256` `f3bc87c1…`, `paper_commit` `f2e134c…`). Only prose outside
the block changed.

## Five-node audit-path smoke

Job: tmux `hpo-ref-smoke5-20261210a`, pane pid **377961**, deepthought, started
`2026-12-10T12:07:33Z`, ended `12:13:30Z` (5.9 min wall). Driver
`/work/dwong/hpo_ref_stage_20261210/smoke5_driver_20261210.py`; output
`/work/dwong/hpo_ref_stage_20261210/smoke5-20261210a`; log
`/work/dwong/hpo_ref_smoke5_20261210a.log`, final `EXIT=0` and `verdict: PASS`. It ran the exact
production envelope (same e1 worker, `WORKER_PINS`, CPU block 0–23, thread caps, cache and §7.2 audit
runner); only the in-memory smoke selection was overridden (RS, seed 6301, audit seeds 6311–6320).

| Node | Worker successes / runs | Failure classes | Audit runs | Audit status |
|---|---|---|---|---|
| `openml_climate` | 20 / 20 | none | 10 | finite, no error |
| `openml_credit_approval` | 20 / 20 | none | 10 | finite, no error |
| `openml_ionosphere` | 20 / 20 | none | 10 | finite, no error |
| `openml_sonar` | 20 / 20 | none | 10 | finite, no error |
| `tabular_mlp` | 20 / 20 | none | 10 | finite, no error |

Totals: 5 campaigns / 100 charged worker runs / 100 successes, 0 failures; 50 audit seed runs, all
finite, 0 audit errors. The RS-only mean is 47.498 s per campaign (first `openml_climate` campaign
warms the cache at 86.749 s; the other four 37.0–38.7 s) and 23.109 s per audit, a primary-only
projection of 4.9425 h. This is reported as a conservative coverage check, not substituted for the
mixed-arm projection in the note; the full-stage projection and 37.54 h bound are unchanged.

## Tests and checks

| Check | Result |
|---|---|
| `pytest -q r1/tests/test_d3_hpo_stage.py` against the pinned harness `9bb41680` | **22 passed** (r2 rerun; code unchanged) |
| Full `r1/tests` base vs code tip | unchanged from report 180: same 136 FAILED/ERROR IDs, zero new; the r2 commits are docs-only |
| `git diff --check` | clean |
| Note key block | byte-unchanged against `d098cf62`; plan/launcher/preflight bindings unchanged |
| Committed smoke manifest | `sha256sum -c` 3/3 OK (`smoke.json`, `cotenancy.log`, `run.sh`) |
| Sealed/test/T1 read | none; the smoke is ENGINEERING_ONLY and writes no outcome table |

## Review

The tier-E remedy review is **ACCEPTED WITH CONDITIONS @ `760694d2`** (`review-20261210-hpo-remedy-claude`).
R1/R2/n1 are applied; the recommended five-node smoke is PASS. This r2 addendum is **submitted for the
coordinator's short recheck**; no new tier-E review is claimed. The review branch and its verdict on
`d098cf62` are unchanged.

## Required hashes

| Item | SHA-256 |
|---|---|
| Final re-issued note | `d3a620d8652b1769b0030fecd80d401baf3e614fcde2120d45290ee7b18e2f85` |
| Five-node smoke receipt `smoke5-20261210a/smoke.json` | `511e0891b9ad1f0220d989bf6d07ce53494b966fa35ac480dc6ccf8aa87baada` |
| Five-node `cotenancy.log` | `d18b00106740490083bb9197a3e2029ccb86998a700b9588f6f508e10d653a64` |
| Five-node driver | `4d1e559979e2417a31fa83eb7523f90f8b2305b2fca02ba41312b34bf0a97ec1` |
| Five-node wrapper `run.sh` | `6af7328b3a5edf9bf5357a263333c243719f1cfee9aac2f404d9c5547ca606bd` |
| Five-node remote full-output seal | `42225d4e39acdc05d54ce08c197f54d538db1c11036e08780e0e1d9d0aed46bf` |
| Launcher (unchanged) | `b6babb5df75de6c64306be9f77d2a3461a3ac173e4292bf123ee39e81f7116bb` |
| Canonical plan (unchanged) | `7d831adc567c1ecbe2e2b8d0b24ab3f084c567516174404e757d45df9f76c51e` |
| Preflight receipt (unchanged) | `f3bc87c1f2276b3d4ece6bb4487e13b63f2e07f79266b3e6eba38fd609474738` |

## Live state, idle and blocked

| Item | State |
|---|---|
| `hpo-ref-smoke5-20261210a` | ended PASS at 12:13:30Z; journal has the intent + submitted record with the same key and remote ID |
| HPO-REF production | **not running**; attempt 1 remains the sealed STOP scene (`stage-20261210f/run`), never audited or tabled; launch waits on the author's remedy-A row and signed `hpo_ref_20261210b.md` |
| deepthought | no tmux server, no HPO/`d3_analysis` process after the smoke; CPU load normal; no new lease held |
| deepthought2 / TASL-7 | read-only check: no Paper B process; only the old `mem_sample_*` tmux sessions on deepthought2 |
| Ada / TASL-2 | not reachable from this worker shell (DNS/permission); last all-host read is report 180 at 11:24–11:40Z, which found no Paper B job |
| `compute/20261210-02` D.3c | **BLOCKED** at its six prerequisites (report 166); Local/Design own them |
| A4 item 9 | waits on Local's runner and coordinator admission; A4 item 10 host check already PASS (report 178) |
| Gemma attempt 3 | deferred behind HPO-REF and the D.3c smoke |

## What happens next

1. **Coordinator:** short recheck of this r2 addendum (R1/R2/n1 + five-node smoke), then take remedy A
   to the author. On the author's row, publish the signed note at the **new path
   `docs/r1/authorizations/hpo_ref_20261210b.md`** and the release row (R1-HPO-REF-STAGE-B).
2. **Author:** sign `hpo_ref_20261210b.md`; never overwrite `hpo_ref_20261210.md`.
3. **Compute after publication:** update the launch checkout to the docs-only descendant containing
   the signed note, verify the `approved: true`/`signed_by: author` binding, then launch exactly once
   with `--stage-dir /work/dwong/hpo_ref_stage_20261210/stage-20261210g --note
   …/hpo_ref_20261210b.md --jobs 8`; report per batch, seal, independent review, then the single
   `d3_analysis analyse --hpo-ref` run. Do not relaunch attempt 1.
4. **Next round should check:** the coordinator's short recheck verdict, the signed note's
   publication/release row, and whether D.3c prerequisites or A4 item 9 became ready. No Paper B job
   should be running.

**Decided alone:** used an external driver override instead of changing the frozen launcher (so the
launcher/plan/preflight hashes stayed bound), reported the five-node RS-only projection without
substituting it for the mixed-arm production projection, kept the note unsigned, and launched no
production work. The old `compute` worktree still carries stale staged round-155 changes; this round
used a fresh worktree and did not touch them.

Publication to `main` remains the coordinator's.
