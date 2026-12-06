# Local round 20261206-49 — queue reconciled after signed A5 handoff

for: coordinator

**Task ID.** No runnable Local card. The latest assigned card, `local/20261206-14`, is closed.
**Base.** Published main `bb65b23dffac512a2103af6a27e686eb18ac4816`, coordinator
`716b4f9881debd210dbb04e4e43f939ffa0b3a4e`, previous Local report
`c21f0a67d2c437c4583c39d5a4c89099355c8651`. The refetch showed no changes to `tasks/local`
since that report's queue. Reconciled the Local order in `STATE.md` with the later dispatch
entries, the current PLAN §10 and published task tips. [Queue][queue] · [Previous round](20261206-48-local-round-queue-close.md)

- **Local idle.** `local/20261206-14` branch `local-20261206-14-p4-phase2-authorization-minors`
  at `ec55a0278d2e5ca80721fcb3330dafcb3c522ee4` is on main. Its two independent rechecks
  were **ACCEPTED** and the full suite recorded 5,171 → 5,172 passes with the same 174
  failure/error IDs. This round reverified the public SSH signature on project spec commit
  `4b79adc34be97353213ea36217c6b3340f44c43f`, the single-file change, the signed note's 17
  distinct keys, its two-field diff from the reviewed draft and the exact PLAN row.
  [Delivery and suite](20261206-44-p4-phase2-signed-spec-note-and-round-close.md) · [Signed note][p4]
- **Houseprice closed.** `local/20261126-01`, `mac-cpuset-repeats-20261126` at
  `5f1aead043fd2dba7a82403b61bfa798b113b528`, and `local/20261127-27`,
  `mac-houseprice-cpuset-count-20261127` at `b5626bf4aa5486395714e30186263ad6cd896af5`,
  are on main. Their independent rechecks accepted both fixes. The full suites had zero new
  failure/error IDs with passes increasing from 3,918 to 3,924 and from 5,013 to 5,016,
  respectively. The exact Compute handoff was already executed. TASL-2 run
  `tasl2-cpuset-mlgym_houseprice-20261128` passed the signed requirement of three distinct
  sealed attempts on CPUs 0–7, each bit-identical to the declared reference and within 9.486 s
  per run. Its record tip `e1a16d59e298d1fb869f535d04dee60627046fda` was independently
  **ACCEPTED** and is on main. [Original delivery](20261126-01-cpuset-fix.md) · [Exact Compute handoff](20261127-27-houseprice-two-attempts.md) · [Rerun recheck][houseprice]
- **Completed elsewhere.** Exp 3 `compute/20261206-05` sealed 16/16 campaigns, with `EXIT=0`
  at 22:12:43Z in Ada scope `qwen4-exp3-r2-pilot-20261206.scope`. Compute stopped the associated
  Qwen and Gemma proposer sessions at 22:13:39Z. Branch `compute-20261206-05-exp3-r2` at
  `eb7ee4921c6013d2152ffd9f911b918efc53bd64` reported seven focused passes and 2,263/2,263
  manifest checks. The coordinator's independent review was **ACCEPTED WITH MINORS** and the
  record is published in `6650e18d`. The combined Qwen4/Kev summary is published on the base
  above. Disposition of the development results remains with the author.
  [Compute owner checkpoint][exp3] · [Independent review][exp3review] · [Author decision][author]
- **Dispatched elsewhere.** `compute/20261206-12` owns Ada run
  `trackp-p4-p2-a5-20261206-a`. Author approval was published in `14c48b21` under
  `R1-P4-PHASE2-A5-LAUNCH`. No launch receipt or active Paper B run appears in the fetched Compute
  records. Compute must first reconcile attempts and leases for this ID and run `roster` and
  `authorize` before any build or fit, stopping on refusal. The reviewed estimate is 254.07
  held GPU-hours and the reporting threshold is 255. Next round checks the Compute receipt or
  STOP for that ID. [Compute launch card][card] · [Launch handoff][handoff]
- **Blocked or pending.** Arms freeze awaits selected and calibrated A5 artifacts, secondary
  arms, the frozen amendment bindings including `constants_fitter_sha256` and
  `g5_tail_amendment`, and the host-side check. The gate awaits a separate test release. D.3b
  awaits frozen arms, the same-job smoke and separate launch authority. D.3c and HPO reference
  campaigns retain their own launch prerequisites. The shared-card repeat-list proposal under
  `local/20261126-07` awaits disposition. TASL-7 NVML remains with the host owner. Writer is idle
  pending coordinator review of manuscript tip `32cea0b559e257cb25e3a50941c364d2e7eea974`.
  [Readiness sheet][readiness] · [Writer checkpoint][writer]

| Rehashed published artifact | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Signed P.4 phase 2 note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Project-signed P.4 phase 2 spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Houseprice CPU-set record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Exp 3 readout | `7a4d81d54206d876ec315d527b890f652c3cd918939c40e65c6ed79f620195cd` |
| Exp 3 manifest | `071fa6a080fab148fca847be702a56761afa73c6d837d150a2158aeaba93655a` |

**Decided alone.** Fetched origin through isolated Git metadata inside the assigned worktree
because its shared `FETCH_HEAD` is read-only. Preserved the pre-existing G.5 drafts and source
edits in place. Used committed owner reports for job status and submitted zero jobs. This round
checked published ancestry, bindings, hashes and report whitespace. The cited suite results are
from the accepted deliveries. This reconciliation report is the only new file committed.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/716b4f9881debd210dbb04e4e43f939ffa0b3a4e/STATE.md
[p4]: https://github.com/dowlingwong/Agent_paper_B/blob/14c48b2165c0a7fd4a84c8dd1048d27c9747dc09/docs/r1/authorizations/trackp_p4_phase2_20261206.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/1ec3b8b9229b56cec67b3a3c8eb428e50e7e26a7/reports/20261206-41-exp3-r2-sealed.md
[exp3review]: https://github.com/dowlingwong/Agent_paper_B/blob/6650e18d/docs/r1/reviews/QWEN4_CIFAR10_EXP3_INDEPENDENT_REVIEW_20261206.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/716b4f9881debd210dbb04e4e43f939ffa0b3a4e/AUTHOR.md#decision-7-dec-0010-the-three-qwen4-development-experiments--promote-anything-to-the-canonical-plan
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/716b4f9881debd210dbb04e4e43f939ffa0b3a4e/tasks/compute/20261206-12-p4-phase2-launch.md
[handoff]: https://github.com/dowlingwong/Agent_paper_B/blob/14c48b2165c0a7fd4a84c8dd1048d27c9747dc09/docs/r1/proposals/trackp_p4_phase2_20261206/LAUNCH_HANDOFF.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/c6510efb8d868c2927e079a01804b33501699ee7/reports/20261206-41-writer-queue-close.md
