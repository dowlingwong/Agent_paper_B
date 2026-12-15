# Independent review round 13 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `origin/local-20261215-02-d3c-production-driver`
- **Target tip:** `c65d43e0fd39702f7771df72edfdbd503fcc1e0e`
- **Target tree:** `9e3cea9055f46a8357c98fa2136bfb62e53840e8` (verified)
- **Parent:** `bd38a5cef6a1986749e33da046dfb56b538a7983` (tree `02843d9d136d768bf6261ea47d0ab2b9d65e255c`)
- **Base main:** `25c9355c9397dbaee27ee41f5073632fd9524faf`
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r13` at
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/review-20261215-02-d3c-production-driver-r13`
  (starts at `c65d43e0f`; this review adds only this document)
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** coordinator card `origin/coord/coordinator:tasks/local/20261215-02-d3c-production-driver.md`
  (especially the 15 Dec ~16:10 addendum); `origin/coord/writer:reports/20261215-01-r6-integration.md` (argument-conflict probes);
  unsigned R6 `0b4afea59c770d88abaa4b8927d52a79ca612c39:docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R6.md`
  §§8.3, 8.4, 8.5; R12 review `origin/review-20261215-02-d3c-production-driver-r12:docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R12_20261215.md`;
  `origin/coord/coordinator:STATE.md`; and the full diff `bd38a5cef..c65d43e0f`.
  **No code under review was modified; the delivery worktree `.scratch/d3c-production-argfix-20261215`, the assigned dirty
  worktree, and all hosts/leases/credentials were left untouched.**

## Files and hashes at the target tip

| File | SHA-256 at `c65d43e0f` | Change vs `bd38a5cef` |
|---|---|---|
| `r1/c3/d3c_production.py` | `e5df28b2693533256e3336501411a6b5f133a4dc6aaf81ea4ecb1c479f573b3b` | modified |
| `r1/tests/test_d3c_production.py` | `2b7525eda04f9b3a5ada8169fad3caf23dc4ea4ec37640d9b77b5b06ef201705` | modified |
| `r1/tests/test_d3c_production_wrapper.py` | `4bc62eff32d7a7de65647f4f5af2b5b93d74e863799ea26d73e8c40caee3351e` | modified |
| `tools/d3c_production_wrapper.py` | `560270c300209e809497c47fe60f142ce49ca9c6506edd2d53df023f095b37e7` | modified |
| `tools/d3c_proposer_heartbeat.py` | `b9c950f11292be8a56d94a981a23d2097bf3fe03f445ee4294dd5bcaffb99876` | docstring only |
| `tools/d3c_proposer_release_watchdog.py` | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` | unchanged |
| `r1/tests/test_d3c_proposer_release_watchdog.py` | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` | unchanged |
| `r1/c3/d3c_audit.py` | `dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e` | unchanged |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` | unchanged |
| `r1/c3/d3c_smoke.py` | `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` | unchanged |
| `docs/r1/PLAN.md` | `ee2f4fb4507dd0c8c952db8964a61ea84dd0acbf896312f013d11f550f5fdb17` | unchanged |

## Scope / diff checks

- `git diff --name-status bd38a5cef c65d43e0f` shows exactly the five intended files:
  `r1/c3/d3c_production.py`, `r1/tests/test_d3c_production.py`, `r1/tests/test_d3c_production_wrapper.py`,
  `tools/d3c_production_wrapper.py`, `tools/d3c_proposer_heartbeat.py`.
  `git diff --check` is clean. `ast.parse` + `compile` pass for all five files.
- No pinned paper/driver/runtime path changed. The watchdog tool, watchdog tests, `d3c_audit.py`, `d3c_runner.py`,
  `d3c_smoke.py` and `docs/r1/PLAN.md` are byte-identical to `bd38a5cef`; the watchdog/wrapper/heartbeat hashes
  match the R12/Writer bindings (wrapper and heartbeat changed here only as shown above). No hard-coded 40/64-hex
  commit or digest literal was added; `grep` of added lines found none.
- No launch, lease, model, host, label or protected-partition read was added. New tests use only synthetic local
  fixtures, temp trees, dummy files and dummy processes. No credential contents are read or logged; the only
  credential-path handling added is mode/symlink/path-kind checking (see minor m2 for one ordering edge on a
  malformed runtime).
- Schemas are additive: `argv_argument_kinds` is added to the runtime and required by `REQUIRED_RUNTIME`;
  `failed_unit_id` is an internal `attempt_info` field; STOP gains top-level cumulative `co_tenancy` alongside
  `partial_co_tenancy`; summary already had `co_tenancy` (now cumulative). Existing summary/analysis/STOP keys
  remain compatible. Runtimes from before this change fail closed on the missing `argv_argument_kinds` field;
  launch materials must add it (see caveats).

## Focused test lane

Ran exactly as specified in the clean review worktree:

```
cd /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/review-20261215-02-d3c-production-driver-r13
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
-m pytest -q -p no:cacheprovider -rs \
r1/tests/test_d3c_production.py r1/tests/test_d3c_production_wrapper.py \
r1/tests/test_d3c_proposer_release_watchdog.py r1/tests/test_d3c_audit.py \
r1/tests/test_d3c_final_fixture_receipt.py
```

→ **75 passed, 0 skipped, 0 failed in 174.81 s (exit 0)**. The 4-test increase vs R12's 71 is the new
full-argument rehearsal, audit-validator, STOP-slice/state-required, and second-loss tests. The matched full
`r1/tests` suite and host Gate A were **not** run by this review (Local is running matched separately).

## Synthetic probes (outside the branch, `/tmp/r13-probes/probe_args.py`)

Small read-only probes against the review worktree confirmed:

- Complete full production vectors (all declared kinds) pass `validate_production_launch`/`walk_production_paths`;
  valid full walk hashes 49 files and **never** hashes the wrapper/watchdog token paths.
- Substitutions tested by the committed rehearsal fail closed (endpoint, fresh root existing/absent parent,
  missing dir, token mode 0644, token in `argv_file_pins`, bad pin, bad binding digest, swapped digest placeholder).
- Edge probes for findings m1–m4 below: shortened vectors with only two file args are accepted; an illegal
  `argv_file_pins` token entry is hashed once before rejection; swapped pid/identity placeholders and a relative
  `launch_material` path are accepted; STOP-slice/validator records missing `errors` or `run_id` are accepted.

## Requirement-by-requirement verification

### 1. Argument validation by declared kind — PASS (with minor hardening m1–m3)

- `runtime.argv_argument_kinds` must exist, cover exactly the pinned roles, and align one-to-one with
  `pinned_argv`; every kind must be in the declared set. `required roles` (`sidecar`, `wrapper`, `watchdog`,
  `heartbeat`) and `sidecar_command == pinned_argv.sidecar` remain enforced. `_validate_argv_flag_kinds`
  requires every present flag to be declared for its role with kind `literal` and requires its value token to
  match the declared kind; the `--` separator must be `literal`.
- `file`: absolute, existing regular file, must be in `argv_file_pins`, pin digest valid and matching; every
  `argv_file_pins` entry must be referenced by a file argument (unreferenced pins STOP). Symbolic links are
  hashed as files (only private tokens explicitly forbid symlinks); hashes are immutable.
- `dir`: absolute, existing directory, must not be in `argv_file_pins`.
- `url`: `_normalise_endpoint` parses http(s), rejects missing host, credentials, query, fragment, invalid port,
  and compares after trailing-slash normalisation. Wrapper `--watchdog-url` and heartbeat `--url` must equal the
  declared `watchdog.base_url`; any other `url` token must be one of the declared watchdog/sidecar/proposer
  endpoints.
- `fresh_root`: absolute, must not exist (including broken symlink), parent must be an existing directory,
  resolved path must equal both the signed binding's `launch_id_and_fresh_attempt_root` and the launch
  `--out-root`. Existing run root check remains in `run_production`.
- `launch_material`: must correspond to a declared flag (`--note`, `--binding`, `--launch`, `--runtime`), must not
  be self-pinned in `argv_file_pins`, must resolve to the externally supplied bound path, and its content hash
  must equal the externally supplied digest. Digest placeholders `{note_sha256}` / `{binding_sha256}` are required
  for `--note-sha256` / `--binding-sha256` and require the corresponding bound material; no digest is read from
  the runtime or a self-referential pin, so there is no circular digest. `run_production` supplies
  note/binding/launch/runtime paths and hashes from loaded, hash-verified files; callers that omit the external
  context fail closed with "lacks bound path context".
- `private_token`: absolute regular non-symlink file, no group/other permission bits (mode-0600 requirement),
  never allowed in `argv_file_pins`, wrapper and heartbeat token-file paths must agree; token contents are not
  read or logged in a valid runtime.
- `pid_placeholder` / `identity_placeholder`: values must come from the declared placeholder sets
  (`{wrapper_pid}`, `{driver_pid}`, `{wrapper_identity}`, `{driver_identity}`).
- `literal`: non-empty, no whitespace, slash or backslash, not an http(s) URL; `--token-env` in the wrapper must
  equal the watchdog `token_env`.

### 2. Full synthetic rehearsal with the production argument list — PASS

- `_enable_full_production_argv` installs the complete R6 template vectors for wrapper (including `--` and all
  driver arguments), heartbeat (all pids/identities), watchdog (proposer-dir/lease/bind/port/markers) and
  sidecar, with matching `argv_argument_kinds`, 0600 private tokens, pins and a fresh output root.
- The helper is used by the existing full 144-campaign `run_production` loop test (so the complete production
  vectors are exercised end-to-end through `run_production`) and by
  `test_production_full_argument_rehearsal_all_kinds_and_substitutions`, which asserts the checked kinds set,
  complete vectors pass `validate_production_launch`/`walk_production_paths`, and mutations fail closed.
- This closes the Writer argument-conflict blocker: URLs, directories, fresh root, private tokens, launch
  materials and placeholders are no longer required to be existing hashed files, and complete arguments pass.

### 3. R12 minors and residual R11 items — all addressed

- **R12 m1 (prior `audit_monitoring`): PASS.** `_validate_prior_attempts_data` now requires the field to be a
  bool and `True`; missing, malformed or false STOPs with "not audit-monitored; recovery is refused". New test
  copies a sealed STOP, removes the flag, re-seals and asserts STOP. Prior audit reconciliation now runs
  unconditionally for prior attempts.
- **R12 m2 (`validate_audit_co_tenancy`): PASS.** Requires `run_card_to_itself` bool matching raw samples;
  requires every `audit_seed` to be a concrete int in the expected seed set; rejects all-`None` seed lists;
  requires start sample 1 / end sample = `samples` and cross-checks both observation `foreign_count`s against the
  raw foreign-sample counts; rejects duplicate/out-of-range raw sample indices; retains 10/20 physical-count,
  unique run-id, flag-reset and seed-count reconciliation. Tests added for missing run flag, `None` seeds, bad
  start observation and duplicate sample.
- **R12 m3 (STOP audit slice): PASS (with minor m4 hardening note).** `inspect_stop_audit_slice` now checks record
  identity, monitor errors, raw foreign samples consistency, `foreign_seen`, run/cumulative card flags,
  observation counts and audit seed; on any failure the STOP handler marks the interrupted unit
  `card_to_itself=false` with a reason instead of exclusive. Shared-card STOP slice also carries `audit_foreign`
  into the fail-closed resolver. New unit test covers clean, monitor-error, missing-seed and shared records.
  Non-executed proposal monitor errors now also STOP in `TimedRunner.run`'s `record is None` branch.
- **R12 m4 (`_MonitoredAuditRunner` state): PASS.** Constructor requires a dict `campaign_state` and raises
  `ProductionStop` when absent/malformed; the latent default-exclusive fallback was removed. Test covers direct
  `campaign_state=None`.
- **R11 wrapper strict RELEASED proof: PASS.** `_request_release` rejects non-object JSON (list/null/string/etc.)
  with a structured `release_not_released`/`malformed_body` alert; success now requires `lease_lock_free is True`,
  `remaining_pids == []`, `errors == []` (all fields present with exact values). Tests added for `[]`, missing
  fields and `errors=None`.
- **Cumulative top-level `co_tenancy`: PASS.** Recovery imports prior completed campaigns' admission
  `co_tenancy` rows into `prior_completed_co_tenancy` and emits `prior_completed_co_tenancy + current factory
  records` in both summary and STOP top-level `co_tenancy`, retaining `partial_co_tenancy` for the current unit.
  Tests assert recovery STOP `partial_co_tenancy == []` and cumulative STOP/summary counts equal the admissions
  totals.
- **Second-loss-same-unit manual recovery gate: PASS.** `run_production` refuses a recovery attempt when the
  latest prior STOP's `failed_unit_id` also appears in an earlier prior attempt; `plan_recovery` also returns
  STOP when the current attempt is the second loss on the same unit. Test asserts the refusal happens before
  creating the output root.
- **Nonexecuted monitor errors STOP: PASS.** Verified above in the `record is None` branch.
- **Heartbeat docstring: PASS.** Updated docstring describes the wrapper/driver process-identity checks and the
  stops on identity change; code unchanged.

### 4. Regressions / fail-closed review — PASS

- Existing exclusive/shared audit classification, recovery immutability, sharing-flag fail-closed resolution,
  roster/attestation/no-read-timeout/cgroup/admission/sigma/Gate A stub behavior are unchanged apart from the
  targeted additions; the focused 75-test lane passes with no skips.
- The wrapper non-object JSON handling catches `Mapping` (dict) after `json.loads`; invalid UTF-8 is replaced
  before parsing; missing/empty proof fields fail closed.
- No new host/launch/lease/model/protected reads or hard-coded pins were introduced.

## Findings

### Blocking findings

None.

### Major findings

None.

### Minor findings

- **m1 (new, argument-vector completeness).** `validate_argv_binding` / `_validate_argv_flag_kinds` validate
  only the tokens present and do not require the full per-role production flag set or reject extra bare
  positional tokens. Probe: stripping wrapper/watchdog/heartbeat to their two file tokens (with matching
  `argv_argument_kinds` and referenced pins) is **accepted** by `walk_production_paths`; appending an extra bare
  literal token is also accepted. The old two-token `_world` fixture still passes full
  `validate_production_launch`/`run_production`; only the new full-vector tests exercise all flags. This is
  non-blocking for the 16:10 card as written (by-kind validation and full synthetic rehearsal are present) and
  missing required flags fail closed at wrapper/watchdog/sender argparse startup, but R6 §8.3 says "A shortened
  vector cannot pass this check." Recommend declaring required flag sets per role and rejecting extra positional
  tokens before Gate A.
- **m2 (new, token-never-hashed ordering on malformed input).** `walk_production_paths` hashes every entry in
  `argv_file_pins` before `_validate_argv_arguments` rejects a `private_token` path listed there. Probe added the
  token path with its real digest to `argv_file_pins`: `ProductionStop` "must never be hashed in argv_file_pins"
  was raised, but `_sha_file` was called once on the token path first. In a valid full production runtime the
  token path is never hashed (probe: 0 token hashes among 49 files). Recommend pre-scanning `argv_file_pins`
  against private-token paths before hashing so "never hashed" holds even for invalid runtimes.
- **m3 (new, placeholder/absolute-path hardening).** `_validate_argv_arguments` enforces exact flag→placeholder
  mapping for digest placeholders but only checks pid/identity values against the shared placeholder set: probe
  accepted `--wrapper-pid {driver_pid}` and `--wrapper-identity {driver_identity}` (and swapped driver ones).
  It also accepts a relative `launch_material` path if it resolves to the bound path from the current working
  directory (probe accepted `--note note.md` with cwd at the material directory), whereas R6 says paths should be
  absolute. Both are validation gaps only; actual substitution/identity mismatches fail closed at runtime.
  Recommend mapping each pid/identity flag to its exact placeholder and requiring `Path(arg).is_absolute()` for
  `launch_material` (and optionally stricter URL path/whitespace handling in `_normalise_endpoint`; endpoint
  identity still matches the declared service).
- **m4 (new, audit-record strictness edge).** `inspect_stop_audit_slice` and `validate_audit_co_tenancy` check
  `if record.get("errors")` rather than requiring `errors` to be a list, and the STOP-slice helper does not
  validate `run_id` presence/non-emptiness/uniqueness. Probe accepted a STOP record with `errors` removed, with
  `errors=""`, and with `run_id` removed; `validate_audit_co_tenancy` accepted a completed record with `errors`
  removed. Production monitors always include these fields, and the core R12 m3 monitor-error/flag/sample/seed
  STOP behavior is fixed, so this is hardening/consistency only. Recommend sharing record validation between
  the STOP slice and the completed-campaign validator.

## Residual caveats / follow-ups outside this commit

- This review ran the focused lane (75 passed, 0 skipped) only. Local/the coordinator must run the matched full
  `r1/tests` suite at the accepted tip and report zero new FAILED/ERROR IDs and no required skip.
- The runtime schema string remains `d3c_t1_descriptive_runtime/v1` while `argv_argument_kinds` is now required;
  launch materials/binders must include the new field. Old runtimes fail closed (no production attempt existed
  before this line).
- R6 §8.5 lists additional integrated-review conditions outside the 16:10 local card (e.g. exact `max_tokens ==
  4096` proposer enforcement — the current runtime check still accepts any positive integer; imported worker
  record/admission reconciliation across attempts; separate Gate A interruption/release rehearsals). They remain
  open for integrated Tier E and were not treated as blockers for this continuation.
- Host Gate A and live release rehearsal were not run: measured ≤60 s release after SIGKILL-wrapper/driver-loss/
  stalled-client/failed-release, clock-driven validity, attestation boundaries, call-80 sidecar peak, Breakout
  no-data/scope/fork-join, 3×4 stub rehearsal through C6, and the R5 §6.2 sensitivity estimator/pre-signature
  items remain before signature. TASL hosts/leases/labels/credentials were untouched by this review.
