# Gemma 4 31B context pilot — cgroup fix validated, retry blocked at the pilot's own retry gate (compute/20261207-03)

**Task ID.** `compute/20261207-03` (Gemma original-vs-corrected CIFAR-10 development pilot; card
update 7 Dec 22:35, STOP disposition).
**Base.** `origin/main` `09cbf1576`; queue `origin/coord/coordinator` `d2999abdb`.
**Predecessor.** STOP record `compute-20261207-03-gemma-stop` @ `a66a9246c` (attempt-01
`gemma4_31b-33210101-original-r1`, cgroup join `EACCES`).
**Host / roots.** Ada (`ucrtasl`, user `zli538`), `launch-20261207b` and `launch-20261207c`
under `/data1/zli538/paperb_gemma_context_20261207/`.
**Status.** **STOP (blocked)**, no campaign value. The host-side cgroup defect is fixed and
validated; the pinned pilot code refuses the only retry it permits.

## Result (five lines)

- **Cgroup defect diagnosed and fixed host-side.** The driver ran outside the delegated service
  cgroup, so the kernel's common-ancestor `cgroup.procs` permission check denied the child's
  attempt to join. Running each preflight/smoke/shot driver as the **main process** of its own
  delegated service makes the run cgroup a child of the cgroup the driver lives in; the join
  then succeeds.
- **Fix validated.** Two launch roots (`-b`, `-c`) both ran the fresh preflight 17/17 for both
  interfaces, the endpoint smoke, and both isolated-worker (sandbox) smokes: all PASS inside the
  delegated service. The cgroup-join `EACCES` did not recur.
- **Retry blocked by the pinned pilot's own gate.** `--attempt 2` requires a prior attempt with
  `stop_kind: "infrastructure"`. The STOP's `attempt.json` records `stop_kind: "review"` because
  the top-level `V2DiffCampaignError` was not chained to `_InfrastructureLoss`; the pilot then
  raises `retry predecessor is not the matching first infrastructure STOP`. No attempt directory
  was created, no model call or GPU worker lease started, and no evaluation value was read.
- **Two launcher-side failures preserved, both before any model call.** `-b`: the transient
  service did not inherit the repo working directory, so `-m r1.scripts...` failed with
  `ModuleNotFoundError: r1` (14 ms). `-c`: the failed cell was first tried as `--attempt 3`,
  which the parser rejects (`choices=(1, 2)`); the subsequent `--attempt 2` gate test is the
  blocker above. Both scenes are exported below.
- **No Gemma result; cost ≈ 0.04 held device-h** (two server uptimes of ~70 s on GPU 5; no
  worker lease, no model call, no audit). Ada is idle again and nothing is left running.

## Diagnosis and host-side fix

The STOP's `join .../ar_s000_baseline_.../cgroup.procs: Permission denied` is the cgroup-v2
common-ancestor rule, not a missing delegation. The delegated service's own `cgroup.procs` is
writable, but the driver lived in the login session scope; moving its child into the service's
subtree therefore also needs write access to the common ancestor (`user-1008.slice`,
root-owned), which the user does not have. A controlled reproduction (delegated service, child
cgroup, `preexec_fn` writes `0`) reproduced the same `EACCES`; the identical write from a driver
started *inside* the service succeeded.

The fix, applied only to the host driver and its inner preflight/smoke script (no spec, patch,
harness, seed, budget or image change):

1. `systemd-run --user --unit=<shot> --property=Delegate=yes --property=MemoryMax=16G
   --property=CPUQuota=400% --property=WorkingDirectory=<repo> --collect --wait --pipe --
   <python driver>`; the Python driver is the service's main process, so its run cgroup is a
   child of its own service cgroup.
2. Preflight and both sandbox smokes run the same way in
   `gemma-context-worker-cg-20261207.service` (the unit name the admitted smoke script
   hardcodes), with `--cgroup` pointing at that service's cgroup.
3. The 31B llama-server stays **outside** these 16G services on GPU 5; workers use GPU 6. The
   server lifecycle and the 16G external memory guard are unchanged.

Scripts: `scripts/run_gemma_context_launch_20261207b.sh` (cgroup fix) and
`scripts/run_gemma_context_launch_20261207c.sh` (adds the shot `WorkingDirectory`), with their
inner `preflight_smoke_*` scripts.

## Attempts

| Root / remote name | Job ID | Preflight + smokes | First shot | Attempt dir | Model calls |
|---|---|---|---|---|---|
| `launch-20261207b` / tmux `gemma-context-retry-20261207b` | pane `%0`, pid `1485130` | 17/17 + endpoint + both sandbox PASS | `original/33210101` failed `ModuleNotFoundError: r1` (service cwd) | none | 0 |
| `launch-20261207c` / tmux `gemma-context-retry-20261207c` | pane `%0`, pid `1499886` | 17/17 + endpoint + both sandbox PASS | `--attempt 3` rejected by argparse; then `--attempt 2` + prior STOP rejected by the retry gate | none | 0 |

Both tmux sessions exited; `tmux ls` is empty, port 18086 is free, no `llama-server`/pilot
process remains, and no GPU compute process is present.

## Retry-gate blocker (the decisive evidence)

The prior STOP record (`launch-20261207/attempts/gemma4_31b-33210101-original-r1/attempt.json`,
sha256 `c3b11d1281c88f780276dd0c937f25cad409a0370a7e3ff993d487aae0f47d2b`) contains:

```
schema qwen4-cifar10-attempt/1; arm gemma4_31b; start 33210101; attempt 1
stop_kind 'review'
spec_sha256 b354fd34…; data_manifest_sha256 ac954e82…
stop 'V2DiffCampaignError: STOP: the baseline did not give an ok run after reruns; …'
```

`r1/scripts/qwen4_cifar_pilot.py` `retry_record()` (lines 205–216) requires
`stop_kind: "infrastructure"` on the predecessor. The stop kind is assigned at lines 347–350 from
the exception or its `__cause__`; the campaign wrapper raised an unchained `V2DiffCampaignError`,
whose underlying baseline run was `infrastructure_failure`/`launch_error` in its own run record,
so the attempt record fell into `"review"`. A `--attempt 2 --prior-attempt` validation reproduces:

```
ValueError: retry predecessor is not the matching first infrastructure STOP
rc=1; OUT_NOT_CREATED
```

Full output: `captures/launch-20261207c/logs/retry-gate-test.out` (sha256 `56e3b014…`). This is a
classification mismatch between the STOP record and the pinned retry gate; it cannot be fixed
host-side without editing the STOP record or the pinned code.

## What the coordinator should decide

1. **Reviewed code/record route (recommended).** A reviewed `r1/` unit that either chains the
   baseline `_InfrastructureLoss` in the campaign wrapper so future STOPs classify correctly, or
   adds a documented retry-gate exception for a STOP whose `run_record.outcome.kind` is
   `infrastructure_failure` and whose `stop_kind` is `review`; plus a reviewed disposition for
   the existing STOP record so `--attempt 2` can bind it. Then reuse the fixed `-c` driver for
   `original/33210101` (attempt 2) and the remaining 15 first attempts.
2. **Fresh attempt-1 route.** Authorize a new `--attempt 1` run in a new output directory and
   count the STOP separately. The code permits this (attempt 1 needs no prior), but it is a new
   run rather than the protocol's bound retry; the readout must say which record is the evidence
   run. No code change.
3. **Drop the pilot.** It contributes no Paper B evidence; the P.4 learning readout is a separate
   record.

No author decision is needed for the cgroup fix itself. If option 1 or 2 is chosen, the fixed
scripts in this record can be used unchanged (option 2 needs the `--attempt`/`--prior-attempt`
arguments removed for the failed cell).

## Evidence

| Item | Value |
|---|---|
| `-b` launch log / status | `captures/launch-20261207b/logs/launch.log`, `launch.status` (`EXIT=1`) |
| `-c` launch log / status | `captures/launch-20261207c/logs/launch.log`, `launch.status` (`EXIT=2`) |
| `-b` / `-c` preflight+smoke log | `captures/launch-20261207*/logs/preflight-smoke.out` (both PASS) |
| Preflight JSONs | `captures/launch-20261207*/preflight/preflight-{original,corrected}.json` (17/17) |
| Sandbox smoke records | `captures/launch-20261207*/smoke/sandbox-{original,corrected}-smoke.json` |
| Server receipts | `captures/launch-20261207*/servers/gemma/server-receipt.json`; model `2959c1b0…`, binary `4abcf320…`, 32k ctx, q8_0 K/V, thinking off |
| Retry-gate evidence | `captures/launch-20261207c/logs/retry-gate-test.out` sha256 `56e3b01466cb39b564e59d18faa9afe7697ee9e5570a2a72a86eb12a117424a0` |
| Prior STOP attempt | sha256 `c3b11d1281c88f780276dd0c937f25cad409a0370a7e3ff993d487aae0f47d2b` |
| Fixed drivers | `scripts/` (hashes in `MANIFEST.sha256`) |
| Manifest | `sha256sum -c MANIFEST.sha256` from this directory |

No test or evaluation value was read; the pilot is a development run. All captures are counts,
hashes, logs and aggregate smoke records.

## Review verdict

**No independent review yet.** This is a STOP/blocker record for the retry gate and the host-side
cgroup fix; route it with the Gemma pilot review set. The engineering preflight/smoke PASSes and
the controlled reproduction are self-checks, not the independent verdict.

## Decided alone

Diagnosed the cgroup `EACCES` as the common-ancestor permission rule rather than a missing
delegation; changed only the host driver (driver as service main process, service working
directory) and left the spec, harness, seeds, budget, image, model and server settings untouched;
stopped at the pilot's own retry gate rather than editing the STOP attempt record or the pinned
code; preserved both launcher-failure scenes and the successful preflight/smoke records; and
reported the classification mismatch as a coordinator decision. No signed binding, cap, seed,
host rule or result changed.
