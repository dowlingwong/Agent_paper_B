# Review — `compute/20261130-07` — Paper C (a)/(b) live receipts

**Verdict: ACCEPT WITH MINORS.** No blocker for the joint signature. The material items below are
launch-time conditions or evidence/label fixes; none invalidates the hashes, the CPU admission or the
Ada binding that the receipt actually establishes.

**Deliverable:** branch `compute-20261130-07-paperc-receipts`, commit
`d0af92870ee00a8e480d46d5429492ed9899f438`, parent/branch point
`b89777dfb7425c47938cdc3a75d5ec78ef0d8cd6`. The commit adds only the report and its captures; the
worktree is clean.
**Card base:** `449f0f8116d0adb4cf7f35b96e49b3ac8958a276`. Card and handoff were read from
`origin/coord/coordinator:tasks/compute/20261130-07-paperc-receipts.md` and
`origin/coord/local:reports/20261130-13-paperc-notes-complete.md`.
**Review window:** 2026-11-30T03:02–03:06Z, read-only on `deepthought`, `ucrtasl` (`ada_server`) and
`TASL-2`. No job or server was started; no repository file was modified.

## 1. Checks actually run

1. **Seal.** Recomputed all nine entries of `captures/SHA256SUMS`: 9/9 OK. Read every capture and the
   receipt.
2. **Card base vs branch point.** `git diff --name-status 449f0f811 b89777dfb` has 12 entries: two
   D.3b documents and the D.3b `r1/c3` code/tests. **No Paper C path changed.** The two drafts, the
   (b) spec, `RUNTIME.json`, `RECORD.md`, `incumbent_audits.py` and `guarded_first_accept.py` are
   byte-identical at `449f0f811`, `b89777dfb` and `d0af92870`.
3. **Hashes.** Re-derived every receipt hash from the committed bytes at `b89777dfb`; all match
   (table below). The `RUNTIME.json` object is 1,900 bytes and its sha256 is the receipt's
   `runtime_sha256`.
4. **Worker fingerprint (live).** Ran the published `worker_runtime` probe on `deepthought` with
   `PATH=/ceph/dwong/r1_prepare_20261025/venv/bin`: interpreter
   `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, realpath
   `.../python/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13`, prefix the venv; NumPy 2.4.4,
   SciPy 1.17.1, scikit-learn 1.8.0, pandas 3.0.3; `package_list_sha256`
   `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3`. This independently confirms
   `RUNTIME["expected_worker"] == spec["expected_worker"]` and the live fingerprint.
5. **CPU window (live).** `deepthought`: 40 CPUs, `sched_getaffinity` 0–39 (width 40), load
   0.32/0.59/0.59 at 03:02:54Z, `vmstat` 5/2/92, 0/1/99, 0/0/99, 503 GiB RAM / 457 GiB available.
   Recomputed `df -Pk`/`df -Pi` for `/tmp`, `/work/dwong`, `/ceph/dwong`, `/ceph/srv/dwong/paperb`;
   values drift only by normal activity (e.g. `/tmp` 76,798,400 KiB now vs 76,798,520 in the
   receipt; `/work/dwong` unchanged at 4,698,112 KiB). Arithmetic: 76,798,520 KiB =
   78,641,684,480 B = 73.24 GiB; 355,679,866,880 KiB = 364,216,183,685,120 B = 331.25 TiB;
   4,698,112 KiB = 4,810,866,688 B = 4.48 GiB; 16 workers + 1.3 runnable = 22.7 CPUs left,
   40 − 16 − 1.3 = 22.7; 16 + 10 = 26 ≤ 40. All six proposed paths were absent at 03:03Z.
6. **Paper B occupancy (live).** D.3a driver `2016823` / server `2017115` on Ada card 7
   (`GPU-3719bd35…`, 21,684 MiB), G.5 pid `2774229` on TASL-2, `condor_q` shows `760180.0` Idle and
   only the foreign `760040.0` running, no Paper C process and no deepthought Paper B CPU process.
   The long-lived fake-llama pytest pid `3951598` is present at 0.0 % CPU, as disclosed.
7. **Ada binding and stop (live).** Card 2 `GPU-f439cca8…`, 5 MiB, no compute app; d3a untouched on
   card 7. GGUF sha256 `2959c1b0…` matches; launcher sha256 `1d01aca7…` matches (17,864 B; see F6);
   `start_server.sh` `e39b994d…` matches; pre-stop log `5fb74322…` matches; final log after graceful
   stop is `a32f3573…` (see F5). Server pids `471105/471113/471116` are gone, port 18095 is closed,
   lease `/data1/zli538/r1_locks/gpu2.lock` is LEASE-FREE, and the `paperc` tmux session is absent.
   The exact argv in the capture matches `start_server.sh` and `ps`.
8. **Forward origin.** From `deepthought`, default `ssh zli538@ucrtasl hostname` and
   `ssh dowling@ucrtasl hostname` first fail at host-key verification because `known_hosts` has no
   `ucrtasl` entry; with `-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null` both reproduce
   `Permission denied (publickey,gssapi-keyex,gssapi-with-mic)`, rc 255. No listener remains on
   deepthought `127.0.0.1:18095`; no listener remains on the Mac `18095`.
9. **Harness pin.** In a clone containing `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, re-derived
   `providers.py 46aa8eee…`, `langchain_client.py 307352c9…`, `langgraph_manager.py a71b7a52…`,
   `test_r1_cache_prompt.py 231c3a8c…` — all match. The code really defaults `llamacpp_cache_prompt()`
   to false, sends `extra_body["cache_prompt"]=bool(config.cache_prompt)` on every request including
   retries, and computes `manager_seed()` as SHA-256 of
   `campaign_id|budget_index|repetition|revision_attempt`, first four bytes big-endian, before the
   manager proposal call.
10. **Journal and leftovers.** `$PAPERB_COMPUTE_STATE/round.json` contains the three
    `compute/20261130-07` intents (`paperc-b-forward-deepthought-20261130-a`, replaced by `-b`, and
    `paperc-b-proposer-binding-20261130-a`). No Paper C HTCondor job or
    Paper C campaign exists; `condor_q` and the host process lists show only Paper B work. No label or
    evaluation partition was read in the captures; the only model traffic was the toy `OK`/`D26`
    endpoint test.

## 2. Hashes re-derived from `b89777dfb`

| Artifact | SHA-256 | Match |
|---|---|---|
| (a) draft | `def412d50462dbed09653aba47b81da024d99eae1c83a596acaa339dfbf6104f` | yes |
| (b) draft | `38d187b17e01edb80ecff6981fa975d73c902569d287cf28d75132af2fc7987e` | yes |
| (b) spec | `6693e6c42fd1a469fcb5a43a8636d1feb6ffb1352f0b3292ae7d49f08b68d982` | yes |
| `RUNTIME.json` (1,900 B) | `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` | yes |
| `RECORD.md` | `4043299a7c00f916adc48c9980dd0d90f21f45c8ccfa5d3fe4d09a61b327c9a7` | extra check (not a receipt claim) |
| `incumbent_audits.py` | `b45b9159697a0b2b8cf18dbe94c175c9d755b074e161260236bf96651eb0a1f4` | yes |
| `guarded_first_accept.py` | `28d40a769b8bcb7def9997d2789eb0918f18af9b3e8afcda78b877e64f6dd658` | yes |

## 3. Findings

1. **[Material — blocker for the (b) launch row, not for the joint signature] The required
   deepthought-origin forward is not bound.** The receipt tested only a compute-worker-owned two-hop
   (`Mac -L 18095:127.0.0.1:18095 ada_server` + `Mac -R 18095:127.0.0.1:18095 deepthought`). That
   creates a working `deepthought 127.0.0.1:18095` endpoint, but the owning SSH clients are Mac pids
   603/960, so the route dies with the Mac session; a deepthought-origin route is `Permission denied`
   for both `zli538` and `dowling`. The receipt states this honestly and completely.
   **Fix:** before publishing the (b) launch row, either (i) authorize a restricted
   `deepthought`→`ucrtasl` key/account and test a deepthought-owned forward (or an autossh/systemd
   unit), or (ii) obtain explicit author/coordinator acceptance of the Mac-dependent two-hop as a
   launch condition. Bind the chosen owner/pid and the revalidation check in the signed spec/receipt.
2. **[Material] The population `2,772` contradicts the spec's `2,520` cap.** The spec's own limits
   give `21 configurations × 10 seeds × 12 roots = 2,520`; the receipt's §3 and disk finding use
   `2,772`, which is 252 above that cap (for example `21 × 11 × 12`), unexplained; the (b) draft is
   internally inconsistent (line 44 says 2,520, line 56 says 2,772). **Fix:** use 2,520 in the receipt
   and ask Local to correct the draft's line 56, or add an explicit derivation of 2,772. Keep the
   worker-slot and disk estimate on the same number.
3. **[Material] The (b) CPU envelope is misstated and not enforced by the (b) runner.** The spec has
   `worker_route.concurrent_roots: 1` and `free_cpu_floor: 10` but no `workers` field;
   `guarded_first_accept.py` takes one `--node`/`--seed`, constructs one `LocalWorker`, runs the ten
   seeds sequentially, and only checks that the host is `deepthought`. It never reads `worker_route`,
   never checks affinity/free CPUs, and takes no lock, so two concurrent CLI processes could run two
   roots. The receipt's §3 `16 workers` is the draft's cap, not the (b) runner.
   **Fix:** reword §3 to “one root / one LocalWorker at a time; 16 is the admission cap; the
   free-CPU floor is an operator check, not runner-enforced”, and add a launch-time `flock` +
   affinity/free-CPU check (or a runner guard) to the launch procedure.
4. **[Material] The live “D26” test uses an audit seed, not a `manager_seed()` value, and the request
   bodies are missing.** The test used `seed: 10901000`, the measurement (b) audit `seed_base`, not
   `manager_seed(...)` (e.g. the D26 value for `pc-guarded-first-digits_mlp__s62000` is 3,705,560,136).
   The harness code is correctly pinned and `manager_seed()` is called in `propose_next_trial`, but the
   live test is a direct fixed-seed repeat, not the D26 path. The capture has responses only, so the
   seed, `cache_prompt` and model name are inferred rather than shown.
   **Fix:** relabel it “explicit-seed determinism check (10,901,000)”; add a `manager_seed()` unit check
   or drive one proposer call through the pinned harness and show the request body seed equals
   `manager_seed(...)`; include the request JSON (redacted) and the prefixed-model response.
5. **[Minor] The log hash is a pre-shutdown snapshot, not the final log.** The receipt's `5fb74322…`
   hashes the log through task 19; the final log adds the `operator(): cleaning up before exit` line
   and is `a32f3573…`. The capture is 02:59:04; stop is 02:59:23. **Fix:** cite both hashes with the
   time boundary, or bind the final log hash. The binding is otherwise unaffected.
6. **[Minor] `server_sha256` covers only the 17,864-byte launcher, not the shared implementation
   libraries.** `ldd` shows `libllama-server-impl.so`, `libllama.so.0`, `libggml*.so` and
   `libggml-cuda.so`; the launcher hash alone does not bind the server code. The pinned build
   `11669/620d2225c` and the live `system_fingerprint b11669-620d2225c` are an independent binding, and
   this is the existing D.3a convention. **Fix:** add a manifest hash of `bin/` (or the loaded `.so`
   set), or state explicitly that `server_sha256` is the launcher and the build/fingerprint binds the
   libraries.
7. **[Minor] The endpoint/prefixed-model transcript lacks request evidence.** The capture shows only
   responses; the claim that both `gemma4_31b` and `llamacpp/gemma4_31b` returned 200 is supported only
   indirectly by the server log's four tasks (0, 5, 12, 19). The `/v1/models` timestamp is later than
   call1, so the capture is not strictly chronological. **Fix:** add the exact curl/request JSON (no
   secrets) and the prefixed response, or a short transcript script, and note the order.
8. **[Minor] The live worker-fingerprint probe is not in `captures/`.** `artifact_checks.txt` has the
   hashes and the runtime/spec equality only; the receipt's worker rows rely on an uncaptured metadata
   read. I independently reproduced the probe (same path/realpath/prefix/versions and
   `a089bbf1…`). **Fix:** add the probe JSON (or its hash) to `captures/` and `SHA256SUMS`.
9. **[Minor] Some reconciliation and teardown claims are not in the captures.** The receipt also
   claims Mac pids 603/960 killed, Mac `18095` closed, deepthought `18095` closed, cards 4/5/6 empty,
   and cites `PAPER_B_PLAN.md`/journal/`STATE.md` for the dispatch reconciliation; the captures cover
   only the Ada stop state, card 2, and live host snapshots. I verified no listener on the Mac or
   deepthought and no Paper C process, but `/bin/ps` in this review sandbox was denied, so the Mac pids
   could not be re-checked. **Fix:** add `lsof`/`ss` and `ps -p 603,960` outputs, a pre-test
   `nvidia-smi --query-compute-apps`, and the dispatch/journal/`STATE` excerpts or hashes.
10. **[Minor] The auth capture lacks the exact ssh options.** `deepthought_to_ada_auth.txt` shows only
    `Permission denied`; with the default command from deepthought the first failure is now
    `Host key verification failed` because `known_hosts` has no `ucrtasl` entry. **Fix:** record the
    exact command and options (no key material) in the capture; the substantive block is still auth,
    not host-key trust.
11. **[Minor] `/work/dwong` remains the spec's `paths.out`.** The 4.48 GiB / 98 % finding is correct
    and the receipt proposes `/ceph` if the output would exceed ~3 GiB, but the final spec still points
    at `/work/dwong`. **Fix:** before the joint signature, either amend `paths.out` to
    `/ceph/dwong/paperc_measure_b/<attempt-id>/out/<node>__s<seed>` or record a written text-only
    output bound (<1 GiB) and the launch-time check.

## 4. Forward-origin determination

The receipt is **honest and complete**: it labels the direct deepthought-origin route `BLOCKED`, says
only the compute-worker two-hop was tested, names the Mac owners, and asks for a decision. It does
**not** literally meet a strict “deepthought-origin private loopback forward” requirement: the
deepthought listener is created by a Mac `ssh -R`, not by a deepthought-owned client, so the route
depends on the Mac worker staying up. It does meet the functional endpoint requirement for the tested
window (deepthought `127.0.0.1:18095` reached the Ada server and passed `/v1/models` and the toy
completions).

The forward-origin issue is **not a blocker for the joint signature** of the two drafts and the spec:
both notes remain `approved: false`, no launch row exists, and the signature is for the drafts/spec,
not for a live launch. It **is a blocker for the (b) launch row** unless the author/coordinator
explicitly accepts the Mac-dependent two-hop; the launch row must record the chosen route, owner and
revalidation. The receipt's claim that the spec's `transport` field is “met by (ii)” should be softened
to “functionally met for the tested window; origin/ownership remains a launch condition.”

## 5. Limits of this review

- Read-only; no Paper C job, server, worker or forward was started; no file was modified.
- The Mac-side `ps` for pids 603/960 was blocked by the review sandbox (`/bin/ps: Operation not
  permitted`); I verified the local `18095` listener is closed instead.
- The inference endpoint was already stopped, so the `/v1/models`, `cache_n=0`, D26-repeat and
  prefixed-model claims were checked against the captured responses, the Ada server log and the
  harness code, not by re-running inference. The request bodies were not captured.
- I did not read any Paper B/C label, test or evaluation partition; the negative “no label read” claim
  cannot be proved from the capture set, but the journal and captures show only host, lease, hash and
  toy-completion activity.
- I did not verify the G.5 `5/8` histories, the D.3b/A3 status, or cards 4/5/6 beyond the live
  process/card snapshot. The D.3a `14/49` and chunk-15 `A0__openml_climate__r0` claims are consistent
  with the D.3a record but are not in the receipt's captures.
- `package_list_sha256` was reproduced live with the published probe; I did not rebuild
  `RUNTIME.json` from the builder.

**Recommended commit path:** `docs/r1/reports/paperc_joint_receipts_20261130/REVIEW.md`. This review
does not modify the branch or commit.

## Addendum — re-check of `28219244` (2026-11-30T03:16–03:17Z)

The preceding REVIEW.md reviews `d0af92870`; this addendum covers the fixes commit
`2821924417a5844e505db082273012c1003eeeaa` (parent `d0af92870`, pushed), re-checked at
2026-11-30T03:16–03:17Z against F1–F11. The 16-entry `captures/SHA256SUMS` verifies 16/16;
`REVIEW.md` is committed verbatim (`58aadcee…`). F1–F11 are substantively addressed: F1 transport
softened and origin recorded as a launch condition; F2 population corrected to 2,520 with the draft's
2,772 flagged; F3 cap/operator wording plus `flock` and a launch-time affinity check; F4 live test
relabelled and `d26_manager_seed_check.txt` added (3705560136/3329642550 reproduce); F5 pre-stop and
final log hashes; F6 loaded-library manifest (`d3f0232b…`) and launcher wording; F7 request bodies and
response hashes (prefixed response head only, stated); F8 `worker_fingerprint.txt`; F9
`mac_tunnel_stop.txt`/`dispatch_excerpts.txt` (Mac pid-level `ps` remains sandbox-limited); F10 exact
SSH options; F11 `/ceph`/bounded-output recommendation. No remaining blocker or material finding.
Three minor nits remain: the library manifest contains 22 loaded-library lines, not 23 (the
`d3f0232b…` hash matches the 22); §5 has a duplicate `deepthought listener 18095` row and §6 has two
item 4s; F3's affinity check sits in §6 item 4 rather than §4.2, and F9's excerpt still does not
evidence the `5/8`/TASL-7 proposer details. None changes the verdict. The forward-origin position is
unchanged: an open launch-time dependency, not a blocker for the joint signature.

**Maintainer note (not part of the independent review):** after this addendum, nits (i)–(iii) were fixed
in the final receipt commit: loaded-library count 22, the duplicate §5 listener row removed, §6 numbered
4/5/6, and the affinity/free-CPU admission moved into §4.2 step 0. The verdict is unchanged.
