# Track P P.4 phase 2 / A5 stage note draft

Task `local/20261206-13`. The proposed evidence population is the released train/dev
of both T0 sweeps and the eight-node T1 release. For the precise comparison grid,
guarded command, accepted source records and estimated costs, use the [companion package][grid].
The [launch handoff][launch] binds the reviewed caller and the fit launcher as separate checkouts.
The author decides the scope, launch and reporting threshold in one stage approval.

```text
approved: true
phase: 2
label: EVIDENCE (Track P phase 2, released train/dev only)
paper_commit: a951e25c430c5626786829f87417dbf76c32fe60
data_spec_sha256: a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb
sweep1_train_dev_receipt_sha256: f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1
sweep2_train_dev_receipt_sha256: de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c
T1_train_dev_receipt_sha256: aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604
split_sha256: 4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a
g5_tail_amendment_sha256: edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d
g5_readings_amendment_sha256: 6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8
phase2_second_guard_preflight_sha256: b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df
project_signed_launch_commit: 4b79adc34be97353213ea36217c6b3340f44c43f
spec_sha256: 184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac
run_id: trackp-p4-p2-a5-20261206-a
stage_reporting_threshold_gpu_hours: 255
signed_by: author, 6 Dec 2026, in the coordinator session
```

The verified project-signed commit adds the exact [launch spec][spec] as its only file on parent
`5951ab04013f508d453c6cc114a1b157a2f093bd`. Its Git signature verifies against the committed project
signers as `r1-p4-phase1-20261128` with fingerprint
`SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`. The data caller stays at
`a951e25c430c5626786829f87417dbf76c32fe60`. A change to that caller requires a new data spec and final preflight.

The [costed roster][grid] has 72 full-population grid fits, 324 nonempty fold grid fits and 72 learning
fits at the eligible 250, 500 and 1,000-row points in the sizing proxy. The 2,000-row point applies only
where the actual training manifest exceeds 2,000. Kev uses its native readout. Both primary Qwen controls use the fresh LayerNorm plus linear readout
under R1-CONTROL-READOUT. The secondary bin-token reporting scope is recorded separately when the
arms are frozen. Select from uncalibrated common primary dev predictions
and fit temperature on non-inert dev after selection. The preregistered leave-one-suite-out test report
stops on the empty autoresearch suite under R1-BX-D8-CONFIRM-V31. Keep the two computable T1 suite folds.
The post-freeze test or evaluation release and D.3b launch each require their own authorization.

The provisional price is **203.25 step GPU-hours** and **254.07 held device-hours** with the 25% planning
allowance. Propose **255 held device-hours** as the reporting threshold under R1-NO-TIMEOUT. The reviewed launcher
hard-codes the 255 threshold and run ID `trackp-p4-p2-a5-20261206-a`. Changing either requires
a new launcher review. Report actual
step GPU-hours, actual leased device-hours, and observed other-process count and memory separately by
attempt. Fit and timing estimates use phase-1 measurements. The 896-token upper bound is inferred from
serialization limits. Peak memory and throughput at the full length remain to be measured. Reprice the
actual roster after manifest counts and compatible Ada timing.

The signed [G.5 readings amendment][readings] is a textual binding for the preflighted data guard.
The launch wrapper additionally checks those published bytes. The bound receipt is the
[final Ada preflight][preflight]. Its 14-case guard matrix is documented in the [independent review][review].

Append the following row under a dated author decision in PLAN §10 after signature and publication.
Replace the date and note hash placeholders and keep the decision cell's wording and punctuation exact.
Record the author's quote in the dated heading or surrounding prose.

```text
| R1-P4-PHASE2-A5-LAUNCH | Use the signed P.4 phase-2 authorization `docs/r1/authorizations/trackp_p4_phase2_YYYYMMDD.md` (sha256 `<approved-note-sha256>`). |
```

[grid]: ../proposals/trackp_p4_phase2_20261206/GRID_AND_PREFLIGHT.md
[runbook]: ../runbooks/P4_PHASE2_LABEL_FREE_PREFLIGHT_20261130.md

[launch]: ../proposals/trackp_p4_phase2_20261206/LAUNCH_HANDOFF.md
[spec]: ../proposals/trackp_p4_phase2_20261206/LAUNCH_SPEC.json
[readings]: T1_G5_READINGS_AMENDMENT_20261206.md
[preflight]: ../reports/p4_phase2_final_preflight_20261206/captures/final-preflight.json
[review]: ../reviews/P4_PHASE2_FINAL_PREFLIGHT_REVIEW_20261206.md
