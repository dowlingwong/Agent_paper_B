# Initial independent review of compute/20261213-04 (code tip 4a9098068)

**Verdict: CHANGES REQUIRED.** Reviewer: fresh subagent `review-04`, did not write the code. Read-only; no remote host, scheduler, GPU, credential or sealed input was touched.

## B1-B6

| Finding | Status | Evidence |
|---|---|---|
| B1 roster-order streak + gap | OPEN (partial) | First-attempt outcomes and adjacent-pair check were correct, but the out-of-order gap was a permanent stage freeze instead of the reference's hold/break. The A/B/C late-success regression was absent (the candidate test passed on base for a wording-only reason). |
| B2 reconciled charge + adapter-verified terminal | CLOSED | `charge_ok is True` required unless the manifest explicitly waives independent charge; attempt receipt written; tests `test_b2_*`. |
| B3 absent/unknown/unreachable + ssh timeout | CLOSED | launch evidence -> `unknown`; tmux rc 255/124 -> `unreachable`; `has-session` + evidence probe; 30 s ssh timeouts; tests `test_b3_*`. Caveat: subprocess `unknown` never resolves to absent even when the PID is provably dead (conservative wedge, no safety issue). |
| B4 fence before submit / epoch / earlier attempts | OPEN — blocking | Local path was good, but `TmuxAdapter.submit` checked the fence only at entry, then ran the status probe and `tmux new-session` with no re-check; `scan_duplicates` ignored an earlier `unreachable` attempt. A two-writer takeover during the status probe started both attempts. |
| B5 exclusions/pins/PYTHONPATH | CLOSED with minors | Resolved roots, symlink/broad-root refusal, resolved exec/script, required pins, child `PYTHONPATH` drop. Minor: `stem.endswith(forbidden)` made `aggregate.py` a false positive; executable-pin tests were incomplete. |
| B6 cancel via launch record/identity | CLOSED | PID start marker, `.adapter/<name>.json`, token/pgid/`os.getpgid` checks; tests `test_b6_*`. |

## Other findings

- One-lane-per-card was implemented but untested; lane refusal was logged as `blocked_disk`.
- `CUDA_VISIBLE_DEVICES` was set but untested; an inherited value was not cleared when a root had no UUID.
- Remote GPU probe and post-spawn occupancy were not wired into the CLI (SCHEMA overclaimed).
- Batch semantics (`batch.size`, batch close/receipt) and M4 caps/freshness/liveness remain open from the prior review.
- `README.md` still described the 100-test `compute/20261213-02` state.
- Tests: 117 passed; 16/17 new tier-E tests fail on the base export; original 21 probes: 18 failed, 3 passed (property probes; 13 manifest errors from the now-required pins).

## Disposition

B1, B4 and B5 minors were fixed in `1fccc1ca1`; a delta re-review was requested. B2/B3/B6 were already closed.
