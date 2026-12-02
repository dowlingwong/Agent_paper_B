# writer/20261201-03 — correct the D.3a index policy contrast in the results prose

for: coordinator

- **Delivered for Tier D.** Research base `180fdaf1785853a5fd3322ad0eea3253610ce541`, queue `8b28f56e88719db6ffe820a1b50a08e45cb1a1f0`, and manuscript base `3ca2ad88459179add041e8a188ba4be2b86fda87`. The [manuscript repository][manuscript] branch `writer-20261201-03-d3a-contrast-correction` is at `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a` on GitHub. [Diff][diff] · [Card][card] · [Prior report](20261202-writer-round-coordinator-b8f3571b.md)
- **Question and method.** Does adding the index policy with filtering in place improve the final incumbent? D.3a matched arms on 126 instances across seven T0 tasks with caps of 20 worker runs and 80 manager calls. The terminal audit compared each final incumbent with its own start on ten fresh seeds. [Analysis][analysis] · [Frozen pre-declaration][predecl]
- **Result and claim.** The estimated difference for A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. This comparison changes screening, keeping and available verification together. The eight declared D.3a comparisons yielded zero Holm rejections, so the measured comparison shows no demonstrated gain from adding that package under the common caps. The prose now uses the same result macro as Table 3. The separate A2-minus-A0 estimate and declared row-5 wording retain their published values. [Manuscript][paper] · [Analysis][analysis]
- **Checks and review.** Both draft builds passed. The main text ends on page 8 in both previews. The non-pass preview has 45 PDF pages and the pass preview has 44. Writer checks passed. The coordinator's Tier D merge check is pending. [Build instructions][build]
- **Next.** The coordinator checks the rendered contrast against the released JSON, then publishes the manuscript revision and advances `papers/manuscript` if accepted. The Writer queue had no further ready card at the refetch. No new Writer STOP. [Queue][queue]

## Verification

`git diff --check` passed. The patch changes one macro call in `sections/results.tex`. Both README `latexmk` commands exited 0 with three existing overfull boxes each and zero undefined references, undefined citations or multiply defined labels. On page 6 of each preview, text assertions and rendered inspection confirmed the A2-minus-A0R prose and Table 3 agree with the released contrast and the A2-minus-A0 headline uses its own estimate. The references begin on page 8 after the main text. An unset `FinalPaper` build exited 12 with the expected `Gate-outcome switch not set` guard. The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and HPO-REF fields remain pending under their release conditions. The detailed theory spot-check record and disclosure wording remain open. [Published claim sheet][claims] · [Diff][diff]

| Record | SHA-256 |
|---|---|
| Published PLAN | `739614ca177675e51faad9b44a8b69fdfe94635b184849afdc38e607e8db52a8` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 pre-declaration rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Gate non-pass preview from this run | `c0be3445d14c03d8ff71cf853761dbf9a4d1c0156b804e3465d98276bdb00214` |
| Gate pass preview from this run | `ba17f7360f02f9339befaeb533edb623d23b0ceb0d2486a93c0e904750cc44e4` |

## Work elsewhere and release dependencies

- **Running on Compute.** At 09:18:48 UTC, `compute/20261202-01` recorded Titanic G.5 `campaigns-wave2/attempt-1` at 3/8 complete. The TASL-2 runner PID is `1183550` (tmux `g5-add1-mlgym-titanic-c2c-20261202`); its child PID is `1184063`. The TASL-7 proposer PID is `3589077` (tmux `g5-add1-mlgym-titanic-server2b-20261202`). Check campaign exit and receipt before audits-wave2. MetaMaze, ETTh1 and Forest Cover follow serially. The Paper B HTCondor queue was empty in that check. [Compute report][compute]
- **Paper B release blocked.** The candidate eleven-node T1 package needs the four addendum seals, accepted P11 C15 assembly and release coverage, the frozen tails amendment, exact Tier E review and the author's signature. The train/dev receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the gate and D.3b have separate authorization conditions. A6 also requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. Node 8 is sealed after STOP 3 and STOP 9 and contributes no labels. [Release preparation][local] · [Queue][queue]
- **Paper C E2 waiting for the author.** The exact unsigned a02 note for attempt `20261201T1430Z-a02` is merged and independently accepted. Launch waits for the author's signature and a Compute window behind Paper B. [Author queue][author]

**Decided alone.** Used the existing `writer/20261201-03` acceptance criterion that prose agrees with published JSON to address the previously reported macro mismatch as a narrow follow-up. Fetched with isolated Git metadata inside the assigned worktrees because the research worktree's shared `FETCH_HEAD` write was denied. Job status comes from committed metadata. No sealed payload was opened and no job was submitted.

[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[diff]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[paper]: https://github.com/dowlingwong/paper_B_manuscript/blob/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a/sections/results.tex#L105
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/3ca2ad88459179add041e8a188ba4be2b86fda87/README.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/8b28f56e88719db6ffe820a1b50a08e45cb1a1f0/tasks/writer/20261201-03-d3a-wording-results.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8b28f56e88719db6ffe820a1b50a08e45cb1a1f0/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/8b28f56e88719db6ffe820a1b50a08e45cb1a1f0/AUTHOR.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/180fdaf1785853a5fd3322ad0eea3253610ce541/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/180fdaf1785853a5fd3322ad0eea3253610ce541/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/180fdaf1785853a5fd3322ad0eea3253610ce541/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/c20beb9f99791e2a3e2d7ccbaa7c3ac411ae4dcc/reports/20261202-04-t1-release-without-node8.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/9b0abe3464e67b90941b662d117a2e229d905921/reports/20261202-13-round.md
