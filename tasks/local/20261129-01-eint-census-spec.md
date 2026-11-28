# local/20261129-01 — E-INT census: the bound spec and staging list (R1-PAPERC-EINT-CENSUS)

The census is authorised to run now on one Ada card (R1-PAPERC-EINT-CENSUS; instructions `paperC/docs/PAPERC_EINT_CENSUS_DRAFT_20261127.md`, code
`paperC/src/paperc/eint_batches.py`, `eint_census.py`, desk review ACCEPTED). Compute reports it as not runnable for want of a **bound census spec** and
staged inputs; Ada cards 3–7 are free now (P.4 is stopped). Produce the bound spec: code commit, model and weights digests, dataset and validation
target digests, the fixed allocator memory cap, the fixed effective training-token budget, the matched seeds, the four cells `baseline / A / B / A+B`
(A = batching change, B = larger context), the smoke definition (baseline repeatability, allocator and process-memory sensor, identical validation
targets, receipt completeness), the yield rule (Paper B has priority on Ada; a census attempt lost to yielding is infrastructure), and the exact compute
commands. Development evidence only. Tier-E review; then compute stages and runs the smoke. Priority: after `local/20261128-21`.
