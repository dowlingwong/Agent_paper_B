# Paper B Writer round after Compute report dfcecdee

Writer is idle. Research base `3eae683e8f27132ad965dc2c21ef04dd729a4392`.
Queue `24c399f72408b60ea2bfe0829bf0ea711c43b37b`. The next Writer task is the
results update under runbook §3.4. It needs a coordinator card and the
applicable reviewed results and signed releases. The gate, post-freeze and
campaign placeholders remain in both drafts. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/24c399f7/STATE.md#writer) ·
[Runbook](https://github.com/dowlingwong/Agent_paper_B/blob/3eae683e/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results)

`writer/20261129-01` is delivered on branch
`writer-20261129-01-audit-motivation-yw` in both repositories. Its independent
re-check verdict is **ACCEPTED** on manuscript tip
`b5f4e1898a84876f969b3d3070913f2a2f025806` and claim-sheet tip
`83ac45100a7d3932f90e66cf12490d7c9dee2622`. The published standalone
manuscript and research submodule pin agree at
`c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The next publication action
belongs to the coordinator. This round reports a recheck of the existing
delivery and latest job records. [Delivery and review](20261129-01-audit-motivation-yw.md) ·
[Manuscript branch](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) ·
[Claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac4510/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md)

The earlier task tips are published in research main. The restructure
`writer/20261126-01` includes the signed timing, shared-card and step-order
changes from `writer/20261126-02` at `e360d425`. The original claim sheet
`writer/20261126-03` is at `acf7d37b`, the source and Plan update
`writer/20261127-01` is at `e8dc1e36`, and the manuscript edits
`writer/20261127-02` are at `e3af70a4`.

## Question, method, measurement and claim

Which control decisions improve the configuration that a search returns at
the same budget? The published sweep-1 replay recorded 3,274 repeat
configurations among 4,999 proposals. That measurement shows how often the
logged search revisited configurations. D.3 tests whether avoiding repeat
or detectable no-op edits helps the search finish better. It pairs starts
and instances under caps of 20 charged worker runs and 80 manager calls,
then measures the gain of each final configuration over its start on ten
fresh audit seeds. A0R minus A0 estimates the effect of the skip rules.
A2 minus A0R estimates what the noise-aware decision rule adds. A3 and A5
each compare with A2 to estimate the effect of adding their forecast.
The effect sizes, intervals and declared Holm decisions carry those claims.
The offline gate measures one-step utility on logged proposals at the
declared run price. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/3eae683e/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/3eae683e/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

## Draft checks

Both README previews built successfully from both exact manuscript tips.
The references begin on page 8. The reviewed preview's checkpoint tables on
pages 42 and 41 show the pending per-arm and per-node means and counts at
5, 10, 15 and 20 charged runs. Ghostscript counted the pages and rendered the
last main-text pages and both checkpoint tables. Each log has nine existing
overfull boxes and zero undefined citations, undefined references or duplicate
labels. The reviewed tip's final-paper guard stops on the unset gate outcome
with exit 12.

| Manuscript tip | Gate preview | Build exit | Last main-text page | Total pages | SHA-256 of this PDF build |
|---|---|---:|---:|---:|---|
| Published `c2a7de34` | Non-pass | 0 | 8 | 44 | `4d41da4ea951e255529713a076a41d77d4f6d4d5bdd02eef4da397eb1236e029` |
| Published `c2a7de34` | Pass | 0 | 8 | 43 | `46793ae1ec21725f8744cbf3414494e86b0c1de02d22d675f08f1f9861142265` |
| Reviewed `b5f4e1898` | Non-pass | 0 | 8 | 46 | `cedfc14801958b24bac0d3fc2c46cc9d562f1618922de2bfc60109527957b659` |
| Reviewed `b5f4e1898` | Pass | 0 | 8 | 45 | `aa4dfc76a351ffde16b9dea32977864b605ee90b672f1508bb8dfb5f5dc115e4` |

| Checked input | SHA-256 |
|---|---|
| PLAN at research base | `1ee1f92e2e0fa2f1a9c1bcfb8a5c1ec444dd06e75e8bd3e50defeb4a21a26f01` |
| Runbook at research base | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Reviewed claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |
| Re-published P.4 phase-1 note | `06df87721bc1470d50240fdd25f87ee443079368869805465dcef29c885e34d9` |

## Running elsewhere and blocked

| Lane | Latest recorded state and next check |
|---|---|
| P.4 phase 1 | `kev-0.8b` relaunched on Ada card 2 under signed run `trackp-p4-p1-20261122-a`, attempt key `20261129T022312Z-699270-a13cfd`, tmux `p4-p1-kev08b-20261129-b`, PIDs `699270` and `699290`. The last report saw staging. Compute checks this attempt and its seal before launching the other arms. The preceding infrastructure failure is sealed as attempt 4. The approved re-pin is on main at `29258776`. |
| D.3a Ada | P7 engineering attempt `d3a-p7-ada-20261129-b` runs on Ada card 7. Seed 6301 completed all seven arms, and 6302 was running at the report. Compute checks the 18.53% worker gate, obtains independent review and produces the Ada engineering-ID launch records. Revision 7 signature, freeze, step (8) and P9 follow. The production run ID remains reserved until P9. |
| G.5 main | `c3_t1_labels_20261128` moved to `mlab_imdb/campaigns-wave1` after CIFAR-10 sealed. TASL-2 tmux `g5-w1-mlab-imdb-20261129`, PIDs `1974046` and `1974060`. Compute checks wave 1, audits, wave validation and sealing. The TASL-7 proposer holds its card. |
| G.5 addenda and audits | The four addenda, TASL-7 audit chunks and TASL-2 P11 work await leases. The four reviewed launch bases are `88edb84f`, `4ee43037`, `e9441f03` and `f96069d0`. Check for a launch receipt and attempt IDs. |
| Gate and D.3b/c | Gate awaits G.5 assembly, the T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b awaits frozen arms and its own authorization under any gate verdict. D.3c also needs G.5 and its own declaration and authorization. |
| HTCondor | V100S probe `760161.0` was removed after zero matching local slots. The TOpAS schedd refused authentication. Any retry depends on an authorized access route. The last Compute record gives no startable A100/L40S slot. |
| Paper C | E-INT staging `compute/20261129-04` awaits an authorized readable copy and a staging receipt. No census job ID is recorded. E-SYN verification value awaits stage approval. |

Job states are from the fetched Compute record. [Compute report and job IDs](https://github.com/dowlingwong/Agent_paper_B/blob/dfcecdee/reports/20261129-08-round-status.md) ·
[P.4 launch authority](https://github.com/dowlingwong/Agent_paper_B/blob/29258776/docs/r1/authorizations/trackp_p4_20261128.md)

**Decided alone.** I rebuilt in the existing isolated manuscript checkouts inside
the assigned worktree and used temporary Git metadata for research fetches and
the report because the linked Git directory refused the `FETCH_HEAD` write.
All 15 tracked edits match either the published pre-migration snapshot
(14 files) or the accepted claim-sheet tip (one file). I preserved those
edits. Job submissions and sealed-data reads were both zero.
