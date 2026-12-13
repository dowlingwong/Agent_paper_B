# Matched full suite — status at report time

- Detached tmux session: `pb-compute-04-suite-20261213`
- Base checkout: `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/base-20261213-04-21a47d9e` @ 21a47d9e
- Tip checkout: `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-20261213-04` @ 95722c4fc9ddcdf4b76463e9503f3bba04db3375
- Command: see `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/run-suite-04.sh`
- At 2026-12-13T06:16Z: base running (75 %), log `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/suite-04-20261213/suite-base.txt`

The base and tip runs were sequential in the detached session; logs and status files were written under `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/suite-04-20261213/`.

## Final (collected 2026-12-13T06:55Z)

- Base `21a47d9e`: ended `2026-12-13T06:19:24Z`, rc=1, `89 failed, 5730 passed, 183 skipped, 2 warnings, 25 errors` (114 unique FAILED/ERROR IDs).
- Tip `95722c4fc`: ended `2026-12-13T06:49:54Z`, rc=1, `89 failed, 5752 passed, 183 skipped, 2 warnings, 25 errors` (same 114 unique IDs).
- Delta: **0 new, 0 missing**; sorted-ID `diff -u` empty; the tip has 22 more passes.
- Captures copied to `evidence/suite-base.txt` (sha256 `8584f920…`) and `evidence/suite-tip.txt` (sha256 `87c66686…`); comparison in `evidence/suite-compare.txt`.

