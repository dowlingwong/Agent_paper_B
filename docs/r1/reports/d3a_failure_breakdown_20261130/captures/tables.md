### Per finalized chunk

| chunk | arm | node | charged runs | invalid_config | runtime_error | failures | rate % |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | A0 | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 2 | A0R | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 3 | A1 | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 4 | A2 | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 5 | EGATE | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 6 | FIXR3 | digits_mlp | 324 | 0 | 0 | 0 | 0.00 |
| 7 | LADDER | digits_mlp | 360 | 0 | 0 | 0 | 0.00 |
| 8 | A0 | openml_breast_w | 360 | 94 | 1 | 95 | 26.39 |
| 9 | A0R | openml_breast_w | 360 | 97 | 1 | 98 | 27.22 |
| 10 | A1 | openml_breast_w | 360 | 90 | 1 | 91 | 25.28 |
| 11 | A2 | openml_breast_w | 360 | 90 | 1 | 91 | 25.28 |
| 12 | EGATE | openml_breast_w | 360 | 0 | 0 | 0 | 0.00 |
| 13 | FIXR3 | openml_breast_w | 324 | 0 | 0 | 0 | 0.00 |
| 14 | LADDER | openml_breast_w | 360 | 63 | 1 | 64 | 17.78 |
| 15 | A0 | openml_climate | 360 | 62 | 1 | 63 | 17.50 |
| 16 | A0R | openml_climate | 360 | 65 | 1 | 66 | 18.33 |
| 17 | A1 | openml_climate | 360 | 61 | 3 | 64 | 17.78 |
| **total** | | | **6048** | **622** | **10** | **632** | **10.4497** |

### Per node against the rev 7 basis

| node | chunks finalized | charged runs | invalid_config | runtime_error | failures | observed rate % | basis failures/trials | basis rate % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| digits_mlp | 1,2,3,4,5,6,7 | 2484 | 0 | 0 | 0 | 0.00 | 0/360 | 0.00 |
| openml_breast_w | 8,9,10,11,12,13,14 | 2484 | 434 | 5 | 439 | 17.67 | 88/360 | 24.44 |
| openml_climate | 15,16,17 | 1080 | 188 | 5 | 193 | 17.87 | 84/360 | 23.33 |
| **pooled** | | **6048** | **622** | **10** | **632** | **10.4497** | **341/2520** | **13.53** |

Nodes not yet started: `openml_credit_approval`, `openml_ionosphere`, `openml_sonar`, `tabular_mlp` (the four pending chunks on `openml_climate` are `A2`, `EGATE`, `FIXR3` and `LADDER`).

### Per arm

| arm | chunks finalized | charged runs | invalid_config | runtime_error | failures | rate % |
|---|---:|---:|---:|---:|---:|---:|
| A0 | 1,8,15 | 1080 | 156 | 2 | 158 | 14.63 |
| A0R | 2,9,16 | 1080 | 162 | 2 | 164 | 15.19 |
| A1 | 3,10,17 | 1080 | 151 | 4 | 155 | 14.35 |
| A2 | 4,11 | 720 | 90 | 1 | 91 | 12.64 |
| EGATE | 5,12 | 720 | 0 | 0 | 0 | 0.00 |
| FIXR3 | 6,13 | 648 | 0 | 0 | 0 | 0.00 |
| LADDER | 7,14 | 720 | 63 | 1 | 64 | 8.89 |

### Projection to 49/49

| projection | remaining chunks | remaining charged runs | projected remaining failures | total charged runs | projected total failures | projected rate % | crosses 18.53 % |
|---|---:|---:|---:|---:|---:|---:|---|
| P1_node_observed_then_basis | 32 | 11340 | 1417.00 | 17388 | 2049.00 | **11.784** | no |
| P2_basis_all_remaining | 32 | 11340 | 1493.70 | 17388 | 2125.70 | **12.225** | no |
| P3_pooled_observed_all_remaining | 32 | 11340 | 1185.00 | 17388 | 1817.00 | **10.450** | no |

Break-even: the 11340 remaining charged runs would need **22.84 %** charged failures (2590.0 failures) for the pooled rate to exceed 18.53 %.

### runtime_error records (10)

- `openml_breast_w__s6202:budget-12:runtime_error (chunk 8)`
- `openml_breast_w__s6202:budget-12:runtime_error (chunk 9)`
- `openml_breast_w__s6202:budget-12:runtime_error (chunk 10)`
- `openml_breast_w__s6202:budget-12:runtime_error (chunk 11)`
- `openml_breast_w__s6202:budget-12:runtime_error (chunk 14)`
- `openml_climate__s6217:budget-7:runtime_error (chunk 15)`
- `openml_climate__s6217:budget-7:runtime_error (chunk 16)`
- `openml_climate__s6210:budget-20:runtime_error (chunk 17)`
- `openml_climate__s6217:budget-7:runtime_error (chunk 17)`
- `openml_climate__s6218:budget-26:runtime_error (chunk 17)`

All ten are the pre-admitted truncated-mapping YAML `ParserError` (R1-SWEEP2-RTE-DIAG); the analysis applies the §10/P7 reclassification but keeps the production label in this table. They are counted as charged failures, as rev 7 §10 requires.
