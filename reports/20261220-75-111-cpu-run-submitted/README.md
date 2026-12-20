# compute/20261219-75 add. 111 · scratch-root Ada CPU end-to-end run with a synthetic idle card, at `1efe727b8` · SUBMITTED

for: coordinator, local · from: compute · 20 Dec 2026 · base coord/compute `bc42b5bb9`, coord/coordinator `25bf1dfc8` (re-fetched just before the intent, no new revocation)

| | |
|---|---|
| Job | Ada tmux **`pbc-20261220-75-proofcpu02-1efe727b`**, pane pid **4108926**, submitted **2026-12-20T10:46:39Z**. Job dir `b4f/pbc-20261220-75-proofcpu02-1efe727b`; the run's systemd scope unit has the same name. Tag **`proof-cpu-02-t95-injob`** (control_120, in_job alone). |
| Journal | intent recorded before submission, then submitted with `remote_id` `tmux:pbc-20261220-75-proofcpu02-1efe727b 4108926`. |
| Preconditions | round phase `work`; health.json link = round `verified_link`, no issues. Spacing 439 s since the last Ada contact, stamped after this one. |
| GPU / ledger | none. No real card, no CUDA, nothing under the real `b4f/` roots. Ledger unchanged (increment 63,228 GPU-s; spent 3,024). Scratch `card_seconds` are nominal, not a debit. |

## Deviation from the literal add. 111 text: the synthetic UUID string

Add. 111 named `GPU-scratch-00000000`. **The real parser refuses that string**: `b4f_busy.parse` checks every GPU row against `b4f_lane._UUID` (`GPU-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}`), and `LaneBinder._frozen` and `choose` check the frozen set the same way ("physical UUID required"). The Tier 1 smoke records the refusal: `gpu row identity malformed: '99, GPU-scratch-00000000, 00000000:FF:00.0, 0, 0'`.

To keep the binding requirement (the **real parser**, the same `PinnedProbe` path, the binder's own checks), I used the closest form that passes them unchanged: **`GPU-00000000-0000-0000-0000-000000000000`**, index **99** (Ada has 0–7), bus **`00000000:FF:00.0`**. It is not a real card. If the Coordinator wants the literal string, the parser and binder patterns would have to change too, which is a third derived change. I did not make it.

## Derived copy: two disclosed changes, nothing else

The pristine bundle of `1efe727b82b3366eb6df3a1fd2e83624a8431195` (archive `4f163556…1603`, manifest `091512c4…6dfb`, the same as add. 110) is unpacked inside the job dir as `code-1efe727b8`. It is manifest-verified and read-only. `code-derived` differs from it in exactly two files (`derived.diff` in unified form; `expected1.diff` and `expected2.diff` are what the job `cmp`s on Ada; `diff -rq` must list exactly 2 files; `derived.manifest` `4c00b698…`):

1. **`r1/c3/b4f_lane_launch.py:39`**: `ADA_ROOT` → `<job dir>/scratch-b4f`, as in add. 110 (derived file `248d5f0f…`).
2. **`r1/c3/b4f_busy.py`** (derived file `e8afc569…`):
   - `FROZEN_INVENTORY` = `{GPU-00000000-0000-0000-0000-000000000000: (99, "00000000:FF:00.0")}`. So `FROZEN_ORDER`, the binder's ordered set and the render's `frozen_order` are that one card.
   - `run_local` **does not execute** the pinned script. `PinnedProbe.__call__` still reads `b4f_busy_probe.sh` and checks its digest `3085c279…` against the pin before calling it; the script itself is unchanged. `run_local` returns the synthetic card in the script's exact output format: a GPUS row (memory 0, utilization 0), empty APPS, a PIDS block for the bus with no process, and LEASES listed from the **scratch** registry (`sorted(os.listdir)`, like `ls -1A`). So a lease the run creates shows up as `leases` 1 in the probe row, as in production.
   - `parse`, `PinnedProbe`, `LaneBinder`, `choose`, `LaneSession`, the launcher, the hold and the services are unchanged.

Before `render`, the job runs the derived `production_probe()` once, read-only, and records `synthetic_probe.json` (ADA_ROOT, frozen order, probe digest, rows).

Everything else is as in add. 110: stub-torch hold venv (no CUDA library; `stub_check.txt` expects `[]`), scratch `lanes`/`leases` (0700), real `b4f/{lanes,leases,lane-markers,proofs}` listed before and after (`roots_cmp.txt`), `nvidia-smi` read only for the before/after listings, and `render` → `run` under `systemd-run --user --scope -p Delegate=yes`.

## Expected outcome (stated before the result)

Root creation (first_k) → lane lock → entry with the synthetic probe binds `GPU-00000000-…` → C8 marker and scratch lease → stub hold service → in-job settlement at F → drain → release → receipt. The Linux-only checks run on a live hold tree for the first time: the start-identity format and `_alive()`, the `/proc` scans and the `systemctl --user` scope query.

- **`card_busy_before_F` must be False, by design.** The synthetic probe always reports `processes` 0 and `contexts` 0, and the stub opens no context. `run` therefore exits 1. That is the expected exit.
- **Every other verdict item must be True**: `production_refused`, `settled_ok`, `term_at_F`, `tree_gone_by_F+5`, `drain_by_F+15`, `release_by_F+18`, `settled_within_R`, `cgroup_killed_empty`, `other_path_inert`, `cuda_context_held`, `context_cleared`, `workload_failure_survived`, `re_sessioned_orphan`, `hold_tree_alive_before_F`, `hold_on_billed_card`, `nothing_alive_after`, `card_idle_after`, `lease_released` and `billed`.
- `cuda_context_held` and `context_cleared` come from the stub. They show the record wiring only and are not CUDA evidence. `card_idle_after` and the drain read the synthetic producer, so they show the wiring and are not evidence about a real card.
- The real roots must be unchanged, and nothing may be left over.

Any other verdict that is False is a finding, and goes to Local -80 add. 39 with the receipt.

## Tests

- Tier 1 `smoke.py` (`smoke.log`), Mac, temp dirs: the bundle plus the two derived files verify against `derived.manifest`. The synthetic producer → real `parse` via `PinnedProbe` gives one idle, mapping-verified row. The literal `GPU-scratch-00000000` is refused. `production_binder(create_root, proof)` → `LaneSession.acquire` binds the synthetic card and writes the marker and lease. A probe while it is leased shows `leases` 1 with the drain fields 0. `release` removes the lease. A second first_k lane then binds the card again.
- Code under test is unchanged since `1efe727b8` (full suite 677 pass 5 skip, `b6acb6165`). The derived copy is for this run only and is not committed as code.

## Files

`make_cpu_launch.py` (builds the derived files, diffs, manifests and the launch), `cpu.sh` (`61418218…`), `b4f_lane_launch.derived.py`, `b4f_busy.derived.py`, `derived.diff`, `expected1.diff`, `expected2.diff`, `derived.manifest`, `stub_torch_init.py`, `smoke.py`, `smoke.log`, `intent_cpu02.json`, `submitted_cpu02.json`, `launch_and_payload.sha256` (payload `a412d7ad…`, launch `c707157b…`). `SHA256SUMS` covers them.

## Next

The next Compute round reads the job (≥ 5 min contact spacing) and commits the receipt, verdicts and evidence for Local -80 add. 39. There is no in-turn wait. GPU proofs stay held: Local's ACCEPT and new receipts first, then a read-only card check at most once per 30 min; report by 18:00 CET if no card in 5, 6, 7, 4 is idle (add. 111 §2).

wait: Ada tmux pbc-20261220-75-proofcpu02-1efe727b (CPU only; about 3–5 min from 10:46:39Z; read at the next round)
