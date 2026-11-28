# Compute round — P.4 phase-1 launch (first arm) and G.5 `mlab_cifar10` waves

**Result: P.4 phase-1 `kev-0.8b` is launched on one empty Ada card after one sealed infrastructure
attempt (`uv` missing from `PATH`); G.5 `mlab_cifar10` `campaigns-wave2` is running after
`audits-wave1` finished clean. No evidence STOP.**

- Task: `compute/20261128-25` (P.4 phase-1 launch) and `compute/20261128-24` / `compute/20261126-06`
  (G.5 main run), with `compute/20261128-03` (D.3 pool cadence) not yet due.
- Round base: `origin/main` `fc4a504d` at the close of this report; the P.4 checks ran at
  `8ca2c86c`, the G.5 launch checkout is `2178bc6e` with `origin/main` fetched to `8ca2c86c`.
- All long jobs are detached; no job was duplicated. The journal has the intents and submitted
  entries for keys `p4-p1-kev08b-20261128`, `p4-p1-kev08b-20261128-a2` and
  `g5-w2-mlab-cifar10-20261128`.

## P.4 phase 1 on Ada — `compute/20261128-25`

**Task and base.** `compute/20261128-25`; signed note `docs/r1/authorizations/trackp_p4_20261128.md`
on `main` `8ca2c86c` (sha256 `2e4db121f53f8e725addca1db2404df4ea3c2e600c635992f0b92a37f0962615`),
signed spec `r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json` sha256
`d9ab62698828adc459c8084c17e2ffd4ae000df71957a155d9e0cb83bf6d5ca6`, launch checkout
`fcfd63f3f6e57c64c7f9c5a233a937dbfbbf6576`, host class `ada_rtx6000` through the reviewed
`zli538` venv route.

**Official checks (PASS).**

| Check | Result |
|---|---|
| `p4_switch.py check --stage … --note …` | PASS: note `2e4db121…`, spec `d9ab6269…`, stage manifest `517f50e56fe4c69f4d45de48e71d0034c79fadb6b1008b31232be083a44ba2d1`, projection 20.57 GPU-h |
| `p4_switch.py submit --arm kev-0.8b --spec …` (both keys) | PASS: launch binding `paper_commit 0b465954`, `head fcfd63f3`, `main 8ca2c86c`; cap charged 3.1104 GPU-h, projected 3.02 |
| stage build (`p4_render_jdl.py stage … --host-class ada_rtx6000`) | PASS: all 4 descriptors, table pins `d0048567…`, `b585b727…`, `build.json 7f56619c…`, partition `6a6327a3…`, receipt `f06e37a9…` |

**Attempt 1 — sealed infrastructure STOP.** The first launch (tmux `p4-p1-kev08b-20261128`, job dir
`…/kev-0.8b/20261128T224727Z-3633701-30b269`) STOPped at the env-freeze step:
`STOP: unexpected FileNotFoundError: [Errno 2] No such file or directory: 'uv'`. The job had
completed identity and clone only; no training ran and no GPU work was charged. The cause is the
launcher `PATH`: `uv` is at `/home/zli538/.local/bin/uv` (the host fill records 0.7.8), which the
non-interactive launch shell did not include. The attempt was sealed, not resumed:
`/ceph/srv/dwong/paperb/trackp_p4/trackp-p4-p1-20261122-a/kev-0.8b/attempt-1/`,
`SEAL_RECEIPT.json` sha256 `e885cd2529539d99f3ee6fd42eb077d079ea454ff69572463b232e6209527b83`,
`job_record.json` `994855f1…`, `direct_launch.json` `35aec5c1…`, `stop_class: infrastructure`,
`charged_gpu_hours: 0.0104`, card `GPU-f439cca8…`, zero other processes before/after.
The coordinator's note that attempt 1 was a "venv path not found" is imprecise: the venv was found
and Python 3.12.10 ran; `uv` was absent from `PATH`.

**Attempt 2 — running.** A new stage (`ada-2`, same manifest `517f50e5…`) was submitted at
`2026-11-28T22:49:04Z` and launched at `2026-11-28T22:49:55Z` with
`PATH=/home/zli538/.local/bin:…`. Stable tmux key `p4-p1-kev08b-20261128-a2`; launcher pid
`3650692`; job dir
`/data1/zli538/paperb_p4_20261127/jobs/trackp-p4-p1-20261122-a/kev-0.8b/20261128T224955Z-3650692-5c1483`.
Card 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, 48,427 MiB free, zero other compute processes
at start. The attempt passed the `uv` freeze step, cloned the harness and paper at `0b465954`,
built the table/release, and is staging the pinned 0.8B weights from HuggingFace (674 MiB staged at
this report). Training has not started yet; no STOP record.

**Next for P.4.** Let `kev-0.8b` finish, copy `out.tar`, `job_record.json`, `SHA256SUMS`,
`p4_run.log` and `direct_launch.json` to a `/ceph`-capable host, seal as `attempt-2` to
`/ceph/srv/dwong/paperb/trackp_p4/…/kev-0.8b/`, verify `stop: null` and `identity_verified: true`,
then submit the other three arms from a new stage with `--first-record <attempt-2>/job_record.json`.
Report GPU-h against the 40 GPU-h reporting threshold. The first arm does not count as a STOP of
the note.

## G.5 `mlab_cifar10` — `audits-wave1` finished, `campaigns-wave2` running

**`audits-wave1` chunk 0 complete and clean.** Node log
`_logs/mlab_cifar10-20261128T211000Z-1777327.node.log`: `NODE_EXIT=0` at
`2026-11-28T22:09:58Z`. Record `audits-wave1/chunk-0/attempt-1`, `finished_utc 22:09:58Z`,
`stop: null`, `stop_class: null`, `gpu_seconds 3596.3`, `out.tar` sha256
`baf2e556f3ab2dd5efa2502dadee4a9aa0c362d151e5a6eafcfebdc34cd6c421`; `SHA256SUMS` 3/3 OK;
`diagnostics.json` 230 ok, 25 divergent, 0 infrastructure; `wave_checks_wave1.json`
`stops: []`, `warnings: []`.

**`campaigns-wave2` running.** tmux `g5-w2-mlab-cifar10-20261128`, wrapper pid `1836076`,
`g5_tasl.py run` pid `1836089`, engine pid `1836414`, node log
`_logs/mlab_cifar10-20261128T224612Z-1836076.node.log`; started `2026-11-28T22:46:12Z`. It used the
same published base `2178bc6e`, the TASL-7 proposer `server-1` (pid `3096456`), the TASL-2
`gpu0.lock`, CPUs 0–7, and the copied `server_record.json`. At this report the engine is in
`instance_5_history` (ledger 17 manager steps), the proposer log is advancing, and no STOP or
refusal is recorded.

**Next for G.5.** After `campaigns-wave2`: run `audits-wave2`, then `seal-node` and `seal-run` on
TASL-2. Do not start addenda or TASL-7 audit chunks while CPUs 0–7 / the server card are held.
Re-read the pool at/after `2026-11-29T00:16:04Z` for `compute/20261128-03`; submit only on
`Start = true`.

## Tests, review and branches

No code was changed by this round, so no full-suite capture applies. The P.4 checks are the official
`p4_switch.py check` / `submit` (above) and the signed note's P1–P8 PASS lines; the G.5 checks are
the `g5_tasl.py run` gate at each job start (note, launch binding, pilot basis, host checks) and the
completed wave records. No independent review is required for a run; the launch validators and the
sealed receipts are the evidence. The report branch is the only deliverable branch: `coord/compute`, previous tip `d6c6e881`; this
report's commit is the tip on `origin/coord/compute` after the push.

## Round status

| Item | State | Waits for / job ID |
|---|---|---|
| P.4 `kev-0.8b` | **running** | tmux `p4-p1-kev08b-20261128-a2`, pid 3650692, job dir `…/20261128T224955Z-3650692-5c1483` |
| P.4 other arms | blocked | `kev-0.8b` sealed STOP-free record |
| G.5 `mlab_cifar10` `campaigns-wave2` | **running** | tmux `g5-w2-mlab-cifar10-20261128`, pid 1836089 |
| G.5 `audits-wave2`, seal | pending | `campaigns-wave2` |
| G.5 addenda 1–4 | blocked | main run releases TASL-2 CPUs 0–7 |
| G.5 TASL-7 audit chunks | blocked | server holds TASL-7's card during campaign waves |
| G.5 P11 TASL-2 items | blocked | CPUs 0–7 held by G.5 |
| D.3 batch preflight `compute/20261128-03` | not due | next pool read `2026-11-29T00:16:04Z`; no job |
| D.3a production launch | blocked elsewhere | `local/20261128-21` binding and author P9; no compute job |
| houseprice CPU-set, HTCondor cleanup, screening, G.1b | done earlier | — |
| E-INT census, Paper C 3B | blocked | signed authorization/spec or design/author |

**Idle:** TASL-7's card is held by the G.5 proposer; TASL-2 CPUs 0–7 by the wave; Ada card 2 by
P.4; the other Ada cards are free but Paper B has no ready card for them. No other compute card is
runnable this round.

**Decided alone:** to treat the missing `uv` as an infrastructure failure of the launch and repeat
it in a new stage with the account's documented `uv` on `PATH` (no signed value, spec, image, pin
or assertion changed); to seal attempt 1 before the repeat; to launch the second G.5 wave from the
same clean base while the first wave's audit record was still being read; and to leave the other
P.4 arms and the G.5 addenda waiting.

**Rows (g) acknowledged:** placement is free within the rows; no request was edited to get a slot;
no wall-clock limit decided anything; no sealed, test or label value was read; no other user's
process was touched.
