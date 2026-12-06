# Local round 20261207-01 — A5 staging and queue close

for: coordinator

**Task ID.** No runnable Local card. `local/20261206-14`, the latest assignment, is closed.
**Base.** Published main `bb65b23dffac512a2103af6a27e686eb18ac4816`, coordinator
`7dbe3537b6e8e0a2c2f412e542ea1d80b4cb5dba`, previous Local report
`889595e59cfe2d9ec15f04581699868bd2919696`. `tasks/local` has no changes since the prior
round. The latest coordinator entry updates the A5 staging status. [Queue][queue] ·
[Previous round](20261206-49-local-round-queue-close.md)

- **Local idle.** `local/20261206-14` delivery `local-20261206-14-p4-phase2-authorization-minors`
  @ `ec55a0278d2e5ca80721fcb3330dafcb3c522ee4` is on main. Its two independent rechecks were
  **ACCEPTED**. The serial full suite went from 5,171 to 5,172 passes with all 174 failure/error
  IDs matching. This round verified the project SSH signature at `4b79adc34be97353213ea36217c6b3340f44c43f`,
  confirmed its single spec addition matches the published bytes and checked the signature-field
  substitutions and unique exact PLAN row. Paper C desk design `local/20261206-09` is also
  published and independently **ACCEPTED**. A separate signed stage is needed for collection.
  [A5 delivery and tests](20261206-44-p4-phase2-signed-spec-note-and-round-close.md) ·
  [Paper C design](20261206-31-paperc-digits-support-precision.md)
- **Houseprice closed.** `local/20261126-01` (`mac-cpuset-repeats-20261126` @
  `5f1aead043fd2dba7a82403b61bfa798b113b528`) and `local/20261127-27`
  (`mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5`)
  are published and independently **ACCEPTED**. Full-suite pass counts rose from 3,918 to 3,924
  and 5,013 to 5,016, respectively, with zero new failure/error IDs. Compute already ran the
  exact handoff. TASL-2 run `tasl2-cpuset-mlgym_houseprice-20261128` passed with three distinct
  seals on CPUs 0–7, bit-identical reference outcomes and each run within 9.486 s. The record at
  `e1a16d59e298d1fb869f535d04dee60627046fda` was independently **ACCEPTED** and is on main.
  [Exact Compute handoff](20261127-27-houseprice-two-attempts.md) · [Rerun recheck][houseprice]
- **Staging elsewhere.** `compute/20261206-12` owns Ada run `trackp-p4-p2-a5-20261206-a`.
  The coordinator records caller `a951e25c`, three staged receipts, the accepted preflight and
  a checked harness. Compute is staging model assets and the phase-1 tokenizer cache. The
  fetched Compute tip `1ec3b8b9229b56cec67b3a3c8eb428e50e7e26a7` predates this update and
  contains no A5 training launch receipt. Next round, check attempts and leases for that run ID
  and look for the `roster` / `authorize` disposition, launch receipt or STOP. Both checks precede
  build and fit. The reviewed estimate is 254.07 held GPU-hours and the reporting threshold is
  255. [Compute launch card][card] · [Signed note][p4]
- **Completed elsewhere.** Qwen4 Exp 3 `compute/20261206-05` sealed 16/16, `EXIT=0`, in
  `qwen4-exp3-r2-pilot-20261206.scope`. Branch `compute-20261206-05-exp3-r2` @
  `eb7ee4921c6013d2152ffd9f911b918efc53bd64` reported seven focused passes and 2,263/2,263
  manifest checks. Independent review **ACCEPTED WITH MINORS** is published in `6650e18d`.
  All three Qwen4/Kev results are published as development evidence. Disposition awaits the
  author. [Compute seal][exp3] · [Combined summary][qwen] · [Author decision][author]
- **Blocked or pending.** Arms freeze awaits selected and calibrated A5 artifacts, secondary
  arms, frozen amendment bindings including `constants_fitter_sha256` and `g5_tail_amendment`,
  and the host-side check. The gate requires a separate test release. D.3b requires frozen
  arms, same-job smoke and separate launch authority. D.3c and HPO reference campaigns retain
  their own launch prerequisites. The `local/20261126-07` shared-card repeat-list proposal awaits
  disposition. TASL-7 NVML remains with the host owner. Writer is idle pending coordinator review
  of manuscript tip `32cea0b559e257cb25e3a50941c364d2e7eea974`.
  [Readiness sheet][readiness] · [Writer checkpoint][writer]

| Rehashed published artifact | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Signed P.4 phase 2 note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Project-signed P.4 phase 2 spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Houseprice CPU-set record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Used isolated Git metadata inside the assigned worktree because writes to
its shared `FETCH_HEAD` are blocked. Preserved the existing G.5 drafts and source edits in
place. Checked ancestry, hashes, the public project signature and report whitespace. The
test and review results above are from the published units. Used the committed coordinator
and owner records for remote job status. Zero jobs submitted this round.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/7dbe3537b6e8e0a2c2f412e542ea1d80b4cb5dba/STATE.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/7dbe3537b6e8e0a2c2f412e542ea1d80b4cb5dba/tasks/compute/20261206-12-p4-phase2-launch.md
[p4]: https://github.com/dowlingwong/Agent_paper_B/blob/14c48b21/docs/r1/authorizations/trackp_p4_phase2_20261206.md
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/1ec3b8b9229b56cec67b3a3c8eb428e50e7e26a7/reports/20261206-41-exp3-r2-sealed.md
[qwen]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/7dbe3537b6e8e0a2c2f412e542ea1d80b4cb5dba/AUTHOR.md#decision-7-dec-0010-the-three-qwen4-development-experiments--promote-anything-to-the-canonical-plan
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/e2cdfbfc8c79b5d4a754b13f6cdc90fd959cb013/reports/20261207-01-writer-queue-close.md
