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

- Closed 4 Dec 02:40: P11 C15 rehearsal confirmed → R1-G5-P11-C15-REHEARSAL; Forest Cover A → R1-G5-FORESTCOVER-EXCLUDED (T1 node set final: 7 main + Titanic); Paper C A/A A → R1-PAPERC-AA-REFERENCE-A (`055d2601`). Next author items: the T1 release entries in one batch (after C15 coverage review, tails amendment, package review); later the Paper C A/A launch note.

- Closed 4 Dec 21:30: author signed the T1 train/dev batch → amendment frozen + R1-G5-TAILS-PREREG-AMEND, R1-G5-T1-TRAINDEV-SEALED-READER, R1-T1-LABELS-UNSEAL (`3b6abfb0`); `release_row` verified on published main. Next author items: Paper C A/A launch note (after its preflight); later the T1 test release.

- Closed 5 Dec 18:15: T1 fix → Compute with an independent Claude reviewer (R1-T1-FIX-ROUTE); A/A launch signed (R1-PAPERC-AA-RESTORE-LAUNCH, note 73cb4434…, `96c50f3c`; `authorize()` passes on published main).

- Closed 5 Dec 22:40: T1 fix pins + C15 synthetic re-coverage confirmed → R1-G5-P11-C15-RECOVERAGE; Paper C paired forks A (preparation) → R1-PAPERC-E2-FORK-A (`5306bb45`; `authority.py` passes on published main).

- Closed 6 Dec 10:10: T1 divergent reading B (neg_inf, code route) → R1-T1-DIVERGENT-READING-B; Paper C fork launch signed → R1-PAPERC-E2-FORK-LAUNCH (note 93142c61…; `authorize()` passes on published main) (`8bc3669a`). Next author item: one signature for the T1 readings amendment + new pins + revised C15 spec.

- Closed 6 Dec 13:40: T1 readings amendment signed → R1-G5-S8-READINGS-AMENDMENT + R1-G5-P11-C15-NEG-INF (`4921c787`; amendment 6c7c2156; `authority.py` passes on published main).
- Closed 6 Dec 15:10: Paper C fork next A (design only, no collection) → R1-PAPERC-E2-FORK-NEXT-A (`f43b8e6b`).

- Closed 6 Dec 23:45: P.4 phase 2 / A5 signed → `trackp_p4_phase2_20261206.md` (a86a3398…) + R1-P4-PHASE2-A5-LAUNCH (`14c48b21`); Compute launches after `authorize` passes on Ada.

### Decision (7 Dec 00:10): the three Qwen4 development experiments — promote anything to the canonical plan?

All three are reviewed and merged (development evidence only). Total cost ≈ 14.1 GPU-h (Exp 1 0.25, Exp 2 0.16, Exp 3 13.64 held / 2.72 worker-active) plus ~1.7 M tokens.
1. **Teacher (Exp 1, `a951e25c`):** dev RPS (lower better) on the 124-row common set: task train-mean 0.0231 < Qwen4 0.0280 ≈ Kev-4B 0.0285 < Kev-0.8B 0.0410; 181 rows: train-mean 0.0213 < Kev-4B 0.0241 < Kev-0.8B 0.0367. No learned forecaster beats train mean. Qwen4 31 % invalid outputs (likely the ±0.001 sum rule vs two-decimal outputs). **Rec.: do not promote the Qwen4 teacher; keep train mean as the forecast reference.**
2. **Student (Exp 2):** distill − direct −0.0001 [−0.0007, 0.0005] over 3 seeds — null. **Rec.: keep direct SFT; no distillation in the mainline.**
3. **Proposer (Exp 3, `6650e18d`):** Qwen4 − Gemma 4 audited CIFAR-10 gain −0.053 (percentile [−0.103, −0.0015]; t p≈0.10, Wilcoxon p≈0.15; Gemma higher on 6/8, all 5 starts where both reached 20 runs). Qwen4: 88 % valid but 60/160 runs crashed; Gemma: 43 % valid (a repeated docstring-quote copying error looped in 3 call-capped campaigns), 14/146 crashed. **Rec.: keep Gemma 4 31B as the proposer; no switch to Qwen4.** Evidence is weak (8 seed replicates of one baseline).
**Overall recommendation: change nothing in the canonical plan; mark the runbook §2 Qwen4/Kev subsection complete with these results; optional dev follow-ups only (fix the teacher output contract; fix Gemma's quote-copy loop).**
Reply: `Qwen4 三个实验：按建议，不纳入主线，canonical plan 不改，runbook §2 标记完成` / or name what to promote or follow up.

Host owner items (not decisions): TASL-7 NVML mismatch — loaded kernel module 580.178.04 vs installed userspace 580.196.07 (package upgraded without a module reload); a reboot or `nvidia` module reload by the host owner fixes it; until then no GPU work on TASL-7. Ada root `/` at 98 % (38 G free).
