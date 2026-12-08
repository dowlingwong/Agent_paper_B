# Claude review: torch-free A5 production regression test

Task `local/20261208-04`, follow-up to M1 of `P4_A5_PREDICT_FIX_CLAUDE_REVIEW_20261208.md` (commit `a8278679`). Branch
`local-20261208-04-a5-torch-free-regression`, head `1a52f36bac1c01d71b7d2b2558059fa4123e7dd9` ("Exercise the A5
production regression without PyTorch"). The base is main `ac0a936d`.

Compute has already run the original test in the Ada torch venv at `eba246c2`, with 24 passed and 0 skipped
(`docs/r1/reports/d3b_a5_b_prelaunch_20261208/`, as the coordinator reports; I did not re-read that record here).
This branch addresses the remaining half of M1: the guard should also run in the torch-free Mac suite.

Method:
- A fresh clone, committed bytes only.
- Python `/Users/wongdowling/anaconda3/bin/python3.11`. `find_spec("torch")` is `None`, and no stub of mine was
  on the path for this review.
- `AR_HARNESS_ROOT` was a scratch harness at `9bb4168`.

## Checks

**1. No production code changes.**
- `git diff ac0a936d 1a52f36b` and `git diff eba246c2 1a52f36b -- r1/` each touch only
  `r1/tests/test_trackp_p4_predict_only.py` (+54/−3).
- `p4_predict_only.py` at `1a52f36b` is byte-identical to `eba246c2`. The code commit to be signed,
  `eba246c2`, is unaffected.

**2. The test now runs without torch.** The test file at `1a52f36b`, with no torch, gives **23 passed, 1 skipped**.
- All four `test_production_cli_writes_predictions_and_completion` parametrisations run and pass:
  - `A5`
  - `A5-qwen3.5-0.8b-base`
  - `A5@lono:digits_mlp`
  - `A5@loso:MLGym`
- The one skip is the pre-existing `test_qwen_uses_one_forward_for_primary_and_native_logits` (L472,
  `importorskip("torch")`). It is out of scope.
- Before this branch, the same file gave 19 passed and 5 skipped.

**3. Fails on the old code, passes on the fix, with no torch.**
- With `p4_predict_only.py` swapped in from `12789891`, the run gives 5 failed, 18 passed, 1 skipped:
  - All four production-CLI parametrisations fail with `AssertionError: STOP: 'sha256'`, which is the `-a` defect.
  - The fifth failure is the expected binding-test failure, because the old `RUN_ID` is `-a`.
- With `p4_predict_only.py` from `eba246c2` written in explicitly, the run gives 23 passed, 1 skipped.
- I restored the working tree afterwards.

**4. The stub cannot mask real behaviour.**
- **When the stub is used.** The fixture yields real torch whenever `find_spec("torch")` finds it, so on Ada the
  test is unchanged. Otherwise it installs a `torch` module with only these names:
  - `float32`, `arange`, `zeros`, `ones` and `no_grad`;
  - an `ndarray` subclass with `float()`, `cpu()` and `numpy()`;
  - empty `torch.nn` and `torch.nn.functional` modules.
- **What the production path needs from torch.** With this fake model, the production path uses torch only for:
  - `torch.no_grad` and the tensor `.float().cpu().numpy()`, `@` and `.T` in `qwen_logits`;
  - `.float().cpu().numpy()` in `sft.predict_logits`;
  - the module-level `import torch` / `import torch.nn.functional` in `sft`, `losses` and `trainer`. These only
    bind names.
- **The ops are equivalent.** For these float32 ops on the fake model's outputs, numpy and torch give the same
  values. The model and its outputs are synthetic in both modes.
- **Unknown APIs fail loudly.** Any other torch API the production code might reach would raise
  `AttributeError`, which the CLI turns into a STOP and so into a test failure. A stub gap therefore causes a
  failure, never a silent pass.
- **No production logic is stubbed.** Scoring order, batching, calibration, roster checks, receipt assembly and
  file writes all run as real code, as before.

**5. No leakage into other tests.**
- The stub lives in `sys.modules` only inside `monkeypatch.context()`.
- The fixture pops `r1.c3.train.{losses,trainer,sft}` and `r1.scripts.trackp` and deletes the matching package
  attributes, but only where this test imported them. Later imports therefore see the real environment.
- **Within this file.** The later torch-gated test at L472 still skips correctly.
- **Across files.** I ran this file followed by four torch-gated files (`test_d3_learned`, `test_kev_distill_pilot`,
  `test_trackp_e0_v2`, `test_trackp_losses_metrics`) in one session. It gave 33 passed, 5 skipped. That equals
  the separate runs (23 passed, 1 skipped plus 10 passed, 4 skipped), so no torch-gated test turned into an error
  or a false pass.

## Findings

No BLOCKING, MAJOR or MINOR findings. This closes M1 of the earlier review.

- **NIT N1.** The fixture's cleanup list (`losses`, `trainer`, `sft`, `trackp`) is hand-maintained. If a future
  change adds another module-level `import torch` on this path, it would keep a stubbed reference. That module
  would then behave differently later in the session, but only on machines without torch, where real torch tests
  skip anyway. A short comment naming this coupling would help.

FINAL VERDICT: ACCEPTED @ 1a52f36bac1c01d71b7d2b2558059fa4123e7dd9
