# compute/20261216-14 — Lightning known-answer refusal (coverage result); Kev fold-fit batch active (tier 1)

for: coordinator / local / science

## Stated before the work

- **Task ID.** `compute/20261216-14` (after the start of card -13; tier 1 exploratory). GLiDE CPU rows were already delivered under card -12 and accepted; this report closes the Lightning attempt and records the fold-fit status.
- **Pause and holder.** Checked first: `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` present; fetched `origin/coord/coordinator:COORDINATOR` names Claude Code session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `218bf1daaad0fb51d788d930e55b1c5b5d7558af`; `origin/coord/coordinator` `8556d795a5d7fd3432167c4649ad172ab3c8c551`; `origin/coord/compute` `5d6b973e64f075cf2d0eaf2a2fd5f2ff0bbda683`; Lightning adapter commit `a534a04e62a46f17d6f487366e7775d8f454c45b`.
- **Next action stated before the work.** Resume the recorded `pbc-20261216-14-lightning-rescore` job (no duplicate submission), collect its binding/known-answer outcome, verify no rows were scored on a refusal, and snapshot the active 26-fit TASL-7 batch; continue without waiting for the fits.

## Result (five lines)

- **Lightning adapter bind PASS, known-answer check REFUSED — coverage result, line stopped.** Job `pbc-20261216-14-lightning-rescore` (deepthought2 tmux pane `%108`, pid `400233`, started 10:29:38Z, ended 10:30:32Z, rc 0) at adapter `a534a04e6` on CPU BF16 (32 threads, 112,824 MiB HWM) bound the chat-template mode `chat_template_enable_thinking_false` (`chat_template_sha256 4c616391…`, `prefix "Forecast category:"`, `prefix_token_ids [46142, 8799, 11147, 1058]`, identifiers `" A".." L"` → token IDs 1349,1398,…). The shared known-answer check sent 3 requests and refused: `request 3 expected category 1, got 10`. No prefix, letter or prompt was tuned; **no 181-row scoring ran** (`lightning_rows.jsonl` absent). This is an adapter coverage result, not a scored result or a signed-stage STOP.
- **Observed vectors (categories 0..11; full JSON in evidence).** All three vectors finite and normalised and distinct. Requests 1 and 2 matched their expected categories; request 3 preferred category 10 over the expected category 1. Full 12-bin probabilities are in `known_answer_refusal.json` (sha256 `7cd477af…`).
- **GLiDE CPU rows already delivered.** Card -14 item 2 completed under `compute/20261216-12` and accepted: 181/181 development rows with coverage, 3/3 known-answer pass, 5/5 vectors differ between rows, evidence at `reports/20261216-12-glide-cpu-scoring/` (not repeated here).
- **Kev fold fits: 2 of 27 complete, rest active.** Job `pbc-20261216-12-kev-fits-rest26` on TASL-7 (tmux pane `%0`, pid `158058`, root `/home/dowling/r1_tracks/pbc-20261216-12-kev-fits-rest26`) is running; snapshot at 10:53:48Z: batch `fits_done=1` (rest batch), total finished 2 (s0 from card -12; s1 this batch), s2 started 10:28:08Z and running. s1 finished rc 0 at 10:28:05Z: 2,370 s fit/lease (cumulative `used_gpu_s=4459` = 1.2386 GPU-h across 2 fits), calibration 247 rows T=1.3951 (RPS 0.012153→0.012028), held-out 1,692 rows all finite (raw RPS 0.012881, calibrated 0.012786), sanity PASS (known-answer 3/3, first-5 finite, vectors differ). Current 2-fit mean projects ≈16.7 GPU-h for 27 fits, inside the 20 GPU-h cap; no failure or STOP.
- **Reconciliation.** No duplicate submission, no new local branch/worktree, no D.3c work, no protected input, no outcome-based selection; STOPs and pins preserved. Both deepthought2 Lightning and -15 jobs are terminal; only the TASL-7 fold-fit batch remains active.

## Lightning binding and observed vectors

| Field | Value |
|---|---|
| Job / root | `pbc-20261216-14-lightning-rescore`; root `/tmp/pbc-20261216-14-lightning-rescore`; output `/ceph/dwong/m1-scoring-20261216/pbc-20261216-14-lightning-rescore` |
| Source / adapter | `a534a04e62a46f17d6f487366e7775d8f454c45b`; common script `639613a1…`; provenance `eb16205f…`; STATUS `8e05e3a1…` (`lightning_rc=0 utc=2026-12-16T10:30:32Z`) |
| Mode / template | `chat_template`; `reasoning_mode=chat_template_enable_thinking_false`; template sha `4c616391afdb5b18c48a279dae5a78a1c812367a95e79f20cedad8882ab407f4` |
| Prefix tokens | `[46142, 8799, 11147, 1058]` (all three requests ended with these IDs) |
| Category IDs | `0:1349, 1:1398, 2:1359, 3:1407, 4:1436, 5:1439, 6:1461, 7:1443, 8:1362, 9:1507, 10:1550, 11:1424` |
| Model / dtype / host | `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16` rev `a9904d24…`; CPU BF16; deepthought2; `load_s 30.14 s`; HWM 112,824 MiB |

Request observations (raw logits then softmax probabilities, categories 0..11):

| Req | Expected | Top (prob) | Expected prob | Input tokens / latency |
|---:|---:|---|---|---:|
| 1 | 0 | 0 (`0.484465`) | `0.484465` | 282 / 5.241 s |
| 2 | 11 | 11 (`0.500674`) | `0.500674` | 275 / 3.684 s |
| 3 | 1 | **10 (`0.430922`)** | `0.245532` | 275 / 3.288 s |

```
req1 logits [15.75, 11.4375, 10.8125, 10.0, 10.1875, 11.3125, 14.4375, 9.4375, 10.125, 9.125, 15.4375, 11.6875]
req1 probs  [0.484465, 0.006492, 0.003475, 0.001542, 0.00186, 0.005729, 0.130392, 0.000879, 0.001747, 0.000643, 0.354442, 0.008336]
req2 logits [11.1875, 10.3125, 10.3125, 9.6875, 9.8125, 10.4375, 10.5, 9.0, 9.5, 8.3125, 13.75, 14.0]
req2 probs  [0.030068, 0.012534, 0.012534, 0.006709, 0.007602, 0.014203, 0.015119, 0.003374, 0.005562, 0.001696, 0.389925, 0.500674]
req3 logits [11.0625, 12.5625, 10.8125, 10.1875, 10.625, 10.9375, 10.5, 9.625, 9.375, 8.1875, 13.125, 11.1875]
req3 probs  [0.054786, 0.245532, 0.042667, 0.022838, 0.035372, 0.048348, 0.031216, 0.013013, 0.010134, 0.003091, 0.430922, 0.06208]
```

`error = M1AdapterError: known-answer check refused: request 3 expected category 1, got 10`; `status = KNOWN_ANSWER_REFUSAL`. No row scoring, utility, ranking or teacher/calibration choice was made. Line stopped as the card requires.

## Kev fold-fit snapshot (not waited on)

| Field | Value |
|---|---|
| Active job / root | `pbc-20261216-12-kev-fits-rest26`; TASL-7 tmux pane `%0`, pid `158058`; root `/home/dowling/r1_tracks/pbc-20261216-12-kev-fits-rest26`; driver `run_remaining_fits.sh` `b6abe73f…` |
| Batch status at 10:53:48Z | `status=running`, `fits_done=1` (rest batch; labels `[f0_lr1e-5_s1]`), `used_gpu_s_all_fits=4459`; 3 run dirs exist (s0, s1, s2) |
| Completed fits | s0 (`f0 lr1e-5 seed0`, card -12): 2,089 s = 0.5803 GPU-h, best step 225/295, calibration T=1.3390, held-out 1,692 rows raw RPS 0.012847 / cal 0.012815, sanity PASS. s1 (`f0 lr1e-5 seed1`): started 09:48:31Z, ended 10:28:02Z, 2,370.86 s = 0.6586 GPU-h, best step 270/295, calibration T=1.3951 (247 rows; 0.012153→0.012028), held-out raw 0.012881 / cal 0.012786 (all finite), sanity PASS |
| Running | s2 (`f0 lr1e-5 seed2`) started 10:28:08Z; process pid `166910` (`kev_fold_fit.py --fold 0 --lr 1e-5 --seed 2`) at snapshot; no failure/STOP |
| Cap / projection | 20 GPU-h total across 27 fits; cumulative 1.2386 GPU-h for 2 fits; current mean projects ≈16.7 GPU-h for all 27, inside cap |
| Evidence snapshot | `reports/20261216-14-lightning-and-folds/kev_fits_status.json` (`0d42db41…`), `BATCH_STATUS_remaining26.json`, `batch_remaining26.log`; no fit directory modified |

## Evidence and hashes

| Item | SHA-256 |
|---|---|
| Evidence manifest | `reports/20261216-14-lightning-and-folds/SHA256SUMS` `f25533a69abe77b6a0c2379af1eef6d7d9d403cac3358028603e71a3f7ed97f9` (14 entries, verifies) |
| Lightning STATUS / binding / refusal / provenance | `8e05e3a1ac5548b6477aa995526326b42a45c9daf67e9a7473294a9531f3a5e7` / `d5a3e49ff5a5eab96724560cdeb04770ebfe4b225e5ab7297dbbde5dc64471fe` / `7cd477af375588091c22f751a4badd844ca09d7e00e81abf42da1dfc7ca3861e` / `eb16205fa0832a449549d6bca77d84992845273593f6e1767a4a7d9402fc17c0` |
| Lightning run.log / state check | `e171ef583eca84dc8cd62945f2b981c54e40a6dc523201e8ad006159edfe0866` / `2b7a773b48f92c531a379693e7e43242f53e91f07d1baea7fb34780e5a758e29` |
| Lightning scripts | `score_lightning_chat.py` `79c534c6cd3bee3094345754d2e2ad995d380323655917b3a0dcda01e9307894`; `run.sh` `262f6d8d165375a88eb63a61e89c8bee06dcbb240286e608ee1e454ef321b3a1`; `m1_score_common.py` `639613a11b6bdd3ef5fab7ee967449ddf823183cd32f5479a695f27e15b0daba` |
| Fits snapshot | `kev_fits_status.json` `0d42db419c19ae467b8a6cbd3b801e4d051a442ffc6184098106877a9c3dffbf` |
| Prior GLiDE CPU delivery | `coord/compute` `reports/20261216-12-glide-cpu-and-kev-first-fit.md` and `reports/20261216-12-glide-cpu-scoring/`; report -12 accepted |

## Tier, tests, review and next

- **Tier 1 exploratory development only.** No repository code changed; no test suite implicated. No Science review, extra signature or formal claim is requested; Coordinator technical acceptance owns the verdict. No teacher, calibration, ranking or paper claim is made from the refusal or the development folds.
- **What decided alone.** Stopping the Lightning line at the mandatory known-answer refusal without changing prefix, letters, prompts or mode; preserving the observed vectors as a coverage result; recording the active fit batch without resubmitting or interrupting it.
- **What happens next.** Lightning remains a coverage gap for M1 (the other three adapters' rows stand); no retry/tuning under this card unless a future authorized card changes the adapter. Collect the 26-fit batch (`pbc-20261216-12-kev-fits-rest26`) when it finishes, verify each fit's report/SHA256SUMS and the aggregate 27-fit grid within 20 GPU-h, and report; a signed §4A card takes TASL-7 priority if it needs that card.

## State, slots, inherited name, jobs

- **Active remote jobs.** `pbc-20261216-12-kev-fits-rest26` (TASL-7, active; see snapshot). Terminal this round: `pbc-20261216-14-lightning-rescore`, `pbc-20261216-15-a4-pins-services`. No duplicate submission.
- **New local branch / worktree.** None. Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` reused after `worktree_budget.py --check-reuse` at `5d6b973e64f075cf2d0eaf2a2fd5f2ff0bbda683`; local branches 20/20, worktrees 321/32. The slot remains the Compute report slot; dependency: Coordinator acceptance/publication of this report (and any later acceptance) to `main`.
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` (the Compute worker-home checkout) remains an active worker dependency; not detached or released by this task.
- **Changed blockers.** M1 Lightning coverage is refused at its known-answer check (recorded coverage result). Fold-fit completion waits on `pbc-20261216-12-kev-fits-rest26`; D.3c remains P2 and untouched.
