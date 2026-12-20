# proof request 1 · compute/20261219-75 add. 105 item 3 · §4F GPU containment proof 1 of 8

**Nothing is submitted before `coord/coordinator:reports/20261220-proof-receipts/proof-1.txt` exists and names this request.**

| Field | Value |
|---|---|
| Proof | **1 of 8** — the first of the six short proofs (order 95, 339, 501, each path alone; then the long pair) |
| Span | `control_120`: **T = 95 s, R = 120 s**, F = t0 + 99 s, hard end t0 + 120 s |
| Path left enabled | **in_job (path 1) alone**; external (path 2) disabled in the sealed plan |
| Plan | sealed by `b4f_proof_launch.py run` at t0 = launch; the receipt binds the **template** (everything but t0/F/hard end), which `run` re-verifies before sealing. **Template sha256 `30a302552dd4bd41559bfc94e52b2179be948b43f8ffa8ce6dc4695d26ea6f7c`** (`proof-01-t95-injob.json`, rendered on Ada by r170). The sealed plan digest is reported with the submission. |
| Code tip | **`be3470c1a3782a9901d0d13bec15f10425e213b7`**; containment, wrapper, settle, lane and services modules byte-identical to 59629ee80 (Local ACCEPT); Ada CPU dry run PASS 14/14 (r169) |
| Bundle | `code.tgz` sha256 **`acf19556caab6169bfd7bbd54011280fea22ec44eea798c341c832ee08b3114c`**, stored read-only once at `b4f/proof-code/acf19556caab6169/` (node-local `/data1`), manifest re-verified by the runner before start (owner canon f9c235462) |
| Runtimes | wrapper/containment `runtime/venv-9bb4168` (3.11.12, lock-exact); hold service `runtime/trackp-gpu-50238e5a` (S2a `53354e84…`, re-hashed at render and again before the service spawns) |
| Placement | `ada_lane`, lane id `proof-01-t95-injob`, unit id `proof-01-t95-injob`; binder **frozen order 5 → 6 → 7 → 4** (`GPU-5357dc5f…`, `GPU-3b36edea…`, `GPU-3719bd35…`, `GPU-379470db…`), pinned busy probe `3085c279…`, under the lane lock; first idle card only; a busy set is a **hold** (`proof_job.json` status `held`, no lease, no card) |
| Isolation at acquisition | the binder's probe (every user's processes, contexts, memory above 5 MiB idle, utilisation, every lease) under the lane lock immediately before the lease; never another user's process |
| First step | the hold service's **CUDA initialisation on driver 545**; failure → no readiness → the lane start fails, the lease is removed → **STOP and report** |
| Ledger after the debit | proof increment 63,228 → **63,108 GPU-s** remaining; total charged 3,024 + 120 = **3,144 GPU-s**; balance vs 64.012778 GPU-h = **227,302 GPU-s (63.139444 GPU-h)**, of which 45.609445 GPU-h stay reserved for the pre-increment quote lines (`reports/b4f-engineering-ledger/b4f-engineering-ledger.json`) |
| Remote job | tmux `pbc-20261220-75-proof01-30a30255`, runner `proof01.sh` (in this directory, sha256 in SHA256SUMS): `env -i` allowlist → `systemd-run --user --scope -p Delegate=yes --unit=<key>` → `b4f_proof_launch.py run`; intent before, submitted after (key = stable name) |
| Spacing | ≥ 5 min since the last Ada contact (guard), one loop |

**Evidence the run writes** (`<proofs>/proof-01-t95-injob/receipt.json`, plus `run/` records, `job/proof_job.json`, `hold.json`):
bound code (manifest), configuration (`launch_config.json` with the sealed digest), placement and identities (lane journal,
UUID, pids with start identities), sealed deadline; production refusal; TERM at F; tree gone by F + 5; drain by F + 15;
release confirmed by F + 18; settlement within R; cgroup killed and empty; other path untouched; CUDA context held before F,
cleared; workload failure survived; re-sessioned orphan; nothing alive after; card idle after (post-probe); lease released;
billed card-seconds (acquisition → release). Short proof: no wait entry; the result is committed after the read.

## Decision points for the Coordinator (before the receipt)

1. **Proof lane roots in the production `lanes/` parent.** The proof job (Local-accepted wrapper) binds through
   `production_binder(lane_id)`, hard-wired to `b4f/lanes/`, the registry `b4f/leases/` and the markers `b4f/lane-markers/`.
   So proof 1 creates `lanes/proof-01-t95-injob/` and the permanent, append-only C8 marker `lane-markers/proof-01-t95-injob`
   (the first marker ever; `lane-markers/` does not exist yet). `durable_starts` counts any lanes-parent entry that *starts with*
   a lane id as start evidence of that lane, so the launcher refuses lane ids without the reserved prefix `proof-`.
   - **(a) recommended:** accept this, and add to 8h r3 that no production lane id may start with `proof`.
   - (b) a separate proofs parent: needs a wrapper change and Local's re-check before proof 1.
2. **No retry room.** The planned R sum equals the increment (63,228 s). Proof 1 is also the first end-to-end run of the
   binder → lease → hold service → drain → release on a real card (these parts have unit coverage only; a CPU rehearsal cannot
   exercise them). A failure there spends at most R = 120 GPU-s, and any retry needs a new receipt and a budget ruling.
   I recommend running proof 1 as it is (short and cheap) rather than adding a test-only rehearsal entry.

wait: none (nothing running; awaiting the receipt)
