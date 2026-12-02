# Independent re-check — Paper C E2 a03 same-host preflight (`compute/20261202-08`, attempt 2)

Reviewer identity: `a03-rechecker`, a fresh independent reviewer. I did **not** write the record, the
preflight, its captures, scripts or code under review. I worked read-only against the record; the only
file I created is this review. I did not modify the record or the repository, did not commit, rebase,
push or switch branches, and did not modify anything on `deepthought2`.

- **Reviewed tip:** `7598d8b5ecd65978fcac8d10e79f6261836fffa0` (`compute/20261202-08: E2 a03
  same-host preflight PASS (attempt 2; review F1-F6 addressed)`), branch
  `compute-20261202-08-e2-a03-samehost-preflight`.
- **Worktree:** `.worktrees/a03-preflight-review`, branch
  `compute-20261202-08-e2-a03-samehost-preflight-review-r2` at `45025d7d3` = deliverable tip
  `7598d8b5e` + the original NOT ACCEPTED review. `git diff 7598d8b5e HEAD` is exactly that one review
  file; every record file is byte-identical to the reviewed tip.
- **Task card:** `origin/coord/coordinator:tasks/compute/20261202-08-e2-a03-samehost-preflight.md`.
- **Signed PLAN row:** `R1-PAPERC-E2-A03-DEEPTHOUGHT2` in `origin/main:docs/r1/PLAN.md` §10
  (line 1851).
- **Base:** `origin/main` @ `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646`;
  `git merge-base origin/main 7598d8b5e` = `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646`.
- **Remote checks:** `deepthought2`, user `dwong`, `BatchMode=yes`, 2026-12-02T21:26:51Z–21:28:47Z UTC.
  No remote file was written; the lease probe was the same `flock -n` presence probe the reviewed
  watcher uses.

## Verdict

**NOT ACCEPTED.** The attempt-2 inference and watcher evidence is substantially stronger than
attempt 1: the clean manifests verify (F1), the completion is genuinely from the admitted server after
admission (F2), the revocation is machine-timed (F5), and the request settings/load are captured (F6).
But a **new MAJOR factual defect** remains in the resource placement: the record says no empty L40S
existed and that card 1 was chosen for its "larger free-memory margin", while its own captures show
the other L40S (card 0, `GPU-201a1f72-…`) completely idle at 0 MiB at preconditions, at `ready`, and at
stop. An empty L40S was available and was not taken, and the record's stated basis for sharing card 1 is
false (see R1). The a03 note's "exclusively leased" condition therefore cannot be decided from a record
that misstates whether an empty card existed. The 21,560 MiB figure itself is captured, but the
supporting card-total figure is wrong (R2), and `RESULT.json.gpu.card_used_mib` is `0` against a
34,410 MiB capture (R3).

## Commands run and results

All local commands were run in the reviewed checkout; all remote commands were read-only over
`ssh -o BatchMode=yes -o ConnectTimeout=15 deepthought2`.

### F1 — manifests and committed set

```bash
cd docs/r1/reports/e2_a03_samehost_preflight_20261202/captures && sha256sum -c SHA256SUMS
# 17/17 OK, exit 0
cd docs/r1/reports/e2_a03_samehost_preflight_20261202/attempt-2 && sha256sum -c SHA256SUMS
# 22/22 OK, exit 0
```

- `captures/SHA256SUMS`: 17 entries, 17 present; `CAPTURE_MANIFEST_NOTE.md` and `SHA256SUMS` are the
  only unlisted files. The manifest file hash is unchanged from the attempt-1 tip: `825e95c6…`.
- `attempt-2/SHA256SUMS`: 22 entries, 22 present; only `SHA256SUMS` itself is unlisted. The directory
  has 23 files. `attempt-2/RESULT.json.captures` has 21 entries. Python set comparison: the 21 captured
  keys equal the manifest minus `SHA256SUMS` and `RESULT.json`, with zero hash mismatches.
- Both attempt-1 logs are now tracked (`git ls-files` shows `captures/gguf.log` and
  `captures/server.log`) and their bytes match the original attempt-1 manifest entries:
  `gguf.log` `98154504fd8a46352ebd7cee2ac128220719fbff67f2f7aa37f1fbbc1f6383e2`,
  `server.log` `3659fe5b835762b97c3bd6b8b73ab5099d96b51d5dc614565a499d0bab9b8f6f`.
  In the attempt-1 tree, `git diff --stat 912f24c02 7598d8b5e` shows only `RECORD.md` modified and
  those two logs plus `CAPTURE_MANIFEST_NOTE.md` added; the rest of that diff is the new `attempt-2/`
  tree. `captures/SHA256SUMS` and `captures/preflight_result.json` are byte-unchanged. The committed
  `captures/server.log` contains the attempt-1 two-server sequence (`SERVER_START` at 20:39:45Z and
  20:42:19Z); `captures/gguf.log` is the GGUF download log.
- `captures/preflight_result.json` still has its original 9-entry `captures` map; all 9 entries are now
  present and hash-ok, so there are **no stale absent-file entries**. The note (R4) describes this as
  non-authoritative, which is correct.

### F2 — admitted-server completion

| Check | Evidence | Result |
|---|---|---|
| Same admitted pid/start ticks | `admission_ready.json`, `admission_revoked.json`, `receipts/identity.json`: `server_pid: 2711145`, `server_process_started: 537556307` | match in all three |
| Final argv includes `--alias` | `captures/server_ps.txt`; `procs_at_ready.txt` | `--alias gemma4_31b` present |
| Reply model identity | `captures/models.json` id/alias `gemma4_31b`; `model_reply.json` `"model":"gemma4_31b"` | match |
| Request after admission | `admission_ready.json` `checked_monotonic_ns` `5375568213874792` at `21:08:39Z`; `reply_meta.txt` request `5375569717330610` at `21:08:41.374136305Z` | request 1.503 s after the ready receipt |
| Request/reply UTC and monotonic | request UTC `21:08:41.374136305Z`, response UTC `21:08:41.763833424Z`; monotonic delta `393272408 ns` = 0.393 s | consistent (UTC delta 0.3897 s; the two extra clock reads account for 3.6 ms) |
| Response content | `model_reply.json`: HTTP 200, `content "OK"`, `finish_reason "stop"`, `cache_n 0`, `prompt_n 21`, `predicted_n 2`, no `reasoning_content`; `created 1796245721` = `2026-12-02T21:08:41Z` | matches |
| Server log served it | `attempt-2/logs/server.log` is one server session (one `listening`, one task 0) with `prompt eval 246.65 ms / 21 tokens` and `eval 95.75 ms / 2 tokens`, exactly the reply's `prompt_ms 246.653`, `predicted_ms 95.755`, `prompt_n 21`, `predicted_n 2` | matches |

The server-log/pid chain is: `run_preflight4.sh:51-55` starts the final-argv server inside the
subshell and redirects its stdout/stderr to `logs/server.log`; `:57` records `SERVER_PID=2711145`;
`:65` `ps` shows pid `2711145` with the final argv; the watcher's ready receipt binds the same pid and
start ticks; the log has only that one server session and its only task is the cited completion. The
log has no absolute timestamp or printed pid, so the binding rests on that single-session chain plus
the exact timing match, not on a timestamp in the log itself.

### F3 — "exclusively leased" wording and the a03-note condition

`RECORD.md:51-63` states both senses (exclusive flock lease vs physically shared card) and the a03-note
condition: if the note reads "exclusively leased" as a physically empty card, the binding must be
repeated when an L40S is empty. That is the required qualification and it is present. But the record's
factual premise for sharing is false: `attempt-2/RESULT.json:72` says
`"R1-CARD-SHARE: no empty L40S; our footprint fits beside the foreign process"`, and `RECORD.md:180-181`
says card 1 was "the L40S with the larger free-memory margin". The captures show card 0 idle at 0 MiB
and card 1 at 34,410 MiB; card 0 had the larger free margin and was empty. See **R1**.

### F4 — 21,560 MiB and the card arithmetic

- `attempt-2/captures/gpu_apps_at_ready.txt:2`: `2711145, GPU-6db8ffb7-…, 21560 MiB` — the figure has a
  capture and the pid is the admitted server.
- `attempt-2/captures/gpu_at_ready.txt`: card 1 `34410 MiB` of `46068 MiB`; foreign `12,836 MiB`.
- `34,410 − 12,836 = 21,574 MiB`, against the app line's 21,560 MiB (14 MiB snapshot difference). The
  record's `34,418` is not in the attempt-2 capture: it is the attempt-1 `captures/env_capture.txt:28`
  value. `34,418 − 12,836 = 21,582`. See **R2**.
- `attempt-2/RESULT.json:59` `"card_used_mib": 0` is not the card-1 used memory; see **R3**.

### F5 — machine-measured revocation

`attempt-2/receipts/revocation_timing.json`:

- injection `2026-12-02T21:08:43.805285338Z`, monotonic `5375572153606592`;
- receipt checked `2026-12-02T21:08:49Z`, monotonic `5375577589198714`;
- observed `2026-12-02T21:08:49.366412229Z`, monotonic `5375577711970600`;
- `elapsed_ns 5558364008`, `elapsed_s 5.558364008`.

Arithmetic: `5375577711970600 − 5375572153606592 = 5,558,364,008 ns`; the receipt's own
`checked_monotonic_ns` is `5,435,592,122 ns` (5.436 s) after injection, so 5.558 s is the driver's
**observation of the published receipt**, 0.12 s after the receipt was written. `RECORD.md:120-121`
correctly calls it "observed elapsed"; the Result's shorthand "revoked … 5.558 s after" is the same
observation interval. F5 is closed as required.

### F6 — request settings and load

- `attempt-2/captures/request.json`: `model gemma4_31b`, `seed 10901000`, `max_tokens 16`,
  `temperature 0.2`, `cache_prompt false`, synthetic 21-token prompt.
- `attempt-2/captures/reply_meta.txt`: HTTP 200 and request/response UTC.
- `attempt-2/captures/load_at_ready.txt`: `22:08:40 … load average: 20.26, 21.81, 23.99`;
  `RESULT.json.cpu.load_1m_at_ready 20.26`; `RECORD.md:48` cites it.
- The stale attempt-1 `load_1m_at_start 50.65` remains only in the preserved attempt-1
  `captures/preflight_result.json` (`cpu.load_1m_at_start`). The record explicitly reconciles it at
  `RECORD.md:36` ("not used"); the attempt-1 file is preserved and non-authoritative. No attempt-2
  figure uses 50.65.

## F1–F6 closure table

| Finding | Status | Basis |
|---|---|---|
| **F1** — absent logs / unreproducible manifest | **CLOSED** | Both manifests verify 17/17 and 22/22 on a clean checkout; every entry present; `RESULT.json.captures` = manifest minus `SHA256SUMS`/`RESULT.json`, 21/21 with exact hashes; both attempt-1 logs tracked and byte-identical to the original manifest. Command-form/wording minors remain (R4, R5). |
| **F2** — reply from pre-`--alias` server | **CLOSED** | Completion is after `ready`, from pid `2711145`/start ticks `537556307`, on the `--alias gemma4_31b` server; response model `gemma4_31b`; request/reply UTC and monotonic consistent; the single `server.log` session records the exact task and timings. |
| **F3** — unqualified "exclusively leased" | **CLOSED AS WORDING; NEW MAJOR FACTUAL DEFECT (R1)** | §3 states the two senses and the a03-note condition, but the record falsely says no empty L40S existed: card 0 was at 0 MiB throughout. `RESULT.json:72`, `RECORD.md:180-181`. |
| **F4** — 21,560 MiB uncaptured | **PARTIAL — 21,560 CAPTURED, CARD TOTAL WRONG (R2, R3)** | `gpu_apps_at_ready.txt:2` has 21,560 MiB; `gpu_at_ready.txt:2` has 34,410, not the record's 34,418; `RESULT.json:59` has `card_used_mib 0`. |
| **F5** — "within about 5 s" not measured | **CLOSED** | `receipts/revocation_timing.json` has injection UTC/monotonic, receipt checked time, observed time, and `elapsed_s 5.558364008`; record states 5.558 s (observation of the receipt; receipt itself 5.436 s after injection). |
| **F6** — request settings / 50.65 load | **CLOSED** | `request.json` carries all five request fields; `load_at_ready.txt` and `RESULT.json.cpu` carry 20.26; the attempt-1 50.65 is explicitly reconciled and not used. |

## New findings

### R1 (MAJOR) — the record says no empty L40S existed, but card 0 was empty and unused

**Files/lines:**
`attempt-2/RESULT.json:72` (`"sharing_basis": "R1-CARD-SHARE: no empty L40S; our footprint fits beside
the foreign process"`), `RECORD.md:180-181` ("took card 1 again (the L40S with the larger free-memory
margin), sharing it with the foreign process under R1-CARD-SHARE"), and the Result's "The card was
**not empty** … under R1-CARD-SHARE" at `RECORD.md:17-18`.

**Evidence:** `attempt-2/captures/gpu_at_ready.txt:1-2` reads:

```text
0, GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa, 0 MiB, 46068 MiB
1, GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279, 34410 MiB, 46068 MiB
```

`attempt-2/logs/preflight4.log:4-5` reads the same at 21:08:34Z preconditions ("0 … 0 MiB", "1 …
12845 MiB"), and `:22-23` the same at `ready`; `attempt-2/captures/gpu_apps_before.txt` and
`gpu_apps_at_ready.txt` list no card-0 compute app; `attempt-2/captures/stop_capture.txt:10-11` again
has card 0 at 0 MiB. Card 0's free memory was 46,068 MiB; card 1's was 33,223 MiB at preconditions
(46,068 − 12,845). So card 0 was empty, available, and had the larger free margin. R1-CARD-SHARE (1)
(`origin/main:docs/r1/PLAN.md:1630`) says: "The compute agent takes an empty card when one exists and
shares when none does; it never touches another user's process." The record chose shared card 1 and
claims card 1 had the larger margin; both statements are contradicted by the record's own capture.
This is not the F3 wording issue: the wording is qualified, but the **factual basis** for sharing is
false, and the record's own §3 says "the binding must be repeated when an L40S is empty" — an L40S was
empty.

**Minimal required fix (one of):**

1. Repeat the preflight on the empty card 0 (`GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`) with the same
   model/settings/watcher, replace or add the attempt evidence, and cite the new captures; then the
   "physically empty" reading is satisfied outright; or
2. If card 0 was genuinely unavailable to us (for example, another agent's lease or a Paper B
   reservation), record the concrete evidence of that unavailability (lease holder/ps) and correct
   `RESULT.json:72` and `RECORD.md:180-181` to state the actual reason; "no empty L40S" and "larger
   free-memory margin" must be withdrawn. The a03 note must then decide whether the shared card is
   acceptable.

As submitted, the record's PASS is on a shared card under a false "no empty card" premise, and it does
not establish that sharing was necessary.

### R2 (MINOR) — the cited card total is 34,418 MiB, but the attempt-2 capture is 34,410 MiB

**Files/lines:** `RECORD.md:34` ("the card total is 34,418 MiB used of 46,068 … (`captures/gpu_at_ready.txt`)")
and `RECORD.md:45` ("card total used 34,418 MiB of 46,068 (`captures/gpu_at_ready.txt`)").

**Evidence:** `attempt-2/captures/gpu_at_ready.txt:2` is `34410 MiB`; `attempt-2/logs/preflight4.log:23`
is `34410`. `34,418` is the attempt-1 `captures/env_capture.txt:28` value, so the record mixes attempts.
The arithmetic is `34,410 − 12,836 = 21,574`, not 21,560 (a 14 MiB snapshot difference between the
per-process app line and the card total); `34,418 − 12,836 = 21,582`. The record does not state the
subtraction, but it attributes 34,418 to the wrong capture.

**Minimal fix:** use `34,410` in `RECORD.md:34,45` and state that the 21,560 MiB app line and the
34,410/12,836 card figures are separate snapshots (14 MiB difference); or, if 34,418 is intended, cite
the attempt-1 `captures/env_capture.txt` explicitly and do not attribute it to attempt 2.

### R3 (MINOR) — `RESULT.json.gpu.card_used_mib` is 0, contradicting the 34,410 MiB capture

**File/line:** `attempt-2/RESULT.json:59` (`"card_used_mib": 0`), under `gpu.index: 1` with
`memory_total_mib: 46068`.

**Evidence:** `attempt-2/captures/gpu_at_ready.txt:2` is `34410 MiB` for card 1; `gpu_at_ready.txt:1`
is `0 MiB` for card 0. The field appears to have taken card 0's value while the object is card 1.

**Minimal fix:** set `card_used_mib` to `34410` (or rename the field to make it explicit that it is
card 0's reading, if that was intended).

### R4 (MINOR) — `CAPTURE_MANIFEST_NOTE.md` overstates what `RESULT.json.captures` contains

**File/lines:** `captures/CAPTURE_MANIFEST_NOTE.md:11-12`: "every file in `attempt-2/` is in the manifest
and in `RESULT.json.captures`, and the manifest excludes only itself."

**Evidence:** `attempt-2/` has 23 files; `attempt-2/SHA256SUMS` has 22 entries (it excludes itself but
includes `RESULT.json`); `RESULT.json.captures` has 21 entries (it excludes both `RESULT.json` — it
cannot hash itself — and `SHA256SUMS`). So not every file is in the manifest (`SHA256SUMS` is not), and
not every file is in `RESULT.json.captures` (`RESULT.json` and `SHA256SUMS` are not). The record's
§1/§8 wording is correct; only this note is wrong.

**Minimal fix:** state that `SHA256SUMS` lists every file except itself (22 entries, including
`RESULT.json`) and `RESULT.json.captures` lists every evidence file except `RESULT.json` and
`SHA256SUMS` (21 entries).

### R5 (MINOR) — the F1 verification command as written fails from the record directory

**File/line:** `RECORD.md:31`: "`sha256sum -c captures/SHA256SUMS` is 17/17 OK."

**Evidence:** from `docs/r1/reports/e2_a03_samehost_preflight_20261202`, the command prints
`sha256sum: ./admission_ready.json: No such file or directory` and exits 1, because the manifest
entries are `./…` relative to the current working directory, not to the manifest's directory. The
working command is `(cd captures && sha256sum -c SHA256SUMS)`. `RECORD.md:188-190` gives the correct
form for attempt 2 (`cd attempt-2; sha256sum -c SHA256SUMS`); attempt 1's §1 form should be corrected.

**Minimal fix:** write `(cd captures && sha256sum -c SHA256SUMS)` in `RECORD.md:31` (and the analogous
attempt-2 form if desired).

### R6 (MINOR) — the watcher's 0-62 affinity is cited to evidence that does not contain it

**File/line:** `RECORD.md:47`: "`0-62` (63 CPUs) for the server and the watcher
(`captures/server_affinity.txt`, receipt)."

**Evidence:** `captures/server_affinity.txt` has only `pid 2711145's current affinity list: 0-62`;
`admission_ready.json` has no affinity field. The watcher's affinity is in
`attempt-2/logs/preflight4.log:19` (`pid 2711371's current affinity list: 0-62`) and `:25` (the watcher
command). The claim is true, but the citation is incomplete.

**Minimal fix:** cite `attempt-2/logs/preflight4.log:19` (or add a watcher-affinity capture); no change
to the claim.

## Exact recomputed hashes

All local hashes are over the committed bytes at `7598d8b5e`; all remote hashes were read at
2026-12-02T21:26:51Z–21:28:47Z UTC. `shasum -a 256` and `sha256sum` agree.

| Object | sha256 |
|---|---|
| `captures/SHA256SUMS` (attempt-1 manifest, byte-unchanged from `912f24c02`) | `825e95c64bad8954a331fe63808b93b5ef8f4e122fd7782973899bf086168c57` |
| `attempt-2/SHA256SUMS` | `f5c347838ad372160fbbdad8de402bef7c4f8e4aed349f008ab744070470175e` |
| `attempt-2/RESULT.json` | `741641fcb5bc3ce9da25d11990df9c30a6e56674a71616ba26de7ec97a482f90` |
| `attempt-2/captures/model_reply.json` | `82d5c9f123379b094a1ce55e30b7b46cdffb608ce246d2faee8540b7c720a440` |
| `attempt-2/captures/request.json` | `a47ea8921768ecbeb52b1a74a6d62e504eb5afc0234169ec5d65982087ce7609` |
| `attempt-2/captures/admission_ready.json` | `a60e843c2449e5f73a3f225087c39e59c5c47e180ca91ddf3e11b5ff2e03656f` |
| `attempt-2/captures/admission_revoked.json` | `7c61db96a72a4e3c4e47838b2cf56e04d63e6501565b9e7872e838fa84c0d0df` |
| `attempt-2/captures/reply_meta.txt` | `a34eb249accb989a8cc8487b19164fb6a5f7b5f01c9fd84afdb1947001d319a4` |
| `attempt-2/captures/gpu_apps_at_ready.txt` | `5061b5a795a9968089026167eaa44d3890e87f8846567c6b5075c12f02268098` |
| `attempt-2/captures/gpu_at_ready.txt` | `799f9f28375cfe66b6a7337d5eb0f6b91dd4a11a131ad67aeb0169e742e9380e` |
| `attempt-2/captures/load_at_ready.txt` | `486541dbca61c65ec6b785d1872537cc783e4316d6d87a22ce7367669953033e` |
| `attempt-2/captures/stop_capture.txt` | `b7e70c21e14c78d55aa25ec6ae6d037ff00f978761eab9b833c1ff9c2e3f3152` |
| `attempt-2/logs/server.log` | `0b4630128be1e55d830a15a507f492a9e5da773284d280a050450b4094015e79` |
| `attempt-2/logs/preflight4.log` | `5eefcf4e976bf67c82ba1e589b5cc7922d26396996bd0bccb6e9136f1c2b38b4` |
| `attempt-2/logs/watcher.log` (empty) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `attempt-2/receipts/identity.json` | `bb69729db4bd6b94562f0f2fe04e89bc1304e7a935c34eb33ae731bcd66d7338` |
| `attempt-2/receipts/revocation_timing.json` | `22934233d4112f76e17b6f0ad140666564a33d1d39d839f7ff85ed93c788807b` |
| `attempt-2/run_preflight4.sh` | `dc221bdbb777e4ab5d2ac436f89ef8d8903d0401354417651ab3e41c3f5541a1` |
| `captures/gguf.log` (attempt 1) | `98154504fd8a46352ebd7cee2ac128220719fbff67f2f7aa37f1fbbc1f6383e2` |
| `captures/server.log` (attempt 1) | `3659fe5b835762b97c3bd6b8b73ab5099d96b51d5dc614565a499d0bab9b8f6f` |

Remote values:

| Object | Recomputed value |
|---|---|
| GGUF `…/models/google_gemma-4-31B-it-Q4_K_M.gguf` | size `19,598,489,952`; sha256 `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| server `…/opt/llama.cpp/build/bin/llama-server` | size `17,864`; sha256 `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`; `0.7.0-dev (build 11669, commit 620d2225c)`, GNU 11.4.0 |
| `…/receipts/libs_manifest.txt` | `88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4`, 23 lines |
| `…/receipts/libs_paths.txt` | `bdbb80d8af738fd6dae1888e0f766c56bbe5c69182cce3cfc12e200814a0732c` |
| `…/receipts/libs_sha256.txt` | `d3e641f7da821a667d10faa1a46a7ef7ca4ef837e48f9a59696cec68c4a2a75f` |
| remote `preflight4/` files | all 15 captures, `logs/preflight4.log`, `logs/server.log`, `logs/watcher.log`, `receipts/identity.json`, `receipts/revocation_timing.json`, `run_preflight4.sh` hash exactly to the committed attempt-2 files; remote `receipts/admission.json` = committed `admission_revoked.json` (`7c61db96…`) |

## Base, code and diff

- `git merge-base origin/main 7598d8b5e` = `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646`; `origin/main` is
  also `3db387b78…`.
- `git diff --name-status origin/main 7598d8b5e` lists 43 added files, all under
  `docs/r1/reports/e2_a03_samehost_preflight_20261202/`; no code, test, spec or PLAN change. The diff is
  record-only.
- Code hashes at both `origin/main` and `7598d8b5e`:
  `paperC/src/paperc/e2_route.py` `b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d`;
  `paperC/scripts/e2_route_watch.py` `3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57`.
  Remote `/ceph/dwong/paperc_a03_20261202/paper/paperC/{src/paperc/e2_route.py,scripts/e2_route_watch.py}`
  match and remote `git rev-parse HEAD` is `3db387b78…`.
- `git diff 7598d8b5e HEAD` is only
  `docs/r1/reviews/REVIEW_COMPUTE_20261202_08_E2_A03_PREFLIGHT.md` (the original review).

## Read-only remote verification

`ssh -o BatchMode=yes -o ConnectTimeout=15 deepthought2` (host `deepthought2`, user `dwong`):

- **Processes:** `pgrep -x llama-server` → `NO_LLAMA_SERVER`; a `ps`/`awk` scan excluding the SSH shell
  → `NO_WATCHER` (no `python3 … e2_route_watch.py`), `NO_PREFLIGHT_SHELL` (no `bash … preflight4`). The
  only tmux sessions are the unrelated old `jepa_a10_guard_d2`, `mem_sample_G1_jobA`, `mem_sample_G1_jobB`;
  no preflight tmux session. The earlier `pgrep -af`/`ps -eo args` self-matched the review command
  itself; the exact-name scans above avoid that.
- **Port 18095:** `ss -ltn | grep -w 18095` → `PORT_18095_CLOSED`.
- **Lease:** `flock -n /ceph/dwong/paperc_a03_20261202/r1_locks/gpu1.lock -c 'echo LEASE_FREE'` →
  `LEASE_FREE`.
- **GPU now:** card 0 `GPU-201a1f72-…` 0 MiB / 46,068; card 1 `GPU-6db8ffb7-…` 12,845 MiB / 46,068;
  compute apps: pid `847292`, 12,836 MiB on card 1 only. This matches the record's clean-stop state.
- **Host:** 128 logical CPUs, 1,006 GiB RAM, driver 570.211.01 (record §2 values confirmed).
- **GGUF/server/libraries:** values in the hash table above; all match the record.
- **a03 pilot root/attempt/roster:** `/ceph/dwong/paperc_digits_e2/` contains only
  `20261201T1430Z-a01`, `20261201T1430Z-a02` and a 0-byte `roster.lock`; no a03 directory. The
  `/ceph/dwong/paperc_a03_20261202/` tree contains only the preflight staging
  (`preflight2`, `preflight3`, `preflight4`, `models`, `opt`, `paper`, `r1_locks`, `receipts`, logs,
  scripts); no `attempts`, `runs`, `out`, `scratch`, `sealed` or a03 pilot roster. The only a03-named
  directory under `/ceph/dwong` is the preflight root itself.
- No audit/evaluation value or pilot label was read. No remote file was modified.

## What the record does not establish

- It does **not** establish an a03 launch authorization, a pilot root, a manager call, a CPU execution,
  a charge or a roster claim. I confirmed no such record exists remotely; the record is a synthetic
  preflight only.
- It does **not** establish a physically empty L40S, and it misstates the reason: card 0 was empty and
  unused (**R1**). The a03 note's "exclusively leased" decision is still open; the record's conditional
  repeat is already satisfiable on card 0.
- It does **not** establish the full 60-root resource window, a second watcher cycle, or a sustained
  load/affinity window "while both components run"; the load is one 20.26 sample at `ready`, and the
  watcher affinity is only in the run log (`preflight4.log:19`), not a dedicated capture (R6).
- It does **not** independently establish that G.5 ran on TASL-2; I can confirm only that no Paper B
  process was on deepthought2 at the check time and that the ready receipt's `paper_b_clear` is true.
- It does **not** directly capture `HELD` for the attempt-2 lease; the record's "held by the server
  process for its lifetime" is inferred from the launch script's `flock` in the server subshell and from
  the watcher's successful `lease_held` attestation that precedes `ready`; `stop_capture.txt` shows only
  `FREE` after. The claim is consistent with the code path but not a direct `HELD` capture.
- The attempt-2 and attempt-3 engineering-retry narratives in `RECORD.md:20-23` are not committed as
  evidence; only remote `preflight2/` and `preflight3/` trees exist. This does not affect the attempt-4
  result.
- The record's "Ada a02 library manifest `d3f0232b…` does not apply here" is a negative claim I did not
  independently verify against the Ada host; the deepthought2 23-file `88cf04cd…` manifest is verified.

## Final verdict

The attempt-2 technical evidence closes F1, F2, F5 and F6, and the F3 wording/a03-note condition is
present. But the record's resource-placement basis is factually wrong: card 0 was an empty L40S at 0 MiB
throughout, while the record says "no empty L40S" and that card 1 had the "larger free-memory margin"
(R1). Under R1-CARD-SHARE (1) an empty card should have been taken, and the record's own §3 says the
binding must be repeated when an L40S is empty. The 34,418/34,410 and `card_used_mib: 0` errors (R2, R3)
and the minor documentation/citation issues (R4, R5, R6) are correctable. As submitted, the record's
PASS rests on a false statement about the available card and does not establish that sharing was
necessary.

FINAL VERDICT: NOT ACCEPTED
