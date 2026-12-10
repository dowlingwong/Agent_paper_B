# Tier-E independent re-review: Paper B P1/P2 theory diagnostics

- **Final candidate:** `local-20261210-04-theory-diagnostics` @ `fd773bcca445fcb7f2cd3e79ebbb87f03a7ef7a2`
- **Base:** `origin/main` @ `136976010589d2005829c740a9dbfc9149bbd21e`
- **Prior review:** `1db78673e657611cd14d9f0570ba4e48bd446670` on `review-20261210-04-theory-diagnostics`
- **Re-review branch:** `review-20261210-04-theory-diagnostics-r2`
- **Verdict:** **NOT ACCEPTED — one operational hold defect remains; one minor statistical reporting fix is also required**

This is a fresh review of the final candidate diff against `136976010`, including the code fixes at `16f97904b`, the
fixture correction at `80fcb1869`, and the final incident-classification document at `fd773bcca`. I did not run pytest
or any real preflight/run, open real labels/test/evaluation/sealed data, repeat the broad ledger read, use SSH, or read
credentials. I inspected code, tests, documentation, coordinator text, and the supplied suite logs only.

## Closure of prior F1–F6

| Prior finding | Final assessment |
|---|---|
| **F1 Major — P2 equal-cell rather than equal-node** | **Closed for the primary estimand.** `_p2_node_summary` requires both modes, averages their correlations within node, and `_bootstrap_p2_nodes` averages supported nodes equally (`theory_diagnostics.py` lines 1678–1834, 1904–1948). Both modes receive the same instance draw. A new minor issue affects auxiliary node/mode intervals (R2 below), not the primary pooled interval. |
| **F2 Major — chronology not fail-closed / table order** | **Closed for the findings as raised.** Budget gaps now force table-only fallback; identity, invalid-budget, duplicate-budget, and nonmonotonic-budget corruption refuses before label read (lines 493–497, 576–613). The table reader rejects duplicate IDs and nonmonotonic per-campaign order, and fallback preserves pinned table order (lines 420–465, 849–854, 936–940). Tests cover these cases. |
| **F3 Major — all-undefined P2 render crash** | **Closed.** Rendering branches on pooled status and emits an unavailable message plus included/excluded nodes (lines 2275–2288); `test_all_unsupported_p2_renders_unavailable` covers it. |
| **F4 Minor — mixed-table byte-read disclosure** | **Disclosure closed; authorization still pending.** The module, preflight report, methods, and handoff now state that full mixed-table bytes are read for the required SHA pin while only train/dev rows are parsed and retained. The document explicitly retains the scope hold. The coordinator's earlier broad-inventory classification is recorded at `b0af9911f` as procedural/no exposure; it does not decide this separate mixed-table scope. |
| **F5 Minor — missing Compute/CLI handoff** | **Not closed safely.** An exact command block now exists, but it contains active table-reading preflight and active real-run commands under a `NO RUN` heading. See R1. |
| **F6 Low — stem/atomic no-replace** | **Closed.** Stem validation, fully written temporary files, atomic no-replace hard-link publication, rollback, and tests for unsafe stems, existing pairs, symlinks, and second-link failure are present (lines 2296–2368; tests 708–751). |

The equal-node P2 primary also propagates undefinedness correctly at the pooled level: if either required mode is
undefined for a node, that node is undefined; if any required node is undefined, the pooled replicate is counted and
excluded rather than zero-filled. Duplicate draws remain distinct bootstrap roots, and all pairs/spells for a drawn
instance are carried together.

## New findings

### R1 — Major / operational — the “NO RUN” handoff contains executable held commands

`PREFLIGHT.md` lines 108–139 is labelled “Paste-ready Compute handoff” and says **NO RUN**, but the fenced block contains
an active `preflight` command with both mixed proposal tables and an active `run` command with both release roots. The
only guard on the run is the preceding comment, “Held command: execute only after the coordinator's written
scope/incident decision.” A shell comment does not prevent execution when the block is pasted. The active preflight
also performs the full mixed-table byte read that F4 says remains undecided.

This does not create a code-level label leak by itself, but it fails to retain the stated operational hold in the
paste-ready artifact. An accidental paste could perform the disputed table read and then read real train/dev labels
before the coordinator's F4 decision.

**Required fix:** separate the authorized/held steps. Do not present a table-reading preflight or real run as an active
paste-ready command while F4 is pending. Put the held run in its own clearly disabled block (every command commented or
behind an explicit acknowledgment variable/guard), and state the written decision required to enable it. Re-review the
handoff before Compute receives it.

### R2 — Minor / statistical reporting — auxiliary P2 intervals are asymmetrically conditioned

The primary pooled bootstrap is correct, but `_bootstrap_p2_nodes` breaks out of the node loop at the first undefined
node (lines 1744–1788). Values already appended for earlier nodes/modes remain in `node_arrays`/`mode_arrays`, while
later nodes and the second mode are never evaluated for that replicate. Consequently:

- an early node's interval is conditional on that node alone;
- a later node's interval is conditional on all earlier nodes also being estimable;
- a mode's interval depends on whether the other mode was processed before the break.

The `undefined_or_inestimable_replicates` and per-mode undefined counts therefore mix own estimability with arbitrary
node/mode ordering (lines 1789–1808). This does not change the equal-node primary point or pooled interval, but the
reported node/mode intervals and undefined counts are not the descriptive quantities they claim to be.

**Required fix:** evaluate every node and both modes for every replicate, append each node/mode value whenever that
specific quantity is estimable, and separately mark the pooled replicate undefined if any required node is undefined.
Alternatively suppress the auxiliary intervals until this is fixed. Add a test where an early node is undefined and a
later node/mode remains estimable, and verify the later interval is still populated.

## Observation, not a blocker

A ledger symlink/path escape is reported as `ledger_path_escape` and degrades to table-only fallback rather than hard
refusal (lines 563–567, 493–497). The escaped bytes are not read, P2 is disabled, and the loss is reported, so this is a
safe degradation rather than a repeat of F2. A hard refusal would be clearer, but I do not block on it.

## Test and provenance evidence

The lead reports focused tests **26 passed in 3.46s**. I did not rerun them. The supplied full-suite logs end with:

- base `136976010`: **134 failed, 3807 passed, 196 skipped, 185 errors**;
- tip `fd773bcca`: **134 failed, 3833 passed, 196 skipped, 185 errors**;
- comparison: **319 failure/error IDs on each side, 0 new, 0 missing**.

I verified the supplied tip-log SHA-256
`bf7fee0027dcc544057cd295f6582d2e31155e920137d1a52763d8e3a34ec4e6` and comparison SHA-256
`7d18c01a75fc637ab1714755f93d4dd55d6ced80473d4b69ca6ccb28fbe568a1`; both match. The +26 passes are consistent with
the added focused tests, and the failure/error ID sets are unchanged.

## Final verdict

**NOT ACCEPTED @ `fd773bcca445fcb7f2cd3e79ebbb87f03a7ef7a2`.** The original F1–F3 and F6 code defects are closed, and
F4 is now accurately disclosed. R1 must be fixed before the handoff can be considered to retain the coordinator's
NO RUN/F4 hold. R2 should be fixed in the same revision so auxiliary P2 intervals are statistically interpretable.
After those changes, a short document/code re-review is sufficient. No real diagnostic run is authorized by this
addendum.
