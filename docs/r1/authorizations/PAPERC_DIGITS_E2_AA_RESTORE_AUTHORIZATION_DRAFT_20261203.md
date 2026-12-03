# Paper C digits E2 A/A restore — unsigned stage draft

```text
stage: paperc_digits_e2_aa_restore
task: local/20261203-04
approved: false
status: blocked_reference_snapshots
signed_by: pending
attempt_id: pending
paper_commit: pending
harness_commit: pending
spec_sha256: pending
seed_manifest_sha256: pending
review_sha256: pending
preflight_sha256: pending
```

## Decision on the reference trajectories

The a03 relevance pass satisfies the relevance prerequisite. The a03 runner supplied
`snapshot_hook=None` on its durable-charge path. Its seal covers 749 files, including all 60
ledgers, events, decision records and starting and terminal configurations. The sealed file list
contains zero predecision snapshot trees or snapshot manifests. A ledger can show what happened after
an action. It cannot certify the workspace, pending candidate, ledger prefix, proposer memory and
stream positions captured before that action. The 12/12 restore check requires that live capture
and an independently restored continuation through termination. Current coverage is **0 captured
reference roots, 0 replays, restore unevaluated**. This is a preparation STOP before dispatch.
[Core memo](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md) ·
[a03 runner](../../../paperC/src/paperc/e2_pilot_run.py) ·
[a03 seal metadata](../reports/e2_a03_result_20261203/captures/SEAL_RECEIPT.json) ·
[Restore contract](../../../paperC/docs/PLAN_ADDENDUM_20261119.md#b-fork-restore-fidelity-b11-spt-0)

**A (proposed).** Prepare a fixed fresh development cohort of 12 live reference roots to capture
snapshots, followed by at most 12 A/A continuations. The author decides the new reference
collection and its ceiling before any such collection. A cohort of 12 minimizes the reference
budget and requires at least one eligible E2 point on every root to proceed. If fewer than 12
roots qualify, defer, seal the coverage and spend, and take any additional roots back to the
author. Preserve a03 as the frozen relevance result. This proposed stage does neither a new
relevance readout nor a keep/discard comparison.

**B.** Defer restore. The a03 development readout stands, and the prerequisite for paired forks
stays open. No additional collection is needed to record this disposition.

[Stage design §§2–5](../../../paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md#2-conditional-paired-fork-feasibility) ·
[R1-STAGE-APPROVAL, R1-PAPERC-E2-STAGE-A and R1-PAPERC-E2-A03-LAUNCH](../PLAN.md#10-open-decisions)

## A. Reference capture and exact replay contract

- Fixed node `digits_mlp`, SPT-1 `h = 0`, a03's guarded measured start, structured single-edit
  proposer, fixed execute-if-valid policy, append-only memory, frozen G2 constant prior, positive
  posterior keep rule and original termination conditions. Each root has one measured start, W = 20
  charged candidate runs and N = 80 manager calls. Preserve the parse and infrastructure failure
  classifications. This stage has zero fresh audits. The audit cursor remains at its initial position.
- During each live root, capture every eligible E2 point after candidate measurement and before the
  keep/discard transition. Join eligibility to the complete sealed root records using the reviewed
  E2 pilot extraction rule. Bind the live workspace and separate incumbent and candidate trees,
  pending proposal and measurement, ledger prefix, proposer prompt/memory inputs, guard/terminal
  state, behavior/action mask, versioned keep prior, budget counters and all active stream positions.
  Bind the worker's fixed train/split pair, D26 trial/revision cursor, repetition 0, and the
  declared unused exploration and audit positions. Bind the authoritative workspace bytes and the
  state hashes to the reference root and trial.
- Seal the reference cohort and publish a digest of its complete eligible root/trial roster before
  starting replays. Use the independent restore draw in the next section. Compare the live reference
  suffix with one fresh restored continuation per sampled point under §B(3). The two-restored-arm
  requirement applies to eventual paired forks. Apply the reference root's recorded first legal
  action to the already debited state. The first action issues zero manager calls and zero candidate runs.
  Re-run the remaining decisions with the pinned worker and live proposer. Each replay inherits
  W/N consumption and traverses the actual continuation code to the same declared termination.
- Require all 12 points to match through termination. Check the first committed record and each
  later edit/action/keep, budget and next-incumbent sequence, including terminal reason and config.
  Compare finite key metrics using IEEE-754 binary64 bytes on the same deterministic CPU layout,
  including the sign bit of zero. Compare explicit no-measurement states for invalid/skipped
  steps. Preserve ordered step identities to catch omissions and extra steps. Include proposer
  seed/revision and prompt-input parity, worker train/split positions, and equality of the legal
  action mask. A missing required field fails the check. Report first divergence with root, trial,
  step and mismatch class, and seal the scene under R1-PAPERC-RESTORE. A reference shortage or a
  resource loss leaves the result unevaluated. A fidelity mismatch is a STOP for author disposition.
  Paired forks require a recorded pass and their own explicit release.

### Executable pin outstanding

The a03 executable is a reference for the start, proposer, worker and policy. The restore job
needs a B11 capture-and-replay adapter. At harness
`a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` the starting interfaces are
`capture_snapshot`, `write_snapshot`, `read_snapshot` and `resume_campaign` in
`src/autoresearch/control_plane/snapshot.py`. The built-in `run_restore_audit` calls
`resume_campaign` with its default zero continuation horizon and checks the first record's
metric using numeric equality. At E2 that provisional metric was already measured and stored.
It cannot establish terminal trajectory parity. The adapter needs a fresh, charge-guarded worker
and manager, a through-termination continuation with the original budget and keep prior, separate
attempt paths, and an exact parity comparator. The starting horizon calculation is
`budget_total - budget_consumed - 1` after completing the captured trial, with the original
worker and call ceilings still enforced. Bind the extra state in the capture step above and
demonstrate that the recorded action recreates the memory-visible committed record. Test both a
first-trial point and a last-budget point, wrong prefix/cursor/mask, altered metric bits, charge
refusal, partial paths and terminal mismatch in an inert fixture. A harness change, if required,
needs an independently accepted exact pin and the corresponding stage binding. There is no launch
command at this preparation STOP.
[Stage design](../../../paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md#5-stage-decision)

## Candidate seed binding and ceilings for A

| Use | Proposed binding |
| --- | --- |
| Reference root train/split | `[54060, 54072)`; same key for the matched train and split of each root |
| Proposer | `pc-digits-e2-aa-v11-digits_mlp__s<seed>`, D26 with original trial/revision and repetition 0 |
| Selection | NumPy 2.4.4 PCG64 seeded with the registered `60111` restore key |
| Continuation | The corresponding reference root's exact unspent proposer and worker stream positions |
| Exploration and audit | Unused in this stage. Retain their declared initial positions. |

Freeze the eligible roster in ascending seed and trial order. If at least 12 roots qualify, sample
12 uniformly without replacement, sort the selected roots by seed and draw one eligible trial
uniformly per root using the same design stream. The draw takes eligible identities only and runs
before inspecting any continuation outcomes. Apply
the threshold before any replay. Bind the manifest, registry and checker hashes after review. The
proposed reference block is within `paperc_instances`, between the relevance roots and the
reserved later-development roots. The exact manifest expands all 80 × 3 trial/revision keys per
root and checks them against active reservations, the a03 keys, C(b) and the declared D.3
deployment, smoke and verification namespaces. For independent reproduction, the candidate 2,880
D26 values (seeds in ascending order, trials 1–80, revisions 0–2) serialized with
`paperc.e2_pilot.canonical({"keys": keys})` have SHA-256
`0be88c7e86075fba47efba84edc1f6a6e9f4de4d50970e65d5f9d9db77759026`.
Reject a deliberate collision fixture. A/A sharing
is limited to the matched reference and replay streams. No paired-fork or prospective seed is used.
[Registry](../../../paperC/seeds/registry_v1.json) ·
[Registered digits keys](../../../paperC/seeds/registry_e2_extension_v1.json) ·
[D.3 seed declaration](D3_PREDECLARATION_DRAFT_20261129_R7.md#4-instances-and-seeds--declared-blocks-settled-by-r1-d3-choices-2-disjoint-from-every-namespace-in-the-repository)

| Charge category | Manager calls | CPU executions |
| --- | ---: | ---: |
| 12 new live references (including measured starts) | 960 | 252 |
| 12 restored continuations (no start or audit charge) | 960 | 240 |
| Proposed aggregate hard ceiling | 1,920 | 492 |

Each restored suffix has the original remaining call and run budgets, which tighten the
continuation ceiling per point. Apply the aggregate limit before dispatch and journal uncertain
calls as spent. Reconcile all complete and partial charges at seal. No automatic extra roots or
replacement attempts. The original 960-call/240-CPU proposal covers continuations. The additional
960 calls and 252 CPU executions cover the new live references under A. The a03 ceilings remain
bound to the relevance pilot. At the stage design's planning rates, A costs up to 3.73 serial
proposer-hours and 4.10 CPU-core-hours before overhead. The 600-second worker task bound is the
one used by the a03 worker. The planning estimates do not decide passage or timing.

## Runtime, Paper B resource window and sealing

Proposed route is a03's verified deepthought2 layout: account `dwong`, one worker, CPU affinity
`0-62`, load ceiling 64 and executable `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`.
Put its `bin` directory first on `PATH`. Bind package-list SHA-256 `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3`.
Set `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `NUMEXPR_NUM_THREADS`
to 1. CPU affinity and runtime must agree across the live and restored processes. Pin the
same-host model and server bytes, libraries, local endpoint, L40S UUID, exclusive lease,
`gemma4_31b` thinking off, one slot, context 32768, q8_0 K/V and `cache_prompt=false` as in the
a03 spec. Compute must verify the live identities and resource reserve, fresh attempt and journal
IDs and the exact non-collection preflight before dispatch. Recheck Paper B capacity and the
watcher before each dispatch, including after reserving a charge. Release the window on Paper B
demand and seal any started work. Compute owns admission and launch after published authorization.
[a03 spec](../proposals/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json) ·
[a03 binding](../reports/e2_a03_samehost_preflight_20261202/E2_A03_PREFLIGHT_BINDING_20261202.md)

The exact spec must give unique output, scratch, admission and seal paths outside the relevance
pilot's tree. Reject any existing destination, unbound authority, unresolved lease or mismatched
live identity. Store the reference seal and cohort/selection manifest, snapshot layer hashes,
replay and charge records, divergence or coverage summary, runtime and admission receipts and
terminal status. Write the seal receipt last and verify all listed bytes and exact tree coverage
from a clean read. Preserve partial attempts with first divergence or STOP reason. Use the existing
coordinator publication path and a new PLAN §10 row binding the accepted exact runner, spec,
review, preflight and signed note. This draft is for the reference-scope decision and remains
`approved: false`.
