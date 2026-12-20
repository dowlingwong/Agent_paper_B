# Owner authorization · B/C SSH recovery, reconciliation and alerting · 20 Dec 2026 (01:09 CET record)

The owner explicitly authorises Paper B/C SSH recovery, reconciliation and alerting. These are **standing instructions for the Coordinator and Compute.**

## What stays untouched

- Live §4A, the relay and every other job are preserved. **D.3c stays deferred.**

## Recovery rules

1. **Never replay a submit after transport loss.**
2. **Freeze the affected dispatch on any ambiguous intent.** Hold that unit, and do not resolve it by guessing.
3. **Verify by stable key against two independent sources:**
   - *either* the queue **and** the history;
   - *or* the remote session **and** the durable manifest, outputs and receipts.

   Both include the last submitted IDs.
4. **After recovery:**
   - resume monitoring the existing IDs;
   - dispatch only work that is **proven untouched and authorised**, and only through the sole supervisor.
5. **On errors,** signal the Coordinator and Compute.
6. **Before any Ada submit,** the live journal's `verified_link` must equal the supervisor's `connection_id`. Otherwise wait for recovery. There is no bypass.
7. **No new worker, and no interruption of an active turn.**

## Deployed by the owner

- `pbc-recovery-watch`: status in `.work-edits/pbc-compute-20261220/health.json`, with `incidents.jsonl` written on changes.
- A safe idle-boundary reload for Compute process 35333 (`reload.log`).

## Coordinator verification at 01:09 CET (read-only)

- **health.json:** phase `work`, `issues []`, `changed false`, `verified 157`, `notified 0`; the link field is present.
- **incidents.jsonl:** absent, which is consistent with "written on changes" and no incident so far.
- **reload.log:** "Waiting for idle compute". The reload is pending the idle boundary, and the Coordinator did not interrupt it.
- **tmux sessions present:**
  - `pbc-recovery-watch`, `pbc-recovery-reload` and `pbc-ada-transport`;
  - the §4A sessions `pbc-20261218-63c-relay` and `pbc-4a-space-guard`.
- **Process 35333:** alive.
- **The D.3c Mac suite pane `pbc-20261219-76-ada26-mac-8db7b3b1d` (61394) has ended.** Both `base.status` and `tip.status` are `1` (failures present on both). The ID comparison is still to be recorded by Compute, as a record only.
