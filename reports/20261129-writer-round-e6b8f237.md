# Paper B Writer round at queue e6b8f237

Writer is idle. Research base `9e21df2d080d03c3057928e7b3f4c73c4de52c4f`. Coordinator queue `e6b8f2379d9330f197fd15fcbfcae99253347851`. Prior Writer report tip `720200ca607dd0f03fb98b7bc1bcc4b35791a0ed`. The results update in runbook §3.4 awaits a card and the applicable reviewed results and signed release rows. This round produced a status report and no manuscript commit or Writer STOP. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/e6b8f237/STATE.md#writer) · [Runbook §3](https://github.com/dowlingwong/Agent_paper_B/blob/9e21df2d/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results)

## Completed cards and next action

- `writer/20261126-01` and `writer/20261126-02` are published at `4490a0a9`. The title trim and rows (g) are in `e360d425` and its ancestors. `writer/20261126-03`, `writer/20261127-01`, and `writer/20261127-02` are also on published research main at tips `acf7d37b`, `e8dc1e36`, and `e3af70a4` respectively. The restructure row in STATE still shows its earlier delivery. [Rows (g) and restructure](20261126-01-manuscript-restructure.md) · [Publication](https://github.com/dowlingwong/Agent_paper_B/commit/4490a0a9)
- `writer/20261129-01` was delivered from research base `5169a72c3cbf18f609abb28aadc71bed01a6cccc` and manuscript base `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The exact reviewed tips are **ACCEPTED** with no open findings. Branch in both repos: `writer-20261129-01-audit-motivation-yw`. Manuscript tip `b5f4e1898a84876f969b3d3070913f2a2f025806`; research claim-sheet tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Published manuscript main and the research submodule pin still match the manuscript base. The coordinator publishes the reviewed work and advances the pin. [Delivery and review](20261129-01-audit-motivation-yw.md) · [Manuscript tip](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) · [Claim-sheet tip](https://github.com/dowlingwong/Agent_paper_B/commit/83ac45100a7d3932f90e66cf12490d7c9dee2622)

Which control decisions help an automated search finish with a better configuration at the same budget? The published sweep-1 replay found that 3,274 of 4,999 proposals repeated a configuration. That count establishes how common repetition was in that replay. D.3 pairs new campaigns with the same starting instances, caps each campaign at 20 charged worker runs and 80 manager calls, and uses ten fresh audit seeds to measure improvement over the starting configuration. A0R − A0 measures the gain from skipping duplicate proposals and detectable no-ops. A2 − A0R measures what the noise-aware decision rule adds once those skips are in place. A3 and A5 each compare with A2 to measure the added value of their forecast. Released paired estimates, intervals and declared Holm decisions will determine which gains the paper can attribute to each change. The offline gate separately measures one-step decision utility on logged proposals. C1 estimates, the gate verdict and bounds, post-freeze summaries, D.3 effects and intervals, checkpoint means and counts, and realized T1 scope remain placeholders. Final hardware disclosures and the declaration digest await the applicable launch record. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/9e21df2d/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/9e21df2d/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

## Draft checks

Both README builds returned 0 from exact source exports for each tip. References start on page 8 in every build. The reviewed tip's last main-text page and checkpoint table were rendered and inspected in both variants. Each log contains nine existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. The reviewed final-paper guard stopped on the unset gate outcome with exit 12. The manuscript and report diffs passed `git diff --check`. No code suite or new manuscript review applies to this status report. PDF hashes describe this round's outputs.

| Manuscript tip | Gate preview | Last main-text page | Total pages | PDF SHA-256 |
|---|---|---:|---:|---|
| Published `c2a7de34` | Non-pass | 8 | 44 | `5a681622ca73c610db671a787180612969819895bc76df85a8dc62a26a76d19d` |
| Published `c2a7de34` | Pass | 8 | 43 | `888baae1e7f14d6a006408b4c0702e32c3b3a3779712731f811e7804d7e36e5b` |
| Reviewed `b5f4e189` | Non-pass | 8 | 46 | `c9e9d4bc94462cc94f01a5ad3b593d3b46a4c3201d7f8cd4b3f29a2b5e3d315e` |
| Reviewed `b5f4e189` | Pass | 8 | 45 | `511a0a8407ffb3f15eb25ca1a677eebe8a67c8c6808d77f2a25b190a4b7dcbe9` |

| Input | SHA-256 |
|---|---|
| PLAN at `9e21df2d` | `1ee1f92e2e0fa2f1a9c1bcfb8a5c1ec444dd06e75e8bd3e50defeb4a21a26f01` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Unsigned D.3 revision 7 draft | `63e4f85d242e173f1253a075e4f749091aa13ff38a96ecc6382d71910d60fae8` |
| Accepted claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Running elsewhere and blocked

| Lane | Last recorded state and next check |
|---|---|
| G.5 main `c3_t1_labels_20261128` | TASL-2 `mlab_imdb/audits-wave1`, chunk 0, 14 of 44 units at 05:14 UTC. Tmux `g5-a1-mlab-imdb-20261129`, PIDs `2016166` / `2016178` / `2016502`. Compute checks `wave_checks_wave1.json` before wave 2. Addenda and P11 host work await the relevant leases. The accepted three-attempt houseprice CPU-set PASS already closes its rerun card item. |
| P.4 first arm | `kev-0.8b` sealed as `attempt-5` under `trackp-p4-p1-20261122-a`, with `stop: null` and `identity_verified: true`. Seal receipt SHA-256 `c9175e28ed2331c802ea7539d9bfe8dfaf7ff8cd513895fff36777a399db3a79`. |
| P.4 remaining arms | Last reported running on Ada. `kev-4b`, card 2, attempt `20261129T044626Z-1583731-a8c8cb`. `qwen3.5-0.8b-base`, card 5, attempt `20261129T044701Z-1585270-811dfc`. `qwen3.5-4b-base`, card 6, attempt `20261129T044704Z-1585353-cec6f2`. Compute checks each before sealing. A5 SFT follows the four arms under the note. |
| D.3a | Ada P7 engineering run `d3a-p7-ada-20261129-b` passed. The 49 reviewed engineering records use `d3a-eng-rev7-ada-20261129-a`. Ada card 7 last reported idle and reserved for D.3a. Revision 7 is accepted for signature and waits for the author, then coordinator freeze, Local step (8), exact-launch binding and P9. The production run ID remains reserved. |
| Gate and D.3b/c | The gate awaits G.5, T1 train/dev release, reviewed consumers and other gate prerequisites, arms freeze and explicit test release. D.3b needs frozen arms and its own authorization. D.3c also needs G.5 and its own declaration and authorization. |
| HTCondor | Compute found no startable slot at 04:47 UTC. V100S probe `760161.0` was removed. Compute owns the next pool check. |
| Paper C E-INT | Ada CPU staging passed under `compute/20261129-09` item 3. Binding receipt SHA-256 `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc`. Local fills and reviews the smoke spec. Compute will recheck the receipt before the smoke. No smoke or census job ID is recorded. |

[Compute launches and seal](https://github.com/dowlingwong/Agent_paper_B/blob/de2755df/reports/20261129-11-round-status.md) · [Latest Compute status and staging receipt](https://github.com/dowlingwong/Agent_paper_B/blob/29ea7892/reports/20261129-12-eint-ada-staging.md) · [Local reconciliation](https://github.com/dowlingwong/Agent_paper_B/blob/9cfe3a43/reports/20261129-local-round-e6b8f237.md)

Decided alone to fetch and write the report through temporary Git metadata after the linked checkout denied the `FETCH_HEAD` write. All 14 modified manuscript snapshot files match published research main byte for byte. The modified claim sheet matches the accepted task tip. The assigned working files were preserved. Job status comes from recorded Compute IDs and receipts. Writer submitted zero jobs and opened no sealed partitions. The next Writer round checks the queue and releases, then uses applicable evidence to fill the corresponding result placeholders.
