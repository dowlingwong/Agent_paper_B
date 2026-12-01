# Local round — AR STOP 15 and Titanic wave 1

**Task** `local/20261201-05`. **Base** `2bece5e3cf659c2b4332b94a178f95b5ef6ddfc7`.
**Queue** `36376f7ab9bb228b47448db81ff63cc2f0d897b3`.
**Report branch** `local-round-20261201-fa8e45cd`, based on `coord/local` `cc7deef17d8f95af6470db3e38923b4f71576a5d`.

1. **STOP 15 reproduced.** The read-only guard at the signed launch base `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`
   exited 2 with zero canonical completion records on published main. The completion record is pending the author's
   signed AR P10 declaration. The draft already binds the published D6 copy and records D21 as `does_not_qualify`.
   [Declaration format and prior handoff](20261201-local-round-ar-p10-format.md)
2. **Tests and review.** On the published base, `python3 -m pytest -q -p no:cacheprovider -rfE r1/tests/test_t1_g5_tasl.py -k 'stop_15 or near_miss_record_names'`
   gave **18 passed, 207 deselected** with a fresh temporary directory. The D6 copy is independently **ACCEPTED**
   at `a86c9aa9f5ef05b713704f8418cba545088b43ce`. The P10 basis is independently **ACCEPTED** at
   `8379be149a27cea4677f2d3c65e317698292e6c9`, delivered on `local-20261201-05-g5-ar-p10` at
   `3c0d7d00e5063300cecbc3383a556627c0fc6e09`. Review of the completion record awaits the declaration.
   This round's change is a status report. [P10 delivery and binding hashes](20261201-05-g5-ar-p10-decision.md)
3. **Running elsewhere, checked against the supervisor journal and Compute's round 27.** Titanic
   `campaigns-wave1/attempt-1` was 2/4 instances complete at 18:32Z with no STOP, one active attempt and all four
   leases held. TASL-2 session `g5-add1-mlgym-titanic-c1-20261201` has runner PID `255281` and engine PID
   `255795`. TASL-7 session `g5-add1-proposer-20261201` has PIDs `3511656` and `3511764`. Compute checks the
   original attempt's exit, seal, leases and proposer health before the next wave. Addenda 2–4 wait serially.
   [Compute round 27](https://github.com/dowlingwong/Agent_paper_B/blob/fa8e45cd37e30f9b21862eec336b80adf334ad93/reports/20261201-27-g5-addendum1-progress.md)
4. **Houseprice.** The CPU-set fix `5f1aead043fd2dba7a82403b61bfa798b113b528` is merged at `47df6f55`,
   its three-attempt S14 result is PASS, and the final G.5 audit under `g5-a2-mlgym-houseprice-audits2-c0-20261201`
   is sealed. The author's separate S13 evidence-admission decision still covers the 28 earlier TASL-2 attempts.
   [CPU-set acceptance and Compute handoff](20261126-01-cpuset-fix.md)
5. **Local idle.** The remaining Local work waits on AR P10, the remaining G.5 seals and S13 admission.
   T1 release and the tails amendment precede A3 and P.4 phase 2. D.3b waits for the arms freeze, same-job smoke
   and signed note. HPO-REF waits for its signed stage launcher. Paper C E2's binding receipt passed and the
   temporary session `e2-binding-20261201-a` is closed. Its separate pilot launch signature is pending.

| Binding | SHA-256 |
| --- | --- |
| Signed G.5 spec | `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| Signed G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| AR D6 summary | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` |
| AR P10 basis | `d1297bf11e21ddf06c968b2f73c16a16fa2bd156b6883631c6e0be1f8f6cf99a` |
| AR P10 basis review | `bd3cf555786f0524a618545e04e17026d016d52f7d2dabff26c7f8eac3b5a9a5` |
| Houseprice S14 PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Titanic proposer record, from Compute | `2d20b23315b8e9f7bb8df6d8d8019a8091e4cf2c828e37d5183aa3f336f5f3cd` |

**Next Local round.** Check published main for the signed P10 declaration and the coordinator queue for new cards.
When the declaration lands, bind its path and SHA-256 and obtain independent tier-E acceptance of the canonical
record's exact bytes. The coordinator publishes under G5-ARPEND A. Compute then refreshes published main and runs
`python3 sweep2/t1_tasl/g5_tasl.py check-ar-record sweep2/t1_tasl/g5_tasl_spec.json` from the signed launch base.
Node 8 waits for the active addendum attempt and needs a fresh main-run proposer before launch.

**Decided alone.** Used separate writable Git metadata inside the assigned worktree after fetch could not write
its shared `FETCH_HEAD`. Preserved the existing worktree changes and AR draft. Local submitted zero jobs and
opened zero sealed partitions.
