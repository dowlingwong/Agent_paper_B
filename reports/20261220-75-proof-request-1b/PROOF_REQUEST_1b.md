# proof request 1b · compute/20261219-75 add. 112 · §4F GPU containment proof 1 of 8 (re-attempt series b)

**Nothing is submitted before `coord/coordinator:reports/20261220-proof-receipts/proof-1b.txt` exists and names this request.**
Order: **1b and 2b first** (add. 112); this request is submitted only after its receipt. Proofs run serially; never two at once.

| Field | Value |
|---|---|
| Proof | **1 of 8** (series b; supersedes request 1, whose receipt was revoked; template 30a30255… at be3470c1a is void) |
| Tag | **`proof-01b-t95-injob`** (lane id = unit id; reserved prefix `proof-`; proof root `b4f/proofs/proof-01b-t95-injob/` does not exist yet) |
| Span | `control_120`: **T = 95 s, R = 120 s**, F = t0 + 99 s, hard end t0 + 120 s |
| Path left enabled | **in_job (path 1) alone**; external disabled in the sealed plan |
| Plan | sealed by `b4f_proof_launch.py run` at t0; the receipt binds the **template**, which `run` re-verifies before sealing. **Template sha256 `754cabd2a947b7740aa8374f88073415c6109ffe5b9bc42fa2eccb20f324e714`** (`proof-01b-t95-injob.json`, rendered on Ada by job `pbc-20261220-75-r175-render-1efe727b`, evidence in `reports/20261220-75-112-render-1efe727b/`). The sealed plan digest is reported with the submission. |
| Code tip | **`1efe727b82b3366eb6df3a1fd2e83624a8431195`** (Local ACCEPT -80 add. 38–40, `coord/local` ad9a3b2b2: launcher A–F, start-identity fix, lane run root in `production_binder`) |
| Bundle | `code.tgz` sha256 **`4f163556f3cd6c9b06893f34f3d67a9c786253eadc582ee68a7db418c1001603`** (manifest `091512c4e9ca0deb…`, 79 files), stored read-only once at `b4f/proof-code/4f163556f3cd6c9b/` (node-local `/data1`, owner canon f9c235462); the runner re-verifies the manifest before start |
| Runtimes | wrapper/containment `runtime/venv-9bb4168` (3.11.12, lock-exact); hold service `runtime/trackp-gpu-50238e5a` (S2a `53354e84b613821a…`, re-hashed at render and again before the service spawns) |
| Placement | `ada_lane`; binder **frozen order 5 → 6 → 7 → 4**, pinned busy probe, under the lane lock; first completely idle card only; a busy set is a **hold** (no lease, no card), never a shared card |
| Lane root | created by `production_binder` (exclusive `mkdir` 0700 under the lanes-parent lock) only in the `first_k` case (add. 109) |
| First step | the hold service's **CUDA initialisation on driver 545** (the first real GPU step of the proof series); failure → no readiness → the lane start fails, the lease is removed → **STOP and report** |
| Ledger after this debit (cumulative, series b) | proof increment 63,228 → **63,108 GPU-s** remaining; charged 3,024 + 120 = **3,144 GPU-s**; balance vs 64.012778 GPU-h = **227,302 GPU-s (63.139444 GPU-h)**; no retry room (a failure or overrun is a STOP → Coordinator → owner) |
| Remote job | tmux `pbc-20261220-75-proof01b-754cabd2`, runner `proof01b.sh` (this directory, sha256 in SHA256SUMS): `env -i` allowlist → `systemd-run --user --scope -p Delegate=yes --unit=<key>` → `b4f_proof_launch.py run`; intent before, submitted after (key = stable name) |
| Spacing | ≥ 5 min since the last Ada contact (guard), one loop; card probes ≤ 1 per 30 min until a card among 4–7 is idle (add. 111/112) |

**Evidence the run writes** (`b4f/proofs/proof-01b-t95-injob/receipt.json`, `run/`, `job/proof_job.json`, `hold.json`): bound code manifest,
sealed configuration, placement and identities (lane journal, billed UUID = hold UUID = CUDA_VISIBLE_DEVICES = post-probe UUID =
bound UUID), sealed deadline; specific production-refusal reason; hold tree alive and card busy before F (one pinned probe row);
observed inertness of the disabled path; TERM at F; tree gone by F + 5; drain by F + 15; release confirmed by F + 18; settlement
within R by the enabled path; cgroup killed and empty; nothing alive after; card idle after; lease released; billed card-seconds
from the C8 marker / lease creation to release. Short proof: no wait entry; the result is committed after the read.

wait: none (nothing running for this proof; awaiting the receipt)
