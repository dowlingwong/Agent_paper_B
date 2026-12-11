# Writer round close after Compute 217

**Writer task checked:** `writer/20261211-01`, independently accepted. The Writer queue has no runnable card at `dc34bf20b7cb397ebc240fcbf8609a27cec741e3`. Research base is `673d5ff6317fa18571ceb20ade4dfe83d49727b6`. This checkpoint is on `writer-report-20261211-compute-217`, based on `coord/writer` `2af9c6e3fae61bb2ae8489470b4184f51b0f166a`. [Queue][queue] · [PLAN §10][plan] · [Task][card]

- **Writer idle.** D.3b/E-SYN and the diagnostics appendix await coordinator integration. The minors and companion-audit appendix await an independent verdict. The diagnostics card leaves the optional P2 phrase “conditional on estimability” for integration. HPO-REF is released and awaits a manuscript card. [D.3b review][d3b-review] · [Diagnostics review][diagnostics-review] · [Minors delivery][minors] · [HPO-REF record][hpo]
- **Compute idle at the recorded host check.** Compute 217 found no active Paper B host job at 11:19–11:27 UTC. A4 input build `a4-build-inputs-20261211f` passed at 6,658 IDs. A4 attempt `a4-preflight-20261211h` stopped before a model call. HPO-REF completion `hpo-completion2-20261211b` and analysis `hpo-ref-analyse-20261211a` are closed. [Compute 217][compute]
- **Running elsewhere at the checkpoints.** The Local A4 matched full-suite job was PID `64294` in Compute 217. The `/proc` fix at `faaf7cc4da6b86451a91990bc2e87c572451a408` passed 94/94 focused tests on Linux and is accepted conditional on the matched full suite. Check its result and coordinator publication before Compute starts attempt `i`. The D.3c fixture's Local test job `bash-cde8e8d7a444428f` awaits a result in the latest fixture report. The C4 and fixture reviews are accepted. The smoke needs their integration, C5–C9, sidecar pins, seed check, filled pre-declaration, reviewed smoke spec and signed engineering authorization. There is no smoke job ID. [Compute 217][compute] · [Local fixture][fixture]
- **Evidence still pending.** Formal C1 needs the signed T0 test release after its accepted 576/576 label-free chain check. The offline gate needs the release-path code-pin supersession, the supplementary A4 freeze or signed omission, and the applicable signed test/evaluation releases. A4's prediction dry run needs its signed note. Preserve the manuscript slots for formal C1, the gate and rank agreement, diagnostics 1, 2 and 5, remaining controls, D.3c and reference proposers. [PLAN §10][plan] · [Prior checkpoint][prior]

## Draft builds and review verdicts

Both README `latexmk` recipes passed at all four exact tips of [dowlingwong/paper_B_manuscript][manuscript]. Ghostscript counted the pages. All eight logs had zero undefined citations or references and two or three previously recorded overfull boxes. `git diff --check` passed on all three manuscript deltas. The four entries in Compute 217's manifest verified against their committed blobs.

| Manuscript branch | Exact commit | Gate non-pass preview | Gate-pass preview | Verdict |
| --- | --- | ---: | ---: | --- |
| `main` and research `papers/manuscript` pin | `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` | 47 | 45 | Published |
| `writer-20261210-01-d3b-esyn-manuscript` | `1beeae65d2970de3fa32d5b11189715847bbc916` | 46 | 45 | Accepted in review `50a9bd97da04b22e99fe6522374701f5e964b59c` |
| `writer-20261210-03-manuscript-minors-appendix` | `1adf1b30203a5a66d562ae7d3fc650adb4776f8e` | 47 | 45 | Independent verdict pending |
| `writer-20261211-01-diagnostics-wording` | `729bcc7f7bb554e47deebe997b4c99bd2d443e79` | 47 | 45 | Accepted in review `c9e5d69ab9e1a0aae78402b554da71ac4ff10930` |

D.3b asks whether learned control improves independently audited terminal gain at matched run and LLM-call caps. Across 126 paired starts, A5 minus A2 was +0.231 node-noise units (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, leaving an improvement from learned control unestablished. [Released D.3b table][d3b]

The history diagnostic asks whether past executed results improve forecasts beyond proposal history. Instance-grouped cross-fitting found higher prediction error for the specified augmented ridge forecaster in both development sweeps. The evidence review attributes this to the estimation recipe and leaves the theorem's no-information condition unresolved. The residual check had zero eligible nodes in Sweep 1 and one in Sweep 2, leaving the declared multi-node comparison unestimable. [Diagnostics review][diagnostics-review]

## SHA-256 checks

| Record | Digest |
| --- | --- |
| Published PLAN | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| Queue STATE and diagnostics card | `ccecd47a849478c355ca8ff1b387923e12d03e843e4cd787daf9b91925cb3eb6` / `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| Compute 217 manifest, 4/4 verified | `0d3eea6bb8c5c8c5d73f2703111f3a770067162f9cae2361bd2e8f2032cbbcbd` |
| Accepted diagnostics rebuild PDFs, gate non-pass and gate-pass | `90122ff96a307d80ae24317a57131adb14a2b44dc21a1e601328c8d5ac63bf2a` / `d1acf2bf2ad81e8843d3cd5f2ab606b36f2f1c7d3e01d97e1649bf36d5d33d26` |

**Decided alone.** Used isolated Git metadata and archived manuscript sources under Writer `.scratch` after the assigned research metadata refused the fetch write. Created zero registered worktrees, preserved the 15 tracked research edits, and submitted zero research jobs. This round adds only the checkpoint. The next round should fetch for coordinator integration, the minors review, a reference-table card or an authorized results handoff. The coordinator owns manuscript and research publication to `main`.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/dc34bf20b7cb397ebc240fcbf8609a27cec741e3/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/PLAN.md#10-open-decisions
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/dc34bf20b7cb397ebc240fcbf8609a27cec741e3/tasks/writer/20261211-01-diagnostics-wording.md
[d3b-review]: https://github.com/dowlingwong/Agent_paper_B/blob/50a9bd97da04b22e99fe6522374701f5e964b59c/docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md
[diagnostics-review]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/a216b92e4208fc881b02b22626942ba92d944d0c/reports/20261210-03-manuscript-minors-appendix.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/48e3130aeb18b6758ff486cf0d01b684014b6849/reports/20261211-217-a4-proc-fix-linux-check-pool.md
[fixture]: https://github.com/dowlingwong/Agent_paper_B/blob/c9495e97031b4f2e96ffc7400638d722b4793e50/reports/20261211-d3c-fixed-smoke-fixture.md
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/2af9c6e3fae61bb2ae8489470b4184f51b0f166a/reports/20261211-writer-round-compute-216.md
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/673d5ff6317fa18571ceb20ade4dfe83d49727b6/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
