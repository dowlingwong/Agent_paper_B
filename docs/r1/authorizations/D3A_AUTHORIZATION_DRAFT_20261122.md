**AI-assisted (Claude, 22 and 27 Nov 2026. Codex, revision 7 binding, 29 Nov 2026). Unsigned draft.**

# Authorization: D.3a closed loop on T0, rule arms (EVIDENCE) — DRAFT, NOT SIGNED

Drafted by a subagent of the coordinating chat. Tier E (R1-PROCESS-TIERS). This file authorizes nothing: `approved` stays `false` until the author
signs. Prepared under R1-D3-MIN ("Each stage also needs its authorization note") and R1-MINSUB-CHOICES (4), on branch
`mac-d3-predecl-20261122` over `author-minsub-20261122` @ `d9acb501`. This draft binds the signed revision 7
[pre-declaration](D3_PREDECLARATION_DRAFT_20261129_R7.md), frozen at `377ea20f` and published at
`0879bae4`, by the SHA-256 below.
Revision 2 follows `docs/r1/reviews/D3_PREDECLARATION_REVIEW_20261122.md` (findings 1, 8, 10 and NOTE 10:
EGATE pin, smoke seeds, P10/P11, chunk count by repetition, the house layout fields). Revision 3 follows the round-2
review `docs/r1/reviews/D3_PREDECLARATION_REVIEW_R2_20261122.md` (smoke node and replicate seeds, P10 outside the
pinned script, the analysis run once). Revision 4 (27 Nov 2026) aligns it with revision 4 of the pre-declaration
(A0R; one GPU model per instance, R1-HOST-FREE (2)(c); infrastructure failures, R1-CARD-SHARE (3) and R1-NO-TIMEOUT;
the 140 GPU-h figure a reporting threshold; D.3b unconditional, R1-D3B-UNCONDITIONAL).

Under [R1-D3-STEP8-HOLD (3)](../PLAN.md#27-november-2026-f--d3-step-8-waits-for-the-screening-result-author),
the [deepthought2 screening record](../reports/screen_measure_20261128/dt2/SCREEN_MEASURE_DT2_20261128.md)
and its [accepted re-check](../reviews/SCREEN_MEASURE_DT2_ANALYSIS_REVIEW_20261128_RECHECK.md), published at
`bf4e0083`, release step (8). All 10,164 runs completed with zero failures, no node returned
`SHARED`, and the recorded decision is `R1_THEORY_RHO_2_FINAL`. R1-D3-PREDECL-R7 carries that receipt forward.

**On signature** the author (or the coordinating chat under an explicit author row) copies this file to
`docs/r1/authorizations/d3a_<YYYYMMDD>.md`, retains the bound `predeclaration_sha256`, sets `approved: true`,
fills every `<pending>` and records P1–P11 as PASS with their citations. The signed file is then published byte-identically
on `main` before any D.3a campaign starts.

**29 Nov P7 and production binding.** The Ada P7 worker gate passed at 46 failures in 276 charged
worker runs (16.67%, below 18.53%). Revision 7 §2 binds the direct route on Ada. The reviewed
engineering manifest, all 49 chunk records and ledger use `d3a-eng-rev7-ada-20261129-a`. They
prove the route and still cite frozen revision 6 for their pre-declaration pin. Preserve that
record set. Before P9, bind the production manifest and dependent chunk records to frozen
revision 7 and the exact launch checkout. The [revision 7 desk binding](../reports/d3a_launch_binding_20261129/README.md)
records the rebound manifest and 49 engineering records at the coordinator-named
paper commit. P10/P11 passed there. Keep the production run ID unset under R1-D3A-RUNID-HOLD
until the author signs P9. The Ada launch volume and deployment checks remain open.
[Ada P7](../reports/d3a_ada_20261129/ENVIRONMENT.md) ·
[Ada engineering route record](../reports/d3a_production_ada_20261129/D3A_ENGINEERING_ADA_20261129.md)

## Key block

```
approved: false
label: EVIDENCE
phase: d3a_closed_loop
run_id: <pending: author P9 under R1-D3A-RUNID-HOLD>
predeclaration: docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
analysis_script: r1/c3/d3_analysis.py
analysis_sha256: e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
constants_file_sha256: 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93
arms: A0, A0R, A1, A2, FIXR3, EGATE, LADDER
fixr3: r = 3, one-sided Welch, alpha 0.05
egate: r1/baselines/responses.py PaceStyleGate, alpha 0.1, clip 0.05, max_pairs 8 (as on main)
nodes: digits_mlp, openml_breast_w, openml_climate, openml_credit_approval, openml_ionosphere, openml_sonar, tabular_mlp
instances: 6201-6218 per node (126)
smoke_seeds: 6301-6302 on openml_climate, smoke replicate seeds 6311-6319 and 6321-6329 (ENGINEERING_ONLY, P7)
replicate_seeds: 6500 + 10 i + j, j = 1..9 (6501-6679)
memory_mode: append_only_summary
W: 20
llm_call_cap: 80 (R1-D3-CHOICES (2)); a call issued again after an infrastructure failure is not counted
repetitions: 1 (R1-D3-CHOICES (2))
audit: K = 10, seeds 6700 + 10 i + k (6701-6880), host deepthought CPUs
campaign_environment: Ada direct route, ucrtasl, zli538, Python 3.11.12, pre-declaration §2
campaign_python: /data1/zli538/paperb_d3a_20261129/venv/bin/python
campaign_python_sha256: 89b2f5166fb529c259aedd43e5f718c60e35d58e630cb40ae6accb48fc4f961a
campaign_audit_shim: /data1/zli538/paperb_d3a_20261129/pydeps_audit_ada
campaign_audit_shim_sha256: b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804
model_gguf_sha256: 2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75
llama_server_sha256: 1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609
server: -c 32768 -ngl 999 -np 1 --jinja --chat-template-kwargs {"enable_thinking":false} q8_0 K/V; cache_prompt false on every call
harness_commit: 9bb416805175149eb87b71f28d77530572aa4bce
paper_commit: 421559da246170f3dcc53a815f5151b58821d6fb
gpu_model: NVIDIA RTX 6000 Ada Generation for each of the seven nodes (R1-HOST-FREE (2)(c))
layout_chunks: 49 (one chunk per node and arm at one repetition)
layout_request_walltime_s: none (direct route)
layout_request_disk_kb: none (direct route, 32 MiB design floor, 1 GiB free on the launch volume pending)
layout_request_memory_mb: none (direct route, 20 GiB user scope)
layout_gpu_hours_projection: 33.83 GPU-h (Ada P7 server span extrapolated to 882 campaigns)
layout_wall_hours: about 33.83 h serial on one RTX 6000 Ada, plus gaps
projection_reporting_threshold_gpu_hours: 140 (R1-NO-TIMEOUT (3): reported against, reaching it reported to the author; not a STOP)
P1: PASS — s2ev-20261119-a, B.2 attempt 3, ACCEPTED at 6c5ba97b; registered in R1-SWEEP2-LABELS-FREEZE (f93264fc)
P2: PASS — R1-S2-LABELS-TRAINDEV-RELEASE, release.py receipt v2 (dc9ad88a), sha256 de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c
P3: PASS — reviewed fit of A1, A2 and LADDER on receipted sweep-2 P3 dev instances, artifact sha256 above equals frozen rev 7 §§5.0 and 14
P4: PASS — independently accepted (docs/r1/reviews/D3_PREDECL_R7_REVIEW_20261129.md), signed and frozen under R1-D3-PREDECL-R7, published at 0879bae4, with the screening record at bf4e0083 carried forward
P5: PASS — reviewed code units and reservation/retry accounting are merged; see Code-Commit and review inventory below. Live reservation binding is checked at deployment.
P6: PASS — frozen rev 7 harness pin above, sweep-2 defaults comparison and R1-D3-VERIFY-SEED review below
P7: PASS — reviewed Ada P7 at 5fecf08a, 14/14 engineering campaigns, 46/276 = 16.67% against the 18.53% stage STOP in frozen rev 7 §10
P8: PASS — deepthought host preparation, e1 basis, clean shared harness pin and co-tenancy load check ACCEPTED at b70cfa01; recheck the audit conditions at runtime
P9: PENDING — the author's signature of this note
P10: PASS — the separate §4.1 verify-seed disjointness checker passed for all 160 seeds (20010–20801) at paper_commit 421559da; see Exact launch checks below
P11: PASS — the analysis script and tests at paper_commit 421559da match frozen rev 7 §14; 53 synthetic tests and 18 subtests passed; see Exact launch checks below
```

## Scope and pins

- **What runs.** Seven arms × seven nodes × 18 instances × the signed number of repetitions, memory
  `append_only_summary`, W = 20, the signed LLM-call cap, trial budget equal to the cap; seeds, arms, outcome and
  analysis exactly as the pre-declaration fixes them (§2–§9). The harness `campaign_id` of every campaign is its
  instance id, so all arms of an instance share the D26 seed stream; each (arm, repetition) has its own ledger root
  (pre-declaration §4.1).
- **Proposer host.** The Ada engineering route on `ucrtasl` as `zli538` uses an RTX 6000 Ada,
  CPUs 64–79 and a 20 GiB user scope. The verified layout used `gpu7.lock` and
  `cpus-64-79.lock`. P.4 has first call on Ada (R1-D3A-ADA (4)).
  All arms of each instance, including D.3b,
  share that model (R1-HOST-FREE (2)(c)). Every campaign records host, GPU model and UUID, driver, CPU
  model, environment freeze and the other compute processes on its card at start and end (R1-CARD-SHARE).
- **Infrastructure failures** (pre-declaration §3.1): never an outcome, never a STOP, attempts unlimited; a lost chunk
  is rerun whole in a new directory on the same GPU model, nothing of the lost attempt charged.
- **Audit host.** deepthought CPUs (R1-MINSUB-CHOICES (4)), under the four conditions of R1-SWEEP2-B2-GO as the
  pre-declaration §7.2 applies them; 16 workers, at least 10 of 40 cores free, `cotenancy.log`.
- **Data read.** The constants file (from the sweep-2 dev label block) and the pinned noise source; no test label, no
  evaluation value, no T1 label; no D.3a output trains, tunes or selects any arm (R1-D3-MIN).
- **Outputs.** Sealed per chunk with `SHA256SUMS` as sweep 2; the outcome table (`r1_d3_outcome/v2`) is built only from a
  complete design and carries the exact `predeclaration_sha256` above in its §8 header, as do the separately authorized
  D.3b and HPO-REF tables. The analysis runs **once** by `r1/c3/d3_analysis.py` with `--d3b-not-run not_started`. A later D.3b analysis recomputes the D.3a family only as a reproduction check that must equal this
  run exactly (pre-declaration §9); the D.3a result is this run's.
- **Compute (pre-declaration §11).** The Ada P7 server span projects 33.83 proposer GPU-h for the
  seven-node layout, against the 140 GPU-h reporting threshold.
  The primary audit projects at most 10,080 seed runs, ≈ 13.1 worker-hours and ≈ 49 min at 16 workers,
  plus the Y(w) and kept-incumbent audits of the secondary outcomes.
- **Not authorized.** D.3b (runs whether or not the gate passes, R1-D3B-UNCONDITIONAL, but needs the arms-frozen record and its own note); the HPO-REF rows (their own note); D.3c; `openml_wdbc`; any T1 node; any other memory
  mode; any resume of a stopped or lost chunk (a lost chunk is rerun whole); any change to the arms after launch.

## Precondition records

- **P1.** [B.2 attempt-3 report](../reports/sweep2_20261116/S2_B2_AUDIT_REPORT_20261122.md) and
  [ACCEPTED review](../reviews/S2_B2_AUDIT_RUN_REVIEW_20261122.md), 10,640/10,640 finite runs. The author's
  freeze names audit stamp `20261122T164726Z` and seal SHA-256
  `55fdb2252588c8e2ec1392e480b5862227c2337ed105d11fea111c6d0a2c3eb5`.
- **P2.** [Release report](../reports/release_20261122/S2_TRAINDEV_RELEASE_20261122.md),
  [receipt v2](../reports/release_20261122/RECEIPT_sweep2_traindev_v2.json) and
  [ACCEPTED round-2 review](../reviews/RELEASE_TRAINDEV_20261122_REVIEW.md). PRE-STAGE A covers 850 train
  and 422 dev rows and zero evaluation rows. Rev 7 §13 item 9 leaves any further confirming row to the author.
- **P3–P4.** [G2 fit](../reports/d3_g2_20261127/D3_G2_CONSTANTS_FIT_20261127.md),
  [fitter review](../reviews/D3_G2_CONSTANTS_REVIEW_20261127.md) and
  [artifact review](../reviews/D3_G2_CONSTANTS_FIT_REVIEW_20261127.md). The fit repeated byte-identically.
  Rev 7 was frozen at `377ea20f` and published at `0879bae4` after its
  [independent review](../reviews/D3_PREDECL_R7_REVIEW_20261129.md). The rev 6 step (8) record is at `fd7e98f3`.
- **P5.** [Code-Commit and review inventory](https://github.com/dowlingwong/Agent_paper_B/blob/25157781/reports/20261128-07-d3-evidence-accounting.md#p5-code-commit-and-review-set)
  covers the G1 runner and launchers, A0 and A0R, G2, FIXR3, EGATE, LADDER, G6, G7, G8 and the
  [accepted reservation and retry changes](../reviews/D3_EVIDENCE_ACCOUNTING_REVIEW_20261128.md) merged at
  `c674e051`. The [Ada engineering route record](../reports/d3a_production_ada_20261129/D3A_ENGINEERING_ADA_20261129.md)
  and its [accepted review with minors](../reviews/D3A_ADA_PRODUCTION_REVIEW_20261129.md) record the
  environment refusal checks, leases and scoped worker affinity. At deployment apply the
  [per-chunk endpoint identity check](../reviews/D3A_ENDPOINT_GUARD_REVIEW_20261128.md) against the
  pinned endpoint, GGUF and the same GPU UUID as the lease and timing record.
- **P6.** The sweep-2 comparator is `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`. The cross-pin Git diff
  touches only harness `campaign.py`, `snapshot.py` and one stage-2 test. Node configs match. The
  [verify-seed review](../reviews/D3_VERIFY_SEED_REVIEW_20261127.md) accepted default-1000 replay behavior
  and the [step (5) review](../reviews/D3_PREDECL_R4_STEP5_THIRD_REVIEW_20261127.md) checked the node defaults.
- **P7.** [Ada exact-runtime receipt](../reports/d3a_ada_20261129/ENVIRONMENT.md#6-p7-result--worker-gate-pass-on-the-rtx-6000-ada)
  and [accepted re-check with minors](../reviews/D3A_ADA_P7_REVIEW_20261129_RECHECK2.md), published at
  `5fecf08a`. `d3a-p7-ada-20261129-a` and `d3a-p7-ada-20261129-b` completed 14/14
  engineering campaigns on `openml_climate`. The pooled gate counts 200 harness and 76
  replicate worker runs. All 46 failures were `invalid_config`. The observed 16.67%
  passes at 18.53%. The server used `-c 32768` and `--cache-type-k q8_0 --cache-type-v q8_0`,
  with the GGUF and Ada binary digests above. The P7 receipt contains no G6 audit or G7 build.
- **P8.** [Deepthought readiness](../reports/d3a_p8_host_20261128/D3A_P8_HOST_20261128.md) and
  [ACCEPTED re-check](../reviews/D3A_P8_HOST_RECHECK2_20261128.md) at `b70cfa01`. The e1 audit environment
  and clean `9bb41680` harness passed. The 16-worker check left at least 34.07 cores at the pre-launch
  check and 40 during the observed load. Rev 7 §7.2 compares campaign Python 3.11.12 on Ada
  with audit Python 3.13.15 on deepthought. The four audited packages match: pandas 3.0.3,
  scikit-learn 1.8.0, NumPy 2.4.4 and SciPy 1.17.1.

### RTX 6000 Ada engineering sizing basis

The completed Ada P7 attempt used 32 min 13 s of server time for all seven arms at two
`openml_climate` seeds. Scaling 1,933 s by 882/14 gives 33.83 GPU-h, with scheduling gaps
additional. Peak measured device use in the completed attempt was 21,697 MiB. The projection
uses one engineering node and two seeds. The separate 20 GiB worker scope and CPU-affinity
proof are in the Ada engineering route record. The R1-NO-TIMEOUT reporting rules apply.

### Ada engineering record bindings

The [engineering manifest](../reports/d3a_production_ada_20261129/manifest.json) has SHA-256
`3278871ba30666eea4b5bb2de068f19df4f1bc1c86b349dcd6be29e7335cc051`. The
[49-chunk matrix](../reports/d3a_production_ada_20261129/chunk_matrix.json) has SHA-256
`17a3fabe688fe932fd426e385afd2f24042be39ab5e01320a565508e0db9a9dc`, and the
[exemplar](../reports/d3a_production_ada_20261129/launch_A0_digits_mlp_r0.json) has SHA-256
`e6831bbdc249ec62ae3c11e7642664e3c71359ca35f860f079dca9c4e916e103`. These bind the
reviewed historical route. The [revision 7 manifest](../reports/d3a_launch_binding_20261129/manifest.json)
has SHA-256 `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577`.
All 49 engineering records bind that digest and the exact paper commit. The
[53-entry route seal](../reports/d3a_launch_binding_20261129/ROUTE_SHA256SUMS) has
SHA-256 `835417a2b870a199b0359df028aad34da15cc88e03f281ef0a5526f7918f6022`.
Record at least 1 GiB free on the exact Ada
launch volume against the existing 32 MiB design floor. Verify the pinned endpoint and
GPU UUID against the lease held over the full server and chunk lifetime.

### Exact launch checks

The [P10/P11 transcript](../reports/d3a_launch_binding_20261129/P10_P11.txt) records both
checks at the clean checkout of `421559da246170f3dcc53a815f5151b58821d6fb`.
The P10 checker SHA-256 is `62a13172b028b315c92719da5fed184f0bbaa23739d44971259fcc07d9f9f6d2`.
For P11, the analysis script matches the key block and frozen rev 7 §14. The tests'
SHA-256 is `704b599d17fa7241e75324f4a179cf09aae5ec280fcdda4f39dc7746c43f5229`.
Any replacement launch commit requires both checks and a reviewed binding for that commit.

The published-authority STOP below applies to the eventual launch. The signed note will
be published after this paper commit. At P9 the coordinator needs an explicit disposition
for making the exact launch checkout's authority files match published main, then Compute
verifies those bytes before launch.

## Boundaries and STOPs

All STOPs of the pre-declaration §10 apply. In addition: no EVIDENCE launch before `approved: true`, P1–P11 all PASS and
this note published byte-identically on `main`; a launch commit whose authority files (PLAN, `authorizations/`) differ
from published `main`; a pin of the key block differing from the job record. On a STOP the stage is reported as
stopped, with no contrast computed from a partial design (pre-declaration §10).
