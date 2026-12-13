# D.3c code-diff engineering smoke authorization draft

Task `writer/20261211-03` · Tier E · `ENGINEERING_ONLY`.
Authority is published [PLAN §10][plan], especially R1-D3C-SCOPE-Q1-Q8,
R1-D3C-POLICIES, R1-D3-ORDER and R1-STAGE-APPROVAL. Scope follows the
[reviewed smoke specification](../proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md).
Its SHA-256 is `7db7efe3bbdbdd5c3a068d4231d96257e2aa16ee021142df795cacf4c089d4d9`.

```text
approved: false
stage: d3c_smoke
classification: ENGINEERING_ONLY
signed_by: <author signature>
signed_utc: <author signature>
paper_commit: 8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
harness_commit: 100dd560a3819853aebe2d366eca581e0bd3014a
launch_spec_sha256: <pin>
independent_review_commit: <pin>
launch_id_and_fresh_attempt_root: <pin>
baseline_policy: counted_in_w
verify_seed_policy: per_call
```

Can the four controllers run on the T1 code-diff interface under the same
worker-run and call caps, with the frozen A5 forecaster sharing the worker
card? A fixed fixture tests the decisions and accounting. Eight Fashion-MNIST
campaigns test the live paths and measure resource use. A PASS establishes
engineering readiness on that configuration. The smoke records no terminal
audit gain, arm-performance contrast or scientific verdict. All smoke outputs
stay outside training, tuning, arm selection and evidence analysis. Keep
sealed labels, test partitions and evaluation values sealed.

## 1. Roster and accounting

| Field | Draft scope |
|---|---|
| Live node and roster | `mlgym_fmnist` only, with A0, A2, A3 and A5 at each of instance seeds 79,001 and 79,002, eight campaigns. Use the same initial code and dataset fingerprint, train/split and manager seed per instance, initialization contract and proposer settings across arms. Keep separate ledgers. |
| Proposer and memory | `gemma4_31b` thinking off, `manager_proposal/v2-diff`, `history`, as in the T1 design. Bind the GGUF, server, flags and schema to the reviewed launch manifest. |
| Arm paths | A0 has no controller and executes applicable duplicates with the strict-improvement keep rule. A2 uses the diff rule layer and table prior. A3 and A5 use their frozen T1 forecasters with the A2 control logic. |
| Charged caps | W = 20 worker runs and at most 80 charged LLM calls per campaign. Aggregate maxima are 160 worker runs and 640 charged calls per complete attempt. A pre-execution skip charges its call and no worker run. A two-pair verification charges up to four worker runs, one candidate and one incumbent per pair. Report A5 inference separately. Record the end reason and preserve attempted-versus-charged accounting, including R1-NO-TIMEOUT treatment of infrastructure reissues. |
| Baseline | `counted_in_w`. Each campaign charges its baseline inside W and binds the same start identity across the arms on its instance. |
| Verify selection | `per_call`. Instance index `i = seed − 79001`, call index `j = 1…80`, and pair index `p = 0,1` select `79201 + 160i + 2(j−1) + p`. The two inclusive reservations are 79,201–79,360 and 79,361–79,520. A0 has no verify action. |
| Audit readiness | Exercise start/final snapshot reconstruction, paired-seed mapping, hardware pairing, cache identity, and smoke-seed refusal by the evidence path on fixed fixtures. The live smoke uses validation runner status and accounting. No terminal Y audit or Y(w) collection is in scope. |

R1-D3C-POLICIES supersedes the smoke specification's separate shared start
measurement and charge. Each of the eight campaigns charges its own baseline
inside W. The four arms at each seed share the start identity. The
specification's shared baseline receipt is the fixed-fixture receipt.

Re-run the seed-namespace checker on the published launch tree. The accepted
receipt covers the two smoke instances and 320 verify reservations. The
[Tier E draft review][draft-review] reproduced six passing B2 fixture and
accounting checks at harness `0af0a49c`. The two fixture checks skip at
`100dd560`. At `100dd560`,
`r1/tests/test_d3c_per_call_integration.py` exercises one funded verify and
six total worker runs through C5 and C7. Before admission, the reviewed final
fixture unit must show two funded verify calls with distinct seed pairs at
`100dd560` and reproduce the static-path fixture unchanged.

## 2. Launch bindings

The reviewed research code base is on main at `8d7b1a3e`, tree
`671e3c268189aa21bb50940ccde5af531eafadc5`. It matches all 29 research
file hashes listed in the [pre-declaration draft][predecl] §§3.3–4. The
harness at `100dd560` matches all four reviewed harness file hashes. The
candidate commits in the table identify review provenance.

The author changes only `approved`, `signed_by` and `signed_utc` when signing.
Use UTC to the second in the form `YYYY-MM-DDTHH:MM:SSZ`. The signed note
retains the base `paper_commit` and the three literal `<pin>` values.
After independent Tier E acceptance of the driver, final fixture receipt and
exact launch commit, the coordinator publishes a separate launch-binding
addendum. It supplies `launch_spec_sha256` (binding the final driver hash),
`independent_review_commit`, `launch_id_and_fresh_attempt_root`, the launch
paper commit, the final fixture receipt hash and the host/runtime pins below.
Keep both documents outside the launch checkout. Compute checks the exact
signed note, addendum, commits and manifest before taking a lease or
starting a model.

Relative to `8d7b1a3e`, the launch commit may include only the independently
accepted smoke driver (S2 including X1), the final fixture unit (S3) and
published main changes that touch neither the D.3c import closure nor any
pinned file. The unrelated G.5 `r1/c3/release*.py` changes qualify. Keep
27 of the 29 research files byte-identical to the base. Replace the other
two pins and bind the three additions as follows.

| Research path | Launch SHA-256 | Change |
|---|---|---|
| `r1/c3/d3c_runner.py` | `e71b294856151965b3049bd7af8be1b5be539cf46c141a1f349296d07cdcc375` | Replace the C5 pin for the copier, retry and stop hooks. |
| `r1/tests/fixtures/d3c_fixed_smoke/SHA256SUMS` | `8b1840a50d0dc738083bc0660bf2da7f0b9c70efb9af0fd20d5c0d137329fd2d` | Replace the base manifest to include `e1_record.json`. |
| `r1/tests/fixtures/d3c_fixed_smoke/e1_record.json` | `f9948ba0979266154cb7ef7121ef2fdf8b07af87c55f2da2c24775549a8b859a` | New E1 fixture record. |
| `r1/c3/d3c_control.py` | `9fe873d44b29f75ee8bd0f5c97d6a002051d6f7c606523d8e72f744d2ee827f3` | New control module. |
| `r1/c3/d3c_smoke.py` | `d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4` | New driver at post-X3 tip `3388f7471a6abf3f32cfa514de693ebc8b2f1a4f`. The pre-X1 review hash `3d90057326d30f551b0e84f1981ed83a3c472f58afd0f92ba11cfe595d6afaa0` is for provenance only. |

The [combined Tier E review][combined] at `90b3197ee5ab9eef916e6974d17680e4edc0c978`
required changes. The coordinator must check the X1 and X2 corrections
together before launch. The following rows identify the reviewed candidates.

| Unit | Published launch pin | Engineering candidate and independent review |
|---|---|---|
| Harness C1 controller hook | Harness `100dd560` | `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e` · review `b3eba6d873e3158f593a4cfe8ceab0c54f4755be` |
| Harness C2 run and call caps | Harness `100dd560` | `6228840445490527768513207b5a4af0ddd88866` · review `821000c27493f1b96cd3305a9e6e386eb8ad40e1` |
| Harness C3 diff rule and A0 switch | Harness `100dd560` | `3e25782732103c85ebf5114ec830732582b56a7f` · review `69c90990b2c59b7c25198f3a12bcfd8a248c66d3` |
| Harness integration and fixed fixture | Harness `100dd560`; fixture on main @ `8d7b1a3e` | Harness fixture run at `0af0a49c4bee598231ab6f2193d3e25a93838a9b`, research candidate `b8081b6a4477dc9cb045430a935b90f085ec245f` · joint review `2fc387b06687635e0628de583919391b2e664462` · base-only fixture manifest SHA-256 `bcc3a2409e174540b5564594c288ab292288b34cf6b1c2d4b1c9ee9570f1afb9` |
| C4 online/offline features | On main @ `8d7b1a3e` | `6210b29a261a793b731bc7a079ffd044fedaec33` · review `bb349135fba1ce84caebfc92d97013ad3203e680` |
| A5 deployment binder | On main @ `8d7b1a3e` | `d514a6259e3aadc717361bf84b414b29f32decb2` · review `40d8b61238f9ff16825d8b0015b284cdb0ce8bab` |
| C9 seed namespaces | On main @ `8d7b1a3e` | `7cfb99b4c87f3ccf76748a16a3595e7870e7c883` · review `e0d52f10865fa57c177522dd4d3ba79dd3b30a9b` · PASS receipt SHA-256 `ca8bdb13b8d7d3efb4099bbdf7bfd8a206911f5574e760bebc30291c10e0c4c0` |
| C7 accounting and analysis | On main @ `8d7b1a3e` | `21405d93905037a0f9c739d1327efb56b0d3b44d` · review `2caad0326f4e0fdb122932e68fc4368993feb83c` |
| C5 runner, C6 audit adapter, C8 placement | On main @ `8d7b1a3e` | `717f54500c4a30dc8d184e4d3de195fef35406fa` · review `a79fabfdd6afd2bfc2dd509fe6b2282bf7d8e4bc`, ACCEPTED WITH MINORS overall |
| Per-call verify seeds | Harness `100dd560`; C5 on main @ `8d7b1a3e` | Research candidate `53f38821fbb979b679e72de750d8e7b655ad605b` · [independent review][per-call-review] `377c27b11b2d41d0ccef4b37d49a06100da79b96`, ACCEPTED |
| Live D.3c smoke driver (S2) | `d3c_smoke.py` `d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4` at `3388f7471a6abf3f32cfa514de693ebc8b2f1a4f` (S2 `9fa56be7d` + X1 `31d57463` + X3) | `9fa56be7d4b95689790bacf5e1aba9b377b59c2e` · [combined review][combined]. Require the signed note path and SHA-256. Refuse a hash mismatch, missing approval or incomplete launch bindings. |
| Final fixture receipt (S3) | Regenerate at the exact launch commit and tree on harness `100dd560` and bind its SHA-256 in the addendum. | `982a1779bd50599fb3e0120563c7f978daab90a5` · [combined review][combined]. The candidate receipt covers `181f1a8cc` only. Require two funded verify calls with distinct seed pairs and the unchanged static-path fixture. |

Before launch, bind the following inputs as well.

- **Release basis.** Bind the applicable G.5 completion and host-release receipts
  `<pin>`, the T1 train/dev release receipt SHA-256
  `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604`, and the
  [confirmed arms-frozen record](../arms_frozen/C3_ARMS_FROZEN_20261208.md)
  SHA-256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`.
  Record the node-specific cross-host PASS if a paired readiness check uses a
  second host and the first host's noise floor.
- **A2/A3.** Bind the Fashion-MNIST entry of
  `docs/r1/reports/arms_t1_20261206/a1_a2_constants.json` from SHA-256
  `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`.
  The frozen A3 T1 checkpoint and calibration SHA-256s are
  `0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3` and
  `dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8`.
  Rehash the staged artifacts against the frozen entries.
- **A5.** The accepted deployment manifest is
  `docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json` on main @
  `8d7b1a3e`, with
  SHA-256 `8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd`.
  Rehash the staged base files, checkpoint tree and manifest, adapter, head,
  temperature calibration, P.4 pin and host configuration against it.
  The composite deployment digest is
  `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`.
  Bind the actual TASL serving runtime and image `<pin>` and verify the live
  endpoint exposes the same deployment identity and device UUID.
- **Runtime and snapshots.** Bind the Fashion-MNIST node spec, metric direction,
  dataset manifest and snapshot, start tree and per-seed initialization,
  benchmark-worker interpreter and environment, T1 census run-budget basis,
  proposer file/server/flags/schema and network endpoint, sidecar runtime,
  fixture tree and checkers, C7 analysis bytes, host/card UUIDs, driver, worker
  CPU set and memory reserves `<pin>`. Bind the exact `r1_d3c_launch/v1`
  smoke manifest to the note. Use the code-only copier for snapshots under
  the SHA-256-bound `d3c_snapshot_policy/v1` policy. C5's audit-K field is a schema binding. The fixture
  alone exercises paired audit logic.
- **Preflight tests.** Verify the noise-floor import closure and T0 loop
  identity on the final harness. Record fixture, focused and matched full
  `r1/tests` comparisons with zero new failures against the base, and use a
  clean detached checkout of the exact reviewed launch commits. The
  [B1/B2 review][b1-b2-report] records that both earlier fixture and accounting
  failure IDs cleared and that the matched suite had zero new failure or error
  IDs. The [per-call review][per-call-review] records zero new failure or error
  IDs in the matched harness and research suites, and a passing C5-to-C7 test
  against the candidate harness. Require the reviewed final fixture receipt
  on `100dd560` and rerun the required fixture and identity checks in the
  final launch environment before admission.

## 3. Placement and resource accounting

Use the TASL-7 RTX 4090 for the proposer and the TASL-2 RTX 4090 for the worker.
Use a reviewed, fixed-seed-checked TASL-2 CPU set excluding CPUs 8–11. The
first A5 placement check is Q6(a), beside the worker on TASL-2. Verify the
worker, sidecar and endpoint UUIDs agree and acquire the GPU and CPU leases.
For Q6(a), apply C8's admission rule. Free memory in MiB must be at least
the measured worker reserve plus sidecar peak plus headroom. Record all
three terms and the free-memory receipt. Bind `max_foreign_processes = 0` in
the worker and placement checks. Refuse admission if any foreign process
has unknown memory. The operator waits for a free card before starting.
Lease acquisition is non-blocking. A busy card at admission stops the
attempt (STOP).
Measure overlap and show the sidecar idles while training runs. Record
foreign compute processes as counts and memory at start and end.

**Proposed reading for the author to sign.** For R1-NO-TIMEOUT (2) and
R1-CARD-SHARE, a campaign has the card to itself when C8's
`card_processes` reports zero foreign compute processes. The campaign's
worker and its own idle A5 sidecar are own PIDs. An A5 budget hit with only
its own idle sidecar resident counts as a proposal failure. Record sidecar
residence per campaign so the worker-card conditions can be compared
across arms.

If the co-resident fit or idle check fails, seal the result. A Q6(d) re-smoke
requires an addendum binding the fixed alternate A5 card, its free-memory
receipt and the revised GPU-hour projection. The coordinator publishes
the addendum after independent Tier E acceptance. Any other change to the
approved scope or placement rule goes back to the author. The two other
T1 pilot nodes each need a separately bound worker and sidecar
memory/runtime preflight before production can be considered.

The smoke reporting threshold is **6.2 held GPU-h** for the two-card,
co-resident path with `counted_in_w`. The scoping memo's Fashion-MNIST timing
basis gives `2 × 8 × (80 × 10.87 + 20 × 13.03 × 1.25) / 3600 = 5.31 GPU-h`
for the campaigns. One staging session at the memo's 1,500 s per card adds
0.83 GPU-h. Under R1-NO-TIMEOUT (3), count all held leases under this note,
including staging, failed and infrastructure-loss attempts, and retries.
Report reaching 6.2 held GPU-h to the author at once and continue under the
same acceptance and STOP rules. Count held time once per physical card.
Record actual staging, failed attempts, active sidecar time and peak memory
separately. Report charged work, tokens,
proposal overhead, worker seconds, sidecar inference and idle overlap, actual
lease duration, and call/run ratios by arm. Use the observations and bound
node-specific preflights to update the 144-campaign projection. Q8 sets that
later stage's reporting line at 150 GPU-h or the higher smoke-backed
projection, reported before production signature.

## 4. Acceptance record and STOP rules

1. Reproduce the fixed diff fixture through parse, apply-check, equivalent
   no-op, duplicate, E1 execute/skip, two-pair verify and E2 keep. Assert the
   applicable A0 duplicate executes and the controlled duplicate skips.
   Reconcile charged calls and runs, the baseline and the actual post-edit
   state hashes. Bind matching start identities across arms on each seed.
   The final fixture receipt must show two funded verify calls with distinct
   seed pairs on harness `100dd560` and reproduce the static-path fixture.
2. Compare the offline and live feature bytes, diff excerpt, model input and
   cache key on identical fixtures at calls 20, 21, 79 and 80. The D.3c
   horizon uses `1 − prior charged manager calls/80` and the charged manager
   call index. Record that calls 21–80 are beyond the G.5 training index range.
3. Exercise the live A5 serving path on the fixed fixture before campaigns.
   It must return 12 finite, calibrated, normalized bin probabilities with
   the pinned output identities. On the stub endpoint inject a malformed
   response, digest mismatch and disconnect. Apply `d3_sidecar_failures/v2`.
   A malformed reply uses the fixed A1 table prior from
   `nodes.mlgym_fmnist.A1` in the pinned T1 constants and logs
   `prior_unavailable`. A digest mismatch is a protocol STOP. A lost
   connection is an infrastructure loss. Bind the fallback in the reviewed
   launch spec and keep stub injections in the fixed-fixture receipts.
4. Seal eight completion receipts. Each arm on each seed must reach its
   intended controller path and complete at least one valid worker execution.
   On both seeds A5 must log an accepted response from the real sidecar with
   the pinned calibration identity. Match execution records and snapshots to
   ledger entries and charges by reason. Verify the cap and end reason for
   every campaign. Seal missing coverage with its reason if a check fails.
5. Record a desk-only assessment of a simple task-level margin reference.
   Check on the fixed fixture whether one node-level margin in the oriented
   validation metric could be expressed with the same keep interface and
   accounted runs. Record the prospective source of a frozen development-only
   margin, comparability with the existing arms, any added campaign cost, and
   the recommendation for the coordinator and author. The smoke roster stays
   at four arms. The check fits no margin on smoke outputs and makes no
   performance claim.
6. Seal the manifest and checksums, namespace and fixed-fixture records,
   identity and sidecar checks, roster and ledger counts, snapshot and audit
   readiness checks, host and lease records, resource projection and margin
   assessment, with an explicit PASS or exact failed check. Bind the reviewed
   engineering summary and seal digest before the author considers the
   separate production pre-declaration and launch note.

A missing or mismatched pin, unsupported policy, seed collision, data-boundary
breach, wrong state or pairing, protocol failure, cap/accounting violation,
failed required fixture or unchecked admission prevents launch or stops the
attempt. A SKIP of any required test is a failure. Preserve and report the
scene and unresolved coverage. Apply the R1-G1B-TIMEOUT proposal run budget
only when the campaign had the card to itself as defined in §3.

Shared-card budget hits or OOM, resets and host or transport losses follow
R1-CARD-SHARE. The 600 s LLM transport timeout triggers an infrastructure
STOP only. An infrastructure loss supplies no outcome. With
`max_infra_reruns=0`, any infrastructure loss stops the entire live attempt.
Only fixed fixtures exercise in-campaign reissue accounting.

Seal all run records, charges and attempt IDs. Before any authorized retry,
verify earlier IDs and bind the `d3c_prior_attempts/v1` receipt by SHA-256.
Publish the updated launch bindings with the new spec hash, attempt ID
and fresh output root. Rerun **all eight campaigns** on the same hardware
class, including campaigns that finished before the loss. Count held time
across attempts under §3. Wall time decides no acceptance or outcome.

[combined]: https://github.com/dowlingwong/Agent_paper_B/blob/90b3197ee5ab9eef916e6974d17680e4edc0c978/docs/r1/reviews/D3C_COMBINED_TIER_E_REVIEW_20261213.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/c0dc5297b07d5ab4546f1496d677de0a17fd1356/docs/r1/PLAN.md#11-december-2026-d--a4-predict-only-run-authorization-and-d3c-policies-author
[per-call-review]: https://github.com/dowlingwong/Agent_paper_B/blob/377c27b11b2d41d0ccef4b37d49a06100da79b96/docs/r1/reviews/D3C_PER_CALL_VERIFY_SEED_INDEPENDENT_REVIEW_20261212.md
[b1-b2-report]: https://github.com/dowlingwong/Agent_paper_B/blob/ed39b49290861d9a04e29e6f17ec989e0b663f8d/reports/20261212-d3c-b1-b2.md
[draft-review]: ../reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261212.md
