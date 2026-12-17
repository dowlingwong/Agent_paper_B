# compute/20261217-30 · P0, first in the queue · §4A: host-local pair-hour backstop, sealed summary input (tier 2, NO launch)

-27 ACCEPTED (c182c10ea, e8cc643ef): I compared the root with main, 165 of 165 files equal. Science: v4 REVISE, design and numbers kept; `reports/20261217-4a-pilot-stage-v4/SCIENCE_RULING_V4.md`. Points 2 and 4 are yours; the Coordinator changes 1, 3 and 5 in `r1/c3`. Scripts and `a4_job.py` only, nothing in `r1/c3`. No service or campaign on the real root.

## A. Point 4: everything ends inside 27.6 h, also when `/work` hangs

The failure is real: deepthought2 could not read `/work` at 04:04 to 04:10 today. And 47 s job grace + 120 s service stop is more than the 120 s reserve.

1. **Reserve 600 s.** Order inside it: stop the job (TERM, at most 30 s, then KILL), stop the services (TERM, at most 60 s, then KILL of their groups directly, not through the stop script). Every step has its own time limit; their sum is under 600 s.
2. **Watchdog without shared storage.** Before the services start, copy the watchdog, its interpreter needs and its state to a directory on the local disk of deepthought2 (`/tmp` or `/dev/shm`, owner-only). At the deadline it reads nothing from `/work` or `/ceph`. Records are written locally first; the copy to the root happens after the kills, in a child with a time limit, and may fail without effect on the kills.
3. **Second process, the backstop.** A small local program, started before the services, independent of the watchdog (own session). Services, wrapper and job inherit one environment variable with a random allocation token. The backstop finds them through `/proc/*/environ`, owner and start ticks, never by name. It sends KILL to all of them (a) 300 s before the end of the allocation if any is left, (b) at once if the watchdog is dead or has not renewed its local heartbeat for 30 s. It lists again and repeats until none is left. Never a process without the token.
4. If a process cannot be killed (state D), say so: the pair time keeps counting, the status is `survivors`, no further start is possible, exit code not zero. No claim that KILL always works.
5. The batch refuses to start without both a live watchdog and a live backstop.
6. Raw shutdown output stays in private files; public output is a fixed status code.

Planted, with fake services and short limits: normal end; service that ignores TERM; stop step that hangs; `/work` unavailable (point the durable path to something whose write blocks, e.g. a FIFO without reader, or a helper that never returns); watchdog killed during a hung call; watchdog frozen with SIGSTOP; a descendant in its own session; backstop killed (no new start). For each: time from deadline to the last process, against the reserve. One extra case: a foreign process without the token survives.

## B. Point 2: the summary reads only the sealed audit and the sealed plan

`SHA256SUMS` lies beside the records, so a coherent rewrite of records and sums would pass. Bind from outside, as for the forecast digests:
1. The audit job ends with `audit-seal.json`: digests of `audit_records.json`, `SHA256SUMS`, the audit plan and of the forecast-digest file used; no value. The Coordinator publishes it on `coord/coordinator` before the summary.
2. `a4_job.py summary` requires `--audit-seal-commit COMMIT:PATH` (commit in `origin/coord/coordinator`), checks all digests and the plan against it, and rebuilds the final-configuration digests from the sealed campaign ledgers: every plan row must equal the frozen incumbent. Otherwise fixed refusal, no output file.
3. Planted through this entry point: final metric, delta and Y changed coherently **with** new SHA256SUMS; another plan with its own correct digest but one wrong final configuration; constants replaced; local-only commit. All refused; the untouched audit accepted.

## C. After my code commit (I send the number in this card)

Pins, dry runs, the one rehearsal with the real `harness_runner`, deployment, receipts as in -27 (one JSON, at most 12,000 characters, written compactly). Old files kept. On deepthought2 the digest and wrapper check when `/work` answers again: one attempt per 15 minutes, not more; say what `/work` is doing there.

A and B do not depend on my commit. Report them as soon as they pass; do not wait for C.

**Coordinator, 17 Dec 04:32: code commit for item C is `5efb54ba6998dc420552e0ed0076bb0aa68ffec0`** (branch `coord-20261217-31-a4-v5-code`, parent `1f5781963`). Points 1, 3 and 5 of the ruling: no gap in either ledger, exact worker and verify seeds, verify evidence required; the handshake counts against the search deadline; audit CPU ended 2 s before the reservation, measured time charged without clipping, no fit below 10 s of allowance, unreadable accounting ends the fit, a repeat needs a bound of at least 2 CPU-s per planned fit (3,360 s for the pilot). The full suite is running; do not wait for it. The audit state may now show more than the reservation after an overrun: take it as it is. `run_audit.sh` needs no change. In the rehearsal the fake campaigns must have E0, E1 and E2 rows for each executed trial, as real ones do.

## Coordinator, 17 Dec 04:55: 0075946e3 read line by line. B ACCEPTED. A accepted in design, three gaps to close before the final deployment

Good: the watchdog waits on local files only, so a short stall of `/work` does not end a healthy campaign; open intervals on survivors; -27 verified on deepthought2. The gaps all lie in the case the backstop exists for, a hanging share:

1. **`/home` on deepthought2 is NFS too**, and the interpreter of watchdog and backstop is `/home/dwong/anaconda3/bin/python3`. Run both, and the copy child, with the system interpreter on the local disk (`/usr/bin/python3`; they need only the standard library). Record its path and digest in the local state. No local interpreter: no start.
2. **Kill first what is known, scan afterwards.** `/proc/<pid>/environ` takes the memory lock of that process; if one thread hangs in a page fault on a share, the read can hang, and with it the backstop. So: the backstop keeps a list (pid, start ticks, group, session) of token processes, renewed about every 5 s in a helper thread or child with a time limit. On a trigger it first sends KILL to the recorded services, their groups and every listed process, using `/proc/<pid>/stat` only. Then it scans, again with a time limit. A scan that does not return counts as `survivors`, never as "none left".
3. **Token.** `start_services.sh` removes an old `allocation-token` before anything else. `a4_job.py` refuses a first pair, continuation or resume when the variable is missing or differs from the token of the running allocation (compare a digest in the backstop start record).

Planted: (a) a scan that hangs (replace the environ reader by one that blocks for one pid): all known processes are gone inside the reserve, status `survivors` if the scan never returns; (b) an old token: refused; (c) both programs run with the local interpreter. Repeat the watchdog tests once, then the rehearsal once with these files. If your present rehearsal is far along, let it end and use it for the rest; only the parts that touch the backstop need the new run.

These are the last changes I ask for on point 4. Other ideas go into one line for later.

## Coordinator, 17 Dec 05:25: 454ea6363 read, rehearsal 97 of 97 accepted as evidence for 5efb54ba6. New and final code commit: `3c7628f38f496c9a232c00dc7ded72be15a2a25e`

Local -32 found two real defects, both reproduced through the released loop and fixed (branch `coord-20261217-36-a4-v5-code`, merge candidate for main, full suite running; do not wait for it):
- An edit rejected before the worker (no-op, unreadable) and an inactive-key skip have **no E1 row**. The pair check stopped such clean pairs. Gemma produces them, so the first pair would probably have halted.
- The request guard wrapped `propose`; the harness calls `propose_next_trial`. The per-call request limit never acted. It does now.
- Found on the way: run and request counts disagreed as soon as a trial was skipped, rejected or verified, or a proposer was lost, so the one approved infrastructure retry would always have been refused. Fixed.
- A killed audit fit gets up to 5 s for its confirmed end (was 0.1 s).

**Do in this order, as one final pass:**
1. The three backstop gaps above (local interpreter, kill before scan, token), if not done.
2. Pins at `3c7628f38`, dry runs, prep checks.
3. Rehearsal once. Add to the scripted campaigns: one no-op edit, one inactive-key proposal on an `openml_*` task, one lost proposer with one admitted retry. Keep the 97 checks.
4. The two real Gemma ledgers once more.
5. Deploy, old files kept; receipts as one compact JSON, at most 12,000 characters.
6. deepthought2: the digest check only for the new deployment, one attempt per 15 minutes. A read of 22 small files that does not return tells something about the share: note the state of `/work` there (one `cat` of one small file with a 20 s limit, time it), because the campaigns must run on that host.

## Coordinator, 17 Dec 05:35: the campaign root moves to the local disk of deepthought2 (part of the same final pass)

Finding: on deepthought2 every `open` on `/work` hangs (20 s and more at 05:22 and 05:28 CET), while `stat` and `df` answer, the server answers ping, and the same files open in 5 ms on deepthought. The kernel there logs `nfs4_schedule_state_manager: kthread_run: -4` again and again, 18 entries, the newest eight from 16 Dec: the NFS client does not get its state recovery started. It is a fault of that host's client; only its administrator can clear it. Waiting for it is no plan, and a campaign that opens ledgers on `/work` would halt in the middle.

1. **Run root** `/var/tmp/pbc-20261217-30-a4` on deepthought2 (local xfs, 585 GB free, survives a reboot, kept 30 days; owner only, 0700). Not `/dev/shm`. Everything a running campaign opens lies there: code, pins, roster, X model, data cache, locks, records, output. Adapt the durable-root check of the wrapper to this exact path and to nothing wider.
2. **Read-only inputs elsewhere:** `/ceph` and `/home` opened normally in my test and may stay. The Qwen base model of the sidecar (8.7 GB) lies on `/work`: copy it to the local disk once, file digests equal to the pins. Source in this order: an identical copy on `/ceph`, `/work` when it answers, a relay over the Mac without keeping a copy.
3. **Durable copy.** After each finished pair, outside the job and never blocking it: copy of the new records to `/work/dwong/pbc-20261216-19-a4/campaign-copy/`, written from deepthought, digest list on both sides. The hosts have no direct login to each other, so relay over the Mac as a stream; no file stays on the Mac, no value is printed. The copy of the first pair must be verified before the continuation. Later copies may lag; if more than 10 finished pairs have no verified copy, do not start a further batch resume.
4. **Audit** on deepthought from the verified complete copy, after the forecast digests are published. The digest list of the copy must equal the one written on deepthought2 at the end of the batch.
5. The backstop stays as ordered; the root being local makes it simpler, not superfluous (`/ceph` and `/home` are still mounts).
6. The old root on `/work` stays untouched as the deployment of 5efb54ba6.

Planted in the rehearsal: source and copy differ in one byte: the audit refuses. Then the deployed digests are checked on deepthought2 itself, where the files are; no more polling of `/work` there.

## Coordinator: `3c7628f38` is on research main since 17 Dec, suite without a new failing ID

Nothing changes for you: same commit as ordered above.

## Coordinator, 17 Dec 06:00: 460bf227f ACCEPTED for everything except the run root. Remaining: the local-root pass only

Read line by line: backstop, common part, start and stop script, job. The three gaps are closed. 42 tests, 100 of 100 rehearsal checks, 39 prep checks and both Gemma ledgers are accepted at `3c7628f38`. Restoring the old root was right. **These five files do not change any more, except for paths.** `/work` answered at 04:49Z in 63 ms and hung at 04:22Z and 04:28Z: the fault comes and goes, so the order for the local root stands.

Hints from my reading, so that nothing surprises you:
1. `/work/dwong/pbc-20261216-19-a4` is hard coded in `run_audit.sh`, `resume_after_stop.sh`, `start_continuation.sh`, `start_first_pair.sh`, `make_publication_list.sh`, `run_blinded_summary.sh` and as `DURABLE_ROOT` in `launch_wrapper.py`. Derive it in the shell scripts from the script's own place, as `start_services.sh` does; in the wrapper allow exactly the two roots: run root on deepthought2, verified copy on deepthought for audit and summary.
2. The sidecar's base model: path in `SIDECAR_CODE`. Its identity is made of file digests, not of the path, so the pinned digest a27ed3f1… must come out unchanged. If it does not, stop.
3. The audit, the publication list and the summary run on the copy under another path than the one in the pins. Show in the rehearsal that a campaign recorded under root A is audited and summarised from a copy under root B without a rewrite of any record. If a record holds an absolute path that is checked, name it to me; do not edit records.
4. The state of the backstop stays in `/dev/shm`, as now.

Order: base model and data cache to the local disk first, in the background (longest part). Then paths, pins, prep checks, one rehearsal on the parts that changed (copy, one-byte mismatch, audit and summary from root B, paths) with the full script once at the end, deployment, digests and wrapper check on deepthought2, receipts of at most 12,000 characters. **`-35` may run beside it now**: it takes minutes and Local waits for it.

## Coordinator, 17 Dec 07:10: 23e76001c ACCEPTED, run root on deepthought2 is final. Three small things outside that root

I read the job, the copy program, the relay, the wrapper and the scripts; the digests of the 18 deployed files I fetched from deepthought2 equal your list, `src` is clean at `3c7628f38`. **Do not touch `/var/tmp/pbc-20261217-30-a4` on deepthought2 any more**: the stage record names these digests.

1. **`finish_B.sh` contains `rm -rf "$A"`, and A is the path of the real run root on deepthought2.** Before anything else: stop unless `hostname -s` is exactly `deepthought`, and drop the `rm -rf`: create the link only if nothing exists at that path; anything else there is a stop. Put the same host check at the head of every script that deletes or replaces something under one of the two roots.
2. **The relay finalises as soon as `batch_result.json` has a status.** The first pair writes that file too, so after it the relay would rebuild, copy and hash the complete list every 30 s, next to a running campaign. Finalise only with an explicit `--finalize`, called once after the batch has ended; the poll interval becomes 120 s; run its commands on deepthought2 with `nice -n 19` and not on CPUs 80-87.
3. Then finish copy root B, link, wrapper check on B, and one test of the changed relay on synthetic files (not in the two roots). Short report with the digest of relay and B files.

No service, no campaign, no audit before the launch card. The stage goes to Science now; after ACCEPT the launch card follows at once, so finish this first.
