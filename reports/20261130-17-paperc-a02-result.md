# Compute round 20261130-17 — Paper C (a) `a02` **finished**: rc 0, 4,960/4,960 audits, no STOP, seal verified; G.5 `mlgym_fmnist` wave 2 sealed and audits launched

**Task:** `compute/20261130-14` (Paper C (a) retry attempt `a02`) — **finished, review ACCEPTED WITH MINORS**.
**Also this round:** the tail of `compute/20261130-15` (both `-13`/`-10` review branches pushed; report on
`coord/compute`), the standing G.5 main run (`compute/20261128-24` / `compute-20261126-06`) and D.3a
monitoring (`compute/20261129-22`).
**Base:** `origin/main` `4f33f5f819b49c542454199cd8474594cfd12fab` at dispatch; `main` advanced to
`51881fbda` during the round (the coordinator merged the `-13` window and C(b) STOP records).
**Report branch:** `report-20261130-17`, based on `origin/coord/compute` `3eb2d19d3`.
**Result: no STOP.** Paper C (a) `a02` completed in 16 min 7 s with 4,960 of 4,960 seed audits successful and
a verified seal. The G.5 `mlgym_fmnist` wave-2 campaign sealed `NODE_EXIT=0` and its `audits-wave2` job is
running on TASL-2. D.3a continues (30/49 chunks sealed).

## `compute/20261130-14` — Paper C (a) `a02`: **PASS (rc 0), review ACCEPTED WITH MINORS**

**Deliverable:** `compute-20261130-14-paperc-a02` @
**`282da99a80da8f4b4714ae9083c01d8901fa20f1`** (tip reviewed; record directory only).
**Review:** `compute-20261130-14-paperc-a02-review` @
**`ff31912837a6d3acc72a5f27ccb3467beeb057ce`** (one commit on top of the reviewed tip; only `REVIEW.md`),
`FINAL VERDICT: ACCEPTED WITH MINORS @ 282da99a8`. The coordinator may merge the deliverable at `282da99a8`.

| Field | Value |
|---|---|
| Host | deepthought2, 128 logical CPUs |
| Attempt | `20261130T1200Z-a02`; tmux `paperc-measure-a-20261130-a02` (pane 1570399, driver 1570561) |
| Run | started `12:00:29Z`, `rc=0` at `12:16:35Z`, sealed `12:16:36Z` (16 min 7 s) |
| Audits | **496/496 configurations**, **4,960/4,960 ten-seed runs**, **0 failures**, 0 invalid, coverage 100 % |
| STOP | **none** (`STOP.json` absent) |
| CPU window | 63-CPU mask, 16 workers, 47 spare; chosen CPUs mean 0.044 % / max 0.2 % busy at dispatch; four thread caps = 1 |
| Paper B conflict | none: D.3a on Ada card 7, G.5 on TASL-2, C(b) stopped; no Paper B job on deepthought2 |
| Seal | 506 files; `sha256sum -c SHA256SUMS.txt` **exit 0, 506/506 OK** |

**Required hashes:** note `ea4a6456…`; review `fae1e6d9…` (`Code-Commit: c388646f…`, `Verdict: ACCEPTED`);
plan `3638543c…` (byte-identical to the a01 sealed plan); runtime `fdf2fbf3…` (rebuilt byte-identical);
summary `3fe8cb4f96c2e4541856de2a75fff8fd93dd1d009cfc963a1d285b7aa780585d`; `run.log` `21ae96c4…`;
`SEAL_STATUS.json` `f704b982…`; seal manifest `SHA256SUMS.txt` `1c7aa982…`.

**Summary (signed `sigma_d` units).** Stakes floor met (`kept increment >= 0.5` or `regret >= 0.1`):
`digits_mlp` `append_only_summary` **true** (kept increment 3.5802, regret 0.1372), `digits_mlp` `none`
**true** (0.5897, 0.1372), `tabular_mlp` `append_only_summary` **true** (3.1575, 0.0175);
`tabular_mlp` `none` false (−0.1555, 0.0175); the two OpenML controls false. First-keeps 18/18 roots on
every node/mode; terminal medians: digits +0.01379/+0.01448, tabular −0.00110/+0.00072, credit 0.0/0.0,
ionosphere −0.00433/0.0. Full eight-row table is in the record §8.1.

**Independent review scope:** note/review/PLAN row and executable ancestry verify; seal 506/506 and all
four seal hashes match; independent parse of 496 journals gives 4,960 rows / 4,960 success / 0 failures /
0 invalid and reproduces the eight summary rows exactly; fresh attempt (`20261130T1200Z-a02`), `a01` scene
untouched, `…1145Z-a02` empty and preserved; 63 distinct CPUs, reserve 47, four thread caps enforced;
`git diff 4f33f5f8 282da99a8` is only the record directory, so no repository code changed and no
test/label value was read.
**Minors (documentation only, no fix applied so the reviewed tip stays exact):** F1 `captures/preflight.txt`
ends `FAIL=1` because that preflight invocation had an empty `ATTEMPT` and its path loop then flagged the
existing `/ceph` parent directories — freshness is proven instead by `dispatch_host_record.txt`
(`path_scratch/out/seal_existed=no`) and the runner's `mkdir()` gate; F2 §5's "no `dwong` Paper B process"
should read "no Paper B compute process" (the 16 `dwong` processes were unrelated idle co-tenants); F3
§8's "load 14–21" has no continuous load log (dispatch 10.66, live 15.63 captured); F4 the seal's
506-entry manifest and the repository's 13-entry record manifest share the name `SHA256SUMS.txt` (different
hashes, both listed). None changes a seal hash, count, summary number or validity.

## Standing Paper B

| Item | State at `12:26Z` |
|---|---|
| G.5 `mlgym_fmnist` `campaigns-wave2` | **sealed `NODE_EXIT=0` at `12:06:02Z`** (systemd scope rc 0) |
| G.5 `mlgym_fmnist` `audits-wave2` | **launched `12:22:16Z`**: tmux `g5-a2-mlgym-fmnist-audits2-20261130`, pane 3112052, `g5_tasl.py` 3112066, `audit_g5` 3112427, chunk-0 attempt-1, GPU `GPU-4d623e76…`; `rows.jsonl` growing; no node stop |
| G.5 next | on `NODE_EXIT=0`: `wave-checks --wave 1/2`, `seal-node`, then `mlgym_breakout_minatar`, `mlgym_houseprice`, `autoresearch_fixedtokens`, then addenda 1–4 |
| D.3a `a02` | **30/49** chunks sealed; chunk 31 `A1__openml_ionosphere__r0` still running; no STOP |
| D.3a terminal audit | not started; triggers on chunk 49 (central projection `22:46Z`), 10 h reserved on deepthought; re-check 16 workers / ≥10 free / cotenancy at trigger |
| Paper C (a) | `a02` finished (this report); `a01` STOP remains the first-attempt record |
| Paper C (b) | STOP at the worker-runtime preflight; coordinator's retry decision is **route B (reissue spec + new attempt id)** and awaits the author; then `local/20261130-19`; no compute launch until the reissued note is published and both windows are confirmed |
| P.4 label-free Ada preflight | spec merged in `local/20261130-17`; the coordinator cards it after Compute reports `a02` healthy — **`a02` is healthy**, so a card can be issued; Ada card 2 is free of Paper B need |
| v2.2 SIF pull (`compute/20261130-05` follow-up) | retry `d3b-v22-image-pull-20261130-c` ended without a SIF at `11:34Z`; tmux session gone, no `apptainer` process, cache 11 G / tmp 25 G remain, `/ceph` has 355 TB free; no error line beyond `Creating SIF file...`. Infrastructure failure; not on the blocked D.3b path (sidecar route is Ada direct). Report as an open infra item; do not treat as evidence. |

## Tests and checks

No repository code changed this round, so no `r1/tests` suite applies to the `-14` deliverable. Checks:
the note/review/PLAN binding, byte-identical `prepare` and runtime rebuild, four input digests, paper and
harness clean at launch, the host/CPU/space preflight, the seal `sha256sum -c` (506/506), the independent
journal parse and summary recomputation, and the G.5 wave-2 `NODE_EXIT=0` seal. `-15` changed only two
remote refs and the report branch.

## Decided alone

Ran `a02` with a fresh attempt id and a dispatch-time 63-CPU resample; left the empty failed `…1145Z-a02`
directories and the two failed G.5 audit launch logs in place (nothing deleted); relaunched G.5
`audits-wave2` after fetching published `main` to `51881fbda` (the guard had stopped twice on a stale
`origin/main`, no job started); kept the reviewed `a02` tip unchanged instead of fixing review minors, so
the coordinator can merge the exact reviewed commit.

## What the next round checks

- **Running:** G.5 `mlgym_fmnist audits-wave2` (TASL-2, tmux `g5-a2-mlgym-fmnist-audits2-20261130`);
  D.3a chunk 31 on Ada card 7.
- **Merge:** `compute-20261130-14-paperc-a02` @ `282da99a8` with review @ `ff319128` (ACCEPTED WITH MINORS);
  `compute-20261130-13` and `-10` reviews are already merged.
- **G.5:** on `NODE_EXIT=0` run `wave-checks --wave 2` and `seal-node`, then the remaining nodes.
- **D.3a:** watch chunk 31 → 49; launch the terminal audit only when chunk 49 seals, after re-checking the
  CPU reserve and co-tenancy.
- **C(b):** waits on the author's approval of the reissue, then `local/20261130-19` and a new signed spec;
  do not overlap the D.3a audit window on deepthought.
- **P.4:** card the label-free Ada preflight now that `a02` is healthy; lease one Ada card first.
- **v2.2 SIF:** open infrastructure item; a later retry should capture the apptainer exit code in a wrapper.
- **Idle:** deepthought CPU (a02 finished); Ada cards 2/5/6; TASL-7 is the G.5 proposer.

## Load trace and the empty `20261130T1145Z-a02` directory (coordinator 13:55)

There is no continuous load logger; the run captured these host samples (all `uptime` on deepthought2,
`nproc` 128): dispatch `12:00:30Z` **10.66**; `12:01:28Z` **15.63**; `12:02:06Z` **20.81**;
`12:07:03Z` **20.49**; `12:13:09Z` **18.93**; after the run finished the coordinator read **~8**. The
run's own contribution is 16 single-thread workers (`ps` sum ≈ 953 % at one sample, i.e. ≈ 9.5 CPUs
busy between short `train.py` waits); the rest of the load is unrelated co-tenants. Nothing approached
the 64-CPU stop, and no Paper B job claimed the set. The missing continuous trace is review minor F3;
the record's §8 wording should be read with these samples, not as a logged range.

The empty `/ceph/dwong/paperc_measure_a/20261130T1145Z-a02` and
`/ceph/srv/dwong/paperb/paperc_measure_a/20261130T1145Z-a02` directories are from the interrupted
11:41Z pre-tmux launch of the previous round: its driver set `SCR` but expanded `SCRATCH`, so bash
exited on the unbound variable before creating a session, process, scratch tree or output. They were
left in place (nothing is deleted) and were **not** reused; `a02` ran with fresh paths
`20261130T1200Z-a02`. The `a01` scene at `20261130T0925Z-a01` was not touched and its seal still
verifies.
