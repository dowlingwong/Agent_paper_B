# compute/20261219-75 add. 137 · A100 Stage 0 G5 · ladder → HTCondor limits (inactive design module)

Code: **`847790dee41cd9cec435d5b98fa1bdb7e5437b60`** on `compute-20261219-75-b4f-launch-binding`, a fast-forward from
f53db9877 with 2 new files: `r1/c3/b4f_htcondor_limits.py`, which nothing imports, and its test. Nothing is
rendered for submission: no GPU, no query, no contact, no spending.

## Mapping (one card per job)

| Layer | Clock | Value | Constraint checked |
|---|---|---|---|
| clock alignment | `t_acq = JobCurrentStartDate` (the card is held through input transfer; the job record's `RemoteWallClockTime` counts from here); `t0 = t_acq − LEAD_S` | reconstructed in the job from the job ad | — |
| 1 · in-job containment dead-man | span | kill at F; the ladder (B − A, B, settle cut, release by F) and the held-card ceiling are unchanged | fires first |
| 2 · startd `allowed_job_duration` | from execution start | `ceil(F + TAIL_S − t_acq)` | never before layer 1, even with zero transfer; ends by `hard_end` only if input transfer ≤ `hard_end − F − TAIL_S` |
| 3 · schedd `periodic_hold` | `time() − JobCurrentStartDate` | `floor(hard_end − t_acq − PERIODIC_EXPR_INTERVAL)` | after F (no pre-emption) and raised by `hard_end` despite evaluation lateness |
| no restart | — | `max_retries = 0`, `Requirements … NumJobStarts == 0`, hold on `NumJobStarts > 1`, hold if idle after a start | unchanged from 19 Dec r4 |
| queue age | `time() − QDate` while idle | campaign parameter | waiting before the claim does not move `t_acq`; it consumes only the absolute campaign deadline |
| release | — | exit + output transfer + hand-back | in-job stop + output transfer ≤ `RELEASE_S` = 60 s |
| reserve | — | `(hard_end − t_acq + interval + vacate bound) × cards` | reserved atomically before dispatch (B4F-A100-20 item 3); charge counted once = `RemoteWallClockTime × RequestGPUs` |

## Finding for the A100-Q draft

The Ada span plans have `R − T = LEAD + TAIL = 25 s` (e.g. 8h r3: T 30,579, R 30,604). Mapped to HTCondor, they
violate both outer layers:
- input transfer (274 s measured in r4) pushes layer 2 past `hard_end`;
- the 60 s hold interval puts layer 3 before F, where it would pre-empt the in-job dead-man.

The **minimum span slack on HTCondor** is `R − T = LEAD + max(interval, TAIL + X_in)`, which is **299 s** at the
measured transfer. An A100 span therefore needs its own (t0, T, R) and, through R, its own admission reserve. This is
one more reason no Ada proof or plan carries over. The TOpAS `PERIODIC_EXPR_INTERVAL` and vacate latency are
unread (G1/G4); the defaults stand until then, and a held or evicted job is a unit STOP charged to the
worst-case liability.

## Tests

`test_b4f_htcondor_limits.py` together with `test_b4f_ladder_r4.py`: **30 passed** (`t-g5.log`). Detached full b4f suite:
it started at 18:36Z on `f53db9877`. Its file list was taken before this test existed, and the new module is
imported by nothing. Its result, together with these 30, covers the final tip `847790dee`; both are reported with
the attempt-2 read.

## Stage 0 gap status after this commit

G5 is **design closed (inactive)**. G1 is with the owner. G2/G3 go to A100-Q. G4 needs G1. G6 binary listing is
proposed in-job for A100-Q. G7 and G9 remain open. G8 and G10 are closed (c97b284da). **Next:** the A100-Q draft,
with the G9 allowance stated and not assumed, on the next turn after the attempt-2 read.
