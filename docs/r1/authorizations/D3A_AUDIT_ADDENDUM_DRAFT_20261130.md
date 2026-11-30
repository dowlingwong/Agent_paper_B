# D.3a terminal audit launch addendum

**Draft for author signature.** D.3a's signed note authorizes the terminal audit and binds the
campaign checkout at `421559da246170f3dcc53a815f5151b58821d6fb`. Its P5 inventory covers
the G6 computation. Frozen rev 7 §12 and §13 item 18 require a committed independent review
for the production launcher. Item 25 specifies the per-keep audits. The signed note's
exact launch checks also require a reviewed binding and P10/P11 at a replacement launch
commit. The launcher was added after the campaign pin. This addendum binds its separate
audit checkout to the existing D.3a run.

## Key block

```text
approved: false
label: EVIDENCE
phase: d3a_terminal_audit
run_id: d3a-prod-20261128-a
campaign_paper_commit: 421559da246170f3dcc53a815f5151b58821d6fb
campaign_note_sha256: 80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
audit_code_commit: c577cd8fa2dde81354b6bc439d00d5f47b3e5a31
audit_review_sha256: 391b4c80231de1a86d43e502a693720730771b1a58d7e0d67c653df1f767f2c0
signed_by: <author signature>
review_path: docs/r1/reviews/D3A_G6_AUDIT_LAUNCHER_REVIEW_20261130.md
```

## Scope and launch checks

- Run the terminal audit for the 882 complete campaigns of attempt `a02` of the named run
  after the 49th chunk seals and the reviewed a02 admission receipt confirms the stage
  cleared the frozen §10 campaign STOP checks. Its exact SHA-256 binds the roster and
  charged counts at both staging and audit launch. Use the G1-sealed snapshots and
  keep records plus their seal and run identity.
  G7 joins the resulting six-key audit rows to the already sealed G1 campaign summaries.
- One job for each stage/arm/repetition, in signed arm order, on deepthought CPUs. Dispatch
  up to 16 audit workers with single-threaded numerical libraries, document the co-tenancy
  samples, and require at least 10 of 40 CPUs free by the §7.2 convention. A busy window
  before dispatch defers the launch. A co-tenancy breach during the audit is a sealed STOP.
- Verify the e1 audit environment, clean pinned harness, and published authority bytes at
  launch. Match the signing row and the independently accepted exact code commit. The
  review and the P10/P11 record cite that exact commit.
- Reuse G6 for terminal Y, the reachable Y(w) points, and every kept incumbent. The paired
  K = 10 seeds are `6700 + 10 i + k`, where `i = instance_seed − 6201` and `k = 1..10`.
  Use the exact pinned G2 `sigma_node` and the shared environment-specific cache. An
  invalid or failed seed is a §7.2 STOP. Preserve and seal the attempt. Review the complete
  audit seal and completion receipt before building the G7 table.

After independent acceptance and author signature, the coordinator publishes this text as
`d3a_audit_20261130.md` with `approved: true` and `signed_by` filled, and records the
signature in PLAN §10 as `R1-D3A-TERMINAL-AUDIT`. The row cites
`docs/r1/authorizations/d3a_audit_20261130.md`, its complete published SHA-256 and the
full audit code commit in backticks. The signed campaign authorization and frozen pre-declaration
remain the authority for the original campaign, analysis and scientific design.

[Signed campaign note](d3a_20261129.md) · [Frozen rev 7](D3_PREDECLARATION_DRAFT_20261129_R7.md) · [Independent review](../reviews/D3A_G6_AUDIT_LAUNCHER_REVIEW_20261130.md) · [P10/P11 record](../reports/d3a_terminal_audit_binding_20261130/P10_P11.txt) · [Operator runbook](../runbooks/D3A_TERMINAL_AUDIT_20261130.md)
