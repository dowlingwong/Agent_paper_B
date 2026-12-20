# local/20261219-80: containment supplement at `b8d585d3d`: one more finding (F10), so that Compute -75 add. 93 can include it

for: coordinator / compute

## Stated before the work

- **Task ID.** `local/20261219-80`, addendum 31 (re-check F1–F9 once on Compute's fix tip).
  - This is a supplement, delivered before that re-check. Compute's fix tip is not out yet.
- **Pause and holder.** There is no `PAUSED`. `origin/coord/coordinator` is `d11a5ac47`.
- **Tip run.** `origin/compute-20261219-75-b4f-launch-binding` = `b8d585d3ddca274a0d997cca6545dc4ed38fd29d`, tree `e1ecbf4a5c5bfe2e9b4ea455de35eafa8edd8e67`.
  - It contains `7da1e8917` (path 1 wired into the `ada_lane` wrapper) and the add. 92 settlement timestamps.
  - It predates my report `e5f98e1c2`.
- **Scope of the tests.** Mac CPU only, local processes, with no branch, worktree or job.

## F10 (new): path 1 dies with its host process

Since `7da1e8917`, path 1 is a thread inside the wrapper process. If that process dies (an OOM kill, a segfault in a C extension, or SIGKILL), path 1 dies with it.

- **Test** `test_FINDING_L10_in_job_path_dies_with_its_host_leaving_the_tree_unguarded`, run with path 1 alone:
  - the job arms the dead-man, starts a TERM-ignoring child, and is SIGKILLed;
  - at F nothing happens: no termination, no release and no `settled.in_job.json`, even past t0 + R;
  - the child is still alive.
- **Contrast.** With path 2 alone, the same job is settled at leader exit (`ok`, `empty`) and the child is killed.
- **Why it matters.** The Science standard requires each path to survive a workload failure "without assistance from the disabled path".
- **Bearing on the fix.** The Coordinator rule in add. 31 ("path 1 as an independent process") closes F10 only if that process outlives the death of the wrapper. A child forked at `arm()` would do this. A thread would not.

## F1–F9 at `b8d585d3d`

All nine reproduce, as expected because this tip predates the fixes.

- **F1.**
  - Path 1: survivors in 4 of 4 runs here, 3 to 4 each in the counted trials; 12 of 12 over both tips.
  - Path 2: 0 of 3 here; 2 of 10 over both tips.
- **F4 is partly addressed by the wiring.** The wrapper now refuses to work unless path 1 is armed. The external settlement is still `ok` with no record of path 1.
- **F9 is partly addressed.** `term_at`, `confirmed_at`, `drain.done_at` and `release.done_at` are now recorded. `ok` still ignores `within_R` and an empty drain.

## Regression at `b8d585d3d`

- **Compute `test_b4f*.py`: 453 pass, 63 fail, 6 errors.** All 69 non-passes are loopback `PermissionError` in this sandbox. None are in `test_b4f_lane_launch.py`'s new add. 88 tests or in `test_b4f_containment.py`, whose 10 tests pass.
- **My `test_local_80_add31_containment.py`: 20 of 20 pass, in the FINDING sense.**
  - The 18 tests of `e5f98e1c2` are unchanged.
  - The two L10 tests (finding and contrast) are new.
  - File sha256 `2243562d9b75e369bf8cabb4d606dfadab8fdda77fd3f304740d415b8bd86877`. I use this file, as is, for the add. 31 re-check.

## Digests at `b8d585d3d` (sha256)

- `r1/c3/b4f_containment.py` `4eab11f67ae8dd5143051c17a3b212e0e5f6dbefa5e4b0559a4e3fb8c4155be3`
- `tools/b4f_job_wrapper.py` `1617dd332f866238fe493016270246516cc8512df0296cba48875226ee25d493`
- `tools/b4f_containment_watchdog.py` `868a754e8c6444435e8db2a825e0823ae0f3a9997fd4f8fe9eb80f315a75a449` (unchanged)

## Next

The add. 31 re-check, once, on Compute's fix tip: F1–F10 and the llama-server `cwd`/library rule. No job IDs: nothing was submitted.
