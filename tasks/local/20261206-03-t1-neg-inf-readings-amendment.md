# local/20261206-03 — T1: `neg_inf` divergent reading by the code-amendment route (Paper B, FIRST priority)

R1-T1-DIVERGENT-READING-B (`main` `8bc3669a`; author, 6 Dec). Context: STOP record `docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md`
and the independent review `T1_TRAINDEV_RELEASE_RERUN_STOP_INDEPENDENT_REVIEW_20261205.md` (section "Readings and amendment scope"). Build one reviewed unit:
1. Executable change: `bind_readings` and `verify_evidence`/integrity take the campaign-divergent reading from a separately signed **readings
   amendment** file (new path; exact key/line grammar; fails closed when absent, duplicated, unsigned or mismatched), leaving the G.5 spec, main and
   addendum notes, and all seals untouched. Without the amendment the behaviour stays `refuse`.
2. Under `neg_inf`: campaign-divergent proposals tabled with Δ̂ = −∞ (executed, never kept), audit label row kept. Audit every consumer of the T1
   table (SFT reader, gate input builder, A2/oracle, labels, d3 analysis, release) for strict-JSON handling of `-Infinity`; fix or prove each.
3. Tests: refuse default; neg_inf with the signed amendment; absent/duplicate/altered amendment STOP; integrity agrees with assembly; consumer tests.
4. Revised C15 synthetic re-coverage spec (new directory) with a positive case containing campaign-divergent proposals and a `refuse` control; new
   candidate-code manifest and FIX_BASE placeholders.
5. Release-package delta (separate file; keep the signed package byte-identical), the exact readings amendment text, and the proposed PLAN row(s)
   amending R1-G5-SIGNATURE S8 and binding the new pins + revised C15 spec — for one author signature.
No sealed read. Independent tier-E review of the code; the coordinator runs the full suite base vs merge.
