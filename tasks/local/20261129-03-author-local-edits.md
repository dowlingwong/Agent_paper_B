# local/20261129-03 — the author's 29 Nov local edits: two separate units

The author's Mac checkout has uncommitted edits (backed up without touching the working tree on `local-edits-20261129` @ `9e8bce12`, base `8ca2c86c`):
**Unit A — DeepSeek Harness for Compute (docs only):** PLAN row R1-COMPUTE-DSH ("author, 28 Nov 2026, in Codex chat"), compute SOUL, README launcher,
canon README, runbook lines. Reconcile onto current main as one docs-only unit; the PLAN heading must take the next free letter (28 Nov "(h)" is already
"D.3 revision 6 signed"); PLAN additions only. Content check under R1-CODEX-RECORDED-SIGNATURES; tier-S review; the coordinator publishes.
**Unit B — D.3 report wording (`r1/c3/d3_analysis.py`, `r1/tests/test_d3_analysis.py`):** removes the generated outcome readings (`READING_TEXT`) so the
report does not generate manuscript conclusions ("Row IDs are routing metadata"). The author asked for this fix to be reviewed separately and rebound
("D.3 报告文案修复单独审阅和重新绑定"). `d3_analysis.py` and its tests are pinned by sha256 in frozen D.3 rev 6 §14, so: make the reviewed code unit
(tier E, full suite), then state exactly what rebinding needs (a rev 7 whose only substantive change is the two pins, or another route the frozen text
allows) and draft it; the author signs it.
The P.4 edits in that snapshot (`dataset.py`, `trackp.py`, tests) are superseded by the reviewed guard fix on `main` (`67292ac4`); do not carry them.
Priority: Unit B first (it touches the D.3 pins), then Unit A.
