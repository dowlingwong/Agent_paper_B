# 16 Dec 2026 — after the restart (current section; older entries below are history)

1. **TASL-2 is offline since about 05:28Z on 15 Dec (SSH and ping fail). Ada is reached through it, so Ada is unreachable too.** Only you (or the lab) can check the machine. Not blocking the first round; it limits §4A capacity
   and hides the calibrated A5 development vectors stored on Ada.
2. Nothing else waits for you. A spending or cap request for §4A will come only with Science's design and Compute's cost table.

# Waiting on the author — 28 Nov 2026, 00:10 CET (`main` `e437763f`). Resolved 27–28 Nov: R1-SCREEN-DEEPTHOUGHT2 (`0bb81e26`); R1-P4-E0-SAME-CODE-REFERENCE with the corrected hash and R1-MAC-WORKFLOW-APPROVAL with the four Mac documents (`15fe05b0`). Resolved 28 Nov: HTCondor — 759624/759625 removed after an Idle check with records kept, 760065 treated as withdrawn, P.4 stays on Ada (`compute/20261128-04`). Resolved 28 Nov: E0 repeatability A (R1-P4-E0-REPEATABILITY, `2e8d089a`); any criterion change returns with evidence. Resolved 28 Nov: P10 expansion A (R1-G5-TAILS-EXPANSION, `3013ddf0`). Resolved 28 Nov: E0 criterion A (R1-P4-E0-CRITERION, `f0e4809a`). Resolved 28 Nov: D.3 rev 5 A (R1-D3-REV5, `53f58881`); the rev 5 diff comes back for signature after review. Resolved 28 Nov: D.3 rev 5 signed and frozen (R1-D3-PREDECL-R5, `d25938ed`, sha256 `700d93ca…`). Resolved 28 Nov evening: G.5 launch A (R1-G5-LAUNCH-BASE), P.4 new signing key (R1-P4-SIGNING-KEY), D.3 rev 6 A (R1-D3-REV6, `d2f43bca`; the rev 6 diff comes back for signature). Resolved 28 Nov: D.3 rev 6 signed and frozen (R1-D3-PREDECL-R6, `c0089561`, sha256 `a3026628…`). Resolved 29 Nov: P.4 waits for the guard fix B (R1-P4-GUARD-FIX), D.3a run ID held until P9 (R1-D3A-RUNID-HOLD), `2838a80e`. Resolved 29 Nov: D.3a on Ada through rev 7 (R1-D3A-ADA, `5169a72c`). Resolved 29 Nov: D.3 rev 7 signed (R1-D3-PREDECL-R7) and the second P.4 check fix (R1-P4-GUARD-FIX-2); both published in the next freeze-free window (branch `coord-rev7-publish`). Resolved 29 Nov: D.3a P9 signed (R1-D3A-P9), E-INT design check (R1-PAPERC-EINT-DESIGN-CHECK), E-SYN approved (R1-PAPERC-ESYN-VERIFICATION-DEV), `76f7d605`. Resolved 30 Nov: E-INT cap check A (R1-PAPERC-EINT-CAP-CHECK, `287204154`).

## 13 Dec 2026, 11:05 — Local stopped — Step-5 budget pool exhausted — CLOSED 13 Dec: author "local 换成chatGPT 6.3astra medium, 让它接管然后继续后面的运行" → R1-LOCAL-RUNTIME-ASTRA (main 99abe5f2); Local restarted on Codex gpt-6.3-astra medium (ChatGPT sign-in; no key file read)

Local's relay returned `402 Budget pool quota has been exhausted` six times in a row at 10:59 (today's Step-5 spend 589.82 CNY); the launcher
stopped Local (pane dead, status 1). Not restarted (it would fail again). Blocked: local/20261213-13 (gate T1 δ_n fix, needed for option A of
the gate ruling), -14 (C1 rebind row), -12 (Local's batch-integration half, mid full-suite). No model is substituted without you.
Options: **A (recommended)** top up / switch the Step-5 budget pool, then the coordinator restarts Local on Step-5. **B** while the pool is
empty, run Local temporarily on GPT-6.3 Astra (Codex CLI, high) — same cards, same review rules — and return to Step-5 when topped up.
Proposed reply (NOT yet given by the author): `Step-5 预算池我已充值，重启 Local`
Alternative (NOT yet given): `Step-5 额度未恢复前，Local 临时改用 GPT-6.3 Astra（Codex，high）继续同样的卡片，恢复后切回`

## 13 Dec 2026, 11:20 — confirm the end of the gate ruling — CLOSED 13 Dec: confirmed → R1-GATE-STEP5-ATTEMPT-2 (PLAN 13 Dec (d))
Your ruling text ends after "经 tier-E 审阅后，". The fix (local/20261213-13) and its tier-E review proceed now; before the card is issued,
please confirm the remainder.
Proposed reply (NOT yet given by the author): `确认：经 tier-E 审阅后，按原单读规则重新执行一次 step 5 及后续捕获；再有任何拒绝即停`

## 13 Dec 2026, 10:20 — primary gate read STOPPED at step 5 — RULED 13 Dec (option A, text ends after "经 tier-E 审阅后，") → R1-GATE-STEP5-ATTEMPT-1-RULING (main 99abe5f2). ending confirmed → R1-GATE-STEP5-ATTEMPT-2

Compute 5475a29f (compute-20261213-08): preflight all PASS (checkout 40f1ad9f, pins, NumPy 2.4.4, receipts 5cdc1989/ac08fce0/18f2fb90,
guarded G.5 copy, exclusive ATTEMPT.json). Step 5 `stage_inputs` refused: `no positive δ_n for mlab_cifar10`. Cause (procedure defect, not a
data issue): the plan template passes a noise table that covers only T0; the T1 δ_n pinned in the arms-frozen record (G.1b summaries) is never
loaded on the executed path; both reviews missed it because the tests supplied T1 noise by hand. The refusal condition depends only on that
noise mapping, not on any test value. However `release.builder_source` had already opened the sweep2 and g5 test blocks in memory before the
refusal. Nothing was printed, written, hashed into a report or committed; no step-5 export, no capture, no push; scene and ATTEMPT.json preserved.
The single-read rule says a second invocation is a second read unless you rule otherwise.
Options: **A (recommended)** — rule the refused invocation a procedure defect with no result-bearing output; allow ONE corrected step-5
invocation after a reviewed fix that loads the pinned T1 δ_n and checks every refusable input before any partition opens (fix prepared now as
local/20261213-13, then tier-E review); record the deviation in PLAN; everything else unchanged (one host, one checkout, single captures,
hash-only publication, any further refusal = STOP). **B** — no second invocation: the preregistered primary gate is recorded as not run
(STOP), the paper reports the gate as unavailable.
Proposed reply (NOT yet given by the author): `裁定 gate step-5 拒绝：该次调用为程序缺陷（模板未载入已钉的 T1 δ_n），在任何输出前被拒，未打印、写入或提交任何值，拒绝条件与测试值无关；作为偏差写入 PLAN；允许在修复（载入 arms-frozen 记录中钉住的 G.1b 汇总 T1 δ_n，且所有不依赖测试值的检查先于打开任何分区）经 tier-E 审阅后，按原单读规则重新执行一次 step 5 及后续捕获；再有任何拒绝即停`
Alternative (NOT yet given): `gate 不再调用：主门槛按 STOP 记录为未运行`

## 13 Dec 2026 — open author items at takeover (coordinator b0c505ad)

**CLOSED ~12:05 13 Dec:** items 2 (D.3c smoke), 4 (title), 5 (budget costing), 6 (Paper C Q2 dev export) and 7 (ablation) — author: "五项都按推荐批，tasl7现在空闲了。把计算资源都用起来" → PLAN §10 13 Dec (e) (main 9ba9d52de).

Genuinely open, in priority order (older 8–9 Dec entries below are kept for the record; most were overtaken by later signed rows):
1. ~~Ruling on release attempt 2~~ — CLOSED 13 Dec (author's words quoted in PLAN §10 13 Dec (a); main bad5a811; hold lifted; planning revision published 66cd5088). Was critical path: main stays held, the gate read and the planning
   publication wait for it. Recommendation unchanged: rule the refused sweep2 call an out-of-scope misinvocation, accept the sweep2/g5
   receipts, record both deviations in PLAN, and pre-authorize hash-only pushes of the gate artifacts. Proposed reply (NOT yet given by the
   author): see that entry.
2. **D.3c engineering-smoke signature — READY (engineering only; no evidence).** Combined coordinator tier-E review 90b3197e with diff checks
   e06a6d6f (X1, X2) and the X3 acceptance: final draft `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` on
   `coord-20261213-d3c-smoke-draft-final` 3d008a85, sha256 62a9431d22822b35f8d986d7b608dcc025746f45baa2571851920bbe0ce3c657 (coordinator
   re-hashed). Scope: FashionMNIST, 2 starts × A0/A2/A3/A5 = 8 campaigns, W=20, ≤80 calls each, seeds 79001/79002, verify seeds 79201–79520,
   counted_in_w / per_call, Q6(a) max_foreign_processes=0, 6.2 GPU-h reporting threshold only; paper_commit 8d7b1a3e, harness 100dd560,
   driver d3c_smoke.py d44cb10f at 3388f747; final-fixture receipt and matched full suite regenerated at the launch commit before launch.
   Signing changes only approved/signed_by/signed_utc; the coordinator fills the launch addendum, merges the reviewed driver units with the
   signed copy and a PLAN row in one push, then issues the Compute launch card. A smoke result is never evidence of an effect.
   Proposed reply (NOT yet given by the author): `签 D.3c 工程 smoke：按最终草案 D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md（sha256 62a9431d22822b35f8d986d7b608dcc025746f45baa2571851920bbe0ce3c657）批准 8 个工程 campaign，仅改签署三字段；协调者填写启动附录，把审过的驱动单元、签署件与 PLAN 行一次推 main，启动前在启动提交上重生成 fixture 收据并跑匹配全量测试；结果仅作工程验证，不作效应证据`
3. Low priority, unchanged: Gemma context pilot (8 Dec entry) — runbook §8 keeps it behind the D.3c smoke.
4. **Paper B title (not urgent; decide before submission).** The plan says to switch to "From Proposal Forecasts to Audited Search
   Outcomes" if the intervention cannot isolate edit information; today it cannot (0/5 Holm; the information ablation is still in design).
   Recommendation: keep "When Does Better Prediction Improve Automated Research?" as the working title and decide when the §4A ablation
   result exists. Proposed reply (NOT yet given by the author): `标题暂用 When Does Better Prediction Improve Automated Research?，信息消融结果出来后再定`
5. **Budget-scaling design (W = 5/10/20/40) — pilot costing only (not urgent).** v1.1 (8ad82a02) passed the fresh review with minors
   (77d052a4): staged plan — external pilot 56 roots (F and S at W = 5/40, 224 campaigns) → stage 1 sized by the pilot (≤ 560 roots), M
   secondary and only with donor support, 20% call-cap flag, defer if the pilot says n > 560 (≈ 38% of central pilots). Central power at
   560 roots: 0.65 at effect 0.20, 0.94 at 0.30 (0.30 is not supported by released data). Pilot ceiling must be 65 GPU-h all-in (worst
   case ≈ 60 h; expected 15–20 h); writer/20261213-09 aligns the text. This reserves nothing and authorizes no collection.
   Proposed reply (NOT yet given by the author): `预算扩展设计 v1.1 七项按建议，仅用于试点成本核算，第 7 项试点上限 65 GPU 小时（含全部开销）；不预留资源，不授权采集、受保护读取、重试、发布或改动 D.3`
6. **Paper C Q2 — development export and desk freeze (not urgent; Level 2 to be safe).** UPDATE: v2 (writer-20261213-08-paperc-q2-v2 21f2f1cb) re-check 86963992 ACCEPTED for this option only; a STOP is the likely freeze outcome (disclosed); fresh collection stays deferred. Review b9da45a3: the revised Q2 design is not
   ready for any fresh stage (the ≥8-changed gate is passed by a trivial always-keep rule; the planned interval under-covers) — "defer
   collection" stands; desk fixes carded (writer/20261213-08). The next real step needs the per-root summaries of the 24 existing
   development roots s54072–s54095 (already-collected development forks, no test data) to freeze the rules on development only.
   Recommendation: approve the read-only export + development-only desk freeze; no fresh cohort.
   Proposed reply (NOT yet given by the author): `批准 Paper C Q2 开发期只读导出：s54072–s54095 共 24 个开发根的逐根汇总，经审阅后只在开发数据上桌面冻结 a1/aI/aK/aD；要求后期动作表、后期资格重算与留一稳定性，a1 在后期根上等同 always-keep 即停止；改用 Student-t 或对称 bootstrap-t 并对完整检验序列（含分支丢失）定样本量后再审；不新建 fresh cohort、不启动、不预留资源，不改 Q1/RL`
7. **Information ablation (§4A) — development inventory and post-hoc records (not urgent).** Design v1.1 750bb50a accepted by fresh review
   (19ffb744): Full / shuffled / task-mean / history-only / task-collapsed Kev + a frozen CPU context-only control, ≥2-start cells primary;
   everything frozen before any count. Three small approvals: (1) metadata inventory only — CPU, ≤ 1 CPU-hour, no GPU, no scoring;
   (2) record the eight A5−LADDER intervals as post hoc, descriptive, unadjusted (pooled −0.006 [−0.187, +0.177]), no new family or
   equivalence claim; (3) add post-hoc run-matched Y(w), rule-skip, duplicate and calls-per-run counts to the D.3 appendix, pacing attribution
   left open. Recommendation: approve all three.
   Proposed reply (NOT yet given by the author): `信息消融三项按建议：只批准 §1 元数据清点（CPU、≤1 CPU 小时、无 GPU、不打分，计数前冻结匹配规则与上下文模型）；八个 A5−LADDER 区间作为事后、描述性、未校正记录（合并 −0.006 [−0.187, +0.177]），不新增检验族、不作等价结论；D.3 附录加入事后的 run 对齐 Y(w)、跳过、重复和每 run 调用数，节奏归因待 live F 对 M 比较`
8. **C1 chain rebind — CLOSED 13 Dec: signed → R1-C1-CHAIN-REBIND (main 473b203c6; row sha256 820cf9fd verified after insertion); C1 dispatch card compute/20261213-09 issued.** (was: READY TO SIGN, option A). Label-free check PASS at the rebind pin 63824c96 (576/576
   campaigns, 10,011 proposals, 963 kept; receipt chain_check.json 0915d386…). Tier-E review 20694d3e: evidence sound; only release.py
   (identical to the code that wrote the test partitions, checks added only) and audit.py (off the C1 path) differ; dataset.py restored to the
   signed builder bytes. The final row is review §6 of `review-20261213-c1-rebind-claude` (row text sha256 820cf9fda7b347e88ca3b1f55aa3481ac96bd6001798bc181402fe55cb91e79e,
   coordinator re-hashed). It scopes the plan's unchanged-dependency rule to the C1 checkout only (main stays ineligible for C1), keeps
   per-campaign eligibility, requires a values-free release_row/check_prerequisite_proof dry run before dispatch, and computes C1 rates
   once at the pin with no retry or alternate denominator. Note: the side branch is never merged into main.
   Proposed reply (NOT yet given by the author): `签 R1-C1-CHAIN-REBIND：按审阅 20694d3e §6 的行文（sha256 820cf9fda7b347e88ca3b1f55aa3481ac96bd6001798bc181402fe55cb91e79e）原文写入 PLAN 并推 main；C1 只在 63824c96 检出、用 attempt-02 收据计算一次，派发前须通过不读值的 dry run，侧分支不并入 main`
9. **Remote storage — items only you can classify (not urgent).** The SCRATCH clearance (main, SCRATCH_CLEARANCE.md) holds: two undocumented
   4 Dec offloads (42.77 GB + 2.26 GB) and pre-R1 / other-paper directories (`hf_cache`, `/ceph/dwong/work`, `dev_software`). They may belong to
   Paper A or other work. Recommendation: keep them until you say what they are.
   Proposed reply (NOT yet given by the author): `远端那几个 4 Dec 转储和 hf_cache、/ceph/dwong/work、dev_software 先保留，等我确认用途`
Information: the Local relay labelled `step-5` returned an upstream name `MaaS_GP_6.2_astra_20261117_OFF` in two errors on 11 Dec
(STATE 08:45/10:45). Local is configured for `step-5` at the author-selected endpoint; the served model identity is the relay's label.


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

- Closed 7 Dec 00:40: Qwen4 three experiments — author: "按建议，不纳入主线，canonical plan 不改". No promotion (teacher, distillation, proposer); summary on main `bb65b23d`. The author is revising the canonical plan and runbook with the Mac design agent (small corrections); the coordinator does not edit those files and merges the author's branch through the normal route when offered.

- Closed 7 Dec 14:00: P.4 phase 2 retry disposition ratified by the author ("追认， P.4 phase 2 重试：按建议，修驱动后用新 attempt 重跑 7 个停下的格子") → R1-P4-PHASE2-RETRY-A (`b9a8c612`); the seven attempt-02 cells are valid; the select/calibrate hold is released.

No author decisions open.

Host owner items (not decisions): TASL-7 NVML fixed — rebooted 7 Dec ~09:45 CET, kernel module and userspace both 580.196.07, nvidia-smi works. Ada root `/` at 98 % (35 G free of 1.8 T; shared system disk; our account zli538 uses 58 G in /home, mostly miniconda3 33 G and .cache 8 G; our data are on /data1, 406 G).

### Gemma context pilot after the attempt-2 STOP (8 Dec; low priority, not on the D.3b path)
Attempt 2 stopped at `corrected/33210104` after 6/16 cells (3/8 pairs), no paired result. Cause: the coordinator-dispatched D.3b rehearsal
started llama-server without GPU pinning and touched the Gemma worker card. The PROTOCOL's single infrastructure retry is used.
- Recommended — Proposed reply (NOT yet given by the author): `Gemma 试点：先收尾，记为未完成，D.3b 之后再议`
- Alternative — Proposed reply (NOT yet given by the author): `Gemma 试点：批准第 3 次尝试，等 D.3b 启动后在空闲卡上重跑，GPU 隔离检查必须先过`
- **Closed 8 Dec** — author: "Gemma 第二次尝试按 GPU 干扰中断收尾，保留已完成的 3/8 对，第三次等 D.3b 出结果后再议。D.3b 继续第一优先。请先查清 Kev-4B 的 0.004279 复算偏差，保持 0.001 上限；并行修好运行环境，实测确认 GPU 隔离和逐调用 token 记录。复算通过后，更新最早启动时间，把下一条需要我签字的内容发来。"

### A5 (Kev-4B) dev replay deviation — advance decision on the fallback (8 Dec)
Status: the sealed phase-2 A5 dev logits were very likely produced by the frozen checkpoint with different GPU kernel configs; the next legs
try to force a config that reproduces them exactly (if so, nothing is needed from the author). If no config reproduces them:
- Recommended — Proposed reply (NOT yet given by the author): `A5：若锁定配置复现不了封存 logits，同意用冻结检查点 868413fa 和冻结温度 1.0392511862253513 在锁定内核下重新生成 A5 dev 参照（不重拟合、不重选），记录 0.004279 差异并做 dev 选择/校准披露核对，0.001 上限对新参照不变`
- Alternative — Proposed reply (NOT yet given by the author): `A5：只认封存的第二阶段参照；复现不了之前 A5 预测和冻结继续挂起`

### R1-D3B-ENV — D.3b campaign environment (8 Dec; on the D.3b critical path; rev 7 §6 / §13 item 13)
Reviewed: `D3B_ENV_AND_PREP_CLAUDE_RECHECK_20261208.md` (72b9a7a4), `D3B_STAGE_B_LAUNCH_CLAUDE_RECHECK_20261208.md` (f8c2799e, ACCEPTED @ 5c5ef7e8).
Decision text (recorded verbatim in PLAN §10 on signature):
> R1-D3B-ENV: For D.3b only, under rev 7 §6 and §13 item 13, I approve adding to the rev 7 §2 Ada campaign environment a separate overlay directory, placed after the audit shim on the campaign PYTHONPATH and installed with uv pip install --target <new overlay dir> --no-deps --require-hashes --only-binary :all: from lock d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06 (requirements.in 6a6a69e5e74676f005acdec4d714c53e80cff18dee698fc00ab71d8c4184c805), containing exactly transformers 5.19.0, tokenizers 0.23.3, huggingface-hub 2.2.0, safetensors 0.8.0, lightgbm 4.7.0, narwhals 2.29.0, filelock 4.2.4 and tqdm 4.67.3; the venv /data1/zli538/paperb_d3a_20261129/venv stays unmodified (freeze 4dea727f9797d727a09f59cec07f199a0c2324afad9c25de76a0a8871c9930f6), the interpreter stays 89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a (Python 3.11.12) and the shim stays b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804, first on PYTHONPATH. I accept as differences from D.3a: proposer port 8095 → 18087; the A5 sidecar on 18088 in the P.4 interpreter /data1/zli538/paperb_p4_20261127/venv/bin/python (sha256 8a652c48c5e74e4d635e9d8d37bb075dab25c336c6b14223b7eb2e3be52171e9, Python 3.12.10, torch 2.6.0+cu124, transformers 5.19.0); A3 inference under Python 3.11.12 against its fit under 3.13.15, on train/dev receipt 7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc (frozen booster 0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3, calibration dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8; 3,355 train/dev rows scored with the feature tables loaded in full as in the A3 fit, no labels read; max abs diff 1.11e-16, 0 rows > 1e-12); the overlay being visible to worker processes; and the listed D.3b-gated paper-code differences since 421559da. D.3a's CPU set 64–79, cpus-64-79.lock and no thread overrides are unchanged. The installed-environment receipt (r1_d3b_campaign_environment/v1: overlay tree SHA-256, unchanged venv freeze, module origins, six offline tokenizers, A3 receipt 7a97751e…) is to be bound in the D.3b note before the same-job smoke.
- Recommended — Proposed reply (NOT yet given by the author): `签 R1-D3B-ENV：按审阅文本批准 D.3b 环境 overlay（lock d0c16787）+ 推 main`
- Alternative — Proposed reply (NOT yet given by the author): `R1-D3B-ENV 暂缓：先改用其他环境方案`

### A5 predict-only (P.4 phase-2 addendum) — signature (8 Dec; on the freeze → D.3b critical path)
Package on main `6c11a03a`: draft `docs/r1/authorizations/TRACKP_P4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261208.md`, PROTOCOL/INPUTS under
`docs/r1/proposals/trackp_p4_predict_only_20261208/`; reviews: `P4_A5_PREDICT_ONLY_*CLAUDE*` (ee414a9b → 617017c1 → 28fc6676), kernel pins,
capture bind, `P4_A5_PREDICT_ONLY_SIGNATURE_DRAFT_CLAUDE_REVIEW_20261208.md` (ACCEPTED WITH MINORS @ 4a01d125; minors fixed).
On signature the coordinator publishes `docs/r1/authorizations/trackp_p4_predict_only_20261208.md` with this key block:
```
approved: true
run_id: trackp-p4-p2-a5-predict-20261208-a
code_commit: 127898913820e203cf84acbc692bcd4817238ba7
inputs_manifest_sha256: 1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f
scope: gate-source proposal features only; freeze before test label release
reporting_threshold_held_device_hours: 12
dev_replay_measured_max: 0.0
dev_replay_measurement_manifest_sha256: b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7
dev_replay_tolerance: 0.0001
dev_replay_tolerance_margin: 0.0001
signed_by: <author quote, date>
```
and the PLAN §10 row `| R1-P4-PHASE2-A5-PREDICT-ONLY | Use the signed P.4 phase-2 A5 predict-only authorization `docs/r1/authorizations/trackp_p4_predict_only_20261208.md` (sha256 `<signed-note-sha256>`). |`
- Recommended — Proposed reply (NOT yet given by the author): `签 A5 预测：按审阅包批准 13 个臂的冻结预测（code 12789891，容差 0.0001，报告线 12 卡时）+ 推 main`
- Alternative — Proposed reply (NOT yet given by the author): `A5 预测暂缓：先修订`

### A4 (preregistered self-control arm) — missing from the arms-frozen record (8 Dec; on the D.3b critical path)
A4 = Track X pick (gemma4_31b, thinking off), zero-shot, isotonic-calibrated (R1-BX-D9); kept by R1-ARMS-DECISIONS / R1-SUBMISSION-CUTS;
never produced (no code, note or run). D.3b's code reads only A3/A5, but rev 7 §6 / R1-D3B-UNCONDITIONAL require the single arms-frozen
record, which is immutable once committed; omitting A4 needs an author row. Analysis: `docs/r1/reviews/A4_FREEZE_BLOCKER_ANALYSIS_20261208.md`.
- Recommended (B, staged freeze) — Proposed reply (NOT yet given by the author): `A4：选分阶段冻结——本次 arms-frozen 记录只冻结 A3 与 A5 全族供 D.3b 使用；A4 另起修正案与授权，在任何 test 标签或评估值发布前以补充记录单独冻结，test 发布行同时绑定两份记录；届时未冻结则按遗漏披露、不得事后补入`
- Alternative (C, cut) — Proposed reply (NOT yet given by the author): `A4：本版删去，新增作者行修正 PRE-SECONDARY A / ARMS-SECONDARY / R1-SUBMISSION-CUTS，论文按偏离披露`
- Alternative (A, produce first) — Proposed reply (NOT yet given by the author): `A4：冻结前按原预注册产出，D.3b 顺延约 2–4 天`
- **Closed 8 Dec 11:50** — author: "签 A5 预测：按审阅包批准 13 个臂的冻结预测（code 12789891，容差 0.0001，报告线 12 卡时）+ 推 main" → R1-P4-PHASE2-A5-PREDICT-ONLY, note 52e6362b, main 483a6f42.
- **Closed 8 Dec 11:50** — author: "签 R1-D3B-ENV：按审阅文本批准 D.3b 环境 overlay（lock d0c16787）+ 推 main" → R1-D3B-ENV, main 483a6f42.
- **Closed 8 Dec 11:50** — author: "A4：选分阶段冻结——本次 arms-frozen 记录只冻结 A3 与 A5 全族供 D.3b 使用；A4 另起修正案与授权，在任何 test 标签或评估值发布前以补充记录单独冻结，test 发布行同时绑定两份记录；届时未冻结则按遗漏披露、不得事后补入" → R1-A4-STAGED-FREEZE, main 483a6f42.

### A5 predict-only reissue -b (8 Dec; code fix after the -a protocol STOP)
-a stopped on `KeyError('sha256')` (a shadowed variable on the production path only; 0.534 device-h; nothing persisted). Fix reviewed
(`P4_A5_PREDICT_FIX_CLAUDE_REVIEW_20261208.md`, ACCEPTED @ a7215f6c); only the shadowing fix and the -b constants change; inputs,
scope, 13 arms, tolerance 0.0001, threshold 12, stop/retry rules unchanged. Published note on signature:
`docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md` with run_id `trackp-p4-p2-a5-predict-20261208-b`, code_commit
`eba246c2a8788a862f0577f4c9b5ad0622fac1a3`; PLAN row `R1-P4-PHASE2-A5-PREDICT-ONLY-B`. Pre-launch: the production test runs 24/24 in
the Ada torch venv.
- Recommended — Proposed reply (NOT yet given by the author): `签 A5 预测 -b：按修复审阅重签（code eba246c2，其余与 -a 相同）+ 推 main`
- **Closed 8 Dec 14:25** — author: "签 A5 预测 -b：按修复审阅重签（code eba246c2，其余与 -a 相同）+ 推 main" → R1-P4-PHASE2-A5-PREDICT-ONLY-B, note 2a7de336, main 44880c72.

### Arms-frozen record confirmation (8 Dec; D.3b critical path)
Record on main `0549c2f8`: `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` sha256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`
(A3 + full A5 family; A4 staged). Run II (deepthought) strict + A5 supplementary checks PASS; independent check
`ARMS_FROZEN_RECORD_INDEPENDENT_CHECK_20261208.md` ACCEPTED WITH MINORS (record reproduced byte-identically).
- Recommended — Proposed reply (NOT yet given by the author): `按 R1-A4-STAGED-FREEZE 确认冻结 A3 与完整 A5 族（不含 A4）：记录 docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md（sha256 4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178），检查器提交 0d15df339bccee37fb7d8f622904d4ee022ca755（arms_freeze.py 2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd），冻结修正案 ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51，A5 -b 恢复清单 01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4 @ 9a56fd6a9afcf53ca7c3493d21044c026fcd1cca，预测代码/输入 eba246c2a8788a862f0577f4c9b5ad0622fac1a3 / 1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f，A3 entries 8c2ca995395c97935669f1faff896ceff9f6447c906551c5b54a885ff55e9eed，常量拟合器 ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef，主机检查 strict-check f2db8f6d9fe8982a8219d5a5ecc79ce30046599764c92cc292547117806c89aa、A5 补充检查 57ea81eba7c2912d0cc1a8f80b5d9f5a9cc51077d822ab629a84566f81193857（校验和 46d61eac064c4ab1aabcbc3a6e5897021e07357eac2ea604884fa972e2827e8b）、postfreeze-check 317dbe51d173eb20225ea7a7d4dc6872109c19269735c7f7cda075ed2b1696e4；测试/评估发布与 D.3b 启动各需单独授权`
- **Closed 8 Dec 17:10** — author confirmed the arms-frozen record (quoted in full in PLAN §10 "8 December 2026 (c)") → R1-ARMS-FROZEN-CONFIRM, record 4818c70b, main 8afef317.

### D.3b closed-loop launch — signature (8 Dec; first priority)
Unsigned package on main `d6475e42`: `docs/r1/authorizations/d3b_20261208.md` (unsigned sha256 60940b1f; signed digest after flipping only
`approved: true` / `signed_by: author` = `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`); paper commit ee80538c; reviews
`D3B_LAUNCH_NOTE_CLAUDE_RECHECK_20261208.md` (ACCEPTED; gate simulation 14/14), launch-commit review 2 (8a342033), smoke PASS 3774fc4e,
capacity review. Scope exactly per the author's 8 Dec directive. Expected ≈12.7 h on one Ada card at a time (9.4–38.5 h), proposer ≈12.3
held device-h, Kev ≈0.11 GPU-h reported separately, ≈6,720 calls; reporting threshold 45 held device-h (report, not STOP).
- Recommended — Proposed reply (NOT yet given by the author): `签 D.3b 启动：按审阅包启动 d3b-prod-20261208-a（252 个 campaign，code ee80538c），确认 45 卡时报告阈值；本签名同时授权 deepthought 终端审计、G7 汇总和一次冻结分析，审计代码审过后由协调者发布 R1-D3B-TERMINAL-AUDIT + 推 main`
- Alternative — Proposed reply (NOT yet given by the author): `签 D.3b 启动：按审阅包启动 d3b-prod-20261208-a，确认 45 卡时报告阈值；终端审计另签增补`

### Author plan PR #1 — Paper C Q2 real-task test (8 Dec; not urgent; arises from the PR review)
C plan L66–78 / runbook L252 add a Q2 test on fresh real digits forks: new real-node collection, outside R1-PAPERC-E2-FORK-NEXT-A ("design
only, no data collection") and R1-PAPERC-SCOPE-DIRECTIONS; it would need its own signed stage under R1-STAGE-APPROVAL.
- Recommended — Proposed reply (NOT yet given by the author): `Paper C Q2 真实分叉测试：先在计划里标为"待作者决定、需单独签字阶段"，D.3b 之后再议`
- Alternative — Proposed reply (NOT yet given by the author): `Paper C Q2 真实分叉测试：按 PR 计划准备设计包，送审后我签单独阶段`
- **Closed 8 Dec 22:10** — author: "签 D.3b 启动：按审阅包启动 d3b-prod-20261208-a（252 个 campaign，code ee80538c），确认 45 卡时报告阈值；本签名同时授权 deepthought 终端审计、G7 汇总和一次冻结分析，审计代码审过后由协调者发布 R1-D3B-TERMINAL-AUDIT + 推 main" → R1-D3B-LAUNCH, note 3410b8dd, main 32ab2707.

### D.3b chunk 01 (attempt 02) — how to classify the failed worker runs (9 Dec; D.3b is on HOLD)
All 360 chunk-01 worker runs failed (`ModuleNotFoundError: numpy._core._multiarray_umath`): the launch wrapper did not set PATH, so workers
ran `/usr/bin/python3` (3.10) instead of the campaign venv (3.11.12). Host/launcher cause; no signed code changed; the "complete" summaries
were budget exhaustion. rev 7 §3.1: host-caused losses are infrastructure failures (never an outcome or STOP; the whole chunk is re-attempted
in a fresh attempt directory; nothing of the lost attempt counts). rev 7 §10 / note: a worker runtime error outside the two admitted
classes, or pooled worker failures above 18.53 %, is a STOP. Wrapper fixes W1–W6 are prepared and in independent recheck (incl. one real
worker run before launch).
- Recommended — Proposed reply (NOT yet given by the author): `D.3b chunk 01：按 rev 7 §3.1 认定为主机环境故障（PATH 未设），整块作废不计入任何表格，修好启动脚本并复核、真实 worker 验证通过后从 chunk 01 用新 attempt 重跑`
- Alternative — Proposed reply (NOT yet given by the author): `D.3b chunk 01：按 rev 7 §10 认定为 STOP，D.3b 停止，等我另行决定`
- **Closed 9 Dec 02:45** — author: "D.3b chunk 01：按 rev 7 §3.1 认定为主机环境故障（PATH 未设），整块作废不计入任何表格，修好启动脚本并复核、真实 worker 验证通过后从 chunk 01 用新 attempt 重跑" → R1-D3B-CHUNK01-INFRA, main d2ec5175.

### Step5 blinded dev test (`exp/step5-dev-blind-20261209`) — authorized by the author; parameters needed (9 Dec)
- **Closed (authorization) 9 Dec 03:10** — author: "是我授权的，用step5扫标签" (coordinator reading: run the branch's fixed blind protocol — Step5
  forecasts over the Exp 1 dev rows, scored against released dev labels; dev only, no test/evaluation access).
- Still needed before any paid request (from the branch's preparation record): exact model ID, endpoint/region, and a total budget cap
  (provisional worst case USD 1.91, ≈ USD 2.30 with 20 % headroom); and `STEP_API_KEY` set by the author on the run host (agents never
  handle credentials).
- Proposed reply (NOT yet given by the author): `Step5：模型 <model-id>，区域 <region>，预算上限 USD <cap>；密钥我已在 deepthought 设好`

### D.3b capacity (9 Dec; informational, optional action)
Attempt 04 is launched and waiting for an empty RTX 6000 Ada: since ~08:50Z all eight Ada cards are held by another user's jobs (~3 GiB,
95 % utilisation each). We never touch other users' processes. The signed note requires the RTX 6000 Ada class (other hosts would be a
design change). Remaining: 7 of 14 chunks (~7–8 h once a card is free).
- Option (no reply needed): keep waiting; the launcher re-checks every 60 s.
- Optional, author only: ask the Ada card owner to free one card for Paper B (an outward contact the coordinator does not make).

### D.3b admission on a shared card (9 Dec; optional, would shorten the wait)
D.3b has 8/14 chunks sealed; chunk 09 waits because the signed launch prose (R1-D3B-LAUNCH, "8 December 2026 (d)") requires a card that is
**empty** at each chunk's admission, and all 8 Ada cards are occupied (card 0: another user's job, 3.3 GiB of 49 GiB). R1-CARD-SHARE (1)
already lets a job share a card with enough free memory when no empty card exists; D.3b needs ≈ 31 GiB (proposer 21.7 + sidecar 9.4);
chunk 08 already ran shared mid-chunk without any timeout/OOM. Under sharing, a budget hit or OOM with a co-tenant is an infrastructure loss
(whole-chunk re-attempt, nothing counted), and wall time is descriptive only.
- Proposed reply (NOT yet given by the author): `D.3b 准入：按 R1-CARD-SHARE，没有空卡时允许在空闲显存 ≥ 34 GiB 的 RTX 6000 Ada 上与他人共用开跑，记录同卡进程；预算超时或 OOM 按 §3.1 整块重跑`
- Alternative — Proposed reply (NOT yet given by the author): `D.3b 准入：继续等空卡`
- **Closed 9 Dec 15:20** — author: "可共用空闲显存, 你把必须用空卡那条删掉" → R1-D3B-SHARED-ADMISSION (supersedes the empty-at-admission prose; PLAN is additions-only so the old text stays as history), main 8349f87e.

## 10 Dec — HPO-REF CPU stage approval (Level 2, author) — CLOSED: approved → R1-HPO-REF-STAGE (f09d73f1)
Review `review-20261210-hpo-ref-claude` @ 6662ee1a: ACCEPTED @ compute-20261210-hpo-ref c8cb8ec1. Draft note
`docs/r1/authorizations/HPO_REF_STAGE_DRAFT_20261210.md` sha256 f8b9e89eb5f0e701dc2e8756c6cee70e48667b5978f67714feda2eda9640027d (coordinator re-hashed).
Scope: RS (rule-layer de-dup) and SMAC3 replace the manager on D.3's 7 T0 nodes × instances 6201–6218 × 1 = 252 campaigns, W = 20, zero
LLM calls; deepthought CPUs 0–23 (24–39 left for C1/A4/gate/audits); expected ≈ 9.0–13.7 CPU-h, bound ≈ 37.5 CPU-h; descriptive reference
rows (differences vs A0/A2, no p, no verdict; D.3a/D.3b must reproduce exactly). Disclosures n1–n3 (single-threaded workers; smoke audit
seeds 6320/6330; co-tenancy counts system daemons). Optional for submission (R1-STEP-ORDER).
Options: A approve (recommended — prepared, CPU-only, does not compete with P0); B defer until A4/C1 progress.
**Proposed reply (NOT yet given by the author):** "批准 HPO-REF CPU 阶段（草案 HPO_REF_STAGE_DRAFT_20261210.md，sha256 f8b9e89eb5f0e701dc2e8756c6cee70e48667b5978f67714feda2eda9640027d）：RS 与 SMAC3 代替 manager，七个 T0 节点 × 实例 6201–6218 × 1 = 252 个 campaign，W = 20，零 LLM 调用；在 deepthought CPU 0–23 上运行，预计约 9.0–13.7 CPU 小时、上限约 37.5 CPU 小时；按已审 inert preflight（plan a40e4f1a…，receipt 83a3628a…）、工程 smoke（3c66f110…）与冻结 rev 7 运行，结果仅作描述性参考行"
## 10 Dec — Local step-5 daily cap reached (author choice) — CLOSED 10 Dec: author removed the cap ("step-5 去除上限，就使吧")
Local hit 170 CNY at ~04:20 CET; resumes after local midnight. Options: raise cap ("step-5 每日上限改为 300 元"), temporary Codex
("Local 暂时换回 gpt-6.2-sol"), or keep ("维持 170 元").

## 10 Dec — A4 staged-freeze decisions — CLOSED: decided → R1-A4-DECISIONS (f09d73f1); next author item: sign the A4 amendment
Review `review-20261210-a4-drafts-claude` @ 883aebbd: drafts structurally right (R1-A4-STAGED-FREEZE, R1-BX-D9); five author decisions open:
1. `p_positive` isotonic target (B1): conditional on an effect — (soft[7:12].sum()+0.5·soft[6])/(1−soft[0]) weighted by 1−soft[0];
   `p_no_effect` target = soft[0] (recommended; the unconditional target double-counts 1−p_no_effect).
2. Reporting threshold: 8 held device-hours (recommended; run ≈ 3–6 device-h).
3. Fallback limit / retry: STOP if fallbacks (parse failure, truncation, reasoning content) > 1 % of model calls; attempt 2 only after an
   infrastructure STOP, no third (recommended).
4. Card: empty RTX 6000 Ada preferred; shared only with free memory ≥ max(34 GiB, preflight peak + 4 GiB) (recommended; recheck 510f1a3a).
5. Confirm "first test or evaluation release" = the first R1-S2-LABELS-TEST-RELEASE or R1-T1-LABELS-TEST-RELEASE row; D.3 releases do not
   count (recommended: confirm).
**Proposed reply (NOT yet given by the author):** "A4 五项按建议：p_positive 用条件目标（除以 1−soft[0]、权重 1−soft[0]），p_no_effect=soft[0]；报告线 8 卡时；fallback 超过 1% 即 STOP、仅基础设施 STOP 后允许第二次尝试；用卡优先空 RTX 6000 Ada，共用时空闲显存不低于 max(34 GiB, 预检峰值+4 GiB)；确认首个测试/评估发布指首个 R1-S2-LABELS-TEST-RELEASE 或 R1-T1-LABELS-TEST-RELEASE 行，D.3 不算"

Note (recheck 510f1a3a): the amendment itself needs only decision 5 (release definition) plus two wording edits (Writer); decisions 1–4 sit in the authorization.

## 10 Dec — Sign the A4 staged-freeze amendment (Level 2, author)
Recheck `review-20261210-a4-drafts-claude` @ 77b028db: ACCEPTED @ writer 28adcf51. Draft `docs/r1/proposals/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261210.md`
sha256 13dce2d28c47ad2e06b95511631dd682a74ae4fba24362dac166dc956a09ff6b (coordinator re-hashed). Publication: copy to
docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md changing only the "Unsigned." header; PLAN row R1-A4-SUPPLEMENTARY-FREEZE.
Does not authorize the A4 run, the code-pin supersession or any release.
**Proposed reply (NOT yet given by the author):** "签 R1-A4-SUPPLEMENTARY-FREEZE：按审阅批准 A4 分阶段冻结修正案（草案 docs/r1/proposals/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261210.md，sha256 13dce2d28c47ad2e06b95511631dd682a74ae4fba24362dac166dc956a09ff6b，writer 28adcf51），发布时只改签署头 + 推 main"

## 10 Dec — HPO-REF STOP remedy (Level 2, author)
Compute 179 (worker review round 2 ACCEPTED WITH MINORS): all 252 campaigns sealed (5,040/5,040 worker successes, 0 failures, 3.22 worker-CPU-h), then
the signed launcher crashed before the first audit (it read the wrong noise summary, which lacks `openml_climate`). No audit, no result, no relaunch.
A fix changes a signed pin (launcher efb2a966…), so a row is needed. Options: A (recommended) — reviewed fix, re-issued note, fresh stage
directory, full re-run of all 252 campaigns (≈3.2 CPU-h + audits; clean "never resumes" rule kept); B — reviewed fix and audit-only on the
sealed campaigns (saves ≈3.2 CPU-h but breaks the signed never-resume rule and needs a design change).
**Proposed reply (NOT yet given by the author):** "HPO-REF 按方案 A：修正 sigma 来源（改读冻结的 D28 noise summary 3d12ce05），审过后重发 note、新目录完整重跑 252 个 campaign；重发 note 经独立审阅通过后由协调者发布并推 main，其余条件同 R1-HPO-REF-STAGE"
Update (remedy review 760694d2 ACCEPTED WITH CONDITIONS): the fix is verified (D28 summary, 7 nodes bit-identical to D.3a; preflight now checks it). If the author delegates publication, the coordinator signs the re-issue to the new path docs/r1/authorizations/hpo_ref_20261210b.md after the R1/R2 edits + recheck, and publishes R1-HPO-REF-STAGE-B (attempt-1 campaigns never audited; b2c4fa1f superseded).

Update 10 Dec 17:30 — HPO-REF remedy A fully ready: recheck `review-20261210-hpo-remedy-claude` @ 1ea5f05b ACCEPTED @ f31f1825; re-issue draft
sha256 d3a620d8652b1769b0030fecd80d401baf3e614fcde2120d45290ee7b18e2f85 (coordinator re-hashed); audit stage smoke-tested on all seven nodes.
Proposed reply unchanged (choose A with delegated publication).

## 10 Dec — C1 unit 5 CONFIRM row (Level 2, author) — CLOSED: signed → R1-POSTFREEZE-C1-UNIT5-CONFIRM — binds the C1 code before any test release (A§12 item 22)
Reviews: `review-20261210-c1-unit5-claude` @ c969939d (accepted with conditions) + worker R9 @ cfb71f6c. `r1/c3/c1_rates.py` sha256
b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3. Label-free chain check run first as A§7.4 (3) requires: PASS, exact mode,
576/576 campaigns, 10,011 proposals, 963 kept, label/evaluation values read = false (compute-20261210-c1-chain-check-r9; receipt verified by
the coordinator; code_sha256 in the receipt = b74551a4). Units 3 and 4 do not exist → listed as omissions under A§12 item 22 unless bound.
**Proposed reply (NOT yet given by the author):** "签 R1-POSTFREEZE-C1-UNIT5-CONFIRM：按审阅绑定 C1 单元 5 r1/c3/c1_rates.py（sha256 b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3，chain checkout 3c5d3597），链条检查已通过（576/576），正式 C1 在 T0 测试发布行之后用同一代码计算一次；单元 3、4 按放弃处理 + 推 main"

## 10 Dec — HPO-REF attempt-2 STOP remedy (Level 2, author) — CLOSED: remedy B → R1-HPO-REF-STAGE-REMEDY-B
Compute 192: the re-run completed all 252 campaigns (5,040/5,040 worker successes) and 216/252 audits (six nodes 36/36), then stopped at the
first tabular_mlp audit: the audit's worker-python probe failed (cause not preserved; the same probe passes now; interpreter lives on /ceph).
No tabular_mlp audit ran; the scene is sealed. The signed note forbids resume, so a row is needed.
Options: **B (recommended)** — reviewed audit-completion of exactly the 36 unaudited tabular_mlp campaigns of this attempt (campaigns and the
216 audits kept and hash-verified; probe cause preserved; probe-only bounded retry), ≈1.5 CPU-h; audits are deterministic per campaign and
seed, so completing them changes no selection; treated like a §3.1 infrastructure loss. A — a third full re-run (≈10 CPU-h; same probe risk
unless fixed). C — report HPO-REF on six nodes with tabular_mlp disclosed as missing.
**Proposed reply (NOT yet given by the author):** "HPO-REF 按方案 B：基础设施故障，审过后补完 tabular_mlp 的 36 个审计（保留已完成的 campaign 和 216 个审计并做哈希核对），重发 note 经独立审阅后由协调者发布并推 main"

## 10 Dec — D.3c scoping choices Q1–Q8 (Level 2, author) — CLOSED: as recommended → R1-D3C-SCOPE-Q1-Q8 — needed before Local builds the D.3c units (optional for submission)
From docs/r1/proposals/D3C_SCOPING_MEMO_20261127.md §5 (recommendations are the memo's):
Q1 controller hook: (a) engine files of a new harness commit (rec.) | (b) wire into run_real_campaign.
Q2 A0 on T1: (b) engine switch so A0 executes duplicates as on T0 (rec.) | (a) native loop disclosed | (c) (b) + A0R fifth arm (+25 % campaigns).
Q3 instances per node: 12 (rec.) | 6 | 18.
Q4 W: (a) 20 worker runs + 80-call cap as D.3 (rec.) | (b) 20 manager calls as G.5.
Q5 memory mode: (a) history, as G.5 and the A3/A5 T1 inputs, disclosed (rec.) | (b) new append_only_summary rendering.
Q6 A5 sidecar: (a) TASL-2 card beside the worker if the smoke shows it fits, else (d) another fixed card (rec.) | (b) TASL-7 | (c) CPU.
Q7 secondary outcomes: (a) R1-D3-OUTCOMES2 (b)+(d) only (rec.) | (b) plus Y(w) (+26 GPU-h).
Q8 reporting threshold: 150 GPU-h, replaced by the smoke projection if higher, reported before signature (rec.).
**Proposed reply (NOT yet given by the author):** "D.3c Q1–Q8 按备忘录建议：Q1(a) Q2(b) Q3=12 Q4(a) Q5(a) Q6(a，不够则 d) Q7(a) Q8=150 GPU 小时（smoke 投影更高则用投影，签字前报告）"

## 10 Dec — HPO-REF completion attempt 2 (Level 2, author) — CLOSED: allowed → R1-HPO-REF-STAGE-COMPLETION-RETRY
Compute 195: the 36-audit completion started once and stopped 1 m 51 s later, before any audit or worker run: an operator error — the
sparse checkout lacked the D28 noise summary that the audit reads. The sealed 252 campaigns and 216 audits are unchanged (manifest verifies);
only two STOP receipts were added. The signed completion note says no retry without a new author row.
Recommended: allow one completion attempt 2 after a reviewed fix — the read-only pre-check exercises the full pre-audit path (incl. the sigma
table), the attempt-1 receipts are preserved and hash-pinned, the run uses a full (non-sparse) checkout — with the re-issued note published by
the coordinator after independent review (as for remedy B). Alternative: report HPO-REF on six nodes with tabular_mlp disclosed as missing.
**Proposed reply (NOT yet given by the author):** "HPO-REF 补审计允许第二次尝试：操作失误（稀疏 checkout 缺文件），审过修复后用完整 checkout 补跑 36 个审计，第一次的 STOP 收据保留并绑定；重发 note 经独立审阅后由协调者发布并推 main"

## 11 Dec — Sign the A4 predict-only run authorization (Level 2, author) — CLOSED: signed → R1-A4-PREDICT-ONLY (88821f86)
Final recheck `review-20261210-a4-code-claude` @ 939b2f80: ACCEPTED @ writer be937a72. Draft sha256
c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648 (coordinator re-hashed). Execution code 265d1616 (root fix), review-only
0ea2bc48, inputs manifest 5977d2ce (6,658 = roster; values-free), measurement 99afd702 (peak 21,676 MiB) → admission floor 34,816 MiB,
max_tokens 256 (explicit; preflight does not derive a cap), threshold 8 held device-h, ≤ 2 attempts, R2-M2 train/dev dry-run first; zero-shot
A4 on the 6,658 IDs, dev-only isotonic calibration (R1-A4-DECISIONS). Expected ≈ 3–6 device-h on one RTX 6000 Ada.
Publication: signed copy docs/r1/authorizations/c3_a4_predict_only_20261211.md (only approved/signed_utc/signed_by change) + PLAN row
R1-A4-PREDICT-ONLY in a dated (author) table.
**Proposed reply (NOT yet given by the author):** "签 A4 运行授权：按审阅包批准草案 c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648（执行 code 265d16162c1e1738d5677dcf0b1894fb7d18cb64、审阅 0ea2bc48317156956ac015093f90efaac908065d、输入清单 5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6，准入空闲显存 34816 MiB，max_tokens 256，报告线 8 卡时，最多两次尝试；发布时只改 approved/signed_utc/signed_by）+ 推 main"

## 11 Dec — D.3c: two policy choices — CLOSED: as recommended → R1-D3C-POLICIES (88821f86)
From the accepted C7 outcome unit (review 2caad032): the D.3c pre-declaration must fix
1. **baseline_policy** — (a) `counted_in_w`: the start configuration's baseline run is one of the W = 20 worker runs (what the accepted C2
   harness already does; no new code) — **recommended**; (b) `separate_shared_setup`: a shared per-instance baseline outside W (needs a
   reviewed harness adaptation).
2. **verify-seed policy** — (a) `per_call`: fresh verify seed pair per call, as in D.3's signed verify-seed option and the D.3c draft
   (needs a small harness unit for per-step seed selection) — **recommended**; (b) `fixed_pair`: one authorized pair reused for all calls
   (no new code, but a deviation from the draft).
**Proposed reply (NOT yet given by the author):** "D.3c 两项按建议：baseline 计入 W（counted_in_w）；verify 种子按调用取新对（per_call）"

## 12 Dec — Confirm the A4 supplementary record — CLOSED: confirmed → R1-A4-SUPPLEMENTARY-RECORD + R1-A4-CALIBRATION-DISCLOSURE (main 33e4625f)
Record on main cf4500cd: `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` sha256 2a47a64e…; host check 5f7a6c75…; worker review 4eb3f2e7… ACCEPTED;
coordinator Claude review (`review-20261212-a4-record-claude` daa2dd90) ACCEPTED WITH MINORS @ 0b950bbe. Run: 1 attempt, 3.53 held device-h,
6,655/6,655 valid, 0 fallbacks, replay 470 identical; PRE-SELECT sealed before fit; release check at sealing and on live main: no test release.
**Disclosure (not a defect):** both isotonic maps are constant — p_no_effect = 0 because every executed row's soft label has zero bin-0 mass
(bin 0 = inert; inert rows are handled by rule); p_positive = 0.475 because raw p_positive (range 0–0.7) shows no monotone relation with the
conditional target on dev. So A4 is effectively a forecaster driven only by its `size` answer. To be disclosed in the A4 secondary read and the paper.
Recommendation: confirm. After this, test release still needs the signed G.5 code-pin supersession + the reviewed release branch.
**Proposed reply (NOT yet given by the author):** "确认 A4 补充冻结记录（A4_SUPPLEMENTARY_20261212.md sha256 2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63；校准退化如审阅所述，写入披露）"

## 12 Dec — Sign the G.5 release-code pin supersession — CLOSED: signed → R1-G5-TAILS-CODE-PIN-SUPERSESSION (main 671934ca)
Implementation 7afb2cfcb23f02f4d3f231df99e2b016446acc03 (release.py + release_prerequisites.py; B2–B4 + N1/N2 fixed). Coordinator tier-E R2
review ACCEPTED WITH MINORS, review-only binding bd7c6a325bb781495da7ed6e92deefaf8f2ccf21 (parses; check_supersession passes with it).
Real-shape dry run on a local copy of main: supersession + T0 + T1 release checks and sealed proof all PASS; 21 attack cases all refused;
touched modules 137 passed / 0 skipped. Coordinator full suite base vs 7afb2cfc: 85F/27E → 84F/27E, 0 new failure IDs. Draft (filled, M1/M2 applied) on
`coord-20261212-g5-supersession-draft` 2ff38b16: sha256 6a0a4fb67d6bed5f1828acb19936f9d4bd25a1d00da50d794f273e65cdb02df7.
Signed copy = that draft with only: header line → "**Signed.** Companion to … (same links/commit sentence); reviewed and signed.",
`signed_by: author`, `frozen_utc: <time>`; PLAN row generated by a4_freeze.supersession_row_text from the committed signed bytes.
Publication is ONE push: merge 7afb2cfc(+ad960643 docs) → merge bd7c6a32 → signed copy → PLAN row → local pre-push checks → push.
Effect after the push: any edit to the 11 pinned files stops all partition access until a new supersession is signed.
Recommendation: sign. Test-release rows (T0, T1) follow in their own signed push.
**Proposed reply (NOT yet given by the author):** "签 G.5 代码钉替换（R1-G5-TAILS-CODE-PIN-SUPERSESSION）：草案 sha256 6a0a4fb67d6bed5f1828acb19936f9d4bd25a1d00da50d794f273e65cdb02df7，实现提交 7afb2cfcb23f02f4d3f231df99e2b016446acc03，审阅提交 bd7c6a325bb781495da7ed6e92deefaf8f2ccf21；按审阅一次推送合并代码、签署件与 PLAN 行到 main"

## 12 Dec — Sign the first test release: T0 + T1 rows — CLOSED: signed → R1-S2-LABELS-TEST-RELEASE + R1-T1-LABELS-TEST-RELEASE (main 70ba7fce)
Draft on main: `docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md` sha256 43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721
(rows byte-identical to release.row_text; review TEST_RELEASE_ROWS_CLAUDE_REVIEW_20261212.md ACCEPTED WITH MINORS; fixes applied).
Coordinator simulation on live main 671934ca + both rows (local only, not pushed): release_row, check_prerequisites and the sealed proof PASS for T0 and T1.
Knowing: (1) a published row lifts that tier's raw-label lock at once (limits become policy); (2) release step = r1/c3/release.py @ 7afb2cfc;
(3) runs: sweep1 → sweep2 (T0) → g5 (T1); (4) the primary gate is read ONCE after both tiers' receipts; A4 is a descriptive secondary arm.
Recommendation: sign both rows in one push.
**Proposed reply (NOT yet given by the author):** "签首次测试发布：R1-S2-LABELS-TEST-RELEASE（T0，P3 v1）与 R1-T1-LABELS-TEST-RELEASE（T1，P3 v2），按审阅后的草案 C3_TEST_RELEASE_ROWS_DRAFT_20261212.md（sha256 43a13fdb562a23f39952f6e562e7b15e05acad66f63c962ef854a24e9bb39721）原文，G.5 代码钉替换签署件 sha256 74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655，发布步骤 r1/c3/release.py @ 7afb2cfcb23f02f4d3f231df99e2b016446acc03；两行在同一推送中写入 PLAN §10 新的作者日期节并推 main；知悉行发布即解除该层原始标签锁，主门槛读取待两层收据齐备后只读一次"

## 12 Dec — Authorize release attempt 2 — CLOSED: authorized (author reply ~19:45; PLAN row after the runs, main held at 70ba7fce)
Attempt 1 (compute 255, 12:58) STOPPED before any test partition/receipt: `sweep1` integrity check refused because Compute passed the legacy
23-Nov audit checkout as `--paper-root`, whose PLAN.md ≠ published main (`published origin/main differs from evidence authority`). Release
row, prerequisites T0/T1 and published-clean checks had already passed. Compute 256 proved read-only (nothing written) that the same
`release_checks.sweep1_integrity` PASSES with the published execution checkout (main 70ba7fce) as `--paper-root` and `AR_HARNESS_ROOT` = the
audited harness 6adf3859; preflight re-PASSED at 19:19. No sealed byte, pin or row changes. The signed draft says a refused release needs new
authorization before retry. Recommendation: authorize attempt 2 on exactly that basis, then sweep2 (T0) and g5 (T1) in the signed order;
any further refusal = STOP and report.
**Proposed reply (NOT yet given by the author):** "批准测试发布第 2 次尝试：sweep1 用已发布执行检出 70ba7fce 作 --paper-root、AR_HARNESS_ROOT 用审计 harness 6adf3859，其余不变；第 1 次 STOP 现场保留；随后按签署顺序跑 sweep2（T0）和 g5（T1），再遇拒绝即停并报告"

## 12 Dec — Ruling on the sweep2 re-run during release attempt 2 (Level 2, author) — CLOSED 13 Dec: ruled as proposed → R1-TEST-RELEASE-ATTEMPT-2, R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS, R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH (main bad5a811; record c8d4a6e8 merged in the same push)
Compute 267: all three test stages wrote receipts and passed integrity (sweep1 5cdc1989…, sweep2 ac08fce0…, g5 18f2fb90…; head = published =
70ba7fce; release_commit 7afb2cfc). But the FIRST attempt-2 sweep2 invocation (18:39:18Z) was refused — the operator wrongly reused
sweep1's --paper-root (not "其余不变") → BatchError at integrity, nothing written — and Compute re-ran sweep2 at 18:42 without a new line,
contrary to "再遇拒绝即停并报告". Worker review: data/one-write discipline pass; acceptance held on this authority condition only.
Coordinator tier-E review of the record is running (facts of the refused call, any influence on the receipt, g5 scope, what lands on main).
Recommendation (pending that review): rule the 18:39:18Z call an out-of-scope operator misinvocation (wrong parameters, nothing written),
accept the sweep2 and g5 receipts, and record the deviation in PLAN; Compute's card is tightened (operator errors also STOP).
Note: the test stage is one-write — rejecting the sweep2 receipt would not give a clean re-run, only a record that T0 cannot be used.
Coordinator review (38cb0232) ACCEPT WITH CONDITIONS: receipts PASS (all bindings recomputed); refused call changed --paper-root AND --index,
read raw blocks as bytes only for hashing (as every release() call does), wrote only a driver log/status, stopped before any batch/run/eval file;
accepted sweep2 argv = attempt-1 argv byte for byte, with attempt-2 env (AR_HARNESS_ROOT); no influence possible; g5 within T1 scope.
Extra finding: diagnostic scripts called release_checks on raw blocks outside release(). Compute 268 (C3): the two attempt-2 sweep2 diagnostics were written at 19:40:18 / 19:40:55 CET — between the refusal and the re-run (19:41:30 CET) — with NO captured output, so whether/what they ran is unknown; attempt-1 sweep1 diagnostics output only PASS/FAIL, hashes and counts. Record branch fixed (C4/C5): compute-20261212-268-release-record c8d4a6e8 (5 files, from main 70ba7fce).
Rejecting cannot restore blindness (rows already unlocked the labels) and would void T0-sweep2 and T1 → primary gate cannot run as preregistered.
Gate-plan review (796e62ca) adds two things this ruling should also carry so the gate can run without further prompts: (a) the gate reads exactly receipts 5cdc1989…/ac08fce0…/18f2fb90…; (b) the coordinator may push the gate step-5 export, the three step-6 captures and the utility file to main after hash-only checks (reviewing their contents would itself be a peek).
**Proposed reply (NOT yet given by the author):** "裁定：attempt 2 中被拒的 sweep2 调用（改了 --paper-root 与 --index，未写入分区、未读批次/运行/评估文件）为越权误调用；attempt 2 的环境（AR_HARNESS_ROOT）用于 sweep2 属于'其余不变'；接受 sweep2（ac08fce0）与 g5（18f2fb90）收据；违反'再遇拒绝即停'和诊断脚本在 release() 外读原始块两项作为偏差写入 PLAN；协调者把五个记录文件与 PLAN 行一次推送；主门槛只读取收据 5cdc1989/ac08fce0/18f2fb90；授权协调者在仅核对哈希后把 step-5 导出、三个 step-6 捕获和 utility 文件推 main"

## D.3c smoke — 6.2 held GPU-h reporting threshold reached (14 Dec, 10:17:08Z) — information, no decision required
Cumulative held GPU-h under the D.3c smoke note: 6.3733 at release (TASL-7 proposer + TASL-2 worker, counted once per card). Five attempts so far;
all stopped on binding/infrastructure defects before any outcome (attempt 5 completed 2/8 A0 campaigns, then hit an escaping data symlink at A2).
Per the note, work continues under the same rules: attempt 6 after an in-tree data fix and a new per-arm value-free rehearsal gate; a full attempt 6 is
projected at ≈12.5 GPU-h cumulative. Proposed reply (NOT yet given by the author), only if the author wants to stop: "D.3c smoke 暂停，等我看过再继续。"

## Paper C Q1 — two scope decisions (14 Dec) — author's call (claims/scope)
A fresh independent design review of Q1 v1.0 (REVISE, do not collect) found: (a) the plan's one-step budget-aware reference B reduces, in the design's
own algebra, to the untuned immediate rule "keep iff m>0" (the call cap never bound in the fork data), so beating it says little; (b) the plan's
Q2→Q1 order rule would block Q1 after the Q2 STOP. Recommendation: (a) amend canon §2 so Q1's primary contrast is the lookahead rule L vs a
development-tuned static threshold S (always-keep included in its grid), same contrast for selection and test; keep B as secondary; (b) allow Q1 to
proceed only through a cheap headroom gate (~8–10 GPU-h, pre-declared futility rule) after a zero-compute desk check, despite the Q2 STOP.
Proposed reply (NOT yet given by the author): "同意：Q1 主对比改为 L 对开发集调优的静态阈值 S（网格含 always-keep），B 作次要对比；Q2 停止不阻止 Q1，但须先过零算力核查和约 10 GPU 卡时的 headroom 关卡。"
**Update 14 Dec 20:35:** the zero-compute desk check (S nearly equals always-keep; hindsight room ≤0.00086) and the re-review of v1.1 now say the
headroom gate G1 would most likely end at its always-keep stop — NO-GO as a Q1 gate now. Revised recommendation: amend the comparator as above, but do
NOT run Q1 now; optionally run G1 only as a descriptive keep-threshold study (no Q1 claim). Revised proposed reply (NOT yet given by the author):
"同意改 Q1 主对比为 L 对调优阈值 S；Q1 暂不开跑，只在需要时把 G1 作为描述性阈值研究来做。"

## RESOLVED 14 Dec ~19:45 (author: "先切回 Codex CLI + ChatGPT 登录"; Local/Writer back on Codex+ChatGPT) — was: OpenAI API key reached its configured spend limit; Writer stopped, Local will stop at its next round
DSH error: "Your API key has reached its configured spend limit" (writer pane dead after 6 consecutive failures). Usage since the 12:00 switch (token
ledger): local 1.10M input / 19.0M cached / 65k output (350 steps); writer 1.72M / 31.7M / 136k (446 steps). Options: (A) raise the key's spend limit
on platform.openai.com, then I restart both; (B) temporarily switch Local and Writer back to Codex CLI + ChatGPT login (worked until today; no API
charge) until you raise the limit. Recommendation: B now, A when convenient.
Proposed reply (NOT yet given by the author): "先切回 Codex CLI + ChatGPT 登录（模型和强度不变），我稍后提高 API key 额度后再切回 DSH。"

## D.3c smoke cost update (14 Dec 20:15) — information; opt-out available
Attempt 6 got furthest: 3/8 campaigns completed (A0 ×2, A2 ×1), then stopped when the GPU co-tenancy monitor command (`nvidia-smi`) was killed by the
host (SIGKILL; no OOM in our scopes; no foreign GPU process ever seen). Cumulative held GPU-h under the smoke note ≈8.13 (threshold 6.2 already
reported). The monitor gets one transient failure per ~1,000 samples, so a blind retry would very likely stop again; I ordered a bounded retry of the
monitor sample (STOP still on any foreign process or 3 failed tries) plus a cause hunt, then attempt 7. A complete attempt 7 is projected at ≈6–7 GPU-h
more (≈15 cumulative).
Proposed reply (NOT yet given by the author), only if you want to stop or cap: "D.3c smoke 总量封顶 16 GPU 卡时；attempt 7 再失败就暂停等我。"

## D.3c smoke — attempt 7 stopped on a transient foreign GPU process (15 Dec 00:15) — information; opt-out available
Attempt 7: the first campaign ran 13 runs, then one monitor sample saw another user's process (890 MiB) on the shared TASL-2 card; the driver stopped.
Cumulative ≈9.52 GPU-h. The driver's stop-on-any-foreign-sample is stricter than your signed note (which refuses a busy card at admission but only
records foreign processes mid-run) and R1-CARD-SHARE (sharing allowed). I ordered: mid-run foreign process → record + mark the campaign "not
card-to-itself" + continue; plus automatic proposer release on any driver exit (it idled 27 min this time). Then attempt 8 (≈6–7 GPU-h if complete).
Proposed reply (NOT yet given by the author), only to stop or cap: "D.3c smoke 总量封顶 16 GPU 卡时；attempt 8 再失败就暂停等我。"

## D.3c engineering smoke PASS (15 Dec 04:02Z) — information
Attempt 8 completed 8/8 campaigns (160/160 runs ok); validated, sealed summary and reviewed 144-campaign projection on main (97417f5e, R1-D3C-SMOKE-RESULT).
Held GPU-h for the whole smoke incl. staging: 13.56. Production projection 77.7 GPU-h central; production reporting line 150 GPU-h. Next: production
pre-declaration rebind → tier-E → coordinator signature → launch note; you will get the reporting-line notice before production starts.

## RESOLVED 15 Dec ~10:45 (author agreed to all four; PLAN R1-D3C-PRODUCTION-AUTHOR-RULINGS) — was: D.3c production pre-declaration R3 — author items (15 Dec 07:55)
Fresh Tier-E: REVISE (pins all correct; core science unchanged). Your call on four points:
(1) **Retry after an infrastructure loss** — R3 drafted "halt and rerun all 144 campaigns"; R2 and your R1-CARD-SHARE rerun only the affected unit in a new
attempt directory. Recommendation: affected-unit rerun (as R1-CARD-SHARE). (2) Per-task fallback prior wording. (3) The sentence that the comparisons
"cannot isolate the value of reading an edit". (4) Campaigns that saw another user's GPU process: analyse them with all others and report a sensitivity
analysis excluding them (recommended).
Proposed reply (NOT yet given by the author): "同意：基础设施故障只重跑受影响的单元（按 R1-CARD-SHARE）；R3 的回退先验和'不能单独识别读 edit 的价值'两句措辞照写；
见过他人进程的 campaign 正常纳入分析，另报排除它们的敏感性分析。"

## FYI (15 Dec 10:07) — TASL-2 unreachable since ≈08:41Z — author 10:45: "tasl7好了" (Compute to re-check TASL-2 and TASL-7)
SSH times out and TASL-7 cannot ping it. Nothing of ours was running there. It is the D.3c worker host, so production cannot start until it is back. If you
know of maintenance or can check it, please do; Compute keeps polling each round and will report when it answers.

## TASL-2 still down (15 Dec 11:37) — needs a hand on the machine
Re-check 10:22Z: TASL-2 (100.120.160.70) does not answer SSH, ping or `tailscale ping`, and is missing from `tailscale status` (first timeout ≈05:28Z).
TASL-7 is fine (reachable; another user's 6 GiB process on its GPU). D.3c production cannot start without TASL-2 (review + signing can proceed meanwhile).
Proposed reply (NOT yet given by the author): "TASL-2 我去看一下/重启，好了告诉你。" — or, if it stays down: "D.3c 正式实验 worker 改用 <host>。"

## Worktree cleanup — batch removal decision needed (15 Dec 23:45) — UPDATE 16 Dec 00:08: count fell 604 → 343 between 23:37 and 00:08; no agent report or live process shows a removal (Compute: removed nothing). Answered 16 Dec (author via Codex): the author's prior script cleanup accounts for 604→343→325; no new cleanup grant. Inventories in: Compute 386 owned (243 candidate, 141 keep), Writer and Local pending/partial.
R1-WORKTREE-LIMIT check: **604 registered worktrees** (590 detached) vs the cap of 32: ~386 from Compute (workers/compute + .compute-supervisor), 86 under
/private/tmp, 64 Local, ~30 coordinator review/merge trees. I froze all new worktrees and told every role to reuse one released slot. Getting under 32 needs removals,
which stay your call. Proposed batch rule: remove (`git worktree remove`, never --force) only worktrees that are clean (incl. untracked), detached, have no
process using them, whose HEAD is reachable from a remote ref, untouched > 24 h, and not on the protected list (live jobs, evidence, recovery, the author's
checkout, the coordinator's coord13/pub13/ms13); everything uncertain stays; every removal logged (path, SHA, remote ref) on coord/coordinator. Files are
not otherwise deleted.
Proposed reply (NOT yet given by the author): "同意按这个规则分批清理 worktree，日志记在 coord/coordinator。"
