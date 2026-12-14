# Evidence — compute/20261213-10 monitor-retry fix

Source: TASL-2 remote job `d3c-monitor-retry-suites-20261214b`, root
`/home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214b` (paper base `8d7b1a3e` vs tip
`c4a3a538d4accf47fe0251a0c954635ed9ed3747`, harness unchanged `51c4a169`).
This bundle is a snapshot while the paper matched suite is still running; `DONE`,
`run-record.txt`, `suite/compare.json`, `suite/progress.log` and the restricted root seal are
pending and must be collected by the next round. The two `suite/paper-*.log` files are large and
are not copied here; `suite/compare.json` will carry the counts and symmetric failure-ID diff.

Contents:

- `run.log` — driver/test script log up to the snapshot.
- `focused/*.log` — focused lanes at the final tip.
- `scripts/` — the three remote scripts used (`suites_20261214b` final tip, `suites_20261214a`
  stopped obsolete old-tip job, `focused_20261214b` corrected final-fixture lane rerun for the
  old-tip job).
- `journal-intents.json` — the three journal intent records (old job stopped obsolete, corrected
  focused done, final-tip job running).
- `remote-state.txt` — read-only TASL-2 snapshot at the time of the report.
- `SHA256SUMS` — local seal of this evidence bundle.

No sealed evidence partition, test label or evaluation value was read. Engineering only.
