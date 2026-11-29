# P.4 after the fix-2 republication — official `p4_switch.py check` (PASS)

**Task:** `compute/20261129-17` (R1-P4-GUARD-FIX-2 (4)). **Base:** `origin/main`
`4123d469a7ec35f5e4838e1b71b219be741f82c5`. **Date:** 29 November 2026, 15:18–15:20 UTC.
**Verdict:** PASS. No launch and no scheduler submission: phase 1 is complete and phase 2 / A5 SFT
need their own authorisation and stage approval.

This record is a check of the published republication, not a new evidence run. It reads no label,
test or evaluation value and changes no `r1/` code.

## Published inputs

| Item | Value |
|---|---|
| Published note | `docs/r1/authorizations/trackp_p4_20261128.md`, sha256 `f7bd5e9d2d9da4ca5988658478adbc5a788ef98c93662b096678ee894fe1c913` |
| Signed spec commit | `8e72197097dca66e2749ca7e597aa9c53f837945` |
| Signed commit parent | `421559da246170f3dcc53a815f5151b58821d6fb` (second authority-guard fix, R1-P4-GUARD-FIX-2) |
| Signed commit scope | exactly one file, `r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json` |
| Spec blob in the signed commit | `f6217ed2d8f3dd04836ae33879f5601b621bd9e7` |
| Spec sha256 | `b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f` |
| Signature | `Good "git" signature for r1-p4-phase1-20261128 with ED25519 key SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8` |
| Code / paper pin in the note | `421559da246170f3dcc53a815f5151b58821d6fb` |

The signed commit is an ancestor of `origin/main` `4123d469`. It was verified from git objects with
the published `docs/r1/keys/allowed_signers`, not from the report of the signing round.

## Stage and inputs

The fresh stage was built on deepthought from the `4123d469` checkout:

```
python3 r1/scripts/htcondor/trackp_p4/p4_render_jdl.py \
  r1/scripts/htcondor/trackp_p4/p4_spec_ada_phase1_20261127.json \
  /work/dwong/p4_check_20261129/stage-ada-7 \
  --table /work/dwong/p4_relaunch_20261129/stage/ada-6b \
  --partition /work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev \
  --host-class ada_rtx6000
```

The `--table` directory supplied the three byte-identical pinned table files
(`proposals.jsonl`, `configs.json`, `build.json`); the partition supplied the receipted
train/dev label block and receipt. The render re-checked every pin.

| Input | sha256 |
|---|---|
| `proposals.jsonl` | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` |
| `configs.json` | `b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df` |
| `build.json` | `7f56619c2cc5ef2145ace44350baac3bc7906433e279a284e9627a2452e1b643` |
| `label_block.traindev.jsonl` | `6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a` |
| `RECEIPT.json` | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` |

| Stage | Value |
|---|---|
| Host / path | deepthought, `/work/dwong/p4_check_20261129/stage-ada-7` |
| Manifest | `STAGE_MANIFEST.json` sha256 `033019e5d22e8fef785e5817b56b80642880e9d4849c06f3d403f8999beb32e8` |
| Host class / launch | `ada_rtx6000` / `direct` |
| Arms | `kev-0.8b`, `kev-4b`, `qwen3.5-0.8b-base`, `qwen3.5-4b-base` |
| Projection | 20.57 GPU-h (plus 3.10 probe = 23.67, within the 40 GPU-h reporting threshold) |

## Official check

```
python3 r1/scripts/htcondor/trackp_p4/p4_switch.py check \
  --stage /work/dwong/p4_check_20261129/stage-ada-7 \
  --note docs/r1/authorizations/trackp_p4_20261128.md
```

Exit 0; the complete stdout is in `captures/p4_switch_check.json`:

```json
{
 "run_id": "trackp-p4-p1-20261122-a",
 "arms": [
  "kev-0.8b",
  "kev-4b",
  "qwen3.5-0.8b-base",
  "qwen3.5-4b-base"
 ],
 "note_sha256": "f7bd5e9d2d9da4ca5988658478adbc5a788ef98c93662b096678ee894fe1c913",
 "spec_sha256": "b1213009ec66ea71c340facb91cee9b0b23e0d4a1c8f107a9ddde404270e576f",
 "stage_manifest_sha256": "033019e5d22e8fef785e5817b56b80642880e9d4849c06f3d403f8999beb32e8",
 "host_class": "ada_rtx6000",
 "launch_kind": "direct",
 "projection_gpu_hours": 20.57
}
```

The check confirms: the note is byte-identical to `origin/main`; `approved: true`,
`label: ENGINEERING_ONLY`, `phase: 1`; P1–P8 PASS; the note and the staged spec agree on run id,
spec sha256, code pin, labels/receipt, source block, freeze, table pin, duplicate policy, split,
arms, grid, host class/config, image, versions, environment freeze, probe records, cap and harness
commit; the staged files and every direct descriptor are byte-identical to a fresh canonical render.

## After the check

No launch, no `submit`, no tmux/SSH job and no GPU was taken. `/work/dwong/p4_check_20261129` is a
read-only desk checkout used only for the stage and check. Phase 1 remains complete; phase 2 / A5 SFT
are blocked on their own authorisation and stage approval, not on this check. Under
R1-P4-GUARD-FIX-2 no `main` freeze is needed for P.4 runs.

## Files

| File | Content |
|---|---|
| `captures/p4_switch_check.txt` | raw check stdout, including the command, UTC stamp and `EXIT=0` |
| `captures/p4_switch_check.json` | the JSON verdict above |
| `captures/STAGE_MANIFEST.json` | the staged manifest |
| `captures/note_and_spec_sha256.txt` | published note and spec hashes |
| `captures/signed_commit.txt` | commit/parent/one-file scope/blob and signature verification |
| `captures/SHA256SUMS` | hashes of the captures |

No repository test suite applies: the branch is docs-only and no `r1/` file changed. The official
`p4_switch.py check` is the acceptance test for this card.
