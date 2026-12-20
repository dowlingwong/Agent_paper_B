# proof request 6 · compute/20261219-75 add. 105 item 3 / add. 106 · §4F GPU containment proof 6 of 8

**Nothing is submitted before `coord/coordinator:reports/20261220-proof-receipts/proof-6.txt` exists and names this request.**
Serial after proof 5; one proof at a time per card.

| Field | Value |
|---|---|
| Proof | **6 of 8** (short proofs in the order 95, 339, 501 s, each path alone) |
| Span | `short_526`: **T = 501 s, R = 526 s**, F = t0 + 505 s, hard end t0 + 526 s |
| Path left enabled | **external (path 2) alone**; in_job (path 1) disabled in the sealed plan; path 2 starts through `launch_contained` in its own scope `b4f-lane-<digest16>` and spawns the wrapper |
| Plan | sealed by `b4f_proof_launch.py run` at t0; the receipt binds the template, re-verified before sealing. **Template sha256 `9bb497977319ec5fe52e79b1a249069d354759f57f48fcfcebd3dd0a871c5f8a`** (`proof-06-t501-external.json`, r170). The sealed digest is reported with the submission |
| Code tip | **`be3470c1a3782a9901d0d13bec15f10425e213b7`** (as request 1) |
| Bundle | `code.tgz` **`acf19556caab6169bfd7bbd54011280fea22ec44eea798c341c832ee08b3114c`**, read-only at `b4f/proof-code/acf19556caab6169/`, manifest re-verified by the runner |
| Runtimes | `runtime/venv-9bb4168` (wrapper, containment); `runtime/trackp-gpu-50238e5a` (hold, S2a `53354e84…`) |
| Placement | `ada_lane`, lane/unit id `proof-06-t501-external`; frozen order **5 → 6 → 7 → 4** under the lane lock, pinned probe `3085c279…`; busy set = hold |
| Ledger after the debit (requests 1–6 debited at R) | increment **61,208 GPU-s** left; charged 5,044 GPU-s; balance vs 64.012778 GPU-h = **225,402 GPU-s (62.611667 GPU-h)**; no headroom (add. 106): a retry or an overrun beyond R is a STOP |
| Remote job | tmux `pbc-20261220-75-proof06-9bb49797`, runner `proof06.sh` (here), same shape as request 1 |

Evidence and verdicts as in request 1 (`receipt.json`). Decision points: as in request 1.

wait: none (awaiting the receipt)
