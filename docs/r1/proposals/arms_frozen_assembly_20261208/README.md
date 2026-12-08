# Arms-frozen pre-assembly

`local/20261208-03` · published base `04de87637c377080a5b77553ebc835851aae2a04` · unsigned draft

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
- Run II precondition II-P7 requires the post-freeze reads amendment's A§13
  block to be frozen and published. Published main carries the independently
  reviewed unit 1 and 2 bindings, with `frozen: false` and SHA-256
  `db62eb18b9aac503fcc8025283c4b8678136f990395190bd4144da6ff58a56df`. Under
  R1-POSTFREEZE-READS-CHOICES the coordinator sets `frozen: true` and records
  the actual `frozen_utc` when the record is ready to pin the amendment.
  Preserve `signed_utc: 2026-11-23T23:36:56Z`. After publication, rehash the
  committed amendment, update the current and frozen digests in the
  [D.3b launch draft](../d3b_launch_prep_20261208/freeze_inputs.draft.json),
  and generate the record's amendment and rule-arm fields with
  `postfreeze-fields`. Before test release, bind units 3–5 through the
  A§12 item 22 CONFIRM route if the amendment is already frozen.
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
  Require independent acceptance of the recovery and the protected-host
  receipt and file checks below before using these bindings at freeze.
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

Work in the clean Run II checkout at a published commit containing the frozen
amendment and the signed A5 predict-only reissue B note. Use the reviewed package from its
delivery commit. Set `PACKAGE` to an absolute path to this directory,
`ARTIFACT_ROOT` to the private common root for the exact staged bytes, and
`ARMS_PYTHON` to the Run I interpreter on deepthought. Fetch first so that
`origin/main` is current. Existing sealed roots are input sources.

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
   Use the protected artifact transfer path. Preserve the exact arm
   identifiers, including colons. Verify the signed note and PLAN row, then
   match each receipt's schema, authority (note, inputs, code and run ID),
   arm, selected run, pin, PRE-SELECT and expected proposal count. Require
   zero missing proposal IDs and zero autotune lines. Compare each receipt's
   prediction and, where applicable, bin-logit digest to the staged file.
   Rehash each completion receipt and verify all staged digests against
   the draft. Use the signed predict-only coverage checks for the combined
   Sweep 2 and G.5 sources and the designated held-out fold populations.
   Individual prediction vectors and logits stay on the data host.

4. Verify the four production development replays against the verified note
   and its bound measurement manifest. Record per arm the measurement and
   production `dev_prompt_sha256`, the production completion SHA-256, and
   the equality verdict against `p4_predict_only.dev_prompt_equality`. STOP on a
   mismatch or missing digest, on a dev probability error above 0.0001, or
   on a failed replay. Carry the measurement's limited dev-shape scope into
   the final record. The existing arms checker rehashes the core arm files;
   these supplementary receipt, prompt and bin-logit checks come from the
   predict-only authorization.

5. Generate the amendment and rule-arm fields from the published amendment
   and the staged constants. Apply these fields to the staged-scope record
   before rendering. Keep the two check outputs and the exact record SHA-256
   for independent review. The strict check rehashes the three train/dev
   receipts and their partitions, the committed amendment, constants,
   checkpoint trees, temperatures, prediction files and arm pins. No test
   labels or evaluation files enter these commands.

   ```bash
   "$ARMS_PYTHON" -B -m r1.c3.arms_freeze postfreeze-fields \
       --constants-root "$ARTIFACT_ROOT" \
       --constants docs/r1/reports/arms_t1_20261206/a1_a2_constants.json \
       --d3-constants docs/r1/reports/d3_g2_20261127/d3_constants.json \
       --amendment docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md \
       --out "$WORK/postfreeze-fields.json"
   # Merge the verified fields and complete arm bindings into "$WORK/record.json".
   "$ARMS_PYTHON" -B -m r1.c3.arms_freeze render \
       --json "$WORK/record.json" --constants-root "$ARTIFACT_ROOT" --out "$RECORD"
   ARMS_PYTHON="$ARMS_PYTHON" bash "$PACKAGE/check.sh" "$RECORD" "$ARTIFACT_ROOT" \
       /work/dwong/s2_release_20261123/release_sweep1_traindev \
       /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
       /ceph/dwong/paperb_t1_release_20261206/release
   sha256sum -- "$RECORD"
   ```

   Use a new repository-relative path under `docs/r1/arms_frozen/` for
   `RECORD`, and an existing private work directory for `WORK`.

## One-line author confirmation draft

> Under R1-A4-STAGED-FREEZE, confirm the independently accepted A3 and full A5-family freeze `<record path>` (SHA-256 `<record sha256>`) on published checker commit `<checker commit>` with PASS receipt `<strict-check SHA-256>`. Confirm the static arm pins and PRE-SELECT manifest `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116`, the A1/A2 constants `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`, the D.3 constants `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`, the frozen post-freeze amendment `<SHA-256>`, the signed A5 predict-only reissue B note `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659`, and the exact per-arm checkpoint, temperature, prediction, completion and bin-logit digests, dev prompt comparisons and three train/dev release bindings recorded in that hash.

The coordinator fills the final path and hash after independent acceptance.
The record's SHA-256 transitively binds every digest listed above. Test and
evaluation release and D.3b launch each require their own authorization.

[a5-stop]: https://github.com/dowlingwong/Agent_paper_B/blob/117e196141fc0fd6d9ae872b872bb86df4ef8914/reports/20261208-99-a5-predict-stop.md
[a5-b-note]: ../../authorizations/trackp_p4_predict_only_b_20261208.md
[a5-b-result]: https://github.com/dowlingwong/Agent_paper_B/blob/9a56fd6a9afcf53ca7c3493d21044c026fcd1cca/docs/r1/reports/a5_predict_only_b_result_20261208/captures/run-manifest.json
