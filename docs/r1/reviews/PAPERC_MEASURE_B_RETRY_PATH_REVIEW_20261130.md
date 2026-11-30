# Tier E review: Paper C (b) retry decision after the worker-runtime STOP

**Candidate commit:** `6865a0fd6f6674547c8d120dc730c6ae86c7a60f` (local task `local/20261130-18`, base `4f33f5f8…`)

**Scope:** This review covers the decision and the operator procedure only. I checked them against the runner excerpt at pin `9f8edcc1…`, `audit.worker_runtime`, `audit._published_bytes_ref`, the STOP record, the run driver, the signed note, the signed spec, the PLAN rules and the R1-PAPERC-MEASURE-B-LAUNCH row. I also used the 13:30 STATE and the D.3a window receipt. I used no tools, live hosts or file edits.

## Recommendation B

The candidate recommends B, a fresh attempt ID with a re-rendered spec and note and a new author signature. The record supports this.

- The spec binds `attempt_id` and all three path patterns to `20261130T0300Z`.
- The runner's plain `out.mkdir()` and `scratch.mkdir()` raise on an existing leaf.
- The driver refuses an existing `out` or `scratch` before invoking the runner.
- Rule 5 forbids resuming into an old directory.
- Rule 6 makes a STOP a result.
- The note lists a runtime mismatch as a STOP.

The candidate correctly treats moving the leaves aside as a workaround outside the signed authorization. A signed-file change is Level 2, so the new signature is required.

## Findings re-checked

| ID | Check at the candidate | Status |
|---|---|---|
| F1 same-pin reissue | `_authorized` reads only the fixed `AUTHORIZATION` path. It requires `task: local/20261127-19b`, `approved: true`, `paper_commit == HEAD`, and `spec_sha256` equal to the passed spec bytes. It also requires the `\| R1-PAPERC-MEASURE-B-LAUNCH \|` line to contain the note digest, a `docs/r1/reviews/[A-Z0-9_]+.md` review with a matching digest, and exact lines `Code-Commit: <HEAD>` and `Verdict: ACCEPTED`. The candidate keeps the pin, the path, the task and `approved: true`. It binds the new spec and review and puts the new digest in the existing row. The original note is archived rather than deleted (Rule 2), and the replacement needs explicit author approval (Level 2). The additive-note alternative is correctly costed as a code change with a new pin. | Closed |
| F2 audit exclusion | Before 20:46Z the candidate admits only roots expected to finish before that bound, and only with both windows clear. From 20:46Z it waits for the D.3a completion record. This matches the 13:30 STATE ("from 20:46Z until the audit is sealed"). It also states the receipt's trigger, which is the chunk-49 seal, and treats 10 h as a planning reservation. | Closed |
| F3 endpoint | `LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1` is exported, which matches the runner's equality check against `proposer["base_url"]`. The endpoint, lease and two-hop route are rechecked at dispatch and after reconnect. | Closed |
| F4 fetch/ancestor | The procedure runs `git fetch origin` and `merge-base --is-ancestor HEAD origin/main` with fail-closed exits. The prose also requires an authority refresh immediately before each root, which matters because `_published_bytes_ref` needs fetched `origin/main` to equal the live remote. | Closed |
| F5 parents/cwd | `cd "$PAPER"` keeps `r1` importable from the paper root for the `audit` parents check. `PYTHONPATH="$PAPER/paperC/src"` satisfies the `parents[3]` check. The procedure creates only the common parents, so the runner still creates each leaf. It checks freshness of the seal destination and both leaves, and requires each CLI path to match the new spec, which covers the runner's lack of a path check. | Closed |
| F6 source gaps | The candidate cites the pinned STOP record, the driver, the runner lines, the note, the spec, PLAN §10, Compute review F6 and the D.3a receipt. Each claim I checked matches its source. | Closed |

The PATH fix is correct. `worker_runtime` resolves `python3` through the inherited `PATH`. The candidate prepends the signed venv `bin` and asserts the result with `command -v`, which matches the expected `worker_python`. The four thread caps, the 16-worker limit and the ten-free-CPU floor are kept.

## Non-blocking notes

1. The snippet omits `AR_HARNESS_ROOT` and `PYTHONDONTWRITEBYTECODE=1` from the driver. The runner's harness-pin and clean-tree checks would fail closed without them, but Compute should carry both forward.
2. The Level 0 table lists "a retry after an infrastructure failure in a new attempt directory." The candidate could say in one sentence why that provision does not apply here. The new attempt ID changes the signed spec, and the note classifies a runtime mismatch as a STOP.
3. The review the reissued note binds must contain `Code-Commit:` and `Verdict: ACCEPTED` as exact whole lines, not just as substrings.

## Open issues

None blocking.

Verdict: ACCEPTED
