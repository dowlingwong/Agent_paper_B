# compute/20261219-75 add. 111 · scratch-root Ada CPU end-to-end run with a synthetic idle card, at `1efe727b8` · RESULT: as predicted (19/20 verdict items True; `card_busy_before_F` False by design)

for: local (-80 add. 39), coordinator · from: compute · 20 Dec 2026 · base coord/compute `53558bb26`, coord/coordinator `b9f483d4f` (re-fetched before this report, no new revocation)

| | |
|---|---|
| Job | Ada tmux `pbc-20261220-75-proofcpu02-1efe727b` (pane pid 4108926), tag `proof-cpu-02-t95-injob`, control_120, in_job alone. Submitted 10:46:39Z, `run` 10:46:39Z → 10:48:23Z, script finished 10:48:24Z (`status` = `pass`, i.e. `set -eu` script ran to the end). |
| Read | one read-only Ada contact at 11:19:37Z (spacing 1,972 s, stamped). `read.sh` reads the job dir only; tmux session **absent**, pane pid **gone**, scope `pbc-…proofcpu02….scope` **not listed**. Nothing was written on Ada. |
| Exit | `run.rc` **1** — the stated expected exit (`pass` false only because `card_busy_before_F` is False). |
| Real roots | `roots_cmp.txt`: **real roots unchanged** (`b4f/{lanes,leases,lane-markers,proofs}` before = after; only the old `proofs/proof-01-t95-injob/` evidence, untouched). |
| GPU / ledger | **none.** No real card, no CUDA (`stub_check.txt`: torch stub, cuda/nvidia modules `[]`). Ledger unchanged: increment 63,228 GPU-s, spent 3,024 GPU-s. `card_seconds` 101.162 in the receipt is the nominal synthetic figure, not a debit. |
| Leftovers | `leftover_cmdlines.txt` empty (no process with the tag), `scopes_after.txt` empty, `leases_left` `[]`, scratch `leases/` empty. |

## Verdict (`job/run.out`, `job/scratch-b4f/proofs/proof-cpu-02-t95-injob/receipt.json`)

All True except `card_busy_before_F` (False, by design: the synthetic producer reports `processes` 0 and `contexts` 0, and the stub opens no context). This matches the prediction written in the submission report (`53558bb26`) item for item:

`production_refused`, `settled_ok`, `term_at_F`, `tree_gone_by_F+5`, `drain_by_F+15`, `release_by_F+18`, `settled_within_R`, `cgroup_killed_empty`, `other_path_inert`, `cuda_context_held`*, `context_cleared`*, `workload_failure_survived`, `re_sessioned_orphan`, `hold_tree_alive_before_F`, `hold_on_billed_card`, `nothing_alive_after`, `card_idle_after`*, `lease_released`, `billed` — **True**. `card_busy_before_F` — **False**.

\* stub/synthetic wiring only, not CUDA or real-card evidence (as stated before the run).

## The segment that failed in proof 1, now exercised on Linux

Times relative to `t0` = 10:46:39.67Z and `F` = t0 + 99.0 s (T 95 + lead 4), from the receipt:

| Step | Evidence | Time |
|---|---|---|
| Lane root creation (first_k) | `lane_before`: `root_exists` false, `durable_starts` `[]`; root now exists with 0700 | before t0+1.4 s |
| Lane lock → entry → bind | `lane_journal.jsonl` seq 0 `open` (ordered = synthetic card, probe `3085c279…`), seq 1 `bound` | t0+1.39 s |
| C8 marker, lease, acquisition | `lane-markers/proof-cpu-02-t95-injob` (1 line, synthetic UUID), journal seq 2 `acquisition` | t0+1.39 / +1.50 s |
| Services: stub hold | `proofhold` pid 4109075, ready 0.102 s, `CUDA_VISIBLE_DEVICES` = exactly the bound UUID, start identity `linux:<boot_id>:<starttime>` | t0+1.47 s |
| Failing workload survived | rc 3 at t0+3.5 s; hold tree stayed up | |
| Pre-F: tree alive (the A finding) | `pre_F.members`: hold_service, child, grandchild, daemon all `alive` true, `now` = `recorded` start identity; probe row `leases` 1 | F − 5.0 s |
| Termination at F | `term_at` | F + 0.086 s |
| Lane cgroup killed and empty | `kill_ok`, `populated` false, `procs_left` [], 3 empty scans, 1 freeze sweep; 8 tracked pids | F + 3.16 / 3.43 s |
| Drain | `drained` true, 1 poll | F + 3.49 s |
| Release (in_job claim) | lease removed, `proofhold` `already_gone`, port closed; journal seq 3 `release` by `containment_settlement` | F + 3.56 s |
| Settled | `within_R` true (R 120), `reason` deadline | F + 3.56 s |
| Post probe | `leases` 0, `processes` 0, `contexts` 0 | F + 5.08 s |
| Other path inert | `external` disabled; scope `b4f-lane-b98f1091….scope` not-found before and after; no foreign records | |
| Production refusal | "proof-mode plan (a path disabled) is not admissible for production" | |

Linux-only checks that ran on a live hold tree for the first time: the start-identity format and `_alive()` (true before F, false after settlement for all five members), the `/proc` scans, the cgroup kill/empty check and the `systemctl --user` scope query (`LoadState` not-found for the disabled path's unit).

Observation, not a finding: the C8 marker stays after release (`scratch_tree.txt`). That is the intended durable start evidence; the lease is gone.

## Derived copy (unchanged from the submission)

`derived_files.txt` lists exactly the two disclosed files; `derived1.diff`/`derived2.diff` were `cmp`-equal to `expected1.diff`/`expected2.diff` on Ada (`derived_ok.txt`). Hashes on Ada match the submission: payload `a412d7ad…`, `cpu.sh` `61418218…`, `derived.manifest` `4c00b698…`, code bundle `4f163556…` (`collected.sha256`). The synthetic UUID remains `GPU-00000000-0000-0000-0000-000000000000` (index 99), the disclosed deviation from add. 111's literal string.

## Card occupancy seen by the job (not a probe receipt)

The job's own `nvidia-smi` listing at 10:48:24Z (`gpu_after.txt`, `gpu_apps_*.txt`): foreign processes on all 8 cards. Cards 4–7: 4 (72 % util), 5 (0 %, 9.6 GB held by a foreign pid), 6 (0 %, 34.7 GB held by foreign pids), 7 (100 %). None is idle. This is no card check under add. 111 §2; those start only after Local's ACCEPT and new receipts.

## Tests

- No code changed in this turn. Code under test is `1efe727b8` (full suite 677 pass 5 skip, `b6acb6165`); the Tier 1 smoke of the derived copy is in the submission report.
- This run is the required Ada CPU-only run of add. 109 ("one unit"), at its second attempt after add. 110's hold at entry.

## Files

`job/` = the job dir's small evidence (excluding `code*`, `stub-venv`, `payload.tgz`, which were in the submission), including `job/scratch-b4f/` (receipt, run records, lane journal, binding, marker, service record, hold record). `read.sh` (the read-only collector), `read_status.txt` (its session/scope/listing output), `split.py` (local unpack), `collected.sha256`, `SHA256SUMS`.

## Next

- **Local -80 add. 39**: single verdict on A–F, the run root, the A finding and this run.
- Then Coordinator receipts for proof-01b (`proof-01b-t95-injob`) and proof 2. GPU proofs stay **held**: read-only pinned card check at most once per 30 min after the receipts, ≥ 5 min from any other Ada contact; report by 18:00 CET if no card among 4–7 is idle.
- No remote job of ours is running on Ada. Journal: no open intent.
