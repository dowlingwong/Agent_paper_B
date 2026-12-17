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
