I'm recommending **Verdict: ACCEPTED** for the preparation package, but on static review only. Python was blocked here, so I couldn't run the targeted tests or regenerate the seed manifest. The verdict holds only if the coordinator's serial run shows both passing (condition C below). The review body follows.

---

**Independent Tier-E review: Paper B Local card local/20261205-04, Paper C digits E2 paired-fork preparation (R1-PAPERC-E2-FORK-A)**

Verdict: ACCEPTED
Code-Commit: d5892031942b29b5b36e84011f6f3b2b29152466
Spec-SHA256: ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026
Reviewed-Candidate: 64a448934b1715191d2194e9e09aca323a5abaa0 against published main 5306bb45f13fb8db46c8c27bf199944164a4192f; harness a3fedbbd44309b3fdf99d853ad841b9ec2c299e2

**Scope.** This covers preparation only. The Compute preflight, the Paper B window and the author's launch signature are absent by design and still required. Nothing was edited. I touched no credentials, SSH, sealed or evaluation data, and no real manager or worker.

**What I checked myself**
- **Commits.** HEAD is `64a44893`. Compared with `5306bb45`, the candidate only adds six files. `d5892031..HEAD` adds just the spec and the authorization draft; `paperC/` is byte-identical to the executable commit.
- **Hashes.** The spec file hashes to `ec2fb159…6fe95026`. The manifest file hashes to `055a64c8…48623b455e2d5d`, matching both the spec's `manifest_sha256` and the note's `seed_manifest_sha256`. Every pin I hashed on disk matches the spec's `pins`: `e2_fork.py`, `e2_fork_run.py`, `e2_aa*.py`, `e2_pilot*.py`, both registries, the decision and stage drafts, the a03 spec, `r1/c3/audit.py`, `r1/c3/features.py` and `r1/harness.py`.
- **Harness.** The local harness checkout is at `a3fedbbd`.
- **Documents read.** The card on `origin/coord/coordinator`, the PLAN row R1-PAPERC-E2-FORK-A, the decision draft (option A) and stage design §§2–3.
- **Code read.** `e2_fork.py`, `e2_fork_run.py`, `test_e2_fork.py`, the reused `e2_aa`/`e2_aa_run` paths, `e2_pilot_run.AttemptCharges` and `measure`. In the harness: `resume_campaign`, `_complete_captured_trial`, the order of the E2 snapshot and the seen-set update in `campaign.py`, and the `LocalWorker` seed handling.

**What I did not run**
- The targeted tests in `paperC/tests/test_e2_fork.py`.
- `runner.load_manifest()`, which regenerates the manifest and compares it to the frozen bytes.
- Any other Python, including the D26 collision expansion.

These are not observed results. Every D26/Paper B/D.3 collision claim and every fixture behaviour below rests on code reading, not execution.

**Findings by focus area**

1. **Eligibility and stream binding: OK.**
   - Eligible points come only from `aa.seal_eligible`: exit stage E2, no exclusion, a forecast present, and both legal actions, checked against the snapshot's provisional record. Final-budget decisions are included.
   - `run_pair` re-checks the sealed record against the snapshot binding: trial, mask, remaining runs and calls, and logged decision equal to `m_hat > 0`. The reference behaviour propensity is logged separately, with `forced_actions_count_as_behavior_support: false`.
   - Proposer keys are `d26(ident, trial, revision, rep)` with rep ∈ {120226, 120227}. Each call is checked against the manifest and against the reply's seed and `cache_prompt` telemetry. Keep and discard in the same replicate share proposer keys, train seed and split seed.

2. **Same-prefix forced action: OK.**
   - Both arms go through the harness `resume_campaign(arm=keep|discard, horizon=0)` from the same sealed snapshot.
   - The runner then requires: zero new calls or runs, inherited `worker_runs`/`llm_calls` unchanged, the first decision equal to the forced action, and the restored editable tree equal to the candidate (keep) or incumbent (discard) bytes.
   - The pair check requires an identical snapshot SHA and prefix budget.
   - I confirmed in the harness that the E2 snapshot's seen sets already contain the candidate (seen set updated at `campaign.py:1842`, hook at `:1848`). So passing `saved.seen_*` directly, rather than through the F9 path in `resume_campaign`, loses nothing.

3. **N0 continuation: OK, with one disclosure issue (F1).**
   - The suffix runs `run_real_campaign` with `ActionVersions.new_campaign()` (`default/v1`) and no keep prior, matching the spec's `continuation_keep_rule`. History can affect the proposer.

4. **Call/CPU charges and caps: OK.**
   - Every manager call, candidate run, start run and audit seed is durably reserved by `AttemptCharges.reserve` before dispatch.
   - Phase ceilings are 1,920/504 and 7,680/3,840; `TOTAL` is 9,600/4,344.
   - Arithmetic: a reference root is at most 80 calls and 21 CPU (20 candidates plus 1 start). A fork branch is at most 79 calls and 19 runs, because the E2 prefix already spent at least one of each. Audits are at most 4 × 10 × 2 per fork. So valid work cannot reach either ceiling; the ceilings are hard backstops, and reaching one raises `BudgetExhausted`, which becomes a STOP.
   - Branch termination is classified only as `candidate_run_cap` or `manager_call_cap`. Any other ending raises an error.
   - The ledger, the `llm_call` events and the charged-dispatch cursors are cross-checked.
   - Audits are reused only for identical config bytes within one replicate's ordered seed list.

5. **Seeds: OK in the code; registry gap noted (F2).**
   - New blocks: roots 54072–54095, worker seeds 56000–56047, audits 10560000–10560479, keys 60112 and 60113.
   - From the registry extension by hand: these are disjoint from a03 [54000,54060), the A/A roots 54060–54071, later development [54100,56000), Q1 prospective roots [58000,59000), digits E2 audits [10500000,10560000), Q1 prospective audits [10600000,10610000) and measurement (a)/(b), and far from all D.3 and Track S numeric ranges.
   - The code also checks D.3 historical seeds, the reserved namespaces, the Paper B blocks, the E-SYN nominal audit labels, the A/A verify range, and the D26 keys against all blocks, a03, the A/A and the D.3 campaign streams.
   - The test that moves `WORKER` into 58000–58047 serves as the collision fixture the stage design asked for. I did not see it run.
   - Instance labels overlap E-SYN's recorded labels in [50000,60000), as in the a03 and A/A precedent; those are nominal synthetic labels.

6. **Audits, joins and STOP: OK.**
   - `paired_rows` requires the exact set {2 replicates × 4 roles} with no duplicates. Each row must match seed, trial, snapshot, `p_select` and the ordered audit seeds, with 10 finite scores.
   - Before every pair, the runner verifies the reference seal and recomputes the selection.
   - Any exception writes `STOP.json` with `pooled_contrasts_suspended`, leaves `paired_readout.json` unwritten, and still seals with phase charges.
   - Selection follows `min(24,M)/(M·m_i)` as an exact rational plus its inverse, using PCG64(60112). An empty roster or a shortfall is reported without substitution.

7. **Sealed evidence: OK.** Forks read only from `sealed_reference`. The final seal covers every attempt file and is verified by exact digest coverage, reusing the accepted A/A routines.

8. **Launch pinning: OK.**
   - `run()` re-renders the spec from a clean checkout. `paper_commit` must equal HEAD, so execution must be at `d5892031` with the spec supplied from outside the checkout, as the note says.
   - `authorize()` uses only published objects:
     - the note's fields, with `approved: true` and a non-pending signer;
     - the published spec bytes equal to the supplied spec;
     - the review and preflight lines (`Verdict`, `Code-Commit`, `Spec-SHA256`; the preflight also needs `Attempt-ID`, both bounds, `Dispatch: false` and `Paper-B-Window: ACCEPTED`);
     - the preparation row, plus a launch row containing all four hashes (note, spec, review, preflight);
     - the code commit being an ancestor of the published commit;
     - every pin matching the published bytes.
   - The draft still has `approved: false` and `signed_by: pending`, as it should.

**Issues (none blocking)**
- **F1, note wording.** Continuations train suffix candidates with the replicate seed (56000+). The inherited incumbent and the forced candidate were measured with train seed = instance seed. The N0 raw keep rule therefore compares scores across training seeds. The bias is the same in both arms, so `q` stays a valid paired contrast. But the note's sentence "candidate scores and the inherited incumbent are compared on the same split" is true and incomplete. I recommend adding "but under a different training seed". The note is not one of the spec's pins, so this changes no SHA, but the edited note bytes would need re-acceptance.
- **F2, registration.** The new blocks and the repetition labels 120226/120227 exist only in code, not in `registry_e2_extension_v1.json`. Stage design §3 planned the fork audit subblocks inside [10500000,10560000); this package uses an adjacent new block. Later checkers that read only the registry won't see these uses (the same is true of the A/A roots today). I recommend registering them in the launch row or the next registry revision.
- **F3, readout.** `missing_pairs` and truncation are hard-coded to 0. That is logically sound, because any non-budget ending causes a STOP. However, termination reasons are reported only per branch, not aggregated per stratum.
- **F4, fixture gaps.** These are beyond what the card requires:
  - no fork-phase branch dispatches a candidate run;
  - no branch ends at `candidate_run_cap` after doing work;
  - no keep/discard cursor divergence is exercised;
  - no tampered `selection.json` replay test exists.
- **F5, all-or-nothing cohort.** A Paper B yield or any pair failure ends the whole cohort with no resume. This is disclosed, but Compute should size the window with it in mind.
- **F6, selection design.** With 24 roots and up to 24 forks, every eligible root is selected with probability 1; only the point within each root is random. This is the design, recorded so readers don't take it as root-level sampling.

**Condition C.** This acceptance assumes the coordinator's serial run shows `paperC/tests/test_e2_fork.py` passing in full, with `test_real_harness_arms_revision_and_manager_cap` actually running against `a3fedbbd` rather than skipping. That covers revision accounting, manager-call-cap termination, both actions and the zero-suffix pair. `load_manifest()` must also reproduce the frozen manifest bytes, which is the executable proof of the D26 and numeric collision checks. If either fails, treat this verdict as NOT ACCEPTED.
