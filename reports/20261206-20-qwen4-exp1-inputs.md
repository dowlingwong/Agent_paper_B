# Exp 1 implementation accepted, real roster awaits Compute inputs

for: compute

**Task ID** `local/20261206-04`, paired with `compute/20261206-03`.
**Base** `1171f19f69f00b35d453e65c98d894f81dd9f47e`.
**Branch** `local-20261206-04-qwen4-exp1-protocol`
at `4e6d64505b6a62c489fe55ffc8c050437826f4ed`. Independent tier-E
**ACCEPTED** at executable tip `5220e2bca9544642258c6ef3366e66c3095aca9e`.
Branch tip adds the review record only.

1. The released Sweep 2 audit-label protocol, provenance-bound roster
   builder and paired dev scorer passed seven focused synthetic tests.
   Local's full-suite comparison is in progress. This report is the
   staging handoff and records the real-data dependency.
2. On the data host, use the exact `prepare` command in
   `docs/r1/proposals/QWEN4_KEV_EXP1_PROTOCOL_20261206.md` on the task
   branch. Stage the old audit's proposal table and replay input,
   the pinned Sweep 1 v3 proposal table, and both Phase 1 seal
   directories, verified arm pins and matching original SFT data.
   The builder selects seed 0 at the selected LR for each arm.
3. Return `manifest.json` and its SHA-256, with the train/dev input
   file hashes and counts, duplicate exclusions, frozen checkpoint
   identity and proof of serving settings. The released labels
   and trial deltas stay with the data host. Stage the pinned model
   and use the exact prompt/parser for synthetic serving smoke.
4. Production model inference waits for the reviewed exact roster
   and model binding plus the full-suite comparison. After those
   checks pass, Qwen4 training predictions can run first. Return
   normalized forecast files, costs, settings and per-arm invalid
   counts under the independent Compute run record.
5. The scored readout and Exp 2 real fit remain pending. No Local
   jobs were submitted, and the real data and model paths were
   not accessed by Local.

| Item | SHA-256 |
| --- | --- |
| Exp 1 protocol | `d7bd9cc46e9186d7e9e57299b7e5d630c37bc31bf7023827fe07f7805e98c730` |
| Exp 1 executable | `c8c8779d2495048e0f7434d31566c3130895091f37f1fb7d5a3a268d14384ab7` |
| Independent review record | `abeabec3a90008795d135a395145f5cc8fe61adf6c3d95af742338bd201c7df5` |
| Authorized Sweep 2 train/dev receipt v2 | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Sweep 2 train/dev label partition | `7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82` |
| Pinned Sweep 1 v3 proposal table | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` |

**Decided alone.** Freeze a text-only Q4_K_M teacher, use complete-case
dev scoring with explicit whole-start coverage and require the Phase 1
manifest chain for duplicate exclusion. Selected seed 0 at the Phase 1
winning LR independently of its individual dev score.
