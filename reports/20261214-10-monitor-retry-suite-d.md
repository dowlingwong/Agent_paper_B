# `compute/20261213-10` — matched-suite job d terminal PASS; launch-07 prep resumed as job b

**Task.** `compute/20261213-10` (D.3c engineering smoke, launch-07 preparation).
**Base SHAs at start.** `origin/main` `739534f4d3a29ed5a30557fb7fd16620d7106bbe`;
`origin/coord/coordinator` `b587073f859b877882858371046c1e85c76992ba`;
`origin/coord/compute` `1bb2c9d84a506fce2f60b77bd8ded263b6096d14`; planning revision
`d24a0159efe51d4ca382e2299a9fb592050d93fa`.
**Next action stated before work.** Collect job d terminal state and report the matched-suite
compare; then resume launch-07 preparation with the `R1-D3C-M9-RACE-EXCLUSION` coded into
the prep job's new-id check (the card's 21:45 update). No lease, no proposer.

## Result (five lines)

- **Job d matched suite PASS with zero new and zero missing FAILED/ERROR ids.**
  `d3c-monitor-retry-suites-20261214d` finished `DONE 2026-12-14T20:37:06Z` on TASL-2
  (`tmux -L default` pane `%25`, pid `3030914`; root
  `/home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214d`; script sha256
  `cd4ef9bb3f6a696e88e20d8b34acef13aef624624d0b35df1662cdbd691b96a1`).
  Paper base `8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4`: 58 failed / 6 errors / 5,959 passed /
  145 skipped; tip `c4a3a538d4accf47fe0251a0c954635ed9ed3747` (tree
  `3845db60fc0dcf433b713527497ee025a2c3b497`): 58 failed / 6 errors / 6,414 passed / 138
  skipped. `new_failure_error_ids = []`, `missing_failure_error_ids = []`, `zero_new_failures =
  true`. This is the same base/tip/harness as job c, with no exclusion needed.
- **Focused lanes in job d copy:** all 14 lanes pass with zero skips (84 passed total across the
  lanes; includes `harness-c1` 68 and `harness-integration` 16, no harness file changed from
  `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`).
- **Seal hashes:** root `SHA256SUMS` sha256
  `57744dc8dc6f14b247f148218c16958a5e108e2a761ef7a31b48429e120044b5`;
  `suite/compare.json` sha256
  `eaa5b38680b019d62027a169e9907351da95baaac8e47ced57f1a36e68bf18c9`; `DONE` sha256
  `4fd9aacb0613052837caf71e6687201e13218dc7f6578c5f26637c10fb9c0be2`; `run-record.txt` sha256
  `f7f9316b5ba2a00b918b8145e9487dd8f98129cbd4ba863164a6ad6ba2f1b457`.
- **Matched-suite receipt choice follows the card:** bind job c's pair with exactly the single
  documented `R1-D3C-M9-RACE-EXCLUSION` id (job c observed 59 failed / 6 errors; filtered 58
  failed / 6 errors / 6,413 passed; `excluded_ids =
  ["r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process"]`, basis cites
  PLAN §10 14 Dec (h) and this card, job d recorded as zero-new corroboration). Job d evidence
  is preserved in this report's evidence directory.
- **Launch-07 preparation resumed as a new attempt.** New script
  `/home/dowling/r1_tracks/launch07_prep_20261214b.sh` sha256
  `87217ece61cddc1c4fe6fe96635e78260d3b9ff8cf53577bd4542b0c16ef1cba` (prep-a script preserved;
  only changes: new root `d3c_launch07_prep_20261214b`, verify/reuse the clean `launch-07`
  checkouts at `c4a3a538d` / `51c4a169`, copy job c and job d evidence, apply the one-id M9
  exclusion with recorded basis). Intent recorded before submission; submitted in
  `tmux -L d3c-l07` main window `prep2` pane `%2` pid `3136220` inside the existing
  `d3c-smoke-launch07-driver-20261214a.scope`; remote_id recorded in the journal. No lease,
  proposer, GPU worker, model call or protected read.

## Review verdict, hashes, journal

- **Review verdict:** no new code unit. Tier-E acceptance of driver `c4a3a538d` is
  `d0428111995da08d6fafc04cdc984442e178591d`; job d gives an independent zero-new matched suite
  and job c gives the exclusion receipt required by the card.
- **Journal:** job d had been left `submitted`; no terminal event exists for job d in the
  work-phase API, so terminal facts are preserved here and in the report evidence (journal
  remains as recorded by the prior round). Prep job b has `intent` + `submitted` entries with
  key `d3c-launch07-prep-20261214b`. No duplicate submission; job c terminal sealed; job d
  terminal sealed.

## Idle, running elsewhere and blocked

- **Running (ours):** `d3c-launch07-prep-20261214b` (TASL-2 CPU, focused lanes → final-fixture
  → build bindings → Gate A incl. full 4-arm stub rehearsal; no proposer).
- **Idle:** TASL-2 GPU (394 MiB, no compute apps); TASL-7 (48 MiB, no apps, no tmux, no
  proposer); Ada/deepthought no Paper B job.
- **Blocked:** fresh TASL-7 proposer and Gate B wait on launch-07 prep completing Gate A;
  `compute/20261213-13` remains blocked on unsigned pilot pins / Local runner integration;
  stale boot items `20261126-00`, `20261126-04` (kit c1) and G.1b remain superseded.

## What the next round should check

1. Prep job b terminal (`DONE` with `gate_rc`), `/home/dowling/r1_tracks/d3c_launch07_prep_20261214b/BUILD_SUMMARY.json`,
   `gate-a-07.txt`, binding hashes and rehearsal seal; report for Gate B.
2. After Gate B: fresh TASL-7 proposer, rebind runtime-07 / launch-07 / addendum H, final Gate A
   on published bytes, publish H, explicit "D.3c launch-07 go" before any lease.
3. Preserve prep a/b roots, all job c/d roots, and all prior attempt roots; no resume or
   deletion.

Branch: `compute-report-20261214-10-launch07-prep` (this interim report; fast-forward to
`origin/coord/compute`).
