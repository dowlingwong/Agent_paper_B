# Compute 20261211-204 — P1/P2 theory diagnostics run: attempt a was a shallow-checkout setup refusal; attempt b completed, but the diagnostic answers "no improvement" on both sweeps

**for: coordinator**

**Task ID.** `compute/20261211-01` — run the P1/P2 theory diagnostics (train/dev only), after the HPO completion
and A4 Ada steps.

**Base.** `origin/main` `394e6102951508511ee57c9c7287f128f5269f0c` (read at run time).
**Queue.** `origin/coord/coordinator` `5f234c2386e9fc89765dcb0b61e934a0540ac6b4` ("HPO record on main;
Local priority reminder"), read after the run. **Report parent.** `origin/coord/compute`
`0ac6e31c9d130cb154f96a93757aef462f7f9c97` (report 203).

**Handoff.** `local-20261210-04-theory-diagnostics` @
`e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c`; independent review of the handoff
`review-20261210-04-theory-diagnostics-handoff` @ `090af7aa4409f23825124cf3e7fbbc8f8e216d57` (ACCEPTED).

**Deliverable branch.** `compute-20261211-round204` @
`4d1c36728a6c0aaf482e76a62071355be7554bb3` (from `origin/main`; adds only
`docs/r1/reports/theory_diagnostics_20261211/`).

## Result (six lines)

- **Attempt a was a setup refusal, not a result.** The pre-staged code checkout was a **shallow clone** of
  `e35fbd69…`, so the release guard could not find the cited release-code commits. The preflight passed
  (144/144 train/dev roots per sweep, 0 label reads) and the label-free output is byte-identical to attempt b,
  but the run stopped in 4 s at the first receipted label read with
  `R1-S2-LABELS-TRAINDEV-RELEASE's release-code commit is not a published ancestor with r1/c3/release.py`.
  No diagnostic was computed; the attempt is preserved under `attempt-a-setup-refusal/`.
- **Attempt b completed after a checkout repair.** `git fetch --unshallow origin` plus a full
  `refs/heads/*` fetch made `origin/main` and the release commits available; the guard passed. The fresh
  preflight PASSED (**144/144** readable train/dev roots per sweep, `raw_ledger`, **0 label reads**) and the
  single run finished `complete`, RC 0, in 58 s.
- **Scope stayed train/dev only.** 869 Sweep 1 and 1,272 Sweep 2 released train/dev labels joined one-to-one;
  no test label, evaluation value, sealed path, credential or GPU was read. `openml_wdbc` is reported only as
  a descriptive sensitivity row.
- **P1 answers "no improvement" on both sweeps.** Primary 3-fold OOF improvement: Sweep 1 **−20.2975**
  (95 % [−49.8765, −3.7852]); Sweep 2 **−21.1940** (95 % [−51.0014, −1.5355]). Negative means the augmented
  history model has the larger loss. The module's `adds_value_beyond_estimation_error` is **false** for both
  sweeps and all three variants; these are descriptive, unadjusted diagnostics with no confirmatory verdict.
- **P2 is mostly not estimable.** Sweep 1's pooled P2 is `unavailable` (`no_supported_nodes`); Sweep 2 pools
  only `openml_sonar`: within-spell r **−0.0067** [−0.5119, 0.5629], boundary r **0.3355**
  [−0.3793, 0.7476], within − boundary **−0.3422** [−1.0140, 0.7263], undefined 275/10,000 (2.75 %).
- **No code or input changed.** Focused server suite **28 passed** at `e35fbd69…`; the checkout stayed clean;
  the deliverable is docs/data only. **The independent review is not yet done**; the card assigns it to the
  coordinator, and the outputs stay firewalled from A4.

## Job records

| Attempt | Stable remote name / host | Started / ended (UTC) | Result |
|---|---|---|---|
| a | `tmux:theory-diagnostics-20261211a`, `deepthought` (`dwong`), pane `%0`, PID `1210528` | `03:04:11` / `03:04:21` | preflight PASS; run **setup refusal** (shallow checkout), RC 2; no diagnostic |
| b | `tmux:theory-diagnostics-20261211b`, `deepthought` (`dwong`), pane `%1`, PID `1213385` | `03:07:04` / `03:08:07` | preflight PASS; run **complete**, RC 0; the recorded result |

Scripts and outputs are on deepthought under `/work/dwong/theory_diagnostics_20261210/`:
`run_theory-diagnostics-20261211a.sh` with `theory-diagnostics-20261211a/`, and
`run_theory-diagnostics-20261211b.sh` with `theory-diagnostics-20261211b/`. Both intents and submissions are in
the Compute journal with the same task/host/kind/key; the `remote_id` carries the pane PID and output paths.
The stable names appear in the session names and output directories. No tmux session remains; no `dwong`
compute Condor job was submitted. The host load was 1.28 at start and 1.87 at end (1 min average).

## Why attempt a was refused and what was repaired

| Check | Observation |
|---|---|
| Pre-staged checkout | `e35fbd69…`, `git status --porcelain` empty, but `git rev-parse --is-shallow-repository` = **true** |
| Missing object | `git cat-file -t a9d8ff5e6964ae25730b266d854927d85dc99c94` → `fatal: could not get object info` |
| Release guard | `ReleaseStop: R1-S2-LABELS-TRAINDEV-RELEASE's release-code commit is not a published ancestor with r1/c3/release.py`; Sweep 2: `STOP: committed PLAN or regular gate code unavailable` |
| Repair | `git fetch --unshallow origin`; `git fetch origin '+refs/heads/*:refs/remotes/origin/*'`; `git merge-base --is-ancestor a9d8ff5e… origin/main` passed |
| State after repair | still `e35fbd69…`, clean; `SHALLOW false`; `origin/main` = `394e6102…` |

This was an infrastructure/setup defect in the pre-staged checkout, not a change to the diagnostic, its inputs
or its code. Attempt a's outputs are kept in full; attempt a's preflight has the **same SHA-256** as attempt
b's, which is the label-free reproducibility check.

## Coverage and cluster counts

| Item | Sweep 1 | Sweep 2 |
|---|---:|---:|
| Released train/dev label rows | 869 (593 train / 276 dev) | 1,272 (850 train / 422 dev) |
| Receipt rows / joined audit rows | 869 / 869 | 1,272 / 1,272 |
| One-to-one join | yes | yes |
| Represented P3 instances | 72 | 72 |
| Sweep proposal-table train/dev rows | 2,526 | 2,529 |
| Table rows without a released label | 1,657 | 1,257 |
| Rows by memory mode (append-only / none) | 719 / 150 | 1,090 / 182 |
| P1 primary pool | 7 primary nodes, 63 instances | same |
| P1 fold cluster counts | 2–5 instances per fold, 9 per node | same |
| P2 boundary pairs / campaigns | 185 / 97 | 219 / 113 |

## P1 — primary 3-fold OOF and sensitivities

| Sweep / variant | Improvement | 95 % interval | Proposal loss | Augmented loss | Adds value |
|---|---:|---:|---:|---:|---|
| Sweep 1, primary 3-fold OOF | **−20.2975** | [−49.8765, −3.7852] | 8.6418 | 28.9393 | false |
| Sweep 1, train→dev | −3.2753 | [−7.0444, −0.9817] | 6.2081 | 9.4834 | false |
| Sweep 1, unseen-pair | −12.3801 | [−28.1029, −2.1985] | 28.2082 | 40.5883 | false |
| Sweep 2, primary 3-fold OOF | **−21.1940** | [−51.0014, −1.5355] | 1.7591 | 22.9531 | false |
| Sweep 2, train→dev | −4,797.24 | [−7,661.52, −65.2237] | 1.8688 | 4,799.11 | false |
| Sweep 2, unseen-pair | −4,653.39 | [−9,193.73, −109.481] | 2.9215 | 4,656.31 | false |

Per-node primary point estimates (9 roots per node) are in the record's `RECORD.md` and the run Markdown.
The very large Sweep 2 train→dev / unseen-pair values are dominated by `openml_climate` (−33,242.6 and
−31,945.4 at that node); the primary 3-fold OOF intervals are the declared reading. All intervals are
descriptive, unadjusted and not a confirmatory test.

## P2 — within-spell and boundary correlations

| Sweep | Pooled status | Included nodes | Within r | Boundary r | Within − boundary |
|---|---|---|---:|---:|---:|
| Sweep 1 | `unavailable` (`no_supported_nodes`) | none | — | — | — |
| Sweep 2 | `available` | `openml_sonar` only | −0.0067 [−0.5119, 0.5629] | 0.3355 [−0.3793, 0.7476] | −0.3422 [−1.0140, 0.7263] |

Sweep 2's intervals are conditional on estimability; undefined replicate fraction 2.75 % (275/10,000). Sweep 1
cannot be pooled because no node has both memory modes estimable under the declared rule; its per-node cells
are in the run Markdown. P2 is unavailable in any table-only fallback by design.

## Tests and checks

| Check | Observed |
|---|---|
| Focused suite at `e35fbd69…`, run venv | `python3 -m pytest -q r1/tests/test_c3_theory_diagnostics.py` → **28 passed in 6.28 s** |
| Preflight | `status=available`; 144/144 readable train/dev roots per sweep; `chronology=raw_ledger`; 0 label reads |
| Run | `status=complete`, RC 0; `test_label_or_evaluation_value_read=false` |
| Attempt a vs b preflight | JSON `712cdaf5…` and Markdown `62484f70…` identical (label-free reproducibility) |
| Checkout after run and suite | `git status --porcelain` empty; `HEAD e35fbd69…` |
| Clean record checkout | `shasum -a 256 -c SHA256SUMS` → **12/12 OK**; `SHA256SUMS` = `41ca89e6…` |
| Diff vs `origin/main` | adds only `docs/r1/reports/theory_diagnostics_20261211/` (`ONLY_RECORD_DIR`) |

No `r1/tests` base-vs-tip suite comparison applies: this deliverable changes no code or test file. The
handoff's accepted matched suite was 335 IDs on both sides with 0 new; the focused server suite and the
record's own manifest are the checks for this unit.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| `origin/main` base | `394e6102951508511ee57c9c7287f128f5269f0c` |
| Queue `coord/coordinator` | `5f234c2386e9fc89765dcb0b61e934a0540ac6b4` |
| Report parent `coord/compute` | `0ac6e31c9d130cb154f96a93757aef462f7f9c97` |
| Handoff tip | `e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c` |
| Deliverable branch | `4d1c36728a6c0aaf482e76a62071355be7554bb3` |
| `r1/c3/theory_diagnostics.py` | `3ca473f3549387abc176520acbda90864febfc679083a7370a0bdccd206cd601` |
| Preflight JSON / Markdown | `712cdaf54f01c3f86a27aebd58653f1368a5ce8ea8638681986c154120789e33` / `62484f70d71ae1fe6434ae975a993a91297c942047be6d037d812952dcf3fe4d` |
| Run JSON / Markdown | `a8a756c324def0b1436068b70c4e6f9bd72fdda327970e84701c68a69950fdbd` / `e67b1c3ef148da73bc1af0fd14760a9fdaf94eb027390d02cc2af8eb3e22e799` |
| `RECORD.md` | `0ada8915a72c2f1f16598db42db41dfd2bb2f8313729c0f25aee1a8be3872e7b` |
| Record `SHA256SUMS` (12 entries, 12/12 OK) | `41ca89e6552b367dc1e5f2da3fe909976bf53dc35893e14507dd2b195f2f28e8` |
| Attempt a run JSON / Markdown | `f35ffbd52abf184759a590ddbbbe59aa6ab730830da6ccc5d4ce8d26d22f6a99` / `6f560619332f8a877e88e86d74419a9600d12526dc23c862d69ee4d2148d1efb` |

## Review verdict

**No independent review is claimed for this run.** The card assigns the review to the coordinator ("the
coordinator routes an independent review before Writer uses them"). The record and both output files are
pushed for that review; the values must not be used in A4 material before the A4 freeze or a signed omission.
Compute makes no scientific verdict beyond the module's own descriptive reading rules.

## What happens next

1. **Coordinator.** Route the independent review of `compute-20261211-round204` @ `4d1c3672` and the two
   output files. Publication to `main` remains the coordinator's. After acceptance, the descriptive values can
   go to the Writer's appendix diagnostic list, with the firewalls and denominators in `RECORD.md`.
2. **Compute queue.** The next item is the A4 Ada preflight, which is **blocked** on Local's reviewed
   `build-inputs` reader fix: Sweep 1 needs the nullable/`NaN` schema and the explicit `t0_nodes` filter
   (`openml_wdbc` 653 rows out of scope), then a new reviewed `code_commit` (report 201). `compute/20261211-01`
   was below the A4 steps, but those cannot run while the reader is blocked, so this independent card ran now.
3. **Still blocked.** D.3c smoke: pre-declaration pins/signature, C2–C9 units, fixture, sidecar identity,
   seed-namespace check and reviewed engineering scope are missing (report 166; Local delivered only the C1
   controller hook on 11 Dec). C1 full analysis waits on the first signed T0 test/evaluation release. Gemma
   attempt 3 remains deferred behind HPO-REF prep and the D.3c smoke.
4. **No remote work left running.** Both theory-diagnostics sessions are closed; no `dwong` compute Condor job
   and no tmux server remain on deepthought. The next round should fetch the queue and check whether Local's
   A4 reader fix has produced a reviewed `code_commit`.

## Idle, running elsewhere, blocked

| Item | State |
|---|---|
| `compute/20261211-01` theory diagnostics | **DONE** — run complete, record `4d1c3672`; review pending at the coordinator |
| Attempt a | **setup refusal** — shallow checkout, preserved, not a result |
| A4 Ada preflight / measure / admit / dry-run | **blocked** — Local's reviewed Sweep 1 NaN + `t0_nodes` reader fix, then a new reviewed `code_commit` |
| D.3c engineering smoke | **blocked** — pre-declaration, C2–C9 units, fixture, sidecar, seed namespace, engineering scope |
| C1 full analysis | **waits** on the first signed T0 test/evaluation release |
| Gemma attempt 3 | **deferred** |
| HPO-REF | **closed** — stage/completion/analysis/record accepted |
| deepthought | idle after the run; no tmux session, no `dwong` compute Condor job |
| Ada / TASL-2 / TASL-7 | not used this round; idle |

## Decided alone

Resumed the pre-staged clean checkout rather than recloning; treated the shallow clone as a setup refusal and
repaired it with `git fetch --unshallow` plus a full refs fetch, preserving attempt a and rerunning under a new
stable name and fresh output directories; chose `taskset -c 24-39` and one BLAS thread per process to keep at
least 10 of deepthought's 40 CPUs free; selected the record layout and force-added the two `diagnostics.log`
files because `.gitignore` ignores `*.log`; did not change the diagnostic code, inputs, receipts, tables or
any signed file; did not read a test/evaluation value or touch another user's process.

## Worktree inspection

The assigned worktree stays on `compute-20261209-round155` (`b787b04b9`) with its earlier scratch; it holds no
un-pushed deliverable for this card. This task was built in `/tmp/pb-compute-204` (deliverable branch) and
`/tmp/pb-report-204` (this report), both from the stated bases; the deliverable branch is pushed.
