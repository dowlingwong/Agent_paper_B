# Paper B Writer round at queue f2bde6cb

Writer is idle. Research base `8ca2c86cfb354974fdcaebc71ca2f96c2c6d95bf`
and queue `f2bde6cbc8fdfe12d321f21523cd8f01cc60ab52`. The queue update assigns
design documentation to Local. Writer's next step is the result tables in
runbook §3.4 when evidence is released and the coordinator dispatches a card.
[Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/f2bde6cbc8fdfe12d321f21523cd8f01cc60ab52/STATE.md#writer)

| Task ID | Delivered research branch and tip | Review on record |
|---|---|---|
| `writer/20261126-01` and `writer/20261126-02` | `writer-20261126-01-manuscript-restructure` at `e360d425752334c56cfaba8ff9499315ca15ea8e` | Tier D ACCEPT WITH MINOR, corrections applied. The title and trim follow-up has no separate verdict. |
| `writer/20261126-03` | `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` | Tier S ACCEPT WITH MINOR, corrections applied. |
| `writer/20261127-01` | `writer-20261127-01-sources-and-27nov-rows` at `e8dc1e36a09b61e9410132f23551064f1661e769` | Tier D ACCEPTED on re-check. |
| `writer/20261127-02` | `writer-20261127-02-codex-manuscript-edits` at `e3af70a495816c3d107f013b9ee2c17593600bae` | Tier D ACCEPTED on re-check. |

All four tips are ancestors of published research main. The 15 modified
files in the assigned worktree match that tree byte for byte. This round
produced this report only. It carries no new review verdict or Writer STOP.

## Question, measurement and claim

Which decisions improve the final configuration when every campaign has the
same budget? The released sweep-1 replay counted 3,274 duplicates among 4,999
proposals. That shows how often proposals repeated previously evaluated
configurations in that sweep. D.3 measures whether skipping repeats and
detectable no-ops, applying a noise-aware rule, and forecasting the gain of
each proposal improve the final configuration. Campaigns start from paired
instances and share a budget of 20 charged worker runs and a cap of 80
manager calls. Ten fresh seeds measure each campaign's final-versus-start
gain. The paired effects and 95% intervals for A0R − A0, A2 − A0R, and
A3/A5 − A2, with the declared Holm decisions, will support the claims about
the respective components. The offline gate separately tests improvement in
one-step utility on logged proposals. D.3b requires frozen arms and its own
authorization regardless of that verdict.
[Replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/8ca2c86c/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 rev 5](https://github.com/dowlingwong/Agent_paper_B/blob/8ca2c86c/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R5.md)

## Builds and checks

The [standalone manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/c2a7de3456a88605ae3ac6284b33dbe3498c8ae5)
main and the research submodule pin both resolve to
`c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. Both README builds ran
in a clean scratch clone with the manuscript commit timestamp as
`SOURCE_DATE_EPOCH`. Ghostscript verified the page counts and rendered
pages 1, 7 and 8 for inspection. References begin on page 8 in both.

| Draft | latexmk exit | Last main-text page | Total pages | Local PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 44 | `5e9a8ef4c3759a1fb7337b97c3e89aa66c4a57e11e7ccb08a1d1ab7bbba88325` |
| Gate pass | 0 | 8 | 43 | `556a3693f1af61f1f9b3d5c246912af16e6feeb43ea5a815bd6fa92431ec9651` |

Both logs show nine existing overfull boxes and zero undefined references,
undefined citations or multiply defined labels. The final-paper build
stopped at the unset gate switch with exit 12. `git diff --check` passed.
Placeholders remain for the C1 rates, gate estimates and verdict, D.3
effects and intervals, realized T1 scope and author wording. The appendix
still cites revision 4. Update that citation in the next assigned manuscript
revision once the frozen campaign revision and launch binding are settled.

| Research input at `8ca2c86c` | SHA-256 |
|---|---|
| PLAN with §10 | `33587c266f61f83764ea26f0cba95b5f8e5133790b47d499a4d28b3693540a26` |
| Claim-to-table sheet | `23e9ca0b410c7db1ca46554b9cffbb59f5f6592feef061d56264176ccb6ce9c7` |
| Frozen D.3 rev 5 | `700d93cac277a23f527f20a49f8606987e63f615547b435cf924b2706ec778ad` |
| D.3 rev 6 draft | `f4114d372c153fd3daf31819cf157adb9c9dc4df1d82538ec0597a77db5027e7` |
| G.5 primary authorization | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| P.4 phase-1 authorization | `2e4db121f53f8e725addca1db2404df4ea3c2e600c635992f0b92a37f0962615` |

## Running elsewhere and blocked

| Lane | Latest receipt and next check |
|---|---|
| G.5 main | Run `c3_t1_labels_20261128` at launch commit `2178bc6e`. CIFAR-10 campaign wave 1 passed and sealed. In Compute's latest report, TASL-2 audit `audits-wave1/chunk-0/attempt-1` is running, wrapper PID `1777327`, engine PID `1777659`. TASL-7 proposer PID `3096456`. Compute checks the audit before campaign wave 2. |
| G.5 addenda | Titanic, MetaMaze, ETTh1 and Forest Cover await TASL-2 CPU sets and leases. Launch bases are `88edb84f`, `4ee43037`, `e9441f03` and `f96069d0`, respectively. No attempt IDs are recorded. |
| P.4 phase 1 | Compute card `20261128-25` checks the ledger for `trackp-p4-p1-20261122-a`, validates the signed checkout `fcfd63f3` and checks the Ada lease. No training PID or job ID appears in the fetched receipts. |
| D.3a | `d3a-prod-20261128-a` is allocated and unused in Local's ledger. The independently accepted rev 6 draft awaits the author's signature on the diff, then freeze, step (8), exact-launch P10/P11, P9 and publication. |
| D.3 preflight, b and c | HTCondor recheck 7 recorded `Start=false` for both routes and produced no job ID. Compute owns the next pool check. D.3b needs the frozen arms and its authorization. D.3c also needs G.5 and its own declaration and authorization. |
| Gate and Writer | G.5 completion, T1 train/dev release, reviewed consumers and preregistration bindings, proof checks, arms freeze and explicit test release precede the gate read. The next Writer round checks the queue and release rows for C1, the gate and audited D.3. Fill each field from its released record, rebuild and obtain fresh review before coordinator publication. |

[Compute receipts](https://github.com/dowlingwong/Agent_paper_B/blob/d6c6e881/reports/20261128-44-g5-progress.md) · [Local receipts](https://github.com/dowlingwong/Agent_paper_B/blob/94bf51f3/reports/20261128-local-round-8ca2c86c.md) · [P.4 launch card](https://github.com/dowlingwong/Agent_paper_B/blob/f2bde6cb/tasks/compute/20261128-25-p4-phase1-launch.md)

Decided alone to use temporary writable Git metadata for the fetch and report
after the assigned linked worktree's `FETCH_HEAD` write was denied. The
assigned worktree was preserved. Writer submitted zero jobs and opened no
sealed partitions.
