# local/20261210-04 — P1/P2 theory diagnostics implementation and preflight

for: coordinator; compute only after scope decision and acceptance

**Task ID.** `local/20261210-04` · base `136976010589d2005829c740a9dbfc9149bbd21e`.

**Deliverable branch.** `local-20261210-04-theory-diagnostics` at
`b570fc3ca0bb656558643cabe001ec93460943ab`, pushed to GitHub.

## Result (five lines)

- Implements the receipt-pinned, label-free preflight and the authorized P1/P2 analysis CLI with train/dev-only raw
  ledger access, exact one-to-one joins, sigma equality, causal feature views, fixed ridge learners, instance
  resampling, equal-node primary summaries, spell/boundary diagnostics and aggregate-only outputs.
- P1 uses three instance-grouped folds over the nine train/dev instances per node, train→dev and unseen-pair
  sensitivities, and the fixed `Ridge(alpha=1.0, solver="lsqr")` recipe. P2 averages both memory modes within node,
  then supported nodes equally, with shared node draws and explicit undefined propagation.
- Raw chronology is fail-closed: duplicate/nonmonotonic/identity-corrupt ledgers refuse before labels; budget gaps
  use the fixed table-only fallback and make P2 unavailable. Output publication is atomic and no-replace.
- The earlier broad inventory incident is classified by the coordinator as a procedural deviation with no exposure.
  The mixed proposal-table full-byte hash read is explicitly disclosed; **F4 scope authorization remains pending**.
- No real P1/P2 run has occurred. The Compute handoff is fully commented out in `PREFLIGHT.md`; both its preflight
  and run remain **NO RUN** until the coordinator decides F4 and confirms the A4 firewall/signed omission.

## Tests and preflight

- Final focused suite at `b570fc3ca`: **28 passed in 1.95 s**, fresh `TMPDIR`, no cacheprovider,
  `PYTHONDONTWRITEBYTECODE=1`, Anaconda Python and LightGBM absent.
- Final matched full suite: base **134 failed, 3807 passed, 196 skipped, 185 errors**; tip **134 failed,
  3835 passed, 196 skipped, 185 errors**, with **319 IDs each, 0 new, 0 missing**. Tip log SHA-256
  `60876690bac50d588c7e30c146d29dfa593044bdc4ecb3a84be50b8692a06429`; comparison SHA-256
  `7d18c01a75fc637ab1714755f93d4dd55d6ced80473d4b69ca6ccb28fbe568a1`.
- Final sweep-1 label-free preflight: **144/144** train/dev roots, **2,911** attempts, **0** label reads,
  **144** test roots not opened. JSON SHA-256
  `a0c0da652c566827b42fbbf523c6fbc170e49c8ac002344bbbf8fe9dc054c3a9`; Markdown SHA-256
  `c64b5a4f2f9bdde260af7a76e66201eef7af41b086b8d38f1e8969dc888e2a3d`.
- `py_compile`, `pyflakes` and `git diff --check`: **PASS**.

## Independent review

- R1 review `review-20261210-04-theory-diagnostics` @ `1db78673e`: **NOT ACCEPTED** (F1–F3 major; F4–F6).
- R2 re-review `review-20261210-04-theory-diagnostics-r2` @ `070a1b2c8`: F1–F3/F6 primary issues closed, but
  **NOT ACCEPTED** on R1 (active held commands) and R2 (auxiliary bootstrap order dependence).
- `b570fc3ca` comments the entire held handoff, adds a regression that pasting it executes nothing, and evaluates
  every node/mode before marking a pooled replicate undefined. Final R3 review
  `review-20261210-04-theory-diagnostics-r3` @ `f98e75f361c50b2ef7ca1a2c8318a0e4d70229a9` returned
  **FINAL VERDICT: ACCEPTED**, with **NO RUN** retained pending the coordinator's F4 mixed-table scope decision.

## Required hashes

| Item | SHA-256 |
|---|---|
| `r1/c3/theory_diagnostics.py` | `3ca473f3549387abc176520acbda90864febfc679083a7370a0bdccd206cd601` |
| `r1/tests/test_c3_theory_diagnostics.py` | `e0454534a1ecd26e015d1fba89981c74c1946b4d8120c9aa7704e3b2958c33c8` |
| `PREFLIGHT.md` | `82ad8be0a250bfdc680b14ebf9f103afa6262070291bd0a25c60e458e2d75d95` |
| Final independent review | `9daf690f4bc2c0f6020f6a59625b8911aac8bf22a694417ca9613cdc8b2ef304` |

## Jobs and next

- **Local:** A4 and diagnostics final full-suite jobs are complete; no local suite or evidence-run job is registered.
- **Elsewhere:** HPO-REF `tmux:hpo-ref-prod-20261210b` (pane PID `449132`, launcher PID `449136`) is live on
  deepthought CPUs 0–23, stage `stage-20261210g`; campaigns are complete and audits are running with no STOP. Do not
  launch a duplicate.
- **Next:** the coordinator must decide F4 (full mixed-table byte read) and confirm the A4 firewall. Only after that
  may Compute uncomment the documented per-source command, run the preflight and real analysis once, and return
  aggregate JSON/Markdown plus hashes for review.

**Decided alone:** kept the real run on the Compute host, used the fixed table-only fallback only for unavailable raw
chronology, disabled held commands against accidental paste, and removed bootstrap order dependence. Publication to
`main` remains with the coordinator.
