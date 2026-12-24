# E4: ruling on the admission and on the continuation

**ACCEPT**, case `quality-e4-admission-r1`, request `cc85ab4568f2a6940f2d329c4d500cbf085fb449b5b2d0b7fd36e83f144bed21`, 24 December 2026. The question stands below the ruling.

## Handoff

Design clarification for quality-e4-stage-r3, revision 5, only.

1. ACCEPT the proposed §7 rule. Freeze PLAN first. Match IDs containing `d3c` or beginning `quality-e5`. Except only `20261219-d3c-ada-residency-r1` with verdict SHA-256 `7e931cde5be6843dbcdf6ed8cbe811e07c8b33fc30277972f694053054d73a7e`. Retain its decision and exception reason in the admission record. Refuse on any other matching ACCEPT, any binding D.3c/E5 PLAN row, changed exception bytes, missing or incomplete records, unreadable evidence or evidence older than 600 seconds. Adopt all proposed controls. Leave the pilot unchanged.

2. ACCEPT delegation to the runner with this exact §8 reading. The wrapper verifies termination, GPU release, lease and safety conditions and records the interruption. The identical runner may perform a charged control-only startup under the original clock. Before decoding images, training or advancing any study unit, it must verify all applicable bindings, compute the mandatory disposition from outcome-blind ledger inputs and durably record inputs and disposition. Preserve terminal recording when continuation is forbidden.

Ten starts and two consecutive starts without progress are not independent STOPs established by revision 5. They cannot veto otherwise mandatory continuation solely by count. Preserve independently binding safety interlocks and the existing manual-stop restrictions.

Apply the four-part nonexposure proof uniformly. Restart an interrupted unexposed root once in fresh storage with identical claim, slot, seeds, path, initial and recorded prefix states and epoch orders, after reconciling all charges. Preserve prepared H2 roots. Exposure, uncertain exposure or a second interruption precludes replay. Retain all attempts and verified final receipts. Exercise these rules through the existing §9 controls. No further readiness review.

## Limits

Textual ruling only. Live admission evidence, verdict-file bytes, deployed behavior and balances remain unverified. Preserve the owner pause, publication prerequisites, seals, existing STOPs, one lease, 5.5 GPU-h and 4 CPU-h. No execution, access, retry or release is granted here. The principal scientific limitation remains rare-failure precision. Even with zero differential failures, sensitivity allowances are 0.5217 and 0.7775. Restrict conclusions to the frozen policies on fresh roots using the same images.

## Rationale

Q2 predicts positive mean L10(immediate) minus L10(terminal) over 192 independent roots in six equally weighted cells. Q1 predicts positive mean L12(prefix-tuned static) minus L12(Kev) over 128 roots in two equally weighted prefixes. Arms are paired within roots. Prefix structure could explain apparent adaptive gains. The existing prefix-only comparison and policy-agreement counts are the cheapest discriminating controls. A sensitivity upper bound below zero would reverse either directional prediction.

The residency ACCEPT expressly leaves the Ada stage unaccepted. The pilot ID filter therefore produces a false refusal and misses the E5 alias. The narrowly pinned exception preserves the resource priority of the earlier ruling. Runner delegation preserves the scientific comparison if its decision is blind and precedes study work. The proposed independent restart-count vetoes conflict with mandatory continuation and could truncate the sample after otherwise recoverable interruptions. The supplied helper alone cannot establish compliance. Passing engineering controls establishes neither benefit nor equivalence.

---

## The question: two points of form before admission

Case `quality-e4-stage-r3` is accepted. No E4 epoch has run, no lease exists, no digest is published. Two points of the accepted request meet facts or code that its text did not foresee. The Coordinator does not settle them alone. Nothing else of the request changes: no sample size, seed, threshold, cap, order, seal or stop.

## Point 1. Which D.3c ACCEPT refuses the admission

**The accepted text (section 7):**

> **D.3c refusal, kept from the pilot.** PLAN is frozen first. E4 admission is then refused if D.3c has **either** an ACCEPT **or** a PLAN row under the pilot's rule. One of the two is enough. The check uses the current records and the pilot's evidence and freshness checks. Stale, missing or unreadable evidence also means refusal.

**The pilot's code** calls every Science case a D.3c case if its ID contains `d3c`, and refuses if any of them has the decision ACCEPT.

**The records on 24 December 2026:** seven such cases.

| Case | Decision |
|---|---|
| `20261219-b-d3c-144-stage`, `-r2`, `20261219-d3c-144-stage-r3`, `-r4`, `-r5` | REVISE, five times |
| `20261219-d3c-ada-stage-r1` | REVISE |
| `20261219-d3c-ada-residency-r1` | ACCEPT, 19 December 22:59 |

- PLAN has no row that binds a D.3c stage for launch. The author's row `R1-BC-QUALITY-EXPANSION-DEC23` names E5 (`D.3c-Core`) as a stage that still needs its own ACCEPT and its own binding.
- The pilot was admitted on 19 December at 07:41, before this ACCEPT existed.
- The ACCEPT concerns one definition (which processes count as foreign on a card). Its ruling is quoted in full:

> **Rationale.** R8 defines sharing by foreign compute presence. Applying sole residency to its scientific flag would change the sensitivity population and make required A5 placement deterministically ineligible. Restoring the original predicate preserves charged policy failures and prevents performance-dependent replacement. The comparison remains descriptive for the four complete Ada policies across 12 paired starts per node, with ten matched terminal audit seeds and whole-start bootstrap intervals. Memory differences and limited precision constrain interpretation. The calibration can falsify feasibility but cannot close the production timing requirement.
>
> **Handoff.** Prospective D.3c Ada design amendment only. 1. Supersede Ada stage r1 item 2 because the supplied R8 §6.1 explicitly defines ownership. Use one cumulative, verified no-foreign-process predicate for §§6, 6.1, 8.2 and card_to_itself in §6.2. Count only attested, authorized campaign workloads as owned. The idle, in-reserve A5 beside its worker qualifies. Bind any resident idle proposer explicitly with identical residency rules across arms and account for its memory. Verify consistency with signed D.3b ownership and fallback rules before freeze. Refer any departure to the author. 2. Preserve separate raw histories for foreign presence and sole workload residency, including identities of owned workloads, contexts, memory, intervals and unknowns. Redact foreign PIDs. Another resident service makes sole residency false. Neither a lease nor missing observations establish either predicate. Reconcile samples against charged worker runs and physical audits. Require clean admission and end checks. Carry any foreign sighting through the remaining attempt and audits. Stop on unresolved records. 3. Apply the unchanged node-specific G.1b three-times-slowest budget only with verified no-foreign history through the event. An owned-only proposal budget hit or worker OOM consumes the applicable proposal charges. A proposal or audit timeout/OOM following foreign presence enters §8.4 infrastructure reconciliation instead. Preserve baseline, exclusive-audit, placement, service and nonfinite-result STOPs. Never classify one event both ways. 4. Retain all completed campaigns in C7. Sensitivity requires both contrast arms to have verified card_to_itself=true through their audits. Mandatory owned A5 residency therefore does not automatically eliminate A5 pairs. Report sole-residency counts separately, including structural zeroes. Preserve all 15 sensitivity rows, denominators, exclusion reasons and R8 interval thresholds. Missing flags block analysis. No replacement or imputation. 5. No new retry rights. Keep automatic replay disabled. Only independently confirmed allowlisted infrastructure loss permits consideration of operator recovery within existing authority and funds. Seal and reconcile the failed attempt, retain all physical costs, preserve completed units and repeat only the interrupted campaign with all its audits from its original start in a fresh directory. Require the existing second-loss escalation. No replay for scientific failure, uncertainty or exhausted allowance. 6. Accept the teardown proposal as a design for separate safety review. Amendment 3 remains CPU-only. Require explicit GPU delegation and exact-scope termination authority, durable debit and independent timers before acquisition, device denial until armed, containment of nested holders, independent host expiry during manager loss or acquisition stall, and verified driver drain, recursive emptiness, lease and billing closure. No broader pidfd authority. Both release paths must meet t0+8440.21 s and the inherited 60-second loss bound. Activation offset, 8380 s runtime and 3 s grace leave at most 57.21 s minus offset for remaining closure. Unknown release retains liability. 7. Accept one separately authorized non-study calibration design on the fixed UUID, capped at 8440.21 s. Use fresh disjoint synthetic train-only namespaces, exact private build and flags, cold loading, uncached dyadic context sweeps from 256 through 32768, decode up to 4096 within context, cache resets, verification, maximum worker and audit shapes for every node, A5 worst-case features, persistence and shutdown. Retain phase timings and memory. Stop for uncovered bins, early termination, contention or missing bounds. No tuning, resampling, study reuse or §4F transfer. 8. Item 7 remains OPEN. Independently establish conservative bounds covering all reachable workloads within 8380 s, including 320 calls, up to 640 verification positions, all A5 work, 80 charged worker runs, up to 80 physical audits and all overhead. Decode alone requires approximately 156.41 tokens/s before overhead. Reforecast before every start. Finite calibration observations cannot certify unseen workloads. 9. Coordinator must verify billing quantum, actual spending, outstanding liabilities and remaining allowances. With one-second billing, 39 rows at 2.344723 GPU-h total 91.444197 GPU-h, leaving 36.555803 before other liabilities under 128. Preserve B≥9.3446785, U and stricter limits. No contingency retry entitlement. 10. Before stage acceptance, reconcile the outstanding transfer and receiver 1194027 without resend, prior smoke and Linux attempts, closed uses and inherited checkout identity. Bind the single-lease launcher, private transport, independent build, dependency maps, actual executable mappings, inference timeout removal, memory reserves and deployment checks. Verify prediction seals, all seed positions, train-only isolation of the three overlapping qualification seeds, one cold qualification without resampling, reference tokens, request traces, finite outputs and threshold/tie replay. Complete affected tests, matched final Linux suites, independent safety proof and adapted live Gate A under applicable authority. Submit the exact amended stage, costs, reporting scope and remaining allowances for Science assessment and PLAN.
>
> **Limits.** Design acceptance only. Ada stage r1 remains REVISE. The owner pause, existing STOPs and closed attempts remain effective. No execution, teardown test, calibration, qualification, reservation, protected access, retry or release is authorized. The supplied documents do not establish deployment, funding or timing feasibility.

**The conflict.** Read by the letter of the code, this design ruling refuses E4 for ever, although D.3c has no accepted stage that could use the card. Read by the purpose of the rule (E4 must not take the card from a D.3c stage that is ready), it does not.

**The gap on the other side.** A stage case of E5 will be named `quality-e5-stage-r…`. Its ID does not contain `d3c`, so the pilot's code would miss an ACCEPT of it.

**Proposed rule for E4, in its own wrapper; the pilot file stays unchanged:**
1. A D.3c case is any case whose ID contains `d3c` **or** begins with `quality-e5`.
2. Exactly one case is excepted: `20261219-d3c-ada-residency-r1`, and only with the verdict file SHA-256 `7e931cde5be6843dbcdf6ed8cbe811e07c8b33fc30277972f694053054d73a7e`. With any other content the admission is refused. The exception and its reason are written into the admission record, and the case is still listed there with its decision.
3. Everything else stays: any other ACCEPT refuses, any PLAN row that binds a D.3c stage refuses, stale, missing, incomplete or unreadable evidence refuses, age at most 600 s.
4. Tests: the present seven cases are admitted; each of these is refused: a second ACCEPT with `d3c` in its ID, an ACCEPT of a `quality-e5` case, the excepted case with one changed byte, a PLAN row, evidence older than 600 s, a missing case.

## Point 2. Who computes the next step after an interruption

**The accepted text (section 8):**

> **Continuation is a rule, not a decision [S].** After an interruption, the wrapper computes the next step from the ledger alone. It has no access to outcomes and records its inputs and result before acting.

**The code.** The wrapper does one thing after an interruption: it waits until the process group is gone and the card is free, records the interruption, and starts the identical command again under the same lease and clock. The runner then computes the next step at its start, after it has checked the digests of the code, the inputs and the design and before it decodes an image or trains, and writes the inputs and the result into the ledger of the run before it acts:

```python
def record_next_step(out, state):
    """Inputs and result are durable before anything acts on them."""
    step, path = next_step(state), Path(out)
    name = f"continuation-{len(list(path.glob('continuation-*.json')))}.json"
    sha = write_once(path / name, _bjson({"state": state, "result": step}), stale=True)
    enter_run(out, "continuation", {"file": name, "sha256": sha, "action": step["action"]})
    return step
```

- The inputs are the ledgers, the digests, the lease and the charges. `next_step` has no access to an outcome; a test changes every outcome and compares the result.
- The wrapper decides only whether a start is allowed at all: the watchdog of 18,030 s from the start of the lease, ten starts, two starts in a row without progress, a card that is not free, a stop request. In these cases it starts nothing and reports.
- The reason for this form: one implementation of the rule instead of two that could disagree.

**Proposed reading:** "the wrapper computes the next step" is met if the restarted runner computes and records it under these conditions before any other act.

## Asked

For each point: ACCEPT the proposed rule or reading, or state the exact rule to use instead. If a point is refused, the refusal and its consequence are applied as written: with point 1 refused, E4 is not started.
