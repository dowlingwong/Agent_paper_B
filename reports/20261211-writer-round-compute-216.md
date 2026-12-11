# Writer round after Compute checkpoint 216

Latest Writer card `writer/20261211-01` is complete and independently accepted. The Writer queue is idle at `coord/coordinator` `e43a8ec96aa19e4d75e5448e21cff22f438e1cd9`. Research base `main` is `673d5ff6317fa18571ceb20ade4dfe83d49727b6`. This round adds a verification report on `writer-report-20261211-compute-216`, based on `coord/writer` `9a44500d20f62bdb99ee77a8f2720cbae9b09e6c`. [Queue][queue] · [PLAN §10][plan] · [Writer card][card]

- **Ready for coordinator integration.** D.3b/E-SYN and the diagnostics appendix have independent acceptance at the exact manuscript tips below. The diagnostics card leaves the optional P2 phrase “conditional on estimability” for integration. The minors and appendix follow-up is delivered and awaits an independent verdict. The two appendix branches merge cleanly in a scratch merge-tree check. [D.3b review][d3b-review] · [Diagnostics review][diagnostics-review] · [Minors delivery][minors]
- **Closed compute work.** Compute 216 reports no live Paper B host job at the 10:47 UTC check. A4 input build `a4-build-inputs-20261211f` completed and matched all 6,658 IDs. `a4-preflight-20261211g` closed on an operator error. `a4-preflight-20261211h` stopped before a model call when the runner passed a file operand to GNU `tr`. HPO-REF jobs `hpo-completion2-20261211b` and `hpo-ref-analyse-20261211a` are closed. [Compute 216 and job IDs][compute]
- **Local and Compute dependencies.** Local was restarted on the relay per the latest queue. Its priority is the four-site A4 runner fix. After the reviewed fix is published, Compute can start fresh attempt `i` for measure, admission and preflight. The prediction dry run waits for its signed note. Local recorded matched D.3c fixture test job `bash-cde8e8d7a444428f` running at its checkpoint. The fixture has independent acceptance; check the test result and integration next. The D.3c smoke still needs the remaining units and pins, the seed check, a filled pre-declaration and signed engineering authorization. Its smoke has no job ID. [Queue][queue] · [Compute 216][compute] · [Local fixture and test job][fixture] · [Fixture review][fixture-review]
- **Results awaiting a Writer handoff.** Formal C1 awaits the signed T0 test release, after the accepted 576/576 label-free chain check. The offline gate awaits the release-path code-pin supersession, resolution of the supplementary A4 freeze or signed omission path, and the applicable signed test/evaluation releases. HPO-REF is released and awaits a manuscript card. Keep the manuscript placeholders for C1, the gate and rank agreement, diagnostics 1, 2 and 5, remaining controls, D.3c and reference proposers. [PLAN §10][plan] · [HPO-REF record][hpo] · [Diagnostics review][diagnostics-review]

## Draft checks and evidence

Manuscript repository [dowlingwong/paper_B_manuscript][manuscript]. Both README `latexmk` recipes passed at all four exact tips. Ghostscript counted the pages. The eight builds had zero undefined citations or references and two or three previously recorded overfull boxes each. `git diff --check` passed on all three manuscript deltas. The publication and the research manuscript pin belong to the coordinator.

| Manuscript branch | Exact commit | Gate non-pass preview | Gate-pass preview | Review verdict |
| --- | --- | ---: | ---: | --- |
| `main`, also the research `papers/manuscript` pin | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | 47 | 45 | Published |
| `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | 46 | 45 | Accepted in review `50a9bd97da04b22e99fe6522374701f5e964b59c`; integration pending |
| `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | 47 | 45 | Independent verdict pending |
| `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | 47 | 45 | Accepted in review `c9e5d69a`; integration pending |

D.3b asks whether learned control improves independently audited terminal gain at the same run and LLM-call caps. In 126 paired starts, A5 minus A2 was +0.231 node-noise units (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, so the experiment leaves a gain from learned control unestablished. [Released D.3b table][d3b]

The history diagnostic asks whether past executed results improve forecasts beyond proposal history. Instance-grouped cross-fitting found higher prediction error for the specified augmented ridge forecaster in both development sweeps. The review attributes this to the estimation recipe and leaves the theorem's no-information condition unresolved. The residual check had zero eligible nodes in Sweep 1 and one in Sweep 2, leaving the declared multi-node comparison unestimable. [Diagnostics review][diagnostics-review]

## SHA-256 checks

| Record | Digest |
| --- | --- |
| Published PLAN | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| Queue STATE and diagnostics card | `f1af1d0754b2147f399bafa1d176b4d4e9a4704b68b585692d4889378dde24f6` / `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| Compute 216 manifest, 7/7 verified | `4671013108b2b4bf71da227c3c37d8b912600175d1dbe3a8ab81cc3711d09925` |
| A4 input manifest for attempt f and attempt h STOP receipt | `ab6d82394bdc02da2dd0ed9651b82553fdc052fc19ae46cf859fc5a509583b23` / `590645acac493ff4694296516a6e6f06f8a2afa358bcb2860f8168f0eac39011` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Signed C1 chain-check receipt pin | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |
| D.3b and HPO-REF manifests, 6/6 and 13/13 verified | `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` / `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` |
| Diagnostics manifests, 12/12 and 1/1 verified | `41ca89e6552b367dc1e5f2da3fe909976bf53dc35893e14507dd2b195f2f28e8` / `58ca7322dc5667d183577982fef8490eb2377abf570d5130e40dc5035fd4e5ee` |
| Published diagnostics review | `8710b2b8c519a9b1eb323bc7010fd5be90190fead2c1d647a6f430aaf2ced793` |
| Accepted diagnostics preview PDFs, gate non-pass and gate-pass | `5621899fd5b4b8484142ccc1043e953f4802644deb4b5fdc68f5958612909cd3` / `800d961dca06836b2cf5871c84755a294eac70a03481b0a948630c0e74207777` |

**Decided alone.** Fetched origin into isolated Git metadata after the assigned research metadata refused a fetch write. Rebuilt exact archived commits inside the assigned manuscript directory. The round preserved the 15 tracked research edits and created zero registered worktrees. It changed only this report and submitted zero research jobs. The manuscript verdicts above are the existing independent verdicts. The next Writer round should re-fetch for coordinator integration, the minors review, a reference-table card or an authorized results handoff.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e43a8ec96aa19e4d75e5448e21cff22f438e1cd9/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/PLAN.md#10-open-decisions
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/e43a8ec96aa19e4d75e5448e21cff22f438e1cd9/tasks/writer/20261211-01-diagnostics-wording.md
[diagnostics-review]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[d3b-review]: https://github.com/dowlingwong/Agent_paper_B/blob/50a9bd97da04b22e99fe6522374701f5e964b59c/docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/a216b92e4208fc881b02b22626942ba92d944d0c/reports/20261210-03-manuscript-minors-appendix.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/6f7d76678bd6b25b3451a708b70280932c2112d5/reports/20261211-216-a4-tr-audit-queue-close.md
[fixture]: https://github.com/dowlingwong/Agent_paper_B/blob/c9495e97031b4f2e96ffc7400638d722b4793e50/reports/20261211-d3c-fixed-smoke-fixture.md
[fixture-review]: https://github.com/dowlingwong/Agent_paper_B/blob/2fc387b06687635e0628de583919391b2e664462/docs/r1/reviews/D3C_FIXED_SMOKE_FIXTURE_INDEPENDENT_REVIEW_20261211.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
