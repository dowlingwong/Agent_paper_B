# D.3b closed-loop launch authorization

Proposed run `d3b-prod-20261208-a` on Ada, followed by terminal audits on
deepthought. Author signature and coordinator publication are required
before reservation or launch. The package binds the accepted launch review,
the accepted smoke and the production deployment digest. Its capacity
estimate uses D.3a measurements on Ada. The launch uses the exact paper
commit below, including when publication advances `main`.

```text
approved: true
signed_by: author
label: EVIDENCE
phase: d3b_closed_loop
run_id: d3b-prod-20261208-a
predeclaration: docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
analysis_sha256: e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
analysis_tests_sha256: 704b599d17fa7241e75324f4a179cf09aae5ec280fcdda4f39dc7746c43f5229
constants_file_sha256: 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93
harness_commit: 9bb416805175149eb87b71f28d77530572aa4bce
paper_commit: ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
review_path: docs/r1/reviews/D3B_LAUNCH_COMMIT_REVIEW_2_20261208.md
review_sha256: 8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05
arms_frozen: docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md
arms_frozen_record_sha256: 4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178
a3_model_calibration_sha256s: 0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3 dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8
a5_adapter_head_calibration_sha256s: 6783cfd2d77b6d54ff75b12878799ae1d9c7afbffd9452306e3fa0304057b8e8 df9271c83c0966e87a28e150c7604a0ab41e7a62e16d12eabdc570661690645f 51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551
a6_entered: false
d3a_run_id: d3a-prod-20261128-a
d3a_sealed_table_analysis_sha256s: 85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0 e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3
deployment_manifest_sha256: 22e20cc9a646648827da65a1a9728c3709cee3dc6da4bfc89c538333d0c6bc10
sidecar_decision: R1-D3B-SIDECAR
sidecar_route: ada_direct_p4_venv_same_job
a3_environment_reproduction_sha256: 7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc
campaign_environment_receipt: docs/r1/reports/d3b_env_receipt_launcher_20261208/campaign-environment-receipt.json
campaign_environment_receipt_sha256: 7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533
same_job_smoke_receipt: docs/r1/reports/d3b_smoke_20261208/captures/d3b-smoke-eng-20261208c/receipt.json
same_job_smoke_receipt_sha256: 3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac
```

## Campaigns, audits and outcome

Run A3 and A5 under R1-D3B-UNCONDITIONAL. Use `digits_mlp`,
`openml_breast_w`, `openml_climate`, `openml_credit_approval`,
`openml_ionosphere`, `openml_sonar` and `tabular_mlp`. Each arm runs
all 126 D.3a instances (seeds 6201–6218 per node, repetition 0), in
14 node-by-arm chunks for 252 campaigns. Pair starts, train and split seeds,
the D26 proposer stream and audit seeds with D.3a. Use each instance ID as
its harness campaign ID and keep separate output roots by stage and arm.
A6 is excluded. The offline gate has its own authorization.

Use `append_only_summary`, W = 20 charged worker runs including verifies,
and 80 manager LLM calls per campaign. Both arms use A2's rule layer,
screen, threshold and knowledge-gradient verification with the frozen
A1/A2 constants on all seven nodes. A3 uses the frozen LightGBM prior.
A5 uses the frozen Kev-4B pooled checkpoint and temperature. Verification
uses two runs, the `vary` split and seed
`20000 + 10 * budget_index + pair_index` (indexes 1–80, pair indices 0–1).

On deepthought CPUs, audit each final and starting incumbent on the same
ten fresh seeds `6700 + 10 * (instance_seed - 6201) + k` for `k=1..10`.
Apply frozen rev 7 §7.2's harness and environment checks and its limit
of 16 audit workers with at least 10 of 40 cores left free. Apply §7.1's
audit cache and zero-gain rule for an unchanged incumbent. `Y` is the
paired mean final-versus-start audit gain, oriented as the C3 audit
orients it and divided by the node's frozen noise scale. Seal complete paired
`r1_d3_outcome/v2` rows, then run the frozen analysis once. Reproduce the
original D.3a analysis family exactly. Report the five two-sided Holm
contrasts at α = 0.05 (A3−A2, A5−A2, A3−A0, A5−A0 and A5−A3), with
the frozen paired intervals and reading rules. Report rev 7 §7.5's
secondary outcomes as descriptive.

**After the campaigns.** The terminal-audit launcher at the paper commit
serves D.3a only. This signature also authorizes the D.3b terminal audit
on deepthought, the G7 assembly and the single frozen analysis run as
specified above. Use a separate audit checkout. After independent tier-E
acceptance, the coordinator publishes an `R1-D3B-TERMINAL-AUDIT` row in
PLAN §10 binding the audit commit and review digest under this signature.
Any design change, including changes to the audit seeds, σ_node, outcome
schema, frozen analysis or tests, or Holm family, returns to the author.

Use the following columns for the required reporting table. Include
arm rows for A0, A2, A3 and A5 and the paired gain contrasts with their
intervals. Use the sealed D.3a rows for A0 and A2 and state the campaign
denominators and aggregation units.

| Arm or paired contrast | Audited final gain or paired difference with interval | Charged worker runs | LLM calls | Prompt tokens | Completion tokens | Rule skips | Value skips | Keeps | Distinct executed configurations | Kev sidecar GPU time | Kev sidecar service elapsed seconds (`compute_s`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Populate the table from sealed campaign and audit records. Mark applicable
cells without an accepted measurement `unmeasured` and inapplicable cells
`n/a` (including both Kev columns for A0, A2 and A3). Report observed
sidecar GPU time with its measurement method and scope. The instrumented
smoke measures CUDA-event time. The reviewed production path records
sidecar service elapsed seconds (`compute_s`) for accepted replies and
the co-located device lease. Report those separately. The production Kev
GPU-time column is `unmeasured` unless an independently accepted GPU
measurement exists. Report infrastructure losses and retries separately.

## Runtime bindings and disclosed differences

- **Ada production route.** Use `ucrtasl` as `zli538` on the same NVIDIA
  RTX 6000 Ada GPU class as D.3a, with one job device lease, CPUs 64–79,
  `cpus-64-79.lock`, and no thread overrides. Use the reviewed 20 GiB
  systemd user scope with swapping disabled, checking affinity on scope
  entry. Pin both the Gemma GGUF and llama-server binary under the
  [campaign manifest][manifest]. Use context 32768, GPU layers 999, one slot,
  Jinja, q8_0 K/V, thinking off and per-call `cache_prompt=false`.
- **R1-D3B-SIDECAR.** Run the proposer and, on A5, the sidecar in the same
  job with separate loopback ports. Bind the entire job to the leased
  CUDA UUID at exec, verify PIDs and endpoint ownership, and match the
  live sidecar health digest before forecasts. The P.4 sidecar uses the
  paper checkout as its explicit `PYTHONPATH`.
- **R1-D3B-ENV.** The proposer port changes from 8095 to 18087 and A5 uses
  port 18088 in the pinned P.4 Python 3.12.10 environment with torch
  2.6.0+cu124 and transformers 5.19.0. The approved eight-package,
  wheel-only overlay (`d0c16787…`) follows the audit shim and is visible
  to campaign workers. The rev 7 campaign venv, interpreter and shim
  are byte-bound in the manifest and receipt. A3 inference uses Python
  3.11.12 against its Python 3.13.15 fit. The reproduction scored 3,355
  train/dev rows, with full label-free feature tables loaded as in the
  fit, a maximum difference of 1.11e-16 and zero rows above 1e-12.
  The installed receipt also binds A3 determinism and six offline
  tokenizer snapshots.
- **Paper code since D.3a `421559da`.** The launch-commit review covers the
  D.3b-gated controller, artifact loader, stage-b chunk entry, job GPU
  and CPU checks, sidecar client, manager token telemetry and G7 checks,
  audit launcher changes and compatible dataset table loading. The A0
  and A2 references come from the sealed D.3a run.
- **Smoke disclosures.** Two earlier official attempts stopped before any
  case passed. `d3b-smoke-eng-20261208a` (card 0) was refused at admission
  when another user's process appeared on the leased card, an
  infrastructure failure. `d3b-smoke-eng-20261208b` (card 1) stopped when
  strict JSON serialization failed on a NaN in the A3 reference's
  diagnostic feature row. The booster outputs were finite. The fix is
  in paper commit `ee80538c`, accepted by the second launch-commit
  review. Attempt c passed at that commit. Both FAIL receipts are
  preserved. Together the two stopped attempts held about 0.031
  device-hours, with zero proposer calls or forecasts.
- **Smoke driver review (m2–m5).** The [smoke driver review][driver-review]
  records that the synthetic fixture uses
  `MeasuredLoader(FrozenA5Loader())` to measure CUDA-event time (m2).
  It changes the admissible proposal key to trigger a fresh E2 forecast (m3).
  The A3 parity reference reloads the booster and temperature and shares
  production featurization and calibration functions (m4). The smoke
  supervisor runs outside the production 20 GiB systemd scope (m5).
  Check scope entry and affinity on the production route before campaigns.
  Capture `/proc/self/cgroup` and the scope's `MemoryMax` and
  `MemorySwapMax` at the first production chunk.
- **A5 kernel-pin scope.** The arms-frozen record's pinned-config
  reproduction applies to its four measured full-arm development replay
  projections on their measured shapes. Test-row and fold projections
  used their pinned settings. The D.3b production sidecar loads the
  frozen checkpoint and temperature via `FrozenA5Loader`. Forecasts in
  the new campaign views have the official smoke's parity coverage.
  The phase-2 replay result covers the development inputs named above.

## Capacity

The official same-job smoke `d3b-smoke-eng-20261208c` ran on Ada card 2
at the launch commit and completed all nine cases. The single charged
synthetic manager call logged 535 prompt tokens and 119 completion
tokens. The receipt is on `main` and the [independent smoke and capacity
review][capacity-review] accepted it with minors.

| Official smoke receipt measurement | Observed value |
| --- | --- |
| Synthetic campaign wall time | 5.2286 s |
| Proposer time for the charged synthetic call | 5.2239 s |
| Synthetic worker time on the smoke fixture | 0.000231 s |
| Kev sidecar GPU time by CUDA events | 14.2710 s across four measured forecasts in the nine-case smoke |
| Whole-job held device time | 184.688 s (0.05130 held device-hours) |

The reported co-resident peak was 31,768 of 49,140 MiB, with zero
co-tenants. At that sample, the proposer PID used 21,682 MiB and the
first live sidecar PID used 9,360 MiB. The offline A5 reference ran
before those services started. Across the four live forecasts, torch
reported peaks of 8,992,506,880 B allocated and 9,279,897,600 B
reserved. The GPU total and the allocator counters measure different
scopes.

The [smoke PASS and capacity review][capacity-review] records m1–m3. A preflight recheck
overwrote `static.out` and `static.err`, so two of 17 entries in the
initial inner preflight manifest failed verification. Compute reproduced
the original bytes and verified 17 of 17 in its [erratum][smoke-erratum].
The receipt's `artifact_manifest_sha256` hashes `staging.json`. Case 1's
`a5_files` and the `check-learned` digests record the artifact rehash.
The four measured Kev forwards comprise two cold forwards of about 7 s
each and two warm forwards of about 0.1 s each.

Run the 14 chunks sequentially, one card at a time, on any RTX 6000 Ada
card that is empty at that chunk's admission. Use the fixed ports and
the single CPU set and lock above. Recheck occupancy at each admission. The D.3a A2 arm on Ada took
6.149 h for 126 campaigns. Campaign wall time was about 146 s at the
median, 254 s at the 90th percentile and 541 s at the maximum. A2 averaged
26.67 calls per campaign.

| Production estimate for 252 campaigns | Expected | Planning range or upper scenario |
| --- | --- | --- |
| Wall time on one Ada card, including per-chunk startup | ≈12.7 h | ≈9.4 h low, ≈38.5 h if the call cap binds |
| Proposer held device time for campaign execution | ≈12.3 device-hours | ≈9.0–37.9 device-hours |
| Kev sidecar GPU time during the same device lease | ≈0.11 GPU-hours | ≲0.34 GPU-hours at smoke forward costs, ≈1.0 GPU-hour if forecast prompts are three times as long |
| LLM calls, prompt tokens and completion tokens | ≈6,720 calls, ≈9.8 M prompt tokens, ≈0.93 M completion tokens | At most 20,160 calls |
| Deepthought terminal audit with up to 16 workers | ≈18 min, ≤4.8 worker-CPU-hours at the expected wall time | Scaled from the D.3a audit, including secondaries |

The estimate assumes A3 and A5 have A2-like call counts. Startup is
extrapolated from the smoke, and the sidecar estimate uses the warm and
cold forward timings above. The synthetic worker time describes only the
fixture. Audit planning includes up to 2,520 primary seed executions
plus the declared secondary measurements. Report the held device lease
once and report Kev sidecar GPU time separately. The stage decision
includes a **45 held device-hour reporting threshold** for the author
to confirm. Count every held lease for this run, including per-chunk
startup, sealed infrastructure-loss attempts and retries. Under
R1-NO-TIMEOUT (3), report the threshold immediately to the author when
reached. The run continues under the existing STOP rules.

## Preconditions and STOP

1. Rehash the [frozen record][freeze], trained artifacts and calibrated
   priors. Confirm the seven-node constants and exact D.3a pairing
   metadata against the published roster. Use the reviewed [production
   entry][protocol] on the named detached commit. Re-run
   `python -m r1.c3.d3_verify_namespaces` and the frozen synthetic
   analysis suite and check their bound code and test hashes.
2. Require the exact-code review and a published same-job
   `r1_d3b_same_job_smoke/v1` PASS for that commit with cases 1–9,
   matching frozen record, environment and sidecar runtime, and positive
   prompt and completion tokens. Retain the successful exit, PASS
   line and strict checksums. Reconcile one positive token event per
   charged call in the campaign summary and again in G7.
3. Apply rev 7 §§3.1, 7.2 and 10. Stop on pin, scope, seed, budget,
   pairing or GPU-class violations, thinking above 1%, parse failures
   above 20%, pooled stage worker failures above 18.53%, a worker
   runtime error outside the two pre-admitted proposal-error classes,
   and failed or non-finite audit seeds. Count the two admitted classes
   as `invalid_config`. Any read of a test label, evaluation value or
   any T1 label by D.3 code, or any use of D.3 outputs to train, tune or
   select an arm, is a STOP. Preserve the STOP record and coverage
   counts. Contrasts require the complete stage.
4. An A5 reply-level failure uses the fallback prior, logs
   `prior_unavailable` and counts toward the stage-wide STOP above 1%
   of fresh A5 forecasts on admitted attempts, including E1 and fresh
   E2. E2 reuse adds no forecast. A health or forecast digest mismatch
   is a protocol STOP. Transport loss (`SidecarLost`) seals the whole
   chunk as infrastructure loss and the retry uses fresh paths on the
   same GPU model. Exclude the lost attempt from outcome and
   worker/manager/forecast accounting and report the retry count.
   Apply the signed shared-card and 600 s worker-budget rules.

[manifest]: ../proposals/d3b_launch_prep_20261208/campaign_manifest.draft.json
[freeze]: ../arms_frozen/C3_ARMS_FROZEN_20261208.md
[protocol]: ../proposals/d3b_launch_prep_20261208/PROTOCOL.md
[capacity-review]: ../reviews/D3B_SMOKE_PASS_AND_CAPACITY_CLAUDE_REVIEW_20261208.md
[driver-review]: ../reviews/D3B_OFFICIAL_SMOKE_DRIVER_CLAUDE_REVIEW_20261208.md
[smoke-erratum]: https://github.com/dowlingwong/Agent_paper_B/blob/2d972c738568d7adc70c5db22610d20bdfdfce91/docs/r1/reports/d3b_smoke_20261208/RECORD_ATTEMPT_C_PASS_20261208.md
