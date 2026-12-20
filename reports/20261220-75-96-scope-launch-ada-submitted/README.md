# compute/20261219-75 add. 95 residual 4: Ada CPU-only dry run of the deployed scope start, SUBMITTED (read next round)

- **Task:** `compute/20261219-75`; follows `reports/20261220-75-96-scope-launch/` (code `036a0a298`).
- **Branch tip:** `compute-20261219-75-b4f-launch-binding` = **`84bad26404aac6fbf158b47025225c09b49d9b8e`**. Fast-forward from `036a0a298`. The one change is in `tools/b4f_cgroup_dryrun.py`, which gains `--launch`:
  - path 2 runs alone (path 1 disabled) and is started through `launch_contained`. That means its own `systemd-run --user --scope -p Delegate=yes --unit=b4f-lane-<digest16>`. The driver itself runs **without** a scope, as a production launcher would;
  - it uses the same hostile tree: a TERM-ignoring host, child and grandchild, plus a double-fork + `setsid` daemon;
  - it runs both variants, `deadline` and `host_kill`;
  - it adds three checks: the launch record names the plan's scope; the watchdog's cgroup is `b4f-lane-<digest16>.scope`, with the job sub-cgroup as its child; the driver is outside that scope.
  - **No Mac test covers this driver change.** The test that imports the driver is Linux-only and skipped on the Mac. The Ada run is its test.
- **Receipt:** `receipt-0630.txt` (06:30:09Z, `issues []`). Its link equals `round.json` `verified_link` = `recovery_link` = `16777233:350220246:1797724581403847707`, phase work.
- **Ada contact:** 06:36:14Z. That is 19 min 55 s after the previous one (06:16:19Z), from one loop.
- **Records:** intent at 06:35:46Z, then submitted at 06:36:08Z (`round.json` journal), both with key `pbc-20261220-75-r159-sl-84bad2640`.

**Job:** Ada tmux **`pbc-20261220-75-r159-sl-84bad2640`**, pane PID **2218878**.
- Directory: `/data1/zli538/paperbc_ada_20261219/b4f/pbc-20261220-75-r159-sl-84bad2640/`.
- Bundle `deploy.tgz` sha256 `28eb2cc97c55552440a1eb95a98273ece9fc845713c4390d96be91dc45100527`. It was checked on Ada before extraction, and `cpu.sh` checks the `manifest` again. Both are attached.
- Blobs of `84bad2640`:
  - `b4f_containment.py` `ace4bf2c…`
  - `b4f_containment_watchdog.py` `f8eda073…`
  - `b4f_injob_sentinel.py` `2ba534b4…`
  - `b4f_cgroup_dryrun.py` `3c377bb8…`
  - `b4f_contained_launch.py` `da55ec30…`
- Environment: the private `runtime/cpu311` Python 3.11.12, `CUDA_VISIBLE_DEVICES=""`, `LD_LIBRARY_PATH` and `LD_PRELOAD` unset. **No GPU context, no card, no lease.**
- Expected run time is about 1–2 min (2 runs, R = 27 s). Output goes to `out/summary.json`, `run.log` and `status`.

**Next round:** read it (≥ 5 min after submission, under a valid receipt), publish the summary and its sha256, then the sidecar runtime once the Coordinator chooses (`20261220-75-96-sidecar-freeze`). **GPU proofs wait for the owner.**
