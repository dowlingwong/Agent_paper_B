# Compute round 20261206-21 — Paper C fork in its fork phase; no new Compute card; T1 C15 lane still waits for the author

**Task ID.** `compute/20261206-02` — Paper C digits E2 paired-fork feasibility launch
(`R1-PAPERC-E2-FORK-LAUNCH`, `main` `8bc3669aba31fb49133d0a1e05359238e3b014c2`), progress
report; the card stays open until the sealed result. The standing inherited unit
`cluster/20261126-03` (read-only pool watch) was also executed. The newest `tasks/compute/`
card is still `20261206-02`; no later card exists.

**Base SHA.** `origin/main` `bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79` (T1 `neg_inf`
readings unit merged, signature pending); queue `origin/coord/coordinator`
`40df9df043465ba9e6860e70e7518c7c746c601d`; report parent `origin/coord/compute`
`cd84c0545537579fad49d59670156427dd0eea85` (compute round 20).

**Next action stated before the work.** Fetch the queue; confirm no new signed Compute card;
inspect the live fork session, driver, watcher, output tree, sealed reference and charges for
a STOP, duplicate or budget breach; run the standing read-only pool watch; check TASL-2/TASL-7
availability for the blocked T1 lane; submit nothing; recheck the queue and close the round
with this progress report.

## Result (five lines)

- **RUNNING, no STOP, no duplicate.** Attempt `20261205T0000Z-fork01` is alive in tmux
  `fork-launch-20261205T0000Z-fork01` (pane pid `1143162`, `pane_dead=0`); driver pid
  `1152005`, server pid `1143838`, watcher pid `1150569`. One live attempt only.
- **Reference phase COMPLETE.** The sealed reference is `SEAL_RECEIPT.json` sha256
  `5d7f6fd849470fd58e7dee99628f2fa2405b99007a47e7a511da50d6bd464a0f`, with 24 eligible
  roots and `shortfall: 0`; reference charges close at 504 CPU executions (480 candidate +
  24 start) and 480 manager calls, exactly the reference ceilings.
- **Fork phase progressing.** At `2026-12-06T10:32:05Z` three fork roots were open, 6 of the
  48 root×repetition pairs were written, and `forks/charges.jsonl` stood at 140 candidate
  runs + 194 audit runs = 334 CPU executions and 140 manager calls, against ceilings 3,840
  CPU / 7,680 calls. No `STOP*`, no `stage_summary.json`, driver log clean.
- **Nothing submitted.** No intent or `submitted` event was needed; the round journal has 174
  events and **0 open intents**; the last event remains the 09:18:00Z fork-launch record.
- **No new runnable card.** The T1 `neg_inf` unit is merged (`bd97cbe7`) but its amendment is
  still unsigned (`AUTHOR.md`, 6 Dec 11:45); the Compute C15 lane needs that publication,
  the exact package review and a fresh TASL-2 launch card. Do not start it before that card.

## Running attempt detail

| Field | Value |
| --- | --- |
| Attempt | `20261205T0000Z-fork01` |
| tmux key / session | `fork-launch-20261205T0000Z-fork01`; `has-session` rc 0; pane pid `1143162`, `pane_dead=0` |
| Start | session created `2026-12-06T09:17:55Z`; signed `--execute` `09:19:18Z` |
| Driver / server / watcher | `1152005` / `1143838` / `1150569`; driver etime 01:12:48 at 10:32Z |
| GPU / lease | card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, 21,593 MiB, 0 % util (proposer idle between calls); `gpu0.lock` held by our run |
| Card 1 | foreign pid `847292`, 13,607 MiB, untouched |
| Reference seal | `5d7f6fd8…464a0f`; 24 eligible roots, `shortfall: 0`; sealed at 11:10 CET |
| Selection | `selection.json` sha256 `51edbda0…073b`; 24 points, all 20 eligible points, weights `[20,1]` |
| Fork progress | 3 roots opened, 6/48 pairs, 334/3,840 CPU, 140/7,680 calls at 10:32Z |
| Output / scratch / sealed | `/ceph/dwong/paperc_digits_e2_fork/20261205T0000Z-fork01`; `/tmp/paperc_digits_e2_fork_20261205T0000Z-fork01`; `/ceph/srv/dwong/paperb/paperc_digits_e2_fork/20261205T0000Z-fork01` (sealed root still absent, as expected) |

The driver log ends at the signed `--execute`; it has no error line. `server.log` shows normal
proposer slot turnover with truncation 0. The sealed reference is replayed by the runner before
every selected fork point; no selection replay error has occurred.

## Queue recheck

- `git fetch origin --prune` at 10:33Z: `origin/main` `bd97cbe7` (merge of the T1 `neg_inf`
  unit and its independent review; +13 passed, identical failure IDs); `origin/coord/coordinator`
  `40df9df0` (`coord: T1 neg_inf unit merged (bd97cbe7); signing set to the author`).
- The newest `tasks/compute/` card is `20261206-02-paperc-fork-launch.md`. No later card. The
  newest `tasks/cluster/` and `tasks/experiment/` files remain the 26 Nov takeover cards.
- The takeover condition is **not** live: kit c1 and expansion G.1b are closed on published
  `main`. The kit c1 disposition is `KIT_C1_DISPOSITION_20261126.md` sha256
  `6b8a78554c6784174f8b112e90c27f53d71f44572d6426f09b9c5ba447eaec1b`, independently
  **ACCEPTED** (`KIT_C1_DISPOSITION_REVIEW_20261126.md`, sha256
  `46fcfd1dd2d5c5000dd546d8ba037b436ac11c57b017758cda7caff953fd0a95`); both merged
  `166db0eb`. The expansion G.1b note is `16d31f48…`, its result `2328994a…` (460/460 on all
  four nodes, review `346f079c…`), merged `cbc86fc5`. No kit c1/G.1b action is taken.
- `AUTHOR.md` (coordinator @ `40df9df0`): the only Compute-relevant item is the one signature
  for the T1 readings amendment (`R1-G5-S8-READINGS-AMENDMENT` + `R1-G5-P11-C15-NEG-INF`,
  signed bytes `6c7c2156…ebd8`). Host-owner items (TASL-7 NVML, Ada `/`) are not agent actions.
- The newest Local report (`70dbc1579`) has no live `for: compute` hand-off. The C15 lane is
  explicitly gated on publication, exact package review and a fresh TASL-2 card.

## Hosts and pool (read-only)

- **TASL-2:** idle and available for the future T1 rerun — GPU 0 `GPU-4d623e76-7587-ee15-a633-46f60d220d94` at 0 %, 353 MiB used, no compute apps; `gpu0.lock`, `cpus-0-3.lock` and
  `cpus-4-7.lock` exist but have no holders; load 0.18; 323 G free on `/`
  (82 % used). No G.5/T1 process is running. Nothing was started or reserved.
- **TASL-7:** NVML still fails with the known kernel-module/userspace mismatch
  (`580.178.04` vs `580.196.07`); no GPU work there. Host-owner action unchanged.
- **HTCondor pool** (`condor_status -gpu`, 10:29Z): 9 GPU devices advertised, 6 unclaimed
  (2 GTX TITAN X on `deepthought`, 1 L40S on `deepthought2`, 1 L40S on `g3610`, 3 H200 on
  `g4401`), 3 drained (`g3608`, one `g3610`, one `g4401`). No request was made or edited.
- **Own-account jobs:** `760290.0` is a **Paper A** route smoke running since 10:26Z
  (`/work/dwong/paper-a-route-smokes/...`); `760193.0` is the held Paper A probe. Neither is
  Paper B/C; both were left untouched. The fork uses the separate exclusive L40S card 0, not
  a pool slot.

## Tests and checks

No repository code changed. Checks run: `tmux has-session`/`list-panes` and `ps` for the
attempt; `nvidia-smi` and lease inspection; sealed-reference receipt and selection hashes;
`forks/charges.jsonl` operation counts against the spec ceilings; presence/absence of `STOP*`
and `stage_summary.json`; SHA-256 recomputation of the signed note, spec, seed manifest and
preflight from `origin/main`; `condor_status`/`condor_q`; TASL-2 lease and process checks.
No full `r1/tests` or `paperC` suite applies to an operator progress check; the fork runner is
the signed `d5892031` executable and was not modified.

## Review verdict

The launch authority remains the signed note: binding review **ACCEPTED**
(`a8e9ba63…ee64`), preflight review **ACCEPTED WITH MINORS** (`fcdb2a85`, merged `7c5f408c`),
note tier-E **ACCEPTED** (`b300ff5c`). This progress check needs no new review. No assertion
was relaxed, no request edited, no attempt resumed.

## Required hashes

| Artifact | SHA-256 |
| --- | --- |
| Published PLAN | `a8479f245dc00a887f23d0da171c5fb2baa623b95965b5c614b431ffe5cfa212` |
| Signed fork note | `93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af` |
| Fork spec | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Seed manifest | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` |
| Binding review | `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64` |
| Inert preflight | `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031` |
| Reference seal receipt | `5d7f6fd849470fd58e7dee99628f2fa2405b99007a47e7a511da50d6bd464a0f` |
| Reference eligibility | `bcad96596fa28cccf87801bfe9f662a02a7272a90cc87da51125131e0e61568a` |
| Selection | `51edbda0b50f64395516132b7881ab622f88daec375d6435aca9f99072ad073b` |
| Launch driver | `e8ba8359e1ecfbcedaa0d9885e99554be95b5c5e54730eeee8cb02d45ebe8523` |
| Task branch tip (`compute-20261206-02-fork-launch`) | `39d42e5ef5cd8e654acc6868ac632a6993a0b84e` |

**Decided alone.** Kept the running attempt on card 0 and left card 1's foreign process, the
Paper A jobs, the dead A/A panes and the other project's sessions untouched; ran read-only
checks only. No remote name or job ID was created or reused. The exact signed attempt was not
restarted.

## What happens next

1. **Next round:** re-check the same tmux key, driver/watcher, `forks/charges.jsonl`,
   `STOP*` and `stage_summary.json`; the fork phase was ~12 % complete at 10:32Z. On normal
   exit verify `stage_summary.json` (`COMPLETE`/`EMPTY_ROSTER`), the sealed root, the capture
   manifest and the charges; commit every listed capture and report the sealed result.
2. **On STOP/refusal:** seal the scene, report immediately, do not rerun; Paper B demand can
   touch `/ceph/dwong/paperc_fork_launch_20261206/run/YIELD` (the driver yields at its next
   admission check).
3. **T1 C15 lane:** blocked on the author's signature of `R1-G5-S8-READINGS-AMENDMENT` +
   `R1-G5-P11-C15-NEG-INF` (`6c7c2156…ebd8`), its publication, the exact package review and a
   fresh TASL-2 launch card. TASL-2 is idle and its leases are unheld; the 5 December attempt
   remains consumed and must not be rerun.
4. **Idle/blocked elsewhere:** no other runnable Compute card; the standing pool watch is
   above. Host-owner items (TASL-7 NVML, Ada root) are not agent actions.
