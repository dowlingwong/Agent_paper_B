# D.3b same-job Ada smoke specification

Task `local/20261130-16`. Acceptance item 3 of the
[sidecar desk checks](D3B_SIDECAR_CHECKS_20261130.md) under R1-D3B-SIDECAR and
[frozen D.3 rev 7](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)
(SHA-256 `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`).
This is label-free engineering under a fresh engineering job/attempt ID.
Use synthetic causal `digits_mlp` views, inputs and journals. Use the
published arms-frozen record and its selected artifacts for model parity.
Do not open a T1 label, a test label, an evaluation value or a campaign
result. The smoke neither launches a D.3b campaign nor consumes its run ID.
Run this acceptance smoke after the arms-frozen record is published. The
available candidate adapter is exercised with a stub in desk tests and
cannot supply the frozen model parity or co-resident memory receipt.
A6 requires the corresponding checks if admitted.

## Inputs and admission

1. Record the reviewed deployment and fault-driver code SHAs, frozen
   pre-declaration SHA-256, stage-b engineering manifest SHA-256, exact
   synthetic fixture SHA-256 and arms-frozen SHA-256. Use the published
   frozen record, then verify every staged checkpoint, config, tokenizer,
   calibration and runtime file against its reference. Pin A3's booster and
   temperature. Pin A5's selected base, tokenizer, adapter, heads, manifest,
   calibrator, P.4 host config and the six serializer tokenizer snapshots.
   Record their hashes and bin order. Use the venv that produced the A5
   training and calibration, and capture interpreter identity, dependency
   freeze and accelerator runtime versions.
2. Run on `ucrtasl` as `zli538` with Paper B's signed Ada priority. Acquire
   one RTX 6000 Ada device lease and record job ID, lease path and holder,
   device UUID, driver and job-scoped `CUDA_VISIBLE_DEVICES`. Hold the
   manifest's CPU lease and run the whole job under its 16-CPU `taskset`,
   with the same thread environment as D.3a. Keep the
   proposer resident while the sidecar starts and runs all cases. Use the
   rev 7 Gemma GGUF, llama-server binary and interpreter shim with exact
   hashes, `-c 32768 -ngl 999 -np 1 --jinja`, q8_0 for both K and V,
   thinking off and `cache_prompt=false` on calls. Record the effective
   process command and server health. Sidecar and proposer use distinct
   loopback ports, one job-owned process tree and the same leased UUID.
   Prove endpoint owners and host PID-to-UUID mapping before forecasts,
   after a deliberate restart and at the last health check. Snapshot all
   co-tenants by count and memory at start and end. Record a provisioning
   failure as an infrastructure receipt and use a fresh
   engineering attempt for a new check.
3. Use rev 7 §2's `/data1/zli538/paperb_d3a_20261129/venv/bin/python`
   for the campaign controller, proposer client, both `check-learned`
   commands and the A3 reference. Apply the hashed campaign audit shim
   at `/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada`. Use the
   bound A5 P.4 venv for the offline A5 reference and the sidecar.
   Record resolved interpreter path and hash, imported versions and
   module origins in each environment. In the campaign environment
   verify imports of `transformers`, `tokenizers` and `huggingface_hub`
   at the recorded SFT serializer versions. Verify that all six staged
   tokenizer snapshots load offline. Record one token count for each
   tokenizer on the synthetic prompt. Verify its serialized prompt
   bytes match P.4's serialization on the same fixture. Import LightGBM in the campaign
   environment and check its version and compatibility against the
   selected A3 artifact's recorded training environment. If a check
   fails, report the blocker and hold smoke dispatch. A changed campaign
   pin requires an author decision under rev 7 §6 and §13 item 13
   before launch.
4. In the reviewed paper checkout, bind the same manifest, record and
   expected digests the run will use. Run the existing engineering entry
   points under the campaign environment, with the staged tokenizer
   cache selected and downloads disabled. Hold admission until the
   accepted environment receipt and author decision bind the overlay.

   ```sh
   CAMPAIGN_PYTHON=/data1/zli538/paperb_d3a_20261129/venv/bin/python
   AUDIT_SHIM=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada
   export PYTHONPATH="$AUDIT_SHIM:$AUTHORIZED_OVERLAY"
   export HF_HUB_CACHE="$TOKENIZER_CACHE" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
   "$CAMPAIGN_PYTHON" -m r1.c3.d3.campaign_chunk check-learned \
     --manifest "$MANIFEST" --record "$ARMS_FROZEN" \
     --record-sha256 "$ARMS_FROZEN_SHA256" --artifacts "$ARTIFACT_ROOT" \
     --arm A3 --node digits_mlp
   "$CAMPAIGN_PYTHON" -m r1.c3.d3.campaign_chunk check-learned \
     --manifest "$MANIFEST" --record "$ARMS_FROZEN" \
     --record-sha256 "$ARMS_FROZEN_SHA256" --artifacts "$ARTIFACT_ROOT" \
     --arm A5 --node digits_mlp --base "$BASE_DIR" \
     --host-config "$P4_HOST_CONFIG" --sidecar-url "$SIDECAR_URL"
   ```

   Capture both outputs. Generate the offline reference before starting the
   sidecar, then unload the offline model. Record the independent loading
   path and runtime so the colocated peak measures the intended two
   services. Match the served dtype, attention implementation,
   device, batch shape and tokenization on the offline A5 path. Use one
   deterministic synthetic fixture with a registered
   node, typed baseline and proposal edits, an incumbent, a causal prefix
   and a fresh-E2 prefix with changed admissible context. Record explicit
   E1, reuse and fresh-E2 boundaries and fixture and rendered prompt hashes.
   The fresh-E2 prefix stops before the provisional result. Keep the
   fixture fixed before inspecting predictions.

   Start the real A5 service with the bound P.4 interpreter and reviewed
   deployment entry point. Set its `PYTHONPATH` to the paper checkout
   explicitly. Instantiate `serve.Sidecar(pin, FrozenA5Loader())`
   on the sidecar loopback port. The pin is the instance returned by
   `d3.learned.bind_a5` for those inputs. GET `/health` before forecasting
   and after the final clean forecast. Require HTTP 200, status `ok`, and
   exact equality to the preflight's expected digest. Capture the HTTP
   status, digest, timestamp, PID and job and lease identity for both.
   Record the live sidecar's `torch.get_num_threads()` and its checked
   `sidecar_runtime` (P.4 interpreter path, binary SHA-256, Python,
   torch and transformers versions). Confirm the real entry point
   imports successfully under that interpreter before service startup.
5. On the job's actual proposer route, make one charged manager call
   using a synthetic input. Verify the pinned harness emits its
   corresponding `llm_call` event with positive integer `prompt_tokens`
   and `completion_tokens`. A charged call without that event is a STOP,
   even when the server response reports usage. Missing, zero or malformed
   counts also STOP. Record the charged-call count and the two emitted
   token counts.

## Ordered cases

Run each injected failure against an isolated logical engineering chunk
with its own attempt path and job-owned fault wrapper. Bind the wrapper to
the tested client path under the same job and lease. Route clean forecasts
to the real service. Fault injection may interpose a loopback responder for
the individual response, or stop the job's own sidecar process. Never stop
a foreign process. Check the correct endpoint again before subsequent
forecasts. Record case IDs, request and journal keys (campaign, trial,
epoch), assertions, and the actual exception and resulting attempt status.

| Case | Input and required receipt |
|---|---|
| 01 startup | Proposer resident, A3/A5 engineering preflight succeeds, the real sidecar starts in the P.4 venv, and first health and lease ownership checks pass before the first forecast. |
| 02 A5 E1 and E2 | Run one synthetic E1, an E2 that reuses E1 for the same proposal, and a fresh E2 on a changed causal view. Verify identical serialized prompts and declared bin order on the served/reference paths. Independently load the same frozen model and inputs, obtain its raw belief logits and compute the offline frozen calibration once using the published calibration routine. Compare all 12 finite probabilities on both fresh forecasts with absolute error at most `1e-6` per bin and equal mode bin. Record vectors, maximum error, calibration identity and the two distinct serialized view hashes. Reused E2 adds no request, event numerator or forecast denominator. |
| 03 A3 | Use the same synthetic E1 and fresh E2 views and the stage-b A3 path. Compare with an independently invoked booster prediction and published temperature calibration on the matching ordered features and bin order. Require the same mode bin and absolute error at most `1e-6` per bin. A3 adds zero A5/A6 forecasts and zero sidecar calls. |
| 04 delayed response | Delay a matched-digest response after a partial HTTP body until the journal shows attributable progress. Complete the original response. Require one request, a progress event tied to that forecast, one successful fresh forecast and zero fallback. Report progress timing as descriptive. |
| 05 reply-level failures | Exercise non-200, invalid JSON, absent bins, non-numeric bins and a finite 12-bin vector that fails normalization with the expected digest where applicable. Each admitted case returns the fallback prior, emits one `prior_unavailable` linked to that forecast and adds one to both fallback numerator and fresh-forecast denominator. Check the invalid-vector case independently of the digest mismatch. |
| 06 process loss | Stop only the job-owned sidecar after first health, then have the client reach the lost endpoint. Require `SidecarLost`, preservation of the whole attempt with a co-tenant count and memory snapshot at sealing, zero admitted outcome/budget/forecast entries from that attempt, and one `SidecarLost` re-attempt in a distinct fresh path on the same GPU model. The restarted sidecar must pass health and complete a clean forecast. |
| 07 wrong digest | In two isolated cases, inject wrong health digest with status `ok`, then wrong forecast digest after valid health. Require protocol STOP in each, zero follow-on forecasts and zero fallback. Record the expected and observed digests and preserve each stopped attempt. |
| 08 accounting boundary | Replay sealed synthetic admitted A5 chunks with 100 fresh forecasts through `r1.c3.d3.assemble.check_stage_b_fallbacks`. At 1 fallback expect pass, at 2 expect the §10 fallback STOP. Include an E2 reuse as a control that adds nothing to either count. The operator's retry receipt excludes the sealed `SidecarLost` attempt from the admitted paths. Verify separately that supplying that attempt is refused. Check one-to-one forecast/fallback event identity, zero sidecar LLM calls, and record numerator, denominator and disposition for both replays. |
| 09 last health and exit | Return to the real service and run one final clean forecast. Require matching last health, same job and device lease, final process and co-tenancy snapshot, clean exit of the job-owned services and an overall smoke exit of zero only when every expected fault disposition and assertion passed. |

Keep the frozen artifacts and runtime fixed for all cases. The known
injected faults have the expected exit dispositions above. An unexpected
fault, wrong disposition, unbound input or numerically incompatible
prediction leaves acceptance pending and preserves its receipt.

## Candidate adapter desk checks

Before freeze, run the reviewed candidate with the synthetic record and
stub model in `test_d3_learned.py`. Use the loopback fixture tests to
exercise partial HTTP, mismatch and lost connection without a GPU. The
G7 fixture checks sealed synthetic accounting, including exact 1% and
above-threshold cases.

```sh
python -m pytest -q -p no:cacheprovider \
  r1/tests/test_d3_learned.py r1/tests/test_d3_sidecar.py \
  r1/tests/test_d3_verify_namespaces.py
```

Archive the tested code SHA and test output as engineering checks. The
frozen-model, deployment and co-resident-memory checks remain pending
until the formal smoke.

## Compute receipt

Archive preflights, synthetic fixture and fault-driver manifests, health
and process ownership captures, UUID and lease receipts, run and exit logs,
case-level event and attempt journals, raw offline/served vectors, G7 replay
and checksum manifest. Record elapsed time, GPU-seconds, proposer and sidecar
process residency, and peak VRAM while both processes are resident. Sample
per-device and per-PID memory through NVML during startup, model loading,
steady forecasts and injections, recording sample interval and timestamps.
Report observed joint device peak, free memory at that sample and sidecar
PyTorch allocator peaks (allocated and reserved, where available) separately.
Report the co-tenant contribution and the difference between sampled and
allocator metrics. Preserve a failed capacity or ownership check before
another attempt.

Compute hands the coordinator the exact job ID, used artifact/runtime hashes,
smoke exit and receipt SHA-256 after independent review. The coordinator
binds the accepted receipt to the unsigned D.3b draft before stage signature.
The smoke alone grants no launch authority.
