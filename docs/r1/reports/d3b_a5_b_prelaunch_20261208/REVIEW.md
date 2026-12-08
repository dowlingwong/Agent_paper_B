# Independent review — A5 predict-only reissue -b pre-launch test

**Reviewer.** Fresh Claude reviewer session `reviewer-a5-b-prelaunch` (did not write the deliverable).
**Reviewed tip.** `compute-20261208-a5-b-prelaunch` @
`ea63463d337c34e9a28b66f26fecb4526e08a7b1`.
**Date.** 8 Dec 2026.

## FINAL VERDICT: ACCEPTED WITH MINORS

### Blocking findings

- None. Every required check recomputed clean.

### Minor findings

- **m1 — `RECORD.md:32` (archive disclosure is slightly mischaracterized).** It said the
  2 archive failures are tests that call `git show <paper-commit>:docs/r1/PLAN.md`. The
  actual failures are:
  - `test_inference_modules_match_phase2_caller` → `git show a951e25c…:r1/c3/arms.py`;
  - `test_dev_source_gate_and_production_approval_are_distinct` → `git show 5766d5a0…:docs/r1/PLAN.md`.
  Both are `git show` failures because `archive-attempt/.git` is absent, so the conclusion
  is honest; only the "both PLAN.md" wording was wrong.
- **m2 — `RECORD.md:104` said "the two skips."** With no torch, the skipped cases are 5,
  not 2: the production-CLI test is parametrized 4× plus the Qwen one-forward test.
  "Two torch-gated production test functions" is correct; "two skips" was not.
- **m3 — `RECORD.md:26–27` / table said the driver binds the `-b` note path and `-b` PLAN
  row.** The driver contains the note path only as a comment and no `R1-P4-PHASE2-A5-PREDICT-ONLY-B`
  literal. The row/note are bound by `p4_predict_only.py` at `eba246c2` (L32–34), which the
  driver pins via `COMMIT` and preflights. Functionally correct; the wording was imprecise.

### What the reviewer independently recomputed

- **Refs:** branch `ea63463d…`, parent `483a6f42…`; `eba246c2` on
  `origin/local-20261208-04-a5-predict-fix`; review `a8278679` parent `a7215f6c`.
- **Manifest:** fresh `git archive` export → `sha256sum -c SHA256SUMS.txt` = **9/9 OK**.
- **Test:** Ada `ucrtasl`, checkout HEAD `eba246c2`, status clean; venv Python 3.12.10
  (`sha256 8a652c48…`), torch `2.6.0+cu124`, pytest `9.0.3`; `pytest -q` gave
  **24 passed in 2.37s, rc 0, 0 skipped**. `--collect-only` = 24 tests.
- **Archive attempt:** reproduced from a no-`.git` archive: **2 failed, 22 passed**, both
  `git show` rc 128. The clean checkout run is the 24/0 result.
- **Driver:** `bash -n` rc 0; sha256 `a22133b7…`; `COMMIT=eba246c2…`;
  `RUN_ID=trackp-p4-p2-a5-predict-20261208-b`; new code/run roots; no run-`-a` leftovers;
  manifest `code_commit` eba246c2; `INPUTS.json` `1447c879…`.
- **Not launched:** both `-b` roots absent, no `*20261208-b*` path, no `p4_predict_only`
  process, no `-b` journal/`gpu-admissions.jsonl`. The run-`-a` roots still exist.
- **Gate:** `binding()` at base/fix/record main raises `PredictStop: the exact author
  decision is absent from published PLAN §10`; the `-b` note is absent and the row count
  is 0; the draft says `approved: false`.
- **Scope:** branch diff 10 added files under `docs/r1/reports/d3b_a5_b_prelaunch_20261208/`
  only; no code, signed file, prediction, lease or campaign content.

### Merge recommendation

- It could be merged as-is; `origin/main 89ac04c2a` already merged `ea63463` with no
  change to the record directory. If the record is edited, fix m1 first; m2/m3 are
  clarity fixes.
