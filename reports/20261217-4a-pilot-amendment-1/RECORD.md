# §4A variance pilot · amendment 1 to the accepted stage v10 · lease check counts our own services

Case 20261217-b-4a-variance-pilot-v10-amendment-1. Base: your ACCEPT of 20261217-b-4a-variance-pilot-v10 (request 2aca3c88…), PLAN row R1-B-4A-VARIANCE-PILOT. Only the files below change.

## What happened (17 Dec, CET)

- 17:21:40 services started on the approved root with the real models. Four start records, both health checks ok, the A5 service reports the pinned digest a27ed3f1…. This was the checkpoint that no rehearsal had shown; it passed.
- 17:23:47 `start_first_pair.sh` ended at once with code 78: `free memory below pinned floors: proposer 10611<23608 sidecar 23386<11390`. The sidecar card is above its floor; the proposer card is the cause.
- No campaign, run, request, forecast or audit fit: there is no `batch-output` folder and no lease record of a job. The services are stopped by order; their time counts as pair-hours from 17:21:40 to the stop records.

## Cause

`lease_runner.py` compares the free memory of each card with the floor that the services need **before** they start (23,608 and 11,390 MiB). At that moment our own services already run and hold 21,560 and 8,688 MiB. On this host the check can hardly ever pass. The batch has its own floor for running services (2,048 MiB) and is right.

Why no rehearsal showed it: `nvidia-smi` was replaced in all of them (said in each stage record, section 7), by readings without our services' memory.

## Change

`lease_runner.py`: what our own running services hold on a card is added to the free memory before the comparison with the same floors. A process counts only if a start record of this root for proposer or sidecar names it, with the same start time and alive, or if it runs below such a process. Memory of any other user never counts. The running lease record gains one field with the two numbers. Floors, locks, order and all else stay.

The pin files name the digest of this file, so one line changes in each:

| File | accepted | amended |
|---|---|---|
| lease_runner.py | e0d2d82fb537584fc1d78bd1dca65afcbd4e89591b94935bfb4c083eeb6a4596 | ba59d6d2e472040e2de64be251f616af82cf01a183562cd4f0f56266b9a56198 |
| pins-full.json | 41aca36bc1ae25013851ba228ce59607f81bf3cd1e8dddb74628fba99266bb05 | 5d05bd1710243054a57a856f8a1f3f43a4dbb68320815d0849a39a0230f64ceb |
| pins-first-pair.json | 7c65606c638683640704c470549cc956e84a95572c92376ff4c27a3758fdb15a | ef7447f46182d4a9b000417b44135141cfb1fc96d28e03e7d7336d18d30b781a |

Code commit, arms, seeds, roster, limits, scripts, job, analysis: unchanged.

## Checks

- **Real cards, real services (17:25, read only, while they ran):** proposer 10,611 free + 21,560 own = 32,171 against 23,608: pass; sidecar 23,386 + 8,688 = 32,074 against 11,390: pass. With an empty record folder the old refusal returns. Two processes of other users on card 0 (12,484 and 794 MiB) and one on card 1 (13,380 MiB) were not counted.
- **Linux tests** (`test_a4_lease_memory.py`, 4 passed): services and their children count, others do not; no record, a reused process number or a dead service count nothing; the whole wrapper passes with the real numbers and refuses with code 78 when another user takes 9,000 MiB more.

## Before the second start

Compute replaces these three files in both roots, A first, and keeps the records of the first start. Prep and wrapper checks, all 25 digests, the ordered manifest digests equal to those of v10 (abadab0d… and aaf4e3c6…), no `batch-output`. Any difference: no start.

Then the second start of the services under the rule in section 7 of v10. A further refusal: stop, and a joint search for the cause before any third start.

Still never shown with real models: the campaign itself. The first pair is that check, as you accepted.
