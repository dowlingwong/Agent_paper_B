# D.3c pre-declaration draft — descriptive transfer to T1

`local/20261130-04` · desk base `d0aa33e7814d3e223b41c9cf8860db0eb048c751` · Tier E.
R1-D3-ORDER fixes the three nodes, four arms, TASL route and descriptive scope.
The remaining design choices below are proposed from the
[scoping memo](../proposals/D3C_SCOPING_MEMO_20261127.md). R1-STEP-ORDER
makes inclusion in the submission conditional on completed, reviewed work.
The coordinator records the author's design choice and separate launch authorization.

```text
approved: false
frozen: false
stage: d3c_t1_descriptive
arms: A0, A2, A3, A5
nodes: mlab_cifar10, mlgym_fmnist, mlgym_breakout_minatar
instances_per_node: 12 (proposed)
worker_run_budget: 20 (proposed, shared by main and verify runs)
proposer_call_cap: 80 (proposed)
memory: history (proposed)
paired_audit_K: 10 (proposed)
arms_frozen_record_sha256: <pending>
g5_completion_and_cross_host_receipts: <pending>
paper_and_harness_pins: <pending: reviewed code-diff controller, runner and smoke>
analysis_sha256: <pending>
smoke_spec: docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md
smoke_receipt_sha256: <pending>
signed_by: <pending: author>
```

## Population and matched decisions

Use one fresh repetition on each of 12 instances per node, 144 campaigns in all.
Proposed inclusive instance blocks are 71,001–71,012 for CIFAR-10,
71,013–71,024 for Fashion-MNIST and 71,025–71,036 for MinAtar Breakout.
These differ from G.5's 5101–5112 and the D.3a/b instance block 6201–6218.
Set the initial training and split seeds to the instance seed, using the same
initial code, dataset fingerprint, proposer and seed stream for all four arms
of a node/instance. Propose measuring the initial incumbent once per root
before the four campaigns and binding its code and metric receipt across them.
Charge that baseline as a separate shared setup evaluation and report its cost.
It uses no proposer call and precedes the campaign budgets. Keep pairing
across arms in separate ledgers. For roster index
i = instance seed − 71,001, reserve ten joint fresh audit seeds
72,001 + 10i + k, k = 0–9. Reserve verify pairs in
73,001 + 160i + 2(j−1) + p for call indices j = 1–80 and pair
indices p = 0–1. The smoke uses its own blocks. The coordinator and reviewer
must validate and publish all proposed namespaces against the complete current
registry, actual node seed mapping, G.1b/G.4b/G.5, Track S, exam, other reserved
ranges and D.3a/b before signature.

Run one `manager_proposal/v2-diff` loop for the four arms. A0 executes
applicable duplicates and uses the default strict-improvement decision.
A2 uses the rule layer, table prior, screen, verify and keep logic. A3 and A5
use the frozen T1 forecasters through the same A2 control. T1 prompt rendering
uses `history` and the frozen T1 feature interface, including the declared
excerpt. For the D.3c horizon, propose `budget_frac_left` equal to one minus
prior charged manager calls divided by 80, and `budget_index` equal to the
charged manager-call index. The frozen G.5 training horizon had 20 calls.
Calls 21–80 extrapolate beyond its training indices and the changed horizon
is a disclosed transfer condition. Use the same D.3c 80-call horizon in offline
replay and the live loop and require byte-identical features and prompts on
identical inputs. The author approves this mapping before smoke.
Within an admitted attempt, every charged proposer request spends a call and
every worker execution spends a run, including failures. A two-pair verify reruns
candidate and incumbent on each seed and consumes up to four worker charges.
A pre-execution skip can spend a call without spending a run. Under
R1-NO-TIMEOUT (1) reissued calls after infrastructure failures are exempt.
Lost attempt records are excluded from campaign counts and retained in resource
accounting. A5 sidecar compute is accounted separately
from proposer calls. Use the node's G.1b-based proposal-run budget and apply its
timeout outcome only under the exclusive-card rule in R1-NO-TIMEOUT (2).

Proposed placement is the TASL-7 RTX 4090 proposer and TASL-2 RTX 4090 worker.
Check CUDA device identity, per-card and CPU leases, free memory, foreign
processes and TASL-2 CPU exclusions 8–11. Use the same proposer and worker
hardware classes for all arms of a pair. Bind the site's approved worker
runtime, dataset, noise floor and start snapshots. Audit start and final
on the same hardware class and use another host only after its node-specific
cross-host PASS is checked. Fit the A5 sidecar alongside the worker only
under the reviewed smoke acceptance conditions. Otherwise bring a fixed
alternate placement to the author.

## Outcomes and cost

For each campaign, average the oriented final-minus-start validation metric
over its ten matched audit seeds, then divide by the bound per-node σ_node.
Identical start and final code yields zero by construction. Report each node's
paired A2−A0, A3−A2 and A5−A2 means with 95% paired bootstrap intervals
(resample whole instances within that node; proposed 10,000 draws, seed
to be bound). Report A3−A0 and A5−A0 as descriptive context from the same
complete pairs. Report all arm means, eligible and complete pairs, failures,
and counts of executes, skips, verifies and keeps, plus separate proposer,
worker, sidecar and audit charges. A stage STOP leaves coverage only.
No confirmatory verdict or D.3a/b Holm-family inference is assigned to D.3c.

The scoping memo projects 56–101 GPU-h across both campaign cards and about
11 GPU-h for terminal audits, before sidecar cost, staging and retries.
The proposed 150 GPU-h reporting threshold and placement need smoke-backed
review before signature. Report when reached under R1-NO-TIMEOUT.
Record actual charges even for repeated infrastructure-loss attempts.

## Preconditions and STOP

Develop the reviewed code-diff hook, charge counters, feature identity, sidecar
wrapper, audit and descriptive outcome builder. Changes to runtime code need
independent Tier E acceptance and zero new failures against base in the full
suite. Verify the noise-floor import closure and the existing T0 loop identity.
All eligible G.5 nodes must complete. Bind the T1 train/dev release, published
arms-frozen record and exact node constants, cross-host receipts and the reviewed
standalone [engineering smoke spec](../proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md).
After separate approval of the engineering attempt, seal its receipt and bind
the final signed pre-declaration and launch note.

A missing pin, invalid seed, failed pairing, wrong hardware or unchecked
sidecar artifact, nonfinite or failed audit seed, budget violation, data-boundary
breach or evidence change is a STOP. The launch note must state the reviewed T1
protocol failure thresholds and the fallback rule before evidence starts.
Preserve and report the scene. On infrastructure loss preserve the attempt and
retry the entire affected unit in fresh paths on the same hardware class under
R1-CARD-SHARE. Campaign and smoke outputs are outside training and arm selection.
