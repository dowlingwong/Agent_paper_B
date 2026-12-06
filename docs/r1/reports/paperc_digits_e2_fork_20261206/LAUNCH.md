# Paper C digits E2 paired forks — production launch (RUNNING)

**Task.** `compute/20261206-02` — launch the signed `R1-PAPERC-E2-FORK-LAUNCH` attempt
`20261205T0000Z-fork01` on `deepthought2`, exactly as the note binds.

**Base.** `origin/main` `8bc3669aba31fb49133d0a1e05359238e3b014c2`; queue
`origin/coord/coordinator` `85cf6e30287a280e95026e0eb27155c99afa2890`; report parent
`origin/coord/compute` `cb913576a8a6da8a53ec42ece0ae285682d08475`.

**Result (five lines).**

- **LAUNCHED, RUNNING.** Attempt `20261205T0000Z-fork01` started in detached tmux
  `fork-launch-20261205T0000Z-fork01` (pane pid `1143162`) at `2026-12-06T09:17:55Z`; the signed
  `--execute` started at `2026-12-06T09:19:18Z` (driver pid `1152005`).
- **The reviewed route is the route that runs.** Clean executable `d5892031`, clean harness
  `a3fedbbd`, external spec `ec2fb159`, published note `93142c61`, binding review `a8e9ba63`,
  preflight `7eba3528`; all authority lines were checked on the host before dispatch.
- **Fresh admission and fresh attempt roots.** One L40S card 0 (`GPU-201a1f72…`), CPU affinity
  `0-62`, lease held, load below the ceiling; the pre-execute `--preflight` under the fresh
  admission returned `dispatch:false`. Output, scratch and sealed roots were absent before start.
- **Charges are being written.** At the first snapshot (`2026-12-06T09:20:27Z`) the reference
  phase had root `pc-digits-e2-fork-v2-digits_mlp__s54072` with its first `start_runs` and
  `manager_calls` reservations; `reference/charges.jsonl` had 2 lines.
- **No STOP and no refusal.** The watcher was `ready` generation 0 with `paper_b_clear:true`;
  no foreign process was touched (card 1 pid `847292` remains untouched).

## Branch, tip and evidence

| Item | Value |
| --- | --- |
| Task branch | `compute-20261206-02-fork-launch` |
| Task tip at this record | `c96e2a1a5966b786347825e7776684dfca052c46` (driver), plus this evidence commit |
| Driver | `run_fork_launch.sh`, SHA-256 `e8ba8359e1ecfbcedaa0d9885e99554be95b5c5e54730eeee8cb02d45ebe8523` |
| Dry-run result | `DRY_RUN_OK` at `2026-12-06T09:17:26Z` (preconditions, authority, harness all PASS) |
| Production preflight | `--preflight` rc 0, `dispatch:false`, `PREFLIGHT_OK`, stdout SHA-256 `a76ff273ba186af73918d7902e1d27d25106d566301a3078a1519a00ed812b21` |
| Fresh admission receipt | `admission_ready.json`, SHA-256 `8bec401ba5711fe45d6b85afcf2dec89809a25c8631cbb9de4692e4626b498e7` |
| Server identity | `identity.json`, SHA-256 `9e39c65aaf8838afc1b5f017aa450dd5087ca557ab382c5d63dc15744cdd771a` |
| Published execution authority | note `93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af`, spec `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Binding review / preflight | review `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64` (ACCEPTED), preflight `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031` (ACCEPTED WITH MINORS at `fcdb2a85`) |
| Output / scratch / sealed | `/ceph/dwong/paperc_digits_e2_fork/20261205T0000Z-fork01`, `/tmp/paperc_digits_e2_fork_20261205T0000Z-fork01`, `/ceph/srv/dwong/paperb/paperc_digits_e2_fork/20261205T0000Z-fork01` |
| Journal | intent and `submitted` recorded under key `fork-launch-20261205T0000Z-fork01`; remote ID records the session, pane pid, driver hash and attempt |

The launch snapshot in `launch/` is a point-in-time copy; the live logs, charge journals and
result remain under the output root until the runner seals them. The `launch/captures/execute.out`
and `.err` are empty at snapshot time because the runner writes its final envelope on exit.

## Checks and review

- Remote syntax check `bash -n` PASS; dry run under `RUN=…/dry-run DRY_RUN=1` PASS.
- Authority checks: published `origin/main` equals `git ls-remote` at dispatch; note, review,
  preflight and spec bytes match their signed digests; `R1-PAPERC-E2-FORK-A` and
  `R1-PAPERC-E2-FORK-LAUNCH` rows present; executable `d5892031` is an ancestor of published
  `main`; the external spec copy equals the published spec.
- Harness checks: HEAD `a3fedbbd`, clean worktree, no ignored files in
  `src`, `nodes/digits_mlp`, `configs/nodes`.
- Admission checks: card 0 had no compute app, port `18095` closed, lease free, attempt roots
  absent; server ready, `/v1/models` returned the single `gemma4_31b`; watcher `ready`.
- Review verdict relied on: the independent binding review is **ACCEPTED**; the independent
  preflight review is **ACCEPTED WITH MINORS** at `fcdb2a85` (minor items disclosed in the
  signed note); the note itself is tier-E accepted at `b300ff5c`. The launch card does not ask
  for a new independent review before dispatch. No assertion was relaxed.

## Decided alone

To reuse the exact clean preflight checkouts (`paper` at `d5892031`, harness at `a3fedbbd`) and
the reviewed external spec bytes, rather than creating a second checkout; to deepen the shallow
paper checkout only enough to make the bound executable an ancestor of published main; to keep
the server and watcher on card 0 and leave card 1's foreign process untouched; to add a
`YIELD` file/SIGTERM yield path for later Paper B demand. No request, pin, budget, seed or
assertion was changed.

## What happens next

1. Monitor the tmux session, the watcher receipt, the charge journals and the output tree each
   Compute round; do not duplicate or restart the attempt.
2. On `Paper B` demand, touch `/ceph/dwong/paperc_fork_launch_20261206/run/YIELD` or send
   SIGTERM to the driver; the runner stops at its next admission check and seals its partial
   attempt under its own STOP procedure.
3. On normal exit, verify `stage_summary.json` status in `COMPLETE`/`EMPTY_ROSTER`, the sealed
   root, the per-phase charges against 9,600 calls / 4,344 CPU executions, and report the sealed
   result to `coord/compute`. On any refusal or protocol STOP, preserve and report the STOP.
4. Paper B keeps priority. The T1 `neg_inf` reading route now has the author decision
   (`R1-T1-DIVERGENT-READING-B`) but no Compute launch card yet; it waits for
   `local/20261206-03` and a new card.
