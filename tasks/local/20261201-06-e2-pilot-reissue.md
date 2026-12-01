# local/20261201-06 — Paper C E2 pilot after the resource STOP: route hardening and a reissue draft (desk only; no job)

Attempt `20261201T1430Z-a01` stopped `WindowClosed` (`forward_unavailable`, 20:19:33Z): 20/60 roots complete, `s54020` partial, 39 not started; charges 413
calls, 1,344 CPU executions; sealed `relevance unevaluated`; record ACCEPTED (Compute round 20261201-30). The signed note fixes this attempt id and its paths,
so a new attempt needs a reissued note and the author's signature. Prepare, for the author's choice:
1. **Route hardening** — this is the second Mac two-hop forward loss today (C(b) 04:23Z). Propose the smallest reviewed change that keeps the signed route but
   survives a transient drop: e.g. a supervised forward that restores itself, a watcher grace period that checks `/v1/models` several times before revoking
   admission, the boundary at which a root is re-attempted as infrastructure (as C(b)'s signed route clause does) instead of closing the window. State which
   changes need code (runner/watcher) and review.
2. **Reissue draft** — a fresh attempt id and paths; the full fixed 60-root roster (no root selected from the interim data); per-attempt caps reduced so the
   **stage total** stays within R1-PAPERC-E2-STAGE-A (remaining ≤ 4,387 calls and ≤ 12,516 CPU executions after a01's 413 / 1,344); a01 stays preserved and
   is not pooled with the new attempt; a01's seeds — say whether reusing roots `s54000`–`s54020` in the new attempt is acceptable under the stage design and
   the seed registry, or whether the reissue must use a fresh block.
3. A one-page option sheet (reissue with hardening / reissue as is / stop the pilot with relevance unevaluated) with a recommendation.
Tier-E review of 1–3. Report on `coord/local`. Priority: first for Local.
