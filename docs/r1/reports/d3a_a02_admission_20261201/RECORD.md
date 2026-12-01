# D.3a a02 terminal-audit admission receipt (compute/20261201-01 item 2)

**Task.** `compute/20261201-01` item 2 — the a02 admission receipt the D.3a terminal-audit
addendum requires: 49 chunk seals, roster and charged counts, the pooled charged-failure rate
against the frozen §10 18.53 % STOP, and the sealed summaries, with a record and an independent
review. No audit was started.

**Base.** `origin/main` `2365285749674ecb152a1e339e1a6a287b17cea5` (1 Dec 2026, merging the
Paper C (b) reissue; the D.3a audit addendum is signed at `02180f04`).
**Card.** `origin/coord/coordinator` `597af69ec` (`tasks/compute/20261201-01-recovery.md` item 2;
`tasks/compute/20261201-02-signed-launches.md` starts the audit only after this receipt is
reviewed).
**Deliverable branch.** `compute-20261201-01-d3a-a02-admission`.
**Run identity.** `d3a-prod-20261128-a`, Ada attempt `a02`, campaign paper commit
`421559da246170f3dcc53a815f5151b58821d6fb`.

**Result: PASS.** The a02 campaign clears the frozen §10 campaign gates. All **49 / 49** chunks
finalized with `chunk_rc=0`; all **49** original chunk `SHA256SUMS` seals verify; **882**
campaigns; **17,368** charged worker runs; **1,615** charged worker failures (1,593
`invalid_config` + 22 `runtime_error`) = **9.29871 %**, below the **18.53 %** stage STOP. The run
is one GPU model throughout (`NVIDIA RTX 6000 Ada Generation`, `GPU-3719bd35-06de-4674-7c7a-e56136fed589`,
Ada card 7), the driver exited 0 at `2026-11-30T22:11:33Z` and released its leases.

## The receipt

`ADMISSION.json` — schema `r1_d3a_audit_admission/v1`, compact UTF-8 JSON, 49 `chunks` entries
keyed by `<ARM>__<node>__r0` with `seal_sha256` (the original chunk `SHA256SUMS` digest),
`charged_runs` and `worker_failures`.

| Field | Value |
|---|---|
| `ADMISSION.json` sha256 | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| bytes | 7,542 |
| `run_id` / `attempt` | `d3a-prod-20261128-a` / `a02` |
| `predeclaration_sha256` | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| `section_10_verdict` | `PASS` |
| reproduction | a second full builder run on the same tree is byte-identical (`sha256sum` of both runs equal) |

The test for the projection that later consumes this file is in
`r1/c3/d3/audit_launcher.py` at `c577cd8f` (`_admission`, lines 267–292): it checks the same
schema keys, the 49-name roster, `seal_sha256` against each staged chunk seal, `charged_runs`
against the sum of the campaigns' sealed `snapshots/final.json` `w`, and
`10000 × Σworker_failures ≤ 1853 × Σcharged_runs`. This receipt was built to that definition.

## Totals and sealed summaries

| Field | Value |
|---|---|
| Finalized chunks | **49 / 49**, all `chunk_rc=0` (driver `status.log` exits 01–49 in order) |
| Campaigns | **882** (49 × 18) |
| Charged worker runs | **17,368** |
| Charged failures | **1,615** = 1,593 `invalid_config` + 22 `runtime_error` |
| Pooled rate | **9.29871 %** vs **18.53 %** STOP (margin 9.23 pp) |
| Precheck rejections | 172 `proposal_precondition_failed` records, counted separately and not charged |
| Control-plane skips | 1,165 records (`execution_status=failed`, `failure_category=null`, `worker_mode=control_plane`, `decision=skipped`), outside the charged denominator per the reviewed `compute/20261130-09` definition |
| Replicate ledger | 4,788 EGATE/FIXR3 replicate records, **0** failed (`success=true`), so the replicate contribution to the charged rate is zero |
| `runtime_error` classes | 22 / 22 are the pre-admitted truncated-mapping YAML `ParserError` (`ParserError: while parsing a flow mapping`); no unadmitted runtime error |
| GPU model / uuid | one: `NVIDIA RTX 6000 Ada Generation` / `GPU-3719bd35-06de-4674-7c7a-e56136fed589` |
| Driver | started `2026-11-29T18:29:38Z`, `driver_rc=0`, ended `2026-11-30T22:11:33Z`, `leases_released` |
| Lease record | `lease_end.txt`: `ended_utc=2026-11-30T22:11:33Z` |

Per arm (charged runs / failures / rate):

| Arm | Chunks | Runs | Failures | Rate |
|---|---|---|---|---|
| A0 | 7 | 2,520 | 333 | 13.2143 % |
| A0R | 7 | 2,520 | 364 | 14.4444 % |
| A1 | 7 | 2,520 | 330 | 13.0952 % |
| A2 | 7 | 2,500 | 345 | 13.8000 % |
| EGATE | 7 | 2,520 | 0 | 0.0000 % |
| FIXR3 | 7 | 2,268 | 0 | 0.0000 % |
| LADDER | 7 | 2,520 | 243 | 9.6429 % |

FIXR3 ends at `no_fundable_candidate` after 18 charged runs per campaign (324 per chunk); A2 has
two campaigns that ended early (20 fewer runs). Both are the sealed chunk behavior, not a STOP.

Per node (charged runs / failures / rate):

| Node | Chunks | Runs | Failures | Rate |
|---|---|---|---|---|
| digits_mlp | 7 | 2,484 | 0 | 0.0000 % |
| openml_breast_w | 7 | 2,484 | 439 | 17.6731 % |
| openml_climate | 7 | 2,480 | 298 | 12.0161 % |
| openml_credit_approval | 7 | 2,484 | 350 | 14.0902 % |
| openml_ionosphere | 7 | 2,484 | 283 | 11.3929 % |
| openml_sonar | 7 | 2,484 | 245 | 9.8631 % |
| tabular_mlp | 7 | 2,468 | 0 | 0.0000 % |

The per-chunk rows, including `seal_sha256`, `summary_sha256`, `chunk_sha256`,
`retry_ledger_sha256`, driver times, `invalid_config`, `runtime_error` and the precheck counts,
are in `captures/gates.json`.

## Frozen §10 campaign gates: what was re-derived and what is attested

| §10 gate | How this receipt establishes it |
|---|---|
| 49 chunks, stage complete, no chunk STOP | driver `status.log` has `chunk_rc=0 tag=01…49` in order; `DRIVER_EXIT=0`; every `chunk.json` has `status=complete`; no `*STOP*` file in the runs tree and no `stop` line in the driver log |
| 49 original chunk seals | each chunk's `SHA256SUMS` was verified with `sha256sum -c` (49/49 OK) and its raw-byte sha256 is in the receipt (`captures/gates.json` `seal_verified=true`) |
| Pooled worker-failure rate ≤ 18.53 % | **9.29871 %**, re-derived by the reviewed monitor over the complete set and recomputed on the launcher's `final["w"]` denominator |
| W ≤ 20 and LLM-call cap ≤ 80 per campaign | every `chunk.json`: `W=20`, `llm_cap=80` (49/49) |
| Declared instance seeds | every `chunk.json` lists exactly `<node>__s6201…s6218` (18 per chunk, 49/49) |
| One GPU model per instance / per closed-loop instance | one model and one uuid in all 49 chunks; `gpu_binding.json` binds Ada card 7 `GPU-3719bd35…` to the run; `gpu_after_stop.txt` shows the card 7 MiB footprint back to 5 MiB |
| Proposer host, model, thinking and cache flags | every `chunk.json`: `proposer_check=pass`, `proposer_observed=gemma4_31b`, `model_check=pass`; the signed launch binding (`launch.status`) records `checkout`, `note_sha256`, `manifest_sha256`; `environment_check.json` and `PRELAUNCH_CHECKS.txt` are the launch gate bytes |
| `predeclaration_sha256` | `25960536…`, verified byte-identically on the `421559da` campaign checkout |
| No test/evaluation read and no D.3 output used to train/tune | **attested, not re-derived**: this is a property of the reviewed campaign code at `421559da` and the signed note; this receipt reads only campaign metadata (`w`, chunk identity, `runs.jsonl` failure classes and their first exception line) and no label or evaluation value |
| Pre-admitted `runtime_error` classes only | 22 / 22 runtime_error records carry `ParserError: while parsing a flow mapping` in their raw log (`captures/a02/runtime_error_classes.txt`); no other class appears |
| Parse-share and in-run STOP guards | **attested by completion**: the in-run guards would have stopped the chunk/driver; no chunk is `stopped` and the driver completed all 49. The failure classes are counted in the pooled rate above |

## Reproducibility

- `captures/d3a_analysis.py` is the reviewed monitor from `compute/20261130-09`, byte-identical
  at `426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f`; its 49-chunk output is
  `captures/d3a_failure_analysis_49chunks.json`
  (`007084414d3de7d302f13649c0c30a211c37cf1944274fcf6e5959e49078accc`).
- `captures/build_admission.py` builds the receipt from `chunks.tsv`, the chunk seals, the
  campaign `snapshots/final.json` `w` and the monitor output; two runs produced the identical
  receipt.
- Inputs: `chunks.tsv` `2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4`,
  final `driver.log` `072431b8e1ce20cc793f16c3ef2ae5d307185abd89e7b48f2e63d33a0823d6ec`
  (`status.log` is byte-identical, the driver writes both),
  `manifest.json` `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577`.
- No file in the Ada run tree was written by this unit; the builder is read-only over the
  evidence and writes only under `work/d3a_admission_20261201/`.

## Hashes

| File | sha256 |
|---|---|
| `ADMISSION.json` | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| `captures/gates.json` | `b6a1c9fd3d5e619328ff615106abc6413d00761ffb1290b5e2a173be9d579e3e` |
| `captures/d3a_analysis.py` | `426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f` |
| `captures/d3a_failure_analysis_49chunks.json` | `007084414d3de7d302f13649c0c30a211c37cf1944274fcf6e5959e49078accc` |
| `captures/chunks.tsv` | `2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4` |
| `captures/manifest.json` | `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577` |
| `captures/build_admission.py` | `7976b8edaaea4eda11fbbf60bf92da8a5f4100cfe287568c83d413e77326787b` |
| `captures/a02/launch.status` | `0405a6e6bfb6a5e60c0df4d5cf48215fe041718f319975270074ca089fb904a1` |
| `captures/a02/driver.log` | `072431b8e1ce20cc793f16c3ef2ae5d307185abd89e7b48f2e63d33a0823d6ec` |
| `captures/a02/status.log` | `072431b8e1ce20cc793f16c3ef2ae5d307185abd89e7b48f2e63d33a0823d6ec` |
| `captures/a02/lease_end.txt` | `8b2f53ab139835328aa76ff31e2d10e1359affcba3400a065fc85e0c593edcb2` |
| `captures/a02/environment_check.json` | `303a54776a4cd7d8f2b6c34fad9ec984f94da9eba6436753e066c6ba34125b9c` |
| `captures/a02/gpu_binding.json` | `a831ac66619d11602abfd6a8f8bce6971ff3cecaa95965f466bf7741e7f81453` |
| `captures/a02/run_id_ledger_a02.json` | `4794f31c0c29fb645266de894d7f45a72c73c1a7fb4d178a52d928fed28b3e4d` |
| `captures/a02/PRELAUNCH_CHECKS.txt` | `a0c33a43b7254fd2442310f624045489420eee74942ae1134316d7831a5d604a` |
| `captures/a02/guard.log` | `f802166aea6795fb10912f029966548c1d9070062255914dc181d4c615abb5ee` |
| `captures/a02/instance_cap_stop_checks.txt` | see `SHA256SUMS.txt` |
| `captures/a02/runtime_error_classes.txt` | see `SHA256SUMS.txt` |
| `captures/ada_snapshot_20261201.txt` | `c733f7c534c219738be0d77869f9e471244206208a61f0e729f80d249c5bcd24` |

`SHA256SUMS.txt` covers every file in this directory except itself.

## Tests

No `r1/` or other repository code changed: this is a read-only record plus its captures, so no
`r1/tests` run applies. The verification is the 49 seal checks, the 49-chunk monitor run, the
independent per-chunk re-derivation in `captures/gates.json`, and the byte-identical second
builder run.

## What this does not replace

The signed addendum `docs/r1/authorizations/d3a_audit_20261130.md`
(sha256 `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7`), the launcher's
`_authority` check, the clean `c577cd8f` audit checkout with the four published authority
overlays, the staging projection, the transfer seal, the deepthought pre-dispatch conditions and
the detached GO. Those belong to `compute/20261201-02` and start only after this receipt is
reviewed.

## Decided alone

Reused the reviewed `compute/20261130-09` monitor unchanged rather than writing a second
definition of a charged failure; used the launcher's own `final["w"]` denominator for
`charged_runs` and cross-checked it against `summary.json["worker_runs"]` on all 49 chunks (all
equal); verified every chunk's full `SHA256SUMS` rather than only the audit-selected files;
placed the receipt under `work/d3a_admission_20261201/` so the evidence tree and the signed
staging path are untouched; did not stage, transfer or start anything on deepthought.

## What happens next

1. Independent review of this branch. If accepted, the receipt digest
   `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` becomes `ADMISSION_SHA`
   for the staging handoff.
2. `compute/20261201-02`: clean `c577cd8f` checkout + the four authority overlays, stage, transfer,
   deepthought conditions, detached GO. A co-tenancy breach during the audit is a sealed STOP.
