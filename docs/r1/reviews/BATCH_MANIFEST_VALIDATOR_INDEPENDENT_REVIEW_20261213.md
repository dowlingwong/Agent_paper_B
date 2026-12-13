# Independent re-review — Local batch manifest, ledger and validator

**Task:** `local/20261213-02`

**Candidate reviewed:** `684e09ff8b092906d6d360ab4ea6b13f560ff0d2`

**Candidate branch:** `local-20261213-02-batch-manifest-validator`

**Review branch:** `review-20261213-02-batch-manifest-validator`

**Base:** `70ba7fcee49eb864c6e2a22463c60bade2f50821`

**Review type:** fresh independent synthetic re-review; no candidate code changed

## 1. References and re-review scope

This re-review covers the candidate's B1–B6 fix commit at `684e09ff8b092906d6d360ab4ea6b13f560ff0d2`.
The prior independent review at `04bf87dc408980940ad54e97d46e7f07b9ce5822` returned `CHANGES REQUIRED`.
I re-read the task card, the planning runbook, candidate implementation/tests/reports, Compute's delivered
interchange schema and Compute delivery report. The same reference revisions and Compute schema hash
recorded in the prior review were used:

- Task card: `origin/coord/coordinator:tasks/local/20261213-02-batch-manifest-validator.md`.
- Runbook: planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`, blob
  `d48247bf70c4389c50003c85dfa0448db9e1af33`.
- Compute schema: tip `21a47d9e57a950e120a118b487a4549dbbe65db3`, SHA-256
  `3b736c742a65fc58df6dad1c265fc77cababeed6060f4e05186b6328a73a085d`.
- Compute report: `origin/coord/compute:reports/20261213-02-batch-host-adapter.md`.

No remote job, SSH access, credential, sealed input, evidence partition, scheduler submission or
production enablement was used. I did not start a full suite.

## 2. Checks run at the exact candidate

### Focused suite

Interpreter: Python 3.11.5; pytest 7.4.0. Fresh temporary directory:
`/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/batch-validator-focused-684e09ff-UHbucp`.

```bash
env TMPDIR=<fresh> \
  AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b \
  COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 BLIS_NUM_THREADS=1 \
  /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
  -m pytest -q -p no:cacheprovider -rfE r1/tests/test_batch_execution.py
```

Result: **112 passed in 0.81s**.

### Independent synthetic probes

I re-ran the prior B1–B6 probes against the candidate's public APIs and synthetic fixture builders,
using fresh ledgers/temporary directories and no monkeypatching. Final-tip results:

| Probe | Observed result at `684e09ff8` |
|---|---|
| Prior `scope.stage_type` suffix/punctuation bypasses | All refused |
| Prior `stage_id`/`root_id` `C.1`, `D.3c-smoke`, freeze/one-write/one-read suffix variants | All refused |
| `reserve(root-1)` before `root-0` | Refused with `out-of-order reservation; reserve root-0 first` |
| Retry allowlist `operator_error` / `refused_invocation` | Both refused |
| CNY + USD roots | Refused with `all roots must use one accounting currency` |
| `batch.boundaries=[]` across tasks | Refused; task boundary is mandatory |
| `distinct_root_streak=3` | Refused; streak must be 2 |
| `batch.size=1`, `concurrency=2` | Refused; concurrency cannot exceed batch size |
| Close hashes for roster `z-root, a-root, m-root` | Remain in roster order |
| Compact/camelCase protected names | **Still accepted; see B1-R below** |
| `retry.max_attempts=true` | Still accepted; non-blocking schema-hardening observation |

### Full-suite status

The coordinator reports the matched base suite completed with **94 failed, 5597 passed, 179 skipped,
28 errors**. The tip suite is pending this re-review. I did not independently run either full suite and
make no full-suite acceptance claim here.

## 3. Closed findings from the prior review

### B2 — Strict reservation order: closed

`r1/c3/batch.py:681-688` now requires every prior roster root to have a durable initial intent before
admitting the next root. The reverse-order probe is refused and durably halts. The focused regression
`test_initial_reservation_refuses_out_of_order_gap` passes.

### B3 — Ineligible retry causes: closed

`r1/c3/batch.py:43-49,345-360` restricts the allowlist to the six Compute infrastructure reasons and
explicitly rejects operator/refusal causes. Both prior probes are refused during manifest parsing.
The fixed two-distinct-root streak is enforced at line 359.

### B4 — Mixed-currency monetary totals: closed

`r1/c3/batch.py:275,299-332` requires one accounting currency across the stage. The CNY+USD probe is
refused before ledger admission. `SCHEMA_HANDSHAKE.md:34` now states that Compute's `money_cny`
projection supports CNY only and that another currency requires a separately reviewed conversion or
adapter rather than silent projection.

### B5 — Mandatory task boundaries: closed

`r1/c3/batch.py:337-343` requires `task` in `batch.boundaries`, permits only `task`/`stage`, and refuses
an empty boundary list. The cross-task probe is refused.

### B6 — Handshake compatibility constraints: closed

`SCHEMA_HANDSHAKE.md:21-34` now discloses the Compute projection constraints: concurrency no greater
than batch size, mandatory pre-split task batches because Compute has no boundaries field, fixed
two-root streak, the same six infrastructure reasons, and the CNY-only `money_cny` limitation. The
canonical-ledger integration dependency and no-production boundary remain clearly stated at lines
48-54 and 75-80. The handshake no longer overstates direct manifest compatibility.

## 4. Remaining blocking finding

### B1-R — Compact/camelCase protected names still bypass exclusion scanning

**Evidence:** `_refuse_protected` at `r1/c3/batch.py:117-124` tokenizes `PROTECTED_TOKENS` only after
separator normalization. Its compact stem set at lines 39-42 covers selected multiword names but omits
compact forms of protected single-token concepts and two full protected stage names.

At the exact candidate, `parse_manifest` accepted all of these synthetic manifests:

- `scope.stage_type`: `gateRead`, `preregisteredGate`, `releaseCandidate`, `scoringPipeline`,
  `analysisHelpers`, `publicationReady`, `sealedInput`, `unblindResults`, `c1chainrebind`,
  `d3cengineeringsmoke`.
- `stage_id`: `gateRead`, `c1chainrebind`, `d3cengineeringsmoke`.
- `root_id`: `preregisteredGate`.

`c1chainrebind` and `d3cengineeringsmoke` are the compact forms of protected `c1_chain_rebind` and
`d3c_engineering_smoke`; `gateRead` and `preregisteredGate` are compact forms of protected gate
aliases. The remaining examples embed protected release/scoring/analysis/publication/sealed/unblind
concepts without separators, so the token check does not see them and the compact stem check does not
cover them.

**Impact:** B1 is only partially closed. The card requires refusal of any one-shot path, and the
runbook excludes gate, release, C1 formal read/chain rebind, scoring, analysis, publication, sealed or
unblinded work, and D.3c smoke. Compact identifiers remain a direct policy bypass.

**Required direction:** Extend compact exclusion handling to cover the protected compact stage/alias
names and compact protected concepts, or canonicalize compact/camelCase input before both token and
stem checks. Add regressions for the accepted probes above.

## 5. Non-blocking observations

- `retry.max_attempts` still accepts JSON `true` because Python boolean equality matches `1`; a strict
  integer type check would make the schema fail closed on this malformed input.
- The “different checkout” re-entry test changes the working directory but keeps the same `PYTHONPATH`
  code tree; the concurrency test uses threads rather than separate processes. The implemented `flock`
  is process-safe, but the evidence wording should be narrowed or the tests strengthened.
- The matched tip full-suite result remains pending and is still required for the card's full-suite
  acceptance condition.

## 6. Verdict

B2–B6 are closed and the focused suite passes, but B1-R remains a blocking one-shot exclusion bypass.
The candidate therefore does not yet satisfy the task card's refusal requirement.

FINAL VERDICT: CHANGES REQUIRED
