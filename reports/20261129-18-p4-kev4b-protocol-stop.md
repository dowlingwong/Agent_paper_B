# Compute — P.4 `kev-4b` protocol STOP on the same `origin/main` guard; output transfer running

**Task:** `compute/20261129-11` / `compute/20261128-25`, under the published
`docs/r1/authorizations/trackp_p4_20261128.md` (sha256
`06df87721bc1470d50240fdd25f87ee443079368869805465dcef29c885e34d9`). **Base:** `origin/main`
`30c09003f3c918d3253f5b81ddbfed089b50d68e`.

**Result: protocol STOP, not an evidence outcome.** `kev-4b` stopped in `trackp.py sft-data` at
07:10:27Z with `ValueError: origin/main is stale or missing; fetch before evidence use`, exit 2,
2.3895 GPU-h charged. It cloned at 04:46Z when `origin/main` was older; the E-INT merges moved
`main` before the 06:30Z freeze could protect this already-running attempt. Its card was empty
(0 other processes) at start and end. The output is intact on Ada (8,123,320,320 B) and is being
transferred for sealing.

## `kev-4b` attempt

| Item | Value |
|---|---|
| Job directory | `/data1/zli538/paperb_p4_20261127/jobs/trackp-p4-p1-20261122-a/kev-4b/20261129T044626Z-1583731-a8c8cb` |
| Start / end | 2026-11-29T04:46:26Z / 07:10:27Z; wall 8,641.422 s |
| Card | 2 `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`; `other_processes_start/end` 0/0 |
| `job_record.json` | `stop_class: protocol`; `gpu_hours: 2.3895`; selected lr `1e-4`; sha256 `5455d281bb1493db496ac74fc91f7c95b78ad6a48eb8896f0b3b2216fec80930` |
| `direct_launch.json` | `status: finished`, exit 2; sha256 `33f6d99e9f9686fb86c564388683007833a34e12a8496bff43aeaed0e8fd4770` |
| `p4_run.log` | sha256 `28b9dbc04c496635cbe540d95607b3b34febfaac03e6fbef44fbee99ea9a2c0b` |
| `out.tar` | 8,123,320,320 B; sha256 `e2b2ec5d3d79092ce21b1cc93081e121d7de255a7e3d2639ecd0d7dfd76f12eb` (per the job's `SHA256SUMS`) |
| Transfer | detached Mac tmux **`p4xfer-kev4b`**, script `/tmp/p4_kev4b_transfer.sh`, log `/tmp/p4_kev4b_transfer.log`, destination `/work/dwong/p4_kev4b_20261129`; resumes by byte offset and runs `sha256sum -c SHA256SUMS` |
| Seal | **pending** the transfer; then `p4_lib.py seal … --arm kev-4b` on deepthought from the `29258776` checkout |

## Charge

Charged after this STOP: **18.6928 GPU-h** (`16.3033` before plus `2.3895`); with `qwen3.5-4b-base`
still pending at 7.25 projected, about **25.94 GPU-h** against the 40 GPU-h reporting threshold.
No threshold was reached; nothing stops for it.

## Running after this round

| Item | State | Next |
|---|---|---|
| `qwen3.5-0.8b-base` | **running**, `sft-dev` (past `sft-data`), card 5 | report 17; train, transfer, seal |
| `qwen3.5-4b-base` | **running**, `sft-dev` (past `sft-data`), card 6 | report 17; train, transfer, seal |
| `kev-4b` output | transfer tmux `p4xfer-kev4b` | seal `attempt-1` when `SHA256SUMS` verifies |
| G.5 `mlab_imdb` `audits-wave1` | running on TASL-2 | `wave_checks_wave1.json`, then `campaigns-wave2` |
| Ada card 2 / card 7 | free | kev-4b retry, or D.3a after rev 7/P9 |

## What happens next

The `kev-4b` **retry** needs a new stage (`ada-6`) and a quiet-`main` window for its whole staging
run (about 2.4 h to `sft-data`, longer than the qwen window), or an explicit coordinator
disposition. It should not be relaunched into a moving `main`: the guard is the note's and would
stop it again. The two qwen retries are already past the guard and may keep training.

**Decided alone:** to stop after recording the STOP rather than immediately spending another 2.4 h
on a retry whose guard window was not arranged; to move the 8.1 GB output to a detached resumable
tmux transfer instead of blocking the round; to leave the retry decision to the coordinator because
it needs a new stage and a quiet-main window. No request was edited; no other user's process was
touched; no `main` push; nothing deleted.
