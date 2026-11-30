# Independent review of the coordination comparison proposal

- **Task:** `local/20261130-08`
- **Reviewed commit:** `27d9ce6452036931c3981dfb5704ff16b6e3380c`
- **Published base:** `7bfa1c902d9a6054e45117faa1e98e24a88551ed`
- **Proposal SHA-256:** `01855e12023da3acd9383fb62be2d410a987ceb35a26118ba4173a2447b8000d`
- **Verdict:** ACCEPTED for development proposal only (Tier D)

R1 reviewed `2156b4d25b6cf0d4ec935e8c8f3bd1e568ec0329` against the coordinator card and the next-phase runbook §8. R2 resolves the hardware-class and failure-accounting findings. It binds the proposer GPU model within a root and the hardware class within a start/final audit, keeps the paired assignment on infrastructure retry, reports actual infrastructure cost separately from the effective campaign cap, and treats elapsed time as descriptive.

| Check | Finding |
|---|---|
| Arms and design | One serial chain, four independent parallel lanes and four specialist lanes with a shared ledger. The 24 fresh roots provide 24 potential pairs per contrast and 72 campaigns. Within-root order balancing and common initial state, metric, seeds, model and selection rule support the intended comparisons. |
| Shared limits | Each campaign has at most 80 request slots and 20 work charges. Parallel quotas sum to those same limits. Verification reserves four of the 20 charges and uses the same paired-seed opportunity. Planning, synthesis and aggregation are charged to the common request and token limits. The proposal distinguishes equal available budgets from equal realized spend. |
| Arithmetic | 80 × 12,288 = 983,040 input tokens and 80 × 512 = 40,960 output tokens per campaign. Across 72 campaigns, the arithmetic reproduces 5,760 requests, 70,778,880 input tokens, 2,949,120 output tokens and 1,440 worker charges. For 24 roots, four states at ten joint seeds give at most 960 audit runs. This assumes the starting audit is reused within each root on the same audit hardware class. The final spec should make the shared audit class explicit so that these costs remain valid. |
| Audit and attribution | Bound starts and terminal state hashes are audited on fresh paired seeds outside the search and selection views. The proposal reports node-level paired uncertainty, denominators, overlap and measured resource use. The parallel portfolio contrast includes shorter feedback histories and scheduling. The specialist contrast includes both roles and ledger sharing, under the specified budget and coordination cost. A separate factorial design is needed for distinct roles and sharing effects. |
| Readiness | Final model, nodes, seeds, allowed data and exact launch and cost bindings await stage approval under R1-STAGE-APPROVAL. The prose directs a separately approved label-free dry run for time estimates and gives signed Paper B work priority. |

Verified the proposal and relative runbook link at the exact commits, recomputed the stated costs, and passed `git diff --check 7bfa1c902...27d9ce645`. Reviewed only source text and Git metadata. No code changed, no suite comparison was applicable, and no job or sealed partition was opened.
