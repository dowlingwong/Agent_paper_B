# D.3b terminal audit, G7 and paired analysis checkout: independent review (Claude, tier E)

Code-Commit: 052aa576a3ae9c1a1eb998234eacf38978d0ad80
Verdict: ACCEPTED

**Reviewed.** Branch `local-20261208-07-d3b-audit-checkout` @ `052aa576a3ae9c1a1eb998234eacf38978d0ad80`
("Prepare the signed D.3b terminal audit and paired analysis checkout"). It is one commit on `36a0f22d`. The card is
`tasks/local/20261208-07-d3b-audit-checkout.md` on `coord/coordinator`. The commit changes five files:
- `r1/c3/d3/d3b_audit.py` (new, 347 lines);
- `r1/c3/d3/audit_launcher.py` (+24/−11, stage-parametrised);
- `r1/c3/d3/assemble.py` (+1);
- `r1/tests/test_d3b_audit.py` (new);
- `docs/r1/runbooks/D3B_TERMINAL_AUDIT_20261208.md` (new).

Since `36a0f22d`, published main (`32ab2707`) has changed no file under `r1/`. The merge is clean, and the merged `r1/`
tree equals this tip's.

**Authority.** I checked against PLAN §10 "8 December 2026 (d)" R1-D3B-LAUNCH. The signed note is
`docs/r1/authorizations/d3b_20261208.md`. Its published bytes have SHA-256
`3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`, it binds paper commit `ee80538c` and run
`d3b-prod-20261208-a`, and it authorizes the deepthought terminal audit, G7 and the single frozen analysis. I also
checked frozen rev 7 (`25960536…`) §§6, 7.1–7.5 and 10, and the D.3a precedent (`audit_launcher.py`,
`d3a_audit_20261130.md`, `d3a_analysis_20261201/`).

**Method.** I read committed bytes only, in a scratch clone. I opened no sealed payloads, labels or credentials. I read
the published D.3a G7 table and analysis, which are inputs the signed note names. I used Python 3.11 at
`/Users/wongdowling/anaconda3/bin/python3.11` with `AR_HARNESS_ROOT` set to a clean harness at
`9bb416805175149eb87b71f28d77530572aa4bce`.

## Checks

### 1. Rev 7 for D.3b, gate, once-only, frozen hashes, pairing

- **Seeds.** The audit reuses D.3a's G6 unchanged. `g6.audit_seeds(s)` is `6700 + 10 (s − 6201) + k` for `k = 1..10`,
  over instance seeds 6201–6218 per node. The test asserts 6701–6710 for 6201. The D.3a table's `audit_seeds` use the
  same formula. Rev 7 §4.1/§7.2 and the note agree.
- **Audit population.** Per campaign, `g6.audit_campaign` audits:
  - the final incumbent against the start (primary Y);
  - the reachable Y(w) snapshots, w = 5, 10, 15, 20 (§7.5 (a));
  - every kept incumbent (`last_improving_run`, §7.5 (d));
  - and it applies the zero-gain rule for an unchanged incumbent (§7.1).

  This is the D.3a G6 path with no edits. Stage b also projects `summary.json` and `events.jsonl`, which G7 and the
  usage reconciliation need.
- **Deepthought CPU route.** `_run_groups`, `_runtime` and `_sample` are shared with D.3a. They require host
  `deepthought` with 40 CPUs and the four thread caps set to 1. They allow 16 workers and require at least 10 CPUs free,
  and they log co-tenancy. They also check the e1 environment basis and harness HEAD `9bb41680…`, clean and with the
  same `uv.lock`. The D.3b manifest's `harness_commit`, constants, noise, predeclaration, campaign model and proposer
  model equal the D.3a manifest's. `run` adds the host check and takes the same lease as D.3a
  (`/work/dwong/d3a_audit_20261130/audit.lock`).
- **Sealing.** Stage, audit and finish each write a strict `SHA256SUMS`. A failure seals `STOP.json` (or
  `CAPACITY.json`). Run and finish re-verify the exact staged roster (`_check_transfer`), the staging receipt and the
  admission digest. Finish rehashes every audit seal entry and requires `COMPLETE.json` with 252 campaigns in 2 groups.
- **Design vs D.3a.** The only differences are run, arm and stage identity, plus checks that are stricter than D.3a's:
  - the admission seal is pinned per chunk;
  - `summary.json` must agree with the terminal snapshot and the retry ledger;
  - per-instance start pairing with D.3a A2 is checked before the audit;
  - the G2 `sigma_node` must equal the D.3a table's (I verified equality, and both match the pinned noise source).

  The cache scope is the same as D.3a's: one cache per audit run, shared across that run's arms (see m4).
- **Gate.** `_authority` runs before any command does work. It checks:
  - the published signed note, with `approved: true`, `signed_by: author`, phase, a6, sidecar, run ID, paper commit,
    predeclaration, the analysis and tests hashes (`e10118d3…` / `704b599d…`, also re-hashed in the working tree) and
    `d3a_run_id`;
  - the published `R1-D3B-LAUNCH` row (note path, note SHA, paper commit);
  - that the paper commit is an ancestor of HEAD;
  - `evidence_paper_provenance`: HEAD equals the reviewed commit and is an ancestor of published main, `r1/` is clean,
    the import paths are allowed, and the review on main has the lines `Code-Commit: <HEAD>` and `Verdict: ACCEPTED`;
  - exactly one published `R1-D3B-TERMINAL-AUDIT` §10 row that backticks the note path, note SHA, HEAD, the review path
    and the review SHA-256;
  - the deployment against the note (`22e20cc9…`), the manifest against the deployment (`e3a6db2b…`), the two-arm
    design and the constants (`4f5f686b…`).

  **I ran the real gate in a simulation.** I used a local origin with this branch merged into main, a stub review at
  the gate's review path and the row in §6 below, and checked out detached at `052aa576`. `_authority` passed. The CLI
  passed authority and stopped at the missing staged admission without creating `--out`. With HEAD at the merge commit,
  it refused: "published independent review does not accept exact code commit". The unit test covers a missing row and
  a row that names another commit.
- **Once-only analysis.** `finish` creates `--out` exclusively, and the frozen `d3_analysis.main` opens `analysis.json`
  exclusively. A second `finish` into the same directory is refused, and the test shows it. A different `--out` is not
  refused (see m2).
- **Frozen hashes.**
  - The analysis and tests are pinned through the note and `P11_PINS`.
  - The predeclaration is pinned to `25960536…`.
  - The constants are pinned through the manifest, which the note binds.
  - The D.3a G7 table (`85c28272…`) and analysis (`e421837…`) are read with `read_pinned` against the note's
    `d3a_sealed_table_analysis_sha256s`. Both digests match the committed files.
- **Pairing.** `_check_start_pairing` compares the start of each instance `(node, seed, rep)` with D.3a A2's
  `start_config_hash`. The frozen `check_pair` covers predeclaration, noise, σ, repetitions, starts and GPU model per
  instance. All 882 D.3a rows are `NVIDIA RTX 6000 Ada Generation`. The analysis pairs by node and instance seed. The
  frozen D.3b family is exactly `CONTRASTS_D3B = (A3−A2, A5−A2, A3−A0, A5−A0, A5−A3)`, with Holm over five contrasts,
  two-sided, at α = 0.05. This matches rev 7 §7.3 and the note, since `a6_entered: false`.

### 2. Results table (`results.json`)

Arm rows A0 and A2 come from the sealed D.3a rows. Arm rows A3 and A5 come from the new D.3b G7 table. Each arm row
gives:
- the 126-campaign denominator;
- mean audited gain in σ_node units, which equals the frozen `_usage` `mean_y_sigma_units`;
- sums of charged worker runs, LLM calls, prompt tokens, completion tokens, rule skips, value skips, keeps and distinct
  executed configurations;
- Kev sidecar GPU time: `n/a` for A0, A2 and A3, and `unmeasured` for A5. The production path has no accepted GPU
  measurement, as the note requires;
- Kev sidecar service seconds, in a separate column: `n/a` for A0, A2 and A3. For A5 it is the sum of `sidecar_compute_s`
  over accepted replies, which are fresh E1/E2 forecasts only, since E2 reuse emits no detail. It is `unmeasured` if
  there are zero measurements.

The paired contrasts are the frozen report's `families["D.3b"]["contrasts"]`: estimate, t interval, bootstrap interval,
p, Holm p and Holm decision. An aggregation sentence states units and denominators. The table adds no interpretation.
Arm rows carry no interval, because rev 7 §7.3 declares only "mean Y (descriptive)" per arm and gives intervals only to
paired contrasts (see n1).

### 3. Positive per-call tokens

The zero-token defect seen in FIXR3 and EGATE cannot recur for A3 or A5. Stage and finish both call
`check_stage_b_fallbacks(..., require_manager_usage=True)` on every A3 and A5 campaign. That calls
`manager_token_counts`, which requires exactly one `llm_call` event per charged call, each with a positive integer
`prompt_tokens` and `completion_tokens`. It also requires the totals to equal the summary's. A D.3b campaign with a zero
or missing count therefore stops before the table exists. As a second guard, `_results` marks a token column
`unmeasured` if any row has calls but zero tokens. Published D.3a A0 and A2 have no such row: A0 has 2,555 calls and A2
has 3,360 calls, all with positive tokens. Their sums are reported as sealed.

### 4. Leakage and order

The audit is the D.3a G6/e1 path. It reads no labels or test values, and it stages OpenML caches by tree digest. Before
G7, nothing reads D.3b audit outcomes. `_verify_audit` reads only `COMPLETE.json` and `PREFLIGHT.json` and hashes the
rest. Staging reads events only for the fallback and token reconciliation.

The D.3a tables are read only as the note and rev 7 §6 allow:
- before the audit, D.3a A2 starts and σ;
- at finish, the pinned table for the frozen analysis and the A0/A2 reference rows.

The D.3a family must equal the published D.3a analysis.

### 5. Tests and production paths

- `r1/tests/test_d3b_audit.py`: 5 passed. The D.3 suite, `test_d3*.py` plus `test_exam_cache_d3_guard.py`:
  - this tip: 9 failed, 622 passed, 4 skipped;
  - main `32ab2707`: 9 failed, 617 passed, 4 skipped.

  The 9 failure IDs are identical (8 in `test_d3_gate_output.py`, 1 in `test_d3_hpo_runner.py`) and are environment
  failures on this host. The skips are torch, ConfigSpace, SMAC3 and Linux `/proc`.
- Coverage of `d3b_audit.py` from the tests is 79%. Unexecuted:
  - `main()` (CLI);
  - the `_run` `CAPACITY.json`/`STOP.json` branches;
  - the `_finish` STOP branch.

  The audit workers run in spawned processes with the synthetic runner. `_runtime` and the noise-source σ checks are
  monkeypatched in the test.
- **Real paths, read end to end:**
  - **CLI.** The argument names match the `_stage`, `_run` and `_finish` signatures. Every raised class (`AuditStop`,
    `AssembleStop`, `SummaryStop`, `D3InputError`, `OutcomeTableError`, `AccountingStop`, `AdapterStop`, `LaunchStop`,
    `CalledProcessError`) is caught as `STOP` with rc 2. I executed the CLI through the real gate (above).
  - **σ.** The real `sigma_from_noise_source` and `verify_sigma_against_noise_source` accept the pinned constants, which
    equal the D.3a table's `sigma_node`.
  - **Imports.** `d3b_audit` adds pydantic (via `adapter` → harness `langchain_client`) beyond what the D.3a launcher
    needed. The deepthought e1 package list in the D.3a audit `PREFLIGHT.json` has `pydantic==2.13.4`, langchain,
    langgraph and lightgbm.
  - **Chunk identity.** The production D.3b `chunk.json` hashes the same projection: `adapter.chunk_manifest()` matches
    `audit_launcher._chunk_files`. The stage is `"b"` from the manifest, and summary `infra_attempts` is
    `len(ledger["attempts"])`.
  - **Smoke.** The `assemble` change adds a key only under `require_manager_usage`. The smoke's exact `==` comparison
    does not use it, so the smoke is unaffected.

## Findings

**BLOCKING.** None.

**MAJOR.** None.

**MINOR.**

- **m1. Review path.** The gate hard-codes `REVIEW = docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md`. This file
  has the name the coordinator asked for. Before publishing the row, the coordinator must put an acceptance at the
  gate's path, either a byte copy of this review or a record with the same `Code-Commit:` and `Verdict: ACCEPTED`
  lines. The row must cite the SHA-256 of the bytes at that path on main.
- **m2. Once-only is per directory.** The code refuses a second analysis only into the same `--out`. A run-wide once-only
  guarantee rests on the runbook: record one durable `FINAL_OUT` before dispatch, reconcile the journal, and treat any
  failure after `analysis_started.json` as needing coordinator disposition. Recommendation: the coordinator records
  `FINAL_OUT` in the card before `finish` and refuses any second `finish` invocation. A fixed-path exclusive sentinel
  would make this mechanical, as a later reviewed change.
- **m3. D.3a reproduction is checked after the single run.** The check that the D.3a family reproduces exactly runs
  after the one analysis invocation, and it is exact float equality. D.3a's analysis ran on Ada with Python 3.11.12
  and the `pydeps_audit_ada` shim. `finish` is planned on deepthought with Python 3.13.15 in the e1 environment. NumPy
  2.4.4 and SciPy 1.17.1 are the same versions in both, so equality is expected. However, on this host, SciPy 1.11
  changed `ci95_t` at about 1e-12 and failed the equality. A mismatch would leave the analysis spent with a STOP.
  Recommendation: before `finish`, in the same interpreter, reproduce the published D.3a-only report into a scratch
  path and compare `families["D.3a"]`. Use `d3_analysis analyse --d3a <pinned table> --d3b-not-run not_started`. This
  reads only published D.3a inputs, not the D.3b analysis.
- **m4. Audit cache scope.** As in D.3a, the cache is per audit run (`out/cache.jsonl`), shared across A3 and A5. It is
  not seeded from the D.3a audit cache, so D.3b re-audits each start configuration on the same seeds. Rev 7 §7.1 says
  identical (node, configuration, seed) runs are "computed once and reused across the arms of an instance". I read
  that as a disclosed computational shortcut, which the D.3a addendum scoped to the run, and not as an estimand change.
  Each campaign's Y is still final-vs-start within one audit, and the CPU runs are seeded and single-threaded.
  Recommendation: after the audit, the handoff reviewer compares the D.3b start-configuration seed metrics with the
  D.3a audit records for all 126 instances. Any non-identical value is reported to the author as a disclosure.
- **m5. The completion receipt is not checked mechanically.** The D.3b admission binds `completion_receipt_sha256` and
  `driver_exit: 0` as fields that an independent reviewer verifies. D.3a's code itself re-read `launch.status`,
  `DRIVER_EXIT` and ordered chunk exits. The chunk seals, counts and §10 worker-failure STOP are still checked in code.
  The reviewer of the admission must verify the receipt as the runbook says.
- **m6. Staging needs a full environment on Ada.** `stage` now runs the full authority and provenance check on Ada,
  which D.3a's stage did not. With `PYTHONPATH` unset, `STAGE_PYTHON` must contain numpy, scipy and pydantic inside its
  own prefix, and the harness under `AR_HARNESS_ROOT`. A missing package fails safe, with STOP before `--out` is
  created. Compute should check `import r1.c3.d3.d3b_audit` and the gate in that interpreter first.

**NIT.**

- **n1.** `results.json` could say outright that arm-row gains have no interval by rev 7 §7.3, and carry
  `infra_attempts`/retry counts, or point to the Compute journal as the runbook does.
- **n2.** The runbook's row template says "authorize …". The authority is the author's note, and the coordinator only
  binds. Suggested wording is in §6.
- **n3.** `_merge` infers the stage from the first group key. That is correct for single-stage runs, which is all that
  is used.

## 6. Row for the coordinator

The gate requires the code commit to be **this tip**, `052aa576a3ae9c1a1eb998234eacf38978d0ad80`, checked out detached.
It must not be the main merge commit. `evidence_paper_provenance` requires HEAD to equal the review's `Code-Commit:` and
the row's commit, and to be an ancestor of published main. The branch must therefore be merged before the audit. The
review digest is the SHA-256 of the file at `docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md` on published main
(m1). Insert one row in PLAN §10:

```markdown
| R1-D3B-TERMINAL-AUDIT | Under the signed D.3b note `docs/r1/authorizations/d3b_20261208.md` (sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`), which authorizes the deepthought terminal audit, G7 assembly and single frozen analysis for run `d3b-prod-20261208-a`, the coordinator binds audit code commit `052aa576a3ae9c1a1eb998234eacf38978d0ad80` and independent review `docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md` (sha256 `<sha256 of that file on main>`). |
```

FINAL VERDICT: ACCEPTED @ 052aa576a3ae9c1a1eb998234eacf38978d0ad80
