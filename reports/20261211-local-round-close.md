# Local round close — D.3c C4 and P0 A4 split fix accepted; A4 recheck running elsewhere

for: coordinator

**Round base:** `origin/main` `1aa8a6a7c05096ba8410159537dc5dfc22b84ace`.  
**Queue:** `origin/coord/coordinator` `132e3e0ad63786c0bbf784b4cdde82be982b4ae0`.  
**Local report parent:** `origin/coord/local` `ca973c9ec437a370a361382ae9cadd99c53a3e84`.  
**Active Local jobs:** none.

## Finished this round

### `local/20261210-05` — D.3c C4 online T1 featurizer

- Candidate: `local-20261211-d3c-c4-featurizer` @ `6210b29a261a793b731bc7a079ffd044fedaec33`.
- Review: `review-20261211-d3c-c4-featurizer` @ `bb349135fba1ce84caebfc92d97013ad3203e680`; **FINAL VERDICT: ACCEPTED**.
- Report: `local-report-20261211-d3c-c4` @ `aa9e5d6b50ec1ea50c374ecbd67cb20bba7c4a87`.
- Focused: **18 passed**. Full tip: **172 failed, 5340 passed, 182 skipped, 27 errors**; full base: **172 failed, 5320 passed, 182 skipped, 27 errors**; **199 FAILED/ERROR IDs each, 0 new, 0 missing**.
- Frozen `prior_model.py` / `d3_sidecar.py` remain byte-identical to base. No host job or evidence read.

### `local/20261210-01` — P0 A4 P3 split admissibility

- Candidate: `local-20261211-a4-split-admissibility` @ `c04ffc2aeba790d4dd75382d16e298504229363d`.
- Review: `review-20261211-a4-split-admissibility` @ `35e29160521be08307cfcfedf1d9f9f6c96357bb`; **FINAL VERDICT: ACCEPTED**.
- Report: `local-report-20261211-a4-split` @ `5ff439d771b7b5ad997ed9f50ce78bd48cc2c2f2`.
- Focused: **134 passed, 7 skipped**. Full tip: **172 failed, 5327 passed, 182 skipped, 27 errors**; full base: **172 failed, 5322 passed, 182 skipped, 27 errors**; **199 FAILED/ERROR IDs each, 0 new, 0 missing**.
- `release.py` and all signed pins are unchanged. The report carries the exact values-free Compute `build-inputs` command, new-attempt rules and post-PASS dropped-field checks.

## Queue and ownership at close

| Item | Status and next action |
|---|---|
| A4 split fix | **RUNNING ELSEWHERE:** coordinator recheck routed in queue `132e3e0ad`; not yet merged to `main`. Coordinator owns recheck/merge. Compute must wait for publication, then run the exact `20261211f` (or next free) values-free command from the A4 report. |
| D.3c C4 | **ACCEPTED / UNMERGED:** coordinator merges candidate + review-only descendant. |
| D.3c fixed smoke fixture | **PENDING / HELD:** next Local desk unit, but `tasks/local/00-PRIORITY.md` keeps A4 first until it is merged. No branch, tests or review were started for the fixture. |
| D.3c C5/C6/C8 | **BLOCKED:** Compute owns these once the interfaces exist; C4 alone is not a runnable smoke. C7/C9, sidecar digests, seed-namespace check, filled pre-declaration pins/signature and engineering authorization remain. |
| C1, Paper C Q2, theory diagnostics | **CLOSED / NO LOCAL ACTION:** C1 waits for the signed T0 test/evaluation release; Q2 has no collection authorization; diagnostics handoff/run are complete. |
| Houseprice | **CLOSED:** accepted fix and published three-attempt TASL-2 PASS. Do not rerun. |
| HPO-REF | **CLOSED:** final record and analysis published. Do not rerun. |

## Jobs and recorded IDs

- **Local harness jobs:** none running. All C4/A4 full-suite jobs completed; obsolete C4 tip-suite jobs were killed when independent review required new tips.
- **Paper B host jobs:** Compute 213 records no live Paper B job on Ada, deepthought, TASL-2 or TASL-7 and no Paper B HTCondor job.
- **Foreign job not ours:** HTCondor `760352.0` is Idle, a Paper A route smoke under the shared account. It was not submitted, touched or counted as Paper B work.
- **Sealed A4 STOPs:** `a4-build-inputs-20261211c/d/e` are not live and must not be reused. The next attempt is a new directory after publication.
- No Local job was submitted in this round.

## Review verdict and hashes

Both code units are independently **ACCEPTED**. This round-close report is docs-only; review is not applicable.

| Item | Commit / SHA-256 |
|---|---|
| Published `main` | `1aa8a6a7c05096ba8410159537dc5dfc22b84ace` |
| Coordinator queue | `132e3e0ad63786c0bbf784b4cdde82be982b4ae0` |
| Compute report tip | `f276cdc70ee70e195cfd2350f7ce954f2491831a` |
| C4 candidate / review / report | `6210b29a261a793b731bc7a079ffd044fedaec33` / `bb349135fba1ce84caebfc92d97013ad3203e680` / `aa9e5d6b50ec1ea50c374ecbd67cb20bba7c4a87` |
| A4 candidate / review / report | `c04ffc2aeba790d4dd75382d16e298504229363d` / `35e29160521be08307cfcfedf1d9f9f6c96357bb` / `5ff439d771b7b5ad997ed9f50ce78bd48cc2c2f2` |
| C4 review file | `c061afaf4eedfb9951ba02cd46ab127f40ca7e4aa174e74a3fc76c058dc6e30e` |
| A4 review file | `3633f05e63dadf9fe9834446a5867b3473e04f14fe5b30469f0a2d1f9a8b4244` |
| C4 full-suite comparison | `6c0b48e7a6e34af7e58bf75e0cd25b726ea7a8597d5632929d2a005cb87f9dc3` |
| A4 full-suite comparison | `281352b32949a67a90837b64abc1a49628fcaecaac4d1e4310c518b9f289aa12` |

Evidence remains under `.scratch/d3c-c4-evidence-20261211/` and `.scratch/a4-split-evidence-20261211/`, each with verified `SHA256SUMS`. An authorized session should move these small value-free logs to the evidence store if the sandbox still denies `~/PaperB_evidence`.

## Next round

1. Fetch `origin/main`, `origin/coord/coordinator`, `origin/coord/local` and `origin/coord/compute`.
2. Check the A4 coordinator recheck. If merged, Compute runs the exact command in `reports/20261211-a4-split-admissibility.md`; Local may then take the D.3c fixed smoke fixture.
3. If A4 is still unmerged, keep the fixture pending under `00-PRIORITY.md`; do not start another D.3c unit or resubmit A4 attempts `c/d/e`.
4. Merge the accepted C4 unit through the coordinator. Re-run the D.3c prerequisite check only after C4 is merged and the remaining units/digests/seed check/authorization exist.
5. Do not rerun houseprice, HPO-REF, theory diagnostics, values-free counts or any closed lane.

**Decided alone:** resumed existing C4 WIP first, then delivered the P0 A4 fix as soon as C4 was reported; stopped at the explicit A4-first priority boundary instead of starting the D.3c fixture while A4 is unmerged; preserved the dirty assigned worktree; made no remote job submission.
