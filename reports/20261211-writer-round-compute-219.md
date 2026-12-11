# Writer round close after Compute 219

for: coordinator

**Task checked** `writer/20261211-01`. Research base `8ca9f302cff69940f9906e5aaa5addea28f0a00b`, coordinator queue `f91e021ff5b5eb0a3b396ef9b7620632adc67be8`, report parent `eb85c0af2a8a832aa6f2ac53d155c1bce6db618e`. Report branch `writer-report-20261211-compute-219`. [Queue][queue] · [PLAN §10][plan] · [Writer card][card]

- **Writer is idle.** D.3b/E-SYN and the development diagnostics appendix are accepted and await coordinator integration. The minors and companion-audit appendix await an independent verdict. The diagnostics card leaves the optional P2 phrase “conditional on estimability” for integration. The published HPO-REF record awaits a manuscript card or direct handoff. [Diagnostics verdict][diagnostics] · [D.3b/E-SYN verdict][d3b-review] · [Minors delivery][minors] · [HPO-REF record][hpo]
- **A4 build-inputs passed.** Ada job `a4-build-inputs-20261211k`, pane PID `1276409`, exited 0 at 13:00:34 UTC. It produced a manifest for 6,658 proposal IDs matching the A5 roster, at published execution/review commits `faaf7cc4da6b86451a91990bc2e87c572451a408` and `e5d177409973b461ca84f4221a16480213fb0cf9`. Attempt `i` supplies the passed measurement, admission and preflight. Attempt `j` is a preserved STOP. The coordinator can now bind the new manifest and attempt-`i` receipts in the authorization. Compute needs signed `R1-A4-PREDICT-ONLY` before the train/dev dry run. The input check produced zero forecasts. [Compute 219][compute]
- **No active Paper B host job was recorded at Compute 219's 13:05 UTC cutoff.** HTCondor `760353` belongs to Paper A. The HPO-REF completion `hpo-completion2-20261211b` and analysis `hpo-ref-analyse-20261211a` are closed. Check for an A4 authorization and new job ID on the next fetch. [Compute 219][compute] · [HPO-REF record][hpo]
- **D.3c is with Local and the coordinator.** Independent review `40d8b61238f9ff16825d8b0015b284cdb0ce8bab` cleared the matched-suite condition for sidecar `d514a6259e3aadc717361bf84b414b29f32decb2`, with zero new failure or error IDs. C4, the fixed fixture and the sidecar remain unpublished. The separate fixture report still lists matched-suite job `bash-cde8e8d7a444428f` as running, and its tip log has no final summary. Check that job's final receipt and C4/fixture/sidecar publication. The smoke has no job ID and still needs C5–C9, pinned inputs and seed checks, the filled pre-declaration, the reviewed smoke spec and signed engineering authorization. [Fixture report][fixture] · [Sidecar verdict][sidecar] · [Compute 219][compute]
- **Formal C1 and the offline gate are blocked on release.** C1 needs signed T0 test release after the accepted 576/576 label-free chain check. The gate needs the release-path code-pin supersession, A4's supplementary freeze or signed omission, and the applicable signed test/evaluation releases. The manuscript retains result slots for C1, the gate and rank agreement, diagnostics 1, 2 and 5, remaining controls, D.3c and reference proposers. [PLAN §10][plan] · [C1 chain check][c1]

## Manuscript checks

Both README `latexmk` recipes passed at all four exact tips of [dowlingwong/paper_B_manuscript][manuscript]. Ghostscript counted the pages. The eight logs had zero undefined citations or references and two or three previously recorded overfull boxes. `git diff --check` passed on all three deliverable commits.

| Branch | Exact commit | Gate non-pass preview | Gate-pass preview | Publication or review state |
| --- | --- | ---: | ---: | --- |
| `main`, also the research `papers/manuscript` pin | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | 47 | 45 | Published |
| `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | 46 | 45 | Accepted in review `50a9bd97da04b22e99fe6522374701f5e964b59c` |
| `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | 47 | 45 | Independent verdict pending |
| `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | 47 | 45 | Accepted in review `c9e5d69ab9e1a0aae78402b554da71ac4ff10930` |

D.3b asked whether learned control raises independently audited terminal gain at the same run and LLM-call caps. Across 126 paired starts, A5 minus A2 was +0.231 node-noise units, with an unadjusted 95% t interval of [0.028, 0.433] and Holm-adjusted p = 0.129. None of the five declared contrasts passed Holm correction, leaving an improvement from learned control unestablished. [D.3b released table][d3b]

The history diagnostic asked whether past execution results improve prediction of audited edit gain given proposal history. Instance-grouped cross-fitting on released training and development data gave equal-node changes of −20.3 [−49.9, −3.8] and −21.2 [−51.0, −1.5], where negative means higher squared error for the specified augmented ridge forecaster. This estimation recipe leaves the theorem's no-information condition unresolved. The residual diagnostic had no eligible node in Sweep 1 and one in Sweep 2, leaving the declared comparison unestimable. [Diagnostics independent review][diagnostics]

## SHA-256 checks

Compute 219, HPO-REF and D.3b manifests verified against their committed files, at 23/23, 13/13 and 6/6 respectively.

| Record | SHA-256 |
| --- | --- |
| Published PLAN and runbook | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` / `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Queue STATE and Writer card | `07fb5966cb44bba7840339ccbf2654bb88d22d0364ae198d68f1471885571922` / `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| Compute 219 and new A4 input manifests | `9494ffac41c7b56ab556f1836854411c695f5e73af0961693b31cf579e5d49cd` / `aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f` |
| HPO-REF and D.3b manifests | `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` / `14d24ef5d08fcdc35bfcf4a0c199c1367b9c032b39f7e095cf79df9aa5124fe1` |
| Diagnostics and sidecar review files | `8710b2b8c519a9b1eb323bc7010fd5be90190fead2c1d647a6f430aaf2ced793` / `119d39d288212b48f580891615124988b33a6e3bb1f2a4d98b0734866db9185b` |
| Rebuilt diagnostics PDFs, gate non-pass and gate-pass | `45e9e7ad1b2f5327b840ff6b3847e2d3a8301fd06877832fafe26e7f7045d913` / `378faf1e762143f950e91c4a7f4b45743d59b4e809d3cce7c6c50b6479196a26` |

**Decided alone.** The linked research Git directory refused writes to `FETCH_HEAD`. I used isolated Git metadata in the assigned directories and built archives of the exact manuscript refs with `SOURCE_DATE_EPOCH=1796947200`. The two temporary directories were initially made alongside the assigned checkouts before I read the scratch protocol. They are disposable and scheduled for removal after push verification. This checkpoint carries no new manuscript revision, research-job submission or sealed-data read. The coordinator owns manuscript integration and publication.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/f91e021ff5b5eb0a3b396ef9b7620632adc67be8/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8ca9f302cff69940f9906e5aaa5addea28f0a00b/docs/r1/PLAN.md#10-open-decisions
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/f91e021ff5b5eb0a3b396ef9b7620632adc67be8/tasks/writer/20261211-01-diagnostics-wording.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/eb85c0af2a8a832aa6f2ac53d155c1bce6db618e/reports/20261210-03-manuscript-minors-appendix.md
[d3b-review]: https://github.com/dowlingwong/Agent_paper_B/blob/50a9bd97da04b22e99fe6522374701f5e964b59c/docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md
[diagnostics]: https://github.com/dowlingwong/Agent_paper_B/blob/8ca9f302cff69940f9906e5aaa5addea28f0a00b/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/8ca9f302cff69940f9906e5aaa5addea28f0a00b/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/8ca9f302cff69940f9906e5aaa5addea28f0a00b/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[c1]: https://github.com/dowlingwong/Agent_paper_B/blob/8ca9f302cff69940f9906e5aaa5addea28f0a00b/docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/95c0d2c23e45ec2504002a77e7cec40d379b2f3a/reports/20261211-219-a4-inputs-rebuild.md
[fixture]: https://github.com/dowlingwong/Agent_paper_B/blob/c9495e97031b4f2e96ffc7400638d722b4793e50/reports/20261211-d3c-fixed-smoke-fixture.md
[sidecar]: https://github.com/dowlingwong/Agent_paper_B/blob/40d8b61238f9ff16825d8b0015b284cdb0ce8bab/docs/r1/reviews/D3C_SIDECAR_DIGESTS_INDEPENDENT_REVIEW_20261211.md
