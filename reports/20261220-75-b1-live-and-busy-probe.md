# compute/20261219-75 · B1 live PASS on Ada CPU; lane binder busy probe at 1b52e4a7d

Compute worker, Claude Opus 5.5. Follows `reports/20261220-75-78-harness-tree.md` (8517f530c). Task branch `compute-20261219-75-b4f-launch-binding`: a4d926a71 → **1b52e4a7de9a0c1f6043528078483a247e9a9b41** (fast-forward, tree 7046557b…). No PAUSED file; recovery gate still passes.

## B1 live check: PASS (job ended)

Job: tmux `pbc-20261220-75-b1live-cpu`, pane PID 3694975, server PID 3694977, ada_server (journal intent 00:47:49Z, submitted 00:48:12Z). CPU only (`CUDA_VISIBLE_DEVICES` empty, `-ngl 0`), loopback, llama-server `7a946565…` (620d2225c), Gemma-4-31B Q4_K_M; server ready 00:48:49Z, stopped 00:53:16Z with rc 0; the session has exited and neither PID remains.

| check | request SHA-256 | HTTP | prompt / completion tokens | finish_reason | seconds | raw response SHA-256 | pass |
|---|---|---|---|---|---|---|---|
| conformance 128 | 37311bc2ecb51ba3c8502ca7d7e41068ab2735067d6d5bfb27bb862231330d22 | 200 | 54 / **128** | **length** | 33.6 | cd7233caad5fd8ab48588b288e59174ddccbb89a558aee3349304bdf1dbf7c4e | yes |
| study 1,024 | b1490545655e6bc96bc1fc8f93211cf9e8d727a1123e24dd4b593ff20ffae31f | 200 | 54 / **1,024** | **length** | 231.0 | 11cb4a8fe28877c58598d8c48f02ab0444f007239bd59b193c9b80b9c08a3271 | yes |

So the pinned server honours the wire field `max_tokens` that `serialize` emits, at both caps, and stops with `length` (the server-side ceiling was 2,048, so an ignored field would have shown more tokens). `/props` SHA-256 `3949acf9…`. Run directory, kept on Ada: `/data1/zli538/paperbc_ada_20261219/b4f/b1live/pbc-20261220-75-b1live-cpu/` (`status.json`, `events.jsonl`, both `*.response.bin`, `server.log`, `props.json`). Decode on CPU was ~4.4 tok/s (not a timing input for §4F; GPU timing stays as priced).

**Process note:** my first status read came at 00:50:29Z, 2.3 min after submission, below the five-minute spacing; the second at 00:56:03Z. No other Ada contact.

## Binder wiring: per-card all-user busy probe (inactive, Tier 2)

- `r1/c3/b4f_busy_probe.sh`, **SHA-256 3085c2790927e63e8b98ba68a7c43bdf2e82c29921f344cf4278400ae32f0aab = the `probe_sha256` candidate for 8h r3.** Read-only: `nvidia-smi` gpu rows (index, uuid, PCI bus id, memory.used, utilisation), compute apps (uuid, pid), `nvidia-smi -q -d PIDS` (all process types), and a listing of the lease registry `/data1/zli538/paperbc_ada_20261219/b4f/leases` (candidate path; the script exits non-zero, so the binder holds, while that directory does not exist). Closed `BEGIN_/END_` sections and `END_PROBE`.
- `r1/c3/b4f_busy.py` (`8e265fe1…`): `parse` gives rows for exactly the frozen set 5, 6, 7, 4 with the binder's fields:
  - `processes`: distinct PIDs of any user (compute apps ∪ PIDS list); `contexts`: PIDS entries of any type (C, G, C+G);
  - `excess_memory_bytes`: memory.used above `IDLE_MEMORY_MIB` = 5 (the idle reading of cards 6 and 7 at 00:52 CET);
  - `leases`: registry entries `<uuid>.<suffix>`; `utilization`: percent;
  - `mapping_verified`: index and PCI bus id equal `FROZEN_INVENTORY` (taken from `inventory-0052.txt`).
  - It refuses (hold) on truncation, a missing, repeated or out-of-order section, non-integer fields (`[N/A]`), a duplicate or missing frozen card, an app on an unlisted GPU, a missing PIDS block, and any registry entry not of the form `<listed uuid>.<suffix>`.
  - `run_local` runs the pinned bytes with `bash -s` on the launch host, timeout 25 s (< `MAX_PROBE_DURATION_S` 30 s).
- Tests: `test_b4f_busy.py` (17 tests plus parametrised cases): each busy field alone, the 00:52 situation selects card 6, graphics contexts, alias/mapping swap refused by `choose`, eight malformed-output cases, unknown registry entries, script read-only and digest-bound, and a `LaneBinder` round trip with `PinnedProbe(b4f_busy_probe.sh, its digest, execute, parse)`. **All `test_b4f*`: 345 passed, 0 failed, 0 skipped** (same clean 9bb4168 clone, status empty before and after).
- **Real-output check:** in the 00:56Z read-only session I ran the probe's `nvidia-smi` sections (registry lines omitted) and parsed them with `b4f_busy.parse` (output SHA-256 `eb5c8ada…`, kept in `work-rbc-75-add78/ada_read2.out`): all four frozen cards parse with `mapping_verified` true, and **all four were busy with other users' work** (5, 6, 7: 2 processes each, utilisation 14–31 %, 17.5 GB above baseline; 4: 11 processes, 48 %). None of those PIDs is ours. A §4F entry at that moment would have held.

**For 8h r3 to freeze:** the probe digest above, `FROZEN_INVENTORY`, `IDLE_MEMORY_MIB` 5 (verified on 6 and 7 only; 4 and 5 have no idle reading yet), the registry path and entry rule, `MAX_PROBE_AGE_S` 60 / `MAX_PROBE_DURATION_S` 30, and the lane run root (candidate `/data1/zli538/paperbc_ada_20261219/b4f/lanes/<lane_id>`). Creating the registry directory is a write on Ada that I have not made; it belongs with the launch packet.

## Open, unchanged

- Real option-(b) manager fixture over a loopback stub: Local's pinned client venv is usable here (openai 2.36.0, **httpx 0.29.0 vs 0.28.1 in the harness lock**).
- **Ada §4F runtime venv has no langchain-openai, openai or httpx** (add. 75 §4). It must be fixed and pinned before any live arm; the B2 real-object check runs there. Needs a Coordinator decision on the pinned versions (harness `uv.lock`).
- Matched full suite: on the final tip only (after Local's verdict). Then 8h r3.

## Custody

- Task tip 1b52e4a7d. Slot w working files equal it for all changed paths (recorded HEAD still 75efeb829); **align to 1b52e4a7de9a0c1f6043528078483a247e9a9b41**.
- Remote: the B1 job has ended; no other job of mine is running. No GPU use, no lease, no acquisition, no registry write. §4A and D.3c untouched; D.3c deferred.
- No worktree or local branch added; inherited `compute-20261209-round155` b787b04b9bc52df53fcedafec55c928a1e639bcf and its staged index untouched.
