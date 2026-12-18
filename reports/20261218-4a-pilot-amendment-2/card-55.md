# compute/20261217-55 — P0 · §4A variance pilot: the one audit, its seal, the blinded summary

Released 03:38 CET 18 Dec by the Coordinator after report 3c4659fcf (112 COMPLETE, 56 pairs pass, services stopped, digests `d87db102…` checked: schema v1, 112 unique keys, 56 F + 56 X, digests and byte counts only).

Authority: PLAN rows R1-B-4A-VARIANCE-PILOT and -A1. Root `/var/tmp/pbc-20261217-39-a4`, deepthought2. **One audit, no repeat, no second start.** 1,680 fits, 4.3 CPU-hours, scope cutoff 15,480 s.

1. **Before:** 112 COMPLETE, 56 pairs pass, copies of all pairs verified on both hosts, services stopped and recorded, no process of ours, no session of ours left; **open a new anchor session `pbc-a4-anchor-3` first and keep it until step 5 is done** (every scope lives only while a session of ours lives), 25 digests, `src` clean, boot id 35895e6e-…, no folder `audit`. `forecast-digests.json` on the root equals ``65107da571bdc67b18d67a1e299999982cf36389:reports/20261218-45-a4-pilot-complete/forecast-digests.json`` byte for byte. CPUs 80-87: look at the load of others; if they are busy, report before you start. A difference: no start.
2. `scripts/run_audit.sh pbc-20261217-55-audit --forecast-digests-commit `65107da571bdc67b18d67a1e299999982cf36389:reports/20261218-45-a4-pilot-complete/forecast-digests.json`` in a detached tmux session, output into files of mode 0600. Return code after one minute, then every 5 minutes: only the return code and `fits_started` and `charged_cpu_seconds` of the state file.
3. **After the end**, whatever the status: return code, status name, fits, CPU-seconds, number of failures, digests. Copy to deepthought and verify. `audit-seal.json` into your report. Nothing from `audit_records.json`, the cache, the receipts or private errors is opened or printed.
   An interrupted or stopped audit: leave everything, report. No second start under any name.
4. **Stop here.** I publish the seal, then release step 5 with its commit <SEAL>.
5. `scripts/run_blinded_summary.sh pbc-20261217-55-summary --audit-seal-commit <SEAL> --forecast-digests-commit `65107da571bdc67b18d67a1e299999982cf36389:reports/20261218-45-a4-pilot-complete/forecast-digests.json` --audits … --plan … --plan-sha256 … --out summary.json --private-errors <a private folder outside the public receipt folders>`. Report return code, status name, the summary file, `summary-receipt.json`. Then `make_publication_list.sh` with `--summary summary.json`.

## Addendum 1 · 03:46 CET · report c082bd392 accepted: correct stop; build the final copy list now; no audit yet

You did the right thing. The cause is my card -45: at the end it said "relay to the last verified copy" and did not name the relay's `--finalize`. Keep the anchor `pbc-a4-anchor-3`, the scope record and the lock file as they are.

**Now (preparation, no audit):** run the released `relay_durable_copy.py --finalize` once with the same source root, copy root and hosts as relay-2, in a detached session, logging into a new file. It copies the shared records, builds `durable-copy/records.sha256` on the source, copies and verifies it on both hosts and writes `durable-copy/FINAL.json`. Report its last log line (expect `FINAL_VERIFIED … pairs=56`), the list sha256, inventory count and sha, and `verify-list` of that list on both roots. If any step fails: stop, report, change nothing.

**Do not start the audit.** Whether the refused start counts as the single audit goes to Science now (amendment 2). I release the start, or not, with its ruling.
