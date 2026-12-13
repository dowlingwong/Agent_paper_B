# Independent review — Local batch manifest, ledger and validator

**Task:** `local/20261213-02`

**Candidate reviewed:** `04bf87dc408980940ad54e97d46e7f07b9ce5822`

**Candidate branch:** `local-20261213-02-batch-manifest-validator`

**Review branch:** `review-20261213-02-batch-manifest-validator`

**Base:** `70ba7fcee49eb864c6e2a22463c60bade2f50821`

**Review type:** fresh independent, synthetic-only review; no candidate code changed

## 1. References and scope

Read and assessed:

- Task card `origin/coord/coordinator:tasks/local/20261213-02-batch-manifest-validator.md`.
- `docs/r1/runbooks/BATCH_EXECUTION.md` from the planning revision named by the card,
  `d24a0159efe51d4ca382e2299a9fb592050d93fa` (blob
  `d48247bf70c4389c50003c85dfa0448db9e1af33`). The runbook is not present at the current
  coordinator tip, so the card's named planning revision was used.
- Candidate `r1/c3/batch.py`, `r1/tests/test_batch_execution.py`, and
  `docs/r1/reports/batch_manifest_validator_20261213/{README.md,SCHEMA_HANDSHAKE.md}`.
- Compute interchange schema from
  `origin/compute-20261213-02-batch-host-adapter:docs/r1/reports/batch_adapter_20261213/SCHEMA.md`
  at Compute tip `21a47d9e57a950e120a118b487a4549dbbe65db3`. Its SHA-256 is
  `3b736c742a65fc58df6dad1c265fc77cababeed6060f4e05186b6328a73a085d`, matching the handshake.
- Compute delivery report `origin/coord/compute:reports/20261213-02-batch-host-adapter.md`.

The candidate advanced twice during this review. The final review and all final probes above were
run at `04bf87dc408980940ad54e97d46e7f07b9ce5822`. The final commit's roster-order close fix was
specifically re-checked and is correct.

No remote job, SSH access, credential, sealed input, evidence partition, scheduler submission or
production enablement was used. No full suite was started; the matched base/tip full-suite capture is
being handled separately as instructed.

## 2. Checks run

### Focused suite at the exact candidate

Interpreter: Python 3.11.5; pytest 7.4.0. Fresh temporary directory:
`/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/batch-validator-focused-04bf87dc-hyLmZ4`.

```bash
env TMPDIR=<fresh> \
  AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b \
  COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 BLIS_NUM_THREADS=1 \
  /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
  -m pytest -q -p no:cacheprovider -rfE r1/tests/test_batch_execution.py
```

Result: **92 passed in 0.96s**.

### Independent synthetic probes

Using the candidate's public parser/ledger APIs and its synthetic test fixture builders, with a
fresh ledger and temporary directory per probe, I confirmed the observations in §4. The probes did
not monkeypatch candidate code. Notable final-tip results were:

| Probe | Observed result at `04bf87dc4` |
|---|---|
| Close hashes for roster `z-root, a-root, m-root` | `z-root, a-root, m-root` — correct after final fix |
| Close hashes for tasks `z-task, a-task` | roster order `root-0, root-1` — correct after final fix |
| `reserve(root-1)` then `reserve(root-0)` | accepted; durable intent order `root-1, root-0` |
| Retry cause `operator_error` | `halted=false`, `retry_allowed=true` |
| Retry cause `refused_invocation` | `halted=false`, `retry_allowed=true` |
| CNY root + USD root, `sum(monetary)` | manifest accepted and batch closed; mixed-unit total `2.0` |
| `batch.boundaries=[]`, tasks `task-a`, `task-b` | one batch containing both tasks |
| Local `distinct_root_streak=3` | accepted, although Compute permits at most 2 |
| Local `batch.size=1`, `concurrency=2` | accepted, although Compute requires concurrency ≤ size |

## 3. Requirements assessment

| Requirement | Assessment |
|---|---|
| Manifest schema, digest, approved scope, roles and pins | Implemented and covered by positive/negative tests. |
| Ordered roots and children, seeds, arms, budgets, audit policy | Structure is validated, but exclusion, mandatory task splitting and monetary-unit blockers remain (§4 B1, B4, B5). |
| Batch size, boundaries, concurrency ≤ 2 | Concurrency type/range is checked; mandatory task boundaries are not enforced (§4 B5). |
| Durable keyed reservations, shared path, one fenced writer | `flock`, monotonic fence, append/fsync and directory fsync are present. Identical reservation/receipt replay is a no-op; conflicts halt. Strict roster reservation order is not enforced (§4 B2). |
| Independent receipt validator | Checks exact children/order, pins, hashes, run/job IDs, owner with snapshot, seed-set shape, A/A, terminal marker, checksums, resources, charges and missingness. It is a structural/policy validator, not a scientific-outcome oracle. |
| Partial stops | Ordered completed-child subset is retained; every unstarted child must be declared in missingness. |
| Retry and streak | One retry, second-failure stop, first-attempt distinct-root streak across batch boundaries, and scientific-failure no-retry are implemented. The infrastructure-only retry boundary is not enforced (§4 B3). |
| Accounting | Outstanding intents and proposed reservations are included without double-counting resolved intents; retry attempts remain cumulative. Currency units are not (§4 B4). |
| Batch close and hash chain | Requires terminal receipts, no unresolved current-batch intents, explicit empty reconciliation, unique IDs, cumulative accounting, zero unresolved missingness, exact roster-ordered receipt hashes and a previous-close chain. The final roster-order fix is confirmed. |
| Crash/reentry/concurrency/lost-ack/unknown-billing/scientific-failure/retry-streak/short-batch/empty-Q2 tests | Present and passing. Nominal one-shot refusals are tested, but not the bypass variants in §4 B1. |
| Compute schema handshake | Candid about the canonical-ledger integration dependency, but the direct field mapping omits Local/Compute domain incompatibilities (§4 B6). |

## 4. Blocking findings

### B1 — One-shot exclusions are bypassable

**Evidence:** `r1/c3/batch.py:106-110` applies token matching only through `_refuse_protected`, while
`scope.stage_type` uses a different exact-name check at `232-233`. The token set at line 38 also omits
`freeze`, `one_write` and `one_read`, and punctuation normalization turns `C.1` into `c_1`, not `c1`.

At the final tip, `parse_manifest` accepted all of the following synthetic manifests:

- `scope.stage_type`: `c_q2_digits_e2_gate`, `formal_read_extra`, `scoring_pipeline`,
  `analysis_helpers`, `release_candidate`, `c1_formal_read_extra`, `C-1 formal read`.
- `stage_id` or `root_id`: `C.1`, `D.3c-smoke`.
- `stage_id`: `one_write_export_extra`, `arms_freeze_v2`, `model_freeze_v2`.
- `root_id`: `one_read_export_extra`.

**Impact:** The card requires refusal of any one-shot path, and BATCH_EXECUTION §1 excludes gate,
release, C1 formal read, scoring, analysis, arm/model freezes and one-write/one-read exports. These
accepted variants provide a direct policy bypass.

**Required direction:** Apply one canonical exclusion normalizer/token policy to every relevant
field, including `scope.stage_type`; cover dotted numeric aliases and freeze/one-write/one-read
variants; add regression tests for the accepted probes above.

### B2 — Durable reservations are not written in roster order

**Evidence:** `r1/c3/batch.py:648-656` computes `required_prior` as a prefix ending at
`index - concurrency + 1`. For concurrency 2, both index 0 and index 1 have an empty required prefix,
so the second root may reserve first. A final-tip probe produced:

```text
reserve(root-1) -> accepted
reserve(root-0) -> accepted
snapshot intent order -> [root-1, root-0]
```

**Impact:** BATCH_EXECUTION §3 requires: “In roster order write and sync the intent and reservations
before submission.” The ledger can therefore durably authorize the second root before the first,
and a caller that dispatches on successful reservation can violate the immutable execution order.

**Required direction:** Enforce the next unreserved roster root (or an equivalent strict ordering
rule) before appending a new initial intent; add a sequential reverse-order regression in addition
to the concurrent isolation test.

### B3 — Operator mistakes and refused invocations can be retried

**Evidence:** The manifest parser accepts an arbitrary retry allowlist at
`r1/c3/batch.py:322-331`. Retry decisions at `1023-1027` and `1059-1065` check only membership in that
allowlist. With `retry.allowlist=["operator_error"]` or `["refused_invocation"]`, a synthetic
`infrastructure_stop` receipt produced:

```text
halted = false
retry_allowed = true
```

**Impact:** BATCH_EXECUTION §4 explicitly makes operator mistakes and refused invocations
ineligible for automatic retry. `SCHEMA_HANDSHAKE.md:31` also states that no operator error or
refused invocation is allowlisted, but Local does not enforce that claim.

**Required direction:** Restrict Local retry causes to the approved infrastructure set (and enforce
mandatory deny conditions), or otherwise make the handshake's exclusion rule executable. Add tests
for both ineligible causes.

### B4 — Monetary accounting adds different currencies as if they were one unit

**Evidence:** Each root may declare an arbitrary non-empty currency at `r1/c3/batch.py:273-283`.
`_accounting_totals` at `366-399` sums raw `actual` or `reserved_charge` values without a currency
dimension. Receipt validation at `949-957` checks currency only against that root's budget.

A final-tip manifest with one CNY root and one USD root, each with actual charge `1.0`, was accepted
and closed with `sum(monetary) = 2.0`.

**Impact:** BATCH_EXECUTION §2 requires monetary caps in their own units. Mixing CNY and USD can
understate or overstate a stage cap and makes the reported charge total meaningless. Compute's
interchange field is specifically `money_cny`, so the handshake's direct budget mapping also needs
an explicit currency rule.

**Required direction:** Enforce one stage currency, or require explicit currency/conversion metadata
and normalize before aggregation. Add a mixed-currency refusal or conversion test.

### B5 — Mandatory task boundaries can be disabled

**Evidence:** `BatchManifest.batches()` at `r1/c3/batch.py:175-190` splits on a task change only when
`"task"` is in `batch.boundaries`; the parser at `315-320` accepts an empty boundary list. A manifest
with roots assigned to `task-a` and `task-b` and `boundaries=[]` produced one batch containing both.

**Impact:** BATCH_EXECUTION §1 says to split the immutable ordered roster at task and stage
boundaries. Allowing a cross-task batch defeats that scheduling/isolation boundary. Several tests
use `boundaries=[]`, so the current suite does not protect the runbook rule.

**Required direction:** Require task boundaries for multi-task rosters, or reject any computed batch
that spans tasks; add a regression for the empty-boundary cross-task case.

### B6 — The handshake is candid about ledgers but overstates manifest compatibility

**Evidence:** `SCHEMA_HANDSHAKE.md:46-52` honestly states that the physical ledger schemas are not
interchangeable, that a canonical-ledger decision/integration card remains, and that no production
stage is enabled. That dependency is clearly disclosed.

However, the direct mapping at `28-33` does not disclose that Local accepts manifests Compute cannot
represent under its delivered schema:

- Compute `SCHEMA.md:74-75` requires `batch.concurrency <= batch.size`; Local accepts size 1 with
  concurrency 2.
- Compute `SCHEMA.md:77-80` requires `retry.streak_limit <= 2` and a fixed infrastructure reason set;
  Local accepts streak 3 and arbitrary retry causes.
- Compute's monetary field is `money_cny`; Local accepts arbitrary/mixed currencies.
- Compute has no `batch.boundaries` field, while the handshake says task/stage boundaries will be
  preserved during projection.

**Impact:** The coordinator cannot derive a Compute manifest from every Local-accepted manifest
without changing policy, rejecting it later, or adding an undocumented translation layer. The card
requires the two units to agree on the ledger/receipt schema; the remaining integration boundary must
include these domain constraints, not only the ledger file format.

**Required direction:** Either constrain Local to the Compute-representable subset or document the
exact rejection/translation rules and test the projection boundary. Keep the existing candid
canonical-ledger warning.

## 5. Non-blocking observations

- `docs/r1/reports/batch_manifest_validator_20261213/README.md:24` still says **91 passed**, while
  the final candidate log and this review both ran **92 passed**.
- `retry.max_attempts` accepts JSON `true` because Python boolean equality matches `1`; a strict
  integer type check would make the schema fail closed on this malformed input.
- The “different checkout” re-entry test changes the working directory but keeps the same
  `PYTHONPATH` code tree; the concurrency test uses threads rather than separate processes. The
  implemented `flock` is process-safe, but the evidence wording should be narrowed or the tests
  strengthened.
- No independent full-suite conclusion is made here. The separately captured matched base/tip suite
  remains required for the card's full-suite acceptance condition.

## 6. Verdict

The final close-order fix is correct and the focused suite passes, but the accepted-policy bypasses
above affect one-shot refusal, roster order, retry eligibility, accounting units and task boundaries.
They are blocking for the task card and BATCH_EXECUTION runbook. The handshake's main ledger
dependency is honest, but its manifest mapping needs the constraints described in B6.

FINAL VERDICT: CHANGES REQUIRED
