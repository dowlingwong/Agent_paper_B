# Compute — `kev-4b` and `qwen3.5-0.8b-base` sealed; `qwen3.5-4b-base` still running; G.5 wave 1 at 370/440

**Tasks:** `compute/20261129-12` (seal `kev-4b`, then relaunch it) and `compute/20261129-13` (freeze
windows; faster transfer), with `compute/20261128-24` / `compute/20261126-06` (G.5) continuing.
**Base:** `origin/main` `30c09003f3c918d3253f5b81ddbfed089b50d68e` (the freeze base).

**Result: two arm outputs are sealed, no evidence STOP.** `kev-4b` is sealed `attempt-1` as a protocol STOP
(`origin/main` stale in `trackp.py sft-data`, 2.4004 GPU-h) and `qwen3.5-0.8b-base` is sealed `attempt-2`
STOP-free (0.7404 GPU-h). The 8.1 GB `kev-4b` and 2.79 GB `qwen0.8b` transfers both verified against
`SHA256SUMS`. `qwen3.5-4b-base` is still training (13 of 15 runs; the two 500-step learning-curve seeds
remain). G.5 `mlab_imdb` `audits-wave1` is at 370/440 rows and 15/44 units. The main freeze therefore
continues until `qwen3.5-4b-base` ends; `kev-4b` was **not** relaunched, because card `compute/20261129-13`
requires a coordinator card naming the freeze base first.

## Sealed P.4 attempts

| Arm | Attempt | Receipt sha256 | Outcome | Charged | Card |
|---|---|---|---|---|---|
| `kev-4b` | `attempt-1` | `5b9349498843d658f877105d16a74b5898eea3ec329f01a23db78d8c3f6fcef6` | `stop_class: protocol`; `identity_verified: true`; `sums: verified` | 2.4004 GPU-h | 2 `GPU-f439cca8…`, start/end other processes 0/0 |
| `qwen3.5-0.8b-base` | `attempt-2` | `c2d4f6e1ec520110c0da2070366a962658e52e081bef015d9880b0da747cb3aa` | `stop: null`; `identity_verified: true`; `sums: verified` | 0.7404 GPU-h | 5 `GPU-5357dc5f…`, start/end other processes 0/0 |

Sealed roots: `/ceph/srv/dwong/paperb/trackp_p4/trackp-p4-p1-20261122-a/<arm>/attempt-N/`. Both receipts bind
the job record, `p4_run.log` and launcher record; the `kev-4b` receipt sha256 for the direct launch is
`33f6d99e9f9686fb86c564388683007833a34e12a8496bff43aeaed0e8fd4770` and its `job_record.json` is
`5455d281bb1493db496ac74fc91f7c95b78ad6a48eb8896f0b3b2216fec80930`. Seal threshold after both seals:
**19.3841 GPU-h** against the 40 GPU-h reporting figure (not reached; reporting only).

## Transfer (`compute/20261129-13` item 2)

Both outputs used the detached Mac relay **Ada → Mac → deepthought**, resumable by byte offset, ending in
`sha256sum -c SHA256SUMS` on deepthought. No alternate route was needed: the observed rate was ~1.3–1.7 MB/s,
not the earlier 0.3 MB/s.

| Output | Bytes | Start / end (UTC) | Destination | Verification |
|---|---|---|---|---|
| `kev-4b` `out.tar` | 8,123,320,320 | 07:23:27 / 08:41:14 | `/work/dwong/p4_kev4b_20261129` | `out.tar: OK`, `job_record.json: OK`; sha256 `e2b2ec5d…` |
| `qwen0.8b` `out.tar` | 2,791,874,560 | 07:59:01 / 08:34:05 | `/work/dwong/p4_qwen08b_20261129_b` | `out.tar: OK`, `job_record.json: OK`; sha256 `4140a14a…` |

## Running elsewhere (not duplicated)

| Item | ID / evidence | State |
|---|---|---|
| P.4 `qwen3.5-4b-base` | tmux `p4-p1-qwen4b-20261129-b`, launcher pid 2316837, job dir `…/qwen3.5-4b-base/20261129T065539Z-2316837-b5f976`, Ada card 6 | **running**: 13/15 runs (`lr0.0001_s0_n500` in progress; `n500` seeds 1–2 remain), `direct_launch.json` status `running` |
| G.5 `mlab_imdb` `audits-wave1` | tmux `g5-a1-mlab-imdb-20261129` on TASL-2, `audit_g5` pid 2016502 | **running**: 370/440 rows, 15/44 units; `wave_checks_wave1.json` not yet written |
| G.5 other nodes | — | wait for this node's wave 1 to finish before `campaigns-wave2` |
| D.3a on Ada | — | waits for rev 7 signature/freeze and P9; card 7 free |
| HTCondor | `760161.0` removed 03:33:02Z, no V100S route | no startable GPU; nothing submitted |

## Tests and review

- No code change in this report. `p4_lib.py seal` is the reviewed P.4 launcher code at `29258776`; it
  re-verified each `SHA256SUMS` before copying. No repository suite applies to a run or a seal.
- Transfer bytes were verified independently on deepthought with `sha256sum -c SHA256SUMS`.
- No sealed/test/evaluation value was read; no other user's process was touched; no `main` push, no delete.

**Decided alone:** to seal `kev-4b` as soon as its transfer verified rather than wait for the freeze-base
card (the seal changes no evidence run and keeps the attempt count correct); not to relaunch it without the
coordinator's named freeze base; to leave `qwen4b` running under its card lease and transfer it after it ends.

## What happens next

1. When `qwen3.5-4b-base` ends, report **“P.4 no arm running”** with its seal; the coordinator can then lift
   the freeze. Transfer and seal it as a new attempt (never resume).
2. `kev-4b` relaunch waits for a coordinator card that names the freeze base commit; stage `ada-6` is already
   built and checked (`STAGE_MANIFEST.json` `e2caa077…`, spec `459f799b…`).
3. G.5: finish `audits-wave1`, confirm `wave_checks_wave1.json`, then start `campaigns-wave2` on TASL-2 with the
   same note and launch base.
4. D.3a waits for the author's revision-7 signature and P9; E-INT waits for its published development binding.
