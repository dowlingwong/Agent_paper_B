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

## 4. Admission against the 128 GPU-h cap and bounds (Science item 3)

### 4.1 Complete four-arm admission calculation

- **Unit and charging:** one admission unit is **one task start with all four arms and their paired
  terminal audits scheduled together** (R8:1045–1051; runbook:135–159). Charge actual held
  card-seconds on **both** cards whenever both are held; one hour held on both cards = **2 GPU-h**;
  include engineering, search, staging, idle-held, distinct audits, failed attempts and retries;
  separate ledgers for §4A, §4F, D.3c and C; no borrowing (R8:793–823; `canon/COMPUTE.md @
  d4f06c705:96-97`; runbook:143–152).
- **Spend / reservation at preparation:** new D.3c spend **0 GPU-h**; D.3c hardware reservation
  **none** (no GPU lease or job). Separate existing lines/obligations that must not be touched or
  charged: §4A confirmation pair/roots/services untouched and out of scope; §4F 2+2+260 GPU-h + 48
  audit CPU-h; C 2.25 GPU-h (0.017873252 used, 2.232126748 remaining on TASL-7). Historical D.3c
  smoke 13.564692 GPU-h stays on its historical ledger. No D.3c campaign is launched by this record.
- **Measured projection (smoke-backed, unchanged):** search central **77.68** (lower 61.89; stress
  133.74 all-Breakout full-cap); distinct audit trees add **8.466053** (same-tree 10 runs) to
  **16.932107** worker-only (20 runs) GPU-h; both-held audit add **16.932107–33.864213** GPU-h.
  Audit-inclusive totals (`pins.json`/`budget.json`; R8:793–823):
  lower one-staging 70.3561/78.8221/78.8221/95.7542; central 86.1461/94.6121/94.6121/**111.5442**;
  stress 142.2061/150.6721/150.6721/**167.6042** (order: worker-only same-tree, worker-only
  distinct, both-held same-tree, both-held distinct).
- **Headroom and cutoff arithmetic:** hard cap **B_cap = 128.0000 GPU-h**; planned central
  both-held projection **111.5442 GPU-h** → central headroom **128.0000 − 111.5442 = 16.4558
  GPU-h** for engineering, recovery and release. The stress case **167.6042 > 128** can exceed the
  cap, so admission is checked at every complete unit.
- **Admission test before each four-arm start:** let `S` = booked actual new-allocation GPU-h from
  card-held seconds on both cards (including failed attempts/engineering), `Q` = outstanding
  committed/reserved GPU-h for admitted or started-but-unacquitted units (currently 0), `B = 128 −
  S − Q`; let `U` = projected cost of the **next complete four-arm unit including its audits with
  both cards held whenever both are held**, updated from elapsed time only (not from outcomes), plus
  recovery/engineering allowance; let `R` = release allowance. Admit only if `B ≥ U + R`. Otherwise
  **stop admitting**, preserve incomplete evidence and report the gap; never drop starts or select a
  smaller sample. At central average the 16.4558 GPU-h headroom is about 5.31 starts
  (111.5442/36 = 3.09845 GPU-h per start average), an illustrative check only; the actual next-unit
  projection from elapsed time controls every admission.
- **Release allowance:** R8 §8.3 release timing (R8:980–1037) nominally releases within 50.25 s
  after last heartbeat and Gate A requires release within **60 s** of loss (R8:1031–1037); wrapper
  release timeout 55.0 s (`tools/d3c_production_wrapper.py @ e5f6413b9`). Reserve at least 60 s per
  TASL-7 release = **0.016667 GPU-h** on that card (worker lease and both cards charged whenever
  held) inside `R`; measure actual release in Gate A (R8:984; 1031–1037).
- **Enforceable two-card cutoff (revision 4):** the cleared operating rule is charge both cards,
  check elapsed cost at every complete unit, stop when the admission guard refuses, preserve
  incompleteness and report at once (runbook:143–152; R8:815–823, 1045–1086, 1300–1308).
  `r1/c3/d3c_budget.py` @ branch `compute-20261219-76-d3c-budget` commit
  `fb31ff2817234bec94d2e37ed98da278712548fc` implements the wrapper outside the cleared driver:
  `B = 128 − S − Q`, admit only if `projected ≤ U_max` and `B ≥ U_max + R + H`, with
  **`U_max = (133.74 + 33.864213)/36 = 4.655672583333333` GPU-h explicitly bound as the enforced
  per-unit interruption limit** (`UNIT_DEADLINE_CARD_SECONDS = 16760.4213`), not an average.
  Task feasibility under that limit (per admission unit = one start with four arms + audits):
  `mlab_cifar10` central 16.21/12 + 33.864213/36 = 2.291506 GPU-h; `mlgym_fmnist` central
  20.54/12 + 33.864213/36 = 2.652339 GPU-h; `mlgym_breakout_minatar` central 40.93/12 +
  33.864213/36 = 4.351506 GPU-h; the all-Breakout full-call stress upper bound is
  `U_max = 4.655673` GPU-h for every task, so no task is structurally unable to finish inside
  the limit. `R = U_max` recovery reserve once; `H = 2 hosts × 60 s / 3600 = 0.0333333333` GPU-h
  includes independent-release detection latency (5 s) + release after detection (≤55 s) per host,
  worst-case extra card-seconds **120** = H. `DeadmanLeaseRelease` gives an independent timer
  path and fallback release for both hosts even if the watchdog stalls or its primary release
  hook fails (TASL-7 host watchdog nominal 50.25 s from last heartbeat; TASL-2 host dead-man/lease
  expiry bound in the launch wrapper); tests simulate stall + primary hook exception and record
  detection latency/fallback. **Cost ledger:** `state.spent_card_seconds` is the clamped charged
  ledger while `state.actual_spent_card_seconds` and per-unit `actual_card_seconds`/`actual_gpu_h`
  keep uncapped actual consumption alongside it (overrun test: charged 128 GPU-h, actual 200
  GPU-h). Skew tolerance `FUTURE_SKEW_TOLERANCE_S = 2.0` clamps a timestamp within 2 s to `now`
  and STOPs beyond 2 s / negative / non-finite. Distinct audits are inside `U_max`; hard deadline
  `U_max × 3600` card-seconds calls a controlled stop/release hook (never `os.kill`); uncertain/
  missing/stale telemetry counts conservatively; interrupted or post-STOP units get no scientific
  outcome. **Storage guard:** `D3CStorageGuard` records base admission space checks and a
  pre-attempt free-space check before each further attempt (see §4.2). Synthetic/integration tests:
  `r1/tests/test_d3c_budget.py`, `test_d3c_audit_isolation.py`,
  `test_d3c_budget_isolation_attack.py` (Local unchanged), `test_d3c_revision4.py`,
  `test_d3c_isolation_integration.py` (43/43 pass); `test_d3c_production.py` 62/62 pass. Local
  addendum 3 recheck of integration/isolation is required before launch.
- **Stop on uncertainty:** hold ambiguity for review; stop on unknown job state, conflicting
  receipt, unreconciled cost, missing/contradictory monitor record, uncertain ownership, malformed
  marker, refusal/operator error, pin/seed/hardware violation, data-boundary breach or evidence
  change (R8:841–847, 966–972, 1030, 1057–1058, 1084–1086, 1300–1308).
- **Timeouts never decide scientific outcomes:** the proposal-run budget (G.1b-based 3 × slowest
  census record) decides only on an exclusive-card attempt (R8:585–595; R1-NO-TIMEOUT @
  `docs/r1/PLAN.md @ d4f06c705:1636`; `canon/COMPUTE.md @ d4f06c705:96-97`); a timeout/OOM on a
  shared card is an infrastructure loss excluded and recovered with all audits (R8:849–857); LLM
  and sidecar inference read deadlines are removed (R8:611–612, 1156); no wall-clock limit decides
  a check/outcome. A shared-card audit timeout/OOM follows §8.4 before the audit STOP rule
  (R8:1071–1073, 1300–1304).

### 4.2 CPU, memory, storage and retry bounds

| Bound | Fixed value and source | Status |
|---|---|---|
| **CPU (worker)** | TASL-2 worker CPUs must exclude **8–11**; worker cgroup v2 sibling delegated scope `driver_cgroup_scope`/`worker_cgroup_parent` under `app.slice`, live fork/join probe; `worker_memory_limit` at least 8 GiB and covering reserve; swap 0 (`R8:584–595,1152-1153`; `d3c_production.py @ e5f6413b9` lines 836–860,1578–1590; `canon/COMPUTE.md @ d4f06c705:85-86`). | Exclusion/cgroup **FIXED**; exact `worker_cpu_list` and TASL-7 proposer CPU set **OPEN** (launch binding; R8 requires checked per-card and CPU leases). |
| **Memory** | Worker reserve **≥1,110 MiB** every task; headroom **2,048 MiB**; A5 sidecar reserve **9,360 MiB**; minimum free A0/A2/A3 = **3,158 MiB**, A5 = **12,518 MiB**; sidecar peak measured 9,748 MiB total (402 idle + 9,346 incremental); enforce zero forecast/training overlap, sidecar absent outside A5, peak ≤ reserve, zero foreign processes at admission/campaign end (`R8:614-631,777-791,825-857`; `d3c_production.py @ e5f6413b9` lines 102–107, 906–966, 1022–1060). | **FIXED** |
| **Storage** | Coordinator storage binding + `storage_projection.json` schema `d3c_storage_projection/v2`: smoke basis 163,605,218 B /8 = 19.50 MiB/campaign; per-campaign bound **150 MiB** = search 25 + terminal audits 25 + up to 2 retained failed attempts × (25 MiB attempt tree + 25 MiB retained partial audits/evidence); **retained partial audits are included**. 144 campaigns = **21,600 MiB = 21.09375 GiB** total output/tree; each host requires **2× + 5 GiB = 47.1875 GiB (50,667,192,320 B)** free at admission and every unit boundary, else admission stops. **Further-attempt space check:** before each further (recovery/escalation) attempt `D3CStorageGuard.pre_attempt_check` refuses unless `free_bytes ≥ retained_bytes + attempt_worst_case_bytes (50 MiB) + 5 GiB margin` and records free/retained/required/allow in persisted state; tests cover allow/refuse. TASL-7 had 297 GiB free at 02:02Z 19 Dec; TASL-2 must pass before admission. |
| **Retry / recovery** | One unit = one campaign plus its C6 audits; after confirmed infrastructure loss rerun **only the affected unit** from initial state in a **fresh** attempt directory with same command, assignment, seeds, pins, hardware class and caps, audits afresh, never resume a partial ledger/audit; import prior completions immutable; require one verified completion per campaign key; **automatic retry disabled**; R1-CARD-SHARE has no numerical limit on confirmed infrastructure losses; a second or later loss on one campaign needs exactly one matching coordinator-signed `r1_d3c_recovery_escalation/v1` for a further attempt; allowlisted causes verified; valid scientific failure/invalid proposal/failed or nonfinite audit/signed STOP ineligible; reported/charged once per physical execution (`R8:1043-1137`; `R1-D3C-PRODUCTION-AUTHOR-RULINGS @ docs/r1/PLAN.md @ d4f06c705:2310`). | **FIXED**; all failed attempts count against the 128 GPU-h cap. |

## 5. Pins and missing bindings added (Science item 4 / missing pin map bindings)

`pins.json` (corrected `d3c_stage_pins_v2`) retains the 37 candidate pin hashes, all independently
re-hashed by Compute at `e5f6413b9` (37/37 match; `candidate_pinned_files_sha256`) and adds the
missing deployment/interpreter/dataset/environment bindings:

- **Deployment:** candidate commit `e5f6413b98ecbc309eee34c4063bc365c4c405a9` tree
  `a93399096c90f4fe189aa993507c67c70f280f8d` = `a9d93b127f4b3844de34dd7d3290cf9572e5abc8`
  (tree `fe95d91ae6a09161a4c24fbe9832e8cd0c3a67aa`) + Codex test-only fix
  `r1/tests/test_t1_g5_job.py` sha `bea5edc5…`; production driver/runner/tree/wrapper/watchdog/
  heartbeat/tests hashes retained; harness `51c4a169…` tree `932aabe5…` with 4 file pins; proposer
  model `gemma4_31b` GGUF `2959c1b0…` (19,598,489,952 bytes), llama-server `b70f4882…` (0.7.0-dev
  build 1 commit 620d222), smoke runtime/identity/attestation hashes, fixed flags/decoding/schema
  from `proposer_pins.json` sha256 `4a558b7bf7d7c1cc44da77b91f8af00f2bee1b7e951929df3212a917d91b3b90`
  (per-launch PID/observed_utc/GPU/lease/URL/argv paths regenerated at launch per R8 §8.3/§9.2);
  sidecar deployment manifest `8f507a54…`, composite `a27ed3f1…`, all 13 base-file digests, 5 code
  digests, launcher `feb9e250…`, health adapter `02e74522…`, host config `bb0c7251…`, temperature
  `1.0392511862253513`; watchdog wrapper `9177031e…`, watchdog `9f76088f…`, heartbeat sender
  `2a525c21…`; production runtime schema `d3c_t1_descriptive_runtime/v1`. Candidate is **not on
  `origin/main`**; Coordinator must publish/merge and rebind exact launch commit/pins (Codex merge
  check in §6 gives clean merge tree `1f4593be2d9ae132cbe3fd498727fc7ef3d4b153`).
- **Revision 4 integration code:** branch `compute-20261219-76-d3c-budget` @
  `fb31ff2817234bec94d2e37ed98da278712548fc` merges production candidate `e5f6413b9` and modifies
  `r1/c3/d3c_production.py` (`14951193…`), `r1/c3/d3c_control.py` (`045e8e6e…`),
  `r1/c3/d3c_audit.py` (`d12ce2af…`), guard files (`d3c_budget.py` `e7430c00…`,
  `d3c_audit_isolation.py` `0df87f3e…`) and tests (`test_d3c_budget.py` `7e3f5e14…`,
  `test_d3c_revision4.py` `75ff6949…`, `test_d3c_revision4_attack.py` `17740ce7…`,
  `test_d3c_isolation_integration.py` `af7288af…`; Local attack file `e443fc5d…`). Candidate pins for the 34 untouched files remain verified
  (37/37); the three modified production/consumer files are pinned at the revision-4 commit in
  `revision5_modified_candidate_files_sha256`/`revision5_code_files_sha256`. Merge trees:
  `origin/main 8c6c59df7 + fb31ff281 = 1dc017f49c20d754688ecb4bf6edd68379efd07c`;
  `d4f06c705 + fb31ff281 = 5f35745ed3293a29c3d1c828f9d3f5d2425bf02d`; Coordinator must merge
  the branch with the candidate and rebind the exact launch commit/pins before any launch. The
  cleared extracts (`reports/20261219-76-d3c-pins-extract.json`,
  `reports/20261219-76-d3c-deployment-index.json`,
  `reports/20261219-76-d3c-deployment-pins.json`,
  `reports/20261219-76-d3c-path-bindings.json`) are top-level JSON files under `reports/`, each
  ≤ 40 KB, and byte-match the packet copies.
- **Interpreters:** TASL-7 driver `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3`
  (Python 3.12.15, NumPy 2.4.4, LightGBM 4.7.0 — R8:1152; `d3c_production.py @ e5f6413b9` lines
  115–119); TASL-2 `torch312`
  `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` (Python 3.12.16, NumPy 2.5.4,
  torch 2.6.0+cu124) for `mlab_cifar10` and `mlgym_fmnist`; TASL-2 `jax312`
  `/home/dowling/r1_tracks/t1_tasl/envs/jax312/bin/python` (Python 3.12.16, NumPy 2.5.4,
  JAX 0.4.35, `XLA_PYTHON_CLIENT_PREALLOCATE=false`) for `mlgym_breakout_minatar` (R8:757–775;
  `node-preflight-summary.json`; driver lines 115–119).
- **Datasets / node manifests:** `mlab_cifar10` data path
  `/home/dowling/r1_tracks/t1_tasl/data/mlab_cifar10`; manifest-list
  `1693274e5c77288a4c62c0a3d1338ca2bf3db32a50aba8ab2aaae81d01754e46`; data-manifest
  `43fdf860d14167926815428e09cb507f491cc7504fec8fd228bc2d8974f408a3`;
  `mlgym_fmnist` data path `/home/dowling/r1_tracks/t1_tasl/data/mlgym_fmnist`; manifest-list
  `a53c0d8e4a1ec4e814a0b3d71dccc5d04ebcfab32262887d2de1718cd72a02bd`; data-manifest
  `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32`; `mlgym_breakout_minatar`
  no data dir (gymnax simulator), manifest-list
  `36cd924f98e66b3c82664ee1b540551d766fea36044b184fce122102d667094e`, data-manifest `null`;
  source harness `51c4a169…` re-staged per node before admission (R8:757–770;
  `node-preflight-summary.json`; `runtime-08.json` dataset_manifest_path). Node-kit
  `start_code_sha256` and per-node `node_spec_sha256` are per-launch runtime fields to bind at
  launch (OPEN item 8 in §2.1).
- **Environments:** `torch312` = Python 3.12.16/NumPy 2.5.4/torch 2.6.0+cu124/jax null;
  `jax312` = Python 3.12.16/NumPy 2.5.4/torch null/JAX 0.4.35/`XLA_PYTHON_CLIENT_PREALLOCATE=false`;
  `xla_python_client_preallocate` for `torch312` is not fixed in R8 (OPEN item 8; runtime schema
  requires a boolean). Exact launch-time envs/argv/paths go into the reviewed runtime/launch
  binding (R8:1283–1294).
- **Linux receipt:** bound at `e5f6413b9` on Linux attempt c, matched-suite receipt `180e474c…`,
  zero new failure IDs after R1-D3C-M9-RACE-EXCLUSION, raw 67/68 failure counts retained; old STOP
  and attempts a/b preserved. Coordinator technical acceptance still required.
- **Batch dependencies:** R8:1289 requires pinning every `r1/batch` dependency used by this driver
  in the launch binding; not fixed in the current pin map — **OPEN** for launch binding.

## 6. Codex merge check and integration checks (Science item 4 / carried check)

- **Codex merge check (carried from `compute/20261219-76` addendum 8):** isolated `git merge-tree`
  of `d4f06c705` + `e5f6413b9` gives clean tree
  **`1f4593be2d9ae132cbe3fd498727fc7ef3d4b153`**; all 37/37 pin hashes in `544ac529f` agree; roster
  hash unchanged; `diff --check` flags only the existing blank EOF line `d3c_production.py:5463`
  (preserve the pinned bytes); one differing transitive import among 96 static local files:
  `d3/snapshots.py` via `d3/adapter.py`; D.3c uses its own recorder and calls only `Constants` and
  `build_prior` from `adapter`. **Compute independently reproduced** the merge tree
  `1f4593be2d9ae132cbe3fd498727fc7ef3d4b153`, verified 37/37 candidate pin hashes and the roster
  digest; candidate bytes are unchanged.
- **Final integration checks (required before any launch):** Coordinator item 4 of the ruling
  (timestamp reproduction and positive/negative structured-comparison fixtures; whether the shared
  `test_t1_g5_job` failure affects recovery) still outstanding; Coordinator technical acceptance of
  Linux receipt and candidate; publish/merge candidate and rebind exact launch commit/pins;
  live Gate A two-host rehearsal, fresh proposer/watchdog attestations, final/launch fixtures,
  identity on all three nodes, sidecar faults, cost/audit paths, matched full paper and harness
  suites zero new failures and no required skip (R8:1211–1263,1283–1294). TASL-2 must be healthy
  and both hosts' disjoint leases verified before GPU work. No automatic transition from smoke or
  into analysis. These gates may not be bypassed and no phase work is authorized by this record.

- **Revision 4 merge/integration check:** `git merge-tree --write-tree origin/main fb31ff281`
  is clean tree `1dc017f49c20d754688ecb4bf6edd68379efd07c`; `git merge-tree --write-tree
  d4f06c705 fb31ff281` is clean tree `5f35745ed3293a29c3d1c828f9d3f5d2425bf02d`. The original
  Codex candidate merge check `d4f06c705 + e5f6413b9 = 1f4593be…` remains recorded. Consumer
  guard calls are cited in §10.2 and `PATH_BINDINGS.json`; integration tests cover actual search,
  cache/audit and history consumers.

## 7. Open blockers and required order

1. **Science ACCEPT on this corrected record + PLAN row** required (no execution).
2. **Open scientific terms from §2.1** (divergence; cross-node pooling; separate prediction digest
   if required; exact permitted/sealed/public manifests; any independent recomputation owner)
   require Science decision; Compute has not chosen them.
3. **Coordinator item 4** (timestamp reproduction/fixtures and shared `test_t1_g5_job` recovery
   effect) and **publish/merge of candidate `e5f6413b9`** with exact launch commit/pins rebound.
4. **Missing bindings from §2.1/§5** (storage bound; mechanical 128 GPU-h cutoff; exact CPU lists,
   `torch312` XLA flag, per-node `start_code`/`node_spec`, `r1/batch` dependencies, launch-time
   proposer/sidecar/runtime argv and paths) must be bound in reviewed launch/runtime materials.
5. **TASL-2 reachability** is still unreachable (02:00–02:02Z check); recheck SSH/TCP and verify
   host, GPU, other users' jobs and disk before any lease; do not wait on it for other work.
6. **Linux receipt:** PASS at attempt c, old STOP/attempts a/b preserved; Coordinator technical
   acceptance outstanding.
7. **After ACCEPT + PLAN + launch binding:** live Gate A two-host rehearsal, fresh attestations,
   final and launch fixture receipts, identity/fixture checks, then execute the approved 144
   campaigns with the admission/cutoff rule in §4 and collect; one Science result verdict. No
   campaign, GPU lease or protected read is authorized now.

## 8. Files and hashes (all under `reports/20261219-76-d3c-stage-record/`)

- `D3C_STAGE_RECORD_20261219.md` (this corrected record)
- `pins.json` (`d3c_stage_pins_v2`; 37 candidate pins + added deployment/interpreter/dataset/
  environment/bounds/open bindings; sha256 in `packet_hashes.json`/`SHA256SUMS`)
- `roster.json` (unchanged; sha256 `a0a1b50a19a662b616aa74863f79dccadb8f462e3000f56d119a2c63b4f67fda`)
- `budget.json` (updated admission/cutoff/release/reservation/recovery fields)
- `RUNBOOK_D3C_RECOVERY_EXCERPT_d4f06c705.md` (complete cleared B D.3c recovery section, lines
  135–159)
- `R8_CITED_SECTIONS_EXCERPT.md` (exact cited R8 passages with line numbers)
- `verification.json` (independent Compute checks: merges, pins, roster, citations, line counts)
- `packet_hashes.json`, `SHA256SUMS` (all regular files in this packet; `sha256sum -c` verified)
- `evidence/linux-c/` (Linux attempt c receipt copies, unchanged), `evidence/tasl2_availability_20261219.txt`,
- **Revision 4 additions:** updated `pins.json`, `budget.json`, `storage_projection.json`,
  `PATH_BINDINGS.json`, `verification.json`, `packet_hashes.json`, `SHA256SUMS`; updated
  `evidence/d3c_budget_isolation/` (revision 4 guard/consumer/test copies, `INDEX.json`,
  `test_output.txt`); top-level extracts `reports/20261219-76-d3c-pins-extract.json`,
  `reports/20261219-76-d3c-deployment-index.json`,
  `reports/20261219-76-d3c-deployment-pins.json`,
  `reports/20261219-76-d3c-path-bindings.json` (each ≤ 40 KB); report
  `reports/20261219-76-addendum-12-revision4.md`.

  `evidence/tasl7_state_20261219_0115Z.txt`, `evidence/tasl2_tasl7_state_20261219_0200Z.txt`

## 9. Revision 2 · enforceable bound, audit isolation, bindings and storage (Science REVISE r2)

### 9.1 Enforceable 128 GPU-h bound (`r1/c3/d3c_budget.py`, tests `r1/tests/test_d3c_budget.py`)

- **Code delivery:** branch `compute-20261219-76-d3c-budget` commit
  `c13afdfe0cb382608b2c980b2aed7e0e0c47f641` (on parent research main
  `542ccbe21b87b6e967e4ddb7b1053cbe4ba6aada`; initial guard `1610e2778`, fixes `4ec13689a`,
  attack-test merge `c13afdfe0`); files `r1/c3/d3c_budget.py`,
  `r1/tests/test_d3c_budget.py`, `r1/tests/test_d3c_audit_isolation.py`,
  `r1/tests/test_d3c_budget_isolation_attack.py` (Local attack file unchanged); copies and hashes in
  `evidence/d3c_budget_isolation/`; **tests 30/30 pass** in 0.041 s.
- **Exact constants (quantified once):**
  - Cap **128.0 GPU-h**; 36 four-arm start units; each unit's worst-case cost
    `U_max = (stress search 133.74 + stress both-held distinct audits 33.864213) / 36 =
    4.655672583333333 GPU-h` (distinct audits are inside `U_max`; audit budget is not double
    counted).
  - Recovery reserve **R = U_max = 4.655672583333333 GPU-h** (exactly one worst-case affected/
    recovery unit; not duplicated in the formula).
  - Both-host release reserve **H = 2 hosts × 60 s / 3600 = 0.03333333333333333 GPU-h**
    (120 card-seconds; R8 `60 s` release bound per host).
  - Admission gate **U_max + R + H = 9.3446785 GPU-h**; before admitting unit:
    `B = 128 − S − Q` (S booked/uncertain card-hours; Q outstanding reservations, currently 0)
    and admit **only if** `projected ≤ U_max` and `B ≥ U_max + R + H`; otherwise raise `BudgetStop`,
    set persistent stop state and admit nothing. Central 36-start projection 111.5442 GPU-h still
    fits; stress stops before exhaustion.
- **Held-card-second watchdog:** counts both cards' held seconds from lease/heartbeat logs;
  missing/stale telemetry (>30 s gap) charges conservative wall × held cards; hard deadline
  `U_max × 3600 = 16,760.4213` card-seconds triggers a persisted safe budget STOP and calls a
  caller-supplied **controlled** stop/release hook (bounded by 60 s per host; never `os.kill`).
  Interrupted units are preserved as `status=interrupted`, `outcome=null`,
  `scientific_outcome_assigned=false`; uncertain settlement charges at least `U_max + H` and never
  records a scientific outcome. The guard refuses further admission while stopped.
  **Revision 3 fixes (Local -79 findings 1-7):** future/backward telemetry is untrusted and cannot
  suppress the hard deadline; non-finite, negative or overflowing telemetry gives a persisted safe
  STOP with finite stored values; the STOP event/state is persisted before the release hook, a hook
  exception is recorded and re-raised while the STOP stays persisted; `settle` withholds any
  scientific outcome after a deadline, uncertainty, STOP or overrun; audit-instance reuse binds
  source/current attempt IDs; an overrun charge is clamped at the remaining cap with separate
  `requested_card_seconds` and `overrun_clamped` fields.
- **Synthetic test evidence:** `test_d3c_budget.py` covers central 36-unit fit, refusal of a
  projected unit > U_max, stress stopping at 26 admitted units before exhaust (spent + R + H ≤ 128),
  stalled unit with no telemetry hitting the hard deadline and calling the stop hook once,
  lost-telemetry conservative counting, interrupted settlement with no outcome, recovery
  admission gate including R and H exactly once, and state round-trip; plus regression tests for
  future/backward/non-finite/overflow telemetry, stop-hook exception persistence, post-STOP outcome
  withholding, overrun clamp, recursive nested history keys and attempt binding, and Local -79
  attack tests merged unchanged. Local brief recheck is required before launch integration.

### 9.2 Audit isolation, allowed/sealed paths (branch `compute-20261219-76-d3c-budget` @ `c13afdfe0`)

- **Code:** `r1/c3/d3c_audit_isolation.py` and `r1/tests/test_d3c_audit_isolation.py` (tests pass).
  `PathPolicy` + `AuditIsolationGuard` + `make_fresh_unit_root` enforce: fresh exclusive unit root
  per attempt/retry; prior unit/audit roots refused for read and write (including symlink and
  hardlink escapes); reads only under cleared read-only roots or current unit root; writes only
  under current unit root/write roots; sealed paths/markers and shared cache roots refused;
  history accepts only current-unit live pre-action ledger entries with no audit/outcome fields at
  any nesting depth in dicts or lists (revision 3); audit reuse allowed only same-unit/same-tree/
  same-attempt start==final with explicit source/current attempt binding (R8:648–653), never
  cross-unit or cross-attempt. Tests cover prior audit/campaign reads, symlink/hardlink escape,
  sealed/cache/outside-allowlist refusal, history cross-unit/audit-key rejection including nested
  keys, same-unit/same-tree/same-attempt reuse, fresh retry roots and the merged Local -79 attack
  suite.
- **Bound path policy:** `PATH_BINDINGS.json` (sha256 in `packet_hashes.json`) lists cleared
  read roots (TASL-7 proposer model/server/interpreter, TASL-2 torch312/jax312 envs and the two
  data roots, A5 base/artefacts, cleared repo/harness, current unit inputs), unit-local write roots
  (search/audits/logs/ledger/evidence), sealed paths/markers (test/eval/sealed partitions) and
  shared cache roots; prior roots are never in read/write allowlists. Launch binding instantiates
  `<cleared_repo_root>`, `<cleared_harness_root>`, `<launch_root>` and `<unit_root>` before Gate A;
  the guard refuses any path outside the allowlist and all prior unit roots.

### 9.3 Cleared deployment bindings supplied (`deployment_bindings/`)

`deployment_bindings/INDEX.json` binds byte copies and source `path @ commit`/sha256:
`D3C_PREDECLARATION_DRAFT_20261215_R8.md` (`aec206c3…`, sha `ab8aa744…`),
`DEPLOYMENT_PINS.json` (`d4f06c705`, `8f507a54…`), `C3_ARMS_FROZEN_20261208.md` (`4818c70b…`),
`D3C_SMOKE_AUTHORIZATION_20261213.md` (`d4f06c705`, `519ff57e…`), `a1_a2_constants.json`
(`6cb2199b…`), `d3_constants.json` (`4f5f686b…`), `trackp_ada_v1.json` (`bb0c7251…`),
`proposer_pins.json` (`fa2e1215f`, `4a558b7b…`), `node-preflight-summary.json` (`8987d6e4…`),
`D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md` (`5cd0148c…`),
`D3C_144_CAMPAIGN_PROJECTION_20261215.md` (`f5051ff1…`). All deployment/artifact references in
`pins.json` resolve to these supplied files or their pinned hashes.

### 9.4 Storage projection (all three tasks, terminal audits, retained failed attempts)

`storage_projection.json`: smoke root 163,605,218 B /8 campaigns = 19.50 MiB/campaign; bound
25 MiB/campaign covers all three tasks (datasets external read-only/not copied; logs/tree
variance); components = search 25 MiB + up to 2 retained failed attempts 50 MiB + terminal audits
(up to 20 runs/campaign) 25 MiB = **100 MiB/campaign**; 144 campaigns = **14,400 MiB =
14.0625 GiB** total; each host must have **2× + 5 GiB = 33,920 MiB = 33.125 GiB** free at
admission and every unit boundary, else admission stops. TASL-7 had 297 GiB free at 02:02Z 19 Dec;
TASL-2 must pass before admission. Failed/partial evidence is retained, never deleted.

### 9.5 Publication and pre-analysis review (Coordinator note revision 2)

- **Public eligibility:** publish only aggregate per-node results, contrasts, coverage, failures,
  STOPs and resources; raw receipts containing sealed/non-public material (validation partitions,
  labels, sealed paths) stay private on hosts/in a private evidence directory with published
  digests only. On stage STOP or incompleteness the report gives **coverage and resources only**
  (completed units, failures, STOP reason, GPU-h, CPU-h), with no contrasts or effect estimates
  (R8 STOP rule). Every R8 reporting field, campaign receipt, failure/STOP record, attempt/cost
  ledger, pin and verification output is accounted for without selection (public eligible vs
  private with digest).
- **Before analysis on real rows:** Local independently reviews the analysis/sensitivity code
  (five within-node contrasts, C7, 15 sharing-sensitivity rows) including boundary fixtures (zero
  pairs, all-failed arms, ties, single eligible start, nonfinite inputs) and must PASS;
  Coordinator independently recomputes final per-node summaries from raw rows field by field.
- **Prior receipts retained:** roster, cap, old STOP, smoke ledger, Linux attempts a/b/c and
  corrected record preserved; this is paperwork only; no launch/read/retry.

**Status:** corrected preparation record revision 5 only; no launch authority, no GPU work, no
protected read, no retry, no release. Local -79 addendum 3 recheck of revision 5 and Coordinator
Science resubmission are next. Publication to `main` belongs to the Coordinator.

## 10. Revision 4 · answers to Science r3 REVISE (eaadc5e2…) and addendum 11

### 10.1 Resource bound (Science r3 item 1)

- **Per-unit cap, not an average.** `U_max = (133.74 + 33.864213)/36 = 4.655672583333333 GPU-h`
  is explicitly bound as the enforced interruption limit per admission unit
  (`PER_UNIT_INTERRUPTION_LIMIT_GPU_H = U_MAX_GPU_H`; `UNIT_DEADLINE_CARD_SECONDS =
  16760.4213` card-seconds; hard deadline raises a persisted budget STOP). Task feasibility using
  the smoke projection (search central per node over 12 admission units + stress distinct audits
  per unit 33.864213/36): `mlab_cifar10` **2.291506 GPU-h**, `mlgym_fmnist` **2.652339 GPU-h**,
  `mlgym_breakout_minatar` **4.351506 GPU-h**; each task's stress upper bound is U_max
  (all-Breakout full-call case), so every task can finish inside the limit. Tests:
  `test_d3c_revision4.py::test_per_unit_interruption_limit_and_task_feasibility`.
- **Independent bounded release.** The TASL-7 host-side release watchdog
  (`tools/d3c_proposer_release_watchdog.py`) detects heartbeat silence in ≤20 s and releases within
  its 50.25 s nominal path (inside 60 s); `DeadmanLeaseRelease` in `r1/c3/d3c_budget.py` provides
  an independent timer/fallback release for **both** leases when the budget watchdog stalls or
  the primary release hook fails. Detection latency is **5 s** and release after detection is
  bounded by **55 s** per host, so `H = 2 hosts × 60 s / 3600 = 0.03333333333333333 GPU-h`; the
  worst-case extra card-seconds are **120** (= H), included once in `ADMIT_RESERVE_GPU_H =
  U_max + R + H = 9.3446785 GPU-h`. Tests:
  `test_revision4.py::test_independent_deadman_releases_both_leases_if_primary_hook_fails_or_watchdog_stalls`,
  `test_guard_exposes_independent_deadman_after_admission`,
  `test_h_includes_detection_latency_and_worst_case_extra_card_seconds`.
- **Uncapped cost ledger.** `settle` keeps `charged_card_seconds` (clamped at remaining cap) and
  also records `actual_card_seconds`/`actual_gpu_h` plus cumulative
  `state.actual_spent_card_seconds`/`snapshot().actual_spent_gpu_h`; the event records both
  charged and actual GPU-h. Overrun test: charged 128 GPU-h, actual 200 GPU-h, both preserved.
- **Skew tolerance (addendum 11).** `FUTURE_SKEW_TOLERANCE_S = 2.0`; within tolerance a future
  timestamp is clamped to `now` and does not STOP; beyond 2 s (tested 2.1 s), negative or
  non-finite remains untrusted and STOPs. Two tests added in `test_d3c_budget.py`; core affected
  tests **32/32 pass** (30 previous including unchanged Local attack tests + 2 skew tests).

### 10.2 Verifiable bindings and consumer integration (Science r3 item 2)

- **Cleared extracts (top-level under `reports/`, ≤40 KB each):**
  `reports/20261219-76-d3c-pins-extract.json` (key pins from `pins.json`),
  `reports/20261219-76-d3c-deployment-index.json` (`deployment_bindings/INDEX.json`),
  `reports/20261219-76-d3c-deployment-pins.json` (`DEPLOYMENT_PINS.json`),
  `reports/20261219-76-d3c-path-bindings.json` (`PATH_BINDINGS.json` schema
  `d3c_path_bindings/v2` with `isolation_key = [admission_unit_id, campaign_id, attempt_id]`).
  Packet copies: `D3C_STAGE_RECORD_20261219.md`, `pins.json`, `PATH_BINDINGS.json`,
  `deployment_bindings/INDEX.json`, `deployment_bindings/DEPLOYMENT_PINS.json`.
- **Isolation key.** `AuditIsolationGuard` now binds `admission_unit_id` (task start / four-arm
  admission unit), `campaign_id` (`d3c:<arm>:<node>__s<seed>`) and `attempt_id`; history and
  audit-reuse checks compare all three; earlier campaigns/arms/prior attempts are prior
  read/write roots refused by `check_read`/`check_write`; live ledger `final_outcome` is allowed
  as the current campaign's own pre-action ledger field while nested audit/outcome keys and
  foreign campaign/attempt rows are refused.
- **Integration evidence — actual consumers and guard call in front (`file:line` at commit
  `fb31ff281`):**
  - **Search:** `r1/c3/d3c_production.py:3842` `ProductionHarnessCampaign.run` calls
    `guard.check_read(node_dir)` at `:3846` and `guard.check_write(runs_root)` at `:3847` before
    `harness.run_v2_diff_campaign`; `run_production` at `:5056-5068` obtains/checks
    `unit_guard.check_read(node_dir)` and `unit_guard.check_write(target)` before
    `R.run_campaign`; `build_production_campaign_factory` at `:4061-4103` passes the guard into
    the campaign and `D3CController`.
  - **Cache:** `r1/c3/d3c_audit.py:115-116` `Cache.__init__` checks `guard.check_read(cache)`/
    `guard.check_write(cache)`; `:170` `Cache.put` checks write before appending;
    `:259-264` `audit_campaign` checks campaign read/audit write/cache path;
    `r1/c3/d3c_production.py:4135-4136` `run_production_audit` checks read campaign/write audit
    and passes the guard to `A.audit_campaign` (`:4145-4147`).
  - **History:** `r1/c3/d3c_control.py:90` `D3CController._prefix` calls
    `guard.check_read(ledger_path)`, `:93` `guard.validate_history(rows)`, `:99`
    `guard.validate_history(prefix)` before `d3c_features.history_rows_from_prefix` consumes
    the prefix.
  - **Integration tests (one per consumer):**
    `r1/tests/test_d3c_isolation_integration.py::SearchConsumerIntegrationTests`
    (current allowed; node tree pointed at prior audit refused before harness call),
    `CacheConsumerIntegrationTests` (current cache allowed; prior audit/shared cache roots
    refused; prior campaign refused before audit), and
    `HistoryConsumerIntegrationTests` (current attempt live ledger prefix allowed; prior root,
    foreign campaign row, and nested audit key refused). All pass in the 43-test revision-4
    suite.

### 10.3 Storage against R8 recovery (Science r3 item 3)

`storage_projection.json` v2 includes retained partial audits: search 25 MiB + terminal audits
25 MiB + up to 2 retained failed attempts × (25 MiB attempt tree + 25 MiB retained partial audits)
= **150 MiB/campaign**, 144 campaigns = **21,600 MiB = 21.09375 GiB**; each host requires
**2× + 5 GiB = 47.1875 GiB = 50,667,192,320 B**. `D3CStorageGuard.pre_attempt_check` refuses any
further attempt unless `free_bytes ≥ retained_bytes + attempt_worst_case_bytes (50 MiB) +
host_margin_bytes (5 GiB)` and records the check in persisted state/events; base admission records
the per-host check. Tests:
`test_d3c_revision4.py::test_projection_includes_retained_partial_audits`,
`test_base_admission_and_pre_further_attempt_space_check_recorded`.

### 10.4 Tests and evidence

- Core command (pinned worker venv Python 3.12.8, `AR_HARNESS_ROOT` set only for imports):
  `PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python -B -m unittest r1.tests.test_d3c_budget
  r1.tests.test_d3c_audit_isolation r1.tests.test_d3c_budget_isolation_attack
  r1.tests.test_d3c_revision4 r1.tests.test_d3c_isolation_integration` → **43/43 passed**
  (32 core + 7 revision4 + 4 integration).
- Additional affected tests: `pytest -q -p no:cacheprovider r1/tests/test_d3c_audit.py
  r1/tests/test_d3c_per_call_integration.py r1/tests/test_d3c_runner.py
  r1/tests/test_d3c_production.py` → **94 passed, 1 skipped, 0 failed** (12 passed/1 skipped
  audit+per-call, 20 runner, 62 production). Full logs in
  `evidence/d3c_budget_isolation/test_output.txt`; evidence `INDEX.json` pins the revision-4
  code/test copies at commit `fb31ff281`.
- **No authority created:** no D.3c launch, lease, GPU, campaign, model call or protected read.
  Science ACCEPT/PLAN, Local addendum 3, launch binding (PATH_BINDINGS/guard factory/prior
  roots), reviewed wrapper hash, TASL-2 health and full launch/technical checks remain required.


## 11. Revision 5 · Local -79 addendum 3 findings 1–2 cleared (CPU/code only; no launch)

Local -79 addendum 3 (`coord/local` `0fafe1800`) reviewed revision 4 and returned **NOT ACCEPT**
with one blocking budget defect and one launch-path integration condition. Revision 5 answers both
without changing any revision-4 scientific term, pin, budget, storage, isolation binding or extract:

1. **Fresh undercounting telemetry cannot pass the per-unit cap.** In
   `r1/c3/d3c_budget.py::counted_card_seconds`, held-card wall time is
   `cards × max(0, now − started_at)`. If `observed_card_seconds` is below
   `cards × max(0, last_telemetry_at − started_at)` (the telemetry counter undercounts held
   card-seconds), the unit is marked `telemetry_undercount` / `telemetry_invalid` / `uncertain`,
   counted card-seconds are at least the held-card wall time, the watchdog persists a STOP and
   calls the controlled release hook before `U_max`, and `settle()` withholds any scientific
   outcome. A stable `1e-9` card-second tolerance avoids false mismatch at exact equality.
   Reproductions: Local's
   `test_d3c_revision4_attack.py::test_fresh_undercounting_telemetry_cannot_pass_per_unit_cap`
   and `::test_fresh_undercounting_telemetry_is_floored_by_held_card_wall_time`; additional
   revision-5 test
   `test_d3c_revision4.py::test_undercounting_fresh_telemetry_stops_below_deadline_and_withholds_outcome`.
2. **Independent dead-man timer is actually started, with a consistent clock convention.** In
   `D3CBudgetGuard.admit()`, when release callbacks are configured, `DeadmanLeaseRelease` is armed
   and `start()`ed, so an independent daemon poller detects watchdog silence after the 5 s
   detection latency and releases through the primary/fallback channel (inside the 60 s per-host
   bound already counted in H). The timer clock is aligned to the caller's first `now` so epoch,
   monotonic and synthetic test clocks cannot pre-fire or silence it; an optional clock and
   `deadman_poll_interval_s` allow deterministic checks. `settle()`/`stop()` stops the poller.
   Tests:
   `test_d3c_revision4.py::test_guard_starts_independent_deadman_timer_on_admit_and_stops_on_settle`
   and Local's
   `test_d3c_revision4_attack.py::test_independent_deadman_timer_thread_releases_after_detection_latency`.

**Revision-5 evidence.** Branch `compute-20261219-76-d3c-budget` @
`fb31ff2817234bec94d2e37ed98da278712548fc`: `r1/c3/d3c_budget.py` sha256 `e7430c00…`,
`r1/tests/test_d3c_revision4.py` `75ff6949…`, `r1/tests/test_d3c_revision4_attack.py`
`17740ce7…` (Local unchanged); all other revision-4 code/test files unchanged. Affected command:
`PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python -B -m unittest -v r1.tests.test_d3c_budget
r1.tests.test_d3c_audit_isolation r1.tests.test_d3c_budget_isolation_attack
r1.tests.test_d3c_revision4 r1.tests.test_d3c_isolation_integration
r1.tests.test_d3c_revision4_attack` → **50/50 passed** in 0.304 s (log
`evidence/d3c_budget_isolation/test_output.txt`). Production consumers are unchanged from
revision 4 (62/62 production tests at revision 4). Merge trees:
`origin/main 8c6c59df7 + fb31ff281 = 1dc017f49c20d754688ecb4bf6edd68379efd07c`;
`d4f06c705 + fb31ff281 = 5f35745ed3293a29c3d1c828f9d3f5d2425bf02d`;
`origin/main d0316a5dd + fb31ff281 = 10bfc535c76b2402738fe65436bcd44610f507cd`.
No D.3c launch, lease, GPU work, campaign or protected read occurred.


## Revision 6 · 19 Dec 2026 — Science r4 REVISE (`20261219-d3c-144-stage-r4`)

**Bindings and code.** Current guard branch `compute-20261219-76-d3c-budget` @ **`d791ec17e82099bcf9d89388f2e693aab96586c8`** (parent revision-5 `fb31ff2817234bec94d2e37ed98da278712548fc`; historical candidate `e5f6413b9`, revision-4 `85169a97a`, revision-5 `fb31ff2817234bec94d2e37ed98da278712548fc` are labeled in `pins.json` `historical_code_commits` and kept apart from the current guard commit). Files: `r1/c3/d3c_budget.py` `2c1655b4…`, `r1/c3/d3c_audit_isolation.py` `f7468b4f…`, `r1/c3/d3c_launch_binding.py` `c0c61108…`, `r1/tests/test_d3c_revision4.py` `cf3602aa…`, `r1/tests/test_d3c_revision6.py` `3aa243b8…`. **Affected tests: 57 passed** (50 previous + 7 new/updated; revision-6 log `reports/20261219-76-addendum-13-revision6/affected-tests.log`), CPU-only. All active cross-references are regenerated from the files themselves and `verify_packet.py` fails on any stale active reference.

**Item 1 · Digest cross-references.** `budget.json`, `pins.json` and the pin extract now carry the actual file hashes of `PATH_BINDINGS.json` (revision 6) and `storage_projection.json`; the stale revision-5 references are removed from active fields; historical code/merge pins are labeled separately from current guard commit `d791ec17e82099bcf9d89388f2e693aab96586c8`.

**Item 2 · One authoritative admission predicate (quoted verbatim).** projected <= U_max and B = 128 - S - Q >= 9.3446785 GPU-h for every admission and recovery; S is the cumulative actual uncapped spend across all attempt directories of the stage (failed, interrupted and recovered included), read from the durable cost ledger reconciled before each admission; Q is the worst-case remainder of every outstanding unit. Implemented in `r1/c3/d3c_budget.py`: `reconcile_ledger` (line 406) sums uncapped actual spend across all attempt directories and refuses malformed/duplicate/error/scheduler-mismatched ledgers; `can_admit` (line 473) requires `projected <= U_max` and `B = 128 - S - Q >= 9.3446785` for every admission and recovery; `S` is cumulative actual uncapped spend (line 384 `accounting_spend_gpu_h`), `Q` outstanding worst-case. No superseded admission wording remains in force. Tests: `test_one_admission_predicate_with_reconciled_cumulative_spend`, `test_unreconciled_ambiguous_or_mismatched_ledger_refuses`, `test_admission_predicate_quoted_verbatim`.

**Item 3 · Accounting and release from acquisition to confirmed release.** `r1/c3/d3c_launch_binding.py` `D3CLeaseLaunchBinding.acquire_and_admit` (line 92) acquires both host leases and immediately calls `budget.admit` (line 102) at the acquisition time, starting accounting and the independent dead-man timer at lease acquisition. `release_and_settle` (line 140) releases each host through bounded callbacks (`_bounded_call`, line 30), keeps the dead-man poller alive until **both** leases are confirmed released (line 150/160), and only then calls `budget.settle` to stop it. A stalled release callback is abandoned at its timeout, leaving the poller alive and the unit unsettled. The complete per-host 60 s bound is **detection 5 s + at most one poll interval 1 s + release <= 54 s = 60 s** (`d3c_budget.py:35-38`, enforced by `DeadmanLeaseRelease.__init__`), so `H = 2 × 60 s = 120` card-seconds is unchanged. Launch integration tests: `test_accounting_and_deadman_start_at_acquisition_and_poller_stays_until_confirmed_release`, `test_stalled_release_callback_is_bounded_and_poller_stays_alive_until_confirmed`, `test_complete_60s_per_host_bound_includes_polling_latency`; Local -79 addendum 5 reviews these.

**Item 4 · `final_outcome` exception.** The only permitted outcome-like history field is the current campaign's top-level `final_outcome` written by the pre-action search ledger (`d3c_outcome.py:328 _check_outcome` validates its kind; `d3c_features.py:161` consumes its scalar `value`). `r1/c3/d3c_audit_isolation.py:61-84` now restricts it to a mapping with only search keys `kind ∈ {ok, divergent, infrastructure_failure}` and optional finite scalar `value`; any direct extra key or nested object/list (terminal audit information) is refused, and ordinary audit/outcome keys outside it remain refused. Test: `test_only_pre_action_search_final_outcome_is_allowed`.
