# HPO-REF remedy B (audit completion of the 36 tabular_mlp campaigns): independent tier-E review (Claude)

**Reviewed.** `compute-20261210-hpo-remedy-b` @ `403bbe03f4e19354767ff46a499656e4ae5bc1d3` on main `0b303864`. The
authority is PLAN §10 "10 December 2026 (c)" R1-HPO-REF-STAGE-REMEDY-B (main `aac86b04`). The report is 193 on
`coord/compute`.

| File | SHA-256 |
| --- | --- |
| `r1/c3/d3/hpo_stage.py` (completion launcher) | `c6610f2e8f8360e9e01844c5faf8215cde2880556c0c074ab44ecc4af32d1af4` |
| `r1/c3/audit.py` | `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286` |
| `docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md` | `786ceb0b61b49c6e551682fdcc8e712f8636f40fecccfc00a001709b90c3e055` |
| `docs/r1/reports/hpo_ref_remedy_b_20261210/captures/` | `SHA256SUMS` 6/6 verify |

**Method.** Fresh clone, committed bytes only. I read no campaign output, audit value or outcome.

## (1) Probe-only bounded retry, with the cause recorded

- **Where the retry lives.** `audit.worker_runtime` retries **only** the `python -B -c <probe>` launch.
  - It retries on a transient `OSError`, a `ValueError` (failed JSON decode) or a `SubprocessError`, including a
    timeout.
  - It allows at most 3 attempts, 30 s apart, each with a 30 s timeout.
  - `CalledProcessError` and `PermissionError` are **not** retried: the interpreter ran and failed, or access was
    refused.
- **The identity check is outside the loop and is never retried.** It compares interpreter path, prefix, versions
  and package-list hash, and a mismatch stays an immediate STOP.
- **A final failure records its cause.** The message names the exception class and message, the attempt count, the
  elapsed time, the command and the timeout. `_subprocess_audit` additionally writes `probe_failure.json` (rc,
  elapsed, command, stdout/stderr tails, UTC) into the audit directory before raising.
- **No worker run or audit result is retried.** `worker_runtime` runs before any seed run. The audit's own seed runs
  are untouched, and a failed or non-finite seed is still a STOP.
- **Scope of the change.** `r1/c3/audit.py` is shared code, but the hunk changes only this function. The D.3
  terminal audits run from their own pinned checkout (`eb85fff4`) and are unaffected.
- **The original cause is lost.** The attempt-2 cause was not preserved by the old code and cannot be recovered. This
  is disclosed.

## (2) `complete-audits`: exactly the 36, the sealed scene unchanged, no re-audit of the 216

**What `_completion_scene()` requires** before the lease and again after it (the two results must be equal):
- the sealed plan hashes to its own `plan_sha256`;
- `STOP.json` exists with `status: STOP`;
- there is no prior `outcome_table.json`, `stage.json`, `completion.json` or `COMPLETION-STOP.json`;
- `run/SHA256SUMS` (29,937 entries) verifies with **no missing, changed or extra file**;
- `campaigns.json` holds exactly the 252 plan IDs, and every campaign directory lies inside the stage and has
  `charged_runs.json`;
- every non-`tabular_mlp` audit has `outcome_row.json`, `g7_audit.json` and `SHA256SUMS` (**216**);
- exactly the **36** `tabular_mlp` audits are missing, and they hold no file. One empty directory is allowed (the
  failed `s6201` RS audit).

**What happens after the lease:**
- The note must bind `completion_seal_sha256` (`672ad65f…`), `completion_stop_sha256` (`4062d1c3…`) and the sealed
  `plan_sha256` and `preflight_receipt_sha256`. Any difference is a refusal.
- The one empty directory is moved to `preserved-empty-audit-dirs/`. It holds no files, so the manifest is
  unaffected.
- Only the 36 missing IDs are audited, in plan-grid order. A **fresh** cache (`audit-cache-completion.jsonl`),
  scratch tree and co-tenancy log are used.
- No path writes into one of the 216 audit directories.

**How the table is built.** It reads **all 252** `outcome_row.json` files **in plan-grid order** (`for c in grid`),
so the 216 sealed rows and the 36 new rows are treated identically and there is no selection by completion order.
The pinned analysis (`build_table` → `validate_table`) validates the result. The original `SHA256SUMS` file must
still have the same hash, and every one of its entries must re-verify **after** the audits. The run writes
`completion.json`, `stage.json` (`existing_audits 216`, `completed_audits 36`) and `SHA256SUMS.completion`. A failure
after the lease writes `COMPLETION-STOP.json`.

**The read-only `check-completion` capture** reports 252 campaigns, 216/36, the single empty directory and 29,937
entries.

## (3) The audit method for the 36 equals the method for the 216

- **Measurement code is unchanged.** `hpo_audit_exec`, `hpo_runner.audit_cpu_campaign`, G6 and `d3_analysis` are
  byte-unchanged from the sealed stage's paper commit `f2e134ce`. The only production delta is the probe retry and
  diagnostics in `audit.py` and the completion and diagnostics code in `hpo_stage.py`. The launcher enforces this:
  the paper commit must descend from `f2e134ce`, and the code changed since then must be ⊆ {`r1/c3/audit.py`,
  `r1/c3/d3/hpo_stage.py`}.
- **Same interpreter.** It is the same `/ceph` e1 interpreter. `_probe_audit_python` checks the §7.2 pins and
  `_same_worker` checks equality with the sealed plan's `audit_worker`, prefix and package-list hash included.
- **Same everything else.** The K = 10 seeds (6701–6880), the `Y(w)`/keep audit rule (from the frozen
  `d3_analysis`/`hpo_runner` constants), the cache (`3843b53c…`, re-verified) and the sigma source (`_sigma_table()`,
  D28 `3d12ce05…` with the bit-exact G2 check) are all the same.
- **The fresh cache does not change values.** Cache entries are keyed by configuration and seed, audits are
  deterministic, and no `tabular_mlp` entry existed in the attempt-2 cache.
- **`/ceph` interpreter: not blocking.**
  - Moving it would change a signed pin and the identity bound to all 216 completed audits.
  - The measured probe latency is 0.137–0.148 s (10/10), so the 30 s timeout with 3 attempts covers a transient
    stall.
  - The residual risk is a `/ceph` stall during a worker seed run. That would be a failed audit seed, hence a STOP
    under §7.2, which is preserved and reported. That is acceptable.

## (4) The completion note

**What the note binds:**
- the sealed scene: `completion_of` `stage-20261210g`, seal `672ad65f…`, STOP `4062d1c3…`, plan `7d831adc…`,
  preflight `f3bc87c1…`;
- `completion_audits: 36`, `completion_nodes: tabular_mlp`;
- the new launcher `c6610f2e…`, which must differ from the sealed launcher;
- every unchanged pin (rev 7, analysis `e10118d3`, harness, cache, SMAC, worker/audit interpreters, worker pins,
  CPUs 0–23, workers 8);
- the compute-192 STOP disclosure (252/252 campaigns, 5,040/5,040 successes, 3.15 CPU-h, 216/252 audits, cause not
  preserved);
- the accounting (about 1.5 CPU-h, no new worker runs) and the STOP list.

**The signed copy** goes to a new path, `hpo_ref_20261210c.md`, and must not overwrite `…10.md` or `…10b.md`.

**Conditions on filling `paper_commit` and the launch command:**
- **C1 (required): how to fill `paper_commit`.** The launcher requires `paper_commit == checkout HEAD`. It also
  requires that HEAD descend from `f2e134ce` with code changes only in the two reviewed files.
  - I checked `git diff f2e134ce 403bbe03`: outside `docs/` and `r1/tests/`, exactly `r1/c3/audit.py` and
    `r1/c3/d3/hpo_stage.py` change.
  - A **main** commit would fail, because main also changed `r1/c3/c1_rates.py` since `f2e134ce`. The checklist's
    "Merge or check out" is therefore wrong on "merge".
  - Fill `paper_commit: 403bbe03f4e19354767ff46a499656e4ae5bc1d3` and run the completion from a **detached checkout
    of exactly that commit**, with `r1/` clean, untracked files included. At that commit
    `sha256sum r1/c3/d3/hpo_stage.py` gives `c6610f2e…`, matching the note.
  - A later docs-only commit on this branch would also pass, but its hash must then be used. 403bbe03 is the
    reviewed code tip.
- **C2 (required): the `--note` path.** The signed `hpo_ref_20261210c.md` will live on main, so it is not in a
  checkout of `403bbe03`. Pass `--note` as the absolute path of the published copy, for example from a separate main
  checkout. Alternatively, copy it into the completion checkout's `docs/` as an untracked file; the clean check
  covers `r1/` only. Do not commit the note into the completion checkout, because that would make HEAD differ from
  `paper_commit`. Correct the launch block's
  `--note <clean remedy-B checkout>/docs/r1/authorizations/hpo_ref_20261210c.md` accordingly.
- **n1 (non-blocking).** The completion reports the pooled failure rate (0/5,040) but does not re-gate it. It needs
  no gate, because the sealed campaign phase already passed the 18.53 % check before its audits began.

## (5) Tests and suite

- **Completion tests.** `test_d3_hpo_completion.py` has 12 tests. They cover the bounded retry, no retry on an
  identity mismatch or a non-zero interpreter exit, the preserved cause, the exact 216/36 set, refusal of an extra,
  missing or changed sealed file, a required note, a synthetic 36-audit completion that keeps the original manifest,
  and a manifest replaced mid-run.
- **Full suite.** Base `0b303864` against code tip `f4fa34f6` (the later commits are docs-only): an identical
  170-ID FAILED/ERROR set, 0 new, and 12 more passes (the new tests). This is captured and verified.

## Accepted note, `paper_commit` and the PLAN row

**Accepted:** `docs/r1/authorizations/HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md`, sha256
`786ceb0b61b49c6e551682fdcc8e712f8636f40fecccfc00a001709b90c3e055`. To sign:
- copy it to `docs/r1/authorizations/hpo_ref_20261210c.md`;
- fill `paper_commit: 403bbe03f4e19354767ff46a499656e4ae5bc1d3`;
- keep `launcher_sha256: c6610f2e…`;
- set `approved: true` and `signed_by: author`;
- replace the draft header with the signed statement;
- apply the C2 `--note` path correction in the launch block.

**PLAN row for publication** (fill `<sha256>` with the sha256 of the published signed copy):

| R1-HPO-REF-STAGE-COMPLETION | **HPO-REF audit completion under remedy B (R1-HPO-REF-STAGE-REMEDY-B).** Use the signed completion note `docs/r1/authorizations/hpo_ref_20261210c.md` (sha256 `<sha256>`), signed from the reviewed draft `HPO_REF_STAGE_COMPLETION_DRAFT_20261210.md` (`786ceb0b…`), paper commit `403bbe03f4e19354767ff46a499656e4ae5bc1d3` (a detached checkout; production code changed since the stage commit `f2e134ce` only in `r1/c3/audit.py`, a bounded 3 × 30 s retry of the §7.2 interpreter probe alone with its cause recorded, and `r1/c3/d3/hpo_stage.py`, launcher `c6610f2e…`). It audits exactly the 36 unaudited `tabular_mlp` campaigns of the sealed `stage-20261210g` (manifest `672ad65f…`, STOP `4062d1c3…`, plan `7d831adc…`, preflight `f3bc87c1…`) with the same frozen §7.2 interpreter, seeds 6701–6880 (K = 10), cache and D28 sigma. The 252 sealed campaigns and the 216 completed audits are kept byte-identical, re-verified before and after, and never re-audited. The 252-row HPO-REF table is built from all audits in plan order. About 1.5 CPU-h, no new worker runs, deepthought CPUs 0–23. A STOP preserves the scene, and there is no retry without a new author row. Scope, pins, STOPs and the single later `d3_analysis analyse --hpo-ref` run are unchanged from R1-HPO-REF-STAGE-B; descriptive reference rows only (R1-D3-HPO-REF). |

FINAL VERDICT: ACCEPTED WITH CONDITIONS C1–C2 (probe-only bounded retry with the cause recorded and the identity check never retried; complete-audits audits exactly the 36 missing tabular_mlp campaigns, refuses any change to the sealed manifest 672ad65f / STOP 4062d1c3 / 216 audits, re-verifies after, and builds the table from all 252 rows in plan order; the audit method is identical; the /ceph interpreter is not blocking; C1 fill paper_commit 403bbe03… and run from a detached checkout of it, not a main merge; C2 pass --note as the published copy's path) @ 403bbe03f4e19354767ff46a499656e4ae5bc1d3
