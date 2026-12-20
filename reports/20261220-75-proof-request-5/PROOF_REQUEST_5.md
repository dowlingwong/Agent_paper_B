# proof request 5 · compute/20261219-75 add. 105 item 3 / add. 106 · §4F GPU containment proof 5 of 8

**Nothing is submitted before `coord/coordinator:reports/20261220-proof-receipts/proof-5.txt` exists and names this request.**
Serial after proof 4; one proof at a time per card.

| Field | Value |
|---|---|
| Proof | **5 of 8** (short proofs in the order 95, 339, 501 s, each path alone) |
| Span | `short_526`: **T = 501 s, R = 526 s**, F = t0 + 505 s, hard end t0 + 526 s |
| Path left enabled | **in_job (path 1) alone**; external (path 2) disabled in the sealed plan; the wrapper is spawned into the job sub-cgroup of the launcher's delegated scope and arms the in-job sentinel |
| Plan | sealed by `b4f_proof_launch.py run` at t0; the receipt binds the template, re-verified before sealing. **Template sha256 `6a80df7b6e5409ed116bf91c5b995c865625acf2093c6aa6a67cf5134bb303f3`** (`proof-05-t501-injob.json`, r170). The sealed digest is reported with the submission |
| Code tip | **`be3470c1a3782a9901d0d13bec15f10425e213b7`** (as request 1) |
| Bundle | `code.tgz` **`acf19556caab6169bfd7bbd54011280fea22ec44eea798c341c832ee08b3114c`**, read-only at `b4f/proof-code/acf19556caab6169/`, manifest re-verified by the runner |
| Runtimes | `runtime/venv-9bb4168` (wrapper, containment); `runtime/trackp-gpu-50238e5a` (hold, S2a `53354e84…`) |
| Placement | `ada_lane`, lane/unit id `proof-05-t501-injob`; frozen order **5 → 6 → 7 → 4** under the lane lock, pinned probe `3085c279…`; busy set = hold |
| Ledger after the debit (requests 1–5 debited at R) | increment **61,734 GPU-s** left; charged 4,518 GPU-s; balance vs 64.012778 GPU-h = **225,928 GPU-s (62.757778 GPU-h)**; no headroom (add. 106): a retry or an overrun beyond R is a STOP |
| Remote job | tmux `pbc-20261220-75-proof05-6a80df7b`, runner `proof05.sh` (here), same shape as request 1 |

Evidence and verdicts as in request 1 (`receipt.json`). Decision points: as in request 1.

wait: none (awaiting the receipt)
