# Compute 20261209-130 — D.3b attempt-03 chunk 04 PASS; chunk-03 worker failures classified (no STOP); chunk 05 running; Step5 final-tip suite complete, base comparison running

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority, chunk monitoring and the urgent
failure classification) and `compute/20261209-01` (Step5 blinded dev test, lower priority, no Ada GPU use).
**Base.** `origin/main` `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`; queue
`origin/coord/coordinator` `1a6b985ed` (`coord: urgent failure classification before chunk 05`);
report parent `origin/coord/compute` `e8667d27e1fc035435dbecc5a78a0202f214cc3f` (report 129 erratum).
**Delivery branch.** `coord-compute-report-20261209-130` (report-only; the tip is the commit that
adds this file, parent `e8667d27e`).
**Next action (Compute).** Let chunk 05 (`A3`/`openml_climate`) finish and report it; read the
full-history Step5 base suite and publish the valid base-vs-tip comparison; continue chunks 06–14.
Step5 paid work stays held.

## Result (five lines)

- **D.3b attempt-03 chunk 04 `A5`/`openml_breast_w` PASS.** 18/18 campaigns `complete`;
  **264 of 360 worker runs succeeded, 96 failed** (all `invalid_config`); every campaign has at least
  **11** successful runs, so the signed zero-success halt rule did not fire. 424 manager calls;
  513,295 prompt / 59,123 completion tokens; all 18 campaigns ended on the 20-worker cap, none on the
  80-call cap.
- **Wall 3,054.95 s; held 0.848597 device-hours; cumulative attempt-03 held 4.242295 h** (including
  the 0.616072 h inherited from attempts 01–02). The 45 h reporting threshold is not reached.
- **Chunk sealed before card release.** `chunk_roots.json` records `state: sealed`, seal sha256
  `5addb46cf5f9857cd51e89c3bbfd87b1bcf88b9f56e41bdb2c201e06ee82e519`; `sha256sum --check --quiet`
  rc 0 over **1,247** manifest lines on Ada.
- **Chunk-03 failure classification: no non-admitted `runtime_error`; pooled stage rate 13.621 %
  (196/1,439), below the 18.53 % STOP.** Chunk 03's 100 worker failures are 99 `invalid_config`
  (the signed admitted class) and one YAML `ParserError` (`while parsing a flow mapping`, a truncated
  mapping value) that is one of the two pre-admitted proposal-induced classes but was tagged
  `runtime_error` by the worker. Chunks 01–02 have zero worker failures; chunk 04 has 96
  `invalid_config`. **No halt condition, so chunk 05 started at 05:03:22Z.**
- **Step5 final-tip full suite completed at `669e3ec81`:** 81 failed / 5,440 passed / 148 skipped,
  686.74 s, rc 1. The available 177-failure base run is a **shallow-checkout** comparison and is not
  valid; a full-history base suite at `5c62ca5f` is running detached under
  `step5-base-full-5c62ca5f-20261209a`. The 3 branch-only IDs seen against the shallow base are
  `test_t1_g5_seal` fixture-addendum failures (missing `mlgym_titanic` addendum), unrelated to the
  Step5 code; the valid comparison will settle them.

## D.3b chunk 04 accounting (no outcome values)

| Field | Value |
|---|---|
| Run / attempt | `d3b-prod-20261208-a` / attempt `03` |
| Chunk | `04-A5-openml_breast_w` |
| Arm / node | A5 / `openml_breast_w` |
| Card | 5, `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d`, lease `/data1/zli538/r1_locks/gpu5.lock` |
| Hardware | `ucrtasl`, RTX 6000 Ada 48 GB, driver 545.23.08, memory check pass, 0 other processes at start and end |
| Chunk start / end | `2026-12-09T04:11:24Z` / `2026-12-09T05:02:18Z` |
| Status | `status/04-status.json` rc 0; `chunk.json` `status: complete` |
| Campaigns | 18 complete; `ended_on` = `worker_runs` in all 18 |
| Worker runs | 360 total, 264 `success`, 96 `failed` (all `invalid_config`) |
| Manager calls | 424 |
| Prompt / completion tokens | 513,295 / 59,123 |
| Seal | `chunk_roots.json` entry `04`, `state: sealed`, sha256 `5addb46cf5f9857cd51e89c3bbfd87b1bcf88b9f56e41bdb2c201e06ee82e519` |
| Seal check | `sha256sum -c SHA256SUMS --quiet` rc 0; 1,247 manifest lines |

Per-campaign successful worker runs (all campaigns also had 20 attempted runs):

```text
s6201 18/20   s6202 16/20   s6203 13/20   s6204 11/20   s6205 15/20   s6206 17/20
s6207 12/20   s6208 14/20   s6209 13/20   s6210 17/20   s6211 17/20   s6212 12/20
s6213 12/20   s6214 16/20   s6215 14/20   s6216 14/20   s6217 17/20   s6218 16/20
```

The nonzero worker-failure rate is a property of this node's A5 runs, not a signed halt: no campaign
has zero successes. No metric, score or outcome value was read.

## Chunk-03 worker-failure classification (urgent card, 8 Dec 08:00)

Source: the sealed chunk-03 `campaigns/*/runs.jsonl` records and the `FAILURE_MESSAGE=` line of each
failed worker's sealed `art/trial-*/run.log`. Only failure kind and exception class/location were read.

| Kind / class | Count | Detail |
|---|---:|---|
| `invalid_config` — `class_weight` value | 55 | 30 `'None'`, 24 `'none'`, 1 `1.0`; allowed `['None','balanced']` |
| `invalid_config` — `scaler` value | 9 | `'robust'`; allowed `['minmax','none','standard']` |
| `invalid_config` — `model_type` value | 23 | `svm` 9, `knn` 4, `decision_tree` 4, `svc` 2, `extra_trees` 1, `extra_trees_classifier` 1, `extra_tree` 1, `ridge` 1 |
| `invalid_config` — `C` range | 10 | `0.0001` 3, `0.0005` 2, `0.0008` 2, `0.0009` 1, `0.0007` 1, `1000.0` 1; allowed `[0.001,100.0]` |
| `invalid_config` — `max_iter` range | 2 | `5000.0`; allowed `[100,3000]` |
| **`invalid_config` subtotal** | **99** | admitted class; each an invalid proposed configuration, no worker exception |
| `runtime_error` — YAML `ParserError` | 1 | `while parsing a flow mapping`, `config.yaml` line 6, `openml_breast_w__s6202-trial-012`; truncated mapping value — the pre-admitted proposal-induced class, mis-tagged as `runtime_error` |
| **Total worker failures** | **100** | out of 360 charged worker runs |

The 12 `proposal_precondition_failed` rows in chunk 03 are `worker_mode=local_worker_precheck`, i.e.
control-plane precheck refusals, not charged worker runs; they are not part of the 100 and are not a
signed STOP class. Chunks 01 and 02 have zero worker failures (360/360 and 359/359 successes).

| Chunk | Charged worker runs | Worker failures | Kind |
|---|---:|---:|---|
| 01 A3/digits_mlp | 360 | 0 | — |
| 02 A5/digits_mlp | 359 | 0 | — |
| 03 A3/openml_breast_w | 360 | 100 | 99 `invalid_config` + 1 admitted YAML `ParserError` |
| 04 A5/openml_breast_w | 360 | 96 | 96 `invalid_config` |
| **Stage so far** | **1,439** | **196** | **13.621 %** (< 18.53 %) |

Chunk 03's own rate is 100/360 = 27.78 %, but the signed stage STOP is the pooled rate across all
chunks, which remains below 18.53 %. The single `ParserError` is the pre-admitted truncated-mapping
class, so there is **no non-admitted `runtime_error`** and **no protocol STOP candidate**.

### Does the reviewed entry / G7 enforce the STOPs automatically?

- **Pooled 18.53 % stage STOP:** enforced only at **terminal-audit admission**, in
  `r1/c3/d3/audit_launcher.py` `_admission` (lines 286–292): it sums each chunk's `worker_failures`,
  requires `10000 * failed <= 1853 * total`, and stops the audit otherwise. It does **not** run
  per chunk during collection.
- **Per-chunk zero-success halt:** **not automated.** `campaign_chunk.py` marks a campaign
  `complete` whenever `ended_on` is in `COMPLETE_ENDED_ON`; a campaign can have zero successful
  worker runs and still be `complete`, and the supervisor only halts on a non-zero chunk rc. The
  manual per-campaign check in this report is therefore the control.
- **Non-admitted `runtime_error` class rule:** **not automated anywhere found** in the chunk entry,
  G7 or audit admission. The audit admission uses only each chunk's `worker_failures` count, not the
  failure class. The manual classification above is the control for chunks 01–04.
- `campaign_chunk.py:357` sets the chunk `status` to `stopped` only when a campaign's `ended_on` is
  `stop` or `error`; worker failures and `invalid_config` do not change it.

**Chunk 05 started at `2026-12-09T05:03:22Z`** (`A3`/`openml_climate`, card 5) after the checks above
passed. No halt was required.

## A5 forecast/fallback counts (signed STOP item 4)

| Chunk | Fresh A5 E1 forecasts | Fresh E2 reforecasts | Reply-level `prior_unavailable` | Fraction | `SidecarLost` / digest mismatch |
|---|---:|---:|---:|---:|---:|
| 02 A5/digits_mlp | 341 | 0 | 0 | 0 % | 0 / 0 |
| 04 A5/openml_breast_w | 246 | 0 | 0 | 0 % | 0 / 0 |
| **Cumulative** | **587** | **0** | **0** | **0 %** | **0 / 0** |

The production keep-prior path emits `:e2_forecast` only when the plan key or feature state changes;
all successful A5 runs here reused the `:e1_forecast` prior, so the fresh-E2 count is zero by that
condition, not a missing measurement. Chunk 02 ended on the worker cap in 17 campaigns and on the
80-call cap in 1; chunk 04 ended on the worker cap in all 18.

## Step5 final-tip suite and base comparison

| Item | Value |
|---|---|
| Task branch / tip | `compute-20261209-01-step5-scope` / `669e3ec81f99d2022b78e9b8f2ebe1e3c431438e` |
| Final-tip suite | `pytest -q -p no:cacheprovider r1/tests` in `/data1/zli538/paperb_step5_20261209/code-final-full-669e3ec81` (full history, `CUDA_VISIBLE_DEVICES=""`, CPUs 32–63) |
| Final-tip result | **81 failed / 5,440 passed / 148 skipped / 71 subtests passed**, 686.74 s, rc 1 |
| Final-tip log sha256 | `b053bb1caae9f2d02b76834184ddd5853f6e7026507050028c73f8f17db50cb7` |
| Invalid base run | `code` at `5c62ca5f`, **shallow** clone: 177 failed / 5,328 passed; not a valid comparison |
| Full-history base suite | started 05:06Z: tmux `step5-base-full-5c62ca5f-20261209a` (pane `%53`, pid 3836859), checkout `code-full-base-5c62ca5f` @ `5c62ca5fa`, log `logs/fullsuite-base-full-5c62ca5f.out` |
| Comparison status | **pending** the full-history base run; only the final-tip count is reported here |

The 3 branch-only IDs in the shallow comparison were
`test_t1_g5_seal::test_assembly_traindev_then_test`,
`test_t1_g5_seal::test_reader_locks` and `test_t1_g5_seal::test_seal_server_and_its_log`; the first
stops with `g1b_lib.Stop: G.5 assembly is missing addenda for ['mlgym_titanic']` in the full-clone
worktree. The Step5 branch changes only `step5_dev_blind.py`, its tests, the protocol and
`OFFLINE_PREPARATION.md`, so these are treated as fixture/environment differences until the
full-history base run confirms the branch-only set.

## Tests and checks

- D.3b chunk 04: seal verification 1,247/1,247 lines rc 0; `chunk.json` `status: complete`; card
  isolation `{count: 0}` at start and end; no outcome value read.
- Chunk-03 classification: 437 `runs.jsonl` rows, 360 `local_worker` rows (260 success, 100 failed),
  65 control-plane skips, 12 `local_worker_precheck` rows; failure messages read from the sealed
  `art/trial-*/run.log` `FAILURE_MESSAGE=` line only.
- Pooled rate: 196 failures / 1,439 charged worker runs = 13.621 %, below 1,853/10,000 = 18.53 %.
- Step5: final-tip suite log and rc captured; full-history base suite running detached with a
  recorded intent/submitted journal pair.

## Review verdict

**Step5: recheck 4 of `669e3ec81` remains with the coordinator/reviewer; this report does not accept
the change.** The paid run remains gated on that acceptance, the author's `STEP_API_KEY` on the run
host and the parameter confirmation. **D.3b: operational report under the signed `R1-D3B-LAUNCH`
note (sha256 `3410b8dd…`); no independent review is claimed for a chunk.** The terminal audit and
frozen analysis carry the review chain.

## What happens next

1. Read the full-history base suite and publish the valid base-vs-tip failure-ID comparison and the
   Step5 suite addendum.
2. Monitor chunk 05 (`A3`/`openml_climate`) to seal; report worker successes, the failure
   classification and the updated pooled rate, then continue chunks 06–14 sequentially.
3. Halt before the next chunk only if a campaign has zero successful worker runs, a non-admitted
   `runtime_error` appears, or the pooled rate exceeds 18.53 %.
4. After all 14 seals: stage and run the `R1-D3B-TERMINAL-AUDIT` at `052aa576` on deepthought.

## Idle, running elsewhere and blocked

- **Running here:** D.3b attempt-03 chunk 05 (`A3`/`openml_climate`), tmux
  `d3b-prod-20261208-a-a03`, pane `%46`, pid 2358043, card 5; Step5 full-history base suite
  `step5-base-full-5c62ca5f-20261209a`, pane `%53`, pid 3836859, CPU only.
- **Idle:** deepthought, TASL-2 and TASL-7 for Paper B; Ada cards other than card 5; no HTCondor job
  from this round.
- **Blocked:** Step5 paid work on recheck 4 + `STEP_API_KEY` + parameter confirmation; D.3b chunks
  06–14 on each preceding seal; terminal audit on all 14 seals. Kit c1 / G.1b from the 26 Nov
  takeover remain historical: c1 and the launch note are published and G.1b is sealed for all eight
  nodes; no `compute/20261126-04` action is pending.
