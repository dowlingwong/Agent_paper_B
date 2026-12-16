# compute/20261216-16 — corrected §4A worker environment, reproduction PASS, repeatability equal, durable pins (tier 2, NO launch)

for: coordinator / science / local

## Stated before the work

- **Task ID.** `compute/20261216-16` (P0, FIRST; tier 2, NO launch).
- **Pause and holder.** Checked first: `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` present; fetched `origin/coord/coordinator:COORDINATOR` names Claude Code session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `STATE.md` says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `910f19f98abf7804943dbc82645086e3f1794ef3`; `origin/coord/coordinator` `f1602765baf2545a762b90632dded49af641b27c`; `origin/coord/compute` `b1b4ec025ef4c01c74f061a8fd76487e917c3f93`; code commit `afc57eb864c4094bb3720108ce88e0e91034c329`; D.3b harness `9bb416805175149eb87b71f28d77530572aa4bce`.
- **Next action stated before the work.** Resume the recorded existing work for card -16 (no duplicate submission): collect `pbc-20261216-16-repro` (attempt 1), `pbc-20261216-16-repeatability`, `pbc-20261216-16-repro-r2`; verify the packet and complete the durable-root storage/headroom record in both pin files; deliver this report. Continue collecting Kev fold fits without waiting.

## Result (five lines)

- **Pinned launch wrapper PASS.** `/ceph/dwong/pbc-20261216-16-a4/launch_wrapper.py` sha256 `072a483299fc809267009331f441c2fb978c2907394f14af4e031b2ee873ffe4`; `verify` passes both roles (`wrapper_verify.json`), and a deliberate altered worker version is refused with rc 78 before any study process (`wrapper_negative_test.json`). Worker subprocesses resolve to `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (realpath cpython-3.13.15, sha256 `ce20f82411f2b0ccdf3e2212ca62303519521d73d25178588f1a9c8d4935c866`); inside the worker probe: Python 3.13.15, NumPy 2.4.4, pandas 3.0.3, scikit-learn 1.8.0, SciPy 1.17.1. The controller keeps `/home/dwong/anaconda3/bin/python3` (3.12.2, sha256 `f418e5f65fcf0fa470e6dd0e95a3c1669d4b2b4dc84eadb287eacd7b514b8108`) because the worker venv lacks torch/transformers/tokenizers/filelock; its versions come from the durable `/ceph/dwong/pbc-20261216-16-a4/pydeps` path.
- **Seven-task reproduction PASS.** 7 primary T0 tasks × 3 published c0 joint seed pairs = 21 rows, default configuration through the same `LocalWorker` and pinned harness `9bb416805…`: frozen-venv mode **21/21 equal** to the published per-seed metrics at published precision, 0 failed/different. The same 21 rows with the old packet's anaconda `python3` (NumPy 1.26.4, pandas 2.2.2, scikit-learn 1.5.1, SciPy 1.13.1) also reproduce **21/21 equal**; **0 rows differ** (record only). Attempt 1 (`pbc-20261216-16-repro`) stopped in script preparation (`FileExistsError` copying `openml_climate` `data_cache`) after 9 rows per mode; attempt 2 (`pbc-20261216-16-repro-r2`) fixed the preparation and PASSed. No tuning.
- **Corrected pins PASS, no launch.** `pins-full.json` sha256 `7fb04757bb31e3070740e1ab039042e2b7269b6b5ab718ca7fa03b00ef7ec36a`; `pins-first-pair.json` sha256 `ed9f08297ea6322a107e0eeb56d98225919885f8ac9fc39dcd1fc740b5bacc6a`; both dry runs give **112 manifests** with **identical ordered digest list** `1add662e82967a8b9ec06396f1c5201a6f548d307a6ad72d4e5f2eb9aa6fd8f3`, and `check_hardware` on the fresh `observed.json` (`c7c34efb…`) **PASS**. Limits, roster (`499f677f…`, canonical `7bf45ec3…`), and all other pin fields are preserved; the only difference between the pin files is `limits.audit_fits` (2240 vs 40). Route driver corrected to `570.211.01`; every route field verified on deepthought2 (`route_verification.json`).
- **Repeatability equal; post-processing bug only.** `pbc-20261216-16-repeatability` started the pinned L40S 0 proposer under its free-memory floor and sent the same synthetic campaign-shaped prompt (1,370 tokens, temperature 0.2, seed 12345, `max_tokens` 160) **three times**: all three outputs are byte-identical, content sha256 `55643a26694b913b7f3acb927ab4e585e66ece0d83edbce0e39a7c68c427486f`, 160 completion tokens each, `finish_reason=length`; **first differing token: none**. Cost **0.013468 pair-hours** of the 0.15 limit; server stopped, own PID absent, no port listener; process and server/model hash checks PASS. The preserved runner record is `FAILED` only because post-processing tokenization of the equal outputs hit a TypeError (`/tokenize` returns token objects); `evidence/repeatability_posthoc.json` records the equal result from the three saved calls without any new service call.
- **Durable root in both pins.** `/ceph/dwong/pbc-20261216-16-a4` (680M used; `/ceph` free **330T / 362,528,383,172,608 bytes**; file quota 1,500,000, used 1,193,818, headroom **306,182 files**; pydeps 7,903 entries); `durable_root_storage` is in both pins. Batch output, pins, `x_model.json`, pydeps, checkout and harness are all under this root; no packet path is under `/tmp` (durable pydeps is identical to the previous lane copy, 7,903 entries).

## Corrected pins and route verification

| Item | Value |
|---|---|
| Durable root | `/ceph/dwong/pbc-20261216-16-a4` |
| Batch output root | `/ceph/dwong/pbc-20261216-16-a4/batch-output` |
| Repo / harness | `/ceph/dwong/pbc-20261216-16-a4/src` clean at `afc57eb86…`; `/ceph/dwong/pbc-20261216-16-a4/harness` clean at `9bb416805…` |
| Launch wrapper / sha256 | `/ceph/dwong/pbc-20261216-16-a4/launch_wrapper.py` / `072a483299fc809267009331f441c2fb978c2907394f14af4e031b2ee873ffe4` |
| Worker env | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` → cpython-3.13.15, sha256 `ce20f824…`; NumPy 2.4.4, pandas 3.0.3, scikit-learn 1.8.0, SciPy 1.17.1; no extra site-packages |
| Controller env | `/home/dwong/anaconda3/bin/python3` → python3.12, sha256 `f418e5f6…`; versions as verified in `wrapper_verify.json` / `route_verification.json`; `site_packages_extra=/ceph/dwong/pbc-20261216-16-a4/pydeps` |
| Sidecar env | same anaconda interpreter and durable pydeps; torch 2.5.1+cu121, transformers 5.17.0, accelerate 1.16.0, peft 0.22.0, tokenizers 0.23.1, huggingface_hub 1.33.0, safetensors 0.8.0, NumPy 1.26.4, pandas 2.2.2, scikit-learn 1.5.1, SciPy 1.13.1, filelock 3.13.1, psutil 7.2.2, regex 2026.12.10, httpx 0.27.0, requests 2.32.3; composite deployment digest `a27ed3f1…` equals the pinned sidecar digest |
| Route host/account/driver/launcher | `deepthought2` / `dwong` / `570.211.01` / `direct` |
| Proposer binary/model | `llama-server` build `0.7.0-dev (build 11669, commit 620d2225c)`, sha256 `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`; Gemma GGUF sha256 `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`; argv loopback `127.0.0.1:18087`, `--threads 16`; sidecar URL `http://127.0.0.1:18088`; `cpu_affinity`/`cpu_lease_path` null |
| Observed / check | observed sha `c7c34efb9364ab5436fcfa89d5aed123bda8c7e3ac8925727f855c3a72cb0ab5`; proposer free 32,836 MiB ≥ 23,608, sidecar free 32,872 MiB ≥ 11,390; 3 foreign processes (25,206 MiB total); `check_hardware` PASS |
| Dry runs | `pins-full` and `pins-first-pair`: 112 campaigns each; first pair order 0 `digits_mlp__s11000001` F (`627071c2…`), order 1 `digits_mlp__s11000001` X (`d149b72f…`); last order 111 `tabular_mlp__s11000056` X (`0b6280cc…`); identical manifest-digest list `1add662e…` |
| Pin diff vs -15 originals | route environment/driver/controller/sidecar corrections; durable roots, storage headroom, launch wrapper and durable `x_model` path added; limits, roster, node/arm/split/noise/constants unchanged (`pins_diff_summary.txt`) |

## Reproduction check details

| Field | Frozen-venv mode | Old packet mode |
|---|---|---|
| Job / root | `pbc-20261216-16-repro-r2`; attempt 1 `pbc-20261216-16-repro` preserved | same job, `old/` output |
| Mode / worker | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` 3.13.15; NumPy 2.4.4/pandas 3.0.3/sklearn 1.8.0/scipy 1.17.1 | `/home/dwong/anaconda3/bin/python3` 3.12.2; NumPy 1.26.4/pandas 2.2.2/sklearn 1.5.1/scipy 1.13.1 |
| Tasks / seeds | 7 primary T0 tasks; 3 published c0 joint seed pairs each | same 21 rows |
| Result | **21/21 equal at published precision**, 0 failures | **21/21 equal**, 0 differ from published or frozen |
| Source binding | `results/r1/noise/D28_REPAIR_20261027/summary.json` sha `3d12ce05…`; each named `runs.jsonl` sha checked | same |
| Attempt 1 failure | `FileExistsError` in `prepare_node` copying `openml_climate/data_cache` after 9 rows; script defect, no scientific access/outcome, preserved; attempt 2 fixed preparation only | same |

## Repeatability check details

| Field | Value |
|---|---|
| Job / output | `pbc-20261216-16-repeatability`; `/ceph/dwong/pbc-20261216-16-a4/repeatability/pbc-20261216-16-repeatability` |
| Prompt / request | 1,370 prompt tokens; synthetic campaign-shaped prompt; temperature 0.2; seed 12345; `max_tokens` 160; `cache_prompt=false` |
| Calls | 3 calls, each `finish_reason=length`, 160 completion tokens, wall ≈9.83/10.17/10.40 s |
| Equality | all three content sha256 `55643a26694b913b7f3acb927ab4e585e66ece0d83edbce0e39a7c68c427486f`; **equal**; first differing token **none** |
| Budget | 0.013468 pair-hours (limit 0.15) |
| Original status | `FAILED` only in post-processing (`TypeError` tokenizing equal outputs; `/tokenize` tokens are objects); original `result.json`/`SHA256SUMS` untouched; `repeatability_posthoc.json` derives equality from saved calls with no new service call |
| Shutdown / hashes | own PID absent after stop; no port listener; server and model hash checks PASS |

## Evidence and hashes

All evidence is in `reports/20261216-16-a4-worker-environment/`; manifest `SHA256SUMS` sha256 `ccb6343653e93b9e5f9f4bdb3756e2faa2ff9cf0ae4cf7a25d174a1d78efda3b` (56 entries, verifies).

| Item | SHA-256 |
|---|---|
| `launch_wrapper.py` | `072a483299fc809267009331f441c2fb978c2907394f14af4e031b2ee873ffe4` |
| `prepare_binding.py` | `94029cbb537252bb8fcb9a2cb1128e6d3687f29560169c650f11aa507e13ac25` |
| `repro_check.py` / `repeatability_check.py` | `5bb21434032fc02d13501547177bc75313cc4c588c95f4a26409e1f7e9835d02` / `12252e2262c88663a5c8cb70930827e2a41c136cd49a81c1bee77bbbdfa22aae` |
| `pins-full.json` / `pins-first-pair.json` | `7fb04757bb31e3070740e1ab039042e2b7269b6b5ab718ca7fa03b00ef7ec36a` / `ed9f08297ea6322a107e0eeb56d98225919885f8ac9fc39dcd1fc740b5bacc6a` |
| `roster.json` / `observed.json` / `observed_check.json` | `499f677f097167d2e941c700576ca9bc545fd0d41ceeffd267e2d22a39ecfbfb` / `c7c34efb9364ab5436fcfa89d5aed123bda8c7e3ac8925727f855c3a72cb0ab5` / `9e631a710abb96b05cead40465f8447abe65a41fbc76e4b5081fbc4cc1fc3d41` |
| `evidence/binding_summary.json` | `f8b9d856041bf55fdb11a8eba6ea965737dc241fd9df40e1f3e218d0e2aa0e11` |
| `evidence/route_check.json` / `route_verification.json` | `b7c567680a122e3369957a3f4202384bcd63dde7a823d45ddbdb0240fe9b52b7` / `d77882bc502d6316077cc6589b3b5d2b1bf7cef7050f4ce16daddcaa7764e78c` |
| `evidence/dry_run_check.json` / `durable_root_storage.json` | `d886c314234e65621e91bc08b6f8e9fe43a2259a7d6f913720dc533cfb50f782` / `28daa5ad822301ef277aa6fa6d51be4543fbf28c10664940b96a16e9c11c4892` |
| `evidence/wrapper_verify.json` / `wrapper_negative_test.json` | `20a93e00c3af21f5dce8161286b6b71939825ec93f9d7bbffeef407db11a637b` / `511a7efd9c81a07ae2badbf700f23939e6a658d59442cbf9534742680c80d785` |
| `evidence/repeatability_posthoc.json` | `adb5db45d1109bdd7641ca0df2e99c48f4adfa399012c6ea65d4d3e4ba54491f` |
| `x_model.json` | `cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d` |

## Tier, tests, review and next

- **Tier 2 engineering preparation; NO launch.** No repository code changed; no affected/full test suite is implicated. The relevant checks are the wrapper verify/negative test, both dry runs, `check_hardware`, the 7-task reproduction check and the synthetic repeatability check; all passed. Coordinator technical acceptance owns the verdict; no Science review, extra signature, preregistration or release is requested. No campaign, reservation, audit, study prompt, protected read or formal evidence operation was started; D.3c (P2) was not touched and all STOPs remain.
- **What decided alone.** Resuming the recorded -16 jobs without duplicates, completing the durable-root free-space/file-count headroom fields in both pins, and recording the repeated identical outputs from the saved repeatability calls after the post-processing error; no protocol, comparison, limit, roster, pin value other than the corrected host route/environment and durable/storage bindings was changed.
- **What happens next.** Coordinator can accept the corrected pins and route the §4A variance-pilot stage to Science; Compute starts nothing until that stage and its exact operations are authorized. The Kev fold-fit batch continues independently; collect and verify its 27-fit cluster when terminal.

## State, slots, inherited name, jobs

- **Active remote job.** `pbc-20261216-12-kev-fits-rest26` on TASL-7 (tmux pane `%0`, pid 158058) remains active and untouched; snapshot 12:22:50Z: batch `fits_done=4` plus the first fit s0 = **5/27 complete**, 6th fit `f0_lr3e-5_s2` started 11:58:05Z, `used_gpu_s_all_fits=9838` = 2.733 GPU-h, naive projection 9838/5×27 = 14.76 GPU-h inside the 20 GPU-h cap; no failure or STOP. Snapshot in `kev_fits_snapshot.json`.
- **Terminal jobs this round.** `pbc-20261216-16-repro` (deepthought2 tmux pane `%112`, pid 829076; script defect, rc 2, preserved), `pbc-20261216-16-repeatability` (pane `%113`, pid 834778; 3 calls equal, post-processing FAILED preserved + posthoc RECORD), `pbc-20261216-16-repro-r2` (pane `%114`, pid 838945; frozen_rc=0, old_rc=0, PASS). No duplicate submission; journal IDs preserved. No new journal intent was needed this continuation because no new remote job was submitted.
- **New local branch / worktree.** None. Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` reused after `worktree_budget.py --check-reuse` at `b1b4ec025ef4c01c74f061a8fd76487e917c3f93`; local branches 20/20, worktrees 321/32 (additions frozen). The slot remains the Compute report slot; dependency: Coordinator acceptance/publication of this report (and any later acceptance) to `main`.
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` (the Compute worker-home checkout) remains an active worker dependency; not detached or released by this task.
- **Changed blockers.** None for card -16. §4A launch still waits on Science/Coordinator stage authorization and published PLAN row. Kev fold completion waits on `pbc-20261216-12-kev-fits-rest26`; D.3c remains P2 and untouched.
