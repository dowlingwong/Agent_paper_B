# Local/Compute batch schema handshake

**Task:** `local/20261213-02`, paired with `compute/20261213-02` at
`21a47d9e57a950e120a118b487a4549dbbe65db3` and interchange schema
`docs/r1/reports/batch_adapter_20261213/SCHEMA.md` (sha256
`3b736c742a65fc58df6dad1c265fc77cababeed6060f4e05186b6328a73a085d`).

This is an engineering agreement, not a stage authorization. Neither branch enables production.

## 1. Two levels, one approved roster

The Local manifest is the scientific admission contract: it binds the approved note/row, roles,
code/environment/launcher pins, ordered roots and child arms/caps/actions/repeats/seeds, audit policy,
batch boundaries, retry permission, terminal statuses and accounting formulas. The Compute manifest is
the host-execution projection of that same roster: it binds the authorization, host roots, one
stage-local command per execution unit, script/executable digests, device/disk reservations and host caps.

The coordinator must derive the Compute manifest from the accepted Local manifest without changing root
order, child assignments, seeds, caps, retry permission or stop conditions. The Compute `Root` fields
`script_index`, `script_sha256` and, for a path-valued executable, `executable_sha256` are mandatory.
No scheduler path may be generated for a protected stage. Local and Compute both cap concurrency at 2;
Local additionally refuses `concurrency > batch.size`. The ordered Local roster is split at every task
boundary before projection because Compute's manifest has no `batch.boundaries` field.

| Local field | Compute field / rule |
|---|---|
| `stage_id`, `stage_digest` | same identifiers; Compute also binds `body_digest` |
| `scope.approved_note_path`, `scope.approved_note_sha256`, `scope.authorization_row` | `authorization.note_path`, `authorization.note_sha256`, `authorization.authorized=true`, `authorization.scope` |
| `pins.paper_commit`, `harness_commit`, `environment_sha256`, `launcher_sha256` | expected pins carried into unit status/receipt; code and environment remain Local-approved |
| ordered `roots[].children` | ordered Compute roots, one execution command per child; stable key `(stage digest, task, root id, arm, cap, action, repeat, seed)` |
| `batch.size`, `batch.boundaries`, `batch.concurrency` | `batch.size`, `batch.concurrency`; Local requires `concurrency <= size` and a mandatory `task` boundary. Compute has no boundaries field, so the projection must emit separate ordered task-split batches and must not merge across tasks. |
| `retry.permission`, `max_attempts`, `distinct_root_streak` | `retry.max_per_unit = max_attempts - 1`, `retry.streak_limit = distinct_root_streak`; Local fixes the streak at exactly 2, matching Compute's maximum. |
| `retry.allowlist`, `stop_conditions` | the same six Compute `infrastructure_*` reason names and the `stop` block; Local refuses arbitrary causes, operator errors and refused invocations. |
| `budgets`, `accounting.formulas/caps` | host `caps`, per-root device/disk/money reservations and independent charge reconciliation. Local requires one currency per stage; Compute's current `money_cny` projection supports CNY only, so any other currency needs a separately reviewed conversion/adapter and is not silently projected. |
| `audit_policy` | unchanged in the unit receipt; Compute must not mark a paired root verified without the required A/A and audit seeds |

## 2. Ledger and receipt agreement

Both units implement the same invariants: append-and-fsync before submission, one fenced writer,
idempotent replay, conflict halt, durable attempt identity, unique run/job IDs, explicit missingness,
charge reconciliation, one allowlisted infrastructure retry and the two-distinct-root streak.

Their current physical schemas are deliberately not interchangeable:

- Local: `r1_batch_manifest/v1`, `r1_batch_ledger/v1`, `r1_batch_receipt/v1` in `r1/batch/policy.py` (moved from `r1/c3/batch.py` by `local/20261213-12`).
- Compute: `r1.batch.stage/v1`, `r1.batch.ledger/v1`, `r1.batch.status/v1`, `r1.batch.receipt/v1` in `r1/batch/`.

**Production integration decision still required:** the coordinator must select one canonical durable
ledger and route the other implementation through it. The recommended canonical ledger is Compute's
event log because it already records scheduler submission, orphan/lost-ack recovery and writer takeover;
Local's `validate_receipt` then independently checks the completed unit, while Local's `BatchLedger`
remains the synthetic reference/test implementation. The two ledger directories must never be used as
if they were the same file format. This integration is a separate coordinator card and a precondition
for enabling any production stage.

Receipt mapping for that integration:

| Local receipt | Compute receipt/status |
|---|---|
| `owner` | ownership `token` |
| `job_ids` | `remote_name` / scheduler job ID |
| `run_ids` | artifact/run IDs |
| child key | `unit_key` |
| `attempt` | `attempt` and `aNN` remote suffix |
| `children`, `order`, `seed_sets`, `checksums` | expected unit children, seed assignment and artifact hashes |
| `resources`, `charges` | `gpu_hours`, `cpu_hours`, `money_cny`, wall seconds and independent charge verdict |
| `missingness`, `failure_cause`, `charges_reconciled` | infrastructure reason, unknown/unverified charge and freeze/retry decision |
| `close_sha256`, `previous_close_sha256`, ordered `receipt_sha256` | hash-linked batch receipt and previous receipt hash |

Status mapping: Local `complete` → Compute `done` then `verified`; `scientific_failure` → retained
`failed` with no retry; `empty` → verified empty-root receipt with zero branch resources;
`infrastructure_stop` → retry-pending only when all policy conditions pass; `policy_stop` → stopped and
frozen. A partial Local stop preserves completed children and accounts for every unstarted child.

## 3. Acceptance boundary

Local accepts this Compute schema as the execution projection and asks the coordinator to preserve the
mapping above in the integration card. Local does not claim that the two current ledger implementations
are already interoperable, and it does not authorize a scheduler, host, evidence input or production
stage.
