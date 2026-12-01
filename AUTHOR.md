# Waiting on the author — 28 Nov 2026, 00:10 CET (`main` `e437763f`). Resolved 27–28 Nov: R1-SCREEN-DEEPTHOUGHT2 (`0bb81e26`); R1-P4-E0-SAME-CODE-REFERENCE with the corrected hash and R1-MAC-WORKFLOW-APPROVAL with the four Mac documents (`15fe05b0`). Resolved 28 Nov: HTCondor — 759624/759625 removed after an Idle check with records kept, 760065 treated as withdrawn, P.4 stays on Ada (`compute/20261128-04`). Resolved 28 Nov: E0 repeatability A (R1-P4-E0-REPEATABILITY, `2e8d089a`); any criterion change returns with evidence. Resolved 28 Nov: P10 expansion A (R1-G5-TAILS-EXPANSION, `3013ddf0`). Resolved 28 Nov: E0 criterion A (R1-P4-E0-CRITERION, `f0e4809a`). Resolved 28 Nov: D.3 rev 5 A (R1-D3-REV5, `53f58881`); the rev 5 diff comes back for signature after review. Resolved 28 Nov: D.3 rev 5 signed and frozen (R1-D3-PREDECL-R5, `d25938ed`, sha256 `700d93ca…`). Resolved 28 Nov evening: G.5 launch A (R1-G5-LAUNCH-BASE), P.4 new signing key (R1-P4-SIGNING-KEY), D.3 rev 6 A (R1-D3-REV6, `d2f43bca`; the rev 6 diff comes back for signature). Resolved 28 Nov: D.3 rev 6 signed and frozen (R1-D3-PREDECL-R6, `c0089561`, sha256 `a3026628…`). Resolved 29 Nov: P.4 waits for the guard fix B (R1-P4-GUARD-FIX), D.3a run ID held until P9 (R1-D3A-RUNID-HOLD), `2838a80e`. Resolved 29 Nov: D.3a on Ada through rev 7 (R1-D3A-ADA, `5169a72c`). Resolved 29 Nov: D.3 rev 7 signed (R1-D3-PREDECL-R7) and the second P.4 check fix (R1-P4-GUARD-FIX-2); both published in the next freeze-free window (branch `coord-rev7-publish`). Resolved 29 Nov: D.3a P9 signed (R1-D3A-P9), E-INT design check (R1-PAPERC-EINT-DESIGN-CHECK), E-SYN approved (R1-PAPERC-ESYN-VERIFICATION-DEV), `76f7d605`. Resolved 30 Nov: E-INT cap check A (R1-PAPERC-EINT-CAP-CHECK, `287204154`).

Answered on 26 Nov: D1 (rows (f)(g), TIMEOUT A, the three additions) → published `95249de3`. D2 (this tmux session
coordinates; Codex does not push `main`; `canon/README.md` rule 1 stands, so no row is needed) → recorded. D3 (P.4 on Ada:
survey first, then a launcher outside HTCondor) → tasks `compute/20261126-01` and `local/20261126-06` unit 1 are in force.
D4 (start order) → see the agents row. **G.5 signed** ("签 G.5：S1–S14 按推荐…+ 推 main") → row R1-G5-SIGNATURE, `ef06a65c`.

| Item | Recommendation | The reply that decides | Blocks |
|---|---|---|---|
| Roles row: design agent; E-INT census choice (Codex commits on `main`, no PLAN row) | Defer until G.5 is signed; then one row for the roles (coordinator, writer, design, local, compute) and one for the census | — | Paper C; design-agent tasks |
| S9: how an expansion node joins the frozen eight-node split | Sheet due from the local worker (`local/20261126-04`) | — | The G.5 addendum for expansion nodes |
| Signatures to come | screening-measurement note; D.3 pre-declaration revision 4; P.4 phase-1 note (revised to R1-HOST-FREE) | — | D.3; P.4 |
| Paper B claim sheet §5 (writer, `a9a9f6bb`): readings of "A2 > A0" and "A3 or A5 > A2"; the rule-layer-only reading (2a); a statistical STOP of the gate has no reading (2b); title and abstract; theory in the main text; the detectable difference; two figures from other papers not yet checked against their PDFs (10) | Items 1, 2a, 8 are decided in D.3 pre-declaration revision 4, which you sign anyway (`local/20261126-16`). The coordinator brings the rest as one sheet when writer/20261126-01 is reviewed. Recommended title: "Which Control Decisions Pay? A Matched-Budget Decomposition of a Governed Autoresearch Loop" | — (sheet to come) | The manuscript's framing; nothing on the evidence path |

- Closed 30 Nov 03:25: SOUL minors adopted and published (`4facbb96`); E-INT stops at the calibration result (R1-PAPERC-30NOV-DECISIONS).

- Closed 30 Nov 10:20: Paper C (a)(b) signed with (b) route R1; published at `cf4ed93b` (R1-PAPERC-MEASURE-A-LAUNCH / -B-LAUNCH).

- 30 Nov 10:55: (a) STOP handled by R1-PAPERC-A-DT2 (retry on deepthought2, < 64 cores); the re-rendered note will cite that decision as its signature.

- Closed 30 Nov: D.3b sidecar Q1 = A, Q2 as recommended → R1-D3B-SIDECAR (`0b5b4b04d`).


- Closed 1 Dec: D.3a terminal-audit addendum signed → R1-D3A-TERMINAL-AUDIT (`02180f04`); Paper C (b) reissue approved and signed → second R1-PAPERC-MEASURE-B-LAUNCH row (`236528574`).

- For information, 1 Dec: **D.3a result published** (`12e35a74`): no rule-arm contrast is significant after Holm (details in STATE.md 07:30). Paper C (a) and (b) complete → R1-PAPERC-CORE memo in preparation (`local/20261201-01`).



- Closed 1 Dec 12:50: D.3a reading option B → R1-D3A-READING-B; Paper C core option 1 → R1-PAPERC-CORE-OPTION1 (`7ce54fc5`). Next author items will be: the Paper C E2 stage authorization (after `local/20261201-03` is reviewed), then the T1 release row after G.5.


- Closed 1 Dec 15:00: Paper C E2 stage option A → R1-PAPERC-E2-STAGE-A (`157888da3`); the pilot's signed launch authorization comes next (after `local/20261201-04`).



### Decision needed (1 Dec, blocks the G.5 → T1 release path): G.5 S13 lease omission — evidence disposition

Audit on `main` `dfd61335` (`docs/r1/reports/g5_s13_locks_20261201/RECORD.md`, review ACCEPTED WITH MINORS): **none of the 28 completed G.5 TASL-2 attempts (28 Nov 20:44Z – 1 Dec 15:29Z; all nodes so far incl. houseprice campaigns-wave2) held the two CPU-set leases** S13 requires; `gpu0.lock` was held by every attempt. Cause: a code gap — `g5_job.py` takes all three leases for addenda and the P11 scope but only `gpu0.lock` for main-run jobs, and the operator did not hold the CPU leases. What the leases protect against was checked: **our own G.5 attempts never overlapped** (serialized by `gpu0.lock`); **all four expansion G.1b jobs ended before the first G.5 attempt** (latest 27 Nov 18:16Z) — the case S13 was written for. Other users' processes on CPUs 0–7: **unknown** (no records); the cooperative leases never excluded other users anyway. Since 15:31:58Z an operator holder keeps both CPU leases for every further G.5 TASL-2 job (the signed procedure: "the operator holding by flock").
Options: (A) **admit all 28 attempts and houseprice wave-2, with the omission disclosed as a deviation** in the G.5 record and the paper (recommended: the leases' purpose — exclusion from our own and the expansion jobs — is shown met by the records; the remaining unknown (other users) is not something the leases could have prevented); (B) re-run all affected attempts with leases held (≈ 2.5 days of TASL time; no evidence that any result is affected); (C) re-run only the CPU node (houseprice) and admit the GPU nodes with disclosure. Going forward the operator holder covers every remaining G.5 TASL-2 job either way.
Reply: `G.5 S13 选 A：28 个已完成尝试和 houseprice wave-2 带披露偏差纳入，后续由操作员持锁`

### Decision needed (1 Dec): G.5 node 8 P10 tail declaration (pre-E5, G5-ARPEND A)

Basis `docs/r1/reports/g5_ar_20261201/AR_P10_BASIS_20261201.md` on `main` `2bece5e3` (tier E ACCEPTED). On 30 joint-seed pairs per edit the paired G2 values are +3.64, +0.51, −0.53, +0.44 — one edit above 3, the same pattern you declared Gaussian for houseprice (+6.01) and ETTh1 (+3.63); MetaMaze (two edits above 3) got Student-t ν = 5. Options: (A) **Gaussian** (recommended: consistent with your earlier declarations for one elevated edit); (B) Student-t ν = 5. Either uses existing code, no new G.1b run. After your reply Local binds it into the G5-ARPEND A completion record, review, I publish, Compute re-runs `check-ar-record` and launches node 8 (with the operator holding the S13 leases). Reply: `签 G.5 AR P10 A（Gaussian）`

### Decision needed (1 Dec): sign the Paper C E2 relevance pilot launch authorization

Note `docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_AUTHORIZATION_DRAFT_20261201.md` (code `d7d1d021`, spec `4d484fc6…`, tier E ACCEPTED), Compute's binding receipt PASS (no note change needed; `2bece5e3`). Scope exactly as R1-PAPERC-E2-STAGE-A: 60 `digits_mlp` roots, SPT-1 at h = 0, ≤ 4,800 manager calls, ≤ 13,860 CPU executions (enforced in code); worker on deepthought2, proposer `gemma4_31b` (thinking off) on Ada card 2 via route R1 (Mac two-hop); Paper B priority. On signature I publish it as `paperc_digits_e2_pilot_20261201.md` with the row R1-PAPERC-E2-PILOT-LAUNCH (the runner checks both) and Compute launches when card 2 and deepthought2 are free of Paper B need. Recommendation: sign — small, capped, and it decides whether the digits path is worth more. Reply: `签 Paper C E2 相关性试点`
