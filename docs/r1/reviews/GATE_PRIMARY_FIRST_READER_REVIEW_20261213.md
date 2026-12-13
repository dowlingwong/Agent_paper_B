# C3 primary gate: first-reader review (attempt 2)

**Reviewer.** Claude (independent first reader), AI-assisted, 13 Dec 2026. Authorized by the coordinator under
PLAN §10 R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH, R1-GATE-STEP5-ATTEMPT-2 and R1-COORDINATOR-PROTECTED-AUTHORITY.
**Object.** `origin/main` `5ecbc539ce70ccc266087d45416ae5343d909dd8`:
`results/r1/evidence/d8_gate_step6/primary/{gate_report.json, input.json, SHA256SUMS}` and the staged step-5
export `results/r1/evidence/d8_gate_step5/{primary.json, build.json}` (commit `d600fb271`).
**Not opened.** `dup_secondary.json`, `wdbc_sensitivity.json` and their step-6 captures (none is published yet),
and no other sealed, test or label file. `build.json` was read only for its pins, receipts and the `primary`
builder report (counts and coverage). Nothing was edited, no server was touched.

## 0. Summary

| Item | Finding |
|---|---|
| Integrity | **VALID.** Manifest, byte identity with the staged export, all pins, the node and instance sets, and an independent recomputation of all 279 checked report fields (point rows **and** the seeded bootstrap) agree exactly. |
| Preregistered verdict | **FAIL (non-pass).** First-ranked arm A5, tested at 97.5 %, does not pass. A3 is ranked second, is **not tested** under the Holm step-down, and does not pass. No arm passes. |
| Which condition failed (A5) | **Both** criteria: the studentized IQM lower bound is unbounded below, and the PoI lower bound is 0.446, below 0.5. |
| Statistical STOP | None. Nine nodes are IQM-eligible, and every eligible node has a positive point test denominator. |
| Manuscript | The **default non-pass** rendering applies: set `\GateOutcomeSettrue\GatePassedfalse`. Do not use `\DraftGatePassed` or `\DraftGateStopped`. |

## 1. Integrity checks

1. **Manifest.** `shasum -a 256 -c SHA256SUMS` gives OK for both files:
   `gate_report.json` `529fbc67661cdc10af683f2e28be85554838888bd50dd232c32b9fae5a700956`,
   `input.json` `efbf8e31f5e756a188b4ef7b4bdb18ac67e3fa29e9c113ee1207c2d8a16238f5`.
   `SHA256SUMS` itself is `ef738067…59760`.
2. **Input equals the staged export.** `cmp step6/primary/input.json step5/primary.json` shows the files are
   identical (36,625 bytes). `build.json.inputs.primary` = `efbf8e31…38f5`, which is the relation that
   `d3_gate_output.capture` enforces (`_sha(published primary.json) == receipt["inputs"]["primary"]`, and the
   bytes are written unchanged to `input.json`).
3. **Order of publication.** The step-5 commit `d600fb271` (15:26:35 +0100) is the parent of the step-6 primary
   commit `5ecbc539c` (15:29:22 +0100). The step-6 commit adds exactly the three primary files. No
   `dup_secondary`, `wdbc_sensitivity` or utility capture is on main, and no `statistical_stop.txt` exists.
4. **Pins** (each file on `origin/main` hashed by the reviewer):

| Pin | Where recorded | Value | Check |
|---|---|---|---|
| Gate v3.1 `r1/c3/gate.py` | report `protocol.gate_sha256`; build `pins.gate_sha256` | `a3f7d002…cf23` | file hash matches; R1-BX-D8-CONFIRM-V31 |
| Builder `r1/c3/gate_input_builder.py` | build `pins.builder_sha256` | `0feed789…2c6e` | file hash matches; this is the effective pin from the arms-frozen record (the frozen prereg's §9 line names the earlier `f67ee5e7…`, superseded through the arms-frozen record and R1-G5-TAILS-CODE-PIN-SUPERSESSION) |
| Preregistration | build `pins.prereg_sha256` | `aa1a961b…7cc5` | file hash matches |
| Arms-frozen record | build `pins.arms_frozen_sha256` | `4818c70b…d178` | file hash matches; R1-ARMS-FROZEN-CONFIRM |
| Split T0 / T1 | build `pins.split_sha256` | `b5967dd7…e569` / `4dd46796…e53a` | `c3_p3_split_v1.json` / `_v2.json` hashes match (v2's T0 block equals v1's) |
| Test receipts | build `receipts` | sweep1 `5cdc1989…6248`, sweep2 `ac08fce0…56be`, g5 `18f2fb90…2465` | committed copies under `docs/r1/reports/release_20261212/` hash to these; same three as R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH |
| Predictions | build `predictions` | A3 `ba72b524…e14b`, A5 `662991fa…d701` | equal the arms-frozen record and execution plan §3.2 |
| Wrapper `r1/c3/d3_gate_output.py` | execution plan §3.4 | `f8ce6a4c…007d` | file hash on main matches |

5. **Report schema and protocol.** The report has the 15 v3.1 fields, `schema r1_d8_gate_result/v3.1` and
   `gate_version 3.1`. The protocol reports NumPy `2.4.4` (equal to the pin), seed 20261108, PCG64, 2,000
   resamples, linear quantiles, levels (0.975, 0.95), family α 0.05, practical size 0.1, `elig_z_min` 3, test
   floor T0 9 / T1 3, split P3 1/3 : 1/6 : 1/2 and t* sentinel 1e12. These match `gate.py` and the
   preregistration §1.
6. **Population.** The declared T0 set is the seven primary nodes (openml_wdbc absent, as PRE-WDBC B requires).
   The eight T1 nodes (MLAgentBench: cifar10, imdb, ogbn_arxiv; MLGym: breakout_minatar, cifar10, fmnist,
   houseprice, titanic) are exactly the T1 set of the arms-frozen record, and their suites match the split file.
   Every node's train, dev and test instance-id sets equal the signed split files. The one exception is
   `mlab_imdb` test, which lacks `mlab_imdb__s5111`. The builder reports that instance as **left out under
   PRE-DUP A** (no proposal of positive weight remained), not missing, so the gate shows imdb in `off_design_size`
   (11/12). Builder report: 0 missing instances, 0 rows outside modes, 0 partial evaluations.
7. **Independent recomputation.** The reviewer wrote
   `docs/r1/reviews/gate_primary_first_reader_20261213/recompute_gate.py` (sha256 `95cb2a01…2c54c2a`) from the
   PLAN-row and preregistration text. It does not import `r1.c3.gate`. It recomputes eligibility (z, dev
   denominator, floor), test denominators, per-node gap closed and its delta-method se, per-node PoI with ties
   counted ½, the IQM with fractional weights, se(IQM), the all-node PoI and the tier descriptives. It also
   recomputes the full seeded node-stratified bootstrap: sorted node and instance order, one `integers(0,n,(2000,n))`
   draw per node, the screen, the sentinel, linear quantiles, the Holm ranking and the bounds. Under NumPy 2.4.4
   (and also 2.4.6) it reproduces **all 279 compared fields** at relative tolerance 1e-9, with 0 mismatches. This
   includes the verdict, the ranking, both lower bounds, the t* quantiles, the screened counts (180 / 180), the
   per-node nonpositive-denominator resamples (sonar 166, ogbn_arxiv 14, imdb 1) and every per-node row.

**Integrity: VALID.** I found no anomaly in provenance, binding or arithmetic. §3 lists two presentation points
that do not affect validity.

## 2. The preregistered verdict and the arm statistics

**Rule** (R1-BX-D8, V3-B item 4; prereg §1). An arm passes at its Holm level when the studentized
node-stratified bootstrap lower bound of the IQM of gap closed is > 0 **and** the percentile lower bound of the
PoI is > 0.5, with both inequalities strict. The first-ranked arm is tested at 97.5 %, and the second is tested
at 95 % only if the first passes. The gate passes if the first-ranked arm passes.

| | A5 (rank 1) | A3 (rank 2) |
|---|---|---|
| Level | 97.5 % (tested) | 95 % (**not tested**: step-down stopped) |
| IQM of gap closed (point) | **+0.0314** | **−0.0321** |
| Delta-method se(IQM) | 0.0323 | 0.0373 |
| One-sided IQM lower bound | unbounded below (reported −3.23×10¹⁰; see §3) | unbounded below (reported −3.73×10¹⁰) |
| Screened resamples (t* = +∞) | 180 / 2,000 (9.0 %) | 180 / 2,000 (9.0 %) |
| PoI (point, all 15 nodes) | **0.5085** | **0.4381** |
| One-sided PoI lower bound | 0.4456 | 0.3852 |
| Meets practical size 0.1 | no | no |
| Ranking tail shares (p_iqm / p_poi / composite) | 0.352 / 0.422 / 0.422 | 0.929 / 0.9685 / 0.9685 |
| Passed | **false** | **false** |

**Verdict: FAIL.** First-ranked arm A5. A5 fails at 97.5 % on both criteria. A3 is not tested, and its 95 %
bounds as reported would also fail both criteria. The family-wise one-sided α is 0.05 (Holm).

**Why the IQM bound is unbounded below.** In 180 of 2,000 resamples at least one eligible node has a nonpositive
resampled test denominator. Most of these come from openml_sonar (166; its point test denominator is 0.0096,
against δ_n 0.0034), with 14 from ogbn_arxiv and 1 from imdb. V3-A item 1 and V3-B item 4 count such resamples
as t* = +∞. Because 9.0 % exceeds both 2.5 % and 5 %, q_L(t*) equals the sentinel at both levels, and the bound is
−1e12 × se. This behaviour is preregistered (`gate.py` docstring: "more than (1 − L) of screened resamples drives
the bound far below 0, as +inf would"). It is not a fault. The verdict does not depend on it: the PoI bound fails
on its own for both arms.

**Coverage and eligibility.** 15 nodes (T0 7, T1 8; MLAgentBench 3, MLGym 5, autoresearch 0). Nine nodes are
IQM-eligible: T0 digits_mlp, openml_climate, openml_ionosphere, openml_sonar and tabular_mlp; T1 mlab_cifar10,
mlab_imdb, mlab_ogbn_arxiv and mlgym_fmnist. Six are excluded from the IQM and kept in the PoI:

- openml_breast_w: δ_n, z (dev denominator −0.0022; z −1.02)
- openml_credit_approval: δ_n, z (0.0017 < 0.002; z 2.16)
- mlgym_breakout_minatar: δ_n, z (z 2.05)
- mlgym_titanic: δ_n, z (z −0.22)
- mlgym_cifar10: z only (2.63)
- mlgym_houseprice: z only (1.05)

No node is below the test floor, and `off_split` is empty. autoresearch has no labelled T1 node, which is the
arms-frozen record's declared leave-one-suite-out STOP. It is not a gate STOP.

**Per-tier descriptives** (preregistered §7, descriptive only): T0 IQM A3 +0.004 and A5 +0.044 (5 nodes); PoI
0.508 and 0.563. T1 IQM A3 −0.181 and A5 +0.035 (4 nodes); PoI 0.377 and 0.460.

**Builder disclosures for the primary input** (from `build.json.reports.primary`, counts only):

- PRE-DUP A removed 1,738 test proposals as cross-instance repeats. Most come from T0 (190–242 per node); T1
  contributes 1–50 per node.
- PRE-DUP left out one test instance, `mlab_imdb__s5111`.
- 58 T0 test instances fell back to a single memory mode under PRE-MEM C.
- 61 evaluation-divergent rows, all on T1 (cifar10 12, ogbn_arxiv 20, mlgym_cifar10 13, fmnist 2, houseprice 14).
  Divergent proposals executed: A2 61, A3 26, A5 26, oracle 0.
- 0 partial evaluations and 0 partial labels.

**Ties** (prereg §1 and §7 tie disclosure, which is required here). Exact ties with A2 on test instances: A3 47 of
110, A5 36 of 110. The heaviest are sonar (A3 9/9), credit_approval (A3 8/9), climate (A5 8/9) and mlgym_cifar10
(5/6 for both arms). The PoI counts a tie as ½. The calibration evidence of the pass rule covers continuous
utilities only, and the paper must say so.

## 3. Points for the record (no effect on validity)

1. **Present the lower IQM bounds as "unbounded below", never as the numbers.** The reported values
   (−3.23×10¹⁰, −3.73×10¹⁰) are the sentinel times se. They should be written as −∞ (or "unbounded below"), with
   the screened share 180/2,000 and the preregistered reason.
2. **A3's bounds are reported at 95 % although A3 was not tested.** `tested: false` is authoritative. The paper
   should say "not tested (Holm step-down)" for A3 and should not describe A3 as having "failed at 95 %".

## 4. How to read the result under the preregistration

- **The registered test of one-step improvement over A2 does not pass for either learned arm.** The paper should
  call this the absence of a demonstrated gain. It is not evidence of no gain and not evidence of equivalence: a
  non-significant result here supports no equivalence claim. The preregistration fixes only one-sided lower
  bounds, and no upper bound or equivalence margin was declared, so "the data exclude effects of size X" is not
  licensed without a separate, disclosed decision.
- **Power must be stated** (PRE-POWER A, V3-B). Mean two-arm power in the D8-PASS simulation was 0.36 at a true
  gap closed of 0.3 (headroom μ ≥ 1) on T1 × 12, and 0.26 on T1 × 6. The rule was chosen for its false-pass rate,
  and part of its calibration comes from the positivity screen. The paper should state the realised
  configuration beside these figures: 9 eligible nodes (5 T0 with 9 test instances each, 4 T1 with 6, 6, 5 and 6),
  plus 6 ineligible nodes in the PoI. The preregistration does **not** allow recomputing the power for that
  configuration.
- **The point IQMs (A5 +0.031, A3 −0.032) are below the declared practical size of 0.1.** They are reported
  against 0.1 as the preregistration requires. They are not evidence that the effect is smaller than 0.1.
- **No post-hoc subgroup.** The per-node table and the per-tier descriptives are preregistered secondary
  reporting with no verdict. Do not draw a tier-level or node-level claim from them: for example, T0 A5 +0.044,
  breakout PoI 0 for both arms, or excluding sonar to "recover" the IQM bound would all be post hoc. The A3 versus
  A5 contrast is not preregistered and gets no test.
- **A4 is descriptive only** (R1-A4-CALIBRATION-DISCLOSURE). Both A4 isotonic maps fitted to constants
  (p_no_effect 0; p_positive 0.475), so A4 is effectively a size-only forecaster. A4 is not in the gate. Any test
  read of A4 belongs to PRE-SECONDARY step 7 under its own dispatch, and nothing there can change this verdict.
- **The PRE-DUP secondary and PRE-WDBC sensitivity runs** are descriptive and cannot turn the primary into a
  pass. They have not been read here.
- **This verdict is final.** It is a valid, non-STOP primary read. The prereg §4 rule says "a gate run is never
  repeated after its statistics are seen", so no rerun or remedy is open.

## 5. Manuscript (`paper_B_manuscript` main `31a0483b`)

**The default non-pass rendering applies.** In `main.tex`, enable the second commented line
(`\GateOutcomeSettrue\GatePassedfalse`). Do not set `\DraftGatePassed` or `\DraftGateStopped`. The pre-written
non-pass texts are consistent with the result:

- results §"The preregistered comparison": "Neither learned policy cleared the joint criterion against the task
  index … limited sensitivity leaves room for benefits too small to detect."
- the abstract's "Neither learned policy met both criteria …"
- the limitations conclusion: "did not establish a one-step gain … limited power leaves small gains unresolved".
- the appendix §"The gate does not pass", including "absence of a demonstrated gain, not evidence that a learned
  forecast cannot add utility".

One wording check for the writer: the comparator is A2 (the A1 constant forecast plus the rule layer). "Task
index" in the main text must keep meaning A2 here.

Placeholder macros (`generated/numbers.tex`) whose values follow directly from the published record:

| Macro | Value | Source |
|---|---|---|
| `\GateVerdict` | non-pass (FAIL) | report `verdict` |
| `\GateHolmFirst` | A5 | report `first_ranked_arm` |
| `\GateEligibleNodes` | 9 (T0 5, T1 4) | report `nodes[*].included_in_iqm`, `tier_descriptive` |
| `\TOneNodesUsed` | 8 T1 nodes: mlab_cifar10, mlab_imdb, mlab_ogbn_arxiv (MLAgentBench); mlgym_breakout_minatar, mlgym_cifar10, mlgym_fmnist, mlgym_houseprice, mlgym_titanic (MLGym) | report `nodes`, `node_counts` |
| `\GateExcludedNodes` | the six nodes with their conditions, as in §2 | report `ineligible_nodes` |
| `\GateIQMAFive` | 0.031, lower bound −∞ (97.5 %) | report `arms.A5`; write the bound as −∞ (§3.1) |
| `\GatePoIAFive` | 0.509, lower bound 0.446 (97.5 %) | report `arms.A5` |
| `\GateIQMAThree` | −0.032; not tested (Holm); its 95 % bound as computed is −∞ | report `arms.A3` |
| `\GatePoIAThree` | 0.438; not tested; its 95 % bound as computed is 0.385 | report `arms.A3` |
| `\GateDupLeftOut` | 1,738 test proposals and 1 test instance (`mlab_imdb__s5111`) | `build.json` primary builder report (not the gate report) |
| `\GateReadDate` | 13 Dec 2026 | capture commit `5ecbc539c` (the report itself carries no timestamp) |
| `\GatePowerMain` / `\GatePowerSmallTOne` / `\GatePowerEffect` | 0.36 / 0.26 / 0.3 (already set) | V3-B, consistent |

Appendix TBDs that the record now resolves:

- The failed condition for the first-ranked arm is **both** criteria.
- The tie disclosure is **required** (A3 47/110, A5 36/110).
- The partial and divergent counts are as in §2.
- The realised configuration, stated without recomputing power, is as in §4.

Not resolvable from this record:

- `\GatePassingArms` and `\GateStopReason` (unused in the non-pass branch).
- The ladder table's U column and the A0, A1, A4 and secondary rows (these need the utility file and the
  PRE-SECONDARY reads).
- Upper bounds, which are not preregistered (this needs a separate, disclosed decision).
- The positive-control TBD (a C1 matter).

## 6. Reproduction

```bash
git fetch origin
for f in gate_report.json input.json SHA256SUMS; do
  git show "5ecbc539:results/r1/evidence/d8_gate_step6/primary/$f" > "$f"
done
shasum -a 256 -c SHA256SUMS
git show 5ecbc539:results/r1/evidence/d8_gate_step5/primary.json | cmp - input.json
python -I docs/r1/reviews/gate_primary_first_reader_20261213/recompute_gate.py input.json gate_report.json
# NumPy 2.4.4 -> "verdict": "FAIL", "fields_checked": 279, "mismatches": []
```

## Manuscript check 13 Dec

**Scope.** I checked the Writer's delivery (coord/writer `e334027dc`, `dde89b48b`): `paper_B_manuscript` branch
`writer-20261213-24-secondary` at `b4fd683785e047dd8504b588b5fae02cb51f9839`. That commit descends from
`writer-20261213-24-gate-nonpass` `940ac97e` and from main `31a0483b`. I checked it against the published
records on research main `90f25c5c`. The coordinator authorized opening these, and they are now open:

- `dup_secondary` (`a5833620d`)
- `wdbc_sensitivity` (`bd077dba7`)
- `d3_offline_online_utility/gate_utility.json` (`e90bcc6a4`)

**Verdict: CHANGES REQUIRED.** There is one required change, C1 below. Every transcribed number is correct.

### M.1 Integrity of the three new captures

| Capture | Manifest | Input = staged step-5 bytes | `build.json.inputs` | Independent recompute |
|---|---|---|---|---|
| dup_secondary | OK | identical | `e555b97c…c641` | verdict FAIL, first A5; **279 fields, 0 mismatches** |
| wdbc_sensitivity | OK | identical | `d34e60f2…e47` | verdict FAIL, first A5; **295 fields, 0 mismatches** |
| gate_utility.json | OK | binds step-6 primary `529fbc67…`/`efbf8e31…`, step-5 receipt `32ec8eda…`, gate, arms-frozen, noise | n/a | the 21 per-node cells equal `per_node_utility` (A§4.2: test-instance mean of U/σ_node on the primary input) |

The recompute used `recompute_gate.py` under NumPy 2.4.4. Neither secondary run carries a verdict: both are
descriptive under PRE-SECONDARY. Their `verdict` field is the gate's mechanical output and must not be reported
as a test.

### M.2 Correction to §§4–5 of this review: upper bounds *are* declared

§4 said that "no upper bound … was declared", and §5 listed upper bounds as "not preregistered". **Both
statements are wrong.** The Writer correctly flagged the error.

The signed post-freeze amendment
`docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` (sha256 `ef35a349…a51`) declares
**one-sided upper bounds of the primary IQM of gap closed for A3 and A5**:

- A§5.1 defines UB_L = θ̂ − Q_{1−L}(t*⁻)·ŝe, where t*⁻ = −`TSTAR_INF` on screened resamples. The result is
  reported as "no finite upper bound, with m" once m ≥ 50 (L = 0.975) or m ≥ 100 (L = 0.95).
- A§5.2 sets the levels: both arms at 97.5 % and at 95 %.
- A§5.3 makes them descriptive in both outcomes.
- A§10 says where they go: in the "Effect sizes" text and in `tab:ladder` beside the lower bounds.

The primary report has m = 180 screened resamples for both arms. The amendment's own rule therefore gives
**no finite upper bound for A3 and A5 at 97.5 % and at 95 %**. The linear-quantile positions 49.975 and 99.95 both
fall inside the 180 sentinels. These bounds exclude **no** effect size: not 0.1, and not 0.3. This strengthens
§4's reading (no equivalence and no "small effect" claim). The correct citation for that reading is A§5, not the
absence of a declaration. If the coordinator wants the A§8 unit-3 record (`descriptive_rows.py`) as the formal
source, that record must say the same.

### M.3 Numbers verified in the manuscript (all match)

**`generated/numbers.tex` gate macros:**

- Verdict: non-pass.
- Read date: 13 December 2026.
- `\GateHolmFirst`: A5.
- Eligible: 9.
- T1 node list and excluded-node reasons: correct.
- `\GateDupLeftOut`: 1,738 test proposals and `mlab_imdb__s5111`.
- A3: −0.032 (se 0.037); PoI 0.438 [0.385].
- A5: +0.031 (se 0.032); PoI 0.509 [0.446].
- IQM lower bounds printed as [−∞], never the sentinel. Neither the source nor the built PDF contains an
  e+10 value.

**Repeats kept** (descriptive):

- A3: +0.096 [0.031], PoI 0.496 [0.448].
- A5: +0.113 [0.002], PoI 0.550 [0.485].
- Starts 111, eligible 9/15.

**WDBC added** (descriptive):

- A3: −0.022 [−∞], PoI 0.442 [0.392].
- A5: +0.051 [−∞], PoI 0.518 [0.457].
- Starts 119, eligible 10/16.

**Primary row:** starts 110, eligible 9/15.

**`generated/gate_nodes.tex`:** I checked all 15 task rows field by field against `gate_report.json` and
`build.json` (0 mismatches). The fields are tier, fit/dev/test counts, z, development advantage, δ_n, IQM
membership, gap closed and PoI for both arms, and repeats/left-out starts. The tier summary rows match
`tier_descriptive`.

**Other appendix text:**

- 58 single-mode fallbacks.
- 0 partial labels and 0 partial evaluations.
- 61 divergent evaluations, all on T1; divergent executions A2 61, oracle 0, A3 26, A5 26.
- Ties: A3 47/110, A5 36/110.
- The access-deviation paragraph agrees with PLAN rows R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS,
  R1-GATE-STEP5-ATTEMPT-1-RULING and R1-GATE-DUP-DRIVER-DEVIATION.

**Agreement table (`tab:app-agree`):** the 21 U cells match `gate_utility.json` to 3 decimals, and the 21 Y cells
are unchanged from main. The Digits and Tabular orderings stated in the text are correct.

### M.4 Wording

These points are correct:

- `main.tex` sets `\GateOutcomeSettrue\GatePassedfalse`. The draft flags can only produce "Hypothetical layout
  only" previews, and final builds ignore them.
- Results, abstract and limitations read the result as no demonstrated gain, with equivalence unresolved.
- A5 failed both bounds. A3 is "not tested", and its 95 % bounds are labelled descriptive.
- Power is given as 0.36/0.26 with its qualifiers, the realised configuration is stated beside it, and power is
  not re-estimated.
- No tier or task claim is made.
- A4 is descriptive (and the calibration-disclosure paragraph is retained).
- `tab:sens` and its paragraph present the repeats-kept and WDBC rows as descriptive ("Only the primary row
  determines the outcome"; "cannot establish a gain on new ones"). The section says that none of them can turn
  the primary read into a pass.
- The leave-one-suite-out STOP is stated correctly.

**C1 (required).** In `sections/app_results_main.tex`, paragraph "The gate does not pass", third block, the
sentence "The one-sided lower bounds cannot rule out gains of that size." is logically wrong: a lower bound
cannot rule out a large effect. Replace it with the A§5 result, for example: "The declared one-sided upper
bounds (97.5 % and 95 %) are not finite for either arm (180 of 2,000 resamples screened), so the data exclude no
gain of that size." Per A§10, also add the upper bound to the A3 and A5 rows of `tab:ladder`, for example
`[−∞, no finite UB]`, and update the caption.

**m1 (optional).** In `sections/app_results_main.tex`, paragraph "Do the same policies do well in search?", the
two task examples (Digits, Tabular) are hand-picked. Prefer the declared rank-agreement statistic (Kendall
τ_b, still a placeholder) or point to all seven rows, so the examples do not read as a selected subgroup.

**m2 (optional).** In `sections/app_design.tex`, paragraph "Pass rule", "The gate passes if either arm passes" is
ambiguous under the step-down. "The gate passes if the first-ranked arm passes" is exact.

### M.5 Build (default layout)

I built a clean detached worktree at `b4fd6837` with TeX Live `latexmk`, using the README command and
`TZ=UTC SOURCE_DATE_EPOCH=1796515200 FORCE_SOURCE_DATE=1`.

- Exit code 0.
- **48 pages. The Impact Statement starts on page 9, so the main text is 8 pages.**
- 0 overfull boxes, 78 underfull, no undefined references or citations.
- The PDF contains no "Hypothetical layout" text.

These results match the Writer's report (8 / 48, 78 underfull). The PDF hash is
`10fadb53…baf3`, which is environment-dependent and differs from the Writer's `c6690168…`.

### M.6 Plain summary of the two descriptive captures (for the author)

Neither run is a test, and neither can change the non-pass.

**Repeats kept.** This run keeps test edits that repeat a training or development edit, which adds back one
IMDb start (111 starts, same 9 eligible tasks). A5's IQM of gap closed rises to +0.113 (se 0.054), with a 97.5 %
lower bound of +0.002, and its PoI is 0.550 with a lower bound of 0.485. The PoI bound would still miss 0.5. A3
is +0.096 [0.031] with PoI 0.496 [0.448]. Only 14 resamples are screened here, against 180 in the primary, so the
IQM bounds are finite. The higher numbers come from familiar, early edits. That is why the preregistration
removed them from the primary, so they say nothing about new edits.

**WDBC added.** This run adds the eighth T0 task (16 tasks, 119 starts, 10 eligible). WDBC is eligible: A5
closes 0.68 of its gap and A3 closes 0. A5's IQM moves to +0.051 and its PoI to 0.518 [0.457]. A3 is −0.022 with
PoI 0.442 [0.392]. Both IQM lower bounds are again −∞ (180 screened). The reading is unchanged.
