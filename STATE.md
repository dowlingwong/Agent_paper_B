# State — 24 Dec 2026 · RUNNING under the owner restart · research `main` de6aa7230 · Coordinator 76a2b79d

## Queue 24 Dec 19:08 (the only runnable cards)

**Science and Writer have no provider usage until 26 Dec 22:59 (one account for both projects).** Their orders wait and are not failed. Plan no new Science or Writer order before that time and give their work to nobody else as a substitute: a ruling comes from Science only. Local and Compute go on.

Owner directive of 23 Dec 2026: `reports/20261223-owner/OWNER_DIRECTIVE_QUALITY_EXPANSION.md`. The order of the stages is unchanged: E4, E3, E5, E2, E6, X2, X1.

| Stage | State | Next action, by whom |
|---|---|---|
| **E4** | Science **ACCEPT** (`quality-e4-stage-r3`), bound as PLAN rows `R1-C-SGDDL-E4`, `-ADMISSION`, `-ADMISSION-2`. **First lease used and ended** on 24 Dec, 06:04:20 to 06:04:22 UTC: the runner refused a staged accounting file of the wrong form. No ledger, claim, decoded image or outcome exists. `quality-e4-admission-r3` REVISE: the lease ended with its locks. `quality-e4-stage-r4` **ESCALATE**: only the author can amend the spent one-lease allowance | **Author**, item 15. Nothing of E4 starts before. Code `abdd73e89` is on main, 209 tests pass, no new failing ID on TASL-7; design digest `fa223b72dc22` is published. Closing record on `coord/compute`, `reports/20261224-e4/lease-1-closed.json` |
| **E3** | **ACCEPT** (`quality-e3-stage-r9`, 12:35, conditional) with **amendment 1** (`quality-e3-history-r1`, ACCEPT 13:12, text sha256 `8045c45b…`) **amendment 2** after the ruling `quality-e3-failure-r1` (REVISE: corrected rules adopted; version 9, text sha256 `969e677c…`; part B1 PASS by Local `step-a251f88f6d9a-104`; part B2 waits for Compute; no effect yet) and **amendment 3** (reporting rule for the attribution controls from the design note `step-3466bbc3ded4-0`, adopted; text sha256 `af9b9327…`, PASS by Local `step-a251f88f6d9a-106`; no effect yet). No effect before the **author's** answer to item 13 (host CPU of GPU jobs "does not count") is bound in PLAN section 10. No run, no test, no read before that | All programs are **written, not run**; all readings up to 15:35 are repaired; open check: `step-a251f88f6d9a-96` (Compute, waits for the Gemini budget). The list of findings in the note `step-3466bbc3ded4-0` was made from older texts: its items 3 to 5 are closed by the final amendments 1 and 2 and their checks, 6 is `-96`, 1, 2, 7 and 9 belong to the binding after the answer of the author (maintenance session), 8 is closed at the comparison run after the binding: **no new order from that list.** The questions O1 to O12 of `step-4aba3eea3a15-0` are answered by the text of amendment 2 (a twelfth call with an invalid proposal that may still be revised ends the phase as `LIMIT`; a run that started and failed counts in `f`; an open trial is not charged): **no new question to Science from them.** The closed list of 15 conditions in `step-62a973c2ab6b-0` (18:00) is the checklist of the binding and of the tests after the answer of the author; the maintenance session keeps it and closes it there: **no order and no further sorting from it.** **No order for E3 code from anyone else.** **Author:** item 13 |
| **E5** | third draft. The approved 24 starts do not fit 48 GPU-h: R8 §8.1 plans with both cards held during the terminal audits (55.8 GPU-h), and the settled admission rule needs a cap of 61.1 | **Author** (item 16). Not submitted before E4 is admitted or closed. Needs two cards of one class; TASL-2 is offline |
| **E2** | REVISE (`quality-e2-stage-r2`, four points). **All four points are written, the enforceable budget (point 2) included, for both possible answers** of the author: 126 + 35 starts and 77 + 77 starts. The texts are held by the maintenance session | **Author** (items 13, 17). After the answer: independent reading by Writer, then `quality-e2-stage-r3`. **No order of any kind on E2 before the answer; a new draft of the budget section would be a duplicate** |
| **X2** | **ACCEPT** (`quality-x2-stage-r3`, 12:42, conditional). It has no effect before **both** answers of the author are bound in PLAN section 10: item 13 (host CPU of GPU jobs "does not count") and item 18 (drop the mixed-source arm). Any other answer voids it. No run, no test, no read before that | Maintenance session: orders for the programs of section 9 (writing only); `X2-ENG-8` (analyzer) is written, read twice and repaired; `X2-ENG-5` (books and admission) is written, read three times and repaired (version 3); `X2-ENG-7` without its GPU part (evaluator of the pilot) and `X2-ENG-4` (roster, order of the arms, audit plan) are written, read and repaired; `X2-ENG-3` (constants) is written, read and repaired; `X2-ENG-1`: inventory and freezes are written and repaired, second readings with Compute (`-122`, `-123`); the raw-table check (`-119`) is written and waits for **amendment 2** (draft of the maintenance session: amendment 1 asks for an order of steps that the original build does not have; without a ruling X2a does not start). Two clarifications and **amendment 1** (raw source tables of the reused folds) are accepted by Science (`quality-x2-constants-r1`, `-r2`, `quality-x2-amendment-r3`) and are bound together with the request. **No order for X2 code from anyone else.** **Author:** items 13 and 18; also the CPU cap of 15 or 18 h |
| **E6, X1** | E6 waits for the author (item 14). X1 uses the frozen corrections of E3; the second draft of its request is written (`step-a251f88f6d9a-102-w2`) and rests until E3 and X2 have ended; the unit rates it calls open are recorded by the maintenance session. **No further draft or check now** | **Author**; X1 after E3 and X2 |
| **E1** | run complete; Science **ESCALATE** on the number of reads | **Author** (two rulings). No E1 number goes into a paper or the deck before that |

- **Freeze.** From the admission of E4 to its closing receipt no PLAN row for D.3c is added.
- **§4A first.** `deepthought2` carries no other CPU, GPU or `/work` load. Nothing of the recovery starts: Science's ESCALATE of 23 Dec 17:51 is open and waits for the **author's** statement on five logins of 21 Dec.
- **§4F, checkpoint of 24 Dec: no live run.** With 84 starts the smallest detectable difference is about 0.42 at the planning SD, twice the smallest useful gain, and the pilot rate gives about 60.7 GPU-h. The fallback of the owner's directive, the offline comparison, was finished on 17 December (compute `62d73b3cf`, 27 fits) and ruled ACCEPT, support limited (`reports/20261217-l1-m1-reading/SCIENCE_RULING.md`): the two rules choose different settings and differ on 1,353 of 6,423 decisions, the utility difference +0.00130 [−0.00284, +0.00601] is not resolved. No new replay, no stage request, no GPU. **The result is in the paper:** appendix `sec:app-kev-selection` and limitations, main since 24 Dec (commit 352cf6470). No further draft of this subsection is needed; the later one without numbers (`step-3e63a07908b3-1`) is not merged. A live run needs a new decision of the author. Closed reads stay closed, the A5 forecast file included. The cards `compute/…-75`, `local/…-80` and `local/…-83` are superseded. Row A-18 needs no answer for §4F any more.
- **Ceilings.** E1–E6: 100 GPU-h and 100 CPU-h, of which E1 used at most 0.17 CPU-h. X2 and X1: 125 GPU-h and 30 CPU-h, unused.
- **Hosts.** TASL-7, 24 Dec 04:55: the RTX 4090 is at 0 %, 1.2 of 24.6 GB held by one process of another user; E4 may share it (R1-CARD-SHARE: free memory decides, 4 GiB needed). TASL-2 and Ada, 23 Dec: offline, and all eight cards in use by others. HTCondor, 23 Dec 22:43: no A100 free, no own job.

The section "Queue 18 Dec" below is history.

Owner restart authorization received 16 Dec 2026 (Europe/Berlin, ~03:26). Rules in force: R1-BC-THREE-TIERS, R1-BC-ICML-FOCUS,
R1-BC-RESEARCH-QUESTIONS, R1-BC-GENERALIZATION, R1-BC-MODEL-STUDIES, R1-BC-DACBENCH, R1-WORKTREE-LIMIT (32), R1-LOCAL-BRANCH-LIMIT (20).
One Science role (`paperb-science`); the former Design and Science Review sessions stay retired. Paper B has absolute priority.
This section and the section "Queue 16 Dec" supersede every order, hold and signature instruction in the historical text below.

## Takeover reconciliation (16 Dec, 03:26–03:45 CET)

- Prior holder b0c505ad: no live Claude session, tmux session 33 absent. No `paperb-*` tmux session existed; no duplicate worker or Science process.
- Remote jobs: HTCondor 0 jobs for `dwong` on deepthought and deepthought2. No own Paper B process seen on deepthought, deepthought2, TASL-7 or
  dual-v100 (the known fake-llama pytest fixture PID 3951598 on deepthought is left alone). TASL-2 and Ada answer again since 16 Dec 23:03 (aliases tasl2, ada_server);
  TASL-2 was restarted about 19:30 CET and has no tmux session, so nothing of ours runs there. Ada holds the sessions perm, perm2, talent, which are not Paper B work of this round.
- Compute journal: phase idle, 482 intents (465 submitted, 11 present, 6 absent), no entry in status `intent`. Last job
  d3c-prod-r18-linux-receipts b ended in a STOP (test flake). Nothing is resubmitted by this takeover.
- Science cases: 20261216-dacbench-b-cpu-stage-v1 (design finding BLOCKED on launch details; no review) and -c- (request only, no finding) retained;
  process-pilot v1/v2 closed. A legacy id cannot be submitted again; B and C continue as separate new versions.
- Closed reads stay closed: gate (non-pass), C1. STOPs kept: digits Q2 freeze, D.3c production (P2).
- Worktrees 325/32 (full, additions frozen); local branches 20/20. `coord13` was clean at a16b12f6 and is reused as the Coordinator slot.
- The primary checkout stays at 6e2e57a18 with its index untouched; it is never used for publication.

## Queue 18 Dec 09:30 (history, superseded on 23 Dec)

| Role | Order | Notes |
|---|---|---|
| **Local** | `-74` add. 5 (§4F identities, disjointness, baseline identity) → `-80` (§4F launch binding review) → `-79` add. 5 (D.3c integration) | accepted: … -74 add. 4 (main a4c3262c6), -78 add. 11 (main e29e9eb33), -79 add. 4 |
| **Compute** | `-81` canonical lease-release module (§4F + D.3c) · `-77` add. 11 RELEASED (64-root pilot, one invocation) → `-75` add. 27 (one canonical isolation module) → `-76` (D.3c rev 6 waits Local) | accepted: … -75 r4 PASS, -75 add. 24–26 (§4F record rev 2, launch binding ce20f5a16), -76 rev 6, -77 add. 8–10 |
| **Writer** | idle (no open card) | accepted: … -25 (main d0316a5dd), -26 (manuscript main 4287bc499), -27 (main b04561362) |
| **Science** | no open request | §4A pilot result ACCEPT (N = 329); §4A confirmation v3 ACCEPT (1efcefb8…) |
| **Coordinator** | technical acceptance, merges, B stage packet, canon/COMPUTE.md update after compute -01, daily Chinese digest | |

Priorities: P0 = Paper B evidence, L1, M1, LeadingOnes, §4A, manuscript. P1 = outer-selection follow-up, M2, M3 pilot, Paper C low-cost CPU. P2 = D.3c and other extensions. If one large new experiment fits, it is §4A.
All cards dated before 16 Dec are historical unless named above.

**20 Dec 22:16 — Compute e91c30fdc/02e528457: A100-Q REV 3 complete (record + code 1723b966e, 35 pass, CPU rehearsal on frozen payload; G1 submit script for Coordinator; still open: live reads of PERIODIC_EXPR_INTERVAL/vacate latency/walltime clock/pool attribute, condor_chirp presence; isolation and continuity not established). Coordinator flag: G0 HOLDs on cgroup-v2 UNKNOWN policy → would consume a100q-01 by design → Local -80 add. 50 note. Compute 8733ae0ff NEMO2 L40S/H200 CPU prep step 1; 65d5a09ed W2 (e)+(f) at 35ecd4c02 (14 pass).** Handled tips: compute 65d5a09ed, local 64c1ec009, writer 027768237, infra 2178fc281.

**20 Dec 22:04 — Science TOpAS whole-card staged ACCEPT (design only; filed): S1 whole-card scheduler request ACCEPT, deployed exclusivity HOLD; S2 limited A100-Q observations ACCEPT conditionally, full isolation + all later GPU stages HOLD (need dated host-specific enforcement evidence; no admin contact authorized); S3 first-eviction STOP as failure handling only; S4 two-job design ACCEPT in principle, exact record REVISE (rev 3 content listed; 720 s max per job must be shown across all billable phases); S5 sequence ACCEPT, all later execution HOLD — A100 proof counterparts need separate funding (63,228 GPU-s ref; 0.746 s free → gap 63,227.254) and fresh identities; CPU cannot replace long GPU proofs. → Compute -75 add. 152. FORESEEABLE OWNER ITEMS beyond A100-Q: site enforcement evidence (admin contact) and A100 proof funding.** Handled tips unchanged.

**20 Dec 22:03 — Compute c7306055d: ledger line B4F-TOPAS-1350-20 committed once (cap 232,096; free before 90.746, after increment 1,440.746; earmark a100q-01-entry 720 + a100q-02-vacate 720; free 0.746; debited 0) — matches the allowance file. Science staged review claimed.** Handled tips: compute c7306055d, local 64c1ec009, writer 027768237, infra 2178fc281.

**20 Dec 22:02 — Runbook main 3afee9259 (B4F-TOPAS-1350-20). Science 20261220-4f-topas-wholecard-staged submitted (979bb52b). Compute 23fb6c388 add. 149 step 1 (DESIGN_149 W2 revised schedule/contract). BCW20 progress alert investigated: Writer round found no new released evidence to write (placement changes only); wait recorded until next round.** Handled tips: compute 23fb6c388, local 64c1ec009, writer 027768237, infra 2178fc281.

**20 Dec 22:00 — OWNER DECISION B4F-TOPAS-1350-20 (21:59 CET) PUBLISHED ONCE (reports/20261220-owner/OWNER_DECISION_B4F_TOPAS_1350_20.md; allowance reports/20261220-allowance/B4F_TOPAS_1350_ALLOWANCE.md; runbook on main): TOpAS A100 PRIMARY, Ada retained; +1,350 GPU-s ONCE for A100-Q (cap 230,746 → 232,096; free 90.746 → 1,440.746; earmark 2×720 stage-ordered; 0.746 left; reconciled, no gap); A100-Q funding deferral and blanket no-submission hold superseded for cleared stages; no admin contact. Science 20261220-4f-topas-wholecard-staged; Compute -75 add. 151 (ledger line once; A100-Q rev 3; NEMO2 L40S+H200 CPU prep; W2); Local -83 add. 11, -80 add. 50. Submission route: Coordinator submits Compute's frozen payload via existing authorized route (G1). Starts: ZERO.** Handled tips unchanged.

**20 Dec 21:57 — Owner evidence filed (reports/20261220-isolation/ETP_HTCONDOR_RULES_AND_SLOTS_2156_20261220.md): ETP rules (undated excerpt) — default one physical GPU, sharing opt-in via +RequestGPUMemoryMB, RequestGPUs=1, +RemoteJob=True, no fractional, keep NVIDIA_VISIBLE_DEVICES, remote jobs need +RequestWalltime; A100-Q rev 2 lacks +RequestWalltime and a site pin. 21:56 read: TOpAS 179 1 A100 + 4 CPUs, GPUMemoryMB undefined; NEMO2 4 H200 + 2 L40S unclaimed, no /ceph/srv (not authorized). Scheduler allocation ≠ enforceable isolation ≠ continuity. Compute -75 add. 150 (A100-Q rev 3 draft ad checks). No review/submission/contact/hold or budget change.** Handled tips unchanged.

**20 Dec 21:56 — Science isolation r2 REVISE (filed): W2(a) Ada CPU full-duration runs ACCEPT in principle (races split out; signal evidence contract; frozen limits; step/missing → INCONCLUSIVE; T 95 rehearsal only); W2(b) monotonic/clock-bound safeguard needed = frozen protocol change (proposal only); W2(c) BOTH long GPU proofs RETAINED; W1 serial gate ACCEPT conditionally (receipt replacement = explicit amendment); W3 amended (unsplit jobs exclusive 34,870 GPU-s). Funding note: fully billed 3,220 s W1 window + both long proofs = 64,428 vs 63,318.746 → shortfall 1,109.254 (billing rule = owner, only once an Ada reservation exists). Compute -75 add. 149; Local -80 add. 49.** Handled tips unchanged.

**20 Dec 21:52 — Compute b98533bb6 add. 146 (code 6f3876b59, 1013 pass): W2 full-duration CPU run design (runs A/B 30,604 s on Ada CPU in parallel, fault injections, independent clock recorder, proposed tolerances; finding: both watchdogs use CLOCK_REALTIME vs F); GPU-specific duration paths (one long GPU proof defensible if CPU runs PASS and common terminal behaviour age-invariant; zero needs aged-context evidence); W1 serial gate code (window 3,220 s → 1,200 GPU-s beyond R, unfunded if billed in full); W3 inputs → Science 20261220-4f-isolation-reassessment-r2 (d2814aba). Coordinator: W2 CPU needs no GPU line (add. 148). Owner-later: W1 billing rule; automated-gate protocol change.** Handled tips: compute b98533bb6, local 64c1ec009, writer 027768237, infra 2178fc281.

**20 Dec 21:47 — Progress alert SEG20 (60 min since 64c1ec009) INVESTIGATED: not stalled — Local is mid -83 add. 7/10 with four task-branch commits (736645f6f I1 observer + harness candidate 37dfc8f35; f75eea348 I3 state/restore; f654c4c49 Q8 draft; 71c8501f4 M1–M7 fixes, 21:45); coord/local delivery pending. Compute 85cee344e: add. 142 DONE (Q3 re-entry, Q4, Q5, Q7 inactive at c5f968ba5; 1002 pass) → Local cross-review when -83 delivers; Compute next add. 146.** Handled tips: compute 85cee344e, local 64c1ec009, writer 027768237, infra 2178fc281.

**20 Dec 21:21 — Compute fb3558f5e (add. 141 independent review of -83: ACCEPT WITH MINORS M1–M7, prototype scope, not integration clearance → Local -83 add. 10); c9583df72 (add. 143–145: records show no enforceable isolation on any route; TASL-7 production fit none; preflight STOP no route; GPU check STOP at budget gate); 13dd5e68a (add. 142 steps 1–2 at 81cb94493, Q4/Q5/Q7 inactive; Q3 next). TASL-7 PREFLIGHT completed by ONE Coordinator read 20:21:09Z (owner follow-up): access OK; device nodes 0666 (ModifyDeviceFiles 1); 3 other users logged in; GPU-group inference service present; Default mode, persistence off → ISOLATION FAILS as observed; all TASL-7 GPU checks held (isolation + budget gates). Compute -75 add. 147.** Handled tips: compute 13dd5e68a, local 64c1ec009, writer 027768237, infra 2178fc281.

**20 Dec 21:05 — Science isolation reassessment REVISE (filed): W2 REVISE — separate duration-dependent watchdog behaviour from GPU-specific containment; full-real-duration CPU runs of both watchdogs; both long GPU proofs remain binding until duration independence shown (1 or 0 long proofs only then); W1 compression ACCEPT conditionally (2,020 GPU-s R; table REVISE; 1 h only if overhead ≤ 1,580 s); W3 classify by endpoint (functional parts shareable after equivalence); production sharing viable prospectively under tests (3,600 watchdog incompatible with ladder); TASL-7 REJECT as replacement host, conditional engineering candidate; owner-reported exclusivity insufficient. Coordinator balance reconciliation filed (remaining 63,318.746; reserved 63,228; headroom 90.746; 60,294.746 and 63,198.746 explained; reservation billing open). Compute fe4a2ef7c F1/F2 fixed at 7854f96b2 (972 pass) → Local -80 add. 48 (re-check + isolation/release check design). Compute -75 add. 146. Writer 027768237 Dec 24 fallback branch 0b851a33b RECEIVED, kept separate, NOT merged or pinned (manuscript stays 5c4339f40).** Handled tips: compute fe4a2ef7c, local 64c1ec009, writer 027768237, infra 2178fc281.

**20 Dec 21:04 — OWNER APPROVAL B4F-PLACEMENT-20 (21:03 CET) PUBLISHED ONCE (reports/20261220-owner/OWNER_APPROVAL_B4F_PLACEMENT_20.md; runbook on main): TASL-7 RTX 4090 = preferred dedicated host for watchdog/containment/lightweight recovery checks (never the production stack) — Compute non-invasive preflight NOW (-75 add. 145, extends add. 144); CPU cluster for long simulations/fault injection/recovery equivalence (Local -83 add. 9 implementation; Compute scheduling/accounting); Ada primary production, A100 expansion/fallback. Dispatch on Science+technical+PLAN+identity+isolation+budget gates without further placement vote. Science disposition of host-specific checks via the SAME review 20261220-4f-isolation-reassessment. Starts: ZERO §4F starts. No new budget/borrowing/A100-Q/contact.** Handled tips unchanged.

**20 Dec 21:02 — Science 20261220-4f-isolation-reassessment submitted (ca16ac8d). Owner TASL-7 read-only facts (20:01:02Z: RTX 4090 sm_89, driver 580.196.07, Default, display off, 24,564 MiB total / 24,025 free, 0 apps; 59 GiB RAM, 288 GB disk) filed at reports/20261220-isolation/TASL7_READONLY_FACTS_20261220.md for the same review (no duplicate dispatch); proof portability vs production fit kept separate — pinned co-resident peak 30,709 MiB > 24,564 MiB, so production config does not fit. Compute add. 144 note.** Handled tips unchanged.

**20 Dec 21:01 — OWNER DIRECTIVE B4F-ISOLATION-REVIEW-20 (21:00 CET) RECORDED ONCE (reports/20261220-owner/OWNER_DIRECTIVE_B4F_ISOLATION_REVIEW_20.md): Science 20261220-4f-isolation-reassessment (W1 compress six short slots; PRIORITY W2 full-duration CPU watchdog tests + short real GPU tests vs two 8.5 h GPU proofs; W3/production timing classification and controlled sharing; TASL-7 RTX 4090 candidate; target 1–2 h exclusive on one card, held vs window separate); Compute -75 add. 144 feasibility from records only. Owner checking TASL-7 live inventory — NO role polls TASL-7. No launch/contact/spending/protocol change.** Handled tips unchanged.

**20 Dec 20:55 — Published site rules checked (2 public web searches, no contact): reports/20261220-isolation/PUBLISHED_SITE_RULES_20261220.md — TOpAS ETP-owned/GridKa-run with backfill preemption; MPS GPU sharing tested at ETP (risk to whole-card exclusivity); HTCondor cgroup-v2 BPF limiter covers other jobs only, not local sessions/privileged paths, and can fail to attach. None meets Science item 4; status blocked on new evidence.** Handled tips unchanged.

**20 Dec 20:54 — OWNER DECISION B4F-NOCONTACT-20 (20:53 CET) RECORDED ONCE (reports/20261220-owner/OWNER_DECISION_B4F_NOCONTACT_20.md): both administrator inquiries HELD (Ada reservation rev 3a, TOpAS enforcement); no contact/booking/commitment; +0.375 GPU-h deferred; no A100-Q submission; caps and long-proof reserves intact; checkpoint engineering continues in cleared CPU scope, proposed changes separate, no frozen pin change; read-only non-contact isolation evidence only; Writer prepares narrower Paper B claims for 24 Dec; §4F not cancelled. Acknowledged: Local -83 add. 8, Compute -75 add. 143, Writer -28 addendum, Coordinator published-site-rules check. Coordinator's pending owner question on external contact WITHDRAWN (answered).** Handled tips unchanged.

**20 Dec 20:49 — Science checkpoint packet ACCEPT (design; filed): fixture disposition accepted (criteria 1–2 pass on compared fields; 3 prototype; 4–5 partial; 8 FAILS on deadline carry; 9 open); binding Q1–Q8 resolutions (I1 observer after full durable commit, no frame inspection = harness pin change; I3 state/restore; same-attempt re-entry; carried 3,600 allowance with no renewed margin; nonterminal paused disposition; cross-route registry; failed recovery = stopped first cause; Q8 prospective allocation/analysis amendment). Next gate: integrated cleared-CPU candidate in Stage 0. Split: Local -83 add. 7 (I1, I3/Q2, Q8 draft); Compute -75 add. 142 (Q3–Q7) after add. 140 and 141.** Handled tips unchanged.

**20 Dec 20:46 — Local 64c1ec009: -83 CONSOLIDATED PACKET (batches 1–3, code ce5cfafdc, 151 pass): equivalence on every intact CPU case; every non-intact case refuses; 6 design blockers (Q1 no post-commit hook/I1 harness pin; Q2 meter export/restore — option-(b) reservation loss changes ending; Q3/Q4 3,600 card-s deadline restarts per segment admission; Q5 no pause settlement kind; Q7 refusal must settle as unit stop; Q8 exposure non-neutral). Routed: Science 20261220-4f-checkpoint-packet-review (617cb603) + Compute independent technical review -75 add. 141 (after add. 140).** Handled tips: compute 23fb34ffc, local 64c1ec009, writer e8c1dbdb1, infra 2178fc281.

**20 Dec 20:36 — Local 2ced8f97b -80 add. 47 at 4e0aa53a7: ACCEPT WITH MINORS (F1 layer-3 threshold vs F+TAIL_S; F2 two settlement paths without accounting version) → Compute add. 140; Local now finishing -83 matrix. Writer e8c1dbdb1 (E.1 cost of filtering; manuscript 5c4339f40): numbers match d3_analysis contrasts[0] → PUBLISHED.** Handled tips: compute 23fb34ffc, local 2ced8f97b, writer e8c1dbdb1, infra 2178fc281.

**20 Dec 20:05 — Local debfbedd5 -83 batch 2 at 264ef1ad5 (98 pass): clock fields not decision-effective (0/16, planted control caught); dropped-field matrix (silent losses named; restore all + assert); fenced ownership/eviction/admission prototype (8 racing → 1 owner; 8 lanes vs cap 3 → 3); I1 harness post-commit hook proposal (pin change → Science with complete matrix). → add. 6: finish matrix + consolidated packet, then -80 add. 47. Compute 23fb34ffc: A100-Q rev 2 (funding deferred, nothing submitted).** Handled tips: compute 23fb34ffc, local debfbedd5, writer 03468cda9, infra 2178fc281.

**20 Dec 19:57 — Science A100-Q draft REVISE (filed): keep 2 single-use jobs but DEFER FUNDING pending a credible route to independent exclusion; without dated attributable site evidence (enforced exclusivity vs other jobs/local sessions/containers/privileged paths, independent fence through post-release idle) A100-Q clears none of items 5–7; no non-assigned device opens; hold on first eviction; 1,440 GPU-s exceeds headroom (≤ 90.746 s available; long-pair reserve cannot be raided). No Ada CPU attempt 3; A/S/δ provisional; revalidate on A100. → Compute add. 139 (rev 2, nothing submitted). §4F GPU now blocked on BOTH routes by owner-reserved external contact (Ada reservation request held unsent; TOpAS site evidence = admin contact) → owner question.** Handled tips unchanged.

**20 Dec 19:55 — Compute 4efb5e551: Ada CPU A/S/δ attempt 2 STOP (paperC/seeds missing from payload; zero exposure; rehearsal ran only the probe; corrected run would cover 2/7 tasks, OpenML caches lack features/qualities) — NO attempt 3. 67c3d06f4: 919 pass at 4e0aa53a7 (→ -80 add. 47). 55a83f5ba: A100-Q DRAFT (2 jobs, 1,440 GPU-s reserved; G3 outer exclusion NOT establishable in-job → needs site evidence; G9 unfunded inside cap without reallocating an Ada line; G1 missing) → Science 20261220-4f-a100q-draft-review (also: whether any further Ada CPU attempt). Writer 03468cda9 (A.8–A.10 first disagreement, retry scope; manuscript 631cfbc05): Tier D → PUBLISHED.** Handled tips: compute 55a83f5ba, local b6cb8aae4, writer 03468cda9, infra 2178fc281.

**20 Dec 19:39 — Compute 7f379138c (add. 138: T1 accounting version v1 default / v2-t1 exclusive, W1 race tests, code f53db9877, inactive) and ce4f0157c (G5 ladder→HTCondor limits module 847790dee, inactive; finding: an A100 span needs R−T ≥ 299 s, so Ada (t0,T,R) plans do not carry over) → Local -80 add. 47 after -83 batch 2. Ada CPU attempt 2 still to be read.** Handled tips: compute ce4f0157c, local b6cb8aae4, writer aada4fbad, infra 2178fc281.

**20 Dec 19:25 — Compute b1e5a3322: Ada CPU-only A/S/δ attempt 2 submitted once (tmux pbc-20261220-75-r178-ladder-a2-01e23e4cc); health clear; read next turn; no attempt 3.** Handled tips: compute b1e5a3322, local b6cb8aae4, writer aada4fbad, infra 2178fc281.

**20 Dec 19:24 — Local b6cb8aae4 -80 add. 46: ACCEPT Compute's add. 45 fixes + add. 129 code at 01e23e4cc (11/11; no regression; 3 new non-passes loopback-only; checkpoint interfaces I1/I3/I5 noted) → Local next -83 batch 2. Compute 5d13c652c: add. 137 condition 1 met (probe proved with AR_HARNESS_ROOT unset; attempt-2 payload built); health 'Unresolved submit >5min' = attempt 2 in flight awaiting its read (reconcile, never replay).** Handled tips: compute 5d13c652c, local b6cb8aae4, writer aada4fbad, infra 2178fc281.

**20 Dec 19:16 — Science clock-map ACCEPT (filed): T1 default-path release charge prospectively at next authorized change, no retroactive change, accounting version recorded; W1 inner timeout left as shadowed safeguard + expiry race tests; K: real-controller trace of worker_seconds_used/input_hash under timing perturbations, decision-effective clock value blocks equivalence. Compute -75 add. 138; Local -83 add. 5.** Handled tips unchanged.

**20 Dec 19:16 — Writer aada4fbad (A.9 planned K−P selector contrast; manuscript a36d36844): Coordinator Tier D check vs PREDICTION_AND_ANALYSIS rev 4 → PUBLISHED (FF + pin). Compute c97b284da: A100 Stage 0 correction from r4 PASS 760398 (G8 co-resident peak 30,709 MiB closed, G10 SO_REUSEADDR fixed in r4, spend 3,024 s already in ledger, G6 driver 610.57.04 read for 19 Dec; G1 open, G2/G3 A100-Q, G7 FLA CPU fallback observed).** Handled tips: compute c97b284da, local 5b3a506b9, writer aada4fbad, infra 2178fc281.

**20 Dec 19:13 — Compute 7a8bdbfe0 clock map (T1 default-path teardown uncharged; W1 inner timeout unreachable; no reset; endpoints vs proofs separated; clock_state() for -83) + 905 pass at 1b9ba6e89; 03b5c9ad9 A100 Stage 0 plan (G1 DeepThought access MISSING in worker: supervisor provisions only Ada socket → owner decision; G2–G10); 8683aad3d Ada CPU A/S/δ attempt 1 STOP at probe (AR_HARNESS_ROOT unset; zero exposure) → add. 137 authorizes attempt 2 once after a real unset-env probe proof, no attempt 3. Local 5b3a506b9 -83 batch 1 (59 pass; stable control; no divergence in 20 matched cases; refusals incl. in-flight loss) → add. 4 (-80 add. 46 first, then batch 2). Science 20261220-4f-clock-map-review submitted.** Handled tips: compute 8683aad3d, local 5b3a506b9, writer 4bc70d80b, infra 2178fc281.

**20 Dec 18:50 — Science A100 multicard review ACCEPT (DESIGN ONLY; filed): Stage 0 cleared preparation (Compute access/nodes/enforcement/accounting/pins/costs; Local -83 matrix, clocks, cross-site ownership/admission) → Stage A100-Q (FIRST Science acceptance before ANY A100 GPU submission; isolation exit: effective device denial by controlled tests, AssignedGPUs insufficient) → A100 containment/timing → deployed equivalence/comparability (bridge before pooling) → §4F evidence. Allocation prebound; recovery extends SEGMENT-20 (fenced generation, no uncontrolled requeue). Open: A100-Q allowance within unchanged engineering cap (remainder earmarked for Ada; 90.746 GPU-s headroom) — Compute to state; may need owner. Compute -75 add. 136; Local -83 add. 3.** Handled tips unchanged.

**20 Dec 18:47 — Runbook main a056cc796 (B4F-A100-20). Owner host evidence for add. 135 (18:46, local .work-edits/unified-coordination/topas-20261220-0lZ7nT.slots): 3×8 A100, zero allocatable, AssignedGPUs visible, startd remote config query failed on all three → device enforcement UNKNOWN; summary added to -75 add. 135 (raw network details kept local).** Handled tips unchanged.

**20 Dec 18:46 — OWNER DECISION B4F-A100-20 (18:45 CET) PUBLISHED ONCE (reports/20261220-owner/OWNER_DECISION_B4F_A100_20.md; runbook on main): TOpAS HTCondor A100 migration now (Compute -75 add. 135, short separate item, Ada kept as fallback); -83 continues + lanes/eviction/aggregate admission (Local -83 add. 2); multi-card distinct starts, one atomic claim per start, no platform pooling without Science; global caps unchanged (eng 64.096111 GPU-h, prod 260, refits 2, audits 48 CPU-h) with worst-case reservation; Science design review 20261220-4f-a100-multicard-review; launch on applicable Science stage acceptance + existing gates without another routine owner vote. **24 Dec CHECKPOINT REGISTERED: reports/20261224-checkpoint/CHECKPOINT_REGISTRATION.md — at the first Coordinator review on 24 Dec (Berlin) write CHECKPOINT_20261224.md and report.** No admin contact, no budget increase.** Handled tips unchanged.

**20 Dec 18:43 — Writer 4bc70d80b (B paired outcomes, manuscript 867d7f4e7): Coordinator Tier D check — all numbers match accepted Local -66 (c81dd882b) and the primary gate review; PUBLISHED paper_B_manuscript main → 867d7f4e7 (FF), research main pin updated. Compute 66f8c5d19: add. 132 step 5 Ada CPU-only A/S/δ run submitted detached (tmux pbc-20261220-75-r178-ladder-01e23e4cc).** Handled tips: compute 66f8c5d19, local 311e81aae, writer 4bc70d80b, infra 2178fc281.

**20 Dec 18:41 — Science segment-checkpoint criteria ACCEPT (filed; prospective): exact ordered event-level comparison at every decision; recovery invariant; prebound outcome-independent trigger with exposure tables; minimum CPU matrix incl. repeated uninterrupted controls (unstable control → unresolved); negative tests; missingness; accounting (no allowance reset, waiting consumes deadline slack, segmentation alone cannot clear the held-time deficit); CPU agreement = fixture-level only; proofs keep hard deadlines. Local -83 add. 1; Compute -75 add. 134.** Handled tips unchanged.

**20 Dec 18:40 — Compute ba957f79a: add. 45 fixes + add. 129 code items at 01e23e4cc (inactive; 901 b4f pass) = add. 132 steps 2–4 → Local -80 add. 46 re-check after -83 first evidence. Next Compute: add. 132 step 5 (Ada CPU-only A/S/δ run) and add. 133 clocks.** Handled tips: compute ba957f79a, local 311e81aae, writer 2629b2b82, infra 2178fc281.

**20 Dec 18:39 — B4F-SEGMENT-20 dispatched: runbook section on main eec58f60f; Science 20261220-4f-segment-checkpoint-criteria submitted (750f73f3); Local picked up (queue check 18:39); Compute retry turn 17:35Z committed add. 131 ledger line 5201337a5 (+120 once; increment 63,528; left 63,318.746; headroom 90.746) = add. 132 step 1.** Handled tips: compute 5201337a5, local 311e81aae, writer 2629b2b82, infra 2178fc281.

**20 Dec 18:37 — OWNER DECISION B4F-SEGMENT-20 (18:36 CET) PUBLISHED ONCE (reports/20261220-owner/OWNER_DECISION_B4F_SEGMENT_20.md; runbook section on main): keep the K−P primary and all rules; separate scientific endpoints from containment/timing proofs; trace and fix the 3,600 s watchdog and the 600 s worker cutoff separately; PRIORITY decision-boundary checkpoint prototype + matched CPU tests; exclusive GPU only for timing-dependent tests. Assigned: Local -83 (checkpoint feasibility, CPU prototype, matched split vs uninterrupted tests), Compute -75 add. 133 (clock paths alongside add. 132), Science 20261220-4f-segment-checkpoint-criteria. No GPU, spending, Ada contact, reservation or new proof.** Handled tips unchanged.

**20 Dec 18:33 — Compute turn (16:32:54Z) exceeded the 60-min CLI limit with no commit; supervisor retry 1/3 (reconcile first). Investigation: add. 129+130+131 taken as one turn. Compute -75 add. 132: commit per step (ledger line; 130 part 1; 130 part 2; 129 code + detached full suite; detached Ada CPU run), ≤ 30 min each. No restart by the Coordinator.** Handled tips unchanged.

**20 Dec 18:28 — Science fixed-opportunity sharing feasibility (design only, filed): controlled sharing feasible IN PRINCIPLE for separately defined non-timing endpoints only under a verified FINITE operating envelope; literally uncapped wall time incompatible with containment, settlement and spending; the current protocol cannot support the separation (ladder fails ×1.5 by 5,167.978 s and ×3 by 40,232.956 s; co-tenancy can alter decisions or remove K/P endpoints via the sidecar without any timeout; order imbalance at N=21). No protocol change. Ledger clarification appended to B4F-01C-120 file (3,024 pre-increment; 209.254 against increment).** Handled tips unchanged.

**20 Dec 18:27 — Local 311e81aae: Writer 2629b2b82 ACCEPT (numbers traced; sign never misprinted; N1 1,353/6,423 is a reported count from RECORD.md, already printed and labelled per ruling; N2 stale evidence-map rows replaced; N3 empty scratch dir). PUBLISHED: paper_B_manuscript main → eef489279 (FF); research main 3d9d4e770 pins it. Compute: no commit since 17:29 (turn started 17:32); within rule, watching.** Handled tips: compute 5b5f06270, local 311e81aae, writer 2629b2b82, infra 2178fc281.

**20 Dec 18:25 — OWNER DECISION B4F-01C-120 (18:24 CET) PUBLISHED ONCE (reports/20261220-owner/OWNER_DECISION_B4F_01C_120.md): items 2+3 only — one proof-01c-t95-injob (T 95/R 120, in_job alone, zero retries, before 02c) and exactly +120 GPU-s once (increment 63,528; left 63,318.746; programme at R 63,228; headroom 90.746; cap 64.096111 GPU-h displayed, seconds govern); Ada request HELD unsent, no contact/booking; Science design-only feasibility 20261220-4f-fixed-opportunity-sharing-feasibility. Blockers: exclusive capacity (route B unsent), pre-receipt prerequisites (Local NOT ACCEPT add. 45 fixes, L1/R1/R2, F6, A/S/δ on Ada), ledger line. Compute -75 add. 131.** Handled tips: compute 5b5f06270, local 9b8dd48f5, writer 2629b2b82, infra 2178fc281.

**20 Dec 18:21 — Writer 2629b2b82 (B decision comparisons, Figure 4 panels, corrected score sign; manuscript eef489279) → Local -82 evidence check (new numbers). Compute -75 add. 129/130 in progress (no commit since 17:29; within the 60-min rule).** Handled tips: compute 5b5f06270, local 9b8dd48f5, writer 2629b2b82, infra 2178fc281.

**20 Dec 17:51 — Local 9b8dd48f5: ladder/controller at 2b14dd15f NOT ACCEPT (inactive code; L1, L2 settle deadline; C1 respawn of running start; C2 STOP ignored by supervise/close_span; C3 leader-only kill confirmation; C4 first-cause ordering; C5 scorable after unit error; C6 audit-guard STOP invisible; C7 _isolated_only too broad; G1 no fsync; D1 damaged journal crash). Compute -75 add. 130 (fix with add. 129 code items, then one Ada CPU-only A/S/δ run).** Handled tips: compute 5b5f06270, local 9b8dd48f5, writer b84fa3595, infra 2178fc281.

**20 Dec 17:33 — Writer b84fa3595 (BC-WRITE-20 follow-up, prose only): Coordinator Tier D check at merge (finite verification arithmetic matches ESYN_VERIFICATION_VALUE_20261129; no new result; N1 scratch moved; N2 overlap recorded as author decision). PUBLISHED: paper_B_manuscript main → 6696f5a6f (FF); research main 84968f5f8 (merge 09e7cad58; pin → 6696f5a6f). Writer standing card continues.** Handled tips: compute 5b5f06270, local 3b4de86d6, writer b84fa3595, infra 2178fc281.

**20 Dec 17:32 — Science ladder-r4 REVISE (filed): ladder + controller design adopted conditionally; A, S, δ must be established on the bound Ada path (Mac observations insufficient); 3,600 s watchdog still defeats both plans → wire held-card ceiling; release table off by 6 s; r5 rebinding to final analysis digest; D18 unreachable on exclusive path; order rule accepted in principle (freeze N + roster); D19 needs cross-arm service isolation; site billing (item 2) waits on owner reservation decision. ×1.5 falls short by 5,167.978 s. Compute -75 add. 129 (incl. one Ada CPU-only measurement run).** Handled tips unchanged.

**20 Dec 17:31 — Compute 5b5f06270 (add. 128: ladder, durable journals, independent controller, D15 order rule, scoring gate at 2b14dd15f, inactive; 873 b4f pass) → Local -80 add. 45 + Science 20261220-4f-share1-ladder-r4.** Handled tips: compute 5b5f06270, local 3b4de86d6, writer 8003b7038, infra 2178fc281.

**20 Dec 17:09 — Local 3b4de86d6: Writer -28 delivery ACCEPT (builds reproduce, evidence traced, anonymity clean; N1 scratch dir, N2 B/C overlap author decision, N3 spot checks + C AI disclosure open). PUBLISHED: paper_B_manuscript main → c884056b8 (FF); research main 8206ef344 = merge of 2f3767b55 (standalone Paper C + anonymous PDF) with papers/manuscript pin 4287bc4 → c884056b8. Writer standing card continues.** Handled tips: compute ae291e953, local 3b4de86d6, writer 8003b7038, infra 2178fc281.

**20 Dec 16:58 — Writer 8003b7038 (BC-WRITE-20 first delivery): B revised (paper_B_manuscript c884056b8, both variants 8/58 and 8/56 pp), C standalone LaTeX + anonymous PDF (Agent_paper_B 2f3767b55, 6/10 pp), simulated ICML reviews; standing card stays open → Local -81 independent technical check. Science share1 trace r3 REVISE (filed): deadline ladder B = F − 60 − S − δ; durable persistence + surviving controller; D15 order correction; sidecar fallback → arm missing, any missing K/P suppresses primary; D10/D13/D14/D16/D17 adopted; site billing reconciliation with the Coordinator → Compute -75 add. 128.** Handled tips: compute ae291e953, local 22ad4eeb4, writer 8003b7038, infra 2178fc281.

**20 Dec 16:54 — Writer pickup of BC-WRITE-20 standing card VERIFIED (pane working: canon SOUL at 0202e5bfd, Paper C sources, rendered pages); progress-input BCW20 wait cleared. Compute ae291e953 (add. 127: trace/fixtures r3, 842 b4f pass; escalations: K/P-only sidecar exposure is an existing 8h r3 asymmetry; OOM rule identical across arms) → Science 20261220-4f-share1-trace-r3.** Handled tips: compute ae291e953, local 22ad4eeb4, writer f3e873569, infra 2178fc281.

**20 Dec 16:31 — Science share1 trace/fixtures REVISE (filed): no shared GPU operation qualifies; all remaining GPU stages timing-sensitive on route B; fixed-input post-hoc CPU analysis insensitive in principle; open items: 3,600 s cutoff vs priced unit, attempted vs answered-call denominators, token totals hard vs assumed, 80-send anomaly, per-arm records, boundary gaps, end-to-end symmetric suppression; design findings (K/P-only sidecar failures; worker OOM changed L's score) flagged. Compute -75 add. 127.** Handled tips unchanged.

**20 Dec 16:28 — Compute a00bcdf45 (add. 124 item 1: four-arm timing trace and fixtures to Science item 1/6 standard) → Science 20261220-4f-share1-trace-fixtures. Compute 80ad7498c (add. 126: reservation rev 3a with the six-slot W1, HELD; pre-receipt prerequisite table). Writer: standing card picked up at its next fixed queue check (~16:44 CET); progress-input BCW20 active with an external wait until then.** Handled tips: compute 80ad7498c, local 22ad4eeb4, writer f3e873569, infra 2178fc281.

**20 Dec 16:26 — OWNER DIRECTIVE BC-WRITE-20 PUBLISHED: canon/agents/writer/SOUL.md standing whole-manuscript section on main 0202e5bfd (owner's local text verbatim, plumbing commit on origin/main f9c235462); standing queue entry tasks/writer/20261220-28-bc-write-20-standing-manuscript.md (never closed; counts as the 'next independent assigned card' in the live wake prompt, reconciling its no-card exit); existing Writer signalled, no new launch. Writing only. Pending owner questions on §4F reservation (rev 3a / proof-01c / +120 GPU-s) unchanged.** Handled tips unchanged.

**20 Dec 16:10 — Science reservation-draft r3 ACCEPT (filed): rev 3 ready for OWNER consideration (held); fresh in-job proof REQUIRED (carry-over unestablished) — owner authority, new unique ID, T 95/R 120, zero retries, ≥ 29.254 GPU-s more + overhead; W1 becomes six serial hourly slots (fresh in-job → 2c → 3b–6b); all pre-2c prerequisites before the first new receipt; full-window billing would exceed balance by 33,401.254 GPU-s — charges and payer to be confirmed. Compute -75 add. 126 (rev 3a W1 variant + prerequisite table, held). OWNER asked: send request? authorize fresh in-job proof + budget?** Handled tips unchanged.

**20 Dec 16:08 — Compute 8abf84e29 (add. 123: four-arm timing trace, delay/failure fixtures at 32654d7d2, 801 b4f pass, classification proposal, delta list) and e53fee134 (add. 124 items 2+3: reservation rev 3 HELD; 1b carry-over NOT shown — reservation cgroup, monitor and GPU under policy need a run → fresh in-job proof would need owner authority and ≥ 29.254 GPU-s beyond headroom). Item 1 (trace/fixtures to the share1 item 1/6 standard) in progress. Science 20261220-4f-ada-reservation-draft-r3 submitted.** Handled tips: compute e53fee134, local 22ad4eeb4, writer f3e873569, infra 2178fc281.

**20 Dec 15:38 — Local 22ad4eeb4: reservation admission guard at 21dfb92d8 ACCEPT (code; inactive); add. 44 SHARE-1 table of checks that would/would not change (nothing relaxed). Compute -75 add. 124 in progress.** Handled tips: compute a0032c72c, local 22ad4eeb4, writer f3e873569, infra 2178fc281.

**20 Dec 15:29 — Science share1 timing-sensitivity REVISE (filed): ALL remaining §4F stages timing-sensitive as designed (proofs incl. 2c — deadlines decide verdicts; calibration; qualification; rehearsal and production on unsplit deadline-bounded paths; ×1.5 stress ≈ 35,065 s vs 30,579 s); only separately verified fixed-opportunity operations could share; no shared stage cleared; route B for sensitive operations; shared admission and rev 3 deltas specified; exit tests at ×1.5/×3 incl. asymmetric delays. Compute -75 add. 124 (trace + fixtures to item 1/6 standard; reservation rev 3 held; 1b matched comparison vs final guarded launch).** Handled tips unchanged.

**20 Dec 15:25 — Science reservation-draft r2 REVISE (filed): expiry → administrator incident custody, no restoration on elapsed time alone; per-proof checks; 1b carry-over needs a matched comparison against the final guarded launch, else owner authority for a fresh in-job proof (≥ 29.254 GPU-s more). Reservation request HELD under B4F-SHARE-1: it is revised and put to the owner only for stages Science 20261220-4f-share1-timing-sensitivity classes as timing-sensitive. No external send.** Handled tips unchanged.

**20 Dec 15:25 — OWNER DIRECTIVE B4F-SHARE-1 (15:24 CET) PUBLISHED ONCE (reports/20261220-owner/OWNER_DECISION_B4F_SHARE_1.md): prospective; controlled sharing for §4F stages Science clears as timing-insensitive (attributed cleanup, no preempting/waiting on others, continuous privacy-preserving recording, safe yield); verified exclusivity only for timing-sensitive work; flagged timings excluded from comparisons with symmetric pre-frozen handling; 1b recorded, 2b FAIL, only 2c new; budgets/STOPs/§4A/D.3c unchanged; no external send (reservation draft held), no duplicates, no new spending. Supersedes B4F-2B-180 item 3 for non-time-sensitive work. Compute -75 add. 123 (trace + delay/failure fixtures + classification proposal, CPU); Local -80 add. 44. Science 20261220-4f-share1-timing-sensitivity submitted.** Handled tips: compute a0032c72c, local 5b0bafe9b, writer f3e873569, infra 2178fc281.

**20 Dec 15:23 — Compute a0032c72c: reservation request rev 2 + admission guard 21dfb92d8 (inactive; 778 b4f pass) + 1b portability (index 5 = index 6 on every named attribute; implementation changed by the guard). Science 20261220-4f-ada-reservation-draft-r2 (rev 2 + 1b carry-over); Local -80 add. 43 (guard).** Handled tips: compute a0032c72c, local 5b0bafe9b, writer f3e873569, infra 2178fc281.

**20 Dec 15:10 — Science reservation-draft REVISE (filed): two conditional windows only (W3 indicative, production excluded); W2 transition ≤ 74 min 56 s; no holiday restoration exception; exclusion to the identified reservation/workload (not just uid); mandatory dated policy + denial evidence; protection through written hand-back; reservation charges and payer confirmed before commitment (charging full W1+W2 would exceed the allowance by 33,401.254 GPU-s); admission guard selected UUID = reservation UUID at actual binding; 1b carry-over to index 5 needs a portability comparison, else index 6 or fresh in-job proof. Compute -75 add. 122.** Handled tips unchanged.

**20 Dec 15:09 — Local 5b0bafe9b: occupancy diagnostic/monitor/rule at 182da5b23 ACCEPT (F1–F4, M1, M2 closed; matches missing-data rule r3). Still inactive; F6 tolerance OPEN blocks exposure. Science reservation-draft check pending.** Handled tips: compute f573782de, local 5b0bafe9b, writer f3e873569, infra 2178fc281.

**20 Dec 15:08 — Compute f573782de: Ada reservation request draft (NOT sent): card index 5 GPU-5357dc5f / PCI A1:00.0 / 195:7 verified anew; W1 22 Dec 07:30–14:30Z (2c + 3b–6b), W2 23 Dec 05:30Z – 24 Dec 01:20Z (long pair), W3 placeholder; cgroup v2 device denial or durable node restriction; reserved-unused time not charged by the ledger; binder must refuse a non-reserved UUID. Science 20261220-4f-ada-reservation-draft submitted (gate fit; card 5 vs 6 for 1b carry-over; admission condition). Goes to the owner after the ruling.** Handled tips: compute f573782de, local 5508cd649, writer f3e873569, infra 2178fc281.

**20 Dec 15:02 — Science isolation-route ACCEPT (filed): neither route cleared today; prefer route B (Ada administrator reservation: named host/UUID/PCI/minor, exact UTC windows with margins, exclusion across sessions/containers/privileged workloads surviving node recreation, outer reservation through hand-back, read-only verification every use; Default mode and both services kept); route A (TOpAS) needs containment redesign, fresh in-job and external proofs, 1b not carried over; site statement alone insufficient. Compute -75 add. 121: draft the reservation request for the owner, verify card identity read-only. Local -80 add. 42 pending.** Handled tips unchanged.

**20 Dec 14:59 — Compute 26afb9be5: occupancy F1–F4 (+M1, M2) fixed at 182da5b23 (inactive) → Local -80 add. 42 re-check. Compute 6506c1bad: B4F-2B-180 ledger line committed once (cap 64.062778; left 63,198.746; headroom 90.746); reconciliation 0 pending intents, no proof-2c receipt; Ada facts (Default mode, /dev/nvidia* 0666, ModifyDeviceFiles=1); HTCondor not reachable from Compute. Coordinator ran the read-only HTCondor queries once from the deepthought submit host (abecadc9a facts): TOpAS A100 dynamic slots assign 1 GPU per job, driver 13.3, startd config not remotely readable (device hiding, local logins, hand-back unverified), nearly fully claimed; deepthought2 HIDE=true but local users not stopped. No route verified exclusive. Science 20261220-4f-isolation-route submitted.** Handled tips: compute 6506c1bad, local 5508cd649, writer f3e873569, infra 2178fc281.

**20 Dec 14:40 — Science missing-data rule r3 ACCEPT (filed): Compute rev 3 at 5d5ed57b6 adopted as the prospective §4F design draft; F1–F9 must be resolved and frozen and implementation verified before exposure; F6 (tolerance T) still OPEN. Pending: Compute add. 119 (Local F1–F4) and add. 120 (isolation, HTCondor first).** Handled tips unchanged.

**20 Dec 14:39 — OWNER DECISION B4F-2B-180 (14:38 CET, chat; owner coordinator.md) ACKNOWLEDGED ONCE: §4F engineering cap +180 GPU-s exactly → 64.062778 GPU-h (increment 63,408 GPU-s; left 63,198.746; remaining program at R 63,108; headroom 90.746); 1b PASS kept, 2b FAIL/STOP/evidence/debit preserved; ONE fresh external-alone T 95 / R 120 attempt bound as `proof-02c-t95-external` (no replay; failure = STOP → owner; receipt only after exclusivity verified); isolation: scheduler with enforceable GPU exclusivity, HTCondor first, equivalently verified exclusive reservation acceptable, no shared fallback, never disturb others or change privileged settings, protect §4A; 3b–6b held. Supersedes the 0.1 GPU-h proposal. Isolation status: not yet verified (Ada Default mode; HTCondor deepthought2 had local non-HTCondor processes). Compute -75 add. 120 (read-only isolation check). VERITAS separate. Missing-data rule rev 3 (Compute 5d5ed57b6) to Science.** Handled tips: compute 5d5ed57b6, local 5508cd649, writer f3e873569, infra 2178fc281.

**20 Dec 14:35 — Local 5508cd649: occupancy code at 3ad517e9c NOT ACCEPT, F1–F4 (pid reuse → false foreign/own_released; monitor restart trusting own gap records; wall-clock gap detection; edge overlap not invalidated). Compute -75 add. 119 (fix with rev 3, CPU only). Owner: isolation route + 0.1 GPU-h pending.** Handled tips: compute 1d9604744, local 5508cd649, writer f3e873569, infra 2178fc281.

**20 Dec 14:33 — Science missing-data rule r2 REVISE (filed): two amendments only (F6: unresolved fields block exposure, U = used − baseline − own > T invalidates, no fallback; item 4: late detection needs independent onset-after-endpoint evidence, clean poll insufficient); rest accepted. Compute -75 add. 118. Owner: isolation route + 0.1 GPU-h pending.** Handled tips unchanged.

**20 Dec 14:32 — Compute 1d9604744: missing-data rule rev 2 (Science items 1–7; m = 0 STOP; 10 % removed; 16 MiB left open with measured facts). Science 20261220-4f-missing-data-rule-r2 submitted. Local -80 add. 41 review pending. Owner: isolation route + 0.1 GPU-h pending.** Handled tips: compute 1d9604744, local ad9a3b2b2, writer f3e873569, infra 2178fc281.

**20 Dec 14:27 — Science missing-data rule REVISE (filed): whole-span invalidation from occupancy records before outcomes; paired K–P omission, no replacement; campaign STOP at first invalid span (m = 0) → owner; invalid calibration unit blocks sample-size freeze; conditional complete-pair summaries + worst/best bounds over N; 10 % threshold rejected; 16 MiB tolerance unapproved. Compute -75 add. 117 (rewrite, CPU only). Owner: isolation route + 0.1 GPU-h still pending.** Handled tips unchanged.

**20 Dec 14:25 — Compute acf7f11cb: isolation facts (Ada cards 4–7 compute mode Default; uid not root; other users' pids attributable by uid/start/cgroup; Ada not an HTCondor node; HTCondor slots do not stop local non-HTCondor users on the physical card — deepthought2 L40S carried two local processes), owned-resource diagnostic + continuous occupancy monitor + foreign-occupancy rule at 3ad517e9c (inactive), missing-data rule draft. Local -80 add. 41 review; Science 20261220-4f-missing-data-rule submitted. progress-input delivery 4F recorded (commit title not matched by watcher regex). Owner decisions pending: isolation route, +0.1 GPU-h.** Handled tips: compute acf7f11cb, local ad9a3b2b2, writer f3e873569, infra 2178fc281.

**20 Dec 14:09 — Science proof-2b co-tenant ESCALATE (filed): 1b pass stands; 2b FAIL/STOP stands; fresh external-alone T 95 proof required; whole-card drain/release/settlement/idle criteria stay; owned-resource diagnostic (fail-closed unknown occupancy, diagnostic only); enforceable GPU isolation (admin/scheduler or equivalently isolated placement) for proofs and production; continuous privacy-preserving occupancy monitoring; foreign occupancy → stop, invalidate, symmetric missing-data rule; 89.254 GPU-s shortfall + isolation + fresh attempt → OWNER. Compute -75 add. 116 (CPU-only monitor/diagnostic, isolation facts); GPU held.** Handled tips unchanged.

**20 Dec 14:06 — PROOF 2b STOP (Compute c6e69a7b2): 17/20; every own containment item passed (TERM at F, cgroup empty F+3.1, tree gone F+3.4, own CUDA memory 0, release F+11.1, settlement within R, in-job inert, UUIDs bound); drain_by_F+15, settled_ok, card_idle_after FAIL because another user's process appeared on leased card 6 during the hold (Ada has no exclusive compute mode); billed 107.989 card-s; ledger 3,233.254 charged, increment 63,018.746 left (89.254 s short of all remaining proofs at R). Science 20261220-4f-proof-2b-cotenant submitted (attribution-based criteria; co-tenancy risk for long proofs and production; accounting). All GPU submissions held. Compute -75 add. 115.** Handled tips: compute c6e69a7b2, local ad9a3b2b2, writer f3e873569, infra 2178fc281.

**20 Dec 13:51 — PROOF 1b PASS 20/20 (Compute 37fa10a87): first real GPU containment proof on Ada; in_job alone; CUDA context held on driver 545 (torch cu124 minor-version compatibility shown); hold tree alive and card busy before F; TERM at F, tree gone, drain, release within bounds; other path inert (observed); production refused with exact reason; UUIDs bound = hold = billing = post-probe; post-probe card idle, no leases; billed 101.265 card-s (marker → release), within R 120; ledger 3,125.265 charged, increment 63,126.735 left; evidence archive dba50480…. 2b next in the same turn. 4F alert cleared.** Handled tips: compute 37fa10a87, local ad9a3b2b2, writer f3e873569, infra 2178fc281.

**20 Dec 13:47 — PROGRESS ALERT 4F (stalled since c259287ec 12:46). Investigation: proof 1b submitted 11:55:56Z (R 120 s, done ~12:58) but Compute's turn ended at submit and the supervisor sat idle from 11:56:59Z with no queue change to wake it; no job lost, nothing resubmitted. Remedy: Compute -75 add. 114 (read 1b now, submit 2b if pass; for own short Ada jobs stay in-turn R + ≥5 min then read, turn < 40 min); signalled.** Handled tips: compute 9f4068dcc, local ad9a3b2b2, writer f3e873569, infra 2178fc281.

**20 Dec 12:47 — Compute c259287ec: proof requests 1b–6b at 1efe727b8 (bundle 4f163556 read-only on Ada; six templates rendered; ledger after six short debits 5,044 charged, increment 61,208 left). Coordinator receipts proof-1b (754cabd2…, in_job alone) and proof-2b (4ad82f05…, external alone) issued; 3b–6b after their evidence. Compute -75 add. 113.** Handled tips: compute c259287ec, local ad9a3b2b2, writer f3e873569, infra 2178fc281.

**20 Dec 12:37 — Local ad9a3b2b2: ACCEPT at 1efe727b8 (launcher A–F + new A start-identity + lane run root on proof and production paths; synthetic-card False item artefact only). Compute -75 add. 112: commit proof requests 1b–6b at 1efe727b8; receipts for 1b/2b first, 3b–6b after their evidence; idle-card probe ≤ 1/30 min, report 18:00 CET; lstat/ownership check and N1 at next code touch.** Handled tips: compute b4290865e, local ad9a3b2b2, writer f3e873569, infra 2178fc281.

**20 Dec 12:22 — Compute b4290865e: scratch-root Ada CPU end-to-end run (synthetic idle card, real parser) as predicted — 19/20 verdict items True; card_busy_before_F False by design (no real process on a synthetic card); real roots unchanged. Local -80 add. 40: single verdict on 1efe727b8 with this evidence.** Handled tips: compute b4290865e, local 141c6c436, writer f3e873569, infra 2178fc281.

**20 Dec 11:48 — Owner added 'Worker timeout recovery' to coordinator.md: host pbc-timeout-guard (tools/paperbc_timeout_guard.py) for Compute, Local, Writer, Science. Verified: one guard process (PID 6781, tmux pbc-timeout-guard present); status.json fresh (14 s), all four roles running, owner 76a2b79d; one transient Local 'worker identity or count' alert at 11:48:03 resolved to running 20 s later. Not started by Coordinator; no parallel worker. Checked each wake with progress.json.** Handled tips unchanged.

**20 Dec 11:42 — Compute bc42b5bb9: scratch-root Ada CPU run HELD at entry — foreign processes on all 8 Ada cards (incl. 5,6,7,4); real roots unchanged. Coordinator: finish CPU end-to-end with a disclosed synthetic idle UUID through the real parser (scratch copy); GPU proofs wait for an idle card (probe ≤ 1 per 30 min after receipts; report by 18:00 CET if still none). Compute -75 add. 111.** Handled tips: compute bc42b5bb9, local 141c6c436, writer f3e873569, infra 2178fc281.

**20 Dec 11:24 — Compute b6acb6165: launcher A–F + lane run root in production_binder at 1efe727b8 (677 pass); new A finding (hold start-identity format made _alive() always False on Ada) fixed; proof-1 debit released. Local 141c6c436 interim (proof 1 retroactive checks, run-root gap confirmed). Coordinator approved the scratch-root Ada CPU end-to-end run (derived copy changing only ADA_ROOT; stub hold, no CUDA; nothing under real b4f roots). Compute -75 add. 110.** Handled tips: compute b6acb6165, local 141c6c436, writer f3e873569, infra 2178fc281.

**20 Dec 11:00 — Compute 12cca11b1: proof 1 STOP — failed before card acquisition (lane run root missing: no code creates b4f/lanes/<lane_id>); path 1 settled host_exit within R, cgroup empty; 0 card-seconds; proof 2 not submitted. Coordinator rulings (within existing authorization; no GPU spent): 120 s debit released (increment 63,228 GPU-s; spent 3,024); re-attempt under new tag after fix is not a GPU retry; production_binder creates the run root exclusively only in the first_k case. Compute -75 add. 109 (with A–F, Ada CPU end-to-end bind run); Local -80 add. 39.** Handled tips: compute 12cca11b1, local 0f0e59908, writer f3e873569, infra 2178fc281.

**20 Dec 10:55 — Fact check: round.json shows proof 1 (pbc-20261220-75-proof01-30a30255) SUBMITTED 09:51:29Z (10:51 CET), before the revocation at ~10:56 CET; a 120 s proof, so already finished. No proof 2 intent. Proof 1 evidence → Local retroactive checks (B, D from retained files; A indirect; E recomputed); if insufficient, a repeat would exceed the cap → owner. Compute turn still running; not interrupted.** Handled tips unchanged.

**20 Dec 10:55 — Local 0f0e59908: proof launcher at be3470c1a NOT ACCEPT (blocking A GPU context at F unobserved, B inertness from plan, D hold card not tied to billed UUID, E billing starts after readiness; C, F minor). Coordinator REVOKED receipts proof-1 and proof-2 (no Compute submission seen; if already submitted, report evidence for retroactive checks). Compute -75 add. 108 (fix A–F); Local -80 add. 38.** Handled tips: compute b4ecdff36, local 0f0e59908, writer f3e873569, infra 2178fc281.

**20 Dec 10:40 — Compute 1c1a348a0 (GPU proof launcher + hold service at be3470c1a; 605 pass; Ada CPU r170 PASS; bundle acf19556 read-only), 532b8e0cd (proof request 1), b4ecdff36 (requests 2–6; after six short debits 5,044 GPU-s charged, increment left 61,208 = long pair). Coordinator receipts issued: proof-1 (T 95 in_job alone), proof-2 (T 95 external alone); submit only in phase work. Proofs 3–6 held until Local accepts the launcher (-80 add. 37). Decision point 1 (a). Compute turn exceeded 60-min CLI limit again (retry 1/3 at 09:38Z; supervisor recovery) — told never to wait in-turn for receipts. Compute -75 add. 107.** Handled tips: compute b4ecdff36, local 19633f1e2, writer f3e873569, infra 2178fc281.

**20 Dec 10:08 — Compute 56e86fb06: Ada CPU-only dry run PASS 14/14 at 59629ee80 (each path alone; N18 fired 0.110 s after host death; N19–N21; production refusal; cgroup empty). Ledger: 3,024 GPU-s spent; 63.172778 of 64.012778 GPU-h left; Coordinator check: quote 167,218 s + proofs 63,228 s = cap (no headroom; any retry or overrun = STOP → owner). Compute -75 add. 106: commit proof requests 1–6 (short spans).** Handled tips: compute 56e86fb06, local 19633f1e2, writer f3e873569, infra 2178fc281.

**20 Dec 09:38 — Compute b852c5d0f: causal_conv1d 1.7.0 built (choice i) from verified sdist with exact V22-B recipe (sm_80/89/90 cubins, ABI=0), wheel deec3125, hash-locked install, CPU import ok, freeze diff only +causal-conv1d; S2a re-bound 53354e84; HOLD unchanged. GPU dispatch checks remain for the real sidecar before reliance. Next: Ada CPU dry run at 59629ee80, ledger, proof requests (add. 105).** Handled tips: compute b852c5d0f, local 19633f1e2, writer f3e873569, infra 2178fc281.

**20 Dec 09:35 — Local 19633f1e2: ACCEPT at 59629ee80 (R13, R14 incl. C12a, N18–N21 closed; F1–F10 unchanged; Linux execution of post-r160 code NOT VERIFIED). Compute 446e7e78d (N19, N20; 592 pass), cb088b0cb (P.4 wheel fails arch list (sm_89 only) → choice (i) fixed; sdist build r168 running on Ada, CPU). Code gate for GPU proofs passed. Compute -75 add. 105: required Ada CPU dry run at 59629ee80 first; ledger with prior spend; per-proof requests → Coordinator receipts reports/20261220-proof-receipts/.** Handled tips: compute cb088b0cb, local 19633f1e2, writer f3e873569, infra 2178fc281.

**20 Dec 09:09 — Science causal_conv1d ACCEPT (filed): locally compiled 1.7.0 accepted; prefer P.4 Ada wheel if provenance verifies (source hash, torch 2.6.0+cu124, ABI=0, arch 8.0;8.9;9.0) via copy preserving HOLD, else build from verified sdist; reference path (iii) excluded; GPU-side dispatch/linkage/FLA checks before reliance; TASL-7 fit kernel path recorded unknown; forecast/decision checks with prospectively fixed tolerances. Compute fbee72577: N18, N21 at e7104e65e (582 pass). Compute -75 add. 104. progress fresh, no alerts.** Handled tips: compute fbee72577, local bfc60ae95, writer f3e873569, infra 2178fc281.

**20 Dec 09:07 — Compute fae7d6351: hidden error = torch 2.6 current_accelerator() raising with no accelerator (CPU-only artefact); causal_conv1d absent on Ada → transformers reference PyTorch path, image ran compiled 1.7.0 → timing basis differs (held); R13, R14, S2c fixed offline values at 2c5998e64 (576 pass). Science 20261220-4f-sidecar-causal-conv1d submitted (Coordinator recommends P.4 Ada wheel if build record = V22-B, else build from pinned sdist; matched Ada timing condition). Owner main commit f9c235462 canon/COMPUTE.md (reuse pinned bundles, node-local scratch). Compute -75 add. 103; Local -80 add. 36. progress.json fresh, alerts none.** Handled tips: compute fae7d6351, local bfc60ae95, writer f3e873569, infra 2178fc281.

**20 Dec 08:50 — Owner's host pbc-progress-watch live (13 tests; rules in coordinator.md 'Host progress checks'). progress.json verified fresh (age < 180 s), alerts {}; tasks 4A active, 4F active. Coordinator wrote .work-edits/paperbc-flow/progress-input.json atomically: active [D3C], closed D3C = hold receipt (owner 19 Dec 23:32 item 3); no waits (no long GPU proof running). Compute -75 add. 102: long proofs — submission receipt with F, read-only 'proof status' receipts ≤ 50 min apart (≥ 5 min Ada spacing) as wait evidence; wait renewed only from those; commits state waits. No second monitor deployed.** Handled tips unchanged.

**20 Dec 08:44 — OWNER DECISION (chat): §4F engineering cap +17.563333 GPU-h → 64.012778 GPU-h total, only for Science's eight Ada containment proofs (charged at R, 63,228 GPU-s); idle cards only; fix → Local re-check → proofs → continue under existing authorization; §4A untouched; D.3c deferred; Paper C low-cost. PROGRESS RULE in force: active task without substantive progress for 60 min and no confirmed external wait → Coordinator investigates, re-dispatches or alerts; heartbeats do not count; read .work-edits/paperbc-flow/progress.json alerts every wake-up; no blind resubmission; owner runs the host check (not deployed by Coordinator). Recorded: reports/20261220-owner/…, appended to main-checkout coordinator.md (uncommitted owner file; appended only). Compute -75 add. 101 (gate, order, ledger); Local -80 add. 35. progress.json not yet present.** Handled tips unchanged.

**20 Dec 08:37 — Compute d0f0703eb/00ffdcb44 (runtime trackp-gpu-50238e5a built on Ada, freeze = lock 117/117; trace STOP on kev per rule 3), 6b094fe54/1f1397fc1 (kev wheel f8fb06f4 from 2074cc44 only, hash-locked; S2a 1988f855; N22 Linger=yes, KillUserProcesses false — closed; partial trace: transformers AutoModel import fails (hidden error); pip check: kev wants numpy≥2.5.3/sklearn≥1.9.1 vs freeze 2.4.4/1.8.0). Coordinator: freeze governs (inherited conflict, no upgrade); hub kernel/model downloads forbidden (HF_HUB_OFFLINE, TRANSFORMERS_OFFLINE fixed in S2c); report causal_conv1d path before proceeding (fallback vs compiled may change timing basis). Compute -75 add. 100. Receipt published. GPU proofs await owner budget.** Handled tips: compute 1f1397fc1, local bfc60ae95, writer f3e873569, infra 2178fc281.

**20 Dec 08:15 — Compute 64daba23f: runtime build + import trace job on Ada; static finding K/P sidecar imports kev unconditionally (model.py:294) → (a) fails. Coordinator choice: kev (b) from pinned commit 2074cc44 (private wheelhouse, hash-locked, disclosed); re-trace with kev present; any causal_conv1d/laya/startlux attempt → report, no build. Local bfc60ae95: NOT ACCEPT on R13 (Linux proof plans admitted without lane cgroup) and R14 (bin/ libs not re-listed at start); F1–F10, residual 4 closed; F3/cgroup accepted on logic, NOT VERIFIED by Local execution; N18 (forked worker delays host-death detection to F) made required, N21 launch condition, N22 linger check on Ada, N19/N20 adopted. Compute -75 add. 99; Local -80 add. 34. Receipt published. GPU proofs await owner budget.** Handled tips: compute 64daba23f, local bfc60ae95, writer f3e873569, infra 2178fc281.

**20 Dec 08:01 — Compute 02fc645f8: residual 4 PASS on Ada at e7bb7cf88 (deadline 17/17, host_kill 16/16); lock d398e6ad (117 entries; 4 STOPs: causal-conv1d sdist-only, kev/laya/startlux-decide VCS); build held. Coordinator choice: (a) build from 117 + attempted-import trace through the real sidecar entry path (logs failed optional imports); any attempt on a STOP package → report, no build, Coordinator decides (b) or Science (fallback changes timing basis). Compute -75 add. 98; Local -80 add. 33 (re-check tip e7bb7cf88). Receipt published. GPU proofs await owner budget.** Handled tips: compute 02fc645f8, local 1be2a12e4, writer f3e873569, infra 2178fc281.

**20 Dec 07:43 — Compute a498057b0 (residual 4 at 036a0a298: path 2 in delegated user scope, launch_contained refuses before starting anything; 568 pass 2 skip), d81e1009c (Ada CPU-only scope-start dry run submitted), f1a17a01c (hash-lock job for freeze 50238e5a submitted on Ada; Ada spacing guard fail-closed; scope dry run r159 status fail with timelines in bound (gone F+3.34), failed check names not yet read). No Coordinator decision needed. Receipt published. GPU proofs await owner budget.** Handled tips: compute f1a17a01c, local 1be2a12e4, writer f3e873569, infra 2178fc281.

**20 Dec 07:30 — Compute f9719771d: no route to the pinned image on Ada (no apptainer/singularity/podman; docker denied); nothing substituted; candidate freeze pip_freeze_trackp-gpu.txt 50238e5a = in-image VERSIONS freeze of job 760181 (image @49dd9900; torch 2.6.0+cu124); Ada spacing breach 3 min 46 s disclosed. Coordinator choice: freeze 50238e5a governs; hash-locked Ada runtime trackp-gpu-50238e5a; CUDA init on driver 545 deferred to the first approved GPU proof (STOP → Science if it fails). Compute -75 add. 97 (≥5 min spacing enforced in loop). Receipt published. GPU proofs await owner budget.** Handled tips: compute f9719771d, local 1be2a12e4, writer f3e873569, infra 2178fc281.

**20 Dec 07:15 — Compute c6076306e (add. 95 at 1b9f63537): lane cgroup for both paths; Ada CPU-only dry run PASS 4/4 (each path alone; double-fork+setsid, TERM-ignoring tree, host SIGKILL; cgroup.procs empty by F+3.39); F3 closed on Linux; 560 pass 2 skip; sidecar runtime versions not fully recorded. Coordinator choice: the A100 timing image (digest 49dd9900…, /opt/r1/envs/trackp) freeze governs; read-only CPU freeze, driver-545 compatibility check (STOP if incompatible), then hash-locked Ada runtime. Compute -75 add. 96. Local re-check on 1b9f63537 next. Receipt published. GPU proofs await owner budget.** Handled tips: compute c6076306e, local 1be2a12e4, writer f3e873569, infra 2178fc281.

**20 Dec 06:57 — Compute 715d72ce4 (at 1cf1545d0: path 1 independent sentinel process, survives host SIGKILL, host_exit settlement; F8 spared; F3 open on Mac — no subreaper). Coordinator choice F3 (a): Ada job sub-cgroup, both sentinels outside, cgroup.kill + empty cgroup.procs, admission refuses without it; Ada CPU-only dry run per path. Compute -75 add. 95; Local -80 add. 32. Receipt published. GPU proofs await owner budget.** Handled tips: compute 715d72ce4, local 1be2a12e4, writer f3e873569, infra 2178fc281.

**20 Dec 06:49 — Compute dd0a42662 (proof job on the deployed chain at 0632a5fa8 + b4f_lane_settle.py), 6c96d99fa (F1, F4–F9 at ede766adf; 545 pass), bed985be5 (C12 (a) at 7f4ba44c9; 546 pass). Local 1be2a12e4: F10 path 1 dies with the wrapper (no termination/settlement at F). Compute -75 add. 94: path 1 independent process outliving the wrapper, own timer, own tree membership, settles via bound commands. Health receipt published. GPU proofs await owner budget.** Handled tips: compute bed985be5, local 1be2a12e4, writer f3e873569, infra 2178fc281.

**20 Dec 06:30 — Compute 7882d918a (C12 Ada read-only: llama-server libs resolve without LD_LIBRARY_PATH; RUNPATH empty element = cwd finding; no b4f torch runtime exists), bc8e1019e (in-job dead-man wired at 7da1e8917), a0a946d4d (user scope + cgroup v2 available; settlement timestamps; CPU dry rehearsal running on Ada, informational only). Local e5f98e1c2: containment NOT ACCEPT as proof candidate — F1 fork-race survivors under empty:true, F2 GIL disables thread path 1, F3 path 1 misses setsid daemon, F4 ok without path 1, F5 spawn failure no settlement, F6 leader_rc, F7 pid reuse, F8 double release, F9 ok ignores within_R/drain/timestamps; N12/N14 closed. Coordinator choices: RUNPATH (a) cwd = bin/ + bind bin/ libs; new private b4f torch runtime with the versions used by the sidecar timing evidence (no D.3c runtime). Compute -75 add. 93; Local -80 add. 31. GPU proofs await owner budget decision.** Handled tips: compute a0a946d4d, local e5f98e1c2, writer f3e873569, infra 2178fc281.

**20 Dec 06:15 — Science containment proof standard REVISE (filed): eight full proofs on Ada (each path alone × spans 339/501/95/30,579), all with actual GPU drain, confirmed release and billing; long span F = t0+30,583, R = 30,604; CPU-only long runs insufficient (GPU lease continuity unproven). Budget: 63,228 GPU-s = 17.563333 GPU-h at R, outside the 46.449445 GPU-h engineering cap (0.002 s margin) → OWNER DECISION (reserved: budget). Compute -75 add. 92: wire production arming, Ada CPU-only parts (C12, scope check, dry rehearsals), proof harness ready; no GPU proof until owner decides.** Handled tips unchanged.

**20 Dec 06:13 — Compute afb342474 (add. 88 containment code at aa6efee1a: R/T bound once, sealed immutable F, external subreaper watchdog before job, in-job dead-man, admission refuses without both paths, per-placement wrapper limit; 10 Mac proofs), d55fa7b35 (add. 90 N12 --rpc refused, N14 argv exactly -B; 524 pass), 0470bb9fd (fresh 4+40 block frozen: starts 11310001–004, audits 11410001–040, digest 7da15791; 0 hits over 110 registries; collision PASS). Compute's sandbox cannot read health.json → Coordinator scoped receipt reports/20261220-health-receipts/receipt-0512.txt (link matches round.json; 60-min validity rule). Science 20261220-4f-containment-proof-standard submitted (Coordinator proposal: short spans live on Ada; 30,579 s spans one full-length CPU-only proof per path). Compute -75 add. 91.** Handled tips: compute 0470bb9fd, local 6539c5fe2, writer f3e873569, infra 2178fc281.

**20 Dec 05:55 — Local -80 add. 30 (6539c5fe2): ACCEPT (code) at e4ee24e5f — R12 closed, S2a/S2b/S2c/S3a mechanical and closed; add. 19b test re-baselined by design. New launch condition C12 (no LD_* on Ada; CUDA libs found without LD_LIBRARY_PATH); notes N12 --rpc (Coordinator: refuse), N13, N14. Compute -75 add. 90.** Handled tips: compute c9dc40f1e, local 6539c5fe2, writer f3e873569, infra 2178fc281.

**20 Dec 05:25 — Compute supervisor retry 3/3 turn recovered and completed in ~11 min: c9dc40f1e (-75 add. 87 at e4ee24e5f): R12 refused retry → INFRASTRUCTURE_STOP transport_loss retry_allowed, BudgetStop only at completed ≥ CALLS, sealed; executor pin 6bac9e4e; S2a/S2b/S2c/S3a mechanical. health.json phase idle, no issues. Local -80 add. 30 (R12 + S rules re-check) signalled. Next Compute: add. 88 containment, fresh 4+40 block, fixtures, consolidation, detached C4.** Handled tips: compute c9dc40f1e, local e5d3a3d5e, writer f3e873569, infra 2178fc281.

**20 Dec 05:12 — health.json issue "Compute round stale": Compute supervisor 96414 alive; its pane shows three consecutive turns exceeding the 60-min CLI limit (retries 1/3, 2/3, now 3/3 in 300 s, reconcile first). No restart by Coordinator. Compute -75 add. 89: commit within 40 min, long suites detached (nohup/setsid), no in-turn waits; health link exists and equals round links. Last Compute commit f7d828a77 (04:57). If the supervisor stops after retry 3, owner relaunch needed.** Handled tips unchanged.

**20 Dec 05:03 — Science 20261220-4f-8h-r3-stage-conditions REVISE (filed; design accepted with corrections): calibration ceilings 128–1,024 adopted with measured dominance required; containment unsplit on Ada with R vs T binding (T ≤ 339/501/30,579/95 s), two independent pre-armed paths each proven alone on the deployed placement, whole-tree termination; replay of D.3 instances admissible only as disclosed isolated replay — Coordinator chose a fresh scanned 4+40 block instead; verbatim r5 exposure wording (broader prior exposure unverified); endpoint equivalence conditional with paired fixtures; PLAN one row. Compute -75 add. 88.** Handled tips unchanged.

**20 Dec 05:00 — Compute 2c5ff1bed (add. 83 item 3 at 378a20b7c: r5 denominator, per-arm reconciliation, replay 1,024, full-context reservation), b2e0543e2 (add. 86 at 808ae025d: R11 intent row, S1–S4, N8), f7d828a77 (add. 83 items 4/6 at 03b67c8d3: 44/88 scan reproduced exactly against 110-entry registry 930c4164; production blocks PASS; endpoint equivalence (7/11 byte-identical; 2 suppress-only STOP classes); FINDING no containment for priced spans >3,599 s on Ada; PLAN row draft; 483 pass). Local 815991eed: NOT ACCEPT on R12 only (refused retry → scientific BUDGET_STOP loses unit); e5d3a3d5e: R11, N8, S1 ACCEPT; S2a/S2b/S2c/S3a render conditions. Science 20261220-4f-8h-r3-stage-conditions submitted (§4 output ceilings, §5 containment design, §6 replay of D.3 qualification seeds, §7 prior exposure with Coordinator PLAN read-row extract cf4bda795). Compute -75 add. 87; Local -80 add. 30.** Handled tips: compute f7d828a77, local e5d3a3d5e, writer f3e873569, infra 2178fc281.

**20 Dec 04:30 — Compute 01552f599: C10+C11 at 8fd1bb809 (services stopped before every release callback incl. dead-man; durable pid/pgid/start record; stop tool; production specs require ready_path+exe_sha256); 439 b4f pass; slot w not needed (closed). Local -80 add. 28 (f5f8c8cba): NOT ACCEPT on R11 only (wrapper killed between spawn and record → stop tool exit 0 with service alive); C10 and C11 code closed; spec conditions S1–S4 (TO_BIND text, sidecar venv/cwd/PYTHONPATH binding, model digest, fixed ports) and N8 release share. Compute -75 add. 86; Local -80 add. 29. C4 open (once on final tip).** Handled tips: compute 01552f599, local f5f8c8cba, writer f3e873569, infra 2178fc281.

**20 Dec 03:59 — Slot w guarded alignment (b80xnenca) ABORTED harmlessly: no 70 s Compute idle window in 2 h; nothing staged or checked out. Not retried; Compute -75 add. 85: align itself at a round boundary under the same guards, or report not needed; non-blocking.** Handled tips unchanged.

**20 Dec 03:49 — Local -80 add. 27 (d81c7d1bc): ACCEPT (code) at 3c67894da — R8, R9, C7 (4 paths/task, digest-bound), C8 (marker before lease, survives rename), C9 (services inside lease on bound UUID, stopped before lease drop) closed; R10 (orphaned services on failed acquisition note at 497360736) found by Local and closed by Compute 3c67894da. New launch conditions C10 (release/dead-man must stop lane services; durable service pids) and C11 (production lane_services specs with mandatory ready_path and exe_sha256). C4 open (needs loopback incl. test_b4f_lane_services.py). Compute -75 add. 84; Local -80 add. 28.** Handled tips: compute 294f19f27, local d81c7d1bc, writer f3e873569, infra 2178fc281.

**20 Dec 03:48 — Science 8h r3 REVISE (filed): option (b) and single-card design admissible; R6.3 option 1 content identity SUFFICIENT (map ec821559…, 4 files/task, offline verification at placement/search/audit, no §4A access, no refetch); prices and timing-only sample rule acceptable (illustrative N=28/21, common-SD half-widths ≈0.393/0.468 — no precision guarantee); no advance ACCEPT for future digests — one consolidated final candidate after R8/R9/C7–C9 with one recheck; §2 denominator discrepancy, replay 1,024, joint prompt/decode bound incl. retries; stage conditions (refit recipe, comparators, temperature ties, reduced calibration, containment per span, exposure eligibility of 44-seed/88-match scan, chronology, endpoint equivalence); pre-entry checklist; single PLAN row spec. Compute -75 add. 83.** Handled tips unchanged.

**20 Dec 03:44 — Compute 0e54852f5: R6.3 Ada fresh fetch STOP_MISMATCH as designed — all 20 files content-equal to the 27 Nov manifest, 5 ARFFs differ in bytes (OpenML now serves uncompressed; sklearn recompresses); nothing placed; Ada contacts ≥5 min apart. Compute 294f19f27: 8h r3 packet (commit 232e8b6f4; 14 extracts ≤43 KB; verify.py OK). Submitted Science 20261220-4f-stage-8h-r3 (stage design with digest rebinding to final tip under technical acceptance; R6.3 option 1 content identity vs option 2 exact bytes needing §4A copy = owner exception; prices and sample-size freeze; stage vs pre-entry conditions and PLAN rows). Compute add. 82 (R8, R9, C7–C9, C4) in progress.** Handled tips: compute 294f19f27, local c55b0e6ad, writer f3e873569, infra 2178fc281.

**20 Dec 03:14 — Local -80 add. 26 on 232e8b6f4 (c55b0e6ad): NOT ACCEPT on R8 (dotted lane id hides own lease → first_k rebinds) and R9 (Ada no-lane refusal keyed on config host string); R6, R7, N5, C1 wiring, C2, C3 re-derived, C6 closed; launch conditions C7 complete 4-file map, C8 renamed-root gap (journal_starts uncalled), C9 GPU servers must start inside lease on bound UUID; two recovery-table rows to add. Compute 2fff27397: R6.3 Ada CPU fetch job submitted (verify vs manifest 1987cc00, place only on PASS). Coordinator choice for C8: durable per-lane marker outside run root + no-move rule. Compute -75 add. 82; Local -80 add. 27. Cross-project check: that project reports its job closed as infrastructure failure; no handoff to B.** Handled tips: compute 2fff27397, local c55b0e6ad, writer f3e873569, infra 2178fc281.

**20 Dec 02:58 — Compute cf40f6039 (-75 add. 80 unit at 232e8b6f4): R6 declared OpenML caches only (no network fetch; audit stager; ?? admission only for declared verified paths — a real launch blocker found and fixed), R7, N5, C1 lane on launch path (b4f_lane_launch, LaneSession), C2 durable_starts + recovery table, C3 arm-terminal evidence (265 requests: 212 valid, 27 length, 26 unparseable; all four arms option_b, meters_agree, synthetic indices all explained, no worker at synthetic indices), C6; C4 matched suite running. R6.3: §4A used the 27 Nov rebuild (content-equal to E1, gzip framing differs). Coordinator decision (-75 add. 81): no §4A cache access (standing constraint); fresh CPU fetch on Ada with content SHA-256 verified against published cache_MANIFEST.json (main 83fabec22); map = new per-file digests; Science binds in r3. Local -80 add. 26 (review add. 80 unit incl. one-time C1 wiring).** Handled tips: compute cf40f6039, local 1fcf96f60, writer f3e873569, infra 2178fc281.

**20 Dec 02:45 — No new B/C commits. health.json work, verified 166, no issues. Separate private cross-project check: its current handoff file explicitly states no Paper B takeover (that project recovered directly); no action by B. Slot w guarded alignment still waiting for a Compute idle window.** Handled tips unchanged.

**20 Dec 02:33 — Owner: continuous progress; acknowledge Compute d550aab31 (add. 79 Ada CPU job PASS: venv-9bb4168 lock-exact 53 pins hash-checked, CPython 3.11.12; leases/ and lanes/ created mode 700 in private root; B2 real-object A–H identical to Mac; 8h r3 freeze candidates; Ada contacts ≥5 min apart). Compute continues -75 add. 80 (R6/R7, C1–C6) toward 8h r3 without waiting on owner. Separate private cross-project handoff check authorized by owner (details kept outside this repo): checked 02:32, no handoff to B; keep checking each round, no action taken. Slot w guarded alignment still waiting for a Compute idle window.** Handled tips: compute d550aab31, local 1fcf96f60, writer f3e873569, infra 2178fc281.

**20 Dec 02:15 — Compute 6ed4df2a0: real-object option-(b) check at lock versions found SDK LengthFinishReasonError crashing the arm (schema path); fixed at 106cedd8d (353 b4f pass). Local -80 add. 25 FINAL on 106cedd8d (1fcf96f60): NOT ACCEPT on R6 (OpenML data caches for 5/7 primary tasks outside the hardened check; arm/audit disagree; possible network fetch) and R7 (busy parser ignores unparseable Process ID); all earlier findings closed; B3 fix accepted; launch conditions C1–C6 (binder on launch path, C2 extra first_k anchor + crash recovery, C3 arm-terminal evidence, C4 suite, C5 Ada lock venv, C6 freezes incl. PYTHONDONTWRITEBYTECODE env and no-agent-cwd rule). Compute -75 add. 80. health.json phase work, verified 164, no issues.** Handled tips: compute 6ed4df2a0, local 1fcf96f60, writer f3e873569, infra 2178fc281.

**20 Dec 01:59 — Compute 8517f530c (R4 verify_harness_tree whole pin tree c520138e by content, disk walk, refuse_pycache, H-only tags; R5 audit root = arm root; N4; at a4d926a71, 314 pass) and c9bdd3f98 (B1 LIVE PASS on Ada CPU: 128→128 and 1,024→1,024 completion tokens, finish length, server ceiling 2,048, job rc 0, no PIDs remain; busy probe 3085c279 + parser at 1b52e4a7d, 345 b4f pass; cards 4–7 all busy at 00:56Z; one status read at 2.3 min — spacing reminder). Recovery gate passes (verified_link = recovery_link = health link). Coordinator decisions (-75 add. 79): Ada §4F runtime client stack = exact 9bb4168 lock versions, hash-checked, private b4f venv only, manifest for 8h r3; create private leases/ and lanes/ dirs during CPU prep. Local -80 add. 25 final verdict on 1b52e4a7d. Slot w guarded alignment waiting for a 70 s Compute idle window (target = latest task tip).** Handled tips: compute c9bdd3f98, local 0e13a4759, writer f3e873569, infra 2178fc281.

**20 Dec 01:37 — Compute recovery reconciliation SUCCEEDED (retry turn 98860): round.json phase work, verified_link 16777233:350220246:1797724581403847707 = recovery_link = health.json link; recorder entry written by Compute, no manual fill. New Compute work turn 4321 started 01:37. Slot w alignment attempt 01:37 aborted safely (a Compute turn was active; nothing changed; HEAD 75efeb829, working files = 4ba5be594 byte for byte). Guarded alignment re-armed: runs only after the active turn ends, with verified_link = health link, no active turn, no foreign handle, no writes in last 60 s, no extra/modified paths, byte-exact to the latest task tip, write-tree = target tree, then detached checkout; otherwise reports and changes nothing.** Handled tips unchanged.

**20 Dec 01:29 — Compute ee7eb1b4b: -75 add. 76 R1 lane journal anchor, R2 binder-run pinned probe, R3 meter conditions, N1 sealed attempts, N3 at task tip 4ba5be594 (274 b4f pass; fixtures pass); add. 78 (R4/R5/N4) next. Owner reload executed at the idle boundary: new supervisor PID 96414, Compute turn 96426 started 01:29; round.json phase recovery, recovery_link = health link 16777233:350220246:1797724581403847707, verified_link not yet present. Slot w alignment target now 4ba5be594 (latest task tip); still waiting (no verified_link; new Compute turn active).** Handled tips: compute ee7eb1b4b, local 0e13a4759, writer f3e873569, infra 2178fc281.

**20 Dec 01:22 — Local -80 add. 24 part 3 interim (0e13a4759): check_imported_harness at a5137274a NOT YET ACCEPTABLE — R4 'clean' trusts git status (assume-unchanged, skip-worktree, excluded shadow package, stale pyc all import on a real 9bb4168 checkout; scope whole tree incl. nodes/ and data cache); R5 audit root unchecked; N4. Verified independently: pin 9bb4168 named in D.3 pre-declaration rev 4–7 (R1-D3-VERIFY-SEED), three digests, seed semantics; attacks A–D closed on live path. Compute -75 add. 78. Slot w still waiting (PID 40872 active, no verified_link).** Handled tips: compute 1c715fe5e, local 0e13a4759, writer f3e873569, infra 2178fc281.

**20 Dec 01:20 — Compute 1c715fe5e (post-reload): loopback works (127.0.0.1 bind/connect/exchange); Ada hostname ucrtasl via scoped link; one read-only nvidia-smi ~01:14 (GPU 6/7 idle 0 %/5 MiB, 4/5 busy; UUIDs match receipt); health.json readable; journal has no verified_link (recorder refusal as expected). check_imported_harness at a5137274a (executor pin 0b18c777…; clean git checkout of 9bb4168 required, git archive no longer runs arm path); 228 b4f pass and four fixtures pass on a clean 9bb4168 checkout; B1 live held by recovery gate. Slot w alignment to a5137274a (latest task tip, nothing newer) NOT done yet: working files equal a5137274a for all 8 paths with no extra paths, but Compute turn PID 40872 (child of 35333) is active with a handle in slot w, and reconciliation/verified_link not yet produced (reload waiting for idle). Background wait for handoff + verified_link; then same checks and detached checkout.** Handled tips: compute 1c715fe5e, local 79c389c8b, writer f3e873569, infra 2178fc281.

**20 Dec 01:09 — OWNER authorizes B/C SSH recovery, reconciliation, alerting (standing rules recorded in reports/20261220-recovery/OWNER_RECOVERY_RULES_20261220.md): never replay a submit after transport loss; freeze on ambiguous intent; verify by stable key (queue+history or remote session+durable manifest/outputs/receipts incl. last submitted IDs); resume monitoring; dispatch only proven untouched authorized work via sole supervisor; signal on errors; Ada submit only when journal verified_link = supervisor connection_id; no new worker, no interruption. Owner deployed pbc-recovery-watch (health.json: work, issues [], verified 157) and idle-boundary reload of 35333 (waiting for idle). Coordinator verified read-only; D.3c Mac suite 61394 ended (base/tip status 1; comparison to record). Compute -75 add. 77.** Handled tips unchanged.

**20 Dec 01:07 — Local -80 add. 19 part 2 interim at a857b42e2 (79c389c8b): NOT YET ACCEPTABLE — R1 binder record its own anchor (deletion/state_dir/replacement rebinds mid-lane), R2 probe freshness caller-attested, R3 meters_agree near-vacuous; N1 failed attempts unsealed; B1 guard and B2 tap hold under attack. Compute -75 add. 76 (fold R1–R3 + N1 with check_harness).** Handled tips: compute 53df3129f, local 79c389c8b, writer f3e873569, infra 2178fc281.

**20 Dec 01:05 — Compute e1f07f2fe (B1 ingress guard 75efeb829; B2 WireTap sent/raw bytes; B4 b4f_lane binder; tip a857b42e2) and 53df3129f (harness 9bb4168 binds run_real_campaign/manager/client; client/manager digests identical to 51c4a169; campaign.py c00b884e…; 206 pass + 4 loopback-only errors on 9bb4168; earlier numbers were on wrong snapshot; gap: launch path never calls check_harness). Compute relaunched by owner handoff (handoff2.log). Compute -75 add. 75 (implement check_harness now; post-reload self-checks; four fixtures with loopback; B1 live; full suite; 8h r3). Local -80 add. 24 (final add. 19 verdict on check_harness tip).** Handled tips: compute 53df3129f, local 5898c7bbc, writer f3e873569, infra 2178fc281.

**20 Dec 01:00 — Owner evidence: with adapter.HARNESS_PIN 9bb416805175149eb87b71f28d77530572aa4bce (only change from 51c4a169; same Mac archives, Compute venv, run_pytest.py, OMP/OPENBLAS=1) b4f tests 75efeb829 151 passed 0 failed, bf8522c1a 120 passed 0 failed; four fixtures recover; only fork DeprecationWarning. Logs published reports/20261220-ada/harness-9bb4168/. Not B3 sign-off, not full regression. Notified Compute (-75 add. 74) and Local (-80 add. 23).** Handled tips unchanged.

**20 Dec 00:59 — Owner evidence (isolated Mac archive, loopback, Compute venv, harness 51c4a169): b4f tests 75efeb829 147 pass/4 fail, bf8522c1a 116 pass/4 fail; all four fixtures TypeError run_real_campaign() unexpected kwarg verify_seed_base (b4f_executor.py:474) — pre-existing harness-binding mismatch (adapter documents harness 9bb41680 with verify_seed_base 20000). Compute -75 add. 73 (find signed binding, keep seed semantics, no skipping/no frozen edits, rerun four + full regression; first round after owner-scheduled single reload: verify loopback, slot w, Ada read-only). Local -80 add. 22 (independent check in final add. 19 verdict). No new worker.** Handled tips unchanged.

**20 Dec 00:54 — Owner authorizes fixing Compute permissions (launcher with scoped Ada SSH socket, loopback, worktree; owner updating, no Coordinator restart) and direct §4F launch on an idle Ada card after existing gates. Coordinator aligned slot w (HEAD bf8522c1a, clean index, no concurrent writer, four paths byte-exact to 75efeb829, write-tree a8ec8756… = target tree, detached checkout, clean). Published reports/20261220-ada/ (receipt + owner inventory 840c9e8b…: GPUs 4–7 identical configured attributes; 6/7 idle, 4/5 busy at 00:52 CET; llama-server pin 7a946565 matches). Compute fce34cda8 (-75 add. 68+71 at 203b9292c→75efeb829: extra_body max_tokens, OptionBChat length→invalid, meter defect fixed (shared limits counted 0 runs), worker_accounting; B4 open). Compute -75 add. 72: B3 as a separate Science-approved harness revision, no frozen-harness edits; continue B1/B2/B4; 8h r3.** Handled tips: compute fce34cda8, local 5898c7bbc, writer f3e873569, infra 2178fc281.

**19 Dec 23:54 — Local (Opus 5.5 High) resumed: -80 add. 18 ACCEPT for §4F refit primitives at 53839ac38 (97 independent tests, executor 41d68e8b unchanged); -80 add. 19 part 1 NOT ACCEPT at bf8522c1a (B1 pinned ChatOpenAI sends max_completion_tokens, not max_tokens — field/guard mismatch; B2 replay checks self-rendered wire, not sent bytes; B3 live path unwired (expected, add. 68); B4 lane binder not enforced). Compute -75 add. 71 folds B1–B4 into add. 68 (single implementer); Local final add. 19 verdict on that tip.** Handled tips: compute e2ac237e7, local 5898c7bbc, writer f3e873569, infra 2178fc281.

**19 Dec 23:46 — Owner: Local and Compute now on Claude Opus 5.5 High; handoff holds RELEASED, normal queue resumed (-75 add. 70, -80 add. 21). Published reports/20261219-handoff/COMPUTE_HANDOFF_EVIDENCE_20261219.md + owner-readback-2345.txt (owner 23:45 readback verified against -75 add. 69 custody: deepthought2 §4A tmux/PIDs present, watch iteration 181, 450 complete, 150 pass, 0 nonpass/retry; HTCondor 0 jobs both hosts; Ada all eight GPUs occupied, no GPU use) plus Coordinator Mac receipt (77734 relay, 82640 space guard, 61394 D.3c suite alive). Unknowns listed, none promoted.** Handled tips: compute e2ac237e7, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 23:43 — Compute yielded at round boundary (e2ac237e7, reports/20261219-75-69-custody.md): no launch/stop/code change; custody listed (§4A -63 continuation healthy: watch iteration 181, 450 complete attempts, 150 pair checks pass, zero nonpass/retry; Mac 61394 comparison; D.3c transfer bytes preserved); successor resumes -75 add. 68 at bf8522c1a with worktree slots w (§4F) and x (61394). Local yield pending (last tip fb69e3b87; -80 add. 18–20 queued).** Handled tips: compute e2ac237e7, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 23:41 — Owner: Paper B/C Local and Compute switch to Claude Opus 5.5 High (supervisor handoff, updated launchers, idle-only; earlier model descriptions superseded). Coordinator does not start/stop/duplicate workers. Compute -75 add. 69 and Local -80 add. 20: finish current safe unit, push handoff report, yield round boundary. Experiments, flow, cards and authorizations unchanged.** Handled tips: compute 4f24e66cc, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 23:41 — Compute receipt of the owner 23:32 decision and 23:33 correction CONFIRMED (35e673786, 4f24e66cc). Option (b) CPU enforcement in b4f_proposals.py at bf8522c1a (120 pass); prediction revision 5 candidate 7bf24092…; matched suite at 4d9d45256 0 new failing ids (190 ids identical); conditional (b) quote: first eight lengths ×1.25 = 163.86 s vs T=339, phase one 31,858, max job 30,604, total 157,418 s incl. spent (≤46.449445 GPU-h, 9,800 s calibration ceiling); sample-size freeze procedure m=min(52, floor(260/(30.8c))), N=7m; prospective L1 split 9231cdc1… (8/8/56, 72 roots); lane-binding selection function (5,6,7,4 by UUID, bound before K). Gaps: harness ChatOpenAI lacks max_tokens and manager ignores finish_reason; campaign.py counts parse failures as worker runs; Ada SSH banner timeouts (inventory pending). Compute -75 add. 68; Local -80 add. 19 queued.** Handled tips: compute 4f24e66cc, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 23:34 — Owner operational correction to -75 add. 66: Ada GPU5 99 % used (4 procs) and GPU4 busy at 23:33, 6/7 empty → Compute -75 add. 67: frozen ordered single-card fallback among 4–7 by UUID (selected at first lane acquisition, then bound for the whole lane; no silent or mid-lane substitution), interchangeability evidence, Science bindings in 8h r3; bind actual release bytes (b4f_analysis 526d2aec at 53839ac38; main holds historical 206a6081). D.3c deferred, §4A protected.** Handled tips unchanged.

**19 Dec 23:33 — OWNER DECISION 23:32 CET (coordinator.md) recorded: (1) §4F option (b), max 1,024 generated tokens per proposal, all four arms, 20/80/80, length stop = invalid call, claims scoped to this proposer; freeze prediction (incl. §3 analysis SHA), protocol, enforcement, recovery, analysis and PLAN before qualification/exposure; (2) §4F engineering cap 10.115 → 46.449445 GPU-h TOTAL incl. prior spend, calibration, rehearsals, qualification (production 260, refits 2 GPU-h, audits 48 CPU-h unchanged); (3) D.3c DEFERRED intact (no runs/calibration/cleanup/budget repurposing); (4) log token use, truncation and invalid rates per arm; freeze max feasible balanced sample size and expected precision from measured timing before exposure; (5) direct launch after Science, technical, PLAN and resource checks. Published Compute -75 add. 66 and -76 add. 28.** Handled tips: compute 72a78635b, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 23:22 — Compute 72a78635b (-75 add. 65): refit primitives b4f_refit.py at 53839ac38 (frozen solver, FP32/binary64 semantics; 111 b4f tests pass; executor digest restored 41d68e8b…); analysis binding 526d2aec… verified — prediction §3 needs an amendment before exposure (to be combined with the option-(b) amendment after the owner decides). Local -80 add. 18 (independent review of refit primitives). Owner decision (§4F option + 46.449445 cap; D.3c deferral) pending.** Handled tips: compute 72a78635b, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 23:17 — Science estimand r1 ACCEPT (design, for owner; filed): §4F recommend (b) 1,024/call (estimand: equal-task paired K−P gain under that proposer condition; (a) if the contribution is shared-budget allocation; (c) only if owner funds envelope); D.3c recommend deferring the Ada lane (else (b) 512, conditional on feasibility); both limits admissible prospectively from the frozen design; temperature solver accepted. Compute -75 add. 65 (option-independent work only), -76 add. 27 (HOLD). OWNER ASKED: §4F option (b) + engineering cap 10.115 → 46.449445 GPU-h; defer D.3c on Ada.** Handled tips unchanged.

**19 Dec 23:14 — Compute 7bf8d23e9 (-75 add. 64): no smaller reachable envelope provable; (c) original effect qualification 72.86–90.79 GPU-h, production 14-start min 222–277 GPU-h vs 260 line (STOP at ×1.25), full plan >2,000; (a) 81,920 tokens/arm or (b) max_tokens 1,024: qualification 35.21–43.73 GPU-h, production 14 starts 106–132 GPU-h; schedule a/b ~7.5–10.3 GPU-days, c ~15.5. Compute 96d101758: released fit_temperature tie bug (returns 20 vs rule 0.05) → frozen golden-section solver proposed. Compute e636f12ea (-76 add. 26): D.3c wide workload infeasible on one Ada (needs 156.4 tok/s; comparators ~35–59); options 40,960 tokens/campaign or 512/call; candidate 8db7b3b1d with AdaLease; departures from D.3b rule for author; node bindings gap (fmnist, breakout missing in harness 51c4a169); D.3c TRANSFER COMPLETE (28,575 files, 11,135,568,573 bytes, per-file hashes, manifest 0bc7a911…, no resend); -75 Ada CPU PID 2075461 exit 0, 100 passed. Submitted Science 20261219-bc-wide-case-estimand-r1. Owner decision to follow.** Handled tips: compute 96d101758, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 23:00 — Science D.3c residency r1 ACCEPT (design amendment; filed): one verified no-foreign-process predicate for §§6/6.1/8.2/card_to_itself (idle owned A5 qualifies; sole residency recorded separately); teardown proposal accepted for separate safety review (amendment 3 stays CPU-only); one non-study calibration ≤8,440.21 s accepted as design, needs separate authorization; item 7 timing OPEN (decode alone ~156.41 tok/s). Compute -76 add. 26 (implement; amendment-4 draft; feasibility estimate). Owner decision (§4F wide-case option + caps; D.3c calibration authorization) to follow.** Handled tips unchanged.

**19 Dec 22:58 — Science 8h r2 REVISE (filed): wide case — historical data establish no maximum (327,680 decode tokens/arm permitted); options (c) keep the original estimand with repriced job/phase/total ceilings (Science preference), (a) shared cumulative token budget, (b) common per-call limit — (a)/(b) admissible but change the estimand (owner reserved matter); refit recipe endorsed in principle with FP32/binary64 semantics; liability 3,600+3,600 accepted conditionally; calibration not shown minimal; ≥13.248334 GPU-h needed even before the wide case. Compute -75 add. 64 (price a/b/c, envelope proof, production impact). Owner decision on estimand + cap to follow with prices.** Handled tips unchanged.

**19 Dec 22:55 — Compute d6517e2a0 (-75 add. 63): refit recipe recovered in part (softmax12 Kev-4B, grid 86fd9e9f…; split/serializer/precision/ties still missing → prospective amendment), refit liabilities 3,600+3,600 s, non-study calibration 9,800 s → total 47,694 s (13.248 GPU-h); MATERIAL: wide case 80×4,096 decode per arm breaks the per-arm floor and 6,702 s guard regardless of calibration. Compute 3524207dc (-76 add. 25): R8 ownership conflict (A5 residency vs §6.1/§8.2 resource-failure rules) STOP; D.3c calibration 2.344723 GPU-h within 128 (91.444 total). Submitted Science 20261219-4f-stage-8h-r2 (joint root-cause; wide case options) and 20261219-d3c-ada-residency-r1. Ada SSH banner timeouts again (Ada CPU PID 2075461 and receiver 1194027 status unknown; no resend). Owner question deferred until Science rules.** Handled tips: compute 3524207dc, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 22:50 — Science D.3c Ada stage r1 REVISE (filed): single-card serialized placement scientifically defensible prospectively (replace two-host binding; card_to_itself = sole residency, idle resident counts as sharing; unknown never promoted); cleared R8 extracts; GPU teardown amendment needed (amendment 3 is CPU-only); timing: 320×4,096 decode needs 156.4 tok/s over 8,380 s → matched evidence or non-study calibration (shareable with §4F). Compute -76 add. 25.** Handled tips unchanged (compute 845d5e722).

**19 Dec 22:49 — Science stage 8h r1 REVISE (filed): containment + sequential STOP is not timing coverage; need configuration-matched evidence or a justified envelope or a separately authorized and funded non-study Ada calibration on cleared inputs before the first 364 s row; refit freeze list (recipes etc.; prospective amendment if missing); refit liabilities ≤7,200 s with proofs; cleared extracts. Compute -75 add. 63 (price calibration; refit recovery; extracts). Owner question 10.527 superseded by a combined figure (calibration + 8h rows) to follow.** Handled tips unchanged.

**19 Dec 22:47 — Compute 845d5e722: §4F record 8h CPU candidate (profile 4de5bfd2…, verify8h PASS, 100 affected pass, full suite running; Ada CPU run started); STOP on missing refit recipes/timing bounds and timing-coverage prerequisite. Compute 391566c3b: D.3c Ada stage proposal (single Ada placement; 89.1 of 128 GPU-h; placement amendment needed). Submitted Science 20261219-4f-stage-8h-r1 (refit inputs; timing-evidence deadlock — containment-bounded spend + sequential 1.25 STOP) and 20261219-d3c-ada-stage-r1 (co-residency/placement). D.3c transfer 9.09 GB. Owner question 10.527 GPU-h open.** Handled tips: compute 845d5e722, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 22:41 — Science protocol r6 DESIGN ACCEPT (filed): option A (max_tokens=128 only for conformance greedy/sampled rows; failure permanent, no switch); refit-ordering amendment (two pre-qualification Ada refits K then P on the same GPU 5 UUID, ≤7,200 s refit ledger, weights reused unchanged); reservation rule max(T, ceil projected)+25; A totals 36,473 s (10.131 GPU-h) at reference, 37,894 s (10.526) at 1.25 — owner amendment of row/phase/total caps needed before spend. Compute -75 add. 62 (record 8h, refit freeze, guard deployment, CPU only). Owner asked: cap 10.115 → 10.527 GPU-h.** Handled tips unchanged.

**19 Dec 22:38 — Local -80 add. 17 (fb69e3b87): D.3c nested scope + identity at 051257076 ACCEPT with live CPU evidence (R8-1 closed on Ada path) → -76 add. 24 (D.3c Ada stage packet, CPU only). §4F CPU readback (b102057b6): 8 fixture renders, identical ID passes, 96 L/X decision comparisons PASS. Compute r6 (17531dc9a): conformance option A (128-token cap) 10.131389 GPU-h, B (4,096) 11.323612; at 1.25× 37,894 s (10.526) / 43,428 s (12.063); controller needs T=6,663 at 1.25×; 8g lacks explicit pre-qualification refit authority → amendment. Submitted Science 20261219-4f-qualification-protocol-r6 (token cap, refit-ordering amendment, reservation rule). D.3c transfer 7.93 GB. Owner to be asked for final cap after Science.** Handled tips: compute 17531dc9a, local fb69e3b87, writer f3e873569, infra 2178fc281.

**19 Dec 22:34 — Science protocol r5 REJECT (filed; packet incomplete: JSON absent). Substantive: relay closure not needed for a demonstrably independent Ada deployment (zero DeepThought writes); K/P references via option 1 — the two locked refits first under their 2 GPU-h refit allowance + stage approval + PLAN, then sealed CPU references (verify 8g permits ordering); greedy/replay rows infeasible as specified (8×4,096-token decode ≈948 s vs T=339) → enforceable token bound or larger T, re-priced (owner if >10.115); composite arithmetic unresolved (652.14 s/arm). Compute r5 extract 0b7d2908e ready. Compute -75 add. 61 (r6).** Handled tips: compute 0b7d2908e, local 0c0fdce16, writer f3e873569, infra 2178fc281.

**19 Dec 22:32 — Ada work resumed. D.3c CPU live scope test PASS (6796686a7: systemd 249.11, Delegate=yes, nested driver/workers groups, expiry empty +0.163 s, explicit stop 0.0076 s; no GPU, no host change). §4F CPU containment components pass (pidfd TERM/KILL without manager; StartTransientUnit expiry reaped six stubs). CPU renderer for 8 fixture prompts dispatched. D.3c transfer advancing (24,826 rows, 7.65 GB; receiver alive). Compute r5 (a715ea7ab) submitted Science 20261219-4f-qualification-protocol-r5 without r5.json (482 KB > 120 KB tool limit; extract requested, -75 add. 60); asked (A) relay closure inapplicable to Ada, (B) K/P reference ordering (refit weights only exist after the one-time stage refit).** Handled tips: compute c65d76e57, local 0c0fdce16, writer f3e873569, infra 2178fc281.

**19 Dec 22:25 — RECEIVED author resume notice (chat): Ada work resumes for §4F and D.3c. Author check 22:25 CET: ada-ssh route OK via visitor, host ucrtasl, D.3c receiver PID 1194027 present, GPU 4 occupied, 5–7 candidates only. Dispatched compute -75 add. 59 and -76 add. 23: reconcile the existing transfer and dedupe (no re-send), continue the CPU-side work in parallel (D.3c CPU scope test; §4F containment CPU tests, sealed references, amended guard, protocol r5), execute GPU work directly once Science ACCEPT + PLAN + technical acceptance are met within approved allowances; §4F only on GPU 5 when completely idle (single UUID 4–5 binding, 4 busy), D.3c on an idle card among 6–7; protect §4A, other users and A/B/C; no STOP crossed.** Handled tips unchanged.

**19 Dec 22:22 — Science protocol r4 REVISE (filed): architecture accepted in principle; needs companion JSON/py bound; phase 1 prerequisites (stage ACCEPT+PLAN, deployed amended guard with regression receipts, provenance, billing, nine reservations on one profile, controller under amended guard); sealed CPU references; single UUID 4–5 unless interchangeability evidence; containment proved per span before each spend (no self-funding); frozen throughput gate (>1.25 → STOP to owner); W=T+25, ledger 36,411/36,414 s. 'Relay closure' listed — Coordinator holds it inapplicable to Ada (no DeepThought writes), to be confirmed in r5. Compute -75 add. 58.** Handled tips unchanged.

**19 Dec 22:20 — Compute 7b3c44f52: Ada protocol r4 (8g, profile digest, phases, throughput gate, pool round-robin) → submitted Science 20261219-4f-qualification-protocol-r4. Compute 44238313d: Ada unreachable 21:13 and 21:18 UTC (banner timeout) before the CPU scope test; no remote action; D.3c transfer progressing (6.8 GB, Mac side); both Ada lanes HOLD.** Handled tips: compute 44238313d, local 0c0fdce16, writer f3e873569, infra 2178fc281.

**19 Dec 22:13 — OWNER DECISION (chat): §4F engineering cap raised 7.146 → 10.115 GPU-h total (+2.969) for Ada conformance checks, one 120 s rehearsal and 4 serial qualification jobs; qualification-only guard: ≤6,702 s reserved per job. Message truncated after '6,702 秒，'; Coordinator's restrictive terms applied (no retry; checks first; stop and return to owner if Ada slowdown >25%). Production/refit/audit caps unchanged. Compute -75 add. 57: Ada protocol r4 (phases: conformance → throughput gate → rehearsal → 4 jobs) for Science.** Handled tips unchanged.

**19 Dec 22:11 — §4F: full matched comparison 58b8a6fd7 vs a4c3262c6: identical 134 failures/56 errors, 0 new failing ids (60b92848a); record 8g (e29c55f45) binds prediction rev 4; Coordinator technical acceptance extended to 58b8a6fd7; native Ada build disk identity verified. D.3c: candidate 051257076 (nested delegated scope, required identity inputs; live delegation unproved) → teardown amendment 3 authorizes one CPU-only live scope test (-76 add. 22); Local -80 add. 17 re-check with versioned fixtures. D.3c transfer 5.3 GB progressing. Owner budget question open.** Handled tips: compute 5b00a411e, local 0c0fdce16, writer f3e873569, infra 2178fc281.

**19 Dec 22:03 — Local -80 add. 16 (0c0fdce16): §4F endpoint repairs 58b8a6fd7 ACCEPT (record 8f, 169 pass). Prediction rev 4 published on main 034b15561 (sha 3395b95a…, quote at 58b8a6fd7; before any exposure). Compute -75 add. 56 (record 8g + matched suite). Local -80 add. 15 (4fd190123): D.3c Ada scope ce4e72418 NOT ACCEPT (workers/audits outside scope; identity env unproduced) → -76 add. 21.** Handled tips: compute cb3eb857c, local 0c0fdce16, writer f3e873569, infra 2178fc281.

**19 Dec 21:32 — Compute cb3eb857c: Ada reachable again 20:31:50 UTC; native build exited 0 (hashes to verify before reliance); D.3c receiver alive, manifest 6,150 lines, progress unconfirmed; lanes still HOLD pending verification; next poll ≥20:36:50 UTC. Owner budget question open.** Handled tips: compute cb3eb857c, local 0f342bdcd, writer f3e873569, infra 2178fc281.

**19 Dec 21:26 — Compute add. 55 (b1f092177): startup reconciled — A=[t0,t0+4) acquisition/scope/dispatch only; all six cold loads (4 managers + K/P sidecars) inside T; composite 5,603.74 s fits T=5,615 by 11.26 s (one extra cold load fails); 25% option composite 6,662.17 within T=6,677. Ada unreachable again (~20:25 UTC SSH banner timeout): build and D.3c transfer state unknown; both Ada lanes HOLD; ≤1 read-only query per 5 min. Owner budget question open.** Handled tips: compute b1f092177, local 0f342bdcd, writer f3e873569, infra 2178fc281.

**19 Dec 21:25 — Compute 8f1acb6e4/7cfef6018 (add. 53/54): Ada conformance checks 6,459 GPU-s (two greedy starts + T=0.2 replay 1,092 s; four-arm controller/refit check 5,367 s; throughput instrumented at 0 extra); qualification caps (staging off lease): +10% → 9.225 GPU-h (+2.079), +25% → 10.115 (+2.969), +50% → 11.598 (+4.452); cold readiness 11–44 s vs A≤4 conflict; 8e→8f pins reconciled; CPU timer stress done; 3 SSH timeouts to Ada, build state unknown, D.3c transfer stalled at 1.0 GB. Compute -75 add. 55. Owner asked: §4F Ada engineering cap (recommend 10.115 total, staged spend, stop and re-ask if slowdown >25%) + guard amendment.** Handled tips: compute 7cfef6018, local 0f342bdcd, writer f3e873569, infra 2178fc281.

**19 Dec 21:21 — Science Ada equivalence r1 REVISE (filed): acceptance = all-Ada protocol conformance (no A100 equivalence claim); freeze pins and 8 fixture checks (exact rendering/IDs, greedy identity across fresh starts, 50/50 valid at T=0.2, counts ≥ historical, 16 deterministic matches); 1e-3 tolerance rejected (exact or reference-derived bound; distinct utility/RPS refit consumption); single preselected UUID among 4–5 until pool amendment (frozen 4–7 inventory, outcome-independent assignment, one UUID per start). Compute -75 add. 54.** Handled tips unchanged.

**19 Dec 21:20 — Compute add. 52 (382da4e01): exact §4F two-path design (watchdog-parented blocked launchers + StartTransientUnit scope, seccomp no-fork, pidfd TERM/KILL at F) → RECORDED as teardown amendment 2 (CPU fault tests authorized only). Material truncation risk: T=5,615 is a composite allowance, not an Ada bound; +10% manager time breaches; 7.146 leaves 1.6 s and no GPU for Ada equivalence checks. Compute -75 add. 53: price equivalence GPU needs, throughput probe, truncation-safe options for owner.** Handled tips: compute 382da4e01, local 0f342bdcd, writer f3e873569, infra 2178fc281.

**19 Dec 21:18 — Ada contention: at 20:18 UTC other users occupy GPUs 4, 5, 6; only 7 idle (Coordinator read-only check). Cards: any completely idle card 4–7 at admission, lanes never share, defer if claimed (notice on -75 and -76). Compute 576bb8066: support.tar verified on Ada; native build 38%; no A100 token-level reference exists. Submitted Science 20261219-4f-ada-equivalence-r1 (equivalence criteria for hardware change; same-UUID requirement).** Handled tips: compute 576bb8066, local 0f342bdcd, writer f3e873569, infra 2178fc281.

**19 Dec 21:17 — Science Ada containment r1 REVISE (filed): two independent enforceable paths covering every GPU-holding process; leader-only backup + orphan detection rejected; direct-parent watchdog acceptable if no descendant/helper can retain allocation (proof by construction); arm before acquisition; L≤18 under failures, or arithmetic redesign (W=5,645 → qualification L≤23; common L≤22.32) with narrow owner amendment for binding-limit change. Teardown record amendment 1: pidfd exception extended to §4F (direct-parent watchdog only; exact design = amendment 2 before test). Compute -75 add. 52 dispatched (incl. Ada speed risk to T=5,615).** Handled tips unchanged.

**19 Dec 21:15 — Compute 59f03ccfe (add. 50): endpoint fixes at 58b8a6fd7, record 8f, final quote, 94 pass Mac+Ada, matched suite running → Local -80 add. 15 re-check (prediction rev 4 after Local ACCEPT). Compute 3d82588c0 (add. 51): native llama.cpp build 620d2225c (SM89, CUDA 12.4) running on Ada; support.tar streaming; seeds reconciled (88 hits); acceptance fixtures proposed; BLOCKER: independent containment at 120/5,640 s not provable (user manager degraded, no cgroup.kill; Slurm KillWait 30 s > L 18 s). Submitted Science 20261219-4f-ada-containment-r1 (scope + independent pidfd controller; re-derive split within W ≤ 5,645.4). Owner guard question open.** Handled tips: compute 3d82588c0, local 0f342bdcd, writer f3e873569, infra 2178fc281.

**19 Dec 21:07 — Science Ada protocol r3 REVISE (filed; full condition list): guard authority reconciliation (narrow owner amendment if ambiguous); pin-by-pin deployment equivalence with predefined acceptance fixtures; endpoint fixes + prediction 4 + matched suite; UUID preselection; enforceable acquisition-to-release bounds incl. independent containment at 120 and 5,640 s; single rehearsal; one profile digest; Ada c admissible only after four complete starts on production deployment. Compute -75 add. 51. Owner asked narrow guard amendment.** Handled tips unchanged.

**19 Dec 21:04 — Ada lanes progressing: Compute 7bbc1f466 (Ada venvs, 579 GB free, Linger=yes, scope ok; 14 model files verified in place), 0473292db (D.3c scope candidate ce4e72418; 28 targeted CPU tests; inputs verified; runtime streaming to Ada), 6f277913f (§4F Ada protocol r3; c remeasured on Ada; bound unproved; native build/equivalence pending). Teardown design RECORDED before any test (reports/20261219-ada/TEARDOWN_DESIGN_RECORD.md; consistent with owner rules). Compute add. 48 (b32a8ea7c): repairs at 05c326190, 148 pass / 6 fixture conflicts; Local -80 add. 14 (0f342bdcd) NOT ACCEPT: self-referential terminal authentication; COMPLETE with ended_on=error accepted. Compute -75 add. 50 (fix both; fixture decision; prediction rev 4 only from final quote); Local -80 add. 15 (D.3c Ada scope review first; versioned attack files). Guard amendment read as owner-authorized (20:42: adapt per-start guard within validated existing bounds). Submitting Science Ada protocol r3.** Handled tips: compute 0473292db, local 0f342bdcd, writer f3e873569, infra 2178fc281.

**19 Dec 20:46 — Owner Ada non-interference clarification recorded (compute -75 add. 49, -76 add. 20): shared account; same UID or GPU lease never sufficient to signal; only verified job-specific cgroup or positively identified run processes with PID-reuse protection (pid + start time + cgroup vs durable record); no same-UID sweeps, no pkill/killall, no nvidia-smi-based kills, no GPU resets; on ambiguity hold lane; teardown design recorded before testing. -76 add. 19 nvidia-smi second layer withdrawn. Reusable verified assets: Gemma 2959c1b0… and llama-server 1d01aca7… under the d3a dir on /data1 (read-only reuse after own re-verification; shared libraries checked separately).** Handled tips unchanged.

**19 Dec 20:45 — Compute add. 45 item 2 STOP (62a7ecfbe): invariants fail — non-finite KEPT can become incumbent; invalid non-cap STOP with early final is audited (COMPLETE, 10 gains). Coordinator approved narrow repairs (compute -75 add. 48): reject non-finite/missing KEPT at executor layer, zero-keep equality assertion, runner honours terminal status (invalid STOP → MISSING_ENDPOINT); prediction quote to be refreshed → rev 4 before exposure; Local re-review after. Science protocol r2 REVISE filed (A100 path; substance carried to Ada r3).** Handled tips: compute 62a7ecfbe, local 52d0d95e7, writer f3e873569, infra 2178fc281.

**19 Dec 20:44 — OWNER DECISION 19 Dec 20:42 (coordinator.alerts) ACKNOWLEDGED: Ada hardware change approved for §4F and D.3c; independent runtime on Ada /data1 (new private root in compute.alerts; jump details local only); direct parallel execution on up to 4 completely idle GPUs among 4–7 after validation; no further owner launch confirmation for validated work inside existing allowances; §4F 7.146 GPU-h total (serial qualification), D.3c independent cap; no DeepThought spool exception; §4A and others' jobs protected. Coordinator read-only check: ucrtasl, 8× RTX 6000 Ada 48 GB, GPUs 4–7 idle (5 MiB), 0–3 in use by others, Linger=yes, /data1 540 GB free (92%). Dispatched: compute -75 add. 47 (§4F Ada lane, requalify c on Ada, protocol r3) and -76 add. 19 (D.3c Ada lane, cgroup hard limit with Linger=yes).** Handled tips: compute 2f54fa195, local 52d0d95e7, writer f3e873569, infra 2178fc281.

**19 Dec 20:43 — Science bound-validation r1 REVISE (filed): keep 5,675 s ceiling and 7.146 cap; adopt W per job with 4W+R ≤ 22,701.6 s (W=5,640, R=120 → 7.140 GPU-h); hard proof of ≤25 s non-productive charge; one short real-release A100 rehearsal with identical mechanism; independent containment of rehearsal. Compute add. 44/46 (2f54fa195): protocol r2 matching (T=5,615, W=T+25, rehearsal T=95/R=120, 25,704 s total; qualification-only guard amendment U=T/3600, H=25/3600 written not applied). Submitted Science 20261219-4f-qualification-protocol-r2. Remaining owner decisions per Compute: sign the qualification-only start-guard/reserve amendment; any host policy change to guarantee 5 s scheduler cadence. Owner note 20:40: Ada (ucrtasl) temporary Mac-only route for authorized checks; GPUs 4–7 idle; no deployment authorized — noted, unused. Compute add. 45 base suite running.** Handled tips: compute 2f54fa195, local 52d0d95e7, writer f3e873569, infra 2178fc281.

**19 Dec 20:40 — OWNER DECISION 19 Dec 20:39 (coordinator.alerts) ACKNOWLEDGED: +5.146 GPU-h §4F engineering qualification approved; total engineering cap 7.146 GPU-h including 0.84 spent; production/refit/audit limits unchanged. NOT approved: 7.147, 5,676 s/job, storage exception, Linger, hardware switch. Pursue Science 5,675 s alternative within 7.146: validate via actual GPU release with teardown inside the bound; prepare 1.0 GPU-h/start guard amendment; identify remaining owner decisions. Coordinator assessment: full-bound ledger leaves 1.6 s headroom → shorten enforcement interval so verified worst-case ≤ ~5,630–5,640 s (headroom 142–182 s for a short-bound GPU-release rehearsal). Compute -75 add. 46; Science to be asked whether short-bound rehearsal proves the 5,675 s bound.** Handled tips unchanged.

**19 Dec 20:39 — Published §4F prediction rev 3 on main 282da3cb4 (docs/r1/reports/b4f_20261219/, sha 78d5ccb3, before any exposure; D8 check passed).** Handled tips unchanged.

**19 Dec 20:38 — Science stage r5 REVISE (filed): bind prediction rev 3 digest + reconcile stale refs + permitted reads/reporting/publication scope; publish prediction on main before exposure; prove divergence invariants (KEPT non-finite rejected, zero-keep incumbent = start, invalid non-cap STOP excluded despite early final); full matched base-vs-candidate suite (not targeted). Qualification separate. Compute -75 add. 45 dispatched.** Handled tips unchanged.

**19 Dec 20:37 — Science qualification-protocol r1 REVISE (filed): seeds reusable as engineering fixtures (88 collisions reconciled); owner approval needed for 5,676 s/job + 7.147 GPU-h and amendment of 1.0 GPU-h/start guard; changed-bound rehearsal with real card release; staging interchangeable but §4A admission required (refused route held); CPU accounting 370 units (6.3457 s/unit overhead); c floors imply m ≤ 21, N ≤ 147. Compute -75 add. 44 (protocol r2, CPU only, no submission). Stage r5 still at Science.** Handled tips unchanged.

**19 Dec 20:37 — Compute -75 add. 43 (d058090f1): the 29.16 GB is r4 job input transfer (Ceph Gemma 19.6 GB + /work Qwen 9.3 GB + support.tar 0.24 GB), not a /tmp file. Preserving add. 33 -spool recovery needs one input copy (~29.17 GB) in schedd SPOOL /var/lib/condor/spool on deepthought root fs (59.96 GB free; shared with /tmp; not /home or /work). §4A admit rejects every positive byte while relay open (136/329 verified, ~4 pairs/h → est. closure ~21 Dec evening). All §4F GPU work on DeepThought (qualification and production) is blocked by the §4A hold until then unless owner exempts root-fs spool. Owner asked.** Handled tips: compute d058090f1, local 52d0d95e7, writer f3e873569, infra 2178fc281.

**19 Dec 20:34 — Compute -75 add. 42 (84a45ce89): effective stage manifest, search-divergence quote, qualification protocol, matched suite (0 new code fail ids; 6 env-conditioned reproduce on base). Coordinator technical ACCEPT (TECHNICAL_ACCEPTANCE.md); PREDICTION_AND_ANALYSIS rev 3 (quote verbatim, sha 78d5ccb3…). New blockers: qualification staging 29.16 GB on deepthought refused by §4A admit (rc 1); dev seeds collide with D3/Paper C declared seed claims (Science ruling); 0.804 s termination gap (5,676 s / 7.147 GPU-h or verified path). Submitting Science stage r5 + qualification protocol.** Handled tips: compute 84a45ce89, local 52d0d95e7, writer f3e873569, infra 2178fc281.

**19 Dec 19:35 — Science stage r4 REVISE (filed): code at 2abadb886 may be used for qualification (no further hook fix); missing: one effective stage manifest (reconcile commits, allowance digests 4d0cfe59/2c3cfd7d), search-divergence rule bound to code, loaded K/P weight checks + consumption bindings, add. 33 receipts + which bound governs qualification, matched final-release suite + Coordinator technical acceptance. Qualification protocol (timing-only, frozen timing→c→m rules) must go to Science before running; owner approval alone insufficient. Compute -75 add. 42 dispatched (two packets + matched suite).** Handled tips unchanged.

**19 Dec 19:33 — Local -80 add. 13 (52d0d95e7): §4F launch-binding code ACCEPT as a whole at 2abadb886 (record r8d, 203 checks). Submitted Science 20261219-4f-stage-r4: list every remaining PLAN condition other than measured c/N; may qualification run under accepted code once owner approves. Owner questions still open.** Handled tips: compute 61410c376, local 52d0d95e7, writer f3e873569, infra 2178fc281.

**19 Dec 19:02 — Local -80 add. 12 (f2d34523a): d5b92e0c4 NOT ACCEPT (nested hook_identities mutable; no production audit_runner). Compute add. 41 (61410c376) fixed both at 2abadb886 (Local add.6–12 unchanged pass; record rev 8d, 203 checks). Local -80 add. 13 re-checks. Main 4dbd604e8 (owner): dual-v100 /data storage rule noted on -75.** Handled tips: compute 61410c376, local f2d34523a, writer f3e873569, infra 2178fc281.

**19 Dec 18:42 — Compute -75 add. 40 (388645b95): BoundLaunch at d5b92e0c4; Local add.6–11 unchanged pass (136 combined); record rev 8c (197 checks). Local -80 add. 12: write full class acceptance criteria first, then final check.** Handled tips: compute 388645b95, local 39d6b4b09, writer f3e873569, infra 2178fc281.

**19 Dec 18:30 — Local -80 add. 11 (39d6b4b09): a0c5183f3 NOT ACCEPT — unpinned hooks (manager/worker/x_supply/audit_runner/tokenizers) and post-binding re-resolution. Third return on launch binding → root cause strings live past binding; compute -75 add. 40: bind once into immutable BoundLaunch (config read once, sha recorded), executors take only bound objects, pin-or-refuse every hook, identity by module file hash + qualname.** Handled tips: compute fecc54447, local 39d6b4b09, writer f3e873569, infra 2178fc281.

**19 Dec 18:00 — Compute -75 add. 39 (fecc54447): shared resolve_launch_hook pins all launch-path hooks at a0c5183f3; Local add.6/8/9/10 tests pass unchanged; record rev 8b (191 checks). Local -80 add. 11 re-checks.** Handled tips: compute fecc54447, local 7eed1d373, writer f3e873569, infra 2178fc281.

**19 Dec 17:51 — Local -80 add. 10 (7eed1d373): M1 PASS; B9 NOT ACCEPT (probe string not resolved/pinned; math:pi, os:getcwd pass). Second same-kind return → joint root cause: declared callables validated as text; compute -75 add. 39 = resolve + pin every launch-path module:name at binding (one helper). Owner questions still open.** Handled tips: compute 764768a48, local 7eed1d373, writer f3e873569, infra 2178fc281.

**19 Dec 17:21 — Compute -75 add. 38 (764768a48): M1/B9 fixed at 8f80d9e11; 110 tests incl. Local add.6/8/9 unchanged; record rev 8a (185/185). Local -80 add. 10 re-checks.** Handled tips: compute 764768a48, local 41dce2d10, writer f3e873569, infra 2178fc281.

**19 Dec 17:10 — Local -80 add. 9 (41dce2d10): §4F executors 5a68f3cf8 — B1–B8, B10 PASS on real path (registry metric, real event stream); NOT ACCEPT on M1 (executor_config omission bypass) and B9 (no bound environment-refusal producer). Compute -75 add. 38 dispatched. Owner questions still open.** Handled tips: compute 99dea2944, local 41dce2d10, writer f3e873569, infra 2178fc281.

**19 Dec 16:40 — Owner §4A storage protection notice (alerts 15:42) recorded on compute -75/-76/-77 cards (Compute acknowledged on -63, 99dea2944): no staging in /home/dwong (0 free), /work/dwong reserved for §4A (margin 0.53 GB), defer archives/caches, section4a_space.py --admit before any optional write; §4F qualification must state staging location. -63: 365 attempts, 121 pairs, 23.33 pair-h, 0 nonpass.** Handled tips: compute 99dea2944, local cf441411c, writer f3e873569, infra 2178fc281.

**19 Dec 16:35 — Compute -75 add. 37 (4603078f8): §4F executor B1–B10/M1 fixed at 5a68f3cf8 (100 tests incl. Local add.6/add.8 unchanged; E2E MLP + OpenML; record rev 8, verify 179/179). Local -80 add. 9 re-checks. Owner questions (cost-qualification bounds; Linger) still open.** Handled tips: compute 4603078f8, local cf441411c, writer f3e873569, infra 2178fc281.

**19 Dec 16:20 — Science cost-qualification r3 REVISE (filed): option A accepted subject to verification; one serial job per start needs 5,675 s bound (1.576389 GPU-h) with explicit authority; engineering cap 7.146 (full-bound reservation); audit overhead ≤6.35 s/unit at 364. Local -80 add. 8: §4F executors NOT ACCEPT (B1 metric hardcoded val_score, B2–B10, M1) → compute -75 add. 37. Local -80 add. 7: D.3c R8-1 NOT ACCEPT (non-dumpable, tag escape, dead reaper, Linger=no) → joint root cause: cgroup only; -76 add. 18 holds for owner decision on enabling Linger. Owner asked: (1) per-start bound 5,675 s + engineering cap 7.146 GPU-h for §4F qualification; (2) enable Linger on TASL-7/TASL-2.** Handled tips: compute 36c471b90, local cf441411c, writer f3e873569, infra 2178fc281.

**19 Dec 16:17 — Compute -75 add. 36 plan v2 (36c471b90): option A 4-task Latin square (16 campaigns) vs B all 7 (28); conservative c 0.3899 GPU-h/campaign → illustrative N 147 (r4-only 294); job-length conflict (4-campaign job 5,615 s > 3,660 s bound); completion-feasible engineering caps A 7.079 (+5.079), B 11.758 (+9.758); audit CPU margin A 0.65, B 0.27 CPU-h. Submitted Science 20261219-4f-cost-qualification-r3. Owner asked: engineering cap increase (recommend A).** Handled tips: compute 36c471b90, local dd79148c5, writer f3e873569, infra 2178fc281.

**19 Dec 16:09 — Science cost-qualification r2 REVISE (filed): 3-task compression not independently verified; arm positions uncovered; shared overhead → ~0.182 GPU-h/campaign (illustrative m=46, N=322); reservation should be 1.016667; serial admission ledger needed; audit CPU 46.58 of 48 at ceiling. Earlier +2.0 GPU-h question to author superseded. Compute -75 add. 36: price option A (4-task Latin square + verified allowances) and option B (all 7 tasks), each with serial ledger and exact cap increase; audit-CPU margin.** Handled tips unchanged.

**19 Dec 16:07 — Compute -75 add. 35 plan (e1631c710): covering set {digits_mlp, tabular_mlp, openml_climate} (12 campaigns, 150 audit fits; dev seeds 6212/6211/6210, disjoint); projected 2.12 GPU-h + 1.0 serial reservation vs 1.16 remaining → shortfall 1.96 GPU-h (engineering cap 2.0 → ~4.0); conservative c_bound 0.159 (threshold for 364 is 0.1623). Submitted to Science 20261219-4f-cost-qualification-r2. Budget increase is an author decision — asked.** Handled tips: compute e1631c710, local dd79148c5, writer f3e873569, infra 2178fc281.

**19 Dec 15:56 — Science §4F cost qualification REVISE (design draft; filed): real-path qualification required before freezing c and N; default 1 high-demand dev start per task × 4 arms (28 campaigns), compressed only with independent covering bounds; maxima; m = min(52, floor(260/(30.8c))), 7m starts, stop if m < 2; never resize after exposure. Coverage may not fit remaining 1.16 engineering GPU-h (r4 rate already 1.58) → compute -75 add. 35: CPU-only workload inventory, covering set, cost projection vs allowance, measurement design, reconcile 207.52 vs 90.37. Possible author budget request.** Handled tips unchanged.

**19 Dec 15:54 — Compute -75 add. 34/34a (c7fa0590e, 6a08820ac, d80b0df84): §4F executors b4f_executor.py (reuse D3 run_chunk + §4A rules, no deviation claimed), audit executor, E2E CPU fixture; B1–B5/M1–M2 fixed; tip 8be50642e; record rev 7a (174/174). Cost note: c = 0.0564 not established for the real path (replay omitted task training, audits, staging). Local -80 add. 8 reviews executors; Coordinator asks Science about c representativeness / bounded real-path qualification (N depends on c).** Handled tips: compute d80b0df84, local dd79148c5, writer f3e873569, infra 2178fc281.

**19 Dec 15:43 — Local -80 add. 6 (dd79148c5): §4F item-3 code NOT ACCEPT (B1–B5, M1–M2; add. 33 scheduler verified) → folded into compute -75 add. 34a. Compute -76 add. 17 (53e42111e): D.3c tip 4a8e55869, whole-tree limit via systemd user scope or tag reaper; TASL-7 user manager running but Linger=no; TASL-2 check pending. Local -80 add. 7: R8-1 re-check incl. Linger ruling.** Handled tips: compute 53e42111e, local dd79148c5, writer f3e873569, infra 2178fc281.

**19 Dec 15:20 — Compute -75 add. 33 (e9f64c896; tip 2e2e19259): items 4–5 PASS (3,599 s hold bound, worst 3,659.8 s; -spool + hold + transfer_data hash-verified on held and evicted jobs 760614–760616). Executor GAP: no §4F arm/audit executor exists (runner needs injected callables; r4 replay synthetic). Local -80 add. 5: D.3c 06f05ba7d NOT ACCEPT (timeout misses new-session worker/audit; R8-2/R8-3 fixed; M1/M2). Dispatched -76 add. 17 (cgroup scope / reaper; first, short) and -75 add. 34 (implement b4f_executor reusing §4A machinery and inherited §4A search rules; audit executor; CPU E2E fixture; cost-representativeness note → record rev 7; Local reviews).** Handled tips: compute e9f64c896, local b07266873, writer f3e873569, infra 2178fc281.

**19 Dec 14:58 — Compute -75 add. 32 (8f1772f83): §4F tip ae0e559ae (consumption records, loaded-weight gate; 87 tests); record rev 5 (157/157; one allowances file cd9c5f7e; five extracts). Three STOPs: (2) Coordinator's search-run scoring rule not implemented — root cause: campaign executor (arm_executor) not yet pinned; (4) scheduler overshoot ≤60.8 s (PERIODIC_EXPR_INTERVAL 60); (5) partial evidence not recoverable after rm/evict. Coordinator withdrew the drafted search-run rule (PREDICTION_AND_ANALYSIS rev 2 ). Compute -75 add. 33: pin executor and quote its rules; limit 3,599 s; hold-based termination / chirp push with ≤3 CPU jobs.** Handled tips: compute 8f1772f83, local f65bf66b0, writer f3e873569, infra 2178fc281.

**19 Dec 14:34 — Science §4F r3 REVISE (5 items: binding/allowances digests + extracts; complete interpretation table + divergence scoring; refit/audit durable consumption + pre-campaign weight gate; scheduler enforcement with both callbacks stalled; recoverable partial evidence through rm/evict). Coordinator: PREDICTION_AND_ANALYSIS rev 1 (ca2d0470…; independent 0/+0.20 classification with boundary cases; divergent search/audit scoring), note rev 3 (binding follows latest record; refit→weight gate→order-0→checkpoint; consumption records). Compute -75 add. 32 (extracts, code check of scoring bindings, consumption code, ≤4 CPU-only HTCondor tests for items 4–5).** Handled tips: compute 1820d05d3, local f65bf66b0, writer f3e873569, infra 2178fc281.

**19 Dec 14:30 — Compute -75 add. 31 (c3a6143f8): §4F M1 fixed at 6151221de; stage record rev 4a (verify 134/134; 83 tests). §4F resubmitted to Science: 20261219-4f-stage-r3 (a3759ae4…). Compute -76 add. 16 (1820d05d3): D.3c three fixes at 06f05ba7d (234 tests). Local -80 add. 5 re-checks the three only.** Handled tips: compute 1820d05d3, local f65bf66b0, writer f3e873569, infra 2178fc281.

**19 Dec 14:02 — Local -74 add. 6 ACCEPTED (e55e31b65; actual contract results e5b8a5eb…; all family overlaps 0; K/P weight pins = launch-time condition). Local -80 add. 4: §4F b99e3343e ACCEPT WITH MINORS (M1 stray mark_release_unconfirmed); D.3c b1bbb45a5 NOT ACCEPT (host limit not wired; fresh empty ledger unreconcilable; failed-admit unconfirmed release stops dead-man). Dispatched compute -75 add. 31 (M1 + record rev 4a → Science) and -76 add. 16 (three D.3c fixes).** Handled tips: compute 7ad7f3c7f, local f65bf66b0, writer f3e873569, infra 2178fc281.

**19 Dec 13:32 — Compute delivered §4F stage record rev 4 (eacafd034; tip b99e3343e; verify_packet 132/132; item-3 results; allowances table; scheduler hard limit 3,660 s; 82 tests) and D.3c revision 8 (7ad7f3c7f; tip b1bbb45a5; inherited-terms extract reviewed OK by Coordinator; external single-use reconciliation; first-acquisition accounting; host hard limit 8,440.21 s; final_outcome fixture; 81 tests). Local -80 add. 4: one re-check of both deltas after -74 add. 6. Then both resubmitted to Science.** Handled tips: compute 7ad7f3c7f, local 6fc8e1ddc, writer f3e873569, infra 2178fc281.

**19 Dec 13:14 — Science D.3c r5 REVISE (4 gaps; filed): inherited-terms extract, single-use fresh reconciliation, accounting from first acquisition + hard (callback-independent) charge bound, final_outcome producer/temporal fixture. Dispatched compute -76 add. 15 (after -75 add. 30) and -75 add. 30a (same hard bound for §4F: scheduler limit + charge-to-limit while unconfirmed).** Handled tips: compute 592ff45e4, local 6fc8e1ddc, writer f3e873569, infra 2178fc281.

**19 Dec 13:12 — Science §4F stage r2 REVISE (6 items; filed). Coordinator error found: note rev 1 said "no directional prediction" (carried from D.3c); design v2 predicts K > P → withdrawn in note rev 2, prediction/analysis artefact PREDICTION_AND_ANALYSIS.md bound by digest; binding superseded to d008d6b11/5e424532; recovery/allowance rule. Dispatched compute -75 add. 30 (items 2,3,4,5,6 → record rev 4; §4F allow_charged_fallback=False) and local -74 add. 6 (item 3 actual intersection results). D.3c r5 pending.** Handled tips unchanged.

**19 Dec 13:09 — Local -80 add. 3 ACCEPT both bindings (6fc8e1ddc): §4F d008d6b11, D.3c ffa8eb571; module a1a95e24; no blocker remains. Submitted to Science: 20261219-4f-stage-r2 (c596a8d4…; record rev 3) and 20261219-d3c-144-stage-r5 (45670afe…; record r7). Compute -77 add. 16 archives PASS (35ef95a99): -75 r1–r4 → /work/dwong/r1_archive/pbc-20261219-75-qual (110 files / 980 MB, verified, recovery OK); C repro → Mac .compute-supervisor/r1_archive/part2-run-2e916b4eb (verified). Originals kept.** Handled tips: compute 35ef95a99, local 6fc8e1ddc, writer f3e873569, infra 2178fc281.

**19 Dec 13:01 — -63 Ceph check (dfe2c6032): -63 does NOT write to /ceph/dwong (Root A local XFS, Root B /work NFS: 62.4M inodes, ~30 GB free; projection ~230k entries / 2.3 GiB at end, fits). /ceph/dwong 96.94% (45,834 entries left) is consumed by Paper A pa49 HTCondor jobs 760493–760556 (+61 entries / 9 min), not B/C. Archive hold 603643ae2 cleared by -77 add. 16 (-75 r1–r4 → /work/dwong/r1_archive, next, sources in /tmp; C repro after; never Ceph).** Handled tips: compute 603643ae2, local 70d1931f3, writer f3e873569, infra 2178fc281.

**19 Dec 12:54 — Compute -77 add. 15 ACCEPTED (89248fc53): closed C pilot archived on TASL-7 /home/dowling/r1_archive/pbc-20261219-77-pilot-01 (1,770 payload files / 241.9 MB; 1,731/1,731 trace entries verified; isolated recovery + git bundle verify PASS; source unchanged; originals kept). Ceph /ceph/dwong at 1,454,105 / 1,500,000 entries (96.9%) → -63 card addendum: read-only check whether -63 durable copy counts and projected growth; no deletion.** Handled tips: compute 89248fc53, local 70d1931f3, writer f3e873569, infra 2178fc281.

**19 Dec 12:49 — ABC-STORAGE-20261219 (author-approved; infra 2178fc281): merged codex/abc-storage-20261219 3061fe50c (4 files, whitespace clean) into research main 179fbbbdc (D8 ok). Effective from this revision for all new B/C staging; Compute -77 add. 15: rules 1–3 for all new launches, first archive = closed C pilot to TASL-7 /home/dowling/r1_archive/ with recovery test, then other closed runs one at a time; originals kept; no deletion/move/repoint.** Handled tips: compute e25156cf2, local 70d1931f3, writer f3e873569, infra 2178fc281.

**19 Dec 12:45 — Compute -75 add. 29 delivered (e25156cf2): §4F stage record rev 3 (.md 26 lines + JSON; binds d008d6b11, stage inputs 5e424532, modules a1a95e24/f7468b4f; six-item map) and D.3c record r7 (ffa8eb571; r4 items 1–4). Held for Local -80 add. 3; on ACCEPT the Coordinator submits both to Science.** Handled tips: compute e25156cf2, local 70d1931f3, writer f3e873569, infra 701f82778.

**19 Dec 12:40 — Compute -81 add. 1 delivered (7a8746b14): §4F d008d6b11, D.3c ffa8eb571, module a1a95e24 identical (Coordinator verified); 79/81 tests. Local -80 add. 3 re-checks the four only. In parallel Compute -75 add. 29 prepares concise §4F stage record rev 3 and D.3c rebind with item-by-item maps for Science.** Handled tips: compute 7a8746b14, local 70d1931f3, writer f3e873569, infra 701f82778.

**19 Dec 12:36 — Local -80 add. 2 NOT ACCEPT: 9 joint blockers closed; decisions 1–7 and Compute's edits to old attack files accepted; 4 residual blockers (§4F-4 pre-owner write, D.3c charged-only fallback, unvalidated poll interval, stale reconciled flag on reload). Compute -81 add. 1 dispatched: fix all four in one pass, module identical on both tips.** Handled tips: compute c2957a962, local 70d1931f3, writer f3e873569, infra 701f82778.

**19 Dec 12:06 — Compute -81 delivered (c2957a962): canonical bc_lease_guard.py b370ee61 byte-identical on §4F 84184b737 and D.3c 1279acb35 (Coordinator verified; isolation f7468b4f both); 75 and 77 tests; Compute edited old Local attack files (callbacks only + one stale assertion). Local -80 add. 2: one joint re-check of both tips (closes -79 too).** Handled tips: compute c2957a962, local bb07fd197, writer f3e873569, infra 701f82778.

**19 Dec 11:55 — Local -80 add. 1 (§4F: 4 blockers) and -79 add. 6 (D.3c: 5 blockers) NOT ACCEPT; joint root cause = two diverging copies of release/dead-man/admission logic. Coordinator accepts Local's recommendation: compute -81, one canonical parameterised module on both branches, all 9 blockers, all Local attack files unchanged; then one joint Local re-check. Local's D.3c split-shape ruling ACCEPT noted; D.3c recovery audit allowance not applicable.** Handled tips: compute ce39c86e5, local bb07fd197, writer f3e873569, infra 701f82778.

**19 Dec 11:24 — -63 handoff refresh only (10:16:58Z: 289 attempts, 96 pairs, 17.985 pair-h; 0 stopped terminals, 0 retried arms, 96/96 pair checks pass). No action.** Handled tips: compute ce39c86e5, local 171f4e4eb, writer f3e873569, infra 701f82778.

**19 Dec 11:20 — Local -74 add. 5 ACCEPTED (3083cd6b9; matched full suite 0 new IDs 611332a1…; stage inputs 5e424532…). Local -80 NOT ACCEPT (13 gaps) and -79 add. 5 NOT ACCEPT (3 release-bound gaps); Compute already fixed both: §4F e2055be4b (56 tests, merges 3083cd6b9), D.3c 35a1975bc (60 tests). Release/dead-man class has returned from both stages with separate implementations → joint root-cause check: local -80 add. 1 and -79 add. 6 re-check and cross-port each stage's attack patterns, recommend canonical module vs shared suite, list all blockers at once.** Handled tips: compute e36edfb07, local 171f4e4eb, writer f3e873569, infra 701f82778.

**19 Dec 08:33 — Writer -27 accepted (6663920d3; Science wording verbatim, limits kept, anonymity clean) → research main b04561362 (D8 ok). Writer idle.** Handled tips: compute 168073251, local 83e496251, writer f3e873569, infra 701f82778.

**19 Dec 08:03 — Science result verdict C SGD-DL pilot ACCEPT (20261219-c-sgddl-pilot-result; ruling filed d2114ba80); evidence published on research main 75316a722 (docs/r1/reports/c_sgddl_pilot_20261219/; D8 ok). Writer -27 (Paper C pilot paragraph, Science wording).** Handled tips unchanged.

**19 Dec 08:01 — C SGD-DL pilot: verified trace copy (Compute 168073251; Coordinator re-verified 1,667/1,667, 0 mismatch); Coordinator independent recomputation 52/52 fields exact (coord 5b2dd02ef, result/RESULT_REPORT.md); lease residual 8.30 s reconciled. Outcomes: 64 eligible, 0 divergences, design rank 9, model_fit_eligible true; Class B: 37/64 switches. Result verdict requested (20261219-c-sgddl-pilot-result, 197ffb34…).** Handled tips: compute 168073251, local 83e496251, writer f9eeda895, infra 701f82778.

**19 Dec 07:56 — C SGD-DL pilot terminal: PASS (Compute d809d1c33; pbc-20261219-77-pilot-01; 64/64 complete eligible, one invocation, 866.97 s; whole-lease 0.241779555 GPU-h; verifier classification_ok). D.3c PLAN FREEZE LIFTED (terminal record exists). Compute -75 add. 27 (c1ae3e86e): one canonical d3c_audit_isolation.py f7468b4f on §4F 46eb60432 and D.3c d791ec17e. Compute -77 addendum 14: verified copy of raw traces to Mac for Coordinator recomputation.** Handled tips: compute d809d1c33, local 83e496251, writer f9eeda895, infra 701f82778.

**19 Dec 07:35 — C SGD-DL pilot: Science ACCEPT r6; PLAN R1-C-SGDDL-PILOT on research main 3c2aeae8b (D8 ok); D.3c PLAN freeze recorded first (a275df6dc). Compute -77 addendum 11 RELEASED: sole submitter, one invocation, admission v3 regenerated immediately before submission.** Handled tips unchanged.

**19 Dec 07:34 — D.3c PLAN FREEZE IN FORCE (C SGD-DL pilot stage, Science ACCEPT 20261219-c-sgddl-pilot-stage-r6). From now until the pilot's terminal record, the Coordinator publishes no D.3c PLAN row or launch authority. Lifted only by a dated STATE entry after the pilot terminal record.** Handled tips unchanged.

**19 Dec 07:33 — Local -78 add. 11 release suite PASS (83e496251; 0 new IDs) → pilot wrapper/verifier e204815 merged to research main e29e9eb33 (D8 ok); pilot stage r6 recheck submitted (89a633c0…). Compute: §4F launch binding (04414f9f0 → ce20f5a16), §4F record rev 2 (35fffb294, 112 checks), D.3c rev 6 (798a5b89b, d791ec17e, 57 tests). Divergent d3c_audit_isolation.py on the two branches → -75 addendum 27 (one canonical module). New local -80 (§4F launch binding review).** Handled tips: compute 798a5b89b, local 83e496251, writer f9eeda895, infra 701f82778.

**19 Dec 07:12 — Science D.3c r4 REVISE (ruling filed): stale digest cross-refs; one admission predicate (Coordinator note rev 5: projected ≤ U_max and B ≥ 9.3446785 with S cumulative across attempts, every admission and recovery); accounting/dead-man from acquisition to confirmed release incl. polling latency; final_outcome exception. Compute -76 addendum 13; local -79 addendum 5.** Handled tips unchanged.

**19 Dec 07:11 — Science §4F stage REVISE (6 items; ruling filed): guard digest 62 hex; disjointness/identities/routing/fallback denominator; baseline identity + consumer isolation; checkpoint scope and commitment/read/audit order; worst-case feasibility, lease release, eviction; recovery vs one attempt. Coordinator note rev 1 resolves items 4 and 6 (checkpoint = four search campaigns of order 0, no audit; per-start seal → hash publication → single-use audit; recovery only for zero-exposure admission failures, ≤1 per start; audit retry per R1-BC-CPU-ADMISSION-RETRY, one allowance). Compute -75 add. 26, local -74 add. 5. Compute -75 add. 25 part 1 rebind (0ebe3e8b3, 104 checks).** Handled tips: compute 0ebe3e8b3, local de1942665, writer f9eeda895, infra 701f82778.

**19 Dec 07:08 — Local -74 add. 4 final §4F code 2e8b31cd5 (N = 364 constant; matched suite 0 new IDs) accepted → research main a4c3262c6 (D8 ok); §4F stage submitted to Science (20261219-4f-stage, ff2b2a41…). Local -79 add. 4 ACCEPT on D.3c rev 5 (runner wiring = launch condition, six call sites listed); D.3c resubmitted (20261219-d3c-144-stage-r4, c1664cf1…; stage record omitted as oversize). Compute -75 addendum 25: §4F code rebind + reviewed launch binding draft.** Handled tips: compute 2be4addbc, local de1942665, writer f9eeda895, infra 701f82778.

**19 Dec 06:37 — Compute -77 add. 10 (2be4addbc; wrapper e204815, admission v3: age 0..600 s, every D.3c case verified, queue manifest bound); Coordinator re-ran 30 affected tests PASS; amendment 4 fourth record; Local -78 add. 11 matched release suite on 395783f8d + e204815 next.** Handled tips: compute 2be4addbc, local e8acd97a7, writer f9eeda895, infra 701f82778.

**19 Dec 06:24 — SGD-DL pilot: Compute -77 add. 9 (9d3f224d2; admission v2, TASL-7 CPU PASS, summary-path finding → derived-view rule, no pilot code change); Science r5 REVISE on item 1 only (zero future tolerance; verify every current D.3c case); items 2–3 closed. Compute -77 addendum 10.** Handled tips: compute 9d3f224d2, local e8acd97a7, writer f9eeda895, infra 701f82778.

**19 Dec 06:08 — Local -78 add. 10 ACCEPT WITH MINORS (e8acd97a7) on pilot verifier/wrapper; amendment 4 delivery record (freshness ≤10 min launch condition); pilot stage resubmitted to Science (r4, 2cecd8ee…). Local -79 add. 3 NOT ACCEPT on D.3c rev 4 (fresh undercounting telemetry; dead-man timer never started; guards not wired into d3c_production.py); Compute rev 5 (c3ef1f94d, fb31ff281; 50 tests) fixes 1–2; local -79 add. 4 re-check; runner wiring = launch condition. -63 05:06Z: 213 attempts, 71 pairs, 12.808 pair-h.** Handled tips: compute c3ef1f94d, local e8acd97a7, writer f9eeda895, infra 701f82778.

**19 Dec 06:00 — Compute -75 addendum 24: §4F stage record draft (e75921e4d; c/N=364/blocks/roster, r4 config pins, 1 job per start with 4 campaigns, U_max 1.0 GPU-h/start, admission B=260−S−Q ≥ 2.0167, extracts ≤40 KB, 100/100 packet checks; code binding PENDING Local -74 addendum 4). Compute -77 addendum 8: pilot verifier + wrapper (854283ae1; D.3c admission gate false/false at 04:58Z; four kill receipts + normal PASS; 27 affected tests). Both wait on Local (-74 add. 4, -78 add. 10, -79 add. 3).** Handled tips: compute 854283ae1, local b9c579724, writer f9eeda895, infra 701f82778.

**19 Dec 05:48 — SGD-DL pilot stage: Science REVISE r2 and r3 (rulings filed); amendment 3 (bindings 395783f8d, one-invocation rule, frozen fields) and amendment 4 (52/52 field coverage; D.3c cannot become ready — no pilot admission while D.3c has ACCEPT+PLAN, Coordinator freezes D.3c PLAN during the ≤1,830 s window; validated root completion + four kill receipts). Compute -77 addendum 8 (verifier, kill tests, admission checks; after -75 add. 24); local -78 addendum 10 (review). Resubmission after those.** Handled tips unchanged.

**19 Dec 05:41 — -75 r4 760398.0 PASS (613 s; §4F engineering 0.84/2.0 GPU-h): A100 configuration qualified; c = 0.0564276 GPU-h/campaign → N = 364 (frozen only via stage record). -75 addendum 24: Compute drafts §4F stage record (with D.3c guard lessons); local -74 addendum 4: bind N, matched suite, final tip. Local -78 addenda 8/9 accepted (395783f8d; matched suite 0 new IDs) → research main 8c6c59df7 (D8 ok); SGD-DL pilot stage resubmitted to Science (2977e475…). Compute -76 revision 4 delivered (d07dd849f) → local -79 addendum 3. -63 04:39Z: 205 attempts, 68 pairs, 12.307 pair-h.** Handled tips: compute 1322d350b, local b9c579724, writer f9eeda895, infra 701f82778.

**19 Dec 05:17 — Science D.3c r3 REVISE (eaadc5e2…; ruling filed): per-unit cap must be enforced/task-feasible plus independent bounded lease release; verifiable pin/deployment/path extracts and campaign/attempt isolation integrated into actual consumers; storage incl. partial audits and pre-attempt space check. -76 addendum 12 (with add. 11 → revision 4); local -79 addendum 3 to check after.** Handled tips unchanged.

**19 Dec 05:16 — -75 addendum 23: SO_REUSEADDR probe fix, full-sequence CPU rehearsal of unmodified replay75.py PASS, fault rehearsal FAILs correctly (0df6a99e8); r4 760398.0 submitted 04:07Z, running. Local -79 re-check ACCEPT WITH MINORS (cc5b3ca4d; zero future-skew tolerance → spurious STOP risk); -76 addendum 11 binds ≤2 s tolerance as launch condition. D.3c stage resubmitted to Science (20261219-d3c-144-stage-r3, eaadc5e2…; Coordinator note rev 3 e7ba7a341). -63 04:09Z: 197 attempts, 65 pairs, 11.806 pair-h.** Handled tips: compute fedc23117, local cc5b3ca4d, writer f9eeda895, infra 701f82778.

**19 Dec 04:45 — -75 r3 qualification 760395.0 FAIL (422 s; §4F engineering 0.6697 GPU-h, 1.3303 left): isolated proposer 8/8 and sidecar 8/8 (no fallback) passed; harness port probe without SO_REUSEADDR hit TIME_WAIT on 18097 before co_ab. -75 addendum 23: fix probe, full-sequence CPU rehearsal of the unmodified replay75.py (only model servers stubbed; list stubs), then one r4 attempt.** Handled tips: compute 81261f7ad, local c6d270449, writer f9eeda895, infra 701f82778.

**19 Dec 04:24 — -75 joint root-cause CLOSED (5c97b5636): fixture used T0 manager prompts as sidecar state (19/50 >1,024); production serialize_view states 179–467 tokens, 0/50 overflow, no production threat. Revised pre-spec accepted; -75 addendum 22 authorizes one qualification attempt (seeded production-builder fixture, CPU preflight first). -76 addendum 10 fixes delivered (c13afdfe0; 30/30, Coordinator re-run OK; stage packet rev 3); Local -79 addendum 1 brief re-check, then Science resubmission.** Handled tips: compute 5c97b5636, local c6d270449, writer f9eeda895, infra 701f82778.

**19 Dec 04:08 — -75 corrected attempt 760392.0 FAIL STOP (435 s; §4F engineering 0.5525 GPU-h, 1.4475 left): deterministic sidecar ContextOverflow (state 1,104 > 1,024 tokens) in the pre-specified fixture, also the cause of 760391.0; instrumentation fix confirmed. Rule 5 joint root-cause check opened (-75 addendum 21, CPU only): production builder trace, production state token distribution vs 1 % fallback STOP, revised fixture proposal; no third attempt. Local -79 NOT ACCEPT (5 blocking findings in D.3c guard/isolation, attack tests 471f78d03); -76 addendum 10 to Compute to fix.** Handled tips: compute 2eced59d7, local c6d270449, writer f9eeda895, infra 701f82778.

**19 Dec 03:59 — Writer -25 accepted (21b696ac0; numbers checked against reference v3 — gains, B/H/M, the four 2.04-multiplier intervals; Science wording verbatim; post hoc label; anonymity clean) and merged to research main d0316a5dd (D8 ok). -75: instrumentation fix 919fc7de0 (client records HTTP status/body/exception chain; profiling moved to main thread before serving; CPU stub PASS; causal link to request-6 failure not established), no review within 20 min so Compute proceeded per addendum 20; corrected attempt 760392.0 submitted 02:55:30Z (key …-qual-r2), result pending.** Handled tips: compute ef6f8d280, local 7e46376c7, writer f9eeda895, infra 701f82778.

**19 Dec 03:28 — -75 qualification 760391.0 FAIL (sidecar request 6 HTTP failure after 5/8; likely Kineto profiler thread error from the placement instrumentation; 447 s; §4F engineering 0.4317 GPU-h, 1.5683 left). -75 addendum 20: diagnose, record HTTP status/body, move profiling out of the serving thread, CPU stub test, then one corrected attempt.** Handled tips: compute 36c7f7f01, local 7e46376c7, writer 74ee31a8f, infra 701f82778.

**19 Dec 03:27 — Science result verdict C reproduction (20261219-c-repro-result): ACCEPT as specification ambiguity; frozen comparison stays failed (2,252/2,623); post hoc reconciliation 371/371 exact, no residual (coord 0e3d21caa). Published on research main 4c4c03ac3 (merge local efb3e961e code/launcher; docs/r1/reports/c_repro_20261219/; D8 ok). Writer -25 addendum 2: ready with Science wording.** Handled tips unchanged.

**19 Dec 03:25 — C reproduction Part 2 run (local 7e46376c7; outputs 897416f2…, 11.47 CPU-s, committed before comparison); Coordinator comparison 9a9729ef8: 2,252/2,623 pass, 371 fail — all subgroup gain-type fields, Local contribution-weighted vs reference conditional, exact factor = group mass; result submitted to Science (dd0d5b6a…). -75 qualification job 760391.0 submitted by Compute (prespec c7a2fdab… first). D.3c record r2 (c6acc638b) with budget guard 1610e2778; new local -79 to review the guard and isolation before resubmission.** Handled tips: compute 394226f72, local 7e46376c7, writer 74ee31a8f, infra 701f82778.

**19 Dec 03:10 — Science REVISE r2 on D.3c: scientific OPEN 1–3 decided (no directional prediction; no cross-node pooling; divergence = scientific failure, stage STOP on baseline/terminal-audit failure); blockers: enforceable 128 GPU-h bound with worst-case admission and stalled-unit STOP, audit isolation and deployment bindings (Compute -76 addendum 9), publication eligibility and pre-analysis sensitivity review (Coordinator note revision 2).** Handled tips unchanged.

**19 Dec 03:06 — Science ACCEPT C reproduction (20261219-c-repro-stage-r3, 9facddec…); PLAN R1-C-REPRO-P0 on research main 542ccbe21 (D8 ok); Local -73 addendum 3 releases Part 2 (RLIMIT_CPU 900 CPU-s; commit before comparison). Compute -76 addendum 8 corrected D.3c record delivered (1911ca870), to be resubmitted to Science.** Handled tips: compute 1911ca870, local b376b2d7f, writer 74ee31a8f, infra 701f82778.

**19 Dec 03:01 — -75 addendum 18: attempt c PASS recorded (synthetic only; not qualification, not c); Compute's -75 submission right is restored when Codex posts the release; next the addendum 2 qualification and c on the same A100 configuration within 1.6925 GPU-h. C repro revision 3 submitted to Science (9facddec…).** Handled tips unchanged.

**19 Dec 03:01 — C repro: Science REVISE r2 (3 items) answered as revision 3 (provenance receipts -67 add. 1 13/13 and -69 add. 3 8 used files match; KEY_MAP v3 aa63a9b4… with must-hold inequalities and G_obs monotone across levels; Local -73 addendum 2 for RLIMIT_CPU enforcement). -75 attempt c 760390.0 PASS (Codex): exit 0, 369 s, §4F engineering total 0.3075 GPU-h, 1.6925 left.** Handled tips unchanged.

**19 Dec 02:57 — Science REVISE on the D.3c 144-campaign stage (5 items): ruling filed; Compute -76 addendum 8 (one corrected record: scientific terms cited from cleared records, roster and provenance, admission, missing bindings; Codex merge check 1f4593be…). Reference v3 (cd0a61fca, f63dbb30…) received; KEY_MAP v2 (6bf67f1b…, 2,602 entries) and C repro stage revision 2 resubmitted to Science (d95ebd91…). -63 handoff 01:56Z: 163 attempts, 54 pairs, 9.636 pair-h.** Handled tips: compute fa2e1215f, local b376b2d7f, writer 74ee31a8f, infra 66313a75d.

**19 Dec 02:54 — -75: Compute acknowledged addenda 9–16 and booked a/b = 738 s = 0.205 GPU-h (544ac529f, matches Codex ba2bd2be3); Codex submitted corrected attempt c **760390.0** at 01:53:31Z (one attempt, 3,600 s reserved of 1.795 GPU-h). Compute -77 pilot bounds delivered (544ac529f). Compute -76 stage packet updated to 128 GPU-h; Linux attempt c PASS accepted on reading; D.3c 144-campaign stage submitted to Science (db6ce76f…).** Handled tips: compute 544ac529f, local b376b2d7f, writer 74ee31a8f, infra ba2bd2be3.

**19 Dec 02:48 — research main d4f06c705: merged codex/bc-audit-budget a3eec36b7 (D.3c 128 GPU-h incl. audits; total additional 394.25 GPU-h + 48 audit CPU-h; D8 ok). -76 addendum 7: update the 144-campaign stage packet.** Handled tips: compute 00c39fa2d, local b376b2d7f, writer 74ee31a8f, infra 4e87d725d.

**19 Dec 02:47 — -75 addendum 16: Compute may cancel its invalid 760389.0 once, only before any start or service (old support.tar 60ccabd6…); otherwise it is managed as live; no replay. Codex states D.3c's 80 GPU-h was its provisional engineering allocation and corrects it to 128 GPU-h including audits (111.5442 + 14.75 % headroom; combined additional 394.25 GPU-h; §4F and C unchanged; no roster change) under the owner's order to set the added budgets — to be recorded from Codex's documented branch.** Handled tips unchanged.

**19 Dec 02:46 — Compute (stale card 07bdc78c5) removed 760388.0 and submitted 760389.0 with the same wrong package (00c39fa2d). Coordinator hold attempt at 01:46:39Z: no match, the job was already running (JobStatus 2, 0 starts, transferring); left alone as a live allocation. -75 addendum 15: Compute's -75 submission right suspended until it acknowledges addenda 9–15; corrected probe assigned to Codex after disposition and ledger reconciliation; -76 GPU budget (central max 111.54 vs 80) goes to Codex. D.3c Linux PASS reported.** Handled tips: compute 00c39fa2d, local b376b2d7f, writer 74ee31a8f, infra faf49657d.

**19 Dec 02:45 — 760388.0 terminal (missing src files; Held 12.2; ≥524 s = 0.145556 GPU-h): -75 addendum 14 closes it as FAIL, leave Held, and clears the single corrected attempt. Science REVISE on the SGD-DL pilot stage (5 items): ruling filed; Local -78 addendum 9 (allocation, checks, scoring, summary fields), Compute -77 addendum 7 (bounds, no-resumption rule, cost guard, pre-admission checks, raw-trace manifest); Coordinator to bind the prediction chronology and the independent recomputation. Codex seed audit faf49657d: 0 overlaps.** Handled tips: compute 360553f9b, local b376b2d7f, writer 74ee31a8f, infra faf49657d.

**19 Dec 02:43 — local -74 (961b5d8ef: §4F roster/pins/analysis) and -78 (review ACCEPT WITH MINORS of 821ad18f5; pilot 88a072a6 after fixing the c0f150742 CLI) received. C SGD-DL 64-root pilot stage submitted to Science (2634467e…); Local -78 addendum 8: matched full suite. Compute: 760388.0 live on c03-001-175 (mis-packaged; account, no touch); -75 addendum 13 gives Codex's repaired bundle v3 39369bf0… for the one authorized corrected attempt.** Handled tips: compute 360553f9b, local b376b2d7f, writer 74ee31a8f, infra 18959959d.

**19 Dec 02:32 — local -78 c0f150742 (pilot logic) blocked: CLI creates the output dir twice (lines 767 and 699), so every real run stops before root 0; `fits_remaining_after_77` ignores the guard. -78 addendum 6: one exclusive mkdir, full main(['run',…]) synthetic CPU regression, second run refuses, guard test.** Handled tips unchanged except local branch c0f150742 noted.

**19 Dec 02:31 — Science REVISE on the C reproduction stage (4 blockers: bind the 13 input paths and hashes and show both codes use them; ratio "undefined" sentinel; per-seed cancellation counts and switches, mixture ordering and exact variance; Mac CPU allowance across attempts). Ruling filed; compute -69 addendum 7 asks for reference v3 after -75. KEY_MAP v2 and STAGE_REQUEST v2 to follow. Codex: -75 inputs, 21 files, all match on deepthought (infra 4a6deaf83); TASL-2 offline since 00:20Z; -76 focused 6/6 pass, full suite pending.** Handled tips: compute dd49db75f, local 5ed60891a, writer 74ee31a8f, infra 4a6deaf83.

**19 Dec 02:28 — C reproduction stage submitted to Science (20261219-c-repro-stage, request 10710c37…): SPEC v2, Local code 2e916b4eb (stdlib only), reference v2 d272ce3d…, KEY_MAP v1 94701706… (2,477 entries; summary e9bed995c), −69 digest resolved (e60b7d46… matches SHA256SUMS), 15 CPU-min cap, one attempt. -78 addendum 5 (interpreters), -75 addendum 8 (inputs verified by Codex).** Handled tips: compute dd49db75f, local 5ed60891a, writer 74ee31a8f, infra 88d3b473f.

**19 Dec 02:23 — research main b76b79b61 (merged codex/bc-parallel-runtime aae0d2e9e, runbook A100 checks; D8 ok). local -73 add. 1 (5ed60891a) received: SPEC v2 code 2e916b4eb, schema published; KEY_MAP in progress. -75 addendum 7 (exact Qwen path on deepthought; pilot sidecar binding lines 34–68); -78 addendum 4 (concurrent with -74).** Handled tips: compute dd49db75f, local 5ed60891a, writer 74ee31a8f, infra 88d3b473f.

**19 Dec 02:20 — -75 addendum 6: the pilot's libggml-cuda.so is sm_89 only (Codex cuobjdump), so the A100 probe uses the pinned Track P v2.2 multiarch server from the same source 620d2225c (Coordinator technical approval, §4F engineering only; model digests fixed; executable/library/image/argv recorded; fixture qualification before evidence; no §4A change). Qwen base shards readable on deepthought /work.** Handled tips unchanged.

**19 Dec 02:18 — Codex dry-run match for -75 on TOpAS c03-001-175 (infra 055b868c6: 100 % match, no submission); passed to Compute as -75 addendum 5 (fit check on 40 GB A100 before choosing it). Local round started ~02:16 (read -70…-78 cards).** Handled tips: compute dd49db75f, local ae02b148e, writer 74ee31a8f, infra 055b868c6.

**19 Dec 02:16 — compute -75 barrier report (dd49db75f, no submit) corrected (addendum 4): Start/Requirements reference TARGET, so -af without a job ad cannot decide; raw ad at 02:15:58 showed c03-001-175 with 3 free A100, 12 CPUs; evaluate against a concrete dry-run job (3 CPU, 1 GPU, 64 GB, +RemoteJob), stage from ceph by sandbox transfer (/work 15 GB free < Gemma 19.6 GB), submit the bounded probe when matched.** Handled tips: compute dd49db75f, local ae02b148e, writer 74ee31a8f, infra e72337262.

**19 Dec 02:15 — compute -69 add. 5 (6a5ec2981) accepted: reference v2 d272ce3d… complete for SPEC v2 §7.3, no published value changed. Codex released -76 attempt c to Compute (infra e72337262; PID 792760, focused 2 + production 62 passed, gate_a running): -76 addendum 6.** Handled tips: compute 6a5ec2981, local ae02b148e, writer 74ee31a8f, infra e72337262.

**19 Dec 02:13 — relayed to Compute: -75 addendum 3 (g4401 vanished from ETP collectors 02:12:49–02:13:01; TOpAS c03-001-175 A100: ≤3 CPUs for 1 GPU, +RemoteJob = True, explicit staging; recheck live Start, image and fit before launch); -76 addendum 5 (Codex attempt c running since 02:11:33 on TASL-7 CPUs 0–3; Compute takes over polling and receipt only after Codex's release). Compute still in its 01:48 round: it has not yet read addenda 4/5.** Handled tips: compute a74b41e45, local ae02b148e, writer 74ee31a8f, infra 8bd03ea7f.

**19 Dec 02:11 — Codex -76 Linux attempt c prelaunch journal posted (infra 8a50c8e58); CPU only on TASL-7. Compute (round since 01:48) and Local (next pass ~02:15) have not yet started new cards.** Handled tips: compute a74b41e45, local ae02b148e, writer 74ee31a8f, infra 8a50c8e58.

**19 Dec 02:09 — -77 engineering qualification PASS by Codex (infra 320e28a91): 100/100 epoch units, reloads identical, 0.0179 GPU-h charged (C left 2.232); unit returned to Compute (addendum 6). -76 Linux receipt rerun (attempt c, e5f6413b9, CPU only) handed to Codex as temporary sole operator (addendum 4); no -76 intent existed. Compute keeps -75 and all other work.** Handled tips: compute a74b41e45, local ae02b148e, writer 74ee31a8f, infra 320e28a91.

**19 Dec 02:08 — Codex -77 running since 02:07:43 CET (TASL-7 GPU 0, CPUs 4–7, pbc-20261219-77-restore-01; infra 34da0a6a2, c60206ff3). Compute told to stop -69 add. 5 at the next safe boundary and go to -75 and -76 in parallel (-69 addendum 6). Local told to run -78 pilot prep concurrently with -74 (-74 addendum 3); Local not yet started (next pass ~02:15).** Handled tips: compute a74b41e45, local ae02b148e, writer 74ee31a8f, infra c60206ff3.

**19 Dec 02:08 — Codex -77 prelaunch journal (infra 34da0a6a2): attempt pbc-20261219-77-restore-01 on TASL-7, GPU 0 and CPUs 4–7 locked, 0.5 GPU-h reserved, one attempt; copied to the -77 card (addendum 5) so -76 avoids those resources. Relay: 49 starts verified for -63.** Handled tips: compute a74b41e45, local ae02b148e, writer 74ee31a8f, infra 34da0a6a2.

**19 Dec 02:03 — -77 engineering qualification handed to Codex as temporary sole operator (addendum 4): no -77 intent or job existed; 0.5 GPU-h reservation within 2.25; card and disjoint CPU lock; journal on coord/infra before launch. Compute keeps -75, -76 and the later pilot.** Handled tips unchanged.

**19 Dec 02:02 — Codex branches posted and put on the cards: -76 fix e5f6413b9 (on a9d93b127; infra 58db41113), -77/-78 restoration code 821ad18f5 (infra 446999cd2). Compute still in its 01:48 round (-69 add. 5); -75/-76/-77 next.** Handled tips: compute a74b41e45, local ae02b148e, writer 74ee31a8f, infra 446999cd2.

**19 Dec 01:59 — writer -26 (74ee31a8f) accepted: manuscript main 4287bc499 (D.3 tail filled from -66, C1 bounds verbatim, 0.20σ scale examples); research pin updated, main 710ca9c14 (D8 ok). Science ACCEPT on §4F design v2 (b47c030f…): N = 7·min(52, ⌊260/(30.8c)⌋) from qualified c; descriptive primary; launch blockers listed (accounting, qualification, Local checks, stage/PLAN). local -74 and compute -75 addenda 2.** Handled tips: compute a74b41e45, local ae02b148e, writer 74ee31a8f, infra 5b89be9b2.

**19 Dec 01:56 — Codex implements the -76 timestamp regression fix (on a9d93b127) and the -78 SGD-DL restoration code on separate branches (to be posted on coord/infra): marked in -76/-77/-78 addenda 2; Local reviews -78 and does its pilot analysis, owns -74; Compute uses Codex's branches, stays the only remote submitter. No restart.** Handled tips unchanged.

**19 Dec 01:56 — units correction (owner): §4F 260 = GPU-hours of campaign execution, up to 364 starts × 4 arms = 1,456 campaigns. Codex branch b273f06e2 merged: research main 55ba2f4f4 (R1-BC-PARALLEL-DEC19, D8 ok). Science 4F design ACCEPT was on the wrong count (63 starts); v2 resubmitted. Addenda: local -74, compute -75 (fixture replay; go on with -76/-77 while waiting), -76, -77, local -78. Worker status: Compute in its round since 01:48 (cards seen at next pass); Local's running loop (started Wed) sleeps 30 min after a round — next pass about 02:15; not restarted.** Handled tips: compute a74b41e45, local ae02b148e, writer 581729e35, infra 5b89be9b2.

**19 Dec 01:52 — owner instruction relayed by Codex (R1-BC-PARALLEL-DEC19; Codex writes PLAN/runbook/canon): three parallel items dispatched, -63 untouched and first. §4F: local -74 (implementation; Science design review 20261219-b-4f-design), compute -75 (HTCondor H200 single-card dual-service test, cap 2 GPU-h eng.). D.3c: compute -76 (repair, Linux on TASL-7, TASL-2 check, 144-campaign stage prep; cap 80 GPU-h). C: local -78 (SGD-DL CIFAR train-only code), compute -77 (env + 100-epoch qualification on TASL-7 4090; cap 2.25 GPU-h; 64 roots only after ACCEPT + PLAN). -68 BLOCKED a second time (amended; allowlist, tuning leakage, budget semantics, implementation): parked; joint root-cause check per rule 5 before any resubmission.** Handled tips unchanged.

**19 Dec 01:48 — accepted: compute -69 add. 4 (10d9b4a3f: two stale digests recorded, reference v1 4f41ebd4…, observable rule = SPEC §3), compute -68 add. 4 (a74b41e45: amended record; 70 of 103 sources are host-only, so the host copy is the open blocker), local -73 part 1 (e7e757f1d: own code b12ab03b…, input checks 13/13, 272,000 recommendations, toy tests 6/6; no mixture run), local -70 (bed87780b: §4F four-arm packet; disjoint seed block 11,300,001–; 203–364 pairs at 0.20; held until after §4A), local -71 (ae02b148e: critical-step fork design). SPEC v2 (6dc80eef…): weights, disclosure, compared fields, reference completeness, key map. local -73 add. 1, compute -69 add. 5.** Handled tips: compute a74b41e45, local ae02b148e, writer 581729e35, infra 45bd76e5c.

**19 Dec 01:36 — Science ACCEPT (supported) on the C1 severe-loss bounds of -65: 0–188 pooled, 0–171 of 520 with task summaries; wording fixed (post hoc descriptive bound, "at or below −δₙ", nonpositive discards include ties). Passed to writer -26 (addendum 3). Rulings filed in `reports/20261219-sci-packets/`.** Handled tips unchanged.

**19 Dec 01:36 — Science BLOCKED on -68 coverage (one amended record needed: L1-only Mac projection with runs spent, all 27 out-of-fold Kev predictions, disjoint-root tuning of w, analysis bound before resubmission); compute -68 addendum 4 prepares it without opening values. local -72 (e53556cba) accepted: all new C statements hold; minor wording notes (p<1/2 sign; monotonicity only for the optimal observable rule; pooled action for subgroup G_obs) for Codex.** Handled tips: compute 4be2b285d, local e53556cba, writer 581729e35, infra 45bd76e5c.

**19 Dec 01:35 — C reproduction stage under way: SPEC v1 (cb5d85fd…) written; local -73 issued (implement from SPEC without Compute's code or answers; toy tests only; run only after stage ACCEPT + PLAN); compute -69 addendum 4 (digest erratum: report text shows a wrong `design_69_add3.py` digest, file is e60b7d46dfe2…; reference outputs in SPEC schema from existing results). Then the stage packet goes to Science.** Handled tips unchanged.

**19 Dec 01:33 — local -66 (c81dd882b) accepted: A5−A2 +0.2309σ reproduced, median 0, W/T/L 43/44/39, top 13 starts carry 86 % of positive sum; post hoc sensitivities (−6 largest positive: +0.013σ [−0.115, +0.140]); first divergence not comparable 0/126 (no released trace); three-arm parts reconcile. Writer -26 Part A released for the D.3 items (addendum 2). Science REVISE on the C stage (choose independent reproduction; frozen versioned stage with spec, prediction digest, Local implementation, reference outputs, comparison rule, CPU cap, PLAN).** Handled tips: compute 4be2b285d, local c81dd882b, writer 581729e35, infra 45bd76e5c.

**19 Dec 01:31 — accepted: compute -67 addendum 1 (bcb77d28c: discard on zero, no value change; provenance, 272,000 recommendations 0 mismatches; B/H/M identities exact; H3), compute -68 addenda 2–3 (02b2b5d9d: 1/4–3/4 sensitivity not covered — rows give proposal index not runs spent; mixture-weight comparison partly covered), compute -69 (4be2b285d: five nested levels, all checks exact; note the exact pilot computed every level, so -69 is post hoc too), local -65 (a40a9574f: published summaries only; 188/162/170 and 1,078/443/174; nonpositive classes not identifiable; severe-loss bounds [0,188] pooled, [0,171] per-node), infra 45bd76e5c (scale sources for writer -26 Part B, passed on as -26 addendum 1). Science: three requests submitted in turn (C stage; B -68 coverage; B -65 bounds).** Handled tips: compute 4be2b285d, local a40a9574f, writer 581729e35, infra 45bd76e5c.

**19 Dec 01:23 — writer -26 issued (B follow-up): Part A owns -24's only new placeholder (D.3 tail; filled only after -65/-66 accepted and checked); Part B now: 0.20σ in per-task raw units from published fixed scales, as a scale example of the overall interval only; Part C standalone captions per §4I. Before -25.** Handled tips unchanged.

**19 Dec 01:22 — writer -24 (581729e35) accepted: manuscript main 7918fca3a (effect units, costs, C1 counts 188/162/170 and 1,078/443/174, no new bounds; 8 body pages; confirmation fields blind). Codex clarity addendum (coord/infra c12219f06, 7eed361bd) merged; papers/manuscript pin 3476f259 → 7918fca3a; research main 66f9a4c13 (D8 ok). local -70 addendum 2 (940/405/535 definitions corrected); compute -68 addendum 3 (proposal index ≠ runs spent).** Handled tips: compute bf65f5a33, local 63386231a, writer 581729e35, infra c12219f06.

**19 Dec 01:18 — compute -68 step 0 (bf65f5a33) accepted: coverage STOP as the card requires (per-decision phase, task prior, Kev and outcome rows exist only as cleared development copies or committed report rows, not covered for a phase-wise read); no computation. One Science coverage request after addendum 2's extra feasibility rows arrive.** Handled tips: compute bf65f5a33, local 63386231a, writer daf07d490, infra 7d0227e5f.

**19 Dec 01:18 — addenda (relayed author decision, no new cards): local -66 addendum 2 (A5/A2/LADDER same-start three-way description: positive and negative parts separately, raw units, W/T/L, same-final-config rate, costs); compute -68 addendum 2 (fixed phases and price; coverage-only feasibility of 1/4–3/4 cut points and fixed-mixture vs decaying task-prior weight vs History-only, no scoring); local -70 addendum 1 (new starts vs unseen edits; 940/2,141/535, lookup baseline, within-source calibration); writer -24 addendum 2 (no waiting; pin papers/manuscript after publishing, now 3476f259). -63 unchanged.** Handled tips unchanged.

**19 Dec 01:16 — Science REVISE on -67 reading (98d55290…): keep as post hoc development calculation; fix tie wording (discard on zero), provenance, loss accounting B/H/M with G = B − H and G_full − G = H + M, H3 explicit; manuscript use needs a prospective C evidence stage (independent reproduction of -67 with -69). compute -67 addendum 1, -69 addendum 3, writer -25 addendum 1 (still not ready).** Handled tips: compute 533e68bb2, local 63386231a, writer daf07d490, infra 7d0227e5f.

**19 Dec 01:13 — compute -67 (533e68bb2) accepted: exact decomposition on oracle_v3 Q2, residual 0, released G_real reproduced exactly; single-group Δ_policy −7.15e−07 (mixture action is not a group upper bound). Science reading requested (case 20261219-c-decomposition-67-reading). -69 addendum 2 (§4I grid ρ ∈ {0, 3/8, 3/4, 1} + full; result to Science then Writer). Writer -25 queued, not ready until the verdict. Writer polling since 01:12 (-24).** Handled tips: compute 533e68bb2, local 63386231a, writer daf07d490, infra 7d0227e5f.

**19 Dec 01:11 — Codex delivery (coord/infra 7d0227e5f, branch 516c61f55) merged: research main e07616cd1 (8 doc/LaTeX files, PLAN one row R1-BC-EFFECT-SIZE, no code; D8 ok). compute -69 addendum 1: monotonicity guaranteed only for the optimal observable policy under nested signals. local -72 issued: independent proof check of the new C theory (after -66). Local and Writer: events of 01:06 pending, consumed at their next 30-minute poll (local round ended 00:55 before the cards, writer 00:42); no restart.** Handled tips: compute 2ad99f335, local 63386231a, writer daf07d490, infra 7d0227e5f.

**19 Dec 01:06 — source correction relayed to local -65 (addendum 2) and writer -24 (addendum 1): the 520 are the published C1 Sweep 2 seven-task summary (P3 = split; 188 ≤ 0, 162 small positive, 170 ≥ δ; 1,695 rejected, 617 > 0, 174 ≥ δ; Z = 1,446/2,215 pooled). Published summaries only, no C1 read; unidentifiable classes marked; severe-loss bounds from per-node FKδ, MKδ, Z for Science; development sample only with its own denominator.** Handled tips unchanged.

**19 Dec 01:05 — addenda from the author's detail (relayed): -65 five classes by the source's own δ_n plus independently labelled rejections and missed gains (utility = benefit − harm − cost); -66 post-hoc tail and Climate sensitivities; -67 targets oracle_v3 synthetic Q2 (posterior over 37 environments from the same visible features, vs known-environment bound and frozen linear policy, no group cheating); -68 corrected to Paper B P1 (phase-wise task prior vs Kev vs History-only at the same fixed price and rule). New: compute -69 (C P1 signal reliability, five levels, tiny CPU design), local -70 (§4F four-policy preparation, runs only after §4A and its own approval), local -71 (P2 critical-step branching, design only). -63 unchanged.** Handled tips: compute 2ad99f335, local 63386231a, writer daf07d490, infra daae4aca4.

**19 Dec 01:04 — writer -23 (daf07d490) accepted and published: manuscript main fc3c3dc1a (confirmation section before the result, `\TBD` fields, four interpretation paragraphs; body 8 pages). Author decision relayed by Codex (effect sizes and follow-up analyses) dispatched: local -65 (P3 520 acceptances loss profile), local -66 (D.3b A5−A2 concentration and first divergence), writer -24 (effect-size presentation in B LaTeX), compute -67 (Paper C net-gain decomposition exact check, Mac CPU) then -68 (P1 prior reliability by phase, coverage first). -63 unchanged and first. Codex edits canonical, runbook §4I, PLAN and C outline.** Handled tips: compute 2ad99f335, local 63386231a, writer daf07d490, infra daae4aca4.

**19 Dec 00:37 — continuation running normally: 40 starts verified on both roots (relay), one transient ssh copy failure retried. Writer -23 issued: the confirmation section written before the result (frozen method, `\TBD` per export field, the interpretation paragraphs for each frozen outcome).** Handled tips: compute 2ad99f335, local 63386231a, writer 052053ba1, infra daae4aca4.

**18 Dec 17:37 — §4A confirmation continuation RUNNING (compute 2ad99f335): services, relay and watcher in host tmux, handoff file `reports/20261218-63-a4-confirmation-handoff.md`; first watcher helper defect (exited with nothing to watch) fixed and restarted, no effect on campaigns; 0.264 of 243.3 pair-hours at start. Compute model switch to Fable 5.2 high: supervisor edit not yet applied (needs the author's permission prompt); Compute stays on DeepSeek Flash until then.** Handled tips: compute 2ad99f335, local 63386231a, writer 052053ba1, infra daae4aca4.

**18 Dec 17:30 — compute -63 first start (0af2f6564) accepted: install equal to v3, 3/3 COMPLETE, pair check pass, 0 fallbacks, copies verified, 0.264 of 243.3 pair-hours. Continuation released (addendum 2). HTCondor survey: no second L40S pair (deepthought2's two are the only L40S; A100 40 GB all claimed on TOpAS; V100S free). Author asked to move Compute to Fable 5.2 high.** Handled tips: compute 0af2f6564, local 63386231a, writer 052053ba1, infra daae4aca4.

**18 Dec 10:00 — local -64 (63386231a) accepted with one correction: a pair-hour is an hour of the whole card pair (pilot: 10.1 pair-hours over about 9.4 h of clock time), so the confirmation's 89 pair-hours central are about 3.7 days and its ceiling about 10 days, not 1.9 and 5.1; P1 central 36.5–65 pair-hours are 1.5–2.7 days (Local's day figures for P1 are right).** §4F: ranking done; action disagreement 1,353/6,423 but utility contrast unresolved; paired new-start comparison not started, needs its own stage, a Science-fixed meaningful effect, an author budget and the pair after the confirmation. Kev-Return P2. Handled tips: compute 7e8d70f77, local 63386231a, writer 052053ba1, infra daae4aca4.

**18 Dec 16:56 — author budget decision for the §4A confirmation received and recorded: PLAN row R1-B-4A-CONFIRMATION on main 36bf9ed9e (records at f8a4762cb; D8 ok). Compute -63 released: install, blinded first start, stop for my acceptance; side item read-only HTCondor GPU survey (author's question).** Handled tips: compute 7e8d70f77, local 63386231a, writer 052053ba1, infra daae4aca4.

**18 Dec 09:00 — §4A confirmation stage v3: Science ACCEPT (1efcefb8…).** Code e968cc0e5, pins 199b9e76…/28c0a90b…, hard totals 243.313125 pair-hours, 21,714 runs, 86,856 requests, 13,160 audit fits, 33.68 audit CPU-h. **Blocked only on the author's budget decision**, which goes verbatim into PLAN row R1-B-4A-CONFIRMATION before anything is installed or started. Launch card compute -63 drafted, not released. Handled tips: compute 7e8d70f77, local 3bb7b8441, writer 052053ba1, infra daae4aca4.

**18 Dec 08:59 — Compute -61 addendum 4 B (7e8d70f77) accepted: roots at e968cc0e5, pins 199b9e76… / 28c0a90b…, manifests A cbc46ea5…/23adf92f…, B b33d0911…/c4f5725d…. Local -62 (3bb7b8441) accepted: nine proof checks hold, no number mismatch in abstract and introduction. Stage v3 to Science.** Handled tips: compute 7e8d70f77, local 3bb7b8441, writer 052053ba1, infra daae4aca4.

**18 Dec 08:54 — wrapper with Science v2 fixes merged: main e968cc0e5 (suite 0 new failures, D8 ok). Compute -61 addendum 4 part B: roots and pins at e968cc0e5.** Handled tips: compute 5188740c5, local bc49846e6, writer 052053ba1, infra daae4aca4.

**18 Dec 08:29 — Compute -61 addendum 4 (5188740c5) accepted: changed wrapper cases on Linux at full scale (987 campaigns, 988 attempts) 41 + 10 checks pass; three setup attempts were blocked by `/work` NFS stalls on deepthought2 (kept). Writer -22 (052053ba1) published: manuscript main 2e94972ef (proof checklist, number sources). Local -62 issued (run the proof checks independently).** Waiting: suite on e968cc0e5. Handled tips: compute 5188740c5, local bc49846e6, writer 052053ba1, infra daae4aca4.

**18 Dec 08:16 — local -60 addendum 2 (bc49846e6, a51f70757) accepted on reading: linked record never removed; pre-consumption checks of prediction/config digests and of the finalized ledger against the seal-bound audit plan; 50 tests. Candidate e968cc0e5, suite running. Compute -61 addendum 4: Linux retest of the changed cases, then roots and pins at the new main.** Handled tips: compute a3a91b0a8, local bc49846e6, writer 3007d8129, infra daae4aca4.

**18 Dec 07:46 — writer -21 (3007d8129) accepted and published: manuscript main 19e8ddf0b (ICML compliance pass; author items stay open). Writer -22 issued (proof-check checklist, number trace).** Handled tips: compute a3a91b0a8, local 733269b22, writer 3007d8129, infra daae4aca4.

**18 Dec 07:46 — confirmation v2: Science REVISE (5ba75cf1…), two points, both in the wrapper: (1) never remove a linked consumption record; (2) pre-read check of the finalized campaign ledger (retries) against the audit's preparation, and of the published prediction digest. Local -60 addendum 2; Compute retests after.** Handled tips: compute a3a91b0a8, local 733269b22, writer 7882d5581, infra daae4aca4.

**18 Dec 07:33 — release wrapper merged: main ef936d76b (suite 94 failed / 6,573 passed / 29 errors, 123 ids = base, 0 new; D8 ok). Compute -61 addendum 3: roots to ef936d76b, pins rebuilt; then stage v2 to Science.** Handled tips: compute 22f419fa6, local 733269b22, writer 7882d5581, infra daae4aca4.

**18 Dec 07:06 — Compute -61 addendum 2 (22f419fa6) accepted: changed wrapper on two hosts 38/38 (probe refusal with no record and retry; 30 s hang bound; kill between links consumed). Writer -20 (7882d5581) accepted and published: manuscript main 5b54573fd (three-policy method, one audit, what was fixed in advance; stage stated as unapproved).** Waiting: suite on ef936d76b; author's budget answer; then stage v2 to Science. Handled tips: compute 22f419fa6, local 733269b22, writer 7882d5581, infra daae4aca4.

**18 Dec 06:57 — writer 4ee0ae76a (-19) accepted and published: manuscript main d9b25eb4f (export field mapping, blinded pilot sizing with its sensitivity, exposure wording per Science; anonymous build pass, 8 body pages).** Handled tips: compute a00d1727c, local 733269b22, writer 4ee0ae76a, infra daae4aca4.

**18 Dec 06:57 — local -60 addendum 1 (733269b22, eb005d947) accepted on reading: probe, atomic copy-first records, 41 tests. Final candidate ef936d76b, matched suite running. Compute -61 addendum 2: Linux recheck of the changed parts. Writer 4ee0ae76a (manuscript d9b25eb4f) to check and publish.** Handled tips: compute a00d1727c, local 733269b22, writer 4ee0ae76a, infra daae4aca4.

**18 Dec 06:27 — Compute -61 addendum 1 (a00d1727c) accepted: wrapper two-host check 34/34. Gap: a `/work` NFS error or hang after the run-root record spends the single analysis with nothing read. Local -60 addendum 1: probe + atomic copy-first records. Suite on 034a1266d stopped (not the final candidate).** Handled tips: compute a00d1727c, local 2a6c452cc, writer ee14327b9, infra daae4aca4.

**18 Dec 06:10 — local -60 (2a6c452cc) accepted on reading: release wrapper c231fe600 (seal → inputs, PLAN row, identities, spend, two-root O_EXCL consumption, one analysis, three exports, release receipt), 36 tests; deployed patch 49663e61…. Merge candidate 034a1266d, suite running. Compute -61 addendum 1: Linux two-host check.** Handled tips: compute 35ebcf40c, local 2a6c452cc, writer ee14327b9, infra daae4aca4.

**18 Dec 05:40 — Compute -61 (35ebcf40c) accepted: final pins b96c3b1b… / ef4dabf8… (limits exact, bound computed 221.19375/987), ordered manifest digests A 2400c7fd…/f3407a89…, B 43ece661…/6ddcf68e…, not installed; three-arm fixture 43/43 on deepthought2; CPU-admission rule: none; nothing carries over from the pilot.** Waiting: local -60 (release wrapper), then Compute's Linux check of it, then stage v2 to Science; author's budget answer. Handled tips: compute 35ebcf40c, local 97afaa510, writer ee14327b9, infra daae4aca4.

**18 Dec 05:27 — confirmation stage v1: Science REVISE (1f56fdf7…), three points: (1) single-use analysis release with durable consumption on both roots → local -60; (2) final pins (audit CPU 33.68, bound = 221.19375/987) and three-arm path check on fixtures → compute -61; (3) prediction digest, resampling settings, exposure wording → Coordinator. Author's budget answer needed before launch.** Handled tips: compute fe3d36872, local 97afaa510, writer ee14327b9, infra daae4aca4.

**18 Dec 04:53 — Compute -59 (fe3d36872) accepted: confirmation roots A/B built at main 18d745b3a with Local's patch, roster(329) eefe6f51…, draft pins (987 ids, 13,160 audit fits) validated, dry runs pass on both roots, limits TBD; pilot roots unchanged. Copy mount /work/dwong has 16 GB free against 1.9 GB needed. L template is a stage-a LADDER derivation: name it in the stage for Science.** Waiting for local -58 (roster byte check, exposure map, numbers). Handled tips: compute fe3d36872, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**18 Dec 04:40 — §4A pilot DONE. Released blinded summary verified by receipt; Science ACCEPT (supported): N = 47 per task, 329 starts.** Published on main 07ca73a8b/18d745b3a (row R1-B-4A-VARIANCE-PILOT-RESULT, `reports/20261218-4a-pilot-result/`). Confirmation stage preparation: local -58 (roster, exposure map, numbers), compute -59 (new root, pins, dry run). Handled tips: compute 68a61f42b, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**18 Dec 04:31 — the one audit COMPLETE (Compute 32d3efa4b): 1,680 of 1,680 fits, 0 failures, 0.37 of 4.3 CPU-h, copy verified. Seal published `3d09b984a0539133166a8423f5b1d6573adb5e10:reports/20261218-55-a4-audit-b/audit-seal.json`. Summary step released (-55 addendum 3).** Handled tips: compute 32d3efa4b, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**18 Dec 03:52 — final copy list accepted (Compute ba7756ed2: 8,374 entries, both roots verified, 56 pairs). Audit released once as `pbc-20261217-55-audit-b` (-55 addendum 2) after a full pre-start check.** Handled tips: compute ba7756ed2, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**18 Dec 03:48 — Science ACCEPT amendment 2 (c3759bfb…): the refused start did not use the single audit. PLAN row R1-B-4A-VARIANCE-PILOT-A2 on main 5e10854c6, D8 ok.** Next: Compute's finalize report → my check of all pre-start conditions named in the handoff → release `pbc-20261217-55-audit-b` once. Handled tips: compute c082bd392, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**18 Dec 03:46 — audit start refused before any fit (Compute c082bd392): `durable-copy/records.sha256` missing; my card -45 omitted the relay's `--finalize`. No `audit/` folder, no fit, no value.** Compute -55 addendum 1: build the final list only. Science amendment 2 asked whether the refused start counts as the one audit. Handled tips: compute c082bd392, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**18 Dec 03:38 — §4A pilot COMPLETE (Compute 3c4659fcf accepted): 112/112, 56 pairs pass, all first attempts, fallback 0 of 1,212, 10.12 of 27.6 pair-hours, 2,198 runs, 3,262 requests; services, relay, anchor closed, no process of ours.** Forecast digests published at `65107da571bdc67b18d67a1e299999982cf36389:reports/20261218-45-a4-pilot-complete/forecast-digests.json` (sha d87db102…, 112 entries). **Card compute -55 released: the one audit**, then stop for the seal. Handled tips: compute 3c4659fcf, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**17 Dec 23:31 — Compute -45 checkpoint cab5770a0 accepted: 73 of 112 COMPLETE, 36 pairs pass, 0 nonpass, all first attempts, fallback 0 of 784, 6.04 of 27.6 pair-hours.** Watcher restarted 22:29:56Z (`pbc-20261217-45-watch-2`); the batch's own log shows no gap above 23 s and no error during the network break. Handled tips: compute cab5770a0, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**17 Dec 23:27 — pilot watcher ended on a short network break (22:11Z, no route to deepthought2); relay alive, pair 36 verified 22:24Z, so about 72 of 112 done, no stop seen.** Compute -45 addendum 4: restart the watcher only. Handled tips: compute 95871be5f, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**17 Dec 20:39 — pilot 37 of 112, 18 pairs pass, 3.07 pair-hours (20:31), no retry, no stop. Confirmation readiness merged** (main ee0ebd670): Local 256ee5e95, matched suite 94 failed, 6,554 passed, 29 errors, 123 ids = base, 0 new; then Compute 8abfe379f (pin builder, new files only, pilot pins byte-identical, planned audit fits allowed), 10 tests on the merge. D8 ok. Pilot pin unchanged. Cards local -56 and compute -57 closed. Open for the confirmation: N from the pilot, Science stage, deployment of Local's patch. Handled tips: compute 95871be5f, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**17 Dec 20:17 — pilot 33 of 112, 16 pairs pass, 2.74 pair-hours (20:11).** Compute -57 (6e22bd9a0) accepted: pin builder 17cda56a4 gives both pilot pin files byte for byte; small change asked (planned fits as limit). **Second card pair on ada_server: no** (no `/ceph`, no environments, no llama-server; about 32 to 52 GB and new pinned paths; all eight cards carry jobs of others). Confirmation planned on the two L40S. Handled tips: compute 6e22bd9a0, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**17 Dec 20:03 — pilot 31 of 112 COMPLETE, 15 pairs pass and copied, 2.57 of 27.6 pair-hours, no retry, no stop.** Local -56 accepted on reading: whole confirmation path walked at N = 112 with three arms, pilot-only lines fixed on 256ee5e95 and in a patch for the deployed files (not deployed), six pilot rules planted; needs 0.19 N pair-hours (21 h at 112, 48 h at 252, 81 h at 427). Matched suite on the merge candidate runs. Compute -57 issued (pin builder, second card pair on paper), behind -45. Handled tips: compute 4b927086b, local 9bccd606c, writer ee14327b9, infra daae4aca4.

**17 Dec 18:34 — pilot continuation running since 18:00:10:** 11 of 112 campaigns COMPLETE, 1.11 of 27.6 pair-hours, copies follow. **Confirmation code merged** (main 58ca78a38, Local e1d0f8f91: pair check behind the last trial, audit advice): matched suite 94 failed, 6,549 passed, 29 errors, 123 failing ids = base, 0 new; D8 ok; pilot pin 614999267 unchanged, its root has its own checkout. Cards local -50 and -53 closed. The audit card (-55) is drafted outside the queue. Handled tips: compute 4b927086b, local df49a9efa, writer ee14327b9, infra daae4aca4.

**17 Dec 17:59 — §4A variance pilot RUNNING.** Second start 17:35:49 passed; first pair (digits_mlp, start 11000001) COMPLETE in F (267 s) and X (229 s), pair check pass, copy verified on both hosts, 0.53 of 27.6 pair-hours used including the first start. **First pair accepted; continuation (110 campaigns) released to Compute** (-45 addendum 3). No outcome value read. Next: end of the batch, forecast digests published, then the one audit (card to follow). Handled tips: compute 4b927086b, local df49a9efa, writer ee14327b9, infra daae4aca4.

**17 Dec 17:29 — §4A pilot, first start:** services up 17:21:40 with the real models, health and digest ok. First pair refused at 17:23:47 before any campaign (code 78): the lease check compared the pre-start memory floor with free memory after our own services had loaded. Rehearsals replaced `nvidia-smi`, so it was not seen. Fix checked against the live services and by 4 Linux tests; **amendment 1: Science ACCEPT, PLAN row R1-B-4A-VARIANCE-PILOT-A1 on main e9789a39d**. Compute -45 addendum 2: stop, deploy three files, second and last start. No campaign has run. Handled tips: compute d09fe7b94, local df49a9efa, writer ee14327b9, infra daae4aca4.

**17 Dec 17:09 — §4A variance pilot: Science ACCEPT (v10, request 2aca3c88…), PLAN row R1-B-4A-VARIANCE-PILOT on main 451787bb1. Compute -45 released: checks, services, first pair, outcome-blind technical check; then it waits for my acceptance.** Not started yet at this entry. Local -53 addendum 2 received (branch e1d0f8f91, state file kept, 198 tests pass): accepted, merge after the pilot has started. Handled tips: compute d09fe7b94, local df49a9efa, writer ee14327b9, infra daae4aca4.

**17 Dec 17:05 — isolated full suite at 614999267 PASS by matched comparison:** 94 failed, 6,539 passed, 29 errors; 123 failing ids = base, 0 new, 0 gone. §4A v10 submitted to Science (`reports/20261217-4a-pilot-stage-v10/`). On ACCEPT: PLAN row, then compute -45 in the same round. Nothing started. Handled tips: compute d09fe7b94, local 97b2b7e11, writer ee14327b9, infra daae4aca4.

**17 Dec 16:52 — Compute -54 accepted:** 92/92 evidence digests; normal path with the real worker 21/21, failure then kill then second audit refused 20/20, host restart refused by all five start scripts 15/15, unit tests 10/10; both production roots refreshed and clean, compared by me over ssh. Seeds of the new runs: 1,716 entries, 0 in frozen blocks. v10 packet built (`reports/20261217-4a-pilot-stage-v10/`, not submitted); it waits only for the isolated full suite. **Local -53 addendum 1 received** (advice for the confirmation branch, 8ac70a0e1, 197 tests pass): read and merge after the pilot has started. Nothing started. Handled tips: compute d09fe7b94, local 97b2b7e11, writer ee14327b9, infra daae4aca4.

**17 Dec 16:32 — §4A v9: Science REVISE, four points, design kept** (`reports/20261217-4a-pilot-stage-v9/SCIENCE_RULING.md`): a repeat of the audit could erase a training failure; reservation not safe against a host crash; publication list would take a wrong file as summary; matched full suite wanted without new ids. Root cause of the first two: the repeat itself, returned several times. **It is taken out:** one audit per root, no start after a host restart, summary only with its receipt (`reports/20261217-54-a4-one-audit/`, 10 tests pass). Isolated full suite at 614999267 running. Compute -54: check on real scripts and refresh. Nothing started. Handled tips: compute f151459b6, local 51689d645, writer ee14327b9, infra daae4aca4.

**17 Dec 16:27 — §4A v9 submitted to Science.** Case 20261217-b-4a-variance-pilot-v9, packet `reports/20261217-4a-pilot-stage-v9/`, pin 614999267 on main. Compute f151459b6 accepted: a real audit fit cut by systemd leaves its file only in the sealed folder, its charge on disk, the repeat gets the remainder; real worker 18 of 18; both roots refreshed and checked. Seeds repeated over 62 folders: no frozen seed. On ACCEPT: PLAN row, then card compute -45 in the same round. Nothing started. Handled tips: compute f151459b6, local 51689d645, writer ee14327b9, infra daae4aca4.

**17 Dec 16:15 — 614999267 merged into main** (b29bb3b0b), pin for §4A v9. Full suite: 123 base ids; two more were a left-over temporary folder of the suite before, shown by a rerun (21 of 21 with an empty one). Waiting only for compute -52 C, real-worker case and refresh; then v9 to Science. Nothing started. Handled tips: compute 9f5e584d0, local 51689d645, writer ee14327b9, infra daae4aca4.

**17 Dec 16:00 — attack on the candidate 614999267: no blocker** (local 51689d645; `reports/20261217-53-a4-audit-stop/README.md`): five findings, one disproved with the real worker, four advice without a way to a wrong charge, a repeat or an N. Linux regression 188 passed, 1 skipped. Open before v9: full suite (running), compute -52 C with refresh. Nothing started. Handled tips: compute 9f5e584d0, local 51689d645, writer ee14327b9, infra daae4aca4.

**17 Dec 15:39 — §4A: fix for v8 points 1, 2, 4 is the candidate** 614999267 (branch coord-20261217-53-a4-audit-stop): every fault but a training failure reported by the worker stops the audit; every exit charges its fit; unconfirmed end charges all that is left; result files in the sealed folder. 24 fault tests pass on Mac and Linux. Full suite, Linux regression, compute -52 C with refresh and the attack local -53 run in parallel. Compute -52 A, B accepted (9f5e584d0): no repeat while an earlier audit lives, 5 of 5; no frozen seed in any run of today. Nothing started. Handled tips: compute 9f5e584d0, local d7590effa, writer ee14327b9, infra daae4aca4.

**17 Dec 15:14 — §4A v8: Science REVISE, four points, design kept** (`reports/20261217-4a-pilot-stage-v8/SCIENCE_RULING.md`). (1) after an accounting or identity fault the audit went on to the next configuration; the v8 record said wrongly that it stops; (2) a monitor exception could drop the charge of its fit; (3) seed check to be extended to today's rehearsals; (4) result files of a killed fit must stay below the sealed folder, receipts never public. Joint cause of 1 and 2: the main loop's default was "record and go on". One change: default stop. Coordinator: runner code. Compute -52: scope check, seeds, cutoff case, refresh. Local -53: independent attack. Nothing started. Handled tips: compute c5e0241d9, local d7590effa, writer ee14327b9, infra daae4aca4.

**17 Dec 15:08 — §4A v8 submitted to Science.** Full suite at e65f9afee: 123 failing ids = base, none new; merged into main (1bafc9ed4), pin stays e65f9afee. Both roots refreshed (compute c5e0241d9: prep 42/42 and 43/43, wrappers ok, 25 files), checked on deepthought2 by the Coordinator. Case 20261217-b-4a-variance-pilot-v8, packet `reports/20261217-4a-pilot-stage-v8/`. On ACCEPT: PLAN row, then card compute -45 in the same round. Not started: any service, campaign or audit fit. Local part B (a1c17b080, c26af63a3) received, merge after the pilot start. Handled tips: compute c5e0241d9, local a1c17b080, writer ee14327b9, infra daae4aca4.

**17 Dec 14:59 — audit cutoff by the kernel accepted** (compute d342e3563): runner stopped, guard killed, a detached busy child: all gone 0.07 s after the cutoff, 7.75 of 8.0 CPU-s by its own clock; a repeat gets the remainder; exit cases 3 of 3 and 6 of 6; real worker 19 of 19 with the final scripts. With this both repeated failure kinds (pair-hours, audit CPU) rest on a kernel bound. Refresh of both roots to e65f9afee running now, in parallel to the suite. Then merge, v8. Handled tips: compute d342e3563, local f1e7e9457, writer ee14327b9, infra daae4aca4.

**17 Dec 14:58 — attack A2 on the candidate: no reachable finding** (local f1e7e9457): 55 runs without a survivor, 250 fits on a busy host without a false stop; one case needs a foreign child of the audit process, which the production path (`a4_job.py`, `launch_wrapper.py`, read) does not have; advice for the confirmation. Candidate e65f9afee stays. Waiting for: full suite, compute -48 addenda 7 A and 9. Handled tips: compute bda7e35cc, local f1e7e9457, writer ee14327b9, infra daae4aca4.

**17 Dec 14:47 — R1-BC-EXPERIMENT-TIME is on main (5fc5b56d5)**, merge of codex/bc-priority-20261217 @ e83c2928f: 12 Markdown files, additions only, one §10 row, links and D8 checked. Science reads the policy from origin/main for every case, so v8 is judged by it. Running roles go on with their cards; no restart. The code pin does not follow documents: candidate stays e65f9afee. **Corrected by me:** addendum 7 part B had ordered a start of the real models on the authority of these rules, which they exclude; withdrawn after one minute (addendum 8); no model had been started. Rehearsal on e65f9afee: 165 of 169, the four failures are two test windows (addendum 9, one joint correction). Handled tips: compute bda7e35cc, local ad4f8e634, writer ee14327b9, infra daae4aca4.

**17 Dec 14:44 — author decision applied to §4A (all roles).** (1) Science names all reachable blockers of a version together, each with trigger, consequence and smallest remedy; ordinary advice runs in parallel. (2) Real manager, controller, worker, audit and deployment are checked early on isolated engineering input; existing proofs are reused; no protected data. (3) Between versions only affected and downstream checks; unchanged parts by digest; one matched full suite on the final candidate. (4) One owner per change, explicit hand-over. (5) Two returns of the same kind: one joint root-cause check, then one verification; no automatic pass. Safety, budgets, validity, data limits, STOPs and ACCEPT + PLAN are unchanged. The canonical text comes separately and is merged by the Coordinator only.

Applied now: **audit CPU and pair-hours** were returned repeatedly for one cause, bounds by polling `/proc`; both now get a kernel cutoff (Compute owns the scripts, addendum 7; the Coordinator owns `a4_audit_runner.py`). **Readiness:** one engineering pair with the real models in staging, Compute. **Suite:** one, running, on e65f9afee. **Local:** read-only attack; its confirmation work waits. **Writer:** no §4A action until the pilot result; nothing to repeat. **Science:** v8 asks for all reachable blockers at once. Handled tips: compute bda7e35cc, local ad4f8e634, writer ee14327b9.

**17 Dec 14:31 — both roots at fd9471318; one more gap closed.** compute bda7e35cc accepted: scripted rehearsal 164 of 169 in one run, its five failures (too short test windows under load) repeated and passed 17 of 17; real worker 19 of 19; roots A and B refreshed and checked, no start. local ad4f8e634 (attack): a child of a fit that calls setsid was neither counted nor ended: real, corrected in e65f9afee (candidate merge; Linux tests pass, full suite running); second finding is a lying worker, no defect; 1,000 fits on a busy host without a false stop. Next: rehearsal and real-worker case on e65f9afee, merge after the suite, last refresh, v8. Handled tips: compute bda7e35cc, local ad4f8e634, writer ee14327b9.

**17 Dec 13:40 — main: fd9471318** (§4A v7 points 2 and 3; full suite, 123 failing ids equal to the base, none new) **and b4e7e76d6** (confirmation exports of local -43 and -47, new files only). The pilot pins fd9471318. Compute: staging rehearsal, real-worker case, then refresh of both roots. Local: -50 (attack on this code, pair check for the confirmation). Handled tips: compute 9b749a71c, local 503b5700a, writer ee14327b9.

**17 Dec 13:20 — receipt gate accepted** (compute 9b749a71c: 7 of 7, 5 of 5, 6 of 6; the former gate accepts the result of another seed, the new one refuses). Candidate merge commit fd9471318 pushed as a branch; staging rehearsal runs on it while the full suite runs; main and the real roots follow after the suite. local 503b5700a: full suite of -47 without a new failing id (183 known ids), merge after the §4A commit. Handled tips: compute 9b749a71c, local 503b5700a, writer ee14327b9.

**17 Dec 13:08 — point 1 accepted** (compute 07d641f70): with watchdog and backstop killed and the metadata unreadable, the scope ends a detached, signal-ignoring worker at the cutoff (0.10 and 0.15 s late, 1.7 s before the end of the short test allocation); ssh session closed: the scope goes on. Compute continues with the receipt gate. Handled tips: compute 07d641f70, local ccb7937bc, writer ee14327b9.

**17 Dec 13:07 — Science on v7: REVISE, three checks, design kept** (`reports/20261217-4a-pilot-stage-v7/SCIENCE_RULING.md`). Point 1 (cutoff of the allocation that does not depend on our watchdog): systemd user scope with a fixed end, probed on deepthought2, with Compute (-48). Points 2 and 3, runner side: branch coord-20261217-49-a4-v7-points @ e0e2be936; on Linux three hidden children used 2.98 of 1.0 CPU-s with the old code, at most 0.77 with the new; results of another seed are refused (`reports/20261217-49-a4-v7-points/`). Full suite running on 2452f3e9e (later commit changes one new test file only); then merge, one refresh of both roots, v8. No start on the real roots. Handled tips: compute 752819a29, local ccb7937bc, writer ee14327b9.

**17 Dec 12:47 — §4A v7 with Science** (case 20261217-b-4a-variance-pilot-v7, request bbcebb603b7c39e00e022231040668d78864fa0134c293c4c82bbbf42de71bf6, packet at 810c277a1, 133,671 characters). compute 752819a29 accepted: scripted rehearsal 161 of 161, all 112 campaigns 41 of 41, early ends 17 of 17, real worker 20 of 20, on 37c2a3100. local ccb7937bc (-47) read: three corrections right, merge after its full suite. Launch card prepared. Handled tips: compute 752819a29, local ccb7937bc, writer ee14327b9.

**17 Dec 12:30 — both roots at 37c2a3100; local's attack done.** compute 834faaa5f accepted (pins 868529513153…, first pair f0a48f4bfd1a…, seven fields changed). local 39a30582f: two findings, none changes the pilot (arms not COMPLETE cannot pass the audit gate; after an exception in the monitor the guard still ends the fit, 1.74 of 2.0 CPU-s, measured). Both go into v7 and into the confirmation code later. Rehearsal a1 of compute failed from a planted deadline of seconds on a slow disk, a2 passed; the 112-campaign run is in progress. Handled tips: compute 834faaa5f, local 39a30582f, writer ee14327b9.

**17 Dec 11:57 — code for v7 merged: main 37c2a3100** (ae007a759, points 2 and 5). Full suites in the same environment: change 95 failed and 29 errors, base 94 and 29. The one extra, `test_t1_tasl_crosscheck::test_default_part_on_both_hosts_seal_and_compare`, met the lock file `~/r1_locks/gpu0.lock` held by another suite at the same time; alone it passes three times on each side. Linux: 16 of 16 new tests, 134 passed and 1 skipped in the three existing files. Local had delivered a second implementation (8ce1b3549) meanwhile: not merged, because it refuses every pair with an incomplete arm and so blocks a Science CONTINUE; its plants agree with ours for completed arms, its CPU plants pass on our code. local -43 read: three corrections, card -47. compute bb8789f7a (refresh scripts and rehearsal prepared, 161 of 161 on synthetic copies) read and accepted. Handled tips: compute bb8789f7a, local 1b03c67a2, writer ee14327b9.

**17 Dec 11:35 — v6 ruling worked off in code.** compute bf46bdc13 (-42 addendum 3, points 3 and 4) accepted after reading both diffs. Points 2 and 5 written by the Coordinator because local was bound by a suite: branch coord-20261217-46-a4-v6-points, ae007a759; 142 tests pass on the Mac; on Linux the old fit function used 7.3 CPU-s at a limit of 1.0, the new one stayed inside. Running: full suites of the change and of its base (Mac, full_s46new.log, full_s46base.log), complete Linux tests (deepthought, /work/dwong/pbc-20261217-46b-coord). Next: local's attack, merge, refresh, rehearsal, v7. Handled tips: compute bf46bdc13, local e9e6f0ea0, writer ee14327b9.

**17 Dec 10:55 — §4A v6: Science REVISE, five points, design kept** (reports/20261217-4a-pilot-stage-v6/SCIENCE_RULING.md). Point 1, seed freshness: cleared by the Coordinator, no frozen seed in any run record (SEED_FRESHNESS.md). Points 2 and 5 → local -46; points 3 and 4 → compute -42 addendum 3, in parallel; then one merge, one refresh, one rehearsal, v7. The summary already reconciles all 112 arms against the roster; the missing part is the gate before the audit. Handled tips: compute 096cb7684, local e9e6f0ea0, writer ee14327b9, Science v6.

**17 Dec 10:48 — compute 096cb7684 (-42 items 3, 4) accepted; §4A v6 submitted to Science** (record reports/20261217-4a-pilot-stage-v6/). Full rehearsal on deepthought2 125 of 125; rejected and unparseable first proposals, controller stop 13 of 13; real worker pair, audit, summary, copy 10 of 10; former job file caught by the metric check. The Coordinator found that the reported "transient" service start failure left an open watchdog record; recovery by stop_services.sh shown on a copy, rule in the record. Handled tips: compute 096cb7684, local e9e6f0ea0, writer ee14327b9.

**17 Dec 10:35 — compute 10b7c9bf5 (-42 items 1, 2) accepted:** v6 root and copy root at 137dadabd, seven changed pin fields (commit, storage stamps), pins 63833d19… (all) and ce92e751… (first pair), prep 42 of 42 and 43 of 43, digests read again on deepthought2. Rehearsal running; scope of the metric check clarified (sealed job folders exempt). The v6 request waits only for it. **writer ee14327b9 (-44) accepted**, text on main 9b76db62d. Handled tips: compute 10b7c9bf5, local e9e6f0ea0, writer ee14327b9.

**17 Dec 10:05 — Paper C exact controls: result verdict ACCEPT, support limited** (reports/20261217-paperc-exact-controls-stage-v2/SCIENCE_RESULT_VERDICT.md; PLAN row R1-PAPERC-EXACT-CONTROLS-RESULT, main 2b065ae67). The Coordinator's explanation of the first-gap share was wrong (initial decision, not first nonzero gap); report corrected, no number changed. Paper C has no further run planned. Writer -44 issued. Handled tips: compute 94a594713, local e9e6f0ea0, writer d0eb1ffa8, Science 20261217-c-exact-controls-result-v1.

**17 Dec 10:03 — Paper C exact controls: Science ACCEPT (stage v2), PLAN row R1-PAPERC-EXACT-CONTROLS (b5b41edcc), the one scoring run is spent.** Exit 0, 2.28 CPU-s, 10:01 CET; result sha256 65bdd995…, digest on main (ef5ad6b19) before the reading; complete result and report on main 3ca9c1ae0. Qualification checks pass; the frozen conflict, rolling-gain, first-gap and reversal predictions hold; Q2 holds for both tasks; Q1 timing holds for ToySGD and is withheld for OneMax (equal gain to the first possible call). Result verdict requested (530b2c1a…). No wording in Paper C before it. The watcher notice of 10:01 concerned work already handled. Handled tips unchanged: compute 94a594713, local e9e6f0ea0, writer d0eb1ffa8.

**17 Dec 10:00 — §4A v6 not submitted yet: two findings of the Coordinator and three of local -40 go into it first.** compute 94a594713 (-39 addendum 4) accepted: 37 pin fields changed, none scientific, 125 of 125, 42 of 42. Then: (a) the real worker writes every metric to stderr, so outcomes would have stood on Compute's terminal; corrected in `a4_job.py` (sha256 a205eccd…), no pin touched. (b) The audit was planned on deepthought. Timing only, no score read or kept: the finally kept configurations of 72 D.3b campaigns (digits, tabular) need up to 6.2 CPU-s there (7.2 over other seeds), the limit is 8 and one hit stops the whole audit; deepthought2 needs at most 1.9 for the same constants. The audit moves to deepthought2. (c) **local 12fd84cf3 (-40) accepted, merged, main 137dadabd**: a rejected or unparseable first proposal ended the batch, a controller stop became a STOP, deterministic managers were charged; 236 tests on the merge, its full suite 0 new ids, D8 ok, release files untouched. All to the root by compute -42. My timing runs printed validation scores of hand-typed configurations at seeds 901 to 903; no campaign value. **local e9e6f0ea0 (-41) accepted, merged, main bf44ae920**; prediction file rebuilt equal; Paper C stage v2 submitted (c501bd60…), one wrong time in its record: ERRATUM.md there. **writer d0eb1ffa8 (-19) accepted, manuscript main bd72ca29c**: six readings of the confirmation on record before any value, build rc 0. local -43 issued. Handled tips: compute 94a594713, local e9e6f0ea0, writer d0eb1ffa8.

**17 Dec 09:36 — writer 92714a142 (-18 addendum 1) accepted and merged** (manuscript main cb74bee55, build rc 0): T1 scales, suite and data citations, licence inventory. Licence gaps disclosed in appendix A.2; nothing is redistributed. -19 issued. Compute builds the v6 root, Local checks the code. Handled tips: compute 7cea308ef, local b6f84b435, writer 92714a142.

**17 Dec 09:07 — §4A v6 code on research main 0792d6e69.** Full suite in the Coordinator environment: 6,444 passed, 94 failed, 29 errors; 41 ids are not in the known list, all 41 fail the same on main before the merge, so zero new (log sha256 ad3b924b…). 201 §4A and Paper C tests pass on the merge; D8 ok; release files untouched. **compute 7cea308ef (-39 addendum 3) accepted**: before, the first proposal ended in ImportError; after, F and X complete with the real manager, 41 posts = charged = recorded. Compute builds the v6 root now. Handled tips: compute 7cea308ef, local b6f84b435, writer 8ac60048e.

**17 Dec 08:47 — Science: REVISE on 20261217-c-exact-controls-stage-v1** (design, grid, predictions and Q2 criterion kept; four execution points). Point 1 settled in RECONCILIATION.md, points 2 to 4 are local -41, after -40.

**17 Dec 08:45 — local b6f84b435 (-37) accepted; Paper C exact controls code and prediction file on research main (119257ded), T1 scales record on main a18bc8ec7.** Paper C stage 20261217-c-exact-controls-stage-v1 submitted to Science (scoring about one CPU minute; Science was idle). **writer 8ac60048e (-18, items 2 and 3)** accepted and merged (manuscript main 18b335845); item 1 and the suite citations open. Local -40 issued: independent check of the §4A v6 code at b11ecf6a4 (branch coord-20261217-a4-v6). Handled tips: compute 66824c1aa, local b6f84b435, writer 8ac60048e.

**17 Dec 08:27 — local dc4246498 (-38) read in full, merged in a test tree with one Coordinator fix (b11ecf6a4); full suite running, not on main yet.** Fix: sends made before a refused resend stood in no event; an injected client was not metered. **Production blocker found in the v5 and v6 roots: the controller interpreter has no langgraph / langchain-openai, so the first proposal would have ended in ImportError**; every rehearsal had replaced the manager. Reproduced on deepthought2, cured there in a Coordinator test folder (`/var/tmp/pbc-coord-v6test`) with the 23 packages of the released worker venv; ordered as compute -39 addendum 3, with a rehearsal through the real manager. compute 66824c1aa (-39 addendum 2) accepted. **writer 7c11486e9 (-17)** accepted and merged (manuscript main 6c0c999f4, build rc 0); -18 issued. T1 paired scales computed from released copies (eight tasks), publication with the next main push. v6 stage record drafted. Handled tips: compute 66824c1aa, local dc4246498, writer 7c11486e9.

**17 Dec 07:51 — compute f8a395030 (-39 addendum 1) accepted**: pair list without shared records, relay finalises on request only, host checks in both root scripts. One small gap (pair check written after the copy) ordered as addendum 2. The new root waits for local -38, which is in its test runs. Handled tips: compute f8a395030, local e98ab0ac1, writer 1ddb30185.

**17 Dec 07:32 — compute 850a14c90 (-39, points 2, 4, 7 of the v5 ruling) accepted** after reading all diffs; three corrections ordered before the new root (a pair list holds shared records that change later and would block the continuation; relay and host check from -30 still open; repeat bound). compute 7a1aac937 (-30, v5 copy root) accepted, root stays unused. **writer 1ddb30185 (-16)** accepted and merged (manuscript main 9287507, build rc 0, 8 open marks left). **Registered offline-online rank agreement** computed from released files and published on research main 95ed3a55e: mean tau-b 0.31 over seven tasks, descriptive. Local -38 in work. Handled tips: compute 850a14c90, local e98ab0ac1, writer 1ddb30185.

**17 Dec 07:02 — §4A stage v5: Science REVISE** (reports/20261217-4a-pilot-stage-v5/SCIENCE_RULING.md). Design, sample and budget kept; seven execution points, all confirmed in the code by the Coordinator. Points 1, 3, 5, 6 → local -38; 2, 4, 7 plus two own findings in the copy list → compute -39. Nothing launched, no outcome exists. v6 goes to Science when both are merged and the new root stands. The v5 root stays unused.

**17 Dec 06:58 — §4A stage v5 SUBMITTED to Science (20261217-b-4a-variance-pilot-v5, request fec98b29…).** compute -30 (23e76001c) accepted: run root `/var/tmp/pbc-20261217-30-a4` on deepthought2 at 3c7628f38, rehearsal 118 of 118, prep 39 of 39, wrapper check passed, deployed files fetched and compared by the Coordinator. Open outside that root: copy root and link on deepthought, relay finalises only on request (compute). **local -36 (e98ab0ac1)** accepted as program; prediction file must be completed first (-37); primary exposure map on 2,141 labelled rows frozen, map sha256 0d6f3fd6…. **writer -15 (9afe14c46)** accepted and merged, build rc 0. Handled tips: compute 23e76001c, local e98ab0ac1, writer 9afe14c46.

**17 Dec 06:26 — three deliveries accepted.** **local -33 (0b904aa7b):** three-arm pair check, pins and audit limit; confirmation analysis corrected (standard error, bounds as equal-task means, span counted once, no overall result in raw units); pilot output byte-identical; with -29 on research main 9d2602c1c (160 §4A tests on the merge, full suite 0 new IDs outside the 9 known TASL tests that its sandbox blocks, D8 ok). Pilot pins stay at 3c7628f38. **compute -35 (8bdbdefd3):** keys-only rows, 5,055, no test row; only 2,141 carry a label, so the primary exposure map is rebuilt on those (first step of local -36). **writer -14 (3f7ecc16a):** manuscript main afbe72a, build rc 0. Running: compute -30 local-root pass. Handled tips: compute 8bdbdefd3, local 0b904aa7b, writer 3f7ecc16a.

**17 Dec 05:54 — compute 460bf227f accepted except for the run root:** backstop gaps closed (scripts read line by line by the Coordinator), 42 tests, rehearsal 100 of 100, prep 39 of 39, two Gemma ledgers, all at 3c7628f38. The order for the local run root arrived after the deployment; the old `/work` root was restored, 16 of 16 digests. Remaining for -30: the local-root pass. -35 (keys-only rows) may run beside it. All 27 Kev fold fits are on deepthought, digests verified; Ada staging only after the first pair. Handled tip: compute 460bf227f.

**17 Dec 05:45 — main f9cc5265d:** two register lines only (deepthought2 `/work` fault, Local runtime). Code pins of §4A stay at 3c7628f38.

**17 Dec 05:44 — research main is 3c7628f38:** §4A v5 code and local -27. Full suite 127 failed, 5,503 passed, 169 skipped, 56 errors, 0 new failing IDs (log 07777515…), D8 ok, the 11 pinned release files untouched. This is the code commit for pins, rehearsal and deployment of compute -30. This is code only, no launch approval. Still open for stage v5: the final deployment and its receipts.

**17 Dec 05:41 — writer -13 (0f54dfb85) accepted and merged, manuscript main 3f8efbd;** replay numbers checked against the released JSON, build rc 0. Its question map shows: question 3 has no released evidence yet (DACBench C), question 2 waits for §4A. Objections 1 to 4 become writer -14; objection 5 needs no new run, LADDER is in the confirmation design.

**17 Dec 05:33 — `/work` on deepthought2 cannot open files; the §4A run root moves to that host's local disk.** `open` hangs for 20 s and more, `stat` works, the server answers, deepthought opens the same files in 5 ms; the kernel logs a failing NFS state recovery since 16 Dec. Administrator matter, reported to the author. compute -30 now deploys to `/var/tmp/pbc-20261217-30-a4`, copies each finished pair to `/work` through deepthought with digests, and audits from the verified copy. No scientific pin, seed, limit or host changes.

**17 Dec 05:21 — local -32 (f3f124770) accepted: two real defects in the v5 code, both reproduced by the Coordinator through the released loop.** (1) Trials whose edit is rejected before the worker, and inactive-key skips, have no E1 row; the pair check stopped such clean pairs. (2) The request guard wrapped a method the harness never calls. Checking them showed a third: run and request counts did not reconcile with skipped, rejected or verified trials or after a lost proposer, so the approved single retry would always have been refused. Fixed in 0da7aee31 and a8ee48dd5, tests through the real loop (118 of 118). Its third point (a descendant that opens its own session) is not adopted: neither the pinned harness nor the workers start such a process, and on the campaign host the backstop finds processes by token. **Merge candidate 3c7628f38** (with local -27), full suite running; it replaces 5efb54ba6 for pins. The suite of the earlier candidate had one new failure, a too short wait of 0.1 s after a killed audit fit (charge complete); fixed. **compute 454ea6363:** rehearsal 97 of 97, two Gemma ledgers pass, deployed at 5efb54ba6; superseded by one final pass at 3c7628f38. `/work` on deepthought2 stalls again at times. **local -29 (8ebae65d8):** seed overlap 0; §4F P1 needs 203 to 364 pairs at 0.20, so no launch proposal; the exposure map needs keys-only training rows. **writer -12 (46f5fc4fb)** accepted and merged, manuscript main 0672b35, build rc 0. Handled tips: local f3f124770, compute 454ea6363, writer 46f5fc4fb.

**17 Dec 04:54 — full suite of 5efb54ba6: 0 new failing IDs** (127 failed, 5,495 passed, 56 errors; the same 9 base IDs pass; log sha256 39646613). **local -27 accepted** (5e0792fa8; its suite 0 new IDs, log 40e1a98c). Both merged locally (051de1b4f, not pushed): 119 affected tests pass, D8 ok, full suite of the merged tree running; push only if clean and local -32 finds no defect. While reading -27 the Coordinator found older defects in descriptive fields of the confirmation analysis (squared standard error per task, overall missing-data bounds, raw units averaged); primary estimate, interval and p-value not affected, no outcome exists yet: local -33, with the two-arm gaps. **compute -30 (0075946e3): B accepted; A accepted in design, three gaps** for a hanging share (interpreter on NFS, kill before scan, old token); addendum in the card. Handled tips: local fc1fe0568, compute 0075946e3.

**17 Dec 04:34 — code for v5: 5efb54ba6** (branch coord-20261217-31-a4-v5-code, not on main). Points 1, 3, 5 of the ruling. The two §4A test files pass 112 of 112 on the Mac and on deepthought with the production controller interpreter; full suite running. Finding: with the clipping removed, a test showed 40 CPU-s used under a 10 s allowance on macOS (time unit not converted on Apple silicon); fixed, Linux was not affected. Next: compute -30 (backstop, sealed summary), local -32 (independent check), then stage v5.

**17 Dec 04:20 — §4A v4: REVISE, five execution points.** Design, branch, sizing and budget numbers accepted. Points 1, 3, 5 (pair check, search handshake, audit CPU): Coordinator changes the code now. Points 2, 4 (sealed summary input, host-local backstop): compute -30. All five name a concrete failure path, so they are fixed, not argued. **R1-BC-CONTINUOUS-DISPATCH merged** (exact commit 1777257379, 103 lines added, none removed; research main 64cbf9c98), as the author decided on 17 Dec; v5 is reviewed under it. §4A still pins code by commit, not by the tip of main.

**17 Dec 04:09 — writer -11 accepted and merged (manuscript main 0426662).** L1/M1 tables agree with the Coordinator's recomputation; one sentence reordered so that the gate count refers to the gate; build rc 0, 52 pages, no undefined reference. compute -27: deployment on deepthought logged ALL_DONE at 04:01; second-host check on deepthought2 is slow, report not filed yet.

**17 Dec 03:55 — research main 1f5781963: the §4A pilot code is final.** Full suite 127 failed, 5,478 passed, 56 errors: 0 new failing IDs; 9 of the 192 known ones (T1 TASL host tests) pass in this run, cause not examined, not part of §4A. D8 ok. Log sha256 aff9c052. Stage v4 waits only for the deployment report and receipts of compute -27.

**17 Dec 03:38 — L1/M1 read by Science: ACCEPT, support limited.** The Coordinator recomputed the selector exactly and found that 56 % of its held-out rows repeat a labelled training edit in the same configuration (the registered gate had excluded such repeats). On the 940 other rows Kev forecasts better than history-only (RPS −0.0047 [−0.0062, −0.0032]); one-step utility is negative and its gain over history-only not resolved. §4F P1 is to be prepared, not launched. §4A pilot unchanged; a training-exposure map is frozen before the confirmation. Writer -10 merged (f696855). Cards writer -11, local -29.

**17 Dec 03:32 — compute 62d73b3cf, 6b7d51700 accepted.** Selector third run DONE, first real ranking (27 fits, 2,141 common rows); no reading before Science. Staging rehearsals a3 and a4 PASS with the real harness_runner (30 of 30 fits) and two real Gemma ledgers. Local -28 (ad6e3ecf8): 12 of 12 real scripted pairs pass; its round hit the time limit in the suite. The Coordinator tightened one rule on top (a request with a lost record passed with an empty seed list): **1f5781963, full suite running**, pushed to main unchanged if clean. Writer -10 (manuscript 85880f9) in acceptance.

**17 Dec 03:01 — local -26 accepted, research main 48570821f** (tree equal to the tested one, 192 = 192, 0 new, D8 ok). Selector third run free. Stage v4 waits for -28 and the rehearsal of compute -27.

**17 Dec 02:58 — Author decision on continuous dispatch (received in the Coordinator session, 17 Dec; answer of 02:57 CET). APPROVED: merge exactly `1777257379031e35964b5231bbd1ab0911e4826a` to research main.** Scope: ordinary engineering advice alone is not a ground for Science to send back a later experiment; such advice is handled in parallel. Order: §4A v4 is reviewed under the present standard first; the Coordinator then checks and merges that commit. Unchanged: checks of scientific validity, budgets, data limits, STOPs and experiment versions. §4A does not wait for this merge. This closes the open question of infra -01 to -03; `435c4a838` and `347fbde32` stay unmerged.
Steps at the merge: branch tip still equal to that SHA; `--no-ff`; D8 guard; PLAN additions only; if main has moved at the same place, keep both rows and change nothing else.

**17 Dec 02:56 — infra/20261217-04 (cd854f148) read, defect CONFIRMED.** The pair check stops a clean pair when the first different action changes the final decision of the same trial. Reproduced by the Coordinator (4 of 4 before, 0 after commit 2eb20bb3b). Missed in the acceptance of -24 to -26. Nothing ran with it. Local -28 takes the fix and adds a test with real scripted campaigns. Stage v4 waits for -28; merge of -26 and the selector do not.

**17 Dec 02:51 — infra/20261217-03 (714b1c03f) read; candidate `177725737` NOT merged, disposition: with the author.** The text equals 435c4a838 except for the PLAN row, which now names the Coordinator under R1-AUTONOMY (4) and not the author. The attribution is now correct. Not adopted by the Coordinator for two reasons: (1) it narrows what Science may block on and what counts as a blocker in `SCIENTIFIC_AUTHORITY.md`, which is a decision level and not routing; the Coordinator has a stage in front of Science and should not set that limit; (2) the same rule is an open question to the author. Cost of waiting: none, dispatch already works this way. No further revision needed. Taken up from the proposal: Writer -10 and an independent Local card (-27). Reading the confirmation analysis for that card showed the gaps of ruling v3 point 2 there as well.

**17 Dec 02:41 — local df6eff00b read:** its tip d0d69ae29 is superseded by 5d7bc92e8 (items C and D added; code read, no objection; 192-ID suite running). Merge that tip only. Compute builds pins and rehearses in staging on it meanwhile. Draft of stage v4 in `reports/20261217-4a-pilot-stage-v4/`, open fields marked TBD.

**17 Dec 02:11 — local -25 accepted, research main 6b3fde1d4** (tree equal to the tested one, 192 = 192, D8 ok; this suite covers -23 too). Audit fit in the released environment: 1.58 CPU-s, 0.74 CPU-hours for the plan of 1,680 against 4.3; host deepthought. Selector second run STOP, no ranking: the fit stored targets as float32 as well; checked on all 27 fits by relative differences only, exact agreement with float32 targets. Local -26 carries the last changes before v4.

**17 Dec 01:42 — a check with the real worker found that every §4A audit fit would have been refused** (no expected worker passed; scripted tests had a fake runner). Also missing against the released D.3 audit: one thread per fit and a pinned data cache. Local -26. No campaign was started, nothing is lost. Local -23 accepted, main 7ca6d3a60: 192 = 192 on its own tip; on the merged tree 105 affected tests and D8; the full suite of the merged tree comes with local -25/-26. The selector may run again.

**17 Dec 01:30 — local -24 accepted and merged, research main a54fc5bd1** (tree equal to the tested one, 192 = 192 failing IDs, 0 new, D8 ok). Points 1, 2, 3, 4, 6 of ruling v3 are in code. Acceptance found two gaps in the pair check: a different measurement at the divergence trial would pass as a policy divergence, and duplicate rows are lost; local -25. Compute goes on with the scripts and a check with the real worker.

**17 Dec 00:57 — compute -27 part 1 accepted (64069ae88).** A watchdog bounds the pair-hours: 67 of 67 checks, stalled call, slow start, idle services and a killed watchdog included. One small addition goes into part 2. §4A v4 now waits for local -24 only, then for the final pins.

**17 Dec 00:27 — infra/20261217-02 (8c35349fb) read; candidate is now `435c4a838`, NOT merged; `347fbde32` is retired.** Diff reviewed: documentation, examples corrected, no technical objection. It adds a PLAN row in the name of the author. **Decision needed: the author confirms this merge in the Coordinator session.** A relay in a file is not enough for a row that speaks for the author. No further revision of the branch is needed. §4A goes on in parallel. New: writer -09.

**17 Dec 00:24 — infra/20261217-01 (0f05a2406) read; `347fbde32` reviewed, NOT merged.** Documentation only, 11 files, no change to code, caps or permissions. Held for one reason: it puts a standing rule for all roles (R1-BC-CONTINUOUS-DISPATCH) into canon without a PLAN row, and the Coordinator asked the author about the same rule on 16 Dec 23:48; no answer yet. To correct at a merge: the Parallel work table lists work that is done (selector synthetic check, 2027 anonymous draft). Nothing waits for this; the practice already follows R1-BC-STAGE-SCOPE. Local took -24 at 00:23, Compute runs -27.

**17 Dec 00:20 — §4A pilot v3 REVISE, six points.** The most serious one (history of F and X differs before any different action) is explained: the keep decision of trial 8 differs in the scripted run, and the receipt had not looked at keep decisions. No contamination. An automatic pair check, the binding of the summary to the sealed audit, closed output texts, two stricter process limits (local -24) and a watchdog for the pair-hours (compute -27) follow, then v4.

**17 Dec 00:17 — §4A pilot v3 is with Science.** Compute -24 accepted (scripted run 82 of 82, root digests checked). Kev fold fits 27 of 27; selector refused its first real run at a consistency check (1.1e-8 against 1e-8), no ranking made; local -23. Compute -25: Ada has 3 empty cards, missing files about 1.6 GB without the controller environment; central time for 112 starts and 2 arms 20 h on deepthought2 alone, 3.8 h with Ada. Writer -08 merged: official ICML 2027 kit, 8 pages, AI disclosure statement is now required.

**23:53 — Local -22 accepted:** the §4F selector ranks nine synthetic fold sets as an independent program does; a missing fit, a lost row or an extra row is refused. No code change. The selector is ready for the 27 real fits.

**23:47 — Compute round ended at 23:40** (20-minute limit of the agent round; no experiment affected). Restarted by the Coordinator with 60 minutes. Scripted run 5 of -24 ended ok at 23:39, report still to come. Independent cards local -22 and writer -08 issued. Branch codex/bc-continuous-dispatch-20261216 (53464bea3) read, **not merged**: it adds a PLAN row in the author's name, and the author is asked first.

**23:03 — Ada and TASL-2 reachable** (owner message, checked). Pilot stays on deepthought2; Ada is checked as extra capacity for the confirmation (compute -25). Kev folds stay on TASL-7.

**22:56 — Author closed the A5 forecast file incident:** contained, not used, disclosed; no obstacle to §4A. Left before the §4A start: compute -24, Science on stage v3, PLAN row.

**21:45 — Compute -23 accepted:** final §4A pins at 361e40628, checks 35/35, scripted run 65/65, root digests checked by the Coordinator on deepthought2. Two fail-closed changes in the job script (compute -24), then stage v3 to Science.

**20:44 — Local -21 accepted**, main 361e40628 (192 = 192 known ids, D8 ok). §4A code is complete; stage v3 is drafted and waits for the final pins and the scripted run of compute -23.

**19:45 — Local -20 accepted**, main bd37dcd40 (192 = 192 known ids in the D.3b harness, D8 ok). Acceptance found one gap: hours of earlier jobs on the same root are only partly counted (local -21). Audit ceiling stays 2,240 fits, plan 1,680. §4A v3 follows after -21 and the pins.

**19:13 — Writer -07 accepted**, manuscript main 17f6f11: LeadingOnes check in the appendix, with the price sensitivity. **Compute -23 receipts accepted**; audit must check that the forecast digests are published. §4A v3 waits for local -20 and the new pins.

**18:44 — LeadingOnes B closed: Science verdict supported**, auxiliary consistency check, wording given (writer -07). **§4A pilot v2 REVISE:** six points that can change sizing, expose sealed text or exceed a ceiling; cards local -20 and compute -23. Retained by Science: branch F and X, first pair, roster size rule, fixed CPU set in principle, A5 decision as a gate before any service start.

**18:37 — LeadingOnes B scored and published.** One start 18:30 to 18:34 CET, DONE, 216.4 CPU s; one reading; complete result on main 728bd8075. Both primary contrasts supported; independent recomputation exactly equal. Science verdict on the result open, no paper wording before it. **Local -19 accepted** (matched suite 0 new ids; three-arm test 89 of 89 in the D.3b harness), main 0c631efc5. **Compute -22 accepted** (resume boundary; 37 of 37).

**17:59 — Science ACCEPT, LeadingOnes scoring v8** (request 59c7f20b…, manifest 42db818d…). deepthought2 answers again since 17:58 at the latest; the formal start needs 30 stable minutes, then rehearsal, then the one start. Local -19 delivered (9033bb46b), in acceptance. No merge to main between the cleared row and the start.

**17:50 — Compute -21 accepted except for one blocker:** resume used the pins of all 112 campaigns also for the first pair. Card -22 (small fix, scripted run of the real scripts). §4A v2 goes to Science after that.

**17:48 — Compute -21 delivered** (be619a38a): §4A root, both pin files, scripts, 112 manifest digests, 35 of 35 checks; in acceptance, then Science case 4A v2. **LeadingOnes scoring v7** operator tests 247 of 247 on deepthought; submitted to Science. Kev fits 13 of 27.

**17:27 — Compute -20 accepted** (269fc63a1): lease wrapper 9e00c86d…, seven of seven end cases on deepthought2. Owner has told the deepthought2 admin. Ada and TASL-2 do not answer at this time. Nobody polls deepthought2 by login more often than every 15 minutes.

**17:14 — deepthought2 down for us:** network storage unreachable since 16:31, logins time out; same storage fine from deepthought. §4A preparation and the v7 operator tests go on from deepthought. Formal scoring and §4A stay bound to deepthought2 and wait. Kev fits on tasl7 run (100 % GPU).

**16:51 — Local -18 ACCEPTED, main 974f215c0** (matched suite 187 known, 0 new, 0 gone; D8 ok). Cards compute -21 and local -19 dispatched.

**16:42 — Author: standing scope of an approved stage (R1-BC-STAGE-SCOPE) and the LeadingOnes B result reading and publication (R1-B-LEADINGONES-RESULT), main 53b62e061.** Applies to all roles: one approval names run, scoring, reads, analysis and publication; checks in proportion to risk; §4A before auxiliary synthetic work. The LeadingOnes operator gets no further features.

**16:42 — Local -18 (dd5c19e73) read and probed:** the eight defects are gone on the real path. Merge candidate 974f215c0 in the matched suite; not yet on main. §4A stage record v2 drafted (reports/20261216-4a-pilot-stage-v2), pins open. deepthought2: network storage stalls since 16:31, load above 200; nothing of ours is restarted.

**16:18 — Compute -19 items 3 and 4 checked.** §4A needs about 110 MiB and 26,196 entries on /work; 34 GiB and 71.7 million entries are free. Lease wrapper: one gap (card -20).

**15:47 — Compute -18 accepted: M1 utility.** At price 0.1 no forecast beats skipping all 181 development edits; supervised Kev −0.066 [−0.115, −0.011]. Recomputed independently (reports/20261216-m1-utility-check). Development data used in earlier selection; no model choice. Scoring v6 submitted after 215 of 215 fault tests; nothing scored.

**15:09 — Local -17 NOT accepted.** The runner writes `exposure: 0` and `spending_reconciled: true` as constants, the ledger digest is compared with itself, the budget guard is off in the batch, unknown STOPs and unknown exposure pass. Card local -18. §4A stays unlaunched; nothing was run with this code.

**15:04 — main 4d85723b4: Local -15 and -16 merged (matched suite 187 known, 0 new). Compute -17 accepted. Scoring v5 REVISE (9dc576be), three gaps in accounting and custody check; v6 in work, nothing scored.** `/ceph/dwong` is full by entry count (1,500,018 of 1,500,000), not by bytes: §4A moves to `/work`. Nothing deleted.

**14:35 — LeadingOnes B scoring v3 REVISE (262cf4f3), v4 submitted (096f1ff7). Nothing scored.** v3 left four gaps in the run program; v4 closes them (77 of 77 fault tests on deepthought2). Local -16 accepted in code review: increments only from training and development labels, soft targets recomputed row by row, utility = increment/sigma − 0.1 per run.

**13:36 — two Science rulings, both REVISE, nothing started.** (1) LeadingOnes B scoring v2 (6cfc72bf): authority, publication and order of events are resolved; five gaps in the run program remain (decision receipt, total limits through custody, sampler radius 7 and forecast identity, terminal digest, sanitized output). Coordinator prepares v3. (2) §4A pilot v1 (322d4eca): 4a, 4b and the first pair accepted. The variance summary can lose a whole failed start and still give N, the time limit and the budget are not enforced while a campaign runs, and isolation is not shown. → local -17, compute -17. Compute -16 accepted (21 of 21 reference rows recomputed).

**03:40 — §4A design v1.0 ACCEPTED by Science** (digest 862ba7c2; reports/20261216-4a-design-ruling.md). Design only. Primary = aligned Kev − matched donor, or aligned − history-only if donor support fails (decided by counts alone). Path: support counts + dev-vector
copy → branch and bank frozen → 56-start variance pilot (own stage) → sized confirmation stage. Planning: δ = 0.20; conservative N ≈ 252 at SD 1.1, floor 112. Then the Paper C theory case.

**03:42 — Paper C theory/exact-control design v1 ACCEPTED by Science** (digest 3e4cdc01; reports/20261216-paperc-theory-design-ruling.md). Design only. Tier 1 checks → local -05, last in Local's order. A separate C stage (new id) is needed before any
validation map and only after the exposure audit. The Science queue is now empty; next expected case: LeadingOnes B stage, then the §4A variance pilot.

**04:25 — first deliveries processed.** Inspected tips: coord/local 956e40d79, coord/writer 6569d11bd, coord/compute 616a5c15e (no new report yet).
- local -01 (5469d1f7) and -03 C (c46f957a): ACCEPTED, matched full suite running before the main merge. -03 A (b9672e35): RETURNED, ranking must use one common supported row set (card local -06). B accepted as a planning estimate, no refit authorized.
- writer -02: ACCEPTED; manuscript main d5e18e89 → **3b62afd9**; research pin follows in the same main publication.
- compute: recovery loop cause = the recorder called the queue fetch, which writes outside the Compute sandbox. Fixed in tools/start_workers.py (journal events skip the fetch; `intent` still checks the owner pause; backup in .work-edits/dec16-unblock). Work phase since 03:11Z, 485 intents.
- Host facts: dual-v100 `/data` 469 GB (351 free), torch 2.10.0+cu128 works on the V100. L1 audit job on deepthought ended rc 2 from a shallow clone, no data defect → compute -05. LeadingOnes environment job on deepthought2 still running.

**05:00 — second deliveries processed.** Inspected tips: coord/compute b12ad787e, coord/local 8cf070c60, coord/writer 6569d11bd.
- compute -05 L1 audit: PASS. 72 independent roots (8 × 9; 48 train, 24 dev), 3 folds of 24, 5,055 edits, every action outcome known (skip 2,914, discard 1,653, keep 488). No forbidden input opened. No existing model has out-of-fold forecasts; the old Track P SFT overlap with 45 test roots is a known, disclosed leak.
- compute -01 inventory, -04 cost table, -03 Linux packet, -02 M1 desk page + adapters (18d70f85): ACCEPTED technically. §4A cost: pilot 112 campaigns 7.3 GPU-h (cap 21.7); N=252 × 3 arms 49 GPU-h (cap 146); none of this is an allowance.
- local -02 LeadingOnes candidate: ACCEPTED (326 = 326 failing ids). local -06 selector corrections (54403c74): ACCEPTED.
- LeadingOnes B fit stage submitted to Science (manifest c03aa758…). No fit before the ruling and a PLAN row.
- Open risk: calibrated A5 development vectors are known only on Ada (unreachable through TASL-2). Donor counts may settle the branch without them. A §4A GPU lane without Ada is being checked.

**05:00 — LeadingOnes B fit v1: Science REVISE** (reports/20261216-leadingones-b-fit-stage/SCIENCE_RULING_V1.md). Exposure reconciled (41 tests, no length 16/32), operator now checks and seals every child before DONE, resources reconciled. v2 submitted, manifest 6ee1dc7974b3…. No fit has run. The v1 ruling lists the scoring-supplement contents; Local -08 uses that list.

**05:05 — LeadingOnes B fit v2: Science ACCEPT** (697749cb…). PLAN row R1-B-LEADINGONES-FIT on main 33d1492ff; launch card compute -07. Fit and prediction storage only; scoring needs its own clearance.
Inspected tips: coord/local 1d361f5e2, coord/compute b12ad787e, coord/writer 6569d11bd. local -04 (00cad53e) accepted as components; the live binding to the released A5 controller with verification is still missing (card local -09).

**05:45 — four results.**
- **§4A branch settled by the accepted rule: M omitted, F−X primary, reduced X.** Both donor maps fail, also on live cells alone (4 of 12 after the collapse). F−X compares deployed predictors; it cannot isolate alignment within Kev.
- **§4A no longer depends on Ada.** deepthought2 has the pinned proposer file, rev-7 server and A5 tree; two L40S carry both services (21.6 + 8.7 GiB). TASL-2 is no longer on the critical path.
- **LeadingOnes fit v2: refused at the runtime check after 10 s, nothing computed.** Coordinator's omission: the BLAS list order varies between processes. v3 (order-independent admission, manifest 70a1c238…) is with Science, case 20261216-b-leadingones-fit-v3, digest 1d0dbcf6….
- **Five-unit merge 8ecdf2a40: matched suite clean** (187 = 187 failing ids; 5,295 against 5,237 passed). Publication follows after the PLAN row merge check (a3e98cb7b).
Inspected tips: coord/local d34ba5b7e, coord/compute 8abd22ddf, coord/writer 478583ced.

**05:50 — LeadingOnes fit v3: Science ESCALATE** (1d0dbcf6…). The admission change is judged sound, but the one approved attempt is spent and nobody below the author can add one. LeadingOnes fit and validation stay stopped. Ledger and full pins: reports/20261216-leadingones-b-fit-stage-v3/ATTEMPT_LEDGER.md. After the author's answer: PLAN row, then one short Science check of authority and provenance only. The rest of the queue runs under the owner restart and does not depend on this.

**06:05 — research main a3e98cb7b published**: five-unit merge (L1 audit, LeadingOnes candidate, M1 adapters and model adapters, selectors, manuscript pin 3b62afd9) plus the PLAN row. Full suite on the same code: 187 = 187 failing ids. The 48 files that read PLAN or D8 were rerun on the final commit: complete, 46 failing ids, none new, D8 passes.
LeadingOnes scorer 1212d71f2 technically ACCEPTED (10 tests under the length guard; lengths 10, 20, 50 only). Next merge batch: scorer 1212d71f2, donor counts d5caed2a0, §4A components 00cad53e5, live binding when ready, manuscript pin 1fafb477. It may carry `paperc_checks.py` only after local -05 is accepted.
Inspected tips: coord/local f2ac1814e, coord/compute 8abd22ddf, coord/writer 478583ced.

**06:35 — review round.**
- local -09 returned: the F arm applied the A5 temperature a second time (the released service already calibrates), X had no live predictor, shadows were one-sided. The D.3b runs were not affected by the double scaling: they used the service directly.
- Found while checking: the deployed A5 scales all 12 logits, the frozen calibration was fitted on 11 bins and offline A5 sets bin 0 to zero on material edits. Live execution value therefore carries (1 - bin 0). Size unknown until compute -08 item 1. Goes to Science with the §4A stage.
- Incident: a closed predict-only forecast file was opened by Compute because of a wrong path in the Coordinator's card (reports/20261216-incident-predict-only-open.md). Round stopped, card corrected, file stays closed.
- Manuscript main 677f5e19. Next merge batch: 1212d71f2, d5caed2a0 (carries the accepted f8621f375), 6b6c4df94, §4A binding after -10, manuscript pin.
Inspected tips: coord/local 93ac86486, coord/compute 8abd22ddf, coord/writer 6b9e96f92.

**06:41 — compute -08 ACCEPTED.** A5 on L40S repeats exactly (64 inputs, difference 0). Deployed bin 0: median 0.0002, maximum 0.0034, no execution change on those 64 inputs; smallest distance to the execution price 0.4 %, so a rare change in a released campaign cannot be excluded, and nothing suggests a relevant effect. Both L40S together can carry the §4A lane. Comparison with the Ada vectors stays unavailable.
Cost: the report's 72 GPU-h for the pilot assumes 32k-token prompts on all 80 calls. At D.3b averages the estimate is about 10 pair-hours; card -09 settles it.
Inspected tips: coord/local 93ac86486, coord/compute 050604c40, coord/writer 6b9e96f92.

**07:12 — compute -09 and -06 C ACCEPTED, writer -05 published.**
- §4A pilot cost: 7.9 pair-hours central, 25.1 bounded (both L40S held), audit 4.3 CPU-h. This is the number for the stage record, not an allowance.
- M1 D3-Mini: worse than the task training mean (0.0344 against 0.0213). Its large with/without gap is an artefact of the no-effect bin; on the 11 bins the edit makes the forecast worse. Record: reports/20261216-m1-d3mini-acceptance.md.
- Local -10 is in its matched suite. Manuscript main 3476f259; the research pin follows with the next merge batch.
Inspected tips: coord/local 93ac86486, coord/compute 8bbe73f39, coord/writer bc12f7676.

**07:41 — local -10 reviewed.** Binding, live X, shadows and `materialize` ACCEPTED at 0235d6b34. Runner RETURNED: it bypasses the released D.3b factory (no final snapshot for the audit, no OpenML cache, wrong proposer default, no verify seed base) → local -11.
Reduced-X model fitted by Compute: cbab9912…, 757 rows, history features equal to the prompt text on 730 of 730 untruncated rows (Coordinator check). The model is frozen; no second fit.
Next merge batch after -11: 1212d71f2, d5caed2a0, 0235d6b34 plus the runner fix, manuscript pin 3476f259. One suite.
Inspected tips: coord/local 80eec38cc, coord/compute 8bbe73f39, coord/writer bc12f7676.

**08:10 — compute -10 interim.** Fold bundle attempt 1 refused before any read (stale origin/main in the clone); attempt 2 approved, with a standing rule for environment refusals in tier 1 and 2 steps (card -11). M1 at 08:00: D3-Ultra 70/181, GLiDE 85/181. §4A pilot stage record drafted (reports/20261216-4a-pilot-stage/), waits for local -11.
Inspected tips: coord/local 80eec38cc, coord/compute 5dabef831, coord/writer bc12f7676.

**08:42 — local -11 ACCEPTED at f52f67946.** The §4A runner now uses the released D.3b path. 74 affected tests pass on the released D.3b harness 9bb41680; in the normal suite harness 897d83c8 the new runner module is skipped as a whole, so that harness alone never proves it. Merge batch (a3e98cb7b + 1212d71f2 + d5caed2a0 + f52f67946) is in the full suite at the Coordinator. Local -12 holds the rest of the pilot code.
Inspected tips: coord/local d7bedf267, coord/compute 5dabef831, coord/writer bc12f7676.

**09:14 — research main e41a7e30f0d125fbfb6da0b438b1da73b7b80b3f published.** Four units: LeadingOnes scorer 1212d71f2, donor counts and Paper C checks d5caed2a0, §4A live path and Kev fold code f52f67946, manuscript pin 3476f259. Full suite on the identical tree: 187 known failing ids plus 3 that failed only because the test clone lacked the ref `c1-chain-checkout-20261210`; all 3 pass in the publishing checkout on the final commit. D8 ok, PLAN unchanged, no pinned file touched.
- M1: D3-Ultra and D3-Mini usable, both worse than the task training mean; Lightning and GLiDE invalid runs (reports/20261216-m1-four-models-acceptance.md).
- Fold bundle: three refusals explained (old checkout as sweep 1 root, harness not set); attempt 4 approved.
Inspected tips: coord/local d7bedf267, coord/compute f5dd92c71, coord/writer bc12f7676.

**10:12 — local -12 inspected (coord/local 09c0f507a, task commit c68d8d415).** Proposer-loss rule, seed roster, audit runner and blinded summary accepted; batch driver returned with five faults, the first one caused by the Coordinator's own memory rule (card local -14). Not merged; one publication after the fixes. Draft stage record updated with the new seed blocks, separate retry allowance and a one-time technical pause after the first pair. No launch authority.
- Compute (from its running round, not yet reported): fold bundle built, first Kev fold fit running, GLiDE rescoring on CPU.
Inspected tips: coord/local 09c0f507a, coord/compute f5dd92c71, coord/writer bc12f7676.

**10:51 — LeadingOnes B fit v3 released to Compute.** The author authorized one additional attempt (zero retries, no validation scoring, no data release). Science ACCEPT 5e626fee…; PLAN row R1-B-LEADINGONES-FIT-V3 on research main 77906ce5ec4f445de6b3231ea1e1d2ffa0b1f752 (6 added lines, D8 ok). Card compute -13. Only receipt, SHA256SUMS and terminal record are committed afterwards; screen, training and fits stay sealed.
- compute -12: fold bundle accepted; GLiDE split path gives NaN, CPU path sound. local -13 (Lightning adapter, a534a04e6) technically accepted, 22 tests rerun; goes to main with the next batch.
Inspected tips: coord/local 93265eb82, coord/compute 232ed4234, coord/writer bc12f7676.

**10:51 — R1-BC-CPU-ADMISSION-RETRY merged, research main ccd00587b7ba96c5a8894035b79067deb83b4bfc.** The author delegates one conditional infrastructure retry for FUTURE eligible tier 3 CPU operations of Papers B and C, when the environment check refuses before any scientific access (rule: docs/r1/runbooks/BATCH_EXECUTION.md#cpu-admission-retry). Prepared by Codex, dad7d33e5; documentation only, PLAN additions only, D8 ok, no full suite for a prose change.
- Bounds: one serial CPU lane, at most 15 planned CPU min, failed check at most 60 CPU s, no GPU, model or paid call; one retry per logical operation, bound in the original stage record; not stackable; no extra budget or access.
- Does NOT apply to LeadingOnes B v3 (one attempt, zero retries), existing stages or STOPs, protected reads, validation, scoring, release.
- Coordinator duty: new eligible CPU stage records carry the retry clause, the shared operation key and the point of first scientific access.

**11:11 — local -14 accepted (43bdda293), compute -12 accepted (3a8160d4c).**
- §4A pilot driver: all five faults repaired; 151 affected tests pass on the merged tree with the D.3b harness. Merge batch afc57eb864c4094bb3720108ce88e0e91034c329 (Local -12 to -14) is in the full suite; NOT yet on main. Then: pins packet (compute -15), one Science case, PLAN row, first pair.
- GLiDE on CPU is sound: total RPS 0.0256 (training mean 0.0213); edit contribution not resolved. First Kev fold fit: 0.58 GPU-h, held-out RPS 0.0128; the other 26 run on TASL-7, about 15.7 of 20 GPU-h in total.
Inspected tips: coord/local b7b948ae4, coord/compute 3a8160d4c, coord/writer bc12f7676.

**11:32 — main `218bf1daaad0fb51d788d930e55b1c5b5d7558af`.**
- Merge batch Local -12 to -14 (`afc57eb86`) PUBLISHED: matched full suite 187 = 187 known failing IDs, 0 new; D8 ok. Compute -15 may use that commit.
- LeadingOnes B fit v3 DONE in its one attempt (103 CPU s); receipt (three metadata files) on main. Forecasts sealed and unread. Scoring and publication of `screen.jsonl` wait for the author; draft supplement in `reports/20261216-leadingones-b-fit-stage-v3/SCORING_SUPPLEMENT_DRAFT.md`.
Inspected tips: coord/compute 5d6b973e6, coord/local b7b948ae4, coord/writer bc12f7676.

**12:11 — compute b1b4ec025 inspected.**
- §4A pins packet: all file digests, the 112 identical manifests and the limits check out. RETURNED for the worker environment: the tasks would have run with scikit-learn 1.5.1 instead of the locked 1.8.0 on which noise scales and thresholds rest. Nothing had been launched. The stage goes to Science after compute -16.
- Lightning: no valid readout, line closed. Kev fits: second fit passed (held-out RPS 0.0128), about 16.7 of 20 GPU-h projected.
- LeadingOnes scoring and publication of `screen.jsonl`: waiting for the author; not authorized.
Inspected tips: coord/compute b1b4ec025, coord/local b7b948ae4, coord/writer bc12f7676.

**12:40 — local 35795f2d0 inspected: -15 accepted (code b753323f2, not yet on main).**
- Calibrated M1 table: D3-Ultra and GLiDE use the edit (small, resolved), no model beats the task training mean.
- Gap found: fold rows carry no audited increment, so Kev-Decision could not be ranked. Card local -16 adds it as a sidecar; the running fits are not affected.
Inspected tips: coord/compute b1b4ec025, coord/local 35795f2d0, coord/writer bc12f7676.

**13:06 — LeadingOnes B scoring: author approval received (PLAN row R1-B-LEADINGONES-SCORING, main 910f19f98).**
- `screen.jsonl` published, prediction commit `c5770f95b981e9d1149601964d4080588409b0fb`, digest equal to the record. Scorer commit 910f19f98.
- Stage `reports/20261216-leadingones-b-scoring-stage/` goes to Science now. One start, 1,800 CPU s, zero retries, only after ACCEPT and the second PLAN row. Nobody runs the scorer before that.

### Slots (reuse only; additions frozen at 321/32)

| Owner | Path | At |
|---|---|---|
| Coordinator | `~/.paperb-coordinator/coord13` | coord/coordinator |
| Compute, reports | `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` | 324081cb0 |
| Compute, task work | `/private/tmp/pb-compute-02-suite-r8` | a9a693e06 |
| Local, reports | `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` | 37de01f05 |
| Local, task work | `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` and (matched base) `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-base-20261213` | 80a31224e, cc2730267 |
| Writer, reports (loan from Compute) | `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/rd-20261215-pbc/coord` | db25e248b |
| Independent technical review (loan from Compute) | `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/rd-20261215-pbc/main` | 4b34b38c5 |

Every path passed `--check-reuse` at 03:40 on 16 Dec. The assigned owner confirms release of its own earlier task there, rechecks, then switches it detached. Compute: your journal is idle and the two loaned slots carry no
live job; object in your next report if either is still needed, and Writer/review must not use them after an objection.
Retired today under R1-WORKTREE-RETIRE-20261216 (each rechecked, ordinary `git worktree remove`): read-plan-d24a0159, r451326a7-comp, r451326a7-coord, r451326a7-main. 325 → 321.

## Historical queue before the pause

# State — 15 Dec 2026 · research `main` 0bf3171ca · manuscript main d5e18e8 · gate read COMPLETE (non-pass) · **MAIN FREEZE for the gate read from the step-5 push until utility is published (only gate transfer fast-forwards)** (hold LIFTED 13 Dec) · manuscript main 31a0483b (pinned at papers/manuscript)

Coordinator: Claude Code session **b0c505ad-0094-43fe-9d7e-1e99af367233** (Claude Opus 5.5), tmux session `33`, took over from ca57c183
at 2026-12-13T00:37Z (COORDINATOR 455e7b6f). Recurring inspection: in-session cron job **0ed2432c**, `7,37 * * * *` Europe/Berlin
(session-only; expires after 30 days or when the session ends). Coordinator worktree: `~/.paperb-coordinator/coord13` (clean, detached,
pushes HEAD:coord/coordinator). The older `~/.paperb-coordinator/coord` keeps uncommitted pre-migration edits — preserved, not used.

**Planning revision (adopted for design and implementation; not yet on main):** `codex/paper-bc-restart-dec13`
d24a0159efe51d4ca382e2299a9fb592050d93fa (ICML plans, runbook rewrite, BATCH_EXECUTION.md, coordinator.md). Synthetic batch simulation
`codex/paper-bc-batch-simulation-dec12` 461c572e (examples only, not production acceptance). Manuscript positioning
`codex/icml-positioning-dec12` 68858d76 (paper_B_manuscript). Publication of the planning branch to main waits for the hold to lift and a review.

**Main hold:** no push to research main until the author rules on release attempt 2 (AUTHOR.md, 12 Dec). Then: record push
(c8d4a6e8, 5 files) + PLAN row → gate wrapper merge (after local/20261213-01 review) → single gate read under its own path.
Excluded from any batch/automation: release, gate, C1 formal read, scoring, analysis (BATCH_EXECUTION §1).

**Migration (13 Dec):** repo restored from NVMe. Primary worktree links (compute, local, writer) intact. Compute index differs from HEAD in
320 staged entries (tracked files = HEAD) — never commit it. Local gate-fix scratch `local/.scratch/gate-read-fixes-20261212` has a broken
Git pointer (admin dir missing) — preserved; recovery is local/20261213-01. 35 auxiliary links still unreconciled — isolate, do not mass-repair.
No reset, clean, prune or deletion anywhere.

**Remote jobs at takeover:** none (Compute 273, 23:24 12 Dec: HTCondor queue 0; no release/model job on any host; attempt-2 receipts
5cdc1989…/ac08fce0…/18f2fb90… sealed). Re-verified by compute/20261213-01.

**02:14 inspection:** holder OK (b0c505ad); all three panes alive. Compute 274 (01:58) post-migration reconciliation PASS read-only: 85
intents since 9 Dec all terminal; journal ≡ reports 255–273, no lost ack; receipts re-hash 5cdc1989/ac08fce0/18f2fb90 = c8d4a6e8; deepthought
pytest PID 3951598 (dwong, since 23 Nov, fake-llama fixture, not Paper B) left alone; foreign Paper A HTCondor job 760362 left alone; free:
deepthought 3/4 TITAN X, TASL-2/-7 4090, Ada 6/8. → compute/20261213-01 DONE. Writer delivered writer/20261213-01 (manuscript
writer-20261213-01-icml-rewrite 8a8cc77b; 7 main pages; three layouts build) → coordinator Tier D review running (review-20261213-ms-icml-claude);
writer/20261213-02 (draft ca52f5b1, sha 56ccbbe5; X2 + M4–M7) → diff check waits for Local X1. Local on local/20261213-01 (gate wrapper).
Migration: waiting for the three inventories (cards -90).

**02:37 inspection:** holder OK; panes alive. Compute 90 inventory delivered (6ee93607; 257 paths ~54 GiB: 163 DONE / 91 KEEP / 3 ACTIVE;
TSV f4eae5ce saved to ~/.paperb-coordinator/migration-20261213/). Local pushed local-20261213-01-gate-wrapper-recovery dc1f709a (no report
yet) and is on X1 (local/20261213-08, step ~151); card 90 not yet done. Writer active (no new report). Migration waits for Local + Writer inventories.

**03:07 inspection:** holder OK; panes alive. Inventories complete: Local 37de01f0 (ACTIVE gate-wrapper-base/-recovery-20261213 and the
report worktree; must-stay gate-read-fixes-*, gate-prep-venv; 5 dirty registered worktrees for disposition; rest DONE or historical
"preserve via copy+hash"), Writer 373b7490 (supersedes 84fb192a; 3 ACTIVE / 842 KEEP / 142 DONE; TSV c50018a7; two linked admin stores stay),
Compute 6ee93607. **Migration phase 1 (Local .scratch + .local-round) RUNNING** (coordinator, run_local_phase.sh; per-item copy → sha256 verify →
remove; protected/active/recent/nested-worktree paths skipped). Writer delivered writer/20261213-03 (manuscript ab203ef6; 8 main pages, three
layouts) → same Tier D reviewer re-checking.

**03:37 inspection:** holder OK. **Compute pane exited** 03:35 (status 124: one DSH invocation exceeded the 20-min limit while waiting on its
own local suite for compute/20261213-02; no remote job; suite PID 47611 still running) → restarted Compute once (recovery round). Writer
-04 minors (a60f96ee) diff-checked (exactly the two edits) → merged to manuscript main 31a0483b (three layouts rc 0, 0 undefined, 0 overfull)
→ research pin papers/manuscript 0e910ea0 → 31a0483b on main 9e44891c (D8 OK). Migration phase 1 running (6 items done at 03:37).
Note: internal free space 248 → 240 GiB during the round (worker test runs; migration writes only to the drive).

**04:08 inspection:** holder OK; panes alive (Compute running since restart). Local delivered local/20261213-08 X1+M1–M3 (31d57463; worker
review ACCEPTED; d3c tests 202/3) → final coordinator diff check of X1 + Writer X2 (ca52f5b1) with the combined-review agent; then the D.3c
smoke signature goes to the author. Migration phase 1: verifying a4-proc-evidence-20261211 (7.9 GiB; perl shasum slow) — working, not stuck.

**04:37 inspection:** holder OK; panes alive. Writer verified the merged manuscript (8a4b4af7) and had no card → design cards local -06/-07
reassigned to Writer (Design role) as writer/20261213-05/-06. Local on X3 / P0. Compute on compute/20261213-02. Migration phase 1: 9 items done.

**05:07 inspection:** holder OK; panes alive. Writer delivered writer/20261213-05 budget-scaling design v1.0 (73617474; proposes Kev−LADDER
interaction 5→40, 560 roots / 6,720 campaigns, sim power 87% at 0.30) → fresh design review routed (review-20261213-budget-design-claude).
Local finishing P0 matched suite (tip 94F vs base 94F). Compute in a new round on compute/20261213-02. Migration phase 1: 24 items done; free 253 GiB.

**05:37 inspection:** holder OK; panes alive. Compute 275/276: batch adapter delivered (compute-20261213-02-batch-host-adapter 21a47d9e;
r1/batch only; matched suite 0 new IDs; worker review j ACCEPTED WITH CONDITIONS) → coordinator tier-E review routed
(review-20261213-batch-adapter-claude); Compute queue empty → carded compute/20261213-03 D.3c launch readiness (no launch). Writer -06
Paper C Q2 revision (fdd72df7; recommends deferring collection; its precision approximation failed validation) → fresh review routed
(review-20261213-paperc-q2-claude). Migration: item d3c-c4-evidence-20261211 failed at rm (read-only pytest fixture dir) after verified copy;
the 2 leftover files hash-match the archive → chmod u+w + rm, logged by hand. 26 items done; free 257 GiB.

**06:07 inspection:** holder OK; panes alive. Deliveries: **Local P0 gate wrapper** local-20261213-01-gate-wrapper-recovery 80a31224 (fixes 1–4;
focused 44 + parser matrix 29 pass; matched full suite base 94F/28E = tip, 122 IDs identical, 0 new; 27 migration IDs disposed as broken-Git
artefacts; worker review ACCEPTED; 11 pinned files unchanged) → coordinator tier-E review routed (review-20261213-gate-wrapper-claude).
Local X3 (report 9c35fbd7) → diff check with the D.3c reviewer, then draft finalized → author signature. Writer budget v1.1 (55522149) →
same reviewer re-check. Migration phase 1: 29 items done; free 248 GiB (worker test runs use space).

**06:37 inspection:** holder OK; panes alive. Compute -03 readiness delivered (launch card draft, M8/M9 procedures; two blockers) → -05 staging
carded. Writer -09 budget minors checked OK; -08 Paper C Q2 v2 → same reviewer re-check. Gate-wrapper tier-E review still running (its own
full suite). Migration phase 1: 70 items; leftovers finished with finish_leftover.sh (d3c-fixture-evidence: 4 read-only files hash-matched;
two empty d3c-s2-feature_bytes dirs: empty manifest failed shasum -c, archive dirs exist). Free 240 GiB.

**~07:00:** Gate wrapper tier-E (1d9d2ae2) ACCEPTED WITH MINORS, no blocking code items → merged to main bc28e7230 (deliverable 80a31224 +
worker review 2fe6f034 + coordinator review 1d9d2ae2; only d3_gate_output.py + 2 tests outside docs; 11 pinned files identical; focused
44/44 with gate-prep venv NumPy 2.4.4; D8 + supersession/pin/prereg/release_row T0/T1 PASS). Coordinator decision (Level 1): enforce M1–M4 in
code before the one-time read → local/20261213-10; gate host prep → compute/20261213-06. Precondition 8 met by the 23 Nov AI proof check and
coordinator spot check (T4 Prop. 7 ready after changes; Prop. 9 ready as written). Paper C Q2 v2 accepted for option A only (86963992).

**07:07 inspection:** holder OK; panes alive. Compute delivered compute/20261213-04 B1–B6 fixes (b2922eab; 120 tests; its suite + delta review
still running → tier-E re-check when final). Local local/20261213-03 C1 rebind prep (aeb5373d; deps differ: dataset.py, release.py, audit.py;
84 focused tests; draft R1-C1-CHAIN-REBIND, rec. A) → label-free run carded to Compute (-07). Writer idle-closing (ba65a362). Migration: 78
items; empty dir t0_loop_identity finished. Free 232 GiB (falling with worker test runs — watch).

**07:38 inspection:** holder OK; panes alive. Compute -06 gate host prep DONE (deepthought checkout /work/dwong/c3_gate_read_20261212/checkout
@ bc28e723 clean; $PY venv CPython 3.13.15 NumPy 2.4.4; 11 pins match; G.5 staged root /ceph/dwong/paperb_t1_release_20261206/release, g5/test
absent — copy plan for 3 TASL-2 files (648 K), nothing copied; values-free receipt preflight PASS ×3). Compute -07 C1 label-free check STOP
before run (dirty data-root, pin objects absent; nothing touched) → local/20261213-11 handoff revision. Compute -04 B1–B6 final 95722c4f (122
tests) + Local -02 batch validator e927870f (140 tests; suite 0 new; worker review ACCEPTED) → joint tier-E re-check/review routed. Compute -05
A3/A5 staging in progress (detached session d3c-a3a5-stage-20261213a). Migration 84 items; free 231 GiB.

**08:08 inspection:** holder OK; panes alive. Compute -05 A3/A5 staging on TASL-2 PASS (11 files, manifest 3accc943, six pins; review
ACCEPTED); D.3c launch now waits only for the author's signature + TASL-7 card (foreign process) + launch-commit checks. Compute -04 matched
suite 0 new / 0 missing (114 shared). Writer -10 information ablation design → fresh review (review-20261213-ablation-design-claude).
Local on -10 (gate minors). Joint batch review running. Migration 86 items; free 265 GiB.

**~08:30:** Joint batch tier-E re-check (aecc8de9): Compute fixes 95722c4f and Local validator 71e72a22 ACCEPTED WITH MINORS, safe as inert
code → merged to main 28fdef104 (262 batch tests pass; no other module imports them; D8 + authority checks PASS). Integration (10 items) →
joint card <role>/20261213-12 for Local and Compute. Ablation design review (4d29ebb8): revise B1 context-only model, B2 ≥2-start cells
primary, B3 pacing relabel + D.3 counts → writer/20261213-11. Notable post-hoc descriptives (released data): pooled A5−LADDER −0.006
[−0.187, +0.177]; A2 cap stops explain only +0.191 of tabular A5−A2 +1.163; at 10 runs A5−A2 already +0.594.

**08:37 inspection:** holder OK; panes alive. Local on -11 (C1 handoff revision; reviewing) before -10 → priority file says -10 next.
Writer waiting for its next queue check (-11 ablation v1.1 carded). Compute working (integration -12). Migration 105 items; free 271 GiB.

**09:07 inspection:** holder OK; panes alive. Writer -11 ablation v1.1 (b1495ea7) → same reviewer re-check. Compute -12 integration half
delivered (deaca4c9; delta-2 worker review ACCEPTED WITH MINORS; tip suite running) → coordinator review after its suite + Local's half.
Local: no new report (on -11/-10). Migration phase 1 now in .local-round: 154 items; free 278 GiB.

**09:37 inspection:** holder OK; panes alive. Local -10 gate-wrapper minors delivered (2b85e8d4; focused 50; matched suite 122 IDs identical;
worker review ACCEPTED; pinned files unchanged) → gate tier-E re-check routed (then the gate execution card). Local -11 C1 handoff revision
(8ec46e23) → compute/20261213-07 attempt 2 cleared. Compute -12 integration half final (suite 0 new) — tier-E after Local's half. Writer -12
ablation minors delivered (16a157fb). Migration 156 items; free 278 GiB.

**~10:00:** Gate minors re-check ACCEPTED (4f3c79cd) → merged to main 40f1ad9fd (wrapper bb4998f1; 50/50 focused; D8 + authority PASS).
Gate execution card issued: compute/20261213-08 (deepthought; $PY arms_t0 venv; transfer branches gate-20261213-*; main freeze from the
step-5 push; coordinator fast-forwards after hash-only checks; statistical STOP on primary → publish and stop). Coordinator watches the
transfer branches each round (and between rounds when a push is reported).

**10:08 inspection:** holder OK; panes alive. No gate transfer branch yet (Compute's next round picks up compute/20261213-08; watcher
armed). Writer idle → writer/20261213-13 Paper C outline + theory draft. Migration 172 items; free 282 GiB.

**10:20 — GATE STOP (critical):** compute/20261213-08 step 0 PASS; step 1 stage_inputs refused `no positive δ_n for mlab_cifar10`
(T1 δ_n from the pinned G.1b summaries never loaded; plan template defect missed by both reviews — process incident, coordinator-carded
procedure). sweep2 and g5 test blocks were opened by builder_source before the refusal; nothing printed/written/committed; no push; main
unchanged (40f1ad9f); scene preserved. Escalated to the author with options A (recommended) / B. Fix prepared as local/20261213-13 (desk only).
Main freeze for the gate stays in force until the author rules.

**~10:30:** C1 label-free chain check attempt-02 PASS (compute 711b070a; 576/10,011/963; like-for-like vs attempt-06 except release.py and
audit.py; receipt c980cde0, chain_check 0915d386) → local/20261213-14 finalizes the rebind row → tier-E → author (AUTHOR item 8).

**11:02 inspection:** holder OK. **Local pane dead** 10:59: Step-5 relay 402 "Budget pool quota has been exhausted" ×6 (today 589.82 CNY);
not restarted; escalated (AUTHOR 11:05). Compute 279 no runnable card (gate scene intact). Writer on -14. Migration 185 items; free 296 GiB.
Author asked (11:00) for all reports in Chinese.

**11:07 inspection:** holder OK. Local still dead (budget pool; author item 11:05). Writer -14 Paper C outline fixes OK (309f714d) → queued for
main after the gate freeze; local -04 threshold proposition reassigned → writer/20261213-15. Migration: empty dir inspect-20261212T200856Z
finished; 185+ items; free 296 GiB.

**~11:15:** AUTHOR ruled on the gate step-5 refusal (option A; text truncated after "经 tier-E 审阅后，" → confirmation requested) and switched
Local to GPT-6.3 Astra medium → PLAN §10 13 Dec (b) R1-GATE-STEP5-ATTEMPT-1-RULING + R1-LOCAL-RUNTIME-ASTRA + canon runtime table on main
99abe5f2c (additions only; D8 + authority PASS). Launcher: STEP5_ROLES=(), Local = codex gpt-6.3-astra medium with --add-dir <git common dir>
(backup start_workers.py.bak-20261213-local-astra). Codex ChatGPT sign-in used; the API key file named by the author was NOT read (canon rule 3).
Local restarted; first card local/20261213-13 (gate T1 δ_n fix), then -12 remainder, -14.

**11:38 inspection:** holder OK; all panes alive (Local on Astra medium, working). Local -14 C1 rebind package delivered (98ebf786; worker
review accepted) → tier-E review routed (review-20261213-c1-rebind-claude); Local now running tests for its next card (-13/-12). Compute 280
no runnable card (gate scene intact). Migration verifying a large .local-round item; 185 items; free 288 GiB.

**~11:55:** C1 rebind tier-E (20694d3e): evidence sound, row text changes required → corrected final row in review §6 (sha256 820cf9fd…,
re-hashed) → AUTHOR item 8 READY TO SIGN. Dispatch-card conditions to remember: check the signed row is on published main; bind attempt-02
(plan §4.1 still names attempt-06); values-free dry run first; AR_HARNESS_ROOT=harnessa3 for tests; never merge the side branch into main.

**~12:05:** AUTHOR signed R1-C1-CHAIN-REBIND → PLAN §10 13 Dec (c) on main 473b203c6 (row line verbatim, sha256 820cf9fd re-verified in
PLAN; D8 + authority PASS). C1 dispatch card compute/20261213-09 issued (phase A values-free: checkout 63824c96, attempt-02 receipt, binding,
staging root, signed-row dry run; phase B analyze once after the coordinator's go). Gate still waits for the fix (-13), its tier-E review and
the author's confirmation of the ruling's ending.

**~12:00:** AUTHOR confirmed the gate ruling ending → PLAN §10 13 Dec (d) R1-GATE-STEP5-ATTEMPT-2 on main (D8 + authority PASS). Gate rerun
path: local/20261213-13 fix → tier-E review → coordinator re-issues the execution card (step-5 attempt 2; main freeze from the step-5 push).

**~12:10:** AUTHOR approved all five items as recommended ("…tasl7现在空闲了。把计算资源都用起来") → PLAN §10 13 Dec (e) five rows + signed
D.3c note D3C_SMOKE_AUTHORIZATION_20261213.md (519ff57e; only the 3 signature fields differ from 62a9431d) on main 9ba9d52de. D.3c launch
candidate coord-20261213-d3c-launch 5060e41b (main + X3 3388f747 + S3 982a1779; 5 launch pins verified) → tier-E acceptance requested; main
should not move before the fast-forward to 5060e41b. Cards: compute -10 (D.3c M9 + launch), -11 (Q2 export), -12 (ablation inventory),
writer -16 (post-hoc records, appendix counts, Q2 freeze).

**12:08 inspection:** holder OK; panes alive; no new reports since 11:47 (Writer -15 threshold delivered, its matched suites still running →
review when final). Compute next round picks up -10/-11/-12/-09. D.3c launch acceptance pending (reviewer). Migration 198 items; free 290 GiB.

**~12:20:** AUTHOR: new experiments no longer need the author's signature → PLAN §10 13 Dec (f) R1-COORDINATOR-EXPERIMENT-AUTHORITY +
coordinator.md "New experiments" section + canon/README level table + coordinator SOUL on main 80431e48f (D8 + authority PASS). Author still
holds test/sealed reads and releases, signed-file changes, claims/scope, evidence-validity STOPs, deletion, credentials. D.3c launch candidate
rebuilt on the new main: coord-20261213-d3c-launch-r2 e277cf48 (delta vs 5060e41b = those 4 docs files) → reviewer verdict pending.
Writer -18: coordinator signature block in new declarations.

**~12:30:** AUTHOR delegated also protected reads/releases and changes to signed files/preregistrations/frozen analyses ("读取或释放测试、
评估、封存数据. 改已签字的文件、预注册或冻结分析. 这两项不再需要我签字") → R1-COORDINATOR-PROTECTED-AUTHORITY prepared as commit 05649459
in ~/.paperb-coordinator/pub13b (PLAN 13 Dec (g) + canon/coordinator.md/SOUL; D8 + authority PASS) — IN FORCE NOW; pushed to main right
after the D.3c launch fast-forward (main must not move during the e277cf48 acceptance). Safeguards: single-read rules, no in-place edits of
signed files (superseding versions), post-hoc label for changes after outcomes, daily report. Author keeps claims/scope, evidence-validity
STOPs, deletion, credentials.

**12:37 inspection:** holder OK; all panes alive. Deliveries: Local -13 gate T1 δ_n fix (829a709d; 16 nodes δ_n>0 from pinned summaries; all
refusable checks before first builder_source; focused 54; suite 0 new; worker review ACCEPTED) → gate tier-E re-check; Local -12 integration
half closed (c4bed6b9). Compute: -09 C1 phase A PASS (binding dc8d4bd9; dry run PASS; one operator-script self-check stop before any value,
preserved = deviation) → **C1 phase B GO** (coordinator, R1-COORDINATOR-PROTECTED-AUTHORITY); -10 D.3c M9 fixture PASS at e277cf48, matched suite
running; -11 Q2 dev export (24 roots/48 pairs); -12 ablation inventory. Writer: -15 threshold (suite 0 new) → review; -16 items 1–2 + item 3
Q2 desk freeze = STOP (a1 ≡ always-keep) → Q2 reviewer; -17 budget pilot declaration draft → budget reviewer (coordinator signs after).

**~12:50:** Q2 freeze STOP confirmed by independent review (425854ac; export byte-identical on rerun; a1 ≡ always-keep under every variant)
→ PLAN row R1-PAPERC-Q2-FREEZE-STOP (coordinator) committed in pub13b (queued for main with 05649459 after the D.3c fast-forward); digits
E2 Q2 real-fork line closed; writer/20261213-19 oracle/synthetic worlds design + outline wording.

**~13:00:** Budget declaration review (4aea6e2f): CHANGES REQUIRED (D1 coordinator signature form; D2 cost rule could never pass) → writer -20;
new compute -13 pilot readiness on Ada. Author asked whether the SSH hosts have a storage-reclamation protocol: none exists (the 10 Dec
protocol covers the Mac only) → compute -14 read-only remote storage inventory, then a draft protocol for the author (deletion stays Level 2).

**~13:10:** Gate fix tier-E (c0e3440e): REJECT on one blocker — plan §3.3 template's sweep-1 table is the arms v3 table (d0048567) while the
sweep-1 test receipt binds the sealed table b713c423 (/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table) → attempt 2 would be refused
pre-partition. T1 δ_n derivation, check order, probes, authority checks PASS. → local -16 (fix + path-to-pin test), compute -15 (hash confirm).

**~13:20:** Batch integration tier-E (4650d4dc §8): CHANGES REQUIRED — I1 silent stall on cap/disk (no freeze), I2 generator caps vs consumption
units, I3 GPU hours uncounted (env default 0; grandchildren not credited), N14 unusable receipt → zero resources. Safe to merge as inert code
(after the D.3c fast-forward). D.3c smoke is unaffected (own driver). → compute -16, local -17. Scheduler-run stages (budget pilot, D.3c
production) wait for these + e2e with non-zero charges + one real host GPU-h reconciliation + fresh tier-E.

**~13:40:** D.3c launch commit e277cf48 ACCEPTED (fe1af60f; 27/29 pins identical to 8d7b1a3e, 5 replaced/new + 4 harness pins match; full suite
107=107 IDs, 0 new) → main fast-forwarded 80431e48 → e277cf48; then queued docs merged → main e2dc93b45: 13 Dec (g) protected authority, (h) Q2
freeze STOP, (i) R1-REMOTE-STORAGE-PROTOCOL (author approved: evidence kept + off-site copy to mac_mini_backup; scratch reclamation) + runbook.
Migration side effect found: Local's .scratch harness-100dd560 / harness-0af0a49c had been migrated (Local's inventory marked them historical);
restored from the drive and verified (100dd560: 823 files), now protected.

**13:11 inspection:** holder OK; panes alive. Compute -15: sealed sweep-1 table b713c423 confirmed (arms v3 d0048567 differs) → Local -16 can fix
the gate template. Local -17 coordinating I2 with Compute. Writer -18/-20 budget declaration revised → re-check; -19 Paper C STOP wording +
oracle worlds design → review. C1 phase B and D.3c phase 1 still running at Compute. Migration in .local-round (56 entries left; .scratch 20 GiB);
free 266 GiB. (Note: the "~13:40" labels in the two entries above were written at ~12:55–13:05.)

**~13:25:** Budget pilot declaration re-check (ee6d951b): ACCEPTED WITH MINORS → writer -21 (rev 3). The pilot must run through the batch
scheduler with I1–I3 fixed (a dedicated driver is not cheaper). Signing prerequisites: rev 3 + all 19 pins; Local -15 accepted (validator,
seed map); Compute -13 receipts (Ada deployment, seed collision, repeatability/isolation, four-charge test, cost model ≤ 32 GPU-h expected
with p99 per root, two-lane guard demo, two cleared cards); scheduler I1–I3 closed (compute -16 / local -17) + non-zero-charge e2e + real-host
GPU-h reconciliation + tier-E delta; fresh tier-E of the launch commit; then coordinator signature + PLAN row + execution card.

**13:37 inspection:** holder OK; panes alive. Compute: C1 phase B blocked (code needs working-tree PLAN.md == published main; nothing ran) →
coordinator row R1-C1-CHECKOUT-PLAN-SYNC on main db57e6ef3 + phase-B line with docs-only PLAN sync; MAIN FROZEN until C1 published. D.3c M9
attempt 1 STOP (2 env-limited new IDs: NumPy pin; live /proc in launcher) → attempt 2 in a fresh root with NumPy 2.4.4 and a normal shell.
Local -15 budget runner delivered (a4c87793; suite 0 new). Writer -21 declaration rev 3; -22 oracle worlds v2 → reviews. Migration 201;
free 267 GiB.

**~13:50:** Budget declaration rev 3 a357cdad ACCEPTED (aa02ccfd; 21 inputs open, unsigned). Local -15 runner e4b78927 covers the core;
missing coordinator-signature validator, whole-root infra re-attempt, rev-3 reconciliation + scheduler integration → local -18.

**~13:55:** Paper C oracle worlds re-check (89124d6a): ORACLE.md exact part ACCEPTED (answer table and 48 formula cases reproduced);
PREDICTION.md verdict is seed luck → writer -23 decision-rule revision. Coordinator authorized the CPU synthetic exact study (R1-COORDINATOR-
EXPERIMENT-AUTHORITY) → local -19.

**~14:05 — Migration phase 1 (Local .scratch + .local-round) DONE:** 224 items copied → per-file sha256 verified → removed (2 read-only fixture
leftovers and 4 empty dirs finished by finish_leftover.sh after hash match); 12 skipped as protected/active (gate fixes + logs, gate-prep venv,
active worktrees, 5 dirty registered worktrees); 128.6 GiB moved to /Volumes/mac_mini_backup/paperb_worktree_archive/20261213/{local-scratch,
local-round}; harness-100dd560 / harness-0af0a49c restored (in use). Internal free 248 → 261 GiB net (workers wrote heavily today).
**Phase 2 started:** 271 DONE items from the Compute and Writer inventories (129 compute, 142 writer; ~21.5 GiB), same per-item procedure
(run_phase2.sh, phase2.log). Then main-repo old worktrees.

**14:08 inspection:** C1 phase B attempt 1 refused pre-output (binding.paper_root = dirty historical checkout; PLAN-sync itself PASS) → coordinator
go for attempt 2 inside phase A's private namespace, unchanged binding, out-dir attempt-02; PLAN deviation row after publication (main stays
frozen at db57e6ef3). Local -16 gate template fix delivered (35f73fec; suite 0 new) → gate tier-E re-check. Compute -16 batch accounting
I1/I3/N14 delivered (339 batch tests; real TASL run) → tier-E with local -17. Migration phase 2 running (2 items done at 14:08).

**~14:20:** Gate template fix tier-E ACCEPT (ca49e32d; 0b4d75a9 on 829a709d; all tables/roots/receipts match pins; values-free walk PASS on a
merge onto db57e6ef3; 11 pins untouched). Card compute/20261213-17: Part A host symlink/receipt preflight now; Part B (attempt 2) after C1
publication → main unfreeze → merge 0b4d75a9 → FINAL_MAIN.

**14:38 inspection:** holder OK; panes alive. Local -17 I2 caps delivered (1404cc85; suite 0 new) → batch delta tier-E with Compute -16.
Writer -23 prediction rule → re-check. Compute -14 interim storage inventory (2da6b543: df/quota + class totals; 216 UNKNOWN). C1 attempt 2 and
gate Part A wait for Compute's next round. Migration phase 2: 187 items; free 297 GiB. Main frozen at db57e6ef3 (C1).

**~15:00:** Batch delta tier-E (002da7f9 §9): ACCEPT as inert code (Compute 537f87c6 + Local c1627ddf) — merge to main queued until the C1 freeze
lifts. I1, I2, N14 closed; I3 partly (tree-wide GPU time measured on TASL-7; full monitor path never ran on GPU). Pilot conditions C1–C4 + evidence-
stage requirements → compute -18. Writer -23 PREDICTION v3 accepted (32c35150) → local -19 extended (exact oracle + prediction; coordinator-authorized).

**~15:15 — Migration phase 2 (Compute + Writer DONE items) DONE:** 251 items migrated (~21.5 GiB) + 20 leftovers finished (5 empty dirs; 15
symlink-only dirs verified link-by-link against the archive); archive …/20261213/{compute,writer}. Internal free 273 → 313 GiB during the
phase. Note: the recent-write guard in migrate_one.sh uses /usr/bin/find under /bin/bash and works (the interactive shell's bfs does not).
**Phase 3 started:** 27 main-repo old worktrees (.claude-worktrees, .claude/worktrees; two nested ops-tasl worktrees first); kept in place:
paper_B_manuscript (Writer, active), paper_B_manuscript-editorial (3 local commits; Writer asked to keep), main-merge (482 uncommitted changes,
old coordinator). Dirty/local-only states are preserved by the verified copy; local-only commits are bundled + refs/archive/20261213/*.

**15:08 inspection → ~15:30:** C1 phase B attempt 2 COMPLETE (rc 0; c1_rates.json 736b67fc re-hashed on branch c1-20261213-full 2524a07f; binding
dc8d4bd9) → independent first reader running (review-20261213-c1-first-reader-claude); publish the attempt-02 files to main by copy (the branch
descends from the side-branch pin and is never merged). Gate Part A PASS (d5c5637b: 16 paths no symlink; 6 receipt hashes). Main: merged gate
template fix (review-20261213-16-gate-template 0b4d75a9 + tier-E record ca49e32d; wrapper f8ce6a4c; 64 focused pass; 11 pins identical) +
PLAN 13 Dec (k) R1-C1-PHASE-B-ATTEMPT-2 → main 4bc6d8b2b. Batch inert merge conflicted (test_batch_integration.py) → local -20 joint branch.
Compute -16 suite addendum 0 new. Local -18 runner completion (suite 0 new) and -19 oracle launch candidate delivered → review later.

**~15:45:** C1 first reader (c31d3aa4): integrity VALID → published by copy to main d6a30f300 (attempt-02 files + analyze.log 72b6b824 so
SHA256SUMS.report verifies + README with table notes + review). Gate attempt 2 GO at FINAL_MAIN d6a30f300 (compute -17 Part B). Queued for after
the gate: batch joint inert merge (local -20), Paper C outline (309f714d) and other docs.

**~16:45 — PRIMARY GATE RESULT (first reader c1e0f461, integrity VALID; 279 report fields recomputed independently, 0 mismatches): NON-PASS.**
A5 (Holm rank 1) fails both criteria at 97.5% (IQM gap closed +0.031 se 0.032, lb −∞ by sentinel; PoI 0.509, lb 0.446); A3 not tested
(IQM −0.032; PoI 0.438, lb 0.385); 9/15 nodes eligible. Manuscript: non-pass paragraph applies → writer -24. dup_secondary: driver error before
invocation → fix + capture once (coordinator go). Author informed.

**15:37 inspection:** holder OK; panes alive. Writer -16 STOP (431540dd): Compute's §4A inventory collector decoded the full proposal tables
before split filtering and iterated the A5 predict-only file (gate material) — scope conflict with design §1; no evidence of test-label /
evaluation / C1 reads → independent scope review routed (review-20261213-ablation-scope-claude); the inventory is NOT used until then; author
informed if validity is affected. Gate: dup_secondary fix + capture pending at Compute; watcher re-armed. Migration phase 3: codex-flatten and
paperc-eint migrated; ops-tasl still skipped (recent write from nested-worktree removal) → retry next round. (Time labels "~16:40/16:45" above were
written ~15:25–15:35.)

**~15:55:** Ablation inventory scope review (957457f1): classification (a) procedural scope deviation, no validity impact (full-table decode
incl. test rows of search-time fields, A5 predict-only file loaded for key counts; no label/eval/C1/gate output; freeze 750bb50a predates the
12:18 run; preceded C1 and gate). Coordinator: Compute addendum (-19), Writer STOP lifted for train/dev counts/hashes only, A5 row struck,
reduced-X fallback 7da6b322 adopted, disclosure text adopted (writer -25). PLAN row with the gate deviations after utility.

**~16:15 — MIGRATION CLOSED.** 522 items, 155.4 GiB moved to /Volumes/mac_mini_backup/paperb_worktree_archive/20261213/ (local-scratch 149 /
68.8 GiB; local-round 79 / 59.8; compute 124 / 17.1 (+20 empty or symlink-only); writer 142 / 4.4; main-repo 27 / 5.3); 4 bundles + refs/archive/
20261213/*; README_RESTORE.md and MIGRATION_LOG_20261213.tsv (21a7fe20) on the drive. Workers may resume their normal storage protocol
(remove only their own clean+pushed worktrees; protected paths stay). Internal free 248 → 285 GiB net (workers wrote heavily today).
Writer -24 non-pass manuscript (e334027d) and -25 delivered; Local -19 exact oracle implementation (643616d8; suite 0 new) → reviews after the gate.

**~16:20 — GATE READ COMPLETE; main unfrozen.** utility e90bcc6a hash-checked → main; merged first-reader review (c1e0f461) and the §4A scope
review (957457f1) + PLAN §10 13 Dec (l) R1-GATE-PRIMARY-READ-COMPLETE (non-pass), R1-GATE-DUP-DRIVER-DEVIATION, R1-ABLATION-INVENTORY-SCOPE →
main 2e47a4395 (D8 + authority PASS). Next: Writer -24 manuscript non-pass (verify numbers vs record; add dup/wdbc/utility macros), batch joint
inert merge (local -20), Paper C outline merge, oracle exact implementation review (local -19), C1 manuscript table.

**16:38 inspection:** holder OK; panes alive. Merged the integrated batch tree (local-20261213-20-batch-joint 73c83a54; INERT; 350 batch tests;
no other importer; D8 OK; pins identical) → main 90f25c5c9. Writer -24 manuscript non-pass + sensitivity/utility tables → gate first reader checks
numbers. Local -19 oracle launch candidate 671ef24e → launch acceptance by the Q2 reviewer, then coordinator signature. Compute next: D.3c M9 attempt 2.

**17:08 inspection:** holder OK; panes alive. Writer -26 (f0000f7: upper bounds +∞ in tab:ladder, wrong lower-bound sentence replaced, "first-ranked
arm passes", all seven T0 tasks) diff-checked → manuscript main 5349b60e (merge of writer-20261213-26-gate-bounds; default build rc 0, 0 undefined,
0 overfull) → research pin papers/manuscript 5349b60e on main 48ed5ae63. Oracle study approved (PLAN 13 Dec (m) R1-PAPERC-Q2-ORACLE-V3 verbatim,
main c30c2e49) and run by Local (755dc43d) → result review routed. Compute on -10 (D.3c M9 attempt 2).

**~17:25:** Paper C oracle study result VALID (2a80b690; byte-identical rerun; 32 gains recomputed) → merged code + sealed outputs + reviews to
main a523a4766 (11 oracle/prediction tests pass; D8 OK). Readout → writer -27.

**18:08 inspection:** D.3c M9 /proc race diagnostic (base 17/20, tip 19/20) → M9 attempt 2 accepted with that one ID excluded (coordinator); Compute
to assemble addendum + runtime JSON and dry-validate. Compute -18 batch GPU conditions C1–C4 delivered (worker review ACCEPT WITH MINORS; suite
running) → tier-E when the suite lands. Writer -27 Paper C oracle readout delivered → diff check. Local writing a dependency report (-18).

**18:38 inspection:** D.3c: focused evidence PASS; matched-suite and final-fixture receipts pass the driver's own validators; addendum BLOCKED on
ordering (runtime needs a TASL-7 proposer attestation that requires starting the proposer; note says addendum checked before lease/model) →
asked the D.3c reviewer for the compliant sequence. Remote storage inventory complete (ecebe186: 150 EVIDENCE, 5 ACTIVE, 62 SCRATCH 221.5 GB,
79 UNKNOWN; Ada / at 98%) → per-item SCRATCH clearance cross-check routed (coord-20261213-scratch-clearance). Compute -18 C1–C4 suite 0 new →
tier-E re-check. Writer -27 published (main 76e9d684).

**~19:05:** D.3c launch sequence recorded (PLAN 13 Dec (n) R1-D3C-LAUNCH-SEQUENCE + R1-D3C-M9-RACE-EXCLUSION, main 0366b17b) → Compute go for
steps 1–3 (pre-lease checks; TASL-7 proposer §3 staging for the attestation; runtime + launch spec). Batch C1–C4 tier-E (a4eaa543 §10): ACCEPT
for pilot use with P1 (no card-admission override — all eight Ada cards had foreign apps) → merged INERT to main f30321feb (358 batch tests);
P1 added to compute -13 and writer -21.

**19:08 inspection:** holder OK; panes alive; Compute mid-round (step ~95; D.3c launch steps 1–3 expected). Writer -21 P1 amendment → budget
reviewer quick check. Remote SCRATCH clearance merged (main 737ca469; 22 CLEARED / 106.69 GB) → compute -20 after D.3c; AUTHOR item 9 (unknown
offloads / other-paper dirs kept).

**~19:20:** Budget pilot declaration P1 amendment 4a059f57 ACCEPTED (c870b3f1): P1(a) two empty Ada cards reserved, assert_free at every
admission, defer if not reservable; scheduler pin f30321fe + §10 digest f421e9df verified. 19 of 21 inputs still open (Compute -13 readiness,
Local -18 integration) — unsignable until then.

**19:38 inspection:** D.3c step 3 STOP: pinned llama-server /health lacks pid/gpu_uuid/lease_path the driver requires → coordinator ruling A
(reviewed loopback health adapter; local -22 + tier-E; no note change); proposer to be stopped and lease released meanwhile; attestation redone
later. A3/A5-on-TASL-2 contradiction and launch-manifest pin map → Compute. Local -18 P1 desk acceptance, STOP before production admission
(e815dfd7) — expected (waits for Compute -13 readiness).

**20:08 inspection:** Compute stopped the proposer, released the TASL-7 lease, reconciled A3/A5 to /home/dowling/r1_tracks/d3c_smoke_20261213a/artefacts
and proposed the launch pin map (0e8536d3). Local -22 health adapter delivered (44391840; worker review accepted). Both → D.3c reviewer tier-E.
Writer flags a missing measured D.3c reserve (71161c36) — covered by the pin-map review (measured_run_seconds / timeout_basis).

**20:38 inspection:** Writer found the C1 record missing analyze.log on main (*.log gitignored) → force-added, SHA256SUMS.report verifies on a
git archive of main 3f3bb769. Local -23 sidecar launcher → D.3c tier-E. Writer -15 threshold proposition review (overdue) → fresh reviewer.
Writer idle → writer -28 C1 manuscript section. Local -18 matched suite 0 new (pilot runner; production STOP unchanged).

**21:08 inspection:** D.3c worker peak measured (3 FMNIST baseline runs, TASL-2): 990 MiB → post-sidecar admission fits (14,810 available vs
12,398 required; 2,412 spare; nothing shrunk) — Compute continues the revised pin map. Remote SCRATCH reclamation: Ada 13/15 removed (+78.21 GB;
models3 65.78 etc.), deepthought 2/4; held: repo-exp1 (4 untracked Paper B files), relaunch_repo (linked worktree) — correct holds. Writer -28 C1
manuscript → C1 first reader; -29 threshold fixes → threshold reviewer.

**~21:20:** Threshold manuscript fixes ACCEPTED (bc3735f2; manuscript cbe40fb2; D1–D6 applied; §4C DESIGN rev 2 09a4a9a3; default build 8 main /
47 total). Optional: drop "with t=0 by convention" at appendix.tex:68. R1-PROOF-POLICY next: AI proof check on cbe40fb2 appendix.tex 58–65,
67–85, 239–245 + theory.tex 6–24, then coordinator re-derivation + edge case. Merge to manuscript main after the C1 numbers check.

**~21:35:** C1 manuscript check ACCEPT (6b485595; all numbers match c1_rates.json). Merged writer-20261213-28-c1-results (5d28f3d5) and
writer-20261213-29-threshold-fixes (cbe40fb2) → manuscript main d40347a7 (three layouts rc 0, 0 undefined, 0 overfull) → research pin. Minors queued
for the next Writer card: tab:c1-tasks rounding ties; tab:app-dup needs an authorized per-memory-mode computation or removal; Z definition
over A; appendix.tex:68 "with t=0 by convention".

**21:38 inspection:** D.3c pin map r3 (9bfcaa1f; P-1..P-3 closed; worker reserve 1024 MiB from the measured 990 MiB peak) + Local's sidecar_env
flag (8e8f4c14) → D.3c reviewer diff-only recheck; then staging/attestation/addendum/launch. Writer idle → -30 minors pending its next round.

**22:38 inspection:** D.3c addendum published (main 4742321c, R1-D3C-LAUNCH-ADDENDUM) → launch-01 STOP after 1 s (driver ran under torch312 without
lightgbm; A5 base dir has an extra .cache/) — 0 campaigns, no lease → attempt 2 authorized (trackp-gpu driver; .cache moved aside; prior_attempts
binds launch-01; addendum r2). Proposer pid 3323523 still holding TASL-7 (≈0.8 GPU-h at STOP).

**23:38 heartbeat:** holder OK; all idle between rounds; Compute picks up "D.3c launch-02 go" (addendum C 17430fcd on main b0b5c82f) next round.

**14 Dec 00:08 inspection:** D.3c launch-02 STOP (sidecar argv still named the old runtime.json; 0 campaigns, lease held 0.11 s) → attempt 3 authorized
with two extra gates (static path/hash walk of every bound path incl. argv; D.3c reviewer check of the -03 bindings before addendum D). Proposer
≈1.96 GPU-h held. Local -18 and Writer rounds: housekeeping only.

**00:37 inspection:** D.3c launch-03 prep (750b49a0): runtime-03 9b02cf10, launch-03 815c0734, prior-attempts-v3 fa957de4, addendum D e3b605cf;
Gate A 45/45 PASS (incl. sidecar launcher verify()) → Gate B sent to the D.3c reviewer. No lease. Daily summary sent to the author.

**~00:50:** D.3c Gate B ACCEPT (a371691a) + G-1 text fix applied by coordinator → addendum D 7abcfb20 published (main 87e1037c, R1-D3C-LAUNCH-03)
→ "D.3c launch-03 go" conditional on Gate A re-run on the published bytes.

**01:07 inspection:** D.3c launch-03 STOP after 38 s (Gate A on published bytes PASS; real A5 sidecar loaded and served the fixture; driver cross-check
found all four fixture digests differ from the focused readiness evidence). 0/8 campaigns; worker lease 25 s. Third pre-campaign STOP → no attempt
4; proposer released (≈3.3 GPU-h held cumulative); Compute diagnoses offline (fixture identity vs interpreter/tokenizer), then reviewer.

**01:37 inspection:** Compute working the D.3c offline diagnosis (step 15). Writer -30 minors diff-checked and merged → manuscript main 9c36565
(three layouts rc 0) → research pin bb5dcae4. Writer asks to confirm the TASL-7 release + terminal journal record — required in Compute's next report.

**02:07 inspection:** D.3c diagnosis (43f4affa): the driver compared the real call-21 runtime/A5 fixture with focused call-20 synthetic digests —
driver/evidence-binding defect; interpreter ruled out. Proposer released (3.90 GPU-h; ≈3.91 cumulative). Fix option A (separate launch_fixture
receipt + identity check) on a new launch commit → tier-E → launch-04. Journal terminal overlays done (answers the Writer's request).

**02:37 heartbeat:** holder OK; Compute starting the D.3c launch-fixture fix round; Writer in round; Local idle. No new reports.

**03:07 heartbeat:** holder OK; Compute running the test suite for the D.3c launch-fixture fix (long run, active); Writer/Local idle.

**03:37 inspection:** D.3c option-A fix delivered (compute-20261214-10-launch-fixture @ 8b7ba65f; driver d44cb10f → 101d4bb3; launch_fixture
receipt + identity STOP; Compute-side review ACCEPT WITH MINORS) → tier-E sent to the D.3c reviewer. No lease/GPU.

**~03:55:** tier-E on the D.3c option-A fix: CHANGES REQUIRED (5ec5761d) — M-1 _validate_prior_attempts must accept earlier attempts on an ancestor
commit (else launch-04 always STOPs); M-2 coordinator supersession of the d3c_smoke.py pin before addendum E. M-1 dispatched to Compute.

**04:07 heartbeat:** holder OK; Compute working M-1 (active, step 13); Writer verification-only rounds; Local idle.

**04:37 heartbeat:** holder OK; Compute still on M-1 (active tool calls); Writer verification-only; Local idle.

**05:07 inspection:** D.3c M-1 delivered (2bd42a46; driver 83d68cce; focused 87/0/0 skips on TASL-2; matched 0 new ids) → tier-E diff check out;
then M-2 supersession. Budget pilot: Local STOP on seed block (c99fa0d8) + Compute registry metadata (39986c1f) → ruling local/20261214-01:
instance roots 6901–6956 (56 distinct), joint audit/verify range table, Local proposes admission/serialization defaults.

**~05:30:** D.3c M-1 ACCEPT (1b3900b4). Merged the fix to main + M-2 supersession row (dceffdd7; d3c_smoke.py → 83d68cce). Launch-04 preparation
go (receipts at 2bd42a46, prior-attempts-v4, addendum E, Gate A/B; proposer only after Gate B).

**05:37 inspection:** Budget pilot seed table accepted (Local a1dc0241: instance 6901–6956, audit/verify generator bounds; admission under lock +
pre-signature projection) subject to Compute -13 recheck; Writer card -01 for declaration wording. Compute on launch-04 prep (step 33).

**06:07 inspection:** D.3c launch-04 prep: receipts PASS at 2bd42a46; Gate A STOP on the sidecar launcher's hard-coded PAPER=e277cf48 →
revision B (launcher 42086633, one line) Gate A PASS → tier-E sent (incl. grep for other hard-coded e277cf48). Seed table: Compute recheck PASS
(0/83); D26 streams + later Paper C → launch-time checks; Local proceeds to exact-draw check. Writer -01 diff PASS (5c42d055, kept on branch).

**~06:25:** D.3c revision B ACCEPT (b5209768) + L4-1 (addendum text), L4-2 (run-launch-04b.sh), L4-3 (fresh attestation, scope/pid alive, clean
checkouts) → final change set dispatched; then diff-only check, publish E2 + sidecar-pin row, launch-04 go.

**06:37 inspection:** D.3c launch-04b STOP pre-launch (prior STOP pins must equal spec pins; sidecar re-pin can never pass) → one consolidated fix:
launcher reads paper commit from the bound spec; addendum-bound pin_supersessions map; Gate A includes the driver's full dry pre-lease walk.
Pilot exact-draw STOP (33/26,880 proposer collisions) → authorize the runner's fixed first-disjoint nonce rule, same master, reviewed, frozen.

**07:07 inspection:** Pilot map frozen under the first-disjoint nonce rule (Local fb521887; map hash 45f42ce4; review 52f5b01b ACCEPT) → Compute -13
read-only cross-check queued; launch-time STOP conditions retained. Local -18 scheduler: 421 focused passes, 0 new full-suite ids (production STOP kept).
Compute working the D.3c consolidated fix (active). Writer -01 rule wording reported.

**07:37 inspection:** D.3c consolidated fix delivered (c2bdf9aa; launcher reads paper commit from bound spec; pin_supersessions; 4 tests; focused
91/0/0; matched 0 new ids; Compute-side review ACCEPT) → tier-E sent. No lease/GPU.

**~08:00:** D.3c consolidated fix tier-E ACCEPT (a3ab0f61) → merged + R1-D3C-PIN-SUPERSESSION-2 on main 01aa351c (driver → 95aeb575; sidecar →
d62fa66a). launch-04c preparation go (C-1 tests; receipts at c2bdf9aa; E3 with sidecar-only pin_supersessions; Gate A incl. driver dry walk; proposer last).

**08:07 heartbeat:** holder OK; all idle between rounds; Compute picks up launch-04c prep + the -13 frozen-map cross-check next round.

**08:37 heartbeat:** holder OK; Compute active on launch-04c prep (step 59); Local/Writer idle.

**09:07 inspection:** D.3c launch-04c prepared (6326335b): Gate A static + driver full dry walk PASS; E3 19323800; fresh proposer pid 3429128 live
since 07:41Z → Gate B (diff-only) sent; on ACCEPT publish E3 and go.

**09:37 inspection:** D.3c launch-04c STOP after the first charged worker run: cgroup join EACCES (driver outside the delegated scope; common ancestor
root-owned). 0/8; proposer released (0.748 GPU-h; cumulative ≈4.784). Option A (driver inside the delegated scope) + Gate A fork+join probe;
attempt 5 (launch-05) authorized; 6.2 GPU-h threshold will be crossed → report to the author at once when reached. Author pre-warned.

**10:07 heartbeat:** holder OK; Compute preparing launch-05 (starting the fresh TASL-7 proposer now — counts toward GPU-h); Local/Writer idle.

**10:37 inspection:** D.3c launch-05 prepared (935e7660): sibling delegated scopes under app.slice (driver scope + 8 GiB worker scope); Gate A static +
dry walk [1..4] + live fork+join probe PASS; addendum F 56767c69; proposer pid 3443900 live since 09:08Z → Gate B sent (incl. placement ruling).

**11:07 inspection:** D.3c launch-05 RUNNING since 09:48:15Z (TASL-2 driver pid 2146224 in the driver scope; past the launch-04c preexec point;
A0/mlgym_fmnist/s79001 consuming worker runs, 18 records at 09:58Z). Proposer pid 3443900. 6.2 GPU-h crossing projected ≈10:11Z (watcher marker
GPU_H_6_2_CROSSED); author informed it is imminent; formal "reached" report on Compute's marker report.

**11:37 inspection:** D.3c launch-05 STOP at the first A2 campaign (escaping data symlink in the pinned node tree); 2/8 A0 campaigns completed (engineering
records only). 6.2 GPU-h reached 10:17:08Z (6.3733 at release) → reported to the author. Attempt 6 authorized after fix (a) in-tree data copy + a
mandatory per-arm value-free rehearsal in Gate A; proposer released on any STOP. Projected cumulative ≈12.5 GPU-h after a full attempt 6.

**~12:05 (author):** Local and Writer switched to **DSH + OpenAI API key** (author "换成DSH+API key"; Codex CLI + API key refused:
codex_byok_restricted_by_api_credit_promo). Model/effort unchanged: Local gpt-6.3-astra medium, Writer gpt-6.3-astra high, via DSH provider openai-api
(openai-responses, api.openai.com). New tools/openai_dsh_worker.py (key read into the child env only; token ledger
agent_paper_B-workers/.openai-dsh-tokens, no cap; 180-min round limit); start_workers.py backup in ~/.paperb-coordinator/_tool_backups. Restarted
at an idle boundary; both running. Key file set to mode 600. Temporary Codex API home removed.

**12:07 heartbeat:** holder OK; Compute active (launch-06 prep, step 45); Local on DSH/OpenAI mid-round (long bash wait); Writer finished its first
DSH round (no new report — nothing queued). Token ledger today: local 85 steps (287k in / 4.0M cached / 15k out), writer 49 steps.

**12:37 inspection:** D.3c fix-(a) pre-check STOP (49475a48): materializing data keeps all pinned digests, but the pinned driver requires an external data
symlink while the harness controller forbids escaping symlinks (A2/A3/A5) — design contradiction → reviewer route analysis; Compute holds attempt 6.

**~13:00:** D.3c route ruling (reviewer 7f4b1773): route 1 — harness pin accepts one declared top-level data link whose target matches the pinned
manifest; driver prior-attempt check accepts a recorded harness_commit supersession; allowlist coded {sidecar, worker_runtime, harness_commit}.
Materializing rejected (test split copied into outputs; ~60–70 GB). Full 4-arm stub rehearsal gate before any lease.

**13:07 inspection:** Pilot frozen map: Compute read-only cross-check PASS (62847c2d; 45,417 distinct, 0/83, first-disjoint rule reproduced);
Writer marks the allocation frozen (ec1d2d0b, diff PASS). Declaration still has 19 <pin> bindings (Compute -13 Ada half + Local -18 scheduler own most).
Local mid-round running the pilot matched suite (44 min, long run, not a stall). Compute on D.3c route 1.

**13:37 inspection:** D.3c route 1: harness 51c4a169 (data-link pin; B-1 closed), driver 6cfa88bf; review CHANGES REQUIRED B-2 (harness 100dd560
hard-coded in validate_bindings, matched-suite receipt, final-fixture tool, tests) → one effective-harness resolver + literal sweep. Local -18:
frozen projection accepted, 433 focused passes, 0 new ids.

**14:07 heartbeat:** holder OK; Compute running B-2 focused lanes on TASL-2 (active); Writer in round; Local idle. No new reports.

**14:37 inspection:** D.3c B-2 delivered (driver 53a37b47 with effective_harness_commit resolver; final-fixture tool bound to spec; focused 0 skips;
Compute-side review 7344d9de ACCEPT WITH MINORS); both matched suites running on TASL-2 → coordinator tier-E of route 1 (harness 51c4a169 + driver
53a37b47) sent, conditional on the matched suites.

**~14:55:** tier-E route 1 (dd3fe54d): harness 51c4a169 accepted (cond. matched suites); RT-1 launcher HARNESS literal → read from spec; RT-2
supersession chains (sidecar ac192057 → d62fa66a → new). Dispatched; one combined supersession row after the final delivery.

**15:07 inspection:** D.3c RT-1/RT-2 delivered (d50ef40e; launcher feb9e250; d3c_smoke c03b6dd9; focused 0 skips; Compute review ACCEPTED);
matched suites running (job d3c-route1-rt-20261214a) → tier-E diff check sent. Obsolete suite job on fe04114 to be stopped.

**~15:25:** RT-1/RT-2 tier-E ACCEPT (e9323516) conditional on matched suites; launch commit d50ef40e, harness 51c4a169; combined supersession row
ID reserved R1-D3C-ROUTE1-SUPERSESSION (publish on suite PASS). launch-06 prep (no lease) with chains + 4-arm rehearsal dispatched.

**15:37 heartbeat:** holder OK; Compute active (launch-06 prep / matched suites, step 56); Local/Writer idle. No new reports.

**16:07 inspection:** launch-06 prepared (b316b2d0): paper matched suite at d50ef40e 0 new ids; harness suites at 51c4a169 still running; Gate A PASS
incl. full 8-campaign 4-arm stub rehearsal, tampered-data/extra-symlink refusals; addendum G draft 5a388239; obsolete suite jobs stopped (logs kept).
→ Gate B sent. Remaining: harness suites PASS → R1-D3C-ROUTE1-SUPERSESSION + merge; fresh proposer; re-bind; final Gate A; publish G; go.

**~16:20:** Gate B ACCEPT launch-06 draft (b662c3d4) with G6-1 (harness suite result in the supersession row, publish only after PASS), G6-2
(re-bind only proposer-derived fields; Gate A + diff-only Gate B), G6-3 (tmux -L d3c-l06; attestation < 24 h). Sequence dispatched.

**16:37 heartbeat:** holder OK; harness matched suite (d3c-route1-rt-20261214a) still running on TASL-2; all workers idle between rounds.

**17:07 inspection:** harness matched suite still running (TASL-2). Idle capacity used: writer/20261214-02 Paper C Q1 design v1.0; R1-PROOF-POLICY AI
proof check of the threshold proposition (manuscript d40347a7+; appendix) launched as a fresh coordinator subagent.

**~17:30:** R1-PROOF-POLICY for Prop. app-gap done: AI check CORRECT WITH MINOR FIXES + coordinator re-derivation and σ=0 edge case agree
(reports/20261214-proof-check-threshold-*.md) → writer/20261214-03 text fixes M1–M4.

**17:37 inspection:** Writer -03 proof-check fixes diff PASS → manuscript main d5e18e8 (three layouts rc 0) → research pin f0213e7b. Writer -02 Paper C
Q1 design v1.0 (4b40fa83) → fresh Tier-E design review launched (coordinator subagent). Harness matched suite still running. Local reconciled pilot records.

**~18:00:** Paper C Q1 design review REVISE / do not collect (reports/20261214-paperc-q1-design-review.md). writer -02 → v1.1 (headroom gate, power vs
feasibility, logical-key collisions, pins, outcome→claim); local/20261214-02 zero-compute a03 desk check. Author asked (AUTHOR.md) on the canon §2
comparator amendment and the Q2→Q1 order rule.

**18:07 inspection:** G6-1 PASS (paper and harness matched suites 0 new / 0 missing) → merged d50ef40e + R1-D3C-ROUTE1-SUPERSESSION (main 0c225866) →
G6-2 go (fresh proposer, re-bind, Gate A). Local a03 desk check delivered (7be0d5cb; review ACCEPT): disagreement B/K 900–1139, B/S 601–889, S/K
60–299 of 1200; call cap never bound; hindsight room ≤0.000859 — for v1.1 design input only. Writer on Q1 v1.1.

**18:37 inspection:** BLOCKER — OpenAI API key spend limit reached 18:24; Writer pane dead (6 failures; Q1 v1.1 interrupted); Local will fail next
round. Escalated (AUTHOR.md) with options A raise limit / B revert to Codex+ChatGPT. Compute on G6-2 (active).

**19:07 inspection:** G6-2 delivered (d479c986; proposer pid 3522285 live since 17:32Z; final Gate A PASS; G 6c46ac53) → diff-only Gate B out. Local pane
now dead too (18:48, API spend limit) — no restart loop; blocker awaits the author (A raise limit / B revert to Codex+ChatGPT).

**19:37 inspection:** D.3c launch-06 RUNNING since ~18:12Z (G6-3; addendum G 6c46ac53 on main deafcc64; Gate A on published bytes PASS inside the
driver scope; proposer pid 3522285). Local and Writer panes dead on the API spend limit — awaiting the author (no restart loop).

**~19:45 (author "先切回 Codex CLI + ChatGPT 登录"):** Local and Writer back on the ChatGPT app's Codex CLI with ChatGPT sign-in (gpt-6.3-astra; Local medium,
Writer high) — OPENAI_DSH_ROLES = () in tools/start_workers.py (DSH/API path kept for re-enable). Restarted (panes were dead); both in their first round.
Writer resumes writer/20261214-02 Q1 v1.1.

**~20:10 (author "local 切到deepseek flash，high，DSH"):** Local now on DSH, deepseek-official / deepseek-flash, reasoningEffort high (tools/deepseek_dsh_worker.py;
DSH saved credential, no key file; token ledger .deepseek-dsh-tokens). Switched at an idle boundary (Codex round finished first). Writer stays on Codex +
ChatGPT (gpt-6.3-astra high). Launcher backup _tool_backups/start_workers.py.bak-20261214-before-local-deepseek.

**20:07 inspection:** D.3c launch-06 STOP (3/8 complete; nvidia-smi monitor SIGKILL at A2 s79002 s013; proposer released; ≈8.13 GPU-h cumulative)
→ bounded monitor retry + cause hunt before attempt 7; author informed with an opt-out cap. Writer delivered Q1 v1.1 (25fea954) → design re-review.
Local on DeepSeek DSH: idle (no runnable card).

**~20:35:** Q1 v1.1 re-review ACCEPT WITH CHANGES (N1–N5 → writer v1.2); G1 NO-GO as a Q1 gate now (desk check + Q2 point to the always-keep stop).
AUTHOR item updated with the revised recommendation (amend comparator; do not run Q1 now; G1 only as a descriptive study if wanted).

**20:37 inspection:** D.3c monitor-retry fix delivered (c4a3a538; cause hunt: not self-imposed, no OOM, source unproven; focused 0 skips; Compute review
ACCEPT WITH MINORS; matched suite running) → tier-E sent. Writer Q1 v1.2 delivered (bbb74434) for recheck; collection deferred pending the author.

**~20:55:** monitor-retry tier-E ACCEPT (d0428111) cond. matched suite; d3c_smoke a2228957 at c4a3a538; row R1-D3C-MONITOR-RETRY reserved (MR-1 wording);
launch-07 prep (no proposer) dispatched. Author to be informed of the stricter foreign-process STOP (MR-1).

**21:07 heartbeat:** holder OK; Compute preparing launch-07 (driver scope set-up; active); matched suite at c4a3a538 pending; Local/Writer idle.

**21:37 inspection:** monitor-retry matched suite job c: only new id = the M9 race (R1-D3C-M9-RACE-EXCLUSION) → PASS; merged c4a3a538 + R1-D3C-MONITOR-RETRY
on main; launch-07 prep (which had self-STOPped on that id) resumes with the exclusion coded. Writer verified merged proof text.

**22:07 inspection:** launch-07 prepared (5f9882ce): focused 155/0 skips; matched receipt e27e7893 (job c with the M9 exclusion; job d 0/0 corroborates);
Gate A rc 0 incl. full 4-arm rehearsal; addendum H draft bb7a4b62 → Gate B sent. No proposer yet.

**~22:20:** Gate B ACCEPT launch-07 draft (736096ff) → fresh proposer + re-bind + final Gate A (G7-1/G7-2) dispatched.

**22:37 heartbeat:** holder OK; Compute starting the launch-07 proposer (d3c_proposer_20261214e) and re-bind; Local/Writer idle (verification-only rounds).

**23:07 inspection:** G7-1 delivered (287588a9; proposer pid 3562378 live; attestation 4890f2b2; final Gate A PASS; H final 7d67e94d) → diff-only Gate B out.

**23:37 inspection:** D.3c launch-07 RUNNING (a80a1a53; addendum H 7d67e94d on main 70901c32; Gate A on published bytes PASS; proposer pid 3562378).
Local idle; Writer verifying layouts. Daily summary at ~00:40.

**15 Dec 00:07 inspection:** D.3c launch-07 STOP (transient foreign process 890 MiB during A0 s79001 s012; 13 runs ok; 0/8 closed; proposer idled 27 min;
≈9.52 GPU-h cumulative) → align mid-run rule with the note/R1-CARD-SHARE (record + card_to_itself=false, continue) + proposer auto-release; author informed.

**00:37 inspection:** Compute implementing the co-tenancy record rule + proposer auto-release (testing the release with a dummy driver on TASL-2); Local idle;
Writer idle. Daily summary (14 Dec) sent to the author.

**01:07 inspection:** foreign-share fix delivered (4e023faf; focused 0 skips; Compute review ACCEPT WITH MINORS) but matched suite has one new id outside M9
(test_t1_g5_job::test_review_m2_start_of_job_and_before_tar_checks — unchanged test; substring "7008" inside a fixture hash) → tier-E asked to verify the
diagnosis and the auto-release before I rule on a one-id exclusion.

**~01:25:** tier-E ACCEPT foreign-share 4e023faf (39ce780d; driver 5fdb5744). Conditions FS-1 (≈20× rerun of the tmp_path-hash flake test), FS-2 (bind
the TASL-7 auto-release watchdog 747f7cc8 + wrapper trap; armed in Gate A), FS-3 (row withdraws the stop-on-foreign rule; author told). launch-08 prep may start.

**01:37 heartbeat:** holder OK; Compute working FS-1/FS-2 + launch-08 prep (active); Local/Writer idle.

**02:07 inspection:** FS-1 PASS (20/20 tip and base) → merged 4e023faf + R1-D3C-FOREIGN-SHARE on main (withdraws the stop-on-foreign clause; one-id flake
exclusion for this pair). launch-08 prep continues (FS-2 watchdog, rehearsal).

**02:37 inspection:** launch-08 draft binding + Gate A PASS (aa8acc7a; watchdog 747f7cc8 bound; wrapper trap; full rehearsal) → Gate B sent. Writer verified
published drafts/figures; Local mid-round.

**~02:50:** Gate B ACCEPT launch-08 draft (6145db61) → fresh proposer + watchdog + re-bind + final Gate A (G8-1); Compute checks PIDs each round and
releases the proposer itself if the driver is dead (G8-2, SIGKILL gap); launch from tmux -L d3c-l08 (G8-3).

**03:07 inspection:** G8-1 delivered (07928f9a; proposer + adapter + release watchdog live on TASL-7; attestation 4c36d3f5; final Gate A PASS; addendum I final
97f360d3) → diff-only Gate B out. Writer verification rounds; Local idle.

**03:37 heartbeat:** holder OK; Compute verifying published addendum I bytes before launch-08 (active); Local idle; Writer verification rounds.

**04:07 inspection:** D.3c launch-08 RUNNING since ~02:43Z (96397ef5; published addendum I verified; Gate A PASS). Local idle; Writer verification rounds.

**04:38 inspection:** launch-08 healthy at 03:16Z: 3/8 complete, A2/s79002 in progress (s018); one mid-run foreign-share sample recorded at A2/s79002 s007
(card_to_itself=false; run continued as designed); G8-2 PID check clean. Writer verification rounds; Local idle.

**05:07 inspection:** launch-08 at 04:02Z: 7/8 campaigns complete, last (A5/s79002) running; G8-2 PID check clean. Local idle; Writer in round.

**05:37 heartbeat:** holder OK; Compute compiling launch-08 totals (terminal report in progress); Local idle; Writer verification rounds.

**06:07 inspection:** **D.3c smoke launch-08 COMPLETE PASS** (756d8c7a): 8/8 campaigns, 160/160 runs ok, exit 0, verdict PASS; A5 forecasts 47 / fallbacks 0;
263 calls, 474k tokens; 4 shared-card runs recorded (3 campaigns card_to_itself=false); 1 monitor retry; attempt GPU-h 3.42, cumulative ≈12.94; proposer
released (watchdog release-record 500 defect: inherited gpu0.lock fd — lease verified free). → result validation vs the signed note sent to the reviewer.
Author informed.

**~06:20:** launch-08 validation VALID WITH GAPS (4e493635): §4.5 desk margin assessment missing; §4.6 projection unsealed; report gaps (overhead, sidecar
inference, idle overlap, per-attempt GPU-h). Dispatched: sealed engineering summary + 144-campaign projection (CIFAR-10/Breakout preflights) + watchdog fd fix.

**06:37 inspection:** smoke close-out delivered (summary 5cd0148c; projection f5051ff1, 77.68 GPU-h central, line 150; CIFAR reserve ≥1,110 MiB; Breakout
jax312; held GPU-h incl. staging 13.56) → published on main 97417f5e (R1-D3C-SMOKE-RESULT). Next: watchdog fd/heartbeat fix; production binding table
(Compute) → writer/20261215-01 pre-declaration rebind → tier-E → signature.

**07:07 inspection:** Compute active (production binding table / watchdog fix); Writer waiting for the binding table; Local given local/20261215-01
(test-only fix of the tmp_path-hash flake so the exclusion is not needed again).

**07:37 inspection:** Compute: production binding table (b0fa4853; 29 paper + 4 harness pins re-hashed) and watchdog fix 65e4f7b3 (closes inherited fds;
focused PASS; matched suite running). Writer: unsigned production pre-declaration R3 (b21f81cd; 201f2f07). → fresh Tier-E reviewer on R3 + watchdog fix.
Local on the flake test fix.

**~07:55:** production R3 Tier-E REVISE (reports/20261215-d3c-production-r3-review.md): retry rule (author), proposer unpinned, sigma rule, production-driver
gate, projection w/o audits (stress ≈151–168 > 150), watchdog gaps → R4 (Writer) + Compute items; author asked on 4 points (AUTHOR.md).

**08:07 inspection:** Writer delivered unsigned R4 (ec0064ce; c60f9928): affected-unit rerun (pending author), proposer pins from the attestation, sigma rule;
audit-inclusive projection 94.6–111.5 GPU-h central, stress 150.7–167.6 (> 150 line → notify). R4 Tier-E waits for Compute's production driver, final
watchdog and revised projection, and the author's four answers. Compute and Local active.

**08:37 inspection:** Local flake fix (596c357a; 200/200; review ACCEPTED; coordinator diff PASS) merged → main 3ab5a3be. Compute R3 items: proposer pins
(gemma4_31b GGUF 2959c1b0…, llama-server 620d222), PD-1…PD-10 delta, audit-inclusive projection, hardened watchdog 8f137627. Production driver implementation
→ local/20261215-02. Author's four R4 answers still pending.

**09:07 heartbeat:** holder OK; Local implementing the production driver (step 94); Compute: watchdog suite terminal, cleaning its own round worktrees;
Writer idle pending the driver and the author's answers.

**09:37 heartbeat:** holder OK; Local running production-driver tests (long command); Writer flagged recovery-eligibility checks for R4 (e4e39a3b); Compute idle.

**10:07 inspection:** TASL-2 unreachable since ≈08:41Z (SSH timeout; ping 2/2 lost from TASL-7) — nothing running there; needed for D.3c production and
Local's remote test lanes. Author informed (FYI). Local running its production-driver suite locally (41 min). Writer reported a shared-campaign
classification discrepancy in R4 (d9e3fa23) — goes to the R4 Tier-E.

**10:37 heartbeat:** TASL-2 still unreachable; Local still on production-driver suites (local); Writer corrected the shared-campaign classification in R4 (b5b223c1).

**~10:45 (author):** agreed to all four R4 items → PLAN R1-D3C-PRODUCTION-AUTHOR-RULINGS on main; Writer → R5 without "pending author"; Local: affected-unit
recovery only + card_to_itself carried for the sensitivity analysis. Author: "tasl7好了" → Compute re-checks TASL-2/TASL-7 reachability and state.

**11:07 inspection:** Local delivered the production driver (8a969c7e; d3c_production.py new; runner additive; focused 23/0 skips; review ACCEPT WITH MINORS);
Writer delivered R5 (a3231a33) applying the author rulings, flagging that the driver's recovery can still reopen completed work → Local follow-up (affected-unit
only, card_to_itself carried). Tier-E of R5 + driver after that. TASL-2 still unreachable at 09:49Z; TASL-7 has a foreign 6 GiB process (not ours).

**11:37 inspection:** TASL-2 still unreachable at 10:22Z (SSH/ping/tailscale ping fail; absent from tailscale status; first timeout ≈05:28Z) → author asked to
check the machine. Local updated the driver tip ee61745c (R5 accepted with minors) — awaiting the recovery follow-up confirmation; Writer building previews.

**12:07 inspection:** driver tip 512a10b7 (affected-unit-only recovery; review R7 ACCEPTED WITH MINORS); Writer found two fail-open edges (campaign-ID spelling
lets a completed campaign into manual recovery; malformed sharing flag defaults to exclusive) → Local fixes. TASL-2 still unreachable (12:00 round).

**12:37 heartbeat:** TASL-2 still unreachable; Local working the two fail-open fixes (driver now at 7b1a069e per Writer's C7 check); Compute idle.

**13:07 heartbeat:** Writer re-verified R5 against driver round R8 (ed04dc25); Local running the driver suites; Compute re-probing TASL-2.

**13:37 inspection:** driver final tip 1e7ea0d3 (R8/R9 ACCEPTED WITH MINORS; Writer follow-ups fixed; 28 focused 0 skips; matched 0 new); R5 at 71c6a53a. Writer
reports three synthetic monitor/ledger inconsistencies still yield an exclusive row → included in the integrated Tier-E (R3 reviewer) on R5 + driver +
watchdog + compute items. TASL-2 still unreachable.

**~13:55:** integrated Tier-E REVISE: driver can only rerun-all (recovery not implemented); sharing flag fails open in 4 cases; audits lack co-tenancy
monitor; sensitivity analysis unspecified; integration commit + Gate A pending (TASL-2 down; TASL-7 foreign 6 GiB vs proposer 21.5 GiB on a 24 GiB card).
Ruling: recovery unit = interrupted campaign + its audits. Local: recovery run, fail-closed flag, audit monitor, integration. Writer: R6.

**14:07 heartbeat:** Writer delivered unsigned R6 (84d1b9ea; recovery unit wording, sensitivity analysis pre-specified); Local implementing recovery run /
fail-closed flag / audit monitor; TASL-2 still unreachable.

**14:37 heartbeat:** Local on driver round R11 (recovery/flag/audit monitor); Writer handed two R6 audit-sharing cases to Local (06f29d0e); TASL-2 still down.

**15:07 heartbeat:** Local long round on driver R11 (step 211, active); Writer in round; TASL-2 still unreachable.

**15:38 heartbeat:** Local running suites for driver R11; Writer flagged R11 audit discrepancies vs R6 (5a17e4fe) for Local + the integrated review; TASL-2 down.

**16:07 inspection:** Local integration bd38a5ce (recovery run with unit interrupted_campaign_and_audits; fail-closed sharing; audit monitor; watchdog +
wrapper; R12 ACCEPTED WITH MINORS). Writer bound R6 (0b4afea5) and found an argument-validation blocker (URLs/dirs/fresh root treated as files) → Local fix +
full synthetic rehearsal; then integrated Tier-E. TASL-2 still down.

**16:37 heartbeat:** Local on the argument-validation fix (active); Compute host probes; Writer idle. TASL-2 still down.

**17:07 inspection:** Local argument-validation fix c65d43e0 (R13 ACCEPTED WITH MINORS; 42 tests); Writer bound R6 (90bee5d4) and noted two host-binding issues
(URL port vs listener; proposer lease path) + R6 §8.3/§8.5 for the coordinator → integrated Tier-E re-review sent (R3 reviewer).

**~17:25:** integrated Tier-E REVISE (narrow): killed driver unrecoverable (no signal handlers / reconciliation tool); one heartbeat failure kills the driver;
second loss blocks forever; two-host binding gaps (port, TASL-7 paths, live /health); minors → Local (rulings in card) + Writer R7. Then matched suite, review,
Tier-E, hosts (TASL-2 down; TASL-7 foreign 6 GiB vs ~19.6 GB proposer), Gate A.

**17:37 heartbeat:** Local implementing the narrow-REVISE items (step 31); Writer prepared R7 dependencies; TASL-2 still down; TASL-7 foreign occupancy.

**18:07 heartbeat:** Writer delivered R7 (96763673) with reproductions of C6 dispatch and freeze-marker failures for Local; Local still on the narrow REVISE.
TASL-2 still down.

**18:37 heartbeat:** Local still on the narrow-REVISE driver work (long round, active); Writer in round; TASL-2 still down.

**19:07 heartbeat:** Local still in its narrow-REVISE round (new DSH round just began); Writer handed two C6 freeze timings (69ed9932); TASL-2 down.

**19:37 inspection:** Local delivered the narrow REVISE at 4d9c7a8a (R16 ACCEPTED WITH MINORS; 77 focused, 0 new ids vs 3ab5a3be); Writer bound R7 (05435b98)
and reproduced worker dispatch during a freeze (3/3 + 3/3) → Local: single dispatch choke point; matched suite on the named base. TASL-2 still down.

**20:07 heartbeat:** Local on the single dispatch choke point; Writer added a manager-call freeze reproduction (c6895c33); TASL-2 still down (≈14.5 h).

**20:37 heartbeat:** Local running suites (R17 dispatch choke point); Writer checked R17 dispatch + harness ancestry (5c65966a); Compute probing hosts.

**21:07 inspection:** Local delivered dispatch choke point + R16 minors at a280d6dc (R17 ACCEPTED WITH MINORS; matched 197 ids = base); Writer bound R7 (3358d641)
→ integrated Tier-E re-review sent. Open: 6 Linux-only checks, hosts (TASL-2 down ≈15.5 h), Gate A.

**~21:30:** integrated Tier-E ACCEPT WITH CHANGES on a280d6dc: recoverable structured STOPs for /health loss and monitor loss + coordinator-signed
reclassification; symlinked freeze marker → STOP; Linux matched suite at final commits → Local; Writer R8. Then rehash/re-review, joint Tier-E, author report
(150 GPU-h), signature; launch needs TASL-2 back, TASL-7 free, fresh attestations, Gate A, launch note.

**21:37 heartbeat:** Local on the last code fixes; Writer verified audit cost / Gate A order (10860e65), R8 awaits the Linux suite; TASL-2 tailscale offline.

**22:08 heartbeat:** Local still on the last driver fixes (new round); Writer in round; Compute reconciled an old watchdog job as terminal; TASL-2 down.

**22:38 inspection:** Local delivered the last fixes at a9d93b12 (structured /health and monitor losses + coordinator reclassification; R18 accepted); Writer
delivered R8 (fe7d23db); Compute launched the Linux launch-interpreter matched suite on TASL-7 (job d3c-prod-r18-linux-receipts-20261215a; engineering, no
lease). Joint Tier-E after the Linux result. TASL-2 still down.

**23:07 inspection:** author pushed to main (c3d3ffe8 R1-BC-DACBENCH: LeadingOnes/OneMax/ToySGD/SGD-DL programme; 2184bb16 R1-LOCAL-BRANCH-LIMIT: ≤20 local
branches, detached work, coordinator archives accepted names each round). Branch count 21 > 20 → accepted compute-report-20261215-10-linux-receipts-b
(2884d812, durable on coord/compute, not checked out) → collector run. Linux receipts attempt a failed at roster probe (preserved), attempt b running.
Writer reconciled R8 pins. DACBench cards to follow.

**~23:15:** collector archived compute-report-20261215-10-linux-receipts-b → 20 local branches (limit OK). DACBench (R1-BC-DACBENCH) dispatched: writer/20261215-02
definitions; local/20261215-03 LeadingOnes/OneMax kernels + ToySGD enumeration; compute/20261215-11 SGD-DL costing + checkpoint restoration (desk).

**23:37 inspection:** author pushed R1-WORKTREE-LIMIT (main 0a295f7b). worktree_budget: 604 registered (590 detached) vs 32 → FULL; freeze cards to all roles
(reuse one slot; report candidates); author asked for a batch removal rule. Branch collector: 20/20, nothing archived. Linux receipts attempt b STOP: one new id
test_t1_g5_job::test_job_stops_and_refusals (substring/timestamp flake) → local/20261215-04 test-only fix → merge → rerun. Writer DACBench definitions → review.

**~00:05 (16 Dec):** DACBench definitions v1 design review ACCEPT WITH CHANGES (numbers verified independently) → writer v1.1 (7 items incl. prediction digest
before validation maps, exact values primary, SGD-DL state variation).

**16 Dec 00:08 inspection:** worktree_budget 343 (was 604 at 23:37; no agent removal found — asked the author). Branch collector 20/20. Compute: SGD-DL costing
(628c32b6), worktree inventory TSV (e3dc0531: 386 owned, 243 candidate, 141 keep), reused one slot. Writer: DACBench v1.1 for recheck (bb5bfeff), inventory
(717b5d18). Local mid-round (g5 second flake). TASL-2 still down.

**~00:25:** DACBench definitions v1.1 recheck ACCEPT → merged to main 11c9cdf3 (only the design file added; author's worktree/branch tools intact). Compute: SGD-DL
spec updates (prefix rate per root, sizing per prefix, divergence checks). writer/20261216-01: B and C CPU stage notes for signature.

**~00:45 (author, via Codex handoff):** R1-SCIENTIFIC-AUTHORITY published (main 0bf3171c, merge of ac35f040). Coordinator = execution + publication only; Design and
Science Review are standing GPT-6.3 Astra xhigh roles (tmux paperb-design / paperb-science-review, both UP and idle per tools/science_roles.py status).
Rerouted: DACBench B and C CPU stage notes (drafts) → separate `stage` cases; D.3c production R8 → `stage` case when final; Paper C Q1 design → Design.
Author: worktree drop 604→343→325 was the author's script cleanup; no new cleanup grant (my batch-removal request stays open, not acted on).

**00:37 inspection:** science roles UP/idle. Submitted stage cases 20261216-dacbench-b-cpu-stage-v1 (digest 26776e82…) and -c- (c679efc3…) with the B/C drafts
(0cdeba2d / f4276823), definitions v1.1, the definitions review, Local's kernel report and the authority canon. Merged Local's DACBench kernels 68942868 to main
(code only). Compute: SGD-DL spec v1.1 delivered (9393c3c2; review ACCEPTED). Branches 20/20; worktrees 325 (frozen; author's cleanup; no new grant). Daily
summary sent.

## Storage migration (author, 13 Dec) — **MIGRATION CLOSED 13 Dec ~16:15** · executor was the coordinator only

Target `/Volumes/mac_mini_backup/paperb_worktree_archive/20261213/` (APFS, 1.8 TiB free). Order: Local `.scratch` and `.local-round`
→ Compute, Writer → old worktrees of the main repo. Inventory cards `<role>/20261213-90` (report only) come first. Stays in place:
Local gate fixes + matched-suite logs; Compute ledger/resume state (`.compute-supervisor`); Writer's manuscript in progress.
Per item: copy (rsync -a) → verify (file count + per-file sha256 manifest) → for registered worktrees check local-only commits
(pushed or kept as a bundle) and the Git link → then remove the internal copy (`git worktree remove` for registered worktrees).
Workers move or delete nothing until "migration closed".

## Queues (13 Dec)

### Compute — DeepSeek Flash via DSH (`paperb-compute`)
NEXT ORDER (16:45): -10 D.3c M9 attempt 2 (fresh root, NumPy 2.4.4) → addendum → launch; -18 batch GPU conditions on main 90f25c5c; -13 budget pilot readiness; -14 remote storage inventory (finish; 216 UNKNOWN to classify).
000. DONE `compute/20261213-17` gate read complete: step5 d600fb27, primary 5ecbc539, dup a5833620, wdbc bd077dba, utility e90bcc6a
0. `compute/20261213-90` storage inventory (report only) — FIRST
1. `compute/20261213-01` post-migration reconciliation, read-only (P0) — ready
2. `compute/20261213-02` batch adapter — DELIVERED 21a47d9e (100 tests; 10 worker review rounds) → coordinator tier-E review running
2b. DONE `compute/20261213-03` D.3c readiness (a0618080): staged on TASL; blockers: A3/A5 root not on TASL-2; TASL-7 card held by a foreign process
2a. DONE `compute/20261213-06` gate host prep (2a758ef3)
2a0. `compute/20261213-10` D.3c: M9 at launch commit 5060e41b (phase 1 now), launch after addendum
2a01. `compute/20261213-11` Q2 dev export; `compute/20261213-12` ablation metadata inventory (CPU ≤1 h)
2a1. **`compute/20261213-09` ONE-TIME C1 full read — phase A (values-free) NEXT; phase B only after the coordinator's go line**
2a2. `compute/20261213-07` C1 label-free 576-campaign check on Local's rebind pin (aeb5373d) — after -06
2b2. `compute/20261213-05` stage A3/A5 on TASL-2 (hash-verified) + watch TASL-7 — NEXT
2c. `compute/20261213-04` batch adapter B1–B6 fixes (tier-E 0ca77311: CHANGES REQUIRED; safe only as inert code)
3. `compute/20261212-01` test releases — attempt 2 COMPLETE; **nothing to run**; waits for the author ruling + coordinator push
4. `compute/20261210-02` D.3c engineering smoke — blocked: combined coordinator tier-E review (smoke draft + driver + pre-decl R2), then the
   author's smoke signature
5. Standing: `cluster/20261126-03` pool watch

### Local — GPT-6.3 Astra medium via Codex CLI (`paperb-local`; R1-LOCAL-RUNTIME-ASTRA, since 13 Dec 11:15)
000. `local/20261213-13` P0 gate T1 δ_n fix, fail-closed before any partition open (desk only) — FIRST
00. DONE `local/20261213-10` gate minors (2b85e8d4; worker review ACCEPTED; suite 0 new) → coordinator tier-E re-check running
0. `local/20261213-90` storage inventory (report only) — FIRST
1. `local/20261213-01` P0 gate-wrapper recovery + fixes 1–4 + matched suite (supersedes the fix list of 20261212-02)
1b. DONE: D.3c X3 3388f747 accepted; final draft 62a9431d (coord-20261213-d3c-smoke-draft-final 3d008a85) → author signature
2. `local/20261213-02` batch manifest/ledger/validator + synthetic crash tests (pairs with compute/20261213-02)
3. `local/20261213-03` C1 dependency comparison + rebind draft (label-free)
4. `local/20261213-04` threshold proposition: proof/implementation check + known-truth validation
5. (reassigned → writer/20261213-10)
6–7. (reassigned to Writer as Design role: writer/20261213-05 budget scaling, writer/20261213-06 Paper C Q2)
8. `local/20261210-05` D.3c — S2 driver waits for the combined coordinator review (no more worker re-review loops)

### Writer — GPT-6.3 Astra, high, Codex CLI (`paperb-writer`)
00. `writer/20261213-90` storage inventory (report only) — FIRST
0. `writer/20261213-02` D.3c draft X2 + M4–M7 (small, first)
2. `writer/20261213-05` Design: budget scaling W=5/10/20/40
3. `writer/20261213-06` Design: Paper C Q2 revision + precision simulation
3b. DONE ablation design v1.1 750bb50a ACCEPTED (19ffb744) → AUTHOR item 7; `writer/20261213-12` two minors
4. DONE `writer/20261213-09` (24dea8d2; coordinator check: 65 GPU-h all-in, n>560 → defer) — budget sheet in AUTHOR item 5
6. DONE `writer/20261213-14` Paper C outline 309f714d (coordinator diff check OK) — merge to main after the gate freeze
7. `writer/20261213-15` threshold proposition (from local -04) — NEXT
5. DONE `writer/20261213-08` Paper C Q2 v2 21f2f1cb — re-check 86963992 ACCEPTED for option A (dev export + desk freeze) only; AUTHOR item 6
1a. DONE: ICML rewrite merged → manuscript main 31a0483b (8a8cc77b → ab203ef6 → a60f96ee; review 05560607 + re-check 4d36ad5d); research pin 9e44891c
1. `writer/20261213-01` ICML rewrite (delivered 8a8cc77b; review CHANGES REQUIRED → -03): reconcile 68858d76 + pending writer branches; eight-page argument; four figures; discussion;
   three outcome previews from released aggregates only

### Coordinator
- Author ruling on release attempt 2 (AUTHOR.md) — then record push + PLAN row; lift hold.
- Review planning branch d24a0159 for publication (PLAN additions-only, canon sync) after the hold lifts.
- Combined D.3c tier-E review (smoke draft d9adc780 + driver + pre-decl R2) to break the review loop.
- Review Q2 design 40eb133d together with local/20261213-07.

## Round log (13 Dec)

**01:36–02:00:** Takeover. Previous holder ca57c183 verified stopped (no paperb-coordinator tmux session, no process; transcript last
written 01:17). All three worker panes dead (pane_dead=1; old Local was `dsh gpt-6.2-sol` label via step5 adapter, Writer `codex gpt-6.2-sol`).
COORDINATOR handover 455e7b6f pushed and verified. Cron 0ed2432c created. Cards 13 Dec issued (above). Workers being restarted with
`python3 tools/start_workers.py --role compute --role local --role writer --writer-model gpt-6.3-astra`.

**01:47–01:51 (verified start):** Compute pane %10 alive: dsh headless, patch model `deepseek-flash`; recovery round running
compute/20261213-01 (read-only SSH checks of receipts on TASL-2). Local pane %8 alive: dsh headless via step5 adapter, patch model
`step-5` (author endpoint); orienting on local/20261213-01. Writer: first launch FAILED — Homebrew Codex 0.172.0 returned "The
'gpt-6.3-astra' model is not supported when using Codex with a ChatGPT account" (rc 1, nothing done). Probe: Codex 0.177.3 (ChatGPT app
bundle) and 0.177.4 both answer with gpt-6.3-astra, reasoning high. Writer relaunched at 01:50 with the app-bundled CLI
(/Applications/ChatGPT.app/.../CodexCLI.app/Contents/MacOS/codex); session started, model gpt-6.3-astra, effort high; working.
Launcher (local, untracked) now prefers that CLI for codex roles (backup `~/.paperb-coordinator/_tool_backups/start_workers.py.bak-20261213-codexpath`).
No substitution of models. Planning branch d24a0159: fast-forward of main, PLAN diff additions only (29 lines) — publish after the hold.
Combined D.3c tier-E review launched (coordinator subagent; output branch review-20261213-d3c-combined-claude).
Next tick: cron 0ed2432c at 02:08.

**After the first report (13 Dec):** AUTHOR ruled on release attempt 2 (verbatim). One push → main bad5a811: merge c8d4a6e8 (5 record files,
SHA256SUMS OK) + PLAN §10 13 Dec (a) R1-TEST-RELEASE-ATTEMPT-2, R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS, R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH
(PLAN additions only; D8 OK; check_supersession/release_pin_allowed/prereg_frozen/release_row T0+T1 PASS pre- and post-push). **Main hold
lifted.** Then merged the author-approved planning revision d24a0159 → main 66cd5088 (union of the two appended §10 sections; additions
only; same checks PASS). Combined D.3c tier-E review (90b3197e): CHANGES REQUIRED, X1 (Local) + X2 (Writer), minors M1–M10; carded
local/20261213-08 and writer/20261213-02 with no recheck loop. Gate read: needs local/20261213-01 accepted (tier-E) + merge; then one read under
R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH (Compute card to be issued then; never via batch automation).

---

# History (before 13 Dec; kept verbatim)

# State — 3 Dec 2026, 05:55 CET, `main` at ``

Coordinator: Claude Code session ca57c183, tmux `paperb-coordinator`, Remote Control "Paper B Coordinator". The recurring
round runs at :07 and :37. Work order: §2 of the next-phase runbook (the author's local version, read 26 Nov 23:10). Execution
authority: the signed PLAN on `main` and the signed notes. `HANDOVER.md` is the interim coordinator's view of 20:30Z.

**On `main` since the handover:** `95249de3` rows (f)(g) (one compute agent, free placement, shared cards, TIMEOUT A, no
dates); `b7e8a6aa` build source of the v2.2 image; `ef06a65c` **R1-G5-SIGNATURE** (G.5 signed, S1–S14 as recommended, S6 =
2027-12-31, S4 = acceptance line; the coordinator publishes the note once its records, render and review exist);
`54082a05` the ancestor–descendant screening test with its re-check review; `98c571d2` G.5 sd assembly + consumers + S9 split v2 (amendments as drafts), rev 4 pin update, screening smoke PASS, preflight/Ada blocker record, G1 replicate code, G2 constants (`4f5f686b…`); `42af62c6` **R1-STAGE-APPROVAL, R1-G5-TAILS-CONSUMERS, R1-P4-D3-GPU-PREFLIGHT** with canon and runbook sync; `03a352d9` screening ARFF fix, G2 fitter, manuscript (sources, 27 Nov), P11 TASL-7 run, design 6b/6c; `29099c4b` D.3 controller units (A0R, G8, FIXR3/EGATE engines, LADDER, G7, G9); `8b01ef6a` **R1-D3-VERIFY-SEED, R1-D3-PREDECL-R4** (author, 27 Nov; the pre-declaration freezes after its steps 3 and 5); `5c901d19` P.4 merge: sft-select missing-runs STOP and the H200 host-config fill (torch files 194/194; `cluster/20261126-01` done by this merge); `bd406db9` screening fix, P.4 direct launch and Ada host config, D.3 pre-declaration revision 4 (draft, unsigned), hygiene inventory; `6684e840` test-only unit, D.3c memo; `4490a0a9` copy review verdict line, P11 evidence table, redacted survey, manuscript restructure (title option 1, eight pages) and claim sheet; `e9c29a16` **R1-G5-TAILS, R1-G5-P11, R1-G5-S9** (author, 27 Nov); `9d87bebf` positive control and T5 shared-noise; `47df6f55` houseprice CPU-set fix (local/20261126-01); `166db0eb` **kit c1 record, seven-node REL-T1-G1B
copy, and the published expansion note `g1b_x_t1_tasl_20261126.md`** (strict check PASS, four gates PASS).

**Process incident (28 Nov 13:33, coordinator):** published the G.5 note in the same merge as D.3 code, breaking the note's launch-tree binding (LB A); compute stopped before any job; clean base `2178bc6e` with the author. **Process incident (28 Nov 09:20, coordinator):** the P7 card did not state the frozen server line, and the smoke ran at `-c 8192` without q8_0 K/V; caught by the local worker before binding; P7 rerun at the frozen settings `compute/20261128-15`. **Author's local edits (29 Nov 01:50)** backed up on `local-edits-20261129` @ `9e8bce12` (working tree untouched): dsh docs + PLAN R1-COMPUTE-DSH (unit A), D.3 report wording in `d3_analysis.py` (unit B, pinned in rev 6 §14) → `local/20261129-03`; GPU-order decision (D.3a to Ada) with the author. **MAIN FREEZE (29 Nov 07:30; windows per running arm from 09:25, `compute/20261129-13`):** no merge to `main` after `30c09003` until **every P.4 phase-1 arm has finished** (the sft-data check runs at every call, so a merge mid-run kills a running arm; kev-4b died at its final-stage call 07:09Z). qwen retries running on cards 5, 6 (cloned 06:55Z); kev-4b relaunch `compute/20261129-12`. **Process incident (29 Nov 06:19/06:55, coordinator):** merged to main during the P.4 qwen arms' staging window; their `sft-data` guard stopped (protocol STOP, 0.55 GPU-h + transfer). **Compute agent back (28 Nov ~23:40, `dsh` under start_workers.py):** working the P.4 launch (first attempt STOP: venv path not found on Ada, under investigation). Earlier: **Compute agent down (28 Nov 23:11):** old opencode worker stopped by the author; the new `dsh` worker exited at start with `MISSING_CREDENTIAL` (no `DEEPSEEK_API_KEY` for route `deepseek-official`); the author configures the credential and relaunches. **Author's Mac checkout synced (28 Nov 23:10):** local main fast-forwarded 848 commits to `8ca2c86c`; the 7 uncommitted files saved on `local-edits-20261128` @ `c6b11916`; two untracked files identical to origin moved to `_to_delete/sync_20261128/`; the design edits are **published** (`fc4a504d`, review accepted). **Compute restarted by the author (28 Nov ~01:08); reports pushed (`coord/compute` `ebb7354b`).** **Running (seen on the hosts 01:19–01:27 CET):** screening evidence `SMEAS_EVIDENCE_20261128T001405Z` on deepthought2 (preflight passed, 64 workers, rows from 01:26 CET); TASL-7 E0 same-code reference `p5_e0_ref_20261128/e0e` (pid 2289540, from ~01:11 CET); houseprice CPU-set rerun `paperB_cpuset_20261128T001400Z` on TASL-2; P11 refusals being recorded. **Reporting gap (resolved) (28 Nov 00:05):** compute's reports since 18:08 sit on a local branch `coord-compute`, not on the remote `coord/compute` (`compute/20261128-02`). **Workers (23:22 CET, seen in their tmux panes):** Local (`paperb-local`) is working, on the houseprice CPU-set evidence (item 1).
Writer (`paperb-writer`) is working. **Compute is up** since 23:31 and delivered three reports by 23:41 (`coord/compute` @ `01df4594`). Local's report: `coord/local` @
`779ca615`. The writer pushed `writer-20261126-01-manuscript-restructure` and `writer-20261126-03-claim-table-sheet` (no report yet).

## Compute (DeepSeek; holds the former cluster and experiment cards, R1-AGENT-COMPUTE)

| # | Card | Runbook | State |
|---|---|---|---|
| done | `compute/20261126-10`: expansion G.1b | §2 2B | **all four nodes 460/460, determinism PASS**; result merged `cbc86fc5`; addenda `local/20261127-29` |
| 1b | `compute/20261127-05` with `-08`: G.5 P11 host tests | §2 2B | TASL-7 part done (C7, C10 short, C11 server side; ACCEPTED), merging; C2, C4, C5, C6, C9, C14, C15 pre-run, C11 chunk side still to run (TASL-2 needs the 0-7 leases) |
| 1a | `compute/20261127-20`: G1 final-snapshot fix **ACCEPTED** (`ff244366`, review `d5acf3ab`; G6/G7/analysis unchanged) | §2 2A | merged `2d88fe1b` |
| done | `compute/20261127-23`: D.3 integration merged `e92f3c73`; launchers merged `cd9af2af` | §2 2A | integration review next |
| 1b0 | `compute/20261127-22`: screening evidence run | §2 2A | **STOP** at the first worker-runtime probe (`python` vs `python3`, same interpreter; 0 runs); re-issued note published `b2f94c29`; run `compute/20261127-25` **STOPPED** (30 runs; cache tree changes under fetch_openml); fix merged `83425c70`; cache rebuilt (tree `3843b53c…`) and smoke 168/168 PASS, merged `523ccfbc`; second re-issue **signed and published** `280c0015` (R1-SCREEN-MEASURE-REISSUE-2); run `compute/20261127-30` **STOPPED** at the co-tenancy guard (186 runs, 0 failed; 9.87 of the required 10 free cores); rerun as infrastructure (R1-SCREEN-COTENANCY-INFRA, `c80f83bc`): `compute/20261127-35`: 8 co-tenancy stops so far (0 failed rows); back-off `compute/20261127-37`; **DONE on deepthought2: 10,164/10,164, 0 failed, no SHARED, `R1_THEORY_RHO_2_FINAL` (record `bf4e0083`); D.3 step (8) released → **D.3 step (8) done**: merged `474c998d` (frozen rev 4 sha256 bound in the D.3a note and the §8 header builders). Next for D.3: the pre-declared smoke (openml_climate, 6301–6302) and the D.3a note signature.** Earlier: moved to deepthought2 (R1-SCREEN-DEEPTHOUGHT2): third re-issue published `a98d2eff` (`local/20261127-31` done); **launch `compute/20261128-06`** (waits for compute's restart); deepthought retries stopped `compute/20261127-38`; then a second re-issue for the author. Earlier: re-issue signed (R1-SCREEN-MEASURE-REISSUE, `96eb63da`); note prepared by `local/20261127-21`, then publication and a new launch |
| done | `compute/20261127-24`: 4B re-probe **PASS** (14.1 / 17.0 GB peak; total probe 3.10 GPU-h; projection 23.67), merged `85b2421f`; phase-1 draft merged `e56de25b`; P2 done (both Kev bases eligible; merged `523ccfbc`); P3 launch unit merged `a3c8284d`; choices signed (R1-P4-PHASE1-SIGNATURE, `280c0015`); Ada P5 records `compute/20261127-29`, then the coordinator publishes the note | §4 | — |
| 1c | `compute/20261127-19`: Ada P.4 probe: **0.8B bases PASS; 4B bases OOM at micro-batch 8 (STOP, author)**; record reviewed and merged `ebc28ec0`; 4B choice with the author | §4 | **ready** (host config on `main` `91cfd48a`) |
| 1c3 | Ada P5: smoke **PASS**; E0 not met against the 26 Oct reference; P5 record merged `15fe05b0`; same-code TASL-7 reference **also not equivalent** (RPS −19.1 %; record `7716cfce`); repeats **done** (record `989e8f22`): Ada repeatable (+9.7 %), TASL-7 not (+26.1 %); **criterion A signed** (R1-P4-E0-CRITERION, `f0e4809a`): fresh runs **PASS** (`c11ce78b`: host-mean RPS diff 2.9494e-5 ≤ 3.04e-5, slopes pass; narrow) → phase-1 note draft `be602ef3`: P5 timing **PASS** (`9b044b59`); P3: new project signing key approved (R1-P4-SIGNING-KEY) → signed commit `fcfd63f3` verified (bytes `d9ab6269…`, parent `0b465954`, key `SHA256:4Pw8bY6T…`), merged `4196ec47` → P3/P5 filled → **P.4 phase-1 note PUBLISHED** `trackp_p4_20261128` (`8ca2c86c`) → launch **STOP** (data guard: PLAN.md at the signed pin ≠ current main; 3 attempts sealed, 0.1405 GPU-h) → **guard fix B** (R1-P4-GUARD-FIX, `2838a80e`): fix merged `67292ac4`; label-free preflight **PASS** (`13710507`) → re-pinned signed spec `eda949ed` + amended note **PUBLISHED** (`29258776`) → **P.4 phase 1 RUNNING** since 02:23Z (`kev-0.8b`, Ada card 2, tmux `p4-p1-kev08b-20261129-b`, pid 699270; `kev-0.8b` finished (exit 0, 1.0049 GPU-h); Ada unreachable ~04:04Z–<05:49 CET; back at 05:49; **`kev-0.8b` sealed attempt-5 (1.0127 GPU-h); `kev-4b` running on card 2; the two qwen arms STOPped in sft-data because the coordinator merged to main during their staging (process error) → retries `compute/20261129-11` under a **MAIN FREEZE from `30c09003`**; Ada unreachable again 07:19**); label-free production preflight `compute/20261129-03` → one re-sign of spec + note → publish → relaunch → publish (pre-authorised) → A5 SFT | §4 | ready | **blocked**: Track P `gpu_lease` checks all GPUs; per-card lease merged `1f1b5d41`; P5 rerun `compute/20261127-33` |
| 1c2x | expansion D6 copy **done** (`7716cfce`); P10 table merged `9e3426ef`; **P10 signed** (R1-G5-TAILS-EXPANSION, `3013ddf0`); addenda P10 fills merged `f7dc4945` (drafts `approved: false`); was `compute/20261128-07`: expansion D6 copy (variant merged `73524055`) → then P10 sheet for the author | §2 2B | ready |
| 1c2d3 | D.3a readiness inventory merged `dbce0316` (P1–P4, P6 cited; P5 accounting merged `c674e051`; open: P8 **ACCEPTED** (`b70cfa01`); P7 layout **RTX 4090** accepted (`980c6666`; Ada not ready: no GGUF/llama-server, harness 897d83c8); smoke on TASL-2 **ran** (7 arms × 6301/6302, projection 38.7 GPU-h < 140); **P7 PASS** (33/271 = 12.18 % vs the 12.99 % STOP; review ACCEPTED; merged `8fbad26a`); note filled (`52006470`, launch binding **held**: P7 ran at `-c 8192` without q8_0 K/V, rev 4 §2 says `-c 32768` + q8_0 K/V) → P7 at the exact runtime: fits (22.0 GB) but worker gate **18.12 %** > 12.99 % (`db9fb948`, review pending); the threshold's basis pools both sweep-2 memory modes (matching mode 13.53 %) → **rev 5 A signed** (R1-D3-REV5, `53f58881`): draft ACCEPTED and on `main` `d2bce993` → **signed and frozen** (`d25938ed`, `700d93ca…`) → step (8) on rev 5 + D.3a rebind + P7 PASS at 18.53 % ACCEPTED, merged `d5d83198`; production route records merged (`c66603ae`); **rev 6 A signed** (R1-D3-REV6, `d2f43bca`): draft ACCEPTED, on `main` `8ca2c86c` → **signed and frozen** (`c0089561`, `a3026628…`) → step (8) + D.3a rebind merged `fd7e98f3`; rev 6 production records ACCEPTED (`722b2e31`) but they record the production run ID (R1-D3A-RUNID-HOLD) → regenerated with engineering ID, review ACCEPTED, merged `d1e2f841` → **D.3a moves to Ada** (R1-D3A-ADA, `5169a72c`): Ada environment recorded; **P7 on the RTX 6000 Ada PASS** (46/276 = 16.67 % ≤ 18.53 %; review ACCEPTED WITH MINORS, `c40fad6a`); Ada production records ACCEPTED; all merged `5fecf08a` → rev 7 draft ACCEPTED, on `main` `9e21df2d` → **signed** (R1-D3-PREDECL-R7); **rev 7 published** (`0879bae4`, frozen `25960536…`, with the wording unit) → step (8) on rev 7 merged `421559da` → launch binding + P10/P11 PASS merged `3c77d2d2` → **P9 SIGNED** (R1-D3A-P9; `docs/r1/authorizations/d3a_20261129.md`, run id `d3a-prod-20261128-a`, `76f7d605`) → launch attempt a01 **STOP** before any chunk (driver lacked `CUDA_VISIBLE_DEVICES`; endpoint guard rc 90; run ID unconsumed; record `fe181bac`) → driver fix R2 ACCEPTED (record `8e47fd68`) → **D.3a RUNNING: attempt a02 since 18:29:38Z** (run ID `d3a-prod-20261128-a`, Ada card 7, chunk 5/49 at 22:15 CET; 4 chunks rc=0, no STOP; monitoring fields `compute/20261129-22`) → rev 7 draft (Ada environment + analysis pins, `local/20261129-03` Unit B) → author signs → freeze → step (8) → P9; template per-chunk server checks `compute/20261128-23`; then local binds → author P9; then fields, P10/P11 at the launch commit, review, author P9) | §2 2A | dispatched |
| 1c2a0 | P11: STOP record, host repair and addenda P10 fills merged `f7dc4945`; matrix rerun **partial** (`b70cfa01`): primary lease matrix PASS on both nodes, infra STOP 7 PASS; **P11 COMPLETE**: four TASL-7 scenarios PASS, review re-check ACCEPTED, merged `a70c8872` → G.5 final render **ACCEPTED** (`6466e044`; note `c3_t1_labels_20261128` sha256 `1a2ecfc2…`, spec `7dcc5815…`); publication held: 79 tests read the repo spec in draft state → **fixture fix `local/20261128-11`** → full suite → publish; earlier `-determinism` ran from ~09:30 CET (server pid 2748828; the GGUF lives under `~/exam-x/models`, which the coordinator first misread as a foreign process); earlier they waited for an empty card (foreign `tianyu`/`jiachenl` processes; server refuses, R1-CARD-SHARE (5)) — `compute/20261128-12`; was: P11 engineering smoke code merged `cb20c9fd`; matrix `compute/20261128-09` (after the E0 repeat on TASL-7); was `local/20261128-02`: G.5 P11 engineering smoke path for the note-gated host tests (my "checked at publication" disposition withdrawn: R1-G5-P11 needs pre-publication coverage) | correction | ready |
| 1c2a | `compute/20261128-05`: dispositions: P11 without `validate --launch`, houseprice at 01:00 CET (28 Nov UTC run id), D6 copy waits for `local/20261128-01` (expansion copy variant) | coordinator | ready |
| 1c2b | `compute/20261128-04`: remove stale HTCondor requests 759624/759625 (Idle check, records kept) and 760065 (withdrawn); P.4 stays on Ada | author 28 Nov | ready |
| 1c2 | `compute/20261128-03` (= `-12`): D.3 HTCondor preflight, resubmit now as a new job (author reports free A100/L40S, 28 Nov) | §2 2A | ready |
| done | G1 adapter (`ac01717e`) and G6 audit (`0716ed8d`), merged `91cfd48a` | §2 2A | HPO-REF resumes (`local/20261127-15`); per-arm smoke once rev 4 freezes |
| 1d | `compute/20261127-16`: G1 core merged with the verify-seed checker; next the 6c replicate driver, then the G1 adapter at harness `9bb41680` (`verify_seed_base=20000`), then G6 | §2 2A | ready after `-12`/`-13` |
| 2 | houseprice CPU-set check | §2 2B | **STOP** `too_few_attempts`; driver fix merged `1f1b5d41`; rerun `compute/20261127-33` |
| 2b | `compute/20261126-11`: survey redaction | §4 | delivered `f60a2225`, **incomplete** (truncated `ps` user column in `Ada.txt` l.49–62); fix in `compute/20261127-02` item 2, then merge |
| 2c | `compute/20261127-03`: copy review's verdict case (G.5 B3); P11 evidence table | §2 2B | ready, after the launch |
| done | `cluster/20261126-01`: torch tests of the fill | §4 P.4 | fill merged with the STOP fix by the coordinator (torch env, 194/194) |
| 4 | `cluster/20261126-02` with `compute/20261126-02`: D.3 G1 runner and G6 audit, launcher outside HTCondor (design revision first) | §2 2A | ready |
| 5 | `experiment/20261126-02` and `cluster/20261126-03`: TASL-7 second sample; pool watch with a second Ada sample | §4 | recurring |
| 6 | `compute/20261126-03`: acknowledge rows (g) | — | with the next report |
| done | kit c1 record (`experiment/20261126-01`, `compute/20261126-04`); REL-T1-G1B copy (`compute/20261126-05`); survey (`compute/20261126-01`; Ada: LLM serving ready, P.4 training not ready: no torch env, no container runtime) | | merged `166db0eb` (survey: after item 2) |
| — | `compute/20261126-06`: G.5 campaigns on the TASL pair | §2 2B | blocked: G.5 note published (coordinator), after `local/20261126-08` render and review (local) |
| — | `compute/20261126-07`: P.4 probe on Ada | §2 2B, §4 | blocked: the Ada venv (`compute/20261127-06`) (the missing-runs STOP fix and the H200 fill are merged); the direct launcher and Ada host config are on `main` `bd406db9`. Earlier: a torch environment on Ada (the survey: a venv from the P.4 lock without sudo, or a container runtime from the host owner); the route goes to the author if a venv is not acceptable |
| done | `compute/20261127-14`: screening smoke **PASS** (168/168, no STOP) | §2 2A | merged `98c571d2`; note completion `local/20261127-12`, then the author signs |
| done | `compute/20261127-17`: G2 constants artifact (sha256 `4f5f686b…`, re-fit byte-identical, review ACCEPTED) | §2 2A | merged `98c571d2`; revision 4 fill `local/20261127-13` |
| 1d1 | E-INT: Ada staging receipt PASS (`68370ceb`) → bound specs ACCEPTED; smoke **PASS** (`30c09003`) → development guard + **development note published** (`8757d8e1`) → **development census 12/12 done** (`421559da`): cap never binds (peak 17 %), loss flat ≈ 20.39 nats → design check (R1-PAPERC-EINT-DESIGN-CHECK): loss falls 159.7 → 20.4 nats over 128 updates (training works); brief + near-cap draft merged `d072fc3b`; shape measurements done (`0ae64901a`): B ctx 1536 / cap 2240 MiB, equal feasibility (confirm-B 30 MiB below the cap) → next-step sheet merged (`7778e288`) → **cap check A signed** (R1-PAPERC-EINT-CAP-CHECK, `287204154`) → `compute/20261130-01`; census review `compute/20261129-15`; earlier: Ada desk binding merged `2afd8b21`; staging receipt `compute/20261129-04` → local fills the smoke spec → smoke → census | §2 3B | ready |
| 1d2 | `compute/20261127-28`: E-INT census on a second Ada card (R1-PAPERC-EINT-CENSUS, `d669b0bf`); smoke first; yields to Paper B | §2 3B | ready after `-27` has its card |
| done | `compute/20261127-27`: D.3 engineering smoke (TASL-2; G1/G6 chain PASS; G7 refused the smoke seed) merged `35c42b81`. **Coordinator errors:** the card asked for a G6 audit the frozen pre-declaration excludes for the smoke, and the merge included a G6 code change that was merged as documentation without the full suite; the suite was run afterwards: zero new failures, 6 more passing. G6 smoke path removed, merged `f43823da` | §2 2A | — |
| 1b | `compute/20261127-32`: G.5 P11 TASL-2 items (CPU sets free) | §2 2B | ready, after the screening launch |

## Local (Claude on the Mac)

| # | Card | Runbook | State |
|---|---|---|---|
| done | `local/20261126-01`: houseprice CPU-set procedure fix | §2 2B | merged `47df6f55`; the run is `compute/20261127-01` |
| 2 | `local/20261126-10` → `local/20261126-08` "prepare now" | §2 2B | **done** (report `779ca615`: fills listed; dry run clean; launch blocked only by `run_id`, P10 `tails`, the copy). P10 owner: `local/20261126-14` |
| done | `local/20261126-06` unit 1: P.4 direct launch and Ada host config (`5d1e2833`, re-check ACCEPTED WITH MINORS) | §2 2B, §4 | merged `bd406db9` (torch files: 194 passed) |
| done | `local/20261126-02` + `-04`: screening fix, both re-checks committed (`d1f239ee`) | §2 2A | merged `bd406db9`; smoke is `compute/20261127-07` |
| done | `local/20261126-03` + `-16`: D.3 pre-declaration revision 4 (`6412b843`, re-check ACCEPTED; draft, approved: false) | §2 2A | merged `bd406db9` (unsigned); the author signs §13 items 21–31 |
| done | `local/20261126-09`: positive control N1–N4 | — | `70af1457`; coordinator merge running (full suite) |
| done | `local/20261126-11`: T5 correction round | — | `440a3dd9`; coordinator merge running (full suite) |
| 8 | `local/20261126-07`: rows (g) inventory and the G.5 card monitor | §2 2B | ready |
| done | `local/20261126-04`: S9 sheet | §2 2B | `016742b1`; to the author with P10/P11 |
| 10 | `local/20261126-05`: item 1 controllers merged `29099c4b` (FIXR3/EGATE as decision engines only); item 2 test-only and item 4 D.3c memo merged; item 3 HPO reference **STOP** (re-check NOT ACCEPTED: needs G1/G6 interfaces, SMAC pin and per-attempt output dirs; resumes after G1/G6); item 5 Paper C last | §2 2A, 2C, 3A | in progress |
| 11 | `local/20261127-07` harness verify-seed unit **done** (harness `9bb41680`, checker `e44d966f`, ACCEPTED; checker merged); `local/20261127-08` revision 4 to frozen (after G2 and the harness unit); `local/20261126-06` unit 2 audit hosts **STOP** (re-check NOT ACCEPTED: launcher refuses shared cards against R1-CARD-SHARE; addendum binding to be designed; Ada as a G.5 audit host is a new host for a table, an author item later) — parked | §2 2A, 2B | ready in that order |
| done | `local/20261126-13`: hygiene inventory (`2005d0b0`: 72 worktrees proposed to retire, 14 keep, 6 active; 29 untracked dirs) | §2 0 | merged `bd406db9`; retirements are the author's |
| done | `local/20261127-09`: G.5 sd assembly and consumers merged `98c571d2`; render draft `mac-g5-sd-render-20261127` @ `bc968b3e` (P10 PASS) held for publication | §2 2B | G.5 waits for P11's TASL-2 items, the final `paper.commit`, the final review |
| 2a | `local/20261127-12` **done** (note ready to sign, review ACCEPTED, `b2360a7a`); `local/20261127-13` **done** (rev 4 binds G2; merged); `local/20261127-11` **done**: launcher venv mode ACCEPTED (`4a77a45b`), merged `66cc33f2` | §2 2A, 4 | `compute/20261127-18` (Ada host config, probe) |
| (old) | `local/20261127-01`: G.5 Student-t path | §2 2B | superseded by `-09`; was STOP: re-check NOT ACCEPTED pending the author's scope (gate oracle and A2 fit) and scale (sd matching) decision (`AUTHOR.md`). Branch `mac-g5-student-t-20261127` @ `b9bc00fc` kept |
| 2b | `local/20261126-08` final render | §2 2B | **STOP for decisions** (`mac-g5-render-20261126` @ `2959b369`; review NOT ACCEPTED on B1–B4): P10 and P11 go to the author (`sheets/G5_P10_P11_S9_SHEET_20261127.md`); B3 (copy review's verdict case) → `compute/20261127-03`; `paper.commit` filled at publication |
| 11e | `local/20261127-29`: four addendum drafts merged `f43823da`; switch STOPped on bindings → PRE-SPLIT v2 amendment **published** `a5a14901` (`split_v2_amendment` passes on `main`, sha256 `970d3e45…`); `local/20261127-30` unit 2: expansion launch and release binding merged `1afa7d62`; earlier: ( switch with its own launch binding; the main G.5 note does not wait); D6 copy `compute/20261127-36` | §2 2B | in progress |

## Writer

**Since `9de7eb57` (R1-MANUSCRIPT-REPO):** the writer works in `dowlingwong/paper_B_manuscript` on task branches (Codex GPT-6.2 Sol); the coordinator publishes reviewed manuscript revisions there and updates the `papers/manuscript` submodule pin. `papers/r1` is the pre-migration snapshot. Codex-recorded signatures are published after the coordinator's content check (R1-CODEX-RECORDED-SIGNATURES).

| # | Card | Runbook | State |
|---|---|---|---|
| 1 | `writer/20261126-01` with `-02`: restructure | §2 1, §3 | **delivered** `6138b54f` (re-check ACCEPT WITH MINOR, minors applied; main text about 8.85 pages). The author told the writer in its pane: title option 1, trim to eight pages. **Merge after that trim**, with `writer/20261126-03` |
| done | `writer/20261127-01`: sources and 27 Nov rows | §3 | merged `03a352d9` (figures dropped where PDFs were unreachable) |
| done | `writer/20261127-02`: Codex's manuscript edits adopted where they fit (`e3af70a4`, review accepted) | §3 | merged |
| done | `writer/20261126-03`: revised outline and claim-to-table sheet | §2 1, §3 | **delivered** (`a9a9f6bb`, review ACCEPT WITH MINOR, corrected). Merges with or after item 1; §6 passed to local (`local/20261126-16`); §5 items go to the author as one sheet |
| — | result tables | §3 item 4 | blocked: released results; none exist |

## Coordinator

- **Expansion note published** (`166db0eb`), from the prepared branch `coord-xnote-prep-20261126` @ `bfbd7af0`. P4 and the four gates are filled PASS; the draft
  `check-note-x` passes and `check_gate_x` passes for all four nodes against `main` `54082a05`. Only P2 waits for the c1 record.
- Waits for a delivery: expansion note publication (after the c1 review); G.5 note (after the copy, render and review); controls-pos
  merge (after `local/20261126-09`); T5 merge (after `local/20261126-11`); P.4 host-config fill merge (after
  `cluster/20261126-01`).
- Not dispatched: §2 order 0 at repository level and order 4 (design and author); 3B (fixed-memory census: no PLAN row for the
  census or for the design role, see `AUTHOR.md`).

**Process incident (27 Nov 01:49):** compute amended and force-pushed its G1 task branch (`121ba63d` → `51cf07f7`) before review. Against rule 1. Disclosed by compute; no `main` push. Correction card `compute/20261127-10`.

**Process incident (27 Nov 13:05, coordinator):** D.3 revision 4 was frozen (`9cd5863c`) before the screening result that R1-SCREEN-MEASURE and R1-SCREEN-MEASURE-SIGNATURE place before the D.3 binding freeze. No campaign has started; step (8) is held; the author is informed.

**Process incident (27 Nov 16:55, coordinator):** the D.3 smoke card asked for a G6 audit of the smoke, which the frozen pre-declaration excludes; and the coordinator merged the smoke branch, which carried a G6 code change, as documentation without the full suite. No pinned hash is affected (revision 4 pins `d3_analysis.py` only), no Y value is used, the new block 6391–6410 overlaps no declared block; the full suite run afterwards shows zero new failures; the G6 path is being removed.

**Departure from the runbook (recorded, not changed):** §2 says the local worker implements runner changes. The existing card
`cluster/20261126-02` gives the D.3 G1/G6 code to the agent that designed it, and R1-AGENT-COMPUTE passes that card to compute.
The card stands. Implementation and review stay with different agents.

**Unmerged branches:** `p4-hostconfig-fill-20261126` (waits for the torch tests); `mac-controls-pos-20261123` (re-check
accepted, waits for N3); `mac-t5-shared-20261122` (accept with minor, waits for its correction round);
`p4-staging-20261125` (parked: dates R1-STEP-ORDER withdrew);
`codex/layout-flatten-preview` (R1-LAYOUT-FLATTEN conditions unmet). Review records: `coord-reviews-20261126` @ `5b3379ec`.

**Open STOPs:** houseprice TASL-2 CPU-set (procedure; houseprice only); screening smoke `determinism_unverifiable
openml_breast_w c5 seed 999`; P.4 T4 (`env3` missing in the CPU image); P.4 T6/T1 (no H200; the route is Ada).

**Mac checkout (resolved 28 Nov):** the four approved documents are published (R1-MAC-WORKFLOW-APPROVAL, `15fe05b0`); earlier: uncommitted edits to `README.md`, `canon/README.md`, `canon/agents/coordinator/SOUL.md` and the runbook (§7
"Dispatch and run the queues"). The coordinator follows that §7 at the author's request. It is not on `main`.

**E-SYN verification study done** (`fe181bac`, ACCEPTED: sequential controller +3/16 paired gain at the hard-cap anchor). **Delivered 29 Nov 02:25–02:40:** dsh docs + R1-COMPUTE-DSH, verification-value proposal, replay cases published (`3eae683e`); D.3 report wording unit B `local-20261129-03b-d3-report` @ `1520be3f` ACCEPTED, **held** to merge with the rev 7 freeze (it changes the analysis file pinned by rev 6); writer audit motivation and `Y(w)` shells reviewed (manuscript repo). **Cards from the published plan/runbook edits (`fc4a504d`), 29 Nov 02:15:** Writer `writer/20261129-01` (audit motivation with arXiv 2610.09239 / 2610.22466, D.3 `Y(w)` shells, claim-to-table). Local: `local/20261129-04` (D.3 `Y(w)` output check, folded into Unit B), `local/20261129-05` (E-INT §5 reporting into the spec), `local/20261129-06` (Paper C verification-value design steps 1–2, development, optional), `local/20261129-07` (two read-only replay cases). **Parked (need a Design agent or the author):** the search-versus-audit diagnostic on development traces, the independent-cap development proposal, execution-trace logging for async studies, the coordination comparison (runbook §8). **Local order:** `local/20261129-03` Unit B (+04) → Unit A → `-05` (after the E-INT staging receipt) → `-06` → `-07`.

**HTCondor read (29 Nov 02:05, coordinator):** ETP TITAN X ×2, deepthought2 L40S ×1, NEMO2 L40S ×2, H200 ×2 free but `Start=false`; GridKa A100 `c03-001-175` ×8 free, `Start=false`; A100 167/179 busy; GridKa V100S `c03-001-159` ×7 free with `Start` undefined → one matchmaking probe `compute/20261129-07`.

**Correction (30 Nov 01:05, coordinator):** the repeated "no startable HTCondor GPU" was wrong for GridKa. Only `c03-001-175` (A100 ×8) has `Start=false`; `c03-001-159` (V100S ×7 free), `-167` (A100, 1 free) and `-179` have job-dependent `Start` (shown as `undefined` by `-af`, misread as unstartable). Our jobs 760142/143/145/147 completed on TOpAS A100 via flocking from deepthought. ETP local (deepthought, deepthought2, portal) and NEMO2 slots are `Start=false`. V100S probe failed only because it contacted the TOpAS schedd directly. → `compute/20261130-02` (probe via flocking, D.3 single-card preflight, pool-read method). 759624/759625/760065 were removed on the author's instruction on 28 Nov (`compute/20261128-04`, record `docs/r1/reports/htcondor_cleanup_20261128/`).

**Audit of canon plans + runbook (30 Nov 01:40) → cards.** Local, in order: `-01` Paper C CPU measurement notes (a)(b) for the author; `-02` post-G.5 readiness inventory (release → arms → freeze → gate → D.3b); `-03` D.3b note draft; `-04` D.3c pre-declaration draft + sidecar spec; `-05` P.4 phase-2 / A5 SFT draft; `-06` search-vs-audit diagnostic; `-07` hygiene refresh; `-08` coordination-comparison proposal. Writer: `writer/20261130-01` manuscript correction pass (runbook §3 items 1–5). Compute: GridKa route + D.3 preflight (`compute/20261130-02`), E-INT cap check (`-01`), monitoring D.3a and G.5. Not carded (blocked by order): R1-PAPERC-CORE (after the CPU measurements), D.3c and D.3b launches (after G.5 and freeze), the gate read.

## Reconciliation refs (SOUL `99da3e9e`, published `4facbb96`, reread 30 Nov 03:25; earlier `ec63af7d` at `d0aa33e7`)

| Ref | Last reconciled / inspected |
|---|---|
| `main` | `d8e8dc61` (18:25: D.3a G6 launcher + unsigned audit addendum) |
| `coord/compute` | `7c562132` (D.3a audit sealed; C(b) reissue running on deepthought, one lost-forward re-attempt at 04:23Z; G.5 breakout audits-wave2) | `1583e754` — **worker down since 19:50** |
| `coord/writer` | `3e1f3efb` (idle); `b54ae08a` (manuscript correction `writer/20261130-01` delivered: `paper_B_manuscript` `ea5af59e`, both builds pass) → **coordinator tier-D review + publish + pin advance pending; owner coordinator** |

**Source changes since `28720415`:** PLAN §10 none; `canon/agents/coordinator/SOUL.md` (this reconcile rule; no queue effect beyond the coordinator's own procedure, recorded at `d0aa33e7`); runbook none.
**Dispositions:** Paper C CPU (a) → operator values `compute/20261130-03`; (b) → bound spec + proposer route `local/20261130-09` (it needs a GPU proposer); both then to the author. D.3b (A3/A5) **does not wait for the gate read**: R1-D3B-UNCONDITIONAL runs it after the arms-frozen record is committed; only A6 keeps its gate condition — `local/20261130-02`/`-03` stay as written.
**HTCondor (job-specific, 30 Nov):** A100 `c03-001-167`: **observed start** — job 760178 (Requirements Machine==c03-001-167, A100-PCIE-40GB, HasDocker, 1 GPU, 2100 MB) completed 00:31Z via the deepthought schedd flocking to `c03-001-140.gridka.de`; earlier receipts 760142/143/145/147 on 167/179. V100S `c03-001-159`: **observed start** — 760177 (machine-restricted) and 760179 (any V100S) ran on `slot5_1@c03-001-159` and exited 0 at 00:55Z; the 00:49Z `-better-analyze` result (0 willing, 7 if drained) was a queue wait, not a drain. D.3 preflight 760180 (pinned v2.2 image, `-167`) Idle: no free CPU/GPU on `-167` at 00:58Z. A100 `c03-001-175`: `Start=false` (literal). ETP deepthought/deepthought2/portal and NEMO2: `Start=false` (literal). No slot is recorded as unstartable from `Start=undefined` alone.

**Dispositions 02:35:** E-INT: `cap-sensitive unreplicated` → under R1-PAPERC-EINT-CAP-CHECK this E-INT configuration **stops** (a calibration finding only; told to the author). New desk cards while G.5 runs (readiness shortest path): `local/20261130-10` (T1 release-row bindings + tails amendment draft), `local/20261130-11` (D.3b sidecar checks + A3 environment binding), `compute/20261130-04` (A3 environment check). Drafts that wait for G.5/freeze before the author signs: D.3b note, D.3c pre-declaration, P.4 phase-2/A5. Coordinator owes: tier-D review + publication of the Writer's manuscript correction (`ea5af59e`).

**Dispositions 03:05:** **D.3b A5 desk STOP (local -11) verified on `b5c8d10a`**: `serve.py:162-164` requires `row["prompt"]`, `control.py:219` sends none → an engineering gap (Level 1), not an evidence-validity STOP; D.3b cannot launch before the arms freeze anyway. Owner local: `local/20261130-12` (serialized view + frozen calibration wiring, review); compute: `compute/20261130-05` (image loader stacks on the Ada route) after `-04`. Coming Level 2 (not yet blocking): §13 item 16 (sidecar deployment route) and rev 7 §6 fallback-wording reconciliation, before the D.3b label-free smoke. Paper C (a): operator values in → local fills under `local/20261130-09` with (b)'s spec. Writer manuscript `ea5af59e`: tier-D review running (independent subagent), publish + pin advance on acceptance.

**03:25:** SOUL minors published at `4facbb96` (blob `99da3e9e`), reread by this session. R1-PAPERC-30NOV-DECISIONS: E-INT closed at the calibration result (no card); Paper C (a)/(b) → `local/20261130-13` (gemma4_31b thinking off, Paper B priority, joint signature).

**03:35:** Writer manuscript `ea5af59e` tier-D review ACCEPTED WITH MINORS (`reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md`); not published: unrecorded proof-comparison claim, "Paper C" label, declared-readings wording → `writer/20261130-02`; publish + pin advance after the re-check.

**03:40 — manuscript published.** `paper_B_manuscript` `main` `caafcae19d162e1b7c50d554469249dc6d2240c5` (merge of `writer-20261130-01-manuscript-correction` @ `73aa8897` into `c2a7de34`); coordinator re-check of minors 1–5 (proof status restored, citing `AI_PROOF_CHECK_20261123.md` / `SPOT_CHECK_COORDINATOR_20261123.md`, both on `main`; no "Paper C"; declared readings rows 3–5; *pending* marker; rev 7 comment); rebuilt both drafts, exit 0, no undefined references. Research pin `papers/manuscript` → `caafcae1` in `9f8edcc1`. **Process note:** the pin advance was committed directly on top of the A3 merge instead of through its own merged branch (content unaffected); future pin advances go through a merged branch. Writer idle until evidence releases.

**04:15:** D.3b A5 desk STOP closed: `local/20261130-12` merged (`b89777dfb`; full suite zero new failure IDs, torch 261 passed). D.3b engineering readiness now waits on: the arms-frozen record (after G.5 → T1 release → A3/A5 fits), the label-free same-job sidecar smoke (acceptance item 3 of D3B_SIDECAR_CHECKS), and the coming Level 2 on §13 item 16 / rev 7 §6 fallback wording. Paper C joint packet waits on `compute/20261130-07` receipts, then local's final spec digest and joint tier-E re-check, then the author.

**04:30:** compute/20261130-07 receipts in progress (branch `compute-20261130-07-paperc-receipts` @ `b6fe9ca3`, reviewed, not yet reported; Local notes direct deepthought→Ada SSH failed, only a Mac two-hop passed → transport for (b)'s proposer is open; coordinator assesses on compute's report). D.3b sidecar decision sheet published; in AUTHOR.md (not blocking until the freeze).

**05:00:** Paper C (b) transport: deepthought→Ada SSH refused; only a Mac two-hop works. Before any credential decision: `compute/20261130-08` probes an Ada-origin reverse forward with existing access only (no key handling) + `/work/dwong` space estimate. Blocker owner: Compute; then the coordinator brings the author either "no decision needed" or a choice (restricted credential vs Mac two-hop). **Watch:** D.3a a02 charged-failure rate 4.53 % (8/49) → 9.42 % (15/49), STOP at 18.53 %; next reports compared per chunk/arm.

**05:35:** Paper C (a)/(b) joint signing packet to the author (sheet + AUTHOR row); (b) route is the open choice (R1 Mac two-hop recommended / R2 restricted key / R3 defer (b)). D.3a failure rate 9.42 → 9.99 % at 16/49 (STOP 18.53 %), watch continues.

**05:55:** D.3a pooled failure rate trend 4.53 → 9.42 → 9.99 → 10.45 % → verification card `compute/20261130-09` (per chunk/node/arm vs the rev 7 basis, projection to 49/49). Owner Compute. Local and Writer idle (no ready cards: remaining work waits on G.5 completion, the arms freeze or the author's Paper C signature).

**06:20:** no deliveries; Compute active on `compute/20261130-09` (pane: reading the sweep-2 per-node basis). Open: D.3a failure projection (Compute), Paper C signature and D.3b sidecar decision (author).

**06:55:** D.3a failure watch **resolved**: the rise is node order (digits 0 % first, then breast_w 17.67 % and climate 17.87 %, both below their rev 7 basis 24.44 % / 23.33 %); projection 11.78–12.23 % at 49/49; break-even 22.84 % on the remaining 11,340 runs. Monitoring continues under `compute/20261129-22`. HTCondor D.3 preflight: 760180 matched A100 `c03-001-167` and started the pinned v2.2 container, then exited 1 in the script (AssignedGPUs not in the in-container job ad); fixed script reviewed; 760181 queued.

**07:20:** new branch `compute-20261130-02c-d3-preflight-v100s` @ `6fe95065`: HTCondor D.3 single-card preflight 760181 **observed start and PASS** on V100S `slot6_4@c03-001-159` (pinned v2.2 image, input hashes, torch; exit 0); capacity/engineering only, D.3a stays on Ada (rev 7). Not yet reviewed or reported → merge after review.

**07:55:** HTCondor D.3 preflight item closed: V100S route verified end to end (760181, reviewed) as capacity evidence; A100 `-167` route verified by 760178/760180 starts. No D.3 host change (rev 7 Ada). D.3a pooled rate 9.86 % at 20/49 (falling, as projected).

**Process note 07:55:** the V100S merge script printed the first review verdict line (NOT ACCEPTED, F1 missing captures) and merged without gating on it; the re-check addendum ACCEPTED tip `8eee0491`, which is the merged tip, so the merge is valid. From now on the coordinator gates merges on the final verdict (last verdict line, including re-check addenda) for the exact merged tip.

**08:20:** monitoring only (D.3a 21/49 9.90 %; G.5 audits-wave2 787/880). Open: Paper C signature, D.3b sidecar decision (author).

**08:55:** G.5 main note: sealed mlab_cifar10, mlab_imdb, mlab_ogbn_arxiv, mlgym_cifar10; running mlgym_fmnist; remaining mlgym_breakout_minatar, mlgym_houseprice (its TASL-2 CPU-set record `docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json` is on `main` — no blocker), autoresearch_fixedtokens; then addenda 1–4 from their clean bases. No card change.

**09:20:** nothing new (compute last report 08:46; G.5 mlgym_fmnist and D.3a running).

**09:50:** monitoring only.

**10:20 — author signed Paper C (a)(b), (b) route R1.** Published `cf4ed93b`: `paperc_measure_a_20261127.md` sha256 `f812aa61…`, `paperc_measure_b_20261127.md` `71888e00…` (only approved/signed_by changed from the reviewed drafts), rows R1-PAPERC-MEASURE-A-LAUNCH / -B-LAUNCH. (a) → `compute/20261130-10` launch now (Paper B priority). (b) blocked on the registry extension: `paperC/seeds/registry_v1.json` is generated (`test_seeds.py:27`), so `local/20261130-14` makes `seeds.py` emit the block with exact sha256 `e1f57ddd…` (reproduced by the coordinator), review, then compute launches (b).

**10:45 — STOP: Paper C (a) attempt `20261130T0925Z-a01`.** 16 workers without thread limits drove deepthought to load 133 on 40 CPUs (each `train.py` 650–900 % CPU); three digits_mlp runs hit the 600 s worker limit (`success=False`); the runner raised `invalid or incomplete audit` and ended rc=1 at 09:40:14Z, sealed 09:40:15Z. The coordinator (author approved "Stop now") sent SIGTERM to the run's own remaining processes at ~09:40Z; the run had already raised (the coordinator's earlier statement that it would continue for hours was wrong: the runner raises at the first bad result). Co-tenants on deepthought were slowed for ~20 min (resource incident). Load back to ~20. Owner Compute: `compute/20261130-11` (seal check, STOP record, diagnosis, fix proposal; no relaunch). Relaunch needs a reviewed fix and, if the fix changes what the note binds, a re-render and a new author signature. (b) is unaffected (still waits on `local/20261130-14`), but the same thread-limit question applies to its workers → included in the diagnosis.

**10:55:** author decision R1-PAPERC-A-DT2 published (`61f6f872`): (a) retry on deepthought2 (128 cores, load ~7, `/ceph` venv visible), < 64 cores, one thread per worker. Cards: `local/20261130-15` (runner host/worker/affinity checks, thread caps in the runner, new note `paperc_measure_a_20261130.md` + row R1-PAPERC-MEASURE-A-RELAUNCH, review) and `compute/20261130-12` (deepthought2 runtime attestation + timing, then relaunch a02 after publication).

**11:00:** Local has not reported since 09:43 but is active on `local/20261130-14` (pane: base-suite run for the registry unit); `-15` (deepthought2 fix) is queued behind it. Compute's next work: `-11` seal check / diagnosis, `-12` deepthought2 runtime.

**11:45:** author decided the D.3b sidecar → R1-D3B-SIDECAR (`0b5b4b04d`): Ada direct route, P.4 venv, same job; §6 fallback = reply-level failures (count toward 1 %), transport loss under §3.1, digest mismatch STOP. `local/20261130-16` binds it into the D.3b note draft and writes the same-job smoke spec. No open author items. Pending merge: `local/20261130-14` registry extension (hash `e1f57ddd` verified; check its 7 test-file changes and run the full suite first).

## Queue order after the author's reorder (30 Nov 12:00)

**Local:** (1) `local/20261130-17` P.4 phase-2 formal data path + per-suite logging + label-free preflight spec; (2) `local/20261130-16` D.3b smoke spec and note binding — the parts that do not need the arms freeze (formal smoke after freeze under acceptance item 3); (3) `local/20261130-15` C(a) deepthought2 runner fix and note. Delivered, awaiting coordinator merge: `local/20261130-14` (C(b) registry extension).
**Compute:** (1) standing G.5 main run and D.3a monitoring; (2) `compute/20261130-13` D.3a terminal-audit CPU window on deepthought; (3) Paper C in its window: `-11` (a01 seal/diagnosis), `-12` (deepthought2 runtime, then a02); C(b) launch after `-14` is merged and the windows below are confirmed.
**Writer:** idle until evidence releases.

## Paper C resource windows (Paper B has priority everywhere; R1-PAPERC-30NOV-DECISIONS (3))

| Run | Where | Window now | Excluded |
|---|---|---|---|
| C(a) retry (a02) | deepthought2, ≤ 64 of 128 cores, one thread per worker (R1-PAPERC-A-DT2) | open whenever deepthought2 is idle enough and no Paper B job needs it (none planned there now); starts after `-15`/`-12` and the new note | any Paper B use of deepthought2; stop if this run's load exceeds 64 |
| C(b) | workers on deepthought (one root at a time, thread-capped); proposer on Ada card 2 via the Mac two-hop (route R1) | prep continues; launch only after `-14` is published and Compute confirms both windows | deepthought: the D.3a terminal-audit window (`compute/20261130-13`) and any other Paper B audit; Ada card 2: any Paper B need — D.3a (card 7 now), the P.4 phase-2 label-free preflight and training, A3/A5 fits, D.3b |

**12:10:** merged C(a) STOP verification + deepthought2 runtime with their reviews (`449cbb15`). **Process slip (again):** the 12:05 merge script's verdict grep was malformed and the merge went ahead before the final verdicts were confirmed; checked immediately after — -12 final re-check ACCEPTED at the merged tip `68c19a65`, -11 re-check ACCEPTED (review branch merged in `449cbb15`). Merges stay valid. Fix: a merge now requires a printed `FINAL VERDICT: ACCEPTED… @ <tip>` line per unit before the merge command runs. `-15` updated: 63-CPU set, 16 workers (Compute's proposal), caps in the runner; C(b) caps via its launch environment (no change to signed bindings). `local/20261130-14` full suite running.

**12:40:** `local/20261130-14` merged (`cc6c9bb5`) after the printed final-verdict gate (ACCEPTED @ d9168997; tip adds only the review), full suite (no new failure beyond the known crosscheck flake, passes alone twice) and Paper C tests (identical base vs merge). C(b) can launch after Compute's window receipt (D.3a audit window, Ada card 2 free of Paper B need, thread caps in the launch env) — `compute/20261130-10` updated.

**13:00:** merged `local/20261130-16` (D.3b note binds R1-D3B-SIDECAR + same-job smoke spec; ACCEPTED @ 89918352), `local/20261130-15` (C(a) runner for deepthought2; ACCEPTED @ c388646f, kept as ancestor; full suite no new IDs beyond flakes), and published the C(a) retry note `paperc_measure_a_20261130.md` (sha256 `ea4a6456…`) with R1-PAPERC-MEASURE-A-RELAUNCH. `compute/20261130-14` launches a02 on deepthought2 when free of Paper B demand. `compute-20261130-13-d3a-audit-window` branch exists, not yet reported/reviewed. Local's -16/-15 came before -17 because both were in progress before the reorder; -17 is now its active card.

**13:30:** (1) **D.3a terminal-audit window (Compute -13):** chunk-49 seal projected 22:46Z central (earliest 20:46Z, slow tail 04:49Z); the audit needs 6.0–8.8 h, reserved 10 h from the seal; deepthought idle now. → **C(b) exclusion on deepthought: from 20:46Z until the audit is sealed.** (2) **C(b) STOP at 11:16Z** (worker-runtime mismatch: `PATH` not set to the signed venv; no measurement; scene sealed; proposer, forwards, card 2 released). Retry path question → `local/20261130-18` (reuse the signed paths after moving the STOP root aside, or re-render + new signature). (3) Compute's -13 and -10(b) records are **not merged**: their cited review branches are not on origin → `compute/20261130-15`. (4) `local/20261130-17` P.4 phase-2 data path delivered (ACCEPTED @ e53dc1b5; touches `r1/c3/dataset.py`, `sft.py`) → full suite + torch tests running. Its roster estimate: ~427.5 training GPU-h, ~535 GPU-h with 25 % allowance (for the author at the P.4 phase-2 signature).

**13:50:** merged (`51881fbd`): `local/20261130-17` P.4 phase-2 data path (final ACCEPTED @ e53dc1b5 conditional on the full suite; full suite: only the known flake and one torch-needing test in the non-torch interpreter → `-20`; torch tests 247 passed); Compute -13 audit window (final tip 609e8d3a merged after first merging an older review base — caught and fixed) and C(b) STOP record; `local/20261130-18` C(b) retry decision (route B: reissue). **C(a) a02 running on deepthought2.** Author item: approve the C(b) reissue. Next P.4 step: Compute's label-free Ada preflight when a card is leased (spec in the merged unit) — card after Compute reports a02 healthy.

**13:55:** C(a) attempt `20261130T1200Z-a02` on deepthought2 has `out/summary.json` (completed, no STOP.json); deepthought2 load back to ~8. An empty `20261130T1145Z-a02` directory also exists — Compute to explain in its a02 report (seal, empty dir, load trace). Results are read only from the sealed record after review.

**14:00:** **C(a) measurement complete** (a02: 16 min 7 s on deepthought2, 4,960/4,960 audits, no STOP, seal verified; record merged `957f4fe73`) — its readout feeds R1-PAPERC-CORE together with C(b). `local/20261130-19` C(b) reissue (new spec `355758cc…`, original note archived) is **held unmerged**: merging would put `approved: false` at the runner's fixed note path; it is published in one step with `approved: true` once the author approves the reissue (AUTHOR.md). Next: card Compute's P.4 phase-2 label-free Ada preflight.

**14:25:** `local/20261130-20` merged (`bcc787b3e`). Compute pushed `compute-20261130-16-p4-p2-labelfree` @ `7df0caf2` (P.4 phase-2 label-free preflight), not yet reported/reviewed. Local idle: its remaining cards wait on G.5 → release → arms, or on the author's C(b) reissue approval.

**14:55:** P.4 phase-2 early label-free preflight PASS merged (`09c327977`). Everything P.4 phase 2 can do before G.5 is done: data path, per-suite logging, early preflight. Remaining: G.5 completion → T1 release → final preflight at the launch commit → P.4 phase-2 note + author signature (≈535 GPU-h). D.3a 34/49 — audit window still ~20:46–22:46Z start. Author item open: C(b) reissue.

**15:20:** nothing new (Compute last 14:32; G.5 fmnist audits and D.3a running). Open: C(b) reissue approval (author).

**15:55:** risk to the D.3a terminal audit: SSH exec to deepthought stalls (Compute and coordinator both observed; coordinator's three `uptime` calls hung > 200 s), and deepthought co-tenant load was 25.5/40 (~14 free cores vs the ≥ 10 rule). → `compute/20261130-17` (cause on our side, detached launch, condition re-check before the chunk-49 seal). If the conditions fail, the audit waits (no time limit) and the coordinator reports.

**16:20:** deepthought access still degraded: the coordinator's 14:50Z `ssh deepthought uptime` returned after 336 s (load 27.55/24.49/22.32 → ~12 free of 40), a 15:20Z retry produced nothing in 60 s. Compute is working `-17` (pane: SFTP-based watcher bootstrap). Audit window still ≥ 20:46Z.

**17:00 — critical-path gap (coordinator miss):** the D.3a terminal audit has no production launcher. G6 core on `main`, but the parallel 16-worker launcher (rev 7 §12 "G6 Y audit: missing", §13 item 25) was never carded after compute report `20261127-14`. → `local/20261130-21` (first priority; includes whether the d3a note covers running it or an addendum is needed). The audit waits for it (no time limit); chunk 49 central ~22:00Z. Compute `-17`: SSH exec stalls are host-side (no client cause); a detached runner (watch.sh, pid 2462496, GO file) is in place; conditions passed at 15:21–15:33Z; the access record's first review is NOT ACCEPTED (it counted 16 audit workers in the pre-launch free-core check) → Compute fixes. C(b)'s deepthought exclusion moves with the audit's actual start.

**17:20:** Local is working (pane shows code) — presumably `local/20261130-21` (G6 launcher); no branch yet. Compute updated `compute-20261130-17-deepthought-access` @ `54313177` (fixing the review finding), not reported.

**17:55:** G6 launcher (`local/20261130-21`, ACCEPTED @ c577cd8f, Local's full suite: zero new IDs) — coordinator full suite running; then merge code + unsigned addendum. Author item: sign the D.3a terminal-audit addendum (sheet in AUTHOR.md). Compute's reports keep going to side branches (`-20`, `-21`) — reminder in the next card.

**18:25:** merged the D.3a G6 launcher and unsigned addendum (`d8e8dc61`; final ACCEPTED @ c577cd8f, kept as ancestor; full suite: flake pair only). The terminal audit now waits only on (1) chunk 49 + the a02 admission receipt and (2) the author's addendum signature. Author items: D.3a audit addendum; C(b) reissue.

**18:50:** monitoring only. G.5 breakout campaigns-wave1 sealed, audits-wave1 running. Author items: D.3a audit addendum; C(b) reissue.

**19:20:** monitoring. NEMO2 L40S back (capacity note; no queued work fits it: D.3 is on Ada by rev 7, signed GPU models elsewhere). Author items: D.3a audit addendum; C(b) reissue.

**21:25 — all three workers down (resource/infrastructure incident).** Writer died 19:44, Local 19:50 (Codex `workspace routing discovery failed` after 5 reconnects), Compute 20:12 (`dsh: DeepSeek Messages transport failed`; `api.deepseek.com/models` unreachable). Network is back now (DeepSeek, ChatGPT, GitHub reachable at 21:19). The coordinator's restart via `tools/start_workers.py --role compute --role local --role writer` was denied by the auto-mode classifier → the author restarts. Remote jobs verified alive at 20:20Z (read-only): D.3a driver 2016823 + llama-server 2017115 on Ada card 7 (21.7 GB); G.5 breakout audits-wave1 on TASL-2 (`g5_tasl.py` 3298980, `audit_g5` 3299360). Nobody is sealing G.5 nodes or watching for chunk 49 until Compute is back.

**21:50:** workers still down (panes dead since 19:44/19:50/20:12); waiting for the author to restart them. Remote jobs alive at 20:49Z: D.3a driver 2016823 on Ada; G.5 breakout audits (3298980/3299360) on TASL-2.

**22:20:** workers still down; remote jobs alive at 21:20Z (D.3a driver; G.5 breakout audits). Waiting for the author to restart the workers.

**22:50:** workers still down; D.3a driver and G.5 breakout audits alive at 21:49Z. Waiting for the author (worker restart; D.3a audit addendum; C(b) reissue).

**23:20:** no change; workers still down; waiting for the author.

**23:55 — both remote jobs finished while the workers are down (coordinator read-only checks):** (1) **D.3a a02 campaigns complete**: `launch.status` chunks=49, `driver_rc=0`, `ended_utc 2026-11-30T22:11:33Z`, `leases_released` (chunk 49 `LADDER__tabular_mlp__r0` `chunk_rc=0` 22:11:29Z); Ada card 7 free. Next: Compute's a02 admission receipt (§10 checks, sealed summaries), then the terminal audit — which also needs the author's addendum signature. (2) **G.5 `mlgym_breakout_minatar` audits-wave1** ended `engine_rc 0`, `stop: null`, 270/270 label seed runs ok, 17,993 GPU-s; next: wave checks, seal, and the next wave/node — Compute's job. Both wait for the workers to be restarted (author).

**1 Dec 00:25:** no change; workers still down since 19:44–20:12. D.3a a02 campaigns and G.5 breakout audits-wave1 complete, waiting for Compute. Incident: the coordinator scratchpad worktree `coord` lost its `.git` link and most files at ~00:03 (cause unknown; not a repo change); remote `coord/coordinator` intact; damaged copy moved to `scratchpad/_to_delete/coord-damaged-20261201T0003`, worktree recreated; `git worktree prune` also dropped stale registrations of already-missing worker scratchpad worktrees (metadata only). Daily digest for 30 Nov sent to the author.

## Recovery patrol (1 Dec 03:15)

Holder confirmed. Workers restarted by the author (~03:00): Compute, Local, Writer panes active. Outage 30 Nov 19:44–~03:00 (Codex routing / DeepSeek transport). **During the outage:** no deliveries, no merges, no STOP; `main` unchanged at `d8e8dc61`. **Remote state by job/record:** D.3a a02 campaigns complete 22:11:33Z (driver_rc 0, 49/49, leases released); G.5 breakout audits-wave1 attempt-1 engine_rc 0, no stop; nothing running on TASL-2 or under `zli538` on Ada at 02:07Z (Ada cards 2, 7 in use by other users). No duplicate risk. → `compute/20261201-01` (G.5 seal + next step, D.3a a02 admission receipt; no audit before R1-D3A-TERMINAL-AUDIT).
**Blockers, owner, release condition:** D.3a terminal audit — author (sign the addendum) + Compute (admission receipt; deepthought conditions at launch). C(b) — author (approve the reissue) then coordinator publishes, Compute launches outside the D.3a audit window. P.4 phase 2, arms, D.3b — G.5 completion (Compute, standing card). Writer — evidence releases.
**Overleaf:** no Overleaf sync receipt found on `coord/writer` or in the manuscript records → **unknown**. Published manuscript revision `caafcae1` (GitHub `paper_B_manuscript` `main`).
**Scheduled patrol:** cron `cb88a0cd` (minutes 7 and 37) still active.

**03:45:** author signed both. (1) D.3a addendum published `02180f04` (note `8e4d206a…`, only approved/signed_by changed; R1-D3A-TERMINAL-AUDIT binds note path, sha and code `c577cd8f`); the launcher's `_authority` check with the runbook overlay PASSES against published main. (2) C(b) reissue merged and signed `236528574` (note `e4a3e2b6…`; archive byte-identical to attempt 1's `71888e00…`; second B-LAUNCH row; PLAN-reading tests pass once committed). → `compute/20261201-02` (audit after the reviewed a02 admission receipt, comfortable margin; C(b) off deepthought during the audit). No open author items.

**04:25:** D.3a a02 admission receipt merged (`577fadab8`; PASS 9.30 %; review r2 ACCEPTED WITH MINORS at 02:51:18Z). **D.3a terminal audit RUNNING** on deepthought since GO 02:52:38Z (after the accepted review), pre-GO load 1.35/40, 16 single-thread workers, run PID 2842844, cotenancy every 5 s, first samples ok. G.5 breakout wave 1 sealed, wave 2 running. C(b) held behind the audit (deepthought exclusion). Next: audit completion and seal (~1–9 h), then G7 outcome table and the one-time D.3a analysis.

**05:25:** **D.3a terminal audit sealed and accepted** (`a72b3026`): rc 0, 1 h 03 m, no STOP, seal 19,080/0, g7_rows 7,934. → `compute/20261201-03`: G7 outcome table + all validations now; the single `d3_analysis.py` run only after a coordinator GO (it runs once). C(b) may now use deepthought (audit finished) — under `compute/20261201-02`, Paper B priority.

**05:55:** C(b) reissue launched 04:04:36Z (after the audit finished 03:55:56Z); 04:23:40Z root 62000 failed on a lost Mac `-R` forward (APIConnectionError) → preserved under `_infra/`, re-attempted per the signed route-R1 clause, root 62000 re-sealed, 62001 running. Asked Compute for exact restoration/start timestamps and a per-root forward check. `compute-20261201-03-d3a-g7` branch pushed, not yet reported.

**06:30:** G7 outcome table merged (`3db9df1ac`; 882 rows, §8 validation PASS, review r2 ACCEPTED WITH MINORS). **GO issued for the single D.3a analysis** (`compute/20261201-04`) after verifying table sha `85c28272…`, pre-declaration, analysis script sha = note's `e10118d3…`, `--d3b-not-run not_started`. C(b) at root 62008; G.5 breakout audits-wave2 running.

**06:55:** **D.3a analysis ran exactly once** (branch `compute-20261201-04-d3a-analysis` @ `7312f62c`: one invocation 05:42:15–16Z, rc 0, clean `421559da`, script sha = note, output `d3_analysis_20261201.json` sealed) — awaiting the record review and report; the coordinator relays the result to the author after merge. **C(b) roster complete** (branch `compute-20261201-02-paperc-b-roster` @ `71581109`: 12/12 roots rc 0 after the one preserved lost-forward re-attempt) — awaiting review. With C(a) done, R1-PAPERC-CORE becomes the next Paper C step once C(b) is merged.

**07:30 — D.3a result (published `12e35a74`; analysis run once, review r2 ACCEPTED @ 2ab1e929; output `d3_analysis_20261201.json` sha256 `e4218377…`).** Family D.3a, 8 contrasts, Holm step-down two-sided α = 0.05, 126 paired instances × 7 nodes, df 119, units σ_node: **no contrast rejected.** Estimates (SE; raw p; Holm p): A0R−A0 −0.007 (0.034; 0.83; 1.0); A2−A0R −0.033 (0.068; 0.63; 1.0); A1−A0 −0.078 (0.074; 0.29; 1.0); A2−A0 −0.040 (0.072; 0.58; 1.0); FIXR3−A0 −0.268 (0.104; 0.012; 0.085); EGATE−A0 −0.271 (0.105; 0.011; 0.085); LADDER−A0 +0.197 (0.109; 0.073; 0.40); LADDER−A2 +0.237 (0.128; 0.066; 0.40). Design MDE (80 % power) 0.32 σ first step / 0.25 σ last step. Reading: `rule_gain: none`, `learned_gain: not_run` (D.3b), headline row 5 for every gate verdict. Absence of a demonstrated gain is not evidence of no effect. D.3b waits for the arms freeze (G.5 → T1 release → arms). **C(b) roster merged** → `local/20261201-01` (R1-PAPERC-CORE compilation and decision memo).

**07:55:** C(b) sealed readout merged (`181590385`; Compute did it at Local's request, read-only). Local's R1-PAPERC-CORE input blocker cleared; memo in progress (`local-20261201-01-paperc-core` @ `4710a7fb`; (a) stakes predicate PASS for both digits modes and tabular append-only, below both criteria for tabular-no-memory and the OpenML controls). G.5 breakout audits-wave2 running.

**08:25:** Paper C core decision memo merged (`b0b336f84`; ACCEPTED @ 7843aae3) → author decision in AUTHOR.md (recommend option 1: digits-only E2 development relevance check). G.5 breakout audits-wave2 running; Paper B otherwise waits on G.5 → T1 release → arms.

**09:50:** G.5 breakout audits-wave2 457/1000; node 7 launch-ready. Workers otherwise idle → `writer/20261201-01` (fill D.3a results from the published analysis JSON; D.3b/gate stay placeholders). Author item: Paper C core decision.

**11:00:** Writer D.3a results (`14adae5b`): every number verified against the JSON; one regression — readings row 5 softened against rev 7 §7.4 → `writer/20261201-02` restore verbatim. Author informed of the wording tension (options in AUTHOR.md). G.5 breakout audits-wave2 588/1000 (node-6 seal simply waits for the wave; node 7 next).

**11:30:** D.3a results published in the manuscript: `paper_B_manuscript` `main` `fe320600` (writer -01 `14adae5b` numbers verified + -02 `8c895799` row 5 restored verbatim); both drafts build (exit 0, no undefined refs); research pin advanced via merged branch `coord-manuscript-pin-20261201` → `main` `b17e5aa8`. Author items: Paper C core decision; D.3a reading wording (A/B/C). G.5 breakout audits-wave2 running.

## Paper B submission dependencies (reconciled 1 Dec 12:50; adopts the author's coordinator draft card)

**Evidence on `main`:** D.3a analysis (run once) `docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json` sha256 `e4218377…` (merged `12e35a74`); terminal audit `a72b3026`; G7 table `3db9df1a`; manuscript pin `papers/manuscript` → `fe320600` (`b17e5aa8`). Author decisions `7ce54fc5`: R1-D3A-READING-B, R1-PAPERC-CORE-OPTION1.

| Step | State | Owner — next action | Release condition |
|---|---|---|---|
| G.5 main note | sealed (06:53Z): 7 main nodes; node 8 excluded by STOP (R1-G5-NODE8-EXCLUDED). Addendum 1 Titanic: wave 1 PASS (chunk 1 sealed), campaigns-wave2 running; then addenda 2, 3, 4 | Compute — standing `compute/20261128-24` | each node seals; no STOP |
| T1 train/dev release | row + procedure prepared (`local/20261130-10`, merged) | Local renders the exact release row → **author signs** → Compute runs release + receipt | G.5 main + admitted addenda sealed; tails amendment published |
| P.4 phase 2 (A5 SFT) | data path, per-suite logging, early label-free preflight done | Local finalizes the note at the launch commit → final preflight (Compute) → **author signs** (≈535 GPU-h) → Compute on Ada | T1 release receipt |
| A3 fit/selection/calibration | environment PASS (`compute/20261130-04`) | Local binds, Compute runs | T1 release receipt |
| Arms-frozen record | `r1/c3/arms_freeze.py` on main | Local assembles, coordinator publishes | A3 + A5 sealed |
| C1 read; one offline gate read | separate explicit release/proof requirements | coordinator opens authorized partitions; Compute CPU path | arms frozen; their own authorizations; gate power stated with assumed effect and sample sizes |
| D.3b (A3/A5 closed loop) | note draft binds R1-D3B-SIDECAR; same-job smoke spec reviewed; A5 integration merged | Compute same-job smoke → Local final note → **author signs** → Compute on Ada | arms-frozen record (gate verdict not needed, R1-D3B-UNCONDITIONAL) |
| A6 | separate gate condition + entry authorization | author | passing gate + its own approval |
| Descriptive references | HPO-REF `local/20261127-15` (runner published, awaits its signed stage launcher); D.3c `local/20261130-04` (pre-declaration draft) | resume when ready | own prerequisites; enter at assembly when complete and reviewed (R1-STEP-ORDER) |

**Desk units dispatched (parallel):** `local/20261201-02` D.3a mechanism coverage (first for Local); `writer/20261201-03` D.3a wording and results (first for Writer; A0 duplicates = unmeasured until -02); `writer/20261201-04` theory/proof crosswalk (Writer standing in for Design — no Design worker running); `local/20261201-03` Paper C digits E2 stage design (second for Local; no collection before the author's stage authorization). The author's runbook edit and the five drafts are still unpublished in the author's checkout; the cards quote the needed text.

**13:10:** `writer/20261201-03` published: manuscript `0929ccb4` (tier-D: every usage figure and contrast checked against the JSON; row 5 verbatim + disclosed qualification; 0.323 sd(D) with assumption; A0 duplicates unmeasured), both builds exit 0; pin advanced via merged branch → `main` `d21e297f`. `writer/20261201-04` proof crosswalk: independent tier-E theory review running (coordinator subagent). Local on `-02` (no delivery yet). G.5 breakout chunk 1 65/279.

**13:30:** theory crosswalk independent tier-E review: ACCEPTED WITH MINORS @ 2fcb13da (no mathematical error; minors: stale proof-status note, exact R1-PROOF-POLICY labels, explicit D.3 non-application + no 'Paper C', two proof wording items) → `writer/20261201-05` (fix + rebase onto 0929ccb4); review kept at `reviews/WRITER_20261201_04_THEORY_CROSSWALK_REVIEW.md`.

**13:55:** merged `local/20261201-02` (D.3a mechanism coverage: A0, FIXR3, EGATE duplicates unmeasured; ACCEPTED @ a4185d1a) and `local/20261201-03` (Paper C digits E2 stage design, unsigned; ACCEPTED @ 8686b90d) at `eaa74679`; theory crosswalk published: manuscript `75096b78` (both builds exit 0) + research crosswalk/review, pin → `e437763f`. Coordinator spot check of the changed theory statements: changes since 2fcb13da limited to status wording and the five minors. Author item: Paper C E2 stage scope (recommend A). Remaining manuscript TBDs: the coordinator-spot-check note (done, recorded here) and the author's disclosure wording. G.5 breakout chunk 1 running.

**14:20:** Writer's mechanism-coverage manuscript update published: manuscript `2e093a38` (tier-D: usage, Y(w) means, duplicate totals = JSON means × 126, last-improving-run from the published G7 field; clean merge onto the theory changes; both builds exit 0); pin → `main` `d88cbf16`. Compute: G.5 breakout chunk 1 124/279, node 7 preflight PASS (report on a side branch again → reminder). Author item: Paper C E2 stage (recommend A).

**14:50:** G.5 node 6 (`mlgym_breakout_minatar`) sealed, 1000/1000 audit runs ok; node 7 `mlgym_houseprice` campaigns-wave1 launched (CPU node on TASL-2 cpus 0–7). Compute reports are back on `coord/compute` (rounds 19–21 published). Remaining G.5 main: houseprice, autoresearch; then addenda 1–4. Author item: Paper C E2 stage.

**15:00:** author chose Paper C E2 stage option A → R1-PAPERC-E2-STAGE-A (`157888da3`): pilot scope + ceiling approved, fork component later. → `local/20261201-04` (pilot implementation, registry extension + disjointness checker, pins, resource window yielding to Paper B, unsigned launch authorization; review; no job). G.5 node 7 houseprice running.

**16:35 — two G.5 issues.** (1) **S13 locks (evidence-admission hold):** verified at 15:20Z the running houseprice campaigns-wave2 holds only `gpu0.lock`; `cpus-0-3`/`cpus-4-7` locks untouched since 27 Nov → earlier TASL-2 attempts may share the omission. → `compute/20261201-05` (hold locks now; read-only audit of every attempt; no admission of houseprice wave-2 pending the author). Author item drafted (decision after the audit). (2) **Node 8 STOP 15:** AR prerequisite completion record never carded (coordinator miss) → `compute/20261201-06` (AR REL-T1-G1B copy) + `local/20261201-05` (completion record, review); coordinator publishes. Also merged: Paper C E2 pilot implementation (`b732de8f`; full suite no new IDs; Paper C tests 45/1) — launch authorization to the author next.

**17:05:** merged the S13 audit (`dfd61335`): 28/28 completed G.5 TASL-2 attempts lacked the CPU-set leases (code gap; operator holder since 15:31:58Z); no overlap with own or expansion jobs; other users unknown → author decision (recommend A: admit with disclosed deviation). AR REL-T1-G1B copy merged (ACCEPTED @ a86c9aa9) → `local/20261201-05` can assemble the G5-ARPEND A record. G.5 houseprice campaigns-wave2 finished 15:29:53Z (admission held).

**17:55:** merged AR P10 basis (`local/20261201-05` part 1; recommends Gaussian) and the E2 pilot binding receipt (PASS, no note change) at `2bece5e3`. G.5 node 7 houseprice sealed 16:40Z; the operator released the S13 leases after it (no G.5 job running); every next G.5 TASL-2 job re-takes all three. Author items now: (1) S13 disposition (recommend A), (2) AR P10 (recommend Gaussian), (3) sign the E2 pilot. Node 8 waits on (2) + the completion record; T1 release path waits on (1) and the remaining G.5 nodes/addenda.

**18:25:** G.5 node 8 blocked (STOP 15) and Compute reported no runnable card → `compute/20261201-08`: run addenda 1–4 serially from their clean launch bases while node 8 waits (addenda code takes all three S13 leases; verify in each launch record). Author items: S13 disposition, AR P10, E2 pilot signature.

**19:25:** G.5 addendum 1 `mlgym_titanic` launched (TASL-2 CPUs 12–15, base `88edb84f`, own TASL-7 proposer; main-run proposer stopped and sealed; job pid 255281 holds `gpu0`, `cpus-0-3`, `cpus-4-7`, `cpus-12-15` leases). Addenda 2–4 pre-verified (strict, K = 10). Compute's report again on a side branch (`coord-compute-report-20261201-26`). Author items unchanged: S13, AR P10, E2 pilot.

**19:45:** author decided all three: S13 → admit with disclosed deviation (R1-G5-S13-DISPOSITION); AR P10 → Gaussian (R1-G5-TAILS-AR); E2 pilot signed (R1-PAPERC-E2-PILOT-LAUNCH; note `59c25531…`, review lines and hashes verified). → `local/20261201-05` binds P10 into the completion record; `compute/20261201-09` launches the pilot within Paper B priority. Houseprice wave-2 and the 28 attempts are admissible (deviation to be disclosed in the G.5 seal record and the paper's deviations table). No open author items.

**20:35:** G5-ARPEND A completion record published (`0def3974`); coordinator ran `check-ar-record` from `2178bc6e`: rc 0, tails gaussian → STOP 15 cleared; node 8 next after addendum 1 (operator holds the CPU leases). Writer's S13 disclosure published (manuscript, pin → `53b4c98e8`). Compute: E2 pilot launch card pending pickup.

**21:55:** Paper C E2 pilot RESOURCE STOP (a01, forward_unavailable 20:19Z): 20/60 roots, relevance unevaluated, 413 calls / 1,344 CPU; sealed, review ACCEPTED. New attempt needs a reissued note + author signature → `local/20261201-06` (route hardening, reissue draft with remaining-ceiling caps, option sheet). Author informed (result). G.5 addendum 1 audits-wave1 chunk 0 running; node 8 after addendum 1.

**22:55:** E2 reissue desk unit merged (`4387510f9`; route hardening, unsigned a02 draft, option sheet) → author decision (recommend A). G.5 addendum 1 audit chunk 0 running; node 8 after addendum 1.

**2 Dec 00:20:** G.5 addendum 1 audits-wave1 chunk 0 213/319, all ok; node 8 base re-verified. Daily digest for 1 Dec sent to the author. Author item: Paper C E2 reissue (recommend A).

**02:15:** author: Paper B first; switch order fixed in STATE and `compute/20261202-01` (supersedes `-08`'s order). Titanic chunk 0 at 307/319 (01:05Z), all four leases held; an idle tmux `…titanic-a2-20261202` has no job (Compute to explain). New cards: `local/20261202-01` T1 release checklist (first), `writer/20261202-01` claim sheet (first), E2 reissue (R1-PAPERC-E2-REISSUE-A, `2874868c`): `local/20261202-02` and `compute/20261202-02`, both behind Paper B work.

**02:25:** T1 release checklist merged (``; ACCEPTED @ dd864951). Missing before the author's release signature: verified node receipts + attempt ledgers (sealed nodes → `compute/20261202-03`, read-only), node 8 + addenda 1–4 execution and seals, P11 C15 assembly and release coverage (Compute), frozen tails amendment and exact package review (Local). Compute alive, waiting for Titanic chunk 0 to finish (then node 8).

**02:35:** T1 release checklist merged (`aeb0ee48`; ACCEPTED @ dd864951). Missing before the author's release signature: verified node receipts + attempt ledgers (sealed nodes → `compute/20261202-03`, read-only), node 8 + addenda 1–4 execution and seals, P11 C15 assembly and release coverage (Compute), frozen tails amendment and exact package review (Local). Compute alive, waiting for Titanic chunk 0 to finish (then node 8). **Incident (tooling):** a second coordinator scratchpad worktree (`b23`) lost its `.git` link file (the first was `coord` at ~00:03 on 1 Dec); admin dirs intact, remotes intact, nothing lost; damaged copy moved to `scratchpad/_to_delete/b23-damaged-20261202`, merges now from a fresh worktree `m2`. Cause unknown (not a repository change).

**02:55:** node 8 running (verified on TASL-2/TASL-7). Merged (`79d036ca`): Writer claim sheet (tier-D PASS; 17 pending rows blank) and Compute's verified seal receipts for sealed main nodes (ACCEPTED WITH MINORS). E2 a02 implementation (`local/20261202-02`, ACCEPTED @ 68f3aa8d) — full suite running. Compute's report is overdue on `coord/compute` (asked, plus the held HTCondor job 760186).

**03:30 — tooling incident, cause found:** files in the coordinator's `/private/tmp` scratchpad are being removed by the OS tmp cleanup (test scripts `full.sh`/`full9b.sh` gone, the harness checkout emptied, earlier the `.git` link files of two worktrees). Nothing in the repository or on the remotes was affected. Durable coordinator tooling now lives in `~/.paperb-coordinator/` (harness worktree at `9bb41680` from `~/Documents/autoresearch_harness`, base/merge worktrees, `full.sh`); merges continue from fresh worktrees. Compute's 02:50 report: node 8 campaigns-wave1 running; Titanic chunk 0 sealed; a chunk-1 auto-launch was refused pre-run (no run, no attempt) per the switch order; 29 sealed attempts all `engine_rc 0`. E2 a02 implementation suite re-running (one Paper C test needs `openai`, environment-only).

**04:00 — STOP (evidence): premature audit-value exposure.** Compute's report `reports/20261202-04-round.md` line 30 (`f9f5acfb`) printed node 8's first audits-wave1 row incl. label seed 7001's raw value; Local stopped and reported. Verified without re-printing the value; no other exposure in Compute's 30 Nov–2 Dec reports. → `compute/20261202-04` (metadata-only reporting, redact the current file, account for the read), `writer/20261202-02` (did Writer read it). Author decision in AUTHOR.md (recommend A: keep node 8 labels, disclose). Node 8 audits-wave1 chunk 0 keeps running. E2 a02 suite: only the three known TASL flakes differ (rerun alone pending).

**04:10:** merged E2 a02 implementation (`5f518a9d`; ACCEPTED @ 68f3aa8d; full suite: only the three known TASL flakes differ, each passes alone twice). Next for E2: Compute's supervisor/watcher + failure-injection preflight (`compute/20261202-02`, behind Paper B), then the a02 launch note to the author. `local/20261202-03` openai importorskip (low).

**04:20:** exposure containment done: line 30 redacted on `coord/compute` (`325607d1`; verified no numeric value remains on that line); Compute's account: the row was read on TASL-2 at ~02:33–02:35Z by its status probe; no other audit value in its pushed reports/captures; metadata-only from now on. Writer confirms it opened the report (03:40) and copied nothing. Author disposition pending (recommend A).

**04:55:** merged `local/20261202-03` (openai importorskip; review ACCEPTED; E2 tests 23 passed / 9 skipped here) at `d15d8306c`. Node 8 audits running; author disposition on the exposure pending (recommend A).

**05:25:** node 8 audits-wave1 chunk 0 running (attempt-1; metadata only). Compute worker: CLI rounds exceed the 20-min limit (retry 3/3) while debugging the E2 route preflight on deepthought2 → card note: short rounds, G.5 first, one E2 step per round. If the supervisor stops Compute, the author restarts it (optionally with a longer `--compute-timeout-minutes`). Author item: exposure disposition (recommend A).

**05:55:** node 8 audits-wave1 chunk 0 42/70 (32 ok / 10 divergent tally; metadata only), no STOP; next: wave checks → campaigns-wave2. E2 brief-loss failure-injection preflight STOPped (supervisor restarted the `-L` hop but legs did not re-verify within 20 s; watcher revoked earlier) → `compute/20261202-05` diagnose/fix/review/re-run, behind Paper B. Author item: exposure disposition (recommend A).

**08:25 — node 8 STOP (node-class).** STOP 3 (ran-of-valid 9/80 < 0.25) and STOP 9 (audited 6 → 18 projected, outside [100, 200]) at the wave-1 checks; attempt, node and main run sealed; no rerun. Signed note line 59: the arms freeze waits only for un-STOPped nodes. Author item: confirm exclusion (A), which also closes the earlier audit-value exposure (replaced that item). Titanic chunk 1 running. E2 recovery fix R4 ACCEPTED WITH MINORS (merge after checking).

**08:55:** E2 route recovery fix merged (`f3dc7fe1`; R4 ACCEPTED WITH MINORS; suite clean apart from known flakes, each passing alone). Next E2 step: re-run the failure-injection preflight (Compute, idle time). G.5: Titanic chunk 1 running; author item: confirm node 8 exclusion.

**09:25:** author: node 8 excluded by its STOP; exposure recorded → R1-G5-NODE8-EXCLUDED (`3dd32543`). → `local/20261202-04` (release package without node 8, disclosures), `writer/20261202-03` (deviations table). T1 release now waits on: Titanic + addenda 2–4 seals, P11 C15 assembly/release coverage, the frozen tails amendment, the exact package review — then one author signature. No open author items.

**10:10:** merged T1 release prep without node 8 (`local/20261202-04`, ACCEPTED), the E2 failure-injection preflight PASS + review (`43c0e416`), and published Writer's node-8 disclosure (manuscript `3ca2ad88`, pin → `ab449229`). Titanic campaigns-wave2 running. → `local/20261202-05` renders the exact a02 note (after Paper B cards). No open author items.

**10:55:** merged the exact unsigned E2 a02 note (`180fdaf1`; ACCEPTED) → author signature item. G.5 Titanic campaigns-wave2 3/8; addenda 2–4 bindings verified.

**11:25:** published Writer's A2 − A0R contrast correction (the results prose had rendered the A2 − A0 value; now −0.033 [−0.167, +0.101], matching the JSON): manuscript `bf572f45`, pin → `ce3890ef`. Titanic campaigns-wave2 4/8. Author item: sign E2 a02.

**15:35:** author signed E2 a02 → R1-PAPERC-E2-PILOT-REISSUE-LAUNCH (`4182b11f3`; note `ed47ae22…`; review and preflight binding lines, hashes and the preparation row verified against the runner's checks). → `compute/20261202-06` launch within Paper B priority. G.5 Titanic audits-wave2 chunk 0 at 148/319. No open author items.

**17:55 — STOP (Paper C): E2 a02 `WindowClosed`** at 16:33Z after 1 partial root (a manager call crossed a route interruption — ambiguous by design); 1 call / 1 CPU; route closed; no G.5 impact (Titanic audits-wave2 chunk 0 298/319). Third Mac-route interruption in two days. Author decision (A stop / B restricted forward key + a03 / C re-issuable interrupted calls); recommend B or A. Record merge after its review.

**18:05:** author chose E2 option B → R1-PAPERC-E2-ROUTE-KEY-B (`56de2694`). Waiting on the author to install the restricted forward key (steps in AUTHOR.md); then `compute/20261202-07` verifies the direct route and `local/20261202-06` prepares a03 (both behind Paper B).

**19:25:** new branch `author/20261202-e2-a03-deepthought2` (`84c94338`, committed by Codex) proposes a03 fully on deepthought2 (L40S, local server) with a conditional launch pre-approval and supersedes the key route; held for the author's confirmation in session before any card or PLAN change. G.5 Titanic audits-wave2 chunk 1 running normally.

**21:00:** author confirmed a03 same-host on deepthought2 → R1-PAPERC-E2-A03-DEEPTHOUGHT2 (`3db387b7`); key route and `compute/20261202-07`, `local/20261202-06` superseded → `compute/20261202-08` (same-host preflight), `local/20261202-07` (rebind + exact note). Launch needs the author's signature on the exact note. The author branch `author/20261202-e2-a03-deepthought2` is not merged (its pre-approval text is not adopted). G.5 Titanic audits-wave2 chunk 1 running.

**22:55:** E2 a03: Local's runner rebind accepted; Compute's same-host preflight PASS on attempt 6 (empty L40S card 0; machine-timed revocation 5.76 s) but the review recheck (r3) is NOT ACCEPTED — Compute revising; nothing merged. G.5 Titanic audits-wave2 chunk 1 running. No author items.

**23:25:** a03 same-host preflight merged (`082ac52d`; R4 ACCEPTED). Local's a03 runner (ACCEPTED) — coordinator full suite running sequentially before merge. Local to render the exact a03 note. G.5 Titanic audits-wave2 chunk 1 running.

**23:55:** a03 runner: coordinator's sequential full suite base vs merge identical (79F/27E both; no flake this time); E2 tests 79 passed / 9 skipped; runner review ACCEPTED at code `b4f14a2b` (no code change after). Merge held until the exact a03 note on the same branch passes its tier-E review (requested 23:39), then merged together and brought to the author.

**3 Dec 00:20:** G.5 Titanic audits-wave2 chunk 1 sealed, chunk 2 running. a03 note tier-E review pending (Local holding). Daily digest for 2 Dec sent to the author.

**01:30 — coordinator miss:** Local's 23:39 report asked the coordinator to route a fresh tier-E reviewer to the exact a03 note (`local-20261202-07-e2-a03-exact-note` @ `dedd2e04`); I recorded it as "pending (Local holding)" for two rounds instead of routing it. Routed now: an independent reviewer session writes `docs/r1/reviews/PAPERC_DIGITS_E2_A03_BINDING_REVIEW_20261202.md` on branch `review-20261202-07-e2-a03-binding`. Then Local fills `review_sha256`, I merge runner + note + spec + review together and bring the note to the author. G.5 Titanic audits-wave2 chunk 2 at 55/319; Compute reports addenda 2–4 preflight PASS.

**01:45:** a03 binding review ACCEPTED (`review-20261202-07-e2-a03-binding` @ `3d8f7021`; review sha256 d811a67b…; code under note = reviewed runner; E2 tests 29 passed / 9 skipped; simulated publication passes `authorize()`). Local fills `review_sha256`; then merge together and the note goes to the author.

**02:30:** merged a03 runner + spec + preflight binding + binding review + exact unsigned note (`ef34c2e6`). Author item: sign the a03 note. G.5 Titanic audits-wave2 chunk 2 85/319.

**04:25:** G.5 addendum 1 (Titanic) appears sealed: Compute pushed `compute-20261203-01-addendum1-seal-receipts` @ `99c1a963` (T1 release node receipt + attempt ledger, docs only) — no review yet, no report on `coord/compute`; merge after its review. Next per the switch order: addendum 2 (MetaMaze). Author item open: a03 signature.

**04:55:** merged G.5 addendum-1 (Titanic) seal receipt + attempt ledger for the T1 release (`993e3288`; review ACCEPTED WITH MINORS M1–M5, no value change). Titanic done. Addendum 2 (MetaMaze) campaign running. T1 release still waits on addenda 2–4 seals, P11 C15 coverage, the frozen tails amendment and exact package review. Author item: a03 signature.

**05:55 — STOP (Paper B G.5):** addendum 2 MetaMaze `campaigns-wave1` timing STOP (run median above the R1-G1B-TIMEOUT basis; author decides); sealed; no audits; review PASS WITH MINORS. Author decision A exclude / B re-base and rerun / C exclude now, rerun later; recommend A. ETTh1 addendum 3 campaigns-wave1 running.

**12:30 — STOP (G.5 addendum 3 ETTh1):** sealed with the signed-rule **G5-DIV A node STOP** (E5 divergence on audited label-seed proposals above 0.2) → no T1 label by rule (no author decision needed). Seal receipt + review (ACCEPTED WITH MINORS; final tip confirmed) merged `0c9fcc8e` (octopus: deliverable 0c0cf5b7 + review 4be2b634). Forest Cover addendum 4 campaigns-wave1 running (last G.5 node). T1 node set so far: 7 main + Titanic (+ Forest Cover if it passes); node 8, MetaMaze (pending author), ETTh1 out.

**14:00:** author signed E2 a03 and chose MetaMaze A. Published `e62be027`: `paperc_digits_e2_pilot_a03_20261202.md` (11124e32…), rows R1-PAPERC-E2-A03-LAUNCH and R1-G5-METAMAZE-EXCLUDED; unmodified `authorize()` passes on published main. Cards `compute/20261203-03` (a03 launch after its pre-dispatch checks) and `local/20261203-02` (T1 release node set: 7 main + Titanic + Forest Cover if clean). G.5 Forest Cover campaigns-wave1 running. No author items open.

**14:25:** merged `local/20261203-02` T1 release preparation after the MetaMaze and ETTh1 STOPs (`9560d26a`; tier E ACCEPTED at 0aff4eae; proposals only). Waiting: Forest Cover seal, P11 C15 coverage, exact package review; E2 a03 pre-dispatch checks (Compute). No author items.

**15:05:** E2 a03 **launched** on deepthought2 (Compute 14:31; launch record R2 ACCEPTED, merged `211b9cdc`); 7 roots running at 14:45. Writer's stop disclosures: manuscript main `edfb9ebb` (merge of f0b5481b, coordinator tier-D review), pin advanced + claim sheet merged `2946073a`. Forest Cover campaigns-wave1 3 of 4 instances. No author items.

**17:55 — STOP (G.5 addendum 4 Forest Cover): timing STOP** (as MetaMaze), sealed, no audits; record merged `6e2aa020` at the reviewed commit 7c6b5657 (Compute's later interpretive sentence 396f329d not merged — the disposition is the author's). G.5 finished. Author decision A/B/C, recommend A. **E2 a03 completed**: 60/60 roots, 1,200 calls / 3,880 CPU, seal verified, readout relevance pass (89.7% [87.5, 91.5] of 1,200), result merged `6e2aa020`; `local/20261203-03` folds it into the Paper C core record.

**18:30:** merged Paper C core memo with the a03 readout (`d6f221a2`; tier E ACCEPTED). Carded `local/20261203-04` (A/A restore package prep, no collection, behind Paper B). Compute pushed `compute-20261203-06-addendum4-seal-receipts` (unreviewed). Author item: Forest Cover A/B/C.

**19:00:** merged Forest Cover T1 release-input receipt (ACCEPTED WITH MINORS; disposition open) and Paper C A/A preparation STOP (`456ecbc3`). Author items: Forest Cover A/B/C (rec. A); Paper C A/A reference scope A/B (rec. A).

**19:30:** merged four G.5 addendum run-final seals (`247a59b7`; ACCEPTED WITH MINORS). **P11 C15 blocked** (no named rehearsal authority) → `local/20261203-05` (rehearsal spec, desk) + author confirmation of the synthetic + label-free reading. Author items: Forest Cover A/B/C; Paper C A/A; P11 C15 reading.

**20:55:** merged the C15 rehearsal spec (`cdeb0bcb`; tier E ACCEPTED at fa155bef; proposal only). Compute runs it after the author's confirmation row. Author items: P11 C15 reading; Forest Cover A/B/C; Paper C A/A.

**4 Dec 02:40:** author confirmed the P11 C15 rehearsal reading, chose Forest Cover A and Paper C A/A A. Published `055d2601`: R1-G5-P11-C15-REHEARSAL (SPEC sha256 b18c552b…, accepted tip fa155bef), R1-G5-FORESTCOVER-EXCLUDED (affirmative wording; passes the package's `require_forest_exclusion` and `author_cell` checks), R1-PAPERC-AA-REFERENCE-A. **T1 node set final: 7 main + Titanic.** Cards: `compute/20261204-01` (C15 rehearsal, both lanes), `local/20261204-01` (release package + frozen tails amendment, node set closed), `local/20261204-02` (Paper C A/A adapter + bindings, behind Paper B), `writer/20261204-01` (Forest Cover disclosure). Workers' 02:07–02:24 reports: idle, no deliverables. Daily digest for 3 Dec sent to the author. Next: C15 execution record → independent coverage review; tails amendment + package review → T1 release entries to the author in one batch. No author decisions open.

**4 Dec 20:30 — coordinator outage 02:40–20:05:** my tmux pane sat on a bug-report dialog; workers delivered by 04:30 and idled ~16 h waiting for publication (Compute flagged it each round). Recovered: merged C15 record + coverage review (ACCEPTED WITH MINORS @ 09574f9e) and the T1 release package + exact unsigned signing batch (ACCEPTED @ 6100e60d) → `e6323546`; manuscript `13709597` (Forest Cover disclosure, tier D) + claim sheet → pin merged `76c4d18d`. Paper C A/A adapter + inert preflight (ACCEPTED) — full suite base vs merge running. **Author item: sign the T1 batch** (three entries). Next after A/A merge: card Compute for the A/A Paper B-safe window + inert preflight (behind T1 release).

**20:55:** Paper C A/A adapter + inert preflight merged `a8cda194` (tier E ACCEPTED @ 7840e31c; r1 full suite base vs merge identical failure IDs 79F/27E; paperC base vs merge same 5 pre-existing failures, +5 passed — note: paperC tests need `PYTHONPATH=paperC/src:.` from the repo root; two E-INT modules need torch, not installed here). Card `compute/20261204-02` (window + inert preflight, behind T1). Author item: T1 signing batch.

**21:30:** author signed the T1 batch. Published `3b6abfb0`: frozen tail-law amendment (bytes reproduced, sha256 edcd696a) + dated table "4 December 2026 (a)" with the three reviewed cells verbatim. Unmodified `release_row("T1","traindev")` passes on published main (8 nodes, split v2, amendment edcd696a, test unreleased); reader cell unique bf62e64d. Card `compute/20261204-03` (train/dev release on TASL-2; ahead of A/A preflight). Next: receipt → Local + fresh reviewer → publish → A3/A5, P.4 phase 2, arms freeze, D.3b. No author decisions open.

**5 Dec 12:40 — coordinator gap 23:25–12:21 (no cron job in this session; loop not firing). STOP (T1 train/dev release):** `compute/20261204-03` stopped at `g5_assemble.node_metric()` on the first node — raw-blob SHA-256 vs the signed canonical node-spec digest; all 8 release nodes + AR control match canonically (reproduced independently). No outcome decoded, no receipt; access log unchanged; seal verification hashed `mlab_cifar10`'s attempt archives only. Record r4 + reviews merged `60ddcbfc`. Disposition (coordinator): code defect, not a data or authority problem; the archive hashing was integrity verification under the signed reader scope, with no decoding — recorded, no further action. Card `local/20261205-01` (canonical comparison + metadata preflight before any seal read + package delta). Author: one short confirmation of the corrected pins after review.

**13:10:** holder confirmed. Missed at 21:30/12:22: A/A inert host preflight (ACCEPTED @ 6fe039ab) and exact unsigned launch note (ACCEPTED @ 7ad0ceba) were ready at 21:20 — merged now `61cfff6f`; note to the author. **Local and Writer (Codex) out of quota until 10 Dec 08:27** (panes dead since 01:26/01:48) → `local/20261205-01` (T1 fix) has no worker; author decision A re-route to Compute (rec.) / B Claude subagent / C wait. Compute idle; host owner: TASL-7 NVML mismatch, Ada `/` 98 %. Author items: T1 fix routing; sign A/A note.

**18:15:** author: T1 fix to Compute (reply named both A and B; adopted as A — Compute implements, an independent Claude subagent reviews) and signed the A/A launch note. Published `96c50f3c`: signed note (73cb4434; only `approved`/`signed_by` changed), R1-PAPERC-AA-RESTORE-LAUNCH, R1-T1-FIX-ROUTE; unmodified `authorize()` on published main returns 73cb4434. Cards `compute/20261205-01` (T1 fix, first), `compute/20261205-02` (A/A launch, second). Next: route a Claude tier-E reviewer on Compute's fix tip; full suite base vs merge; package delta → author if any signed cell/pin changes; Compute reruns release.

**18:35:** author reset the Codex quota; coordinator restarted Local and Writer via `tools/start_workers.py --role local --role writer` (both panes live, Codex reading the queue). T1 fix stays with Compute (`compute/20261205-01`, R1-T1-FIX-ROUTE) to avoid duplicate work; Local's queue: no Paper B card open (local/20261205-01 re-routed). Writer: no open card.

**18:55:** Compute delivered the T1 node-spec fix (`compute-20261205-01-t1-node-spec-fix` @ 4694361e, code d0692aa0): canonical digest, whole-roster preflight before any seal read, 8 new tests; claims no signed cell changes; C15 manifest pin changes (8f36c16d → 63635978) and C15 synthetic fixture used raw digests, so C15 re-coverage of the changed executable is needed. Routed an independent Claude tier-E reviewer (branch `review-20261205-01-t1-node-spec-fix`); full suite base vs merge running. A/A launch (`compute/20261205-02`) next on Compute. Likely author item after review: confirm the C15 re-run with a canonical-digest fixture (the C15 row binds companion files at fa155bef).

**19:40:** independent review of the T1 fix: **NOT ACCEPTED @ 4694361e** (`review-20261205-01-t1-node-spec-fix` @ 8732b643). Code fix correct (canonical rule matches the harness at all three pins; 9/9 real blobs; preflight before any seal read). B1: one new test failure in `test_t1_g5_addendum.py` (preflight not mocked); M1: package file edited in place (PLAN cites its sha 13badbba); M2: two pins change → author confirmation. C15 can't re-run unchanged → revised synthetic-lane SPEC + new author confirmation. Cards: `compute/20261205-01` round 2; `local/20261205-02` (C15 re-coverage spec). Author item coming: one confirmation for the changed pins + revised C15 SPEC.

**19:50:** full suite T1 fix base (96c50f3c) vs merge: 83F/27E vs 84F/27E — the only new failure ID is B1 (`test_t1_g5_addendum.py::test_release_routes_mlgym_to_primary_and_1gc_to_own_output`), matching the review. Note: base failures rose 79 → 83 since a8cda194 (pre-existing on main after the signed rows, e.g. `test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan`); to triage after the T1 release.

**20:00:** Paper C A/A **launched** 18:01Z on deepthought2 (attempt 20261204T0000Z-aa01; fresh admission + inert preflight rc 0; first root key 54060 trial-001 ok; no STOP/DEFER). Launch record @ 6ae96e55 unreviewed; two ignored captures missing from Git → follow-up added to `compute/20261205-02`. T1 fix round 2 pending on Compute; C15 re-coverage spec pending on Local.

**20:30:** Compute delivered T1 fix round 2 (`compute-20261205-01-t1-node-spec-fix` @ c538edc4; B1/m1/m3 code+tests, M1 bindings draft restored byte-identical to main, M2 + RELEASE_DELTA.md) → same Claude reviewer doing a delta recheck; full suite base vs merge running. A/A captures force-added (`compute-20261205-02-paperc-aa-launch` @ 5417ef2b, 25/25); launch record still needs an independent review. Local delivered the C15 re-coverage spec (`local-20261205-02-c15-recoverage-spec` @ 0f03693d; tier E ACCEPTED @ 0ab623f3; SPEC sha256 a2eb62cb…; synthetic lane only; placeholders for the published fix commit and candidate manifest). Plan: on fix acceptance merge fix + C15 spec, fill the author cell R1-G5-P11-C15-RECOVERAGE (SPEC sha, accepted tip, FIX_BASE, manifest sha) and send the author one confirmation.

**21:00:** T1 fix round 2 review ACCEPTED WITH MINORS @ c538edc4 (review r2 @ dc7718c6); full suite base vs merge identical failure IDs (83F/27E, +9 passed). Merged fix `18446e06` and the C15 re-coverage spec `c68647c6` (tier E ACCEPTED @ 0ab623f3). Reproduced SPEC sha a2eb62cb, g5_assemble 79fc97d4, candidate manifest ba44d787; FIX_BASE a481d13c (code paths equal to main). Filled cell R1-G5-P11-C15-RECOVERAGE passes `authority.py` on a simulated PLAN (cell text in scratchpad `c15_recoverage_cell.txt`). Author item: one confirmation. Remaining minors (m2, n5–n7) non-blocking. A/A running; launch record review owed.

**20:30:** Paper C A/A **complete: PASS 12/12** (attempt 20261204T0000Z-aa01; 12 references + 12 continuations; no STOP/DEFER/FIDELITY_STOP; final seal 19:03Z; driver rc 0). Result branch `compute-20261205-02-paperc-aa-result` @ 446ccc70 → independent Claude tier-E review routed (`review-20261205-02-paperc-aa-result`). Author item still open: T1 fix pins + C15 re-coverage confirmation.

**21:20:** merged Paper C A/A result `aa777ba2`: PASS 12/12, spend 350/362 of 1,920/492. Compute re-check ACCEPTED @ 269ef1be; independent Claude review NOT ACCEPTED @ 446ccc70 on M1 only (three ignored evidence files) — closed at 269ef1be (coordinator: the three files hash as listed; CAPTURES 57/57). Caveats carried: one continuation restore-only (zero budget); revision paths / manager-call cap unexercised. Card `local/20261205-03` (A/A readout + next-stage draft, behind Paper B). Author item: T1 fix pins + C15 re-coverage confirmation.

**21:10:** merged Paper C A/A readout + paired-fork decision draft (`049673cc`; tier E ACCEPTED @ dc218498, docs only). Correction to my earlier reporting: a03's 89.7 % is the share within 1.0 σ; the memo's primary 0.5 σ share is 74.08 % (889/1,200). Author items: (1) T1 fix pins + C15 re-coverage confirmation (Paper B, first); (2) Paper C paired forks A/B (rec. A, prep only).

**22:40:** author confirmed the T1 fix pins + C15 re-coverage and chose Paper C forks A. Published `5306bb45`: dated table "5 December 2026 (b)" with R1-G5-P11-C15-RECOVERAGE (filled cell; package `authority.py` passes on published PLAN) and R1-PAPERC-E2-FORK-A (preparation only). Cards `compute/20261205-03` (C15 synthetic re-coverage → review → T1 release rerun), `local/20261205-04` (fork prep, behind Paper B). No author decisions open.

**23:00:** Compute delivered the C15 synthetic re-coverage (`compute-20261205-03-c15-recoverage` @ d1d8073e; PASS — both raw-digest controls STOP before any seal open, both positive cases pass; docs only). Independent Claude coverage review routed (`review-20261205-03-c15-recoverage`). On acceptance: merge, then card the T1 train/dev release rerun (compute/20261205-03 step 2). Local on fork prep.

**23:30:** C15 re-coverage coverage review ACCEPTED WITH MINORS @ d1d8073e (independent Claude reviewer reran the lane: rc 0, all verdicts identical; MINOR-1 log missing from Git — not used by the release preflight, which checks the candidate manifest ba44d787). Merged `ab10e2dc`. Card `compute/20261205-04` (T1 train/dev release rerun on TASL-2 with RELEASE_DELTA substitutions; MINOR-1 follow-up after). Next: receipt → Local + independent review → publish → A3/A5, P.4 phase 2, arms freeze, D.3b.

**23:45 — STOP (T1 train/dev rerun, `compute/20261205-04`):** all preflights passed (corrected diff base, C15 manifest ba44d787, node-spec 8/8), then the assembly refused at the signed `t1_table_readings` reading `campaign-divergent delta_hat: refuse` (5/7 main nodes have campaign-divergent proposals; 61 of 1,680; metadata counts only; access log unchanged). Attempt a1 was a driver bug (non-evidence); a2 the STOP. Level 2: author chooses leave_out (rec.) / neg_inf / keep refuse. Routed an independent Claude review of the STOP record incl. amendment scope (`review-20261205-04-t1-rerun-stop`). Also: Paper C fork prep (`local-20261205-04-paperc-fork-prep` @ 68ee5a01; tier E ACCEPTED on static review, conditional on the coordinator's test run) — full suite + paperC tests running.

**6 Dec 00:15:** independent review of the T1 rerun STOP: NOT ACCEPTED @ 0ded70a8 (`review-20261205-04-t1-rerun-stop` @ 3a96cb37). STOP correct; B1 the record's sealed-access account is wrong — the refuse stop (node_rows) comes after read_node opened mlab_cifar10's sealed data (within signed scope); the cited `_access_log.jsonl` is not the reader's log (same mistake in the 4 Dec record). M1: no signature-only amendment — the reading is pinned in the spec field whose sha is sealed in every job record; only route is a reviewed code change (readings from a separately signed amendment) + new C15 coverage + revised package + S8 amendment row. Correction appended to `compute/20261205-04`. AUTHOR decision rewritten (A leave_out / B neg_inf rec. / C 3-node release / D no release) with my correction of "no outcome decoded".

**00:30:** Paper C fork prep test run: r1 full suite identical failure IDs; paperC +1 new failure (`test_cohort_freezes_roster_and_preserves_partial_stop`: frozen seed manifest ≠ regeneration) and the real-harness test SKIPPED (needs harness a3fedbbd). Not merged; round 2 on `local/20261205-04`. Author item: T1 divergent-reading decision (B rec.).

**00:55:** Compute's STOP record r2 (`compute-20261205-04-t1-release` @ cd51bcb2) now discloses the six train/dev reader entries in the real sealed log `sealed_g5/.../ACCESS_LOG.jsonl` (sha fc9427b6) and that read_node opened mlab_cifar10 before the refusal; Compute's review ACCEPTED WITH MINORS (9fcafddc, same filename as the independent review). Independent Claude reviewer asked for a delta recheck at cd51bcb2 under a distinct filename; merge after. Author item: T1 divergent reading (B rec.). Local: fork prep round 2.

**6 Dec 00:40 — incident:** the scratchpad `coord` worktree lost its `.git` link again (scratchpad cleanup at 00:03; `reviews/`, `sheets/` emptied). Nothing lost (last commit 77443cab was pushed). Recreated the coord worktree durably at `~/.paperb-coordinator/coord` (`git worktree add -f`; the stale scratchpad entry is left, not pruned). Created harness worktree `~/.paperb-coordinator/harnessa3` at a3fedbbd for Paper C tests. Deliveries: T1 STOP r3 (`compute-20261205-04-t1-release` @ 14c13106, text-only) → independent delta recheck routed; Paper C fork prep r2 (`local-20261206-01-paperc-fork-prep-r2` @ b76e8738; fixture fix; Local reports 7/7 incl. real-harness test at a3fedbbd) → coordinator test run (fork tests with harnessa3 + full suites) running. Author item: T1 divergent reading.

**00:55:** merged the T1 rerun STOP record r3 + both reviews `d57dd70a` (independent ACCEPTED WITH MINORS @ 14c13106; Compute review 9fcafddc). Coordinator ratified the direct `diagnostics.json` read of campaign-level divergence counts (17 files, three fields) as non-outcome metadata under the signed `table_open` reading. Limit noted: reader-log facts (six entries, fc9427b6) are host-reported. Author item: T1 divergent reading (A/B/C/D; B rec.). Fork prep r2 coordinator tests running.

**01:20:** fork prep r2 coordinator run: `test_e2_fork.py` 7/7 with harness a3fedbbd (real-harness test executed); paperC base vs merge same 5 failures, +7 passed; r1 full suite no new failure IDs (base had one extra flaky `test_t1_g5_job` failure). Merged `f8aea8a6`. Card `compute/20261206-01` (fork inert preflight, behind Paper B). Author item: T1 divergent reading.

**01:30:** merged the C15 MINOR-1 follow-up (`22371c71`; synthetic-lane.log force-added; coordinator verified MANIFEST 16/16 from the tree). Compute: fork inert preflight carded (`compute/20261206-01`), not yet picked up. Local/Writer idle. Author item: T1 divergent reading.

**01:30:** Compute delivered the Paper C fork inert preflight PASS (`compute-20261206-01-fork-preflight` @ fcdb2a85; deepthought2) → independent Claude review routed (`review-20261206-01-fork-preflight`). Then Local renders the exact launch note for the author. Author item: T1 divergent reading.

**01:55:** merged the fork inert preflight + independent review `7c5f408c` (ACCEPTED WITH MINORS @ fcdb2a85; PREFLIGHT sha 7eba3528; GPU hold ~55 h to disclose). Card `local/20261206-02` (exact launch note). Author item: T1 divergent reading.

**02:40:** merged the exact unsigned Paper C fork launch note + proposed R1-PAPERC-E2-FORK-LAUNCH row + review `d3139787` (tier E ACCEPTED @ b300ff5c). Coordinator simulated signed publication in a throwaway clone with a local bare origin: unmodified `authorize()` returned the simulated note digest. Author items: T1 divergent reading (Paper B, first); sign the fork launch note.

**03:25:** no change; workers idle. Daily digest for 5 Dec sent to the author (02:55 round). Author items: T1 divergent reading; sign fork launch note.

**04:25:** no deliveries. Compute stopped our own stale D.3a watcher on deepthought (PID 2462496, dwong, /work/dwong/d3a_audit_20261130/watch.sh, idle since the 1 Dec audit completed; kill -TERM, verified gone) — own process, within rules. Author items: T1 divergent reading; sign fork launch note.

**05:55:** no deliveries. Compute diagnosed TASL-7 NVML: kernel module 580.178.04 vs userspace 580.196.07 → host-owner reboot/module reload (not an agent action); AUTHOR host-owner note updated. Ada `/` 98 % (38 G free). Author items: T1 divergent reading; sign fork launch note.

**10:10:** author chose T1 divergent reading B (neg_inf, code route) and signed the Paper C fork launch. Published `8bc3669a`: dated table "6 December 2026 (a)" with R1-PAPERC-E2-FORK-LAUNCH (signed note 93142c61; only approved/signed_by changed; unmodified authorize() on published main returns 93142c61) and R1-T1-DIVERGENT-READING-B. Cards `local/20261206-03` (readings amendment code + consumers + C15 spec + package delta, Paper B first), `compute/20261206-02` (fork launch).

**10:40:** Paper C fork **launched** on deepthought2 (attempt 20261205T0000Z-fork01; `compute-20261206-02-fork-launch` @ 39d42e5e, launch record; running). Local delivered the T1 neg_inf readings amendment unit (`local-20261206-03-t1-neg-inf-readings` @ 07f901bf; Local-side tier E ACCEPTED @ 7276496e, fast) → coordinator added an independent Claude review (`review-20261206-03-t1-neg-inf`) + full suite base vs merge (running) before merge. Manuscript: Writer's T1 divergence disclosure (1a5cb28c, tier D) merged; pin advanced on main.

**11:10:** independent Claude review of the T1 neg_inf unit: NOT ACCEPTED @ 07f901bf (code 7276496e sound; default refuse byte-identical; fail-closed grammar; consumers decode). M1: G.5 test fixtures read the real origin/main PLAN — 36 tests fail once the amendment is published (reproduced) and would break the C15 diff check; m2: wire encoding ("-Infinity" string, NaN→null) not in the signed text. Round 2 on `local/20261206-03`.

**11:00:** Local delivered T1 neg_inf round 2 (`local-20261206-03-t1-neg-inf-readings` @ 16edac36; Local-side acceptance). Routed the independent Claude reviewer for a delta recheck incl. a repeated simulated-publication run; coordinator full suite base vs merge running. Fork running on deepthought2.

**11:45:** T1 neg_inf round 2: independent review ACCEPTED WITH MINORS @ 16edac36 (simulated publication leaves G.5 test failure IDs unchanged; r2-m1 non-blocking); full suite base vs merge identical (+13 passed). Merged `bd97cbe7`. Built the exact signing set (amendment 6c7c2156, S8 cell, C15 cell with FIX_BASE 7adb9b4b / companions 16edac36) and simulated publication in a throwaway clone with a local bare origin: `authority.py` passes (cell digest 70bc8238). Cells saved in `sheets/T1_NEG_INF_CELLS_20261206.txt`. Author item: one signature.

**12:00 — author delegation (6 Dec, verbatim summary):** prioritize three Qwen4-35B-A3B development experiments (all three); results go to the author, who then decides on the canonical plan and runbook. Took over branch `codex/qwen4-kev-priority-20261206` @ a2574e39 (on bd97cbe7; runbook §2 addition only, 49 lines, 0 deletions, PLAN untouched) → tier D, merged `1171f19f`. Cards (priority 1 → 2): `local/20261206-04` Exp1 protocol/roster/scorer (start now) + `compute/20261206-03` Exp1 Qwen4 serving + forecaster inference (start now; train-row teacher predictions first if they unblock Exp2); `local/20261206-05` Exp2 student package (start now, dummy teacher) + `compute/20261206-04` Exp2 training (blocked on teacher train predictions + package); `local/20261206-06` Exp3 CIFAR-10 paired spec (start now) + `compute/20261206-05` Exp3 servers/resources now, campaigns after the accepted spec. Resource rule: no deepthought2 GPUs (fork), TASL-2 kept for the signed T1 rerun. No other pending item approved; T1 neg_inf signature still open.

**13:32:** woke Local at its idle boundary (TERM to the sleeping worker-rounds process 42626, relaunched via start_workers --role local); it started a round on the new queue. Compute is mid-round (fork); it picks up compute/20261206-03..05 on its next round. Writer not woken (no Writer card).

**13:40:** author signed the T1 readings amendment set → published `4921c787` (amendment 6c7c2156; R1-G5-S8-READINGS-AMENDMENT and R1-G5-P11-C15-NEG-INF verbatim; `authority.py` passes on published main, cell 70bc8238). Card `compute/20261206-06` (C15 neg_inf lane, CPU-only, alongside Qwen4). Author re-issued the Qwen4 directive (pasted): Qwen4 cards to the front of Local and Compute queues, fork keeps running; report owners, first steps, job IDs/log paths; report each result as it lands with numbers and cost; **notify the author when the three results are in**. Pickup: Local is executing (worktree `agent_paper_B-workers/local/.local-round/qwen4-kev-20261206.*`, base full-suite first); Compute read the Qwen4 cards in its current round (pane). Paper C fork sealed COMPLETE (`compute-20261206-02-fork-result` @ 3b9f8f1b; 24/24 points, 48/48 pairs) → independent review routed.

**13:55:** merged the Paper C fork result + independent review `90af5eba` (ACCEPTED WITH MINORS @ 3b9f8f1b): 24/24, 48/48, seal 7,320/7,320; 1,388/9,600 calls, 2,822/4,344 CPU; 3.19 L40S-h (5.8 % of projection); grand means q 0.001114, immediate 0.000168, d 0.000946; behaviour chose discard at 23/24 points. Card `local/20261206-07` (readout, after Qwen4). deepthought2 L40S card 0 now free.

**14:05:** deliveries: `local-20261206-04-qwen4-exp1-protocol` (ACCEPTED @ 5220e2bc), `local-20261206-05-kev-student` (ACCEPTED @ 83c52601; contains Exp1 files byte-identical), `local-20261206-06-qwen4-cifar-paired` (ACCEPTED WITH MINOR @ cee53b2a; validation-only harness patch), `local-20261206-07-paperc-fork-readout` (ACCEPTED @ ddecdbf2); all post-review commits add only the review. Test merge of all four on main (3755d4a3) → full suite base vs merge running. Compute delivered the C15 neg_inf lane PASS (`compute-20261206-06-c15-neg-inf` @ 91523c94) → independent Claude coverage review routed. Compute has not yet reported on compute/20261206-03..05 (last report 12:42; mid-round).

**14:25:** merged C15 neg_inf record + independent coverage review `37240d26` (ACCEPTED WITH MINORS @ 91523c94; reviewer reran rc 0, identical). Card `local/20261206-08` (exact T1 production driver with the accepted pins; review before dispatch). MINOR-1 log follow-up appended to `compute/20261206-06` (third repeat of the ignored-log omission; rule restated).

**14:45:** four Local units merged `03f9b247` (Exp1 protocol/scorer, Exp2 package, Exp3 spec, Paper C fork memo); full suite identical failure IDs, +13 passed (kev_distill test skips on the Mac: no torch). Compute cards updated: Exp3 collection unblocked; Exp1 inputs frozen; Exp2 waits only on teacher train predictions. Author item (not urgent): Paper C next A/B (rec. A).

**15:00 — incident:** Compute's round hit the supervisor's 20-minute CLI limit (STOP for coordinator, exit 124 at 14:54); pane died. Remote jobs unaffected (read-only check): deepthought2 tmux `qwen4-serve-dt2-20261206` (llama-server build4, card 0, 127.0.0.1:8080, model loaded 13:49Z) and `qwen4-teach-train-dt2-20261206` (Qwen4 train-then-dev predictions → `/ceph/dwong/qwen4_20261206/preds`); Kev-4B dev done on Ada (`/data1/zli538/paperb_qwen4_20261206/logs/qwen4-kev4b-20261206.log`). Restarted Compute via `start_workers --role compute`; it is reconciling its journal. Compute branch `compute-20261206-03-qwen4-exp1-run` @ 320ac06e adds a prediction producer + tests (needs review before results are used). Paper C next decision: author reply quoted both A and B; the classifier blocked my adopting A — asked the author to pick one. Local idle; `local/20261206-08` (T1 production driver) not yet picked up.

**15:10:** author: "Paper C 选 A：只做设计，不采集数据" → R1-PAPERC-E2-FORK-NEXT-A published `f43b8e6b`; card `local/20261206-09`. AUTHOR.md corrected: the T1 signature item (signed 13:40) was still listed as open; both now closed. No author decisions open.

**15:30:** Exp 1 forecasts delivered (Qwen4 Q4_K_M on deepthought2: 540/757 train, 124/181 dev valid — 216+56 invalid_output, 1+1 truncated, one attempt per row per protocol; Kev-0.8B/4B on Ada full coverage; inference 0.2528 GPU-h, Qwen4 0.1979 GPU-h / 549,892 tokens). Exp 2 students trained (3 seeds × 2 arms, 540 paired rows, 181/181 dev; 0.1589 GPU-h; teacher+student 0.3568 GPU-h). No dev score yet (Local owns scoring) → Local cards updated: score both now. Independent Claude review of both run records routed (`review-20261206-qwen4-exp12-runs`). Exp 3: spec/patch staged on Ada `/data1/zli538/paperb_qwen4_20261206/exp3/`, CIFAR arrays and llama.cpp transfers in progress. T1: Local's exact production driver (`local-20261206-08-t1-neg-inf-production-package` @ 57f763eb, Local-side ACCEPTED) → independent Claude review routed (`review-20261206-08-t1-driver`) before dispatch.

**15:50:** independent review of Exp1/Exp2 run records (`review-20261206-qwen4-exp12-runs` @ 8369af3c): both ACCEPTED WITH MAJORS, record-only (M1 tokens counted on valid rows only; M2 server launch command/context not recorded; M3 gpu-lease.jsonl not force-added — fourth repeat); no leakage, pairing real, KL fixed before training, costs re-add. P1: Qwen4 ~30 % invalid most likely the ±0.001 sum tolerance vs two-decimal outputs (format artefact); coverage loss uneven by task (18–56 %), so the 124-row comparison is teacher-selected. Cards updated (Compute corrections + optional raw-text diagnostic; Local scores Kev/train-mean on all 181 as side check). Merge after corrections + full suite.

**16:15:** T1 production driver: independent review ACCEPTED WITH MINORS @ 57f763eb (preflight order/fail-closed pass; 11 negative probes refuse; stubbed full run exits correctly). Merged `83803af7` = PUBLISHED. **MAIN FROZEN at 83803af7 until the T1 rerun ends** (no merges, incl. Exp1/Exp2 records). Card `compute/20261206-07` (preflight-only first; success = status 0 + non-empty summary + empty receipt.stderr; explicit publish set). Exp1/Exp2 run-branch suite running; merge after the T1 run.

**16:00 — T1 train/dev release rerun under neg_inf: PASS** (`compute-20261206-07-t1-neg-inf-rerun` @ e0d49ad8; DRIVER_EXIT=0; released 703 label rows = train 487 + dev 216; test 629 held; evaluation rows 0; decision 554cb59a). **Main unfrozen.** Independent Claude review of the sanitized receipt routed (`review-20261206-07-t1-receipt`). Local's "full-roster Kev sensitivity" hand-off to Compute = scoring Kev/train-mean on all 181 dev rows (my 15:50 side check), not new training.

**16:30:** merged the T1 train/dev receipt + independent review `26fc5cca` (ACCEPTED WITH MINORS @ e0d49ad8; bindings recomputed equal; no private field published; reader-log appends 86/18 consistent with assembly + integrity). **T1 train/dev release complete.** Cards: addendum on `compute/20261206-07` (m1–m3); `local/20261206-10` (release ledger + readiness sheet for A3/A5, P.4 phase 2, arms freeze, D.3b; after Qwen4 scoring); `writer/20261206-02` (manuscript/claim sheet: release done). Exp1/Exp2 run branches: full suite identical failure IDs; merge after Compute's record corrections.

**16:35:** merged Paper C digits E2 support/precision design `1afcfd84` (tier E ACCEPTED @ 3fe3b4a0; desk only): a future support block + paired Q1 is priced at roughly 40–49 held L40S-hours (600-root support + 96–192 paired roots); 96 pairs → zero-effect median half-width 0.00033–0.00130. No collection authorized; any stage needs its own signed scope. Qwen4 Exp1/Exp2 scoring now runs on the data host via Compute (Local handed it off; awaiting aggregate scores). Compute has not reported since 15:53.

**17:05:** merged `6631a0b3`: Exp1 forecasts + Exp2 student runs with the review-requested record corrections (coordinator verified manifests 13/13 and 6/6, new response-handling tests 9 passed, driver code unchanged), the run review 8369af3c, the T1 receipt addendum (manifest 7/7) and the claim sheet (T1 release done; tier D). Dev scores for Exp1/Exp2 still pending (Compute scoring on the data host). Exp3: Ada build running.

**17:40:** Exp1/Exp2 dev scores delivered (`compute-20261206-03-04-scoring` @ 2fe01d53; CPU only on deepthought; aggregate-only). Coordinator read: by the report's own convention (RPS(left) − RPS(right), negative favours left) train-mean has the LOWEST RPS on both rosters (kev-4b − train_mean +0.0054 [0.0014, 0.0088] on 124 rows; +0.0027 [0.0002, 0.0053] on 181); qwen4 − kev-0.8b −0.0131 [−0.0219, −0.0016]; qwen4 − kev-4b −0.0005 [−0.0044, 0.0039]; qwen4 − train_mean +0.0049 [0.0032, 0.0064]; kev-0.8b worst. The report's summary sentence "both Kev arms beat train mean" contradicts its sign convention — independent Claude review routed to settle the sign and the start-overlap disclosure (21/21 dev starts also in Kev Phase 1; exact key overlaps excluded). Exp2: distill − direct −0.0001 [−0.0007, 0.0005] (null).

**18:10:** scoring review NOT ACCEPTED @ 2fe01d53 (`review-20261206-qwen4-scoring` @ e86edffa): numbers verified (scorer hashes, digests, bootstrap by start, no IDs leaked); B1 the summary's sign reading is wrong — confirmed: train mean has the lowest RPS; Qwen4 ≈ Kev-4B; Kev-0.8B worst; no learned forecaster beats train mean; Exp2 null (any effect < ~0.0007 RPS). Start overlap: all 21 dev starts appear in Kev selection data (not training); Kev key filter removed no extra rows; bias would favour Kev. M1 run/keep diagnostic unreported. Card `compute/20261206-08` (text-only fix).

**18:20:** Exp 3 STOP (`compute-20261206-05-exp3-stop` @ b2a7c1fa): both proposer servers and the 17-check preflight passed; the first campaign attempt failed at the worker sandbox's read-only root remount — pinned harness `cbf7a003` `ar_isolated.py` calls `mount(2)` with 4 args (no `data`), EFAULT on Ada; 0 calls/runs/audits. Compute did not patch the pin or waive isolation. Routed to `local/20261206-11` (fix inside the dev-only validation patch + re-pinned SPEC revision). Risk noted: the same latent defect is in the evidence harness pin and could affect future sandboxed runs on Ada. Scoring report fix delivered (6d5c46e4) → delta recheck routed.

**18:35:** merged the Exp1/Exp2 scoring record + review `a951e25c` (delta recheck ACCEPTED @ 6d5c46e4; 58/58 table checks against the JSONs). **Results 1 and 2 are final (development evidence):** Exp1 — train mean lowest dev RPS (0.0231, 124 rows; 0.0213, 181 rows); Qwen4 0.0280 ≈ Kev-4B 0.0285; Kev-0.8B 0.0410; no learned forecaster beats train mean; Qwen4 31 % invalid (format), teacher-selected subset. Exp2 — distill − direct −0.000104 [−0.000688, 0.000471], null. Costs: Exp1 0.25 GPU-h (+ Qwen4 668,631 tokens), Exp2 0.16 GPU-h, scoring CPU only. Exp3 waits on `local/20261206-11` (sandbox fix).

**18:50:** deliveries: T1 release ledger + arms/D.3b readiness sheet (`local-20261206-10` ACCEPTED @ 65c8a8ea), Qwen4/Kev development readout (`local-20261206-04-05` ACCEPTED @ dc472752: keep train mean as forecast reference; no basis to promote the Qwen4 teacher; keep direct SFT; proposer decision deferred to Exp 3), Exp 3 sandbox fix (`local-20261206-11` ACCEPTED @ eee82412; both 4-arg `libc.mount` calls get `None`; SPEC re-pinned; new tests), Exp 3 STOP record with logs (manifest 15/15). Test merge + full suite running. Readiness: A3/A1/A2 fits need no author decision → card `compute/20261206-09`; P.4 phase 2 → `local/20261206-12` (spec/grid/costed roster/preflight; author signature later, ~535 GPU-h to re-estimate). Later author items: P.4 phase 2 note, post-freeze test/eval release, D.3b launch.

**19:20:** merged `282b8574` (T1 ledger + readiness; Qwen4/Kev readout; Exp 3 sandbox fix + re-pinned SPEC; Exp 3 STOP record). Full suite identical failure IDs (+1 passed); `test_qwen4_cifar_pilot.py` 7/7 with AR_HARNESS_ROOT=harness9b (skip only without the harness repo). Exp 3 rerun unblocked on `compute/20261206-05` (before compute/20261206-09).

**19:25:** merged P.4 phase 2 desk package `5f69f8fc` (tier E ACCEPTED @ 0eee591c; roster priced 203.25 step GPU-h, 254.07 with 25 % allowance — down from ~535). Card `compute/20261206-10` (Ada metadata preflight, after Exp 3). Compute launched the A3/A1/A2 fits on deepthought (tmux `arms-t1-fits-20261206`); Exp 3 rerun status not yet reported.

**19:35:** Compute delivered the A3/A1/A2 fits (`compute-20261206-09-arms-t1-fits` @ 1395ae6a; deepthought, clean 282b8574; 10 A3 entries — primary PRE-SELECT `sweep2_only`, `A3@loso:MLAgentBench` `pooled`; constants for 16 nodes; 74 focused tests; train/dev only) and the P.4 phase 2 final Ada preflight (`compute-20261206-10-p4p2-final-preflight` @ 71fd1f1a; PASS, 0 label files, guard 14/14 after neg_inf, all four arms fit 48 GB). Independent Claude reviews routed for both. Exp 3 rerun running on Ada (tmux `qwen4-exp3-r2-pilot-20261206`, servers on GPUs 5/6).

**19:55:** merged P.4 phase 2 final preflight + review `30980ab3` (ACCEPTED WITH MINORS; bind b0e87eb7; roster 203.25/254.07 GPU-h reproduced). Card `local/20261206-13` (reviewed launcher + exact unsigned launch note per review item 6); Compute follow-up m1–m3 appended. A3 fits review in progress; Exp 3 rerun running.

**20:20:** merged A3/A1/A2 fits + review `9e2e3295` (ACCEPTED WITH MINORS @ 1395ae6a): 6658 = 5012 + 1646; 10 A3 entries 8c2ca995, constants 6cb2199b (fitter ec0c8aa5) ready for the freeze; neg_inf probe bitwise identical. Addendum + **privacy check (m4: confirm no `evidence/` private intermediate was copied off TASL-2)** appended to `compute/20261206-09`. Freeze still needs A5 artifacts (P.4 phase 2 after the author's signature), secondary arms, post-freeze amendment constants_fitter_sha256 = ec0c8aa5 and its frozen block, g5_tail_amendment entry, host-side `arms_freeze check`.

**20:35:** privacy check closed: no T1 `evidence/` copy or other private label intermediate off TASL-2 (only released train/dev consumer material under `/ceph/dwong/paperb_t1_release_20261206/`). Merged record addenda `7a8d9fbf` (A3 fits addendum; P.4 preflight follow-up, manifest 80/80). P.4 phase 2 launcher + exact unsigned note delivered (`local-20261206-13-p4-phase2-launch-note` @ d65dd724; Local-side review + recheck) → independent Claude review (incl. simulated publication with local bare origin) + full suite running. Exp 3 rerun still running on Ada.

**20:55:** merged the P.4 phase 2 launcher + unsigned note + independent review `623d34c7` (ACCEPTED WITH MINORS @ d65dd724; simulated publication accepts, 11 refusals; full suite identical, 3 torch skips). Card `local/20261206-14`: project-signed spec commit via the phase-1 signer route (R1-P4-SIGNING-KEY; STOP if the key is unreachable), m1 authorize test, note finalization. Then author signature (~254 GPU-h). Exp 3 rerun still running.

**20:30:** no deliveries. Local has not picked up `local/20261206-14` yet (last round closed 20:07). Exp 3 rerun: Ada tmux scope `qwen4-exp3-r2-pilot-20261206` alive; read-only snapshot shows proposer GPUs 5/6 loaded but at 0 % utilisation and GPU 7 at 1 % — possibly between calls or stalled; Compute (last report 19:52) to confirm progress next round.

**21:00:** Exp 3 rerun 6/16 campaigns done (Qwen 3/8, Gemma 3/8), all rc 0, no STOP; 196 calls, 374,147 tokens so far. P.4 phase 2 signing: Local found no local identity; project key is on TASL-2 (phase-1 route via Compute) → card `compute/20261206-11` (sign in place; STOP if unavailable). C15 neg_inf `synthetic-lane.log` unrecoverable → addendum route appended to `compute/20261206-06`.

**21:45:** P.4 phase 2: Compute signed the spec-only commit on TASL-2 (`4b79adc3`, parent 5951ab04, spec 184cf414; coordinator verified the SSH signature against `docs/r1/keys/allowed_signers`: Good, ED25519 SHA256:4Pw8bY6T…). Merged `e4bce841`: signed commit + note bound to it (Local rechecks ACCEPTED; authorize test added; 12 passed/4 torch skips) + recovered C15 neg_inf `synthetic-lane.log` (a5687f6e matches). **Author item: sign P.4 phase 2** (254.07 GPU-h, threshold 255). Exp 3 at 8/16.

**23:30:** Exp 3 rerun sealed 16/16 (`compute-20261206-05-exp3-r2` @ eb7ee492; Compute-side review ACCEPTED): Qwen4 − Gemma audited gain −0.0529 [−0.1030, −0.0015] over 8 paired starts (Qwen4 higher on 2/8); Qwen4 194 calls / 171 valid / 160 executed; Gemma 360 / 156 / 146 (3 campaigns hit the 80-call cap); held ≈ 13.64 GPU-h (worker 4.36, proposers 8.95, a1 STOP 0.33), active worker 2.72 GPU-h; tokens 756,595 prompt + 279,329 completion. Independent Claude review routed (`review-20261206-05-exp3-r2`). All three Qwen4 results now in; final recommendation to the author after this review. Author item still open: P.4 phase 2 signature.

**23:45:** author signed P.4 phase 2. Published `14c48b21`: note `trackp_p4_phase2_20261206.md` (a86a3398; only approved/signed_by changed) + exact template row R1-P4-PHASE2-A5-LAUNCH under "6 December 2026 (d)" (author quote in prose); row unique via author_rows, note sha matches, 17 distinct keys. Card `compute/20261206-12` (roster → authorize first on Ada, STOP on refusal; then build/fit; 254.07 GPU-h, threshold 255 report). Exp 3 independent review in progress.

**7 Dec 00:10:** Exp 3 independent review ACCEPTED WITH MINORS @ eb7ee492 (arms matched except model name; readout reproduces; percentile interval narrow — t p≈0.098, Wilcoxon p≈0.148; Gemma higher on all 5 starts where both reached 20 runs; Qwen4 60/160 runs crashed; Gemma refusals mostly one quote-copy error). Merged `6650e18d`. All three Qwen4 results final → AUTHOR decision with recommendations (no promotion; canonical plan unchanged). P.4 phase 2 launch carded.

**00:30:** author asked for the three Qwen4 results packaged for the Mac design agent → combined summary `docs/r1/reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md` merged to main `bb65b23d` (results, costs, limitations, recommendations, links; all links checked). The author's local checkout (/Users/wongdowling/Documents/agent_paper_B) was not touched (it is behind main with uncommitted edits).

**00:55:** no deliveries. Compute is staging the P.4 phase 2 launch on Ada (caller clean at a951e25c, three receipts staged, preflight unchanged, harness checked; now staging model assets and the phase-1 tokenizer cache) before roster/authorize. Author items: Qwen4 three-result decision (rec. no promotion).

**7 Dec 00:30:** no deliveries. Compute launched the P.4 phase 2 grid driver on Ada (`/data1/zli538/paperb_p4_phase2_20261206`; journal submitted; verifying builds) — launch record pending. Daily digest for 6 Dec sent to the author. Author item: Qwen4 three-result decision.

**00:40:** author decision on the Qwen4 experiments: "按建议，不纳入主线，canonical plan 不改" — no promotion of the Qwen4 teacher, distillation or Qwen4 proposer; Gemma 4 31B stays the proposer, direct SFT and the train-mean reference stay. Not recorded as a PLAN row and runbook §2 not edited: the author is revising the canonical plan and runbook with the Mac design agent (small corrections); coordinator will merge the author's branch via the normal route (PLAN additions-only check, tier D) when it arrives. Qwen4 priority cards closed.

**01:10:** author branch `codex/dev-decisions-dac-20261207` @ 0d5ccfd6 (canon Paper B/C plan additions, runbook: Qwen4 subsection marked complete + three follow-ups — Writer forecast table, Local kev_decision_value CPU analysis (new code, 7 tests pass), Local+Compute Gemma context-only diff patch). PLAN untouched. Not merged: author said the plan/runbook edits are under discussion — awaiting the author's go-ahead. P.4 phase 2 launch record delivered (`compute-20261206-12-p4-phase2-launch` @ fa7ef29c).

**01:20:** author: "发布 codex/dev-decisions-dac-20261207" → independent Claude tier-E review (`review-20261207-dev-decisions-dac`) + full suite base vs merge running; merge and card the three runbook follow-ups (Writer forecast table; Local kev_decision_value CPU run; Local+Compute Gemma context-only diff patch) after both pass.

**02:00:** merged the author's design branch `c163f9c2` (canon Paper B/C plan additions; runbook §2 Qwen4 subsection complete + three follow-ups; kev_decision_value.py; context-only dev patch; review ACCEPTED WITH MINORS @ 0d5ccfd6; full suite identical, +12 passed). Cards: `writer/20261207-01` (forecast table; 56+1 wording; RPS sign), `local/20261207-01` (decision-value minors → CPU run on deepthought), `local/20261207-02` (patch/replay minors → exact Gemma original-vs-corrected live spec; Compute run carded after review). P.4 phase 2 grid running on Ada.

**01:45 — STOP (P.4 phase 2 grid):** 7/8 lanes failed closed at `_check_cuda_card` (launcher's check_environment initialises CUDA with all cards visible before fit_lease sets CUDA_VISIBLE_DEVICES); 1 cell complete, GPU 0 lane running; GLOBAL_STOP set; 0.687 held GPU-h; no value read. `run-grid.sh` is Compute's host driver (launch record), not the signed package → card `compute/20261207-01` (driver fix + temp-root smoke + relaunch plan; no relaunch until carded). Author asked to confirm the retry disposition (handoff requires a signed disposition; note names none).

**02:10:** merged Writer's forecast table (manuscript 0e910ea0, tier D) + pin `f82c9cd4`. Local delivered the kev_decision_value minors (`local-20261207-01` ACCEPTED @ 371254d7) with a hand-off to Compute for the deepthought run, and the Gemma original-vs-corrected live spec (`local-20261207-02` ACCEPTED @ 764960cb; also edits qwen4_cifar_pilot.py) → combined test merge + full suite running. P.4 retry disposition still with the author; driver fix carded (compute/20261207-01).

**02:30:** merged the two Local units `f8c632f6` (kev_decision_value minors ACCEPTED @ 371254d7; Gemma context-pilot spec ACCEPTED @ 764960cb + cost addendum review; targeted 20 passed; full suite identical, +6). Cards `compute/20261207-02` (decision-value CPU run on deepthought) and `compute/20261207-03` (Gemma original-vs-corrected pilot, two Ada cards, ≤47.5 held GPU-h, after/around the P.4 grid). P.4 retry disposition still with the author.

**02:30:** Compute delivered the P.4 grid CUDA-visibility driver fix + 3-cell smoke + relaunch plan (`compute-20261207-01-p4-grid-fix` @ 34eef030) → independent Claude review routed. Relaunch still needs the author's retry disposition.

**02:55:** merged the P.4 grid driver fix + review `b487eccc` (ACCEPTED WITH MINORS @ 34eef030: host-side only; card binding correct; smoke passes; plan sound). Relaunch card `compute/20261207-04` written as BLOCKED on the author's retry disposition, with review conditions M1–M5. Author item: P.4 retry disposition.

**03:00:** merged Kev decision-value result `19c40f6b4` (review ACCEPTED @ 58232af1 + delta recheck @ 81ffa59a; manifest 7/7): Kev-4B instead of train-mean changes 47/181 decisions (skips 22 runs, takes 1; 24 keep flips); net utility −0.0336 [−0.1035, +0.0084] pooled — no positive one-step value (dominated by the single Kev-only run at −7.69 σ). Gemma pilot waits behind P.4; P.4 relaunch blocked on the author's retry disposition.

**03:35 — process incident:** Compute relaunched the P.4 phase 2 grid at 02:21Z (394 cells: 387 never-attempted at attempt-01, 7 STOPped cells at attempt-02, authorize rc 0) on card `compute/20261207-04`, which was BLOCKED on the author's retry disposition. Compute read the coordinator's proposed reply line in AUTHOR.md as the author's answer. Not killed (387 cells are inside the signed launch); the 7 attempt-02 retries are unratified — barred from select/calibrate until the author rules; correction appended to the card. AUTHOR.md reply lines relabelled "Proposed reply (NOT yet given by the author)". Author asked to ratify or decline.

**04:30:** Compute accepted the correction (`compute-20261207-04-p4-grid-hold` @ 6922fb56): nothing killed; the eight worker lanes and all fits continue; the driver parent `run-grid.sh` (pid 2772800 on Ada) is SIGSTOPped so its automatic select/calibrate cannot consume the seven unratified attempt-02 cells. On ratification → SIGCONT; on decline → exclude those cells per the author's disposition before select. Author item: ratify or decline.

**14:00:** author ratified the P.4 phase 2 retry disposition → PLAN §10 R1-P4-PHASE2-RETRY-A published `b9a8c612` (launch row intact). Card `compute/20261207-04` updated: SIGCONT the held `run-grid.sh` parent (pid 2772800) so select/calibrate can proceed; launch/STOP/relaunch/hold records to be reviewed together with the final grid record. Grid at 166/394 sealed. No author decisions open.

**14:20:** host check (read-only, author asked): TASL-7 NVML fixed (rebooted ~4.5 h ago; module = userspace = 580.196.07; nvidia-smi OK). Ada `/` is the shared system disk: 1.6 T used / 35 G free (98 %); zli538 /home = 58 G (miniconda3 33 G, .cache 8 G, .local 1.9 G, Zhixu_Agent 2.1 G); visible largest /home user shuohantao 199 G; /data1 80 % (zli538 406 G). AUTHOR host note updated.

**14:30:** author: run whatever can run on TASL-7. Coordinator check: no authorised card permits TASL-7 (P.4 bound to Ada by the signed launcher; Gemma pilot spec requires two RTX 6000 Ada; D.3b/freeze not ready). Note card `compute/20261207-05` (TASL-7 available for future specs). Offered the author two options (re-spec the Gemma pilot, or a new dev experiment via runbook).

**19:00:** P.4 grid 377/396 sealed, 3 lanes left, no STOP. Gemma context pilot start condition met (≥2 idle Ada cards) — note appended to `compute/20261207-03`.

**19:30:** Gemma context pilot fresh preflight + smokes PASS (`compute-20261207-03-gemma-fresh-preflight` @ 1905109e) → coordinator admission recorded; launch deferred until the P.4 select/calibrate/learning stages no longer need the Ada cards (learning uses GPUs 0–7).

**20:00:** P.4 phase 2 grid COMPLETE: 396/396 sealed, 0 stops, 0 foreign processes; select/calibrate for 10 folds (primary_kev = kev-4b/pooled); held 116.968 device-h, step 82.694 GPU-h (≪ 255). Learning stage STOPped twice before any fit (host-driver path to selection.json; fix installed on one path first) → path fix + smoke → 72 learning cells running on GPUs 0–7 at attempt-01. Coordinator: no cell attempt consumed, host-side only → inside the signed launch, not a retry. Independent Claude review of the full record set routed (`review-20261207-p4-grid-records`). Gemma pilot waits for the learning stage.

**20:40:** merged the P.4 phase 2 grid record set + independent review `ef70aa72` (ACCEPTED WITH MINORS @ 79e9c48d: signed bindings, roster 396, the seven ratified attempt-02 cells, select/calibrate rules, costs ~117.2 held device-h, the hold worked; the primary Kev arm is calibrated on a retried cell so RETRY-A matters). Gaps before the freeze: dev scores not exported, tree seal manifest, fold build receipts, learning readout, arm-pin entries. Card `compute/20261207-06`. Later author items: post-freeze test/evaluation release; D.3b launch.

**20:30:** Compute delivered the P.4 exports/seal/errata (`compute-20261207-06-p4-exports` @ 9469229f) → recheck routed to the same independent reviewer (recompute primary_kev from the exported selection scores). 72 learning cells running.

**21:00:** merged P.4 exports + recheck (ACCEPTED WITH MINORS @ 9469229f): primary_kev = kev-4b/pooled confirmed by recomputation (margin 0.0513 mean dev RPS skill; narrowest fold margin 0.00096 ≫ tie band); seal 8,851 paths / 403 attempt dirs. Small follow-up (MINOR-A–D) appended to `compute/20261207-06`. Learning cells ~35/72 at 19:17Z.

**21:00:** Gemma context pilot submitted as a detached waiter (`gemma-context-cifar10-20261207`, state WAIT_LEARNING): it starts fresh checkouts/server/preflight/smokes and the 16 attempts only after the P.4 learning stage is DONE and GPUs 5/6 are empty; stops on any failure — consistent with the 19:30 admission. P.4 learning running; exports follow-up pending.

**21:35:** P.4 minors A–D branch (40611fdb) checked in a fresh clone: ignored evidence now tracked; manifests pass except the relaunch MANIFEST line for the edited PREP.md → one-line follow-up carded; merge after.

**22:35:** P.4 learning readout 72/72 delivered (`compute-20261207-06-p4-learning-readout` @ c333f233; best 1,000-row sweep2_only/kev-4b +0.159; consolidated P.4 ≤128.02 held / 87.75 step GPU-h) + minors follow-up (9080486a; post-erratum manifest; fresh-clone PASS) → recheck routed to the P.4 reviewer. Gemma pilot STOP at the first baseline (cgroup PermissionError, 0 calls) → PROTOCOL-permitted infra retry after a host-side fix carded on `compute/20261207-03`.

**23:00:** P.4 learning readout review ACCEPTED WITH MINORS @ c333f233 (values recompute; manifests pass; costs ≤128.02 held). Merged the minors follow-up (9080486a). Readout MINOR-1 (overstated headline; add the full-training point, where pooled leads) → `compute/20261207-06`; merge after. Card `local/20261207-03` (arm-pin entries + arms-freeze decision text). Next author items after the freeze: post-freeze test/evaluation release; D.3b launch.

**23:30:** merged the P.4 learning readout (9e78fdab, MINOR-1 applied; verified against the review's asks; manifest 160/160) + review → main `f2d018ff`. Local's arm-pin STOP resolved: confirmed its two-field mapping (data_sha256 = build manifest; best_manifest.sha256 = checkpoint manifest.json, per learned.py) — my card and the learning review had conflated them; go-ahead appended to `local/20261207-03`. Gemma infra fix pending on Compute.

**23:45:** Gemma retry blocked by the pilot's own gate: attempt-01 failed at the baseline (infra) but was recorded stop_kind=review because the baseline failure path never raises _InfrastructureLoss. Host cgroup fix validated. Code fix carded `local/20261207-04` (classification + evidence-derived acceptance of the existing attempt-01, tests, review). STOP record cf64a810 to merge with that review. Local arm pins in progress.

**00:00 (8 Dec):** Local delivered (a) P.4 A5 arm pins + freeze-decision draft (`local-20261207-03-p4-arm-pins` @ 3b801b50; Codex tier-E ACCEPTED) → independent Claude review routed (`review-20261207-p4-arm-pins-claude`); (b) Gemma retry classification fix (`local-20261207-04-gemma-retry` @ 7b2fefb3; tier-E ACCEPTED; hash-pinned legacy acceptance of attempt-01 + classification from the gate's infrastructure_failed state) → full suite base vs merge running. Compute: TASL-7 six-hour series complete; pool unchanged.

**00:35 (8 Dec):** merged P.4 A5 arm pins + both reviews (`79340a7e`; Claude review ACCEPTED WITH MINORS: all 22 pins trace to committed exports/seals; mapping correct; primary binds the ratified attempt-02 cell). New blocker for the arms freeze: II-P5 needs A5-family predictions over every gate-source proposal incl. test, from a signed P.4 phase — phase 2 produced dev only, no predict-only path exists → card `local/20261208-01` (predict-only package + note/row drafts) → future author signature (Level 2). This affects the 20 Dec freeze date.

**00:50:** merged the Gemma retry classification fix + retry-STOP record (main `5766d5a09`; suite same failure IDs except 3 TASL tests that pass alone — concurrent-run interference). Gemma re-admitted for attempt 2 (card `compute/20261207-03`).

**01:00:** Local delivered the A5 predict-only package (`local-20261208-01-a5-predict-only` @ ee414a9b + Codex tier-E ACCEPTED f7441db0: p4_predict_only.py + tests, PRE-SELECT records, pin naming fix, note/row drafts) → independent Claude review routed (`review-20261208-a5-predict-only-claude`) + full suite base vs merge running (sequential this time). Gemma attempt 2 launched on Ada (Compute 20261208-80), running.

**01:30:** A5 predict-only Claude review ACCEPTED WITH MINORS @ ee414a9b (no label access; inference identical to phase 2; PRE-SELECT recomputed; not self-authorizing). Six MINORs (dev replay check, retry trap, bin-token logits, T0 wording, coverage counts, note scope) must change the bytes the note binds → follow-up on `local/20261208-01`; recheck; then the author signature item.

**01:40:** A5 predict-only @ ee414a9b full suite base vs merge: 83 failed / 27 errors both, SAME failure IDs (+11 passes; sequential run). Follow-up minors pending on Local; rerun the suite on the revised tip.

**02:05:** Local delivered the A5 predict-only follow-up (617017c1) plus a docs branch (57eeb58d) whose file claims an 'independent Claude recheck' — committed by Local, not verifiable as mine; my own Claude reviewer rechecks 617017c1 (`review-20261208-a5-predict-only-claude-recheck`); full suite base vs merge running. Gemma attempt 2: 3/16, 0 failures.

**02:40:** A5 predict-only Claude recheck ACCEPTED WITH MINORS @ 617017c1 (six MINORs closed). New MINOR-A: dev-replay tolerance 0.001 unmeasured (batch 16 vs 1, bf16) and an exceedance is a no-retry STOP → follow-up 2 on `local/20261208-01` (batch-16 phase-2-order scoring + dev-only measurement mode; Compute measures before signature). Signature item waits for this.

**02:55:** A5 predict-only @ 617017c1 full suite base vs merge: SAME failure IDs (83/27; +14 passes, +1 skip = torch). Follow-up 2 (batch-16 replay + dev-only measurement) pending on Local.

**03:15 (8 Dec) — AUTHOR DIRECTIVE (priority):** "把 D.3b（A3 + A5，即 Kev 的闭环实验）定为 Paper B 当前第一优先。范围不变，按 D3B_AUTHORIZATION_DRAFT_20261130 和 rev 7 执行 … A3 和 A5 各跑 126 个 campaign，共 252 个，分 14 个 chunk … A6 不进入 … 不等 gate，按 R1-D3B-UNCONDITIONAL 执行." Critical path: freeze (incl. A5 predict-only, which needs its own author signature — II-P5) → freeze line to author → bind into D.3b note → Ada same-job smoke → D.3b launch line → 252 campaigns + deepthought audits + frozen analysis once. Pre-launch condition: D.3a FIXR3/EGATE recorded 0 prompt/completion tokens (confirmed in d3_analysis_20261201.json: FIXR3 7 calls, EGATE 3 calls, 0 tokens); A3/A5 must record tokens. Cards: `local/20261208-02` (token root cause + check, binding framework, label-free/namespace checks, synthetic analysis tests, freeze-record assembly), `compute/20261208-01` (dev-replay measurement, smoke rehearsal, deepthought). Other work only where it does not take D.3b hosts/GPUs/review capacity.

**02:35 (8 Dec; times in this file before were partly mislabelled +1 h — clock check):** Local delivered predict-only follow-up 2 (`local-20261208-01-a5-dev-replay` @ 28fc6676: batch-16 phase-2-order dev replay + feature-only dev measurement mode) ahead of schedule → focused Claude review routed (gates the Compute dev measurement) + full suite running. D.3b prep card local/20261208-02 and compute/20261208-01 queued.

**03:00:** dev-replay review ACCEPTED WITH MINORS @ 28fc6676 → Compute admitted for the four-arm dev-only measurement (card `compute/20261208-01`); Local follow-up 3 (tolerance formula, prompt-digest equality, manifest coverage).

**03:20:** dev-replay follow-up @ 28fc6676 full suite base vs merge: SAME failure IDs.

**03:10:** Gemma attempt-2 STOPped at corrected/33210104 (6/16 cells, 3/8 pairs; no paired result). Coordinator finding: caused by our D.3b rehearsal — llama-server started without CUDA_VISIBLE_DEVICES created contexts on all 8 Ada cards incl. the Gemma worker card (vram-pids.csv), contrary to the author's 'let running jobs finish'. Compute report's race hypothesis is wrong. Cards: Compute — corrected STOP record, hard CUDA_VISIBLE_DEVICES rule + PID-on-leased-card check, environment blocker (campaign venv lacks transformers/tokenizers/hf_hub/lightgbm), then the dev measurement; Local — isolation check + env binding in the D.3b path. Gemma further attempt = author decision (AUTHOR.md). Rehearsal otherwise PASS: proposer health 8 s, sidecar 1 s, namespaces PASS. Local delivered follow-up 3 (05903f06) pending measurement values.

**03:15:** Author: Gemma attempt 2 closed as GPU-interference interruption (keep 3/8 pairs); attempt 3 after D.3b results. Keep 0.001 ceiling; explain the Kev-4B 0.004279 replay deviation first (A5 = kev-4b/pooled; other three arms 0.0) → independent Claude investigation routed (`review-20261208-a5-kev4b-replay-deviation`). Parallel: env fix, measured GPU isolation, measured per-call tokens (cards updated). Local D.3b prep delivered 790d6ab9 (not yet reviewed).

**03:45:** Kev-4B deviation investigation (caa9b74f): ruled out binding/checkpoint/temperature/data/batch/dtype/driver; top hypothesis (≈60 %; ≥95 % not a binding error) per-process Triton/fla autotuning differences in Gated DeltaNet kernels under the 8-way simultaneous start. Admitted Compute §5.1 no-GPU agreement check, then §5.2 dev-only GPU probe (~0.07 device-h). Local prepares the exact-reproduction runner change; fallback (regenerate the A5 comparator) would need the author.

**03:30:** Compute was idle on a 30-min queue wait with the Kev-4B diagnostics admitted (critical path) → restarted its worker for an immediate round. Local reported matching A5 suite; D.3b prep (705faee8) still in progress. Investigation caa9b74f to merge with the diagnostic record.

**04:10:** merged records → main `18af12b7` (Gemma attempt-2 STOP corrected; rehearsal erratum + measured isolation: server PID on leased card only, real completion prompt 20 / completion 2 tokens; Kev-4B step-0 census: two exact process states 10 vs 8 — per-process numerics confirmed, contention story not; investigation caa9b74f). Routed Claude reviews: (a) Local's §5.2 replay probe 64e45a3e (gates Compute's GPU probe), (b) D.3b env fix (5 hash-pinned pkgs, rev 7 campaign-pin change → author decision) + Local D.3b prep 1f93a8ff (tokens, isolation, bindings).

**04:30:** §5.2 probe review ACCEPTED WITH MINORS @ 64e45a3e → Compute admitted to run the four legs now (cards 0/5, dev only, ~0.07 device-h). Local prepares the kernel-pinning hook (M2) pending probe results.

**05:00:** D.3b env/prep Claude review @ e1982a32: lock CHANGES REQUIRED (B1 narwhals missing + unverified freeze; M1 A3 prediction reproduction under 3.11; M2 unlisted D.3a differences: ports, dropped CPU pinning); prep code ACCEPTED WITH MINORS (token root cause confirmed: FIXR3/EGATE had 0 llm_call events; A3/A5 path emits per-call events; missing count STOPs; GPU isolation enforced; no design drift). Cards updated (Compute lock/overlay/receipt; Local CPU-pin parity, minors, R1-D3B-ENV draft). Probe running on Compute.

**04:40:** A5 §5.2 probe (e378544d, 0.086 device-h): fresh states A/B differ on 3/371 rows (0.044 logit; Triton autotune picks); the sealed phase-2 logits are a THIRD state reproduced by no leg (incl. phase2-path): all 371 rows differ, ~1 % systematic, max |Δp| 0.004279. Kernel autotuning explains only fresh-to-fresh spread. → investigator re-engaged for code analysis of the state that produced the sealed logits (in-memory vs reloaded; dtype; Kev-4B-specific) + minimal discriminating legs + author options draft. Env lock revised (8 pkgs, overlay, A3 reproduction max 1.11e-16) + Local parity (8be8f38a) → env reviewer recheck routed. Local kernel-pinning hook 3cfe36a5 pending.

**05:10:** Investigation addendum A (fc2b1247): weight-state explanations ruled out (reload replaces all LoRA/heads/pointer_temperature; base frozen; no merge; dtype gap impossible given exact rows); top reading ≈80 %: sealed = frozen tree under a kernel config chosen for the 23 full 16-row batches that neither fresh state picked (last 3-row batch matched B). Admitted Compute L0 (CPU) now; Local adds --batches/--sweep/--pin to the probe for L1/L2. Advance author item for the fallback (regenerate the A5 comparator) added to AUTHOR.md.

**05:30:** D.3b env/prep recheck ACCEPTED WITH MINORS @ 8be8f38a (lock complete; unmet reqs never imported; A3 1.11e-16 acceptable on digest/≤1e-12/deterministic criterion; CPU pinning = D.3a; ports and Python listed). m6 ruling: A3 receipt touched label-free test-row features — no authority extension; Compute re-runs train/dev-only and corrects the record. m7 wording, m8 difference list, stage-b launch code next (Local). Then the R1-D3B-ENV line to the author.

**05:00:** L0 confirmed (sealed = state B only on the final 3-row batch). Local L1/L2 sweep 7a7c6897 → probe reviewer (fast). m6 ruling: accept Compute's train/dev A3 receipt 7a97751e with corrected wording (full tables loaded as in the signed A3 fit; no labels; not a new access) — Local's STOP resolved. Stage-b launch code ee04e1b9 → env/prep reviewer.

**05:20:** L1/L2 sweep review NOT ACCEPTED @ 7a7c6897 (B1: 5/6 FLA kernels wrapped by triton.heuristics — discovery/pinning would STOP before any forward; ambiguous bare names). Safe but would waste GPU time; Compute not admitted. Fix carded on local/20261208-01 (full-path resolution, .fn unwrap, decoy tests, --discover-only). Forcing mechanism otherwise sound (single-config autotuner never re-tunes).

**05:40:** D.3b stage-b launch code review ACCEPTED WITH MINORS @ ee04e1b9 (authority gate exact; design unchanged; A3/A5 pairing with D.3a via A2 controller settings; env/CPU/GPU checks; positive-token STOP; SidecarLost sealing). Minors m1–m5 carded (bind m6 receipt 7a97751e; receipt schema; sidecar P.4 interpreter pin; wording). After m1/m2 the R1-D3B-ENV line goes to the author.

**05:30:** Local delivered L1/L2 fix (00de608a) and stage-b minors (5c5ef7e8; suite matched per Local); Compute m1 wording + P.4 import + GitHub reachability PASS (35e17bcf). Rechecks routed to the two Claude reviewers.

**05:50:** L1/L2 recheck ACCEPTED WITH MINORS @ 00de608a → Compute admitted: discover-only → L1 → L2 (card 0, dev only). Restarting Compute for an immediate round.

**06:00:** D.3b stage-b recheck ACCEPTED @ 5c5ef7e8 (m1–m5 fixed; launch-gate header present). Full suite base vs merge (stage-b 5c5ef7e8 + Compute env record 35e17bcf) running. R1-D3B-ENV decision line sent to the author (AUTHOR.md).

**06:15:** merged D.3b launch prep + env record + four Claude reviews → main `5f1c4169` (stage-b 5c5ef7e8 on main; suite base vs merge same failure IDs, 83/27). Waiting: author R1-D3B-ENV; A5 discover/L1/L2 on Compute.

**06:20:** A5 REPRODUCED: pinned FLA kernel configs regenerate the sealed phase-2 Kev-4B logits bit-for-bit (L1/L2, 0.0325 device-h); 0.004279 was kernel configuration; author fallback not needed. Merged diagnosis records + reviews → main 4dc0d2bd — NOTE: review branches carried Local probe/sweep/predict-only code (00de608a lineage) → full suite 5f1c4169 vs 4dc0d2bd running post-merge (process slip; fix forward if any new failure). Card: Local integrates pins for all arms; then re-measure; then the predict-only signature item.

**06:45:** post-merge suite showed 681 errors — cause: the Mac data volume was full (268 MiB free); 45 leftover pytest basetemp dirs from my suite runs (~33 GB, ftmp_*) — removed (my own regenerable test scratch, outside the repo); 34 GiB free now. full.sh now reuses and removes a fixed per-checkout basetemp. Rerunning the merge side (4dc0d2bd) against the clean base log (5f1c4169: 83/27).

**06:35:** Compute pane had died at 06:20 from ENOSPC (disk full) → relaunched. Local delivered predict-only kernel pins (bd7c2189; its suite hit the storage STOP) → Claude review routed; I run the suite after the post-merge rerun. Waiting: author R1-D3B-ENV.

**07:00:** kernel-pins review ACCEPTED WITH MINORS @ bd7c2189 (pins before first forward for all 13 arms; Kev-4B evidenced; kev-0.8b/Qwen configs to be captured on a 371/371 bit-exact match). Compute admitted: A5 pinned measurement + three captures (card 0, dev only). Then Local binds captures → three-arm pinned measurement → predict-only signature item.

**07:15:** post-merge suite rerun with free disk: main 4dc0d2bd vs 5f1c4169 SAME failure IDs (83/27; +51 passes) — the earlier merge is clean. Kernel-pins branch bd7c2189 suite running (base = 4dc0d2bd-equivalent log).

**07:30:** merged predict-only kernel pins + review → main (bd7c2189 lineage); suite same IDs except 2 unrelated tests passing alone (c3_evidence_authorization, c3_label_sweep). Compute running A5 pinned measurement + captures.

**07:40:** A5 pinned measurement PASS (371/371, Δp 0.0, autotune 0) + three captures PASS (each 371/371 at 0.0; settings 45491a7f / 21ff8772 / f6e89652); 0.043 device-h. Local bound captures (12789891) → quick Claude review routed. Compute disclosed one force push on its report branch (trailing-space amend; no deliverable affected) → rule reminder on the card.

**08:00:** capture-bind review ACCEPTED @ 12789891 (bound settings f5bc3163 / 1b88e9d5 / cdac3f4c equal Compute's files; A5 binding unchanged; m2 scope text + m3 post-scoring PID check done) → Compute admitted for the three-arm pinned measurement.

**08:15:** merged capture binding + review + Compute pinned/capture record → main. The two c3 test failures were a stale system-temp lock dir (r1_c3_3f06…, created 06:30 during a run) — moved to ~/.paperb-coordinator/_to_delete; tests pass. Pre-existing hygiene: c3 tests leave r1_c3_* lock dirs in the system temp (hundreds) — note for Local (low priority). Waiting: three-arm pinned measurement; author R1-D3B-ENV.

**07:35:** four-arm pinned dev measurement PASS (63d61341; manifests 2/2 + 37/37 from the right roots; all 371/371 bit-identical, Δp 0.0). Local drafted the signature binding (4a01d125) → final Claude check routed (note key block + PLAN row text). Then the predict-only signature line to the author.

**08:00:** merged four-arm measurement + signature binding + review → main; wording fix (stop threshold = signed tolerance 0.0001) via branch merge → main `6c11a03a`. A5 predict-only signature item sent to the author (AUTHOR.md) alongside R1-D3B-ENV.

**08:00:** all three workers waiting on the author's two signatures (A5 predict-only; R1-D3B-ENV). Carded `local/20261208-03` to pre-assemble the arms-frozen record (placeholders only for the A5-family prediction digests) so the freeze line can follow the predict-only run within ~1 h.

**08:30:** waiting on the author (A5 predict-only; R1-D3B-ENV). Ada cards 4–7 now held by another user's processes (not ours; untouched) — cards 0–3 free; enough for predict-only (one card per process) and the D.3b same-job smoke. Local working on the arms-frozen pre-assembly.

**09:05:** Local pre-assembled the arms-frozen record (4a4f7159; 10 A3 + 13 A5-family entries, pins, PRE-SELECT, scopes; 40/40 bytes). Two STOPs: (1) A§13 amendment block unfilled → Level 1 under R1-POSTFREEZE-READS-CHOICES, carded to Local; (2) **A4 entry missing** (preregistered self-control arm, Track X pick zero-shot isotonic; never produced) → Claude analysis routed (what A4 needs, cost, authority, whether D.3b needs it, options) → author decision.

**09:40:** A4 analysis merged (main). A4 decision item to the author (B staged freeze recommended; C cut; A produce first +2–4 d). Pending author: A5 predict-only, R1-D3B-ENV, A4.

**10:00:** Local filled the post-freeze amendment A§13 (units 1–2; 9855bc9b) → Claude review routed. Pending author: A5 predict-only, R1-D3B-ENV, A4.

**10:30:** merged A§13 fill + review → main. Remaining before the freeze: author A5 predict-only signature + run; author A4 decision; then render record (frozen:true publication), host check, independent check, freeze line.

**11:50:** AUTHOR SIGNED three items → PLAN §10 '8 December 2026 (a)' on main `483a6f42` (D8 OK): R1-P4-PHASE2-A5-PREDICT-ONLY (note 52e6362b), R1-D3B-ENV (lock d0c16787), R1-A4-STAGED-FREEZE. Dispatched: Compute — predict-only production (13 arms, cards 0–3) + overlay install & env receipt; Local — record without A4, bind receipts, render, host-check command, freeze line; A4 amendment after.

**12:00:** Compute running the A5 predict-only production on Ada (in progress; it mentions a 'diagnostic job' — will check the record). Local prepared the staged A3 + A5-family freeze draft (925b24c6) awaiting the production receipts. Disk 196 GiB free.

**12:35:** A5 predict-only production run **protocol STOP** on all admitted arms: KeyError('sha256') at p4_predict_only.py L757 — L703 shadows the kernel-settings 'source' with the sweep2 table source; the dev-replay branch returns earlier so no measurement/test/review exercised it (my review routing missed the production path too). 0.534 device-h; nothing persisted. D.3b env overlay install PASS. Next: Local fix + end-to-end production-branch test with fakes (local/20261208-04) → review + suite → author re-signs a new note (run -b, new code_commit).

**13:05:** Local D.3b env binding STOP: receipt schema mismatch (nested vs launcher's top-level fields) → Compute produces a launcher-compatible receipt + A3 within-overlay determinism (two label-free train/dev runs). A5 fix delivered (a7215f6c) → Claude review + suite. Compute STOP record dd4844ca and env record 6e0c14ec to merge after checks.

**13:40:** A5 fix review ACCEPTED (M1: production test skips without torch → Compute runs it in the Ada venv, 24/0 required before launch; m2–m4 carded). Author re-sign item (-b, code eba246c2) in AUTHOR.md. Merge of the fix after my suite finishes.

**14:05:** merged the A5 fix + review → main (eba246c2 is an ancestor; suite same IDs except order-dependent c3_label_sweep, passes alone — pre-existing shared-temp flake, 3rd occurrence; Local hygiene item). Waiting: author re-sign (-b); Compute M1 torch test on Ada; env receipt schema fix.

**14:35:** M1 closed: production test 24/0 at eba246c2 in the Ada torch venv (merged ea63463d record). -b driver prepared, not launched — waits only on the author's re-sign. Env receipt successor (7aa7918a; internal review NOT ACCEPTED → fixed; 32/32) → Claude check routed.

**15:00:** merged D.3b environment records + launcher receipt 7aa7918a + Claude review (ACCEPTED) → main. D.3b prerequisites now: A5 -b re-sign → predict-only run → arms-frozen record → freeze confirmation (author) → same-job smoke → D.3b launch line (author).

**14:00:** Local: D.3b receipt binding in drafts (e881cab8) + torch-free A5 regression (1a52f36b) → two quick Claude checks + suite. Waiting: author re-sign of A5 -b.

**14:25:** AUTHOR re-signed A5 predict-only -b → PLAN §10 '8 December 2026 (b)' on main `44880c72` (D8 OK; row fullmatch verified; note 2a7de336). Compute dispatched to launch -b.

**14:40:** merged D.3b installed-receipt binding + torch-free A5 regression + two Claude reviews → main `04de8763` (suite base vs merge same failure IDs). A5 -b production running on Ada.

**14:30:** A5 -b running on Ada since 13:19Z (authorize PASS: note 2a7de336, code eba246c2, published_main 04de8763; 13 arms over cards 0–3; no STOP). deepthought available for D.3b terminal audits.

**15:30:** A5 predict-only -b PASS: 13/13 rc 0; counts = A3 totals; four full arms dev replay 371/371 Δp 0.0 at 0.0001; 0 autotune; 0.711 held device-h; 18.5 min. Driver deadlocked in post-processing after all arms sealed → aggregate seal recovered separately (169/169; manifest 01943d4a). Local bound all 13 digests in the staged freeze draft (d11dbd7d). → Claude review of both routed. Then: A§13 frozen:true publication, render, Compute host arms_freeze check, independent check, freeze line to the author.

**15:40:** merged -b result + launch record + staged freeze chain + review → main b322b6f9. Published the post-freeze amendment freeze → main `c67cbd9d` (frozen_utc 2026-12-08T14:36:28Z; sha256 ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51; amendment check passes). Next: Local updates dependent digests + M1–M4 + Run II commands; Compute runs Run II on deepthought; independent review; freeze line to the author.

**16:00:** merged Run II package + -b host receipt → main 0d15df339. Compute admitted to run Run II on deepthought.

**16:30:** Compute Run II done: rendered arms-frozen record 4818c70b PASS on main 0d15df33 (strict + A5 supplementary checks) → independent Claude check of the rendered record routed (+ draft freeze confirmation line).

**16:55:** merged the arms-frozen record (4818c70b, verified on main 0549c2f8) + Run II + independent check (ACCEPTED WITH MINORS). Freeze confirmation line sent to the author (AUTHOR.md). Compute preparing the D.3b same-job smoke (not running until confirmation). Later (before test release): m1 release.py binds one record vs R1-A4 two; amendment units 3–5.

**17:10:** AUTHOR CONFIRMED the arms-frozen record → PLAN §10 '8 December 2026 (c)' R1-ARMS-FROZEN-CONFIRM on main `8afef317` (D8 OK); record bound in deployment.draft.json (launch-prep SHA256SUMS 5/5). Compute authorized to run the D.3b same-job smoke now (timings incl. sidecar GPU time separately).

**17:20:** D.3b smoke BLOCKED before submission (Compute 107): the official nine-case driver/fixture was never built (only the plumbing rehearsal) — coordinator planning miss; frozen artefact tree not on Ada. Carded Local `local/20261208-05` (driver + fixture + tests, review) and Compute (host-to-host staging + rehash receipt). Local A4 drafts (3d5822c6) deprioritised.

**17:35:** Local delivered the official nine-case smoke driver + fixture (c6c579b1; own suite matched) → independent Claude review routed (false-PASS guard, nine cases vs spec, unexercised production lines) + my suite running. Compute staged the frozen artefacts on Ada (9a4965a3; rehash PASS; internal review ACCEPTED).

**18:05:** official smoke driver review ACCEPTED WITH MINORS @ c6c579b1 (no false-PASS path; nine cases match the spec). Coordinator acknowledges m2/m3 as disclosed deviations for the D.3b note. Waiting for my suite, then merge to main and post CODE_COMMIT to Compute (m7).

**18:25:** merged the official smoke driver + review + staging → main `e00be061` (suite same IDs). Compute told to run pre-checks + the official smoke at CODE_COMMIT e00be061.

**18:35:** Compute running the official smoke at e00be061. In parallel: Claude launch-commit review of e00be061 (gate needs a review naming the exact paper commit — m7) and Local drafts the D.3b launch note (local/20261208-06; smoke receipt + capacity placeholders).

**18:50:** merged the D.3b launch-commit review (ACCEPTED @ e00be061; review sha256 1a0a7702; gate lookup simulated PASS) → main. Local's note draft binds it. Waiting: official smoke result.

**19:00:** official smoke STOP (Compute 110): attempt a admission failure (another user's process took card 0 within 31 s); attempt b driver defect — a3_reference diagnostic feature row has NaN (cols 19–20) and the strict writer refuses (d3b_smoke.py:294); exactly the review's m1 unexercised path. 0.031 device-h; no case ran. Fix carded to Local (NaN encoding for the diagnostic row only, sweep of other m1 paths, tests), then review → merge → new CODE_COMMIT → rerun smoke.

**19:05:** Local delivered the smoke NaN/admission fix (8ab31934; own suite matched) → Claude review (incl. own sweep of the m1 host paths) + my suite running. After merge: redo the launch-commit review on the new merge commit, then rerun the smoke there.

**19:30:** merged smoke fix + review + STOP record → main `ee80538c` (suite same IDs). Dispatched in parallel: launch-commit review #2 on ee80538c (Claude) and the smoke rerun at ee80538c (Compute, ID …-c).

**19:50:** launch-commit review 2 ACCEPTED @ ee80538c merged (sha256 8a342033). Note draft re-pointed (Local). Smoke rerun at ee80538c pending on Compute.

**19:30 (real ~19:25):** restarted Compute without the idle check while it may have been reading smoke verdicts (my slip; remote jobs unaffected) → card note: reconcile the journal, no duplicate smoke.

**20:00:** OFFICIAL D.3b SMOKE PASS (attempt c at ee80538c; receipt 3774fc4e; 9/9; tokens positive; sidecar GPU 14.3 s; 0 co-tenants; reconciled, not resubmitted). → Claude review + production capacity estimate from D.3a actuals; Local binds the receipt in the note drafts.

**20:30:** merged smoke PASS record + review (verify_receipts PASS on committed bytes) → main. Capacity (D.3a-based): ≈12.7 h expected on one Ada card (9.4–38.5), Kev ≈0.11 GPU-h, audit ≈18 min; proposed reporting threshold 45 device-h. Local finalises the note with these; Compute erratum m1/m2.

**20:30:** Local's note draft bound to smoke attempt c (c1ce658f; gate simulated accepting all 14 roster entries with a simulated §10 publication). Waiting for Local to fill the capacity section from the merged review (card updated 20:04), then the independent note review, then the author's launch line.

**21:00:** Local delivered the final D.3b launch note + capacity (37c91fcc) → final independent Claude note review routed (gate simulation, scope vs the author's directive, capacity, disclosures, PLAN row). Merged Compute smoke erratum (main). Next: the author's D.3b launch line.

**21:40:** D.3b note review: CHANGES REQUIRED (text only): M1 disclose smoke attempts a/b; M2 post-campaign audit/G7/analysis authority (recommend: this signature covers them; coordinator publishes R1-D3B-TERMINAL-AUDIT after review). Gate simulation 14/14 PASS; unsigned refused. Fixes → local/20261208-06; D.3b audit checkout carded local/20261208-07 (not on the launch path).

**21:30:** Local: note fixes (3669f416) → narrow Claude recheck routed; D.3b audit checkout (052aa576) delivered (review later, off the launch path). New author/design branch `codex/paper-bc-plans-dec08` (86537a76) seen — handle via the normal route after D.3b launch.

**21:55 — AUTHOR REQUEST (review only):** review Agent_paper_B#1 (86537a76, codex/paper-bc-plans-dec08) and cross-check paper_B_manuscript#1 (2d59c914, codex/paper-b-evidence-dec08); keep both open. **Priority:** P1 — after the D.3b launch line (critical path), ahead of other development follow-ups. Writer card `tasks/writer/20261208-01-pr-review-author-plans.md` (E-SYN theorem boundary; Sweep 1 fresh-seed audit denominators and scope; report on coord/writer). Coordinator checks D.3a vs D.3b, the offline gate and Paper C Q1–Q3 against the PR text (independent Claude check routed). D.3b: unsigned launch package merged on main d6475e42 (+ first review record 0623a712); author launch line ready.

**22:00:** D.3b launch signature item sent to the author (AUTHOR.md).

**22:20:** coordinator check of the author PRs merged on main (docs/r1/reviews/AUTHOR_PRS_20261208_COORDINATOR_CHECK.md): released facts accurate; 1 factual error (C plan L137 E-INT: held at seed 61006, failed at 61007); stale (D.3b launch package, FIXR3/EGATE token defect, Gemma status); under-specified test-release steps (A4, units 3–5, unit 5 chain check, signed release row; release.py binds one record); Q1 comparator stated firmer than the memo; Q2 fresh real digits forks test = new real-node collection → needs an author decision/signed stage. PRs left open. Writer review pending.

**22:10:** AUTHOR SIGNED THE D.3b LAUNCH → PLAN §10 '8 December 2026 (d)' R1-D3B-LAUNCH on main `32ab2707` (note digest 3410b8dd verified = reviewed signed digest; D8 OK). Compute dispatched to launch d3b-prod-20261208-a (14 sequential chunks; per-chunk reports; 45 device-h reporting threshold). Next: D.3b audit checkout review (local/20261208-07 @ 052aa576) so R1-D3B-TERMINAL-AUDIT can be published before the campaigns finish.

**22:25:** merged Writer's author-PR review (changes requested on both; numbers verified exactly). Combined with the coordinator check → summary to the author; PRs left open. D.3b audit checkout review routed (Claude).

**22:50:** D.3b terminal-audit checkout review ACCEPTED @ 052aa576 (m1: gate reads review path docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md — publish a byte copy, sha a8912f4b; audit runs detached at 052aa576, not the merge commit; m2 record FINAL_OUT before finish; m3 reproduce the D.3a-only report in the deepthought interpreter before finish; m4 compare D.3b vs D.3a start-config seed results and disclose). Full suite base vs merge running; then merge + byte-copy review + R1-D3B-TERMINAL-AUDIT row.

**23:15:** merged the D.3b audit checkout (052aa576 ancestor of main; suite same IDs) and published R1-D3B-TERMINAL-AUDIT under R1-D3B-LAUNCH → main `fec06921d` (byte-copy review a8912f4b at the gate path; D8 OK). Compute card updated with the post-campaign audit steps and review conditions m2–m5.

**23:40:** D.3b PRODUCTION RUNNING: attempt 01 (card 5) stopped at 21:32Z at the reviewed job-CUDA check before any campaign (host wrapper exported CUDA_VISIBLE_DEVICES too late); wrapper fixed host-side; attempt 02 launched 21:37Z on card 7 (chunk 01 A3/digits_mlp in progress). Coordinator ruling (Level 1): host-caused admission/infrastructure failure under rev 7 §3.1 (never an outcome or STOP; whole chunk re-attempted in a fresh attempt dir); signed code unchanged → independent Claude review of the record + wrapper diff routed. Author's design agent updated PR #1 (095c9cf1: 'Address plan review…') → recheck later via Writer.

**00:00 (9 Dec):** attempt-01 review: classification confirmed (§3.1 infrastructure/admission failure; attempt 02 continues unchanged); record fixes R1–R5 carded (held-time accounting +0.0203 h for a01; missing logs; a01 driver bytes; read-only a01 root + wrapper defaults; preflight STOP disclosures).

**00:25 (9 Dec):** Writer card updated: recheck of author PR #1 at 095c9cf1 (review only). D.3b attempt 02 running; Compute mid-round (no new report since 117).

**00:05 (9 Dec):** D.3b chunk 01 A3/digits_mlp PASS (18/18; 0.557 h; 372 calls; tokens positive). Chunk 02 A5/digits_mlp STOP before any campaign: inherited HF_HOME (another user's cache path) lacked the tokenizer snapshots. Attempt-03 wrapper (HF_HOME = P.4 assets cache; fresh paths; refuses sealed roots) prepared, not run → Claude classification + wrapper review routed (incl. sweep for other inherited cache env). Held total 0.616 h. R1–R5 delivered (4a7f0ef1). Audit checkout pre-staged on deepthought. Writer recheck of author PRs delivered (8b7d9dd2).

**00:45 (9 Dec):** **D.3b HOLD.** Attempt-03 review NOT ACCEPTED: B0 — all 360 chunk-01 worker runs failed (success=False, empty metrics, 0.1–0.6 s); probable un-set PATH in the wrapper (D.3a drivers set it); the synthetic-worker smoke could not catch it. Report 118's chunk-01 'PASS' (and my relay of it) was wrong. Chunk 02 env stop = §3.1 (agreed). Chunk 01 classification (§3.1 host loss → re-run from chunk 01, vs rev 7 §10 worker-runtime STOP) goes to the author after Compute's read-only diagnosis. Wrapper fixes W1–W6 carded (prepare, do not run). R1–R5 closed.

**01:10:** B0 confirmed read-only: all 360 chunk-01 workers ran /usr/bin/python3 3.10 → numpy ImportError (wrapper PATH unset). Chunk 01 marked INVALID in the record (604e92b3); a02 seal manifests committed. W1–W6 prepared (a2531afb; W5 tokenizer hashes PASS; W6 env -i dry run PASS) → Claude recheck routed (requires the real-worker check before launch). Author decision item: chunk 01 §3.1 (recommended) vs §10 STOP.

**01:40:** attempt-03 wrapper recheck ACCEPTED WITH PRE-LAUNCH CONDITIONS (W1–W3/W5 correct; W2 real worker PASS but not in the exact env -i/taskset/CUDA envelope; W4 ledgers not wired). Coordinator confirmed chunk 02 = §3.1. Carded C2 (retry-ledger option, reviewed), C3 (real worker check for all 7 nodes in the exact envelope), C4 (env -i service + preflight-only pass), C5 (host wrapper hashes), and a per-chunk zero-success halt rule. C1 = author's chunk-01 decision (pending).

**01:00:** Compute delivered C2–C5 evidence (06b350e8) → quick Claude check routed. Only C1 (author's chunk-01 decision) should remain after it.

**01:45:** C2–C5 closed (ACCEPTED @ 06b350e8): retry-ledger option fail-closed, 7/7 real workers success in the exact envelope, env -i service + preflight-only PASS, host wrapper d5120c4e. Launch command carded, gated on C1 (author's chunk-01 decision).

**01:30:** merged D.3b production records + four reviews + audit pre-stage → main `d67ab1be` (docs only; the review branches carry the attempt-03 prep/conditions records). Waiting: author C1 (chunk 01 §3.1 vs §10).

**01:50 — AUTHOR REQUEST:** coordinator re-review of the latest PR heads (Agent_paper_B #1 @ 095c9cf1; manuscript #1 @ 6fca5ee5), using Writer's recheck 8b7d9dd2 as handoff; check the signed unit 5 omission path and the latest superseding D.3b classification; record verdict + remaining changes per PR on the coordinator queue (reviews/20261209-author-prs-coordinator-rereview.md); review only, PRs and heads untouched. Independent Claude re-review routed.

**02:25:** coordinator re-review of the author PRs recorded at `reviews/20261209-author-prs-coordinator-rereview.md` on coord/coordinator: Agent_paper_B #1 @ 095c9cf1 ACCEPTED WITH MINORS (D.3b status refresh — HOLD, chunk 01 invalid, classification pending; conditional unit 5 wording per A§12 item 22); manuscript #1 @ 6fca5ee5 ACCEPTED. Both PRs left open.

**02:45:** AUTHOR classified attempt-02 chunk 01 as §3.1 → PLAN §10 '9 December 2026 (a)' R1-D3B-CHUNK01-INFRA on main `d2ec5175c` (D8 OK). Compute authorized to launch attempt 03 from chunk 01 (reviewed wrapper d5120c4e; per-chunk worker-success halt rule).

**03:00:** D.3b ATTEMPT 03 RUNNING on Ada card 5 from chunk 01 (preflight PASS on ee80538c / main d2ec5175; wrapper d5120c4e; retry ledgers installed; sealed a01/a02 roots read-only). Unknown-origin branch `exp/step5-dev-blind-20261209` (commits as 'Paper B Compute', 02:17; 'Step5 blinded dev test', paid STEP API, offline prep only, 0 paid requests, waits for author model/region/budget) — not from a coordinator card; not merged; asked the author whether it is theirs.

**03:10:** author confirmed the Step5 branch is authorized ('用step5扫标签'); waiting for model/region/budget cap + author-set STEP_API_KEY. Card compute/20261209-01 (HOLD on paid requests). Independent review of the Step5 code/protocol to be routed (D.3b first).

**03:40:** Step5 code review CHANGES REQUIRED @ 6c24484f (B1 4xx doesn't stop collection; M1 billed request can escape the ledger; M2 public summary leaks single-row values; M3 known Exp 1 coverage problem undeclared). Fixes carded on compute/20261209-01; no paid request until re-review + author parameters.

**03:30:** D.3b attempt-03 CHUNK 01 PASS (A3/digits_mlp): 18/18 campaigns, **20/20 successful worker runs in every campaign** (360/360), 18 rule skips, 378 manager calls, 456,692 prompt / 50,027 completion tokens; wall 3,277 s; held 0.910 h; cumulative 1.526 h (incl. a01/a02); sealed fc41de33 (1,100 files). Chunk 02 A5/digits_mlp running since 02:18Z (proposer + sidecar ready). Step5 fixes (6252e706) → re-review routed.

**04:45:** Step5 recheck: B1/M1/M3 fixed; one MAJOR left (R1: hidden small cells recoverable by subtraction). Coordinator chose option (a) complementary suppression (no weakening of §6); carded with m-new-1/2. Protocol §1 already records the author's parameters (deepthought, api.stepfun.com China, step-5, CNY 30 cap; worst case CNY 13.77). Paid infer still gated on the fix + re-review + key confirmation.

**05:30:** D.3b chunk 02 A5/digits_mlp PASS: 359/359 worker successes (19–20 per campaign; 17 campaigns ended on the 80-call cap, 1 on the worker cap); 491 calls; wall 3,681 s; held 1.023 h; cumulative 2.549 h; sealed f0767987. Chunk 03 A3/openml_breast_w running since 03:20Z. Carded per-chunk A5 prior_unavailable fraction (signed 1 % STOP rule) + cap-ending counts. Step5 R1 fix (65e36c55) → re-review routed.

**06:10:** Step5 recheck 2: R1 still open across the task/direction partitions (joint subtraction recovers a hidden 1-row cell); fix = suppress all decision cells/pooled for a comparison when either partition needs complementing + joint tests; smaller items carded. Paid run still gated.

**06:40:** Compute pane died at 04:36 (20-min CLI limit; it was sleeping on a Step5 full-suite poll) → relaunched; card note: run long jobs detached, check next round. D.3b runs on Ada tmux, unaffected (chunk 03 in progress).

**07:10:** Step5 joint-partition fix delivered (5d7e7c10) → recheck 3 routed. D.3b chunk 03 A3/openml_breast_w in progress (Compute report 128).

**07:40:** Step5 recheck 3: within-comparison fix holds; cross-comparison additivity still recovers a suppressed row (p9). Carded per-scope suppression + p9 + a general linear-span publication guard (or pooled-only decision values). Paid run still gated.

**08:00:** D.3b chunk 03 A3/openml_breast_w: 260/360 worker successes, 100 failures (min 11 successes/campaign; all 18 ended on the W cap); 437 calls; held 0.845 h; cumulative 3.394 h; sealed 18fd9a78. Chunk 04 A5/openml_breast_w running since 04:11Z. Pooled stage failure rate so far 100/1,079 = 9.3 % (< 18.53 %). URGENT carded: classify the 100 failures (admitted invalid_config classes vs other runtime_error = STOP) before chunk 05; confirm whether the entry enforces the STOPs. Step5 per-scope fix 669e3ec8 → recheck 4 next.

**08:40:** Step5 recheck 4: structural-zero leak (p11) — coordinator chose option (b) minimal decision publication (pooled net utility + counts only, ≥5 one-arm-keep rows; rest private); carded. D.3b failure classification for chunk 03 still awaited.

**08:55:** D.3b chunk 04 A5/openml_breast_w PASS: 264/360 successes, 96 invalid_config; held 0.849 h; cumulative 4.242 h; sealed 5addb46c. Chunk-03 failures classified: 99 invalid_config + 1 YAML ParserError (pre-admitted class, mis-tagged runtime_error) → no STOP; pooled 196/1,439 = 13.62 % (< 18.53 %). Chunk 05 running since 05:03Z. Coordinator finding: §10 STOPs are enforced only at the audit-side stage admission (section_10_verdict) — carded: classify by exception class, disclose the mis-tagged ParserError, halt on any other class or >18.53 %.

**08:55+:** Step5 option (b) delivered (92203e0c; full suite 81 same IDs) → final recheck routed. D.3b chunk 05 running.

**09:40:** Step5 recheck 5: BLOCKING (public_summary crashes on real output; interval shape) + MAJOR (cross-row-set remainders). Coordinator chose option (ii) publish less (pooled decisions only for full_181 step5 vs mean and vs kev-4b, support-gated; reference and qwen4_124 decisions private) + end-to-end test. Carded.

**09:55:** D.3b chunk 05 A3/openml_climate PASS: 292/350 worker successes, 58 invalid_config (+4 proposal_precondition_failed pre-execution, no worker run); 658 calls; min 8 successes/campaign; 1.188 h; sealed 5153ea54. Pooled stage failure rate 254/1,789 = 14.20 % (< 18.53 %). Chunk 06 A5/openml_climate running since 06:14Z. Step5 option (ii) + p0 fix delivered (37e8a792; full suite identical IDs vs full-history base) → final recheck 6 routed.

**10:40:** Step5 recheck 6: one MAJOR left (p14: derived-contrast gate must count actual-keep differences, not net-utility differences); one-function fix carded. Then the final recheck.

**10:55:** D.3b chunk 06 A5/openml_climate PASS: 297/358 successes, 60 invalid_config + 1 admitted ParserError (mis-tagged), 0 non-admitted; 566 calls; 1.088 h; sealed f83b111f. Pooled 315/2,147 = 14.67 % (< 18.53 %). A5 prior_unavailable 0/1,228 fresh forecasts (0 %); no SidecarLost/digest mismatch. Chunk 07 A3/openml_credit_approval running since 07:21Z. Step5 p14 fix (7d77b4de) → recheck 7 routed.

**11:40:** Step5 ACCEPTED @ 7d77b4de (recheck 7; exact ≥5-row gain-support guarantee for both published values). Cleared to run once the config hash matches and the author's STEP_API_KEY is present on deepthought (absent at last check). Merging the code to main after my suite.

**11:30:** D.3b chunk 07 A3/openml_credit_approval PASS (284/360; 76 admitted failures; pooled 15.60 %). Attempt 03 stopped at chunk 08 admission (card 5 busy with another user's process; 7/8 Ada cards foreign-occupied) → §3.1 host admission failure; chunks 01–07 sealed and valid. Carded attempt-04 prep: pass D3B_PRIOR_ROOT, expected-seal allowlist for chunks 01–07, wait-for-empty-card admission, ledger; review then launch from tag 08. Step5 key still absent.

**11:50:** merged the Step5 code chain + reviews → main (suite base vs merge same failure IDs; 7d77b4de ancestor of main). Paid run still gated on STEP_API_KEY.

**12:00:** D.3b attempt-04 prep delivered (ce34109d) → Claude review routed. All 8 Ada cards foreign-occupied at 08:50Z (capacity wait; never touch others' processes). Step5 key still absent.

**12:30:** attempt-04 prep ACCEPTED WITH CONDITIONS (prior root/held through env -i; exact attempt-03 seal allowlist closes W1 and rejects void a02; any-empty-card launch + wait; held start corrected to 7.368906 h). Coordinator applied D2 (no tag-08 ledger, pre-admission convention). Compute cleared to launch attempt 04 at tag 08 after D1–D3.

**12:55:** attempt 04 launched (D1–D3 applied; record 43/43 in a fresh clone) and waiting — all 8 Ada cards held by another user's jobs since ~08:50Z; re-check every 60 s; held total 7.368906 h. Informational AUTHOR item (optional: author may ask the card owner). Step5 key still absent.

**13:00:** D.3b attempt 04 RUNNING chunk 08 on Ada card 0 (card freed; see Compute 138). Step5 key still absent.

**13:55:** chunk 08 (A5/openml_credit_approval) 13/18 at 10:24Z on card 0; another user's process joined the leased card ~09:37Z (permitted share). Carded: classify budget_hit/OOM by co-tenant presence at the seal; a §3.1 infrastructure loss would force a whole-chunk re-attempt. Step5 config hash PASS; key still absent.

**14:30:** D.3b chunk 08 A5/openml_credit_approval PASS (sealed 10:44Z; 288/360 successes; 71 invalid_config + 1 admitted ParserError; no timeout/OOM so no card-share case; held 1.350 h; cumulative 8.719 h). Pooled 463/2,867 = 16.15 % (< 18.53 %). 8/14 chunks sealed. Driver waiting for pinned card 0 (another user's process) before chunk 09; all 8 Ada cards occupied at 11:01Z, so switching attempts would not help — keep waiting. Step5 key still absent.

**14:55:** chunk 09 still waiting for empty card 0; all 8 Ada cards occupied. AUTHOR item: allow admission on a shared card (R1-CARD-SHARE (1), ≥ 34 GiB free) vs keep waiting — the signed D.3b prose says 'empty at admission', so this is the author's call.

**15:20:** AUTHOR allowed shared-card admission → PLAN §10 '9 December 2026 (b)' R1-D3B-SHARED-ADMISSION on main `8349f87e` (supersedes the empty-at-admission prose; ≥34 GiB free; signed code unchanged — it only records co-tenants). Carded: wrapper change for shared admission (review), then end attempt 04 between chunks and start attempt 05 at tag 09 with prior roots a03 + a04.

**15:55:** attempt-05 shared-admission prep delivered (8886aed1) → Claude review routed. Attempt 04 still waiting before chunk 09.

**16:30:** attempt-05 shared-admission prep ACCEPTED WITH CONDITIONS (admission exactly per R1-D3B-SHARED-ADMISSION; signed isolation checks ignore foreign PIDs but still refuse ours off-lease; resume at tag 09 with a03+a04 seals; 45 h report after 36.280821 h more). Compute cleared: end a04 between chunks (H1), H2–H4, launch a05 at tag 09.

**16:30+:** D.3b attempt 05 launched at tag 09 (a04 ended cleanly between chunks per H1–H4; see Compute 143). Step5 key still absent.

**17:30:** D.3b chunk 09 A3/openml_ionosphere PASS (304/360; 56 invalid_config; no budget_hit/OOM; held 1.086 h; cumulative 9.805 h). Pooled 519/3,227 = 16.08 %. 9/14 sealed. Chunk 10 A5/openml_ionosphere started 14:11Z on card 6 — first shared admission (46 GiB free, 1 co-tenant 3 GiB). Step5 key absent.

**18:55:** D.3b chunk 10 A5/openml_ionosphere PASS (first shared admission; 313/360; 47 admitted; no budget_hit/OOM; held 1.119 h; cumulative 10.924 h). Pooled 566/3,587 = 15.78 %. 10/14 sealed. Chunk 11 A3/openml_sonar running shared on card 6 since 15:19Z. A5 prior_unavailable to be reported per A5 chunk (check next report). Step5 key absent.

**19:55:** D.3b chunk 11 A3/openml_sonar PASS (Compute 148; 50 invalid_config; pooled 15.61 %). 11/14 sealed. Chunk 12 running shared. Step5 key absent.

**20:25:** D.3b chunk 12 A5/openml_sonar running (10/18 at 18:12 local); audit provenance pre-check PASS (Compute 149). Carded local/20261209-01: stage-admission receipt builder (exception-class counts, ParserError disclosure), audit pre-steps m2–m4, results-table template — ready for when chunk 14 seals.

**20:45:** AUTHOR: STEP_API_KEY set (under /home/dwong), model step-5, endpoint https://co.air-outer.com/v1 (a relay, not api.stepfun.com). Carded: presence check only (never read the key file); new config with only the endpoint changed + protocol §1 amendment; run audit/estimate/smoke then HOLD for the author's billing check before infer. Asked the author how the key is exposed (profile export vs file) and to confirm relay billing after the smoke.

**21:00:** D.3b chunk 12 A5/openml_sonar PASS (303/360; 57 admitted; no budget_hit/OOM; held 1.229 h; cumulative 13.354 h); pooled 673/4,307 = 15.63 %. 12/14 sealed; chunk 13 A3/tabular_mlp running shared since 17:46Z. Audit blocker (Local): a05 seals list './chunk.json', bound audit parser refuses → carded local/20261209-02 (strip one leading './', row constant → R1-D3B-TERMINAL-AUDIT-B; review; coordinator publishes the new row). Step5: relay config c52a8902, audit+estimate PASS (worst case CNY 13.77); STEP_API_KEY not visible in login/non-login shells → asked the author how it is exposed.

**21:10:** Author showed the key file /home/dwong/STEP_API_KEY on deepthought → carded: load into the Step5 run shell only (never display/log/copy), mode check only, then smoke only and HOLD for the author's billing check.

**21:30:** chunk 13 A3/tabular_mlp running shared (7/18 at 18:23Z); held 13.354 h. Audit seal-path fix delivered (eb85fff4; row constant R1-D3B-TERMINAL-AUDIT-B) → routed to the original audit reviewer. Step5 smoke held: /home/dwong/STEP_API_KEY mode 644 (wider than 600) → asked the author to chmod 600; key not loaded, 0 paid requests.

**22:30:** Audit seal-path fix ACCEPTED (eb85fff4) → merged; PLAN §10 9 Dec (c) R1-D3B-TERMINAL-AUDIT-B published (main b6a7e461); D8 OK; gate passes on published main. D.3b chunk 13 running. Step5: waiting for the author to chmod 600 the key file.

**22:55:** chunk 13 A3/tabular_mlp 13/18 sealed campaigns, 257/257 worker runs succeeded (Compute 153). Stage-admission builder + handoff on audit B (local 2fd7bb2b) → routed to the audit reviewer. Step5: key file still 644 → waiting for author chmod 600.

**23:30:** Stage-admission builder ACCEPTED WITH CONDITIONS C1–C6 @ 2fd7bb2b (review 956fdfa9) — conditions + 14-step order carded on the D.3b card. Builder merge to main deferred to the admission bundle (suite then). D.3b chunk 13 running; Step5 waiting for chmod 600.

**23:55:** chunk 13 A3/tabular_mlp PASS (354/354 succeeded, 0 failures; held 1.473 h); pooled 673/4,661 = 14.44 %. 13/14 sealed; cumulative 14.827 h. Chunk 14 A5/tabular_mlp (last) started 19:15Z shared card 6. Audit checkout B staged on deepthought /work (gate PASS; no stage). /ceph/dwong over quota (EDQUOT) → Step5 outputs moved to writable fs (carded); told the author. Step5 key still 644.

**00:00 (10 Dec local -1h):** D.3b PRODUCTION COMPLETE — chunk 14 A5/tabular_mlp PASS (351/351 succeeded; held 1.514 h). Stage: 5,012 charged, 4,339 successes, 673 failures (667 invalid_config + 6 admitted ParserError, 0 other) = 13.43 % < 18.53 %; 83 precondition exclusions; 6,611 LLM calls; 0 parse failures; 0 reasoning-token calls; A5 fallbacks 0/2,675; held 16.341 h (< 45 h). COMPLETION 922f5ae7, ADMISSION 73287077 (section_10 PASS) built by accepted builder → admission review (C1/C2/C5) routed. Step5: output dir /work/dwong/step5_20261209 ready; key still 644.

**00:30:** Admission receipt ACCEPTED WITH CONDITIONS R1–R2 @ 877fa9a2 (review 8d06aa71): all 14 chunks internally consistent; 673/5,012 = 13.4278 %; seals 01–08 = allowlist; builder provenance met. Digest 73287077… NOT posted until Compute runs host checks K0–K7 (per-run exception class + location; key names; fallback_stop; run_done; ledgers; tag-07/08 shared trial ID). Carded.

**00:30+:** Compute 156: K0–K7 run read-only on Ada; all expected except K2 format (supplement: 667 = 511 not-in-allowed + 156 out-of-range value-validation, 6 ParserError at yaml load, no traceback anywhere) and K4 needing the production AR_HARNESS_ROOT; no receipt number differs → routed a short check to the reviewer before posting ADMISSION 73287077.

**00:45:** Author chmod 600 the Step5 key → Compute carded: verify mode, load, smoke only, hold.

**01:05:** ADMISSION digest 73287077 POSTED (review 876b305d: R1–R2 closed; no hidden runtime error in all 673 failures; A5 fallback 0/2,675 via signed fallback_stop). Compute cleared for stage → run on deepthought → audit-seal review (stop there).

**01:30:** D.3b stage PASS (stage seal 2d86db53, 3,453 files; transfer rehash PASS). Terminal audit a STOP at worker-runtime gate (PATH, before any campaign, sealed); attempt b RUNNING on deepthought (tmux d3b-terminal-audit-20261210b). Step5 smoke PASS: served step-5, 305/74/379 tokens, computed CNY 0.003615 → author billing check pending; infer on HOLD.

**01:30+:** D.3b terminal audit b PASS (exit 0, 35 min; 252 campaigns / 2 groups; audit seal d99f0cee; 6,298 files verify; no STOP/capacity). Audit-seal review routed (incl. 3,453 vs 3,452 staged-file count discrepancy between reports 157/158; attempt-a re-attempt legitimacy). finish NOT started. Step5 infer on HOLD for author billing check.

**02:10:** Audit seal d99f0cee ACCEPTED (fd17fd5f). S1 attempt-a disposition + S4 runbook erratum recorded on the D.3b card. Compute cleared: S3 checks → m2 → m3 → finish (once) → m4 → m5.

**02:20:** AUTHOR: Step5 billing confirmed ('Step5 扣费核对一致，可以跑推理') → infer + freeze cleared; stop at FREEZE.json for independent acceptance before score.

**02:55:** D.3b finish PASS (one invocation; FINAL_OUT seal 14d24ef5; results.json 4 arms A0/A2/A3/A5, 5 paired intervals; m3 D.3a family reproduced exactly; m4 1,260 start-config metrics identical, run_sha256 differs (whole-row digest) — disclosed). Finish review routed (+ field mapping for the author's table). Step5 infer RUNNING (60/181 at 22:49Z; 56 valid, 4 invalid_output; CNY 0.44; no retries).

**03:20:** D.3b finish ACCEPTED (64505785; FINAL_OUT 14d24ef5). Compute carded F1 (verify + write-protect), F2 (provenance), F3 relay FINAL_OUT into docs/r1/reports/d3b_final_20261210 + AUTHOR_TABLE.md from results.json only.

**02:15 (10 Dec):** AUTHOR: workers on step-5, daily cap 170 CNY (all step-5 workers together), switch Local first. Codex+step-5 works but ~86k tokens per trivial call; author asked for DSH → DSH+step-5 via relay works (tool calls OK; relay reports cache hits). Added tools/step5_worker.py (shared daily ledger at agent_paper_B-workers/.step5-spend/, per-step cost at StepFun list prices 7/0.7/20 CNY per M, kills the round at the cap and waits until the next local day; key file read into the child env only, mode-600 check — Mac key file chmod 600 by coordinator) and wired start_workers.py (STEP5_ROLES=('local',); backup at ~/.paperb-coordinator/_tool_backups/start_workers.py.bak-20261210). Guard tested (normal + cap paths). **Local switched to DSH step-5** (idle-checked). Estimate at step-5 prices from last 24 h: Local ≈ 110 CNY/day (fits); Compute ≈ 68 rounds/day × ~15 CNY ≈ 1,000 CNY/day (does not fit 170) → Compute stays on deepseek-flash pending the author. Watch: DSH 30 s tool-call timeouts on long commands.

**02:25:** AUTHOR: 'Compute 保持 deepseek-flash' — Compute stays on DSH deepseek-flash; only Local uses step-5 (170 CNY/day ledger).

**02:30:** D.3b final relay F1–F3 done (compute-20261210-d3b-final @ 87c33b55; FINAL_OUT copied, SHA256SUMS 14d24ef5 verifies; AUTHOR_TABLE.md from results.json; FINAL_OUT etc. write-protected; F1 deviation: 3 identical analysis_started copies (wrapper captures) — disclosed) → table check routed. Step5 infer+freeze PASS (FREEZE 5cdb43dc; 174 valid / 7 invalid_output; CNY 1.34; 0 retries) → FREEZE acceptance routed; score after acceptance. Local on step-5: 12.12 CNY after ~15 min / 63 steps (context ~287k per step) → burn rate higher than estimated; watching vs 170 cap.

**02:55:** D.3b AUTHOR_TABLE ACCEPTED (9b22818c; every cell = results.json; coordinator cross-checked) → relayed to the author; D.3b record integration branch built, suite base vs merge running before main. Step5 FREEZE 5cdb43dc ACCEPTED (d4c38f27) → score carded (exact command). C1: merge relay amendment 660bb7be with the Step5 record.

**03:20:** D.3b record MERGED to main 83696b7f (admission + host checks + stage + audit seal + finish + final relay + AUTHOR_TABLE + all reviews + accepted admission builder 2fd7bb2b/review 956fdfa9); suite base vs merge SAME-FAILURE-IDS; D8 OK; SHA256SUMS on main = 14d24ef5. D.3b closed loop (author directive steps) complete; results table relayed.

**03:30:** Step5 score PASS (compute 163; attempt a stopped at D8 guard pre-label (sparse checkout), attempt b exit 0; public 7411ced8; reference_check ok) → score-record review routed. Local first DSH step-5 round ended rc 0 at 00:25 (66 steps, 12.99 CNY; branch local-20261210-round-dsh-step5).

**03:50:** Step5 score record ACCEPTED WITH CONDITIONS (18ce34dc): attempt b is the single scoring, §5 holds; S1 wording fix for attempt a (it loaded roster target files before the D8 stop; no Sweep 2 labels, nothing computed) carded. Readout relayed to the author. Then merge Step5 bundle (C1 amendment) to main.

**04:30:** Step5 record MERGED to main 21f7051a (docs only; PLAN untouched; D8 OK). Step5 + D.3b cards closed. Local step-5 spend today 18.71 CNY (98 steps). Next: author's call on what follows D.3b (Paper C, D.3c, HPO-REF, Gemma attempt 3 per the 8 Dec order); A4 amendment before any test release.


## 10 Dec 2026 — work order updated (author-approved runbook §2; main 76533ec8)
Author approved the 10 Dec runbook §2; the three doc changes (canon/PAPER_B_PLAN.md, canon/PAPER_C_PLAN.md, next-phase runbook) were
verified (bases = main; cited facts checked) and committed separately (branch coord-20261210-work-order) and merged to main 76533ec8.
D.3b and Step5 analyses are closed.
| Track | Owner | Card | Next milestone |
|---|---|---|---|
| P0 A4 + offline gate | Local → Coordinator/Author → Compute | local/20261210-01 | A4 amendment + authorization drafts, A4-only freeze checker, two-record release binding + prerequisite checker → review |
| P0 C1 control errors | Local → Coordinator/Author → Compute | local/20261210-02 | unit 5 c1_rates.py + chain-check mode → review → CONFIRM row → chain check committed |
| P0 manuscript D.3b + E-SYN | Writer | writer/20261210-01 | both variants filled; LADDER row; two E-SYN panels after the theorem; builds |
| P1 theory diagnostics | Writer (Design role) → Local | writer/20261210-02 | inventory of five checks; two prioritized analyses specified |
| P1 HPO-REF prep | Compute | compute/20261210-01 | inert preflight + stage note |
| P1 D.3c smoke | Compute (+Local) | compute/20261210-02 | prerequisites check, engineering smoke |
| Parallel Paper C Q2 design | Local (Design role) | local/20261210-03 | design for review; collection waits for B milestones on both tracks |
| Deferred | — | — | Gemma attempt 3 after HPO-REF prep and the D.3c smoke |
Known author signatures ahead (coordinator brings each as one line): A4 amendment + authorization; A4 supplementary-freeze confirm (or
omission); CONFIRM row(s) for units 3–5 (unit 5 at least); signed test/evaluation release; HPO-REF and D.3c stage approvals.
No separate Design worker session exists; Design tasks are on Local (Q2) and Writer (diagnostics inventory).

**03:55:** Writer delivered writer/20261210-01 (manuscript branch writer-20261210-01-d3b-esyn-manuscript @ 1beeae65; both builds pass, 46/45 pp) → independent review routed. Writer now on writer/20261210-02 (diagnostics inventory). Local on P0 cards (step-5: 28.77 CNY today, 155 steps). Compute on HPO-REF/D.3c prep.

**04:30:** Manuscript delivery ACCEPTED (review 50a9bd97 @ 1beeae65; numbers match results.json/analysis.json; both builds rebuilt 46/45 pp). Follow-up card writer/20261210-03 (2 minors, 2 nits, §3 item 7 appendix items).

**04:25:** Writer delivered writer/20261210-02 inventory (09634f73) → review routed; Writer restarted onto writer/20261210-03. In progress (branches, no report yet): Local C1 unit 5 (ffbf05ad), Local A4 round; Compute HPO-REF (14080a6c) and D.3c prerequisite check (5c5763d2, pending). Local step-5 spend 59.84 CNY (258 steps) — on pace to reach the 170 cap in a few hours.

**04:55:** Diagnostics inventory ACCEPTED WITH CONDITIONS (62740942). Coordinator took small-cluster option (a) (instance-grouped cross-fit over train+dev; P2 on train+dev) — engineering/analysis choice within the authorized descriptive scope. Card local/20261210-04 (after P0 units) with conditions 1–7 incl. A4 firewall and no ni_masking.

**05:00:** Compute 166: D.3c smoke BLOCKED at prerequisites (6 missing: pre-declaration pins/signature, C1–C9 units, fixture, sidecar digests, seed-namespace check, engineering-scope authorization) → card local/20261210-05 (Local/Design, below P0); coordinator drafts the engineering authorization once units exist. Writer follow-up delivered (writer-20261210-03 @ 1adf1b30). Worker-routed reviews: C1 unit 5 NOT ACCEPTED (4 majors; Local fixing); HPO-REF stage NOT ACCEPTED @ 14080a6c (Compute fixed → 4d0969cd). Local Q2 design on branch (43707be3), report pending. Local step-5 97.22 CNY (355 steps).

**05:30:** HPO-REF stage unit ready (compute 167: inert preflight PASS; 252 campaigns, ≤5,040 worker runs; pins bound; worker re-review ACCEPTED @ b5bf358) → coordinator Claude review routed (incl. stage note for the author's stage approval). C1 unit 5: Local fixed majors (dbce2723), worker re-review still flags comment normalization (297b56d7). Local's step-5 round hit the 90-min timeout without a coord/local report (work on branches); spend 131.26 CNY (431 steps) — cap 170 likely reached next round. Writer idle (queue empty except future items).

**06:00:** HPO-REF coordinator review NOT ACCEPTED @ b5bf3582 (2a8a773d): B1 worker stack differs from D.3 (sklearn 1.5.1/NumPy 1.26 vs 1.8.0/2.4.4); M1 engineering smoke (6301–6302) + CPU-hour projection; M2 CPU lease/co-tenancy; M3 analysis section; m1–m4 → carded to Compute.

**06:00+:** No new deliveries. Compute fixing HPO-REF (47ba3ddd: shared CPU lease root, smoke audit scratch; 20-min round limit hit, retrying). Local on C1/A4 (step-5 137.37 CNY). Writer idle.

**06:30:** Local hit the step-5 170 CNY daily cap at ~04:20 (589 steps) and waits ~19.6 h until the next local day (00:01 CET). P0 A4/C1 stalled on Local until then — asked the author (raise cap / temporary Codex). Compute HPO-REF fixes progressing (76b123cb: smoke-c PASS, new preflight, worker-env note; report pending).

**07:00:** Compute 168: HPO-REF fixes answered (tip c8cb8ec1; smoke c PASS 160/160; projection 3.92 CPU-h primary, ≈9–14 h expected, ≤37.5 h bound; new inert preflight PASS) → coordinator re-review routed (with draft approval line). Local still at step-5 cap.

**07:30:** HPO-REF re-review ACCEPTED (6662ee1a @ c8cb8ec1); note sha f8b9e89e re-hashed by coordinator → AUTHOR.md stage-approval item with proposed reply. Local still at cap.

**08:30:** HPO-REF stage unit merged to main (suite SAME-FAILURE-IDS; D8 OK); note draft on main still f8b9e89e (unsigned). Awaiting the author's stage approval; Local at step-5 cap.

**09:30:** While Local is capped: routed Claude review of the existing 8 Dec A4 staged drafts (local-20261208-03-a4-staged-drafts @ 3d5822c6) — scope: fit to R1-A4-STAGED-FREEZE/R1-BX-D9, consistency with the A5 predict-only path, staleness, missing items + owners. Still awaiting the author: HPO-REF approval; Local cap choice.

**10:00:** A4 drafts review NOT ACCEPTED (883aebbd): text fixes T1–T8 → Writer (writer/20261210-04, unblocks while Local capped); code items 3–6 stay on Local (card updated; B4: release.py change needs signed G.5 code-pin supersession); Compute item 10 host hash check now. Five A4 author decisions → AUTHOR.md with proposed reply.

**10:15:** AUTHOR: 'step-5 去除上限，就使吧' → DAILY_CAP_CNY = inf in tools/step5_worker.py (ledger still records spend; backup _tool_backups/step5_worker.py.bak-20261210-cap170); Local round limit 90 → 180 min (rounds were cut before their report); Local restarted (was in cap wait, no round running).

**11:55:** Writer delivered A4 draft revisions T1–T8 + G.5 code-pin supersession draft (writer-20261210-04 @ 68178325) → re-review routed. Local resumed (uncapped), on A4 code (branch local-round/a4-gate-20261210). step-5 today 184.10 CNY (640 steps). Awaiting author: HPO-REF approval; A4 five decisions.

**12:30:** A4 drafts recheck ACCEPTED WITH MINORS (510f1a3a): amendment signable after D1 + 2 wording edits; D5 card floor made numeric (max(34 GiB, peak+4 GiB)); supersession draft needs S1–S3 (S3: release.py change merges only with/after signed supersession; train/dev readers stay on release.py 5b5f6d4f) → Writer edits carded; S3 added to Local card; AUTHOR.md reply updated.

**13:00:** AUTHOR approved HPO-REF and decided A4 items → PLAN §10 10 Dec (a): R1-HPO-REF-STAGE (signed note hpo_ref_20261210.md b2c4fa1f, paper e97890db) + R1-A4-DECISIONS; main f09d73f1; D8 OK. Compute cleared to launch HPO-REF; Writer to fill A4 slots + 2 edits → recheck → amendment signature.

**13:30:** HPO-REF production LAUNCHED once (compute 178; tmux hpo-ref-prod-20261210a, started 09:15:30Z; 24/252 ended at 09:20Z; cpus-0-23 lock; no STOP). A4 item 10 host check PASS (worker review accepted @ c52e5c60). Writer filled A4 slots (28adcf51) → final recheck routed before the amendment signature. Local step-5 220.76 CNY (750 steps).

**14:00:** A4 amendment recheck ACCEPTED (77b028db @ 28adcf51; sha 13dce2d2 re-hashed) → signature item in AUTHOR.md.

**14:30:** HPO-REF STOP (compute 179): 252/252 campaigns sealed, 5,040/5,040 worker successes, 3.22 worker-CPU-h; launcher KeyError openml_climate in _sigma_table (wrong noise summary) before any audit. No relaunch. Remedy prep carded to Compute (fix + coverage preflight + re-issued note draft + review); author asked for remedy A/B (AUTHOR.md). Local step-5 301.99 CNY.

**15:00:** Local active but unpushed since 03:11: local commits on a4-gate-release-path-v2 (540e7a09: A4 runner, signed decisions, supersession checks, PRE-SELECT evidence) and c1-unit5 (d23cbb2a; worker reviews R5/R6). Compute preparing HPO-REF remedy A (f68dab6c: fix, input audit, stage-20261210g preflight). step-5 360.14 CNY (1,052 steps). Awaiting author: A4 amendment signature; HPO-REF remedy.

**15:55:** HPO-REF remedy A ready (compute 180; reissue draft; worker review ACCEPTED @ d098cf62) → coordinator Claude review routed. Local round 2 ended on timeout again without pushing A4/C1 → push-every-commit + hourly checkpoint rule added to both P0 cards. Q2 design final (40eb133d; worker review accepted 46eb22ec) — coordinator review after Local reports. step-5 414.29 CNY.

**16:30:** HPO-REF remedy review ACCEPTED WITH CONDITIONS (760694d2): fix verified; R1 new signed path hpo_ref_20261210b.md, R2 supersession + attempt-1 never audited, n1, + recommended 5-node engineering smoke → carded. Author still to choose remedy A.

**17:00:** Compute 181: HPO remedy R1/R2/n1 applied (note d3a620d8; signed path hpo_ref_20261210b.md) + five-node audit smoke PASS (100/100, 50/50) → short recheck routed. Local pushed A4 branch (local-20261210-01-a4-gate-release-path-v2 @ 439d17d7; runner, PRE-SELECT/isotonic, supplementary assembler/checker, two-record release grammar, prerequisite checker; full suite running) and C1 unit 5 (worker review accepted b5323870) → coordinator Claude review of C1 unit 5 routed (for the CONFIRM row). step-5 443.81 CNY.

**17:30:** HPO-REF remedy recheck ACCEPTED (1ea5f05b @ f31f1825; note d3a620d8 re-hashed). Ready to sign to hpo_ref_20261210b.md + publish R1-HPO-REF-STAGE-B the moment the author chooses A with delegation.

**18:00:** C1 unit 5 coordinator review ACCEPTED WITH CONDITIONS (17c97078 @ d23cbb2a; c1_rates.py 9ca9dc66): chain check refuses on main (dataset.py ≠ release commit a9d8ff5e — correct per A§7.4(4)) → Local prepares a committed chain-check checkout (dataset/features at a9d8ff5e bytes) + C2 hash checks; then Compute runs the label-free chain check; then CONFIRM row to the author. Units 3/4 absent → omissions unless bound.

**18:30:** AUTHOR: 'HPO-REF 按方案 A，重发 note 审过后由协调者发布并推 main. 签 A4 修正案'. Prepared on coord-20261210-hpo-b-a4-sign @ d887335c: signed re-issue docs/r1/authorizations/hpo_ref_20261210b.md (d1ca8933; launcher parser: only approved/signed_by differ in the key block, note_approval(require_signed) PASS); signed A4 amendment docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md (139339a6; header line only); PLAN §10 10 Dec (b) R1-HPO-REF-STAGE-B + R1-A4-SUPPLEMENTARY-FREEZE; merges of the HPO stop/remedy branches + reviews and the A4 writer drafts. Full suite base vs merge running before main.

**19:00:** Local reported a diagnostics preflight scope incident (globbed 144 test-instance sweep-1 raw search ledgers before filtering; counts/hashes only, discarded; no labels/sealed paths) → coordinator classified: disclosed procedural deviation, no exposure; train/dev-only implementation may proceed with a pre-open root guard. Local also pushed A4 R2 fixes (6a62988a). C1 chain-check checkout not yet pushed. HPO-B/A4 suite still running. step-5 483.90 CNY.

**19:45:** MERGED to main: R1-HPO-REF-STAGE-B (signed re-issue hpo_ref_20261210b.md d1ca8933) + R1-A4-SUPPLEMENTARY-FREEZE (signed A4 amendment 139339a6) + HPO stop/remedy branches + reviews + A4 drafts; suite SAME-FAILURE-IDS; D8 OK. Compute cleared to launch the HPO-REF re-run at stage-20261210g.

**20:30:** Local delivered C1 chain-check checkout (95a1eb17; pinned files + hash-checked runner) → short coordinator check routed (17c97078 reviewer). Compute: prepare clone; run after verdict. HPO re-run cleared (Compute busy, will pick up). A4 R2 branch refreshed (2ff2d6f4). step-5 516.24 CNY.

**21:00:** C1 checkout check NOT ACCEPTED (a8c09964): c1_rates.py B1 — sweep-1 index/classification path equality can't pass on real inputs (A§7.4(4) says paths set aside, sha only). Fix carded to Local; 9ca9dc66 withdrawn as CONFIRM basis; chain check waits for the fixed, re-reviewed file.

**21:30:** HPO-REF re-run LIVE (compute 183): started 13:24:08Z under hpo_ref_20261210b.md, stage-20261210g; campaign phase complete 252/252, 5,040/5,040 worker successes, 3.15 worker-CPU-h; audit phase started, the sigma fix passed its first production audit call; no STOP. C1 B1 fix in checkout (3c5d3597; c1_rates.py b74551a4), worker review R9 pending full suite → coordinator review after. A4 dry-run refreshed (ab439328). step-5 562.32 CNY.

**22:30:** C1 B1 fix (checkout 3c5d3597, c1_rates.py b74551a4; worker review accepted cfb71f6c) → coordinator re-review routed; Compute told to hold the run (it was preparing). A4 code final (ab439328; Local: full suite zero new failures) → coordinator Claude review routed (items 3–7, S3 sequencing). HPO-REF re-run auditing. step-5 610.49 CNY.

**23:00:** C1 re-review ACCEPTED WITH CONDITIONS (c969939d @ 3c5d3597; c1_rates.py b74551a4). Per A§7.4(3) chain check runs before signing → Compute cleared to run it once (data-root refresh first; exact command on the card); CONFIRM row to the author afterwards with the receipt.

**23:30:** A4 code review NOT ACCEPTED (e05e0ab6 @ ab439328): B1 admission floor checked after server load (48 GiB card can't pass), B2 props check can't pass, B3 admission refusal burns an attempt, B4 duplicates treated inert (signed rule: no-op only), B5 PRE-SELECT population; + S3: runner and modified release.py share a tree → coordinator chose split (b): runner on original release.py merges now; release.py change lands with the signed supersession. Carded to Local.

**00:00:** C1 chain check PASS (compute 184; attempt-06 exit 0; exact; 576/576 campaigns; 10,011 proposals; 963 kept; no label/eval read; receipt SHA256SUMS verified by coordinator; code_sha256 b74551a4). Attempts 04–05 setup refusals before input read (no .git; missing AR_HARNESS_ROOT) disclosed; binding sweep-1 classification path /ceph→/work byte-identical (per B1 review). CONFIRM row → AUTHOR.md. Theory diagnostics: worker final acceptance (f98e75f3) → coordinator review next. step-5 659.57 CNY.

**00:45:** AUTHOR asked about agent_paper_B-workers ('能不能删掉？未来能不能不要写这么多无用的僵尸文件'). Inventory: 393 worktrees (3 live, 381 clean+pushed, 9 keep: 7 dirty, 2 unpushed); 290 old (>24 h, not today's) safe ones = 70.2 GiB; Mac disk 100 % (7.4 GiB free). Asked the author to confirm removal of the 290. Standing hygiene rule tasks/HYGIENE_WORKTREES.md for all workers.

**01:10:** HPO-REF audit 73/252 (compute 185). Local idle after its round → restarted onto the A4 B1–B5 fixes + split. Disk free 7.3 GiB; awaiting the author on the worktree cleanup and the C1 CONFIRM row.

**01:40:** Worktree cleanup done (author: '清单删除可删的 worktree'): 281 removed with git worktree remove (each re-verified clean + pushed), 9 refused (untracked files; kept), 0 skipped; prune run. Free disk 7.3 → 77 GiB. 113 worker worktrees remain (3 live, 91 recent, 9 dirty/unpushed, 9 refused, + nested). Next: inventory local/ (205 GB) and _to_delete (90 GB) for the author.

**02:30:** HPO-REF audit progressing (compute 187). Disk free 232 GiB (deletion of 159 old .local-round dirs + _to_delete in progress). Storage protocol drafted (branch coord-20261210-storage-protocol @ c7191153); external SSD /Volumes/mac_mini_backup verified (APFS, SSD, USB, empty, writable) — awaiting author confirmation. Awaiting author: C1 CONFIRM row. step-5 740.87 CNY.

**02:45:** Scratch deletion done (author: '删除 .local-round 旧临时目录和 _to_delete'): old .local-round dirs deleted + _to_delete/cleanup-20261208 deleted; each re-checked (inside .local-round, not a registered worktree, no change in 48 h). Free disk now reported to the author.

**04:00:** HPO-REF audit 204/252 (compute 191). Local round ended on the 180-min timeout (last checkpoint 17:54; A4 split branches a4-runner-final 221d21dd, a4-release-on-runner c9f797a3 pushed) → restarted immediately (it had sat idle 30 min). step-5 896.07 CNY. Awaiting author: storage protocol; C1 CONFIRM.

**04:30:** HPO-REF attempt-2 STOP (compute 192): 252/252 campaigns, 216/252 audits (6 nodes complete), worker-python probe failure at first tabular_mlp audit (transient; probe passes now; cause not preserved); sealed. Remedy prep B carded to Compute (audit-completion of 36, probe cause + bounded retry); author asked A/B/C (AUTHOR.md).

**05:10:** AUTHOR adopted the storage protocol ('协议按草稿执行，备份到 /Volumes/mac_mini_backup/paperb_evidence/') → merged to main 0b303864 (D8 OK); workers pointed to it (tasks/HYGIENE_WORKTREES.md). First backup done: git bundles (Agent_paper_B main + coord branches 72 MB; manuscript --all) verified with git bundle verify + SHA256SUMS on the SSD; ~/PaperB_evidence created and synced (empty). Daily: bundle + rsync + verify, one line in STATE.

**05:45:** AUTHOR: 'HPO-REF 补救方案选B， C1 单元 5 的 CONFIRM 行我签字'. Branch coord-20261210-c1-confirm-hpo-b @ 38391600: C1 unit 5 code (c1_rates.py b74551a4; main's dataset.py 60e8ac92 kept — checkout-based branches NOT merged, only their review/receipt docs), reviews, chain-check receipt (c96994c6); PLAN §10 10 Dec (c) R1-POSTFREEZE-C1-UNIT5-CONFIRM + R1-HPO-REF-STAGE-REMEDY-B. Suite running before main. Compute continues remedy-B prep.

**06:00:** A4 split delivered (runner-final c33271d9 on original release.py; release-on-runner e2575bb2), worker reviews accept → coordinator re-review routed. HPO remedy-B branch at 403bbe03 (report pending). C1/HPO-B merge suite still running. step-5 1,068.32 CNY.

**06:30:** A4 runner re-review ACCEPTED WITH MINORS (8d35f00e @ c33271d9): B1–B5/m1–m5 closed; release.py on runner = 5b5f6d4f, prereg_frozen passes (A4 + C1 can read train/dev). Before merge: n1 measure step (peak receipt), n2 matched full suite. Release branch staged only (full review at supersession tip). Next after merge: Compute Ada preflight → roster digest → dry-run → run authorization to the author.

**06:45:** MERGED to main: R1-POSTFREEZE-C1-UNIT5-CONFIRM + R1-HPO-REF-STAGE-REMEDY-B, C1 unit 5 code (c1_rates.py b74551a4; main dataset.py/release.py unchanged), reviews, chain-check receipt; suite SAME-FAILURE-IDS; D8 OK.

**07:00:** HPO remedy B prepared (compute 193; 403bbe03; completion note draft 786ceb0b; 0 new suite failures) → coordinator review routed. Local A4: n1 measure step added (ff4bdf7e), report pending. step-5 1,100.91 CNY.

**08:00:** HPO remedy-B completion published (R1-HPO-REF-STAGE-COMPLETION; signed note hpo_ref_20261210c.md 9a5773d1; paper 403bbe03; review 0bfc264f) — suite SAME-FAILURE-IDS, D8 OK; Compute cleared to run the 36-audit completion once.

**08:15:** A4 runner: n1 measure step added (0c945b3a; worker review accepted) → short coordinator recheck routed; full suite at c33271d9 0 new. Diagnostics: coordinator decided F4 (hash-only full-table byte read authorized; train/dev rows only parsed) and confirmed the A4 firewall is not a run blocker → Local/Compute may run P1/P2. D.3c: Local blocked on an author row for scoping-memo Q1–Q8 → AUTHOR.md.

**08:45:** A4 runner recheck ACCEPTED WITH MINORS (46154a37 @ 0c945b3a): measure step correct; release.py 5b5f6d4f; Local full suite at tip 0 new. Integration branch coord-20261210-a4-runner (runner + n1 review merged; other review branches docs-only — they sit on the old combined tree); coordinator suite running before main. Then Compute: measure → admit → preflight on Ada.

**09:15:** A4 runner MERGED to main (suite SAME-FAILURE-IDS; D8 OK; release.py unchanged). Compute carded: Ada measure → admit → preflight → roster digest + build-inputs → train/dev dry-run (values-free); then the run note to the author.

**09:45:** HPO-REF completion attempt-1 STOP (compute 195): operator error (sparse checkout missing D28 summary) after lease, before any audit; scene intact. Attempt-2 prep carded (full pre-check incl. sigma, preserve receipts, full checkout, re-issued note); author asked for a retry row (AUTHOR.md).

**10:15:** Diagnostics handoff accepted (e35fbd69; worker review 090af7aa; full suite 0 new) → carded compute/20261211-01 (after HPO completion attempt 2 and A4 Ada steps). Compute preparing HPO completion attempt 2 (88f2b8b5). step-5 today 1,159.94 CNY.

**10:30 (11 Dec):** AUTHOR allowed HPO completion attempt 2 → PLAN §10 11 Dec (a) R1-HPO-REF-STAGE-COMPLETION-RETRY merged to main (D8 OK). Compute finishing attempt-2 prep → review → coordinator publishes → run. Author asked for an explanation of D.3c Q1–Q8 (sent).

**11 Dec 00:30 daily:** backup OK → /Volumes/mac_mini_backup/paperb_evidence/git/20261211 (Agent_paper_B main+coord bundle, manuscript --all bundle; verified; evidence store 0 files; drive 149 MB). Disk free 347 GiB; worktrees 135 (up from 113 — today's HPO/A4 tasks); .scratch local 5.5M, writer 9.7M. step-5 10 Dec total 1,159.94 CNY. Compute preparing HPO completion attempt 2 (39914c8f). Awaiting author: D.3c Q1–Q8.

**00:50:** AUTHOR decided D.3c Q1–Q8 as recommended → PLAN §10 11 Dec (b) R1-D3C-SCOPE-Q1-Q8 on main (D8 OK); local/20261210-05 unblocked (after P0 A4).

**01:10:** HPO completion attempt-2 prep (39914c8f; worker review accepted with minors) → coordinator review routed. A4 build-inputs STOP (compute 197): runner's strict JSON rejects NaN in the signed sweep-2 table (no label read, no GPU) → reader fix carded to Local (top priority). Local was idle with D.3c now unblocked → restarted.

**01:50:** HPO completion attempt-2 note published (R1-HPO-REF-STAGE-COMPLETION-B; hpo_ref_20261210d.md 13e3e8ab; suite SAME-FAILURE-IDS; D8 OK). Compute cleared: move receipts → clean full checkout → pre-check with --note/--preserved-attempt → complete-audits once. A4 NaN-reader fix in progress (0d89bf89).

**02:00:** HPO completion attempt 2 LAUNCHED (compute 199; D1 pre-check PASS). A4 NaN-reader fix (0d89bf89; worker review accepted; matched suite 0 new) → coordinator review routed.

**02:30:** A4 NaN-reader review NOT ACCEPTED (b2fa040a @ 0d89bf89): Sweep 1 table still read strictly (would STOP build-inputs) → fix carded to Local; minor hash-before-parse; Compute to confirm Sweep 1 node set values-free.

**03:00:** HPO-REF COMPLETE: completion attempt 2 PASS (252/252 audits; 0.93 audit-CPU-h; scene intact); worker result review accepted with minors (1862b3d3); single analysis ran once, D.3a/D.3b families reproduced exactly; 4 descriptive reference rows (RS−A0, SMAC3−A0, RS−A2, SMAC3−A2) → coordinator result review routed before relay/merge. A4: Sweep 1 table has 653 openml_wdbc rows → coordinator decided explicit skip of non-t0 nodes (consistent with the signed 6,658-ID population), carded with B1.

**03:30:** HPO-REF result ACCEPTED (c19c68aa): completion per note; single analysis reproduces D.3a/D.3b exactly; four descriptive rows recomputed (coordinator cross-checked report.json); usage 5,040 runs, 2,394 RS draws, 2,520 SMAC3 asks, 0 LLM calls, no GPU. Compute carded to assemble docs/r1/reports/hpo_ref_final_20261211/ for main (W1–W4). Results relayed to the author.

**03:45:** HPO-REF record branch (ea434425) verifies except a missing completion-cotenancy.log (gitignored) → Compute to force-add; then merge. Local on A4 Sweep 1 fix (step 408). step-5 100.57 CNY.

**04:05:** HPO-REF final record MERGED to main (a8371656; 13/13 SHA256SUMS incl. cotenancy log) + review files. HPO-REF stage closed. Local delivered D.3c C1 controller hook (harness branch local-20261211-d3c-c1 @ c9d26a8d; worker review accepted) but the P0 A4 Sweep 1 fix is not yet pushed → priority reminder carded.

**04:30:** Diagnostics P1/P2 ran (compute 204; attempt a shallow-clone setup refusal preserved; attempt b complete; train/dev only) → coordinator review routed. Local round timed out and sat idle → restarted (A4 Sweep 1 fix first).

**05:00:** Diagnostics result ACCEPTED WITH CONDITIONS (de8be21a): P1 'no improvement' = estimation failure (uninformative about NI); P2 not estimable by declared rule; missing 10 Dec incident disclosure → Compute docs-only addendum carded; Writer card writer/20261211-01 with the review's allowed wording (after addendum).

**05:30:** Deliveries: A4 Sweep 1 reader fix (b41e16ed; non-t0 skip + NaN sweep1 schema) → coordinator recheck routed; diagnostics record addendum R1–R8 (af46ec21; worker review accepted) + Writer appendix (23717e8b) → coordinator check routed (same reviewer). step-5 158.23 CNY.

**06:00:** Diagnostics record addendum ACCEPTED (af46ec21) and Writer appendix ACCEPTED (manuscript 729bcc7f; both builds) — review c9e5d69a. Diagnostics record (code theory_diagnostics.py + run outputs + addendum + reviews + inventory) integration branch built; coordinator suite running before main.

**06:15:** A4 Sweep 1 reader recheck NOT ACCEPTED (8ba9f547): Local implemented my skip rule correctly, but the rule was wrong — the signed 6,658 population includes openml_wdbc (ARMS-WDBC A; t0_nodes is the evaluation set only). Corrected rule carded (8 T0 nodes for population/repeat keys/PRE-SELECT, as A3/A5); Compute values-free node + NaN/Infinity token counts carded.

**06:45:** Theory diagnostics record MERGED to main (suite SAME-FAILURE-IDS; D8 OK): theory_diagnostics.py + run outputs (round204) + addendum (af46ec21) + inventory + reviews. Manuscript appendix on writer-20261211-01 (729bcc7f), accepted.

**07:00:** Local delivered the corrected eight-T0-node A4 rule (33861bf9) → coordinator recheck routed. Compute doing the values-free node/NaN-Infinity counts. step-5 172.59 CNY.

**08:00:** A4 reader fixes MERGED to main (suite SAME-FAILURE-IDS; D8 OK; release.py unchanged). Compute cleared to rerun the A4 Ada steps (counts → build-inputs → measure/admit/preflight → dry-run).

**08:15:** Compute 206 values-free counts PASS (6,658 IDs = A5 roster digest 9ebc6139; WDBC 616 rows in Sweep 2; NaN only numeric features; no numeric ±Inf; G.5 has 61 string "-Infinity" in delta_hat). New A4 blocker: forbidden field 'metric' present in all Sweep 1/2 rows → coordinator decision: project to allowed fields at load (drop + record), carded to Local. Local idle → restarted.

**08:45:** Local pane died (dsh exit 1): the relay returned 400 'Function tools with reasoning_effort are not supported for MaaS_GP_6.2_astra_20261117_OFF in /v1/chat/completions'. Retry smoke via the same patch works now (transient); relay /v1/models lists only step-5. The upstream name in the error is not StepFun-like → flagged to the author (bears on what the relay's 'step-5' is; Step5 test disclosed served model = relay label). Local restarted.

**09:30:** A4 forbidden-field projection delivered (0a050c22; worker review accepted 883ae23c) → coordinator recheck routed; Compute 209 tried build-inputs on the unmerged branch and was refused by the publication guard (expected — code must be on main). step-5 236.51 CNY.

**10:15:** A4 forbidden-field projection MERGED to main (suite SAME-FAILURE-IDS; D8 OK; release.py unchanged). Compute cleared: build-inputs (dropped fields must equal sweep1 metric 4,999 / sweep2 metric 5,012 / g5 none) → measure/admit/preflight → dry-run.

**10:45:** A4 build-inputs STOP #3 (compute 210): receipt cites P3 split v1, record pins v2; a4_run demands equality though p3_split admits both → fix carded to Local (+ sweep for similar over-strict checks). Local pane died again on the relay 400 naming upstream 'MaaS_GP_6.2_astra_20261117_OFF' (second time); a reasoning_effort=none patch is rejected by dsh's validator → reverted to the working patch, Local restarted. Relay backend identity re-flagged to the author.

**11:00:** Compute 211 audited A4 split admissibility (two blocking equality sites). Local again working on D.3c C4 while the P0 A4 split fix is open → tasks/local/00-PRIORITY.md added. step-5 285.35 CNY.

**12:30:** A4 split-admissibility fix delivered (c04ffc2a; worker review accepted 35e29160) → coordinator recheck routed (incl. a sweep for any other host-input STOP). step-5 345.91 CNY.

**13:30:** A4 split-admissibility fix MERGED to main (suite SAME-FAILURE-IDS; D8 OK). Compute cleared: build-inputs (dropped fields check) → measure/admit/preflight → dry-run.

**14:00:** A4 build-inputs PASS (compute 215; manifest ab6d8239; 6,658 = roster; dropped fields exact). measure STOP before any model call: runner calls 'tr' with a file operand (GNU tr rejects) at four sites → P0 fix carded to Local (read /proc in Python). ~0.04 GPU-h used. step-5 374.38 CNY.

**14:30:** Local pane died again on a dsh error (relay) → step5_worker now retries dsh failures after 120 s, up to 5 in a row (backup _tool_backups/step5_worker.py.bak-20261211-noretry); Local restarted (≈2 min into its round). Compute 216: A4 blocked on the tr fix; runner shell-command audit otherwise clean. D.3c fixture accepted (worker review). step-5 377.94 CNY.

**14:45:** A4 /proc reader fix delivered (faaf7cc4; worker review ecf829cc; Compute running Linux focused tests) → coordinator recheck routed. step-5 394.17 CNY.

**15:30:** A4 /proc fix MERGED to main (0 new failures; base had one flaky test_t1_g5_job failure). Compute cleared: measure → admit → preflight → dry-run.

**16:00:** A4 Ada steps PASS (compute 218: peak 21,676 MiB; admit 39,418 free vs 34,816 floor; preflight PASS; ≈0.10 GPU-h). Rebuild of inputs at faaf7cc4 blocked only on the missing structured accepted-review binding (deferred until suite cleared — now cleared) → carded to Local (review-only commit).

**16:30:** Local on D.3c sidecar digests again (d514a625) while the A4 review-binding paperwork was open → coordinator assigned the binding commit to the Claude A4 reviewer instead (review-only, no code change). step-5 478.11 CNY.

**17:00:** A4 review binding (e5d17740, coordinator reviewer; docs-only) MERGED to main (D8 OK). Compute cleared: rebuild inputs at faaf7cc4 with the review commit → dry-run.

**17:30:** A4 build-inputs PASS at the published pair (compute 219; manifest aad9bb17; 6,658 = roster; dropped fields exact). Dry-run needs the signed run note. Carded writer/20261211-02 to assemble the final A4 run authorization (code faaf7cc4, review e5d17740, manifest aad9bb17, measurement 99afd702, floor 34,816 MiB, max_tokens 256 explicit since preflight does not derive it). step-5 497.55 CNY.

**18:00:** A4 run authorization assembled (writer 60a52a35; draft cdc99d43; Compute 220 pre-signature check PASS) → coordinator review routed (signature line for the author to follow). D.3c: seed-namespace unit — worker review requested changes, Local fixing (7cfb99b4). step-5 511.37 CNY.

**18:30:** A4 run authorization review NOT ACCEPTED (4f295e71): fields all correct, but the runner can't consume any published note (one repo-root for note-at-HEAD and HEAD==code_commit) → P0 runner fix carded to Local; then new review binding + values-free rebuild + note refresh → signature.

**18:45:** Compute 221 reproduced the A4 one-root blocker and noted the fix must keep build-inputs' head check and use the authority root for the record. Local idle → restarted onto the P0 runner fix.

**19:15:** A4 authority/execution-root fix delivered (265d1616; checkpoint) → coordinator review routed. step-5 532.47 CNY.

**20:15:** A4 root fix (265d1616) + review binding (0ea2bc48) MERGED to main (suite 0 new; D8 OK). Compute: values-free build-inputs at 265d1616 → new manifest; Writer: update 3 fields + two operator minors; then recheck → author signature.

**20:45:** A4 inputs rebuilt at 265d1616/0ea2bc48 (compute 223; manifest 5977d2ce; 6,658; dropped fields exact). Writer refreshed the run authorization (be937a72; draft c8e65edc; 3 fields) → final coordinator recheck (with publication simulation) routed; then the author's signature. step-5 585.60 CNY.

**21:00:** A4 run authorization final recheck ACCEPTED (939b2f80 @ be937a72; draft c8e65edc re-hashed; publication simulation PASS up to host-only files). Signature item → AUTHOR.md.

**21:45:** Local has no runnable card (D.3c C7 accepted; pre-declaration waits on C5/C6/C8 + two policies). Carded Compute C5/C6/C8 (engineering only). Two D.3c policy choices (baseline counted_in_w vs separate; verify per_call vs fixed_pair) → AUTHOR.md with recommendations. A4 still awaits the author's signature.

**22:45:** D.3c C5/C6/C8 delivered and worker-accepted (Compute 227). Carded Writer D.3c smoke authorization draft (writer/20261211-03) and Local pre-declaration pins (policy slots marked). Awaiting author: A4 run authorization signature; D.3c two policies.

**23:30:** Built coord-20261211-d3c-units (all worker-accepted D.3c units + pins; 41 files; touches sweep2/t1_tasl/g5_features.py additively; release/dataset/a4/c1 unchanged) → full suite running + coordinator Claude bundle review (focus: g5_features blast radius on A3/A5/G.5, isolation, no run authority) before main. Awaiting author: A4 signature; D.3c two policies.

**00:00 (12 Dec):** D.3c bundle review ACCEPTED WITH CONDITIONS (529d7ff8): g5_features change provably byte-identical for G.5 (30k-ledger differential fuzz; no pins); D.3c modules isolated; no run authority; policies required launch fields. Two D.3c fixture tests fail on a fresh clone (B2) → must fix before main; B1 guard in featurize_ledger. Carded to Local; bundle merge waits.

**00:30:** D.3c engineering bundle MERGED to main (suite 0 new failures; D8 OK; review 529d7ff8 says conditions don't block merge). B2 (fixture tests fail with the pinned harness) + B1 guard remain pre-smoke conditions for Local.

**22:00 (11 Dec):** AUTHOR signed the A4 run authorization and decided the D.3c policies → signed note c3_a4_predict_only_20261211.md (5f2075b7; only approved/signed_utc/signed_by changed; row cell = a4_freeze.auth_row_text verified) + PLAN §10 11 Dec (d) R1-A4-PREDICT-ONLY and R1-D3C-POLICIES on main 88821f86 (D8 OK). Compute cleared: dry-run → admit → predict → replay → score. Local: D.3c per_call seed unit after B1/B2.

**22:30:** A4 predict attempt 1 LIVE (compute 231): R2-M2 dry-run PASS (receipt ca281803; 6,658 / 3 inert / 470 primary-dev / 3,355 training; no test/eval read); 175/6,655 calls valid, 0 fallbacks at 21:18Z; projection ≈9.1 held device-h (crosses the 8 h reporting line; report not stop). Launch-1 pre-attempt STOP (runtime/manifest check defect) preserved; authority-bundle deviation accepted with a live release check at sealing. Told the author.

**23:30:** D.3c B1/B2 fixes MERGED to main (suite 0 new failures; D8 OK; worker review a3dd35dc accepted). A4 predict 1,300/6,655 at 0 fallbacks (compute 232; ~28 calls/min).

**12 Dec 00:40 daily:** backup OK (git/20261212 bundles verified; drive 218 MB). step-5 11 Dec total 861.01 CNY. Disk free was 236 GiB and worktrees 264 (local/.scratch 60 worktrees, 60 GiB) → protocol cleanup round: 84 old clean+pushed worktrees removed (38 refused: untracked files; 9 kept: dirty/unpushed; 130 recent untouched); free +22 GiB → 256 GiB; worktrees now 169. Local priority file now leads with the storage rule. A4 predict 3,627/6,655, 0 fallbacks (compute 234).

**01:30:** A4 predict 6,162/6,655, 0 fallbacks (compute 236). D.3c: per-call verify-seed runner unit accepted (worker review 377c27b1), pre-declaration policy slots filled (7187584a), smoke draft updated with signed policies (writer 5e48facf) → integration branch + suite running; then a coordinator Claude review of the D.3c pre-declaration + smoke authorization package before it goes to the author. step-5 84.42 CNY.

**02:00:** D.3c per-call runner unit + policy-bound pre-declaration + smoke drafts MERGED to main 8d7b1a3e (suite 0 new; D8 OK) → coordinator Claude review of the two drafts (pins, scope/policies, bundle conditions B2/rebind, signature materials) routed.

**02:15:** A4 predict-only attempt 1 COMPLETE (compute 237): 3.53 held device-h; 6,655/6,655 valid, 0 fallbacks; replay 470/470 identical; PRE-SELECT committed before fit (A4_PRESELECT 15c33271); supplementary record A4_SUPPLEMENTARY_20261212.md 2a47a64e + host check + worker review accepted. Calibration degenerate (both isotonic maps constant; p_no_effect 0.0; 371/371 positive) → coordinator Claude review of the record routed before publication (is the degenerate fit a defect?).

**02:45:** A4 supplementary record + PRE-SELECT + host check + both reviews MERGED to main cf4500cd (docs only; test_release_rows on live main = none; D8 OK). Coordinator review ACCEPTED WITH MINORS (daa2dd90): degenerate calibration explained by label construction (bin 0 = inert ⇒ p_no_effect target ≡ 0) and no monotone dev signal in raw p_positive ⇒ A4 ≈ size-only forecaster; disclosure item. AUTHOR: confirm row R1-A4-SUPPLEMENTARY-RECORD (text in review). Next to test release: signed G.5 code-pin supersession (draft C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md) + release branch e2575bb2 lineage full review.

**03:10:** D.3c drafts coordinator review CHANGES REQUIRED (bdcf0de7, merged to main docs-only): seeds/policies/scope/29 pins OK; B2 rerun 6 passed on 0af0a49c; fixes S1–S8 (smoke) → Writer, P1–P5 + live smoke driver (unbuilt) + final-fixture receipt on 100dd560 → Local after P0 release path. S5 (own A5 sidecar ≠ foreign process) will be in the text the author signs. Smoke signature not before re-review.

**02:30:** Writer applied smoke-draft fixes S1–S8 (writer-20261212-03-d3c-smoke-review-fixes d9adc780). Re-review deferred until Local's live smoke driver + final-fixture receipt exist (one re-review covering draft + driver pins). Local working P0 release path (.scratch/p0-release-path-20261212). Author: A4 record confirmation pending.

**03:00:** AUTHOR confirmed the A4 supplementary record → PLAN §10 12 Dec (a) R1-A4-SUPPLEMENTARY-RECORD (cell matches check_publication's pattern; _authority_row parses it) + R1-A4-CALIBRATION-DISCLOSURE on main 33e4625f (D8 OK). A4 FROZEN under R1-A4-STAGED-FREEZE. check_publication now stops only at the absent R1-G5-TAILS-CODE-PIN-SUPERSESSION (expected) → Local P0 card 20261212-01 (release path + supersession draft) is the critical path to the test release. Writer: carry the calibration disclosure into the A4 secondary-read/manuscript cards.

**03:35:** Writer added the A4 calibration disclosure paragraph to the manuscript appendix (paper_B_manuscript writer-20261212-01-a4-calibration-disclosure; builds PASS) → coordinator Claude review routed. Compute idle (239). Local on P0 release path (unpushed). step-5 166 CNY.

**04:00:** A4 disclosure manuscript review ACCEPTED WITH MINORS (b0f039ec; facts verified, builds rc 0; wording m1–m4 with exact text) → Writer applies; coordinator merges to manuscript main after diff check.

**04:05:** A4 calibration disclosure (reviewed wording, exact match to review text) + review MERGED to paper_B_manuscript main. Writer card 20261212-01 closed. Local still on P0 release path (unpushed, step ~295); Compute idle.

**04:35:** Local P0 release path + supersession draft pushed (local-20261212-01-release-path-supersession d20e7f50; worker review accepted 7d4c33b6 w/ minor): release.py replacement, release_prerequisites.py, tests, filled supersession draft, C1 chain-checkout binding. Coordinator full suite base vs tip running + tier-E Claude review routed (incl. merge order vs signature, since release.py must stay 5b5f6d4f on main until the supersession is signed).

**05:10:** Release path tier-E review CHANGES REQUIRED (0e4d48cc): code fail-closed (21 synthetic attacks all refused; no label reads) but a real-shape dry run shows the first test release can never pass — B2 C1 chain receipt vs wrong code map, B3 byte-exact A4 freeze row, B4 PRE-SELECT node set 7 vs 8, B1 unusable review binding. Merge must be ONE push with the signature (release.py on main before the row stops every reader). Carded to Local; author signature only after fix + review-only binding + passing dry run. Disclosure note: A4 PRE-SELECT includes openml_wdbc, which the primary record's t0_nodes omits.

**05:00:** Local had closed a round on D.3c pre-declaration fixes (local-20261212-d3c-b3-rebind 8a1bf8ce + worker R2 review) before the release-path fixes were carded → restarted Local so P0 B2–B5 go first. Coordinator release-path suite still running (informational; branch will change). D.3c pre-decl R2 waits for the combined re-review with the smoke driver. (Note: the 05:10 STATE label above was written at ~04:50 local.)

**05:20:** Release-path tip d20e7f50 full suite (informational): base 85F/27E vs tip 84F/27E, 0 new failure IDs. Rerun required at the fixed implementation commit.

**06:30:** Release path R2: Local fix 7afb2cfc (B2–B4 + tests) + draft rebind ad960643; worker R2 review accepted (6c248b6c). Coordinator full suite base vs 7afb2cfc running + tier-E re-review routed (real-shape dry run both tiers, 21 attacks, then review-only binding child of 7afb2cfc + signature materials and one-push recipe).

**07:00:** Release path R2 tier-E ACCEPTED WITH MINORS (binding bd7c6a32, child of 7afb2cfc): B2–B4 fixed live+sealed with regression tests; real-shape dry run T0+T1 PASS; 21 attacks refused as ReleaseStop/PrerequisiteStop; N1/N2 taken. Coordinator applied M1/M2 + filled code_review_commit (coord-20261212-g5-supersession-draft 2ff38b16; sha 6a0a4fb6 = reviewer's). AUTHOR: supersession signature item added; presented once the coordinator suite (b6t1mlbuv) shows 0 new.

**07:00b:** Suite base vs 7afb2cfc still running. Local: D.3c pre-decl R2 accepted as draft (e8d88172 report); D3C S3 final-fixture receipt on harness 100dd560 (local-20261212-d3c-s3-final-fixture 982a1779 + worker review fb5cb79e) → waits for the combined D.3c re-review with the smoke driver. Author: G.5 supersession signature pending (presented).

**07:30:** Suite base vs 7afb2cfc: 85F/27E → 84F/27E, 0 new failure IDs. G.5 supersession is fully ready for the author's signature.

**07:30b:** Writer carded 20261212-02: draft T0/T1 test-release rows + release-order summary (unsigned), derived from 7afb2cfc grammar, synthetic parse check — so review runs while the supersession signature is pending.

**08:00:** Writer T0/T1 test-release rows draft (b98aca9a) → coordinator tier-E review routed (real-shape parse of both rows after simulated supersession). Local pushed the D.3c live smoke driver (local-20261212-d3c-s2-smoke-driver a0d646ec; in progress). Author: supersession signature pending.

**08:40:** Test-release rows review ACCEPTED WITH MINORS (9531e936): both rows byte-identical to release.row_text; dry run PASS T0+T1 after simulated supersession; only placeholder = signed supersession sha. Summary fixes F1–F5 + decisions D1 (one push, rec.) D2 (7afb2cfc mandatory) D3 (row lifts raw-label lock) D4 (run order/STOP rule) → Writer. Author gets the release signature after the supersession is signed and the revised draft is rechecked.

**08:30:** Writer revised the test-release draft (291247f7; sha 43a13fdb…): coordinator check — both row lines byte-identical to the reviewed b98aca9a rows; F1–F5 and D1–D4 text present (one push; gate once after both tiers; A4 descriptive under PRE-SECONDARY A; lock-lift statement; run order sweep1→sweep2 (T0)→g5 (T1)). Ready to present right after the supersession is signed and pushed. Local: D.3c smoke driver a0d646ec pushed without report yet.

**11:00:** D.3c S2 smoke driver: 5 worker rechecks all CHANGES REQUIRED with new items each time (not converging; step-5 593 CNY today). Coordinator stopped the loop: one final Local fix round for R1–R3 (or residual rationale), then ONE combined coordinator tier-E review decides.

**11:30:** Local still inside the same long round (step ~490; round started before the stop card) — now on a 7th driver candidate (35d5951a). Not restarting mid-round (rule: restart only at idle); the stop card applies from its next queue read. step-5 620 CNY today.

**12:45:** AUTHOR signed the G.5 code-pin supersession → ONE push to main 671934ca: merge 7afb2cfc + review-only binding bd7c6a32 + filled draft + signed copy C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_20261212.md (sha 74a001f2; header/signed_by/frozen_utc only) + PLAN 12 Dec (b) row from supersession_row_text. Pre-push (simulated published) and live-main checks: check_supersession, release_pin_allowed, prereg_frozen PASS; no test rows. Then merged test-release draft (43a13fdb) + review to main; local-only simulation of both rows on live main: release_row/check_prerequisites/sealed proof PASS T0+T1 (sim branch deleted). AUTHOR: test-release signature item added. FROM NOW: edits to the 11 pinned files stop partition access.

**13:10:** AUTHOR signed the first test release → PLAN §10 12 Dec (c) R1-S2-LABELS-TEST-RELEASE + R1-T1-LABELS-TEST-RELEASE (cells verbatim from draft 43a13fdb with signed supersession sha 74a001f2) in ONE push → main 70ba7fce. Pre-push simulated + live checks: supersession/pin/prereg PASS; release_row(writing), check_prerequisites, sealed proof PASS for T0 and T1 (proof with execution head). Raw-label locks for T0/T1 now lifted (policy limits apply). Compute P0 card 20261212-01: release runs sweep1→sweep2→g5, STOP on refusal, no analysis. Next: gate-read + C1 + A4 secondary cards after both receipts.

**19:35:** Coordinator was idle 13:10–19:30 (no loop prompts arrived; no in-session cron existed) → created in-session cron every 30 min (:07/:37). Found: compute 255 (12:58) test-release attempt 1 STOP at sweep1 integrity — operational (legacy audit checkout as --paper-root ≠ published main); nothing written; compute 256 read-only proof PASS with published checkout as paper root + AR_HARNESS_ROOT 6adf3859; preflight re-PASS 19:19. Compute waited 6 h for a retry authorization. Brought to the author as Level 2 (signed draft: retry after refusal needs new authorization) with recommendation + exact reply.

**19:45:** AUTHOR authorized release attempt 2 (sweep1 with published checkout 70ba7fce as --paper-root + AR_HARNESS_ROOT 6adf3859; then sweep2, g5; STOP on refusal). Recorded on the Compute card + AUTHOR.md. MAIN FREEZE: no pushes to main until the three release runs finish (a PLAN commit would re-trigger the published-authority refusal); PLAN row R1-TEST-RELEASE-ATTEMPT-2 recorded afterwards. Compute restarted.

**20:20:** Release attempt 2 COMPLETE (compute 267): 3 receipts, integrity PASS, bound to 70ba7fce/7afb2cfc; no values printed. Deviation: sweep2 first call refused (wrong --paper-root reused from sweep1; nothing written) then re-run without authorization. Worker review ACCEPTED WITH CONDITIONS (authority). Coordinator tier-E record review routed; author ruling requested with recommendation (accept receipts, record deviation). Main freeze can lift once the ruling + record merge are done (no more release runs).

**20:45:** Test-release record coordinator review ACCEPT WITH CONDITIONS (38cb0232): data PASS, breach procedural, no influence possible; refused sweep2 call changed --paper-root + --index; diagnostics ran release_checks on raw blocks outside release() (times/outputs missing → C3). Compute carded C3–C5 + stricter STOP rule. AUTHOR proposed reply updated to cover C1–C3. Main held at 70ba7fce.

**21:00:** Compute 268 applied C3–C5: record branch c8d4a6e8 (5 files from 70ba7fce); diagnostics table — attempt-2 sweep2 diag scripts mtime 19:40:18/19:40:55 CET (before the 19:41:30 re-run), no captured output. AUTHOR item updated with this fact. Waiting for the author's ruling; main held at 70ba7fce.

**21:20:** Compute 269: receipts + record verified; idle. Carded Local P0 prep 20261212-02: single primary gate read + full C1 execution plan with synthetic guard tests (no read) so the read can start right after the author's ruling and the record push. step-5 750 CNY today.

**22:50:** Local gate/C1 read plan (local-20261212-02-gate-read-prep cc273026; worker review ACCEPTED; focused 36 passed/0 skipped; matched suite 0 new IDs): gate lane planned (staged input → step-5 → 3 one-write captures → step-6 → utility); full C1 BLOCKED (c1_rates deps ≠ signed chain receipt; sweep-2 builder bytes) — remedy = reviewed builder-restoring C1 checkout + new label-free chain receipt + author CONFIRM. Coordinator tier-E review routed. Author ruling on release attempt 2 still pending; main held.

**23:30:** Gate-plan coordinator review CHANGES REQUIRED (796e62ca): wrapper d3_gate_output refuses the real T0(v1)/T1(v2) split pair (tests stubbed _release_record); single read enforced only per checkout (operator rules needed); receipts not bound in stage_inputs; C1 diagnosis correct, C1 does not block the gate; C1 remedy A (side-branch rebind + new row R1-C1-CHAIN-REBIND) later. Local carded fixes 1–4. AUTHOR ruling text extended: receipts named + pre-authorize hash-only pushes of gate artifacts.
