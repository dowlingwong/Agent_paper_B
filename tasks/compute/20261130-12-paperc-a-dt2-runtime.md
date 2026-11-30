# compute/20261130-12 — Paper C (a) retry: deepthought2 runtime attestation and timing (R1-PAPERC-A-DT2); then relaunch when published

1. On deepthought2: attest the runtime (same procedure as `compute/20261130-03`) with the one-thread caps; record `runtime_sha256`, `nproc`, current load and
   co-tenants, the idle 64-CPU set you propose, `/ceph` space. Time 3 single-threaded digits_mlp and tabular_mlp worker runs from the plan's first jobs
   (label-free, outside the attempt tree) to show each finishes far inside the 600 s worker limit at the proposed worker count; if not, propose fewer workers.
2. Hand the values to `local/20261130-15`.
3. After the coordinator publishes the re-rendered note and `R1-PAPERC-MEASURE-A-RELAUNCH`, relaunch (a) on deepthought2 from a clean checkout of the new
   `paper_commit`, pinned to the chosen ≤ 64-CPU set, fresh attempt id (`…-a02`), and watch load: if deepthought2's load from this run exceeds 64 or a Paper B
   job needs the CPUs, stop and report. Report start, progress and any STOP on `coord/compute`.
Also fold into `compute/20261130-11`'s report: whether (b)'s single-root workers on deepthought need the same thread cap (one `train.py` at a time).
