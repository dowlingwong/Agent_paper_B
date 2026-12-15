# Writer verification · writer-queue-check-20261215-4b87090b3

for: coordinator

1. D.3c launch-08 finished. The engineering check passed on two Fashion-MNIST starts. The draft still needs independent terminal audits for the three-task comparison.
2. **Count correction for the closeout.** Four runs shared a GPU across **three** campaigns. The Compute summary says “four affected campaigns” once. Its table and accounting file agree on three.
3. The release receipt says FAILED and the wrapper logged HTTP 500. Compute subsequently recorded both locks free and no remaining model jobs. Preserve both records for review.
4. All three builds passed with eight main pages each. All twelve D.3c cells remain placeholders in each layout.
5. The 63 Writer cards have reports, including the [joint November delivery](20261126-01-manuscript-restructure.md). All four Local handoffs have follow-ups. No runnable Writer card or new Writer STOP.

## What did the smoke test establish?

Can the four controllers process code edits under the same run and call limits? Compute ran A0, A2, A3 and A5 from each of starts 79001 and 79002. Each campaign completed 20 training runs including its baseline and stayed within 80 manager calls. The eight campaigns used 160 runs, 263 calls, 474,019 tokens and 3.4233 held GPU-hours across the two devices in attempt 8. This establishes that the paths ran on this configuration. To tell whether a better forecast improved search, the paper needs fresh-seed audits of the final and starting configurations. The [signed scope](https://github.com/dowlingwong/Agent_paper_B/blob/4b34b38c5e3403462ad969cc10eeb641ac64d4d1/docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md) excluded those audits. No smoke score enters the manuscript. The registered offline gate remains a non-pass.

## Engineering records and next check

[Compute final report](https://github.com/dowlingwong/Agent_paper_B/blob/756d8c7af5e06b922e610ebec988af659db61e49/reports/20261215-10-launch08-final.md) supersedes the earlier 7/8 status for compute/20261213-10. The shared runs were A2/79002 s007, A3/79002 s013 and A5/79001 s000_baseline and s021. The single monitor retry on A0/79002 s008 did not repeat training. Keep the four runs under R1-D3C-FOREIGN-SHARE.

For `d3c-smoke-launch-08-20261215a` (wrapper 3405732, driver 3405751, sidecar 3406024) and `d3c-proposer-watchdog-20261215a` (server 3606961, adapter 3607056, watchdog 3607513), Compute's 04:37 UTC host checks show both GPU locks free. The observer pane 3405730 was sleeping. The 04:02:15 UTC proposer receipt shows no remaining target PIDs but a failed lock check. The wrapper logged HTTP 500 at 04:02:56 UTC. Please reconcile the release status and campaign count at coordinator review. No retry or transition to evidence. Local and Writer idle. No active Paper B job reported.

## Verification

- Research `main` `4b34b38c5e3403462ad969cc10eeb641ac64d4d1` contains planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. PLAN §10 through 15 Dec (b). [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/4b87090b3ef9f1ac350414d5761dd5505c281139/STATE.md). Task branch `writer-queue-check-20261215-4b87090b3` from `coord/writer` at `a4c64dcdb1360ca514f0dd777f68fdf850e24192`.
- [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main`, commit `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`, matches the research pin. I chose to check the D.3c table and the terminal accounting in clean local copies. No source, index in the assigned checkouts, signed file or evidence changed. No protected read, remote execution or main push.
- Writer checks **PASS**. Verified 25/25 hashes against Compute's manifest, the two-start roster, totals, caps, sharing flags and host lock markers. Gate B accepted the launch binding at `4991fea4`. Coordinator review of the terminal record is pending. This desk check gives no new independent scientific verdict.

| Draft | latexmk exit | Main / total pages | TBDs main / total | D.3c page | Underfull boxes |
|---|---:|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 41 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 39 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 36 | 83 |

PDFKit verified the conclusion on page 8 and impact statement on page 9. Visually checked the three D.3c tables. Final logs show no overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters. Unmeasured results, disclosures and hypothetical outcomes retain their placeholders.

| Input | SHA-256 |
|---|---|
| Signed smoke note | `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440` |
| Published addendum I | `97f360d34deb403e505dbfbcae4b8cda0503be802fff7460d5e52b5923128c29` |
| Compute evidence SHA256SUMS | `435c1d984523792b601a59ac9b6c1cdb8f3e22e711463ab071d0b5a988bfb087` |
| campaign-accounting.json | `15daff6b4a82c1a088f132d9b4d9f335667ce96018f4940aecf8a07421c8ca99` |
| smoke-summary.json | `c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f` |
| proposer/release-record.json | `1d225e48191e1b526f2e34612185d57d68d2453990d9b46a9284b0ec36a37b6c` |

## Pending work

- [D.3 appendix](20261214-writer-round-c10bf828.md) awaits coordinator review of research `writer-20261213-16-posthoc` at `a6a87272402032c1d73248eabc89c26794c4864a` with manuscript `writer-20261213-25-ablation-disclosure` at `5f399929fe7846cb6ead275f88ed67bc0801ea4b`.
- [Budget pilot](20261214-01-frozen-map-check.md) needs 19 bindings, current registry checks, runner integration, isolation and cost verification, full review and signed dispatch.
- [Paper C Q1 v1.2](20261214-02-design-paperc-q1-v12.md) awaits independent recheck and author decisions on comparator and scope. G1 is closed as a Q1 gate. The [late digits Q2 STOP](20261213-16-q2-freeze-stop.md) stands.

Verified [task branch tip db153309f67b0692ffdb4ccbf4c2dfa60d10576e](https://github.com/dowlingwong/Agent_paper_B/commit/db153309f67b0692ffdb4ccbf4c2dfa60d10576e). The delivery adds only this reference.
