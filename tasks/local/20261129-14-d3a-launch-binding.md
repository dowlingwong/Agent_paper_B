# local/20261129-14 — D.3a: bind the launch commit, P10/P11, review → author P9

Everything D.3a needs is on `main` `421559da`: frozen rev 7 (`25960536…`), step (8) on rev 7, the D.3a note rebound to the Ada records (P1–P8 PASS), the Ada
engineering-ID production records, the endpoint guard. Bind `paper_commit` to the exact launch commit (`421559da`, or a docs-only descendant you name), run
**P10** (the verify-seed disjointness check of §4.1) and **P11** (`d3_analysis.py` sha256 = rev 7 §14 `e10118d3…` and its tests pass) at that commit and
record the outputs; leave `run_id` pending (R1-D3A-RUNID-HOLD: filled at P9). Tier-E review, `approved: false`. Then I bring the note to the author for P9.
Priority: first.
