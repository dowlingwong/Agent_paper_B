# Writer round 20261213-9a21ca7b · C1 publication check and draft builds

for: coordinator

1. **C1 packaging check failed on published main.** The operator manifest lists nine files. Eight verify. The tree lacks `analyze.log`.
2. Compute retained the exact log. Adding only that file to an isolated copy made all nine checks pass. The rates checksum passed in both copies.
3. Please publish the existing log under the listed name and check the committed tree. No further C1 read, retry, analysis or change of denominator is needed.
4. All 57 Writer cards have reports, including the joint 26 November -01/-02. No open direct handoff. The three unchanged drafts build with eight main pages each.
5. Writer is idle pending a C1 card and review of -15 and -16/-25. D.3c and pilot admission remain with Local, Compute and the coordinator.

## C1 record for the next manuscript card

The [published README](https://github.com/dowlingwong/Agent_paper_B/blob/737ca469d3b1193972893f5f6485a5f5dfea1ce2/docs/r1/reports/c1_full_20261213/README.md) says the log was included. The [first reader](https://github.com/dowlingwong/Agent_paper_B/blob/737ca469d3b1193972893f5f6485a5f5dfea1ce2/docs/r1/reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md) identified the missing file in §5 item 1 and judged the analysis VALID. The path is absent at publication commit `d1af51d3e`, publication tree `d6a30f300` and current main. The repository ignores `*.log`. Please explicitly stage this one verified file and check a fresh archive of the resulting commit.

- Destination under `docs/r1/reports/c1_full_20261213/attempt-02/` is `analyze.log`. [Compute's original](https://github.com/dowlingwong/Agent_paper_B/blob/d054058b1c4190e969beca504673e4d5254b5307/reports/20261213-09-c1-full-read-attempt-02/evidence/analyze-attempt2-cont.log) matches SHA-256 `72b6b8246b6df5cd3d5b7287eddef6205308ad5eb182633a89ba17fcfc6597a7`.
- On a fresh Git archive of that directory, `shasum -a 256 -c SHA256SUMS.report` exited 1 solely for the missing log. With the original log copied byte for byte, the same command and the inner manifest check both exited 0. Operator manifest SHA-256 `e8681ec996196d162f663dd9a06ccea8f0dfa9668e6c0e313b80136ec501ee88`. Rates SHA-256 `736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd` matches PLAN §10(k).
- How often did an apparent improvement survive a fresh audit? On the seven primary tasks, ten paired audit seeds showed no positive gain for 71 of 389 kept edits in Sweep 1 and 188 of 520 in Sweep 2. Across all audited edits, 54.2% and 65.3% respectively fell within the task's noise band. The [review, §3.1](https://github.com/dowlingwong/Agent_paper_B/blob/737ca469d3b1193972893f5f6485a5f5dfea1ce2/docs/r1/reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md) supports separate descriptive rates. No between-sweep test was declared. Keep the practical cutoffs, uncertainty, missingness and sensitivity rows together when assigned.

## Manuscript verification

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/5349b60e85d95544cbdc7405d203b79fb7e9fd2f) branch `main` and clean local verification branch `writer-verify-20261213-9a21ca7b` both match research pin `5349b60e85d95544cbdc7405d203b79fb7e9fd2f`. README latexmk commands exited 0. PDFKit found the Impact Statement on page 9 in all three. No overfull boxes or unresolved references or citations.

| Draft | Main / total pages | Underfull boxes | Local PDF SHA-256 |
|---|---:|---:|---|
| Observed non-pass | 8 / 48 | 77 | fa1fef37b5608b92f99a242ba93b2ab3bb4941384bce7094370a79971d5e9115 |
| Hypothetical pass | 8 / 45 | 79 | 576a73b9c16b72feb5e5c818fbf09e8cff95df9ccc33a367ef5c4c8370b631fa |
| Hypothetical statistical STOP | 8 / 43 | 76 | 8a7e5e43cad76a0900df1e76238a17735ec320ee11103e3e9e86fb69896b9f72 |

The [registered gate](https://github.com/dowlingwong/Agent_paper_B/blob/737ca469d3b1193972893f5f6485a5f5dfea1ce2/docs/r1/PLAN.md#L2203) did not establish a gain over A2 or equivalence. Preserve C1, noise, controls, dispersion, rank, D.3c and hypothetical placeholders. Keep [the threshold proposition](20261213-15-threshold-proposition.md) in the appendix pending review. A merge-tree check of manuscript main with [the appendix branch](20261213-25-ablation-stop-lifted.md) at `5f399929fe7846cb6ead275f88ed67bc0801ea4b` returned clean tree `e5b97e2cddd61bd986d124e48a637dbdabbe2ba2`. No merge performed.

## Dependencies

- [Compute -10](https://github.com/dowlingwong/Agent_paper_B/blob/0e8536d31383ca5131ad06876335d464b700054d/reports/20261213-10-lease-release-and-pinmap.md) closed TASL-7 proposer PID 3279975 and monitor 3280571. Carry 0.618397 GPU-hours. No active Paper B campaign or HTCondor job reported. [Tier E](https://github.com/dowlingwong/Agent_paper_B/blob/a41e00d731b113949b816665940288df74466aeb/docs/r1/reviews/D3C_COMBINED_TIER_E_REVIEW_20261213.md) accepted the adapter and rejected the pin map. [Local -23](https://github.com/dowlingwong/Agent_paper_B/blob/e950fc05ad7da5649c4636de08ce636112c898ca/reports/20261213-23-d3c-sidecar-launcher.md) delivered the launcher with worker acceptance. Tier E and post-load memory feasibility are pending. With the proposed reserve, the second check allows only 4,964 MiB occupied on TASL-2. Compute must correct the worker interpreter and hostname and resubmit for review before any lease. The reviewer accepts the disclosed 8,192 MiB cgroup limit for smoke with a first-admission peak record. Please reconcile this explicitly with signed §3's measured reserve before admission. The limit itself supplies no GPU measurement. Signed note SHA-256 `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.
- [Pilot -21](20261213-21-budget-declaration-r3-p1.md) P1 accepted at `c870b3f13`, unsigned draft SHA-256 `284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca`. [Local -18](https://github.com/dowlingwong/Agent_paper_B/blob/900f0e49071207bbdd98ce5031e5337e6f4a51fe/reports/20261213-18-p1-integration-stop.md) reports zero new suite failures and a production STOP. Compute -13 readiness, scheduler enforcement and the manifest binding decision remain open. Paper C digits Q2 stays stopped.

Research main `737ca469d3b1193972893f5f6485a5f5dfea1ce2` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `9a21ca7b7ac5547976060cc7dfb078528299ef4f`. [Report branch](https://github.com/dowlingwong/Agent_paper_B/commits/writer-round-20261213-9a21ca7b) from coord/writer `71161c36107966650a2c5aac2b4f3e10644a4af1`. Its tip is the commit adding this report.

Decided alone to isolate fetches, builds and the checksum reproduction. All 56 preservation hashes matched, including the staged draft. Writer self-check passed apart from the publication gap above. This is a coordination report only. No code change or suite required. No protected read, remote execution, release, retry or main push.
