# Claude review: A5 predict-only signature draft

Task `local/20261208-01`. Branch `local-20261208-01-a5-signature-draft`, commit
`4a01d12530315934319e42a76031d8e5de26053a`. Its parent is main `207dd7fb`.

This review follows my reviews of `ee414a9b`, `617017c1` and `28fc6676`. The executable has since been reviewed
in `P4_A5_KERNEL_PINS_CLAUDE_REVIEW_20261208.md` and `P4_A5_CAPTURE_BIND_CLAUDE_REVIEW_20261208.md`.

Method:
- A fresh clone, using committed bytes only.
- No host path, sealed payload, label file or credential was opened.

## Checks

**1. The measurement binding matches Compute's bytes.**
- **Source manifest.** `dev-replay-measurement.json` (`b780654f…23f7`) cites the Compute manifest
  `docs/r1/reports/a5_four_arm_pinned_dev_20261208/captures/measurement-manifest.json` at `63d61341`. I hashed
  that file from `git show 63d61341:…` and got `83b10555…ecb6`, as cited.
- **Agreement with the manifest.** Each of the four arm entries equals the manifest entry field for field. There
  are two additions, `complete_path` and `dev_prompts_sha256`.
- **Agreement with the receipts.** For each arm, the SHA-256 of `captures/attempts/<arm>/complete.json` at
  `63d61341` matches the cited value:
  - A5 `ed8233df…`
  - Kev-0.8B `4d111a4f…`
  - Qwen-0.8B `31ed60be…`
  - Qwen-4B `c3ae9100…`

  Each receipt has `max_abs_error 0.0` and `n_compared 371`. Its `dev_prompts_sha256` and
  `dev_prompt_sha256`, authority `code_commit` and `inputs_sha256`, settings digest, reference-logits digest,
  GPU UUID, held device-hours and autotune record all equal the entry's values. `within_ceiling` is true.
- **A5 binds an earlier executable.** The A5 receipt binds `bd7c2189` and inputs `561c2e51`. The three controls
  bind `12789891` and inputs `1447c879`. The difference `bd7c2189..12789891` adds the three control settings
  files and runs the GPU-isolation probe in production as well as in measurement. A5's settings binding
  (`8c982ea8…`) is unchanged. The A5 measurement therefore stands for the bound executable.

**2. The tolerance.** `measured_max` = 0.0, so min(0.001, max(10 × 0.0, 1e-4)) = 1e-4. The note gives
`dev_replay_measured_max: 0.0`, `dev_replay_tolerance: 0.0001` and `dev_replay_tolerance_margin: 0.0001`. It also
gives `dev_replay_measurement_manifest_sha256: b780654f…23f7`, which is the bindable manifest that itself pins
Compute's `83b10555…`.
- `binding` at `12789891` requires 0 < tolerance ≤ 0.001 and passes 1e-4 to the dev check.
- The measured maximum and the manifest digest are informational. The runner does not check them.

**3. The note and PLAN materials.** The draft note's prose covers:
- the 13 arms;
- the host `ucrtasl`, account `zli538`, the reviewed Track P venv, and one RTX 6000 Ada per process;
- 4.2–9.9 held device-hours at 32,674 forecasts, with the 12 held device-hour reporting threshold under
  R1-NO-TIMEOUT;
- admission, the stop rules, the one retry after card loss, and the post-scoring check that the process holds
  CUDA only on the leased GPU (PID and UUID);
- the kernel-pin scope: the measured dev shapes, including Kev-4B `B=16, NB=7` and `B=3, NB=2`, with test and
  fold forecasts produced under the pinned settings, and that scope recorded at freeze;
- the inputs disclosure, including the test ledgers' search-seed outcomes;
- freeze before any test-label or evaluation release;
- equality of the prompt digests at freeze assembly.

The key block parses with `_key_block` without duplicates, and the draft dated-heading prose and the exact row
are present.
- **`code_commit` = `127898913820e203cf84acbc692bcd4817238ba7`.** This is right:
  - It is the executable reviewed in `a4cac9d8`, and it is already on main.
  - Its `r1/` tree equals that of main `207dd7fb` and of `4a01d125`, whose diff from `207dd7fb` is docs-only.
  - Its `INPUTS.json` hashes to `1447c879…`, which the note binds.
  - `binding` needs HEAD = `code_commit` in a clean checkout that is an ancestor of the published main. A clean
    detached checkout of `12789891` satisfies that after the note is published.
- No rebinding to the merge commit is needed.

**4. Suite and merge.** `4a01d125` touches four docs files only: the note draft, `PROTOCOL.md`, `MANIFEST.sha256`
and the new `dev-replay-measurement.json`.
- The package manifest passes 19/19 and the arm-pin manifest 23/23. `git diff --check` is clean.
- `test_trackp_p4_predict_only.py` gives 19 passed and 1 skipped (`torch`).
- **No fresh full-suite run is needed.** A docs merge is enough.

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

**MINOR-1. Put the bound evidence on main before signature.** Compute branch `compute-20261208-01-a5-four-arm`
(`63d61341`) is **not** an ancestor of main. The measurement JSON's `complete_path` files and the source manifest
exist only there. Merge `63d61341`, then `4a01d125`, before the note is presented. That way every digest the note
binds can be resolved on `main`.

**MINOR-2. The stop rule in the note prose contradicts the tolerance.** Line 24 says an attempt stops on "dev
replay error over 0.001". With the signed `dev_replay_tolerance: 0.0001`, the runner stops above 1e-4. Change it to
"dev replay error above the signed tolerance (0.0001; reviewed ceiling 0.001)". This is a docs-only edit. It
changes only the unsigned draft.

### NIT

1. When the note is published at `docs/r1/authorizations/trackp_p4_predict_only_20261208.md`, drop "draft" from
   its title. Its key block must change only `approved` and `signed_by`.

## Text the author signs (placeholders only for values computed at publication)

Key block:

```text
approved: true
run_id: trackp-p4-p2-a5-predict-20261208-a
code_commit: 127898913820e203cf84acbc692bcd4817238ba7
inputs_manifest_sha256: 1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f
scope: gate-source proposal features only; freeze before test label release
reporting_threshold_held_device_hours: 12
dev_replay_measured_max: 0.0
dev_replay_measurement_manifest_sha256: b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7
dev_replay_tolerance: 0.0001
dev_replay_tolerance_margin: 0.0001
signed_by: <author, date, in the coordinator session>
```

PLAN §10 row:

```text
| R1-P4-PHASE2-A5-PREDICT-ONLY | Use the signed P.4 phase-2 A5 predict-only authorization `docs/r1/authorizations/trackp_p4_predict_only_20261208.md` (sha256 `<signed-note-sha256>`). |
```

FINAL VERDICT: ACCEPTED WITH MINORS @ 4a01d12530315934319e42a76031d8e5de26053a
