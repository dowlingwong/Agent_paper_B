# D.3b production: attempt 01 STOP and attempt 02 relaunch (independent tier-E review)

**Reviewed.** Compute record branch `compute-20261208-d3b-prod-launch` @
`33bf1015fa87ddbe7704913b626a8463f5ed91f4`
(`docs/r1/reports/d3b_prod_launch_20261208/`). Report
`reports/20261208-117-round.md` and `-capture.txt` on
`coord-compute-report-20261208-117`.
**Authority.** `origin/main` `fec06921d`: PLAN §10 "8 December 2026 (d)"
R1-D3B-LAUNCH. Signed note `docs/r1/authorizations/d3b_20261208.md` (sha256
`3410b8dd…`, rechecked on main), paper commit `ee80538c`, run
`d3b-prod-20261208-a`. Rev 7 `D3_PREDECLARATION_DRAFT_20261129_R7.md` §3.1, §10 and §11.
**Method.** Fresh clone of committed bytes only. I read the reviewed entry at
`ee80538c` (`r1/c3/d3/job_gpu.py`, `d3b_launch.py`, `campaign_chunk.py`,
`evidence_accounting.py`) and the committed wrapper, `make_launch.py` and
`preflight_authority.py`. I checked the committed records against both
manifests. I opened no sealed payload, label, campaign output or outcome.
Nothing ran on any host.

## Summary

The reviewed bytes support the classification of the stop: attempt 01 was refused at admission by a reviewed
check, because of the host-side engineering wrapper. Under rev 7 §3.1 it is an
infrastructure/admission failure, not a protocol STOP. No campaign started and no
outcome information exists. The running attempt 02 can continue. Its committed
records show the same run ID, a fresh root and attempt ID, the same GPU model,
and byte-identical authority/environment preflight output.

The evidence record is incomplete in three places. The `*.log` files are gitignored
and were not force-added. The attempt-01 driver bytes were not preserved, so the
attempt-01 to attempt-02 wrapper diff cannot be checked. The attempt-01 root holds
two preflight STOP records that the record does not disclose. The running driver's
held-time total also leaves out attempt 01, which the signed note says to count.
None of these needs a change to the running job. Each needs a record fix or a
reporting correction (R1–R5 below).

## (1) Attempt 01 produced no campaign, proposal or outcome; sealed and preserved

- **Seal.** `captures/attempt-01/SHA256SUMS` is the wrapper's `seal_dir "$RUN"`
  manifest of the whole attempt-01 root. Its sha256 is `2d107851…d552`, which matches
  the "attempt-01 root seal" in report 117. It lists 21 files and **no `chunks/…`
  entry**. The seal covers every file under the root, so the chunk tree held no
  file when it was sealed.
- **Code order at `ee80538c` confirms the stop came before any campaign.**
  `campaign_chunk.main` (stage b) calls `learned_factory` before `run_chunk`.
  `learned_factory` runs `check_live()` → `verify_services` → `job_gpu.check_job`
  → `check_process_environments`, which raised
  `D.3b job PID … lacks the exact leased CUDA environment`. `run_chunk` creates the
  chunk directory and builds campaigns, and it was never reached. So no campaign
  directory, no manager call and no worker run existed. The only things already done were the
  authority gate, pinned-file checks and loading the frozen A3 prior. None of them
  reads a label or evaluation value. The proposer served `/props` only.
- **Committed copies match the seal.** `chunk-01-launch.json` (`d8563711`),
  `chunk-01-status.json` (`5166bf53`), `STOP.json` (`59fed611`) and
  `preflight-authority.json` (`fcb7d6ba`) have the same sha256 as their entries in
  the sealed manifest (`status/01-A3-digits_mlp-launch.json`,
  `status/01-status.json`, `STOP.json`, `preflight-authority.json`).
  `STOP.json` records code 90, `chunk 01 (A3/digits_mlp) failed rc=2`, card 5,
  `gpu5.lock`. rc 2 is `STOP_RC` of the reviewed entry.
- **Not preserved in the commit (see (5)).** The `driver.log` and
  `logs/01-A3-digits_mlp.log` that hold the STOP line are not committed. The
  STOP text and PID 905909 appear only in the report-117 capture text.

**Finding (1): supported.** The seal shows no campaign file and the code order
shows no campaign start. The primary log bytes still have to be committed (R1).

## (2) Classification: infrastructure/admission failure, or protocol STOP?

**Case for a protocol STOP.**
- The failing check is a reviewed, signed control. The note's runtime bindings say
  "Bind the entire job to the leased CUDA UUID at exec, verify PIDs". The entry
  exits with `STOP:` and `STOP_RC`.
- Rev 7 §10 lists, during campaigns, "a mismatch against the recorded Ada direct
  route … per-card lease …". Before launch it lists "any precondition of the
  stage's note missing". The note says "Stop on pin, scope, … or GPU-class
  violations".
- Rev 7 §3.1 item 1 gives its examples as card or host events: OOM beside another
  process, a kill, a reset, a lost connection, walltime, no progress. An operator's
  launcher mistake is not one of them.

**Case for an infrastructure/admission failure.**
- No signed object differed. The checkout was `ee80538c` (the gate verifies the
  exact commit). Deployment, roster, record, receipts, overlay tree, interpreter and
  PYTHONPATH match. The attempt-01 and attempt-02 `preflight-authority.json` are
  **byte-identical** (`fcb7d6ba`). Host, account, GPU model (RTX 6000 Ada), CPU set
  64–79 and card lease were all as signed.
- The proposer itself was started through `job_gpu exec`, which sets
  `CUDA_VISIBLE_DEVICES=<uuid>` in its exec environment. The only process
  without the assignment was the wrapper's own bash supervisor, the job-tree
  root. The report names PID 905909 as the supervisor. Nothing ran on a wrong
  card. The check refused an operator-side process-environment defect, and the
  check worked as intended.
- The note's §10 STOP list for D.3b covers pin, scope, seed, budget, pairing and
  GPU-class *violations*. None occurred. The before-launch STOPs (pins, constants,
  `d3_analysis.py` hash and tests) all passed.
- Rev 7 §3.1 item 1 defines the class by cause ("lost because of the card or the
  host"). The examples it gives are not a complete list. The wrapper is host-side
  operator tooling outside the signed code.
- No outcome information existed, so a retry cannot select on outcomes. This is
  the property that §3.1's unlimited retries rely on.
- Precedent: the signed note itself classifies smoke attempt a, refused at
  admission, as an infrastructure failure. Smoke attempt b was a signed-code
  defect (NaN serialisation) and was fixed by a new reviewed commit, which is the
  other path. No paper code changed here.

**Which the record supports.** The record supports an **infrastructure/admission
failure under rev 7 §3.1 (cause: host-side engineering wrapper)**, not a protocol
STOP. The reviewed check refused admission before any campaign. No signed pin or
design element was wrong, and the remedy is host-side only. Two caveats:

- Operator error is not one of §3.1's listed examples. The coordinator should
  record this classification explicitly ("pre-campaign admission refusal; host-side
  launcher cause; §3.1") rather than leave the README's "engineering launch STOP".
- For the `retry_ledger`/`infra_attempts` field, attempt 01 never admitted
  chunk 01. No `campaign_chunk` job record exists, so the reviewed format cannot
  build a `r1_d3_infrastructure_loss/v1` receipt, which needs `job_record_sha256`.
  The reviewed accounting treats queue denials as non-attempts. Attempt 02's chunk-01
  ledger lists only `a02` (`infra_attempts = 1`), and that is consistent with
  attempt 01 being a refusal before admission. The final report should say so
  next to the attempt-01 disclosure (R5).

## (3) The wrapper changes only host-side launch mechanics

**Limitation.** Only the attempt-02 driver (`run_d3b_prod_20261208a.sh`, sha256
`e48015ed…`) is committed. The attempt-01 driver bytes are in neither the commit
nor the attempt-01 seal, and the fixed driver was written over the same filename. **The requested
attempt-01 vs attempt-02 diff therefore cannot be checked from committed bytes.**
The committed records show the script changed in more places than the CUDA export:

- The attempt-01 status JSON has `utc` only.
- The new script writes `wall_seconds`, `chunk_start_utc` and `chunk_end_utc`, plus
  `usage.json` and `THRESHOLD_45`.
- The held-time basis changed.

I therefore reviewed the attempt-02 wrapper on its own against each reviewed
check:

| Check | Where enforced | Wrapper's effect |
|---|---|---|
| Job-CUDA environment | `job_gpu.check_process_environments` in the entry, called in `check_live` at chunk entry **and before each campaign** | Wrapper refuses to start unless `CUDA_VISIBLE_DEVICES` is in its exec environment (line 110). It passes `--job-pid $$`, the real tree root (the reviewed check also requires the campaign process and services in that tree). Not bypassed; the check now passes because the condition holds. |
| PID on leased card | `check_gpu_processes`, `leased_environment` (lease fd 9, live UUID) | `acquire_card` takes only the pinned UUID's card, flocks `gpu<N>.lock` on fd 9, re-checks emptiness after the lock, and STOPs (79) if not empty at each chunk admission. Stricter than before (pinned to one card). |
| CPU 64–79 lease | `check_cpu_binding` (fd 8 samestat + flock, exact affinity, no thread vars) | Wrapper re-execs under `taskset -c 64-79`, flocks `cpus-64-79.lock` on fd 8, unsets thread vars. Unchanged in kind. |
| Overlay / environment | `read_authority`, `verify_campaign_environment` | `PYTHONPATH=$SHIM:$OVL`; preflight output byte-identical across attempts (overlay tree `daece9a8`). |
| Sidecar runtime (A5) | `verify_services`/`verify_sidecar` | Sidecar via `job_gpu exec` with `PYTHONPATH=$CODE` under P4 Python, as the note requires. |
| Token / authority / receipts | Reviewed entry | Wrapper only adds a duplicate no-GPU preflight. |
| Roster order | Roster sha checked; rows in file order; 14 rows required | Unchanged. |
| Fresh paths | Entry refuses existing chunk dir; wrapper STOPs 77; `make_launch` refuses an existing record | Attempt 02 uses `run-20261208a-attempt-02`, attempt `a02`. |
| Code pin | Wrapper: HEAD = `ee80538c`, ancestor of main, `r1` clean, no ignored executables; gate verifies the commit | Entry unchanged (`fec06921d` differs from `ee80538c` under `r1/c3` only in `audit_launcher.py`/`d3b_audit.py`, which are not used here; the checkout is the pin anyway). |

Exporting the UUID from exec also gives it to the preflight Python processes
(namespaces, analysis tests, `make_launch`). These run before card admission and
the card is re-checked empty after the lock, so this is harmless.

**Finding (3).** The attempt-02 wrapper changes only launch mechanics and
accounting, and I found no bypass or weakening of any reviewed check. The
attempt-01 to attempt-02 diff cannot be verified because the attempt-01 bytes were
not preserved (R2).

**Hazard in the committed wrapper.** It still defaults
`RUN=$R/run-20261208a` and `ATTEMPT=a01`. If it is relaunched without the env
overrides, lines 46–47 `mkdir`/append `driver.log` and line 139 `rm -f
preflight-launch.json` would change the **sealed attempt-01 root** before any check
fires (`preflight-launch.json` is in the attempt-01 seal). This does not affect
attempt 02, but it must not recur (R3).

## (4) Same run ID, fresh attempt, same GPU model, held time

- **Run ID** `d3b-prod-20261208-a` in `attempt-02/RUN_ID`, both launch records,
  the retry ledger and the preflight. Session `tmux:d3b-prod-20261208-a-a02`.
- **Fresh attempt.** The attempt-01 and attempt-02 chunk-01 launch records differ
  in exactly four fields: proposer UUID (card 5 → card 7), lease (`gpu5` →
  `gpu7`), observed path (new root), and `attempt_id` (`a01` → `a02`). Seeds
  6201–6218, manifest `e3a6db2b…`, W 20, cap 80, scope and CPU set are the same.
  The attempt-02 root first held a preflight-only pass (`PREFLIGHT_ONLY_DONE`,
  21:36:51–21:37:07Z) and no chunk output. That is acceptable under the
  "fresh directory" rule, but it should be stated.
- **Same GPU model.** `campaign_model` and the ledger's `gpu_model` are "NVIDIA
  RTX 6000 Ada Generation" in both. `CampaignAccounting.from_job` enforces that the
  live reservation model matches.
- **Held time: not met by the running driver.** The note says: "Count every held
  lease for this run, including per-chunk startup, sealed infrastructure-loss
  attempts and retries." The attempt-02 driver starts `TOTAL_HELD=0`, so
  `usage.json` and the `THRESHOLD_45` check leave out attempt 01. Attempt 01's
  recorded 0.004142 h (14.9 s) covers chunk execution only. The lease was actually
  held about 21:31:08–21:32:21Z, **≈ 0.0203 h**, from the report-117 capture. The
  driver.log that would show this is not committed (R1). The amount is negligible,
  but it must be added to every reported total and to the threshold test (R4).
- **Accounting gap on early STOPs.** `stop()` codes 80–83, from card admission
  to the chunk entry, exit without writing held time to `usage.json`. If one
  happens, held time must be taken from the `card_admitted` line in
  `driver.log` (R4).

## (5) Manifests in a fresh clone; ignored evidence

- `SHA256SUMS` (top level): 15 of 19 entries OK. **4 are missing**:
  `captures/attempt-01/chunk-01.log`, `captures/attempt-01/driver.log`,
  `captures/attempt-02/driver.log`, `captures/attempt-02/logs/01-A3-digits_mlp.log`.
  `git check-ignore` reports `.gitignore:3:*.log`. They were not force-added.
- `captures/attempt-01/SHA256SUMS` is the host-root seal. Its 4 committed files verify by hash
  (two under renamed paths). Its other 17 entries are root files that were not copied into the commit. Among them are
  `driver.log`, `logs/01-A3-digits_mlp.log`, `logs/01-proposer.log`,
  `logs/01-probe.txt`, `logs/01-props.json`, `preflight-launch.json`,
  `PREFLIGHT_ONLY_DONE`, and **`logs/preflight-attempt-1/STOP.json` and
  `logs/preflight-attempt-2/STOP.json`**. The README and report 117 do not mention
  the two preflight STOP records.
- `preflight_authority.py` (`4e407b08…`) is committed and listed but is not in
  the README binding table.
- Report hygiene: the 117 capture quotes a running campaign's log tail
  (`trial-019 applied MAX_ITER: 40 -> 2000`). It is not an outcome value, but
  campaign log content should not be published before sealing.

## Required record fixes (no change to the running job)

- **R1.** Force-add (`git add -f`) the four missing `.log` files, so that the
  top-level `SHA256SUMS` verifies. Also add the attempt-01 root's
  `logs/01-proposer.log`, `logs/01-probe.txt`, `logs/01-launch.txt`,
  `logs/01-props.json` and `status/01-A3-digits_mlp-observed.json`, byte-checked
  against the sealed `2d107851…` manifest.
- **R2.** Commit the attempt-01 driver bytes if they can be recovered (shell
  history, tmux scrollback, editor backup, or the host copy before the edit),
  with their sha256 and a diff against `e48015ed…`. If they cannot be
  recovered, say so explicitly and list every behavioural change from memory:
  the CUDA export point, the held-time start, the status/usage fields, and any others.
- **R3.** Make the attempt-01 root read-only (`chmod -R a-w`). Before any later
  attempt, remove the `D3B_RUN_ROOT`/`D3B_ATTEMPT` defaults, or refuse a `$RUN`
  that already has `STOP.json` or `SHA256SUMS`. Record the exact attempt-02
  launch command line, including the env assignments.
- **R4.** Report held device-hours as the attempt-02 `usage.json` total plus
  **0.0203 h** for attempt 01, and report the 45-hour threshold when that sum is
  ≥ 45, i.e. at an attempt-02 total of ≥ 44.9797 h. On any STOP 79–83, compute
  held time from `card_admitted`.
- **R5.** Add the two preflight STOP records with their causes. State the
  classification: attempt 01 was a pre-campaign admission refusal with a
  host-side cause, an infrastructure failure under §3.1, and not an attempt of
  chunk 01 for `infra_attempts`. Add `preflight_authority.py` to the binding table.

## Notes for the running attempt 02

No code or process change is required. Keep the driver unmodified while it runs. The
only correction is the held-time addition in R4, which is a reporting step. If any
STOP occurs, preserve the attempt-02 root and start attempt 03 only with an
explicit fresh `D3B_RUN_ROOT` and `D3B_ATTEMPT=a03` (R3).

FINAL VERDICT: ACCEPTED WITH REQUIRED RECORD FIXES (R1–R5; stop classified as a §3.1 infrastructure/admission failure, not a protocol STOP; attempt 02 may continue unchanged) @ 33bf1015fa87ddbe7704913b626a8463f5ed91f4
