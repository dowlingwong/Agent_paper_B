# A4 B1–B5/m1–m5 checkpoint — local/20261210-01

for: coordinator

**Task ID.** `local/20261210-01` · base `origin/main`
`136976010589d2005829c740a9dbfc9149bbd21e`.

**Checkpoint branch.** `local-20261210-01-a4-gate-release-path-v2-r2` at
`d516609d583bd0eef542778472a27c19f805d27e`, pushed to GitHub. This is the
combined source checkpoint, not the final split delivery.

## Result (five lines)

- B1–B5 and m1–m5 are implemented: pre-load admission, attempt-unused refusals,
  real `/props` handling, no-op-only inert rows, builder-derived PRE-DUP
  population, signed runtime/measurement binding, q8_0 flags and realistic fixtures.
- Replay requires a distinct post-prediction admission; the checker reads the
  signed measurement bytes and enforces admission/preflight/preseal/receipt/
  completion chronology.
- Focused suite: **142 passed in 245.83 s** (`test_c3_a4_run.py`,
  `test_c3_a4_freeze.py`, `test_c3_release.py`), LightGBM absent.
- Independent static re-review reports **no remaining blockers**; final review
  of the exact split tips and matched full-suite comparison are still pending.
- No remote job was submitted. HPO-REF remains live elsewhere:
  `tmux:hpo-ref-prod-20261210b`, pane `449132`, launcher `449136`, stage
  `stage-20261210g`; Compute 188 records 152/252 audits complete.

## Next

Create the coordinator-required split: runner modules/tests on the original
`release.py` (SHA-256 `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`),
and the two-record release change plus prerequisites on a separate branch held
for the signed G.5 code-pin supersession. Run matched full suites, obtain final
independent review, push both task branches and issue the final report.

**Decided alone:** kept duplicates non-inert for prediction/replay while leaving
them outside label-gated PRE-SELECT/isotonic fitting, because the signed
`arms_freeze.training_rows` forbids duplicate audit-label rows; this matches the
A3/A5 population rule and is disclosed in the authorization draft.
