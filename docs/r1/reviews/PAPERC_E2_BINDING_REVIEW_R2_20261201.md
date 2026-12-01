# Independent re-review — Paper C E2 pilot binding receipt (`compute/20261201-07`)

**Re-checked tip:** `compute-20261201-07-e2-pilot-binding` `e484943cb33b77ed58e90d1c6b5a680df8b0fbeb`, parent `34ed3bb17337a505ab9a31cb65b138a50a672a23`, base `origin/main` `dfd61335cc023e81760f9f21725a5116b57c84af`. The branch is two commits over main; the new commit changes only `RECORD.md` and `captures/SHA256SUMS` and adds `captures/free_df_recheck_20261201.txt` and `captures/server_e2_binding_20261201.log`. The diff remains docs-only.

**Round-1 review:** `compute-20261201-07-e2-pilot-binding-review` `0e17cca7b51ca629a399997e2063ae4b741602a0` (NOT ACCEPTED @ `34ed3bb`). This re-review is based on `e484943c`; I did not modify or push the deliverable branch.

**Method.** I fetched `origin`, created `.review2-wt` at `e484943c`, read the fix diff and every changed file, ran `sha256sum -c SHA256SUMS`, compared the corrected card-sharing line to `captures/e2_binding_capture_20261201.txt`, read the new free-space re-check, and re-read the pinned runner's `write_json`/admission call at `d7d1d021`. I also read the live Ada log read-only (`sha256sum`, `wc`, `stat`) to confirm the committed copy. No job, server, submission or sealed-label access.

## Round-1 findings

| ID | Status | Verification |
|---|---|---|
| **F1** | **CLOSED** | `captures/server_e2_binding_20261201.log` is present, 3,198 B, sha256 `41e581e298d0b057d8db2a3ed1a19c995092a42ffae2e12fce167408f4eec92c`. `sha256sum -c SHA256SUMS` now returns **17/17 OK, exit 0**; no listed-but-absent and no present-but-unlisted file. The live Ada file has the same size and hash, and `RECORD.md` §7 now says it is committed at that path. |
| **F2** | **CLOSED** | `RECORD.md` §3 now matches the capture: two foreign `zihaozhao` processes, `grounding-dino` pid `1746509` at 3,014 MiB and `sam3` pid `1746513` at 5,682 MiB; our server 21,668 MiB; card total 31,036/49,140 MiB. §7 correctly labels 3,014 + 7,024 MiB as the stop-time state and explains that `sam3` grew after binding. |
| **F3** | **CLOSED** | §8 no longer asserts a captured `rc 0` or `rc 3`; it says the wrapper exit codes were not separately captured and that `rc 0`/`rc 3` are inferred from the success-shaped record, `selftest_close.json` and the code, with capture required at dispatch. §4 is consistent. |
| **F4** | **CLOSED** | `captures/free_df_recheck_20261201.txt` is present and explicitly labelled “Post-binding re-check for review finding F4, not the binding-time capture.” It records 16:32:09Z, 939 GiB available, 331T `/ceph`, 433G `/`; `RECORD.md` §2 keeps 940 GiB / 331T / 432 GB as the binding-time figures and links the later file. The label is honest. |
| **F5** | **CLOSED** | §4 now states the pinned runner writes its `admission.json` copy with exclusive-create `open("xb")` (`paperC/src/paperc/e2_pilot_run.py:50,390`), not temp+rename, and is “not atomic in the strict sense”; it records this as a limitation to close before the dispatch receipt. This is a conservative, accurate disclosure for the runner's copy. |
| **F6** | **CLOSED** | §8 now names both review branches. `compute-20261201-07-e2-pilot-binding-review` is published at `0e17cca7b…`, and this re-review publishes `compute-20261201-07-e2-pilot-binding-review-r2`; the earlier forward reference is now true. |

## No substantive claim changed

- The fix diff is limited to the six review items and their two added captures; no pin, admission field, registry range, no-job, stop or pre-signature claim was altered.
- The admission receipt hash remains `8962ecf9…`, `preflight_stdout.json` remains `48d5c97c…`, the stop capture remains `405cb8cd…`, and the server log is `41e581e2…`; all 17 manifest entries verify.
- The only numeric change is the F2 card-sharing correction, which now matches the capture. The only other wording changes are the F3 inference caveat and the F5 non-atomic limitation; neither creates a new safety claim.
- `RECORD.md` §9 still says **“This receipt is a pre-signature binding and must not be reused as the dispatch receipt”**, and the record still claims no launch authorization.
- The branch base is still `dfd61335…`; `git diff --name-status origin/main..HEAD` is entirely under `docs/`.

## Residual nits (non-blocking)

**N1.** `free_df_recheck_20261201.txt` says the binding-time figures are in “RECORD.md §2/§5”; §5 is the seed/registry section and has no free-space figures — only §2 does. Cosmetic cross-reference.

**N2.** §4's citation `e2_pilot_run.py:50,390` is the runner's in-attempt `admission.json` copy, not the external `/ceph/dwong/paperc_digits_e2_preflight_20261201/admission.json` that the preflight reads. The limitation statement is conservative and does not restore an atomicity claim, but the external receipt's writer is still not cited. Capture it at dispatch.

## Verdict

All six round-1 findings are closed. The fix commit is docs-only and changes no substantive binding claim; the checksum manifest now verifies 17/17, the committed server log matches the live file, the corrected GPU figures match the capture, and the free-space re-check is honestly labelled. I accept the re-checked tip with the two non-blocking nits above.

FINAL VERDICT: ACCEPTED @ e484943cb33b77ed58e90d1c6b5a680df8b0fbeb
