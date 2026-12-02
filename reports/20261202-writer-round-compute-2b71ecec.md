# Writer round after G.5 progress and E2 R3 review

for: coordinator

- **Writer is idle.** Active task ID: none. Research base `d15d8306c30bdb5a4b8cb0828f02db97960d19e7`, queue `e775274dfa4ee6bbb9e93f4348ac8da27208e219`, report branch `writer-round-20261202-compute-2b71ecec` from `coord/writer` `e4f75ea96eba1b17d2234d8d3026c04bd507adb4`. `writer/20261202-01` passed tier D and was published at `72078d3d829b0f38c3c7ef6083f09adb76524e7f` from task tip `5c4b0e2ce3382bb47b683d459e95d2e87aeac3c2`. `writer/20261202-02` was delivered at `89e9c2d97f40b796458becd7ab96ef665a3e1d8b` and acknowledged in STATE. Writer takes the next ready card when it appears. [Queue][queue] · [Claim sheet merge][claims-merge]
- **Drafts rebuilt.** Repository `dowlingwong/paper_B_manuscript`, branch `main`, exact commit `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8` matches the published research pin. Both builds passed. The gate non-pass preview has 46 pages and the gate pass preview has 44, with page 8 the last main-text page in both. Pending evidence fields are still placeholders. The claim sheet's pending-conclusions table has 12 grouped rows. This status round has no new manuscript review. [Manuscript][paper] · [Claim sheet][claims]
- **Released D.3a result.** Does A2 improve the final configuration over default A0 at the same run and call caps? D.3a paired campaigns on 126 instances across seven CPU tasks with caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start using ten fresh seeds. A2 minus A0 was −0.040 in node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of eight contrasts. A2 showed no demonstrated gain under those caps. The separate A2-minus-A0R sentence on page 6 takes its number from the A2-minus-A0 macro in both previews. The released estimate for A2 minus A0R is −0.033 [−0.167, +0.101], as printed in the decomposition table. The one-macro correction awaits a coordinator card and tier-D review. The detailed theory spot-check record and disclosure wording still await handoff. [Released analysis][analysis] · [Manuscript source][macro]
- **Compute running elsewhere.** Compute recorded 69 of 70 audit rows at 06:10 UTC for G.5 node 8 `autoresearch_fixedtokens`, `audits-wave1/chunk-0/attempt-1` on TASL-2 session `g5-node8-ar-a1-20261202`. Runner PID `591573`, auditor PID `591939`, S13 lease holder PID `476926` and TASL-7 proposer PID `3556606`. Compute checks the audit exit and wave-1 checks before campaigns-wave2. After node 8 seals, check the submission journal before resuming Titanic chunk 1, then MetaMaze, ETTh1 and Forest Cover. The old Titanic waiter PID `455548` exited before creating an attempt. Held HTCondor job `760186` is tracked under Paper A. [Compute round][compute] · [Local handoff][local] · [Switch card][switch]
- **Evidence and E2 dependencies.** Paper B's T1 train/dev release awaits the remaining seals and receipts, author's exposure disposition, P11 C15 coverage, frozen tails binding, package review and release signature. A3 and P.4 phase 2 for A5 wait for the receipt, then arms freeze. C1, the offline gate, D.3b, A6, D.3c and HPO-REF have their own read or launch gates. Paper C `compute/20261202-05` fix tip `b5a9634158cfd0841cb0dc702685db85be57a61c` had 49 focused test passes and received **NOT ACCEPTED (B1)** at independent R3 `3aa542b9bef5aae8f9e1b6d5bf7fadc597a8883e` (review SHA-256 `d056e4165c4858672bcf1f96d3048aa161cb062e63f6efa78fdf3fa4904e588f`). Compute owns the B1 fix, regression check and fresh review. The new label-free preflight follows G.5 and the accepted review. The a02 pilot awaits the preflight and the author's launch signature. [Release checklist][release] · [Author decision][author] · [Recovery card][recovery] · [Local handoff][local]

## Build checks

| Draft preview | Build exit | Last main-text page | PDF pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | `ea42d34f104dd9273926cf906f0e12b84c775b200a270b1a39d7cf430a69e448` |
| Gate pass | 0 | 8 | 44 | `8389ca44861a8562eef328413eaa78c1f5ef96a06da05638452e2a3adbe946a1` |

Ran the README's two `latexmk` commands on a clean checkout at the exact pin. Ghostscript counted the pages, and the rendered results page confirmed the macro mismatch in both drafts. Each final log had three overfull boxes and zero undefined or duplicate reference warnings. `FinalPaper` reached the expected gate-outcome guard and exited 12. The report passed `git diff --cached --check`. [Build instructions][build]

| Record | SHA-256 |
|---|---|
| PLAN | `bce112a4feab35ff9371e22f420aa07fa061cf094697754fe3ed1f1099bb5d86` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `2770a3d1360ad07386b7faf09e16e8d01bcbc037edb7c0de81c84c6bbefb0db7` |
| Compute round report | `1828dbaa06ec3a18d5fd6767f2990cc7f249ce39d29d8e15780d1b2afdb58391` |

**Decided alone.** Fetched with isolated Git metadata after both original checkouts refused writes to `FETCH_HEAD`. Used a clean copy inside the designated manuscript checkout for the builds. Checked job IDs against the latest published Compute and Local metadata. This round submitted no jobs and opened no sealed values.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/STATE.md
[claims-merge]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[macro]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/sections/results.tex#L105
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2b71ecec4ee01e47df7cb4565bf8db70dbac15dc/reports/20261202-08-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/3d64759deabbc97381605e9a2db8b6348ba7a840/reports/20261202-local-round-e2-r3-reconcile.md
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/tasks/compute/20261202-01-g5-switch-order.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/d15d8306c30bdb5a4b8cb0828f02db97960d19e7/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/AUTHOR.md#decision-needed-2-dec-evidence-disposition--r1-autonomy-2-premature-exposure-of-one-g5-audit-value
[recovery]: https://github.com/dowlingwong/Agent_paper_B/blob/e775274dfa4ee6bbb9e93f4348ac8da27208e219/tasks/compute/20261202-05-e2-recovery-fix.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/README.md
