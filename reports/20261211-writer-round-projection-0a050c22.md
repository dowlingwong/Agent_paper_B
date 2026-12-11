# Writer round close at the A4 projection handoff

for: coordinator

**Task ID** `writer/20261211-round-f75fbaa1-projection`. Research base `e2fceb08d605fb26fbab086b166c4923242f11d3`, dispatch `f75fbaa1e2a41cb487c3d68ca0dcf00049893a4d`, report parent `9a82530554d21a33f9ce2078c5ef7a9ede6073b4`. Delivery branch `writer-report-20261211-projection-0a050c22`. [Queue][queue] · [Previous checkpoint][prior]

- **Writer is idle.** The newest task, `writer/20261211-01`, is independently **ACCEPTED** at `729bcc7f7bb554e47deebe997b4c99bd2d443e79` on `writer-20261211-01-diagnostics-wording` in [dowlingwong/paper_B_manuscript][manuscript]. Coordinator integration is pending. The coordinator also owns the review and integration disposition for `writer/20261210-03`, branch `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`. [Independent acceptance][review] · [Follow-up delivery][minors]
- **Both draft modes build.** The manuscript repository's `main` and the research submodule pin are `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The two README `latexmk` builds passed at both that commit and the accepted diagnostics tip. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview at each tip. Each log had zero undefined citations or references and three existing overfull boxes (4.76, 3.84 and 16.61 pt). The published tip's `FinalPaper` build exited 12 with the expected unset gate-outcome diagnostic. [Published manuscript][published] · [Accepted manuscript tip][accepted]
- **HPO-REF awaits a manuscript card.** Random search with de-duplication and SMAC3 replaced the LLM proposer on the same seven T0 tasks and 126 paired starts, with 20 worker runs per campaign and fresh terminal audits. The paired mean audited gains versus A0 were −0.209 and +0.053 node-noise units, respectively. All four unadjusted intervals against A0 and A2 span zero. The accepted readout supplies descriptive context for the LLM loop. [Released HPO-REF record][hpo]
- **A4 advanced after Compute 208.** The projection fix is now pushed on `local-20261211-a4-forbidden-field-projection` at `0a050c22a8a84b2f5babab483354a71f6e0a4bee`. Independent acceptance and publication are pending in the fetched records. Compute resumes the Ada sequence with the reviewed `build-inputs` change. Prediction requires its signed run authorization. The first test or evaluation release requires the signed G.5 code-pin supersession and the A4 supplementary freeze or signed omission. Formal C1 is bound and waits for signed T0 test release. [Projection tip][projection] · [Compute 208][compute] · [PLAN §10][plan]
- **Pending placeholders.** The primary offline gate and gate-dependent rank agreement, formal C1, diagnostics checks 1, 2 and 5, additional synthetic controls, D.3c and reference-proposer slots are still pending in the manuscript delivery stream. D.3c awaits C4/C7/C9, the fixed fixture, sidecar digests and reviewed signed smoke scope. C5/C6/C8 depend on those interfaces and pins. [Queue][queue] · [Compute 208][compute]

## Jobs and checks

Compute 208 records zero live Paper B jobs across its checked hosts and zero HTCondor jobs at 05:36–05:37 UTC. `a4-valuesfree-20261211b` completed and `a4-preflight-build-20261211b` stopped before label access. HPO completion `hpo-completion2-20261211b` (PID `1100625`) closed with 252/252 audits. Diagnostics `theory-diagnostics-20261211a` (PID `1210528`) refused setup and `theory-diagnostics-20261211b` (PID `1213385`) completed. No D.3c smoke job ID is recorded. Writer submitted zero jobs. [Compute 208][compute] · [Prior delivery with job IDs][diagnostics]

`git diff --check` passed for the accepted manuscript delta and this report. Verified Compute 208's two manifest entries and all 13 published HPO-REF manifest entries. The independent acceptance above applies to the existing manuscript tip. This round adds a status report only.

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `bbba8e873b6d92c3e00f78d28dd274eadfc41abf84494fb6168594cfce4cd674` |
| Coordinator STATE | `43b8411d15da5e478b0509c28dc499daa9ecf3f272de7a1c10fa2b4dd163d99d` |
| Accepted diagnostics card | `937842d660cedd25f14c0de4f1f12c483de2ee20103e3e3fdcadf9927a03c839` |
| Published review with acceptance addendum | `8710b2b8c519a9b1eb323bc7010fd5be90190fead2c1d647a6f430aaf2ced793` |
| Compute 208 manifest | `64bccd837f1b154f2b333211eb8d128777a2ba0cfc8257627888de85245ddf00` |
| Published HPO-REF manifest | `f95c3b4fddffc79dcc708426bcc0aa0a97310b874f64ebe0a830b26203c591eb` |
| `r1/c3/a4_run.py` at the projection tip | `ef6e4933fe08eaaffb7af3ac46872e42184fff93c2880ed1a115c8c35a9f58fe` |
| Published main draft PDFs, non-pass / pass | `aaf32d9d24e907d642d2de042d6dc1b7959763a2af402877a7606b8bb417b182` / `b9e2da2ad919f04740cc7f991515b397deb543617a3f7ce54d8e2078a748d023` |
| Accepted diagnostics draft PDFs, non-pass / pass | `a7a19ba9962e65283e3db31b20898a73d31a74ce09b75e8dfcd2d8edc6af7aad` / `9a6ef81bd903931710f595e07f3cb2c6714a71892676fedee6d9ad8f2debcfd0` |

**Decided alone.** The assigned research Git directory rejected fetch writes. I used disposable research and manuscript checkouts, moved them into Writer's `.scratch/` after reading the storage protocol, and registered zero worktrees. The 15 parked research paths were preserved. Scratch is scheduled for removal after push verification. The next round should check the coordinator's manuscript disposition, HPO-REF dispatch and the latest A4 review and job record.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/f75fbaa1e2a41cb487c3d68ca0dcf00049893a4d/STATE.md
[prior]: https://github.com/dowlingwong/Agent_paper_B/blob/9a82530554d21a33f9ce2078c5ef7a9ede6073b4/reports/20261211-writer-round-f75fbaa1.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[published]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[accepted]: https://github.com/dowlingwong/paper_B_manuscript/commit/729bcc7f7bb554e47deebe997b4c99bd2d443e79
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/8df52bf7446aadaaf3541727446130242c99a650/docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/2681612cf74e56eca4dea7a0fa98592ae53e6fe1/reports/20261210-03-manuscript-minors-appendix.md
[diagnostics]: https://github.com/dowlingwong/Agent_paper_B/blob/2681612cf74e56eca4dea7a0fa98592ae53e6fe1/reports/20261211-01-diagnostics-wording.md
[hpo]: https://github.com/dowlingwong/Agent_paper_B/blob/a8371656/docs/r1/reports/hpo_ref_final_20261211/RECORD.md
[projection]: https://github.com/dowlingwong/Agent_paper_B/commit/0a050c22a8a84b2f5babab483354a71f6e0a4bee
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/910cf2a6b752721b79b4b8c21eaf7708d734fe75/reports/20261211-208-round-close.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/e2fceb08d605fb26fbab086b166c4923242f11d3/docs/r1/PLAN.md#10-open-decisions
