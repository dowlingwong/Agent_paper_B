# D.3a G7 outcome table — build and validation record (1 Dec 2026)

**Task.** `compute/20261201-03` step 1 (build the G7 table; **do not** run the single analysis).
**Base.** `origin/main` `a72b3026afb46ddd577f9156c9555edf5e13ebb8` (the D.3a audit-seal merge).
**Result: PASS for the table. The analysis is NOT run.** The `r1_d3_outcome/v2` table was built
from the 49 admitted G1 chunks and the sealed terminal-audit `g7_rows.jsonl`; it validates on
write and again on read-back. No `d3_analysis.py analyse` invocation occurred.

## Pinned code and inputs

The signed D.3a note pins `paper_commit` `421559da246170f3dcc53a815f5151b58821d6fb` (P5 covers
G7; P11 covers the analysis). The table was therefore built at **`421559da`**, not at current
`main`: `r1/c3/d3/assemble.py` differs at `main`, so a main build would not be the reviewed G7
code.

| Artifact | Value |
|---|---|
| Checkout | clean detached `421559da246170f3dcc53a815f5151b58821d6fb`, `git status --porcelain` empty |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` (note `analysis_sha256`) |
| `r1/c3/d3_outcome_table.py` | `a87343a6c6665432aec5ea8a669e01b8c7ae00d0a7b7d6e72d1b6c88e3225df4` |
| `r1/c3/d3/assemble.py` | `58a64f787d19462d69d0d47b136e172ecde8aa5bba99e41ff2f8bb2efccbe646` |
| Pre-declaration (frozen rev 7) | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Noise source | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| G1 chunks | 49 admitted `<ARM>__<node>__r0` directories; **882** campaign `summary.json` |
| Admission receipt | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| Audit `g7_rows.jsonl` | `923e4dcd28b0f2c9374097eb170b8358f454ebc5692a8ca1790f5ce901621b39`, 7,934 lines |

The audit rows were transferred from deepthought through the Mac two-hop to
`/data1/zli538/paperb_d3a_20261201/g7_audit_20261201/g7_rows.jsonl`; the SHA-256 was checked on
deepthought, on the Mac and on Ada (identical). Only that named audit projection was copied; the
G1 summaries stayed on their Ada evidence path and the 171 MB audit output root was not moved.

## Build

The build ran on Ada (`ucrtasl`), serially, with the signed campaign interpreter
`/data1/zli538/paperb_d3a_20261129/venv/bin/python` (Python 3.11.12) and the campaign shim
`/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada` (numpy 2.4.4, pandas 3.0.3, scipy 1.17.1,
scikit-learn 1.8.0). Exact command: [`COMMAND.txt`](COMMAND.txt); environment:
[`ENVIRONMENT.txt`](ENVIRONMENT.txt).

```
cd /data1/zli538/paperb_d3a_20261201/paper-g7-421559da
PYTHONPATH=<checkout>:<pydeps_audit_ada> PYTHONDONTWRITEBYTECODE=1 \
  /data1/zli538/paperb_d3a_20261129/venv/bin/python -m r1.c3.d3.assemble \
  --stage D.3a --chunk <49 admitted chunk dirs> \
  --audit /data1/zli538/paperb_d3a_20261201/g7_audit_20261201 \
  --predeclaration docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md \
  --out /data1/zli538/paperb_d3a_20261201/g7_outcome_20261201/r1_d3_outcome_v2.json
```

`build.log`: `{"out": ".../r1_d3_outcome_v2.json", "rows": 882, "stage": "D.3a"}`, rc `0`.

## Output and validations

| Artifact | Value |
|---|---|
| Table | [`r1_d3_outcome_v2.json`](r1_d3_outcome_v2.json), 1,199,818 bytes |
| Table sha256 | **`85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0`** |
| Schema / stage | `r1_d3_outcome/v2` / `D.3a` |
| Rows | **882**; unique `(arm,node,instance_seed,repetition)` keys **882** |
| Arms | A0, A0R, A1, A2, FIXR3, EGATE, LADDER — 126 rows each |
| Nodes | the seven D.3a nodes — 126 rows each; 49 arm×node cells |
| `a6_entered` / repetitions | `null` / `1` |
| Seal | [`SEAL.json`](SEAL.json), [`SHA256SUMS`](SHA256SUMS) (8/8 OK), [`VALIDATION.txt`](VALIDATION.txt) |
| `build.log` | the builder's recorded stdout, 117 bytes, sha256 `17b532cd…`; `.gitignore` excludes `*.log`, so the exact bytes were force-added to make the manifest verify. The committed line is the deterministic serialization `json.dumps({"out": …, "rows": 882, "stage": "D.3a"}, sort_keys=True) + "\n"`; its digest equals the `SHA256SUMS` entry. |

The builder calls `d3_outcome_table.build_table`, which ends in `d3_analysis.validate_table`;
after writing, the table was reloaded and `D3.validate_table(table, "D.3a")` was called again
([`validate_g7.py`](validate_g7.py)). Both pass. Further checks: no non-finite `y_raw`; every
`sigma_node` positive and finite; 882 `status = complete`; `ended_on` 751 `worker_runs`, 126
`no_fundable_candidate`, 5 `llm_call_cap`. **13** rows have `final_config_hash =
start_config_hash` and `y_raw = 0` by the pre-declaration rule (10 `openml_breast_w`, 3
`openml_sonar`, all `ended_on = worker_runs`, consistent with the admitted 9.29871 % charged-failure
rate); `last_keep_run` is non-null on them because an earlier keep was demoted at the end. The
pinned `421559da` builder offers no `--check-fallbacks` path (that D.3b-only option is a later `main` addition), so nothing applicable to a D.3a table was skipped. The table file, header pins and all eight manifest entries verify with `sha256sum -c`; the `COMMAND.txt` and `STEP2_ANALYSIS.json` entries were refreshed after the whitespace and `code_commit` fixes.

## Step 2 — the single analysis (not run)

The exact command, interpreter, environment, code commit, input digests and output path are in
[`STEP2_ANALYSIS.json`](STEP2_ANALYSIS.json). It would run once:

```
cd /data1/zli538/paperb_d3a_20261201/paper-g7-421559da
PYTHONPATH=<checkout>:<pydeps_audit_ada> ... \
  /data1/zli538/paperb_d3a_20261129/venv/bin/python -m r1.c3.d3_analysis analyse \
  --d3a <table> --d3b-not-run not_started \
  --predeclaration docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md \
  --out /data1/zli538/paperb_d3a_20261201/g7_analysis_20261201/d3_analysis_20261201.json
```

`d3_analysis.py` was imported only for `validate_table`; `analyse` was not invoked. Step 2 waits
for the coordinator's GO line in a later card and is run exactly once, with no re-run on any
outcome.

## Decided alone

- Built on Ada at `421559da` (the note's pin) rather than `main`, because `assemble.py` differs at
  `main`; kept the G1 summaries on their sealed evidence path.
- Transferred only `g7_rows.jsonl` (1,885,288 bytes) through the Mac two-hop and staged it as an
  audit projection with its verified digest; did not move the 171 MB audit root.
- Fixed a key-name bug in the first validation script (`final_config_sha256` vs
  `final_config_hash`) before committing; the recorded `VALIDATION.txt` is the corrected run.
- Did not run the single analysis; did not build D.3b/HPO-REF tables.

## Review and next

Independent review is requested on this branch. After its verdict is ACCEPTED, the coordinator
can publish the table and give the GO for the one-time analysis in step 2.
