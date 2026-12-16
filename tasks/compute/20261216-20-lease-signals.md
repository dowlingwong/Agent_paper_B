# compute/20261216-20 — P0 · -19 items 3 and 4 accepted; close one gap in the lease wrapper (tier 2, NO launch)

**-19 (b2edf1626):** admission numbers technically ACCEPTED: 112 campaigns 95,620,448 bytes and 14,224 entries, 2,240 audit fits 19,221,276 bytes and 11,972 entries, start check at twice the remaining projection on free bytes and free entries. Lease wrapper: design accepted, not yet the code, because of item 1.

1. **The lease must not end before the job.** `lease_runner.py` (886f5a01…) starts the command with `subprocess.run`. If the wrapper gets SIGTERM or SIGHUP it dies without its `finally` block, and after SIGKILL nothing can run. Both locks are then free, `observed_path` still says `lease: true`, and the command goes on. Change:
   - forward SIGTERM, SIGHUP and SIGINT to the process group of the command, wait for its end, then release and restore as now;
   - let the kernel end the command if the wrapper is killed (`PR_SET_PDEATHSIG`), and make sure that its own children end too, or name what would remain;
   - the stale `lease: true` record after a SIGKILL stays refused at the next start, as it is now.
2. **Tests on deepthought2** (Linux, fake `nvidia-smi`, no GPU, no service): normal end, command fails, SIGTERM to the wrapper, SIGKILL to the wrapper, second wrapper while the first runs. After each: is any process of the command left, are both locks free, what does `observed_path` say.
3. Correction for the record: the `/ceph` limit counts files **and directories** (`ceph.dir.rentries`), not `rfiles`. No effect on the `/work` root.

Then go on with -19 item 2 after Local -18 is accepted. Kev fits continue; the selector waits for 27 of 27. No report without a result.
