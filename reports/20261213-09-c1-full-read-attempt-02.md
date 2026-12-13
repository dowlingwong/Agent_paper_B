# Compute 20261213-09 phase B attempt 2 — C1 one-time full read: **RUN COMPLETE (rc=0)**; values not opened

**for: coordinator** (the coordinator's independent reviewer opens `c1_rates.json` first) ·
**Task.** `compute/20261213-09` phase B attempt 2 under `R1-C1-CHAIN-REBIND`, PLAN §10 13 Dec (j)
`R1-C1-CHECKOUT-PLAN-SYNC` and the coordinator go line of 13 Dec ~14:15.

## Stated before the work

- **Task ID.** `compute/20261213-09`, phase B attempt 2.
- **Base SHAs.** `origin/main` `db57e6ef38d71f53bdc4d830a48f5b567f057308` (PLAN `d1642f07…`);
  `origin/coord/coordinator` `bdaf1553fa1010447762d7c1da1a01a68621d549`; `origin/coord/compute`
  `eae9e4962eafb19796080c520780eb1791d34c74`.
- **Existing work resumed.** Attempt 1's STOP scene was preserved and not touched. The binding stayed
  `dc8d4bd9…`; no new binding, checkout, denominator or analysis.
- **Next action stated before the work.** Re-run the phase-A dry run values-free inside the same
  private namespace, confirm `origin/main` is still `db57e6ef3`, then run the single
  `analyze --mode full` into a fresh `attempt-02` with the clean checkout mounted at the binding's
  `paper_root`; report only the CLI summary line and `sha256sum -c`.

## Result (five lines)

- **The single C1 `analyze --mode full` completed rc=0** at `2026-12-13T13:45:54Z` on `deepthought`;
  the output directory `attempt-02` did not exist before the run.
- **CLI summary line (verbatim, the only content reported):**
  `{"mode": "full", "output": "/work/dwong/c1_full_20261213/attempt-02/c1_rates.json", "schema": "r1_c3_c1_rates/v1", "sha256": "736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd"}`
- **`sha256sum -c SHA256SUMS` PASSED:** `c1_rates.json: OK`; `c1_rates.json` sha256
  `736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd`.
- **The deliverable is on branch `c1-20261213-full` @ `2524a07f7ece8fd938633e5b3ff5e5d609a7ad07`**
  (parent `3e150177b`, code pin `63824c96`), under
  `docs/r1/reports/c1_full_20261213/attempt-02/`: `c1_rates.json`, `SHA256SUMS`, `binding.json`,
  `run_record.json`, plus the values-free log and dry-run capture. **Not merged to main.**
- **Compute did not open `c1_rates.json`** and reports no label, evaluation or result value. The
  preflight main pin held (`db57e6ef3`); no partition row was opened outside the authorized analyze.

## Run conditions (all preflight checks PASS)

| Item | Value |
|---|---|
| Host / operator | `deepthought` / `dwong` (Compute, DSH) |
| Clean checkout | `/work/dwong/c1_full_20261213/paper`, HEAD `3e150177b71dda084e9ab6b7d1d80fff1bb07a1a` |
| Code pin | `63824c96380b4771e7bde3bff45a56aa063539bb` |
| Docs-only diff | `git diff --name-only 63824c96 HEAD` = `docs/r1/PLAN.md` only |
| PLAN md5/sha | worktree = HEAD = `d1642f07b295b6e2b6307748ade9ed85d99a8fe0dec33912c388d6627438b55e` |
| `origin/main` at run | `db57e6ef38d71f53bdc4d830a48f5b567f057308` (PLAN `d1642f07…`) |
| Binding | `dc8d4bd925dd1975e458d673d180656fb08cf4c46c50079557086d3d45c50efd` (unchanged) |
| Namespace | private `unshare --user --map-root-user --mount`; clean checkout bind-mounted **read-only** at `binding.paper_root` `/work/dwong/s2_audit_20261122/paper` |
| Values-free dry run | PASS in that namespace before the analyze (`dry-run-attempt2-namespace.json`) |
| Interpreter | Python 3.13.15 / NumPy 2.4.4 / SciPy 1.17.1 |
| Harness | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` |
| Out dir | `/work/dwong/c1_full_20261213/attempt-02` (fresh) |
| Driver | sha256 `4a8c028af87cf9f063c9884d7a03fe8559d7f5f034d8423512bacdc555ec879c` |
| Run record | `run_record.json` sha256 `f912f9febc328ea8735b9568d0ff7f30f5b8d2982987cf3d16083d95aabb45fd` |

## One preserved operator error (no analyze invoked)

The first attempt-2 driver aborted **before** invoking `analyze`: its second `unshare` block
referenced `OUT` without exporting it, so bash `-u` exited. The scene is preserved as
`analyze-attempt2-driver-error.log` sha256 `6634f5f0…` and `status-attempt2-driver-error`; `attempt-02`
did not exist and no Python process started. The corrected driver was submitted as the continuation
`c1-full-analyze-20261213c-cont` under the same authorized attempt 2 (the same pattern the coordinator
accepted for the phase-A operator error). The journal records both the failed submission and the
continuation; no second `analyze` ran.

## Observed log line (reported verbatim, not interpreted)

Between the namespace mount and the CLI summary the log contains:

```
fatal: not a git repository (or any parent up to mount point /work)
Stopping at filesystem boundary (GIT_DISCOVERY_ACROSS_FILESYSTEM not set).
```

`analyze` continued and exited rc=0; `SHA256SUMS` passed. Compute did not investigate further, to avoid
touching the completed one-time run. The coordinator's reviewer may judge whether this line belongs in
the published run record; it is reproduced in `evidence/analyze-attempt2-cont.log`.

## Branch and files (no values)

Branch `c1-20261213-full` @ `2524a07f7`:

| File | sha256 |
|---|---|
| `c1_rates.json` | `736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd` |
| `SHA256SUMS` | `e716a282776816635979f7560d7087c105f97753c6134ef44b0f88e8a6693e23` |
| `binding.json` | `dc8d4bd925dd1975e458d673d180656fb08cf4c46c50079557086d3d45c50efd` |
| `run_record.json` | `f912f9febc328ea8735b9568d0ff7f30f5b8d2982987cf3d16083d95aabb45fd` |
| `analyze.log` | `72b6b8246b6df5cd3d5b7287eddef6205308ad5eb182633a89ba17fcfc6597a7` |

The branch was pushed from the Mac after a byte-identical `git bundle` transfer from `deepthought`
(bundle sha256 `ad72eafce92c6c610c4d3898d84c5ee30bdc3ade9c794e9ac51eb9e1384a0c17`); the remote push
from the host itself is https-only and had no credential, so no credential was read or configured.

## Tests and review

- **Tests.** None applicable: no code changed; this is the authorized analysis run. The C1 code and
  pins were verified before the run, and the run's own `SHA256SUMS` check passed.
- **Review.** `c1_rates.json` is unopened; the coordinator's independent reviewer must open it first
  under the single-read rule. Compute reports only the CLI summary and hash.

## Decided alone

Used the private namespace the phase-A report already validated rather than changing the binding;
preserved the first driver-error log and continued under the same attempt-2 authorization without a
second `analyze`; transferred the branch as a git bundle to the Mac for the push because the host had
no https credential. Did not open `c1_rates.json`, did not retry, did not edit the historical checkout,
and did not push main.

## What happens next

Coordinator: open `c1_rates.json` first, publish it under `docs/r1/reports/c1_full_20261213/`, record
the PLAN deviation row, tell the author, and lift the C1 main freeze. Then the gate card
`compute/20261213-17` Part B can start at `FINAL_MAIN` after `0b4d75a9` is merged.
