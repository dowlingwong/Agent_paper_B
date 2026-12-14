# Evidence — `compute/20261213-10` M-1 ancestor paper-commit fix

Engineering evidence only. No lease, GPU, model load, sidecar start, campaign, proposer or protected
partition read was used. This directory is a copy of the sealed output of the TASL-2 run
`d3c-launchfixture-m1-20261214c`; the files are unchanged except for the derived files named below
(`driver.log.sealed-prefix`, `journal-reconciliation-m1.json` and this note).

`driver.log` was appended after the seal (the `SUITE_COUNTS` / `FOCUSED_COUNTS` / `DONE` lines), so
the sealed byte range is shipped separately as `driver.log.sealed-prefix`, whose sha256 is the value
`SHA256SUMS` records for `driver.log`. The full log is kept for the suite receipts.

## Source

| Item | Value |
|---|---|
| Host | TASL-2 (`dowling@100.120.160.70`), remote name `d3c-launchfixture-m1-20261214c` |
| Output root | `/home/dowling/r1_tracks/d3c_launch_fixture_m1_20261214c` |
| Driver | `d3c-launchfixture-m1-20261214c.sh`, sha256 `8cdfb5d95f2e29f85a58450bd0e220941ce48ce13a182e04a3cdc4238b665fb8` |
| Started | `2026-12-14T03:12:54Z` |
| Finished | `2026-12-14T03:27:56Z` (`DONE`) |
| Tip | `2bd42a462cd403fefda8a207b80099e4f7bbecdb`, tree `33efee4c7ead05cd437061557caa88640725608f` |
| Base | `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` |
| Harness | `100dd560a3819853aebe2d366eca581e0bd3014a`; static harness `0af0a49c4bee598231ab6f2193d3e25a93838a9b` |
| Interpreter | `/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python` (Python 3.12.16, NumPy 2.4.4) |
| Remote `SHA256SUMS` | `d422d9cdf2a36c9bcf0171aebca43cd2808918d6d0a274d5366f34719f9a14e8` (51,091 entries; re-hashed on the host) |

## Result

Focused lanes (all zero skipped):

| Lane | Result |
|---|---|---:|
| `fixture-static` | 5 passed |
| `fixture-launch` | 1 passed |
| `feature-bytes` | 18 passed |
| `audit-readiness` | 12 passed |
| `smoke-driver` (includes the three M-1 ancestor tests) | 47 passed |
| `noise-floor` | 2 passed |
| `t0-identity` | 2 passed |

Matched full suite (`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`):

| Run | Failed | Errors | Passed | Skipped | New FAILED/ERROR ids |
|---|---:|---:|---:|---:|---|
| base `8d7b1a3e` | 59 | 6 | 5,958 | 145 | — |
| tip `2bd42a462` | 58 | 6 | 6,365 | 138 | **none** |

`suite/compare.json` is the machine-readable receipt; `new_failure_error_ids` is `[]`.

## Files and hashes

Everything below is shipped in this directory. `sha256sum -c SHA256SUMS` from this directory verifies
the subset seal.

| File | sha256 |
|---|---|
| `driver.log` | `4f2f46add6175f029d5dc1a08e220a6291030765b41ceeef282c07e801f51e7d` |
| `driver.log.sealed-prefix` | `4475f936248ea9e30f2ee2bd267ca64207516b98c6950622052d499fbb55d3ab` (the value `SHA256SUMS` records) |
| `run-record.txt` | `f749b9754f3061b15ee812ee4747c56636e3b17ad483ece58deeebf629381a0a` |
| `DONE` | `d76b1e44b78899ea8d1b5ac5da3786139b31d8a3cfd814dd6f133ff45f6ae112` |
| `suite/base-suite.log` | `18465b3d68d539fe3af2e7da8b33083da58312684091c09c8f80569f574f7047` |
| `suite/tip-suite.log` | `fb79eaa911291c02271b7728751bf81fe28503adb1ca0d578f5013b0407adad8` |
| `suite/compare.json` | `c77ba693cf0c6ac6d51080cd86eb884c542e692a3d8ec8dbd6e4f977d3e45da6` |
| `suite/progress.log` | `d0b2d62fa6b530ed7464f9241e3df4bb88fcf5e658c3be63abd23e4723b49b95` |
| `focused/audit-readiness.log` | `d11659fbe6c16546490a4aa80fdcc6e6f0d956ea7353638fa333e9f3b2be74c1` |
| `focused/feature-bytes.log` | `80cb615b2c424488baa365feb3bdb8326f89a3181efe5de241cb0e60798e0fe3` |
| `focused/fixture-launch.log` | `3b1659fd14b87046d76c161a243dd31df74f83975ec226634b3299a406d6522c` |
| `focused/fixture-static.log` | `3a29287adcd5010bde66d34b4bbe6b91dd5d2641d0bf56a0bf36907f855e470e` |
| `focused/noise-floor.log` | `449f48faab28952069f2e297454c2a3b0f42069bcbc27c7b2b56439fc80297ed` |
| `focused/smoke-driver.log` | `a2c94d4e972c19684238b3e648ac4c5798e81b9758d1c61a79dceff8f3fb6c42` |
| `focused/t0-identity.log` | `449f48faab28952069f2e297454c2a3b0f42069bcbc27c7b2b56439fc80297ed` |
| `d3c-launchfixture-m1-20261214c.sh` | `8cdfb5d95f2e29f85a58450bd0e220941ce48ce13a182e04a3cdc4238b665fb8` |
| `journal-reconciliation-m1.json` | `66141940605f9e25ac6eb883b92d0d126b5fe586a8bd4135869518d3edee9b42` |

## Journal

The live round journal (`$PAPERB_COMPUTE_STATE/round.json`, round `931c1c8a578f474f9bff9d18b050de68`)
keeps the `submitted` intent for `d3c-launchfixture-m1-20261214c`; the supervisor exposes no
`finished` event in the work phase. The terminal facts are recorded in
`journal-reconciliation-m1.json` and in the report. The submitted record's `remote_id` and the
remote root are unchanged.
