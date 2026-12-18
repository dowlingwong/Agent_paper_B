# Paper B §4A · confirmation F, X, L · stage record v3

Case 20261218-b-4a-confirmation-v3. Supersedes v2 (REVISE, request 5ba75cf1…). Only the two points of your v2 ruling change, and the code and pin digests that follow from them. Everything else is v1 sections 1–6 with v2 section 0.

## Your two points on v2

**1. A linked consumption record is never removed.** The post-link cleanup branch is gone (Local -60 addendum 2, branch tip a51f70757e11249709d2c6254bd787beb926c50c). Once `link` has created the final record on the copy root, every later fsync error or stall, verification error, run-root failure, timeout or kill leaves that record and refuses; every later call from either root, through the `/var/tmp` alias, with any job id, refuses `release_already_consumed`. Only a failure before the first final link (probe, temp write or fsync, `link` itself returning an error) leaves no record and may be retried; a timeout that leaves the link uncertain checks for the final name in a bounded child and otherwise refuses as consumed. Linux, two-host layout (Compute -61 addendum 4): directory-fsync error and stall planted after the copy link → refused, copy record kept, later calls from run root, copy root and alias with another job id refused; link error before the link → no record on either root, retry succeeded.

**2. Pre-read checks of the finalized ledger and the prediction, before any record.** The wrapper parses the seal-bound audit plan and requires its campaign entries to equal the roster's 987 admitted ids; it scans every attempt directory and requires for each id contiguous attempts ending in a final attempt with a canonical terminal whose status, task, start seed, manifest digest, start-files digest, prediction-ledger digest, shadow digest, final-snapshot digest and repetition equal the plan's, and the final snapshot bytes and `config_sha256` equal the plan's digests; superseded attempts must be retryable `INFRASTRUCTURE_STOP`s within the two-attempt limit. A missing, extra or changed terminal or attempt refuses `release_ledger_mismatch` before any record. It fetches `prediction.json` and `analysis-config.json` at commit 1bbee0283460019945cc895eeb10e99774976af1 from `origin/coord/coordinator`, requires sha256 43072b05… and 87d2db99…, the prediction schema and the stage roster digest, validates the config with the frozen `validate_config` and requires the root config to equal it; a difference refuses `release_prediction_mismatch` before any record. Both digests go into the release receipt. Mac 50 tests (23 in the release file); Linux at full scale (fixture roster of 329 starts, 987 campaigns, 988 attempts with one retry): normal path, terminal removed, terminal bytes changed, extra attempt, prediction and config digest changed — each refused before any record on either root, 41 + 10 checks.

## Code and pins

Code of the stage: main **e968cc0e555d6523a2ddc6740758e28b41d6cbe7** (= ef936d76b plus the two wrapper files only; matched full suite 94 failed / 6,582 passed / 29 errors, 123 ids = base, 0 new; D8 ok). PINS_PLACEHOLDER

## Request

ACCEPT of the confirmation as one operation: v1 sections 1–6, v2 section 0 and this record. If you see a reachable blocker, name all of them at once with trigger, consequence and smallest remedy.
