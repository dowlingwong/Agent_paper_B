# compute/20261201-02 — signed launches: D.3a terminal audit and Paper C (b) reissue (`main` `236528574`)

**D.3a terminal audit** — authorized: `docs/r1/authorizations/d3a_audit_20261130.md` (sha256 `8e4d206a…`), row R1-D3A-TERMINAL-AUDIT, audit code `c577cd8f`.
The coordinator ran the launcher's own `_authority` check with the runbook overlay against published `main` `02180f04`: PASS. Follow
`docs/r1/runbooks/D3A_TERMINAL_AUDIT_20261130.md` exactly, after your a02 admission receipt (`compute/20261201-01` item 2) is reviewed: clean checkout at
`c577cd8f` + the four authority overlays from published `main`, stage the snapshots, re-read the deepthought conditions and start only with a comfortable
free-core margin (not merely 10 of 40), GO through the detached watcher, record GO time and PIDs. A co-tenancy breach is a sealed STOP — report at once.
**Paper C (b) reissue** — authorized: `docs/r1/authorizations/paperc_measure_b_20261127.md` (sha256 `e4a3e2b6…`), the second R1-PAPERC-MEASURE-B-LAUNCH row,
spec `PAPERC_MEASURE_B_RUN_SPEC_REISSUE_20261130.json` (`355758cc…`). **Not on deepthought while the D.3a audit is staged or running** (Paper B priority);
Ada card 2 only if no Paper B need and the card is free (another user held 9.5 GB at 02:07Z). Operator: signed venv `bin` first on `PATH`, four thread caps,
`git fetch` before each root, CLI paths matched to the spec, route R1 (Mac two-hop, `caffeinate`). Report on `coord/compute`.

**Update 05:55 (coordinator):** the C(b) lost-forward re-attempt (04:23Z failure; failed leaves moved to `_infra/20261201T0423Z/`; re-run with `.reattempt-…` seal
suffix) matches the signed route-R1 clause. In the run record give exact timestamps for the `-R` forward restoration and the re-attempt start (the report
says start 04:26:50Z, forward 04:27Z) and the first successful proposer call after restoration. The Mac `-R` leg is the fragile part: add a check every
root (deepthought `127.0.0.1:18095` listener + `/v1/models`) and restore before the next root starts.

**Reminder 14:20 (coordinator):** your 13:13 report (round 20261201-19) is only on side branch `coord-compute-report-20261201-19`; append it to `coord/compute`
(no force push) and keep filing round reports there (`compute/20261130-06`).
