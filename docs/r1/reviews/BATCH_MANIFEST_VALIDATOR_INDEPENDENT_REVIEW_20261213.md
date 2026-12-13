# Independent re-review — Local batch manifest, ledger and validator

**Task:** `local/20261213-02`

**Candidate reviewed:** `e927870f856e3e6cc455b6b511109d3ccc32a671`

**Candidate branch:** `local-20261213-02-batch-manifest-validator`

**Review branch:** `review-20261213-02-batch-manifest-validator`

**Base:** `70ba7fcee49eb864c6e2a22463c60bade2f50821`

**Review type:** fresh independent synthetic re-review; no candidate code changed

## 1. References and re-review scope

This re-review covers the candidate's compact fail-closed exclusion fix at
`e927870f856e3e6cc455b6b511109d3ccc32a671`. The prior review at
`3012a79629249279c0faf943b17c461e66ab2494` returned `CHANGES REQUIRED` for B1-R2 after confirming that
B1-R and B2–B6 were closed.

I re-read the task card, planning runbook, candidate implementation/tests/reports, Compute's delivered
interchange schema and Compute delivery report. Reference revisions are unchanged:

- Task card: `origin/coord/coordinator:tasks/local/20261213-02-batch-manifest-validator.md`.
- Runbook: planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`, blob
  `d48247bf70c4389c50003c85dfa0448db9e1af33`.
- Compute schema: tip `21a47d9e57a950e120a118b487a4549dbbe65db3`, SHA-256
  `3b736c742a65fc58df6dad1c265fc77cababeed6060f4e05186b6328a73a085d`.
- Compute report: `origin/coord/compute:reports/20261213-02-batch-host-adapter.md`.

The candidate was tested in a separate detached worktree. This round did not rebase or force-push the
review branch; the updated review record is committed normally on the current review tip.

No remote job, SSH access, credential, sealed input, evidence partition, scheduler submission or
production enablement was used. I did not start a full suite.

## 2. Checks run at the exact candidate

### Focused suite

Interpreter: Python 3.11.5; pytest 7.4.0. Fresh temporary directory:
`/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/batch-validator-focused-e927870f-RrQDlG`.

```bash
env TMPDIR=<fresh> \
  AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b \
  COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 BLIS_NUM_THREADS=1 \
  /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
  -m pytest -q -p no:cacheprovider -rfE r1/tests/test_batch_execution.py
```

Result: **140 passed in 1.04s**.

### Independent synthetic probes

I re-ran the full prior probe matrix against the candidate's public APIs and synthetic fixture builders,
using fresh ledgers/temporary directories and no monkeypatching. Final-tip results:

| Probe | Observed result at `e927870f8` |
|---|---|
| Original B1 suffix/punctuation variants | All refused |
| B1-R camelCase examples (`gateRead`, `preregisteredGate`, `releaseCandidate`, etc.) | All refused |
| B1-R lowercase `c1chainrebind` / `d3cengineeringsmoke` | Both refused |
| B1-R2 lowercase `gateread`, `preregisteredgate`, `blindscore`, `releasecandidate`, `scoringpipeline`, `analysishelpers`, `publicationready`, `sealedinput`, `unblindresults` | All refused |
| B1-R2 `stage_id=gateread`, `releasecandidate`, `GATERead`; `root_id=blindscore` | All refused |
| Additional compact concepts `mygateStage`, `presealedData`, `unblinding`, `freezer`, `blinding` | All refused |
| Compact-start C1 probe `c10` | Refused |
| `reserve(root-1)` before `root-0` | Refused; strict roster order retained |
| Retry allowlist `operator_error` / `refused_invocation` | Both refused |
| CNY + USD roots | Refused; one stage currency required |
| `batch.boundaries=[]` across tasks | Refused; task boundary mandatory |
| `distinct_root_streak=3` | Refused; streak must be 2 |
| `batch.size=1`, `concurrency=2` | Refused; concurrency cannot exceed batch size |
| `retry.max_attempts=true` | Refused |
| Close hashes for roster `z-root, a-root, m-root` | Remain in roster order |

### Full-suite status

The coordinator-reported matched base result remains **94 failed, 5597 passed, 179 skipped, 28 errors**.
No matched tip full-suite result was available to this reviewer. I did not independently run either full
suite and make no full-suite acceptance claim here.

## 3. Findings closure

### B1, B1-R and B1-R2 — One-shot exclusion bypasses: closed

`r1/c3/batch.py:43-47` adds compact protected concepts for gate, release, scoring, analysis, publication,
sealed, unblind, blind and freeze. `_refuse_protected` at lines 122-132 now rejects those concepts anywhere
in the compact form and rejects compact identifiers starting with `c1`, in addition to the existing
camelCase/token/stem checks.

Every previously accepted bypass probe is now refused, including the all-lowercase compact forms and
`GATERead`. Additional compact concept probes also refuse. The conservative matching intentionally
refuses ambiguous identifiers such as `aggregate`; this is fail-closed behavior, not a remaining bypass.

### B2–B6 remain closed

The strict roster-order, infrastructure-only retry allowlist, fixed two-root streak, single-stage
currency, mandatory task boundary, concurrency/size constraint, roster-ordered close hashes and Compute
projection constraints all remain enforced. The prior probes continue to refuse as intended. The
handshake still clearly discloses the canonical-ledger integration dependency and no-production boundary.

## 4. Blocking findings

**None found at this candidate.**

## 5. Non-blocking observations and remaining external gates

- The matched tip full-suite result remains required for the card's full-suite acceptance condition;
  this review did not run or independently verify it.
- The canonical durable-ledger integration remains a separate coordinator card and a precondition for
  production enablement, as `SCHEMA_HANDSHAKE.md` explicitly states.
- The “different checkout” re-entry test changes the working directory but keeps the same `PYTHONPATH`
  code tree; the concurrency test uses threads rather than separate processes. The implemented `flock`
  is process-safe, but the evidence wording should be narrowed or the tests strengthened.
- Compact exclusion matching is intentionally conservative and may refuse ambiguous non-protected-looking
  identifiers such as `aggregate` or `c10`; the code documents this fail-closed tradeoff.

## 6. Verdict

All reported blockers are closed at this candidate, the focused suite passes, and the independent probe
matrix finds no remaining fail-open path. Acceptance remains subject to the separately captured matched
full-suite check and the documented coordinator integration/production gates.

FINAL VERDICT: ACCEPTED
