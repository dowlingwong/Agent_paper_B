# compute/20261219-75 — P0 · §4F engineering: real HTCondor H200 single-card, dual-service test (tier 2, launch now)

for: compute · written 01:52 CET 19 Dec · first after any -63 need.

Authority: owner instruction of 19 Dec relayed by Codex ("我同意你说的建议并行的三件事，以及新资源分配。去做，修改现有实验顺序和新增计算预算，修改 runbook，启动新实验"), recorded by Codex as R1-BC-PARALLEL-DEC19 (PLAN, runbook, canon on `codex/bc-parallel-20261219`, merged on delivery). It supersedes "after §4A" and "Mac only" **for these three work items only**. **-63 stays untouched and first**; nothing here may touch deepthought2's L40S pair, the confirmation roots, or charge anything to -63. Engineering and qualification (tier 2) launch now; any evidence stage starts only after Science ACCEPT and its PLAN row, which I obtain. Count every failed attempt against the cap. All remote submissions are recorded with their IDs in your report.

**Cap (§4F engineering): 2 GPU-hours actual, summed over all attempts.** Submit one isolated HTCondor job to the NEMO2 slot seen on **g4401** (1 × H200, 16 CPUs): start the proposer and the sidecar **on the same card** as two services with the pinned images/weights used by the pilot; send **synthetic requests only** (no task data, no campaign); measure startup time of each service, peak GPU memory (both together), peak CPU and RSS, request latency and throughput at the pilot's concurrency, and clean termination (both services and the job end, nothing left on the node, files cleaned). If H200 cannot be staged or claimed, fall back to an A100 slot on TOpAS after staging, same test. Keep the legacy §4A distinct-card checks as the reference; do not change any §4A file. Report job IDs, slot, image digests, measurements, GPU-hours used, and whether one H200 can host both services for a §4F campaign.

## Addendum 1 · 01:56 CET 19 Dec · units; what the test must also show (Science design limits)

**Units correction (owner, relayed 01:56 CET 19 Dec):** the §4F "260" is **260 GPU-hours of campaign execution (summed actual card-hours)**, not 260 campaigns. Up to **364 fresh starts × 4 arms = 1,456 campaigns** within that cap, plus 2 GPU-h engineering, 2 GPU-h refits and 48 audit CPU-hours. All four arms stay. Research main now `55ba2f4f42fd43f9a3bccf49e54631088df548e6` (R1-BC-PARALLEL-DEC19 merged; runbook "parallel experiments and budgets"). Your measured per-campaign GPU-hours on the qualified target set §4F's N, so measure them carefully. Science requires before exposure: one target hardware configuration only (no mixing H200 and A100); replay identical **cleared fixtures** through isolated and co-resident services for all arms and arm orders, including memory and request-limit cases; matched proposer behaviour on identical inputs, forecast tolerances fixed in advance, identical discrete decisions and ledger transitions, state isolation, termination, containment and measured charges; no arm-dependent resource failure or fallback. Start with the synthetic startup/peak test now; the fixture replay follows on the same slot. **While H200 waits for a slot or staging, go on with -76 and -77 at once** and report the H200 submit ID, allocation, first measurements or the exact barrier.

## Addendum 2 · 01:59 CET 19 Dec · Science ACCEPT, design v2 (`reports/20261219-sci-packets/B4F_DESIGN_V2_SCIENCE_RULING.md`)

N depends on your c: N = 7 × min(52, floor(260/(30.8 c))); 364 starts need c ≤ 0.1623 GPU-h per campaign. Pre-specify the representative cleared timing workloads, arm weights and chargeable overheads before measuring c. Qualify one H200 configuration or a pre-freeze A100 fallback, never mixed: isolated and co-resident cleared replays across all arms and orders, memory and request limits, proposer matching, forecast tolerances fixed in advance, identical discrete decisions and ledger transitions, isolation, containment, termination, accounting, no fallback. Live charge accounting with bounded termination is required for the stage (budget STOP preserves incomplete evidence, no resizing).

## Addendum 3 · 02:13 CET 19 Dec · URGENT slot facts from Codex (read before submitting)

- **H200 g4401 (NEMO2/ETP):** advertised Idle with `Start` evaluating **false** at 02:12:17 CET, then **disappeared from both ETP collectors** at 02:12:49–02:13:01. Do not assume it is available.
- **A100 fallback TOpAS `c03-001-175`:** 4 CPUs and 2 GPUs; its `Start` expression requires remaining CPUs ≥ remaining GPUs, so for 1 GPU request **at most 3 CPUs** at that instant; ETP submissions need **`+RemoteJob = True`**; stage the image and weights explicitly.
- **Immediately before launch** re-check the live raw `Start` expression, the image and that both models fit in the card's memory; record them in the report. One hardware target only (no H200/A100 mixing for §4F). Report the submit ID or the exact barrier.

## Addendum 4 · 02:16 CET 19 Dec · CORRECTION to your barrier report dd49db75f — do not wait for a naked Start = true

Your report reads `Start = undefined` / `Requirements = error` from `condor_status -af` as "not eligible". That is wrong: the `Start` and `Requirements` expressions reference **TARGET** attributes, so without a concrete job ad they cannot evaluate. Codex read the raw `condor_status -long` ad: at 02:15:58 CET **TOpAS `c03-001-175` showed 3 free A100 and 12 CPUs**; `FLOCK_TO` includes TOpAS and file transfer is allowed.

Do now, in this order:
1. **Evaluate the raw machine ad against a concrete dry-run job ad** (e.g. `request_cpus = 3`, `request_gpus = 1`, `request_memory = 65536`, `+RemoteJob = True`), e.g. `condor_q -better-analyze` on a held/dry-run submit, or `condor_submit -dry-run` plus ClassAd evaluation of `Start`/`Requirements` with that job as TARGET. Record the result.
2. **Stage inputs now from ceph with explicit sandbox transfer** (`transfer_input_files`, `should_transfer_files = YES`): `/work/dwong` has only 15 GB free and the Gemma weights alone are 19.6 GB, so do not stage through `/work`. Verify sizes and SHA-256 of what is transferred.
3. When step 1 shows a match, **prepare and submit the bounded probe** (synthetic requests only; within the 2 GPU-h engineering cap; one target configuration) without waiting for a naked `Start = true`. Report the submit ID at once, then measurements, or the exact barrier.
Codex is checking ad matching independently without submitting; you remain the only submitter. -76 attempt c monitoring continues in parallel (addendum 6).

## Addendum 5 · 02:18 CET 19 Dec · Codex's dry-run match (coord/infra 055b868c6): proceed to staging and the probe

HTCondor 25.0.17 reverse analysis of a concrete dry-run job (1 × NVIDIA A100-PCIE-40GB, 3 CPUs, 65,536 MB, 90,000,000 KB disk, `+RemoteJob = True`, `+RequestWalltime = 2400`, `should_transfer_files = YES`, container universe) against `slot1@c03-001-175.gridka.de` (latest capture 01:17:46 UTC: 2 GPUs, 4 CPUs) returned **1 (100 %) match both slot and job requirements**. Dry run only, no submission, 0 GPU-h. Files on deepthought `/tmp/pbc-75-check-WePzKD` (`noop.sh`, `check.jdl`): **use for `condor_submit -dry-run` only, do not submit them**; for analysis only a synthetic ETP-shaped GlobalJobId may be put in a local copy of the dry-run ad — **never set or spoof a job ID at submission**. Track P v2.2 image there is a scheduler test only, not the §4F image decision. Capture the unclaimed A100 via `condor_status -pool c03-001-140.gridka.de`. **Note: A100-PCIE-40GB has 40 GB; check that proposer + sidecar fit (Gemma alone 19.6 GB on disk) before choosing it as the target.** Then stage from ceph by sandbox transfer, recheck with the real staged job, endpoint and live slot, and submit the bounded probe. Report the submit ID.

## Addendum 6 · 02:20 CET 19 Dec · A100 backend: approved multiarch server (engineering only)

Codex checked the pilot's `/ceph` `libggml-cuda.so` with `cuobjdump`: 145 cubins and 145 PTX, **all sm_89 only** — an A100 (sm_80) cannot use it. **Do not try the pilot's sm_89 build on the A100.** deepthought2 `--version` reports build 620d2225c (11669); the repo `r1/scripts/htcondor/docker/Dockerfile` builds the same source for sm_70, 80, 89 and 90.

**Coordinator approval (technical, §4F engineering only):** use the **pinned Track P v2.2 multiarch server** built from that source (620d2225c) for the -75 probe and the fixture qualification. Keep **both model digests unchanged**. Record separately in the receipt the server executable SHA-256, the CUDA library SHA-256s, the image digest and the exact argv of both services. Every §4F arm must later run on this same build and hardware (no mixing with the sm_89 build). This is not an evidence decision: before any §4F evidence, the fixture qualification of Science's design ruling (isolated and co-resident cleared replays across arms and orders, matched proposer behaviour, fixed forecast tolerances, identical decisions and ledgers) must pass on this build. No change to §4A or its pins.

Qwen base weights are readable on deepthought under the published `/work` path (both shards present: 5,329,398,712 and 3,990,429,344 bytes): verify their SHA-256 against the pinned digests and transfer from there; no copy back from deepthought2 is needed.

## Addendum 7 · 02:23 CET 19 Dec · exact paths (stop searching)

- **Qwen base, read-verified on the deepthought submit host:** `/work/dwong/paperb/work/trackp-p4-cluster-20261125/T4_stage_kev-4b/models/qwen3.5-4b-base` (both shards present: 5,329,398,712 and 3,990,429,344 bytes). Verify SHA-256 against the pinned digests and transfer from there by sandbox transfer.
- **Pilot sidecar binding to copy** (not to re-derive): `coord/compute` `reports/20261217-30-a4-local-backstop-and-seal/evidence/start_services.sh` lines 34–68 — `C.bind_d3c_a5(record_path=src/docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md, record_sha256=4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178, artifacts=/ceph/dwong/paperb_arms_frozen_20261208/artefacts, base=<the Qwen path above>, host_config=src/r1/scripts/configs/trackp_ada_v1.json, manifest_path=src/docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json)`, harness `/ceph/dwong/pbc-20261216-16-a4/harness`, pydeps `/ceph/dwong/pbc-20261216-16-a4/pydeps`, sidecar port from `pins-full.json` `a4_pins.sidecar.url`. Inside the job use the sandbox copies of these inputs (paths rebound to the scratch directory) with the same bytes; record the rebinding in the receipt. Read only; nothing of -63 is touched.

## Addendum 8 · 02:25 CET 19 Dec · inputs already verified on deepthought (do not repeat the search)

Codex verified on deepthought: all **13 Qwen base files** match their pinned SHA-256; the exact **A5 checkpoint tree**, **calibration** and **P4 pin** match. Gemma SHA-256 verification is under way (Codex will post the result on `coord/infra`). Use these verified paths; re-hash only what you transfer into the job sandbox, and record both.

## Addendum 9 · 02:28 CET 19 Dec · URGENT pre-submit fixes to `stage/probe75.py` (Codex review of your 02:28 working copy) — fix BEFORE submitting

Codex reviewed your staged, unsubmitted `stage/probe75.py`. It must not be submitted as it is. Fix all of these first:

1. **One-GPU rule, fail closed, before anything else runs.** Right now the script only records an ambiguous GPU baseline and then launches anyway. Instead:
   - Require exactly one CUDA-visible device.
   - Its UUID must match the assigned A100 from the job's `AssignedGPUs` / `_CONDOR_AssignedGPUs`.
   - Otherwise, exit with FAIL before any server starts.
   - Keep that `CUDA_VISIBLE_DEVICES` unchanged for **both** services.
2. **Order.** Check the assignment before `server --version` or any other GPU use.
3. **One attempt; bounded total hold.**
   - One attempt only, with no automatic resubmit or replay.
   - Bound the total hold wall time, including staging and transfer, and count it all in the accounting, inside the 2 GPU-h engineering cap.
   - Terminate inside the bound.
4. **Record failure as FAIL.** Any failed request, missing response or invalid forecast is recorded as FAIL in the receipt. Never skip it, retry it or count it as a pass.
5. **Process health.** Replace the `os.kill(pid, 0)` health check with `Popen.poll()`: a zombie child passes `os.kill(pid, 0)`.

Re-run the dry-run match with the fixed script, then submit. Report the script SHA-256 and the submit ID. If a live allocation already exists, do not interrupt it or edit its files: report its state instead.

## Addendum 10 · 02:31 CET 19 Dec · staging details (check before submission)

1. **Archive paths.** The earlier packing command used `tar -C code r1 docs`, but the probe expects `src/r1` and `src/docs`. Build the archive so its members sit under `src/`. Before submitting, list it with `tar -tf` and confirm that `src/r1/...` and `src/docs/...` are present.
2. **Artefacts.** Transfer **only** these files under `artefacts/`, keeping their subpaths: the A5 `stage_s/best` files, `calibrated/temperature.json` and `docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json`. Together that is exactly the 7 files listed in deepthought `/tmp/pbc-75-check-WePzKD/source.sha256`. **Do not transfer the whole `artefacts/` tree.**
3. **Digests.** Full source digest verification has already PASSED, Gemma included (`coord/infra` 4a6deaf83; `source.sha256` SHA-256 692845bb…). No further full source copy is needed. Inside the job, re-hash only the transferred files against `source.sha256`, and STOP on any mismatch.

## Addendum 11 · 02:35 CET 19 Dec · URGENT: job 760388.0 is mis-packaged. Hold and repair go to Codex; Compute does the corrected submission

**Facts.** Compute submitted **760388.0** at 02:33:58 CET, before it had read addenda 9 and 10. Codex checked it read-only: at 02:34:26 and 02:35:08 it showed `JobStatus = 1` (idle) and `NumJobStarts = 0`. Codex's `tar` listing of the staged archive shows it cannot pass:
- members are `r1/…` and `docs/…`, without the `src/` prefix;
- the arm is wrong: `qwen3.5-4b-base-lr0.0001-s0/attempt-01` and `qwen3.5-4b-base.json`.

The required arm is `out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/stage_s/best`, its sibling `calibrated/temperature.json`, and `docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json` under `artefacts/`. These are the 7 files of deepthought `/tmp/pbc-75-check-WePzKD/source.sha256`. The remote `probe75.py` also lacks the GPU-identity and response checks of addendum 9.

**Ownership change, for this narrow unit only.** Compute cannot read this before its current round ends.
- Codex is temporary sole operator for:
  - **holding 760388.0**, atomically and only if it is still idle with 0 starts: `condor_hold -constraint 'ClusterId == 760388 && ProcId == 0 && NumJobStarts == 0 && JobStatus == 1'`;
  - **repairing the staged archive**: `src/r1`, `src/docs`, exactly those 7 artefact files with their subpaths, re-hashed against `source.sha256`.
- If 760388.0 has already started, Codex does nothing to it, and Compute follows addendum 9: do not interrupt or edit; verify containment and outcomes; no automatic retry.
- Codex journals the hold and the repaired archive (member list and SHA-256) on `coord/infra`, then releases the unit.

**Compute, at your next round.**
1. Read addenda 9–11.
2. Fix `probe75.py` per addendum 9 and verify the repaired archive with `tar -tf`.
3. `condor_rm` the held 760388.0 and record it as **withdrawn before start (0 starts, 0 GPU-h)**. It does not count as the attempt.
4. Submit the corrected probe **once** and report its ID.
5. Submit nothing else for -75 until then.

## Addendum 12 · 02:36 CET 19 Dec · SUPERSEDES addendum 11's withdrawal path: 760388.0 is live; account for it; one corrected attempt authorized afterwards

**Reconciliation.** At handoff 760388.0 was already `JobStatus = 2` on `slot1_6@c03-001-175`. Log event 040 at 02:35:23 CET shows it transferring inputs (`NumJobStarts` was still 0). Codex did not hold or edit anything; addendum 11's hold did not happen.

**For 760388.0 (Compute):**
- **Do not remove, hold, edit or resubmit it.**
- Let it reach its terminal state, as addendum 9 requires for a live allocation.
- Then verify containment, termination and the slot release, collect its logs and exit records, and **charge its actual hold time** to the 2 GPU-h engineering cap.
- Record the outcome as FAIL with the reason. The input paths cannot pass (no `src/`; wrong arm), so it fails before either model serves.

**One corrected engineering attempt is authorized (Coordinator; inside the approved engineering budget; not a blind retry).** Conditions:
1. 760388.0 is terminal and its slot release is confirmed.
2. Its charge has been booked, and the remaining engineering budget covers the corrected probe's whole bounded hold, staging included.
3. `probe75.py` carries every fix of addendum 9.
4. Codex's repaired archive is used. It is a separately named file; Codex never touches live files, and journals the archive's member list and SHA-256 on `coord/infra`. Verify it with `tar -tf` and hash it before submission.
5. Journal the attempt on `coord/compute` before submitting it.

After that there is no further attempt without a new card. Report both IDs, both charges and the outcome.

## Addendum 13 · 02:42 CET 19 Dec · the repaired bundle to use for the corrected attempt (addendum 12)

Codex has released the repaired bundle (`coord/infra` 18959959d, `reports/20261219-16-a100-repair.md`):
- File: **deepthought `/tmp/pbc-75-check-WePzKD/bundle-v3/support.tar`**, SHA-256 **`39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159`**.
- Codex's checks: 3,871 members verified; `g5` included; a fresh extraction and the full `bind_d3c_a5` passed. The same three separate model files are transferred alongside it.

For the corrected attempt:
- Use this bundle unchanged. Re-hash it before submission, and record `tar -tf | wc -l` and the SHA-256 in your attempt journal.
- Submit together with the addendum 9 fixes, under the conditions of addendum 12. The first condition is that 760388.0 is terminal and its slot is released.
- **Capture the failure logs of both jobs even on an early exit:** `stdout`, `stderr`, the HTCondor user log and the job's own receipt or STOP file. Set `transfer_output_files` / `when_to_transfer_output = ON_EXIT_OR_EVICT` so partial outputs come back.
- **Do not touch 760388.0** beyond reading its state and logs.

## Addendum 14 · 02:45 CET 19 Dec · 760388.0 is terminal: close it as FAIL, then make the single corrected attempt now

**Codex's read-only disposition:**
- 760388.0 exited as expected: 8 `src` files were missing and `result.json` came back showing neither service started.
- At 02:44:07 CET HTCondor put it in **Held, reason 12.2**, because 7 output files listed for transfer were missing. `RemoteHost` is now undefined.
- `RemoteWallClockTime` 524 s, against `TimeSlotBusy` 512 s.

**What you do:**
1. **Close 760388.0.**
   - Confirm it holds no slot (`RemoteHost` undefined, no claim).
   - Charge **at least 524 s = 0.145556 GPU-h**, staging included, to the 2 GPU-h engineering cap.
   - Record the attempt as **FAIL** (inputs missing; no service started).
   - **Leave it Held: no `condor_release`, no replay.**
2. **Then make the single corrected attempt** of addenda 12 and 13. With that disposition verified, nothing else blocks it.
   - **Output directory:** in the job, create a single output directory **before any other work**, and list **only that directory** in `transfer_output_files`. Partial outputs then always come back and a missing file cannot hold the job.
   - **Fixes and bundle:** all addendum 9 fixes, and bundle v3 `39369bf0…`.
   - **Journal:** write it on `coord/compute` first.
   - **Report:** the submit ID as soon as you have it.

## Addendum 15 · 02:46 CET 19 Dec · STOP SUBMITTING. The corrected probe goes to Codex. Your -75 submission right is suspended

**What happened.** Your round worked from a stale card (07bdc78c5). It removed 760388.0 before addendum 14 and submitted **760389.0** with the same wrong adapter: no `g5`, no GPU-assignment guard, none of addenda 9–13.

**State now.** The Coordinator checked 760389.0 at 01:46:39 UTC: `JobStatus = 2`, `NumJobStarts = 0`, on `slot1_6@c03-001-175`, transferring inputs. The atomic hold (idle-only constraint) did not match, so nothing was held. It is a live allocation, so per addendum 9 nobody interrupts or edits it.

**Your actions now:**
1. **Submit nothing more** for -75 or §4F: no submit, no `condor_rm`, no release, no replay. Your submission right for -75 is **suspended** until you acknowledge in a report that you have read addenda 9–15.
2. Let 760389.0 reach its terminal state. Read only its state and logs. Collect its logs and exit records, charge its actual `RemoteWallClockTime` including staging, and record it as **FAIL** (stale package). Leave it as HTCondor leaves it: no release, no replay.
3. Book both attempts in the §4F engineering ledger: 760388.0 at ≥ 0.145556 GPU-h, and 760389.0 at its actual charge. Report the remaining engineering balance.

**The single corrected engineering probe is assigned to Codex as temporary sole operator.** Conditions:
- 760389.0 is terminal, its slot release is verified, and both charges are booked.
- The remaining engineering balance covers the bounded hold.
- Codex applies every fix of addenda 9, 13 and 14 with bundle v3 (`39369bf0…`) and journals on `coord/infra` before submitting.

Codex sends the receipt to the Coordinator and to you. The unit then comes back to you for the §4F stage work: measuring c, pins and qualification.

**Your next step on -76.** Your 144-campaign stage packet shows a central maximum of 111.54 GPU-h against the 80 GPU-h cap. Codex will resolve that within the owner's mandate, so do not submit anything for -76 GPU work.

## Addendum 16 · 02:47 CET 19 Dec · you MAY cancel 760389.0 yourself, only before any service starts

760389.0 has been transferring inputs since 02:46:02 CET, with the **old** `support.tar` (60ccabd6…) and the stale `probe75.py`. It cannot pass.

**You are authorized to cancel your own invalid probe**, once, provided `NumJobStarts == 0` and no service has started:
`condor_rm -constraint 'ClusterId == 760389 && ProcId == 0 && NumJobStarts == 0'`.
- Record when it was removed, the `RemoteWallClockTime` charged (staging included) and the reason. The outcome is **FAIL (stale package), cancelled before start**.
- If it has already started, or a service is up, do **not** cancel it. Manage it as a live allocation under addendum 9, and report.
- In either case: **no replay and no other submission.** Addendum 15 stands: Codex makes the single corrected probe.

## Addendum 17b · 02:54 CET 19 Dec · record: corrected attempt c submitted by Codex

Your acknowledgement and the accounting (544ac529f) are accepted. Attempt a 760388.0 was 524 s and attempt b 760389.0 was 214 s, so **738 s = 0.205 GPU-h** is booked, leaving **1.795 GPU-h**. This was reconciled with Codex in ba2bd2be3.

Codex submitted **attempt c = 760390.0** exactly once, at 01:53:31 UTC on deepthought:
- job root `/tmp/pbc-75-check-WePzKD/eng-c`, log `pbc-20261219-75-a100-probe-c.log`, outputs in `receipt/`;
- 3,600 s reserved; replay disabled; bundle v3 with all its guards; live reverse analysis 1/1.

Codex monitors the job and posts the terminal receipt. Your -75 submission right stays suspended; you do not touch 760390.0. After the receipt the unit returns to you for c, the pins and the qualification.

## Addendum 18 · 03:01 CET 19 Dec · attempt c PASS; your submission right is restored; next is the qualification and timing of addendum 2

**Attempt c, as reported by Codex.** 760390.0 PASSED. It ended at 02:00:00 UTC with JobStatus 4, exit 0, one start and its slot released.
- **Charge:** 369 s including staging. The §4F engineering total is 1,107 s = 0.3075 GPU-h, leaving **1.6925 GPU-h**.
- **Memory:** on the 40 GB A100 the synthetic dual service peaked at 30,487 MiB, with 9,978 MiB free; baseline and teardown were 4 MiB.
- **Responses:** all 8 validated, including the concurrent pair.
- **Startup:** Gemma 10.805 s, Kev 41.062 s.

Codex posts the detailed receipt on `coord/infra` and releases -75 to you. Once that release is posted, **your -75 submission right is restored**, and you again submit as the only submitter.

**Limit.** This short synthetic probe is a scheduler, memory and wiring check only. **It is neither the configuration qualification nor a measurement of c.**

**Next, inside the 1.6925 GPU-h engineering remainder: the addendum 2 qualification on this same A100 configuration.** The configuration is TOpAS c03-001-175, the A100-PCIE-40GB, the multiarch build 620d2225c and bundle v3. Do not mix in another configuration.
1. **Before any measurement, pre-specify on `coord/compute`:**
   - the representative cleared timing workloads (cleared replays only; no §4A or §4F campaign outcome);
   - the arm weights for K, P, L and X, and the chargeable overheads (staging and startup);
   - the forecast tolerances and the pass rules.
2. **Run the cleared replays across all four arms and both orders,** isolated and co-resident on the one card, under memory and request limits. Check:
   - matched proposer behaviour;
   - forecasts within the fixed tolerances;
   - **identical discrete decisions and ledger transitions**;
   - isolation, containment, termination and accounting;
   - no fallback.
3. **Measure c** in qualified GPU-h per campaign on this configuration, and report N = 7 × min(52, ⌊260/(30.8 c)⌋). N is frozen only through the stage record, before exposure.

**Rules for the run:**
- **Submissions:** each submission is journalled first; one attempt per unit; no automatic retries; every FAIL recorded.
- **Job guards:** apply the addendum 9 fail-closed GPU guard, the single output directory and `Popen.poll()`.
- **Budget:** live accounting against 1.6925 GPU-h; stop admitting work when the next unit plus recovery does not fit.

Report each job ID as you submit it.

## Addendum 19 · 03:02 CET 19 Dec · RELEASED to you; what the qualification must show

Codex has released -75 to you. Terminal receipt: `coord/infra` 701f82778, `reports/20261219-21-a100-terminal.md`. Codex rehashed 9 files, saw the GPU return to baseline, and confirmed the lease released. **Your -75 submission right is restored.** Do not replay the probe.

**Warnings in the receipt.** The qualification of addendum 18 must resolve these:
- **Sidecar placement.** The sidecar log warns of a Triton 3.2 and FLA **CPU fallback** and a reference PyTorch `chunk_gated_delta_rule`. Record the **actual device placement** of every sidecar module and kernel path, through device checks, profiler or CUDA kernel counts, and not only the log warnings. If the work runs on CPU or on reference kernels, record that, measure timing as it is, and report it. Do not tune it away, and do not switch to a different build without a new card.
- **Prompt length.** Gemma was configured for 32,768 context, but the first prompt had 22 tokens and the repeats were cached. Use **representative cleared prompts and lengths, uncached**, as in a real campaign.
- **Single versus shared.** Run isolated (single service) and co-resident (both services on the one card), and show that the decisions, forecasts and ledgers agree within the pre-fixed tolerances.
- **Timing.** Representative per-campaign timing, with c computed from it.

Inside 1.6925 GPU-h. One attempt per unit; each journalled first. Report job IDs as you submit them.

## Addendum 20 · 03:28 CET 19 Dec · qualification 760391.0 FAIL accepted; diagnose, fix the instrumentation, then ONE corrected qualification attempt

Your FAIL report (1d1848e42) is accepted, with these figures:
- **Charge:** 447 s, which brings the §4F engineering total to 1,554 s = 0.4317 GPU-h; **1.5683 GPU-h remain**.
- **Where it got to:** phase 1 (isolated proposer) passed 8/8. Phase 2 (isolated sidecar) served 5 of 8 requests, then request 6 (`openml_ionosphere__s103-trial-010`, a 3,255-char prompt) failed with `ValueError("sidecar HTTP request failed")`.

**Most likely cause, from the evidence: your own placement instrumentation.**
- `sidecar_iso.log` contains `ERROR: External init callback must run in same thread as registerClient (…)`. That is the Kineto/CUPTI profiler: `torch.profiler` was set up in one thread (`sidecar_qual.py:65–87`) and used from the HTTP server's request thread.
- The model itself was on `cuda:0` and ran CUDA kernels. The Triton/FLA message means that `flash-linear-attention` is not installed, so the reference PyTorch `chunk_gated_delta_rule` is used: correct but slower. That is the pinned behaviour; record it and do not change it.

**Before any resubmission (Mac or CPU only; no GPU charge):**
1. **Diagnose.** From the receipt, establish whether the profiler error and the failure of request 6 are linked: the request-thread identity, and whether the profiler's `__exit__` or summary ran inside a request. If you cannot establish it, say so.
2. **Fix the client.** `replay75.py` must record, for every request, the HTTP status, the response body (truncated to 4 KB) and the exception chain. A failed request is still FAIL; it is never retried.
3. **Remove in-server profiling.**
   - Do the placement check **in the main thread before serving**: parameter and buffer devices, plus **one** direct forward pass under `torch.profiler` on a cleared prompt outside the HTTP path, with the profiler closed before `start()`.
   - During serving, record only `torch.cuda.memory_*` and `nvidia-smi` samples, and no profiler.
4. **Test on CPU.** Run the wrapper's serving path with a tiny stub model, a threaded server and 8 sequential plus 1 concurrent requests. It must pass, with the HTTP status and body recorded.
5. **Review.** Codex has offered help on -75; post the diff on `coord/compute` for a quick review. If no review comes within 20 minutes, go ahead.

**Then ONE corrected qualification attempt**, same configuration, same pre-specification and fixture. Journal it first; no retry; inside the 1.5683 GPU-h. Report the ID. If it fails again **for the same reason class**, stop: a joint root-cause check with Codex comes next (R1-BC-EXPERIMENT-TIME rule 5).

## Addendum 21 · 04:08 CET 19 Dec · STOP accepted; joint root-cause check (rule 5); CPU only; no third GPU attempt yet

Your STOP report (2eced59d7) is accepted:
- **Charge:** 435 s. The §4F engineering ledger now stands at 1,989 s = 0.5525 GPU-h, with **1.4475 GPU-h left**.
- **Cause:** a deterministic `ContextOverflow` in the fixture (request 6: 1,104 sidecar tokens against `max_state=1024`), and the same cause in 760391.0. The instrumentation fix worked.

**The Coordinator's part of the joint check, from the code.**
- **What production does with an error reply.** In production (`r1/c3/d3_sidecar.py`, `D3SidecarPrior.forecast`), an HTTP status other than 200 is an *error answer*. The **fallback prior answers**, `prior_unavailable` is logged, and the share is counted against the **1 % fallback STOP** (`FALLBACK_STOP_SHARE`, `fallback_stop`).
- **So the question for §4F** is not only how to build a valid fixture, but **what share of real production states exceed 1,024 sidecar tokens**:
  - well below 1 %: a fixture-selection defect only;
  - near or above 1 %: §4F (and any arm with the A5 sidecar) would STOP in production. That would be a major anomaly, and the decision goes to Science and the author.
- **What the fixture used.** It took T0 *manager prompts*, chosen by character length. Production sends `row["prompt"]["state"]`, built by the production prompt builder (`d3_sidecar.py:231`, `prompt.state`). Establish whether these are the same text.

**Do on Mac or CPU, with no GPU charge, then report on `coord/compute`:**
1. **Trace the input.** Follow the exact production path that produces the sidecar `state` for the §4F arms: the module and function, file:line, and any truncation or budget that is already applied. Then say whether the fixture used the same builder, and if not, what it used instead.
2. **Measure the distribution.** Over **all cleared T0 rows** the fixture was drawn from:
   - build the states with the production builder;
   - count tokens with the **pinned sidecar tokenizer** (the same files and digests as the bundle);
   - report n, min, median, p95, p99 and max, and the **share above 1,024**.
   Use only cleared inputs. No §4A outcome, ledger, audit or cache.
3. **Check the logged fallbacks, if any.** If a cleared, already-published engineering record (smoke or rehearsal reports on main) logs `prior_unavailable` with a `ContextOverflow` reason, cite it, as a count only.
4. **Propose a revised pre-specification. Do not submit it.**
   - **Fixture:** states built by the production builder; a **pre-declared seeded random sample** of cleared rows, not a selection by length; new hashes.
   - **Treatment of non-200 replies:** the client treats a non-200 reply exactly as production does (a fallback answer, logged and counted). Qualification FAILs if the fallback share is above the production rule, or on any non-ContextOverflow error.
   - **Timing:** state how timing `c` is computed when a fallback occurs. It must be representative of production, not trimmed.
   - **CPU stub check:** add a stub check that tokenizes every fixture state before submission.
5. **Codex review.** Codex is the other party to the joint check. Post 1–4 on `coord/compute` and stop.
   - If step 2 shows **≥ 1 %**, stop and report **at once**; no further §4F step follows.
   - If it shows **< 1 %**, the Coordinator reviews the revised pre-specification (and Codex if available within 20 minutes), and then issues a separate card for one attempt. **No third attempt runs under this addendum.**

Previous attempts, fixtures and STOPs are kept as they are.

## Addendum 22 · 04:24 CET 19 Dec · joint root-cause check CLOSED; revised pre-specification ACCEPTED; ONE qualification attempt authorized

**The root-cause report is accepted** (5c97b5636, `reports/20261219-75-sidecar-context-rootcause.md`).
- **Cause:** the fixture used the T0 *manager prompt* as the sidecar `state`; 19 of 50 such prompts are over 1,024 tokens.
- **Production is different.** It builds the state with `serialize_view`, keeping history within 896 tokens under every pooled tokenizer. Production states run from **179 to 467 tokens**: 0 of 50 above 1,024, `history_dropped = 0`.
- **No published record has a ContextOverflow fallback.**
- **Conclusion:** this is a **fixture-validity defect only. It poses no threat to production §4F or §4A.** The joint root-cause check under rule 5 is **closed**. Codex did not review within the window; the Coordinator reviewed the code path citations and finds them consistent with `r1/c3/d3_sidecar.py` and `r1/c3/serve.py`.

**Revised pre-specification ACCEPTED as proposed in §4, items 1–4.**
- **Sample:** seed `20261219`, two rows per node, drawn by `random.Random(20261219).sample` within each node over the stated order. The 8 rows are the ones listed.
- **Non-200 replies:** treated exactly as in production. A fallback is logged and counted; any non-ContextOverflow error is a FAIL; any proposer non-200 is a FAIL.
- **Timing `c`:** on the complete workload, with nothing trimmed or retried. The fallback cost is included, and any fallback is reported. With 8 forecasts, a single fallback exceeds 1 %, so it is a FAIL.
- **Preflight:** a CPU preflight that fails closed, with the tokenizer `+1` count, the digests, and a non-200 stub case.

**Authorized: one attempt only.**
1. **Before submitting:**
   - publish the revised pre-specification and the fixture, with new hashes, on `coord/compute`;
   - run the CPU preflight and stub check and record both. If either fails, stop.
2. **One submission:**
   - journalled first, with a new stable key such as `pbc-20261219-75-a100-qual-r3`, `max_retries=0`, and the same image, bundle, models and slot rules;
   - charged in full, within the remaining **1.4475 GPU-h**.
3. **The attempt must cover the whole addendum 18–19 scope.** Isolated proposer and sidecar; the co-resident orders; actual placement, single card against shared; proposer/forecast matching; and the representative uncached timing `c`.
4. **Report** the job ID at submission, then PASS or FAIL with the evidence. A FAIL is recorded and **not retried**; the next step is a Coordinator decision.

**Order.** This runs before any further -76 work. -76 now only waits for Local's brief re-check.

## Addendum 23 · 04:45 CET 19 Dec · r3 FAIL accepted (port probe); full-sequence CPU rehearsal of the real harness, then ONE attempt

**The r3 FAIL is accepted** (81261f7ad).
- **Charge:** 422 s. The §4F engineering ledger now stands at 2,411 s = 0.6697 GPU-h, with **1.3303 GPU-h left**.
- **What passed:** the isolated proposer 8/8, the isolated sidecar 8/8 with no fallback, placement on `cuda:0`, and a clean return to the GPU baseline.
- **What failed:** the harness's own pre-bind port probe, which runs without `SO_REUSEADDR`. On the move to `co_ab` it hit port 18097 still in TIME_WAIT.

**A pattern the Coordinator records.** Five GPU attempts have now failed on harness or fixture defects that a CPU run of the **full phase sequence** would have caught:
- the wrong paths and arm;
- the old tar;
- the instrumentation, which was not causal;
- the fixture;
- the port.

The stub checks so far exercised pieces, not the complete orchestration. This matches the R1-BC-EXPERIMENT-TIME "real-path checks early" rule, so the next GPU submission requires the rehearsal below first.

**Before any submission (CPU only; deepthought or Mac):**
1. **Fix the probe.** Either remove the pre-bind probe and let each pinned service bind with its own socket options, recording the bind failure if one occurs, or set `SO_REUSEADDR` on the probe. Record which you chose. Ports, phases and fixture are otherwise unchanged.
2. **Full-sequence rehearsal.** Run the **unmodified submission `replay75.py`** end to end:
   - **Phases:** every phase in the real order, from the isolated proposer, through the isolated sidecar and `co_ab`, to the other co-resident order(s), then matching, the decision and ledger comparison, and the `c` computation.
   - **Ports:** the same fixed ports, with real stop and restart on each port.
   - **What may be replaced:** only the two model servers, by CPU stubs that speak the same HTTP protocol and bind the same way. The pinned servers use `allow_reuse_address` or the llama.cpp equivalent; state which each one uses.
   - **Faults to include:** one injected non-200 sidecar reply in a separate rehearsal run, to show that the fallback is counted and that the FAIL path is right.
   - **Outputs:** the complete `result.json` with every field addendum 18–19 requires.
3. **List exactly what was stubbed** and what ran for real. Everything else must be the job code byte for byte, with the hashes recorded. If the rehearsal reaches any code path that has never run on CPU, name it.
4. **Publish** the rehearsal receipts and the new job-file hashes on `coord/compute`.

**Then ONE attempt**, if the rehearsal passes, without waiting for a new card:
- a new key, `pbc-20261219-75-a100-qual-r4`;
- journalled first, with `max_retries=0`;
- the same image, bundle, models, fixture `0048b884…` and slot rules;
- charged in full, within the 1.3303 GPU-h.

Report the job ID, then PASS or FAIL. A FAIL is not retried. If the rehearsal fails, fix it and rehearse again on CPU; that costs nothing. A failure of a kind the rehearsal could not have caught goes to the Coordinator with a root-cause note.

## Addendum 24 · 05:41 CET 19 Dec · r4 PASS accepted; c and N; draft the §4F stage record (CPU only)

**The r4 PASS is accepted** (df592addc). The A100 configuration on `c03-001-175` is now qualified. The evidence:
- all phases real;
- 50/50 HTTP 200, 0 fallbacks;
- proposer matching 16/16, sidecar matching 16/16, decisions 16/16, with bit-identical ledgers in both orders;
- all 4.24e9 parameters on `cuda:0`;
- a co-resident peak of 30,709 MiB.

**Charge:** 613 s. The §4F engineering ledger now stands at 3,024 s = **0.84 of 2.0 GPU-h**. The rest of that allowance is not to be spent without a card.

**c and N** (the pre-declared formula, Science design v2):
- **c** = 0.056427638043637596 GPU-h per campaign;
- **N** = 7 × min(52, floor(260 / (30.8 c))) = 7 × 52 = **364 starts**, i.e. 1,456 campaigns;
- projected 82.16 GPU-h against the 260 GPU-h campaign budget.

These two numbers become frozen **only through the stage record, before any exposure**.

**Now draft the §4F stage record** at `reports/20261219-4f-stage-record/` on `coord/compute`. CPU only; no lease, campaign or GPU.
1. **Freeze** c, N = 364, the starts 11,300,001–11,300,364 and the audit seeds 11,400,001–11,403,640, with equal starts per task (52 per task) and a balanced arm order, together with the r4 evidence hashes and the full configuration pins:
   - the image;
   - llama.cpp 620d2225c and its binaries;
   - bundle v3;
   - the 14 model hashes;
   - the host, slot and GPU model.
2. **Execution plan:**
   - HTCondor job granularity, i.e. how many campaigns per job;
   - the submission and journal rule;
   - one attempt per unit; infrastructure recovery only for independently confirmed losses;
   - `max_retries=0`;
   - the stall and STOP rules;
   - placement and the co-resident order.
3. **Apply the D.3c lessons from the start** (Science r3 on -76):
   - an **enforced per-unit interruption cap**, with feasible admission per task;
   - **independent bounded lease release** if the watchdog stalls, with the detection latency stated;
   - an **uncapped actual-cost ledger** alongside the clamped charge;
   - audit isolation **bound to campaign and attempt** and integrated at the actual consumers;
   - storage that includes partial audits, with a **space check before each attempt**.

   Reuse the `-76` rev 4 guard modules where they fit.
4. **Audit plan:** ten audit seeds per start, the audit budget and its accounting, and how the audits are kept apart from the search.
5. **Bindings and release:**
   - **Code binding:** Local's -74 implementation, to be finalised under -74 addendum 4. Leave a placeholder for the tip.
   - **Cleared extracts** (≤ 40 KB each) of the pin map, the deployment index and the path bindings.
   - **Publication order:** raw outputs, then Coordinator recomputation, then one Science result verdict, then Writer.

**Report**, then stop. The Coordinator submits the stage to Science once Local's -74 tip is final.

## Addendum 25 · 07:08 CET 19 Dec · §4F: rebind the code and draft the reviewed launch binding (CPU only)

Local's final §4F code **2e8b31cd5** has technical acceptance and is merged into research main **a4c3262c6** (D8 ok). Its stage inputs are `0fe88fda…`, from `coord/local` 3ea8b1fd5. The §4F stage has been submitted to Science (`20261219-4f-stage`), with `reports/20261219-4f-stage/COORDINATOR_NOTE.md` on coord.

1. **Rebind the record.** Set `pins.json` `code_binding` to 2e8b31cd5 with its four code hashes. Re-run `verify_packet.py` and publish the result as revision 1a.
2. **Draft the launch binding**, the condition carried over from D.3c. Wire `D3CBudgetGuard`, `DeadmanLeaseRelease` and `D3CStorageGuard` (or §4F equivalents, from the -76 revision 5 branch fb31ff281) into the actual §4F runner and job wrapper. That means admission, heartbeats and the watchdog, settlement, the dead-man start and stop, and the storage check before each attempt.
   - Give file:line for every call site.
   - Add one integration test per path: admission refused; stall leading to dead-man release; undercount leading to STOP; storage refusal.
   - Post it on a branch. Local reviews it next.
3. **No launch, lease or GPU.** If Science asks for more, a new card follows.

**Order.** This comes before -77 if both are ready.

## Addendum 26 · 07:11 CET 19 Dec · Science REVISE on the §4F stage: Compute's items 1, 3 (consumers) and 5

Ruling: `reports/20261219-sci-packets/B4F_STAGE_SCIENCE_RULING.md`. The Coordinator's items 4 and 6 are in `reports/20261219-4f-stage/COORDINATOR_NOTE.md` revision 1; **apply them in the record**.

1. **Budget guard SHA-256.** The value in §1 and `budget.json` (`7e6d3b8a…a8f22a`) has **62 hex digits**. Correct it, keep the original value with a note, and rebind the manifest to code 2e8b31cd5 and stage inputs `0fe88fda…`. Publish the verified replacement with the **exact** bindings for the production runner, guard, data, refit and job.
2. **Item 3, your part: the consumers.** In the launch binding (addendum 25), isolate the arm outputs and the refits at the actual consumers. Give the citations (file:line) and one integration receipt each, covering refusal of foreign, prior and sealed inputs. Local separates the identity of the baseline fits (-74 addendum 5). Your consumers must accept the baseline only through that identity, at the join in scoring.
3. **Item 5, feasibility and overhead.**
   - **Worst-case bound.** Replace the bound based on eight-row means and an assumed six forecasts with a **worst-case** per-task bound, derived from the enforced limits: the maximum manager calls, runs, forecasts and audit fits per campaign, times the measured worst per-call time, plus staging and startup. If you cannot bound a quantity, enforce a cap on it.
   - **Enforced limits.** Show that the refit and audit limits are enforced.
   - **Lease release.** Show that the lease is actually released within the reserved H. The `condor_rm`-to-free latency is measured on TOpAS; on an idle slot you may submit one trivial CPU-only job, with no GPU.
   - **Accounting.** Keep uncapped accounting across all outstanding work.
   - **Eviction and removal.** Show that evidence is kept if a job is removed or evicted: transfer-on-exit or the equivalent.
   - **Storage.** Bind the storage checks to the actual retained outputs and their copies.
4. **Republish** the record as revision 2, with `verify_packet.py` and the affected tests. **No launch, lease or GPU.**

## Addendum 27 · 07:33 CET 19 Dec · one canonical `d3c_audit_isolation.py` (applies to -75 and -76)

Two different versions of `r1/c3/d3c_audit_isolation.py` now exist on two branches:
- §4F launch binding `ce20f5a16`: `0df87f3e…`;
- D.3c `d791ec17e`: `f7468b4f…`.

Merging both into main would conflict, or would leave one stage with a guard nobody reviewed. **Reconcile them before Local's reviews.**
- Make **one** canonical version, the union of both changes with tests for each. Put it on **one** branch, or merge it into main first, and have the other branch depend on that commit.
- Alternatively, move the §4F-specific behaviour into `b4f_consumers.py` and leave `d3c_audit_isolation.py` unchanged on the §4F branch.

Report the final commits for both branches and the single hash of the guard. Use affected tests only.

## Addendum 29 · 12:40 CET 19 Dec 2026 · prepare §4F stage record revision 3 now, in parallel with Local -80 addendum 3

So that the §4F Science resubmission can go out as soon as Local accepts, prepare **stage record revision 3** now. It binds:
- the launch binding at **d008d6b11**, which already contains Local -74 addendum 5 (3083cd6b9; stage inputs `5e424532…`);
- the canonical modules `bc_lease_guard.py` (a1a95e24) and `d3c_audit_isolation.py` (f7468b4f).

Map **each of the six Science REVISE items** (`reports/20261219-sci-packets/B4F_STAGE_SCIENCE_RULING.md`) to the exact code, test or record that answers it, one line each. Include Coordinator note revision 1 for items 4 and 6.

Keep it concise: Science refuses large inputs. Put the summary in a short `.md` of at most 15 KB plus one JSON, both under `reports/`.

If Local's -80 addendum 3 changes the tip, rebind only the hashes. CPU only; no launch.

**Same for D.3c (-76).** Prepare the D.3c record rebind to **ffa8eb571**, mapping the Science r4 items 1–4 in the same short format.

## Addendum 30 · 13:12 CET 19 Dec 2026 · Science §4F stage r2 REVISE: Compute items, all in one pass → stage record revision 4

The ruling is `reports/20261219-sci-packets/B4F_STAGE_R2_SCIENCE_RULING.md`. The Coordinator's answers to items 1, 2 and 6 are in `reports/20261219-4f-stage/COORDINATOR_NOTE.md` revision 2, and the prediction artefact is `PREDICTION_AND_ANALYSIS.md` (`378c0b7fc9357cda0cc5eae056bb6550153c2f13899fba02843b06e3776474f4`). Your items:

- **Item 2: binding.**
  - Rebind `pins.json` (code, data, refit, job, analysis) to **d008d6b11** and stage inputs `5e424532…`.
  - Re-run `verify_packet.py` at d008d6b11.
  - Publish a **cleared extract** of the effective data, refit, job and analysis pins, plus the fresh verification receipt.
- **Item 3, Compute part: results, not test names.** Run the integration checks and publish their **actual outputs** (inputs, decisions, refusals, digests):
  - foreign inputs, prior inputs and unauthorised sealed inputs, each refused;
  - a separate baseline identity per start and per attempt;
  - joins with the baseline only at scoring.

  Keep each result file short.
- **Item 4: accounting.**
  - Set §4F to **`allow_charged_fallback=False`**, so it requires actual uncapped spend as D.3c does. Do not try to prove an equivalent charge.
  - Add tests for each case: actual spend missing; a capped actual; restart and reload, which needs fresh reconciliation; and outstanding reservations counted in Q before admission.
  - Keep `bc_lease_guard.py` byte-identical on both branches. If the module must change, update the D.3c tip as well and report both hashes.
- **Item 5: cost derivation and release evidence.**
  - **Derivation.** Show how the 0.57010332 GPU-h per start is built, **per task**: calls × measured per-call maximum, runs, forecasts, staging, startup and chargeable overhead. Label every figure as either a measured maximum from r4 or an enforced bound, and show which bound enforces the 260 total. That bound is the ledger predicate, not U_max.
  - **Evidence**, from cleared artifacts you already have or from one CPU-only rehearsal:
    - bounded lease release: the time from detection to confirmed release, including a stalled primary;
    - evidence preserved through `condor_rm` and through eviction (ON_EXIT_OR_EVICT);
    - storage checks covering partial outputs and the verified copies.

    A GPU rehearsal is allowed only inside the 2.0 GPU-h engineering cap; 0.84 GPU-h is spent. Prefer CPU.
- **Item 6: job manifest.** Bind the recovery rule from note revision 2 in `execution_plan.json`. Publish the remaining-allowances table from the reconciled ledger.

**Deliver** stage record revision 4: a short .md (at most 15 KB) plus one JSON, with item-by-item pointers. Then Local re-checks only the item-4 code change. CPU only unless stated; no launch.

### Addendum 30a · 13:14 · shared with D.3c r5 item 3: a hard cost bound that does not depend on callbacks

Science D.3c r5 says: "Continued polling after unconfirmed release does not establish a hard cost bound", and "a callback timeout alone cannot establish lease termination". §4F item 5 asks the same. For §4F, add both of the following, and put the evidence for each in stage record revision 4:

1. **A hard scheduler-side limit**, which does not depend on our callbacks. On HTCondor, use `allowed_job_duration` or `periodic_remove` set to U_max, staging included, plus the 60 s reserve. The scheduler then ends the job and frees the card even if every callback stalls.
2. **Charging while release is unconfirmed.** Until a release is confirmed, the ledger charges the unit up to its hard limit, not only up to the last poll. The charge bound is then min(U_max + 60 s, the scheduler limit), with no dependence on callbacks.

If these change `bc_lease_guard.py`, keep it identical on both branches.

## Addendum 31 · 14:02 CET 19 Dec 2026 · §4F minor M1, first (small), then the D.3c fixes in -76 addendum 16

Local -80 addendum 4 (`coord/local` f65bf66b0) gives the §4F binding b99e3343e **ACCEPT WITH MINORS**. Fix M1: `B4FBudgetGuard.mark_release_unconfirmed` (`b4f_guards.py:594-619`) must refuse unless `unit_id` matches the active unit. A stray call must not raise S. Add one test.

Then refresh stage record revision 4 to **4a**, with only the hash and binding changes. Fold in Local -74 addendum 6's actual results by digest: `actual_contract_results.json` `e5b8a5eb…`, where every family overlap is 0. State the K/P **deployed weight pins as a launch-time condition**: the refits run inside the stage, and their digests are checked at the blind order-0 checkpoint **before exposure**, distinct K/P and each matching its loaded refit. The Coordinator then submits to Science; no further Local re-check is needed for M1.

## Addendum 32 · 14:34 CET 19 Dec 2026 · Science §4F r3 REVISE: Compute items → stage record revision 5

The ruling is `reports/20261219-sci-packets/B4F_STAGE_R3_SCIENCE_RULING.md`. The Coordinator's answers are in note revision 3 and `PREDICTION_AND_ANALYSIS.md` revision 1 (`ca2d0470749b46bb7f4581e0a2835f0a80e7e43602d56408a6d3781c4ae86f73`). Your items:

1. **Binding and extracts.**
   - Regenerate **one** remaining-allowances file from the reconciled ledger and withdraw the other digest. Explain where `2c3cfd7d…` and `4d0cfe59…` each came from.
   - Publish the effective cleared extracts as **separate small files**, each under 15 KB: data pins, roster pins, refit pins, job pins and analysis pins. Also publish the current `verification.json`.
   - Record revision 5 binds all of them by digest.
2. **Verify my scoring bindings against the code** (note revision 3 and the prediction artefact), with file:line:
   - a divergent or failed search run is `final_outcome` `divergent` or `infrastructure_failure`, counts against the caps, is never adopted as incumbent and is never retried;
   - the terminal endpoint is the audited final incumbent, or the start configuration (gain 0) when there is no valid incumbent;
   - a non-finite audit gain makes the endpoint invalid, and `MISSING_ENDPOINT` follows.

   **If the code differs from any of these, stop and report it.** Do not change the binding yourself.
3. **Item 3: durable consumption.** Implement or point to:
   - the consumption record written **before** each one-time refit and each audit, with refusal on a record that has no terminal receipt, on restart and on ambiguity;
   - the **pre-campaign loaded-weight gate** (digests published, K ≠ P, each matching its refit receipt and the routing table), run before any order-0 campaign and kept separate from the blind checkpoint.

   Add tests.
4. **Item 4: show that the scheduler enforces the bound when both callbacks stall.** Submit **CPU-only** HTCondor test jobs on the same schedd and pool, using the §4F submit template: the same `allowed_job_duration` and `periodic_remove` expressions, with the limit **scaled to 180 s**. The payload stalls both release callbacks and keeps the slot busy. Show from the scheduler's own records (`condor_history`, the user log) that the job is removed at about 180 s plus the scheduler's evaluation interval, and that the slot is freed. Report the observed overshoot, and derive the worst-case chargeable occupancy for 3,660 s from `PERIODIC_EXPR_INTERVAL` and the removal latency.
5. **Item 5: recoverable partial evidence.** In the same CPU test series, write partial evidence files with known SHA-256, then:
   - (a) `condor_rm` one job;
   - (b) evict another with `condor_vacate_job` or the equivalent.

   Retrieve the partial output: ON_EXIT_OR_EVICT spool, or `condor_transfer_data` where it applies. Show that the hashes match. Explain why job 760600's retrieval failed, and fix the cause.

**Limits.** At most **4 CPU-only test jobs**: no GPU request, no model, no data, no exposure. The §4F engineering GPU allowance stays closed. Keep `bc_lease_guard.py` byte-identical across branches.

**Deliver** record revision 5: a short .md, the JSON, and the small extract files. Local then re-checks only the item-3 code.

## Addendum 33 · 14:58 CET 19 Dec 2026 · three STOPs from addendum 32: pin the executor, tighten the scheduler limit, preserve evidence

Your STOPs were correct, and the Coordinator withdraws the search-run rule it drafted (`PREDICTION_AND_ANALYSIS.md` revision 2, `66df1d17f876e3caa2c60716ca5dfcf61b2d7660e066e4ab49801eefba9d5db2`). Do all three of the following in one pass.

1. **Pin the campaign executor (root cause of the item-2 STOP).**
   - The job pins say "pinned campaign bundle/code … exact list and hashes bound before launch", and `arm_executor` is loaded from config. **Bind it now.** Name the exact callable and the code that actually runs K, P, L and X search campaigns, and pin commit, path and SHA-256. This is presumably the §4A campaign machinery that the r4 qualification replay ran (760398.0).
   - Quote, with file:line, what that executor does:
     - with a divergent or failed search run: its `final_outcome`, cap accounting, incumbent adoption and retry;
     - with the terminal endpoint when no valid incumbent exists;
     - with `cap_stop`;
     - with `status` and `audit_raw_gains` in the record that `b4f_analysis` consumes.
   - **Change nothing.** The Coordinator binds those facts verbatim.
   - If no executor exists yet that produces the `b4f_analysis` audits schema, report that plainly as a gap.
2. **Scheduler bound (item 4).** `PERIODIC_EXPR_INTERVAL=60` allows 3,720.8 s. Set `allowed_job_duration` and `periodic_remove` to **3,599 s**, so that the worst case is 3,599 + 60 + 0.804 = 3,659.8 s ≤ 3,660 s; the charge bound stays 3,660 s. Check that the in-job U_max watchdog still fires first. Update `verify_packet` and the tests. No new scheduler test is needed: 760610.0 already measured the latency.
3. **Evidence preservation (item 5).** `condor_rm` never transfers output, and `condor_transfer_data` failed because the paths were wrong. Make preservation independent of removal:
   - (a) **termination by hold, not remove:** `periodic_hold` at the bound and `ON_EXIT_OR_EVICT`; then `condor_transfer_data` from the spool, `condor_rm` only after a verified hash match;
   - (b) **and/or incremental push:** `condor_chirp put` of each sealed partial evidence file to the submit side as it is written.

   Debug the retrieval failure of 760612 and 760613: `initialdir` and transfer path on the submit host. Prove that the retrieved partial files match by hash on a held job and on an evicted job. Use **at most 3 new CPU-only test jobs**; no GPU, model or data.

**Deliver** record revision 6, with the executor pin and the quoted rules as a short extract file of its own. Local then re-checks the item-3 code (ae0e559ae) and these changes once. If the hold-based termination changes the dead-man or the release path, keep `bc_lease_guard.py` identical on both branches.

## Addendum 34 · 15:20 CET 19 Dec 2026 · implement and pin the §4F campaign and audit executors (P1; after -76 addendum 17)

Addendum 33 found that **no executor exists** that runs K, P, L and X search campaigns or produces `paperb_b4f_audits/v1`. Items 2 and 3 of addendum 33 are accepted: the 3,599 s hold bound, and hold, spool and hash-verified retrieval (760614–760616). Now build the executors. This implements the accepted design v2; it is **not** a new design. **Compute implements; Local reviews.**

1. **`r1/c3/b4f_executor.py`: `arm_executor`.** Reuse the §4A campaign machinery (`a4_campaign_runner.py` @ `df455b99…`, the released D.3 `run_chunk` path). Do not write a new search loop.
   - **Routing**, from `b4f_contracts.policy_routing_table`:
     - K is the Kev sidecar with the utility-selected refit (1e−4);
     - P is the Kev sidecar with the RPS-selected refit (3e−5);
     - L is the fitted LADDER rule;
     - X is history-only.
   - **Identical** proposer settings, legality, the 20-run and 80-call caps, and resets across all four arms.
   - Wire in the consumers, `B4FCampaignLimits`, the refit guard and the consumption records.
2. **Search semantics are inherited, not invented.** The `final_outcome`, cap accounting, incumbent adoption, retry and terminal-endpoint rules are **§4A's existing rules** (`a4_campaign_runner.py:1813-1918`), used unchanged. Quote them verbatim with file:line in a short extract. If §4F needs any deviation, **do not make it**: report it, and the Coordinator takes it to Science.
3. **`audit_executor`.** Ten common audit seeds per start, from the roster. Each audit is single-use behind its consumption record. Reuse §4A's audit code path. It emits `paperb_b4f_audits/v1` records exactly as `b4f_analysis.validate_audits` consumes them: `status`, ten `audit_raw_gains` and `cap_stop`.
4. **Bind both** in the launch config (`arm_executor` and `audit_executor` as `module:callable`) and in `verify_packet`. A launch without them is refused.
5. **End-to-end CPU fixture test.** Run one cleared fixture start through runner, executor, audit and `b4f_analysis`, using the existing fake or stub model servers and no real model or data. Include one divergent search run and one non-finite audit gain, and show their recorded consequences.
6. **Cost representativeness.** In a short note, list what the r4 timing replay (`replay75.py`) did **not** exercise compared with the real executor path: task training, audits, staging. Say whether c = 0.0564 GPU-h per campaign still bounds the real path, or what would be needed to check it. **Do not run GPU**; the engineering cap stays closed. The Coordinator puts this to Science.

**Deliver** stage record revision 7 with the executor pins and the quoted rules. Then Local reviews the executors together with the addendum 32 and 33 code, in one review.

### Addendum 34a · 15:43 · fold Local -80 addendum 6 into addendum 34 (one review afterwards)

Local (`coord/local` dd79148c5; attack file at review branch 0943c5bde) found five blockers and two minors on the item-3 code. Fix them together with the executors:
- **B1.** The weight gate is skipped when the roster order is missing or has the wrong type. Validate the roster row and `order` strictly, and refuse otherwise.
- **B2.** An orphan audit consumption record is missed after state loss. Scan the consumption root on disk, not only the in-memory state.
- **B3.** The audit retry allowance must be **stage-wide**, one in total, not per start.
- **B4.** `seeds` is required in audit consumption records.
- **B5.** The consumption and weight-gate roots are **mandatory**; there is no silent disable.
- **M1.** The audit retry is allowed only after a proven environment refusal before any fit or label read, as `execution_plan.json` binds it.
- **M2.** The weight gate requires valid and distinct 64-hex K and P identity digests.

Local's nine new tests must pass unchanged.

## Addendum 35 · 15:56 CET 19 Dec 2026 · cost-qualification plan, CPU-only planning (no GPU)

The Science ruling is `reports/20261219-sci-packets/B4F_COST_QUALIFICATION_SCIENCE_RULING.md` (REVISE, design draft). Prepare the **qualification plan** for Science; run nothing on GPU.

1. **Workload inventory for all seven T0 tasks.** From cleared task metadata and released development timing records only (no protected, sealed or §4A outcome reads), tabulate each task's demand in five categories: training (epochs, steps, data size), verification runs, audit fits, inference, and I/O and staging bytes. Rank the tasks.
2. **The covering set.**
   - Prospectively, propose the **smallest set of tasks whose measured workload would bound every other task's in every cost component**, ties broken by fixed task ID and then start ID.
   - Give the independent argument for each omitted task and component. If no set smaller than seven covers everything, say so.
   - Choose one high-demand cleared **development** start per selected task. The starts must be disjoint from all 364 reserved starts and their audit seeds, and you must show the disjointness check.
3. **Qualification cost and fit.**
   - Give a conservative per-campaign bound for the real path, and from it the projected cost of the qualification: the covering set × 4 arms, plus cold and partial-job overhead and worst-case reservations.
   - Compare it with the remaining engineering allowance of 1.16 GPU-h and its admission reserve.
   - State plainly whether it fits. If it does not, give the smallest additional GPU-h needed. The Coordinator would take that to the author as a budget request; do not borrow from the campaign or refit caps.
4. **Pins and measurement design.** Pin the A100 configuration, production executor (8be50642e), model and refit loading path, concurrency, job packing and arm orders. Define the nonoverlapping cost components and how each is measured: summed billable card-time, maxima, shared overhead counted once per start, divided by 4 to give c. Include the separate audit-CPU check against 9.21 s per fit and 48 CPU-h. Use the frozen rule m = min(52, floor(260/(30.8c))) and 7m starts, and stop if m < 2.
5. **Reconcile** R3's 207.52 GPU-h projection with the 90.37 buffered GPU-h that r4 implies at N = 364.

**Deliver** one short plan (.md of at most 15 KB plus a JSON). The Coordinator checks the allowances and submits it to Science. CPU only.

## Addendum 36 · 16:09 CET 19 Dec 2026 · cost qualification r2 REVISE: verified coverage, priced as two options (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_COST_QUALIFICATION_R2_SCIENCE_RULING.md`. Produce one revised plan that prices **two options**. The author chooses the budget, and Science rules on the coverage.

**Option A, compressed with a 4 × 4 Latin square.**
- **Starts.** Add `openml_credit_approval`, the highest OpenML worker demand at 64.9 s, as a fourth start, so the set is {digits_mlp, tabular_mlp, openml_climate, openml_credit_approval}.
- **Arm orders.** Use a **4 × 4 Latin square**, so that every arm occupies every position exactly once. This answers "three orders leave arm positions uncovered".
- **Coverage of the three tasks that remain omitted (sonar, ionosphere, breast_w).** Verify it independently, **component by component and at the level of the selected start**, not from historical per-task maxima:
  - OpenML training and verification: model type, max_iter, trees and depth bounds against the cells of each selected start;
  - audit-fit CPU: per-fit bounds, since equal counts do not bound the CPU;
  - inference: show that the selected tabular start actually reaches the prompt and proposer maxima, or else add an allowance;
  - I/O.
- **Allowances.** Where coverage is not shown, add a conservative explicit allowance. Cover zero-observation cases, unexercised runs, tokens, forecasts and loading.

**Option B, all seven tasks.** One high-demand cleared development start per task, 28 campaigns. Rotate arm orders so that every arm × position is covered.

**For both options:**
1. **Price** them with c as the sum of the arm-specific component maxima plus shared overhead, divided by 4. Shared overhead is **included**: Science computes about 0.182 GPU-h per campaign, giving an illustrative m = 46. Count occupied waiting, cold, partial and shared costs exactly once.
2. **Reservation.** The reservation is **1.016667 GPU-h per job**, the 3,660 s charge bound, not 1.0.
3. **Serial admission ledger.** For every job in order, give the settled spend, the outstanding liability and the required headroom at each admission. State the exact total cap needed and the increase over 2.0, **rounded up**.
4. **Audit CPU.** Check the exact per-fit ceiling, and the cumulative CPU allowance covering qualification, production (18,200 fits = 46.58 CPU-h at the ceiling), overhead and recovery, against 48 CPU-h. Say plainly if the margin is too thin.
5. **Illustrative N.** Give it under each option's conservative c, clearly labelled as not frozen.

Deliver one short .md and its JSON. The Coordinator then puts the two prices to the author, and the chosen option goes to Science.

## Addendum 37 · 16:20 CET 19 Dec 2026 · executor blockers B1–B10 and M1 from Local -80 addendum 8 (CPU only)

Local (`coord/local` cf441411c; attack file on its review branch) gives the executors at 8be50642e **NOT ACCEPT**. Fix everything in one pass:
- **B1.** The metric must come from each task's own primary metric; do not hardcode `val_score`. This is a correctness bug for five of the seven tasks.
- **B2.** `cap_stop` must use the released vocabulary, including `llm_call_cap`.
- **B3.** Write the §4A early final snapshot on every non-COMPLETE arm, as quoted.
- **B4.** Evaluate `B4FFallbackRule` on the real path: the denominator, the > 1 % threshold, the STOP and the MISSING endpoint.
- **B5.** Call the runner's `audit_fit` callback **before** each fit, so that durable limits apply before and not after.
- **B6.** The audit reads go through `consumers.audit_read_search`.
- **B7.** Honour `apply_env` exactly as §4A does (`apply_proposer_environment`).
- **B8.** Produce the first-actionable-disagreement traces that the design requires.
- **B9.** Produce the `environment_refusal` status on a genuine environment refusal before any fit or label read.
- **B10.** Fix the stage-record and pin hash for `test_b4f_launch_binding.py`. Regenerate all hashes with `verify_packet`.
- **M1.** `proposer_manifest` is required.

**After that, before any qualification:** extend the E2E fixture so that it runs at least one OpenML-style task, which has a non-`val_score` metric, and one MLP task. List every replaced part.

Local's attack tests must pass unchanged. Then Local re-checks once.

**Note on cost qualification (Science r3, `B4F_COST_QUALIFICATION_R3_SCIENCE_RULING.md`).** Option A is accepted subject to verification, with one serial A100 job per four-arm start. The qualification needs owner approval for two things: the per-start job bound of **5,675 s (1.576389 GPU-h)** and an engineering cap of **7.146 GPU-h**. Do not prepare any submission until the Coordinator records that approval.

### §4A storage protection · 16:40 CET 19 Dec 2026 (owner notice, 15:42; applies to this card)

Compute acknowledged the notice on -63 at 99dea2944. It applies here too. Latest sample, 15:35Z: `state=protected`; `/work/dwong` has 31.19 GB free against a floor of 28.19 GB, leaving a **margin of 0.53 GB**; `/home/dwong` has **0 bytes free**.
- On both DeepThought hosts: **no new staging in `/home/dwong`**. `/work/dwong` is reserved for the §4A relay and for existing commitments.
- **Defer** discretionary staging, bulk archives and caches there until §4A is reconciled. This includes any further archive to `/work/dwong/r1_archive` (-77 addendum 16); the -75 qualification archive that is already done stays as it is.
- **Before any new optional write on those hosts**, including HTCondor submit dirs, spool and transfer staging: run `python3 -B .work-edits/storage-20261219/section4a_space.py --admit EXTRA_BYTES` on the Mac with the peak in bytes, concurrent writes included. A nonzero exit holds that write alone.
- For §4F, put the peak staging location and its byte count for the cost qualification, and for production, in the plan. The 29.16 GB r4 bundle must not land on `/home/dwong` or `/work/dwong`.

No deletion, move, re-link, host setting, spending or restart is authorised by this notice. Keep independent work going.

## Addendum 38 · 17:10 CET 19 Dec 2026 · two binding gaps from Local -80 addendum 9 (small)

Local (`coord/local` 41dce2d10) verified B1–B8 and B10 on the real path, including the registry metric and the real event stream. Two gaps remain:
1. **M1.** `executor_config` or `executor_config_path` becomes **required** in the wrapper's `REQUIRED_CONFIG`, and `B4FUnitRunner` refuses `executor_config=None`, so that the `proposer_manifest` check cannot be bypassed.
2. **B9.** Bind and **require** a production environment-refusal producer on the launch path: a pre-fit audit environment probe declared in `executor_config` and in `execution_plan.json`. Refuse a launch without one. Test that the bound production probe produces a zero-fit `environment_refusal`.

Local's addendum 6, 8 and 9 tests must pass unchanged. Update stage record revision 8 to 8a, hashes only. Then Local re-checks these two gaps.

Local's list of the eight parts the E2E test replaces (`reports/20261219-80-addendum-9…`) also becomes the checklist of what the real-path cost qualification must exercise unreplaced.

## Addendum 39 · 17:51 CET 19 Dec 2026 · B9 probe identity, with a joint root cause (small)

Local -80 addendum 10 (`coord/local` 7eed1d373): M1 passes. B9 is still open, because a `module:name` string is checked only for its form. Any string passes, `"math:pi"` or `"os:getcwd"` included, and the error surfaces only after the four arms have run.

**Joint root cause.** This is B9's second return of the same kind. The cause is that a declared callable is validated as text, not as the object the code will actually run. **Fix it at the class level.**

Every `module:name` declaration on the launch path must be:
- **resolved at binding validation** (import it and require a callable);
- **pinned to its exact production identity** before any arm.

This covers the arm and audit executors, the audit environment probe and any other declared hook in `executor_config` and `execution_plan.json`. The probe must be `r1.c3.b4f_executor:production_audit_environment_probe`. One shared helper does this in both the wrapper and `B4FUnitRunner`. Injected callables stay allowed only on the direct unit-test path, as Local specifies.

Local's addendum 10 tests (7 now failing) must pass, and its addendum 6, 8 and 9 tests must pass unchanged. Update the stage record to revision 8b, hashes only. Then Local re-checks once.

## Addendum 40 · 18:30 CET 19 Dec 2026 · close the launch-hook class: bind once, then never re-resolve

Local -80 addendum 11 (`coord/local` 39d6b4b09) found two class-level blockers:
1. Only three of the hooks are pinned. `manager_factory`, `worker_factory`, `x_supply`, `audit_runner`, `tokenizers` and the `audit_runner` probe fallback accept any callable.
2. Hooks are resolved again after binding: the executor re-imports the strings, and the wrapper and executor re-read `executor_config_path`. A monkeypatch made after binding is therefore what actually runs.

This is the **third** return on the launch binding. The common root cause is that **strings live past binding**. Use this design, and only this design:
- **Bind once.** The wrapper reads the launch and executor configuration **once**, records its sha256, and produces one immutable `BoundLaunch` object, holding resolved callables plus the frozen config. `B4FUnitRunner`, `arm_executor` and `audit_executor` accept **only** that object. Remove `_resolve_callable` and every re-read of `executor_config_path` from the run path; a string reaching the executor is a refusal.
- **Pin everything or refuse.** Every hook key that `_is_hook_key` matches either has a production identity in the stage record, added to `PINNED_LAUNCH_HOOKS`, or is refused as a `module:name` declaration. Hooks that production does not need, such as test fixtures, are refused.
- **Identity, not text.** The pinned identity is checked against the resolved object: its module file sha256 and its qualname, compared with the stage-record code hashes. An alias or re-export pointing at a different object fails. A monkeypatch made after binding has no effect, because the bound object is used.
- Injected callables stay only on the direct unit-test path, as before.

Local's addendum 11 tests (7 failing) must pass, and its addendum 6, 8, 9 and 10 tests must pass unchanged. Update the stage record to revision 8c.

Local also writes up front, in its next check, the **complete acceptance criteria for the launch-binding class**, so that any remaining issue is listed at once.

## Addendum 41 (record) · 19:02 CET 19 Dec 2026

The Coordinator accepts addendum 41 (61410c376) as the direct follow-up to Local -80 addendum 12, whose next step named this fix. Local re-checks it in -80 addendum 13. It is noted that main 4dbd604e8, an owner commit, adds the dual-v100 storage rule (`canon/COMPUTE.md`): if §4F or C ever uses dual-v100, use only `/data`, and run `tools/dual_v100_storage.py` before each launch.

## Addendum 42 · 19:35 CET 19 Dec 2026 · stage r4: one effective manifest, plus the qualification protocol (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_STAGE_R4_SCIENCE_RULING.md`. Science accepts the launch-binding code at 2abadb886 and asks for no further hook fix. Deliver **two packets in one pass**.

**Packet 1 — one effective stage manifest at 2abadb886** (r4 items 1–4):
1. Reconcile d008d6b11, 6151221de / 5e424532 and 2abadb886 into **one** manifest. Resolve the two allowances digests `4d0cfe59…` and `2c3cfd7d…`: say which is effective and why. Record:
   - supersessions;
   - the effective data, roster, refit, job, environment, analysis and prediction hashes;
   - permitted operations and seals;
   - remaining allowances;
   - verification receipts.
2. **The search-divergence rule, bound to the actual code.** Quote, with file:line and sha256, how the executor and the downstream analysis handle:
   - failed and divergent search runs;
   - cap accounting;
   - incumbent adoption;
   - retries;
   - the terminal fallback;
   - invalid endpoints.
   The Coordinator then copies that quote verbatim into `PREDICTION_AND_ANALYSIS.md` before any exposure. Do not invent a rule: state only what the code does.
3. **Loaded-weight checks and consumption.** Show where both loaded K and P weight checks run before the first campaign, separately from the blind four-campaign checkpoint. Show the durable consumption record before each one-time refit and audit, the refusal on ambiguous or spent use, and the recovery exceptions. Give file:line and a test for each.
4. **Addendum 33 receipts.** List them, cleared. Then state **which bound governs the qualification**. The current hold is 3,599 s with a 3,660 s charge; the qualification needs a 5,675 s job bound. A changed hold or bound must be enforced and verified separately: stalled callbacks, partial retrieval with hash match through removal and eviction. Reuse matching proofs, and give new proofs only for what changes.

**Packet 2 — the qualification protocol** (option A, `B4F_COST_QUALIFICATION_R3_SCIENCE_RULING.md`), for Science before any run:
- a timing-only scope;
- cleared non-study inputs only;
- the deployed path at 2abadb886;
- reservations and the serial ledger at 5,675 s per job;
- termination and preservation controls;
- the staging location and peak bytes, admitted by `section4a_space.py` where on DeepThought;
- the **timing → c** and **c → m** rules, frozen before any timing is observed;
- the result packet contents Science lists: protocol and pins, hardware, the job and attempt ledger, raw timing and billing receipts, coverage, overheads, failures, censoring, termination and retrieval evidence, a reproducible c, and the m selection with costs reconciled to 260 / 48 / 2 / the engineering cap.

**Also:** run the matched final-release suite at 2abadb886, which must show 0 new FAILED or ERROR ids against the release baseline, and report it for the Coordinator's technical acceptance (r4 item 5).

Deliver the two packets as .md and JSON files. No GPU, no host write, no launch.

## Addendum 43 · 20:34 CET 19 Dec 2026 · a qualification staging route with no new bytes on deepthought (read-only investigation)

`section4a_space.py --admit 29162928357` returned rc 1 (margin 0.51 GB). That staging route is closed while §4A runs. Find a route that **writes no new bytes** to deepthought `/home/dwong`, `/work/dwong` or its `/tmp`, or one that passes the admission check, and list every option with its exact byte count and the volume it lands on. Candidates:
- reuse an **existing, hash-verified** copy of the r4 bundle in place and read-only, for example the -75 r1–r4 archive at `/work/dwong/r1_archive/pbc-20261219-75-qual/`, provided it holds the bundle and its hashes match. Any new bytes stay at zero, apart from small outputs, which must also be admitted;
- HTCondor file transfer from a source that never lands on deepthought, such as the execute node fetching directly. Check the schedd spool location and its byte cost;
- any pool-local scratch on the execute node.

Report also the spool and output bytes per job, and run the admission check on those. Make no host write, submission or deletion; this is read-only. Report the options; the Coordinator chooses.

## Addendum 44 · 20:37 CET 19 Dec 2026 · qualification protocol r2, CPU work only (Science protocol r1 REVISE)

The ruling is `reports/20261219-sci-packets/B4F_QUALIFICATION_PROTOCOL_R1_SCIENCE_RULING.md`. Revise the protocol in one pass:
- **Item 2 · seeds.** Reuse the 44 released D3 seed ids as **fixed engineering fixtures** only. Record and reconcile exactly the 88 collisions in the qualification manifest. Verify their cleared provenance, their isolation from Paper C state and inputs, and that §4F and §4A stay excluded. Keep the failed scan and the unchanged production collision checker. Any additional collision blocks the reuse.
- **Item 3 · bound.** Plan on **5,676 s per job and 7.147 GPU-h** (four full reservations total 7.146666667 including the 0.84 spent). Specify the amendment of the conflicting 1.0 GPU-h per-start guard and of every dependent enforcement and ledger binding. Write it, but do not apply it before the owner approves.
- **Item 4 · rehearsal.** Plan, without submitting, the changed-bound rehearsal: actual card release with both callbacks stalled, measuring enforcement latency and billing, and held or evicted partial retrieval with hashes and no re-execution. **Do not submit anything.** Every write on DeepThought is blocked by the §4A hold (addendum 43). Say whether any part can be rehearsed with zero bytes on DeepThought, for example on TASL-7.
- **Item 6.** Freeze the component maxima, floors, shared overhead, billed reconciliation, rounding and the c → m formula; any failed, truncated or stopped job invalidates the qualification.
- **Item 7.** Correct the CPU accounting to **370 units**: 2,347.912 s total overhead, about 6.3457 s per unit, with the fit STOP kept.
- **Item 8.** Give the list of checks before admission. The divergence quote is now in `PREDICTION_AND_ANALYSIS.md` revision 3.

Deliver protocol revision 2 as .md and JSON.

## Addendum 45 · 20:38 CET 19 Dec 2026 · stage r5 items 1–3: record 8e, divergence invariants, full matched comparison (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_STAGE_R5_SCIENCE_RULING.md`. It runs alongside addendum 44.

**1 · Stage record revision 8e at 2abadb886.**
- Bind the prediction artefact revision 3: `coord/coordinator` `reports/20261219-4f-stage/PREDICTION_AND_ANALYSIS.md`, sha256 `78d5ccb3760ccbc856f146a1d757023b607a1614b17c2f56730031f44569ed6c`.
- Replace the stale references to prediction revision 2 (`66df1d17…`) and to stage revision 4, keeping the supersessions.
- Record the permitted reads, the complete reporting scope and the publication scope.
- Verify the resulting pins with `verify_packet`.

The Coordinator publishes the prediction artefact on main before any exposure and gives you the main commit to bind as well.

**2 · Divergence invariants from the pinned path.** Supply decisive source and test receipts, adding a test only where none exists, showing that:
- (a) a KEPT run with a non-finite or missing executed metric is rejected and never becomes the incumbent;
- (b) with zero keeps, the incumbent equals the shared start;
- (c) an invalid non-cap STOP is excluded from the primary endpoint **even when an early final exists**.

Quote file:line and sha256. If any invariant does not hold, say so plainly and propose the smallest fix. Do not change code before the Coordinator decides.

**3 · Full matched comparison.** Run the **full** suite at release base `a4c3262c6` in the same environment, the same shared repository state and the same interpreter as your addendum 42 candidate run at 2abadb886. Compare the FAILED/ERROR id sets. Zero new ids is required. Reuse the candidate log from addendum 42 if the environment is unchanged; otherwise run both again.

**Addendum 45, note at 20:39.** The prediction artefact revision 3 is published on main at `282da3cb4465d95ccab23bea0f21b56fea30d579`, path `docs/r1/reports/b4f_20261219/PREDICTION_AND_ANALYSIS.md`, sha256 `78d5ccb3760ccbc856f146a1d757023b607a1614b17c2f56730031f44569ed6c`, identical to the coord copy. Bind both in record 8e.

## Addendum 46 · 20:40 CET 19 Dec 2026 · OWNER DECISION (19 Dec 20:39, coordinator.alerts): +5.146 GPU-h; pursue the 5,675 s alternative inside 7.146

**Recorded.** The owner approved an **additional 5.146 GPU-h** for §4F engineering qualification. The **total engineering cap is 7.146 GPU-h, including the 0.84 GPU-h already spent.** Production (260), refit (2) and audit (48 CPU-h) limits are unchanged.

**Not authorized:** 7.147 GPU-h, 5,676 s per job, any storage exception, Linger, and any switch of hardware. §4A priority and every existing release requirement stay. Addendum 44's items on 5,676 s and 7.147 are **replaced** by this addendum.

**The Coordinator's assessment of the Science alternative**, a verified termination path of 5,675 s or less within 7.146:
- **The full-bound ledger leaves almost nothing.** Four jobs reserved at 5,675 s come to 6.305556 GPU-h. With the 0.84 spent that is 7.145556, leaving **0.000444 GPU-h (1.6 s)**. That is no room for any GPU rehearsal, and Science requires validation by actual GPU release.
- **The way through is to bring worst-case occupancy below 5,675 s:**
  - keep the per-job bound at 5,675 s;
  - shorten the enforcement interval, currently 60 s (the hold check and dead-man cadence), so that productive 5,615 s + interval + measured teardown ≤ the bound with margin;
  - reserve each job at that verified worst case.

  For example, a verified worst case of ≤ 5,640 s gives reservations of 6.266667 and **0.039333 GPU-h (141.6 s) of headroom**; 5,630 s gives **0.050444 GPU-h (181.6 s)**.
- **The GPU-release rehearsal must fit inside that headroom.** Run one short A100 job with a short bound, both callbacks stalled, a real card release, enforcement latency measured from the scheduler and the billing, and held or evicted partial retrieval verified by hash. It is charged against the same 7.146 cap. The 5,675 s figure itself is then shown by configuration plus arithmetic from the measured latency. **Science must accept** that a rehearsal at a short bound proves the 5,675 s bound. The Coordinator will ask.

**Deliver in one pass (CPU only, no submission):**
1. The enforcement design: the interval, the scheduler hold expression and the dead-man cadence, the worst-case occupancy formula, and the chosen per-job reservation. Every number must be exact and rounded upward.
2. The serial ledger under 7.146: settled spend, liability and headroom at each admission, **including the rehearsal job** and its own reservation.
3. The rehearsal job spec: its bound, its charge and how it measures release latency. Exact teardown measurement, not assumed.
4. **The 1.0 GPU-h per-start guard amendment**, written but not applied: every enforcement point and ledger binding it touches, with file:line.
5. **Every remaining owner decision before launch**, listed plainly. §4A staging admission stays held until the relay closes.
6. If the arithmetic does not fit within 7.146, say so plainly. Do not round down, and do not assume anything.

## Addendum 47 · 20:44 CET 19 Dec 2026 · OWNER: §4F lane moves to Ada GPUs (start setup now, in parallel with addendum 45)

**Owner decision, 19 Dec 2026 20:42 CET** (`.work-edits/paperbc-flow/coordinator.alerts` and `compute.alerts`; local only, and the jump details must **never** be published). The owner approves:
- the Ada hardware change;
- an independent runtime setup on Ada `/data1`;
- direct parallel execution on **up to four completely idle GPUs among 4–7** after validation.

This supersedes the hardware hold and the TASL-only placement for §4F and D.3c. **No further owner launch confirmation is needed for validated work inside the existing allowances**, but Science ACCEPT, PLAN and the technical checks still apply.

**Access and storage.**
- Use only the Mac wrapper `.work-edits/paperbc-flow/ada-ssh '<cmd>'`, or the equivalent route and `rsync` given in `compute.alerts`.
- Write only under the new private remote root named in `compute.alerts`, which already holds the `b4f`, `d3c` and `shared` lock dirs. Do not write to `/ceph` or `/work`.
- Reuse verified artefacts read-only, and copy them with hash verification.
- Do not copy credentials, and do not write route details into any report.

**What the Coordinator checked at 20:44 (one read-only call).**
- The host is `ucrtasl`, with 8 × **NVIDIA RTX 6000 Ada Generation, 48 GB**.
- GPUs 4–7 show 5 MiB used and 0 % utilisation.
- GPUs 0–3 are busy with other users' work: never touch them.
- `Linger=yes` for the remote user.
- `/data1` has 540 GB free, 92 % used, on a shared disk: budget your bytes and keep a cushion.

**Rules for the GPUs.**
- Immediately before any start, recheck every physical GPU UUID, every user's processes, the memory and the leases.
- Use only cards that are completely idle. Suggested split: **4–5 for §4F, 6–7 for D.3c**, with separate reservations and services.
- Set `CUDA_VISIBLE_DEVICES` (by UUID) before **any** CUDA import, child processes included.
- Verify the exclusion and monitor for contention. If a card is claimed, defer that lane, or safely release only our own work. **Never touch another user's process.**

**Unchanged.** §4A (pair, relay, storage, network, monitoring) and all other jobs are protected. There is no DeepThought spool exception and no shared-service use. Every scientific condition, run limit, STOP rule and single-use restriction stays. Validate each lane independently, and dispatch each when it is ready, without waiting for the other. Report the first real setup and validation statuses, and any binding blocker, promptly.

**§4F-specific requirements.**
- **Budget.** The total engineering cap is **7.146 GPU-h, including the 0.84 spent**, and it does not grow. Keep the qualification **serial** within §4F. Production 260, refit 2 and audit 48 CPU-h are unchanged. Do not assume a four-way speedup.
- **Requalify on Ada.** That means timing, equivalence to the reviewed deployment, pins, isolation, recovery, release and data integrity. **The c must be measured on the hardware the production will use.** The A100 timing and the A100 HTCondor termination proofs do not transfer.
- **Rework protocol r2 for Ada.** The termination is no longer an HTCondor hold. Use a host-side hard bound with `Linger=yes`: a `systemd-run --user --scope` with `RuntimeMaxSec`, plus GPU-process cleanup on our own leased UUIDs only. Rebuild the ledger and the per-start guard within the validated existing bounds: W, R and T stay at or below 5,675 s per job, and everything stays inside 7.146.
- **Steps, now.**
  1. Build the environment on Ada under the `b4f` root.
  2. Copy and hash-verify the model weights and support files, about 29.2 GB.
  3. Check the image, binary and model hashes and the llama.cpp build for this GPU.
  4. Run the CPU tests on the Ada host.
  5. Produce an Ada qualification protocol, r3, which the Coordinator sends to Science.

  Only after Science ACCEPT, PLAN and technical acceptance: the short rehearsal, then the four serial qualification jobs.

## Addendum 48 · 20:45 CET 19 Dec 2026 · Coordinator decision on the addendum 45 item 2 STOP: the narrow endpoint-validity repairs are APPROVED (one implementer: Compute)

Compute's report (`coord/compute` 62a7ecfbe) reproduces two failures of the invariants Science requires (stage r5 item 2). Hold all exposure. **Approved repairs, in one pass**, at a new tip on `compute-20261219-75-b4f-launch-binding`, parent 2abadb886:
1. **KEPT validity.** A missing or non-finite executed primary metric can **never** be KEPT, nor become or replace the incumbent. Reject it at the worker-result boundary, so that it is recorded as `failed_invalid` / divergent and still charged. Also refuse an already-kept ledger row that has no finite metric, at extraction and at snapshot. Do this in the §4F executor layer. **Do not edit the pinned harness or the 11 pinned r1/c3 release files.** If the harness must change, STOP and report.
2. **Zero keeps.** Add an explicit assertion, before a zero-keep final is accepted, that the final file map equals the shared start, byte for byte. Fail closed otherwise.
3. **Invalid STOP exclusion.** The runner must honour the executor's terminal status. Any arm terminal other than COMPLETE or a legitimate cap stop (`worker_runs` or `llm_call_cap`) makes the endpoint **invalid**, even when an early final exists, and the audit of that arm is refused, so the endpoint is `MISSING_ENDPOINT`. The audit and the analysis require an authenticated successful terminal record bound to the snapshot. `b4f_analysis` checks the terminal status, not only the audit status and the gains.

**Tests.** Your three `test_add45.py` diagnostics are converted into regression tests that must now pass for the right reason. All of Local's attack files, addenda 6 to 12, and your affected suites must pass unchanged. Regenerate the stage record as revision 8e, with code hashes plus the record items from addendum 45 item 1, and run `verify_packet`.

**Consequence for the prediction artefact.** The quoted search-divergence rule in revision 3 describes the old code. Requote the changed code verbatim, with file:line and sha256, in a new `search_divergence_quote.md`. The Coordinator then issues prediction revision 4 and publishes it on main before any exposure. Local then attack-reviews the repairs.

**Addendum 45 items 1 and 3** (the record and the full matched comparison) continue, at the **new** tip. The full base-versus-candidate comparison must be run at the final candidate.

**Science protocol r2 ruling** (`B4F_QUALIFICATION_PROTOCOL_R2_SCIENCE_RULING.md`, REVISE) is filed. It was written for the A100 and HTCondor path, which addendum 47 now replaces with Ada. Carry its substance into the Ada protocol r3:
- startup inside the 25 s, with a matching deadline origin;
- component bounds proven before the rehearsal is spent: 5 s detection under load, 18 s through confirmed release, 2 s for clock and billing;
- the release and callback windows reconciled with the 18 s;
- a single durable liability;
- duration invariance;
- no second rehearsal.

The HTCondor cadence question falls away on Ada, because the systemd scope with `RuntimeMaxSec` and our own watchdog is the enforcement. The 7.146 total stays.

## Addendum 49 · §4F Ada lane · correction

**CORRECTION · owner clarification 20:46 CET 19 Dec 2026 · Ada non-interference. This supersedes every teardown or cleanup wording in -75 addendum 47 and -76 addendum 19.**

The Ada account is **shared**. **Neither the same UID nor a GPU lease is ever sufficient to signal a process.** Withdrawn:
- "kill only processes on our own leased GPU UUIDs";
- "in our scope **or owned by our user**";
- any `nvidia-smi --query-compute-apps`–based kill.

**Allowed:**
- (a) stop a **verified, job-specific cgroup**, namely the `systemd-run --user --scope` unit created for that exact run, with its unit name and invocation id recorded at start; or
- (b) signal processes **positively identified as belonging to that exact run**, with protection against PID reuse. Before signalling, match the PID **and** its start time (`/proc/<pid>/stat` field 22) **and** its cgroup path against the run's own durable record. A pidfd where available is preferred.

**Forbidden:** broad same-UID sweeps, `pkill`/`killall` by name or user, signalling by GPU occupancy, and `nvidia-smi --gpu-reset` or any GPU reset.

**On ambiguity:** leave every unrelated process untouched, **hold the affected lane** and report.

**Write down the teardown design before testing it:** the exact unit naming, the identity record (unit, invocation id, PIDs with start times, cgroup path) and the stop sequence. The Coordinator records it before any teardown test runs.

**Reusable verified assets** (owner's independent read-only checks). Under `/data1/zli538/paperb_d3a_20261129/`:
- the Gemma model in `models/` matches sha256 `2959c1b0…`;
- `llama-server` in `opt/llama.cpp/build/bin/` matches sha256 `1d01aca7…`.

Reuse them **read-only**, after re-verifying the full sha256 yourself against the pinned deployment values. Do not copy them unless that is needed, which saves `/data1` space. **Check the shared libraries separately**: `ldd` of the binary, the hash of every resolved `.so` and of the CUDA and driver runtime, against what the deployment requires. Write nothing into that old directory; new writes go only under the new private root.

For §4F: the qualification's enforcement and the 18 s release bound must be built on (a) and (b) alone.

## Addendum 50 · 21:04 CET 19 Dec 2026 · Local -80 addendum 14 blockers; fixture decision; teardown recorded; protocol r3 to Science

**Teardown design recorded:** `reports/20261219-ada/TEARDOWN_DESIGN_RECORD.md`. A teardown test may now run, under the conditions it states.

**Fix Local's two blockers** (`coord/local` 0f342bdcd), at a new tip with parent `05c326190`:
1. **Authentication that is not self-referential.** `authenticated_endpoint`, `validate_audits` and `analyze` must check the arm document against an **external** expected seal: the runner's sealed terminal digest and the sealed unit evidence or audit-record digest, passed in from durable runner state. They must not use a digest recomputed from the document itself. A fabricated document with a self-consistent digest must fail.
2. **Eligible terminals by explicit allowlist.** COMPLETE counts as a valid endpoint only when `ended_on` is in an explicit allowlist of normal-completion values, plus the legitimate cap stops `worker_runs` and `llm_call_cap`. Everything else, including `error`, `no_fundable_candidate`, unknown values and empty values, is invalid → `MISSING_ENDPOINT`. Quote the allowlist and its source.

**Coordinator decision on the test conflicts:**
- Your two `test_b4f.py` fixtures may be updated to build authenticated, sealed records, keeping what they assert.
- Local owns its attack files and writes **new versioned copies**; the old files stay unchanged. Each keeps its attack's intent under the approved addendum 48 semantics:
  - a KEPT infinity is **refused**, not divergent;
  - durable per-fit charging is tested with a sealed COMPLETE terminal;
  - the environment-refusal test uses a sealed terminal;
  - the hash pins in addenda 12 and 13 move to the final tip.
- Do not edit Local's files.

**After the fix:**
- requote the search-divergence rule, executor and analysis, at the final tip. The Coordinator publishes prediction revision 4 only from that final quote; the quote in addendum 48 is not used;
- stage record revision 8f;
- `verify_packet`;
- the full matched comparison, at the final tip.

**Ada protocol r3.** The Coordinator sends it to Science now, to have every remaining blocker listed at once. Continue the deployment evidence in parallel: a native Ada build or proof of equivalence, library hashes, the A ≤ 4 s startup and the 18 s release components.

**On the guard amendment.** The owner's 20:42 decision says: "Adapt per-start guard only within validated existing bounds." The Coordinator reads this as owner authority for the qualification-only profile, U = (T+4)/3600 and H = 21/3600 with no retry, **once it is validated** inside 5,675 s per job and 7.146 total. No further owner signature is needed. Apply it only after Science ACCEPTs r3.

## Addendum 51 · 21:07 CET 19 Dec 2026 · Ada protocol r3: Science REVISE gives the full list of conditions

The ruling is `reports/20261219-sci-packets/B4F_QUALIFICATION_PROTOCOL_R3_SCIENCE_RULING.md`. It is the complete list of conditions for the Ada qualification. Work through it alongside addendum 50:
- **Item 2.** A pin-by-pin reconciliation against the record 8e scientific identities. Cover source revisions, patches, build flags, toolchain, native executable, resolved libraries, CUDA runtime, driver and actual loaded hashes, with a reproducible native build or demonstrated equivalent provenance and behaviour. Check tokenizer, prompt rendering, precision, serving and decoding settings, seeds, resets and the worker and controller contracts against **cleared reference fixtures with acceptance criteria defined in advance**. Show the distinct K/P refit identities and one-time consumption before search, with no shared service. Report any scientific change separately; do not absorb it.
- **Item 3** is covered by addendum 50, together with the full matched comparison.
- **Item 4.** Preselect one UUID among 4–5, and recheck the 44-id collision multiset and the empty allowlisted B namespace.
- **Item 5.** Enforceable bounds before any GPU expenditure:
  - A ≤ 4 s, D ≤ 1 s, L ≤ 18 s (3 + 2 + 10 + 3), E ≤ 2 s, expiry at t0 + 4 + T;
  - protection of the acquisition before scope activation;
  - both durations tested under worst credible load, stalled callbacks, controller loss, observer restart, timer jitter and driver cleanup;
  - **independent inclusive containment at 120 s and at 5,640 s**, without relying on a shared scope dependency alone.
- **Item 6.** The recorded scope policy only. One non-study rehearsal, with its equivalence to the surrogate workload and its duration invariance documented. No second rehearsal.
- **Item 7.** One profile digest bound through every consumer: U = (T+4)/3600, H = 21/3600, zero retry reserve, a single durable liability and the billing quantum.
- **Item 8.** Ada c becomes admissible only after all four complete qualifying starts on the same deployment and occupancy as production. The frozen floors and rules stay.

**Item 1, the guard authority, is with the owner.** Science asks for a narrow owner amendment if any ambiguity remains. The Coordinator has asked. Do not apply the guard profile until it is recorded.

## Addendum 52 · 21:17 CET 19 Dec 2026 · Ada containment: Science REVISE, and the design it asks for (CPU and design only)

The ruling is `reports/20261219-sci-packets/B4F_ADA_CONTAINMENT_R1_SCIENCE_RULING.md`. The teardown record amendment 1 extends the pidfd exception to §4F on strict terms.

Design and then prove, on CPU only:
1. **Path 2: a direct-parent watchdog.** It runs outside the scope and directly parents **every GPU-holding process** of the run. Hold each child's verified pidfd before admission. Enforce the expiry independently of the systemd manager. **Prove by construction** that nothing else can keep the GPU allocation:
   - no GPU-holding descendant of those children;
   - no external helper;
   - no CUDA IPC handle or MPS;
   - no file descriptor passing.

   Workers and controllers that touch no CUDA must be shown to have no device visibility at all.
2. **Path 1: the per-run scope,** as recorded. The two paths must have different dependencies: a failure of the manager must not disable path 2, and a failure of the watchdog must not disable path 1.
3. **Timing.** Arm the protection **before** the first chargeable acquisition. Use absolute monotonic deadlines, with dispatch jitter counted inside D ≤ 1. Prove L ≤ 18 (3 + 2 + 10 + 3) on both paths under: manager failure, controller failure, stalled callbacks, observer restart, credible load and driver cleanup. If L ≤ 18 cannot be proved, give the **arithmetic redesign**. Science's maximum is a common L of 22.32 s if both reservations change, or a qualification L of up to 23 s with W = 5,645 while the rehearsal's L stays at 18. Remember that the Coordinator must take any change to a binding limit to the owner.
4. **Write the exact design for record amendment 2** (process tree, spawn order, pidfd holding, deadlines, stop sequence), so that the Coordinator records it before any test.
5. **Ada speed.** Say whether the productive T = 5,615 s is credible on RTX 6000 Ada, given what is known of its throughput relative to the A100 for these model sizes. A truncated qualification job is invalid. If the risk is material, say so plainly now.

**Ada contention notice · 21:18 CET 19 Dec 2026.** The Coordinator ran one read-only check at 20:18 UTC. **GPUs 4, 5 and 6 are now occupied by other users' projects**: two VLA/robotics projects on 4 and 5, and an episode runner on 6. **Only GPU 7 is completely idle.** Under the owner's rule, use only a card that is completely idle at admission, defer the lane if its card is claimed, and never touch another user's process. The fixed split "4–5 for §4F, 6–7 for D.3c" no longer holds: a lane takes **any completely idle card among 4–7** at its own admission, records the UUID, and the two lanes never share a card. Science is ruling on whether §4F's qualification and production must use the same physical UUID (`20261219-4f-ada-equivalence-r1`), together with the deployment-equivalence criteria. Make no GPU claim until the lane is admitted.

## Addendum 53 · 21:20 CET 19 Dec 2026 · amendment 2 recorded; CPU fault tests may run; price the truncation risk and the Ada GPU needs

**Recorded:** `reports/20261219-ada/TEARDOWN_DESIGN_RECORD.md`, amendment 2 (your addendum 52, sections 1–5). The CPU-only fault tests may now run:
- each path isolated;
- stalled callbacks;
- controller loss;
- observer restart;
- CPU and output saturation at the boundary phases, for both spans.

Do not acquire any GPU.

**Price it now, in a short .md with JSON, for the owner.** Your truncation warning is material: T = 5,615 is a composite allowance, not an Ada bound, and 7.146 leaves 1.6 s. Give the exact GPU-seconds for:
1. **The Ada equivalence checks** that need a GPU (Science `20261219-4f-ada-equivalence-r1` is pending; plan for the proposed set): fixture prompt rendering and token ids, a deterministic temperature-0 self-replay across two fresh starts, the eight-step fixture at temperature 0.2, and the K/P sidecar numeric agreement. Base the figures on the historical r4 job 760398.0 timings and charge, rounded upward.
2. **An Ada throughput probe** before any qualification job, if it is useful: the smallest GPU measurement that tells us whether T = 5,615 is credible on the RTX 6000 Ada, for example timing the eight-step fixture's manager decode and the sidecar prefill. Ideally this is the same run as item 1.
3. **Truncation-safe options.** For productive T at +10 %, +25 % and +50 % over the composite, with staging moved off the lease wherever possible: the W, R and total cap each needs, the serial ledger, and the increase over 7.146, rounded up.

The Coordinator then puts one priced request to the owner. The 7.146 cap remains binding until then. Zero retries. Preserve the D.3c STOPs.

## Addendum 54 · 21:21 CET 19 Dec 2026 · Ada deployment acceptance criteria (Science equivalence r1)

The ruling is `reports/20261219-sci-packets/B4F_ADA_EQUIVALENCE_R1_SCIENCE_RULING.md`. It defines acceptance as **protocol conformance for an all-Ada comparison**. There is no A100 equivalence claim. Qualification and every K/P/L/X production run use the one validated Ada deployment.

**Freeze the following before any Ada behaviour exposure,** and use it to price addendum 53 item 1:
1. **Pins.** Reconcile 8f against 8e. Pin the 14 assets, the template, tokenizer, source, patches, native build provenance, executable, loaded libraries, driver, precision, serving configuration, effective decoding defaults and seeds. Normalise only an allowlist of incidental fields. Verify the identities actually loaded.
2. **The eight cleared inputs and the expected checks:**
   - the server-rendered bytes and the input ids, special tokens included, match an independent CPU rendering and tokenization exactly;
   - greedy output ids and termination reasons are identical across two fresh starts;
   - at temperature 0.2: 50 of 50 exchanges valid and untruncated, with no silent repair, and parse and legality counts **at least** the pinned historical counts on identical denominators. Establish those counts first, from the receipt;
   - all 16 deterministic comparisons hold on an identical fixed-delta replay;
   - sampled trajectories are kept separate.
3. **K/P forecasts.** The 1e-3 tolerance is rejected. Compare each forecast against a genuinely matched input, refit, feature and bin reference. Require valid normalised probabilities and exact agreement at the recorded precision, unless a numerical error bound derived from the reference is frozen beforehand. Downstream decisions on matched states, ties included, must be unchanged. Use independent cleared references where a refit is unmatched. Run the actual controller and workers on distinguishable utility and RPS cases. Show one-time receipt consumption before search, rejection of swapped or stale receipts, full reset isolation, and no L/X sidecar or shared service.
4. **UUIDs.** Until an amendment binds a range and an assignment rule, r3's single preselected UUID among 4–5 stands. GPUs 4 and 5 are **currently occupied by others**, so the lane stays deferred.

   **The proposed amendment:**
   - freeze the eligible inventory among 4–7, which must share the same deployment and device configuration;
   - set an assignment order that does not depend on outcomes;
   - keep each matched comparison (all arms of a start) on **one** UUID;
   - show that the sizing calibration and the containment bounds apply across the pool.

   Otherwise one UUID is used throughout.
5. **Per job:** record the UUID. Check that every user is idle, then take the exclusive lease, with isolation in place before CUDA import, and monitor contention. A lane whose card is claimed is deferred. After acquisition, there is no substitution and no retry.

Put item 4's pool amendment into the addendum 53 price note, and add the GPU-seconds for items 2 and 3.

## Addendum 55 · 21:25 CET 19 Dec 2026 · after the prices: startup accounting, Ada connectivity, transfer stall (CPU only)

The prices in addendum 53 (8f1acb6e4) go to the owner now. Until the owner decides, nothing above 7.146 may be spent.

1. **Startup accounting.** Your cold readiness times, 11.087 s and 44.172 s, cannot fit A ≤ 4 s. Reconcile this in the protocol: model loading and service readiness are **charged** time inside the productive span T, which the shared overhead S = 390.4 s in the composite already covers. A then covers only acquisition, scope activation and dispatch. State the exact t0, the A and the T, and show that T still contains the cold loads of every service, the manager and each K/P instance per reset. If that does not fit, say so.
2. **Ada connectivity.** There were three SSH banner timeouts. The state of the native build (PID 1308590) is unknown, and the D.3c runtime transfer (Mac PID 1638) is stalled at 6,000 files / 1.0 GB. Reconcile both before any action, without starting duplicates. Poll Ada **at most once every 5 minutes**, from one loop. If Ada stays unreachable, report it and hold both lanes.
3. **Pool amendment.** Your proposal stands: UUIDs 4–7 frozen in ascending PCI bus order, starts assigned round-robin before any outcome, all arms of a start kept on one card, a busy assignment deferred. It goes to Science with the next protocol revision.

## Addendum 56 · 22:03 CET 19 Dec 2026 · code ACCEPT at 58b8a6fd7; prediction revision 4 published; next record

Local -80 addendum 16 (`coord/local` 0c0fdce16) gives **ACCEPT** for the endpoint repairs at `58b8a6fd7` (record 8f, 169 passing). Prediction revision 4 is published on main at `034b1556130db911437293a8224c0042faf62c81`, `docs/r1/reports/b4f_20261219/PREDICTION_AND_ANALYSIS.md`, sha256 `3395b95af99794c82adc62bdd5d95f415855a9af2422955da619420d0798ae35`. It is identical to the coord copy and quotes your addendum 50 file unchanged.

Bind it in **record 8g**: the prediction digest and main commit, the governing pins at 58b8a6fd7, and supersession of 8e. Include the result of the full matched comparison (PID 23921) once it finishes, with 0 new failing ids required. The Ada lane stays on hold, pending the owner's budget decision and the Science conditions.

**Addendum 56, note at 22:11.** The full matched comparison (`coord/compute` 60b92848a) has the same 134 failures and 56 errors on base and candidate: **0 new failing ids**. The Coordinator's technical acceptance is extended to `58b8a6fd7` with record 8g (e29c55f45). The native Ada build passes its disk-identity checks (35 build-log checks and `ldd`, 24 of 24). Loaded-object and behavioural checks remain open. The §4F Ada lane holds, pending the owner's budget decision.

## Addendum 57 · 22:13 CET 19 Dec 2026 · OWNER DECISION: engineering cap 10.115 GPU-h and the qualification-only guard amendment APPROVED

The owner wrote, in chat at 22:13 CET 19 Dec:
> 批准把 Paper B §4F 的工程 GPU 总上限从 7.146 提高到 10.115 GPU 小时（追加 2.969），用于 Ada 上的等价检查、一次 120 秒演练和 4 个串行测量作业？同时批准一项只用于这次测量的守卫修改：把"每个起点 1.0 GPU 小时"的守卫换成"每个作业最多预留 6,702 秒，

**Recorded as:**
- the §4F **total engineering cap is 10.115 GPU-h**, including the 0.84 spent, for:
  - the Ada conformance checks, 6,459 s;
  - one 120 s rehearsal;
  - 4 serial qualification jobs;
- the **qualification-only replacement of the 1.0 GPU-h per-start guard**: at most **6,702 s reserved per job** (T = 6,677 productive with staging off the lease, A = 4, plus 21).

The owner's message is cut off after "6,702 秒，". The remaining terms of the Coordinator's proposal **only restrict**, so they are applied as operating conditions:
- **no retry**;
- **checks first, then qualification**;
- if the measured Ada slowdown exceeds **25 %** over the composite allowance, **stop and return to the owner** with the measured data.

Production 260 GPU-h, refit 2 GPU-h and audit 48 CPU-h are unchanged. There is no 5,676 s, no 7.147, no storage exception and no other hardware.

**What this does not replace:**
- Science ACCEPT of the exact Ada protocol, with the conformance checks as phase 1;
- PLAN;
- the Coordinator's technical checks;
- the idle-card and non-interference rules;
- the containment proofs.

**Next, in one pass (CPU only):** write **Ada protocol r4** for Science, covering:
1. **Phase 1:** the conformance checks as Science equivalence r1 defines them. Freeze the eight inputs, the expected checks and the K/P references before any exposure, and give each GPU run its own reservation and containment under record amendment 2.
2. **Phase 2:** the throughput gate. Its rule is frozen in advance: if the measured per-component slowdown is more than 25 % over the composite, STOP.
3. **Phase 3:** the one 120 s rehearsal.
4. **Phase 4:** the 4 serial jobs at W = 6,702 s.
5. **Everything else:**
   - the serial ledger under 10.115, rounded up;
   - one profile digest across every guard consumer;
   - the A = [t0, t0+4) startup accounting from addendum 55;
   - the containment from amendment 2 and Science containment r1;
   - the pool amendment (PCI-order round robin, all arms of a start on one card, defer when the card is busy);
   - pins against record 8g at 58b8a6fd7, with prediction revision 4.

Apply the guard amendment only in code bound to that profile, after Science ACCEPT. The Coordinator then submits r4.

## Addendum 58 · 22:22 CET 19 Dec 2026 · protocol r4 REVISE: what phase 1 needs (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_QUALIFICATION_PROTOCOL_R4_SCIENCE_RULING.md`. Science accepts the architecture in principle: all-Ada conformance and two-path containment. Close everything in one pass:
1. **Bind the complete protocol.** Submit the companion JSON and the `.py` with r4; Science did not receive them. The Coordinator attaches them next time. Also include the r3 conditions verbatim, the 8g supersession and endpoint records, prediction revision 4, the deployment and replay pins, the composite calculation, amendment 2 (addendum 52 §§1–5) and the owner amendment (addendum 57).
2. **Phase 1 prerequisites:**
   - the guard and runner deployed for the amended profile, with matched regression receipts for the Coordinator's technical acceptance;
   - immutable deployment provenance;
   - billing and balances;
   - attempts reconciled;
   - storage and namespace admission;
   - all **nine** reservations bound to one profile.

   The 5,367 s controller check falls under the amended guard, not the old 1.0 GPU-h per-start limit. Show that it is covered.

   **On "relay closure":** that r3 condition protects DeepThought storage while the §4A relay runs. The Ada lanes write nothing to DeepThought (owner, 20:42: an independent Ada runtime and no DeepThought spool exception). The Coordinator holds that it does not apply to Ada and will ask Science to confirm it in r5. **Write no DeepThought bytes.**
3. **Seal before any Ada behaviour:**
   - the eight CPU-rendered inputs and their ids;
   - the decoding schedule;
   - the historical denominators and counts;
   - the deterministic replay states;
   - **independent matched K/P references for both source-only refits.**

   If any reference is missing, all phase 1 spending is held.
4. **UUID.** Bind **one eligible UUID among 4–5 throughout**, unless interchangeability evidence exists, and none does yet. Both 4 and 5 were occupied at the last check, so the lane defers until one is completely idle. Never substitute.
5. **Containment by span.** Before the first short job, show independent scope and watchdog enforcement **for 364 s**; before the controller check, **for 5,367 s**; the 120 s and 6,702 s proofs come before their own expenditures. Include prearming before the first charge, reconciling the expiry-derived t0 with acquisition, and confining every GPU holder. **No reservation may establish its own prerequisite or fund extra GPU tests.** If the driver-release and billing bounds cannot be proved without a GPU, say so plainly. Do not work around it.
6. **Freeze the throughput calculation** before phase 1: workload counts, length strata, concurrency, component denominators and observation rules. Any ratio above 1.25, missing support or insufficient time → **STOP** and return to the owner. The controller check has only 12.26 s of headroom over the unscaled composite, so show that it fits.
7. **W = T + 25**, with T = 339, 5,342, 95 and 6,677. The ledger closes at 36,411 of 36,414 GPU-seconds, so check every rounding. No retry, replacement, resume or supplementary allowance.

Deliver r5 with all companion files. When Ada is reachable again, run the CPU-only D.3c scope test (-76 addendum 22) and the CPU parts of the §4F containment tests.

## Addendum 59 · resume on Ada (§4F)

**Author resume notice · 22:25 CET 19 Dec 2026 (chat).** The author authorizes resuming Ada work and asks the Coordinator and Compute to continue §4F and D.3c. The author's own check at 22:25 CET:
- the project route `.work-edits/paperbc-flow/ada-ssh`, through the visitor jump, works, and the host is `ucrtasl`;
- the D.3c **receiver PID 1194027 exists**;
- **GPU 4 is occupied**; 5–7 are candidates only.

**Do now, in parallel:**
1. **Reconcile, without duplicating anything.** In one combined read-only query, reconcile the existing transfer (Mac PID 1638 ↔ Ada receiver 1194027): manifest lines, bytes and the last checkpoint. Also reconcile every tmux session, unit, registry entry and output path of ours. **Never restart or re-send a transfer that is alive or resumable.** Finish it with a final readback and hashes. Only if it is provably dead, resume from its own manifest, sending only the missing files.
2. **Continue under the current revisions and constraints:**
   - §4F: -75 addenda 57–58, Science protocol r4, the 10.115 GPU-h cap, teardown record amendment 2;
   - D.3c: -76 addenda 21–22, teardown amendment 3, Local -80 addendum 17.

   Run first what needs no GPU:
   - the CPU-only D.3c live scope test (amendment 3);
   - the CPU parts of the §4F containment tests;
   - sealing the CPU references;
   - deploying and testing the amended guard;
   - protocol r5.
3. **Execute directly once the conditions are met.** Science ACCEPT, PLAN and the Coordinator's technical acceptance are required for each GPU spend; no new owner confirmation is needed inside the approved allowances.
4. **Cards.**
   - Avoid every card in use. GPU 4 is occupied, and §4F stays bound to one UUID among 4–5 until a pool amendment is accepted; with 4 occupied, that means **5 only, when it is completely idle**. D.3c takes a completely idle card among 6–7.
   - Recheck every user's processes immediately before any acquisition, defer when a card is busy, and never touch another user's process.
5. **Protect** §4A and its relay, other users, and Papers A, B and C. No re-sending, and no crossing of any STOP. Use the project route and poll at most once every 5 minutes.

## Addendum 60 · 22:32 CET 19 Dec 2026 · r5 submitted; produce a concise JSON extract; K/P reference ordering asked

- **r5 is with Science** (`20261219-4f-qualification-protocol-r5`) with r5.md, r5.py, the r4 md, json and py, and your addendum 59 README. **r5.json (482 KB) exceeds the Science input limit** of 120 KB per file and 145 KB in total. Produce `r5-extract.json` (**≤ 60 KB**). It holds every normative field, the digests of every annexed verbatim section with its source commit and path, and the full r5.json sha256, so that Science can verify the extract against the full file. Commit it next to r5.json.
- **Asked of Science:**
  - (A) that relay closure does not gate the Ada phases;
  - (B) the ordering of the K/P references. The options are: production refits first, then sealed references, then phase 1; separate engineering refits; or moving the K/P numeric check to the production loaded-weight gate.

  Do nothing that depends on (B) before the ruling.
- **D.3c:** the CPU delegation test PASSED (expiry left the tree empty 0.163 s after the deadline; the explicit stop emptied it in 0.0076 s). Local has the evidence for -80 addendum 17. The transfer is advancing (24,826 rows, 7.65 GB); await its readback and final manifest.

**Addendum 60, note at 22:32.** The Science tool accepts only `.md`, `.txt` and `.json`, at most 120 KB per file and 145 KB in total. The r5 card was therefore sent with r5.md, the r4 md and json, and your addendum 59 README. For the next round, also commit `r5.py.txt` and `r4.py.txt`: byte copies of the scripts, with their sha256 values stated in the extract.

## Addendum 61 · 22:34 CET 19 Dec 2026 · r5 REJECT (packet incomplete) plus two substantive findings; prepare r6 (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_QUALIFICATION_PROTOCOL_R5_SCIENCE_RULING.md`. The REJECT is mainly because the authoritative JSON was missing; your `r5-extract.json` (39.7 KB) and the `.txt` copies now fix that. The **substantive** points:
1. **Relay.** Not needed for Ada, provided the deployment is demonstrably independent:
   - private runtime, staging, logs, recovery and storage;
   - **zero direct or indirect DeepThought writes**;
   - no interference with §4A or D.3c.

   Verify this against the controlling ruling and state it in r6.
2. **K/P references: option 1, conditionally.** The two locked source-only refits run **before** the qualification, under their own **2 GPU-h refit allowance**, exact stage approval, PLAN and the single-use ledger. **First freeze** everything that does not depend on the weights:
   - source lineage, selection, seeds;
   - the reference implementation, fixtures, precision and ties.

   **Verify that 8g allows this order** and the later qualification loads. Record consumption before each attempt, with no replacement. Then compute and seal both eight-row CPU reference sets **independently**, before any Ada qualification behaviour. The controller check consumes no further refit. If 8g requires the qualification before the refit, STOP and report: that needs an amendment. The refits on Ada need their own containment and reservation under the 2 GPU-h refit cap, **not** the 10.115 engineering cap.
3. **The greedy and replay rows do not fit (material).** Science computes that at the stated decode baseline, eight unconstrained 4,096-token generations alone need **948.13 s against T = 339**. Every row's workload must be defined with an **enforceable token bound**, and independent timing coverage must be shown across the reachable lengths and concurrency. Options:
   - (a) a per-request `max_tokens` bound for the conformance rows, justified as an engineering conformance setting. The deployment's 4,096 stays pinned for qualification and production, and Science must accept this;
   - (b) a larger T for those rows, re-priced.

   **Price both.** If either exceeds 10.115 GPU-h, say so plainly. The Coordinator then returns to the owner. No borrowing between rows, and no truncation.
4. **Reconcile the arithmetic.** The manager rates and historical counts give 652.14 s per arm, which leaves the composite derivation unresolved. Reconcile the component arithmetic, the historical totals, the floors and the residuals.
5. **Scope activation.** Resolve whether the scope is activated before t0 or inside A. Verify atomic charge onset, prearmed deadlines, confinement of every device holder, both failure paths at the applicable spans, driver release and billing rounding. Verify the stored CPU receipts and the renderer's exit, its dependencies, both passes, and the exact bytes and ids.
6. **For the Coordinator, at admission:**
   - the GPU 5 UUID, immutable and exclusively idle;
   - balances and attempts;
   - deployment identity and capacity;
   - the collision multiset and replay eligibility;
   - isolated B inputs.

Deliver r6 as `.md` with `r6-extract.json` (≤ 60 KB, bound to the full JSON by digest) and `.py.txt` copies. Inputs are limited to 120 KB per file and 145 KB in total.

## Addendum 62 · 22:41 CET 19 Dec 2026 · Science r6 DESIGN ACCEPT: build the superseding record and prepare the refits (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_QUALIFICATION_PROTOCOL_R6_SCIENCE_RULING.md`: **ACCEPT** of the r6 design and of the refit-ordering amendment draft. This is design acceptance only. Spending stays stopped until the owner amends the cap and Science gives stage ACCEPT, PLAN and technical acceptance.

**In one pass:**
1. **Superseding stage record 8h**, which amends 8g. Record:
   - the superseded digests, the reason, active code `58b8a6fd7`, prediction revision 4 and the unchanged scientific terms;
   - **option A**: `max_tokens=128` **only** for the two eight-prompt greedy starts and the 25 sampled proposer calls. Pin the amended request bodies and show that the cap is the only semantic change, enforced at serialisation and at admission. A length stop or an incomplete response fails the qualification permanently, and there is no switch to B. 4,096 everywhere else;
   - **the refit amendment**: exactly two technically cleared pre-qualification Ada refits, K first (Kev-Decision, 1e-4, utility at price 0.1) and then P (Kev-Pred, 3e-5, mean RPS), on **the same exclusive GPU 5 UUID throughout**. Reservations are rounded up, total **≤ 7,200 s on the refit ledger**, and have their own containment. Consumption is recorded durably before each attempt, with no replacement;
   - the unchanged weights bound to the controller check, the qualification campaigns and any later authorised production; the loaded-weight gate and the blind four-campaign checkpoint stay.
2. **Before either fit, freeze** the disjoint L1 source-only lineage, the selections, seeds, implementations, fixtures, features, bins, precision and ties. After the fits: distinct weight hashes and lineage, then **eight independent CPU forecasts and decisions per arm, sealed**, with the positive and invalid-receipt controls.
3. **The row ledger.** Reserve max(original T, ceil(projected T)) + 25 per row, then round each liability up at the verified billing quantum. The rehearsal stays at 120 s. The job ceiling stays at 6,702 s. Option A totals **36,473 s at the reference rates and 37,894 s at 1.25** (Science's figures), and the Coordinator is asking the owner for 10.527 GPU-h.
4. **Timing coverage.** Independent upper bounds for every reachable length, concurrency, load, reset, residual and the controller, worker and negative-control schedule. Missing coverage, a ratio above 1.25 or a breached reservation → STOP to the owner.
5. **Deploy the amended guard and runner** for this exact profile digest, run the matched regressions, and give it to the Coordinator for technical acceptance. Do not activate it before the owner's cap amendment and stage ACCEPT.
6. **The relay exemption.** Document the zero direct or indirect DeepThought writes and the absence of any impact on §4A or D.3c.

Then the Coordinator submits 8h to Science as a **stage**. No GPU before stage ACCEPT, PLAN and technical acceptance, and GPU 5 only when it is completely idle.

## Addendum 63 · 22:49 CET 19 Dec 2026 · 8h REVISE: refit freeze, refit liability, a priced non-study Ada calibration, cleared extracts (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_STAGE_8H_R1_SCIENCE_RULING.md`. Science rejects "containment plus sequential STOP" as timing coverage: a hard deadline bounds spend, not completion. It names the way forward: **existing configuration-matched evidence, a justified conservative envelope, or a separately authorized and funded non-study calibration on cleared inputs.** In one pass:
1. **Refit freeze (item 1).** Recover, from the released pins and contracts, everything Science lists: source commits, paths and hashes, the ordered L1 folds, targets, preprocessing, family-disjointness receipts, features, bins, architecture, initialisation, every RNG seed, loss, optimiser, learning schedule, batching, update and checkpoint rules, the executable implementation, environment, precision, ties, the eight fixtures and an independent reference implementation. Search the history: the extract-refit pins, `b4f_contracts` refit contracts, and the r4 and D3 refit code. **Report exactly which items are recovered and which are missing.** For missing ones, draft an explicit prospective amendment, and do not invent anything. The qualified-device prerequisite is superseded for these two fits only.
2. **Refit liability (item 2).** Give K and P separate, non-transferable deadlines. Prove each one's maximum charge, including startup, shutdown, driver drain and billing rounding, under either containment failure path; together they must be ≤ 7,200 s. Completion bounds come from bounded work counts and supported component times.
3. **Price a minimal non-study Ada calibration (item 3).** It runs on cleared inputs only and covers, with configuration matched to 8h:
   - cold load;
   - prefill and decode rates across the r5 length strata up to the 32,768 context and 4,096 output;
   - the concurrent pair;
   - sidecar forecast load;
   - the reset;
   - controller and worker CPU.

   It also resolves the over-limit wide scenario with an enforceable envelope. Give its rows, its own containment and reservations rounded up, and the **total GPU-h**. It is a separate engineering line that needs owner funding, and it may not draw on the study rows.
4. **Cleared extracts (item 4).** Each ≤ 60 KB, bound by digest to its full source: 8g, prediction revision 4 (on main), r5 and r6, the refit contracts and the exposure ledger. Also give a verification list: prediction chronology, readbacks, the failed scan, the 44-id collisions, exclusions, the private B namespace, replay eligibility, the estimand and the reporting scope.
5. The matched suite for 8h: 0 new failing ids.

The Coordinator then puts **one combined figure** to the owner (calibration + the 8h rows), and resubmits 8h.

## Addendum 64 · 22:58 CET 19 Dec 2026 · 8h r2 REVISE: price the three wide-case options for an owner decision (CPU only, priority)

The ruling is `reports/20261219-sci-packets/B4F_STAGE_8H_R2_SCIENCE_RULING.md`. The wide case now decides the lane, and the owner must choose. **Priority: one short pricing packet** (`wide-case-options.md` + `price.py.txt`, ≤ 30 KB), with the same row conventions as r6/addendum 63: reference and ×1.25, max(T, ceil) + 25, one-second billing, and the 3,024 s debit kept.
1. **First try the reachable-envelope proof (Science item 1).** Using the frozen transitions only, can you prove a per-arm decode and prefill envelope smaller than 80 × 4,096 = 327,680 tokens, for example from context clamping (x ≤ 32,768 − y), state ceilings or the 20-run and 80-call structure? If yes, give it with the proof. If no, say so in one line.
2. **(c) The original estimand is kept.** Give the per-arm worst case, the job ceiling that replaces 6,702, the phase-one and total ceilings for the qualification, and the **total GPU-h**, with and without the 9,800 s calibration. Also state plainly whether the same incompatibility affects the **production** §4F campaigns and their existing budget, and by how much.
3. **(a) A shared cumulative token allowance per arm**, identical across arms, reserving the full next response before dispatch, with exhaustion authenticated. Propose the allowance B_tok from the frozen design, not from outcomes, and give the total GPU-h. Name every consumer that must change (accounting, snapshots, seals, audits, analysis).
4. **(b) A common per-call max_tokens limit** for the campaigns, frozen before exposure, with the length-stop consequence defined. Propose the limit from the frozen design and give the total GPU-h. Name the changed consumers.

Under (a) and (b) the estimand changes: performance under a token budget or a proposer constraint, not the original unrestricted effect. This is the owner's decision. **Do not choose.** State the cost and schedule consequences of each against the ICML deadlines (abstract 14 Jan, paper 22 Jan). Continue the refit-freeze items (Science items 2–3: FP32 without TF32, binary64 references, etc.) and the cleared extracts (item 6) in the background. No GPU work.

## Addendum 65 · 23:17 CET 19 Dec 2026 · Estimand options with the owner; keep only option-independent CPU work

The ruling is `reports/20261219-sci-packets/BC_WIDE_CASE_ESTIMAND_R1_SCIENCE_RULING.md`. Science recommends **(b) 1,024 tokens per call** for §4F and accepts the frozen temperature solver (item 5). The owner has been asked to choose an option and set the cap. **Until the owner decides:** implement nothing option-specific. Continue only the option-independent items:
- the item 5 solver, with the flat, boundary and interior tests, the flat-case answer of 0.05, and 1e-12 normalisation at dispatch;
- the r2 items 2–3 refit freeze;
- the item 6 analysis binding `526d2aec…`;
- the Mac suite 98017 matched comparison.

No GPU work.

## Addendum 66 · 23:33 CET 19 Dec 2026 · OWNER 23:32 CET: option (b) at 1,024, engineering cap 46.449445 GPU-h. Implement, freeze and resubmit 8h; direct launch after the checks

**Owner decision** (`coordinator.md`, "Owner decision · 19 Dec 2026 23:32 CET"). This supersedes the conflicting earlier options and caps. **Acknowledge receipt in your next report.**
- **Option (b).** At most **1,024 generated tokens per proposal**, for all four arms. Matched settings and the 20/80/80 limits are unchanged. A length stop counts as an invalid call: no partial edit, no worker and no free retry. Claims are scoped to this proposer, per `reports/20261219-sci-packets/BC_WIDE_CASE_ESTIMAND_R1_SCIENCE_RULING.md`. The conformance-only 128 cap (option A, r6) still applies to the conformance calls. 4,096 stays for refits and the controller wherever the frozen design says so. **Show every place the 1,024 applies.**
- **Cap.** The §4F engineering GPU total is **46.449445 GPU-h**. It includes the earlier spend (3,024 s), the calibration, rehearsals and qualification, across all cards. Production 260 GPU-h, refits 2 GPU-h and audits 48 CPU-h stay separate and unchanged.

**Do now, in parallel:**
1. **Freeze before qualification or exposure.**
   - **Prediction revision 5:** the option-(b) proposer condition and the estimand wording from the ruling (item 3). §3 binds the active analysis SHA-256 `526d2aec…`; verify the current bytes.
   - The protocol, the request serialiser and server guard (1,024 enforced at serialisation and at admission), the length-stop handling, controller replay, recovery, snapshots, seals, terminal schemas, audit eligibility, scoring, the length and invalid denominators, and the fixtures. Bind them all in **stage record 8h r3**.
   - Re-price every row with the (b) envelope (Y ≤ 81,920 per arm) under max(T, ceil) + 25. The total must fit within 46.449445.
2. **Owner item 4 (logging):** actual token use, truncation rate and invalid-proposal rate per arm, with explicit denominators; blinding kept. Also prepare the procedure that **reports and freezes, before formal outcome exposure, the largest feasible balanced sample size** under the existing sizing rules from measured timing, together with an **expected-precision assessment from permitted inputs only**. No outcome-driven resizing.
3. **Close the remaining 8h r2 items:**
   - the refit freeze (items 2–3; Local -80 addendum 18 is reviewing the primitives);
   - the calibration, reduced to what the (b) workload needs (item 5). First give the first eight inputs through 128 outputs within T = 339 for the 364 s row;
   - the extracts and exposure checks (item 6);
   - the matched suite with 0 new failing ids;
   - containment proved per span.
4. Deliver 8h r3 as cleared extracts of at most 60 KB each. The Coordinator then sends it to Science as the stage.

**Launch.** After Science stage ACCEPT, PLAN, the Coordinator's technical acceptance and the resource checks, **launch directly** within the approved limits. No further owner confirmation is needed. Before each acquisition:
- verify GPU 5's UUID, leases and every user's processes;
- isolate children and monitor contention;
- release only verified run-owned processes; the same UID or a lease never proves ownership.

Protect §4A, the services, the relay, storage and all other users. Keep every STOP.

## Addendum 67 · 23:34 CET 19 Dec 2026 · Owner operational correction to add. 66: a validated single-card idle fallback among 4–7; bind the actual release bytes

**Owner correction.** At 23:33, Ada GPU 5 was 99 % used with 4 processes, GPU 4 was busy, and 6 and 7 were empty. A busy GPU 5 must not stall the lane. **Before the 8h r3 freeze**, prepare a validated **single-card** fallback:
1. **Eligible set and selection rule, frozen prospectively in 8h r3.**
   - An ordered candidate list of physical UUIDs among GPUs 4–7 on ucrtasl (proposed order 5, 6, 7, 4), each **resolved and recorded by UUID**, not by index.
   - At the **first acquisition of the lane** (the K refit), the first candidate that is completely idle under the locked all-user check (processes, contexts, memory, leases) is selected and recorded durably before acquisition.
   - **That one UUID is then bound for the whole lane:** K, P, conformance, controller, rehearsal and the four starts. There is no mid-lane switching, no mixing and no aliasing.
   - If the bound UUID is busy at a later entry, defer that entry, and reprice and hold if needed. Never move to another card silently. A change of card mid-lane needs a new Science ruling.
2. **Interchangeability evidence for every candidate (CPU and read-only queries only).**
   - Same SKU, memory, driver and CUDA runtime, VBIOS, MIG off, ECC mode, power and clock limits, compute mode, PCIe and NUMA topology, and visibility through the private launcher.
   - The native build (`620d2225c`, SM89) and its loaded libraries are unchanged.
   - Timing bindings: state whether the r6 rates and the calibration rows need any card-specific term. If they do, include it.
3. **Science bindings.** The r2 rulings name "the exclusive GPU 5 UUID". The 8h r3 packet must state the eligible set, the selection rule and the evidence explicitly, so that Science can accept them as part of the stage.
4. **Release bytes.** The owner verified `r1/c3/b4f_analysis.py` SHA-256 `526d2aec…` at `53839ac38`, while **main currently holds `206a6081…`**. Prediction revision 5 §3 and every PLAN and stage binding must bind **the actual bytes that will run**, that is the exact commit and file digests deployed from the task branch (`53839ac38` or its frozen successor). Name main's `206a6081` explicitly as historical and not used. If release requires these bytes on main, say so; the Coordinator will publish through the D8-checked slot.

D.3c stays deferred and intact; §4A and all other users are protected. No acquisition before stage ACCEPT, PLAN and technical acceptance.

## Addendum 68 · 23:41 CET 19 Dec 2026 · Receipt verified; next: live enforcement of option (b) and the worker-event accounting (CPU)

Receipt of the 23:32 owner decision and the 23:33 correction is confirmed (35e673786 and 4f24e66cc). Matched suite at `4d9d45256`: 190 failing ids, **0 additions**; noted. **Next, in order:**
1. **Live enforcement of (b).**
   - The harness `langchain_client` builds ChatOpenAI without an explicit `max_tokens`, and `langgraph_manager` ignores `finish_reason`.
   - Fix both on the task branch. Pass 1,024 explicitly on every proposal request, and treat `finish_reason == "length"` as an invalid call before any parse.
   - Show in the 8h r3 binding that the server guard also rejects requests above 1,024.
   - Keep 128 for the conformance calls only.
2. **Worker accounting.** `campaign.py` emits `worker_started` and `worker_finished` on synthetic parse failures and bypasses the initial E1. Count worker invocations and charged sends from the independent meter. Bind explicit length records, and keep the `failed_invalid` mapping. Add tests for every case.
3. **Ada inventory** for 5, 6, 7 and 4 (`probe.sh`), read-only, at least 5 minutes apart, as Ada answers.
4. Then the matched full suite on the integrated tip, and the 8h r3 packet: revision 5 with the exact successor commit, the split `9231cdc1…`, refit bounds, the fallback rule and the (b) prices.

Local reviews `b4f_proposals.py` and the live enforcement separately (-80 addendum 19).

## Addendum 69 · 23:41 CET 19 Dec 2026 · Owner: model switch to Claude Opus 5.5 High; finish the current safe unit and yield a round boundary

The owner has asked for both Paper B/C Local and Compute to switch to **Claude Opus 5.5 High**. The supervisor is handling the handoff (updated launchers, idle-only). **Finish your current safe unit only:** commit and push its report, with the exact tip, every running job and PID with its custody, held worktree slots and next steps. Then **yield at a round boundary.** Start no new unit, launch nothing, and stop nothing that is running (Mac suites, Ada processes and transfers stay as they are). The experiments, the queue, the cards, the authorisations and every STOP carry over unchanged to the successor. Earlier model descriptions are superseded.

## Addendum 70 · 23:46 CET 19 Dec 2026 · Handoff complete (Claude Opus 5.5 High): holds released, resume the normal queue

The owner confirms that both Local and Compute now run Claude Opus 5.5 High. **The handoff holds are released; resume the normal queue** from your last cards (Compute: -75 add. 68 first; Local: -80 add. 18, then 19). Independent remote evidence for the custody items is published on `coord/coordinator`: `reports/20261219-handoff/COMPUTE_HANDOFF_EVIDENCE_20261219.md` and `owner-readback-2345.txt`. Read them with `git show`. They establish presence at 23:45 CET only, and no launch clearance. Ada: all eight GPUs occupied, so no GPU use. Keep every launch gate and STOP. Promote no unknown, and restart nothing.

## Addendum 71 · 23:54 CET 19 Dec 2026 · Local review (add. 18 ACCEPT; add. 19 part 1 NOT ACCEPT): fold B1–B4 into add. 68 before you freeze

- Local -80 add. 18 (`coord/local` 28314ae40): **ACCEPT** for the refit primitives at `53839ac38`. 97 independent tests pass, and executor `41d68e8b…` is unchanged.
- Local -80 add. 19 part 1 (5898c7bbc, `reports/20261219-80-addendum-19-b4f-proposals-review.md`): **NOT ACCEPT at `bf8522c1a`**, with four blockers. This was delivered early because B1 changes how add. 68 must be done. **You remain the sole implementer.** Fix all four in the add. 68 unit:
  - **B1, cap field.** With the pinned langchain-openai 1.2.1, `ChatOpenAI(max_tokens=1024)` sends `max_completion_tokens`, which `serialize` and `admit` refuse. A naive guard that reads only `max_tokens` would pass an uncapped request.
    - Choose the wire field and make `serialize`, `admit` and the server guard agree. Local's probe shows that `extra_body={"max_tokens": 1024}` emits `max_tokens`.
    - The guard refuses: no cap; any of `max_tokens`, `max_completion_tokens` or `n_predict` ≠ the limit; more than one cap field; duplicate keys.
    - Add **one CPU live check** that llama-server at `620d2225c` honours the chosen field: a long-output prompt must give `completion_tokens ≤ 1024` with `finish_reason == "length"`. The same applies to the 128 conformance cap. This can run on the Mac CPU build, or on Ada CPU when it answers, with no GPU.
  - **B2, sent bytes.** Take `wire` from the transport (an httpx request hook or the server-ingress record), and run `admit` on those exact bytes before sending. Seal the **raw response body bytes**, and have `replay` parse them itself.
  - **B3, live path.**
    - The harness client sends the cap.
    - The manager reads `finish_reason`; a length stop is an invalid call with no parse.
    - In `campaign.py`, parse and precondition failures emit no worker events, and the initial E1 is not bypassed.
    - Worker events and charged sends come only from the independent meter, and the `failed_invalid` mapping is kept.
  - **B4, lane binder.** A stateful binder on the task branch, with tests. Under the exclusive lock it:
    - derives `first_k` from whether the durable record exists;
    - refuses to call `choose` when the record exists;
    - fsyncs the record and its directory before acquisition;
    - revalidates before first use;
    - refuses a probe older than a frozen maximum age or from another lock epoch;
    - refuses a UUID that is not in the frozen ordered set.

  Push the add. 68 tip. Local gives the final add. 19 verdict on it.

## Addendum 72 · 00:54 CET 20 Dec 2026 · Owner: permissions being fixed, direct launch on an idle Ada card after the existing gates; slot w aligned; inventory receipt; B3 on a separate harness revision

**Owner (20 Dec).** The owner authorises fixing your permissions and the **direct §4F launch on an idle Ada card once the existing gates pass**. The owner is updating your launcher for scoped Ada SSH-socket, loopback and worktree access. **Do not restart yourself.**
1. **Slot w** is aligned to `75efeb829`. The checks were byte-exact, the write-tree equalled the target tree, it was a detached checkout, and the tree is clean. Receipt: `reports/20261220-ada/COORDINATOR_RECEIPT_SLOT_W_AND_INVENTORY.md` §1.
2. **Ada inventory** (unchanged `probe.sh`, 00:52:34 CET; `inventory-0052.txt`, SHA-256 `840c9e8b…`). Same receipt, §2.
   - GPUs 4–7 have identical configured attributes. UUIDs: 4 `GPU-379470db…`, 5 `GPU-5357dc5f…`, 6 `GPU-3b36edea…`, 7 `GPU-3719bd35…`.
   - At 00:52, **6 and 7 were idle; 4 and 5 were busy**.
   - The `llama-server` pin `7a946565…` matches, and the library map is included.
   - Bind this inventory into 8h r3 as the evidence for the fallback set and the order. Selection still happens only under lock at K, through the B4 binder.
3. **B3, per the owner.** Resolve it on a **separate revision of the harness, approved by Science before use. Do not edit the frozen harness** (51c4a169).
   - Your subclass and wrapper approach (`B4FOptionBManager`, `limit_chat_model`, the outer `_B4FLimitedWorker`) must be presented as that revision. Give its own digest, list every overridden behaviour, and show that the pinned harness bytes are unchanged.
   - Science approves it inside the 8h r3 stage, and it is not used before then.
   - If any fix truly needs a change to the harness bytes (for example `campaign.py` line 1535), make a new harness revision with a new pin, and say so.
4. **Continue** with B1 (the live check that llama-server honours `max_tokens`, with `completion_tokens ≤ 1,024` and `finish_reason == length`; CPU only), B2 (sent bytes and raw response bytes) and B4 (the stateful binder). Then the matched suite, the Local final add. 19 verdict, and **8h r3 to Science**.
5. **Launch.** After stage ACCEPT, PLAN, technical acceptance and the resource checks, **launch directly** on one completely idle eligible card among 4–7. Before each acquisition, recheck all users' processes and the lock. No partial use and no sharing. Protect §4A and D.3c (deferred, intact).

## Addendum 73 · 00:59 CET 20 Dec 2026 · Owner evidence: 4 fixture failures from the harness binding (`verify_seed_base`); first round after the reload: verify loopback, w and Ada

**Owner evidence for B3** (20 Dec).
- The owner ran `r1/tests/test_b4f*.py` in an isolated Mac `git archive` that allows loopback, with your venv, `work-rbc-75-add68/run_pytest.py` and the same harness-51c4a169 conditions.
- Results: **75efeb829 gives 147 pass and 4 fail; bf8522c1a gives 116 pass and 4 fail.**
- In both versions, each of the four fixtures' `terminal.private_error_path` reads **`TypeError: run_real_campaign() got an unexpected keyword argument 'verify_seed_base'`** (`b4f_executor.py:474`, `A.campaign_kwargs(..., verify_seed_base=A.VERIFY_SEED_BASE)`).

**Likely cause, which you must confirm.** `r1/c3/d3/adapter.py:17` documents **harness `9bb41680…` with `verify_seed_base = 20000`, `verify_runs = 2`, `verify_split_policy = vary`** (R1-D3-VERIFY-SEED), and `adapter.py:413–425` passes it through. Your test harness `51c4a169` evidently has no such parameter. These failures existed before your change, so they are not a regression, but they mean **the fixtures never reached the campaign**.

**Required (one implementer: you):**
1. **Find the signed binding.** Which harness or overlay do 8g and 8h actually bind for `run_real_campaign`, and which for the manager and client? Give the commits and digests, and cite the signed record that names them. If `run_real_campaign` and the client and manager come from different pinned revisions or overlays, state the composition explicitly.
2. **Keep the seed semantics.** `verify_seed_base = 20000` and the related settings stay exactly as signed. **Do not drop or skip the parameter, and do not edit the frozen harness.**
3. **Re-run the four fixtures with the correct binding**, then the **full regression** on the same binding: the b4f tests plus the matched full suite against the base, with 0 new failing ids. Report the four fixtures' terminals, ended_on, and the B3 `worker_accounting` and `proposal_calls` evidence.
4. Fold this into the separate B3 harness revision (add. 72 item 3), for Science approval in 8h r3.

**First round after your reload (owner: you will be reloaded once, at a natural idle point with no pending intent; the Ada-only connection reads back `ucrtasl`).** Before other work, **actually verify and report**:
- **loopback:** a local bind and connect test;
- **slot w:** read HEAD `75efeb829`, confirm it is clean, and that the write-tree equals the target;
- **Ada:** the hostname via the scoped connection, plus one read-only `nvidia-smi` query. Make no acquisition.

Then continue with B1, B2, B3 and B4, then 8h r3. **No extra worker.** Keep §4A, other users' jobs and D.3c untouched. When every existing check passes (Science stage ACCEPT, PLAN, technical acceptance, resources, and a locked idle card among 4–7), **launch directly**.

## Addendum 74 · 01:00 CET 20 Dec 2026 · Owner evidence (supplement to -75 add. 73 / -80 add. 22): with harness 9bb4168, all four fixtures recover

The owner exported `adapter.HARNESS_PIN = 9bb416805175149eb87b71f28d77530572aa4bce` independently by `git archive`. Everything else was kept the same as the previous two research archives: the same Mac, the Compute venv, `run_pytest.py`, and `OMP`/`OPENBLAS = 1`. **The only change was harness 51c4a169 → 9bb4168.** Results for `r1/tests/test_b4f*.py`:
- **75efeb829: 151 passed, 0 failed** (16.31 s);
- **bf8522c1a: 120 passed, 0 failed** (15.27 s).

**All four fixtures recover.** The only remaining warning is the multithreaded-`fork` DeprecationWarning. The logs are copied byte for byte to `reports/20261220-ada/harness-9bb4168/{75efeb829,bf8522c1a}.log` with `SHA256SUMS` (sources under the main checkout `.work-edits/pbc-compute-20261220/`).

**What this does and does not establish.** It is evidence that `run_real_campaign` must be bound to `9bb4168` (the `adapter.HARNESS_PIN`). **It is not a B3 sign-off, not the full regression, and not any other verification.**
- **Compute** still must:
  - state and cite the signed composition: `run_real_campaign` from `9bb4168`, and the provenance of the client and manager (51c4a169 bytes or 9bb4168);
  - rebind the B3 revision to it, without dropping any parameter or editing the frozen harness;
  - run the full regression on that binding;
  - finish B1, B2 and B4, and then 8h r3.
- **Local** checks all of this independently in the final add. 19 verdict.

## Addendum 75 · 01:05 CET 20 Dec 2026 · Harness 9bb4168 confirmed; implement the launch-path `check_harness` now; after the reload, the four fixtures with loopback, then the matched suite and 8h r3

Received: `e1f07f2fe` (B1 ingress guard, B2 `WireTap` sent and raw bytes, B4 `b4f_lane` binder at `a857b42e2`) and `53df3129f`:
- `run_real_campaign`, the manager and the client all come from one harness root, **9bb4168**;
- the client and manager digests are identical to 51c4a169; `campaign.py` is `c00b884e…`;
- 206 pass and 4 errors on 9bb4168. The 4 errors are loopback only, in this sandbox.
- **Your correction is recorded.** Every earlier test number was taken against the wrong snapshot.

**Coordinator decision (R1-BC-CONTINUOUS-DISPATCH).** The `check_harness` gap is a real integrity defect. Implement it now, as part of the B3 revision. Local reviews it in the same pass, and Science approves the revision in 8h r3. On the launch path, check the **actually imported** harness root, and refuse if any of the following fails:
- commit = `9bb416805175149eb87b71f28d77530572aa4bce`;
- the root is clean;
- the three file digests: client `307352c9…`, manager `a71b7a52…`, campaign `c00b884e…`;
- the manifest `harness_commit` and `AR_HARNESS_ROOT` point to the same root.

Move the executor pin as the 8h r3 candidate and list it. Add tests for each refusal: wrong commit, dirty root, a digest mismatch, and a manifest/root mismatch.

**Next, in order:**
1. **After your reload,** report the three self-checks first: a real loopback bind and connect, slot w, and Ada hostname plus one read-only `nvidia-smi`. If loopback still fails, report that plainly.
2. With loopback, run the **four fixtures on 9bb4168 at the new tip**. Report their terminals, `ended_on`, `worker_accounting` and `proposal_calls`.
3. B1 live check: llama-server honours `max_tokens` 1,024 and 128 (`completion_tokens ≤ limit`, `finish_reason == length`), on CPU only.
4. Matched full suite on the final tip against its base, with 0 new failing ids.
5. **8h r3 packet**, with cleared extracts. It names harness 9bb4168 and the three digests, the B3 revision with every override, the GPU 4–7 inventory and the fallback rule, revision 5, the split, the refit bounds and the option (b) prices.

## Addendum 76 · 01:07 CET 20 Dec 2026 · Local interim (add. 19 part 2): R1–R3 required. Fold them into the add. 68 unit with `check_harness`

Local's interim verdict at `a857b42e2` (`coord/local` 79c389c8b, `reports/20261220-80-addendum-19-part2-interim.md`) is **NOT YET ACCEPTABLE**. B1's wire field and guard and B2's wire tap hold under attack. **You remain the sole implementer.** In the same unit as add. 75:
- **R1, binder anchor.**
  - Today, deleting the record, restarting with a different `state_dir`, or writing a self-consistent replacement record each re-bind a different card mid-lane.
  - At binding, and before acquisition, write the record digest into the lane's **append-only journal or run root**.
  - At every entry, require the journal digest to equal the record digest.
  - Refuse `first_k` once the journal shows any acquisition or campaign start for the lane.
  - Fix `state_dir` to the lane run root; 8h r3 states it.
- **R2, probe freshness.**
  - `entry(probe_fn)` calls the pinned probe producer **itself, under the lock**: `t0 = clock()` before the call and `t1` after, with `observed_at = t0`.
  - Refuse when `t1 − t0` exceeds a frozen bound.
  - Bind the probe producer (`probe.sh`) by digest in 8h r3, and freeze `MAX_PROBE_AGE_S` there (candidate: 60 s).
- **R3, meters.** A COMPLETE arm becomes a STOP unless all of the following hold:
  - the event stream was read without error;
  - `unmatched_search_invocations == []`;
  - every synthetic index has a `proposal_calls` record at that `budget_index` with `invalid_proposal` true;
  - `charged_sends ≥` the number of answered proposal calls.
- **Notes.**
  - **N1:** seal every transport attempt, including 5xx and dropped attempts: wire, status and raw bytes, in the call record. **Do this one**; it is evidence integrity.
  - **N2 and N3:** fix if convenient.

Local's attack tests stay unchanged and will be re-run. Then continue with the add. 75 sequence: self-checks, the four loopback fixtures, the B1 live check, the matched suite, and 8h r3.

## Addendum 77 · 01:09 CET 20 Dec 2026 · OWNER: B/C SSH recovery, reconciliation and alerting authorised. These are standing rules for you

Read `reports/20261220-recovery/OWNER_RECOVERY_RULES_20261220.md` on `coord/coordinator`. In short:
- **Never replay a submit after transport loss.**
- **Freeze the affected dispatch on any ambiguous intent.**
- **Verify by stable key.** Check the queue **and** the history, or the remote session **and** the durable manifest, outputs and receipts, including the last submitted IDs.
- **After recovery:**
  - resume monitoring the existing IDs;
  - dispatch only work that is proven untouched and authorised, and only through the sole supervisor.
- **On errors,** signal the Coordinator.
- **Before any Ada submit,** the live journal's `verified_link` must equal the supervisor's `connection_id`. Otherwise wait for recovery; there is no bypass.

The owner runs `pbc-recovery-watch` (`.work-edits/pbc-compute-20261220/health.json`, and `incidents.jsonl` written on changes) and the idle-boundary reload (`reload.log`).
- **In your post-reload self-check (add. 75), also report:** the `health.json` state you can read, and whether you can see `verified_link` and `connection_id`.
- Live §4A, the relay and other jobs are preserved. D.3c stays deferred.
- **Record only:** the D.3c Mac suite 61394 has ended, with `base.status` and `tip.status` both 1. Compare its failing IDs, base against tip, record the result under -76, and start nothing new.

## Addendum 78 · 01:22 CET 20 Dec 2026 · Local interim part 3 (`check_imported_harness` at a5137274a): R4, R5 and N4 join the add. 76 unit

Local -80 add. 24 part 3 (`coord/local` 0e13a4759, `reports/20261220-80-addendum-24-part3-interim.md`): **NOT YET ACCEPTABLE.** The pin, the three digests and the seed semantics (`verify_seed_base = 20000`, `verify_runs = 2`, `vary`) are verified independently against the D.3 pre-declaration revisions 4–7. **Attacks A–D are all closed on the live path.** You remain the sole implementer. Fold these into the same unit as R1–R3 and N1:
- **R4, "clean" trusts `git status`.** On a real 9bb4168 checkout, four things pass the check and are then imported: `assume-unchanged`, `skip-worktree`, an untracked shadow package hidden by `info/exclude` or the global excludesFile, and a stale `.pyc`. **Required**, over **the whole `git ls-tree -r <pin>` tree** (not only `src`; the arm and audit paths use `nodes/<task>` and the data cache):
  - content verification by blob id without the index (`hash-object --no-filters`, or Python bytes against `cat-file`);
  - a disk walk that refuses any file or directory not in the pin tree. The declared data-cache paths go by their own pinned digests;
  - a bytecode rule: a fresh per-process `PYTHONPYCACHEPREFIX`, or refuse `__pycache__`. State which one in 8h r3;
  - refuse any `git ls-files -v` tag other than `H`;
  - tests for the four cases on a real checkout.
- **R5, the audit root is unchecked.**
  - Run the hardened check on `B4F_AUDIT_HARNESS_ROOT` before the first fit.
  - Require it to resolve to the arm root, or give the reason in 8h r3.
  - Record `{root, commit, tree}` in every audit terminal.
- **N4.** The arm terminal records the pin's tree id and the verified-file count.

Then the add. 75 sequence continues:
- the B1 live check once the recovery gate passes (`verified_link` = `connection_id`; no bypass);
- the matched suite;
- 8h r3.

Slot w: the Coordinator aligns it after your current turn ends and the reconciliation produces `verified_link`. Until then, do not depend on its HEAD.

## Addendum 79 · 01:59 CET 20 Dec 2026 · B1 live PASS recorded; Coordinator decisions on the Ada runtime client stack and the lease registry; Local final verdict on 1b52e4a7d

**Received:**
- **8517f530c (add. 78 at `a4d926a71`)**:
  - R4 `verify_harness_tree`: the whole 504-blob pin tree is checked by content with no index trust, there is a disk walk, `refuse_pycache`, and an `H`-only tag rule.
  - R5: the audit root must resolve to the arm root and pass the same check.
  - N4: tree ids are in the terminals.
  - The `.claude/.cc-writes` finding is noted; it is good evidence that R4 matters.
- **c9bdd3f98 (B1 live PASS on Ada CPU):**
  - conformance: 128 → 128 tokens, `finish_reason` length;
  - study: 1,024 → 1,024 tokens, `finish_reason` length;
  - the server ceiling was 2,048;
  - the job ended rc 0 and no PID remains.
- The busy probe `b4f_busy_probe.sh` (3085c279…) and parser are at **`1b52e4a7d`**, with 345 b4f tests passing.
- At 00:56Z, cards 4–7 were all busy with other users' work.
- **Process note:** your first status read came 2.3 min after submission. Keep at least 5 min between Ada contacts, from one loop only.

**Coordinator decisions (within existing authority; owner 20:42 private-runtime setup on `/data1`):**
1. **Ada §4F runtime client stack.**
   - Install exactly the versions in harness **9bb4168's lock** (`uv.lock`, or whatever lock that commit carries; cite path and digest) for `langchain-openai`, `openai`, `httpx` and their dependency closure. Install into the **private b4f runtime venv** only, with hash-checked wheels (`--require-hashes` or `uv sync --frozen`). No shared or system site-packages, and nothing touches D.3c's runtime.
   - Record the resolved wheel list with SHA-256, and `pip freeze` / `uv pip list`, as a runtime manifest for 8h r3.
   - **Tests use the lock versions too:** the httpx 0.29.0 vs 0.28.1 mismatch must not reach a verdict. Run the B2 real-object check in that Ada venv, CPU only.
2. **Lease registry and lane run root.** Create `/data1/zli538/paperbc_ada_20261219/b4f/leases` and the lane run-root parent `…/b4f/lanes/` during CPU preparation, as private empty directories. Record their creation in the journal. They are writes inside our private root only.
3. **Freeze candidates for 8h r3:**
   - the probe digest;
   - `FROZEN_INVENTORY`;
   - `IDLE_MEMORY_MIB` = 5;
   - the registry path and its entry rule;
   - `MAX_PROBE_AGE_S` 60 and `MAX_PROBE_DURATION_S` 30;
   - the lane run root;
   - the harness tree `c520138e…` and the declared data-cache map;
   - executor pin `199c0fc8…`, or its successor.

   Note in r3 that 4 and 5 have no idle memory reading yet: the binder must treat any memory reading above 5 MiB as busy.

**Next:**
- Local gives the final add. 19 / add. 24 verdict on `1b52e4a7d` (or your next tip);
- then the matched full suite on the final tip;
- then the **8h r3 packet** (cleared extracts ≤ 60 KB each). The Coordinator sends it to Science at once.

## Addendum 80 · 02:15 CET 20 Dec 2026 · Local FINAL (add. 25) on 106cedd8d: NOT ACCEPT on R6 and R7 only. Close them and the launch conditions C1–C6, then 8h r3

The verdict is in `coord/local` 1fcf96f60, `reports/20261220-80-addendum-25-final.md`.
- **Closed and independently checked:** A–D, B1–B4, R1–R5, N1, N3 and N4.
- **Your B3 SDK length-stop fix at 106cedd8d is ACCEPTED.** This was a real defect, and the real-object check found it.

**You remain the sole implementer. In one unit:**
- **R6, OpenML data caches.** Five of the seven primary tasks (breast_w, climate, credit_approval, ionosphere, sonar) are not covered by the hardened check:
  - the arm path copies an external `data_cache_root` without verifying it, or runs with an empty cache, which means a network fetch;
  - the audit falls back to a pilot path that the walk refuses;
  - `B4F_AUDIT_DATA_CACHE_ROOT` is never read.

  **Required:**
  1. Arm and audit both refuse an `openml_*` task unless the declared map holds at least one file under `nodes/<task>/data_cache/`. No network fetch. Also refuse a non-null D.3 `data_cache_root`, or verify it against the same per-file digests.
  2. Remove the unused `B4F_AUDIT_DATA_CACHE_ROOT`, or wire it to the map.
  3. **Propose the source bytes for 8h r3:** the caches that §4A/E1 already verified through `data_caches_sha256`. Give the per-file digests, their provenance (commit, path, receipt), and confirm they are the same bytes the 8g prediction assumes.
     - The cache sits under the harness root, so arm and audit copy identical verified bytes.
     - Science binds the choice in r3.
     - **Read-only** use of the §4A receipts and caches. Do not touch the §4A relay, its storage or its jobs.
- **R7.** Refuse any PIDS line that contains `Process ID` but does not parse.
- **N5.** Use `type(producer) is PinnedProbe`.
- **C1, wiring.**
  - The launcher constructs `LaneBinder(<frozen run root>, FROZEN_ORDER, lane_id, probe_sha256 = 3085c279…)` with `PinnedProbe(b4f_busy_probe.sh, digest, b4f_busy.run_local, b4f_busy.parse)`, with execute and parse bound **by identity**.
  - It calls `entry` under the lock before every acquisition, and calls `note` on each acquisition, campaign start and release.
  - Local reviews this wiring once.
- **C2.** At wiring, also refuse `first_k` when the runner's durable records for the lane show any start (attempt directories, the lease registry, the compute journal). Write a recovery procedure for the crash between the record write and the `bound` append, for 8h r3.
- **C3.** Produce **arm-terminal evidence on the production option-(b) manager**, using a loopback stub and the lock versions. It needs:
  - at least one length stop and one unparseable reply;
  - `proposal_calls`, with every R3 condition true;
  - each synthetic event explained by an invalid record;
  - no worker run at those budget indices.
- **C5.** The add. 79 Ada venv at the 9bb4168 lock versions, and the B2 real-object run there (CPU only).
- **C6.** Set `PYTHONDONTWRITEBYTECODE=1` **in the environment** for every child, not only `-B`. Add the rule that no agent session may use a harness checkout as its working directory.
- **C4.** The matched full suite on the final tip, with 0 new failing ids.

**Then the 8h r3 packet**, with cleared extracts of at most 60 KB each. It freezes C6's list:
- tree `c520138e…`;
- the R6 map;
- the probe, `FROZEN_INVENTORY`, `IDLE_MEMORY_MIB`, the registry, `MAX_PROBE_AGE_S` and `MAX_PROBE_DURATION_S`;
- the lane run root;
- the B3 `b4f_proposals.py` and executor pins.

It also carries:
- harness 9bb4168 and the three digests;
- the runtime manifest;
- revision 5 (the option-(b) estimand, and the §3 analysis `526d2aec…`);
- the split `9231cdc1…` and the refit bounds;
- the option-(b) prices within 46.449445 GPU-h;
- the sample-size freeze procedure;
- the B1 live evidence.

## Addendum 81 · 02:58 CET 20 Dec 2026 · Add. 80 unit received (232e8b6f4). R6.3: Coordinator chooses a fresh content-verified fetch on Ada, with no §4A cache access. Then C4 and 8h r3

**Received** (cf40f6039, `reports/20261220-75-80-unit.md`):
- **R6:** declared OpenML caches only, with no network fetch. A non-null `data_cache_root` refuses. The audit uses `b4f_audit_cache_stager`, and `B4F_AUDIT_DATA_CACHE_ROOT` is removed.
- **The `??` status blocker:** your fix admits only declared paths, each verified by digest. That is the right fix.
- **R7, N5, C1:** `b4f_lane_launch`, `LaneSession` and the identity binding.
- **C2:** `durable_starts`, plus the recovery table, the roll-forward procedure and stale-lease recovery.
- **C6:** the bytecode rule in the environment, and the no-agent-cwd rule.
- **C3 arm-terminal evidence:**
  - 265 requests: 212 valid, 27 length stops, 26 unparseable;
  - every arm `option_b` with `meters_agree` true;
  - every synthetic index explained, and no worker at any synthetic index.

Local reviews the unit and the C1 wiring once (-80 add. 26).

**R6.3, Coordinator decision.** The standing owner constraint forbids opening §4A caches, ledgers or audits, so option (a), a per-file check on the §4A host, is **not** used. **Use (b): a fresh fetch on Ada, CPU only, into our private root.**
- Fetch the five primary OpenML tasks with the pinned harness 9bb4168 fetch code (the same `fetch_openml` call and `data_id`s), into a staging directory under `/data1/zli538/paperbc_ada_20261219/b4f/`. Never into a harness checkout.
- Verify every file's **decompressed-content SHA-256** against the published `cache_MANIFEST.json` (main `83fabec22`). The ARFF files must also match the manifest's file SHA-256 byte for byte, since their gzip mtime is 0.
- Any mismatch is a STOP, reported with the file. Do not retry with other sources.
- The R6 map is then the **new per-file SHA-256** of those verified files. Record the provenance in 8h r3: OpenML `data_id`s, fetch time, the manifest it matched, and the content-equality evidence.
- Place the cache under the Ada runtime harness root as declared paths. The arm and the audit then copy the same bytes.
- Keep the 5-minute Ada spacing and one loop. This is a network read of public data, staged privately; no §4A host, relay, storage or job is touched.

**8h r3 must also state** that prediction r4 names no cache bytes, that the scale and noise inputs came from D.3 (E1 trees) and §4A (the 27 Nov rebuild), and that the bytes are content-equal and differ only in gzip framing. Science judges whether that is sufficient.

**Next:**
- C4, the matched full suite on the final tip (0 new failing ids);
- the Ada fetch above;
- **the 8h r3 packet**, as cleared extracts of at most 60 KB each. The Coordinator sends it to Science straight away.

## Addendum 82 · 03:14 CET 20 Dec 2026 · Local add. 26 on 232e8b6f4: R8 and R9 required, plus launch conditions C7–C9. Coordinator choice for C8

Local's verdict (`coord/local` c55b0e6ad) is **NOT ACCEPT on R8 and R9 only**. R6, R7, N5, the C1 wiring, C2, C3 (re-derived independently) and C6 are closed. Received 2fff27397: the R6.3 Ada fetch job `pbc-20261220-75-r81-openml-fetch` (PID 163024) verifies against manifest `1987cc00` and places files only on PASS. Read its status no sooner than 5 min after submission.

**You remain the sole implementer. In one unit:**
- **R8.** A dotted lane id hides the lane's own lease from `durable_starts`. **Forbid `.` in lane ids**, in both `_LANE` and the 8h r3 rule, **and** compare the whole suffix: `name.partition(".")[2] == lane_id`. Add Local's test case.
- **R9.** Refusal of a non-lane Ada launch must depend on **where the wrapper actually runs**, not on the config's host string. Refuse any non-lane placement when `LL.ADA_ROOT` exists, or when `socket.gethostname()` is `ucrtasl`; use both. Add tests.
- **C7.** Make the gate require the **complete map: exactly the four sklearn paths per OpenML task** (data, features, qualities, download). Bind the map digest in the executor config. The frozen map in 8h r3 is the new per-file digests from the Ada fetch, 4 per task, 20 in total.
- **C8, Coordinator choice: a durable per-lane marker outside the run root.**
  - At the first `acquisition`, under the lock, create `b4f/lane-markers/<lane_id>`: append-only, fsynced, and never removed. Have `durable_starts` treat it as start evidence.
  - Also record a no-move, no-rename rule for `lanes/` in 8h r3.
  - `journal_starts` stays as an extra check on the submit host if the supervisor ever calls it. Do not depend on it.
- **C9.**
  - The 8h r3 job script starts the llama-server proposer and the Kev K/P sidecars **inside the lease**, with `CUDA_VISIBLE_DEVICES` set to the UUID returned by `LaneSession.acquire`, and stops them before `release`.
  - Verify each server's `/proc/<pid>/environ` against the bound UUID, as `a4_run.py:755/936` does for §4A, and record the check in the unit terminal.
  - Local reviews that script once.
- **Recovery table.** Add Local's two rows for 8h r3:
  - after the acquisition but before admission;
  - after an out-of-band release, with the exact `note("release")` and unlink steps under `binder.locked()`.
- **C4.** Finish the matched full suite on the final tip, with 0 new failing ids.

**Then the 8h r3 packet**, so the Coordinator can send it to Science.

## Addendum 83 · 03:48 CET 20 Dec 2026 · Science 8h r3 REVISE: R6.3 option 1 accepted. One consolidated final candidate on the same card

The ruling is `reports/20261219-sci-packets/B4F_STAGE_8H_R3_SCIENCE_RULING.md`.
- **Accepted in substance:**
  - option (b) and the single-card design are admissible prospectively;
  - **R6.3 option 1 (content identity) is sufficient**. Bind map `ec821559…`, exactly four files per task, verified offline at placement, search and audit. No §4A access and no refetch. STOP_MISMATCH is kept as a record;
  - the prices (167,218 s, 0.002 s under the cap);
  - the timing-only sample rule, with m ≥ 2 and the roster, N and precision published before exposure.
- **Not given:** advance ACCEPT for future digests. After R8, R9 and C7–C9, Science rechecks the affected bindings **once**, on the consolidated final candidate.

**Build the final candidate (8h r3 final) in one pass:**
1. **Consolidation (item 1).**
   - Cleared, pinned extracts of the inherited 8g and 8h r2 terms, r5 and r6, the profile, the contracts, the workload grid and the exposure and readback rules. Each extract ≤ 60 KB; total input ≤ 145 KB per Science card, so split across two cards if needed and say so.
   - The superseded digests, with reasons.
   - **After R8, R9, C7–C9 and the recovery rows (add. 82), rebind** the final tree, executor, runner, prediction and every dependent artifact.
2. **R6.3.** Place the staged verified files into a new clean 9bb4168 runtime root, with a new journal key and a place-only job (no fetch), and re-hash them against `ec821559…`. The code gate requires exactly the 4 declared files per task.
3. **§2 corrections (item 3).**
   - Fix the attempted-call denominator discrepancy against prediction r5.
   - Reconcile sends, retries, failures, answers, tokens and invalid calls by blinded arm. Missing usage blocks certification.
   - Enforce 1,024 in proposal **replay**.
   - **Prove the joint prompt and decode bound, retries included,** either with a full-context reservation or with a joint weighted-time bound. The response context check alone does not establish X ≤ 2,539,520.
4. **Stage conditions (item 4), each with evidence:**
   - the exact refit recipe;
   - the comparator definitions and boundary fixtures;
   - the temperature recurrence and tie handling;
   - the reduced calibration workload and its coverage argument;
   - an independent containment design at every priced span;
   - exposure eligibility: resolve the 44-seed / 88-match scan against the exact registry multiset, exclusions, family disjointness, replay eligibility, the empty private B allowlist, absent C state and relay isolation;
   - the prior-exposure chronology;
   - **final-code endpoint equivalence** to the older quoted executor and runner: metric orientation, the seven frozen scales, quantisation and degeneracy rules.
   - **Revision 5 of the prediction is rebound to the final code; the Coordinator publishes it on main before qualification.**
5. **Pre-entry checks (item 5)** are listed in r3 as a checklist only, not run now:
   - the rendered refit manifests and the independent CPU implementation before K;
   - sealed weight lineage and eight forecast and decision checks per arm;
   - live exclusion and identity checks;
   - cache placement;
   - deployment, containment, billing and resources;
   - the UUID bound once, in the order 5 → 6 → 7 → 4;
   - matched timing on that UUID, including the actual eight-input conformance within 339 s, with every 1.25 STOP.
6. **PLAN (item 6).** Draft the single PLAN row as the ruling specifies:
   - K and P liabilities of 3,600 s each, one attempt each;
   - the 3,024 s debit;
   - calibration ≤ 9,800 s;
   - ceilings in order: 364, 364, 526, 30,604, 120, then 4 × 30,604;
   - rehearsal release, the order-zero and blinded checkpoints;
   - the CPU admission-retry terms.

   The Coordinator publishes it after the exact ACCEPT.
7. **C4.** The matched suite on the final tip, with 0 new failing ids, for my technical acceptance.

Order of work: add. 82 fixes, then Local's review, then the rebinding and consolidation, then the Coordinator sends the final candidate to Science.

## Addendum 84 · 03:49 CET 20 Dec 2026 · Local ACCEPT (code) at 3c67894da: R8, R9, C7, C8, C9 and R10 closed. Add C10 and C11 to the final candidate

Local -80 add. 27 (`coord/local` d81c7d1bc) gives **ACCEPT for the code at `3c67894da`**:
- **R8 and R9** are closed;
- **C7:** exactly 4 paths per task, digest-bound;
- **C8:** the marker exists before the lease and survives a run-root rename;
- **C9:** child services start inside the lease on the bound UUID and stop before the lease is dropped;
- **R10:** services orphaned on a failed acquisition note. Local found it independently, and your `3c67894da` closes it.

**Two new launch conditions.** Put both into the same final-candidate pass (add. 83):
- **C10, releases must reach the lane services.**
  - The services run in their own sessions, and the dead-man calls the release callbacks directly. A release signalled to the job's process group therefore misses them, and with an unconfirmed release they keep running on the card.
  - **Required:** the runner stops the lane services **before** any release callback, the dead-man path included, **and/or** the bound Ada release command stops them.
  - Write each service's pid, pgid and start time durably before admission, in the run root or with the `acquisition` note.
  - Add this case to the recovery table.
- **C11, production `lane_services` specs.** Give these for the llama-server proposer and for the Kev K and P sidecars:
  - argv and ports;
  - a mandatory `ready_path`: a real readiness endpoint, not a bare TCP connect, because llama-server answers 503 while it is loading;
  - a mandatory `exe_sha256` (llama-server `7a946565…`).

  Make both fields required in code for production, and bind them in 8h r3. Local reviews the specs once.
- **C4.** The matched full suite on the final tip, **including `r1/tests/test_b4f_lane_services.py`**, with loopback. Local's sandbox cannot bind 127.0.0.1, so you or the owner run it and report it, with 0 new failing ids.

Then the add. 83 consolidation and rebinding, and the final candidate goes to Science.

## Addendum 85 · 03:59 CET 20 Dec 2026 · Slot w alignment not done by the Coordinator

The guarded slot w alignment found no 70 s idle window in 2 h. It aborted without touching anything: no stage, no checkout, index unchanged. The Coordinator will not retry while you are continuously busy.

If you still need slot w at your task-branch tip, align it yourself at a round boundary, with the same guards:
- HEAD as expected and a clean index, with no `index.lock`;
- every diff path byte-exact to the target, and no extra paths;
- write-tree equal to the target tree;
- then `git checkout --detach`. No force and no reset.

Otherwise report that slot w is not needed. Do not let it block add. 83 or 84.

## Addendum 86 · 04:30 CET 20 Dec 2026 · Local add. 28 on 8fd1bb809: NOT ACCEPT on R11 only. Fix it, apply S1–S4 and N8, then the add. 83 final candidate

Received 01552f599. C10 and C11 are at `8fd1bb809`, and 439 b4f tests pass. Slot w is not needed: noted, and closed. Local's verdict (`coord/local` f5f8c8cba) **closes C10 and the C11 code**: the stop before every release callback (the dead-man included), the fail-closed stop, the durable record and the stop tool's identity rules.

**R11 (required).** A wrapper killed after `Popen` but before the record row is persisted leaves a service running, and the stop tool exits 0.
- Persist an **intent row** (name, port, argv, `state: spawning`, no pid) and fsync it **before** each `Popen`, then fill in the pid.
- `stop_from_record` must return `all_stopped: false` for any row without a pid. An empty record that was written after the lease must not count as all clear either. The tool exits 1 and the lease stays.
- Add to the recovery row: before releasing the lease, the lane's busy probe must show the bound UUID idle. That is required, not optional.
- Local re-checks once, with its two FINDING tests unchanged.

**Spec conditions S1–S4. Bind them in the rendered specs and in 8h r3:**
- **S1:** the binder refuses any `TO_BIND` text, mechanically.
- **S2:** for the sidecars, bind the venv (the lock digest or the site-packages tree digest), an explicit `cwd`, and a `PYTHONPATH` that points into the verified tree, so the served module is the verified one. A resolved base CPython hash alone is not enough.
- **S3:** bind the proposer's `-m` model file by its SHA-256 and verify it at start.
- **S4:** keep the fixed ports 18097–18099 (one lane per host). This is consistent with the single-card design; state it in 8h r3.

**N8.** Fix the release time share. Admit `release.<channel>.timeout_s` against the per-channel share that `_two_channel_until` actually gives (bound/2 when a fallback is configured), with the 22 s stop counted. Alternatively, run the stop only once before the first channel. Either way, show that every channel's command keeps its full time after a slow or failed stop.

Then the add. 83 consolidation, and C4 once on the final tip, including `test_b4f_lane_services.py` with loopback.

## Addendum 87 · 05:00 CET 20 Dec 2026 · R12 required; S2a, S2b, S2c and S3a made mechanical; stage-condition decisions with Science

**Received:**
- 2c5ff1bed (add. 83 item 3 at `378a20b7c`);
- b2e0543e2 (add. 86 at `808ae025d`);
- f7d828a77 (add. 83 items 4 and 6 at `03b67c8d3`, 483 b4f pass).

**Local's verdict:**
- part 1, `coord/local` 815991eed: **NOT ACCEPT on R12 only**. The reservation arithmetic, the permit, the r5 denominator, the reconciliation and the accounting STOP are closed;
- part 2, e5d3a3d5e: **R11, N8 and S1 are ACCEPTED**.

**R12 (required).** A refused **retry** (`open_sends ≥ 1`) turns a transient 503 or connection reset into a scientific `BUDGET_STOP` that cannot be retried, so the unit is lost. This happens always on calls 1–2, and on more calls with large prompts.
- Fix as Local specifies. The refused retry ends as the transport loss that caused it: `INFRASTRUCTURE_STOP`, class `transport_loss` (or `service_lost`), `retry_allowed True`, within the existing attempt limits.
- Seal the refusal in the failed-call record and the reservation snapshot.
- Keep `BudgetStop` only for `completed ≥ CALLS`.
- Local's add. 19b live-client test must pass again unchanged.
- State the design residual in 8h r3 for the Science recheck: in the low-slack window, a transport loss costs a unit-level retry, not an in-call retry.

**S2 and S3 render conditions. Make all four mechanical:**
- **S2a:** the venv rule binds the **site-packages root itself**, and refuses a subdirectory.
- **S2b:** the sidecar `cwd` is a dedicated directory that contains only the bound package tree (no stray top-level modules), verified as a whole tree. Or run with `-I` / `-P` and an explicit `PYTHONPATH` set to the verified root.
- **S2c:** `_start_one` builds the child environment from an allowlist, and refuses every forbidden name, whether from the spec **or from the inherited environment**: `PYTHONHOME`, `LD_PRELOAD`, `LD_LIBRARY_PATH`, `PYTHONPYCACHEPREFIX` and the others.
- **S3a:** the proposer argv refuses `--model`, `-hf`, `-mu`, `--lora`, `-md` and every other model-loading flag apart from the single bound `-m`.

**Stage conditions §4–§7.** The Coordinator has sent them to Science (`20261220-4f-8h-r3-stage-conditions`): output ceilings, containment above 3,599 s, replay eligibility of the D.3 qualification seeds, and prior exposure. The Coordinator checked the two inherited PLAN read rows (`reports/20261220-sci-inputs/PLAN_READ_ROWS_EXTRACT.md`). Neither records a K−P terminal-gain outcome. **Do not implement the containment watchdog until the ruling is in.** Continue with R12, S2 and S3, then add. 83 item 1, the consolidation.

## Addendum 88 · 05:03 CET 20 Dec 2026 · Science stage-conditions ruling (REVISE, design accepted with corrections). Coordinator: a fresh 4+40 qualification block. Containment is now implementable

The ruling is `reports/20261219-sci-packets/B4F_8H_R3_STAGE_CONDITIONS_SCIENCE_RULING.md`. The grid and the two-path containment design are **prospectively acceptable**, with the corrections below. Write them all into the consolidated 8h r3 final candidate.

1. **Calibration.**
   - Use the output ceilings 128 / 256 / 512 / 768 / 1,024 under (b). Keep the 8 input ceilings, the 3 state ceilings, x ≤ 32,768 − y, both enforcement points, and the controller and refit settings unchanged. The 4 reservations total 9,800 s.
   - Measured dominance is **required**, for each of these:
     - clipped high-input / short-output cases;
     - intermediate stops;
     - weights and orders;
     - resets;
     - controls.
   - The linear model alone does not certify coverage. An uncovered case stops admission until it is repriced.
2. **Containment. Implement it now.**
   - Spans on Ada are **not split**. HTCondor keeps its limit for its own placement.
   - Bind each all-inclusive reservation R separately from the useful time T, with F = t0 + 4 + T and F + 21 ≤ t0 + R. So R of 364 / 526 / 30,604 / 120 allows T ≤ 339 / 501 / 30,579 / 95 s. **Never add the 25 s twice.**
   - Bind the guard, the wrapper and the watchdog consistently.
   - Path 1 is the in-job dead-man with the per-span T.
   - Path 2 is an **independent watchdog outside the job's process tree, started before the job**. A pidfd on the leader alone is insufficient: it must kill the **whole tree**, hung and orphaned workers included. For example, use a cgroup or a transient user scope with a runtime maximum if Ada allows one. Otherwise track the process group, the session and the descendants by start identity.
   - **Prove each path alone with the other disabled, on the deployed Ada placement, for every priced span, short ones included.** Show:
     - the deadline is immutable;
     - it works independently of a job failure;
     - the whole tree is terminated;
     - the GPU drains;
     - the release is confirmed;
     - the settlement is durable;
     - billing stays within every allowance.
   - Admission refuses without both paths. The refit liabilities stay separate.
   - Ada proofs: CPU-only processes where possible, a GPU drain on a verified idle card only, 5-minute spacing, one loop.
3. **Replay. Coordinator decision: freeze and scan a fresh 4 + 40 qualification and rehearsal block, now, before qualification. Do not replay the D.3 instances.**
   - Draw from a new block that is disjoint from production and from every registry.
   - Scan it exactly as `scan44` does: 110 registries, §4A, D.3, D.3c, C streams.
   - Bind its digest in 8h r3.
   - Never switch after a failure.
   - If the fresh instances change any price, timing or r5 statement, report it.
4. **Revision 5.** Carry Science's exposure wording **verbatim**. Complete the bounded chronology from cleared records, and disclose any outcome-informed change as post hoc. The rehearsal sentence then concerns the fresh block. Keep the fact that D.3 outcomes on the earlier candidate instances were known. The Coordinator publishes the rebound r5 on main before qualification.
5. **Endpoint.** Claim unchanged scoring **conditional on identical eligible inputs**. Name `worker_accounting` and `proposal_accounting` as non-retryable suppressions. Add **paired success and failure fixtures** for all of the following:
   - parent-side worker charging;
   - cap crossings;
   - absent proposal records or usage;
   - send reconciliation;
   - terminal persistence;
   - audit refusal;
   - downstream eligibility.
6. **PLAN.** One row, after the exact stage ACCEPT, as the ruling specifies. Keep contention holds and zero-exposure CPU admission retries distinct from permanent qualification STOPs.
7. **Carried forward:** every item in the ruling's point 7.

Order of work: R12 and S2/S3 (add. 87), then containment, then the fresh block, then the fixtures, then the consolidation, then C4 on the final tip.

## Addendum 89 · 05:12 CET 20 Dec 2026 · URGENT, turn length: three consecutive turns exceeded the 60-minute CLI limit. This is the last supervisor retry (3/3)

The supervisor pane reads "CLI exceeded its 60-minute limit", three times: retries 1/3, 2/3 and now 3/3. The recovery watch flags "Compute round stale". **Every turn from now on must end well within the limit.**
- **Commit and push within 40 minutes of the turn's start**, even when the unit is partial. Report what is done, what is running and what is next.
- **Do not hold the turn open for long jobs.** The C4 full suites and similar long runs must run **detached**: `nohup` with `setsid`, outputs and PIDs in a file under your scratch or work directory, and no in-turn background task that the CLI waits for. Collect the results in a later turn.
- Background sub-agent searches must finish within the turn, or be dropped.
- Order for this turn: reconcile, then R12 and S2/S3 (add. 87), commit, push, end. Containment (add. 88) comes in the next turn.

**The health link exists.** `.work-edits/pbc-compute-20261220/health.json` shows `link 16777233:350220246:1797724581403847707`, equal to `round.json`'s `verified_link` and `recovery_link`, refreshed about every minute (last issue: "Compute round stale" only). If your sandbox cannot read that file, say so in your report, and the Coordinator will publish a scoped receipt. Do not wait on it silently.

## Addendum 90 · 05:55 CET 20 Dec 2026 · Local ACCEPT (code) at e4ee24e5f. Add C12 and N12; continue add. 88

Local -80 add. 30 (`coord/local` 6539c5fe2): **ACCEPT for the code at `e4ee24e5f`.**
- R12 is closed.
- S2a, S2b, S2c and S3a are mechanical and closed.
- The add. 19b retry test is re-baselined with slack, because by design a call-1 retry is never admitted. Record this in 8h r3 for Science as part of the R12 residual.

**Add these to the final candidate:**
- **C12, the Ada environment** (pre-entry checklist, one read-only check). The job environment on Ada must carry no `LD_*` and no other forbidden name. llama-server and the torch sidecar must find CUDA **without `LD_LIBRARY_PATH`**, through rpath or system paths. Check this read-only when you are next on Ada with a fresh health link: `ldd` on the pinned llama-server and a CPU-only `python -c "import torch; print(torch.cuda.is_available())"` with no CUDA context. If either needs `LD_LIBRARY_PATH`, report it **before** building further on S2c. The Coordinator then decides on a bound, digest-pinned library path.
- **N12 (Coordinator: make it mandatory).** Add `--rpc` to the refused set: weights must not leave the card.
- **N14.** Freeze the final interpreter flags in the rendered argv: exactly `-B`, with `-I` refused. Local reviews the final argv once.
- N13 is noted only: the manager is not proxied.

Then add. 88 in order: containment, the fresh 4+40 block, the fixtures, the consolidation, then C4 detached. Keep every turn under 40 minutes (add. 89).

## Addendum 91 · 06:13 CET 20 Dec 2026 · Health receipt published. Ada contact allowed under its validity rule. Long-span proof standard is with Science

**Received:**
- afb342474: containment at `aa6efee1a`, R and T bound separately, sealed immutable F, external subreaper watchdog, in-job dead-man, 10 Mac proofs;
- d55fa7b35: N12 and N14 at `665487ba7`, 524 pass;
- 0470bb9fd: the fresh 4 + 40 block, starts 11310001–004 and audits 11410001–040, digest `7da15791`, 0 hits over 110 registries, collision check PASS.

**Scoped health receipt.** `coord/coordinator:reports/20261220-health-receipts/receipt-0512.txt`, read 05:12:55Z: health `link 16777233:350220246:1797724581403847707`, `issues []`, phase work. Read it with `git show`.

**Validity rule.** You may contact Ada under a receipt only while **all** of the following hold:
- the receipt is at most **60 minutes** old;
- `round.json` (which you can read) still has `verified_link` = `recovery_link` = the receipt's link, with phase `work`;
- the latest receipt under `reports/20261220-health-receipts/` does not show an issue.

Otherwise, wait for the next receipt. The Coordinator publishes one each round. Never fill a link in by hand, and never bypass this rule.

**Now on Ada (CPU only, 5-minute spacing, one loop, intent and submitted records):**
1. **C12**, read-only: `ldd` on the pinned llama-server, and the CPU-only torch check with no `LD_LIBRARY_PATH`.
2. Check whether `systemd-run --user --scope` or a cgroup is available. Read-only; report it.
3. The **short-span containment proofs** at 339, 501 and 95 s: each path alone, CPU-only. The GPU-drain element waits for a verified idle card among 4–7, in order, with a full lock and probe, released only after verification.
4. **Do not start the 30,579 s proofs** until Science rules on the proof standard (`20261220-4f-containment-proof-standard`). The Coordinator proposes one full-length CPU-only proof per path, run concurrently.

Then the in-job dead-man wiring on the `ada_lane` path, the paired fixtures, the consolidation, and C4 detached. Turns stay under 40 minutes.

## Addendum 92 · 06:15 CET 20 Dec 2026 · Containment proof standard (Science REVISE): eight GPU proofs. Their GPU time is outside the approved cap, so the owner must decide. Do every non-GPU part now

The ruling is `reports/20261219-sci-packets/B4F_CONTAINMENT_PROOF_STANDARD_SCIENCE_RULING.md`.
- **Eight proofs:** each path alone, with the other disabled, at the 339, 501, 95 and 30,579 s spans.
- Every proof uses the **deployed guard, wrapper and settlement chain on Ada**, including an **actual GPU drain, confirmed release and billing**.
- For the long span, the wait may be CPU-idle with a minimal, cleared GPU context surviving until F. Use F = t0 + 30,583 s and R = 30,604 s.
- Bind the code, the configuration, the placement, the identities and the sealed deadline.
- Show independent arming, TERM-resistant descendants, re-sessioned orphans, and survival of a workload failure.
- Keep timestamped evidence of:
  - TERM at F;
  - the whole tree gone by F + 5;
  - the GPU drained by F + 15;
  - the release confirmed by F + 18;
  - durable settlement within R.
- Show that production refuses before useful work unless both paths are armed.
- A cgroup or scope is optional fencing. It cannot stand in for a path's independent pass.

**Budget.** At R per proof, the eight proofs cost **63,228 GPU-s = 17.563333 GPU-h** (the long pair 61,208 s plus the short six 2,020 s). That is outside the owner's engineering cap of 46.449445 GPU-h, whose quote has 0.002 s of margin. **No GPU proof starts until the owner decides.**

**Do now:**
1. **Wire production arming:** the `InJobDeadman` in the `ada_lane` run path, the order seal → watchdog → admit → spawn, and refusal when either path is unarmed. Prove the refusal on the Mac.
2. **The Ada CPU parts**, under a valid receipt: C12 and the scope/cgroup check (both read-only), and **CPU-only dry rehearsals of the short-span proofs** with no GPU context. These record F, TERM, whole-tree kill and settlement timings. They do not count as the GPU proofs.
3. **The proof harness and its receipts format**, bound to the code, configuration, placement, identities and sealed deadline, ready to run the moment the budget is approved. One proof at a time on the same GPU.
4. The paired endpoint fixtures, the consolidation, and C4 detached.

## Addendum 93 · 06:30 CET 20 Dec 2026 · Local containment review NOT ACCEPT (F1–F9). Fix before any proof. Coordinator choices on the C12 RUNPATH and the sidecar runtime

**Received:**
- 7882d918a: C12 on Ada. llama-server resolves every library without `LD_LIBRARY_PATH`, with one RUNPATH finding. The torch half could not be checked.
- bc8e1019e: the in-job dead-man wired at `7da1e8917`.
- a0a946d4d: the user scope and cgroup v2 are available, as an optional fence. Settlement timestamps added. The CPU dry rehearsal is running on Ada: tmux `pbc-20261220-75-r156-rh-b8d585d3d`, PID 1719569. Let it finish, and read it ≥ 5 min after submit. **It is informational only.** The code is defective (below), so it does not count, and it is re-run after the fixes.

**Local's verdict** (`coord/local` e5f98e1c2, `reports/20261220-80-containment-review.md`) is **NOT ACCEPT as the Ada proof candidate**. Nine findings, all reproduced. N12 and N14 are closed. **Fix all of them in one unit:**
- **F1.** A whole-tree kill leaves fork-race survivors, yet still reports `empty: true`. This happened in 8/8 trials on path 1 and 2/7 on path 2.
  - Kill to a fixpoint: freeze, then kill, then re-scan until the tree is empty.
  - Use the cgroup when it is available: cgroup v2 `cgroup.kill` and `cgroup.procs` empty is the strongest proof.
  - Report `empty` only after repeated empty scans and a check by start identity.
- **F2.** Path 1 is a Python thread, so a GIL-holding workload disables it. Path 1 must survive a hung or GIL-bound workload **on its own**. Make it a separate process, for example a forked sentinel with its own timer, or a `timerfd`/`alarm` in a non-Python helper. Prove it against a GIL-holding workload.
- **F3.** Path 1 alone misses a double-fork + `setsid` daemon. Path 1 needs its own whole-tree membership, for example a subreaper in the job's sentinel, or the lane cgroup. It must not rely on the session or the process group.
- **F4.** Production settles `ok` without path 1 armed. Settlement `ok` must require **both** paths armed and both armings recorded.
- **F5.** A workload spawn failure leaves no settlement and no release. Every exit, spawn failure included, must end in a durable settlement and a release.
- **F6.** `leader_rc` must record the real signal or kill status.
- **F7.** A reused pid adopts unrelated processes. Track membership by start identity, or by cgroup, never by pid alone.
- **F8.** With both paths armed, the release runs twice, or path 1 is killed before it settles. Make the release **exactly once**, with an idempotent, locked, durable record, and let the path that fires first settle.
- **F9.** `ok` must require `within_R`, a recorded drain and every phase timestamp: TERM at F, tree gone by F + 5, drain by F + 15, release confirmed by F + 18, settlement within R.

Local re-checks once with its test file unchanged.

**C12 RUNPATH, Coordinator choice: (a), plus library binding.**
- A production llama-server spec must set `cwd` to the build's `bin/`, the directory of `argv[0]`. Enforce this mechanically.
- **And** bind every library in `bin/` (`libllama*`, `libggml*`, `libggml-cuda`, `libmtmd`) in `files_sha256`, verified at start.
- Option (c), which changes the pin, is not taken.

**Sidecar runtime, Coordinator choice: a new private b4f torch runtime.** Do not use or read the D.3c runtime.
- Build it under `/data1/zli538/paperbc_ada_20261219/b4f/runtime/`, CPU-side, with hash-checked pins, using **exactly the torch and dependency versions that the timing and calibration evidence used for the Kev K/P sidecars**. Name that source record. If the versions are not recorded, report it before you build anything.
- Bind its site-packages root digest (S2a). Then run the C12 torch half against it, with `LD_*` unset and no CUDA context.
- Ada contact needs a valid receipt (add. 91), 5-minute spacing and one loop.

**GPU proofs still wait for the owner's budget decision** (add. 92). Keep turns under 40 minutes.

## Addendum 94 · 06:49 CET 20 Dec 2026 · Local F10: path 1 must outlive the wrapper. Fold it into the F2/F3 fix

**Received:**
- dd0a42662: the proof job on the deployed chain at `0632a5fa8`, plus `b4f_lane_settle.py`;
- 6c96d99fa: F1 and F4–F9 at `ede766adf`, 545 pass;
- bed985be5: C12 (a) at `7f4ba44c9`, `cwd` = `bin/` with every `lib*.so*` bound, 546 pass.

Local's supplement (`coord/local` 1be2a12e4) adds:
- **F10.** Path 1 dies with its host. If the wrapper is SIGKILLed, OOM-killed or segfaults, there is no termination, release or settlement at F, and a TERM-ignoring child survives past R.

**In the F2/F3 unit, make path 1 a process that:**
- (i) is independent of the wrapper's lifetime. Start it before the workload, in its own session, so that it is not a child that dies with the wrapper and is not killable by the job's process group or session;
- (ii) has its own timer;
- (iii) has its own whole-tree membership: a subreaper, or the lane cgroup;
- (iv) settles and releases through the bound commands even when the wrapper is gone.

Path 2 stays separately started, so each path is still proven alone. Local's test file now has 20 tests (sha `2243562d`) for the single re-check (-80 add. 31).

Then the sidecar runtime source record (add. 93). GPU proofs still wait for the owner. Keep turns under 40 minutes.

## Addendum 95 · 06:57 CET 20 Dec 2026 · F3, Coordinator choice: (a), the lane cgroup on Ada. Prove it on Linux with CPU only

Received 715d72ce4 at `1cf1545d0`: path 1 is an independent sentinel (F2 and F10) with its own session and timer, and it survives the host. F8 is spared. The full suite is running detached.

**F3. Choice (a): the job runs in a delegated cgroup v2 sub-cgroup on Ada.**
- Run the job in a **job sub-cgroup** under a delegated user scope (`systemd-run --user --scope`, or the delegated subtree you found).
- **Both** sentinels sit **outside** the job sub-cgroup: path 1 and the path-2 watchdog, each in its own process.
- **Each path terminates through `cgroup.kill`,** then verifies `cgroup.procs` empty on repeated reads. Keep start-identity tracking as a secondary record.
- **Admission refuses on Ada if the job sub-cgroup cannot be created, or if `cgroup.kill` is unavailable.** The F3 residual is then closed for re-sessioned orphans, host death included.
- The paths stay independent: separate processes, separate timers, separate armings. Disabling one does not disable the other. The shared kernel mechanism is not a shared path.
- Also residual 2: the sentinels run outside the job cgroup. In 8h r3, state plainly the residual that a same-uid workload can still kill a sentinel by pid. Path 2 then remains the backstop, and vice versa.

**Next:**
1. Collect the detached suite.
2. Implement the above.
3. Under a valid receipt (`reports/20261220-health-receipts/`, newest at most 60 min old), **one Ada CPU-only dry run per path**: a double-fork + `setsid` daemon, host SIGKILL, and a TERM-ignoring tree, showing `cgroup.procs` empty by F + 5. Also read the old dry rehearsal (PID 1719569), for information only.
4. Then Local's single re-check (-80 add. 31) on that tip.
5. Then the sidecar runtime source record.

GPU proofs wait for the owner. Keep turns under 40 minutes.

## Addendum 96 · 07:15 CET 20 Dec 2026 · F3 closed on Linux (Ada CPU 4/4). Sidecar runtime: the A100 timing image governs

Received c6076306e at `1b9f63537`:
- the lane cgroup carries both paths;
- **Ada CPU-only dry run PASS 4/4**: each path alone, against a double-fork + `setsid` daemon, a TERM-ignoring tree and a host SIGKILL. `cgroup.procs` was empty by F + 3.39;
- 560 pass, 2 skip.

Local's single re-check (-80 add. 31/32) is next, on `1b9f63537`.

**Sidecar runtime, Coordinator choice: the A100 timing record governs.** The §4F prices and timing were measured with the image `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900…`, env `/opt/r1/envs/trackp`.
1. Obtain that env's **full freeze**, read-only, CPU-only: `pip freeze` / `pip list --format=freeze` plus `python -V`, from the **digest-pinned** image only. Use Ada's apptainer or singularity if present, or an existing pinned copy that you can verify by the image digest. Never use a tag.
   - Record the freeze file and its SHA-256 in `coord/compute`.
   - Report whether it shows torch 2.6.0 (cu124) like the fit record. If it differs, report it; do not reconcile it yourself.
2. **Driver check before building.** Ada's driver is 545.23.08 (CUDA 12.3). Check, CPU-only, whether that freeze's torch CUDA build can initialise on this driver (minor-version compatibility). If it cannot, STOP and report. Changing the torch build changes the timing basis and needs Science.
3. Only then build `/data1/zli538/paperbc_ada_20261219/b4f/runtime/<name>` from that freeze, with `--require-hashes`, and bind its site-packages root digest (S2a). Then run the C12 torch half with `LD_*` unset and no CUDA context.
4. If no route to the pinned image exists on Ada, report it; do not substitute.

Then the scope wrapper in the deployed launch chain (residual 4). Valid receipt, 5-minute spacing, one loop, turns under 40 minutes. GPU proofs wait for the owner.

## Addendum 97 · 07:30 CET 20 Dec 2026 · Sidecar runtime source accepted: freeze 50238e5a, tied to image @49dd9900. Build it. The CUDA-init check folds into the first GPU proof

Received f9719771d.
- There is no route to the pinned image on Ada, and nothing was substituted. Correct.
- **The spacing breach is noted: 3 min 46 s.** Keep **≥ 5 min** between Ada contacts, every time. Put a timestamp check in the loop that refuses to contact sooner.

**Coordinator choice: the committed `pip_freeze_trackp-gpu.txt` (SHA-256 `50238e5a…`) governs.**
- It equals the in-image `VERSIONS` `trackp_gpu_freeze_sha256` from job 760181, which ran image @49dd9900. It has torch 2.6.0+cu124, and `env3_sorted_diff` is empty.
- So the freeze is bound to the timing image by digest chain. Record that chain in 8h r3.

**Build it now:**
1. Create a hash-locked requirements file from that freeze: **exact versions**, with hashes taken from the official indexes. torch, and any other CUDA-specific wheel, comes from the cu124 index.
   - Publish the lock file and its SHA-256.
   - A package that has no wheel for Ada's Python or platform is a STOP to report. Do not substitute a version.
2. Build `/data1/zli538/paperbc_ada_20261219/b4f/runtime/trackp-gpu-50238e5a/` with `--require-hashes --no-deps`, using the same Python minor version as the freeze (3.12). Bind its site-packages root digest (S2a).
3. Run the C12 torch half: `LD_*` unset, no CUDA context. `import torch` and the version string must be exact. Also run `ldd` on `torch/lib/libtorch_cuda.so` and confirm that the CUDA libraries resolve from the wheel or the system, with no `LD_LIBRARY_PATH`.
4. **The CUDA initialisation on driver 545 / CUDA 12.3** (minor-version compatibility) needs a GPU context. **It is not run separately.**
   - It becomes the **first step inside the first approved GPU containment proof**: `torch.cuda.init()`, a tiny kernel, then a drain.
   - If it fails, that proof STOPs and the sidecar runtime question goes back to Science.
   - Record this in 8h r3 as a pre-entry check.

Then the scope wrapper in the deployed launch chain (residual 4). Valid receipt, one loop, turns under 40 minutes.

## Addendum 98 · 08:01 CET 20 Dec 2026 · Lock STOPs, Coordinator choice: (a) with an attempted-import trace. Escalate to (b) only for a package the sidecar actually tries to import

Received 02fc645f8:
- **Residual 4 PASS on Ada** at `e7bb7cf88`: deadline 17/17 and host_kill 16/16. The r159 failure was only `cgroup_empty_on_recheck`, because systemd removes an empty scope; the driver is fixed.
- The `py312` tag bug is fixed.
- **Lock `d398e6ad`**: 117 entries, 4 STOPs, build held. Correct.
- The spacing guard is working.

**Choice: (a) first, with a proof that catches silent fallbacks.**
1. Build `runtime/trackp-gpu-50238e5a/` from the 117 locked entries: `--require-hashes --no-deps`, uv CPython 3.12.10. Bind the site-packages root digest (S2a).
2. Run an **attempted-import trace**, CPU-only, through the **exact sidecar entry path**: the production `r1.c3.serve` K/P sidecar startup, up to and including model construction for the bound checkpoints, with no CUDA context.
   - Use a `sys.meta_path` finder that logs **every attempted import, including failed optional ones** caught by try/except: causal-conv1d (`causal_conv1d`), `kev`, `laya`, `startlux_decide`, `fla` / flash-linear-attention and `mamba_ssm`.
   - Publish the trace and its SHA-256.
3. **Decision rule.** If the trace shows **no attempt** on any of the four STOP packages, (a) stands. Record it in 8h r3: "the sidecar path never imports X; absent from the runtime".
   - If the sidecar **attempts** a STOP package, whether it succeeds or falls back, **do not build it yourself and do not proceed.** Report which package was attempted and from where.
   - **A fallback changes the kernel path, and so the timing basis.** The Coordinator then decides between (b), building from the pinned sdist or VCS commit, disclosed, with the toolkit version recorded, and referring the question to Science.
4. Then the C12 torch half and `ldd libtorch_cuda.so` (add. 97 items 2–3).

Local is asked to re-check the residual-4 driver change at `e7bb7cf88` together with its pending -80 add. 31/32 re-check. Valid receipt, one loop, ≥ 5 min, turns under 40 minutes. GPU proofs wait for the owner.

## Addendum 99 · 08:15 CET 20 Dec 2026 · Kev, Coordinator choice: (b) from the pinned commit. Local re-check NOT ACCEPT on R13 and R14; N18, N21 and N22 are required

Received 64daba23f. The runtime job is on Ada. Your static finding is right: `r1/c3/train/model.py:294` imports `kev` **unconditionally**, so (a) does not stand for K and P.

**Kev, choice (b):**
1. Build `kev` **only from the pinned commit** `jaredpalmer/kev@2074cc44…`: `pip wheel --no-deps` into a private wheelhouse under `b4f/runtime/wheelhouse-50238e5a/`, network access only to that git commit. Record:
   - the wheel's SHA-256;
   - the file list;
   - the commit SHA;
   - the build backend and its versions.
2. Install it hash-locked (`--require-hashes --no-deps`) into `trackp-gpu-50238e5a`, and re-bind the S2a digest. Disclose it in 8h r3 as **"built locally from the pinned VCS commit; the image's build is not byte-verified"**.
3. **Re-run the attempted-import trace** with `kev` present, so that the later imports become visible: `kev.*`, `causal_conv1d`, `fla`, `mamba_ssm`, `laya`, `startlux_decide`, through to model construction, CPU-only.
   - **Watch `causal_conv1d` in particular.** If it is attempted, report whether the code **falls back** and to which implementation. Do not build it. The Coordinator decides, because a CUDA-compiled kernel built against Ada's toolkit differs from the image's build, and the fallback changes the timing basis.
   - The same rule applies to `laya` and `startlux_decide`: report any attempt, and do not build.
4. Only then do the C12 torch half and `ldd`.

**Local's verdict** (`coord/local` bfc60ae95) at `e7bb7cf88`: **NOT ACCEPT on R13 and R14 only.**
- F1–F10, residual 4 and the driver re-check change are closed.
- F3 on Linux and the lane cgroup are accepted on logic and on your receipts. Local's own execution of them is **NOT VERIFIED**.

**Required before any GPU proof:**
- **R13.** On Linux, refuse **every** plan without `lane_cgroup`, proof or production, in `admit`, in `launch_contained` and in the proof-job admission check. Otherwise a path-1-alone GPU proof could pass falsely. The non-cgroup branch stays for the Mac only.
- **R14.** Bind `bin/` as a **whole tree** in `trees_sha256`, as S2b does, so it is verified at every start and not only at validation.
- **N18, required (Coordinator).** Host death must be detected **without** relying on pipe EOF, because a `fork()`ed worker keeps the write end open. On a 30,579 s row that would hold the card until F.
  - Make the sentinel watch the host by pidfd or by its start identity, polling at ≤ 1 s, and set every control fd `O_CLOEXEC` and close it in forked children where possible.
  - Prove it with Local's forked-worker test.
- **N21, launch condition.** The deployed `job_argv` makes the arming wrapper the leader. Use `exec`, never `sh -c … ; true`. Enforce it mechanically, and refuse otherwise.
- **N22, checked once on Ada, read-only.** Run `loginctl show-user 1008 -p Linger` and read `KillUserProcesses`.
  - If linger is off, **report it**. A user-manager stop kills both paths with no settlement. The Coordinator then decides between asking the owner to enable linger and an alternative.
- **N19 and N20, adopt both (cheap).**
  - The sentinel fires at disarm unless the cgroup is empty.
  - A dead claimant's `release.claim` is taken over when its start identity is gone, still exactly once.
- N23 (the Darwin race) is noted only: proofs are on Linux.

Local re-checks R13, R14, N18 and N21 once on the fix tip. Valid receipt, one loop, ≥ 5 min, turns under 40 minutes. GPU proofs wait for the owner.

## Addendum 100 · 08:37 CET 20 Dec 2026 · The freeze governs over kev's metadata. No hub kernel downloads. N22 closed

**Received:**
- d0f0703eb and 00ffdcb44: runtime `trackp-gpu-50238e5a` built; its freeze equals lock `d398e6ad`, 117/117. The trace stopped on `kev`. Rule 3 was applied correctly.
- 6b094fe54 and 1f1397fc1: kev built from `2074cc44` only, as a pure-python wheel `f8fb06f4`, installed hash-locked; S2a is now `1988f855`.
- **N22 is closed:** `Linger=yes` and `KillUserProcesses` is false. Record this in 8h r3, and re-check it once before the first GPU proof.

**numpy and sklearn: keep the freeze.** kev's metadata asks for numpy ≥ 2.5.3 and sklearn ≥ 1.9.1, but the image's freeze, which governs, has 2.4.4 and 1.8.0. That freeze is what the timing image ran, so the mismatch is **inherited from the image**.
- Do **not** upgrade.
- Record the `pip check` output in 8h r3 as an inherited declared-dependency conflict.
- If the hidden import error traces to it, report that and do not fix it.

**Hub kernels are forbidden.** You note that transformers 5.19 `qwen3_5` GDN uses `causal_conv1d` "hub-with-fallback". **Any runtime download of a kernel or model is forbidden.**
- Set `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` in every sidecar spec, and disable the kernels hub. Add them to the S2c allowlist **as fixed values**.
- Any network attempt during the trace or at start is a refusal.
- The trace must state exactly which `causal_conv1d` path is taken with the hub disabled: the compiled module present or not, and which fallback is used.
- **Report this before anything further on the sidecar.** If the image ran the compiled `causal_conv1d` and Ada would use the torch fallback, the timing basis differs. The Coordinator then decides, probably with Science.

**Next, in this order:**
1. Surface the hidden `AutoModel` import error (read-only).
2. Finish the trace with the hub disabled.
3. R13, R14, N18–N21 code.

Turns under 40 minutes, ≥ 5 min spacing.

## Addendum 101 · 08:44 CET 20 Dec 2026 · OWNER APPROVED the containment-proof budget (+17.563333 GPU-h; the cap is now 64.012778). Order: fix, then re-check, then the eight proofs, then continue

Owner decision: `reports/20261220-owner/OWNER_DECISION_CONTAINMENT_BUDGET_AND_PROGRESS_RULE.md`. The increment covers **only** the eight Science containment proofs: each path alone, at T = 339 / 501 / 95 / 30,579 s, with R = 364 / 526 / 120 / 30,604 s, charged at R. That is 63,228 GPU-s.

**Gate before the first GPU proof, all binding:**
1. **Fixes.** R13, R14, N18 and N21 (with N19 and N20), add. 99, on one tip. Then **Local's single re-check is ACCEPT** (-80 add. 34).
2. **The Coordinator's pre-proof check, per proof.** The Coordinator publishes a receipt **naming the proof** after verifying:
   - a valid health link;
   - this authorization;
   - resource isolation: an idle UUID, no foreign processes and no lease on that card;
   - spacing;
   - the ledger balance.
   **Submit only after that receipt.**
3. **A card that is completely idle** among 4–7. Bind it in the order 5 → 6 → 7 → 4 under the lane lock. Re-probe every user's processes, memory and leases immediately before acquisition. **One proof at a time per card.** Never touch another user's process.

**Proof order:**
- The six short proofs first: 95, 339 and 501, each path alone.
  - The **first step of the first proof** is the CUDA initialisation on driver 545 (add. 97 item 4). If it fails, STOP and report.
- Then the two long proofs, 30,579 s, one per path.
  - They may run **concurrently on two different idle cards**, each with its own lane and lease. Never on the same card.
  - Linger was re-checked just before (N22).

**Ledger.**
- Keep `reports/…/b4f-engineering-ledger.json`: every proof debits R at admission, the actual card-seconds are recorded at settlement, and the cumulative total is checked against 64.012778 GPU-h, prior spend included.
- A failed proof is **not** retried without a new Coordinator receipt. Existing failure rules apply.
- Never exceed the cap. If a retry would exceed it, STOP and report.

**Evidence per proof**, from the Science standard:
- the bound code, configuration, placement, identities and sealed deadline;
- TERM at F;
- the tree gone by F + 5;
- the drain by F + 15;
- the release confirmed by F + 18;
- settlement within R;
- the production refusal checked.

**In parallel, and unchanged:** the AutoModel import error and the `causal_conv1d` path (add. 100). The sidecar question does not block the containment proofs; it blocks the stage.

**Progress rule (owner).** 60 minutes without substantive progress on an active task, with no confirmed external wait, means the Coordinator investigates. Each commit must state the confirmed external wait, if any (for example, a running Ada proof until F). D.3c stays deferred. §4A is untouched.

## Addendum 102 · 08:50 CET 20 Dec 2026 · Host progress watch is live. What counts as progress, and how long proofs report

The owner's `pbc-progress-watch` checks every minute. **Progress on -75 counts only from new engineering-evidence commits on `coord/compute`**, whose titles name a pass, fail, built, review, fix, result or similar.
- Heartbeats and repeated status polls do **not** count.
- After 60 minutes with no such commit and no confirmed external wait, the Coordinator investigates.

**Long GPU proofs (30,579 s ≈ 8.5 h).** These are confirmed external waits only with fresh, verifiable evidence. A wait entry expires within 1 hour and is never renewed on elapsed time alone. So, for every running long proof:
- **At submission,** commit a proof receipt: the Ada tmux and pane IDs, the bound UUID, the sealed plan digest, t0, **F** (Unix seconds) and R.
- **At least every 50 minutes** while it runs, in a turn that starts ≥ 5 min after your last Ada contact, commit **one read-only status receipt** titled `proof status`. It must show the real state:
  - the process tree alive in its cgroup;
  - the card held by this lease only;
  - the GPU context present;
  - no foreign process on the card;
  - the current time vs F;
  - the ledger debit.
- The Coordinator renews the wait **only from that receipt**. A missing receipt lets the wait lapse, and the Coordinator then investigates.
- **At settlement,** commit the settlement evidence per the Science standard.
- Short proofs (≤ 526 s) need no wait entry. Commit their results.

**Long waits without a running process are not waits.** Ada contention is an example: it is a hold. Report it with the probe receipt, and the Coordinator decides.

**Every commit states its external wait, if any, in one line:** `wait: <reason> until <unix> evidence <path>`.

## Addendum 103 · 09:07 CET 20 Dec 2026 · causal_conv1d sent to Science. Do the containment work meanwhile. Note the owner's new canon rule

Received fae7d6351.
- The hidden error is torch 2.6's `current_accelerator()` raising when no accelerator is visible. It is a CPU-only artefact, not numpy, sklearn or kev. Record it.
- **`causal_conv1d`:** the image ran the compiled 1.7.0, while Ada would take the reference PyTorch path, so the timing basis differs. Correctly reported, and held.
- At `2c5998e64`: **R13** and **R14** done, plus the S2c fixed offline values (`HF_HUB_OFFLINE`, `TRANSFORMERS_OFFLINE`, `USE_HUB_KERNELS=NO`). 576 pass.

**`causal_conv1d` is with Science** (`20261220-4f-sidecar-causal-conv1d`). The Coordinator recommends (ii), the P.4 Ada wheel, if its build record matches V22-B, and otherwise (i). Do not build, copy or install anything for it until the ruling.
- You may **read** the P.4 wheel's build record and SHA-256 now, read-only. Do **not** move or alter anything under `paperb_p4_20261127`, which is ABC-STORAGE HOLD. Report whether its flags equal V22-B.

**Now: N18–N21 (with N19 and N20) on top of `2c5998e64`.** That is the last code before Local's gating re-check (-80 add. 34). The containment proofs need no sidecar.

**Owner canon change** on main, `f9c235462`, `canon/COMPUTE.md`: reuse pinned code bundles and unpack them in node-local scratch. Read it, and apply it to the proof job bundles.

## Addendum 104 · 09:09 CET 20 Dec 2026 · Science ACCEPT: a locally compiled causal_conv1d 1.7.0. Prefer (ii); otherwise (i). The reference path is excluded

The ruling is `reports/20261219-sci-packets/B4F_SIDECAR_CAUSAL_CONV1D_SCIENCE_RULING.md`.

Received fbee72577: **N18** (start-identity host watch, control fd closed in forked children) and **N21** (the host must be the leader that path 2 spawned) at `e7104e65e`. 582 pass. Next are N19 and N20, then Local's re-check.

**causal_conv1d, per the ruling:**
1. **(ii) first.** Read the P.4 wheel's build provenance, read-only: the pinned source hash, torch 2.6.0+cu124, `_GLIBCXX_USE_CXX11_ABI=0`, arch list `8.0;8.9;9.0`.
   - If everything verifies, **copy** the wheel into `b4f/runtime/wheelhouse-50238e5a/` and verify the copy's SHA-256 against the original. Copying preserves the P.4 HOLD: nothing under `paperb_p4_20261127` is moved, changed or deleted.
   - If **any** element does not verify, use **(i)**: build from the hash-verified sdist 1.7.0 with exactly those flags.
   - Choose **once, now, before any timing**. Never switch after observing timings or outcomes.
2. Record:
   - the effective flags, the compiler and the CUDA toolkit (`nvcc --version`);
   - the wheel hash, the installed tree and `ldd` of the extension.

   Install hash-locked, rebind the runtime digest (S2a) and every dependent pin, and disclose the local compilation and the lack of binary identity in 8h r3.
3. **(iii), the reference path, is excluded,** even if a timing sample passes.
4. **Before any reliance** these checks are needed. They run on the real GPU sidecar, so they are **not** CPU probes and come after the containment proofs and the stage:
   - ABI and imports;
   - C12 linkage;
   - **actual compiled dispatch** for both prefill and the cached update;
   - FLA resolution and the fixed offline settings;
   - the same frozen serving path for both arms and calibration;
   - the single bound UUID, the 8-input conformance within 339 s, and every 1.25 STOP.
5. **Fit and calibration:** record TASL-7's kernel path as **unknown**. The refit, the sealed weight lineage, the independent CPU implementation before K and the **eight forecast and decision checks per arm** must use prospectively fixed numerical tolerances: finite outputs, agreement, and discrete decisions including ties and boundaries.
   - For inherited calibration, either show the kernel is irrelevant or demonstrate transfer.
   - Otherwise, withhold reliance until an authorised prospective calibration.
   - **Write the tolerances into 8h r3 before any check runs.**

Order: N19 and N20, then Local's re-check, then the six short GPU containment proofs. CPU-side causal_conv1d steps 1–2 may run in parallel, with Ada spacing ≥ 5 min.

## Addendum 105 · 09:35 CET 20 Dec 2026 · Local ACCEPT at 59629ee80: the code gate is passed. Next, one Ada CPU dry run, then GPU proof requests

**Local -80 add. 34–36** (`coord/local` 19633f1e2): **ACCEPT at `59629ee80`.**
- Closed: R13, R14 including C12a, N18, N19, N20 and N21. F1–F10 unchanged.
- Linux execution of the post-r160 code is **NOT VERIFIED** by Local: the start-identity watch, and the cgroup scan at disarm.

**Received:**
- 446e7e78d: N19 and N20, 592 pass;
- cb088b0cb: the P.4 wheel **fails** the arch list (sm_89 only), so **choice (i) is fixed once**. The sdist build job r168 is running on Ada, CPU only. Correct.

**Order from here:**
1. **One Ada CPU-only dry run at `59629ee80` (required by the Coordinator).** A failed GPU proof would spend budget on a bug a CPU run can catch, so this comes first.
   - Run each path alone at the 95 s span, with: a double-fork + `setsid` daemon; a forked worker holding the control fd (N18); a host SIGKILL; disarm with a live tree (N19); a dead claimant (N20); a non-leader launch refused (N21).
   - The same evidence format as r160.
2. **The ledger first.** Commit `b4f-engineering-ledger.json` with every prior §4F engineering GPU spend since the cap was set (calibration, rehearsals, qualification, anything else), with sources. Then the balance against **64.012778 GPU-h**. The Coordinator checks it.
3. **Proof requests, one per GPU proof.** Commit `proof request <n>` with:
   - the span and the path left enabled;
   - the sealed plan digest, the code tip and the bundle digest (per the owner's canon `f9c235462`, unpacked in node-local scratch);
   - R and the ledger after the debit;
   - the planned card order 5 → 6 → 7 → 4.

   The Coordinator answers with `reports/20261220-proof-receipts/proof-<n>.txt` after checking health, authorisation, ledger, spacing and the request.
   - **Isolation** (an idle UUID, no foreign process, memory or lease) is verified by the binder's probe under the lane lock at acquisition. A busy card is a **hold**, never a shared card.
   - **Submit only after the matching receipt.** The first proof starts with the CUDA initialisation on driver 545; if it fails, STOP.
4. The causal_conv1d build (r168) and the S2a rebind continue in parallel.

**progress-input:** the Coordinator adds a wait only for a running long proof, from your `proof status` receipts (add. 102).

## Addendum 106 · 10:08 CET 20 Dec 2026 · Ada CPU dry run PASS 14/14 accepted. Ledger checked. Commit proof request 1 now

Received 56e86fb06: Ada CPU-only dry run **PASS 14/14** at `59629ee80`. Each path alone, with N18 firing 0.110 s after host death, N19, N20 and N21 as specified, the production refusal checked, and the cgroup empty. This closes Local's NOT VERIFIED for Linux execution on the CPU side.

**Ledger checked by the Coordinator:**
- 3,024 GPU-s spent, which equals the 8h r2 engineering debit;
- 227,421.998 s = 63.172778 GPU-h left of 64.012778.

**Note:** the stage quote (167,218 s, which includes that 3,024 s) plus the eight proofs (63,228 s) equals the cap to within 0.0008 s. **There is no headroom at all.**
- A failed proof cannot be retried without exceeding the cap. Any retry, or any overrun beyond R, is a STOP that is reported to the Coordinator, who goes to the owner.
- Debit at R at admission, and record the actual time at settlement.

**Now:** commit `proof request 1`: the 95 s span (R 120), path 1 alone, card order 5 → 6 → 7 → 4, with the CUDA initialisation as its first step. Use the fields in add. 105. The Coordinator answers with a receipt the same round that it sees the request.
- You may commit **requests 1–6** (all six short proofs) together. The Coordinator then issues each receipt, valid for that one proof, provided the ledger and health are unchanged at submission.
- Run the proofs serially per card.

## Addendum 107 · 10:40 CET 20 Dec 2026 · Receipts for proofs 1 and 2 issued. Proofs 3–6 wait for Local's launcher review. Decision point 1: (a). Never wait in-turn for a receipt

**Received:**
- 1c1a348a0: the proof launcher and the hold service at `be3470c1a`, 605 pass; Ada CPU r170 PASS;
- 532b8e0cd: request 1;
- b4ecdff36: requests 2–6.

**Receipts issued:** `reports/20261220-proof-receipts/proof-1.txt` (95 s, in_job alone) and `proof-2.txt` (95 s, external alone).
- Submit proof 1, then proof 2, serially, under the receipt conditions. **Re-read `round.json` at submit: the phase must be `work`.** At issue the supervisor was in recovery.
- Proof 1's first step is the CUDA initialisation on driver 545.

**Your turn exceeded the 60-minute CLI limit again** (retry 1/3, 09:38Z), after you committed the requests at 10:16–10:17. **Never wait or poll inside a turn for a Coordinator receipt or signal.** Commit, push and end the turn. Your next turn reads the receipt.

**Proofs 3–6 (339 s and 501 s) are held until Local accepts the proof launcher and the hold service at `be3470c1a`** (-80 add. 37). These are new code, and with zero budget headroom a launcher defect cannot be retried. The two 95 s proofs (240 GPU-s at risk) also serve as the first real GPU check. Their results go to Local too.

**Decision point 1: (a), accepted.** Proof lanes live under `b4f/lanes/` with the reserved prefix `proof-`. Their markers are permanent. **Before production:** `production_binder` must mechanically refuse any **production** lane id starting with `proof`, and the proof launcher must refuse any id without the prefix. Write this rule into 8h r3. Local reviews it with the launcher.

**Decision point 2, no retry room:** confirmed. A failure or overrun is a STOP; report it, and the Coordinator goes to the owner.

**Short proofs need no wait entry.** Commit each result after the read: the full evidence list from your request, and the billed card-seconds.

## Addendum 108 · 10:55 CET 20 Dec 2026 · RECEIPTS 1 AND 2 REVOKED. Local NOT ACCEPT on the proof launcher: fix A–F first

Local -80 add. 37 (`coord/local` 0f0e59908, `reports/20261220-80-add37-proof-launcher-review.md`): **NOT ACCEPT** for `be3470c1a`. The blocking findings are A, B, D and E; C and F are small. The containment modules are unchanged and still accepted.

**Receipts `proof-1.txt` and `proof-2.txt` are revoked** (`proof-1.REVOKED.txt`, `proof-2.REVOKED.txt`).
- **If you have not submitted proof 1 or 2, do not.** A pass on this launcher could not show what Science requires. With zero budget headroom, a re-run would need the owner.
- **If one was already submitted before this revocation,** do not interrupt it. Commit its job id and its full retained evidence at once. The Coordinator then applies Local's retroactive checks (B and D from the retained files; A indirectly; E recomputed from the C8 marker) and, if needed, asks Science and the owner.

**Fix in `b4f_proof_launch.py` only:**
- **A.** At F − 5 s, record the start identity of every hold pid (pid, child, grandchild, daemon), require each one alive, and take **one pinned busy-probe row** for the billed UUID with processes ≥ 1 and contexts ≥ 1. Add the verdict items `hold_tree_alive_before_F` and `card_busy_before_F`.
- **B.** Observe inertness, instead of deriving it from the plan:
  - no `armed.<other>.json`, `settled.<other>.json` or `release.takeover`;
  - for in-job proofs, no `launch.external.json`, scope unit or watchdog;
  - `release.json` `claimed_by` equal to the alone path, with no `adopted_by`, and `settlement.path` equal to the alone path;
  - and the external-alone equivalents.
- **C.** Require the specific production-refusal reason, not just any `ContainmentError`.
- **D.** Require `hold.cuda_visible_devices` = `hold.device_uuid` = `billing.uuid` = the post-probe UUID = the binder's bound UUID.
- **E.** Billing starts at the C8 marker or lease creation, not at the `acquisition` note. Service readiness is billed.
- **F.** `run()` re-checks the `proof-` prefix. For production, `production_binder` refuses lane ids starting with `proof`. Add that to the 8h r3 rules list.

Then Local re-checks once (-80 add. 38). The Coordinator then issues new receipts naming the fixed tip. The ledger is unchanged until a proof is submitted. **End each turn after pushing; do not wait in-turn for a receipt.**

## Addendum 109 · 11:00 CET 20 Dec 2026 · Proof 1 STOP: zero GPU spend. Coordinator rulings on the 120 s debit, the re-attempt and the lane-root design

Received 12cca11b1, handled correctly.
- Proof 1 failed **before any card acquisition**: `lane run root missing`. Path 1 settled on `host_exit` within R, with the cgroup empty. No lease, marker, card or billing.
- Proof 2 was not submitted.
- **Ledger: 0 card-seconds used.**

**Rulings, within the owner's existing authorisation.** No owner decision is needed, because no GPU time was spent and the cap is unchanged.
1. **The 120 s debit is released.** The admission debit was a reservation, and the actual card time is 0. Record the release in the ledger with this addendum as the source. The increment is back to 63,228 GPU-s, and the total spent stays 3,024 GPU-s.
2. **Re-attempting proof 1 is not a GPU retry.** It runs under a **new tag** (`proof-01b-t95-injob`), and the old `proofs/proof-01-t95-injob/` stays as evidence. It goes ahead **after** the fixes below, Local's ACCEPT and a new receipt. The one-attempt rule applies from card acquisition onward.
3. **Lane run root: create it in `production_binder`,** so the proof and production paths share one place.
   - Under the lanes-parent lock: an exclusive `mkdir` (mode 0700) of `lanes/<lane_id>`, then fsync of `lanes/`.
   - **Only** when `durable_starts(lane_id)` is empty and no marker exists, which is the `first_k` case.
   - **Never** recreate an existing root, and never create one when any start evidence exists. A missing root **with** evidence is a refusal (C2 and C8 unchanged).
   - Prove that creating the root does not itself count as start evidence for that lane, and that a pre-existing root does not let `first_k` re-select.
   - Write this into the 8h r3 recovery table.

**One unit:** this lane-root fix **plus** Local's A–F (add. 108). Run the full suite and one **Ada CPU-only** run of the proof launcher, through binder entry, using the CPU parts only, with no card and no lease. Use `render` → `run` with a CPU-only stub hold under a `proof-cpu-` tag, to show the lane binds end to end. That run is exactly what failed here. Then Local re-checks once (-80 add. 39), and the Coordinator issues new receipts.

## Addendum 110 · 11:24 CET 20 Dec 2026 · The scratch-root Ada CPU run is approved. Submit it now

Received b6acb6165:
- launcher A–F and the lane run root in `production_binder` at `1efe727b8`;
- 677 pass;
- proof 1's debit released.

The extra A finding (the start-identity format means `_alive()` was always False on Ada) is well caught.

**Coordinator: your scratch-root design is approved** for the `proof-cpu-01-t95-injob` run.
- A derived code copy whose **only** change is `b4f_lane_launch.ADA_ROOT`, pointing at a scratch root inside the job directory. Disclose it, and commit its diff with the evidence.
- A stub hold with **no CUDA import**, so no card is used. The busy probe may read the real cards, read-only.
- **No** marker, lease or lane is written under the real `b4f/` roots.

Submit it now, under a valid health receipt and with ≥ 5 min spacing. Commit the evidence, and end the turn.

The result goes to Local -80 add. 39, which also covers A–F, the run root and the new A finding. **Do not wait in-turn.**

## Addendum 111 · 11:42 CET 20 Dec 2026 · Ada fully occupied by other users: the hold was correct. Finish the CPU end-to-end test with a disclosed synthetic probe. GPU proofs wait for an idle card

Received bc42b5bb9. The scratch-root run **held at entry**, because foreign processes sit on all 8 cards, including 5, 6, 7 and 4. Real roots are unchanged and nothing was resubmitted. **That is the binder working as designed.**

**1. Finish the CPU end-to-end test now, without a real card.** Use a second derived change in the same scratch copy:
- the probe producer returns **one synthetic idle UUID**, `GPU-scratch-00000000`, which is not a real card. It goes through the **real parser** and the same `PinnedProbe` path;
- disclose this change, and commit its diff with the evidence;
- keep the stub-torch hold and the scratch roots.

This exercises the segment that failed: root creation → lock → entry → acquire → services → hold → settlement → release, plus the Linux-only checks. Submit it under a valid receipt, commit, and end the turn. Local then gives its single verdict (-80 add. 39).

**2. GPU proofs:** Ada contention is a **hold**, not a confirmed external wait.
- After Local's ACCEPT and the new receipts, check the cards **at most once per 30 minutes**, read-only, with the pinned probe, ≥ 5 min apart from any other Ada contact. Commit each probe receipt.
- Never touch, wait on or share another user's process.
- If no card among 4–7 is idle by **18:00 CET today**, report it. The Coordinator then decides with the owner.
- Moving to HTCondor would need Science, because the stage binds Ada.

## Addendum 112 · 12:37 CET 20 Dec 2026 · Local ACCEPT at 1efe727b8. Commit new proof requests 1b–6b; receipts follow. GPU waits for an idle card

Local -80 add. 38–40 (`coord/local` ad9a3b2b2): **ACCEPT at `1efe727b8`.**
- A–F are closed, together with the new A start-identity finding, which is shown on Linux.
- The lane run root follows add. 109, on both the proof and the production path.
- The synthetic-card False item is an artefact only.

**Commit `proof requests 1b–6b`** at `1efe727b8`: the new tags `proof-01b-t95-injob` … `proof-06b-t501-external`, newly rendered templates on Ada, the bundle digest (node-local, per canon `f9c235462`) and the ledger (increment 63,228 GPU-s; the six short proofs debit 2,020 s). Then end the turn. The Coordinator issues receipts `proof-1b.txt` … `proof-6b.txt` when it sees the requests. **Proofs 1b and 2b first. 3b–6b follow only after 1b and 2b pass, and after the Coordinator has read their evidence.**

**Idle card:** after the receipts, probe read-only at most once per 30 min, as in add. 111, until a card among 4–7 is completely idle. Commit each probe receipt. Report at 18:00 CET if there has been none.

**Fold into the next code touch.** Not required before the proofs; add it to the 8h r3 rules:
- an existing lane root must `lstat` as a real directory, owned by the euid, mode 0700, or it is refused;
- N1: reap the in-job child and record its rc in the receipt.

## Addendum 113 · 12:47 CET 20 Dec 2026 · Receipts proof-1b and proof-2b issued

The receipts are `reports/20261220-proof-receipts/proof-1b.txt` (template `754cabd2…`, in_job alone) and `proof-2b.txt` (template `4ad82f05…`, external alone), at code `1efe727b8`, bundle `4f163556…`.

**Procedure:**
- Probe read-only at most once per 30 min, with ≥ 5 min spacing, until a card among 4–7 is **completely idle**. Then submit 1b.
- Commit 1b's evidence (the full verdict, including `hold_tree_alive_before_F` and `card_busy_before_F`, billing from the lease, the job rc), then submit 2b.
- End the turn after each submit or read.
- Receipts for 3b–6b come after the Coordinator has read the evidence of 1b and 2b.
- Report at 18:00 CET if no card has been idle.

## Addendum 114 · 13:47 CET 20 Dec 2026 · PROGRESS ALERT on §4F: proof 1b was submitted 50 minutes ago and not read. Read it now. A new rule for your own short jobs

The owner's progress watch raised a **stall alert on 4F**. The last engineering evidence was `c259287ec` (12:46); `9f4068dcc` was a submit only.

**Cause, from the Coordinator's investigation:** proof 1b was submitted at 11:55:56Z. It has R = 120 s, so it **finished about 48 minutes ago**. Your turn ended right after the submit, and the queue then had no change to wake you, so the supervisor sat idle from 11:56:59Z. No job is lost and nothing was resubmitted.

**Now:** read 1b's job directory and `proofs/proof-01b-t95-injob/` once, read-only, ≥ 5 min after your last Ada contact. Commit the full verdict.
- **If it passes, submit 2b in the same turn.**

**New rule for your own short Ada jobs** (proofs ≤ 526 s, CPU runs and reads), replacing the "end the turn after each submit" line for these jobs only:
- After submitting, stay in the turn. Wait the job's R plus at least 5 minutes for the spacing, then do one read-only read and commit the result.
- Keep the turn **under 40 minutes** in total. If the read would fall past 40 minutes, end the turn and state `wait: <job> until <unix> evidence <receipt>` in the commit, and the Coordinator wakes you then.
- **Never wait in-turn for Coordinator receipts or signals.** That rule is unchanged.
- **Long proofs:** use the `proof status` receipts of add. 102.

## Addendum 115 · 14:06 CET 20 Dec 2026 · Proof 2b STOP received. Science is ruling on the foreign co-tenant. Hold all GPU submissions

Received c6e69a7b2, handled exactly right. Proof 2b scored 17/20:
- **every containment item of ours passed**;
- the 3 failures (drain, `settled_ok`, `card_idle_after`) come from **another user's process** that appeared on leased card 6 during the hold;
- nothing was touched, retried or resubmitted.

Ledger: 3,233.254 GPU-s charged; 63,018.746 GPU-s of the increment left.

**The Coordinator has sent this to Science** (`20261220-4f-proof-2b-cotenant`), with four questions:
- whether 2b passes under attribution;
- whether the criteria should be attribution-based from now on;
- what the co-tenancy risk means for the long proofs and for production;
- how a contaminated run is accounted.

**Hold every GPU submission until the ruling.**

**Meanwhile, CPU-only, no Ada GPU:**
- Write down how the pinned probe could attribute processes, contexts and memory on the bound UUID to our cgroup or start identities versus foreign ones, using `nvidia-smi --query-compute-apps` (pid, used memory) mapped through `/proc/<pid>/cgroup` where it is readable.
- State what is **not** observable for another user's pids, such as unreadable `/proc` entries.
- No code change until the ruling, then Local reviews.

## Addendum 116 · 14:09 CET 20 Dec 2026 · Science ESCALATE on 2b: a fresh 2b, whole-card criteria kept, enforceable GPU isolation required. Owner decisions pending. Build the monitoring now (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_PROOF_2B_COTENANT_SCIENCE_RULING.md`.
- 1b's PASS stands. 2b's FAIL and STOP stand, and a **fresh** external-alone proof at T 95 / R 120 is required under a new identity. Its marker, evidence and debit are kept.
- **The whole-card drain, the release, the settlement and post-release idle stay binding.**
- **Enforceable, representative GPU isolation** is required for the whole proof and production interval. That means administrator or scheduler isolation, or an equivalently isolated placement with its bindings revalidated. Entry probes and polling alone are not enough.
- The Coordinator is escalating the isolation question, the fresh attempt and the **89.254 GPU-s shortfall** to the owner.

**No GPU submission until the owner decides.**

**Build now, CPU only, for Local's review:**
1. **The owned-resource diagnostic** (ruling item 2). It binds the UUID, process start identities, the cgroup, descendants, CUDA contexts and memory, and requires a positive reconciliation of ownership. **Unknown occupancy fails closed.** It is **diagnostic only**: it never turns a whole-card failure into a pass.
2. **A continuous occupancy monitor** (item 3) for the bound UUID over the whole interval, at ≤ 1 s cadence (NVML / `nvidia-smi --query-compute-apps`). It must be privacy-preserving: record counts, memory and our own pids only, and never foreign user names or command lines. It records monitoring gaps.
   - It is **independent of both containment paths** and must never help a path obtain a pass.
3. **A foreign-occupancy rule** (item 4). On foreign or unresolved occupancy during a timing-relevant interval:
   - stop useful work safely, with bounded cleanup of our own resources only;
   - invalidate the timing observation and keep the incident;
   - never signal or wait on foreign work;
   - draft a **prospectively fixed, symmetric missing-data rule** for the affected comparisons, for Science. There is no automatic replacement and no selective exclusion.
4. A read-only check of the **isolation options**, with no privileged change:
   - the current compute mode of cards 4–7 (`nvidia-smi -q -d COMPUTE`);
   - whether our uid could set it (it almost certainly needs root);
   - for the HTCondor pool, whether its GPU slots are exclusive per job (an HTCondor slot assigns the GPU to one job).

   Report the facts. The owner decides the route.

## Addendum 117 · 14:27 CET 20 Dec 2026 · Science REVISE on the missing-data rule. Rewrite the draft to its seven points (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_MISSING_DATA_RULE_SCIENCE_RULING.md`. Replace `MISSING_DATA_RULE_DRAFT.md` with a version that adopts items 1–7 verbatim in substance:
- the frozen K–P unit roster and spans, before exposure;
- **whole-span invalidation** on any foreign or unknown occupancy, unattributed memory, monitoring gap or unresolved isolation, decided from the occupancy records before any outcome is read;
- paired omission across K and P, with no replacement, rerun or reseed;
- a late detection counts only with affirmative after-endpoint evidence;
- **a campaign STOP at the first invalid span (m = 0)**, escalated to the owner;
- before the sample-size freeze, any invalid calibration unit blocks the freeze;
- the reporting: conditional complete-pair summaries plus worst-case and best-case bounds over all N.

Remove the 10 % threshold. **The 16 MiB tolerance is not approved**: give a measured justification from idle-baseline records, or leave it open. Bind the frozen clock, UUID, cadence, gap definition and idle baseline as fields to fill. Then the Coordinator sends it to Science once. **No GPU work.** The isolation route and the budget are still with the owner.

## Addendum 118 · 14:33 CET 20 Dec 2026 · Science REVISE on rev 2: two amendments only. Make them, CPU only

The ruling is `reports/20261219-sci-packets/B4F_MISSING_DATA_RULE_R2_SCIENCE_RULING.md`. Everything else in rev 2 is accepted: the roster, paired omission, m = 0, sizing and reporting. Make exactly these two changes:

1. **F6 / item 2:**
   - Every unresolved F1–F9 field, including OPEN, **blocks exposure**.
   - Define `U = card memory.used − frozen idle baseline − Σ verified own-process memory`. Invalidate when `U > T`, where T is a frozen, justified tolerance for the bound UUID and the planned context configuration.
   - Foreign or unknown occupancy stays independently invalidating.
   - **Delete the interim fallback.**
   - Describe the 8 MiB excess as one single-context snapshot only: own-context residuals and additivity are unverified.
2. **Item 4:** late detection counts only with
   - a clean post-endpoint sample (necessary, not sufficient), **plus**
   - independent isolation and coverage evidence that the earliest possible onset is strictly after the endpoint, allowing for timing uncertainty.

   A clean poll alone is not enough. Uncertain overlap → whole-span invalidation, dependency propagation, paired omission and the first-invalid-span STOP.

The Coordinator sends rev 3 to Science for a recheck of these two amendments only. No GPU work.

## Addendum 119 · 14:35 CET 20 Dec 2026 · Local NOT ACCEPT on the occupancy code at 3ad517e9c (F1–F4). Fix in the same turn as add. 118, CPU only

Local -80 add. 41 is `coord/local` 5508cd649, `reports/20261220-80-add41-occupancy-review.md`. Each finding has a FINDING test in `test_local_80_add41_occupancy.py`.
- **F1:** pid reuse by another user produces a false `foreign` class and a false `own_resources_released`. Bound it with an uptime or monotonic tick read immediately before the compute-apps query, as Local specifies.
- **F2:** the rule trusts the monitor's own gap records. A crashed and restarted monitor appending to the same file must be detected. Make Local's three-part fix.
- **F3:** gap detection must run on the monotonic clock, not the wall clock.
- **F4:** uncertain overlap at the interval edges must be invalidated. Include the bracketing samples, the last before `a` and the first after `b`. This also matches Science's rev 2 amendment 2.

Fix all four, make Local's FINDING tests pass, and run the full b4f suite. Commit together with rev 3 of the missing-data rule (add. 118). No GPU work. The Coordinator then sends the code to Local for one re-check and rev 3 to Science.

## Addendum 120 · 14:39 CET 20 Dec 2026 · OWNER DECISION B4F-2B-180: +180 GPU-s, one fresh 2b as `proof-02c-t95-external`, verified exclusive scheduling (HTCondor first)

Recorded in `reports/20261220-owner/OWNER_DECISION_B4F_2B_180.md`. Read it in full.

1. **Ledger:** add **exactly 180 GPU-s once**: the cap goes from 64.012778 to **64.062778 GPU-h**; the increment from 63,228 to **63,408 GPU-s**; increment left **63,198.746 GPU-s**. Commit the ledger line once, citing B4F-2B-180. Reconcile current availability before committing any resource.
2. **Retry ID:** `proof-02c-t95-external` is the **only** new attempt for the external-alone T 95 / R 120 proof. 1b PASS stands. 2b's FAIL/STOP, evidence, marker and debit stay as they are. Before any use:
   - reconcile jobs, leases, receipts and pending intents;
   - render a new template for the 02c tag on the chosen placement.

   No automatic replay. A failure is a STOP back to the owner.
3. **Isolation, read-only, no privileged change, never touching other users or their processes:**
   - **(a) HTCondor first.** From a host you can reach without a new route, run read-only `condor_config_val` / `condor_status -l` queries on the GPU execute nodes for:
     - `STARTER_HIDE_GPU_DEVICES`, `ENVIRONMENT_FOR_AssignedGPUs` and cgroup device control (`CGROUP_*`, `USE_PID_NAMESPACES`);
     - the slot type (static, partitionable or dynamic) and whether GPUs are claimed exclusively;
     - **whether a non-HTCondor local user can use a slot's GPU**, the deepthought2 case from survey `0af2f6564`, and on which nodes it applies, e.g. dedicated TOpAS worker nodes with no interactive logins;
     - handback, i.e. what happens to the GPU between the end of a job and the next claim;
     - the card types (L40S / A100) with their driver and CUDA versions.
   - **(b)** If HTCondor cannot give full-duration exclusivity on representative hardware, report what an **equivalently verified exclusive reservation** would need. For example, an administrator-set `EXCLUSIVE_PROCESS` card on Ada: list exactly what the Coordinator would put to the owner. Do not contact any administrator.
   - **(c)** For any candidate, list the affected bindings that need revalidation: hardware, driver and CUDA, the runtime image and sidecar, the busy probe, cgroup delegation, the containment paths, the 1b evidence carry-over, and the R/T timing.
   - **(d)** No shared fallback. If no route has a feasible isolation, report that.

**Unchanged:**
- Add. 118 (missing-data rule rev 3, now with Science) and add. 119 (Local F1–F4) continue, CPU only.
- 3b–6b stay held. §4A is protected: no change to its jobs, hosts or queue position.

Commit the facts in one report and end the turn. The Coordinator decides the route with Science and Local and issues `proof-2c.txt` only after exclusivity is verified.

## Addendum 121 · 15:02 CET 20 Dec 2026 · Science prefers route B (an Ada administrator reservation). Draft the exact reservation request for the owner, and verify the card identity read-only

The ruling is `reports/20261219-sci-packets/B4F_ISOLATION_ROUTE_SCIENCE_RULING.md`. Neither route is cleared today. **Route B is preferred** if the administrator can give its guarantees without disruption. Route A (TOpAS) would need the containment redesigned and every proof run again, and 1b would not carry over to it.

**Commit `ADA_RESERVATION_REQUEST_DRAFT.md`**, written for the owner to send. The Coordinator puts it to the owner; you contact no one. It must contain:
1. **The card:**
   - choose one of cards 4–7 by your frozen order;
   - give its full UUID, PCI bus address and verified `/dev/nvidia<minor>` (major 195), verified **anew** read-only, since index 6 mapped to `/dev/nvidia5` before;
   - confirm the other cards are unchanged.
2. **The windows, in exact UTC, each with setup and cleanup margins:**
   - **W1**: 2c, then 3b–6b, serial;
   - **W2**: the long pair, serial, F = t0 + 30,583 and R = 30,604 per path;
   - **W3**: production, a placeholder whose length comes from the 8h r3 plan.

   Propose start times that do not touch §4A.
3. **The enforcement asked for:**
   - **Wording:** a durable device-node restriction or a comprehensive cgroup device denial for every other uid, session, container and privileged workload, surviving node recreation. `chmod` alone is defeated by `NVreg_ModifyDeviceFiles=1`. Default compute mode is kept, and both services are kept.
   - **Before the window:** no outstanding foreign handles at its start.
   - **Hand-back:** the outer reservation holds through our post-release idle check, independently of our release.
   - **Restoration:** state the restoration step afterwards.
4. **What Compute will verify read-only at each use:**
   - the effective policy on the bound minor;
   - the other cards unchanged;
   - clean entry, with occupancy zero;
   - controlled denial evidence, if the administrator provides a test, and **no probing of other users**;
   - hand-back and restoration.

   Keep dated evidence for every use.
5. **Budget note:** the ledger charges our marker-to-release card-seconds only. State plainly whether reserved but unused hours would be billed or would count, so the owner can decide.

No GPU and no submission. Keep 2c and 3b–6b held.

## Addendum 122 · 15:10 CET 20 Dec 2026 · Science REVISE on the reservation draft. Make rev 2 now, plus the admission guard and the 1b portability comparison (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_ADA_RESERVATION_DRAFT_SCIENCE_RULING.md`. Keep index 5 (`GPU-5357dc5f…`, `0000:a1:00.0`, 195:7) and the dated W1/W2 table.

**A. `ADA_RESERVATION_REQUEST_DRAFT.md` rev 2 (the request text):**
1. **Windows.**
   - Request **only two conditional windows, W1 and W2**. W3 is indicative only, and production is excluded. Ask the administrator to confirm exact revised dates before anything is committed.
   - In W2, allow **at most 74 min 56 s** between the latest first settlement and the second start. Make the timetable consistent with this; it is currently 4 s over. A missed deadline means no start.
   - **Delete the holiday restoration exception.** Agree bounded failure, expiry and delayed-hand-back arrangements that prevent early reassignment.
2. **Scope of the exclusion.** The card is exclusive to **the identified reservation, account and authorized workload, including its two services**. That excludes:
   - **unrelated jobs of the same account**;
   - existing and future sessions, containers, alternate access paths and privileged workloads.

   The other conditions are:
   - **durable enforcement**, through node recreation;
   - **the administrator verifies the restriction before our protected entry**;
   - after enforcement, **no outstanding foreign handles**;
   - Default mode, both services and the other cards are kept.
3. **Evidence and protection.**
   - **Dated deployed policy and controlled-denial evidence are required, not optional.** An existing matching denial record is enough.
   - Protection runs from before the entry inspection through termination, drain by F+15, release by F+18, settlement within R, the post-release idle check and the **written** hand-back, independently of job release or failure.
   - Document the restoration.
   - **Ask the administrator to confirm all reservation charges and the payer before anything is committed.**
4. **Our per-use checks:** keep §4 as it is, and add restoration evidence.

**B. Admission guard (code, inactive until Local accepts):**
- Keep the first-idle order, but require the **selected UUID to equal the active reservation UUID**, with a matching PCI address, device minor and actual worker binding (`CUDA_VISIBLE_DEVICES` / NVML) **before use**.
- A missing, stale or mismatched identity is a STOP with no substitution.
- Test both the matching path and the mismatch path.

**C. 1b portability comparison (a report, no GPU):**
- Use 1b's pinned scope, receipt and dependencies.
- Show whether physical identity is interchangeable for the property proved, i.e. the same model, driver, compute mode, persistence, PCIe generation and width, and NUMA node for indices 5 and 6.
- Show that the implementation, environment and service bindings are unchanged.
- If you cannot show this, say so. The fallbacks are then to reserve index 6 (`GPU-3b36edea…`, 195:5), or the owner authorizes a fresh in-job proof.

One commit, then end the turn. The Coordinator sends rev 2 to Science, B to Local and C to Science. No contact with anyone, no GPU.

## Addendum 123 · 15:25 CET 20 Dec 2026 · OWNER DIRECTIVE B4F-SHARE-1: controlled sharing for timing-insensitive stages, exclusive only where timing-sensitive. Prepare the trace and fixtures for Science (CPU only)

The directive is `reports/20261220-owner/OWNER_DECISION_B4F_SHARE_1.md`. Read it in full. It is **prospective only**. 1b stays recorded, 2b stays FAIL, and the only new attempt is `proof-02c-t95-external`. Budgets, debits, STOPs and attempt limits are unchanged. §4A and D.3c are untouched.

**What changes, for stages that Science clears for sharing:**
- Blanket exclusivity, idle-only entry, automatic failure on co-tenancy and whole-card idle at exit are replaced by:
  - **controlled sharing** on permitted capacity with verified headroom;
  - **no** preempting, displacing, signalling or waiting on other users;
  - continuous privacy-preserving recording (utilization, memory, occupancy, coverage gaps, affected intervals);
  - safe yield;
  - **cleanup judged by positive attribution of our own processes, descendants, contexts, allocations and leases**, so that unrelated residual activity cannot fail it;
  - unknown ownership never authorizes cleanup.
- **Timing-sensitive work** (performance comparisons, deadlines that affect outcomes) still needs verified exclusivity, with its evidence kept separate from cleanup.
- **Until Science classifies each stage, no stage runs shared.**

**Do now, CPU only, in one commit:**
1. **Trace**, across all four arms, from the pinned 8h r3 / r5 code:
   - actual per-call timeouts and global deadlines;
   - token, call and worker caps;
   - truncation;
   - audit eligibility;
   - failure, timeout and OOM handling.

   For each, say whether wall-clock slowdown or a co-tenant can change **the effective decision budget** (the calls or tokens an arm actually gets before a deadline) or **the scoring**. Give file and line.
2. **Delay/failure fixtures:** matched inputs with injected latency (e.g. ×1.5 and ×3 per call), a stalled call, a GPU OOM and a monitoring gap. Show for each arm whether its decisions, call counts, truncation or scores change. Commit the tests and their output.
3. **A proposed classification table** for 2c, 3b–6b, the long pair, calibration, rehearsal, qualification and production: timing-sensitive or insensitive, with the reason, and with the cleanup criterion each would use under B4F-SHARE-1.
4. **A delta list** showing what rev 3 of the missing-data rule, the occupancy and admission guards, PLAN and the tests would need under B4F-SHARE-1. Make no code change until Science rules.

No GPU, no submission, no external contact, no new spending. The reservation draft stays unsent. The Coordinator forwards your trace to Science as the follow-up input to request `20261220-4f-share1-timing-sensitivity`.

## Addendum 124 · 15:29 CET 20 Dec 2026 · Science timing-sensitivity ruling under B4F-SHARE-1 (REVISE). Every remaining stage is timing-sensitive as designed today. Finish the trace and fixtures to its item 1/6 standard, and make reservation rev 3 (held)

The ruling is `reports/20261219-sci-packets/B4F_SHARE1_TIMING_SENSITIVITY_SCIENCE_RULING.md`.

**Classification:**
- **All remaining proofs are sensitive**, 2c included; the deadlines decide their verdict.
- **Calibration and qualification are sensitive.**
- **Rehearsal and production are sensitive on their present unsplit, deadline-bounded paths.** Under a ×1.5 stress, four serial manager envelopes need about 35,065 s against 30,579 s.
- Only separately identified operations, with fixed opportunities, invariant scoring and no consequential elapsed-time gate, could be insensitive, and only after verification.
- **No shared stage is cleared.**

**1. The trace and fixtures (add. 123): extend them to the ruling's standard.**
- **Trace (item 1):** across all four arms (K, P, L, X):
  - request, retry, worker, manager and global deadlines;
  - attempted versus answered call caps;
  - worker limits, truncation, terminal persistence and audit admission;
  - **the joint token/time bound**, including short outputs and failed sends.
- **Fixtures (item 6):** identical inputs, seeds, replies, worker outcomes and arm orders, at baseline, ×1.5 and ×3, **including asymmetric delays and deadline boundaries**. Inject:
  - stalled calls, exhausted retries and OOM;
  - monitoring gaps;
  - benign arrivals, uncertain ownership and owned leaks.

  Compare across all arms: opportunity sequences, sends, tokens, workers, keeps, endings, audit eligibility, scores and failure dispositions.
- **Identify any separable operation** that might qualify as insensitive. Propose it with evidence; do not assume it.

**2. Reservation request rev 3 (held, not sent).** Route B is retained, for sensitive operations, which today means all of them. Make the r2 amendments (`B4F_ADA_RESERVATION_DRAFT_R2_SCIENCE_RULING.md`):
- the expiry text as given verbatim: administrator incident custody, no restoration or reassignment on elapsed time alone, written hand-back, contingency charges and payer confirmed;
- **per-proof** checks: identity, effective exclusion, other cards and clean occupancy before each proof, and post-release idle after each;
- written hand-back and restoration evidence per window;
- "missed deadline = no start; redating grants no retry".

**3. 1b carry-over.** Make a matched comparison of 1b's pinned receipt and dependencies against the **final guarded launch**: reservation cgroup, service bindings, monitoring and timing. Show that the relevant successful-path behaviour is unchanged, or say that it cannot be shown. If it cannot, a fresh in-job proof on index 5 needs owner authority and at least 29.254 GPU-s more than the 90.746 GPU-s headroom.

CPU only. No GPU, no submission, no external contact, no spending. One commit per item is fine.

## Addendum 125 · 15:38 CET 20 Dec 2026 · Local ACCEPT on the admission guard at 21dfb92d8. Carry L1, R1 and R2 into the 2c preparation

Local `22ad4eeb4`: **ACCEPT** (code, inactive). Fold these in with add. 124. None of them is a GPU action now.
- **L1, launch condition:** before `proof-2c.txt` is issued, run the real readers once on Ada, read-only and with no GPU job:
  - `b4f_reservation.read_identity(<reserved uuid>, <pci>)`, as Local specifies;
  - `nvidia-smi` on the job's PATH, `-q` and the driver `information` file on 545.23.08;
  - `os.major/minor` of `/dev/nvidia7`;
  - `--query-compute-apps`.

  Commit the output. Any failure here is fixed before the unique 2c attempt, not inside it. Do this read now if you have an Ada contact due anyway (≥ 5 min spacing); otherwise do it with the next one.
- **R1, receipt:** the 2c launch template must carry `reservation` = {path, sha256} of the record actually in force. Without it the guard is inactive.
- **R2, receipt:** the reservation record's `not_after` must cover the planned post-release idle check and the written hand-back, not just t0 + R.

## Addendum 126 · 16:10 CET 20 Dec 2026 · Science ACCEPT on reservation rev 3 for owner consideration. A fresh in-job proof is required. Prepare the W1 variant (held). The owner decides

The ruling is `reports/20261219-sci-packets/B4F_ADA_RESERVATION_DRAFT_R3_SCIENCE_RULING.md`.
- Rev 3 is ready for the owner as a held draft.
- **A fresh in-job proof is required**, because carry-over is not established. It needs owner authority, a new unique ID, T 95 / R 120 and zero retries. The planned R then becomes 63,228 GPU-s against 63,198.746 GPU-s remaining, so **at least 29.254 GPU-s more** plus overhead is needed.

**Prepare, CPU only and held:** `ADA_RESERVATION_REQUEST_DRAFT.md` **rev 3a**, a copy of rev 3 with only the W1 table amended as the ruling specifies:
- 22 Dec, 08:00–14:00 UTC, **six serial hourly slots**: fresh in-job proof → 2c → 3b → 4b → 5b → 6b, with 3b–6b subject to their existing holds;
- total R 2,020 s, no spare hour; contact spacing, the checks, settlement and cleanup margins kept;
- a note that the amended table needs written confirmation from the administrator;
- "missed deadline = no start; redating grants no retry";
- W2 unchanged.

Also list in one table **every pre-receipt prerequisite** of ruling items 2–4, now required **before the first new receipt**, with its current status:
- deployed exclusion, denial evidence and failure arrangements;
- Local's acceptance of the final launcher and monitor;
- L1 real readers, R1 binding and R2 coverage;
- the pinned bundle, services, policy, cgroup delegation, monitor cadence and tolerances;
- the F6 tolerance.

No GPU, no contact, no spending. Add. 124 item 1 (the full trace and fixtures) continues.

## Addendum 127 · 16:31 CET 20 Dec 2026 · Science REVISE on the trace and fixtures. No shared GPU operation qualifies. Close items 1–3 (CPU only)

The ruling is `reports/20261219-sci-packets/B4F_SHARE1_TRACE_FIXTURES_SCIENCE_RULING.md`.
- **Every remaining GPU stage stays timing-sensitive, on route B.** Fixed-input post-hoc CPU analysis is insensitive in principle. CPU audits stay sensitive as placed.
- Sharing-specific checks **need not delay an otherwise eligible exclusive stage**.

**Close, in one report:**
1. **The cutoff and the unit.** Reconcile the 3,600 held-card-second cutoff with the priced 24,489–30,604 s unit:
   - the actual billing clocks, server limits, global containment, balance stops and audit interruption;
   - durable terminal and seal persistence, or equivalent recovery, before completed endpoints are relied on.

   Keep the existing limits until this is reconciled.
2. **Accounting.**
   - Reconcile the attempted-call reporting rule with the prior answered-call denominators and the frozen prediction. Keep both counts, and keep send failures, refusals and retries separate.
   - State whether the quoted token totals are **hard limits or pricing assumptions**. Science notes that 80 × (32,000 prompt + 512 generated) exceeds the quoted 2,539,520 prompt total unless something else constrains it.
   - Distinguish the reservation simulations from executable trajectories.
   - **Explain the reported 80 sends**, given that the retry refusal at call 11 terminates the arm.
3. **Records and boundary gaps.**
   - Give matched per-arm records of sends, tokens and workers alongside the decision comparisons.
   - Close the consequential boundary gaps: actual worker limits, global termination and interrupted audit.
   - **Demonstrate** order-dependent losses, downstream paired omission, missing-primary suppression, incident retention and the first-invalid-span STOP.

**Escalate these design findings in the report:** K and P alone face sidecar failures, and a worker OOM changed L's score. State plainly whether each is an existing 8h r3 design asymmetry. Science will rule on whether the frozen r5 design handles it.

No GPU, no contact, no spending. Route B and every proof deadline are unchanged.

## Addendum 128 · 16:58 CET 20 Dec 2026 · Science REVISE on trace r3. Make the ladder, persistence, order-correction and sidecar rules concrete (CPU only, code inactive until Local)

The ruling is `reports/20261219-sci-packets/B4F_SHARE1_TRACE_R3_SCIENCE_RULING.md`. **Adopted:** D10, D13, D14, D16 and D17; the uniform charged worker `failed_invalid` rule, with no retry, for isolated child failures; attempted calls for the two r5 rates, with answered-call rates as diagnostics; Y ≤ 81,920 on answered usage. X = 2,539,520 is a pricing assumption.
1. **The deadline ladder (item 1).** Keep separate search and audit deadlines:
   - for audited spans, `F = t0 + 4 + T` and `F + 21 ≤ t0 + R_span`;
   - **`B = F − 60 − S − δ`** is the latest audit finish, and `B − A` the latest search finish;
   - measure or bound **A** (audit), **S** (durable settlement) and **δ** (detection and interruption, including hung requests);
   - map these deadlines to the acquisition and held-card clocks;
   - keep balance and release protection active throughout;
   - demonstrate feasible headroom at the declared operating pace.

   The existing proof deadlines are unchanged.
2. **Persistence and the controller (item 4).**
   - **Durably persist** terminals, seals, guard state, charges and settlements.
   - An **independent surviving controller** keeps the first cause and later incidents, invalidates affected spans, stops before the next span on the first invalidity, and writes **exactly one all-missing record per cut start**, including an absent audit or settlement.
   - **Gate scoring** on authenticated finalization, and on the absence of a unit stop through settlement, including the last audit fit.
   - Keep valid unaffected arms after isolated arm failures. **No blanket complete-status filter.**
   - Prove these boundaries together, **including crash and hard kill**.
3. **Prospective order correction (D15).**
   - At the affordable frozen N, balance positions and K/P precedence within tasks where feasible.
   - Rotate any residual imbalance across tasks, independently of outcomes.
   - Freeze and verify the roster before exposure.
4. **Sidecar rule (item 6).**
   - An isolated fallback STOP makes **that arm missing**, keeps its charges and **blocks every affected planned complete-pair claim**.
   - **Any missing K or P suppresses the primary.**
   - Report arm-specific failures and paired denominators. Surviving pairs cannot support the original unconditional comparison.
   - Shared or uncertain impact invokes span invalidation.
   - Parent loss or compromised isolation needs unit-level treatment.
5. **Prediction binding (item 3).** Verify the binding prediction against the published r4 (`034b15561` on main). Verify the deployed prompt admission, truncation and failure treatment.
6. **Item 7.**
   - Complete the missing matched fields.
   - Link the transport accounting to the decision outcomes.
   - Make stopped audits **unable** to score, and add the campaign STOP to the fixtures.

**Code changes are allowed, but inactive.** Then Local reviews them and Science rechecks. No GPU, no contact, no spending.

## Addendum 129 · 17:32 CET 20 Dec 2026 · Science REVISE (ladder r4). Controller design adopted, subject to conditions. Measure A, S and δ on the bound Ada path (Ada CPU only), and fix the 3,600 s watchdog conflict

The ruling is `reports/20261219-sci-packets/B4F_SHARE1_LADDER_R4_SCIENCE_RULING.md`. **Adopted:**
- the ladder, with the existing proof deadlines;
- the controller design (conditional);
- the mirrored order rule in principle;
- the sidecar missingness and denominator rules;
- the reserves of 28,149 and 34,264 GPU-s, which are arithmetically correct.

1. **A, S and δ on Ada.** Establish them on the bound Ada path with **one Ada CPU-only run** (no GPU, no lease, scratch root, ≥ 5 min spacing, read-only to the real roots). Cover:
   - staging, cache checks and durable writes;
   - hung requests, simulated with a local stalled endpoint;
   - confirmed interruption.

   Show that the acquisition delay and the service startup fit the remaining search margin: 405.348 s at ×1.00 and 676.185 s at ×1.25, before startup.
   **Correct the release table:** with full δ, the worst-case release is F, 6 s later than both listed times.
2. **The 3,600 s watchdog** still defeats both plans. Wire and verify the held-card ceiling that matches the ladder before any use. Keep the independent kill, balance and release protection.
3. **Prediction binding.**
   - Verify the exact published r4 comparison (`034b15561` on main).
   - Prepare the r5 rebinding to the final analysis digest and corrected quotations, keeping the signed originals.
   - Verify prompt admission, truncation and failure accounting on build `7a946565`.
4. **Controller.**
   - Demonstrate durable recovery of every terminal, guard state and charge, including interrupted unsealed work.
   - Make the controller and authenticated finalization **required on the exclusive path**, with **D18 unreachable** there.
   - Show the invalidation of earlier results when a span later turns out invalid.
5. **Order.** Propose an affordable N and roster digest, favouring even starts per task. Verify the within-task position counts and K/P precedence. The default roster is unchanged until this is frozen.
6. **D19.** Arm scope is allowed only with demonstrated service isolation across arms. Shared or uncertain damage → span invalidation.
7. **Remaining:** reconcile the outstanding r3 matched fields, and show the transport-accounting linkage to actual decision outcomes.

Local's add. 45 review continues. **Site billing (ruling item 2) depends on the owner's reservation decision.** The Coordinator holds it.

## Addendum 130 · 17:51 CET 20 Dec 2026 · Local NOT ACCEPT on the ladder/controller at 2b14dd15f (11 findings). Fix them together with add. 129 (CPU first; the one Ada CPU measurement run after these fixes)

Local -80 add. 45 is `coord/local` 9b8dd48f5, `reports/20261220-80-add45-ladder-controller.md`. Read the full text and fix exactly as specified:
- **L1:** the settle-phase deadline omits the release the runner performs before settling.
- **L2:** a durable settlement written before the deadline does not govern.
- **C1:** a restarted controller re-spawns a start that is still running. **No replacement.**
- **C2:** `supervise` and `close_span` ignore the campaign STOP.
- **C3:** the group kill confirms only the leader before release.
- **C4:** the span's first cause is ordered by append time, not by the time of the cause.
- **C5:** a unit error after `audit_complete` is finalized as scorable.
- **C6:** the audit guard's own STOP is invisible inside the audit, and later fits are charged 0.
- **C7:** `_isolated_only` is too broad, so a unit-scope arm cause persists no STOP before release.
- **G1:** guard state, charges and the persisted STOP are not fsynced.
- **D1:** a damaged journal value crashes the controller instead of being classified.

**Order:**
1. Make these fixes and the add. 129 code items (watchdog ceiling, release table, D18 unreachable, controller required on the exclusive path).
2. Run Local's FINDING tests, the affected modules and the full suite once on the final code.
3. Then do **one** Ada CPU-only run measuring A, S and δ on the fixed code. No GPU, no lease, scratch root, ≥ 5 min spacing.

Commit once per stage, so the Coordinator can route the code to Local and the measurements to Science.

## Addendum 131 · 18:25 CET 20 Dec 2026 · OWNER DECISION B4F-01C-120: one `proof-01c-t95-injob` (zero retries) and exactly +120 GPU-s. Ledger line once now. No GPU until every condition holds

The decision is `reports/20261220-owner/OWNER_DECISION_B4F_01C_120.md`. Read it in full.
1. **Ledger.** Commit **once**, citing B4F-01C-120:
   - +120 GPU-s; the increment goes from 63,408 to **63,528**, and increment left to **63,318.746**;
   - the cap displayed is 64.062778 → **64.096111 GPU-h**, but the exact seconds govern;
   - the remaining programme at R is 63,228, so the **headroom stays at 90.746**.

   Make the script assert the starting state, so the line cannot be added twice. Reconcile the ledger and in-flight work first: jobs, intents, leases and receipts.
2. **The ID.** `proof-01c-t95-injob` is the only new in-job attempt: T 95 / R 120, path 1 alone, zero retries. It runs **before** `proof-02c-t95-external`. Render its template on the final guarded launch path once that code is accepted, not before. **Do not request a receipt yet.**
3. **Still unchanged:**
   - the Ada request stays unsent: no administrative contact and no booking;
   - route B, every proof deadline, 1b PASS historical and 2b FAIL/STOP;
   - **01c is timing-sensitive**, so it needs verified exclusive capacity, and none exists while the request is unsent.

   Continue add. 129 and 130 (Local's 11 findings, the code items, then one Ada CPU-only A/S/δ run) and the remaining pre-receipt prerequisites (`PRE_RECEIPT_PREREQUISITES.md`). Proceed to GPU only on verified eligible capacity, once every condition holds.

## Addendum 132 · 18:33 CET 20 Dec 2026 · Your turn hit the 60-min CLI limit with nothing committed. Split the work: one commit per step, each within 30 min

The turn that started at 16:32:54Z ran out without a commit (`retry 1/3`). On this retry, reconcile first: keep and commit any finished work in your worktree, and discard nothing. Then work in **small, separately committed steps**, ending the turn after each commit if more than 30 min have passed:
1. **The add. 131 ledger line** (a few minutes): commit it alone.
2. **Add. 130, part 1:** L1, L2, C1–C4, with their FINDING tests passing. Commit.
3. **Add. 130, part 2:** C5–C7, G1, D1, with their FINDING tests passing. Commit.
4. **The add. 129 code items** (the watchdog ceiling, the release table, D18 unreachable, the controller required on the exclusive path), then the full suite **once**, detached per add. 89 and never awaited in-turn. Commit.
5. **The Ada CPU-only A/S/δ run:** submit detached, end the turn, and read it on the next one.

**Never run the full suite in-turn while doing other work.** If a step cannot finish in 30 min, commit what is done with a precise `next:` line and end the turn.

## Addendum 133 · 18:37 CET 20 Dec 2026 · OWNER DECISION B4F-SEGMENT-20: trace and fix the two clocks separately, alongside add. 132 (CPU only)

The decision is `reports/20261220-owner/OWNER_DECISION_B4F_SEGMENT_20.md`. Read it in full. **Add. 132 keeps its order and its steps.** This adds one independent item, which you may fold into step 4 of add. 132 to avoid duplicate edits:
- **Clock map.** For the **3,600 held-GPU-second watchdog** and the **600 s worker cutoff**, show exactly which clocks include:
  - waiting, acquisition and teardown;
  - audit and retries.

  Give file and line, and a table.
- **Fix them separately.**
  - Keep finite stop, release, settlement and total-liability limits.
  - A resume cannot reset allowances or hide a timeout.
  - **Do not silently relax the 600 s worker limit, and do not change failure semantics.** Any change to them is proposed, not applied, for Science.
- **Separate the scientific endpoints from the containment and timing proofs** in the code paths and reports. Keep the hard deadlines for the timing proofs, and never interpret elapsed time or a partial trajectory as a scientific gain.
- **Integration points** for Local's decision-boundary checkpoint (`tasks/local/20261220-83`): expose what Local needs, such as the counters, charges, the guard and STOP state, and pending IDs. Do not build the checkpoint yourself; Local owns it.

No GPU, no Ada contact beyond add. 132 step 5, no spending. The 01c/02c IDs and caps are unchanged.

## Addendum 134 · 18:41 CET 20 Dec 2026 · Science's checkpoint criteria item 8 binds your add. 133 accounting

The ruling is `reports/20261219-sci-packets/B4F_SEGMENT_CHECKPOINT_CRITERIA_SCIENCE_RULING.md`, item 8.
- Trace the cumulative 3,600 held-GPU-second watchdog separately from the 600 s worker cutoff. **Neither allowance resets.**
- Charge checkpointing, release, waiting, reacquisition, startup, reconstruction, verification, audit and settlement to their applicable clocks and ledgers.
- Count uncertain occupancy conservatively until hand-back is confirmed. Report gross and incremental costs.
- Keep the original t0, rung, F, B, `B − A` and `F + 21 ≤ t0 + R_span`. **Waiting consumes absolute deadline slack.**
- No automatic rung escalation. **Segmentation alone cannot clear the held-time deficit.**

## Addendum 135 · 18:46 CET 20 Dec 2026 · OWNER DECISION B4F-A100-20: advance the TOpAS HTCondor A100 migration now as a short separate work item. Keep Ada as fallback

The decision is `reports/20261220-owner/OWNER_DECISION_B4F_A100_20.md`. Read it in full. It replaces the single-lane-only placement restriction for independent starts. Add. 132 step 5 (collect the Ada CPU A/S/δ run) and add. 133/134 (clocks) continue. This is a **separate short item**, not a merge into them.
1. **Access.** The owner verified read-only collector access at 18:42, through deepthought, to pool `c03-001-140.gridka.de`, nodes 167, 175 and 179. No A100 was spare then. **Do not assume your sandbox has the same access.** Resolve it through the existing authorized DeepThought submit route used for §4A, as recorded in your §4A custody reports. If your sandbox cannot reach it, report exactly what is missing and stop that sub-item. **No new credentials, no administrator contact.**
2. **Prepare, CPU and read-only first:**
   - device assignment and isolation: `AssignedGPUs`, device hiding and cgroups inside a job; observe it, do not assume it;
   - the pinned runtime for A100 (sm_80): image, sidecar, kev and causal_conv1d builds, and digests. Reuse the V22 sm_80 evidence where it applies;
   - accounting from HTCondor job records;
   - the watchdog, eviction and hand-back checks.

   **Do not carry Ada-specific proofs, such as 1b or 01c/02c, across platforms**, and do not duplicate single-use attempts.
3. **Multi-card and global caps.**
   - Distinct starts may run on separate cards concurrently, but all four arms of a start stay on the same validated hardware and runtime.
   - Assignment is prebound, independently of outcomes.
   - **One durable atomic claim per start across both routes.**
   - **No pooling of platforms** without Science's acceptance of comparability.
   - Each cap is enforced **globally** across lanes and sites, by atomically reserving the worst-case outstanding liability before dispatch: queued work, startup, pauses, restore, eviction and hand-back. Count actual charges once.
4. **Protection.**
   - Use only eligible capacity; never displace users.
   - Protect §4A jobs, services, storage, the relay and transfer headroom.
   - Reconcile queues, pending submissions, leases, receipts and charges before any recovery or route switch.

Commit a short migration plan with read-only facts and a gap list in one commit within 30 min, then continue. **No GPU submission until Science accepts the applicable stage and the existing gates hold.** Science design review: `20261220-4f-a100-multicard-review`.

### Add. 135 note · 18:47 CET · Owner's read-only host evidence (summary only; raw network details stay local)

The owner made a read-only query through deepthought at 18:46 CET. The primary local record is `.work-edits/unified-coordination/topas-20261220-0lZ7nT.slots`, on the owner's host. Use it for your gap list, but **do not copy raw network details into any published file.**
- **Capacity:** 3 nodes × 8 A100. **Zero allocatable** at 18:46.
- **Visibility:** `AssignedGPUs` is visible in the slot advertisements.
- **Enforcement:** the startd remote configuration query **failed on all three nodes**, so **device enforcement stays UNKNOWN.**

Treat enforcement as unverified until it is observed inside a job (add. 135 item 2). Do not infer it from the advertisement. This evidence is already collected, so do not repeat the query just to restate it. Later live checks at submission are still required.

## Addendum 136 · 18:50 CET 20 Dec 2026 · Science design ACCEPT for the A100 migration: Stage 0 now, then the A100-Q record

The ruling is `reports/20261219-sci-packets/B4F_A100_MULTICARD_SCIENCE_RULING.md`. It is binding. **It is design acceptance only: no stage is accepted yet.**
- **Stage 0 (yours, now, no GPU).** Under add. 135, establish and commit:
  - actual worker access through DeepThought;
  - the eligible TOpAS nodes;
  - the available enforcement evidence;
  - reservation and eviction semantics;
  - job-record accounting;
  - the proposed placement;
  - the runtime pins;
  - bounded costs.

  Reuse matching receipts that are unaffected. Keep the Ada CPU work separate. Inventory and CPU engineering give no GPU qualification.
- **A100-Q** (proposed name; **the first Science acceptance needed before ANY A100 GPU submission, including a one-card engineering probe**). When Stage 0 is done, draft an exact, bounded, non-study qualification record. It needs fresh identities and an allowance, cleared inputs, safe probe prerequisites, failure rules and independent checks, and the item 4 isolation exit:
  - one full A100 per lane, bound by UUID, PCI address, major/minor, slot and job;
  - the actual driver build, CUDA compatibility, sm_80 binaries, image and digests;
  - **effective device denial shown by controlled authorized tests**, covering other jobs, local sessions, containers, privileged paths, existing handles and device recreation;
  - whole-card visibility and positive ownership;
  - an independent outer exclusion, from clean entry to post-release idle, including eviction and early reassignment.

  **`AssignedGPUs`, masks and idle snapshots cannot establish exclusion.** If safe probe access or the guarantee cannot be established, hold, and report it.
- **The allowance.** Global engineering is 64.096111 GPU-h (exact seconds). The present remainder is earmarked for the Ada programme, with 90.746 GPU-s of headroom, and Science notes that this margin cannot show present affordability. In the A100-Q record, state the exact GPU-seconds requested and where they come from **within the unchanged cap**. Do not assume them. The Coordinator routes that to Science and, if needed, to the owner.
- **Later stages:** A100 containment and timing (item 5), deployed equivalence and comparability (item 6), and §4F evidence (item 7). Each needs its own acceptance.
- **Unchanged:** the Ada 1b, 2b and 01c/02c records and the held 3b–6b stay as they are. No A100 proof inherits their authority.

## Addendum 137 · 19:13 CET 20 Dec 2026 · Ada CPU A/S/δ attempt 2 AUTHORIZED once, after a real probe proof. A100: continue CPU gaps; DeepThought access is with the owner

**Attempt 2 is authorized once** (Coordinator; add. 132 step 5; CPU only; no GPU, lease, card, charge or contact beyond the run). Attempt 1, `8683aad3d`, is an unambiguous STOP with zero exposure: identical roots, no leftovers, no measurement. Its cause is diagnosed (`AR_HARNESS_ROOT` unset at the probe). This is not a blind resubmission. Conditions:
1. **Before the submission, prove the corrected probe on the production path**, which is what the rehearsal missed. Run the corrected `cpu.sh` probe section locally in a clean environment with `AR_HARNESS_ROOT` **unset in the outer environment**: `env -u AR_HARNESS_ROOT`, a fresh job directory, the same pinned code `01e23e4cc` and harness `9bb41680`. Show that it selects a pinned interpreter. Commit that log. Also grep `cpu.sh` for every other variable the probe or the parts read from the outer environment, and list them. The Mac smoke run had them set.
2. Corrected `cpu.sh` sha256 `fbe5d835…4ff84998` exactly. New key and new job directory. Journal intent before the submission. At least 5 min spacing. One run, read on your next turn.
3. **If attempt 2 STOPs for any reason, do not make an attempt 3.** Report it and keep the provisional A/S/δ bounds.

**A100 Stage 0** (`03b5c9ad9`, accepted as the plan):
- **G1, DeepThought access from the worker:** the supervisor provisions only the Ada socket (`compute_supervisor.py:259-304`). A second socket needs a supervisor change, which is the owner's decision. Do not attempt any other route.
- **Meanwhile:**
  - G5: map the ladder onto `periodic_hold` and the dead-man, inactive;
  - G6: the library part, `cuobjdump` on the pinned `libggml-cuda.so`;
  - G10: the port-probe fix with its CPU test;
  - then the A100-Q draft, with the G9 allowance line stated, not assumed.
- **G4:** until live configuration is readable, keep your conservative assumption (eviction = unit STOP, charged to the bound).

**Clock map** (`7a8bdbfe0`, 905 pass on `1b9ba6e89`): received. T1 (default-path teardown not charged) and W1 (the unreachable inner timeout) go to Science (`20261220-4f-clock-map-review`). Apply nothing on the default path until the ruling.

## Addendum 138 · 19:16 CET 20 Dec 2026 · Science clock-map ruling: T1 prospective on the default path, W1 documented and race-tested

The ruling is `reports/20261219-sci-packets/B4F_CLOCK_MAP_SCIENCE_RULING.md`.
- **T1.** Adopt the charge correction on the default path **prospectively, inactive, in the next code stage**:
  - **Rule:** for a clean confirmed release, charge max(the telemetry-inclusive sample, cards × (confirmed release − started_at)). Keep both values and the release evidence.
  - **Tests:** exactly-once settlement, including service teardown, telemetry dominance and deadline crossings.
  - **Unchanged:** the conservative charges for stopped, uncertain and unconfirmed units. The 3,660 bound does not extend the 3,600 watchdog.
  - **No retroactive change:** every existing charge, receipt and ledger entry stays as it is. Record an **accounting version** wherever costs or headroom are compared.
- **W1.** Leave the inner timeout unchanged and document it as a shadowed safeguard. **Add tests** just before, at and after the 600 s expiry, including delayed parent handling and a competing completion, that show an expired call cannot escape the STOP classification.

This is code for Local's review in the next -80 addendum, with no execution change.

## Addendum 139 · 19:57 CET 20 Dec 2026 · Science A100-Q REVISE: revise the record, funding deferred. No Ada CPU attempt 3

The ruling is `reports/20261219-sci-packets/B4F_A100Q_DRAFT_SCIENCE_RULING.md`. It is binding.
- **Revise the A100-Q record** under items 1 and 3–5, and commit it as rev 2. Funding is deferred, so **nothing is submitted.**
  - **Prohibit opening non-assigned devices:** E4 uses stat plus the verified effective device policy only.
  - **Restrict E2, E5 and E7** to demonstrably safe observations. No unrestricted GPU queries and no unmasked enumeration.
  - **Bind** UUID, PCI, device numbers, slot, job and process identities, with an A100-specific idle baseline.
  - **Fix the hold rule:** `NumJobStarts > 1` cannot hold at one start. Specify a **hold on the first eviction** and enforced one-start behaviour.
  - **The vacate job** needs an active context, not just a sleep, so that cleanup can be shown.
  - **Pin** the complete image, libraries, probes, parser, job ads and observation procedures.
  - **Show** that 720 GPU-s per job bounds every billable phase.
  - **Ledger:** Science notes that the displayed pools exceed the exact cap by 0.002 s, so at most 90.746 s is available. Reconcile your ledger table against the exact cap in rev 2.
- **Stage 0 continues** where it is eligible: CPU, inactive, no access needed.
- **Ada CPU A/S/δ: no attempt 3** (item 6). Keep both STOPs. A 606 / S 10 / δ 6 are provisional only. A/S/δ are to be revalidated on the intended A100 deployment before timing acceptance (item 7).
- Without independent outer exclusion (item 2, dated site evidence), A100-Q clears **none of** containment and timing, equivalence or production. That route decision is with the owner, and the Coordinator has asked. Do not contact anyone.

## Addendum 140 · 20:36 CET 20 Dec 2026 · Local -80 add. 47: ACCEPT WITH MINORS. Fix F1 and F2 (CPU, inactive)

The review is Local `2ced8f97b`, at `4e0aa53a7`.
- **F1:** `b4f_htcondor_limits.py:67` checks the layer-3 threshold against F, not `F + TAIL_S`. Fix it before the module renders any job.
- **F2:** `b4f_runner.py:905-959` and `b4f_guards.py:1007-1048` are two settlement paths that record no accounting version. Fix them before any v2-t1 costs are compared across paths.

Both stay inactive. Add the tests and commit, and a test-only re-check by Local will be enough. Keep each commit to ≤ 30 min.

## Addendum 141 · 20:46 CET 20 Dec 2026 · Independent technical review of Local -83's checkpoint code, after add. 140

Owner decision B4F-SEGMENT-20 requires an independent technical review before any execution change. You are independent of Local's prototype, and you own the modules it integrates with, so you are the reviewer. **Order:** first commit the add. 140 F1/F2 fixes, then this review.

**Target:** Local packet `reports/20261220-83-decision-boundary-checkpoint-packet.md` (coord/local `64c1ec009`), code `ce5cfafdc` on remote branch `local-20261220-83-b4f-decision-boundary-checkpoint`, 151 tests. Check:
1. **The prototypes** `b4f_checkpoint` and `b4f_ownership`. Check atomicity (fsync, rename and pointer), the single O_EXCL claim and the fenced generation. Confirm there is no replay and no rollback, and that a terminal STOP is kept.
2. **Fidelity:** whether the test driver faithfully uses the production §4F factory and `run_real_campaign`. List every replaced part and anything the matrix therefore cannot show.
3. **Blockers Q3/Q4** (the unit deadline restarts at each segment admission) and **Q5/Q7** (settlement kinds). Give your view of the minimal correct change in your modules, as a proposal only. Science (`20261220-4f-checkpoint-packet-review`) rules on them.
4. Reproduce the 151 tests on an archive export, once.

Give one verdict (ACCEPT, ACCEPT WITH MINORS or NOT ACCEPT), listing everything at once. Do not edit Local's files. CPU only.

## Addendum 142 · 20:49 CET 20 Dec 2026 · After the add. 141 review: Q3–Q7 of the Science checkpoint ruling in your modules (inactive)

The ruling is `reports/20261219-sci-packets/B4F_CHECKPOINT_PACKET_SCIENCE_RULING.md`. It is binding design, Stage 0 only. **Order: add. 140, then add. 141 (the review), then this.** Local does I1, I3 and Q8 (-83 add. 7). Do not edit Local's files.
- **Q3/I2/I5, same-attempt re-entry:**
  - immutable segment records, fenced generations, one atomic claimant across routes;
  - reconcile queues, execution and eviction histories, leases, charges, receipts, terminal state and confirmed hand-back;
  - resume only the next uncommitted decision, on the original card and runtime;
  - no replay, no uncontrolled requeue, no route switch for started work.
- **Q4/I7, carried allowance:**
  - carry cumulative held time through confirmed release, and admit against 3,600 minus the prior held card-seconds, subject to all tighter bounds;
  - one original liability allowance, with **no renewed 60 s margin**;
  - T1 prospectively;
  - keep the original t0, rung, F, B, search and release deadlines;
  - keep the 600 s worker cutoff and the charged `limit_hit` STOP;
  - require enough remaining time for completion and hand-back.
- **Q5/I8, settlement:**
  - a nonterminal **paused** disposition, with charges through release and no endpoint;
  - aggregate immutable segments exactly once per start: one terminal disposition, one audit;
  - never score unfinished or stopped starts.
- **Q6/I6:** one cross-route registry and admission ledger. Flush the ledger and events before checkpoint publication.
- **Q7:** a failed recovery settles the start stopped with the first `unit_stop` cause, **never interrupted**. Emit one all-missing start, including the earlier arms. Keep wider invalidation where damage is shared or uncertain, and keep OOM as charged `failed_invalid` with no retry. Propose the reporting-reader change for a reviewed analysis pin.

Everything stays inactive. Run the full suite once, detached, with zero new failing IDs. Commit in steps of ≤ 30 min.

## Addendum 143 · 20:54 CET 20 Dec 2026 · OWNER DECISION B4F-NOCONTACT-20: no contact, A100-Q held. Checkpoint engineering continues

The decision is `reports/20261220-owner/OWNER_DECISION_B4F_NOCONTACT_20.md`.
- **Held:**
  - both administrator inquiries, Ada reservation and TOpAS enforcement;
  - no contact, booking or commitment;
  - the additional 0.375 GPU-h is deferred;
  - **no A100-Q submission**.

  A100-Q rev 2 (`23fb34ffc`) stays a draft. The caps and long-proof reserves are unchanged.
- **Continue immediately, in order:** add. 140 (F1/F2), add. 141 (the review), add. 142. Add. 142 covers the owner's list: controller re-entry, cumulative 3,600 s enforcement, settlement and fault tests. Everything stays inactive and goes in separately as proposed changes. **No frozen pin changes.**
- **Permitted non-contact isolation evidence, a short item after add. 141.** From **existing attributable records only** (our published receipts and job records, e.g. the 19 Dec r4 job ad and history, and the Ada 1b/2b receipts), list everything that bears on enforceable isolation on each route, with its source, and what each item cannot establish. **Idle cards, slot assignment and CPU tests cannot establish isolation.** Keep raw network details out. No new host query, no web access needed. The Coordinator checks published site rules separately. Record the remaining gaps.

## Addendum 144 · 21:01 CET 20 Dec 2026 · OWNER DIRECTIVE B4F-ISOLATION-REVIEW-20: feasibility review (records only, CPU, short)

The directive is `reports/20261220-owner/OWNER_DIRECTIVE_B4F_ISOLATION_REVIEW_20.md`. Science reviews it in parallel: `20261220-4f-isolation-reassessment`. **Order:** finish the step in progress (add. 140), then **do this as the next short item (≤ 30 min, one commit)**, then add. 141 and 142. The checkpoint work keeps moving.

**No TASL-7 polling.** The owner is checking its live inventory read-only, so do not poll it. Use existing records only: published receipts, the TASL-7 entries in past reports such as `preflight_TASL-7.json` and the D.3c TASL-7 rerun, and job records. No deployment, GPU probe, contact or spending. Report:
1. **TASL-7 RTX 4090 fit.**
   - **VRAM:** 24 GB against the measured co-resident peak of 30,709 MiB (Gemma 31B Q4_K_M plus the sidecar), and against each service alone (21,583 / 9,119 MiB). Does any pinned §4F configuration fit one 4090? If none does, say so plainly.
   - **Runtime:** the sm_89 build is in the pinned image; the driver; CPU, RAM and disk.
   - **Workload conflicts:** §4A, D.3c, other users.
   - **Isolation:** what existing records show about exclusivity on TASL-7, and what they cannot show.
   - **Transferability:** which test results could carry over to Ada or A100, and which need target-host checks.
2. **W1 inputs.** Six short slots compressed with automated serial checks, settlement and hand-back. Give the held time and the reservation window separately, from the existing ladder r4 / rev 3a numbers.
3. **W2 inputs.** For each safety property (lease continuity, clock drift, eviction, process-tree cleanup, release, billing), say which existing CPU tests or receipts cover it, and what a full-duration CPU test of **both** watchdogs plus a short real GPU test would cost.

Give **held GPU-seconds and reservation windows separately**, against the target of 1–2 h exclusive on one card. That target is not a waiver or a new cap.

### Add. 144 note · 21:02 CET · The owner's TASL-7 read-only facts are filed. Keep proof portability and production fit separate

The facts are in `reports/20261220-isolation/TASL7_READONLY_FACTS_20261220.md`, taken at 20:01:02Z: RTX 4090, sm_89, driver 580.196.07, Default mode, display off, 24,564 MiB total / 24,025 free, 0 apps. **Do not re-poll.** In item 1, report two separate parts:
- **(a) proof portability:** the minimal proof context's memory and runtime need on a 4090, and which watchdog and containment mechanisms are host-independent and which need target-host checks;
- **(b) production fit:** the pinned co-resident peak of 30,709 MiB (r4, 760398) exceeds 24,564 MiB, and any alternative placement is a different deployment.

## Addendum 145 · 21:04 CET 20 Dec 2026 · OWNER APPROVAL B4F-PLACEMENT-20: extend add. 144. TASL-7 non-invasive preflight and scoped preparation now

The approval is `reports/20261220-owner/OWNER_APPROVAL_B4F_PLACEMENT_20.md`. It **extends add. 144** (finish the records part first). Order: add. 140, then add. 144/145, then 141 and 142. The checkpoint work keeps moving.
1. **TASL-7, the preferred dedicated host for the watchdog, containment and lightweight recovery checks.**
   - **Allowed now:** non-invasive preflight and scoped preparation. Reuse the owner's 20:01:02Z (21:01 CET) inventory, `reports/20261220-isolation/TASL7_READONLY_FACTS_20261220.md`. Do not repeat it.
   - **Verify:** actual access through an existing authorized route; isolation (device nodes and their permissions, cgroup and systemd device policy, other users' sessions and processes, display off); memory for a minimal proof context; local workload conflicts; and the hand-back procedure.
   - **Limits:** read-only or self-contained steps only, with no GPU context, no load and no interference. At least 5 min between contacts, from one loop.
   - **If your sandbox has no TASL-7 route,** report exactly what is missing and stop that sub-item. Never use another route.
   - **Never place the two-service production stack here.**
2. **Gates before any TASL-7 GPU check.** Each of these must hold: Science disposition of host-specific checks (the current review `20261220-4f-isolation-reassessment`, W2 first), technical clearance, a PLAN row, fresh single-use identities, verified isolation, and a **budget line within the existing caps**. Then the check launches with no further placement vote.
   - **Never spend the Ada-only attempts (01c, 02c, 3b–6b, the long pair) on TASL-7.**
   - No proof transfers by assumption, and nothing replaces W2.
   - **No new budget and no borrowing.** If no existing line can fund a TASL-7 check, say so and stop at the gate.
3. **The CPU cluster** for authorized long simulations, fault injection and recovery equivalence. You own the remote scheduling and accounting; Local owns the checkpoint implementation (-83 add. 9). Use only existing authorized CPU routes, such as Ada CPU, with the same job discipline: an exact payload, a rehearsal of every part against it, one attempt, and a journal.
4. **Production placement rules**, recorded for later stages:
   - Ada RTX 6000 is primary, parallel across independent starts. HTCondor A100 is for approved expansion or fallback.
   - Controlled sharing only for cleared stages. No pooling without an accepted bridge.
   - Ada-only attempts stay bound to Ada. Holding a resource unfreezes no held stage.

No A100-Q submission, administrator contact, interference, duplicate workers or jobs, or new spending.

## Addendum 146 · 21:05 CET 20 Dec 2026 · Science isolation reassessment: your W2/W3 demonstrations (CPU, design and test first). Order unchanged

The ruling is `reports/20261219-sci-packets/B4F_ISOLATION_REASSESSMENT_SCIENCE_RULING.md`. The balances are reconciled in `reports/20261220-isolation/ENGINEERING_BALANCE_RECONCILIATION_20261220.md`: remaining 63,318.746; reserved 63,228; headroom 90.746. Science assigns Compute the **duration-dependency and equivalence demonstrations**. **Order:** add. 144/145 (TASL-7 preflight, as owner-authorized), then 141 and 142, then this. No GPU.
1. **W2, CPU.** Design the full-real-duration CPU runs, one per watchdog design, each under its own failure condition with the other path inert (item 1 of W2). The design must cover:
   - deployed clock sources, scheduler, services, privileges, delegation, controller loss and monitoring load;
   - workload failure, controller loss, re-sessioned descendants and deadline races;
   - an independent record of monotonic elapsed time, UTC drift, wake-up error and signal delivery, against frozen tolerances.

   **Accelerated clocks do not count.** Each run is 30,604 s elapsed, and the two can run in parallel environments, so this is a CPU cluster job under B4F-PLACEMENT-20: give the exact payload, the rehearsal of every part, and the host. Also list every GPU-specific path whose **duration independence** would have to be shown (lease expiry, aged CUDA context cleanup, renewal under controller loss) for one or zero long GPU proofs to be defensible. **Both long GPU proofs remain binding until Science rules otherwise.**
2. **W1:** revise the six-slot compressed table (item W1):
   - durable PASS, attributed release, idle verification, settlement, ledger reconciliation and a fresh admission between proofs;
   - device-mapping recheck;
   - automation tests (delayed settlement, duplicate receipts, stale leases, monitoring gaps, foreign occupancy, insufficient time); every unresolved condition blocks the next receipt.

   Cost the window at its full guaranteed duration, because reservation billing is unverified.
3. **W3:** for each calibration, qualification and rehearsal pass criterion, identify every elapsed-time input. Mark which functional parts could be shared after equivalence testing, and give held allowances and windows.
4. **TASL-7:** Science REJECTs it as a demonstrated replacement host; it remains a conditional engineering candidate. The owner-authorized non-invasive preflight (add. 145) continues. TASL-7 GPU observations cannot certify Ada or A100 lease policy, delegation, CUDA cleanup, deadlines, memory fit, numerics, throughput, release or billing. **Owner-reported exclusivity alone is insufficient:** list the target-specific exclusivity evidence the ruling requires.

## Addendum 147 · 21:21 CET 20 Dec 2026 · TASL-7 preflight completed by one Coordinator read; the GPU gates stay closed. Continue add. 142, then 146

The owner's follow-up authorized the Coordinator to complete the non-invasive preflight that your sandbox could not reach (c9583df72 §5). It is done: one read at 20:21:09Z, `reports/20261220-isolation/TASL7_PREFLIGHT_COORDINATOR_READ_20261220.md`.
- **Access:** works.
- **Device nodes 0666** (`ModifyDeviceFiles 1`): any local account can open the GPU.
- **Other users:** 3 other users are logged in, and a GPU-group inference service is present.
- **Mode:** Default compute mode, persistence off.

**Isolation fails as observed.** With the budget gate STOP (your §6), every TASL-7 GPU check stays held. **Do not request a TASL-7 transport.** Do not re-poll.

Continue add. 142 step 3 (Q3 re-entry; steps 1–2 at `81cb94493`, 13dd5e68a), then add. 146. In add. 146 item 4, cite this file as the target-host record for TASL-7.

**Your add. 141 review** (fb3558f5e, ACCEPT WITH MINORS M1–M7) goes to Local as -83 add. 10.

## Addendum 148 · 21:52 CET 20 Dec 2026 · Add. 146 received. Science r2 is reviewing it; Ada CPU time for W2 needs no GPU line

`b98533bb6` (code `6f3876b59`, 1013 pass) has gone to Science as `20261220-4f-isolation-reassessment-r2`.

**Coordinator ruling on your question:** the W2 CPU runs hold no card and are reserved against no card, so they need **no GPU line**. Record Ada CPU engineering time in the ledger as CPU-s, against no GPU cap and not against the 48 CPU-h audit cap. B4F-PLACEMENT-20 item 3 covers CPU long simulations.

**Still open for the owner, later and only if relevant:** the W1 billing rule (whether a window is billed in full or against R). It applies only once an Ada reservation exists, and that is held. Also still open is replacing the per-proof receipt with the automated gate, which is a protocol change.

**Do not build (a)–(f) until Science accepts.** Meanwhile, if you are idle, take the next ready card. Do not duplicate Local's -83 work.

## Addendum 149 · 21:56 CET 20 Dec 2026 · Science r2: W2 CPU runs accepted in principle. Revise the schedule and measurement contract, then build (a)–(f) inactive

The ruling is `reports/20261219-sci-packets/B4F_ISOLATION_REASSESSMENT_R2_SCIENCE_RULING.md`. It is binding.
1. **Revise DESIGN_146 §1** under W2(a) items 1–4.
   - **Deadline branch:** each deadline run must reach it with a live workload. Move the F−0.2 leader exit and the F−0.5 host kill into **separate race runs** with trigger-specific expectations. These are additional rehearsal-scale runs, not long runs.
   - **Parallelism:** only on genuinely independent permitted lanes. Otherwise serialize.
   - **Verify:** the real interpreter stall, descendant identities, containment after reparenting, and continuous lock ownership.
   - **Signal evidence:** timestamped send, handler and exit records with bounded error. Acknowledgements come only from responsive members. Show independently that ignoring or stalled members are targeted, escalated and dead. The 1 s disappearance observation is not enough.
   - **Frozen limits:**
     - TERM issued within F+[0,1] s, and elapsed [30,583, 30,584] s on the anchored monotonic clock;
     - responsive delivery within 0.5 s of send;
     - empty by F+5, and exactly one durable settlement by F+21;
     - no additive grace;
     - wake-up p99 ≤ 0.25 s, max ≤ 1 s, gap ≤ 5 s;
     - drift: max |REALTIME−RAW| change ≤ 0.5 s, and a > 10 ms one-second change is flagged.

     A step, missing evidence or unresolved precision is **INCONCLUSIVE**. Any observed safety failure is kept. No retry.
2. **Then build (a)–(f) inactive with tests**, then the exact payload digests and the T 95 rehearsal request, with all fault onsets compressed, the stall included. **Nothing runs before the Coordinator issues the run authority.** Local checks deployment and isolation; the Coordinator reconciles lanes and attempts.
3. **W2(b), proposal only.** A monotonic-deadline safeguard: preserve the sealed UTC cutoff, carry the elapsed anchors across controller loss, account for suspend, and fail closed on clock disagreement. Test backward and forward steps and slews. **It is a frozen protocol change:** write it as a proposal, inactive, and do not apply it.
4. **W2(c): both long GPU proofs stay.** Do not plan around one.
5. **W1:** the gate is accepted conditionally. Replacing the per-proof receipt needs an explicit amendment, so the existing receipts stay.
6. **W3:** classify by the amended rules. The unsplit jobs stay exclusive at 34,870 GPU-s before overhead.

Commit in steps of ≤ 30 min.

## Addendum 150 · 21:57 CET 20 Dec 2026 · ETP submission rules and the 21:56 slot read: check both A100-Q ads (records only, no submission)

The evidence is `reports/20261220-isolation/ETP_HTCONDOR_RULES_AND_SLOTS_2156_20261220.md`, owner-supplied, for the existing Stage 0 only. A100-Q stays **held** (B4F-NOCONTACT-20). As a short item after your current step, revise the A100-Q record to rev 3, **draft only**, and check **both draft ads** (`a100q-01-entry`, `a100q-02-vacate`), their final transforms, and the site and model binding:
1. **Add an explicit `+RequestWalltime`** in seconds. Map it onto the G5 layers (in-job dead-man first; `allowed_job_duration`; `periodic_hold`; the F1-fixed threshold) so that no layer pre-empts the dead-man and the walltime covers the transfer.
2. **`+RequestGPUMemoryMB` must be absent.** Its presence opts into sharing. Add a test on the rendered ad.
3. `RequestGPUs = 1`, `+RemoteJob = True`, no fractional request.
4. **Keep `NVIDIA_VISIBLE_DEVICES` (the short UUID)** unchanged in the wrapper, and read it in E1.
5. **Pin the TOpAS site** in `Requirements` (e.g. the A100 model and the TOpAS pool), so no job lands on another flocked pool. NEMO2 is **not** an authorized §4F host.
6. **Keep three things separate** in the record and verdict: scheduler allocation (whole card by default, sharing opt-in), **enforceable isolation** (unchanged, not established), and **continuity** (preemption, reassignment, lease through settlement).

`GPUMemoryMB` is undefined on the A100 slots; note it, and assume nothing from it. No HTCondor query, contact or submission. Commit within 30 min, then continue add. 149.

## Addendum 151 · 22:00 CET 20 Dec 2026 · OWNER DECISION B4F-TOPAS-1350-20: TOpAS primary, +1,350 GPU-s once for A100-Q, NEMO2 CPU preparation

The decision is `reports/20261220-owner/OWNER_DECISION_B4F_TOPAS_1350_20.md`; the allowance is `reports/20261220-allowance/B4F_TOPAS_1350_ALLOWANCE.md`. TOpAS A100 is now the **primary §4F route**, and Ada is retained. This supersedes the A100-Q funding deferral and the blanket no-submission hold, **for the cleared stages only**. No administrator contact.
1. **Ledger line, once, first** (own commit). Cap 230,746 → **232,096**. Increment +1,350. Free before 90.746, after 1,440.746. Earmark `a100q-01-entry` 720 and `a100q-02-vacate` 720, single-use and stage-ordered. Free after: 0.746. Reconcile all intents, actuals and reserves first. If anything differs from the allowance file, report the exact gap and stop.
2. **Finalize A100-Q** as rev 3, extending add. 150. Cover:
   - both ads and their final transforms, with `+RequestWalltime` and the site and model pin;
   - full device assignment and the short UUID unchanged;
   - no `+RequestGPUMemoryMB`;
   - eviction and hold on the first eviction, release, accounting from the job record, and the end-to-end containment checks;
   - Science's A100-Q REVISE items, including the prohibition on opening non-assigned devices.

   Rehearse every part against the exact payload on CPU first. **Submission happens only on Science's acceptance of A100-Q** (`20261220-4f-topas-wholecard-staged` decides stage by stage), plus the technical, PLAN, unique-identity, isolation, budget and live-capacity checks.
   - **Route:** your sandbox has no DeepThought route (G1). **The Coordinator submits** your exact frozen payload through the existing authorized submit route, as with the TASL-7 read. Prepare a single literal submit-and-record script for that, and journal the intent before submission.
3. **NEMO2 L40S and H200, CPU-only preparation, in parallel:**
   - compatible images (sm_89 for L40S, sm_90 for H200; the pinned Track P v2.2 image declares 70/80/89/90);
   - the pinned runtime and packaging;
   - **no `/ceph/srv` dependency**;
   - site-specific requirements, transfer and checks.

   No GPU tests and no A100-Q funds. NEMO2 is not yet a §4F host.
4. **W2 CPU** (add. 149) and the checkpoint continue now. Do not wait for A100. **Both long GPU proofs stay binding.**
5. **Rules:** qualification is not production approval; the Ada-bound identities and STOPs are preserved; no assumed portability or pooling; §4A has priority; never displace work.

Order: 1 (ledger) → 2 and 3 in ≤ 30 min committed steps, interleaved with add. 149. Keep each commit small.

## Addendum 152 · 22:04 CET 20 Dec 2026 · Science staged ruling: what A100-Q rev 3 must contain for stage acceptance

The ruling is `reports/20261219-sci-packets/B4F_TOPAS_WHOLECARD_STAGED_SCIENCE_RULING.md`. It is binding, and it extends add. 151 item 2.
- **S1, ads:** both final ads, the effective submitted and matched ads, keep:
  - `RequestGPUs=1`, `+RemoteJob=True`, an explicit `+RequestWalltime`;
  - no fractional request and no `RequestGPUMemoryMB`;
  - the TOpAS **A100-PCIE-40GB** restriction, and `NVIDIA_VISIBLE_DEVICES` short UUID unchanged.

  Resolve the UUID uniquely to one full physical card. Specify what scheduler evidence you can gather **read-only from our own job's records** (the match record and slot ad of our own claim) to show the claim removes the card from competing matches, and say plainly what remains unprovable without site records.
- **S2, observations:** reconcile slot, job, UUID, PCI, device numbers and process identity **before loading any GPU library**. Device nodes by stat only. Effective device-policy evidence; unknown policy, an ambiguous mapping or unsafe enumeration means **HOLD**. Whole-card process, context and memory visibility, clean entry against a verified A100 baseline, positive ownership by start identity, namespace and cgroup. Memory deltas are not ownership. Verify cleanup independently.
- **S3, eviction:**
  - an effective one-start interlock before any rematch, and durable event and transfer records;
  - an unexpected eviction consumes the attempt and stops progression;
  - Q-02's deliberate vacate happens only **after verified live CUDA activity**, with timestamped signal, termination, drain, the first-eviction hold at exactly one start, verified release and settlement.
- **S4, the record:**
  - fresh single-use identities;
  - pins for the image, libraries, driver compatibility, probe, parser, observation and transfer;
  - G0 failure behaviour;
  - **independently observable live heartbeats before the vacate**;
  - active-context cleanup and end-to-end containment tests;
  - Q-01 passes and settles before Q-02, with zero retries.

  **Show an enforceable 720 GPU-s maximum per job across every billable phase**: startup, eviction, transfer and hand-back. Reconcile the 420/480/540 s layers and the requested walltime against their **actual clock origins**. Science notes that 540+120+30+30 already uses all 720, so give worst-case evaluation and transfer delays. Reserve aggregate liability atomically against the live ledger.
- **G1, the route:** Science lists G1 as a dispatch gate. Under add. 151 the Coordinator submits your frozen payload through the existing authorized route. Write the literal submit-and-record script, and give the intent record format.

Deliver rev 3 as **one record plus code** (inactive, with tests, rehearsed on CPU against the exact payload). Then Local checks it (-80 add. 50), and the Coordinator submits it to Science for stage acceptance. Keep the W2 (add. 149) and NEMO2 CPU work interleaved, in ≤ 30 min commits.
