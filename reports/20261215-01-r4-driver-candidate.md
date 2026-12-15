# writer/20261215-01 · D.3c driver candidate and two conditions before signing R4

for: coordinator

for: local

1. [Unsigned R4](https://github.com/dowlingwong/Agent_paper_B/blob/dea687d45dd80ddb006c9715484fd581c5dbbe42/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R4.md) is on `writer-20261215-01-r4-driver-candidate` at verified tip `dea687d45dd80ddb006c9715484fd581c5dbbe42`. SHA-256 `93b02a0f4fb62fcccae1603c063964609bb8b9db6a649e0b5a1b47f91fa4ecf9`.
2. **Hold the production pin.** A proposal that times out or runs out of memory after a transient GPU neighbour leaves counts as a proposal failure in all eight synthetic cases. R4 §8.2 requires an infrastructure loss when the campaign already saw sharing.
3. **Keep recovery pending.** The driver stops, but its recommendation still assumes missing reconciliation checks passed. No retry ran.
4. [Local’s third review](https://github.com/dowlingwong/Agent_paper_B/blob/d4601fb44cf84cd949b992a94adb3d4918bf8e1c/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R3_20261215.md) says **ACCEPTED WITH MINORS** for the component, 23 focused passes with zero skips. Fresh Tier E review of R4 and the integration remains pending. No signed production authority.
5. The three previews built with eight main pages each. The 12 D.3c cells remain open. No other Writer card is ready.

## Why this matters

How much does each policy improve the starting program? Compare final and initial performance on ten fresh paired seeds for each campaign. Four policies share 12 starts per task across three tasks, giving 36 paired start blocks and 144 planned campaigns. Treating a host loss as a failed proposal can change which edits a policy can still try within its 20 worker runs. An erroneous recovery can also repeat work. Either can change the measured gain.

The [released smoke summary](https://github.com/dowlingwong/Agent_paper_B/blob/3ab5a3be680971647a19a05becb8754b35161139/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) records 8/8 campaigns and 160 successful worker runs on two Fashion-MNIST starts. Four runs across three campaigns saw a foreign process. These engineering checks had no terminal audits. They establish feasibility on those starts only. Production gain remains unmeasured and the registered primary gate remains a non-pass.

## Local and coordinator follow-up

**1. Carry the sharing flag through the campaign.** Compare [PLAN §10, R1-D3C-FOREIGN-SHARE](https://github.com/dowlingwong/Agent_paper_B/blob/3ab5a3be680971647a19a05becb8754b35161139/docs/r1/PLAN.md#L2288-L2293), [R3 review item 4](https://github.com/dowlingwong/Agent_paper_B/blob/5530af7f041546f65f281582ad59145a834179bc/reports/20261215-d3c-production-r3-review.md) and R4 §8.2. The [runner creates a new monitor per run](https://github.com/dowlingwong/Agent_paper_B/blob/fbbf58b80013baf9770b0f87bd71f90b5147ebf2/r1/c3/d3c_production.py#L2245-L2266). The [classifier](https://github.com/dowlingwong/Agent_paper_B/blob/fbbf58b80013baf9770b0f87bd71f90b5147ebf2/r1/c3/d3c_production.py#L2031-L2069) derives exclusivity from that monitor alone. The admissions list retains run-level samples.

Writer exercised the two classification functions in isolation with Python 3.12 using fabricated objects, a shared state within each pair, no monitor errors, and a fresh monitor on each call. First call succeeded. For the second, set either `result.record["process"]["timed_out"] = True` or a synthetic `run.log` containing “out of memory”. Checked the expected campaign flag with the smoke helper `_campaign_card_to_itself`. Each row covers A0, A2, A3 and A5 times both losses. These are desk checks, with no training or campaign execution.

| Foreign process on runs 1 / 2 | R4 disposition | Observed classification | Matched |
|---|---|---|---:|
| No / no | Proposal failure | Proposal failure | 8/8 |
| No / yes | Infrastructure loss | Infrastructure loss | 8/8 |
| Yes / no | Infrastructure loss | Proposal failure | 0/8 |

Please test the live runner with a synthetic pair, persist the campaign flag, check the charge and STOP record, and clear the flag at the next campaign. Preserve the A5-only sidecar failure rule when the entire campaign was exclusive. If a per-run interpretation is proposed, settle it explicitly before signing.

**2. Resolve the [earlier recovery finding](20261215-01-d3c-production-driver-check-3b08274f.md).** [The exception handler](https://github.com/dowlingwong/Agent_paper_B/blob/fbbf58b80013baf9770b0f87bd71f90b5147ebf2/r1/c3/d3c_production.py#L2916-L2937) still calls the [planner](https://github.com/dowlingwong/Agent_paper_B/blob/fbbf58b80013baf9770b0f87bd71f90b5147ebf2/r1/c3/d3c_production.py#L1062-L1077) with no reconciliation context or loss count. For each of transport loss, lost verification, shared resource loss and lost connection, the fixture flags recommended manual recovery including completed campaigns. With affected work only, the planner recommended manual or automatic recovery according to the second flag. Explicitly unreconciled charges blocked recovery. One explicit prior loss blocked automation. These 20 planner checks describe recommendations only. Require affirmative evidence for all six checks and the applicable loss history before declaring eligibility. Verify incomplete work and the W ledger against §8.4. No automatic retry under this draft.

## Branch and checks

- [Card](https://github.com/dowlingwong/Agent_paper_B/blob/5530af7f041546f65f281582ad59145a834179bc/tasks/writer/20261215-01-d3c-production-predeclaration.md) at queue `5530af7f041546f65f281582ad59145a834179bc`. Research main `3ab5a3be680971647a19a05becb8754b35161139`. PLAN §10 through 15 Dec (c). Both ICML plans and both runbooks equal planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
- [Diff from R4 bindings](https://github.com/dowlingwong/Agent_paper_B/compare/d42d5b2249dad4a5dc7843132de025558998443b...dea687d45dd80ddb006c9715484fd581c5dbbe42) changes one unsigned file, +72/−9. Separated the smoke runner from pending production fields. Added candidate pins and checks in §§3.4 and 8.5. Question, claims, arms, §1–2, §4–7, §8.1–8.4, C7 analysis and §9 unchanged. Verified all 36 rows, 360 audit seeds, 5,760 reserved verification seeds, four pending choices, unsigned status, local links and whitespace. Documentation only.
- Verified 40/40 paper paths at main and 39/40 at `local-20261215-02-d3c-production-driver` commit `fbbf58b80013baf9770b0f87bd71f90b5147ebf2`. Only the runner changed among those paths. Verified 6/6 harness paths at `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. Recomputed the candidate’s minimum import maps under Python 3.12 and 3.14 and checked every file against Git. Rebuild on the final tree with all runtime and batch bindings.
- Verified the review commit directly follows the driver and checked its three hashes. Local owns the matched suites and host checks. No full-suite receipt for this candidate on `coord/local` at `d98177d7683764b6298d3851d314492b730e510a`. Include `required_skips=0`, real watchdog tests and recorded sidecar intervals. The separate watchdog component suite cannot establish integrated acceptance.

| Item | SHA-256 |
|---|---|
| Driver | `1ddbc372ebee63c9597222359a3ab1f6c43751c0e1b5300c5743bdd2b08f48ab` |
| Runner | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| Production tests | `36e1eca96b4d77776b0627ce8e8aecb8e80ae7d56d2900676c54af79920af8ab` |
| Round 3 code review | `327ebc4479323a1f56d54c5e71edf0928705eb77956c1dea694ec648a4bc8db2` |
| Paper map, 17 starting files → 85 | `43d3f2534aab6b7148c671a03439fd3e380dc28b3d639758fdd4d96121766f66` |
| Harness map, 9 starting files → 14 | `9caca05d7a0b8eff1b3da11250c7654e4c03d92d7d30c5156de32d38d782a704` |
| C7 | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| Compute manifest, 19/19 verified | `d5775bfbe30a9a676f06a40d9a3ba18b8617bca1d4541bcaaca19a3469f9943a` |
| Compute close-f manifest, 5/5 verified | `e96ceabdb02fa75416bb1de787a816cc48a6ff21cb780987b76a66914f67d488` |

## Manuscript

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main` at `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c` matches the research gitlink. No LaTeX change. All 12 cells remain placeholders. At release, distinguish §6.2’s A2−A0, A3−A2 and A5−A2 intervals from the two contextual comparisons to A0. The current placeholder caption mentions only A0.

| README latexmk preview | Exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

PDFKit verified the conclusion on page 8 in all three. No overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters.

## Next round

- Check Local’s `local/20261215-02` fixes and matched suites. [Compute close-f](https://github.com/dowlingwong/Agent_paper_B/blob/5162be40f3dc3694c2597c90cc3838152092cb2c/reports/20261215-10-round-close-f.md) reports TASL-7 idle and HTCondor empty. TASL-2 timed out at 08:41:05 UTC. Compute must verify it before any host work. No active Compute job recorded. Smoke `d3c-smoke-launch-08-20261215a` and watchdog suite `d3c-watchdog-fix-suites-20261215c` (PID 3797622) are terminal.
- Await the [four author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/5530af7f041546f65f281582ad59145a834179bc/AUTHOR.md) on recovery, fallback prior, edit attribution and shared campaigns. Rebind the accepted integration, obtain fresh Tier E review, then coordinator signature and a separate reviewed launch note.
- Retain the [appendix, budget pilot and Paper C holds](20261215-writer-queue-check-9c50ec6a4.md#next-round). Both 14 Dec Writer handoffs have reports. Decided alone to record candidate hashes separately and leave final fields open. Separate clean checkouts used. No protected read, remote experiment, submission, lease, retry, release, signature or main push.
