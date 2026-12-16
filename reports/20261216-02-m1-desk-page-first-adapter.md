# compute/20261216-02 — P0 · M1 four models: desk page + first working adapters with fixture receipt (tier 1) — PARTIAL DELIVERY

for: coordinator / local / science

## Stated before the work

- **Task ID.** `compute/20261216-02` (M1; start downloads/desk page early).
- **Pause and holder.** Checked first: no `PAUSED`; `ENABLED`; holder session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING under owner restart.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; `origin/coord/coordinator` `6a7551feaa0f57542302fa4901b79b66f848b31f`; `origin/coord/compute` `83427d513b9141caac4209c8589497359f889a7a`; accepted adapter-contract commit `c46f957a8bd0b320352f1f625e08c9f76d9c2b11` (branch `local-20261216-03-m1-adapters`).
- **Next action stated before the work.** Deliver the one-page desk table for D3-Mini, D3-Ultra, GLiDE-27B and Nemotron 3.5 Lightning (exact revision, licence, size, precision, peak-memory estimate, fitting host, download/disk check), implement the first working adapters on the accepted adapter contract with strict category-ID mapping, option-order/normalization/boundary checks, Lightning single-token readout binding with reasoning mode, and run the fixture lane to a receipt. No project row scored, no hosted API/demo, no four parallel full sweeps.

## Result (five lines)

- **Desk page delivered** at `reports/20261216-02-m1-adapters/M1_MODEL_DESK_PAGE_20261216.md` (sha256 `eae5ebee8c468b621d74a2f36116c2a27242000037af70d6768c96254f24301c`, 4,715 bytes). Exact public revisions: `vllm-sr/d3-mini` @ `df99bf4c…` (Apache-2.0, 8.48 GiB repo, 4.54B BF16); `vllm-sr/d3-ultra` @ `3ac9ff15…` (Apache-2.0, 48.63 GiB repo, 26.09B BF16); `fastino/GLiDE-27B` @ `061c7d43…` (fastino-community licence, 48.61 GiB repo, 26.085B BF16, card states 52.2 GB loaded / 56.4 GB peak / one 80 GB GPU); `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16` @ `a9904d24…` (openmdw-1.1, 61.32 GiB repo, 31.58B MoE A3B BF16).
- **Host fit now:** **D3-Mini** fits TASL-7 4090 24 GB or dual-v100 GPU1 16 GB (fp16 / tight, measured peak required), and the shared L40S after a fit check; **D3-Ultra, GLiDE-27B and Lightning at BF16 fit no current qualified single GPU** (weights alone 48.6–61.3 GiB; no 80 GB card; Ada/L40S/4090/V100 are 48/46/24/16 GB). Disk: all four repos total ~167 GiB; `/data/paperb` on dual-v100 has 351G free, TASL-7 333G, deepthought2 `/work` 632G + `/ceph` 330T; sequential staging fits everywhere. No hosted API/demo used; no weights downloaded yet.
- **First working adapters delivered** on remote task branch `compute-20261216-02-m1-adapters` based on the accepted contract `c46f957a8`: tip `18d70f856db3f9e68836e27cce75c1fcb3eed419` (tree `1c0735703aed2bb18ec5627dd50b185e1fc35a36`), parent `c46f957a8bd0b320352f1f625e08c9f76d9c2b11`; added `r1/c3/m1_model_adapters.py` sha256 `9a5d63dfe5ae0ee9aa05a65e8c53bb71c070a05f5d72cddce878c44fe2b3d693` and `r1/tests/test_m1_model_adapters.py` sha256 `d3eff57f37def0af7eb5932e0a4e5af7723351ce630bcf21a9ec110bd02aed14`. No existing file, contract file, pin or branch changed; no local branch created (20/20); advertised SHA verified.
- **What works on fixtures:** structured-choice adapter for D3-Mini/D3-Ultra/GLiDE presents the 12 canonical categories keyed `cat_00`…`cat_11`, maps returned probabilities by category ID regardless of key/option order, keeps inert bin 0, refuses missing/extra/unknown categories, bad sums, invalid/duplicate-key JSON and truncated/empty edits **before** any transport call; the with/without-edit pair keeps no edit clue or private meta in the without request. Lightning adapter verifies 12 single-token identifiers after one common prefix, records `reasoning_mode`, softmaxes the 12 category logits, and refuses multi-token/duplicate/missing identifiers, empty reasoning mode and unverified bindings.
- **Tests / fixture receipt:** `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_m1_model_adapters.py r1/tests/test_m1_adapters.py` → **19 passed, 0 failed** (0.94 s; Python 3.12.8, NumPy 2.5.5, SciPy 1.18.1, pytest 9.2.0). Receipt JSON `reports/20261216-02-m1-adapters/evidence/fixture_receipt.json` sha256 `d88e3685…` contains all four fixture distributions, option-order check, binding record and refusal list. Tier 1 exploratory: no project row scored, no ranking claim, no Science review needed; Coordinator technical acceptance owns the verdict.

## Files, hashes and branch

| Item | Value |
|---|---|
| Task branch | `compute-20261216-02-m1-adapters` |
| Branch tip / tree | `18d70f856db3f9e68836e27cce75c1fcb3eed419` / `1c0735703aed2bb18ec5627dd50b185e1fc35a36` |
| Contract base | `c46f957a8bd0b320352f1f625e08c9f76d9c2b11` |
| `r1/c3/m1_model_adapters.py` | `9a5d63dfe5ae0ee9aa05a65e8c53bb71c070a05f5d72cddce878c44fe2b3d693` |
| `r1/tests/test_m1_model_adapters.py` | `d3eff57f37def0af7eb5932e0a4e5af7723351ce630bcf21a9ec110bd02aed14` |
| Desk page | `reports/20261216-02-m1-adapters/M1_MODEL_DESK_PAGE_20261216.md` (`eae5ebee8c468b621d74a2f36116c2a27242000037af70d6768c96254f24301c`) |
| Fixture receipt | `reports/20261216-02-m1-adapters/evidence/fixture_receipt.json` (`d88e368578c03babe19d8a7577817c0a1130d780f760194605d7efaba08d0eaa`) |
| Fixture test log | `reports/20261216-02-m1-adapters/evidence/fixture_test_output.txt` (`6491fcbfbf61ef5b5b975e11e41be764a93a6de1941f7bb4edbe664f792fd05900`) |

## What happens next / state

- **Active jobs / blockers:** no remote job was started by this card yet (downloads pending the next step). `compute/20261216-03` job `pbc-20261216-03-dacbench-b-env` remains running on deepthought2 with a slow `/work` NFS checkout (see card 03 status; no duplicate submitted). `compute/20261216-05` completed PASS at `83427d513` (reported).
- **Compute next:** stage D3-Mini public weights under `/data/paperb` (or TASL-7) and measure real prefill/peak memory; prepare the Lightning tokenizer identifier binding on the actual revision; run the permitted Sweep 2 dev roster on the grouped folds once folds are available (they are now in `compute/20261216-05` outputs). Do not start four full sweeps.
- **Coordinator:** accept the task branch/adapters and desk page; keep D3-Ultra/GLiDE/Lightning BF16 host-fit blockers recorded. No local branch created; task slot `/private/tmp/pb-compute-02-suite-r8` detached at `18d70f856` with preserved untracked reports; no inherited temporary local name.
