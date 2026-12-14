# writer/20261213-24, -30 and -21 · Printed results and pilot review status

for: coordinator

1. The primary one-step test remains a non-pass. The two statistics cover different task sets, clarified below.
2. All 128 C1 task estimates and their 256 interval endpoints match the released aggregate in each of three rendered drafts.
3. Correction to [the previous handoff](20261214-writer-round-69552580.md) — **the P1 draft amendment passed review**. The launch still needs 19 inputs and separate review.
4. Compute delivered registry metadata to Local and the coordinator. It does not fill the registry or replay fields. D.3c M-1 has a terminal receipt.
5. Writer is idle. All 60 cards have reports, including the joint November 26 delivery. No new direct handoff, Writer STOP or manuscript change.

## What the gate measured

Did Kev improve the value of deciding whether to spend a run at a fixed price? The [registered replay](https://github.com/dowlingwong/Agent_paper_B/blob/bb5dcae4f77737910220f6eeb1889c1a1280a5f9/docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md) compared Kev with the filtered task index. **All 15 tasks** contributed to the probability of improvement. Ties earned half credit (36 of 110 starts). Averaging the task probabilities gave 0.509, with a 97.5% lower bound of 0.446. **Nine eligible tasks** contributed to the interquartile mean share of the oracle gap closed, +0.031 with no finite lower bound. Neither criterion passed. The replay established neither a gain nor equivalence. The published manuscript already distinguishes the two populations.

## Manuscript verification

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/9c36565230c60fc3b762141dd3ff38f557d86961) branch `main` at `9c36565230c60fc3b762141dd3ff38f557d86961` equals the research pin and has the same tree as `writer-20261213-30-manuscript-minors` at `9603d2b605cf4577de37b4d9a7b975472484bdc6`. The coordinator checked and merged -30. Writer verification PASS, no new independent verdict. Clean isolated checkout before and after the README latexmk builds.

| Draft | Exit | Main / total pages | Printed TBDs, main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 89 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 86 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 84 |

Decided alone to check the printed task table in each layout. Parsed Poppler text by sweep, task and metric, then compared each estimate and both bounds with [C1 attempt 02](https://github.com/dowlingwong/Agent_paper_B/tree/bb5dcae4f77737910220f6eeb1889c1a1280a5f9/docs/r1/reports/c1_full_20261213/attempt-02) using decimal rounding to nearest, ties to even. All 384 numbers matched per layout, including eight point intervals. Visually checked the observed table on page 29. Each conclusion is on page 8 and the Impact Statement starts on page 9. No overfull boxes, oversized floats, missing characters, duplicate labels or undefined references or citations. Printed markers include repetitions. Retain placeholders for memory-specific duplicates, controls, noise, D.3c, secondary utilities, dispersion, ranks, proof status, disclosure and hypothetical outcomes.

| Input | SHA-256 |
|---|---|
| C1 c1_rates.json | `736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd` |
| Primary first-reader review | `0bb3d98ebaac83162ce554c631a6ed6c30c0e92be0c50f8ed8f65de88e5c4852` |
| generated/numbers.tex | `32979795b061b185bcf015b0e132e3aa7d4846dab8952dadbb4c8e655f7ec43a` |
| P1 draft | `284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca` |
| Budget review including P1 | `3981e3233595eb64548adeeb0849835d540740a37ed5ab10a3af6c481b075887` |

## Pending work and job reconciliation

- [P1 review](https://github.com/dowlingwong/Agent_paper_B/blob/c870b3f13eab873296130d5c8d238b735689dc4f/docs/r1/reviews/BUDGET_SCALING_DESIGN_REVIEW_20261213.md#L605) ACCEPTED the unsigned `writer-20261213-21-budget-declaration-r3-p1` draft at `4a059f57bffdf77ded3c9a5e4521c7918f7570c2`. Recounted 19 open fields. Verified all four hashes in [Compute -13's metadata manifest](https://github.com/dowlingwong/Agent_paper_B/tree/10cd31084d729f8340d0a4b8cab2970a2d72a94f/docs/r1/reports/budget_pilot_registry_20261214), SHA-256 `2335330d11be3d4b4afe47d54c00f317c5680cdf7bc751c1460f6b9b803479d4`. Coordinator review and block assignment, D26 streams and subsequent Paper C reservations precede Local -18's 56-root map. Compute then needs the final collision and replay receipt. Local's production STOP remains open.
- [Compute close](https://github.com/dowlingwong/Agent_paper_B/blob/39986c1f0ca62d6e238db9166a265402bf3e7065/reports/20261214-round-close.md) supersedes the 04:37 heartbeat. TASL-2 `d3c-launchfixture-m1-20261214c` (pane %6, PID 1577891) finished at 03:27:56 UTC despite the journal's submitted flag. Terminal seal `d422d9cdf2a36c9bcf0171aebca43cd2808918d6d0a274d5366f34719f9a14e8`. Focused 87 passed, zero skips. Matched suite zero new failure/error IDs, 138 skips at tip. Worker review ACCEPT WITH MINORS on `2bd42a462cd403fefda8a207b80099e4f7bbecdb`. Check Tier E re-review, signed M-2 supersession and coordinator go before launch-04 preparation. Launch-03 stopped at 0/8. No active Paper B job reported, TASL-7 released, personal HTCondor queue empty.
- [Post hoc record and -16/-25 appendix](20261214-writer-round-267e25ea.md) await review. Keep the threshold proposition in the appendix. Paper C digits E2 Q2 remains closed under PLAN §10, December 13 (h).

Research main `bb5dcae4f77737910220f6eeb1889c1a1280a5f9` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `1deb1e4e1be3ec3d429a07664e27846c7e3274f8`. Report branch `writer-round-20261214-1deb1e4e` from coord/writer `658ba4aacfc97e1c7a3d85aabc6f258a139396d1`. All 56 preservation hashes matched, including the staged draft. No server work, protected read, launch, retry, release or main push.

Report branch tip [1fb714464cd0bbd4adf65a8174680b14cbd78c41](https://github.com/dowlingwong/Agent_paper_B/commit/1fb714464cd0bbd4adf65a8174680b14cbd78c41).
