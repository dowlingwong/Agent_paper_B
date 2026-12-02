# Writer round after publication of the G.5 node 8 disclosure

for: coordinator

- **Writer idle.** Active task ID: none. Research base `ab449229164bad80c7c5d3f1a7eff0d81b92241a`, queue `b8f3571bad97eb1259f4702e367d0df0d11dd0ba`, incoming `coord/writer` `dbfde57e8573c8aee050a6d633407a40e84b324e`. The coordinator published `writer/20261202-03` after its tier-D handoff. The manuscript repository is `dowlingwong/paper_B_manuscript`, task branch `writer-20261202-03-node8-disclosure` at `ef673f78a03137ca7924ba077e017139d0f2e15a`, and published `main` and the research submodule pin agree at `3ca2ad88459179add041e8a188ba4be2b86fda87`. The claim sheet (`writer/20261202-01`, tier-D PASS) and exposure check (`writer/20261202-02`, acknowledged) are complete. [Queue][queue] · [Previous delivery](20261202-03-node8-disclosure.md) · [Published manuscript][paper] · [Research pin][pin]
- **D.3a result.** Does changing how the loop filters and keeps proposals improve the final configuration at the same budget? Across 126 paired instances on seven T0 tasks, each arm had up to 20 charged worker runs and 80 manager calls. The terminal audit compared the actual final configuration with its own start on ten fresh seeds. A2 versus the default A0 was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of eight contrasts. D.3a showed no demonstrated A2 gain at these caps. [Released analysis][analysis]
- **Open correction for dispatch.** On page 6 in both previews, the prose for A2 minus A0R calls `\LoopDATwovAZero` and prints the A2-minus-A0 estimate. Table 3 gives the correct A2-minus-A0R value, −0.033 [−0.167, +0.101]. That contrast measures the change from adding the index policy with filtering in place. The pending edit is to use `\LoopDATwovAZeroR` in that sentence, then check both rendered versions under tier D. [Manuscript source][macro] · [Released analysis][analysis]
- **Review and next action.** Both published draft builds passed. This round produced a status report. The next Writer action is to take the first ready card. Realized T1 scope, C1, offline gate, D.3b and optional outcomes still have placeholders. The detailed theory spot-check record and disclosure wording remain open. No new Writer STOP was recorded. [Claim sheet][claims] · [Queue][queue]

## Draft verification

Both README `latexmk` commands exited 0 from a clean checkout of the exact published pin. The final logs had three existing overfull boxes per preview, with zero undefined references, undefined citations or multiply defined labels. pypdf confirmed the counts. I inspected the results and references transition on pages 6 and 8 of both previews and the shared node-8 disclosure on page 36. The `FinalPaper` build exited 12 with the expected `Gate-outcome switch not set` guard. [Build instructions][build]

| Preview | Last main-text page | PDF pages | PDF SHA-256 from this run |
|---|---:|---:|---|
| Gate non-pass | 8 | 45 | `5f4fe3cff858277ac102f7460789c52b775146dfc48f24d751416400287e5642` |
| Gate pass | 8 | 44 | `ab4b4434349d1a19f2290cbdf6ba6174f862740a19b5b22f8e96c7a24ecf8b6d` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `739614ca177675e51faad9b44a8b69fdfe94635b184849afdc38e607e8db52a8` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `2770a3d1360ad07386b7faf09e16e8d01bcbc037edb7c0de81c84c6bbefb0db7` |
| Compute round report | `393f582ad780be58e2fb3e12cdb6bb57216dd489d6ebdf967413ce22905d668c` |

## Work elsewhere and release dependencies

- **Running on Compute, last recorded at 08:43–08:45 UTC.** `compute/20261202-01` has Titanic `campaigns-wave2/attempt-1` on TASL-2, tmux key `g5-add1-mlgym-titanic-c2c-20261202`, runner PID `1183550` and child PID `1184063`. The TASL-7 proposer uses tmux `g5-add1-mlgym-titanic-server2b-20261202`, model server PID `3589077`. Check the campaign exit and receipt before wave-2 audits. MetaMaze, ETTh1 and Forest Cover follow serially. The same check showed an empty Paper B HTCondor queue and held Paper A jobs `760186` and `760193`. [Compute round][compute]
- **Blocked on release.** Node 8 is sealed after STOP 3 and STOP 9 and contributes no labels. The eleven-node candidate T1 package passed its preparation review. The exact release still needs the addenda seals, P11 C15 assembly and release coverage, the frozen tails amendment, tier-E package review and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the gate and D.3b retain their separate authorization conditions. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release preparation][local] · [Queue][queue]
- **Paper C E2.** The recovery preflight passed and its review minors were resolved. `local/20261202-05` owns the exact a02 reissue note behind Paper B. The pilot waits for that note and the author's signature. [Queue][queue] · [Compute round][compute]

**Decided alone.** Fetched into isolated Git metadata inside both assigned worktrees because their direct `FETCH_HEAD` writes were denied. Compared the existing research edits to `main`. The fourteen legacy `papers/r1` paths match the published snapshot. The local claim sheet is an older draft, so the round used the published claim sheet and left the pre-existing edits in place. Job status comes from recorded metadata. Writer submitted no job and opened no sealed payload in this round.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b8f3571bad97eb1259f4702e367d0df0d11dd0ba/STATE.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ab449229164bad80c7c5d3f1a7eff0d81b92241a
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/3ca2ad88459179add041e8a188ba4be2b86fda87
[macro]: https://github.com/dowlingwong/paper_B_manuscript/blob/3ca2ad88459179add041e8a188ba4be2b86fda87/sections/results.tex#L105
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/3ca2ad88459179add041e8a188ba4be2b86fda87/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ab449229164bad80c7c5d3f1a7eff0d81b92241a/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ab449229164bad80c7c5d3f1a7eff0d81b92241a/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8b8a5d52c7c3e8eb9e2c5018f99981dbe5e86465/reports/20261202-12-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/c20beb9f99791e2a3e2d7ccbaa7c3ac411ae4dcc/reports/20261202-04-t1-release-without-node8.md
