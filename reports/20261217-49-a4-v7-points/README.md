# §4A v7 ruling, points 2 and 3 (runner side): code and plants

Code: branch `coord-20261217-49-a4-v7-points`, commit e0e2be93671f74cd34ab5640a463a595244c4253. Old code: 37c2a3100. Linux host deepthought, 17 Dec. Full suite on 2452f3e9e (the later commit changes one new test file): 94 failed, 6504 passed, 29 errors; the 123 failing ids equal those of the base. Merged as fd9471318.

## Point 2, audit CPU

A fit waits, readable, while three busy children burn CPU. Each child writes its own CPU clock; the sum is compared with a reservation of 1.0 CPU-s.

| Plant | Old, independent CPU-s | New, independent CPU-s |
|---|---|---|
| records refused, for good | 2.976 | 0.204, audit error |
| records absent, process alive | 2.996 | 0.209, audit error |
| records cut off | 2.997 | 0.166, audit error |
| refused / absent / cut off, 2 records only | 0.752 / 0.743 / 0.760 | 0.753 / 0.765 / 0.757, limit |
| children missing from the listing after 0.5 s | 2.973 | 0.763, limit |

The gap named by Science was real. A first version of the plant with one child did not show it: the limit per process, which a child inherits, ended it in the old code too (`linux-first-run.log`).

Rule now: a listed process may be left out only if the kernel reports it gone; otherwise the scan is incomplete. An incomplete scan, or a sum below an earlier one, never moves the guard's deadline. Three incomplete scans in a row end the fit with an error.

Found on the way, both fixed: a process name of any user that is not valid UTF-8 raised inside the monitor; an error in the monitor left the fit running.

## Point 3, identity

A wrapper around the worker, in the fit process, writes one receipt per fit when the worker returns, before the result is handed to the cache code: task, configuration digest, seed, metric, worker digest. The digest in cache and records is the digest of that receipt. The runner checks it after every configuration; `check_run_receipts` is for the gate. A result of another seed stored at cache insertion: no complete audit, and refused by the check. The same configuration in both arms: one fit per seed, accepted.
