# local/20261213-07 — Paper C Q2 design revision: added controls and precision simulation (Design role, parallel)

Supersedes the remaining scope of local/20261210-03 (Q2 design 40eb133d). Planning revision d24a0159efe51d4ca382e2299a9fb592050d93fa:
canon/PAPER_C_PLAN.md §3 "Q2", runbook §4D and §6. Revise the digits E2 specification: frozen weighted depth-one tree on 24 dev roots with
weights, 8-root leaf minimum, tie rules, leave-one-root-out stability; attribution checks (matched immediate-target tree with identical
features/capacity, constant-action or rate-matched feature-blind comparator); sampling of one eligible late E2 decision per fresh root
(≤ 10 worker credits left), empty-root receipts, A/A, two paired repetitions, ten paired terminal audit seeds; oriented score Z_i equally
weighted by root. Precision simulation with sparse switches, exact ties, intra-root variation, attrition and alternative effects; costs;
what contradicts the prediction; require ≥ 8 changed late-half dev roots. Batch unit per BATCH_EXECUTION §1 (4 roots). Design only — no
collection (needs both B milestones, resource review and its own signed stage). Report with review.

## REASSIGNED 13 Dec 04:37 (coordinator) → Writer in the Design role (`writer/20261213-05` / `-06`). Local: do not start this card.
