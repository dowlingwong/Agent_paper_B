# compute/20261219-75 add. 99: kev (b) build + partial re-trace + N22 job submitted on Ada

Follows `reports/20261220-75-98-trace-kev-stop/` (`00ffdcb44`). The task card is add. 99 (Coordinator `b0f1560a2`), and the research tip is unchanged at `e7bb7cf880b65a6f56f7fd3c613fa34ca5b333d8`.

- **Receipts:** `receipt-0701` and then `receipt-0715`. The link was re-checked against the live socket identity before the intent.
- **Ada contact:** the 07:30:29Z submit, which the spacing guard allowed (315 s after the previous contact). That is the 5th Ada contact this round.

## Job

- **tmux `pbc-20261220-75-r163-kev-50238e5a`**, pane PID **2687679**, started 07:30:35Z.
  - The journal has the intent, then the submitted record with `remote_id` `tmux:pbc-20261220-75-r163-kev-50238e5a 2687679`.
- **Launch guards:** r162's status must be `pass`; the runtime must exist; `runtime/wheelhouse-50238e5a` and the run dir must not exist.
- **Bundle:** `deploy3.tgz` `0c9235501b69087062a02ca0815fe00f58b87114c034e22d7d5548a12240939b`, manifest `e3814ea4…`, `rt3.sh` `7adf4ccc…`. `trace_imports.py`, the pin and the r1 tree are unchanged.
- **Before any change, the job refuses:**
  - unless the S2a digest still equals `d44dac37…`;
  - if `kev` is already installed;
  - if the wheelhouse already exists.

**What it does:**
- **N22, read-only:**
  - `loginctl show-user 1008 -p Linger`;
  - the logind `KillUserProcesses` property (busctl `get-property`);
  - the `KillUserProcesses`, `KillOnlyUsers` and `KillExcludeUsers` lines in `logind.conf` and `logind.conf.d`.
  - Output: `n22.txt`.
- **Item 1:**
  - It fetches `jaredpalmer/kev@2074cc44256200bb37540103fa4572901faa10f3` alone (`git fetch --depth 1 <sha>`). This is the job's only network use. It then verifies HEAD and records the commit, tree and `ls-files -s`.
  - kev's `build-system` is `setuptools>=77` / `setuptools.build_meta`.
  - The runtime already holds the hash-locked **setuptools 84.2.1** and **wheel 0.48.0**, so the PEP 517 `build_wheel` runs with the runtime's own interpreter: no build isolation, no index, `env -i`, and inside `unshare -rn` (no network) when the host permits it (recorded in `build_env.txt`).
  - The wheel goes to `runtime/wheelhouse-50238e5a/`. The job records its SHA-256, its file list and the backend versions.
  - `pip wheel` is not used, because the uv venv has no pip. The backend call is the same thing `pip wheel --no-deps --no-build-isolation` would make.
- **Item 2:**
  - `uv pip install --require-hashes --no-deps --no-build --no-index --find-links <wheelhouse>`, using `lock-kev.txt` with the built wheel's sha256.
  - Then freeze, check, and the **S2a re-bind** (`s2a_kev.json`).
- **Item 3, PARTIAL:**
  - The attempted-import trace runs with `kev` present, with `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` and the stand-in pin and base.
  - It records every attempt up to the tokenizer and base load: kev's module-import time, including `kev.*` and any optional `causal_conv1d`/`fla`/`mamba_ssm` at import.
  - **Model construction is not reached.** That needs the real Kev base (Qwen3.5) and the bound K/P pin on Ada, from a non-§4A path. Locating them is the next step.
  - A static read of `kev/model.py` at the commit (Mac, nothing executed): it imports `torch`, `transformers` (`AutoModel`, `AutoModelForCausalLM`, `AutoTokenizer`, `DynamicCache`, `cache_utils.LinearAttentionCacheLayerMixin`) and, lazily, `peft`, `.shared_prefix` and `.cuda_graphs`. There is no top-level `causal_conv1d` or `fla` import.
  - The risk named in add. 98 sits in transformers' `qwen3_5` Gated DeltaNet layer (`use_kernel_func_from_hub_with_fallback(…, "causal_conv1d")`), so it is reached only by model construction or a forward pass.
- **Item 4 (C12 torch half and `ldd`)** is not in this job. It follows the full trace.

## Next (Compute)

1. Read r163 (≥ 5 min after 07:30:29Z, one loop). Publish the wheel hash, file list, backend, the S2a re-bind, the partial trace and N22.
   - If Linger is off, it is reported for the Coordinator's decision.
2. Find a non-§4A, already-present Kev base (Qwen3.5-0.8B) and the bound K/P pin on Ada. Then run the full trace through model construction, CPU-only, offline.
   - If `causal_conv1d`, `laya` or `startlux_decide` is attempted, it is reported with the fallback target, and nothing is built.
3. Code items R13 (refuse every Linux plan without `lane_cgroup` in `admit`, in `launch_contained` and in proof admission), R14 (`bin/` bound as a whole tree), N18 (pidfd or start-identity host watch at ≤ 1 s, `O_CLOEXEC` control fds, Local's forked-worker test), N19, N20 and N21 (`exec` leader, enforced). One fix tip, then Local's single re-check.

**Job IDs:**
- r163 `pbc-20261220-75-r163-kev-50238e5a` (2687679): running.
- r162 (2604618) and r161 (2516741): finished and read.

No other job. No local branch or worktree was added.
