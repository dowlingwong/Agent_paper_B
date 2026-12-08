# Independent review — A5 predict-only protocol STOP (2026-12-08)

**Reviewer.** Independent compute subagent `stop-reviewer`, fresh context. I did not write
`RECORD.md`, `binding.json`, the captures or `SHA256SUMS.txt`; I worked only in the local
worktree `/Users/wongdowling/Documents/agent_paper_B-workers/compute` and changed only this
`REVIEW.md`. No SSH was used.

**Reviewed at.** 2026-12-08 11:20 UTC.

**Question.** Is the evidence sufficient to establish a genuine **protocol STOP** of the
signed A5 predict-only production run (run id `trackp-p4-p2-a5-predict-20261208-a`, code
`127898913820e203cf84acbc692bcd4817238ba7`), with the four full arms and the fold diagnostic
stopping on `STOP: 'sha256'`, no prediction/label/evaluation output, and the stated
0.534046 / 0.022262601 / 0.556308947 held-device-hour totals? This is a review of a STOP
record, not an acceptance or a relaunch authorization.

## Files checked

- `docs/r1/reports/a5_predict_only_stop_20261208/RECORD.md`
- `docs/r1/reports/a5_predict_only_stop_20261208/binding.json`
- `docs/r1/reports/a5_predict_only_stop_20261208/SHA256SUMS.txt`
- `captures/code-lines-656-765.txt`
- `captures/driver-run_a5_predict_20261208a.sh`
- `captures/predict-console.log`, `captures/predict-driver.log`
- `captures/root-cause.json`, `captures/run-status.txt`, `captures/lane-*.status`
- `captures/legs/{0-A5,1-A5-kev-0.8b,2-A5-qwen3.5-0.8b-base,3-A5-qwen3.5-4b-base}/{rc,stdout.txt,stderr.txt,SHA256SUMS}`
- `captures/leases/*.json` (4 start snapshots, 5 completion receipts)
- `captures/preflight/{authorize.json,authorize.err,gpu-start.csv,apps-start.csv}`
- `captures/plan-rows.txt`
- Signed note `docs/r1/authorizations/trackp_p4_predict_only_20261208.md` from `origin/main` (`483a6f42`)
- Pinned `r1/scripts/htcondor/trackp_p4/p4_predict_only.py` and
  `docs/r1/proposals/trackp_p4_predict_only_20261208/INPUTS.json` from code commit `12789891`
- `docs/r1/proposals/trackp_p4_predict_only_20261208/dev-replay-measurement.json` from `origin/main`
- `tasks/compute/20261208-01-d3b-priority.md` from `origin/coord/coordinator` (to check the
  `AUTHORIZED (8 Dec 11:50)` quote)

## Exact commands run (principal checks)

```bash
WT=/Users/wongdowling/Documents/agent_paper_B-workers/compute
REC=$WT/docs/r1/reports/a5_predict_only_stop_20261208

cd "$REC" && sha256sum -c SHA256SUMS.txt

git -C "$WT" show origin/main:docs/r1/authorizations/trackp_p4_predict_only_20261208.md \
  > /tmp/note_483a.md
sha256sum /tmp/note_483a.md

git -C "$WT" show 127898913820e203cf84acbc692bcd4817238ba7:r1/scripts/htcondor/trackp_p4/p4_predict_only.py \
  > /tmp/p4_predict_only.py
sha256sum /tmp/p4_predict_only.py

git -C "$WT" show 127898913820e203cf84acbc692bcd4817238ba7:docs/r1/proposals/trackp_p4_predict_only_20261208/INPUTS.json \
  > /tmp/INPUTS.json
sha256sum /tmp/INPUTS.json

git -C "$WT" merge-base --is-ancestor 127898913820e203cf84acbc692bcd4817238ba7 \
  483a6f42594af3d638118c2db1be226c933b2cd0; echo $?

# Legs: rc, stdout size, last stderr line, stderr hash
cd "$REC"
for d in captures/legs/*/; do
  echo "== $d rc=$(cat "$d/rc") stdout_bytes=$(wc -c < "$d/stdout.txt")"
  tail -n 3 "$d/stderr.txt"
  sha256sum "$d/stderr.txt"
  tail -c 20 "$d/stderr.txt" | od -An -tx1
done

# Forbidden artifacts
find captures \( -iname 'predictions.json' -o -iname 'qwen-bin-logits.json' \
  -o -iname 'complete.json' \) -print

# Five receipts: class/stop/foreign-counts and held-hour arithmetic
cd "$REC" && python3 - <<'PY'
import json, datetime, glob
four = 0.0; total = 0.0
for p in sorted(glob.glob('captures/leases/*.json')):
    d = json.load(open(p))
    if d.get('stop_class') is None:
        continue
    s = datetime.datetime.fromisoformat(d['start_utc'].replace('Z','+00:00'))
    e = datetime.datetime.fromisoformat(d['end_utc'].replace('Z','+00:00'))
    h = d['held_device_hours']
    total += h
    if 'debug' not in p: four += h
    print(d['arm'], d['stop_class'], repr(d['stop']),
          d['other_processes_start']['count'], d['other_processes_end']['count'],
          '%.15f' % h, '%.15f' % ((e-s).total_seconds()/3600))
print('four  %.15f' % four)
print('total %.15f' % total)
PY

# Root cause: capture is exactly the pinned script lines 656-765
awk 'NR>=656 && NR<=765' /tmp/p4_predict_only.py > /tmp/actual_656_765.txt
diff -u /tmp/actual_656_765.txt captures/code-lines-656-765.txt; echo $?

cat captures/root-cause.json
cat captures/preflight/authorize.json
wc -c captures/preflight/authorize.err

# Dev replay set
git -C "$WT" show origin/main:docs/r1/proposals/trackp_p4_predict_only_20261208/dev-replay-measurement.json

# Retry / prediction / label wording in the record
grep -n -i 'retry\|attempt\|reuse' RECORD.md
grep -n -i 'prediction\|label\|evaluation' RECORD.md

# Note key block and PLAN-row binding
sed -n '39,51p' /tmp/note_483a.md
git -C "$WT" show origin/main:docs/r1/PLAN.md | sed -n '1927p'
```

For the SHA-256SUMS completeness check I also enumerated every file under `captures/` and
compared it with the paths listed in `SHA256SUMS.txt` (expected 42 files, excluding
`SHA256SUMS.txt` and this new `REVIEW.md`).

## Results

**R1 — Checksums.** `sha256sum -c SHA256SUMS.txt` returned 0: all 42 entries OK. Every file
present under `captures/` is listed; every listed path is present; there are no unlisted or
missing captured files (other than this `REVIEW.md`, which is not part of the record bundle).

**R2 — Four production legs.** All four `rc` files contain exactly `2`. All four
`stdout.txt` are 0 bytes. Each `stderr.txt` ends, byte-for-byte, with the line
`STOP: 'sha256'\n` (no trailing text, no CR). The four stderr hashes are:

| Leg | stderr sha256 |
|---|---|
| `0-A5` | `1b9e92e2f0e1d0df9eeb6e94737f309e7ae52a34f92a5c4c5eeff628e1f3156c` |
| `1-A5-kev-0.8b` | `ac2f3f521e7433cd9fcf905161739b5f118d7a23f75b81defb8465de31b5e403` |
| `2-A5-qwen3.5-0.8b-base` | `b077e367912afbd9acaffa0b3bf46cd473701d76c79f3357a0a96d317336bda6` |
| `3-A5-qwen3.5-4b-base` | `8e8c7ed2700db84ccf90846ae478651a914d706a50cf043e4bbb803702ef9d06` |

These match `captures/predict-console.log` `STEP_END ... err_sha=...` and each leg's captured
`SHA256SUMS`. **They are not printed in `RECORD.md`**; see F1.

**R3 — Five lease receipts.** The five completion receipts (`A5.json`,
`A5-kev-0.8b.json`, `A5-qwen3.5-0.8b-base.json`, `A5-qwen3.5-4b-base.json`,
`debug-A5@lono_digits_mlp-receipt.json`) all have `stop_class: "protocol"`,
`stop: "'sha256'"`, `other_processes_start.count = 0`, `other_processes_end.count = 0`,
`attempt: 1`, and the full leased UUID. Every `authority` block matches
`captures/preflight/authorize.json` on `code_commit`, `inputs_sha256`, `note_sha256`,
`published_main` and `run_id`.

Independent arithmetic from the receipts' `held_device_hours` fields:

- four full arms: **0.534046345983321** h → 0.534046346 (matches RECORD's 0.534046)
- fold diagnostic: **0.022262600577281** h → 0.022262601
- total: **0.556308946560603** h → 0.556308947 (matches RECORD's 0.556309)

Recomputing durations from the receipts' ISO start/end timestamps (which are truncated to
whole seconds) gives 0.533888889 h for the four arms and 0.556151489 h total; see F4.

**R4 — No forbidden artifacts.** `find captures` shows no `predictions.json`,
`qwen-bin-logits.json` or `complete.json`, and the full inventory contains only the
record/receipt/log files listed in R1. The pinned code confirms the ordering: the failing
read is line 757, while `predictions.json` is written at line 763, `qwen-bin-logits.json` at
line 770, and `complete.json` at line 784. The driver's preflight also required the
production run root not to exist, and every receipt is attempt 1. The record's claim about
the original remote roots and surviving processes cannot be checked without SSH; see F6.

**R5 — Root cause.** From `12789891`:

- `p4_predict_only.py` sha256 = `99feab6ee636a4f6705cca68ea0860f835fcc5fdea6df99c36d6c73843487798` (matches `RECORD.md` and `root-cause.json`).
- `INPUTS.json` sha256 = `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` (matches).
- `INPUTS.json["tables"]["sweep2"]` keys are exactly `extract`, `index`, `index_sha256`, `table`, `table_sha256`; there is no `sha256` (matches `root-cause.json`).
- `captures/code-lines-656-765.txt` is byte-identical to the pinned script lines 656–765 (`diff` returned 0). Line 670 is `source, settings, identity, source_pin = kernel_settings(inputs, source_arm)`; line 703 is `source = inputs["tables"]["sweep2"]`; line 757 is `extra["kernel_replay"].update(settings_sha256=source["sha256"], assignments=settings)`.
- The production rebinding is inside the `else:` of `if measure:` (line 693). In the measure branch, `source` remains the kernel-settings source dict, whose `INPUTS.json` entry has `path` and `sha256` keys, so line 757 does not raise there. In production the table source at line 703 has no `sha256`, and the KeyError is printed by `main`'s `except (ValueError, KeyError, ...)` as `STOP: 'sha256'` with exit 2.
- The `prediction_lease` context catches the `KeyError` and records `stop_class="protocol"`; attempt 2 is refused unless the prior class is `infrastructure` with `card_loss`, so the protocol STOP is correctly not retried.
- Dev replay: the four-arm measurement set PASSed at 371/371 bit-identical rows with `max_abs_error = 0.0` (see the dev-replay measurement manifest). The A5 arm was measured at `bd7c2189` with the earlier inputs `561c2e51`; the three controls were measured at `12789891` with `1447c879`. The four-arm set result is valid, but RECORD's phrase "the four-arm dev replay at 12789891" is not exact; see F2.

**R6 — Authorization.** The signed note at `origin/main:docs/r1/authorizations/trackp_p4_predict_only_20261208.md` hashes to
`52e6362ba674b5ccf101bf48544044dd315682b2c5482d2b245426c3de49d2fc`; `483a6f42` is `origin/main`, the note commit is an ancestor, and the PLAN §10 row carries the same hash. The note block contains `approved: true`, the exact `run_id`, `code_commit` `12789891`, `inputs_manifest_sha256` `1447c879…`, `dev_replay_tolerance: 0.0001`, the signed scope, and a non-placeholder `signed_by`. `captures/preflight/authorize.err` is 0 bytes; the driver log records `AUTHORIZE_RC=0`. `captures/preflight/authorize.json` has the binding fields `code_commit`, `dev_replay_tolerance`, `inputs_sha256`, `note_sha256`, `published_main`, `reporting_threshold_held_device_hours`, `run_id`; it does not contain a literal `approved` key (see F5). The code path `authorize()` enforces `note.get("approved") == "true"`, the exact code commit, run id, inputs hash and scope, so the successful authorize is a valid approval gate.

**R7 — Retry / prediction / label claims.** RECORD says a protocol STOP is not retried, the infrastructure retry does not apply, the four `attempt-01` directories are preserved, and no `attempt-02` was made. All five completion receipts are `attempt: 1`; no attempt-2 artifact exists. This matches the note ("One fresh attempt per arm may follow a recorded infrastructure STOP with verified card loss") and the code's `check_attempt`. The record does not claim a retry or a prediction/label read. The production path's `require_feature_records` / `refuse_exam` guards reject label/evaluation keys, and the pinned path reads proposal features, not fresh-seed labels or evaluation values. The wording "No prediction vector ... was produced" is technically imprecise; see F3.

**R8 — Timeliness.** The task card header says `AUTHORIZED (8 Dec 11:50)`, but the dispatch
commit `c45f3ba6b` is 11:35:06 +0100, the note merge `483a6f42` is 11:34:26 +0100, and the
captured launch is 10:45:22Z = 11:45:22 +0100. The launch is therefore after the dispatch
and after the signed note; the `11:50` in the header is a nominal label, not a contradicting
authorization time. No issue.

## Findings

**F1 (minor, documentation). — Per-leg stderr SHA-256 values are not in RECORD.md.**
RECORD's only 64-hex values are the note, inputs and script hashes (plus the abbreviated
console/driver hash `d8274c41…`); it does not print the four `stderr.txt` hashes. The hashes
are in `captures/predict-console.log` (`STEP_END ... err_sha=`) and in each leg's
`SHA256SUMS`, and the outer `SHA256SUMS` binds those files. All four match the captured
stderr files (R2). If the coordinator requires the record itself to show them, add them;
this is a presentation gap, not an evidence gap.

**F2 (minor, precision). — "The four-arm dev replay at 12789891" is not exact.**
The dev-replay measurement manifest records A5 at `bd7c2189d03dcbbe6fa444c22097fb77e5066747`
with inputs `561c2e51a325ffa5e84381eaed560a9eb36f2f33c4da279b1b096b7818b3a99f`; the three
controls are at `127898913820e203cf84acbc692bcd4817238ba7` with inputs `1447c879…`. The
four-arm *set* did pass (371/371, max |Δp| = 0.0), and the A5/A5-control difference in
`p4_predict_only.py` is one moved `gpu_isolation` line, so the measurement remains valid.
RECORD should say "the four-arm dev replay passed; A5 was the reused `bd7c2189` measurement
and the three controls were at `12789891`."

**F3 (minor, wording). — "No prediction vector ... was produced" is imprecise.**
The pinned script computes logits at line 735 and calibrated prediction vectors at line 738
(`predictions()` at lines 358–378) before the failing line 757. The vectors existed in
process memory and were discarded when the KeyError aborted the process; they were never
written or published. The accurate statement is: no prediction *artifact* was written; the
in-memory vectors were not persisted. This does not change the STOP classification or expose
any prediction/test label/evaluation value, but the sentence should be corrected if the
record is revised.

**F4 (minor, numeric). — The exact device-hour total is the sum of the receipts'
`held_device_hours`, not a recomputation from the displayed timestamps.**
The sums of the receipt fields are exactly 0.534046345983321 / 0.022262600577281 /
0.556308946560603 h, which match the rounded values in RECORD. Recomputing from the
whole-second `start_utc`/`end_utc` fields gives 0.533888889 h for the four arms and
0.556151489 h total, lower by 1.57e-4 h (~0.57 s) because the timestamps are truncated.
The receipt field is the authoritative measured value and the record's totals are correct
relative to it; the record should note that the displayed timestamps are second-resolution
if it wants the totals to be reproducible from them.

**F5 (minor, expectation mismatch). — `authorize.json` has no literal `approved` field.**
Its schema is the return dict of `authorize()`: `code_commit`, `dev_replay_tolerance`,
`inputs_sha256`, `note_sha256`, `published_main`, `reporting_threshold_held_device_hours`,
`run_id`. Approval is in the sha-bound signed note (`approved: true`, line 40) and is
enforced by `authorize()`; `authorize.err` is empty and the driver logged
`AUTHORIZE_RC=0`. The binding is therefore established, but a reviewer looking for
`approved: true` inside `authorize.json` will not find it. This is an artifact-schema
expectation, not a record misclaim.

**F6 (minor, locally unverifiable). — Remote-root and process claims cannot be checked in
this local review.** RECORD says no prediction/qwen/complete file exists in the driver or
production roots and that no process or tmux session remains on Ada; SSH is outside this
review's scope. The code ordering (writes at lines 763/770/784 are after the failing line
757), the fresh-root preflight, the attempt-1 receipts and the captured run-status support
those claims indirectly, but they are not independently observed here.

**F7 (minor, disclosed anomaly). — `run-status.txt` is still `RUNNING` and the driver log
has no aggregate block.** The captured driver log ends at the last `LANE_STOP`; there is no
`SUMMARY`, `run-manifest.json`, `private-SHA256SUMS` or final `EXIT=` line. RECORD discloses
this and does not claim those artifacts. The reason the aggregate block did not run (likely
driver termination after the last lane) is not itself evidenced; it does not affect the leg
logs, lease receipts or STOP classification.

**Other observations (not defects).**

- RECORD's table "Start (UTC)" is the *lease* start, not the driver `STEP_START`; e.g. A5
  driver start 10:45:25Z vs lease start 10:46:30Z. This is consistent with
  `held_device_hours` being measured from the lease context, but a reader comparing the two
  should know the ~65 s import/startup before the lease is not counted.
- The record's `0.534046` and `0.556309` are the unrounded receipt sums rounded to 6 dp; the
  per-arm table is individually rounded, so the table's rounded values sum to 0.534047. This
  is normal rounding, not a discrepancy.
- The proposed fix at RECORD lines 79–87 is technically consistent with the pinned code:
  rename the production table binding to `table_source`, keep `source` from
  `kernel_settings` for the digest, and pass `table_source` to `prompts_for`. I did not test
  the patch because the record explicitly proposes it for a new signed change, not this STOP.

## Conclusion

The central STOP evidence is independently corroborated: the signed note and code/inputs
hashes bind; `SHA256SUMS` passes; all four production legs end with rc 2 and exactly
`STOP: 'sha256'` with empty stdout; all five receipts are protocol stops with zero foreign
processes; the pinned code reproduces a production-only `KeyError('sha256')` at line 757;
the dev-replay set passed; and the receipt `held_device_hours` sum to the stated
0.534046346 / 0.022262601 / 0.556308947. The findings above are documentation, wording,
rounding and locally-unverifiable-remote issues; none changes the STOP classification or
creates evidence of a prediction, label or evaluation output. This verdict is about the
sufficiency of the STOP evidence only, not acceptance of the run or authorization of a
relaunch.

## Recheck — revised RECORD.md (2026-12-08 11:24 UTC)

The coordinator revised `RECORD.md` to address F1–F6. New `RECORD.md` sha256:
`6a4e7da899785b3abfe975707e3679b4ff43f7260402de5cd9787ff6f3e37cbe`. I rechecked the
revised text against the captured evidence:

- **F1:** the four stderr SHA-256 prefixes are now printed in arm order (`1b9e92e2…`,
  `ac2f3f52…`, `b077e367…`, `8e8c7ed2…`); each matches the corresponding
  `captures/legs/*/stderr.txt` and per-leg `SHA256SUMS`.
- **F2:** provenance is now correct: A5 at `bd7c2189` / inputs `561c2e51…`; the three
  controls at `12789891` / inputs `1447c879…`; the four-arm set is 371/371 per arm,
  max |Δp| = 0.0.
- **F3:** the wording now says the vectors were computed in memory at `predictions()`
  line 738 but never persisted, and no prediction artifact was produced; this matches
  the code and the absence of artifacts.
- **F4:** the receipt-vs-timestamp note now records the 0.533888889 h recomputation and
  the ~1.57e-4 h truncation difference; the receipt `held_device_hours` remain the
  recorded measure and the totals are unchanged.
- **F5:** the authorize-schema note now correctly says `authorize.json` stores the
  binding fields and has no separate `approved` field, which is established by the
  sha-bound note it matches.
- **F6:** the remote-root/no-process claim is now properly qualified and does not assert
  a Mac-side process scan.

Residual, non-material: RECORD lines 54–55 still say the `--dev-replay-only` branch
"returns before line 703"; it is an if/else skip rather than a return, and the measure
branch does not execute the production rebinding. This does not change the STOP or the
verdict.

`SHA256SUMS.txt` was regenerated to include `RECORD.md`, `REVIEW.md`, `binding.json` and
all 40 captured files; `sha256sum -c` passes 43/43. The record directory is still
untracked in the working tree at HEAD `82807babad079983c6c738640e65d399938e128d`; no
commit contains this revision yet. When committed, cite the verdict as
`FINAL VERDICT: EVIDENCE SUFFICIENT @ <commit>`.

FINAL VERDICT: EVIDENCE SUFFICIENT
