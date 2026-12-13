# Worker review — `compute/20261213-12` batch integration (delta re-review)

**Reviewer:** fresh independent worker (`reviewer-batch-12`), not the author.
**Delta under review:** `7224e1b7c5eec8c53d9274df169aaf63dbf2908e..0666adb91669e9eca6e379f2bc02b942d4c7f679`
(branch `compute-20261213-12-batch-integration`, tip `0666adb91669e9eca6e379f2bc02b942d4c7f679`),
based on `origin/main` `28fdef104daaacc4d9dbd919e8ead3bf230672d2`.
**Review branch:** `review-20261213-12-batch-integration`. The prior review commit is
`50372c69a85036f71769a51c34382ea1fcd8f61f`; the branch now merges the delta tip and
adds this review as a new commit (no force-push).
**Verdict:** **CHANGES REQUIRED**

The delta closes the round-1 B1-B5 for the synthetic/sidecar paths and closes N3-N8.
It does not close B4 for a real host-counter source, and its new failed-attempt
receipt rule creates two blocking gaps: an infrastructure failure with no
driver sidecar freezes before retry, and a lost-ack retry cannot close because
attempt 1 has no Local receipt.

## Delta results against the round-1 blockers

| Round-1 | Delta result |
|---|---|
| B1 optional Local validator | **Fixed.** `monitor.run_once` freezes a Local-carried manifest before submission when `local_validator is None` (`monitor.py:107-115`); `interop.close_batch` refuses without it (`interop.py:483-484`); the CLI requires `--local-manifest` and loads Local's validator (`monitor.py:973-985`). Probes D1a/D1b/D1c: no submission, close refused, CLI rc 2. |
| B2 scientific failure frozen at close | **Fixed for sidecar-bearing failures.** Failed attempts build and validate a Local receipt (`monitor.py:409-441`), `record_scientific` stores it, and `close_batch` gathers `attempt_receipts`/`scientific_receipt` and hashes them (`interop.py:513-567`). Probe D2a: `failed/scientific`, `frozen null`, batch 1 closes with one receipt hash; D2b: an invalid failed receipt freezes. |
| B3 unresolved Local missingness ignored at close | **Fixed.** `close_batch` maps `unknown_billing` to `billing`, `unresolved_job` to `jobs`, and `missing_run` to `artifacts` (`interop.py:541-551`). Probe D3: close refused and stage frozen on `unknown_billing`. |
| B4 host charge sampled only after exit | **Partially fixed; new blocking B6.** A running sample is recorded and used as the terminal fallback (`monitor.py:238-250, 343-351`). D4a control passes. D4b (partial live sample vs larger terminal charge) and D4c (unit completes before the first running sample) still freeze. |
| B5 per-arm cap unreachable | **Fixed.** Projected roots carry `arms` (`interop.py:156-168`), `manifest.Root.arms` is validated (`manifest.py:525-531`), and the cap counts every arm (`monitor.py:842-850`). Probe D5: `per_arm={"full":1,"static":1}` admits one root. |
| N3 naive liveness timestamp | **Fixed** by `parse_utc` (`util.py:29-37`, `monitor.py:250`). Probe D6 freezes a naive 2000 timestamp. |
| N4 unlinked out-of-order close | **Fixed** in the ledger (`ledger.py:632-644`). Probe D7: batch 2 before batch 1 raises. |
| N5 close hash list omits retries/non-Local | **Fixed.** `close_batch` appends every attempt receipt and non-Local terminal receipt (`interop.py:513-567`); the retry test asserts two hashes. |
| N6 conflicting close raises uncaught `LedgerError` | **Fixed** by catching `(InteropError, LedgerError)` (`monitor.py:615`). |
| N7 unparsed Local manifest / dropped budgets | **Fixed** by the Local digest check (`interop.py:129-134`) and cap derivation (`interop.py:191-209`). Probe/test: a tampered Local digest is refused. |
| N8 fabricated child job ids | **Fixed**: the driver must supply one job id per receipt child (`interop.py:336-340`). Probe D9 freezes when they are missing. |

## New blocking findings in the delta

### B6. The live host sample is a partial counter and still cannot reconcile a real terminal charge

`monitor.py:343-351` falls back to `unit["charge_sample"]` when the terminal probe
returns `None`. `charge.py:41-64` takes that sample from `ps -o
etimes=,times= -p <pid>` while the child is alive, so `cpu_hours` is cumulative
only up to the last poll. `monitor.py:376-381` then compares that partial value
against the wrapper's final `status.charge` (the wrapper computes final
`RUSAGE_CHILDREN` in `wrapper.py:47-63`) with the default `1e-6` hour tolerance
(`receipts.py:60-74`). Any CPU work between the last poll and exit is a mismatch.

**Probe** (D4b): one running sample `cpu_hours=0.001`; terminal wrapper charge
`cpu_hours=0.002`; the monitor freezes:

```
charge mismatch on ...: charge mismatch on cpu_hours: receipt 0.001 != scheduler 0.002
```

The label is also reversed: `reconcile_charge` is called as
`reconcile_charge(reported, status.charge)` although its signature is
`(actual, reported)` (`monitor.py:376-380`), so the sample is labelled "receipt"
and the wrapper estimate "scheduler". The verdict is symmetric but the message is
misleading.

**Probe** (D4c): a unit that finishes before the first `running` poll has
`charge_sample = null`; collection freezes at the Local projection
("needs reconciled charges or an explicit unknown_billing missingness row") or,
with that row, at "no independent charge report".

The new test `test_charge_sample_while_alive_is_used_at_collect` and the e2e use
a probe that returns `status.charge` unchanged, so they test the plumbing, not
the host-counter source. A sample is also not attempt-scoped: `charge_sample`
is a unit-level field (`ledger.py:444-448`) and is not cleared by a retry, so a
short retry can inherit attempt 1's sample.

**Required change:** either use a scheduler/accounting report that is final after
exit, or treat the live host sample as a *lower bound* and reconcile against the
wrapper charge with an explicit sampling-interval/uncertainty rule (and scope
the sample to the attempt). A partial running counter must not be compared to a
terminal estimate with `1e-6`.

### B7. An infrastructure failure without a driver-written Local sidecar freezes before the retry

The new failed-attempt path calls `local_receipt_for_unit` for every failed
attempt (`monitor.py:409-426`), and `interop.py:283-286` raises when the driver
wrote no `local_receipt.json`. The monitor then freezes
("Local attempt receipt projection failed ... driver wrote no
local_receipt.json"). A node/card/disk/scheduler/ssh failure normally kills the
driver before it can write that sidecar; the wrapper only reads the sidecar
(`wrapper.py:81-98`) and does not synthesize an infrastructure-stop receipt.
The §4 automatic infrastructure retry therefore freezes instead of retrying.

**Probe** (D8): a failed/exit-1 `infrastructure_node` attempt with no sidecar:

```
state "failed", attempt 1,
frozen "Local attempt receipt projection failed ... driver wrote no local_receipt.json"
```

The e2e retry-streak scenario and the two integration tests pass a synthetic
`driver_stop` receipt, so they avoid this real failure mode. The lost-ack path
does not go through this projection, but the other allowlisted infrastructure
failures do.

**Required change:** synthesize a Local `infrastructure_stop` receipt from the
adapter's terminal evidence (with declared missingness), or make the retry path
accept an adapter-verified infrastructure terminal without a driver sidecar.

### B8. A lost-ack retry cannot close a batch: attempt 1 has no Local receipt

When a unit is proven absent, `_reconcile_unit` records a terminal and calls
`_maybe_retry` directly (`monitor.py:301-317`); it never records an
`attempt_receipt` for attempt 1. On a successful retry, `close_batch` builds the
attempt sequence from `attempt_receipts` plus the final receipt and requires
`sequence == [1, 2, ...]` (`interop.py:532-534`). A retried lost-ack unit has
only attempt 2, so the close refuses "missing or duplicate attempt" and freezes
the stage.

**Probe** (D11): lost ack, job positively absent, retry allowed with the
engineering accounting waiver; attempt 2 completes and verifies `attempt 2`,
`attempt_receipts []`, then:

```
batch_closes []
frozen "batch 1 close refused: batch 1 root 'root-0' has a missing or duplicate attempt"
```

The e2e lost-ack scenario recovers the *original* job (no retry), so it does not
exercise this path.

**Required change:** record an attempt receipt for a proven-absent attempt (an
adapter-verified absent/infrastructure_stop receipt is the natural Local
equivalent), or let the close treat a positively-absent attempt as reconciled
without a Local receipt.

## Residual non-blocking conditions

- **N1 remote occupancy** remains a visibility check (`gpu.py:297-305`); local
  post-spawn still uses the free-check `default_probe` (`monitor.py:1037-1040`).
  The README now discloses the visibility limit. Before a GPU stage this needs a
  real post-spawn occupancy/PID-attribution check.
- **N2 Local retry/halt decision point** is still Compute's own policy; Local's
  `_retry_allowed`/`_halt_after_receipt` are not called and `snapshot["halts"]`
  remains empty (`interop.py:442-448`). The README now lists this as a known
  limit; it remains a joint-card condition.
- **N9 status consistency.** `_mapped_status` trusts a driver-declared status
  (`interop.py:256-265`). Probe D10: a failed exit-1 process with a driver
  receipt saying `complete` is retained as `failed/scientific` yet the batch
  close hashes a Local receipt with `status: complete` and succeeds. Enforce
  `complete` only for a done/exit-0 process and `infrastructure_stop` only with
  an infrastructure reason.
- **N10 CLI Local-manifest binding.** `monitor.py:973-985` parses
  `--local-manifest` but does not check that its `stage_digest`/root roster
  matches the Compute manifest. A mismatched Local manifest can be injected into
  the validator; add an equality check.
- **N11 charge label swap.** See B6: `reconcile_charge(reported, status.charge)`
  reverses the documented `(actual, reported)` arguments.
- **N12 module location.** The CLI now imports `r1.c3.batch`
  (`monitor.py:977`), which is the L6 module-move item that remains Local's.
- **N13 cap derivation scope.** `project_local_manifest` derives token/device
  caps from Local budgets only when `caps is None` (`interop.py:191-209`); a
  caller-supplied caps object bypasses the derivation. Acceptable if the
  Coordinator's reviewed caps are authoritative, but worth documenting.

## Delta scope

`git diff --stat 7224e1b7c..0666adb` is 9 files, +557/-74, touching only
`r1/batch/*`, `r1/tests/test_batch_integration.py`, and the integration/adapter
report docs. `git diff 7224e1b7c..0666adb -- r1/c3/batch.py` is empty. No
evidence, sealed data, release/gate code, scheduler, remote host or host job was
touched. The review branch merges the delta tip and adds only this review and
its two probe scripts.

## Delta test and probe results

Commands run from the delta checkout `/private/tmp/pb-compute-12-code`:

```
$ PYTHONPATH=. python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_*.py
285 passed in 6.56s

$ PYTHONPATH=. python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_integration.py
23 passed in 0.41s

$ PYTHONPATH=. python3.11 docs/r1/reports/batch_integration_20261213/e2e_integration.py       --out /private/tmp/review-12-e2e-delta/summary.json
{"ok": true, "out": "/private/tmp/review-12-e2e-delta/summary.json"}
```

All four e2e scenarios are `ok: true`. The e2e now uses
`require_independent_charge: true`, but its charge probe returns
`status.charge` unchanged, so it does not exercise the partial-sample failure
(B6). The delta probes are `REVIEW-WORKER-delta-probes.py` in this directory:

```
$ REVIEW_REPO=. PYTHONPATH=. python3.11 docs/r1/reports/batch_integration_20261213/REVIEW-WORKER-delta-probes.py
```

D1a/D1b/D1c, D2a/D2b, D3, D4a, D5, D6, D7, D9 confirm the fixes; D4b/D4c,
D8 and D11 reproduce B6-B8; D10 reproduces N9.

---

# Round 1 review (7224e1b7c5eec8c53d9274df169aaf63dbf2908e) — historical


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
