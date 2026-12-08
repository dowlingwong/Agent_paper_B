# D.3b campaign-environment fix and launch prep: independent review (Claude, tier E)

**Reviewed.** Compute proposal `compute-20261208-01-d3b-env-proposal` @ `e99fdf3859fc8e203e99c7a2ee517669c94c4185`
(`docs/r1/reports/d3b_env_fix_20261208/`). Local binding and launch prep `local-20261208-02-d3b-env-binding` @
`1f93a8ff4c60ee11c5f7263143080b5d1d99df03` (`r1/c3/d3/{assemble,campaign_chunk,job_gpu,learned,summary}.py`,
`r1/tests/test_d3b_launch_prep.py`, `docs/r1/proposals/d3b_launch_prep_20261208/`, edits to
`docs/r1/authorizations/D3B_AUTHORIZATION_DRAFT_20261130.md`). Both branch from `origin/main` `5766d5a0`. This
branch is `1f93a8ff` with `e99fdf38` merged in. The merge was clean.

**Method.** I read only committed bytes from a scratch clone. I did not open any sealed payload, label, test proposal
or credential. Package metadata and hashes come from PyPI's JSON API. I downloaded the three relevant wheels
(lightgbm, huggingface-hub, transformers), checked each against the locked sha256 and inspected them without
running them. The harness at `9bb41680` was read from a local clone. Tests were run with
`/Users/wongdowling/anaconda3/bin/python3.11`.

## Answers to the five questions

1. **A venv change is needed, and it is a rev 7 campaign-pin change.** Rev 7 §2 fixes the campaign environment for
   both stages as the Ada venv (`…/paperb_d3a_20261129/venv`, Python 3.11.12, `89b2f516…`) plus the audit shim
   (`b69a44d0…`). No rev 7 text, D.3b draft or image-route record gives the campaign process an environment that
   already has these packages:
   - The v2.2 image is the HTCondor/GridKa route and cannot run on Ada.
   - The P.4 venv is Python 3.12.10 with `langchain-openai` 1.2.1 and `openai` 2.36.0. The D.3a proposer client is
     1.7.3 / 3.41.0, so using the P.4 venv would break pairing on the proposer client.
   - R1-D3B-SIDECAR uses the P.4 venv for the A5 sidecar only.

   The campaign process itself needs these packages. A3 loads in-process (`d3/learned.load_a3` → `lightgbm.Booster`
   inside `RuleController`). The A5 controller loads the pool tokenizers in-process (`d3/adapter.py:398–402` →
   `train/serialize.load_tokenizer` → `huggingface_hub.snapshot_download` + `transformers.AutoTokenizer`). Rev 7 §6
   requires D.3b to run on byte-identical pins, with any difference "listed in the D.3b note and decided by the
   author before launch (§13 item 13)". Changing the venv contents changes the environment freeze that every job
   record names. **So this needs the author's decision.** Compute and Local both say so, and I agree.
2. **The versions match the training and serving stacks.** transformers 5.19.0, tokenizers 0.23.3,
   huggingface-hub 2.2.0 and safetensors 0.8.0 equal the P.4 venv and the v2.2 GPU freeze (`50238e5a…`) used to
   serialize, train and calibrate A5. lightgbm 4.7.0 equals the A3 Run-I environment (`e5363669…`, ADDENDUM n1).
   The Python version differs: A3 was fit under CPython 3.13.15, and the arms-frozen toolchain keys
   (`python`, `numpy`, `lightgbm`) record that. D.3b runs 3.11.12. Calling LightGBM 4.7.0 `predict` on a float64
   NumPy matrix should give the same bits on both, but the proposal does not show it (MAJOR M1).
3. **`--no-deps` is the right method, but the five-package set will not import (BLOCKING B1).** There is one good
   result. No D.3a-shared code imports any of the five packages. The only imports are lazy, in `arms.LGBMPrior.fit`,
   `arms_freeze.toolchain`, `d3/learned.load_a3` and `r1/c3/train/*`. The harness `pyproject.toml` depends on none of
   them. Site-packages comes after the shim on `sys.path`, so NumPy, SciPy, scikit-learn and pandas still resolve to
   the shim. The rule layer, screen, keep threshold and KG verify therefore behave the same before and after the
   addition. The code edits are also stage-gated (below).
4. **The hashes are sound.** All 51 locked hashes equal PyPI's published digests (2/6/17/24/2, none missing and none
   extra). `captures/SHA256SUMS` and `d3b_launch_prep_20261208/SHA256SUMS` verify. The manifest's record and lock
   pins equal the `e99fdf38` bytes (`30156d00…`, `9039b060…`). There are two small hardening gaps, m3 and m5.
5. **The prep code is sound, with minor gaps.**
   - **Token accounting.** The root cause is correctly identified. In the committed D.3a P7 capture, FIXR3 and EGATE
     have 0 `llm_call` events for 7 and 3 charged calls. For A0, A0R, A1, A2 and LADDER the old and new token rules
     give identical totals (for example, A2: 80 events = 80 calls, 180,888 / 10,953 tokens).
   - **The A3/A5 path records usage per call.** A3 and A5 go through `run_real_campaign`. At `9bb41680` that function
     calls `_emit_llm_call` for initial and charged revision proposals (`campaign.py:1440/1484/1633/2142`). The event
     payload copies `prompt_tokens`/`completion_tokens` from `_usage_from_response`, which returns `None` when the
     backend reports no usage.
   - **A missing count STOPs.** `manager_token_counts` STOPs when an event is missing, a field is missing, or a value
     is a bool, negative or a string. `SummaryStop` now exits the chunk with rc 2, and G7 rechecks the totals against
     the sealed stream.
   - **GPU isolation.** `job_gpu exec` checks the FD-9 lock and the live UUID, then sets
     `CUDA_VISIBLE_DEVICES=<UUID>`. `job_gpu check` walks the job tree and requires the server and sidecar PIDs to be
     in it with a context only on the leased UUID. Any job PID seen on another card is a STOP. NVML is not filtered by
     `CUDA_VISIBLE_DEVICES`, so another card is visible to the check.
   - **No design drift.** 14 chunks, 7 nodes, seeds 6201–6218, repetition 0, W = 20, cap 80, `a6_entered: false`,
     RTX 6000 Ada. The D.3a reference hashes (`85c28272…` outcome, `e4218377…` analysis, D.3a manifest and roster)
     match the committed files. The minor gaps are listed below.

## Findings

### BLOCKING

**B1. With `--no-deps`, the five packages leave lightgbm unimportable and transformers' dependencies unverified.**
- **lightgbm.** lightgbm 4.7.0 imports `narwhals` at module top (`lightgbm/basic.py:26–28`,
  `lightgbm/sklearn.py:10–12`; `Requires-Dist: narwhals>=1.15`). No declared dependency in the campaign stack
  provides narwhals:
  - scikit-learn 1.8.0 needs numpy, scipy, joblib and threadpoolctl;
  - pandas 3.0.3 needs numpy and python-dateutil;
  - the langchain-openai / openai / tiktoken / langgraph stack has no narwhals.

  The shim was built from "the four pinned package versions plus their declared dependencies" (Ada ENVIRONMENT §3),
  so narwhals is very likely absent. The A3 fit environment had narwhals 2.29.0 (ADDENDUM n1), and v2.2/P.4 have
  2.27.1. The record's list of dependencies that are "already satisfied" (`regex, requests, packaging, pyyaml,
  filelock, tqdm`) leaves narwhals out. After this lock is installed, `from lightgbm import Booster` would raise
  `ModuleNotFoundError`. Post-install step 3 would catch that, but only after the author had approved a lock that
  cannot work, which forces a second campaign-pin decision.
- **The record's dependency claim is incomplete in general.**
  - huggingface-hub 2.2.0 declares click, filelock, fsspec, hf-xet, **httpx2**, packaging, pyyaml, tqdm and
    typing-extensions.
  - transformers 5.19.0 declares typer and `regex>=2025.10.22`. It enforces regex, tqdm, packaging, filelock, numpy,
    pyyaml, tokenizers, huggingface-hub and safetensors at import time (`dependency_versions_check.py`).
  - On the tokenizer path these are hard imports at import time: `httpx2` and `httpcore2`
    (`huggingface_hub/file_download.py:16`, `hf_api.py:36–37`) and `filelock` (`utils/_fixes.py:12`, through
    `WeakFileLock`).
  - httpx2 is plausible, because openai 3.41.0 requires `httpx2>=2.12.0`. No package in the stack evidently provides
    filelock.
  - The full pre-install freeze (`4dea727f…`) is not committed, so none of this can be checked. A `--no-deps` dry run
    cannot detect a missing dependency, so the dry run is not evidence for the claim.

**Required before the author is asked:**
- (a) Commit the full pre-install `uv pip freeze` (bytes hashing to `4dea727f…`) and a top-level listing of the shim.
- (b) Add `narwhals` to the lock, hash-pinned and still `--no-deps`. I recommend `==2.29.0`, the A3 fit version.
  2.27.1 (the P.4/v2.2 version) is also acceptable, because NumPy-input prediction never touches narwhals. Also add
  any of `filelock`, `httpx2`/`httpcore2` or `regex` that the freeze shows missing or below its floor.
- (c) Rehearse the install into a scratch target, not the signed venv. For example:
  `uv pip install --target <scratch>/d3b_overlay --no-deps --require-hashes --only-binary :all: -r <lock>`,
  then run with the shim first on `PYTHONPATH`:
  - the imports;
  - `pool_tokenizers(local_files_only=True)` for all six snapshots;
  - the A3 booster load and prediction;
  - an `importlib.metadata` requirement audit that lists every unmet declared requirement, with the reason it is
    never imported (click, fsspec, hf-xet and typer are expected to be unmet and unimported).
- Only then route the lock to the author. Local's manifest and protocol pin lock `9039b060…`, so they need the new
  lock hash.

### MAJOR

**M1. No evidence yet that A3 in D.3b equals the frozen A3 predictor.**
- **Problem.** The planned check is "one prediction on the synthetic fixture". That proves the booster loads. It does
  not prove the outputs are the same as at freeze, and the Python version differs from the frozen toolchain
  (3.13.15 → 3.11.12).
- **Required.** The environment receipt (or the scratch rehearsal) should recompute the selected primary A3's
  committed calibrated predictions on a label-free train/dev input set and show a maximum absolute difference of 0.
  It should use the frozen booster plus temperature through `d3.learned.load_a3`, read no label columns and no test
  proposal, and run in the D.3b interpreter. The toolchain difference must also be listed in the D.3b note.

**M2. The list of D.3b-vs-D.3a pin differences is incomplete, and the CPU set was dropped.** Rev 7 §6 requires every
difference to be listed in the D.3b note for the author. Diffing the D.3a launch manifest (`2b7e4470…`) against
`campaign_manifest.draft.json` shows, beyond the arms, stage and environment block:
- (i) the proposer port and `base_url` move from 8095 to 18087, and the sidecar is on 18088. The D.3a Ada record
  treats `--port` as part of the reviewed argv.
- (ii) `route.cpu_affinity` (`64-79`) and `route.cpu_lease_path` are absent. D.3a ran the probe, server and
  `campaign_chunk` (and so the workers) under `taskset -c 64-79`. Its driver STOPs when the manifest affinity is
  unreadable. No thread variables were set, so the BLAS/OpenMP thread count followed the 16-CPU affinity.

If D.3b workers run with a different CPU count, worker floating-point results can drift from D.3a's for identical
configurations, which weakens pairing. The D.3b binding should restore a 16-CPU per-job affinity and CPU lease with
the same thread environment, or list the change for the author. The D.3b draft note should carry one explicit
difference list: the environment addition, the A3 runtime Python, ports and CPU set.

### MINOR

- **m1. The sidecar inherits `PYTHONPATH` through `job_gpu exec`.** `leased_environment` forwards all of
  `os.environ`. If the guard is run with the 3.11 shim or a D.3b overlay on `PYTHONPATH`, the P.4 3.12 sidecar
  imports those first. Rehearsal c set `PYTHONPATH="$A/repo"` for the sidecar, but PROTOCOL's `job_gpu` example does
  not. State it, for example `exec -- env PYTHONPATH="$REPO" "$P4" -m r1.c3.serve …`, and record each service's
  `PYTHONPATH`.
- **m2. `job_gpu check` does not read `/proc/<pid>/environ`.** It only catches a process started outside
  `job_gpu exec` once that process has a CUDA context on another card. Rehearsal c already checked the server's
  environ pin. Add the same check for every job-tree PID: `CUDA_VISIBLE_DEVICES` must equal the UUID. It is cheap and
  closes the gap before a context exists.
- **m3. The lock allows a source build.** It also lists sdists and every platform wheel. With `--require-hashes`
  only, a glibc older than 2.28 (the lightgbm wheel is `manylinux_2_28`) would fall back to building lightgbm or
  tokenizers from source, and build dependencies are not hash-pinned. Use `--only-binary :all:` (or uv `--no-build`).
  Record the exact installed wheel filenames and sha256 values, and confirm `libgomp.so.1` resolves for
  `lib_lightgbm.so`.
- **m4. Prefer an additive overlay to an in-place install.** Putting the packages in a separate hash-pinned
  directory, appended after the shim on `PYTHONPATH` for D.3b jobs only, gives the same author decision. It also
  keeps the D.3a venv's freeze `4dea727f…` and its recorded environment byte-intact for any later D.3a-paired use,
  and is reversible. This is offered to the author as an option, not a requirement.
- **m5. The probe captures are mislabelled or incomplete.**
  - `env-p4-shim.json` is byte-identical to `env-p4.json` (both `eb6d52d3…`), so the "P.4 with shim" probe did not
    put the shim in effect. Relabel or drop it.
  - `check_env.py` does not print `sys.path`/`PYTHONPATH`, and does not audit the declared dependency closure.
  - For sklearn, `distribution_version` is `null` because the distribution is named `scikit-learn`.

### NIT

- **n1.** `manager_token_counts` accepts an explicit 0, while PROTOCOL asks the smoke to require nonzero counts.
  This is fine: the harness reports `None` for missing usage, which STOPs. The two documents could use the same
  wording.
- **n2.** A charged call with no `llm_call` event, such as an `llm_call_failed` event or an observer charge, gives a
  count mismatch and so a STOP. That fails safe, and A2's P7 stream shows 80/80. Note it in the smoke spec so that a
  STOP of this kind is diagnosed quickly.

## Tests

- `r1/tests/test_d3b_launch_prep.py`: 13/13 pass. One test uses the real `_emit_llm_call` and `CampaignEventStore`
  at `9bb41680`.
- `r1/tests/test_d3*.py` plus `test_c3_sidecar.py`, base `5766d5a0` against `1f93a8ff`: 565 → 578 passed. The same
  9 tests fail on both: `test_d3_gate_output` ×8 and `test_d3_hpo_runner::test_g6_default_runner_uses_the_bound_openml_cache`.
  These are local-environment failures. The same skips appear on both (ConfigSpace, SMAC3, torch).
- No D.3a code path changes:
  - `summary.compute_fields` uses the new rule only when `table_stage(stage) == "D.3b"`;
  - `assemble.build` turns on `require_manager_usage` only for D.3b;
  - the `campaign_chunk` change only adds `SummaryStop` to the caught exceptions.

## Author decision

This is a rev 7 §6 / §13 item 13 campaign-pin change, so the author must decide it. The decision should be taken only
on the corrected lock from B1, with the differences from M2 listed. Proposed decision text (NOT yet given):

> R1-D3B-ENV: For D.3b only, I approve adding to the rev 7 §2 Ada campaign environment exactly the reviewed,
> hash-pinned, binary-only, `--no-deps` lock `<new lock sha256>` (transformers 5.19.0, tokenizers 0.23.3,
> huggingface-hub 2.2.0, safetensors 0.8.0, lightgbm 4.7.0, narwhals 2.29.0, plus any import dependency the
> committed freeze shows missing), installed as `<in-place venv | separate overlay after the shim>`. The interpreter
> `89b2f516…` and shim `b69a44d0…` are unchanged and the shim stays first on `PYTHONPATH`. I also accept the listed
> port (18087/18088), CPU-set and A3-runtime-Python differences. The post-install freeze, import, tokenizer and
> A3-reproduction receipt is to be bound in the D.3b note before the same-job smoke.

FINAL VERDICT: CHANGES REQUIRED (environment lock: B1 blocking, M1–M2 major; launch-prep code ACCEPTED WITH MINORS) @ 1f93a8ff4c60ee11c5f7263143080b5d1d99df03
