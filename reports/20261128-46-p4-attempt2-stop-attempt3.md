# Compute — P.4 attempt 2 protocol STOP; attempt 3 launched; G.5 wave 2 running

**Result: P.4 `kev-0.8b` attempt 2 STOPped at the `sft-data` published-main guard and is sealed; attempt 3
is launched on the same card with `origin/main` fetched to `fc4a504d`. G.5 `mlab_cifar10`
`campaigns-wave2` is running. No evidence STOP.**

- Task: `compute/20261128-25` (P.4) and `compute/20261128-24` / `compute/20261126-06` (G.5).
- Supersedes the running state in report `20261128-45`; its attempt-1 record and G.5
  `audits-wave1` result stand.
- Round base `origin/main` `fc4a504d`; P.4 launch checkout `fcfd63f3`; G.5 launch checkout
  `2178bc6e`.

## P.4 attempt 2 — sealed protocol STOP at `sft-data`

Attempt 2 (tmux `p4-p1-kev08b-20261128-a2`, launcher pid `3650692`, job dir
`…/kev-0.8b/20261128T224955Z-3650692-5c1483`) passed the `uv` freeze, cloned the paper at
`0b465954`, staged the harness, table, release and the 1.8 GiB pinned weights, then stopped at
`trackp.py sft-data`:

```
STOP: trackp.py sft-data refused: STOP: ValueError: origin/main is stale or missing; fetch before evidence use
```

Cause: the clone's fetched `origin/main` was `8ca2c86c`; the coordinator published
`fc4a504d` (`23:50 CET`) while this attempt staged the weights, and the guard compares the
clone's `refs/remotes/origin/main` with a live `git ls-remote origin refs/heads/main`. The
failure is a publication race, not a data or model result. It was sealed rather than resumed:

| Item | Value |
|---|---|
| sealed path | `/ceph/srv/dwong/paperb/trackp_p4/trackp-p4-p1-20261122-a/kev-0.8b/attempt-2` |
| `SEAL_RECEIPT.json` | sha256 `891e23e782cd2afc6421efca77c8290874204e5fcbf1c8c1632245365c41bebd` |
| `stop` / `stop_class` | the `sft-data` protocol message / `protocol` |
| `identity_verified` | true (direct Ada, card `GPU-f439cca8…`, v2.2 image, finished launcher) |
| charged | 0.0605 GPU-h; card unshared before/after |

Cumulative charged for this run: attempt 1 `0.0104` + attempt 2 `0.0605` = `0.0709` GPU-h
against the 40 GPU-h figure.

## P.4 attempt 3 — launched, candidate fix is the fetched published main

Attempt 3 uses a new stage (`ada-3`, same canonical manifest `517f50e5…`), submitted
`2026-11-28T22:55:44Z` after fetching `origin/main` to `fc4a504d`, and launched
`2026-11-28T22:56:23Z` with `PATH=/home/zli538/.local/bin:…`. Stable key
`p4-p1-kev08b-20261128-a3`, launcher pid `3694013`, job dir
`/data1/zli538/paperb_p4_20261127/jobs/trackp-p4-p1-20261122-a/kev-0.8b/20261128T225623Z-3694013-7631b9`.
It passed the `uv` freeze and the paper/harness clones, and was at the card/GPU identity step when
this report was written. No STOP record yet. The `sft-data` guard is the next gate; if it fails
again for the same publication race, do not loop: report the launch race to the coordinator and
keep the sealed scene.

## G.5 `mlab_cifar10` — `campaigns-wave2` running

`audits-wave1` chunk 0 finished clean at `2026-11-28T22:09:58Z` (`NODE_EXIT=0`, `stop: null`,
`out.tar` `baf2e556…`, 230 ok / 25 divergent / 0 infrastructure; `wave_checks_wave1.json`
`stops: []`). `campaigns-wave2` (tmux `g5-w2-mlab-cifar10-20261128`, wrapper pid `1836076`,
`g5_tasl.py` pid `1836089`, engine pid `1836414`) started `2026-11-28T22:46:12Z` from
`2178bc6e`; the TASL-7 proposer is `server-1` pid `3096456`. At this report
`instance_5_history` has 21 ledger steps and `instance_6_history` 11, with no STOP or refusal.
Then `audits-wave2`, `seal-node`, `seal-run`.

## Round status

| Item | State | Next / id |
|---|---|---|
| P.4 `kev-0.8b` | **running** (attempt 3) | tmux `p4-p1-kev08b-20261128-a3`, pid 3694013 |
| P.4 other arms | blocked | sealed STOP-free `kev-0.8b` record |
| G.5 `campaigns-wave2` | **running** | tmux `g5-w2-mlab-cifar10-20261128`, pid 1836089 |
| G.5 `audits-wave2` / seal | pending | `campaigns-wave2` |
| G.5 addenda / TASL-7 chunks / P11 TASL-2 | blocked | TASL-2 CPUs 0–7 and TASL-7 card held by the wave |
| D.3 pool read `compute/20261128-03` | not due | `2026-11-29T00:16:04Z`; submit only on `Start = true` |
| D.3a production launch | blocked elsewhere | `local/20261128-21` and author P9 |

**Decided alone:** to seal attempt 2 rather than resume or change the spec; to repeat in a new stage
after fetching the newly published `main` (the documented launcher route, no signed value, pin,
image, seed or assertion changed); and to stop the P.4 loop for a coordinator report if attempt 3
hits the same publication race.

**Rows (g) acknowledged:** placement free within the rows; no request edited for a slot; no
wall-clock limit decided anything; no sealed, test or label value read; no other user's process
touched.
