# compute/20261208-01 — D.3b same-job smoke rehearsal on Ada (dry run; no campaign)

**for: coordinator**

**Task ID.** `compute/20261208-01` — D.3b first priority: Ada preparation.
**Base.** `origin/main` `5766d5a092d496942997fb497d95d43d95ac63ba`; queue
`origin/coord/coordinator` `ca0844cd1a598e7b7ffde38b499507f1db878c35` (card published
`02:24:10+01:00`).
**Delivery branch.** `compute-20261208-01-d3b-smoke-rehearsal`; the tip is the commit that
adds this record and its captures.
**Scope actually exercised.** The card's step 2 (same-job smoke setup rehearsal) and step 3
(deepthought availability). Step 1 (A5 `--dev-replay-only` max |Δp|) is **not runnable yet**:
Local's `local/20261208-01` follow-up 2 has not landed and the coordinator has not admitted
a `--dev-replay-only` mode.

## Result (five lines)

- **The same-job plumbing works on one leased card.** On `ucrtasl` as `zli538`, card 7
  (`GPU-3719bd35-06de-4674-7c7a-e56136fed589`) was leased with `flock` on
  `/data1/zli538/r1_locks/gpu7.lock`; the rev 7 proposer started on `127.0.0.1:18087`
  with the pinned GGUF/server and reached `/health` in **8 s** after launch; the P.4-venv
  sidecar started on `127.0.0.1:18088`, wrote its ready file, and `/health` returned
  `status=ok` with the exact pin digest. Both are distinct loopback endpoints under one
  job; the server PID is mapped to the leased UUID; co-tenants stayed on other cards.
- **The campaign client path works too.** From the pinned campaign venv, the real
  `SidecarPrior` fetched `/health` and one fake forecast with `fallback=None`,
  `llm_calls=0`, exact digest, 12 bins summing to 1; `check_verify_namespaces()` is
  **PASS** (160 seeds, 20010–20801, budget indexes 1 and 80), and
  `r1.c3.d3.{campaign_chunk,learned,adapter}` import.
- **BLOCKER for the official smoke: the campaign environment lacks the serializer/A3
  packages.** In the pinned campaign venv (Python 3.11.12 + audit shim), `transformers`,
  `tokenizers`, `huggingface_hub` and `lightgbm` all raise `ModuleNotFoundError`;
  `pool_tokenizers(local_files_only=True)` therefore fails. The six staged tokenizer
  snapshots are present (revisions below), but cannot be loaded there. Under
  `D3B_SAME_JOB_SMOKE_SPEC` §2.3 the official smoke must hold until this is resolved by a
  reviewed environment change; Compute did not patch or install anything.
- **Timing/peak are load-only, not a smoke result.** The fake-loader sidecar is ready in
  **1 s**; the proposer load is **8 s** and the sampler saw **4709 MiB** on card 7. That is
  not the steady-state joint peak: no real completion was issued (attempt b was intended
  to add one but failed before any GPU process, below). The official smoke must measure
  the peak after a real completion with the frozen A5 loader.
- **Deepthought is available for the terminal audits.** At `01:31:57Z`: load 1.27 on
  40 CPUs, 465 GiB available of 503 GiB, `/ceph` 335 T free, `/work` 787 G free; 20
  `dowling` processes and other users present. A 16-worker audit with the ≥ 10-free-core
  rule fits, but the window must be rechecked at launch; no audit was started.

## What was started, and what was not

| Item | Result |
|---|---|
| Lease | `gpu7.lock` held by the rehearsal shell; `lease.json` records UUID/holder/time |
| Proposer | rev 7 `llama-server` `1d01aca7…`, GGUF `2959c1b0…`; health 8 s; log has no error |
| Sidecar | P.4 venv Python 3.12.10; fake pin/digest `dadb6727…`; health 1 s; stopped cleanly |
| Campaign client | `SidecarPrior` forecast from campaign venv: PASS, 0 LLM calls |
| Namespaces | `check_verify_namespaces` PASS (160 seeds) |
| A3 booster | **not runnable**: `lightgbm` missing from the campaign env |
| A5 tokenizer path | **not runnable**: `transformers`/`tokenizers`/`huggingface_hub` missing |
| Real A5 loader | **not attempted**: the arms-frozen record and A5 artifact do not exist yet |
| Campaign | **not launched**, no run ID consumed, no D.3b output root created |

The six tokenizer snapshots are staged under
`/data1/zli538/paperb_p4_20261129/runs/p4-fix2-labelfree-20261129-g/hf/hub`:

| Snapshot | Revision | Files |
|---|---|---|
| `Qwen/Qwen3.5-0.8B-Base` | `dc7cdfe2…` | 5 |
| `Qwen/Qwen3.5-4B-Base` | `1001bb4d…` | 5 |
| `convaiinnovations/laya-typed-decisions` | `e929ae5c…` | 3 |
| `StartLux…0.8B-Instant` | `6496ae64…` | 5 |
| `StartLux…2B-Instant` | `f1e6cd14…` | 6 |
| `StartLux…4B-Instant` | `416088f7…` | 6 |

## Environment attestation

| Item | Campaign venv | P.4 venv |
|---|---|---|
| Python | 3.11.12 (`89b2f516…`) | 3.12.10 (`8a652c48…`) |
| numpy / scipy / sklearn / pandas | 2.4.4 / 1.17.1 / 1.8.0 / 3.0.3 (shim) | 2.4.4 / 1.17.1 / 1.8.0 / — |
| torch / transformers / peft / accelerate | **absent (no torch)** | 2.6.0+cu124 / 5.19.0 / 0.21.2 / 1.15.0 |
| tokenizers / safetensors / lightgbm | **absent** | 0.23.3 / 0.8.0 / 4.7.0 |
| proposer client | langchain-openai 1.7.3, openai 3.41.0, httpx 0.29.0 | — |
| D.3 modules | `campaign_chunk`, `learned`, `adapter` import OK | `r1.c3.serve` import OK |
| verify namespaces | PASS | — |

The missing packages are not a version mismatch; they are absent from the pinned
campaign environment. The spec says to hold smoke dispatch on a failed environment check
and to report the blocker. A reviewed environment addition (or a different approved
campaign environment binding) is needed before the official smoke.

## Timing

| Step | UTC | Elapsed |
|---|---|---|
| rehearsal start / lease | `01:28:47Z` | — |
| pins (19.6 GB GGUF hash) | `01:30:27Z` | 100 s (hash only) |
| proposer start → `/health` | `01:30:27Z` → `01:30:35Z` | 8 s |
| sidecar start → `/health` | `01:30:35Z` → `01:30:36Z` | 1 s |
| campaign forecast / namespaces | `01:30:36Z` → `01:30:43Z` | 7 s |
| clean stop | `01:30:43Z` → `01:30:48Z` | 5 s |

`PEAK_VRAM_MIB=4709` is the load-time sampler value on card 7 while only the proposer was
resident; the fake sidecar has no CUDA context. It is **not** a joint steady-state figure.

## Failed attempt b (host-side, zero GPU work)

A second rehearsal (`dryrun-20261208b`) was submitted to add a real proposer completion and
a joint peak. Its host-side script had a literal `{logs}` directory bug: the redirect
failed before any server or sidecar started. The run produced only `lease.json`,
`card-before.txt` and an empty sampler file; no GPU process, no endpoint, no measurement.
It was not retried because the Gemma pilot stopped at `01:30:33Z` (separate STOP record)
and Compute stopped all further GPU work this round. The failed root is preserved; it is
not an evidence attempt.

## Relation to the Gemma STOP

The rehearsal was running on card 7 when the Gemma worker-card gate fired on card 6 at
`01:30:32Z`. The rehearsal's server PID is mapped to card 7 in the `01:30:35Z` capture and
no rehearsal process is mapped to card 6. The Gemma STOP record reports the coincidence
without attributing a cause. No further GPU job was submitted after that STOP.

## What happens next

1. **Local/coordinator:** decide the reviewed fix for the missing campaign packages
   (`transformers`, `tokenizers`, `huggingface_hub`, `lightgbm`) at the recorded SFT
   serializer versions; the official smoke cannot pass §2.3 before that.
2. **After the arms-frozen record and the signed D.3b note:** run the formal nine-case
   same-job smoke, including a real A5 loader and a real proposer completion, and measure
   the joint steady-state peak.
3. **Step 1:** when Local lands `--dev-replay-only` and the coordinator admits it, Compute
   measures max |Δp| over the four full A5-family arms on dev rows only on Ada and reports
   quickly.
4. **Step 3:** recheck deepthought at the audit window; the current sample is available.

## Decided alone

Used card 7 (not the Gemma pilot's cards 5/6), a fake A5 pin because no frozen A5 artifact
exists, and a fresh engineering root; stopped all GPU work at the Gemma STOP; did not
patch the campaign environment, install packages, or run the official smoke early. No
signed file, spec, pin, budget or campaign output was changed.
