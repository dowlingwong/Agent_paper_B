# §4F cost-qualification protocol — Option A (compute/20261219-75 addendum 42, Packet 2, tier 2)

**Task / base / status.** `compute/20261219-75` addendum 42, Packet 2 (tier 2 CPU-only; **no GPU, launch, lease, host write, model call, data read, protected read, retry, release or publication**). Base: `origin/coord/coordinator` `b2005dc4a94b27e802da29ed238a0799f897ab53`, `origin/coord/compute` `61410c37687aa4974fe5213361ba53fc4df05d35`, `origin/main` `4dbd604e88009f52ab5ba21ea82e0f5c6645f0a2`, `origin/coord/local` `52d0d95e737dfa0b649de608efab76ff01f22a16`. Pause/holder checked first: PAUSED absent; ENABLED and fetched COORDINATOR both `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING. **Draft protocol for Science before any run; timing-only; not a launch approval.** Authority: R1-BC-PARALLEL-DEC19; Science cost-qualification r3 ruling (REVISE) sha256 `db3353eb8a3c15f3b99a26bd9d81484d4506b180c689938d84e6a1aa44b034f6`; stage r4 ruling sha256 `da7fb135b123074bb3e7415a53dcc446fa83d2c32ebac6a0d692aaf202ab7b9b`.

## 1 · Scope and Option A starts

Timing-only real-path cost qualification on cleared **non-study development inputs**; no scientific outcome, contrast or paper claim is read or reported; raw outputs are sealed as engineering timing evidence only. Option A has four starts, 16 campaigns, four serial A100 jobs (one job per four-arm start), concurrency 1, `max_retries=0`, one attempt per job, no resume and no automatic retry. Each start runs 50 audit fits (200 total) on a cleared CPU audit lane with the separate 48 CPU-h ledger.

| Task | Start | Seed | Audit seeds | Arm order |
|---|---|---|---|---|
| digits_mlp | `digits_mlp__s6212` | 6212 | 6811–6820 | `K, P, L, X` |
| tabular_mlp | `tabular_mlp__s6211` | 6211 | 6801–6810 | `P, L, X, K` |
| openml_climate | `openml_climate__s6210` | 6210 | 6791–6800 | `L, X, K, P` |
| openml_credit_approval | `openml_credit_approval__s6214` | 6214 | 6831–6840 | `X, K, P, L` |

Matched resets: fresh per-arm state/directories per campaign, the standard proposer/state reset contract, same cleared start configuration for all four arms.

## 2 · Deployed path and pins

- **Active code:** `compute-20261219-75-b4f-launch-binding` @ **`2abadb8861471cbfa393018556561766e9e32e6c`** (accepted base `d008d6b11…`, Local code base `2e8b31cd5…`; stage inputs `5e424532…`). Executors pinned at binding: `r1.c3.b4f_executor:arm_executor`, `r1.c3.b4f_executor:audit_executor`, `r1.c3.b4f_executor:production_audit_runner`, `r1.c3.b4f_executor:production_audit_environment_probe`. Code hashes are identical to Packet 1 §1; pinned harness `9bb416805175149eb87b71f28d77530572aa4bce`, `src/autoresearch/control_plane/campaign.py` sha256 `c00b884e94573636059cddfc07bac7f64e439e36c81ba8a5bd26fd2cda3ad7cc`.
- **Qualified A100 configuration `b4f-a100-c03-001-175-r4`:** host `c03-001-175.gridka.de`, slot `slot1@c03-001-175.gridka.de`, `NVIDIA A100-PCIE-40GB` (40,960 MiB), image `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`, llama.cpp `620d2225cc436ab0b001e3200e590e3b286ef9ab` (`llama-server` `5ceec2eb60dce54a651d49361a076e5d3d051cf8fa87af8b0f4f801afb25185e`), 14 model hashes in `deployment_index.json` `c3a00ba4325c52f34717d97e05eb01d8c28f92cae4e322a5d444e9dce96f243d`, bundle v3 `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159`, fixture `0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4`, sidecar version `A5/c3_sidecar/v1/Qwen/Qwen3.5-4B-Base@1001bb4d826a52d1f399e183466143f4da7b741b` digest `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`.
- **Live pre-admission checks (all must pass, fail closed):** pause/holder/authority; exact code/stage-inputs hashes; live HTCondor queue/identity; GPU UUID/identity/memory and no foreign process on lease; image/binary/model/bundle/fixture hashes inside job; cleared development input paths/hashes; fresh output directory; storage free bytes/entries on output and copy volumes; attempt ledger and remaining allowances; required changed-bound verification receipts.

## 3 · Independent verification of Option A

- **Cited workload records — PASS.** Independently recomputed from `origin/main` copies of `docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json` (`85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0`; 1,199,818 B), `.../d3b_final_20261210/r1_d3_outcome_v2.json` (`81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5`; 345,821 B) and `.../hpo_ref_final_20261211/outcome_table.json` (`cdd4f29fa3920dc66a1f603e42284b1ca934eb433504031db99f72def0d6e4bc`; 375,698 B). Each selected start has **11 released rows** across D.3a/D.3b/HPO-REF and the recomputed maxima match addendum 36 exactly: digits s6212 worker 174.370016 s / 20 runs / 28,506 prompt / 2,960 completion / proposer 274.307261 s / 23 calls / controller 5.097590 s; tabular s6211 66.686109 / 20 / 56,919 / 4,718 / 362.302984 / 35 / 4.956961; climate s6210 51.629717 / 20 / 59,227 / 5,746 / 245.423154 / 39 / 2.026999; credit s6214 64.906786 / 20 / 26,705 / 2,938 / 205.382207 / 22 / 2.191109. Individually recomputed all-task maxima also match addendum 35/36 (digits prompt max 195,502, completion max 11,870; tabular prompt max 209,463, proposer max 848.659444; sonar worker max 53.236170; climate task staging max 72,755 B). Verification record `reports/20261219-75-addendum-42/workload_verification.json` sha256 `27158d2e42f538b942740e5a93f311fdc4bde04bbcadb5dcca13ea2d80c8f463`.
- **Seed exclusion — §4F/§4A blocks PASS; all-published-registry scan FAIL (ruling required).** Option A start seeds `[6212, 6211, 6210, 6214]` and audit seeds 6811–6820, 6801–6810, 6791–6800, 6831–6840 have **zero overlap** with §4F reserved blocks `[11300001,11300364]` / `[11400001,11403640]` and zero overlap with the four §4A forbidden blocks. The full scan of the 110 published registries flags all 4 start seeds against `D3 declared instance` and `Paper C registry/extension: claim:esyn_rng_root:recorded` (range 0–9999), and all 40 audit seeds against `D3 declared audit` and the same Paper C claim (88 collisions total); the official `b4f_roster.collision_check` therefore **fails**. These are existing released D3 development starts; Option B uses the same 62xx/67xx/68xx development seeds and collides identically. They are timing-only/non-study and excluded from the production roster, but **Science must explicitly rule** whether reuse of released development seeds is permitted for timing-only qualification. Until ruled, qualification is HELD. Verification record `reports/20261219-75-addendum-42/qualification_seed_check.json` sha256 `178542b6d5bc5a96532e4419f36ab03617b441a5ab01522cdb24283a8f0aa25f`.
- **Deployment and loaded-weight identities — launch-time verification required:** pinned code/config/deployment image/binary/model/bundle/fixture, executed code hashes, K/P refit terminal receipts and the pre-campaign loaded-weight gate (both digests published, K ≠ P, each matches own refit receipt and routing table), enforcement guards and live job checks. Reuse -75 r4 only where every dependency matches.
- **Enforced workload limits:** 20 worker runs, 80 manager calls, 80 sidecar forecasts per campaign; 50 audit fits/start; `U_max=1.0 GPU-h`/start; `B4FCampaignLimits`, §4A `BudgetGuard` and `B4FAuditGuard` at 2abadb886; zero retries.

## 4 · Timing-only measurement and frozen timing→c / c→m rules

**Definition of c (frozen before timing is observed).**
- Measure non-overlapping card-occupancy seconds per arm campaign for components: (1) worker training+verification, (2) manager LLM serving, (3) sidecar forecast+refit load (K/P only; L/X = 0), (4) controller/ledger/copy/hash, plus shared overhead once per four-arm start (staging, cold start, proposer/sidecar startup, teardown, output copy/retrieval, occupied waiting), and total billed card-seconds per job. Any unassigned card time goes to shared overhead; never double-count.
- For each component take the measured maximum across the four qualification starts and arms and apply the conservative floors: worker ≥ **174.37001648545265 s**; manager LLM serving ≥ **1060.82430550875 s**; K/P sidecar ≥ **112.39092852630387 s** (L/X = 0); controller/ledger/copy/hash ≥ **14.6709575 s**; shared overhead ≥ **390.4028234890284 s**.
- Formula: `C[a,j] = max(max_s T[a,s,j], floor_j)`; `S = max(max_s S_s, shared_floor)`; `c_component = (sum_a sum_j C[a,j] + S) / (4 * 3600)` GPU-h per campaign; `c_billed = total_billed_card_seconds / (16 * 3600)`; **`c = max(c_component, c_billed)` rounded up to 12 decimal places**. No fitted quantile and no discretionary adjustment. Any failed/truncated/STOPped job means qualification does not establish c; STOP and report with preserved evidence; no automatic retry; charges still count; never resize after exposure.
- **c → m rule:** `m = min(52, floor(260 / (30.8 * c)))`; `N = 7 * m` paired starts equally allocated across the seven tasks (exact Decimal floor as `r1/c3/b4f_roster.py:compute_n`); **stop/redesign if m < 2**; freeze `c` and `m` before production exposure; production cost `7m * 4 * c ≤ 260 GPU-h`; rebind roster, exposure, prediction, cost and analysis digests before production.
- **Audit CPU check (separate 48 CPU-h cap):** 200 qualification fits (4 × 50) at the uniform enforced ceiling `9.213626373626374 s/fit` = `0.511868132 CPU-h`; production 18,200 fits at ceiling = `46.58 CPU-h`; two reserve units = `0.255934066 CPU-h`; subtotal `47.347802198 CPU-h`; margin `0.652197802 CPU-h` (`2347.9 s`; ~6.38 s/audit unit over 368 units). Require every measured fit ≤ 9.213626 s and cumulative admission at prospective frozen N (including qualification and both reserve units) ≤ 48 CPU-h; otherwise STOP or obtain approved increase. Central rate 1.580525 s/fit gives 0.087807 CPU-h qualification and 7.990432 CPU-h production.
- **Read scope:** only timing/billing/service/accounting/termination/retrieval records and technical status; no campaign outcome, metric value, contrast mean/sign/interval is read or reported.

## 5 · Reservations, serial ledger, termination and preservation

**Job bound / reservation:** one serial A100 job per four-arm start, **5,675 s reserved per job** (`1.576388889 GPU-h`), **5,615 productive seconds** plus 60 s termination allowance. Until release is confirmed, charge the bound; record actual billed charge in full; no outcome after a deadline STOP.

**Serial admission ledger (requested cap 7.146 GPU-h; rule `cap − S − Q ≥ reservation`; concurrency 1; no retry):**

| Job | Start | S before | Q before | Remaining before | Reservation | Admit | Worst-case settled after |
|---:|---|---:|---:|---:|---:|---|---:|
| 1 | `digits_mlp__s6212` | 0.840000 | 0.000000 | 6.306000 | 1.576388889 | yes | 2.416388889 |
| 2 | `tabular_mlp__s6211` | 2.416389 | 0.000000 | 4.729611 | 1.576388889 | yes | 3.992777778 |
| 3 | `openml_climate__s6210` | 3.992778 | 0.000000 | 3.153222 | 1.576388889 | yes | 5.569166667 |
| 4 | `openml_credit_approval__s6214` | 5.569167 | 0.000000 | 1.576833 | 1.576388889 | yes | 7.145555556 |

- Current engineering cap is **2.0 GPU-h, 0.84 spent, 1.16 remaining, closed for the stage**; the requested qualification cap **7.146 GPU-h** (spent + four full-bound reservations = `7.145555556`) is **not yet approved** in the fetched tip. Separate campaign (260 GPU-h) and refit (2 GPU-h) caps are untouched.

**Termination and preservation.**
- Submit from deepthought with `condor_submit -spool`; stable key `pbc-20261219-4f-qual-<start-id>`; record intent before submission and submitted with returned job ID via the recorder; reconcile real scheduler state before any submit; no duplicate on unknown state.
- Hold-based termination at the job limit; independent submit-host dead-man and scheduler enforcement; no `periodic_remove` before hash-verified retrieval; `max_retries=0`, no replay/resume.
- `when_to_transfer_output=ON_EXIT_OR_EVICT`; single fresh output directory; put stdout/err inside the declared output directory or list; wait for stable spool; `condor_transfer_data`; SHA-256 verify every declared output file against expected manifest; STOP on missing/mismatch; `condor_rm` only after all hashes match.
- **Changed-bound verification is required before any qualification job** (no job is submitted by add42): CPU-only HTCondor rehearsals at the changed bound with both callbacks stalled, and held/evicted partial-retrieval hash-match rehearsals. Reuse add33 mechanism proofs only for matching dependencies; proof for the changed numeric bound is new. **Arithmetic gap:** `5,615 productive + 60 interval + 0.804 removal latency = 5,675.804 s > 5,675 s`; resolve by a verified termination path ≤ 5,675 s or approved additional margin (5,676 s/job; cap 7.147 GPU-h). Do not assume or silently round.

## 6 · Staging location, peak bytes and §4A admission

- Planned location: fresh qualification directory under `/tmp/pbc-75-check-WePzKD` on deepthought (root filesystem), **not** `/home/dwong` or `/work/dwong`; source assets reused read-only in place (bundle v3 `39369bf0…` 29.16 GB payload total; Gemma `/ceph/dwong/...`; Qwen `/work/dwong/...`). No copy of the 29.16 GB payload into `/home/dwong` or `/work/dwong`.
- **Peak staging bytes: 29,162,928,357 B** (14 model files + bundle v3 + code/inputs; task-specific max 72,755 B). Qualification output base 15,376,249 B / 3,101 entries; per-attempt worst case 3,844,063 B / 776 entries; same free-bytes/entries admission on output and copy volumes (5 GiB margin).
- **§4A admission result:** `python3 -B .work-edits/storage-20261219/section4a_space.py --admit 29162928357` → state `protected`, `work_free` 31,166,824,448 B, `work_floor` 28,185,722,880 B, `margin` 511,495,372 B, exit code **1**. **HELD:** peak exceeds the protected margin; no new staging until §4A is reconciled or an alternative staging location is admitted by the same rule.

## 7 · Open conditions

1. Science ACCEPT of this manifest (search-divergence quote included) and of the qualification protocol (Packet 2) before any run
2. Coordinator copies the search-divergence quote verbatim into PREDICTION_AND_ANALYSIS.md and binds its new digest before exposure
3. owner approval of 5,676 s/7.147 GPU-h or a verified termination path closing the 0.804 s gap; current engineering cap remains 2.0 GPU-h with 1.16 remaining
4. qualification seed-exclusion verification: §4F/§4A blocks clear, but published-registry scan flags D3 declared instance/audit and Paper C claim:esyn_rng_root:recorded (0-9999) overlap; Science ruling needed for reuse of released development seeds in timing-only qualification
5. §4A protected storage admission on deepthought currently refuses 29,162,928,357 B peak staging (margin 511,495,372 B); staging held until §4A reconciled or alternative admitted
6. bound verification at 5,675/5,676 s must pass before any qualification job
7. exact cleared development input paths and host dry-run match must be recorded at live admission

**No launch, GPU, lease, campaign, model call, data read, protected read, retry, release, host write or publication performed.** All pins, STOPs, attempts, limits and remote jobs preserved.
