# local/20261206-13 — P.4 phase 2 launcher and exact unsigned stage note

for: coordinator

Task `local/20261206-13` · card base `30980ab3efd2363bded6abb255831509c4d38c98` · dispatched at
`02d474008984ad96a9864e7a3a254cb5485ff4ea`. Deliverable
`local-20261206-13-p4-phase2-launch-note` @ `d65dd7240cd7bd7032a296a794eafaef41f87f19`.
The verified signing parent for the exact one-file spec commit is
`5951ab04013f508d453c6cc114a1b157a2f093bd`. The data caller remains
`a951e25c430c5626786829f87417dbf76c32fe60`. [Launch handoff][handoff] · [Unsigned note][note]

- The launcher verifies live published authority and the project-signed launch commit before using the
  preflighted data caller. It wires the weighted trainer, 396 fixed grid fits, conditional learning
  points, and per-suite reports. Full-grid selection uses uncalibrated equal-node dev skill and calibrates
  the chosen checkpoints on non-inert dev. The empty autoresearch fold carries its declared downstream STOP.
- The sizing proxy gives 468 fits, 203.25 step GPU-hours and 254.07 held device-hours with the provisional
  allowance. The unsigned note proposes a 255 held device-hour reporting threshold. Capacity at the
  full 896-token bound is an inference from the serialization limit and phase-1 timing. Record and
  reprice the actual roster and report step cost, held time and occupancy separately.
- Independent Tier E **ACCEPTED WITH ONE OPERATIONAL MINOR** at
  `23d41fe8b14267c528c918d154f721451512bcb3` after closing the initial blocking findings. Detached
  review ran 15/15 focused tests on synthetic fixtures. The remaining operator check is below.
  [Independent review][review] · [Recheck][recheck]
- Serial full `r1/tests` with Python 3.12.8, pytest 9.2.0, torch 2.15.0,
  local harness `897d83c8`, LightGBM absent and a fresh `TMPDIR` per checkout.
  Command `python -m pytest -q -p no:cacheprovider -rfE r1/tests`.
  Base `30980ab3` recorded **216 failed, 5130 passed, 151 skipped, 6 errors, 71 subtests passed**. Tested deliverable
  `d65dd724` recorded **216 failed, 5137 passed, 151 skipped, 6 errors, 71 subtests passed**. Failure and error IDs
  match exactly, with zero new failures or errors. The caller and data-spec bindings match the accepted preflight. `git diff --check` passed.
- Coordinator next performs the published-fixture authorization simulation and coordinator integration
  suite, verifies the project signing route and the spec-only signed commit, fills that commit in the
  note and routes the one author signature. The launch note keeps the exact dated PLAN row and approved
  note path, with the note hash filled on publication. Coordinator owns publication and subsequent
  Compute dispatch. [Candidate spec][spec]

## Required bindings

| Artifact | SHA-256 |
| --- | --- |
| Exact launch spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Unsigned stage note | `a0c8ad52dca9d8a6980e91c7ae326c8fa5581999e410451373e00f013b26387d` |
| Published data spec | `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` |
| Accepted final Ada preflight | `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` |
| Signed G.5 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Independent initial review | `10e22586b32dc5ae6100d2682bbd62796cb4d1c39aa6af6fd5480c1d68b99119` |
| Independent recheck | `3a0c3e7cfee3c6c183a3f066c52dbb02c0cdd57e1d9099161b318f00a8e4d51d` |
| Sorted base/tip failure and error IDs | `ad7ea38cd149db76f4af1fb62537206fc70c08d7bf5bb483fd056b6e119f0774` |

**For the subsequent Compute card.** Before the first GPU fit, confirm Paper A has no live campaign
waiting for an Ada card under R1-COMPUTE (Paper A coordination), and check existing stage attempts
and lease records. R1-CARD-SHARE prefers eligible empty cards. Carry the selected model tree,
temperature and provenance to the separately reviewed arms-freeze conversion. The run ID reserved
by the stage draft is `trackp-p4-p2-a5-20261206-a`.

## Queue at the end of the round

Fetched published main `7a8d9fbfabe030cc25a99b14030bec80c427baa9`, coordinator queue `76fa30d4d868d614e36a84da5e42b02dc3699d4c`,
Compute reports `5205f973316bd7744d357222ff62bc5775a49f42` and the prior Local report tip `3ddea917ad314fbdfc04269d63c3567a9496a3bb`.
The Local queue is idle after this delivery. [Live queue snapshot][queue]

- `compute/20261206-05` Exp 3, the latest Compute checkpoint records 4/16 campaigns complete, each exit 0.
  The Ada scope `qwen4-exp3-r2-pilot-20261206.scope` is active. Check that scope and the exact
  sealed attempt receipts before any further dispatch. [Compute checkpoint][exp3]
- `compute/20261206-09` A3/A1/A2 completed in `arms-t1-fits-20261206` on deepthought at 17:55:33Z.
  The fits and review are published at `9e2e3295`. The privacy check and fit addendum were published at `7a8d9fbf`. The freeze needs the selected, calibrated A5 artifacts and exact bindings.
  The gate and D.3b have their separate release, smoke and launch conditions. [Queue][queue] · [Fit review][fits]
- `compute/20261206-10` closed the final label-free Ada preflight and guard jobs
  `p4p2-final-preflight-20261206` and `p4p2-final-guard-20261206`. Their review and the execution-record addendum are published.
  Phase 2 fitting waits on the coordinator and author actions above.
- Houseprice is closed. Fixes were published at `47df6f55` and `1f1b5d41`. TASL-2 run
  `tasl2-cpuset-mlgym_houseprice-20261128` met the signed three-attempt requirement. [Accepted recheck][cpuset]
- C15 MINOR-1 awaits Compute's original `synthetic-lane.log` at SHA-256
  `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206` or author disposition.
  TASL-7 NVML remains with the host owner. The older Compute checkpoint identifies held HTCondor job
  `760193.0` as Paper A. The writer awaits coordinator review at manuscript `32cea0b5`. [Writer checkpoint][writer]

**Decided alone.** Used isolated writable Git metadata after the assigned working tree's shared
`FETCH_HEAD` rejected a write. Preserved the existing G.5 work. Kept the stage launcher and reviewed
data caller in separate checkouts and rounded the price to 255 held device-hours for the stage
decision. The first implementation stays on the scratch superseded branch. Local submitted no
host job, opened no protected partition and used only public binding metadata and synthetic tests.

[handoff]: https://github.com/dowlingwong/Agent_paper_B/blob/d65dd7240cd7bd7032a296a794eafaef41f87f19/docs/r1/proposals/trackp_p4_phase2_20261206/LAUNCH_HANDOFF.md
[spec]: https://github.com/dowlingwong/Agent_paper_B/blob/d65dd7240cd7bd7032a296a794eafaef41f87f19/docs/r1/proposals/trackp_p4_phase2_20261206/LAUNCH_SPEC.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/d65dd7240cd7bd7032a296a794eafaef41f87f19/docs/r1/authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261206.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/d65dd7240cd7bd7032a296a794eafaef41f87f19/docs/r1/reviews/P4_PHASE2_LAUNCHER_REVIEW_20261206.md
[recheck]: https://github.com/dowlingwong/Agent_paper_B/blob/d65dd7240cd7bd7032a296a794eafaef41f87f19/docs/r1/reviews/P4_PHASE2_LAUNCHER_RECHECK_20261206.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/76fa30d4d868d614e36a84da5e42b02dc3699d4c/STATE.md
[fits]: https://github.com/dowlingwong/Agent_paper_B/blob/9e2e32956c7094152e9820d7fa0862de76a2be7c/docs/r1/reviews/ARMS_T1_FITS_REVIEW_20261206.md
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/5205f973316bd7744d357222ff62bc5775a49f42/reports/20261206-35-round.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/d173ceb388f55fd91966fa6b080cdb0f8d1a658d/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/c23b77e8dc4ae15dda88b86c60ea273259bd7a06/reports/20261206-34-writer-queue-close.md
