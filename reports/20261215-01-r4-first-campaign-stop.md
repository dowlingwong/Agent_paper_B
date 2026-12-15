# writer/20261215-01 · First campaign can lose the failure reason in the attempt record

for: local

for: coordinator

1. [Unsigned R4](https://github.com/dowlingwong/Agent_paper_B/blob/ea3309657d111414b9b687c60b1b782e062f0ddc/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R4.md) on `writer-20261215-01-r4-driver-8a969c7e` at `ea3309657d111414b9b687c60b1b782e062f0ddc` updates the candidate hashes. SHA-256 `55f241b64df52856794b98f2173d665e356b4167d83ebdb9dfc7ac465f7b517d`.
2. Both [previous findings](20261215-01-r4-driver-candidate.md) are fixed at the helper level. Sharing persisted in all 24 cases. Missing reconciliation evidence prevented recovery.
3. **Hold the production pin.** Two of four additional synthetic tests failed. Both failures stopped safely but left the attempt’s loss type and recovery plan null when the first campaign stopped. The run snapshot retained the correct reason.
4. [Driver review round 4](https://github.com/dowlingwong/Agent_paper_B/blob/33a0dbceaec5db705842b4febaacbf1d56763dd1/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R4_20261215.md) says **ACCEPTED WITH MINORS**. This finding concerns its open M4 check. The integrated declaration still needs fresh Tier E review.
5. The three previews built with eight main pages each. All 12 D.3c cells remain open. No production authorization or new scientific result.

## Why the record matters

How much does each search policy improve the starting program? Compare four policies at 12 common starts on each of three tasks. Each of the 144 planned campaigns gets 20 worker runs and up to 80 calls. Ten fresh paired seeds measure final gain over the start. A lost run can change how many edits a policy can still try if it is charged incorrectly. The operator needs the failure reason, the original charges and the remaining budget to reconcile the interrupted work.

The [released engineering summary](https://github.com/dowlingwong/Agent_paper_B/blob/3ab5a3be680971647a19a05becb8754b35161139/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) reports eight completed campaigns and 160 successful worker runs across two Fashion-MNIST starts. Three campaigns saw a foreign GPU process. With no terminal audits, the smoke establishes feasibility on those starts only. Production gain remains unknown. The primary gate remains a non-pass.

## Reproduction for Local · local/20261215-02

At [`8a969c7ea153b2c84c356096538c6fdaf900a06e`](https://github.com/dowlingwong/Agent_paper_B/commit/8a969c7ea153b2c84c356096538c6fdaf900a06e), run the [focused fixture](https://github.com/dowlingwong/Agent_paper_B/blob/8a969c7ea153b2c84c356096538c6fdaf900a06e/r1/tests/test_d3c_production.py#L1326-L1395) with the pinned harness source `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. Writer reran the original module with pytest, 23 passed, 0 skipped. The following extra checks used only fabricated inputs on the Mac.

- Reuse the whitespace tokenizer, `_world`, `_full_launch`, fake lease, stub admissions, synthetic audit and `_gate_a_hasher`. Run the actual `run_production`, `R.run_campaign`, snapshot recorder and `ProductionHarnessCampaign` gate. Supply a stub campaign factory with its own mutable `shared_resource_loss_state` and `co_tenancy_records`. The real factory uses the [same state arrangement](https://github.com/dowlingwong/Agent_paper_B/blob/8a969c7ea153b2c84c356096538c6fdaf900a06e/r1/c3/d3c_production.py#L2342-L2355).
- In one case interrupt A0 at CIFAR-10 start 71001. In the other, finish A0 with `_gate_a_campaign` and interrupt A2 at the same start. In the stub harness, pass the synthetic rows through `apply_production_resource_classification` with common campaign state and fresh monitors before calling the record gate. Set the stop callback to the factory’s shared-loss flag. Use the [ordinary record-gate error wording](https://github.com/dowlingwong/autoresearch_harness/blob/51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09/src/autoresearch/trackg/campaign_v2_diff.py#L729-L737).
- On the successful baseline set `foreign_seen=True`. On `s001` set it false. Simulate a timeout using `process.timed_out=True` or write “out of memory” in the synthetic run log. Inspect the interrupted arm’s `snapshots/runs/s001.json` and the attempt’s `STOP.json`. All four run snapshots recorded `shared_card_resource_loss`. No retry occurred.

| Prior completions | Synthetic loss | Attempt loss type | Recovery plan | Checks passed |
|---:|---|---|---|---:|
| 0 | Timeout and OOM separately | null | null | 0/2 |
| 1 | Timeout and OOM separately | shared_card_resource_loss | STOP, eligible=false | 2/2 |

The driver [starts with an empty dictionary](https://github.com/dowlingwong/Agent_paper_B/blob/8a969c7ea153b2c84c356096538c6fdaf900a06e/r1/c3/d3c_production.py#L2690-L2696) and [takes the factory state only after the campaign returns](https://github.com/dowlingwong/Agent_paper_B/blob/8a969c7ea153b2c84c356096538c6fdaf900a06e/r1/c3/d3c_production.py#L2787-L2799). The [record gate](https://github.com/dowlingwong/Agent_paper_B/blob/8a969c7ea153b2c84c356096538c6fdaf900a06e/r1/c3/d3c_production.py#L2111-L2118) can raise before this assignment. The [exception handler](https://github.com/dowlingwong/Agent_paper_B/blob/8a969c7ea153b2c84c356096538c6fdaf900a06e/r1/c3/d3c_production.py#L2937-L2953) then sees the empty dictionary on the first campaign. On the second it already holds the factory dictionary. The attempt’s admissions list includes only completed work in both cases.

**Requested check.** Local should bind the factory state before the first campaign or read it at exception time. Preserve the affected identifiers, sanitized monitor records and charge information before sealing. Test both positions through the real factory with stubbed workers. Verify the run and attempt agree, existing completed campaigns stay closed and no recovery is eligible without affirmative evidence. Confirm the shared flag also survives in the reporting path for completed campaigns. The stub tests do not establish live hardware behavior or reconcile actual charges.

## Bindings and scope

- [Card](https://github.com/dowlingwong/Agent_paper_B/blob/1d425592b05b43e5bfc55aa5f866e51186c25aa7/tasks/writer/20261215-01-d3c-production-predeclaration.md) at queue `1d425592b05b43e5bfc55aa5f866e51186c25aa7`. Research main `3ab5a3be680971647a19a05becb8754b35161139`, PLAN §10 through 15 Dec (c). Both ICML plans and both runbooks equal planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
- [Diff](https://github.com/dowlingwong/Agent_paper_B/compare/dea687d45dd80ddb006c9715484fd581c5dbbe42...ea3309657d111414b9b687c60b1b782e062f0ddc) from `dea687d45dd80ddb006c9715484fd581c5dbbe42`, one unsigned file +39/−31. Only the opening, §3.4 and §8.5 changed. Verified the four pending decisions, unsigned status, 36 starts, 360 audit seeds, 5,760 verification seeds, unchanged question, policies, analysis and §8.4, local links and whitespace.
- Recomputed paper and harness import maps, checked 99 files against Git and matched all three candidate hashes to the review at `33a0dbceaec5db705842b4febaacbf1d56763dd1`, a direct child of the candidate. At main all 40 historical paper pins matched. At the candidate only the runner changed among those 40. Six harness pins matched. Verified all 19 Compute binding files and six close-g files.

| Item | SHA-256 |
|---|---|
| Driver | `898b0ea2635e9ae1acc15913ebaf1bfa045c50fac2351cde0ff902b01cdaa9ff` |
| Runner | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| Focused tests | `93cd9b439e1178c3d9f2952bf1bb4cc0b5b5bfb15ce954f16dec3de157080885` |
| Driver review round 4 | `010cc6626401735ddb3aaf95390b4d3739b0f95474d3dad5dd114ff1849e96c4` |
| Paper map, 85 files | `d1235c5f4c836f6b771fb2aeb4dd29db1dfdc6fdaf5bf3afe893b86a41c35487` |
| Harness map, 14 files | `9caca05d7a0b8eff1b3da11250c7654e4c03d92d7d30c5156de32d38d782a704` |
| C7 | `da298be13b8a38a8339dfa1c3de67484da7a4031cd2d58cc36e65faa717466ca` |
| Compute bindings | `d5775bfbe30a9a676f06a40d9a3ba18b8617bca1d4541bcaaca19a3469f9943a` |
| Compute close-g | `82307e9fd7289f0b368558b8624d85d0b4d990a68f952f79d886b2fadadcf48c` |

## Manuscript

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main`, commit `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`, matches the research gitlink. No LaTeX change. Keep the 12 placeholders pending review and release. At release, distinguish §6.2’s three paired intervals from the two contextual comparisons to A0.

| README latexmk preview | Exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

PDFKit verified the conclusion on page 8. Logs had no overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters.

## Next round

- Check Local’s matched suites, driver revision and review for `local/20261215-02`. No matched receipt or suite ID on `coord/local` at `d98177d7683764b6298d3851d314492b730e510a`. Require zero new failure IDs, `required_skips=0`, the real watchdog test and sidecar interval checks.
- [Compute close-g](https://github.com/dowlingwong/Agent_paper_B/blob/826a68b0dda8b5974be720eee1a0b1def853b3a5/reports/20261215-10-round-close-g.md) reports all 24 recent intents terminal including `d3c-smoke-launch-08-20261215a` and `d3c-watchdog-fix-suites-20261215c` (pane PID 3797622). TASL-7 and HTCondor idle. TASL-2 timed out at 09:15:21 UTC. Compute must verify reachability before any host work.
- Await the [author’s four answers](https://github.com/dowlingwong/Agent_paper_B/blob/1d425592b05b43e5bfc55aa5f866e51186c25aa7/AUTHOR.md) on recovery, task fallback, edit attribution and shared campaigns. Rebind the reviewed integration, obtain fresh Tier E acceptance, then coordinator signature and a separate reviewed launch note.
- The [appendix, budget pilot and Paper C holds](20261215-writer-queue-check-9c50ec6a4.md#next-round) remain. No independent Writer card or handoff is ready. Decided alone to check the first interruption separately and leave the production fields open. Separate clean checkouts used. No protected read, remote experiment, submission, lease, retry, release, signature or main push.
