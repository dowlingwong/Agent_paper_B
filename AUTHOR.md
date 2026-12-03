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






- Closed 1 Dec 19:45: G.5 S13 option A → R1-G5-S13-DISPOSITION; AR P10 Gaussian → R1-G5-TAILS-AR (`1b2ec61b`); Paper C E2 pilot signed → R1-PAPERC-E2-PILOT-LAUNCH (`88ff2ec0`).



- Closed 2 Dec 02:15: Paper C E2 reissue option A → R1-PAPERC-E2-REISSUE-A (`2874868c`); next author item will be the exact a02 launch note after hardening, review and preflight. Next Paper B item: the T1 train/dev release entries, sent together when the conditions in `local/20261202-01` are met.



- Closed 2 Dec 09:25: G.5 node 8 excluded by its STOP; the earlier audit-value exposure recorded → R1-G5-NODE8-EXCLUDED (`3dd32543`).


- Closed 2 Dec 15:35: Paper C E2 a02 signed → R1-PAPERC-E2-PILOT-REISSUE-LAUNCH (`4182b11f3`).



- Closed 2 Dec 18:05: Paper C E2 option B → R1-PAPERC-E2-ROUTE-KEY-B (`56de2694`).


- Closed 2 Dec 21:00: E2 a03 runs entirely on deepthought2 → R1-PAPERC-E2-A03-DEEPTHOUGHT2 (`3db387b7`); no key install needed. The a03 launch note will come for your signature (the branch's no-signature pre-approval is not adopted unless you confirm it).



- Closed 3 Dec 14:00: signed E2 a03 → R1-PAPERC-E2-A03-LAUNCH; MetaMaze A → R1-G5-METAMAZE-EXCLUDED (`e62be027`).

### Decision needed (3 Dec 17:55): G.5 addendum 4 Forest Cover — timing STOP (the last G.5 node)

Forest Cover `campaigns-wave1` (the only attempt) ended with the same protocol **timing STOP** as MetaMaze (run median above the R1-G1B-TIMEOUT basis; "the author decides"). Sealed; no audits ran, so no audit value exists. Campaign counts (metadata): 80 calls, 50 ran, 13 kept, 6 timed out, 28 refused, 0 invalid. Review ACCEPTED; record merged `6e2aa020`. Forest Cover is a 1GC task (separate descriptive lane, not arm training or the gate). With this, **G.5 has finished**: T1 label set = 7 main nodes + Titanic.
Options: (A) exclude from the T1 release / 1GC reporting by its STOP, as for MetaMaze; (B) re-base its timeout and rerun (a signed amendment and about a day of TASL-2 time; T1 would wait); (C) A now, rerun later outside this release. Recommendation: **A** — same as MetaMaze; T1 release preparation can then close.
Reply: `G.5 Forest Cover 选 A：按 STOP 排除`

### Decision needed (3 Dec 19:00): Paper C A/A restore — reference scope

Preparing the A/A restore check found that a03 kept **no pre-decision snapshots** (its durable-charge runner disabled the snapshot hook), so an exact live-reference A/A comparison cannot be built from a03; restore is unevaluated (0 references, 0 replays). Reviewed and merged `456ecbc3` (tier E ACCEPTED). Options: (A) run **12 fixed fresh reference roots and up to 12 restores** (proposed hard ceiling 1,920 manager calls and 492 CPU executions; defer if references fall short), keeping the 12/12 bitwise criterion — Local then completes the adapter and exact bindings with review, Compute checks a Paper B-safe window and an inert preflight, and the exact launch note comes to you to sign; (B) defer the restore check (Paper C stops at the a03 relevance pass for now). Recommendation: **A** — small, keeps the feasibility path open, and runs only in Paper B-safe windows.
Reply: `Paper C A/A 选 A：12 个新参考根 + 至多 12 次恢复，上限 1,920 次调用 / 492 次 CPU` / `Paper C A/A 选 B：暂缓`

### Confirm (3 Dec 19:30): how P11 C15 is shown before T1 assembly and release

R1-G5-P11 (your 27 Nov row) requires C15's assembly and release parts to be "shown before their first use"; Compute stopped because no row says how, and the T1 release now waits only on this, the tails amendment and the exact-package review. Proposed reading: C15 is shown by (1) running the exact candidate assembly and release code on **synthetic fixtures** (including refusal to assemble node 8, MetaMaze, ETTh1 and refusal to release test/evaluation data) and (2) **label-free checks on the real final roster** (seal receipts, split assignments, law/routing metadata) — no label, test or evaluation value opened, proven by code inspection and a canary, with tier-E review of the spec before anything runs. The spec is now tier-E ACCEPTED and on `main` `cdeb0bcb` (`docs/r1/proposals/g5_p11_c15_20261203/SPEC.md`); it runs only after your confirmation row, and its execution record gets a separate review. Recommendation: confirm.
Reply: `确认 P11 C15 按合成数据 + 无标签检查演练，规格审阅通过后由 Compute 执行`
