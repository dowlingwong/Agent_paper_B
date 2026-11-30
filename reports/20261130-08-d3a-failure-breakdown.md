# Compute round 20261130-08 — D.3a a02 failure breakdown (17/49 snapshot, 10.45 %, no projection crosses 18.53 %); D.3 preflight 760180 script failure, 760181 queued; G.5 `audits-wave2` running

**Tasks:** `compute/20261130-09` (D.3a a02 charged-failure breakdown, complete), the standing
`compute/20261130-02` item 2 (D.3 single-card preflight, continued after `760180` matched), the standing
D.3a monitoring `compute/20261129-22`, and the G.5 main run `compute/20261128-24` / `compute/20261126-06`.
**Base:** `origin/main` `e42e2c2c80b5598bad71527b8b073604ff35ed10`.
**Queue:** `origin/coord/coordinator` `0cb17842a` (round 06:20 CET; no compute card after `-09`).
**Report branch:** `coord-compute-report-20261130-08`, based on `origin/coord/compute` `3e8f6cc05`.
**Result: no STOP.** The -09 breakdown is delivered and reviewed; the preflight failure is an engineering
script failure, not evidence-validity STOP; both running evidence jobs are healthy.

## `compute/20261130-09` — D.3a a02 failure breakdown (read-only)

**Deliverable branch:** `compute-20261130-09-d3a-failure-breakdown` @
`bbbbac8a3030207b46457a4c6877d03207c2cc0b` (M5 provenance note; substantive record reviewed at
`8fb774b00f6a404e9e5f24d96829094b52a09d14`, minors applied at `6232c2a83`).
**Review:** independent reviewer, **ACCEPTED WITH MINORS** on branch
`compute-20261130-09-d3a-failure-breakdown-review` @ `a291fe79cddb7bf5956e02b18eb502cc82b32f9a`
(base `40e518ee2cf00d9cc6e40bf460d72091cfb75c7a`; reviewed `6232c2a83`). Minors M1–M4 are applied
in `6232c2a83`; the re-check found only M5 (the live `driver.log` hash moved after chunk 18), which is
documented in `bbbbac8a3`. No numeric or STOP-rule error was found.

| Snapshot `2026-11-30T05:22:18Z` | Value |
|---|---|
| Finalized chunks | **17 / 49** (all `chunk_rc=0`) |
| Charged worker runs | **6,048** |
| `invalid_config` / `runtime_error` | **622 / 10** |
| Charged failures | **632** |
| Pooled rate vs **18.53 %** STOP | **10.4497 %** |
| Unadmitted runtime errors | **0**; all ten are the pre-admitted truncated-mapping `ParserError` |
| GPU-hours | 10.1031 of the 33.8 projection and the 140 reporting threshold (from the prior monitor) |

**By node (observed vs rev 7 basis):** `digits_mlp` 0/2,484 = 0.00 % (basis 0/360);
`openml_breast_w` 439/2,484 = 17.67 % (basis 88/360 = 24.44 %); `openml_climate` 193/1,080 =
17.87 % (basis 84/360 = 23.33 %). Nodes not yet started: `openml_credit_approval` 19.72 %,
`openml_ionosphere` 14.17 %, `openml_sonar` 13.06 %, `tabular_mlp` 0 %. `openml_wdbc` is the
pre-declared sensitivity node and is excluded.

**By arm:** A0 158/1,080; A0R 164/1,080; A1 155/1,080; A2 91/720; LADDER 64/720;
**EGATE 0/720 and FIXR3 0/648**. The two replicate arms are checked on their own `success` field
(1,368/1,368 true), so their zero is established, not a missing-field artefact.

**Projection to 49/49** (remaining 32 chunks; 5 remaining FIXR3 × 324 + 27 × 360 = 11,340 runs;
17,388 total):

| Projection | Remaining rate | 49/49 rate | Crosses 18.53 % |
|---|---:|---:|---|
| P1: node observed so far; basis for unseen nodes | 12.4956 % | **11.784 %** | no |
| P2: basis rate for every remaining chunk | 13.1719 % | **12.225 %** | no |
| P3: current pooled observed rate (sensitivity) | 10.4497 % | **10.450 %** | no |

Break-even: the remaining 11,340 runs would need **22.84 %** failures (2,590 integer failures) to
cross 18.53 %. No projection crosses; **this card declares no STOP**.

**Post-snapshot status (not part of the reviewed 17-chunk record):** chunk 18
(`A2__openml_climate__r0`) finalized at `05:33:06Z` with 356 charged runs and 67 failures
(18.82 %); chunk 19 (`EGATE__openml_climate__r0`) started. The live 18-chunk totals are 6,404
runs / 699 failures = 10.915 %, with P1 11.816 % / P2 12.130 % / P3 10.915 %, still below
18.53 %. The next monitor report starts from 18/49.

**Tests / checks:** no repository code outside `docs/r1/reports/` changed, so no `r1/tests` suite
applies; `python3 -m py_compile` on both scripts; `bash -n` on `commands.sh`; the independent
review re-ran `analysis.py` with `--max-chunk 17` and recomputed from raw `summary.json` +
`runs.jsonl`; `sha256sum -c` for `captures/inputs_sha256.txt` **359/359 OK** and
`captures/deliverable_sha256.txt` **11/11 OK**; no labels, test/evaluation values or outcomes read.

**Required hashes:** `analysis.py` `426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f`;
`RECORD.md` `de948205d43f7a42b19abbb45c9939ebd67b5146a4bf7dda2dd0be3cf391efe2`;
`captures/analysis.json` `cee3f2d618565a7eb044fe5b23bedb8f5dddd96cc15d206e901b0a2595ba2455`;
`captures/tables.md` `6ac304e029e9b83c145fbd86d8b672b0dd806eff24454a8b15e97ab1d8f349d6`;
`captures/inputs_sha256.txt` `a08eed8defecff46a9376d7fb2fb5a7b3da2a7d004beba1d5dbbe9d7a0f5b655`.
Authority: rev 7 `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`;
D.3a note `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a`; Sweep 2 report
`30f77a321a3127e1953f9f95052e661d4eeba64c4fd7b333455bf9ae50c41523`; threshold sheet
`dec26e8b3e1937aa9f479f67281dc28a2401b7293e89c8fbb5b4507ed84a46ed` (on `origin/coord/coordinator`
`d919f20f0`).

**Decided alone:** froze the record at the 05:22Z 17-chunk snapshot (`--max-chunk 17`) after chunk 18
finalized during the minor re-run; reported the 18-chunk live totals separately as a monitor update;
costed a remaining FIXR3 chunk at 324 and other chunks at 360; added P3 as a sensitivity; applied
M1–M4 (documentation + replicate-schema robustness) without changing any reported value.

## `compute/20261130-02` item 2 — D.3 preflight `760180` failed in the script; retry `760181` queued

**Deliverable branch:** `compute-20261130-02b-d3-preflight-retry` @
`c7611276ca36be1a331b56ed6c137c4c464dde1c` (record, fixed script, retry JDL, failed-attempt
captures; M1–M3 applied). **Review:** independent reviewer, **ACCEPTED** on branch
`compute-20261130-02b-d3-preflight-retry-review` @ `6ecfbcb79d940709d3bf7363f233a230031ad6bf`
(final-tip re-check; M1–M3 closed; M4–M6 disclosed/observations).

`760180.0` finally matched `slot1_3@c03-001-167.gridka.de` (A100 40 GB, `GPU-bd60eeb4`, driver
610.57.04), started the pinned v2.2 container, and captured `/opt/r1/VERSIONS.txt`
(`aaa1a304…0117a`) — then exited **1** at `ASSIGNED=$(grep -Ei '^AssignedGPUs *=' "$_CONDOR_JOB_AD" | …)`
because the in-container job ad has only the request fields and `grep` returned 1 under
`set -euo pipefail`. The GPU, input-hash and torch checks never ran. This is an **engineering
script failure**, not a STOP of D.3 or of the image.

Fixed `preflight.sh` (sha256 `8cfdae56…f725`) makes the parse non-fatal, prints the Condor/CUDA
environment, and accepts only the **sole** visible GPU as a fallback; it keeps every original check
(exactly one GPU, expected name/cap, input hashes, env3 torch/CUDA assertions). New V100S JDL
(sha256 `4e9947f6…2bbb`) targets `Tesla V100S-PCIE-32GB`, v2.2 image, same four inputs, with
`+PaperBKey = "d3-preflight-v100s-20261130-b"`. **`760181.0`** was submitted at `05:27:52Z` from the
deepthought schedd (flock target `c03-001-140.gridka.de`) and is **Idle** (0 willing / 7 V100S slots
would match if drained; still Idle at `05:40:41Z`); not edited or resubmitted. Next round: collect `handback/` on match, verify
`PREFLIGHT_INPUTS.sha256` and `/opt/r1/VERSIONS.txt` inside the container, report GPU/name/cap,
torch/CUDA and input hashes.

## G.5 `mlgym_cifar10` — `audits-wave2` running

tmux `g5-a2-mlgym-cifar10-audits2-20261130` (wrapper 2820867, run 2820879, `audit_g5` 2821199)
on TASL-2, attempt `…/mlgym_cifar10/audits-wave2/chunk-0/attempt-1`; **424/880** audit rows at
`05:36Z`, no `out.tar`, no `NODE_EXIT`, no STOP. Plan and chunk pins are unchanged from the
`20261130-07` report. `NODE_EXIT=0` gates `wave-checks --wave 2`, `seal-node`, then the next node
`mlgym_fmnist` `campaigns-wave1`.

## Running, idle, blocked

- **Running:** D.3a a02 chunk 19 (`EGATE__openml_climate__r0`) on Ada card 7 (driver `2016823`,
  server `2017115`); G.5 `audits-wave2` on TASL-2 (IDs above); TASL-7 proposer `llama-server`
  `3096456` for later campaign/audit phases.
- **Queued:** HTCondor `760181.0` (V100S D.3 preflight retry, Idle; key
  `d3-preflight-v100s-20261130-b`).
- **Idle:** deepthought CPU (no D.3 audit process); Ada cards 2/4/5/6; TASL-2 CPUs outside 0–7.
- **Blocked/pending:** D.3b real smoke/launch waits on the arms-frozen record and §13 item 16 route
  decision; A3 fitting waits on the T1 train/dev release and stage authority; Paper C waits on the
  author's joint signature/route; G.5 addenda/TASL-7 chunks wait on the main run; `760181` waits
  for a V100S slot.

## Journal / submission state

- Read-only -09: no submission, no intent. Standing IDs unchanged: `d3a-prod-ada-20261129-a02`
  (driver `2016823`, server `2017115`, chunk 19), `g5-a2-mlgym-cifar10-audits2-20261130`
  (pane 2820865, wrapper 2820867, run 2820879, audit 2821199), TASL-7 `3096384`/`3096456`.
- Preflight retry: intent + submitted recorded for key `d3-preflight-v100s-20261130-b`,
  `remote_id` `htcondor:760181.0; submit dir /work/dwong/gridka_route_20261130/preflight_v100s_20261130;
  schedd deepthought; flock TOpAS; target Tesla V100S-PCIE-32GB; image v2.2 49dd9900`.
- `760180` is complete (exit 1) and its scene is preserved under
  `/work/dwong/gridka_route_20261130/preflight/`; no resubmission of `760180`.

**Decided alone:** resumed the preflight after its long Idle ended; preserved `760180` and submitted a
separate fixed-script V100S attempt; did not edit or cancel `760181`; kept both running evidence jobs
untouched.

**Next round:** check `760181.0` by exact ID/key; G.5 `NODE_EXIT`/`wave-checks`; D.3a chunk
19/next; re-read `origin/coord/coordinator` for a new compute card. Paper B jobs keep priority.
