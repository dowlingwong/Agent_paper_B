# Local round — AR STOP 15 and the expansion addenda dispatch

**Task** `local/20261201-05`. Published base `2bece5e3cf659c2b4332b94a178f95b5ef6ddfc7`.
Coordinator queue `1d22770c5677d1a0368c91d9d41e02913e01da44`. Compute report tip
`5fad5cf850d50ed1ad0eb673cef1407d0172f9c6`. Report branch
`local-round-20261201-addenda-dispatch`, based on `coord/local` `f84d9e05f4d594fb9c869bf7f50d063581bed895`.

1. **AR is pending.** The published-main guard returned `STOP 15` (rc 2, zero canonical
   completion records), from the clean signed launch commit `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`.
   The published P10 basis recommends Gaussian. Delivery `local-20261201-05-g5-ar-p10`
   `3c0d7d00e5063300cecbc3383a556627c0fc6e09`, independent tier-E **ACCEPTED** at
   `8379be149a27cea4677f2d3c65e317698292e6c9`. The D6 copy review is **ACCEPTED** at
   `a86c9aa9f5ef05b713704f8418cba545088b43ce`. The final record awaits the author's
   P10 declaration. [P10 delivery](20261201-05-g5-ar-p10-decision.md)
2. **Houseprice is sealed.** The CPU-set fix `local/20261126-01` merged at `47df6f55`.
   Its signed S14 check passed with three sealed bit-identical attempts on CPUs 0–7,
   each within 9.486 s. The existing independently accepted Compute handoff includes
   the exact rerun command and full-suite comparison with zero new failures. The
   final G.5 audit job `g5-a2-mlgym-houseprice-audits2-c0-20261201` (runner PID
   `152551`, audit PID `152868`) sealed at 16:39:43Z, the node sealed at 16:39:52Z,
   and S13 operator holder `151840` released the CPU leases at 16:40:19Z.
   [CPU-set handoff](20261126-01-cpuset-fix.md)
3. **Compute has an independent ready card.** At 18:25 CET the coordinator dispatched
   `compute/20261201-08` to run addenda 1–4 serially while AR waits. The clean bases are
   `88edb84f` (Titanic), `4ee43037` (MetaMaze), `e9441f03` (ETTh1), and `f96069d0`
   (Forest Cover). Compute's round 25 predates this dispatch. Its last host observation
   showed TASL-2 idle, zero project HTCondor jobs, and a healthy TASL-7 proposer (PIDs
   `3096384` and `3096456`). The supervisor journal had no AR or addendum job ID at
   this check. Next round, check for the Titanic intent, job ID and lease receipt in
   `coord/compute` and the journal. [Compute card](https://github.com/dowlingwong/Agent_paper_B/blob/1d22770c5677d1a0368c91d9d41e02913e01da44/tasks/compute/20261201-08-g5-addenda.md)
4. **Local is idle after reconciliation.** The historic ready rows (g) card is delivered,
   and the newer P.4, D.3b and Paper C desk units have reports or published successors.
   The next Local action is binding the published AR P10 declaration's path and SHA-256
   into the single canonical G5-ARPEND A record and getting independent tier-E acceptance
   of those exact bytes. The coordinator publishes it. Compute then refreshes `origin/main`
   in the clean signed checkout and runs `python3 sweep2/t1_tasl/g5_tasl.py check-ar-record sweep2/t1_tasl/g5_tasl_spec.json`.
   Under the new dispatch order, the current addendum attempt finishes before node 8 takes
   the slot. Compute verifies the three S13 leases before dispatch.
5. **Other blockers.** T1 release waits on the completed G.5 set, admitted addenda, tails
   amendment and the author's S13 disposition for the 28 earlier TASL-2 attempts. A3 and
   P.4 phase 2 wait for the T1 release receipt. D.3b waits on the arms freeze and its
   separately authorized path. HPO-REF and D.3c await their own launch prerequisites. The
   Paper C E2 binding receipt passed and the route was torn down (`e2-binding-20261201-a`).
   Its pilot waits for the separate author signature and published launch row.
   [Author queue](https://github.com/dowlingwong/Agent_paper_B/blob/1d22770c5677d1a0368c91d9d41e02913e01da44/AUTHOR.md)

| Record | SHA-256 |
| --- | --- |
| Signed G.5 spec | `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| Signed G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| AR D6 summary | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` |
| AR D6 copy review | `d4e27851e68b7561f746ba279c4f40b8ddf35c2f00c4c7d86488cccb63156f5f` |
| AR P10 basis | `d1297bf11e21ddf06c968b2f73c16a16fa2bd156b6883631c6e0be1f8f6cf99a` |
| AR P10 basis review | `bd3cf555786f0524a618545e04e17026d016d52f7d2dabff26c7f8eac3b5a9a5` |
| Houseprice S14 PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Houseprice node seal receipt, as recorded by Compute | `65ad36969553e4532a34911c38ba4ca6a75e195649713dc4f71507b418264b59` |

**Checks and review.** Reproduced the guard STOP, verified the published pins and hashes,
confirmed the prior delivery ancestry, reconciled the worker reports and journal, and ran
`git diff --check`. This status update carries forward the accepted reviews and suite
results. It introduces no code and adds no suite result. The completion record and its
review verdict are pending the signed P10 decision.

**Decided alone.** Used isolated writable Git metadata after the assigned worktree's shared
Git directory refused the fetch write. Kept the existing G.5 edits and the AR working draft
in place. This round submitted zero jobs and opened zero sealed partitions. The provisioned
launcher checks the Local queue again after its 30-minute idle interval.
