# HPO-REF CPU stage — independent re-review (round 5)

**Task:** `compute/20261210-01` — P1 HPO-REF preparation (CPU), inert preflight + stage note
**Reviewed tip:** `c8cb8ec15db9f657d5b9f731eb33048f8d384964` (`compute-20261210-hpo-ref`; origin matches)
**Base:** `origin/main` `76533ec8866f54e401b30939d6b1781aa793debd`
**Code commit:** `e97890db73c04c33b69ede4de7da2dd7dde647ca`. `git diff --name-only e97890db7..c8cb8ec15`
contains only `docs/` files; the launcher is unchanged at `efb2a966…`, and the preflight/plan are
unchanged (`83a3628a…` / `a40e4f1a…`).
**Prior review:** my round-4 review, `review-20261210-hpo-ref-stage-r4` @
`bedaf926cbfb75fec7b9014eec5e0821f51e7966`, NOT ACCEPTED at `76b123cb3` for F1 (missing committed
smoke `cotenancy.log`) and F2 (CPU projection priced only the primary audit).
**Reviewer:** I am a fresh independent tier-E reviewer. I did not write this unit or any part of its
launcher, method, tests, note, preflight or smoke. I modified no deliverable file, started/submitted/
stopped no remote job, ran no campaign, charged no worker run, and made no manager/LLM call. The
deepthought access below was read-only SSH.

## Method and exact checks

I read the new note at `c8cb8ec15`, the diff `76b123cb3..c8cb8ec15`, the unchanged code at
`e97890db7`, the committed smoke receipt/log, and the plan/preflight receipts. I re-ran the exact
stage test in the review worktree, re-ran the committed `SHA256SUMS` checks, recomputed the F2
arithmetic from the smoke values, and re-checked the remote state read-only.

Key hashes at `c8cb8ec15`:

| Item | SHA-256 |
|---|---|
| `docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md` | `f8b9e89eb5f0e701dc2e8756c6cee70e48667b5978f67714feda2eda9640027d` |
| `r1/c3/d3/hpo_stage.py` (unchanged) | `efb2a96641b8f376203325300db894f4588aab56bbdfbf3cd79596378c27c27d` |
| report `plan.json` (unchanged) | `b1694cd60ff157adbf4b0ee5a68d24a26dfc375f3debf36896590eaadfbe6269` |
| report `preflight.json` (unchanged) | `83a3628a7ef1914d77ca5ebe85f6ca52307d04658a0b9a4b440b50ef329aed2e` |
| smoke `smoke.json` (unchanged) | `3c66f1100033156b92f66cdee1000c03d2eeeca046442b57593105d4e81f673b` |
| smoke `cotenancy.log` (newly committed) | `07237c154e7910e0405e500aafecf2583bbe37c747500f46af2e38eb0e46063f` |

The note's key block is unchanged and still matches the plan/preflight: `plan_sha256` `a40e4f1a…`,
`preflight_receipt_sha256` `83a3628a…`, `launcher_sha256` `efb2a966…`, `worker_pins_sha256`
`6e8e4165…`, `predeclaration_sha256` `25960536…`, `analysis_sha256` `e10118d3…`, `paper_commit`
`e97890db7`, `harness_commit` `9bb41680…`, `workers: 8`, `cpu_block: 0-23`.

### F1 — CLOSED

The new tip force-adds `docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c/cotenancy.log`
(32 records, hash `07237c15…`). The file is now tracked:

```
$ git ls-files docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c/
docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c/SHA256SUMS
docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c/cotenancy.log
docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c/smoke.json
```

The committed manifest now verifies in the committed tree:

```
$ (cd docs/r1/reports/hpo_ref_stage_20261210/smoke-20261210c && shasum -a 256 -c SHA256SUMS)
smoke.json: OK
cotenancy.log: OK
rc=0
```

The top-level manifest also verifies (`plan.json: OK`, `preflight.json: OK`). The log is the same
32-entry co-tenancy record as on deepthought (8 campaign start/end + 8 audit start/end; count and
resident memory only), and the remote `cotenancy.log` hash is the same `07237c15…`. F1 is closed.

### F2 — CLOSED

The note now distinguishes:

- **Measured primary projection:** `3.9233 h` (campaign `2.5224` + final-incumbent audit `1.4009`),
  based on the smoke's 10 seeds/campaign and unchanged `smoke.json`.
- **Expected full-stage projection:** `≈9.0–13.7 h`, pricing the secondary `Y(w)` and kept-incumbent
  audits at rev 7 §11's `3.6–7×` the primary audit work in addition to the primary audit.
- **Absolute full-stage upper bound:** `≈37.54 h`, pricing all 63,000 audit seed runs at the
  measured `2.0013 s/seed-run`.

I recomputed the arithmetic from the receipt values:

```
primary audit hours                 = 1.4009
secondary at 3.6x/additive total    = 1.4009 * (1 + 3.6) = 6.44414
secondary at 7.0x/additive total    = 1.4009 * (1 + 7.0) = 11.20720
campaign + audit, expected           = 2.5224 + 6.44414 ... 11.20720 = 8.96654 ... 13.72960
63,000 seed runs at 2.0012685375 s   = 35.02220 h
campaign + absolute audit upper      = 2.5224 + 35.02220 = 37.54460 h
```

The note's rounded `≈9.0–13.7 h` and `≈37.54 h` are consistent with these values; the `2.0013`
figure is the rounded per-seed mean (`20.012685375 / 10`). The absolute upper uses the same 25 × K
= 250 per-campaign / 63,000 total bound as the frozen §11 and the m4 text. No smoke rerun was done,
but the receipt still records the measured primary; the expected and upper rows are transparent
arithmetic from that measurement and the frozen multiplier. F2 is closed.

### F3/F8 — CLOSED as findings

The note now says the `worker_pins_sha256` field is checked at preflight and the launch re-probes the
campaign worker against `WORKER_PINS`; that is exactly what `build_plan` and `_verify_signed` do
(the field itself is not compared again at launch, but the actual four package versions are; the
note no longer claims otherwise). The lock path is now stated as the stage root
`/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock`, matching `_cpu_lock(stage_dir.parent)` and the
remote lock. SMAC is now said to run in the campaign runner's child process under the SMAC
environment, with every node worker run on e1, which matches the code. F3 and F8 are closed.

## Remaining non-blocking minors (F4–F7, unchanged code)

These were already reported in round 4 and the author is disclosing them rather than changing code
in this round. They do not block acceptance of this note at this tip:

- **F4 (m, non-blocking): the stage record does not report the observed audit seed-run count.**
  The note still says the production stage reports the observed secondary count, but `stage.json`
  carries `"audits": len(rows)` (252 campaign audit rows), not the number of audit seed runs; wall
  time is also not a field (only UTC start/end). The per-campaign `g7_audit.json`/`audit_requests`
  records contain enough to derive the count, but there is no aggregate. Disclose the manual
  derivation or add the aggregate later.
- **F5 (m, non-blocking): smoke failure classes are over-general, and a zero-success smoke could
  PASS.** `_failure_classes` labels every failed charged run `admitted_invalid_config` (the recorded
  `ChargedRun` has no class), and `engineering_smoke` bases PASS/STOP on campaign/audit exceptions,
  not on `worker_successes == 0`. The c receipt is 160/160, so this is latent.
- **F6 (m, non-blocking): the worker probe does not prove the named `python` and the probed `python3`
  are the same interpreter.** Actual e1 `python` and `python3` are symlinks to the same binary
  (remote realpaths and SHA-256 agree), so this is not a current mismatch.
- **F7 (m, non-blocking): the smoke exercises the campaign unit and G6 runner in-process, not the
  production 8-worker `ProcessPoolExecutor` fork-child path or the `hpo_audit_exec` audit subprocess.**
  Affinity inheritance is verified by code inspection (Linux fork) rather than by the smoke. A short
  parallel smoke or child-affinity unit test would close the coverage gap.

## Hash, record and remote checks

- `git diff --name-only e97890db7..c8cb8ec15` lists only `docs/` files (note, plan/preflight/SHA256SUMS,
  smoke records, new cotenancy log); no `r1/` code changed. `76b123cb3` was already docs-only after
  `e97890db7`, so the code at `c8cb8ec15` is still the tested `e97890db7` tree.
- The note's key block is unchanged and matches `plan.json`/`preflight.json`; `plan.json`'s internal
  `plan_sha256` is `a40e4f1a…`; the preflight receipt is `verdict: PASS`, `inert: true`,
  `worker_runs: 0`, `manager_calls: 0`, `code_commit: e97890db7`.
- Remote (read-only): `tmux list-sessions` has no server; no `hpo_stage`/`hpo_runner`/
  `hpo_audit_exec`/`d3_analysis` process; `flock -n` on
  `/work/dwong/hpo_ref_stage_20261210/cpus-0-23.lock` says `LOCK_FREE`;
  `/work/dwong/hpo_ref_stage_20261210/stage-20261210f/` contains only `plan.json`,
  `preflight.json`, `SHA256SUMS` and no `run/`.
- Remote hashes: `plan.json` `b1694cd6…`, `preflight.json` `83a3628a…`, `smoke.json` `3c66f110…`,
  `cotenancy.log` `07237c15…`; they equal the committed copies. Remote `sha256sum -c` in
  `smoke-20261210c` verifies the full remote manifest; the committed reduced manifest now also
  verifies locally (F1).

## Tests

Exact command in the review worktree at `c8cb8ec15` (code `e97890db7`):

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/compute/.wt-hpo-ref-review2-20261210/.harness-9bb41680 \
PYTHONPATH=. /Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python \
  -m pytest -q r1/tests/test_d3_hpo_stage.py
# 18 passed in 11.69s
```

No `r1/` code changed since `e97890db7`, so the prior full-suite comparison (base 76533ec88 vs
`e97890db7`: zero new FAILED/ERROR IDs; 147 failed + 3 errors vs 130 failed + 3 errors) still
applies.

## Verdict

F1 and F2 are closed. F3/F8 are closed as note findings. F4–F7 remain as disclosed, non-blocking
minors; none is a launch or evidence failure at this tip. The new tip is docs-only, the committed
smoke evidence now verifies, the F2 arithmetic is correct under rev 7 §11's additive secondary-audit
reading, and the exact stage suite passes.

FINAL VERDICT: ACCEPTED WITH MINORS
