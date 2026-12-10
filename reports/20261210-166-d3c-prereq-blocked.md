# Compute 20261210-166 — D.3c engineering smoke prerequisite check: BLOCKED (no run, no lease)

**for: coordinator**

**Task ID.** `compute/20261210-02` — P1 D.3c code-diff sidecar engineering smoke
(runbook §2 on `main 76533ec88`; smoke spec
`docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`).

**Base.** `origin/main` `76533ec8866f54e401b30939d6b1781aa793debd`; queue
`origin/coord/coordinator` `926be7e6473fd76a2779c638fe0d561943cecf63`
("diagnostics inventory accepted; P1/P2 card with conditions").
**Report parent.** `origin/coord/compute`
`37b0284848d19dd00727c0dd4e907d30cdbb8edc` (report 164).

**Deliverable branch.** `compute-20261210-02-d3c-prereq` @
`5c5763d2d6327f4206f727fe3481690a8b99c537`, one docs-only commit adding
`docs/r1/reports/d3c_smoke_prereq_20261210/RECORD.md`.

## Result (five lines)

- **BLOCKED at the prerequisite check. No smoke was implemented or started; no
  host, GPU, CPU set, lease, label, test partition or evaluation value was
  touched.**
- **Two prerequisites pass:** the G.5 T1 train/dev release contains
  `mlgym_fmnist` (703 rows, 487 train / 216 dev), and the author-confirmed
  arms-frozen record covers A3 and the full A5 family.
- **Six prerequisites are missing or pending:** the D.3c pre-declaration pins
  and signature; the reviewed C1–C9 code-diff closed-loop units; the fixed
  acceptance fixture; the code-diff sidecar identity; the seed-namespace check
  against the complete registry; and the reviewed engineering-scope
  authorization. Owners are Local/Design, the coordinator and the author; the
  Compute parts (C5 runner, C6 audit adapter, C8 sidecar placement) cannot start
  until their interfaces and pins exist.
- **Host capacity was observed, not reserved:** at `2026-12-10T01:18Z` TASL-7
  GPU 0 was at 48 MiB / 24,564 MiB and 0 %; TASL-2 GPU 0 was at 353 MiB and
  0 %. A fresh read at report time matches (TASL-7 48 MiB, TASL-2 353 MiB).
  No lease was taken because the reviewed code and signed scope do not exist.
- **No STOP of a signed note and no resource charge.** The task stays pending;
  it is not reported as finished.

## Missing prerequisites and owners

| Item | Owner | Status |
|---|---|---|
| D.3c pre-declaration pins and signature (`arms_frozen_record_sha256`, `g5_completion_and_cross_host_receipts`, `paper_and_harness_pins`, `analysis_sha256`, `smoke_receipt_sha256`, `signed_by`) | Local/Design fills; coordinator publishes; author signs the separate engineering authorization | **PENDING** — the draft on `main` still has `<pending>` in all six fields (`588c7d6e…`). |
| Reviewed code-diff closed-loop units C1–C9 from the scoping memo §2 (controller hook, budget/call cap, diff rule layer, online T1 featurizer, D.3c runner, Y audit, outcome/analysis, A5 sidecar placement, seed namespace) | Local/Design, with Compute for C5/C6/C8 after the interfaces exist; each unit needs its own tier-E review | **MISSING** — no D.3c implementation or runner branch exists on `origin`; `origin/main` has only the memo, the draft, the smoke spec and the review. |
| Fixed fixture for smoke acceptance check 1 (parse / apply / no-op / duplicate / E1 / verify / E2) | Local | **MISSING** — part of C1/C3. |
| Code-diff sidecar adapter/head/calibration digests | Local/Compute | **MISSING** — the D.3b sidecar client is a different interface; §13 item 16 remains open. |
| Seed-namespace check against the complete current registry and actual node mapping | Local/Design | **MISSING/PENDING** — the tier-E review requires it before signature. |
| Reviewed engineering-scope authorization for the smoke | Coordinator/Author | **MISSING** — production and smoke each need their own approved scope. |
| TASL-7 / TASL-2 capacity and lease path | Compute | **OBSERVED IDLE, NOT RESERVED** — no reviewed launcher exists to lease for. |

## Required hashes

| Item | SHA-256 |
|---|---|
| Deliverable branch tip | `5c5763d2d6327f4206f727fe3481690a8b99c537` |
| `docs/r1/reports/d3c_smoke_prereq_20261210/RECORD.md` | `4a056fc9d62fa3677a6eb001b82e82537dba99fe726412ff2f247536c1ab3b97` |
| D.3c pre-declaration draft | `588c7d6e19e2fd0e2e1e659a9d41851c1c4858b9a83751a8bd57cd8993d22b4a` |
| D.3c smoke spec | `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9` |
| Arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |

## Tests and checks

- Docs-only branch: `git diff --stat 76533ec88..5c5763d2d` is one file,
  39 insertions; no code, test, pin, note, sealed path or host state changed.
- Read-only prerequisite search on `origin/main` and on all `origin` refs:
  no D3c controller/runner/audit/outcome unit exists; no D3c branch other than
  the memo, the pre-declaration draft and this check.
- Read-only host snapshots only (TASL-7 and TASL-2 `nvidia-smi`); no lease, no
  job, no fixture run, no test label read.
- No independent review is claimed for this docs-only prerequisite record; the
  engineering units it says are missing will each carry their own tier-E review.

## Review verdict

Not applicable to this record (no code, no evidence run). The prereq check is a
dependency report, not a scientific STOP.

## What happens next

1. **Coordinator** routes C1–C4/C7/C9 and the fixture to Local/Design, brings
   the Q1–Q8 design choices and the smoke-scale authorization to the author,
   and keeps Compute's C5/C6/C8 behind the reviewed interfaces.
2. **Compute** re-runs the prerequisite check at the then-published main when
   the card names reviewed code commits, the approved smoke authorization, the
   exact smoke seeds and the TASL placement. Only then does it take the TASL
   leases and run the eight-campaign smoke in a fresh attempt directory.
3. **Gemma attempt 3** is queued after HPO-REF prep and this smoke (runbook §2);
   it is not ready while this smoke is blocked and needs its own reviewed card
   and preflight.

**Decided alone:** stopped at the prerequisite check and spent no host time on a
unit whose reviewed inputs and author scope do not exist. This is a dependency
block, not a scientific STOP.
