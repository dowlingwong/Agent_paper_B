# Seal manifest format repair

`SEAL_MANIFEST.flat` is the committed raw output of the first-pass seal pipeline: one
`<64-hex><path>` line per entry (the two-space `sha256sum` separator was removed by a `sed` in
that pipeline). Its sha256 is `1b6a28b7eba925e3d93a73887f7a21efb42b5f870912a6c4dd6f6a38be844043`.

`SEAL_MANIFEST.sha256` is the same 8,851 hash/path pairs with the standard two-space separator,
sha256 `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3`; it is valid input for
`sha256sum -c` when run from `/data1/zli538/paperb_p4_phase2_20261206`.

`repair_seal_manifest.sh` reproduces that repair from `.flat` and refuses unless the derived file
matches the published sha256. It was run on 7 Dec 2026 and produced the identical file.

## `SEAL_META.json` edit

`SEAL_META.json` was written by the seal script, then edited once by the operator after the run
to add the derived counts (`counts`, including `build_receipts`, `calibrated_complete`,
`grid_complete_json` and its note), the `manifest_format_note`, `manifest_sha256_flat_raw`,
`scope`, `excluded` and `manifest_entries`. The artifact hashes in it (`manifest_sha256`,
`manifest_sha256_flat_raw`, `seal_script_sha256`) were not changed by that edit, and the three
seal outputs were re-hashed after it. The generated inputs (`counts.txt`, `FILES.txt`,
`grid_attempt_dirs.txt`, `SEAL_MANIFEST.flat`, `SEAL_MANIFEST.sha256`, `elapsed_seconds.txt`,
`finished_utc.txt`) are unchanged.
