# A4 freeze blocker: analysis and options (8 Dec 2026)

AI-assisted (Claude, independent analyst subagent). Committed bytes only: `origin/main` @ `6c11a03a`, the
pre-assembly branch `local-20261208-03-arms-frozen-assembly` @ `4a4f7159`, and `coord/coordinator` @ `b778940b`.
No sealed payload, label, evaluation value or credential was opened. This is analysis for an author decision; it
changes no rule, record or code.

## 0. Summary

- The strict draft check refuses because the draft declares `A4` in `secondary_arms` and has no `arms.A4` entry
  (`record-draft.json` `secondary_arms` = `A4`, three A5 controls; README L30–36). The checker requires an entry for
  every declared secondary arm (`r1/c3/arms_freeze.py:686–696`, `:1131–1137`). The test fixture includes this exact
  refusal (`r1/tests/test_c3_arms_freeze.py:496`, `:516`, `:576`).
- **A4 was never produced.** No pipeline, prediction file, calibration, protocol, authorization note, run record or
  partial run exists on `main` or on any of the 1,252 remote branches. The only A4 code is the H.1 online prior class
  from 25 Oct (`r1/c3/prior_model.py:175–307`, commit `211552a6`). The coordinator log records the same finding
  (`STATE.md` @ `b778940b`: "never produced").
- **The Track X pick is `gemma4_31b`, thinking off** (PLAN L1211 R1-EXAM-X7; L1495 R1-D3-MIN), using
  `google_gemma-4-31B-it-Q4_K_M.gguf` (`r1/exam/registry.yaml:133–188`).
- **D.3b does not run the freeze checker.** It reads only the `A3` and `A5` entries of a published record whose
  SHA-256 matches. Under the signed rules, however, D.3b runs "exactly as frozen in **the** arms-frozen record
  (preregistration §4 step 4)", and that single record is what the test release row cites. A record that leaves A4
  out under a signed scope decision is a valid §4 step 4 record. A record that is only a provisional "D.3b record"
  is not one.
- **Recommendation: option B (defer A4 to a supplementary freeze before any test release), with option C as the
  fallback.** Option B unblocks D.3b on the A5 predict-only path alone and keeps A4 preregistered. It costs one
  tier-E preregistration amendment and its review. Option A (produce A4 first) is cheap in GPU time but needs new
  tier-E code, a new note and a signature, so it probably adds about 2–4 days before D.3b.

## 1. What an A4 entry must contain, and what exists

### 1.1 Checker requirements (`r1/c3/arms_freeze.py` on main)

| Requirement | Source |
|---|---|
| An `arms.A4` entry must exist whenever `"A4"` is in `secondary_arms`. Equally, an undeclared extra arm is refused | `:686–696` `required_arms`, `:1131–1137` |
| The fields `role`, `code_commit`, `checkpoint`, `calibration`, `predictions` and `preselect` | `:606` `ARM_FIELDS`, `:1139–1141` |
| `role == "secondary"` (any name without `@` other than A3/A5) | `:1142–1144` |
| `code_commit` is a 40-hex commit, and with `--verify-git` an ancestor of `origin/main` | `:1145–1147`, `:1195–1199` |
| `checkpoint`, `calibration` and `predictions` are each a `{path, sha256}` pin. Under `--artefact-root` each is re-hashed as a file or as a directory tree (`tree_sha256`) | `:1148–1149`, `:1182–1192` |
| `preselect.choice` is in `preselect.dev_values` and every value is finite | `:1150–1154` |
| No `p4_arm_pin` requirement (that check applies to A5 names only) and no A3-style `inputs`/toolchain requirement | `:1155–1171` |

The checker sets no A4-specific semantics. Those come from the documents:

- **Predictions over every gate-source proposal, test included (features only).** Runbook II.2 Step 4 checks
  `set(P) == ids(table)` and `B._rule_layer` validity "for the main and secondary arms"
  (`docs/r1/runbooks/DEEPTHOUGHT_T0_ARMS_RUNBOOK_20261123.md:186–193`). The A4 row of the readiness report says:
  "one LLM call per gate-source proposal (test included: features only); isotonic maps fitted on dev"
  (`reports/arms_readiness_20261123/T0_ARMS_READINESS_20261123.md:34`). With T1 in the freeze, the full-arm
  population is the union of Sweep 2 and the admitted G.5 IDs: **6,658 proposals**
  (`proposals/trackp_p4_predict_only_20261208/PROTOCOL.md:66–73`; INPUTS.json `n_predictions` 6658). A4 is not a
  fold arm (`fold_arms` is exactly `{A3, A5}`, `arms_freeze.py:1122–1125`), so no fold predictions are needed.
  Sweep 1 is outside the prediction roster (PROTOCOL.md:11).
- **Calibration.** Isotonic (R1-BX-D9, PLAN L753; RUNBOOK B.4 L145 "isotonic calibration on dev"). ARMS-CAL A
  fixes the population and order for every arm: fit on the PRE-DUP primary dev population, after PRE-SELECT has
  scored the uncalibrated predictions (PLAN L1477). The readiness report fixes the isotonic targets as soft[0] and
  P(Δ>0) of the soft label (L34). `IsotonicMap` maps `p_no_effect` and `p_positive`
  (`prior_model.py:229–253`).
- **PRE-SELECT.** A4 has no candidates. The entry must still carry `{choice, dev_values}`, so the natural form is a
  one-candidate block (choice `A4`, its uncalibrated dev RPS skill under PRE-SELECT A). No document fixes this, so
  the A4 note must state it.
- **`checkpoint`.** A4 has no trained weights. The natural pin is the GGUF file (sha256 already in the registry),
  or a small manifest that binds GGUF, prompt, server build and flags. No document fixes this either.
- **Prompt and features.** FEAT-ONE applies: the prompt carries the v3 featurizer features
  (`T0_ARMS_READINESS…:34`; `A4_QUESTION`, `prior_model.py:185–195`). The features include search-seed history
  (`recorded_gain_z`, `last_key_delta_z`, `r1/c3/features.py:93–100`), as A3 and A5 also see.

### 1.2 What exists

| Item | Status |
|---|---|
| Online A4 prior: `A4_QUESTION`, `parse_typed_answer`, `typed_to_bins`, `IsotonicMap`, `chat_client`, `ManagerQuestionPrior` | **On main** (`prior_model.py:175–307`). Built for online use; a failed answer falls back to A1 |
| Batch runner over the gate-source tables (6,658 calls), prediction-file writer, dev isotonic-fit pipeline, record-entry writer | **None** (readiness report L34 lists all four as missing; no later commit adds them) |
| A4 authorization note, protocol, pre-registration of prompt/targets/fallback/server flags | **None** (`git grep` over `docs/r1/authorizations` and `proposals`; no A4 file on any branch) |
| A4 run records, predictions or calibration | **None** on main or any branch |
| Exam-observer A4 answers (B1/B2, `r1/exam/observer.py`) | Exam instances (seeds 9001+), not gate sources. They are not a substitute |
| Sweep-2 in-campaign self-forecasts | None. Sweep 2 has no `self_forecast` or observer calls; those exist only in exam manifests |

Two gaps in the existing code: `chat_client` sends neither `cache_prompt: false` (R1-CACHEPROMPT-FALSE requires it on
every call; the Track S fix `d10b05b7` is not on this path) nor an explicit thinking switch (server-side flag only)
(`prior_model.py:256–270`).

**Name collisions to avoid.** The "A4 criterion" of R1-E0-THRESHOLDS (PLAN L574) and of R1-E0-PROTOCOL (L554) is the
**E6 probe A4** (width monotonicity in s, RUNBOOK P.3a L347; `r1/c3/train/exam_run.py:282–287`), not the
self-control arm. "A4" in R1-1GC-FALLBACK (L783/L804) is recommendation no. 4 of a Nov 4 list. Neither bears on
the freeze.

## 2. What producing A4 would take

**Code to write (tier E: "arm training, selection and calibration code", PLAN L1497).**
1. A batch runner. It reads the released Sweep 2 table and the admitted G.5 feature rows (features only, through
   `refuse_input_path`/`refuse_sealed`) and calls the `gemma4_31b` llama-server once per non-no-op proposal with
   temperature 0, a fixed seed, `cache_prompt: false` and thinking off. It writes raw typed answers and receipts.
2. A dev isotonic fit on the PRE-DUP primary dev label block (targets as in §1.1), then a one-candidate PRE-SELECT
   score on the uncalibrated predictions.
3. A prediction-file writer with 12-bin vectors through `typed_to_bins`, the inert belief for no-ops, a declared
   fallback for unparseable answers (A1 from the record's constants is the online default), and coverage checks.
   Also a record-entry writer and fixture tests.

Roughly 300–500 lines plus tests, with one independent review.

**Compute.** The D.3a Ada server logs show about 1,230–1,280 prompt tokens/s and about 39.6 decode tokens/s for
the pick (`reports/d3a_p7_20261128/captures/server/server.log:18–54`). An A4 call has a prompt of about 400–800
tokens and a JSON reply of about 30–60 tokens, so it takes about 1.2–2.2 s. At ≤ 6,658 calls (no-ops need no
call) that is about **2.2–4.1 GPU-h serial**. With server load, a determinism spot check and retries, plan for
**about 3–6 GPU-h on one RTX 6000 Ada lease**. The rev 7 Ada llama-server build and the pinned GGUF can be reused
(R1-HOST-FREE, PLAN L1624, allows any fitting card). A4 must not share a lease with the D.3a/D.3b proposer while
those run.

**Authorization.** No signed note covers A4. A5 needed its own signed predict-only note before it could read
gate-source test-proposal features on Ada (`authorizations/TRACKP_P4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261208.md`:
"Run `authorize` … before any proposal feature read"; still `approved: false`). A4 is an evidence run that reads
test-proposal features and test-campaign history, which is tier E (PLAN L1497). It therefore needs its own note, an
accepted independent review and an author signature. The note fixes the prompt, server flags, the isotonic targets
and population, the PRE-SELECT form, the checkpoint pin, the fallback, coverage and STOPs. A5's note does not
extend to A4: its scope is "the 13 frozen A5-family arms".

**Elapsed time.** About 0.5–1 day of code, about 0.5–1 day of note and review rounds, then the signature, a few hours
of GPU time and an output review. That is about **2–4 days**, against an A5 predict-only path that is already
reviewed and awaits only the signature and a 4–10 device-h run.

## 3. Does D.3b strictly need the full record including A4?

**Code: no.**
- `r1/c3/d3/learned.py:42–50` `_record` checks only the record SHA-256 and the schema, then returns `record["arms"]`.
  `load_a3` reads `["A3"]` (`:75–76`). `bind_a5` reads `["A5"]` (`:111–115`) and pins the record path and hash
  (`:165`). Neither calls `check_record`.
- `r1/c3/d3/d3b_launch.py:190–192` requires that the record bytes are published on `origin/main` with the SHA-256
  of the signed launch note, and that the staged copy matches. `:129` and `:169` require that the same-job smoke
  receipt and the deployment carry that SHA-256. `:336` passes it to the learned loaders. The preflight requires
  the two-arm manifest and `a6_entered == false` (`learned.py:254`). Nothing reads `secondary_arms`.
- `campaign_chunk.py` and `assemble.py` never read the record.

**Rules: D.3b needs *the* §4 step 4 record, committed.**
- R1-D3B-UNCONDITIONAL (PLAN L1605): "A3 and A5, exactly as frozen in the arms-frozen record, … after that record is
  committed". Rev 7 §6 (`D3_PREDECLARATION_DRAFT_20261129_R7.md:448–452`, signed): "exactly as frozen in the
  arms-frozen record (preregistration §4 step 4)". Rev 7 §10 (L686) checks the record's A1/A2 constants "when the
  record is committed, and before D.3b".
- Preregistration §4 step 4 (`C3_SWEEP2_ANALYSIS_PREREG_20261121.md:231–235`): "Commit **the** arms-frozen record:
  per arm … Nothing in it changes after it is committed; the test release row cites its sha256." §6 (L266) makes "the
  arms-frozen record missing or changed after it is committed" a STOP. §8 (L283–284): the test row cites "the
  arms-frozen record's" sha256.
- `release.py:136` and `:165`: the test-release row grammar cites **exactly one** record path and SHA-256, and
  `:508–511` re-hashes only that one. The supplementary path in option B is therefore bound procedurally, not by
  code. `release.py` and `arms_freeze.py` are pinned by the G.5 tails amendment (`release.py:86–96`), and
  `arms_freeze.py` also by the post-freeze A§13. Changing either needs another amendment.
- Singularity and completeness:
  - PRE-SECONDARY A (prereg L176, L186): each secondary analysis has "each arm frozen in the arms-frozen record",
    and A4 is listed.
  - R1-SUBMISSION-CUTS (L1496): "A hybrid arm is reported only if it is frozen with the other arms". It also says
    that a fold analysis whose arms are not all in that record "is not run, then or later".
  - Post-freeze A§12 item 23 (`C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md:776–780`, quote at L779–780): "an arm reads test only if
    it is in the arms-frozen record (R1-D3-MIN), and a signature after the record cannot put A0 or A1 into it".
  - **No row allows a staged or supplementary arms freeze.** The nearest precedent is for code, not arms: A§12 item 22
    (L770–775) lets units 3–5 be bound "by a CONFIRM-type author row … before the test release row". The assembly
    README (L22–28) uses the same route.
- Omission is foreseen. Readiness ARMS-SECONDARY (L212–220) states that dropping A4 is an amendment of PRE-SECONDARY
  A and "needs an author row that says so and is disclosed in the paper". Runbook II-P4(b) (L170) makes the absence
  of that statement a STOP. TabPFN in-context is different: ARMS-SECONDARY A made it conditional, so it drops
  without a new row.

**Conclusion.** D.3b can launch on a record that omits A4 only if an author row disposes of A4 before that record is
committed: either it defers A4 to a supplementary freeze (option B, which also needs a preregistration amendment
because the preregistration knows only one record) or it cuts A4 (option C). Committing an A3/A5-only record now
and then "adding A4 to it" later is not allowed: that would change a committed record (§6 STOP). Freezing A4 after
the record without an amendment would leave A4 unable to read test (A§12 item 23).

**Does option B preserve freeze-before-test-release?** Yes, provided that:
- A4 is frozen and committed before any test label or evaluation release;
- the test release row, or a CONFIRM row it cites, binds the A4 record's SHA-256;
- A4 never reads anything A3/A5 could not read before the freeze.

A4 is zero-shot, and its only fitted parts are dev isotonic maps on the already released train/dev partition.
Freezing it later leaks no test information. The cost is procedural: the binding is not code-enforced, and the
paper must disclose that A4 was frozen after A3/A5.

## 4. Options

### A. Produce A4 now, before the single record

- **For:** no amendment; the preregistration and R1-SUBMISSION-CUTS stay exactly as signed. One complete record. GPU
  cost is small (about 3–6 Ada GPU-h).
- **Against:** new tier-E code, a new note, a review and a signature put about 2–4 days on D.3b's critical path. The
  A5 predict-only path alone is shorter. A4 design choices (PRE-SELECT form, checkpoint pin, fallback, cache/thinking
  flags) would be settled under time pressure.

> **Proposed reply (NOT yet given by the author):** A4 按原预注册在本次冻结前产出：Local 写 A4 批量推理与 dev isotonic 校准代码及 tier-E 授权草案（gemma4_31b thinking off，Ada，全部 6,658 个 gate-source 提议，仅特征），评审通过后我签字；arms-frozen 记录等 A4 一并冻结后再提交，D.3b 相应顺延。

### B. Staged: A3 + A5 family frozen now; A4 in a supplementary record before any test release (recommended)

- **Mechanics:**
  1. A tier-E amendment to the preregistration (or an extension of the post-freeze amendment) plus an author row,
     say R1-A4-SUPPLEMENTARY-FREEZE. It (i) amends PRE-SECONDARY A and §4 step 4 so that A4 alone may be frozen in
     one supplementary record after the main record and before the test release; (ii) requires the test release
     row, or a CONFIRM row it cites, to bind both SHA-256s; (iii) says that if A4 is not frozen by then, A4 is
     omitted and disclosed, not frozen later.
  2. The main record lists `secondary_arms` without A4, and `decisions.ARMS-SECONDARY` cites the new row. This
     satisfies runbook II-P4(b), and the unchanged checker passes.
  3. A4 then follows the path of option A, off D.3b's critical path.
- **For:** D.3b waits only on the A5 predict-only path and the A§13 publication. A4 stays a preregistered secondary
  arm, and the three-way comparison survives. No change to the pinned `arms_freeze.py` or `release.py`.
- **Against:** one more tier-E amendment and review (about 0.5–1 day, in parallel). The second-record binding is
  procedural. The paper discloses that A4 was frozen after A3/A5. A small new checker for the supplementary record
  is needed (or A4's entry checked with the same field rules).

> **Proposed reply (NOT yet given by the author):** 选分阶段冻结：本次 arms-frozen 记录只冻结 A3 与 A5 全族（secondary_arms 去掉 A4，ARMS-SECONDARY 引用新作者行），供 D.3b 使用；A4 另起预注册修正案与授权，在任何测试标签或评估值发布之前以补充记录单独冻结，测试发布行须同时绑定两份记录的 SHA-256；若届时 A4 未冻结，则按遗漏披露、不得事后补入。

### C. Cut A4 from this version

- **Mechanics:** an author row that amends PRE-SECONDARY A (ARMS-SECONDARY, A4 removed), R1-SUBMISSION-CUTS ("keeps
  A4") and the three-way comparison wording of R1-BX-D9. The paper discloses the cut, and its secondary-arms text
  (`986641e8`) loses A4. The record lists `secondary_arms` without A4 and cites the new row.
- **For:** fastest, with no further A4 work. D.3b depends only on A5 predict-only and A§13. A single, complete
  record.
- **Against:** the "LLM self-control vs trained" offline comparison (R1-BX-D9; RUNBOOK H4 L403) leaves the
  submission. Under PRE-T1 A and A§12 item 23, any later A4 test read would not be preregistered (exploratory, signed
  amendment, disclosed), so the cut is effectively permanent for confirmatory use.

> **Proposed reply (NOT yet given by the author):** 本版删去 A4：新增作者行修正 PRE-SECONDARY A、ARMS-SECONDARY 与 R1-SUBMISSION-CUTS 中保留 A4 的表述，三方比较的自我控制臂不进入本版，论文中按偏离披露；arms-frozen 记录 secondary_arms 不含 A4，按现有 A3 与 A5 全族冻结后供 D.3b 使用。

## 5. Recommendation

**B**, if the author values A4's self-control row (it is the only offline test of "can the proposer judge its own
edits" against A5). It removes A4 from D.3b's critical path without losing the preregistered arm, and the
integrity cost is limited to a disclosed, procedurally bound second record committed before any test release.
**C**, if the author does not want another tier-E amendment now. **A** only if D.3b would in any case wait several
days for other reasons, for example if the A5 predict-only signature, run and A§13 publication slip by more than
the A4 build.

Whatever is chosen, two items are independent of A4 and still block the record: the A5 predict-only signature
and run (draft still `approved: false`), and the A§13 publication (assembly README L14–28). Do not fabricate or stub
an A4 entry; the coordinator log says the same.
