# Independent review — T1 train/dev release rerun STOP (`compute/20261205-04`)

**Reviewer.** A fresh independent Compute subagent (`t1-release-stop-reviewer`) that did not write
the unit. Read-only: no repository change, no commit, no push. The coordinator may still route its
own reviewer, as the card provides.

**Unit.** `compute/20261205-04` STOP record on branch `compute-20261205-04-t1-release`, against
published `main` `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b`.

## Reviewed tips and verdicts

| Tip | Revision | Verdict |
|---|---|---|
| `0ded70a85a007b5f6055f790da8dda305f96fccd` | r1 | **FINAL VERDICT: NOT ACCEPTED** on B1 |
| `cd51bcb2f755d7adba4a5728242e56def405484b` | r2 | **FINAL VERDICT: ACCEPTED WITH MINORS** |

## B1 (r1, resolved in r2)

r1 claimed the refusal came *before any access-logged outcome read* and that *no campaign, audit,
label or evaluation outcome was decoded*. That was false. In `derive()`, `read_node()` runs before
`node_rows()`. The assembly opened the signed train/dev sealed reader for `mlab_cifar10` and wrote
**six** entries in `sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl` (campaign ledgers, plan and
audit rows for waves 1 and 2; purpose `assembly traindev:`, lock row `R1-T1-LABELS-UNSEAL`), then
`node_rows()` refused at the first `discarded_divergent` proposal. r2 discloses those six entries,
gives the reader-log hash `fc9427b6…`, distinguishes the unchanged job-code `_access_log.jsonl`
(`e963a896…`), and scopes the claim correctly: no value was tabled, returned, printed or published,
and no test-stage purpose was opened. The reviewer re-read the remote log and confirmed exactly six
train/dev entries. **B1 resolved; no remaining false containment statement.**

## M1 (r1, resolved in r2)

The a2 driver log did not echo the corrected diff base `a481d13c…` or the sealed-reader hash
`bf62e64d…`. r2 adds `attempt-a2/preflight-checks.txt` (sha256 `f44e10e0…`, 664 B) — a read-only
reproduction on the same unchanged checkout: `HEAD=origin/main=ab10e2dc`, `tracked_status=0`,
package `13badbba…`, C15 manifest `ba44d787…`, `diff_rc=0`, `reader_rows=1`,
`reader_sha256=bf62e64d…`, `utc=2026-12-05T22:28:31Z`. The reviewer independently reproduced the
diff (rc 0) and the reader-row hash. **M1 resolved.**

## M2 (r1, resolved in r2)

Both mtimes now carry `-0800`; the divergence table is described as a separate `diagnostics.json`
metadata read, while the refusal is attributed to the sealed campaign ledgers. Sample rows
(`mlab_cifar10` 5/7, `mlgym_houseprice` wave 2 = 10, Titanic wave 1 = 0) match. **M2 resolved.**

## Non-blocking minors

- **m1.** The summary sentence "authorised by the sealed-reader row" is slightly loose: the
  access-log lock is the train/dev release row `R1-T1-LABELS-UNSEAL`, while `bf62e64d…` is the
  separate signed sealed-reader authority cell. The detailed refusal section states the lock
  correctly; no action required.
- **m2.** `preflight-checks.txt` is a summary, not a command transcript: it reports `diff_rc=0`
  without repeating the five spec exclusions or the exact command. `attempt-a2/run.sh` carries the
  exact command and the reviewer independently verified the diff; a future version could quote it
  for self-containment.

## Independently reproduced

- `sha256sum -c MANIFEST.sha256` passes all 9 files, including the new `preflight-checks.txt`.
- Remote a1/a2 `driver.log`, `run.sh`, `status.txt`, `assembly.log` and `divergence-counts.tsv`
  hashes match the record; a1 `DRIVER_EXIT=1` with no `work/`; a2 `DRIVER_EXIT=2` with only
  `assembly.log` (217 B, `34472bc2…`); no tmux server.
- Job-code `_access_log.jsonl` unchanged; six assembly-reader entries and their lock stages.
- Corrected diff base (`a481d13c`, rc 0); sealed-reader hash (`bf62e64d…`); signed note
  (`4000c1db…`) ends `campaign-divergent delta_hat: refuse`; no signed note on `ab10e2dc` chooses
  `neg_inf`/`leave_out`.
- Four sampled divergence rows match the sealed diagnostics; the STOP remains genuine and unchanged.

**Verdict: the r2 record is accurate and sanitized; the STOP is a genuine signed-reading refusal
that requires an author decision.**
