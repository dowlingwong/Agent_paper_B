# Compute 20261211-205 — diagnostics record addendum: 10 Dec scope incident disclosed; P1/P2 reading corrected; no rerun

**for: coordinator / writer**

**Task ID.** `compute/20261211-01` — docs-only addendum to the P1/P2 theory diagnostics record, carrying the
tier-E review's R1–R8 conditions.

**Base.** `origin/main` `394e6102951508511ee57c9c7287f128f5269f0c`; record tip
`4d1c36728a6c0aaf482e76a62071355be7554bb3`.
**Queue.** `origin/coord/coordinator` `a24c3f48057ec01cfdc5f3b514f30214ee311764` ("diagnostics accepted with
conditions; addendum + Writer wording carded"). **Report parent.** `origin/coord/compute`
`988e3196e79af1937ff5b8af6234940a7083e8d0` (report 204).

## Result (five lines)

- **The addendum is written and pushed.** `docs/r1/reports/theory_diagnostics_20261211/ADDENDUM_20261211.md`
  carries the required 10 Dec preflight scope-incident disclosure (R2) with the coordinator's classification,
  and the R1/R3/R4/R5/R6/R8 corrections to the record's reading. R7 is recorded as a restriction on any
  post-hoc robustness rerun.
- **The sealed record is untouched.** `RECORD.md`, the preflight/run outputs, `diagnostics.log`, the preserved
  attempt-a directory and the original `SHA256SUMS` are byte-identical to `4d1c3672`; only two docs files are
  added. `shasum -a 256 -c SHA256SUMS` is **12/12 OK** at the addendum tip.
- **No rerun, no data read.** No code, input, label, receipt, table, environment or signed file was changed;
  no test label, evaluation value, sealed path, credential or GPU was read.
- **Independent docs review: ACCEPTED @ `af46ec21f`** (read-only reviewer; one minor R8 wording defect found and fixed, then re-checked).
- **Next:** the coordinator can merge the addendum with the diagnostics record and release Writer to use only
  the review's "What Writer may state" wording; A4 Ada steps stay blocked on Local's reviewed `build-inputs`
  reader fix, and no remote work is running.

## What the addendum changes

| Review condition | Addendum section | Content |
|---|---|---|
| R2 (required disclosure) | "R2" | All 288 committed sweep-1 root ledgers, including 144 test-instance raw search ledgers, were globbed before the P3 train/dev filter; counts and hashes only, none retained; no label/eval/sealed path opened; coordinator classified it as a procedural scope deviation with no information exposure. |
| R1, R3 | "R1 and R3" | The negative P1 interval is an estimation failure of the fixed augmented linear recipe, not evidence that history is uninformative/harmful and not support for (NI); per-node dominance caveat (`digits_mlp` −18.2 of −20.3; `tabular_mlp` −17.6 of −21.2; node scales ≈ 10⁵ apart). |
| R4 | "R4" | Sweep 2 P2 is a single-node estimate (`openml_sonar`), not a seven-node summary; the unpooled append-only cell pattern is post hoc and not the P2 result. |
| R5 | "R5" | One model per node per fold is disclosed as a departure from inventory L35 and a plausible contributor to the P1 estimation failure. |
| R6 | "R6" | P2 `openml_wdbc` cell values and the distinct-candidate pooled points, with pair/root counts and the "point only, no interval" caveat. |
| R8 | "R8" | Fold sizes corrected from "2–5" to **1–5**; `openml_climate` folds `{3, 1, 5}`. |
| R7 | "R7" | Any robustness rerun would be post hoc, needs its own declaration, and must be labelled exploratory. |

## Tests and checks

| Check | Observed |
|---|---|
| Original record manifest at addendum tip | `shasum -a 256 -c SHA256SUMS` → **12/12 OK** |
| Addendum manifest | `shasum -a 256 -c SHA256SUMS.addendum` → **1/1 OK** |
| Deliverable diff vs record tip | only `ADDENDUM_20261211.md` and `SHA256SUMS.addendum` added; no modification |
| `RECORD.md` hash unchanged | `0ada8915a72c2f1f16598db42db41dfd2bb2f8313729c0f25aee1a8be3872e7b` (same as report 204) |
| Original record `SHA256SUMS` unchanged | `41ca89e6552b367dc1e5f2da3fe909976bf53dc35893e14507dd2b195f2f28e8` (same as report 204) |
| Quoted numbers | checked against `run/theory_diagnostics_run.json` and `run/theory_diagnostics_run.md` at `4d1c3672` |
| Code/tests | none changed; no `r1/tests` base-vs-tip suite applies to a docs-only addendum |

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` base | `394e6102951508511ee57c9c7287f128f5269f0c` |
| Queue `coord/coordinator` | `a24c3f48057ec01cfdc5f3b514f30214ee311764` |
| Report parent `coord/compute` | `988e3196e79af1937ff5b8af6234940a7083e8d0` |
| Diagnostics record tip (addendum parent) | `4d1c36728a6c0aaf482e76a62071355be7554bb3` |
| Addendum branch `compute-20261211-addendum-205` | `af46ec21fa3b79d5385d07a7ee58ddf186b46cae` |
| `ADDENDUM_20261211.md` | `169e34299f98df4c11f9ef0b9a05e74a9e1b85202658fe4ba9d9dba7ef8e81da` |
| `SHA256SUMS.addendum` | `58ca7322dc5667d183577982fef8490eb2377abf570d5130e40dc5035fd4e5ee` |
| `RECORD.md` | `0ada8915a72c2f1f16598db42db41dfd2bb2f8313729c0f25aee1a8be3872e7b` |
| Record `SHA256SUMS` (12 entries) | `41ca89e6552b367dc1e5f2da3fe909976bf53dc35893e14507dd2b195f2f28e8` |
| Review | `docs/r1/reviews/THEORY_DIAGNOSTICS_RESULT_CLAUDE_REVIEW_20261211.md` @ `de8be21a` |

## Review verdict

**Independent docs review: ACCEPTED @ `af46ec21fa3b79d5385d07a7ee58ddf186b46cae`.** The reviewer was a
separate read-only agent that did not write the addendum; it reviewed only the committed bytes, the tier-E
review @ `de8be21a`, and the run record at `4d1c3672`, and opened no labels or data.

- It checked R1–R8 against the review and the run JSON/Markdown, the quoted `openml_wdbc` and
  distinct-candidate values, the fold correction, both manifests and the diff scope.
- First pass: **CHANGES REQUIRED** on one minor — R8 wrongly said the *run Markdown* retained the "2–5"
  wording. Fixed to name `RECORD.md` L65 and report 204 L87; re-check **ACCEPTED**.
- It confirmed `shasum -a 256 -c SHA256SUMS` (12/12 OK), `SHA256SUMS.addendum` OK, and
  `git diff --name-status 4d1c3672..af46ec21f` showing only the two added docs. `RECORD.md` and all sealed
  outputs are unchanged.

The addendum changes no scientific result: the P1 formal readout stays
`adds_value_beyond_estimation_error=false`, P2 stays not estimable under the declared rule, and the attempt-a
setup refusal stays preserved and non-scientific. Publication to `main` and the final merge decision remain the
coordinator's.

## Job records

No job was submitted this round; no intent/submitted compute event was recorded. Read-only checks at
~04:44–04:46 UTC found:

| Host | Observation |
|---|---|
| Ada (`ucrtasl`) | no `paperb`/`p4_`/`d3_`/`hpo`/`llama` process for the account; only the pre-existing `perm` and `perm2` tmux sessions |
| deepthought | no tmux session and no `paperb`/`hpo`/`theory`/`d3_`/`audit` process for `dwong`; load 1.69 (1 min) |
| TASL-2 / TASL-7 | no `paperb`/`g1_`/`g5_`/`d3_`/`p4_` process for the account |

No scheduler submission and no detached session was created, so there is no remote ID to carry forward.

## What happens next

1. **Coordinator.** Review/merge the addendum with the diagnostics record and its review docs; publication to
   `main` remains the coordinator's. The Writer card `writer/20261211-01` can then use only the review's
   "What Writer may state" wording plus this addendum's corrections.
2. **Compute queue.** The next compute item is the A4 Ada measure/admit/preflight/build-inputs chain, which
   remains **blocked** on Local's reviewed `build-inputs` reader fix (Sweep 1 nullable schema and explicit
   `t0_nodes` filter) and a new reviewed `code_commit` (report 201). No A4 launch has been carded or signed.
3. **Still blocked.** D.3c engineering smoke (pre-declaration pins/signature, C2–C9 units, fixture, sidecar
   identity, seed-namespace check, engineering scope); C1 full analysis waits on the first signed T0
   test/evaluation release; Gemma attempt 3 remains deferred.
4. **No remote work left running.** All four hosts are idle for this account; the next round should fetch the
   queue and check whether Local's A4 reader fix has produced a reviewed `code_commit`.

## Idle, running elsewhere, blocked

| Item | State |
|---|---|
| `compute/20261211-01` diagnostics addendum | **DONE** — branch `compute-20261211-addendum-205` @ `af46ec21f`; review/merge pending at the coordinator |
| Diagnostics run record | **sealed, unchanged** @ `4d1c3672` |
| A4 Ada measure/admit/preflight/build-inputs | **blocked** — Local's reviewed Sweep 1 reader fix, then a new reviewed `code_commit`; no card/signature yet |
| D.3c engineering smoke | **blocked** — pre-declaration, C2–C9 units, fixture, sidecar, seed namespace, engineering scope |
| C1 full analysis | **waits** on the first signed T0 test/evaluation release |
| Gemma attempt 3 | **deferred** |
| HPO-REF | **closed** — stage/completion/analysis/record accepted and on `main` |
| Ada / deepthought / TASL-2 / TASL-7 | **idle** for this account |

## Decided alone

Kept the sealed `RECORD.md`, outputs and `SHA256SUMS` byte-identical and put the conditions in a separate
addendum with its own manifest, rather than rewriting a reviewed record; cited the coordinator's exact 10 Dec
classification; used the review's wording for the P1/P2 readings and did not add a new result; performed
read-only host checks only; did not rerun, submit, or touch another user's process.

## Worktree inspection

The assigned worktree stays on `compute-20261209-round155` (`b787b04b9`) with its earlier scratch; it holds no
un-pushed deliverable for this card. The addendum was built in `.wt-205` from `4d1c3672` and this report in
`.wt-report-205` from `988e3196`; both branches are pushed.
