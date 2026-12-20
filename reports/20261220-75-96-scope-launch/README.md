# compute/20261219-75 add. 95 residual 4 (named next in add. 96): path 2 starts in the delegated user scope in the deployed chain

- **Task:** `compute/20261219-75`, add. 96 "then the scope wrapper in the deployed launch chain (residual 4)". It was taken while the sidecar runtime waits on the Coordinator's choice (`reports/20261220-75-96-sidecar-freeze/`, coord/compute `f9719771d`). There is no PAUSED. Holder: Coordinator 76a2b79d.
- **Base:** `1b9f635373435308fba70834d6b6ab06d512603c`. **Branch tip:** `compute-20261219-75-b4f-launch-binding` = **`036a0a2987059800d17f74314d8a4eec8fbdae9a`**, tree `9bf45cc28869f687d3b423b47e80ee20fd7f25c2`. Fast-forward push.
- **How it was built:** in a scratch export of `1b9f63537`, committed by plumbing (hash-object, mktree, commit-tree). No index, checkout, slot, branch or worktree was used. Slot w's `--check-reuse` refuses (files to preserve), so slot w was left untouched.
- **No Ada contact for this item.** Mac only.

## What changed (3 files, +250 lines)

- **`r1/c3/b4f_containment.py`** gains the deployed start of path 2:
  - **`watchdog_argv`.** With `lane_cgroup` the command is `/usr/bin/systemd-run --user --scope -p Delegate=yes --quiet --unit=b4f-lane-<digest16> -- <python> -I -B tools/b4f_containment_watchdog.py RUN_DIR DIGEST`. Without it, the bare watchdog command is used. `--scope` execs the payload, so the started pid is the watchdog's.
  - **`launch_contained`** runs this order: sealed plan, then path 2, then armed. It refuses **before starting anything** in three cases:
    - a production plan on Linux without `lane_cgroup`;
    - a lane plan when `systemd-run` is missing;
    - a proof plan offered for production.

    It then waits for `armed.external.json` on this digest, **from the started pid**. A path 2 that refuses inside the wrapper (no job sub-cgroup) is reported at once. With the lane cgroup, `check_armed_scope` requires two things:
    - path 2's own cgroup is `b4f-lane-<digest16>.scope`;
    - the job sub-cgroup is its direct child `b4f-job-<digest16>`.

    The result is recorded once in `launch.external.json` (O_EXCL, 0444): argv, pid, start identity, scope unit and cgroups.
  - **The start environment drops every `LD_*` name (C12).** It sets `XDG_RUNTIME_DIR` and `DBUS_SESSION_BUS_ADDRESS` defaults for the user manager, as the add. 95 Ada run did.
  - `start_external_watchdog`, `admit`, the watchdog and the sentinel are unchanged.
- **`tools/b4f_contained_launch.py RUN_DIR PLAN_SHA256 [--proof]`:** the command for the launch chain. It runs `launch_contained`, then `admit`.
  - It exits 0 with both records on stdout.
  - On any refusal it exits 4 and writes `refused.launch.json`.
  - Production is the default.
- **`r1/tests/test_b4f_contained_launch.py`:** 8 new tests.
  - the exact scope argv, and the unit bound to the digest;
  - the three refusals, each starting nothing (no armed, launch or admitted record);
  - the wrapper path, through a fake `systemd-run` that records what it gets and execs the payload:
    - the exact options;
    - no `LD_*` reaches it (an `LD_B4F_TEST` variable is set in the test);
    - the watchdog's refusal on a host without cgroup v2 surfaces as "refused to arm";
  - `check_armed_scope`: wrong scope, a job cgroup that is not a direct child, and missing records;
  - a full launch, admit and settle without the lane cgroup (proof mode);
  - the CLI's refusal record.

## Tests (Tier 2)

- **Affected set** (the new file plus `test_b4f_containment_cgroup.py`, `test_b4f_containment.py`, `test_b4f_containment_f93.py`, `test_b4f_proof_job.py`, `test_b4f_lane_launch.py`): **84 passed, 2 skipped** (`aff96.log`).
- **Full `r1/tests/test_b4f*.py` on the final code `036a0a298`: 568 passed, 2 skipped, exit 0** (`b4f-all96.log`, 121 s).
  - Harness `AR_HARNESS_ROOT` = a clean git checkout of `9bb416805175149eb87b71f28d77530572aa4bce` (status empty, ignored files included).
  - Compute venv: Python 3.12.8, pytest 9.2.0.
  - The same two Linux-only skips as at add. 95.
  - Earlier attempts in this turn failed **only** because the scratch export lacked data inputs: `paperC/seeds`, `docs/r1/reports/d3_g2_20261127`, `results/r1`, `docs/r1/authorizations`. After those paths were added from the same commit, the run was clean. No code changed between those runs.

## Not yet shown

- **The real `systemd-run --user --scope` start on Ada** through `launch_contained`: the pid identity across the `--scope` exec, and the armed cgroup = `b4f-lane-<digest16>.scope`. The add. 95 dry run used the same scope options, but around the whole driver. The next Ada CPU-only dry run should start path 2 through `tools/b4f_contained_launch.py --proof` with a hostile tree. It needs a valid receipt and 5-minute spacing.
- **Local's single re-check (-80 add. 31/32)** may take `036a0a298` instead of `1b9f63537`. The containment code paths it reviews (watchdog, sentinel, termination, settlement, admission) are byte-identical; only the start helper is added.

## Next

1. The Ada CPU-only dry run of the launch path (above).
2. The sidecar runtime: waiting on the Coordinator's choice in `20261220-75-96-sidecar-freeze`.

**GPU proofs wait for the owner. Job IDs:** none. No remote or local detached job is running.

## Digests at `036a0a298` (sha256)
See `SHA256SUMS` for the logs. Code:
- `r1/c3/b4f_containment.py` `ace4bf2c7e413e916d4211a742fb07bc59b9ac1af52912e76fd1d3552a017714` (was `c35f5bba…`; additions only)
- `tools/b4f_contained_launch.py` `da55ec304e9dd23658256c223a946c36589f9e19bf813a82b6f997962bbb6408` (new)
- `r1/tests/test_b4f_contained_launch.py` `02be6e23372c5b13071e6eadb659486be97894e42eb3a4ba4e038d0e825e1416` (new)
- unchanged: `tools/b4f_containment_watchdog.py` `f8eda073…`, `tools/b4f_injob_sentinel.py` `2ba534b4…`
