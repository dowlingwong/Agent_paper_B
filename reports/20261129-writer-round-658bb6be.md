# Paper B Writer round at queue 658bb6be

Writer is idle. The research base is `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a`
and the queue is `658bb6be005eff14b8827787d10d8ebfdd714b92`. All five cards are
delivered and their four task-branch tips are ancestors of published research main.
The restructure includes the shared-card, timing and step-order changes in
`writer/20261126-02`. The 15 modified files in the assigned checkout match the
published research base byte for byte. The standalone manuscript main and the
research submodule both point to `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
This round adds a status report only.
[Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/658bb6be/STATE.md#writer) ·
[Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/c2a7de3456a88605ae3ac6284b33dbe3498c8ae5)

| Task ID | Published task branch and tip in Agent_paper_B | Review on record |
|---|---|---|
| `writer/20261126-01` and `writer/20261126-02` | `writer-20261126-01-manuscript-restructure` at `e360d425752334c56cfaba8ff9499315ca15ea8e` | Tier D re-check ACCEPT WITH MINOR, corrections applied. The title and eight-page trim has no separate verdict. |
| `writer/20261126-03` | `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` | Tier S ACCEPT WITH MINOR, corrections applied. |
| `writer/20261127-01` | `writer-20261127-01-sources-and-27nov-rows` at `e8dc1e36a09b61e9410132f23551064f1661e769` | Tier D ACCEPTED on re-check. |
| `writer/20261127-02` | `writer-20261127-02-codex-manuscript-edits` at `e3af70a495816c3d107f013b9ee2c17593600bae` | Tier D ACCEPTED on re-check. |

## Question, method, measurement and claim

Which decisions improve the configuration a search campaign ends with when
every campaign has the same budget? In the published sweep-1 replay, 3,274 of
4,999 proposals repeated a configuration already evaluated. That count measures
how frequently proposals repeated in that sweep. To measure the effect of
skipping them, D.3 pairs campaigns on the same instances with a budget of 20
charged worker runs and a cap of 80 manager calls. It measures the final
configuration's gain over the start on ten fresh seeds. A0R − A0 measures the
effect of skipping duplicates and detectable no-ops. A2 − A0R measures what the
noise-aware rule adds with those skips in place. A3 − A2 and A5 − A2 measure what
each learned forecast adds to that rule. The paired estimates, intervals and
declared Holm decisions determine which gains the paper can attribute to each
change. The offline gate measures one-step utility on logged proposals at a
declared run price. D.3b requires frozen arms and its own authorization and is
planned under every gate verdict.
[Replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/fc4a504d/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 rev 6](https://github.com/dowlingwong/Agent_paper_B/blob/fc4a504d/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

## Build checks

Both README draft commands ran from the published manuscript commit in a clean
temporary clone with the commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript
confirmed the page counts. Pages 1, 7 and 8 of both previews were rendered and
inspected. References begin on page 8 in both variants.

| Draft preview | latexmk exit | Last main-text page | Total pages |
|---|---:|---:|---:|
| Gate non-pass | 0 | 8 | 44 |
| Gate pass | 0 | 8 | 43 |

Each final draft log has nine existing overfull boxes and zero undefined
references, undefined citations or multiply defined labels. The final-paper
guard stopped at the unset gate switch with exit 12. The draft outcome prose
and placeholder macros remain pending C1 releases, the gate read, audited D.3
estimates and intervals, realized T1 scope and author wording. The appendix's
revision 4 citation placeholder needs the applicable declaration and launch
binding when the results revision is assigned. There is no new review verdict
or Writer STOP this round.

## Running elsewhere, blocked and next

| Lane | Latest record and next check |
|---|---|
| G.5 main | Compute last recorded `c3_t1_labels_20261128`, CIFAR-10 `campaigns-wave2` running from `2178bc6e`. On TASL-2, wrapper PID `1836076`, runner `1836089`, engine `1836414`, tmux `g5-w2-mlab-cifar10-20261128`. TASL-7 proposer PID `3096456`. Compute checks the wave receipt, then audit and seal status. |
| G.5 addenda | The four addenda await the TASL-2 0–7 leases from the main run. Launch bases for Titanic, MetaMaze, ETTh1 and Forest Cover are `88edb84f`, `4ee43037`, `e9441f03` and `f96069d0`. No current launch attempt IDs were reported. |
| P.4 phase 1 | Compute `20261128-25` recorded a protocol STOP for `trackp-p4-p1-20261122-a` (`kev-0.8b`), attempts 1–3 sealed. Attempt 3 `20261128T225623Z-3694013-7631b9` stopped before label read or training. The signed code pin's PLAN bytes differ from published main. Coordinator and author own the amended-pin decision. See Compute report 47 for authority and receipt hashes. |
| D.3a | Frozen rev 6 is on main. Local `20261128-21` delivered the independently accepted desk binding at `dfd3a634`. The full-suite comparison, production manifest and driver corrections, exact-launch P10/P11 and author P9 remain pending. Run ID `d3a-prod-20261128-a` is allocated and unused in the latest ledger. |
| D.3 batch, b and c | HTCondor recheck 7 saw `Start=false` on both candidate routes and created no job ID. Compute recorded the next pool check at or after `2026-11-29T00:16:04Z`. D.3b waits for frozen arms and its authorization. D.3c also waits for G.5 and its own approved declaration and authorization. |
| Gate and Writer | The gate waits for the G.5 label and T1 train/dev releases, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. Writer's next runnable work is the dispatched runbook §3.4 results update. Fill each supported placeholder from its release, rebuild both variants and obtain the required fresh review for coordinator publication. |

[Compute round close](https://github.com/dowlingwong/Agent_paper_B/blob/ba952e6f/reports/20261128-48-round-close.md) ·
[P.4 STOP](https://github.com/dowlingwong/Agent_paper_B/blob/39edf476/reports/20261128-47-p4-protocol-stop-plan-authority.md) ·
[D.3 rev 6 desk binding and production hold](https://github.com/dowlingwong/Agent_paper_B/blob/e5aaf563/reports/20261128-21-d3-step8-rev6.md)

## SHA-256

| Object | SHA-256 |
|---|---|
| PLAN §10 and source | `c5a47d4d94d986b901536e0166031f75d734135bd84e1b51dd1ab3b729ad4aa1` |
| Claim-to-table sheet | `23e9ca0b410c7db1ca46554b9cffbb59f5f6592feef061d56264176ccb6ce9c7` |
| Sweep-1 replay counts | `568c44dd101d57b7efa3b6577a426e4a9dd7a270a6e69a5f7c6eada1e9cb5e85` |
| Frozen D.3 rev 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| G.5 primary authorization | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| P.4 phase-1 authorization | `2e4db121f53f8e725addca1db2404df4ea3c2e600c635992f0b92a37f0962615` |
| Local PDF, gate-not-passed | `4046c38150f3361bac8b6fef3111cdddf6c5addeedaa87158a8e444387f89f2d` |
| Local PDF, gate-passed | `f344091c409b79c02523412fceab6b966bf99800759620bea318dab23b287661` |

Decided alone to use temporary writable Git metadata after the assigned
checkout denied writes to `FETCH_HEAD`, and to rebuild the standalone
manuscript from a clean temporary clone. This round submitted zero jobs and
accessed no sealed partitions.
