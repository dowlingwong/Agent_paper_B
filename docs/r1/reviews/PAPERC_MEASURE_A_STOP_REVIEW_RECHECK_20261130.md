# Re-check addendum — Paper C measurement (a) STOP record, F1–F6

Deliverable-Tip: 7db55ea745e205572b1acc1fe722dbfd0f21ea7c
Supersedes: cc8e8f2b70cece2e57f78b15a4aafa01af577486 (original review at 5d56381b40a5883f2ae638458303ef38e3058619)
Review-Branch: compute-20261130-11-paperc-a-stop-review
Task: re-check `compute/20261130-11` after the F1–F6 fixes; verify the new tip and the
new `compute/20261130-12` timing evidence, read-only, and record each disposition.
Reviewer: independent subagent (did not write the record), 30 Nov 2026.

Scope: read-only. No job, audit, relaunch, push or remote write. The new tip is a
single commit on top of the reviewed `cc8e8f2b7` and changes only
`docs/r1/reports/paperc_measure_a_stop_20261130/RECORD.md`; the seal, live `out`,
captures and `commands.sh` are unchanged. I re-verified the seal and the preservation
copy on `deepthought`, and read the new `compute/20261130-12` captures at its tip
`a7d5527a3` (the raw timing is on that branch, as the lead stated).

## New tip and unchanged evidence

| Check | Evidence | Result |
|---|---|---|
| New deliverable tip | `git log --oneline 7db55ea7`; `git diff --stat cc8e8f2b..7db55ea7` | tip `7db55ea745e205572b1acc1fe722dbfd0f21ea7c`; only `RECORD.md` changed (36 insertions, 20 deletions) |
| Seal unchanged | `sha256sum -c SHA256SUMS.txt` on `deepthought`; live/sealed `out` tree digest | still 28/28 OK; both `out` trees still `4aa5cc8c2475c624f27ca30669ee1ccfc90e597eac7c4324bc6bebc05efce258` |
| Journals unchanged | 16 `out/workers/*.jsonl` | still 133 rows, 0 parse errors, 130 success + 3 timeout failures |
| Existing record hashes | the nine full sha256 values in the new RECORD.md | unchanged and still match the live/sealed files (note `f812aa61…`, plan `3638543c…`, runtime `fdf2fbf3…`, `SEAL_STATUS` `11647d82…`, STOP `3a1a6e58…`, run.log `60a27f05…`, tree `4aa5cc8c…`, scratch `423c8141…`, launch review `e83699a6…`) |
| Capture set | `git diff --stat cc8e8f2b..7db55ea7` | no capture changed or added; the new timing values are cited from the `compute/20261130-12` branch |

## Finding dispositions

| Finding | Disposition | Evidence |
|---|---|---|
| **F1 — wrong preservation path** | **CLOSED** | The new RECORD §2 gives `/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/scratch-preserved` (the live-output sibling) and explicitly says “not under the sealed tree `/ceph/srv/dwong/paperb/...`”. On `deepthought` that path exists with 16 node dirs, 133 trial dirs, 165 files, 66,052 file bytes and tree sha256 `423c8141…`, identical to the untouched `/tmp` source (also `423c`, 165 files, mtime unchanged). `/ceph/srv/dwong/paperb/.../scratch-preserved` is absent, as it should be; no wrong path remains in §2 or §6. |
| **F2 — contention overclaimed for 2048/4096** | **CLOSED** | The new RECORD §4.2 limits the 560.4→4.45 s proof to the 1024 config and adds the exact 2048/4096 timings from `compute/20261130-12` tip `a7d5527a3`: `extra_timing.out` gives `7ba638eec5f3a6a157df` 2048 units, instance `digits_mlp__s114`, seed `10900010`, **1.9362 s**, rc 0, no timeout, no changed files; `a3a35a8d16eae08ffbe1` 4096 units, same instance/seed, **2.9560 s**, rc 0, no timeout, no changed files. The script reads the sealed plan, writes the plan’s `train.py` byte for byte, sets the four caps to 1, runs under `taskset`, and works in `/tmp/paperc_dt2_extra_timing_…` outside the attempt tree. The record’s §5 #3 also cites the six single-thread runs, whose raw `timing.out` max is **33.5363 s** (six runs, zero timeouts, zero changed files), matching the record. |
| **F3 — 64-core set violated “fewer than 64”** | **CLOSED** | The new RECORD §5 #2 uses **63 logical CPUs**: the 64-CPU least-busy selection minus CPU 86. The `compute/20261130-12` `timing.out` host record has `chosen_64_cpus` with exactly 64 entries including 86; the 63-entry list in the -12 record is that list minus 86 and matches the record’s stated set; 63 is fewer than 64 and at most 64, and 16 + 10 = 26 ≤ 63. The `post_timing` raw record gives `chosen_max_busy_pct` **81.667**, the value the record rounds to 81.7 %. |
| **F4 — “third timeout” mislabel** | **CLOSED** | The new RECORD §3 table lists the three timeout rows at **09:13:38.739** (`7ba6…`), **09:13:38.750** (`10900000-16381…`) and **09:13:38.786** (`a3a3…`), matching the sealed mtimes (10:13:38.739/.750/.786 local = 09:13:38.739/.750/.786Z), and identifies the **09:40:14.351** last journal (`digits_mlp-10900010-16381…`) as its 10 successful 1024-config rows, not a timeout. The added 26-minute-gap explanation is consistent with the runbook’s line 59 (“At most one in-flight batch may finish after the first failure”). |
| **F5 — “no label/test read” overbroad** | **CLOSED** | The new RECORD §6 says “No Paper B B.2 label, test or evaluation partition was read” and states that the node’s own `digits_mlp` benchmark builds an internal digits train/val/test split and computes a test score, while the worker prints and journals only the validation `val_score`; no such value is used as evidence. This is accurate. |
| **F6 — “host/affinity/thread checks” imprecise** | **CLOSED** | The new RECORD §5 now says the current pin has the host and affinity checks but **not** a thread check, and that the reviewed retry adds the thread check. That matches `9f8edcc1` (`incumbent_audits.py:216-218` checks hostname and affinity only). The conclusion that the code pin changes and the note must be re-rendered/re-signed remains correct. |

## New content checked

- The top-line result now says the 1024 config’s final three seeds ran in 4.45–4.47 s and the other two failed configs take 1.94 s and 2.96 s single-threaded on deepthought2 — consistent with the -12 raw captures.
- The new §9.3 (b) handoff (“its single-root workers on deepthought need the same four thread caps … no (b) job was launched here”) is advisory only; it does not change the (b) note, request a (b) job, or widen the (a) scope. It is consistent with the -12 record’s §7.3.
- The record still says no relaunch, no new attempt, no resume, no sealed-file modification, and no change to the signed note/plan/runtime/seeds/request/worker count/code/assertions. The new commit touches only the record.

## Caveats (not defects in the -11 record)

- The values cited in the -11 record come from `compute/20261130-12` tip `a7d5527a3`, whose own review branch (`c0c82bb9f`) is still at the pre-fix tip `82a607f36` and is **NOT ACCEPTED** (missing `timing.out`). The new -12 tip has the raw `timing.out` and `extra_timing.out` and applies that review’s F1–F6; its own re-review is a separate unit. I verified the raw values directly; this addendum does not certify the -12 branch’s review status.
- The -12 `post_timing` raw record gives the max busy percentage (81.667) but not the per-CPU identity; the -12 record attributes it to CPU 86. The 63-CPU list itself is raw and matches.
- The -11 record’s §3 sentence “The only processes the SIGTERM could have reached were the in-flight worker children of the already-failed batch” remains an inference (the wrapper is also a process); the complete 28/28 seal, the master `run.log`’s final `=== SEALED` line and the unchanged live/sealed `out` tree support the actual conclusion that the SIGTERM did not alter the sealed scene. Non-blocking.

## Conclusion

All six findings F1–F6 are closed at `7db55ea745e205572b1acc1fe722dbfd0f21ea7c`. The preservation-copy path is now the real `/ceph/dwong/...` path and the wrong seal-relative path is gone; the 2048/4096 contention gap is filled by the exact single-thread timings `1.9362 s` and `2.9560 s` (raw `extra_timing.out` on the -12 branch); the retry set is 63 CPUs, satisfying both readings of `R1-PAPERC-A-DT2`; the SIGTERM table now matches the sealed mtimes and identifies the last journal correctly; the label/test wording is scoped to Paper B B.2; and the host/affinity/thread wording is accurate. The seal, STOP and bindings are unchanged and still verify. The new (b) thread-cap handoff is advisory and does not widen the request.

Verdict: ACCEPTED
