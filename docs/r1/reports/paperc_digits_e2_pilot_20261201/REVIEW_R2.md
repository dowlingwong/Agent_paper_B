# Independent review R2 — Paper C digits E2 pilot resource STOP

**Reviewed unit.** `compute-20261201-09-e2-pilot-stop` at
`cf1c0b31ac74e451ad8d22e4ab016d33da3cd76a` (parent `e3a03a443`, merge-base
`53b4c98e8c6137163356ee22be3f163b0eca3f38`, `origin/main`).
**Review branch.** `compute-20261201-09-e2-pilot-stop-review-r2`, based on the new unit tip; this
file is the only addition. The earlier review branch remains at `99ac0ad64`.
**Reviewer.** Independent reviewer; did not author the unit or run the pilot. No sealed label value
was read and no relevance estimate was computed.

## F1 — fixed

`captures/run_wrapper.log` is now committed (73 bytes, hash
`02a522a84039f5696d7503c136fed462e40a0f4f0a0262d91b065d3c1ddc9ccd`) and `SHA256SUMS` has been
regenerated. The manifest verifies completely:

```text
$ shasum -a 256 -c SHA256SUMS
./captures/admission.json: OK
./captures/authorization.json: OK
./captures/release_ada_status.txt: OK
./captures/run_done.json: OK
./captures/run_stderr_tail.txt: OK
./captures/run_wrapper.log: OK
./captures/SEAL_RECEIPT.json: OK
./captures/spec.json: OK
./captures/STOP.json: OK
./captures/watcher_close.json: OK
./captures/watcher_status.json: OK
./STOP_RECORD.md: OK
./STOP_SUMMARY.json: OK
rc=0
```

The new `STOP_RECORD.md` hash is `0777f2ee4943831d5cbc9ff5a56dc48f8a4027a17078e65c3ab55aeab9635e71`;
the new `STOP_SUMMARY.json` hash is
`077917624dd56b6a7d6eec1dec373413c0fc6010cc0fa573600a5a26a762e90b`. Both match `SHA256SUMS`.
The added capture contains:

```text
wrapper_start 2026-12-01T19:16:52Z
wrapper_end rc=1 2026-12-01T20:20:14Z
```

## Re-check of the three minors

### Minor 2 — admission serialization: mostly fixed, summary value truncated

`STOP_RECORD.md` now distinguishes the attempt-side compact `admission.json` hash
`88c9349b...b642` from the dispatch-side pretty-printed copy `45b83b34…`, and
`STOP_SUMMARY.json` adds an `admission_dispatch_sha256` field. The distinction is correct: the
dispatch file is 1,547 bytes with hash `45b83b343a0695ecb5f3beafc69e80b5885e928e3c12134c648f280709596cd3`;
the compact attempt/capture copy is 1,251 bytes with hash `88c9349b...`.

**Remaining minor:** the summary field is named `admission_dispatch_sha256` but its value is only
the 8-hex prefix `"45b83b34"`; the record prose uses `45b83b34…`. Either store the full 64-hex hash
or rename the field to indicate a prefix. This does not affect the sealed evidence or the primary
admission hash.

### Minor 3 — earlier failed wrapper: recorded, but the `a2` replacement claim is unsupported

The timeline now records the earlier wrapper at `19:15:27Z`, failed `authorize()` at `19:15:29Z`,
stale checkout `577fadab`, no attempt id/output/charge/seal. That matches the dispatch evidence:

```text
_infra/20261201T1915Z_failed_authorize/run_wrapper.log:
  wrapper_start 2026-12-01T19:15:27Z
  wrapper_end rc=1 2026-12-01T19:15:29Z
run_stderr.log:
  fatal: path 'docs/r1/authorizations/paperc_digits_e2_pilot_20261201.md'
  does not exist in '577fadab8d54358778fdab7da7d930d543fd1346'
```

**Remaining minor:** the record adds “and was replaced by `a2`”. No `a2` identifier appears in the
dispatch tree, preflight records, admission receipt, or attempt tree. Both the successful
`preflight_stdout_r2.json` and `admission.json` carry
`"compute_job_id": "e2-pilot-20261201-a"`, and the wrapper log is simply the second invocation in
the same dispatch directory. The `a2` clause should be removed or replaced with the actual
`e2-pilot-20261201-a` identity. This is a historical footnote and does not affect the STOP, seal,
charges, or “no new attempt” conclusion.

### Minor 4 — trial failure wording: fixed

The record now says 339 trial rows carry `failure_category: degraded_metric`, a trial
classification, not a root or model/proposal failure. Recomputed over all complete roots plus the
partial root: 339 `degraded_metric` rows and 73 rows with no category. The 20 roots all have
`result.json`; `s54020` has no result. “0 roots failed” is correct. Fixed.

## Substantive claims re-checked

### Branch shape

```text
$ git rev-parse cf1c0b31a^
e3a03a443fd06e121989e06955e290fd99fff411
$ git merge-base cf1c0b31a origin/main
53b4c98e8c6137163356ee22be3f163b0eca3f38
$ git diff --name-status origin/main..cf1c0b31a
A docs/r1/reports/paperc_digits_e2_pilot_20261201/...   (14 files)
```

All additions are under the report directory. No code, spec, authorization note, registry, or other
signed file changed. Pass.

### Hash claims

- Note `59c25531...580c`: main note and `captures/authorization.json` — pass.
- Spec `4d484fc6...deb4`: main spec, capture, and seal entry — pass.
- Code pin `d7d1d021...3678`: commit exists; deepthought2 checkout HEAD matches — pass.
- Review `5ea28b1e...5db7`: `docs/r1/reviews/PAPERC_DIGITS_E2_PILOT_REVIEW_20261201.md` — pass.
- Manifest `c65bb4d9...9265`: `sha256sum` of sealed `manifest.json` (182,373 bytes) — pass.
- Admission attempt-side `88c9349b...b642`: capture and attempt copy — pass; dispatch copy
  `45b83b34...` noted above.
- STOP `33375320...9a64`: capture, seal entry, output — pass.
- Seal receipt `f235a102...7c02`: capture and remote — pass.
- `captures/run_wrapper.log` `02a522a8...9ccd`: branch file and remote dispatch file — pass.
- All 13 `SHA256SUMS` entries: pass.

### Seal

Remote seal tree `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a01`:
262 receipt entries, 0 missing, 0 mismatches, 6,340,889 bytes, 0 extra files. The output tree
`/ceph/dwong/paperc_digits_e2/20261201T1430Z-a01` also has 0 missing, 0 mismatches, 6,340,889 bytes.
`STOP.json` matches the receipt. `SEAL_RECEIPT.json` is newer than `STOP.json` and no sealed file is
newer than the receipt. Scratch `/tmp/paperc_digits_e2_20261201T1430Z-a01` exists; its newest file
predates the receipt. Pass.

### Roots and charges

- 20 complete roots (`s54000`–`s54019`) with `result.json`; `s54020` partial; 39 not started.
- 20-root sums: manager 400, candidate 400, start 20, audit 910, CPU 1,330.
- `s54020`: 12 ledger rows, 13 `trial_started`, 13 `llm_call`, 12 `worker_started`, 1 audit
  record, `ledger_pending.json` for trial 013; partial charges 13/12/1/1/14.
- Totals: manager 413, candidate 412, start 21, audit 911, CPU 1,344. `21 + 412 + 911 = 1,344`.
Pass.

### Cause and stop

Remote `watcher/close.json` and `watcher/status.json` match the captures (`1a9e68ba...`,
`85b71484...`): `reason: forward_unavailable`, `forward_ok: false`, `server_model: null`,
`load_1m: 8.2`, `paper_b_procs: []`, `checked_utc: 2026-12-01T20:19:33Z`. The remote
`run_stderr.log` last 120 lines hash to `3a7e132e...` and contain
`FileNotFoundError: [Errno 2] ... '/proc/1773104/stat'` -> `WindowClosed: Compute resource watcher
disappeared`. Remote `run_done.json` is rc=1 at `20:20:14Z`; `STOP.json` is `WindowClosed` /
`relevance unevaluated`, 20 completed roots and 21 started roots. Watcher pid 1773104 and runner pid
1777447 are absent; no e2 process is running. Pass.

### Release

Ada `ucrtasl`: pids `3885944/3885945/3885947` and `llama-server` gone; `/health` refused; no 18095
listener; tmux has no server; `gpu2.lock` has no holder; GPU 2 is 12,203 MiB / 49,140 MiB with only
foreign pids 735687, 797605, 797609, 797588. Mac: `lsof -nP -iTCP:18095` empty (rc=1), `netstat`
no 18095, and no `e2-pilot-forward-20261201` tmux session; other sessions remain. Pass.

### No duplicate/new attempt

Deepthought2 has only the `20261201T1430Z-a01` output and seal trees; `roster.lock` has no holder;
no e2 process. The `_infra/20261201T1915Z_failed_authorize` wrapper is the pre-authorization
failure described above, with no attempt id, output, charges, or seal. Ada has no new attempt tree.
Pass.

### No overclaim

The record states a resource STOP, `relevance unevaluated`, not an evidence-validity STOP, and that
no relaunch is authorized. There is no relevance result, pass/fail claim, test/evaluation partition
read, label value, or new-attempt authorization in the record. Pass.

## Verdict

F1 is fixed and the substantive evidence again checks out. The only remaining items are
non-blocking precision issues: the `admission_dispatch_sha256` value is truncated, and the timeline's
`a2` replacement clause is unsupported by the dispatch/admission records. Neither changes the sealed
attempt, root coverage, charge totals, cause, release state, or the “no new attempt” conclusion.

FINAL VERDICT: ACCEPTED @ cf1c0b31ac74e451ad8d22e4ab016d33da3cd76a
