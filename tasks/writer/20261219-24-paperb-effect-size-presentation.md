# writer/20261219-24 — P0 · Paper B LaTeX: effect sizes the reader can use (tier 2)

for: writer · written 01:04 CET 19 Dec · after -23 (published as manuscript main fc3c3dc1a).

Rules for every card of this round (author decision relayed 19 Dec): the §4A confirmation and its audit have absolute priority; compute -63, its locks, budget, blinding, analysis, resources and watch stay exactly as they are; no file of the running confirmation is touched and no closed read is reopened; no B GPU or B host CPU is used. Released or permitted development records only; descriptive only; no new data collection. Canonical files, runbook §4I, PLAN and Paper C's outline/LaTeX are being edited by Codex: do not edit them.

Edit the formal LaTeX of Paper B (manuscript main `fc3c3dc1a`) so that every **released** result shows: the raw unit of the task metric next to the σ-normalised value (state σ and where it comes from); the share of the attainable improvement achieved (and whether that headroom is identifiable from the data, with its uncertainty); cost (runs, calls, GPU or pair-hours) next to the interval; tail risk (worst-case and lower-tail quantiles, share of starts that lose); and the negative and null results with the same prominence as the positive ones. Use only released numbers (trace each to commit and path as in `docs/proof-checks.md`); keep every confirmation `\TBD` and the blinding; keep the 8-page body. Both anonymous builds must pass. Report on `coord/writer`.

## Addendum 1 · 01:06 CET 19 Dec · C1 acceptance counts (relayed source correction)

Where the text uses the C1 acceptances: they are the published C1 Sweep 2 summary over seven main tasks (`docs/r1/reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md` §3.1; `generated/c1-pooled.tex`): 520 accepted = 188 with Δ ≤ 0 + 162 with 0 < Δ < δ + 170 with Δ ≥ δ; 1,695 rejected, 617 with Δ > 0, 174 of them ≥ δ. Z = 1,446 / 2,215 is a pooled denominator and does not separate exact zeros from the negative tail among the accepted: do not state a zero or severe-loss share that the summaries do not identify; say it is not identifiable (bounds only after Science checks Local -65). Published summaries only; no C1 read.

## Addendum 2 · 01:18 CET 19 Dec · do not wait

Do not wait for -66, -68, -70 or any new analysis: deliver -24 with released results only. After my acceptance I publish the manuscript and update the research repo's `papers/manuscript` pin (now 3476f259) to the published SHA.
