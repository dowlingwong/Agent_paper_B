# Local Exp 3 development sandbox repair

for: compute

Task `local/20261206-11` · related `compute/20261206-05` · base
`a951e25c430c5626786829f87417dbf76c32fe60` · queue at pickup `8e9b40e8`,
latest reconcile `a97eed595b37b119c88d20fe85193cce6817e8c8`.
Task branch `local-20261206-11-exp3-sandbox-fix`, delivery tip
`9e1a4d9dc16df702ea84e05f7ee62fe014704b86`.

- The development-only patch supplies the missing fifth argument to the
  read-only root remount in the runtime and master sandbox files. All 11
  `libc.mount` calls pass the static argument check, and the two copies match.
- The revised `SPEC.json` updates the patch, file and frozen-kit digests.
  The published evidence harness and signed files remain as recorded. The
  original mount call can still affect future sandboxed evidence jobs on Ada.
- Fresh independent tier-E **ACCEPTED** at `eee824121bb625812ff962dd1d6c1b03055ee5fd`.
  The delivery tip adds the review only. Seven focused tests passed. The CLI
  checked 729 distinct, unassigned seeds. The patched harness passed the real
  admission check with synthetic train-only inputs and required isolation.
- Ada's `qwen4_35b_a3b-33110101-a1` is a preserved `review` STOP bound to the
  earlier spec. Zero calls, worker runs or audits. The current Compute STOP
  branch `c2b742866b59c2573a5ddf74fbed2e63627d6edc` contains all 15 manifest
  members, and its independent record review is a separate coordinator item.
- **Next.** Coordinator publishes the accepted task branch. Compute checks for
  an existing job, stages the revision in fresh paths, repeats the Ada preflight
  and both endpoint smokes, and records an isolated-worker smoke that completes
  the read-only root remount. The coordinator admits collection on that record.
  Preserve the original STOP and cost as a prior revision. Use a fresh ID, output
  and cgroup for the revised cohort, with worker isolation required.

## Full-suite comparison

Serial `python -m pytest -q -p no:cacheprovider -rfE r1/tests`, fresh `TMPDIR`
per checkout, Python 3.12.8 with LightGBM off the path and the same local harness
source. Both exits were 1 because the baseline failures remain. D8 authority
guard and `git diff --check` passed.

| Checkout | Passed | Failed | Errors | Skipped | Suite log SHA-256 |
|---|---:|---:|---:|---:|---|
| `a951e25c430c5626786829f87417dbf76c32fe60` | 5,113 | 221 | 3 | 165 | `1267bc24b9cac12fab290ac2a1573c1dd27be0ec3eaed3550cd91c29dfa3f0e9` |
| `9e1a4d9dc16df702ea84e05f7ee62fe014704b86` | 5,114 | 221 | 3 | 165 | `51b4a468e428eee33b0713f2ea43412cb97e63e617670a949b42cea65f29e5f2` |

**Zero new failures or errors.** Both runs have the same 224 failure/error IDs
(sorted list SHA-256 `3c322cac87182674f993f4771b314c08731796a6c4a1cdcdde0032d859f527a8`),
three warnings and 71 passing subtests. The added applied-patch regression passes.

## Reproducible staging checks

From the coordinator-published paper checkout with this task tip in its ancestry,
and a fresh harness checkout in `PILOT_HARNESS`, run the staging checks below.
Then use the published protocol for the actual host admission and collection.

```bash
set -euo pipefail
git merge-base --is-ancestor 9e1a4d9dc16df702ea84e05f7ee62fe014704b86 HEAD
spec_dir="$PWD/docs/r1/proposals/qwen4_cifar10_pilot_20261206"
spec_sha=d58379103917a4cef8f60a909c73654230142128bb8f24ae1a0b7745922f0016
patch_sha=a3bbecfe63f1b12055a832c2decad3928caadaf07dacdd1397054193c096f322
test "$(git -C "$PILOT_HARNESS" rev-parse HEAD)" = cbf7a0030d73fbc73e2735a6b0e33f25ddf04a98
test -z "$(git -C "$PILOT_HARNESS" status --porcelain --untracked-files=all)"
printf '%s  %s\n' "$spec_sha" "$spec_dir/SPEC.json" "$patch_sha" "$spec_dir/validation_only.patch" | sha256sum -c -
python -m r1.scripts.qwen4_cifar_pilot --spec-sha256 "$spec_sha" check-seeds
git -C "$PILOT_HARNESS" apply --unidiff-zero --check "$spec_dir/validation_only.patch"
git -C "$PILOT_HARNESS" apply --unidiff-zero "$spec_dir/validation_only.patch"
```

| Binding | SHA-256 |
|---|---|
| Revised spec | `d58379103917a4cef8f60a909c73654230142128bb8f24ae1a0b7745922f0016` |
| Development patch | `a3bbecfe63f1b12055a832c2decad3928caadaf07dacdd1397054193c096f322` |
| Frozen validation kit | `2cd024891349362d2e4f17bed6a389bdc0dcc5908277c159370f8406486a4fd2` |
| Each patched sandbox copy | `1d84116e856e8cd137a417d75c1341c02c63772336a4e6dfa82de822120f4da7` |
| Independent review | `37a0567aaa42df92e8f7841c59afa9b9aa5abfd95b9921b0451de3d8a1f9a045` |

**Decided alone.** Patched the runtime and master copies together to preserve
byte identity in the development checkout. The previous spec is retained at the
task base. Used fresh local checkouts because the assigned worktree contains
prior G.5 edits and its shared Git metadata is read-only. No Ada login, server
submission or protected-data access by Local.

[Protocol](https://github.com/dowlingwong/Agent_paper_B/blob/9e1a4d9dc16df702ea84e05f7ee62fe014704b86/docs/r1/proposals/qwen4_cifar10_pilot_20261206/PROTOCOL.md) · [Independent review](https://github.com/dowlingwong/Agent_paper_B/blob/9e1a4d9dc16df702ea84e05f7ee62fe014704b86/docs/r1/reviews/QWEN4_CIFAR10_SANDBOX_FIX_REVIEW_20261206.md)
