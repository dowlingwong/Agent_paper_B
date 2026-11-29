# D.3a Ada route — environment setup (compute/20261129-06, R1-D3A-ADA)

**ENGINEERING_ONLY. No evidence campaign, chunk, label, test or evaluation value was read. The
only run in this record is the P7 engineering smoke on `openml_climate` seeds 6301 and 6302; its
logs contain engineering `val_auc`/`val_acc` numbers, not a D.3 campaign or label.**

Task `compute/20261129-06`, base `origin/main` `13710507` (R1-D3A-ADA, `5169a72c`). The author
moved D.3a/D.3b to one RTX 6000 Ada card per instance; revision 7 will record this route. The
design values, seeds, budgets, verify-seed settings, analysis semantics and the 18.53 % stage
STOP are unchanged from revision 6.

## 1. Route as measured on `ucrtasl`

| Item | Value |
|---|---|
| Host | `ucrtasl`, user `zli538` (uid 1008), 96 logical CPUs, 503 GiB RAM, `/data1` 1.9 TB free (`captures/host_facts.txt`) |
| GPU (setup) | card 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, **NVIDIA RTX 6000 Ada Generation**, 49,140 MiB, driver 545.23.08, empty at setup |
| GPU (P7 run) | card 7, `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, same model, memory and driver, empty at P7 start |
| Card lease (P7 run) | `/data1/zli538/r1_locks/gpu7.lock`; P.4 has first call on Ada (R1-D3A-ADA (4)) and was running, so P7 moved to card 7 under the same per-card lease (`captures/active_jobs.txt`) |
| CPU set | `64-79`; the P7 smoke applies `taskset -c 64-79` and takes no CPU lease (an engineering smoke, not a campaign). The production driver will take `/data1/zli538/r1_locks/cpus-64-79.lock`; the scope/affinity proof is in `captures/scope_affinity_check.txt` |
| Scope | `systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0` |
| Work root | `/data1/zli538/paperb_d3a_20261129` |
| Paper checkout | `137105071d8c8419cdd03f9ed78406a838d7ac8f`, sparse checkout of `r1`, `sweep2`, `results/r1/noise` and the five pinned docs (`captures/sparse_checkout.txt`) |
| Harness | `9bb416805175149eb87b71f28d77530572aa4bce`, clean |
| Interpreter | `/data1/zli538/paperb_d3a_20261129/venv/bin/python`, Python 3.11.12, resolved `/home/zli538/.local/share/uv/python/cpython-3.11.12-linux-x86_64-gnu/bin/python3.11`, sha256 `89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a` |
| Audit shim | `/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada`, tree sha256 `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804` |
| Pinned packages | numpy 2.4.4, pandas 3.0.3, scikit-learn 1.8.0, scipy 1.17.1 (imported through the shim) |
| Proposer client | `langchain-openai` 1.7.3, required by the harness proposer client; absence was the first P7 attempt's infrastructure failure (see §5; `captures/packages.txt`, `p7/result/attempt-1-env-failure.log`) |
| GGUF | `google_gemma-4-31B-it-Q4_K_M.gguf`, source `bartowski/google_gemma-4-31B-it-GGUF` revision `619aca7589c72be65dd968de8602ad23d68b5c14`; sha256 in `captures/pins.txt` |
| llama-server | `/data1/zli538/paperb_d3a_20261129/opt/llama.cpp/build/bin/llama-server`, `0.7.0-dev (build 11669, commit 620d2225c)`, staged from the reviewed TASL-2 build; Ada installation hash and upstream hash in `captures/pins.txt` |
| Server argv | the reviewed revision 6 argv, with only the binary and model paths moved; the operational flags `--host 127.0.0.1`, `--port 8095` and `--no-webui` are part of that reviewed argv: `-m <GGUF> --host 127.0.0.1 --port 8095 -ngl 999 -c 32768 -np 1 --jinja --chat-template-kwargs {"enable_thinking":false} --cache-type-k q8_0 --cache-type-v q8_0 --no-webui` |
| Data cache | `/data1/zli538/paperb_d3a_20261129/work/data_cache`, the reviewed screening cache tree (`openml_climate` staged for P7; `captures/active_jobs.txt` lists it) |

The five pinned files hash exactly as revision 6 records:

| Pin | sha256 |
|---|---|
| Pre-declaration R6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| G2 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Noise summary | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| P3 split | `b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569` |
| Design source | `0d696535d94395c85592c7ac9483790483966bbe0bf48961d132c50aa49b922d` |

## 2. Checks

| Check | Result |
|---|---|
| Interpreter path/hash | PASS (capture `python.txt`, `pins.txt`) |
| Shim tree and four package versions | PASS (`packages.txt`, `pins.txt`) |
| `llama-server --version` | PASS, `0.7.0-dev (build 11669, commit 620d2225c)` |
| Runtime library resolution | `ldd llama-server` finds every `libllama*`/`libggml*` inside the staged `bin/`; `RUNPATH` is `$ORIGIN` (`captures/server_runtime.txt`) |
| Card identity / emptiness | PASS: card 2 was empty at setup; the P7 manifest pins card 7, `GPU-3719bd35…`, 5 MiB used by no compute process and 48,427 MiB free at P7 start |
| Pinned files | PASS, all five hashes above |

## 3. What was decided alone

- **Staged the GGUF from HuggingFace on Ada instead of relaying it over Tailscale.** The source
  repository, revision, file name and final sha256 are the ones the reviewed registry names; the
  committed pin is the final file sha256. No signed value changed.
- **Staged the reviewed TASL-2 `llama.cpp` build instead of rebuilding on Ada.** The build is the
  pinned build (`620d2225c`) and the Ada card is the same `sm_89` architecture as the source card.
  Its absolute RUNPATH pointed at the TASL-2 account, so the staged copy was given a `$ORIGIN`
  RUNPATH with `patchelf`; the version output is unchanged and `ldd` resolves every library
  inside the staged `bin/`. Both the upstream hash `646caa00…` and the Ada installation hash are
  recorded in `captures/pins.txt`.
- **Built the audit package tree on Ada** from the four pinned package versions (plus their
  declared dependencies) instead of relaying the tree over the relay. The Ada tree hash is the
  shim pin for revision 7; `captures/packages.txt` shows the four versions after the shim is on
  `PYTHONPATH`.

## 4. P7 smoke

`p7/result/manifest.json` is the Ada-route campaign manifest used by P7 (revision 6 pins, Ada model/host/leases); `p7/manifest.json` is the checked-in generator source, and the rendered result is under `p7/result/`.
`p7/make_observed.py` builds `observed.json` from the live card only after the lease is held.
`p7/run_p7_ada.sh` starts the frozen server under the card lease and runs the seven rule arms on
`openml_climate` at seeds 6301 and 6302, then applies the accepted worker-gate classifier with the
revision 6 limit of 18.53 %. The result, its captures and the independent review are recorded in
§6.

## 5. P7 attempt log

- **Attempt 1** (run id `d3a-p7-ada-20261129-a`, seed 6301): lease `gpu7` at `02:07:19Z`, server
  ready `02:07:28Z`, stopped at the first proposer call (`02:07:29Z`, `rc=1`) with
  `ImportError: langchain-openai is required for OpenAI-compatible providers`. No worker run and
  no training happened; the attempt's outputs are kept under `p7_20261129/attempt-1-env-failure/`,
  the attempt status is `p7/result/attempt-1-env-failure.log` and the traceback is
  `p7/result/attempt-1-traceback.log`.
- **Attempt 2**: after provisioning `langchain-openai` 1.7.3 into the same venv (the four audited
  package versions are unchanged), lease `gpu7` at `02:08:35Z`, server ready `02:08:41Z`. Seed
  6301 ran with the same run id `d3a-p7-ada-20261129-a` in a new scope and finished `rc=0` at
  `02:25:33Z`; seed 6302 ran as `d3a-p7-ada-20261129-b` and finished `rc=0` at `02:40:54Z`.
  `run.status` therefore has three lines: `seed 6301 rc 1` (attempt 1), then `seed 6301 rc 0` and
  `seed 6302 rc 0` (attempt 2). The result and worker gate are in §6.

## 6. P7 result — worker gate PASS on the RTX 6000 Ada

The exact revision 6 runtime on Ada completed both replicate seeds. The worker gate passes at
16.6667 % against the stage STOP of 18.53 %.

| Item | Value |
|---|---|
| Run | attempt 2: seed 6301 `d3a-p7-ada-20261129-a`, seed 6302 `d3a-p7-ada-20261129-b`; `openml_climate`, seven rule arms |
| Lease / card | `gpu7.lock`; card 7, `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, RTX 6000 Ada 49,140 MiB, driver 545.23.08 |
| Server | `llama-server` build `0.7.0-dev (build 11669, commit 620d2225c)`, exact frozen argv `-c 32768 -ngl 999 -np 1 --jinja`, thinking off, q8_0 K/V (`result/server_argv.txt` sha256 `f90b9110…`); `cache_prompt` false is the harness default and is captured in `result/cache_prompt.txt` |
| Start / end | attempt 1 `02:07:19Z`–`02:07:29Z`, seed 6301 `rc=1` (env failure); attempt 2 server ready `02:08:41Z`; seed 6301 `rc=0` `02:25:33Z`; seed 6302 `rc=0` `02:40:54Z` |
| Campaigns | 14/14 `complete`, 276 trials, 230 successful, 46 failed, 15 skips, 0 runtime errors, 0 unadmitted errors |
| Failures | all 46 `invalid_config`; 0 `runtime_error`, 0 precheck |
| **Worker gate** | **PASS**: 46/276 = **16.6667 %** ≤ 18.53 % (`result/worker_gate.json` sha256 `bac3ccbb…`) |
| Harness-only sensitivity | 46/200 = 23.00 % > 18.53 % (sensitivity only, as declared) |
| Peak GPU memory | attempt 2: 21,697 MiB used, 26,735 MiB free; attempt 1: 21,509 MiB used. `result/gpu_samples.csv` (sha256 `78c7fa88…`) mixes both attempts: four attempt-1 samples at `02:07:20–02:07:27Z` and a 68 s gap before attempt 2 |
| GPU time | attempt 2: 32 min 13 s server span (about 0.54 GPU-h); attempt 1: about 10 s |
| Exit | `run.status` has `seed 6301 rc 1`, `seed 6301 rc 0`, `seed 6302 rc 0`; `run-b.log` ends `worker_gate_rc=0`, `done` (`result/run.status` sha256 `ec6c912b…`, `result/run-b.log` sha256 `b5ab55b9…`) |

Per-arm totals over the two seeds (campaign wall seconds, successes/trials, skips):

| Arm | Wall s | Success | Failures | Skips | LLM calls |
|---|---|---|---|---|---|
| A0 | 337.0 | 29/40 | 11 | 0 | 40 |
| A0R | 355.3 | 29/40 | 11 | 4 | 44 |
| A1 | 312.2 | 30/40 | 10 | 1 | 41 |
| A2 | 372.8 | 29/40 | 11 | 10 | 50 |
| FIXR3 | 132.3 | 36/36 | 0 | 0 | 14 |
| EGATE | 114.3 | 40/40 | 0 | 0 | 6 |
| LADDER | 300.3 | 37/40 | 3 | 0 | 40 |

The result is stored under `p7/result/` with these sha256 values:

| File | sha256 |
|---|---|
| `worker_gate.json` | `bac3ccbb655ccc2e82a1a658f294d6d142ea703b8960f3aa636390f3017a9ee9` |
| `worker_gate.stdout` | `daa6da58cbe4e543b9b4f1261a85609e8d1b7ab53aacb609db3b333d90d24d74` |
| `manifest.json` | `e7ddc274b5353fc38ce1dfc413da8ef7f542dadfb3ff3fb221530d5cd77a09dd` |
| `observed.json` | `c38dede48b91abcddcb89d29720a4a7ee6c00d60934db7884103c82b111d5cba` |
| `run-b.log` | `b5ab55b977fcb677475e56b7cafe0f5ee83cb598c3c4dc50b3dfca3167df9e88` |
| `run-s6301.log` | `54a357edf32e11614a751421e10e76ebe612ce42215359610d4f04e726004315` |
| `run-s6302.log` | `c000ebc594e8cf9eef4a87d1320159e1b84009651599dd150cb73e75677e2cde` |
| `run.status` | `ec6c912b3f39a162b548bc0a50a4910558e029e18fd6bc0fa9bc60a5536a5bea` |
| `gpu_samples.csv` | `78c7fa88f6aa8a26731d58977daf4643c4520073d4a6977a0aed6e6704b68e35` |
| `server_argv.txt` | `f90b91107717e6953d0d748f8e04e8bd9e72d7a71fb7fe6285d0ffb5bf72b1a4` |
| `cache_prompt.txt` | `096cf9d57c67a89126d82f94b2279f53266576dcda83400a8cc6d1972d0d7774` |
| `attempt-1-env-failure.log` | `09472fa8f86e81f688d6feb2b12e535fe897e97aadfbda2101536bc867e9f922` |
| `attempt-1-traceback.log` | `33b7e7ef6e8aaaa1ef8a39c89d64ed13feeb864a99c770d540e57848cc05fc73` |
| `run_copy_hashes.txt` | `5fef70e98b1e06731be741787b77190f9c1a91d8f2feb7c5d13c03e1412b103e` |

`result/run_copy_hashes.txt` records the Ada run copies: `run_p7_ada.sh` `8d3343af…`,
`worker_gate.py` `a154c774…`, `make_manifest.py` `695bf3a3…`, `make_observed.py` `ffdc616a…`,
identical to the branch assets, and the generated `manifest.json` `e7ddc274…` / `observed.json`
`c38dede4…` under `p7/result/`. No evidence campaign, chunk, label, test or evaluation value was
read: this is an engineering worker-gate smoke on `openml_climate` seeds 6301 and 6302 only. The
run records' embedded `task` is still `compute/20261127-27` and their `design_note` mentions a G6
audit; the current card does not ask for one, and no audit output exists.

**Decided alone:** recorded the P7 result on the same environment branch and kept the raw captures
under `p7/result/`; the independent review is recorded separately on a review branch.
