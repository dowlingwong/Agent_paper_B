# local/20261216-09 — §4A F/X/L live binding, no live M, frozen reduced-X fit script DELIVERED (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261216-09` (P0, tier 2; initial card plus 05:45 update and first fix of returned `local/20261216-08`).
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6` (branch base is the accepted card 04 components at `00cad53e5`); `origin/coord/coordinator` `d7477a55c6ccecbd277be3818b9c132c3d5d26e4`; `origin/coord/local` `f2ac1814edfbb884a79fb0d36f736fdfd83c40b0` (after the card 08 fix report).
- **Next action stated before the work.** Fix returned card 08 (done separately at `1212d71f2`), bind live F/X/L to the released controller with the accepted branch (M omitted, donor code offline only, no shadow donor calls), add the frozen reduced-X fit command, prove with synthetic campaigns and run one matched full suite on the final code.

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-09-live-binding` @
  `2a3937794e9222dad44868b4065ff36046ae1e9e` (tree
  `16d58e89ff94e88e9ce23fe11d7c526f39bf509a`), fast-forward from `73ed810eb` on the accepted
  card 04 components; pushed and advertised SHA verified. Files: `r1/c3/a4_live_binding.py`
  sha256 `4ba0c030c17d4e325025addb1ba64285ddb1f717d7ae40ac9cfa41833b533b41`;
  `r1/c3/a4_reduced_x_fit.py` sha256
  `3eab25a487d8037f6b29c3bf3c5eb491e4f5f85e08e33d88b746daca4e02ca8c`;
  `r1/c3/live_ablation.py` sha256
  `f100ce7d6b7faee10bc6f8e9ba73b29b355ca03ba70604ecca6be6e56e0163ac`;
  `r1/tests/test_a4_live_binding.py` sha256
  `830f922b4e69e036156b7fb95cac9fb486eda6d2f8a5dd99ba9780d653ea3c90`;
  `r1/tests/test_a4_reduced_x_fit.py` sha256
  `48b40cae4049415aa7827be7b40c9e8d1da2ed7ad9869425226c17ee2a7d060c`.
- **Live binding (accepted branch).** Live arms are **F, X, L** (T optional helper only); live
  **M is omitted/refused**, donor code remains in `live_ablation.DonorBank` marked **OFFLINE
  RECORD ONLY**, and no shadow donor call exists. F and X use the released
  `D3SidecarRuleController` unchanged with only the prior substituted: F = actual-edit sidecar
  forecast with temperature 1.0392511862253513 applied exactly once to the non-inert bins
  (bin zero preserved); X = supplied context vector; T optional task mean; L = released
  `LadderController` with pinned G2 constants. Operational A5 filter/noise/prior moments/
  index/price/posterior/retention/verification access (verify_runs=2, four charged runs) are
  inherited unchanged. `SharedRuleLayer` is labelled replay-only.
- **Ledger, shadow and loss handling.** Before every controller decision/action a hash-chained
  ledger record is sealed; X calls the sidecar on the actual edit only **after** that action
  record is sealed, for an isolated shadow record, and the shadow result never enters the
  policy, proposer or returned `ControlDecision`. `SidecarLost` propagates in every live arm
  alike (released infrastructure handling). Tests prove equal supplied vectors give
  identical actions, verification configuration, charges/keeps over a synthetic campaign; one
  changed vector first differs at that decision; F matches the released A5 path with the
  calibrated vector; changing shadow sidecar vectors leaves policy decisions identical; LADDER
  uses released `LadderController` and G2. Temperature is applied once and bin zero preserved.
- **Frozen reduced-X fit command (hand to Compute).** `r1/c3/a4_reduced_x_fit.py` reads the
  pinned 757-row Sweep 2 training roster (`manifest dd10715a…`, absent historical
  `exclusions.jsonl` recorded not synthesized), parses all pre-action reduced-X fields, fits
  `ContextModel` once with `mode="reduced"`, `k=20`, shrinkage 10, and writes `model.json` +
  `fit_receipt.json` with input/model digests; no score, comparison, tuning, validation map or
  model service. From a full clone at `2a3937794e9222dad44868b4065ff36046ae1e9e`:

```sh
PYTHONDONTWRITEBYTECODE=1 /home/dwong/anaconda3/bin/python3 -B -m r1.c3.a4_reduced_x_fit \
  --roster /ceph/dwong/qwen4_20261206/roster-decision-20261207 \
  --out /work/dwong/paperb/a4_reduced_x_v1/attempt-01
```

  Fresh output directory; one attempt, no automatic retry, partial output preserved on failure.
- **Focused tests.** With the harness env, Python 3.14.5 venv:
  `PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_a4_live_binding.py r1/tests/test_a4_reduced_x_fit.py`
  → **10 passed, 0 failed** (5.01 s). Reduced-X tests cover prompt parsing, 757-row single fit,
  model/receipt hashes, no score/tuning fields, one-attempt refusal, missing optional
  exclusions and altered mandatory roster files. Focused tests are synthetic campaigns and
  fake sidecars only; no real campaign or model service ran.
- **Matched full suite on final code.** Base receipt at `00cad53e5` (parent of this branch):
  269 failed / 5,106 passed / 161 skipped / 57 errors / 61 subtests in 1324.80 s, log
  `card04-00cad53e5.log` sha256 `8479a5e2256b342f6bfbac9b63285cabb68e11fa90f39a1e67a03489a1e2d7f5`.
  Final candidate `2a3937794`: **269 failed / 5,116 passed / 161 skipped / 57 errors / 61
  subtests in 1287.16 s**, log `card09-2a3937794.log` sha256
  `fc29aa2151edb0de95c875780b259c54fba89bd631b1b7cecc81d433897433c9`. Sorted FAILED/ERROR
  IDs identical: 326 IDs, sha256
  `b91dece4059598b28c6a0aecb4f243e812729079b41b9ecd405ec91dccd9c078` for both base and tip;
  new/missing lists empty (sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`);
  +10 passed is exactly the new tests; zero new failures, zero missing IDs. Same Python 3.14.5
  venv, harness env, BLAS threads=1, TMPDIR under the suite workspace as the matched base
  receipt. Job `bash-4313642a518f4a7c` completed; preserved non-final logs are labelled
  WRONG-CWD/OUTSIDE-TMP/OLD-TIP-partial and were not used as the matched receipt.

## State

- No Local job active; no remote job/submission/billing ID created. Task slot clean at
  `2a3937794e9222dad44868b4065ff36046ae1e9e`; matched base slot clean at the same tip; report
  slot carries this report and pending `-03A`/`-05` reports. Local branches remain 20/20.
- Card 08 fix is on `local-20261216-08-leadingones-scorer` @
  `1212d71f23b483937def40c8380ec95b2eab30a6` (reported separately); card 07 collector fix
  `d5caed2a0` already unblocked compute -06 A. D.3c remains P2.
