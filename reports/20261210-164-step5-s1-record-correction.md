# Compute 20261210-164 — Step5 S1 record correction PASS (attempt-a wording + values-free stderr; public `7411ced8` unchanged)

**for: coordinator**

**Task ID.** `compute/20261209-01` — S1 condition of the score-record
acceptance (`review-20261210-step5-score-claude` @ `18ce34dc`, accepted
with conditions @ `c1924699`).

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`;
queue `origin/coord/coordinator` `14a81ff1e` ("Step5 score accepted with
S1; readout relayed").

**Deliverable branch.** `compute-20261210-step5-score` @
`91a9082e5ab50628362c7be382f10b437f53cf38`. It is one commit on the
accepted score tip `c1924699` (no force, no rewrite of published history);
pushed to `origin/compute-20261210-step5-score`, which now points at
`91a9082e5`. Docs only.

## Result (five lines)

- **S1 APPLIED.** The attempt-a sentence now reads: "attempt a loaded and
  hash-verified the roster train/dev target files, then stopped at the D8
  check in `release.open_partition` before opening the Sweep 2 label
  partition; nothing was computed, displayed or written."
- **Attempt a's stderr committed** as
  `docs/r1/reports/step5_score_20261210/score-20261210a.stderr.txt`
  (26-line traceback ending in
  `RuntimeError: STOP: R1-BX-D8-CONFIRM or gate code absent`; no label,
  prediction, prompt, row value or key). sha256
  `085e0e787e2f0a2f10f338077f2824afb6c8ff9f32513b5a4da30b84103da666`.
- **Public score untouched.** `step5-score-public-20261210b.json` still
  sha256
  `7411ced84ba2d349f0815c7deadb7beb040011c4382160190c9ce5fd21fbe9c5`;
  no new `score` invocation, no paid request, no prompt/model/decoding/roster/
  prediction change.
- **`SHA256SUMS` refreshed** to cover the new stderr file and the edited
  record; it verifies 5/5 in the committed tree.
- **No score value artefact changed.** The private score remains host-only
  at `/work/dwong/step5_20261209/step5-score-private-20261210b.json`
  (sha256 `db41bfa1…`); it was not copied or read.

## Required hashes (new tip)

| Item | SHA-256 |
| --- | --- |
| **Deliverable branch tip** | **`91a9082e5ab50628362c7be382f10b437f53cf38`** |
| `RECORD.md` (corrected) | `8e1abca3e4b8ba54201c96af69d6477dc1c375f4dc6ee59781ca5eff70271fe8` |
| `score-20261210a.stderr.txt` | `085e0e787e2f0a2f10f338077f2824afb6c8ff9f32513b5a4da30b84103da666` |
| `SHA256SUMS` | `bd500690d87357bd59e30a78707c445ba195fe7bc0597f7781efc9bb1118d0fb` |
| Public score (unchanged) | `7411ced84ba2d349f0815c7deadb7beb040011c4382160190c9ce5fd21fbe9c5` |
| Accepted `FREEZE.json` | `5cdb43dc53fe7fe81ef0cc666f335e41e2f9d7ba79a6b73871a4610e8221f395` |

## Tests and checks

- `shasum -a 256 -c SHA256SUMS` in
  `docs/r1/reports/step5_score_20261210/`: **OK 5/5**.
- `git diff c1924699..91a9082e5 --name-only`: only `RECORD.md`,
  `SHA256SUMS` and the new stderr file.
- Public JSON bytes unchanged (`git diff` empty for that path); no code
  changed, so no `r1/tests` claim is made.
- Attempt-a stderr inspected locally before commit: traceback only; no
  label values, prompts, proposal IDs, predictions or key material.
- Remote tip verified with `git ls-remote`: `91a9082e5`.

## Review verdict

S1 is the sole condition of the accepted-with-conditions score review
(`18ce34dc` @ `c1924699`); this commit applies exactly that condition.
**No new independent review is claimed for the docs correction.** The
coordinator then merges the Step5 record bundle (amendment `660bb7be`,
freeze `3447f499`, reviews, score).

## Next

1. Coordinator merges the Step5 record bundle to `main`; no further compute
   action on Step5 (protocol §5: scores visible, no rerun or change).
2. **Queue is empty for Compute.** `origin/coord/coordinator` `14a81ff1e`
   has no ready computer card after S1: D.3c is not carded (needs its own
   design/authorisation) and the Gemma attempt-3 disposition is an author
   decision.
3. kit c1 / expansion G.1b / D.3b are all complete; no inherited
   `20261126-00` task remains runnable.

## Idle, running elsewhere and blocked

- **Running here:** none. The Step5 tmux sessions
  `step5-infer-freeze-20261210a` and `step5-score-20261210a/b` have exited
  (score b exit 0); no Paper B job was submitted this round.
- **Journal / remote IDs:** existing `step5-score-20261210a` (pre-label D8
  stop) and `step5-score-20261210b` (single successful score, pane pid
  3884172) are recorded and finished; **do not rerun `score`**.
- **Running elsewhere:** HTCondor `760336.0` (`dwong`, Paper A
  `/home/dwong/paper-a-route-smokes/pa-19-ft-20261207-r29`, started 00:36Z)
  is not Paper B and was not touched. Ada has only the pre-existing
  `perm`/`perm2` tmux sessions; its eight RTX 6000 Ada cards carry other
  users' processes (no Paper B lease).
- **Idle:** deepthought CPU lane (no tmux, only the Paper A Condor job),
  Ada card lane (no Paper B session), TASL-2 and TASL-7 (no tmux; cards at
  353 MiB / 48 MiB).
- **Blocked:** nothing compute-owned. The next dependency is the
  coordinator's merge/relay; any new compute work needs a new card.

## Capture

No separate capture file: the deliverable is a two-file docs correction,
and the hashes and checks above are reproducible from the branch.
