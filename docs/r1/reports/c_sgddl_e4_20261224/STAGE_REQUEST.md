# Stage request · C §4E E4 · Prospective CIFAR-10 SGD-DL study (Q2 forks and Q1 online timing) · revision 5 · 24 Dec 2026

**Kind:** stage. One ACCEPT covers code admission under §9, development runs, fitting, freeze, both held-out parts, scoring, reporting and publication.
**Authority:** PLAN row R1-BC-QUALITY-EXPANSION-DEC23, main 0cafa7f81, approved by the author on 23 December 2026.
**State:** nothing in this request has been run. No E4 root has been trained. This text replaces the earlier request in full.

**Conventions**
- **[S]** ("set here") marks a design choice of this request. It is not evidence. ACCEPT fixes it.
- **OPEN** marks a value that the supplied sources do not give. §10 lists what settles each one.
- The v1.1 parts on SGD-DL and on pairing, and the main pilot functions, have now been read. §3 quotes the relevant lines and marks each departure. Those parts do not name "L1/L2 stage transfer", "Kev trigger" or "call", so the definitions in this request bind [S].

**Corrections in this revision**

| Objection | Correction | Section |
|---|---|---|
| CPU limits contradict each other | one allowance; start gate derived from the H2 gate; D1 reduced to 144 roots | §7 |
| Unmarked binding numbers | each is marked [S] with its reason | §5, §7, §8 |
| Discretionary continuation, unproven blindness | automatic mandatory continuation, sealed outcomes, session record, fixed consequence | §4, §8 |
| Seed collision could stop the stage by chance | both widths compared; next-ID rule before training | §2 |
| Development failures not settled | claims for all roots; one cap for all fit targets | §3, §8 |
| Missing bindings and roles | binding and role tables | §4 |
| Undisclosed Q1 mismatch | stated as a limit | §1 |
| Smaller points | corrected in place | §3, §5, §7 |
| Second check: roots between prefix and branch undefined at an interruption | state "prepared" defined, with its continuation rule | §8, §9 |
| Second check: engineering size unmarked, criterion reworded | marked [S]; the criterion is quoted unchanged | §7, §11 |
| Science ruling REVISE, case quality-e4-stage-r1, five items | all five amended together; sample sizes, comparisons and caps unchanged | §1–§5, §7–§10 |
| Second independent check: engineering roots missing from the collision order and the seed total; roster timing | both added, 8,650 values; roster published before the lease | §2, §10 |
| Second check: "reached" against "finished without failure"; empty stratum against confirmatory | one wording each | §3, §8 |
| Second check: rate in the continuation rule, unused allowances, exposure record before the epoch-3 decision, prefix epochs in a STOP | stated exactly | §7, §8 |
| Coordinator: samples of 128 and 192 cannot exclude rare failures | already covered by the sensitivity interval, the only one that may carry a conclusion | §5 |
| Science ruling REVISE, case quality-e4-stage-r2, three items | E4 tests charged to the 4 CPU-h, gates recomputed; final receipt decides completion; U defined at the edge, incomplete parts have no decision line | §5, §7, §8, §9 |

## 1. Questions, estimands, units and limits

**Common setting**
- Training uses the pilot's 45,000 training and 5,000 validation images from `data_batch_1` to `data_batch_5`.
- The actions are the learning rates 0.001, 0.01 and 0.05. An action governs one epoch. Training then continues at 0.01.
- The prefix rate is 0.001 or 0.01.
- Endpoints are taken at the fixed last epoch, never at the best epoch.
- Loss is mean validation loss. Accuracy is validation accuracy in percentage points (pp).

### Q2 · Choice at a fork
Does a rule fitted to terminal loss choose a better rate than an equal rule fitted to immediate loss?

- Each root has one checkpoint, after epoch c ∈ {3, 5, 7}. All three actions run in epoch c+1, then 0.01 runs through epoch 10.
- a_I is the rate chosen by the immediate-loss predictor. a_T is the rate chosen by the terminal-loss predictor.
- **Primary estimand:** the mean over roots of D2 = L10(a_I) − L10(a_T), in validation loss. Positive means the terminal predictor is better. The six checkpoint × prefix cells have equal weight.
- **Secondary:**
  - the same contrast in accuracy pp, as accuracy(a_T) − accuracy(a_I);
  - the contrast per checkpoint and per prefix;
  - the loss at epoch c+1 given up by choosing a_T;
  - regret against the best of the three rates;
  - the share of roots whose best rate differs between epochs c+1 and 10;
  - the terminal predictor against a **prefix-only rule**, which is the best mean terminal rate per checkpoint and prefix on development roots;
  - L1 and L2 transfer (§3).

**Q2 cannot show:**
- a benefit of reading the state. In the pilot, the best terminal rate split 31 to 1 within each prefix, so a lookup by prefix may do as well. Only the prefix-only contrast addresses this, and it is secondary;
- a benefit of a sequence of decisions;
- generalisation to new images, networks, datasets or rates. The roots are new, but the training and validation images are the same;
- official test performance.

### Q1 · When to use the one call
Does the Kev trigger place one allowed call better than a fixed schedule?

- Each run has 12 epochs. Epochs 1–3 use the prefix rate. Decisions fall after epochs 3, 6 and 9 and govern epochs 4, 7 and 10. The epochs between them use 0.01.
- Without a call, the immediate-loss predictor chooses the rate. A **call** replaces that one choice by the choice of the terminal-loss predictor. At most one call is allowed per run.
- Every policy therefore ends in one of four arms: N (no call), C3, C6 or C9.
- **Primary estimand:** the mean over roots of D1 = L12(tuned static schedule) − L12(Kev trigger), in validation loss. Positive means Kev is better. The two prefix rates have equal weight.
- **Secondary:** Kev against each other comparator in §6, all contrasts in accuracy pp, the distribution of call times, and the gap to the best arm per root. The best arm is a bound, not a policy.

**Q1 cannot show:**
- savings in compute, or savings from limiting access to the terminal predictor. The trigger input d already evaluates that predictor at every opportunity. Q1 measures only the effect of one permitted override of the action;
- the value of more than one call;
- which part of the trigger causes a gain;
- anything about Kev as used in Paper B;
- how a better-matched terminal predictor would perform. Two mismatches remain between its fitting data and its use:
  - **Earlier actions:** D2 takes random earlier actions, while H1 follows predicted ones.
  - **Later actions:** in D2, training after the fork continues at 0.01. In H1, the immediate-loss predictor chooses again at later checkpoints. This affects checkpoints 3 and 6, not 9. It also affects the trigger input d.

  All policies share the same frozen predictors and the same arms, so the comparison of policies stays valid. The trigger is fitted on D3 arms that follow the real decision sequence. This may reduce the effect of the mismatch but does not remove it.

## 2. Root sets

All sets are fresh. No pilot root is used for fitting, tuning or evaluation. The pilot informs planning only.

| Set | Use | First-choice IDs | Reserve IDs | Roots | Allocation |
|---|---|---|---|---:|---|
| D1 | Fit the Q2 predictors | 1000–1143 | 1144–1999 | 144 | 24 per cell: epochs 3, 5, 7 × 2 prefixes |
| D2 | Fit the Q1 predictors | 2000–2143 | 2144–2999 | 144 | 24 per cell: epochs 3, 6, 9 × 2 prefixes |
| D3 | Fit the trigger, tune the static schedule | 3000–3095 | 3096–3999 | 96 | 48 per prefix |
| H2 | **Held-out Q2** | 4000–4191 | 4192–4999 | **192** | **32 per cell: epochs 3, 5, 7 × 2 prefixes** |
| H1 | **Held-out Q1** | 5000–5127 | 5128–5999 | **128** | **64 per prefix** |

- The total is 704 roots. H2 has 64 roots per checkpoint and 96 per prefix.
- The development counts and ID blocks are [S]. Each development predictor cell exceeds the pilot minimum of 18 eligible roots per prefix.

**Allocation rule.** Each set has slots i = 0, 1, 2, … Allocation follows the slot, not the ID.
- Even i has prefix 0.001 and odd i has prefix 0.01.
- In D1, D2 and H2, the checkpoint is element floor(i/2) mod 3 of the listed epochs.

**D2 paths.** A D2 root with checkpoint 6 or 9 takes a uniformly random rate at each earlier decision, from its own seed stream `path`.
- Step 0 is the decision after epoch 3 and step 1 the decision after epoch 6. Checkpoint 6 uses step 0, and checkpoint 9 uses steps 0 and 1. This gives 48 + 96 = 144 values.
- The rate is element (`seed` value mod 3) of (0.001, 0.01, 0.05) [S]. The full 63-bit integer is used and no library generator is involved.
- The path of every D2 root is written into the roster before training.

**Seed rule**
- Seeds come from the pilot's `seed(root, stream, step, split=…)`, with one new split label per set: `e4_d1`, `e4_d2`, `e4_d3`, `e4_h2`, `e4_h1`.
- Initialisation and epoch order keep distinct streams. All branches or arms of one root share the same epoch orders.
- The derived seed is **63 bits** wide: `seed` takes the first eight SHA-256 bytes, big endian, masked with 2^63 − 1. It inserts the split label into its key as text, so the new labels are accepted. The streams are named `initialization`, `epoch-order` and `path`.
- The pilot passes the full 63-bit value to `random.seed`, `torch.manual_seed` and the epoch-order generators. It passes only the **low 32 bits** to `np.random.seed`.
- The pilot record mentions a "torch low-32 value". Any narrowing inside torch is not visible in the pilot code and is tested under §9. Both the **full derived value** and its **low 32 bits** are compared [S], so the check holds in either case.
- The two engineering roots use the label `e4_eng`, IDs 900 and 901, and reserve IDs 902–999 [S]. They pass the collision rule before D1 and add 2 × 13 = 26 values to the count below.
- Every value is compared with all other E4 values, the 64 pilot roots, the engineering roots, the published registries and the LeadingOnes ledger `530546d9…`. A match at either width is a collision.

**Collision rule [S]**
1. Sets are processed in the order e4_eng, D1, D2, D3, H2, H1, and slots in ascending order.
2. If any value of an ID collides, that ID is skipped. The slot takes the lowest unused reserve ID of the same set, which is checked in the same way.
3. The code applies the rule once, before any training. Skipped IDs and reasons are published with the roster.
4. Exhausting a reserve block is a STOP. No ID is changed by hand or after the roster digest is published.

**Why the rule is needed.** E4 needs 8,480 initialisation and order values for the 704 study roots, 26 for the two engineering roots, and 144 path values, so 8,650 in all. This assumes 11 values per root ending at epoch 10 and 13 per root ending at epoch 12. Against 8,021,776 ledger records, about 16 chance matches are expected at 32 bits. They now cause skipped IDs and not a STOP.

The complete roster is part of the design and prediction digest (§4). It is published before any validation computation, and so before the first engineering epoch.

## 3. Predictors and trigger

**Reconciliation with v1.1.** The quotations come from the definitions file bound in §4.

| Point | v1.1 | E4 |
|---|---|---|
| State | "Use only prefix indicator $p$ (one for 0.01), epoch-5 validation loss $z$ and candidate rate for prediction." | Same three inputs. z is the loss at the planned checkpoint c, not only at epoch 5 [S]. The last two training and validation losses, both norms, the previous rate and the remaining epochs are recorded at every checkpoint but are not inputs. |
| Bound on the predictor | "For each target fit a single ridge regression with nine columns." "Require at least 18 eligible development roots per prefix and full unpenalized design rank before freezing either model." | Nine columns, 18 roots per prefix and rank 9 are kept. No penalty is used [S], because v1.1 refers to the penalty of study B and the quoted parts do not give its value. Without a penalty, the reference coding of v1.1 and the coding below span the same columns and give the same predictions. |
| Choice | "Compare predictions without clipping after the same 12-place rounding. Choose the minimum, ties to lower rate." | Adopted. |
| L1 and L2 | Not named in the parts on SGD-DL and pairing. | The definitions below bind [S]. |
| Divergence | "The first nonfinite batch or per-example loss, gradient, weight or optimizer buffer, or an epoch mean training or validation loss at least 20, ends that trajectory as a scientific failure." | The seven triggers of the pilot code are used unchanged: `nonfinite_training_loss`, `nonfinite_gradient`, `nonfinite_weight`, `nonfinite_optimizer_buffer`, `nonfinite_epoch_train_loss`, `nonfinite_validation`, `divergence_ceiling`. |
| Later failure | "A branch failing after epoch 6 keeps its earlier target." | Adopted, with epoch c+1 in place of epoch 6. |
| Failed branches in fits | "Score failed branches in both fitting and evaluation." | They stay in the fits, but with the value ln 10 instead of 20 [S]. |
| Failed prefix | "Record an empty root, count it against coverage and keep it outside the conditional fork estimand. Never replace it." | Never replaced. The primary contrast averages over all planned roots, with 0 for an empty root [S]. The conditional estimand of v1.1 is reported beside it. |
| Constant controls | "a separate constant within each prefix" | Kept as the prefix-only rule per checkpoint. The constant over both prefixes is not included, so E4 makes no within-prefix state claim [S]. |
| Restoration | "For each of three actions compare two fresh restores to an uninterrupted trace from the live checkpoint." | Done in full at every planned checkpoint on CPU with synthetic data (§9). The GPU run makes a smaller comparison at every planned checkpoint (§7) [S]. |
| Seeds | "Take the first eight SHA-256 bytes big endian masked to 63 bits." | Same derivation. The split labels per set and the stream `path` are new [S]. |
| Interval | 95%, seeds from the stream `bootstrap` | 97.5% for two primary contrasts, seed as in §5 [S]. |

**Predictor pair**

| Property | Immediate-loss predictor | Terminal-loss predictor |
|---|---|---|
| Inputs | p, z, rate | p, z, rate |
| Form | (1, p, z) × three rates | (1, p, z) × three rates |
| Coefficients per checkpoint | 9 | 9 |
| Fit | least squares, no penalty | least squares, no penalty |
| Rows | the same roots and actions | the same roots and actions |
| Target | loss at epoch c+1 | loss at the last epoch |

- p is the prefix-rate indicator. z is the validation loss at epoch c, standardised by the mean and population SD of the eligible development roots at that checkpoint.
- These two constants are frozen and applied to held-out roots. They are **never recomputed on held-out roots**.
- The recommendation is the rate with the lowest predicted loss, compared without clipping after rounding to 12 decimal places. Ties go to the lower rate.
- There is no tuning parameter, so the two predictors cannot differ in tuning effort.
- The Q2 pair is fitted on D1 (last epoch 10). The Q1 pair is fitted on D2 (last epoch 12). There is one fit per checkpoint, on 48 planned roots and 144 rows.

**Failed development branches [S]**
- Every development loss used as a **target** is capped at ln 10 = 2.302585, the loss of a uniform guess over ten classes. A failed branch, which v1.1 scores as 20, therefore enters as 2.302585.
- The cap applies equally to both predictors, the L2 pairs, the prefix-only rule, the trigger and the tuning of the static schedule.
- Reason: a value of 20 could dominate a fit. Dropping the branch would hide that the rate had failed.
- Held-out scoring is not capped and keeps the value 20. The fitted rules therefore give failure less weight than the score does. The number of capped targets is reported.
- Empty development roots, which fail before the checkpoint, do not enter fits. They are counted.
- An immediate target observed before a later divergence is kept. If a branch fails in epoch c+2 or later, its loss at epoch c+1 stays the immediate target, and only the terminal target takes the failure value. If it fails in epoch c+1, both targets take it.
- Losses of D3 arms are capped one by one, **before** any subtraction.

**Stage transfer (secondary, no extra GPU cost)**
- **L1:** new roots at a checkpoint epoch used in the fit. This is the primary Q2 pair.
- **L2:** for each checkpoint, a pair with the same nine columns, fitted only on D1 roots of the other two checkpoints and standardised on them. It is scored on the same H2 branches.

**Kev trigger (Q1 only).** It is a local fitted rule with no external or paid call. Q2 has one decision and no allowance, so the trigger makes no recommendation there.
- Its inputs at a checkpoint are 1, p, z and d. z uses the **D2 constants** of that checkpoint, as the Q1 pair does. d is the terminal predictor's own estimate of the loss saved by taking a_T instead of a_I.
- The inputs are read on the path without an earlier call.
- It is fitted on the four arms of D3 by backward induction. G_c = min(L_N, ln 10) − min(L_Cc, ln 10), where L_N is the scored loss of arm N and L_Cc that of the arm that calls at c.
- **Eligible roots at each checkpoint.** A complete D3 root enters the regression at c only if its no-call path finished epoch c without failure.
  - At 3, these are all complete roots that are not empty.
  - At 6 and 9, these are the roots whose no-call path finished epoch 6 or 9 without failure.
- **No later opportunity.** If the no-call path fails before finishing a later checkpoint, the value of that opportunity is 0: V_9 = 0 if epoch 9 was not finished without failure, and V_6 = V_9 = 0 if epoch 6 was not finished without failure.
- **Earlier call arms are kept.** A call arm that branched before the no-call path failed keeps its own outcome. The root stays in the regression at that checkpoint, with ln 10 for arm N.
- The steps are:
  1. At 9, regress G_9 on the inputs over the roots eligible at 9. Call if the prediction is above 0. V_9 is G_9 if the rule calls, otherwise 0.
  2. At 6, regress G_6 − V_9 over the roots eligible at 6. Call if above 0. V_6 is G_6 if the rule calls, otherwise V_9.
  3. At 3, regress G_3 − V_6 over the roots eligible at 3. Call if above 0.
- Each regression is minimum-norm least squares with four columns and a relative rank cutoff of 1e-10 [S]. d can be collinear with the other inputs, so rank 4 is not required. The rank is reported. A tie means no call.

**Fitted on development roots only:** all coefficients, standardisation constants, the prefix-only rule, the trigger and the static schedule.

**Frozen by digest before the first held-out epoch:** all of the above, the roster, the code commit, the environment, the input data digests, the scoring script, the bootstrap seed, the minimum effects, the public sealing key and the reporting template.

## 4. Bindings, roles, order of events and blindness

**Bindings**

| Item | Binding |
|---|---|
| Pilot code | commit `395783f8d43a9c5d87d6ddd41cc095f15c4a5abe`; `r1/c3/sgd_dl_pilot.py` `7cb9b75711c8c64153f5971da2125677b75d8c0f2d6b46c826af5f0ba13c26d2` |
| Pilot tests | `r1/tests/test_sgd_dl_pilot.py` `c6a1484fa810a50c66183e7f930c316081c8aa40e07fd5e52750bf0ae559695f` |
| Restoration code | `r1/c3/sgd_dl_restore.py` `9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d` |
| Definitions v1.1 | `DACBENCH_DEFINITIONS_20261215.md` `312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234` |
| Environment | Python 3.12.16, torch 2.6.0+cu124 |
| Data | `data_batch_1` to `data_batch_5` with the MD5 pins in `TRAIN_MD5` of the bound pilot file, plus its shape and format checks. Symlinks are rejected |
| Wrapper and verifier | starting point: commit `e204815286bebaf680de3b5223ce109ccfc94e72`, wrapper `e442373d…`, verifier `ab99002b…`. The E4 versions are new files |
| LeadingOnes ledger | `530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0` |
| Host | TASL-7, one RTX 4090; the UUID is bound in the lease record |
| E4 commit, file digests, roster digest | OPEN until published under §9 |

**Roles**

| Role | Duty |
|---|---|
| Local | writes code and tests; scores after the seal is opened |
| Compute | **sole submitter**; lease, launch, monitoring, receipts |
| Coordinator | technical acceptance, publication, custody of the private sealing key, independent recomputation |
| Science | this ACCEPT and one result verdict |
| Writer | starts after the result verdict |

**Order of events**
1. ACCEPT, then the PLAN entry with the balances and the accounting rule of §7. Code and tests under §9, on synthetic data only. Then the **design and prediction digest** is published, before the lease and before any validation computation, engineering included.
   - It covers one file with this request as accepted, the digest of v1.1, the E4 commit and file digests, the roster with seeds and paths, the scoring script, the reading rule and the sensitivity calculation.
   - The file states both predictions: the mean of D2 is positive over 192 roots with six equally weighted cells, and the mean of D1 is positive over 128 roots with two equally weighted prefixes.
   - The Coordinator publishes the digest on `coord/compute`. The runner refuses to open the validation images without a receipt that matches it.
   - It does not replace the later records: the fitted freeze (step 6), the H2 prediction lock (step 8) and the H1 decisions (step 10).
2. Lease, staging and admission checks. `test_batch` is **never staged**, and any attempt to open it is a STOP.
3. Engineering qualification on engineering roots only. The start gate is applied (§7).
4. D1 and D2 run. Both predictor pairs, the L2 pairs and the prefix-only rule are fitted.
5. D3 runs with the Q1 pair fixed. The trigger is fitted and the static schedule tuned.
6. **Freeze.** The bundle is hashed and published on `coord/compute`. The runner opens held-out work only on a receipt that matches the digest and after the H2 gate passes (§7).
7. **H2 prefixes.** All 192 prefixes run to their checkpoint, or to a failure, and stop. All recommendations (primary pair, L2 pairs, prefix-only rule) are written for the roots that reached their checkpoint.
8. **Prediction lock.** The lock file has exactly 192 entries, one per slot: READY with the checkpoint digest and all recommendations, EMPTY with the digest of the sealed failure record, or MISSING with the reason from the ledger. The lock is refused if a slot has no entry or two. One digest over the whole file is published. Only then does the first H2 branch run.
9. H2 branches run.
10. **H1 runs.** Later recommendations depend on the state reached, so they cannot all exist at the start. Each recommendation and trigger decision is written and added to a hash chain **before the epoch it governs**.
11. The runner writes the terminal record when H2 and H1 have both ended, whether complete or not.
12. The seal is opened. Scoring, independent recomputation, one Science result verdict, then publication.

Validation loss up to the checkpoint is a permitted input. Any later loss of a held-out root is an outcome, except that in H1 a decision may use losses already reached on its own path.

**Blindness from the freeze to the terminal record [S]**
- **Sealed outcomes.**
  - The runner encrypts every held-out record written after exposure (§8), every entry of the H1 chain and every record of a held-out prefix failure with a public key before it reaches the disk. This covers losses, accuracies, failure flags and the contents of the H1 chain.
  - The Coordinator holds the private key on another host. TASL-7 and Compute never hold it.
  - Model states after exposure stay in memory only.
- **Visible in clear:** claims, phase markers, exposure records, the status EMPTY or MISSING of a root, digests of sealed files, chain digests and resource use. EMPTY arises before the first decision and is not an outcome in the sense of this section. Its trigger, epoch and losses stay sealed. Elapsed time could hint at a branch that ended early. No rule uses it except the resource limits.
- **Session record.**
  - Every session that can reach the output volume or the private key is logged with user, start, end and commands.
  - Each log is closed by a digest published on `coord/compute` (`coord/infra` for the Coordinator).
- **Breach.** A breach is any of the following before the terminal record: a release or use of the private key, a held-out outcome in clear outside the runner's memory, or a session without a complete record.
- **Fixed consequence.** A breach is reported with its time and scope. Both primary contrasts are then labelled **descriptive, blindness not established**. No later explanation restores confirmatory status, and no root is rerun.

## 5. Primary analysis

| | Q2 | Q1 |
|---|---|---|
| Contrast | L10(a_I) − L10(a_T) | L12(tuned static) − L12(Kev) |
| Unit | validation loss | validation loss |
| Resampling unit | root, within checkpoint × prefix | root, within prefix |
| Roots | 192 | 128 |
| Interval | 97.5% two-sided percentile bootstrap | 97.5% two-sided percentile bootstrap |
| **Binding minimum effect of interest** | **0.028546700** | **0.009515567** |

**Interval.** 10,000 resamples with seed 20261223 [S]. All values of a root move together.

**Multiplicity.** There are two primary contrasts. Bonferroni gives each a 97.5% interval, for a **nominal** family coverage of 95%. This coverage does not hold when rare failures were possible but not seen. The sensitivity calculation below addresses that. Secondary intervals are 95%, unadjusted, and labelled descriptive.

**Minimum effects [S], anchored to the pilot.** The nine-decimal values bind. Shorter values in the text are for reading only.
- **Q2:** 1.003248674 − 0.974701974 = 0.028546700. This is the smallest gap between the mean terminal losses of any two pilot rates.
- **Q1:** one third of that, because the trigger places one call among three decisions.
- **In accuracy pp:** OPEN. Accuracy is secondary and has no pass rule.

**Precision.** The pilot results give means per rate, not the SD of paired root differences. That SD, σ, is OPEN for both contrasts. The z SD of 0.2888 describes prefix losses and must not be used for it. The table uses a t approximation.

| | Q2, n = 192 | Q1, n = 128 |
|---|---:|---:|
| 97.5% half-width | 0.163 σ | 0.200 σ |
| Largest σ with half-width ≤ minimum effect | 0.175 | 0.047 |
| Largest σ with 80% chance of a lower bound above 0, if the true effect equals the minimum effect | 0.127 | 0.035 |

**What this power means**
- The 80% refers to a lower bound above **0**, not above the minimum effect. If the true effect equals the minimum effect, reading line 1 below is reached only about 1.25% of the time.
- At the σ in the last row, line 1 has an 80% chance only if the true effect is twice the minimum effect.
- At the same σ, a true effect of zero reaches line 2 in about 60% of cases.
- All these figures concern the nominal interval only. They are not the chance of a permitted conclusion, which the sensitivity calculation limits much more strongly.

**Likely dilution of Q2.** In the pilot, prefix 0.001 had 0.01 as the best rate in 28 of 32 roots at epoch 6 and 31 of 32 at epoch 10. The two predictors may therefore agree in half of the cells. If the contrast is zero there, the other half needs a mean of 0.0571 for the overall mean to reach the minimum effect. The result per prefix is printed beside the primary contrast.

**Sample size**
- The expected size of both effects is OPEN.
- The pilot switch share was 37 of 64 = 57.8%, with a 95% Wilson interval of 45.6% to 69.1%. It shows that rankings change, not how much loss a rule saves.
- The sample sizes stay 192 and 128 whatever σ development shows. If σ exceeds the table values, the report says that the study is imprecise.

**Reading rule for each primary contrast.** The first matching line applies. The rule is read twice: on the nominal interval, printed as "nominal, descriptive", and on the sensitivity interval defined below. **Only the line reached by the sensitivity interval may be stated as a conclusion.**
1. Lower bound above the minimum effect: a benefit of at least the size of interest.
2. Whole interval inside ± the minimum effect: no effect of the size of interest, with the sign reported.
3. Lower bound above 0: a benefit, but its relevant size is not established.
4. Upper bound below 0: an adverse result.
5. Otherwise: inconclusive.

If the sensitivity interval reaches only line 5, the contrast is reported descriptively: observed mean, nominal interval and failure counts, without a claim of benefit, equivalence or harm.

**Sensitivity calculation for differential failures [S].** It is fixed before any validation computation and changes neither the primary scores nor the nominal intervals.
- **Notation.** D = L_R − L_P. P is the terminal predictor in Q2 and Kev in Q1. R is the immediate predictor in Q2 and the tuned static schedule in Q1. n is the number of planned roots, 192 or 128, with empty roots included.
- **Differential failure.** Exactly one of the two selected branches fails. k− counts the roots where only P fails, and k+ those where only R fails. If both fail, D = 0.
- **Size.** A failed branch scores 20. A branch without failure has a loss from 0 to below 20. One differential failure therefore moves D by at most 20 in either direction.
- **Part without differential failures.** D° equals D, but is 0 on roots with a differential failure. [L°, H°] is the 98.75% percentile bootstrap interval of the mean of D°, from the same resamples (0.625% in each tail).
- **Bound on the failure probability.** U(k, n) is the exact one-sided 99.375% upper bound. It solves Σ_{j=0..k} C(n, j) U^j (1 − U)^(n−j) = 0.00625. With no failure seen, U(0, n) = 1 − 0.00625^(1/n). **For k ≥ n − 1, U(k, n) = 1.**
- **Sensitivity interval.**
  - Lower end: S_low = L° − 20 · U(k−, n).
  - Upper end: S_high = H° + 20 · U(k+, n).

**Why this covers failures not seen.** The true mean of D is the mean of D°, plus a term between 0 and 20 · P(only R fails), minus a term between 0 and 20 · P(only P fails). U bounds both probabilities even when k = 0. Each side spends 0.625% on the bootstrap and 0.625% on U, together 1.25% as in the nominal interval. The bootstrap part remains approximate.

**Why one pooled binomial bound is valid when strata differ.** The roots are independent, but the failure probability may differ between strata. The count K of differential failures is then a sum of independent, not identically distributed indicators with mean probability p̄ over the n planned roots.
- Hoeffding (1956) shows for such a sum that P(K ≤ k) ≤ P(Bin(n, p̄) ≤ k) whenever k ≤ n·p̄ − 1.
- Suppose p̄ > U(k, n) for the observed k ≤ n − 2. Then k ≤ n·U(k, n) − 1 ≤ n·p̄ − 1, so the inequality applies, and P(K ≤ k) ≤ P(Bin(n, U) ≤ k) = 0.00625. The error probability is therefore at most 0.625%.
- The condition k ≤ n·U(k, n) − 1 was computed for every k from 0 to n − 2. The smallest slack n·U − 1 − k is 0.883 for n = 128 and for n = 192. At k = n − 1 the condition fails, which is why U is set to 1 there.
- Equal weights of the strata make p̄ the probability that enters the primary mean. They are not the reason for the coverage.

**Incomplete parts.** This calculation needs the outcome of every planned root. If a root of a part is missing, its sensitivity interval and its decision line are **unavailable**. No value is assumed for the missing root, and n is not lowered to the available number.

**Worked example.** The differences are invented to show the arithmetic. They are not results. No failure is seen and every root has the same difference, so L° = H°.

| | Q2, n = 192 | Q1, n = 128 |
|---|---:|---:|
| U(0, n) | 0.026087 | 0.038874 |
| Allowance 20 · U(0, n) | 0.5217 | 0.7775 |
| Assumed difference on every root | +0.040 | +0.020 |
| Nominal interval | [0.040, 0.040] | [0.020, 0.020] |
| Nominal line | 1 | 1 |
| Sensitivity interval | [−0.4817, 0.5617] | [−0.7575, 0.7975] |
| Line that may be stated | 5, descriptive | 5, descriptive |
| L° needed for line 1 with k− = 0 | above 0.5503 | above 0.7870 |

The Q1 column is the case named by Science: +0.020 except for a −19 event with probability 0.002 has a true mean of −0.01804. The nominal interval misses that value and the sensitivity interval contains it.

**When a conclusion may be stated**
- **Benefit of the size of interest:** S_low is above the minimum effect.
- **Benefit of unestablished size:** S_low is above 0.
- **Equivalence:** S_low is above minus the minimum effect and S_high is below the minimum effect. At these sample sizes this cannot happen, because the allowance alone exceeds both minimum effects even with no failure seen.
- **Consequence:** unless an effect is very large, both primary contrasts will be reported descriptively.

**Raw and failure-assigned endpoints are reported apart**
- *Failure-assigned:* the primary score, with 20 for a failed branch.
- *Raw:* the measured losses at the last epoch, and their contrast on the roots where both selected branches finished without failure, with the number of those roots. This contrast is conditional on survival and descriptive.
- Finite losses of failed branches are listed with epoch and trigger and enter neither mean.

The intervals treat the fitted rules as fixed. They do not include uncertainty from drawing other development roots.

## 6. Comparators of Q1

| Policy | Definition | Arm |
|---|---|---|
| Always immediate | never calls | N |
| First checkpoint | calls after epoch 3 | C3 |
| Random call | one call, uniform over 3, 6, 9 | exact mean of C3, C6, C9 |
| **Tuned static (primary)** | for each prefix rate, the arm among N, C3, C6, C9 with the lowest mean capped loss on D3 | fixed before H1 |
| Kev trigger | §3 | the arm it selects |

- The static schedule is tuned per prefix rate because the trigger also knows the prefix rate. A schedule without that knowledge would be too weak a control. A single schedule for both prefixes is reported as secondary.
- All four arms run on every root and share the path up to their call. Each policy outcome is therefore observed, not modelled.
- Ties in tuning go to the earlier entry in the order N, C3, C6, C9.

## 7. Cost

**Rate from the pilot.** 0.241779555 GPU-h over 64 × 20 = 1,280 epoch units gives **0.000188890 GPU-h, or 0.680 s, per unit**. This is the whole-lease charge.

**Units per root**
- Fork ending at epoch 10: c + 3(10 − c) = 24, 20, 16 for c = 3, 5, 7. Mean 20.
- Fork ending at epoch 12: c + 3(12 − c) = 30, 24, 18 for c = 3, 6, 9. Mean 24.
- Four arms: 12 + 9 + 6 + 3 = 30.

| Part | Roots × units | Units | GPU-h | CPU-h at one busy core |
|---|---|---:|---:|---:|
| Engineering [S] | 2 roots × 120, listed below | 240 | 0.0453 | in the 0.30 line |
| D1 | 144 × 20 | 2,880 | 0.5440 | 0.5440 |
| D2 | 144 × 24 | 3,456 | 0.6528 | 0.6528 |
| D3 | 96 × 30 | 2,880 | 0.5440 | 0.5440 |
| H2 | 192 × 20 | 3,840 | 0.7253 | 0.7253 |
| H1 | 128 × 30 | 3,840 | 0.7253 | 0.7253 |
| Card held during fits and two publications, at most 900 s [S] | | | 0.2500 | in the 0.30 line |
| Non-run CPU allowance [S] | | | – | 0.3000 |
| E4 tests before the lease, at most [S] | | | – | 0.1500 |
| **Total** | | **17,136** | **3.4868** | **3.6415** |
| **Cap** | | | **5.5** | **4.0** |

### One CPU allowance
The pilot's CPU use is not in the supplied sources, so the real figure is OPEN. All CPU rules use the same allowance.

| Element | Value | Reason |
|---|---:|---|
| Ceiling | 3.90 CPU-h [S] | leaves 0.10 under the cap for measurement and closing error |
| Held for close, scoring and recomputation | 0.10 CPU-h [S] | the runner itself stops at 3.80 |
| Planned for start, engineering, fits and publications | 0.20 CPU-h [S] | engineering is about 0.05 at one busy core |
| E4 tests and qualification before the lease | at most 0.15 CPU-h = 540 CPU-s [S] | they use synthetic data of at most 256 training and 64 validation images [S] |
| Left for D1, D2, D3, H2 and H1 | at least 3.45 CPU-h | 3.90 − 0.10 − 0.20 − 0.15 |
| Margin on held-out cost | 1.10 [S] | allows a 10% rise after development |

- **Remaining allowance** = 3.90 − 0.10 − all CPU-h charged so far, the E4 tests before the lease included.
- **H2 gate:** remaining allowance ≥ 1.10 × 7,680 units × the CPU rate observed in D1–D3.
- **Highest rate that passes the H2 gate,** if the test allowance is used in full: 3.45 × 3600 / (9,216 + 8,448) = **0.703 CPU-s per unit**. Here 9,216 is the development units and 8,448 is 1.10 × 7,680.
- **Start gate [S]:** development starts only if the engineering rate is at most **0.98 × 3600 × (3.80 − C − N) / 17,664 CPU-s per unit**, and never above 0.700.
  - C is every CPU-h charged so far, tests and engineering included. N is the unused part of the 0.20 CPU-h for start, engineering, fits and publications.
  - With the test allowance used in full and N + C = 0.35, the gate is 0.689. One busy core at the pilot's pace needs 0.680.
  - The factor 0.98 lets the rate rise by 2.0% before the H2 gate would fail.
- The engineering size is set here. It has one root per prefix and compares a restored with an uninterrupted trace at **every planned checkpoint** [S]:

  | Part, per root | Units |
  |---|---:|
  | Forks at 3, 5 and 7 to epoch 10, three actions each, restored from disk | 24 + 20 + 16 = 60 |
  | From the live state at 3, 5 and 7: action 0.05, then 0.01 to epoch 10, compared with the restored branch | 7 + 5 + 3 = 15 |
  | Four arms to epoch 12, call arms restored from memory at 3, 6 and 9 | 30 |
  | Arm N again from the disk checkpoints at 3 (epochs 4–12), 6 (epochs 7–9) and 9 (epochs 10–12), compared with the live arm N | 9 + 3 + 3 = 15 |
  | **Total** | **120** |

- Each comparison requires identical pre-action state, batch orders, counters, tensor bytes and loss traces. The repeated prefix epochs of a root must also be identical.
- No predictor exists yet at that point, so the engineering roots use the fixed actions a_I = 0.001 and a_T = 0.05 and call after epochs 3, 6 and 9 [S].
- **Units are counted as run, not as planned.** Every epoch that starts is one unit in the ledger, including failed, interrupted and repeated epochs. The report gives planned and actual units side by side.
- The engineering rate is measured from the first engineering epoch to the close of the last engineering root. It is the CPU time of that interval (including any interrupted attempt) divided by the engineering epochs actually completed, which is conservative if an epoch repeats, while the ledger still counts every started epoch as one unit. Program start is charged to the 0.20.

The table assumes that the test allowance of 0.15 CPU-h is used in full.

| CPU-s per unit | Remaining before H2 | Required | H2 gate | Full run with all allowances |
|---:|---:|---:|---|---:|
| 0.680 (one busy core) | 1.709 | 1.596 | passes | 3.641 |
| 0.689 (start gate) | 1.686 | 1.617 | passes | 3.684 |
| 0.703 (limit) | 1.650 | 1.650 | passes | 3.749 |
| 0.704 (above the limit) | 1.648 | 1.652 | fails | not reached |

If the start gate fails, the stage ends after the engineering units, 240 as planned, and before any E4 root. The rate can still rise by more than the gate allows during development, so the risk of ending there is reduced but not removed.

**Balances before the first charge,** as given by the Coordinator on 23 December 2026

| Budget | GPU-h | CPU-h | Used |
|---|---:|---:|---|
| E4 | 5.5 | 4.0 | nothing |
| Row E1 to E6 together | 100 | 100 | about 0.1 CPU-h by E1, nothing else |

**Accounting rule [S]**
- **E4 cap.** The 4.0 CPU-h cover all work that exists only because of E4: its tests and qualification before the lease, and everything from lease acquisition to the end of scoring and recomputation.
- **E4 tests before the lease.** These are all runs of the test file of E4, the synthetic run through the real command line, the kill tests under the deployed wrapper and verifier, and the restoration gate on CPU. Repeated and failed runs count. They are charged to the 4.0 CPU-h **and** to the row E1 to E6.
  - Together they may use 0.15 CPU-h. The runner of the tests enforces this. If it is used up before all of them have passed, the stage does not start and returns to the Coordinator.
- **Merge check of the repository.** The matched full suite runs for every change of the code base and is not specific to E4. Its measured CPU time is posted to the row E1 to E6 and reported on its own line.
- Before each of these runs, the Coordinator reserves its expected cost.
- **Two balances.** Every E4 charge is also posted to the row. A charge is refused if either balance does not cover it.
- **Binding.** The PLAN entry records both balances and this rule before the first charge. Without that entry nothing starts, tests included.

**Cumulative enforcement through scoring [S]**
- One ledger adds up all attempts, failed starts, continuations, scoring and recomputation. It stays open after the lease is released.
- Scoring and recomputation are charged to the held 0.10 CPU-h on whichever host they run. Each starts only if the balance covers its reservation.
- A process that would take the total above 3.90 CPU-h is stopped. Its partial output is not used, and the result is reported as not scored.

**CPU admission.** Work that needs no GPU, meaning the suites, the synthetic run, the restoration gate on CPU, scoring and recomputation, uses the CPU admission rule wherever it is eligible and holds no GPU lease.

### One GPU clock
- **One cumulative clock** runs from lease acquisition to release. It includes staging, failed starts, waiting and any continuation. It never restarts.
- The runner stops at 18,000 s and the watchdog at 18,030 s [S]. The latter is 5.0083 GPU-h, which leaves 0.4917 under the cap for closing the lease.
- **GPU part of the H2 gate:** 18,000 s minus the time used must cover 1.10 × 7,680 units at the observed development rate, plus the unused part of the 900 s. At the pilot rate, 1.10 × 7,680 units need 5,745 s.
- Before staging time, the gate passes up to about 0.955 s per unit, which is 1.40 times the pilot rate.

If either part of the H2 gate fails, the stage stops with nothing held-out exposed. The sample is not reduced. The runner applies both gates automatically from the resource ledger.

**Difference from the runbook figures**
- The runbook gives about 2.0 GPU-h for Q2. Three forks on every root would cost 192 × 52 units = 1.89 GPU-h. This request uses one fork per root, which leaves **64 held-out roots per checkpoint**. It keeps one decision per independent root and leaves room under the CPU cap.
- The runbook gives about 2.5 GPU-h for Q1. Sharing paths between arms lowers this to 0.73.
- D1 is reduced from 192 to 144 roots to make the CPU rules consistent. The held-out sizes are unchanged.

**Other limits**
- Host TASL-7, one RTX 4090, one lease, one visible device that matches the lease.
- The pilot limits stay: 4 locked CPUs, 8 GiB host RAM, 2 GiB GPU memory, single-threaded BLAS and zero paid calls.
- Free storage at admission: at least 12 GiB [S]. Scaling the pilot's 181.75 MB per 64 roots gives about 3.3 GB if each arm root is counted as three pilot roots.
- **D.3c refusal, kept from the pilot.** PLAN is frozen first. E4 admission is then refused if D.3c has **either** an ACCEPT **or** a PLAN row under the pilot's rule. One of the two is enough. The check uses the current records and the pilot's evidence and freshness checks. Stale, missing or unreadable evidence also means refusal.
- The PLAN freeze applies for the whole lease. A D.3c pair that becomes ready after admission could now wait up to 18,030 s, not 1,830 s as in the pilot. The current D.3c state is OPEN and is checked at admission.

## 8. Failures, stops and reporting

**Divergence**
- It is a scientific outcome under the seven v1.1 triggers. A held-out branch that fails scores 20 from the failing epoch onward, and its raw finite losses are kept.
- For accuracy, a failed branch scores 10%, the chance level for ten classes [S].
- A held-out root that fails before its first decision is **empty**. It stays in the sample with difference 0, because no choice was possible. A second result on eligible roots only is reported.
- A prefix failure is closed at once: the runner writes and syncs the final record of the root before any other root starts, sealed under §4 if the root is held out. The root then counts as **completed and empty**. It is not an interruption and is never restarted or replaced.
- In D3 and H1, an arm whose call point is never reached takes the outcome of N.
- The pilot had 0 failures in 64 roots. The one-sided 95% upper bound on the share of roots with a failure is still 4.6%.

**Reservation and claim, for development and held-out roots**
- Each root has one reservation in the published roster and one durable claim, written and synced before its first epoch.
- **Exposure** starts with a durable exposure record. The runner writes it **before** the first branch epoch in D1, D2 and H2, and in D3 and H1 **before** recording the epoch-3 decision and before epoch 4.
  - The record holds the root, set, slot, attempt number, claim digest, seeds, path, state fingerprint, fingerprints of the remaining epoch orders, and the units and charges so far.
  - It is entered in the hash-chained ledger of the root and then in the ledger of the run. The epoch may start only after both are synced and read back.
  - From that moment the root is exposed, even if a kill comes before the first training step or the first output.
- **Proof of no exposure.** Absence of output is not proof. All of the following must hold, and the wrapper records them:
  1. the runner process has ended and no longer holds the GPU;
  2. both ledgers are readable, their chains verify and they agree;
  3. the last entry of the root is a phase before exposure;
  4. its directory holds no exposure record, no partly written one, and no file of a branch or governed epoch.
- If any point fails or is unclear, the root counts as exposed.
- After exposure there is **no retry, resume or replacement**. An interrupted root is missing.

**Completion: the final receipt [S].** A root is complete only through its final receipt. Neither a valid root record nor the presence of files is enough.
- The runner writes the final receipt as the last act of a root, after every trace of every required arm has been synced and read back. It is synced and then entered in both ledgers.
- **It covers:**
  - root, set, slot, claim digest, attempt number, seeds, path, and the digest of the checkpoint that the branches started from;
  - every required arm by name, with its first and last epoch, the number of epoch records, and the digests of its trace in clear and as stored;
  - the units charged.
- **Required arms:** the three actions in D1, D2 and H2; the arms N, C3, C6 and C9 in D3 and H1, where an arm whose call point is not reached refers to N by digest.
- **Scientific failure is the only exception.** An arm that fails under one of the seven triggers is entered as FAILED, with trigger, epoch and the digest of its records up to that epoch. A prefix failure has a receipt of the kind EMPTY, and this receipt is the final record of a prefix failure named above. Any other gap leaves the root without a receipt.
- **Checked at use.** `verify_complete_root` recomputes all digests, opens sealed records after the seal is opened and compares the contents with the digests in clear, and checks arms, epoch numbers and counts. For held-out roots, the part before the opening checks the stored digests only.
- **Only verified roots are used.** The development fits, the scoring script and the independent recomputation all take their roots from this check. The recomputation has its own implementation of it.
- An exposed root without a valid receipt, or with a missing, extra or damaged arm, is **missing**. The rules for missing roots apply, and it is never run again. Its remaining records are kept and listed.

**Continuation is a rule, not a decision [S].** After an interruption, the wrapper computes the next step from the ledger alone. It has no access to outcomes and records its inputs and result before acting.
1. **Continuation is mandatory** if all of these hold: the same lease is still held, the code, input, design-digest and (once published) freeze-bundle and H2-lock digests match, the remaining CPU and GPU allowances cover the remaining development units at 1.00, the remaining held-out units at 1.10 and any unused part of the non-run CPU (0.20 CPU-h) and GPU (900 s) allowances for phases not yet finished, and no STOP below applies.
2. **Otherwise it is forbidden**, and the terminal record is written.
3. A root interrupted before exposure, **with the proof of no exposure above**, must restart once from its beginning in fresh storage. The rule is the same for every set, prefix and checkpoint.
   - The restart uses the same root ID, slot, claim, seeds and path. Its initial state, epoch orders and every prefix state that the first attempt recorded must have the same fingerprints. A mismatch is a STOP.
   - The units and charges of the first attempt are reconciled in the ledger before the second starts. Both records are kept.
   - Without the proof the replay is refused and the root is missing. A second interruption before exposure also makes it missing.
4. An H2 root with a valid claim, checkpoint and recommendation, and with the proof of no exposure above, is **prepared**, not interrupted. A root with an exposure record is never prepared, even if it has no branch output. On continuation, prepared roots keep their claim, checkpoint and recommendation. Once the lock is published, they run their branches in slot order after the checkpoint digest is verified. A digest mismatch is a STOP.
5. The restarted root runs first, then unclaimed roots in slot order. A restarted root keeps its original claim.
6. The rate in rule 1 is the one observed in D1–D3, before D3 ends over all units run so far, or before the first unit completes the pilot rate of §7. The remaining units of a prepared root are its branch units only.
7. A manual stop is allowed only for safety or loss of the host. Its reason is published before the seal is opened.

**Missing roots**
- **Development:** a fit uses the complete eligible roots. Each fit has its own minimum [S]:
  - **D1 and D2 predictors and the prefix-only rule:** at least 18 roots per prefix at each checkpoint, the pilot minimum. An L2 pair needs this at both of its fitting checkpoints.
  - **Trigger:** each of the three regressions, at 3, 6 and 9, needs at least 36 of 48 roots per prefix that are eligible at that checkpoint (§3).
  - **Static schedule:** at least 36 of 48 complete roots per prefix that are not empty.
  - If one minimum is missed, the stage stops before the freeze. No regression is dropped or replaced by a default.
- **Held-out:** a primary result has a sensitivity interval and a decision line only if every planned root of that part is complete or empty, every stratum of that part has at least one complete eligible root, **and** there is no breach under §4. If any root is missing, the report gives for that part the observed mean and nominal interval on the available roots, marked **incomplete and descriptive**, and the planned, available, empty and missing counts per stratum. Sensitivity interval and decision line are printed as "unavailable" (§5). The empty-stratum rule below also applies. Completeness is judged separately for Q2 and Q1.
- **Stratum without observation:** a cell or prefix with no complete eligible root, because all are empty or missing, is reported as "unavailable, n = 0" with its planned, empty and missing counts. Every contrast that weights this stratum is then also unavailable. Its weight is not moved to other strata and no value is filled in. The remaining strata are listed one by one as descriptive.

**STOP on any of:**
- a mismatch of state, order, restored checkpoint, input, code or bundle digest;
- access to `test_batch`;
- an exhausted reserve ID block;
- a missing publication receipt after the 900 s allowance;
- a held-out branch epoch or governed epoch before its recommendation is recorded;
- a branch epoch or governed epoch without a synced exposure record;
- a validation computation without the receipt of the design and prediction digest;
- a held-out outcome written in clear;
- a predictor design rank below 9, or too few eligible roots for a fit;
- unclear GPU identity;
- a time, CPU or memory limit.

There is no stop for benefit, harm or futility, and no interim look.

**Reported in every case**
- planned, skipped, claimed, prepared, complete, empty, interrupted, missing and unstarted roots per cell;
- all divergences by trigger, listed per policy, and the number of capped development targets;
- both primary contrasts with the nominal interval, the sensitivity interval, k−, k+, U and the matching line for each interval;
- raw and failure-assigned endpoints in separate tables (§5);
- the number of roots in each trigger regression, per checkpoint and prefix;
- planned and actual engineering units;
- every secondary contrast listed in §1;
- all frozen coefficients and choices;
- how often a_I equals a_T, and how often Kev equals the static schedule;
- every continuation record, session record and breach;
- the reconciled GPU-h and CPU-h, with the E4 tests and the matched full suite on lines of their own.

A null, adverse, inconclusive or incomplete result is published in the same form and place as a positive one.

**Verification.** The Coordinator recomputes every reported field from raw traces with a script that does not import the E4 module. Writer starts after the Science result verdict.

## 9. New code and tests

The pilot file stays unchanged. New code goes into `r1/c3/sgd_dl_e4.py`, with tests in `r1/tests/test_sgd_dl_e4.py`. The pilot constants fix 64 roots, checkpoint 5 and last epoch 10, so its planning, root execution and summary functions cannot serve E4 as they are.

**Reused after a check of their bodies:** `require`, `sha`, `encode`, `seed`, `scientific_epoch`, `check_leadingones_ledger`, `_gpu_peak_bytes`, `_restore_module`.

**Not reused,** because they are tied to the pilot layout: `seeds` and `epoch_order_fingerprints` (exactly ten epoch orders), `verify_suffix_orders` (called there for the five-epoch suffix), `restore_pilot` (checkpoint at epoch 5 only) and `execute_root`.

| New function | Purpose |
|---|---|
| `plan_e4_roots` | roster, allocation by slot, seeds, both-width collision check, next-ID rule |
| `estimate_e4_cost` | units and cost per part, cap checks |
| `remaining_allowance`, `check_gate` | one CPU and one GPU allowance; start gate and H2 gate |
| `claim_root` | one durable, exclusive claim per root |
| `seeds_e4`, `verify_orders_e4` | 10 or 12 epoch orders, path values and their fingerprints |
| `require_design_receipt` | gate before the validation images are opened |
| `record_exposure`, `prove_no_exposure` | durable exposure record; the four-point proof of §8 |
| `close_empty_root` | final record of a prefix failure |
| `failure_allowance` | U(k, n) and the sensitivity interval of §5 |
| `write_final_receipt`, `verify_complete_root` | completion of a root; the check before every use |
| `next_step` | mandatory or forbidden continuation, from the ledger only |
| `run_prefix` | train to checkpoint c on a given path, then stop |
| `restore_e4` | restore at any planned checkpoint, from disk or memory, and verify the fingerprint |
| `run_fork_branches` | three actions to last epoch 10 or 12 |
| `run_timing_arms` | arms N, C3, C6, C9 with decisions recorded first |
| `build_inputs` | p and z from epochs up to c only |
| `cap_development_target` | cap at ln 10, development only |
| `fit_standardizer`, `apply_standardizer` | development constants, frozen use |
| `fit_predictor_pair`, `recommend` | both predictors through one code path |
| `fit_prefix_rule`, `fit_transfer_pairs` | prefix-only rule and L2 pairs |
| `fit_kev_trigger`, `kev_decide` | backward induction and online decision |
| `tune_static_schedule` | best arm per prefix on D3, and one for both |
| `write_freeze`, `require_freeze_receipt` | bundle digest and gate |
| `lock_predictions`, `append_decision` | H2 lock and H1 hash chain |
| `seal_record`, `open_sealed` | encryption by the runner; opening after the terminal record |
| `write_terminal_record` | end of both held-out parts |
| `score_e4`, `bootstrap_roots` | endpoints, failure scores, intervals |
| `summarize_e4`, `main` | report from raw traces, phase control |

The launch wrapper and verifier need the new phases, claims, limits, root layouts, continuation rule and session record.

**Tests that must pass first.** Each has a valid control that must pass and a broken control that must fail. Expected values come from this request, not from the code.

| Test | Broken control |
|---|---|
| Allocation is exactly as in §2, also after skipped IDs | one root moved to another cell |
| All seed values are disjoint at both widths | one pilot seed inserted into H2 |
| A collision moves the slot to the next reserve ID, the same way on every run | a low-32 match that is ignored |
| Inputs ignore epochs after c | a builder that reads epoch c+1 |
| Held-out values never change the standardiser | a standardiser refitted on H2 |
| Both predictors have identical rows, columns and rank | one extra column in one predictor |
| Known coefficients are recovered on synthetic data | immediate and terminal targets swapped |
| A failed development branch enters as ln 10; a held-out one scores 20 | 20 used in the fit; cap used in scoring |
| L2 excludes the target checkpoint | one target row left in the fit |
| Changing any H2 or H1 outcome leaves the bundle, H2 recommendations and roster byte-identical | a fit that reads one H2 row |
| No branch runs without the freeze receipt and lock | receipt with a wrong digest |
| Each H1 decision precedes its epoch | a decision written after the epoch |
| Trigger matches a small case solved by hand and uses the D2 constants | induction run forward; D3 constants used |
| Never more than one call | a trigger that calls twice |
| If a_I = a_T, the call arm equals the no-call path | a changed epoch order in one arm |
| Shared-path arms equal full 12-epoch runs from the start | optimiser state not restored |
| Failure scores, empty roots and unreached calls follow §8 | a failed branch dropped |
| Contrast signs match §1 | sign reversed |
| Bootstrap resamples roots within strata | branches resampled as independent rows |
| Gates match §7 with 0.15 CPU-h of tests charged: H2 gate passes at 0.703 and fails at 0.704, start gate passes at 0.689 and fails at 0.690 | gate computed from the 4.0 cap; test charges left out |
| The test runner stops at 0.15 CPU-h, repeated runs included | a counter that restarts with each run |
| The clock is cumulative across a continuation | a clock that restarts |
| `next_step` is unchanged when any outcome changes, and continues whenever §8 requires it | a rule that reads a sealed file or asks a person |
| A second claim, or a retry after exposure, is refused | a claim file deleted between attempts |
| No held-out outcome appears in clear in files, logs or errors, also after a kill | one loss printed to the log |
| Sealed records cannot be opened without the key and open correctly with it | records written unencrypted |
| A missing session record gives the label in §4 | a report that stays confirmatory |
| Kills during prefix, branch, record writing and between roots classify correctly | a truncated root record |
| `kill_before_exposure_record`: the root restarts once, or stays prepared in H2 after its recommendation | a wrapper that marks it missing |
| `kill_during_exposure_record`: a partial record or disagreeing ledgers count as exposed, and the replay is refused | a partial record ignored |
| `kill_after_exposure_before_first_step`: the root is exposed and missing | a classifier that looks for branch output |
| `kill_after_first_step_before_first_output`: the root is exposed and missing, never prepared | the same classifier |
| `kill_at_prefix_failure`: before the final record the root restarts once; after it the root is empty and is not restarted | an empty root that is run again |
| `kill_after_root_record_before_final_receipt`, through the deployed wrapper and verifier: all branch files and a valid root record exist, the root is still missing, and neither fits nor scoring use it | completion inferred from the root record |
| `missing_or_damaged_arm`, through the deployed wrapper and verifier: one arm removed, one epoch record cut, one byte of a sealed file changed; each makes the root missing | a check that counts files only |
| An arm FAILED under a trigger, and an EMPTY root, have valid receipts and stay in the sample | a failed arm treated as damaged |
| Fits, scoring and recomputation refuse a root that is not verified | a direct read of the output folder |
| `kill_in_second_attempt`: a second kill before exposure makes the root missing, and both records remain | a third attempt; the first record overwritten |
| A restart with a changed seed, path, state or order fingerprint, or with unreconciled charges, is refused | one path rate changed |
| Kills in the H2 prefix phase, just after the lock and between two H2 branch roots leave the other roots prepared, and the continuation starts at their branches | a prepared root that restarts from epoch 1 |
| `test_batch` is refused before any read | a directory that contains it |
| Limits stop the run | a cost just above each limit |
| `h1_decision_invariance`: with the permitted history of a path fixed, changing all its later outcomes and all outcomes of other arms leaves its decisions at 3, 6 and 9 byte-identical | a trigger at 6 that reads the epoch-6 loss of arm C3 |
| D3 eligibility: with a failure of arm N in epoch 7, L_C3 = 0.9 and L_C6 = 1.0, the root enters at 3 and 6 but not at 9, with G_3 = 1.402585, G_6 = 1.302585 and V_9 = 0 | the root dropped; 20 − 1.0 formed before the cap |
| A branch that fails in epoch c+2 keeps its immediate target | both targets set to ln 10 |
| 35 eligible roots per prefix at checkpoint 9 stop the stage; 36 pass | only checkpoint 3 checked |
| The lock has 192 entries, with EMPTY and MISSING explicit | an empty slot left out |
| A stratum without observation makes its contrast unavailable | weights spread over the other strata |
| U(0, 128) = 0.038874, U(0, 192) = 0.026087, and the intervals of the example in §5 | U = 0 when no failure is seen |
| U(n − 1, n) = U(n, n) = 1, and n·U(k, n) − 1 ≥ k for every k ≤ n − 2 at n = 128 and 192 | the root search run at k = n |
| One missing root makes the sensitivity interval and the decision line of its part unavailable and leaves the other part unchanged | n lowered to the available roots |
| No validation image is opened without the design receipt | a receipt with a wrong digest |
| Seeds are 63 bits wide, and the test records whether two torch seeds with equal low 32 bits give the same order | a mask of 32 bits |
| Admission is refused with only an ACCEPT, only a PLAN row or stale evidence for D.3c | a rule that needs both |
| Scoring after release is charged to the same ledger and stopped at 3.90 CPU-h | a ledger closed at release |
| Every started epoch is counted, including interrupted and repeated ones | the planned number reported as actual |

**Before launch**
1. The affected tests and a full synthetic CPU run through the real command line pass, including one kill and one automatic continuation.
2. One matched full suite shows zero new FAILED or ERROR IDs.
3. The restoration gate of v1.1 passes on CPU with synthetic data at every planned pair of checkpoint and last epoch: (3, 10), (5, 10), (7, 10), (3, 12), (6, 12) and (9, 12). For each of the three actions, one restore from disk and one from memory equal the uninterrupted trace, sibling states stay unchanged and `test_batch` is refused.
4. The Coordinator accepts the code technically and publishes the commit and the design and prediction digest (§4).

**After the lease, before D1:** the engineering GPU run passes every comparison listed in §7 at checkpoints 3, 5, 6, 7 and 9, and passes the start gate. A first mismatch or an incomplete trace ends the stage.

A failed test is repaired in the code. A test changes only if it contradicts this request, and the reason is recorded. Code that departs from this request is not covered by the ACCEPT.

## 10. OPEN items

| Item | What settles it | When |
|---|---|---|
| SD of the paired differences, Q2 and Q1 | D1 and D3 give planning values; H2 and H1 give the result | reported, never used to change n |
| Expected effect sizes, also per prefix | H2 and H1 | result |
| Minimum effect in accuracy pp | a source or an author decision | not needed, accuracy is secondary |
| CPU-s per epoch unit | the engineering run | start gate |
| CPU-h of the E4 tests, at most 0.15, and of the matched full suite | their measured receipts | before the lease |
| Entry of the balances and the accounting rule of §7 in PLAN, with the exact CPU-h used by E1 | the Coordinator | before the first charge |
| Whether torch narrows the 63-bit seeds | the seed test; both widths are compared in any case | before the roster |
| Whether a part of v1.1 that was not quoted defines L1 or L2 differently | a text search of the bound file by the Coordinator; if so, E4 calls them "same-checkpoint" and "left-out-checkpoint" transfer and the calculation stays | before the design digest |
| Seed values, skipped IDs and roster digest | the published roster | before the lease, in the design and prediction digest |
| Whether pilot traces hold validation accuracy | reading `scientific_epoch`; if absent, E4 records it | before the tests |
| Whether `restore_e4` works at every planned checkpoint, from disk and memory. `restore_pilot` accepts epoch 5 only | the CPU gate of §9, then the engineering run | before the lease; before D1 |
| Which public-key encryption tool the bound environment offers | an environment check by Compute; without one the stage does not start | before the tests |
| The numerical MD5 pins | reading `TRAIN_MD5` in the bound pilot file | before staging |
| E4 commit and file digests | publication after the tests | before the lease |
| D.3c state | the admission record | at admission |
| Actual time for fits and publications | the lease ledger | bounded at 900 s |
| Actual engineering units | the ledger | at the start gate |

**Main remaining risks**
- **Loss of the lease.** If it is lost after the first H2 branch, any unfinished part becomes descriptive. One lease is a fixed limit of this order.
- **Predictor mismatch in Q1.** Both mismatches in §1 remain. D3 is run before the freeze, but no predictor is refitted because of it.
- **Agreement of policies.** Kev may choose the same arm as the static schedule on most roots. The contrast is then near zero by construction, and the agreement count will show it.
- **Rare divergences.** One held-out divergence scored at 20 can dominate a mean. Unseen ones are covered by the allowance in §5, which at these sample sizes is larger than both minimum effects. A very large finite loss that is not a failure is not covered by it. Divergences are therefore listed per policy beside each primary contrast.
- **Limits of the blindness proof.** Sealing and session records show that the defined channels stayed closed. They cannot exclude a reader of the runner's memory.

**Next discriminating check:** the engineering run. It measures the CPU rate and tests exact repeats before any E4 root is used.

## 11. Asked of Science

ACCEPT this stage as bound, including every choice marked [S] and the definitions in §1 and §3, or list every remaining blocker at once.

**Criterion:** Fails if a held-out outcome could influence a predictor, a rule or the sample; if the two predictors differ in inputs or capacity; if a root set overlaps another or the pilot; if the cost exceeds a cap or is not derived; if a primary contrast lacks its interval, unit or minimum effect; or if a number without a source is not marked OPEN.

The mark [S] is a separate convention of this request for design choices. An OPEN design value would leave the request unsettled, so each such number carries [S] and its reason instead.

**Stop:** One complete request. Do not split it into several stages and do not ask for further reviews.
