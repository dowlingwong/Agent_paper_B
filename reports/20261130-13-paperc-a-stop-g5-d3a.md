# Compute round 20261130-13 — Paper C (a) **STOP** (three `digits_mlp` seed replays hit the 600 s budget); G.5 `mlgym_fmnist` `audits-wave1` and D.3a a02 continue

**Tasks:** `compute/20261130-10` (Paper C measurement (a) launch — new signed card), the standing
G.5 main run `compute/20261128-24` / `compute/20261126-06` (node sequence), the standing D.3a
monitoring `compute/20261129-22`, the rows-(g) acknowledgement `compute/20261126-03`, and the
recurring pool watch `cluster/20261126-03`. `compute/20261130-01` through `-09` are already
delivered; the inherited kit-c1 card `compute/20261126-04` and the expansion G.1b launch are
already done on `main` (`166db0eb`, `cbc86fc5`), so neither was reopened.
**Base:** `origin/main` `cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47` (published).
**Queue:** `origin/coord/coordinator` `b6afa19e9` (10:20 CET: Paper C signed and published; the
only compute card after `-09` is `compute/20261130-10`).
**Report branch:** `coord-compute-report-20261130-13`, based on `origin/coord/compute`
`60483074b`.
**Result: STOP** under `compute/20261130-10`. Three `digits_mlp` seed replays of the signed
Paper C (a) plan hit the node's fixed 600 s run budget and were recorded as failed. The signed
note requires STOP for a failed replay; the scene is preserved and no re-run or relaxation was
made. G.5 and D.3a continue without a STOP.

## `compute/20261130-10` — Paper C measurement (a): **STOP** (failed replay)

**Deliverable branch:** `compute-20261130-10-paperc-a-launch` @
`4211152e1d4f782a04036f3dc36faed671a07e43` (record, commands, captures, independent review).

### Bindings reproduced on `cf4ed93b`

| Item | Value |
|---|---|
| Launch note | `docs/r1/authorizations/paperc_measure_a_20261127.md` sha256 `f812aa611e67f6e4200fbaabf1375706235dffc34501bd7b9794d9d1e09a1694`; PLAN row `R1-PAPERC-MEASURE-A-LAUNCH` contains that exact sha |
| Joint review | `docs/r1/reviews/PAPERC_MEASURE_JOINT_BINDING_REVIEW_20261130.md` sha256 `7acd61c221eb77c54e798963e2ac301bf92eeee82c680961f5fe974354606bd0`, `Code-Commit: 9f8edcc1…`, `Verdict: ACCEPTED` |
| Code pin | `9f8edcc12a313fba89b58c31ead4b6b34982ff72`, ancestor of `origin/main` |
| Plan / runtime / registry | `3638543c…` / `fdf2fbf3…` / `15ed0260…` |
| Inputs | index `812468e2…`, classification `bb6d891c…`, D28 `3d12ce05…`; all match the note |
| Sweep 1 harness | HEAD `6adf3859de66c4814fcf376eed59880fbd8eeaf7`, clean (`--untracked-files=no`) |

### Plan reproduction

From the clean `9f8edcc1` checkout with the separate `cf4ed93b` published checkout as `--paper`,
`prepare` reproduced the signed bytes exactly: **144 roots, 452 retained edges, 496 unique
node/block/configuration jobs, 4,960 seed executions, 72 ten-seed blocks
`10,900,000–10,900,719`**.

### Preflight PASS

Worker `python3` is the signed venv interpreter (3.13.15; scikit-learn 1.8.0, numpy 2.4.4, scipy
1.17.1, pandas 3.0.3; `package_list_sha256 a089bbf1…`); 40 logical CPUs with affinity width 40 and
load 1.09, so 16 workers leave 24 ≥ the required 10 free; `/tmp` 78.1 GB free / 156,352,335
inodes and `/ceph` 355.7 TB free; attempt paths absent. Paper B priority was checked: no D.3
audit or arms work on deepthought at dispatch (G.5 on the TASL pair, D.3a on Ada card 7), so the
CPU window was free.

### Launch

tmux `paperc-measure-a-20261130` on deepthought, pane 2236953, attempt
`20261130T0925Z-a01`, start `2026-11-30T09:03:29Z`; scratch
`/tmp/paperc_measure_a_20261130T0925Z-a01`, out
`/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/out`, seal
`/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01`. Journal: `intent`/`submitted` with
key `paperc-measure-a-20261130`.

### STOP evidence

Three `digits_mlp` seed replays were recorded with `success: false` and
`failure: "run_command timed out after 600s"`:

| Journal | Seed | Wall (s) | Failure |
|---|---:|---:|---|
| `digits_mlp-10900000-16381fb97f80fbd5bf65.jsonl` | 10900000 | 600.271 | `run_command timed out after 600s` |
| `digits_mlp-10900010-7ba638eec5f3a6a157df.jsonl` | 10900010 | 600.2773 | `run_command timed out after 600s` |
| `digits_mlp-10900010-a3a35a8d16eae08ffbe1.jsonl` | 10900010 | 600.3067 | `run_command timed out after 600s` |

The signed note: "A missing input, failed replay, mismatched pin, invalid seed result or
incomplete audit requires STOP and preservation of the scene." The runner calls
`audit.run_config(..., stop_on_invalid=True, stop_on_failure=True)`; `_audit_config` raises on a
failed seed, the `run` exception path writes `out/STOP.json`, and the wrapper seals the scene.
This is a failed replay, not a host loss: 600 s is the node's fixed run budget, and no
infrastructure cause (OOM, kill, reset, other user's process) was recorded.

### Scene preserved; nothing changed

Per-seed journals are in `/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/out/workers/`; scratch
`/tmp/paperc_measure_a_20261130T0925Z-a01`; out
`/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/out`; the wrapper copies plan, runtime, log,
status and `out/` (including `STOP.json` when written) to
`/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01` and writes `SHA256SUMS.txt` and
`SEAL_STATUS.json`. **No re-run, no changed worker count or timeout, no relaxed assertion, no pin
changed.** The in-flight batch may finish before the process exits (the runbook's operator procedure,
`paperC/docs/PAPERC_MEASURE_A_RUNBOOK_20261127.md` line 59, allows at most one batch to finish
after the first failure; the signed note itself does not state this allowance); the STOP is
established by the failed seed records above.

### Sizing observation

The note's sizing uses the 4,660-run B.2 receipt (22m 44s, 16 workers) and estimates ~24 min /
6.5 worker-slot hours. The observed rate on the D.3 node set is much slower: at `09:13Z`, 8 of
496 configuration jobs were complete (84 seed rows, 1,126.2 worker-seconds). Successful
`digits_mlp` seeds took 138–320 s, and the three failed seeds reached the 600 s cap. The run was
heading to hours before the STOP. This is recorded for the coordinator's sizing decision and is
not offered as a cause of the STOP.

### Review

**ACCEPTED** — independent review branch
`compute-20261130-10-paperc-a-launch-review-r2` @
`6cca459ac6f4c77cb71bb9a6c6fc9f931ce95052` (`REVIEW.md` sha256
`e83699a6b116dba9c8e65da2511c5fc1df48698d8998c3469677418c86ad70ed`). The first review was
ACCEPTED WITH MINORS (F1 medium raw-capture hash, F2–F4 low); F1–F4 are applied and the re-check
is ACCEPTED. The review covers the bindings, plan reproduction, preflight, launch command, live
remote state and the STOP treatment. One open verification item (F5): `out/STOP.json` and the
seal were still absent at `09:26:12Z` because the in-flight batch was unwinding; they are to be
verified on wrapper exit.

## G.5 `mlgym_fmnist` — `audits-wave1` running

`campaigns-wave1` was sealed in round `-12` (0.4942 GPU-h, `NODE_EXIT=0`). `audits-wave1` started
`08:23:09Z` on TASL-2 (CPUs 0–7, `GPU-4d623e76…`), attempt
`…/mlgym_fmnist/audits-wave1/chunk-0/attempt-1`, plan 58 units / 580 runs, K 10, wave 1.

| Field | Snapshot `2026-11-30T09:14:15Z` |
|---|---|
| Progress | **224 / 580** audit rows |
| STOP / divergence | none; 0 STOP markers |
| Host / card | TASL-2, only our audit process; 1,051 MiB / 55 % |
| tmux / pids | `g5-a1-mlgym-fmnist-audits1-20261130`; wrapper 2978481, `g5_tasl.py run` 2978492, `audit_g5` 2978816 |
| Proposer | TASL-7 `g5_tasl.py serve` 3096384 / `llama-server` 3096456, 21,587 MiB, idle |

No action before `NODE_EXIT`. Next: `wave-checks --node mlgym_fmnist --wave 1`, then
`campaigns-wave2`, `audits-wave2`, the `--wave 2` checks, `seal-node`, then the next node
`mlgym_breakout_minatar` in spec order.

## `compute/20261129-22` — D.3a a02 monitoring (24/49)

The reviewed `compute/20261130-09` analysis script (sha256 `426d7fc0…`, reused verbatim and
read-only) over the finalized chunk `summary.json` and per-campaign `runs.jsonl`:

| Field | Value |
|---|---|
| Chunks / campaigns | **24 / 49**, all `chunk_rc=0`; **432 / 882** campaigns |
| Charged worker runs | **8,528** |
| Charged failures | **953** = 937 `invalid_config` + 16 `runtime_error`; **11.175 %** vs the 18.53 % STOP (rev 7 §10) |
| By node | digits_mlp 0/2,484; openml_breast_w 439/2,484 (17.67 %); openml_climate 298/2,480 (12.02 %); openml_credit_approval 216/1,080 (20.00 %, 3 of 7 chunks) |
| By arm | A0 228/1,440; A0R 239/1,440; A1 226/1,440; A2 158/1,076; EGATE 0/1,080; FIXR3 0/972; LADDER 102/1,080 |
| GPU-hours | **14.0481** of the 33.8 projection and 140 threshold |
| Projections to 49/49 | P1 **10.987 %**, P2 **10.965 %**, P3 **11.175 %**; none crosses 18.53 % |
| Current | chunk 25 `A2__openml_credit_approval__r0` running since 08:33:24Z; driver 2016823, `llama-server` 2017115, card 7 `GPU-3719bd35…` 33,713 MiB / 100 %; endpoint guard passed |

No STOP rule fired. The rise from 10.80 % to 11.17 % is the `openml_credit_approval` node order
(20.0 % so far), still below the rev 7 basis 19.72 % by one chunk and below every projection
crossing.

## Paper C (b) — waits

Not started. The signed (b) note requires `paperC/seeds/registry_v1.json` sha256 `e1f57ddd…`;
`local/20261130-14` is publishing that extension. The (b) proposer route is R1 (the
Compute-managed Mac two-hop), with Paper B priority on Ada card 2. The (b) launch is independent
of the (a) STOP and stays pending its registry dependency.

## deepthought SSH and the detached run

deepthought SSH began hanging after the banner at ~09:07Z (a `timeout 40 ssh … true` returns 124;
no remote output). The Paper C tmux job is detached and unaffected; it is monitored through
`deepthought2`, which shares `/ceph`. The run's own wrapper and seal need no SSH. A retry of the
submission is **not** warranted: the process is alive and the STOP is recorded in its journals.

## HTCondor and pool

No `dwong` batch job is queued or running (`condor_q` shows only another user's 760040). The
V100S preflight 760181 is terminal (PASS, merged `64864e945`). No new batch work is dispatched
this round.

## Checks and tests

No repository code changed, so no `r1/tests` suite applies. Independent checks are the binding
and input hashes, the exact plan reproduction, the worker-runtime probe, the CPU/space preflight,
the reviewed D.3a script reused read-only, the G.5 attempt/`rows.jsonl` reads, and the failed-seed
journal records. No label, test or evaluation value was read. The Paper C run read the published
Sweep 1 results and fresh audits only; Paper B label/evaluation partitions stayed sealed.

## What happens next

1. **Paper C (a) STOP decision (coordinator/author).** Compute does not re-run or change the
   signed conditions. The coordinator decides whether to re-issue the (a) note (for example a
   different worker count or a replay rule for configs that exceed the 600 s budget) or to stop
   the measurement. The sealed scene and per-seed journals are available.
2. **Paper C (b).** Wait for the `e1f57ddd…` registry extension, then follow the signed (b) note.
3. **G.5.** On `NODE_EXIT=0` run the wave-1 checks, then `campaigns-wave2`, `audits-wave2`, the
   wave-2 checks and `seal-node`, then `mlgym_breakout_minatar`.
4. **D.3a.** Continue the `compute/20261129-22` monitor; chunk 25 and the remaining chunks.
