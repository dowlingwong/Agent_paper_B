# compute/20261217-45 — P0 · §4A variance pilot: services, first pair, outcome-blind technical check

for: compute · released 17:09 CET · **LAUNCH AUTHORIZED** for the steps below (tier 3). Science ACCEPT: `reports/20261217-4a-pilot-stage-v10/SCIENCE_RULING.md`. PLAN row on main 451787bb1.

Authority: PLAN row R1-B-4A-VARIANCE-PILOT, Science request 20261217-b-4a-variance-pilot-v10, digest 2aca3c88e3012f03d9ac07afbb859f4cc4256f965c0257a5fea66435804c83c2. Root `/var/tmp/pbc-20261217-39-a4` on deepthought2, code 61499926743081aa83d500a1870dc566721a8db9, pins 41aca36bc1ae25013851ba228ce59607f81bf3cd1e8dddb74628fba99266bb05 (all) and 7c65606c638683640704c470549cc956e84a95572c92376ff4c27a3758fdb15a (first pair).

1. **Before the start, on deepthought2:** read PAUSED, holder and STOPs; `final_sha256.txt` is that of your report -54; then all digests of `final_sha256.txt`, `src` clean at the commit, no output directory, both L40S free enough for the pins, CPUs 80-87, free bytes and entries. On deepthought: copy root, link, wrapper check. Anything that differs: no start, report. No bulk copy on `/var/tmp` in the half hour before the start.
2. `scripts/start_services.sh` inside a detached tmux session, stdout and stderr into files under a folder of your own with mode 0700. Four start records, health of both services, pinned A5 digest a27ed3f1…. Pair-hours run from the first record. **If it fails:** `scripts/stop_services.sh` at once, check that no start record is open and no process of ours is left, report, start again once. A second failure in a row: stop and report. Never go on to step 4 after a failed start.
   Open one tmux session of ours on deepthought2 (`pbc-a4-anchor`) first and keep it until the services are stopped for good: every scope lives only while a session of ours lives. `A4_WATCHDOG_MARGIN_SECONDS` must be unset. `lease-records` must be empty before the first start; afterwards one scope record per start script, with the cutoff. Report unit names and cutoff times.
3. Start the relay on the Mac (interval 120 s, no finalisation).
4. `scripts/start_first_pair.sh pbc-20261217-45-first-pair`. Job name in the journal before submission. Check every 5 minutes at most, over one connection.
5. **Technical check without outcome values:** both terminal records COMPLETE, pair check pass, counts of runs and requests against the limits and against both records, fallback forecasts, wall time per campaign, digests, copy of the pair verified on both sides. **Do not open or print** metrics, increments, kept or final values, ledger rows, worker logs or forecasts, nor any file in the campaign folders; use the scripts' own checks. Exit codes, status names, counts, times and digests only. If a value appears on a screen anyway, stop, do not repeat it, report where.
6. Report at once. **Do not start the continuation**: I accept the first pair, then you go on. The services may stay up for at most 30 minutes while you wait for my answer, then stop them with `stop_services.sh`; that time counts as pair-hours.

**Restart of the host:** the scripts refuse every later start. Do not move or edit a record to get past that; report, the question goes to Science.

Any STOP: leave everything as it is, stop the services, report code and class. No retry except the one that the batch itself admits for a lost service or transport. Nothing is repaired on the run root.

At 17:09 CET I saw 32.2 and 32.1 GB free on the cards (card 1 in use by another user), CPUs 80-87 usable, root without output. Check again yourself. Two attempts only for an eligible infrastructure failure as the batch defines it; search divergence is charged and never retried. The audit, its publications and the continuation get their own short card after the first pair.

## Addendum 1 · 17:24 CET · first pair refused before any campaign (rc 78): stop the services now

`start_first_pair.sh` ended at once: free memory 10,611 < 23,608 MiB and 23,386 < 11,390 (second one passes). Cause: `lease_runner.py` compares the floor meant for the time before the services start with the free memory after our own services have taken theirs. It must refuse every time. Not a fault of the host and not a campaign attempt: no `batch-output`, no run, no request.

1. **Now:** `scripts/stop_services.sh`, stop the relay, check that no start record is open and none of our processes is left. Pair-hours from 17:21:40 until the stop count.
2. Keep every record on the root as it is: `lease-records`, `service-records`, `service-logs`, `allocation-token`. Edit nothing there.
3. **Do not try again and do not change the script.** The Coordinator writes the fix; a changed deployed file needs a Science check first. Report: times, pair-hours used, unit names, memory taken by each service per card, and the memory of other users.

## Addendum 2 · 17:29 CET · amendment 1 accepted: deploy three files, then the second start · **LAUNCH AUTHORIZED**

Science ACCEPT `reports/20261217-4a-pilot-amendment-1/SCIENCE_RULING.md`, PLAN row R1-B-4A-VARIANCE-PILOT-A1 on main e9789a39d. These digests replace those of the card. Supersedes "do not try again" in addendum 1; its points 1 and 2 stay and come first.

1. **Stop first** (addendum 1, point 1), if not done. All four start records closed, relay stopped, no process or scope of ours. Pair-hours used, from `a4_job._used_pair_hours()`.
2. **Deploy** from `reports/20261217-4a-pilot-amendment-1/files/` in both roots, A first: `lease_runner.py` ba59d6d2…, `pins-full.json` 5d05bd17…, `pins-first-pair.json` ef7447f4…. Keep the old three beside your report, not in the root. Nothing else changes; the records of the first start stay where they are.
3. **Check:** 25 digests, `src` clean at 614999267, prep (a check that wants a root without records may name only the records of the first start), wrapper check including the new field `own_services_memory_mib` of the lease record, dry run: ordered manifest digests abadab0d… and aaf4e3c6… as before; boot id still 35895e6e-…; no `batch-output`; copy root and link on deepthought. A difference: no start, report.
4. **Second and last start:** anchor session, `start_services.sh`, relay, then `start_first_pair.sh pbc-20261217-45-first-pair-2`. Look at its return code after **one minute**, then every 5 minutes; an early end must not leave the services idle.
5. From there steps 5 and 6 of the card. **Any further refusal:** stop the services at once, no third start, report the message.
