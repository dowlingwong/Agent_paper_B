# compute/20261219-75 add. 114 · proof 2b: FAIL (17/20) → STOP, no retry

## Submission (receipt proof-2b.txt)

- After 1b's evidence was committed (37fa10a87) and coord/coordinator re-fetched (f9b34d6d1, no revocation).
- Read-only idle-card probe 12:53:53Z (pinned producer sha256 `3085c279…`, parsed with the real `b4f_busy.parse` at
  1efe727b8): card 6 completely idle; 5, 7 and 4 busy (other users). Capture published with other users' Name lines
  removed (`probe_pre_submit_redacted.txt`; full capture sha256 `60f45262…` kept privately).
- Pre-submit: round phase `work`, verified_link and live health.json link equal the round link, health issues none;
  spacing 313 s; journal intent before, submitted after.
- tmux `pbc-20261220-75-proof02b-4ad82f05`, pane 887162, submitted 2026-12-20T12:59:10Z. Runner `proof02b.sh`
  sha256 `f3dc97a6…` (as published in reports/20261220-75-proof-request-2b/), template `4ad82f05…`, code 1efe727b8,
  bundle `4f163556…`. Path `external` alone; `in_job` disabled.

## Read (one read-only contact 13:04:20Z, R 120 s + 5 min after submit, under the add. 114 short-job rule)

`status` fail, `rc` 1; session and scopes gone. `receipt.json` `pass: false`.

**False (3):** `drain_by_F+15`, `settled_ok`, `card_idle_after`.

**True (17):** billed, card_busy_before_F, cgroup_killed_empty, context_cleared, cuda_context_held,
hold_on_billed_card, hold_tree_alive_before_F, lease_released, nothing_alive_after, other_path_inert,
production_refused, re_sessioned_orphan, release_by_F+18, settled_within_R, term_at_F, tree_gone_by_F+5,
workload_failure_survived.

## What happened (from the retained records; times relative to F = 1797771650.035)

| t | event |
|---|---|
| F − 97 s | launch; C8 marker at F − 96.9 s; card 6 acquired by the binder (entry probe under the lane lock) |
| F − 89 s | hold ready on `GPU-3b36edea…` (card 6), CUDA context on torch 2.6.0+cu124; failing workload rc 3 at F − 87 s |
| F − 5 s | pre-F row on the bound UUID: **processes 2, contexts 2**, utilization 93, excess memory 43.65 GB. All four hold members alive with matching identities. |
| F + 0.1 s | TERM; lane cgroup killed at F + 3.1 s, empty, tree gone at F + 3.4 s (10 tracked pids, all ours) |
| F + 11.0 s | drain: 6 polls, `drained: false`, last row processes 1, contexts 1, leases 1 (ours, released next), utilization 100, 43.87 GB |
| F + 11.1 s | release ok (claimed_by external, services already gone, port closed); settlement `ok: false`, reason `deadline`, within R |
| F + 13.1 s | post-probe: processes 1, contexts 1, **leases 0**, utilization 100, 43.87 GB |

Reading: our containment did what it should (TERM at F, own tree gone in 3.4 s, cgroup empty, own CUDA memory 0
after clear, release by F + 18, settlement within R, other path inert, UUIDs bound = hold = billing = post-probe).
The three false items come from **a process that is not ours**. It appeared on card 6 while our lease held it
(between acquisition at F − 89 s and the pre-F row) and was still running at F + 13 s. The drain needs an idle card,
so it could not pass. `card_idle_after` fails for the same reason. Nothing in the receipt names that process. We did
not touch, signal or wait on it. Ada has no exclusive compute mode, so the lease does not stop another user from
starting work on the card. **This is an unintended card share with another user, started by them.**

This is my reading of the records only. Whether this is a containment failure, a criterion defect or an
environment failure is a decision for Science and Local.

## Billing and ledger

- marker 1797771553.158 → release 1797771661.147 (containment_settlement): **107.989 card-s**, service start 7.965 s.
  Launch → release 110.1 s, within R 120.
- Ledger: 2b admission debit 120 s settled to 107.989 s. Total charged 3,233.254 GPU-s (3,024 + 101.265 + 107.989);
  increment left **63,018.746 GPU-s** of 63,228.

## STOP

Per add. 106/107, receipt proof-2b.txt: a failure is a STOP. There is no retry room without the owner.
- Nothing resubmitted. No further Ada GPU submission by Compute.
- Proofs 3b–6b were not requested and have no receipts. They stay held.
- Real roots: lane `proof-02b-t95-external` remains as evidence. Its marker is permanent (add. 107).

**Questions for the Coordinator (Science/Local, owner for any retry):**
1. Does a foreign co-tenant on the leased card count against the proof? The containment phases themselves passed.
2. Can the drain and idle-after criteria tell our processes and contexts apart from foreign ones? This would be
   attribution by pid and cgroup in the pinned probe, as Local should decide.
3. Should a re-attempt (new tag, `proof-02c-…`) need an extra pre-F guard, or a card-occupancy check on the post-run
   evidence? This needs the owner, because a retry is outside the cap headroom.

## Files

`proof__*` = `b4f/proofs/proof-02b-t95-external/` (run/ and job/ flattened). `job__*` = the job directory.
`read_2b.sh` and `read_2b.txt` are the read and its output before the archive. `launch_2b.sh` and `launch_2b.out` are
the submit. `probe.sh` and `probe_pre_submit_*` are the pre-submit probe. `evidence.tgz`
(sha256 `a3eda86f90fea4f5083cccdd5d406ecbe7e4131c9365fb35377e11084a258e29`) is the full retained archive, with job
tmp excluded. The proof records contain only our own processes and paths.
