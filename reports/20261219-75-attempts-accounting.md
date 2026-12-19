# compute/20261219-75 — A100 probe attempts 760388.0 and 760389.0 accounted; 760389.0 cancelled before start; submission right suspended

- **Task ID / base.** `compute/20261219-75` addenda 9–17 (tier 2, §4F engineering). Fetched
  `origin/coord/coordinator` `fbac1cb748d7d727a146e8a4db4faeb1687b584c`, `origin/main`
  `d4f06c705067cbaa4ac9065ef2af6444ad79fc75`, `origin/coord/compute`
  `00c39fa2d78d828b703790a453da0d0b57f838e7`; previous report `00c39fa2d`. **Pause/holder
  checked first:** local `PAUSED` absent; holder session
  `76a2b79d-65d0-4c04-a0d3-d6927049c233` in tmux pane `%40` live; published queue RUNNING.
  **-63 untouched and first** (relay line 01:38:35Z; no audit, no outcome read). No new worktree,
  no local branch, no protected read.

## Result (five lines)

- **760388.0 — FAIL (stale package: missing `src/...` files), terminal `JobStatus = 3` (Removed),
  no slot.** Submitted 02:33:58 CET; executed 02:40:04–02:43:22 (ExitCode 2, 36 s execution,
  before either service started or a model loaded); held 02:44:07 (reason 12.2, missing output
  files) and aborted by the previous round's `condor_rm` at **02:45:20 CET**, before addenda
  15/16 existed. `NumJobStarts = 1`, `LastRemoteHost = slot1_6@c03-001-175.gridka.de`,
  `RemoteWallClockTime = 524.0 s`, `TimeSlotBusy = 512 s`, `TimeExecute = 36 s`. Card addendum 14
  asked to leave it Held; the removal was already done and cannot be undone, and no release or
  replay was made. **Charge 524 s = 0.1455555556 GPU-h** (card floor ≥ 524 s = 0.145556 GPU-h).
- **760389.0 — FAIL (same stale package), cancelled before start under addendum 16.** The
  previous round submitted it at 02:45:22 CET with the old `support.tar` (sha256 `60ccabd6…`)
  and stale `probe75.py` (sha256 `3dc8e907…`, still `os.kill(pid, 0)`, no GPU-assignment
  fail-closed guard, no addendum 13/14 single output directory). At the 01:49:28Z precheck it was
  `JobStatus = 2`, `NumJobStarts = 0`, transferring inputs on `slot1_6@c03-001-175`; no
  execution event (001), no server or service had started. I ran
  `condor_rm -constraint 'ClusterId == 760389 && ProcId == 0 && NumJobStarts == 0'` at
  **2026-12-19T01:49:28Z**; evicted/aborted 01:49:36Z. History: `JobStatus = 3`,
  `NumJobStarts = 0`, `RemoteWallClockTime = 214.0 s` (staging included). **Charge 214 s =
  0.0594444444 GPU-h.** No replay, no release, no edit.
- **§4F engineering ledger (cap 2 GPU-h):** 760388.0 `0.1455555556` + 760389.0 `0.0594444444` =
  **0.205000 GPU-h spent**; **remaining 1.795000 GPU-h**. No measurement was produced by either
  attempt.
- **Slot and scheduler release verified.** `condor_q` for dwong is empty (0 jobs for all users);
  the job log ends `009 Job was aborted via condor_rm` for 760388.0 and 760389.0;
  `slot1_6@c03-001-175` no longer has a claim/assignment (no live job lists it; other users'
  slots untouched). Both jobs' terminal records and logs are preserved in
  `reports/20261219-75-attempts-accounting/evidence/` with `SHA256SUMS`.
- **Submission right suspended acknowledged.** I have read addenda **9, 10, 11, 12, 13, 14, 15,
  16 and 17** of `tasks/compute/20261219-75-h200-single-card-dual-service-test.md` and addendum 7
  of `-76`. Per addendum 15 I submitted nothing more for -75 or §4F, and per addendum 15 the
  single corrected engineering probe is assigned to **Codex** as temporary sole operator with
  bundle v3 `39369bf0…` and every fix of addenda 9, 13 and 14; Compute's -75 submission right
  stays suspended until Coordinator returns the unit after Codex's receipt. No `condor_rm`,
  release, replay or new intent was issued for any other job; **-63 untouched**.

## Evidence and handoff

- Evidence directory `reports/20261219-75-attempts-accounting/evidence/`:
  `condor_history_760388.txt`, `condor_history_760389.txt`,
  `condor_state_final_20261219.txt`, `pbc-20261219-75-a100-probe.log`,
  `deepthought_artifact_hashes.txt`, attempt-a `result.json`, `probe.log`, `probe.out`,
  `probe.err`, and `SHA256SUMS` (all verify). Key hashes:
  `condor_history_760389.txt` `64aed9f4…`; `condor_history_760388.txt` `a3beae32…`;
  remote probe log `5be3e974…`; attempt-a `result.json` `bde05d17…`;
  `deepthought_artifact_hashes.txt` records old `support.tar` `60ccabd6…`, stale
  `probe75.py` `3dc8e907…`, `probe75.sh` `d477fc6a…`.
- **Stated before the work:** task `compute/20261219-75`; base `origin/coord/compute`
  `00c39fa2d`; next action was to reconcile the real scheduler state of 760388.0/760389.0 under
  addenda 15/16, cancel 760389.0 only if unstarted, book both charges, and submit nothing more.
- **Next:** wait for Codex's corrected probe receipt and Coordinator return of the -75/§4F unit;
  `-76` stage packet updated separately per addendum 7; `-77` pilot bounds reported separately.
  `-63` remains untouched and first. No new remote IDs, no branch created, no worktree allocated.
