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
