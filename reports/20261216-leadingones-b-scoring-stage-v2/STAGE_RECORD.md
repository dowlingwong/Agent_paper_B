# Stage record · LeadingOnes B · one formal validation scoring (v2, 16 Dec 2026)

Case 20261216-b-leadingones-scoring-v2, Paper B only. Supersedes v1 (digest a72a9b1f…, REVISE, manifest 369233ba… retired, never started). The scientific text is unchanged: pinned draft `0cdeba2d` ("Exact test") and definitions v1.1. The scorer is unchanged. Nothing has been scored.

## 1. Operation

One start on deepthought2 of `operator_score.py.txt` with `manifest.json`, SHA-256 `026ef4183aa8a65404121b9de843eff65ef12e37377bbaac0232a44d7932c254`: the unchanged scorer at commit `910f19f98abf7804943dbc82645086e3f1794ef3` scores the 3,072 forecasts of prediction commit `c5770f95b981e9d1149601964d4080588409b0fb`. One CPU lane, at most 1,800 CPU seconds over all processes, at most 1 GiB written, no GPU or model call, zero retries. **The operation ends with the sealed result and a metadata record. Nobody reads the result under this decision.**

## 2. Your five points

**1. Authorization, clearance, publication, exposure.** `PROVENANCE.md`: both PLAN rows verbatim, the final fit clearance, the four blobs against the seal, the reconciled publication restriction, and the exposure table up to admission.

**2. Real decision and resources.** The operator no longer builds its own clearance. It takes a decision file with your complete card and verdict, and refuses unless the case id, kind and request digest match, the operation names this manifest, and the decision is ACCEPT. It takes a separate clearance file and refuses any difference from the manifest. It reads `PLAN.md` from a commit on published main that descends from the scorer commit, and requires one row R1-B-LEADINGONES-SCORING-CLEARED with the digests of manifest, request, decision file and clearance file. Host name, interpreter digest, threads, GPU variable, quota view, free space and an empty attempt history are checked before anything is written. CPU time is summed over the operator, the scorer and every descendant twice a second; the whole session is killed at 1,740 s, which leaves 60 s for sealing. Bytes written and free space are recorded. Retry rule: not applicable, see `PROVENANCE.md`.

**3. Qualification.** `scorer_checks.py.txt`, 12 of 12 on the Mac and on deepthought2, development lengths only:
- The scorer's own mask sampler: every sequence of bounded draws at n = 6 and 8, radii 1 to 4, gives each subset equally often. 2,000 seeded draws at lengths up to 50 equal a separately written Fisher-Yates with the same generator state.
- Learned masking: the context forecast is the mean of both clipped values and gives one action for both hidden draws. Swapping the offered list changes no metric.
- The same forecasts are used at all seven prices: squared errors are identical across tags. The operator checks this again on the real output.
- Ties skip at the lower gain, the mean and the higher gain; one unit in the twelfth decimal above executes.
- Metric keys are complete and unique for learned, replay and exact rows. The operator checks the full key sets on the real output.
- **`cells_per_config` is an average.** The scorer writes 24 although the configurations have 16, 16, 32 and 32 cells. No calculation uses this field; the weights come from the true sizes. The scorer stays unchanged. The operator checks the true sizes, and every report must cite 16, 16, 32, 32 and ignore the field.

**4. Fail closed.** Everything after the private directory exists is inside one guarded block, the intent included. Signals are recorded as failures. The order is: file digests, sums, read-only modes, terminal record, closed directory, then an independent custody reading of file set, digests and modes. Only then does the program report DONE. If sealing or this reading fails, it writes a quarantine record, exit code 3, and the attempt is consumed. A missing or invalid terminal record also means consumed and quarantined. `--verify` repeats the custody reading later without changing anything.

**5. No automatic access.** Section 6 of v1 is withdrawn. Reading the result and releasing it need their own author approval, your own decision on the exact payload and digest, a PLAN row and a consumption record.

## 3. What the run computes (frozen, unchanged)

96 cells, 32 refits, seven price tags with duplicates kept, rational comparisons, ties skip, exact rules first. Primary at the exact mean price on strict straddles, scores equal within a configuration, four configurations equal: context minus informed squared error, and informed minus context net payoff. All 32 refit values, sample SD, 10,000 resamples of whole refits, sorted means 250 and 9,750. Lower endpoint above 0: supported. Upper endpoint at or below 0: contradicted. Otherwise inconclusive. Both verdicts are kept, an empty configuration makes the test unavailable. Unrestricted summaries, agreements, both switch directions, charges and gaps are kept. 49,152 replay offers check the path and give no interval. The interval measures training variation over 32 refits; joint power is unknown.

## 4. Command

Fresh full clone, detached at the scorer commit, clean, `origin/main` fetched. Operator, manifest, decision and clearance outside the clone. Thread variables = 1, `CUDA_VISIBLE_DEVICES` empty, `PYTHONDONTWRITEBYTECODE=1`.

    /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -B <dir>/operator_score.py.txt <dir>/manifest.json 026ef4183aa8a65404121b9de843eff65ef12e37377bbaac0232a44d7932c254 <dir>/decision.json <dir>/clearance.json <PLAN commit>

First once with `PAPERB_ADMISSION_ONLY=1`, which writes nothing, then the start. An admission refusal of the start itself also ends the stage until a new decision, although it leaves no directory.

**Cost.** Measured on deepthought2 at development lengths, 160 cells and 512 roots, larger than this job: 332 CPU seconds, 230 MiB. Output about 50 MB, scaled from 32 MB for 60 cells.

## 5. Tests of the operator

`operator_test.py.txt` runs the real scorer end to end at lengths 10 and 20 with random forecasts: 31 of 31 on the Mac, 32 of 32 on deepthought2 (the extra one needs Linux). Covered: good run; terminal record and output without any comparison value; second start; attempt under another manifest; decision REVISE or ESCALATE; changed clearance; PLAN row without the digests; PLAN commit not on main; untracked file; changed forecasts; failed development check; replay mismatch; duplicate metric key; scorer crash; CPU limit in one process and spread over children; storage limit; unwritable intent and log; failure while sealing; change after sealing; termination from outside; later change of mode or bytes.

**Claim limit.** One-step screening in a known kernel at oracle-placed prices. Nothing about terminal gain, transfer, Kev or the gate.
