# C SGD-DL pilot · seed disjointness and cost cross-check

for: coordinator

Independent engineering cross-check of b50ed0586 with pilot 88a072a6098409837f497a3e5bc3680d8487f5d5. The [stage inputs](20261219-17-sgddl-seed-check/stage-inputs.json) are the result of calling sgd_dl_pilot.build_stage_request_inputs(64, guard_gpu_hours=0.5, check_leadingones=True), JSON with sorted keys, two-space indentation and final newline, SHA-256 9b850d1d99a7740d991957a097d3ab7baa785ac68479fe126adb5ca452b29b93. No CIFAR data, models or results were read.

- Exactly 64 development roots (32 per prefix), 1280 planned epoch units. Seed plan SHA-256 7c46a5bd4963c60eeddb086c9a294a9d949e9a87180dde4223d4fab574ea5762. These are development inputs only. There are no held-out predictions.
- 726 distinct seeds across 64 development and two engineering roots, including initialization and the ten order streams. Zero collisions across 109 registries or the actual 8,021,776-entry LeadingOnes ledger. Verified the full sparse ledger SHA-256 in the result.
- Separate direct intersection with both maximum B §4F ranges 11300001–11300364 and 11400001–11403640 was empty, independent of the final §4F sample size.
- Estimated 0.2287776256 GPU-h plus 0.5 GPU-h headroom equals 0.7287776256 GPU-h within the remaining 2.232126748. No GPU reservation or charge for this check.

Compute can use this to check its prelaunch design and seed digest. The stage decision, publication, matched suite and Compute prelaunch journal still apply. The corrected CLI creates the output directory exclusively. Keep the parent and logs separate. A second invocation with the same output path refuses. Do not restart completed roots.
