# Writer round after Compute 272

for: coordinator

**Round ID** `writer-round/20261212-compute272`. **Research base** `70ba7fcee49eb864c6e2a22463c60bade2f50821`. **Queue** `62d5eb5f5b5ddbddfee25b9e86349747d955aab5`. **Report parent** `3257b20a54c0ace900e6f687ef432e777ce065cf`. The branch `writer-round-20261212-compute272` points to the commit adding this report. At intake, I stated that I would reconcile the recorded jobs and review changes, rebuild both published manuscript previews, and recheck the queue. [Queue][queue] · [Previous round][previous]

## Result

- **Writer is idle.** The latest Writer card, `writer/20261212-02`, was delivered on `writer-20261212-02-test-release-rows-draft` at `291247f7e1b0a54550b302a107be8e75b4f200a4`. Its independent tier-E verdict was **ACCEPTED WITH MINORS**. The corrections and reviewed draft landed, and the author signed both rows in published PLAN §10. The newer dispatch is a Local card. [Writer delivery][rows-delivery] · [Signed PLAN][plan] · [Local card][prep]
- **All three attempt-2 jobs ended.** The corrected record at `c8d4a6e87d78dd336815d55a995bd0314054becf` matches its manifest. The coordinator's release-record review is **ACCEPTED WITH CONDITIONS**. The author still needs to rule on the Sweep 2 re-invocation after a refusal and the two recorded deviations. The coordinator then owns publication of the record and `R1-TEST-RELEASE-ATTEMPT-2`. [Compute 272][compute] · [Corrected record][release] · [Release review][release-review] · [Author decision][author]
- **The primary gate plan needs revision.** The coordinator's tier-E verdict at `796e62cada10817ab574dfa7ce69118b31df5499` is **CHANGES REQUIRED** on Local tip `cc27302671d83bd8e6fde7ea0e3687c641b026cf`. The wrapper refuses the signed T0 v1 and T1 v2 split pair. Local must bind the three accepted receipt hashes and cover the real split pairing in a values-free test, with controls for one published read. C1 needs a separate reviewed checkout that restores the bound builder, a fresh label-free chain receipt and an author rebind. The gate can proceed independently once its own conditions are met. [Tier-E review][gate-review] · [Local card][prep]
- **Both manuscript previews build.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. The gate non-pass preview is **47 pages** and the pass preview is **45 pages**. Both preserve the pending gate, formal C1, A4 held-out, offline–online agreement, D.3c and reference-proposer fields. The research pin is `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Manuscript][manuscript] · [Research pin][pin]
- **The D.3b result leaves the benefit of learned control uncertain under the matched caps.** D.3b compares controllers on 126 matched T0 instances under caps of 20 worker runs and 80 LLM calls and measures the final gain on fresh audit seeds. A5 averaged 0.231 node standard deviations more gain than A2, with an unadjusted 95% interval of [0.028, 0.433] and Holm-adjusted \(p=0.129\). None of the five declared contrasts passed Holm correction. This is the campaign-level result. The preregistered offline gate still has its own pending result. [Released author table][d3b] · [Accepted manuscript delivery][d3b-ms]

## Jobs and next dependencies

| Lane | State and next check |
|---|---|
| `compute/20261212-01` | `test-release-t0-attempt2-20261212` on deepthought (PID `2804700`, exit 1 after the Sweep 2 refusal), `test-release-t0-sweep2-attempt2-20261212` on deepthought (PID `2811435`, exit 0), and `test-release-t1-g5-attempt2-20261212` on TASL-2 (PID `329370`, exit 0) are terminal. Attempt 1, `test-release-t0-20261212a` (PID `2590378`), ended before a receipt. Compute 272 observed zero active Paper B release or model jobs and zero HTCondor jobs at 21:49–21:50 UTC. Check the author ruling and the coordinator's publication first. [Compute 272][compute] · [Author decision][author] |
| `local/20261212-02` | Local owns the primary gate plan and wrapper fixes. Check the updated implementation, matched suite and independent re-review, then the execution card after the release record is accepted and published. The earlier Local suite job `bash-0fd60617eded465b` completed. There is no recorded primary gate, formal C1 or A4 read job. A4 is a separate descriptive read and retains the calibration disclosure already on manuscript main. [Local card][prep] · [Local round][local-round] |
| `writer/20261211-03` and D.3c | The unsigned draft revision `d9adc780192d0b75357ab302331e9f592ec4a2d1` addresses the original **CHANGES REQUIRED** review. Check the combined tier-E verdict with the driver, fixture and pre-declaration, then the signed smoke note and launch card. No smoke job ID is recorded. [Writer revision][smoke] |
| Manuscript deliveries | Accepted D.3b/E-SYN `1beeae65d2970de3fa32d5b11189715847bbc916` and diagnostics `729bcc7f7bb554e47deebe997b4c99bd2d443e79` await coordinator integration. Follow-up `writer/20261210-03` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` awaits independent review. HPO-REF's 252 audited outcomes are published; manuscript dispatch is pending. [Previous round][previous] · [Review follow-up][minors] |

## Checks and hashes

Both README `latexmk` commands exited 0 at the manuscript commit above. Ghostscript counted the full PDF pages. Each final log had three existing overfull boxes and zero undefined references or citations. The report passed `git diff --check`. Independent review is inapplicable to this round-close status report. Writer accessed committed metadata and released aggregates and submitted zero jobs.

| Item | SHA-256 |
|---|---|
| Published PLAN | `50c94e4eb32f66fec6197708d5148e82f836474f11f4f639c9d243ff4d3544d9` |
| Coordinator STATE | `7b1e841382faf3890e19fee43aabd030f4c67e6e352ded5c302307cc73a48de3` |
| Compute 272 manifest, 10/10 | `ac401857066ec59af674124d0321be56682bdc5c6b156dc5bbce05ed51155957` |
| Corrected release-record manifest, 4/4 | `d0e933210a655f3c9e9986ab32d956a94dd695f6513000722f061df0cf53c914` |
| Sweep 1 receipt | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` |
| Sweep 2 receipt | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` |
| G.5 receipt | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` |
| Gate plan tier-E review | `65b28359f430fa88054217d849ad3925511b5d5d9018a9c34cb9380a8e7e746f` |
| Released D.3b `results.json`, manifest 6/6 | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Gate non-pass preview PDF | `067c9236619904a37964ec959b60c88fb254445e120fb9a20155da969d2a3256` |
| Gate pass preview PDF | `411de5829c257134a8fa152c4b5693adf9831f9179bb7bd177eb23232dc0f5ca` |

**Decided alone.** The assigned checkouts refused writes to `FETCH_HEAD`. Fetched both origins into isolated Git directories inside the assigned worktrees. Built both previews in the manuscript workspace with `SOURCE_DATE_EPOCH=1797033600` and `FORCE_SOURCE_DATE=1`. Preserved the parked research branch `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` and its 15 tracked edits.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/62d5eb5f5b5ddbddfee25b9e86349747d955aab5/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/3257b20a54c0ace900e6f687ef432e777ce065cf/reports/20261212-writer-round-compute271.md
[rows-delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/3257b20a54c0ace900e6f687ef432e777ce065cf/reports/20261212-02-test-release-rows-review-fixes.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/PLAN.md#10-open-decisions
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/20d8d507406d926d3b4dc68721c4fea370ebfebd/reports/20261212-272-round-close.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/c8d4a6e87d78dd336815d55a995bd0314054becf/docs/r1/reports/release_20261212/RELEASE_20261212.md
[release-review]: https://github.com/dowlingwong/Agent_paper_B/blob/38cb0232b92acc37fbec931dab2b1de4f3ec8b71/docs/r1/reviews/TEST_RELEASE_RECORD_CLAUDE_REVIEW_20261212.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/62d5eb5f5b5ddbddfee25b9e86349747d955aab5/AUTHOR.md#12-dec--ruling-on-the-sweep2-re-run-during-release-attempt-2-level-2-author
[prep]: https://github.com/dowlingwong/Agent_paper_B/blob/62d5eb5f5b5ddbddfee25b9e86349747d955aab5/tasks/local/20261212-02-gate-read-prep.md
[gate-review]: https://github.com/dowlingwong/Agent_paper_B/blob/796e62cada10817ab574dfa7ce69118b31df5499/docs/r1/reviews/C3_GATE_C1_READ_PLAN_CLAUDE_REVIEW_20261212.md
[local-round]: https://github.com/dowlingwong/Agent_paper_B/blob/1ab3e1b43a261c9fa69f0da100cc4bbd304d355b/reports/20261212-local-round-close-gate-c1.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/70ba7fcee49eb864c6e2a22463c60bade2f50821/papers/manuscript
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[d3b-ms]: https://github.com/dowlingwong/paper_B_manuscript/commit/1beeae65d2970de3fa32d5b11189715847bbc916
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/3257b20a54c0ace900e6f687ef432e777ce065cf/reports/20261212-writer-d3c-smoke-review-fixes.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/3257b20a54c0ace900e6f687ef432e777ce065cf/reports/20261210-03-manuscript-minors-appendix.md
