# Independent review — Paper C (b) roster reissue `compute/20261201-02`

Reviewer: independent reviewer (not the author). Review date: 2026-12-01.
Scope: execution metadata only (timestamps, rc, forward status, paths, hashes). No root,
analysis or measurement was re-run; no measurement value was read or interpreted.

| Item | Value |
|---|---|
| Reviewed deliverable branch | `compute-20261201-02-paperc-b-roster` |
| Reviewed tip | `71581109349ab63deb154f84800f8ae7160e1dfe` |
| Base | `origin/main` `3db9df1aca4f4ba90b2448c4000108cc40fadc11` |
| Review branch | `compute-20261201-02-paperc-b-roster-review` |
| Review worktree | separate worktree off the reviewed tip; deliverable branch not modified |
| Host checks | read-only SSH to `deepthought` (`ls`, `stat`, `sha256sum`, `sha256sum -c`, `ps`, `ss`, marker extraction); nothing started/stopped/edited |

## Checks run and exact results

### 1. Report manifest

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

12/12 listed files pass; exit 0. `SHA256SUMS` has exactly 12 entries and does not
list itself.

### 2. Signed note and spec on the base tree

Computed from `3db9df1ac` (`git show 3db9df1ac:<path> | sha256sum`):

| Object | sha256 |
|---|---|
| `docs/r1/authorizations/paperc_measure_b_20261127.md` | `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` |
| `docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_REISSUE_20261130.json` | `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f` |

Both match the record and `REATTEMPT.json` exactly. The signed note's key block binds that
spec digest and says a lost forward is an infrastructure re-attempt of the root under the
signed route. `3db9df1ac` is an ancestor of the reviewed tip; the deliverable adds only the
13 report files (all `A`).

### 3. Timestamps, roster completion and per-root forward check

From `roster_markers.txt` and `PER_ROOT_FORWARD_CHECK.txt`:

| Claim | Result |
|---|---|
| `REATTEMPT_START` | `2026-12-01T04:26:50Z` — match |
| `ROSTER_START` | `2026-12-01T04:26:50Z` — match |
| First root start | `2026-12-01T04:26:51Z` — match |
| First successful proposer POST 200 | `2026-12-01T04:27:02Z` — match |
| `ROSTER_DONE` | `2026-12-01T05:25:02Z` — match |
| Roots present | 12 starts and 12 dones, exactly `digits_mlp:62000–62005` + `tabular_mlp:62006–62011`; none missing/duplicated |
| rc | all 12 `rc=0` |
| First POST 200 after each root start | 11–12 s for every root (min 11, max 12; all within 15 s) |

The `RECORD.md` 12-row table matches `PER_ROOT_FORWARD_CHECK.txt` and
`roster_markers.txt` exactly (start, first 200, done, rc).

Independent host derivation (read-only; only marker and HTTP-request lines parsed) from
`/ceph/dwong/paperc_measure_b_20261201/roster_reattempt1.log` reproduced all 12 rows,
including every start/first-200/done/rc and the same 11–12 s deltas. The first 200 POST
for every root is `http://127.0.0.1:18095/v1/chat/completions` with status
`HTTP/1.1 200 OK`. The reattempt log contains 12 `ROOT_START`, 12 `ROOT_DONE`, one
`REATTEMPT_START`, one `ROSTER_START`, one `ROSTER_DONE`, zero `ROSTER_ABORT`, and zero
non-200 HTTP responses among 240 HTTP 200 responses.

### 4. Seal evidence

| Check | Result |
|---|---|
| `SEALROOT_SHA256SUMS.txt` entries | 14 (14 unique paths, 14 unique hashes) |
| Cover | 12 canonical `__s<seed>.tar` names for 62000–62011 (the 62000 one is the failed tar), plus `digits_mlp__s62000.STOP.json`, plus `digits_mlp__s62000.reattempt-20261201T0423Z.tar` |
| `SEAL_VERIFY.txt` | 14 lines, all `: OK`; paths exactly match the manifest order |
| Host `sha256sum -c /ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/SHA256SUMS.txt` | 14/14 `OK`, exit 0 |
| Committed manifest vs host manifest | byte-identical, sha256 `a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0` |

Hashes cited in the record match: failed 62000 tar
`a70f36f9f3029ebac640757cd312dc62b81ef4c0428a6e3a6c8638b6a7f5e6f3`; its STOP
`f7b2d88aa6666124bc7323a73ec98e5209db4707b3fdbef44644b869e1da9e61`; reattempt tar
`533f2811c642c5cb68f72fb46fdaad82f7c9dc7498140ebc69c7627090063138`. The canonical
`digits_mlp__s62000.tar` is the failed tar (same `a70f36…` hash); the completed 62000
root is the `.reattempt-20261201T0423Z.tar`. Host mtimes: failed tar `04:23:40Z`,
reattempt tar `04:30:01Z` (record: re-seal `04:30:01Z`), manifest `05:25:02Z` (record:
`ROSTER_DONE 05:25:02Z`). The failed tar and STOP are also present under the seal
`_infra/20261201T0423Z/` with the same hashes.

### 5. Lost-forward account

Read-only host checks:

- `/ceph/dwong/paperc_measure_b_20261201/roster_20261201.log`:
  `ROOT_START node=digits_mlp seed=62000 utc=2026-12-01T04:04:36Z`;
  `ROOT_DONE ... rc=1 utc=2026-12-01T04:23:40Z`; `ROSTER_ABORT ... rc=1 utc=2026-12-01T04:23:40Z`;
  `openai.APIConnectionError: Connection error.`
- `_infra/20261201T0423Z/digits_mlp__s62000.STOP.json`:
  `{"class": "APIConnectionError", "message": "Connection error."}`
- `ps -o pid=,lstart=,args= -p 2942266,2942268`:
  both `Tue Dec  1 05:25:07 2026` local (CET, UTC+1) = `2026-12-01T04:25:07Z`;
  `ss -ltnp` shows `127.0.0.1:18095` listening.

`REATTEMPT.json` says `forward_restored.utc = 2026-12-01T04:27:00Z`, which is later
than the driver start (04:26:50Z) and first root start (04:26:51Z). `FORWARD_TIMELINE.json`
records the observed session start `04:25:07Z` and the discrepancy explicitly; `RECORD.md`
lines 51–55 also state it and say `REATTEMPT.json` is retained unedited. The discrepancy is
not hidden or rewritten. The observed `-R` session start and the first chat-completions
200 at 04:27:02Z show the forward was live before the first root used it.

Preservation caveat (see F1): the failed out and scratch are preserved, but not under the
`/ceph/srv/...` path named in `RECORD.md`. Host paths found:
`/ceph/dwong/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/out/digits_mlp__s62000`
(5 files) and `.../scratch/digits_mlp__s62000` (5 files). `REATTEMPT.json`'s
`preserved.scratch` path under `/tmp/.../_infra/...` does not exist; the scratch was
relocated into the `/ceph/dwong/.../_infra/...` tree.

### 6. Forward watch

`forward_watch.log` has 95 lines: 94 consecutive `200` samples then one terminal
`DRIVER_GONE` line. First sample `2026-12-01T04:53:08Z`, terminal
`2026-12-01T05:25:09Z`, intervals 20–21 s (median 20 s), monotonic, no non-200 sample
before `DRIVER_GONE`. This matches the record. The watch starts at 04:53:08Z, so roots
62000–62005 (and part of 62006) predate it; the record explicitly says those rely on the
driver's own first POST 200, and section 3 verifies those first 200s at 11–12 s after
each start. That is acceptable coverage for the claim made.

### 7. No measurement values / no full log committed

- The review commit adds only `REVIEW.md`; the deliverable adds 13 files (31,110 bytes
  total), all metadata/provenance. No full roster log is tracked. `git ls-files` shows
  only `roster_reattempt1.log.sha256`, and that file contains only the hash plus a host
  path note.
- `roster_markers.txt` is metadata-only (starts/dones/roster markers, rc). The
  `per_root_forward_check.py` projection reads only `ROOT_START`/`ROOT_DONE`/POST-200
  lines and emits start/first-200/done/rc; no per-trial result field is emitted.
- Scan of the report directory found no metric tokens or float-looking values (the only
  `f1` matches are `cut -d' ' -f1` in `RUN_DRIVER_REATTEMPT.sh`). No result values are
  committed.
- Host full-log sha256 `ef1a1f8a5c8f6c002daf0397725b7f4f0424c987cc883d391d3f1d9848d649c6`
  matches the committed `roster_reattempt1.log.sha256` exactly (397,143 bytes on host).

### 8. Host cross-checks (read-only)

| Host object | sha256 | Committed counterpart |
|---|---|---|
| `/ceph/srv/.../20261130T1235Z-a02/SHA256SUMS.txt` | `a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0` | identical to `SEALROOT_SHA256SUMS.txt` |
| `/ceph/dwong/paperc_measure_b_20261201/forward_watch.log` | `7dad0c4f496d45ac8a8f20414461a4b72c0264930c2be117d7b4c48114ee5810` | identical to `forward_watch.log` |
| `/ceph/dwong/paperc_measure_b_20261201/per_root_forward_check.py` | `c7e7b5b3bfd83d8141652c5344f8dd71784efd7d4bf6c6d19e3a4642bfab453f` | identical to `per_root_forward_check.py` |
| `/ceph/dwong/paperc_measure_b_20261201/RUN_DRIVER_REATTEMPT.sh` | `27a209c8819496e688a880ac4b7a329f53d344d8092dae5c818581ac4dff4da4` | identical to `RUN_DRIVER_REATTEMPT.sh` |
| seal `_infra/.../REATTEMPT.json` | `47ce3beb33598ca1ebf2b0b7b25a8145865675d5de09e9569d31422c2d49ac6b` | identical to `REATTEMPT.json` |
| seal `_infra/.../FORWARD_TIMELINE.json` | `a74ada61eaf0353a8ea61deee0928535412299e50e879c23074dfad5019e3ae0` | identical to `FORWARD_TIMELINE.json` |
| seal `_infra/.../PER_ROOT_FORWARD_CHECK.txt` | `ef7b861397a8fc0be7512ba7c5c375977157aa0a81a2c35f2dbd2be2542f865a` | identical to `PER_ROOT_FORWARD_CHECK_0502Z.txt` (the preserved mid-run build) |

## Findings

### F1 — MINOR (documentation: wrong preservation path; should be corrected)

`RECORD.md` lines 35–38 say the failed root's "out, scratch and seal are preserved under
`/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/`".
The seal tree at that path contains the failed tar, its STOP, and the report captures/manifest only;
the failed out and scratch are under the **run** `_infra` tree at
`/ceph/dwong/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/{out,scratch}/digits_mlp__s62000`
(5 files each). `REATTEMPT.json`'s `preserved.scratch` path
`/tmp/paperc_measure_b_20261130T1235Z-a02/_infra/20261201T0423Z/...` does not exist
(the scratch was relocated). The failed out/scratch trees are present, and the failed seal tar/STOP hashes are
correct; only the record's path text is wrong. Because `REATTEMPT.json` is explicitly
historical/unedited, correct the RECORD path and note the scratch relocation.

### F2 — MINOR (documentation: seal tally wording)

`RECORD.md` lines 89–91 say the manifest covers "the twelve completed-root tars plus, for
root 62000, the preserved failed tar, its STOP file and the re-attempt tar". Literally that
is 12 + 3 = 15, but the manifest has 14. The actual composition is 11 canonical completed
tars (62001–62011) + 1 completed 62000 re-attempt tar + 1 failed canonical 62000 tar + 1
STOP file. The next sentence ("the other eleven roots use their canonical …tar names")
shows the intended meaning; the entries and hashes themselves are consistent. Reword to
avoid double-counting the re-attempt tar.

### F3 — MINOR (documentation: watch line count)

`RECORD.md` lines 63–64 and 133 call `forward_watch.log` "95 samples". It is 95 **lines**:
94 `200` samples plus the terminal `DRIVER_GONE` line. All 94 samples are 200. Say
"94 samples plus `DRIVER_GONE`" or "95 lines".

### F4 — MINOR (clarity: pre-start nearest sample)

`PER_ROOT_FORWARD_CHECK.txt`'s `endpoint_near_start` column uses the watch sample nearest
to the root start by absolute time. For `tabular_mlp:62009` (start `05:10:34Z`) it prints
`200 @ 05:10:30Z (4s)` and for `tabular_mlp:62010` (start `05:14:39Z`) it prints
`200 @ 05:14:35Z (4s)`; both samples are **before** the start and the `(4s)` is an
unsigned distance (`per_root_forward_check.py`'s `abs()` nearest). This does not affect
the claimed first-POST-200 times (`05:10:46Z`, `05:14:51Z`, 12 s after start), which are
independently verified, but the column can be misread as a post-start latency. Make the
column say "nearest, signed" or pick the first sample at/after start.

### F5 — MINOR (reproducibility nit)

`per_root_forward_check.py` writes `OUT` to the seal `_infra` mid-run path
`/ceph/srv/.../_infra/20261201T0423Z/PER_ROOT_FORWARD_CHECK.txt`; on the host that file is
the preserved 05:02Z mid-run build (`ef7b86…`, identical to
`PER_ROOT_FORWARD_CHECK_0502Z.txt`). Running the committed script as-is would overwrite
that provenance file and would not regenerate the committed completed 12-root
`PER_ROOT_FORWARD_CHECK.txt` without changing `OUT`. The record's Captures table notes the
output path, but the rebuild invocation/override is not committed. Minor provenance nit.

## Assessment

The core execution claims verify: 12/12 roots `rc=0`, every root's first proposer POST 200
within 15 s (11–12 s), `ROSTER_DONE` at `05:25:02Z`, seal 14/14 on the host, signed note
and spec hashes exact, lost-forward discrepancy disclosed and not rewritten, watch all-200
then `DRIVER_GONE`, and no measurement values or full roster log committed. The findings
above are documentation/path/count/naming issues; none changes the execution result or the
seal. They should be corrected in a follow-up edit, not treated as blocking.

FINAL VERDICT: ACCEPTED WITH MINORS @ 71581109349ab63deb154f84800f8ae7160e1dfe
