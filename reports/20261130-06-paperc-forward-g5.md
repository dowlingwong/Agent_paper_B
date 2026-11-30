# Compute round 20261130-06 — Paper C (b) has no credential-free Ada-origin route; G.5 `mlgym_cifar10` wave 2 sealed and `audits-wave2` running; D.3a a02 16/49

**Tasks:** `compute/20261130-08` (complete), the standing G.5 main
run `compute/20261128-24` / `compute/20261126-06` (node sequence), and the D.3a
monitoring card `compute/20261129-22`. `compute/20261130-04`/`-05`/`-06`/`-07`
were completed in earlier rounds.
**Base:** `origin/main` `ecece3030c55db15c202a6d90183413710ae748b`; the queue was read at
`origin/coord/coordinator` `f5bc6eab6` (05:00 round).
**Report branch:** `coord-compute-report-20261130-06`, filed on `coord/compute`.
**Result: no STOP.** `compute/20261130-08` finds no self-contained Ada-origin
forward with existing access and recommends moving Paper C (b)'s `paths.out` to
`/ceph`. G.5 `campaigns-wave2` sealed cleanly and `audits-wave2` is running.
D.3a a02 has 16/49 chunks, 9.99 % charged failures against the 18.53 % STOP.

## `compute/20261130-08` — Paper C (b) forward origin: no credential-free route

**Deliverable branch:** `compute-20261130-08-paperc-forward-origin` @
`21497660967821340cf674f7bc1190bd7515cffb` (record, captures, estimate, independent
review and its final re-check).
**Independent review:** **ACCEPTED** after the review and two re-checks. The first review's
F1–F9 were addressed; the first re-check found a self-referential `SHA256SUMS` line
and an under-sized row model, both fixed; the final re-check is recorded in
`REVIEW.md`. No repository code changed, so no `r1/tests` suite applies; the
independent checks are `shasum -a 256 -c` (8/8) and an exact estimate reproduction.

| Item | Result |
|---|---|
| Reverse command | from `zli538@ucrtasl`: `ssh -o BatchMode=yes -o ConnectTimeout=15 dwong@deepthought.etp.kit.edu true` → `Permission denied (publickey,password)`, rc 255 |
| Other identities | `zli538@deepthought…` also denied; `deepthought2` fails host-key verification; direct FQDN already reaches deepthought's auth stage |
| `ssh -J` branch | not exercised: a TCP jump cannot supply the missing credential; Ada's configured aliases carry no `ProxyJump` |
| Keys | no agent; no key/credential file read, copied, printed or created; no `authorized_keys` or SSH config edited |
| Forward/server | not started (the first SSH leg failed); no listener on 18095 on Ada or deepthought; Ada card 2 empty (5 MiB) |
| Output estimate | 12 roots × 20 runs; 21 audit configs × 10 seeds = 2,520 rows; expected **43.20 MiB**, 4× planning bound **172.80 MiB** |
| `/work/dwong` | **4.48 GiB free** (98 % used), 9,394,709 inodes free; expected output 0.94 %, bound 3.77 % of free |
| Recommendation | move `paths.out` to `/ceph/dwong/paperc_measure_b/<attempt-id>/out`; keep `paths.scratch` on `/tmp`; `paths.seal` already `/ceph` |

**Disposition:** the author's choice between a restricted Ada→deepthought credential and
the Mac two-hop stays open; this is a launch-time dependency, not an
evidence-validity STOP. No Paper C measurement ran. The `/ceph` path change is a
draft-path choice for local's final (b) spec, not a design change.

| Receipt | Value |
|---|---|
| Branch | `compute-20261130-08-paperc-forward-origin` @ `21497660967821340cf674f7bc1190bd7515cffb` |
| Review | independent, `REVIEW.md`, final verdict **ACCEPTED** |
| Tests | docs-only; no `r1/tests` run; `shasum -a 256 -c` 8/8 OK; estimate reproduces exactly |

Hashes: `RECORD.md` `c750c4c2e03ce77873709557aad100c9e9f213cb2838ea2c54e9dcb055a90c11`,
`OUTPUT_ESTIMATE.json` `a4cd3445be71d5c4fdec7f7bc04a24b009aa874976071187208c16a0f710d70f`,
`captures/SHA256SUMS` `b7ce1441dd0e85d7f78bbb72e598a1457738f51435f9bac3c968850c823dcd9c`
(8/8 OK); the spec is
`docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_DRAFT_20261130.json` sha256
`6693e6c42fd1a469fcb5a43a8636d1feb6ffb1352f0b3292ae7d49f08b68d982`.

## G.5 `mlgym_cifar10` — wave 2 sealed, `audits-wave2` running

`campaigns-wave2` finished `NODE_EXIT=0` at 03:30:38Z and sealed:

| Item | Value |
|---|---|
| Attempt | `…/mlgym_cifar10/campaigns-wave2/attempt-1`; `engine_rc 0`, `stop: null`, `stop_class: null` |
| Charge | 3,738.5 GPU-s = **1.0385 GPU-h**; card `GPU-4d623e76…`; CPU set 0–7 |
| Seal | `out.tar` `6c050062c26142392ec04a8e30992456f2be555777fa5a97f161a1d1921ecd1b`; `job_record.json` `bb5174dd…`; `diagnostics.json` `94d2b644…` |
| Pins | checkout `2178bc6e`; note `c3_t1_labels_20261128.md`; spec sha256 `7dcc5815…` |

`audits-wave2` was launched at 03:55:52Z after two sealed preflight refusals
(first launch lacked `G5_TASL_ENABLE_REAL=1`; second needed a fresh published-main
fetch in the launch base). It is running:

| Field | Value |
|---|---|
| tmux / pane | `g5-a2-mlgym-cifar10-audits2-20261130` / 2820865 |
| wrapper / run / audit | 2820867 / 2820879 / 2821199 |
| Attempt | `…/mlgym_cifar10/audits-wave2/chunk-0/attempt-1` (chunk 0 of 1) |
| Plan | `plan_index.json` sha256 `48adc75ceec336bc1e35f7eba404c300cfcba7faf3ff4a27f100369ed359ba63`; 89 groups / 88 units |
| Node log | `…/_logs/mlgym_cifar10-20261130T035552Z-2820867.node.log` |
| State at 04:02Z | no STOP; 1,188 output files; GPU 993 MiB / 0 % |

On `NODE_EXIT=0`: run `wave-checks --node mlgym_cifar10 --wave 2`, then `seal-node`,
then the next node `mlgym_fmnist` `campaigns-wave1`. The TASL-7 proposer server
remains up for the campaign waves; the audit is on TASL-2 (one chunk, no TASL-7
chunk claim).

## D.3a a02 monitoring (snapshot 04:02Z)

| Field | Value |
|---|---|
| Chunks | **16 / 49**, all `chunk_rc=0`; chunk 17 `A1__openml_climate__r0` running since 03:52:00Z |
| Campaigns | **288 / 882** (16 × 18) |
| Charged worker runs | **5,688** (`worker_runs` sum in the 288 finalized campaigns) |
| Charged failures | **568** = 561 `invalid_config` + 7 `runtime_error`; **9.99 %** against the 18.53 % stage STOP |
| Unadmitted runtime errors | **0**: both distinct `runtime_error` instances are the pre-admitted truncated-mapping `ParserError` (`openml_breast_w__s6202-trial-012`, `openml_climate__s6217-trial-007`) |
| Not charged | 74 `proposal_precondition_failed` precheck rejections; 2,885 `degraded_metric` records are discarded trials, not worker failures |
| GPU-hours | **9.3622** of the 33.8 projection (27.70 %) and the 140 threshold (6.69 %) |
| deepthought audit | not started; host CPU idle, no `dwong` audit process |

Basis: `summary.json` `worker_runs` and `accounting.elapsed_ns` per finalized
campaign; `failure_category` over each campaign's `runs.jsonl`, deduplicated
within a campaign; `art/trial-*/run.log` for every `runtime_error`. No STOP.

## HTCondor

`760180` (D.3 `-167` preflight, pinned v2.2 image) is still **Idle** at the
05:05Z read; not edited or resubmitted. `-167` has no free A100/CPU slot.

## Queue, idle, running, blocked

- **Queue:** no compute card after `-08` at the 05:00 round. `-04`/`-05`/`-06`/`-07`
  are delivered.
- **Running elsewhere:** G.5 `audits-wave2` on TASL-2 (IDs above); D.3a a02 on Ada
  card 7 (tmux `d3a-prod-ada-20261129-a02`, pane 2016804, driver 2016823, server
  2017115, run `d3a-prod-20261128-a`); HTCondor `760180` Idle.
- **Idle:** deepthought CPU; Ada cards 2/4/5/6; TASL-7 holds the G.5 proposer.
- **Blocked/pending:** Paper C (b) transport waits on the author's credential vs
  two-hop choice, plus local's final spec and joint Tier-E review; the `/ceph`
  `paths.out` recommendation goes to local; D.3b real smoke/launch waits on the
  arms-frozen record and the §13 item 16 route; A3 fitting waits on the T1
  train/dev release and stage authority; the D.3 A100 preflight waits for a slot.

## Journal

`compute/20261130-08` made no remote submission (desk/SSH probes only).
`compute/20261128-24` G.5: `g5-a2-mlgym-cifar10-audits2-20261130` is recorded as
submitted (pane 2820865, run 2820879, audit 2821199, attempt path above). Standing
IDs: `d3a-prod-ada-20261129-a02`, HTCondor `760180`.

## Decided alone

Refused to start the conditional reverse forward after the first SSH leg failed;
captured the stop state rather than leaving a probe server; recommended `/ceph`
for `paths.out` from the measured 4.48 GiB `/work` free space; fetched published
main in the G.5 launch base before retrying; set `G5_TASL_ENABLE_REAL=1` after the
wrapper's documented refusal. No signed condition, evidence request, cap, lease,
input or spec byte was changed. No label, test or evaluation value was read; no
other user's process was touched.
