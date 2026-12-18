# compute/20261218-61 — P0 · §4A confirmation: final pins, three-arm path check on fixtures (tier 2, no launch)

for: compute · written 05:27 CET 18 Dec · Science REVISE v1 point 2 (`reports/20261218-4a-confirmation-stage-v1/SCIENCE_RULING.md`). Local -60 builds the analysis release wrapper in parallel; you check it on Linux when it arrives (addendum).

1. **Final pins.** Rebuild with `a4_pin_builder` from the roster `eefe6f51…` and these limits: pair_hours_first **221.19375**, pair_hours_retry **22.119375**, `bounded_pair_hours_per_campaign` **= 221.19375 / 987** (computed, not typed), charged_runs 19,740 / 1,974, manager_requests 78,960 / 7,896, audit_fits **13,160** (first start 40), audit_cpu_hours **exactly 33.68**, timeout 600, max_attempts 2. Report the full and first-start pin digests and the ordered manifest bindings (list digest per root) from `--dry-run`. Install them on neither root yet: keep them in work/evidence until the PLAN row (I tell you).
2. **Three-arm path on cleared fixtures** (a test roster on a scratch copy root on deepthought2, the -54 pattern; no production model, no study attempt, scripted models): continuation gate after the first start (3 COMPLETE, three pair checks); complete-roster gate of the audit (refuses with a missing campaign); L accounting (L terminal charges, no sidecar/verify calls) and L in the exposure export; the forecast-digest step with three arms; the confirmation receipt and publication-list checks with the patched files. Reuse matching receipts of -54/-56 where the code path is identical; say which.
3. The CPU-admission rule that applies (R1-BC-CPU-ADMISSION-RETRY for the audit, or none) and the remaining allowances of the pilot (nothing carries over; say so from the records).

Report on `coord/compute`. No service, no model on the cards, no campaign on the real roots.

## Addendum 1 · 06:10 CET · Linux check of Local's release wrapper on the real two-host layout

Local -60 delivered (`coord/local` 2a6c452cc): `r1/c3/a4_confirmation_release.py` on branch `local-20261218-60-a4-confirmation-analysis-release` @ c231fe6001bf5a6681fac33616147794687d6ec5, and `deployed-release-patch.diff` (49663e61…) for `a4_job.py` (de3cc563… → 5aaeaeaf…). I run the full suite on the merge.

1. **Fixture, both hosts as in production.** A scratch run root on deepthought2 local disk and a scratch copy root under `/work/dwong/…` (as the confirmation roots: same hosts, same `/var/tmp` alias on deepthought), synthetic sealed inputs and a seal published to a local bare repository (as in -61). Run the wrapper from the run root on deepthought2: normal path once (consumption record on **both** roots, the copy one written over `/work` from deepthought2; release receipt; publication list with the patched `a4_job.py` accepts it); then a second call with another job id → refused; a call from the copy root on deepthought → refused; a kill after consumption before the receipt → refused afterwards; the copy root made unwritable → refused before any read (analysis and exports not called). Report each result line.
2. Say how the wrapper writes to the copy root from deepthought2 (path, mount) and whether the `/work` NFS trouble of 16 Dec could block it; if it can, what is the fail-closed outcome and the smallest remedy.
3. Apply the patch to fresh copies on both confirmation roots? **No** — keep it in work/evidence with its digest; it is installed with the pins after the PLAN row.

Report on `coord/compute`. No service, model or campaign.

## Addendum 2 · 06:57 CET · recheck only the changed wrapper parts on Linux

Local -60 addendum 1 (`coord/local` 733269b22, branch tip eb005d947e0a7b2d1e0e22d0ee6a30cf3448414f): bounded copy-root probe before any record, atomic temp+fsync+link records, copy root first, read only after both. On your two-host fixture layout (run root on deepthought2, copy root on `/work`), new fixture roots: (1) normal path once; (2) copy root unwritable → `release_copy_probe_failed` or `release_copy_write_failed` with **no record on either root**, then make it writable and a second call succeeds; (3) a hang of the copy probe (e.g. a FIFO or a stopped helper you plant, your choice; say how) → refusal within the bound, no record; (4) kill between the copy link and the run link → later call `release_already_consumed` from either root. Report each line and the wrapper digest. No other check; the rest of addendum 1 stands.

## Addendum 3 · 07:33 CET · move both confirmation roots to main ef936d76b and rebuild the final pins

The release wrapper is merged: main **ef936d76b7be9adf4d9d3a13a8506172dee6be8f** (= 18d745b3a + `r1/c3/a4_confirmation_release.py` and its test; matched full suite 0 new failures, D8 ok). The stage needs one code commit for campaigns and release.

1. On root A and copy root B: move `src` to ef936d76b; show that `git diff --name-only 18d745b3a ef936d76b` is exactly those two files and that `src` is clean.
2. Rebuild both pin files with `a4_pin_builder` and the same limits file `846c6cc5…`, code commit ef936d76b; report the two pin digests and the four ordered manifest list digests from `--dry-run` on A and B (expect only the code-commit field to change; say which fields differ from b96c3b1b… / ef4dabf8…). Start checks on both roots.
3. Keep the pins and the patched `a4_job.py` (5aaeaeaf…) in work/evidence; install nothing.

Short report. No service, model or campaign.

## Addendum 4 · 08:16 CET · Science REVISE v2: retest only the changed wrapper cases on Linux; then roots and pins at the next main

Local -60 addendum 2 (`coord/local` bc49846e6, branch tip a51f70757e11249709d2c6254bd787beb926c50c). Science asked: inject a stall after the copy link and show irreversible refusal from both roots and the alias under another job id; show that a missing or changed terminal after audit preparation refuses release before consumption.

**A. Now, on your two-host fixture layout, new roots, wrapper at a51f70757:** (1) stall after the copy link (planted, e.g. a directory fsync that blocks) → refusal; later calls with another job id from the run root, the copy root and the alias → `release_already_consumed`; the copy record is still there; (2) failure before the link (link returns an error) → no record, retry succeeds; (3) after audit preparation: remove one terminal / change one terminal's bytes / add an extra attempt → `release_ledger_mismatch` **before any record** (both roots have none); (4) prediction or config digest differs → refusal before any record; (5) normal path: receipt carries prediction and config digests. Report each line and the wrapper digest.

**B. After I merge (main will be the merge of ef936d76b and a51f70757; I signal you):** move both roots' `src` there, show the diff from ef936d76b is only the two wrapper files, rebuild both pin files with limits `846c6cc5…`, report pin digests and the four manifest list digests, start checks. Install nothing.

**Signal for addendum 4 part B · 08:54 CET:** main is now **e968cc0e555d6523a2ddc6740758e28b41d6cbe7** (= ef936d76b + wrapper a51f70757; suite 94 / 6,582 / 29, 123 ids = base, 0 new; D8 ok). Do part B now. If `/work` stalls on deepthought2 again, do B's copy-root steps from deepthought and say so.
