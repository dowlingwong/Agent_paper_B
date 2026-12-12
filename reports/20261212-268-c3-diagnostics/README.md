# C3 diagnostic addendum — `compute/20261212-01`

**Purpose.** Preserve the run times and complete outputs of every diagnostic script that called
`release_checks` outside `release()` during the attempt-1 STOP and the attempt-2 release, as the
coordinator's tier-E record review (C3) requires. The files here are byte copies from the deepthought
host at the paths below; they were read-only copied on 12 Dec 2026. No diagnostic was re-run.

**Host.** `deepthought.etp.kit.edu`, user `dwong`. Root of the preserved scene:
`/work/dwong/test_release_20261212/`. Times are host mtimes in CET (UTC+1).

**No value is printed.** The outputs contain PASS/FAIL, hashes, counts, elapsed time and exception text
only. They contain no label, evaluation, gate, C1 or analysis value.

## attempt1/ — attempt-1 STOP and the report-256 sweep1 check

| File | Host path | mtime (CET) | sha256 | What it is |
|---|---|---|---|---|
| `diag_sweep1.py` | `diag_sweep1.py` | 12:50:53 | `637729753eca652efa650fd71de26463bdb2c5d04d48aa94e43c99be417bf796` | direct `release_checks.sweep1_integrity` call on the legacy 23-Nov audit root |
| `diag_sweep1.out` | `diag_sweep1.out` | 12:51:45 | `b1e6e07d7bc238a02438d978d78ef9bad1c183885560eb38d2fcb7e61eb4f479` | complete output: `DIAG_FAIL ValueError \| published origin/main differs from evidence authority: docs/r1/PLAN.md` |
| `diag_sweep1_newroot.py` | `diag_sweep1_newroot.py` | 12:52:53 | `f379ee0da2d3821b32d004e8ac76fc32cb51fd14ebb1a12510aeca1fed40e794` | direct call with the corrected published execution root; stdout not preserved; report 255 records the observed v2-builder replay failure; no rerun |
| `diag_sweep1_fixcheck.py` | `diag-20261212a/diag_sweep1_fixcheck.py` | 13:33:17 | `70ea6f390d735c4ecc42863bea5369d6ff7b437348040f1060dafda5078f7117` | report-256 sweep1 check; writes the environment lines, then the integrity call |
| `diag.out` | `diag-20261212a/diag.out` | 13:33:24 | `45ec6ab50f6b12143e39ccae0378deceaa60be014113e4fcac6d860405a43d97` | first run: `DIAG_FAIL ModuleNotFoundError \| No module named 'r1'` (failed before any check ran) |
| `diag.out.b` | `diag-20261212a/diag.out.b` | 13:35:15 | `e4562d7e171a4e9033472884a9b2de00361ab6dc4b65c005d0dc159b7d03a397` | second run: `DIAG_PASS e28bee5e…`; counts duplicates 3274 / eligible 1725 / noops 0; label block `cdae9c3f…`; evaluation block `297fed47…`; proposals `b713c423…`; `elapsed_s 94.9`; `EXIT=0` |
| `scene_absent.txt` | `diag-20261212a/scene_absent.txt` | 13:36:31 | `2f9967f2a09515fabc9cf152234dbb9f39cfac7929f43322e0adb1ea225da8dd` | read-only absence capture for the attempt-1 scene |

`diag_sweep1_newroot.py` has no captured stdout in the preserved scene. Report 255 records that it ran,
passed the authority comparison and stopped in the v2-builder replay with
`RuntimeError: harness src not found …; set AR_HARNESS_ROOT`, wrapped as
`ValueError: the sealed v2 builder replay failed`; its exact stdout is not preserved and no pass is
claimed here. No rerun was performed. Its complete source is preserved here.

## attempt2/ — attempt-2 refusal diagnosis

| File | Host path | mtime (CET) | sha256 | What it is |
|---|---|---|---|---|
| `diag_sweep2.py` | `attempt2/diag_sweep2.py` | 19:40:18 | `e54fabcecd6253cf35f906991f0aa1cfe770eb4c4719e8ab473aec334b83d5ea` | direct `release_checks.sweep2_integrity` call with the corrected published execution root; mtime 18:40:18Z; stdout not preserved, no pass claimed; no rerun |
| `diag_sweep2_legacy.py` | `attempt2/diag_sweep2_legacy.py` | 19:40:55 | `cf90d2ff93f5b4cef7a1f040b94cd3499c276112124b5ed3d6ef40a103693134` | direct call with the legacy 22-Nov audit root; mtime 18:40:55Z, 35 s before the accepted 18:41:30Z rerun; stdout not preserved, no pass claimed; no rerun |

The two attempt-2 scripts have no captured stdout in the preserved scene. Report 267 describes a
read-only diagnosis after the refusal, but the exact output of these two invocations was not saved and
cannot be recovered without a new diagnostic run. `diag_sweep2_legacy.py` was created at 19:40:55 CET
(18:40:55Z), 35 s before the accepted `sweep2` rerun started at 18:41:30Z; the record states the mtime
and claims no pass. Under the stricter STOP rule (any refusal, including
an invocation error, is a STOP; no diagnostics on raw blocks outside `release()` without a card line) no
rerun was performed. Their complete sources are preserved here so the exact calls are recoverable.

## Provenance and verification

The copies were taken with read-only `cat` over SSH on 12 Dec 2026 and hashed locally; the host hashes
in the table were computed on deepthought with `sha256sum` and match the local copies. `SHA256SUMS`
covers every file in this directory. The attempt-2 sources are also present in
`reports/20261212-267-test-release-complete/evidence/` with the same hashes; this addendum adds the
attempt-1 scripts and all preserved outputs. The release record cites this addendum.
