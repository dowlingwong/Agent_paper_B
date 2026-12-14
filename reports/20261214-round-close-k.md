# Compute round close (14 Dec, round k) — G6-3 launch-06 started from published addendum G; no other runnable card

**Round bases at start.** `origin/main` `deafcc64fed70f1b196ef44591380caea0459d38`;
`origin/coord/coordinator` `fd1b1a06895abcc1f15b0bbf4368f4427918a880`;
`origin/coord/compute` `279e98c64a5d4d01df9b7f8b3119786c895aad4c`. Planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
Assigned worktree HEAD `b787b04b9` with pre-existing staged changes and untracked local
state preserved untouched. Separate clean checkout for this report:
`$PAPERB_COMPUTE_STATE/wt-g6-3-report-20261214T181127Z`.

## Tasks taken and delivered

`compute/20261213-10` — **G6-3** (D.3c launch-06 from published addendum G). Report
`reports/20261214-10-launch06-g6-3.md` plus Gate A/live-state evidence on branch
`compute-report-20261214-10-g6-3`, fast-forwarded to `origin/coord/compute`. No repository
source file changed.

- **Published addendum G copied and verified:** `6c46ac53944612359622f7ce9d675fddd459930bb27ae56cf7cf4723493f1db1`
  from `origin/main` `deafcc64f`; remote bytes re-hashed identical at
  `/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch06/ADDENDUM_D3C_20261214G.md`.
  Previous G6-2 Gate A outputs preserved by copy on the host.
- **Gate A PASS on the published bytes inside `tmux -L d3c-l06`** (`18:11:20Z–18:11:23Z`):
  `STATIC_RC=0`, `DRYWALK_RC=0` (live proposer checked, prior attempts `[1,2,3,4,5]`,
  `OUT_ROOT_ABSENT True`), `PROBE_RC=0`, combined exit `0`.
- **Launch-06 submitted once** (`key=d3c-smoke-launch-06-20261214a`, `host=TASL-2`,
  `kind=tmux`; intent `18:10:50Z`, driver log start `18:11:35Z`). Running in detached
  tmux: pane pid `2663295`, script pid `2777728`, driver pid `2777747`, sidecar pid
  `2778021`; root and log under `attempts/d3c-smoke-20261213b/launch-06*`. First A0
  campaign worker was running at `18:12:36Z`; no STOP at report time. TASL-7 proposer
  `d3c-proposer-attest-20261214d` remains live (pids `3522285`/`3522345`) and was not
  restarted.
- **Review verdict:** final diff-only Gate B `8efb1a03` ACCEPT; addendum G and PLAN §10
  14 Dec (g) `R1-D3C-LAUNCH-06` published on main `deafcc64f`; coordinator issued
  "D.3c launch-06 go". No new code, no new code review required.

## Journal and remote state

- Journal: `d3c-smoke-launch-06-20261214a` recorded `intent` then `submitted`; no other
  intent submitted this round, no duplicate launch-06.
- **Running elsewhere (ours):** TASL-2 launch-06 (pids above) and TASL-7 proposer
  `d3c-proposer-attest-20261214d` (pids `3522285`/`3522345`, attestation valid to
  `2026-12-15T17:32:03Z`).
- **Idle:** deepthought/ETP and Ada for Paper B; no other Paper B job.
- **Blocked — `compute/20261213-13`:** Ada half waits on the unsigned budget-pilot
  declaration pins and Local's accepted production runner/seed path (Local remains at a
  reviewed STOP and its pane is stopped on the API spend limit per coordinator); no Ada
  service started.
- **Blocked — launch-06:** do not resubmit, restart or launch a retry without a new
  coordinator disposition; one invocation only.
- **Stale boot items:** `compute/20261126-00`, `compute/20261126-04` (kit c1) and the G.1b
  launch wait are long superseded; nothing to apply.

## What the next round should check

1. Terminal state of `d3c-smoke-launch-06-20261214a` on TASL-2: `launch-06.exit`, driver
   log, root `STOP*`/`CAMPAIGN-STOP*`, `SHA256SUMS`; report per-campaign worker successes
   and durations by arm, GPU-h per card cumulative across attempts, charges, tokens,
   call/run ratios, peak memory, any STOP.
2. Keep the TASL-7 proposer up through the run; **release it immediately on any STOP and at
   the normal end** (and record the release evidence). Do not restart it during the run.
3. Preserve the launch-06 root and all prior attempts; no analysis or retry without a
   coordinator disposition.
4. Check `origin/coord/coordinator` for any new Compute card and `origin/coord/local` for
   progress on the budget-pilot declaration/runner; `compute/20261213-13` stays pending
   until those pins are accepted.
