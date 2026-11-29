# Paper B Writer round at queue a5fbf904

Writer is idle. The research base is `2afd8b21621ab2f4537526fc8529b732bbea574e` and the queue
is `a5fbf9049b105ae57282bfd5b64982d73920fd0d`. The next item is the runbook §3.4 results
update. It awaits a task ID and released results. Both draft builds passed. No new manuscript
branch or review was needed for this status round. The standalone manuscript main and the
research submodule both point to `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
[Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/a5fbf904/STATE.md#writer) ·
[Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/c2a7de3456a88605ae3ac6284b33dbe3498c8ae5)

## Task and worktree check

| Card | Research deliverable branch and tip | Recorded review |
|---|---|---|
| `writer/20261126-01` and `writer/20261126-02` | `writer-20261126-01-manuscript-restructure` at `e360d425752334c56cfaba8ff9499315ca15ea8e` | Tier D re-check ACCEPT WITH MINOR, corrections applied. The title selection and eight-page trim have no separate verdict. |
| `writer/20261126-03` | `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` | Tier S ACCEPT WITH MINOR, corrections applied. |
| `writer/20261127-01` | `writer-20261127-01-sources-and-27nov-rows` at `e8dc1e36a09b61e9410132f23551064f1661e769` | Tier D ACCEPTED on re-check. |
| `writer/20261127-02` | `writer-20261127-02-codex-manuscript-edits` at `e3af70a495816c3d107f013b9ee2c17593600bae` | Tier D ACCEPTED on re-check. |

All four task tips are ancestors of published research main. The restructure includes the
shared-card, timing and step-order changes from `writer/20261126-02`. All 15 modified files
in the assigned worktree match the published research blobs byte for byte. The assigned
worktree was left intact. [Restructure report](20261126-01-manuscript-restructure.md) ·
[Title and trim report](20261127-01-title-and-trim.md)

## Question, method, measurement and claim

At the same budget, which decisions improve the configuration a search campaign ends with?
In the published sweep-1 replay, 3,274 of 4,999 proposals repeated an evaluated configuration.
That count measures how often proposals repeat. To measure what skipping them buys, D.3
pairs campaigns on the same instances, with up to 20 charged worker runs and 80 manager
calls. Ten fresh seeds measure the final configuration's gain over the starting configuration.
A0R minus A0 estimates what skipping duplicates and detectable no-ops adds to the default
keep rule. A2 minus A0R estimates what the noise-aware rule adds with those skips already in
place. A3 and A5 each compare with A2 to estimate what their forecasts add. The paired
estimates, intervals and declared Holm decisions determine which improvements the paper
can attribute to each change. The offline gate tests one-step utility on logged proposals at
a declared run price. D.3b awaits frozen arms and its own authorization under every gate verdict.
[Sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/2afd8b21/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/2afd8b21/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

## Build checks

Both README commands ran from a clean manuscript clone at the published pin, with
`SOURCE_DATE_EPOCH` set to its commit timestamp. Ghostscript counted the pages. The
references heading appears on page 8 in both drafts.

| Draft | latexmk exit | Last main-text page | Total pages | PDF SHA-256 for this build |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 44 | `70362ccf18642dbe1de90c16c47f0d82afddb1cfd3b1d220e20906033b681afa` |
| Gate pass preview | 0 | 8 | 43 | `9b04d0ccda25e998a479aa9d7542bd93102b81a594dbc1bb47266f773352e030` |

Each draft log contains nine existing overfull boxes and no undefined references,
undefined citations or multiply defined labels. The final-paper guard stopped at the
unset gate switch with exit 12. Placeholders still cover C1 rates and intervals, the
gate verdict and bounds, D.3 audited effects and intervals, budget-curve coverage, and
realized T1 scope. The applicable launch record will determine the final declaration
citation. Include released sources and their hashes in the results delivery and get a
fresh review before coordinator publication.

## Running elsewhere and blocked

| Lane | Latest recorded state and next check |
|---|---|
| G.5 main | Compute reports `c3_t1_labels_20261128` on the TASL pair, with CIFAR-10 campaign wave 2 complete and audit wave 2 running. Attempt `mlab_cifar10/audits-wave2/chunk-0/attempt-1`, tmux `g5-a2-mlab-cifar10-20261128`, wrapper/runner/engine PIDs `1876261`/`1876273`/`1876647`. Compute checks this receipt, then wave checks, `seal-node` and `seal-run` from `2178bc6e`. |
| G.5 addenda | Await TASL-2 CPU sets and the TASL-7 server lease. No attempts are recorded. Published launch bases are Titanic `88edb84f`, MetaMaze `4ee43037`, ETTh1 `e9441f03` and Forest Cover `f96069d0`. |
| D.3a | Compute's revision 6 production records were independently accepted at `6c4bb1ab`. Local then reported a STOP because the pre-P9 engineering records carry the reserved ID `d3a-prod-20261128-a` under R1-D3A-RUNID-HOLD. Compute reports zero production chunks. Coordinator and Local must resolve the binding, run exact-pin P10/P11 and obtain author P9. |
| D.3 batch, b and c | Prior HTCondor job `760158.0` left the queue. Compute's last recheck saw `Start=false` on both approved routes. No replacement job ID is recorded. Compute's next pool check is due at or after 00:16:04 UTC. D.3b awaits frozen arms and its authorization. D.3c also awaits G.5 and its own declaration and authorization. |
| P.4 phase 1 | `trackp-p4-p1-20261122-a` stopped at the signed pin's PLAN guard before label read or training. Attempts 1–3 are sealed, including `20261128T225623Z-3694013-7631b9`. Next is `local/20261129-02`, then the label-free Ada preflight `compute/20261129-03` and a single re-sign of the note and spec. |
| Paper C E-INT | Ada staging needs an authorized readable data copy or account. No job ID is recorded. |
| Gate and manuscript | The gate awaits G.5 completion, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. On dispatch, Writer will insert only released results and rebuild both drafts. |

[Latest Compute round](https://github.com/dowlingwong/Agent_paper_B/blob/a470a665/reports/20261129-02-round-status.md) ·
[Local D.3a binding STOP](https://github.com/dowlingwong/Agent_paper_B/blob/348ac188/reports/20261129-03-d3a-runid-hold.md) ·
[Signed PLAN rows](https://github.com/dowlingwong/Agent_paper_B/blob/2afd8b21/docs/r1/PLAN.md#29-november-2026-a--p4-data-authority-check-fix-d3a-run-id-author)

## Research source SHA-256

| Object | SHA-256 |
|---|---|
| PLAN.md | `fddf834b8dba8ae7a45d64ef0ea6702efc93a21bd4862cc39b05e1afb2b53554` |
| Frozen D.3 revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Claim-to-table sheet | `23e9ca0b410c7db1ca46554b9cffbb59f5f6592feef061d56264176ccb6ce9c7` |
| Sweep-1 replay counts | `568c44dd101d57b7efa3b6577a426e4a9dd7a270a6e69a5f7c6eada1e9cb5e85` |

Decided alone to use temporary Git metadata for fetch and reporting after the shared
`FETCH_HEAD` denied writes, and to verify the builds in a clean temporary manuscript clone.
This round submitted zero jobs and opened no sealed partitions.
