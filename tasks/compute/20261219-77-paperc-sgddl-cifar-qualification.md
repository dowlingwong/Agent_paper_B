# compute/20261219-77 — P0 (C) · SGD-DL CIFAR train-only restoration: environment and 100-epoch qualification on TASL-7 4090 (tier 2 now)

for: compute · written 01:52 CET 19 Dec · after -76's qualification; needs Local -78's code.

Authority: owner instruction of 19 Dec relayed by Codex ("我同意你说的建议并行的三件事，以及新资源分配。去做，修改现有实验顺序和新增计算预算，修改 runbook，启动新实验"), recorded by Codex as R1-BC-PARALLEL-DEC19 (PLAN, runbook, canon on `codex/bc-parallel-20261219`, merged on delivery). It supersedes "after §4A" and "Mac only" **for these three work items only**. **-63 stays untouched and first**; nothing here may touch deepthought2's L40S pair, the confirmation roots, or charge anything to -63. Engineering and qualification (tier 2) launch now; any evidence stage starts only after Science ACCEPT and its PLAN row, which I obtain. Count every failed attempt against the cap. All remote submissions are recorded with their IDs in your report.

**Cap (C): 2.25 GPU-hours including all checks and failed attempts.** On the TASL-7 RTX 4090 under its own lease (D.3c's lease first when both are ready): build the environment for Local -78's train-only restoration code, verify checkpoint save/restore byte-equal, and run one **100-epoch qualification** on the CIFAR training split only (no official test split is touched or loaded). Report environment digest, epoch time, GPU-hours, determinism of restore, and the measured cost of one development root. **The development run (at most 64 roots) starts only after Science ACCEPT and PLAN**, which I obtain from your report and Local's.

## Addendum 1 · 01:56 CET 19 Dec · scope (R1-BC-PARALLEL-DEC19)

Single training split, **two engineering roots and three actions**, 100 epoch units, then at most 64 development roots, all within 2.25 GPU-h. Stage the environment on TASL-7 now, even before Local -78's code arrives and while -75 waits. No official test. One stage decision and PLAN entry per evidence block (I obtain them).

## Addendum 2 · 01:56 CET 19 Dec · implementation by Codex (owner relay)

**The restoration code comes from Codex** (separate branch, posted on `coord/infra`), not from Local; Local reviews it. Stage the environment now; run the restoration qualification with Codex's code once posted and I add its tip here. You remain the only remote submitter.

## Addendum 3 · 02:02 CET 19 Dec · Codex's restoration code is posted — run the engineering check

Branch `codex/bc-sgddl-restore-20261219` at **821ad18f54f610b484ac81fceb20ffeffd3c66bb** (parent research main 710ca9c14); note `coord/infra` 446999cd2 `reports/20261219-06-c-sgddl-restore.md` (script SHA-256 9fa712b5…). Follow that note exactly: fresh output directory; receipt pins interpreter, code bytes, package versions, machine, GPU UUID, CUDA libraries; check card and lease, prediction digest before any validation map, seed collision checks against existing registries; `CUBLAS_WORKSPACE_CONFIG=:4096:8`, single threads, `CUDA_VISIBLE_DEVICES=$LEASED_UUID`; command `python3 -B r1/c3/sgd_dl_restore.py --device cuda --commit 821ad18f… --train-dir "$TRAIN_ONLY" --out "$FRESH_OUT"`; CIFAR-10 `data_batch_1`…`data_batch_5` only (reject wrong checksums or symlinks; no official test access); engineering roots 0 and 1 only. PASS needs all 100 epoch units with live branches and both reloads identical as the note lists. Record actual card time (estimate 0.042–0.111 GPU-h). The 64-root pilot needs Local's development logic, a stage ACCEPT and PLAN. Inside the 2.25 GPU-h cap.

## Addendum 4 · 02:03 CET 19 Dec · OWNERSHIP CHANGE: this one unit goes to Codex as temporary sole operator

Checked before handoff (02:03): Compute's journal (`.compute-supervisor/round.json`, round of 00:48Z) has **no -77 intent and no -77 job**; Compute is still on -69 addendum 5 (Mac) and has not read -75/-76/-77. Lease check: D.3c (-76) has not started and holds no TASL-7 lease; nothing of -63 is on TASL-7.

**From now on only Codex operates the -77 engineering qualification** (one 100-epoch restoration run, engineering roots 0 and 1, code `codex/bc-sgddl-restore-20261219` @ 821ad18f5; no scientific pilot). **Compute must not submit, start or touch anything for -77**, and keeps every other submission: -75, -76, and later the 64-root pilot.

Codex's terms (as offered): a unique fresh job root on TASL-7; a bounded **0.5 GPU-hour** reservation inside the C cap of 2.25 GPU-h (failed attempts count); lock the 4090 and a checked CPU group that does not overlap any -76 TASL-7 CPU use (Compute: when you start -76 on TASL-7, read Codex's lock first and use disjoint CPUs); a durable attempt journal on `coord/infra` **before** launch; official CIFAR-10 training batches only from `r1_tracks/t1_tasl/data/mlab_cifar10/torchvision_raw/cifar-10-batches-py` (data_batch_1…5; checksums verified, no symlinks, no test batch); the measured receipt to the Coordinator and to Compute. The unit returns to Compute after the receipt.

## Addendum 5 · 02:08 CET 19 Dec · for your information: Codex's prelaunch journal (`coord/infra` 34da0a6a2)

INTENT, single attempt `pbc-20261219-77-restore-01` on TASL-7 (`~/r1_tracks/` of that name); 0.500 GPU-h reserved of 2.25; GPU 0 (UUID …4b92654babb1) and **CPUs 4–7** under `r1_locks/gpu0.lock` and `cpus-4-7.lock`; 1,700 s task timeout, outer 1,770 s; no automatic replay. **For -76 on TASL-7: do not use GPU 0 or CPUs 4–7 while those locks are held.** You do nothing for -77 until Codex releases ownership with the receipt.

## Addendum 6 · 02:09 CET 19 Dec · -77 engineering PASS (Codex); unit returned to Compute

Receipt `coord/infra` 320e28a91 accepted on reading: `pbc-20261219-77-restore-01` on TASL-7 ended 01:08:48 UTC exit 0; 100/100 epoch units on both engineering roots, all six root/action combinations, both fresh reloads identical to the live branch, 90 branch trace files byte-equal in triples, test loader denied, no metric released; held 64.34 s, **charge 0.017873252 GPU-h** (C remaining 2.232126748 of 2.25); GPU 0 and CPUs 4–7 locks released. Results on TASL-7 `~/r1_tracks/pbc-20261219-77-restore-01/results` (digests in the receipt). **Do not repeat the qualification.** The unit is back with Compute for the later 64-root development pilot (estimate ≈0.229 GPU-h plus overhead), which needs Local's pilot logic, a stage ACCEPT and PLAN.

## Addendum 7 · 02:45 CET 19 Dec · pilot stage bounds (Science REVISE item 3) — after the -75 corrected submission

For the 64-root pilot (`reports/20261219-c-sgddl-pilot-stage/STAGE_REQUEST.md`, code 88a072a6), write `reports/20261219-77-pilot-bounds.md` on `coord/compute` with:
- **Bounds:** CPUs (one disjoint set on TASL-7, e.g. 4–7, locked), host RAM limit, GPU memory (−77 peak 740 MB), storage (measure the −77 results directory per root, ×32 roots per prefix, with 2× headroom; check free space), **no API calls**, task wall timeout.
- **Recovery rule, chosen by the Coordinator: no resumption.** One attempt. On an infrastructure failure, or a release of the card for a ready D.3c pair (only at a complete root boundary), the pilot **stops incomplete**: completed roots and the failure are kept and reported, the missing roots are reported as not run, nothing is resumed or replaced in this stage. Make sure the launcher has no automatic retry.
- **Cost guard against actual spend:** before launch, booked spend (0.017873252) plus the whole 64-root estimate plus 0.5 guard must fit in 2.25; the job's hard wall timeout must keep actual held time within the remaining balance.
- **Pre-admission checks you will run:** deployed `git rev-parse HEAD` = 88a072a6; environment equal to the −77 receipt (Python, torch, CUDA, driver, cuDNN); exactly one visible GPU matching the lease; seed roster digest `7c46a5bd…`; train-file, order and split digests; attempt ledger; remaining balance. −77 reuse only if every dependency matches.
- **Raw-trace verification:** after the run, verify trace completeness and hashes for every root and action and publish the manifest.

## Addendum 8 · 05:48 CET 19 Dec · Science REVISE r3 on the pilot stage: the completion verifier and the interruption checks (CPU only)

Stage request amendment 4 (`reports/20261219-c-sgddl-pilot-stage/STAGE_REQUEST.md` §9, item 2) needs from you, as the only implementer:
1. **Write the post-run verifier and launch wrapper** that classify roots.
   - **Complete:** `root_record.json` parses and agrees with your -77 trace requirements: every listed trace exists, its SHA-256 matches, the -77 `complete.json` matches, and the counts and checkpoint digest are consistent across the three actions.
   - **Interrupted:** preserved, unscored, and listed with the reason.
   - **Unstarted:** no directory.
   - **Empty roots:** valid when their prefix-failure record validates.
   - **Watchdog kill:** the wrapper writes `STOP_WRAPPER.json` with the signal, the time and the last root directory.
   - **Code:** the pilot code at 395783f8d stays unchanged.
2. **Exercise the deployed CLI under that wrapper** on CPU with synthetic data, with kills at four points:
   - (a) mid-root, during an epoch;
   - (b) during completion, including a truncated `root_record.json`;
   - (c) between roots;
   - (d) wrapper-only SIGKILL, with no in-process `STOP.json`.

   Publish the four receipts and the expected and actual classifications.
3. **Also check before admission** (amendment 3 item 1): confirm the 32/32 allocation and the scoring on the deployed tree at 395783f8d, using the affected tests.
4. **Admission rule** (amendment 4 item 1): immediately before submission, check that D.3c has no stage ACCEPT and no PLAN row. If it has both, do not submit.

**Order.** Do this after -75 addendum 24 (the §4F stage record). Local reviews it afterwards (-78 addendum 10).

## Addendum 9 · 06:10 CET 19 Dec · Science REVISE r4 on the pilot stage, items 1–2

1. **Freshness of the admission record** (`sgd_dl_pilot_wrapper.py`).
   - **Age:** implement and test a 10-minute age check. Reject malformed timestamps, timestamps in the future (beyond 2 s of skew), and stale ones.
   - **Binding:** bind the record to the current `docs/r1/PLAN.md` commit and the Science case IDs it read, and make the wrapper verify both.
   - **Refusal:** an ACCEPT or a PLAN row for D.3c refuses admission.
   - **Tests:** add them.
2. **Pinning and a real-host check.**
   - **Pins:** pin the final wrapper and verifier, and their exact invocation, against the deployed pilot HEAD 395783f8d. Give the commit and the hashes.
   - **Summary paths:** show that **both** exclude interrupted roots, namely the verifier-based summary and the pilot's own `summarize_trace_directory` path. If the second one can count an interrupted root (for example in a partial run directory), state how it is fed only verified-complete roots, or report that the pilot code needs a fix. Local owns that fix.
   - **TASL-7 check:** show that the combination works **on TASL-7**, as a CPU-only synthetic run of the deployed CLI under the wrapper in a scratch directory. Use no GPU lease and no CIFAR bytes, take the CPU lock if one is needed, and do not overlap -63 or any lease.
   - **Staging time:** record the staging wall time on TASL-7 (Coordinator item 3).
   - **Reuse:** the unchanged qualification and the interruption receipts that still apply.
3. **Matched final release suite.** Once 1 and 2 are final, Local runs one matched full suite (under -78 addendum 11), then the Coordinator gives technical acceptance. That happens before any submission.

**Order.** This comes after any -76 work in hand; D.3c is blocked on TASL-2 in any case.

## Addendum 10 · 06:24 CET 19 Dec · Science r5 on the pilot stage: only item 1 remains (items 2 and 3 are closed)

Ruling: `reports/20261219-sci-packets/C_SGDDL_PILOT_STAGE_R5_SCIENCE_RULING.md`. Change only the admission check in `sgd_dl_pilot_wrapper.py`:
1. **Age.** Enforce **0 ≤ age ≤ 600 s**, with **no future tolerance**. A `checked_utc` that is even 1.5 s in the future is refused.
2. **Every current D.3c case.**
   - The record must list **every** current D.3c Science case, each with its decision and verdict digest, and the wrapper verifies each one against `.work-edits/paperbc-flow/science/<id>/verdict.json`, or an equivalent authoritative source that you name.
   - Any ACCEPT refuses admission.
   - If you implement a single case only, the wrapper must refuse unless the authoritative set of D.3c cases is exactly that one case. State how that set is derived, for example every D.3c stage case ID in the Science queue.
3. **Tests.** Add tests that refuse each of these:
   - a timestamp 1.5 s in the future;
   - an uncovered ACCEPT listed alongside a REVISE;
   - missing verdict evidence;
   - a verdict digest that does not match.
4. **Bindings.** Recheck only the changed ones: the new wrapper commit and its hashes. Pilot 395783f8d stays unchanged.

**Report** the new commit. Local's matched release suite (-78 addendum 11) runs on that commit next, then the Coordinator's technical acceptance. The freeze-first sequence and the full-lease charge stay in force. The full-lease charge includes the **actual CIFAR staging**, failed starts and closure; the 21.16 s covered synthetic staging only.

## Addendum 11 · 07:35 CET 19 Dec · **RELEASED: submit the 64-root pilot once** (Science ACCEPT r6; PLAN R1-C-SGDDL-PILOT on research main 3c2aeae8b)

**Authority.**
- Science ACCEPT `20261219-c-sgddl-pilot-stage-r6` (`reports/20261219-sci-packets/C_SGDDL_PILOT_STAGE_R6_SCIENCE_RULING.md`).
- PLAN row **R1-C-SGDDL-PILOT** on `origin/main` `3c2aeae8b`.
- The **D.3c PLAN freeze** was recorded in STATE at coord a275df6dc and stays in force through your terminal record.

**You are the sole submitter. One invocation.** In order:
1. On the deployed TASL-7 repository, **fetch `origin/main`** and deploy HEAD `395783f8d…` with wrapper and verifier `e204815…`. Verify every hash.
2. **Stage the current authoritative Science inbox** read-only, and **regenerate admission record v3 immediately before submission**. It must show 0 ≤ age ≤ 600 s; matching PLAN commit, PLAN sha and queue manifest; and no D.3c ACCEPT and no D.3c PLAN row.
3. **Live checks.** Every one must pass, or the launch is refused:
   - pause, holder and authority;
   - deployment and inputs: the training-only CIFAR copy, MD5s, no `test_batch`, no symlinks;
   - the lease: the GPU UUID, no foreign processes, the CPU 4–7 lock, RAM and storage;
   - the attempt ledger, with no prior attempt;
   - the remaining C §4E balance against the worst case.
4. **Journal the intent first**, then submit **once** under the wrapper: 1,800 s timeout and 1,830 s watchdog. Report the job or attempt ID at once.
5. **Afterwards:**
   - run the verifier and publish the raw-trace manifest, the classification, all receipts and the **whole-lease charge**: actual CIFAR staging, any failed start, and closure;
   - preserve failures; use the verifier-complete view for any partial summary;
   - read no outcome beyond what the verifier needs to classify roots.

**Do not retry, resume or replace anything.** Report PASS, FAIL or STOP. The Coordinator then recomputes every frozen field independently, and one Science result verdict follows.

**Order.** This comes **before** -75 addendum 27 and -76 work. C is a short run, about 0.5 GPU-h at most, and TASL-7 is free of D.3c.

## Addendum 14 · 07:56 CET 19 Dec · pilot PASS accepted; one verified copy of the raw traces to the Mac for the Coordinator's recomputation

**PASS accepted** (d809d1c33): `pbc-20261219-77-pilot-01`, 64/64 roots complete and eligible, one invocation, verifier `classification_ok`; whole-lease charge 0.241779555 GPU-h. The D.3c PLAN freeze is lifted in STATE now that this terminal record exists.

**One copy, read-only on TASL-7.** Copy `/home/dowling/r1_tracks/pbc-20261219-77-pilot-01/out` to the Mac at
`/Users/wongdowling/Documents/agent_paper_B-workers/.coordinator-inputs/pbc-20261219-77-pilot-01/out`.
- **Exclude only** the `checkpoint.pt` binaries. The verifier has already checked their digests; list them in the manifest as excluded.
- **Include everything else:** `config.json`, every `root-N/` JSON (prefix and action epoch traces, `root_record.json`, `complete.json`, `manifest.json`), `summary.json` and `COMPLETE.json`.
- **Verify** every copied file against `trace_manifest.json` by SHA-256, and publish the copy receipt (count, bytes, any mismatch).
- **No other reads.** Report the copy path, then stop. The Coordinator recomputes the frozen fields with its own script, compares them field by field with `summary.json`, and publishes the comparison before the Science result verdict.

## Addendum 15 · 12:49 CET 19 Dec 2026 · ABC-STORAGE-20261219 takes effect (research main 179fbbbdc)

The author approved the four storage rules (relayed by infra 2178fc281). They are merged at research main **179fbbbdc**, in `canon/COMPUTE.md` §Deployment and retention, the two SOUL files and `coordinator.md`. Read them. They are operational only: no change to scientific design, budgets, inputs or releases, and no new data or hosts.

**A. All new staging for Papers B and C (rules 1–3), from now on.** This covers the §4F launch, the D.3c launch and any C runs.
- **Source.** A sparse checkout or a manifest-built bundle at the pinned revision.
- **Exclusions.** `docs/`, `results/` and `archive/` are excluded by default; the manifest names each exception with its purpose and digest.
- **Reuse.** Environments and models are read-only and reused only where they match exactly.
- **Headroom.** Before staging, check peak bytes and entries against live headroom. On `/ceph/dwong`, use `ceph.dir.rentries` and `ceph.quota.max_files` (limit 1,500,000 entries).
- **Running work.** Running, queued, pinned and recovery paths stay as they are: -63, §4A/§4B runtimes and launch pins.

Record the input list, version references and peak storage on each launch card.

**B. Archive the closed C pilot run (rule 4), as the first application.**
- **Run.** `pbc-20261219-77-pilot-01`. It is closed: result verdict ACCEPT, accounting done, evidence on main 75316a722.
- **Archive owner:** Compute.
- **Destination:** `/home/dowling/r1_archive/pbc-20261219-77-pilot-01/` on TASL-7, the same host and the same access boundary.
- **The bundle.** The manifest; the code revisions (395783f8d and wrapper e204815) and any local changes; environment references; commands; seeds; receipts; failure logs (none); and the authorised outputs, which are the trace tree including the checkpoints.
- **Checks.** Inventory external links. Verify that the source stayed stable. Read back the destination SHA-256 and check every member against the manifest. Test recovery in isolation without executing archived code.
- **Record it here.** Location, bytes, counts, hashes and verification.
- **Originals.** Keep them: no deletion, moving or repointing.
- **Defer** the I/O if it contends with -63 or §4F work, if permissions are uncertain, or if verification fails. Record the hold and carry on.

**C. Other closed runs.** Queue the remaining closed B/C runs the same way, one at a time, after B: the -75 r1–r4 qualification attempts and the 20261219 C reproduction run. Collection and refills always come first. Archival is never a launch or science approval.

## Addendum 16 · 13:01 CET 19 Dec 2026 · bindings for the held archive queue (clears 603643ae2)

**Archive owner:** Compute. **Never use `/ceph/dwong` as a destination.** It has 45,834 entries of headroom, and those are consumed by Paper A jobs, which are not ours.

**1. The -75 r1–r4 qualification attempts (760391.0, 760392.0, 760395.0, 760398.0)**
- **Inputs.** The four staging and log trees on deepthought, `/tmp/pbc-75-check-WePzKD/eng-qual{,-r2,-r3,-r4}`. Add the exact code revisions and job scripts each attempt ran, as recorded in its receipt, and the job IDs. Reference the published receipts under `reports/20261219-75-*` on `coord/compute` by commit; do not copy them.
- **Destination.** `/work/dwong/r1_archive/pbc-20261219-75-qual/` on deepthought. This is NFS, separate from Ceph, with about 62 M free inodes and about 30 GB free. It is on the same host and within the same access boundary as the sources.
- **Peak storage.** Measure it first. Proceed only if the bundle is ≤ 2 GB and ≤ 20,000 entries, and leaves ≥ 20 GB and ≥ 10 M inodes free on `/work/dwong` for -63 Root B. Otherwise hold and report the numbers.
- **Priority.** The sources sit under `/tmp` and may be cleaned, so do this one **next**. I/O stays low priority (`nice`/`ionice`), and you defer if -63 refills contend.

**2. The 20261219 C reproduction run (after 1)**
- **Inputs.** Its run tree or trees, wherever its receipts say it ran, plus code revisions efb3e961e and the reference-v3 code.
- **Destination.**
  - If it ran on the Mac: `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/r1_archive/<run-id>/`, your own state directory.
  - On TASL-7: `/home/dowling/r1_archive/<run-id>/`.
  - On deepthought: `/work/dwong/r1_archive/<run-id>/`.
- **Peak limits.** Same as item 1.

**For both:** verify the manifest, read back, check that the source stayed stable, and run an isolated recovery test without executing archived code. Keep the originals, and record the result on this card. Nothing is deleted, moved or repointed.

### §4A storage protection · 16:40 CET 19 Dec 2026 (owner notice, 15:42; applies to this card)

Compute acknowledged the notice on -63 at 99dea2944. It applies here too. Latest sample, 15:35Z: `state=protected`; `/work/dwong` has 31.19 GB free against a floor of 28.19 GB, leaving a **margin of 0.53 GB**; `/home/dwong` has **0 bytes free**.
- On both DeepThought hosts: **no new staging in `/home/dwong`**. `/work/dwong` is reserved for the §4A relay and for existing commitments.
- **Defer** discretionary staging, bulk archives and caches there until §4A is reconciled. This includes any further archive to `/work/dwong/r1_archive` (-77 addendum 16); the -75 qualification archive that is already done stays as it is.
- **Before any new optional write on those hosts**, including HTCondor submit dirs, spool and transfer staging: run `python3 -B .work-edits/storage-20261219/section4a_space.py --admit EXTRA_BYTES` on the Mac with the peak in bytes, concurrent writes included. A nonzero exit holds that write alone.
- For §4F, put the peak staging location and its byte count for the cost qualification, and for production, in the plan. The 29.16 GB r4 bundle must not land on `/home/dwong` or `/work/dwong`.

No deletion, move, re-link, host setting, spending or restart is authorised by this notice. Keep independent work going.
