# compute/20261217-27 — P0 FIRST, before -26 · §4A: hard end of the pair-hours (point 5 of ruling v3) · corrected receipts (tier 2, NO launch)

Science: REVISE on v3 (`reports/20261216-4a-pilot-stage-v3/SCIENCE_RULING_V3.md`). Points 1, 2, 3, 4, 6 are with Local (-24). Yours:

**5. Watchdog.** Today a limit is checked before operations. A stalled call, a slow service start or services left running between two jobs are not bounded.
- `start_services.sh` starts, before the two services, one small watchdog in its own session. It reads the hours already used (same union of service and lease intervals as `_pair_hours_before`), and the total allowed hours from the pins, and sets one absolute deadline. A margin for shutdown (for example 120 s, shown to be enough) is taken off.
- At the deadline it ends the running job through the lease wrapper (TERM, then KILL after the grace time), then both services, checks that the processes of this study on the two cards are gone, and writes stop records and `pair-hours-limit.json`. Partial records stay. It ends only processes named in this study's records with equal start ticks.
- `stop_services.sh` ends the watchdog. If the watchdog dies, no job starts (same check as for the services), and a running batch stops at its next operation.
- The job start also refuses if the remaining time is smaller than the bound of one campaign, as now.
- Test on a test root with a short allowance: service start that never gets healthy; idle services with no job; a proposer call that never returns; normal shutdown before the deadline; watchdog killed. Each: end within the deadline, records kept, cards free of the fake processes, hours counted.

**Receipt 3.** The "start configuration" digest there is SHA-256 of `null`: it is the proposal digest of a row without a proposal. The first difference is the keep decision of trial 8 (F keeps, X discards), which your comparison of execute actions did not show. Correct the receipt with `RECEIPT3_FINDING.md`; from then on take it from Local's pair check.

**Then, after local -24 is on main:** clone, pins, dry runs, one scripted run including the new planted cases that can be shown with the real scripts, receipts, table old to new. `run_blinded_summary.sh` needs new arguments, see local -24.
