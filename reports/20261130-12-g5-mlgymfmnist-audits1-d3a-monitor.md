# Compute round 20261130-12 — G.5 `mlgym_fmnist` `campaigns-wave1` sealed, `audits-wave1` launched; D.3a 23/49 (10.80 %, 13.42 GPU-h)

**Tasks:** the standing G.5 main run `compute/20261128-24` / `compute/20261126-06` (next job in the signed
node sequence), the standing D.3a monitoring `compute/20261129-22`, the rows-(g) acknowledgement
`compute/20261126-03`, and the recurring pool watch `cluster/20261126-03`. The inherited kit-c1 card
`compute/20261126-04` and the expansion G.1b launch are already done on `main` (`166db0eb`, `cbc86fc5`), so
neither was reopened; the G.1b launch note was not needed again.
**Base:** `origin/main` `64864e9458cea9f0c2882b80357918bfb54927ef` (published). Deliverable branch base is the
same commit (`origin/coord/compute` `88ace40c8`).
**Queue:** `origin/coord/coordinator` `bdc6cfcc1` (09:20 CET round): **no compute card after
`compute/20261130-09`**; the only ready work is the standing G.5 sequence and D.3a monitoring.
**Report branch:** `coord-compute-report-20261130-12`, based on `origin/coord/compute` `88ace40c8`.
**Result: no STOP.**

## G.5 `mlgym_fmnist` — `campaigns-wave1` finished clean; `audits-wave1` launched

The campaign that report `-11` launched finished at **08:13:34Z** with `NODE_EXIT=0` and
`systemd_run_rc=0`; no STOP marker and no divergence. The attempt is sealed (`SHA256SUMS` verifies 3/3:

| Field | Value |
|---|---|
| Attempt | `/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_fmnist/campaigns-wave1/attempt-1` |
| Node log | `…/_logs/mlgym_fmnist-20261130T074354Z-2956112.node.log` (07:43:54Z → 08:13:34Z, cpus 0–7) |
| Job record | `engine_rc=0`, `stop=null`, `stop_class=null`, `wave=1`; harness `cbf7a003…`; spec sha256 `7dcc5815…` |
| Diagnostics | proposals 80, `manager_calls` 80, ran 62, kept 20, duplicate 17, inert 1, invalid 0, truncated 0, `infrastructure_final` 0; **1,779.1 GPU-s = 0.4942 GPU-h** |
| Hashes | `out.tar` `c822a37386e535a1064e94ee0b60f37abe492b7e18d194e2814e5d9f8e326840`; `job_record.json` `753de94a040270c66440934e649cd6273a3a239b1dfe91ee11e127a0013117d1`; `diagnostics.json` `7eca47707acd6bcafc4e53c5aefa1ed30a5925cd673e673d25a19174154f5c56` |

The next job in the signed spec order (`campaigns-wave1 → audits-wave1 → campaigns-wave2 → audits-wave2`;
`g5_tasl.py:JOBS` and the spec's `job_layout`) is **`audits-wave1`**. It was launched on TASL-2 through the
reviewed wrapper at **08:23:09Z**:

| Field | Value |
|---|---|
| tmux / pids | `g5-a1-mlgym-fmnist-audits1-20261130`; pane 2978478, shell 2978479, wrapper 2978481, `g5_tasl.py run` 2978492, `audit_g5` 2978816 (GPU child rotates per unit) |
| Attempt | `…/mlgym_fmnist/audits-wave1/chunk-0/attempt-1`; `attempt.json` sha256 `63ce4dad67a3e94aa1baec136928d53dda60f20a2e471df5b047d487a5015b48` |
| Chunk | `chunk.json` sha256 `4c889bf57df7af92d0c0211616f372f30983f75cd7aee480e4a7598ea2a28c60`; **58 units / 580 runs**, K 10, wave 1 |
| Plan | `plan_index.json` `f12351a45dc374d88ac810cc96201f4a92dadd01aed83dab52c8ceac2397dca6`; `plan.tar` `7a4ebf370c24decab5e4493667a448579b7eb9edebf0d7624be4463b446fb8c6` |
| Host / card | TASL-2, CPUs 0–7, `GPU-4d623e76-7587-ee15-a633-46f60d220d94`; only our audit process on the card |
| Progress at 08:25Z | **7 / 580** rows; no STOP/divergence marker; node log has the clean start and no `NODE_EXIT` yet |
| Launch checks | strict `check-note` **PASS** (`ok: true`, K 10, mode strict) on the note `c3_t1_labels_20261128` sha256 `4000c1db…` and spec sha256 `7dcc5815…`; clean base checkout `paper_g5_launch_20261128` HEAD `2178bc6e1` with `origin/main` `64864e945`; wrapper's cpuset, lease and note gates ran inside the job |

No request, assertion or server argument was changed. TASL-7's card still holds the proposer
(`g5_tasl.py serve` 3096384 / `llama-server` 3096456, 21,538 MiB); the audit is on TASL-2 only.

**Next on `NODE_EXIT=0`:** `campaigns-wave2`, then `audits-wave2`, then
`g5_tasl.py wave-checks --node mlgym_fmnist --wave 1` and `--wave 2`, then `seal-node`; then the next node
in spec order is `mlgym_breakout_minatar`. One GPU lease at a time; no action before `NODE_EXIT`.

## `compute/20261129-22` — D.3a a02 monitoring (snapshot 2026-11-30T08:24:38Z, 23 chunks)

Method unchanged: the reviewed analysis script from `compute/20261130-09` (sha256
`426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f`, reused verbatim and read-only) over
the finalized chunk `summary.json` and per-campaign `runs.jsonl`; GPU-hours summed from
`campaigns_detail[].accounting.elapsed_ns`.

| Field | Value |
|---|---|
| Chunks / campaigns | **23 / 49** finalized, all `chunk_rc=0`; **414 / 882** campaigns |
| Charged worker runs | **8,168** |
| Charged failures | **882** = 867 `invalid_config` + 15 `runtime_error`; **10.7982 %** against the 18.53 % stage STOP (rev 7 §10) |
| Unadmitted runtime errors | **0**. All 15 are the pre-admitted truncated-flow-mapping `ParserError`, repeating across arms on five instance-level cases: `openml_breast_w__s6202` b12, `openml_climate__s6217` b7, `s6210` b20, `s6218` b26, `openml_credit_approval__s6202` b11; the two credit cases were checked in their `art/trial-*/run.log` (`FAILURE_MESSAGE=ParserError: while parsing a flow mapping`) |
| By node | `digits_mlp` 0 / 2,484; `openml_breast_w` 439 / 2,484 = 17.673 % (basis 24.44 %); `openml_climate` 298 / 2,480 = 12.016 % (basis 23.33 %); `openml_credit_approval` 145 / 720 = 20.139 % (basis 19.72 %) |
| By arm | A0 228/1,440; A0R 239/1,440; A1 155/1,080; A2 158/1,076; LADDER 102/1,080; EGATE 0/1,080; FIXR3 0/972 |
| GPU-hours | **13.4219** = 39.71 % of the 33.8 projection and 9.59 % of the 140 reporting threshold |
| Projections to 49/49 | P1 node-observed-then-basis **11.007 %**; P2 basis-all-remaining **10.965 %**; P3 pooled-observed **10.798 %**; none crosses 18.53 % |
| Current | chunk 24 `A1__openml_credit_approval__r0` started 07:55:48Z; driver `2016823`, `llama-server` `2017115`, card `GPU-3719bd35…` (21,697 MiB, 98 %); endpoint guard passed |
| deepthought audit | **idle**: load 0.38, no D.3 audit process; 0 `dwong` HTCondor jobs |

Adding chunk 23 (`A0R__openml_credit_approval`: 360 runs, 75 failures = 20.833 %) moved the pooled rate from
10.3356 % to 10.7982 %; it is the first A0R `openml_credit_approval` chunk and is close to its rev 7 basis.
No STOP rule fired. Input hashes at the snapshot: `chunks.tsv` `2114b8817cc5757e…`;
`driver.log` `6a3ad996c01f5431aa58d35dc2459ccfc123cc6174c396becd744d1e860da16a`. The analysis output is
`/tmp/d3a_failure_analysis_12.json` on Ada (read-only, outside the evidence tree).

## Rows (g) — acknowledgement (`compute/20261126-03`)

R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER are acknowledged. G.5 holds the TASL-2 GPU lease and CPUs 0–7;
D.3a holds Ada card 7. `nvidia-smi --query-compute-apps` showed only our processes on those cards; no foreign
process was touched, no request was widened, and no wall-clock or calendar rule decided anything. D.3a is the
signed evidence run under rev 7; the G.5 job is the signed run under `c3_t1_labels_20261128`.

## Pool watch (`cluster/20261126-03`)

Deepthought: 40 logical CPUs, load 0.38/0.29/0.27, no audit process; 0 `dwong` HTCondor jobs, so no new
submission was needed. TASL-2's card is held by the new G.5 audit; TASL-7's card by our campaign proposer.
Ada cards 0/1/3 carry other users' work and card 7 holds D.3a; cards 2/4/5/6 are idle (5 MiB each) and were
not touched. `760181.0` remains terminal.

## Checks and tests

No repository code changed, so no `r1/tests` suite applies. The checks are the strict note check
(`check-note`: `ok`, K 10, strict), the wrapper's launch binding, cpuset and lease gates, the campaign
attempt's `sha256sum -c SHA256SUMS` (3/3 OK), the G.5 audit plan/chunk hashes, and the read-only re-run of the
reviewed D.3a analysis script. No label, test or evaluation value was read.

## Review verdict

No new code or evidence unit was submitted for review this round: the G.5 job continuation is an operation
under the already-reviewed signed note, and the D.3a monitor card asks for a table row. The last compute
review remains the **ACCEPTED** V100S preflight re-check
(`compute-20261130-02c-d3-preflight-v100s-review` @ `94df30986`, merged with its record at `64864e945`).

## Decided alone

Launched `audits-wave1` (not `campaigns-wave2`) as the next job because it is the next entry in the spec's
`JOBS`/`job_layout` order; used the reviewed wrapper and clean-base checkout; reused the reviewed D.3a
analysis script verbatim and read-only; recorded the audit as a new tmux attempt and took no action on either
running job before its `NODE_EXIT`.

## Running, idle, blocked

- **Running:** G.5 `mlgym_fmnist` `audits-wave1` on TASL-2 (IDs above, 7/580 rows at 08:25Z); D.3a a02 chunk 24
  on Ada (`2016823` / `2017115`, card `GPU-3719bd35…`); TASL-7 proposer `3096384` / `3096456`.
- **Idle:** deepthought CPU; Ada cards 2/4/5/6; TASL-2 CPUs outside 0–7.
- **Blocked / pending:** the next G.5 job is this audit's `NODE_EXIT=0` → `campaigns-wave2` →
  `audits-wave2` → `wave-checks` → `seal-node`; then `mlgym_breakout_minatar`, `mlgym_houseprice`,
  `autoresearch_fixedtokens`, then addenda 1–4. D.3a waits on its own chunks. D.3b real smoke/launch waits on
  the arms-frozen record and the §13 item 16 route decision; A3 fitting waits on the T1 train/dev release and
  stage authority; Paper C waits on the author's joint signature/route. No compute card is ready after `-09`.
- **No other runnable task left this round.** Next check in 30 minutes (or on the next coordinator round).

## Journal / submission state

One new tmux submission this round: key `g5-a1-mlgym-fmnist-audits1-20261130`, tmux
`g5-a1-mlgym-fmnist-audits1-20261130` (pane 2978478, wrapper 2978481, `g5_tasl.py run` 2978492, `audit_g5`
2978816), attempt
`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/mlgym_fmnist/audits-wave1/chunk-0/attempt-1`,
node log `_logs/mlgym_fmnist-20261130T082309Z-2978481.node.log`. Standing IDs unchanged: `d3a-prod-ada-20261129-a02`
(driver `2016823`, server `2017115`, chunk 24); TASL-7 `3096384` / `3096456`; `760181.0` terminal.

**Next round:** G.5 `mlgym_fmnist` `audits-wave1` `NODE_EXIT` / next job; D.3a chunk 24 result and next; re-read
`origin/coord/coordinator` for a new compute card. Paper B jobs keep priority.
