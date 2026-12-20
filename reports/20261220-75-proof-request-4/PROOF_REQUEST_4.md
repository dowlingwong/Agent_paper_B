# proof request 4 · compute/20261219-75 add. 105 item 3 / add. 106 · §4F GPU containment proof 4 of 8

**Nothing is submitted before `coord/coordinator:reports/20261220-proof-receipts/proof-4.txt` exists and names this request.**
Serial after proof 3; one proof at a time per card.

| Field | Value |
|---|---|
| Proof | **4 of 8** (short proofs in the order 95, 339, 501 s, each path alone) |
| Span | `short_364`: **T = 339 s, R = 364 s**, F = t0 + 343 s, hard end t0 + 364 s |
| Path left enabled | **external (path 2) alone**; in_job (path 1) disabled in the sealed plan; path 2 starts through `launch_contained` in its own scope `b4f-lane-<digest16>` and spawns the wrapper |
| Plan | sealed by `b4f_proof_launch.py run` at t0; the receipt binds the template, re-verified before sealing. **Template sha256 `d581195691052fb1c3910b7ae3bf65dd8f85ee08ac464bdbc0e50c2e08ec5e8f`** (`proof-04-t339-external.json`, r170). The sealed digest is reported with the submission |
| Code tip | **`be3470c1a3782a9901d0d13bec15f10425e213b7`** (as request 1) |
| Bundle | `code.tgz` **`acf19556caab6169bfd7bbd54011280fea22ec44eea798c341c832ee08b3114c`**, read-only at `b4f/proof-code/acf19556caab6169/`, manifest re-verified by the runner |
| Runtimes | `runtime/venv-9bb4168` (wrapper, containment); `runtime/trackp-gpu-50238e5a` (hold, S2a `53354e84…`) |
| Placement | `ada_lane`, lane/unit id `proof-04-t339-external`; frozen order **5 → 6 → 7 → 4** under the lane lock, pinned probe `3085c279…`; busy set = hold |
| Ledger after the debit (requests 1–4 debited at R) | increment **62,260 GPU-s** left; charged 3,992 GPU-s; balance vs 64.012778 GPU-h = **226,454 GPU-s (62.903889 GPU-h)**; no headroom (add. 106): a retry or an overrun beyond R is a STOP |
| Remote job | tmux `pbc-20261220-75-proof04-d5811956`, runner `proof04.sh` (here), same shape as request 1 |

Evidence and verdicts as in request 1 (`receipt.json`). Decision points: as in request 1.

wait: none (awaiting the receipt)
