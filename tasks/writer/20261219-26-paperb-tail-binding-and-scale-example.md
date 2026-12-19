# writer/20261219-26 — P0 · Paper B follow-up: bind the D.3 tail placeholder; 0.20σ in task units (tier 2)

for: writer · written 01:23 CET 19 Dec · before -25 (which waits for C). -63 first; no file of the running confirmation; blind fields unchanged; published label summaries only, no C1 read, no rerun for writing; no edit of the online slides.

**Part A — owns the one new placeholder of -24** (appendix: live D.3 A5−A2 worst start, lower quantiles, loss counts; manuscript main `7918fca3a`). It is filled **only after** Local -65 and -66 are accepted by me and, where needed, checked by Science; I will add their commits here. Then fill: minimum, lower quantiles, wins/ties/losses, the tail sensitivities (-66 addendum 1, labelled post hoc) and the cost split that the evidence supports; for every item that cannot be identified, say why. Until then the placeholder stays.

**Part B — can be done now, independently.** Convert the confirmation's pre-set 0.20σ band into each task's raw unit (accuracy percentage points, or AUC) using the **published fixed task scales** (the σ per task fixed in the released confirmation records at research main `66f9a4c13`: stage records v1–v3, `prediction.json`, `analysis-config.json`; cite commit, path and value). Put it in B's interpretation paragraph or an appendix table, stated as **a scale example of the overall (equal-task) interval only**: no per-task test, not applied to D.3, no confirmation value. Keep 8 body pages; both anonymous builds must pass.

**Part C — standalone captions.** Following §4I "Reporting and acceptance", give the figures and tables touched in -24 and Part B captions (or a short report text) that can be read without an oral explanation: comparator, raw change, task SD and source, paired uncertainty, margin, runs/calls/cost together.

Report on `coord/writer`; Part B and C may be delivered first, Part A as an addendum later.

## Addendum 1 · 01:31 CET 19 Dec · sources for Part B (from Codex's independent check, `coord/infra` 45bd76e5c `reports/20261219-03-writer-unit-check.md`)

Margin 0.20 from the approved `analysis-config.json` (sha 87d2db99…, at research `f8a4762cb`); the seven fixed task scales from `docs/r1/reports/d3_g2_20261127/d3_constants.json` (sha 4f5f686b…, at `66f9a4c13`), the same constants bound by the final pins `199b9e76…`. Codex's illustration (0.20 × σ, ×100 for accuracy): Digits 0.132266 pp, Breast-w 0.001248 AUC, Climate 0.001094 AUC, Credit 0.002923 AUC, Ionosphere 0.008475 AUC, Sonar 0.009278 AUC, Tabular 0.071228 pp. Recompute them yourself from the file and say if anything differs. Part A: -65 is delivered (`coord/local` a40a9574f); its severe-loss bounds are with Science (case 20261219-b-c1-loss-bounds); -66 not yet delivered — Part A stays open.

## Addendum 2 · 01:33 CET 19 Dec · Part A may start for the D.3 items

Local -66 accepted (`coord/local` c81dd882b, `reports/20261219-66-d3b-a5-a2-concentration-divergence.md`): fill the D.3 tail placeholder from it — median 0σ, W/T/L 43/44/39 on exact endpoints, positive and negative sums and their concentration, the three post hoc sensitivities (each labelled post hoc; the full estimate +0.2309σ [+0.0285, +0.4334] stands), the three-arm positive/negative parts and same-final-configuration rates, costs as released. Say explicitly that first divergence is **not comparable for all 126 pairs** (no released aligned pre-action trace; coverage 0/126). The minimum and lower quantiles only from that report. The C1 severe-loss bounds of -65 wait for Science (case 20261219-b-c1-loss-bounds); leave that cell open until I add the verdict.
