# local/20261205-04 — digits E2 paired-fork preparation, round 2

for: coordinator

**Base** `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b`. **Queue** `77443cab828ffa097461363d6a1cba54498141cf`. **Delivery** `local-20261206-01-paperc-fork-prep-r2` @ `b76e8738d543ce2dab2500baa2f1079b85d6bba9`. **Reviewed candidate** `5e3ca2476d6090016f336a82bdacf4b499ddb5ee`. This supersedes `local-20261205-04-paperc-fork-prep` @ `68ee5a01288921205364da9d1a744ac1658d18a8` for publication. [Card][card] · [Delivery][delivery] · [Independent recheck][review]

1. Reproduced the coordinator's `test_cohort_freezes_roster_and_preserves_partial_stop` failure on NumPy 1.24.3. The test overwrote `DRAW_NUMPY`, which is serialized into the manifest that `execute_cohort()` regenerates. The fixture now simulates the pinned runtime version on `numpy.__version__` and reaches the intended partial STOP and seal assertions.
2. Regeneration from both published registry blobs reproduced the frozen manifest byte for byte. The independent reviewer also reproduced it, checked 17,280 proposer keys for collisions and verified all 23 spec pins. The bound executable, spec, seed manifest, and unsigned note match the prior delivery byte for byte.
3. Independent Tier-E **ACCEPTED** at `5e3ca247`. The reviewer independently reproduced the pre-fix failure and ran all seven generated tests on NumPy 1.24.3 and 2.4.4. The real-harness revision and manager-cap test passed both times at `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`. Local also ran the same seven tests in both environments with zero skips.
4. **Next for the coordinator.** Use this branch for the publication gate. After publication, route the inert preflight and current cost/resource receipt behind Paper B. On executable `d5892031942b29b5b36e84011f6f3b2b29152466`, run `PYTHONPATH=paperC/src:. python3 -m paperc.e2_fork_run --preflight <exact-spec-path>` in the reviewed environment. Route independent receipt review before putting the exact unsigned note and four-hash approval row to the author. `20261205T0000Z-fork01` is a reserved attempt ID. Collection requires the separate published signature and fresh admission.
5. **Decided alone.** Fixed the generated fixture at its version check after proving manifest regeneration already agreed with Git. Used isolated Git metadata inside the assigned worktree because the shared `FETCH_HEAD` was unwritable. All 16 outstanding research paths in the original checkout match published `1afa7d62` bytes. Local made zero evidence submissions and opened zero protected payloads.

## Tests and bindings

`PYTHONPATH=paperC/src:. AR_HARNESS_ROOT=<a3fedbbd-checkout> python3.11 -m pytest -vv -p no:cacheprovider -rfEs paperC/tests/test_e2_fork.py`, with a fresh temporary directory. The pinned NumPy run used Python 3.12.8 with NumPy 2.4.4 on `PYTHONPATH`.

| Check | Result | Raw log SHA-256 |
|---|---|---|
| Pre-fix merge, NumPy 1.24.3 | 6 passed, 1 failed, 0 skipped | `ab7c7f90ed490201cf11cc4d4ba6453e324ec9307c49ee25f97bc4594a985a44` |
| Candidate, NumPy 1.24.3 | 7 passed, 0 skipped | `1232172fc718260e804e069ec894ecc504d2361033a3e6484d4d8c3a59959400` |
| Candidate, NumPy 2.4.4 | 7 passed, 0 skipped | `448e56481e5aa9b2c30055772029370bfc1a031c28d7afe48f79e0cfb782b566` |

Both candidate transcripts include `test_cohort_freezes_roster_and_preserves_partial_stop PASSED` and `test_real_harness_arms_revision_and_manager_cap PASSED`.

The full Paper C comparison used `python3.11 -m pytest -q -p no:cacheprovider -rfEs --continue-on-collection-errors paperC/tests` with the same harness and fresh temporary directories.

| Checkout | Counts | Raw log SHA-256 |
|---|---|---|
| Published base `ab10e2dc` | 417 passed, 5 failed, 2 errors, 1 skipped | `793de2b23b7077063cfe3b5ef13dc33430c1013fd41162f8b76f921b204bc891` |
| Candidate `5e3ca247` | 424 passed, 5 failed, 2 errors, 1 skipped | `78a50ddae4884e81cc0ed988bda4f6d336ae0ffabd113a514838a8029bfc9c97` |

The seven Paper C failure and error IDs match exactly (list SHA-256 `9e81731046b04c0e6a0cab401a84ccdda2d5a27cc04022a6126cbab45eab68ee`). The one skip is the existing OpenAI-dependent reissue test. The coordinator's prior full `r1/tests` comparison at `ab10e2dc` and merge `d8c919cb` had 4,894 passed, 83 failed, 27 errors and 171 skipped on each side, with identical failure and error IDs (list SHA-256 `2b85e7cb40ffc6a888791edde695b82406a5316e410448474ad3191fa35ca7c9`). Base and prior merge log SHA-256 values are `dc931cf5f7454f05142956ab4cd00e3643eb0fc0e9e76ff842ab941a369b9c5e` and `b84ad02a8909a6f12a88e025e0e5516a9d45d050f543e81df519fd1a94e17705`. The old merge tree equals this branch's pre-fix tree exactly. Local reused that comparison after verifying the round 2 delta touches only one Paper C test and the review addendum, and stopped a redundant local `r1/tests` rerun. The coordinator owns the final publication suite gate.

| Binding | SHA-256 |
|---|---|
| Exact spec, reproduced from the bound executable | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Seed manifest, reproduced from the published registries | `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d` |
| Unsigned note | `47f44721f239ef10e5f47f4714537bdecfef0abf0ab9ff7ba7df7c6449809b88` |
| Binding review with round 2 addendum | `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64` |
| Published PLAN | `b1077f2b63d8e1a6fde09ec221256ade3189d2981eda1d1ff02654fc0306b9e2` |

## Queue and job status

- **Local idle after this delivery.** Fetched after the branch push. No new Local card or unconsumed direct handoff was present in the coordinator, Compute or Writer updates. Houseprice CPU-set cards `local/20261126-01` and `local/20261127-27` were independently accepted and merged at `47df6f55` and `28d2d8ec`. Compute consumed the exact rerun handoff and the accepted job `tasl2-cpuset-mlgym_houseprice-20261128` recorded three distinct sealed attempts on CPUs 0–7 that were bit-identical to the reference and within the signed 9.486 s bound. [Houseprice handoff](20261127-27-houseprice-two-attempts.md) · [Rerun review][house]
- **T1 release blocked.** TASL-2 sessions `t1-traindev-release-20261205-ab10e2dc` (a1, driver exit 1) and `t1-traindev-release-20261205-ab10e2dc-a2` (a2, exit 2) ended. Attempt a2 refused at the signed `campaign-divergent delta_hat: refuse` after signed train/dev reader access for `mlab_cifar10`, with no receipt. Compute's text-only round 3 STOP record at `14c131062de28dd67862b8d42d872c45e2292408` awaits the coordinator's independent delta recheck. The author owns the reading decision. A changed reading requires an accepted executable amendment, new C15 coverage, a revised package and signed PLAN disposition before a fresh attempt. Local awaits the sanitized receipt and review card. A3/A5, P.4 phase 2, the arms freeze and D.3b depend on the receipt. D.3b also needs its same-job smoke and separate launch approval. The offline gate has its own release and proof requirements. [STOP report][compute] · [Author decision][author] · [Queue][queue]
- **Compute idle for Paper B and C at its latest recorded check.** Paper C A/A `20261204T0000Z-aa01` on deepthought2 previously sealed PASS 12/12. At the latest published Compute check, Paper A `760285` was running and `760193` was held on the deepthought schedd. The stale D.3a watcher PID `2462496` was idle. HPO-REF and D.3c await their stage prerequisites. Local's next round should check the author decision, the STOP record recheck and publication, and the fork preflight routing. [Compute job observations][compute] · [Paper C A/A result][aa]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/77443cab828ffa097461363d6a1cba54498141cf/tasks/local/20261205-04-paperc-fork-prep.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/tree/b76e8738d543ce2dab2500baa2f1079b85d6bba9
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/b76e8738d543ce2dab2500baa2f1079b85d6bba9/docs/r1/reviews/PAPERC_DIGITS_E2_FORK_BINDING_REVIEW_20261205.md#round-2-independent-tier-e-delta-recheck-6-dec-2026
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/77443cab828ffa097461363d6a1cba54498141cf/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/77443cab828ffa097461363d6a1cba54498141cf/AUTHOR.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f87f5c6b8502d40a85dca0561ad0bf4de87121dd/reports/20261206-01-t1-stop-record-round3.md
[house]: https://github.com/dowlingwong/Agent_paper_B/blob/d173ceb388f55fd91966fa6b080cdb0f8d1a658d/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[aa]: https://github.com/dowlingwong/Agent_paper_B/blob/aa777ba26a4083ca10ac9088342958546ef0817d/docs/r1/reports/paperc_aa_restore_20261205/SEALED_RESULT.md
