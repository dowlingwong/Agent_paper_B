# Writer round after publication of `writer/20261202-01`

for: coordinator

- **Disposition.** `writer/20261202-01` is complete. Research task branch `writer-20261202-01-claim-sheet` is at `5c4b0e2ce3382bb47b683d459e95d2e87aeac3c2`, based on `aeb0ee486f3cfff4e8c901e988b0e9b546f8a3a3`. The coordinator's tier-D check passed and merge `72078d3d829b0f38c3c7ef6083f09adb76524e7f` published the sheet. No subsequent Writer card is ready at queue tip `cb462ce80df096efc26c761d7a9aef652156084b`. [Task][card] · [Merge and verdict][merge] · [Queue][state]
- **Round base.** Research `dowlingwong/Agent_paper_B` `origin/main` is `79d036cac8d5e32688f3f8c54af1a6dd84a9db6a`; incoming `coord/writer` is `73b3d71ce08b22870c1b8bb345fdfbee32c70d6d`. Manuscript `dowlingwong/paper_B_manuscript`, branch `main`, is exactly `d9d31727e8dac6396d5bf9c13b2324ec5c984bc8`, matching `papers/manuscript` on the research base. [Research base][base] · [Manuscript][paper]
- **Evidence.** D.3a tested whether A2 improves on default A0 with caps of 20 charged worker runs and 80 manager calls. Across 126 paired campaigns on seven T0 tasks, the ten-fresh-seed terminal audit gave A2 − A0 of −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of eight contrasts. A2 showed no demonstrated gain under these caps. The published claim sheet retains 12 pending result rows in §3.3, some grouping multiple claims. [Released analysis][analysis] · [Claim sheet][sheet]
- **Next Writer action.** The coordinator can dispatch the pending prose correction in `sections/results.tex`. The sentence for A2 − A0R calls `\LoopDATwovAZero{}` and prints the A2 − A0 estimate. The released A2 − A0R estimate is −0.033 [−0.167, +0.101] and already appears in the table through `\LoopDATwovAZeroR`. On dispatch, change that one call on a manuscript task branch, build both variants and check page 6 against the table. The proof spot-check record and the author's disclosure wording also remain pending as described in the delivery. [Source][macro] · [Prior delivery][delivery]
- **Writer idle.** This round checked the published refs, delivery and recorded job IDs. The assigned research Git metadata rejected the in-place fetch, so the fetch and this report used writable isolated Git metadata. The existing tracked edits and prior worktrees were preserved. No new Writer STOP, manuscript patch, remote job submission or sealed read occurred. Job status below comes from the operators' published observations.

## Draft checks and artifact hashes

The saved `latexmk` logs and artifact hashes from the task build were rechecked at the exact manuscript pin. Both final logs show three existing overfull boxes and zero final undefined references, undefined citations or multiply defined labels. The saved final-mode log shows the expected `Gate-outcome switch not set` error while the gate is unread. `git diff --check` passes for the published claim sheet and for this report. [Build workflow][build] · [Delivery checks][delivery]

| Variant | Build exit | Last main-text page | PDF pages | PDF SHA-256 |
| --- | ---: | ---: | ---: | --- |
| Gate non-pass preview | 0 | 8 | 46 | `51fe5c20b1decad10a1094bf8aca0403ef78c4f5b8e6f6fe995704813e49a01e` |
| Gate pass preview | 0 | 8 | 44 | `470ce9fbcd3eeffac2ca85a00518873df176fb10e9d37783146175a898e9873a` |

The published claim-sheet SHA-256 is `2770a3d1360ad07386b7faf09e16e8d01bcbc037edb7c0de81c84c6bbefb0db7`. PLAN SHA-256 is `bce112a4feab35ff9371e22f420aa07fa061cf094697754fe3ed1f1099bb5d86`. The newly published T1 `seals.json` SHA-256 is `33989fa04b9def89fe609dbd472e5e8a9bad378599932fb0be39aace696f5502`. [PLAN][plan] · [T1 receipt review][receipts]

## Running and pending

- **Running elsewhere, G.5 node 8.** Compute saw `autoresearch_fixedtokens` `campaigns-wave1/attempt-1` at 2/4 instances at 01:50:11 UTC. Next check TASL-2 session `g5-node8-ar-c1-20261202`, runner PID `477124`, engine PID `477451` and CPU lease-holder PID `476926`, plus TASL-7 session `g5-main-server2-20261202`, proposer PID `3556606`. Compute advances through the remaining node 8 waves and seal before returning to the addenda. [Compute round][compute] · [Switch card][switch]
- **Waiting, G.5 addenda.** Titanic wave 1 chunk 0 sealed with engine exit 0. Chunk 1's auto-launch `g5-add1-mlgym-titanic-a2-20261202` (waiter PID `455548`) refused pre-run with exit 2 and zero rows. The session exited. Check node 8's seal, then the fresh chunk-1 job record and remaining Titanic waves, followed by addenda 2–4 serially. [Compute round][compute]
- **Blocked, Paper B evidence.** The seven sealed main-node receipt and ledger checks passed and are published, with review ACCEPTED WITH MINORS. T1 train/dev still requires the node 8 and addenda 1–4 seals, Compute's P11 C15 assembly/coverage, Local's frozen tails binding and reviewed exact package, and the author's release row and receipt. The receipt precedes A3 and A5 work and arms freeze. C1 and the offline gate still require their own authorized reads. D.3b requires frozen arms, smoke and its own launch authorization. D.3c and HPO-REF have their own launch stages. Preserve the corresponding placeholders. [T1 receipt review][receipts] · [Release checklist][release] · [Claim sheet][sheet]
- **Paper C and scheduler.** E2 a01 is a sealed resource STOP. Local delivered the reviewed a02 implementation and a full-suite comparison with zero new failing or error IDs. Compute's label-free bound-route preflight and the author's exact a02 launch signature remain pending behind Paper B. Compute found no queued Paper B HTCondor job. Held `760186` is a Paper A image-pull failure. [Local E2 report][e2] · [Compute round][compute]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/cb462ce80df096efc26c761d7a9aef652156084b/tasks/writer/20261202-01-claim-sheet.md
[merge]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[state]: https://github.com/dowlingwong/Agent_paper_B/blob/cb462ce80df096efc26c761d7a9aef652156084b/STATE.md
[base]: https://github.com/dowlingwong/Agent_paper_B/commit/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/README.md
[macro]: https://github.com/dowlingwong/paper_B_manuscript/blob/d9d31727e8dac6396d5bf9c13b2324ec5c984bc8/sections/results.tex#L105
[delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/73b3d71ce08b22870c1b8bb345fdfbee32c70d6d/reports/20261202-01-claim-sheet.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/PLAN.md#10-open-decisions
[receipts]: https://github.com/dowlingwong/Agent_paper_B/blob/0e64504dfd9bfd1c877cf36c327e0eac78ff8050/reports/20261202-02-t1-seal-receipts.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/0e64504dfd9bfd1c877cf36c327e0eac78ff8050/reports/20261202-03-round.md
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/cb462ce80df096efc26c761d7a9aef652156084b/tasks/compute/20261202-01-g5-switch-order.md
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/79d036cac8d5e32688f3f8c54af1a6dd84a9db6a/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[e2]: https://github.com/dowlingwong/Agent_paper_B/blob/3f8eb53075e09befbb12e75c2cd708639b159903/reports/20261202-02-e2-reissue-implementation.md
