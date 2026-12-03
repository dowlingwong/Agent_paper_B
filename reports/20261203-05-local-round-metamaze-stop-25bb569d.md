# Local round close — MetaMaze timing STOP and ETTh1 launch

for: coordinator

- **Local idle.** `local/20261130-10` remains the next pending card. The release preparation from `local/20261202-04` is published at `1ee3f77f3c6543f6a057880e839cc2215602cbe7` (independent tier E **ACCEPTED**, 118 focused tests passed and 1 skipped, plus two passing synthetic checks). Round base `993e328839785f8f1d8ce9501db89b5787f8993f`, queue `1946df558aa57596a3987804c2351657c51d39bf`, incoming `coord/local` `0c054b5e76dbd3365c490206023f9d362da42d4e`. The delivery branch `local-round-20261203-metamaze-stop-25bb569d` adds only this report. [Queue][queue] · [Release preparation](20261202-04-t1-release-without-node8.md)
- **MetaMaze sealed and awaiting author disposition.** Compute `20261202-01` / `20261201-08`, run `c3_t1_labels_20261128_addendum_2`, TASL-2 `campaigns-wave1/attempt-1`, runner PID `1740382`, launch base `4ee43037c06efc7398bf4b698489c0648ae3eb0d`. Compute reports `engine_rc 0`, `stop_class: timing`, and one `run_median_over_basis` check. The sealed attempt verified (3/3 manifest entries), the node receipt contains one attempt, and the proposer is sealed. Independent review **PASS WITH MINORS**. The protocol STOP leaves MetaMaze without audits or a label table. [Compute STOP and review][compute]
- **ETTh1 running on Compute.** For `compute/20261202-01`, journal key and TASL-2 tmux `g5-add3-gc7rc-etth1-c1-20261203`, `campaigns-wave1/attempt-1`, wrapper PID `1794939`, runner and lease holder PID `1795044`, CPUs `16–31`, launch base `e9441f03128bf6ed7291b854e70773f4c1dd5fba`. At `04:32:06Z`, Compute recorded 21 and 2 ledger rows in the first two instances, all four leases held, and the job still active. The TASL-7 proposer is `g5-add3-gc7rc-etth1-server-20261203` with `llama-server` PID `3697491`. Compute matched the journal to the live jobs and found zero duplicate submitted keys. Its ETP snapshot contained zero Paper B jobs. Forest Cover follows the ETTh1 node seal. [Compute job record][compute] · [Switch order][switch]
- **Exact T1 release blocked.** Seven main nodes and Titanic have published receipts. The reviewed 11-candidate draft includes MetaMaze and needs a fresh exact-package review if the roster changes. Next prerequisites are the author’s MetaMaze disposition, the remaining addenda and applicable run-receipt bindings, accepted P11 C15 assembly and release coverage, and the frozen tail amendment. Then Local obtains tier-E review of the exact package before author signature, coordinator publication and Compute release. A3 and P.4 phase 2 wait for the T1 train/dev receipt. D.3b waits for arms freeze and its same-job smoke. D.3c waits for stage prerequisites and HPO-REF for its signed launcher. [Release checklist][release]
- **E2 a03 Local work is complete.** `local/20261202-07`, branch `local-20261202-07-e2-a03-exact-note` at `9f35c71615e15ad6066f340fdb98faac9b137a42`, is merged with independent tier-E **ACCEPTED** binding, 29 focused tests passed, 9 skipped and matching full-suite failure/error IDs. Attempt `20261201T1430Z-a03` still waits for the author’s signature and coordinator launch card. Compute recorded no production job ID. [Delivery](20261203-01-e2-a03-binding-complete.md) · [Author item][author]

**Author decision to route.** Recommend preserving the timing STOP and excluding MetaMaze from this release by an author row under R1-STEP-ORDER (2)(b). The sealed campaign triggered the signed timing rule before audits. This option adds zero run cost and requires exact review of the revised release roster, C15 paths and tail-law bindings. Keeping MetaMaze as a release candidate would hold the release while a revised timing basis is justified, independently reviewed and separately authorized for a fresh attempt. Compute recorded 0.8457 worker GPU-hours for the sealed attempt, plus a separately metered 1.4736-hour proposer span. Proposed reply for the exclusion option: `MetaMaze 按计时 STOP 排除出本次 T1 发布，保留封存记录`.

**Houseprice complete.** `local/20261126-01` and the driver follow-up are published at `47df6f55` and `28d2d8ec`. The existing `for: compute` handoff has the exact rerun command and signed acceptance criteria. The follow-up full suite added three passes with identical 123 failure and error IDs. Compute job `tasl2-cpuset-mlgym_houseprice-20261128` passed the signed three-attempt check and the independent re-check is **ACCEPTED**. [Rerun handoff](20261127-27-houseprice-two-attempts.md) · [Acceptance review][houseprice]

| Artifact | SHA-256 |
| --- | --- |
| Published signed MetaMaze note | `093780b66438e44c8aa73883fb6c93779b65d01f599e84e55fc207d9a5497824` |
| MetaMaze signed spec | `4112e44995dedf1136d1c926c57c9d9bd052a07be339cd0d93a134e070d0f85d` |
| MetaMaze attempt seal receipt | `57eebb7185f1179d6b038401453545a3659be53da781e8a5d1c3fce9b9e0ebe2` |
| MetaMaze node STOP seal receipt | `97c26b1eb3310720a31eef4e13fb72d91733ecfa66c49420053a9bfb94fde7a6` |
| Published signed ETTh1 note | `903eb07a42affdd6f660847388ef3b318da3b50e62d0aed4a4ce8cfe05e1093b` |
| ETTh1 signed spec | `6c3323cae31c1f4e9433412143538dc3045323364f7b29b8d77c003464592758` |
| ETTh1 live proposer record | `2f83b2c00d70ed66008912fbee869294e06231d0cb3229498714d5b55ac8fd1d` |
| Published unsigned T1 tail amendment | `f79f52856092f9d5a0ba97fbce826096366b636eea9e34f999ea3f405dc81545` |
| Published unsigned a03 note | `291501f904ca614bcdebbe2d376eaad718f4e5df9b31c08bec5874b359c889be` |

**Decided alone.** Fetched via isolated Git metadata after the shared `FETCH_HEAD` refused writes. Left the 16 existing paths outside `.local-round` in place after verifying that all match published binding `1afa7d62ffd98709a100de6e725d123cbc272a73`. Cross-checked publication ancestry, published note and amendment digests, and report whitespace. Remote job status comes from Compute’s published metadata. No Local evidence or code changed, no job was submitted, and no new suite or unit review was due.

**Next round.** Refresh the queue and `AUTHOR.md` for the MetaMaze decision and a03 signature or launch card. For ETTh1, check the existing job ID and exit metadata, attempt seal and wave-1 audit checks. Check the subsequent ETTh1 and Forest Cover receipts and the C15 records before rendering the release package.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/1946df558aa57596a3987804c2351657c51d39bf/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/1946df558aa57596a3987804c2351657c51d39bf/AUTHOR.md
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/1946df558aa57596a3987804c2351657c51d39bf/tasks/compute/20261202-01-g5-switch-order.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/25bb569d3146848467de6f59f851700889039199/reports/20261203-06-round.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
