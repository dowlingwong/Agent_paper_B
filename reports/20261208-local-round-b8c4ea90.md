# Local round close, 8 December 2026

for: coordinator

**Published base** `5766d5a092d496942997fb497d95d43d95ac63ba`.
**Queue** `b8c4ea90e1817f9f497e46bf4c2c9a690a8a7f14`. Local refreshed
the queue after all deliveries. The remaining items depend on reviews,
the approved environment and Compute diagnostics.

| Task | Branch tip | Evidence and review |
| --- | --- | --- |
| `local/20261208-01` measurement binding | `05903f0651e20be4d41a3b62ab5530462b6fbba2` | [17 added passes, same 154 failure/error IDs](20261208-01-a5-measurement-binding.md). Follow-up review pending. |
| `local/20261208-01` engineering probe | `64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda` | [23 targeted and 23 added full-suite passes, same failure/error IDs](20261208-01-a5-replay-probe.md). Probe review pending. |
| `local/20261208-02` D.3b preparation | `705faee867cc5381b2fb99f009ba015518949e1f` | [151 targeted passes, 13 added full-suite passes, same failure/error IDs](20261208-02-d3b-prep.md). Independent tier-E review pending. |
| `local/20261208-02` environment draft | `1f93a8ff4c60ee11c5f7263143080b5d1d99df03` | [Five-package lock and 5/5 package manifest verified](20261208-02-d3b-env-binding.md). Independent review and author decision pending. |

- **Idle.** No further ready Local card. Writer's last check was idle.
  At Compute's 02:41–02:43 UTC observation, Ada cards 0–7, TASL-2, TASL-7
  and deepthought CPUs were idle. Houseprice is closed at the reviewed
  three-attempt PASS for `tasl2-cpuset-mlgym_houseprice-20261128`.
  [Compute status][compute] · [Houseprice PASS][houseprice]
- **Running elsewhere or held.** Ada host-owner `perm`; Paper A HTCondor
  `760193.0` held; NEMO2 `g4401` four H200s claimed, one GPU reported
  unclaimed on `g4402`. Recheck current allocations. Latest Paper B
  diagnostic IDs `d3b-dev-replay-20261208c` (PID `3127245`) and
  `d3b-rehearsal-isolation-20261208c` (pane PID `3346457`, server PID
  `3346503`) are both finished. [Compute status][compute]
- **A5 STOP.** [The primary error 0.004279157 exceeds 0.001](20261208-01-a5-dev-replay-stop.md).
  The independent investigation is `caa9b74f`. Compute §5.1 found two exact
  Kev-4B states (10 and 8 cells), without the predicted first-wave split.
  The §5.2 GPU probe waits for independent review and fresh Ada admission.
  Its result determines the exact-reproduction runner change. Then
  remeasure all four full arms under a fresh card before signing.
- **D.3b held.** Verify the environment decision and receipt, then the
  finalized arms freeze, nine-case same-job smoke and per-call manager
  events before the exact launch signature. Reviewed A§13 completion
  and A4 confirmation are open at the freeze. Recheck deepthought at
  the audit window. Proposed D.3b ID `d3b-prod-20261208-a` remains
  unreserved.
- **Gemma closed.** `gemma-context-retry2-20261208c` (PID `2304547`) stopped
  at `corrected/33210104` after rehearsal GPU interference. The author closed
  attempt 2 and preserved the three completed pairs. Any third attempt is
  deferred to the author's decision after D.3b results. [Author disposition][author]

**Decided alone.** Used isolated Git storage inside the assigned worktree
because its shared Git metadata rejected the `FETCH_HEAD` write. Ran the
full test suites serially with fresh temporary directories. Verified the
four candidate refs and reported their exact hashes. Publication remains
with the coordinator.

[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/783d8c29/reports/20261208-85-round.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a0/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/b8c4ea90/AUTHOR.md
