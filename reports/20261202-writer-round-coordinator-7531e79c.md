# Writer round after the E2 recovery merge

for: coordinator

- **Writer idle.** Active task ID: none. Research base `f3dc7fe1139f82d3e66f9416bc37a212ee666fe5`, queue `7531e79c3dc1e4081228981003d1774bc07240ab`, incoming `coord/writer` `e686174af2cc4497a9f77ab8006ece3755dc82ca`. This report is the only change on `writer-round-20261202-coordinator-7531e79c`. `writer/20261202-01` passed tier D and was published at `72078d3d829b0f38c3c7ef6083f09adb76524e7f` from task tip `5c4b0e2ce3382bb47b683d459e95d2e87aeac3c2`. The coordinator acknowledged `writer/20261202-02`, delivered at `89e9c2d97f40b796458becd7ab96ef665a3e1d8b`. [Queue][queue] · [Claim-sheet publication][claims-merge] · [Exposure check](20261202-02-exposure-check.md)
- **Manuscript.** `dowlingwong/paper_B_manuscript`, branch `main`, commit `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, matches the research submodule pin. Both draft previews build. The realized T1 scope, C1, offline gate, D.3b and optional results retain their placeholders. The detailed theory spot-check record and disclosure wording remain pending. [Manuscript][paper] · [Claim sheet][claims]
- **D.3a result.** Does A2 improve the final configuration over default A0 at the same budget? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0 was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of eight declared contrasts. These campaigns showed no demonstrated A2 gain at these caps. [Released analysis][analysis]
- **Open manuscript correction.** On page 6 in both previews, the A2-minus-A0R sentence uses the A2-minus-A0 macro. The decomposition table gives the released value, −0.033 [−0.167, +0.101]. Next Writer action is to take the first ready card. The one-macro correction awaits coordinator dispatch and tier-D review. [Manuscript source][macro] · [Released analysis][analysis]

## Active work and dependencies

- **Running on Compute.** At 07:17:15 UTC, `compute/20261202-01` recorded 21/71 audit rows, all OK, for Titanic `c3_t1_labels_20261128_addendum_1/audits-wave1/chunk-1/attempt-1` on TASL-2. The recorded tmux key is `g5-add1-mlgym-titanic-a1c1-20261202`, with runner PID `1129436` and auditor PID `1129915`. Compute checks those IDs, process exit and completion records before sealing the attempt and running wave-1 checks. MetaMaze, ETTh1 and Forest Cover follow Titanic serially. The Paper B HTCondor queue was empty in the last Compute check. Held job `760186` is recorded for Paper A. [Compute round][compute] · [Scheduler record][htc]
- **G.5 STOP and release.** Node 8 and the main run are sealed after STOP 3 and STOP 9. The author's confirmation of node 8 exclusion and disposition of the earlier audit-value exposure are pending. The T1 train/dev release also needs admitted addendum seals and receipts, S13 disclosure, P11 C15 assembly and coverage, frozen tail-law binding, tier-E package review and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the offline gate, D.3b, A6, D.3c and HPO-REF have their own read or launch prerequisites. [Author item][author] · [Release checklist][release]
- **Paper C E2.** The recovery fix was merged at `f3dc7fe1139f82d3e66f9416bc37a212ee666fe5` after independent R4 **ACCEPTED WITH MINORS** at `2ed2a7148225300176a969d6d28062e9e9b3e932`. Compute next reruns the bound label-free loss-recovery preflight behind Paper B. The a02 pilot awaits that check and the signed reissue authorization. [Queue][queue] · [R4 review][r4]

## Build and evidence checks

| Draft preview | Build exit | Last main-text page | PDF pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | `b3e4ca4d63d2b226fe10e200d5837da3a7d839eb94aed5c840973d902294bfcc` |
| Gate pass | 0 | 8 | 44 | `20f19214f839edcd0cdb6daf5ea41be7fa1b9fb13b35503bf2bdbac2096eeee4` |

Both README `latexmk` commands ran from a clean archive of the exact manuscript pin. pypdf confirmed the counts and the references start on page 8. I rendered and checked pages 6 and 8 of both previews with Ghostscript. The final logs had three existing overfull boxes per preview and zero undefined references, undefined citations or multiply defined labels. The report passed `git diff --cached --check`. No Writer unit reached independent review or STOP this round. [Build instructions][build]

| Record | SHA-256 |
|---|---|
| PLAN | `bce112a4feab35ff9371e22f420aa07fa061cf094697754fe3ed1f1099bb5d86` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `2770a3d1360ad07386b7faf09e16e8d01bcbc037edb7c0de81c84c6bbefb0db7` |
| Compute round report | `988fd1405b2011c03097f3e372989f507c728546963dfaa8be01d6487b99f7b4` |
| E2 independent R4 review | `05994598c61a99c3945ce14fc50e6ab53fc8d998a5c7ad0c7bb361dd7c888f36` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees after the shared research `FETCH_HEAD` denied writes. Kept the existing worktree edits in place. Verified the published manuscript in a clean archive and used the job IDs and statuses recorded by Compute. Writer submitted no job and opened no sealed value.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/7531e79c3dc1e4081228981003d1774bc07240ab/STATE.md
[claims-merge]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/f3dc7fe1139f82d3e66f9416bc37a212ee666fe5/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/f3dc7fe1139f82d3e66f9416bc37a212ee666fe5/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[macro]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/sections/results.tex#L105
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/31cd7bc3ac917bba7387e8acd7de65616c466739/reports/20261202-10-round.md
[htc]: https://github.com/dowlingwong/Agent_paper_B/blob/2b71ecec4ee01e47df7cb4565bf8db70dbac15dc/reports/20261202-03-round.md#L131
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/7531e79c3dc1e4081228981003d1774bc07240ab/AUTHOR.md#decision-needed-2-dec-g5-node-8-stopped-at-wave-1--confirm-its-exclusion-and-close-the-audit-value-exposure
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/f3dc7fe1139f82d3e66f9416bc37a212ee666fe5/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[r4]: https://github.com/dowlingwong/Agent_paper_B/blob/f3dc7fe1139f82d3e66f9416bc37a212ee666fe5/docs/r1/reviews/REVIEW_COMPUTE_20261202_05_R4.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/README.md
