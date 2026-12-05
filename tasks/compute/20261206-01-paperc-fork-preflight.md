# compute/20261206-01 — Paper C paired forks: Paper B-safe window + inert preflight (behind any Paper B work)

R1-PAPERC-E2-FORK-A; preparation merged on `main` `f8aea8a6` (tier E ACCEPTED @ 5e3ca247; coordinator: `test_e2_fork.py` 7/7 with harness a3fedbbd).
Exact unsigned package: `docs/r1/authorizations/PAPERC_DIGITS_E2_FORK_AUTHORIZATION_DRAFT_20261205.md`, spec
`docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json`, seed manifest `paperC/seeds/digits_e2_fork_manifest_20261205.json`.

Check a Paper B-safe window on deepthought2 and run `python3 -m paperc.e2_fork_run --preflight <spec>` exactly as the draft's preflight section says
(clean detached checkout at the bound executable commit; spec by path). Inert: no attempt roots, no manager call, no collection. Write
`docs/r1/reports/paperc_digits_e2_fork_20261205/PREFLIGHT.md` with the `Verdict: ACCEPTED`, `Code-Commit:`, `Spec-SHA256:`, `Attempt-ID`, both
bounds, `Dispatch: false` and `Paper-B-Window: ACCEPTED` lines the runner checks, plus the contemporaneous cost/resource receipt, on branch
`compute-20261206-01-fork-preflight`; then the coordinator routes its review and Local renders the exact launch note for the author.
Paper B first: if the author's T1 reading decision lands, the T1 work takes precedence.
