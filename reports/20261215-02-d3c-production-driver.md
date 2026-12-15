# local/20261215-02 — D.3c production driver (PD-1…PD-10, code + tests; no launch)

for: coordinator

1. **Task ID `local/20261215-02` delivered.** Base `origin/main`
   `3ab5a3be680971647a19a05becb8754b35161139` (task card at `coord/coordinator`
   `b4236b16e`; queue checked at coordinator `1d425592b` plus writer handoff
   `reports/20261215-01-r4-driver-candidate.md` at `origin/coord/writer` `d9e3fa238`).
   Delivery branch `local-20261215-02-d3c-production-driver` @
   `ee61745c33d7785e67b15570b914d3e4f40a3746` changes three files only:
   `r1/c3/d3c_production.py` (new; SHA-256
   `d43649cebd825c15a27f5c688dcbe8bb2041c1dd4235706ab7a0327d2997cdb7`),
   `r1/c3/d3c_smoke.py` unchanged, and an additive production-stage support change in
   `r1/c3/d3c_runner.py` (SHA-256
   `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d`; adds
   `PRODUCTION_STAGE = "d3c_t1_descriptive"` alongside `STAGE` in production-only branches,
   leaves every `SMOKE_STAGE` branch and pin set unchanged), plus
   `r1/tests/test_d3c_production.py` (new; SHA-256
   `3675b7ecc3ccddb3dd40705e3d977beb4b5b6d09e1f762bec7329ea6bea8af0e`). No pinned file
   (the 11 G.5 pins or D.3c/smoke pins) was edited; **no commit is hard-coded** in any launch
   record; no production launch, lease, model call, protected read or main push occurred.
2. **What is implemented.** `r1/c3/d3c_production.py` is the separate production stage
   accepting only signed stage `d3c_t1_descriptive`: (PD-1) root-major 36 starts × 4 arms =
   144 roster, per-node specs/suites/metric directions/run budgets/environments
   (`torch312` CIFAR/FMNIST, `jax312` Breakout with
   `XLA_PYTHON_CLIENT_PREALLOCATE=false`), controller noise rule
   `sigma_local=sigma_structural=sigma_node, delta_n=0`, mechanical import-closure pins;
   (PD-2) 24 h initial attestation and per-root live `/health`+`/models` identity recheck
   with hash-linked `proposer_attestation_renewal` records written to
   `out/proposer_renewals.jsonl` when effective age ≥ 8 h (12 h renewal gap, 24 h effective
   limit, restart requires new binding); (PD-3) `NoReadTimeoutChat` bounded TCP/TLS connect
   then `socket.settimeout(None)` for reads, bounded 30 s health probes; (PD-4) sibling
   delegated scopes under `app.slice`, 8 GiB worker lower bound, live fork/join probe
   capturing the child PID, exact driver/worker interpreter/package pins; (PD-5) Route-1
   external `data` symlink with per-node manifest hash, Breakout no-data path, extra/nested/
   escaping symlink refusals; (PD-6) per-arm admission A5 12,518 MiB / non-A5 3,158 MiB,
   sidecar absent outside A5 and pre-start A5 card admission, live call-80 peak enforcement,
   A5 exclusive OOM = charged proposal failure with campaign-level `card_to_itself=false`
   persisted across runs and cleared per campaign, shared-card loss = infrastructure;
   (PD-7) serial C6 audits on the TASL-2 worker card after each campaign with no cross-campaign
   cache, reuse/distinct start-final handling and failed/nonfinite STOP; (PD-8) full runtime
   path/argv/pin walk including environment interpreters, lease paths, sidecar/watchdog/
   wrapper/heartbeat argv and import closure, plus launch-fixture receipt recomputation from
   pinned E1 records/constants and live per-node sidecar fixture exercise; (PD-9) explicit
   `max_infra_reruns=0` / stop-on-lost-verification / stop-on-manager-transport binding and
   affected-unit recovery behind `recovery_policy.affected_work_only` defaulting to R2/
   R1-CARD-SHARE whole-unit behaviour; recovery recommendations require affirmative
   reconciliation evidence (absent context -> ineligible STOP), second loss on a unit stops
   automation, and no automatic retry runs; (PD-10) Gate-A stub rehearsal of three nodes ×
   four arms through C6 audits including 10-run reuse / 20-run distinct audits, boundary
   calls 20/21/79/80, matched-suite focused evidence validation and `ReleaseGuard` wired to
   the reviewed watchdog protocol (`X-D3C-Release-Token`, nested `heartbeat.armed`,
   `status=RELEASED`).
3. **Validation.** Focused new lane (23 tests, 0 skipped):
   `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness PYTHONPATH=<harness>/src /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider -rs r1/tests/test_d3c_production.py`
   → **24 passed in 59.11 s, 0 skipped** (reviewer R5: 24 passed in 61.79 s, 0 skipped).
   Focused D.3c regression lane (production + runner + audit + namespaces + outcome +
   placement + tree + sidecar + c4_features + final_fixture_receipt + per_call_integration):
   **182 passed, 1 skipped in 74.15 s**; the single skip is the pre-existing
   `test_d3c_outcome.py` `importorskip("test_d3c_fixed_smoke_fixture")` on harness
   `51c4a169` (that fixture pins harness `0af0a49c`), unrelated to this change.
   Smoke driver tests: **70 passed, 1 skipped** (`test_own_pid_relatives`, Linux `/proc` only).
   Matched full `r1/tests` suite (serial, fresh TMPDIR, LightGBM absent,
   `AR_HARNESS_ROOT=51c4a169`, `PYTEST_ADDOPTS=--continue-on-collection-errors`):
   base `3ab5a3be` = 169 failed / 6036 passed / 178 skipped / 28 errors in 1480.14 s
   (log SHA-256 `395a8bce49ce6fee45921ed2824ba768185d8dfbcf42c465f492f645af13e493`);
   tip `ee61745c3` = 169 failed / 6060 passed / 178 skipped / 28 errors in 1552.81 s; sorted FAILED/ERROR id lists are byte-identical
   (`945e252e9ae026d3e4ce03245b4a3fac94bf2ca39fa1b809837f0829dd184308`, 197 ids),
   **0 new and 0 missing** id comparison files SHA-256
   `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; tip log SHA-256
   `3d2e0f3e6a7d52a38a62e6aa05db8779831b497aadcb2e459a366cf6ebd53308`.
4. **Independent review trail (fresh agent each round).** Round 1
   `review-20261215-02-d3c-production-driver` @ `8b8885d70fd4a7f836498c890807fe4fc63c4902`
   CHANGES REQUIRED (B1–B4, M1–M5) → fixed in `e8a3c5f2e`. Round 2
   `review-20261215-02-d3c-production-driver-r2` @
   `fc3c29dc61aacb7f5f52937a8f62f08074a923a7` CHANGES REQUIRED (F1–F3 blocking plus
   F4–F11 minors) → fixed in `fbbf58b80`. Round 3
   `review-20261215-02-d3c-production-driver-r3` @
   `d4601fb44cf84cd949b992a94adb3d4918bf8e1c` **ACCEPTED WITH MINORS** (review doc SHA-256
   `327ebc4479323a1f56d54c5e71edf0928705eb77956c1dea694ec648a4bc8db2`). Round 4 after the
   writer `for: local` handoff `review-20261215-02-d3c-production-driver-r4` @
   `33a0dbceaec5db705842b4febaacbf1d56763dd1` **ACCEPTED WITH MINORS** (review doc SHA-256
   `010cc6626401735ddb3aaf95390b4d3739b0f95474d3dad5dd114ff1849e96c4`); it includes a
   loopback probe against the real `tools/d3c_proposer_release_watchdog.py` from
   `compute-20261215-10-watchdog-fix` (`8f137627e`) confirming 403 on Bearer, armed nested
   heartbeat and `RELEASED`, and independent probes of the campaign-flag persistence and
   recovery-evidence matrix. Round 5 after the second writer `for: local` handoff
   (`reports/20261215-01-r4-first-campaign-stop.md`) `review-20261215-02-d3c-production-driver-r5`
   @ `1e746346426a48057254844315a50138f632bfcd` **ACCEPTED WITH MINORS** (review doc SHA-256
   `dbd88fee594c92cda39e58b29863be9898dbea647d49dfc6f58c3ba77302d7b1`): the first-campaign
   interruption now binds factory loss state before the loop / at exception, preserves
   `failed_unit`/`failed_target`/sanitized `partial_co_tenancy`/`resource_classifications`,
   keeps completed campaigns closed and records `shared_card_resource_loss` with STOP/ineligible
   recovery; independent probes covered timeout and OOM separately at 0 and 1 prior completions
   and confirmed no foreign PID appears in records. Both prior writer handoff items remain
   fixed and independently verified.
5. **Residual non-blocking minors (recorded by R5).** New proof-level minors: `current_target`/
   `current_co_tenancy` are not reset after a completed campaign (a between-campaign exception
   can carry stale completed-unit target/co-tenancy data; an interruption during a later
   campaign includes prior campaigns' co-tenancy rows — fail-closed, no data lost), and the
   committed first-campaign test checks STOP fields/admissions but not interrupted snapshot/
   attempt agreement or OOM separately (independent probes covered both). Round-3/R4 minors
   still open: the
   production focused-evidence contract should be reconciled at launch binding with the real
   watchdog tool/test (now on unmerged `compute-20261215-10-watchdog-fix`; this branch's
   focused `watchdog` key points to `r1/tests/test_d3c_production.py` protocol tests), the
   production matched-suite receipt schema adds `required_skips == 0` (tooling/doc update
   needed), `sidecar_idle` is sourced from the factory forecast-active state but admissions
   occur outside forecast windows, `ProductionStop` is an alias of the reviewed `SmokeStop`
   type, `ReleaseGuard.heartbeat` assumes a dict JSON reply, and live wiring of `TimedRunner`
   classification / `pre_admit_a5` / real-fixture exercise is covered by helper/probe tests
   rather than a committed TASL-2 run. Low observation: the campaign sharing flag is in
   summary `admissions`/`co_tenancy`/run records, not yet a top-level field in sealed
   `campaign.json`; `runs_seen` is informational. No blocking item remains.
6. **Required hashes / next actions.** Coordinator: fresh Tier E review of R4 (unsigned) plus
   this accepted component (final tip `ee61745c3`, R5 review), reconcile the production
   focused-evidence/matched-suite schema change,
   merge the reviewed watchdog component into the launch tree, and keep the production
   signature/launch note separate; no commit in this delivery is a launch authority. Writer:
   R4 §8.4 still awaits the author's four decisions (recovery, fallback prior, edit
   attribution, shared campaigns); this driver implements recovery fail-closed pending that
   decision and the writer handoff's sharing/R4 checks. **No Local job is active or
   submitted.** Running elsewhere: Compute has no active job but TASL-2 SSH was unreachable
   at 10:07 per coordinator `1d425592b` and must be verified before host work; Writer R4
   waits on the above. Blocked for Local: none runnable in `tasks/local/` beyond this card
   (newest card is `local/20261215-02`); future Local work waits on coordinator Tier E /
   author decisions / any new card or `for: local` handoff. Only this round's clean pushed
   worktrees are retired; the assigned worktree and its existing edits/untracked files were
   preserved untouched.
7. **Decided alone.** Used a separate clean task worktree and separate review worktrees;
   derived paper/harness pin closure mechanically by AST import scanning rather than
   hand-listing; kept the additive runner change minimal and smoke-stage-identical; designed
   recovery to fail closed without a reconciliation context and to record only
   recommendations (no automatic retry); included real loopback watchdog protocol verification
   in the review without modifying the unmerged Compute component. No production code,
   protected read, launch, lease, model call, retry, release, signature or main push occurred.
