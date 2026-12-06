# local/20261206-11 — Exp 3: dev-only fix for the pinned worker-sandbox mount defect (PRIORITY 2; unblocks the CIFAR pilot)

Compute's STOP (`compute-20261206-05-exp3-stop` @ b2a7c1fa): attempt `qwen4_35b_a3b-33110101-a1` failed 2.4 s in at the read-only root remount in
`src/autoresearch/trackg/node_lib/ar_isolated.py` (harness `cbf7a003`, sha256 37d99ab0…): `libc.mount(None, b"/", None, flags)` passes four
arguments to the five-argument `mount(2)`; on Ada the unset `data` pointer is non-zero → EFAULT. 0 calls, 0 runs, 0 audits; both servers and the
17-check preflight passed.

Fix it inside the Exp 3 **validation-only** harness patch (`docs/r1/proposals/qwen4_cifar10_pilot_20261206/validation_only.patch`), not the signed
evidence pin: add the missing `None` data argument (and check every `libc.mount` call in the file has five arguments), with a test that would fail on the
four-argument form; re-pin the spec's patch/kit digests (`validation_kit_frozen_sha256` etc.) in a new SPEC revision; keep all other spec values
(starts, seeds, controller, budgets, audits) unchanged. Note in the record that the same latent defect exists in the evidence harness pin and may bite
any future sandboxed run on Ada (for the coordinator to carry to Paper B planning). Independent tier-E review (the coordinator also routes one);
then Compute reruns from a fresh preflight and smoke. No waiver of the worker sandbox.
