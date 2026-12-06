# Compute round 20261206-23 — Paper C fork at 17/24 points, no STOP; no new Compute card; T1 lane still waits for the author

**Task ID.** `compute/20261206-02` — Paper C digits E2 paired-fork feasibility launch
(`R1-PAPERC-E2-FORK-LAUNCH`, `main` `8bc3669aba31fb49133d0a1e05359238e3b014c2`), progress
report. The card stays open until the sealed result. The standing inherited unit
`cluster/20261126-03` (read-only pool watch) was also executed. The newest `tasks/compute/`
card is still `20261206-02`; no later card exists.

**Base SHA.** `origin/main` `bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79` (T1 `neg_inf` readings
unit merged; signature pending); queue `origin/coord/coordinator`
`40df9df043465ba9e6860e70e7518c7c746c601d`; report parent `origin/coord/compute`
`bd3c10a71c2f3dae4d5127b91ddced8071a678d7` (compute round 22); task branch
`compute-20261206-02-fork-launch` `39d42e5ef5cd8e654acc6868ac632a6993a0b84e`.

**Next action stated before the work.** Fetch the queue; confirm no new signed Compute card;
inspect the live fork session, driver, watcher, output tree, sealed reference receipt and
charges for a STOP, duplicate or budget breach; run the standing read-only pool watch; check
TASL-2/TASL-7 availability for the blocked T1 lane; submit nothing; recheck the queue and
close the round with this progress report.

## Takeover condition and closed items

The 26 Nov `tasks/compute/20261126-00-takeover.md` conditional order does **not** apply: kit c1
and expansion G.1b are closed on published `main`. The kit c1 disposition record is
`docs/r1/reports/tasl_chain_20261122/KIT_C1_DISPOSITION_20261126.md` (SHA-256
`6b8a78554c6784174f8b112e90c27f53d71f44572d6426f09b9c5ba447eaec1b`), independently
**ACCEPTED** (`KIT_C1_DISPOSITION_REVIEW_20261126.md`, SHA-256
`46fcfd1dd2d5c5000dd546d8ba037b436ac11c57b017758cda7caff953fd0a95`); both merged `166db0eb`.
The expansion G.1b note (`16d31f48…`) and result (`2328994a…`, 460/460 on all four nodes, review
`346f079c…`) are merged `cbc86fc5`. No kit c1/G.1b work is repeated, and no G.1b launch is
started; the 26 Nov takeover instruction is satisfied by this round's progress on the live card.

## Result (five lines)

- **RUNNING, no STOP, no duplicate.** Attempt `20261205T0000Z-fork01` is alive in tmux
  `fork-launch-20261205T0000Z-fork01` (`pane_dead=0`, pane pid `1143162`); driver pid `1152005`,
  server pid `1143838`, watcher pid `1150569` at 11:41:44Z. Exactly one live attempt; no second
  session and no second output root.
- **Fork phase progressing.** 17 of 24 fork points opened and 32 of 48 root×repetition pairs
  written at 11:41:44Z (16 `rep-120226`, 16 `rep-120227`); `forks/charges.jsonl` totals 631
  candidate + 930 audit = **1,561 CPU executions** and **632 manager calls**, against fork-phase
  ceilings 3,840 CPU / 7,680 calls. No `STOP*`, no `stage_summary.json`, no `YIELD`, sealed root
  still absent as expected.
- **Reference phase COMPLETE and sealed.** `sealed_reference/SEAL_RECEIPT.json` SHA-256
  `5d7f6fd849470fd58e7dee99628f2fa2405b99007a47e7a511da50d6bd464a0f`; 24 eligible roots,
  `shortfall: 0`; selection `51edbda0…073b`.
- **Nothing submitted.** No intent or `submitted` event was needed; the round journal has 174
  events and **0 open intents**; its last event remains the 09:18:00Z fork-launch record. No
  HTCondor request and no TASL card was made or edited.
- **No new runnable card.** The T1 `neg_inf` unit is merged (`bd97cbe7`) but its amendment is
  still unsigned (`AUTHOR.md`, 6 Dec 11:45). The Compute C15 lane needs that publication, the
  exact package review and a fresh TASL-2 launch card. Do not start it before that card.

## Running attempt detail

| Field | Value |
| --- | --- |
| Attempt | `20261205T0000Z-fork01` |
| tmux key / session | `fork-launch-20261205T0000Z-fork01`; `has-session` rc 0; pane pid `1143162`, `pane_dead=0` |
| Start | session created `2026-12-06T09:17:55Z`; signed `--execute` `09:19:18Z` |
| Driver / server / watcher | `1152005` / `1143838` / `1150569`; driver etime 02:22:27 at 11:41:44Z |
| GPU / lease | card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, 21,593 MiB used of 46,068; 100 % at sample; `gpu0.lock` held by our run |
| Card 1 | foreign pid `847292`, ~13,598 MiB, untouched |
| Reference seal | `5d7f6fd8…464a0f`; 24 eligible roots, `shortfall: 0` |
| Selection | `51edbda0b50f64395516132b7881ab622f88daec375d6435aca9f99072ad073b`; weights `[20,1]` |
| Fork progress | 17/24 points, 32/48 pairs, 1,561/3,840 CPU, 632/7,680 calls at 11:41Z |
| Output / scratch / sealed | `/ceph/dwong/paperc_digits_e2_fork/20261205T0000Z-fork01`; `/tmp/paperc_digits_e2_fork_20261205T0000Z-fork01`; `/ceph/srv/dwong/paperb/paperc_digits_e2_fork/20261205T0000Z-fork01` (sealed root still absent) |

The driver log has no error, STOP, refusal, YIELD or budget line; it ends at the signed
`--execute` plus routine admission output. The sealed reference is replayed before every
selected fork point; no selection replay error has occurred. The 17/24 points and 32/48 pairs
are read from the fork directory names and `*-pair.json` files, not from any outcome field.

## Charge accounting (reporting correction)

The authoritative per-file counts at 11:41:44Z are:

| File | CPU executions | Manager calls | Note |
| --- | --- | --- | --- |
| `forks/charges.jsonl` | 1,561 (631 candidate + 930 audit) | 632 | fork phase only |
| `reference/charges.jsonl` | 504 (480 candidate + 24 start) | 480 | sealed reference phase |
| `sealed_reference/charges.jsonl` | 504 | 480 | byte-equal copy for replay |

The CPU charge numbers are contiguous `1..1,561` and the manager charge numbers contiguous
`1..632` with no gap or duplicate, so the fork-phase accounting is complete within its own
file. Round 22's combined "1,798 CPU / 394 calls" figure does not reconcile with the current
file's contiguous counters (1,561 / 632) and is superseded by the per-file counts above; it is
not used as a budget figure. The discrepancy is a reporting error, not a run event: the driver
has one uninterrupted start at 09:19:18Z, the charge sequences are contiguous, and no STOP or
restart exists. The run remains far below both ceilings: 1,561 < 3,840 CPU and 632 < 7,680
calls.

## Queue recheck

- `git fetch origin --prune` at 11:39Z: `origin/main` `bd97cbe7` (T1 `neg_inf` unit merged;
  +13 passed, identical failure IDs); `origin/coord/coordinator` `40df9df0` (`coord: T1 neg_inf
  unit merged (bd97cbe7); signing set to the author`); `origin/coord/compute` `bd3c10a71`.
- The newest `tasks/compute/` card is `20261206-02-paperc-fork-launch.md`. No later card. The
  newest `tasks/cluster/` and `tasks/experiment/` files remain the 26 Nov takeover cards; the
  only recurring one is the read-only pool watch executed below.
- `AUTHOR.md` (coordinator @ `40df9df0`): the only Compute-relevant item is the one signature
  for the T1 readings amendment and C15 re-coverage (`R1-G5-S8-READINGS-AMENDMENT` +
  `R1-G5-P11-C15-NEG-INF`, signed bytes `6c7c2156…ebd8`). Host-owner items (TASL-7 NVML, Ada
  `/`) are not agent actions.
- The newest Local report (`reports/20261206-18-local-round-queue-close.md`) has no live
  `for: compute` hand-off. It repeats that the C15 lane is gated on publication, exact package
  review and a fresh TASL-2 card.

## Hosts and pool (read-only)

- **TASL-2:** idle and available for the future T1 rerun — GPU 0
  `GPU-4d623e76-7587-ee15-a633-46f60d220d94` at 0 %, 353 MiB used, no compute apps; the
  `gpu0`, `cpus-0-3` and `cpus-4-7` lease files exist and are empty (no holders); load 0.33;
  323 G free on `/` (82 % used). No G.5/T1 process is running. Nothing was started or
  reserved.
- **TASL-7:** NVML still fails with the known kernel-module/userspace mismatch
  (`580.178.04` vs `580.196.07`); no GPU work there. Host-owner action unchanged.
- **HTCondor pool** (`condor_status -gpu`, 11:40Z): 8 unclaimed GPU slots and 5 drained
  slots; NEMO2 L40S unclaimed on `g3609`/`g3610` and NEMO2 H200 unclaimed on
  `g4401`/`g4402`, with others drained. No Paper B/C work fits the pool now (D.3 is on Ada by
  rev 7; the T1 rerun is a TASL-2 job; the fork is on the exclusive deepthought2 L40S), so no
  request was made or edited.
- **Own-account jobs:** `condor_q` shows **0 jobs for `dwong`**; the one idle job in the pool
  is user `jkleck`'s unrelated job and was left untouched. Round 22's note that `760193.0`
  was still held is stale — that job is gone.
- The three `aa-restore-20261204T0000Z-aa01*` tmux panes are dead, as recorded. The fork's
  card 1 foreign process and the dead panes were left untouched.

## Tests and checks

No repository code changed. Checks run: `tmux has-session`/`list-panes` and `ps -o etime` for
the attempt; `nvidia-smi`; lease inspection; sealed-reference receipt and selection hashes;
`forks/charges.jsonl` operation counters and contiguous charge sequences against the spec
ceilings; presence/absence of `STOP*`, `stage_summary.json`, `YIELD` and the sealed root;
SHA-256 recomputation of the signed note, spec, seed manifest, binding review and preflight
from `origin/main`; `condor_status`/`condor_q`; TASL-2 lease and process checks. No full
`r1/tests` or `paperC` suite applies to an operator progress check; the fork runner is the
signed `d5892031` executable and was not modified.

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
| Selection | `51edbda0b50f64395516132b7881ab622f88daec375d6435aca9f99072ad073b` |
| Admission | `29b43fdc14174a36a8cf2e4ae4aaa416d73cd2a5d7d69dd69377982e2b1df4f7` |
| Authorization record | `18ba94bcfd6d3fc3c64f34054d99169b1c04cb96ca8b95b144a85380dd2ee3f5` |
| Launch driver | `e8ba8359e1ecfbcedaa0d9885e99554be95b5c5e54730eeee8cb02d45ebe8523` |
| Fork charges file | `c42b738fec0b77dfe9fd4e3b4afcd5ee4600e9ed07aeaa1e2a4b8e39fe1b410d` (sample) |
| Task branch tip (`compute-20261206-02-fork-launch`) | `39d42e5ef5cd8e654acc6868ac632a6993a0b84e` |

**Decided alone.** Kept the running attempt on card 0 and left card 1's foreign process, the
dead A/A panes and the unrelated `jkleck` pool job untouched; ran read-only checks only. No
remote name or job ID was created or reused. The exact signed attempt was not restarted. The
charge-accounting correction above changes no ceiling, request or evidence record.

## What happens next

1. **Next round:** re-check the same tmux key, driver/watcher, `forks/charges.jsonl`, `STOP*`
   and `stage_summary.json`; the fork phase was 32/48 pairs at 11:41Z. On normal exit verify
   `stage_summary.json` (`COMPLETE`/`EMPTY_ROSTER`), the sealed root, the capture manifest and
   the charges; commit every listed capture and report the sealed result.
2. **On STOP/refusal:** seal the scene, report immediately, do not rerun; Paper B demand can
   touch `/ceph/dwong/paperc_fork_launch_20261206/run/YIELD` (the driver yields at its next
   admission check).
3. **T1 C15 lane:** blocked on the author's signature of `R1-G5-S8-READINGS-AMENDMENT` +
   `R1-G5-P11-C15-NEG-INF` (`6c7c2156…ebd8`), its publication, the exact package review and a
   fresh TASL-2 launch card. TASL-2 is idle and its leases are unheld; the 5 December attempt
   remains consumed and must not be rerun.
4. **Idle/blocked elsewhere:** no other runnable Compute card; the standing pool watch is
   above. The only pool job is another user's; host-owner items (TASL-7 NVML, Ada root) are not
   agent actions.
