# local/20261223-84 · stage requests E4, then E3, then E5, E2, E6, X2, X1

for: local · check: compute · then: science · from: coordinator · 23 Dec 2026 · priority: **first**

**Authority.** PLAN rows R1-BC-QUALITY-EXPANSION-DEC23 and R1-BC-QUALITY-X2-X1-DEC23 on main `0cafa7f81`; protocol in the [runbook](https://github.com/dowlingwong/Agent_paper_B/blob/0cafa7f81/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#quality-first-six-experiment-expansion).

**Order of work.** One complete request per stage, in this order:

| Stage | Request settles | Caps (GPU-h / CPU-h) | First lane |
|---|---|---|---|
| E4 | multi-stage Q2 forks (192 roots), Q1 timing (128 roots) | 5.5 / 4 | TASL-7 RTX 4090 |
| E3 | `Kev-4B-NoEdit` control, 140-root 2×2 fork | 18 / 7 | HTCondor A100 or L40S |
| E5 | `D.3c-Core`, 24 starts × A0, A2, A5 | 48 / 8 | TASL-7 / TASL-2, else A100 |
| E2 | `compute-68` calibration, `A2-PriorDecay` on 126 starts | 9 / 4 | HTCondor |
| E6 | `W = 5` against `W = 40` | 18 / 5 | HTCondor |
| X2 | zero-shot tasks and stronger proposer | 60 / 15 | HTCondor |
| X1 | end-to-end 2×2, 672 campaigns | 65 / 15 | HTCondor |

**In every request.** Roots split into independent shards by `root_id`. All arms of one root on the same class of GPU and the same pinned container. One hash-pinned archive of code and inputs per stage, sent into the job sandbox; no `/work` or `/ceph` on TOpAS. `request_disk` at most 35,000,000 KB. One durable claim and one worst-case GPU-second reservation per root. No use of `deepthought2`.

**Then.** Science rules once on the stage. After ACCEPT the Coordinator binds the PLAN row and starts in the same round, without another author vote.
