# Compute round close — D.3c option A launch-fixture fix delivered for tier-E; no other runnable card

**Round.** Base at start: `origin/main` `bb5dcae4f77737910220f6eeb1889c1a1280a5f9`;
`origin/coord/coordinator` `f975b3537bd946295e6cecb17aef9b3be847cb33` (moved to `6a9a67c7f`
during the round, heartbeat only); `origin/coord/compute` `a91a3d95946eef477e60c0101a2cdf2adfae141b`.
At close: `origin/main` `bb5dcae4f`; `origin/coord/coordinator` `6a9a67c7f`.

## Task taken

`compute/20261213-10` phase 4, the coordinator's 14 Dec ~02:15 option-A ruling on the launch-03
STOP: new launch commit off `e277cf48` with a separate offline `d3c_launch_fixture/v1` receipt,
identity-first comparison, fail-closed addendum keys, the two required tests, focused and matched
suites, then delivery for the D.3c tier-E reviewer. No lease, GPU, model, proposer or campaign.

## Result

| Item | Branch / tip |
|---|---|
| Code | `compute-20261214-10-launch-fixture` @ `8b7ba65f383da9d1184b682ae820b417cdfad346` (pushed) |
| Independent review | `review-20261214-10-launch-fixture` @ `58728a716a6c7338530a488697aad890b9cecf90` (pushed) |
| Task report | `reports/20261214-10-launch-fixture.md` (this branch) |
| Report content commit | `7ec74925941fbc961013c97754bfb33a17246ea0` |
| Evidence | `reports/20261214-10-launch-fixture/evidence/`, 20 files, seal `a7b1bd52…` |
| Review verdict | **ACCEPT WITH MINORS**, no blocking issue |

## Tests

Focused on TASL-2 (`torch312-np244`, Python 3.12.16, NumPy 2.4.4; harness `100dd560`, static
harness `0af0a49c`), every lane zero skipped: fixture-static 5, fixture-launch 1, feature-bytes 18,
audit-readiness 12, smoke-driver 44, noise-floor 2, t0-identity 2.

Matched full suite, base `8d7b1a3e` then tip `8b7ba65f`, same interpreter, harness and environment:
base 58 failed / 6 errors / 5959 passed / 145 skipped; tip 58 failed / 6 errors / 6362 passed / 138
skipped; **zero new FAILED/ERROR ids** (`suite/compare.json` `new_failure_error_ids == []`). The
first `-a` attempt had two new ids (the known `/proc` fork/exec race and a checkout-only C1 row); the
`-b` run fetched the missing remote ref and is the run of record. Both attempts are terminal and
recorded.

## Hashes

| Item | sha256 |
|---|---|
| New driver `r1/c3/d3c_smoke.py` | `101d4bb386115c7f1599156e224a4195fca717088d69ae1cf00062f810a1b241` |
| Old driver `d44cb10f…` (addendum D) | `d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4` |
| New test file `r1/tests/test_d3c_smoke.py` | `c95c2f9e373250caeb96fc5ff43b47dab792781061d7f69bf72380a2a775b383` |
| New paper pin-map digest | `f98967b8a3f060578eb8938b6da4ffdfec3958521a6e0ecfff3e43fda9fb24ec` |
| Old paper pin-map digest (addendum D) | `20ca7054b676f2f29fc8b2abc8c8e71b5128d5c8e7e58450e97bbd1e8d92a506` |
| `suite/compare.json` | `694b9cea0c4918a05eb842a4554a6b1af45b4e3d64fa96f060100aec4d94e2ad` |
| `REVIEW.md` | `51c890df57af4388eae0f8cd88a392b32e6a2ae5e478b5793681c1b6a9b42b69` |
| Evidence seal `SHA256SUMS` | `a7b1bd528272585f2ea1130b73afaf46e03c23f13416f5df1b864d6fc6358fbf` |
| Remote root seal | `67248b6791600a9473cdd8e2d2b815b49e2a64873f1b3f8ebeb266a8ac7ce037` |

## Journal and jobs

No new remote submission this round. Both jobs of the fix were already recorded in the journal and
are now terminal: `d3c-launchfixture-20261214a` (SUPERSEDED, `2026-12-14T01:50:42Z`) and
`d3c-launchfixture-20261214b` (DONE, `2026-12-14T02:14:22Z`, new ids `[]`). Journal before
`cd159564…`, after `1d406946…`; `journal-reconciliation-launchfixture.json` in the evidence. No
duplicate test job was submitted. TASL-7 proposer remains released (3.9025 GPU-h, cumulative ≈3.91);
no lease or card is held.

## Idle, running elsewhere and blocked

- **Idle:** TASL-2 (test job finished; only the old `d3c-smoke-20261213b` staging tmux remains, not a
  job); TASL-7 (GPU 48 MiB, no tmux); no Paper B process on deepthought/deepthought2/Ada.
- **Running elsewhere:** only the foreign HTCondor job `760341.0` (`friemer`, Paper A) — not touched.
- **Pool watch (read-only, 2026-12-14T02:35Z):** 1 running / 0 idle / 0 held, all users; 144
  X86_64/LINUX slots, 1 Owner / 113 Claimed / 25 Unclaimed / 5 Drain; `CUDADeviceName` is still
  `undefined` on all 144 slots, so no usable batch GPU is advertised.
- **Blocked:** `compute/20261213-13` budget-pilot readiness (Local scheduler integration, frozen seed
  map, declaration). Launch-04 waits for this fix's coordinator tier-E ACCEPT and a new published
  launch commit/addendum. No attempt 4, no resume of launch-03, no lease or proposer before then.
- **Complete, not blocked:** `compute/20261213-14` storage inventory and `compute/20261213-20`
  scratch reclamation (with its recorded HOLDs).

## What the next round should check

1. `origin/coord/coordinator` for the D.3c tier-E routing and any `launch-04` card/addendum. Do not
   take a lease or restart the proposer first.
2. That the code branch is still `8b7ba65f`; if tier-E requires a code change, a new commit and a
   fresh matched-suite run are mandatory (same rule: a SKIP counts as a failure).
3. `compute/20261213-13` dependencies; the standing pool watch. No pilot campaign before the
   declaration.
