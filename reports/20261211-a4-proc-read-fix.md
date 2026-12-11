# local/20261210-01 — A4 direct `/proc` reader (DONE, accepted)

for: compute

**Task ID.** `local/20261210-01`, P0 A4 runner blocker from Compute 215/216.

**Base.** Published `origin/main` `673d5ff6317fa18571ceb20ade4dfe83d49727b6`.

**Published.** The coordinator merged the reviewed candidate and review-only tip at
`1353f8fb2d75151983749a45772816a4e09218db`; `release.py` is unchanged.

**Deliverable branch.** `local-20261211-a4-proc-read` at
`faaf7cc4da6b86451a91990bc2e87c572451a408`, pushed.

**Review branch.** `review-20261211-a4-proc-read` at
`8e6edb0318c6f18fd8a5a61ede4128b8cdc19346`, pushed:
**FINAL VERDICT: ACCEPTED WITH MINORS** for exact candidate `faaf7cc4d`. The one
minor is non-blocking: strict whole-field UTF-8 decoding can STOP on an unrelated
non-UTF-8 environment byte.

## Result (five lines)

- Replaces all four faulty `tr "\0" "\n" /proc/<pid>/{cmdline,environ}` calls
  with one direct Python byte reader; no proc-field subprocess remains.
- Preserves the former NUL-to-newline wire form, including the trailing newline
  used by `server_args_sha256`, and keeps every argv/environment/digest/isolation
  check unchanged.
- Adds real-subprocess-generated NUL fixtures, a legacy-`tr` failure regression,
  missing/invalid-field refusals, and a Linux live-`/proc` test (skipped on macOS).
- The independent operand audit found no second `tr`-kind fault in `a4_run.py`,
  `a4_freeze.py` or `a4_contract.py`; `release.py` and all signed files are unchanged.
- No host job, GPU lease, credential, label, evaluation value or signed file was
  touched. This unit does not authorize A4 prediction or any test/evaluation release.

## Tests

- Focused `r1/tests/test_c3_a4_run.py`: **93 passed, 1 skipped in 39.14 s**.
  The skip is the Linux live-`/proc` test on macOS; the process-generated fixture
  and old-operand regression run here.
- Independent focused rerun: **93 passed, 1 skipped in 40.08 s**.
- `python -m py_compile` and `git diff --check`: **PASS**.
- Matched full `r1/tests`, serial, fresh `TMPDIR` per lane,
  `PYTHONDONTWRITEBYTECODE=1`, no cacheprovider, one-thread BLAS/OpenMP,
  `AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b` at
  `9bb416805175149eb87b71f28d77530572aa4bce`, LightGBM absent:
  - Base `673d5ff63`: **162 failed, 5336 passed, 183 skipped, 2 warnings,
    27 errors in 772.21 s**.
  - Tip `faaf7cc4d`: **163 failed, 5337 passed, 184 skipped, 2 warnings,
    27 errors**.
  - First exact comparison: **189 base IDs / 190 tip IDs**, with one extra tip ID:
    `r1/tests/test_t1_g5_job.py::test_job_stops_and_refusals`.
- That extra ID is a pre-existing value-sensitive assertion, not an A4 regression:
  the test rejects the literal substring `"7006"` anywhere in JSON, and a generated
  `deadline_epoch` contained it. The same test fails identically when run alone on
  **both base and tip (2/2 each)**. A full base rerun in the same window again gave
  **162 failed, 5336 passed, 183 skipped, 27 errors** and the same 189 IDs.
- The coordinator's independent tier-E recheck records the matched-suite result as
  **0 new failures** (with the same flaky `test_t1_g5_job` failure disclosed) and
  accepted the exact candidate with minors before publication.
- Compute independently ran the focused suite on Linux twice: **94 passed in
  75.70 s** and **94 passed in 77.58 s**, including the live `/proc` test skipped on
  macOS.
- The first matched-suite job `bash-5eb00be2357b4b45` was discarded because
  `AR_HARNESS_ROOT` was unset; it produced 78 identical collection errors and ran
  no tests. It is not evidence. The valid tip job is `bash-579dc6c0bef84315`.

## Independent review

Fresh tier-E reviewer `a4-proc-reviewer` did not write or edit the candidate. It
reviewed exact tip `faaf7cc4d`, reran the focused file once, and audited every
remaining command site. Findings: **no blocking, major or minor findings**. The
coordinator's independent recheck additionally returned **FINAL VERDICT: ACCEPTED
WITH MINORS @ faaf7cc4da6b86451a91990bc2e87c572451a408** after the Linux and
matched-suite conditions were cleared. Review file:
`docs/r1/reviews/A4_PROC_READER_REVIEW_20261211.md`; coordinator recheck:
`docs/r1/reviews/A4_CODE_CLAUDE_RECHECK_20261210.md`.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Base commit | `673d5ff6317fa18571ceb20ade4dfe83d49727b6` |
| Published merge | `1353f8fb2d75151983749a45772816a4e09218db` |
| Candidate tip | `faaf7cc4da6b86451a91990bc2e87c572451a408` |
| Candidate patch versus base | `2d7451e39bdda6111214a78e9ec4ee3aff0cf0819391f9529154fd236219c46b` |
| `r1/c3/a4_run.py` | `1c7542d64bd38c04b20dd36a166375d55fce02cfb0c0c019ac11930e753e49a0` |
| `r1/tests/test_c3_a4_run.py` | `1d48e41bd0d979cc46a76f497908c413a94076a048043a00e3e254e14707acd9` |
| `r1/c3/release.py` (base = tip) | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Final review tip | `8e6edb0318c6f18fd8a5a61ede4128b8cdc19346` |
| Final review file | `c8e002f52c811240c13397084a3c610a33463cb43edcac34b12b2b87125a046c` |
| Initial review tip | `ecf829ccfac38147a6ec679d5a3190391e14a827` |
| Initial review file | `78d94e8935121df8632b6fc2545589c74823b0fa5e4434a75430505f047c5c93` |
| Coordinator recheck file | `b7495917942565c64aa6d20be57a8bf0018449e18da94cc3c9947cae7014b0d8` |
| Compute 217 Linux-check report | `43092cdbb138e1f57cd2eababaff2fb7f131d7c6ee5452aec152fafcc4b08b89` |
| Signed A4 amendment (unchanged) | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Attempt-f inputs manifest (unchanged) | `ab6d82394bdc02da2dd0ed9651b82553fdc052fc19ae46cf859fc5a509583b23` |
| Attempt-h measure STOP (unchanged) | `590645acac493ff4694296516a6e6f06f8a2afa358bcb2860f8168f0eac39011` |
| First base full-suite log | `4fa0450685abf9db515de834b5e944fd61d133d50f3c67f61895ce961671a086` |
| First base failure IDs | `fbc2c44ca23b244f86f6443cdd182cb879806ead396a73582f85a1ec8a7da56f` |
| Tip full-suite log | `4580795fa7a28001713803a67773ff318c0d4348d5a12c90cef65a5c8f0ff44c` |
| Tip failure IDs | `24c4e721ee11476daabad95bb99f4690fcd6565fe4d94cd34a7fdeb9af2ac86b` |
| Base-rerun full-suite log | `a72d8b2f01c733985514754d0faacb6017ac162fbe4d7e73367ce9667d998d67` |
| Base-rerun failure IDs | `fbc2c44ca23b244f86f6443cdd182cb879806ead396a73582f85a1ec8a7da56f` |

Full-suite logs, exact failure-ID lists and their checksums are beside this report
under `reports/20261211-a4-proc-read-*`.

## Exact Compute handoff — new attempt `i` from published `1353f8fb2`

Do **not** rerun attempts `a4-build-inputs-20261211c/d/e/f` or
`a4-preflight-20261211g/h`. Attempt `f` is the valid inputs bundle; `g` was an
operator picker error; `h` is the preserved `tr` STOP. Compute 217 records no live
Paper B job.

Use a **fresh full detached checkout** of published commit
`1353f8fb2d75151983749a45772816a4e09218db`; `git status --porcelain` must be empty.
Keep the existing pinned server wrapper and argv. The following are the exact
runner commands and lease-pin updates:

```bash
ssh -o BatchMode=yes experiment_zhixu
EXEC_COMMIT=1353f8fb2d75151983749a45772816a4e09218db
RUN=/data1/zli538/a4_preflight_20261211i
CODE="$RUN/code"                         # fresh FULL detached $EXEC_COMMIT checkout
cp /data1/zli538/a4_preflight_20261211h/runtime.json "$RUN/runtime.json"
cp /data1/zli538/a4_preflight_20261211h/lease.json "$RUN/lease.json"
export CUDA_VISIBLE_DEVICES=GPU-...      # one leased RTX 6000 Ada UUID
cd "$CODE"

pin_lease() {
  python - "$RUN/lease.json" "$1" "$2" <<'PY'
import hashlib, json, pathlib, sys
lease_path = pathlib.Path(sys.argv[1])
key, receipt_path = sys.argv[2], pathlib.Path(sys.argv[3])
raw = receipt_path.read_bytes()
lease = json.loads(lease_path.read_text())
lease[key] = {"path": str(receipt_path.resolve()), "sha256": hashlib.sha256(raw).hexdigest()}
lease_path.write_text(json.dumps(lease, indent=1, sort_keys=True) + "\n")
PY
}

# Start the pinned measurement server with the existing wrapper; set MEASURE_PID.
python -m r1.c3.a4_run measure \
  --runtime "$RUN/runtime.json" --lease "$RUN/lease.json" \
  --endpoint http://127.0.0.1:18080 --server-pid "$MEASURE_PID" \
  > "$RUN/measurement.json"
pin_lease preflight_measurement "$RUN/measurement.json"
PEAK_MIB=$(python -c 'import json,sys; print(int(json.load(open(sys.argv[1]))["peak_mib"]))' "$RUN/measurement.json")

# Admission is before the prediction server loads.
python -m r1.c3.a4_run admit \
  --runtime "$RUN/runtime.json" --lease "$RUN/lease.json" \
  --preflight-peak-mib "$PEAK_MIB" > "$RUN/admission.json"
pin_lease admission "$RUN/admission.json"

# Start the pinned prediction server with the existing wrapper; set PREFLIGHT_PID.
python -m r1.c3.a4_run preflight \
  --runtime "$RUN/runtime.json" --lease "$RUN/lease.json" \
  --admission "$RUN/admission.json" --endpoint http://127.0.0.1:18080 \
  --server-pid "$PREFLIGHT_PID" --preflight-peak-mib "$PEAK_MIB" \
  > "$RUN/preflight.json"
```

Report the measurement/admission/preflight receipt hashes, peak and admission
floor, leased UUID, actual argv, `/props`, co-tenancy and any STOP. The train/dev
dry-run still waits for the signed `R1-A4-PREDICT-ONLY` note. The coordinator must
update that draft's `code_commit` and `a4_run.py` SHA-256 binding to the published
execution commit and re-route the note; the signed amendment does not pin the runner.

## Jobs and recorded IDs

- Valid Local tip-suite job: `bash-579dc6c0bef84315` (completed).
- Same-window base rerun: `bash-6b438c41eb7d4379` (completed).
- Redundant tip rerun `bash-a5aa2eeeb9784261`: **killed** after the coordinator's
  independent recheck cleared the condition and published the fix; it is not evidence.
- Discarded Local job: `bash-5eb00be2357b4b45` (missing harness root; not evidence).
- Compute stable IDs: `a4-build-inputs-20261211f` complete rc 0;
  `a4-preflight-20261211g` rc 7 operator error; `a4-preflight-20261211h` rc 2
  preserved `tr` STOP. Compute 217 records no live Paper B job.
- No Local host job or remote submission exists. Attempt `i` has not been created.

## Decided alone and next

Used a direct byte reader rather than a shell/stdin workaround; preserved the
former text/hash wire form; kept the synthetic proc tree injectable only through
`PROC_ROOT` for portable tests; made no change to signed or frozen scope. The dirty
assigned worktree was left untouched: its 16 parked paths all match published
`1afa7d62`, and its branch is 2,080 commits behind current `main` with 0 ahead/0
behind its own remote tip.

The sandbox denies writes to `~/PaperB_evidence`, so the value-free full-suite
evidence is preserved in this report branch for the coordinator's normal Git backup.
After this report, fetch the queue again. A4 is published and cleared for Compute's
attempt `i`; the next ready Local card is the ordered D.3c sidecar-digest unit.
