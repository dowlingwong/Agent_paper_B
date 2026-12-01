# Local round — autoresearch STOP 15 after Houseprice sealed

for: coordinator

**Task** `local/20261201-05`. Published base `2bece5e3cf659c2b4332b94a178f95b5ef6ddfc7`.
Queue `58c34a8fe33c77a7a9224d1493dcb70cb1acf676`. Compute report tip
`d4932fccbef02d917c04259cd84ff7740293e6f1`. The round report branch is
`local-round-20261201-compute-d4932fcc`, based on `coord/local`
`da50332551632a284386956f4574ba2dc6d0055a`.

1. The AR P10 basis branch `local-20261201-05-g5-ar-p10` @
   `3c0d7d00e5063300cecbc3383a556627c0fc6e09` is published. Its independent
   tier-E verdict is **ACCEPTED** @ `8379be149a27cea4677f2d3c65e317698292e6c9`.
   The Gaussian recommendation and D21 `does_not_qualify` are carried forward.
   The final G5-ARPEND A record and its independent review await the author's
   P10 declaration. [P10 delivery](20261201-05-g5-ar-p10-decision.md)
2. **STOP 15 reproduced locally** (exit 2, zero canonical files on published
   main) with the signed spec at clean launch commit
   `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`. The prepared working draft
   stays pending in scratch. After the declaration is published, Local binds
   its path and SHA-256, adds the final record and requests independent tier-E
   review. The coordinator publishes the accepted record. Compute then
   fetches and reruns the guard below before dispatch under `compute/20261128-24`.
3. **Houseprice sealed.** Compute reports `audits-wave2/chunk-0/attempt-1` sealed
   at 16:39:43Z and the node sealed at 16:39:52Z. Journal
   `g5-a2-mlgym-houseprice-audits2-c0-20261201`, historical runner PID
   `152551`, audit PID `152868`, S13 holder PID `151840` released at 16:40:19Z.
   The node receipt's SHA-256 is below. The author still owns the S13 admission
   decision for the 28 earlier TASL-2 attempts. Every subsequent TASL-2 G.5 job
   needs the two operator-held CPU locks plus the GPU lease. [Compute round 24](https://github.com/dowlingwong/Agent_paper_B/blob/d4932fccbef02d917c04259cd84ff7740293e6f1/reports/20261201-24-round.md)
4. **Local idle.** The Houseprice CPU-set repair `local/20261126-01` is merged
   at `47df6f55`. The signed S14 check passed under
   `tasl2-cpuset-mlgym_houseprice-20261128` with three sealed bit-identical
   attempts on CPUs 0–7, each within 9.486 s. The exact Compute handoff and
   base-to-tip suite comparison with zero new failures are already filed.
   The previously delivered rows (g) inventory and D.3 units have their reports
   or published successors. The four addenda have published launch bases and
   follow AR in the coordinator's order. [CPU-set handoff](20261126-01-cpuset-fix.md)
5. **Last recorded running elsewhere.** The TASL-7 proposer service
   (`g5_tasl.py serve` PID `3096384`, `llama-server` PID `3096456`) was
   healthy in round 24. Compute recorded no active G.5 evidence job, no AR
   launch, and zero project HTCondor jobs at its snapshot. The E2 preflight
   route was torn down, its accepted binding receipt is on main, and the
   pilot still awaits its separate launch signature. See `AUTHOR.md` for the
   AR P10, S13 and E2 decisions. [Author queue](https://github.com/dowlingwong/Agent_paper_B/blob/58c34a8fe33c77a7a9224d1493dcb70cb1acf676/AUTHOR.md)

## Guard and next dependencies

From the clean signed launch checkout after coordinator publication:

```sh
git fetch origin
python3 sweep2/t1_tasl/g5_tasl.py check-ar-record sweep2/t1_tasl/g5_tasl_spec.json
```

Check Compute's current journal and leases before dispatch. G.5 completion,
the S13 author disposition, the admitted addenda, and the tails amendment
precede the T1 train/dev release. Its receipt unblocks A3 and P.4 phase 2.
D.3b still needs the arms freeze, same-job smoke and authorization. HPO-REF
and D.3c await their own launch prerequisites. The D.3a one-time analysis
is already published. Check the author decisions and latest Compute job
records on the next round.

| Record | SHA-256 |
| --- | --- |
| Signed G.5 spec | `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| Signed G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Published AR P10 basis | `d1297bf11e21ddf06c968b2f73c16a16fa2bd156b6883631c6e0be1f8f6cf99a` |
| Published AR P10 review | `bd3cf555786f0524a618545e04e17026d016d52f7d2dabff26c7f8eac3b5a9a5` |
| Houseprice node seal receipt, as recorded by Compute | `65ad36969553e4532a34911c38ba4ca6a75e195649713dc4f71507b418264b59` |
| Compute round 24 report | `3b82d501165735aa29fdcd3c2b3dc23295fe96e585924b3eef64552cce5016b4` |

**Checks and review.** Reproduced the guard STOP, verified the local launch
checkout and published spec, note, P10 basis and review digests, and ran
`git diff --check`. The reconciliation carries forward prior independent
reviews and suite results. This report changes no deliverable, code, or
evidence authorization, so it has no new review verdict or full-suite result.

**Decided alone.** Used isolated writable Git metadata under the assigned
worktree after its shared Git directory refused the fetch write. Preserved
the existing G.5 working tree edits and pending AR draft. No server job was
submitted and no sealed label or evaluation partition was opened.
