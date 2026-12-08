# Arms-frozen Run II — data-host assembly and record (8 December 2026)

**Task.** `compute/20261208-01`, card section "Run II admitted (8 Dec 16:00) — run now on deepthought".
**Base.** `origin/main` `0d15df339bccee37fb7d8f622904d4ee022ca755`; queue tip read at start
`origin/coord/coordinator` `92f87f7eec6ca90080aa2911a81a676100f75d61`.
**Host.** deepthought (data host). Ada was only the read-only private-artefact source.
**Package.** `docs/r1/proposals/arms_frozen_assembly_20261208/` at the base commit; run II as written there
and in `docs/r1/runbooks/DEEPTHOUGHT_T0_ARMS_RUNBOOK_20261123.md` §"Run II (resumed)".

## Result (five lines)

- **Run II PASS.** The rendered record is `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`, SHA-256
  `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`, rendered on the published checker
  commit `0d15df339`.
- **Both required checks PASS.** `check.sh` (strict `arms_freeze check` plus the A5/Supplementary step)
  returned `pass: true` and `EXIT=0`; `check_a5.py` returned `pass: true` over the 13 `-b` receipts and
  their two native bin-logit files.
- **`postfreeze-fields` PASS** (exit 0, empty stderr): amendment `ef35a349…`, A1/A2 constants
  `6cb2199b…`, D.3 constants pinned `4f5f686b…`; the fields file is `4f17d115…`.
- **The record was checked against the staged protected artefacts, not against the sources.** 82
  artefacts, 3 train/dev release receipts, 2 constants files and 1 amendment were rehashed; the 13 A5
  predictions are compared to the signed `-b` authority, counts and PRE-SELECT.
- **No prediction vector, test label or evaluation value is published.** The private prediction and
  bin-logit files stayed on the data host; only hashes and aggregate counts are in the record.

## Preconditions II-P1–P7

| # | Result | Evidence |
|---|---|---|
| II-P1 | PASS — fresh clone at the then-current `main` | `$C2 = 0d15df339bccee37fb7d8f622904d4ee022ca755`; `work/checker-commit.txt` (`f0bee898…`) |
| II-P2 | PASS — Run I carries over | `sha256sum --check` on the read-only `arms_t0_20261123` root: 47 entries, 47 `OK`, 0 non-OK (`captures/II-P2-sha256sums.txt`) |
| II-P3 | PASS — the same receipts open | `check` rehashed `receipts_rehashed: 3`, release roots sweep 1, sweep 2 and G.5 |
| II-P4 | PASS — author rows unchanged | record `decisions` binds R1-ARMS-DECISIONS (A3/A5CKPT/A5FOLD/SECONDARY), R1-T1-A5-DECISIONS (ARMS-T1FEAT) and R1-A4-STAGED-FREEZE (ARMS-SECONDARY); `postfreeze-fields` requires R1-POSTFREEZE-READS |
| II-P5 | PASS — P.4 A5 family sealed | 13 arms: four full, seven LONO, two LOSO; per-arm `complete.json` / `predictions.json` digests equal the signed run; `n_predictions` 4 × 6,658 and 684/596/600/585/610/637/684/541/1,105; two Qwen bin-logit files |
| II-P6 | PASS — delivery worktree | clone `paper` on `main`; `deliver` on branch `ops-arms-frozen-20261208` at `$C2` |
| II-P7 | PASS — amendment signed, frozen, binds units 1–2 | `C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` SHA-256 `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`; `frozen: true`, `frozen_utc: 2026-12-08T14:36:28Z`; fitter `ec0c8aa5…`, checker `2676cff8…` |

## Data-host assembly

Work roots on deepthought:

- artifact root `A=/ceph/dwong/paperb_arms_frozen_20261208/artefacts`
- features `SWEEP2_FEATURES=/ceph/dwong/paperb_arms_frozen_20261208/features/sweep2`,
  `G5_FEATURES=/ceph/dwong/paperb_arms_frozen_20261208/features/g5`
- work `W=/ceph/dwong/paperb_arms_frozen_20261208/run2-20261208a/work`
- interpreter `$PYA=/work/dwong/arms_t0_20261123/venv/bin/python3` (CPython 3.13.15, NumPy 2.4.4,
  SciPy 1.17.1)

The assembly followed the README sequence exactly: stage the 40 STATIC files and the 30 A3 files, stage
the 13 P.4 checkpoint trees with their temperatures and the 13 `-b` attempt-01 predictions/receipts plus
the two Qwen bin-logit files (Ada → deepthought, never through git), then:

```bash
"$PYA" -B -m r1.c3.arms_freeze postfreeze-fields \
  --constants-root "$A" \
  --constants docs/r1/reports/arms_t1_20261206/a1_a2_constants.json \
  --d3-constants docs/r1/reports/d3_g2_20261127/d3_constants.json \
  --amendment docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md \
  --out "$W/postfreeze-fields.json" > "$W/postfreeze-check.json"          # exit 0

"$PYA" -B - "$PACKAGE/record-draft.json" "$W/postfreeze-fields.json" \
  "$W/record.json" <<'PYTHON'                                            # exit 0
# update only the two post-freeze keys and refuse any key collision
...
PYTHON

"$PYA" -B -m r1.c3.arms_freeze render \
  --json "$W/record.json" --constants-root "$A" \
  --out docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md \
  > "$W/render-sha256.txt"                                               # exit 0

ARMS_PYTHON="$PYA" bash "$PACKAGE/check.sh" \
  docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md "$A" \
  /work/dwong/s2_release_20261123/release_sweep1_traindev \
  /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  /ceph/dwong/paperb_t1_release_20261206/release \
  "$SWEEP2_FEATURES" "$G5_FEATURES" "$W" > "$W/strict-check.json"        # exit 0
```

`check.sh` writes `$W/p4-supplementary.json` and `$W/p4-supplementary.sha256` before the strict check.
The rendered `record.json` (82045 bytes) is an intermediate; the Markdown record is the deliverable.

## Hashes

| Item | SHA-256 |
|---|---|
| published checker commit `$C2` | `0d15df339bccee37fb7d8f622904d4ee022ca755` |
| **rendered record** | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| `postfreeze-fields.json` | `4f17d115193b7222dba6e0f3ddaafe1c4ce790c04419ad4f922c53b13298ab32` |
| `postfreeze-check.json` | `317dbe51d173eb20225ea7a7d4dc6872109c19269735c7f7cda075ed2b1696e4` |
| `strict-check.json` (PASS) | `f2db8f6d9fe8982a8219d5a5ecc79ce30046599764c92cc292547117806c89aa` |
| `p4-supplementary.json` (PASS) | `57ea81eba7c2912d0cc1a8f80b5d9f5a9cc51077d822ab629a84566f81193857` |
| `p4-supplementary.sha256` | `46d61eac064c4ab1aabcbc3a6e5897021e07357eac2ea604884fa972e2827e8b` |
| `render-sha256.txt` | `1a5dccaa57ab3060dcb03974a1f3566d17473510750dc937909e196aef420708` |
| `checker-commit.txt` | `f0bee8984f8be4fce72aa7ef7929a0e15b12e585e2ee33c0ccf6687cd3ecfa6f` |
| II-P2 checksums | `46d0a3553640918f881c69973d64fc85e642e840d9507ed19000c168ab3700c3` |
| static artefacts manifest | `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116` |
| A3 entries | `8c2ca995395c97935669f1faff896ceff9f6447c906551c5b54a885ff55e9eed` |
| A1/A2 constants | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| D.3 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| constants fitter | `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef` |
| checker `arms_freeze.py` | `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd` |
| frozen amendment | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |
| G.5 tail-law amendment | `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` |
| S9 split-v2 amendment | `970d3e45b5177f0d9f6668e9495905e1878a4ffa8eab3d73c4df6b9292a3bea7` |
| A5 predict-only `-b` note | `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659` |
| predict code / inputs | `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` / `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| A5 recovery manifest | `01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4` |
| sweep2 features `build.json` / `configs.json` | `bbb2a95cef1edfb1e3767eb66b841c54626235b1e3b719529e4b53f37d3dda92` / `de6d63b5e06e541d97dcb2455f75c27649c6b3698e2a7ab4d7193868f1ab0f4d` |
| G.5 features `build.json` / `proposals.jsonl` | `9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4` / `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` |

Strict-check summary: `artefacts_rehashed: 82`, `receipts_rehashed: 3`, `constants_files_rehashed: 2`,
`amendments_rehashed: 1`, `code_commits` `282b8574…` and `eba246c2…`.
Supplementary-check summary: `pass: true`, 13 arms, `supplementary_files_rehashed: 15`,
`recovery_manifest_sha256` `01943d4a…`, `supplementary_sums_sha256` `46d61eac…`; each full arm replays
`371` dev rows at `max_abs_error: 0.0`.

## PRE-SELECT choices

The chosen pool/base and the chosen dev value are below (the full candidate grid per arm is in the
record's `preselect.dev_values`). Larger is better.

| Arm | Choice | Dev value |
|---|---|---:|
| A3 | `sweep2_only` | 0.1413617006 |
| A3@lono:digits_mlp | `sweep2_only` | 0.1393840822 |
| A3@lono:openml_breast_w | `sweep2_only` | 0.1585898184 |
| A3@lono:openml_climate | `sweep2_only` | 0.1636050880 |
| A3@lono:openml_credit_approval | `sweep2_only` | 0.1226372160 |
| A3@lono:openml_ionosphere | `sweep2_only` | 0.1537480985 |
| A3@lono:openml_sonar | `sweep2_only` | 0.1525710473 |
| A3@lono:tabular_mlp | `sweep2_only` | 0.1647332204 |
| A3@loso:MLAgentBench | `pooled` | 0.1295857586 |
| A3@loso:MLGym | `sweep2_only` | 0.2095846448 |
| A5 | `kev-4b/pooled` | 0.1471672061 |
| A5-kev-0.8b | `kev-0.8b/pooled` | 0.0958794782 |
| A5-qwen3.5-0.8b-base | `qwen3.5-0.8b-base/sweep2_only` | −0.0120012266 |
| A5-qwen3.5-4b-base | `qwen3.5-4b-base/pooled` | 0.1184028727 |
| A5@lono:digits_mlp | `kev-4b/sweep2_only` | 0.1378762492 |
| A5@lono:openml_breast_w | `kev-0.8b/sweep2_only` | 0.2114524140 |
| A5@lono:openml_climate | `kev-4b/pooled` | 0.1732354375 |
| A5@lono:openml_credit_approval | `kev-4b/sweep2_only` | 0.1797683147 |
| A5@lono:openml_ionosphere | `kev-4b/sweep2_only` | 0.2195513938 |
| A5@lono:openml_sonar | `kev-0.8b/pooled` | 0.1561435960 |
| A5@lono:tabular_mlp | `kev-4b/pooled` | 0.1851661488 |
| A5@loso:MLAgentBench | `kev-4b/pooled` | 0.1329638963 |
| A5@loso:MLGym | `kev-4b/pooled` | 0.2664779170 |

`secondary_arms`: `A5-kev-0.8b`, `A5-qwen3.5-0.8b-base`, `A5-qwen3.5-4b-base`.
`fold_arms`: `{"A3": "built", "A5": "built"}`.
T0 nodes: `digits_mlp`, `openml_breast_w`, `openml_climate`, `openml_credit_approval`,
`openml_ionosphere`, `openml_sonar`, `tabular_mlp`. T1: eight history-mode nodes from the G.5
tail-law/split amendments; the `autoresearch` suite is a recorded `STOP` (node 8 excluded).

## M5 recovery addendum (A5 `-b` finalizer)

The independent review `201d6ab5` M5 asked for attempt-1's recovery script and output-manifest hashes.
They are now committed under `docs/r1/reports/a5_predict_only_b_result_20261208/captures/`:

| Item | SHA-256 |
|---|---|
| attempt-1 script `a5_predict_b_seal_attempt1.py` | `dc31171e5cc539ba3dc099285df4dff50e1f40e8ae7ae335477ebb0874b06282` |
| attempt-1 output manifest `a5b-seal-attempt1-run-manifest.json` | `13185d16b3b247c0ab2d09ab593b3eda08c1fa0d454d7fd5116ff08844c3d776` |
| attempt-2 script `a5_predict_b_seal_attempt2.py` (= committed `seal_a5_b.py`) | `a8803d3654532fa54aecc667b20f52092530fd23a086e496d9b98f295129c4f4` |

The attempt-1 → attempt-2 diff is exactly two lines: the recovery output directory
`…T1358Z` → `…T1358Z-a2`, and the `rc`-file acceptance `== "rc=0"` → `in ("0", "rc=0")`. Attempt 1
wrote only into its own `…T1358Z` directory and its manifest is preserved; attempt 2's manifest and
private-tree sums show the private tree unchanged.

## Tests and review

- **Host checks are the test for this deliverable:** `postfreeze-fields` exit 0; `render` exit 0
  (`render.err` empty); `check.sh` exit 0 with `pass: true`; `check_a5.py` `pass: true`. The rendered
  record is `4818c70b…`.
- No repository code, signed file, pin, tolerance, budget, environment or release root changed.
  This branch adds the record, its check captures and the M5 recovery addendum only.
- No `r1/tests` suite applies to docs-only changes.
- **Review status: the rendered record, the Run II report and the check outputs need independent review
  before the author's freeze confirmation; this branch does not self-accept them.** The underlying
  inputs carry their own accepted reviews: `201d6ab5` (A5 `-b` result and staged draft, ACCEPTED WITH
  MINORS), `9855bc9b` (A§13 fill, ACCEPTED WITH MINORS), `51c3566d` protected-host receipt (pending
  review when this report was written).

## What happens next

1. Coordinator routes this branch for independent review: the rendered record `4818c70b…`, the PASS
   receipts `f2db8f6d…` and `57ea81eb…`, and the M5 addendum.
2. On acceptance the coordinator publishes the record and the freeze confirmation line to the author.
3. After the freeze: the official D.3b same-job smoke (Compute), then the D.3b launch line (author).
   Nothing else on the Compute queue is admitted before those.
