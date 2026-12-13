# local/20261213-90 — storage inventory before migration

for: coordinator

**Read-only inventory.** No path was moved, deleted, pruned, repaired or cleaned. The coordinator is the only migration executor. The assigned worktree and all existing WIP are preserved.

**Inventory time:** 2026-12-13 (Europe/Berlin). **Research refs:** `origin/main` `66cd5088c6a48c4cbc97874e597ecd0d9f673671`; `origin/coord/coordinator` `ff1aed97dba62b3da16c9178cb7c54dac446b9b2`; `origin/coord/local` `1ab3e1b43a261c9fa69f0da100cc4bbd304d355b`.

## Assigned checkout

`/Users/wongdowling/Documents/agent_paper_B-workers/local` is the assigned research worktree on `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57`. It has preserved November WIP and is **KEEP**: `git status --porcelain` reports **18** lines, staged count **0**, local-only commits **0**. Its recursive size is not rescanned here because it contains every `.scratch` and `.local-round` row below; the coordinator's migration scan owns the aggregate size.

## Active and must-stay paths

| Path | Size | State | Reason |
|---|---:|---|---|
| `.scratch/gate-prep-venv` | 161M | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/gate-read-fixes-20261212` | 412M | KEEP | author-designated gate-fix source or matched-suite evidence; must stay at current path |
| `.scratch/gate-read-fixes-evidence` | 4.0K | KEEP | author-designated gate-fix source or matched-suite evidence; must stay at current path |
| `.scratch/gate-read-fixes-evidence-final` | 2.2M | KEEP | author-designated gate-fix source or matched-suite evidence; must stay at current path |
| `.scratch/gate-wrapper-base-20261213` | 410M | ACTIVE | current task, matched-suite checkout, or report being written; coordinator must not touch |
| `.scratch/gate-wrapper-recovery-20261213` | 410M | ACTIVE | current task, matched-suite checkout, or report being written; coordinator must not touch |
| `.scratch/local-report-20261213-90-storage-inventory` | 17M | ACTIVE | current task, matched-suite checkout, or report being written; coordinator must not touch |

## Registered Git worktrees

| Path | Size | Branch / HEAD | Git link | Status lines | Staged | Local-only commits | State |
|---|---:|---|---|---:|---:|---:|---|
| `.scratch/d3c-b3-rebind-20261212` | absent | `refs/heads/local-20261212-d3c-b3-rebind` @ `8a1bf8ced109` | broken | ? | ? | ? | KEEP |
| `.scratch/d3c-predecl-review-20261212` | absent | `refs/heads/review-20261212-d3c-predecl-r2` @ `8a1bf8ced109` | broken | ? | ? | ? | KEEP |
| `.scratch/d3c-s2-report-20261212` | absent | `refs/heads/local-report-20261212-d3c-s2-smoke-driver` @ `ccf3b57135c4` | broken | ? | ? | ? | KEEP |
| `.scratch/d3c-s2-review-20261212` | absent | `refs/heads/review-20261212-d3c-s2-smoke-driver` @ `84b56eccf124` | broken | ? | ? | ? | KEEP |
| `.scratch/d3c-s2-smoke-driver-20261212` | absent | `refs/heads/local-20261212-d3c-s2-smoke-driver` @ `9fa56be7d4b9` | broken | ? | ? | ? | KEEP |
| `.scratch/d3c-s3-final-fixture-20261212` | absent | `refs/heads/local-20261212-d3c-s3-final-fixture` @ `982a1779bd50` | broken | ? | ? | ? | KEEP |
| `.scratch/p0-release-base-20261212` | absent | `detached` @ `33e4625f6af8` | broken | ? | ? | ? | KEEP |
| `.scratch/p0-release-path-20261212` | absent | `refs/heads/local-20261212-01-release-path-supersession` @ `8c375cea6fdb` | broken | ? | ? | ? | KEEP |
| `.scratch/p0-release-review-20261212` | absent | `refs/heads/review-20261212-01-release-path-supersession` @ `98a9cce3a1ef` | broken | ? | ? | ? | KEEP |
| `.scratch/d3c-predecl-policies-report-20261212` | 14M | `refs/heads/local-report-20261212-d3c-predecl-policies` @ `5136056d9e02` | OK | 1 | 0 | 0 | KEEP |
| `.scratch/gate-wrapper-base-20261213` | 410M | `detached` @ `cc27302671d8` | OK | 0 | 0 | 0 | ACTIVE |
| `.scratch/gate-wrapper-recovery-20261213` | 410M | `refs/heads/local-20261213-01-gate-wrapper-recovery` @ `dc1f709a4794` | OK | 10 | 0 | 0 | ACTIVE |
| `.scratch/local-report-20261213-90-storage-inventory` | 17M | `refs/heads/local-report-20261213-90-storage-inventory` @ `1ab3e1b43a26` | OK | 0 | 0 | 0 | ACTIVE |
| `.scratch/p0-report-20261212` | 15M | `refs/heads/local-report-20261212-01-release-path` @ `ccf3b57135c4` | OK | 1 | 0 | 0 | KEEP |
| `.local-round/a4-release-final-20261210` | 393M | `refs/heads/local-20261210-01-a4-release-final` @ `136976010589` | OK | 4 | 0 | 0 | KEEP |
| `.local-round/a4-review-final-20261210` | 389M | `refs/heads/review-20261210-01-a4-gate-release-path-final` @ `1060dc253d9f` | OK | 1 | 0 | 0 | KEEP |
| `.local-round/theory-diagnostics-20261210` | 392M | `refs/heads/local-20261210-04-theory-diagnostics` @ `e35fbd69b9e8` | OK | 4 | 0 | 0 | KEEP |

## All top-level Local scratch directories

| Path | Size | Registered | State | Reason |
|---|---:|---|---|---|
| `.scratch/__pycache__` | 80K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/_to_delete` | 146M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/a4-final-evidence.VuHbcw` | 3.8M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/a4-metric-evidence-20261211` | 4.5G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/a4-nan-evidence` | 1.6M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/a4-proc-base-20261211` | 8.0K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/a4-proc-evidence-20261211` | 7.9G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/a4-proc-review-20261211` | 146M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/a4-rootfix-evidence-20261211` | 1.1M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/a4-split-evidence-20261211` | 4.5G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/a4-sweep1-evidence-20261211` | 2.5M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/autoresearch_harness_d3c_20261211` | 18M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/coordinator` | 952K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-b1-b2-full-suite-20261212` | 12K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-b1-b2-review-fresh-20261212` | 622M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-b1-b2-suite-evidence` | 28K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-b1-b2-suite-evidence-final` | 16K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-b1-b2-suite-evidence-final2` | 8.0K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-b1-b2-suite-evidence-final3` | 8.0K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-b1-b2-suite-evidence-hupdate` | 28K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-b2-fresh-clone-20261212` | 482M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-b2-fresh-clone-dbad-20261212` | 482M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-b2-fresh-clone-final-20261212` | 482M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-c1-c3-reports` | 4.5M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-c4-evidence-20261211` | 6.5G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-c4-harness-base` | 12M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-c7-evidence-20261211` | 1.5G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-c7-final-evidence-20261211` | 4.4G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-c7-review-20261211` | 8.0K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-evidence-20261211` | 968K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-fixture-evidence-20261211` | 4.3G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-harness` | 18M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-harness-20261211` | 18M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-harness-c2-base` | 12M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-harness-venv` | 122M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-per-call-evidence-20261212` | 4.9M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-per-call-reviewer-rerun-20261212` | 20K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-percall-harness-20261212` | 13M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-predecl-policies-report-20261212` | 14M | yes | KEEP | uncommitted/staged changes or local-only commits; push or coordinator disposition required |
| `.scratch/d3c-predecl-policies-review-20261212` | 7.8M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-py313-venv-20261212` | 160M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-reference` | 116K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-review-inputs` | 128K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-s2-audit_readiness-cdk7at7s` | 10M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-audit_readiness-lo7exgom` | 10M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-evidence` | 81M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-s2-feature_bytes-_jydfetc` | 0B | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-feature_bytes-lmjw094p` | 0B | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-final-evidence` | 2.2M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-s2-fixture-8k5zu65_` | 9.7M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-fixture-j8_8304s` | 996K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.0zmwjr` | 54M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.7XD73n` | 53M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.7izig7` | 53M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.86fxDL` | 36M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.A27bP2` | 53M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.BaoN64` | 11M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.Ez9udW` | 54M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.F6blvK` | 53M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.JTrkTW` | 54M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.NtSKLi` | 54M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.UsVF2C` | 54M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.a0hXjp` | 54M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.jernXU` | 5.9M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.kEgXUj` | 53M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.kJ7QLb` | 35M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.lQpxIX` | 53M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.mTlA45` | 36M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.tGG5TS` | 1.3M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.wnzCrL` | 54M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.ydHUHK` | 36M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-focused.zqPMQt` | 18M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-full-tmp.2eahWZ` | 90M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-full-tmp.5qKLBI` | 163M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-full-tmp.i6JwuU` | 1.7G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-full-tmp.nhbj3L` | 2.4G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-full-tmp.r9jTA4` | 1.7G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-full-tmp.xhbSCq` | 92M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-full-tmp.y2ahS3` | 1.6G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-invalid-evidence` | 1.3M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-s2-noise_floor_import_closure-dm9ugt6n` | 572K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-noise_floor_import_closure-m5mkd5nq` | 128K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-t0_loop_identity-6v5un5ea` | 1.2M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s2-t0_loop_identity-yw0x9voy` | 0B | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-s3-evidence` | 2.4G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-s3-final-fixture-evidence-20261212` | 415M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-s3-final-fixture-evidence-r2-20261212` | 415M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-s3-review-receipt-20261212` | 415M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-s3-review-receipt-982a1779b-20261212` | 415M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-seed-evidence-20261211` | 1.4G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-seed-final-evidence-20261211` | 4.4G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-sidecar-base-20261211` | 8.0K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/d3c-sidecar-evidence-20261211` | 4.6G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-suite-venv-20261212` | 61M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-test-deps` | 191M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/d3c-test-deps-nodeps` | 58M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/final-compute-272` | 16K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/gate-fix-main-20261212` | 411M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/gate-plan-claude-review` | 20K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/gate-prep-venv` | 161M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/gate-read-fixes-20261212` | 412M | no | KEEP | author-designated gate-fix source or matched-suite evidence; must stay at current path |
| `.scratch/gate-read-fixes-evidence` | 4.0K | no | KEEP | author-designated gate-fix source or matched-suite evidence; must stay at current path |
| `.scratch/gate-read-fixes-evidence-final` | 2.2M | no | KEEP | author-designated gate-fix source or matched-suite evidence; must stay at current path |
| `.scratch/gate-read-prep-evidence` | 4.0K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/gate-read-prep-evidence-final` | 856K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/gate-wrapper-base-20261213` | 410M | yes | ACTIVE | current task, matched-suite checkout, or report being written; coordinator must not touch |
| `.scratch/gate-wrapper-recovery-20261213` | 410M | yes | ACTIVE | current task, matched-suite checkout, or report being written; coordinator must not touch |
| `.scratch/harness-0af0a49c` | 12M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/harness-100dd560` | 14M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/local-read.oSXF9h` | 14M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/local-report-20261213-90-storage-inventory` | 17M | yes | ACTIVE | current task, matched-suite checkout, or report being written; coordinator must not touch |
| `.scratch/local-report-gate-wrapper-fix-20261212` | 17M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/local-reports` | 36K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/local-round-20261212-current` | 8.0K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/local-round-read-current-20261212` | 2.1M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/local-worker-round` | 5.4M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/origin-read-20261211-a4-rootfix` | 21M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-evidence` | 4.7G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/p0-real-shape-dry-runs` | 415M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-failures.415JVC` | 20M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-failures.Cghwks` | 13M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-failures.Gyq9hk` | 3.4M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-failures.LqXKHb` | 9.1M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-failures.edWKl6` | 3.9M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-newtests.4FqxrM` | 7.5M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-newtests.P6g8Ja` | 7.6M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-newtests.RfT6hk` | 3.7M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-reviewfix.GSyS1N` | 19M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/p0-release-reviewfix.vzSd1C` | 5.7M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/p0-release-subset.6jfu2F` | 12M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-subset.6n0CNf` | 15M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-subset.WQAxmn` | 12M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-subset.oqpKnc` | 11M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-tests.1z8Gif` | 285M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-tests.7byhzH` | 285M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-tests.dPWQt7` | 281M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-tests.g0ik2c` | 179M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-tests.pHKHWc` | 236M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-release-tests.vzvv8b` | 285M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/p0-report-20261212` | 15M | yes | KEEP | uncommitted/staged changes or local-only commits; push or coordinator disposition required |
| `.scratch/p0-review-r2-dry-runs` | 415M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/p0-suite-base.DnTFYq` | 2.5G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/p0-suite-tip.LpKOYq` | 156K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/p0-suite-tip.d1olNo` | 2.7G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/paperb-local-ref-70ba7fce` | 22M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.scratch/published` | 20M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/published-main` | 624K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/queue-after-gate-c1-20261212T213905Z` | 1.0M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/queue-final-20261212T214746Z` | 296K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/queue-gate-review-fixes-20261212T215521Z` | 300K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/queue-snapshot-20261212T201107Z` | 368K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/queue-snapshot-20261212T201510Z` | 1.8M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/recent-reports` | 44K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/refs` | 8.0K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/theory-diagnostics-handoff-evidence-20261210` | 1.7M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/uv-cache` | 8.0K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/uv-python` | 51M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.scratch/worker-ref` | 976K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/a4-base-20261210` | 146M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/a4-evidence` | 842M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/a4-fix-r2-20261210` | 8.0K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/a4-release-final-20261210` | 393M | yes | KEEP | uncommitted/staged changes or local-only commits; push or coordinator disposition required |
| `.local-round/a4-review-final-20261210` | 389M | yes | KEEP | uncommitted/staged changes or local-only commits; push or coordinator disposition required |
| `.local-round/a4-suite-final-20261210` | 1.4M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/a4-suite-r3fix-20261210` | 8.0K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/c1-b1-suite-20261210` | 2.8M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/c1-chain-suite-20261210` | 8.0K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/c1-chain-suite-20261210-r2` | 1.4M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/c1-evidence-20261210` | 5.8M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/codex-d3b-launch-20261208` | 384M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/codex-d3b-official-20261208` | 4.9G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/codex-d3b-smoke-fix-20261208` | 4.4G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/codex-dispatch-20261209.gvBSI2` | 13M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/codex-round-live.FZnX2bzu` | 2.6G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/compute-267` | 11M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/compute-267-record` | 12K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/compute-268` | 44K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/compute-refresh.RxvmVF` | 5.8M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/coord-inspect.Y2Ktzd` | 1.0M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/coord-local-d43582c8b` | 76K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/coord-refresh.HvDqcR` | 1.5M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/coordinator-6528d5965` | 992K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/coordinator-f0d3bf4ad` | 1.0M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/d3-rev5-full-base.yALrD4` | 1.4G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/diag-suite-20261210` | 2.8M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/diag-suite-final-20261210` | 1.4M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/dispatch-20261210.d5Ai7GpZ` | 99M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/dispatch-current-20261208.b6RNR56a` | 8.5G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/dispatch-current.tijxVouA` | 1.0G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/dispatch-current.upEKkrp7` | 5.4G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/dispatch-local-worker.Q1Z12S` | 4.5M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/dispatch-local-worker.e2nzZe` | 4.5M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/inspect-20261212T200856Z` | 0B | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/launch-review2-20261208.lLHKfFMw` | 774M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/local-reconcile-28951808.1XCEegY5` | 4.1M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/local-round-20261209-ddeeb15d-report` | 4.2M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/main-inspect.S1MR8z` | 660K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/managed-local-20261209.IJE6Uy` | 4.4M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/p0-suite-20261210` | 444K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/p0-suite-20261210-r2` | 4.2M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/paperb-local-inspect.3EGEM2` | 1.5M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/paperb-round-20261206.iaeoJN37` | 13G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/paperb-round.zNl1V7Tg` | 4.6M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/published-70ba7fce` | 632K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/read-20261211-082737` | 8.0K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/read-fa732e9f86cc` | 5.9M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/reconcile-20261209-codex.3J151I9Y` | 63M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/reconcile-20261209-codex.4vGz93dF` | 4.4M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/reconcile-20261209-codex.eHXaDg0H` | 216K | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/reconcile-20261209.flj8yHN5` | 4.6M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/report-20261208-d3b-smoke-pass.c6dtH8jf` | 4.0M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/reports-inspect.LlOhQP` | 4.4M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/review-20261208-a5-followup` | 380M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/review-audit-20261208.RbtFOu0e` | 6.0G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/review-test-release-38cb0232b` | 16K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/round-20261208-a5-regression-old` | 382M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/stage-admission-20261209.ByAnIH` | 2.8G | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/theory-diagnostics-20261210` | 392M | yes | KEEP | uncommitted/staged changes or local-only commits; push or coordinator disposition required |
| `.local-round/worker-20261209-current.0A7ieerW` | 4.6M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-20261209-queue.pcGMS23u` | 5.0M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/worker-20261209-reconcile.CghL9C` | 4.5M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-20261209-round.gZroC0` | 4.5M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-20261209.I3mifM` | 67M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-20261209.LDgtCw` | 4.7M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-codex-20261209.VMs92RZF` | 4.3M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-codex-live.eJyfJOK5` | 4.6M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-codex-queue-20261209.924rJY` | 4.4M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/worker-current-20261208.PwBmgTiM` | 103M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-current-20261209.bUX9Tq` | 4.5M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-current-round.pY5u1x1G` | 63M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-dispatch-20261209.M32bHj0F` | 59M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-fetch.1JODPibh` | 64M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-managed-20261209.pkLBlS` | 10M | no | DONE | temporary or reproducible scratch directory; no active writer identified |
| `.local-round/worker-queue-20261209.9qpfPDs6` | 4.6M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/worker-queue-current.6gTfoVfn` | 76M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/worker-queue-refresh-20261208.sYoRbXBR` | 244K | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/worker-report-compute-118` | 4.1M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/worker-round-20261129.codex.LRdZRDaF` | 4.9G | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/worker-round-20261208.c6dtH8jf` | 791M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |
| `.local-round/worker-round-20261209.BkhmSkNX` | 5.1M | no | KEEP | historical evidence/log/report/review/environment directory; preserve through copy and hash verification |

## Preservation notes

- `ACTIVE` paths are being written or reserved for the current matched-suite work and must not be touched.
- The three author-designated gate-fix/evidence paths remain at their current paths. Every matched-suite log remains preserved.
- `KEEP` means copy, verify and retain until the coordinator records a disposition; it is not permission to delete.
- `DONE` means no active writer or unique uncommitted state was identified. The coordinator still performs copy, per-file SHA-256 verification and registered-worktree checks before any removal.
- Broken Git links are reported, not repaired. Nine registered worktree paths were already absent at this inventory snapshot while their `prunable` registrations remain; the coordinator should reconcile whether its migration already copied them. No credential file was read.
