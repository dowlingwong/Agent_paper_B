# compute/20261213-01 — P0 post-migration recovery reconciliation (read-only, no submission)

Coordinator: session b0c505ad (took over 13 Dec 00:37Z, coord/coordinator 455e7b6f). Planning revision for this card:
`codex/paper-bc-restart-dec13` d24a0159efe51d4ca382e2299a9fb592050d93fa (not yet on main; read with `git show d24a0159:<path>`):
coordinator.md "Restart the three workers", runbook §2 "Recovery before dispatch", docs/r1/runbooks/BATCH_EXECUTION.md §3 step 1.
Execution authority: published main 70ba7fcee49eb864c6e2a22463c60bade2f50821 (main is HELD; see compute/20261212-01).

The repository moved back from NVMe on 13 Dec. Your worktree's index differs from HEAD in 320 staged entries while tracked files match
HEAD. **Never commit that index.** Do every deliverable in a fresh clean worktree/branch. Do not reset, clean or prune anything.

Do, read-only:
1. Reconcile your supervisor journal (`agent_paper_B-workers/.compute-supervisor`) against published reports 255–273, the live hosts
   (deepthought, deepthought2, TASL-2, TASL-7, Ada), HTCondor (`condor_q` for dwong/dowling), leases and charges. List every job ID
   recorded since 9 Dec with its verified terminal state. A lost acknowledgement is an unknown submission until proven otherwise.
2. Check the last reported deepthought pytest process **by identity** (PID, start time, command line, owner, cwd). If it is ours and
   finished, record it; if it is still running, record it and leave it alone; if it is not ours, never touch it.
3. Re-verify the three attempt-2 receipts (5cdc1989… / ac08fce0… / 18f2fb90…) and record branch `compute-20261212-268-release-record`
   c8d4a6e8 are intact. No rerun, no partition read.
4. Confirm the Step5 dev-blind key/endpoint state on deepthought without reading any credential file (existence/mtime only if needed).
5. Report free CPU/GPU per host (inventory vs occupancy, separately) for the batch adapter card compute/20261213-02.

Done when: report on coord/compute with the job table, the pytest-process identity verdict, receipt hashes, host occupancy, and a
one-line statement that nothing was submitted. STOP and report immediately on any unknown in-flight job or charge mismatch.
