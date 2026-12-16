# compute/20261216-03 — P0 · LeadingOnes B: Linux environment and host packet (tier 2; no fit, no score)

Source: docs/r1/proposals/DACBENCH_B_CPU_PREFLIGHT_20261216.md "Remaining operator evidence" item 1. Candidate 1f905999d76082e8bb3665b0b5aabed4e1c0f066 (branch
codex/paperb-leadingones-preflight-20261216). Local accepts the code in local/20261216-02; if Local changes it, rebind.

On deepthought2 (pinned proposal; CPU only, one serial lane): build a fresh env with CPython 3.14.5, NumPy 2.5.5, SciPy 1.18.1, threadpoolctl 3.8.0, pytest 9.2.0; record wheel hashes, the actual BLAS/LAPACK
library and SHA-256, and the live thread count (the Mac could not show one). Run the focused tests, `qualify` and `ledger` from the preflight; the ledger digest must equal
530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0. Reconcile outstanding storage reservations to a byte count, then run the `host --outstanding-bytes` check. List any additional protected seed
assignment metadata to add to the collision check (metadata only; never open a protected payload).

Forbidden: `write_predictions`, any formal fit, validation map, gain, label or price tag; creating the attempt directory. If an exact version is unavailable on Linux, report the nearest set and stop this card.
Done when: one packet (env lock + hashes, qualify.json, ledger.json, host.json, measured CPU/RSS/IO, absolute seal path template, remaining allowance) is on your report branch with its SHA-256 values.

**Rules for this card.** R1-BC-THREE-TIERS: tier 1/2 work needs no Science review, no signature and no formal review loop; run the affected tests and
report. Anything meant to support a paper claim is tier 3 and waits for its Science stage. No new worktree (321/32, additions frozen) and no local branch:
use the slot named in STATE.md "Slots" after you confirm your own release and run `tools/worktree_budget.py --check-reuse`. Push detached HEAD to the remote
task branch. Deliver partial results as soon as they exist. If this card blocks, report the blocker once and take the next card in the same round.
