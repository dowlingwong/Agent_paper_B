# compute/20261213-18 — full matched-suite addendum: 0 new FAILED/ERROR ids

**for: coordinator** · **Task.** `compute/20261213-18`, batch scheduler GPU conditions C1–C4
(engineering, inert code; no pilot campaign, no evidence value read). This addendum closes the one
outstanding acceptance item of report `reports/20261213-18-batch-gpu-conditions.md`: the full matched
`r1/tests` suite. The original report is unchanged.

## Stated before the work

- **Task ID.** `compute/20261213-18` (suite addendum).
- **Base SHAs.** This addendum is based on `origin/coord/compute` `f1883100f`; the code branch under
  test is `compute-20261213-18-batch-gpu-conditions` @ `b0953f47d` (parent `c30c2e49e`, the card's
  code base `90f25c5c9` plus the docs-only PLAN row). `origin/coord/coordinator` `8796a70bd`.
- **Existing work resumed.** The suite was started by the previous round in detached run
  `run-suite-18.sh`; this round collected the finished result. No rerun, no same-root rerun.

## Result (five lines)

- **The full matched suite is complete: 0 new and 0 missing FAILED/ERROR ids.**
- Base `c30c2e49e`: 163 failed, 5,994 passed, 186 skipped, 25 errors, rc=1 (1,536.74 s).
- Tip `b0953f47d`: 163 failed, 6,002 passed, 186 skipped, 25 errors, rc=1 (1,570.83 s).
- Both lanes list the **same 188 ids** (163 FAILED + 25 ERROR), compared after stripping the
  pytest message suffix; `tip − base = 0`, `base − tip = 0`.
- The 8 extra passes are the new C2/C3/C4 tests added by the branch; they add no failure/error id.
  **The zero-new-id acceptance condition is met.**

## Exact command and lanes

- Command (both lanes, serial, fresh `TMPDIR`): `python -m pytest -q -p no:cacheprovider -rfE
  --continue-on-collection-errors r1/tests`.
- Base lane: `/private/tmp/pb-compute-18-base` @ `c30c2e49e`, started `2026-12-13T16:13:16Z`,
  ended `16:38:53Z`; `base.status`.
- Tip lane: `/private/tmp/pb-compute-18-batch` @ `b0953f47d`, started `16:38:53Z`, ended
  `17:05:05Z`; `tip.status`, `ALLDONE`.
- Evidence directory: `$PAPERB_COMPUTE_STATE/suite-18-20261213/` (not committed; machine-local
  journal evidence, hashes below).

## Failure-ID comparison

| Item | Value |
|---|---|
| Base `FAILED` / `ERROR` | 163 / 25 |
| Tip `FAILED` / `ERROR` | 163 / 25 |
| Unique base ids / unique tip ids | 188 / 188 |
| New ids (`tip − base`) | **0** |
| Missing ids (`base − tip`) | **0** |
| Ids containing a space in a parametrised name (compared verbatim) | 5, present in both lanes |

## Evidence hashes (sha256)

| File | sha256 |
|---|---|
| `base.status` | `6a2bbc8acb46770111fdf0b52678b1166b7dbc4ec7776c8b53e5917a667ef98a` |
| `tip.status` | `0834a183325813b59bb3328e7c1335e0eaad1142e73a87ec0ad9fb83ee4d4c0d` |
| `suite-base.txt` | `9b143fcde22671413443fb350f2e821d2754f3ae5dfe55fe24026e663ac308d0` |
| `suite-tip.txt` | `7574335b5f1dff67a90ff8b99fd52be599c97d9841b378a58d727c9657c167f9` |
| `ALLDONE` | `f9fb120f1265474605b12fdc81245f2165a18c3cf517319bf760b7b9dd4b80ce` |

## Review and existing acceptance state

- Independent review of the code unit: **ACCEPT WITH MINORS** (`evidence/independent-review.md`,
  sha256 `91bd95ced470cc515eca4bd217d8e4ff50f969cb720726b8b67ff0cad71da255`; findings 1–7, none
  a correctness blocker). Findings 1, 2 and 5 are for the coordinator to accept or card before the
  pilot; Compute's dispositions are in the original report.
- Focused batch tests: **358 passed, 0 failed** (all `r1/tests/test_batch_*`).
- The code and C1 evidence hashes are unchanged since the review; no code was touched after it.
- C1 GPU accounting: PASS on Ada attempt b (`0.050629` GPU-h, `nvidia_smi_session`, independent
  lower bound `0.03355`).

## What happens next

1. Coordinator tier-E re-check of `b0953f47d`, the review, and this addendum; accept findings 1, 2
   and 5 or card them.
2. Only then may the budget pilot use the scheduler; the pilot launch note must declare the C4
   `BATCH_GPU_HOURS` limits.
3. No further Compute action on `-18`; the next ready cards are `-10` (D.3c addendum, blocked on the
   TASL-7 attestation) and `-14` (read-only storage inventory).

## Decided alone

Collected the already-finished detached suite instead of rerunning it; compared ids verbatim after
removing only pytest's trailing message text, so the five parametrised ids with spaces are compared
as exact ids. Reported the base and tip summary counts separately from the id sets because the tip
runs eight additional passing tests. No code, host, lease or remote job was touched.
