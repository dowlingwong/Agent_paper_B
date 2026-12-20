# Pre-receipt prerequisites before the first new receipt · compute -75 add. 126

Under Science ruling `20261220-4f-ada-reservation-draft-r3`, items 1–4: every prerequisite that rev 3 placed
before `proof-2c.txt` now applies **before the first new receipt**, which is the fresh in-job proof. Status at
20 Dec 2026, 16:30 CET, from published records only. Compute has made no Ada contact for this table.

| # | Prerequisite (ruling item) | Owner of the step | Current status | Evidence / where |
|---|---|---|---|---|
| 1 | Owner authority: new unique proof ID, T 95 / R 120, zero retries (1) | owner | **NOT GIVEN** | add. 126; owner decides |
| 2 | Additional allowance: at least 29.254 GPU-s plus applicable overhead; planned R 63,228 against 63,198.746 GPU-s (1) | owner | **NOT GIVEN** | rev 3a, owner section |
| 3 | Site charges and payer confirmed, including full-window billing (96,600 GPU-s would exceed the balance by 33,401.254) and contingencies (1) | owner / administrator | **OPEN**: request not sent | rev 3a §5 |
| 4 | Reconcile attempts, intents, jobs, leases, receipts, spend and site charges (1) | Coordinator, with Compute data | **OPEN** for the new receipt | ledger `b4f-engineering-ledger.json`; 1b and 2b settled (add. 114) |
| 5 | Exact stage ACCEPT, PLAN entry and technical prerequisites (1) | Science, Coordinator | **OPEN** | — |
| 6 | **Deployed exclusion** on 195:7 through written hand-back, verified by the administrator before protected entry (2) | administrator | **NOT DEPLOYED**: request held, not sent | rev 3a §3.1–3.3 |
| 7 | **Denial evidence**: dated policy plus a controlled or matching denial record (2) | administrator | **NONE** | rev 3a §3.3 |
| 8 | **Failure arrangements**: delayed hand-back, incident custody, bounded charges (2) | administrator / owner | **NOT CONFIRMED** | rev 3a §3.4, §5 |
| 9 | Local acceptance of the **final launcher**, which enters the authorized cgroup or slice (2) | Compute → Local | **NOT WRITTEN**: depends on the cgroup the administrator names. Today the runner uses `systemd-run --user --scope -p Delegate=yes` | `PORTABILITY_1B_VS_FINAL_GUARDED_LAUNCH.md` §6 |
| 10 | Local acceptance of the **final monitor**: wiring, deployment outside the job's kill subtree, ownership reconciliation, stop rules (2, 3) | Compute → Local | **PARTIAL**: monitor and diagnostic code accepted **inactive** (Local, 182da5b23); **no wiring, no deployment** outside the kill subtree | `b4f_occupancy.py` (inactive); add. 119 |
| 11 | Checks and monitor **outside the job's kill subtree**, inside the authorized workload (3) | Compute → Local; administrator for the placement | **DESIGN ONLY** (rev 3 §3.1) | rev 3a §3.1 |
| 12 | **L1**: real readers run once on Ada, read-only (`read_identity`, `nvidia-smi` on the job's PATH, `-q`, the driver `information` file, `os.major/minor` of `/dev/nvidia7`, `--query-compute-apps`) (2) | Compute | **NOT DONE**: due with the next Ada contact (≥ 5 min spacing, link checks) | add. 125 |
| 13 | **R1**: the template carries `reservation` = {path, sha256} of the record in force (2) | Compute | **CODE READY** (`b4f_proof_launch.py render --reservation-path/--reservation-sha256`; Local ACCEPT 22ad4eeb4). **The record does not exist** | add. 122 B, 125 |
| 14 | **R2**: the record's `not_after` covers the post-release idle check and the written hand-back (2) | Compute / Coordinator | **OPEN**: no record. The guard enforces only `need_until = F + 21 = t0 + R`. Coverage beyond t0 + R is a check on the record by the operator; enforcing it in code would be a guard change for Local | `b4f_job_wrapper.py` `_reservation_guard`; `b4f_containment.py` `TAIL_S = 21` |
| 15 | **Pinned final bundle** (code manifest including `b4f_reservation.py` and the launcher change) (2) | Compute | **NOT BUILT**: the code tip is `5d415d16d` (= the guard tip `21dfb92d8` plus tests); the launcher change (#9) is pending | add. 124 item 3 §1 |
| 16 | **Pinned services**: hold service spec, runtimes `venv-9bb4168` and `trackp-gpu-50238e5a` (S2a `53354e84…`) (2) | Compute | **AVAILABLE**: `render` re-hashes and refuses on any difference. Not re-rendered for the new receipt | 1b launch config; add. 112 |
| 17 | **Pinned policy**: the administrator's exact device rule and scope (2) | administrator | **NONE** | rev 3a §3.3 |
| 18 | **cgroup delegation and kill permissions** under the authorized cgroup (2, rationale) | administrator → Compute → Local | **UNKNOWN**: 1b proved them only under `user@1008.service/app.slice/<scope>` | `PORTABILITY_1B_VS_FINAL_GUARDED_LAUNCH.md` §6 |
| 19 | **Monitoring cadence and tolerances** frozen: cadence (code ≤ 1 s, default 0.5 s, gap slack 0.5 s), idle baseline (2) | Science / Local | **NOT FROZEN**: candidates only | `b4f_occupancy.py` L55–58 |
| 20 | **F6**: the unattributed-memory tolerance T, measured and justified for the bound UUID and the planned contexts (2; SHARE-1 item 5) | Compute (measurement) → Science | **OPEN**; blocks exposure. 16 MiB is a candidate, not carried over | `MISSING_DATA_RULE_DRAFT` rev 3, F6 |
| 21 | First-idle order, and STOP on a mismatch with index 5 / `GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d` / A1:00.0 / 195:7 (2) | Compute | **CODE READY** (guard; Local ACCEPT 22ad4eeb4, inactive until R1) | add. 122 B |
| 22 | Per-proof checks 1–4 before each proof and the ledger reconciled before each receipt (4) | Compute, Coordinator | **PROCEDURE DEFINED** (rev 3a §4). Probes exist (identity probe add. 121, pinned whole-card busy probe). They must run inside the authorized workload (#11) | rev 3a §4 |
| 23 | Fresh proof acceptance criteria = 1b's complete list (3) | Compute (receipt builder) | **CODE READY**: the same 20 items (add. 108/114), with F = t0 + 99, TERM at F, tree gone by F + 5, drain by F + 15, attributed release by F + 18, settled by t0 + 120, billing and post-release idle | add. 114 |
| 24 | A verified PASS of the fresh proof before 2c, on the same relevant configuration (4) | Coordinator / Science | **PENDING** the fresh proof | ruling item 4 |
| 25 | Shared fallback | — | **NONE**: no shared stage is cleared (add. 124) | — |

**Summary.** None of the external prerequisites (#1–8, #17) exists. Of Compute's own items:
- **ready in code:** #13, #21 and #23;
- **due at the next Ada contact:** #12 (L1);
- **blocked on the administrator's mechanism:** #9, #11, #15 and #18;
- **frozen by Science or Local:** #19 and #20.

**Every receipt stays blocked.**
