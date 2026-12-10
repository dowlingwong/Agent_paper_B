# HPO-REF remedy B — independent tier-E review

| | |
|---|---|
| Reviewed deliverable tip | `1d505a95103bd9573d2f86f8cd423c8ce26ac6ff` |
| Deliverable branch | `compute-20261210-hpo-remedy-b` (at the reviewed tip) |
| Base | `origin/main` `0b303864d3f941c1a26f35468e72bdd882141466` |
| Review branch | `review-20261210-hpo-remedy-b` (this review commit on top of `1d505a95`) |
| Review date | 2026-12-10 |
| Queue card | `origin/coord/coordinator:tasks/compute/20261210-01-hpo-ref-prep.md`, section "Attempt-2 STOP (compute 192) — prepare remedy B" |

## Independence and scope

I am a fresh tier-E reviewer and did not write this deliverable. I worked only in the designated
worktree and did not modify `r1/`, `r1/authorizations/` or `r1/reports/hpo_ref_remedy_b_20261210/`;
the only file I created is this review. I did not push, SSH, start any job, or read labels or sealed
data. I did not read the live `/work` stage; the sealed-scene evidence below is the committed capture
`captures/check-completion-20261210.json`, cross-checked against the committed plan and preflight
captures left by remedy A. I did not run the full suite; the full-suite evidence is inspected from
`captures/suite-comparison.txt` and the two failure-list captures, and the focused command was run
myself (below).

**Tip churn.** The lead first announced `e8ae6db8c`, then the final tip `1d505a95`. At
`e8ae6db8c` the refreshed `captures/SHA256SUMS` contained a self-entry and `shasum -a 256 -c` failed
(that entry hashed neither the file with nor without itself). `1d505a95` removes only that self-entry;
the manifest then verifies 6/6. This review is of `1d505a95` only.

## What I checked

### 1. Base, branch and scope

```text
$ git rev-parse HEAD
1d505a95103bd9573d2f86f8cd423c8ce26ac6ff
$ git merge-base HEAD origin/main
0b303864d3f941c1a26f35468e72bdd882141466
$ git show --stat 1d505a95
 docs/r1/reports/hpo_ref_remedy_b_20261210/captures/SHA256SUMS | 1 -
 1 file changed, 1 deletion(-)
$ git diff --name-status origin/main...HEAD
A  docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md
A  docs/r1/reports/hpo_ref_remedy_b_20261210/RECORD.md
A  docs/r1/reports/hpo_ref_remedy_b_20261210/captures/SHA256SUMS
A  docs/r1/reports/hpo_ref_remedy_b_20261210/captures/check-completion-20261210.json
A  docs/r1/reports/hpo_ref_remedy_b_20261210/captures/probe-latency-20261210.json
A  docs/r1/reports/hpo_ref_remedy_b_20261210/captures/probe-latency-metadata-20261210.json
A  docs/r1/reports/hpo_ref_remedy_b_20261210/captures/suite-comparison.txt
A  docs/r1/reports/hpo_ref_remedy_b_20261210/captures/suite-failures-base.txt
A  docs/r1/reports/hpo_ref_remedy_b_20261210/captures/suite-failures-tip.txt
M  r1/c3/audit.py
M  r1/c3/d3/hpo_stage.py
A  r1/tests/test_d3_hpo_completion.py
M  r1/tests/test_d3_hpo_stage.py
$ git diff --check origin/main...HEAD && echo clean
clean
```

The two reviewed production files and the tests are the only non-`docs/` changes. The protected
authorial inputs are untouched: `git diff --name-status origin/main...HEAD --
docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
docs/r1/authorizations/hpo_ref_20261210.md docs/r1/authorizations/hpo_ref_20261210b.md` returned
nothing. No grid/seed/W/cap/repetition change appears in the diff; the only line matching those
terms is the completion's reuse of `plan["repetitions"]`. No `jsonl`/`parquet`/`csv`/results/audits/
table artefact is added: `git diff --name-only origin/main...HEAD` has no such path. The branch also
contains a merge of `origin/main`; `git diff --name-only f2e134ce..HEAD` (f2e134ce is the sealed
plan's `code_commit` in the committed plan capture) shows only `docs/`, `r1/tests/`,
`r1/c3/audit.py` and `r1/c3/d3/hpo_stage.py`, so the completion's "no unauthorised code delta"
test is satisfiable from this tip.

### 2. Retry and preserved probe cause (`r1/c3/audit.py::worker_runtime`)

`WORKER_PROBE_ATTEMPTS = 3` and `WORKER_PROBE_RETRY_SECONDS = 30.0` are module constants
(lines 187–188). The probe loop (lines 221–261) has the intended split:

```python
except (subprocess.CalledProcessError, PermissionError) as exc:
    # interpreter refused/failed, or filesystem refused: a pin/permission problem.
    last_error = exc; failed_attempt = attempt; break
except (OSError, ValueError, subprocess.SubprocessError) as exc:
    last_error = exc; failed_attempt = attempt
    if attempt < attempts:
        time.sleep(max(0.0, float(retry_seconds))); continue
    break
...
if observed is None:
    elapsed = time.perf_counter() - started
    cause = f'{type(last_error).__name__}: {last_error}' ...
    detail = (f'STOP: worker python probe failed after {failed_attempt} attempt(s) '
              f'in {elapsed:.3f}s (including retry waits): {cause}; '
              f'command={command!r}; timeout=30s; retries={attempts - 1}')
    raise ValueError(detail) from last_error
```

- Only transient launch/decode failures (`OSError`, `ValueError` including JSON/Unicode decode,
  `SubprocessError` including `TimeoutExpired`) are retried.
- `CalledProcessError` (interpreter ran and failed) and `PermissionError` are explicit non-retry
  cases. The identity/version/path comparison is after the loop and is never retried; a mismatch is
  still `STOP: worker interpreter, versions, or package list mismatch`.
- A successful result breaks the loop and the identity check runs once. There is no path that audits
  or re-probes a result.
- The final `ValueError` keeps the last exception as `__cause__` and names its class, message,
  elapsed seconds (including sleeps), command, per-attempt timeout and retry count.
- Timing is bounded: 3 attempts at 30 s each plus two 30 s sleeps = 150 s worst case. The new tests
  inject `retry_seconds=0`, so they exercise the branch without waiting.

Focused checks `test_worker_probe_retries_only_transient_failures`,
`test_worker_probe_does_not_retry_an_identity_mismatch`,
`test_worker_probe_does_not_retry_a_nonzero_interpreter` and
`test_worker_probe_failure_preserves_the_cause` pass.

### 3. `complete-audits` / `check-completion` and note binding

`check_completion` (line 1228) is read-only and returns the scene; `complete_audits` (line 1350)
requires `--note`, applies the CPU block/thread caps, runs `_completion_scene` (line 1139) before
the lease and again inside `_cpu_lock`, then calls `_complete_audits_locked` (line 1376). The checks
I traced:

- **Sealed scene, before and after.** `_completion_scene` verifies the plan's own canonical
  `plan_sha256`, requires `plan.json`/`preflight.json`, requires `STOP.json` with `status: STOP`, and
  refuses an existing `outcome_table.json`, `stage.json`, `completion.json` or `COMPLETION-STOP.json`.
  It then calls `_verify_manifest(run, run/"SHA256SUMS", allow_extra=False)` (lines 1106–1131): every
  listed file must exist, not be a symlink, and hash-match, and any extra file is refused.
- **Exact 216/36 split.** It parses `campaigns.json` (252 records), requires the exact plan grid ID
  set, requires each campaign path to be under `run/campaigns` with `charged_runs.json`, counts
  exactly 216 completed non-`tabular_mlp` audits (each with `outcome_row.json`, `g7_audit.json`,
  `SHA256SUMS`), and exactly 36 missing `tabular_mlp` audits. It refuses a missing audit directory
  that already holds any file, and records the empty directory (the real capture shows exactly
  `HPO-REF__RS__tabular_mlp__s6201__r0`).
- **No writing into a completed audit.** The audit loop iterates only the 36 missing IDs. The one
  empty failed directory is moved to `run/preserved-empty-audit-dirs/<cid>-empty-probe`; the sealed
  file manifest is file-only, so the move changes no sealed hash. The 216 completed audit
  directories are only read/verified.
- **Fresh cache/scratch/cotenancy.** The completion uses `audit-cache-completion.jsonl`,
  `scratch-completion/<cid>` and `completion-cotenancy.log`; `_complete_audits_locked` refuses if any
  of those already exists. The sealed `audit-cache.jsonl`, `scratch/` and `cotenancy.log` are never
  opened for writing.
- **Prior completion output / changed scene.** Extra files are already refused by
  `allow_extra=False`; the receipt/stage/completion-STOP names and the three completion-work names
  are explicitly refused; the scene is recomputed inside the lease and compared field-by-field
  (`sealed_plan_sha256`, `sealed_preflight_sha256`, `sealed_stop_sha256`, `campaigns_json_sha256`,
  `sealed_manifest_sha256`, counts, missing IDs, empty dirs).
- **Manifest after the audits.** After the 36 audits, `_complete_audits_locked` re-hashes the
  original `run/SHA256SUMS` against the pre-run value and re-runs `_verify_manifest(...,
  allow_extra=True)`. New completion files are additional only; `SHA256SUMS.completion` is then
  written over the whole run tree. The original `STOP.json` is covered by the original manifest and
  is unchanged.
- **Code delta.** `_verify_completion_note` (line 1243) requires `r1/` clean, the note's
  `paper_commit` to equal the completion checkout HEAD, the sealed plan's `code_commit` to be an
  ancestor, and the diff between them to contain no non-`docs/`, non-`r1/tests/` path other than
  `r1/c3/audit.py` and `r1/c3/d3/hpo_stage.py`.
- **Note binding.** The same function requires the signed note (`approved: true`,
  `signed_by: author`), the note's `plan_sha256`, `preflight_receipt`/`preflight_receipt_sha256`,
  `completion_of`, `completion_seal_sha256` and `completion_stop_sha256` to match the sealed
  plan/preflight/manifest/STOP; `completion_audits == 36`, `completion_nodes == tabular_mlp`;
  analysis/predeclaration/harness/data-cache/SMAC/audit/worker pins to match the sealed plan; and
  `launcher_sha256` to equal `sha256_file(Path(__file__))` and to differ from the sealed plan's
  launcher. It probes both pinned interpreters and the host/CPU state (`_host_state` requires
  `deepthought`, user `dwong`, the 0–23 block and free CPUs). No manager call exists in the new
  path.
- **Real-scene evidence.** `captures/check-completion-20261210.json` reports 252 campaigns, 216
  completed audits, 36 missing audits, all 36 missing IDs ending `__tabular_mlp__`, one empty
  directory (`HPO-REF__RS__tabular_mlp__s6201__r0`), 29,937 manifest entries, `sealed_stop_sha256`
  `4062d1c3...`, `sealed_manifest_sha256` `672ad65f...`, plan file `f78d6ffb...` and preflight
  `f3bc87c1...`. The committed remedy-A `captures/plan.json` hashes to `f78d6ffb...`, has canonical
  `plan_sha256` `7d831adc...` (I recomputed it from the file) and the committed
  `captures/preflight.json` hashes to `f3bc87c1...`; the note's plan/preflight fields equal those
  values. The draft's `completion_seal_sha256`/`completion_stop_sha256` equal the check-completion
  capture. The draft's `paper_commit` remains the `<pending: ...>` placeholder, as intended for an
  unsigned draft; `approved: false` and `signed_by: <pending>` also as intended.

### 4. Evidence integrity

```text
$ sha256sum r1/c3/d3/hpo_stage.py r1/c3/audit.py \
    docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md \
    docs/r1/reports/hpo_ref_remedy_b_20261210/RECORD.md
117dd5fa18bad6b31e4d505e03a2425f590a72eda25d093091eb33f604766e8d  r1/c3/d3/hpo_stage.py
efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286  r1/c3/audit.py
263b4c2969fe03a3990282a76058009cf2b1b7a3aafd703dc9957666679b2b91  docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md
a9af901711f4ea6d255741a0838d87edc628f3e884d9610832a228124e901b0e  docs/r1/reports/hpo_ref_remedy_b_20261210/RECORD.md
```

- The note's `launcher_sha256` is `117dd5fa...`, exactly the hash of `r1/c3/d3/hpo_stage.py` at the
  reviewed tip; the note's `paper_commit` is pending, as designed.
- `RECORD.md` records the note hash as `263b4c29...`; it matches the file byte-for-byte.
- Captures manifest:

```text
$ cd docs/r1/reports/hpo_ref_remedy_b_20261210/captures && shasum -a 256 -c SHA256SUMS
check-completion-20261210.json: OK
probe-latency-20261210.json: OK
probe-latency-metadata-20261210.json: OK
suite-comparison.txt: OK
suite-failures-base.txt: OK
suite-failures-tip.txt: OK
```

The six-entry manifest itself is `8c3ca441c67fc16f417597bb937227586b87e7c0af8af843aa6ef4be0ad7d21e`.
The probe-latency metadata's `audit_py_sha256` is `efab80b2...`, matching the reviewed `audit.py`;
the latency capture reports 10/10 launches, min 0.1365 s, median 0.1411 s, max 0.1478 s, far below
the 30 s probe timeout.

Suite evidence (`captures/suite-comparison.txt`): base `145 failed, 5112 passed, 176 skipped,
25 errors`; tip `145 failed, 5123 passed, 176 skipped, 25 errors`; 170 unique failure/error IDs on
each side, `new in tip: 0`, `gone in tip: 0`, `identical set: yes`, and
`diff -u suite-failures-base.txt suite-failures-tip.txt` is empty. I did **not** run the full suite;
these are the recorded captures.

### 5. Focused tests run by me

```text
$ AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/compute/.harness-9bb-clone \
  /Users/wongdowling/anaconda3/bin/python -m pytest -q \
  r1/tests/test_d3_hpo_stage.py r1/tests/test_d3_hpo_runner.py \
  r1/tests/test_d3_hpo_ref.py r1/tests/test_d3_hpo_completion.py
...
FAILED r1/tests/test_d3_hpo_runner.py::test_g6_default_runner_uses_the_bound_openml_cache
1 failed, 63 passed, 2 skipped in 5.90s
```

The 66 collected tests include the 12 new `test_d3_hpo_completion.py` tests (collected 12; all
passed). The one failure is the documented base-environment failure
`test_g6_default_runner_uses_the_bound_openml_cache`: the test file is unchanged between base and
tip, the failing identity comparison is unchanged code, and the same ID is in both recorded
`suite-failures-base.txt` and `suite-failures-tip.txt` (line 63 of each). The two skips are the
absent SMAC3/ConfigSpace environment on both sides. This matches the RECORD's "63 passed, 2 skipped,
plus the documented base environment failure".

## Findings

### Blocking

None.

### Minor

**M1 — full-suite capture is one test short of the reviewed tip.** The reviewed
`r1/tests/test_d3_hpo_completion.py` collects 12 new tests, while `suite-comparison.txt` says the
tip's `+11` passes are "the new remedy-B tests" and `RECORD.md` repeats the `+11` reading. The
failure lists are identical and contain zero new IDs, so this is not a regression, but the recorded
full-suite run cannot have included all 12 new tests; the most likely explanation is that the suite
was run at the 11-test intermediate tip `dff316d2b` and the 12th test was added in `2e27088b4`
(`test_complete_audits_requires_a_completion_note`) after the run. **Fix:** re-run the full suite at
`1d505a95` (or at least `2e27088b4`) and refresh `suite-comparison.txt`, the two failure lists and
`SHA256SUMS`; alternatively record explicitly that the suite was taken at the 11-test tip and that
the 12th test passes in the focused run. The zero-new-failure conclusion is unaffected.

**M2 — `complete-audits --note` help text is wrong.** The parser says
`help="the author-signed remedy-B note (default: the sealed plan's path)"`, but
`complete_audits` explicitly requires `note_path is not None` and the help's default is not used.
**Fix:** change the help to "required" (or implement the documented fallback, which would be wrong
for a completion note because the sealed plan names the prior production note).

**M3 — the note overstates when `COMPLETION-STOP.json` is written.** The draft's STOP bullet says a
sealed-manifest mismatch, a prior completion output or a held CPU lease writes
`COMPLETION-STOP.json`. In code those failures occur in `_verify_completion_note`,
`_completion_scene`, or `_cpu_lock` before the `try` in `_complete_audits_locked`; `main` only
prints `STOP: ...` and returns 2, leaving the scene untouched and writing no completion STOP. The
behavior (not writing into a scene that just failed verification) is defensible; **fix:** state that
pre-lease refusals write nothing, and only post-lease audit/table failures write
`COMPLETION-STOP.json`.

### Nits

**N1.** `RECORD.md` labels `2e27088b4` the "Code commit" while the reviewed tip is `1d505a95`
(docs-only commits after it). Say "code commit 2e27088b4; reviewed tip 1d505a95" to avoid the
appearance that the suite/note captures were taken at `2e27088b4`.

**N2.** `worker_runtime`'s final message always reports `retries={attempts - 1}` (configured
retries), even when a non-retryable `CalledProcessError` fails on attempt 1 and no retry happened.
Report the actual retry count, or label the field "configured retries". The cause/class/message/
elapsed/command preservation itself is correct.

**N3.** No focused test exercises the new `_subprocess_audit` non-zero-rc evidence path
(`probe_failure.json` with rc/stdout/stderr/elapsed), and no test exercises the
`_verify_completion_note` unauthorised-code-delta refusal. Both are implemented and inspected; add
synthetic tests so the evidence path is regression-covered.

**N4.** For parity with the stage's `_verify_signed`, `_verify_completion_note` checks
`plan["audit_worker"] == preflight["audit_worker"]` but not `plan["worker"]` against the observed
campaign worker (it only checks `preflight["worker"]`). The completion runs no campaign worker, so
the impact is low, but the extra check is cheap.

## Required hashes

| Item | SHA256 |
|---|---|
| `r1/c3/d3/hpo_stage.py` (also the note's `launcher_sha256`) | `117dd5fa18bad6b31e4d505e03a2425f590a72eda25d093091eb33f604766e8d` |
| `r1/c3/audit.py` (also probe metadata's `audit_py_sha256`) | `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` |
| Completion note draft (recorded in `RECORD.md`) | `263b4c2969fe03a3990282a76058009cf2b1b7a3aafd703dc9957666679b2b91` |
| `RECORD.md` | `a9af901711f4ea6d255741a0838d87edc628f3e884d9610832a228124e901b0e` |
| `captures/SHA256SUMS` | `8c3ca441c67fc16f417597bb937227586b87e7c0af8af843aa6ef4be0ad7d21e` |
| `captures/check-completion-20261210.json` | `981f27d26f8723d733703783dbe7522d290860d59e0a23a6a4e87729d0d67822` |
| `captures/suite-comparison.txt` | `3186581f5a2085a26c437838878b4085ee4780d32d2ef59fc2c2ae881e05acd9` |
| `captures/suite-failures-base.txt` = `captures/suite-failures-tip.txt` | `d3ff51fd39cc245aae9461be3890639a57a0cefb2504c02c24eba74f24989247` |

## Verdict

The engineering is sound: the probe retry is bounded and correctly excludes identity/permission
failures, the final cause is preserved, and the completion path verifies the sealed plan, preflight,
STOP and manifest before and after, refuses extra/changed files and prior output, preserves the
empty failed audit directory, uses fresh cache/scratch/cotenancy, binds the new launcher and code
delta, and makes no manager call. The minor findings are evidence/documentation corrections, not
functional defects. I did not run the full 12-minute suite; the recorded capture shows identical
failure sets and zero new failure IDs, and the focused suite passes apart from the known base
environment failure.

ACCEPTED WITH MINORS
