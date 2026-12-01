# Independent review — Paper C digits E2 pilot resource STOP

**Reviewed unit.** `compute-20261201-09-e2-pilot-stop` at
`e3a03a443fd06e121989e06955e290fd99fff411`, parent/merge-base
`53b4c98e8c6137163356ee22be3f163b0eca3f38` (`origin/main`).
**Review branch.** `compute-20261201-09-e2-pilot-stop-review`, based on the unit tip; this file is
the only addition.
**Reviewer.** Independent reviewer; did not author the unit or run the pilot. No sealed label value
was read and no relevance estimate was computed.

## Findings

### 1. Material — `captures/run_wrapper.log` is listed but absent from the branch

`SHA256SUMS` has 13 entries. It lists:

```text
02a522a84039f5696d7503c136fed462e40a0f4f0a0262d91b065d3c1ddc9ccd  ./captures/run_wrapper.log
```

`STOP_RECORD.md` line 115 also lists `run_wrapper.log` as a capture in this branch. The file is not
in the commit: `git ls-tree -r e3a03a443...` lists 10 capture files and no `run_wrapper.log`.
Consequently the bundle's own integrity check fails:

```text
$ shasum -a 256 -c SHA256SUMS
...
shasum: ./captures/run_wrapper.log: No such file or directory
./captures/run_wrapper.log: FAILED open or read
shasum: WARNING: 1 listed file could not be read
```

The entry hash itself is correct. On deepthought2:

```text
$ sha256sum /ceph/dwong/paperc_digits_e2_dispatch_20261201/run_wrapper.log
02a522a84039f5696d7503c136fed462e40a0f4f0a0262d91b065d3c1ddc9ccd
$ cat .../run_wrapper.log
wrapper_start 2026-12-01T19:16:52Z
wrapper_end rc=1 2026-12-01T20:20:14Z
```

The omission is explained by `.gitignore:3:*.log`, which matches
`docs/r1/reports/paperc_digits_e2_pilot_20261201/captures/run_wrapper.log`; the file was available
but `git add` skipped it. This is material for a sealed STOP record: the published
`SHA256SUMS` does not verify, and the record's claim that all listed captures are in the branch is
inaccurate. Fix by force-adding the file (`git add -f`), or by renaming it and updating
`SHA256SUMS`/the capture table, or by removing the entry and the table reference and relying on
`run_done.json` plus the remote wrapper log.

### 2. Minor — the cited admission hash is the in-attempt compact copy, not the out-of-attempt receipt

`STOP_RECORD.md` line 26 and `STOP_SUMMARY.json` cite `admission sha256
88c9349b3ff6516564a1a115e52034d7f245c3f67f37f252c2827f3a2719b642`. That is the hash of
`captures/admission.json`, which is byte-identical to the attempt's
`/ceph/dwong/paperc_digits_e2/20261201T1430Z-a01/admission.json`. The separately written receipt at
`/ceph/dwong/paperc_digits_e2_dispatch_20261201/admission.json` has hash
`45b83b343a0695ecb5f3beafc69e80b5885e928e3c12134c648f280709596cd3`
(it is the same fields, pretty-printed; 1,547 bytes versus 1,251 bytes). The recorded hash does
verify the captured bytes, but the field label “Admission receipt” should say which serialization is
meant. This does not affect the pilot evidence or the seal.

### 3. Minor — the earlier failed wrapper invocation is not mentioned

The dispatch directory also contains
`_infra/20261201T1915Z_failed_authorize/` with a wrapper start `19:15:27Z` and rc=1 at `19:15:29Z`.
Its stderr shows the run failed at `git show 577fadab8...:docs/r1/authorizations/paperc_digits_e2_pilot_20261201.md`
(missing signed note in that commit). It created no attempt id, no output tree, no charges, and no
seal, so it is not a duplicate E2 attempt and does not contradict “no new attempt was made”. The
record's timeline starts with the admitted wrapper at `19:16:52Z`; a one-line note on the failed
authorization would make the dispatch history complete.

### 4. Minor wording — `failure_category` present on many ledger rows

`STOP_RECORD.md` line 69 says “no `failure_category` event indicates a model/proposal failure”.
There are 339 ledger rows with `failure_category: degraded_metric` (and 73 with no category), all in
completed roots or the partial root; they are not root failures and not model/proposal failures, so
the substantive claim “0 roots failed” is correct. The phrase “no failure_category event” is
imprecise because the field is populated. “No model/proposal failure event” would be exact.

## Checks performed and evidence

### Branch shape

```text
$ git rev-parse e3a03a443...^
53b4c98e8c6137163356ee22be3f163b0eca3f38
$ git merge-base e3a03a443... origin/main
53b4c98e8c6137163356ee22be3f163b0eca3f38
$ git diff --name-status origin/main..e3a03a443...
A docs/r1/reports/paperc_digits_e2_pilot_20261201/SHA256SUMS
A docs/r1/reports/paperc_digits_e2_pilot_20261201/STOP_RECORD.md
A docs/r1/reports/paperc_digits_e2_pilot_20261201/STOP_SUMMARY.json
A docs/r1/reports/paperc_digits_e2_pilot_20261201/captures/...   (10 captures)
```

Only the report directory is added. No code, spec, authorization note, registry, or other signed
file changed. Pass.

### Hash claims

| Claim | Evidence | Result |
|---|---|---|
| Note `59c25531...580c` | `shasum -a 256 docs/r1/authorizations/paperc_digits_e2_pilot_20261201.md`; `captures/authorization.json` = `{"sha256":"59c25531...580c"}` | pass |
| Spec `4d484fc6...deb4` | main spec hash; `captures/spec.json`; seal entry `spec.json` | pass |
| Code pin `d7d1d021...3678` | commit exists and is an ancestor of `origin/main`; deepthought2 checkout HEAD = `d7d1d021...3678` | pass |
| Review `5ea28b1e...5db7` | `shasum -a 256 docs/r1/reviews/PAPERC_DIGITS_E2_PILOT_REVIEW_20261201.md` | pass |
| Manifest `c65bb4d9...9265` | `sha256sum` of sealed `manifest.json` (182,373 bytes); 60 roots | pass |
| Admission `88c9349b...b642` | `captures/admission.json` and attempt `admission.json`; see finding 2 for the dispatch copy | pass for capture |
| STOP `33375320...9a64` | `captures/STOP.json`, sealed `STOP.json`, output `STOP.json` | pass |
| Seal receipt `f235a102...7c02` | `captures/SEAL_RECEIPT.json` and remote `/ceph/srv/.../SEAL_RECEIPT.json` | pass |
| `captures/run_wrapper.log` `02a522a8...9ccd` | remote file has this hash; file absent in branch | **fail (finding 1)** |

`shasum -a 256 -c SHA256SUMS` returns OK for all entries except `run_wrapper.log`.

### Seal

Remote seal tree `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a01`:

```text
receipt entries: 262
missing: 0
mismatches: 0
sealed bytes: 6,340,889
extra files not in receipt: 0
```

The output tree `/ceph/dwong/paperc_digits_e2/20261201T1430Z-a01` was hashed against the same
receipt: 0 missing, 0 mismatches, 6,340,889 bytes. `STOP.json` (333753...) is in the receipt and
matches. `SEAL_RECEIPT.json` mtime is after `STOP.json` (receipt written last). No file in the seal
tree is newer than the receipt. Scratch `/tmp/paperc_digits_e2_20261201T1430Z-a01` exists; its
newest file (21:19:21 local) predates the seal receipt (21:20:13 local). Pass.

### Roots and charges

`/ceph/dwong/paperc_digits_e2/20261201T1430Z-a01` contains 21 root directories:
20 with `result.json` (`s54000`–`s54019`) and `s54020` without `result.json`; no other roots.

| Charge | 20 complete roots | `s54020` | Total | Record |
|---|---:|---:|---:|---:|
| Manager calls | 400 | 13 | 413 | 413 |
| Candidate runs | 400 | 12 | 412 | 412 |
| Start runs | 20 | 1 | 21 | 21 |
| Audit runs | 910 | 1 | 911 | 911 |
| CPU executions | 1,330 | 14 | 1,344 | 1,344 |

`s54020` evidence: 12 `ledger.jsonl` rows, 13 `trial_started` and 13 `llm_call` events, 12
`worker_started`, 12 `trial_record_appended`, one `audit-...-54020.jsonl` with one record, and
`ledger_pending.json` for trial 013. The 13th manager call is counted even though candidate run 13
never started. `21 + 412 + 911 = 1,344`. `60 - 20 - 1 = 39` roots not started. Pass.

### Cause and stop

Remote `watcher/close.json` and `watcher/status.json` hashes match the captures
(`1a9e68ba...` and `85b71484...`). They record `reason: forward_unavailable`,
`forward_ok: false`, `server_model: null`, `load_1m: 8.2`, `paper_b_procs: []`,
`checked_utc: 2026-12-01T20:19:33Z`. The remote `run_stderr.log` last 120 lines hash to
`3a7e132e...` and contain `FileNotFoundError: [Errno 2] ... '/proc/1773104/stat'` followed by
`WindowClosed: Compute resource watcher disappeared`. Remote `run_done.json` is
`{"run_rc":1,"finished_utc":"2026-12-01T20:20:14Z",...}`. Remote `STOP.json` is
`class: WindowClosed`, `disposition: relevance unevaluated`, 20 completed roots, 21 started roots.
Watcher pid 1773104 and runner pid 1777447 are absent from `/proc`; no e2 wrapper is running. Pass.

### Resource release

Ada `ucrtasl` (user `zli538`), checked after the stop:

```text
ps for 3885944/3885945/3885947/llama-server: none
curl 127.0.0.1:18095/health: Connection refused
ss -ltnp | grep 18095: none
tmux: no server running on /tmp/tmux-1008/default
gpu2.lock: exists, fuser reports no holder
nvidia-smi GPU 2: GPU-f439cca8..., 12,203 MiB used of 49,140 MiB
GPU 2 compute apps: pids 735687, 797605, 797609, 797588 (zihaozhao), no E2 pid
```

Mac, checked locally:

```text
lsof -nP -iTCP:18095: no output (rc=1)
netstat -an | grep 18095: no output
tmux list-sessions: no e2-pilot-forward-20261201
remaining sessions: 0, 1, paperb-compute, paperb-local, paperb-writer
```

The release capture `captures/release_ada_status.txt` is consistent with these checked states and
with the recorded times (pre-release at 20:29:34Z, Ada release 20:29:47Z, Mac release 20:29:55Z).
Pass.

### No duplicate / new attempt

On deepthought2, the only campaign output and seal trees are
`/ceph/dwong/paperc_digits_e2/20261201T1430Z-a01` and
`/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a01`. `roster.lock` has no holder. The
`_infra/20261201T1915Z_failed_authorize` directory is a pre-authorization wrapper failure (no
attempt id, output, charges, or seal), not an E2 attempt. On Ada, only the existing
`/data1/zli538/paperc_e2_20261201/logs` tree exists; no new attempt directory or post-stop log
activity was found. Pass.

### No overclaim

`STOP_RECORD.md` and `STOP_SUMMARY.json` state a resource STOP (`WindowClosed`), disposition
`relevance unevaluated`, explicitly say the stop is not an evidence-validity STOP, and say no
relaunch is authorized. There is no relevance result, pass/fail claim, test/evaluation partition
read, label value, or new-attempt authorization in the record. The captures contain no
relevance/label output. Pass.

## Verdict

The evidence for the seal, the 20/60 root coverage, the 413/412/21/911/1,344 charge totals, the
`forward_unavailable` -> `WindowClosed` cause, and the released Ada/Mac resources all independently
checks out. The record is nevertheless not acceptable as published because its own `SHA256SUMS`
does not verify: `captures/run_wrapper.log` is listed and hashed but was excluded by `.gitignore`.
Finding 1 must be fixed and the branch re-reviewed; findings 2–4 are non-blocking precision notes.

FINAL VERDICT: NOT ACCEPTED @ e3a03a443fd06e121989e06955e290fd99fff411
