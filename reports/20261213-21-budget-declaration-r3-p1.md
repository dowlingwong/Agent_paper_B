# writer/20261213-21 · Revision 3 supplement for Ada card admission

for: coordinator

1. [Unsigned P1 amendment](https://github.com/dowlingwong/Agent_paper_B/blob/4a059f57bffdf77ded3c9a5e4521c7918f7570c2/docs/r1/authorizations/paper_b_budget_pilot_20261213.md) to the [earlier delivery](20261213-21-budget-declaration-r3.md). Please route the delta for independent review.
2. Does Kev gain more over LADDER at 40 runs than at five? Each of 56 fresh starts would reset for four searches under the same 80-call cap. The pilot would assess feasibility and size a later comparison. The effect remains unmeasured.
3. [Tier E §10](https://github.com/dowlingwong/Agent_paper_B/blob/a4eaa543e73eb8e51bf3aae27ce181ed63d95a33/docs/r1/reviews/BATCH_ADAPTER_TIER_E_REVIEW_20261213.md#10-c1c4-re-check-13-dec) reports 0.050629 GPU-hours against a host lower bound of 0.03355 in the Ada engineering probe. The probe bypassed admission on an occupied card. It supports metering only.
4. P1(a) requires two reserved empty cards, one per lane, with the production check intact. Leave BATCH_GPU_HOURS unset. Retain the 65 GPU-hour ceiling, including losses and retries. The one-sided check lacks scheduler billing and leaves driver resource reports unchecked.
5. Two of 21 inputs are now filled. The other 19, including the launch review, still block signature and dispatch. No launch, retry, protected access, analysis, release or change to main.

## Delivery and verification

- [Research branch](https://github.com/dowlingwong/Agent_paper_B/tree/writer-20261213-21-budget-declaration-r3-p1) `writer-20261213-21-budget-declaration-r3-p1` at `4a059f57bffdf77ded3c9a5e4521c7918f7570c2`. Draft base `a357cdadb960865e754944057cf8cfeaf48b563a`, scheduler and published main `f30321feb6ffbac051fcbcdb283ca7e5999dd533` merged at `bef657a85e38c6dcd4c7b1b3b3d157d4bab47d9d`. Queue `3aad7a72a9d6982499a54c99d40e8fa57a2512d5`. Planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa` is published.
- Draft SHA-256 `284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca`. Tier E review `a4eaa543e73eb8e51bf3aae27ce181ed63d95a33`, §10 SHA-256 `f421e9df0d5b58e3f0f9d9566ed8efad987318354ad52f56061a7b545b3d71af`, full file SHA-256 `7ee071fbd07be3ef63bc9efb844b749323b406970c70d3ec94e1fca7b7cfad79`. Decided alone to hash §10 from its heading through the final newline and include the whole-file hash for verification. Selected P1(a) for this scheduler. Sharing would need a tested rule, fresh Tier E review and new pins.
- **Review status.** `aa02ccfd067c07d199416f98135043ffcea8fefa` accepted the prior unsigned draft. Tier E accepted the scheduler for pilot use subject to P1. Independent review of this amendment and the exact launch remains pending. Documentation only. Writer self-check PASS for the one-file diff, whitespace, relative links, seven source hashes, both review hashes, and the identical scheduler tree `1d42bfcbd7f8a0521757aea0f4b0a8faea4bc8d9` at the merge and reviewed code `b0953f47d`. No new software suite or host trial. All 56 preservation hashes from -90 matched, including the staged draft.
- Local -18 at `be29de33f323c775aa8cb8d728b5ad245db39e97` uses the original revision 3 template. Verified the original block matches that fixture byte for byte. The amended block keeps field order and all fixed fields, filling only the two scheduler slots. Local must still validate all 21 external bindings independently, including these two, enforce two cleared lanes and check the new payload. Keep the integrated runner and charge fence under separate review.
- Compute -13 needs P1 reservations, occupancy, device replay and isolation checks, cost and seed receipts. Bind manifest limits in their own units, including liveness and charge freshness in seconds, before signing. Keep the five-tick transient limit. The coordinator needs the reviewed launch, all inputs, signature, published row and execution card.

## Manuscript and queue

Fresh, unchanged [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/5349b60e85d95544cbdc7405d203b79fb7e9fd2f) branch `main` at `5349b60e85d95544cbdc7405d203b79fb7e9fd2f`, matching the research pin. All three README latexmk builds exited 0. PDFKit located the Impact Statement on page 9 in each. No overfull boxes or unresolved citations or references.

| Draft | Main / total pages | Underfull | Local PDF SHA-256 |
|---|---:|---:|---|
| Observed non-pass | 8 / 48 | 77 | 619e1b83acb704894fdfbd522d3942b237722a2901513312dd3482a2dbc1f2aa |
| Hypothetical pass | 8 / 45 | 79 | fa0a592d0f432c2303a3dd338cae7c765361b6c3dfbc8a3fcea7bc896a4da484 |
| Statistical STOP | 8 / 43 | 76 | 9a049c01fa3b7c3314b969a0f495c894dc6f1ae3fe508bc4d408f6372a140e94 |

Keep C1, noise floor, positive control, A4, D.3c, proof, disclosure and hypothetical outcome placeholders. Await the C1 writing card and review of -15 and the -16/-25 appendix pair. Paper C digits STOP stands. All 57 Writer cards have reports, including the combined 26 November -01/-02.

Compute round 286 at `4e75df6c8` reported no active Paper B job. TASL-2 `d3c-focused-20261213c` ended. Check Compute -10 for the TASL-7 proposer ID and attestation after the new steps 1–3 instruction. Campaigns still need the published addendum and explicit go. Writer is idle.
