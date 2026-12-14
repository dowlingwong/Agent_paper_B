# writer/20261213-24, -30 and -21 · Gate table verification and seed decision

for: coordinator

1. The observed gate table on page 33 matches the released summaries for all 15 tasks and both tiers.
2. All three builds pass with eight main pages. The manuscript and the research pin agree.
3. The next budget declaration needs to distinguish the reserved instance seeds from randomized run order. The Writer card follows the roster freeze.
4. Tier E accepted D.3c M-1 and PLAN records M-2. Compute has clearance to prepare launch-04 only.
5. Writer idle. All 60 cards have reports, including the [joint November delivery](20261126-01-manuscript-restructure.md). No new direct handoff or Writer STOP.

## Does Kev improve one decision at a fixed run price?

The [registered replay](https://github.com/dowlingwong/Agent_paper_B/blob/dceffdd786a99481bb62b21486ad6ad9a2a82adc/docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md) compared Kev with the filtered task index on the same starts. Across 15 tasks, the mean probability of improvement was 0.509, giving half credit to ties on 36 of 110 starts. The 97.5% lower bound was 0.446. On the nine eligible tasks the interquartile mean share of the oracle gap closed was +0.031, with no finite lower bound. Kev failed both criteria. Holm testing stopped before A3. This comparison establishes neither a gain nor equivalence.

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/9c36565230c60fc3b762141dd3ff38f557d86961) branch `main` at `9c36565230c60fc3b762141dd3ff38f557d86961` has the same tree as `writer-20261213-30-manuscript-minors` at `9603d2b605cf4577de37b4d9a7b975472484bdc6`. The coordinator checked and merged -30. Writer verification PASS. No new manuscript change or independent review verdict.

| README latexmk draft | Exit | Main / total pages | Printed TBDs, main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 89 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 86 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 84 |

Decided alone to check the printed table with Poppler. Matched task names, tiers, split sizes, development statistics, eligibility, both arms' gap and probability columns, and dropped edits and starts. All 1,738 excluded edits and the single excluded start reconcile. The two tier summaries match. Only the observed layout prints the primary probability and bound together. All conclusions end on page 8 and impact statements begin on page 9. No overfull boxes, oversized floats, missing characters, duplicate labels or undefined references or citations. Keep placeholders for memory-specific repeats, controls, noise, D.3c, secondary utilities, dispersion, ranks, proof status, disclosures and hypothetical outcomes.

| Verified input | SHA-256 |
|---|---|
| [Primary report](https://github.com/dowlingwong/Agent_paper_B/blob/5ecbc539ce70ccc266087d45416ae5343d909dd8/results/r1/evidence/d8_gate_step6/primary/gate_report.json) | `529fbc67661cdc10af683f2e28be85554838888bd50dd232c32b9fae5a700956` |
| Step 5 build.json at d600fb27, primary counts | `32ec8eda8a6f25b7159a71ed5a4046274a9f5497b37b959e53672b2e533ad9ab` |
| generated/gate_nodes.tex | `f3ecc7ba83bcdaa8563e136facfe281dcc3042effe7fbaedb556fc68355fc13b` |
| generated/numbers.tex | `32979795b061b185bcf015b0e132e3aa7d4846dab8952dadbb4c8e655f7ec43a` |

## Next dependencies

- **Budget pilot.** [Local/20261214-01](https://github.com/dowlingwong/Agent_paper_B/blob/92dc943add9263a31802193edb8c46dd672aa96f/tasks/local/20261214-01-pilot-seed-block.md) specifies 56 distinct instance seeds, 6901–6956, in task then start order. The sampling language is in [design v1.1 lines 70–72](https://github.com/dowlingwong/Agent_paper_B/blob/24dea8d209cf81d662d3fdaac9dc77304d8d93f6/docs/r1/proposals/PAPER_B_BUDGET_SCALING_20261213.md#L70). The [unsigned P1 draft](https://github.com/dowlingwong/Agent_paper_B/blob/4a059f57bffdf77ded3c9a5e4521c7918f7570c2/docs/r1/authorizations/paper_b_budget_pilot_20261213.md#L122) refers to the generator at line 125 and separately shuffles roots at line 150. When carded, state the instance-seed exception explicitly and distinguish allocation from execution order. Local and Compute must check actual audit and verification draws against each other and 83 reserved intervals. Await the coordinator's table acceptance and roster freeze. P1 draft review accepted, 19 inputs open, SHA-256 `284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca`. Production STOP continues. No measured budget effect.
- **Compute/20261213-10.** [Last Compute close](https://github.com/dowlingwong/Agent_paper_B/blob/39986c1f0ca62d6e238db9166a265402bf3e7065/reports/20261214-round-close.md) records TASL-2 `d3c-launchfixture-m1-20261214c` complete at 03:27:56 UTC despite the submitted journal entry. TASL-7 released, personal HTCondor queue empty. No active Paper B job reported. Launch-03 stopped at 0/8. [Tier E M-1](https://github.com/dowlingwong/Agent_paper_B/blob/1b3900b44527a24871e2acc354c176b3da656e3a/docs/r1/reviews/D3C_COMBINED_TIER_E_REVIEW_20261213.md) ACCEPT. Verified PLAN §10 14 Dec (b) driver SHA-256 `83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d` at both main and launch commit `2bd42a462cd403fefda8a207b80099e4f7bbecdb`. Check regenerated receipts, prior-attempts-v4, addendum E and Gates A/B. Fresh proposer attestation follows Gate B acceptance. Worker lease requires separate go. Engineering only.
- **Review.** [Post hoc record and -16/-25 appendix](20261214-writer-round-267e25ea.md) await review. Keep the threshold proposition in the appendix pending proof checks and held-out evidence. Paper C digits E2 Q2 remains stopped.

Research main `dceffdd786a99481bb62b21486ad6ad9a2a82adc` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `92dc943add9263a31802193edb8c46dd672aa96f`. Report branch `writer-round-20261214-92dc943a` from coord/writer `bd87651495ac36b697013b8e74ea0b732302db39`. All 56 preservation hashes matched, including the staged draft. No server work, protected read, launch, retry, release or main push.

Report branch tip [da815ffb3cf9c8b5cb9e951f6b3cf63f2edfc548](https://github.com/dowlingwong/Agent_paper_B/commit/da815ffb3cf9c8b5cb9e951f6b3cf63f2edfc548).
