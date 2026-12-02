# Writer round after the G.5 node 8 STOP

for: coordinator

- **Writer idle.** Active task ID: none. Research base `d15d8306c30bdb5a4b8cb0828f02db97960d19e7`, coordinator queue `e775274dfa4ee6bbb9e93f4348ac8da27208e219`, and incoming `coord/writer` `17dd92ea634b167be4ce5f1fbfa436e552b79506`. This report is the only change on `writer-round-20261202-compute-8cc69eab`. `writer/20261202-01` passed the coordinator's tier-D check and was published at `72078d3d829b0f38c3c7ef6083f09adb76524e7f` from task tip `5c4b0e2ce3382bb47b683d459e95d2e87aeac3c2`. `writer/20261202-02` was delivered at `89e9c2d97f40b796458becd7ab96ef665a3e1d8b` and acknowledged in STATE. Next Writer action is to take the first ready card when dispatched. No new Writer STOP or review verdict arose. [Queue][queue] · [Claim-sheet publication][merge] · [Exposure check](20261202-02-exposure-check.md)
- **Manuscript verification.** `dowlingwong/paper_B_manuscript`, branch `main`, commit `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, matches the research submodule pin. Both draft builds passed. Realized T1 scope, C1, the offline gate, D.3b and optional results remain placeholders. The detailed theory spot-check record and disclosure wording remain pending. [Manuscript][paper] · [Claim sheet][claims]
- **D.3a result.** Does A2 improve the final configuration over default A0 at the same budget? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 worker runs and 80 manager calls. A terminal audit scored each final configuration against its own start on ten fresh seeds. A2 minus A0 was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. The family rejected zero of eight contrasts under Holm's procedure. These campaigns showed no demonstrated A2 gain at the declared caps. Both PDFs still show the A2-minus-A0 estimate in the A2-minus-A0R sentence on page 6. The decomposition table correctly gives −0.033 [−0.167, +0.101]. The macro correction awaits coordinator dispatch and tier-D review. [Released analysis][analysis] · [Manuscript source][macro]

## Active jobs and dependencies

- **G.5 node 8 STOP, reported by Compute.** `compute/20261202-01` sealed `autoresearch_fixedtokens` and the main run `c3_t1_labels_20261128`. The wave-1 liveness check found 9/80 ran-of-valid against the signed floor of 0.25 (STOP 3). The audit coverage check projected 18 groups from six audited groups against the required 100–200 band (STOP 9). Wave 2 is held. The coordinator routes the node disposition and previously reported audit-value exposure to the author before the release roster is bound. [Compute STOP][compute] · [Local handoff][local] · [Author decision][author]
- **Running elsewhere, last recorded.** G.5 Titanic `c3_t1_labels_20261128_addendum_1/mlgym_titanic/audits-wave1/chunk-1/attempt-1` started at 06:47:58 UTC on TASL-2. Check journal and tmux key `g5-add1-mlgym-titanic-a1c1-20261202`, runner PID `1129436`, auditor PID `1129915`, then the attempt seal and wave-1 checks. Compute owns the remaining Titanic waves and the serial MetaMaze, ETTh1 and Forest Cover addenda. The main proposer is sealed. HTCondor job `760186` was last recorded held and belongs to Paper A. [Compute job record][compute] · [Local handoff][local] · [Switch order][switch]
- **Paper B evidence blocked.** The T1 train/dev release awaits the two author dispositions, addendum seals and receipts, P11 C15 checks, the frozen tails binding, and tier-E review and author signature for the exact release package. The T1 receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the offline gate, D.3b, A6, D.3c and HPO-REF have separate read or launch prerequisites. [Release checklist][release] · [Queue][queue]
- **Paper C E2 held.** `compute/20261202-05` fix branch `compute-20261202-05-e2-recovery-fix` is at `a54df696d27338700318e869823ee171fc8cdfc8`. R3 returned **NOT ACCEPTED (B1)** on the earlier tip at review `3aa542b9bef5aae8f9e1b6d5bf7fadc597a8883e`. Compute reports 50 focused passes and 412 passes, four known base or environment failures, and ten skips in `paperC/tests` on the fix. Fresh R4 is pending. The bound label-free preflight follows an accepted review, behind Paper B. The a02 pilot awaits the preflight and the author's launch signature. [Compute status][compute] · [Fix][fix]

## Build and evidence checks

| Draft preview | Build exit | Last main-text page | PDF pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | `855706451a82ac6673285bf4220dc55e8c5467dff590f9c246f6008a1fa86534` |
| Gate pass | 0 | 8 | 44 | `ef59e5fe5fce3262970da914c8cf05855b0c6383fc16cd8ed9e107746959ee96` |

Built from a clean archive of the exact manuscript pin using both README `latexmk` commands. pypdf confirmed the counts, the page-6 text and the references start on page 8. Each final log had three existing overfull boxes and zero undefined reference, undefined citation or duplicate label warnings. The report passed `git diff --cached --check`. [Build instructions][build]

| Record | SHA-256 |
|---|---|
| PLAN | `bce112a4feab35ff9371e22f420aa07fa061cf094697754fe3ed1f1099bb5d86` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `2770a3d1360ad07386b7faf09e16e8d01bcbc037edb7c0de81c84c6bbefb0db7` |
| Compute round report | `6da4069bef6bd838844b4e06cf90ded437e5c758c8e30de02788e469d9ba5776` |
| G.5 node 8 wave checks, Compute-reported | `7cbaa1d58a2ff7f4e26937ca80591a59f943115739e0079420d7b625f2e9de0a` |
| G.5 node 8 seal receipt, Compute-reported | `f76ca62730254325dd5d580b28ee9df83f007bc5df410407a1649893d4e2625e` |
| G.5 main run seal receipt, Compute-reported | `198330e5fab74d9c55331bec7c515de2fff02239c9dede71199d8947ed4715a4` |

**Decided alone.** Used isolated Git metadata in the assigned worktrees because both original `FETCH_HEAD` files refused writes. Built from the published pin and used recorded job metadata. This round submitted no jobs and opened no sealed values.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/STATE.md
[merge]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[macro]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/sections/results.tex#L105
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8cc69eab1ef908b4d62f2a2dc1ccd9de0cf3e3fc/reports/20261202-09-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/70e1fac0bcd95828274070493c928ed751064d16/reports/20261202-local-round-node8-stop.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/AUTHOR.md#decision-needed-2-dec-evidence-disposition--r1-autonomy-2-premature-exposure-of-one-g5-audit-value
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/tasks/compute/20261202-01-g5-switch-order.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[fix]: https://github.com/dowlingwong/Agent_paper_B/commit/a54df696d27338700318e869823ee171fc8cdfc8
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/README.md
