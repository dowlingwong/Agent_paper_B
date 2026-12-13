# Worker review — `compute/20261213-12` batch integration (delta2 re-review)

**Reviewer:** fresh independent worker (`batch12-delta2-reviewer`), not the author.
**Delta under review:** `0666adb91669e9eca6e379f2bc02b942d4c7f679..9e913126c41dc073187e9c3e3398e4c9583e5b0f`
(branch `compute-20261213-12-batch-integration`, tip
`9e913126c41dc073187e9c3e3398e4c9583e5b0f`), based on `origin/main`
`28fdef104daaacc4d9dbd919e8ead3bf230672d2`.
**Review branch:** `review-20261213-12-batch-integration-delta2`, created from the
reviewed tip in a separate clean checkout. It adds only this file and
`REVIEW-WORKER-delta2-probes.py` (no force-push, no deliverable edit).
**Prior review:** `origin/review-20261213-12-batch-integration`
`docs/r1/reports/batch_integration_20261213/REVIEW-WORKER.md`
(commit `f51aae9c0`), which required B6-B8 in `7224e1b7c..0666adb91`.
**Verdict:** **ACCEPTED WITH MINORS**

The delta genuinely closes B6, B7 and B8. The three required checks pass, the
prior reviewer's D4b/D8/D11 probes now behave as required, and I found no new
blocking defect. D4c freezes, but that freeze is correct under the stated
lower-bound rule (reasoned below). I recorded one new non-blocking hardening
item (N14) and the prior residuals N1/N2/N9-N13 remain as previously reported.

## B6/B7/B8 disposition

| Item | Disposition | Code | Evidence |
|---|---|---|---|
| **B6** partial live sample could not reconcile a terminal charge | **Closed** | `r1/batch/charge.py:9-16,65-71`; `r1/batch/monitor.py:392-455` (lower-bound collect) and `848-863` (immediate post-submit sample); `r1/batch/receipts.py:77-100`; `r1/batch/ledger.py:319-328,612-622` (attempt stamp + clear on retry) | Prior D4b: `state "verified"`, `charge_ok true`, sample `0.001` vs terminal `0.002`, `frozen null`. Prior D4c: `frozen "charge mismatch ... terminal charge cpu_hours 0.0 is below the host-observed lower bound 0.001"` — see judgment below. New probes X1 (attempt scoping), X4 (short unit with a consistent terminal charge verifies with no running poll), X5 (no observation freezes, documented). |
| **B7** infrastructure failure without a driver sidecar froze before retry | **Closed** | `r1/batch/monitor.py:524-553`; `r1/batch/interop.py:384-464` (`adapter_stop_receipt`) | Prior D8: `state "submitted"`, `attempt 2`, `frozen null`. New probe X6: attempt-1 synthesized receipt passes `r1.c3.batch.validate_receipt`, `attempt` 1, `failure_cause infrastructure_node`, every `missingness` row `resolved`, owner matches intent 1 and differs from intent 2; batch closes with two hashes. New probe X3: an infrastructure stop with an unreconciled charge freezes ("unresolved charges; retry needs disposition") and does not submit attempt 2. |
| **B8** lost-ack retry could not close (attempt 1 had no Local receipt) | **Closed** | `r1/batch/monitor.py:317-369` | Prior D11: `attempt 2`, `attempt_receipts [1]`, `batch_closes ["1"]`, `state "verified"`, `frozen null`. New probe X2 repeats this under the default `require_independent_charge: true` and confirms `local_validator_ok true`, `owner_matches_intent true`, two receipt hashes where `hash[0] == sha(attempt-1 receipt)` and `hash[1] == sha(attempt-2 receipt)`. |

### D4c judgment (explicit)

The prior D4c probe's `partial_probe` returns `cpu_hours=0.001` whenever the unit
is `pending`/`running`, and its `advance(..., "done", 0)` leaves the synthetic
adapter's default terminal `charge` at `cpu_hours=0.0`. The delta's immediate
post-submit sample (`monitor.py:848-863`) therefore records a live lower bound of
`0.001`, and collect compares the terminal `0.0` against it. The monitor freezes:

```
charge mismatch on ...: terminal charge cpu_hours 0.0 is below the
host-observed lower bound 0.001
```

This is **correct** under the stated lower-bound rule, not a B6 failure. A
cumulative host counter cannot go down: a process that had already consumed
`0.001` CPU-hours when observed alive cannot finish with a terminal cumulative
charge of `0.0`. Accepting that pair would be exactly the under-validation the
prior review objected to. The probe is internally inconsistent (its live sample
and terminal charge describe different worlds); it now exercises the
contradiction branch, not the old "no sample at all" branch. I did not relax it.

The original D4c failure mode — a unit that finishes before the first `running`
poll — is addressed by the immediate post-submit sample. Probe X4 submits, never
observes a running poll, advances the unit to `done` with a consistent terminal
`cpu_hours=0.0015 >= sample 0.001`, and the unit verifies with `frozen null`.
Probe X5 shows the remaining documented case (no host observation at all) still
freezes ("no independent charge report ... accounting required"), which the
README now discloses and which is the conservative behavior.

## New findings

### N14 (non-blocking) — B7 synthesis is broader than "no driver sidecar"

`monitor.py:524-553` synthesizes the `infrastructure_stop` receipt whenever
`local_receipt_for_unit` raises for an infrastructure terminal, not only when the
driver wrote no sidecar. A *present but unprojectable* driver sidecar is therefore
silently replaced by the synthesized receipt, which says `children: []`, carries
zero resources, marks every child `resolved`, and records
`"the driver wrote no Local receipt"` even though one exists. The unit then
retries.

Probe X7: a failed/exit-1 `infrastructure_node` attempt whose driver sidecar is
present but malformed (no per-child job ids) produces `attempt 2`, `starts 2`,
`synthesized_children []`, `synthesized_missingness ["resolved","resolved"]`,
`synthesized_detail "adapter-verified infrastructure_node: the driver wrote no
Local receipt"`, `frozen null`, although the sidecar covered two children.

Why this is non-blocking: the sidecar is unusable, the adapter's terminal
evidence is the authority for an infrastructure stop, the synthesized receipt is
Local-validated, and no batch closes while the charge position is unreconciled.
The B7/B8 scenarios are unaffected. Hardening recommendation (not required for
this synthetic/sidecar integration): synthesize only when
`status.local_receipt` is `None`/not a dict, and freeze on a present-but-invalid
sidecar; or carry the sidecar's declared children/resources into the stop receipt
as evidence. If the team wants strict evidence preservation before real hosts,
do this before the first live stage.

No new **blocking** findings.

## Residual non-blocking conditions

- **N1 remote occupancy** — unchanged: visibility only; local post-spawn still
  uses the admission probe (`gpu.py:297-305`, `monitor.py` `_make_probes`).
  README discloses it. Needs a real post-spawn occupancy/PID check before a GPU
  stage.
- **N2 Local retry/halt decision point** — unchanged: Compute implements its own
  retry/streak; Local's `_retry_allowed`/`_halt_after_receipt` are not called and
  `snapshot["halts"]` stays empty (`interop.py:525-530`). Joint-card condition.
- **N9 status consistency** — still present. Prior probe D10 still closes a batch
  whose unit is `failed/scientific` while the hashed Local receipt says
  `status: complete` (`close_hashes 1`, `frozen null`). Enforce `complete` only
  for a done/exit-0 process and `infrastructure_stop` only with an
  infrastructure reason.
- **N10 CLI Local-manifest binding** — unchanged: the CLI parses
  `--local-manifest` but does not bind its `stage_digest`/root roster to the
  Compute manifest (`monitor.py:1096-1135`). Add an equality check.
- **N11 charge label swap** — **fixed** in this delta: `monitor.py:475-481` now
  calls `reconcile_charge(status.charge, reported)` with the comment naming the
  documented `(actual, reported)` order. No other production call site exists.
- **N12 module location** — unchanged: the CLI imports `r1.c3.batch`
  (`monitor.py:1122`), the L6 module-move item that remains Local's.
- **N13 cap derivation scope** — unchanged: `project_local_manifest` derives
  token/device caps only when `caps is None` (`interop.py:189-209`); a
  caller-supplied caps object bypasses derivation. Acceptable if the
  Coordinator's caps are authoritative; document it.
- **N14** — see above (new, non-blocking).

## Exact commands and results

All commands were run from the clean checkout
`/private/tmp/pb-compute-12-review-delta2` at `9e913126c`, with
`PYTHONPATH=.` and `PYTHONDONTWRITEBYTECODE=1`; `git status --porcelain` was
empty before the review additions.

```
$ python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_*.py
289 passed in 7.06s

$ python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_integration.py
27 passed in 0.70s

$ python3.11 docs/r1/reports/batch_integration_20261213/e2e_integration.py \
      --out /private/tmp/review-12-delta2-e2e/summary.json
{"ok": true, "out": "/private/tmp/review-12-delta2-e2e/summary.json"}
```

The e2e summary has `ok: true`; all four scenarios are `ok: true`
(`two_lanes_short_final_batch_interruption`, `lost_ack`, `retry_streak`,
`empty_q2`), with the expected checks (hash chain, no freeze, no duplicate
submit, two-root streak freeze, zero-charge empty Q2).

Prior reviewer's delta probes (saved copy from
`origin/review-20261213-12-batch-integration:docs/r1/reports/batch_integration_20261213/REVIEW-WORKER-delta-probes.py`):

```
$ REVIEW_REPO=/private/tmp/pb-compute-12-review-delta2 \
  PYTHONPATH=/private/tmp/pb-compute-12-review-delta2 \
  python3.11 /private/tmp/REVIEW-WORKER-delta-probes.py
```

Relevant entries:

```
D4b_partial_sample:         state "verified", charge_ok true,
                            sample cpu 0.001, final cpu 0.002, frozen null
D4c_short_unit:             state "done", sample cpu 0.001,
                            frozen "charge mismatch ... terminal charge
                            cpu_hours 0.0 is below the host-observed lower
                            bound 0.001"
D8_infra_no_sidecar:        state "submitted", attempt 2, frozen null
D11_lost_ack_retry:         attempt 2, attempt_receipts [1], batch_closes
                            ["1"], state "verified", frozen null
```

D1a/D1b/D1c, D2a/D2b, D3, D4a, D5, D6, D7, D9 remain green as recorded by the
prior review; D10 still shows N9.

My independent probes are
`docs/r1/reports/batch_integration_20261213/REVIEW-WORKER-delta2-probes.py`:

```
$ REVIEW_REPO=. PYTHONPATH=. python3.11 \
  docs/r1/reports/batch_integration_20261213/REVIEW-WORKER-delta2-probes.py
```

Summarized results (full JSON is printed by the script):

- **X1 attempt-sample scoping** — attempt-1 post-submit sample `cpu 0.001`;
  after the infrastructure retry `attempt 2` has `charge_sample null`; attempt 2
  collects a terminal `cpu 0.0005` that is *below* attempt 1's sample and is
  **not** frozen by the lower bound (`lower_bound_freeze_seen false`,
  `final_state "verified"`, `charge_ok null`). The only freeze is the explicit
  `unknown_billing` row I supplied to let attempt 2 project, which the close
  correctly refuses. Attempt 1's sample did not leak.
- **X2 lost-ack under `require_independent_charge: true`** — attempt 1 receipt
  `infrastructure_stop`, `positive_absence true`, `charges_reconciled true`,
  `local_validator_ok true`, `owner_matches_intent true`; final `verified`,
  batch 1 closes with 2 hashes, `hash0_matches_attempt1 true`,
  `hash1_matches_final true`.
- **X3 infrastructure stop with an unreconciled charge** — `frozen
  "infrastructure stop ... has unresolved charges; retry needs disposition"`,
  `attempt 1`, `no_retry_submitted true` (`starts_before == starts_after == 1`).
- **X4 short unit, consistent terminal charge** — only a submit tick, never a
  running poll; post-submit sample `cpu 0.001`, terminal `cpu 0.0015`;
  `state "verified"`, `charge_ok true`, `frozen null`.
- **X5 no host observation at all** — `frozen "no independent charge report ...
  accounting required by the stage manifest"` (documented conservative freeze).
- **X6 infrastructure retry receipt/close** — attempt-1 receipt
  `infrastructure_stop`, `failure_cause infrastructure_node`, `attempt` 1,
  `local_validator_ok true`, all missingness `resolved`; owner equals intent 1
  and differs from intent 2; batch 1 closes with 2 hashes and both hash
  positions match the attempt receipts.
- **X7 present-but-invalid sidecar** — `attempt 2`, `starts 2`,
  `synthesized_children []`, `synthesized_missingness ["resolved","resolved"]`,
  `frozen null`, although the driver sidecar covered 2 children (N14).

## Scope statement

`git diff --stat 0666adb91..9e913126c` is 8 files, +455/-24, touching only
`r1/batch/charge.py`, `r1/batch/interop.py`, `r1/batch/ledger.py`,
`r1/batch/monitor.py`, `r1/batch/receipts.py`,
`r1/tests/test_batch_integration.py`,
`docs/r1/reports/batch_integration_20261213/README.md` and
`docs/r1/reports/batch_adapter_20261213/SCHEMA.md`.

`git diff --stat 28fdef104..9e913126c` is 14 files, +2837/-38, all under
`r1/batch/*`, `r1/tests/test_batch_integration.py` and the two report
directories. `git diff 28fdef104..9e913126c -- r1/c3/` is empty. No evidence,
sealed data, release/gate code, stage authorization, scheduler, remote host or
host job was touched. I did not modify the deliverable branch or any running
suite/tmux session; this review branch is a separate checkout created from
`9e913126c` and adds only this review and its probe script.
