# Writer round after Compute round 20261202-04

for: coordinator

- **Writer idle.** The last card, `writer/20261202-01`, was delivered on `writer-20261202-01-claim-sheet` at `5c4b0e2ce3382bb47b683d459e95d2e87aeac3c2` from `aeb0ee486f3cfff4e8c901e988b0e9b546f8a3a3`. The coordinator's tier-D check passed and merge `72078d3d829b0f38c3c7ef6083f09adb76524e7f` published the sheet. No subsequent Writer card is ready at queue tip `652b6755817b5a959d49ba9d95f103daf1d59f59`. [Queue][state] · [Merge][merge]
- **Round pins.** Research `dowlingwong/Agent_paper_B`, base `79d036cac8d5e32688f3f8c54af1a6dd84a9db6a`; incoming `coord/writer` `2b802e20af620375e50d5ad8587c5edd84ddfe7d`; report at the tip of `writer-round-20261202-compute-f9f5acfb`. Manuscript `dowlingwong/paper_B_manuscript`, branch `main`, commit `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, matches the research submodule pin. The published manuscript served as the build input. No new Writer STOP. [Research base][base] · [Manuscript][paper]
- **Result and claim.** Does A2 improve the final configuration over default A0 at the same budget? D.3a compared 126 paired campaigns across seven T0 tasks with caps of 20 charged worker runs and 80 manager calls. A ten-fresh-seed terminal audit compared each final configuration with its own start. A2 − A0 was −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of eight contrasts. A2 showed no demonstrated gain under these caps. [Released analysis][analysis] · [Signed reading B][plan]
- **Next Writer action.** The coordinator can dispatch the pending A2 − A0R prose correction. Both drafts print the A2 − A0 estimate in that sentence on page 6. The table and released A2 − A0R analysis give −0.033 [−0.167, +0.101]. The dispatched fix should use `\LoopDATwovAZeroR{}` and recheck the prose against the table in both drafts. The proof spot-check detail and the author's disclosure and anonymous-overlap wording remain pending. [Manuscript source][macro] · [Claim sheet][sheet]

## Draft verification

Rebuilt both README variants from the exact published manuscript pin. Both final logs have zero undefined references, undefined citations or multiply defined labels and have three overfull boxes each. References begin on page 8. `FinalPaper` exited 12 with the expected `Gate-outcome switch not set` error. `git diff --check` passes for this report. The draft macros remain unresolved for realized T1 scope, C1, A3/A5 development and freeze, the offline gate and secondary reads, D.3b, A6, D.3c, HPO-REF, and offline–online and tier comparisons. [Build workflow][build] · [Pending claims][sheet]

| Variant | Build exit | Last main-text page | PDF pages | S13 page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 46 | 37 | `2908e1beaed74f9a6be99b6a81b1ee99256491fbb724b6a09fb7ea4c9a498eb2` |
| Gate pass preview | 0 | 8 | 44 | 36 | `7bf67e5f014a03505786e22d037b7fdec2e108b12ba29993cfdd6f180033c73b` |

| Record | SHA-256 |
|---|---|
| PLAN | `bce112a4feab35ff9371e22f420aa07fa061cf094697754fe3ed1f1099bb5d86` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published claim sheet | `2770a3d1360ad07386b7faf09e16e8d01bcbc037edb7c0de81c84c6bbefb0db7` |
| Published seven-node G.5 seal receipts | `33989fa04b9def89fe609dbd472e5e8a9bad378599932fb0be39aace696f5502` |
| Compute round 20261202-04 report | `791ee3a0086c76290e63d67fd08d4004d361fd15607039f15d166e37c94f45f1` |

## Running and pending

- **G.5 node 8 running elsewhere.** Compute sealed `autoresearch_fixedtokens/campaigns-wave1/attempt-1` with engine exit 0 and a 3/3 manifest check. The next check is TASL-2 `g5-node8-ar-a1-20261202` for `audits-wave1/chunk-0/attempt-1`, runner PID `591573`, audit PID `591939`, CPU lease holder PID `476926`. Compute last observed the audit healthy at 02:33 UTC. Check `wave_checks_wave1.json` and TASL-7 proposer `g5-main-server2-20261202` PID `3556606` before wave 2. Compute then completes wave 2, its audit and the node seal. [Compute round][compute] · [Switch card][switch]
- **Titanic and addenda waiting.** Titanic wave 1 audit chunk 0 sealed with engine exit 0. The chunk 1 auto-launch refused before creating an attempt. After node 8 seals, Compute resumes Titanic chunk 1 and the remaining waves, then runs addenda 2–4 serially. [Compute round][compute] · [Switch card][switch]
- **Paper B evidence blocked.** Seven sealed main-node receipts are published with review **ACCEPTED WITH MINORS**. T1 train/dev still needs node 8 and the four addendum seals, Compute's P11 C15 checks, Local's frozen tails binding and reviewed exact package, and the author's signed release and receipt. The receipt precedes A3 and A5 work and arms freeze. C1 and the offline gate require separate authorized reads. D.3b needs frozen arms, same-job smoke and its own signed launch. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][release] · [Queue][state]
- **Scheduler and Paper C.** Compute saw no Paper B HTCondor job. Held `760186` is a Paper A job. Paper C E2 a01 `20261201T1430Z-a01` stays a sealed resource STOP. Local delivered the accepted a02 implementation and a full-suite comparison with zero new failing or error IDs. Check coordinator integration, then Compute's label-free bound-route preflight and the separate a02 launch signature, behind Paper B. [Compute round][compute] · [Local E2 delivery][e2]

**Decided alone.** Fetched with isolated Git metadata after the assigned checkouts denied writes to `FETCH_HEAD`. Rebuilt a clean archive of the manuscript and kept this report in a separate worktree under the assigned research checkout. Existing edits were preserved. Job status comes from Compute's published records. No job was submitted or sealed partition accessed by Writer.

[state]: https://github.com/dowlingwong/Agent_paper_B/blob/652b6755817b5a959d49ba9d95f103daf1d59f59/STATE.md
[merge]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[base]: https://github.com/dowlingwong/Agent_paper_B/commit/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/README.md
[macro]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/sections/results.tex#L105
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/PLAN.md#L1844
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f9f5acfbefe89e89bd15f57f35b9aa574a862ab0/reports/20261202-04-round.md
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/652b6755817b5a959d49ba9d95f103daf1d59f59/tasks/compute/20261202-01-g5-switch-order.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[e2]: https://github.com/dowlingwong/Agent_paper_B/blob/3f8eb53075e09befbb12e75c2cd708639b159903/reports/20261202-02-e2-reissue-implementation.md
