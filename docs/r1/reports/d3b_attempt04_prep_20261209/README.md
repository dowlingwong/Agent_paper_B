# D.3b attempt 04 preparation — resume at tag 08

**Task.** `compute/20261208-01`, section "Attempt 03 stopped at chunk 08 admission (9 Dec 11:30) —
prepare attempt 04 from tag 08" on `origin/coord/coordinator`
(`tasks/compute/20261208-01-d3b-priority.md`). **Prepared, not launched.** No campaign, no GPU
card lease, no paid call, no label read. The coordinator routes the review; attempt 04 starts only
after it is accepted.

**Base.** `origin/main` `c153e904c4af51d62a321a460ac2c1302f5a99ba` (Step5 merge; the launch
inputs are unchanged from `d2ec5175c`). Queue `origin/coord/coordinator` `0d27ffef5`. Report
parent `origin/coord/compute` `6183df06a` (report 134). Task branch
`compute-20261209-d3b-attempt04-prep`.

## Why

Attempt 03 (`run-20261208a-attempt-03`) sealed chunks 01–07 and then stopped at **chunk 08
admission**: `STOP code=79`, "the pinned RTX 6000 Ada card is not empty at admission" (card 5
held by a foreign process). It consumed no chunk-08 directory, campaign, call or held time; the
root `STOP.json` and seal are intact. The coordinator classified this as a rev 7 §3.1 host-caused
admission failure, not a chunk STOP. Attempt 04 continues from roster tag 08 with a fresh root.

## Changes (four card items)

Reviewed base bytes:
`docs/r1/reports/d3b_attempt03_conditions_20261209/scripts/run_d3b_prod_20261208a.sh`
sha256 `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2`, and
`docs/r1/reports/d3b_attempt03_prep_20261209/start_supervisor.sh`
sha256 `e51c777b2988898abe830b12bc0ed4478991d1dd0c37819a0f196983e24ed3f7`.
Diffs: `captures/wrapper.diff`, `captures/start_supervisor.diff`.

1. **`D3B_PRIOR_ROOT` crosses `env -i`.** `start_supervisor.sh` validates an absolute existing
   directory and emits it in the generated `supervisor_env.sh`. It also emits
   `D3B_PRIOR_HELD`, which the reviewed W1 note recorded as impossible before; attempt 04 must
   start from the sealed attempt-03 held total `7.368906 h`, not the wrapper default `0.616072 h`.
   The wrapper refuses a `D3B_PRIOR_HELD` that differs from the prior root's `usage.json`
   (`STOP 84`).
2. **Expected-seal allowlist for earlier chunks.** `expected_seals.json` lists the full
   `SHA256SUMS` seal of attempt-03 chunks 01–07. For any `START_TAG > 01`, each earlier chunk is
   located in the new root or in `D3B_PRIOR_ROOT`, its `sha256sum -c --strict` must pass, and its
   seal must equal the allowlist entry. A missing file (`3`), missing tag (`4`), invalid entry
   (`5`) or different seal is `STOP 84`. This closes the W1 gap in
   `D3B_PROD_ATTEMPT03_WRAPPER_RECHECK_20261209.md`. `chunk_roots.json` now records
   `source: prior_root|current_root` and `prior_root` per skipped chunk.
3. **Card admission without a busy-card STOP.** `start_supervisor.sh` accepts
   `GPU_INDEX=any GPU_UUID=any`: it selects the first RTX 6000 Ada with no compute PIDs and
   `memory.used <= 256 MiB`, logs every check to `logs/launcher-card-wait.log`, and sleeps and
   re-checks every `D3B_CARD_WAIT_SECONDS` (default 60) when none is empty. There is no walltime
   STOP. The wrapper's chunk admission now **waits** for its leased card instead of `STOP 79`;
   it re-checks the lock after `flock` and logs `card_wait` at the same interval. Lease and all
   isolation checks are unchanged.
4. **a03 tag 08 loss provenance.** `ledgers/retry-ledger-08.json` records attempt `a03` for tag
   08 (`A5`/`openml_credit_approval`) as `infrastructure_lost` with the attempt-03 `driver.log`
   hash `738a830c970e5528aad651329bcec2a3794db419829a743789367acd3095d902`, and `a04` as
   current. The wrapper installs it for tag 08 through the reviewed
   `make_launch.py --retry-ledger` path; the signed campaign code re-validates it with
   `check_retry_ledger`. The exact generation command and the sealed-file hashes are in
   `captures/ledger-provenance.txt`; the reviewed launcher's stdout is in
   `captures/make-launch.stdout.txt` (`attempts: 2, installed: true`, rc 0).
   **Seal quirk (pre-existing, disclosed).** `seal_dir "$RUN"` writes the `sealed …` status line
   to `driver.log` *after* computing the root `SHA256SUMS`; the root manifest entry for
   `driver.log` is `bfd6ec20…` (the file before that line) and the current file is `738a830c…`.
   The a02 root has the same pattern (manifest `34735b5c…`, current `534360ac…`), and the
   accepted a02 ledger used the current-file hash. This does not affect the chunk seals, which
   are computed outside the chunk directory and verify clean; the allowlist uses those chunk
   seals. The tag-08 ledger follows the accepted a02 convention (current sealed file), and this
   is recorded for the reviewer rather than silently repaired.

## Card-selection interpretation (please confirm at review)

The signed note says "run the 14 chunks sequentially, one card at a time, on any RTX 6000 Ada
card that is empty at that chunk's admission". The reviewed PROTOCOL also says the job supervisor
is started with **one leased GPU UUID in its environment at exec**, and `job_gpu` verifies
`/proc/<pid>/environ` for every PID in the job tree. A mid-attempt switch of
`CUDA_VISIBLE_DEVICES` would therefore fail the signed isolation check unless each chunk became
a separate job root.

This preparation takes the conservative reading: **one card per attempt**, chosen at launch from
any card empty at that moment; if the chosen card is occupied at a later chunk admission, the
wrapper waits and re-checks (no STOP), rather than re-executing the job on another UUID. This is
the smallest change that removes the observed STOP and preserves the signed single-UUID binding.
If the coordinator requires **per-chunk** card selection, that is a larger reviewed change (a
per-chunk wrapper re-exec or an outer per-chunk supervisor), not included here. The review should
state which reading it accepts.

## Dry-run evidence (Ada `ucrtasl`, 9 Dec 08:38–08:40Z)

All runs used the modified scripts in `/data1/zli538/paperb_d3b_attempt04_prep_20261209/scripts/`
and the reviewed preflight. None acquired a GPU lease or started a campaign. `D3B_SKIP_ONLY=1`
is an engineering hook (default off) that processes and verifies only the earlier chunks and
exits before the first live chunk.

| Capture | What it shows |
|---|---|
| `captures/valid-resume/` | `start_supervisor.sh --prepare-only any any … a04 08` selected card 1 (`GPU-aa340032…`), passed the full preflight (code pin `ee80538c`, authority, 40/203 rehash, namespaces, frozen analysis suite), verified chunks 01–07 against the allowlist, and exited before tag 08. `chunk_roots.json` has 7 entries with `source: prior_root` and the exact seals. |
| `captures/void-a02-resume/` | The **void** attempt-02 root is rejected at tag 01: `STOP 84`, seal `6d0d6a16…` differs from accepted `fc41de33…`. This is the W1 gap closed with real bytes. |
| `captures/missing-entry-resume/` | An allowlist with tag 07 removed is rejected at tag 07: `STOP 84`, "no accepted-seal allowlist entry". |
| `captures/wait-all-busy*` | With a test-only `nvidia-smi` stub (`captures/stub-nvidia-smi.sh`) reporting all eight cards occupied, the launcher logged six `no_empty_card` checks at 1 s intervals and never STOPped; the test harness alone ended it (`timeout`, rc 124, recorded in `wait-all-busy.rc`). |
| `captures/make-launch-a04-tag08.json`, `captures/make-launch.stdout.txt` | The reviewed `make_launch.py` accepted `ledgers/retry-ledger-08.json` for tag 08 with `attempts: 2, installed: true` (rc 0). |
| `captures/ledger-provenance.txt` | Exact tag-08 ledger command and the sealed a03 `driver.log`/manifest hashes. |
| `captures/syntax.txt`, `captures/hashes.txt` | `bash -n` clean; base/modified hashes. |

The valid-run wrapper was `294f0e7be185a3f050b6400b4b17511a50da0c54b40dab457b9bc6289e9767dd`
and the launcher `f8f732811f013898a3c5347dc6bf93471fcb669bdfa1b26fc38b715e8a1ec0a8`.

## Install and launch after review (do not run before acceptance)

```bash
# 1. Install the reviewed bytes on Ada (already staged in the prep directory for the dry run).
cp /data1/zli538/paperb_d3b_attempt04_prep_20261209/scripts/{start_supervisor.sh,run_d3b_prod_20261208a.sh,expected_seals.json} \
   /data1/zli538/paperb_d3b_prod_20261208/scripts/       # or launch from the prep scripts dir
install -m 600 /data1/zli538/paperb_d3b_attempt04_prep_20261209/ledgers/retry-ledger-08.json \
   /data1/zli538/paperb_d3b_prod_20261208/auth/retry-ledger-08.json
# 2. Fresh root, attempt a04, start tag 08, prior sealed attempt-03 root and held total.
cd /data1/zli538/paperb_d3b_attempt04_prep_20261209/scripts
D3B_PRIOR_ROOT=/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03 \
D3B_PRIOR_HELD=7.368906 \
bash start_supervisor.sh any any \
  /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04 a04 08
```

`D3B_SESSION` defaults to `d3b-prod-20261208-a-a04`; the launcher refuses an existing session or
a sealed/existing root. The wrapper re-verifies the prior seals and the tag-08 ledger before any
campaign, and the 45-hour reporting threshold remains in force from the sealed prior total.

## Safety and disclosure

- No production chunk, campaign, GPU lease, paid request or label read in this preparation.
  The dry-run preflight is label-free; the skip-only path never enters a chunk. The reviewed
  preflight does take the **CPU** lease (`cpus-64-79.lock`, fd 8) for its short run; no GPU
  lease is taken.
- The test-only `nvidia-smi` stub was used only with `PATH` overridden in the dry run; it is not
  installed anywhere used by production.
- No key, token, credential, metric or outcome value is in this branch.
- The `prepare_retry_ledger.py` copy is the reviewed attempt-03 tool, unchanged; it wrote the
  tag-08 ledger by reading the sealed attempt-03 root and writing only under the prep directory.

## Review verdict

**INDEPENDENT PRE-REVIEW: ACCEPTED WITH MINORS** (`attempt04-reviewer`, anchor
`0e0f75077`; not the authoritative coordinator review). Script bytes are unchanged from that
anchor (`294f0e7b…`, `f8f73281…`); this revision only adds evidence and documentation. No
blocking or major finding. The coordinator routes the authoritative review; this record does not
self-accept.

Minor findings and dispositions:

1. **a03 root-seal/`driver.log` convention** — disclosed above; the accepted a02 ledger used the
   same convention. Accepted for this prep; the terminal audit must use it consistently.
2. **Ledger provenance not reproducible from the branch** — fixed: exact command and hashes in
   `captures/ledger-provenance.txt`.
3. **Wrapper `card_wait`/`flock` path not live-exercised** — code-inspected and accepted as an
   evidence gap for this prep; the launcher wait path is exercised. A short live-card probe can
   be carded before production if the coordinator wants it.
4. **Auto selection does not check the GPU model name** — the host inventory is eight RTX 6000
   Ada cards; accepted for this prep, and a name check can be added before a host with a mixed
   inventory.
5. **Pinned launcher mode still STOPs on a busy card** — intended fail-closed behavior; the
   production command uses `any any`.
6. **`SKIP_ONLY_DONE` not in the fresh-root guards** — the hook is default-off and not in the
   `env -i` allowlist, so it cannot fire through the reviewed launcher; a guard can be added in a
   follow-up.
7. **Prior `usage.json` check skipped if absent** — for attempt 03 the file exists and the dry run
   checked `7.368906`; fail-closed tightening deferred.
8. **`prior_root` recorded for `current_root` entries** — not exercised on this path (all skipped
   chunks are `prior_root`); cosmetic.
9. **Wrong-shape allowlist maps to rc 4 not 5** — both are `STOP 84`; safe.
10. **Two README claims lacked captured stdout** — fixed: `wait-all-busy.rc` and
    `make-launch.stdout.txt`.
11. **Dry-run preflight takes the CPU lease** — disclosed above.
