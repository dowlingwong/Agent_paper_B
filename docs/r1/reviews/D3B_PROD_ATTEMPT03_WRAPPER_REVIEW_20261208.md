# D.3b production: chunk-02 stop, attempt-03 wrapper, R1–R5 closure (independent tier-E review)

**Reviewed.** `compute-20261208-d3b-prod-launch` @
`4a7f0ef17a9cee6f0627da1a7051198400869f83`
(`docs/r1/reports/d3b_prod_launch_20261208/`) and report 118 (`coord/compute`
`f43e0f2c2`). Previous review: `review-20261208-d3b-attempt01-claude` @ `f9176098`.
**Authority.** Signed note `d3b_20261208.md` (`3410b8dd…`), rev 7 §§3.1 and 10,
reviewed entry at `ee80538c`, and `PROTOCOL.md`/campaign manifest at `ee80538c`.
The smoke receipt (`3774fc4e…`) and env receipt (`7aa7918a…`) are on main.
**Method.** I worked from a fresh clone of committed bytes and ran nothing on a host.
For worker health in chunk 01, I counted only the `success=` flags and run durations in
the committed `captures/attempt-02/logs/01-A3-digits_mlp.log`. I read no metric value,
score, label or sealed payload. There were no metric values to read: every `metrics`
field is `{}`.

## Blocking finding (B0): every chunk-01 worker run failed

The committed chunk-01 log has 360 worker-run lines:
`trial-N: run_command finished in <t>s; success=False metrics={}`.
- **Failures:** 360 of 360.
- **Run time:** min 0.1 s, median 0.1 s, max 0.6 s.
- **D.3a comparison:** the same harness and node log on main
  (`docs/r1/reports/d3a_ada_20261129/p7/result/run-s6301.log`) has 116
  `success=True metrics={'val_auc…` and 22 `success=False`. Its successful runs take
  about 1.1–44 s.
- **Earlier occurrence:** a 0.1 s `success=False metrics={}` on every run is the
  worker-environment failure signature recorded for S2-C4
  (`docs/r1/proposals/S2_M3_CLUSTER_HANDOFF_20261116.md`, "Fix E, worker environment").

**Probable cause.** This is the same class of defect as chunk 02: an environment
setting inherited by default. The D.3a production drivers put the campaign venv on
`PATH`:
- `docs/r1/reports/d3a_launch_stop_20261129/records/production_driver.sh:144`
  has `export PATH="$(dirname "$PYTHON"):$PATH"`.
- `d3a_ada_20261129/p7/run_p7_ada.sh:101` has `export PATH="$VENV/bin:$PATH"`.

Neither the attempt-02 wrapper nor the attempt-03 wrapper sets `PATH`. The harness
worker runs `python3 train.py`, so `python3` resolves to whatever the inherited
(tmux-global) `PATH` gives. The same-job smoke used synthetic workers, so it never
exercised a real T0 worker in this environment. Compute must confirm the cause from one
sealed worker stderr in chunk 01, recording the exception class and interpreter path only.

**Consequences.**
1. Report 118 and `CHUNK_LOG.md` call chunk 01 "PASS (18/18 complete)". Its rc is 0,
   but its 360 charged worker runs all failed. **It cannot be kept as a valid A3
   result** without a coordinator/author decision. The decision has two sides:
   - **Rev 7 §10** makes "a worker `runtime_error` other than the two proposal-induced
     classes" a STOP, and also a pooled stage failure rate above 18.53 %. This chunk's
     rate is 100 %.
   - **§3.1 item 1** counts losses "because of the … host" as infrastructure failures.
     A launcher `PATH` defect is a host-side cause. Under that reading the whole chunk
     is lost and re-attempted, and nothing from it enters any table.
   
   The worker failures are not caused by any proposal. I lean to the §3.1
   (infrastructure) reading. The STOP is written explicitly for worker runtime errors,
   though, so this needs an explicit author/coordinator row, not a Compute call.
2. Chunks 02–14 would fail in the same way. **Attempt 03 must not launch** with the
   current wrapper.
3. 372 manager calls and 388,641 prompt tokens were spent on campaigns whose runs all
   failed. No outcome information about arm quality was produced: no metric exists.

## (1) Chunk 02 (A5/digits_mlp, attempt a02): classification

**For a protocol STOP.**
- Unlike attempt 01, chunk 02 was admitted. `campaign_chunk` passed `learned_factory`,
  `run_chunk` created the chunk directory and `retry_ledger.json`, and the factory staged
  `campaigns/digits_mlp__s6201/node/{train.py,benchmark.py}`. The stop was then raised
  inside the reviewed A5 controller construction (`adapter.py:402`,
  `pool_tokenizers(local_files_only=True)`).
- `PROTOCOL.md` binds "all six staged tokenizer imports" to the environment. The process
  ran in an environment where that binding did not hold, which is arguably a §10
  "mismatch against the recorded Ada direct route".
- This is the second operator-environment defect in one evening (and B0 is a third), so
  treating every such case as infrastructure needs care.

**For a §3.1 infrastructure failure.**
- `run_real_campaign` was never called (`campaign_chunk.py:249` raises inside `factory`
  before line 262). There was no manager call, proposal or worker run, and no outcome
  information.
- The cause is a host environment value: the tmux-global `HF_HOME` of another account.
  No signed pin, code, deployment, roster, record or receipt differed, and preflight
  passed.
- The reviewed code failed closed, offline, before any tokenizer was used. Nothing was
  served with a wrong tokenizer.
- §3.1 item 3 explicitly covers "anything else lost to infrastructure inside a chunk":
  the whole chunk is re-attempted in a new directory.

**What the record supports.** A §3.1 host-environment infrastructure failure, not a
protocol STOP. The difference from attempt 01 is that this was an **admitted chunk
attempt**. Under the reviewed accounting (`evidence_accounting.check_retry_ledger`), its
re-attempt should carry `a02` as a prior `infrastructure_lost` entry with a sealed
`r1_d3_infrastructure_loss/v1` receipt, giving `infra_attempts = 2`. The committed
`make_launch.py` always writes `[{"attempt_id": <a>, "state": "current"}]`, which would
record 1. Either encode the loss, or have the coordinator explicitly accept 1 with
disclosure (see W4).

Missing evidence: the chunk-02 seal manifest (`60818f54…`) and the attempt-02 root seal
manifest (`78f79fbe…`) are not committed. The STOP note says the chunk tree holds "only"
the two node files, but `run_chunk` writes `retry_ledger.json` first. Commit both
manifests; they contain no campaign data.

## (2) The attempt-03 wrapper (`5a88a670…`) against attempt 02 (`e48015ed…`)

The committed `attempt-02-vs-attempt-03.diff` matches the two scripts. It makes four
changes, all host-side:
- an explicit `D3B_RUN_ROOT`/`D3B_ATTEMPT` with a sealed-root refusal (placed before
  `mkdir`/`exec >>`, so it is correct);
- `export HF_HOME=/data1/zli538/paperb_p4_phase2_20261206/assets/hf`;
- the held-hours total starts at `D3B_PRIOR_HELD:-0.616072`;
- comments.

No reviewed check is touched.

**W1 (blocking): it does not resume at chunk 02.** The loop still runs all 14 roster rows
from `N=1`. Attempt 03 would **re-run chunk 01 (A3/digits_mlp)** in the new root, making
a second complete execution of a chunk that was not lost. That contradicts the plan
(report 118: "replay chunk 02 and continue 03–14") and rev 7 §3.1, which re-attempts only
the lost chunk. It would also create a selection opportunity. B0 now reopens chunk 01
anyway, but whichever chunks are re-run, the start chunk must be explicit:
- add `D3B_FIRST_CHUNK`, keeping each row's roster tag and number;
- refuse unless each earlier chunk's sealed result exists with its recorded seal digest,
  or the coordinator's row names it lost;
- write that mapping into the run record so the audit admission takes each chunk from
  the right root.

**W2 (blocking): `PATH` is not set (B0).** Add `export PATH="$(dirname "$PY"):$PATH"`,
as the D.3a production driver does. Before launch, also run a real one-worker T0 check of
`digits_mlp`'s unmodified `train.py` in the exact wrapper environment, outside any
campaign, and record rc and `success=True`.

**W3 (required): set the hub cache override, not only `HF_HOME`.** `huggingface_hub`
resolves `HF_HUB_CACHE`, then `HUGGINGFACE_HUB_CACHE`, before `HF_HOME/hub`. An inherited
`HF_HUB_CACHE` would override the fix. Add
`unset HF_HUB_CACHE HUGGINGFACE_HUB_CACHE TRANSFORMERS_CACHE`. The reviewed P.4 launcher
does the same (`p4_phase2_launch.py:573–574` sets `HF_HOME=assets/hf` and pops
`HF_HUB_CACHE`).

**W4 (required): chunk-02 retry ledger.** Encode `a02` as `infrastructure_lost` with a
loss receipt for chunk 02 (and for any other re-attempted chunk), or obtain an explicit
coordinator waiver.

**Tokenizer bytes: the premise is half right.**
- The env receipt was produced with `HF_HOME=…/paperb_p4_phase2_20261206/assets/hf`
  (`d3b_env_receipt_launcher_20261208/RECORD.md:91`). It records only class, length and
  vocab size for the six tokenizers.
- The official smoke **did not** use that cache. It used
  `HF_HUB_CACHE=$(realpath /data1/zli538/paperb_p4_20261129/runs/p4-fix2-labelfree-20261129-g/hf/hub)`
  with the same `--tokenizer-cache` (`run_smoke_20261208c.sh:11,24`). The smoke receipt
  (case 1 `tokenizers`) records the per-file sha256 for all six snapshots at the pinned
  revisions.
- The production entry does not check tokenizer bytes; the smoke and env receipt are
  the only records.
- Pinned Hub revisions should give identical files in both caches, but this is not
  verified.

**Required before launch (W5).** Run a read-only check, recorded in the attempt-03
record:
- hash every top-level `TOKENIZER_FILES` match under
  `$HF_HOME/hub/models--<repo>/snapshots/<rev>[/<subfolder>]` for the six `POOL` entries,
  exactly as `d3b_smoke.snapshot_tokenizers` does;
- compare the hashes with the smoke receipt's `file_sha256`, and class/len/vocab_size
  with the env receipt;
- if any hash differs, use the smoke's cache via `HF_HUB_CACHE` instead.

**Held-time accounting.** The default 0.616072 h equals attempt 01 (0.0203 h) plus
attempt-02 `usage.json` (0.556770 + 0.039002), as R4 asks. The 45-hour report falls at an
attempt-03 total of 44.383928 h. With W1, `usage.json` `chunks_done` should count chunks
actually run, or carry the start offset.

**Sealed-root guard.** It refuses `PREFLIGHT_ONLY_DONE`. So a `D3B_PREFLIGHT_ONLY=1` pass
must use a different root from the production launch, or the production launch will
refuse. Do any preflight-only pass in a separate root.

**Minor (not new).** `PROTOCOL.md` says to launch the campaign parent "through
`job_gpu exec`". Both wrappers start `campaign_chunk` under `systemd-run … taskset`
instead. The entry's own `verify_services` runs `leased_environment` and `check_job`
in-process, so the reviewed checks still run. Disclose the difference, or wrap the
command with the guard.

## (3) R1–R5 closure

| Item | Status |
|---|---|
| R1 logs, manifest | **Closed.** Fresh clone: top `SHA256SUMS` 57/57 OK. The four missing logs and the attempt-01 proposer/probe/launch/props/observed files are committed. The `driver.log` seal delta is explained, and `head -n -1` reproduces the attempt-01 seal entry `59ab0638…`. `SHA256SUMS.launch-117` is kept as history; its 4 mismatches are the files that were updated, as stated. |
| R2 attempt-01 driver | **Closed.** `…sh.attempt-01` `fb9c380f…`. The committed diff regenerates exactly from the two scripts. The changes are host-side only (late export removed, `GPU_ENV` pinned card, overrides, held-time start, status fields). `make_launch` differs only by `--attempt`. |
| R3 read-only, guard, command | **Closed with caveats.** The guard is present and placed correctly. `chmod` is a host claim I cannot verify. The attempt-02 command is a disclosed reconstruction. |
| R4 held time | **Closed.** 0.616072 h prior, threshold at 44.383928 h. |
| R5 disclosures | **Closed.** Three preflight STOPs disclosed (73, 75, 75); `preflight_authority.py` is in the README table. |

The two chunk-02 seal manifests (see (1)) are new evidence gaps, not R-items.

## (4) Other inherited-environment dependencies in the A5/A3 path

- **Campaign process** (D.3a venv, no torch):
  - Hub cache resolution reads `HF_HUB_CACHE`, `HUGGINGFACE_HUB_CACHE` and `HF_HOME`,
    and falls back to `XDG_CACHE_HOME` or `HOME` only when `HF_HOME` is unset.
    `HF_HOME` is now set, so `XDG_CACHE_HOME`/`HOME` are neutral for the hub; unset the
    first two (W3).
  - `AutoTokenizer.from_pretrained` receives a local snapshot path, so
    `TRANSFORMERS_CACHE` is not consulted. Unset it anyway.
  - `HF_HUB_OFFLINE` and `TRANSFORMERS_OFFLINE` are set by the wrapper.
- **Workers:** `PATH` is the live defect (B0/W2). The data cache is manifest-pinned
  (`data_cache_root`), so it does not depend on `HOME`. `AR_HARNESS_ROOT` is set and
  thread variables are unset.
- **A5 sidecar** (P.4 venv):
  - It loads the base and artefacts from explicit paths. Its health digest matched in
    a02 even with the foreign `HF_HOME`, so it does not depend on the hub cache.
  - It inherits `TRITON_CACHE_DIR`/`HOME` (Triton compile cache only) and any inherited
    numerics variables (`NVIDIA_TF32_OVERRIDE`, `CUBLAS_WORKSPACE_CONFIG`,
    `CUDA_LAUNCH_BLOCKING`, `TORCH_*`/`PYTORCH_*` other than the unset
    `PYTORCH_CUDA_ALLOC_CONF`).
- **Required (W6):** log at start the supervisor's values for `PATH`, `HOME`,
  `XDG_CACHE_HOME`, `HF_*`, `HUGGINGFACE_*`, `TRANSFORMERS_*`, `TOKENIZERS_*`, `TORCH*`,
  `PYTORCH_*`, `CUDA_*`, `NVIDIA_*`, `CUBLAS_*` and `TRITON_*`, with no secrets
  (exclude `*TOKEN*`). Unset any numerics variable that is present and disclose it.
  Better: start the supervisor from `env -i` with an explicit allowlist (`HOME`, `USER`,
  `LOGNAME`, `PATH`, `CUDA_VISIBLE_DEVICES`, `D3B_*`), so nothing from another user's
  tmux global environment reaches any process.

## Launch decision

**Compute may not launch attempt 03 now.** Before any launch:
1. Diagnose B0 from one sealed chunk-01 worker stderr (exception class and interpreter
   path only).
2. Get a coordinator/author row classifying attempt-02 chunk 01: §3.1 host-environment
   loss with a whole-chunk re-attempt, or §10 STOP.
3. Get the coordinator's confirmation of chunk 02 as §3.1.
4. Revise the wrapper for W1–W6 and have it re-reviewed. W1–W3 and W6 are short shell
   changes; W4 touches `make_launch.py`.
5. Record the W5 tokenizer hash check and the W2 real-worker check.
6. Commit the chunk-02 and attempt-02 root seal manifests.

If the coordinator classifies chunk 01 as an infrastructure loss, attempt 03 would then
start at chunk 01, re-attempting chunks 01 and 02 with ledger entries for `a02`, with a
fresh root and `D3B_ATTEMPT=a03`. The exact command is to be fixed in the revised
wrapper's record, not here.

FINAL VERDICT: NOT ACCEPTED — attempt 03 blocked (B0: all 360 chunk-01 worker runs failed in ≤0.6 s with empty metrics, probable un-set PATH; W1 wrapper re-runs chunk 01; W2–W6 required); chunk-02 stop is supportable as a §3.1 host-environment infrastructure failure; R1–R5 closed @ 4a7f0ef17a9cee6f0627da1a7051198400869f83
