# Compute round 20261206-01 — `compute/20261205-04` r3: T1 STOP record text-only fixes

**Task ID.** `compute/20261205-04` — T1 train/dev release rerun on TASL-2, round 3 (response to the
independent delta recheck). No rerun; the attempt stays consumed as a STOP.
**`for: coordinator`** — route a delta recheck of `14c131062`; the author's signed-reading decision
is still open.

**Base SHA.** `origin/main` `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b`; queue
`origin/coord/coordinator` `77443cab828ffa097461363d6a1cba54498141cf`; report base
`origin/coord/compute` `4c01ce1e09983cf3c48eba87f7e160e8bcea90b4`.

**Next action stated before the work.** Apply the independent delta recheck's text-only fixes —
MAJOR M1 (amendment scope), MINOR m1 (diagnostics paths and read method), MINOR m3 (reader-log
before/after), and NITs n1 (61/1,680 total), n2 (`DRIVER_EXIT` line) and n3 (label each revisions
item by the review it answers) — to `STOP_RECORD.md`; update `MANIFEST.sha256`; push the deliverable
branch and report the tip. Do not rerun the release and do not adjust the package.

## Result (five lines)

- **All six requested text fixes are in `STOP_RECORD.md`; no code changed and the STOP is
  unchanged.** Deliverable tip `14c131062de28dd67862b8d42d872c45e2292408` on
  `compute-20261205-04-t1-release` (parent `cd51bcb2f`).
- **M1:** "What happens next" no longer calls the choice signature-only. It states that the reading
  comes from the spec field (`refuse`, spec `7dcc5815…`), that the spec sha256 is sealed in every
  main job record, and that `neg_inf`/`leave_out` needs a reviewed executable change, new C15
  coverage (divergent positive case plus a `refuse` control), a revised release package and PLAN
  rows amending R1-G5-SIGNATURE S8; the alternative is a narrower train/dev roster row under
  `refuse`. The choice is the author's.
- **m1 and m3:** the record now names the 17 `diagnostics.json` files (seven main nodes,
  Titanic, AR control), the direct metadata-read method and the coordinator ratification; it gives
  the reader log's before/after state (no entries from this release before a2; all six a2 entries
  at `22:22:08Z`–`22:22:09Z`).
- **n1, n2, n3:** the record states **61 of 1,680** main-node proposals (3.6 %); explains that
  `attempt-a2/execution.log` ends at Block 2 because `DRIVER_EXIT=2` is captured in `status.txt`;
  and labels each revision item with the review it answers.
- **Tests:** `shasum -a 256 -c MANIFEST.sha256` 9/9 OK; `git diff --check` clean; docs-only (no
  `r1/tests` diff, no executable changed). No release job was submitted.

## Review disposition

| Review | Tip | Verdict |
|---|---|---|
| Compute-side review `compute-20261205-04-t1-release-review` @ `9fcafddcc` | `cd51bcb2f` | ACCEPTED WITH MINORS |
| Independent delta recheck `review-20261205-04-t1-rerun-stop-r2` @ `a555cc42` | `cd51bcb2f` | **NOT ACCEPTED** — B1 and m2 resolved; M1, m1, m3, n1, n2, n3 open |

This round addresses the open independent items. The next independent verdict is the coordinator's
to route; this report claims no acceptance.

## Changed files and hashes

| Item | Value |
|---|---|
| Deliverable branch / tip | `compute-20261205-04-t1-release` @ `14c131062de28dd67862b8d42d872c45e2292408` |
| `STOP_RECORD.md` | sha256 `4a83c740fb1a08a11a9ca1d62ba98912efd17f865a37c0449237859c669cfa4a` |
| `MANIFEST.sha256` | sha256 `f1a0921dcd0b75f66a8460a90f0d63be5821c08d0480a68bbc4d8785da0c4157` |
| Published base | `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b` |
| Signed release package (unchanged) | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| C15 candidate manifest (unchanged) | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| Assembly reader log (unchanged) | `fc9427b63e8d0b15c9a58e5929ff4bff0fef546ad1361447fe590baa6bced0c1` |

The round-3 diff is exactly two files: `STOP_RECORD.md` (+83/−32) and the first manifest line.
`MANIFEST.sha256` verifies all nine committed files in place.

## Evidence and read-only checks

- I re-read only the sealed `ACCESS_LOG.jsonl` **entry metadata** on TASL-2: six entries, all
  `assembly traindev:`, `R1-T1-LABELS-UNSEAL`, UTC `22:22:08Z`–`22:22:09Z`, matching the r2 record.
- I listed the 17 `diagnostics.json` paths named in m1; no campaign, audit, label or evaluation
  value was opened or printed. The counts remain those of the r2 record and `divergence-counts.tsv`.
- No sealed outcome payload (campaign, audit, label or evaluation value) was opened this round;
  only the access-log entry metadata and the diagnostics file list were read. No label, test label
  or evaluation value was read, printed or published.

## Queue recheck

After the deliverable push I fetched again: `origin/main` and `origin/coord/coordinator` were
unchanged at the SHAs above and `tasks/compute/` still ends at
`20261205-04-t1-release-rerun.md`, so no newer Compute card exists. (This report itself advances
`origin/coord/compute`.) The round therefore ends idle on the author's reading decision.

## Jobs, idle and blocked

- **No scheduler or tmux job was submitted this round.** No intent/submitted event was needed; the
  journal's last entries are the a1/a2 release attempts (`t1-traindev-release-20261205-ab10e2dc`
  and `-a2`), both finished.
- **Hosts idle (read-only checks):** TASL-2 and TASL-7 have no tmux server and no our compute
  processes; Ada `ucrtasl` has all eight cards at 5 MiB used and no `zli538` paper job; deepthought
  load 1.55/1.12/1.07 with no Paper B worker. A stale D.3a `watch.sh` (PID 2462496, from the
  30 Nov audit) remains; it is not running a campaign and was left untouched.
- **Elsewhere:** the deepthought schedd shows Paper A route smokes 760285 (running) and 760193
  (held) under `dwong`; they are not Paper B jobs and were not touched.
- **Blocked:** the T1 train/dev release waits on the author's signed-reading decision (A
  `leave_out` / B `neg_inf` / C three-node roster / D no release; `AUTHOR.md`, 6 Dec 00:15
  corrected, recommendation B). Downstream A3/A5 fitting, P.4 phase 2, the arms-frozen record and
  D.3b stay blocked on that receipt. No other Compute card is runnable.

## What happens next

1. Coordinator routes an independent delta recheck at `14c131062`.
2. If accepted, the coordinator merges the record; publication to `main` remains the
   coordinator's.
3. After the author signs a reading route, Compute reruns the train/dev release in a new fresh
   attempt directory from the amended published base. The current attempt is consumed as a STOP.
