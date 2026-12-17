# Paper B and C · decision rules

R1-BC-THREE-TIERS supersedes conflicting workflow and role text, including old task cards. While the owner pause is in force, all queues stay stopped. A later owner restart restores scheduling only. Never infer permission from a restart, a missing reviewer or an old request. Permissions of an approved stage follow [R1-BC-STAGE-SCOPE](#what-a-stage-approval-covers).

## One Science agent

**Science** is the former Design and Science Review role combined. One queue, one resident supervisor, GPT-6.3 Astra at extra high. Science owns design, controls, statistics, scientific review, interpretation, support for conclusions and changes to core or frozen experiments inside the agreed scope. Use the same role for both papers. No second design memo, standing reviewer, recurring consultation or duplicate signature.

The author and research lead retain direction, scope, central hypotheses, contribution and headline choices within the evidence. Escalate cap increases, evidence-validity incidents and actions outside delegated authority. Credential and deletion rules stay in force. The Coordinator can split tasks, choose resources, dispatch authorized work, handle technical acceptance, reconcile costs and publish. It cannot change a comparison, approve a scientific exception, open a protected input or decide what results support.

## What a stage approval covers

**R1-BC-STAGE-SCOPE (author, 16 Dec 2026).** An approved experiment includes, by default, execution under its
fixed protocol, scoring, reading the specified results, analysis, the full report and publication of artifacts that
may be public. Where older text asks for a separate author approval of these steps in a normal case, this rule applies.

- **Name it once.** The stage record lists what is run, scored, read, analysed and published, what stays sealed, and
  who checks each step. One Science ACCEPT and one PLAN row cover the list. A result still gets its one Science verdict.
- **Roles.** Science: validity, leakage, statistics, conclusions. Coordinator: execution, technical acceptance, publication.
- **Effort follows risk.** For synthetic tasks, benchmarks with computable truth and development sets: pinned code and
  inputs, targeted tests, kept raw output, an independent recomputation where it is cheap. A finding blocks only if it
  could change a result, leak protected data, exceed the budget or lose evidence. Other findings are recorded and the
  stage goes on. Protected reads and held-out claims keep their full checks.
- **Unchanged.** Frozen designs, one-time reads, raw evidence, budgets and failure records. No selection of experiments,
  metrics or reports after seeing results. Every specified result is published, also negative and inconclusive ones.
- **Ask the author only for:** a new research direction; a change of a core hypothesis or main conclusion; a budget
  increase; protected data access without authorization; an irreversible operation; a major anomaly that affects the
  validity of evidence.
- **Not covered.** Earlier STOPs, consumed test sets and reads that are already closed. A written exclusion or a spent
  allowance of an existing stage holds until the author changes it.

## Continuous dispatch

**R1-BC-CONTINUOUS-DISPATCH** applies to all open and future B/C work, including live campaigns.
Check authority and mandatory prerequisites first. A pause, lost holder, missing scope, unresolved
attempt, required check, sealed input, spent allowance or STOP still prevents the affected operation.

1. For an otherwise eligible step, block only for a credible failure of scientific validity, data
   integrity (including confidentiality and preservation) or resource safety. Examples include a
   biased comparison, a lost audit record, an unbounded charge or a conflicting GPU lease. State
   the failure path, affected operation, owner and smallest check that clears it on the existing
   card. Investigate uncertain material risks without holding unrelated work.
2. Keep refactoring, nicer logs, additional diagnostics and speculative hardening off the launch
   path when the required guarantees hold. Record them once as follow-up work. Submit the stage
   now, on its pinned version. Science lists all blockers together and gives ACCEPT with remarks
   when only suggestions remain. Recheck changed assumptions and dependencies only.
3. After the exact stage ACCEPT and PLAN entry, the Coordinator hands off all eligible steps
   in the same round. Continue within the approved protocol through collection, scoring, listed
   analysis and reporting. Preserve technical checkpoints, protected-use controls and the single
   result verdict. A clean checkpoint needs no new vote. A change to a binding pin or scope
   requires the applicable check before that change is used. Never include a new stage by inference.
4. At each handoff, refill independent Local and Writer work under the [dispatch procedure](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#parallel-work).
   A pending follow-up cannot delay a ready stage. No additional approval, checklist or idle report.

## Protect experiment time

**R1-BC-EXPERIMENT-TIME** (17 Dec 2026) applies immediately to open and future B/C work,
including the current Paper B §4A variance pilot. Use the existing card, reports and ruling.
This changes how work is organized. It grants no launch, read, retry, budget or change of pins.

1. **Bound the review.** On the pinned path, consider the actual inputs, workers, privileges,
   failure modes and independent safeguards. Include credible combined failures and missing
   guarantees. Science lists all blockers together. For each, give the binding requirement or
   reachable trigger, the affected operation, the consequence for validity, data or resources,
   and the smallest correction or decisive check. A credible risk need not have occurred.
   Without such a path or requirement, put extra hardening in remarks and ACCEPT an otherwise
   complete stage. Reopen settled points only on changed dependencies or concrete new evidence.
2. **Exercise the real path early.** Compute and Local use the smallest authorized, isolated
   engineering case through the deployed manager, controller, worker, audit and receipt checks
   in the target environment. Verify interfaces, identity, accounting, termination and output
   containment. Use cleared inputs and separate scratch space. Identify substitutions and gaps.
   Reuse matching prior checks. A stub alone cannot prove the connection it replaces. Never
   start a model, access sealed inputs or consume a study attempt on this rule's authority.
3. **Test the change.** Trace the diff through downstream consumers. Reuse component checks
   only with matching hashes of relevant code, transitive dependencies, fixtures, configuration,
   environment and test command. Check an uncertain dependency directly. Collect fixes before
   the final code candidate. Assign one matched base and candidate suite per release, share
   exact receipts under the rules below and keep zero new failing IDs. Never substitute partial
   results for a required full suite. Retain mandatory deployment and independent safety checks.
4. **Give each fix one implementer.** The Coordinator names one implementer, normally Local
   or Compute, and one owner per check. Others can reproduce, review or prepare independent work. On transfer
   record the tip, running checks and acknowledgment of release before another implementation.
   Isolate test directories, ports and test locks. Serialize work on a shared resource and keep
   real leases and production locks effective.
5. **Resolve repeated causes together.** At the second consecutive return for the same failure
   class, the Coordinator brings the owner and relevant reviewer together on the existing card.
   Trace the shared cause across affected components, combine counterexamples and give one
   correction plan and one set of exit tests. Include earlier rounds of an open stage. Verify
   the affected paths together. No automatic pass, new approval step or restart of settled work.

For §4A, consolidate prior findings on accounting, containment and identity now. Link existing
proofs, cover only remaining gaps and submit the ready packet immediately. After exact Science
ACCEPT, PLAN and required technical checks, dispatch the pilot in the same round. Retain the
first-pair technical stop, blinding, seals, all limits and STOPs. Confirmation stays separate.

## Choose by intended use before work

| Tier | Scope | Minimum work and exit |
|---|---|---|
| 1 · Explore | Synthetic or development-only diagnostics, toy runs, simulations, feasibility | Run in the permitted environment. Record the command, useful observation and next action in the card, labelled exploratory. No preregistration, seal ceremony, formal review or approval loop. |
| 2 · Engineer | Implementation, fixes, tests, environments, replay and smoke checks with cleared inputs | Build, run affected tests, provide the diff and receipt. Coordinator accepts technically. No scientific review or author signature for ordinary fixes. |
| 3 · Evidence | Any result intended to support a paper claim, held-out scoring, protected use, material change to a frozen study | One versioned stage record, one scientific assessment before exposure, automatic bounded execution and collection, one support verdict on released evidence. |

A toy experiment counts as tier 3 when used for a paper test. Split mixed cards by operation. An investigation using already released aggregates stays exploratory until a new claim is proposed. Never relabel an exploratory run as confirmation. Use fresh untouched validation for a prospective claim. A software change to eligibility, estimand, scoring or read permissions belongs in tier 3. Preserve requirements for independent proof checks and genuine safety-critical implementation checks.

## Remove repetition

- **Code.** Intermediate changes run targeted tests. Run a matched full suite only on the final code release candidate against its base, and sooner only when a specific regression risk warrants it. Reuse an exact receipt across roles for identical trees, test set, dependencies, environment and command. Compare failing IDs, require zero new failures and document any unrun checks. No full suite for a prose change. Gather review findings once and verify only affected fixes. An unresolved blocker stops only the affected work.
- **Stage.** One compact record combines preregistration, freeze and launch terms. Bind question, population, units, controls, prediction digest, pass/fail criteria, estimator, precision, multiplicity, exclusions, missing/divergent outcomes, analysis, launch pins, allowed data, costs, retries and STOPs. Use links to existing artifacts. Produce compatibility files only where an existing checker requires them. Link the ruling in the existing task and §10 when required. Never change signed bytes or attest on behalf of another signer.
- **Scientific check.** Review the pinned stage once in a fresh context. Check leakage, selection, counterexamples and power. Science can develop the design upstream and evaluate its frozen version. This is one role and does not constitute a distinct human or independent second author. If a binding protocol requires a different person, retain that condition for that case only. REVISION requests list all blockers together. Recheck only altered assumptions and dependencies. Keep unaffected approvals. Record the old digest and reason for each supersession. Changes informed by outcomes are post hoc.
- **Execution.** Only ACCEPT for the exact operation, version and budget can proceed after its prerequisites pass. Approval of a design alone cannot launch, release or count as evidence. An accepted stage covers its listed reads and publication. Automatically submit and collect within the existing batch rules. Retry only the affected infrastructure unit in a new directory within its existing allowance after reconciling attempts, job IDs and billing. Preserve failures, nulls and exclusions. No per-root votes, repeated freeze, diagnostic committee, manual archive approval or routine author countersignature.
- **CPU admission.** For new eligible tier 3 operations include [R1-BC-CPU-ADMISSION-RETRY](../docs/r1/runbooks/BATCH_EXECUTION.md#cpu-admission-retry) in the initial stage decision and manifest. The Coordinator verifies zero scientific exposure and the remaining budget. A changed admission wrapper requires only a check of the changed binding. Existing limits, protected operations and evidence STOPs stay intact.
- **One-time operations.** Bind the precise release or read in the stage record where permitted. Check the release row, predictions, inputs, identity, spend, attempt ledger and remaining use mechanically before access. Record consumption durably before exposure. Once attempted, even on failure, never reopen through retry, new ID or restart. Fail closed on uncertainty. Protect labels and unreleased measurements. Keep older signer, isolation, provenance, hash-only, irreversible-refusal and reporting obligations. No automatic protected reads.
- **After release.** Science returns one result verdict with support (supported, limited, unsupported or inconclusive), population, uncertainty, limitations, failures and the strongest defensible wording. ACCEPT on interpretation can accompany a negative result. Writer quotes that decision and evidence directly. Do not send the result back through design, repeat diagnosis or request routine sign-off. A new interpretation with a changed endpoint requires fresh assessment.

## Operation after an explicit restart

Use the Mac-local `tools/science_roles.py` in the original checkout. `status` lists current and preserved cases. The single session is `paperb-science`. Do not start either legacy worker. Reconcile retained cases, health and pending attempts first. Only the owner can release the pause. The launcher's `start` command never releases it.

Submit one cleared JSON card with `submit <path>`. Use `id`, `kind`, `question`, `operation` and `inputs`. Each input names a full local Git `commit` and `path` to a cleared design, note or released report. Never include secrets, raw records or unreleased evidence. Kinds are `design` (draft only), `stage`, `result`, `core-change`, `frozen-change` and `protected-read`. Include old and new artifacts for changes, the approved stage and released aggregates for results, and remaining allowances for launches and protected operations. For an existing draft go directly to `stage`. Verify the printed request digest with `check ID --kind KIND --digest DIGEST` and compare the exact scope. `close ID` retires a case. Retain all receipts. These checks do not replace the signed launch or single-use ledger.

Keep DACBench B and C separate. Existing requests stay on hold for reconciliation. The v1.1 design and CPU drafts alone grant no execution. Publish the prediction hash before computing any validation map. LeadingOnes is a consistency check. Reconcile the SGD-DL state, predictor bound, restore and divergence rules before use. Completed gate and C1 reads stay closed.

### Check packet size before submission

Use the [short B handoff](../docs/r1/proposals/PAPER_B_ICML_EVIDENCE_HANDOFF_20261216.md) to
choose relevant material. Use 1–16 distinct pins, at most 120,000 bytes per document and 145,000
characters in aggregate. The Mac command `python3 -B tools/science_roles.py preview CARD.json`
uses the submission checks locally and returns sizes and a digest. It sends nothing and grants no
approval. Check the exact ruling and operation after actual submission. Keep signed originals intact.
If a long ledger is needed, pin a short cleared extract identifying its original commit and rows,
plus the underlying relevant records. Never truncate a requirement to fit.
