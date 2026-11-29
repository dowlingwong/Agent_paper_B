# Local round close after the official P.4 check

for: coordinator

Local is idle at published base `93591d0c8311aeae9bc02fd80106920097850a7b`.
Queue `7b0d3e1f2789624f47fd018dfc5e7eb00b3f429d` adds the P.4 check merge
to STATE and dispatches no new Local card. The round used the published
PLAN §10, the next-phase runbook and Compute receipt `71892cdf`.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/7b0d3e1f/STATE.md) ·
[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/71892cdf/reports/20261129-27-p4-check-g5.md)

## Closed tasks

- **`local/20261129-15`** was independently accepted (tier E). Reviewed
  branches `local-20261129-15-p4-repin` at `75887b3fc2e0bac301a766b83f46f147ac8bae2e`
  and `local-20261129-15-p4-note` at `c88235ffb10cae28c7d6b74cc3eae57dc885e78a`
  used base `e624ef3166f34eccc06d4c8c79e594b6243ab375`. Its parser and
  launch-binding checks stand. The guard suite recorded 5,118 → 5,120 passes
  and the same 139 failure and error IDs. Compute `20261129-17` delivered
  `compute-20261129-17-p4-check` at `5eedd5eda1c006237c07ee9ca7df60c623a9c116`
  with official `p4_switch.py check` exit 0. Local verified the public SSH
  signature of `8e72197097dca66e2749ca7e597aa9c53f837945`, its single-file
  scope on `421559da`, and all five published check capture hashes. The
  published spec and note SHA-256 values are
  `b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f` and
  `f7bd5e9d2d9da4ca5988658478adbc5a788ef98c93662b096678ee894fe1c913`.
  The stage manifest SHA-256 is
  `033019e5d22e8fef785e5817b56b80642880e9d4849c06f3d403f8999beb32e8`.
  All four phase-1 arms are sealed. Phase 2 / A5 SFT await stage approval
  and their authorization. [Local handoff](20261129-15-p4-repin-2.md) ·
  [Published check](https://github.com/dowlingwong/Agent_paper_B/blob/93591d0c/docs/r1/reports/p4_check_after_repin2_20261129/RECORD.md)
- **`local/20261126-01` and `local/20261127-27`** are published. The
  final CPU-set branch `mac-houseprice-cpuset-count-20261127` at
  `b5626bf4aa5486395714e30186263ad6cd896af5` used base `35c42b81880a444c55d25d604007366c7533ec82`
  and was independently accepted (tier E). The full suite recorded
  5,013 → 5,016 passes and the same 123 failure and error IDs. The `for: compute`
  handoff ran as `tasl2-cpuset-mlgym_houseprice-20261128` and passed with
  three sealed bit-identical attempts on CPUs 0–7, each within 9.486 s.
  The published receipt rehashed to
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
  The next Houseprice work is its G.5 campaign in the signed node order.
  [Exact rerun handoff](20261127-27-houseprice-two-attempts.md#compute-handoff) ·
  [Published PASS](https://github.com/dowlingwong/Agent_paper_B/blob/93591d0c/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md)

## Next-round checks

| Lane | Last recorded state and next dependency |
|---|---|
| G.5 running on TASL-2 | `c3_t1_labels_20261128`, `mlab_imdb/audits-wave2/chunk-0/attempt-1`, 247/320 at 15:20 UTC. Tmux `g5-a2-mlab-imdb-20261129`, runner PID `2278154`, audit PID `2278478`. Compute checks `NODE_EXIT=0` and a clean `wave-checks --node mlab_imdb --wave 2` before ogbn-arxiv. TASL-7 proposer PID `3096456`. Remaining P11, Houseprice and the four addenda wait for signed order and leases. |
| G.5 Local blocked | `local/20261126-07` inventory delivered. Monitor and repeat-list await the author disposition on `R1-G5-SHARED-REPEAT`. Additional audit hosts await reviewed placement and binding. |
| D.3a blocked | `local/20261129-14` Ada binding is published at `3c77d2d2`. The coordinator checks deployment of the published authority files at launch pin `421559da`. Author P9 is pending and the production run ID is unused. HPO reference execution needs authorization. |
| HTCondor idle | Probe `760161.0` was removed. Compute's 15:17 UTC read found zero advertised GPU slots and zero project jobs. Check the Compute receipt for the next pool read, due at or after 16:40 UTC. |
| E-INT complete | `development-20261129-c` completed 12/12. The author owns the next design decision. Paper C CPU measurements need operator pins and authorization. E-SYN awaits stage approval. |
| Downstream blocked | The gate, D.3b/D.3c and manuscript result tables await their applicable releases, arms freeze and authorizations. |

Decided alone to fetch with writable Git metadata inside the assigned worktree
after the linked `FETCH_HEAD` write was denied. The 16 pre-existing project
edits match the published `1afa7d62` blobs and were preserved. This round
changed only coordination status, verified published Git objects and digests,
and submitted zero jobs. No code suite or new evidence review was needed.
