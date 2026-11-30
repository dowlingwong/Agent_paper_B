# Independent review — `compute/20261130-02` GridKa route

**Reviewer:** fresh compute subagent, read-only. I did not write this deliverable. I ran no
submission/edit/remove, touched no job, read no credential or sealed data, and needed no SSH check:
the committed captures and logs were sufficient to check the claims below.

**Verdict: ACCEPTED WITH MINORS.** No material defect. The three probe jobs really completed PASS,
the D.3 preflight really is Idle and unverified, the pool read does not treat `undefined` as false,
and the disclosures about the JDL universe change and the probe-vs-candidate image are present. The
minors are time/wording errors and one cosmetic shell-escaping bug in the pool-read script; none
changes a PASS/Idle conclusion or a count.

## What I independently re-checked

- **Task card** `origin/coord/coordinator:tasks/compute/20261130-02-gridka-route.md`, read at the
  stated base `2872041548bc27bfe69e40d4bc27eb10692fe5ff` (branch
  `compute-20261130-02-gridka-route`, HEAD `c55b1a16cce3e98194d43da9807a820d7565a066`).
- **All captures** in `docs/r1/reports/d3_gridka_route_20261130/`: `RECORD.md`, `a100.*`,
  `v100s.*`, `v100s_any.*`, `job_760177.ad`, the probe and preflight JDLs/scripts/submit outputs,
  `pool_read_20261130.sh`/`.txt`, and everything under `preflight/` and `submit/`.
- **Hashes:** recomputed every sha256 in the record's pins/inputs table. All match, including
  `a100.out dfe2b547…`, `v100s.out 010ce1b8…`, `v100s_any.out 39c74e20…`, all six JDL/script pins,
  `pool_read_20261130.txt c40b39f6…` (261 lines), and the three 27 Nov input files
  (`trackp_ada_v1.json c249b27e…`, `p4_probe_spec.json 45ac32a5…`, `D3_PREDECL_R4_20261127.md
  68f56dc2…`). `PREFLIGHT_INPUTS.sha256` verifies against the local/preflight copies, and the
  `submit/inputs/` copies are byte-identical to the `preflight/` copies.
- **PASS evidence (760177/760178/760179):** each `v100s.log` / `a100.log` / `v100s_any.log` has a
  single `000` submit event, the `001` execute event, and `005 Job terminated (1) Normal termination
  (return value 0)`. Assigned GPUs in the execute events: A100 `GPU-2bf0c296` on
  `slot1_6@c03-001-167`, UUID `2bf0c296-e7d9-3afb-54c6-d04540381f99`, driver 610.57.04,
  capability 8.0; V100S `GPU-d253f763` on `slot5_1@c03-001-159`, UUID
  `d253f763-fe7e-c5a3-6bec-786eedfe5730`, driver 580.173.02, capability 7.0. `a100.out` /
  `v100s.out` / `v100s_any.out` show `CUDA_VISIBLE_DEVICES` equal to that assigned UUID and
  `torch 2.5.1+cu121` with `device_count: 1`, the expected `device_name` and capability.
  `TimeExecute/TimeSlotBusy` 6/10, 3/59, 3/5 s match the record. A100 host shows 8 GPUs,
  V100S host 7 (consistent with `machine_gpus`).
- **Times:** schedd/user-log stamps are CET, UTC = CET−1 h. `01:29:29→00:29:29Z`,
  `01:33:02→00:33:02Z`, `01:34:16→00:34:16Z`, `01:55:37→00:55:37Z`, `01:55:43→00:55:43Z` are all
  internally consistent. The record's CET→UTC rule is right; two applications of it are not (minor
  M1 below).
- **760180 (D.3 preflight):** `preflight_a100.log` has only the submit event at 01:34:16 CET
  (00:34:16Z). The 00:58:15Z pool read shows `760180 JobStatus 1`, `RemoteHost undefined`; its
  pool-aware analysis says `0 slots match and are willing`, `1 slots would match if drained`
  (the single drained candidate is the `c03-001-167` slot). The record correctly says the v2.2
  container did not start and the in-container input hashes are unverified. No overclaim.
- **Pool read:** the 00:58:15Z capture reports per-machine `machine_gpus` 7/8/8/8 and `free_gpus`
  7/0/8/0 for `-159/-167/-175/-179`, the full raw `Start`/`Requirements`/`WithinResourceLimits`
  expressions, the evaluated table with `Start = undefined` on `-159/-167/-179` and `Start = false`
  on `-175`, and the pool-aware `condor_q … -better-analyze -pool c03-001-140.gridka.de` (the
  `760180` block is present and shows the 0-willing/1-drained split). `undefined` is not read as
  false. The script's `free_gpus` is the largest unclaimed pslot `GPUs` view; the 8 on the
  `Start = false` `-175` is correctly labelled as such.
- **No post-submission edit / no evidence run / no sealed data:** each probe log has one submit
  event and no edit/resubmit/remove event; `job_760177.ad` (captured while Idle) matches the
  submitted `probe_v100s.jdl` requirements; the jobs ran on the requested classes. The probe only
  read GPU/process counts and torch identity; the three preflight inputs are the non-sealed 27 Nov
  copies. `origin/main` versions of `trackp_ada_v1.json` (`bb0c7251…`) and `p4_probe_spec.json`
  (`21a2ad9c…`) differ from the 27 Nov copies as the record says, while the `D3_PREDECL` copy is
  identical (`68f56dc2…`). Foreign PIDs are only listed by `nvidia-smi`.
- **Disclosures:** the prior 27 Nov JDL is `universe = container`/`container_image = docker://…`;
  the queued 760180 JDL is `universe = docker`/`docker_image = …` with the same v2.2 digest
  `sha256:49dd9900…`. The record discloses the change. The probes use
  `pytorch/pytorch:2.5.1-cuda12.1-cudnn9-runtime`, and the record says this is probe-only and the
  D.3 candidate is v2.2. `submit/` and `preflight/` copies of the queued JDL/script are identical
  (`preflight_a100.jdl 072380a2…`, `preflight.sh bf3e136c…`), so the staged-copy claim checks out.

No material defect was found. I did not need the optional SSH check: the `.log` termination events
and the `condor_history` lines in the pool read independently show `ExitCode 0` and the assigned
`RemoteHost`/`AssignedGPUs` for all three jobs.

## Minors (all non-material; dispositions)

| ID | Location | Finding | Disposition |
|---|---|---|---|
| M1 | `RECORD.md` lines 15–16 | The V100S jobs are said to have "completed at 00:55:34Z/00:55:40Z". Those are the **probe start** times in `v100s.out`/`v100s_any.out`; job termination is `00:55:37Z`/`00:55:43Z` (the `005` events), and the probe ends are `00:55:36Z`/`00:55:42Z`. The same sentence calls 00:29Z/00:33Z the "first read", but those are the submission times; the first read capture is 00:37:41Z (commit `64a025256`). | Correct to "Idle from submission (00:29Z/00:33Z); completed 00:55:37Z/00:55:43Z". The PASS is proved by the exit-0 events, so no conclusion changes. |
| M2 | `RECORD.md` lines 36 and 80 | The pool-aware `-better-analyze` is dated 00:51Z. The committed 00:58:15Z capture has empty `-better-analyze` output for completed 760177/760178/760179; the "7 would match if drained / 0 match and willing" output is in the **00:53:15Z** capture in commit `125bd1a4`, not the final capture. | Correct 00:51Z→00:53Z and either retain that capture as a named file or cite the commit. The authoritative result is the completed history, so this is traceability only. |
| M3 | `pool_read_20261130.sh` line 89 (both copies); capture lines 135–136 | Unescaped backticks around `undefined` execute a command: the capture contains `pool_read_20261130.sh: line 89: undefined: command not found` and the header loses the word (`an evaluated  is job-dependent`). The evaluated table itself is correct. | Escape/quote the backticks and re-run before the 3-hourly cadence; cosmetic, no data impact. |
| M4 | `RECORD.md` lines 101–103 vs 149 | Line 103 says `machine_gpus` comes from `TotalGPUs / pslot_count`; the shipped script uses unique `DetectedGPUs` (and line 149 says so). The capture's 7 on `-159` is the `DetectedGPUs` result; the old formula is exactly what gave 8. | Fix the line-103 sentence to `DetectedGPUs`. No data change. |
| M5 | `RECORD.md` lines 52–55 | The A100 section says `nvidia-smi -i "$GPU_UUID"` and torch see the one assigned card. `submit/probe.sh` contains no `nvidia-smi -i`; it runs `nvidia-smi -L` and a full `--query-gpu` that list all 8 host GPUs. The `nvidia-smi -i` check is in the D.3 `preflight.sh`. | Attribute the `-i` check to the preflight script; the probe PASS rests on `CUDA_VISIBLE_DEVICES` and torch's `device_count: 1`, which are verified. |
| M6 | `RECORD.md` lines 17–19 | 760180 is said to be Idle "because" of `-167` 0 free, `-175 Start=false`, and `-179` 0/0. 760180's requirements target `-167` only; the `-better-analyze` shows the one drained candidate on `-167`. | Present `-175`/`-179` as context, not causes; the Idle finding is correct. |
| M7 | `RECORD.md` line 29 | 760179 is "same shape, no machine restriction"; `probe_v100s_any.jdl` omits the explicit `TARGET.Disk/Memory/Cpus/GPUs` comparisons that 760177/760178 carry (the `request_*` values are the same). | Say "same request values, simpler requirements"; the run is unaffected. |
| M8 | `RECORD.md` line 87 | "13–14 CPUs" on the V100S pslots; the cited 00:58:15Z read has 14 CPUs on all seven unclaimed pslots (13 is from the earlier read). | Use 14 for the cited read. |
| M9 | `RECORD.md` line 54 | The `hostname -f` caveat cites only `a100.err`; `v100s.err` and `v100s_any.err` have the same error and the V100S `host` fields are also empty. | Generalise the caveat to all three probes. |
| M10 | `RECORD.md` lines 140–155 | The "Independent review" paragraph claims two prior `NOT ACCEPTED` rounds, but no prior `REVIEW.md` is committed on this branch (`git log --all -- …/REVIEW.md` is empty); the history is prose-only. | Commit the prior review files or label the account as unverified provenance. It does not affect the compute evidence. |

**Bottom line:** the deliverable is evidence-correct for the claims that matter (three PASS probes,
one Idle/unverified preflight, corrected pool read, honest disclosures). I would accept it and have
the M1–M4 wording/script fixes carried into the next pool-read run.
