# Paper B readiness after T1 train/dev release

Task `local/20261206-10` · base `a951e25c430c5626786829f87417dbf76c32fe60` · desk decision draft.
The [release ledger][ledger] closes the eight-node T1 train/dev prerequisite. R1-STEP-ORDER now places
train/dev fits, selection and calibration before arms freeze, then the separate test release and one gate read.
D.3b can proceed after its own prerequisites regardless of the gate verdict. [Signed PLAN][plan] · [Runbook][runbook]

| Work | Published authority and readiness | Owner and first action | Remaining decision or dependency |
|---|---|---|---|
| A3 fit and A1/A2 rule fits | PRE-STAGE A and `R1-T1-LABELS-UNSEAL` release train/dev. R1-ARMS-DECISIONS, PRE-POOL, PRE-SELECT, PRE-A2 and the signed tails amendment fix the comparison. The T0-only A3 engineering run is accepted. `arms_freeze train-a3` and the PRE-A2 constants fitter are available. | Coordinator cards Compute. Compute binds both T0 receipts, FEAT-ONE identity, exact G.5 receipt/table and admitted suite roster. Verify the signed split, laws, `neg_inf` handling, toolchain and folds on that checkout, then fit as prescribed on train/dev. | No separate design choice for the existing procedure. A change to population, features, fit or selection goes back to the author. Fit A1/A2 together under PRE-A2 and carry their receipt, constants, and fitter bindings into the freeze. [Preregistration][prereg] · [A3 engineering record][a3] |
| A5 fit and P.4 phase 2 | Four phase-1 bases have successful reviewed seals. The combined-data and per-suite paths passed tier E. The early Ada guard matrix was accepted at 14/14; it preceded T1 and does not satisfy the final production check. R1-T1-A5-DECISIONS fixes the T1 prompt and diff boundary. | Local prepares the exact three-source metadata spec and grid. Compute, when carded, runs the bound final Ada label-free preflight on the intended code and data-spec hashes, verifies the guard after `neg_inf` integration, and measures combined token, fit and memory capacity. | Need the accepted final preflight with three receipts and both T1 publication flags true, exact environment, per-suite reporting, a costed jobs/seed/fold roster, a project-signed launch spec, and one author-signed stage note/PLAN row. Formal data build and training follow publication. [Early preflight][p4-early] · [Final preflight][p4-preflight] · [Unsigned note][p4-note] |
| Arms freeze and gate boundary | The post-freeze read amendment's rules are signed. Its final block still has pending hashes and `frozen: false`. Units 1 and 2, constants and freeze checks, are implemented and reviewed. PRE-STAGE A and §4 specify artifact and receipt bindings. | Local fills and independently checks the record and amendment pins when the primary, fold and secondary arm artifacts arrive. Compute runs the published freeze checker against the receipted inputs and sealed model files. Coordinator publishes the accepted freeze and routes the separate test release. | Await actual train/dev fits, selections, calibration, counts and exclusions, artifacts, constants, and amendment binding for units 1–2. Before test release, bind units 3–5 through the applicable amendment or CONFIRM-type row. Test and evaluation release needs later author rows naming the exact freeze. One gate read follows the separate release and required proof checks. [Preregistration][prereg] · [Signed post-freeze rules][postfreeze] |
| D.3b A3/A5 closed loop | Accepted D.3a basis and frozen rev 7 exist. R1-D3B-UNCONDITIONAL and R1-D3B-SIDECAR settle the scope, Ada same-job route and fallback accounting. The learned integration and same-job smoke spec are reviewed. | Local binds A3 predictor and A5 adapter/calibration to the unsigned draft from the freeze and confirms D.3a pairing and constants. Compute runs the exact same-job Ada smoke with matching GPU class, environment and both endpoints when the freeze is published. | Needs frozen A3/A5, an accepted real same-job smoke, exact deployment/launch pins and run ID, and the separate author-signed D.3b note. Gate verdict does not gate A3/A5. A6 remains a distinct post-pass option. [Smoke spec][d3b-smoke] · [Unsigned D.3b note][d3b-note] |

## Draft author replies

The coordinator fills the pending hashes, timings and references before offering any signature.

| Decision | A (recommended once ready) | B (hold for revision) | Impact |
|---|---|---|---|
| P.4 phase 2 / A5 | `签 P.4 phase 2 A：按独立审阅并通过 Ada 无标签预检的规格和 note，确认数据、训练网格与报告门槛 + 推 main` | `P.4 phase 2 选 B：暂缓，先修订规格与资源估算` | A covers the four reviewed bases, PRE-POOL variants and exact declared primary/fold/secondary jobs. The earlier scenario projected about 535 GPU-h with a 25% allowance. Re-estimate on the receipted roster and Ada timing before asking. B holds the A5 stage and therefore arms freeze and D.3b. [Capacity basis][p4-preflight] |
| Test and evaluation release after freeze | `签冻结后的 test/evaluation 发布 A：按审阅包绑定 arms-frozen SHA 与明确的释放范围 + 推 main` | `冻结后的 test/evaluation 发布选 B：保持封存，先修订发布包` | A admits only the exact stage and partitions named in the later review. B keeps gate and post-freeze test analyses pending. D.3b A3/A5 can advance under its own signed conditions. [Release order][prereg] |
| D.3b A3/A5 | `签 D.3b A：按审阅启动包，绑定冻结的 A3/A5、Ada 同作业 smoke 和 run ID + 推 main` | `D.3b 选 B：暂缓，先修订部署或启动绑定` | A keeps the paired D.3a instances, rev 7 caps and the signed fallback rule. The draft's proposer planning bases are 7.9 or 40.2 GPU-h plus sidecar compute; update pricing from the smoke. B holds the learned closed-loop launch. [D.3b draft][d3b-note] |

[ledger]: ../reports/T1_TRAINDEV_RELEASE_LEDGER_20261206.md
[plan]: ../PLAN.md#10-open-decisions
[runbook]: ../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[prereg]: ../authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md
[a3]: ../reports/arms_a3_20261123/A3_RUN_20261123.md
[p4-early]: ../reports/p4_p2_labelfree_20261130/RECORD.md
[p4-preflight]: ../runbooks/P4_PHASE2_LABEL_FREE_PREFLIGHT_20261130.md
[p4-note]: ../authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261130.md
[postfreeze]: ../authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[d3b-smoke]: D3B_SAME_JOB_SMOKE_SPEC_20261130.md
[d3b-note]: ../authorizations/D3B_AUTHORIZATION_DRAFT_20261130.md
