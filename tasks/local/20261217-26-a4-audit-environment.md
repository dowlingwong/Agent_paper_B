# local/20261217-26 — P0 FIRST, together with -25 · §4A audit runs in the wrong environment; skipped trials in the pair check (tier 2)

**-23 ACCEPTED**, on main `7ca6d3a60` (affected tests 105 passed on the merged tree, D8 ok). Base of -25 and -26: that commit. **One branch tip, one matched suite for both**; if the suite of -25 has already started, stop it.

Compute ran the real worker, not the scripted one (`coord/compute` 1e1aa2733, `reports/20261217-27-a4-part2-progress.md`).

**A. Every audit fit would be refused.** `a4_audit_runner.run_audit_plan` builds `G6.harness_runner(scratch)` without `expected_worker`, so `worker_runtime` compares with an empty record and stops. The released D.3 audit (`r1/c3/d3/audit_launcher.py`, `_factory`, `_runtime`, `_cache_stager`) passes three things that §4A does not pass:

1. the expected worker: interpreter, prefix, versions, digest of the package list;
2. a data cache with a digest check before and after each run. Today `run_config` falls back to a pilot directory of the harness; if it is absent, a task could try to load data from the network;
3. one thread for each of the four `THREAD_VARS`. The released task noise was measured that way. Without it one fit used 11 to 14 CPU seconds in Compute's check, and 1,680 fits would pass the 4.3 hours.

Required: all three are explicit inputs of the audit and are taken from the pins, never from what the host happens to show. New pin fields, for example `audit_worker` (the four items), `audit_data_caches` (root and tree digest per OpenML task, the same cache that the campaigns use). Missing pins, another thread setting, another worker or another cache digest: refusal before the output directory and before the first fit. Compare `worker_versions` with `d3.route.environment.packages`; a difference is a refusal. Reuse the released functions where they fit; do not change released files. `validate_pins` accepts the new fields; the campaigns keep their own thread environment (no caps, as D.3 demands).
Test with the real `harness_runner` and a tiny node or a monkeypatched `run_config` that records its arguments: the fake runner of the earlier tests hid this defect. Planted: no `expected_worker`; wrong package digest; wrong cache digest; thread variable missing.

**B. Skipped trials.** In a real Gemma ledger 2 of 22 rows have `decision=skipped`, `worker_mode=control_plane` and no `extra.manager`. The pair check calls that `proposer_seed_missing` and would stop a sound batch. Take the seeds of the proposer requests of each trial from the sealed event record (`llm_call`, `llm_call_failed`, in order, revisions included) and compare these lists. A trial with requests but without a recorded seed is still refused. Planted: skipped trial with the same seeds in both arms passes; with different seeds stops.

Report with the new pin fields and one example, so that Compute can fill them without a question.

## Added by the Coordinator, 17 Dec 02:20 — C and D, same tip, same suite

**-25 ACCEPTED**, on main `6b3fde1d4` (tree equal to yours). If the suite for A and B is already running, stop it, add C and D, run it once.

**C. Pair check, divergence at E2.** With `verify` in one arm and `continue` in the other, the first measurement of that trial exists in both arms and `parsed_metrics` keeps it (`_run_verify` does not replace it). `action_divergence_trial` skips the comparison, so a different measurement could cause the divergence unseen. Compare the measurement fields when the divergence is at E2; not at E0 or E1, where a run may be missing. If both arms verified in a compared trial, `candidate_metrics` and `incumbent_metrics` must be equal as well. Planted: E2 divergence with equal measurement passes, with different measurement stops; both verified with different verify results stops.

**D. Selector, the second half of the cause.** The second run stopped again (`per_task_rps_calibrated.openml_breast_w`). The fit also stored the **targets** as float32 (`build_rows`, `torch.tensor(r["soft"], dtype=torch.float32)`); your fix covers the predictions only. I checked all 27 fits, relative differences only, no score seen: with float32 targets every metric of every fit agrees exactly (maximum 0.0); with float64 targets the maximum is 2.6e-8. Fix: in `_verify_heldout_metrics` only, take the stored targets as float32, as the fit did. Tolerance unchanged. The ranking keeps its own targets. Test: a synthetic fit written with the code path of `kev_fold_fit.py` (float32 logits, softmax, float32 targets) on at least 200 rows per task must agree to 1e-12; the planted 1e-6 change is still refused; the nine fixtures stay byte-identical.
