# Paper C digits E2 A/A restore — launch authorization

```text
stage: paperc_digits_e2_aa_restore
task: local/20261204-02
approved: true
signed_by: author, 5 Dec 2026, in the coordinator session: "签 Paper C A/A 启动说明"
attempt_id: 20261204T0000Z-aa01
paper_commit: 075af61f0e2732e4773144df5d065dcfc0a4177f
harness_commit: a3fedbbd44309b3fdf99d853ad841b9ec2c299e2
spec_path: docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json
spec_sha256: b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687
seed_manifest_sha256: 1a1ba7d4002fbbd78a1c34b5a099c1b620e1167b61350e219a2a7278a883ba69
review_path: docs/r1/reviews/PAPERC_DIGITS_E2_AA_BINDINGS_REVIEW_20261204.md
review_sha256: d4d4f74c6e089d049714825ef273e72bba88033314eda921b449c7034a23b622
preflight_path: docs/r1/reports/e2_aa_preflight_20261204/E2_AA_PREFLIGHT_BINDING_20261204.md
preflight_sha256: 9f32c985bb606b89f652628a54dc257d09257795c77a3c120d6fbcc1e3331243
```

This is the separate launch under R1-PAPERC-AA-REFERENCE-A. The
[stage design](PAPERC_DIGITS_E2_AA_RESTORE_AUTHORIZATION_DRAFT_20261203.md)
and [exact spec](../proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json)
bind the fresh development cohort, capture, replay, and accounting rules.
The a01–a03 relevance attempts retain their separate scopes and seals.
This stage collects A/A restore fidelity only, with no fresh audits,
paired forks, prospective runs, or new relevance readout.

## Cohort, budgets, and verdict

Run the twelve `digits_mlp` reference roots at `h = 0` with matched train
and split keys 54060 through 54071, the pinned measured start, and the
reviewed proposal and keep rules. Each root has one measured start and
caps of 80 manager calls and 20 candidate executions. Capture every
eligible pre-decision E2 state. Seal the eligible roster and record the
reference seal digest and selected identities before replay. Draw one
eligible trial per selected root using NumPy 2.4.4 PCG64 and key 60111
under the pinned selection rule. The D26 vector SHA-256 is
`0be88c7e86075fba47efba84edc1f6a6e9f4de4d50970e65d5f9d9db77759026`.

| Phase ceiling | Manager calls | CPU executions |
| --- | ---: | ---: |
| 12 references, including measured starts | 960 | 252 |
| At most 12 continuations, with inherited remaining budgets | 960 | 240 |
| Aggregate | 1,920 | 492 |

A replay starts with the recorded first action on the already-debited
state, at zero additional manager calls and zero candidate executions
for that action. Compare ordered edits and actions, legal mask, budget
and stream positions, binary64 metrics, and terminal reason and config
through termination. PASS requires all twelve continuations to match.
If fewer than twelve roots qualify, seal coverage and spend as
`DEFER_REFERENCE_SHORTAGE` with zero continuations. A parity divergence
is `FIDELITY_STOP` for author disposition. Preserve its root, trial,
reported step, and mismatch class. A resource interruption leaves
restore unevaluated. Record complete and partial charges and count
uncertain calls as spent. Verify the final seal and leave any further
attempt to a new author decision.

## Accepted preflight and production admission

Compute's inert attempt-2 preflight returned exit 0 and `dispatch: false`
with one ready admission read, and left the three attempt roots unused.
The [preflight binding](../reports/e2_aa_preflight_20261204/E2_AA_PREFLIGHT_BINDING_20261204.md)
is from accepted evidence tip `6fe039ab521314aba08f8f13b974032eda8b7bc6`.
The [independent host review](../reviews/COMPUTE_20261204_02_AA_PREFLIGHT_REVIEW.md)
on `7a7ad10e1c29b6264574739874c58a1f0e2a6517` has SHA-256
`fc87f867d58bd2ab68b112f191a2bc451cc8db784f0bb10740406349c0cbc9d9`.
The preflight's model and server hashes identify spec pins. Separate
server and watcher process captures demonstrate affinity 0–62. The
preflight invocation used the same affinity wrapper, and post-run
cleanup was checked separately.

Compute owns the live production window on deepthought2 as `dwong`.
Paper B has priority, including the T1 release. Check the submission
journal and remote IDs before reserving a new production job record.
The prior inert sessions were `aa-preflight-20261204T0000Z-aa01` and
`aa-preflight-20261204T0000Z-aa01-b`. Verify the three attempt roots are
canonical and unused and obtain a fresh ready receipt. The inert window
has closed and its receipt was revoked.

| Binding | Value |
| --- | --- |
| Output | `/ceph/dwong/paperc_digits_e2_aa/20261204T0000Z-aa01` |
| Scratch | `/tmp/paperc_digits_e2_aa_20261204T0000Z-aa01` |
| Sealed | `/ceph/srv/dwong/paperb/paperc_digits_e2_aa/20261204T0000Z-aa01` |
| Admission | `/ceph/dwong/paperc_digits_e2_aa/dispatch-20261204T0000Z-aa01/admission.json` |
| Device and lease | L40S `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock` |
| CPU and worker | Affinity 0–62, load ceiling 64, one worker with one thread per capped library, 600 s worker task bound |
| Proposer | `llamacpp/gemma4_31b`, `http://127.0.0.1:18095/v1`, one slot, context 32768, q8_0 K/V, thinking off, prompt cache off |

Verify the live runtime against the spec and use the accepted
[Compute route](../reports/e2_aa_preflight_20261204/RECORD.md) to start the
pinned server under the exclusive lease and the pinned watcher with
fresh process and file identities. Apply affinity 0–62 to the server,
watcher and runner. Record current occupancy, actual affinity, identities,
lease and job ID. Use the reviewed watcher and release the window on
Paper B demand. The runner rechecks admission around each durable
reservation and when accepting manager replies.

## Publication and dispatch

After independent acceptance of this note and the author's signature,
the coordinator fills `approved` and `signed_by` and publishes the signed
note, the accepted preflight record and review, and PLAN §10 row
`R1-PAPERC-AA-RESTORE-LAUNCH`. The row binds the exact signed note SHA-256,
spec SHA-256, executable and harness commits, and review and preflight
paths and hashes. The unsigned note and R1-PAPERC-AA-REFERENCE-A confer
preparation authority only.

After publication, in the fresh production window use the clean detached
paper checkout, clean pinned harness, and exact spec copied to a path
outside the paper checkout. Set `PAPER`, `HARNESS` and `SPEC_FILE` to
absolute paths. In this shell the preflight is inert and the signed
runner checks published authority before dispatch.

```sh
cd "${PAPER:?}" || exit 1
git fetch origin || exit 1
test "$(git rev-parse HEAD)" = 075af61f0e2732e4773144df5d065dcfc0a4177f || exit 1
test "$(git -C "${HARNESS:?}" rev-parse HEAD)" = a3fedbbd44309b3fdf99d853ad841b9ec2c299e2 || exit 1
test "$(sha256sum < "${SPEC_FILE:?}" | cut -d ' ' -f 1)" = b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687 || exit 1

VENV=/ceph/dwong/r1_prepare_20261025/venv
export PATH="$VENV/bin:/usr/local/bin:/usr/bin:/bin"
export PYTHONPATH="$PAPER:$PAPER/paperC/src" PYTHONDONTWRITEBYTECODE=1
export AR_HARNESS_ROOT="$HARNESS" LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1
export LLAMACPP_CACHE_PROMPT=false
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

taskset -c 0-62 "$VENV/bin/python3" -B -m paperc.e2_aa_run \
  --paper "$PAPER" --preflight "$SPEC_FILE" || exit 1
taskset -c 0-62 "$VENV/bin/python3" -B -m paperc.e2_aa_run \
  --paper "$PAPER" --run-signed "$SPEC_FILE"
```
