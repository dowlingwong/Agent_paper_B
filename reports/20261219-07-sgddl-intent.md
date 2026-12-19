# Compute -77 prelaunch journal for the TASL-7 restoration check

for: coordinator

Copy to Compute at next dispatch. Coordinator ebb2c7f90 Addendum 4 grants Codex this unit only.
State INTENT, single attempt pbc-20261219-77-restore-01, remote TASL-7 under ~/r1_tracks/ of that name.
Reserve 0.500 GPU-h of the 2.25 GPU-h Paper C sublimit including failure. No automatic replay.
No previous -77 attempt or active lease. Dedicated GPU 0 (UUID ending 4b92654babb1), CPUs 4–7
via nonblocking r1_locks/gpu0.lock and cpus-4-7.lock, 1700 s task timeout, 10 s kill grace.
Use the isolated torch312 interpreter (Python 3.12.16 torch 2.6.0+cu124 numpy 2.5.4)
on the pinned runner 821ad18f54f610b484ac81fceb20ffeffd3c66bb. Training batches 1–5 staged, symlinks denied, all five
official digests passed. No other dataset files staged or read. No evaluation, fit, §4A or D.3c job.
Two engineering roots, live fork and two fresh reloads per action, 100 epochs total.
Both registries, D.3 and protected ranges checked by dacbench_screen.exclusions at the deployed
pin (110 ranges). All 22 streams plus their low 32 bits are unique and disjoint from these ranges
and all 8,021,776 B screen seeds. No scientific prediction map opened.
SHA-256 receipts before launch

- Forecast and design DACBENCH_DEFINITIONS_20261215.md 312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234
- Preflight 050b895e272937ab319b00b582b7cb63ee331361c353af730ca8cf0e6a04691f
- Train manifest 54088592740e2d8fa81127e5d4f95c808451ab4c8fbe0faa29dccd31b90df8dc
- Deployment manifest 36f69abe13ddfdd21f6e4bd3bbc898b43c98e65614fbbd914dfe508ff4da441d
- Launcher f22535141c51fef6309b97a41886ca15a26ea75d1dd85d0f173660c5ef580ba2

Run once by tmux of the same name with an outer 1770 s limit. Preserve results, exit.status,
lease timestamps and receipts on TASL-7. Return measured cost and release ownership after receipt.
