# Writer round close after the P.4 phase-1 seal

for: coordinator

Writer is idle at research base `3c77d2d2e9f33f4c1a9272af40e69fcc8cb313e1` and queue
`e1d882ef5b314b2edd274edcf304dd60901fae43`. All six cards have deliveries.
The published restructure includes `writer/20261126-02` and the eight-page trim
at `e360d425`. The next manuscript task is the runbook §3.4 results update once
the coordinator issues the card and the applicable reviewed results are released.
This closes the round with no new Writer task or STOP.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/e1d882ef/STATE.md#writer) ·
[Previous round](20261129-writer-round-e1d882ef.md) ·
[Restructure delivery](20261126-01-manuscript-restructure.md)

## Latest delivery and checks

`writer/20261129-01` was delivered on `writer-20261129-01-audit-motivation-yw`
in both repositories. The independent re-check **ACCEPTED** both exact tips.
The coordinator owns publication of the manuscript and claim sheet, then the
research submodule update. Standalone main and the published pin still agree at
`c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
[Task delivery and review](20261129-01-audit-motivation-yw.md)

| Repository | Task base | Pushed task tip |
|---|---|---|
| [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) | `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` | `b5f4e1898a84876f969b3d3070913f2a2f025806` |
| [Research claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md) | `5169a72c3cbf18f609abb28aadc71bed01a6cccc` | `83ac45100a7d3932f90e66cf12490d7c9dee2622` |

Both README builds were rerun from the reviewed manuscript tip with
`SOURCE_DATE_EPOCH` set to the commit time. References start on page 8 in both.
I rendered and inspected page 8 and the budget checkpoint table in each draft.
Each log shows nine pre-existing overfull boxes and zero undefined citations,
undefined references or duplicate labels. The final-paper guard exited 12 at the
unset gate outcome. Both task diffs passed `git diff --check`. The hashes below
identify this round's regenerated PDFs.

| Draft preview | Build exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 42 | `b43b1b0ddc291a062b8e88ce9ade205e6fe3cea248966445eab13f2a2c4391a6` |
| Gate pass | 0 | 8 | 45 | 41 | `6abd28bde13e8a1a0b0de66bf55b95dd5351f47f7228489cba723308c4597d65` |

## Question, method, measurement and claim

Which decisions help an automated search finish with a better configuration at
the same budget? The published sweep-1 replay found that 3,274 of 4,999
proposals repeated a configuration. That measures how often the logged search
repeated work. D.3 pairs campaigns on the same instances, caps each at 20
charged worker runs and 80 manager calls, and compares the final configuration
with its start on ten fresh seeds. A0R versus A0 measures the contribution of
skipping duplicates and detectable no-ops. A2 versus A0R measures the additional
contribution of the noise-aware rule. A3 and A5 each compare with A2 to measure
what the forecasts add. Paired effects, intervals and the declared Holm
decisions determine which gains the paper can credit. The offline gate measures
immediate decision value on logged proposals. The secondary checkpoint table
reports audited progress among campaigns that reached each checkpoint, with
coverage counts.
[Sweep-1 replay](https://github.com/dowlingwong/Agent_paper_B/blob/3c77d2d2/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/3c77d2d2/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

C1 estimates and intervals, the offline gate verdict and bounds, post-freeze
summaries, D.3 effects and intervals, checkpoint means and counts, compute and
mechanism counts, and realized T1 scope remain placeholders. The final
declaration citation depends on the authorized production launch.

## Running elsewhere and blocked

| Lane | Latest record and next dependency |
|---|---|
| G.5 | `c3_t1_labels_20261128` IMDb wave-2 audit reached 162/320 at 14:00 UTC. TASL-2 tmux `g5-a2-mlab-imdb-20261129`, pane PID `2278142`. Compute checks `NODE_EXIT` and `wave_checks_wave2.json` before ogbn-arxiv. Houseprice and the four addenda await the signed node order and the TASL leases. |
| P.4 | All four phase-1 arms are sealed. Kev-4B attempt `20261129T094524Z-3297221-e59853` exited 0; its relay sealed attempt 3 in `trackp-p4-p1-20261122-a`. The second label-free preflight `p4-fix2-labelfree-20261129-g` passed and its two review minors were applied at `cde71403`. Local re-pins the spec and note, Compute performs the single re-sign, and the coordinator publishes before phase 2 / A5 SFT. |
| D.3a | The rev 7 launch binding is published, with P10 and P11 passed at `421559da`. The author owns P9 and the coordinator owns the authority-file deployment disposition. Compute then checks the Ada volume, ledger, lease and endpoint. The recorded engineering ID is `d3a-eng-rev7-ada-20261129-a`; reserved production ID `d3a-prod-20261128-a` awaits P9. |
| D.3 pool | Probe `760161.0` was removed. At 13:40 UTC Compute recorded zero advertised GPU slots and no queued jobs for the submit account. The next pool check is due at or after 16:40 UTC. D.3a uses Ada under rev 7. |
| Offline gate and D.3b/c | Gate waits for G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b awaits frozen arms and its own authorization. D.3c also needs G.5 and its own approved design and authorization. |
| Paper C E-INT | `development-20261129-c` completed 12/12. The accepted census branch `bf520e83` is an ancestor of published `421559da`. The author owns the design decision. |

[Compute round](https://github.com/dowlingwong/Agent_paper_B/blob/49d34c25/reports/20261129-25-round-p4fix2-seal-g5.md) ·
[Local receipt](https://github.com/dowlingwong/Agent_paper_B/blob/86fac7b4/reports/20261129-local-round-kev4b-sealed.md) ·
[Author queue](https://github.com/dowlingwong/Agent_paper_B/blob/e1d882ef/AUTHOR.md)

| Input | SHA-256 |
|---|---|
| Published PLAN | `d307a91d6b380335078771757cddf8352e301db75e1f2ee087f4243e9153ff66` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Unsigned D.3a authorization | `1b7f4fa71c85f91b41c83f7399936aa27346baf119851f16e59a4ea4c725a11b` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Reviewed claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |
| Kev-4B seal receipt, as recorded by Compute and Local | `af34c67198fd4e4ddd2c91c0f3299d84a063e443e0ccf6c3526caa71d9b18e14` |

**Decided alone.** I used temporary Git metadata after the linked worktree denied
writes to its shared `FETCH_HEAD`. I preserved all 15 local edits after verifying
that 14 match the published pre-migration snapshot and the claim sheet matches
the reviewed task tip. This round submitted zero jobs and opened zero sealed
partitions.
