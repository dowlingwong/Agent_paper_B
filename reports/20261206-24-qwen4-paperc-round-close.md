# Local round close — three pilot preparations and Paper C memo

**Published round base** `90af5ebaeeb07eec4d78360620827d8963a42b8e`.
**Queue** `5f7142c92e87bfbe58be1a5ce9763bae89df9d1f`.
All four task branches were pushed. The app worktree's existing edits
were preserved by using isolated Git metadata after the assigned
worktree denied the shared `FETCH_HEAD` write. No Local compute job
was submitted. Publication is with the coordinator.

| Local card | Published task base | Branch tip | Review and verification |
| --- | --- | --- | --- |
| `local/20261206-04` Exp 1 | `1171f19f69f00b35d453e65c98d894f81dd9f47e` | `local-20261206-04-qwen4-exp1-protocol` at `4e6d64505b6a62c489fe55ffc8c050437826f4ed` | Tier E **ACCEPTED** at `5220e2bc`. Full `r1/tests` comparison below. [Staging report](20261206-20-qwen4-exp1-inputs.md) |
| `local/20261206-05` Exp 2 | `4921c787093b15c7d71f7942d995aeb95ee0f083`, with accepted Exp 1 interface | `local-20261206-05-kev-student` at `e06d181df5961359e4a6d721517cb40f77433932` | Tier E **ACCEPTED** at `83c52601`, 11 focused tests. Coordinator's full-suite integration comparison is running. [Staging report](20261206-21-kev-distill-staging.md) |
| `local/20261206-06` Exp 3 | `4921c787093b15c7d71f7942d995aeb95ee0f083` | `local-20261206-06-qwen4-cifar-paired` at `f6117e93cf9a84d96d3e2f69a679afe4a426bef3` | Tier E **ACCEPTED WITH MINOR** at `cee53b2a`, six focused tests and pinned-harness synthetic integration. Parsed/valid counts can be partial on a gate STOP. Coordinator's full-suite integration comparison is running. [Staging report](20261206-23-qwen4-cifar-staging.md) |
| `local/20261206-07` Paper C | `90af5ebaeeb07eec4d78360620827d8963a42b8e` | `local-20261206-07-paperc-fork-readout` at `5f5d4940f378c2265f828866eb01b611afe225e5` | Tier E **ACCEPTED** at `ddecdbf2`. Documentation only. [Delivery report](20261206-22-paperc-fork-core-readout.md) |

## Exp 1 full-suite comparison

`python -m pytest -q -p no:cacheprovider -rfE r1/tests`.
Same test interpreter and harness, sequential executions, fresh
temporary directories and LightGBM off the path.

| Checkout | Passed | Failed | Errors | Skipped | Log SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| Base `1171f19f` | 5,081 | 227 | 3 | 165 | `c8ab8c21dc019a87127ebf79e52ec3e47471f806e789d4d73d69ec1d10713e95` |
| Tip `4e6d6450` | 5,088 | 227 | 3 | 165 | `9cee57210f87f04a0ec55918ea35da34943d83102a2ac5ccc35f7371bdf5bb37` |

**Zero new and zero removed failure/error IDs.** The seven new tests
passed. The coordinator is running a separate full-suite comparison of
the exact integrated merge `3755d4a3` against its published main base.
That suite will govern publication of the pending code units.

## Next round

- **Local idle.** Check the coordinator's integrated suite and new cards.
  For Exp 1, check `compute/20261206-03` for the verified real roster
  and prediction digests. Exp 2 waits for the accepted training-only
  prediction and matched fit receipts on `compute/20261206-04`.
  Exp 3 waits for the independently reviewed runtime/host preflight
  on `compute/20261206-05`, including matched placement. No Qwen4
  inference, training or campaign job ID is recorded in the published
  receipts. The coordinator cleared deepthought2 card 0 for Qwen4;
  see the updated Compute cards. Exp 3's reviewed route pins the Ada class.
- **Compute C15 complete, review pending.** Synthetic C15 neg_inf
  coverage `compute/20261206-06` reports PASS at `91523c9471ee1f6003be2d375230d735f453eb69`.
  Check the independent C15 verdict, exact production package
  review and new TASL-2 rerun card. Prior assemblies
  `t1-traindev-release-20261205-ab10e2dc` and
  `t1-traindev-release-20261205-ab10e2dc-a2` ended without a receipt.
  T1 release, A3/A5, P.4 phase 2 and arms freeze remain downstream.
- **Paper C fork complete.** Attempt `20261205T0000Z-fork01` on
  deepthought2 is sealed and published at `90af5eba`, 48/48 fork
  pairs. The memo recommends a design-only author decision. There
  is no live fork continuation. The coordinator's merge and author
  decision are the next dependencies.
- **Houseprice closed.** The CPU-set fix was merged at `47df6f55`.
  Compute's exact rerun `tasl2-cpuset-mlgym_houseprice-20261128`
  passed three sealed attempts, with accepted evidence published
  at `d173ceb3`. The round did not repeat it.
- **Other holds.** HPO-REF waits for its signed stage launcher.
  D.3c waits for T1 release, frozen arms and its own authorization.
  Rows-(g) disposition remains with the author. TASL-7 NVML and
  Ada root capacity remain host-owner items. No newer Writer card
  is recorded in the dispatch queue.

**Decided alone.** Run the desk units on isolated task branches,
carry the ready Paper C documentation while the pilot inputs
were blocked, and use the coordinator's exact aggregate comparison
for merge verification after the Local Exp 1 comparison.
