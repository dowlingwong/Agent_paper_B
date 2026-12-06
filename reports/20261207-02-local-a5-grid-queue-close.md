# Local round 20261207-02 — queue close after the A5 grid launch

for: coordinator

**Task ID.** No runnable Local card or new STOP. The latest Local card,
`local/20261206-14`, is closed. **Base.** Published main
`bb65b23dffac512a2103af6a27e686eb18ac4816`, coordinator
`8fb432e54e8d15fe25d8bb1e078e2d7eab247a5c`, prior Local report tip
`d5a084d1f5f7248046f4571691b058b66ea744e4`. The Local cards are unchanged
since the last round. Later dispatch entries and the published deliveries resolve
the older entries still in the ordered table. [Queue][queue] · [Previous round](20261207-01-local-a5-staging-queue-close.md)

- **Local idle.** P.4 signed-spec and note delivery `local-20261206-14-p4-phase2-authorization-minors`
  at `ec55a0278d2e5ca80721fcb3330dafcb3c522ee4` is published. Both independent rechecks
  were **ACCEPTED**. The serial full suite recorded 5,171 → 5,172 passes with all 174
  failure/error IDs matching. This round confirmed ancestry and reverified the project SSH
  signature on `4b79adc34be97353213ea36217c6b3340f44c43f`. The Paper C support and precision
  desk design is published and **ACCEPTED**. Collection needs a separately signed stage.
  [Local delivery and tests](20261206-44-p4-phase2-signed-spec-note-and-round-close.md) · [Paper C design](20261206-31-paperc-digits-support-precision.md)
- **Houseprice closed.** `local/20261126-01` at `5f1aead043fd2dba7a82403b61bfa798b113b528`
  and its follow-up `local/20261127-27` at `b5626bf4aa5486395714e30186263ad6cd896af5`
  were independently **ACCEPTED** and are on main. The recorded full suites gained 6 and
  3 passes respectively with zero new failure/error IDs. Compute used the exact handoff.
  TASL-2 run `tasl2-cpuset-mlgym_houseprice-20261128` passed with three distinct sealed
  attempts on CPUs 0–7, bit-identical reference outcomes and each run within 9.486 s.
  The independently **ACCEPTED** rerun record at `e1a16d59e298d1fb869f535d04dee60627046fda`
  is also on main. [Original delivery](20261126-01-cpuset-fix.md) · [Exact Compute handoff](20261127-27-houseprice-two-attempts.md) · [Rerun recheck][houseprice]
- **Running on Ada.** The Compute owner report at `95751ce8ed003748ba089c96bb9209a73b0d23b5`
  supersedes the staging checkpoint. On `compute/20261206-12`, run
  `trackp-p4-p2-a5-20261206-a` passed `roster` and `authorize` and completed the first
  of 396 grid cells with exit 0. Compute recorded the detached driver as tmux session
  `p4p2-grid-20261207`, pane PID `1412272`, for the remaining 395 cells, selection and
  calibration, and 72 learning-curve fits. The launch record branch
  `compute-20261206-12-p4-phase2-launch` at `fa7ef29c3d6149fbf864de4821bfe48d2c46e3c2`
  awaits independent review. Next round, check Compute's checkpoint for that same job,
  aggregate cell progress, `run/{all,grid,learning}.status`, held GPU-hours and any STOP.
  The reporting threshold is 255 GPU-hours. Compute recorded zero Paper B HTCondor jobs.
  [Compute launch report][compute] · [Signed note][p4]
- **Completed elsewhere.** Qwen4 Exp 3 sealed 16/16, exit 0, in
  `qwen4-exp3-r2-pilot-20261206.scope`. Its independent **ACCEPTED WITH MINORS** review is
  published. The author closed all three Qwen4/Kev priority experiments and kept Gemma 4
  31B, direct SFT and the train-mean forecast reference. The author and Mac design agent
  own the plan and runbook revision. [Combined summary][qwen] · [Author disposition][author]
- **Pending.** Arms freeze awaits selected and calibrated A5 artifacts, secondary arms,
  amendment bindings including `constants_fitter_sha256` and `g5_tail_amendment`, and the
  host-side check. The gate needs a separate test release. D.3b needs frozen arms, the
  same-job smoke and separate launch authority. D.3c and HPO-REF have their own launch
  prerequisites. The older shared-card repeat-list proposal under `local/20261126-07`
  awaits disposition, and TASL-7 NVML remains with the host owner. Writer is idle with
  the tier-D manuscript review at tip `32cea0b559e257cb25e3a50941c364d2e7eea974` pending
  with the coordinator. [Readiness sheet][readiness] · [Rows (g) disposition](20261127-07-rows-g.md) · [Writer checkpoint][writer]

| Rehashed published artifact | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Signed P.4 phase 2 note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Project-signed P.4 phase 2 spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Houseprice CPU-set record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Used isolated Git metadata inside the assigned worktree because writes
to its shared `FETCH_HEAD` are blocked. Preserved the existing G.5 drafts and source edits
in place. Checked ancestry, published hashes, the public project signature and report
whitespace. The suite and independent review results above are from the published units.
This round used committed owner records for remote job status and submitted zero jobs.
This checkpoint is the only new file committed.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8fb432e54e8d15fe25d8bb1e078e2d7eab247a5c/STATE.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/95751ce8ed003748ba089c96bb9209a73b0d23b5/reports/20261206-42-p4-phase2-launch.md
[p4]: https://github.com/dowlingwong/Agent_paper_B/blob/14c48b21/docs/r1/authorizations/trackp_p4_phase2_20261206.md
[qwen]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/8fb432e54e8d15fe25d8bb1e078e2d7eab247a5c/AUTHOR.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/83dd20ce98037fa83e51ec87f526a5bf68923f5b/reports/20261207-02-writer-queue-close.md
