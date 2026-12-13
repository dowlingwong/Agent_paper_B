# writer/20261213-90 · Storage inventory, 13 December 2026

for: coordinator

**Supersedes 84fb192a4.** Keep both linked admin stores R/.writer-round-20261206-research.mUykv2 and R/.writer-round-20261212-compute234.13Mgu0 in place. The reverse pointer check found these two dependencies after the first snapshot. Use only this revised table and TSV.

- 987 paths including nested stores and builds. **3 ACTIVE, 842 KEEP, 142 DONE**. The clean DONE snapshots total 4,634,796 KiB by individual du counts. Counts overlap across parent and child rows. Copy only whole eligible snapshots.
- Research branch `writer-20261213-90-storage-inventory` from `coord/writer` at `7fe8d8bf553a08f637e5e52f6ff75da93207b86b`. Its tip is the commit adding this report. Queue `35f07637fb820cca4a207df317047712a09f984a`. No changes to existing files or indices, no transfer or removal. Only coordinator b0c505ad executes migration after verification.
- Keep both assigned roots, all manuscript work and builds, round logs, scratch records, staged changes and linked or uncertain stores. **44 broken links** are isolated. Preserve their Git pointer files. No mass repair. R has 15 tracked edits and zero staged. Keep the staged draft in `R/.writer-round-20261212-fresh.9TJRGM/research` and every other nonzero index intact.
- [Manuscript](https://github.com/dowlingwong/paper_B_manuscript) `writer-20261213-01-icml-rewrite` at `8a8cc77b2fae944a3b9bdc700d324f1a2b188414` and research X2 `ca52f5b18f29a42774ddd70339af269a940f9733` are on origin. Previous builds passed with 7 main pages and 48 non-pass, 47 pass, 43 STOP pages total. No rebuild for this inventory. Next is writer/20261213-03 in a fresh directory under M. Keep new children of both active roots out of the migration.
- **Checks and review** — Read-only inventory, no evidence run. Coordinator verification pending. Compute 274 has all 85 intents terminal. No active Writer job, test or ledger. HTCondor 760362 belongs to Paper A. No server, credentials or protected results accessed.

## How to read the inventory

R = `~/Documents/agent_paper_B-workers/writer`, M = `~/Documents/agent_paper_B/.claude-worktrees/paper_B_manuscript`, T = `/private/tmp`. Paths cover the assigned roots, Writer scratch and report directories, nested repositories and build roots, and named Paper B Writer temporary items. Build contents and round logs inherit KEEP. Shared launcher logs and the workers' shared archive stay in place outside this inventory. No assumption of ownership of other workers' similarly named temporary paths.

The [TSV](20261213-90-storage-inventory/inventory.tsv) gives full commits. SHA-256 `c50018a7a5bacf2778d6d18e1f8a62045fb4ad36018cf5aec5095ca3f538f3d8`. The [preservation manifest](20261213-90-storage-inventory/preserved.sha256) covers the parked tracked edits, local report files, last deliveries, their preview PDFs and logs, staged draft and simulation records. SHA-256 `1df268ae58a1c562e661bca2d412ce6ceb4c00d38bcf141fe76759c2eb33ef8b`. These are custody checks, separate from the coordinator's per-file copy verification.

Registry R is the shared research worktree list. M and B are the standalone manuscript registry and the legacy manuscript registry under R. Other clones are outside those lists. Link uses git rev-parse --git-dir. Counts use git status --porcelain with optional locks off, then first-column index changes. A dash means inapplicable and ? means unknown. Sizes are du -sk before report creation. ACTIVE and KEEP parents must stay. DONE applies only to the exact listed subtree after copy, file count, checksums and Git verification. Decided alone to hold any uncertain directory.

HEAD counts compare each unique commit against fetched origin branches in the owning project. Unborn means no HEAD commit. The two harness rows (*) use their own tracking refs. All resolvable local branch tips in scratch were also checked. The exceptions below stay local.

- Two detached release simulations have **5 and 1** local commits (`c19c6c1dd`, `97ab82752`). Their simulated origin/main refs are fixtures. Verified against actual origin using read-only alternate object sources. These contain simulated approvals and must never be published. Preserve or bundle with their stores.
- The separate editorial branch `codex/paper-b-prose-pass-20261127` at `38c26aaf78f8a8cd2308627fc98b374d5864fb9f` has three local commits. Its checkout is outside Writer scope. Preserve the manuscript store and the intake copy under M. No outstanding real Writer delivery commit identified. Broken pointers cannot certify absence of local work.

## Snapshot

| Path | KiB | Registry | Link | Branch | HEAD | Status entries | Staged | Local HEAD commits | Disposition | Reason |
|---|---|---|---|---|---|---|---|---|---|---|
| M | 3390608 | M | ok | main | 5cc66c5d75a6 | 322 | 0 | 0 | ACTIVE | next task |
| R | 11481100 | R | ok | writer-20261126-03-claim-table-sheet | acf7d37be0cd | 338 | 0 | 0 | ACTIVE | assigned |
| R/.writer-round-20261213-check.OOulC8Ju | 10544 | no | ok | writer-20261213-90-storage-inventory | 7fe8d8bf553a | 0 | 0 | 0 | ACTIVE | report |
| M/.writer-20261201-01-d3a-results | 460 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| M/.writer-20261201-02-restore-row5 | 460 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| M/.writer-20261201-03-contrast-correction.EhltzYmF | 3140 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-20261201-03-contrast-correction.EhltzYmF/build | 2336 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-20261201-03-contrast-correction.EhltzYmF/source | 804 | no | ok | writer-20261201-03-d3a-contrast-correction | 5dd3eb7a54f6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-20261201-03-d3a-wording-results | 468 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| M/.writer-20261201-04-theory-proof-crosswalk | 472 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| M/.writer-20261201-d3a-mechanism-coverage | 472 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| M/.writer-20261201-g5-s13-disclosure | 476 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| M/.writer-20261202-01-build | 476 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| M/.writer-20261202-03-node8.Eg9tF0UE | 2700 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-20261202-03-node8.Eg9tF0UE/source | 848 | no | ok | writer-20261202-03-node8-disclosure | ef673f78a031 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-20261203-metamaze-disclosure.fW1lHuLv | 233396 | no | ok | writer-20261203-t1-stop-disclosures | f0b5481b7182 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-20261204-release-stop-build.QkVr2LQR | 1392 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-20261206-02-release.0pq1me | 6636 | no | ok | writer-20261206-02-t1-release-done | 32cea0b559e2 | 3 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-20261207-recheck.tm1Evg | 2844 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-20261207-recheck.tm1Evg/build | 2044 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-20261207-recheck.tm1Evg/git-store | 320 | no | store | detached | 0e910ea076c6 | — | — | 0 | KEEP | manuscript or build |
| M/.writer-20261207-recheck.tm1Evg/manuscript | 480 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-20261212-02-build.gceuHU | 1856 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-20261213-01-DI4IdNIJ | 2192 | no | ok | writer-20261213-01-icml-rewrite | 8a8cc77b2fae | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-20261213-01-build-DI4IdNIJ | 4608 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-audit-20261203.Z052wbzy | 2120 | no | ok | detached | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-audit-20261203.no3qIjji | 2316 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-audit-20261203.no3qIjji/manuscript.git | 236 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-check-20261202.JUOnq3t7 | 2172 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-check-20261202.JUOnq3t7/manuscript.git | 352 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-checkpoint-51.zG2veOPx | 780 | no | ok | detached | 5287a7a43135 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-checkpoint-53.gvLgP1pn | 2232 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-checkpoint-55.uM0jIznk | 463756 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | object source |
| M/.writer-checkpoint-56.bdmN5I | 2272 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-checkpoint-57.DOmW08N8 | 2104 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-checkpoint-57.DOmW08N8/build | 1388 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-checkpoint-57.DOmW08N8/manuscript.git | 240 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-current-manuscript.9m2MZbLe | 2452 | no | ok | writer-20261204-01-forestcover-disclosure | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-current-manuscript.VUFi41BI | 5576 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-current-manuscript.XqnrPzUq | 2308 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-current-manuscript.mnD3cQ1X | 2136 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-current-manuscript.mnD3cQ1X/build | 1364 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-current-round-20261202.GacSJEtA | 3044 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-current-round-20261202.GacSJEtA/build | 2272 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-current-round-20261202.GacSJEtA/manuscript.git | 296 | no | store | detached | bf572f459e1f | — | — | 0 | KEEP | manuscript or build |
| M/.writer-current-round-20261202.GacSJEtA/source | 476 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-fetch-20261203.yWTInGLe | 328 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-followup-20261202.vO5O9EPv | 2328 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-followup-20261202.vO5O9EPv/build | 1596 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-followup-20261202.vO5O9EPv/check | 476 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-followup-20261202.vO5O9EPv/manuscript.git | 256 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-manuscript-audit.7IVqhxo4 | 1952 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-manuscript-audit.7IVqhxo4/build | 1388 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-manuscript-audit.7IVqhxo4/manuscript.git | 92 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-manuscript-live.oy8srCb7 | 4832 | no | ok | main | unborn | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202-22.JdVMAN | 2144 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202-22.JdVMAN/manuscript.git | 236 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202-23.AzsLjhct | 2304 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202-23.AzsLjhct/build | 1388 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202-23.AzsLjhct/manuscript.git | 236 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202-26.20RQmtmX | 3396 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202-26.20RQmtmX/build | 2660 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202-26.20RQmtmX/source | 736 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202-28.BPoKRKlB | 9580 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202-31.M27NsvTe | 2168 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202-31.M27NsvTe/build | 1388 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202-31.M27NsvTe/manuscript.git | 304 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202-31.M27NsvTe/source | 476 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.3ZLU05qZ | 2132 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.3ZLU05qZ/build | 1364 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.5Ud7EWm1 | 2840 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.5Ud7EWm1/build | 2064 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.5Ud7EWm1/source | 776 | no | ok | main | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.6lM4nnVu | 2280 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.6lM4nnVu/manuscript.git | 228 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.7yrf85bw | 270684 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.7yrf85bw/build | 1500 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.7yrf85bw/manuscript.git | 280 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.80PJ5aiH | 265256 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.80PJ5aiH/manuscript | 736 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.CfIQ6Esg | 2048 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.CfIQ6Esg/manuscript.git | 228 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.PYbF3l1J | 1972 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.PYbF3l1J/build | 1972 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.TxmrkvAW | 2128 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.TxmrkvAW/builds | 1388 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.TxmrkvAW/manuscript | 740 | no | ok | main | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.WCE4XnV6 | 2156 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.WCE4XnV6/manuscript | 768 | no | ok | main | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.aAdhO410 | 2336 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.aAdhO410/build | 1620 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.aAdhO410/manuscript | 716 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.hW2cXLzR | 469000 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.hW2cXLzR/build | 2348 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.hW2cXLzR/manuscript | 772 | no | ok | detached | d9d31727e8da | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.hW2cXLzR/pdf-cache/builds-v0 | 0 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.hW2cXLzR/pdf-cache/sdists-v9 | 0 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| M/.writer-round-20261202.lUihURy2 | 3192 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.lUihURy2/manuscript.git | 280 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.mzXo5wwr | 6500 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.mzXo5wwr/build | 1388 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.mzXo5wwr/manuscript | 768 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.quBAJUNq | 3124 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.u0UhmM9z | 2276 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.u0UhmM9z/build | 1524 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261202.u0UhmM9z/manuscript.git | 280 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261202.zAT5tT4p | 2100 | no | ok | main | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-active.BliIpDjV | 2152 | no | ok | main | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-active.BliIpDjV/build-check | 1368 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261203-check.l1FVbEgR | 20292 | no | ok | detached | bf572f459e1f | 4 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.2P6nGxfp | 880 | no | ok | detached | edfb9ebb82f8 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.3CPW0frd | 2412 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.4m6Qyd32 | 752 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.5hkQnBKk | 2096 | no | ok | writer-round-20261203-forestcover-check | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.8TVJATlG | 2292 | no | ok | main | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.A3pyJW5w | 2088 | no | ok | detached | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.BCPjgQfa | 2456 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.M3KAvuRK | 3732 | no | ok | detached | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.M5KQjWQD | 2196 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.MaDTd2cd | 2136 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.diO0nwPc | 9108 | no | ok | detached | bf572f459e1f | 6 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.gL9B1EHy | 4460 | no | ok | detached | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.gLOQrU1N | 724 | no | ok | detached | edfb9ebb82f8 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.iyPgV1XH | 3440 | no | ok | detached | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.mrFETsrg | 2196 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203-manuscript.yQEdVno1 | 808 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261203.6Vej68HV | 476 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| M/.writer-round-20261204-check40.gJEWzm9s | 4988 | no | ok | detached | 5287a7a43135 | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-check43.gGk9nVxW | 2124 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204-check43.gGk9nVxW/manuscript | 2124 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-check46.7079RkCF | 732 | no | ok | detached | 5287a7a43135 | 0 | 0 | 0 | KEEP | object source |
| M/.writer-round-20261204-check47.dLbiTfs5 | 1960 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-check47.dLbiTfs5/build-round | 1368 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204-check50.6fzOQVYA | 732 | no | ok | detached | 5287a7a43135 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-checkpoint70.9DC1YR | 2156 | no | ok | detached | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-fetch.Rwfn4LTT | 740 | no | ok | verify-writer-20261204-01 | 5287a7a43135 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-fresh.bhKYJsMG | 2200 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-manuscript.AEIMEpEn | 0 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261204-manuscript.KNayZ3Yg | 3668 | no | ok | detached | 5287a7a43135 | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-manuscript.KNayZ3Yg/build-checkpoint49.EvJ1g250 | 1508 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204-manuscript.KNayZ3Yg/build-round | 1376 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204-manuscript.Y9UYXCv9 | 2148 | no | ok | detached | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-manuscript.eAEjlZ1p | 2104 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-manuscript.hy1VQq16 | 3716 | no | ok | detached | 5287a7a43135 | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-manuscript.j4UJe7 | 2620 | no | ok | detached | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-manuscript.uGmtI4vb | 356 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-manuscript.uayUzNtf | 2140 | no | ok | detached | 137095972f79 | 6 | 0 | 0 | KEEP | logs |
| M/.writer-round-20261204-manuscript.vdtWNaGK | 2232 | no | ok | writer-20261204-01-forestcover-disclosure | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204-resume-pages.0MMLnMav | 0 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261204.7rW4iYYd | 17144 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204.7rW4iYYd/build | 1388 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204.7rW4iYYd/build-checkpoint32.e6hikjtb | 2336 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204.7rW4iYYd/build-checkpoint33.1aNIDAL1 | 6428 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204.7rW4iYYd/build-forestcover-20261204.rugEwu | 2384 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204.7rW4iYYd/build-resume-20261204.jjTbwVM1 | 1480 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204.7rW4iYYd/build-writer-verify.iSgA64N8 | 2272 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261204.7rW4iYYd/manuscript | 856 | no | ok | writer-20261204-01-forestcover-disclosure | 5287a7a43135 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204.LJ7WZRO8 | 2512 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261204.O6lLfYhA | 884 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261205-c15.e2X6Y6gV | 2100 | no | ok | main | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261205-c15.e2X6Y6gV/build-round | 1368 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261205-manuscript.an6jek | 2236 | no | ok | detached | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261205-manuscript.dG4AOh | 812 | no | ok | detached | 137095972f79 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261205-manuscript.wrE6yD19 | 13120 | no | ok | detached | 137095972f79 | 10 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261205-snapshot.0zqMgG7W | 2144 | no | ok | detached | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.JooZ9O | 6104 | no | ok | detached | d5c5a2638d99 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.JooZ9O/build | 5356 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.KiEofkuD | 2216 | no | ok | writer-20261206-02-t1-release-done | 32cea0b559e2 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.MTb2Do | 2332 | no | ok | writer-20261206-14-draft-verification | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.MTb2Do/build-check | 1548 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.NK1x9q8Q | 2236 | no | ok | detached | 32cea0b559e2 | 3 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.Q25ZUt | 776 | no | ok | main | 137095972f79 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.TSaVbq | 776 | no | ok | detached | 137095972f79 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.XkXnvY | 2756 | no | ok | detached | 32cea0b559e2 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.aqSykZ | 3356 | no | ok | detached | 32cea0b559e2 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.awkaoQ | 2160 | no | ok | detached | d5c5a2638d99 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.c38mB7 | 25500 | no | ok | writer-20261206-t1-divergent-reading | 1a5cb28ca9e4 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.cfMmQi | 2324 | no | ok | detached | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.fRLI8W | 10316 | no | ok | detached | d5c5a2638d99 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.fRLI8W/build | 9072 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.hESEux | 2272 | no | ok | detached | 32cea0b559e2 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.hESEux/builds | 1384 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.hHhG2h | 7952 | no | ok | detached | d5c5a2638d99 | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.hNriQK | 2152 | no | ok | detached | 137095972f79 | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.iiaf9Z | 7744 | no | ok | detached | 137095972f79 | 5 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.n4Rogf | 3584 | no | ok | detached | d5c5a2638d99 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.nYfWvf | 2876 | no | ok | detached | 32cea0b559e2 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.nxyfvI4W | 776 | no | ok | main | 137095972f79 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.wpQZBv | 2248 | no | ok | main | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.wpQZBv/build | 1524 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.y6rbDMCE | 2144 | no | ok | detached | d5c5a2638d99 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261206-manuscript.zebMjsMH | 5888 | no | ok | writer-20261206-02-t1-release-done | 32cea0b559e2 | 6 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-198-manuscript.H4Swgp | 2148 | no | ok | main | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-252-manuscript.h4nUAf | 2200 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-282-manuscript.5giwn2 | 2252 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-282-manuscript.5giwn2/build | 1412 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261207-319-manuscript.z5cNC3 | 2144 | no | ok | main | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-377-manuscript.UFsiOo | 2232 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-build.0Rjuic | 2080 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-build.0idGZsk4 | 1416 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261207-build.1l6yai | 2436 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261207-build.1l6yai/repo | 356 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-build.1ss1VCOv | 1568 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-build.3uKeOH | 1864 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-build.4a2wyL | 1412 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-build.8RHgNz | 1588 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-build.BKVrfB | 1888 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-build.OGqLhG | 1412 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261207-build.QYXQP8 | 2032 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-build.Td8vRa | 1412 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261207-build.mmL1Nt | 1888 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-build.qiiRua | 1428 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-coord-5c900-ms.BXfNid | 2232 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-e20ffa-build.7hC7r5 | 1560 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-fetched.WumLu4 | 4708 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261207-fetched.WumLu4/metadata | 332 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-live.604EpE | 2364 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.660frm | 356 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.6PG0LeRo | 21512 | no | ok | writer-20261207-01-forecast-table | 48aff07f22e4 | 8 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.B06zmtS1 | 912 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.TEuMnN | 2284 | no | ok | detached | 0e910ea076c6 | 3 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.WuzXxB | 968 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.bw0TDY | 804 | no | ok | main | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.kZJWv1e5 | 804 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.qquzyL | 2448 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.rlHiso | 2268 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.v3lkTB | 804 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-manuscript.y2CczA | 752 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-queue.fT7Tqxjl | 2128 | no | ok | main | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-recheck.4m06eX | 1864 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-review.hy6oJXVR | 884 | no | ok | main | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261207-verified.pswNAo | 1864 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261207-verify.pxRpgE | 2828 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-103-build.dN6RD6 | 1908 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-12aa6e9b.8GHPw6 | 4064 | no | ok | main | unborn | 3 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-a13-build.0g1mfdsq | 1892 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-amendment-build.x0qQXESz | 1376 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-attempt-review.KFvZ41 | 3880 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-attempt-review.KFvZ41/manuscript.git | 180 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-audit-build.ctQaK8 | 1832 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-audit.Cgk70nTn | 804 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-author-pr-build.mJIPkc | 232020 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-author-pr-build.mJIPkc/build-review | 231540 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-build.36Gx8t | 1376 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-build.M39DBD26 | 2644 | no | ok | detached | 0e910ea076c6 | 3 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-build.UVlolq | 4048 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-build.UVlolq/git | 304 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-build.aUrjMZ | 1412 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-build.bEqUbrAJ | 4088 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-build.bEqUbrAJ/git | 304 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-check.vCLIw8 | 3744 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-close.WTbTqs | 3948 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-close.WTbTqs/git | 252 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-fetched.AS0ia2 | 3956 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-fetched.AS0ia2/manuscript.git | 252 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-fetched.OSOLwe | 816 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | object source |
| M/.writer-round-20261208-freeze-build.prRQL1 | 1944 | no | ok | detached | 0e910ea076c6 | 3 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-fresh.P0s6PZ | 5388 | no | ok | detached | 0e910ea076c6 | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-fresh.goYuSO | 4212 | no | ok | main | unborn | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-live.xFCl9x | 2176 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-live.xFCl9x/git | 288 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-local-review-build.MIp8AH | 1908 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-manuscript.CUAeLW | 7888 | no | ok | detached | 0e910ea076c6 | 5 | 0 | 0 | KEEP | object source |
| M/.writer-round-20261208-manuscript.DAIn2A | 4588 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-manuscript.ImOJvRjG | 3720 | no | ok | detached | 0e910ea076c6 | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-manuscript.OmF9PG | 2240 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-manuscript.hJwk6D | 876 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-manuscript.izUkxv | 4948 | no | ok | main | unborn | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-manuscript.zspWRE | 156 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-ms-live.w1MaUvty | 876 | no | ok | main | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-origin.xGyVmm | 332 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-origin.xGyVmm/manuscript.git | 332 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-pr-recheck.kKTeQm | 3872 | no | ok | main | unborn | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-pr-recheck.kKTeQm/pr/build | 1356 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-pr-recheck.kKTeQm/published/build | 1356 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-published-check.8qBRCl | 232032 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-published.JIrq2B | 1892 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-rebuild.xPG7d3Aw | 3812 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-rebuild.xPG7d3Aw/build | 3224 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-rebuild.xPG7d3Aw/build/round-t1-merge/build | 1356 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-receipt-build.9BcblF | 1536 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-reconcile.cR7fkk | 2160 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-reconcile.cR7fkk/build | 1416 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261208-reconcile.cR7fkk/manuscript | 744 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-staging-build.K9ZJkT | 2228 | no | ok | detached | 0e910ea076c6 | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-stop-build.vZ7fI8 | 1416 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-sync.ulglqyNI | 4500 | no | ok | main | unborn | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-t1-verify.PiN7Xe | 2244 | no | ok | detached | 32cea0b559e2 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261208-t1trial.FhQ3LO | 1852 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261208-verify.aILfxy | 3584 | no | ok | detached | 0e910ea076c6 | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-03370173-build.stv81H | 1892 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-03370173.7xvdN9 | 192 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-153-manuscript.YLg0aBiP | 6648 | no | ok | main | unborn | 4 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-154-build.I7UViM | 5624 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-154-build.I7UViM/source | 816 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-40a427e9-build.NYXv7c | 1892 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-49018889.DSlmNQ | 1864 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-5222bc73.5wscjB | 1892 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261209-8bc92516-build.rYyGTNy8 | 1892 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-96991819.EuRwST | 1988 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-96991819.EuRwST/refs | 96 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-active.PMBvFW | 96 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-attempt03-build.w6SNqe | 1996 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-attempt03-ms.BPULe1 | 120 | no | ok | main | c2a7de3456a8 | 26 | 26 | 0 | KEEP | staged |
| M/.writer-round-20261209-b1e84669-build.O0eRtBfN | 1892 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-build.KarADa | 6748 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-build.KarADa/manuscript.git | 180 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-build.SBtwzWYy | 5572 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-build.SBtwzWYy/manuscript.git | 352 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-build.SeHOUA | 1828 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-c813-build.4accED | 1864 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-chunk01-build.FCa4iS | 2012 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-chunk01-build.FCa4iS/manuscript | 120 | no | ok | main | c2a7de3456a8 | 26 | 26 | 0 | KEEP | staged |
| M/.writer-round-20261209-chunk02-build.WAkPZG | 2088 | no | ok | main | unborn | 4 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-chunk05-build.6v4cVw | 580 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-chunk06-build.XFdGWF | 6616 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-chunk08-seal.O2LOnx | 1868 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-compute-145.OXbQj6 | 5344 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-compute-145.OXbQj6/manuscript.git | 180 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-compute-146.J8EnOh | 5828 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-compute-147.QEaLh5 | 5120 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-compute-147.QEaLh5/build | 4644 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-compute-155-build.aTIpb6 | 12388 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-compute-158-build.Jxv9C5 | 1976 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-current-check.KEOvyK | 1980 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-current.2t3YI0 | 3164 | no | ok | main | unborn | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-handoff.n84zos | 13964 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-handoff.n84zos/build | 13308 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-handoff.n84zos/manuscript.git | 180 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-intake.8ZdZ03 | 2168 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-intake.vZ00Iw | 2160 | no | ok | main | unborn | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-live.lZgjr0 | 2300 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-live.lZgjr0/build | 1520 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-live.lZgjr0/manuscript | 304 | no | ok | main | 0e910ea076c6 | 26 | 26 | 0 | KEEP | staged |
| M/.writer-round-20261209-manuscript.1Jw9gs | 2288 | no | ok | main | unborn | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-manuscript.bMhG66Tb | 3448 | no | ok | main | unborn | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-manuscript.bMhG66Tb/build | 3156 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261209-manuscript.nz4ka4 | 2316 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-manuscript.vDVzY8 | 2460 | no | ok | main | unborn | 13 | 0 | 0 | KEEP | logs |
| M/.writer-round-20261209-manuscript.vDVzY8/build-final | 32 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261209-manuscript.vDVzY8/build-final-verified | 32 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261209-manuscript.vDVzY8/build-not-passed | 576 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261209-manuscript.vDVzY8/build-passed | 572 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261209-prelaunch-build.ruiwbU | 1828 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-queue-build.nYtDon | 1892 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-queue-refs.RoGfwT | 144 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-recovery-build.5HUaRc | 1892 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-refresh.woAnaX | 292 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261209-step5-accepted-build.GIOdoCM3 | 5660 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-verified-build.UeHeTWw4 | 5132 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261209-verified-build.wFMlN0II | 1892 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261210-240a34c8.UZvGky | 5468 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261210-240a34c8.UZvGky/manuscript.git | 240 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-6f1346da.4wSALM | 4108 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261210-6f1346da.4wSALM/manuscript | 4108 | no | ok | detached | 1adf1b30203a | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-8de702dd.rwqEIS | 476 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261210-a4-recheck-build.Y7iBPg | 8 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261210-a4-recheck-ms.xsCDtM | 12748 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261210-a4-recheck-ms.xsCDtM/build.yxeblr | 10584 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261210-a4-recheck-ms.xsCDtM/checkout | 2164 | no | ok | detached | 1adf1b30203a | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-a921955d.sLicS9 | 2252 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261210-a921955d.sLicS9/source | 808 | no | ok | detached | 1adf1b30203a | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-build.YyWavaKW | 2352 | no | ok | detached | 1adf1b30203a | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-build.y5CN56 | 2144 | no | ok | detached | 1adf1b30203a | 3 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-buildcheck.v3Xf7r | 6216 | no | ok | detached | 1adf1b30203a | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-fetch.RsQBzO | 7220 | no | ok | writer-20261210-03-manuscript-minors-appendix | 1adf1b30203a | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-hpo-stop-build.fuER02 | 2156 | no | ok | detached | 1adf1b30203a | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-manuscript.FuwUyrDG | 2280 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-manuscript.nF0zuv | 10652 | no | ok | writer-20261210-03-manuscript-minors-appendix | 1adf1b30203a | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-manuscript.uBbDqW | 2520 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-manuscript.wWQvOPt6 | 3512 | no | ok | detached | 1adf1b30203a | 2 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261210-reconcile.YayHEe | 7748 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261210-reconcile.YayHEe/manuscript.git | 240 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-03-build.Emd130 | 1952 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261211-03-build.Emd130/source | 580 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-041d-build.JJ0tqa | 1932 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261211-216.ZaR1DE | 7680 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261211-216.ZaR1DE/manuscript.git | 220 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-224-build.lmQsd5 | 1852 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261211-233-build.w8SgFM18 | 1852 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261211-build.23Cxfz | 28016 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261211-build.23Cxfz/git | 476 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-f0ca902a-build.hPUbDB | 1852 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261211-intake.Q9l6qK | 5220 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261211-intake.Q9l6qK/build | 4624 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261211-intake.Q9l6qK/manuscript.git | 116 | no | bare | main | c2a7de3456a8 | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-intake.Q9l6qK/published | 480 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-intake.QpfUCY | 2120 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-manuscript.S40Ds8 | 800 | no | ok | detached | 0e910ea076c6 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-merged-build.obamYJ | 1904 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261211-proc-exact.ofOYHw | 7624 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261211-proc-exact.ofOYHw/manuscript.git | 168 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-proc-published.PpduHl | 0 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261211-proc-verify.bb6QFu | 5604 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261211-recheck.QzOefW | 2020 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261211-working.zBalNH | 2180 | no | ok | writer-round-20261211-verify-published | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261212-0745-build.G9KWRl | 1860 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-8934-build.29zuRUI3 | 1360 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261212-a4-disclosure.rwmYe8W3 | 836 | no | ok | writer-20261212-01-a4-calibration-disclosure | bb64650a55f8 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261212-audit-build.iblJMPER | 1860 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-compute234-build.O7M0rr | 1852 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-compute236-build.FuFxmByV | 1852 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-compute238-build.IhHV9Y | 1852 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-compute244-build.3dYjiZ | 1364 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-compute250-build.l5z32N | 1952 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261212-compute250-build.l5z32N/manuscript.git | 92 | no | bare | main | ? | — | — | ? | KEEP | manuscript or build |
| M/.writer-round-20261212-compute251-build.RR9v7a | 1860 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-compute252-build.wTeMQX | 1860 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261212-d3c-review-build.QP6nBO | 1852 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-20261212-live.KNGZAu | 2156 | no | ok | main | unborn | 3 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-20261212-live.NjGf5rJ3 | 2152 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-20261212-live.NjGf5rJ3/manuscript.git | 296 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-20261212-merge-build.WG18rO | 1860 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-recheck-build.Bux2x3 | 1360 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-supersession-build.7MAqWT | 1860 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-round-20261212-verified-build.qUDzwa | 1860 | no | — | — | — | — | — | — | KEEP | logs |
| M/.writer-round-2ca668d8-build.YBfuHP | 2284 | no | ok | detached | 1adf1b30203a | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-2ca668d8-build.YBfuHP/build | 1412 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-45.4nAQyH0R | 788 | no | ok | writer-report-20261204-round-compute-45 | 5287a7a43135 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-audit-20261202.HziFh1NH | 2164 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-audit-20261202.HziFh1NH/source | 716 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-audit-20261202.Y6noOdQx | 2772 | no | ok | detached | 3ca2ad884591 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-audit-20261203.Icr2gxfV | 2136 | no | ok | detached | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-audit-20261203.Icr2gxfV/build-check | 1364 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-audit-20261204.Kt6hSDZ2 | 2148 | no | ok | detached | 137095972f79 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-audit-58.blSoGR | 2096 | no | ok | detached | 5287a7a43135 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-audit-58.blSoGR/builds | 1364 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-audit.RB75Ym | 2268 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-audit.RB75Ym/build | 1500 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-audit.RB75Ym/manuscript.git | 292 | no | bare | detached | edfb9ebb82f8 | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-audit.ZuU403 | 2172 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-audit.ZuU403/manuscript | 2172 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-current.yBH1Sypf | 4220 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-current.yBH1Sypf/manuscript.git | 92 | no | bare | main | unborn | — | — | 0 | KEEP | manuscript or build |
| M/.writer-round-d670cb67-build.osnbf1 | 4640 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-d670cb67-build.osnbf1/manuscript | 752 | no | ok | detached | 1adf1b30203a | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-host-check.cFOj2f0E | 10512 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-live-20261203.RcUsLf | 2768 | no | ok | detached | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-live-20261203.RcUsLf/build-round | 1996 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-live-20261204.kcpVER | 2220 | no | ok | writer-20261204-01-forestcover-disclosure | 5287a7a43135 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-live.LjmydAXf | 728 | no | ok | detached | edfb9ebb82f8 | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-live.RHJHnx8H | 5072 | no | ok | main | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-pinned.iHUzQ0 | 2188 | no | ok | detached | 0e910ea076c6 | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-pinned.iHUzQ0/build-round | 1392 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-published-20261202.R4ErZCtq | 267360 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-round-published-20261202.R4ErZCtq/build | 266644 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-verify-20261202.Uj1ItHrV | 2324 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-verify-20261202.Uj1ItHrV/build | 1560 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-round-verify-20261202.Uj1ItHrV/manuscript | 764 | no | ok | main | d9d31727e8da | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-start-20261202.yCRZ0Qq7 | 2220 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-start-20261202.yCRZ0Qq7/source | 832 | no | ok | detached | bf572f459e1f | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-sync-manuscript.xh5Vwb89 | 3776 | no | ok | detached | bf572f459e1f | 1 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-verify-20261203.HanxejcD | 1836 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-verify-20261210-b2f68106.BfA9EvMd | 1036 | no | ok | detached | 1adf1b30203a | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-verify-20261211-intake.2Dmcq1 | 3832 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-verify-20261211-intake.2Dmcq1/repo | 168 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-verify-20261211.zuy1lu | 4824 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-verify-20261211.zuy1lu/diagnostics-nonpass/build | 680 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-verify-20261211.zuy1lu/diagnostics-pass/build | 676 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-verify-20261211.zuy1lu/main-nonpass/build | 716 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-verify-20261211.zuy1lu/main-pass/build | 672 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| M/.writer-verify-20261211.zuy1lu/repository | 176 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | manuscript or build |
| M/.writer-verify-20261213.x34fJV | 1856 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| M/.writer-verify-live-20261203.pM3y8GD3 | 2108 | no | ok | detached | edfb9ebb82f8 | 1 | 0 | 0 | KEEP | manuscript or build |
| R/.claude-worktrees | 116096 | no | — | — | — | — | — | — | KEEP | linked admin store |
| R/.claude-worktrees/coord-writer-6757ab5.R5pUze | 1312 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/paper_B_manuscript | 1664 | B | ok | writer-20261130-01-manuscript-correction | 73aa88976c2d | 0 | 0 | 0 | KEEP | linked admin store |
| R/.claude-worktrees/paperb-writer-round-97c7203e1 | 1260 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/paperb-writer-round-cf4220017 | 1252 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-report-20261130-01 | 12 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.claude-worktrees/writer-report-20261130-02 | 1024 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-report-20261130.A12iWwOP | 1200 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-report-9254d93d | 876 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.claude-worktrees/writer-report-d421506b | 800 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-report-f153bf29 | 12 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.claude-worktrees/writer-round-20261130-0699cecba | 1040 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-20261130-06b572a5 | 1032 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-20261130-0d7970efa | 1104 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-20261130-49721e9de | 1212 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-20261130-5169a732 | 1012 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-20261130-518f40a36 | 1092 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-20261130-63f0e6ba | 1224 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-20261130-7cd1e3e55 | 1896 | no | ok | writer-round-20261130-7cd1e3e55 | d1519ef9e5be | 0 | 0 | 0 | DONE | clean snapshot |
| R/.claude-worktrees/writer-round-20261130-b916c7d2.fai2RRlA | 62800 | no | ok | writer-round-20261130-b916c7d2 | fe1aee5b7200 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.claude-worktrees/writer-round-20261130-bcde978bd | 1056 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-20261130-d1d0cb100.0BKCgEjV | 3404 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.claude-worktrees/writer-round-20261130-d1d0cb100.0BKCgEjV/research | 1344 | no | ok | writer-round-20261130-d1d0cb100 | de27f17ed978 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.claude-worktrees/writer-round-20261130-f5bc6eab | 1048 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-20261130-live.7tZOBUrJ | 4660 | no | — | — | — | — | — | — | KEEP | linked admin store |
| R/.claude-worktrees/writer-round-20261130-live.7tZOBUrJ/build | 2860 | no | — | — | — | — | — | — | KEEP | linked admin store |
| R/.claude-worktrees/writer-round-20261130-live.7tZOBUrJ/queue.git | 204 | no | bare | main | ? | — | — | ? | KEEP | linked admin store |
| R/.claude-worktrees/writer-round-20261130-live.7tZOBUrJ/report | 1140 | no | ok | writer-round-20261130-bdc6cfcc1 | 6e512a3de3d6 | 0 | 0 | 0 | KEEP | linked admin store |
| R/.claude-worktrees/writer-round-20261130.Vhamj1 | 3420 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.claude-worktrees/writer-round-20261130.Vhamj1/report | 1176 | no | ok | writer-round-20261130-e3e1878c | 6e0f6888e442 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.claude-worktrees/writer-round-20261130.Vhamj1/research.git | 184 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.claude-worktrees/writer-round-20261130.kkoYTD | 1328 | no | ok | writer-round-20261130-e9f624c71 | 9eeb4cde76c4 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.claude-worktrees/writer-round-20261201-30ed8b16f | 1324 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-24c399f7.DEif1T | 7492 | no | — | — | — | — | — | — | KEEP | linked admin store |
| R/.claude-worktrees/writer-round-24c399f7.DEif1T/build | 6192 | no | — | — | — | — | — | — | KEEP | linked admin store |
| R/.claude-worktrees/writer-round-24c399f7.DEif1T/manuscript | 384 | no | ok | main | c2a7de3456a8 | 26 | 26 | 0 | KEEP | staged |
| R/.claude-worktrees/writer-round-24c399f7.DEif1T/published | 448 | no | ok | detached | c2a7de3456a8 | 0 | 0 | 0 | KEEP | linked admin store |
| R/.claude-worktrees/writer-round-24c399f7.DEif1T/reviewed | 460 | no | ok | detached | b5f4e1898a84 | 0 | 0 | 0 | KEEP | linked admin store |
| R/.claude-worktrees/writer-round-45c1d8c4.0cxjxg | 716 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-53a5fc17e | 1288 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-56d92498.C3pt4T | 3752 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.claude-worktrees/writer-round-630e30e34 | 1276 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-ad605c45.KboEun8d | 1184 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.claude-worktrees/writer-round-be147623.3ZES81 | 1004 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-c85055f7b.3PfQGsTl | 1304 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.claude-worktrees/writer-round-c8e4e2af.j9aZ13Tv | 8 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.claude-worktrees/writer-round-dfcecdee.idmRU7 | 8 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.scratch | 32576 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.scratch/round-20261211-intake.GcNFE4 | 5304 | no | ok | writer-report-20261211-compute-210 | dee6c4496bd0 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.scratch/writer-20261211-intake.1jNl6C | 5452 | no | ok | writer-report-20261211-compute-213 | e93faf41b0d8 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.scratch/writer-20261211-proc-published.0zfbWz | 5360 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.scratch/writer-20261211-proc-published.0zfbWz/research.git | 224 | no | bare | writer-report-20261211-proc-published | 7646a5f93571 | — | — | 0 | KEEP | linked checkout or store |
| R/.scratch/writer-20261211-round216.06N8AU | 224 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.scratch/writer-20261211-round216.06N8AU/research.git | 152 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.scratch/writer-20261211-round224.wnsI0M | 328 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.scratch/writer-20261211-round224.wnsI0M/research.git | 268 | no | bare | writer-20261126-03-claim-table-sheet | acf7d37be0cd | — | — | 0 | KEEP | linked checkout or store |
| R/.scratch/writer-hpo-published-hashes.smtzIi | 15880 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-20261201-04-theory-proof-crosswalk | 344496 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261201-compute-56a4b1a8-reports | 1616 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261201-compute-cc5dddf8-reports | 1624 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261201-g5-s13-reports | 1608 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261201-round-reports | 1504 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261202-01-claim-sheet | 24 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261202-01-claim-sheet-reports | 1688 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261202-03-node8.p5buiMQe | 196 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-20261202-03-node8.p5buiMQe/report | 12 | no | ok | writer-report-20261202-03-node8-disclosure | dbfde57e8573 | 198 | 0 | 0 | KEEP | local history or harness |
| R/.writer-20261202-03-node8.p5buiMQe/research.git | 184 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-20261202-after-claim-sheet-reports | 1696 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261202-compute-44958901-reports | 1656 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261202-compute-98de0d0e-reports | 1676 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261202-compute-9a547f26-reports | 1668 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261202-compute-f9f5acfb-reports | 1704 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-20261203-metamaze-report.tDIiqV7L | 52988 | no | ok | writer-report-20261203-t1-stop-disclosures | f6e6a83b3d39 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-20261206-02-release.6LFhKG | 58412 | no | ok | writer-report-20261206-02-t1-release-done | ce4112f97c94 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-audit-20261203.KMTjZo3f | 2496 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-audit-20261203.KMTjZo3f/delivery | 2288 | no | ok | writer-report-20261203-compute-29-aed4909c | 62424c5a91d8 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-audit-20261203.KMTjZo3f/research.git | 208 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-check-20261202.cu62zx5R | 53160 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-check-20261202.cu62zx5R/research.git | 52708 | no | bare | main | unborn | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-checkpoint-51.BfoRuhOC | 2692 | no | ok | writer-report-20261204-round-compute-51 | 319fdc13c009 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-checkpoint-53.nTbdMYKC | 2680 | no | ok | writer-report-20261204-round-compute-53 | aa73fefc79af | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-checkpoint-55.D6M1J8Ps | 2696 | no | ok | writer-report-20261204-round-compute-55 | d8e3291ec8dc | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-checkpoint-56.yq6rc8 | 2720 | no | ok | writer-report-20261204-round-compute-56 | 219398f86144 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-checkpoint-57.smkiJqOe | 2712 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-checkpoint-57.smkiJqOe/report | 2500 | no | ok | writer-report-20261204-round-compute-57 | 871b7b61c3f0 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-checkpoint-57.smkiJqOe/research.git | 212 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-current-intake.rdUzuktB | 65428 | no | ok | writer-20261209-round-e5211687 | d8b11e636d27 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-current-research.FPYcREYY | 93608 | no | ok | writer-report-20261204-round-compute-62 | b1c0fd19255f | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-current-research.V0msBxDN | 66564 | no | ok | writer-report-20261204-round-compute-65 | 253a8b1268e0 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-current-research.dgDNsKmq | 54644 | no | ok | writer-round-20261202-compute-760282e9 | 5097af10c689 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-current-round-20261202.0Na0jraf | 65572 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-current-round-20261202.0Na0jraf/research.git | 63644 | no | bare | writer-round-20261202-compute-29 | 09bb1eda9f19 | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-current-round-20261212.qudZOFJH | 7572 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-current-round-20261212.qudZOFJH/research | 7564 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-followup-20261202.qHwSHvmP | 2160 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-followup-20261202.qHwSHvmP/report | 1940 | no | ok | writer-round-20261202-compute-30 | 5b5d1b52da72 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-followup-20261202.qHwSHvmP/research.git | 220 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-intake-20261212.8aiuxt | 85028 | no | ok | writer-round-20261212-compute273 | 15fe2ed21541 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-live-intake.IqRgtk | 84816 | no | ok | writer-report-20261212-compute263 | 21f276c70efd | 5 | 0 | 0 | KEEP | status entries |
| R/.writer-queue-audit.wMWdkEBD | 2128 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-queue-audit.wMWdkEBD/delivery | 1916 | no | ok | writer-round-20261202-compute-27 | fbc36419e5a7 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-queue-audit.wMWdkEBD/research.git | 212 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-report-20261206-38.oPlNfO | 3080 | no | ok | writer-report-20261206-38-queue-close | ce2f787068ed | 0 | 0 | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261202-22.EfBHlt | 2060 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261202-22.EfBHlt/research.git | 196 | no | bare | writer-round-20261202-compute-609ccf94 | 2da1c322a446 | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261202-23.dCA4Zv2X | 2524 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202-23.dCA4Zv2X/report | 1876 | no | ok | writer-round-20261202-compute-588a394e | fed6805261c5 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202-23.dCA4Zv2X/research.git | 196 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202-26.pIzeUXtz | 2640 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261202-26.pIzeUXtz/delivery | 1908 | no | ok | writer-round-20261202-coordinator-cedb127b | 4ab6e5498b55 | 0 | 0 | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261202-26.pIzeUXtz/research.git | 280 | no | bare | writer-20261126-03-claim-table-sheet | acf7d37be0cd | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261202-28.CDICQYRv | 65604 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202-28.CDICQYRv/delivery | 1924 | no | ok | writer-round-20261202-compute-28 | 41956d163402 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202-28.CDICQYRv/research.git | 63680 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202-31.swfvCqjB | 65856 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202-31.swfvCqjB/report | 1948 | no | ok | writer-round-20261202-compute-31 | 8968b4fbeec0 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202-31.swfvCqjB/research.git | 63908 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.3ypiSeJm | 55136 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.3ypiSeJm/report | 1860 | no | ok | writer-round-20261202-compute-e0922de9 | 6250c83a5e55 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202.3ypiSeJm/research.git | 52824 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.9hiwrEGu | 66116 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.9hiwrEGu/report | 1796 | no | ok | writer-report-20261202-d3a-contrast-correction | 83970b65de8e | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202.9hiwrEGu/research.git | 63872 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.B5xdPJaR | 63656 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261202.B5xdPJaR/research.git | 63648 | no | bare | writer-round-20261202-d15d8306 | 5524b8267f65 | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261202.FPWtoq23 | 89012 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.FPWtoq23/report | 1764 | no | ok | writer-round-20261202-compute-31cd7bc3 | e686174af2cc | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202.FPWtoq23/research.git | 86800 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.GiQzGexP | 2356 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261202.GiQzGexP/research.git | 196 | no | bare | writer-round-20261202-compute-872e80a5 | 163f687d9ff6 | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261202.Idc9M5wc | 54768 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.Idc9M5wc/report | 1740 | no | ok | writer-round-20261202-local-251eabd8 | e4f75ea96eba | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202.Idc9M5wc/research.git | 52580 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.JvQryEBY | 2504 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.JvQryEBY/report | 1844 | no | ok | writer-round-20261202-compute-229681b1 | 6371f94ab6df | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202.JvQryEBY/research.git | 208 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.NzHo4PjL | 8764 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.NzHo4PjL/report | 1976 | no | ok | writer-round-20261202-coordinator-88d2dde4 | 6243fc16653f | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202.NzHo4PjL/research.git | 6716 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.OjVNNzOM | 640 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.OjVNNzOM/research.git | 184 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.QIVZFXrk | 2564 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261202.QIVZFXrk/research | 2112 | no | ok | writer-round-20261202-compute-201baf24 | ea8de9f0105a | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261202.SFHyFSlu | 66628 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.SFHyFSlu/report | 1956 | no | ok | writer-round-20261202-e2-a03-7598d8b5 | 9957688953bf | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202.SFHyFSlu/research.git | 64220 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.YqGkRLPv | 54792 | no | ok | writer-round-20261202-coordinator-6048f3a3 | f16627d2a30f | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261202.ZYM4FYY1 | 8808 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261202.ZYM4FYY1/research | 8360 | no | ok | writer-round-20261202-compute-28c4ed9c | 3317263e1f07 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261202.cWmieOEK | 1036 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261202.cWmieOEK/research.git | 108 | no | bare | main | unborn | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261202.cZ5zaj9T | 1968 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.cZ5zaj9T/report | 1772 | no | ok | writer-round-20261202-coordinator-7531e79c | 9b807417ccd4 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202.cZ5zaj9T/research.git | 196 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.eXeK3seM | 4296 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.eXeK3seM/report | 1732 | no | ok | writer-round-20261202-coordinator-e775274d | 7eb4ff18789c | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261202.eXeK3seM/research.git | 2116 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.t6t3y7JA | 716 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261202.t6t3y7JA/research.git | 136 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261202.toDY2ULA | 2100 | no | ok | writer-round-20261202-compute-3c6099ba | 480bd240cf94 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-active.BBcBnqhV | 128 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-reports.8H29pyxk | 1988 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| R/.writer-round-20261203-research.15EL8qzn | 5568 | no | ok | writer-round-20261203-forestcover-9eb089a1 | 2727de148c28 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.5bP4TQDD | 105160 | no | ok | writer-round-20261203-etth1-audit-ca0e2dd0 | 3387230233d1 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.FYnAqxWO | 14824 | no | ok | writer-round-20261203-compute-0c814734 | 459823c4afa2 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.LSUEOxy4 | 2288 | no | ok | writer-round-20261203-etth1-audit2-ecde38a1 | 02c8643a0315 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.Lf1CK0Hh | 2424 | no | ok | writer-report-20261203-forestcover-stop-6e2aa020 | 1a2dc6629f4d | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.NFhrbHCG | 64092 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.Ozy4rJKM | 108 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.QwkjfYsY | 2532 | no | ok | writer-report-20261203-c15-publication-cdeb0bcb | 8389239f61ef | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.WX84QFws | 2400 | no | ok | writer-round-20261203-compute-062b2468 | 5006632d7807 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.Z5naXqi7 | 2368 | no | ok | writer-report-20261203-published-disclosures-2946073a | c79d450d507f | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.ZQ6STcSi | 55264 | no | ok | writer-round-20261203-compute-274d291f | 19c59bee4938 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.bQ0cPCSU | 128 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.cUeh7MTy | 55636 | no | ok | writer-round-20261203-etth1-stop | 1336747f1bd4 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.lVZgpcxb | 2464 | no | ok | writer-report-20261203-compute-26-635b27a7 | 21c020bd7f73 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.ooavTx3s | 55560 | no | ok | writer-report-20261203-local-readiness-26992994 | fa183f940659 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261203-research.uXpd34sk | 96356 | no | ok | writer-round-20261203-compute-adcfcfbb | bed6b680a950 | 0 | 0 | 0 | KEEP | object source |
| R/.writer-round-20261204-check40.hRWlztE1 | 2604 | no | ok | writer-report-20261204-round-compute-40 | 58b26b9e2fed | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-check43.KsoGRJr4 | 3248 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261204-check43.KsoGRJr4/research | 2788 | no | ok | writer-report-20261204-round-compute-44 | 9606a038a755 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261204-check46.HbvEIOxn | 2652 | no | ok | writer-report-20261204-round-compute-46 | 81e0031517de | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-check47.aWJIcsm4 | 2736 | no | ok | writer-report-20261204-round-compute-47 | 43d303f469a6 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-check50.W8dbAy1P | 2688 | no | ok | writer-report-20261204-round-compute-50 | 391821bce70f | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-fetch.pYtfWkcd | 128 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-live.yjqv8o | 66860 | no | ok | writer-report-20261204-round-compute-70 | 3d485282d9ba | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-research.79MZ5ILA | 2728 | no | ok | writer-report-20261204-round-compute-59 | d707488e4621 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-research.FMBDRkXq | 66672 | no | ok | writer-report-20261204-round-compute-42 | b0ae527ed56a | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261204-research.GTve3uHC | 57528 | no | ok | writer-report-20261204-round-compute-71 | e0dc6793d03d | 7 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261204-research.GxUycD5X | 56532 | no | ok | writer-report-20261204-round-compute-63 | 6109556b2cc2 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-research.J6ls6O | 56936 | no | ok | writer-report-20261204-round-compute-67 | b714980fbbbe | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-research.JRdExwci | 0 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261204-research.VdQSSCfZ | 66844 | no | ok | writer-report-20261204-round-compute-69 | 7d7fa49b56e5 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-research.nKWhJQTn | 2760 | no | ok | writer-report-20261204-round-compute-64 | e08355cdc070 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-research.oIj44QJ4 | 56668 | no | ok | writer-report-20261204-round-compute-49 | 8d1af83dbd90 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261204-resume.Bf99cv1T | 56484 | no | ok | writer-report-20261204-round-compute-66 | 8ca6b61020cf | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204-verify.czJmqbJn | 2672 | no | ok | writer-report-20261204-round-compute-52 | cf3d25268872 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261204.FCLgfZGm | 3992 | no | ok | main | unborn | 4 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261204.Uyzc0a0I | 3080 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261204.Uyzc0a0I/research | 3080 | no | ok | writer-report-20261204-round-compute-37 | 6b32197253f7 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261204.asNS7b5p | 56328 | no | ok | writer-report-20261204-round-compute-54 | 943f0c8a43a1 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261205-c15.1XpqSTxe | 4936 | no | ok | writer-report-20261205-11-c15-queue-close | bdbb71c8b94b | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261205-queue.LhzYdCdd | 3008 | no | ok | writer-report-20261205-09-queue-clear | 0516f8f602a6 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261205-report.MjsIUF | 3728 | no | ok | writer-report-20261205-10-queue-clear | 64260ae72dec | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261205-research.OV1cyDhh | 110440 | no | ok | writer-report-20261205-08-queue-clear | d0c5e102e8da | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261205-research.bZDjmz | 68632 | no | ok | writer-report-20261206-01-t1-stop-access-correction | 3499b9bf702b | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261205-research.seyHjG | 2932 | no | ok | writer-report-20261205-12-t1-rerun-stop | 8b597e3b8529 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-32.d4L2eO | 3320 | no | ok | writer-report-20261206-33-queue-close | 228796c19503 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.1jcJxJ | 5688 | no | ok | writer-report-20261206-11-queue-close | 97286116c517 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.1n1KPP | 11780 | no | ok | writer-report-20261206-35-queue-close | e62333ac8d2a | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.2w3NyB | 66948 | no | ok | writer-report-20261206-13-queue-close | 658aa2bca4e4 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.3OZaP9L3 | 57728 | no | ok | writer-report-20261206-12-queue-close | af444042b3fe | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.5Fzn8j | 110592 | no | ok | writer-report-20261206-29-queue-close | a3091f739ae7 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.5RXfx4 | 68596 | no | ok | writer-report-20261206-14-queue-close | 49fa75c31cc8 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261206-research.7vJ3ru | 68124 | no | ok | writer-report-20261206-15-queue-close | 5ab0b2261fa6 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.Isj9LWri | 1928 | no | ok | writer-report-20261206-36-queue-close | b7c7a3822982 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.KsXoQ2 | 69028 | no | ok | writer-report-20261206-t1-divergent-reading | 4c019fe43cd3 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.L6WmEl | 68800 | no | ok | writer-report-20261206-19-queue-close | 107d4fbe7bc1 | 4 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261206-research.Rlhkx1 | 68760 | no | ok | writer-report-20261206-18-queue-close | 91a80cd21a18 | 3 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261206-research.Vcw0Fu | 3312 | no | ok | writer-report-20261206-40-queue-close | 10388275ff21 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.ec43g5 | 69164 | no | ok | writer-report-20261206-25-queue-close | 774c39e9e577 | 3 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261206-research.fBsBkEfM | 144 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.mUykv2 | 59856 | no | ok | writer-report-20261206-37-queue-close | b03c93eb7288 | 0 | 0 | 0 | KEEP | linked admin store |
| R/.writer-round-20261206-research.n463JYvA | 58940 | no | ok | writer-report-20261206-31-queue-close | d7d91bea0a59 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.p8GGjc | 58828 | no | ok | writer-report-20261206-39-queue-close | d68a3d7ae5a3 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.rtmS8N | 70100 | no | ok | writer-report-20261206-17-queue-close | 5d75f7b19d90 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261206-research.tNVB0K | 69248 | no | ok | writer-report-20261206-20-queue-close | c4e487012d32 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261206-research.xuUhQyYu | 11068 | no | ok | writer-report-20261206-21-queue-close | 2d0d983ca4dd | 3 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261206-research.zY4mkU | 10708 | no | ok | writer-report-20261206-26-queue-close | 06312403b50f | 3 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261206-research.znx2zr | 3252 | no | ok | writer-report-20261206-27-queue-close | 8f0a05ab3ea2 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-198-research.MMjQC6 | 60724 | no | ok | writer-report-20261207-queue-84b01a0d | aa3e5d9bb5ad | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-252-research.AJ8aXj | 61012 | no | ok | writer-report-20261207-queue-b05cf912 | e5212dbb8c95 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-282-research.AR5c70 | 60800 | no | ok | writer-report-20261207-queue-d4f60884 | 8fdd85677725 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-319-research.0mBR81 | 60836 | no | ok | writer-report-20261207-queue-37ff46479 | 01a8cfa35dc7 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-377-research.iFcxfD | 60888 | no | ok | writer-report-20261207-queue-e48bb63d | 1ecd84f075f2 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-current.e6X5zG | 72124 | no | — | — | — | — | — | — | KEEP | linked admin store |
| R/.writer-round-20261207-current.e6X5zG/git-store | 67936 | no | store | writer-report-20261207-queue-b8b05c00 | 8017c06fd1a9 | — | — | 0 | KEEP | linked admin store |
| R/.writer-round-20261207-current.e6X5zG/research | 4188 | no | ok | writer-report-20261207-queue-b8b05c00 | 8017c06fd1a9 | 3 | 0 | 0 | KEEP | linked admin store |
| R/.writer-round-20261207-fetched.amVm7s | 216 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261207-fetched.amVm7s/metadata | 204 | no | bare | writer-report-20261207-queue-2439a17c | 94966e16e273 | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261207-fresh.eQMSVY | 56372 | no | ok | writer-report-20261207-queue-4ece804 | 2cbbf55166fa | 385 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261207-live.tsSRTt | 60760 | no | ok | writer-report-20261207-queue-af1082a1 | 7278731eca62 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-queue.ogmP4H9b | 61216 | no | ok | writer-report-20261207-queue-d9e20a9b | deb6d1ad6247 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.6QIgdr | 60644 | no | ok | writer-report-20261207-queue-1081b9a5 | 286c6adba484 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.89P3ZH | 6348 | no | ok | writer-report-20261207-queue-0aaa953f | 52ad1698d47e | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.9SIsKC1w | 71836 | no | ok | writer-report-20261207-queue-03f16e2c | f4f8e28955a1 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261207-research.Ac7ZF2 | 11440 | no | ok | writer-report-20261207-queue-386a6349 | f734ba5eb232 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.DSawel | 72096 | no | ok | writer-report-20261207-queue-8bca8fd1 | 224d4b419a32 | 2 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261207-research.QYhVOaw6 | 3708 | no | ok | writer-report-20261207-queue-235155b5 | 761c011ca3a6 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.XwJsi7 | 70728 | no | ok | writer-report-20261207-queue-c4326490 | 262186563a9e | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.gFUuco | 62100 | no | ok | writer-report-20261207-queue-556ce956 | 838408bc9803 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.iFDHO9ap | 6620 | no | ok | writer-report-20261207-queue-97340995 | ff6df60c2864 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261207-research.jktaj2 | 16136 | no | ok | writer-report-20261207-queue-56c6bed9 | 57671df90ca2 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.kBTz4m | 60828 | no | ok | writer-report-20261207-queue-4e234f61 | 323f2fef4914 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.nL7zuw | 4328 | no | ok | writer-report-20261207-queue-e20ffa801 | a5c95a40193b | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261207-research.oFe4niw1 | 60900 | no | ok | writer-report-20261207-queue-b73a58fe | e9af15b639fb | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.pNP46j | 60704 | no | ok | writer-report-20261207-queue-2db6342b | 4e51f56db5e8 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261207-research.q8PgZJ | 12124 | no | ok | writer-report-20261207-queue-ed486168 | 2be723186e27 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261207-research.shFo9s | 73692 | no | ok | writer-report-20261207-queue-78368585 | 6d5b1756c44e | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-103-report.QnNj5n | 5180 | no | ok | writer-report-20261208-run-b-live-f3b0fc66 | af62ed6df0ec | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-12aa6e9b.bpOaJL | 11716 | no | ok | writer-report-20261208-queue-12aa6e9b | 6dacb22f4779 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-a13.GNvGPxH3 | 11916 | no | ok | writer-report-20261208-a13-2c8f81ec | ac50331bde48 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-amendment.wxTaf83C | 4212 | no | ok | writer-report-20261208-a13-run-ii | 0684804212f7 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-attempt-review.xSe1eK | 260 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261208-attempt-review.xSe1eK/research.git | 248 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261208-author-review.ZWUC0K | 66436 | no | ok | writer-report-20261208-author-prs | 0f284ec3f0e6 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261208-close.3BKRxl | 216 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261208-close.3BKRxl/git | 204 | no | bare | writer-report-20261208-queue-9e9f92be | 68061ee4aa6b | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261208-fetched.EEa4uE | 64564 | no | ok | writer-report-20261208-d3b-receipt-e0f79d18 | f955aa4e714e | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-fetched.Z90JxF | 912 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261208-fetched.Z90JxF/research.git | 192 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261208-freeze-confirmed.duCxpi | 4168 | no | ok | writer-report-20261208-d3b-smoke-blocked | 31638a9c3d4f | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-fresh.H7NjAq | 65216 | no | ok | writer-report-20261208-queue-4b9decef | b637e6968f4e | 3 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261208-fresh.JXAPoC | 64788 | no | ok | writer-report-20261208-d3b-audit-bound | af76c8d20d86 | 2 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261208-live.tLSWQn | 74888 | no | — | — | — | — | — | — | KEEP | linked admin store |
| R/.writer-round-20261208-live.tLSWQn/git | 70692 | no | bare | main | ? | — | — | ? | KEEP | linked admin store |
| R/.writer-round-20261208-live.tLSWQn/report | 3652 | no | ok | writer-report-20261208-queue-3d0ac189 | a1d2295509ba | 0 | 0 | 0 | KEEP | linked admin store |
| R/.writer-round-20261208-origin.kUF084 | 272 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261208-origin.kUF084/report | 16 | no | ok | writer-report-20261208-queue-7bb651e4 | a99c41e76980 | 403 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261208-origin.kUF084/research.git | 256 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261208-pr-recheck.dotZ7B | 1248 | no | ok | main | ? | 439 | 437 | ? | KEEP | staged |
| R/.writer-round-20261208-queue.GQTdigko | 916 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261208-queue.GQTdigko/git | 144 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261208-recheck.84AKbDss | 256 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261208-recheck.84AKbDss/git | 244 | no | bare | writer-report-20261208-queue-b8c4ea90 | a6ac21dcd8b8 | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261208-reconcile.tkvh8B | 3992 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261208-reconcile.tkvh8B/research | 3992 | no | ok | writer-report-20261208-queue-e0dd7872 | 9ea01bdc226f | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261208-refresh.UNxaGo | 64144 | no | ok | writer-report-20261208-d3b-launch-signed | bfca2f60050f | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-research.BxKSUq7n | 12048 | no | ok | writer-report-20261208-close-bdf54c1a | f47202ba2229 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-research.CYwTCc | 4328 | no | ok | writer-report-20261208-d3b-smoke-dispatch | 0c8615e8d00e | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-research.Cp72ka | 64192 | no | ok | writer-report-20261208-d3b-smoke-pass-a38e4012 | cfe9170e16e6 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-research.NF20Sa | 116844 | no | ok | writer-report-20261208-queue-7c429f8b | c79aac826eed | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-research.TpG7HooF | 8344 | no | ok | writer-report-20261208-a5-b-authorized-57ad0d7 | c028d49708b1 | 7 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261208-research.d4pEe9 | 348 | no | ok | writer-report-20261208-d3b-note-recheck-25ec5572 | ed819ba95efe | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-research.lqXlgA | 64616 | no | — | — | — | — | — | — | KEEP | status entries |
| R/.writer-round-20261208-research.lqXlgA/manuscript | 424 | no | ok | main | unborn | 0 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261208-research.lqXlgA/research | 64192 | no | ok | writer-report-20261208-queue-b0bf6e26 | 565badb4a4ff | 4 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261208-research.o8A9A4 | 63600 | no | ok | writer-report-20261208-a5-b-complete-104 | cb9f7507a12f | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-research.rhlrxn | 63748 | no | ok | writer-report-20261208-run-ii-admitted | 1a3de1813024 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-staging.enhvDz | 4140 | no | ok | writer-report-20261208-d3b-staging-108 | 3d30d88ebb82 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261208-sync.5KsZqF | 320 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261208-sync.5KsZqF/git | 308 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261208-sync.kv6jLyhm | 65240 | no | ok | writer-report-20261208-d3b-smoke-reconciled-0acd499b | 9d549a576209 | 3 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261208-verify.FZ9Exq | 63980 | no | ok | writer-report-20261208-staged-freeze-6c643e11 | 0f86b4d84da3 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-03370173.Y8uShH | 5080 | no | ok | writer-report-20261209-03370173 | 669fc205b050 | 6 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-153-research.ysw83Eq9 | 4696 | no | ok | writer-20261209-round-compute-153 | d9055c5690f3 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-40a427e9.s4nH5R | 4568 | no | ok | writer-report-20261209-40a427e9 | 103c3ff562d3 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-5222bc73.NtyPCW | 60632 | no | ok | writer-report-20261209-5222bc73-chunk08-running | 49ef260bbbec | 456 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-96991819.p6tiNz | 4648 | no | ok | writer-round-20261209-96991819 | 526e073b6be4 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-active.q4VZOl | 5132 | no | ok | writer-20261209-round-compute-147 | 5e9171f315ce | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-attempt03.MKkmA4 | 4456 | no | ok | writer-report-20261209-d3b-attempt03 | 15759581aaaf | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-c813-report.bLTBcg | 4588 | no | ok | writer-report-20261209-c813814e-shared-card | 78085854d175 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-chunk01-pass.khDJRQ | 4472 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261209-chunk01-pass.khDJRQ/research | 4472 | no | ok | writer-report-20261209-d3b-chunk01-sealed | ef52b57c3648 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261209-chunk02.vC0yVQ | 4416 | no | ok | writer-report-20261209-chunk02-supervisor | c691418f3b4e | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-chunk05.J0rseq | 4480 | no | ok | writer-report-20261209-599ddde2 | 30b250539ae8 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-chunk08-report.o0O6T6 | 12 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261209-compute-145.2OrOgh | 212 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261209-compute-145.2OrOgh/research.git | 212 | no | bare | writer-20261209-round-compute-145 | e566f27c493f | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261209-compute-155.HXDo1e | 61364 | no | ok | writer-20261209-round-compute-155 | b2d4fb7d91da | 476 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-compute-158.uWWVmN | 4788 | no | ok | writer-report-20261209-compute-158 | 87d856ec8383 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-current-audit.Ndwsid | 4512 | no | ok | writer-report-20261209-0d27ffef-chunk07 | dc03bb2ff46b | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-current.pdIqK1 | 12924 | no | ok | writer-report-20261209-ddeeb15d | 8190ebe0bf70 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-fetch.NbQ4rE9p | 4560 | no | ok | writer-report-20261209-b1e84669-queue | 06cfbb6d2fe6 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-handoff.VXII7T | 5208 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261209-handoff.VXII7T/research.git | 276 | no | bare | writer-20261209-round-compute-150 | d58d71b608b4 | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261209-intake.Suoq8AsG | 14052 | no | ok | writer-20261209-round-compute-152 | 069ca0cef224 | 4 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-intake.T8fHW4 | 77724 | no | ok | writer-report-20261209-1b73332f | 68ab06f05685 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-intake.upyzoR | 65440 | no | ok | writer-20261209-round-compute-154 | 6c32e597d57d | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-intake.y3K2Wn | 13092 | no | ok | writer-report-20261209-49018889-queue | f66c4aa6f9b5 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-intake.yz1D1j | 64708 | no | ok | writer-report-20261209-coordinator-rereview | e1609997faa5 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-live.BEdBnZ | 79052 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261209-live.BEdBnZ/research | 79052 | no | ok | writer-report-20261209-step5-review-handoff | e03ccad7166a | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261209-live.HkvAu8 | 716 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261209-live.HkvAu8/research.git | 212 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261209-origin.S0D1q6Pp | 61088 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261209-origin.mzacf8JK | 65728 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261209-origin.mzacf8JK/delivery | 4432 | no | ok | writer-20261209-round-compute-149 | d158f5fa5d40 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261209-origin.mzacf8JK/research.git | 60804 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261209-queue-report.wpmJjt | 12832 | no | ok | writer-report-20261209-step5-suite-queue | 52b185b5142d | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-refresh.c3o5HZ | 65348 | no | ok | writer-report-20261209-1d231bbb | d993e1811fca | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-research.2MfUQT | 94504 | no | ok | writer-report-20261209-f9a32272 | 7a42cfd5f3e0 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-research.FQeC98 | 64828 | no | ok | writer-report-20261209-d3b-prelaunch-review | a0a13b32570c | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-research.ObhjtiRI | 64996 | no | ok | writer-report-20261209-d3b-conditions-accepted | 367d3b2e6034 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-research.RlrYxnvt | 78848 | no | ok | writer-report-20261209-76acf80d-step5-accepted | c2d84c9fa833 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-research.YAONcH | 78304 | no | ok | writer-20261209-round-aefa9c50 | 709c8e5a0abb | 3 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-research.lvHem2 | 65808 | no | ok | writer-round-20261209-compute-144 | db7fadfec144 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261209-resume.YTQZdl | 12924 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261209-resume.YTQZdl/research | 12924 | no | ok | writer-report-20261209-6abef4af-chunk06 | c4ce85594bf2 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261209-session.eIy2UZ | 69276 | no | ok | writer-20261209-round-compute-146 | 9264a500e92a | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261209-verified.zAKVUSRk | 78496 | no | ok | writer-report-20261209-a0d0c42f | b4dfc091872b | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261210-240a34c8.9CjiGx | 292 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261210-240a34c8.9CjiGx/research.git | 280 | no | bare | writer-report-20261210-round-240a34c8 | b139e3602f98 | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261210-2ca668d8.8JpkEz | 5036 | no | ok | writer-report-20261210-round-2ca668d8 | 497fb54fd5e7 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261210-6f1346da.E668Tl | 66356 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261210-6f1346da.E668Tl/research | 66356 | no | ok | writer-round-20261210-46661827 | 7dd320612094 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261210-8de702dd-report.hwK9Pi | 8 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261210-a4-author-decisions.VOCvmi | 5056 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261210-a4-author-decisions.VOCvmi/research | 5056 | no | ok | writer-report-20261210-04-a4-author-decisions | ec8dad847fc7 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261210-a4-recheck.orL3AX | 5132 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261210-a4-recheck.orL3AX/research | 5132 | no | ok | writer-report-20261210-04-a4-draft-recheck | be4490961207 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261210-b2f68106.WG0CAqDQ | 5020 | no | ok | writer-report-20261210-04-a4-draft-text-fixes | 65ea621c2c0d | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261210-d3b-published.Ik24rVqB | 4804 | no | ok | writer-round-20261210-d3b-published | 75075a0e1586 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261210-fetch.2dkBTC | 79044 | no | ok | writer-report-20261210-03 | a216b92e4208 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261210-fetch.8N9qvK | 67104 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261210-fetch.8N9qvK/research.git | 67104 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261210-fetch.oqEc3W | 5840 | no | ok | writer-report-20261210-round-58144091 | 216e6774b485 | 4 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261210-hpo-stop.i0CEX6 | 4992 | no | ok | writer-round-20261210-a02d1db4 | b2c22f89e54b | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261210-intake.KTXo1Wac | 240 | no | ok | writer-20261126-03-claim-table-sheet | acf7d37be0cd | 14256 | 14256 | 0 | KEEP | staged |
| R/.writer-round-20261210-live.S3e9UL | 5760 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261210-live.S3e9UL/research | 5260 | no | ok | writer-report-20261210-round-d670cb67 | c5a22efa8b2c | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261210-origin.irxuu7 | 81248 | no | ok | writer-round-20261210-f492bb76 | 54d2a858b28c | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261210-queue.8Z05fr | 5028 | no | ok | writer-round-20261210-9965b1ef | b6d5bd9101ac | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261210-reconcile.nK8BDS | 232 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261210-reconcile.nK8BDS/research.git | 224 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261210-research.4XsGGiMO | 4952 | no | ok | writer-round-20261210-f00eb8c2 | eec0d6226647 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261210-research.FSXgOc | 67452 | no | ok | writer-round-20261210-a50563e1 | e867bff3c762 | 6 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261210-research.TaDzz54u | 66520 | no | ok | writer-round-20261210-f75e2c3f | aace68d62ebf | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261210-research.mO60WD | 14216 | no | ok | writer-round-20261210-compute-160 | 2ecf75a4a117 | 2 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261210-research.mlEhTzaj | 66160 | no | ok | writer-round-20261210-compute-162 | 4e818034b913 | 2 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261210-resume.r2cvYV | 5000 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261210-resume.r2cvYV/research | 5000 | no | ok | writer-round-20261210-a50563e1-c171 | a5a1b10b54f6 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261210-run.JDnCeK | 8372 | no | ok | writer-report-20261210-round-3fb4a43f | 996a86504f9e | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261210-verified.Y4hTvS | 73564 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261210-verified.Y4hTvS/research.git | 73564 | no | bare | main | unborn | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261211-041d.SFnQBd | 83744 | no | ok | writer-report-20261211-041d2bac | 004e0ab79621 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261211-d3c.fQROt7 | 384 | no | ok | writer-20261211-round-compute-228 | 32efb161bc09 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261211-intake.AINJ59 | 15056 | no | ok | writer-report-20261211-f5baa001 | 77dc8624f8c0 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261211-intake.DgcLJP | 6360 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261211-intake.DgcLJP/delivery | 5260 | no | ok | writer-20261211-round-8219be63 | cb088dc1c3d3 | 0 | 0 | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261211-intake.DgcLJP/research.git | 356 | no | bare | writer-20261126-03-claim-table-sheet | acf7d37be0cd | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261211-merged.BSkPdz | 5548 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261211-merged.BSkPdz/delivery | 5292 | no | ok | writer-report-20261211-d309709b | ef173fc754f4 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-20261211-merged.BSkPdz/research.git | 248 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261211-queue.amTb5N | 18200 | no | ok | writer-20261211-round226 | 6290d3688ee3 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261211-recheck.aJqkeo | 136 | no | ok | main | unborn | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261211-refresh.FkFDp4 | 72644 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261211-refresh.FkFDp4/delivery | 7016 | no | ok | writer-report-20261211-f0ca902a | 8e4c20cbdaf3 | 0 | 0 | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261211-refresh.FkFDp4/research.git | 65616 | no | bare | main | unborn | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261211-research.qJ5EeO | 110560 | no | ok | writer-report-20261211-compute-218 | eb85c0af2a8a | 3 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261211-working.E33QcD | 70588 | no | ok | writer-report-20261211-compute-233 | e3372ac9dff7 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-0745-snap.IWkZQi | 64 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261212-a4-disclosure-report.LfY6GGIE | 5636 | no | ok | writer-report-20261212-a4-calibration-disclosure | 5c80f1ff84d6 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-active.rkfTnO | 70932 | no | ok | writer-report-20261212-compute256 | c5953f27c96d | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-compute234.13Mgu0 | 502076 | no | ok | writer-20261212-03-d3c-smoke-review-fixes | d9adc780192d | 0 | 0 | 0 | KEEP | linked admin store |
| R/.writer-round-20261212-compute236-report.WRMbbidl | 5364 | no | ok | writer-report-20261212-compute236 | dbdff4b35219 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-compute238.xaSuRz | 5644 | no | ok | writer-round-20261212-compute238 | 2e3305808e91 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-compute250-report.Z1k0ln | 5496 | no | ok | writer-report-20261212-round-compute250 | d53bca92e36b | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-compute251.FH0z4s | 292 | no | ok | writer-report-20261212-round-compute251 | c7b5b90d298a | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-compute252-evidence.3QaESI | 76 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261212-compute252-report.hqprR9 | 5728 | no | ok | writer-report-20261212-round-compute252 | 518a6b08f7d4 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-compute255.cdaVWY0L | 5776 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261212-compute255.cdaVWY0L/report | 5768 | no | ok | writer-report-20261212-compute255 | c900ddec2ba2 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261212-compute265.Qs4PonMw | 6068 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261212-compute268.scANoL9U | 248 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261212-compute268.scANoL9U/research.git | 160 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261212-compute270.TJdFcm | 252 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261212-compute270.TJdFcm/research.git | 232 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261212-compute273.FuW08J | 1860 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| R/.writer-round-20261212-compute273.FuW08J/build | 1372 | no | — | — | — | — | — | — | KEEP | manuscript or build |
| R/.writer-round-20261212-compute273.FuW08J/manuscript | 488 | B | ok | detached | 5cc66c5d75a6 | 0 | 0 | 0 | KEEP | manuscript or build |
| R/.writer-round-20261212-current.SOKW37 | 12028 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261212-current.SOKW37/research | 11948 | no | ok | writer-report-20261212-compute259 | 1f2c2747299c | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261212-current.rQ2hiD | 693500 | no | — | — | — | — | — | — | KEEP | linked admin store |
| R/.writer-round-20261212-current.rQ2hiD/report | 5456 | no | ok | writer-report-20261212-02-test-release-rows | b4a12e2eed80 | 0 | 0 | 0 | KEEP | linked admin store |
| R/.writer-round-20261212-current.rQ2hiD/research.git | 88640 | no | bare | main | ? | — | — | ? | KEEP | linked admin store |
| R/.writer-round-20261212-current.rQ2hiD/simulation | 179644 | no | ok | detached | c19c6c1dd9dc | 0 | 0 | 5 | KEEP | simulation |
| R/.writer-round-20261212-current.rQ2hiD/task | 419740 | no | ok | writer-20261212-02-test-release-rows-draft | b98aca9ad3e7 | 0 | 0 | 0 | KEEP | linked admin store |
| R/.writer-round-20261212-d3c-review-report.NG73Hf | 5376 | no | ok | writer-report-20261212-d3c-smoke-review | c486f0bbaa82 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-fetch.hXrnBl | 83492 | no | ok | writer-report-20261212-round-compute245 | 408731ef3365 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-fresh.9TJRGM | 8652 | no | — | — | — | — | — | — | KEEP | linked admin store |
| R/.writer-round-20261212-fresh.9TJRGM/report | 16 | no | ok | writer-report-20261212-test-release-ready | 622ba08372d9 | 0 | 0 | 0 | KEEP | linked admin store |
| R/.writer-round-20261212-fresh.9TJRGM/research | 8628 | no | ok | writer-20261212-02-signed-supersession-binding | 671934ca1f84 | 2 | 1 | 0 | KEEP | staged |
| R/.writer-round-20261212-fresh.h1kWH5 | 66740 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-20261212-fresh.h1kWH5/research.git | 66064 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-20261212-intake.BWOfuLsL | 5920 | no | ok | writer-report-20261212-round-compute249 | 04f0985c4bcf | 1 | 0 | 0 | KEEP | linked admin store |
| R/.writer-round-20261212-intake.MJBeePb7 | 12100 | no | ok | writer-report-20261212-compute261 | cea6d7ee9da5 | 4 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-intake.W7eHaQ | 5692 | no | ok | writer-report-20261212-queue-after-release-review | 3b263bebfb47 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-live.IorjXc | 83824 | no | ok | writer-report-20261212-round-compute253 | 96f36a28f008 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-live.Vg9pQXWP | 77448 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-20261212-live.Vg9pQXWP/research.git | 77440 | no | bare | main | unborn | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-20261212-live.VkVJ7g | 9456 | no | ok | writer-report-20261212-compute269 | a5243fb54785 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-merge-check.9UWmoV | 5668 | no | ok | writer-report-20261212-a4-merge-check | 363d784abc0e | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-release-attempt2.FByBJk | 292 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261212-release-attempt2.FByBJk/research | 284 | no | ok | writer-report-20261212-release-attempt2-intake | ccd599969335 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261212-release-recheck.I6OoTU | 5480 | no | ok | writer-report-20261212-release-recheck | a84a6a198fdd | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-20261212-signed-intake.2xgyaP | 15068 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-20261212-signed-intake.2xgyaP/research | 15060 | no | ok | writer-report-20261212-compute257 | 435f344fa446 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-20261212-signed-release-check.hbJ9Tt | 19072 | no | ok | detached | 97ab82752fbc | 2 | 0 | 1 | KEEP | simulation |
| R/.writer-round-20261213-01.DI4IdNIJ | 6180 | no | ok | writer-report-20261213-01 | a8d099936ad2 | 0 | 0 | 0 | KEEP | object source |
| R/.writer-round-20261213-01.DI4IdNIJ-report2 | 6016 | no | ok | writer-report-20261213-02 | 7fe8d8bf553a | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-20261213-01.DI4IdNIJ-x2 | 4600 | no | ok | writer-20261213-02-d3c-smoke-draft-x2 | ca52f5b18f29 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-audit-20261202.FVEwmtw0 | 152 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-audit-20261202.FVEwmtw0/research.git | 152 | no | bare | main | unborn | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-audit-20261202.fHaKibvJ | 2428 | no | ok | writer-round-20261202-coordinator-b8f3571b | 1c0383411eec | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-audit-20261203.4JfgA1R4 | 2712 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-audit-20261203.4JfgA1R4/delivery | 2520 | no | ok | writer-report-20261203-compute-27-232b2a44 | 864c9aee29c9 | 0 | 0 | 0 | KEEP | linked checkout or store |
| R/.writer-round-audit-20261203.4JfgA1R4/research.git | 192 | no | bare | writer-20261126-03-claim-table-sheet | acf7d37be0cd | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-audit-20261203.BxO5Mw4d | 4696 | no | ok | writer-report-20261203-release-ledger-3284dd87 | ff173c5285b0 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-audit-20261203.HC51cWzd | 2516 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-audit-20261203.HC51cWzd/delivery | 2280 | no | ok | writer-report-20261203-compute-28-5b3477c1 | fa54cb0c2cde | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-audit-20261203.HC51cWzd/research.git | 236 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-audit-20261203.zOxHEIE9 | 66220 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-audit-20261203.zOxHEIE9/report | 2296 | no | ok | writer-report-20261203-compute-30-d833db77 | f5b6775340ba | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-audit-20261203.zOxHEIE9/research.git | 63468 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-audit-20261204.ZmxI1maO | 68924 | no | ok | writer-report-20261204-round-compute-68 | 5a0574c5b797 | 3 | 0 | 0 | KEEP | status entries |
| R/.writer-round-audit-20261204.qECrwtP1 | 57392 | no | ok | writer-report-20261204-t1-release-stop | 748d7097cdd9 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-audit-20261208.7FCkKJZ0 | 64228 | no | ok | writer-report-20261208-d3b-smoke-stop | 1285020c50d0 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-audit-58.Fionch | 2720 | no | ok | writer-report-20261204-round-compute-58 | cec9c5bcdc8e | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-audit.iHZXWO | 11696 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-audit.iHZXWO/research | 11696 | no | ok | writer-report-20261208-queue-1ac0bdf5 | cf78b84bf2ab | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-audit.uxIWBf | 65960 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-audit.uxIWBf/report-worktree | 2192 | no | ok | writer-report-20261203-compute-0dd932d5 | 98b76d4bcfdb | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-audit.uxIWBf/research.git | 63196 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-current.4dmHTGud | 2536 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-current.4dmHTGud/delivery | 1896 | no | ok | writer-round-20261202-coordinator-8d74f0d7 | 596ff8e25658 | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-current.4dmHTGud/research.git | 188 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-round-current.58PiTJ | 6728 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-dispatch-20261204.58WE0l | 12780 | no | ok | writer-report-20261204-round-compute-41 | 0a68f2489c90 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-fresh.8K3ZsIL5 | 9676 | no | ok | writer-report-20261204-round-compute-45 | bbbbb5ad8019 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-host-check.a6jPhf9s | 5264 | no | ok | writer-report-20261209-d3b-audit-cleared | 85f92a45dee9 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-live-20261203.7iF9B3 | 66532 | no | ok | writer-report-20261203-c15-review-495cd7ad | 852dcf65ab5b | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-live-20261204.h9yzt4 | 66720 | no | ok | writer-report-20261204-round-compute-38 | b1c8021dacad | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-live-verify.32VXYz | 9468 | no | ok | writer-report-20261212-compute258 | 1a35fbdfba96 | 1 | 0 | 0 | KEEP | status entries |
| R/.writer-round-live.4W6i5tCX | 128 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-live.HfHQht7h | 64008 | no | ok | writer-report-20261208-d3b-launch-review-e1d113b7 | fa216e66c688 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-live.Wgjxlvot | 77844 | no | ok | writer-report-20261209-compute-157 | 91f0dcdf9121 | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-round-live.qtroCm | 16452 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-round-live.qtroCm/research | 16444 | no | ok | writer-report-20261212-compute260 | 3986656366ac | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-round-published-20261202.zPGl0rGS | 648 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| R/.writer-round-published-20261202.zPGl0rGS/research.git | 192 | no | bare | writer-round-20261202-bb8de2a7 | eabb56cc1d41 | — | — | 0 | KEEP | linked checkout or store |
| R/.writer-round-verify-20261202.MI35mm9b | 1972 | no | — | — | — | — | — | — | KEEP | local history or harness |
| R/.writer-round-verify-20261202.MI35mm9b/report | 1748 | no | ok | writer-round-20261202-compute-2b71ecec | 17dd92ea634b | 0 | 0 | 0 | KEEP | local history or harness |
| R/.writer-round-verify-20261202.MI35mm9b/research.git | 224 | no | bare | main | ? | — | — | ? | KEEP | local history or harness |
| R/.writer-start-20261202.5NEuccpK | 3712 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| R/.writer-start-20261202.5NEuccpK/research | 3712 | no | ok | writer-round-20261202-compute-881f83c6 | 57521ffddcf2 | 0 | 0 | 0 | KEEP | scratch or logs |
| R/.writer-sync-research.vr1p4cz8 | 68132 | no | ok | writer-round-20261203-etth1-wave2-2c587a3e | 53bc3d9c370b | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-verify-20261203.P5UYOF99 | 52980 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/.writer-verify-live-20261203.7oXfpRlY | 128 | no | ok | main | unborn | 0 | 0 | 0 | DONE | clean snapshot |
| R/reports | 276 | no | — | — | — | — | — | — | KEEP | scratch or logs |
| T/paper-b-writer-20261127.SuakXv | 0 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paper-b-writer-20261205.zK5GLq | 0 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paper-b-writer-git.JKAroH | 1768 | no | — | — | — | — | — | — | KEEP | linked checkout or store |
| T/paper-b-writer-git.JKAroH/research.git | 1768 | no | bare | main | unborn | — | — | 0 | KEEP | linked checkout or store |
| T/paper-b-writer-manuscript.BJrbWCqQ | 296 | no | ok | main | 0e910ea076c6 | 26 | 26 | 0 | KEEP | staged |
| T/paper-b-writer-research.U4HzciOS | 9064 | no | ok | main | c0dc5297b07d | 25082 | 25082 | 0 | KEEP | staged |
| T/paper-b-writer-round.3U0wd7AM | 0 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paperb-a4-build.klWoY9Ca | 7276 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paperb-d3c-writer-harness.r6oB3N | 28444 | no | ok | local-20261212-d3c-per-call-verify-seeds | 100dd560a381 | 0 | 0 | 0* | KEEP | linked admin store |
| T/paperb-d3c-writer-static.o5AEWL | 12152 | no | ok | detached | 0af0a49c4bee | 0 | 0 | 0* | KEEP | temporary build or reference |
| T/paperb-writer-20261128.KvqVjD | 0 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paperb-writer-20261202-iwYuaw | 0 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paperb-writer-20261207.IxBcVkO7 | 0 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paperb-writer-20261211-c467-build-dir | 4 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paperb-writer-38.4bLh8B | 0 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paperb-writer-build-8de702dd.laoaRh | 7148 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paperb-writer-manuscript-8de702dd.2EkwD8 | 244 | no | bare | main | unborn | — | — | 0 | KEEP | temporary build or reference |
| T/paperb-writer-plan-section10.txt | 512 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
| T/paperb-writer-render-cache | 490400 | no | — | — | — | — | — | — | KEEP | broken link |
| T/paperb-writer-render-cache/builds-v0 | 0 | no | — | — | — | — | — | — | KEEP | broken link |
| T/paperb-writer-render-cache/sdists-v9 | 0 | no | broken | ? | ? | ? | ? | ? | KEEP | broken link |
| T/paperb-writer-research-8de702dd.Uib2wW | 208 | no | bare | main | ? | — | — | ? | KEEP | temporary build or reference |
| T/paperb-writer-round.xGNymZ | 0 | no | — | — | — | — | — | — | KEEP | temporary build or reference |
