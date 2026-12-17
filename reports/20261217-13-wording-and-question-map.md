# writer/20261217-13 · What the three comparisons establish

for: coordinator

1. [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/89c6cae7ec35b437bc1ca2ea6c6e89918aef9bdc) · `writer-20261217-13-wording-and-question-map` · verified `89c6cae7ec35b437bc1ca2ea6c6e89918aef9bdc` from `0672b35e94c20394d887eddf9ca08c60d779f60a`.
2. Applied the four approved replacements. Condensed the surrounding abstract and removed two redundant introduction sentences. Headline, §4A, figures, outcome switches and open fields unchanged.
3. Recomputed the pooled replay from released aggregates. The earlier model would use 21 fewer runs in 181 logged edits. The interval for utility includes zero.
4. Writer checks PASS. All anonymous layouts retain eight body pages. The question map and five suggested repairs appear only here.
5. Next, Coordinator decides technical acceptance, publication and any follow-up edits. No new Science request. §4A design ACCEPT only, pilot v4 REVISE, no released result.

## Replay check

[Released JSON](https://github.com/dowlingwong/Agent_paper_B/blob/64cbf9c989e0921486aa7584237c2a365b1794ba/docs/r1/reports/kev_decision_value_20261207/kev-decision-value.json) and companion report are **Replay** and **Summary** below. For earlier frozen Kev-4B minus the task training mean, the five direction counts sum to 181 (134 + 22 + 22 + 2 + 1), also 181 by task over 21 starts. Only the execution changes count toward runs, −22 + 1 = −21. Summing net utility over directions and dividing by 181 gives −0.03362014. The released pooled paired start-bootstrap 95% limits round to −0.1035 and +0.0084. This verifies the reported −0.0336 per edit without using the equal-task estimate or replaying raw records.

## Three questions

Each source key below identifies a file and its SHA-256 in the ledger. **Open** means no released evidence for the stated extension. A protocol supplies a comparison, never a result.

| Question and location | Claim today and evidence | What remains open and what would answer it |
|---|---|---|
| 1 · When does a contextual bandit suffice? When does trajectory RL help? §§2–3, Theorem 3.2, Apps. B and D | At a fixed price with both actions feasible, no feedback and no extra information from earlier outcomes, maximizing immediate value solves the additive problem (**Theory**, **Proof**). In one exact example a useful early signal gives planning 9/16 versus 3/8, a late one gives both 3/8 (**Control**). | **Open** under coupled budgets and real feedback. DACBench C would vary horizon with the same immediate information on LeadingOnes and OneMax, then test reversals in modified ToySGD. A claim for RL itself still needs fresh paired campaigns against both budget-aware one-step and strong non-RL sequential policies (**C**). |
| 2 · Does prediction carry through to decisions and trajectories? §§4–7, Figs. 3–4, Apps. A.9–11 | Selection skill +0.147 on 371 edits (**Train**). In a separate post hoc subset of 940 development rows Kev-Pred reduced RPS versus history by 0.00473 [0.00323, 0.00619]. Kev-Decision earned −0.0590 versus skipping at price 0.1, with unresolved improvement over history. M1 changes were mixed (**L1**, limited). Earlier replay above. Registered gate non-pass, A3 untested (**Gate**). Across 126 starts Kev minus task index was +0.231 [+0.028, +0.433] unadjusted, Holm p = 0.129. No rejections in either family, 0/8 and 0/5 (**Rules**, **Learned**). DACBench B LeadingOnes is complete. At the oracle mean price, revealing radius reduced squared error by 0.003133 and added 0.016538 per offer across 94 unequal-gain states. Uncertainty covers 32 refits only. Some other price/configuration comparisons were negative (**LO**, **Prices**, **Verdict**). | **Open** for the same predictor across all three outcomes. §4A pilot sizes the test from variance only. Its starts stay out. Freeze the exposure map before confirmation, counting exact, same-edit/different-configuration and unseen opportunities including skips by arm and task. These groups are descriptive after paths diverge. Confirmation would estimate deployment F−X on new starts of seven familiar tasks by equal-weight paired terminal audits. **Open even then** for edit alignment, novelty beyond lookup, unseen tasks and a causal chain. Donor support failed. Separate prospective controls are needed (**Design**, **Pilot**, **L1**). |
| 3 · Can Kev identify decisions that warrant lookahead before acting? §7 closing question, §3 timing example | The paper asks whether keeping or discarding leads to the better continuation. Timing can matter in the constructed example (**Control**). **No released evidence** that Kev can identify such steps. | **Open** for both prediction and deployment. Use C’s paired branches to measure signed gain of a feasible intervention over the immediate rule under one continuation. Test predictions made before branching on held-out forks, including planned SGD-DL checks. Compare a frozen trigger against simple and random timing at matched cost on fresh campaigns (**C**). B’s exposure counts and one-offer test supply no continuation labels. |

## Five objections after reading the eight pages

1. **The main question spans different comparisons.** §1, “We ask whether lower forecast error, better decisions and higher terminal gain occur together.” The strongest offline comparison and the live comparison change model, reference and sample. **Text.** In Fig. 4 add a comparator column and identify the existing live row as A5 versus A2. Keep the F−X cells pending. The reader can then see which link is missing.
2. **The opening invites a practical tie.** Abstract, “These means establish neither superiority nor equivalence.” The two numbers still lead the paper, but their pairing and the post hoc choice are invisible there. **Text.** Label the comparison post hoc at first mention and point to Fig. 3 for the declared families. Do not infer a paired interval from the marginal means.
3. **A new start can revisit a labelled edit.** §5, “The primary held-out comparison excludes repeated task, incumbent and candidate triples seen in fitting or selection.” A reader could carry that exclusion into the grouped development and live studies. **Released-data analysis.** Put the gate rule beside the existing L1 counts, 1,201 exact matches among 2,141 and 405 same-edit matches among the remaining 940. Show the post hoc 535 sensitivity beside them. Reserve live counts for the frozen exposure map.
4. **The theorem has a different budget model.** §3, “These channels violate the assumptions behind the reduction.” Which condition fails from the cap alone? **Text.** Separate loss of action feasibility under a shared run cap from proposal feedback and information carried by past outcomes. The first can arise even with exogenous proposals. This explains why the empirical comparator matters.
5. **The decision to pay for Kev needs another comparator.** §7, “To justify paying for a predictor, we would want an audited gain over the tuned task margin on fresh starts, together with the cost of obtaining that gain.” X is a history predictor, whereas LADDER has no forecast service. **New run if this claim is pursued.** Include a prespecified paired LADDER comparison with the same caps and cost accounting only if covered by the confirmation decision. Otherwise leave the purchase question open. Engineering work on a third arm supplies no approval.

## Evidence and checks

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/207ecfff1d3babc7f812cc9830725e6f58d5d965/tasks/writer/20261217-13-wording-and-question-map.md) · coord/writer parent `46f5fc4fb8512065c88a5374656b2b9d9f7cf98e`. SHA-256 below. Research main `64cbf9c989e0921486aa7584237c2a365b1794ba` through C, Coordinator `5e12b2600d640e840bc03d1a2351306c1914df2d` for L1 through Pilot, manuscript base for Theory and Proof.

```text
Replay 73638fdf6ad93652ad3189e1c4af044d16c881ba77ffa6a41b780fa4ef5b261d docs/r1/reports/kev_decision_value_20261207/kev-decision-value.json
Summary 0bbb1ba06a561ee6e8558ca2e6c26e2dc18b6bf7fe1225ad39f0749f92f660c0 docs/r1/reports/kev_decision_value_20261207/REPORT.md
Control 8f74064a594e94f00e979ede73465c033357529648a593028dd25e3740918d4c paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md
Gate 0bb3d98ebaac83162ce554c631a6ed6c30c0e92be0c50f8ed8f65de88e5c4852 docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md
Rules e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3 docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
Learned 91d50b8c12187b29ef195d8e5567251ba4f3bf8e598ecf1a5511968028018989 docs/r1/reports/d3b_final_20261210/analysis.json
LO c2fbee6657096eb8c9da5a53e839fb0c6f20ad9037a3b1d933b7aa09f73f292e docs/r1/reports/dacbench_b_cpu_v1/scoring/RESULT.md
Prices 812f6ab19b4353b74faf9da761a0d7b503c2f19c581868cb5b97b974f39ce429 docs/r1/reports/dacbench_b_cpu_v1/scoring/TABLES.md
Train c79d759fe502333adfbe3bb02066b592d6f06d033bdea1a9ce9d6db37926d653 docs/r1/reports/p4_phase2_learning_readout_20261207/README.md
C bdd0002c7b50b402a2901fdf98e1f2c80df4bc055d80b4459ff76057f1ab59a6 canon/PAPER_C_PLAN.md
L1 aaa0c127dd94556372d0b8fdb43024d7aa44030790fee77bae6aacd798d8377a reports/20261217-l1-m1-reading/SCIENCE_RULING.md
Verdict 427e1886bd388f55ef08585172d84d32141d48fc855f84940b1a94ddf557585e reports/20261216-leadingones-b-scoring-stage-v8/SCIENCE_RESULT_VERDICT.md
Design 0acbfd8f2c4f7d3846d3a8adfb0e71794b81a45bfec8d6c979f00604da280bac reports/20261216-4a-design-ruling.md
Pilot 6b8867763082f696c32b397d8df3d24243100fca43af49b45219195e6b3569ed reports/20261217-4a-pilot-stage-v4/SCIENCE_RULING_V4.md
Theory dc20744c77f9a9a32399e394c3e2f25be284080573aa2d3e16b5ce434a8ddb38 sections/theory.tex
Proof 9819826c095dbe15cd58038653fd2acb1713d7ce9ad11fd9f7e086b01d248dc9 sections/appendix.tex
```

Science cases 20261217-b-l1-m1-development-reading-v1 (ACCEPT, limited), 20261216-b-leadingones-result-v1 (ACCEPT, supported only for the one-step check), 20261216-b-4a-matched-design-v1 and 20261217-b-4a-variance-pilot-v4. No inference from rehearsals.

README latexmk commands and STOP preview exited 0. Rendered pages and PyMuPDF checks passed for wording, pagination, anonymity, metadata, links and unresolved fields. No overfull boxes, undefined references, missing citations or diff whitespace errors. Underfull boxes remain. Prose only, no code suite. Counts below are body/total pages, then body/total TBD markers and PDF SHA-256.

- Observed non-pass 8/52, 0/195 · `467af07b108370dfe40379be0de1fa2353f2e8d77bfebbf783737f9673942731`
- Pass preview 8/51, 3/226 · `e28441c57d95b5f22f602a915cc750f0f7779c084e4bff3aaffa027b4ceeab93`
- STOP preview 8/47, 3/52 · `b1d212039630693a281d9a30b82b97f26e0cf345ebe6d40f187525a7057514d7`

## Jobs and release

Compute `454ea6363085291ad11af1e643d2a2008eaac4ae` last records `pbc-20261217-26-kev-copy-a3` active, `pbc-20261217-30-final-deploy-v5e` PID 2944427 done and `pbc-20261217-30-d2-verify-a1` PID 51437 blocked on state digests. Queue `207ecfff1d3babc7f812cc9830725e6f58d5d965` routes staging to local disk after deepthought2 NFS stalls. Exposure map awaits keys only. No Writer jobs, server actions or protected reads. Preserve pins, attempts, limits, closed gate/C1 and A5 file, digits and P2 D.3c STOPs.

- Shared 321/32 worktrees, 20/20 branches. Zero additions. Reviewers must check budget, prior owner release, clean detached status, approved SHA and --check-reuse in the owning repository. Preserve fresh evidence and report path, full SHA and dependencies on release. Never prune, delete branches or detach another worker.
- Writer -12 accepted and published. Released reporting use of `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-round-20261215-check.jtbl8CNf/fixture` at `46f5fc4fb8512065c88a5374656b2b9d9f7cf98e` with no dependency. Verified and reused this detached slot in its existing reporting repository. Hold at this report tip until acceptance.
- Retain `/Users/wongdowling/Documents/agent_paper_B/.claude-worktrees/paper_B_manuscript/.writer-20261217-13-build` at `89c6cae7ec35b437bc1ca2ea6c6e89918aef9bdc` with private index, objects, scripts and drafts at `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261217-13` for review.
- Inherited `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` in `/Users/wongdowling/Documents/agent_paper_B-workers/writer`. Hold for dirty claim sheet, manuscript and scratch reconciliation. No new temporary name.
