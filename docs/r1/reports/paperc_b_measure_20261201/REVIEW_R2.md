# Independent review R2 — Paper C (b) roster reissue `compute/20261201-02`

Reviewer: independent reviewer (not the author). Review date: 2026-12-01.
Scope: metadata-only re-check of the F1–F5 fixes. No root, analysis or measurement was
re-run; no measurement value was read or interpreted. Host access was read-only.

| Item | Value |
|---|---|
| Deliverable branch | `compute-20261201-02-paperc-b-roster` |
| Fix tip under review | `d7f7403ad9a7c0ae4c4da7fd71919bff9bd8e1be` |
| Prior reviewed tip | `71581109349ab63deb154f84800f8ae7160e1dfe` |
| Base | `origin/main` `3db9df1aca4f4ba90b2448c4000108cc40fadc11` |
| R2 review branch | `compute-20261201-02-paperc-b-roster-review-r2` |
| R2 worktree | separate worktree off `d7f7403ad`; deliverable branch not modified |

## Fix-commit scope

`git diff --name-status 7158110..d7f7403` shows exactly two changed files:

```
M  docs/r1/reports/paperc_b_measure_20261201/RECORD.md
M  docs/r1/reports/paperc_b_measure_20261201/SHA256SUMS
```

No evidence file, seal, log, driver or measurement output changed. The only hash change
is the `RECORD.md` entry in `SHA256SUMS`:
`554ffd1b…` → `b223f6aff28388342136f2c5f003e0aecf75629aa60aac09ddb3a794468b71e9`.

## Manifest re-check

In `docs/r1/reports/paperc_b_measure_20261201/`:

```
sha256sum -c SHA256SUMS
FORWARD_TIMELINE.json: OK
forward_watch.log: OK
PER_ROOT_FORWARD_CHECK_0502Z.txt: OK
per_root_forward_check.py: OK
PER_ROOT_FORWARD_CHECK.txt: OK
REATTEMPT.json: OK
RECORD.md: OK
roster_markers.txt: OK
roster_reattempt1.log.sha256: OK
RUN_DRIVER_REATTEMPT.sh: OK
SEAL_VERIFY.txt: OK
SEALROOT_SHA256SUMS.txt: OK
```

12/12 OK, exit 0. `RECORD.md` hashes to the new manifest value `b223f6…`. All other
report-file hashes are unchanged from the prior review, including
`SEALROOT_SHA256SUMS.txt` `a1d1bc…`, `SEAL_VERIFY.txt` `318b18…`, `forward_watch.log`
`7dad0c…`, `PER_ROOT_FORWARD_CHECK.txt` `77341e…`, and
`roster_reattempt1.log.sha256` `387fbc…`.

## F1–F5 re-check

### F1 — RESOLVED (preservation paths)

RECORD lines 35–40 now say the failed `out`/`scratch` are under
`/ceph/dwong/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/{out,scratch}/digits_mlp__s62000`
and the seal copy under
`/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/`.

Read-only host check: both directories exist
(`.../out/digits_mlp__s62000`, 5 files; `.../scratch/digits_mlp__s62000`, 5 files), and the
seal `_infra` copy exists. `REATTEMPT.json` remains explicitly historical/unedited; its
old `/tmp/.../_infra/...` `preserved.scratch` path is stale, but RECORD now states the
current path. No evidence was lost or moved by the fix.

### F2 — RESOLVED (seal tally)

RECORD lines 97–100 now say the 14 entries are **11** canonical completed-root tars
(62001–62011) + the 62000 re-attempt tar + the preserved failed 62000 tar + its STOP
file. 11 + 1 + 1 + 1 = 14, matching the manifest. The manifest still has 12 canonical
`__s<seed>.tar` names (62000 is the failed tar), one
`62000.reattempt-20261201T0423Z.tar`, and one `62000.STOP.json`; 14 unique entries.

### F3 — RESOLVED (watch line count)

RECORD lines 65–66 now say `forward_watch.log` has **95 lines = 94 `200` samples + the
terminal `DRIVER_GONE`**. Host check confirms 95 lines, 94 `200` samples, terminal
`2026-12-01T05:25:09Z DRIVER_GONE`.

### F4 — RESOLVED (nearest-sample column)

RECORD lines 87–90 now state that `endpoint_near_start` is the nearest watch sample by
absolute time, can fall a few seconds before the root start, and that `(4s)` is an
unsigned distance; `first_POST_200_utc` is authoritative. This matches the implementation
(`per_root_forward_check.py` uses `abs()` nearest) and the two pre-start examples at
62009/62010. The authoritative first-200 times remain `05:10:46Z` and `05:14:51Z`.

### F5 — RESOLVED (script `OUT` provenance)

The Captures table now records that `per_root_forward_check.py`'s `OUT` is the preserved
mid-run `_infra` path and that the completed 12-root file used the same logic with `OUT`
set to the completed output. The committed completed file is unchanged (`77341e…`), so
this is a documentation-only clarification.

## Seal and invariant re-check

- Host `sha256sum -c /ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/SHA256SUMS.txt`:
  **14/14 OK**, exit 0. Manifest still
  `a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0`.
- Seal composition unchanged: 12 canonical tars for 62000–62011, the 62000 re-attempt
  tar, and the 62000 STOP file. Failed tar `a70f36…`, STOP `f7b2d8…`, re-attempt tar
  `533f28…`.
- Signed note/spec hashes on base remain
  `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` and
  `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f`.
- No measurement values were added; `RECORD.md` edits are execution metadata only. The
  full roster log remains uncommitted (only its sha256 `ef1a1f…` and the metadata marker
  extraction).
- The r2 review commit adds only `REVIEW_R2.md`; the reviewed deliverable adds only the
  `RECORD.md` + `SHA256SUMS` fix on top of `7158110`.

## Findings

No new findings. F1–F5 are all addressed, and the fix changed only the two documentation
files claimed. The core execution claims and the 14/14 seal remain verified.

FINAL VERDICT: ACCEPTED @ d7f7403ad9a7c0ae4c4da7fd71919bff9bd8e1be
