# Independent read-only review — compute/20261213-05 A3/A5 staging

**Reviewer:** fresh subagent `verify-05` (did not write the staging or the report).
**Window:** 2026-12-13T06:54:50Z–06:57:25Z. All checks read-only; no file created or modified, no remote
process or session touched, every SSH call returned rc=0.
**Verdict: ACCEPTED** (one non-blocking arithmetic note in item 4).

1. **PASS.** `status` is exactly one 116-byte line:
   `PASS 2026-12-13T06:28:04Z files=11 manifest_sha256=3accc94397b82e7564cee80ca80c594d36a2e7117a7c24abf92d1f7e1bd03bd7`.
   Its mtime, and those of `dest.sha256` and `manifest.diff`, are `06:28:04Z`; `source.sha256` is `06:28:02Z`.
   The TASL-2 extraction-directory mtimes are consistent with a copy completed immediately before the
   completion stamp (remote clock +42 s). `driver.log` is 0 bytes, so the order is inferred from mtimes,
   not from a log.
2. **PASS.** `source.sha256` and `dest.sha256` each have 11 lines, `diff -u` rc=0, `manifest.diff` 0 bytes;
   `sha256sum dest.sha256` = `3accc94397b82e7564cee80ca80c594d36a2e7117a7c24abf92d1f7e1bd03bd7`.
3. **PASS.** All six pinned `check` paths are present with exact hashes in `dest.sha256`
   (`model.txt`, `calibration.json`, A5 `manifest.json`, `heads.safetensors`,
   `adapter/adapter_model.safetensors`, `calibrated/temperature.json`).
4. **PASS, with arithmetic note.** TASL-2 now has exactly 11 regular files, 0 non-regular/non-directory
   entries, top level `arms_t1_20261206 out`. A fresh computation of the script's exact sorted
   `sha256sum` gives 11 lines hashing to `3accc943…`. `du -sb` = `138,152,685`; the sum of regular-file
   sizes via `find -type f -printf '%s'` = `138,095,341`. The `57,344` difference is exactly 14
   directories × 4096 — apparent-size accounting, not staged content. Nothing is missing.
5. **PASS.** Zero paths under the destination (and zero anywhere under `d3c_smoke_20261213a`) match
   `*a5-predict-only*`.
6. **PASS — TASL-7 still cannot host the GGUF on GPU.** GPU: 24,564 MiB total / 12,512 used / 11,561 free.
   Foreign compute process pid `3123163`, user `tianyu`, 12,454 MiB, `python -m probe_server --port 8010`,
   elapsed 02:41:56. The GGUF is 19,598,489,952 B = 18,690.58 MiB (18.253 GiB) > 11,561 MiB free. Host
   RAM available is 55,896 MiB, so the block applies specifically to GPU placement. Not signalled or
   touched.
7. **PASS.** No local tmux session containing `d3c-a3a5` remains. Nothing was attached to, killed or changed.

**Discrepancy (non-blocking):** the report's `138,152,685` is `du -sb`; regular-file content is
`138,095,341`. Manifest, file count and hash all agree, so no staged data is missing.

> I independently verified the D.3c A3/A5 staging on 2026-12-13 between 06:54:50Z and 06:57:25Z,
> entirely read-only. The evidence `status` reads exactly `PASS 2026-12-13T06:28:04Z files=11
> manifest_sha256=3accc94397b82e7564cee80ca80c594d36a2e7117a7c24abf92d1f7e1bd03bd7`; `source.sha256`
> and `dest.sha256` each contain 11 lines, are line-identical (`manifest.diff` empty), and
> `sha256sum dest.sha256` = `3accc94397b82e7564cee80ca80c594d36a2e7117a7c24abf92d1f7e1bd03bd7`. All six
> pinned artefacts appear with exact paths/hashes. Re-hashing
> TASL-2:/home/dowling/r1_tracks/d3c_smoke_20261213a/artefacts now yields 11 regular files, 0 sealed
> `a5-predict-only` paths, and a freshly computed sorted manifest hashing to the same `3accc94…3bd7`;
> `du -sb` = 138,152,685 bytes, of which 138,095,341 are regular-file content bytes and 57,344 are 14
> directory inodes × 4096. TASL-7 remains unable to host the 19,598,489,952-byte (18,690.58 MiB) GGUF on
> GPU: 24,564 MiB total / 12,512 used / 11,561 free, with foreign process pid 3123163 (user tianyu,
> 12,454 MiB, `probe_server --port 8010`) untouched. The local tmux session `d3c-a3a5-stage-20261213a`
> is absent. No discrepancies affecting staged content; ACCEPTED.
