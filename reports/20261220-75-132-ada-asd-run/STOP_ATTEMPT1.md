# compute/20261219-75 add. 132 step 5 · Ada CPU-only A/S/δ run · attempt 1 STOP (runtime probe), no measurement

| Field | Value |
|---|---|
| Remote ID | tmux `pbc-20261220-75-r178-ladder-01e23e4cc`, pane 2944624 (submitted 17:42:40Z; journal intent + submitted) |
| Code / harness | `01e23e4cc` / `9bb41680` (code manifest `ok`, harness HEAD verified) |
| Result | **STOP, exit 5 at the interpreter probe**, 0.42 s after start (stamps: started 17:42:40.242Z, staging_end 17:42:40.663Z). The session was gone at the 18:05:52Z read. |
| Exposure | none: no measurement part started (no `settle`, `delta`, `audit` or `summary` log), no GPU, no lease, no card, nothing sent anywhere |
| Real roots | lanes, leases, lane-markers and proofs listed before and after the job: **identical** |
| Leftovers | none of the job. The one `/proc` match in the read was the read's own `grep` (its command line contains the key) |
| Job dir | 50,562,079 bytes in the b4f scratch area (kept as evidence) |
| GPU ledger | no charge |

**Cause.** The probe that picks the interpreter imports `r1.c3.b4f_executor`. That import chain reaches
`r1/harness.py:25`, which needs `AR_HARNESS_ROOT`. The script sets that variable only inside `run()` for the
measurement parts, not for the probe (`cpu.sh:42`). Both pinned candidates (`venv-9bb4168` Python 3.11.12,
`trackp-gpu-50238e5a` Python 3.12.10) were therefore refused with
`RuntimeError: harness src not found at <job>/autoresearch_harness/src; set AR_HARNESS_ROOT`. The script then
stopped as designed (`no runtime`, exit 5). The Mac smoke run had `AR_HARNESS_ROOT` set in the outer
environment, so it did not exercise this path. This is the rehearsal gap: the real probe was never run without
the outer variable.

**Prepared correction (not submitted).** `cpu.sh` sha256 `6736af8a…1089` → `fbe5d835d6345a104ca7bf9f06c9906034cf54325c1b61c15f4a634c3ff84998`:
1. the probe gets `AR_HARNESS_ROOT="$J/harness"`, the same value `run()` uses (line 42);
2. the leftover check uses `pgrep -a -f` instead of `grep` on `/proc/*/cmdline`, which matched its own command line
   (line 79).

Nothing else changes: the code, the harness, the measurement parts and the scope are the same. Diff: `cpu.sh.diff`.

**Held.** Add. 129/130 bind **one** Ada CPU-only run. This attempt measured nothing, but a second run is a new
submission, so I have not made it. **Coordinator: authorize attempt 2** with the corrected `cpu.sh`, a new
key and job dir. It would run once, ≥ 5 min spacing, read on the next turn. Until then A, S and δ stay at
their provisional bounds (A 606 s, S 10 s, δ 6 s), and the startup-fit question is open.

**Add. 133 full suite (reported here, as promised in 7a8bdbfe0):** full b4f suite on `1b9ba6e89`: **905 passed,
5 skipped, 0 failed** (17:53–18:02Z, Mac, detached).

Evidence: `read.out` (18:05:52Z), `read2.out` (18:11:18Z), both read-only, one contact each, spacing guard
passed, both links equal (`issues: []`).
