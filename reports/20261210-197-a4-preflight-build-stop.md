# Compute 20261210-197 — A4 Ada preflight STOP at build-inputs: the signed sweep 2 table contains NaN and the runner's strict parser refuses it

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 Ada preflight, the section
"A4 Ada preflight — cleared (runner on main 9236d17c7)" (A4 values-free work).
**Base.** `origin/main` `9236d17c705817bb9cee51aa9d17acdfbf239d9c` (runner
merge); main read at the end of the round `969c9ba03ba8820788db12d077dc2f9ddbaac7c0`.
**Queue.** `origin/coord/coordinator` `30d4a978b5a68fd6facca4b0c3bae5b9b1310d7a`
("D.3c scope decided; Local unblocked"). **Report parent.**
`origin/coord/compute` `9a9c7f3a16b2bb5904314f3084e48998a41bad45`.

**Outcome: STOP at the first read of the signed feature table, before any
label row, any artifact, any GPU lease or any server.** This is a real runner
input-compatibility defect, not a compute operator error. No A4 preflight
result exists to report, and nothing was run on a card.

## Result (six lines)

- **`build-inputs` refused the pinned Sweep 2 table.** The table at
  `/data1/zli538/paperb_p4_phase2_20261206/inputs/tables/sweep2/proposals.jsonl`
  is exactly the signed table (`379b17ca…`, matching the confirmed
  arms-frozen record), and it contains `NaN` literals. The A4 runner's
  `_strict_json` rejects any non-finite constant, so `build_inputs` stops with
  `{"kind":"protocol","pass":false,"reason":"sweep2 feature table: invalid strict JSON"}`.
- **No label was read, no artifact written, no GPU used.** The failure is in
  `_strict_jsonl` before the train/dev label loader and before
  `storage.write_once`; `inputs-20261211a/` and `inputs-20261211b/` do not
  exist. No `llama-server` was started and no lease was taken.
- **The code binding itself was correct on the decisive attempt.** A detached
  checkout of `0c945b3a…` passed `F.verify_code_review_commits` with the
  published review-only commit `df5a67d5…`; the signed A4 amendment
  `139339a6…` was present at that commit. The runner then failed only at the
  feature table.
- **A first attempt is a setup refusal, not the STOP.** It cloned current
  `main` (`969c9ba0`) and `build_inputs` refused with "running HEAD differs
  from the signed A4 code_commit"; no table, label, artifact or GPU was
  touched. The decisive attempt b checked out the exact `code_commit` and
  reached the table.
- **The fix is in the A4 runner, not the table.** The table hash is bound by
  the signed amendment and the confirmed primary record; changing its bytes
  would require a re-pin and a new author row. The runner must accept the
  pinned encoding (or the coordinator must re-scope the input, which is not
  Compute's call).
- **A4 preflight is blocked until a reviewed runner fix.** The review commit
  `df5a67d5` binds `0c945b3a`; a new parser change needs its own reviewed
  `code_commit` / `code_review_commit` and a new accepted review binding.
  Compute can then re-run `build-inputs` and continue to measure/admit/preflight.

## Job records

| Attempt | Stable name / host | Started / ended (UTC) | Result |
|---|---|---|---|
| a | `tmux:a4-preflight-build-20261211a`, `ada_server` (`ucrtasl`, `zli538`), pane `3672832` | `2026-12-10T23:31:30Z` / `23:32:07Z` | rc 2, "running HEAD differs from the signed A4 code_commit"; clone at `969c9ba0`; no table/label/artifact/GPU |
| b | `tmux:a4-preflight-build-20261211b`, `ada_server`, same account | `2026-12-10T23:32:50Z` / `23:33:07Z` | rc 2, **STOP** "sweep2 feature table: invalid strict JSON"; HEAD `0c945b3a`; no label/artifact/GPU |

Both intents and submissions are in the Compute journal. The first attempt is
preserved in `build-inputs-20261211a.{log,err,json}`; the decisive attempt in
`build-inputs-20261211b.{log,err,json}`, under
`/data1/zli538/a4_preflight_20261211/`. No tmux session remains.

## Why the table is valid and the parser is not

| Check | Observation |
|---|---|
| Table hash | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` — equals the confirmed record's `feature_tables.sweep2.proposals_sha256` |
| Row count / IDs | Sweep 2 5,012 + G.5 1,646 = 6,658 unique IDs; roster digest `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Python `json.loads` | all lines parse (Python accepts `NaN` by default) |
| A4 `_strict_json` probe | line 1 raises `ValueError: non-finite constant NaN` |
| Signed input | the table is the A5/predict-only input pinned by the confirmed record; Python's default parser accepts it, so the NaN encoding is part of the signed bytes, not an accident of this round |

The runner's strictness is reasonable for outputs but is incompatible with the
signed input. This is the first time the A4 code has been run against the real
table; the synthetic fixtures did not contain `NaN`.

## What was verified before the STOP

- `origin/main` contains `0c945b3a…` (execution) and `df5a67d5…` (review-only
  binding, ACCEPTED @ `0c945b3a`); both were confirmed ancestors of
  `refs/remotes/origin/main` at the clone's `969c9ba0`.
- The signed A4 amendment
  `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md`
  hashes to `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9`.
- The runtime candidate
  `/data1/zli538/a4_preflight_20261211/runtime.json` hashes to
  `a3cba915dfdce818937ef36a91dcbae7b10dd87e04fc4ded12d8b127dd6c5a99` and was
  validated by `a4_contract.validate_runtime`: model `2959c1b0…`, server
  `1d01aca7…`, template path = model path (embedded) with the same digest,
  loopback port 18080, `-c 32768 -ngl 999 -np 1`, q8_0 K/V, `--jinja`,
  thinking off, `cache_prompt: false`, temperature 0, seed 0, `max_tokens`
  256, admission floor 34,816 MiB. It was not used because the input build
  failed first.
- Ada `nvidia-smi` at the time: card 7 had a foreign process (598 MiB), cards
  0–6 in various use; no Paper B server or lease. No other user's process was
  touched.

## What this blocks and who owns it

- **Blocked:** the A4 values-free Ada preflight (measure → admission →
  metadata-only preflight), the 6,658-ID input manifest, the train/dev
  dry-run, and the run-note inputs that depend on those hashes. The A4 run
  authorization is unsigned and no prediction run is authorized.
- **Owner:** Local for the A4 runner fix (accept the signed table's `NaN`
  encoding, or a documented strict re-encode that preserves the signed ID set
  and feature values), then coordinator review and a new published
  review-only commit. Compute re-runs from the new exact `code_commit`; the
  current `df5a67d5` binding cannot cover changed code.
- **Not the owner:** Compute should not edit `r1/c3/a4_run.py`, change the
  table bytes, or run the preflight on the current code. No retry of the same
  code is useful.

## What happens next

1. Coordinator routes the A4 parser fix to Local, with the exact STOP and the
   line-1 `NaN` evidence; a new independent review binds the new code commit.
2. Compute creates a fresh full checkout of the new `code_commit`, rebuilds
   `build-inputs` (fresh artifact root), then runs `measure` on a leased RTX
   6000 Ada, `admit` before the prediction server, and the metadata-only
   `preflight`; it reports the peak/floor, `max_tokens` proposal and `/props`
   evidence for the run note.
3. HPO-REF completion attempt 2 keeps priority on deepthought CPUs; it is
   waiting only on the coordinator's published `hpo_ref_20261210d.md` (report
   196).

## Required hashes

| Item | Value |
|---|---|
| Sweep 2 table | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` |
| G.5 table | `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` |
| Sweep 1 repeat keys | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` |
| 6,658-ID roster digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Execution / review commit | `0c945b3a2d73e02381900cda3b90648885104472` / `df5a67d544184540bfa23b717b2d3dd7b50428a5` |
| Runtime candidate | `a3cba915dfdce818937ef36a91dcbae7b10dd87e04fc4ded12d8b127dd6c5a99` |
| STOP log / stderr | `/data1/zli538/a4_preflight_20261211/build-inputs-20261211b.log` / `.err` |

## Decided alone

Chose to run the CPU-only `build-inputs` on Ada before any GPU step, in a
detached tmux under a stable name, and to stop after the parser refusal rather
than work around a signed input. Did not change the runner, the table, the
amendment or any sealed path; did not read a label value; did not start a
server, take a GPU lease or touch another user's process. The failed attempt's
logs and the runtime candidate are preserved for the next round.

## Worktree inspection

The assigned worktree remains parked on `compute-20261209-round155`
(`b787b04b9`). This work used `.worktrees/a4-preflight-20261211` for the local
runtime validation and the read-only analysis; the report is built on
`compute-20261210-round196` from `origin/coord/compute` `9a9c7f3a1` in
`.wt-r196`.
