# Compute round 20261206-20 — Paper C fork RUNNING in the reference phase; no new Compute card; T1 C15 lane waits for its card

**Task ID.** `compute/20261206-02` — Paper C digits E2 paired-fork feasibility launch
(`R1-PAPERC-E2-FORK-LAUNCH`, `main` `8bc3669aba31fb49133d0a1e05359238e3b014c2`), progress
report; the card stays open until the sealed result. The standing inherited unit
`cluster/20261126-03` (read-only pool watch) was also executed. The newest `tasks/compute/`
card is still `20261206-02`; no later card exists.

**Base SHA.** `origin/main` `40746789af3fca75c04d1fd35b48326c4e13a460`; queue
`origin/coord/coordinator` `82815fbbd32f1f0b0830e7d2299dc6cb1aed8f0c`; report parent
`0539d170f5f4737492c53a563b7ef975928709ac` (compute round 19, which carries the launch
record).

**Next action stated before the work.** Fetch the queue; confirm the signed fork note and
launch card; inspect the live tmux session, driver, watcher and output tree for a STOP,
duplicate or budget breach; verify the pinned artifacts on published `main`; run the standing
read-only pool watch; submit nothing (the authorised attempt is already running); recheck the
queue and close the round with this progress report.

## Result (five lines)

- **RUNNING, no STOP.** Attempt `20261205T0000Z-fork01` is alive in tmux
  `fork-launch-20261205T0000Z-fork01` (pane pid `1143162`); driver pid `1152005`, server pid
  `1143838`, watcher pid `1150569`. Session and process checks return rc 0/one live attempt.
- **Reference phase progressing.** At `2026-12-06T09:56:20Z` the `reference/charges.jsonl` held
  341 candidate runs / 342 manager calls (reference ceilings 504 CPU / 1,920 calls) across 19
  open reference roots; 2,185 files and 342 files written in the last five minutes. No
  `stage_summary.json`, no `STOP*` file, no `fork/` root yet, so the fork phase has not started.
- **Exact authority verified.** The note (`93142c61…86af`), spec (`ec2fb159…5026`), seed
  manifest (`055a64c8…2d5d`), binding review (`a8e9ba63…e64`) and preflight (`7eba3528…4031`)
  recompute to their signed/PLAN hashes on `origin/main`; executable `d5892031` is an ancestor
  of published `main`; harness `a3fedbbd` is the pinned harness.
- **No new runnable card.** The newest `tasks/compute/` card is `20261206-02`. Local round
  `20261206-16` delivered the T1 `neg_inf` amendment and its independent review
  (`7adb9b4b`, ACCEPTED) to the coordinator, which is rechecking it; the Compute C15 lane
  still needs a published author confirmation, the exact package review and a new TASL-2
  launch card. Do not start it before that card.
- **Nothing submitted.** No intent or `submitted` event was needed; the journal is one event
  larger than round 18 only because of the fork launch (174 events) and has **no open intent**.
  No duplicate fork session or process exists.

## Running attempt detail

| Field | Value |
| --- | --- |
| Attempt | `20261205T0000Z-fork01` |
| tmux key / session | `fork-launch-20261205T0000Z-fork01`; `has-session` rc 0; pane pid `1143162`, `pane_dead=0` |
| Start | session created `2026-12-06T09:17:55Z`; signed `--execute` `09:19:18Z` |
| Driver / server / watcher | `1152005` / `1143838` / `1150569` |
| GPU / lease | card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, 99 % util, 21.6 GB; `gpu0.lock` held by our run |
| Card 1 | foreign pid `847292`, 13,607 MiB, untouched |
| Watcher | `route_state: ready`, generation 0, `paper_b_clear: true`, affinity `0-62` |
| Output / scratch / sealed | `/ceph/dwong/paperc_digits_e2_fork/20261205T0000Z-fork01`; `/tmp/paperc_digits_e2_fork_20261205T0000Z-fork01`; `/ceph/srv/dwong/paperb/paperc_digits_e2_fork/20261205T0000Z-fork01` (sealed root still absent, as expected) |
| Budget status | 341/504 reference CPU, 342/1,920 reference calls; totals 9,600 calls / 4,344 CPU not approached |

The driver log ends at `IDENTITY_OK 1143838 567852847`, the inert preflight under the fresh
`ready` admission (`dispatch:false`, `PREFLIGHT_OK`), the final authority recheck
(`8bc3669a…`) and `signed execute`. The watcher log shows `READY` at `09:19:08Z`, the fresh
admission `8bec401b…` and the card-0/foreign-card-1 occupancy. No error line follows.

## Queue recheck

- `git fetch origin --prune` at 09:55Z: `origin/main` `40746789a` (manuscript-pointer merge
  only); `origin/coord/coordinator` advanced `33063069c` → `82815fbbd` (`coord: neg_inf round
  2 in recheck`); `origin/coord/compute` `cb913576a`; `origin/coord/local` advanced
  `14f3f2497` → `cff92395f` (T1 readings round-two delivery).
- The newest `tasks/compute/` card is `20261206-02-paperc-fork-launch.md`. No later card.
  `tasks/cluster/` and `tasks/experiment/` still carry only the 26 Nov takeover cards, all
  closed (kit c1 and expansion G.1b merged `166db0eb` / result `cbc86fc5`).
- The newest PLAN §10 section is **6 December 2026 (a)** — `R1-PAPERC-E2-FORK-LAUNCH` and
  `R1-T1-DIVERGENT-READING-B` (`main` `8bc3669a`). The signed note is `approved: true`,
  `signed_by: author, 6 Dec 2026`.
- `AUTHOR.md` (coordinator @ `82815fbbd`): **no author decisions open**; the remaining items
  are host-owner items (TASL-7 NVML reload, Ada `/` at 98 %).
- The newest Local report (`cff92395f`) carries no live `for: compute` hand-off: it reports the
  round-two amended readings branch `16edac36` (candidate `7adb9b4b`, independent review
  ACCEPTED) and says Compute runs the C15 lane only after the author's publication, the exact
  package review and a fresh TASL-2 card.

## Jobs, journal and hosts

- **No submission this round.** Journal round `e738a6397e0947649d57d78606578e43`, 174 events
  (164 `submitted`, 6 `present`, 4 `absent`), **0 open intents**. The last event is the
  09:18:00Z fork-launch `submitted` record for the same tmux key.
- **Deepthought:** `condor_q -all` for `dwong` returned no jobs (the previously held Paper A
  probe `760193.0` is gone). No Paper B/C batch job is bound to the pool.
- **Deepthought2:** load `9.03 / 8.80 / 8.69`; only our fork on card 0 and the foreign process
  on card 1; the dead `aa-restore-20261204T0000Z-aa01`/`-b`/`-c` panes and the other project's
  `jepa_*`/`mem_sample_*` sessions were left untouched.
- **TASL-2, TASL-7, Ada:** not re-occupied this round; the host-owner items recorded in round
  19 stand (TASL-7 NVML driver/library mismatch; Ada root 98 %).

## Pool watch (read-only, `condor_status -gpu`, 09:55Z)

Eight unclaimed GPU devices: 2 GTX TITAN X on `deepthought`, 1 L40S on `deepthought2`, 2 L40S
on `g3610`, 3 H200 on `g4401`. There are no `Start=false` devices counted. No request was made
or edited; no Paper B/C batch job is authorised for this capacity. The fork uses the separate
exclusive L40S card 0 on `deepthought2`, not the pool slot.

## Tests and checks

No repository code changed. Checks run: `tmux has-session`/`list-panes` and `ps` for the
attempt; `nvidia-smi` and lease inspection; `charges.jsonl` parse against the spec's
`limits.reference`; presence/absence of `STOP*` and `stage_summary.json`; SHA-256 recomputation
of the note, spec, manifest, review and preflight from `origin/main`; `git merge-base
--is-ancestor d5892031 origin/main`; `condor_status`/`condor_q`. No full `r1/tests` or `paperC`
suite applies to an operator progress check.

## Review verdict

The launch authority remains the signed note: binding review **ACCEPTED**
(`a8e9ba63…`), preflight review **ACCEPTED WITH MINORS** (`fcdb2a85`, merged `7c5f408c`),
note tier-E **ACCEPTED** (`b300ff5c`). No assertion was relaxed, no request edited, no attempt
resumed.

## Required hashes

| Artifact | SHA-256 |
| --- | --- |
| Published PLAN | `a8479f245dc00a887f23d0da171c5fb2baa623b95965b5c614b431ffe5cfa212` |
| Signed fork note | `93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af` |
| Fork spec | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Seed manifest | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` |
| Binding review | `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64` |
| Inert preflight | `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031` |
| Launch driver | `e8ba8359e1ecfbcedaa0d9885e99554be95b5c5e54730eeee8cb02d45ebe8523` |
| Fresh admission receipt | `8bec401ba5711fe45d6b85afcf2dec89809a25c8631cbb9de4692e4626b498e7` |
| Server identity | `9e39c65aaf8838afc1b5f017aa450dd5087ca557ab382c5d63dc15744cdd771a` |
| Task branch tip (`compute-20261206-02-fork-launch`) | `39d42e5ef5cd8e654acc6868ac632a6993a0b84e` |

**Decided alone.** Kept the running attempt on card 0 and left card 1's foreign process, the
dead A/A panes and the other project's sessions untouched; ran read-only checks only. No remote
name or job ID was created or reused. The exact signed attempt was not restarted.

## What happens next

1. **Next round:** re-check the same tmux key, driver/watcher, `charges.jsonl`, `STOP*` and
   `stage_summary.json`; if the reference phase completes, confirm the `fork/` roots and the
   aggregate totals stay below 7,680 calls / 3,840 CPU for forks and 9,600 / 4,344 overall.
2. **On normal exit:** verify `stage_summary.json` (`COMPLETE`/`EMPTY_ROSTER`), the sealed root,
   the capture manifest and the charges; commit every capture and report the sealed result.
3. **On STOP/refusal:** seal the scene, report immediately, do not rerun; Paper B demand can
   touch `/ceph/dwong/paperc_fork_launch_20261206/run/YIELD` (the driver yields at its next
   admission check).
4. **T1 C15 lane:** idle for Compute until the coordinator publishes the author confirmation and
   the exact package review and issues a fresh TASL-2 launch card. The 5 December attempt is
   consumed and must not be rerun.
5. **Idle/blocked elsewhere:** no other runnable Compute card; host-owner items (TASL-7 NVML,
   Ada root) are not agent actions.
