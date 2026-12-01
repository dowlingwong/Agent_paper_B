# compute/20261201-03 — D.3a: build the G7 outcome table, then (after the coordinator's GO) the single analysis run

The terminal audit is sealed and accepted (`main` `a72b3026`). Per the signed d3a note (Outputs): the outcome table `r1_d3_outcome/v2` is built only from the
complete design, carries the exact `predeclaration_sha256` `25960536…` in its §8 header, and **the analysis runs once** by `r1/c3/d3_analysis.py` with
`--d3b-not-run not_started`.
**Step 1 (now):** build the G7 outcome table with `r1/c3/d3_outcome_table.py` from the sealed G1 campaign summaries and the sealed audit `out/g7_rows.jsonl`
(`923e4dcd…`), at the pinned code the note binds (P5 inventory covers G7); seal it with `SHA256SUMS`; run every validation the builder offers **without**
running `d3_analysis.py`; record the exact analysis command, interpreter, code commit, input digests and output path you would use. Record + independent
review; report on `coord/compute`.
**Step 2 (only after the coordinator publishes a GO line in a later card):** run `d3_analysis.py` exactly once with the recorded command; seal and report
the outputs as a result (no re-run on any outcome). If anything fails before the analysis produces output, stop and report; do not retry without a card.
