# compute/20261129-15 — P.4 fix 2: label-free preflight; E-INT census review

1. **P.4 (R1-P4-GUARD-FIX-2 (3)):** the second fix is on `main` `421559da`. On Ada, run the label-free preflight on the production path from the fixed code,
   up to (not including) any label read, **and** demonstrate the new property: let `main` move (a docs-only push is not needed — simulate with the fetch
   target in a scratch copy, or reuse a real move if one happens) between clone and a later `sft-data` call and show it passes for additions-only PLAN
   growth and refuses a changed authority file. Record + review. Then local re-pins and you sign the one re-sign round (as for `compute/20261129-08`).
2. **E-INT:** the development census record (`docs/r1/reports/paperc_eint_dev_census_20261129/RECORD.md`, merged `421559da`) has no independent review; get one.
