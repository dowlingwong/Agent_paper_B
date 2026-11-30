# Compute round 20261130-10 — D.3a a02 21/49 (9.90 %, 12.0648 GPU-h); G.5 `audits-wave2` running, no STOP; no new card after `-09`

**Tasks:** the standing D.3a monitoring card `compute/20261129-22`; the standing G.5 main run
`compute/20261128-24` / `compute/20261126-06` (node sequence); the rows-(g) acknowledgement
`compute/20261126-03`. Queue re-read at `origin/coord/coordinator` `e9f624c71` (07:55 CET round):
**no compute card after `compute/20261130-09`**. All delivered compute cards through `-09` are on
this round's base (`64864e945` merged the V100S preflight and its review); none is reopened here.
**Base:** `origin/main` `64864e945` (published).
**Report branch:** `coord-compute-report-20261130-10`, based on `origin/coord/compute`
`cb9459d44`.
**Result: no STOP.**

## `compute/20261129-22` — D.3a a02 monitoring (snapshot 2026-11-30T07:02:30Z, 21 chunks)

Method unchanged from `compute/20261130-09`: `worker_runs` and `accounting.elapsed_ns` over each
finalized chunk's `summary.json`; `failure_category` over each campaign's `runs.jsonl`,
deduplicated within a campaign; `--max-chunk 21` on the reviewed analysis script (sha256
`426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f`, reused verbatim and
read-only; commit `bbbbac8a3`). Input hashes at the snapshot: `chunks.tsv`
`2114b8817cc5757e…`, live `driver.log` `f46bed412f9620ad…` (the driver log moves after each
chunk; the values are the snapshot's).

| Field | Value |
|---|---|
| Chunks / campaigns | **21 / 49** finalized, all `chunk_rc=0`; **378 / 882** campaigns |
| Charged worker runs | **7,448** |
| Charged failures | **737** = 724 `invalid_config` + 13 `runtime_error`; **9.8953 %** vs the 18.53 % STOP (rev 7 §10) |
| Unadmitted runtime errors | **0**. All 13 are the pre-admitted truncated-flow-mapping `ParserError` on four instance-level cases repeating across arms (`openml_breast_w__s6202-trial-012`, `openml_climate__s6217-trial-007`, `s6210-trial-020`, `s6218-trial-026`) |
| Not charged | 567 controller-skip records (`execution_status: failed`, `decision: skipped`, 0–1 s); no other failed class |
| By node | `digits_mlp` **0 / 2,484**; `openml_breast_w` **439 / 2,484 = 17.673 %** (rev 7 basis 24.44 %); `openml_climate` **298 / 2,480 = 12.016 %** (basis 23.33 %) |
| By arm | A0 158/1,080; A0R 164/1,080; A1 155/1,080; A2 158/1,076; LADDER 102/1,080; EGATE 0/1,080 and FIXR3 0/972 (replicate `success` field checked) |
| GPU-hours | **12.0648** = 35.69 % of the 33.8 projection and 8.62 % of the 140 reporting threshold |
| Projections to 49/49 | P1 node-observed-then-basis **10.947 %**; P2 basis-all-remaining 10.947 %; P3 pooled-observed 9.895 % — none crosses 18.53 % |
| Current | chunk 22 `A0__openml_credit_approval__r0` started 06:34:18Z; driver `2016823`, `llama-server` `2017115`, card `GPU-3719bd35…` (21,697 MiB, 98 %); endpoint guard passed |

Adding chunk 21 (`LADDER__openml_climate__r0`: 360 runs, 38 failures = 10.556 %) moved the pooled
rate from 9.8617 % to 9.8953 %; the rise is the node order, not a new failure class. No STOP rule
fired.

## G.5 `mlgym_cifar10` — `audits-wave2` running (snapshot 07:06Z)

| Field | Value |
|---|---|
| Attempt | `…/mlgym_cifar10/audits-wave2/chunk-0/attempt-1` (`attempt.json`: pid 2820879, start 03:55:53Z) |
| Progress | **787 / 880** audit runs recorded; last completed unit has `outcome.kind=ok`, no `divergent` field set, no `out.tar`, no `NODE_EXIT`, no STOP marker |
| Chunk binding | `chunk.json` sha256 `778e4b1fef0b940902fe542c0cd1a127631ad6bf5a2193cf2413de41a752da07` (unchanged) |
| Host / card | TASL-2, CPUs 0–7, `GPU-4d623e76-7587-ee15-a633-46f60d220d94`; 1,169 MiB, 58 % util; only our audit process on the card |
| tmux / pids | `g5-a2-mlgym-cifar10-audits2-20261130`; wrapper 2820867, run 2820879, `audit_g5` 2821199 |
| TASL-7 proposer | `g5_tasl.py serve` pid 3096384, `llama-server` pid 3096456, `GPU-ab72fb4a…` 21,587 MiB; the tmux session is gone but the processes are detached and hold the card |
| Next on `NODE_EXIT=0` | `g5_tasl.py wave-checks <spec> --node mlgym_cifar10 --wave 2`, then `seal-node --node mlgym_cifar10`, then the next node in spec order, `mlgym_fmnist` `campaigns-wave1` (one GPU lease at a time; the audit finishes first) |

No action is taken before `NODE_EXIT`. The audit is the only G.5 job on the TASL cards.

**Checks / tests:** no repository code changed, so no `r1/tests` suite applies. The snapshot's
basis was validated by re-running the same script at `--max-chunk 20`, which reproduces the
`-09` report exactly (7,088 runs / 699 failures = 9.8617 %); the script is the reviewed `-09`
file with sha256 `426d7fc0…`, used read-only. The G.5 audit was read only through its attempt,
`chunk.json` and `rows.jsonl`; no label or outcome value was read.

## deepthought, HTCondor and pool

- **deepthought audit: idle.** Load 0.28; no `d3_audit`/audit-harness process. The only running
  HTCondor job is another user's `760040` (owner `friemer`), not touched.
- **HTCondor:** `760180` and `760181` are no longer in the queue (both terminal). `760181.0` is the
  reviewed V100S PASS already merged at `64864e945` (report `20261130-09`); no D.3 host change
  follows (D.3a stays on Ada under rev 7). No new submission this round, so no `intent`/`submitted`
  record was written.

## Rows (g) — acknowledgement (`compute/20261126-03`)

R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER are acknowledged. D.3a holds its Ada card 7 and
G.5 holds the TASL-2 GPU lease with CPUs 0–7; no foreign process was touched, no request was
widened, and no wall-clock or calendar rule decided anything. D.3a is the signed evidence run under
rev 7; the V100S preflight is engineering only.

## Running, idle, blocked

- **Running elsewhere:** D.3a a02 chunk 22 on Ada (`2016823` / `2017115`, card `GPU-3719bd35…`);
  G.5 `audits-wave2` on TASL-2 (IDs above); TASL-7 proposer `3096384` / `3096456`.
- **Idle:** deepthought CPU; Ada cards 2, 4, 5 and 6 (5 MiB each; cards 0/1/3 carry other users'
  work and card 7 holds D.3a; none touched); TASL-2 CPUs outside 0–7.
- **Blocked / pending:** D.3b real smoke/launch waits on the arms-frozen record and the §13 item 16
  route decision; A3 fitting waits on the T1 train/dev release and stage authority; Paper C waits
  on the author's joint signature; the next G.5 node waits on `audits-wave2` `NODE_EXIT=0`; D.3a
  waits on its own chunks. **No compute card is ready after `-09`.**
- **No runnable task left this round.** Next check in 30 minutes (or on the next coordinator round).

## Journal / submission state

No new submission this round, so no new `intent`/`submitted` record was written. Standing IDs:
`d3a-prod-ada-20261129-a02` (driver `2016823`, server `2017115`, chunk 22);
`g5-a2-mlgym-cifar10-audits2-20261130` (pane 2820865, wrapper 2820867, run 2820879, audit 2821199);
TASL-7 `g5_tasl.py serve` 3096384 / `llama-server` 3096456.

**Decided alone:** froze the D.3a snapshot at chunk 21 while chunk 22 runs; reused the reviewed
`-09` analysis script verbatim and read-only; took no action on G.5 before `NODE_EXIT`; did not
disturb either running evidence job. **Next round:** G.5 `NODE_EXIT` → `wave-checks --wave 2` →
`seal-node` → `mlgym_fmnist` `campaigns-wave1`; D.3a chunk 22 result and next; re-read
`origin/coord/coordinator` for a new compute card. Paper B jobs keep priority.
