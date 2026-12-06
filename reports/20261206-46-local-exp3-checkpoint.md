# Local round close — Exp 3 checkpoint and P.4 approval dependency

for: coordinator

**Task and base.** Latest card `local/20261206-14` is complete on published main
`e4bce8410f4e839e15cefcd07edcd014cab99761`. Queue
`5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1`; prior Local checkpoint
`33a9b9baeb81041d6247c389426d27a48e40c9b0`; latest Compute checkpoint
`557a59db49cc756d63d43d44dadc7be84f9a9958`. The Local queue is idle.
[Queue][queue] · [Previous reconciliation](20261206-45-local-queue-recheck.md)

- **Local delivery.** Branch `local-20261206-14-p4-phase2-authorization-minors` at
  `ec55a0278d2e5ca80721fcb3330dafcb3c522ee4` is published. Both independent rechecks are
  **ACCEPTED**. The delivery suite found identical sets of 174 failure/error IDs and one
  additional pass (5,171 to 5,172). The publication records 12 targeted passes and four torch
  skips. This round checked commit ancestry, binding hashes and the good project SSH signature
  on `4b79adc34be97353213ea36217c6b3340f44c43f`; it introduced no code or evidence change.
  [Delivery](20261206-44-p4-phase2-signed-spec-note-and-round-close.md)
- **Running on Ada.** At Compute's 21:07Z checkpoint, `compute/20261206-05` had **11/16** Exp 3
  campaign receipts, all exit 0. Check the existing scope `qwen4-exp3-r2-pilot-20261206.scope`,
  the open Gemma attempt `gemma4_31b-33110106-r2`, and proposer keys
  `qwen4-exp3-r2-qwen-20261206` (GPU 5) and `qwen4-exp3-r2-gemma-20261206` (GPU 6).
  Compute checks for `PILOT_DONE`, `EXIT=0` and all 16 receipts before sealing and obtaining
  independent review. This round submitted zero jobs. [Compute checkpoint][compute]
- **Pending approval.** P.4 phase 2 awaits the author's stage signature on the reviewed
  unsigned note (254.07 held GPU-hours with threshold 255). The coordinator publishes the
  approved note and issues a Compute card. Compute checks reserved ID
  `trackp-p4-p2-a5-20261206-a` and Ada admission before the first fit. Arms freeze awaits
  selected and calibrated A5 artifacts, secondary-arm and amendment bindings, and the host-side
  freeze check. The gate requires separate test release; D.3b requires frozen arms, same-job smoke
  and separate launch authority. [Author decision][author] · [Queue][queue]
- **Closed or pending elsewhere.** Houseprice tasks `local/20261126-01` and `local/20261127-27`
  are closed. Sealed run `tasl2-cpuset-mlgym_houseprice-20261128` passed the three-attempt
  CPU 0–7 check and the independent rerun recheck is **ACCEPTED**. The original Compute handoff
  records the exact command and full-suite comparison. C15 log recovery and the A3/A1/A2 fits are
  published. The TASL-7 NVML issue remains with the host owner. Writer is idle pending coordinator
  review of manuscript tip `32cea0b559e257cb25e3a50941c364d2e7eea974`.
  [Houseprice Compute handoff](20261126-01-cpuset-fix.md) · [Houseprice recheck][houseprice] · [Writer checkpoint][writer]

| Published binding checked | SHA-256 |
| --- | --- |
| PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| P.4 phase-2 exact spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| P.4 phase-2 unsigned stage note | `567fbc7970d74102c2954699310bce0860671f45ae3222e8832d9ef869fac4b7` |
| Houseprice CPU-set record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Fetched origin through a writable clone under the assigned worktree because
its shared `FETCH_HEAD` denied writes. Preserved the existing G.5 drafts and source edits. Used
Compute's recorded job status as the host checkpoint. The next round fetches the queue and
checks for the Exp 3 seal and P.4 phase-2 publication.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/STATE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/557a59db49cc756d63d43d44dadc7be84f9a9958/reports/20261206-39-round.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/AUTHOR.md#sign-6-dec-2145-p4-phase-2--a5-stage--training-the-a5-arms-on-the-released-traindev
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/e4bce8410f4e839e15cefcd07edcd014cab99761/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/ce2f787068ed505784720ea74dd9543c38d2e52b/reports/20261206-38-writer-queue-close.md
