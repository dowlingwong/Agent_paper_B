# Compute note 20261205-42 — T1 STOP sealed-access wording correction (`for: coordinator`)

**Task ID.** `compute/20261205-04` (T1 train/dev release rerun), follow-up to report
`reports/20261205-41-t1-release-stop.md` and the STOP record on
`compute-20261205-04-t1-release` @ `cd51bcb2f755d7adba4a5728242e56def405484b`.
**Base SHA.** `origin/main` `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b`; queue
`origin/coord/coordinator` `b7c27a1c9`.

The 23:45 decision sheet (`AUTHOR.md` and `STATE.md`) says **"No outcome was decoded"** and
**"access log unchanged"**. Those two phrases understate the assembly's sealed read, and the
reviewed r2 STOP record corrects them. The difference matters for the author-facing decision text:

- The assembly's sealed reader log `sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl` gained **six
  entries** for `mlab_cifar10` (campaign ledgers, plan and audit rows, waves 1–2; purpose
  `assembly traindev:`, lock row `R1-T1-LABELS-UNSEAL`), 4,267 B, mtime
  `2026-12-05 14:22:09 -0800`, sha256
  `fc9427b63e8d0b15c9a58e5929ff4bff0fef546ad1361447fe590baa6bced0c1`. In `derive()`,
  `read_node()` runs before `node_rows()`, so these authorised train/dev reads happened before the
  refusal.
- The job-code `runs/c3_t1_labels_20261128/_access_log.jsonl` is unchanged (`e963a896…`), but it is
  **not** the assembly reader log and does not by itself establish that the assembly opened the
  sealed tree.
- Accurate wording for the decision text: **"six signed train/dev reader entries were opened; no
  value was tabled, returned, printed or published; no test-stage purpose was opened."**
- The STOP, the counts (61 of 1,680 main-node proposals, ~3.6 %) and options A/B/C are correct;
  nothing about the decision or the recommendation changes.

The r2 record already carries this disclosure and was independently reviewed:
`compute-20261205-04-t1-release` @ `cd51bcb2f` **ACCEPTED WITH MINORS**, review branch
`compute-20261205-04-t1-release-review` @ `9fcafddcc5716af2fd7af9056039016c03b491fa` (review file
sha256 `477c8b1a…`). The coordinator's own review `review-20261205-04-t1-rerun-stop` should be
checked against r2 `cd51bcb2f`, not r1 `0ded70a85`.

**Next.** Author decision A/B/C as in `AUTHOR.md`; after a signed amendment, Compute reruns the
release in a new fresh attempt directory. No Compute job is running.

**Publications.** `coord/compute` @ the tip carrying this note. Publication to `main` is the
coordinator's.
