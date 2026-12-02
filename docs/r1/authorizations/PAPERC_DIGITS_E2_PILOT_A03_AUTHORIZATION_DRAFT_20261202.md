# Paper C digits E2 relevance pilot a03 authorization draft

```text
stage: paperc_digits_e2_relevance_pilot
task: local/20261202-07
approved: false
signed_by: pending
attempt_id: 20261201T1430Z-a03
paper_commit: bfc55398e4db97a2c5b18f4475296d070d651d39
spec_path: docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json
spec_sha256: 48a166722bc890ff3f127ff9176c4d3ff4fcb3024607db60440bb26d2b50d306
review_path: pending
review_sha256: pending
preflight_path: pending
preflight_sha256: pending
```

Draft for independent review under R1-PAPERC-E2-A03-DEEPTHOUGHT2. Finalize
the executable and spec pins after code review, then fill the review and
preflight binding from the accepted exact package. The current placement
uses the preliminary Compute record at `912f24c02102af943d0a389220cd97e1e85fe293`.
Confirm the final GPU lease and attested runtime against the accepted
same-host preflight before presenting this note to the author.

## Scope and accounting

The relevance pilot uses SPT-1 at `h = 0` on 60 `digits_mlp` roots. The
original stage governs the selected starting configuration, proposal and
decision rules, eligible observations, coverage, noise units, stakes,
thresholds and analysis. Keep the original ordered roots `s54000` through
`s54059`, including all original training, split, proposer, audit and
bootstrap keys. The registry reserves `[54000, 54060)` and
`[10500000, 10560000)`. The canonical roster SHA-256 is
`c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265`.
The original [launch note](paperc_digits_e2_pilot_20261201.md) binds the
design, runtime and sealing checks.

| Charge | Stage ceiling | a01 consumed | a02 consumed | a03 maximum |
| --- | ---: | ---: | ---: | ---: |
| Manager calls | 4,800 | 413 | 1 | 4,386 |
| CPU executions | 13,860 | 1,344 | 1 | 12,515 |

a01 had 20 complete roots, one partial and 39 unstarted. a02 sealed
`WindowClosed` with one partial root and 59 unstarted. The a02 STOP
SHA-256 is `41b5f4b8a9893983bf2fce6f29ecaca8e70f22502729736189689d5b5ae60538`
and its seal receipt SHA-256 is
`4822823a440461f4990bbd7d432655e5bfdf02957fb8382024c14a410938e4f2`.
Keep both attempts and their seals separate. a03 recomputes all starts,
proposals and audits. Its observations alone enter the relevance
denominator. The earlier attempts contribute their spent charges and
incident disclosures. [a01 STOP summary](../reports/paperc_digits_e2_pilot_20261201/STOP_SUMMARY.json)
· [a02 STOP report](https://github.com/dowlingwong/Agent_paper_B/blob/5cc8384ee/reports/20261202-25-e2-a02-stop.md)

The per-root ceilings remain 80 calls and 20 candidate runs, with one
measured start and K = 10 joint audits per distinct retained configuration
and predecessor. Persist each charge claim before dispatch, recheck
admission, and reconcile issued claims against complete and partial work
at seal. Count uncertain requests as spent. A cap, resource or protocol
STOP seals the attempt as `relevance unevaluated` with coverage. Preserve
the fixed order. Fork, restore and prospective collection require their
own authorization.

## Placement and fresh paths

The worker, llama-server and watcher run on deepthought2 as `dwong`.
The worker uses the pinned interpreter and package list, one worker
with one thread for each capped library, affinity `0-62` and load
ceiling 64. Use the same affinity for the proposer and watcher.

| Binding | Candidate value |
| --- | --- |
| Output | `/ceph/dwong/paperc_digits_e2/20261201T1430Z-a03` |
| Scratch | `/tmp/paperc_digits_e2_20261201T1430Z-a03` |
| Seal | `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a03` |
| Admission | `/ceph/dwong/paperc_digits_e2_dispatch_20261201T1430Z-a03/admission.json` |
| Roster lock | `/ceph/dwong/paperc_digits_e2/roster.lock` |
| Proposer URL and model | `http://127.0.0.1:18095/v1`, `llamacpp/gemma4_31b` |
| GPU | NVIDIA L40S, `GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279` |
| GPU lease | `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu1.lock` |
| GGUF | `/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf` |
| Server | `/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server` |

The spec pins the GGUF, server, libraries and inference settings. Use
context 32768, one slot, `-ngl 999`, Jinja, K/V cache `q8_0`, thinking
off, `cache_prompt=false`, and temperature 0.2 with the original seed
keys. Start the server under the verified exclusive L40S lease with the
CUDA device pinned by UUID. Record the current host and GPU availability,
lease, actual pinned runtime, and co-tenant compute-process count and
memory. Paper B retains priority throughout. Release the window on Paper B
demand and seal any started attempt under the existing protocol.

Before dispatch, verify a01 and a02 are sealed and exited, the new paths
are unused and canonical, and no existing Compute job claims a03. Record
a fresh Compute journal ID. Start the watcher with a new static identity
and the exact local nodename as `server_host`, `proposer_host: deepthought2`,
`attempt_id: 20261201T1430Z-a03`, `route: R1 deepthought2 local loopback`,
the ordered affinity list for CPUs 0 through 62 and all spec-pinned
proposer fields. Bind the live server and watcher IDs and process starts,
watcher boot ID, server and GGUF file identities and job ID. Use the
local watcher with the spec-pinned script and module. The local receipt
omits the remote supervisor field.

The watcher publishes a fresh monotonic heartbeat and a route generation.
The runner accepts only a ready generation at dispatch and before a
manager reply can enter the campaign. It keeps the existing bounded
hold protocol for transport loss between operations. The receipt must
also attest the original proposer and watcher identities and continuing
resource availability. An interrupted or uncertain manager call remains
charged and seals the attempt. Preserve the STOP reason, exact spent
charges, coverage, job and close metadata, and seal receipt digest.
Verify the seal before reporting completion. A further attempt requires
a fresh author decision with updated stage accounting.

## Exact runtime check and dispatch

Use the clean executable checkout on deepthought2, the pinned harness,
and the exact spec bytes copied outside the code checkout. In the reviewed
launch window, set `PAPER`, `HARNESS` and `SPEC_FILE` to those paths and
run the label-free check. The check creates no pilot roots, manager calls
or charge claims.

```sh
cd "${PAPER:?}" || exit 1
git fetch origin || exit 1
test "$(git rev-parse HEAD)" = bfc55398e4db97a2c5b18f4475296d070d651d39 || exit 1
test "$(sha256sum < "${SPEC_FILE:?}" | cut -d " " -f 1)" = 48a166722bc890ff3f127ff9176c4d3ff4fcb3024607db60440bb26d2b50d306 || exit 1
export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
export PYTHONPATH="$PAPER/paperC/src" PYTHONDONTWRITEBYTECODE=1
export AR_HARNESS_ROOT="${HARNESS:?}" LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1
export LLAMACPP_CACHE_PROMPT=false
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
admission=/ceph/dwong/paperc_digits_e2_dispatch_20261201T1430Z-a03/admission.json
taskset -c 0-62 python3 -m paperc.e2_pilot_run --paper "$PAPER" \
  --spec "$SPEC_FILE" --window "$admission" --preflight || exit 1
```

Record the successful runtime check and current admission against the
fresh Compute job key. After independent acceptance and the separate author
signature, the coordinator publishes the exact note at
`docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md`, the spec,
review and preflight binding, and PLAN §10 row
`R1-PAPERC-E2-A03-LAUNCH` with the signed note digest. Compute rechecks
availability, paths and identity before dispatching in the same shell.

```sh
git fetch origin || exit 1
test "$(git rev-parse HEAD)" = bfc55398e4db97a2c5b18f4475296d070d651d39 || exit 1
test "$(sha256sum < "${SPEC_FILE:?}" | cut -d " " -f 1)" = 48a166722bc890ff3f127ff9176c4d3ff4fcb3024607db60440bb26d2b50d306 || exit 1
taskset -c 0-62 python3 -m paperc.e2_pilot_run --paper "$PAPER" \
  --spec "$SPEC_FILE" --window "$admission"
```
