# D.3b campaign environment — overlay install and receipt (8 December 2026)

**Task.** `compute/20261208-01` (D.3b first priority), last section "AUTHORIZED (8 Dec 11:50):
R1-D3B-ENV — install the overlay and publish the environment receipt (CPU, parallel)".

**Result.** **PASS.** The reviewed eight-package overlay is installed at
`/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208`; the signed campaign venv (freeze
`4dea727f…`) and the audit shim (tree `b69a44d0…`) are byte-identical before and after. The verification loaded
the A3 model and bound the prior **train/dev-only** A3 receipt (3,355 targets, max abs diff
`1.1102230246251565e-16`, 0 rows > 1e-12) under the D.3b Python 3.11.12 environment, loaded all six offline
tokenizers, and resolved `libgomp`. The 3,355-row receipt was produced by the earlier reviewed env-lock run
(`code-64e45a3e`, scratch `env-lock-20261208b/overlay`); the receipt run re-loaded the A3 model and scored only
a synthetic 2×30 zero matrix, so the record binds the prior receipt rather than claiming it regenerated all
3,355 rows. No GPU was used by these receipt steps, no campaign was started, and no test label or evaluation
value was read.

**Authority and exact bindings.**

| Item | Value |
|---|---|
| `origin/main` | `483a6f42594af3d638118c2db1be226c933b2cd0` |
| PLAN §10 row | `R1-D3B-ENV` (8 December 2026 (a), author) |
| lock | `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06` |
| `requirements.in` | `6a6a69e5e74676f005acdec4d714c53e80cff18dee698fc00ab71d8c4184c805` |
| D.3a venv freeze (before / after / verify) | `4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6` |
| campaign interpreter | `/data1/zli538/paperb_d3a_20261129/venv/bin/python`, Python 3.11.12, sha256 `89b2f516…` |
| audit shim tree | `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804` |
| overlay path | `/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208` |
| overlay tree sha256 | `daece9a84e2eda0d96596e69bb9005c6824ba446861a8f9b45d7a94c69eb1528` |
| A3 train/dev receipt | sha256 `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc` |
| host | Ada `ucrtasl`, account `zli538`, CPU only |

**What ran.**

1. `run_d3b_env_install_20261208b.sh` (install): checked the staged lock and shim, captured the pre-install
   venv freeze and shim tree, installed the lock with
   `uv pip install --target <overlay> --no-deps --require-hashes --only-binary :all:`, then captured the
   post-install freeze/tree. The install itself returned rc 0 and installed exactly the eight named
   distributions. Its first verification step (`verify_env.py`, sha256 `b991ba9b…`) failed with
   `ModuleNotFoundError: numpy` because it was invoked with `-IB`; `-I` ignores `PYTHONPATH` even though the
   script had exported the shim+overlay. This is a verification-path error, not an install error; the run is
   preserved as `d3b-env-install-20261208b` and the failed verifier bytes were not retained.
2. `run_d3b_env_verify_20261208c.sh` (verify): ran the **revised** read-only verifier (captured `verify_env.py`,
   sha256 `f0009642…`; invoked as `-B -` on stdin, not the failed `-IB <file>` form) with
   `PYTHONPATH=<shim>:<overlay>`, the exact D.3b interpreter and the staged A3 train/dev receipt. It returned
   rc 0 (`status: EXIT=0 DONE`), wrote `env-receipt.json` and `install-evidence.json`, and re-checked the
   shim tree and venv freeze after the install.

**Receipt contents and checks (all captured under `captures/`).**

- `env-receipt.json` (sha256 `0c3a63e1…`), schema `r1_d3b_campaign_environment/v1`: host, user, Python
  3.11.12, executable and its sha256, `PYTHONPATH`, `sys.path`, overlay path/tree sha256, the eight installed
  distributions, module origins and versions (the eight overlay packages plus `numpy`, `pandas`, `scipy` and
  `sklearn` from the audit shim), and the six offline tokenizers (`laya-typed-decisions`,
  `qwen3.5-0.8b-base`, `qwen3.5-4b-base`, `startlux-0.8b-instant`, `startlux-2b-instant`,
  `startlux-4b-instant`) with class, length and vocab size.
- `a3_reproduction_traindev.json`: the train/dev-restricted successor to the disclosed 6,658-row receipt,
  with `included: ["train","dev"]`, `excluded: ["test"]`, split sha256
  `4dd46796…`, 3,355 targets, 1,839 exact rows, max abs diff `1.1102230246251565e-16`,
  `n_over_1e-12: 0`, and A3 booster/calibration/prediction digests. It was produced by the earlier reviewed
  env-lock run (`code-64e45a3e`, scratch `env-lock-20261208b/overlay`); the receipt run binds its file sha256
  and loads the A3 model, but does not regenerate the 3,355 rows. `env-receipt.json` binds its file sha256.
- `install-evidence.json` (sha256 `8a668ad0…`): lock and `requirements.in` digests, install run, freeze
  before/after, shim-tree before/after, `audit_shim_tree_sha256 = b69a44d0…`, overlay path, A3 receipt. The
  fields `shim_tree_before_sha256` / `shim_tree_after_sha256` are `32a4f1bc…` because they are the SHA-256 of
  the *digest file* `shim-tree-*.txt`, not of the shim tree; the tree digest in that file and in
  `audit_shim_tree_sha256` is `b69a44d0…`.
- `libgomp-check.json` (sha256 `903762f1…`), a read-only follow-up because the original receipt did not
  record the m3/m5 item: under the same shim+overlay interpreter, `ctypes.util.find_library("gomp")` is
  `libgomp.so.1`, `ldd` on the overlay's `lightgbm/lib/lib_lightgbm.so` resolves
  `/lib/x86_64-linux-gnu/libgomp.so.1`, and that `.so` sha256 is `573d57e8…`. This was an inline probe (the
  exact producer command is in `captures/libgomp-command.txt`; it was not preserved as a run script). The
  install script's own `libgomp.txt` is empty because line 93 spells the path
  `lightgbm/lib_lightgbm.so`, missing the `/lib/` directory; the probe uses the correct path. Nothing was
  installed by this probe.
- Original `SHA256SUMS` from both runs are preserved as `install-SHA256SUMS.txt` and
  `verify-SHA256SUMS.txt`. Their `driver.log`/`status` entries can differ from the captured final files because
  the run's checksum list was written before the last tee/status flush; the outer `SHA256SUMS.txt` binds the
  captured final bytes.

**Tests and review.** CPU-only measurement; no repository code changed by this record. The run scripts are
shell; `bash -n` passes on both. `verify_env.py` is the reviewed verification script and is captured. The
independent review is `REVIEW.md` (verdict `ACCEPTED WITH MINORS`); its F1–F6 are documentation, provenance,
manifest-hygiene and binding-completeness findings, all addressed in this revision: the A3 receipt provenance
and the `-IB`/`PYTHONPATH` cause are corrected, the revised verifier is identified, the `libgomp` producer and
wrong-path note are added, the run-checksum flush note is added, and `binding.json` carries the interpreter and
A3 digests. The coordinator remains the publisher.

**Disposition.**

- `R1-D3B-ENV` is satisfied at the receipt level: the overlay is installed, the venv and shim are unchanged,
  and the A3 train/dev receipt, six tokenizers, module origins and `libgomp` are recorded.
- No campaign, same-job smoke, GPU lease or label read was started. The D.3b same-job smoke stays behind the
  arms-frozen record, as the card requires.
- The overlay is reversible: it is a separate `--target` directory placed after the shim on `PYTHONPATH`;
  removing it restores the signed D.3a environment exactly.

**Decided alone.** Used a separate overlay directory rather than modifying the signed venv; preserved the
failed first verification run and re-ran it through the correct interpreter path; added the read-only
`libgomp` probe to close the review's m3/m5 item; recorded the digest-file naming ambiguity explicitly rather
than silently relabelling it.
