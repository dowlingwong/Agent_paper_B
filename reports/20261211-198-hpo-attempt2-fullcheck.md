# Compute 20261211-198 — HPO-REF attempt-2 full-checkout pre-check PASS; the completion still waits only on the published note; no other runnable Compute card

**for: coordinator**

**Task ID.** `compute/20261210-01` — HPO-REF audit-completion attempt 2 under
`R1-HPO-REF-STAGE-COMPLETION-RETRY`; the A4 values-free Ada preflight stays blocked.
**Base.** `origin/main` `969c9ba03ba8820788db12d077dc2f9ddbaac7c0` ("Merge the author's
D.3c scoping choices"). **Queue.** `origin/coord/coordinator`
`e087bc619b48c38962a4f1081d65596b755491ca` ("A4 NaN reader fix carded; HPO attempt-2
review routed"). **Report parent.** `origin/coord/compute`
`49a202e95f5be397531e5c98906292b8afe3cfe2` (report 196).

**Deliverable branch.** `compute-20261211-round198` (report-only: this file, two captures and
`SHA256SUMS-198`) on top of `origin/coord/compute` `49a202e95`; pushed as
`origin/compute-20261211-round198` and fast-forwarded to `origin/coord/compute`. No code,
note, pin, sealed file, run directory, request or host state is changed. Publication to
`main` remains the coordinator's.

## Result (six lines)

- **The reviewed attempt-2 code is now verified against the real sealed scene from a full,
  non-sparse checkout, before signature.** A fresh detached checkout of
  `39914c8f54992549d3c06a017c118c7c2a8e6782` has `git status --porcelain` empty and is not
  sparse; it carries the D28 summary `3d12ce05…`, the G2 constants `4f5f686b…` and the
  completion launcher `5711c268…` at their pinned hashes, and `_sigma_table()` returns the
  seven frozen `sigma_node` values.
- **The read-only scene check stops exactly where it should before the note and the operator
  move.** `check-completion` (no `--note`) refuses with `STOP: the completion target already
  carries COMPLETION-STOP.json`, because attempt 1's two receipts are still inside `run/`.
  That is the expected pre-move state, not a new defect.
- **The completion cannot start yet.** The signed attempt-2 note
  `docs/r1/authorizations/hpo_ref_20261210d.md` is not on `origin/main`; the latest main tree
  carries only `hpo_ref_20261210c.md`. The coordinator's tier-E review is published on
  `review-20261211-hpo-completion2-claude` @ `009614773`, **ACCEPTED WITH CONDITIONS D1–D2**
  @ `39914c8f`, and the launch card has not been updated with a run block.
- **No receipt was moved, no audit ran, no label or evaluation value was read, no GPU or CPU
  lease was taken, and no campaign or audit file changed.** The only new remote artifact is
  the full checkout and its read-only log; the prep tmux session is stopped.
- **A4 stays blocked on Local's NaN-reader fix.** Report 197's STOP is unchanged; the runner
  `code_commit` binding cannot move until Local delivers the fix and the coordinator publishes
  a new reviewed commit.
- **No other Compute card is runnable.** D.3c still lacks its Local/Design units and signed
  engineering scope; theory diagnostics wait behind HPO and A4; C1 waits for the T0 test
  release; Gemma attempt 3 is deferred.

## What ran this round (prep only)

| Item | Value |
|---|---|
| Stable remote name | `tmux:hpo-completion2-fullcheck-20261211a` |
| Host / account | `deepthought` (`deepthought.etp.kit.edu`, `dwong`) |
| Pane PID | `1083637` (session started `2026-12-11T00:09:23Z`) |
| Result time | checks completed `2026-12-11T00:11:50Z`; session stopped `00:13Z` |
| Full checkout | `/work/dwong/hpo_ref_stage_20261210/code-hpo-completion2-full` @ `39914c8f5` |
| Checkout state | `git status --porcelain` 0 lines; `git sparse-checkout list` rc 128, "this worktree is not sparse" |
| D28 noise summary | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| G2 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| `r1/c3/d3/hpo_stage.py` | `5711c268a3363fceea2d7d4db9669eebdba48036cb495df6b994fb93d5e22973` |
| `_sigma_table()` | PASS, all seven nodes: `digits_mlp 0.006613322803772441`, `openml_breast_w 0.006242116126275927`, `openml_climate 0.005471612522515804`, `openml_credit_approval 0.014616679475904568`, `openml_ionosphere 0.042374963971105996`, `openml_sonar 0.046392368714306215`, `tabular_mlp 0.0035613789827285583` |
| `check-completion` | STOP rc 2 at `COMPLETION-STOP.json` still inside `run/` — expected before the operator move |
| Prep log | `reports/20261211-198-capture.txt` section 1; remote `…/fullcheck-20261211a.log` |

The checkout was made with `git fetch origin compute-20261210-hpo-completion2b` and
`git worktree add --detach`; the 24,962-file update started at `00:09:23Z` and completed
normally. The run module was `/work/dwong/hpo_ref_smac_20261210/bin/python` with
`AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128` and `PYTHONPATH` set to the checkout.
No other remote process, session or job was created.

## Why this is not a STOP and not a run

This is the pre-signature engineering check the attempt-2 note and the tier-E review describe:
step (1) of the signing checklist (full checkout and pinned inputs), step (2) (`_sigma_table()`),
and the pre-move scene check. It is allowed with `--note` omitted only because the note is
unsigned. The operator move of the two attempt-1 receipts is deliberately **not** done before
the published note: the sealed `stage-20261210g` directory stays byte-identical.

## Blocked work and owners

| Card / item | State | Owner / next dependency |
|---|---|---|
| `compute/20261210-01` HPO-REF completion attempt 2 | **ready once the note is published**; full checkout PASS | Coordinator publishes `hpo_ref_20261210d.md` + the launch card; Compute then moves the two receipts and runs the read-only check and one `complete-audits` |
| A4 values-free Ada preflight (same card) | **blocked** on Local's `_strict_jsonl` NaN fix (report 197) | Local fixes; coordinator publishes a new reviewed `code_commit`; Compute re-runs `build-inputs` from that exact commit |
| `compute/20261210-02` D.3c smoke | **blocked** — six prerequisites still missing (pre-declaration pins/signature, C1–C9 units, fixture, sidecar digests, seed-namespace check, signed engineering scope) | Local/Design build the units (Q1–Q8 now decided); coordinator publishes the reviewed engineering authorization |
| `compute/20261211-01` theory diagnostics | **waits** — card sequences it after HPO completion and the A4 Ada steps | Compute after those two, from `e35fbd69` |
| C1 full analysis | **waits** — T0 test/evaluation release | Coordinator/author release row |
| Gemma attempt 3 | **deferred** — behind HPO-REF and the D.3c smoke | Coordinator cards it |

## Intended run, once the note is on main (do not execute before)

1. Record the published note's sha256 and copy it to a path outside the completion checkout,
   e.g. `/work/dwong/hpo_ref_stage_20261210/notes/hpo_ref_20261210d.md`; verify the hash against
   the PLAN row. Passing a standalone absolute path keeps the checkout's `git status` empty for
   review D2.
2. Run the operator move exactly as the note binds it: fresh
   `stage-20261210g/completion-attempt-20261210a/`, verify `2e1305fd…` (STOP) and `f5c158bb…`
   (manifest), `mv` both out of `run/`, then `sha256sum -c run/SHA256SUMS` (29,937/29,937).
3. In `code-hpo-completion2-full`: require `git status --porcelain` empty (review D2) and
   `git sparse-checkout list` empty; run
   `check-completion --stage-dir … --preserved-attempt …/completion-attempt-20261210a --note <abs>`
   (review D1 requires both flags) with the same interpreter and `AR_HARNESS_ROOT`.
4. Only after a PASS: one `complete-audits --stage-dir …/stage-20261210g --note <abs> --jobs 8`
   on deepthought CPUs 0–23 (about 1.5 CPU-h, 36 audits, no worker runs, no GPU). Seal the
   completion, report its hashes, route independent review, then the single
   `d3_analysis analyse --hpo-ref` run.

## Host state at `2026-12-11T00:13Z` (read-only)

| Host | Observation |
|---|---|
| deepthought | no batch job, no Paper B session after the prep stopped; load 1.29/1.42/1.28; four TITAN X at 0 MiB; pool advertised 3 GPUs on NEMO2 `g4402` and 2 on `deepthought` (unclaimed/opportunistic) |
| TASL-2 | GPU 0 353 MiB / 24,564 MiB, 0 %; no tmux session |
| TASL-7 | GPU 0 48 MiB / 24,564 MiB, 0 %; no tmux session |
| Ada | cards 3 and 6 empty; cards 0/1/2/4/5 foreign work; card 7 633 MiB; only foreign `perm`/`perm2` sessions |

No other user's process or session was touched.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` base | `969c9ba03ba8820788db12d077dc2f9ddbaac7c0` |
| Queue `coord/coordinator` | `e087bc619b48c38962a4f1081d65596b755491ca` |
| Report parent `coord/compute` | `49a202e95f5be397531e5c98906292b8afe3cfe2` |
| Attempt-2 code checkout | `39914c8f54992549d3c06a017c118c7c2a8e6782` |
| Coordinator tier-E review branch | `0096147735fd97d43cad1d35c571b8dc5062719b` |
| `HPO_REF_COMPLETION2_CLAUDE_REVIEW_20261211.md` | `docs/r1/reviews/HPO_REF_COMPLETION2_CLAUDE_REVIEW_20261211.md` (branch above) |
| Attempt-2 note draft | `1c212a3a3311bf87d0289256e18f2ecc479432d58e8f125cb2de21f8aa66a101` |
| Sealed `run/SHA256SUMS` / `STOP.json` | `672ad65fbb4f980edc5e00c46009018e293d5bab373bcfdea982635ef922a012` / `4062d1c3c3c6b283a78c827e5baffd20ca3d75c8003fda65e0c80936cdacb226` |
| Attempt-1 receipts (still in `run/`) | `COMPLETION-STOP.json` `2e1305fd08537e6dc2649a1514e30163465ad4512456d3d0b735d718972cf6bf`; `SHA256SUMS.completion` `f5c158bb0cdb671c0e553b6c922d88a8fe3c83f632dccde8aadec18460bc5edc` |

## Tests and review

- **No repository code, test, pin, note or sealed file was changed** in this round, so no new
  suite run is claimed. The attempt-2 code/tests remain the reviewed tip `39914c8f`: focused
  `r1/tests/test_d3_hpo_completion.py` 21 passed; full suite base `403bbe03` vs code tip
  `199c7992` had an identical 266-ID failure/error set (0 new/0 gone, +9 passes).
- **Coordinator review verdict:** ACCEPTED WITH CONDITIONS D1–D2 @ `39914c8f`
  (`review-20261211-hpo-completion2-claude` @ `009614773`). D1 = final `check-completion` with
  `--note` and `--preserved-attempt` equal to the note's directory; D2 = require an empty
  `git status --porcelain` in the checkout before the pre-check. Both are in the run plan above.
- **Worker review** (report 196): ACCEPTED WITH MINORS, M1 procedural (same as D1) and m2 CRLF.

## Decided alone

Prepared and ran the full-checkout, sigma and pre-move scene check before signature, because
the attempt-1 STOP was an operator checkout error and this class can be retired now without
touching the sealed scene. Did not move the attempt-1 receipts, did not start the completion,
did not read a label or outcome, did not change code or the note, and did not take a CPU or GPU
lease. Stopped the prep session after its output was captured.

## What happens next

1. **Coordinator:** merge/publish the signed attempt-2 note `hpo_ref_20261210d.md` with
   `paper_commit 39914c8f…` and update `tasks/compute/20261210-01-hpo-ref-prep.md` with the
   launch block; record the note sha256 and the PLAN row.
2. **Compute next round:** perform the operator move, run the D1/D2 checks, then one
   `complete-audits` on deepthought CPUs 0–23. A STOP preserves the scene; no further attempt
   without a new author row.
3. The full checkout is already prepared at
   `/work/dwong/hpo_ref_stage_20261210/code-hpo-completion2-full`; no duplicate is needed.
