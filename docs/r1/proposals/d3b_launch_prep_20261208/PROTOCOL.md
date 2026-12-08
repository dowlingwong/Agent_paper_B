# D.3b launch preparation

Task `local/20261208-02`, published base
`5766d5a092d496942997fb497d95d43d95ac63ba`. These draft files prepare
the first-priority A3/A5 stage under rev 7 and R1-D3B-SIDECAR. The existing
production entry refuses stage b pending the signed launch and same-job
binding. Proposed run ID `d3b-prod-20261208-a` remains unreserved.

## Deployment and pairing

The [draft deployment](deployment.draft.json) pins the two primary
learned artifacts, the D.3a table and original analysis, rev 7, frozen
analysis code and tests, campaign constants and [manifest](campaign_manifest.draft.json).
The [roster](chunk_roster.draft.json) is derived from the published A0/A2
chunk records. Seven nodes use seeds 6201–6218, repetition 0, the
RTX 6000 Ada GPU class, W = 20 and the 80-call cap. Two arms give 14
distinct chunks and 252 campaigns. A6 is false. Use the same start hashes,
split, train seeds and audit seeds as D.3a. Deepthought performs the
ten-seed terminal audits under rev 7 after fresh capacity admission.

At freeze, verify the published record SHA-256 and the exact staged model
bytes. Load A3 through `d3.learned.load_a3` (booster and temperature) and
bind A5 through `d3.learned.bind_a5` (checkpoint tree, base, tokenizer,
adapter, heads, P.4 host config and temperature). Both
`campaign_chunk check-learned` calls take the final manifest and
`--deployment "$DEPLOYMENT" --deployment-sha256 "$DEPLOYMENT_SHA256"`
along with their existing record and artifact arguments. The preflight
compares the loaded priors with the deployment pins and checks verify-seed
namespaces. A5 serves with `Sidecar(pin, FrozenA5Loader())` and the P.4
interpreter. The endpoint guard and `/health` must resolve to the job's
own proposer and sidecar, respectively, and the sidecar digest must match
the preflight output. Use the existing [nine-case smoke spec][smoke]
and bind its exact PASS in the launch package.

The campaign interpreter and audit shim start from rev 7 §2. The
first five-package proposal at `e99fdf38` is superseded after review
`e1982a32`. The manifest names Compute's corrected eight-package
candidate, scratch rehearsal and A3 comparison at `96136414`. The
proposed D.3b-only overlay follows the audit shim on the campaign process's
`PYTHONPATH`, with the base venv intact. Require the exact binary wheels
with `--only-binary :all: --no-deps --require-hashes`. The scratch
rehearsal records the pre-install freeze, corrected lock, wheel names and
hashes, actual `sys.path`, package/module origins, LightGBM's libgomp
resolution, and all six staged tokenizer imports.

The A3 comparison receipt reports 6,658 gate-source rows, 3,697 exactly
reproduced, and max absolute difference `1.1102230246251565e-16`. These
counts cover the full gate-source roster, including the held-out
proposal slots. The card requires the comparison on label-free train/dev
rows under Python 3.11.12 and max absolute difference 0. Hold the
environment decision for the coordinator's review and disposition of
both the scope and the numerical result. Keep the final environment
receipt binding open. Use the original P.4 venv for the A5 sidecar.

### Draft author decision pending the corrected receipt

> R1-D3B-ENV. For D.3b only under rev 7 §6 and §13 item 13, approve
> the reviewed binary-only no-dependency lock
> `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06`
> as a separate overlay after the audit shim. It adds transformers
> 5.19.0, tokenizers 0.23.3, huggingface-hub 2.2.0, safetensors 0.8.0,
> lightgbm 4.7.0, narwhals 2.29.0, filelock 4.2.4 and tqdm 4.67.3. Keep the Ada Python 3.11.12 interpreter
> `89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a`
> and first-on-`PYTHONPATH` shim
> `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804`.
> Accept the proposer port change from 8095 to 18087, the sidecar on
> 18088, and A3 inference under Python 3.11.12 versus the fit under
> 3.13.15. Require the reviewed environment and exact A3 reproduction
> receipt in the note before the same-job smoke. Its accepted SHA-256
> follows the coordinator’s disposition and the authorized checks.

## GPU and CPU binding

Use the approved Ada driver with the indexed GPU lease on inherited
FD 9 and the manifest's CPU lease on FD 8. The draft keeps D.3a's 64–79
CPU set and its canonical `cpus-64-79.lock`. Acquire both locks before
launch and hold for the whole job. Start the job supervisor under
`taskset -c "$CPU_AFFINITY"` with the single leased GPU UUID in its
environment **at exec**. This ensures `/proc/<pid>/environ` shows the
binding even for its shell supervisor. The probe, proposer, sidecar and
campaign commands inherit the CPU set. Leave the thread-count override
variables unset, as in D.3a. Apply the same MemoryMax/MemorySwapMax
scope to the campaign and confirm that affinity survives scope entry.

Inside the supervisor, launch the proposer, A5 sidecar and campaign
parent through `job_gpu exec`. It checks the affinity and both locks,
confirms the live UUID and sets `CUDA_VISIBLE_DEVICES` to that UUID.
Run `job_gpu check` at each startup after service contexts are present,
before forecasts, at worker entry and chunk transitions while workers are
live, and before teardown. Repeat after any deliberate smoke restart.

```bash
gpu_guard=("$CAMPAIGN_PYTHON" -m r1.c3.d3.job_gpu --manifest "$MANIFEST" --lease "$GPU_LEASE" --gpu-uuid "$GPU_UUID")
"${gpu_guard[@]}" exec -- "${SERVER_ARGV[@]}" >"$SERVER_LOG" 2>&1 &
SERVER_PID=$!
"${gpu_guard[@]}" check --job-pid "$$" --gpu-pid "$SERVER_PID"
# In the A5 job, start the bound P.4 entry point with its own PYTHONPATH.
"${gpu_guard[@]}" exec -- env PYTHONPATH="$REPO" "$P4_PYTHON" "${SIDECAR_ARGS[@]}" >"$SIDECAR_LOG" 2>&1 &
SIDECAR_PID=$!
# After the sidecar has opened a CUDA context:
"${gpu_guard[@]}" check --job-pid "$$" --gpu-pid "$SERVER_PID" --gpu-pid "$SIDECAR_PID"
```

Record each service's `PYTHONPATH`. The D.3b campaign sees the shim and
authorized overlay, in that order. The P.4 sidecar sees the paper checkout
and its own venv. The check inspects job-tree CUDA environments in
`/proc/<pid>/environ` and finds compute PIDs across all cards. A required
service absent from the job or lease, any job PID on another card, or a
live job process with a missing or different CUDA assignment is a STOP.
CPU-only job processes can have no compute context. Preserve the failed
scene and use the owning driver's STOP cleanup for its own processes.

## Manager usage and frozen analysis

The FIXR3/EGATE loop in D.3a called LangGraphManager directly and wrote
`proposal_created` with only the instance, step and cumulative call count.
It omitted `ManagerProposal.extra["llm_call"]`, which carries both token
counts. The summary turned missing values into zeros. The sealed D.3a
outputs remain the published reference.

A3/A5 use the pinned harness's `run_real_campaign`. Its `llm_call` events
copy the manager metadata for the initial proposal and charged revisions.
Confirm both fields on a real synthetic proposer completion during the
same-job smoke and require nonzero counts in the harness's emitted
`llm_call` event. Rehearsal attempt c verified server PID isolation and
returned 20 prompt and 2 completion tokens in the server response.
That receipt measures raw server usage. The official check binds
the corresponding manager event and complete job tree. Capture just the count and emitted usage event without
opening research inputs. `summary.manager_token_counts(events, llm_calls)`
requires one event per charged call, with positive integer prompt and completion counts. A charged call
without an `llm_call` event, a missing field or a malformed count is a
STOP in the smoke and campaign summarization. G7 rechecks both totals against the sealed
event stream before building a D.3b table.

The engineering check below also exposes the separately reported sum of
successful sidecar response compute times. This is sidecar service elapsed
time, including request decode and inference, and is reported alongside
the measured colocated device lease hours. E2 reuse adds no request time.
Report SidecarLost retries separately and use only admitted completed
attempts in the command.

```bash
"$CAMPAIGN_PYTHON" -m r1.c3.d3.assemble --check-fallbacks --check-manager-usage \
  --d3b-note "$SIGNED_D3B_NOTE" "${ADMITTED_CHUNK_FLAGS[@]}"
"$CAMPAIGN_PYTHON" -m r1.c3.d3_verify_namespaces
```

Use the frozen analysis once after the D.3b table is sealed. In the
exact preflight, hash the previously accepted D.3a table and analysis
and the unchanged rev 7 code and tests. The synthetic D.3b checks
exercise D.3a family reproduction and all five paired contrasts, both
intervals, workers, manager calls and tokens, rule/value skips, keeps and
distinct configs. The sidecar time is a separate engineering receipt.
Check exact D.3a family reproduction before accepting the report.

## Freeze assembly

[Freeze inputs](freeze_inputs.draft.json) preassemble the ten A3 entries,
13 A5 pin/PRE-SELECT records, and the A0/A1/A2 constants inputs. The A5 path for
each forecast is a proposed staging name. Fill the actual reviewed and
published predicting commit and the sealed prediction hash when admitted.
After the primary A5 dev replay STOP, these fields stay pending. Apply the
four recorded development prompt digest checks before rendering the freeze.

Use the mainline runbook II.2b `postfreeze-fields` with the
`a1_a2_constants.json` and signed rev 7 constants named here. The seven
T0 A1/A2 vectors compare exactly. Under R1-POSTFREEZE-READS-CHOICES the
coordinator completes the signed rules' A§13 code fields and publication.
The constants fitter digest is
`ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef`
and the checker digest is
`2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd`.
Require the committed final amendment hash. Carry the remaining runbook II.3
provenance and disclosures from the published receipts. Confirm A4's
reviewed artifact or the author's scope disposition under ARMS-SECONDARY A.
The available pins cover A3 and the A5 family. The coordinator renders
and checks the exact full freeze, then publishes before the official
smoke. Test/evaluation reads and the D.3b launch require their own authorities.

[smoke]: ../D3B_SAME_JOB_SMOKE_SPEC_20261130.md
