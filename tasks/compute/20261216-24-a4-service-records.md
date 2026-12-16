# compute/20261216-24 — P0 FIRST · §4A: two last closures in `a4_job.py`, then stage v3 goes to Science (tier 2, small, NO launch)

**-23 ACCEPTED** (c40c8dfef). I checked the digests on `/work/dwong/pbc-20261216-19-a4` myself: all equal to your table, clone clean at `361e40628`. Two places still depend on an operator doing the right thing:

1. **Service records.** `_pair_hours_before` counts service time only if a record exists. With no record the time is free, without a word. Change: first pair, continuation and resume refuse unless `service-records/` holds an open start record for **both** services (proposer, sidecar), each with UTC start, process id, start ticks and host, and the named processes are alive with the same start ticks. The records are written by the start script itself, before the model loads; the stop script writes the stop record. If such scripts exist from -17, use them and pin them; otherwise add `scripts/start_services.sh` and `scripts/stop_services.sh`. Test them only with the fake services on a test root.
2. **CPU bound of a repeated audit.** `--repeat-cpu-seconds-bound` is chosen by hand and can be too small. Change: the program computes planned fits times the mean CPU seconds per started fit of the interrupted audit, and uses the larger of this and the given value. With zero started fits the given value is required as now.

Planted: no service record; one of two; dead process; bound given as 1 s. Then repeat the scripted run, once, with the new scripts. Nothing else changes: code commit, pin files, manifests, limits.

Report: the changed rows of the pin table (old, new), the new `receipts.json` digest, the result line of the scripted run. No prose beyond that.

Kev: 21 of 27 at the last report. After 27 of 27: worker-success check, then the selector as carded in -12.
