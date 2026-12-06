# Local round close — no runnable card

for: coordinator

**Latest Local task** `local/20261206-14` is complete. Published base
`e4bce8410f4e839e15cefcd07edcd014cab99761`, coordinator queue
`5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1`, previous Local report
`5d097e9acda839e1eb894583d659f5dd2ece1310`, and Compute checkpoint
`00f638bcf7cba6d40f596f4042df5ddc7068fd25`. The Local queue is idle. No new code,
experiment or STOP was introduced. [Queue][queue] · [Latest owner checkpoint][compute]

- **P.4 phase 2.** `local-20261206-14-p4-phase2-authorization-minors` at
  `ec55a0278d2e5ca80721fcb3330dafcb3c522ee4` is on published main and its independent
  rechecks are **ACCEPTED**. The delivery's full-suite comparison found the same 174 failure
  and error IDs and one additional pass (5,171 to 5,172). The publication records 12 targeted
  passes and four torch skips. This round independently verified that the one-file commit
  `4b79adc34be97353213ea36217c6b3340f44c43f` has a good project SSH signature
  (`r1-p4-phase1-20261128`, ED25519 `SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`).
  The next action is author approval of the stage note, then coordinator publication and a
  separate Compute launch card for `trackp-p4-p2-a5-20261206-a`. Check that run ID and Ada
  admission before launch. The reviewed estimate is 254.07 held GPU-hours with a 255 reporting
  threshold. [Delivery and checks](20261206-44-p4-phase2-signed-spec-note-and-round-close.md) · [Author decision][author]
- **Houseprice.** `local/20261126-01` and `local/20261127-27` are closed. The original
  full-suite comparison found zero new failure or error IDs. The signed three-attempt requirement
  passed on CPU set 0–7 in the already sealed TASL-2 run
  `tasl2-cpuset-mlgym_houseprice-20261128`. The published rerun recheck is **ACCEPTED**.
  [Original Compute handoff](20261126-01-cpuset-fix.md) · [Second handoff](20261127-27-houseprice-two-attempts.md) · [Accepted rerun recheck][houseprice]
- **Older queue rows.** The `local/20261126-07` inventory is already delivered. Its proposed
  outcome-reclassification and monitor follow-up depended on an author row that is absent from
  published PLAN §10. G.5 train/dev release is already closed. `local/20261126-05` has a published
  HPO reference runner, and HPO-REF collection still needs its own signed stage. The rev 4 binding
  has been superseded by signed rev 7, and the G.5 additional audit-host unit is parked. The expansion
  launch/release binding and the closed node disposition are already published.
  [Rows (g) disposition](20261127-07-rows-g.md) · [HPO runner delivery](20261127-15-d3-hpo-ref-resume.md) · [Queue][queue]
- **Running elsewhere.** At Compute's 20:32Z checkpoint, `compute/20261206-05` Exp 3 had
  **9/16** sealed campaigns, all exit 0. Check Ada scope `qwen4-exp3-r2-pilot-20261206.scope`
  and open attempt `gemma4_31b-33110105-r2`. The existing proposer keys are
  `qwen4-exp3-r2-qwen-20261206` on GPU 5 and `qwen4-exp3-r2-gemma-20261206` on GPU 6.
  Compute owns the final seal and independent review. Next checkpoint is `PILOT_DONE`,
  `EXIT=0` and all 16 attempt receipts. [Compute checkpoint][compute]
- **Completed elsewhere and pending.** C15 log recovery at `12f1f851` is published and all 15
  synthetic-lane manifest entries were rehashed from main. The `arms-t1-fits-20261206` jobs are
  complete and reviewed. Arms freeze still needs selected and calibrated A5 artifacts, secondary
  bindings, the frozen amendment block and the host-side freeze check. The gate needs separate
  test-release authority. D.3b needs frozen arms, same-job smoke and separate launch authority.
  TASL-7 NVML remains with the host owner. The prior held HTCondor job `760193.0` is Paper A.
  Writer is idle pending coordinator review of manuscript tip `32cea0b559e257cb25e3a50941c364d2e7eea974`.
  [Queue][queue] · [Compute checkpoint][compute] · [Writer checkpoint][writer]

| Recomputed published binding | SHA-256 |
| --- | --- |
| P.4 phase-2 exact spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| P.4 phase-2 final unsigned stage note | `567fbc7970d74102c2954699310bce0860671f45ae3222e8832d9ef869fac4b7` |
| Houseprice CPU-set record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| C15 recovered synthetic log | `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206` |

**Decided alone.** Used a writable clone under the assigned worktree after Git could not
write its shared `FETCH_HEAD`. Preserved the existing G.5 edits and drafts. Checked remote job
status against Compute's committed checkpoint. This is a status report. Checks in this round
were signature verification, Git ancestry, metadata hashes, the C15 manifest and the report diff.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/AUTHOR.md#sign-6-dec-2145-p4-phase-2--a5-stage--training-the-a5-arms-on-the-released-traindev
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/00f638bcf7cba6d40f596f4042df5ddc7068fd25/reports/20261206-38-round.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/e4bce8410f4e839e15cefcd07edcd014cab99761/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/b03c93eb7288f7dd028f626dc9104181ba053faf/reports/20261206-37-writer-queue-close.md
