# Compute round close — D.3c production items delivered; no runnable Compute card; hosts idle or unreachable

**Task.** `compute/20261213-10` continuation (coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`b4236b16e`, section "15 Dec ~08:45 — R3 compute items received").
**Round.** `3d95c40ff6184d6f9cfbec25a1c54199`.
**Base SHAs at round start.** `origin/main`
`3ab5a3be680971647a19a05becb8754b35161139`; `origin/coord/coordinator`
`b4236b16e083e2c216f28a432dcd66089ef855fe`; `origin/coord/compute`
`b21743de423858cded4e3fa3640a5845903cf57e`; planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
**Next action stated before work.** Reconcile the newest queue/card/reports,
verify the recorded active jobs and host state, confirm the watchdog matched-suite
delivery is terminal and complete, do the standing read-only pool watch, and
look for any runnable Compute card. The assigned worktree and its staged changes
were preserved untouched; this report used a separate clean worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-e-20261215T080637Z` on branch
`compute-report-20261215-10-round-close-e` from `origin/coord/compute`
`b21743de4`.

## Result (five lines)

- **No new runnable Compute card.** The newest coordinator card marks the R3
  Compute items delivered (`b91ae1724`; report correction `b21743de4`), sends
  the production-driver implementation to Local (`local/20261215-02`), and says
  Compute supports TASL-2 test runs on request and finishes the watchdog matched
  suite. Coordinator tip is still `b4236b16e`; no newer `tasks/compute` card
  exists. Writer R4 bindings are on `origin/coord/writer` `cb6613bab`
  (`reports/20261215-01-d3c-production-r4-bindings.md`). No production launch,
  lease, proposer, model, protected read or signed file changed.
- **Watchdog matched suite is already terminal and PASS.** Journal
  `d3c-watchdog-fix-suites-20261215c` (TASL-7, pane `%2` pid `3797622`) is
  `COMPLETE`, exit `0`, ended `2026-12-15T07:29:25Z`: focused `9 passed / 0
  skipped`; matched paper suite base `97417f5e7` vs tip `8f137627e` has `0 new
  FAILED/ERROR ids`, `0 missing`, `0 excluded` (97 failures / 11 errors both,
  123 skipped both, passed `6573 -> 6582`). Earlier jobs `a` (terminal FAILED,
  test-only fixture defect, preserved) and `b` (terminal FAILED, environment-
  sensitive old-tip IDs, preserved, not reused) remain recorded. The R3 evidence
  manifest verifies `19/19` locally (`SHA256SUMS` `d5775bfb...`). Review
  `review-20261215-10-watchdog-hardened` @ `e20b583f4` is ACCEPT WITH MINORS.
- **No Paper B job is running on TASL-7.** At `2026-12-15T08:07:05Z`: no tmux
  server, no `d3c`/`llama`/`pytest`/`python` process for the account, RTX 4090
  `48 MiB / 24,564 MiB` (only `gpu0.lock` file present, no holder). TASL-7 was
  not restarted.
- **TASL-2 is still unreachable by SSH.** `ssh dowling@100.120.160.70` timed
  out after 8 s at `2026-12-15T08:07:08Z` (`ssh_rc=255`). The last verified
  state before the outage was idle with both node-preflight jobs terminal; the
  ambiguous timeout proves nothing new and no submission or retry was attempted.
- **deepthought / HTCondor pool idle; standing pool watch done read-only.** At
  `2026-12-15T08:07:19Z`: four GTX TITAN X at `0 MiB`; `condor_q` for `dwong`
  and all users `0 jobs` (0 running/idle/held); `condor_status` total 461
  slots (9 Owner); GPU model attributes remain `undefined` and no NEMO2 GPU is
  newly advertised as usable. The only matching process is the long-known
  fake-llama fixture PID `3951598` (since 23 Nov, not Paper B), left untouched.

## Checks and evidence

- Local evidence verification: `reports/20261215-10-r3-compute-items/evidence/SHA256SUMS`
  passes 19/19 (`shasum -a 256 -c`, rc 0). The copied inner
  `job-c-pass/SHA256SUMS` names remote absolute `/home/dowling/...` paths; its
  six files were verified by the outer manifest.
- Sealed round evidence in `reports/20261215-10-round-close-e/evidence/`
  (`SHA256SUMS` `d21e89b8d5b27902ad11904198e941f32f75e4bca19584e276d7787d76efffb6`
  verified with `shasum -a 256 -c`):
  `tasl7-state.txt` `52748e7f...`, `tasl2-state.txt` `518cb7f8...`,
  `deepthought-state.txt` `a098fbee...`, `journal-terminal-summary.json`
  `113b2f04...`, `local-evidence-check.txt` `0953da34...`.
- No code/tests changed this round, so no repository test suite was run.
  No new remote submission, no new journal intent, no job ID was created or
  reused. The four pending author R4 decisions and the R4/code fresh Tier-E
  review remain the production gate.

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. TASL-7 idle/released; deepthought
  and pool idle; no `dwong` HTCondor job.
- **Running elsewhere (ours/peers):** Local is assigned
  `local/20261215-02` (D.3c production driver PD-1…PD-10 code + tests), which
  requests Compute support for the TASL-2 test parts; Writer has delivered R4
  bindings; Coordinator reviews R4/code for fresh Tier E. No Compute job is
  active.
- **Blocked:** production D.3c waits on the four author answers, Local's
  production-driver implementation, integrated fresh Tier-E, coordinator
  signature and a separate launch note. `compute/20261213-13` Ada half remains
  blocked on the unsigned budget-pilot declaration pins / Local runner;
  `compute/20261213-14`, `-18`, `-19`, `-20` and `-90` are reported.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or
  a `for: compute` request (including TASL-2 production-driver test support);
  recheck TASL-2 reachability before any TASL-2 work; keep the standing pool
  watch. Do not start production without the signed pre-declaration and separate
  launch note.

## Decided alone

Took no remote action beyond read-only state checks; kept TASL-2 off-limits
while its SSH timeout is ambiguous; preserved failed suite attempts and their
journals; made no new submission or intent; left the assigned worktree's staged
changes intact.
