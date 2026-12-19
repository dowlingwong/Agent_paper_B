# D.3c descriptive T1 pilot · corrected stage record for Science · 19 December 2026

**Task:** `compute/20261219-76` addendum 8 / addendum 10 / addenda 11–12 (P0 preparation, tier 2; campaigns only after Science
ACCEPT + PLAN). **Revision 5 (19 Dec 2026, addenda 11–12 revision 5):** answers Local -79 addendum 3 findings 1–2 (`NOT ACCEPT`) on branch `compute-20261219-76-d3c-budget` commit `fb31ff2817234bec94d2e37ed98da278712548fc` (parent `0c551a7c0` includes Local's attack tests unchanged; supersedes revision-4 code commit `85169a97a9852e04d2aa664090a1f9b15553cd92`). Fresh or stale telemetry below `cards × (telemetry_time − started_at)` is an untrusted undercount: counted card-seconds are floored by `cards × elapsed wall time`, the watchdog STOPs before `U_max`, and settlement assigns no scientific outcome. The independent `DeadmanLeaseRelease` timer is now started in `admit()` with a clock aligned to the caller's `now` domain (optional clock/poll interval for deterministic checks). All revision-4 scientific terms, pins, budget, storage, isolation integration and cleared extracts are unchanged; affected tests **50/50 pass** (48 previous including Local's five addendum-3 attack tests + 2 new tests); 62/62 production-driver tests pass. Local rechecks revision 5 next. No other stage term changed; no launch. **Revision 4 (previous, retained):** Science r3 REVISE (`eaadc5e2…`) and Local -79 addendum 1 `ACCEPT WITH MINORS` are answered together. Branch `compute-20261219-76-d3c-budget` commit `85169a97a9852e04d2aa664090a1f9b15553cd92` (merges production candidate `e5f6413b9` over revision-3 guard commit `c13afdfe0`) adds `FUTURE_SKEW_TOLERANCE_S = 2.0`, binds `U_max = 4.655672583333333 GPU-h` explicitly as the enforced per-unit interruption limit with a per-task feasibility table, adds independent dead-man release of both leases (5 s detection + 55 s release after detection inside the 60 s per-host bound; 120 worst-case extra card-seconds in H), keeps uncapped actual consumption beside the clamped charge, extends storage to retained partial audits with a pre-attempt free-space check, and integrates `AuditIsolationGuard` in the actual search, cache and history consumers. Local -79 addendum 3 reviewed revision 4 and its findings 1–2 are resolved by revision 5 above. Prepared by Compute for the Coordinator to submit to the single Science role under
R1-BC-THREE-TIERS. **This record grants no launch, lease, model call, read, retry or publication.**
It returns **one** corrected record resolving together the items of Science rulings
`reports/20261219-sci-packets/D3C_144_STAGE_SCIENCE_RULING.md` (request digest
`db6ce76f516c4f8eeb91ae24792e603ac8dc9e247dc5ceaad1d380dbb1985667`) and its
revision 2 `reports/20261219-sci-packets/D3C_144_STAGE_R2_SCIENCE_RULING.md` (request digest
`175c64761dcd2f872980b5fb733fb5286abdcc6aa2c3f1d8a3417c463ed24267`) on the authority of
R1-BC-PARALLEL-DEC19 as corrected on research main `d4f06c705067cbaa4ac9065ef2af6444ad79fc75`
(128 GPU-h audit-inclusive cap, 144 campaigns unchanged). No D.3c production campaign, GPU lease or
protected read has started in this allocation; new-allocation spend is 0 GPU-h.

**Sources are cited as `path @ commit:lines`.** The cleared D.3c R8 record is
`docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R8.md` at
`aec206c3a1dc42f8d15e98a2d4ad2f1ff9e1e808` (sha256
`ab8aa74498b1fb30817dfb0ec776c037ef1d1f9a36cdc3c34b8b8ba8ec97225b`, referred to as **R8**).
The full cleared *B D.3c recovery* runbook section is supplied in
`RUNBOOK_D3C_RECOVERY_EXCERPT_d4f06c705.md` (lines 135–159 of
`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` @ `d4f06c705`, sha256
`30d85b7a8d35003e341881ef5da5c414a738a953d05b4ea7abaf5697121199ee`). Other cleared sources are
cited at the same research main commit `d4f06c705` unless a report commit is named.

## 1. Authority and scope

- **Owner authority:** R1-BC-PARALLEL-DEC19 (`docs/r1/PLAN.md @ d4f06c705:2406`) parallelizes B §4F,
  D.3c recovery and C SGD-DL; sets D.3c **128 GPU-h** (144 campaigns, including search, audits and
  engineering), total additional allocation 394.25 GPU-h + 48 audit CPU-h, separate from §4A; begins
  engineering now; supersedes waiting for §4A, D.3c deferral and the C CPU-only rule for these
  operations only; retains the old STOP and requires its cause resolved before production. The
  corrected 19 Dec budget row is `a3eec36b7` on `d4f06c705`.
- **Tier and decision:** R1-BC-THREE-TIERS (`canon/SCIENTIFIC_AUTHORITY.md @ d4f06c705:96-114`):
  one versioned stage record, one Science assessment before exposure, automatic bounded execution
  and collection, one support verdict on released evidence. Science owns validity, leakage,
  statistics and conclusions; Coordinator owns execution, technical acceptance and publication
  (`canon/SCIENTIFIC_AUTHORITY.md @ d4f06c705:17-19`).
- **Scope statement (runbook):** *B D.3c recovery* (`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md @ d4f06c705:135-159`)
  retains the prior Linux STOP; requires the timestamp false positive reproduced, a structured
  comparison with positive/negative fixtures, clean matched Linux receipts, lease/watchdog/
  interpreter/dataset checks, reuse of the smoke engineering measurements, CIFAR worker reserve and
  separate JAX environment, two-host verification before the first production unit, descriptive
  36 starts × A0/A2/A3/A5, 128 GPU-h cap, prior smoke on its historical ledger, both cards reserved
  whenever both are held, elapsed-time update before each four-arm start, stop if remaining full
  unit and recovery cannot fit, preserve incomplete evidence and report the gap, no dropping starts
  or drawing from another line, no additional budget from the 150 GPU-h reporting line, and the
  production stage decision and launch note. D.3c is descriptive and optional for submission
  (R1-D3-ORDER @ `docs/r1/PLAN.md @ d4f06c705:1614`; R1-STEP-ORDER (2)(c)).
- **Question and design (unchanged from R8):** on the three T1 pilot nodes `mlab_cifar10`,
  `mlgym_fmnist`, `mlgym_breakout_minatar`, compare complete policies **A0, A2, A3, A5** on **36
  starts** (12 instances per node × four arms = **144 campaigns**), **W = 20** worker runs
  (`baseline_policy = counted_in_w`), **80-call** proposer cap, `memory = history`, **K = 10** paired
  terminal audits per start, `verify_seed_policy = per_call` (`fixed_verify_call_index = null`), A5
  sidecar beside the TASL-2 worker under Q6(a), validation-only search metrics and no test/evaluation
  label read (R8:14–24, 167–181, 183–211).
- **Prior versions and STOPs:** R8 draft @ `aec206c3…`, sha256 `ab8aa744…`; this corrected record
  supersedes the `19 Dec` packet at `reports/20261219-76-d3c-stage-record/` while preserving its
  `roster.json` unchanged. Old Linux attempts a/b, the old D.3c STOP and the old smoke history are
  preserved as recorded (§3). No old STOP is reopened or erased.

## 2. Scientific terms bound to cleared records (Science item 1)

Every term below is fixed by the cleared R8 record or the cleared runbook/PLAN/canon. Where no
cleared record fixes a term, it is listed **OPEN** and Compute does not choose it. Exact quoted
passages are supplied in `R8_CITED_SECTIONS_EXCERPT.md`.

| Term | Binding (`path @ commit:lines`) | Bound content | Status |
|---|---|---|---|
| **Descriptive prediction and its digest** | R8:14–24, R8:648–667; R8 record sha256 `ab8aa74498b1fb30817dfb0ec776c037ef1d1f9a36cdc3c34b8b8ba8ec97225b` | The prediction is the **descriptive** question: how much the final program improves over the starting program under each of four fixed policies on three code-editing tasks; comparisons describe complete policies, cannot isolate the value of reading an edit, and terminal gain remains unmeasured. No directional hypothesis or quantitative effect prediction is fixed in R8. The cleared record digest is `ab8aa744…`. | Descriptive question **FIXED**; a separate directional/quantitative prediction artifact and prediction digest are **OPEN** if Science requires one. |
| **Arm controls** | R8:167–181, 188–211, 559–568, 596–646; `docs/r1/PLAN.md @ d4f06c705:2041,2058`; runbook:135–159 | Q1–Q8 fixed (engine-file hook; A0 executes applicable duplicates; 12 instances/node; W=20 + 80-call cap; `history`; Q6(a) beside-worker sidecar; outcomes (b),(d) only; threshold). Policies `counted_in_w`, `per_call`. A0: applicable duplicates, skips inert/no-op diffs, strict-improvement keep, never verifies. A2: rule layer, table prior, screen, verify, keep. A3/A5: same A2 control with frozen T1 forecasters. A5 uses `d3_sidecar_failures/v2`, frozen A1 prior `build_prior("A1", node, constants)`, >1% fresh fallback is STOP; sidecar loaded only for A5 and absent for A0/A2/A3; controller scales fixed per task; no refit/selection/calibration. | **FIXED** |
| **Terminal-tree selection** | R8:559–568, 648–653; `canon/SCIENTIFIC_AUTHORITY.md @ d4f06c705:24-25` | One fresh repetition per node/instance/arm; A0 keeps by strict improvement, A2/A3/A5 by the A2 rule layer; the terminal tree is the campaign's final program. When start equals final, the ten start-tree audits are reused once as final audits (10 runs, not 20; D.3 runs none), `Y = 0` enforced; no post-outcome selection of trees, metrics or reports. | **FIXED** |
| **Scoring and audit reuse** | R8:502–512, 590–594, 648–667, 793–800 | Ten matched audit seeds per start `72001+10i+k` (shared across the four arms); audit placement on the TASL-2 worker card serially with the same node environment and no simultaneous training; TASL-7 proposer does no audits. Per-campaign gain = oriented final-minus-start validation metric averaged over its ten matched audit seeds, divided by task `sigma_joint` (`0.018578266872881336`, `0.0040357128669948296`, `7.7516153743556515`). C6 start==final reuse exactly as above. Analysis is C7 `r1/c3/d3c_outcome.py` sha256 `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca`. | **FIXED** |
| **Contrasts** | R8:654–660, 676–709 | Per node: arm means for A0/A2/A3/A5; paired **A2−A0, A3−A2, A5−A2** with 95% intervals; **A3−A0 and A5−A0** as descriptive context; complete-pair and campaign coverage, failures and `ended_on` counts; outcomes (b),(d) only. Sensitivity emits 15 rows (5 contrasts × 3 nodes) in §5 task order and contrast order with `node`, `contrast`, `n_total=12`, `n`, `n_excluded`, `estimate`, `ci95_bootstrap`, `status`. | **FIXED** (per node) |
| **Aggregation** | R8:650–667, 676–709 | Per-node arm means and paired contrast over the 12 starts per node, each start equal weight; paired whole-instance bootstrap within node; sensitivity keeps a start for contrast A−B exactly when both arms are `card_to_itself=true` through their audits, sorted by increasing instance seed, never replace/impute/pair across starts. | Per-node **FIXED**; a cross-node pooled estimator/contrast is **OPEN** (not fixed in R8). |
| **Paired uncertainty** | R8:662–666, 682–698, 713–717 | 10,000 paired whole-instance bootstrap draws within node, NumPy `Generator(PCG64)`, seed `20261211`, linear 95% percentile intervals. Sensitivity n=6–11 uses a fresh `Generator(PCG64(20261211))` and `rng.integers(0, n, size=(10000, n))` once; n=0 null/`no_pairs`, n=1–5 mean/null/`too_few_pairs`, n=6–11 mean/bootstrap/`reduced`, n=12 copy full C7/`full`; never resample audit seeds or arms independently. | **FIXED** |
| **Multiplicity** | R8:666–667 | No Holm adjustment, p-value, confirmatory verdict or D.3a/b family inference is assigned. A stage STOP leaves coverage and resource accounting only. | **FIXED** (descriptive; no multiplicity adjustment) |
| **Exclusions** | R8:669–683, 708–709, 1071–1073, 1300–1308; `docs/r1/PLAN.md @ d4f06c705:2220,2310` | Shared campaigns marked `card_to_itself=false` are included in the full analysis; shared count reported by task and arm; sensitivity excludes a start for a contrast only as in R8:678–680. Missing campaign or unresolved flag blocks analysis and cannot reduce n. Valid scientific failure, invalid proposal, failed or nonfinite audit or signed STOP is ineligible; shared-card audit timeout/OOM is classified under R8 §8.2 first. The M9 fork/exec race is an excluded **test** id in the Linux matched suite only (PLAN R1-D3C-M9-RACE-EXCLUSION), not an evidence exclusion. | **FIXED** |
| **Divergence** | R8:1071–1073, 1300–1304 | Only failure/nonfinite-audit ineligibility and STOP are fixed; R8 has no D.3c training-divergence classification/rule. | **OPEN** — need a binding rule for D.3c evidence outcomes (do not choose it in this record). |
| **Missing outcomes** | R8:654–660, 670–674, 708–709, 1063–1070 | Complete-pair/campaign coverage, failures and `ended_on` counts are reported; missing/conflicting sharing flag must be resolved before analysis and never defaults to exclusive; missing campaign/unresolved flag blocks analysis and cannot reduce n; exactly one verified completion for each of 144 campaign keys is required before sealing analysis input. | **FIXED** |
| **Incomplete-roster reporting** | Runbook:149–159; R8:1063–1070; `canon/SCIENTIFIC_AUTHORITY.md @ d4f06c705:24-25` | Before each four-arm start update projected costs from elapsed time only; stop if remaining full unit + recovery cannot fit; preserve incomplete evidence and report the gap; do not drop starts or draw from another line; continue untouched units in roster order; never select a smaller sample after outcomes; every specified result is published also negative/inconclusive. | **FIXED** |
| **Permitted reads** | R8:180–181, 436–442, 1306–1308; `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md @ d4f06c705:24-31`; `canon/README.md @ d4f06c705:55-56` | Stage uses validation-only search metrics; produces no training data; selects or tunes no arm; reads no test label or evaluation value. Smoke outputs stay outside training, tuning, arm selection and evidence analysis; sealed labels, test partitions and evaluation values stay sealed; smoke had no terminal audits and contributes zero starts. Keep smoke and campaign data out of training and arm selection; protected access/supersession requires its own authority. | **FIXED** in scope; exact permitted-data path allowlist is **OPEN** for the launch binding. |
| **Sealed material** | R8:180–181, 1306–1308; `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md @ d4f06c705:28-31`; `canon/README.md @ d4f06c705:55-56`; `canon/SCIENTIFIC_AUTHORITY.md @ d4f06c705:29-30` | Sealed labels, test partitions and evaluation values stay sealed; a mistaken read is a STOP; earlier STOPs and closed reads remain closed; no protected read by D.3c. | Scope **FIXED**; exact sealed-tree path list is **OPEN** for the launch binding. |
| **Publication outputs** | R8:654–660, 667; `canon/SCIENTIFIC_AUTHORITY.md @ d4f06c705:13-25` | Required scientific report content: per-node arm means; paired contrasts and intervals; A3−A0/A5−A0 context; complete-pair/campaign coverage, failures and `ended_on`; outcomes (b),(d); 15 sensitivity rows; stage STOP leaves coverage and resource accounting only; an approved stage covers report and publication of artifacts that may be public and every specified result including negative/inconclusive. | Reporting content **FIXED**; exact public artifact/file manifest beyond these fields is **OPEN** (bind before launch). |
| **Responsible checks** | R8:1267–1308; `canon/SCIENTIFIC_AUTHORITY.md @ d4f06c705:17-19,108-114`; runbook:180–185 | Before signature: independent acceptance of declaration and exact code; resolve open fields; bind Linux comparison; rehash artifacts; verify launch machinery; Coordinator records stage decision, signature and PLAN row. After signature: healthy TASL-2, free TASL-7, fresh proposer/watchdog attestations, complete live Gate A under separate engineering authority, separately reviewed/signed/published launch note and binding, actual driver/wrapper/runtime/argv/hardware/ownership/input hashes, `r1/batch` dependencies pinned, final/launch fixtures regenerated at final commits, identity on all three nodes, sidecar faults, cost/audit paths, independent launch-commit acceptance, matched full paper and harness suites zero new failures and no required skip. Dispatch under signed manifest and BATCH_EXECUTION; STOP preserve/report. Roles: Science validity/leakage/statistics/conclusions; Coordinator execution/technical acceptance/publication; Compute sends ready records to Science; Local implementation/affected tests; one Science ACCEPT+PLAN binds execution/scoring/reads/reporting/publication. | Role/check structure **FIXED**; owner of an independent recomputation of the final D.3c analysis is **OPEN** if the stage requires one. |

### 2.1 Explicit OPEN terms (not chosen by Compute)

1. A separate directional/quantitative prediction artifact and its digest, if Science requires one;
   R8 fixes only the descriptive question and its record digest `ab8aa744…`.
2. A cross-node pooled estimator/contrast (R8 fixes per-node reporting only).
3. A D.3c training-divergence classification/rule for evidence outcomes (R8 fixes only nonfinite
   audit ineligibility/STOP).
4. Exact permitted-data file path allowlist and sealed-material path list for the launch binding.
5. Exact public publication artifact manifest/file list beyond the R8 reporting fields.
6. A mechanical, in-driver or launch-spec enforcement mechanism for the 128 GPU-h two-card cutoff
   — **RESOLVED in revision 4 code** on branch `compute-20261219-76-d3c-budget` @
   `fb31ff2817234bec94d2e37ed98da278712548fc` (`r1/c3/d3c_budget.py`: explicit per-unit
   interruption limit, independent dead-man release, storage guard; `d3c_audit_isolation.py`
   and consumer guards) with synthetic/integration tests. Reviewed launch-wrapper hash binding
   and launch integration remain launch-binding requirements (not yet a launch).
7. Owner/checklist for an independent recomputation of the final D.3c analysis if required.
8. Exact launch-time per-node `start_code_sha256`, `worker_cpu_list` (only TASL-2 CPUs 8–11
   exclusion is fixed), `xla_python_client_preallocate` for `torch312` (Breakout is fixed `false`),
   and per-launch proposer/watchdog/runtime paths and PIDs: these are required by the cleared
   runtime schema and R8 §9.2 to be bound in the reviewed launch binding, not in R8.

### 2.2 Revision 2 · Science scientific decisions (written verbatim into the corrected stage)

Science ruling `D3C_144_STAGE_R2_SCIENCE_RULING.md` decides OPEN items 1–3; this corrected
record adopts them verbatim and freezes them with the stage before exposure:

1. **No separate directional prediction.** The descriptive question is bound to R8 digest
   `ab8aa74498b1fb30817dfb0ec776c037ef1d1f9a36cdc3c34b8b8ba8ec97225b`. No predicted ranking, no
   effect threshold and no confirmatory test. This decision is frozen with the stage before
   exposure.
2. **No cross-node pooling.** Keep all five within-node contrasts, C7 and the 15 prescribed
   sharing-sensitivity rows.
3. **Divergence.**
   - Explicit numerical divergence, or a nonfinite required training output, is a **scientific
     failure**.
   - Failed proposals and verifications are charged under W. The incumbent is retained, and
     selective replay is prohibited.
   - Finite poor scores are preserved.
   - A baseline failure, or a failed or nonfinite terminal audit, **stops the stage**, after the
     applicable infrastructure classification.
   - Only independently confirmed eligible infrastructure losses permit recovery under R8.
   - Observations are never imputed or replaced.

Disposition of the earlier §2.1 open items: item 1 (directional prediction/effect threshold) —
resolved by Science decision 1, no separate artifact; item 2 (cross-node pooling) — resolved by
Science decision 2, none; item 3 (divergence) — resolved by Science decision 3; item 4 (path
allow/sealed lists) — bound in `PATH_BINDINGS.json` and code `d3c_audit_isolation.py` (launch-time
concrete `<launch_root>/<unit_id>` instantiated before Gate A); item 5 (publication manifest) —
bound by Coordinator note rev 2 (public eligibility, private raw receipts, coverage/resources only
on STOP/incomplete); item 6 (mechanical 128 GPU-h cutoff) — **revision 4** implemented in
`r1/c3/d3c_budget.py` on branch `compute-20261219-76-d3c-budget` @
`fb31ff2817234bec94d2e37ed98da278712548fc` with synthetic and integration tests (Local -79
addendum 1 `ACCEPT WITH MINORS`; the skew minor, per-unit limit, independent dead-man release,
uncapped ledger, retained partial audits/pre-attempt check and consumer isolation integration are
in revision 4; Local -79 addendum 3 next); item 7 (independent recomputation/sensitivity review) —
bound by Coordinator note rev 2 and pending before analysis; item 8 (launch-time values) — remains
a launch-binding requirement (TASL-2 offline). Details in §9 and §10.

## 3. Roster and provenance (Science item 2)

### 3.1 Roster

`roster.json` is **included** in the packet and verified byte-for-byte against its digest
`a0a1b50a19a662b616aa74863f79dccadb8f462e3000f56d119a2c63b4f67fda`:

- schema `d3c_stage_roster_v1`; 144 unique `campaign_ids`; 36 `roster_units`/instances;
  arms A0/A2/A3/A5; nodes `mlab_cifar10` (instances 71001–71012, audit 72001–72120, verify
  73001–74920), `mlgym_fmnist` (71013–71024, 72121–72240, 74921–76840),
  `mlgym_breakout_minatar` (71025–71036, 72241–72360, 76841–78760); 360 audit seeds total
  (72001–72360) and 5,760 reserved verify seeds (73001–78760); production root-major order
  node → instance seed → arm; campaign id exactly `d3c:<arm>:<node>__s<seed>`; engineering smoke
  seeds 79001–79002 and verify ranges 79201–79520 excluded; all seed laws fixed by R8:502–512, 514–555.
- Verification `verification.json` records the digest, uniqueness/order/count checks and the seed-law
  reconstruction; no roster value changed.

### 3.2 Prior exposure and attempt reconciliation

- **New D.3c allocation:** **0 GPU-h spent**; no D.3c production campaign, GPU lease, model call or
  protected read has started. Linux attempt c is CPU-only on TASL-7 CPUs 0–3 (0 GPU-h). No test or
  evaluation label was opened by Compute.
- **Prior engineering smoke (separate historical ledger):** signed note
  `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md` @ `d4f06c705` sha256
  `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`; result row
  `docs/r1/PLAN.md @ d4f06c705:2304`. Attempt 8 (`launch-08`) completed 8/8 Fashion-MNIST
  campaigns (seeds 79001–79002), 160/160 worker runs ok, driver exit 0; attempts 1–7 and
  launch-04/04b preparation were preserved STOPs (launch-01 missing lightgbm; launch-02 binding
  defect; launch-03 fixture mismatch; launch-04c cgroup `EACCES`; launch-05 escaping data symlink;
  launch-06 co-tenancy monitor SIGKILL; launch-07 transient foreign process; launch-04/04b stopped
  before an attempt root). Total held time across all smoke attempts including the 13 Dec staging
  lease = **13.564692 GPU-h** (smoke summary `docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md`
  sha256 `5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16`, lines 127–150;
  smoke receipt root seal `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e`,
  smoke-summary sha `c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f`). It stays on
  its historical ledger and is **not** charged to the new 128 GPU-h line unless the Coordinator
  rules otherwise; its engineering outputs stay outside training, tuning, arm selection and
  evidence analysis (`D3C_SMOKE_AUTHORIZATION @ d4f06c705:24-31`; R8:26–32, 434–442, 793–823).
  Its seeds are disjoint from production and it contributed zero starts.
- **Linux receipt attempts a, b, c (all preserved):**
  - **a** `d3c-prod-r18-linux-receipts-20261215a` terminal FAILED (engineering prep defect:
    missing `AR_HARNESS_ROOT` in the ad-hoc roster probe; six focused entries passed 222/0 skips; no
    matched suite, no receipt; root preserved); report
    `reports/20261215-10-linux-receipts-b-launch.md` @
    `fe3d368720fc0e2b5790d82cca0906f58e9430b3` (sha256 `75d60d9e450dea3839ba6cde374b0dc4225b47a18cf9dab4df9a0e25b3ab7a36`).
  - **b** `d3c-prod-r18-linux-receipts-20261215b` terminal STOP/FAILED: one new FAILED id
    `r1/tests/test_t1_g5_job.py::test_job_stops_and_refusals` (a wall-clock timestamp substring
    false positive in a byte-identical test); base 100 failed/6,570 passed/123 skipped/11 errors,
    tip 100/6,654/123/11; no matched receipt; evidence seal
    `8786548db47624595d71da5181ad1d7108fd4e93c97fe44b555e10829eb01997`; report
    `reports/20261215-10-linux-receipts-b-stop.md` @
    `10d9b4a3f0e2641b83940f73ce5fedf4100b6c08` (sha256
    `5c2d1030e938702dfc4ec8d64d310bd1df209feef6906e992fb136930fb90508`).
  - **c** `d3c-prod-r18-linux-receipts-20261219c` **PASS** terminal `2026-12-19T01:41:42Z`, exit 0,
    DONE, TASL-7 CPUs 0–3 (0 GPU-h), Codex-launched and monitored/receipt-collected by Compute after
    the 02:14 release (no repeat submission). Base `97417f5e7` tree `e5182c1c…` vs candidate
    `e5f6413b9` tree `a9339909…`; harness `51c4a169…`; interpreter
    `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` (Python 3.12.15, NumPy 2.4.4,
    pytest 9.0.3). Base 67 failed / 6,515 passed / 147 skipped; tip 68 raw failed / **67 effective**
    after the documented M9 race exclusion (`r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process`,
    R1-D3C-M9-RACE-EXCLUSION @ `docs/r1/PLAN.md @ d4f06c705:2220`), **6,599 passed**, 147 skipped;
    **zero new failure IDs**, none missing. Six focused entries PASS (2+62+62+62+12+22, 0 skips);
    roster probe 36 roots/144 campaigns; watchdog probe RELEASED in 30.199 s; remote `sha256sum -c`
    25/25 OK. Receipt `matched-suite.json` sha256
    `180e474cc919337eb754eb9194c02956f24013742020bb0cc50163bb40b69895`; run.log
    `c91013e6fa632ed96af6faeff11dc9ac61d24ac4cee9538b0aab6d49baeacb0d`; SHA256SUMS
    `150feec75feb08b43edb343598c440c22510cdd7e63ee1654d8aa6de434b79de`; DONE
    `6ea388287005c84c0e30f32e5153035a349c3f866e1c3284dfd47f0d7ced04df`; report
    `reports/20261219-75-76-status.md` @
    `00c39fa2d78d828b703790a453da0d0b57f838e7`; receipt copies in `evidence/linux-c/`; release
    note `reports/20261219-12-d3c-release.md` on `coord/infra` commit
    `e723372621d7aaadd442c08e7f554f1d92735a62` (sha256
    `0a29184bc2db729f316e8082961ba9bf25829044e5ac4db6a51d4236c14c5c88`). Old STOP and attempts
    a/b remain recorded; Coordinator technical acceptance is still required.
- **Host check (19 Dec 02:00–02:02Z, read-only):** **TASL-2 remains unreachable** (TCP
  `100.120.160.70:22` timeout from Mac and from TASL-7; SSH timeout); cannot verify host up, GPU,
  other users' jobs or disk, and cannot take a lease. **TASL-7 is reachable**: RTX 4090
  `GPU-ab72fb4a-…`, 48 MiB used / 24,564 MiB total, no compute apps, no tmux server, 297 GiB free on
  `/`; locks present but not held by any live job. Evidence
  `evidence/tasl2_tasl7_state_20261219_0200Z.txt`. Next clearing check: re-run SSH/TCP from Mac and
  TASL-7; if reachable verify host up, GPU, other users' jobs and disk before any lease. Do not wait
  on TASL-2 for other work.

### 3.3 A5 input provenance

- **A5 deployment manifest:** `docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json` @
  `d4f06c705` sha256 `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd`; composite
  deployment digest `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`; base
  `Qwen/Qwen3.5-4B-Base@1001bb4d826a52d1f399e183466143f4da7b741b`
  (`checkpoint_tree_sha256 868413fab4b89da4670ec7f8fd34905324cb811997cf983cb94f58cb4564a4ed`,
  `model manifest_sha256 395c313d0b8198ddd203b93ffb9b20be872b465b13f6de308742ffc98931e779`,
  adapter file `6783cfd2d77b6d54ff75b12878799ae1d9c7afbffd9452306e3fa0304057b8e8`,
  heads file `df9271c83c0966e87a28e150c7604a0ab41e7a62e16d12eabdc570661690645f`,
  calibration `51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551`,
  temperature `1.0392511862253513`, P4 arm pin `5b2f9da7cafd6d1a2d84185f558d4daef81a72d91d01e28aca05c45aba93a5ee`,
  host config `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908`, 13 base-file
  digests in `pins.json`); frozen A5 code digests also in `pins.json`; arms-frozen record
  `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` sha256
  `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`; A2 constants
  `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`; A3 checkpoint
  `0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3`, calibration
  `dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8`; frozen A5 version
  `A5/c3_sidecar/v1/Qwen/Qwen3.5-4B-Base@1001bb4d…` observed in preflight (node-preflight-summary
  sha256 `8987d6e45806b467400cb95978b1a0a74daef99d754430a4f945ba0979bcbe07`). No refit, selection or
  calibration is performed by D.3c (R8:411). A5 fallback/prior rule at R8:596–612.

### 3.4 Campaign-history isolation and audit → search separation

- **Fresh per-campaign history:** one fresh repetition for each node/instance/arm; each campaign
  starts with 80 proposer calls and 20 worker runs from its own start; C4 builds the prompt/features,
  exact request bytes and cache key from the **live ledger prefix** only (R8:559–583). Only the
  single verified completion supplies the scientific ledger; never combine credits, calls or results
  across attempts; keep a separate physical record of every attempt (R8:570–576). All four arms of
  an instance share initial code, dataset fingerprint, proposer and seed stream; audit seeds are
  shared across arms intentionally; verify seeds are fresh per call (R8:201–206, 510–512).
- **Audit results cannot feed back into search:** terminal audits are run **after search** to
  measure improvement (R8:19–24, 648–653); they are a distinct C6 operation on the TASL-2 worker
  with reserved audit seeds disjoint from verify seeds, and a loss during an audit interrupts the
  unit after search has finished rather than reopening search (R8:1050–1051). Search uses only
  validation-only runner metrics and never test labels/evaluation values (R8:180–181); smoke and
  engineering outputs stay outside training, tuning, arm selection and evidence analysis
  (`D3C_SMOKE_AUTHORIZATION @ d4f06c705:28-31`; R8:434–442, 1306–1308). No arm is selected or tuned
  from outcomes (R8:180–181; `canon/SCIENTIFIC_AUTHORITY.md @ d4f06c705:24-25`). Thus audits cannot
  influence search within a campaign by order, nor across campaigns because each campaign starts
  fresh with fixed seeds/policy and no cross-attempt combination. No separate mechanical/dataflow
  proof of audit→search non-influence is fixed in a cleared record; Compute has not invented one.

### 3.5 Failure preservation and no outcome-dependent selection

All attempts, failures, STOPs, partial roots and audits are preserved and reported (R8:1053–1086,
1300–1308; runbook:149–159): pause dispatch, seal incomplete attempt, preserve for reconciliation,
verify allowlisted infrastructure cause and fresh path; never choose by performance; import prior
completed campaigns/audits immutable; require exactly one verified completion per 144 keys before
sealing analysis input. No start, metric or report is dropped/replaced after seeing outcomes;
incomplete evidence is reported as a gap (R8:1063–1070; `canon/SCIENTIFIC_AUTHORITY.md @
d4f06c705:24-25`). Old STOPs, smoke history and Linux attempts a/b are preserved (§3.2).

