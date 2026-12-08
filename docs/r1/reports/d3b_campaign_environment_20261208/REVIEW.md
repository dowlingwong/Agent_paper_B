# Independent review — D.3b campaign environment (2026-12-08)

**Reviewer.** Independent compute subagent `env-reviewer`, fresh context. I did not write
`RECORD.md`, `binding.json`, the captures or `SHA256SUMS.txt`; I worked only in the local
worktree `/Users/wongdowling/Documents/agent_paper_B-workers/compute` and changed only this
`REVIEW.md`. No SSH was used.

**Reviewed at.** 2026-12-08 11:23 UTC.

**Record reviewed.** `docs/r1/reports/d3b_campaign_environment_20261208/` as an uncommitted
working-tree state (the whole directory is untracked on branch
`coord-compute-report-20261208-98`, `HEAD 82807babad079983c6c738640e65d399938e128d`), not a
record commit. Base signed `origin/main` is
`483a6f42594af3d638118c2db1be226c933b2cd0`.

**Question.** Does the record establish `R1-D3B-ENV` at that signed main: the reviewed
eight-package overlay installed after the audit shim, the campaign venv and shim unchanged,
the `r1_d3b_campaign_environment/v1` receipt with the signed versions, six offline
tokenizers, module origins, the A3 train/dev-only receipt and the `libgomp` resolution, with
no test label or evaluation value read?

## Files checked

- `RECORD.md`, `binding.json`, `SHA256SUMS.txt`
- `captures/a3_reproduction_traindev.json`
- `captures/env-receipt.json`
- `captures/install-evidence.json`
- `captures/libgomp-check.json`
- `captures/plan-row.txt`
- `captures/freeze-before.txt`, `captures/freeze-after.txt`, `captures/freeze-verify.txt`
- `captures/shim-tree-before.txt`, `captures/shim-tree-after.txt`,
  `captures/shim-tree-verify.txt`
- `captures/requirements.in`, `captures/requirements.lock`
- `captures/install-SHA256SUMS.txt`, `captures/verify-SHA256SUMS.txt`
- `captures/status-install.txt`, `captures/status-verify.txt`
- `captures/driver-install.log`, `captures/driver-verify.log`
- `captures/install.err`, `captures/install.out`
- `captures/scripts/run_d3b_env_install_20261208b.sh`
- `captures/scripts/run_d3b_env_verify_20261208c.sh`
- `captures/verify_env.py`
- Signed `docs/r1/PLAN.md` lines 1923 and 1928 at `483a6f42`
- Prior provenance artifact
  `.task-20261208-01-env-lock/captures/a3_reproduction_traindev.json`
  (not part of this record; used only to identify where the A3 receipt came from)

## Exact commands run (principal checks)

```bash
WT=/Users/wongdowling/Documents/agent_paper_B-workers/compute
REC=$WT/docs/r1/reports/d3b_campaign_environment_20261208

cd "$REC" && sha256sum -c SHA256SUMS.txt
cd "$REC" && shasum -a 256 -c SHA256SUMS.txt

cd "$REC/captures" && sha256sum freeze-*.txt shim-tree-*.txt \
  a3_reproduction_traindev.json env-receipt.json install-evidence.json \
  libgomp-check.json requirements.in requirements.lock

# full hashlib cross-check + JSON structural checks
cd "$REC" && python3 - <<'PY'
import hashlib, json, pathlib
...
PY

# scripts: syntax and verifier compile (in-memory, no bytecode written)
cd "$REC/captures"
bash -n scripts/run_d3b_env_install_20261208b.sh
bash -n scripts/run_d3b_env_verify_20261208c.sh
python3 -c "compile(open('verify_env.py').read(), 'verify_env.py', 'exec')"

# signed PLAN-row comparison
git -C "$WT" show 483a6f42:docs/r1/PLAN.md | grep -n 'R1-D3B-ENV'
# then compared captured lines 1923/1928 byte-for-byte with the signed PLAN lines

# record / git state
git -C "$WT" rev-parse HEAD
git -C "$WT" branch --show-current
git -C "$WT" status --porcelain -- docs/r1/reports/d3b_campaign_environment_20261208

# A3 provenance comparison
sha256sum "$WT/.task-20261208-01-env-lock/captures/a3_reproduction_traindev.json" \
         "$REC/captures/a3_reproduction_traindev.json"
cmp -s "$WT/.task-20261208-01-env-lock/captures/a3_reproduction_traindev.json" \
       "$REC/captures/a3_reproduction_traindev.json" && echo IDENTICAL

# -I semantics check used for F2 (generic local Python, not the remote interpreter)
PYTHONPATH=/tmp/fake_pythonpath_probe python3 -c 'import sys; print("/tmp/fake_pythonpath_probe" in sys.path)'
PYTHONPATH=/tmp/fake_pythonpath_probe python3 -I -c 'import sys; print("/tmp/fake_pythonpath_probe" in sys.path)'

# manifest-vs-capture comparison for the two preserved run SHA256SUMS
cd "$REC/captures" && python3 - <<'PY'
# mapped each install-SHA256SUMS.txt / verify-SHA256SUMS.txt entry to the captured
# counterpart and recomputed sha256
PY
```

I did **not** run `find_library`, `ldd`, or read the remote overlay/interpreter: those are
Linux/Ada operations outside the local worktree and SSH is out of scope. Their captured
values are checked below as data.

## Results

**R1 — Outer checksums.** `sha256sum -c SHA256SUMS.txt` returned 0: all **26/26** entries
OK. `shasum -a 256 -c SHA256SUMS.txt` also returned 0. A hashlib cross-check recomputed all
26 entries with 0 mismatches. Enumerating `captures/` plus `RECORD.md` and `binding.json`
gives exactly the 26 listed paths: no unlisted and no missing files (apart from this new
`REVIEW.md`, which is not part of the record bundle).

**R2 — Bindings.** Every value in `RECORD.md`/`binding.json` matches its capture:

| Item | Value | Check |
|---|---|---|
| `origin/main` | `483a6f42594af3d638118c2db1be226c933b2cd0` | verified as `origin/main`; plan rows match |
| overlay path | `/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208` | RECORD = binding = `env-receipt.overlay.path` = `install-evidence.overlay_path` |
| overlay tree | `daece9a84e2eda0d96596e69bb9005c6824ba446861a8f9b45d7a94c69eb1528` | RECORD = binding = `env-receipt.overlay.tree_sha256` |
| venv freeze | `4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6` | all three freeze files and `install-evidence` before/after |
| audit shim tree | `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804` | all three shim-tree files (content) + binding + `install-evidence` |
| interpreter | `89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a` | RECORD + `env-receipt.executable_sha256`; no local recomputation (remote) |
| lock | `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06` | file sha + RECORD + binding + `install-evidence` |
| `requirements.in` | `6a6a69e5e74676f005acdec4d714c53e80cff18dee698fc00ab71d8c4184c805` | file sha + RECORD + binding + `install-evidence` |
| A3 receipt | `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc` | file sha + RECORD + binding + `install-evidence` + `env-receipt.a3.reproduction_receipt_sha256` |
| A3 `record_sha256` | `2db8e9076d08f9c431e58901fa65714cd4b5775c3309a4bb494898b50b20c8ec` | field present and matches the stated value |

The lock contains exactly the eight pinned distributions (`filelock`, `huggingface-hub`,
`lightgbm`, `narwhals`, `safetensors`, `tokenizers`, `tqdm`, `transformers`) with hashes;
`install.err` records `Resolved 8 packages` / `Installed 8 packages` and lists exactly those
eight.

**R3 — `env-receipt.json`.** Schema `r1_d3b_campaign_environment/v1`; Python `3.11.12`;
exactly **8** overlay distributions with the signed versions: `transformers 5.19.0`,
`tokenizers 0.23.3`, `huggingface_hub 2.2.0`, `safetensors 0.8.0`, `lightgbm 4.7.0`,
`narwhals 2.29.0`, `filelock 4.2.4`, `tqdm 4.67.3`; exactly **6** tokenizers (`laya-typed-
decisions`, `qwen3.5-0.8b-base`, `qwen3.5-4b-base`, `startlux-0.8b-instant`,
`startlux-2b-instant`, `startlux-4b-instant`). Module origins: all eight overlay packages
point under `pydeps_d3b_overlay_20261208/`; `numpy`, `pandas`, `scipy`, `sklearn` point under
`pydeps_audit_ada/`. `PYTHONPATH` is `shim:overlay` and `sys.path` puts the shim (index 1)
before the overlay (index 2) before the venv `site-packages` (index 6). `sklearn` has
`distribution_version: null` (the distribution name is `scikit-learn`), but its module
`version` is `1.8.0`; this is a data-quality quirk, not a binding mismatch.

**R4 — `a3_reproduction_traindev.json`.** `restriction.included = ["train","dev"]`,
`excluded = ["test"]`; `n_targets = 3355` = train 2249 + dev 1106; `exact_rows 1839` +
`n_nonzero_rows 1516 = 3355`; `max_abs_diff = 1.1102230246251565e-16`;
`n_over_1e_12 = 0`; split sha `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`.
Digests: booster `0f54e1ae…`, calibration `dcc60720…`, predictions `ba72b524…`; these match
the plan row and the booster/calibration values in `env-receipt`. The file sha is
`7a97751e…`; its internal `record_sha256` is `2db8e907…`. The 10-element `distinct_diffs`
stops at `1.3877787807814457e-17` while `max_abs_diff` is `1.11e-16`, but the prior generator
truncates the sorted distinct set with `[:10]`, so this is by construction, not an
inconsistency.

**R5 — `libgomp-check.json`.** `ctypes_find_library_gomp = libgomp.so.1`,
`ldd_returncode = 0`, `ldd_gomp_lines` contains
`libgomp.so.1 => /lib/x86_64-linux-gnu/libgomp.so.1`, `lib_lightgbm_sha256 =
573d57e8a2c6290c2271b99b87afa7a802e796eafc9e8d66aefa0913cbc1616a`, interpreter
`/data1/zli538/paperb_d3a_20261129/venv/bin/python`, Python `3.11.12`. The values match the
record. They cannot be recomputed on this macOS worktree; see F4 and R7 limitations.

**R6 — Shim digest-file claim.** The record's explanation is correct. Each
`shim-tree-*.txt` file contains the single line
`b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804  -`; the SHA-256 of
that file is `32a4f1bcb5bfecc09583dbed5633e8461f813c98aeb55c6d1d86c1f614ef653c`. Thus
`install-evidence.shim_tree_before_sha256` / `shim_tree_after_sha256` = `32a4f1bc…` are
digests of the digest files, while `audit_shim_tree_sha256` = `b69a44d0…` is the tree digest.

**R7 — Label/test and campaign access.** The A3 receipt is train/dev-only and its prior
generator (`a3_reproduce_traindev.py`) loads label-free gate-source tables and the committed
predictions, filters to train/dev, and never reads test labels or evaluation values. The
captured `verify_env.py` only imports metadata/tokenizers and predicts a 2×30 zero matrix;
it does not read a dataset, labels, test proposals or evaluation values. The scripts contain
no GPU/campaign launch. The test split count (`3303`) in the A3 receipt is split metadata,
not test labels. No evidence of label or evaluation access was found. The record's claim
that the overlay is CPU-only is consistent with `driver-verify.log` (`PyTorch was not
found`).

**R8 — Syntax / plan authority.** `bash -n` passes on both captured scripts.
`verify_env.py` compiles (in-memory; see hygiene note below). `captures/plan-row.txt` lines
1923 and 1928 are byte-identical to `docs/r1/PLAN.md` lines 1923 and 1928 at signed
`483a6f42`. The signed plan row authorizes exactly the eight versions, the lock/requirements
digests, the unchanged venv/shim/interpreter, the A3 receipt `7a97751e`, the six tokenizers
and the `r1_d3b_campaign_environment/v1` receipt.

## Findings

**F1 (minor, precision/provenance; open). — The Result sentence attributes the A3
reproduction to the captured verification run, but that run did not recompute the
3,355 rows.**
`captures/verify_env.py` (lines 107–123) loads the booster and predicts a synthetic 2×30
zero matrix; it never loads the train/dev table rows and never computes `max_abs_diff` or
`n_over_1e_12`. The 3,355-row figures appear only in
`captures/a3_reproduction_traindev.json`, which is byte-identical (sha `7a97751e…`) to the
prior `.task-20261208-01-env-lock/captures/a3_reproduction_traindev.json`; its `sys_path`
points at `/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b/overlay` and
`code-64e45a3e`, not at the installed `pydeps_d3b_overlay_20261208` or `code-12789891`. The
install/verify scripts only stage and hash the receipt. The receipt is valid, train/dev-only
and correctly bound; the record should say “the bound prior A3 train/dev receipt records
…” and disclose that it predates the install, rather than “The verification reproduced the
committed A3 predictions …” (RECORD lines 9–10). No new run is required to fix the wording.

**F2 (minor, factual error; open). — The stated cause of the first `ModuleNotFoundError:
numpy` is wrong.**
RECORD lines 36–38 say the first verification ran “with the bare venv interpreter, before the
overlay/shim was on `PYTHONPATH`.” The install script actually exports
`PYTHONPATH="$SHIM:$OVERLAY"` at line 82 before invoking `"$PY" -IB "$RUN/verify_env.py"` at
line 87. The failure is caused by `-I` (isolated mode, implied by `-IB`), which ignores
`PYTHONPATH`; the corrected run uses `"$PY" -B -` (no `-I`). A local demonstration confirms
the semantics: with a probe `PYTHONPATH`, plain `python3` includes it, `python3 -I` excludes
it. The install itself succeeded; only the diagnosis is wrong.

**F3 (minor, documentation/reproducibility; open). — “Re-ran the same read-only
verification” is not exact.**
`captures/install-SHA256SUMS.txt` records `./verify_env.py` as
`b991ba9b4c7e…`, while the captured/verify-run script is `f0009642226a…` (the same value in
`verify-SHA256SUMS.txt`). The invocation also changed (`-IB <file>` to `-B -` from stdin).
The failed run's verifier bytes are not preserved, so the first attempt cannot be fully
re-audited from the record. The successful verifier is captured and valid; correct the
“same” wording and, if the failed attempt matters, preserve its verifier or state that it
was an earlier revision.

**F4 (minor, evidence hygiene; open). — The `libgomp` follow-up has no captured producer,
and the install script's own `ldd` path is wrong.**
The install script line 93 runs `ldd "$OVERLAY/lightgbm/lib_lightgbm.so"` (missing `/lib/`),
which is why `install-SHA256SUMS.txt`'s `libgomp.txt` is the empty/newline digest
`01ba4719…`. `libgomp-check.json` uses the correct
`$OVERLAY/lightgbm/lib/lib_lightgbm.so` and its values are internally consistent, but no
script or command log that generated this JSON is captured. The record calls it a read-only
follow-up and its values match the record; the provenance gap should be disclosed and, if
possible, the follow-up command captured.

**F5 (minor, manifest hygiene; open). — The preserved run SHA256SUMS do not reproduce the
captured driver/status files.**
Mapping the preserved manifests to the captured files gives: install `driver.log`
`8ed2e53f…` vs captured `fad3fb1e…`; install `status` `b0ff2ab2…` vs captured `2ffc3830…`;
verify `driver.log` `50d5bd24…` vs captured `b4872061…`; verify `status` `3583f43c…` vs
captured `e6d546f3…`. The likely cause is ordering/async `tee`: the install script computes
`SHA256SUMS` at line 97 before writing the final `status` at line 98 and while the
`tee`-backed driver log may still be flushing; the verify script hashes at line 108 before
the final `status` at line 110. The outer `SHA256SUMS.txt` binds the captured files and
passes, so this is not a data-integrity failure of the bundle, but the preserved run
manifests should not be presented as validating the final driver/status bytes without this
caveat.

**F6 (minor, completeness; open). — `binding.json` omits the interpreter digest and the A3
booster/calibration digests.**
`binding.json` has overlay path/tree, freeze, shim, lock, `requirements.in`, A3 receipt and
main, but not `interpreter_sha256` (present in RECORD's table and in
`env-receipt.executable_sha256`) or the A3 booster/calibration (present in the A3 receipt and
plan row). There is no contradiction; the machine-readable binding is simply less complete
than RECORD. Add the interpreter (and, if the binding is meant to be self-contained, the A3
artifacts) to `binding.json`.

**F7 (limitation, not a defect). — Remote values were checked as captured data, not
recomputed.**
With no SSH, I could not independently recompute the overlay tree `daece9a8…`, the
interpreter file sha `89b2f516…`, the `lib_lightgbm.so` sha `573d57e8…`, the
`find_library("gomp")` / `ldd` result, or inspect the installed overlay's contents. These
are consistent within the record and with the signed plan, but their truth rests on the
captured Ada output. This is the same class of limit as the parallel A5 review's remote-root
limitation.

## Worktree state and hygiene

- The record is **uncommitted/untracked** in this worktree: `git status --porcelain` shows
  `?? docs/r1/reports/d3b_campaign_environment_20261208/`; `HEAD` is
  `82807babad079983c6c738640e65d399938e128d` on `coord-compute-report-20261208-98`.
  The reviewed state is therefore the working tree, not a record commit.
- I did not modify `RECORD.md`, `binding.json`, `captures/`, or `SHA256SUMS.txt`. A
  `python3 -m py_compile` invocation created a transient `captures/__pycache__/` bytecode
  file; I removed it immediately, and the final inventory is exactly the 26 files listed in
  `SHA256SUMS.txt` with no extra files. The recorded compile check was then repeated
  in-memory.
- `SHA256SUMS.txt` still passes after this review; `REVIEW.md` is intentionally not listed
  in it (the bundle's own checksum list does not cover the review).

## Conclusion

The signed environment bindings are consistent and the required receipt values are correct:
all 26 checksums pass; the overlay path/tree, freeze `4dea727f…`, shim `b69a44d0…`,
interpreter `89b2f516…`, lock `d0c16787…`, `requirements.in` `6a6a69e5…` and A3 receipt
`7a97751e…` all match their captures; `env-receipt.json` has the right schema, Python, eight
signed distributions, six tokenizers and correct module origins; the A3 receipt is
train/dev-only with 3,355 targets, `1.11e-16` max diff and 0 rows over `1e-12`; the
`libgomp` values and the `32a4f1bc`/`b69a44` digest-file explanation are correct; and the
captured scripts pass `bash -n` / compile. No test label, evaluation value, GPU lease or
campaign start was found. The open findings are documentation, provenance attribution,
manifest-hygiene and binding-completeness issues; none changes a signed binding or the
installed-environment result. F1 should be corrected in the text before publication, and
F2–F6 are small follow-ups.

FINAL VERDICT: ACCEPTED WITH MINORS — reviewed as uncommitted working-tree record at
`HEAD 82807babad079983c6c738640e65d399938e128d`, base signed `origin/main
483a6f42594af3d638118c2db1be226c933b2cd0` (no record commit exists yet).
