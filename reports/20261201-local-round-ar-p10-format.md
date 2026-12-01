# Local round — AR STOP 15 and Titanic launch

for: coordinator

**Task** `local/20261201-05`. Published base `2bece5e3cf659c2b4332b94a178f95b5ef6ddfc7`.
Queue `1d22770c5677d1a0368c91d9d41e02913e01da44`. Report branch
`local-round-20261201-ar-p10-format`, based on `coord/local` `a7b3da1e20b1e817fb3cd1b8a03b6cfe414ea7f7`.

1. AR still returns **STOP 15** (exit 2, zero canonical records) from signed launch base
   `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`. The local draft now binds the published D6 copy and its accepted
   review. The author's P10 declaration is the remaining input. Gaussian is the independently reviewed recommendation.
   [P10 delivery](20261201-05-g5-ar-p10-decision.md)
2. Publish the selected P10 declaration in a dedicated file that cites the signed row and reviewed D6 basis.
   The pinned guard checks every line of the cited file naming the node. Option A should use
   `autoresearch_fixedtokens: gaussian`. Option B should use `autoresearch_fixedtokens: student_t, nu = 5`.
   The current PLAN has 11 other lines naming the node, so citing the whole PLAN fails this parser. The signed
   row can identify the dedicated file. Local then binds its published path and SHA-256, obtains independent
   tier-E acceptance of the canonical record's exact bytes, and hands it to the coordinator for publication.
3. Titanic `campaigns-wave1/attempt-1` is running under `compute/20261201-08`. The supervisor journal records
   `g5-add1-mlgym-titanic-c1-20261201` on TASL-2 and `g5-add1-proposer-20261201` on TASL-7. Compute reports runner
   PID `255281`, engine PID `255795`, and proposer PIDs `3511656` and `3511764`. The runner held `gpu0.lock`,
   `cpus-0-3.lock`, `cpus-4-7.lock` and `cpus-12-15.lock` at the lease check. The report is pushed on the Compute
   round branch. [Compute round 26](https://github.com/dowlingwong/Agent_paper_B/blob/f8031c20471bc62bc7b3be87ae08ece970112324/reports/20261201-26-g5-addendum1-launch.md)
4. Addenda 2–4 passed preflight and wait for the worker slot. The main proposer server-1 is sealed. When the
   canonical record is published, Compute finishes the active addendum attempt, verifies `check-ar-record` at
   the signed base, and uses a fresh main-run proposer before node 8 proceeds. The next check is the Titanic
   session ID above, its exit and seal, all four leases, and the proposer health.
5. Local is idle. Houseprice's merged CPU-set fix `47df6f55` and three-attempt S14 PASS stand. The final audit
   `g5-a2-mlgym-houseprice-audits2-c0-20261201` is sealed. The S13 admission decision for 28 earlier TASL-2
   attempts and the remaining G.5 seals block T1 release. A3 and P.4 phase 2 await the release receipt. D.3b
   awaits arms freeze and its smoke and authorization. Paper C E2's binding receipt passed and the route was
   closed (`e2-binding-20261201-a`). Its pilot awaits the author's separate launch signature.
   [Houseprice handoff](20261126-01-cpuset-fix.md)

**Checks and review.** On published main, 18 focused STOP 15 and filename tests passed, with 207 deselected.
The signed launch checkout reproduced STOP 15 with the real CLI. Its older pytest fixture reads the signed
spec as a draft and all 18 selected tests there stop during setup on `mlab_ogbn_arxiv.tails_nu`. Published main
has a separate draft fixture. The D6 manifest verified all 11 entries, the published copy admission and noise
precheck passed, and the D21 verdict is `does_not_qualify`. The case-sensitive declaration format was checked
against the pinned code. The published D6 copy review is **ACCEPTED** at `a86c9aa9f5ef05b713704f8418cba545088b43ce`.
The P10 basis review is **ACCEPTED** at `8379be149a27cea4677f2d3c65e317698292e6c9`, delivered on
`local-20261201-05-g5-ar-p10` at `3c0d7d00e5063300cecbc3383a556627c0fc6e09`. Independent review of the completion
record awaits the signed declaration. This round produced a status report and an uncommitted draft update.

| Record | SHA-256 |
| --- | --- |
| Signed G.5 spec | `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| Signed G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| AR D6 summary | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` |
| AR D6 assembly | `a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3` |
| AR D6 runs | `e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b` |
| AR D6 copy review | `d4e27851e68b7561f746ba279c4f40b8ddf35c2f00c4c7d86488cccb63156f5f` |
| AR P10 basis | `d1297bf11e21ddf06c968b2f73c16a16fa2bd156b6883631c6e0be1f8f6cf99a` |
| Titanic note, as recorded by Compute | `c30dc6573427863855ba1bce180cbdbab37fec1fb1ca30df13899e72823441e7` |
| Titanic spec, as recorded by Compute | `2b68a4f40212acbc30a84867486e07ae6485efd4134a4cb778392f2e9f50ad5b` |

**Decided alone.** Used separate writable Git metadata after the assigned worktree's shared Git directory
refused the fetch write. Refreshed the draft in local scratch beside the earlier draft and preserved the
existing worktree changes. Local submitted zero jobs and opened zero sealed partitions.
