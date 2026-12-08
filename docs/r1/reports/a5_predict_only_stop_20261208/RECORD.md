# A5 predict-only production — protocol STOP (8 December 2026)

**Task.** `compute/20261208-01` (D.3b first priority), last section "AUTHORIZED (8 Dec 11:50): A5 predict-only
production run — start now".

**Result.** **PROTOCOL STOP.** Four admitted full-arm attempts and one admitted fold attempt stopped with
`STOP: 'sha256'` (`KeyError('sha256')`) after scoring, before any `predictions.json`, `qwen-bin-logits.json` or
`complete.json` was written. Prediction vectors were computed in memory at `predictions()` (line 738) but were
never persisted; no prediction artifact, test label or evaluation value was produced or read. The four
production arms used **0.534046 held device-hours** (five attempts including the fold diagnostic: 0.556309).

**Authority and exact bindings.**

| Item | Value |
|---|---|
| `origin/main` at launch | `483a6f42594af3d638118c2db1be226c933b2cd0` (the signature merge) |
| signed note | `docs/r1/authorizations/trackp_p4_predict_only_20261208.md`, sha256 `52e6362ba674b5ccf101bf48544044dd315682b2c5482d2b245426c3de49d2fc` |
| `code_commit` | `127898913820e203cf84acbc692bcd4817238ba7` |
| `inputs_manifest_sha256` | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| run id | `trackp-p4-p2-a5-predict-20261208-a` |
| host | Ada `ucrtasl`, account `zli538`, cards 0–3 only |
| `authorize` | rc 0; `authorize.json` captured |

**What ran (all one process per leased card, `CUDA_VISIBLE_DEVICES` set to the leased UUID).**

| Arm | Card / GPU UUID | Start (UTC) | End (UTC) | Held h | Stop |
|---|---|---|---|---|---|
| `A5` | 0 / `GPU-9be33fd1-…` | 10:46:30 | 10:59:19 | 0.213556 | `'sha256'` |
| `A5-kev-0.8b` | 1 / `GPU-aa340032-…` | 10:46:27 | 10:49:41 | 0.054055 | `'sha256'` |
| `A5-qwen3.5-0.8b-base` | 2 / `GPU-f439cca8-…` | 10:46:27 | 10:49:45 | 0.054994 | `'sha256'` |
| `A5-qwen3.5-4b-base` | 3 / `GPU-5d61f1bc-…` | 10:46:34 | 10:59:15 | 0.211442 | `'sha256'` |
| `A5@lono:digits_mlp` (diagnostic, separate scratch root) | 1 / `GPU-aa340032-…` | 10:58:25 | 10:59:45 | 0.022263 | `'sha256'` |

The lease receipts record `stop_class: "protocol"`, zero foreign compute processes at start and end, and the
leased UUID. The diagnostic fold was run into
`/data1/zli538/paperb_d3b_dev_replay_20261208/debug-root-20261208a/...` so the production run root stayed
reconcilable; it reproduced the same stop.

**Root cause (deterministic, production path only).** In the pinned
`r1/scripts/htcondor/trackp_p4/p4_predict_only.py` (sha256
`99feab6ee636a4f6705cca68ea0860f835fcc5fdea6df99c36d6c73843487798`):

```text
670  source, settings, identity, source_pin = kernel_settings(inputs, source_arm)
...
703      source = inputs["tables"]["sweep2"]          # rebinds source to the table source
704      t0, _ = table("sweep2", source)
711      prompts, prompt_pins = prompts_for(..., source, ...)
...
757      extra["kernel_replay"].update(settings_sha256=source["sha256"], assignments=settings)
```

`inputs["tables"]["sweep2"]` has keys `extract`, `index`, `index_sha256`, `table`, `table_sha256` — no
`sha256`. Line 757 therefore raises `KeyError('sha256')` after the model forward. The `--dev-replay-only`
branch returns before line 703, which is why the four-arm development replay passed; the production path
does not. This is a code defect in the signed commit, not a card, image, input or infrastructure failure.

**Evidence captured.** `captures/predict-console.log` and `captures/predict-driver.log` (identical sha256
`d8274c41…`), the four `legs/*/stderr.txt` (each ends `STOP: 'sha256'`; sha256 in arm order `1b9e92e2…`,
`ac2f3f52…`, `b077e367…`, `8e8c7ed2…`), the four `legs/*/rc` (2), the five lease receipts, the `authorize`
output, the preflight GPU/apps tables, the driver script, and `captures/root-cause.json` /
`captures/code-lines-656-765.txt`. No completion or prediction file exists in either the driver root or the
production root (checked explicitly; the write sites are lines 763/770/784, after the failing line 757).
`captures/run-status.txt` still reads `RUNNING …`: the driver did not reach its aggregate block after the last
lane stopped; all lane logs and lease receipts are intact. The remote roots are preserved and no process or
tmux session remained when the worker reconnected; that remote condition is supported by the fresh-root
preflight and the attempt-1 receipts, not by a separate Mac-side process scan.

**Tests and review.** No repository code was changed by this record. The production run's own `authorize`
gate passed (`authorize.json` stores the binding fields; the schema has no separate `approved` field, which is
established by the sha-bound note it matches) and the preflight passed. The four-arm development replay set had
already passed: A5 was the pinned measurement at `bd7c2189` / inputs `561c2e51…`, and the three controls were
measured at `12789891` / inputs `1447c879…`; the set is 371/371 per arm, max |Δp| = 0.0. This is a STOP record;
the coordinator verifies it. It adds no code. The independent evidence review is `REVIEW.md` (verdict
`EVIDENCE SUFFICIENT`, minors F1–F7); the wording fixes applied in this revision are noted there.

The held-device-hour totals above are the lease receipts' `held_device_hours` values. Recomputing from the
second-resolution `start_utc`/`end_utc` gives 0.533888889 h for the four arms, about 1.57e-4 h lower because the
timestamps are truncated to whole seconds; the receipt values are the recorded measure.

**Disposition and next action (coordinator / author).**

1. This is a **protocol STOP**, so no retry is made. The four `attempt-01` directories are preserved and must
   not be reused. The single infrastructure retry in the note does not apply (no card loss).
2. A relaunch requires a code fix and a **new signed note** (or an authorised re-issue) with a new
   `code_commit` and the same or a new `run_id`; `authorize()` rejects the current note once the code changes.
   The arms, inputs, checkpoints, kernel settings and 0.0001 tolerance are unaffected.
3. Minimal proposed fix for the coordinator to card and review (rename the shadowing variable; keep `source`
   for the kernel-settings digest):

```diff
-        source = inputs["tables"]["sweep2"]
-        t0, _ = table("sweep2", source)
+        table_source = inputs["tables"]["sweep2"]
+        t0, _ = table("sweep2", table_source)
...
-        prompts, prompt_pins = prompts_for(rows, t0, t1, build, source, replay_root,
+        prompts, prompt_pins = prompts_for(rows, t0, t1, build, table_source, replay_root,
```

   A regression test should exercise the production branch far enough to read line 757 (or a static/AST
   check for the shadowing) so the same defect cannot recur. The four-arm dev replay does not cover it.
4. The `R1-D3B-ENV` overlay deliverable is separate and passed (see
   `docs/r1/reports/d3b_campaign_environment_20261208/RECORD.md`). D.3b still waits on the arms-frozen
   record and the same-job smoke; the A5 predict-only outputs are a freeze input, so this STOP is on the
   freeze → D.3b path.

**Decided alone.** Preserved the failed attempts instead of retrying; ran one fold diagnostic on a separate
scratch root to separate a full-arm-only fault from a common one; added the read-only `libgomp` probe to the
environment record (no install, no GPU); did not patch the signed checkout or start a campaign.
