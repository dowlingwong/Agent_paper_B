# D.3c smoke authorization and pre-declaration drafts: independent tier-E review (2026-12-12)

Code-Commit: 8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
Verdict: CHANGES REQUIRED. Smoke authorization draft: no blocker in scope or policy, but text fixes S1–S8 are needed before the author signs it. Pre-declaration draft: ACCEPTED AS A DRAFT WITH FIXES P1–P5; it is signed after the smoke.

**Under review** (both files on `main` @ `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4`):

| File | SHA-256 at `8d7b1a3e` |
|---|---|
| `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` | `892b0cb6bbb8d1777c050bc21b6f48013ace32f6cd85022d3e7782036c562bab` |
| `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261212.md` | `2e2a5471633a03ffcd81feed94213a572c6f89daafef9bfc5b6320e989d25125` |

**Governing rows.** PLAN §10: R1-D3-ORDER, R1-D3C-SCOPE-Q1-Q8 (11 Dec (b)), R1-D3C-POLICIES (11 Dec (d)),
R1-STAGE-APPROVAL, R1-CARD-SHARE and R1-NO-TIMEOUT. PLAN.md has not changed between `c0dc5297` (the draft's
`[plan]` link) and `8d7b1a3e`.

**Sources.** `D3C_SCOPING_MEMO_20261127.md`, `D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md` (SHA-256 `7db7efe3…`,
recomputed), `d3c_sidecar_20261211/DEPLOYMENT_PINS.json`, `r1/c3/d3c_*.py`, and the D.3c reviews under
`docs/r1/reviews/`. These include `D3C_UNITS_BUNDLE_CLAUDE_REVIEW_20261211.md` (conditions 1–2, D3C-B3) and
`D3C_B1_B2_INDEPENDENT_REVIEW_20261212.md`.

**Method.** Fresh clones in a scratch directory: Paper B from GitHub at `8d7b1a3e`, and
`dowlingwong/autoresearch_harness` from GitHub, with pristine detached checkouts at `0af0a49c` and `100dd560`.
I read no credential file, label, test partition or evaluation value. I ran only the seed-namespace checker and
synthetic `r1/tests/test_d3c_*` tests. I started no host, lease, server or job.

---

## 1. Smoke draft against the smoke spec and the decided scope and policies

| Item | Required by | Draft | Finding |
|---|---|---|---|
| Smoke seeds outside every namespace | spec; R1-D3C-SCOPE | `mlgym_fmnist` 79,001/79,002; verify 79,201–79,520, law `79201 + 160i + 2(j−1) + p` | **PASS.** I reran `python3.11 -B -m r1.c3.d3c_namespaces` on the fresh clone: exit 0, `verdict: PASS`. The output is byte-identical to `docs/r1/reports/d3c_seed_namespaces_20261211.json` (`ca8bdb13…`). Blocks: smoke instances [79001, 79002] (2 seeds); smoke verify [79201, 79520] (320); production instances 71001–71036; audit 72001–72360; verify 73001–78760. The check covers 81 registry ranges, the D.3 reserved table and the sweep universe. The draft's law equals `d3c_namespaces.smoke_verify_seed`, with i=0 → 79201–79360 and i=1 → 79361–79520. A `git grep` for 79,0xx–79,5xx seed uses elsewhere in code and JSON finds none. The evidence path refuses smoke seeds structurally: `_instance_index` and C7 `instance_id` admit only 71001–71036. |
| Arms | spec; R1-D3-ORDER | A0, A2, A3, A5; A0 executes applicable duplicates with the strict keep rule and never verifies | **PASS** (Q2 (b); matches `HarnessCampaign.campaign`, which sets `execute_duplicates = arm == "A0"`, and A0 has no controller, keep rule or verify seeds). |
| Nodes | spec | `mlgym_fmnist` only; CIFAR-10 and Breakout need their own bound preflights before production | **PASS** (C5 `SMOKE_STAGE` forces `N.SMOKE_NODE`). |
| W and call cap | Q4 (a) | W = 20 and ≤ 80 charged calls per campaign; aggregates 160 and 640; skip = 1 call and 0 runs; verify ≤ 4 runs | **PASS.** |
| Memory | Q5 (a) | `history`, `manager_proposal/v2-diff`, `gemma4_31b` thinking off | **PASS.** |
| Baseline policy | R1-D3C-POLICIES | `counted_in_w` | **PASS on policy.** The spec's Budget row still reads "one shared start measurement per seed has a separate receipt and resource charge". The draft does not say that the signed policy supersedes that line (**S4**). |
| Verify-seed policy | R1-D3C-POLICIES | `per_call`; A0 verify-less | **PASS.** |
| Sidecar placement | Q6: (a), else (d) | Q6(a) on the TASL-2 card beside the worker; UUID agreement; measured worker reserve, sidecar peak, headroom and free-memory receipt; idle overlap; else seal and route Q6(d) | **PASS on route.** The draft does not state the admission inequality or the foreign-process bound (**S6**). It leaves open how the resident A5 sidecar interacts with R1-NO-TIMEOUT (2) (**S5**), and how a Q6(d) re-smoke is authorized (**S8**). |
| GPU-h bound | Q8; R1-NO-TIMEOUT (3) | 6.2 held GPU-h | **Arithmetic PASS.** `2 × 8 × (80 × 10.87 + 20 × 13.03 × 1.25) / 3600 = 5.313` plus staging `2 × 1500 / 3600 = 0.833` gives 6.146, rounded up to 6.2. The memo's upper-case basis is applied to all eight campaigns, A0 included, so the bound is conservative. The draft does not say that the 6.2 covers every held lease, including failed and infrastructure attempts, nor that reaching it is reported to the author at once (**S7**). |
| What is recorded | spec checks 1–5 | proposal handling (fixture §4.1), arm parity (§1, §4.4), accounting (§1, §4.4), audit readiness (§1 row), resources (§3), margin-reference desk check (§4.5) | **PASS**, with one exception: the fixture cannot run on the launch harness as written (**S3**). The margin-reference check goes beyond the spec and has no PLAN row. It is desk-only, adds no arm, fits nothing on smoke outputs and makes no claim, so it is acceptable as an engineering record. |
| STOP rules | spec; R1-CARD-SHARE; R1-NO-TIMEOUT | missing pin, policy, seed, data boundary, state/pairing, protocol, cap/accounting, fixture, admission; R1-CARD-SHARE infrastructure retry in a fresh attempt directory; wall time decides nothing | **PASS.** Add "a SKIP of a required test is a failure" (**S3**). |
| No production declaration or outcome claim | R1-D3-ORDER; R1-STAGE-APPROVAL | "records no terminal audit gain, arm-performance contrast or scientific verdict"; outputs stay outside training, tuning, selection and evidence | **PASS.** |

## 2. Pins recomputed against `8d7b1a3e` and the harness commits

**Paper code pins.** The pre-declaration names 33 path-hash pairs: 29 in the paper repository and 4 in the harness.
I recomputed every paper pin with `git show 8d7b1a3e:<path> | sha256`, and **all 29 match**. They are:

- the 13 module pins (§3.3);
- the 3 fixture files;
- the arms-frozen record, DEPLOYMENT_PINS, the seed record, both seed registries and the smoke spec;
- the 3 G.1b sigma files, the T1 train/dev summary and the 3 cross-host verdicts.

The bundle review's 27 pins (from draft `_20261211`) are all still present. Two of them changed as intended:
`r1/c3/d3c_runner.py` (the per-call C5 now pins `6cdd7e86…`) and `sweep2/t1_tasl/g5_features.py` (B1 now pins
`b857da40…`). The draft adds one new pin, `tests/trackg/test_trackg_d3c_verify_seed_provider.py`. `fixtures/d3c_fixed_smoke`: `shasum -c SHA256SUMS` gives 12/12 OK.

**Paper code candidate.** **FAIL, so P1 applies.** The pre-declaration binds `paper_code_candidate: 53f38821…`
with `paper_code_tree: 2d79dc06…`. That commit is reachable from main only through the merge's second parent, so it
is a pre-merge branch commit. Its tree does **not** carry the pinned `g5_features.py`: at `53f38821` the file hashes
`2f0b609b…` (pre-B1), while the draft pins `b857da40…`. It also lacks the B2 test fixes. The commit that carries all
29 pinned bytes is `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` (tree `671e3c268189aa21bb50940ccde5af531eafadc5`), a
first-parent commit on main. This is the re-binding that bundle condition 2 requires.

**Harness pins.** All **PASS**:

- Tree of `100dd560` = `43d9078b…` and tree of `0af0a49c` = `2f978b93…`.
- `c9d26a8d`, `62288404`, `3e257827`, `cbf7a003` and `0af0a49c` are all ancestors of `100dd560`.
- The 4 harness file pins match at `100dd560`.
- `0af0a49c..100dd560` touches only `campaign_v2_diff.py` and the new provider test.
- `cbf7a003..100dd560` touches only `campaign_v2_diff.py`, `controller_v2_diff.py` and tests. `runner.py`, `diff_support.py` and `noise_floor.py` are unchanged, and `noise_floor`'s imports (`gpu_identity`, `isolation`, `node_template`, `outcome`, `runner`) are untouched.
- Both harness commits sit on GitHub branches (`local-20261211-d3c-c123-integration` and `local-20261212-d3c-per-call-verify-seeds`), not on harness main. That is acceptable for a pinned commit, but the launch should fetch by SHA.

**Other values. PASS:**

- Previous draft `fb663aa9…`.
- Per-call review `4b155c9f…`, the same at `377c27b1` and on main.
- `a1_a2_constants.json` `6cb2199b…`.
- DEPLOYMENT_PINS `8f507a54…`, composite `a27ed3f1…` and temperature `1.0392511862253513`. The composite equals the digest the signed D.3b sidecar logged.
- A3 checkpoint `0f54e1ae…` and calibration `dcc60720…`, as in the arms-frozen record.
- `aa65bceb…`, the G.5 `receipt_sha256` in the arms-frozen record.
- The sigma_joint values equal `summary.json`.

Every 40-hex commit cited in either draft resolves. The only commit not on main is the `[b1-b2-report]` link
`ed39b492` (branch-only; informational).

## 3. Bundle-review conditions

**Condition 1 (D3C-B2: fresh clone, pinned harness, reviewer observed). Satisfied, observed here.**

The B1/B2 review (`D3C_B1_B2_INDEPENDENT_REVIEW_20261212.md`, ACCEPTED) root-caused both failures to file modes and
per-minor AST goldens. Its harness, however, was a local shared clone. I reran the tests independently on a fresh
GitHub clone of main `8d7b1a3e` (clean status) against a pristine GitHub checkout of harness `0af0a49c`
(clean status):

```
COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 AR_HARNESS_ROOT=<h0af> PYTHONPATH=. \
python3.11 -B -m pytest -q -p no:cacheprovider -rfEs r1/tests/test_d3c_fixed_smoke_fixture.py \
  r1/tests/test_d3c_outcome.py::test_accepted_harness_fixture_accounting_matches_c7
→ 6 passed in 3.19s (Python 3.11.5; no SKIP)
```

All `r1/tests/test_d3c_*.py` with harness `0af0a49c` give 161 passed and 1 skipped. The skip is the per-call
integration test, which needs a descendant of `dca9a396`. With harness `100dd560` they give 156 passed and
**2 skipped**: the fixed-fixture module and the C7 fixture-accounting test, which skip because
`HARNESS_HEAD != expected.json harness_commit (0af0a49c)`. Python 3.12 and 3.13 were not available with pytest on
this Mac, so only the 3.11 golden is observed here. The B1/B2 review observed 3.11.5, 3.12.8 and 3.13.4.

Consequence: the fixture may now be cited as smoke evidence **at harness `0af0a49c`**. As committed, it does not run
on the launch harness `100dd560` (**S3**).

**Condition 2 (re-bind `paper_code_candidate`/`paper_code_tree` to merged main and recheck the pins).** **Not yet
done** in the draft; the full analysis is in §2 and the fix is P1. The 29 pins are rechecked and match `8d7b1a3e`.

**D3C-B3 (state that C6 runs 10 audits when start == final). Satisfied** in pre-declaration §6: "C6 still runs all
ten matched audits and enforces `Y = 0`". This is confirmed at `d3c_audit.py:287-290`, where one `audit_tree` over
the 10 seeds is reused as the final runs. For clarity in the cost line, see P3.

**Carried worker minors** (C5-N1, C5-F10/11/12, C6-N2, C6-F5/7/8, C8-F2r, X-F2t) remain open. The pre-declaration
carries them as launch-readiness residuals (§3.2), which is acceptable.

## 4. Pre-declaration policy slots and run gating

- **Policy slots. PASS.** `baseline_policy: counted_in_w`, `verify_seed_policy: per_call` and
  `fixed_verify_call_index: null` match R1-D3C-POLICIES exactly. `separate_shared_setup` remains refused and
  `fixed_pair` is unselected.
- **No run without signed notes. PASS on the documents, procedural in code.** Both drafts read `approved: false`,
  and the pre-declaration also reads `frozen: false`. `smoke_receipt_sha256`, `launch_paper_commit` and `signed_by`
  are pending. No code parses either draft. C5 requires the `smoke_receipt` pin for the production stage and refuses
  smoke seeds there. However, C5's `r1_d3c_launch/v1` has no field for the signed note, so the "signed note exists"
  gate rests on Compute's check, as in earlier stages (**S2**).
- **Still pending in the pre-declaration:** the published launch commit; the smoke receipt and Q6 route; the
  smoke-backed GPU-h projection; staging and rehash of the protected A5 artefacts; the live-driver pin; the A5
  sidecar failure/fallback rule (**P4**); the review and signature of the pre-declaration and the launch note.

---

## Findings and required fixes

### Smoke authorization draft: fixes before the author signs

| ID | Severity | Fix |
|---|---|---|
| S1 | major (signature content) | Fill the code identities that are known now, so the author signs concrete bytes. Set `paper_commit: 8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` (tree `671e3c26…`) as the reviewed code base, and `harness_commit: 100dd560a3819853aebe2d366eca581e0bd3014a` (tree `43d9078b…`). In the §2 table, replace each `<pin>` whose bytes are already on main with "on main @ `8d7b1a3e`" and the 29-pin statement. Then list as the only coordinator-completable fields `launch_spec_sha256`, `independent_review_commit`, `launch_id_and_fresh_attempt_root`, the final fixture receipt, the host/runtime pins and the launch paper commit. State the condition on that commit: it carries all 29 pinned files byte-identical to `8d7b1a3e` and adds only the independently accepted units named in S2 and S3. |
| S2 | major (completeness) | Name the unbuilt live unit. Nothing on main instantiates `HarnessCampaign`. No main code builds the A2 (diff rule plus table prior), A3 (C4 to LightGBM) or A5 (`d3c_sidecar.make_prior` with a fallback prior) controllers. There is also no proposer manager client, sidecar lifecycle, TASL lease/placement driver, stub endpoint for fault injection, or seal of acceptance items 2–6. Add a row "D.3c smoke driver: `<pin>`, not yet built; independent tier-E review required before admission; implements only this note's scope". The driver should also take the signed note's path and SHA-256 as a launch input and refuse unless the note reads `approved: true`. |
| S3 | major (executability) | Reconcile the fixture with the launch harness. `test_d3c_fixed_smoke_fixture.py` and the C7 fixture-accounting test skip on `100dd560` (observed: 2 skipped). As written, §1 ("use the fixed fixture to show that two funded verify calls use two distinct pairs"), §2 ("verify the fixture … again on the final launch environment") and §4.1 cannot be met. State that the fixture receipt at `0af0a49c` (B2 PASS above) and `test_d3c_per_call_integration.py` at `100dd560` (one funded verify, 6 worker runs) are the current evidence. Add that a reviewed test unit must supply the "final fixture receipt `<pin>`" on `100dd560`, showing two funded verify calls with distinct pairs and the static-path fixture unchanged. Add to the STOP list: "a SKIP of any required test is a failure". |
| S4 | minor | Add a sentence that R1-D3C-POLICIES (`counted_in_w`) supersedes the spec's "one shared start measurement per seed has a separate receipt and resource charge". Each of the 8 campaigns charges its own baseline inside W. The start identity is shared across the four arms of a seed, and spec check 1's "shared baseline receipt" means the fixture receipt. |
| S5 | major (A5 accounting validity; author signs the reading) | Say how the run budget treats the co-resident A5 sidecar. Under Q6(a) the A5 sidecar is a compute process on the worker card. Read literally, R1-NO-TIMEOUT (2) would turn every A5 budget hit into an infrastructure failure, retried without limit, so an A5 proposal could never fail by budget while A0, A2 and A3 proposals can. Proposed text: "For R1-NO-TIMEOUT (2) and R1-CARD-SHARE, 'a card to itself' means no *foreign* compute process as classified by C8 (`card_processes`: own PIDs, i.e. this campaign's worker and its idle A5 sidecar, are not co-tenants). An A5 budget hit with only the own idle sidecar resident counts as the proposal's failure. Record per campaign whether the sidecar was resident, so arm parity of worker-card conditions is visible." |
| S6 | minor | State the Q6(a) admission rule as C8 implements it: admit iff free MiB ≥ measured worker reserve + sidecar peak + headroom, with no foreign process of unknown memory. Bind `max_foreign_processes`. C5's `admit_worker_card` and C8 default to 0, which is stricter than R1-CARD-SHARE (1). Either sign 0 as the smoke's conservative engineering choice (a busy card means wait, not STOP) or bind the value R1-CARD-SHARE allows. |
| S7 | minor | Phrase the bound as R1-NO-TIMEOUT (3) does: "6.2 held GPU-h is a reporting threshold covering all held leases of this note (staging, infrastructure-loss attempts and retries); reaching it is reported to the author at once; it stops nothing." |
| S8 | minor | Say how the Q6(d) branch is authorized. Suggested: the Q6(d) re-smoke runs under an addendum to this note that binds the card, its free-memory receipt and the re-projected bound. The coordinator publishes it after tier-E review, since Q6(d) is already decided. Any other change returns to the author. Also name the A5 failure rule exercised in check 3: `d3_sidecar_failures/v2`, under which lost means infrastructure, a malformed answer means fallback with `prior_unavailable`, and a pin mismatch means STOP. Name the fallback prior used in the smoke. |

### Pre-declaration draft: fixes before its later review and signature

| ID | Severity | Fix |
|---|---|---|
| P1 | major (bundle condition 2) | Set `paper_code_candidate: 8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` and `paper_code_tree: 671e3c268189aa21bb50940ccde5af531eafadc5`, or the later main commit that adds the S2/S3 units, if its 29 pins are unchanged. The present `53f38821`/`2d79dc06` is a pre-merge branch commit whose `g5_features.py` (`2f0b609b…`) differs from the pinned `b857da40…`. Update `base:`, "Desk base", the §3 lead-in and the §3.3 heading ("published base `c0dc5297b` plus per-call C5 candidate") to the merged commit. |
| P2 | minor (stale) | §3.2 says the full-suite publication gate "remains required before main". The code is now on main, and the per-call review records 89 = 89 FAILED/ERROR IDs with 0 new. Cite that comparison or the coordinator's gate record for `8d7b1a3e`. |
| P3 | minor | In §6, make the cost explicit: "when start == final, C6 runs the ten start-tree audits once and reuses them as the final audits (10 runs, not 20; D.3 runs none)". |
| P4 | major (pending; must be filled before signature) | Add the A5 sidecar failure/fallback contract that D.3 had (D.3 pre-declaration §6/§10; `d3_sidecar_failures/v2`): the fallback prior, `prior_unavailable` logging, STOP if more than 1 % of A5 forecasts come from the fallback, pin mismatch = STOP, lost = infrastructure. Also add the S5 "card to itself" reading. If either differs from D.3's signed treatment, it is an author item. |
| P5 | informational | Keep `smoke_receipt_sha256`, `launch_paper_commit`, `sidecar_placement` (the measured route), the GPU-h projection and `signed_by` pending until the smoke receipt is reviewed. Add "the smoke driver pin (S2)" and "the final fixture receipt (S3)" to §8's preconditions. |

No blocker was found in either draft's scope, policies, seeds or pinned bytes.

---

## Signature materials (for use after S1–S8 are applied and re-checked by diff)

**Signed-copy path convention** (matching `d3b_20261208.md`, `c3_a4_predict_only_20261211.md`, `hpo_ref_20261210d.md`):

- Path: `docs/r1/authorizations/d3c_smoke_<YYYYMMDD of signature>.md`.
- Content: a byte copy of the fixed, re-reviewed draft with only `approved: true`, `signed_by` and `signed_utc` changed.
- The coordinator-completable pins (S1 list) are filled in a separate launch-binding addendum,
  `docs/r1/authorizations/d3c_smoke_<YYYYMMDD>_launch.md`, after tier-E review of the driver, final fixture
  receipt and exact launch commit. Neither copy is placed in the launch checkout.

**PLAN row** (proposed text for §10; the coordinator records it on the author's reply):

> | R1-D3C-SMOKE | **The author signs the D.3c code-diff engineering smoke** (author, `<date>`, in the coordinator session: "<quoted reply>"). Under R1-STAGE-APPROVAL, R1-D3C-SCOPE-Q1-Q8 and R1-D3C-POLICIES, use the signed note `docs/r1/authorizations/d3c_smoke_<YYYYMMDD>.md` (sha256 `<signed copy>`), signed from the reviewed draft `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` (sha256 `<fixed draft>`; review `review-20261212-d3c-drafts-claude` @ `<this review commit>` and its re-check). Scope: `ENGINEERING_ONLY`; `mlgym_fmnist` instance seeds 79001 and 79002, verify seeds 79201–79520 (`per_call`), arms A0/A2/A3/A5, 8 campaigns, W = 20 (`counted_in_w`) and ≤ 80 charged calls each, `history` memory; TASL-7 RTX 4090 proposer, TASL-2 RTX 4090 worker with the A5 sidecar beside it (Q6(a)), else a reviewed Q6(d) addendum; paper code `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` (29 file pins), harness `100dd560a3819853aebe2d366eca581e0bd3014a`; 6.2 held GPU-h reporting threshold under R1-NO-TIMEOUT (3), covering all held leases, reported at once and stopping nothing. The coordinator may complete only the launch spec, the driver and final fixture receipt pins, the launch paper commit (all 29 pins byte-identical) and host/runtime pins, by a launch-binding addendum after independent tier-E acceptance; it then publishes the addendum (R1-AUTONOMY (3)). No terminal audit, Y, arm contrast or verdict; smoke outputs never enter training, selection or evidence analysis; no label, test or evaluation value is read. Any change of scope, arms, seeds, caps, policy or placement rule returns to the author. D.3c stays descriptive and optional. |

**One-line Chinese signature sentence** (fill in the fixed draft's sha256 after re-check):

> 签 D.3c 工程 smoke：按审阅稿 D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md（sha256 `<修订后稿件 sha256>`）执行，代码 8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4，harness 100dd560a3819853aebe2d366eca581e0bd3014a，种子 79001/79002（verify 79201–79520），A0/A2/A3/A5 共 8 个 campaign，6.2 卡时报告阈值（仅报告不停止），协调者在独立审阅后补齐启动绑定并发布 R1-D3C-SMOKE + 推 main。

(For reference: the pre-fix draft's sha256 is `892b0cb6bbb8d1777c050bc21b6f48013ace32f6cd85022d3e7782036c562bab`.
It must **not** be signed as is.)

FINAL VERDICT: CHANGES REQUIRED (smoke authorization: signable after S1–S8; pre-declaration: accepted as draft with P1–P5, signed after the smoke) @ 8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
