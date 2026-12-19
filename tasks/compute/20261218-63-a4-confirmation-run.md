# compute/20261218-63 — P0 · §4A confirmation: install, first start, continuation, end (tier 3)

for: compute · released 16:56 CET 18 Dec. PLAN row R1-B-4A-CONFIRMATION with the author's budget decision is on research main `36bf9ed9e7091449a436b42dcdff83ed3a423636` (stage records and rulings at `f8a4762cb`). Science's conditions before any start: confirm current authority (this row) and remaining allowances, and verify installation of the approved pins and patched `a4_job.py` (release patch `49663e61d54c2e17d87133c685706c008f87f70a334c25436ccf54468c506b92`).

Authority: Science ACCEPT case 20261218-b-4a-confirmation-v3 (request 1efcefb8…), PLAN row R1-B-4A-CONFIRMATION. Code e968cc0e555d6523a2ddc6740758e28b41d6cbe7. Roots: A `/var/tmp/pbc-20261218-59-a4c` (deepthought2), B `/work/dwong/pbc-20261218-59-a4c/campaign-copy` (deepthought). Hard totals: 243.313125 pair-hours, 21,714 charged runs, 86,856 requests (retries included, lost service or transport only, at most two attempts), 13,160 audit fits, 33.68 audit CPU-h. Hardware as the pilot: L40S 0 proposer, L40S 1 sidecar, CPUs 80-87, one campaign at a time.

0. **Install, both roots:** `pins-full.json` = 199b9e76077426ed766962d5e3007d2cc55efe4d2ce32eb12a552fec2defb4e6, `pins-first-pair.json` = 28c0a90ba59289f02ece14638e3d5b08575ec3ee65646a8f201126b80015e582, patched `a4_job.py` = 5aaeaeaf63919de57893d3bd35061b1e6478fead992f2048f3f07bc321977f32; `src` clean at e968cc0e5; the deployed digest list; boot id recorded. Dry run gives the manifest list digests of v3 (A cbc46ea5… / 23adf92f…, B b33d0911… / c4f5725d…). Any difference: no start, report.
1. **Anchor** session `pbc-a4c-anchor` on deepthought2 first; keep it until the services are stopped for good. `start_services.sh`, relay (as relay-2 of the pilot, new log), then `start_first_pair.sh pbc-20261218-63-first-start`. Return code after one minute, then every 5 minutes.
2. **First start (3 campaigns F, L, X of digits_mlp__s11100001): outcome-blind technical check**, then **stop and report**: three COMPLETE, three pair checks pass, fallback count, copies verified on both hosts, no metric in any public file, pair-hours used. I accept before the continuation.
3. (After my acceptance) `start_continuation.sh pbc-20261218-63-continuation`; watcher as in the pilot (10 min, wake on end, STOP, lost service, relay > 2 pairs behind, no new terminal for 45 min); short report every ~100 campaigns or 12 h.
4. **Normal end (987 COMPLETE or terminal):** `stop_services.sh` first; relay to the last verified copy; **then the relay's `--finalize` once** (final list, FINAL.json on both roots, verify-list on both); close relay and anchor; forecast-digest script; check schema and count (987 ledgers plus any retry attempts); report the file. **Do not start the audit**; it has its own card.
5. Any STOP: stop services, leave everything, report code and class. After a host restart nothing starts again without a new decision. No outcome value is opened or printed at any step.

6. **Side item, read-only, while the first start runs (never ahead of steps 0–2):** the author asks whether the GPU work on deepthought2 can go through HTCondor to get more capacity. Report only: is deepthought2 (and deepthought, ada, tasl-2, tasl-7) an HTCondor execute node; `condor_status` GPU slots per machine (device name, memory, count, whether claimed by others); whether any *second* pair of L40S-class cards exists in the pool that could run a campaign under the same pins. No submission, no reservation, no change to the running stage.

## Addendum 1 · 17:24 CET · side item 6 made concrete (still read-only, still after steps 0–2)

The author says the HTCondor pool has L40S and probably A100. For each GPU machine in the pool report: card model and memory, cards per machine and whether one job can claim **two cards on the same machine** (proposer + sidecar need that); whether those slots are partitionable/dynamic or static; preemption, eviction or maximum-runtime policy (a preempted campaign costs a retry within our ceilings); whether jobs see `/work` and the model weights the pilot used, the container or venv path, and network reach to deepthought for the relay; current claims by other users and recent queue wait. No `condor_submit`, no reservation, no test job. I use this to decide whether to ask Science for an amendment that runs part of the continuation on a second L40S pair (same card type, each start's F, L and X on one pair); A100 would need an equivalence check first and is not assumed.

## Addendum 2 · 17:30 CET · first start accepted; continuation released

Report `coord/compute` 0af2f6564 accepted on reading: step 0 equal to v3 on both roots, first start 3/3 COMPLETE first attempt, pair check pass, 60 runs / 61 requests, 0 fallbacks, copies verified, no metric in public files, 0.264 pair-hours used, services stopped cleanly. **Do step 3 now** (services, relay, continuation `pbc-20261218-63-continuation`, watcher), then step 4 at the end. Survey noted: no second L40S pair; no HTCondor change.

The author is moving the Compute role to another model. The run on the hosts must not depend on your agent session: watcher and relay live in host tmux; keep the hand-off file `reports/` current (session names, pids, roots, last verified campaign, pair-hours used) so a new session can take over the watch without starting anything twice.

## Addendum 3 · 12:54 CET 19 Dec 2026 · Ceph entry headroom check (read-only; priority, low cost)

Compute -77 addendum 15 read `/ceph/dwong` at **1,454,105 of 1,500,000 entries**, which is 96.9% of the limit, with about 45,900 entries of headroom. Answer read-only, without touching the -63 processes or roots:
1. Does `/work/dwong` (Root B, the durable copy) or any -63 path count toward the `/ceph/dwong` quota? Check the filesystem with `df`/`stat -f` and the Ceph xattrs.
2. If yes: the -63 entry growth per completed attempt, and the projected entries at the -63 budget end (243.3 pair-h), against the headroom.
3. Which other running or queued B/C work writes there. §4F on TOpAS and D.3c on TASL-2/7 should not.

Report the numbers only. **Do not delete, move or repoint anything**: under ABC-STORAGE, removal needs separate author approval. If the projection crosses about 90% of the headroom before -63 ends, say so plainly so that the Coordinator can put the decision to the author.
