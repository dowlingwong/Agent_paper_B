# G.5 S13 locks — re-check of review minors

- **Task:** `compute/20261201-05` — G.5 S13 CPU-set locks: hold them now, and audit every TASL-2
  attempt.
- **Base:** `origin/main` `b732de8f5d6d42761f663bc8dd03002b62141203`.
- **Prior reviewed tip:** `4a4dada665af7a768f491738bf09430d22c022bf`.
- **Re-checked tip:** `44b91e24fd295b572778c2af9c2ccf6398d63c8c`
  ("apply review minors (P11 line, running-row provenance, refusal scope)").
- **Prior review:** `docs/r1/reviews/G5_S13_LOCKS_REVIEW_20261201.md` on branch
  `compute-20261201-05-g5-s13-locks-review` (`8bc70d5f8`).
- **Re-check branch:** `compute-20261201-05-g5-s13-locks-review-r2`.

## Method

I reviewed only the delta `4a4dada66..44b91e24f` (four files: `RECORD.md`, `SHA256SUMS`,
`collect.py`, `g5_tasl2_attempt_ledger.json`) and re-ran the checks that the fixes touch. I verified
the P11 line numbers against the actual launch checkout's `g5_job.py`; recomputed `SHA256SUMS`;
recounted the ledger (29 rows: 28 finished + 1 running) and re-compared it with `audit-data.json`
and the RECORD table; re-ran the edited `collect.py` on TASL-2 through stdin; and read the seven
`_refusals/*.json` records to check the new Gap 5.

## Findings

1. **Minor — Gap 5's "they have no job record and never started" is false for three of the seven
   refusals.** In `RECORD.md` Gap 5:

   > `_refusals/` holds seven `refused_before_run` JSON records (six in the run, one houseprice
   > pre-job refusal); they have no job record and never started, ...

   Three of the seven are full `g5_tasl_job_record/1` refusal records with a `started_utc` and a
   `gpu0.lock` lease:
   - `mlab_ogbn_arxiv-20261129T172253Z-2457743-...json`: `started_utc` 2026-11-29T17:22:53Z,
     lease PID 2457743, stopped at the affinity check.
   - `mlgym_fmnist-20261130T074323Z-2955190-...json`: `started_utc` 2026-11-30T07:43:23Z,
     lease PID 2955190, stopped at the affinity check.
   - `mlgym_houseprice-20261201T145121Z-127441-...json`: `started_utc` 2026-12-01T14:51:21Z,
     lease PID 127441, stopped on the missing proposer `server_record.json`.

   They made no `attempt-*` directory and never ran the engine, so they are correctly excluded from
   the 28+1 count, but "no job record and never started" is inaccurate. The houseprice refusal also
   held `gpu0.lock` at 14:51:21Z, 22 s before the actual `campaigns-wave2` attempt started at
   14:51:43Z; it is not an attempt, but it is part of the gpu0 serialization story. Suggested
   wording: "seven `refused_before_run` records; they made no `attempt-*` directory and never ran
   the engine. Three of them are full `g5_tasl_job_record/1` refusal records that had already
   started and taken `gpu0.lock` before the pre-run check stopped them."

2. **Note — the running-row affinity is still a narrative claim, not a captured value.**
   `RECORD.md` now says the running attempt's `0-7` affinity "comes from the launch `taskset` and
   the host-side process check"; that is true (I re-checked `taskset -pc 152551` → `0-7`), but
   `collect.py` still hard-codes `affinity=[0,1,2,3,4,5,6,7]` for the running row and
   `audit-data.json` contains no host-side affinity check. The statement is correct; the artifact
   would be stronger if the check were captured.

## Verified fixes

- **P11 citation.** `g5_job.py:1414-1418` is the engineering-P11 block; the lease call is line
  1416; line 1420 is the addendum `cpu_preflight`. §2 and Gap 2 now state this, and Gap 2 includes
  the P11 exception. Correct.
- **Running row.** The RECORD table now reads `pid 152551 (attempt.json; no job record yet)` and
  the ledger reads `pid 152551 from attempt.json (job_record.json not yet written)`. Correct at
  audit time; the job still had no `job_record.json` at re-check.
- **Gaps 4 and 6, and the `collect.py` note.** The provenance-of-"not held" gap and the
  collector-double-count caveat are correct; the added two-line comment in `collect.py` is
  comment-only, and rerunning the edited collector still reproduced `audit-data.json` byte-for-byte
  (sha256 `8660702980d83398f876b94e592583c737e83d858c6e69e7790645d13836d7d5`).
- **`SHA256SUMS`.** Regenerated correctly; all four entries match the files
  (`RECORD.md` `89b38dd0...`, ledger `9f652606...`, `audit-data.json` `86607029...`, `collect.py`
  `7d5cb026...`).
- **No collateral change.** The ledger still has 29 unique rows (28 finished + 1 running); its
  rows still match `audit-data.json`, and the RECORD table still matches the ledger. No other
  file changed between `4a4dada66` and `44b91e24f`.

The P11, running-row and collector fixes are correct and introduce no new error. The only new
defect is the inaccurate "no job record and never started" sentence in Gap 5; the 28+1 count and
the substantive audit are unaffected.

FINAL VERDICT: ACCEPTED WITH MINORS @ 44b91e24fd295b572778c2af9c2ccf6398d63c8c
