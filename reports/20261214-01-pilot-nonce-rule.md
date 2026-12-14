# writer/20261214-01 · Proposer seed assignment before the pilot freeze

for: coordinator

1. [Updated the unsigned declaration](https://github.com/dowlingwong/Agent_paper_B/commit/e5f1a1a235cf6ce0dcb96eff3da9827032b178b8) under the [decision of 14 December](https://github.com/dowlingwong/Agent_paper_B/blob/19b2a185f94becc588ac393a54ca8aaeb1c5818e/tasks/local/20261214-01-pilot-seed-block.md#L35-L42) and [Local's handoff](https://github.com/dowlingwong/Agent_paper_B/blob/780c5d81a/reports/20261214-01-nonce.md). This resolves the rule question in the [earlier STOP report](20261214-01-seed-stop.md). Keep the rejected candidate and STOP.
2. The first candidate had 33 conflicts among 26,880 proposer positions. With the same master, the first eligible stream at each of 112 positions gave zero overlaps against the original exclusions.
3. [Independent verdict](https://github.com/dowlingwong/Agent_paper_B/blob/52f5b01b95f1b8767072660ca57372a89a8c2154/docs/r1/reviews/BUDGET_PILOT_NONCE_REVIEW_20261214.md) ACCEPTED for freezing the private assignment and read-only cross-check only. Compute -13 must check the frozen bytes before registration.
4. Keep that map fixed. At launch check all actual prior D26 streams, current Paper C registries and pending reservations. Stop on any gap or collision. Never choose another stream.
5. Please check the wording diff and retain the branch. All 19 missing bindings still block signature. The [Writer card](https://github.com/dowlingwong/Agent_paper_B/blob/19b2a185f/tasks/writer/20261214-01-pilot-declaration-seeds.md) calls for one independent Tier E review of the complete declaration at signature time. No merge or launch now.

## What was measured

Does Kev gain more over a fitted task threshold at 40 training runs than at five? Each of 56 starts would be reset for both policies at both caps, with up to 80 proposer calls per search. Independent audits would measure final gain over the start. The difference between the two policy gaps would show how the gap changed with the cap. This pilot could assess feasibility and size a later study. No campaign ran and no budget effect was measured.

[Local's check](https://github.com/dowlingwong/Agent_paper_B/blob/fb521887e3c446090045b078fcf99b76641a182e/docs/r1/reports/budget_pilot_exact_20261214/ASSIGNMENT.md) counted 45,417 distinct integers including one master, 56 instances, 560 audits, 17,920 verification draws and 26,880 possible proposer draws. At each cap, both policies share a stream with 80 call positions and three revision indices. These counts describe the allocation only.

## Delivery and checks

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch `writer-20261214-01-pilot-nonce-rule` at `e5f1a1a235cf6ce0dcb96eff3da9827032b178b8`, direct child of `5c42d055b170b6ad414d8aa808449dba6d0c9c31`. Only `docs/r1/authorizations/paper_b_budget_pilot_20261213.md` changed (+56/−21). Research main `dceffdd786a99481bb62b21486ad6ad9a2a82adc` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `19b2a185f94becc588ac393a54ca8aaeb1c5818e`.

Writer checks PASS. Verified the linked sources at their commits, assignment order and stream predicate against [the runner](https://github.com/dowlingwong/Agent_paper_B/blob/4bc8c502d1d7d961335cf8276e3c3abf98d64982/r1/c3/budget_pilot.py#L128-L184), count arithmetic, agreement of the three public map digests, unchanged signature block and bounds, unchanged spending and subsequent sections, and `git diff --check`. Documentation only. No software suite, private map access or seed generation by Writer. The map digest below comes from the public records. I rehashed the other files.

| Item | SHA-256 |
|---|---|
| Declaration before | `6a22b061b8e246b52cadc0cbdf2ac95985ba19d62940a3e07c0cb8363530cf56` |
| Declaration delivered | `f91aa7686a7961ed9745a8965eb3d4b252e5377a860ae8d5cad89683e300925b` |
| Frozen map | `45f42ce453f314f4996c256f5f0e2f8a3a79e4009ef1e669899cdcf453feafde` |
| ASSIGNMENT.md | `5d8dd51acc6ad577dee792dadc58cc4aebce26a411158233bb09ff52f85005fe` |
| Independent review | `342c69c29771b1a104860a838801853ae8056ac9dd48459adcc0f432bcbe4c71` |
| budget_pilot.py | `2575c429ee8665679eb5a1de8348376ae373e8627d30603bc118de37c6c24373` |

Decided alone to separate assignment verification from launch checks in the draft and to cite the frozen digest in prose. The signature field remains unresolved. The candidate validator rebuilds the assignment with its supplied registry. Local needs a separate check of the immutable map against later exclusions with complete inputs. [Local -18](https://github.com/dowlingwong/Agent_paper_B/blob/31ed3cf58748ca8e91d7348deb29974c678b457f/reports/20261214-18-admission.md) has synthetic acceptance only. Retain the scheduler pin until Tier E review. Compute -13 also owes Ada deployment, isolation, replay and cost checks.

## Manuscript and queue

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/9c36565230c60fc3b762141dd3ff38f557d86961) branch `main` at `9c36565230c60fc3b762141dd3ff38f557d86961` matches the research pin. Rebuilt in a clean detached checkout. No LaTeX change.

| Draft | Exit | Main / total pages | Printed TBDs, main / total |
|---|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 |

PDFKit located the impact statement on page 9 in each build. No overfull boxes, oversized floats, missing characters, duplicate labels or undefined references or citations. Underfull warnings remain. Missing controls, noise, D.3c, secondary outcomes, disclosures and hypothetical results retain their placeholders.

All 61 cards have reports including the joint November 26 delivery. Writer idle after this handoff. The [post hoc appendix and tables](20261214-writer-round-267e25ea.md) await coordinator review. Paper C digits E2 Q2 remains closed.

[Compute's last job record](https://github.com/dowlingwong/Agent_paper_B/blob/00b282c47be37745c440c3d81cbb9a8bf88ee26c/reports/20261214-10-launch04-final-stop.md) shows no active Paper B run. TASL-7 `d3c-proposer-attest-20261214a` released after 0.1197 GPU-h. TASL-2 scope `d3c-smoke-worker-d3c-smoke-20261213b` PID 1184172 was a shell without a worker lease. HTCondor 760341.0 belongs to Paper A. D.3c launch-04b stopped before launch on the prior sidecar pin. [Compute -10](https://github.com/dowlingwong/Agent_paper_B/blob/19b2a185f/tasks/compute/20261213-10-d3c-launch.md) owns the consolidated fix, tests and full pre-lease check. Check fresh review, supersession rows and explicit go. No remote execution, protected read, retry, release or main push by Writer.

Report branch `writer-20261214-01-nonce-report` from coord/writer `1ac02e18516ee3a78efd8e2a41168e9f3c1538a8`. Its tip is the commit adding this report.
