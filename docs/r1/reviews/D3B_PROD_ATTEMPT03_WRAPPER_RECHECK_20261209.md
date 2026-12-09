# D.3b attempt 03: recheck of the W1–W6 preparation (independent tier-E review)

**Reviewed.** `compute-20261208-d3b-attempt03-prep` @
`a2531afbda07abb9dfcfcd9f1b086a1b43c21db8`
(`docs/r1/reports/d3b_attempt03_prep_20261209/`). The record erratum is on
`compute-20261208-d3b-prod-launch` @ `604e92b36`, and report 119 is on `coord/compute`.
**Previous.** `review-20261208-d3b-attempt03-claude` @ `590fa334` (NOT ACCEPTED: B0, W1–W6).
**Assumed path.** The author is deciding now. This review assumes the recommended rev 7
§3.1 path: attempt-02 chunk 01 is a host-environment loss, and attempt 03 starts at
tag 01 with a fresh root, attempt id `a03`, and a02 loss entries on tags 01 and 02.
**Method.** I used a fresh clone of committed bytes and ran nothing on a host. Checks:
- the prep `SHA256SUMS` (20/20 OK);
- `bash -n` on the wrapper and the launcher;
- the committed wrapper diff, regenerated from the bytes at `4a7f0ef1`;
- `tokenizers-expected.json` compared with the smoke receipt;
- the W4 ledgers run through the reviewed `evidence_accounting.check_retry_ledger`
  at `ee80538c`, with the a02 chunk launch records as the launch identity.

I opened no metric, label or sealed payload.

## Erratum and B0 diagnosis (`604e92b36`)

- `ERRATUM_CHUNK01_20261209.md` withdraws the chunk-01 PASS. It reports 360/360 worker
  `run.log` files with `ModuleNotFoundError: numpy._core._multiarray_umath` under
  `Python 3.10 from /usr/bin/python3`, and 0 worker successes. It records exception
  class and interpreter only, as authorised.
- The a02 root seal manifest `captures/attempt-02/SHA256SUMS` hashes to `78f79fbe…`.
- The chunk-02 seal manifest hashes to `60818f54…` and lists exactly three files: the
  two node files and `retry_ledger.json`. This confirms that chunk 02 was admitted and
  that no campaign file exists.

## W1–W6

| Item | Finding |
|---|---|
| **W1 start tag** | **Correct for this launch.** `D3B_START_TAG` must be 01..14; roster tags are never renumbered. Tags before the start tag are verified read-only (`sha256sum -c --strict`) in this root or in `D3B_PRIOR_ROOT`; nothing is written to the earlier root. The skip records `chunk_roots.json` (tag → root, state, seal). The guard fails closed with STOP 84 on a missing or bad seal. On the assumed path the start tag is `01`, so the skip branch is not used. **Gap for any later start tag > 01:** the skip checks only that a seal is internally consistent. It does not check that the seal is the *expected* one, or that the chunk is valid. With `D3B_START_TAG=02 D3B_PRIOR_ROOT=<a02 root>` it would accept the **INVALID** a02 chunk 01, because that chunk's seal verifies. `start_supervisor.sh` cannot pass `D3B_PRIOR_ROOT` (it runs under `env -i`), so the gap cannot be triggered through the launcher. Before any future start tag above 01, add an explicit expected-seal allowlist that excludes chunks marked invalid. |
| **W2 PATH** | **Correct.** `export PATH="$(dirname "$PY"):$PATH"` (wrapper line 36) comes before the first `python3` (the affinity probe, line 66) and before the `taskset` re-exec, and it survives the re-exec. Workers inherit it. |
| **W2 real worker** | **Run and recorded.** `captures/w2/w2-result.json` shows: rc 0, `success: true`, interpreter `/data1/zli538/paperb_d3a_20261129/venv/bin/python3` (3.11.12), wall 1.725 s. It used the sealed a02 `digits_mlp__s6201/node/train.py` (`4c0692ba…`), checked by `cmp`. Stderr is empty; the 41 bytes of stdout stay on Ada, recorded by hash only. This directly clears B0. **But it did not run in the exact wrapper environment.** It ran in a hand-built shell that kept the inherited PATH tail, without `taskset 64-79`, without `CUDA_VISIBLE_DEVICES`, outside the `env -i` allowlist and the systemd scope, and by direct `python3 train.py` rather than through the harness worker. It also covers one of seven nodes. → Condition C3. |
| **W3 HF cache** | **Correct.** The wrapper unsets `HF_HUB_CACHE HUGGINGFACE_HUB_CACHE TRANSFORMERS_CACHE` after `HF_HOME` is set, and `env -i` never passes them. |
| **W4 ledgers** | **Valid but not wired.** Both prepared ledgers pass the reviewed `check_retry_ledger` with `infra_attempts = 2` (prior `a02` `infrastructure_lost`, job `d3b-prod-20261208-a-a02`, `job_record_sha256` `534360ac…`, the sealed a02 `driver.log`; current `a03`). Receipt identity and chunk identity match the a02 launch records (manifest `e3a6db2b…`, seeds, A3/A5, `digits_mlp`). **However, the wrapper still calls `$R/make_launch.py`, which always writes `attempts: [{"attempt_id": "a03", "state": "current"}]`.** Nothing installs the prepared ledgers. On the assumed path, tags 01 and 02 would record `infra_attempts = 1`. → Condition C2. |
| **W5 tokenizers** | **PASS, verified.** `tokenizers-expected.json` matches the smoke receipt (`3774fc4e…`, case 1 `tokenizers`): repo, revision, subfolder and per-file sha256 for all six entries. `w5_tokenizer_check.py` uses the same file selection as `d3b_smoke.snapshot_tokenizers` (top-level `TOKENIZER_FILES` matches under `snapshots/<rev>[/<subfolder>]`). The recorded run on `…/paperb_p4_phase2_20261206/assets/hf/hub` is 6/6 PASS, with nothing missing, unexpected or different. So the production `HF_HOME` gives byte-identical tokenizer files to those the smoke exercised; no `HF_HUB_CACHE` override is needed. |
| **W6 env -i** | **Correct in design.** The generated launcher passes only `PATH` (system dirs), `HOME`, `USER`, `LOGNAME`, `SHELL`, `LANG`, `TMPDIR`, `XDG_RUNTIME_DIR` (needed by `systemd-run --user`), `HF_HOME`, the two offline flags, `PYTHONDONTWRITEBYTECODE`, `CUDA_VISIBLE_DEVICES`, `TORCH_HOME=<run>/cache/torch` and `D3B_*`. It passes no `*TOKEN*`, no foreign HF cache, and no `CUBLAS`/`TRITON`/`NVIDIA_*`/`CUDA_HOME`. It refuses a sealed root or an existing session, and checks the UUID-to-index match and that the card is empty. The UUID is in the supervisor's exec environment, so the reviewed job-CUDA check is satisfied as in a02. **However,** the dry run was `--prepare-only`: nothing executed under `env -i`. It also recorded wrapper sha `a60ea502…`, while the committed wrapper is `bf32f6e4…` (the last commit changed W1 after the dry run). → Conditions C4 and C5. |

**Nothing bypassed.** Compared with the rejected attempt-03 candidate (`5a88a670`), the
committed diff adds:
- the `PATH` export;
- the HF unsets;
- the start-tag skip with seal verification;
- `chunk_roots.json` bookkeeping.

The reviewed entry, gate, `job_gpu` checks, CPU and card leases, scope, code pin, preflight
and per-chunk `[ ! -e "$OUT" ]` are unchanged.

**Held time.** `TOTAL_HELD=${D3B_PRIOR_HELD:-0.616072}`. `env -i` cannot pass
`D3B_PRIOR_HELD`, so the default applies. The default is attempt 01 (0.0203 h) plus all of
attempt 02 (0.556770 + 0.039002 h), as the signed note requires. The 45-hour report falls
at an attempt-03 total of 44.383928 h. The W2/W5/W6 checks took no card lease.

## The synthetic-worker gap: real paths the smoke did not exercise

The official smoke used synthetic workers and fixture prompts. These production paths
have not been exercised end to end in the D.3b environment:

1. **Real T0 worker runs through the harness `local_worker`**, under the wrapper's
   `PATH`/`PYTHONPATH` (audit shim plus the cp311 overlay, which is visible to workers by
   the signed note), `taskset 64-79`, the 20 GiB scope, and an inherited
   `CUDA_VISIBLE_DEVICES`. W2 now covers `digits_mlp` once, outside that envelope.
2. **The other six nodes' workers and data.** The `openml_*` nodes read the
   manifest-pinned `data_cache_root` (`/data1/zli538/paperb_d3a_20261129/work/data_cache`)
   and may import packages that `digits_mlp` does not. None has run in the D.3b
   environment.
3. **The harness success/metric parse.** The chunk entry exits rc 0 even when every worker
   fails, which is how a02 chunk 01 "passed". Nothing in the reviewed entry stops a chunk
   with 0 successful runs.
4. **Proposer and sidecar under `env -i`.** `LD_LIBRARY_PATH` and any other inherited
   loader setting are now dropped. The pinned `llama-server` binary (CUDA build) and the
   P.4 torch must load their libraries without them. A failure would be loud (STOP 82/83),
   but it would cost an attempt.
5. **`git fetch origin main` under `env -i`** (no `SSH_AUTH_SOCK`), plus the P4
   `pytest` suite and the authority preflight. A failure would be loud (STOP 71/73/75)
   but avoidable.
6. **A5 forecasts on real campaign prompts.** These go through
   `serialize_view`/`fit_history` truncation with real ledger history, are longer than the
   fixture prompts, and go through the `PromptTooLong` path and the prompt-level fallback.
   The note's STOP at more than 1 % fallback guards this, and it cannot be pre-tested
   without a campaign.
7. **Real E1/E2 forecast mixing and E2 reuse across 20 budget steps,** and the real
   manager on real nodes, at scale. The smoke covered single cases. This also cannot be
   pre-tested; the per-chunk checks and the signed STOPs apply.

Items 1–5 can be checked cheaply before launch (C3, C4). Items 6–7 are covered by the
signed STOP rules. Item 3 needs a reporting rule: after each sealed chunk, Compute reports
the count of worker successes per campaign (counts only) and halts before the next chunk
if any campaign has zero successful worker runs.

## If the author picks otherwise

- **§10 STOP for a02 chunk 01.** D.3b is reported as `not_run: stopped`, with the STOP
  record and coverage counts (rev 7 §10). **No attempt 03** runs unless an author remedy
  row authorises one. A remedy row would define the re-run and its disclosure. Chunk 01's
  ledger entry would follow that row, not `infrastructure_lost`. The W4 tag-01 ledger
  would then be wrong as prepared, while tag 02 (a pre-campaign §3.1 loss) is unaffected.
  The wrapper could serve a remedy re-run unchanged at `D3B_START_TAG=01`.
- **§3.1 but no a02 ledger entries (waiver).** Launch with the current `make_launch.py`
  (`infra_attempts = 1`), and record the waiver and the disclosure.

## Pre-launch conditions (all are cheap; none touches signed code)

- **C1.** The author/coordinator row classifying a02 chunk 01 (§3.1 is assumed above),
  and the coordinator's confirmation of chunk 02 as §3.1.
- **C2.** Install the W4 ledgers for tags 01 and 02. For example, add `--retry-ledger FILE`
  to `make_launch.py`. It must:
  - refuse unless the ledger's chunk identity equals the generated one;
  - refuse unless its last entry is `{"attempt_id": "a03", "state": "current"}`.
  
  The wrapper passes the flag only for those two tags. Because this changes host tooling,
  have the small diff re-reviewed, or record a coordinator waiver (see "If the author
  picks otherwise").
- **C3. Remaining W2 condition.** W2 has run and is recorded, but not in the exact
  wrapper environment. Before launch, re-run `w2_worker_check.sh` (rc and `success` only)
  under:
  - the generated `env -i` allowlist;
  - the wrapper's `PYTHONPATH`/`HF_*`/`AR_HARNESS_ROOT` exports;
  - `taskset -c 64-79`;
  - `CUDA_VISIBLE_DEVICES` set to the launch UUID, with no unset.

  Do this **for each of the seven roster nodes**, from their staged node files (CPU only,
  no campaign, no GPU lease), and record `w2-result.json` per node.
- **C4.** One `env -i` service check with the same allowlist:
  - `ldd` on the pinned `llama-server` shows no "not found";
  - the P4 interpreter imports torch, and `torch.cuda.is_available()` on the leased UUID
    succeeds;
  - one `D3B_PREFLIGHT_ONLY=1` pass of the bf32f6e4 wrapper in a scratch root (not the
    production root, because of the `PREFLIGHT_ONLY_DONE` guard), covering `git fetch`,
    the authority preflight, namespaces and the analysis suite.
- **C5.** The host copies in the launch directory must be byte-identical to this branch:
  wrapper `bf32f6e4c4a08fdc5f6c5e65da67424433cc5a1a1d961e6a5d03307a5ee4be28` (mode 755)
  and `start_supervisor.sh`
  `e51c777b2988898abe830b12bc0ed4478991d1dd0c37819a0f196983e24ed3f7`. Check that
  `launch-env-names.txt` records the wrapper sha `bf32f6e4…`.
- **Per chunk while running:** report worker-success counts per campaign. Halt and report
  before the next chunk if any campaign has 0 successful runs.

## Launch command (after C1–C5)

Pick an empty RTX 6000 Ada card at launch time. `start_supervisor.sh` refuses a
non-empty card, a mismatched index/UUID, a sealed or existing root, and an existing
session. The command, with `<INDEX>` and `<UUID>` for the chosen card:

```bash
cd /data1/zli538/paperb_d3b_attempt03_prep_20261209/scripts   # holds bf32f6e4 wrapper + e51c777b launcher
D3B_SESSION=d3b-prod-20261208-a-a03 bash start_supervisor.sh --prepare-only \
  <INDEX> <UUID> /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03 a03 01
# check launch-env-names.txt: wrapper_sha256=bf32f6e4…, start_tag=01, the chosen UUID; then:
D3B_SESSION=d3b-prod-20261208-a-a03 bash start_supervisor.sh \
  <INDEX> <UUID> /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03 a03 01
```

You can skip the `--prepare-only` step and run the second command directly; it writes
the same `launch-env-names.txt`. If you run the prepare-only step first, it leaves only
`supervisor_env.sh`, `launch-env-names.txt` and empty subdirectories in the root, and no
marker file. The guard therefore allows the real launch into that same root, which
regenerates both files. Do not delete anything under `paperb_d3b_prod_20261208/`.

Expected effect:
- a fresh root, `a03`, starting at tag 01;
- held total starting at 0.616072 h;
- the supervisor `exec`ed under `env -i` with the UUID at exec.

FINAL VERDICT: ACCEPTED WITH PRE-LAUNCH CONDITIONS C1–C5 (W1–W3, W5 correct and W2/W5 recorded PASS; W4 ledgers valid but not wired into make_launch; W2 must be repeated in the exact env -i/taskset/CUDA envelope for all seven nodes; env -i service and preflight check; host wrapper bf32f6e4) — not yet cleared to launch @ a2531afbda07abb9dfcfcd9f1b086a1b43c21db8
