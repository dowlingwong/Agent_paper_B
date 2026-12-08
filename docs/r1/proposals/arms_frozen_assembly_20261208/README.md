# Arms-frozen pre-assembly

`local/20261208-03` · published base `c67cbd9dde1fb22af15564544f86ff143c65e0f8` · unsigned draft

[record-draft.json](record-draft.json) carries ten A3 entries, thirteen A5-family
checkpoint/temperature/PRE-SELECT entries, A0/A1/A2 rule bindings, the seven
paired D.3 nodes, and the eight admitted history-mode T1 nodes. Its 96 T1
instance IDs come from the committed P3 split v2 and the reviewed G.5 fit's
node set. Compare this metadata with the frozen G.5 table's instance coverage
on the data host. The record includes the G.5 tail-law and split amendments,
the historical Track P disclosure, the Qwen bin-token definition and the
scope of the dev kernel replay. The preregistered leave-one-suite-out report
carries the `suite:autoresearch` STOP. The MLAgentBench and MLGym fold pins
are preserved. The learning curves are a secondary development diagnostic.

## Scope and prerequisites for rendering

- Under [R1-A4-STAGED-FREEZE](../../PLAN.md#8-december-2026-a--a5-predict-only-d3b-campaign-environment-and-a4-staged-freeze-author),
  this record freezes A3 and the full A5 family for D.3b. `ARMS-SECONDARY`
  cites that row and the three full-population A5 controls fill
  `secondary_arms`. A4 has its own amendment, authorization and
  supplementary freeze before test-label or evaluation-value release.
  Bind both record hashes at test release if A4 freezes in time. Otherwise
  disclose the omission at release. The signed row bars later additions.
- Run II precondition II-P7 uses the A§13 block published at `c67cbd9d`,
  with `frozen: true`, `frozen_utc: 2026-12-08T14:36:28Z`,
  `signed_utc: 2026-11-23T23:36:56Z` and SHA-256
  `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`.
  The status line records units 1–2 filled and units 3–5 pending. The
  [D.3b launch draft](../d3b_launch_prep_20261208/freeze_inputs.draft.json)
  binds this digest in both amendment fields. Run `postfreeze-fields` from
  the published checkout to regenerate the record's amendment and rule-arm
  fields. Before test release, bind units 3–5 through the A§12 item 22
  CONFIRM route.
- A5 predict-only run A ended in the [production protocol STOP][a5-stop].
  The [signed reissue B note][a5-b-note] (SHA-256
  `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659`)
  and `R1-P4-PHASE2-A5-PREDICT-ONLY-B` bind caller
  `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` for
  `trackp-p4-p2-a5-predict-20261208-b`. Compute recorded 13 completed
  arms and recovered the aggregate seal after the driver finalizer hung.
  The draft takes the thirteen prediction and completion digests, two
  bin-logit digests and four dev prompt comparisons from the
  [recovery manifest][a5-b-result] (SHA-256
  `01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4`).
  The [independent tier-E review][recovery-review] at `201d6ab5` accepted the
  recovery and staged draft with minors. Run the protected-host receipt and
  file checks below before presenting these bindings for freeze confirmation.
  Compute recorded all 13 arms under `attempt-01`. The arm pins retain
  the original P.4 training and calibration provenance.

## Review chain for A§13 units 1 and 2

The [published post-freeze reads amendment](../../authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md)
binds `constants_fitter_sha256`
`ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef` and
`arms_freeze_sha256`
`2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd`.
The [independent A§13 review](../../reviews/POSTFREEZE_A13_FILL_CLAUDE_REVIEW_20261208.md)
verified both digests on main and accepted the fill at `9855bc9b` with minors.

- The [original post-freeze units 1–2 review](../../reviews/POSTFREEZE_UNITS12_REVIEW_20261123.md)
  accepted the post-freeze behavior at `76c1bcb3`, before the G.5 changes.
- The [G.5 tail-law consumers review](../../reviews/G5_TAILS_CONSUMERS_REVIEW_20261127.md)
  accepted the consumer changes at `94b1decd`. The [S9 split v2 review](../../reviews/G5_S9_SPLIT_V2_REVIEW_20261127.md)
  accepted the integrated implementation at `27aa4470` and recomputed both
  code pins. The [signed G.5 tail-law amendment](../../authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md)
  binds those same bytes.
- The [T1 arms fits review](../../reviews/ARMS_T1_FITS_REVIEW_20261206.md)
  recomputed both digests from the fit checkout `282b8574`. The
  [A3 environment review](../../reports/a3_env_check_20261130/REVIEW.md)
  verified the checker digest at the signed implementation `8af98215`.

## Data-host assembly after the prerequisites pass

From a fresh clone of published `main`, do Run II preconditions II-P1–P7 in
the [deepthought runbook][run-ii]. Use the delivery worktree at the published
`$C2` that contains this reviewed package, the frozen amendment and the signed
reissue B note. Record the full `$C2` SHA. Set `PACKAGE` to the absolute path
to this directory in that worktree, `ARTIFACT_ROOT` to the private common
root, `WORK` to a new private scratch directory, and `ARMS_PYTHON` to the
Run I interpreter on deepthought. Stage the signed feature-only Sweep 2 and
G.5 table files under `SWEEP2_FEATURES` and `G5_FEATURES` respectively. Use
`p4_predict_only.inputs_manifest` for their exact file names and SHA-256
values. The check verifies those bytes at the supplied deepthought paths.
Fetch first so that `origin/main` is current. Existing sealed roots are input
sources.

1. Copy the metadata files preserving their repository-relative names under
   `ARTIFACT_ROOT`. `STATIC.sha256` covers 22 arm pins, 13 PRE-SELECT files,
   the A3 entries, both constants files and both predict-only manifests.
   Verify the source and artifact hashes.

   ```bash
   set -euo pipefail
   sha256sum --check --strict --quiet "$PACKAGE/STATIC.sha256"
   while IFS= read -r entry; do
       src=${entry#*  }
       dest="$ARTIFACT_ROOT/$src"
       if [[ -e "$dest" || -L "$dest" ]]; then
           cmp -- "$src" "$dest"
       else
           mkdir -p -- "$(dirname "$dest")"
           (set -o noclobber; cat -- "$src" > "$dest")
       fi
   done < "$PACKAGE/STATIC.sha256"
   (cd "$ARTIFACT_ROOT" && sha256sum --check --strict --quiet "$PACKAGE/STATIC.sha256")
   ```

2. Stage the A3 model, calibration and predictions from the reviewed
   `arms_t1_20261206/` root at the paths in the ten A3 entries. Stage the
   thirteen original P.4 `stage_s/best` directories and
   `calibrated/temperature.json` files at their recorded `out/` paths.
   Keep the D.3b consumers' artifact-root containment checks in force.
   Rehash A3 against its reviewed archive manifest. For A5 use the exact
   selected run in each pin, including the primary A5 attempt 02.

3. On the protected data host, reconcile exactly one authorized successful
   attempt per A5-family arm from `trackp-p4-p2-a5-predict-20261208-b`.
   Match the reviewed recovery manifest to the commit and SHA-256 in
   `p4_predict_only.recovery_manifest`. From each `<arm>/attempt-01/`
   directory beneath its `recovery.private_root` on Ada, stage unchanged
   `predictions.json` and `complete.json`, plus `qwen-bin-logits.json` for the
   two Qwen controls, at the draft paths under `a5-predict-only/<arm>/`.
   Use the protected artifact transfer path and preserve the arm identifiers,
   including colons. Keep the individual forecasts and logits on the data host.

4. Generate the amendment and rule-arm fields from the published amendment
   and staged constants. Apply them to the staged-scope record before
   rendering. The record's per-arm code commits identify the fits and the
   predict-only executable. Capture the published checker commit separately.

   ```bash
   set -euo pipefail
   set -o noclobber
   git rev-parse HEAD > "$WORK/checker-commit.txt"
   "$ARMS_PYTHON" -B -m r1.c3.arms_freeze postfreeze-fields \
       --constants-root "$ARTIFACT_ROOT" \
       --constants docs/r1/reports/arms_t1_20261206/a1_a2_constants.json \
       --d3-constants docs/r1/reports/d3_g2_20261127/d3_constants.json \
       --amendment docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md \
       --out "$WORK/postfreeze-fields.json" > "$WORK/postfreeze-check.json"
   "$ARMS_PYTHON" -B - "$PACKAGE/record-draft.json" "$WORK/postfreeze-fields.json" \
       "$WORK/record.json" <<'PYTHON'
   import json
   import sys
   from pathlib import Path

   draft, verified, output = map(Path, sys.argv[1:])
   record = json.loads(draft.read_text())
   fields = json.loads(verified.read_text())
   if fields.keys() != {"amendments", "rule_arms"}:
       raise SystemExit("STOP: unexpected post-freeze fields")
   record.update(fields)
   with output.open("x") as stream:
       json.dump(record, stream, indent=1, sort_keys=True, allow_nan=False)
   PYTHON
   RECORD=docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md
   "$ARMS_PYTHON" -B -m r1.c3.arms_freeze render \
       --json "$WORK/record.json" --constants-root "$ARTIFACT_ROOT" --out "$RECORD" \
       > "$WORK/render-sha256.txt"
   ```

5. Run the supplementary and strict checks on that exact rendered record.
   The supplementary step reuses the signed predict-only table and fold
   selectors and runs the [Run II.2 coverage and builder check][run-ii-coverage]
   (`gate_input_builder._rule_layer`) on the combined Sweep 2 and G.5
   populations or the applicable held-out folds. It checks the thirteen
   completion receipts against the signed authority, pin, selected run,
   PRE-SELECT, prediction hashes and expected counts. It requires zero
   missing proposals and zero autotune lines, checks the four full-arm
   development prompt equalities and tolerance against the signed
   measurement, and uses `sha256sum --check --strict` on the thirteen
   completion receipts and both native bin-logit files. The strict check
   rehashes the three train/dev release receipts and partitions, the
   committed amendment, constants, checkpoint trees, temperatures,
   predictions and arm pins. These commands use no test labels or
   evaluation values.

   ```bash
   ARMS_PYTHON="$ARMS_PYTHON" bash "$PACKAGE/check.sh" "$RECORD" "$ARTIFACT_ROOT" \
       /work/dwong/s2_release_20261123/release_sweep1_traindev \
       /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
       /ceph/dwong/paperb_t1_release_20261206/release \
       "$SWEEP2_FEATURES" "$G5_FEATURES" "$WORK" > "$WORK/strict-check.json"
   sha256sum -- "$RECORD" "$WORK/postfreeze-check.json" "$WORK/strict-check.json" \
       "$WORK/p4-supplementary.json" "$WORK/p4-supplementary.sha256"
   ```

   Use a new repository-relative record path if the proposed name exists.
   Supply the published checker commit, record, Run II report and receipts
   for independent review before the author confirmation. Use new scratch
   paths for retries and retain any STOP captures.

## One-line author confirmation draft

> Under R1-A4-STAGED-FREEZE, confirm the independently accepted A3 and full A5-family freeze `<record path>` (SHA-256 `<record sha256>`) on published checker commit `<C2>` with PASS receipts `<strict-check SHA-256>` and `<A5 supplementary-check SHA-256>`. Confirm the static arm pins and PRE-SELECT manifest `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116`, A3 entries `8c2ca995395c97935669f1faff896ceff9f6447c906551c5b54a885ff55e9eed`, A1/A2 constants `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`, D.3 constants `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`, fitter `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef`, checker `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd`, frozen amendment `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`, signed A5 predict-only reissue B note `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659`, predict code `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` and inputs `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f`, and recovery manifest `01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4` at `9a56fd6a9afcf53ca7c3493d21044c026fcd1cca` (ACCEPTED WITH MINORS at `201d6ab5`), together with the per-arm digests, dev prompt comparisons and three train/dev release bindings recorded in the freeze.

The coordinator fills the final path and hash after independent acceptance.
The record's SHA-256 transitively binds every digest listed above. Test and
evaluation release and D.3b launch each require their own authorization.

[a5-stop]: https://github.com/dowlingwong/Agent_paper_B/blob/117e196141fc0fd6d9ae872b872bb86df4ef8914/reports/20261208-99-a5-predict-stop.md
[a5-b-note]: ../../authorizations/trackp_p4_predict_only_b_20261208.md
[a5-b-result]: ../../reports/a5_predict_only_b_result_20261208/captures/run-manifest.json
[recovery-review]: ../../reviews/A5B_RESULT_AND_STAGED_FREEZE_DRAFT_CLAUDE_REVIEW_20261208.md
[run-ii]: ../../runbooks/DEEPTHOUGHT_T0_ARMS_RUNBOOK_20261123.md#run-ii-resumed
[run-ii-coverage]: ../../runbooks/DEEPTHOUGHT_T0_ARMS_RUNBOOK_20261123.md#ii2-step-4--a5-family-entries-from-p4-waits-arms-a5ckpt-arms-a5fold-arms-secondary
