# P.4 phase-2 grid — hold installed before `select`/`calibrate` (correction record)

**Task.** `compute/20261207-04` (P.4 phase 2 grid relaunch), correction of 7 December 2026 03:35 by the coordinator.
**Base.** `origin/main` `19c40f6b4683b1025297370fbf7783cb3eb5621a`; queue `origin/coord/coordinator`
`f4bd209f4` (incident correction); predecessor record `compute-20261207-04-p4-relaunch` @
`7abcf5d510072830df3ab3a8e29bbbc731e86cc7`.
**Branch.** `compute-20261207-04-p4-grid-hold`.

## Correction accepted

The retry disposition for P.4 phase 2 was **not** given by the author. The line in `AUTHOR.md`
quoted by the coordinator as a reply (`P.4 phase 2 重试：…`) is a **proposed** reply, not the
author's answer. Card `compute/20261207-04` was BLOCKED when the grid was started; the seven
`attempt-02` retries are unratified. The coordinator's instruction is to **let the grid run** but to
**feed neither the seven `attempt-02` cells nor any fold containing them into `select`/`calibrate`**
until the author rules.

## What was done

- **Did not kill anything.** The 394-cell grid (`p4p2-grid-retry-20261207`) continues; no fit
  process received a signal and no output directory was changed.
- **Prevented the automatic unratified stage.** `run-grid.sh` (sha256
  `c18999332cf5960481f91d0008458b14e0dbb3578d4214c5100f148c215bfbec`) calls `select` and
  `calibrate` unconditionally after all eight fit workers return (capture
  `captures/driver-select-block.txt`). The launcher's `completed_attempt()` accepts a cell's single
  sealed attempt, so the seven `attempt-02` fits would enter selection.
  The driver parent `bash run-grid.sh` **pid 2772800** was sent `SIGSTOP` during this round (first
  verified `2026-12-07T02:57:31Z`; `STAT T+`). The eight worker subshells and every fit process were
  left running (`STAT S+`/`Rl+`), so the signed cells continue to finish. When the workers exit, the
  stopped parent cannot proceed to `select`/`calibrate`. The top-level `run-p4p2-all.sh` (pid
  2772796) waits on it and therefore cannot start `run-learning.sh` either.
- **Reversible.** `kill -CONT 2772800` resumes the same driver after the author rules; no restart,
  no new attempt and no new job are needed. Until then the hold stays in place.

## State at the hold check (`2026-12-07T02:57:31Z`)

| Item | Value |
|---|---|
| Grid start | `2026-12-07T02:21:10Z`, `authorize` rc 0 on published main `19c40f6b4` |
| Pending cells at launch | `394` (`jobs.json`) |
| Sealed cells now | `5` total: `2` `attempt-02` + `3` `attempt-01` |
| `attempt-02` sealed | `full/pooled/kev-4b-lr3e-05-s0`, `full/pooled/kev-4b-lr0.0001-s0` |
| `attempt-02` running | five: `lr1e-05-s1`, `lr1e-05-s2`, `lr3e-05-s1`, `lr3e-05-s2`, `lr0.0001-s1` |
| `attempt-01` running | three (qwen3.5-4b-base cells) |
| `GLOBAL_STOP` / `LEARNING_GLOBAL_STOP` | absent |
| New failure lines | none; `fit-failures.txt` contains only the seven pre-relaunch `2026-12-06T23:42:26Z` lines and the old aggregate line |
| `select`/`calibrate` | no `run/select-*`, `run/calibrate-*`, `selection.json` or calibration output |

Capture: `captures/hold-state.txt`.

## Journal / remote identity

Reused the recorded submission; nothing new was submitted.

| Field | Value |
|---|---|
| task | `compute/20261207-04` |
| host | `ada_server` (`ucrtasl`, user `zli538`) |
| kind | `tmux` |
| key | `p4p2-grid-retry-20261207` |
| remote id | `tmux:p4p2-grid-retry-20261207 pane_pid 2772796`; driver pid `2772800` |
| journal | `intent` 02:20:42Z, `submitted` 02:21:01Z |

## Evidence boundary

Only counts, pids, process states, paths, timestamps and sha256 values were read. No label,
prediction, fitted parameter, metric or other private value was read or written. The two sealed
`attempt-02` cells are recorded only by path and `complete.json` presence.

## Next

1. **Author** ratifies or declines the seven `attempt-02` retries.
2. If ratified: `kill -CONT 2772800`; the driver proceeds to `select`/`calibrate`/`learning`
   unchanged. If declined: keep the hold, preserve the seven `attempt-02` trees, and design the
   reviewed exclusion/re-run path before any `select`/`calibrate`.
3. Compute monitors `run/fit-done.txt`, `run/fit-failures.txt`, `run/GLOBAL_STOP` and the hold;
   reports at least daily and immediately when held device-h crosses 255.
4. `compute/20261207-03` (Gemma context pilot) remains blocked: the grid owns all eight Ada cards.

## Decided alone

Installed a reversible `SIGSTOP` hold on the grid's parent driver — not on any fit — to enforce the
coordinator's explicit bar on unratified `select`/`calibrate`; reused the recorded job identity; read
no private value. No signed condition, cap, budget, note, spec, launcher or cell was changed.
