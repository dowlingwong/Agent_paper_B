# D.3b stage-b launch code: independent recheck (Claude, tier E)

Code-Commit: 5c5ef7e8b5c39c010e83e0eab39335938c4d49a6
Verdict: ACCEPTED

**Rechecked.**
- Local `local-20261208-02-d3b-stage-b-launch` @ `5c5ef7e8b5c39c010e83e0eab39335938c4d49a6`. This is three commits on
  `ee04e1b9`: `78243716`, `e150dc49` and `5c5ef7e8`.
- Compute `compute-20261208-01-d3b-env-lock` @ `35e17bcfe6475100aae36c3099b971399b4fb6e9`.

The prior review is `review-20261208-d3b-stage-b-claude` @ `6c129927` (ACCEPTED WITH MINORS: m1–m5, N1–N4).

**Method.** I read committed bytes only, in a scratch clone, and opened no sealed payload, label or credential.

## Status

| Item | Status | Evidence |
|---|---|---|
| m1 ruled m6 wording | **RESOLVED** | Compute's RECORD and the `a3_reproduce_traindev.py` docstring now carry "scored train/dev only; the feature tables were loaded in full, as in the A3 fit; no labels read". The script changed only in its docstring (`ceb28bde…` → `8811c08f…`), and the receipt bytes are unchanged. The draft note and PROTOCOL use the same wording. |
| m2 bind the train/dev receipt | **RESOLVED** | The manifest has `extension_proposal.a3_train_dev_reproduction` = `captures/a3_reproduction_traindev.json`, `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc`, code commit `1de0ac59`. The draft note has the key `a3_environment_reproduction_sha256: 7a97751e…`. The PROTOCOL draft decision binds it. `read_authority` requires the note field to equal the manifest pin and the published bytes on main to hash to it. `SHA256SUMS` verifies, and the deployment re-pins the manifest. |
| m3 receipt chain in code | **RESOLVED** | `verify_receipts` requires `env.a3_reproduction_receipt_sha256` to equal the manifest's train/dev receipt. A test covers the refusal. |
| m4 sidecar runtime | **RESOLVED** | The manifest has `route.sidecar_runtime`: `/data1/zli538/paperb_p4_20261127/venv/bin/python`, sha256 `8a652c48…`, Python 3.12.10, torch 2.6.0+cu124, transformers 5.19.0. Those values equal Compute's capture `stageb-m4/interpreter.sha256` and `import.json`. `learned.check_sidecar_runtime` refuses a different path, version, binary hash or package version. `serve_a5` checks the manifest's SHA-256 (`--manifest-sha256`) and no longer imports `adapter` or the harness. The smoke receipt's `sidecar_runtime` must equal the manifest. Tests cover the path, hash and torch refusals. Compute's import check (`-m r1.c3.d3.learned --help`, rc 0, P.4 interpreter, `AR_HARNESS_ROOT` set) ran at `ee04e1b9`. The new entry point imports less than that one did, and PROTOCOL repeats the check before the official smoke. |
| m5 sidecar lost at end sample | **RESOLVED** | PROTOCOL now says a loss after the last campaign and before the final health sample is an infrastructure loss that needs a fresh attempt. |
| N1 "exact" | **RESOLVED** | The PROTOCOL draft decision no longer says "exact". |
| N2 `/proc/<pid>/exe` | Open, optional | This is parity with the D.3a guard; the binary hash and argv are checked. |
| N3 GitHub reachability | **RESOLVED** | `git ls-remote` from `ucrtasl` returned rc 0 with `18af12b7… refs/heads/main` (`stageb-m4/git-ls-remote.txt`). |
| N4 worker-time CUDA check | Unchanged, low risk | As before. |

## New NIT

- **N5. The manifest pins the earlier Compute RECORD.** `extension_proposal.record` is still
  `4eb808ac…`, the RECORD at `1de0ac59`. Compute's RECORD at `35e17bcf`, which carries the m1 wording and the m4
  section, hashes to `5393544c…`. The binding receipt (`7a97751e…`) and the lock (`d0c16787…`) are unchanged, so
  nothing gated depends on this. Re-pin the record (and `code_commit`) when the coordinator merges `35e17bcf`.

## Tests

- `r1/tests/test_d3*.py` plus `test_c3_sidecar.py`: 590 passed, 9 failed, 4 skipped.
- The failures are the same 9 as on base: `test_d3_gate_output` ×8 and
  `test_d3_hpo_runner::test_g6_default_runner_uses_the_bound_openml_cache`, both local-environment failures.
- The new tests cover the A3 receipt pin and the sidecar-runtime refusals.
- `d3b_launch_prep_20261208/SHA256SUMS` verifies.

## Decision text for the author (Proposed decision, NOT yet given)

> R1-D3B-ENV: For D.3b only, under rev 7 §6 and §13 item 13, I approve adding to the rev 7 §2 Ada campaign environment
> a separate overlay directory placed after the audit shim on the campaign `PYTHONPATH`. The overlay is installed with
> `uv pip install --target <new overlay dir> --no-deps --require-hashes --only-binary :all:` from lock
> `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06` (requirements.in
> `6a6a69e5e74676f005acdec4d714c53e80cff18dee698fc00ab71d8c4184c805`) and contains exactly transformers 5.19.0,
> tokenizers 0.23.3, huggingface-hub 2.2.0, safetensors 0.8.0, lightgbm 4.7.0, narwhals 2.29.0, filelock 4.2.4 and
> tqdm 4.67.3.
> - The venv `/data1/zli538/paperb_d3a_20261129/venv` stays unmodified (freeze
>   `4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6`).
> - The interpreter stays `89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a` (Python 3.11.12).
> - The shim stays `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804`, first on `PYTHONPATH`.
>
> I accept these differences from D.3a:
> - proposer port 8095 → 18087;
> - the A5 sidecar on 18088, in the P.4 interpreter `/data1/zli538/paperb_p4_20261127/venv/bin/python`
>   (sha256 `8a652c48c5e74e4d635e9d8d37bb075dab25c336c6b14223b7eb2e3be52171e9`, Python 3.12.10, torch 2.6.0+cu124,
>   transformers 5.19.0);
> - A3 inference under Python 3.11.12 against its fit under 3.13.15, on train/dev receipt
>   `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc`. That receipt shows frozen booster
>   `0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3` and calibration
>   `dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8`, 3,355 train/dev rows scored with the feature
>   tables loaded in full as in the A3 fit, no labels read, max abs diff 1.11e-16, 0 rows > 1e-12;
> - the overlay being visible to worker processes;
> - the listed D.3b-gated paper-code differences since `421559da`.
>
> D.3a's CPU set 64–79, `cpus-64-79.lock` and no thread overrides are unchanged. The installed-environment receipt
> (`r1_d3b_campaign_environment/v1`: overlay tree SHA-256, unchanged venv freeze, module origins, six offline
> tokenizers, A3 receipt `7a97751e…`) is to be bound in the D.3b note before the same-job smoke.

**Chinese summary.** 仅为 D.3b 批准在不改动 D.3a 原 venv 和审计 shim 的前提下,于 shim 之后加挂一个按哈希锁定、仅二进制安装的 8 包 overlay(transformers、tokenizers、huggingface-hub、safetensors、lightgbm、narwhals、filelock、tqdm),并接受端口 18087/18088、P.4 解释器运行 A5 边车、以及 A3 在 Python 3.11 下推理(训练/开发集复现最大误差 1.11e-16)这几项与 D.3a 的差异。

FINAL VERDICT: ACCEPTED (m1–m5, N1 and N3 resolved; N5 re-pin and N2 optional nits only) @ 5c5ef7e8b5c39c010e83e0eab39335938c4d49a6
