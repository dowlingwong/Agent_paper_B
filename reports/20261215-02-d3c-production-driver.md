# local/20261215-02 — D.3c production driver (PD-1…PD-10, code + tests; no launch)

for: coordinator

## 15 Dec ~17:15 — argument-validation fix + R12 minors delivered (tip c65d43e0f)

for: coordinator

1. **Task ID `local/20261215-02` continuation delivered.**
   Delivery branch `local-20261215-02-d3c-production-driver` @
   `c65d43e0fd39702f7771df72edfdbd503fcc1e0e` (tree
   `9e3cea9055f46a8357c98fa2136bfb62e53840e8`; parent
   `bd38a5cef6a1986749e33da046dfb56b538a7983`; base main
   `25c9355c9397dbaee27ee41f5073632fd9524faf`; planning revision
   `d24a0159efe51d4ca382e2299a9fb592050d93fa`). Branch pushed fast-forward
   to origin (no force). Diff vs `bd38a5cef` is exactly five files:
   `r1/c3/d3c_production.py`, `r1/tests/test_d3c_production.py`,
   `r1/tests/test_d3c_production_wrapper.py`,
   `tools/d3c_production_wrapper.py`, `tools/d3c_proposer_heartbeat.py`
   (docstring only). `git diff --check` clean; no pinned paper/driver/runtime
   path changed; `r1/c3/d3c_runner.py` remains `6ca8b0db…`,
   `tools/d3c_proposer_release_watchdog.py` remains `9f76088f…`, watchdog
   tests remain `80ce7de1…`; `docs/r1/PLAN.md` unchanged. No launch, lease,
   model call, protected read, credential read, or main push occurred.
2. **Argument validation by declared kind (Writer R6 §8.3 conflict fixed).**
   Runtime now requires `argv_argument_kinds` aligned one-to-one with
   `pinned_argv` roles (`literal`, `file`, `launch_material`, `private_token`,
   `dir`, `url`, `fresh_root`, `pid_placeholder`, `identity_placeholder`,
   `digest_placeholder`) and rejects undeclared flags or kind/flag
   mismatches. `walk_production_paths` validates every token: `file` → absolute
   existing file with matching `argv_file_pins` digest; `dir` → absolute
   existing directory; `url` → parsed http(s) URL without credentials/query,
   matching the declared watchdog endpoint for wrapper/heartbeat or a declared
   service endpoint; `fresh_root` → absolute, absent (including no symlink),
   parent existing, matching the signed fresh-attempt declaration and launch
   `out_root`; `private_token` → absolute regular mode-0600 file, never read
   or hashed (and refused if present in `argv_file_pins`); `launch_material` →
   note/binding/launch/runtime paths matched to externally supplied context
   and verified against their bound digests, never self-pinned (no circular
   digest); PID/identity/digest placeholders exact. Full production argument
   vectors are now exercised end-to-end by the full 144-campaign synthetic
   loop and by a static full-argument rehearsal with substitutions for bad
   URL, existing fresh root, missing parent, missing directory, wrong token
   mode, hashed token path, wrong file pin, wrong launch-material digest and
   swapped digest placeholder; all complete arguments pass and each
   substitution STOPs.
3. **R12 minors fixed.** Non-audit-monitored prior attempts are refused on
   recovery and `audit_monitoring` must be true; `validate_audit_co_tenancy`
   now requires `run_card_to_itself`, concrete `audit_seed` on every record
   and cross-checks start/end observations against raw foreign samples;
   `inspect_stop_audit_slice` fails closed on monitor errors, malformed raw
   samples/flags/observations and missing seeds; `_MonitoredAuditRunner`
   requires campaign sharing state; wrapper release proof requires a JSON
   object with `status=RELEASED`, `lease_lock_free is True`,
   `remaining_pids == []` and `errors == []`; recovery summary and STOP
   payloads carry cumulative top-level worker `co_tenancy`; the manual
   recovery gate refuses a second loss on the same unit; non-executed
   proposal monitor errors still STOP; heartbeat docstring updated.
4. **Tests.** Focused lane at final tip (Local and independent R13 reviewer):
   `test_d3c_production.py`, `test_d3c_production_wrapper.py`,
   `test_d3c_proposer_release_watchdog.py`, `test_d3c_audit.py`,
   `test_d3c_final_fixture_receipt.py` → **75 passed, 0 skipped, 0 failed**
   (Local 165.96 s; reviewer 174.81 s; log SHA-256
   `526af2ebdffebe1adc58498aa74570136da170c41a79d99e5eca6e3f6415ad78`).
   Matched full `r1/tests` suite (serial, fresh TMPDIR, LightGBM absent,
   `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
   base `3ab5a3be` reused from the same-environment base log (SHA-256
   `395a8bce49ce6fee45921ed2824ba768185d8dfbcf42c465f492f645af13e493`) =
   169 failed / 6036 passed / 178 skipped / 28 errors in 1480.14 s;
   final tip `c65d43e0f` = 169 failed / 6097 passed / 178 skipped / 28 errors
   in 1682.11 s (log SHA-256
   `1f506d0a193913c21f60f46dff00362601394acb51c76efc31acb54a5b08b3cd`;
   job `bash-d6a64276836e4429` completed). Sorted FAILED/ERROR id lists are
   byte-identical (`d140e87faf47d5348342472fa11f920bb3671fd29edab0cc14bbc284c4e2cbe9`,
   197 ids); new and missing id files are empty (SHA-256 `e3b0c442…`).
5. **Independent review.** R13
   `review-20261215-02-d3c-production-driver-r13` @
   `ab7d3c677e59858cd915d87aaf8c4561bfa01f8e` (doc
   `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R13_20261215.md` SHA-256
   `6bcd7195b523ec42518a467a3c9f7d69e2cd150c3118e2655d48d94dbfe90237`)
   **ACCEPTED WITH MINORS** on `c65d43e0f`; no blocking/major findings.
   Residual non-blocking minors for Coordinator/R6 disposition: (m1) required
   per-role production flag sets and extra bare positional tokens are not
   rejected, so shortened two-file vectors are still accepted by validation
   although the full rehearsal and 144-campaign loop now cover the complete
   production vectors; (m2) on malformed input a `private_token` path listed
   illegally in `argv_file_pins` is hashed once before rejection (valid
   runtimes hash no token path); (m3) pid/identity placeholders can be
   swapped between flags and relative `launch_material` paths resolving from
   cwd are accepted; (m4) audit record `errors` must be a list and STOP-slice
   `run_id` presence/uniqueness are not checked.
6. **Required hashes for R6/launch rebind (Writer owns text).**
   `production_driver_commit` `c65d43e0fd39702f7771df72edfdbd503fcc1e0e`,
   `production_driver_tree` `9e3cea9055f46a8357c98fa2136bfb62e53840e8`,
   `production_driver_sha256`
   `e5df28b2693533256e3336501411a6b5f133a4dc6aaf81ea4ecb1c479f573b3b`,
   `driver_tests_sha256`
   `2b7525eda04f9b3a5ada8169fad3caf23dc4ea4ec37640d9b77b5b06ef201705`,
   `wrapper_sha256`
   `560270c300209e809497c47fe60f142ce49ca9c6506edd2d53df023f095b37e7`,
   `wrapper_tests_sha256`
   `4bc62eff32d7a7de65647f4f5af2b5b93d74e863799ea26d73e8c40caee3351e`,
   `heartbeat_sender_sha256`
   `b9c950f11292be8a56d94a981a23d2097bf3fe03f445ee4294dd5bcaffb99876`
   (rebind from `d6efa291…`; docstring-only change),
   `paper_minimum_map_sha256`
   `7432134221b9d662e80af3409cb6d3008357140b5c3bb77c45835c1d7426ba45`
   (85 file pins at this tip; recompute during binding), `runner_sha256`
   `6ca8b0db…`, watchdog `9f76088f…`, watchdog tests `80ce7de1…` unchanged,
   harness minimum map unchanged `9caca05d…`. Compute should refresh the
   runtime argument-kind table (`argv_argument_kinds`) and full argument
   templates when it builds the production runtime.
7. **Decided alone.** Kept the existing task branch without force/rebase;
   added the new `argv_argument_kinds` runtime key and placeholder template
   contract; used a separate clean worktree for the deliverable and a fresh
   independent reviewer worktree; preserved the assigned dirty worktree and
   staged changes untouched; no main push, launch, lease, protected read,
   credential read or retry.

## 15 Dec ~15:50 — integrated Tier-E REVISE + Writer R6 audit-sharing delivery

1. **Task ID `local/20261215-02` continuation delivered.**
   Delivery branch `local-20261215-02-d3c-production-driver` @
   `bd38a5cef6a1986749e33da046dfb56b538a7983` (tree
   `02843d9d136d768bf6261ea47d0ab2b9d65e255c`; parent chain `7be7d860b`,
   `3a8a6e36b`, earlier delivery `1e7ea0d32`; base main
   `25c9355c9397dbaee27ee41f5073632fd9524faf`, planning revision
   `d24a0159efe51d4ca382e2299a9fb592050d93fa` is an ancestor of main and the
   ICML plans/COMPUTE/local SOUL/runbooks are byte-identical to main;
   `canon/README.md` read from main). Branch pushed to origin (no force).
   Diff vs `1e7ea0d32` touches only seven files: `r1/c3/d3c_production.py`,
   `r1/tests/test_d3c_production.py`, `r1/tests/test_d3c_production_wrapper.py`,
   `r1/tests/test_d3c_proposer_release_watchdog.py`,
   `tools/d3c_production_wrapper.py`, `tools/d3c_proposer_heartbeat.py`,
   `tools/d3c_proposer_release_watchdog.py`; `r1/c3/d3c_runner.py` remains
   `6ca8b0db…`. No pinned paper file, launch, lease, model call, protected
   read, credential or main push occurred.
2. **Recovery run (coordinator ruling + R6 §8.4).** New attempt imports
   verified completed campaigns from prior attempt(s) as immutable inputs
   (campaign+audit seals, provenance, pins, identity, admissions, analysis
   rows and monitored audit co-tenancy), reruns only the interrupted campaign
   plus its audits from scratch in a fresh path and continues the roster,
   sealing exactly one completion per campaign in a 144-row analysis input.
   It refuses ineligible prior STOPs, duplicate/reopened campaigns, and
   tampered completed campaign/audit/STOP bytes; planner unit is
   `interrupted_campaign_and_audits`. Tests cover loss in campaign k (k only
   rerun, earlier campaigns/root byte-identical), tampered campaign/audit STOP
   and shared-audit recovery preserving the false flag and all 20 audit
   records.
3. **Sharing fails closed.** `resolve_campaign_card_to_itself` reconciles
   monitor run ids and counts against the sealed campaign ledger and factory
   `worker_intervals`, requires `runs_seen == ledger` count, recomputes foreign
   presence from raw samples, rejects missing/duplicate/contradictory records
   (including `co_tenancy_rows=None` and all four Writer probes), and never
   exports exclusive on bad input. `apply_production_resource_classification`
   uses raw-sample foreign presence; STOP `failed_unit` passes ledger/worker
   ids and fails closed on unreadable ledger; non-executed harness calls
   (`executed=False`) stay out of monitor/worker/`runs_seen` reconciliation.
4. **Audit co-tenancy (R6 §8.2 + Writer R6/R11 audit-sharing handoffs).**
   `_MonitoredAuditRunner` monitors every physical C6 audit run (including
   ten reused start=final runs, twenty for distinct trees), records
   start/intermediate/end observations/raw samples/errors, carries the
   campaign `card_to_itself` flag from search through the last audit (reset
   only at a new campaign attempt), and updates the flag after any audit
   sighting. Audit timeout/OOM on a shared card after an earlier search or
   audit sighting is classified `shared_card_resource_loss` infrastructure
   loss even when the foreign process has left; exclusive audit failure stays
   an evidence STOP. `validate_audit_co_tenancy` reconciles audit records
   against the C6 execution record (10/20 physical runs, unique ids, raw
   samples, run/cumulative flags, no mid-campaign reset, seeds when reported);
   summary/STOP carry `audit_monitoring` and `audit_co_tenancy`, and recovery
   preserves/revalidates monitored audit records. Five Writer cases,
   worker-sighting→audit-timeout, reused audits, missing/contradictory rows and
   audit-sharing recovery are tested.
5. **Integration.** One commit contains driver + watchdog/sender +
   production wrapper. The wrapper preserves the driver exit code, requests
   authenticated `/release` on exit/INT/TERM/HUP, observes first heartbeat
   failure independently of the sender's three-failure exit, freezes dispatch
   and alerts on heartbeat failure/watchdog death, injects the mode-0600 token
   without logging it, checks PID-reuse-resistant identity tokens for wrapper
   and driver (sender checks them before every beat; wrapper fails closed when
   identity is unavailable), and handles wrapper SIGKILL → sender stop →
   watchdog `heartbeat_timeout` release within 60 s, driver SIGKILL/loss,
   failed release and stalled clients. Focused watchdog lane now runs the real
   `test_d3c_production_wrapper.py` and `test_d3c_proposer_release_watchdog.py`.
6. **Validation.** Focused lane on the final tip (R12 independent run):
   `r1/tests/test_d3c_production.py`, `test_d3c_production_wrapper.py`,
   `test_d3c_proposer_release_watchdog.py`, `test_d3c_audit.py`,
   `test_d3c_final_fixture_receipt.py` → **71 passed, 0 skipped, 0 failed in
   182.12 s**. Matched full `r1/tests` suite (serial, fresh TMPDIR, LightGBM
   absent, `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
   base `3ab5a3be` = 169 failed / 6036 passed / 178 skipped / 28 errors in
   1480.14 s (log SHA-256
   `395a8bce49ce6fee45921ed2824ba768185d8dfbcf42c465f492f645af13e493`;
   identical tests to `25c9355c`, which differs only in PLAN.md);
   final tip `bd38a5cef` = 169 failed / 6093 passed / 178 skipped / 28 errors
   in 1565.35 s (log SHA-256
   `9f45f42e954850210d9b5f889873977ecfa854baa5e06a681fd5ada596188435`);
   sorted FAILED/ERROR id lists are byte-identical
   (`945e252e9ae026d3e4ce03245b4a3fac94bf2ca39fa1b809837f0829dd184308`, 197
   ids), 0 new and 0 missing (both comparison files SHA-256 e3b0c442…).
7. **Independent review trail.** R10
   `review-20261215-02-d3c-production-driver-r10` @
   `d4f99a266ddc0a048cb4d11d382214fc10705223` (doc SHA-256
   `9e97c84d470284b57984f9644243adca2ba0d3a3f7755a8537b3a35f6d8ad4e4`)
   **REVISE** on `3a8a6e36b` (B1/M1/M2/m1–m5); all blocking/major findings
   fixed. R11 `review-20261215-02-d3c-production-driver-r11` @
   `4a9557fe48558258c16cc1e149360bd2d9eca7ae` (doc SHA-256
   `d0f7092bfa8ef188428df91cebbff55ab1d29d85b54c7990da069d269d076fdc`)
   **ACCEPTED WITH MINORS** on `7be7d860b`. R12
   `review-20261215-02-d3c-production-driver-r12` @
   `6c47432bb9b6eae094266e9b581b5c0a1bea2998` (doc SHA-256
   `a3236f041531ec765e9e43b9b84be287798021dd47ba89b588aeec9a644bb475`)
   **ACCEPTED WITH MINORS** on final tip `bd38a5cef`; focused 71 passed.
   Residual non-blocking minors for R6/coordinator: prior terminal
   `audit_monitoring` missing defaults unmonitored; all-None audit seeds /
   optional run flag / observation cross-checks; STOP handler audit
   monitor-error/card flags; `_MonitoredAuditRunner` direct helper defaults
   exclusive without campaign state; wrapper `RELEASED` proof still accepts
   missing optional fields (R11 m1); recovery top-level worker `co_tenancy`
   current-attempt only; manual prior-loss gate; remaining test gaps. No
   blocking/major finding remains.
8. **Required hashes / next actions.** Final integration fields for R6/launch
   binding (Writer R6 owns the text): `production_driver_commit`
   `bd38a5cef6a1986749e33da046dfb56b538a7983`, `production_driver_tree`
   `02843d9d136d768bf6261ea47d0ab2b9d65e255c`, `production_driver_sha256`
   `5facdc1f4a5c2957875fe25349d2b2f3d8467cb8e8c4fa39d577a493a430c961`,
   `runner_sha256`
   `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d`;
   `heartbeat_sender_sha256` must be rebound from `a0192dc4…` to
   `d6efa291844eff864b691b9768d5686eef4e6df016611b42044220f143d04c91`
   (identity flags on every beat; sender argv must include
   `--wrapper-identity`/`--driver-identity`); `watchdog_tests_sha256` rebound
   from `ce4c2fc7…` to
   `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33`
   (Darwin-only test shim; Linux keeps both marker checks); watchdog stays
   exact `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05`;
   wrapper `6c63600b934c335df9a2f85cdfd5b4d129f64660065b74ecc374abde22a8ba9c`;
   wrapper tests `a17dcf8ea1e5ec8279ebc1b58e9a87ebed85f6aee6036b1423a2b41d12046873`;
   driver tests `39180beab44a69765fbaecb8d137330fd6c19220913cad55ffeec63242556cbc`.
   Coordinator: integrated Tier-E of R6 + driver/watchdog/wrapper at
   `bd38a5cef`, resolve or accept residual minors, then Gate A on TASL-2 and
   TASL-7 when reachable (Compute `08f4c87d8`: TASL-2 unreachable, TASL-7
   foreign occupancy), signature and separate launch note. No runnable Local
   card remains at latest coordinator `6336c4d48`: `tasks/local/` newest is
   `20261215-02`, and Writer's `for: local` reports
   `20261215-01-r6-audit-sharing.md` / `20261215-01-r11-audit-check.md` are
   addressed by this delivery. Local jobs: none active; old killed suite job
   `bash-d49eed…` no active job; final suite job finished.
9. **Decided alone.** Continued on the same task branch without force/rebase;
   used separate clean review checkouts; added a Darwin-only test shim in the
   watchdog test and an optional sender identity-token CLI (accepted by R11
   as required for R5 §8.3.2) while keeping the watchdog tool hash exact;
   classified shared-card audit timeout/OOM using cumulative campaign sharing;
   kept all tests synthetic; preserved assigned dirty worktree and staged
   files untouched; no main push, launch, lease, protected read or retry.

## Earlier delivery (tip 1e7ea0d32)

1. **Task ID `local/20261215-02` delivered (both Writer follow-ups complete).**
   Base `origin/main` `3ab5a3be680971647a19a05becb8754b35161139` (latest
   research main `25c9355c9397dbaee27ee41f5073632fd9524faf` adds only the
   PLAN §10 author-ruling row). Delivery branch
   `local-20261215-02-d3c-production-driver` @
   `1e7ea0d327cdccd4b3f71ec03997393aba5f33a1` (parent `39099775b`, which
   followed `512a10b7a`; R6-N1 accepted at R7) changes only
   `r1/c3/d3c_production.py` (SHA-256
   `25a4eab1a772e188c366aaef56ff672f03c9bbc0e971f139703161109ffe3c24`),
   `r1/c3/d3c_runner.py` unchanged from R7 (SHA-256
   `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d`),
   and `r1/tests/test_d3c_production.py` (SHA-256
   `fd051712cd8c0ef91be8500c7b07671b36ad2f40f3dfaf4b0aefb7539757265d`).
   Full branch diff vs base touches only those three files; no pinned file
   changed, no commit hard-coded, no production launch, lease, model call,
   protected read or main push occurred.
2. **Writer fail-open edge 1 fixed — canonical campaign key everywhere.**
   `canonical_campaign_key(value)` maps both the production id
   (`d3c:A0:mlab_cifar10__s71001`) and the legacy exception-handler spelling
   (`A0:mlab_cifar10:71001`) to the single canonical key, and rejects
   whitespace/invalid/unrecognised identifiers. `plan_recovery` canonicalises
   `completed_campaigns`, `affected_unit` and `rerun_campaigns`; any recovery
   naming a completed campaign under either spelling STOPs, as does an invalid
   identifier. The handler passes canonical `current_unit["campaign_id"]`
   (`R.campaign_id`) and STOP `failed_unit` carries that canonical id; `done`
   /analysis ledger rows use the same key.
3. **Writer fail-open edge 2 fixed — sharing flag fails closed.**
   `resolve_campaign_card_to_itself` rejects missing/malformed `campaign_flags`,
   entries, `card_to_itself`/`campaign_card_to_itself`/`foreign_seen` fields and
   sharing records; a missing flag, non-boolean flag, missing/contradictory
   monitor evidence, duplicate/empty monitor run ids, `runs_seen` gap or
   `foreign_seen` conflict returns `(False, reason)` — never an exclusive row.
   Analysis/admission rows carry the conservative false plus a
   `card_to_itself_reason` and STOP when invalid; STOP-path `failed_unit` uses
   the same resolver with conservative false + reason for an incomplete record.
   `apply_production_resource_classification` requires explicit boolean
   campaign state and boolean `foreign_seen` (missing/malformed STOP). The
   completed-campaign loop now clears the previous target/monitor slice
   (R8-N2).
4. **Writer follow-up on the planner.** `production_loss_plan` and
   `plan_recovery` require literal `True` for all six reconciliation proof
   fields; strings such as `"false"` or integers are refused (STOP).
5. **Validation.** Focused lane:
   `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness PYTHONPATH=<harness>/src /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider -rs r1/tests/test_d3c_production.py`
   → **28 passed in 67.91 s, 0 skipped** (reviewer R9: 28 passed in 74.25 s,
   0 skipped). Tests cover canonical/legacy spellings in planner and rerun,
   malformed/whitespace ids, all four injected factory-flag cases with a
   shared co-tenancy row, Writer's four monitor-evidence cases (consistent,
   missing row despite one run, contradictory/malformed
   `campaign_card_to_itself`), missing/malformed resolver inputs and strict
   classification state.
   Matched full `r1/tests` suite (serial, fresh TMPDIR, LightGBM absent,
   `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
   base `3ab5a3be` = 169 failed / 6036 passed / 178 skipped / 28 errors in
   1480.14 s (log SHA-256
   `395a8bce49ce6fee45921ed2824ba768185d8dfbcf42c465f492f645af13e493`);
   final tip `1e7ea0d32` = 169 failed / 6064 passed / 178 skipped / 28 errors in
   1572.88 s (0:26:12; log SHA-256
   `646f2f7fe0b9d57f3a5dda1443c22ce76f339149033d008511ee0411bd3b56a1`);
   sorted FAILED/ERROR id lists are byte-identical (SHA-256
   `945e252e9ae026d3e4ce03245b4a3fac94bf2ca39fa1b809837f0829dd184308`, 197
   ids), 0 new and 0 missing (comparison files SHA-256
   `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).
6. **Independent review trail (fresh agent per round).** R8 at intermediate tip
   `39099775b`: `review-20261215-02-d3c-production-driver-r8` @
   `110762ff5ab1a518ace7deccda354d0c4ca0b933` **ACCEPTED WITH MINORS**
   (review doc SHA-256
   `e39bcf4a64fb49e8cb4dff23943f42dafe694884387d2c67e325a9d8e13ff107`).
   R9 at final tip `1e7ea0d32`: `review-20261215-02-d3c-production-driver-r9`
   @ `65935d83b9e2c425420813258d86f497d9a0800a` **ACCEPTED WITH MINORS**
   (review doc SHA-256
   `3ec6b332a2e7ad38353505ed5c35e0775c8eee5597d3374c5a65b2602ec4ddad`).
   All Writer findings fixed; probes confirm no exclusive export for any bad
   sharing input, no completed-campaign recovery under either spelling, and
   literal-true proof enforcement. Nonblocking minors: stale cosmetic test
   docstring/test name (carried R7-N1); optional earlier rejection of a
   synthetic `card_to_itself=true`/`foreign_seen=true` classification state
   (final resolver still fails closed); false-flag missing-row gaps remain
   conservative false without a reason; pre-existing EOF blank lines.
7. **Required hashes / next actions.** Coordinator: fresh Tier-E review of
   unsigned R5 plus the integrated driver, watchdog and R9 review; resolve
   the production focused-evidence/matched-suite schema change; keep
   production signature/launch note separate (no commit here is launch
   authority). No Local job is active or submitted. Running elsewhere:
   Compute has no runnable card and TASL-2 remained unreachable at the last
   reports; Writer R5 awaits the above. **Next round should check** the
   coordinator queue for a new Local card, TASL-2/TASL-7 host status reported
   by Compute, and the author's R5 rulings/tier-E disposition. Blocked for
   Local: nothing runnable in `tasks/local/` beyond this card (newest is
   `local/20261215-02`).
8. **Decided alone.** Used the existing clean task worktree on the same task
   branch (no force push, no rebase); normalised known canonical/legacy
   campaign-id spellings and rejected unrecognised ids fail-closed; made
   completed-campaign sharing validation STOP on invalid records while
   recording a conservative `card_to_itself=false` with reason on an
   incomplete STOP record; required monitor rows to reconcile with
   `runs_seen` and unique run ids; cleared previous target/monitor slice after
   each completed campaign; kept all test changes synthetic. Only this round's
   clean pushed worktrees are retired after delivery; the assigned worktree
   and its existing edits/untracked files were preserved untouched.
