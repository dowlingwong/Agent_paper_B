# G.5 S13 CPU-set leases — operator hold and TASL-2 attempt audit

**Task.** `compute/20261201-05` (priority first). **Base.** `origin/main` `b732de8f5d6d42761f663bc8dd03002b62141203`
(1 Dec 2026, 16:20 CET). **Runbook.** Next-phase §7 worker cycle; signed G.5 note
`docs/r1/authorizations/c3_t1_labels_20261128.md` (sha256 `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`),
S13 "Signed text (not rendered or checked by the code)". **Host.** TASL-2. **Kind.** read-only audit; one operator
lock holder (tmux).

**Result in one line.** From `2026-12-01T15:31:58Z` both CPU-set leases `cpus-0-3.lock` and `cpus-4-7.lock` are
held by operator flock PID **151840** (tmux `g5-s13-locks-20261201`, journal key `g5-s13-locks-20261201`); the
read-only audit of all **29** G.5 TASL-2 attempts since the main run started (`2026-11-28T20:44:28Z`) shows that
**none of the 28 completed attempts held the CPU-set leases**, while `gpu0.lock` is recorded for every one of them
by lease PID. **`mlgym_houseprice` wave-2 is not admitted to the label table**; no attempt was moved, re-run or
unsealed.

## 1. Operator hold (item 1)

The card was issued at 15:20:38Z while `mlgym_houseprice/campaigns-wave2` was running (14:51:43–15:29:53Z). That job
finished at **15:29:53Z**, before this worker could install the holder; the completed attempt therefore remains in
the audit below as **not holding the CPU-set leases**. A later lock does not cure it.

At **15:31:58Z** the operator holder acquired both CPU-set leases by `flock -n` on inherited descriptors and keeps
them held:

| Item | Value |
|---|---|
| tmux session | `g5-s13-locks-20261201` (pane 151838, holder 151840) |
| Script | `/home/dowling/r1_tracks/t1_tasl/operator_20261201/g5_s13_locks.sh` |
| Log | `/home/dowling/r1_tracks/t1_tasl/operator_20261201/g5_s13_locks.log` |
| Release | create `/home/dowling/r1_tracks/t1_tasl/operator_20261201/g5_s13_locks.release`; the holder then releases and exits |
| Held | `cpus-0-3.lock` (inode 120088404), `cpus-4-7.lock` (inode 120088438) |
| Verified | `fuser -v` at 15:34:46Z shows PID 151840 on both files |

From now on every G.5 TASL-2 job must start while these two leases are held by the operator holder (and the job
takes `gpu0.lock` itself), and the holder PIDs go into the launch record. The release file is the only way to
release before the next job; do not start a G.5 job before re-acquiring.

## 2. Read-only audit of every G.5 TASL-2 attempt (item 2)

Scope: every `g5_tasl_job_record/1` under
`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128/`, 28 finished records, plus the one attempt running at
audit time (29 total). Source: the job records and `attempt.json`; no sealed `out.tar` was opened.

### Lock columns

- **`gpu0.lock`** — the job record's `lease` names the PID that acquired it. `g5_job.py` takes this lease for the
  job's duration; the attempts do not overlap (checked pairwise), consistent with the recorded serialization.
- **`cpus-0-3.lock` / `cpus-4-7.lock`** — the main-run launch path does not take them: `cpu_leases` is absent from
  all 28 records, and in `g5_job.py` the CPU-set leases are taken only for an addendum (`g5_job.py:1401`) and for
  the engineering P11 scope (`g5_job.py:1414–1418`, the lease call at line 1416; line 1420 is the addendum
  `cpu_preflight`). No operator holder is recorded for any of the 28 attempts, and the only direct check available
  to this round (coordinator, 15:20:38Z) found both files held by nobody during `campaigns-wave2`. They are
  therefore reported **not held**, not "unknown".
- **The running attempt** `mlgym_houseprice/audits-wave2/chunk-0/attempt-1` started at 15:32:53Z, after the operator
  holder took both CPU leases at 15:31:58Z, so it is the first attempt with the CPU-set leases held for its whole
  duration. Its `gpu0.lock` holder `152551` comes from `attempt.json` (the job has not written its `job_record.json`
  yet); its affinity `0-7` comes from the launch `taskset` and the host-side process check, not from a job record.

### Attempt table

| Attempt | Start (UTC) | End (UTC) | Affinity | `gpu0.lock` holder | CPU-set leases held |
|---|---|---|---|---|---|
| `mlab_cifar10/campaigns-wave1/attempt-1` | 2026-11-28T20:44:28Z | 2026-11-28T21:08:58Z | 0-7 | pid 1762429 | no |
| `mlab_cifar10/audits-wave1/chunk-0/attempt-1` | 2026-11-28T21:10:01Z | 2026-11-28T22:09:58Z | 0-7 | pid 1777339 | no |
| `mlab_cifar10/campaigns-wave2/attempt-1` | 2026-11-28T22:46:13Z | 2026-11-28T23:40:34Z | 0-7 | pid 1836089 | no |
| `mlab_cifar10/audits-wave2/chunk-0/attempt-1` | 2026-11-28T23:43:47Z | 2026-11-29T01:50:44Z | 0-7 | pid 1876273 | no |
| `mlab_imdb/campaigns-wave1/attempt-1` | 2026-11-29T01:54:14Z | 2026-11-29T02:54:56Z | 0-7 | pid 1974060 | no |
| `mlab_imdb/audits-wave1/chunk-0/attempt-1` | 2026-11-29T03:10:33Z | 2026-11-29T09:56:56Z | 0-7 | pid 2016178 | no |
| `mlab_imdb/campaigns-wave2/attempt-1` | 2026-11-29T10:02:24Z | 2026-11-29T11:30:28Z | 0-7 | pid 2231136 | no |
| `mlab_imdb/audits-wave2/chunk-0/attempt-1` | 2026-11-29T11:31:26Z | 2026-11-29T16:31:15Z | 0-7 | pid 2278154 | no |
| `mlab_ogbn_arxiv/campaigns-wave1/attempt-1` | 2026-11-29T16:33:43Z | 2026-11-29T17:11:00Z | 0-7 | pid 2430689 | no |
| `mlab_ogbn_arxiv/audits-wave1/chunk-0/attempt-1` | 2026-11-29T17:23:17Z | 2026-11-29T18:52:27Z | 0-7 | pid 2458331 | no |
| `mlab_ogbn_arxiv/campaigns-wave2/attempt-1` | 2026-11-29T19:09:51Z | 2026-11-29T20:22:51Z | 0-7 | pid 2521158 | no |
| `mlab_ogbn_arxiv/audits-wave2/chunk-0/attempt-1` | 2026-11-29T20:38:18Z | 2026-11-29T22:42:55Z | 0-7 | pid 2567441 | no |
| `mlgym_cifar10/campaigns-wave1/attempt-1` | 2026-11-29T22:46:23Z | 2026-11-29T23:23:35Z | 0-7 | pid 2650723 | no |
| `mlgym_cifar10/audits-wave1/chunk-0/attempt-1` | 2026-11-29T23:24:55Z | 2026-11-30T02:19:09Z | 0-7 | pid 2672308 | no |
| `mlgym_cifar10/campaigns-wave2/attempt-1` | 2026-11-30T02:28:19Z | 2026-11-30T03:30:38Z | 0-7 | pid 2774229 | no |
| `mlgym_cifar10/audits-wave2/chunk-0/attempt-1` | 2026-11-30T03:55:53Z | 2026-11-30T07:29:00Z | 0-7 | pid 2820879 | no |
| `mlgym_fmnist/campaigns-wave1/attempt-1` | 2026-11-30T07:43:55Z | 2026-11-30T08:13:34Z | 0-7 | pid 2956124 | no |
| `mlgym_fmnist/audits-wave1/chunk-0/attempt-1` | 2026-11-30T08:23:11Z | 2026-11-30T10:32:20Z | 0-7 | pid 2978492 | no |
| `mlgym_fmnist/campaigns-wave2/attempt-1` | 2026-11-30T11:04:44Z | 2026-11-30T12:06:02Z | 0-7 | pid 3069291 | no |
| `mlgym_fmnist/audits-wave2/chunk-0/attempt-1` | 2026-11-30T12:22:18Z | 2026-11-30T16:24:53Z | 0-7 | pid 3112066 | no |
| `mlgym_breakout_minatar/campaigns-wave1/attempt-1` | 2026-11-30T16:26:16Z | 2026-11-30T17:17:09Z | 0-7 | pid 3256631 | no |
| `mlgym_breakout_minatar/audits-wave1/chunk-0/attempt-1` | 2026-11-30T17:18:49Z | 2026-11-30T22:18:42Z | 0-7 | pid 3298980 | no |
| `mlgym_breakout_minatar/campaigns-wave2/attempt-1` | 2026-12-01T02:19:59Z | 2026-12-01T04:10:44Z | 0-7 | pid 3670604 | no |
| `mlgym_breakout_minatar/audits-wave2/chunk-0/attempt-1` | 2026-12-01T04:24:19Z | 2026-12-01T10:59:36Z | 0-7 | pid 3767165 | no |
| `mlgym_breakout_minatar/audits-wave2/chunk-1/attempt-1` | 2026-12-01T11:02:19Z | 2026-12-01T13:36:05Z | 0-7 | pid 4127296 | no |
| `mlgym_houseprice/campaigns-wave1/attempt-1` | 2026-12-01T13:39:01Z | 2026-12-01T13:56:51Z | 0-7 | pid 76299 | no |
| `mlgym_houseprice/audits-wave1/chunk-0/attempt-1` | 2026-12-01T14:14:58Z | 2026-12-01T14:43:33Z | 0-7 | pid 95309 | no |
| `mlgym_houseprice/campaigns-wave2/attempt-1` | 2026-12-01T14:51:43Z | 2026-12-01T15:29:53Z | 0-7 | pid 127979 | no |
| `mlgym_houseprice/audits-wave2/chunk-0/attempt-1` | 2026-12-01T15:32:53Z | running | 0-7 | pid 152551 (attempt.json; no job record yet) | yes (holder 151840) |

### Other processes on CPUs 0-7 during these attempts

| Source | Finding |
|---|---|
| Our own G.5 jobs | No two attempts overlap (pairwise interval check); `gpu0.lock` serializes them. |
| Expansion G.1b | `g1b-x-tasl-20261126-a`: MetaMaze (CPUs 0-3) ended 2026-11-27T06:36:33Z, Forest Cover (4-7) 2026-11-27T15:28:46Z, ETTh1 (16-31) 2026-11-27T00:34:07Z, Titanic (12-15) 2026-11-27T18:16:19Z. All ended before the first G.5 attempt (2026-11-28T20:44:28Z); **no overlap**. |
| Houseprice CPU-set check (prerequisite, not a G.5 attempt) | `tasl2-cpuset-mlgym_houseprice-20261128`, 3 sealed attempts 2026-11-28T00:14:01Z–00:15:34Z, affinity 0-7. The driver record shows `leases_held=2026-11-28T00:14:01Z` and `leases_released=...00:15:34Z`; it took `gpu0.lock`, `cpus-0-3.lock` and `cpus-4-7.lock` (`run_cpuset_check.sh` fds 7/8/9). It ended before the first G.5 attempt. |
| Other users' processes | **Unknown, not assumed.** The CPU-node job records carry only `{"device": "cpu"}` under `foreign_checks`, with no process list; no `ps` or cotenancy sample exists for these intervals in the operator records. The host had 2 users and load 1.76 at 15:34:46Z, but that is not attempt-time evidence. |

### Gaps found

1. **S13 non-compliance for all 28 completed TASL-2 attempts.** No CPU-set lease was held for any of them; the
   launcher does not take the leases for main-run jobs and the operator did not hold them. This is a process/code
   gap, not a claim about the runs' outcomes. Whether it affects evidence admission is the author's disposition.
2. **The code gap is specific:** `g5_job.py:1401` takes the two S13 leases for addenda and `g5_job.py:1414–1418`
   for the engineering P11 scope; main-run jobs take only `gpu0.lock`. A reviewed code unit would make every
   TASL-2 job take all three, or the operator holder above must wrap every launch.
3. `gpu0.lock` itself is reported held for every attempt by its recorded lease PID. This is the job record's own
   statement and is consistent with the non-overlapping intervals; no separate `/proc/locks` capture exists for
   the historical attempts.
4. **Provenance of "not held".** For the 28 completed attempts this is derived from the code path plus the absence
   of any operator-holder record, not from a per-interval `/proc/locks` observation. The coordinator's 15:20:38Z
   check is the one direct observation, for `campaigns-wave2` only.
5. **Pre-run refusals are outside the 28+1 scope.** `_refusals/` holds seven records. Four are bare
   `refused_before_run` JSON objects with no job record (`mlab_imdb`, three `mlgym_cifar10`); three are full
   `g5_tasl_job_record/1` refusal records with `started_utc` and a `gpu0.lock` lease but no `attempt-*` directory
   and no engine run (`mlab_ogbn_arxiv` 2026-11-29T17:22:53Z pid 2457743; `mlgym_fmnist` 2026-11-30T07:43:23Z pid
   2955190; `mlgym_houseprice` 2026-12-01T14:51:21Z pid 127441, which held `gpu0.lock` for 22 s before the real
   `campaigns-wave2` attempt started). None is an attempt and none is counted in the 28+1; they are named here so the
   scope is explicit.
6. **Collector caveat.** `collect.py` adds the running attempt whenever its `attempt.json` exists, so a rerun after
   that attempt finishes would count it twice; rerun only against a snapshot that still matches this audit time.

## 3. Normal seal procedure continued, admission held (item 3)

- `mlgym_houseprice/campaigns-wave2/attempt-1` finished `engine_rc 0`, `stop: null`, 15:29:53Z; `SHA256SUMS` 3/3
  verified; sealed at **15:32:35Z** under
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/mlgym_houseprice/campaigns-wave2/attempt-1/`.
  `SEAL_RECEIPT.json` sha256 `439716fa6e2af8110731b84ead20df2f177661c6ae04fdd464e616a9963fc17f`.
- `mlgym_houseprice/audits-wave2/chunk-0/attempt-1` was then launched at **15:32:51Z**
  (journal key `g5-a2-mlgym-houseprice-audits2-c0-20261201`); plan `chunks: 1`, `units: 92`, `groups: 93`, K = 10;
  `plan_index.json` sha256 `04485d99dff385f007f18229c642f3070862fa17bb3fb52af6164f387c28ff53`, `plan.tar` sha256
  `cef044a6cd986ceb9b75585177ad74899d67132b72c63be656775eadfdd586fe`.
- **No `seal-node`, `assemble`, or label-table admission for `mlgym_houseprice` was run.** Its wave-1 and wave-2
  attempts are held pending the author's disposition. The running audits-wave2 attempt will be sealed under the
  normal procedure and then also held.

## 4. Hashes and records

| Item | sha256 |
|---|---|
| Signed G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| `campaigns-wave2` sealed `SHA256SUMS` | `1a2032c30a16ffad8968400a7b4bd66738b68f571b7489082cdf805e5edeeba3` |
| `campaigns-wave2` `out.tar` | `570147b3632f42a5a8e0db374e0cd36d173f9ccd9cbf60dfe5d3a8316a630e5b` |
| `campaigns-wave2` `job_record.json` | `7c7ba1ca0f7d6fe01732e91ba818e6d53ae164c91c50aec85a6f98d71737d8f6` |
| `campaigns-wave2` `diagnostics.json` | `e7d1af830574bc8c0b73bffe3cc1d12e6f3fc534dd886fdfa8db415354c23067` |
| `campaigns-wave2` `SEAL_RECEIPT.json` | `439716fa6e2af8110731b84ead20df2f177661c6ae04fdd464e616a9963fc17f` |
| `audits-wave2` `plan_index.json` | `04485d99dff385f007f18229c642f3070862fa17bb3fb52af6164f387c28ff53` |
| `audits-wave2` `plan.tar` | `cef044a6cd986ceb9b75585177ad74899d67132b72c63be656775eadfdd586fe` |
| `audits-wave2` attempt.json | `29842a808d4bf1ca3f68f3aab42583245fd1567e2b32b15c0b2f8465b8b14958` |
| attempt ledger (`g5_tasl2_attempt_ledger.json`) | see `SHA256SUMS` in this directory |

`audit-data.json` is the raw collector output (job records, attempt metadata, cpuset-check and expansion records);
`collect.py` is the exact read-only collector. `g5_tasl2_attempt_ledger.json` is the derived 29-row ledger.

## 5. Decided alone

Acquired the two CPU-set leases with an operator holder after the running job had already finished (a later hold
cannot cure the past, and this is recorded); did not restart or move any job; sealed `campaigns-wave2` under the
normal procedure; launched `audits-wave2` chunk 0 (the plan has one chunk) while keeping the holder; kept
`mlgym_houseprice` out of the label table; treated other users' CPU use as unknown rather than inferring it from
the host's current load.

## 6. What happens next

1. **Held:** `seal-node` / assembly / label-table admission for `mlgym_houseprice` until the author's disposition
   on the S13 gap. The author item is with the coordinator.
2. **Running:** `g5-a2-mlgym-houseprice-audits2-c0-20261201` (g5_tasl.py 152551, audit 152868); on exit, seal the
   attempt, run `wave-checks --wave 2`, then hold node assembly. Do not duplicate or restart it.
3. **Lock holder:** `g5-s13-locks-20261201` PID 151840 holds both CPU leases. Release by creating
   `/home/dowling/r1_tracks/t1_tasl/operator_20261201/g5_s13_locks.release` only after the next G.5 TASL-2 job has
   ended; a new launch must not begin while the holder is absent.
4. **Node 8** (`autoresearch_fixedtokens`) remains blocked by STOP 15 until the AR completion record is published;
   `compute/20261201-06` is the next card for its REL-T1-G1B copy.
