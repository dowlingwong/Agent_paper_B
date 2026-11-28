# Paper B Writer round at queue 1a286fa6

Writer has no runnable card. The research base is
`fd7e98f37cf05a89baae20d1d84756753d24cf7e`, the queue is
`1a286fa671ecc4267fc8421cf68e4c982870bb3a`, and the prior report tip is
`d906e396913463aebdae6bc69ee7156febcddb32`. The first pending assignment is the
results update in runbook §3.4. It awaits released evidence and a task ID from
the coordinator. The standalone manuscript main and the research submodule
both point to `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
[Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/1a286fa6/STATE.md#writer) ·
[Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/c2a7de3456a88605ae3ac6284b33dbe3498c8ae5)

## Delivered cards

All four task tips are ancestors of published research main. The restructure includes
the shared-card, timing and step-order edits from `writer/20261126-02`. All 15 modified
files in the assigned worktree match the published blobs. The existing edits were preserved.

| Task ID | Published task branch and tip in Agent_paper_B | Recorded review |
|---|---|---|
| `writer/20261126-01` and `writer/20261126-02` | `writer-20261126-01-manuscript-restructure` at `e360d425752334c56cfaba8ff9499315ca15ea8e` | Tier D re-check ACCEPT WITH MINOR, corrections applied. There is no separate verdict for the subsequent title selection and eight-page trim. |
| `writer/20261126-03` | `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` | Tier S ACCEPT WITH MINOR, corrections applied. |
| `writer/20261127-01` | `writer-20261127-01-sources-and-27nov-rows` at `e8dc1e36a09b61e9410132f23551064f1661e769` | Tier D ACCEPTED on re-check. |
| `writer/20261127-02` | `writer-20261127-02-codex-manuscript-edits` at `e3af70a495816c3d107f013b9ee2c17593600bae` | Tier D ACCEPTED on re-check. |

[Prior Writer verification](20261129-writer-round-658bb6be.md)

## Question, method, measurement and claim

At equal budgets, which decisions improve the configuration a search campaign ends
with, and by how much? The sweep-1 replay counted 3,274 repeat proposals among 4,999
proposals. That measures how often proposals repeat. D.3 measures the effect of
skipping repeats and detectable no-ops by pairing campaigns on the same instances
under a budget of 20 charged worker runs and a cap of 80 manager calls. Ten fresh
seeds measure how much the final configuration improves on the starting one.
A0R minus A0 estimates the gain from skipping under the default keep rule. A2 minus
A0R estimates the gain from adding the noise-aware rule with those skips in place.
A3 and A5 each compare against A2 to estimate what their forecasts add. The
paired estimates, intervals and declared Holm decisions determine which gains
can be attributed to each change. The offline gate separately tests one-step
utility on logged proposals at the declared run price. D.3b still requires
frozen arms and its own authorization under every gate verdict.
[Sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/fd7e98f3/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/fd7e98f3/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

## Build checks

Both README draft commands ran from a clean clone at the published manuscript
commit with `SOURCE_DATE_EPOCH` set to its commit timestamp. Ghostscript counted
the pages. Pages 1, 7 and 8 of both drafts were rendered and inspected. References
begin on page 8 in both variants.

| Draft | latexmk exit | Last main-text page | Total pages | PDF SHA-256 for this build |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 44 | `0d2ddbfe664b0f488c2833254c78436baeea8828ac37fedc25511383ddc44a86` |
| Gate pass preview | 0 | 8 | 43 | `ef0ff2f0808a5e94a38d5a538d4b2b4f5193db7725a84e6eaa25d2a08f374e14` |

Each final draft log has nine existing overfull boxes and zero undefined
references, undefined citations or multiply defined labels. The final-paper
build exited 12 at the unset gate switch as expected. C1 rates and intervals,
the gate verdict and bounds, audited D.3 outcomes and budget coverage, realized
T1 scope and final author wording remain pending. The SGM citation's author
field and the anonymous companion reference also remain open. The results
card should bind the appendix declaration citation to the applicable launch
record. This round has no new manuscript branch, review verdict or Writer STOP.

## Running elsewhere, blocked and next

| Lane | Latest published record and next check |
|---|---|
| G.5 main | Compute last recorded `c3_t1_labels_20261128`, CIFAR-10 `campaigns-wave2` from `2178bc6e`. On TASL-2, wrapper PID `1836076`, runner `1836089`, engine `1836414`, tmux `g5-w2-mlab-cifar10-20261128`. The TASL-7 proposer PID was `3096456`. Compute checks the wave receipt, `audits-wave2`, `seal-node` and `seal-run`. |
| G.5 addenda | The four addenda await the TASL-2 CPUs 0–7 leases. No addendum attempt ID is in the current reports. Launch bases are Titanic `88edb84f`, MetaMaze `4ee43037`, ETTh1 `e9441f03` and Forest Cover `f96069d0`. |
| P.4 phase 1 | The signed pin's PLAN check stopped `trackp-p4-p1-20261122-a` before label read or training. Attempts 1–3 are sealed, including attempt 3 `20261128T225623Z-3694013-7631b9`. R1-P4-GUARD-FIX now routes `local/20261129-02` for the scoped fix and tier-E review, then `compute/20261129-03` for the Ada label-free preflight. The spec and note are re-signed once those checks pass. |
| D.3a | Step (8) and the draft note rebind are published at `fd7e98f3`, with tier-E ACCEPTED at `dfd3a634`. `compute/20261129-01` owns the revision 6 production records and review. Local then checks P10/P11 on the exact launch commit and the author signs P9. R1-D3A-RUNID-HOLD keeps `d3a-prod-20261128-a` unused until P9. |
| D.3 batch, b and c | Prior HTCondor job `760158.0` left the queue. Recheck 7 saw `Start=false` on both approved batch routes and recorded no new job ID. Its next check was due at or after `2026-11-29T00:16:04Z`. D.3b awaits frozen arms and its authorization. D.3c also awaits G.5 and its own declaration and authorization. |
| Gate and Writer | The gate waits for G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. On dispatch, Writer fills placeholders from the cited releases, rebuilds both variants and obtains fresh review for coordinator publication. |

[Compute round close](https://github.com/dowlingwong/Agent_paper_B/blob/ba952e6f/reports/20261128-48-round-close.md) ·
[P.4 protocol STOP](https://github.com/dowlingwong/Agent_paper_B/blob/39edf476/reports/20261128-47-p4-protocol-stop-plan-authority.md) ·
[Local round close](https://github.com/dowlingwong/Agent_paper_B/blob/350fd02e/reports/20261129-local-round-17948390.md) ·
[Signed PLAN rows](https://github.com/dowlingwong/Agent_paper_B/blob/fd7e98f3/docs/r1/PLAN.md#29-november-2026-a--p4-data-authority-check-fix-d3a-run-id-author)

## Research source SHA-256

| Object | SHA-256 |
|---|---|
| PLAN.md | `fddf834b8dba8ae7a45d64ef0ea6702efc93a21bd4862cc39b05e1afb2b53554` |
| Frozen D.3 revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Unsigned D.3a authorization draft | `67b669d8ce4ff81391c1ac70442300a11219c51c0ab40063e48224ea10890331` |
| Claim-to-table sheet | `23e9ca0b410c7db1ca46554b9cffbb59f5f6592feef061d56264176ccb6ce9c7` |
| Sweep-1 replay counts | `568c44dd101d57b7efa3b6577a426e4a9dd7a270a6e69a5f7c6eada1e9cb5e85` |

Decided alone to use a temporary Git repository for the fetch and report after
the shared `FETCH_HEAD` rejected writes, and to run verification builds from
a clean manuscript clone. This round submitted zero jobs and opened no sealed partitions.
