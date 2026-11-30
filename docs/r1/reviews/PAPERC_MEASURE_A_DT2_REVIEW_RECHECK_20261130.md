# Re-check — Paper C (a) deepthought2 runtime/timing (`compute/20261130-12`, items 1–2)

**Reviewed tip:** `a7d5527a36cebf0e5344766f756a9b147e299039` (supersedes `82a607f3648027107215b3b1adf2f5f3cec38511`)
**Base:** `origin/main` `1746c12a61e9e03b82af3473646bcfd5290830c3`
**Prior review:** `docs/r1/reviews/PAPERC_MEASURE_A_DT2_REVIEW_20261130.md` at
`c0c82bb9f4575201b479d7861b3f23896b2defab` (sha256
`e9b1198d16f77a1f93cc35bd287f237c5bba6cecb7e1f1dc5c831234ceca24d0`)
**Task:** `compute/20261130-12` items 1–2 — runtime/timing attestation and handoff; item 3
(relaunch) not done.
**Reviewer:** the same independent subagent (`review-dt2-12`); I did not write the record. Read-only
on deepthought2 (`ls`, `cat`, `sha256sum`, `diff`, `find`, `stat`, `git status`, `git rev-parse`,
`sha256sum -c`, `lscpu`); no relaunch, no audit, no push, no write to the deliverable branch or the
sealed scene. This re-check adds only this file to the review branch.

**Result:** F1 is closed and F2–F7 are closed or closed in substance. The new §4.1 evidence is real
and matches the live files. The remaining issues are wording/precision residuals (F4, F6, F8–F11);
none changes the attestation result or the retry set.

## What changed at the new tip

`git diff --name-status 82a607f36 a7d5527a` is exactly:

- `M docs/r1/reports/paperc_measure_a_dt2_20261130/RECORD.md`
- `A .../captures/timing.out`
- `A .../captures/extra_timing.out`
- `A .../captures/extra_timing.err`
- `A .../captures/extra_timing.py`

No other path changed; `attest_timing.py`, `RUNTIME.json`, `build_runtime.py`, `build.stderr`,
`runtime_identity.txt`, `worker_runtime_check.*` and `commands.sh` are byte-unchanged from the
previous tip. The new `RECORD.md` is `281c7e4c12af30c3db08922cdbc624ff84fc1aa17fdd844ce3fc400a5df28eae`.

## Disposition of the prior findings

**F1 (material, missing `captures/timing.out`) — closed.** Both raw timing files are now tracked
(`git ls-files` shows them; `git check-ignore` no longer matters for the committed blobs). The
committed bytes equal the live files:

| File | Committed sha256 | Live sha256 | Size |
|---|---|---|---|
| `captures/timing.out` | `4de7c10993accf6f2c8beea092bc68b1e55f919d2b08bc5e79f53373a40a2ef0` | same | 4,148 B |
| `captures/extra_timing.out` | `37f6a58382d5a6191b9be6aea63ec35d7390f0f14b56a6e6b2d9f9962dc36ac3` | same | 674 B |
| `captures/extra_timing.py` | `0274994485a270b0b0b4e7dec2e1d5bf578d3f5b0644184be956d73f1b0be657` | same | 3,260 B |
| `captures/extra_timing.err` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | same | 0 B |

The live directory is `/ceph/dwong/paperc_measure_a_20261130/dt2_attest_20261130/`; the committed
`timing.out` still has the six timing rows, `host_record`, `post_timing` and `summary` that match
RECORD §4 (walls 33.5363/0.7730/0.7672/0.7310/0.7347/0.7222 s; rc 0; no timeouts;
`changed_files` false; finite metrics; max 33.5363 s).

**F2 (NUMA split / spare arithmetic) — closed.** The 64-CPU selection is now correctly
`36 node-0 / 28 node-1` (`lscpu`: node 0 `0-31,64-95`, node 1 `32-63,96-127`). The 63-CPU set is the
64 selection minus CPU 86 (node-0), so it is `35 node-0 / 28 node-1`; I verified the 63 values are
unique, sorted, exclude 86, and equal `set(64-set) - {86}`. The arithmetic is corrected:
63 − 16 = 47 free including the 10-CPU reserve; 37 actually spare.

**F3 (selection time / snapshot labelling) — closed.** §3 now says the `/proc/stat` sample was at
`2026-11-30T10:08:25Z` (matching `timing.out` `host_record.generated_utc`), and §1 labels the
`2026-11-30T10:09:53Z` co-tenant list as a separate read. The PSR 121 vs PSR 56 difference between
the two snapshots is no longer presented as one snapshot.

**F4 (label/test and changed-files wording) — closed, with two small residuals.** §4 now says "No
Paper B B.2 label/test partition was read", and §6 discloses that the node's own `benchmark.py`
builds an internal digits train/val/test split and computes a test score, while the worker prints
and journals only `val_score`. The table column is now "`train.py` changed" and §4 says "zero
changes to the plan's editable `train.py`". Residuals: the top Result still says "zero changed
files" (line 12), which is the same overbroad phrasing F4 flagged; and §6's "no such value is used
here as evidence" is ambiguous — the `val_score` is used in the table, while the intended meaning is
that the internal test score is not used. Reword both.

**F5 (first-run outlier / sequential timing) — closed.** §4 now says the outlier's cause is not
established, that the two host samples are different reads, and that the 16-worker claim rests on
the 18× margin and the 63-CPU capacity, not a 16-way concurrent run. The 33.5363 s maximum is still
used conservatively.

**F6 ((b) single-root thread-cap question) — closed in substance.** §7.3 now states that (b)'s
single-root workers need the same four caps because one `train.py` still opens the default
multi-thread BLAS/OpenMP pools, and that the (b) note's worker environment must set them. Residual:
the literal card instruction was to fold this into `compute/20261130-11`'s report; that branch is
unchanged (the new commit touches only the DT2 report), so the coordinator still has to carry the
sentence there. Also, "Paper C (b) is unaffected" in the same paragraph sits awkwardly next to the
statement that its worker environment must change; say "(b)'s plan/registry is unaffected; its
worker environment needs the caps".

**F7 (harness "clean") — closed.** §1 now says the paper checkout is "tracked-clean" and the harness
is "tracked-clean (pre-existing untracked OpenML caches and the paper's table artifact are outside
the tracked check)". This matches the audit's `--untracked-files=no` convention and the observed
untracked items.

## The new §4.1 evidence

I verified the new extra timings independently:

- The two configs are plan configs for `digits_mlp`: `7ba638eec5f3a6a157df` has `HIDDEN_UNITS=2048`
  and `a3a35a8d16eae08ffbe1` has `HIDDEN_UNITS=4096`; both are in root `digits_mlp__s114`, whose
  `audit_seeds` include `10900010`. The 1024-unit config `16381fb97f80fbd5bf65` is in
  `digits_mlp__s104` (seed 10900000) and also in several other roots.
- `extra_timing.out` (live = committed, hash above) has the two rows: `7ba638…` 1.9362 s, rc 0,
  `timed_out` false, `changed_files` false, metric 0.97493; `a3a35a…` 2.9560 s, rc 0, false, false,
  metric 0.977716. This matches §4.1 exactly.
- `extra_timing.py` uses the plan config, seed 10900010, all four thread caps, `taskset`, a 600 s
  guard, the harness node copied to `/tmp/paperc_dt2_extra_timing_20261130T1120Z` (outside the
  attempt tree), and `PYTHONDONTWRITEBYTECODE=1`; it reads the plan (read-only), not the attempt
  journals or labels.
- The sealed scene is unchanged after the extra timings: 0 files under
  `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01` are newer than the 11:14 local start;
  `sha256sum -c SHA256SUMS.txt` is OK; `SEAL_STATUS.json` `11647d82…`, `SHA256SUMS.txt`
  `f42e63af…` and `out/STOP.json` `3a1a6e58…` still match the `compute/20261130-11` stop record.
- The paper checkout is still `9f8edcc1…` clean and the harness still `6adf3859…` tracked-clean.

This does close the gap the `compute/20261130-11` review's F2 identified for the 2048/4096 configs:
their a01 600 s walls are not task time. The 1024-unit config already had a replay series in the
sealed journals (see F9 below), so the three-config picture is now fully covered.

## New findings on the re-check tip

**F8 — minor (unverified CPU attribution).** §3 says the 63-CPU set is the 64 selection minus CPU
`86`, "which the post-timing sample found at 81.7 %". The captured `post_timing` record only has
`chosen_max_busy_pct: 81.667`, `chosen_mean_busy_pct: 2.083` and `loadavg`; it does **not** identify
which CPU was busy. The 63-set mean/max are also not separately recorded — the 1.39 % / 1.80 %
figures are the 64-selection aggregates. The choice of 86 is valid (any one CPU can be dropped to
make 63), but the record should either add the per-CPU sample that identifies 86 or say "one chosen
CPU (not recorded) was at 81.7 %; CPU 86 was dropped to make the 63 set". This does not affect the
set's validity or the dispatch re-sample.

**F9 — minor (sealed-journal description).** §4.1 says the STOP's three failed rows — the 1024-unit
`16381…` and the two other configs — each have "one failed row and no same-config replay in the
sealed journals". That is true for `7ba638…` and `a3a35a…` (one failed row each, no replay), but not
for `16381…`: the sealed journals contain one failed `16381` row (seed 10900000, 600.271 s) plus 10
successful `16381` replay rows at seeds 10900010–10900019, with walls 560.395 → 4.45 s. Reword to
say the two 2048/4096 configs are the ones with no same-config replay; the 1024 config's replay
series is actually further support for the contention explanation, so it is worth citing.

**F10 — informational (64-vs-63 timing extrapolation; reproduction script).** §3 says "the six
timings below were taken on the 64-CPU selection (including 86); dropping one CPU cannot change
their conservative maximum." The six timings are indeed on the 64 set, but the retry set is 63; the
defensible statement is that the 33.5363 s maximum is a conservative bound from a superset with an
18× margin and 37 spare CPUs, not that dropping one CPU cannot change a future run's maximum. Also,
`commands.sh` still runs only `attest_timing.py`; it does not run `extra_timing.py`, so it does not
reproduce §4.1. Add the one-line extra-timing invocation if `commands.sh` is meant to cover the
whole record.

**F11 — informational (residual F4 wording).** The top Result's "zero changed files" and §6's "no
such value is used here as evidence" should be aligned with the corrected table/§4 wording: say
"zero changes to the plan's editable `train.py`" and "the internal test score is not used as
evidence". These are the only remains of F4.

## Scope

No relaunch, no attempt tree, no sealed-file write, no audit, no push. The new tip adds only report
files; the sealed scene, paper checkout and harness are unchanged; the extra timings read the plan
and the harness only and emit only `val_score`. The runtime attestation, the six original timings,
the 63-CPU set, the sealed-scene hashes and the handoff/re-render reasoning remain as verified in
the prior review.

## Assessment

The material defect (F1) is fixed: both raw timing files are committed and byte-identical to the
live evidence. F2, F3, F5 and F7 are fully closed; F4 and F6 are closed in substance with small
wording residuals; the new §4.1 data is real, matches the record, and closes the 2048/4096 gap.
The new residuals (F8–F11) are precision/wording issues, not new evidence defects: the 63-CPU set
is valid, the six timings are unchanged, the extra timings are correct, and the sealed scene is
untouched. No re-run or remote write is needed to correct them.

Verdict: ACCEPTED WITH MINORS
