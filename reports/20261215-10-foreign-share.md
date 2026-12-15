# `compute/20261213-10` — D.3c foreign-share rule and proposer auto-release: focused PASS, **matched-suite STOP on one new failure ID**; independent review ACCEPT WITH MINORS conditional (condition not met)

**Task.** `compute/20261213-10` (D.3c engineering smoke), coordinator ruling of 15 Dec ~00:15
on `origin/coord/coordinator` `97ba6b83fa5cfd7b1cc83c0dd2324c3229b325fd`, task card last section
"15 Dec ~00:15 — launch-07 STOP disposition (coordinator): align the mid-run foreign-process rule
with the signed note + R1-CARD-SHARE; proposer auto-release". This is the one change set off
launch-07's base `c4a3a538d4accf47fe0251a0c954635ed9ed3747`; engineering only (no lease, worker,
sidecar, model load, campaign or protected read).

**Base SHAs at start.** `origin/main` `70901c32998cce3367f6e5ad986d5003258e5b5b`;
`origin/coord/coordinator` `97ba6b83fa5cfd7b1cc83c0dd2324c3229b325fd`;
`origin/coord/compute` `9c20e9600ddc98380ef460ee781b3fa00d0ce187`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Assigned
worktree HEAD `b787b04b9` with its pre-existing staged changes preserved untouched; a separate
clean worktree was used for this report:
`$PAPERB_COMPUTE_STATE/wt-report-foreign-share-20261215T0045Z`.

**Next action stated before work.** Resume the in-flight change set: confirm the code branch and
independent review, collect terminal evidence from the in-flight TASL-2 suite job
`d3c-foreign-share-suites-20261215b` (no resubmission), verify focused 0 skips and the paper
matched suite with only `R1-D3C-M9-RACE-EXCLUSION`, preserve the failed first focused job
`...20261215a`, and deliver the report for coordinator tier-E and the driver supersession row
before launch-08 preparation. No lease, proposer or campaign.

## Result (five lines)

- **Code branch `compute-20261214-10-foreign-share` @
  `4e023faf137e3ca1904e14f2b6714bc34e4a4b20`** (tree
  `4661f1794054883892e3ae458dbd5d5f8e077c9a`; base `c4a3a538d`, two commits `925461d64` +
  `4e023faf1`; diff only `r1/c3/d3c_smoke.py` and `r1/tests/test_d3c_smoke.py`). Mid-run foreign
  compute processes are recorded (count, memory, sample times; `foreign_samples` /
  `foreign_sample_times_s`), the monitor keeps sampling, and the run and campaign are marked
  `card_to_itself = false` without stopping. Admission still requires zero foreign processes;
  shared-card timeout/OOM reclassification and 3-failed-sample STOP are unchanged; no foreign
  PID is stored.
- **Focused lanes PASS (14/14, 0 skips) on TASL-2 at final tip `4e023faf1`** in job
  `d3c-foreign-share-suites-20261215b`; `smoke-driver` 71 passed (the earlier job `...a` failed
  one test-only stub in the new admission test at `925461d64`; fixed test-only in `4e023faf1`,
  driver bytes unchanged; job `a` preserved).
- **STOP — paper matched suite at tip `4e023faf1` vs base `8d7b1a3e` reports ONE new FAILED/ERROR
  ID not covered by the M9 exclusion: `r1/tests/test_t1_g5_job.py::test_review_m2_start_of_job_and_before_tar_checks`.**
  Job `d3c-foreign-share-suites-20261215b` exited `rc=1` at `2026-12-15T00:04:27Z`; base 65 IDs
  (`59 failed / 6 errors / 5,958 passed / 145 skipped`) vs observed tip 65 IDs (`59 failed /
  6 errors / 6,416 passed / 138 skipped`); `new={test_review_m2_start_of_job_and_before_tar_checks}`,
  `missing={test_c3_a4_run.py::test_proc_reader_reads_live_linux_process}` (the known M9 race
  passed at tip; no new M9 id). `suite/STOP-new-ids.json` written; no `suite/paper-compare.json`,
  no `run-record.txt`, no `DONE`, no root `SHA256SUMS`; root preserved, no rerun.
- **Read-only diagnosis (no rerun): likely a content-hash substring flake in an unchanged test,
  not a driver failure.** `r1/tests/test_t1_g5_job.py` is byte-identical at base `8d7b1a3e`, base
  tip `c4a3a538d` and final tip `4e023faf1` (`8582768c7820120676e34ae4c5c2b1440de64b096886a680964e0b24ebc225a3`).
  The test asserts at line 1181 that none of `"7006"`, `"7007"`, `"7008"`, `"ar_u00"` occurs in
  the refusal JSON; at tip the refusal JSON contains the fixture commit/hash string
  `73ff76418f70082e7b209268eec7caeda7d12374a54e07f72fa`, whose substring `7008` trips the
  assertion. This is a test string-substring fragility, not the D.3c driver change; however the
  card allows only the M9 exclusion, so this is a STOP pending coordinator disposition.
- **Proposer auto-release watchdog PASS on TASL-2** (tested with dummy driver exit): both cases
  released within 0.1 s (driver rc 0 and rc 7; wrapper exit rc preserved; adapter/server dead;
  `gpu0.lock` free; lease fallback not needed; `gpu-lease.json` written). First watchdog test
  `...20261215a` failed its own script assertion (dummy lease JSON lacked `held_seconds`;
  fallback written after 10.125 s); root preserved and superseded by corrected `...20261215b`.
- **Independent review ACCEPT WITH MINORS, but its condition is NOT met.** Branch
  `review-20261215-10-foreign-share` @ `0191a2ba68e8c0751544a35afe4df1a6bd145523`, `REVIEW.md`
  sha256 `55711518d260135350ccdc66b0578bec0a5259b536f22699c10c5c0aae2a53c5`; no blocking code
  defect, but M-1 explicitly withholds matched-suite PASS until job `...b` shows 0 new FAILED/ERROR
  ids with only M9 excluded. Job `...b` now shows one other new id, so the condition is not met
  and coordinator tier-E/launch-08 cannot proceed on this evidence.

## Change and focused tests

| Item | Value |
|---|---|
| Code branch / final tip / tree | `compute-20261214-10-foreign-share` @ `4e023faf137e3ca1904e14f2b6714bc34e4a4b20` / `4661f1794054883892e3ae458dbd5d5f8e077c9a` |
| Commits | `925461d64dcb2b77015b948992e6e6f0c8b46e03` (driver + tests), `4e023faf137e3ca1904e14f2b6714bc34e4a4b20` (test-only stub fix) |
| Base | `c4a3a538d4accf47fe0251a0c954635ed9ed3747` (tree `3845db60fc0dcf433b713527497ee025a2c3b497`) |
| `r1/c3/d3c_smoke.py` base → tip | `a222895740dd6f5c8a111a6e29c60c247e3665262ec4c2d9b0009add9cb44015` → `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` |
| `r1/tests/test_d3c_smoke.py` base → tip | `15f15838f58f4bf54796827454a3581c20bafcc22efcd8a3924c99fa3d0c3713` → `dc4505539de8c46cce46caf5392fd09ddf8432999f971277766eafd1fa3947cc` |
| Unchanged failing test | `r1/tests/test_t1_g5_job.py` `8582768c7820120676e34ae4c5c2b1440de64b096886a680964e0b24ebc225a3` at base/tip |
| Pinned files touched | only `r1/c3/d3c_smoke.py` (signed-note pin); tests not pinned; harness unchanged at `51c4a169` |
| New driver behaviour | monitor continues after foreign sample; records `foreign_samples` / `foreign_sample_times_s`; per-run and campaign `card_to_itself = not foreign_seen`; foreign alone no longer STOPs; admission 0-foreign STOP unchanged; OOM/timeout reclassification unchanged; 3 failed samples STOP unchanged |
| New tests | no-PID extension; retry-then-foreign continues + flags false; foreign+OOM still reclassifies/STOPs; monitor keeps sampling; campaign flag helper + admission-foreign STOP |

Focused lane counts at final tip `4e023faf1` (job `...b`, all PASS, 0 skips):
`fixture-static` 5, `fixture-launch-new` 1, `fixture-launch-old` 1, `final-fixture-new` 8,
`final-fixture-old` 8, `feature-bytes` 18, `audit-readiness` 12, `smoke-driver` 71,
`smoke-runner` 20, `launcher` 27, `harness-c1` 68, `harness-integration` 16, `noise-floor` 2,
`t0-identity` 2.

### Job evidence (TASL-2, no lease/GPU)

| Job | Key | Root | Terminal |
|---|---|---|---|
| `a` | `d3c-foreign-share-suites-20261215a` | `/home/dowling/r1_tracks/d3c_foreign_share_suites_20261215a` | **STOP** `23:45:41Z`: focused `smoke-driver` 1 failed / 70 passed (test-only stub bug at `925461d64`); no matched suite run; root preserved |
| `b` | `d3c-foreign-share-suites-20261215b` | `/home/dowling/r1_tracks/d3c_foreign_share_suites_20261215b` | **STOP** `2026-12-15T00:04:27Z`, `rc=1`: focused 14/14 PASS 0 skips; matched suite one new id `test_review_m2_start_of_job_and_before_tar_checks` (not M9); root preserved; no `DONE`/`paper-compare.json`/root seal |

The tip failure (verbatim assertion):

```
AssertionError: 7008
assert '7008' not in '{\n "K": 10...TASL-2"\n}\n'
  '7008' is contained here:
    73ff76418f70082e7b209268eec7caeda7d12374a54e07f72fa",
  ?           ++++
```

`suite/STOP-new-ids.json` (`50d159f0…`) records base IDs 65, observed tip IDs 65,
`observed_new_ids=[test_review_m2_start_of_job_and_before_tar_checks]`,
`unknown_new_ids=[test_review_m2_start_of_job_and_before_tar_checks]`; the only missing base id
is the documented M9 race test. Base/tip suite logs and summaries are in the evidence directory;
no rerun was done.

### Proposer auto-release evidence

| Item | Value |
|---|---|
| Watchdog | `d3c_proposer_release_watchdog.py` sha256 `747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209` |
| Dummy test script (job b) | `test_release_dummy_20261215b.sh` sha256 `5a718feb2284d7f0ce7d322d70174e6fda1bea259cc1e27d49335d9b3592e4ac` |
| Dummy test `a` (first) | `d3c-release-watchdog-test-20261215a`; script sha256 `0835ed439a9408ad27854e176d0ef6b722ac41e46a4ef0c49cb79bb90c4fac4f`; failed own assertion at `23:39:26Z` (dummy lease `held_seconds` None; fallback written after 10.125 s); root preserved |
| Dummy test `b` (final) | `d3c-release-watchdog-test-20261215b`; root `/home/dowling/r1_tracks/d3c_release_watchdog_test_20261215b`; `DONE` `23:40:14Z`; zero case rc 0 / nonzero case rc 7, release 0.1 s, wrapper exit rc preserved, adapter/server dead, lock free, fallback not written |
| Dummy evidence hashes | `zero/RESULT.json` `66fe274b503542b06c96d005e472fea3bb5fadaa0bb6cde6019ddb1c3f70d9c6`; `nonzero/RESULT.json` `35ad14587ae64a9eabb90af14c30118252fe4542b67c5a29ba80f9a47336faff`; `SHA256SUMS` `7941223d5d42726b95aa8c05ed31fcde58b36731ee38edc0dd7581842a9a36a3` |
| Manifest minor M-2 | `run.log` full sha256 `37862639c93ec0589b2abd93476927fd888af1feefd66be498110fabe77cdf79`; without the final `D3C_RELEASE_WATCHDOG_TEST_DONE` line it is `b3b2b0f63d0ffb53e743a027a809175c2571e2200e5e37ce3e0cddde4f3a238f`, the value recorded in `SHA256SUMS`; disclosed, not altered |

## Evidence hashes

Evidence directory: `reports/20261215-10-foreign-share/evidence/`.

| File | sha256 |
|---|---|
| `job-a/run.log` | `2c9e62e97ee8a84bcae0db37f3bb03ed8110dc26ce7392403b2ef7bc1f6ffd88` |
| `job-a/focused/compare.json` | `fd3de1fd3f43170fe058f46be47dace3b8e741d53c66b6a2cc99c11387418db9` |
| `job-a/focused/smoke-driver.log` | `482963ec448ad3498f4d59157130c07bb8dff2685883f1b60b15e58d0ce4df4a` |
| `job-b/run.log` | `829cf9422277d16c2a03c7bf3b05becdafce4d70b6bf29c06dca2703eb4db411` |
| `job-b/focused/compare.json` | `60c8da25a8ce29c8f4bec36400353f311be9c7c0ef0546703d21176ed8e3028a` |
| `job-b/suite/STOP-new-ids.json` | `50d159f070f164c824038138eb46c6bee0d567374d6e89a1c6cd7d0836f6660d` |
| `job-b/suite/paper-base.log` | `ad9b210747884439ba89de09b886ba213b7a09e4144b20565b9bb4072992dc3f` |
| `job-b/suite/paper-tip.log` | `c1a96d6ccb6520476b4e23a6b7caf6d0060b2db56612b52ba420e1fc4829dbbe` |
| `job-b/suite/progress.log` | `8d06b856f52146b5a490243d8a996c8baa9f1b11c87e6e081533b448fc398548` |
| `dummy-driver-exit-a/run.log` | `084be6c455305a5e657c9ec984751126243df0a22600a69ccbadafab74e4adec` |
| `dummy-driver-exit-b/SHA256SUMS` | `7941223d5d42726b95aa8c05ed31fcde58b36731ee38edc0dd7581842a9a36a3` |
| `dummy-driver-exit-b/zero/RESULT.json` | `66fe274b503542b06c96d005e472fea3bb5fadaa0bb6cde6019ddb1c3f70d9c6` |
| `dummy-driver-exit-b/nonzero/RESULT.json` | `35ad14587ae64a9eabb90af14c30118252fe4542b67c5a29ba80f9a47336faff` |
| `release-watchdog/d3c_proposer_release_watchdog.py` | `747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209` |
| `release-watchdog/foreign_share_suites_20261215a.sh` | `6e6cc3b7963b55e4f8c3928c390b204cd448faa270c91d36e513aac0811acfc6` |
| `release-watchdog/foreign_share_suites_20261215b.sh` | `a4e4deb8e1d069b2a0a4fce0e475a685759aa0c924d0547c01f140c7d438c6dd` |
| `release-watchdog/test_release_dummy_20261215b.sh` | `5a718feb2284d7f0ce7d322d70174e6fda1bea259cc1e27d49335d9b3592e4ac` |
| `evidence/SHA256SUMS` (85 files) | `ad4447bb8766636e86cc279de402d6747fa26570563c787833ec98d3089499d9` |
| Remote job `b` `.exit` (on TASL-2, not copied) | `4355a46b19d348dc2f57c046f8ef63d4538ebb936000f3c9ee954a27460dd865` (`1\n`) |

## Review minors and disposition

- **M-1** (terminal suite evidence): **condition not met** — job `b` has one new failure ID not
  covered by M9. Coordinator disposition required before tier-E/launch-08.
- **M-2** (evidence manifest hygiene): disclosed; `run.log` hash mismatch is only the final DONE
  line appended by `tee` after `SHA256SUMS`. Fix the launch-08 script to hash after output closes
  or exclude `run.log`.
- **M-3** (auto-release operability): for launch-08, start the watchdog on TASL-7 bound to the
  Tailscale address (not `0.0.0.0`/public), token file mode `0600` kept out of evidence, health
  check before driver start, preserve driver rc through the EXIT trap, and a bounded retry or
  release-fallback if the POST fails. No blocker for the tested path.
- **M-4** (`card_to_itself` record of truth): persisted in per-run `co_tenancy` records,
  smoke-summary campaign entries/`smoke_validation`, and ledger run rows via `result.record`;
  sealed `campaign.json` keeps exact C7 keys. Downstream consumers should read the smoke-summary
  campaign/`co_tenancy` values, not sealed `campaign.json`.
- **M-5** (extra integration test): code inspection confirms `_run_campaigns` propagates the
  slice; an extra test would close the gap (no code change made).
- **M-6** (evidence-copy nit): report evidence copy of `foreign_share_suites_20261215b.sh` is the
  executed script `a4e4deb8…`; the remote script of job `b` matches it.

## Journal and remote state

- TASL-2 job `d3c-foreign-share-suites-20261215a`: terminal STOP (test-only focused failure),
  root preserved.
- TASL-2 job `d3c-foreign-share-suites-20261215b`: terminal STOP `2026-12-15T00:04:27Z`, `rc=1`,
  one new matched-suite failure ID; root preserved; no process/pytest/tmux left; GPU idle.
- TASL-2 dummy `d3c-release-watchdog-test-20261215a`: terminal failed script assertion, preserved.
- TASL-2 dummy `d3c-release-watchdog-test-20261215b`: terminal DONE, both cases PASS.
- TASL-7: released; no proposer, no tmux server, `gpu0.lock` free, GPU idle.
- deepthought HTCondor queue: 0 jobs (all users). No Paper B job on Ada/deepthought.

## Idle, running elsewhere and blocked

- **STOP:** matched suite new ID `r1/tests/test_t1_g5_job.py::test_review_m2_start_of_job_and_before_tar_checks`
  blocks the delivery/acceptance; no rerun performed and no workaround attempted.
- **Idle:** TASL-2 GPU, TASL-7, Ada, deepthought/ETP for Paper B.
- **Running elsewhere (ours):** none; jobs `a`/`b` and both watchdog tests are terminal.
- **Blocked on coordinator disposition + tier-E:** coordinator to classify/rule on the
  matched-suite STOP (likely a substring flake in an unchanged test; whether to accept a
  documented exclusion like M9, request a fresh matched-suite run, or fix the test assertion),
  then tier-E and the driver supersession row (`c4a3a538d` / `a2228957…` → `4e023faf1` /
  `5fdb5744…`). Launch-08 preparation waits for that; do not launch before the coordinator
  publishes the addendum and writes the go.
- **Blocked — `compute/20261213-13`:** Ada half waits on the unsigned budget-pilot declaration
  pins, coordinator assignment of the frozen seed block and Local's production runner; no Ada
  service started.
- **Stale boot items:** `compute/20261126-00`, `compute/20261126-04` (kit c1) and the G.1b
  launch wait are long superseded by the published PLAN/STATE; nothing to apply.

## What the next round should check

1. `origin/coord/coordinator` for coordinator disposition of the matched-suite STOP (new id
   `test_review_m2_start_of_job_and_before_tar_checks`) and tier-E/supersession row for
   `r1/c3/d3c_smoke.py` `a2228957…` → `5fdb5744…` at `4e023faf1`. Do not rerun the suite or
   start launch-08 prep before a coordinator ruling; preserve job `a`/`b` and watchdog roots.
2. Confirm TASL-2 has no leftover job/tmux (`d3c-foreign-share-suites-20261215b` terminal, root
   preserved) and TASL-7 remains released (`gpu0.lock` free, no tmux). Check TASL-2 GPU idle.
3. If the coordinator accepts the STOP disposition and issues tier-E: prepare launch-08 bindings
   (prior-attempts-v8 adding launch-07 STOP `8ba0f774…`; full 4-arm stub rehearsal; Gate A/B;
   fresh TASL-7 proposer last; wrapper/watchdog per M-3), then launch only on the published
   addendum and explicit go.
4. Keep `compute/20261213-13` blocked until the declaration pins / Local runner / accepted block
   arrive.
