# HPO-REF CPU stage — independent re-review (round 4)

**Task:** `compute/20261210-01` — P1 HPO-REF preparation (CPU), inert preflight + stage note
**Reviewed tip:** `76b123cb30c11e4e006b53ecb618400fa69d9907` (`compute-20261210-hpo-ref`)
**Base:** `origin/main` `76533ec8866f54e401b30939d6b1781aa793debd`
**Code commit:** `e97890db73c04c33b69ede4de7da2dd7dde647ca`; `git diff --name-only e97890db7..76b123cb3`
contains only six `docs/` files, so `76b123cb3` is docs-only after the code tip.
**Prior review:** the coordinator's NOT ACCEPTED review committed at `2a8a773d`
(`docs/r1/reviews/HPO_REF_STAGE_CLAUDE_REVIEW_20261210.md`, written against `b5bf35824`).
**Reviewer:** I am a fresh independent tier-E reviewer. I did not write this unit or any part of its
launcher, method, tests, note, preflight or smoke. I modified no deliverable file, started/submitted/
stopped no remote job, ran no campaign, charged no worker run, and made no manager/LLM call. All
deepthought access below was read-only SSH.

## Method and exact checks

I read the draft note at `76b123cb3`, the code at `e97890db7` (`hpo_stage.py`, `hpo_runner.py`,
`d3_hpo_ref.py`, `hpo_audit_exec.py`, `test_d3_hpo_stage.py`), the committed preflight/plan/smoke
records, frozen revision 7 §§4.1, 5.8, 7.2, 8, 9, 10, 11, and the coordinator review. I recomputed
every locally recomputable hash, parsed the two full-suite logs myself, ran the named stage test in
the separate review worktree, and used only read-only checks on deepthought.

Key file hashes at `76b123cb3` (`sha256sum`):

| Item | SHA-256 |
|---|---|
| `docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md` (draft note) | `9e8054eb6aa36ccdbf682d5ad28531620c13da81c47baec55c2fe38cc8a7bce8` |
| `r1/c3/d3/hpo_stage.py` (launcher) | `efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d` |
| `r1/c3/d3/hpo_runner.py` | `bf821dc8ea2f796a8a74448408c598a2147ea77879d3b192732d9dd53b7661de` |
| `r1/c3/d3_hpo_ref.py` | `6fd3af2a4f8aaf55c1ff213b800e2b14b987c297a825963137fca039c12c648b` |
| `r1/c3/d3/hpo_audit_exec.py` | `f519f6f587c7f2ac590faf7debec79037ffd21a7b40e08f31fc696c8f14a9785` |
| `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md` | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| report `plan.json` | `b1694cd60ff157adbf4b0ee5a68d24a26dfc375f3debf36896590eaadfbe6269` |
| report `preflight.json` | `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e` |
| smoke `smoke.json` | `3c66f1100033156b92f66cdee1000c03d2eeeca046442b57593105d4e81f673b` |
| smoke `cotenancy.log` (remote only; missing from the commit) | `07237c154e7910e0405e500aafecf2583bbe37c747500f46af2e38eb0e46063f` |

`plan.json["plan_sha256"]` recomputes to
`a40e4f1a71de7be66a6c02d44be48a3d7927b68d6c5202cd6a14c75dc609c3f9`, matching the note and the
preflight receipt. The preflight receipt's `code_commit` (the note's `paper_commit`) is
`e97890db73c04c33b69ede4de7da2dd7dde647ca`; `git merge-base --is-ancestor e97890db7 76b123cb3`
returns 0. The receipt is `verdict: PASS`, `inert: true`, `worker_runs: 0`, `manager_calls: 0`.

The note's key block matches the artifacts: launcher `efb2a966…`, plan `a40e4f1a…`, preflight
`83a3628a…`, smoke `3c66f110…`, worker pins `6e8e4165…`, pre-declaration `25960536…`, analysis
`e10118d3…`, preflight path `/work/dwong/hpo_ref_stage_20261210/stage-20261210f/preflight.json`.

## Finding table

| Finding | Status | Evidence |
|---|---|---|
| **B1** campaign worker is the D.3 §7.2 basis, with a pinned check at preflight and launch | **CLOSED** | The bound worker is the e1 venv at `/ceph/dwong/r1_prepare_20261025/venv/bin/python` (probe records `.../bin/python3`); the preflight and plan record Python 3.13.15, scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1. A read-only remote probe of that venv returns the same five values. The SMAC environment is a separate interpreter (`/work/dwong/hpo_ref_smac_20261210/bin/python`, 3.12.2 / sklearn 1.6.1 / scipy 1.18.1 / numpy 2.4.4 / pandas 2.2.2) and is not the node worker. `WORKER_PINS` recomputes to `6e8e4165…`, matching the note and plan. `_probe_campaign_worker` runs at preflight and again in `_verify_signed`; `_same_worker` compares interpreter, prefix, versions and package-list hash. Residual launch-record gap: F3. |
| **M1** engineering smoke, attempts a/b disclosed, c the only PASS, receipt hash bound, CPU-hour projection | **PARTIAL** | The c receipt is an 8-campaign, 160-charged-run smoke on seeds 6301–6302 outside the production grid: 160/160 worker successes, 0 failures, 80/80 final-incumbent audit runs finite, per-campaign successes/failure classes present, and the receipt hash is in the note. Remote attempts a and b are `STOP` (160/160 worker successes, 0 audit seed runs); c is the only `PASS`. The measured projection is present, but it prices only the 2,520 primary final-incumbent audit seed runs, not the `Y(w)`/kept-incumbent audits that production also runs (F2). |
| **M2** declared CPU block 0–23, lock, affinity, BLAS/thread caps, co-tenancy log, `workers: 8` == `--jobs 8`, non-overlap statement | **PARTIAL** | The launcher seeds `CPU_BLOCK = 0–23`, `THREAD_ENV` caps, `workers=8`, `MAX_WORKERS=8`, and `run_stage` refuses a `--jobs` different from the plan. `run_stage` calls `_apply_cpu_block()` before creating the 8-worker `ProcessPoolExecutor` (Linux fork; children inherit the 0–23 affinity), `_campaign_job` sets the caps and writes campaign start/end co-tenancy records, and the audit subprocess gets `THREAD_ENV` and inherits the block. `_cpu_lock` holds `cpus-0-23.lock` non-blockingly for the whole run (`stage_dir.parent`; the smoke uses `out.parent`). Read-only remote checks: no HPO tmux session, no hpo_ref process, and `flock -n` on `/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock` says free. The note states no overlap with C1/A4/terminal audits. The committed smoke copy is missing `cotenancy.log` and its `SHA256SUMS` fails (F1); the smoke also runs serially in-process, so the fork-child affinity path is verified by code inspection rather than by the smoke (F7). |
| **M3** exact analysis invocation at `e10118d3`, sealed D.3a/D.3b paths and digests, differences-only reference rows, exact reproduction/STOP, exclusive output | **CLOSED** | The note gives the exact `python -m r1.c3.d3_analysis analyse` command with `--d3a`, `--d3b`, `--d3b-note`, `--hpo-ref`, `--predeclaration`, `--out`. The D.3a table hash is `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0`, the D.3b table `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5`, the signed D.3b note `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`; all match the note. The note says the reference rows are RS/SMAC3 − A0 and RS/SMAC3 − A2 as differences only, with no p-value and no verdict; `CONTRASTS_HPO` is exactly those four contrasts and `analyse` marks them descriptive. It says a D.3a/D.3b reproduction difference is a STOP, and `d3_analysis.main` uses `open(args.out, "x")` (exclusive create). |
| **m1** no `\\` at line ends in the note's bash blocks | **CLOSED** | A raw-byte scan of the note finds no line ending in two backslashes; the bash blocks use a single `\` continuation. |
| **m2** full `r1/tests` base-vs-tip comparison with zero new FAILED/ERROR IDs | **CLOSED** | I parsed the two logs myself (sorted IDs, including bracket-containing IDs): base `76533ec88` has 147 failed + 3 errors = 150 unique IDs; tip `e97890db7` has 130 failed + 3 errors = 133 unique IDs; the new-ID set is empty, with 17 base-only failures that pass at the tip. `76b123cb3` is docs-only after `e97890db7`, so the tip comparison applies. |
| **m3** success wording includes per-campaign worker-success counts and a zero-success halt | **CLOSED** | The note's Success says every campaign must have at least one successful worker run; `run_stage` records per-campaign `worker_successes`/`worker_failures`, raises `StageStop` with the campaign id before writing `campaigns.json` or the table when `successes == 0`, and only writes the table after the success/failure accounting. |
| **m4** note gives the audit seed-run upper bound and says the observed count is reported | **CLOSED** | The note gives four `Y(w)` snapshots + at most 20 keeps + one final = 25 × K = 250 per campaign, 63,000 total, and says the observed count is below it. The smoke receipt's `projection.audit_seed_runs_upper_bound` is 63,000. Record-level gap: F4. |

## B1 — closed

The campaign **node worker** is the e1 interpreter, not the SMAC environment. The preflight receipt
records `worker.worker_python = /ceph/dwong/r1_prepare_20261025/venv/bin/python3` and
`worker_versions = {scikit-learn: 1.8.0, numpy: 2.4.4, pandas: 3.0.3, scipy: 1.17.1}`; the
`audit_worker` field is the same e1 basis. A read-only remote probe confirms:

```
/ceph/dwong/r1_prepare_20261025/venv/bin/python
3.13.15 2.4.4 3.0.3 1.17.1 1.8.0
/work/dwong/hpo_ref_smac_20261210/bin/python
3.12.2 2.4.4 2.2.2 1.18.1 1.6.1
```

The SMAC process is a separate, pinned proposer environment. `WORKER_PINS` recomputes to
`6e8e4165452dad03875fd1b388af8bd58e669f6cd1a322e2e33a32af1c77741f`, matching the note and plan;
`_probe_campaign_worker` refuses any of the four package mismatches at preflight and again at launch,
and `_same_worker` compares the observed identity with the preflight `worker` and the plan. B1 is
closed. The note's statement that the launcher checks `worker_pins_sha256` is not quite true at
launch (F3), but the actual four package versions are enforced by the re-probe.

## M1 — the smoke is real, but the CPU projection is not the full stage

The c receipt at `/work/dwong/hpo_ref_stage_20261210/smoke-20261210c/smoke.json` (committed hash
`3c66f110…`; remote hash equal) has 8 campaigns, 160 charged runs, 160 worker successes, 0 worker
failures, 0 failure classes, and 80 finite final-incumbent audit runs. The per-campaign records are
20/20 successes on `digits_mlp` and `openml_breast_w` for RS and SMAC3 on 6301 and 6302. Attempts a
and b are sealed `STOP` records with 160/160 worker successes and 0 audit seed runs; c is the only
`PASS`. The note discloses both failed attempts. The smoke receipt hash is in the note.

The measured projection, however, is:

```
mean campaign worker seconds 36.03422475  -> 2.5224 h over 252 campaigns
mean campaign audit  seconds 20.012685375 -> 1.4009 h over 252 campaigns
projected total                           3.9233 h
```

The `20.0127 s` audit figure is for the **final incumbent only, 10 seeds**. Production
`hpo_runner.audit_cpu_campaign` audits the final record, every reached `Y(w)` snapshot (w = 5, 10,
15, 20), and every kept incumbent. The frozen §11 explicitly says the secondary outcomes add
“≈ 3.6–7 × the single-audit work” plus the kept-incumbent audits. Thus the 1.4009 h audit component
is not the production audit cost, and the 3.9233 h “total” is not a full-stage projection. This is
F2, blocking.

## M2 — code and remote state are right; the committed smoke evidence is not

The implementation matches the note: block 0–23; non-blocking `flock`; `_apply_cpu_block` on the
launcher (and inherited by the 8-worker fork pool); `THREAD_ENV` in `run_stage`, `_campaign_job`,
`engineering_smoke`, and `_subprocess_audit`; co-tenancy records at campaign and audit start/end;
`workers: 8` in the note/plan and `--jobs 8` required; and the non-overlap statement. The remote log
at `/work/dwong/hpo_ref_stage_20261210/smoke-20261210c/cotenancy.log` has 32 records (8 campaigns ×
start/end + 8 audits × start/end), with only count and resident-memory fields. Remote `flock -n`
says free, no HPO tmux session exists, and no hpo_ref process runs.

But the deliverable branch does **not** contain that `cotenancy.log`; the committed
`smoke-20261210c/SHA256SUMS` lists it and therefore fails. This is F1, blocking.

## M3 — closed

The analysis section is now complete and exact. The D.3a and D.3b table paths and digests match the
files; the signed D.3b note digest `3410b8d…` matches; the pre-declaration is the frozen
`25960536…`; the reference rows are differences only; the D.3a/D.3b reproduction is a STOP check;
and the output is exclusive-create. I found no M3 defect.

## m1–m4

- **m1 CLOSED.** `grep -n '\\\\'` over the note finds no double-backslash line ends; the bash blocks
  use single `\`.
- **m2 CLOSED.** My own sorted ID diff from the logs is: base 147 failed + 3 errors, tip 130 failed +
  3 errors, **0 new FAILED/ERROR IDs**, 17 base-only IDs now passing. The tip log is at
  `e97890db7`; `76b123cb3` is docs-only, so this is the exact code tip for the suite.
- **m3 CLOSED.** The note's success section names per-campaign worker successes/failures and the
  zero-success halt; `run_stage` implements the halt before any table is built.
- **m4 CLOSED as note wording.** The 25 × K = 250 per-campaign / 63,000 total upper bound is present
  and consistent with `D3.BUDGET_POINTS` (4) + W (20) + 1. The stage record's failure to report the
  observed count is F4.

## New findings

### F1 — Blocking (B): the committed smoke copy is missing `cotenancy.log`

The note says “a byte copy and `cotenancy.log` are committed under
`docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c/` with `SHA256SUMS`.” The branch contains
`smoke.json` and `SHA256SUMS`, but not `cotenancy.log`:

```
$ cd docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c
$ sha256sum -c SHA256SUMS
smoke.json: OK
sha256sum: cotenancy.log: No such file or directory
rc=1
```

`git check-ignore -v .../cotenancy.log` shows `.gitignore:3:*.log`; `git ls-tree` at `76b123cb3`
has no such blob. The remote `/work/dwong/hpo_ref_stage_20261210/smoke-20261210c/SHA256SUMS`
(includes the full campaign/scratch tree) verifies and the remote `cotenancy.log` hash is
`07237c15…`, matching the committed manifest line. So the evidence exists on deepthought but was
never force-added to the branch. This defeats the note's M2 evidence binding and makes the
“committed `SHA256SUMS` verifies” check false. Fix: `git add -f` the `cotenancy.log` (or remove its
line and the note's claim), regenerate the committed smoke `SHA256SUMS`/note binding, and re-push.

### F2 — Blocking (M): the measured CPU-hour projection omits the `Y(w)`/kept-incumbent audits

The smoke audited only the final incumbent (10 seed runs/campaign), while production audits the
final record + up to four `Y(w)` snapshots + up to 20 keeps (up to 250 seed runs/campaign; 63,000
total). The note's 1.4009 h audit projection therefore prices 2,520 seed runs, not the full stage;
frozen rev 7 §11 itself says the secondary audits add ≈ 3.6–7 × the single-audit work plus the kept
incumbents. The 3.9233 h “total” is not a valid full-stage CPU projection and does not “cover” the
63,000-run upper bound the note now states. Fix: project the audit hours at the observed or bounded
number of configs per campaign (or give an explicit CPU-hour bound for the 63,000 case), and carry
that figure in the note/smoke receipt.

### F3 — Minor, non-blocking: the launch does not check the note's `worker_pins_sha256`

The note says the launcher refuses unless the note's `worker_pins_sha256` matches. `_verify_signed`
checks the observed worker against `WORKER_PINS` and the plan/preflight, but it never compares
`fields["worker_pins_sha256"]` with `plan["worker_pins_sha256"]` or `sha256_json(WORKER_PINS)`.
`build_plan` does this check at preflight, and the actual four versions are re-probed at launch, so
the runtime pin is still effective; the missing record check is an inconsistency. Add the comparison
at launch.

### F4 — Minor, non-blocking: the stage record does not report the observed audit seed-run count

`_run_stage_locked` writes `stage.json` with `"audits": len(rows)` (252 campaign audit rows), not the
number of audit seed runs (`final + Y(w) + keeps`, up to 63,000). The note's resource-reporting
paragraph says the audit seed-run count and wall time are reported. `wall_seconds` is also not a
field (only UTC start/end). Add an aggregate `audit_seed_runs` and a wall-time field, or amend the
claim.

### F5 — Minor, non-blocking: smoke failure classes are over-general and a zero-success smoke can PASS

`_failure_classes` labels every `success: false` charged run `admitted_invalid_config`; the
`ChargedRun` record carries no class, and `admitted_runtime_error` would be misreported. Separately,
`engineering_smoke` sets `status = "PASS" if not failures else "STOP"` where `failures` only holds
campaign/audit exceptions, not worker failures; a campaign with 0 successful worker runs and a
successful audit would still be a smoke PASS. The c receipt is 160/160, so this is latent, but the
smoke should also fail on `worker_successes == 0` and preserve the actual failure class.

### F6 — Minor, non-blocking: the worker probe does not prove `python == python3`

`_probe_campaign_worker` probes the `python3` sibling in the named interpreter's `bin`, while
`hpo_runner.run_cpu_campaign` executes the named `worker_python`. On the actual e1 venv both are
symlinks to the same interpreter (remote `readlink -f` and SHA-256 agree), so this is not a current
mismatch; a different venv with `python` and `python3` pointing to different interpreters would
record one identity and run another. Add `Path(python).resolve() == Path(probed["worker_python"]).resolve()`.

### F7 — Minor, non-blocking: the smoke does not exercise the production child/audit-subprocess path

`engineering_smoke` runs campaigns serially in the smoke process and audits in-process with
`g6.harness_runner`; production uses `ProcessPoolExecutor(max_workers=8)` and `_subprocess_audit` →
`hpo_audit_exec` under e1. The code's affinity inheritance is correct on Linux fork, but the smoke
does not verify the fork-child affinity or the production audit subprocess wrapper. A short
two-campaign parallel smoke (or a unit test of the child affinity) would close this coverage gap.

### F8 — Minor, non-blocking: two wording mismatches

The note says `cpus-0-23.lock` is “in the stage directory”; `run_stage` opens
`stage_dir.parent / "cpus-0-23.lock"` (the stage root; remote confirms
`/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock`). It also says SMAC “runs only in the launcher
process”; SMAC executes in the campaign runner/ProcessPool child (under the SMAC environment), not
in the launcher parent, while every node worker run is e1. Neither affects the package basis; tighten
the wording.

## Remote evidence (read-only)

Commands were `ssh -o BatchMode=yes deepthought ...`; I started nothing.

- `tmux list-sessions` → `no server running` (no HPO session).
- `pgrep -af "[h]po_ref_stage|[h]po_stage|[h]po_runner|[h]po_audit_exec|[d]3_analysis"` → no match.
- `flock -n /work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock true` → `LOCK_FREE`.
- `/work/dwong/hpo_ref_stage_20261210/stage-20261210f/` contains only `plan.json`,
  `preflight.json`, `SHA256SUMS`; `run/` does not exist.
- Remote `sha256sum` of `stage-20261210f/plan.json` = `b1694cd6…`, `preflight.json` = `83a3628a…`;
  both equal the committed copies. Remote `smoke-20261210c/smoke.json` = `3c66f110…`;
  `cotenancy.log` = `07237c15…`.
- Remote `sha256sum -c` in `smoke-20261210c` verifies the **full** remote manifest (including
  `cotenancy.log`); the committed reduced manifest fails locally (F1).
- Remote `smoke-20261210a/smoke.json` and `...b/smoke.json` are `STOP` with 160/160 worker
  successes and 0 audit seeds; `smoke-20261210c/smoke.json` is `PASS` with 160/160 and 80 audit
  runs.

## Tests

Exact command in the review worktree at `76b123cb3` (code `e97890db7`):

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/compute/.wt-hpo-ref-review2-20261210/.harness-9bb41680 \
PYTHONPATH=. /Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python \
  -m pytest -q r1/tests/test_d3_hpo_stage.py
# 18 passed in 2.30s
```

The full-suite comparison I verified from the author worktree logs (`.wt-hpo-ref-20261210` for the
tip, `.wt-hpo-base-20261210` for the base):

```
base 76533ec88: 147 failed, 5413 passed, 166 skipped, 3 errors
tip  e97890db7: 130 failed, 5449 passed, 165 skipped, 3 errors
new FAILED/ERROR IDs: 0; base-only IDs: 17
```

`76b123cb3` is docs-only after `e97890db7`, so the suite result applies to the reviewed tip.

## Verdict

B1 and M3 are closed; m1, m2, m3 and the m4 note wording are closed. The M2 implementation is
present in code and on deepthought, but its committed smoke evidence is incomplete (F1); the M1
smoke is real and well-disclosed, but its CPU-hour projection is not the full production audit cost
(F2). F1 and F2 block acceptance; F3–F8 are non-blocking record/coverage/wording issues.

FINAL VERDICT: NOT ACCEPTED — changes required (F1 commit `smoke-20261210c/cotenancy.log` and rebind the committed `SHA256SUMS`/note; F2 extend the measured CPU-hour projection to the `Y(w)`/kept-incumbent audits and the 63,000-run bound; then re-run/rebind the preflight and note as needed)
