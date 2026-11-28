# Compute round status — 29 November 2026, 00:56 CET

**Result: `compute/20261129-01` is delivered and independently ACCEPTED; G.5
`mlab_cifar10` wave 2 finished clean and `audits-wave2` chunk 0 is running (one planned chunk).
P.4 label-free preflight is blocked on Local's guard fix; E-INT Ada staging is blocked on a
readable data copy; the HTCondor pool read is not due before 00:16Z. No evidence STOP.**

- Round base: `origin/coord/compute` `ba952e6f`; `origin/main` advanced during the round from
  `fd7e98f3` to `2afd8b21` (unrelated E-INT merge; `fd7e98f3` remains the D.3a base).
- Task IDs this round: `compute/20261129-01` (D.3a rev 6 production records, **done, review
  ACCEPTED**); `compute/20261128-24` / `compute/20261126-06` (G.5 main run, continuing);
  `compute/20261129-03` (P.4 label-free preflight, **blocked**); `compute/20261127-28` (E-INT Ada
  staging, **blocked**); `compute/20261128-03` (pool read, not due).

## Finished — `compute/20261129-01`

- Deliverable branch `compute-d3a-prod-rev6-20261129` @
  `722b2e3114f95112e50c133dd00cdf6242b62d59`; review branch
  `compute-d3a-prod-rev6-20261129-review` @ `6c4bb1ab4b23d6d0c958f308cffe321c38e46562`;
  verdict **ACCEPTED** (B1 was two ignored `*.log` captures; both force-added, root seal 75/75,
  capture seal 15/15).
- Manifest `8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257`; exemplar
  `3c588d9b…`; 49-record matrix `ff167545…`; run-ID ledger `462085f8…` (still
  `allocated_unused`); root `SHA256SUMS` `ab7e7a03…`; captures `SHA256SUMS` `05ab8e1c…`.
- Tests: `check_records.py` PASS (49 records); endpoint guard 23 passed; focused D.3 set 97
  passed; environment pin PASS plus two refusal cases (exit 89 before lease); scope/affinity
  parent+child `16-31` in the 20 GiB cgroup. Full detail in
  `reports/20261129-01-d3a-rev6-production.md`.
- Next owner: Local binds `paper_commit`/`run_id` and re-runs P10/P11; then the author signs P9.
  No chunk or production run ID was consumed.

## Running — G.5 `mlab_cifar10`

`campaigns-wave2` finished **clean** at `2026-11-28T23:40:34Z`: `NODE_EXIT=0`, `stop: null`,
`gpu_seconds 3260.7`, `out.tar a452f726…`, `job_record.json 3c97e64d…`,
`diagnostics.json fefca7f6…`. The launch checkout was fetched from `8ca2c86c` to `fd7e98f3`
before the audit; the first audit launch refused before any job with the expected stale-main
message (node log `_logs/mlab_cifar10-20261128T234312Z-1875703.node.log`), no attempt directory
was created.

`audits-wave2` chunk 0 is running after that fetch:

| Field | Value |
|---|---|
| tmux | `g5-a2-mlab-cifar10-20261128` (created 23:43:45Z) |
| wrapper / runner / engine | `1876261` / `1876273` / `1876647` |
| plan | `audits-wave2/plan_index.json`: 1 chunk, 100 groups, 99 units, plan `dc165407…` |
| attempt | `mlab_cifar10/audits-wave2/chunk-0/attempt-1` |
| progress at 23:56Z | 106 rows written; no STOP in the node log |
| journal | intent + submitted for key `g5-a2-mlab-cifar10-20261128` |

After the chunk: `wave-checks` runs automatically; then `seal-node` and `seal-run` in the
`2178bc6e` G.5 base. The next round must check the job before submitting anything else; no second
audit job is to be started for this chunk. `audits-wave2` is the only `mlab_cifar10` wave-2 audit
chunk (`chunks: 1`).

## Blocked / not due

| Item | State | Dependency / owner |
|---|---|---|
| `compute/20261129-03` P.4 label-free preflight | **blocked** | Local's `local/20261129-02` guard fix not on `origin/coord/local`; do not resubmit P.4 under the old spec `0b465954` |
| `compute/20261127-28` E-INT Ada staging | **blocked** | `/home/dowling/r1_trackg_20261117/data/autoresearch_fixedtokens` is not readable as `zli538` (permission denied) and no staged copy exists under `/data1/zli538`; needs an authorized readable copy or a different account. No E-INT job ID. |
| `compute/20261128-03` D.3 pool preflight | not due | next `condor_status` read at/after `2026-11-29T00:16:04Z`; submit only on `Start = true` |
| `compute/20261128-21` pool cadence | not due | at most every 3 h; no state change recorded |
| P.4 other arms | blocked | corrected pin and a STOP-free first arm |
| G.5 addenda / TASL-7 audit chunks | blocked | main run release of TASL-2 CPU sets and the TASL-7 server lease |
| D.3b / D.3c | blocked | frozen arms + their authorizations; D.3c also G.5 |
| Paper C 3B / E-INT census | blocked | readable data, exact smoke spec and separate authority |

**Idle:** Ada cards 2, 6 and 7 are empty, but no Paper B card fits them (P.4 waits on Local, E-INT
on data); TASL-7's card is held by the G.5 proposer `server-1`; TASL-2 CPUs 0–7 are held by the
audit chunk; CPU 16–31 are free (only the short engineering checks used them). deepthought has no
Paper B job.

**Journal:** three P.4 keys and the G.5 wave-2 key are `submitted`; the audit key
`g5-a2-mlab-cifar10-20261128` is `submitted` with run dir
`…/mlab_cifar10/audits-wave2/chunk-0/attempt-1`. No intent is pending.

**Decided alone:** to fetch `origin/main` into the G.5 launch checkout after the stale-ref refusal
(no signed value changed; the first launch created no attempt), to retry the same stable audit key
rather than create a new one, and to close the D.3a record after the independent review even though
`origin/main` had advanced (the record's base remains `fd7e98f3`, an ancestor).

**Rows (g) acknowledged:** placement free within the rows; no request edited for a slot; no
wall-clock limit decided anything; no sealed/test/label value read; no other user's process
touched. Five orphaned `fake_llama.py` endpoint-guard test servers from earlier runs were stopped
and recorded in the D.3a record.
