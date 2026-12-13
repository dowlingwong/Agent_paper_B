# Batch manifest, ledger and receipt schema (v1)

**Engineering delivery for `compute/20261213-02` · 13 December 2026.** This is
the interchange schema between the Local-owned manifest/ledger/validator unit
(`local/20261213-02`) and the Compute-owned host adapter/monitor. It authorizes
no stage. The monitor refuses a manifest without an authorised block.

## 1. Stage manifest — `r1.batch.stage/v1`

```json
{
  "schema": "r1.batch.stage/v1",
  "stage_id": "short-stable-name",
  "stage_digest": "<64 hex>",
  "authorization": {
    "authorized": true,
    "scope": "engineering|development|evidence",
    "note_path": "docs/r1/authorizations/....md",
    "note_sha256": "<64 hex>"
  },
  "host": {"kind": "local|tmux-ssh|synthetic", "alias": "deepthought", "run_root": "/work/.../stage"},
  "roots": [
    {
      "root_id": "unique-root-id",
      "command": ["python3", "/work/.../stage/unit.py"],
      "script_sha256": "<64 hex reviewed script digest>",
      "executable_sha256": "<64 hex, required only for a path-valued executable>",
      "task": "optional",
      "arm": "default",
      "repeat": 0,
      "seed": 7,
      "reserved_bytes": 0,
      "peak_bytes": 0,
      "gpu_uuid": "GPU-... or null",
      "gpu_hours": 0.0,
      "cpu_hours": 0.0,
      "money_cny": 0.0
    }
  ],
  "batch": {"size": 2, "concurrency": 2},
  "caps": {"max_units": 2, "gpu_hours": 2.0, "cpu_hours": 2.0, "money_cny": 0.0},
  "retry": {
    "allowlist": ["infrastructure_node"],
    "max_per_unit": 1,
    "streak_limit": 2
  },
  "stop": {"max_consecutive_failures": 2},
  "accounting": {"require_independent_charge": true}
}
```

Rules enforced by `r1.batch.manifest.validate` before any ledger event:

- `schema`, `stage_id`, 64-hex `stage_digest`, and `authorization.authorized == true`.
- `authorization.scope` other than `engineering` requires `note_sha256`.
- `host.kind` is one of the three values; `host.run_root` is required and
  `host.alias` is required for `tmux-ssh`. `run_root` and `code_root` are
  checked literally **and after symlink resolution**; a symlink, `/`, `$HOME`,
  the research checkout or an ancestor of it is refused.
- `roots` is a non-empty ordered roster; `root_id` is unique; each `command` is
  a non-empty string list. **An exclusion naming release (`r1.c3`, `release.py`),
  the gate read, C1 rates, scoring, unblinding or sealed paths is refused**
  after case/punctuation normalisation, over the command, `root_id`, `task`,
  `arm`, `gpu_uuid`, `host.run_root` and `host.alias` (BATCH_EXECUTION §1).
  The executable is **allowlisted** to `python*`, `bash`, `sh`, `dash` or `zsh`;
  exactly one non-flag argument must be an absolute stage-local script path
  that exists as a regular non-symlink file under `host.run_root` or
  `host.code_root`; relative paths are refused. A path-valued executable must
  also be an existing regular non-symlink file under a stage root. Flags are
  restricted to reviewed no-value flags. Each root **must supply**
  `script_sha256` (and `executable_sha256` for a path-valued executable); the
  validator computes the on-disk digest and compares it with the supplied one,
  then passes the reviewed index and digests to the wrapper, which re-checks
  the executable, the exact index, both roots and the digests immediately
  before `Popen` (a symlink, hardlink or rename planted after validation is
  refused). A script or executable basename ending in `gate`, `freeze` or
  `analysis` is refused, so a symlinked root cannot hide the real module. Inline-code
  flags (`-c`, `-lc`, `-m`, `-e`, ...) and shell substitution are refused, and a
  program that takes an embedded command (`awk`, `ssh`, `env`, `xargs`, ...) is
  refused by the executable allowlist, so an indirect executor cannot be
  launched through the scheduler.
- `batch.concurrency` is 1 or 2 (BATCH_EXECUTION defaults) and not above
  `batch.size`.
- `caps.max_units` covers the roster; every cap is present.
- `retry.allowlist ⊆ {infrastructure_ssh, infrastructure_node,
  infrastructure_card, infrastructure_disk, infrastructure_scheduler,
  infrastructure_lost_ack}`, `max_per_unit ≤ 1`, `streak_limit ≤ 2`.
- `stop.max_consecutive_failures ≤ 2`.

The monitor also computes `body_digest = sha256(canonical manifest without
stage_digest/stage_digest_matches_body)`. The ledger binds `stage_id`,
`stage_digest` **and** `body_digest` at the first tick; a resubmitted manifest
with the same ID and digest but a different roster, host, caps or retry block is
refused and freezes the stage.

## 2. Ledger directory

One directory shared across checkouts, one fenced writer:

```
ledger.jsonl          append-only events, fsync per event (source of truth)
state.json            atomically replaced snapshot; replayed from the tail if behind
writer.lock           O_EXCL fenced writer {owner, host, token, epoch, heartbeat_utc}
writer.guard          exclusive flock serialising takeover, heartbeat and append
writer.stale.<token>  a stale lock renamed aside on takeover (never deleted)
heartbeat.json        monitor liveness
FREEZE.json           present => no new submissions; cleared only with an operator record
FREEZE.cleared.json   audit record of each clear
units/<key>/intent-<n>.json
units/<key>/submitted-<n>.json
units/<key>/receipt.json
```

`key = sha256(stage_digest, root_id, arm, repeat, seed)[:32]` — stable across
attempts and processes. The remote name is
`b<stage_digest[:8]>-<key[:12]>-a<attempt:02d>`, also stable, and is the
idempotency key the adapter queries first.

Event kinds: `writer_acquired`, `writer_takeover`, `stage_init`,
`stage_body_bind`, `reserve`, `submitted`, `poll`, `unknown`, `proved_absent`,
`terminal`, `receipt`, `charge`, `retry`, `duplicate_attempt`, `orphan`,
`blocked_disk`, `blocked_cap`, `infra_streak`,
`freeze`, `unfreeze`. `reserve` carries the worst-case `reserved_charge`;
`terminal` records an infrastructure reason and appends the root to the durable
`infra_roots` streak. A reader replays the log when the snapshot is missing or
behind; a snapshot *ahead* of the log is a stop, never a guess.

Unit states: `pending → reserved → submitted → running → done|failed →
verified|stopped`, plus `unknown` (lost acknowledgement), `retry_pending`, and
`blocked` (no state; the unit stays pending). A unit is never resubmitted while
its attempt is live.

Writer fencing: `writer.lock` is created `O_EXCL`; a second process gets
`WriterBusy`. A lock older than `stale_after_s` (default 120 s) is renamed to
`writer.stale.<token>` and a new epoch is created; the old process's next append
raises `Fenced`. Takeover, heartbeat and append hold an exclusive `flock` on
`writer.guard`, so the check-then-act around the token is atomic across
processes; the guard is released automatically if a process dies.

## 3. Unit status and receipt

The wrapper writes `status.json` (`r1.batch.status/v1`) in the unit directory:

```json
{
  "schema": "r1.batch.status/v1",
  "remote_name": "bdeadbeef-abcd1234-a01",
  "unit_key": "<32 hex>",
  "token": "<stable ownership token>",
  "pid": 1234,
  "state": "pending|running|done|failed",
  "exit": 0,
  "started_utc": "...",
  "ended_utc": "...",
  "detail": null,
  "infrastructure_reason": null,
  "charge": {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0, "wall_seconds": 25.0},
  "pins": {"pin-name": "pin-value"},
  "artifacts": {"relative/path": "<sha256>"}
}
```

The adapter reports one of `absent|pending|running|done|failed|unknown|unreachable`.
`unknown` and `unreachable` freeze the stage; only positive proof (no session
and no claim/launch/status evidence, or a fully absent run directory) is
`absent`. The adapter keeps an authoritative launch record in
`<run_root>/.adapter/<remote-name>.json` (pid, pgid, process start marker,
token) and cancellation uses that record, never a unit-writable status PID.

The monitor verifies `state == done`, `exit == 0`, the ownership token, the unit
key, required artefacts and any expected pins, then writes
`units/<key>/receipt.json` (`r1.batch.receipt/v1`) with the same fields plus
`unit`, `attempt`, `remote_name`, `charge_verified` and `verified_utc`. A
failure freezes the stage.

Charge is compared field-by-field (`gpu_hours`, `cpu_hours`, `money_cny`)
against an independent probe or adapter `scheduler_charge` report; a mismatch
freezes the stage and is not written off as rounding.  The host-process probe is
cumulative only to its observation instant, so a sample taken while the child is
alive is a **lower bound**: the monitor keeps the last sample *for that attempt*,
and at collect accepts a terminal wrapper charge at or above it (the residual is
the sampling gap) while a terminal charge below it freezes.  A sample older than
`accounting.max_charge_age_seconds` at exit also freezes.  A final scheduler or
accounting report that is queryable after exit remains the preferred source.
Without an independent report the unit estimate is recorded as `charge_ok: null`
and accumulated in `unverified_charges`, never labelled reconciled. A manifest
with `accounting.require_independent_charge: true` (default) freezes when the
report is missing.

## 4. Admission and retry

- **Disk:** `free >= in_flight_reserved_bytes + reserved_bytes + peak_bytes +
  5 GiB` at admission, where in-flight sums every other reserved, submitted,
  running, unknown and retry-pending unit; `reserved_bytes`, `peak_bytes` and
  the in-flight total must be non-negative (a negative reservation is refused
  by the manifest validator and by `disk_admission`). A shortfall records
  `blocked_disk` and leaves the unit pending (no freeze).
- **Caps:** unit, GPU-hour, CPU-hour and money caps are checked before every
  submission against the live ledger **plus the worst-case reservations of all
  reserved, submitted, running, unknown and retry-pending units**.
- **GPU:** a root that names `gpu_uuid` is admitted only after the expected UUID
  is visible and free; the monitor uses `r1.batch.gpu.default_probe` when no
  probe is injected. A card with more than 64 MiB used and no listed compute
  app is treated as foreign-held and refused. At most one in-flight unit may
  hold a given UUID and the wrapper pins the admitted UUID in the child's
  `CUDA_VISIBLE_DEVICES`.  The monitor runs a post-spawn probe only when a
  `gpu_probe` is injected; wiring a remote probe into the CLI is still open.
- **Retry:** one allowlisted infrastructure retry per unit, **adapter-verified**
  terminal state, reconciled charges unless the manifest explicitly waives
  `accounting.require_independent_charge`, same unit/command/pins, **new
  attempt directory and new remote name**, old attempt preserved. A retry may
  not run ahead of an earlier roster root that has no first-attempt outcome
  (out-of-order gap). Two roster-adjacent roots with an infrastructure
  first-attempt failure stop before the second root's retry, independent of
  completion order; the first-attempt outcomes and the streak are durable in
  the ledger, and a late success from an earlier root cannot erase the pair.
  Every earlier attempt is polled on each tick; a materialised duplicate
  freezes the stage.
- **Orphans:** an unaccounted run directory whose remote state is pending,
  running, done or failed is recorded as an `orphan` event (counter and unit
  detail) and freezes the stage; only attempt names up to the ledger's current
  attempt belong to a unit recovering a lost acknowledgement.
- **Freeze:** new submissions stop, but polling and charge/receipt collection for
  existing jobs continue read-only.

## 5. Integrated Local policy

The monitor consumes a `StageManifest`; Local's independent policy lives in
`r1/batch/policy.py` (moved out of `r1/c3` by `local/20261213-12`). A replacement
`StageManifest` must supply `Root.script_index`, `Root.script_sha256` and, when
`command[0]` is a path, a non-empty `Root.executable_sha256`. The monitor passes
them to the adapter, which refuses to launch without them.

Compute's `ledger.jsonl` is the only durable ledger. Local's reference
`BatchLedger` remains available for synthetic policy tests, but the integrated
path never writes it. `r1.batch.policy.project_compute_manifest` is Local's
tested generator entry point; it parses the accepted Local manifest and delegates
to the agreed projection. Local identifiers are ASCII-only, so Unicode
confusables cannot bypass the one-shot exclusions.

## 6. v1.1 integration additions (`compute/20261213-12`)

These are additive; a v1 manifest without them still validates.  The integration
rule is **one Compute unit = one Local root**, never one unit per child.

| Field | Meaning |
|---|---|
| `pins` | The accepted Local `pins` object, carried verbatim into every Local receipt. |
| `roots[].local` | The accepted Local root verbatim (`root_id`, `task`, `children`, `seeds`, `arms`, `budgets`, `audit_policy`). Its presence makes the root *Local-carried*: the driver must write `local_receipt.json`, and the monitor will not verify the unit without Local's validator. |
| `roots[].arms` | The accepted Local root's arm labels.  A multi-arm paired root is counted against every arm for `caps.per_arm`; the unit key still uses the single `arm`. |
| `roots[].worker` | Optional worker identity for `caps.per_worker`. |
| `roots[].tokens`, `roots[].device_hours`, `roots[].money_usd` | Optional per-root counters for the remaining hard caps. |
| `batch.boundaries` | `["task"]`; the mandatory Local task boundary.  Compute's refill never crosses an unclosed batch. |
| `caps.per_arm`, `caps.per_worker` | Object of non-negative integer unit limits. |
| `caps.max_tokens`, `caps.max_device_hours`, `caps.max_money_usd` | Aggregate hard caps in their own units. |
| `stop.liveness_timeout_seconds` | Freeze a running unit whose adapter-reported start age exceeds it.  This is an engineering liveness guard, never a scientific outcome. |
| `accounting.max_charge_age_seconds` | A charge report older than this freezes the unit; a report without `observed_utc` is stale. |
| `accounting.charge_tolerance` | Numeric tolerance for the independent-charge comparison (default `1e-6`). |

The one canonical ledger is Compute's `ledger.jsonl`.  Local's `validate_receipt`
is called with a read-only snapshot projected by `r1.batch.interop.snapshot_for_local`;
there is no second ledger and no Local ledger write.  A Local-carried manifest
(`roots[].local` present) is refused before submission unless the caller injects
Local's validator; the CLI requires `--local-manifest`.  A batch close refuses
any unresolved Local `missingness` code (`unknown_billing`, `unresolved_job`,
`missing_run`), and it requires the preceding batch close.  `r1.batch.interop.close_batch`
seals a `r1.batch.batch-receipt/v1` record with `previous_close_sha256` and
`close_sha256` after a full reconciliation (`jobs`, `leases`, `billing`,
`artifacts` all empty).

The unit driver writes `local_receipt.json` in its attempt directory with:
`status` (optional), `start_hash`, `restore_hash`, `run_ids`, `job_ids`,
`seed_sets`, `checksums`, `resources`, `missingness`, `aa` and
`failure_cause`.  For a stopped attempt it also supplies the ordered subset
`children` (empty when nothing started).  `job_ids` and `run_ids` must have one
entry per receipt child; Compute does not fabricate child identities.  The
wrapper records the sidecar in `status.json`; the monitor supplies `owner`,
`pins`, `children`, `order`, `charges` and the process charge verdict.  A
terminal collect uses the last independent charge sample taken while the child
was alive, because the wrapper has already reaped the PID.

Two adapter-derived stop receipts close the failure paths where no driver can
write the sidecar (review B7/B8).  Both cover zero started children, declare
every unstarted child in `missingness` (code `resolved` when the charge position
reconciles, `unknown_billing` otherwise), carry a `failure_cause` from the
manifest allowlist and are validated by Local's validator before use:

- an infrastructure terminal with no `local_receipt.json` gets a synthesized
  `infrastructure_stop` receipt from the adapter's terminal evidence;
- a positively absent lost-ack attempt gets the same receipt with
  `failure_cause: infrastructure_lost_ack`, `positive_absence: true`, zero
  charge and `charges_reconciled: true`, so a successful retry closes with
  attempt sequence `[1, 2]`.

## 7. Local integration additions (`local/20261213-12`)

- `r1.batch.policy.retry_decision` is the single retry decision point. It returns
  `ALLOW`, `HOLD` (an earlier roster root has no first-attempt receipt; no halt),
  or `DENY` (stop). Compute calls it for every Local-carried root before recording
  a retry. A known adjacent two-root infrastructure streak is evaluated before the
  gap result.
- The reference `BatchLedger` uses one deterministic owner per stage
  (`local-<stage_digest[:16]>`). Its halt records are stage-scoped; a halt in one
  stage does not block another stage in the same file.
- An `empty` Paper C Q2 receipt may carry an additive `reference_run` object:
  `{run_id, job_id, resources, actual_charge}`. Top-level branch resources and
  charge remain zero. Local's accounting, duplicate-ID checks and batch-close
  validation include the reference run.
- `r1.batch.policy.map_compute_status` owns the Compute→Local status mapping,
  including driver-declared `empty` and adapter-verified infrastructure stops.
- `r1.batch.policy.build_batch_close` and `validate_batch_close` own Local's
  hash-linked close payload. Compute's `interop.close_batch` calls the builder for
  Local-carried batches and records it in the one Compute ledger.
- Driver-declared Local statuses must match adapter process truth. `empty` and
  `complete` require `done/0`; `scientific_failure` and `policy_stop` require a
  non-infrastructure failure; `infrastructure_stop` requires an adapter-reported
  infrastructure reason. Contradictions freeze before verification or close.
- Local run/job-ID uniqueness is stage-wide, includes `reference_run` IDs, and is
  checked before a receipt is verified or recorded as scientific.
- Local `accounting.caps` are checked against the canonical snapshot plus the
  proposed root reservation before every dispatch, including retries.
- Compute command validation rejects non-ASCII text and scans every non-path
  argument for excluded operation names; path checks remain literal, resolved and
  basename-aware.
- Before the first stage event or submission, Compute cross-checks the complete
  Local manifest against the projection: identity, pins, authorization
  note/hash/row, ordered roots and local payloads, arm rosters, batch policy and
  retry policy.
- A Local accounting-cap refusal is a durable STOP, not a skippable blockage; the
  monitor does not advance to a later root.
- Local's close builder validates the predecessor close digest and supports both
  Compute close records and the reference ledger's string batch key.
