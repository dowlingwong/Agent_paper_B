# compute/20261208-01 — D.3b A5-family dev-only replay measurement on Ada (three PASS, A5 STOP)

**for: coordinator**

**Task ID.** `compute/20261208-01` — D.3b first priority: Ada preparation, step 1 (admitted 8 Dec 03:00).
**Base.** `origin/main` `5766d5a092d496942997fb497d95d43d95ac63ba`; queue
`origin/coord/coordinator` `eeaf9281946dd96514a936180723327e32e9f7ea`; admission review
`review-20261208-a5-dev-replay-claude` @ `92f6e8c8` (ACCEPTED WITH MINORS @ `28fc6676`).
**Delivery branch.** `compute-20261208-01-d3b-dev-replay`; the tip is the branch tip named
in the Compute report on `coord/compute`. The three `driver.log` files ignored by the
repository-wide `*.log` rule are force-added in a follow-up commit on the same branch.
**Scope exercised.** Card step 1 only: the four full A5-family arms, **development rows
only**, `--dev-replay-only`, clean checkout `28fc6676`. No test proposal, table, ledger,
G.5 row, test label or evaluation value was read, and no campaign was launched.

## Result (five lines)

- **Three arms replay bit-identically.** `A5-kev-0.8b`, `A5-qwen3.5-0.8b-base` and
  `A5-qwen3.5-4b-base` each have **`max_abs_error = 0.0`** on the same **371** dev rows at
  batch 16, inside the 1e-3 ceiling.
- **STOP: the primary full arm `A5` (Kev-4b / pooled) has `max_abs_error =
  0.00427915704100959`**, above the 1e-3 ceiling. Its `complete.json` records
  `within_ceiling: false`; the predictor exited `2` with `STOP: development engineering
  replay exceeded 0.001; see aggregate receipt`. Per the card this is **reported, not
  retried**: no attempt-02, no start substitution, no second measurement run.
- **The deviation is A5-specific, not a generic bf16/batch-order effect.** The same dev
  rows, the same scored-prompt digest (`50961a5d…`) and the same batch-16 collation give
  exactly `0.0` on the other three arms, including the 4B Qwen control; only the primary
  Kev-4b arm differs.
- **Implication for the signature item.** Local's follow-up-3 formula is
  `tolerance = min(0.001, max(10 × measured max, 1e-4))`; A5's measured `0.004279…` makes
  that **0.001**, below the measured deviation. A live A5 `predict-only` replay under that
  note would therefore STOP. The A5 predict-only record (II-P5) and the arms freeze are
  blocked on an explanation or fix for A5; the three 0.0 arms are not affected.
- **Cost and host.** Four arms on four idle RTX 6000 Ada cards (0–3) on `ucrtasl` /
  `zli538`, driver 545.23.08; **0.04534 total held device-hours** (A5 0.01557,
  kev-0.8b 0.00689, qwen-0.8b 0.00694, qwen-4b 0.01595). All cards reported 0 foreign
  compute processes at start and end.

## Per-arm measurement

All four arms use the same scored dev-prompt digest
`50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473` (371 rows) and
`batch_size = 16`; the phase-2 reference digests differ only because they are per-arm
`calibrated/predictions.json` files.

| Arm | prepare `dev_prompts_sha256` | n | max \|Δp\| | within 1e-3 | `complete.json` SHA-256 | GPU | held device-h | verdict |
|---|---|---|---|---|---|---|---|---|
| **A5** (Kev-4b / pooled) | `19deafd5535a5fafd365861ae44a85657c811c0aa746101cece72b66248c4dfc` | 371 | **0.00427915704100959** | **no** | `80d4854248cb0e0d18118bcd0345d5dadb94931c3c79ed1a339012f7caa1f0e6` | 0 `GPU-9be33fd1…` | 0.015573 | **STOP** |
| A5-kev-0.8b | `f1ed96656895e93f79b892a193a0d5bfec0dac75f37057d70e702b23be90a07d` | 371 | 0.0 | yes | `88626e1a72384f19858c99277d4b64934cabb3aa939bd6b4e555357f0d601479` | 1 `GPU-aa340032…` | 0.006886 | PASS |
| A5-qwen3.5-0.8b-base | `298e893e90324623f747b7f7c4dc3c2fbbcb97cbcec2a76f1dbe50a4404b51bd` | 371 | 0.0 | yes | `b610259feab32b1297538b2ab6b5a61b20d1c7e30ff28c94457abb74cc3bf04d` | 2 `GPU-f439cca8…` | 0.006937 | PASS |
| A5-qwen3.5-4b-base | `11d8a2086e6ac692c3fe8116a9be4dc6022994a607b1bcea66a7b3f8c7fbc6e2` | 371 | 0.0 | yes | `fbf64e21f2d02c3987b8526f283cf77876c65564314d24e15c02742cfb69ff74` | 3 `GPU-5d61f1bc…` | 0.015948 | PASS |

The canonical manifest is `measurement.json` at this directory's root (schema
`compute_d3b_dev_replay_measurement/v1`); it carries the per-arm fields the card names
(prepare digest, `n_compared`, `max_abs_error`, `dev_prompt_sha256`, `complete.json`
digest, GPU UUID/card, held device-hours) plus the phase-2 reference digest, lease
timestamps and the authority block.

## What was run

The admitted command, exactly as carded, on the clean `28fc6676` checkout:

```bash
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY="$CODE/r1/scripts/htcondor/trackp_p4/p4_predict_only.py"
export AR_HARNESS_ROOT HF_HOME="$ASSETS/hf" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
CUDA_VISIBLE_DEVICES="$GPU_UUID" "$PY" -IB "$ENTRY" predict --arm "$ARM" --attempt 1 \
  --assets "$ASSETS" --harness "$AR_HARNESS_ROOT" --dev-replay-only \
  --dev-prompts-sha256 "$DEV_PROMPTS_SHA256"
```

The four `prepare-dev-replay` projections were staged and hash-verified first; the driver
`run_dev_replay_20261208c.sh` records the preflight (checkout, harness pin, 17/17
inference-module identity, four idle cards), runs the four arms in parallel on cards 0–3,
and writes a fail-closed `status`. `captures/host_capture_20261208c.txt` records the host,
Python, `uv 0.7.8`, checkout and harness commits, GPU UUIDs and the zero-byte GPU lock files (no held leases) at
`01:54:19Z`. The remote evidence bundle SHA-256 is
`3b692ba8b51fe66514d602be56ded37977eae210a0210e8855e487aaef615c21`.

## Attempts (failed ones preserved)

| Attempt | Run directory | Result |
|---|---|---|
| a | `run-20261208a` | All four `prepare-dev-replay` calls stopped on `git show a951e25c:r1/c3/arms.py` exit 128. Preserved. No GPU process, no attempt directory. The same checkout and command pass now (17/17 identity, four prepares). |
| b | `run-20261208b` | The predictor stopped at the environment freeze check with `STOP: [Errno 2] No such file or directory: 'uv'`: the detached tmux shell's PATH omitted `/home/zli538/.local/bin`. Preserved. No lease, no attempt directory, no GPU work. |
| c | `run-20261208c` | The measurement. `uv` on PATH; four predicts in parallel; `attempt-01` written once for each arm; three PASS and the A5 STOP above. |

Attempts a and b are engineering infrastructure failures **before** any lease or attempt
directory; they are not evidence attempts. Attempt c is the single measurement.

## Hashes that matter

| Item | SHA-256 |
|---|---|
| `measurement.json` (canonical manifest) | `5f64f0ea27e59498061a172f7c1378dde4398f94d6594bf532a84270ee624883` |
| driver `run_dev_replay_20261208c.sh` | `5053d13b0d2f9a87e408626ed44246dd17f04b709eef6ad6dacd2e1c3d4cf5e2` |
| host capture `host_capture_20261208c.txt` | `338fbbe5d968a48fdc602d636f98e4a896f9444ba7bbc49a186157ec88d9fe71` |
| common scored dev-prompt digest | `50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473` |
| A5 reference `phase2_predictions_sha256` | `114ed39eced2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f` |
| A5-kev-0.8b reference | `2730658c7758ab8c2421a3cc44fb0a315300f3300562718ba0cc8415115f1eb8` |
| A5-qwen3.5-0.8b-base reference | `5e02a6e8d24fa43edcd4852320264dbbdd91c5fdd0463b8795823874d00edafc` |
| A5-qwen3.5-4b-base reference | `f81c811f4b1bde5f59f38b94bb4d7281b7aa5a2be050304dbe1976d4cf0d1ed2` |
| `complete.json` per arm | table above |
| base / checkout / harness | `5766d5a09…` / `28fc6676…` / `897d83c8…` |

`captures/SHA256SUMS` covers every file under `captures/`.

## Tests and review

- **No repository code, spec, pin, note or signed file changed.** This is a host-side
  engineering measurement under the existing card; no `r1/tests` suite was run because
  there is no code diff to test. The measurement itself exercised the admitted runner and
  its own pin checks.
- **No label or test-proposal access.** The mode is `--dev-replay-only`; it refuses a test
  feature path and writes no predictions. The `complete.json` authority scope is
  `released development engineering only`.
- **Independent review: pending.** The coordinator routes it; this record is the candidate
  for review, not a result record.

## What happens next

1. Coordinator routes an independent review of this record, the manifest and the captures.
2. **Local investigates the A5 deviation** (checkpoint/temperature/batch/kernel) before the
   predict-only signature item. The follow-up-3 tolerance formula yields 0.001 for this
   measurement, below A5's 0.004279, so the live A5 replay would STOP. The three 0.0 arms
   are clean and can carry their measured values.
3. **Do not rerun A5 by Compute.** The card says a STOP above 0.001 is reported, not
   retried; any new attempt needs a reviewed change or a new authorization.
4. The official D.3b same-job smoke remains blocked on the campaign environment
   (`transformers`/`tokenizers`/`huggingface_hub`/`lightgbm` absent; report 83). Deepthought
   is available for the terminal audits; the HTCondor pool still advertises no free batch
   GPU (the four H200 on `g4401.nemo.privat` are in two Claimed/Retiring child slots).
5. The Gemma attempt-2 STOP stays with the coordinator/author; this round did not relaunch
   it.

## Decided alone

Used card step 1 and the admitted `28fc6676` checkout; added `/home/zli538/.local/bin` to
PATH for `uv` (host environment only); ran the four arms in parallel on four idle cards;
preserved attempts a and b instead of reusing their directories; did not retry A5 after the
protocol STOP; installed, patched and changed nothing in the code, spec, pins, signed files
or campaign environment.
