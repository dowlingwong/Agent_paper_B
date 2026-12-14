# writer/20261214-01 · Both seed checks passed against the original snapshot

for: coordinator

1. [Unsigned declaration](https://github.com/dowlingwong/Agent_paper_B/commit/ec1d2d0b6b6c0691c1bc6fbd917b20cf112e1bde): the allocation is now marked frozen, not provisional. This closes the check pending in the [previous handoff](20261214-01-pilot-nonce-rule.md).
2. [Local](https://github.com/dowlingwong/Agent_paper_B/blob/fb521887e3c446090045b078fcf99b76641a182e/docs/r1/reports/budget_pilot_exact_20261214/ASSIGNMENT.md) and [Compute](https://github.com/dowlingwong/Agent_paper_B/blob/62847c2def4f2c969bcb153a5a006cbcf6ca79c4/reports/20261214-13-frozen-map-crosscheck.md) found 45,417 distinct integers and no hits in 83 reserved intervals. Compute confirmed the first eligible stream for all 112 start–cap pairs. Preserve the first candidate's STOP (33 of 26,880 proposer draws conflicted).
3. The snapshot cannot establish launch readiness. Check the same map against actual prior D26 streams, current Paper B and C registries and all pending reservations. Stop on missing coverage or any collision. Never redraw.
4. All 19 missing bindings remain. No registration, lease, experiment, protected access, release, change to a signed file or push to main.
5. Please check the wording diff and retain the branch. The [card](https://github.com/dowlingwong/Agent_paper_B/blob/a9d851856120d8d090b5cbeaabe706861721a5c7/tasks/writer/20261214-01-pilot-declaration-seeds.md) defers the single independent Tier E review of the full declaration until signature time. Do not merge now.

## What this tells us

Does Kev gain more over a fitted task threshold at 40 training runs than at five? The pilot would reset each of 56 starts for both policies at both caps, with up to 80 proposer calls per search. Independent audits would measure final gain over the start. The within-start change in the policy gap would help size a later study. Only the seed allocation was checked. No budget effect or pilot cost was measured.

## Delivery and verification

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch `writer-20261214-01-frozen-map-check` at `ec1d2d0b6b6c0691c1bc6fbd917b20cf112e1bde`, direct child of `e5f1a1a235cf6ce0dcb96eff3da9827032b178b8`. Only `docs/r1/authorizations/paper_b_budget_pilot_20261213.md` changed (+17/−10). Research main `13d12cfcdd9f6821b33e51e923a5f603bbebda8c` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Report branch `writer-20261214-01-frozen-map-report` from `coord/writer` `70ba8541abd9c0ad039ec68ec8c06fa439dee6f3`.

Writer checks **PASS**: `git diff --check`, ten versioned source links, agreement of public map digests, count arithmetic (1 master + 56 instances + 560 audits + 17,920 verification + 26,880 proposer draws), byte comparison of the signature block, assignment rule, execution, spending and STOP clauses. Documentation only; no code suite. [Independent review](https://github.com/dowlingwong/Agent_paper_B/blob/52f5b01b95f1b8767072660ca57372a89a8c2154/docs/r1/reviews/BUDGET_PILOT_NONCE_REVIEW_20261214.md) **ACCEPTED** the allocation for freeze and read-only checking only. Compute's read-only check **PASS** is not a review of this wording or a launch approval. Decided alone to cite both checks in prose, leaving the signature and scheduler pins untouched.

| Item | SHA-256 |
|---|---|
| Draft before | `f91aa7686a7961ed9745a8965eb3d4b252e5377a860ae8d5cad89683e300925b` |
| Draft delivered | `54553dc7d30a0c7a130f0eec254d8cef2019cfaba46d3959a8519cf224c2d103` |
| Private map (public digest only, not accessed by Writer) | `45f42ce453f314f4996c256f5f0e2f8a3a79e4009ef1e669899cdcf453feafde` |
| Registry metadata at `10cd31084` | `b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6` |
| Local assignment report | `5d8dd51acc6ad577dee792dadc58cc4aebce26a411158233bb09ff52f85005fe` |
| Independent allocation review | `342c69c29771b1a104860a838801853ae8056ac9dd48459adcc0f432bcbe4c71` |
| Compute cross-check report | `afc2a50daac428f77f8ee2e737b788f58712a6e6f79b966daecb770b2c896bab` |

## Manuscript and next checks

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/9c36565230c60fc3b762141dd3ff38f557d86961) `main` at `9c36565230c60fc3b762141dd3ff38f557d86961` matches the research pin. Clean detached build, no LaTeX change. PDFKit found the impact statement on page 9 in all three drafts. Underfull boxes remain; no overfull boxes, oversized floats, missing characters, undefined references or citations. Missing controls, noise, D.3c, secondary outcomes, disclosures and hypothetical results remain placeholders.

| README latexmk layout | Exit | Main / total pages | Printed TBDs, main / total |
|---|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 |

Writer idle at queue `a9d851856120d8d090b5cbeaabe706861721a5c7`. All 61 cards have dispositions including the joint 26 November report. [Post hoc appendix and tables](20261214-writer-round-267e25ea.md) await coordinator review. Digits E2 Q2 remains closed.

[Local -18](https://github.com/dowlingwong/Agent_paper_B/blob/31ed3cf58748ca8e91d7348deb29974c678b457f/reports/20261214-18-admission.md) has synthetic acceptance only. Production remains stopped. Compute -13 needs an accepted runner on main and coordinator `run_id` and `stage_manifest` for Ada deployment, replay, isolation and costing.

[Compute's last job record](https://github.com/dowlingwong/Agent_paper_B/blob/75997fa31/reports/20261214-round-close-d.md): `d3c-smoke-launch-05-20261214a` STOP after 2/8 engineering campaigns. Driver 2146224 and proposer 3443900 ended, both leases released, 6.3733 cumulative GPU-hours reported. No active Paper B job recorded. HTCondor `760341.0` is foreign. [Compute -10](https://github.com/dowlingwong/Agent_paper_B/blob/a9d851856120d8d090b5cbeaabe706861721a5c7/tasks/compute/20261213-10-d3c-launch.md#L306-L321) owns route 1. Check reviewed harness and driver pins, supersession rows, four-arm rehearsal before any lease and a fresh binding before attempt 6. No retry by Writer.
