# local/20261201-05 — G.5 node 8 (autoresearch): the G5-ARPEND A completion record that clears STOP 15

Compute's round 20261201-23: `check-ar-record` prints `STOP 15: exactly one completion record G5_AR_PREREQUISITES_<YYYYMMDD>.md must be on published main;
found 0`. The signed note's P9/P10 and the node's tails/environment/host-check/noise-floor copy all resolve through that record; the coordinator never carded
it (coordinator miss). Assemble the record exactly as the signed note and G5-ARPEND A require: the AR G.1b REL-T1-G1B copy of the sealed run
`g1b-ar-tasl-20261122-a` (produced by Compute under `compute/20261201-06` with `g5_relcopy.py`), its independent copy review naming the digests, the D21
verdict, the P10 tail declaration from that summary, and the environment `ar-cond7a` binding (R1-G1B-AR-ENV / R1-G1B-AR-PY). Draft the record with every
digest; independent tier-E review; the coordinator publishes it on `main`; then Compute re-runs `check-ar-record` before launching node 8. Priority: after
nothing else urgent — first for Local.

**Update 19:45 (coordinator):** the author declared **P10 = Gaussian** for `autoresearch_fixedtokens` — PLAN row **R1-G5-TAILS-AR** on `main` `88ff2ec0`. Bind it
in the completion record `G5_AR_PREREQUISITES_<YYYYMMDD>.md` (with the D6 copy, its review, the D21 verdict and the environment binding), independent tier-E
review, deliver; the coordinator publishes it and Compute re-runs `check-ar-record`. Priority: first for Local.
