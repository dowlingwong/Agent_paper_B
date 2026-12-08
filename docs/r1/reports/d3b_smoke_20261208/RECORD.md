# D.3b official nine-case same-job smoke — STOP before case 2 (acceptance pending)

> **Status update (8 Dec 18:23Z).** Attempt `d3b-smoke-eng-20261208c` **PASSED**
> all nine cases at `CODE_COMMIT ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`
> (receipt sha256 `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac`).
> The a/b STOP below is preserved as history; the acceptance record is
> [`RECORD_ATTEMPT_C_PASS_20261208.md`](RECORD_ATTEMPT_C_PASS_20261208.md).

**Task ID.** `compute/20261208-01` (D.3b first priority), card sections
"AUTHORIZED (8 Dec 17:10): run the D.3b official same-job smoke now" and
"RUN NOW (8 Dec 18:25): official D.3b smoke at CODE_COMMIT =
`e00be06169abf36a9e6d8cf181ab4f38991b3b45`".
**Base.** code `e00be06169abf36a9e6d8cf181ab4f38991b3b45`; `origin/main`
`59c34d2b79d792168cad8dc00f8bcd96546d7bd3` (docs-only descendant: the
launch-commit review); queue read at start
`origin/coord/coordinator` `a7575dc8978f8f4f2a6916c5567f54a1779fcd32`.
**Delivery branch.** `compute-20261208-d3b-smoke` (docs-only; parent
`59c34d2b`).

## Result (five lines)

- **STOP, acceptance pending. No case passed and no production campaign,
  proposer call or sidecar forecast was made.** The first attempt stopped at
  startup admission; the second stopped while writing the A3 reference, before
  the proposer or sidecar started. Both FAIL receipts are preserved.
- **Attempt `d3b-smoke-eng-20261208a` (card 0) failed on card occupancy:** a
  foreign process (PID 3411185, `/data2/jzhan744/bakery-work/.venv-gs/bin/python`,
  1,434 MiB) appeared on the leased card between the 17:00:16Z preflight and
  the 17:00:47Z startup check. It is another user's job; it was not touched.
  This is an infrastructure admission failure, retried once under a fresh ID.
- **Attempt `d3b-smoke-eng-20261208b` (card 1) failed on a deterministic driver
  defect:** `r1.c3.d3.d3b_smoke_fixture.a3_reference` returns the raw 30-column
  feature row, which contains NaN in columns 19 and 20; `_write_json` uses
  `allow_nan=False`, so `json.dumps` raises
  `ValueError: Out of range float values are not JSON compliant: nan` at
  `d3b_smoke.py:294`. The LightGBM booster's 12 raw values are all finite, and
  the A3 calibration itself is finite: only the serialized diagnostic feature
  row fails.
- **This is a code-path defect, not a retryable fault.** The review's MINOR m1
  named `a3_reference` as an unexercised production path; this is its first
  execution. Re-running the same commit on another card would fail at the same
  line, so no third attempt was made. A fix needs Local's code change, a fresh
  review/merge, and a new smoke at the new `CODE_COMMIT` (m7).
- **Resource use:** two lease-held windows of 85 s and 28 s (≈0.031 device-hour
  total); no job CUDA context and no GPU tensor work by our processes. Cards
  1–3 and 4–7 were empty at the final check; no Compose/HTCondor job was
  submitted; deepthought was not used.

## Attempts and preserved receipts

| Attempt | ID / output | Card | Window (UTC) | Outcome | Receipt SHA-256 |
|---|---|---|---|---|---|
| a | `d3b-smoke-eng-20261208a` | 0, `GPU-9be33fd1…6720be` | 17:00:35–17:02:00 | FAIL, case 1 startup: `official smoke needs an empty leased Ada card`; 0 cases passed | `e113afb37c0a865e46e6864ea502cf04367abf51c3c5cce6b58632776602595d` |
| b | `d3b-smoke-eng-20261208b` | 1, `GPU-aa340032…47a6f` | 17:02:55–17:03:23 | FAIL, case 1 startup: strict-JSON `ValueError: … nan` at `d3b_smoke.py:294`; 0 cases passed | `210386bb5b68e2aed5f13e7ec3febfc9b6a29b04b82db4dce5c0c410c01e8e8a` |

Both `SHA256SUMS` files verify (`receipt.json: OK`) and are preserved under
`captures/`. The FAIL receipts carry the authority fields they reached:
`arms_frozen_sha256 4818c70b…`, `campaign_environment_receipt_sha256
7aa7918a…`, `fixture_sha256 53f12674…`, `harness_commit 9bb41680…`,
`paper_commit e00be061…`; attempt b also records
`published_main 59c34d2b…`.

### Attempt b traceback (decisive lines)

```
File ".../r1/c3/d3/d3b_smoke.py", line 294, in startup
  _write_json(self.out / "a3-reference.json", self.a3_reference)
File ".../r1/c3/d3/campaign_chunk.py", line 55, in _write_json
  text = json.dumps(payload, indent=1, sort_keys=True, allow_nan=False, default=str) + "\n"
ValueError: Out of range float values are not JSON compliant: nan
```

The failure occurs after the signed overlay, the two artifact bindings, both
`check-learned` preflights and the A3 reference. The proposer and the A5
sidecar were never started; no `llm_call` was charged; no forecast was served.

### Read-only reproduction of the cause

`captures/diagnose_a3_nan.py` reads only the published synthetic fixture, the
frozen record and the frozen A3 artifacts; it opens no label, test or private
prediction. Output (`captures/a3-nan-diagnosis.txt`):

```
e1: matrix_shape=(1, 30) nan_feature_columns=[19, 20] n_nan=2
e1: booster_raw_nan=0 booster_raw_finite=12
e1: strict_json=ValueError: Out of range float values are not JSON compliant: nan
fresh_e2: matrix_shape=(1, 30) nan_feature_columns=[19, 20] n_nan=2
fresh_e2: booster_raw_nan=0 booster_raw_finite=12
fresh_e2: strict_json=ValueError: Out of range float values are not JSON compliant: nan
```

Two columns are legitimately missing for the synthetic `digits_mlp` fixture
(LightGBM accepts NaN), but the strict evidence writer does not. The fix must
preserve the no-NaN evidence rule (for example encode the diagnostic feature
row as `null`s, or omit the raw feature row and keep the finite probability
vector); it must not relax `allow_nan=False`.

## Preflight (all passed before dispatch)

Scratch clone `pre-e00be061`, clean at `e00be061`; harness
`9bb416805175149eb87b71f28d77530572aa4bce`, clean.

| Check | Result | Capture |
|---|---|---|
| P4 import (`yaml`, `torch`, `learned`, `d3b_smoke_reference`) | rc 0, torch `2.6.0+cu124` | `preflight-20261208a/p4-import.*` |
| `-m r1.c3.d3.learned --help` in the P.4 interpreter | rc 0 (`P4_ENTRY_RC=0`) | `preflight-20261208a/p4-entry.*` |
| Campaign import `r1.c3.d3.d3b_smoke` under shim:overlay | rc 0 (`CAMPAIGN_IMPORT_OK`) | `preflight-20261208a/campaign-import.*` |
| `test_d3_learned.py -k frozen_a5_uses_sft_input` in the P.4 venv | **1 passed, 10 deselected** (not SKIP) | `preflight-20261208a/torch-test.*` |
| `bash -n` on `run.sh` | rc 0 | run scripts |
| `sha256sum --check --strict` on the 40-entry `STATIC.sha256` | 40/40 OK | host capture |
| `load_a3` / `bind_a5` against the frozen record and staged tree | OK; A3 digest `a5ca8500…7bc0f523`, A5 digest `a27ed3f1…4caea0e` | host capture |
| host config `r1/scripts/configs/trackp_ada_v1.json` | `bb0c7251…fa908` (matches the P.4 pin) | preflight log |
| base `assets/models/qwen3.5-4b-base` | 13 files; `config.json ddc63e1c…`, `tokenizer.json fe000e3e…` match the deployment pins | preflight log |

## Frozen bindings and host state

| Item | Value |
|---|---|
| code commit | `e00be06169abf36a9e6d8cf181ab4f38991b3b45` |
| published main at attempt b | `59c34d2b79d792168cad8dc00f8bcd96546d7bd3` (launch-commit review added; code tree unchanged at `e00be061`) |
| arms-frozen record | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| environment receipt | `docs/r1/reports/d3b_env_receipt_launcher_20261208/campaign-environment-receipt.json` `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| fixture | `53f126747d29523aeadc9d42fc059db121309b6c3e20c13426b0727e0c3c97c5` |
| campaign manifest | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| deployment draft | `576d88dd130f012b027e479b632d9ddbd1a01bbcd185f9a5e618b478b3c5ed26` |
| staging artifact root | Ada `/data1/zli538/paperb_arms_frozen_20261208/artefacts` (report 108: 203 files, 1,420,488,049 bytes; rehash PASS) |
| offline tokenizer cache | `/data1/zli538/paperb_p4_20261129/runs/p4-fix2-labelfree-20261129-g/hf/hub` |
| Ada host/user | `ucrtasl` / `zli538`; driver `545.23.08`; RTX 6000 Ada 49,140 MiB |
| final cards | 0–7 at 5 MiB / 0 %, no compute applications; `cpus-64-79` and `gpu0–7` locks free; no `d3b-smoke-eng` tmux of ours |
| deepthought / TASLs / pool | not used in this round |

## Journal and job records

| Event | Key | Remote ID / evidence |
|---|---|---|
| intent | `d3b-smoke-eng-20261208a` | recorded before launch |
| submitted | `d3b-smoke-eng-20261208a` | `tmux:d3b-smoke-eng-20261208a pane_pid 3407413`; run dir `/data1/zli538/paperb_d3b_smoke_20261208/d3b-smoke-eng-20261208a`; card 0 |
| intent | `d3b-smoke-eng-20261208b` | recorded before the retry |
| submitted | `d3b-smoke-eng-20261208b` | `tmux:d3b-smoke-eng-20261208b pane_pid 3421771`; run dir `/data1/zli538/paperb_d3b_smoke_20261208/d3b-smoke-eng-20261208b`; card 1 |

No other Compute intent, HTCondor request, lease or tmux session of ours was
active. The pre-existing rehearsal sessions and `-a` A5 roots were not
re-entered or reused.

## Checks, review and limits

- Both FAIL receipts were written by the driver and the driver's own
  `SHA256SUMS` verifies; no PASS is claimed. The `a3-reference.json` was never
  written (the write is the failure point), so there is no partial reference.
- Attempt b's `lease.json` records `co_tenants: {count: 0}` on card 1 and the
  full CPU affinity 64–79; `gpu-samples.jsonl` is preserved.
- Attempt a's foreign PID was **not** signalled, inspected beyond
  `nvidia-smi`, or otherwise touched. It had left card 0 by the final snapshot.
- **Independent review: pending.** This is a STOP record; Compute does not
  self-accept it. The coordinator routes a fresh reviewer for the disposition
  and the root-cause fix scope before any re-run.
- No test label, evaluation value, T1/G.5 label, sealed tree or private
  prediction vector was read or printed. The diagnosis reads only the
  synthetic fixture, the frozen record and the frozen A3 booster/calibration.

## What happens next

1. **Coordinator:** treat this as a STOP on the official-smoke line, not a
   launch failure of D.3b. Card Local to fix `a3_reference` serialization
   (no-NaN evidence encoding, or drop the raw feature row) and add a test that
   executes the production `startup` path through `a3-reference.json` with a
   NaN-bearing synthetic feature row; review, merge, and post the new
   `CODE_COMMIT`.
2. **Compute:** do not re-run on `e00be061`. After the new code commit and the
   coordinator's dispatch, run a fresh `d3b-smoke-eng-20261208c` under the same
   preflight and isolation rules; the a/b receipts stay as evidence.
3. **D.3b launch** still waits for the accepted nine-case smoke receipt and the
   author's launch line. No launch authority is granted by this record.
4. The launch-note draft should not cite a smoke PASS yet; it needs the fixed
   code commit and the new receipt.

## Decided alone

Retried once with a fresh engineering ID on an empty card after attempt a's
foreign-process admission failure (infrastructure, same command, new output
directory, failure preserved). Stopped rather than retried on attempt b because
the failure is deterministic code, not card/host loss. Ran only read-only
diagnosis with the synthetic fixture and frozen A3 artifacts; did not patch the
driver, relax JSON strictness, reuse an attempt ID, or touch another user's
process.
