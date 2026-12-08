# D.3b launch preparation

Task `local/20261208-02`, published base
`5766d5a092d496942997fb497d95d43d95ac63ba`. These draft files prepare
the first-priority A3/A5 stage under rev 7 and R1-D3B-SIDECAR. The existing
production entry requires a signed launch and same-job binding. Proposed run ID `d3b-prod-20261208-a` remains unreserved.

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
candidate and scratch rehearsal at `96136414`. The
D.3b-only overlay follows the audit shim on the campaign process's
`PYTHONPATH`, with the base venv intact. Require the exact binary wheels
with `--only-binary :all: --no-deps --require-hashes`. The scratch
rehearsal records the pre-install freeze, corrected lock, wheel names and
hashes, actual `sys.path`, package/module origins, LightGBM's libgomp
resolution, and all six staged tokenizer imports.

The first A3 comparison covers all 6,658 gate-source rows and remains
a disclosed record. The successor at `1de0ac59` scored 3,355 train/dev
rows. It loaded the complete label-free feature tables as in the
signed A3 fit, and read no labels. The coordinator accepted this
scope for binding at `93ef85b9`. The successor receipt SHA-256 is
`7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc`.
The maximum difference was `1.1102230246251565e-16`, with no row above
1e-12. Verify the frozen booster and calibration digests and the pinned
runtime for deterministic D.3b inference in the installed environment
receipt.
Use the original P.4 venv for the A5 sidecar.

### Proposal superseded by R1-D3B-ENV in PLAN §10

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
> 3.13.15. Require the frozen booster `0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3`
> and calibration `dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8`,
> no row differing by more than 1e-12, and determinism within D.3b.
> Bind the successor A3 comparison receipt
> `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc`.
> It scored train/dev only, using the complete label-free feature tables
> already used in the signed A3 fit. No labels were read. Bind the
> installed environment receipt before the official same-job smoke.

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
and its own venv. The manifest now pins that interpreter at the path and
SHA-256 recorded by Compute's same-job rehearsal, Python 3.12.10, torch
2.6.0+cu124 and transformers 5.19.0. Before the official smoke, check
`-B -m r1.c3.d3.learned --help` in the exact P.4 venv with
`PYTHONPATH="$REPO"` and the staged `AR_HARNESS_ROOT`, then record the
runtime actually reported by the running sidecar. The check inspects job-tree CUDA environments in
`/proc/<pid>/environ` and finds compute PIDs across all cards. A required
service absent from the job or lease, any job PID on another card, or a
live job process with a missing or different CUDA assignment is a STOP.
CPU-only job processes can have no compute context. Preserve the failed
scene and use the owning driver's STOP cleanup for its own processes.

## Production entry

The coordinator publishes the signed note as
`docs/r1/authorizations/d3b_YYYYMMDD.md`. PLAN §10
`R1-D3B-LAUNCH` binds that path, its SHA-256 and the exact code commit.
The cited independent review carries `Code-Commit: <full SHA>` and
`Verdict: ACCEPTED` or `Verdict: ACCEPTED WITH MINORS` on separate lines.
`R1-D3B-ENV` binds the approved lock SHA-256. The signed launch note
binds the installed campaign environment receipt SHA-256. The deployment carries the run ID, the
frozen record and the roster pins. The note binds the deployment SHA-256.

On the exact detached paper checkout, after acquiring the job leases
and running the live reservation probe, start the A5 sidecar through
the P.4 interpreter using `-B -m r1.c3.d3.learned`. Its flags are
`--manifest`, `--manifest-sha256`, `--record`, `--record-sha256`, `--artifacts`, `--base`,
`--host-config`, `--lease` and `--gpu-uuid`. Pass the job-owned
supervisor and service PIDs to the reviewed chunk entry, using the
signed CPU binding and the existing 20 GiB user scope.

```bash
common=(--launch "$LAUNCH_JSON" --observed "$OBSERVED" --manifest "$MANIFEST" --out "$CHUNK_DIR"
        --d3b-note "$D3B_NOTE" --d3b-deployment "$DEPLOYMENT" --d3b-roster "$ROSTER"
        --d3b-record "$ARMS_FROZEN" --d3b-artifacts "$ARTIFACT_ROOT" --job-pid "$$" --proposer-pid "$SERVER_PID")
# For A5 include:
a5=(--d3b-base "$BASE_DIR" --d3b-host-config "$P4_HOST_CONFIG" --sidecar-pid "$SIDECAR_PID")
scope=(systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0)
"${gpu_guard[@]}" exec -- "${scope[@]}" taskset -c "$CPU_AFFINITY" \
  "$CAMPAIGN_PYTHON" -B -m r1.c3.d3.campaign_chunk "${common[@]}" "${a5[@]}"
```

For A3 pass the common options with the proposer only. The driver
holds both leases, applies the manifest scope and uses a fresh chunk
path and the existing retry ledger. The stage entry checks the proposer
binary and model, process-tree isolation, endpoint identity and A5
health before each campaign and at the end. On `SidecarLost`, it seals
the available chunk bytes and an interruption record. Loss after the
last campaign and before the final health sample is still an
infrastructure loss of the chunk and needs a fresh attempt. Exit 3 requires
a captured end co-tenant sample. The job driver seals its own job-level
loss receipt for the subsequent fresh attempt. Without that receipt
the retry ledger refuses re-admission.

The [published campaign environment receipt](../../reports/d3b_env_receipt_launcher_20261208/campaign-environment-receipt.json)
has schema `r1_d3b_campaign_environment/v1` and SHA-256
`7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533`.
The [independent review](../../reviews/D3B_ENV_RECEIPT_LAUNCHER_CLAUDE_REVIEW_20261208.md)
accepted the exact receipt at `43b9415d`. Its fields bind
`lock_sha256`, `overlay_path`, `overlay_tree_sha256`,
`a3_booster_sha256`, `a3_calibration_sha256`, `a3_train_dev_only`,
`a3_deterministic`, `a3_max_abs_diff` and
`a3_reproduction_receipt_sha256`. The latter matches the exact
train/dev-scored A3 receipt pinned in the manifest and the authorization draft. The train/dev flag describes
the rows scored. Use the rev 7 Ada shim
hash method for the overlay bytes as well. The same-job smoke JSON
authority receipt has schema `r1_d3b_same_job_smoke/v1`, status
`PASS`, `cases_passed` 1–9, `arms_frozen_sha256`,
`campaign_environment_receipt_sha256`, `paper_commit`, `harness_commit`
`sidecar_runtime` matching the manifest, and `manager_usage` with
both positive token counts. The coordinator
binds the installed environment and accepted real smoke receipts by
path and SHA-256 in the signed note.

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
13 A5 pin/PRE-SELECT records, and the A0/A1/A2 constants inputs. The draft
uses the predictive caller and input manifest from the signed A5 reissue B
note (`R1-P4-PHASE2-A5-PREDICT-ONLY-B`).
The A5 prediction digests at the staging paths match Compute's recovered
run B manifest. Before rendering, require independent acceptance of the
recovery and rehash the protected files. See the
[assembly package](../arms_frozen_assembly_20261208/README.md) for the
receipt, bin-logit, development prompt and strict host checks.

Use the mainline runbook II.2b `postfreeze-fields` with the
`a1_a2_constants.json` and signed rev 7 constants named here. The seven
T0 A1/A2 vectors compare exactly. Under R1-POSTFREEZE-READS-CHOICES the
coordinator completes the signed rules' A§13 code fields and publication.
The constants fitter digest is
`ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef`
and the checker digest is
`2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd`.
Replace the draft amendment digest with the committed final hash after
A§13 freezes. Carry the remaining runbook II.3 provenance and disclosures
from the published receipts. R1-A4-STAGED-FREEZE sets ARMS-SECONDARY for
this A3 and full A5-family freeze. The coordinator publishes the exact
reviewed freeze before the official smoke. A4 follows a separate amendment,
authorization and supplementary record before any test-label or
evaluation-value release, subject to the omission rule in PLAN. Test and
evaluation reads and the D.3b launch require their own authorities.

[smoke]: ../D3B_SAME_JOB_SMOKE_SPEC_20261130.md
