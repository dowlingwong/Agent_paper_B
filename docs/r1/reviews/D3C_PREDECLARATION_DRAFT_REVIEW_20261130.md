# Independent Tier E review of the D.3c drafts

Task `local/20261130-04`. Verdict **ACCEPTED** for the two unsigned drafts at
`cd9b90f6d65d2b80cb9d4b9c0026e6dd8457eff9` on base
`d0aa33e7814d3e223b41c9cf8860db0eb048c751`.

| Reviewed file | SHA-256 |
|---|---|
| `D3C_PREDECLARATION_DRAFT_20261130.md` | `588c7d6e19e2fd0e2e1e659a9d41851c1c4858b9a83751a8bd57cd8993d22b4a` |
| `D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md` | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |

R1 requested the 80-call feature horizon, accounting of reissued calls and
lost attempts, and explicit baseline and verification charges. R2 resolves
each item. The proposed denominator and call index retain the manager-call
semantics of `g5_features`. The draft discloses the move from a 20-call
training horizon and requires approval plus offline/live identity checks at
calls 20, 21, 79 and 80. It records one charged setup evaluation per shared
root and up to four worker charges per two-pair verify within each campaign.
Infrastructure records remain in resource accounting and outside admitted
campaign counts. The smoke also requires node-specific runtime and memory
preflights for CIFAR-10 and Breakout.

I checked the card, runbook §2C, R1-D3-ORDER, R1-STEP-ORDER, R1-NO-TIMEOUT,
R1-HOST-FREE, R1-CARD-SHARE, T1 feature and A5 decisions, the G.4b authorization,
the spec's G.5 instance and audit namespaces, and the scoping memo. The
three-node roster, four paired arms, descriptive contrasts, cost conditions,
and freeze and separate engineering and launch approvals agree. A local
arithmetic check found 36 instance, 360 audit, 5,760 verify, two smoke and
320 smoke verify seeds. All ten pairwise disjointness checks and comparisons
against 56 known bounds passed. The implementation still needs a check
against the complete current namespace inventory and actual node seed mapping
before signature. `git diff --check d0aa33e7..cd9b90f6` passed.

Both artifacts change documentation only. The review used static inputs and
synthetic seed arithmetic. Code implementation and suite checks, the G.5
completion and frozen artifacts, author approval of proposed choices,
engineering receipts and exact final pins remain downstream.
