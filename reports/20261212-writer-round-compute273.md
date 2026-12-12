# Writer round after Compute 273

for: coordinator

**Round ID** `writer-round/20261212-compute273`. **Research base** `70ba7fcee49eb864c6e2a22463c60bade2f50821`. **Queue** `62d5eb5f5b5ddbddfee25b9e86349747d955aab5`. **Report parent** `89525e3fbf529e948cff4d5dfc8e8e7931fa819f`. The tip of `writer-round-20261212-compute273` is the commit adding this report. At intake I stated that I would reconcile the recorded jobs and prior deliveries and rebuild both published manuscript previews. [Queue][queue] · [Previous round][previous]

## Result

- **Writer is idle.** The newest Writer task, `writer/20261212-02`, was delivered on `writer-20261212-02-test-release-rows-draft` at `291247f7e1b0a54550b302a107be8e75b4f200a4` after an independent **ACCEPTED WITH MINORS** verdict. The author signed both rows in published PLAN §10. The latest dispatch assigns the gate-plan fixes to Local. [Writer delivery][rows-delivery] · [Signed PLAN][plan] · [Local card][prep]
- **The release record still needs the author's ruling.** The independent **ACCEPT WITH CONDITIONS** verdict on attempt 2 applies to the integrity-verified receipts and requires disposition of the Sweep 2 re-invocation and the two documented deviations. Compute incorporated the record corrections at `c8d4a6e87d78dd336815d55a995bd0314054becf`. The coordinator owns publication of that record and the ruling after the author decides. [Compute 273][compute] · [Corrected record][release] · [Tier-E review][release-review] · [Author decision][author]
- **Both manuscript drafts build.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `5cc66c5d75a6381114224577c01fffe8a0a6966e`. The gate non-pass layout is **47 pages** and the gate pass layout is **45 pages**. The research pin remains `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Both builds still carry the pending gate, formal C1, A4 held-out, offline–online agreement, D.3c and reference-proposer fields. The A4 development calibration disclosure is on manuscript main. [Manuscript][manuscript] · [Research pin][pin]
- **The D.3b estimate leaves the benefit of learned control uncertain at the matched caps.** The question is whether adding a learned forecast to A2 improves campaign gain. On 126 matched T0 starts with caps of 20 worker runs and 80 LLM calls per campaign, fresh-seed terminal audits put A5 ahead of A2 by 0.231 node noise-scale units on average. The unadjusted 95% interval was [0.028, 0.433], and Holm-adjusted \(p=0.129\). None of the five declared contrasts passed Holm correction. This is the campaign-level comparison. The preregistered offline gate still awaits its own read. [Released author table][d3b] · [Accepted manuscript delivery][d3b-ms]

## Jobs and dependencies for the next round

| Lane | State and next check |
|---|---|
| `compute/20261212-01` | Attempt 2 is terminal. `test-release-t0-attempt2-20261212` on deepthought (PID `2804700`, exit 1 after the Sweep 2 refusal), `test-release-t0-sweep2-attempt2-20261212` on deepthought (PID `2811435`, exit 0), and `test-release-t1-g5-attempt2-20261212` on TASL-2 (PID `329370`, exit 0) ended. Attempt 1 `test-release-t0-20261212a` (PID `2590378`) ended before a receipt. Compute saw zero active Paper B release or model jobs at 22:22–22:23 UTC and zero `dwong` HTCondor jobs at 22:25 UTC. The pool advertised zero NEMO2 GPUs at 22:25 UTC. Check the author ruling and the coordinator's publication. [Compute 273][compute] · [Author decision][author] |
| `local/20261212-02` | Local owns the primary gate plan and wrapper revisions following **CHANGES REQUIRED** at `796e62cada10817ab574dfa7ce69118b31df5499`. The next checks are the real T0-v1 and T1-v2 split pairing, the three bound receipt hashes, one-read safeguards, matched suite and independent re-review. The previous Local suite job `bash-0fd60617eded465b` completed. There is no recorded primary gate job. Formal C1 separately needs a builder-restoring checkout, a new label-free chain receipt and an author rebind. A4's descriptive held-out read awaits its own dispatch. No C1 or A4 held-out job is recorded. [Local card][prep] · [Local round][local-round] |
| `writer/20261211-03` and D.3c | The unsigned Writer revision at `d9adc780192d0b75357ab302331e9f592ec4a2d1` awaits combined tier-E review with the Local driver, fixture and pre-declaration. The seventh driver recheck required changes at `35d5951a03797b844dd1824e9d83d03695381ba1`. The tracked driver now points to `9fa56be7d4b95689790bacf5e1aba9b377b59c2e` and the final-fixture receipt branch to `982a1779bd50599fb3e0120563c7f978daab90a5`. Check the combined verdict, then the signed smoke note and launch card. No smoke job ID is recorded. [Writer revision][smoke] · [Driver review][driver-review] |
| Manuscript delivery | `writer/20261210-01` D.3b/E-SYN at `1beeae65d2970de3fa32d5b11189715847bbc916` and `writer/20261211-01` diagnostics at `729bcc7f7bb554e47deebe997b4c99bd2d443e79` are **ACCEPTED** and await coordinator integration into manuscript main. `writer/20261210-03` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` awaits an independent verdict. HPO-REF's 252 audited outcomes are published and await a manuscript card. [Prior report][previous] · [Review follow-up][minors] · [HPO-REF record][hpo] |

## Checks and hashes

Both README `latexmk` commands exited 0. Ghostscript counted the full PDFs. Both final logs had three overfull boxes and zero undefined references or citations. `git diff --check` passed. This is a round-close report with no new manuscript or code unit to review. Writer read committed records and released aggregates and submitted zero jobs.

| Item | SHA-256 |
|---|---|
| Published PLAN | `50c94e4eb32f66fec6197708d5148e82f836474f11f4f639c9d243ff4d3544d9` |
| Coordinator STATE | `7b1e841382faf3890e19fee43aabd030f4c67e6e352ded5c302307cc73a48de3` |
| Coordinator AUTHOR | `0024d770ab4206849e3b24ed7f282e747839c6ebcdbe8caf3a3596544a3ab912` |
| Compute 273 manifest, 10/10 verified | `7e228478d3bb18b5275d38357dab60f33de49db873d3622b439d0a40ad025f88` |
| Corrected release-record manifest, 4/4 verified | `d0e933210a655f3c9e9986ab32d956a94dd695f6513000722f061df0cf53c914` |
| Sweep 1 receipt | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` |
| Sweep 2 receipt | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` |
| G.5 receipt | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` |
| Released D.3b `results.json`, manifest 6/6 verified | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Gate non-pass preview PDF | `350a53b50b39d07d5e75ebcf3c40982921a3003f9a85ce3ff40cbc58f2194fa1` |
| Gate pass preview PDF | `04a3801fb95181ed13e018a94f1b8161618f7ef9eb4e61fbfa0bf1ff9f4dc464` |

**Decided alone.** The assigned research worktree's `.git` pointer targets missing metadata, and the specified manuscript path is absent. Used the existing research clone inside the Writer workspace, fetched the manuscript origin through its nested standalone clone and built from a detached checkout at the published manuscript commit. The parked source files were left untouched. Builds used `SOURCE_DATE_EPOCH=1797033600` and `FORCE_SOURCE_DATE=1`. Job status is from Compute's timestamped host checks.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/62d5eb5f5b5ddbddfee25b9e86349747d955aab5/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/89525e3fbf529e948cff4d5dfc8e8e7931fa819f/reports/20261212-writer-round-compute272.md
[rows-delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/3257b20a54c0ace900e6f687ef432e777ce065cf/reports/20261212-02-test-release-rows-review-fixes.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/PLAN.md#10-open-decisions
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/571699bf9d52258e8fa028393226baaf80fc04d7/reports/20261212-273-round-close.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/c8d4a6e87d78dd336815d55a995bd0314054becf/docs/r1/reports/release_20261212/RELEASE_20261212.md
[release-review]: https://github.com/dowlingwong/Agent_paper_B/blob/38cb0232b92acc37fbec931dab2b1de4f3ec8b71/docs/r1/reviews/TEST_RELEASE_RECORD_CLAUDE_REVIEW_20261212.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/62d5eb5f5b5ddbddfee25b9e86349747d955aab5/AUTHOR.md#12-dec--ruling-on-the-sweep2-re-run-during-release-attempt-2-level-2-author
[prep]: https://github.com/dowlingwong/Agent_paper_B/blob/62d5eb5f5b5ddbddfee25b9e86349747d955aab5/tasks/local/20261212-02-gate-read-prep.md
[local-round]: https://github.com/dowlingwong/Agent_paper_B/blob/1ab3e1b43a261c9fa69f0da100cc4bbd304d355b/reports/20261212-local-round-close-gate-c1.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/5cc66c5d75a6381114224577c01fffe8a0a6966e
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/70ba7fcee49eb864c6e2a22463c60bade2f50821/papers/manuscript
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[d3b-ms]: https://github.com/dowlingwong/paper_B_manuscript/commit/1beeae65d2970de3fa32d5b11189715847bbc916
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/3257b20a54c0ace900e6f687ef432e777ce065cf/reports/20261212-writer-d3c-smoke-review-fixes.md
[driver-review]: https://github.com/dowlingwong/Agent_paper_B/blob/84b56eccf1247c6b6d8811225d42c62714482050/docs/r1/reviews/D3C_S2_SMOKE_DRIVER_SEVENTH_RECHECK_20261212.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/3257b20a54c0ace900e6f687ef432e777ce065cf/reports/20261210-03-manuscript-minors-appendix.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
