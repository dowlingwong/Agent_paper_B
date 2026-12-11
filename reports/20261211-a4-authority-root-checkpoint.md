# local/20261210-01 — A4 authority/execution-root fix checkpoint

for: coordinator

**Task ID.** `local/20261210-01`, P0 A4 runner repo-root blocker from Compute 221.

**Base.** Published `origin/main` `8ca9f302cff69940f9906e5aaa5addea28f0a00b`.

**Deliverable branch.** `local-20261211-a4-authority-root` at
`265d16162c1e1738d5677dcf0b1894fb7d18cb64`, pushed.

## Checkpoint result

- Separates authority reads (`--repo-root`: signed note, PLAN, amendment, confirmed record and release guard) from the executing checkout (`Path(__file__)` repository, HEAD equal to the signed `code_commit`).
- Calls `verify_code_review_commits` without `head` at the authority root and keeps `build-inputs` on its execution-root HEAD check.
- Updates the runner handoff text and adds a synthetic two-checkout end-to-end regression that publishes the note after the execution commit and runs `load_authorized_inputs` → `predict` → `replay` → `score`.
- Focused `r1/tests/test_c3_a4_run.py`: **94 passed, 1 skipped in 40.53 s**. `py_compile` and `git diff --check`: **PASS**.
- Matched full `r1/tests` base/tip job `bash-c289b8f64fd34941` is **RUNNING**; no full-suite result is claimed yet.
- Independent tier-E reviewer `a4-root-reviewer` is performing static review and will rerun the focused file only after the matched suite completes. No review verdict exists yet.

## Scope and jobs

- Changed paths: `r1/c3/a4_run.py`, `r1/tests/test_c3_a4_run.py`.
- `release.py` remains byte-identical to base at SHA-256 `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`; `a4_freeze.py` and `a4_contract.py` are unchanged.
- No host job, GPU lease, server, credential, real label, test/evaluation value or signed file was touched. No remote job was submitted.
- The assigned dirty worktree was left untouched; this unit uses an isolated task worktree and branch.

**Next:** collect the matched suite, obtain the exact-tip review, push the review-only descendant, then send the final report with the exact values-free Compute rebuild command. Publication to `main` remains with the coordinator.

**Decided alone:** used the runner module's repository as the default execution root, preserved the build-inputs check explicitly, and kept the release/signed pins unchanged.
