# D.3b official same-job smoke on Ada

Engineering only under `local/20261208-05` and `compute/20261208-01`. The
[reviewed smoke specification](../D3B_SAME_JOB_SMOKE_SPEC_20261130.md),
[sidecar checks](../D3B_SIDECAR_CHECKS_20261130.md) and
[stage-b route](../d3b_launch_prep_20261208/PROTOCOL.md) govern this run.
Use the author-confirmed frozen A3 and A5 priors under
R1-ARMS-FROZEN-CONFIRM and the installed overlay under R1-D3B-ENV.

## Staging and invocation

1. Reconcile the Compute journal and existing attempt directories. Select one
   empty RTX 6000 Ada card as `zli538` on `ucrtasl`. Use the card's canonical
   `gpu<index>.lock`, and use a new `d3b-smoke-eng-*` ID and output directory outside the paper checkout.
2. Stage private artifacts host-to-host and keep their record-relative paths
   under `ARTIFACT_ROOT`. [staging.json](staging.json) lists all frozen model
   variants with checkpoint and calibration hashes, P.4 arm pin files, the
   selected arm's staged weights and host config, and the Run II STATIC
   manifest hash. Use `sha256sum --check --strict` against STATIC and
   `arms_freeze.tree_sha256` for checkpoint directories. The two smoke arms
   bind through `load_a3` and `bind_a5`, which also verify the selected
   runtime artifacts. Keep prediction tables and evaluation inputs outside
   the smoke. Publish only staging paths, hashes and rehash status.
3. Use a fresh paper checkout at the independently accepted `CODE_COMMIT`
   published on `main`. Fetch `origin/main`. Stage the clean pinned harness
   (`AR_HARNESS_ROOT`) and the six pinned offline serializer tokenizer
   snapshots (`HF_HUB_CACHE`), the selected frozen base (`BASE_DIR`), and the
   frozen `P4_HOST_CONFIG`. The installed environment receipt binds the
   overlay and A3's comparison with its training runtime. Keep the authentic
   P.4 and rev 7 venvs available, as well as `uv`, `nvidia-smi`, `ss`,
   `flock`, and `taskset`. Record the task's published review and stage receipt
   in the Compute journal before dispatch.

```bash
export AR_HARNESS_ROOT HF_HUB_CACHE
bash -n docs/r1/proposals/d3b_same_job_smoke_20261208/run.sh
bash docs/r1/proposals/d3b_same_job_smoke_20261208/run.sh "$GPU_INDEX" "$GPU_UUID" \
  --job-id "$SMOKE_ID" --out "$SMOKE_ROOT/$SMOKE_ID" --code-commit "$CODE_COMMIT" \
  --artifacts "$ARTIFACT_ROOT" --base "$BASE_DIR" --host-config "$P4_HOST_CONFIG" \
  --tokenizer-cache "$HF_HUB_CACHE"
```

The wrapper takes the CPU and GPU leases on FDs 8 and 9 and starts the
supervisor under `taskset -c 64-79` with the leased CUDA UUID. It uses
`job_gpu exec` for the offline A5 CUDA reference, proposer and sidecar, and
rechecks the job process tree, live GPU contexts and endpoint ownership.
The supervisor checks the leased card at admission and again before the
offline CUDA reference and the proposer start. Occupancy at these checks
produces a sealed admission failure (`failure.case: 0`) with the co-tenant
count and memory. Reconcile the journal before choosing a fresh attempt ID.
The proposer keeps the rev 7 executable, GGUF, argv and thinking settings.
The measured sidecar runs the production `learned` entry in the P.4 venv,
with the checkout as explicit `PYTHONPATH`. The campaign interpreter sees
its rev 7 shim followed by the authorized overlay. The driver requires
that the externally resolved `HF_HUB_CACHE` agrees with `--tokenizer-cache`.

## Fixture and acceptance cases

[fixture.json](fixture.json) supplies typed `digits_mlp` baseline constants,
two invented earlier trials, an incumbent and a new trial. E1 edits
`ALPHA` to `1e-3`. E2 reuse leaves this candidate intact. Fresh E2
uses `1e-2` on the same recorded prefix, before its provisional result.
The P.4 replay uses an invented eligibility metric that stays outside the
canonical serialized bytes. The smoke makes one actual manager call in
the harness against the registered node and runs one synthetic worker that applies the typed edit in a scratch
workspace and returns an invented metric. The worker time measures this small engineering workload. **It
cannot estimate production `digits_mlp` training time.** Forecast checks
use the fixed fixture independently of the manager's generated edit.

| # | Case | Pass condition |
|---|---|---|
| 01 | Startup | The signed overlay and two artifact bindings verify, both learned preflights succeed, the offline P.4 process exits, six tokenizers load offline, two prompt serializations match byte-for-byte, and the real deployed sidecar opens its CUDA context under the same lease as the proposer. First health and all live bindings pass. The one charged proposer call produces exactly one harness event with two positive integer token counts and `cache_prompt=false`. |
| 02 | A5 E1 and E2 | Fresh E1 and fresh E2 each use one real forecast. Both received prompt hashes match the independent P.4 replay. The declared 12-bin vectors are finite and normalized, match within `1e-6` per bin, and have identical mode bins. The reference loads the frozen checkpoint in the P.4 venv and applies its temperature once. E2 reuse produces zero new requests, forecasts, or fallbacks. |
| 03 | A3 E1 and E2 | The production stage-b controller matches an independent booster invocation with the same ordered features and frozen temperature within `1e-6` per bin and has the same mode bin on both fresh views. It records zero sidecar requests and forecasts. |
| 04 | Delayed response | A job-owned loopback fault responder sends headers and nine bytes, then waits for journaled progress tied to the same trial and epoch before releasing the rest. The controller performs one successful forecast without fallback or reissue. The fault fixture itself releases after two operational progress intervals so a broken progress path records FAIL. |
| 05 | Reply failures | Five independent responders send HTTP 503, invalid JSON, missing bins, non-numeric bins or a matched-digest invalid probability sum. Every result equals the bound fallback prior with one linked `prior_unavailable`, one fresh forecast and one fallback. |
| 06 | Process loss | Gracefully stop only the job-owned sidecar. The live client raises `SidecarLost` against its unavailable port. Seal the lost journal with zero admitted outcomes, workers and forecasts and a co-tenant snapshot. Start a fresh attempt and a new sidecar process, recheck health and PID-to-UUID placement, and require a clean forecast on the same lease and GPU model. |
| 07 | Digest mismatch | In two fresh attempts, inject wrong health digest and wrong forecast digest after valid live health. Each production client refuses with `SidecarPinMismatch`, no follow-on forecast and no fallback. Preserve expected and observed pins and attempt seals. |
| 08 | Fallback boundary | Replay two sealed, 100-forecast synthetic streams through G7. One fallback passes, two stop, reuse adds neither numerator nor denominator, fallback IDs agree one-to-one with the events, and sidecar LLM calls count zero. The excluded lost attempt is named and G7 separately refuses it when offered. |
| 09 | Final health and exit | The restarted live sidecar makes a final clean forecast and passes health with the same job and lease. Capture the final placement and co-tenants and terminate the two owned services. The driver validates its prospective receipt through the launcher's receipt checker before storing PASS. |

## Receipts and limits

The output directory holds a checksum manifest, job and manifest hashes,
startup and preflight output, both runtime identities, six tokenizer
snapshot hashes and token counts on each synthetic prompt, raw reference
and compared vectors, case journals, accepted and refused attempt seals,
and `receipt.json`. A FAIL can show an ordered prefix of successful
cases. Only all nine checked cases and the launcher's receipt check yield
`r1_d3b_same_job_smoke/v1` `PASS`.

In `a3-reference.json`, `features` contains `null` at the zero-based
positions listed in `nan_columns`, indexed against `feature_order`.
LightGBM receives NaN at those positions. The serialized feature copy
and all other evidence are written as strict JSON.

The capacity record contains the synthetic campaign wall, proposer and
worker seconds, CUDA-event elapsed time on the Kev forward stream,
PyTorch allocator peaks in bytes, held device-hours and both process
residencies. The CUDA-event interval includes time between the two recorded
CUDA events. The `nvidia-smi` NVML samples include device and job PID
memory over time, plus count and memory for co-tenants. Use the joint
resident peak and its free-memory sample separately from PyTorch's
process allocator. These engineering timings cover one synthetic trial
and the measured forecasts. They do not consume the production campaign
ID or open a label, evaluation value or campaign result.

Send the coordinator the Compute job ID, exact code and launch inputs,
staging rehash, exit, case receipts and aggregate SHA-256 for independent
review. The production note has its own authorization.
