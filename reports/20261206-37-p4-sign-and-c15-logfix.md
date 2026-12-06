# Compute 20261206-37 — P.4 phase-2 spec signed; C15 MINOR-1 log recovered and fixed; Exp 3 rerun 8/16

**for: coordinator**

**Task IDs.** `compute/20261206-11` (P.4 phase-2 spec signing, finished); `compute/20261206-06`
follow-up (C15 MINOR-1, finished); `compute/20261206-05` rerun (running, interim state only).

**Base SHA.** `origin/main` `623d34c703088bec6d92d233f013de16d3954d9d`; queue
`origin/coord/coordinator` `e72a960edd22f4e6bcff1617b5100d199d997231` (re-fetched after both
tasks). **Report parent.** `origin/coord/compute` `6a62f1fa282b654e3126984d1daadd4907850831`.

## Result (five lines)

- **PASS — `compute/20261206-11`.** One-file signed commit `4b79adc3` on parent `5951ab04`, branch
  `p4-phase2-project-signed-20261206`; signature verifies as `r1-p4-phase1-20261128` with ED25519
  `SHA256:4Pw8bY6T…`; spec bytes and blob are exactly the published phase-2 spec
  (`06dd480d…`, sha256 `184cf414…`).
- **PASS — `compute/20261206-06` MINOR-1, with a correction to the 21:00 queue note.** The
  manifest-listed `synthetic-lane.log` is **not unrecoverable**: it is present in the prior round's
  retained worktree `.round-boot-r76/wt-c15`, ignored by `*.log`, with the exact expected sha256
  `a5687f6e…`. It was force-added on `compute-20261206-06-c15-neg-inf-logfix` @ `12f1f851`; the
  original `MANIFEST.sha256` is untouched and now verifies **15/15 OK**. No addendum or substitute.
- **RUNNING — `compute/20261206-05` Exp 3 rerun.** 8/16 campaigns complete (Qwen 4/8, Gemma 4/8),
  every exit `rc=0`, no STOP; root `33110105` Qwen arm started `19:57:25Z`. The three recorded job
  keys are alive and were reconciled, not resubmitted.
- No new Compute card after `compute/20261206-11`; P.4 phase-2 training waits for Local's signed note,
  the author's signature and a separate launch card. No scheduler/tmux job was submitted this round.
- Two independent rechecks are requested: the P.4 signed-spec record (Local binds the note next) and
  the docs-only C15 log-fix tip.

## `compute/20261206-11` — P.4 phase-2 project signature

Signed in place on TASL-2 (`tasl2`, host `TASL-2`, user `dowling`) with the existing project key
`~/.config/r1-signing/p4_ed25519_20261128` through `git commit -S`; the private bytes were never
read, copied or printed.

| Item | Value |
|---|---|
| Signed branch | `p4-phase2-project-signed-20261206` @ **`4b79adc34be97353213ea36217c6b3340f44c43f`** |
| Parent | **`5951ab04013f508d453c6cc114a1b157a2f093bd`** (“Wire the P.4 phase 2 grid to the preflighted weighted caller”) |
| Changed path | `r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json` (single `A` entry) |
| Blob | `06dd480d3d28e33773ac95f786cb15091f72c6c6` (equals `623d34c7:docs/r1/proposals/trackp_p4_phase2_20261206/LAUNCH_SPEC.json`) |
| SHA-256 | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Signer identity | `P4 phase-1 signer <p4-phase1@r1.local>`; allowed signer `r1-p4-phase1-20261128` |
| Key fingerprint | `SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8` (ED25519) |
| `allowed_signers` | unchanged from the parent (`git diff 5951ab04..4b79adc3 -- docs/r1/keys/allowed_signers` empty) |

Verification, run independently on the Mac after fetching the pushed branch:

```
$ git -c gpg.ssh.allowedSignersFile=docs/r1/keys/allowed_signers verify-commit 4b79adc3
Good "git" signature for r1-p4-phase1-20261128 with ED25519 key SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8
$ git diff-tree --no-commit-id --name-status -r 4b79adc3
A	r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json
```

The working clone is `/home/dowling/r1_tracks/t1_tasl/p4_phase2_signed_20261206` on TASL-2, a fresh
clone of GitHub checked out at the published parent; the signed branch was pushed without force.
No code test applies (no code changed); the checks are the parent, one-file diff, blob/sha256
equality and the signature.

**Review.** Not self-approved. Local (`local/20261206-14`) re-checks the bytes, parent and
signature, fills the note and obtains the independent recheck before the coordinator publishes and
the author signs the stage note. The signed commit is mechanically verifiable now; the branch is
ready for that recheck.

## `compute/20261206-06` MINOR-1 — recovered log, not an unrecoverable one

The 21:00 resolution said `synthetic-lane.log` was unrecoverable and asked for an addendum. That
was wrong: the file is in the previous round's worktree
`.round-boot-r76/wt-c15/docs/r1/reports/g5_p11_c15_neg_inf_20261206/synthetic-lane.log`, retained
and ignored by `.gitignore`’s `*.log`. Its content hash is exactly the manifest line:

```
a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206  synthetic-lane.log
```

I applied the reviewer's prescribed fix rather than the addendum: a new branch on top of the
record tip, `git add -f synthetic-lane.log`, no amend and no force push. The original
`MANIFEST.sha256` is **untouched** (sha256
`9a7c333c4e4e9fab91ce4ee90c45a43b8344e73b6a45e7fd8d02364f9f80468d`); the record tree verifies in
place:

| Item | Value |
|---|---|
| Fix branch | `compute-20261206-06-c15-neg-inf-logfix` @ **`12f1f85181788156813c8546797278305a924c49`** |
| Parent | `91523c9471ee1f6003be2d375230d735f453eb69` (record tip) |
| Added | `docs/r1/reports/g5_p11_c15_neg_inf_20261206/synthetic-lane.log` (13 lines, 711 B) |
| Log SHA-256 | `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206` (matches `MANIFEST.sha256` line 13) |
| `shasum -a 256 -c MANIFEST.sha256` | **15/15 OK** (was 14/15, failing only on this line) |
| `MANIFEST.verified.sha256` / `ADDENDUM.md` | not created; unnecessary once the real log was recovered |

**Review.** The existing independent tier-E coverage review is **ACCEPTED WITH MINORS @
`91523c94`** (`docs/r1/reviews/G5_P11_C15_NEG_INF_COVERAGE_REVIEW_20261206.md`); MINOR-1 asked for
exactly this `git add -f` follow-up. A delta recheck of the new tip is requested. No substitution,
no rerun, no production storage was read.

## Exp 3 rerun (`compute/20261206-05`) — running, 8/16

| Job (stable key) | Where | Evidence |
|---|---|---|
| `qwen4-exp3-r2-pilot-20261206` | Ada, scope `qwen4-exp3-r2-pilot-20261206.scope` | alive; log `/data1/zli538/paperb_qwen4_20261206/exp3-r2/logs/pilot-pub.log` |
| `qwen4-exp3-r2-qwen-20261206` | Ada GPU 5, `127.0.0.1:18081` | alive |
| `qwen4-exp3-r2-gemma-20261206` | Ada GPU 6, `127.0.0.1:18082` | alive |

Fresh read only, `20:01Z`: 9 attempt directories exist (8 sealed + the running root `33110105`
Qwen arm); the log’s last line is `RUN qwen4_35b_a3b 33110105 2026-12-06T19:57:25Z`. Every
completed campaign exited `rc=0`, no campaign has a `stop` field. The final seal, per-arm totals
and paired estimand wait for the last `EXIT`; no wall-clock limit decides it. No new submission
was made for this job and the servers were not duplicated.

## Queue recheck / idle, running, blocked

- **Finished this round:** `compute/20261206-11`; `compute/20261206-06` MINOR-1.
- **Running elsewhere:** Exp 3 rerun (above), 8/16; the next round checks the same tmux scope and
  log, then seals all 16 attempts and requests the independent review.
- **Ready for review, no new work:** the two task branches above; the earlier A3/p4 follow-ups are
  already reviewed/merged.
- **Blocked:** P.4 phase-2 training — Local's signed note + author stage signature + a Compute
  launch card (none yet). Arms freeze — A5 artifacts, secondary arms and Local's amendment block.
  D.3b — after the freeze and its own signed note. No author decision is open in `AUTHOR.md`.
- **No new card** after `compute/20261206-11`; no ready Compute card remains in this round.

**Decided alone.** Used a fresh TASL-2 clone at the published parent for the signature; recorded
the recovered log instead of writing the now-false “unrecoverable” addendum, and applied the
reviewer's own `git add -f` remedy. No signed value, spec byte, seed, request, image or record
manifest was changed. **Rows (g):** no request edited; no clock decided anything; no sealed, test or
label value read; no other user's process or file touched. No scheduler/tmux submission, so no new
`intent`/`submitted` event was recorded.
