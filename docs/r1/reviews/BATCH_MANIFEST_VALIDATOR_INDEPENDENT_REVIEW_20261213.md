# Independent re-review — Local batch manifest, ledger and validator

**Task:** `local/20261213-02`

**Candidate reviewed:** `3012a79629249279c0faf943b17c461e66ab2494`

**Candidate branch:** `local-20261213-02-batch-manifest-validator`

**Review branch:** `review-20261213-02-batch-manifest-validator`

**Base:** `70ba7fcee49eb864c6e2a22463c60bade2f50821`

**Review type:** fresh independent synthetic re-review; no candidate code changed

## 1. References and re-review scope

This re-review covers the candidate's compact/camelCase exclusion fix at
`3012a79629249279c0faf943b17c461e66ab2494`. The prior review at
`684e09ff8b092906d6d360ab4ea6b13f560ff0d2` returned `CHANGES REQUIRED` for B1-R after confirming that
B2–B6 were closed.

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
`/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/batch-validator-focused-3012a796-05bMag`.

```bash
env TMPDIR=<fresh> \
  AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b \
  COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 BLIS_NUM_THREADS=1 \
  /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
  -m pytest -q -p no:cacheprovider -rfE r1/tests/test_batch_execution.py
```

Result: **127 passed in 1.44s**.

### Independent synthetic probes

I re-ran the full prior probe matrix against the candidate's public APIs and synthetic fixture builders,
using fresh ledgers/temporary directories and no monkeypatching. Final-tip results:

| Probe | Observed result at `3012a7962` |
|---|---|
| Prior B1 suffix/punctuation variants | All refused |
| Prior B1-R camelCase examples (`gateRead`, `preregisteredGate`, `releaseCandidate`, etc.) | All refused |
| Prior B1-R lowercase `c1chainrebind` / `d3cengineeringsmoke` | Both refused |
| `reserve(root-1)` before `root-0` | Refused; strict roster order retained |
| Retry allowlist `operator_error` / `refused_invocation` | Both refused |
| CNY + USD roots | Refused; one stage currency required |
| `batch.boundaries=[]` across tasks | Refused; task boundary mandatory |
| `distinct_root_streak=3` | Refused; streak must be 2 |
| `batch.size=1`, `concurrency=2` | Refused; concurrency cannot exceed batch size |
| Close hashes for roster `z-root, a-root, m-root` | Remain in roster order |
| `retry.max_attempts=true` | Now refused; prior non-blocking type observation closed |
| All-lowercase compact protected aliases/concepts | **Still accepted; see B1-R2 below** |

### Full-suite status

The coordinator-reported matched base result remains **94 failed, 5597 passed, 179 skipped, 28 errors**.
No matched tip full-suite result was available to this reviewer. I did not independently run either full
suite and make no full-suite acceptance claim here.

## 3. Closed findings

### B2–B6 remain closed

The strict roster-order, infrastructure-only retry allowlist, fixed two-root streak, single-stage
currency, mandatory task boundary, concurrency/size constraint, roster-ordered close hashes and Compute
projection constraints all remain enforced. The prior probes continue to refuse as intended, and the
handshake still clearly discloses the canonical-ledger integration dependency and no-production boundary.

### Prior B1-R listed probes: closed

`r1/c3/batch.py:117-125` now inserts a separator at lowercase/digit-to-uppercase boundaries before
normalization, and `PROTECTED_COMPACT_STEMS` at lines 39-42 includes `c1chainrebind` and
`d3cengineeringsmoke`. Every compact/camelCase probe listed in the prior review is now refused, including
`gateRead`, `preregisteredGate`, `releaseCandidate`, `scoringPipeline`, `analysisHelpers`,
`publicationReady`, `sealedInput`, `unblindResults`, `c1chainrebind` and `d3cengineeringsmoke`.

## 4. Remaining blocking finding

### B1-R2 — All-lowercase compact protected names still bypass exclusion scanning

**Evidence:** CamelCase splitting at `r1/c3/batch.py:118` cannot separate an all-lowercase compact name.
The compact stem set at lines 39-42 still omits compact gate aliases, `blindscore`, and compact forms of
protected release/scoring/analysis/publication/sealed/unblind concepts.

At the exact candidate, `parse_manifest` accepted all of these synthetic manifests:

- `scope.stage_type`: `gateread`, `preregisteredgate`, `blindscore`, `releasecandidate`,
  `scoringpipeline`, `analysishelpers`, `publicationready`, `sealedinput`, `unblindresults`.
- `stage_id`: `gateread`, `releasecandidate`, `GATERead`.
- `root_id`: `blindscore`.

`gateread`, `preregisteredgate` and `blindscore` are compact forms of protected aliases. The remaining
examples embed protected release/scoring/analysis/publication/sealed/unblind concepts without separators
or camelCase boundaries, so neither the token check nor the current compact stem check sees them.
`GATERead` also bypasses the lowercase-to-uppercase split because the boundary is uppercase-to-uppercase.

**Impact:** B1 remains only partially closed. The card requires refusal of any one-shot path, and the
runbook excludes gate, release, C1 formal read/chain rebind, scoring, analysis, publication, sealed or
unblinded work. All-lowercase compact identifiers remain a direct policy bypass.

**Required direction:** Cover the remaining compact protected aliases and compact protected concepts in
the compact check (including `gateread`, `preregisteredgate`, `blindscore`, and compact forms of the
protected token set), or apply an equivalent canonicalization that does not depend on camelCase input.
Add regressions for the accepted probes above.

## 5. Non-blocking observations

- The “different checkout” re-entry test changes the working directory but keeps the same `PYTHONPATH`
  code tree; the concurrency test uses threads rather than separate processes. The implemented `flock`
  is process-safe, but the evidence wording should be narrowed or the tests strengthened.
- The matched tip full-suite result remains required for the card's full-suite acceptance condition.
- The prior force-with-lease process incident is being disclosed separately by the coordinator; this
  round used no rebase or force-push.

## 6. Verdict

The prior B1-R probes and B2–B6 are closed, and the focused suite passes. B1-R2 remains a blocking
one-shot exclusion bypass for all-lowercase compact protected names.

FINAL VERDICT: CHANGES REQUIRED
