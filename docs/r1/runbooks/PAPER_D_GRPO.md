# Paper D · GRPO engineering runbook

22 December 2026 · [Canonical plan](../../../canon/PAPER_D_PLAN.md) · [Decision](../PLAN.md#10-open-decisions) · [Coordinator intake](../../../paperD/intake.json)

## Admission

Use the existing Coordinator. Give B §4A monitoring, §4F corrections and reviews, D.3c and all ready B work first use of people, slots, devices and storage. D has no reservation against B. Check priority at every dispatch and before each bounded step. If a B dependency could be delayed, save D state at a safe boundary, release D resources and record WAIT_B with an owner and a recheck on capacity change. During pressure or active recovery, queue only. No competing experiments, duplicate workers, resource limit changes, remote submissions or borrowing of C's pilot allocation.

Use a D-only ledger, namespace and candidate directory. Key a unit by stage, input digest, policy revision, root and attempt. Check for an existing receipt, active owner or ambiguous remote job before any dispatch. Reconcile unknown status without resubmission. Never count D work as B progress. Keep the existing memory, child cleanup, timeout, network, isolation and admission rules. No protected inputs, writes into B outputs, new downloads or GPU expenditure in D0.

## Reuse inventory and missing work

| Existing source | Candidate reuse | Required adapter and evidence |
|---|---|---|
| [Model registry](../../../r1/c3/train/registry.py), [Kev pilot](../../../r1/c3/train/kev_distill_pilot.py) | Kev-0.8B identity and file checks | Pin tokenizer, template and legal action tokens. Distinguish upstream weights from any trained adapter. Verify local availability and hashes before loading |
| [SFT](../../../r1/c3/train/sft.py), [trainer](../../../r1/c3/train/trainer.py) | Reproducibility, batching, checkpoint conventions | Implement differentiable action log probabilities, behavior snapshot, frozen reference, optimizer and adapter state. Existing belief losses cannot stand in for the policy loss |
| [E2 fork](../../../paperC/src/paperc/e2_fork.py), [SGD-DL restore](../../../r1/c3/sgd_dl_restore.py) | A/A and paired-state checks | Port contracts only. Build new synthetic state, RNG and immutable prefix hashes. Never reuse old digits seeds, replay protected branches or assume B §4F is certified |
| [Exact controls](../../../r1/c3/paperc_exact_controls.py), [D.3c tree](../../../r1/c3/d3c_tree.py) | Known dynamics and branch structure | Add common-root online sampling, action masks, current-policy version checks, independent terminal scorer and fresh-root split |
| [A4 audit](../../../r1/c3/a4_audit_plan.py), [accounting](../../../r1/c3/accounting.py) | Audit and resource accounting patterns | Create separate D manifests, append-only receipts, cost limits and a fail-closed restart test |

## Work order

| ID | Owner | Deliverable and completion proof |
|---|---|---|
| D0-00 | Coordinator | Reconcile existing D orders. Record B capacity decision and one idempotent assignment per ready unit. Return assignment IDs and actual claims |
| D0-01 | Implementation + Local | Independently implement the learner and numerical controls. Extend [CPU oracle](../../../paperD/oracle.py) with tensor implementation and compare values and gradients. Test clipping in both directions, masks, flat groups, NaNs, stale versions, mixed roots, duplicates and partial groups |
| D0-02 | Compute | Read-only inventory of allowed Kev weights, tokenizer, runtime and writable D storage. Propose peak RAM/VRAM, seconds and disk cap from measurements or a bounded estimate with assumptions. No allocation or launch |
| D0-03 | Implementation + Compute | Build deterministic two-step fork environment, rollout schema, atomic checkpoint and one-process sampler/learner. Test A/A replay, forced interruption, no double update and cleanup under the existing managed test runner |
| D0-04 | Science + Local | Independently reproduce oracle outputs, verify data boundary and reward sign, inspect negative tests, resource plan and model binding. Return pass, concrete repairs or a scoped stop |
| D1-01 | Compute + Implementation | Once admitted, run exactly the Kev-0.8B smoke below and return hashes, raw metrics, resource and cleanup receipts |
| D1-02 | Science | Check fresh rollout and restart independently. Record engineering verdict. Keep D2 and larger models closed |

D0-01 and D0-02 can proceed independently in spare slots. D0-03 requires both. Send failures to their owners with evidence and a changed test or repair strategy. After three same-cause failures require an independent implementation or interface review. Never retry a scientific rejection as a resource event. A queued card or heartbeat is not a result.

## D1 minimal Kev loop

Use the pinned jaredpalmer/kev-0.8b revision `788ddbdd65715bb03a56788c822f6c632c9a551d` from the registry. Require verified local files, D0 acceptance, explicit available D resources with hard caps and no contention with B. No D GPU budget has been assigned by this decision. If no eligible route exists, return the smallest concrete resource request. Keep all other work moving.

1. In one managed process load a frozen base plus a trainable adapter. Record versions, optimizer, prompt, seed, device, memory ceiling and kill deadline. Use two legal single-token actions verified with the tokenizer. Fix temperature 1 and use the same normalized distribution in collection and learning.
2. Synthetic fixture only. At step one action A earns 1 immediately and terminates with total 1 after the second action. B earns 0 immediately and leads to terminal total 2 for second action B or 0 for A. Reveal only the observed prefix. Independently recompute the final score from the action trace. Keep the delayed reward out of the prompt.
3. Restore the root twice with identical RNG to check A/A. Then draw four on-policy suffixes with distinct streams, two actions each. Save root and policy digests, suffix IDs, streams, masks, log probabilities, rewards, lengths, costs and stop reasons. Reject partial groups. If all scores tie, record NO_SIGNAL and stop without resampling or updating.
4. Verify old/current ratio 1 within declared numerical tolerance. For the smoke propose ε=0.2, β=0.01, one optimizer step at 1e-5 and gradient norm cap 1. Log logits, KL, clip fraction, gradient norm and trainable-weight digest before and after. Require a finite nonzero update, unchanged reference and zero gradients on masked outputs. Exercise clipping separately in D0 because the first on-policy ratio is one.
5. Atomically persist adapter, optimizer, sampler and environment RNG, root, counters and commit marker. Reload in a fresh process. Match the fixed probe logits to the saved updated policy within a predeclared dtype tolerance and verify identical actions and rewards on deterministic replay. Generate a fresh suffix under the new version and reject old version reuse. A crash before commit must never cause a duplicate debit or optimizer step.
6. Confirm owned children, GPU contexts and temporary resources are released. Record actual costs and resource peaks, any interference and unresolved discrepancies. Report engineering success only. A single update cannot establish learning or superiority.

Store immutable D receipts with source hashes, input hashes, job identity, exit code, artifact digests, review and next owner. Publish no scientific claim from smoke tests. Stop at D1 pending the separate D2 design.

## Team amendment · 22 December 2026

The existing Coordinator now owns six resident roles across B, C and D. Implementation is dedicated to Paper D. It owns the differentiable learner, the Kev adapter, behavior and reference snapshots, action masks, common-root sampling, optimization, weight publication, durable restart, tests and reproducibility. Local independently computes CPU controls and checks masks, credit assignment, numerical gradients and negative cases. Compute retains B priority, performs D preflight and alone controls remote jobs. Science independently rules on D0 and D1. Writer uses verified results only.

Keep the original D0-00 claim. Apply this role change prospectively to the same dependency graph. Queue only under pressure or B recovery. D has zero allocated GPU seconds. No downloads, protected reads, larger models or scientific rollout. Native Claude child agents stay disabled until a shared four-call admission and non-recursion control is demonstrated. Parallel work uses distinct, metered resident assignments.
