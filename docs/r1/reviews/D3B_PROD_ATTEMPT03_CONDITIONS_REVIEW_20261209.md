# D.3b attempt 03: review of pre-launch conditions C2–C5 (independent tier-E review)

**Reviewed.** `compute-20261209-d3b-attempt03-conditions` @
`06b350e810d799ecb47c65b0656e94ea8ebaa455`
(`docs/r1/reports/d3b_attempt03_conditions_20261209/`), parent `a2531afb`.
**Against.** `review-20261209-d3b-attempt03-recheck-claude` @ `e465e9e9`, conditions
C2–C5. The reviewed entry is at `ee80538c`.
**Method.** I used a fresh clone of committed bytes and ran nothing on a host.
- **Manifest:** `SHA256SUMS` 64/64 OK, covering every tracked file except itself.
- **Diffs:** I regenerated the `make_launch.py` diff against the committed attempt-02
  tool (`eb0cb3b5`) and the wrapper diff against the prep wrapper (`bf32f6e4`).
  `start_supervisor.sh` is byte-identical to the prep copy (`e51c777b`).
- **Signed validator:** I ran `r1.c3.d3.evidence_accounting.check_retry_ledger` from
  `ee80538c` on the committed C2 launch records.
- **Recorded checks:** I read the C3/C4/C5 records. Worker stdout and stderr are recorded
  as hashes and byte counts only; no metric value is in the record, and I read none.

## C2: a02 ledgers installed (PASS)

- **`make_launch.py`** (`eb0cb3b5` → `2e1f2008`). The change is minimal. It adds
  `--retry-ledger FILE`. Without the flag, the generated ledger is the same object as
  before (single `current` attempt); the code was only refactored, with
  `manifest_sha`/`EXPECTED_RUN_ID` hoisted. With the flag, the tool requires all of the
  following, and refuses otherwise:
  - the exact envelope keys, schema `r1_d3_retry_ledger/v1` and run ID
    `d3b-prod-20261208-a`;
  - **chunk identity equal to the generated chunk** (stage, arm, node, repetition,
    seeds, manifest sha, GPU model);
  - unique attempt IDs;
  - every prior entry `infrastructure_lost` with the five reviewed keys;
  - **a last entry of exactly `{"attempt_id": <--attempt>, "state": "current"}`**. With
    `--attempt a03` from the wrapper, that means `a03 current`.

  The success print also gained a `retry_ledger` summary. Nothing else changed.
- **Wrapper** (`bf32f6e4` → `d5120c4e`). The only change is a 13-line block in the chunk
  loop. For `TAG` 01 and 02 it passes `--retry-ledger "$R/auth/retry-ledger-<tag>.json"`.
  If that file is missing it stops with code 80 before any campaign, and it logs the
  ledger sha. All other tags pass no flag. The preflight `make_launch` call is unchanged.
- **Installed bytes.** Host `auth/retry-ledger-01.json` is `d0efd624…` and
  `retry-ledger-02.json` is `df375688…`. These are byte copies of the W4 ledgers that the
  recheck validated. Host `make_launch.py` is `2e1f2008…` (`installed.sha256`).
- **My validator run.** The committed `launch-01.json` (`994dfc18…`) and `launch-02.json`
  (`8e60e43d…`) both pass `check_retry_ledger` with
  `[('a02','infrastructure_lost'), ('a03','current')]`, i.e. `infra_attempts = 2`. Each
  embedded ledger equals the W4 file. Compared with the a02 launch records for the same
  chunks, only `hardware` (proposer UUID), `lease_path`, `observed` and `retry_ledger`
  differ.
- **Negative tests (Compute's).** All three were refused: wrong chunk identity, a last
  entry of `a99 current`, and a forged loss receipt (refused by the signed validator).
  The disclosed first run used `a02` as the replacement ID, so the duplicate-ID check
  fired first; Compute re-ran it with `a99`. The disclosure is adequate.
- **Low-risk note.** For tags 03–14 the wrapper expands an empty `"${LEDGER_ARGS[@]}"`
  under `set -u`. That is safe on bash ≥ 4.4. Ada's system Python is 3.10.12 (Ubuntu
  22.04, bash 5.1), but a one-second `bash --version` check would confirm it. If it did
  fail, it would stop with code 80 at tag 03, before any campaign.

## C3: real workers, all seven nodes, exact envelope (PASS)

- **Nodes.** The node list equals the manifest's seven nodes.
- **Launcher.** `run-env-20261209a.sh` is the C5-generated `supervisor_env.sh` with only
  the final command replaced. It shows the identical `env -i` allowlist and
  `CUDA_VISIBLE_DEVICES=GPU-5357dc5f…`.
- **Environment.** The recorded `env-names.txt` is that allowlist plus bash's `_`, `PWD`
  and `SHLVL`. The per-node check applies exactly the wrapper's exports (PATH with the
  venv first, `PYTHONPATH` shim:overlay, `AR_HARNESS_ROOT`, `HF_*`, offline flags, the
  same unsets). It runs under `taskset -c 64-79`, verified in-process, with the UUID
  required and never unset.
- **Result.** All seven nodes: rc 0, `success=true`, interpreter
  `/data1/zli538/paperb_d3a_20261129/venv/bin/python3` (3.11.12), stderr 0 bytes,
  0.83–1.03 s each. `data_cache` was present for the five `openml_*` nodes, copied from
  the manifest-pinned `data_cache_root`.
- **Same bytes as production.** The `digits_mlp` `train.py` and `benchmark.py` hashes
  (`4c0692ba…`, `d7f2ae24…`) equal the files staged in the sealed a02 chunk-01 campaign
  directory. So the harness tree used here is what the factory stages.
- **Residual differences.** Not inside the 20 GiB systemd scope, and run by direct
  `python3 train.py` rather than through the harness `local_worker`. Neither affects
  interpreter or import resolution, which is the defect class at issue. The per-chunk
  zero-success halt covers anything left.

## C4: env -i service and preflight (PASS)

All three checks ran under the same allowlist with UUID `GPU-5357dc5f…`.
- **`ldd`:** run on the manifest's pinned `server_argv[0]`
  (`/data1/zli538/paperb_d3a_20261129/opt/llama.cpp/build/bin/llama-server`). rc 0, no
  "not found"; the CUDA libraries resolve from the build and `/usr/local/cuda`, without
  `LD_LIBRARY_PATH`.
- **P.4 torch:** 2.6.0+cu124, `cuda_available true`, one RTX 6000 Ada.
- **`D3B_PREFLIGHT_ONLY=1`** in a scratch root. With no SSH agent, the log shows
  `checkout_pass head=ee80538c… main=f8c0680d…`, the authority files, the rehash
  (static 40 / stage 203), the authority preflight, `verify_namespaces` (PASS, 160 seeds)
  and the frozen analysis suite (53 passed, 18 subtests). It ended `preflight_only_done`.
- **Same environment.** `preflight-authority.json` is **byte-identical** to the
  attempt-01/02 output (`fcb7d6ba`).
- **Wrapper version.** The C4 script comment names `bf32f6e4`, while the host copy was
  replaced with `d5120c4e` in C5. The preflight path is identical in both versions; the
  only difference is in the chunk loop. So either way the preflight evidence holds for
  the launch wrapper.

## C5: host copies (PASS, bound to the re-reviewed successor)

- **Host copies.** `host-copies.txt` shows the wrapper at `d5120c4e…` in both locations
  (`$R/` and `…/paperb_d3b_attempt03_prep_20261209/scripts/`) and `start_supervisor.sh` at
  `e51c777b…`, all mode 755.
- **Wrapper hash.** `d5120c4e` supersedes the `bf32f6e4` named in the recheck because C2
  necessarily changed the wrapper. This review covers that change (above), so
  **`d5120c4e` is the reviewed launch wrapper**.
- **Prepare-only run.** It chose card 5 and wrote `launch-env-names.txt` with
  `wrapper_sha256=d5120c4e…`, `start_tag=01`, attempt `a03`. Its generated env equals the
  reviewed allowlist. Compute disclosed attempt a, which was refused because the session
  name collided; no root was created.
- **Held time.** No held time was added. The total stays at 0.616072 h, and the 45-hour
  report falls at an attempt-03 total of 44.383928 h.

## What remains

- **C1.** The author's row on a02 chunk 01. This review assumes §3.1, as in the recheck.
  If the author chooses §10, there is no attempt 03 without a remedy row, and the tag-01
  ledger (`infrastructure_lost`) must not be installed as is. Tag 02 is unaffected.
- **While running.** After each sealed chunk, report worker-success counts per campaign,
  and halt before the next chunk if any campaign has zero successful worker runs. This
  carries over from the recheck.

## Launch command (once C1 is settled as §3.1)

Use a card that is empty at launch time. Card 5 was empty for C3–C5, and
`start_supervisor.sh` re-checks emptiness, the index/UUID match, the fresh root and the
session. If card 5 is not empty, substitute another empty card's index and UUID.

```bash
cd /data1/zli538/paperb_d3b_attempt03_prep_20261209/scripts   # wrapper d5120c4e (755), launcher e51c777b (755)
D3B_SESSION=d3b-prod-20261208-a-a03 bash start_supervisor.sh \
  5 GPU-5357dc5f-5d1d-af80-a3f4-3eb5aeb38f0d \
  /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03 a03 01
```

After launch, confirm the following:
- **`launch-env-names.txt`:** `wrapper_sha256=d5120c4e…`.
- **`driver.log`:**
  - `retry_ledger_install tag=01 … sha256=d0efd624…` and `tag=02 … sha256=df375688…`;
  - preflight passes;
  - `card_admitted` on the chosen UUID.
- **Ledgers:** the tag-01 and tag-02 launch records carry the two-entry ledgers.

FINAL VERDICT: ACCEPTED — C2–C5 closed (make_launch --retry-ledger minimal and fail-closed, both a02 ledgers pass the signed validator with infra_attempts=2; 7/7 nodes rc 0 success=true in the exact env -i/taskset/UUID envelope; ldd clean, P.4 torch sees the Ada card, env -i preflight-only PASS; host wrapper d5120c4e (supersedes bf32f6e4, change reviewed here) and start_supervisor e51c777b at 755); only C1, the author's chunk-01 decision, remains @ 06b350e810d799ecb47c65b0656e94ea8ebaa455
