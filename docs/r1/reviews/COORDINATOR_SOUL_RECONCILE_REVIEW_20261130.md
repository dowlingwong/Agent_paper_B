# Coordinator SOUL reconcile review (tier S, documentation)

Unit: `origin/coord-soul-reconcile` @ `34e39953ee5f0b58057fdd3dfc516539ad87a636`, one commit on `origin/main` `2872041548bc` (also the merge-base).
Independent reviewer: a fresh Claude subagent with no part in drafting, read-only, 30 Nov 2026.

**Verdict: ACCEPTED WITH MINORS**

## Findings

No blocking findings.

1. **Minor — escalating a STOP could be delayed (SOUL.md L85–88).** "Verify the underlying evidence … record the status as unknown" should not delay
   R1-AUTONOMY (2)/(5): a STOP that concerns evidence validity is Level 2 and goes to the author at once (SOUL L16 "a STOP is reported as a result").
   Suggested: "Verification never delays reporting a STOP or a blocking Level 2 item."
2. **Minor — "one owner and acceptance check per deliverable" now lives only in the linked runbook §7 (L79–80 vs old L73).** Acceptable; could be
   made explicit at L79.
3. **Minor — "new branches" dropped from step (2) (L62–63).** A delivered branch named in no report would go unseen.
4. **Minor — operability ambiguities:** L78 "any adopted design linked from them" undefined; L80 "record that at its SHA" (presumably `STATE.md`);
   L76 "the published refs" (`origin/main`, `origin/coord/<role>` after step (3)'s merges); L99 "recent project job receipts" (e.g. "the latest receipt
   for the same route and request").
5. **Info — the HTCondor section (L91–101) is consistent** with R1-NO-TIMEOUT, R1-HOST-FREE (3), R1-AUTONOMY (2) and R1-P4-D3-GPU-PREFLIGHT (2); a
   verification card is Level 1 routing; the `Start = undefined` caution matches recheck 6.

## Removed obligations: still present?

| Obligation | Where now |
|---|---|
| Keep IDs | L81 ("work that still applies") with runbook §7 step 2 |
| One owner and acceptance check per deliverable | Only via the runbook link (finding 2) |
| Publish ordered queues | L65 with runbook §7 step 3 |
| Unblock dependants in the same round | L81 "Reorder newly ready work in the same round" |
| Level 2 in AUTHOR.md, independent work continues | L88 |

Also still present: the daily Chinese digest (L68), immediate Level 2 when it blocks the critical path (L69), "merge what R1-AUTONOMY (3) allows" (L64).
No authority beyond the Level 1 row of canon/README L31.

## What was checked

Scope (`git diff --name-only`: only `canon/agents/coordinator/SOUL.md`; one commit; `git diff --check` clean); the full new file against PLAN §10
R1-AUTONOMY, R1-STAGE-APPROVAL, R1-HOST-FREE, R1-NO-TIMEOUT, R1-STEP-ORDER, R1-P4-D3-GPU-PREFLIGHT, `canon/README.md` L31–40, L63–79 and runbook §7;
links (the runbook path exists; `#7-dispatch-and-run-the-queues` and `#stage-approval-and-reporting` resolve); no other reference to the removed
"first dispatch pass" wording. Not checked: GitHub rendering; behaviour against the live `STATE.md`.
