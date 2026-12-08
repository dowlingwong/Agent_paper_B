# D.3b official same-job smoke PASS (attempt c) and production capacity: independent review (Claude, tier E)

Reviewed-Branch: compute-20261208-01-d3b-smoke-pass @ 85be524fd09927acb9356e1caa9182fb87b2b474
Receipt-SHA256: 3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac
Verdict: ACCEPTED WITH MINORS

**What I reviewed.**
- The delivery branch `compute-20261208-01-d3b-smoke-pass` @ `85be524f`, a docs-only child of main `dd1f1fe0`. It contains:
  - `docs/r1/reports/d3b_smoke_20261208/RECORD_ATTEMPT_C_PASS_20261208.md`;
  - the run tree `captures/d3b-smoke-eng-20261208c/`;
  - the preflight and host captures;
  - the two record manifests.
- Compute report `reports/20261208-113-d3b-smoke-pass.md` and its capture, on `coord-compute-report-20261208-113` @ `062e13ee`.
- For Part 2, the D.3a production records:
  - `d3a_a02_admission_20261201/captures/gates.json`;
  - `d3a_g7_20261201/r1_d3_outcome_v2.json` (operational fields only: wall, calls, tokens, worker runs);
  - `d3a_terminal_audit_20261201/`;
  - `d3a_audit_window_20261130/`;
  - rev 7 §11;
  - the D.3b authorization draft and the launch-prep drafts.

**How I worked.**
- I read committed bytes only, in fresh scratch clones of `dowlingwong/Agent_paper_B` after fetching all refs.
- `AR_HARNESS_ROOT` was a fresh clone of the harness at `9bb416805175149eb87b71f28d77530572aa4bce`.
- I used Anaconda Python 3.11.
- I opened no sealed payload, label, test value or credential. I did not read or print the D.3a outcome column (`y_raw`).

**What this review does not do.**
- It is not a code review, and it does not stand in for the launch-commit review that `verify_checkout` needs. That review is already on main (`8a342033`, `Code-Commit: ee80538c…`).
- It grants no launch authority.

## Part 1: the smoke PASS record

### 1.1 The receipt passes the reviewed `verify_receipts` as the launcher would read it — PASS

I ran `r1.c3.d3.d3b_launch.verify_receipts(env, smoke, fields, manifest, deployment)` on committed bytes at `85be524f`. The inputs were assembled the way `read_authority` builds them:

| Input | Source | SHA-256 |
|---|---|---|
| `smoke` | `captures/d3b-smoke-eng-20261208c/receipt.json` | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| `env` | `docs/r1/reports/d3b_env_receipt_launcher_20261208/campaign-environment-receipt.json` | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| `manifest` | `adapter.load_manifest(campaign_manifest.draft.json)` | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` (equals `deployment.campaign_manifest.sha256`) |
| `deployment` | `deployment.draft.json` | `576d88dd130f012b027e479b632d9ddbd1a01bbcd185f9a5e618b478b3c5ed26` |
| `fields.arms_frozen_record_sha256` | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` (equals `deployment.arms_frozen_sha256`) |
| `fields.paper_commit` | the code pin to be signed | `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3` |

**Result: `verify_receipts` returned with no `LaunchStop`.** That one call covered the following:
- The environment receipt passed `verify_environment_receipt`.
- The smoke receipt has schema `r1_d3b_same_job_smoke/v1`, status `PASS` and `cases_passed` `[1..9]`.
- Its arms-frozen and environment digests equal the fields above.
- Its `paper_commit` equals `ee80538c…`.
- Its `harness_commit` equals the manifest's `9bb41680…`.
- Its `sidecar_runtime` equals the manifest route's `sidecar_runtime`.
- `manager_usage` holds int `prompt_tokens` 535 > 0 and `completion_tokens` 119 > 0.

**Negative controls.** I swapped `paper_commit` for zeros, `status` for FAIL, `cases_passed` for 1–8, and `sidecar_runtime` for `{}`. Each swap raised `LaunchStop`, so the check is live.

**Other receipt fields:**
- `published_main` is `ee80538c…`.
- `deployment.held_fields.campaign_environment_receipt_sha256` equals `7aa7918a…`.
- `fixture_sha256` is `53f12674…`. This equals the committed `fixture.json`.
- `deployment_sha256` is `576d88dd…`.
- `manifest_sha256` is `e3a6db2b…`.
- `predeclaration_sha256` is `25960536…`. This equals the draft note.
- `artifact_manifest_sha256` is `ca28927a…`. This equals the committed `docs/r1/proposals/d3b_same_job_smoke_20261208/staging.json`.
- `label` is `ENGINEERING_ONLY`.

**Still to do at the launch-note stage.** The launcher's `read_authority` will also need:
- the signed note to name the receipt path and `3774fc4e…`;
- the receipt to be on published main, so this branch must be merged before the note is signed;
- the final deployment and roster pins.

None of these is a defect in the receipt.

### 1.2 Each case's evidence supports its PASS — PASS

- The receipt has no `"ok": false` anywhere.
- Each case directory's own `SHA256SUMS` verifies (15/15).

| Case | What the run tree and receipt show |
|---|---|
| 1 `startup` | Proposer argv: `-c 32768 -ngl 999 -np 1 --jinja`, thinking off, q8_0 K/V, port 18087.<br>Binary `1d01aca7…` and GGUF `2959c1b0…`.<br>A3 pins `0f54e1ae…`/`dcc60720…`.<br>A5 file hashes from `bind_a5`.<br>Campaign modules come from the D.3b overlay.<br>Six tokenizers with file hashes; prompt counts 477/501.<br>First health has 0 co-tenants and all identity checks ok.<br>One manager `llm_call` with 535/119 tokens, `parse_ok`, transport attempt 1. |
| 2 `a5_e1_e2` | E1 max abs error `2.7755575615628914e-17`; fresh E2 `0.0`.<br>2 forecasts, 0 fallbacks.<br>`sidecar-1-forecasts.jsonl` has the two forward records with the matching prompt SHA-256s. |
| 3 `a3_e1_e2` | E1 and E2 errors `0.0`; 0 sidecar requests (A3 is in-process). |
| 4 `delayed_response` | One `sidecar_waiting` event after 30.0 s; parity `0.0`; 1 forecast, 0 fallbacks. |
| 5 `reply_failures` | Five reply-level failures, each with `prior_unavailable`, `fallback_version A1/ConstantPrior/v1` and a counted fallback: HTTP 503, invalid JSON, missing `probs`, non-numeric bins, invalid sum. |
| 6 `process_loss` | `06-attempt-01/chunk.json` shows `SidecarLost` (ConnectionRefused), `admitted: false` and 0 admitted forecasts, outcomes and worker runs.<br>`06-attempt-02` has `retry_of 06-attempt-01` and status `complete`.<br>`sidecar_lost_reattempts 1`.<br>The restart health sample shows a new sidecar PID (3838249) on the same UUID with 0 co-tenants. |
| 7 `wrong_digest` | `SidecarPinMismatch` on the all-zero digest, for both `/health` and `/forecast`; 0 forecasts counted. |
| 8 `accounting_boundary` | `assemble` refuses `06-attempt-01` with `AssembleStop`.<br>Replay 1: 1/100 fallbacks, PASS.<br>Replay 2: 2/100, the STOP fires above 1%.<br>`08-fallbacks-*` campaign events carry the `prior_unavailable` records. |
| 9 `last_health_exit` | Last health shows sidecar digest `a27ed3f1…`, HTTP 200, 0 co-tenants.<br>13 identity checks ok, including `props_n_ctx`, `props_slots` and `lease_card_uuid`.<br>Proposer exit 0; both sidecars exit 0. |

**Other timings and capacity.** These agree with the record:
- The lease was held 184.688 s, i.e. 0.05130 device-h.
- The joint peak was 31,768 MiB with 0 co-tenants.
- After exit, 713 MiB was used.
- `sidecar_torch_num_threads` is 16.

**Checked but not new.** The synthetic campaign timing (5.229 s wall, 5.224 s proposer, 0.00023 s worker) is a single-call engineering figure, as the record itself says.

### 1.3 Bindings and manifests in a fresh clone — PASS, with minor m1

In a fresh `--branch` clone at `85be524f`:

| Manifest | Entries | Result |
|---|---|---|
| record `SHA256SUMS` | 96 | rc 0 |
| `captures/SHA256SUMS.captures` | 114 | rc 0 |
| run `SHA256SUMS` | 49 | rc 0 |

- The run `SHA256SUMS` hashes to `f933c273…`.
- `receipt.json` is `3774fc4e…`. This equals the console `PASS` line.
- The console log is `eb1571e0…`.
- The console shows `ORIGIN_MAIN=CODE=ee80538c…`, `SMOKE_EXIT=0` and `SMOKE_END 18:23:42Z`.
- The launch script `run_smoke_20261208c.sh` refuses on a code mismatch, a moved main or an existing output directory.
- The frozen record `4818c70b`, env receipt `7aa7918a`, deployment draft `576d88dd`, fixture `53f12674` and artefact manifest (`staging.json`) `ca28927a` all bind as shown in 1.1.

**The exception: the inner preflight manifest fails (m1).** `captures/preflight-20261208c/SHA256SUMS` (17 entries) fails 2/17: `static.out` and `static.err`. The record does not claim that this inner manifest verifies.

### 1.4 The `static.rc=1` anomaly — benign for the PASS, but the committed captures are not the preflight-time bytes (m1)

**What I found:**
- The preflight's own manifest records `static.err` as `8d50c629…`, which is **not** the empty-file hash. It records `static.out` as `bfca3cb2…`.
- The committed `static.err` is empty (`e3b0c442…`).
- The committed `static.out` (`f4c4f846…`) is byte-identical to the first 40 lines of the later read-only recheck, `static-recheck-c.txt`.

**What that means:**
- At preflight time the static check wrote something to stderr and exited 1.
- The two files were then replaced by recheck output before the outer manifests were made.
- So the record's sentence "`static.out` contains 40 `OK` lines and `static.err` is empty" describes the replaced bytes, not the original capture.
- The cause of the original rc 1 cannot be found from committed bytes, because the preflight wrapper is not committed. The record's own wording ("re-verified … from the correct root") points to a wrong working directory, but that is not shown.

**Why it is still benign for the smoke PASS:**
- The 40-entry recheck from the artefacts root gives 40/40 OK and `STATIC_RECHECK_RC=0`, about 20 minutes after the run.
- The smoke driver does its own admission checks, independently of the Compute preflight:
  - `published_bytes` equality of the arms-frozen record and env receipt against published main;
  - `adapter.check_pinned_files` and `check_harness`;
  - the proposer binary and GGUF SHA-256;
  - `check-learned` A3 and A5. Its logs give A3 digest `a5ca8500…` and A5 digest `a27ed3f1…`. The same A5 digest is served on `/health` in cases 1, 6 and 9.
- `verify_receipts` does not read the preflight captures.

**Requested fix (not launch-blocking).** Add a one-paragraph erratum to the record. It should:
- say that the original `static.out`/`static.err` were overwritten;
- give the original hashes from the inner manifest;
- either restore the originals from Ada, if they still exist, or state that they are lost.

In future, captures should not be rewritten after a manifest covers them.

### 1.5 One attempt, no duplicate, reconciliation — PASS (on committed captures)

The evidence for this comes from these committed captures: `host-state-after-c.txt` (18:43Z), the report-113 capture (18:46Z), and the record's journal table. They show:
- exactly the `a`, `b` and `c` run directories, with no `-d`;
- no Compute tmux;
- all `gpu0–7` and `cpus-64-79` locks free;
- one intent/submitted pair for `-c`, with 0 pending.

`SMOKE_END 18:23:42Z` is before the 19:25/19:30 coordinator restart note. So the round reconciled a finished run rather than resubmitting it.

I can only check this against committed captures. I did not log in to Ada.

### Minor findings

- **m1 — preflight capture integrity.** The committed preflight `static.out`/`static.err` are not the bytes the preflight manifest recorded: the inner manifest fails 2/17, and the original stderr was non-empty. The record's description of the anomaly rests on the replaced files. This is benign for the PASS (see 1.4). The fix is an erratum.
- **m2 — wording.** The record says "the driver also rehashed the frozen artefacts itself in case 1 (`artifact_manifest_sha256 ca28927a…`)". That field is the SHA-256 of the committed `staging.json`, not a rehash. The actual rehash evidence is case 1's `a5_files` hashes and the `check-learned` digests.
- **m3 — capacity reading of the Kev figure.** The `14.271 s` "Kev sidecar GPU" is the sum of four forward passes:
  - 7.165 s and 6.890 s are the **first forward after each sidecar start** (cold);
  - 0.116 s and 0.099 s are warm.

  So 14.271/4 = 3.57 s per forecast overstates the steady-state cost by about 30×. Part 2 uses the warm/cold split.

**Observation (not a finding).**
- After the smoke, cards 0–2 carried another user's processes at about 90% utilisation.
- Cards 3, 5, 6 and 7 were empty, and card 4 held 867 MiB.
- D.3b admission already refuses a non-empty card. The usable cards change over time.

## Part 2: capacity estimate for the 252 production campaigns

### 2.1 Basis

**D.3a layout** (`gates.json`, driver log and outcome table):
- 49 chunks (7 arms × 7 nodes × 18 instances).
- All ran **sequentially on one RTX 6000 Ada (card 7)**, with one proposer and the CPU lease 64–79.
- Campaigns within a chunk were also sequential: per arm, the summed campaign wall equals the summed chunk wall.
- The driver ran 18:29:38Z on 29 Nov to 22:11:33Z on 30 Nov, i.e. 27.70 h. The GPU lease was held for the same 27.70 h.
- `proposer_gpu_seconds` equals `wall_seconds` in every row. So "GPU-h" here means held device-hours, not busy time.

**D.3a A2, the reference for A3/A5, which use A2's controller:**

| Measure | Value |
|---|---|
| Arm total | 6.149 h |
| Chunk minutes: mean / median / max | 52.7 / 56.3 / 70.0 (tabular_mlp) |
| Campaign wall: mean / median / p90 / max | 175.7 / 145.6 / 253.7 / 541.5 s |
| LLM calls per campaign: mean / median / max | 26.67 / 22 / 80 |
| Campaigns that hit the 80-call cap | 5 of 126, at 505–541 s each |
| Prompt tokens per campaign (mean) | 38.8 k |
| Completion tokens per campaign (mean) | 3.7 k |
| Prompt / completion tokens per call | about 1,456 / 139 |

**D.3a A0 for comparison:** 4.51 h per arm and 20.3 calls per campaign.

**Kev sidecar** (smoke `sidecar-*-forecasts.jsonl`, `cuda_event_seconds`):
- Warm forward: 0.099–0.116 s; I use a mean of 0.108 s.
- Cold first forward per sidecar start: about 7.0 s.
- The smoke prompt is about 501 tokens on the Qwen tokenizer.

**A5 forecast count:**
- `RuleController.decide` makes a forecast at E1 for each proposal the rule layer did not skip.
- E2 and KG verify reuse the trial's cached forecast (`control.py` `_verify_decision`), and the draft says "Reusing E1 at E2 adds zero forecasts".
- So the forecast count per campaign is at most the LLM call count: about 3,360 per arm if A5 behaves like A2, and 10,080 if every campaign hits the cap.

**A3:** in-process LightGBM on CPU. It uses no GPU.

**Per-chunk startup:** D.3b starts a proposer, and for A5 a sidecar, in each chunk job. The smoke's proposer residency was 109.8 s for the whole job, including load. I allow about 1–2 min per chunk, i.e. about 0.4 h over 14 chunks.

**Deepthought audit** (`d3a_terminal_audit_20261201`):
- D.3a's audit of 882 campaigns (primary plus the Y_keep/Y_w secondaries) took 1 h 03 m 18 s on 16 workers.
- That bounds it at about 16.9 worker-CPU-h. Actual CPU-seconds were not recorded.

### 2.2 Allowed parallelism

**The D.3b draft and launch prep allow one chunk at a time on `ucrtasl`.**

The draft campaign manifest pins all of the following:
- a single `cpu_affinity 64-79` and a single `cpu_lease_path …/cpus-64-79.lock`;
- a fixed proposer port 18087 and a fixed sidecar port 18088.

The smoke and launch admission refuse an endpoint that already has a listener. The draft says "Changes to frozen pins require the author".

D.3a also ran strictly sequentially. Running N cards in parallel would need an author-approved manifest amendment: per-job ports, CPU sets and locks. The N-card rows below are hypothetical.

### 2.3 Capacity table

| Item | Low | **Expected** | High (cap binds) | Basis |
|---|---|---|---|---|
| Proposer held device-h, 14 chunks / 252 campaigns, sequential on 1 Ada card | 9.0 (A0-like: 2 × 4.51) | **12.3** (A2-like: 2 × 6.149) | 37.9 (252 × 541 s) | D.3a outcome rows / `gates.json` |
| Per-chunk startup overhead | 0.2 | **0.4** | 0.5 | smoke residency; D.3a had a single long-lived proposer |
| **Wall-clock, 1 card (the only layout the draft allows)** | **≈ 9.4 h** | **≈ 12.7 h** (chunk mean ≈ 53 min, max ≈ 70 min) | **≈ 38.5 h** | sum of the two rows above |
| Wall-clock with N cards (hypothetical; needs an author amendment) | | 2 cards ≈ 6.4 h; 7 cards (2 chunks each) ≈ 1.8–2.3 h; 14 cards ≈ 1.2 h (longest chunk + startup); device-h unchanged | 7 cards ≈ 5.5 h | ceil(14/N) chunk packing |
| Kev sidecar GPU-h (A5 only; inside the same held lease, not added to wall) | 0.05 | **0.11** (3,360 × 0.108 s + 7 × 7 s) | 0.34 (10,080 × 0.117 s + cold); ≈ 1.0 if production forecast prompts are 3× the smoke's | smoke forward records; E1-only forecasting |
| Kev, naive reading (rejected, m3) | | 3.3 (3,360 × 3.57 s) | 10.0 | cold-start dominated |
| A5 forecast latency added to campaign wall | | ≈ 6 min in total | ≈ 20 min | warm forward plus HTTP |
| LLM calls / prompt tokens / completion tokens | | ≈ 6,720 / 9.8 M / 0.93 M | 20,160 calls | A2 per-campaign means × 252 |
| Total held device-h to report (proposer + co-resident sidecar, 1 card) | ≈ 9.4 | **≈ 12.7** | ≈ 38.5 (≈ 39.5 with a pessimistic sidecar) | |
| Deepthought terminal audit (16 workers) | ≈ 12 min, 3.3 worker-h (rev 7 §11: 2,520 primary runs) | **≈ 18 min, ≤ 4.8 worker-CPU-h** (D.3a × 252/882, including secondaries) | ≈ 25–30 min | `d3a_terminal_audit_20261201` |

### 2.4 Against the reporting threshold

**The D.3b draft gives no numeric GPU-hour threshold.** Its Capacity paragraph cites rev 7 §11's planning bases, about 7.9 GPU-h (realised sweep 2) or 40.2 GPU-h (layout), "plus sidecar compute". It says only "Any reporting threshold is a reporting condition". The rev 7 §11 worst cases are 17.9 and 90.6 GPU-h.

**How the estimate compares:**
- The expected ≈ 12.7 device-h already **exceeds the 7.9 realised-basis figure**.
- It is inside its 17.9 worst case only if the cap rarely binds.
- The cap-binding upper estimate, ≈ 38.5–39.5, is just under the 40.2 layout basis.
- The rev 7 bases are H200 times. D.3a's actual A2 cost of 6.15 h per arm on Ada is the better guide.

**Recommendation to the coordinator** (a reporting condition only, not a STOP, under R1-NO-TIMEOUT (3)):
- Update the signed note's capacity line to the Ada-measured basis: ≈ 12.7 device-h expected, ≈ 39 worst, Kev sidecar ≈ 0.1–1 GPU-h reported separately.
- If a numeric reporting threshold is wanted, about 45 GPU-h covers the cap-binding case, the sidecar and the startup overhead with margin.
- 7.9 GPU-h should not be the planning figure.

### 2.5 Uncertainty

**The proposer estimate assumes A3 and A5 behave like A2.** That is the largest uncertainty. A learned E1 screen that skips more proposals spends calls without runs and pushes campaigns toward the 80-call cap, which is the high column. One that executes more raises worker time instead, at about 19 s of worker time per campaign in D.3a A2, so that effect is small.

**Per-node spread is large.** D.3a A2's campaign mean ranged from 131 s (digits) to 233 s (tabular_mlp).

**Sidecar per-forecast cost** comes from 2 warm and 2 cold forwards on a ~500-token synthetic prompt. Production prompts may be longer. The range covers 3×.

**Startup overhead per chunk** is extrapolated from the single smoke.

**The audit figure is a scaled upper bound.** D.3a recorded neither the CPU-seconds nor the executed seed-run count.

**A shared card** would raise device-h without changing results. Admission requires an empty card.

## Final

Smoke-PASS verdict: **ACCEPTED WITH MINORS**.
- The receipt satisfies `verify_receipts` exactly as the launcher reads it.
- The case evidence, bindings and the three record manifests verify.
- The `static.rc` anomaly is benign for the PASS.
- m1 (preflight capture overwritten; inner manifest 2/17), m2 (wording) and m3 (Kev per-forecast reading) are minors.
- None blocks the launch note from binding `CODE_COMMIT ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3` and smoke receipt `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac`.
- The D.3b launch remains the author's.

FINAL VERDICT: ACCEPTED WITH MINORS @ 85be524fd09927acb9356e1caa9182fb87b2b474
