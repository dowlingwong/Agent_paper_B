# G.5 S13 CPU-set leases — independent review

- **Task:** `compute/20261201-05` — G.5 S13 CPU-set locks: hold them now, and audit every TASL-2
  attempt (evidence-admission hold).
- **Base:** `origin/main` `b732de8f5d6d42761f663bc8dd03002b62141203`.
- **Reviewed tip:** `origin/compute-20261201-05-g5-s13-locks`
  `4a4dada665af7a768f491738bf09430d22c022bf`.
- **Review branch:** `compute-20261201-05-g5-s13-locks-review`.
- **Task card:** `tasks/compute/20261201-05-g5-s13-locks.md` on `origin/coord/coordinator`.
- **Signed text:** S13 "Signed text (not rendered or checked by the code)" in
  `docs/r1/authorizations/c3_t1_labels_20261128.md` on `origin/main`, sha256
  `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`.

## Method

Read-only review from a fresh worktree of the unit branch; the existing worktree was not modified.
I read the card, the signed S13 text, all five unit files, and the relevant `g5_job.py` /
`run_cpuset_check.sh`. I recounted the ledger, checked it for duplicate or missing rows, compared
all 28 finished job records with `audit-data.json`, compared the ledger with the card/RECORD table,
checked the pairwise interval non-overlap, and checked the per-node audit-plan chunk counts. I also
ran read-only SSH to TASL-2 to confirm the live holder, the running attempt, the sealed hashes, the
plan hashes, and the absence of `seal-node`/assembly artefacts. I re-ran `collect.py` on TASL-2
through stdin and it reproduced `audit-data.json` byte-for-byte (sha256
`8660702980d83398f876b94e592583c737e83d858c6e69e7790645d13836d7d5`). I recomputed the unit's
`SHA256SUMS` (all four entries match).

## Findings

1. **Minor — the engineering-P11 line citation is wrong, and Gap 2 contradicts §2.** RECORD.md §2
   (line 50) and Gap 2 (line 106) cite `.g5_job.py:1420` for the engineering-P11 CPU-set leases.
   In the actual launch checkout `/home/dowling/r1_tracks/t1_tasl/paper_g5_launch_20261128`
   (HEAD `2178bc6e1`) and at the signed `paper_commit` `a70c8872`, the P11 block is
   `g5_job.py:1414-1418`; the lease call is line 1416. Line 1420 is the addendum
   `cpu_preflight`. The leading dot is also a typo. The substantive claim is correct — main-run
   jobs take only `gpu0.lock`; addenda take the S13 leases at line 1401; engineering P11 takes
   them at 1416 — but the citation should be fixed, and Gap 2's "only for addenda" should say
   "only for addenda or engineering P11".

2. **Minor — the running row's provenance is mislabelled.** The ledger's running row says
   `"gpu0_lock": "held by pid 152551 per job record"`, but no `job_record.json` exists for that
   attempt yet; the PID comes from `attempt.json`. `collect.py` also hard-codes the running row's
   `affinity` as `[0..7]` rather than reading a record. The values are true — at review time
   `taskset -pc 152551` returned `0-7`, and `fuser -v` showed PID 152551 on `gpu0.lock` — but the
   stated source is inaccurate.

3. **Note — refused launches are outside the stated scope but are not mentioned.** The run root
   contains seven `_refusals/*.json` files with `stop_class: refused_before_run`; they made no
   `attempt-*` directory. The audit scopes itself explicitly to `g5_tasl_job_record/1` (28) plus
   the one running attempt, so 29 is correct for attempts that ran. The record should say in one
   sentence that refused launches are excluded, so "every G.5 TASL-2 attempt" is not read as
   including them.

4. **Note — historical "not held" is derived, not observed interval by interval.** For the 27
   attempts before the coordinator's 15:20:38Z check, "not held" rests on the launch code path and
   the absence of an operator-holder record, not on a per-interval `ps`/`/proc/locks` sample. The
   record discloses this basis in §2 and Gap 3, and the conclusion is defensible; "not held by the
   job; no operator holder recorded" would be more precise than the bare "not held".

5. **Note — `collect.py` would double-count the running attempt after it finishes.** The script
   appends the `attempt.json` row whenever that file exists, without checking for a matching
   `job_record.json`. It reproduced `audit-data.json` exactly while the attempt was running, but a
   post-completion rerun would emit both the globbed job record and the attempt row for the same
   attempt. This is a reproducibility caveat, not a snapshot error.

6. **Note — the holder PID is in the audit/holder record, not in the job's launch record.** PID
   151840 is in RECORD.md §1 and `g5_s13_locks.log`, but the running attempt's `attempt.json` and
   its eventual `job_record.json` carry no operator-holder field (the main-run path leaves
   `cpu_leases` absent). If the card's "record the holder PIDs in the launch record" means the job
   record, this is only partially met. Also, "held for its whole duration" for the running attempt
   is forward-looking; at review time it had been held from before start and was still held.

## Verified correct

- **Item 1.** The record truthfully reports that `campaigns-wave2` ended 15:29:53Z and the holder
  acquired both CPU-set leases at 15:31:58Z, after the job; it says the later lock does not cure
  the completed job. The release mechanism (create `g5_s13_locks.release`; holder exits and
  releases) is described and matches the holder script. Live checks: tmux
  `g5-s13-locks-20261201`; holder PID 151840; both `cpus-0-3.lock` (inode 120088404) and
  `cpus-4-7.lock` (inode 120088438) held; release file absent; `fuser -v` shows 151840 on both.
- **Item 2.** The ledger has 29 unique rows, 28 finished plus 1 running, and the table has 29
  rows; all 29 ledger rows match `audit-data.json`, all 28 finished rows match the actual
  `job_record.json` files exactly, and all 29 table rows match the ledger. There are no
  duplicates. The plan chunk counts account for the extra `mlgym_breakout_minatar/audits-wave2/
  chunk-1` (its wave-2 plan declares 2 chunks); all other audit waves declare 1. The running
  attempt is the only attempt directory without a `job_record.json` (it has `attempt.json`).
  Pairwise intervals do not overlap. Start/end, affinity 0-7, `gpu0.lock` lease PID and CPU-set
  status are present for every row.
- **Code claims.** `cpu_leases` is absent from all 28 finished records. `g5_job.py` takes
  `gpu0.lock` for every job (line 1398), the S13 leases for addenda (line 1401), and the
  engineering-P11 leases at lines 1414-1418; main-run evidence jobs take no CPU-set lease.
- **Co-tenancy.** The four expansion `g1b-x-tasl-20261126-a` jobs ended 2026-11-27 (latest
  18:16:19Z), before the first G.5 attempt at 2026-11-28T20:44:28Z. The houseprice CPU-set check
  ran 2026-11-28T00:14:01-00:15:34Z and held all three locks: the capture's
  `cpuset_lease_state.txt` shows fds 7/8/9 on `gpu0.lock`, `cpus-0-3.lock` and `cpus-4-7.lock`,
  and `/proc/locks` shows the three flock holders (PIDs 982208/982209/982210) on those inodes.
  Other users' CPU use is left "unknown, not assumed".
- **Admission hold.** There is no `_node` seal and no assembly/label-table artefact for
  `mlgym_houseprice`; its sealed tree contains only the attempt-level seals (campaigns-wave1,
  campaigns-wave2, audits-wave1), and the running audits-wave2 attempt is not sealed yet. The
  claim that no `seal-node`, `assemble` or label-table admission was run is supported.
- **Hashes.** RECORD.md §4 matches the files: signed note `4000c1db...`; campaigns-wave2 sealed
  `SHA256SUMS` `1a2032c3...`; `out.tar` `570147b3...`; `job_record.json` `7c7ba1ca...`;
  `diagnostics.json` `e7d1af83...`; `SEAL_RECEIPT.json` `439716fa...`; audits-wave2
  `plan_index.json` `04485d99...`; `plan.tar` `cef044a6...`; `attempt.json` `29842a80...`. The
  sealed `SHA256SUMS` verifies 3/3. The unit's own `SHA256SUMS` verifies 4/4 (`RECORD.md`,
  `g5_tasl2_attempt_ledger.json`, `audit-data.json`, `collect.py`).

The substantive audit is sound: the 28 completed attempts did not hold the S13 CPU-set leases,
the running attempt is covered by the operator holder, and `mlgym_houseprice` is correctly held
out of the label table. The corrections above are wording/provenance fixes, not changes to the
findings.

FINAL VERDICT: ACCEPTED WITH MINORS @ 4a4dada665af7a768f491738bf09430d22c022bf
