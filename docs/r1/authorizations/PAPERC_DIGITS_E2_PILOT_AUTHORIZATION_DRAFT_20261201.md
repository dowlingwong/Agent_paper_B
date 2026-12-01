# Paper C digits E2 relevance pilot launch authorization draft

```text
stage: paperc_digits_e2_relevance_pilot
task: local/20261201-04
approved: false
signed_by: pending
paper_commit: 7824c24d19365b9369a17e7cf7f662a20003458b
spec_path: docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_SPEC_DRAFT_20261201.json
spec_sha256: 8068ab1f5689e43ccfaa513a4d80b7086722c48afaad2c394c230f998c78a99d
review_path: docs/r1/reviews/PAPERC_DIGITS_E2_PILOT_REVIEW_20261201.md
review_sha256: pending
```

R1-PAPERC-E2-STAGE-A approves the scope and ceiling of the fixed 60-root development
pilot in §1 of the reviewed design. Run `digits_mlp` at one starting configuration
with paired train and split seeds, SPT-1 and `h = 0`. Use the separate measured
start, default execute-if-valid E1, append-only summary memory and the G2 digits
constant prior with the declared 0.15 floor. The pinned harness Bayesian threshold
keeps iff the forecasted increment exceeds zero. Record all root proposal exits,
the eligible first and last budgeted comparisons, forecasts and action masks.
Forks, restore, prospective runs and model training on the collected records
require separate authorization.
[Reviewed design](../../../paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md)

## Code, inputs and charges

The spec binds the executable paper commit, harness commit, G2 constants, C1
noise table, reviewed design, analysis and runner hashes, and the base seed
registry plus the additive E2 extension. Do the overlap check before launch.
The deterministic manifest explicitly enumerates all 60 campaign IDs, paired
worker seeds, ten audit seeds per root, potential D26 keys per trial and revision,
and the bootstrap key. The start configuration is the pinned digits default
`train.py` and is bound by the exact canonical configuration SHA-256.

The runner permits 20 candidate-run charges, 80 manager calls and one start per
root. Every trial starts with a charged call. The 80-index guard is therefore
redundant with the call cap. The pinned structured-schema parser records parse
failures. The bounded D25 inactive-key revision loop charges each call. There are
no client or transport retries. The roster is serial, with a single persistent
attempt ID and no reuse or retry of a claimed attempt. The run stage is bounded
by 4,800 calls and 13,860 CPU executions, including all 60 starts, 1,200 candidate
runs and up to 12,600 fresh audit executions. Both candidate and audit workers
retain the 600-second T0 execution budget.

Stakes use K = 10 fresh joint validation seeds, shared across every distinct
retained configuration and its predecessor within a root. Audit observations
stay outside the campaign state. The summary uses the declared 0.25, 0.5 and
1.0 σ bands, pooled counts and campaign-cluster CR1/Wilson intervals. Report
root completion, per-trial and per-budget coverage, proposal exits, missing
forecasts, audited edges, post-first median sensitivity and the 9,999-draw
cluster bootstrap including zero-edge roots. Use C1's frozen 0.137205 σ_d
regret or the 0.5 σ_d retained increment floor, as predeclared. Report
`relevance unevaluated` when the declared thresholds or coverage do not resolve
the question. A relevance pass returns to the coordinator for the next decision.

## Resource admission and preflight

The proposed resource window uses **deepthought2** for one CPU worker, with
63 admitted logical CPUs, at least ten reserved within that affinity, single
threads and load ≤ 64. Use the reviewed C(a) retry environment and check the
exact interpreter, prefix, package-list fingerprint and package versions. The
proposer is one **RTX 6000 Ada on ucrtasl**, card 2, serving
`llamacpp/gemma4_31b` with thinking off. The candidate route is R1, a Compute-managed
two-hop Mac loopback forward between **deepthought2** and **ucrtasl** on
18095. The model, process binary, library manifest, GPU UUID, lease and server
settings are pinned in the spec. The C(b) receipt witnessed this server on the
deepthought-to-Ada route. Compute must verify the deepthought2 leg, availability
and bindings for this pilot. [Runtime basis](../reports/paperc_measure_a_dt2_20261130/captures/RUNTIME.json)
[Proposer basis](paperc_measure_b_20261127.md)

Before signing, obtain Compute's label-free binding preflight for the complete
candidate route and launch command. Before dispatch, confirm Paper B can spare
both resources. Check live dispatch, job journal, assigned affinity, one-thread
settings, load, GPU UUID, lease, exact server identity and loaded libraries,
thinking off, loopback listeners and free space. The read-only probe must verify
this Python runtime, the checkout pins and starting config, the local/forwarded
health endpoints and the exact route with the proposed server. A busy window
defers dispatch. Keep Paper B priority across G.5, P.4, D.3 and arms work.

Compute owns an atomic JSON admission receipt outside the attempt trees. Include
`attempt_id`, `cpu_host`, `paper_b_clear`, the sorted integer `affinity` list,
`proposer_host`, `route`, `gpu_uuid`, `lease_path`, `gguf_sha256`, `server_sha256`,
`server_libraries_sha256`, `server_settings`, `base_url`, live `server_pid`,
`compute_job_id` and `checked_utc`. Keep the lease, forward and live admission
valid throughout the run. Replace the receipt atomically with
`paper_b_clear: false` or send SIGTERM when Paper B needs the window. The
runner yields before the next proposal, trial or audit execution, preserves
all records and seals the outputs. The runner also checks load at those
boundaries. Loss of the server or forward ends and seals the attempt. Any new
attempt requires the coordinator to account for spent calls and executions
before seeking a new launch decision.

## Signed operation and sealing

After independent acceptance and Compute's binding receipt, the coordinator
publishes this note at
`docs/r1/authorizations/paperc_digits_e2_pilot_20261201.md` with approval and
signature filled, and publishes `R1-PAPERC-E2-PILOT-LAUNCH` with the signed
note's SHA-256. The stage approval alone leaves the runtime gate closed.

Run from the clean pinned paper checkout on deepthought2 with the pinned
harness checkout. Prepare the existing top-level output and seal parents,
verify all three attempt destinations are fresh, and record the journal ID
before dispatch. Use the eligible affinity set from the live receipt. Keep
the Mac forward alive for the admitted window. Refresh Git before preflight
and immediately before execution.

```sh
cd "$PAPER" || exit 1
git fetch origin || exit 1
test "$(git rev-parse HEAD)" = 7824c24d19365b9369a17e7cf7f662a20003458b || exit 1
export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
export PYTHONPATH="$PAPER/paperC/src" PYTHONDONTWRITEBYTECODE=1
export AR_HARNESS_ROOT="$HARNESS" LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
taskset -c "$CPUSET" python3 -m paperc.e2_pilot_run --paper "$PAPER" \
  --spec "$SIGNED_SPEC" --window "$ADMISSION_RECEIPT" --preflight || exit 1
git fetch origin || exit 1
taskset -c "$CPUSET" python3 -m paperc.e2_pilot_run --paper "$PAPER" \
  --spec "$SIGNED_SPEC" --window "$ADMISSION_RECEIPT"
```

The runner claims the whole roster with an exclusive fresh output directory
under `/ceph/dwong/paperc_digits_e2` and an exclusive roster lock. It writes
the manifest, admission/runtime records, measured start, ledger, events,
decision coverage, matched audit journals, replayed terminal config and
development summary. A protocol or resource STOP preserves the attempt and
writes its reason. The output tree is verified byte-for-byte in the fresh
`/ceph/srv/dwong/paperb/paperc_digits_e2` attempt directory, with
`SEAL_RECEIPT.json` written last. Preserve scratch
`/tmp/paperc_digits_e2_20261201T1430Z-a01` on deepthought2. On kill or storage
failure, Compute keeps the output and scratch in place, verifies the stopped
process and records the incomplete or absent seal as a STOP. Report the job ID,
wrapper exit, seal receipt hash and actual charges to the coordinator.
