# Compute round 20261130-11 — G.5 `mlgym_cifar10` sealed, `mlgym_fmnist` `campaigns-wave1` launched; D.3a a02 22/49 (10.34 %, 12.685 GPU-h)

**Tasks:** the standing G.5 main run `compute/20261128-24` / `compute/20261126-06` (next node in the
signed sequence), the standing D.3a monitoring `compute/20261129-22`, the rows-(g) acknowledgement
`compute/20261126-03`, and the recurring pool watch `cluster/20261126-03`. `compute/20261130-01`
through `-09` are already delivered; the inherited kit-c1 card `compute/20261126-04` and the expansion
G.1b launch are already done on `main` (`166db0eb`, `cbc86fc5`), so neither was reopened.
**Base:** `origin/main` `64864e9458cea9f0c2882b80357918bfb54927ef` (published).
**Queue:** `origin/coord/coordinator` `6f6387c2c` (08:20 CET round): **no compute card after
`compute/20261130-09`**; the only ready work is the standing G.5 sequence and D.3a monitoring.
**Report branch:** `coord-compute-report-20261130-11`, based on `origin/coord/compute` `44f8bb6b7`.
**Result: no STOP.**

## G.5 `mlgym_cifar10` — node sealed; `mlgym_fmnist` `campaigns-wave1` launched

`audits-wave2` finished at **07:29:00Z** with `NODE_EXIT=0` (`systemd_run_rc=0`) and
`wave_checks_wave2.json` `stops: []`, `warnings: []`. The card's next-step order was then followed:

1. `wave-checks --node mlgym_cifar10 --wave 2` re-read the job-written checks: `stops: []`.
2. `seal-attempt` was applied to the four attempts that had no receipt yet:
   `campaigns-wave1`, `campaigns-wave2`, `audits-wave1/chunk-0`, `audits-wave2/chunk-0`.
   `seal-node --node mlgym_cifar10` then succeeded (`ended: "wave 2 checked"`, 4 attempts) at
   **07:42:23Z**. The three earlier nodes (`mlab_cifar10`, `mlab_imdb`, `mlab_ogbn_arxiv`) were already
   sealed and were not touched.
3. The next node in spec order, **`mlgym_fmnist` `campaigns-wave1`**, was launched on TASL-2 at
   **07:43:54Z** (attempt 1 started 07:43:56Z) through the reviewed wrapper
   `sweep2/t1_tasl/t1_tasl_node.sh g5 … --enable`, which pins CPUs 0–7. The first launch without the
   wrapper was refused by the runner's own affinity check; the first wrapper launch was refused by the
   stale `origin/main` check. Both refusals are recorded below; neither reached a job or a lease.

| Field | Value |
|---|---|
| Node / job | `mlgym_fmnist` / `campaigns-wave1`, attempt 1 |
| Attempt | `/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_fmnist/campaigns-wave1/attempt-1`; `attempt.json` sha256 `5bcaa33450da3645cd8b8ce71baa3e49df356b12c7d791d16df87a530f4eb89f` |
| Node log | `…/_logs/mlgym_fmnist-20261130T074354Z-2956112.node.log` (start 07:43:54Z, cpus 0–7) |
| tmux / pids | `g5-a1-mlgym-fmnist-campaigns1-20261130-c`; pane `2956110`, wrapper `2956112`, `g5_tasl.py run` `2956124`, `audit_g5` `2956484` |
| Host / card | TASL-2, CPUs 0–7, `GPU-4d623e76-7587-ee15-a633-46f60d220d94`; our job only; 1,057 MiB / 54 % when checked at 07:45Z |
| Proposer | TASL-7 `g5_tasl.py serve` `3096384`, `llama-server` `3096456`, 21,587 MiB, 0 %; `server_record.json` sha256 `8069cc5588e9e02246f98d370eb34c4fd0923a9014adcad4f6841019f13e7721` |
| Launch checks | strict `check-note` + launch binding + cpuset/lease checks passed inside the wrapper; no request or assertion was changed |
| Progress at 07:46Z | `instance_1_history` steps `s000_baseline` … `s008` present; no STOP marker |

**Required G.5 hashes.**
`mlgym_cifar10/_node/SEAL_RECEIPT.json` `dc39a28bdfec45ec53712098439c5f11303f06def731f0bda98effb23a8a0503`;
`_node/wave_checks_wave2.json` `710a98ee22ca2248f1f6fe0716966d09683a8368d83ccfc0c66004a2ef648e8e`;
attempt seals: `campaigns-wave1` `6f0d854cedcea7b832ea6e7e77ddfc04426fa18e1a244219e4e65fa15957cbae`,
`campaigns-wave2` `89e92a22840bc07641431dfc6defac40a085f8dbdd1b54688e082be0a5974852`,
`audits-wave1` `01ba320973ecd35b673b30d2859eef6ea74e3eb2536170e1971f0a80dbc1c0a1`,
`audits-wave2` `3c40164e97e3cbb6d87333ce8fd146d08a7be3ab7d8bb6c2cfc6686be879d33c`.
The seal step verified each attempt against its `SHA256SUMS` before writing a receipt; `seal-node`
re-checked that each sealed `job_record.json` equals the runs-tree copy.

### Two launch refusals (no job, no lease, no attempt state)

| Attempt key | Time (UTC) | Refusal | Disposition |
|---|---|---|---|
| `g5-a1-mlgym-fmnist-campaigns1-20261130` | 07:42:0x | `STOP: fetch published main before launch; local origin/main differs or could not be verified` (checkout `origin/main` was `ecece3030`; fetched to `64864e945`) | fetched `origin/main` in the launch checkout; no job |
| `g5-a1-mlgym-fmnist-campaigns1-20261130-b` | 07:42:5x | `STOP: CPU affinity [0…31] is not the node's declared cpus [0…7] (start it with the wrapper)` | relaunched through `t1_tasl_node.sh`; no job |

The first two keys are journalled as `submitted` with the refusal text; the live attempt is key
`…-20261130-c`. No duplicate job was submitted.

## `compute/20261129-22` — D.3a a02 monitoring (snapshot 2026-11-30T07:44:39Z, 22 chunks)

Method unchanged: the reviewed `analysis.py` (sha256
`426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f`, used read-only) over the
finalized chunk `summary.json` and per-campaign `runs.jsonl`; GPU-hours summed from
`campaigns_detail[].accounting.elapsed_ns`.

| Field | Value |
|---|---|
| Chunks / campaigns | **22 / 49** finalized, all `chunk_rc=0`; **396 / 882** campaigns |
| Charged worker runs | **7,808** |
| Charged failures | **807** = 793 `invalid_config` + 14 `runtime_error`; **10.3356 %** against the 18.53 % STOP (rev 7 §10) |
| Unadmitted runtime errors | **0**. The 14 are the pre-admitted truncated-flow-mapping `ParserError` cases repeating across arms |
| By node | `digits_mlp` 0 / 2,484; `openml_breast_w` 439 / 2,484 = 17.673 % (basis 24.44 %); `openml_climate` 298 / 2,480 = 12.016 % (basis 23.33 %); `openml_credit_approval` 70 / 360 = 19.444 % (first chunk, basis 19.72 %) |
| By arm | A0 228/1,440 (15.833 %); A0R 164/1,080 (15.185 %); A1 155/1,080 (14.352 %); A2 158/1,076 (14.684 %); LADDER 102/1,080 (9.444 %); **EGATE 0/1,080; FIXR3 0/972** (replicate `success` field checked: 2,052/2,052 records true) |
| GPU-hours | **12.6850** = 37.53 % of the 33.8 projection and 9.06 % of the 140 reporting threshold |
| Projections to 49/49 | P1 node-observed-then-basis **10.908 %**; P2 basis-all-remaining **10.942 %**; P3 pooled-observed **10.336 %**; none crosses 18.53 % |
| Current | chunk 23 `A0R__openml_credit_approval__r0` started 07:11:33Z; driver `2016823`, `llama-server` `2017115`, card `GPU-3719bd35…`; endpoint guard passed |
| deepthought audit | **idle**: load 0.40, no `d3_audit`/audit-harness process |
| HTCondor | **0 `dwong` jobs** (completed/idle/running/held all 0); one other user's job is running; no new submission this round |

Input hashes at the snapshot: `chunks.tsv`
`2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4`; `driver.log`
`084c265d7fd203f364c3daec5c06b0a585d63eedc0d6c21fe10128618c4fa44c`; snapshot
`/tmp/d3a_snapshot_23.json` `047ef76a00284512f79445d8accaadf8b8dcb3031f1177211aa9982838c92e4f`
(read-only, outside the evidence tree). Adding chunk 22 (`A0__openml_credit_approval`: 360 runs,
70 failures = 19.444 %) moved the pooled rate from 9.8953 % to 10.3356 %; this is the first
`openml_credit_approval` chunk and its observed rate is below its rev 7 basis 19.72 %. No STOP rule
fired.

## Rows (g) — acknowledgement (`compute/20261126-03`)

R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER are acknowledged. G.5 holds the TASL-2 GPU lease and
CPUs 0–7; D.3a holds Ada card 7. `nvidia-smi --query-compute-apps=pid,used_memory` showed only our
processes on those cards; no foreign process was touched, no request was widened, and no wall-clock or
calendar rule decided anything. D.3a is the signed evidence run under rev 7; the G.5 node is the
signed run under `c3_t1_labels_20261128`.

## Pool watch (`cluster/20261126-03`)

Deepthought: 40 logical CPUs, load 0.40/0.27/0.29, no audit process; the only HTCondor activity is
another user's job, not touched. TASL-2 card held by the new G.5 campaign; TASL-7 card held by our
proposer for the campaign waves. No new pool read was needed for a launch this round; `760181` remains
terminal and no duplicate preflight is queued.

## Checks and tests

No repository code changed, so no `r1/tests` suite applies. The checks are the runner's strict note,
launch-binding, cpuset and lease gates; the `SHA256SUMS` verification in each `seal-attempt`; the
`seal-node` sealed-vs-runs `job_record.json` comparison; and the read-only re-run of the reviewed D.3a
analysis script. No label, test or evaluation value was read.

## Review verdict

No new code or evidence unit was submitted for review this round: the G.5 node continuation is an
operation under the already-reviewed signed note, and the D.3a monitor card asks for a table row, not
a deliverable. The last compute review remains the **ACCEPTED** V100S preflight re-check
(`compute-20261130-02c-d3-preflight-v100s-review` @ `94df30986`, merged with its record at `64864e945`).

## Decided alone

Fetched `origin/main` in the G.5 launch checkout to clear the stale-ref refusal; retried the launch as
new attempt keys after the two preflight refusals (no job or lease in either); used the reviewed wrapper
for the cpuset; sealed the four unsealed `mlgym_cifar10` attempts and the node; reused the reviewed D.3a
analysis script verbatim and read-only; took no action on the running campaign before its `NODE_EXIT`.

## Running, idle, blocked

- **Running:** G.5 `mlgym_fmnist` `campaigns-wave1` on TASL-2 (IDs above); D.3a a02 chunk 23 on Ada
  (`2016823` / `2017115`, card `GPU-3719bd35…`); TASL-7 proposer `3096384` / `3096456`.
- **Idle:** deepthought CPU; Ada cards 2/4/5/6; TASL-2 CPUs outside 0–7.
- **Blocked / pending:** the next G.5 step is this campaign's `NODE_EXIT=0` → `campaigns-wave2` →
  `audits-wave2` → `wave-checks` → `seal-node`; then `mlgym_breakout_minatar`, `mlgym_houseprice`,
  `autoresearch_fixedtokens`. D.3a waits on its own chunks. D.3b real smoke/launch waits on the
  arms-frozen record and the §13 item 16 route decision; A3 fitting waits on the T1 train/dev release
  and stage authority; Paper C waits on the author's joint signature/route. No compute card is ready
  after `-09`.
- **No other runnable task left this round.** Next check in 30 minutes (or on the next coordinator
  round).

## Journal / submission state

One new tmux submission this round: key `g5-a1-mlgym-fmnist-campaigns1-20261130-c`, tmux
`g5-a1-mlgym-fmnist-campaigns1-20261130-c` (pane 2956110, wrapper 2956112, `g5_tasl.py run` 2956124,
`audit_g5` 2956484), attempt
`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_fmnist/campaigns-wave1/attempt-1`,
node log `…/_logs/mlgym_fmnist-20261130T074354Z-2956112.node.log`. The two refused keys
`g5-a1-mlgym-fmnist-campaigns1-20261130` and `…-b` are journalled with their refusal text and no job.
Standing IDs unchanged: `d3a-prod-ada-20261129-a02` (driver `2016823`, server `2017115`, chunk 23);
`g5-a2-mlgym-cifar10-audits2-20261130` is terminal and its node is sealed; TASL-7 `3096384` /
`3096456`.

**Next round:** G.5 `mlgym_fmnist` `NODE_EXIT` / wave boundaries; D.3a chunk 23/24 result and next;
re-read `origin/coord/coordinator` for a new compute card. Paper B jobs keep priority.
