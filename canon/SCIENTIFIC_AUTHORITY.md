# Scientific decisions for Papers B and C

Effective 16 December 2026 under R1-SCIENTIFIC-AUTHORITY in PLAN §10. Apply this division to open cards,
including earlier cards that ask the Coordinator to sign. It also governs the transfer of results between papers.

| Decision | Responsible role | Required record |
|---|---|---|
| Research direction, intended contribution, scope, central hypothesis or a new headline claim | Author with the research lead | Author decision in PLAN §10 |
| Experiment proposals, alternatives, controls, estimands, sampling, statistical methods and anticipated failure modes | Design | Versioned proposal, exact artifacts, decision criteria and counterexample |
| Independent scientific review, stage approval, evidence interpretation and whether a result supports a proposed conclusion | Science Review | Independent verdict, evidence, limitations and the strongest supported wording |
| Change a core experiment within scope, supersede a frozen analysis, preregistration or signed note, or authorize a protected read or release | Science Review | Design proposal, independent ruling for the exact operation, all pre-existing checks and a PLAN row before action |
| Resources, scheduling, task breakdown, operational acceptance and execution of approved starts and retries | Coordinator | Decision ID, pinned inputs, execution checks and receipts |
| Changes of cap, credentials, deletion outside existing explicit grants and a STOP concerning evidence validity | Author | Explicit author decision |

Science Review may reject or narrow the evidence supporting a proposed claim. No role may upgrade
the verdict, suppress a negative result, or recast exploratory work as confirmation. The author and research
lead choose the paper's claims within that evidence. A change to the central hypothesis or contribution always
returns to them, including a change disguised as an implementation detail. Continue other authorized work.

## Decision procedure

1. For a new design, stage or substantive change, Design specifies the question, target population, comparison, primary outcome, controls, uncertainty,
   multiplicity, failure handling, stopping rule, resource envelope and what would disprove the prediction.
   Bind the exact versions, launch commit and notes for an execution request. For a result, list the approved
   question and released evidence, including nulls, failures, exclusions, uncertainty and deviations.
   Result interpretations and protected-read decisions go straight to Science Review using the approved
   design and released reports. Do not request a second design document or a second signature for an
   unchanged stage. A stage request can include its design and launch checks in one review.
2. Science Review uses a separate GPT-6.3 Astra process with fresh context for each case. Reconstruct the
   argument from the evidence. Check leakage, selection bias, comparability, precision and counterexamples.
   A reviewer who originated a change cannot approve that work. Return it to Design for an independent proposal
   and require a fresh reviewer. Retain the separate code, launch and specialist checks required by each stage.
3. Only an unconditional ACCEPT on the exact proposal can proceed. REVISE, REJECT, BLOCKED, ESCALATE,
   an unresolved prerequisite or a missing, mismatched or superseded decision closes that operation.
   An acceptance of a design does not release a test set, approve a launch or establish empirical support.
   For results, ACCEPT means that the interpretation passed review. Record the separate assessment of support.
   Changing the comparator, endpoint, evidence, analysis, launch pins or scope invalidates the affected approval.
4. The Coordinator records the reviewed decision and digests once on `coord/coordinator` in
   the existing task report, then links consequential approvals in PLAN §10 as
   “Science Review under R1-SCIENTIFIC-AUTHORITY”. Publication is clerical. Never impersonate the reviewer
   or author. If a checker only accepts an old signer, stop that launch and request a reviewed compatibility
   change. Preserve the prior document, SHA-256, reasons, independent review and outcome visibility for every
   replacement. Mark changes after observing related outcomes as post hoc in both record and paper.
5. The Coordinator may dispatch unchanged, already authorized stages, select resources within caps, run
   approved retries and verify delivery. A new stage needs a stage decision covering its exact launch
   conditions. Every protected read or release needs its own specific approval. Preserve single-use accounting,
   hash-only publication, irreversible refusals, isolation and all STOP rules. A restart never renews authority.
   The Coordinator and workers check the current decision before acting. Writer cites the reviewed result ID
   and preserves its limits. An absent reviewer never transfers authority to the Coordinator.
6. Existing signed approvals remain valid within their original terms. No retroactive changes or repeat reads.
   The DACBench v1.1 design on `11c9cdf35` remains a design. The Writer's CPU notes are drafts. Route
   the B and C stages separately through Design and Science Review. Reconcile all four SGD-DL items before
   its stage decision. No validation map before the required prediction digest.

## Standing roles on the Mac

The Mac-local launcher lives beside `tools/start_workers.py` in the original checkout. If absent, keep
the affected operation blocked and restore the launcher before scheduling. The two persistent tmux supervisors are `paperb-design` and `paperb-science-review`.
Each uses Codex CLI, model `gpt-6.3-astra`, effort `xhigh`, a fresh read-only context and no model
substitution. They share no conversation or writable checkout. Keep one instance of each. Poll for work
locally, with a file check every 60 seconds while the Mac and sessions are up.
Idle checks need no model call. Reconcile unfinished work on recovery. Keep the 20-branch and 32-worktree
caps. Never create an extra checkout, local branch or second Coordinator for these roles.

The Coordinator sends one compact request from the original Mac checkout with
`python3 -B tools/science_roles.py submit <card.json>`. Reuse the existing task ID with a version suffix.
Link it in the existing queue. Use a new ID for a material revision and close the previous case.
Supply full Git commits already available locally. Bind the exact version in every reference.
Use only cleared material, including for protected-read requests. Never attach credentials, raw sealed data,
private datasets or unreleased results. The following example illustrates the fields. Replace placeholders.

~~~json
{
  "id": "20261216-example-b-v1",
  "kind": "design",
  "question": "Does the approved B comparison isolate access to the proposal?",
  "inputs": [{"commit": "<40 lowercase hex digits>", "path": "docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md"}]
}
~~~

Kinds are `design`, `stage`, `result`, `core-change`, `frozen-change` and `protected-read`.
For a result attach the released aggregate report and the approved analysis. Include prior and proposed versions
for changes. For a launch or read, specify the exact operation, identity, checks, budget and remaining allowance.
A completed operation is never authorized a second time by reusing its card. Close completed or superseded cases with
`python3 -B tools/science_roles.py close <id>` after recording the outcome. Carry the immutable receipts and hashes into the public record only after
the normal disclosure check. If a necessary input is missing, keep the case blocked and issue a new version.

On the original Mac checkout, run `python3 -B tools/science_roles.py status` on takeover and every
30 minutes. Use `python3 -B tools/science_roles.py start` for missing roles. The launcher checks session
identity and starts only missing roles. Inspect `.work-edits/paperbc-science/` for the separate status and
case files. Run `python3 -B tools/science_roles.py check <id> --kind <kind>` before recording an acceptance. Match the
decision kind, versions, assessed support and bounds to the intended action. The local check verifies the
receipt chain. The signed launch, protected-read and evidence checks remain separate. A startup check
can never authorize an experiment. If a check fails, keep the affected action blocked and inspect the reason.
