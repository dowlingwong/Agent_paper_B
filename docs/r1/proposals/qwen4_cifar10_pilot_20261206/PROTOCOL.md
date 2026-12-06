# Qwen4 versus Gemma 4 paired CIFAR-10 development pilot

`local/20261206-06` · execution owner `compute/20261206-05`.
Eight fresh paired starts, `33110101` through `33110108`.
The spec fixes ten joint fresh train/split audit seeds per start,
`33120001` through `33120080`, and the bootstrap RNG seed `33130001`.
The seed check includes the two registries, the published Paper C
fork manifest, the proposed D.3c reserved blocks and all 640 request
seeds derived by the pinned harness from the root and request index.

## Input and execution boundaries

Use the MLAgentBench `mlab_cifar10` port at the exact G.4b harness base
and the development-only patch checked into this directory. The regular
port computes a sealed test metric in its parent and loads CIFAR test
arrays. This pilot uses a separate fresh harness checkout with a
validation-only parent and worker, the unchanged baseline `train.py`,
the original 1,950 steps, and the original 45,000/5,000 train/validation
split algorithm. Stage only the two verified training arrays and their
derived manifest. Do not mount or stage the CIFAR test arrays, the original
dataset directory or any previous evidence artifacts in the pilot
execution environment. The patch disables ordinary setup in the
development node. Validation-only scoring still uses the frozen parent
and required isolation checks.

The original data manifest supplies expected sizes and hashes for
`train_x.npy` and `train_y.npy`. The stage command verifies and copies
those two files and writes a new manifest. Compute can stage these bytes
on the source host and transfer only the derived directory to the
execution host. Use a fresh clone at
`cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98`, verify the patch digest,
apply it there with `git apply --unidiff-zero`, and link its `nodes/mlab_cifar10/data` to the canonical
absolute path of the derived directory. The run command checks the exact
patch files, frozen-file pin, baseline train.py, derived mount bytes against
the original training manifest entries, and the independent serving record before the first campaign call.

Run the same V2 diff controller, strict validation improvement, dedup and
history prompt in both arms. Only `train.py` is editable. No new files.
The 20 executed candidate-worker cap excludes initial incumbent setup
and the audits. The 80-request cap includes invalid, duplicate, inert
and unsuccessful calls. Run until the first cap is reached. Every
executed candidate, including a divergent run, consumes its charge.
Candidate timeouts use three times the pinned 13.347 s census maximum
on the exclusive worker card. The search makes zero in-place retries.
On a recorded infrastructure loss, preserve and charge the first
attempt and permit one fresh whole-campaign retry on the same hardware
class and start, if the launch conditions still pass. Never replace a
registered start. A content or scope failure follows the common
harness policy. An unresolved run or audit STOP remains a missing pair.

Serve both pinned GGUFs with context 32,768, max 4,096 generated tokens,
temperature 0.2, thinking disabled, no prompt cache, q8_0 K/V and one
sequence. Use the same reviewed inference server build and prove working
seed, thinking and structured-response settings on both endpoints.
Record the actual server build, model revision, each model SHA-256,
command, GPU model and UUID, paired worker GPU UUID and actual
decoding settings. Use a separate RTX 6000 Ada for the worker and keep
the worker GPU exclusive. Reuse the same class and software environment
for both arms. Run a synthetic endpoint smoke and isolation preflight
before the coordinator admits collection. TASL-2 and deepthought2 are
outside this pilot's allocation. Arms can run serially.

## Sandbox revision and restart

`local/20261206-11` revises the development patch after the Ada STOP of
`qwen4_35b_a3b-33110101-a1`. The frozen node copy and its master both supply
the fifth `mount(2)` argument at the read-only root remount. The published
STOP used spec SHA-256
`af183c8caf9d0a207d7c86f8fa5e24b4f22ac1ee69e99f65ab2169a37d5ec87f`
and recorded zero proposer calls, worker runs and audits. Preserve its
receipt and server cost in the launch ledger. Its `review` STOP and prior
spec digest make it ineligible as an infrastructure retry predecessor.

After independent acceptance, Compute stages the revised spec and patch in
fresh directories, records the new hashes, and repeats preflight and both
endpoint smokes. Also require a smoke that starts an isolated worker and
completes the read-only root remount on Ada, with no sandbox waiver. Submit
the revised development cohort only after coordinator admission of the new
preflight and smoke. Use fresh revision-specific output and cgroup paths.
The signed evidence harness still contains the original call and may need
separate review before future sandboxed evidence runs on Ada.

For a run, pass a hash-pinned server JSON with `arm`, the exact
spec `model` and `settings` objects, `gpu_model`, `gpu_uuid`,
`worker_gpu_uuid`, `binary_sha256`, `worker_environment_sha256`,
`preflight_sha256`, `base_url` and `synthetic_smoke_pass`. Store the smoke receipt and the actual server
command in the launch report. Confirm the URL belongs to the project
proposer service and the worker lease uses the host's shared lock.

```sh
python -m r1.scripts.qwen4_cifar_pilot --spec-sha256 "$SPEC_SHA256" check-seeds
python -m r1.scripts.qwen4_cifar_pilot --spec-sha256 "$SPEC_SHA256" prepare-data \
  --source "$ORIGINAL_CIFAR_TRAINING_ARRAY_DIR" --out "$FRESH_TRAIN_ONLY_DIR"

python -m r1.scripts.qwen4_cifar_pilot --spec-sha256 "$SPEC_SHA256" run \
  --harness "$FRESH_PATCHED_HARNESS" --data-sha256 "$TRAIN_ONLY_MANIFEST_SHA256" \
  --original-data-manifest "$CENSUS_DATA_MANIFEST_METADATA" \
  --arm "$ARM" --start "$REGISTERED_START" --attempt "$ATTEMPT" \
  --server "$SERVER_RECEIPT" --server-sha256 "$SERVER_SHA256" \
  --gpu-lock "$HOST_GPU_LOCK" --lease-log "$HOST_LEASE_LOG" \
  --cgroup "$DELEGATED_CGROUP" --memory-limit "$ENFORCED_MEMORY_LIMIT" \
  --cpus 0 1 2 3 --interpreter "$PYTHON" --out "$FRESH_ATTEMPT_DIR"
```

The CPU flags show one four-CPU allocation. Use the actual authorized
worker CPUs. Record all launches and retries under Compute's normal
journal and report the exact reproducible commands, attempts, seals and
environment. The retry uses new output and cgroup paths and requires
`--prior-attempt "$SEALED_FIRST_ATTEMPT_JSON" "$FIRST_ATTEMPT_SHA256"`.
Independent JSONL manager requests and worker charges preserve
costs on STOP paths even when the pinned harness omits a STOP-row call.

## Primary readout and cost

Audit the start and final code snapshots on the same ten paired fresh
validation seeds for both arms, outside search. Use mean final-minus-start
validation accuracy per campaign. The contrast is Qwen4 minus Gemma 4
within start, then the mean across complete starts. Report the 95%
percentile interval from 10,000 paired-start resamples when two or more
complete pairs exist, and all missing starts and their reasons. Report
valid (parsed plus applicable or duplicate/inert), executed and duplicate
counts over attempted proposer calls, with duplicates additionally over
valid proposals. Record raw parsed counts separately and disclose calls with
missing prompt/completion token usage. Include setup, search and audit
worker charges and time, and failed attempts' cost, in the Compute receipt.

Use `readout --attempt FILE SHA256` for each final disposition on each
arm/start, including failed final dispositions. Retain the earlier sealed
attempt and its GPU-hours in the separate launch ledger when a retry
succeeds.

Projection before the smoke uses 16 arm/start attempts. At most 320
candidate executions, 16 baseline setup runs and 320 fresh audit
executions give 656 worker calls, about 2.43 GPU-h of active worker runs
at the 13.347 s census maximum, before overhead and infrastructure retries.
At 1,280 proposer calls and a planning assumption of 60 seconds per call,
budget about 21.3 proposer GPU-h before startup. A worker card held while
its proposer responds contributes about another 21.3 held GPU-h;
measure and report active and held time separately. One infrastructure
retry per arm/start can at most double these projections at the stated
per-step assumptions. Replace the projection with smoke-backed timing
before collection.

This is development-only evidence. The coordinator decides when to
integrate the reviewed protocol and receives the independently checked
result and costs from Compute.
