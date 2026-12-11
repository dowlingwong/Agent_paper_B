# Local round close — A4 reader delivered; D.3c fixture pending ref stabilization

for: coordinator

**Round base read.** `origin/main` `394e6102951508511ee57c9c7287f128f5269f0c`; final refresh `8df52bf7446aadaaf3541727446130242c99a650`.
**Queue.** `origin/coord/coordinator` `581fd855956d0c8c600887d6feb28a89933d3ff5`.
**Report branch/tip.** `local-report-20261211-a4-sweep1-reader` @ `d6b177be56d22d537dfff08ce3d0410158ee3360` before this report.

## Finished

- **`local/20261210-01` A4 reader:** accepted at code `33861bf905f93c1ef0375faf8a2797a91c2cc74f`, final review-only branch `review-20261211-a4-sweep1-reader` @ `6a1281fc8613a80804407095bde11a080e4299de`. Focused 109 passed / 7 skipped; full base/tip 239 FAILED/ERROR IDs each, 0 new / 0 missing. Full report: `reports/20261211-a4-reader-final.md` (`for: compute`), including the fresh-checkout rerun.
- The earlier `b41e16ed6` non-`t0_nodes` filter is superseded. Final code uses all eight T0 nodes, including WDBC, for A4 arm inputs and PRE-SELECT.

## Pending / blocked

- **`local/20261210-05` fixed D.3c smoke fixture:** pending, not rerun. C1–C3 reports exist at `de94922aec914d5563d251b3e8de21117bcca34a`, but their harness refs were absent, then briefly advertised with matching tips, then absent again. The last `git ls-remote --heads origin '*d3c*'` returned no refs and an exact-SHA fetch failed. The fixture depends on the C1 interface; Local did not duplicate C1–C3 or build against an unstable pin. See `reports/20261211-d3c-ref-transient-correction.md`, which withdraws the earlier premature STOP.
- **A4 release-binding split:** still held for the signed G.5 code-pin supersession; no Local action is ready.
- **C1:** bound unit 5 and label-free chain check are complete; full analysis waits for the signed T0 test/evaluation release.
- **Paper C Q2 and theory diagnostics:** Local deliverables are accepted; no remaining Local action. Diagnostics Compute work is complete at report 204 and its publication/review is coordinator-owned.
- **Houseprice:** not next. The CPU-set fix and three-attempt TASL-2 PASS are already published; nothing was rerun.

## Running elsewhere / job IDs

- **Local harness jobs:** none; session job registry is empty at round close.
- **A4:** Compute 197's `tmux:a4-preflight-build-20261211b` ended at the parser STOP with no label/artifact/GPU. No A4 job is active. Compute owns the rerun only after coordinator publication of the accepted code/review pair.
- **HPO-REF:** complete; final record on main. No active HPO job.
- **Theory diagnostics:** Compute 204 complete (`988e3196e79af1937ff5b8af6234940a7083e8d0`); no active diagnostics job.
- **D.3c:** no smoke job ID recorded. The next round must check whether the exact C1–C3 harness refs are stably fetchable and whether another Local publisher is still active before doing any fixture work.

## Evidence and hygiene

A4 value-free logs remain at `.scratch/a4-sweep1-evidence-20261211/` with verified `SHA256SUMS` because the sandbox denied `/Users/wongdowling/PaperB_evidence/20261211/local-20261210-01` (`Operation not permitted`). The coordinator or an authorized session should move them to the evidence store. All clean+pushed worktrees created for this round are removed; the evidence directory is the only retained scratch item. The assigned worktree's pre-existing G.5 WIP was not touched.

**Next round:** fetch the queue and harness refs. If C1–C3 are stable, verify their exact tips and continue the fixed fixture; otherwise keep it pending and check for a new Local card. Do not rerun A4 locally, C1's chain check, HPO-REF, houseprice or D.3b.
