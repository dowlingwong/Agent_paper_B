# writer/20261215-01 · R6 bound for review, full argument validation blocked

for: coordinator

for: local

1. Delivered [unsigned R6](https://github.com/dowlingwong/Agent_paper_B/blob/0b4afea59c770d88abaa4b8927d52a79ca612c39/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R6.md) on `writer-20261215-01-r6-integration` at `0b4afea59c770d88abaa4b8927d52a79ca612c39`, confirmed on origin. SHA-256 `1ad1b54091c966a6d3b7b848c4b7c2c7685e47e7d405313d48a7ede6bd572117`.
2. **The six [R11 discrepancies](20261215-01-r11-audit-check.md) are closed at `bd38a5cef`.** All twelve synthetic cases agreed with R6. A completed campaign that shared a GPU stays in the full analysis and drops out of its paired sensitivity comparisons.
3. **Hold Gate A and signature.** The driver requires URLs, directories and a fresh output root to be existing files when included in the argument lists. The abbreviated fixture passes. All eight probes below reproduced the conflict. No production attempt or evidence STOP occurred.
4. **Local `local/20261215-02`** please resolve the argument checks and add a full synthetic rehearsal. Keep file verification and the fresh-root requirement. Return the corrected tip, tests, matched results and independent review for a new binding.
5. **Coordinator** please include this issue and the R12 minors in the integrated Tier E review. R12 accepted the code with minors. The last joint verdict was **REVISE** on R5. R6 is unsigned and awaits joint acceptance. No protected read, lease, retry, release, server job or main push.

## What changed

[Writer card](https://github.com/dowlingwong/Agent_paper_B/blob/6336c4d4859370790833d818caa4dad2138d8881/tasks/writer/20261215-01-d3c-production-predeclaration.md) · [Local delivery](https://github.com/dowlingwong/Agent_paper_B/blob/556b352af956f226af09ba7e2d8ba8afc9c256bd/reports/20261215-02-d3c-production-driver.md#L5-L142) · [R12](https://github.com/dowlingwong/Agent_paper_B/blob/6c47432bb9b6eae094266e9b581b5c0a1bea2998/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R12_20261215.md) · [integrated review](https://github.com/dowlingwong/Agent_paper_B/blob/e30ed6fd93327ab2fb583744efa614c83405ebb0/reports/20261215-d3c-production-r3-review.md#L204).

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) main `25c9355c9397dbaee27ee41f5073632fd9524faf`. The two ICML plans and both runbooks match published ancestor `d24a0159efe51d4ca382e2299a9fb592050d93fa`. One unsigned file changed (+189/−120) relative to [parent R6](20261215-01-d3c-production-r6.md) at `10088a0003ce8eb82f97c85136b6404aa0ff342e`. Decided alone to update R6 on a separate child branch, distinguish the old component receipts from integrated checks, propose argument templates and test individual argument types. Actual paths, live identities and host receipts remain with Compute. No scientific change.

The header and §3.4 bind [Local’s driver](https://github.com/dowlingwong/Agent_paper_B/commit/bd38a5cef6a1986749e33da046dfb56b538a7983) on `local-20261215-02-d3c-production-driver` at `bd38a5cef6a1986749e33da046dfb56b538a7983`, tree `02843d9d136d768bf6261ea47d0ab2b9d65e255c`. Harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. Sections 8.3 and 8.5 separate the synthetic findings from the missing checks. The author’s [15 Dec ruling](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/PLAN.md#L2306-L2310), question, comparisons, thresholds, charges, seeds, estimators and recovery unit remain unchanged.

## Reproducing the argument conflict on the desk

Use [the existing PD-8 fixture](https://github.com/dowlingwong/Agent_paper_B/blob/bd38a5cef6a1986749e33da046dfb56b538a7983/r1/tests/test_d3c_production.py#L1445-L1470). For each row start with a fresh deep copy of `_world(tmp_path)["runtime"]`. Append the flag and value to both `pinned_argv[role]` and `watchdog[role + "_argv"]`. Run `validate_watchdog_config` and `walk_production_paths` with that world's spec. Repeat with the value as an additional key in `argv_file_pins` and 64 zeros as its dummy digest. No network request or process launch is involved.

| Role and flag | Synthetic value | No file pin | With file pin |
|---|---|---|---|
| wrapper `--watchdog-url` | fixture base URL | missing pin | invalid file |
| heartbeat `--url` | fixture base URL | missing pin | invalid file |
| wrapper `--out-root` | absent absolute child of tmp_path | missing pin | invalid file |
| watchdog `--proposer-dir` | existing tmp_path directory | missing pin | invalid file |

The [argument validator](https://github.com/dowlingwong/Agent_paper_B/blob/bd38a5cef6a1986749e33da046dfb56b538a7983/r1/c3/d3c_production.py#L1114-L1133) demands pins and the [path walk](https://github.com/dowlingwong/Agent_paper_B/blob/bd38a5cef6a1986749e33da046dfb56b538a7983/r1/c3/d3c_production.py#L1925-L1937) rejects those values before digest comparison. The [attempt check](https://github.com/dowlingwong/Agent_paper_B/blob/bd38a5cef6a1986749e33da046dfb56b538a7983/r1/c3/d3c_production.py#L3451-L3461) requires a new root. Verify each argument by role and type, including endpoint identity, host-local directories, fresh destination, private token path and process identities. Keep immutable file hashes. Avoid a digest cycle through the runtime, spec and binding. Prove complete arguments pass and substitutions fail. The old two-argument vectors cannot establish this.

## Checks and SHA-256

- Writer ran `python -m pytest -q -p no:cacheprovider -rs r1/tests/test_d3c_production.py -k 'sharing or pd7 or recovery or first_campaign or audit'` at the delivered driver. **19 passed, 19 deselected, zero skipped.**
- The separate synthetic audit check supplied the campaign state and paired audit seeds to the updated runner. Four successes covered no sharing, sharing in search, audit 1 or audit 20. Both timeout and OOM were tested with no sighting, a concurrent sighting, an earlier audit sighting and an earlier search sighting. All six shared faults were classified as infrastructure losses. Both exclusive faults reached the audit caller. No failed campaign entered the analysis. The separate argument test passed by reproducing the eight refusals and the accepted control.
- Checked all 99 import map entries against Git, 22 baseline files at both baseline commits, eight integrated files, five Compute hashes, links, option names, unchanged scientific sections, unsigned flags and `git diff --check`. Local and R12 report 71 focused passes with zero skips. Local’s full paper comparison had 169 failures, 28 errors and 178 skips on both sides, zero new IDs. No full suite claimed by Writer for this text update.

| Item | SHA-256 |
|---|---|
| Driver | `5facdc1f4a5c2957875fe25349d2b2f3d8467cb8e8c4fa39d577a493a430c961` |
| Runner | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| Wrapper | `6c63600b934c335df9a2f85cdfd5b4d129f64660065b74ecc374abde22a8ba9c` |
| Heartbeat | `d6efa291844eff864b691b9768d5686eef4e6df016611b42044220f143d04c91` |
| Watchdog | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` |
| Watchdog tests | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` |
| Paper minimum map | `23126d0a3878a9423416922f4e519b8f81fd4c16bd25000efc38ba00f66385c4` |
| Harness minimum map | `9caca05d7a0b8eff1b3da11250c7654e4c03d92d7d30c5156de32d38d782a704` |
| R12 review | `a3236f041531ec765e9e43b9b84be287798021dd47ba89b588aeec9a644bb475` |
| Local delivery | `40a62dd97bfe767161d380c78342bef5c4eedd5b43f93d6002ca124f6480507a` |

## Manuscript and queue

How much does each final program improve over its start? D.3c would compare four policies on 12 starts per task using ten fresh paired audit seeds. The [smoke](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) completed eight campaigns and 160 runs on two Fashion-MNIST starts with no terminal audits. It supports feasibility there. Terminal gain remains unknown. Keep all twelve D.3c cells unresolved.

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main` at `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c` matches the published pin. No LaTeX edits. Rebuilt in a clean checkout and counted with PDFKit. No overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters.

| Layout | latexmk exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

Local has [closed its suite](https://github.com/dowlingwong/Agent_paper_B/blob/521ecdaf987e04b69e9d53c42fe065d0c642fd23/reports/20261215-local-round-close-bd38a5cef.md). [Compute](https://github.com/dowlingwong/Agent_paper_B/blob/08f4c87d88fa0cda2c933c347051fcd9a1d246ea/reports/20261215-10-round-close-o.md) reports zero own jobs and zero HTCondor jobs. Job `d3c-watchdog-fix-suites-20261215c` is terminal. TASL-2 was unreachable at 14:27 UTC and TASL-7 had two foreign GPU applications. Compute owns readmission. Before signing, resolve the checks above, obtain integrated acceptance, complete Gate A and notify the author of the 150 GPU-hour reporting line (central estimate with audits 111.54). Production still needs separate authority.

All 64 Writer cards have reports including [the joint November delivery](20261126-01-manuscript-restructure.md). [Appendix review](20261214-writer-round-c10bf828.md), [budget pilot bindings](20261214-01-frozen-map-check.md) and [Q1 review and author decisions](20261214-02-design-paperc-q1-v12.md) remain pending. The [late digits Q2 STOP](20261213-16-q2-freeze-stop.md) stands.
