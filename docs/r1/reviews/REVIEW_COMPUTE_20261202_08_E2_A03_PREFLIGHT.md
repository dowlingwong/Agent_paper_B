# Independent review — Paper C E2 a03 same-host preflight (`compute/20261202-08`)

Reviewer identity: a fresh independent reviewer (`a03-reviewer`) who did **not** write the record under
review, the preflight, its captures, its scripts, or the code. I reviewed the record branch read-only and
did not modify it; I did not commit, rebase, push, or switch branches. Worktree:
`.worktrees/a03-preflight-review`, branch `compute-20261202-08-e2-a03-samehost-preflight-review`, tip
`912f24c02102af943d0a389220cd97e1e85fe293` (same tree as the record branch under review).

- **Record branch under review:** `compute-20261202-08-e2-a03-samehost-preflight` @
  `912f24c02102af943d0a389220cd97e1e85fe293`
  (`compute/20261202-08: E2 a03 same-host preflight PASS on deepthought2 L40S`).
- **Record:** `docs/r1/reports/e2_a03_samehost_preflight_20261202/` — `RECORD.md` plus
  `captures/` with 15 substantive files and `captures/SHA256SUMS` (16 files in `captures/`).
- **Task card:** `origin/coord/coordinator:tasks/compute/20261202-08-e2-a03-samehost-preflight.md`.
- **Signed PLAN row:** `R1-PAPERC-E2-A03-DEEPTHOUGHT2` in `origin/main:docs/r1/PLAN.md` §10
  (line 1851).
- **Published main:** `origin/main` @ `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646`;
  `git merge-base origin/main HEAD` is that same commit, and `git diff --stat origin/main HEAD` is
  record-only (17 files). The reviewed code at that commit hashes as the record claims (below).
- **Read-only remote checks:** `deepthought2`, 2026-12-02T20:58:43Z–21:01:43Z UTC; the GGUF
  sha256 was read 20:58:53Z–20:59:04Z UTC.

## Verdict

**NOT ACCEPTED.**

The substantive preflight checks are supported: the GGUF size and digest, the server binary digest and
version, the 23-file library manifest, the lease/port/process clean stop, the watcher `ready` →
`revoked` receipts with `revocation_kind: resource`, the 63-CPU affinity and load, and the absence of
an a03 attempt/out/roster/manager/CPU-execution record. The problems are in the **record and its
evidence bundle**, not in the inference run:

- **F1 (MAJOR):** `captures/SHA256SUMS` lists two files that are not in the committed tree, so
  `sha256sum -c` fails. `preflight_result.json` repeats the error and omits other committed evidence.
  The record's statement that `SHA256SUMS` is "the list" is false as committed. The two files do exist
  on deepthought2 with exactly the listed hashes, so this is a packaging defect, not a fabricated hash.
- **F2 (MAJOR):** the model reply in §3 was served by an earlier server instance that did **not** have
  `--alias gemma4_31b`; the admitted server (pid `2686088`) never served a completion in the preserved
  evidence. The record presents the reply under the admitted server's argv without disclosing the
  restart. The reply is otherwise real and from the same binary/model/settings.

Both are fixable without re-running the inference (F1 by adding the logs or amending the manifest; F2
by disclosing the restart or re-taking the reply on the admitted server). The preflight itself is not
shown to have failed. F3–F6 are record-accuracy minors.

## Findings

### F1 (MAJOR) — the evidence manifest references two absent files and is not reproducible

`captures/SHA256SUMS` has **17 entries**: 15 are present and every one recomputes exactly; **two are
absent**:

```text
98154504fd8a46352ebd7cee2ac128220719fbff67f2f7aa37f1fbbc1f6383e2  ./gguf.log
3659fe5b835762b97c3bd6b8b73ab5099d96b51d5dc614565a499d0bab9b8f6f  ./server.log
```

`cd .../captures && sha256sum -c SHA256SUMS` prints `No such file or directory` for both and exits
**1**. `captures/SHA256SUMS` itself is present and unlisted (normal self-exclusion), so the count is
15 listed-and-present + 2 listed-and-absent = 17. The commit contains 15 substantive capture files +
`SHA256SUMS`, not the 17 files the manifest asserts.

The same gap is in `captures/preflight_result.json` `"captures"`: it has **9 entries**, includes
`"gguf.log": "98154504…"` and `"server.log": "3659fe5b…"` (both absent), and omits **8 present files**:
`admission_ready.json`, `admission_revoked.json`, `libs_sha256.txt`, `model_reply.json`,
`preflight_result.json` itself, and `scripts/{run_server.sh,run_watch.sh,stage_gguf.sh}`. So there are
three different lists: the manifest (17), the result map (9), and the committed set (15 + `SHA256SUMS`).

`RECORD.md:104` says "All files are under `captures/`; `captures/SHA256SUMS` is the list", and
`RECORD.md:114` cites `server.log`'s hash as if the file were in the record. Neither is true as
committed.

The root cause is visible: `.gitignore:3` is `*.log`, so the logs were never added. They do exist on
deepthought2 and their remote hashes match the manifest exactly (evidence table below):
`/ceph/dwong/paperc_a03_20261202/logs/gguf.log` = `98154504…f6383e2`,
`/ceph/dwong/paperc_a03_20261202/logs/server.log` = `3659fe5b…b9b8f6f`.

This is not a harmless missing log: the omitted `server.log` is the file that records the two-server
sequence in F2. As submitted, the record's claim cannot be checked from the record alone. The missing
logs alone are sufficient to make the committed evidence manifest **unreproducible**: a reader cannot
run the record's own verification command (`sha256sum -c SHA256SUMS`) to completion.

**Required fix (minimal):** fetch the two logs from deepthought2 and `git add -f` them (the `-f` is
needed because of `.gitignore:3`), then regenerate `SHA256SUMS` and the `preflight_result.json`
`captures` map from the actual committed set, or delete the two entries from `SHA256SUMS`/`preflight_result`
and record their remote location and hashes separately. Make `sha256sum -c SHA256SUMS` exit 0 on a
clean checkout. For a re-check I require exactly that: a clean-checkout `sha256sum -c` with all entries
`OK`, and a `preflight_result.captures` map that matches the manifest (minus `SHA256SUMS`).

### F2 (MAJOR) — the §3 reply came from a different, pre-`--alias` server instance

`RECORD.md:59-74` says "The server argv was exactly" the argv including `--alias gemma4_31b` (lines
62–64), and then that "A synthetic request … returned HTTP 200 and `content = "OK"` …". The captures
show the reply was served by the **first** server, before the alias was added:

- `captures/env_capture.txt` (20:41:56Z) records server pid **`2683563`**, whose argv ends
  `--cache-type-k q8_0 --cache-type-v q8_0 --no-webui` — there is **no `--alias gemma4_31b`**.
- `captures/model_reply.json` has `"created": 1796244079` = **2026-12-02T20:41:19Z** and
  `"model": "/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf"` — the path, not
  the alias `gemma4_31b` that the admitted server serves.
- `captures/runtime_capture.txt` (20:43:24Z) and `captures/admission_ready.json` record the admitted
  server as pid **`2686088`**, argv with `--alias gemma4_31b`; `captures/identity.json` (20:42:55Z)
  also records `server_pid: 2686088`.
- The remote `logs/server.log` has **two** `SERVER_START` lines: `20:39:45Z` (pid 2683563) and
  `20:42:19Z` (pid 2686088). The 21-prompt/2-completion request appears only in the first session
  (`20:41:18.7Z`); the first exits at `2.31.974` after start = `20:42:16.97Z`; the second starts at
  `20:42:19Z` and serves no completion before its `20:43:46Z` cleanup.

So the reply is real and from the same binary, GGUF and inference settings except the `--alias` name,
but it is **not** from the admitted server process. The admitted server (pid `2686088`) produced no
completion in the preserved evidence. The record's §3 attribution is therefore wrong, and the one file
that would have made the restart obvious is the missing `server.log` (F1).

**Required fix:** disclose the restart in §3 and state that the reply came from the pre-`--alias`
instance (same binary/model/settings), with the equivalence argument; or, cleaner for the a03 note,
re-take a completion on the admitted pid `2686088` instance with `--alias gemma4_31b`, replace
`model_reply.json`, update its sha256 and the `preflight_result` fields, and cite the new hash. Do not
present the final argv as the argv that served the cited reply until one of those is done.

### F3 (MINOR) — "one exclusively leased L40S" is unqualified and is contradicted by the record's own §1/§7

`RECORD.md:12` says "one **exclusively leased** L40S on deepthought2 served …", while
`RECORD.md:16-18` says "The card was not empty; it held one foreign process (12,836 MiB) and our server
used 21,560 MiB, which is the R1-CARD-SHARE case", and `RECORD.md:127-128` repeats the shared-card
case. The task card and PLAN row 1851 both say "one **exclusively leased** L40S".

The foreign process is real: `captures/env_capture.txt` and my remote `nvidia-smi` show pid `847292`,
12,836 MiB on card 1 (`GPU-6db8ffb7-…`); the flock lease was `HELD` at the environment capture and is
`FREE` now. R1-CARD-SHARE (`PLAN.md:1630`) permits sharing when no empty card exists, and "exclusively
leased" can be read as the exclusive **flock lease** (which the record held). Under that reading there
is no contradiction with the general row, and the record's repeat-if-empty hedge
(`RECORD.md:17-18`, `127-128`) is adequate **if** the a03 note requires an empty/physical-exclusive
card.

But the record must not repeat the phrase unqualified in the Result: as written it says the L40S was
exclusive and then says it was not. The card/row do not define whether "exclusively leased" means the
lease or the physical card, and the earlier general R1-CARD-SHARE row does not by itself settle a
specific a03 condition.

**Required fix:** reword the Result/§1 to "one L40S under an exclusive GPU lease, shared with one
foreign 12,836 MiB process under R1-CARD-SHARE", and have the a03 note state whether R1-CARD-SHARE
satisfies the row or whether a physically empty card is required and this binding must be repeated.
The current text is a disclosure, not a resolution. If "exclusively leased" is read as an
empty/exclusive card, this preflight fails that task condition and a repeat is required.

### F4 (MINOR) — 21,560 MiB is not the memory value in any capture

`RECORD.md:17,27` says the server used **21,560 MiB** / "21,560 MiB peak", and
`preflight_result.json` has `"our_peak_memory_mib": 21560`. The captures give different numbers:
`env_capture.txt` shows pid `2683563` at **21,568 MiB**; `runtime_capture.txt` shows card 1 at
34,410 MiB total used, of which the foreign process is 12,836 MiB, i.e. **21,574 MiB** by card
arithmetic. The first and second servers are different processes, so a "peak" across both is not
established by the process-level capture.

**Required fix:** cite the sample that produced 21,560 and add it to the captures, or use 21,568 /
21,574 with the method stated and say whether it is the first server, the admitted server, or a
card-delta peak.

### F5 (MINOR) — the "within about 5 s" revocation interval is not machine-measured; the receipts give 6.42 s ready → revoked

`RECORD.md:86-90` says the SIGSTOP was injected "at `20:43:31Z`" and "Within 5 s" the revoked receipt
was published at `checked_utc: 20:43:35Z`. The receipts are second-resolution and no capture records
the SIGSTOP time. The only machine-measured interval is:

```text
admission_ready.json    checked_monotonic_ns = 5374057378572418
admission_revoked.json  checked_monotonic_ns = 5374063799010236
delta = 6,420,437,818 ns = 6.420437818 s
```

That is the ready→revoked interval. The record's 4–5 s SIGSTOP→revoked interval is **consistent** with
its own prose (`20:43:31` → `20:43:35`, 1 s resolution), and the substantive revocation is correct:
generation 1, `paper_b_clear: false`, `revocation_kind: resource`, reason `bound proposer is not
running`. But `preflight_result.json` `"revoke_after_seconds": 5` is asserted, not derivable from the
captures.

**Required fix:** add the SIGSTOP timestamp/monotonic to a receipt or to the record and state both
intervals ("ready→revoked 6.42 s; SIGSTOP→revoked 4–5 s"), or drop `revoke_after_seconds: 5` if it is
not measured.

### F6 (MINOR) — request-level settings and the 50.65 start load are not captured

`RECORD.md:71-72` cites seed `10901000`, `max_tokens=16`, `temperature 0.2`, `cache_prompt=false` and
`reasoning_content = null`. `captures/model_reply.json` carries none of the request fields (no seed,
max_tokens, temperature or `reasoning_content` key); it is a response-only file. `preflight_result.json`
carries the seed and `cache_prompt: false`, but not temperature or max_tokens. `cache_n: 0` supports
`cache_prompt=false`; the other request fields are prose/result assertions. Also,
`preflight_result.json` `"load_1m_at_start": 50.65` is not in `env_capture.txt` (20.44) or
`runtime_capture.txt` (22.42), and `RECORD.md:30` omits it. It is still below the 64 ceiling, so it
does not contradict the PASS, but it is unverified.

**Required fix:** commit the request body/receipt or state which fields are inferred from the response;
reconcile or remove the 50.65 start-load value and say which sample produced it.

### Smaller unverified context (not a finding)

- The record calls `d3f0232b356d8bfa0dafaff69e3c8e808f7d6c0ab8ec7f5b2312702961b06930` the "Ada a02
  library manifest" (`RECORD.md:51`). That hash is not on `origin/main`; it appears on older
  `compute-20261130-*` branches as a 22-file Ada `ldd` manifest
  (`docs/r1/reports/paperc_joint_receipts_20261130/RECEIPT.md:118`). The deepthought2 **23-file**
  `88cf04cd…` manifest is confirmed. The label "a02" for `d3f0232b…` is not independently confirmed
  from published main.
- The claim "G.5 was running on TASL-2" (`RECORD.md:31`) is not checkable from deepthought2; I only
  confirmed there was no Paper B process on deepthought2 at check time.
- The lease holder pids `2686085`/`2686088` (`RECORD.md:28`) appear only in
  `preflight_result.json`; no committed `ps`/`flock` capture shows those pids. The `HELD`/`FREE`
  lease state itself is captured (`env_capture.txt`, `stop_capture.txt`) and I confirmed `FREE`
  remotely.

## Exact evidence and recomputed hashes

All local hashes are from a clean checkout at the record tip. Remote hashes are from read-only
`ssh -o BatchMode=yes -o ConnectTimeout=15 deepthought2` commands. No remote file was modified.

### A. Manifest and committed-set check

| Check | Command | Result |
|---|---|---|
| Manifest verification | `cd docs/r1/reports/e2_a03_samehost_preflight_20261202/captures && sha256sum -c SHA256SUMS` | 15 `OK`; `./gguf.log` and `./server.log` `No such file or directory`; **exit 1** |
| Manifest counts | Python count over `SHA256SUMS` and `captures/` | 17 entries; 15 present; 2 absent (`gguf.log`, `server.log`); `SHA256SUMS` unlisted |
| `preflight_result` map | Python count over `captures/` and `preflight_result.json:captures` | 9 entries; 7 present; 2 absent (`gguf.log`, `server.log`); 8 present files omitted |
| Gitignore cause | `git check-ignore -v …/gguf.log …/server.log` | `.gitignore:3:*.log` for both |

### B. Record §6 digests, recomputed from the committed bytes

| Evidence | Recomputed value | Status |
|---|---|---|
| `preflight_result.json` | `372fee373c3eb1d799f2aa29a4ea74d6a7ebc1e41a6c23f28bf7a60ba21ac224` | matches |
| `identity.json` | `77df503ff399aeb99341e6a44c0ee00587965be6625d0ae62bcd53ea40264d90` | matches |
| `admission_ready.json` | `e8088b2a456e3a701d1f65d0f92b48c42ae3be3816c01bd1af425944d9e3f67f` | matches |
| `admission_revoked.json` | `21832f908d172b31b321667ae7d2f288ef4829b734dee8d8f19876d7af39f414` | matches |
| `model_reply.json` | `7f6ad8fab30dda765753f4a013dee0b0bcd0c4d746791c9add7bbfd7902d155e` | matches |
| `libs_manifest.txt` | `88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4` | matches; 23 lines; this is the sha256 of the text |
| `server.log` | `3659fe5b835762b97c3bd6b8b73ab5099d96b51d5dc614565a499d0bab9b8f6f` | **file absent**; remote file matches this hash |
| `env_capture.txt` | `92f96324e106d0a3517b31457599bbe2b4dba4289b7d622c9752acdbae75cd65` | matches |
| `runtime_capture.txt` | `c4630eca1eab5ddab8ffcfeeb3b548a728bbd21ae60c86a21bdc91e372abf1bf` | matches |
| `stop_capture.txt` | `86ecf273cfaa5cd790de26e08db7f43a9c5ac0a247ccea5774bd710792e862c3` | matches |

Local command form: `cd docs/r1/reports/e2_a03_samehost_preflight_20261202/captures && sha256sum <file>`.
The other committed files also match the manifest: `gguf.sha256` `4a77d4bf…a7e30d`,
`libs_paths.txt` `bdbb80d8…a0732c`, `libs_sha256.txt` `d3e641f7…a2a75f`,
`scripts/run_server.sh` `9fb55d76…9141dad`, `scripts/run_watch.sh` `75d0396f…c5127e`,
`scripts/stage_gguf.sh` `3aec6c60…58f8aeb`.

### C. Code binding at `origin/main` `3db387b7`

| File | Command | Recomputed value |
|---|---|---|
| `paperC/src/paperc/e2_route.py` | `git show origin/main:paperC/src/paperc/e2_route.py \| shasum -a 256` | `b76038bfff832472d8a8cd300d112499a7f9f8b67b642d76432768e25b62ac3d` |
| `paperC/scripts/e2_route_watch.py` | `git show origin/main:paperC/scripts/e2_route_watch.py \| shasum -a 256` | `3b401ba40d8da9500765b5baf50f1a44b694be76a331ea7aada1a3811b4a9b57` |

Both match the record and `preflight_result.json`. The remote code copy also matches:
`/ceph/dwong/paperc_a03_20261202/paper/paperC/src/paperc/e2_route.py` `b76038…ac3d` and
`.../scripts/e2_route_watch.py` `3b401b…9b57`.

### D. Remote state and remote artifacts (read-only)

| Check | Command | Value / time |
|---|---|---|
| Host/account | `ssh … 'hostname; whoami; date -u'` | `deepthought2` / `dwong`; checks 20:58:43Z–21:01:43Z |
| Processes | `pgrep -af 'llama-server\|e2_route\|e2-a03'` | `NO_MATCHING_PROCS` at 20:58:43Z and 21:01:43Z |
| Port 18095 | `ss -ltn \| grep -w 18095` | `PORT_18095_CLOSED` |
| Lease | `flock -n /ceph/dwong/paperc_a03_20261202/r1_locks/gpu1.lock -c 'echo FREE'` | `LEASE_FREE` (twice) |
| GPU / foreign process | `nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader` | pid `847292`, 12,836 MiB on card 1; card 1 used 12,845 MiB at 21:01:43Z |
| Boot id | `cat /proc/sys/kernel/random/boot_id` | `35895e6e-a3e6-4cb7-bebd-b40151f32704` (matches the ready receipt) |
| GGUF | `stat -c '%s' …; sha256sum …` | size **19,598,489,952**; sha256 **`2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`**; read 20:58:53Z–20:59:04Z |
| Server binary | `stat -c '%s' …; sha256sum …; … --version` | size **17,864**; sha256 **`1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`**; `0.7.0-dev (build 11669, commit 620d2225c)`, GNU 11.4.0 |
| `logs/gguf.log` | `sha256sum /ceph/dwong/paperc_a03_20261202/logs/gguf.log` | **`98154504fd8a46352ebd7cee2ac128220719fbff67f2f7aa37f1fbbc1f6383e2`** |
| `logs/server.log` | `sha256sum /ceph/dwong/paperc_a03_20261202/logs/server.log` | **`3659fe5b835762b97c3bd6b8b73ab5099d96b51d5dc614565a499d0bab9b8f6f`** |
| `receipts/libs_manifest.txt` | `sha256sum …` | `88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4`; 23 lines |
| `receipts/libs_paths.txt` / `libs_sha256.txt` | `sha256sum …` | `bdbb80d8…a0732c` / `d3e641f7…a2a75f` |
| a03 tree | `find /ceph/dwong/paperc_a03_20261202 -maxdepth 2 …` | only `logs`, `models`, `opt`, `paper`, `r1_locks`, `receipts`, three scripts; **no** `attempts`, `runs`, `out`, `output`, `scratch`, `sealed`, `seal` |
| a01/a02 area | `ls -la /ceph/dwong/paperc_digits_e2/` | only `20261201T1430Z-a01`, `20261201T1430Z-a02`, `roster.lock` (0 B, mtime 2026-12-01 20:16:54 +0100); no a03 root |

### E. Key numbers recomputed

| Claim | Recomputed |
|---|---|
| GGUF size | `19,598,489,952` bytes (remote `stat`) |
| Server size | `17,864` bytes (remote `stat`) |
| Library manifest count | 23 files (`wc -l`) |
| CPU affinity | 63 CPUs `0-62` (env/runtime captures; admission) |
| Load at environment / runtime | `20.44` / `22.42` (env/runtime captures) |
| Foreign GPU memory | 12,836 MiB (env capture and remote nvidia-smi) |
| Ready → revoked | `6,420,437,818 ns` = `6.420437818 s` (receipt monotonic clocks) |
| Model reply time | `created 1796244079` = `2026-12-02T20:41:19Z` |

## What this does not establish

- It does **not** establish a launch authorization, a pilot result, an empty/physical-exclusive L40S,
  the full 60-root resource window, a manager call, a CPU execution, a charge or a roster claim.
- It does **not** establish that the admitted server (pid `2686088`) served the cited completion
  (F2); the completion is real and from the same host/binary/GGUF/settings, but from the earlier
  pre-`--alias` instance.
- It does **not** establish that the committed record is self-verifying (F1); the two logs are
  committed nowhere, although their remote hashes match the manifest.
- It does **not** settle whether the a03 row's "exclusively leased L40S" permits the R1-CARD-SHARE
  shared card (F3); that is for the a03 note/author, and if it requires an empty card a repeat is
  required.
- It does **not** verify the historical "no Paper B job; G.5 on TASL-2" statement beyond the current
  absence of a Paper B process on deepthought2.
- No sealed output, label, audit value or pilot prompt was read. The only completion inspected is the
  synthetic 21-token / 2-token `OK` exchange; the rest of the evidence is metadata, code, receipts and
  logs.
