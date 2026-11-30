# Compute round 20261130-16 — Paper C (a) attempt `a02` launched on deepthought2; `-15` review branches pushed; G.5 and D.3a running

**Tasks:** `compute/20261130-14` (Paper C (a) retry launch; **launched**, running), the tail of
`compute/20261130-15` (push the two missing review branches and file the round report), and the standing
G.5 `mlgym_fmnist campaigns-wave2` / D.3a `a02` monitoring.
**Base:** `origin/main` `4f33f5f819b49c542454199cd8474594cfd12fab` (published 13:00 CET).
**Report branch:** `report-20261130-16`, based on `origin/coord/compute` `aa71ec572`.
**Result:** no STOP. Paper C (a) `a02` is running under the signed retry note; no Paper B job needs
deepthought2. `compute/20261130-15` is complete: both cited review branches now exist on `origin`.

## `compute/20261130-15` — push the missing review branches (done)

Both review branches were local-only; they are now pushed at the exact tips the `-15` report cites:

| Unit | Deliverable tip | Review branch and tip | Final verdict |
|---|---|---|---|
| `compute/20261130-13` D.3a audit window | `compute-20261130-13-d3a-audit-window` @ `609e8d3af42b231f2084c32b05163270644e0668` | `compute-20261130-13-d3a-audit-window-review` @ `1d6cb21eef45d2a7c9edfecdb5d8bef713bc0f4e` | **ACCEPTED** at `609e8d3a` (F8 fixed) |
| `compute/20261130-10` item (b) Paper C (b) STOP | `compute-20261130-10-paperc-b-launch` @ `aa5f5ba3432be37ea0380d3ed6efff914036dc71` | `compute-20261130-10-paperc-b-launch-review` @ `438bde1d1dea6ff35ac73ef8e0ae30758d898e92` | **ACCEPTED WITH MINORS**, no material finding |

The round report was appended to `coord/compute` (`e5f9df81d..aa71ec572`, fast-forward, no force push).
No other change.

## `compute/20261130-14` — Paper C (a) attempt `a02`: **RUNNING**

**Deliverable (launch record):** `compute-20261130-14-paperc-a02` @
**`7d3c2d61a9a40f4eff6e6137d8fd11724c56e5f9`**.
Record `docs/r1/reports/paperc_measure_a_a02_20261130/RECORD.md`; captures, `SHA256SUMS.txt` and the exact
commands are in the same directory. Review is **pending** (it follows the seal and final result).

**Bindings checked on the host:** note `ea4a6456…`; review `fae1e6d9…` (`Code-Commit: c388646f…`,
`Verdict: ACCEPTED`); executable commit `c388646f6f5099690dfd634121c6a5acaf0e6a19` (tracked-clean,
ancestor of `origin/main`); published `4f33f5f8` (tracked-clean, freshly fetched); plan reproduced
`3638543c…` and **byte-identical to the a01 sealed plan**; runtime rebuilt `fdf2fbf3…` (byte-identical);
harness `6adf3859…`; inputs `812468e2…` / `bb6d891c…` / `3d12ce05…` / registry `e1f57ddd…`.

| Field | Value |
|---|---|
| Host | deepthought2, 128 logical CPUs, load `10.73` at dispatch |
| tmux session | `paperc-measure-a-20261130-a02`, created `2026-11-30T12:00:29Z` |
| Wrapper / runner | pane pid **1570399**; python driver pid **1570561**, 16 process-pool workers |
| Attempt | **`20261130T1200Z-a02`** |
| CPU mask | 63 CPUs, re-sampled at dispatch; mean chosen-CPU busy **0.044 %**, max **0.2 %**, 47 spare; no chosen CPU above 20 % |
| Scratch / out / seal | `/tmp/paperc_measure_a_20261130T1200Z-a02`; `/ceph/dwong/paperc_measure_a/20261130T1200Z-a02/out`; `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T1200Z-a02` |
| Log | `/ceph/dwong/paperc_measure_a_20261130/run_20261130T1200Z-a02.log` |
| Runtime start | `2026-11-30T12:00:29Z`; first `digits_mlp` seeds `success=True` in ~2 s |

The 63-CPU mask:
`1,4,5,6,7,8,10,11,12,13,14,15,17,18,20,22,31,33,34,38,40,43,44,53,54,55,57,61,63,68,73,74,75,76,78,79,80,82,83,84,87,88,91,92,93,94,96,99,103,104,106,108,109,111,112,115,117,118,119,121,122,123,125`.
The wrapper runs
`taskset -c <mask> env OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=NUMEXPR_NUM_THREADS=1`
around the note's `python -m paperc.incumbent_audits run` command; the runner's own host/affinity/thread checks
accepted it.

**Paper B reconciliation:** D.3a is on Ada card 7; G.5 is on TASL-2; C(b) is STOPped with its scene sealed
and no deepthought process. No `dwong` Paper B process or Paper B Condor job on deepthought2 at dispatch.
The earlier failed wrapper `20261130T1145Z-a02` created only empty directories and started nothing; those
empty directories are preserved (nothing deleted) and are not this attempt.

**Stop/monitor:** stop and report if this run's load exceeds 64 or Paper B needs the CPU set. On any bad
result the wrapper writes `STOP.json` and seals the scene. The launch record will be extended with the seal
hashes and the summary; independent review, then the finished-task report.

## Standing Paper B

| Item | State at `12:03Z` |
|---|---|
| G.5 `mlgym_fmnist campaigns-wave2` | running on TASL-2; `audit_g5` pid `3069615` active, wave-2 campaign audits in progress (`instance_*_history` present); no node stop |
| D.3a `a02` | **30 / 49** chunks sealed, 1 running (`A1__openml_ionosphere__r0`); last sealed `A0R__openml_ionosphere__r0`; no STOP |
| D.3a terminal audit | not started; `compute/20261130-13` window reserved (10 h from the chunk-49 seal; central projection `22:46Z`) |
| Paper C (a) a01 | STOP record merged; a02 now running |
| Paper C (b) | STOP; retry path is a coordinator decision (`local/20261130-18`); no compute launch until then |
| v2.2 SIF pull | `d3b-v22-image-pull-20261130-c` on deepthought2 (running elsewhere; record/review later) |

## Tests and checks

No repository code changed in this round, so no `r1/tests` suite applies. The `-14` checks are the
note/review/PLAN binding, byte-identical `prepare` and runtime rebuild, four input digests, paper/harness
clean checks, and the CPU/host/space preflight; the seal check follows. `-15` changed only two remote refs
and the report branch.

## Decided alone

Chose a new attempt id `20261130T1200Z-a02` rather than reusing the empty failed `…1145Z-a02` directories;
re-sampled the 63-CPU mask at dispatch (dropping CPU 127 as the size choice); left the empty failed-attempt
directories in place; filed the launch record and this interim report before the run finished, per the
"report job IDs immediately" rule.

## What the next round checks

- **Running:** Paper C (a) `a02` (tmux `paperc-measure-a-20261130-a02`; driver 1570561); G.5
  `mlgym_fmnist campaigns-wave2` (TASL-2); D.3a `a02` chunk 31 on Ada card 7.
- **On a02 exit:** `SEAL_STATUS.json` and `sha256sum -c` in the seal; `summary.json` (or `STOP.json`); append
  the seal hashes/result to the record, obtain an independent review, then report the finished task.
- **On G.5 `NODE_EXIT=0`:** `audits-wave2`, then the wave checks and seal; then `mlgym_breakout_minatar`,
  `mlgym_houseprice`, `autoresearch_fixedtokens`, then addenda 1–4.
- **D.3a:** terminal audit triggers on chunk 49 (central `22:46Z`); re-check 16 workers / ≥10 free / cotenancy.
- **C(b):** waits on the coordinator's retry-path decision (`local/20261130-18`); must not overlap the D.3a
  audit window on deepthought.
- **Idle:** deepthought CPU after the a02 run; Ada cards 2/4/5/6; TASL-7 is the G.5 proposer.
