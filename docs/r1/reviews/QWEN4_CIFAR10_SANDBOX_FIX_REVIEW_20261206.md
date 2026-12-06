# Independent tier-E review of the Exp 3 sandbox revision

**ACCEPTED** at `eee824121bb625812ff962dd1d6c1b03055ee5fd` for
`local/20261206-11`, based on `a951e25c430c5626786829f87417dbf76c32fe60`.
Fresh Codex reviewer `/root/review_exp3`. Scope is the development-only engineering repair.

- Independently extracted the pinned harness tree at `cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98`
  and checked and applied the committed development patch. The three prior validation-only
  hunks and file digests are unchanged. The added changes supply the fifth argument of
  the read-only root remount in the node's runtime copy and the harness master copy, with
  byte-identical result. The frozen parent and worker import the node-local copy.
- Static analysis counted 11 mount calls. The original source has one four-argument call,
  which fails the new test predicate. All 11 calls in the revision have five positional
  arguments. The mount flags and the other isolation code are untouched.
- Verified all five patched-file hashes, the baseline `train.py` hash and the frozen-kit
  digest using the pinned harness's node specification and hasher. The revised node still
  requires worker isolation and performs validation scoring. Diffing the spec as parsed
  JSON found changes only in `patch_sha256`, the two added `patched_files` entries, and
  `validation_kit_frozen_sha256`. The 8 starts, 80 audit seeds, controller, caps, data,
  proposer settings and retry policy are unchanged.
- Verified the original attempt record in `b2a7c1fa`. Its `review` STOP, prior spec digest
  and zero calls, setup runs and audit runs match the revised protocol. It stays in the
  launch ledger with its costs. The repaired cohort uses new directories and requires
  fresh preflight, endpoint smokes, a worker sandbox smoke reaching the remount, and
  coordinator admission. The signed evidence pin is outside this revision.
- `git diff --check` passed. The focused `r1/tests/test_qwen4_cifar_pilot.py` suite passed
  **7/7**, including the applied-patch regression. Local Mac review used static checks and
  applied the patch in a scratch directory. Compute owns the Ada smoke, and Local owns
  the serial full-suite comparison before handoff.

| Binding | SHA-256 |
| --- | --- |
| Revised spec | `d58379103917a4cef8f60a909c73654230142128bb8f24ae1a0b7745922f0016` |
| Development patch | `a3bbecfe63f1b12055a832c2decad3928caadaf07dacdd1397054193c096f322` |
| Frozen validation kit | `2cd024891349362d2e4f17bed6a389bdc0dcc5908277c159370f8406486a4fd2` |
| Each revised sandbox copy | `1d84116e856e8cd137a417d75c1341c02c63772336a4e6dfa82de822120f4da7` |
