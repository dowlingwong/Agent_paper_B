# Compute round close 15 Dec ~02:08 UTC — G8-1 delivered; launch-08 waits for Gate B/publication/go

**Round bases at start.** `origin/main` `3d8859fe2c6c1e3aef35e20c29a3eab3d0849847`;
`origin/coord/coordinator` `f21ee49e25d83fab0a097dd2eb52b9bde2ac6868`;
`origin/coord/compute` `aa8acc7a1ed5733f8b0564c3733910617a9e1418`; planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Assigned worktree
and staged changes preserved untouched; report worktree
`$PAPERB_COMPUTE_STATE/wt-report-g81-20261215T0207Z`.

## Task delivered this round

`compute/20261213-10` — **G8-1** (fresh TASL-7 proposer + release watchdog, launch-08 rebind,
final Gate A on final bytes). Full report: `reports/20261215-10-g81.md`; evidence
`reports/20261215-10-g81/evidence/` (`SHA256SUMS` `3ee40cf7…`); branch
`compute-report-20261215-10-g81` fast-forwarded to `origin/coord/compute` at `07928f9ac`.

- Fresh TASL-7 job key `d3c-proposer-watchdog-20261215a` (tmux pane `%0` pid `3606460`; root
  `/home/dowling/r1_tracks/d3c_proposer_20261215a`; llama-server `3606961`, adapter `3607056`,
  watchdog `3607513`; `gpu0.lock` held; attestation `4c36d3f5…` observed `2026-12-15T01:58:39Z`,
  valid to `2026-12-16T01:58:39Z`). Intent before submission, `submitted` after start.
- Launch-08 rebound (only proposer/watchdog-derived fields/hashes; draft in `draft-v1/`):
  addendum I final draft `97f360d3…`, runtime `7d41d8b7…`, launch `8833c884…`, wrapper
  `2d3c040a…`. Disclosed routing correction: client watchdog health/release URLs `.51:8097` →
  routable `.50:8097` (bound argv still `--bind 100.106.74.51 --port 8097`); token files 0600 on
  both hosts, value never printed/in bound files.
- Final Gate A PASS exit 0 (static, dry walk with live proposer, fork/join probe, rehearsal seal,
  wrapper trap, live watchdog ARM + token 0600). Gate A key
  `d3c-launch08-gate-a-g81-20261215a` DONE exit 0 (`02:03:23Z`).
- Review: Gate B ACCEPT on draft `6145db61`; diff-only Gate B on rebound bytes requested and
  pending (including disclosed `.51→.50` URL correction). No new repository code changed.

## Running elsewhere, idle and blocked

- **Running elsewhere (ours):** TASL-7 `d3c-proposer-watchdog-20261215a` (proposer + adapter +
  watchdog, holds `gpu0.lock`, ~21.6 GiB GPU); TASL-2 launch-08 scopes active with `tmux -L d3c-l08`
  main pane `3362352`; no other Paper B job on TASL-2/Ada/deepthought/ETP. TASL-2 GPU idle 402 MiB,
  launch-08 attempt root absent.
- **Blocked — launch-08 launch:** waits for coordinator diff-only Gate B on addendum I final draft
  `97f360d3…`, publication of addendum I on `main`, and explicit "D.3c launch-08 go". Then G8-3
  (copy published bytes, verify `ADD_SHA`, rerun Gate A on published bytes, launch once from
  `tmux -L d3c-l08` inside driver scope; wrapper releases proposer through `.50:8097`); G8-2 PID
  checks each round while running.
- **Blocked — `compute/20261213-13`:** Ada half still waits on the unsigned pilot declaration pins
  and accepted frozen seed block/Local runner; no Ada service started.
- **Stale:** `compute/20261126-00`, `compute/20261126-04` (kit c1), G.1b wait long superseded.

## Next round checks

1. `origin/main` / `origin/coord/coordinator` for Gate B acceptance, published addendum I, and
   "D.3c launch-08 go".
2. TASL-7 job `d3c-proposer-watchdog-20261215a`: tmux session, pids `3606961` / `3607056` /
   `3607513`, `/health` identity at `.50:8096` and watchdog health at `.50:8097`, attestation age
   < 24 h (`2026-12-16T01:58:39Z`); never restart; keep TASL-2 scopes active and launch-08 root
   absent until go.
3. On go: follow G8-3 exactly; report per-campaign worker successes/durations, GPU-h per card,
   charges, foreign-share `card_to_itself` records, release record and any STOP.

No other Compute card is runnable at this round close.
