# Worker review — `compute/20261213-12` batch integration (joint Local+Compute)

**Reviewer:** fresh independent worker (`reviewer-batch-12`), not the author.
**Reviewed deliverable:** branch `compute-20261213-12-batch-integration`, tip
`7224e1b7c5eec8c53d9274df169aaf63dbf2908e`, based on `origin/main`
`28fdef104daaacc4d9dbd919e8ead3bf230672d2`.
**Review branch:** `review-20261213-12-batch-integration`, created from the
reviewed tip in a separate clean checkout. This file and
`REVIEW-WORKER-probes.py` are the only additions.
**Verdict:** **CHANGES REQUIRED**

The deliverable is a real, non-trivial integration and the synthetic two-lane
path works. I nevertheless found five blocking defects: two make the advertised
Local-validator gate optional, one makes the default independent-charge path
freeze every real completed unit, one makes an expected scientific failure
freeze the stage at batch close, and one lets a batch close while the Local
receipt declares unresolved billing. The per-arm hard cap is also not wired to
the Local projection.

No evidence, sealed data, test labels or real scheduler/host job was touched.
The only process probe is a sub-second local `python` child used to observe a
PID disappearing; it is synthetic and non-evidence.

## 1. Card units checked

| Card unit | Result |
|---|---|
| 1. One Compute unit = one Local root; concurrency/retry/streak count roots | **Holds** structurally. `project_local_manifest` emits one Compute root per Local root, refusing a child-keyed command map; a two-child root projects to one unit. |
| 2. Compute's event log is the only ledger; Local validator reads a snapshot | **Partly holds.** `snapshot_for_local` is read-only and no Local ledger is written, but the validator is optional (B1). |
| 4a. Driver emits Local receipt fields; monitor/Local validator checks before verified | **Fails.** The driver sidecar is read and projected, but a Local-carried root is verified and its batch is closed without Local's validator when none is injected (B1). |
| 6. Boundaries; refill stops at an unclosed batch; hash-linked close; short final batch | **Partly holds.** Monitor refill boundary, short final batch, and the in-order close chain work. A scientific failure cannot close (B2), unresolved Local missingness is ignored at close (B3), and the ledger accepts an unlinked out-of-order close (N4). |
| 9. Independent charge; freshness; liveness; caps; code_root; CUDA env; remote GPU | **Fails / partial.** Host charge source cannot report after completion (B4); per-arm cap not wired (B5); freshness and CUDA/env and Git-work-tree checks hold; liveness has a naive-timestamp bypass (N3); remote "occupancy" is visibility only (N1). |

## 2. Blocking findings

### B1. A Local-carried unit is verified and its batch closed without Local's validator

`r1/batch/monitor.py:433` gates Local validation on
`if self.local_validator is not None:`. When it is `None`, the projected
`local_receipt` is recorded and `record_receipt` verifies the unit anyway
(`monitor.py:444`). `r1/batch/interop.py:468` does the same in `close_batch`, so
a batch can be sealed without Local's independent check. The production CLI
constructs the monitor without either argument (`monitor.py:915-924`), and
`SCHEMA.md` §6 explicitly says "the monitor will not verify the unit without
Local's validator". This is the core card-4a gate, and the joint e2e only goes
green because `e2e_integration.py` constructs the monitor directly with
`local_validator=B.validate_receipt`.

**Probe** (`REVIEW-WORKER-probes.py`, P1/P2/P12): a driver receipt with the wrong
seed sets is refused by Local's `validate_receipt` when injected, but with
`local_validator=None` the unit becomes `verified`, `local_validated` is absent,
and batch `1` closes.

Observed:

```
P2_with_validator:      frozen "Local validator refused ... BatchStop: receipt seed set differs ..."
P1_no_validator:        state "verified", local_validated_present false, batch_closes ["1"], frozen null
P12_close_without_local_validator: state "verified", batch_closes ["1"], frozen null
```

**Required change:** make `local_validator` mandatory whenever any root has
`roots[].local` (freeze/refuse rather than silently skip), and provide a CLI or
factory path that loads Local's validator. Either way, the SCHEMA §6 promise and
the code must agree.

### B2. A scientific failure is retained, then frozen at batch close

`r1/batch/monitor.py:546-551` deliberately allows `state == "failed"` with
`scientific == True` through to `interop.close_batch` (the M3 retained-failure
rule). But `r1/batch/interop.py:461-463` requires `unit["receipt_record"]["ok"]`,
and a failed attempt never gets a `receipt_record`: `ledger.record_scientific`
(`ledger.py:601-603`) writes only a `scientific` event (the separate
`attempt_receipt` is ignored by close). The next tick therefore freezes the
whole stage with "batch 1 close refused: ... has no verified receipt". Any T1 or
Q2 stage with an expected scientific failure can never close, which is a
regression of the M3 fix.

**Probe** (P3): one root, `failed`/exit 1 with no infrastructure reason, then one
more tick.

```
P3_scientific_failure: state "failed", scientific true, has_receipt_record false,
  batch_closes [], frozen "batch 1 close refused: batch 1 root 'root-0' has no verified receipt"
```

**Required change:** give a scientific failure a reconciliation/attempt receipt
that `close_batch` can hash (Local's reference close accepts
`scientific_failure` and hashes every attempt receipt), or explicitly teach
`close_batch` to use the `attempt_receipt` event. Do not turn a retained
scientific failure into a stage freeze.

### B3. The batch close ignores unresolved Local missingness (`unknown_billing`, `unresolved_job`, `missing_run`)

`r1/batch/interop.py:456-460` builds the close's `billing` list only from the
Compute `charge_ok` verdict. The Local receipt's `missingness` is copied
verbatim (`interop.py:288`) and never inspected at close. Local's own
`validate_receipt` accepts these codes for a `complete` receipt, and Local's
`_halt_after_receipt` (which would halt on them) is never called by Compute. A
batch therefore closes while the scientific receipt explicitly declares an
unresolved billing/job line.

**Probe** (P6): independent charge required and matching (`charge_ok True`), unit
complete, driver `missingness = [{"code": "unknown_billing", ...}]`.

```
P6_unknown_billing_close: state "verified", charge_ok true, local_validated true,
  local_missingness [{"code":"unknown_billing", ...}],
  batch_closes ["1"], frozen null
```

The same path applies to `unresolved_job` and `missing_run`. This directly
answers "can a batch close with unresolved billing?": yes, via the Local
receipt.

**Required change:** `close_batch` must treat any Local missingness row other
than `empty_root`/`resolved` as an unresolved `billing`/`jobs` line, and must
call the Local halt/close policy over the same snapshot (see N2). Also make
`local_receipt_for_unit` refuse `charges_reconciled=True` while an unresolved
billing/run row is present.

### B4. The host-counter charge source is sampled after the child has exited, so it always returns `None` at collection

`r1/batch/charge.py:38-43` takes `status.child_pid` and runs
`ps -o etimes=,times= -p <pid>`. `r1/batch/monitor.py:330` calls the charge
probe only from `_collect`, which is reached only for a terminal
`done`/`failed` unit (`monitor.py:179`, `_collect_terminal`); a `running` unit
only records a poll (`monitor.py:232-248`). By the time the wrapper writes the
terminal status it has reaped its child, so `ps -p` returns non-zero and the
probe returns `None`. With the default
`accounting.require_independent_charge: true`, every real local/tmux unit then
freezes at `monitor.py:448` ("no independent charge report"). The e2e hides this
by projecting `require_independent_charge: false`; `SubprocessAdapter` and
`TmuxAdapter.scheduler_charge` return `None`.

**Probe** (P4): a real local child that is alive gives a report, and after
`wait()` the same PID gives `None`; the process is gone and `ps -p` models rc 1
(this review sandbox blocks invoking `ps` itself, so the runner is modelled on
the exact command and the PID death is observed with `os.kill(pid, 0)`).

```
P4_host_charge: while_alive {cpu_hours: ..., observed_utc: ...}, after_exit null,
  process_gone_after_wait true, monitor_calls_charge_only_at_terminal_collect true
```

**Required change:** sample host counters while the unit is `running` and carry
the observation into the terminal receipt; or provide a scheduler/accounting
report that remains queryable after completion. A probe that can only work while
the unit is alive and is only called after it died is not an independent charge
source.

### B5. The per-arm hard cap is unreachable for the Local projection

`r1/batch/interop.py:153` hard-codes `"arm": "default"` for every projected
root, while `_extra_cap_problems` keys the per-arm cap on `root.arm`
(`monitor.py:787,793`). A Local root carries one or more child arms in
`local.arms`; none of them ever appears as the unit's `arm`. A stage that sets
`caps.per_arm = {"full": 1, "static": 1}` therefore has no per-arm enforcement
at all.

**Probe** (P5): three Local roots, each with `full` and `static` children,
`per_arm = {"full": 1, "static": 1}`.

```
P5_per_arm: projected_root_arms ["default"], local_root_arms [["full","static"], ...],
  submitted 2, unit_states ["submitted"]
```

With the cap working, the second unit would already be blocked. The only
reachable spelling is `caps.per_arm = {"default": N}`, which is a unit cap, not
a per-arm cap.

**Required change:** count a projected root against each of its Local
`arms` (or against an explicit per-root arm label supplied in `roots_meta`) and
enforce `per_arm` on that. Add a regression that a `full` cap blocks the second
two-child root.

## 3. Non-blocking conditions

- **N1. Remote "occupancy" is only visibility; local post-spawn uses a free
  check.** `gpu.remote_occupancy` (`gpu.py:297-305`) only calls
  `snap.by_uuid(uuid)`; it never checks that the unit's process charged memory
  to that UUID, so it cannot show §2.2 "actual device occupancy afterwards".
  For `host.kind=local`, `_make_probes` returns `gpu_mod.default_probe` as the
  probe and no occupancy probe (`monitor.py:967-971`); the post-spawn call
  (`monitor.py:665-666`) then runs `default_probe`, which is a *free* check
  (`gpu.py:229-242`). A healthy local unit that allocates before the probe can
  therefore be frozen with "GPU ... not visible after spawning". Before any GPU
  stage, add a real post-spawn memory/PID-attribution check on the target and
  do not use the admission probe after spawn.
- **N2. Local's retry/halt decision point is not integrated.** The snapshot
  always sets `halts: []` (`interop.py:394-400`), `closes` keeps Compute's
  `{str(number): close}` shape rather than Local's keyed records, and neither
  Local `_retry_allowed` nor `_halt_after_receipt` is called anywhere in
  `r1/batch`. Compute implements its own retry/streak, so "both must agree"
  (§7.4 item 5) is not demonstrated.
- **N3. Liveness is bypassable with a naive timestamp.**
  `monitor.py:236-240` treats a `TypeError` from subtracting an aware clock
  from a naive `started_utc` as "no age" and skips the timeout. A unit-writable
  `status.json` with `started_utc` lacking a timezone evades liveness. Aware
  timestamps do work (P7b freezes: "running 3124224000s > 60s"); naive ones do
  not (P7: no freeze). Treat an unparseable/naive timestamp as a freeze, not a
  skip.
- **N4. The ledger accepts an unlinked out-of-order batch close.**
  `ledger.record_batch_close` (`ledger.py:623-631`) checks only a same-number
  conflict; it does not require batch `n-1` to be closed or verify
  `previous_close_sha256`/`close_sha256`. `interop.close_batch` sets
  `previous_close_sha256` to `None` when the prior close is absent
  (`interop.py:482-489`). P11 shows batch `2` accepted first with
  `previous_close_sha256: null`. The monitor's `_close_ready_batches` happens to
  go in order, but the "hash-linked" invariant is caller-enforced only.
- **N5. The close hash list is not a full reconciliation.** `receipt_sha256`
  hashes only the final Local receipt of each root (`interop.py:472,488`),
  omitting retry-attempt receipts and roots with no `local` block. Local's
  reference close hashes every attempt receipt in ordered root/attempt order.
  A retried root can close without its attempt-1 receipt being chained.
- **N6. A conflicting batch close raises an uncaught `LedgerError`.**
  `_close_ready_batches` catches only `interop.InteropError`
  (`monitor.py:560-561`); `record_batch_close` raises `LedgerError` on a
  conflict (`ledger.py:627-629`), which escapes the tick instead of freezing.
- **N7. The generator trusts an unparsed Local document and drops Local
  budgets.** `project_local_manifest` checks only schema/stage/roots
  (`interop.py:123-139`); it never runs `r1.c3.batch.parse_manifest`. It copies
  `batch.boundaries` from the Local document, and Compute's validator accepts an
  empty list (`manifest.py:567-571`), so an unaccepted Local document with no
  task boundary can merge tasks. Per-root `tokens`/`device_hours`/`money_usd`
  default to zero/None from `roots_meta` instead of the Local root's
  `tokens`/`device_seconds` budgets, so the new token/device caps are only as
  good as Coordinator-supplied metadata.
- **N8. `local_receipt_for_unit` invents per-child job IDs.**
  `interop.py:304-307` fabricates `[f"{process_job}#{i}"]` when the driver
  omits `job_ids`, so Local's validator sees child-aligned job IDs that no
  scheduler issued. It would be cleaner to extend Local's empty/one-job
  allowance rather than synthesize identifiers.

## 4. Properties that hold (probed or tested)

- One unit per Local root; a child-keyed command map is refused ("no pinned
  driver command supplied for Local root 'root-0'"), and a two-child Local root
  projects to one Compute root (P9).
- Refill stops at an unclosed batch; the first batch closes before the short
  final batch; the in-order close chain links (e2e two-lane scenario).
- A batch with a running/unresolved job is refused at close (P10:
  "batch 1 has an unresolved root 'root-0'").
- A charge report without `observed_utc` under `max_charge_age_seconds` freezes
  (P8: "no usable observation time; freshness required").
- Aware liveness timestamps work (P7b); naive ones are the N3 bypass.
- A unit with no `gpu_uuid` does not inherit `CUDA_VISIBLE_DEVICES`;
  `wrapper.py:268-272` pops it, and
  `test_wrapper_clears_an_inherited_cuda_visible_devices` passes.
- A root inside a Git work tree is refused (`manifest.py:197-219`), and the
  regression test passes.
- Compute's event log is the only durable ledger; `snapshot_for_local` does not
  write, and the integration test asserts no Local ledger file appears.

## 5. Test and probe results

All commands were run from the deliverable checkout
`/private/tmp/pb-compute-12-code` unless noted.

```
$ PYTHONPATH=. python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_*.py
277 passed in 6.20s

$ PYTHONPATH=. python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_integration.py
15 passed in 0.29s

$ PYTHONPATH=. python3.11 docs/r1/reports/batch_integration_20261213/e2e_integration.py \
      --out /private/tmp/review-12-e2e/summary.json
{"ok": true, "out": "/private/tmp/review-12-e2e/summary.json"}
```

The e2e JSON has `ok: true` and all checks true in the four scenarios
(`two_lanes_short_final_batch_interruption`, `lost_ack`, `retry_streak`,
`empty_q2`). Its `require_independent_charge` is `false`, which is why B4 is not
visible there.

```
$ PYTHONPATH=. python3.11 docs/r1/reports/batch_integration_20261213/REVIEW-WORKER-probes.py
```

(reproducer; from the review checkout, or set `REVIEW_REPO` to a deliverable
checkout). It prints the P1-P12 objects quoted under the findings. Probe P4
models the exact `ps -o etimes=,times= -p <pid>` command because this review
sandbox refuses to execute `/bin/ps` (`Operation not permitted`); the PID death
itself is observed with `os.kill(pid, 0)`.

The matched full suite detached in tmux `pb-compute-12-suite-20261213` was
still in its base phase when this review was written (about 10% after ~3 min);
I did not start a second suite and did not wait for it. It is not used as
evidence for this verdict.

## 6. Scope statement

`git diff --stat 28fdef104..7224e1b7c` is 12 files, +1914/-29, touching only
`r1/batch/*`, `r1/tests/test_batch_integration.py`, and the integration/adapter
report docs. `git diff 28fdef104..7224e1b7c -- r1/c3/batch.py` is empty. No
evidence, sealed data, release/gate code, stage authorization, scheduler, remote
host or host job was touched. I did not modify the deliverable branch; the
review branch is a separate checkout created from
`7224e1b7c5eec8c53d9274df169aaf63dbf2908e`, and it adds only this review and its
probe script.
