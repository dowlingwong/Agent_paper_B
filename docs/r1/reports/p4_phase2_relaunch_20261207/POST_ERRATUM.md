# Post-erratum manifest for the relaunch record

`MANIFEST.sha256` is kept byte-for-byte as the **launch-time** manifest. It binds `PREP.md` at
its launch hash `497c3d3d7fa5b1d0bc7ae2bd8f733c899780c3102a22a5336bc5a2d4770cddcd`.
`PREP.md` was edited on 7 Dec 21:05Z for MINOR-B of the exports recheck (the erratum pointer to
the coordinator correction and `R1-P4-PHASE2-RETRY-A`); the current bytes hash to
`066e560c7cc65e8272688ce97bbf31e69831e9307cf34a8ce4deea9a0b950dec`.

- `MANIFEST.post-erratum.sha256` binds the **current** `PREP.md`; it is the only file whose
  bytes changed after launch.
- The other eleven entries in `MANIFEST.sha256` still pass unchanged.
- `verify_post_erratum.sh` runs both checks, permits exactly the documented `PREP.md`
  launch-time mismatch, and fails on anything else.
- This note, the post-erratum manifest and the verifier are post-launch additions; they are not
  part of the launch-time evidence.

This closes MINOR-B; no launch, cell, calibration, selection, sealed tree, signed file, spec,
note, caller or preflight was rerun or changed.
