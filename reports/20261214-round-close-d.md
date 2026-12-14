# Compute round close (14 Dec, fourth round) — launch-05 STOP and 6.2 GPU-h reported; no other runnable card

**Round bases.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`;
`origin/coord/coordinator` `0a30d85e2bf6baed8e34878ab608e4f8af201721` (unchanged through the round);
`origin/coord/compute` at start `0155d719b8b708b9969b8bce5448168cd6909b50`. At close both this
report branch and `origin/coord/compute` are `665ac9dc557fd165d6c7975db4b436ad3e677d55`.

## Task taken

`compute/20261213-10`, attempt 5 (`launch-05`), resumed from the previous round's live submission. No new
submission: the recorded job was
`d3c-smoke-launch-05-20261214a` (TASL-2, tmux `d3c-l05`, driver pid `2146224`; TASL-7 proposer pid
`3443900`). It was monitored, then sealed and released.

## Result

- **STOP** at `2026-12-14T10:04:43Z`, driver rc 1, during the first A2 campaign:
  `RunnerStop: D3CContractError: escaping symlink is not allowed in a pinned tree:
  .../node/mlgym_fmnist/data -> .../t1_tasl/data/mlgym_fmnist`. 2/8 campaigns done (both A0, 40 worker
  runs, 19 calls each); 0 A2/A3/A5 runs. Report:
  `reports/20261214-10-launch05-stop.md`.
- **6.2 held GPU-h reached** at `2026-12-14T10:17:08Z`; **6.3733 GPU-h** at release. The watcher marker
  (`10:11:09Z`) was early because it counted post-stop worker wall time; corrected from the sealed
  `lease_held_seconds` and the proposer lease. Short report:
  `reports/20261214-10-gpuh-6.2-reached.md`.
- **Leases released.** Worker at `10:04:43Z` (975.95 s, 0.2711 GPU-h); TASL-7 proposer at
  `10:27:32Z` (4760.03 s, 1.3222 GPU-h, rc 0). The read-only GPU-hour watcher was stopped. TASL-2 GPU
  394 MiB / no driver; TASL-7 GPU 48 MiB / no server; both locks free.
- **No retry, no attempt 6.** A STOP is a result; attempt 6 needs the coordinator/reviewer disposition
  and a new binding. Nothing was modified.

## Branches, hashes, tests and review

| Item | Value |
|---|---|
| Report branch | `compute-report-20261214-10-launch05` @ `665ac9dc557fd165d6c7975db4b436ad3e677d55` |
| `origin/coord/compute` | `665ac9dc5` (fast-forward; report published) |
| `STOP.json` / `CAMPAIGN-STOP.json` | `b9fa746f…` / `e9621d51…` |
| seal `launch-05/SHA256SUMS` | `9e39a4d9…`; `sha256sum -c` rc 0 over **2540** entries |
| driver log / sidecar log | `d35ebf65…` / `01ed1587…` |
| proposer lease / attestation | `c27f7f07…` / `f2a4558f…` |

Tests: no code changed. The attempt seal verified in full; the pre-existing matched-suite receipt
`a3d63c54…`, final-fixture `4d80dc97…`, launch-fixture `b5e55cae…` and Gate A were unchanged.
Review verdict: **not independently reviewed**; the STOP is the driver's own contract check, and the
disposition of a possible attempt 6 is the coordinator's. No `main` change was made.

## No other runnable card

`compute/20261213-13` (budget-pilot readiness on Ada) is the next card but not safely startable in this
invocation:

- Its Compute-owned metadata parts are delivered: registry metadata `10cd31084` and the independent
  seed-table recheck `26054db5f` (0 collisions).
- Items 1–4 need Ada service runs. The declaration `4a059f57` (`paper_b_budget_pilot_20261213.md`) is
  still **unsigned**: `paper_commit`, `harness_commit`, `runner_and_command_manifest`,
  `ledger_adapter_monitor_checker`, `stage_manifest`, `run_id`, `tier_e_review_*` are `<pin>`; Local's
  accepted pilot runner integration is the missing owner input, and the four-charge test must use that
  exact runner (otherwise it would bind an unreviewed command).
- Ada has the assets and two empty cards: gemma4-31B-it Q4_K_M at
  `/data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf` (19,598,489,952 B) and the
  Qwen3.5-4B-Base HF cache; at `10:30Z` cards `GPU-5d61f1bc…` (3) and `GPU-379470db…` (4) had no compute
  app, the other six did. This observation is not a reservation.
- **No Ada job was submitted**; 0 GPU-h spent. Starting the proposer/sidecar here would consume the
  ≤4 GPU-h readiness budget before the service identity is pinned, and the invocation could not finish
  the trials safely.

## Idle, running elsewhere, blocked

- **Idle:** TASL-2, TASL-7, Ada (no Paper B job); deepthought/ETP (no Paper B job).
- **Running elsewhere:** only the foreign HTCondor job `760341.0` (`friemer`), untouched.
- **Blocked/pending:** `-13` items 1–4 on the unsigned declaration's Local pins and Local's accepted
  runner integration; the coordinator's `run_id`/`stage_manifest`; D.3c attempt 6 on the coordinator's
  STOP disposition.
- **Stale boot items:** `compute/20261126-00`, `compute/20261126-04` (kit c1) and G.1b are long
  superseded by the published PLAN/STATE; nothing to apply.

## What the next round should check

1. `origin/coord/coordinator` for the `launch-05` STOP disposition and any attempt-6 card. If attempt 6 is
   authorized, start from a new launch commit/addendum; fix the escaping-symlink pin-tree contract and
   add the A2/A3/A5 pin walk to Gate A.
2. Whether Local's accepted pilot runner is on `main` and the declaration's Compute pins are the only
   remaining inputs; then do `-13` items 1–4 on Ada with cards 3/4 re-checked at admission.
3. The standing pool watch (no batch GPU advertised) and Ada occupancy; no resource is reserved.
