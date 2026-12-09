# D.3b terminal audit — completion and seal record (2026-12-09 22:14Z)

**Task.** `compute/20261208-01` (D.3b first priority), terminal-audit item under the
accepted C6 order, step 9. **Result: PASS. The audit exited `0`, `COMPLETE.json` reports
252 campaigns in 2 groups, and its own seal verifies 6,298 / 6,298 with 0 failures.**
There is no `STOP.json` and no `CAPACITY.json`. This record reports the seal for the
independent audit-seal review. `finish` and the later analysis steps are **not** started.

No metric or outcome value was read or published in this record or its captures: the
captures carry paths, counts, hashes, cotenancy metadata and the launcher's own
`AUDIT_*` lines only.

## Identity and launch

| Field | Value |
|---|---|
| Campaign run | `d3b-prod-20261208-a` |
| Campaign paper commit | `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Audit binding | `R1-D3B-TERMINAL-AUDIT-B`, published main `b6a7e4613e9262f294cac0a39e0d490e1f6ab520` |
| Audit review | `docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md`, sha256 `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Audit code | `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` (detached, clean, not the merge commit) |
| Audit harness | `/work/dwong/d3-audit-harness-20261128` @ `9bb416805175149eb87b71f28d77530572aa4bce`, clean |
| Admission receipt | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` (accepted; `section_10_verdict: PASS`) |
| Completion receipt | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` |
| Manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Staged inputs | `/work/dwong/d3b_audit_20261210/staged-d3b-audit-20261210-a`, seal `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d`, 3,453 files |
| Attempt a output | `/work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-a` (sealed STOP; see below) |
| Attempt b output | `/work/dwong/d3b_audit_20261210/out-d3b-terminal-audit-20261210-b` |
| Attempt b scratch | `/work/dwong/d3b_audit_20261210/scratch-d3b-terminal-audit-20261210-b` |
| Launch script | `/work/dwong/d3b_audit_20261210/prep/run_audit_b.sh`, sha256 `7d828bc788cb4284c74103708354eb23ca4d4f65c1cb37570bac082debce42b0` |
| Audit Python | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (3.13.15), venv `bin` first on `PATH` |
| Workers | 16 single-thread audit workers |
| Start / exit | `2026-12-09T21:39:17Z` → `AUDIT_EXIT=0`; last cotenancy sample `22:14:07Z`; log mtime `22:14:29Z` (35 m 12 s) |
| Host | deepthought, `dwong`, 40 logical CPUs |
| Run log | `/work/dwong/d3b_audit_20261210/logs/audit-20261210b.log`, sha256 `b956cb2847bbe4b018ea6ef032ec284e1944186b4296f8eb43ae1552364f884f`, 33,604 lines |

## Seal and aggregate verification

| Artifact | sha256 / value |
|---|---|
| `out/SHA256SUMS` (6,298 entries) — **the audit seal** | `d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780` |
| `sha256sum --check --strict SHA256SUMS` | exit `0`; **6,298 OK / 0 failed** |
| Files covered, including `SHA256SUMS` itself | 6,299 |
| `out/COMPLETE.json` | `a934a004cf456e30d0d490a0702c7ab18cdfeed6add8cdd17d5ebd7d8443b997` |
| `COMPLETE.json` content | `{"campaigns": 252, "groups": 2, "run_id": "d3b-prod-20261208-a", "status": "complete"}` |
| `out/PREFLIGHT.json` | `efc52ecd06107e1500ea72e159a95e405f3a1d791347443ec01385e11091d4ca` |
| `PREFLIGHT.json` admission block | 5,012 charged runs, 673 worker failures, 14 chunk rows, staging seal `2d86db53…` |
| Campaign directories | `parts/A3`: 126; `parts/A5`: 126; **total 252** |
| Staged-input rehash at capture | 3,452 / 3,452 OK, seal unchanged `2d86db53…` |

Declared outcome records are present and sealed. Only their hashes and line counts are
recorded here; no value was read.

| Record | Lines | sha256 |
|---|---|---|
| `Y_final.jsonl` | 252 | `0df845691dc73fe5b59a8a5318e1f156717a4aa34a09cc21eb6a00776e2bdd18` |
| `Y_keep.jsonl` | 1,406 | `561b4556e443ef6cb38412b5bf82663e84283cebb4cda8ad7cf24a9600f45ef7` |
| `Y_w.jsonl` | 1,008 | `177cf95bafde3af286befce59d9d13be3969de5a77d3e6397120364bf821df31` |
| `g7_rows.jsonl` | 2,658 | `51c7d7da89578eabd1337cfc64a902fc04f629b9e099925168171d08f5356866` |
| `cache.jsonl` | 11,200 | `74adc47696170ac273b72a0fa4edf35538182b6ed8512d780a023ee560db5084` |

## Cotenancy

`cotenancy.log` sha256 `0d958ea1fafd5b1dd08e2009cf3d26da315d3b8fe99b2a1ed983dd8deae968ac`.
415 samples (1 prelaunch, 414 during), first `2026-12-09T21:39:29Z`, last
`2026-12-09T22:14:07Z`.

- Minimum `free_for_others` = **32.2 of 40 CPUs**; **0 samples below 10**; `our_workers`
  reached 16; `any_not_ok = false`.
- No co-tenancy breach; no STOP.

## No STOP / capacity refusal

`STOP.json` and `CAPACITY.json` are both absent from the attempt-b output. The log ends
with the launcher receipt:

```
AUDIT_EXIT=0
AUDIT_SEAL_PASS files=6299 seal=d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780
```

## Attempt a — sealed STOP before any campaign (disclosed, not a measurement)

Attempt a used `run_audit.sh` (sha256 `844dfaa4e6ceb2c5ad7ec679fbdc99aa7cac240c0a9470dbd89951ee7cdb02cb`)
without prepending the audit venv to `PATH`. The signed worker-runtime gate found the
system `python3` and refused before `PREFLIGHT.json`, any campaign or any dispatch.

| Item | Value |
|---|---|
| `STOP.json` | sha256 `579bea6d7638f71cb48f1a24ca78eac945722a7f1d7490b59d3948a0f62f43a1`; `{"error": "STOP: worker interpreter, versions, or package list mismatch", "run_id": "d3b-prod-20261208-a", "status": "stopped"}` |
| `SHA256SUMS` | sha256 `aa46977ecec8a9be7102b1706e082f38daca509e1d3d757328783343c1716e24`; verifies |
| Contents | `STOP.json` and `SHA256SUMS` only; no `PREFLIGHT.json`, `parts/` or `scratch/` |
| Held | 0 |

Attempt b is a fresh output and scratch directory with the venv `bin` first on `PATH`
(see `run_audit_b.sh`); it is not a resume.

## Review verdict

**Pending.** The audit seal requires the independent audit-seal review before C6 steps
10–14. This record is the input to that review; nothing after step 9 has started.

## Required hashes

| Binding | SHA-256 |
|---|---|
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Audit review (binding B) | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Audit code commit | `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` |
| Admission | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Stage seal | `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d` |
| **Audit seal (`out/SHA256SUMS`)** | **`d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780`** |
| `COMPLETE.json` | `a934a004cf456e30d0d490a0702c7ab18cdfeed6add8cdd17d5ebd7d8443b997` |
| `PREFLIGHT.json` | `efc52ecd06107e1500ea72e159a95e405f3a1d791347443ec01385e11091d4ca` |
| Attempt-a `STOP.json` | `579bea6d7638f71cb48f1a24ca78eac945722a7f1d7490b59d3948a0f62f43a1` |
| Capture seal (`captures/SHA256SUMS`) | `6946bb96cb241d04040dc3f9d7ec444c90af7e31ea71a2e3a4746d3ba17894a3` |

## What happens next

After the independent audit-seal review returns **ACCEPTED**, continue the C6 order:
(10) `m2` write `FINAL_OUT` once; (11) `m3` reproduce the D.3a-only report in the same
deepthought interpreter and require exact equality; (12) `finish`; (13) `m4` seed table
only after `finish` has sealed; (14) `m5` final handoff. Do not start any of these before
the review. Step5 `infer` remains on HOLD pending the author's relay-billing comparison
and the coordinator's confirmation.

## Capture

`captures/` was taken read-only on deepthought at `2026-12-09T22:18:10Z` by
`capture_remote.sh` (sha256 `65fdd63837ff06cd9293ddff9e84035a1c34cf89f46a4b1e924d81ef7ed6f46a`).
It holds 22 files: `COMPLETE.json`, `PREFLIGHT.json`, the full 6,298-entry
`audit-SHA256SUMS`, the attempt-a `STOP.json`/`SHA256SUMS`/launcher, both launchers,
cotenancy aggregates, seal-check counts, source binding, campaign counts, declared-record
hashes/counts and the launcher's `AUDIT_*` lines. No `Y_*`, `cache.jsonl` or `g7_rows.jsonl`
content is present. `captures/SHA256SUMS` verifies 22/22.
