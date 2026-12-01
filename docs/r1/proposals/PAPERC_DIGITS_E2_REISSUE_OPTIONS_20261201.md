# Paper C digits E2 pilot — decision after the a01 resource STOP

**Recommend A, prepare one hardened reissue for signature.** Attempt `20261201T1430Z-a01` sealed after a
forward loss, with 20 of 60 roots complete and relevance unevaluated. This was the second observed loss on
the Mac route that day. The remaining stage allowance is 4,387 manager calls and 12,516 CPU executions.
[Sealed STOP record](../reports/paperc_digits_e2_pilot_20261201/STOP_RECORD.md)

| Option | Preparation and consequence |
| --- | --- |
| **A. Reissue with route hardening** | Review the supervisor, watcher and runner. A brief loss between operations can recover on the same admitted route. Ambiguous calls and persistent loss still end the attempt. Requires the cap and authorization changes, label-free failure-injection preflight and a new author signature. |
| **B. Reissue with the existing route behavior** | Apply the same cap and authorization changes, preflight and new signature. Keep the current policy of sealing on a failed forward check. This avoids the additional recovery implementation and retains the observed interruption risk. |
| **C. Stop the pilot** | Preserve the a01 record with relevance unevaluated. Spend no further pilot compute. The conditional Paper C fork and prospective work remain pending their own release. |

A and B each propose a fresh attempt of the complete fixed 60-root development roster, explicitly reusing its
registered seed keys. The new PLAN row would designate a02 as the single replacement collection.
a01 observations and diagnostic replays stay outside the relevance analysis. Both could exhaust the lower ceilings
before completing the roster. A planning proxy of seven proposer-seconds per call yields at most 8.53 proposer-hours
at the remaining call cap, excluding recovery and staging. At the stage design's 30 CPU-seconds per execution proxy,
the remaining CPU cap represents about 104.3 CPU-core-hours. These estimates are planning quantities. Paper B gets
the slot whenever it needs it.

Suggested decision reply for A: “Paper C E2 选 A，按原 60 个种子重跑，先完成线路加固和绑定预检，再送签。”
This selects the preparation option. Launch needs a later signature on exact reviewed bytes.
[Route design](PAPERC_DIGITS_E2_ROUTE_HARDENING_20261201.md) · [Unsigned a02 draft](../authorizations/PAPERC_DIGITS_E2_PILOT_REISSUE_DRAFT_20261201.md)
