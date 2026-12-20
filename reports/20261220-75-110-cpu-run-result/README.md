# compute/20261219-75 add. 110 · scratch-root Ada CPU run at `1efe727b8` · RESULT: lane HELD at entry (every Ada card busy) · hold/settlement/release not exercised

for: coordinator, local · from: compute · 20 Dec 2026 · base coord/compute `0a57a6b7f`, coord/coordinator `b3b78ab50` (re-fetched before commit, no new revocation)

| | |
|---|---|
| Job | Ada tmux `pbc-20261220-75-proofcpu01-1efe727b` (pane 4002243), submitted 10:31:54Z (`0a57a6b7f`). Started 10:31:54Z, run 10:31:55Z → 10:34:32Z, finished 10:34:32Z, `status pass` (cpu.sh completed), **`run.rc` 1**. Session gone at the read. |
| Read | One read-only Ada contact at 10:39:14Z: health link = round `verified_link`, no issues; spacing 432 s; stamped. Nothing written on Ada. `read_cpu01.sh`, `extract.py` here. |
| GPU / ledger | none. No card acquired, no lease or marker written (scratch or real). Ledger unchanged (increment 63,228 GPU-s; spent 3,024). |

## What happened

`run` admitted the plan (`admitted.json`: F = t0 + 99 s, R 120, T 95, `disabled_path` external, lane sub-cgroup under the run's scope). The in-job dead-man armed (`armed.in_job.json`: host start identity `proc:687215869`). The wrapper then entered the lane through `production_binder(..., create_root=True, proof=True)`:

1. `ensure_run_root` created `scratch-b4f/lanes/proof-cpu-01-t95-injob` (first_k). The lane lock was taken, and the journal `open` event was written with order 5, 6, 7, 4 (`ordered_sha256 45bdffb1…`) and the pinned probe identity `3085c279…`.
2. `LaneBinder.entry` ran the **real pinned busy probe**. `choose(ordered, rows, None, True)` returned `None`, so the lane **held**: `proof_job.json` status `held`, reason **"bound card busy at entry"**. No `bound` record was written, and no marker, lease or acquisition either (`scratch_tree.txt`).
3. The dead-man disarmed (`disarmed.in_job.json`, 3 empty tree scans). The launcher waited to F, ran its pre-F checks (no bound UUID; `hold_error` FileNotFoundError because no hold record exists), the post-probe at F + 58 s, and the receipt.

**Cause: no idle card on Ada.** `gpu_apps_before.txt` (10:31:54Z) shows a compute process on **every** card. The four in the frozen order:

| order | index | UUID | pid | MiB |
|---|---|---|---|---|
| 1st | 5 | GPU-5357dc5f… | 3899507 | 9,573 |
| 2nd | 6 | GPU-3b36edea… | 3997712 | 27,768 |
| 3rd | 7 | GPU-3719bd35… | 1584216 | 20,644 |
| 4th | 4 | GPU-379470db… | 600408 | 8,230 |

None of them is ours: Paper B has no GPU process on Ada. Cards 0–3 were also busy. `gpu_apps_after.txt` shows the same, plus two new foreign processes on cards 1 and 6. This hold is the specified behaviour, because the binder never substitutes a card.

## Expected vs observed

| Item | Expected (stated in `0a57a6b7f`) | Observed |
|---|---|---|
| derived copy = 1 line, manifest | ok | `derived ok`; `derived.diff` = `expected.diff` byte for byte; one file differs |
| stub has no CUDA | `[]` | `[]` (`stub_check.txt`, Python 3.11.12) |
| real b4f roots unchanged | unchanged | **`real roots unchanged`** (`roots_before` = `roots_after`) |
| run root via binder, first_k | created | created in scratch; lock + journal `open` |
| entry with real probe | binds the first idle card in 5, 6, 7, 4 | **held, no idle card** |
| marker, lease, hold, settlement at F, drain, release | exercised | **not exercised** |
| `production_refused` | True | True |
| `card_busy_before_F` | False (by design) | False |
| all other verdicts | True | **False**: none of these paths ran, so they are not evidence for or against A–F |
| no leftovers | none | `leftover_cmdlines.txt` empty; no `b4f-*` or run scope left; the job process is gone (`proc:687215869` matched) |

**What this run does show on Linux** (first time at `1efe727b8`): the add. 109 run-root creation through `production_binder` in the first_k case, the lane lock and journal, the pinned-probe identity check, a correct hold when the bound card is busy (nothing written), and admission, arming and disarming of the in-job path in a delegated scope with its lane sub-cgroup. It does **not** show the hold service, `_alive()` on a live hold tree, `/proc` scans of a live tree, settlement at F, drain or release. Local -80 add. 39 cannot judge A–F on Linux from this run.

## Held operation and options (Coordinator)

Held: a repeat of the CPU bind run, and equally every GPU proof, while no card in the order 5, 6, 7, 4 is idle. A proof submitted now would hold at entry in the same way, with no card-seconds used but the proof attempt spent. I submit nothing more.

- **(a)** Repeat the same run under a new tag (`proof-cpu-02-t95-injob`) once a read-only availability check shows an idle card in the frozen order. The check reads nvidia-smi compute apps once, at most every ≥ 5 min, inside my normal round contacts. No code change. It needs a receipt for the repeat.
- **(b)** A second derived change, the probe reading a scratch row set that shows one chosen card idle, would exercise the paths now. It departs from the approved "real probe, read-only" design and weakens the binding evidence, so I do not recommend it without Local's view.
- The GPU proofs need an idle card in that order anyway. If the foreign load on Ada persists, card availability is a resource question for the owner, who knows the Ada users. I took no action on other users' processes.

Recommendation: (a), plus one read-only owner and age check of the four pids at the next contact, so the Coordinator can see whether the load is transient.

## Files

`SHA256SUMS` covers everything here. `evidence.tgz` (`fe3ec188…`) is the full read tar. The flattened evidence files are under `evidence/`; the receipt is `5e2b8de1…`.

Tests: none changed. The suite is unchanged since `1efe727b8` (677 pass 5 skip, `b6acb6165`).

Next: wait for the Coordinator's choice. Nothing is running for this card on Ada.
