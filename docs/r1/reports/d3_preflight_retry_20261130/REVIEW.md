# Independent review — `compute/20261130-02b` D.3 HTCondor preflight retry

**Reviewer:** `d3-preflight-review` (independent reviewer; I did not author this deliverable).
**Review date:** 2026-11-30, UTC.
**Deliverable tip reviewed:** `bdb4763c012d3d81690573f37f25e76ea5128e84`
(`compute-20261130-02b-d3-preflight-retry`).
**Base:** `origin/main` `e42e2c2c80b5598bad71527b8b073604ff35ed10`.
**Review branch:** `compute-20261130-02b-d3-preflight-retry-review`, created from the deliverable
tip. Only this `REVIEW.md` is added on the review branch; the deliverable branch and `main` were not
modified.

## Independence statement

I did not write this deliverable. I created a fresh worktree at the deliverable tip, read the record,
the fixed script, both JDLs and every capture, and independently re-derived the shell behaviour and
the remote state. All scheduler access was read-only (`condor_q`, `condor_history`,
`condor_config_val`, `-better-analyze`); I did not cancel, hold, edit or resubmit any job, and I did
not touch the other user's running job on the schedd. I wrote files only inside the review worktree,
and pushed only the review branch.

## Checks performed

| # | Check | Method | Result |
|---|---|---|---|
| 1 | Failure cause of `760180` | read remote `handback/preflight.log`, `handback/job-ad.txt`, `handback/exit_status.txt`, `preflight.out`, `preflight_a100.log`; reproduce the `set -e`/`pipefail` assignment | **CONFIRMED** (see below) |
| 2 | `set -euo pipefail; X=$(grep nomatch \| head -1)` semantics | local bash 3.2 test with the captured 5-line ad | exits **1**, does not reach the next line |
| 3 | Fixed script syntax | `bash -n docs/r1/reports/d3_preflight_retry_20261130/preflight.sh` | **OK** |
| 4 | Fixed script vs original | `diff -u captures/attempt_760180/preflight.sh preflight.sh` | only the job-ad/fallback block changed; GPU/name/cap/input/torch checks are byte-identical |
| 5 | Sole-visible-GPU fallback safety | extracted the verbatim fixed block (lines 21–41) and ran 7 cases under the remote `bash 4.4.20` with a stubbed `nvidia-smi` | 0, 2 and 8 visible GPUs → `exit 2`; exactly 1 → proceeds; ad present but no `AssignedGPUs` + 0 visible → `exit 2`; `CUDA_VISIBLE_DEVICES` set → proceeds with it |
| 6 | `_CONDOR_JOB_AD` unset | same matrix, ad unset | prints warning, `ASSIGNED=""`, then requires `CUDA_VISIBLE_DEVICES` **or exactly one visible GPU**; no-GPU-identity path exits 2 |
| 7 | Retry JDL shape | read `preflight_v100s.jdl`; compare with remote submit dir | v2.2 digest `49dd9900…5949`, V100S target, 1 GPU, 4 CPUs/32 GB/20 GB, four inputs, `+PaperBKey = "d3-preflight-v100s-20261130-b"` |
| 8 | `760181` distinct from `760180` | `condor_q 760181`, `condor_history 760180`, queue scan for the key | separate cluster; `760180` is history `JobStatus=4`; only `760181` carries the key; `760181` **Idle** |
| 9 | Record does not claim a result | read `RECORD.md` | it says Idle at 05:32Z and gives forward-looking next steps; no completed-preflight claim |
| 10 | Script / JDL hashes | `shasum -a 256` | `preflight.sh` = `8cfdae56…f725`; `preflight_v100s.jdl` = `4e9947f6…2bbb` — **both match the record** |
| 11 | Captures manifest | `shasum -a 256 -c captures/SHA256SUMS.txt` from the record dir | **15 OK, 3 FAILED open or read** (M1) |
| 12 | Missing manifest entries on the remote | `sha256sum` in `/work/dwong/gridka_route_20261130/preflight/` | the three files exist there and hash **exactly** to the manifest values |
| 13 | `760180` exit / handback / image hash | remote handback + `condor_history` | exit **1**; five handback files present; `/opt/r1/VERSIONS.txt` = `aaa1a304…117a`; `VERSIONS.sha256` agrees |
| 14 | Scope | inspect inputs and script reads; branch refs | inputs are non-sealed config/spec/predecl and hash-match `PREFLIGHT_INPUTS.sha256`; script reads no sealed data; no request widening; `origin/main` still `e42e2c2c8…` |

### Cause confirmation (check 1)

The remote `handback/preflight.log` and `preflight.out` both stop immediately after:

```
=== job ad request/identity ===
RequestCpus = 4
RequestDisk = 20000000
RequestGPUs = 1
RequestMemory = 32000
RequestWalltime = 4000
```

`handback/job-ad.txt` is exactly those five request lines: there is **no** `AssignedGPUs`,
`CUDA_VISIBLE_DEVICES`, `NVIDIA_VISIBLE_DEVICES` or `Machine` line. The next line the original script
would have printed (`assigned_gpu_from_ad=…`) is absent, and `handback/exit_status.txt` is `1`.
The local reproduction exits 1 at the same assignment. The record's diagnosis — the
`ASSIGNED=$(grep … AssignedGPUs …)` assignment failing under `set -euo pipefail` because the
in-container `_CONDOR_JOB_AD` carries only request fields — is **correct and not an inference**.

## Observed vs claimed

| Claim in `RECORD.md` | Observation |
|---|---|
| `760180` matched A100 `c03-001-167`, exit 1 | confirmed: `LastRemoteHost = slot1_3@c03-001-167.gridka.de`, history `JobStatus=4`, `ExitCode=1`, A100-PCIE-40GB / cc 8.0 / driver 610.57.04 |
| Cause = request-only job ad + `grep` under `set -e` | confirmed (above) |
| `760180` submitted 01:34:16Z, started 06:14:18Z, terminated 06:17:35Z | times are local CET mislabeled `Z`; true UTC is 00:34:16Z, 05:14:18Z, 05:17:35Z (M2) |
| `760180` walltime 4000 | ad has `RequestWalltime=4000`; JDL's `+RequestWalltime=3600` survives as `RequestWalltime_RAW=3600` (pool normalisation, M3) |
| Fixed script keeps exactly-one-GPU / name / cap / input-hash / torch checks | confirmed: those lines are byte-identical to the original |
| Fallback accepts only the sole visible GPU; 0 or >1 is a STOP | confirmed by the 7-case matrix |
| `760181` submitted 05:27:52Z, v2.2, V100S, 1 GPU, key `…-b`, Idle at 05:32Z | confirmed; id **Idle** at 05:33:26Z, 05:35:30Z and 05:36:47Z; `QDate=1796016472` = 05:27:52Z |
| No duplicate of an active job | confirmed: only `760181` has the key; `760180` is not in the queue |
| Hashes `8cfdae56…` and `4e9947f6…` | confirmed |
| `VERSIONS.txt` = `aaa1a304…` | confirmed on the remote and in the capture |
| `captures/attempt_760180/` contains `preflight.out`, `preflight_a100.log`, `handback_preflight.log` | **not delivered in the branch** (M1); the files exist on the remote and hash-match the manifest |
| `760181` result | **none claimed and none exists**: still Idle at this read; no handback |

## Findings

### M1 — `SHA256SUMS.txt` lists three files that are not in the branch (must fix)

`captures/SHA256SUMS.txt` has 18 entries; `shasum -a 256 -c captures/SHA256SUMS.txt` (run from the
record directory, because the paths are relative to it) reports **15 OK and 3 `FAILED open or read`**:

```
captures/attempt_760180/handback_preflight.log: FAILED open or read
captures/attempt_760180/preflight_a100.log:     FAILED open or read
captures/attempt_760180/preflight.out:          FAILED open or read
```

All three are excluded by the repository `.gitignore` (`*.log` at line 3, `*.out` at line 4), so the
author's `git add` silently skipped them even though `RECORD.md` (lines 37–39) says they are captured.
The manifest is *factually* correct: on the remote submit directory the three files hash to exactly
the listed values (`4f99699b…`, `3a841ced…`, `9434848b…`). The defect is that the record is not
self-contained: the very log that shows where the script stopped is missing from the branch, and the
manifest cannot be verified as delivered.

Suggested fix (one of): force-add the three files (`git add -f`) or add a negation rule for this
record directory in `.gitignore`; then rerun the manifest. Alternatively, remove them from
`SHA256SUMS.txt` and soften the "Captured:" sentence. Also state the working directory for the check
(the manifest sits in `captures/` but its paths are relative to the record directory).
**Severity: minor (packaging/evidence completeness), not a factual error.**

### M2 — `760180` timestamps labelled `Z` are local CET (minor)

`RECORD.md` says submitted `01:34:16Z`, started `06:14:18Z`, terminated `06:17:35Z`. The HTCondor
log times are local CET (UTC+1): the schedd's clock read `06:33:45` local when `date -u` read
`05:33:05Z`. The epochs confirm the true UTC values:

- `JobStartDate = 1796015647` → **05:14:07Z** (transfer start; executing 05:14:18Z)
- finish `1796015855` → **05:17:35Z**
- the container's own `date -u` at script start is **05:17:34Z**, consistent with the 208 s slot-busy
  interval from 05:14:07Z.

The prior record (`d3_gridka_route_20261130/RECORD.md`) correctly gives the submit time as
`00:34:16Z`, which corroborates the one-hour offset. The retry time `05:27:52Z` is correctly
converted. Fix the three `760180` labels to UTC (or mark them local).

### M3 — walltime `3600` in the JDL, `4000` in the ad (observation, no action)

Both JDLs set `+RequestWalltime = 3600`, while both job ads report `RequestWalltime = 4000` and
`RequestWalltime_RAW = 3600`; this is pool normalisation, not an edit. The record's "walltime 4000"
for `760180` matches the effective ad value, so the record is not wrong, but a reader comparing the
captured JDL with the record may be confused. A one-line note would help.

### M4 — inherited weakness in the "exactly one assigned GPU" check (observation, no regression)

`gpu_count=$(nvidia-smi -i "$GPU_UUID" --query-gpu=uuid … | wc -l)` always returns 1 for a valid
device, so it does not by itself detect a job that sees several GPUs. This is **unchanged** from the
original script (not introduced by the fix); the meaningful guard on the fallback path is the
"exactly one visible GPU" count, which the matrix confirms. No change requested for this
engineering-only preflight.

### M5 — "flock TOpAS" descriptor (observation, no action)

`FLOCK_TO` on the schedd is `c03-001-140.gridka.de`, and the jobs carry `RemoteJob = true`; the ad
does not expose `FlockTo`/`RemotePool`, so the literal pool label "TOpAS" is not independently
confirmed. Harmless descriptor; the flock target is consistent with the better-analyze pool.

### M6 — better-analyze state moved (observation, no contradiction)

The record's 05:32Z read was "0 willing / 7 would match if drained". At my 05:33:26Z read
`-better-analyze -pool c03-001-140.gridka.de` returned "1 slots match and are willing to run",
"6 slots would match if drained", and "No successful match recorded", with the last failed match at
06:33:26 local (05:33:26Z). This is a dynamic queue, not a contradiction; `760181` remained Idle.

## Verdict

**ACCEPTED WITH MINORS.**

The engineering content is sound: the `760180` cause is correctly diagnosed from the captured log and
job ad, the fixed script is syntactically valid, changes only the job-ad/fallback block, preserves
every original check, and its sole-visible-GPU fallback exits 2 on zero or multiple visible GPUs and
cannot proceed without a GPU identity. The retry JDL matches the required v2.2/V100S/1-GPU/key shape
with no request widening, `760181` is a distinct attempt after `760180` finished, and the record does
not overclaim. M1 and M2 are record-keeping defects to correct in a follow-up; neither changes the
engineering conclusion.

## Pending result — explicitly not claimed

At my last scheduler read (**2026-11-30T05:36:47Z**) job **`760181.0` was still Idle**
(`JobStatus = 1`, `RemoteHost`/`LastRemoteHost` undefined) and `-better-analyze` had recorded **no
successful match**. No `handback/` exists for `760181`, and this review does **not** claim any
preflight result, GPU name/capability, torch/CUDA result or exit status for `760181`. The record
correctly treats it as pending; a future round must re-check it by exact ID and `PaperBKey` and must
not submit a duplicate while it is Idle.

## Re-check after minors (`0dffb16ba` → `c7611276`)

Re-checked the pushed deliverable tip `0dffb16ba8dc9a0ad699a363ddfaabae8acbb242` (parent
`bdb4763c0`) on 2026-11-30, UTC.

**Scope of the commit.** `git diff --name-status bdb4763c0 0dffb16ba` shows **only three added
files**, all under `docs/r1/reports/d3_preflight_retry_20261130/` (`handback_preflight.log`,
`preflight.out`, `preflight_a100.log`). Nothing outside the record directory was touched; no
deliverable code, JDL or script changed.

**M1 — RESOLVED on the pushed tip.** The three previously-missing captures are tracked at
`0dffb16ba`. Running `shasum -a 256 -c captures/SHA256SUMS.txt` from the record directory on that
tree verifies **18/18 entries OK**.

**M2 — NOT present in `0dffb16ba`.** The committed `RECORD.md` at the new tip is byte-identical to
`bdb4763c0`: it still says submitted `01:34:16Z`, started `06:14:18Z`, terminated `06:17:35Z`, and
has no CET/epoch note. The correct edits (00:34:16Z / 05:14:18Z / 05:17:35Z plus the CET/epoch note),
the M3 walltime note, the manifest working-directory note and the inherited-`gpu_count`/flock note
exist **only as uncommitted working-tree modifications** in the deliverable worktree
`.worktrees/d3-preflight-retry` at HEAD `0dffb16ba`: `git status` there shows modified `RECORD.md`
and modified `captures/SHA256SUMS.txt`. Their content is correct — the on-disk `RECORD.md` hashes to
`6c030f5c…fd118`, matching the uncommitted manifest entry, and the working-tree manifest check is
18/18 — but they are not committed or pushed, so the commit message overstates the pushed content.

**M3 / notes — see M2.** The `+RequestWalltime = 3600` → effective ad `RequestWalltime = 4000`
(`RequestWalltime_RAW = 3600`) note is accurate, but it too is only in the uncommitted diff.

**Verdict: unchanged — ACCEPTED WITH MINORS.** M1 is closed. M2 remains open on the pushed tip
(the `760180` timestamps are still local CET marked `Z`); the local fix is correct and needs only to
be committed and pushed together with its regenerated `SHA256SUMS.txt` entry. No engineering
conclusion changes.

**Pending result: still not claimed.** At this re-check (2026-11-30T05:38:37Z, still Idle at
05:39:04Z) `760181.0` was still **Idle** (`JobStatus = 1`, `RemoteHost`/`LastRemoteHost` undefined);
no handback and no preflight result exist for it.

### Final tip `c7611276`

Re-checked the final pushed deliverable tip `c7611276ca36be1a331b56ed6c137c4c464dde1c` (parent
`0dffb16ba`), 2026-11-30, UTC.

- **Diff scope.** `git diff --name-status 0dffb16ba c7611276` is exactly `RECORD.md` and
  `captures/SHA256SUMS.txt`; the full `bdb4763c0..c7611276` diff is those two files plus the three
  previously-missing logs — all under `docs/r1/reports/d3_preflight_retry_20261130/`. Nothing outside
  the record directory changed.
- **M2 — RESOLVED on the pushed tip.** `RECORD.md` now reads submitted `00:34:16Z`, started
  `05:14:18Z`, terminated `05:17:35Z`, with the CET/epoch note. The note's epochs are correct:
  `condor_history` gives `JobStartDate = 1796015647` (05:14:07Z) and
  `CompletionDate = 1796015855` (05:17:35Z).
- **M3 / notes — RESOLVED.** The `+RequestWalltime = 3600` → effective `RequestWalltime = 4000`
  (`RequestWalltime_RAW = 3600`) note is present, as are the manifest working-directory note, the
  inherited-`gpu_count` disclosure and the flock-label clarification.
- **Manifest — 18/18 OK.** `shasum -a 256 -c captures/SHA256SUMS.txt` from the record directory on
  `c7611276` verifies all 18 entries; `RECORD.md` hashes to `6c030f5c…fd118`, matching the manifest.

**Verdict: ACCEPTED** (upgraded from ACCEPTED WITH MINORS). M1, M2 and M3 are closed; the remaining
M4–M6 items were non-blocking observations and are now either disclosed in the record or inherent to
this engineering-only preflight. This accepts the record, the script fix and the retry submission —
it does **not** accept or claim any preflight result.

**Pending result: still not claimed.** At this final re-check (2026-11-30T05:39:52Z, still Idle at
05:40:23Z) `760181.0` was still **Idle** (`JobStatus = 1`, `RemoteHost`/`LastRemoteHost` undefined);
no handback and no preflight result exist for it.
