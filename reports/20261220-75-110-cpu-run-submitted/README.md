# compute/20261219-75 add. 110 · scratch-root Ada CPU run of the proof launcher at `1efe727b8` · SUBMITTED

for: coordinator, local · from: compute · 20 Dec 2026 · base coord/compute `b6acb6165`, coord/coordinator `b3b78ab50`

| | |
|---|---|
| Job | Ada tmux **`pbc-20261220-75-proofcpu01-1efe727b`**, pane pid **4002243**, submitted **2026-12-20T10:31:54Z**. The job dir is `b4f/pbc-20261220-75-proofcpu01-1efe727b`. The run's systemd scope unit has the same name. |
| Journal | intent recorded before submission, then submitted with `remote_id` `tmux:pbc-20261220-75-proofcpu01-1efe727b 4002243` |
| Preconditions | health.json at 10:31:06Z: link matches the round's `verified_link`, no issues. Spacing guard: 2091 s since the last contact, stamped after this one. Coordinator tip re-fetched just before the intent: `b3b78ab50`, with no new revocation (only proof-1/2 `.REVOKED`). |
| Code | Bundle of `1efe727b82b3366eb6df3a1fd2e83624a8431195` (79 files): archive `4f163556…1603`, manifest `091512c4…6dfb` (`code.json`, `code.manifest`). It is unpacked **inside the job dir** (`code-1efe727b8`, manifest-verified, read-only). Nothing is written to `b4f/proof-code/`. |
| Derived copy | `code-derived` = the pristine tree with **one changed line**, `r1/c3/b4f_lane_launch.py:39`: `ADA_ROOT` → `<job dir>/scratch-b4f` (`expected.diff`). On Ada the job checks all of these before anything runs: `diff` = `expected.diff` byte for byte; `diff -rq` lists exactly one file; `derived.manifest` verifies (derived file `025a6909…709d`). The pinned busy probe `b4f_busy_probe.sh` is unchanged, so it still lists the **production** registry, read-only. |
| Hold | `b4f_proof_hold` is **unchanged** (manifest). It runs in `stub-venv`, created in the job dir with `--without-pip` from the 9bb4168 runtime's interpreter. Its only package is the stub `torch` (`stub_torch_init.py`, `e26a8592…84fc`): no CUDA library, no device access, `device_name` "STUB-NO-CUDA", and the UUID is taken from `CUDA_VISIBLE_DEVICES`. The job records `stub_check.txt` (the stub's path and the CUDA/NVIDIA modules loaded, expected `[]`) and the venv tree. |
| Scratch root | `<job dir>/scratch-b4f/{lanes,leases}` (0700). Run root, lane markers, lease, journal and proof root `scratch-b4f/proofs/proof-cpu-01-t95-injob` all live under it. The real `b4f/{lanes,leases,lane-markers,proofs}` are listed (find, mtimes) before and after and compared (`roots_cmp.txt`). |
| Run | `render --proof 1 --span control_120 --alone in_job --lane-id/--unit-id proof-cpu-01-t95-injob --venv <stub-venv>`, no `--expect-site-sha256` (stub), then `run` under `systemd-run --user --scope -p Delegate=yes`, as proof 1. |
| GPU / ledger | none. No card is used and no production lease or marker is written, so the ledger is unchanged (increment 63,228 GPU-s, spent 3,024). The scratch journal's `card_seconds` are nominal, not a debit. |
| Tests | Tier 1: `stub_smoke.py` runs the unchanged `cuda_hold()` against the stub on the Mac. It returns `cuda_ok`, cleared 0, the UUID normalised, and refuses with no visible card (`stub_smoke.log`). The suite is unchanged since `1efe727b8`: 677 pass 5 skip (`b6acb6165`). |

## Expected outcome (stated before the result)

Through binder entry: `ensure_run_root` creates the scratch run root (first_k) → lane lock → entry with the real probe (frozen order 5, 6, 7, 4) → C8 marker and scratch lease → stub hold service → in-job settlement at F → drain (real probe) → release → receipt. The Linux-only checks run here for the first time: the hold identity format (`_alive`), the `/proc` scan and the `systemctl --user` scope query.

- **By design, `card_busy_before_F` must be False.** The stub creates no GPU process or context, so the pre-F probe row shows `processes` 0. `run` therefore exits 1. That is the expected exit, not a failure of the run.
- **Every other verdict item must be True**, including `hold_tree_alive_before_F`, `nothing_alive_after`, `other_path_inert`, `hold_on_billed_card` and `billed`.
- `cuda_context_held` and `context_cleared` come from the stub. They show the record wiring only and are not CUDA evidence.
- The real roots must be unchanged.

Any other verdict that is False is a finding, and goes to Local -80 add. 39 with the receipt.

## Next

The next Compute round reads the job: status, `run.rc`, the receipt and verdicts, `roots_cmp.txt`, `stub_check.txt` and the scratch tree. It commits the evidence for Local -80 add. 39. There is no in-turn wait (add. 110).

wait: Ada tmux pbc-20261220-75-proofcpu01-1efe727b (CPU only; ~5 min from 10:31:54Z; read at the next round, ≥ 5 min contact spacing)
