# Paper B and C · decision rules

R1-BC-THREE-TIERS supersedes conflicting workflow and role text, including old task cards. While the owner pause is in force, all queues stay stopped. A later owner restart restores scheduling only. Never infer permission from a restart, a missing reviewer or an old request.

## One Science agent

**Science** is the former Design and Science Review role combined. One queue, one resident supervisor, GPT-6.3 Astra at extra high. Science owns design, controls, statistics, scientific review, interpretation, support for conclusions and changes to core or frozen experiments inside the agreed scope. Use the same role for both papers. No second design memo, standing reviewer, recurring consultation or duplicate signature.

The author and research lead retain direction, scope, central hypotheses, contribution and headline choices within the evidence. Escalate cap increases, evidence-validity incidents and actions outside delegated authority. Credential and deletion rules stay in force. The Coordinator can split tasks, choose resources, dispatch authorized work, handle technical acceptance, reconcile costs and publish. It cannot change a comparison, approve a scientific exception, open a protected input or decide what results support.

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
- **Execution.** Only ACCEPT for the exact operation, version and budget can proceed after its prerequisites pass. Approval of a design alone cannot launch, release or count as evidence. Automatically submit and collect within the existing batch rules. Retry only the affected infrastructure unit in a new directory within its existing allowance after reconciling attempts, job IDs and billing. Preserve failures, nulls and exclusions. No per-root votes, repeated freeze, diagnostic committee, manual archive approval or routine author countersignature.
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
