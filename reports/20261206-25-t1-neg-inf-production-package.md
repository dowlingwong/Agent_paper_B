# local/20261206-08 — T1 neg_inf production package

for: coordinator

- **Base** `03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4`
- **Queue** `96317b9dc28cbe15606cfaecbf28b3eb6d8de71c`
- **Branch** `local-20261206-08-t1-neg-inf-production-package` @ `57f763ebcca681d9d0606d64a8daf3d42d5eab7f`
- **Tier E** **ACCEPTED** @ `54fb1058c563963a5f2added62748d872cddad37`

- The exact TASL-2 package is ready for coordinator verification and publication. It runs the direct assembly and release commands for the seven main nodes plus Titanic under the existing train/dev cells and signed `neg_inf` amendment. It requires the complete published SHA from the Compute card.
- Local and the independent reviewer each passed the inert metadata preflight with eight canonical node-spec checks. The reviewer confirmed refusal for a dirty checkout and malformed launch pin. Generated probes confirmed reader metadata, private counts and refusal when the receipt claims an evaluation row.
- The driver reserves a fresh attempt and work directory and captures before/after reader metadata for the main and Titanic runs. The production record must preserve private logs and commit each sanitized manifest-listed capture, including ignored logs.
- The signed package, notes, specs and PLAN diff is empty. The two Qwen4/Kev development modules in the C15 comparison are pinned separately to reviewed main `03f9b247`. The Local task performed desk verification only. The historical missing C15 synthetic log remains the Compute card's follow-up.
- The coordinator checks the exact package, publishes and cards Compute. Compute checks for the recorded attempt and existing job/session, validates the host and the already reviewed seal inputs, then runs the new attempt once. Successful release still needs a private receipt and independent sanitized receipt review before downstream use.

## Full r1/tests comparison

`python -m pytest -q -p no:cacheprovider -rfE r1/tests` ran sequentially
with the same interpreter and harness, LightGBM off the path and a fresh
temporary directory per checkout.

Both runs used Python 3.12.8 in the local `hupdate` environment and
the harness at `897d83c8efa364ec2fdd37288241cc42e01d7274`.

| Checkout | Passed | Failed | Errors | Skipped | Log SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Base `03f9b247` | 5,098 | 227 | 3 | 165 | `33b13d636188bffff5ce8f610bfe102055c9985e5e27b6afb7a34aaf8dbc27a8` |
| Tip `57f763eb` | 5,098 | 227 | 3 | 165 | `0f13247ea00de1ff7da002f91603aca6f35677b1ab6b358260b075c8274de03f` |

**Zero new and zero removed failure/error IDs.** All 230 IDs match.
Both runs passed 71 subtests and reported three warnings.

## Bindings

| Item | SHA-256 |
| --- | --- |
| TASL-2 driver `run.sh` | `733c7e088e63e07bd0c69a3b9ceb705971df71d117baaac839fa6e622d2dc5c8` |
| Metadata and receipt helper `check.py` | `671448ede187cb9980c1105273f6133f804d3a552658353f24cfd5aec212cfc4` |
| Production input manifest | `f3c3777153552cc369e7f40db4f4a4582dcf7de54094bb075df9ffcfaa89c5e1` |
| Handoff README | `bab91ce0a20086241a6a7db022d36997c1d550aa0d1960e1cf1231104ac8e4ed` |
| Independent review | `19785135ebaff9256f3a972b91f58869bf90b60780690b5ba72256e27ed95bb9` |
| Verification manifest | `d6b83f26125baa2f9ed9b70ac07dd97ea66d99152d06c3abaf8d5d4801d962d2` |
| C15 candidate-code manifest | `9566935e9292775039216b9c9a22e98be446ee42402123342d3096f173bd5a34` |
| C15 author decision | `70bc8238be3bad3075cf48ab7f35dd80c6d0726c40b24778899b54091f865da4` |
| Signed readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Signed reader decision | `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e` |
| Signed train/dev decision | `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18` |

**Next** `t1-traindev-release-20261206-neg-inf-a1` on TASL-2. Invoke
`bash docs/r1/proposals/t1_traindev_neg_inf_production_20261206/run.sh --run "$PUBLISHED"`
from the fresh checkout, using the exact published SHA from the new Compute card.
[Reviewed setup and command](https://github.com/dowlingwong/Agent_paper_B/blob/57f763ebcca681d9d0606d64a8daf3d42d5eab7f/docs/r1/proposals/t1_traindev_neg_inf_production_20261206/README.md#tasl-2-handoff)
· [Tier-E review](https://github.com/dowlingwong/Agent_paper_B/blob/57f763ebcca681d9d0606d64a8daf3d42d5eab7f/docs/r1/reviews/T1_TRAINDEV_NEG_INF_PRODUCTION_REVIEW_20261206.md)

**Decided alone** Use isolated Git metadata inside the assigned worktree
because its shared Git metadata is read-only. Reuse the two signed harness
Git objects for the local preflight and preserve the original dirty tree.
The new package supersedes the 5 December driver for the next run. Those
attempts remain preserved under their original IDs.
