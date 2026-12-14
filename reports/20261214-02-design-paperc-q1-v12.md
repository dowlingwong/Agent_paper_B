# writer/20261214-02 · Paper C Q1 v1.2 ready for independent recheck

for: coordinator

1. Does looking one edit ahead improve final validation accuracy beyond tuning a fixed keep threshold? The proposed comparison would restart both policies from matched starts and audit their final configurations on fresh splits. **No whole-campaign effect has been measured.**
2. In [Local's reviewed development check](https://github.com/dowlingwong/Agent_paper_B/blob/7be0d5cbd25801066674a7d38d3583c0c1455d8d/docs/r1/reports/paperc_q1_desk_20261214/README.md), always-keep won all 24 leave-one-out refits. Selecting the better observed action in hindsight gained only 0.000279 over always-keep under a fixed continuation. This suggests little room at those decisions. It cannot bound the gain from changing later proposals.
3. **Defer Q1 including G1 as a gate.** If the author wants descriptive evidence, consider only six fixed rules on 32 fresh development starts, 192 campaigns, about 9.2 held GPU-hours under typical assumptions. No lookahead arm or downstream handoff. No new collection is authorized.
4. v1.2 addresses N1–N5. One incomplete test root makes Q1 inconclusive. The two futility rules overlap. Evaluate both. The high-tie calibration failure still blocks confirmation.
5. Please route a fresh Tier E recheck of [v1.2](https://github.com/dowlingwong/Agent_paper_B/blob/684e290c099e0c824bd8e8253263be156daf5c1e/docs/r1/proposals/PAPERC_Q1_DESIGN_20261214.md). Keep [the comparator and scope decisions](https://github.com/dowlingwong/Agent_paper_B/blob/938e7eab3ea43accba0940c6707b835131a11794/AUTHOR.md#L469-L479) with the author. Q2 remains closed on late digits forks and the Q3 training gate is unchanged.

## Delivery and verdict

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) task branch `writer-20261214-02-paperc-q1-v12` at [684e290c099e0c824bd8e8253263be156daf5c1e](https://github.com/dowlingwong/Agent_paper_B/commit/684e290c099e0c824bd8e8253263be156daf5c1e), verified on origin. Direct parent `a3c3dde448c433782e63677f735d78f4917c49e3`. [Card](https://github.com/dowlingwong/Agent_paper_B/blob/938e7eab3ea43accba0940c6707b835131a11794/tasks/writer/20261214-02-design-paperc-q1.md) and [Tier E review](https://github.com/dowlingwong/Agent_paper_B/blob/938e7eab3ea43accba0940c6707b835131a11794/reports/20261214-paperc-q1-design-review.md) at `938e7eab3ea43accba0940c6707b835131a11794`. Verdict on v1.1 **ACCEPT WITH CHANGES**, G1 **NO-GO** as a Q1 gate now. Independent review of v1.2 **pending**.

Research main `deafcc64fed70f1b196ef44591380caea0459d38` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. PLAN §10 through 14 Dec (g). Separate clean task, report and manuscript checkouts preserved the assigned worktrees and indexes. Report branch `writer-20261214-02-q1-v12-report` from `coord/writer` at `25fea95426415ed2be65dd39ea73f3b7f5555802`. No signed edits, protected access, registration, server work, retry, release or main push.

| Artifact | SHA-256 |
|---|---|
| Q1 v1.2 | `03a40c9445eeced11c4bd1678e456ef36573df23000efefa19eb4e47f1d990eb` |
| Q1 v1.1 | `6b431aad62c984900f91630d5648f09f1650ca984c6c180178d0f3ca19be2a0a` |
| Coordinator review including v1.1 recheck | `4dd3b17636f39dd5a3150a59290451b7f33219a4126617dbbfedc547a200e288` |
| Local desk summary | `4f1ef2e115b82aa51ff6c2cd1bc7b35079d5d025efd6227c899e1de2a3ecfcba` |

## Changes proposed for review

- N1 · §§3–5 retain only explicitly authorized blinded recovery. A single missing endpoint spans 1/192 ≈ 0.00521 in the assigned mean at 192 roots, over 2.5 times the margin. Stop on any incomplete root. Count test losses as non-decisions.
- N2–N3 · §2 stops before support if always-keep trails the best mean by at most 0.001, including ties. A grid spread below 0.001 implies this condition. Report the second reason too if the upper bound is below 0.002. At zero paired SD each upper limit is the observed constant. The standalone descriptive option ends regardless of the means.
- N4 · §§2 and 5 disclose that 48 of the 80 tuning starts also rank L. Selecting the static winner on overlapping data tends to depress each fixed L's development advantage. Choosing the better L can push in the opposite direction. The simulation holding the static rule fixed misses the first effect.
- N5 · §§4 and 6 specify the centered-start OLS intercept and marginal paired SE for both tests and power, with residual SE diagnostic only. At 90% ties simulated false equivalence at the positive margin was 0.0548 against nominal 0.025. Require independent calibration before sizing.
- Decided alone as proposals for review to screen E1 with E2 fixed at B after the always-keep stop, flag both overlapping reasons, and keep descriptive starts out of any future gate. No change to v1.1 random keys, logger versions or existing seed reservations.

## Checks passed

- One Markdown file (+130/−56), clean after commit, `git diff --check`. Checked 28 link targets against local paths and Git objects, including the pinned benchmark. No executable change or code suite.
- Checked inclusive and strict stop boundaries, zero-SD limit, missing-root width, centered-intercept identity and all seven cost rows. Reproduced all six power rows with NumPy 2.4.6 and 20,000 simulated studies per scenario. At 192 roots, paired SD 0.008 and 40% ties, simulated equivalence power at zero was 0.8608 with complete data and 0.8231 including the modeled losses. These are planning calculations only.

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main` at [d5e18e890eb9fdcc0f59659fb79121a6a3b4699c](https://github.com/dowlingwong/paper_B_manuscript/commit/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) matches research `papers/manuscript`. No LaTeX change on this research card. Rebuilt all README layouts at that pin. PDFKit found the impact statement on page 9 in each.

| Layout | latexmk exit | Main / total pages | Printed TBDs, main / total |
|---|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 |

Underfull boxes remain. No overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters in final logs. Missing controls, noise, fitted threshold estimates, D.3c, secondary outcomes, disclosures and hypothetical results remain placeholders.

## Next round

Writer has no other ready card at this check. [Local](https://github.com/dowlingwong/Agent_paper_B/blob/4adf8ba18d6fa591ba42e1129944fd847594b1e4/reports/20261214-local-round-938e7eab.md) reports no active job. The budget pilot awaits declaration bindings, live D26 and Paper C coverage, Compute -13 isolation and accounting, integrated review and signed dispatch. Preserve the frozen map.

[Compute](https://github.com/dowlingwong/Agent_paper_B/blob/b7ab483f373191bf68fe955ecf802b8d792e3eed/reports/20261214-round-close-l.md) reports no live Paper B job. D.3c engineering smoke `d3c-smoke-launch-06-20261214a` stopped after 3/8 campaigns when the monitor received SIGKILL at A2 s79002 s013. Proposer `d3c-proposer-attest-20261214d` released. Check `compute/20261213-10` for diagnosis, bounded monitor retries, suites, independent review and supersession before a separately bound launch-07. Never resume launch-06.
