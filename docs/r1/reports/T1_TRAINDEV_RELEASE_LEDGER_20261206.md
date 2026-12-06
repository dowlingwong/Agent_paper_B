# T1 train/dev release ledger

Task `local/20261206-10`. Published base `a951e25c430c5626786829f87417dbf76c32fe60`.
Release attempt `t1-traindev-release-20261206-neg-inf-a1` completed on TASL-2 at
`83803af7b8ffd3bf6954673251f4e695ccb39e85`. The detached session had the same ID
and pane PID `31791`. Receipt commit `e0d49ad8ca029195780b23db644922c6f65b9ca5`
was independently **ACCEPTED WITH MINORS** and published at `26fc5cca`; the addendum is
published at `6631a0b3`. [Receipt][receipt] · [Independent review][receipt-review] · [Addendum][addendum]

## Population and recorded exceptions

703 released label rows comprise 487 train and 216 dev across seven main nodes
(`mlab_cifar10`, `mlab_imdb`, `mlab_ogbn_arxiv`, `mlgym_breakout_minatar`,
`mlgym_cifar10`, `mlgym_fmnist`, `mlgym_houseprice`) and addendum 1 `mlgym_titanic`.
The 629 test rows remain held, and the release contains zero evaluation rows.
The signed S9 v2 split digest is `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`.
[Signed authority][plan] · [Roster and seal checklist][checklist]

| Excluded node | Signed rule and recorded disposition |
|---|---|
| `autoresearch_fixedtokens` (main node 8) | R1-G5-NODE8-EXCLUDED. Wave 1 recorded two criteria. STOP 3, D4 liveness 9/80 ran-of-valid below 0.25. STOP 9, six audited groups project to 18, outside [100, 200]. The node and attempts were sealed. No wave 2, rerun or label release. |
| `mlgym_metamaze` (addendum 2) | R1-G5-METAMAZE-EXCLUDED. Wave 1 attempt 1 failed the signed R1-G1B-TIMEOUT timing rule when the median on the RTX 4090 exceeded the declared basis. Sealed before audits. |
| `gc7rc_etth1` (addendum 3) | G5-DIV option A node STOP at the wave 2 checks. E5 divergence was 39/132, above 0.20. The four verified attempts and node remain sealed. The signed release roster omits this 1GC node. |
| `gc7rc_forestcover` (addendum 4) | R1-G5-FORESTCOVER-EXCLUDED. Wave 1 attempt 1 failed the signed R1-G1B-TIMEOUT rule when the median exceeded the declared basis. Sealed before audits. The 1GC disposition is an excluded row. |

R1-G5-NODE8-EXCLUDED also records the prematurely printed value for one node-8 audit (label seed 7001,
about 02:35Z on 2 December). Compute, Local and Writer saw it before redaction. Its value enters no label table.
The deviations table should carry the exposure and both STOP criteria. The addendum's five STOPs are the five
criteria across these four excluded nodes. [Signed authority][plan] · [Roster and seal checklist][checklist]

R1-G5-S13-DISPOSITION option A admits the 28 recorded TASL-2 attempts, including houseprice wave 2,
with a disclosed omission of `cpus-0-3.lock` and `cpus-4-7.lock`. The attempts held `gpu0.lock`.
The audit found no overlap with project G.5 attempts and could not establish other users' CPU activity.
Subsequent TASL-2 G.5 jobs used all three leases, with operator holders for main-note jobs and code-held
leases for addenda, recording holder PIDs. Carry the departure into the manuscript deviations table.
[S13 audit][s13] · [Signed authority][plan]

## Attempts and provenance

| Attempt | Disposition |
|---|---|
| `compute/20261204-03` · `3b6abfb0` | STOP at the first node-spec check. The code compared a raw Git blob hash to a canonical YAML digest. It decoded, returned and released no sealed outcome. The reviewed canonical comparison restored 8/8 release-node matches. [4 Dec STOP][stop04] |
| `compute/20261205-04` · `ab10e2dc` | a1 passed Block 1 and metadata preflight, then exited 1 at `mkdir` because `T1_RELEASE_WORK` was unset. No assembly ran and the reader logs did not grow. a2 was the first evidence attempt. It passed the corrected executable-diff and canonical checks, then stopped at S8 `refuse` after six signed train/dev reader entries for `mlab_cifar10`. No outcome was tabled, returned, printed or published, and no test-stage purpose was opened. [5 Dec STOP][stop05] |
| `compute/20261206-07` · `83803af7` | Metadata preflight PASS. Production `DRIVER_EXIT=0`, non-empty `summary.json` and empty `receipt.stderr`. The sanitized reader-log addendum accounts for 86 main and 18 Titanic appends, split equally between assembly and integrity. [Receipt][receipt] · [Addendum][addendum] |

The author chose R1-T1-DIVERGENT-READING-B after seeing divergence counts (61/1,680 main-node proposals
across five nodes). R1-G5-S8-READINGS-AMENDMENT binds the separately signed amendment at
`6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8`.
The amended reading keeps the audit label row for an executed, never-kept campaign-divergent proposal and
tables its logged Δ̂ as the JSON string `"-Infinity"`. Missing numeric features use JSON `null`.
R1-G5-P11-C15-NEG-INF binds synthetic re-coverage (`ecdbd94d…` spec, `9566935e…` code manifest),
independently accepted with minors at `91523c947…`. The synthetic result and the missing historical
`synthetic-lane.log` are both recorded by the coverage review. No signed note, spec or seal was rewritten.
[Signed amendment][amendment] · [C15 coverage review][c15]

The public summary gives aggregate bindings. The positive `neg_inf` evidence chain in receipt-review m4
is the exact `check.py receipt` requirement on `build["readings"]`, the empty `receipt.stderr` and private
`build.json` SHA-256 `9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4`.
[Reviewed driver][driver] · [Independent review][receipt-review]

Compute supplies the private `g5/traindev/RECEIPT.json` from the TASL-2 attempt's `work/release/` root
directly to an authorized consumer. Before use, that consumer verifies SHA-256
`aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` and runs the stage's receipt and
partition checks on the exactly bound table and release root. Keep the receipt and label blocks on the
authorized data route. Test labels and evaluation values require their separate signed release stage.
[Receipt bindings][receipt] · [Paper B readiness][next]

[plan]: ../PLAN.md#10-open-decisions
[receipt]: t1_traindev_neg_inf_20261206/REPORT.md
[receipt-review]: ../reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[addendum]: t1_traindev_neg_inf_20261206/ADDENDUM.md
[checklist]: ../proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[s13]: g5_s13_locks_20261201/RECORD.md
[stop04]: t1_traindev_release_20261204/STOP_RECORD.md
[stop05]: t1_traindev_release_rerun_20261205/STOP_RECORD.md
[amendment]: ../authorizations/T1_G5_READINGS_AMENDMENT_20261206.md
[c15]: ../reviews/G5_P11_C15_NEG_INF_COVERAGE_REVIEW_20261206.md
[driver]: ../proposals/t1_traindev_neg_inf_production_20261206/README.md
[next]: ../proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
