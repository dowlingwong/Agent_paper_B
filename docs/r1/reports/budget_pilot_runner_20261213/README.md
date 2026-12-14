# External budget pilot P · runner readiness

Engineering only · local/20261213-15 · base `80431e48fb3c7f3ca1d0a53fb9074a7b7a2a9026`.
PLAN §10 R1-B-BUDGET-PILOT-COSTING allows preparation. This unit grants no permission
to reserve, launch, collect, open a partition or analyze. No pilot seeds are assigned.

## Compatibility and minimal changes

The signed D.3 path cannot run the pilot as declared in the design at `24dea8d2`.
The analysis below also uses Writer's unsigned `101c6855` as a proposed interface.
The harness inspected for the synthetic fixtures is `9bb416805175149eb87b71f28d77530572aa4bce`.

| Component | Existing behavior | Separate pilot implementation |
|---|---|---|
| D.3 adapter, ChunkSpec, snapshots, accounting | W=20, old seed grid, checkpoints through 20, common stopping law | `budget_pilot.reset_cell` builds fresh harness arguments per assigned start and cap. The private roster dispatches four cells per root. No D.3 chunk or snapshot invocation. |
| Manager | Trial index alone does not announce W. D26 supports an explicit key. | Announce W and 80 calls in the manager's description from the first prompt. Keep the worker spec unchanged. Use repetition 0, revisions 0–2, shared streams within cap. |
| F and S | Frozen A5 uses the sidecar and KG. LADDER carries its fitted threshold through the Bayesian keep rule. | Reuse both factories. Set actual W in the node context and compute budget. Keep the 80-slot trial budget. Preserve first-valid keep and action versions. S never verifies. |
| Verification | Harness charges candidate twice and incumbent twice under vary. | Retain that mask and both pair seeds. Record unfunded F requests from cached KG without changing the posterior action. Replay each returned revision and each charged attempt independently. |
| Terminal audits | D.3 audit seeds accept 6201–6218 only. Identical configurations shortcut to zero. | `budget_pilot_audit.audit_cell` requests each start and terminal fit separately without cache, including unchanged starts. Keep metrics private. Verify ten pairs per cell and stop on the first invalid fit. |

## Boundaries for a later reviewed launch

Use `build_manifest` once in the private preparation environment. Independent PCG64 streams
shuffle eight starts per task, permute the four cells and assign two cap streams. D26 uses
32-bit hashes. The generator takes the first disjoint stream among fixed nonces 0–255 per
slot, before any outcome. It refuses if none fits or if another allocation collides. Freeze
this proposed convention, the NumPy version, the seed map and its digest before use.
The master and audit map must stay outside the search process.

A complete, independently pinned inventory must supply Paper B and pending half-open ranges,
actual historical D26 draws and both Paper C file hashes. The code checks the pins, the
built-in ranges and all supplied reservations. It cannot certify completeness of an external
inventory. Reproduce the private map with `validate_manifest` against separately supplied
start pins, master, registry and manifest digests before materializing any `search_cells`.
Only one cell descriptor goes to a fresh search directory at a time within a root.

`reset_cell` returns arguments at the harness boundary. It neither submits nor runs a campaign.
Use the external authorization checker to verify the exact harness, frozen deployment, server
configuration (thinking off, cache off), stage admission, common hardware and clean start.
Charge every valid S proposal including duplicates. An invalid precheck has no worker charge.
Represent a failed worker attempt as failure even on a duplicate. The terminal reconciliation
uses physical attempt records, never wall time. Supply both endpoint hashes independently.
Record the configuration digest on each keep. Reconciliation requires the terminal to
match the last keep, or the restored start if no trial was kept.
Send only the values-free audit records to the checker. Keep the private audit output in the
auditor process under separate permissions. This adapter does no gain calculation or scoring.

The stage adapter must bind the eventual signed declaration, complete roster, command and
environment pins, six resource dimensions and the 65 GPU-hour ceiling. It must enforce
BATCH_EXECUTION with eight roots per batch and at most two cleared lanes, common ownership,
durable intents, reconciliation on lost replies, no retry and no refill through STOP.
Those services and device replay are outside this desk fixture. The batch integration branch
`c3afae7f4` still needs its separate joint review and enablement. Do not copy its ledger here.
The stage must freeze at 12 F40 roots short of W at 80 calls, check cumulative worker failures
above 18.53% at each close and report per-task flags. Any future sizing calculation requires
separate authority. No measurements from this unit establish cost, feasibility or an effect.
