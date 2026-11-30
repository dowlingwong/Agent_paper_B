# Paper C measurement (b) — launch STOP at the signed worker-runtime preflight (compute/20261130-10)

**Task.** `compute/20261130-10` item **(b)** (launch Paper C measurement (b) after the registry extension
and the DeepThought/Ada window receipt), with the `-10` update of 12:40: confirm (i) the D.3a terminal-audit
window, (ii) Ada card 2 is not needed by Paper B, (iii) the launch environment caps worker threads.
**Base.** `origin/main` `cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b` (published 12:40 CET).
**Snapshot / attempt.** `2026-11-30T11:16:12Z`, attempt id `20261130T0300Z` (the signed spec's path).
**Result: STOP.** The first root (`digits_mlp`, seed 62000) stopped 9 s after start at the runner's signed
`audit.worker_runtime` check: `python3` on `PATH` resolved to **Anaconda 3.12.2**, not the signed
`/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (3.13.15). No campaign, ledger, start measurement or
audit row exists. The scene is preserved and sealed; the proposer server and both forwards are stopped.
**No relaunch** was made: the signed note makes a runtime mismatch a STOP, and the attempt path is bound in
the signed spec.

## 1. Authorization and bindings reproduced

| Item | Value |
|---|---|
| Signed note | `docs/r1/authorizations/paperc_measure_b_20261127.md` sha256 `71888e001b730fdee4f873f3580be021c88fd6a2130dfb4cebc9af097c62262a`; `approved: true`; `paper_commit: 9f8edcc1…`; `spec_sha256: 695f6275…`; `proposer: llamacpp/gemma4_31b` |
| PLAN row | `R1-PAPERC-MEASURE-B-LAUNCH` on `origin/main` binds the same note sha, the spec sha and the route R1 |
| Spec bytes used | `695f627565159a4eae61bbd4123e78d4c2cd71ab573bf41ba3712b45bec5e39d` (`captures/spec.json`; copied byte-for-byte from `origin/main`) |
| Code checkout | `/ceph/dwong/paperc_measure_b_20261130/paper`, detached at **`9f8edcc12a313fba89b58c31ead4b6b34982ff72`**, `git status --porcelain` empty; `origin/main` fetched to `cc6c9bb5`; `HEAD` is an ancestor of `origin/main` |
| Harness | `/work/dwong/paperb/src/autoresearch_harness`, HEAD **`a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`**, clean (`--untracked-files=no`) |
| Published registry | `paperC/seeds/registry_v1.json` sha256 **`e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`**; `_check_registry` reports `instance_extension_published: true` |
| Joint review | `docs/r1/reviews/PAPERC_MEASURE_JOINT_BINDING_REVIEW_20261130.md` sha256 `7acd61c2…`; `Code-Commit: 9f8edcc1…`, `Verdict: ACCEPTED` |
| Runner preflight | `guarded_first_accept._authorized(...)` reproduced all of the above **PASS** before the root was started |

The runner's own `_authorized` check passed; the failure was the next check, `worker_runtime`.

## 2. Route R1 and dispatch checks (all PASS)

| Check | Value |
|---|---|
| Ada card | card 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, lease `/data1/zli538/r1_locks/gpu2.lock`; card shared with foreign users `zihaozhao` (about 4.5 GiB) and others; our server fitted with the free memory and no foreign process was touched |
| Server | tmux `paperc-b-proposer-20261130`, pane `3503923`, `flock` `3503927`, `llama-server` `3503929`; argv exactly the D.3a GGUF/binary/settings on `127.0.0.1:18095` (`-c 32768`, q8_0 K/V, thinking off, `--no-webui`); log `server_18095_launch_20261130.log`; model loaded and listening at `11:14:45Z` |
| Mac two-hop (owner Compute) | `ssh -f -N -L 18095:127.0.0.1:18095 ada_server` pid `49280`; `ssh -f -N -R 18095:127.0.0.1:18095 deepthought` pid `49296`; `caffeinate` pid `49110`; Mac and deepthought both bind loopback only |
| Endpoint from deepthought | `GET /v1/models` 200 (one model, n_ctx 32768); one 2-token chat completion returned `OK`, `cache_prompt:false` (`cache_n 0`), no thinking content; this is an endpoint check, not a campaign call |
| Paper B priority | D.3a is on Ada card 7 (chunk 29 running); G.5 is on TASL-2/TASL-7; P.4 phase 2, A3/A5 fits and D.3b are not running; **no Paper B job needed Ada card 2** |
| Thread caps | the driver exported `OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=NUMEXPR_NUM_THREADS=1` and pinned the roster to CPUs 0–15 (16 ≤ 40 − 10) |
| D.3a audit window | reserved from the chunk-49 seal (central `22:46Z`); the C(b) roster was expected to finish well before it; the STOP means no overlap occurred |

## 3. The STOP

`ROOT_START node=digits_mlp seed=62000 utc=2026-11-30T11:16:12Z`; `ROOT_DONE … rc=1 utc=2026-11-30T11:16:21Z`;
`ROSTER_ABORT`. The runner wrote:

```json
{"class": "ValueError", "message": "STOP: worker interpreter, versions, or package list mismatch"}
```

| Item | Actual | Signed `expected_worker` |
|---|---|---|
| `which python3` | `/home/dwong/anaconda3/bin/python3` | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` |
| Version / prefix | 3.12.2 / `/home/dwong/anaconda3` | 3.13.15 / `/ceph/dwong/r1_prepare_20261025/venv` |
| Package-list sha256 | `3c6dec08f59b38cd5dfe651f8697db2349711b625bf9de506913c0c256dde940` | `a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` |

The launch driver set `PYTHONPATH` but not `PATH`; `audit.worker_runtime` resolves the harness node's
`python3` through `PATH`. The mismatch is therefore the **launch environment**, not a changed signed
runtime: the e1 venv is present and matches the expected values. The signed note nevertheless makes a
runtime mismatch a STOP, so no retry or environment patch was made.

## 4. Scene preserved and sealed

| Location | Content |
|---|---|
| `/ceph/dwong/paperc_measure_b/20261130T0300Z/out/digits_mlp__s62000/` | `STOP.json` sha256 `508a35aa…`, `spec.json` sha256 `695f6275…` (no ledger, events, start measurement or audit row) |
| `/tmp/paperc_measure_b_20261130T0300Z/digits_mlp__s62000/node/` | the two harness node files copied before the check (`train.py`, `benchmark.py`); no model output |
| `/ceph/dwong/paperc_measure_b_20261130/stop_20261130T111612Z/` | preservation copy with `SHA256SUMS` |
| `/ceph/srv/dwong/paperb/paperc_measure_b/20261130T0300Z/stop_20261130T111612Z/` | sealed copy with `SHA256SUMS.txt` (8/8 OK) |

**Stopped:** Ada server `3503929` terminated at `11:17:37Z`; `127.0.0.1:18095` closed on Ada; tmux
`paperc-b-proposer-20261130` gone; lease `flock -n gpu2.lock` **FREE**; card 2 returned to the foreign
processes only. Mac forwards `49280`/`49296` and `caffeinate` `49110` killed; Mac `18095` closed;
deepthought `18095` closed. The D.3a card-7 server/driver were not touched. No Paper C measurement ran.

## 5. What is needed next (no workaround taken)

1. **Fix the launch environment**, not the signed objects: put `/ceph/dwong/r1_prepare_20261025/venv/bin`
   first on `PATH` (or invoke the runner with that prefix on `PATH`), keeping the four thread caps and
   the 16-worker/10-free admission. The runner's `worker_runtime` check will then reproduce
   `a089bbf1…`.
2. **Fresh attempt paths.** The failed root is preserved under attempt `20261130T0300Z`; the runner refuses
   an existing `out`/`scratch`, and the attempt id is part of the signed spec bytes. A retry needs the
   coordinator's decision: a new spec/note with a new `attempt_id` (the signed route/spec otherwise
   unchanged), or an explicit ruling that this preflight failure is an operator retry in a new directory.
3. **Coordinator review of the STOP.** The measurement (b) line stays stopped until that decision. The
   `/ceph` output paths and the registry are already as the note binds; no design change is needed.

## 6. Standing work

| Item | State |
|---|---|
| G.5 `mlgym_fmnist` `campaigns-wave2` | running since `11:04:43Z` (tmux `g5-a2-mlgym-fmnist-campaigns2-20261130`, `g5_tasl.py` `3069291`, `audit_g5` `3069615`); `audits-wave1` had sealed cleanly at `10:32:20Z` (3/3 OK, wave checks no stops) |
| D.3a a02 | 28/49 chunks, chunk 29 `A0__openml_ionosphere__r0` running; 10.9444 % charged failures, all projections below 18.53 %; deepthought audit not started |
| D.3a audit window | `compute/20261130-13` record `compute-20261130-13-d3a-audit-window` @ `66c29b28f`; reserve 10 h from the chunk-49 seal, central `22:46Z` |

## 7. Hashes

| File | sha256 |
|---|---|
| `RUN_DRIVER.sh` (the exact driver that ran) | `b40366aa3ae0dc614cdada1237198fb39fafb8c2559399ab8356533e7eed871c` |
| `captures/spec.json` | `695f627565159a4eae61bbd4123e78d4c2cd71ab573bf41ba3712b45bec5e39d` |
| `captures/STOP.json` | `508a35aa41f311b2d73edce902fd1951728be103c2a086ef63f0182804438285` |
| `captures/roster.log` | `ce35256548907222165e54739bbadacbc5a0eeeee975b8669da7bda8e5acbfd6` |
| `captures/worker_mismatch.txt` | `05e45a92606715c822c5637d29308a050b7de2cf4ef6671e6fd3610c4c187033` |
| `captures/ada_stop_state.txt` | `98ff34091f7a3fce4bec5fd51985c92102e048df194480b173a8eea3ae6d5041` |
| `captures/deepthought_stop_state.txt` | `eb9337f8aeef0f03650d6370ad97aa4c32aa31309faddb84307ab88a8b9e76da` |

`captures/SHA256SUMS.txt` covers every capture.

## 8. Independent review

Pending — see `REVIEW.md` on the review branch.
