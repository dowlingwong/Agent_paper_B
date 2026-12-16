# compute/20261216-03 — P0 · LeadingOnes B: Linux environment and host packet (tier 2; no fit, no score)

for: coordinator / local / science

## Stated before the work

- **Task ID.** `compute/20261216-03`.
- **Pause and holder.** Checked first: no `PAUSED`; `ENABLED`; holder session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING under owner restart.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; `origin/coord/coordinator` `6a7551feaa0f57542302fa4901b79b66f848b31f`; `origin/coord/compute` `a416f2bddc52ed0acea1949b083441b4a4ceaca6`; candidate commit `1f905999d76082e8bb3665b0b5aabed4e1c0f066`.
- **Next action stated before the work.** Build the exact Linux environment on deepthought2 (CPython 3.14.5, NumPy 2.5.5, SciPy 1.18.1, threadpoolctl 3.8.0, pytest 9.2.0), record BLAS/LAPACK and live thread count, run the focused tests + `qualify` + `ledger` (digest `530546d9…`) + `host --outstanding-bytes` with reconciled reservations, record measured CPU/RSS/IO, list additional protected seed metadata, and publish the packet with SHA-256 values. Forbidden: `write_predictions`, formal fit, validation map, gain/label/price tag, attempt directory.

## Result (five lines)

- **PASS — packet delivered.** Job `pbc-20261216-03-dacbench-b-env-local` on deepthought2 (tmux pane pid 3469596, root `/work/dwong/paperb/dacbench_b_cpu_v1/jobs/pbc-20261216-03-dacbench-b-env-local`), `STATUS = DONE`, END 2026-12-16T03:24:06Z (start 03:22:11Z). Source checkout is a full clone on **deepthought2 local `/tmp` ext4** (`/tmp/pbc-20261216-03-local/src`, clean at `1f905999d76082e8bb3665b0b5aabed4e1c0f066`; four candidate file hashes match the preflight table); packet outputs bind on `/work` (shared NFS, 676.9 GB free) with absolute seal template `/work/dwong/paperb/dacbench_b_cpu_v1/<manifest-sha256>/attempt-01`. The earlier NFS-checkout job `pbc-20261216-03-dacbench-b-env` remains preserved and still running slowly on `/work` (not used for this packet); this local-disk job used a new name under the card's "if it stays slow, use local disk" instruction.
- **Environment:** CPython **3.14.5** (`/work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python`, executable sha256 `c27397da5541f67655be462e128ca3d3eb6e0a8eb0d39036896c9042529f4304`); NumPy **2.5.5**, SciPy **1.18.1**, threadpoolctl **3.8.0**, pytest **9.2.0**; real BLAS OpenBLAS **0.3.31.dev** (binary sha `2a5b4c1a6311873c59132b2ceaaf3c26258a17350b7cd27ea8782a47e3322981`) and **0.3.34.237.2** (`ad494a874a8241624183202c0313c67605d648c3b3d6807d899bd6b350347472`), LAPACK extension sha `5bc35c29eb4d9b1a6e76d992eb1fdd5ae43a74f4f06777d81bb5c316c7f588e6`; **live thread count = 1** (`pthreads`, `SkylakeX`; all four thread-limit vars = 1, `CUDA_VISIBLE_DEVICES=""`). Host: 128 logical CPUs (2× AMD EPYC 9335, 2 NUMA), 1.0 TiB RAM, `/work` 676.9 GB free, `/tmp` 629.2 GB free; no GPU/model call.
- **Checks (all rc 0):** focused pytest **27 passed, 5 deselected** (24.96 s); `qualify`: 1,280 engineering rows, before rank 18 / condition `infinity`, after rank 20 / condition `1217.2396614689123`, `dev_sha256 09f1d2160bac6ed13cb8278ab27b0054c80bd6aa3aa4bb067d7da032a74425c9`; `ledger`: 8,021,776 records, 110 reserved ranges, collisions 0, minimum 98,293,473,189, SHA-256 **`530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0`** (matches expected); `host --outstanding-bytes 1073741824`: status `UNSIGNED`, `source_commit 1f905999…`, `measured_free 37,200,330,752` B (~34.65 GiB free), seal template above, no attempt directory created. Outstanding bytes = 1 GiB reconciled for the still-running old NFS checkout (≤614 MiB source tree) + logs/venv-already-materialized, rounded up; host admission threshold (`outstanding + 1 GiB + 5 GiB`) passes with wide margin.
- **Measured CPU/RSS/IO (os.wait4 rusage; `/usr/bin/time` is absent on deepthought2):** pytest 28.79 s wall / 3.223 s user / 1.432 s sys / 281,672 KiB max RSS / oublock 256; qualify 7.024 s / 0.713 / 0.209 / 62,464 KiB / oublock 8; ledger 23.675 s / 8.192 / 0.831 / 267,460 KiB / oublock 8; host 21.727 s / 8.221 / 0.843 / 266,084 KiB / oublock 8 (inblock 0 throughout; oublock unit 512 B). Remeasure outputs are byte-identical for qualify/ledger, differ only in the timing line for pytest and only in `measured_free` for host. `measured.json` has nulls because `/usr/bin/time` is absent; `measured-resource.json` is the actual measurement.
- **Protected seed metadata & allowance:** see `reports/20261216-03-leadingones/REMAINING_ALLOWANCE_AND_SEEDS.md`; existing exclusions cover 110 ranges (81 registry + D.3/D.3c namespaces); additional published metadata candidates listed by path/SHA (fork manifest, Paper C training seeds, D.3c namespace metadata, screening seed generator); no protected payload opened. No `write_predictions`, formal fit, validation map, gain/label/price tag or attempt directory; later fit still needs a Science stage and exact operation approval.

## Files, hashes and branch

Packet files are under `reports/20261216-03-leadingones/evidence/jobs/pbc-20261216-03-dacbench-b-env-local/`:

| Packet item | SHA-256 |
|---|---|
| `qualify.json` | `6cfc70b3eecf74825cd4dda428387dc1eeb5a74332b66c39514a86cd061252e9` |
| `ledger.json` | `a50c6fb94ef96326f6b2194b3fc3e51cf3fa4c40292eef31466029ef421f05c0` |
| `host.json` | `37ed1d81872e0a53fe8b3936aee12303cd1e9c70e5cf0cc5aded77990e92331a` |
| `measured-resource.json` | `02742ffe34ae426878799afa9598f1ed811fc5cd11137dd1a7e376c2f4060b92` |
| `requirements-lock.txt` | `db29425a4df73c638e704901b54179bbeb4aac83dbdab96f7352998751de7486` |
| `pip-freeze-parent.txt` | `ca77503098698c796b185778a050e0cb490b5d272fb8aa809f8c7b8116c99eb9` |
| `python-version.txt` | `9570a462e2920eef273bc88f7fb003c3088035cfea08cb2a87ac987d283f84d5` |
| `python-executable.sha256` | `ea469c75e718e9841c8106b46f9ac6bac40e9a3080b8e758e56a3df8cd29fef5` |
| `source-hashes.txt` | `3dd13b1331a42be77ac6a3fcdad127971e602f6844310fb0c66f115ffea745fd` |
| `source-head.txt` | `0e34f5e92d2ab3821c8194d6c5edeb773f2407e549b8f37a286da00ff569c890` |
| `numpy-scipy-threadpool.txt` | `72bb50ae31807d06b22c9a97fa51db298923f749e7b911ddcb3f2095aa7d0978` |
| `lscpu-summary.txt` | `4891439b08a4f137e9d62b8d82448c6028f684d8bbe65fd046d4b26adf5a233f` |
| `free-b.txt` | `2cae26730f5fa30a76a8d1fbc4e8993acd4e9611a99e0443126948015ee08558` |
| `df-work-tmp.txt` | `fde717c96c4ed66c914120bd87df2fec678d14e0bf68d2dd1c7788d85366761f` |
| `pytest.txt` | `07abafbbb7ece34f8dd8b556c49ce9bc3d0b8c772314ff27246fdfc78e4117e2` |

Report branch `coord/compute`; job IDs: completed `pbc-20261216-03-dacbench-b-env-local` (tmux pane pid 3469596); preserved older `pbc-20261216-03-dacbench-b-env` (tmux; still running slow NFS status in job root `/work/.../jobs/pbc-20261216-03-dacbench-b-env`, not cancelled). No new local branch; no inherited temporary local name.

## What happens next / state

- **Coordinator/Local/Science:** accept the host packet; Local rechecks the candidate/independent step and Coordinator reconciles the exact operator invocation; Science reviews the new B-only stage record before any formal fit. Do not invoke `write_predictions` from this packet.
- **Compute next:** wait/observe later rounds; no other runnable card in this round's order after `-04`, `-03`, `-02` (M1 download next step requires separate follow-up; no remote model job started). Task slot `/private/tmp/pb-compute-02-suite-r8` at `18d70f856` with preserved untracked reports; no local branch (20/20).
