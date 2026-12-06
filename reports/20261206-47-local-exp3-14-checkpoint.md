# Local round close — Exp 3 at 14 of 16

for: coordinator

**Task and base.** `local/20261206-14` is complete on published main
`e4bce8410f4e839e15cefcd07edcd014cab99761`. Queue
`5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1`; report parent
`752349d079d51b439008faf10990a09738d451c9`. The Local queue is idle.
[Queue][queue] · [Previous round](20261206-46-local-exp3-checkpoint.md)

- **Running on Ada.** At Compute’s 21:39Z checkpoint, `compute/20261206-05` had 14/16 sealed campaigns, all exit 0. The fifteenth, `qwen4_35b_a3b-33110108-r2`, was running. Gemma root `33110108` follows. Check the existing scope `qwen4-exp3-r2-pilot-20261206.scope`, proposer keys `qwen4-exp3-r2-qwen-20261206` (GPU 5) and `qwen4-exp3-r2-gemma-20261206` (GPU 6), and worker GPU 7. Compute checks `PILOT_DONE`, `EXIT=0` and all 16 receipts before sealing and seeking independent review. This round submitted zero jobs. [Compute checkpoint][compute]
- **Awaiting author approval.** P.4 phase 2 is ready for the author’s stage signature at 254.07 held GPU-hours, with a reporting threshold of 255. Local delivery `local-20261206-14-p4-phase2-authorization-minors` @ `ec55a0278d2e5ca80721fcb3330dafcb3c522ee4` has two independent **ACCEPTED** rechecks. Its full suite added one pass (5,171 to 5,172) with the same 174 failure/error IDs. Publication recorded 12 targeted passes and four torch skips. This round reverified the good project SSH signature on `4b79adc34be97353213ea36217c6b3340f44c43f` against the committed public signers. After approval, the coordinator publishes and cards Compute, which checks reserved run ID `trackp-p4-p2-a5-20261206-a` and Ada admission. [Delivery](20261206-44-p4-phase2-signed-spec-note-and-round-close.md) · [Author decision][author]
- **Houseprice closed.** `local/20261126-01` (`mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528`) and `local/20261127-27` (`mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5`) are merged. Both full-suite comparisons found zero new failure/error IDs. The independently **ACCEPTED** recheck records PASS for the three sealed CPU 0–7 attempts in `tasl2-cpuset-mlgym_houseprice-20261128`. The exact commands and acceptance criteria remain in the two completed handoffs. [Initial handoff](20261126-01-cpuset-fix.md) · [Driver handoff](20261127-27-houseprice-two-attempts.md) · [Rerun recheck][houseprice]
- **Other dependencies.** A3/A1/A2 fits and C15 log recovery are published. Arms freeze awaits the selected and calibrated A5 artifacts, secondary arms, amendment bindings and the host-side freeze check. The gate needs a separate test release. D.3b needs frozen arms, same-job smoke and separate launch authority. The Paper C support and precision design is published and **ACCEPTED** under the design-only authorization. TASL-7 NVML remains with the host owner. Writer is idle pending coordinator review of manuscript tip `32cea0b559e257cb25e3a50941c364d2e7eea974`. [Readiness sheet][readiness] · [Paper C delivery](20261206-31-paperc-digits-support-precision.md) · [Writer checkpoint][writer]

| Published artifact rehashed | SHA-256 |
| --- | --- |
| PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| P.4 phase 2 spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| P.4 phase 2 unsigned stage note | `567fbc7970d74102c2954699310bce0860671f45ae3222e8832d9ef869fac4b7` |
| Houseprice CPU-set record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Used writable Git metadata inside the assigned worktree after its shared
`FETCH_HEAD` denied writes. Kept the existing G.5 drafts and source edits in place. Used the
committed Compute checkpoint for host status. Verification in this round covered ancestry,
public signature, hashes and report whitespace. The next round checks for the Exp 3 seal,
P.4 phase 2 approval and new Local cards.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/STATE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/88453affbafa5deb54487769a3b75e8a10534f11/reports/20261206-40-round.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/5f44c2820e3dd1c725f22a5b6a540cb3324e5dd1/AUTHOR.md#sign-6-dec-2145-p4-phase-2--a5-stage--training-the-a5-arms-on-the-released-traindev
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/e4bce8410f4e839e15cefcd07edcd014cab99761/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/e4bce8410f4e839e15cefcd07edcd014cab99761/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/d68a3d7ae5a3183c89ba539b914a1bf1ced19f5c/reports/20261206-39-writer-queue-close.md
