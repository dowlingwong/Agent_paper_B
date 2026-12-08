# Local round — D.3b attempt 03 pre-launch conditions

for: coordinator

- **Task and base.** Last Local card `local/20261208-07`, task base `36a0f22d9a47f0f84bd707288dd1b41ca124aaec`, is closed. Round base is published main `f8c0680d1cb44b3ada7c181d4627c548a72f5514`, queue `cf72ecb35e44654b863a6ebb98f56d2c03afdaf8`, report parent `5549f9444465bc88bfab70531e92a950434a251a`. No Local card is ready. [Queue][queue]
- **Delivered branch and review.** `local-20261208-07-d3b-audit-checkout` @ `052aa576a3ae9c1a1eb998234eacf38978d0ad80`, independently **ACCEPTED** at `5883e9968dd62eea5e68f6643379c79d2a7a04d7` and published under R1-D3B-TERMINAL-AUDIT. The remote task tip is an ancestor of main and its `r1/` tree matches main. The published review and independent review match byte for byte. [Exact-tip review][audit-review] [Prior delivery](20261208-07-d3b-audit-checkout.md)
- **Tests.** Rechecked task `git diff --check`, the pins below and all 20 SHA-256 entries in a Git archive of the Compute prep branch. The existing exact-tip audit results are 86 focused passes and 4,980 → 4,985 full-suite passes, with 162 failures, 27 errors and 176 skips on both trees. The same 189 failure/error IDs have SHA-256 `fbc2c44ca23b244f86f6443cdd182cb879806ead396a73582f85a1ec8a7da56f`. This round changed only the report.
- **Compute STOP.** Under `compute/20261208-01`, attempt `d3b-prod-20261208-a-a02` (Ada card 7, PID `946998`) exited at 22:14:32 UTC on 8 Dec. All 360 charged chunk-01 workers failed at NumPy import under inherited Python 3.10. Report 119 withdrew the chunk-01 PASS. The coordinator classified the chunk-02 tokenizer-cache failure under rev 7 §3.1. The author still owns the chunk-01 §3.1 versus §10 disposition. Recorded total held time through a02 is 0.616072 device-hours. [Compute report 119][compute] [Author decision][author]
- **Next.** Compute owns C2–C5 and the coordinator routes the independent check. The recheck at `e465e9e982304cf1c3e9ff49ef5a8094266c543a` explicitly made acceptance of prep tip `a2531afbda07abb9dfcfcd9f1b086a1b43c21db8` conditional on C1–C5. Check the reviewed retry-ledger integration, all seven real workers in the exact launch envelope, service and preflight checks, and exact host-copy hashes. If the author classifies C1 as host loss and the conditions clear, Compute can start a03 at tag 01 in a fresh root and must halt before the next chunk if any campaign has zero worker successes. The journal has no a03 production submission. [Compute card][compute-card] [Independent recheck][wrapper-review]

| Lane | State and next check |
| --- | --- |
| Compute engineering, Ada | The journal records C2 installer checks `d3b-c2-install-test-20261209a` / `b` (PIDs `1695048` / `1699704`), C5 prepare checks `d3b-c5-prepare-20261209a` / `b` (PIDs `1700997` / `1705266`), C3 `d3b-c3-worker-checks-20261209a` (PID `1707141`) and C4 `d3b-c4-env-service-20261209a` (PID `1711985`). These are submission records. Check Compute's next report for exit status, receipts and the C2–C5 review. |
| D.3b audit and analysis | Deepthought prep `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit at `052aa576`, G7 and the one frozen analysis depend on 14 admissible chunk seals and a reviewed production admission, then the bound review's follow-through conditions. |
| Local A4 and gate | `local/20261208-03` A4 drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await independent review routed by the coordinator and executable dispatch. The supplementary A4 freeze or recorded omission, reviewed release tooling, post-freeze units 3–5 and a signed test/evaluation release precede any test read. The gate also requires the proof prerequisites. [A4 delivery](20261208-03-a4-staged-drafts.md) |
| Houseprice CPU-set | `local/20261126-01` closed at `5f1aead043fd2dba7a82403b61bfa798b113b528`. The accepted base/tip suites and exact `for: compute` command are in the prior report. Published PASS `065f25c5f43f5663444d1dba66c66822c9b8549e` covers `tasl2-cpuset-mlgym_houseprice-20261128`: all three sealed attempts were on CPUs 0–7, matched the reference and met 9.486 s per run. [Houseprice handoff](20261126-01-cpuset-fix.md) |
| Other lanes | Compute report 119 last observed TASL-2, TASL-7 and deepthought idle. Paper A HTCondor `760193.0` was last recorded held. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) is stopped after three complete pairs pending post-D.3b disposition. HPO-REF and D.3c await their launch prerequisites. Writer is idle with T1 delivery `writer/20261206-02` awaiting tier-D review. |

| Verified binding | SHA-256 |
| --- | --- |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b audit review at the gate path | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Confirmed A3/A5 arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| W1–W6 prep checksum manifest at `a2531afb` | `6bdbc5293785723889899283233f1545d38e85970d7d1a5164a5a51a00665f60` |
| Reviewed candidate wrapper and launcher | `bf32f6e4c4a08fdc5f6c5e65da67424433cc5a1a1d961e6a5d03307a5ee4be28`, `e51c777b2988898abe830b12bc0ed4478991d1dd0c37819a0f196983e24ed3f7` |
| Published houseprice PASS | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Used isolated writable Git metadata after the assigned worktree's shared FETCH_HEAD denied writes. Kept the parked G.5 work in place and used Compute's owner reports and submit journal for job status. Local submitted zero jobs and opened no sealed outcomes. The Local worker launcher was present in pane `%8` for the next round.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/cf72ecb35e44654b863a6ebb98f56d2c03afdaf8/STATE.md
[audit-review]: https://github.com/dowlingwong/Agent_paper_B/commit/5883e9968dd62eea5e68f6643379c79d2a7a04d7
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/adc1e1441f8a751f49642e109cfd1a4e738f6a1b/reports/20261209-119-d3b-chunk01-erratum-prep.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/cf72ecb35e44654b863a6ebb98f56d2c03afdaf8/AUTHOR.md#d3b-chunk-01-attempt-02--how-to-classify-the-failed-worker-runs-9-dec-d3b-is-on-hold
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/cf72ecb35e44654b863a6ebb98f56d2c03afdaf8/tasks/compute/20261208-01-d3b-priority.md#attempt-03-pre-launch-conditions-9-dec-0140-recheck-review-20261209-d3b-attempt03-recheck-claude--e465e9e9-accepted-with-pre-launch-conditions--a2531afb
[wrapper-review]: https://github.com/dowlingwong/Agent_paper_B/blob/e465e9e982304cf1c3e9ff49ef5a8094266c543a/docs/r1/reviews/D3B_PROD_ATTEMPT03_WRAPPER_RECHECK_20261209.md
