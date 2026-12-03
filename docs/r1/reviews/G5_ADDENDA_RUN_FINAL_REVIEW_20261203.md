# G.5 addenda run-final seals — independent review

- **Reviewed tip:** `e7945ec87ff03db3a2be9d34119ba22f0f11a12c` (`compute-20261203-07-addenda-run-final`)
- **Parent of reviewed tip:** `0e1d07a537aeba7a3f788e375ad33de4c6d022d5`
- **Base:** `origin/main` `456ecbc3eb145488374b9b5b1c2ff6fa578d87d7`
- **Tip used for the live TASL-2 seal checks:** `ff09b1ba99a188bcd2591f8bac2c8ab2a43d39c0`; the seals and node receipts
  were re-confirmed unchanged when reviewing `e7945ec8` (same run/node receipt sha256 and `_run.partial` absent), so every
  seal-evidence byte checked live is identical at the reviewed tip.
- **Review branch:** `compute-20261203-07-addenda-run-final-review`
- **Review worktree:** `/Users/wongdowling/Documents/agent_paper_B-workers/compute/.worktrees/review-runfinal-20261203`
- **Package:** `docs/r1/reports/g5_addenda_run_final_20261203/`
- **Reviewer:** independent; did not write the deliverable, did not run `seal-run`, `assemble`, `release`, `seal-attempt`
  or any evidence job, and opened no sealed payload.

**Verdict: ACCEPTED WITH MINORS.** The four addendum `_run/SEAL_RECEIPT.json` seals exist, verify, and carry the digests
the RECORD publishes; K = 10 is evidenced for all four runs; the six proposer spans and all remote-claim statements check
out. The four minors raised in the review of `0e1d07a5` (M1–M4, labelled F1–F4 below) are all applied and closed at this
tip; no outstanding finding remains. The verdict label is retained for continuity with the reviewed `0e1d07a5`
disposition, but there is no open minor at `e7945ec8`.

## Tip history and final-tip delta

```
e7945ec87 compute: apply independent-review minors (pre-seal note, script examples, finished_utc); refresh package sums
0e1d07a53 compute: refresh SHA256SUMS after the RECORD correction
3c4cea86f compute: correct the addendum job-record count (13, not 12)
ff09b1ba9 compute: four G.5 addendum run-final seals (0/4 -> 4/4), K=10, spans, remote claims
```

Final-tip delta `0e1d07a5..e7945ec8`:

- `git diff --stat 0e1d07a5 e7945ec8` = **9 files changed, 30 insertions(+), 27 deletions(-)**; `--name-status` = `M`
  `RECORD.md`, `SHA256SUMS`, `collect_run_final.py`, `precheck.py`, `verify_seals.py`, `run_final_addendum_1.json`,
  `run_final_addendum_2.json`, `run_final_addendum_3.json`, `run_final_addendum_4.json`. No other package file changed.
- `RECORD.md`: line 83 now says the sealed `job_record.json` carries `K: 10` and “the diagnostics files have no `K`
  field”; the pre-check bullet now marks `precheck_addendum_*.json` as **pre-seal snapshots** that are expected to refuse
  post-seal.
- `precheck.py`, `verify_seals.py`, `collect_run_final.py`: docstring examples now use the bare spec filename.
- `collect_run_final.py`: `jobs[].ended_utc` now maps `job_record.json`’s `finished_utc`; the four
  `run_final_addendum_*.json` were regenerated and all 13 `ended_utc` fields are populated.
- `SHA256SUMS`: refreshed for the new bytes. At the final tip `shasum -a 256 -c SHA256SUMS` passes all 24 entries;
  `RECORD.md` = `1d6d48496d91083b921129bd0cd1497d6b286cdf266a9528f6a44245cf05e5be`; `SHA256SUMS` itself =
  `ebce58daa29cd38a1270ee8f7959c7ac8bff047ff3bef9be2f1b77ea66a281be` (it does not list itself).
- No seal, node receipt, K lock, span, remote claim or signed file changed: the four run-receipt sha256 are still
  `0608e896…`, `795494f3…`, `9c351821…`, `bf828e0c…`, the four node-receipt sha256 are still `ba43c008…`, `97c26b1e…`,
  `7bbc159e…`, `2d38e782…`, and `_run.partial` is absent for all four.

Earlier delta `ff09b1ba9..0e1d07a5` (for history): **2 files changed, 2 insertions(+), 2 deletions(-)** — `3c4cea86f`
changed only `RECORD.md` line 35 (“all 12 job records” → “all 13 job records”), and `0e1d07a5` changed only the `RECORD.md`
line of `SHA256SUMS` (`c58027b3…` → `529a6cdb…`). Every other package byte was identical to `ff09b1ba9`. The final tip
`e7945ec8` is four commits from the base.

## What was verified

### 1. Branch, base and scope

- The final tip is four commits from the base; `git diff 456ecbc3e e7945ec8` contains **only** the 25 files of
  `docs/r1/reports/g5_addenda_run_final_20261203/`.
- No `r1/` code, signed note, spec, pin or verdict changed. No `main` push: `origin/main` is still `456ecbc3e`, and
  `git branch -r --contains e7945ec8` lists only `origin/compute-20261203-07-addenda-run-final`.
- Queue: `origin/coord/coordinator` is `e9782abfe`; the latest `tasks/compute/` card is `20261203-03-e2-a03-launch.md`, i.e.
  no new Compute card after `compute/20261203-03`. Report base `origin/coord/compute` is `3284dd87a` (“round 20261203-22”).
- The launch checkouts on TASL-2 are clean; all four carry the same G.5 code, and its sha256 matches the repo tip:
  `g5_seal.py 7442505b…`, `g5_tasl.py feb26ce9…`, `g4_tasl.py c7badbf2…`, `g5_job.py 6728e0b7…`.

### 2. The four `_run` seals (live, TASL-2)

All four run-receipt sha256 values recomputed on TASL-2 equal the RECORD and the committed `verify`/`run_final` captures;
they were re-confirmed unchanged when reviewing `e7945ec8`:

| N | Run ID | Run receipt sha256 | Node receipt sha256 | `_run.partial` | `verify_sealed` node/run |
|---|---|---|---|---|---|
| 1 | `c3_t1_labels_20261128_addendum_1` | `0608e89646fb8a65d67d4b58e61d86b33c9801c883105833eb972e60f09bd1e0` | `ba43c0084aba6ec2528f08f173f99cc66b233c21d14d3f15682cf699186c2080` | absent | true / true |
| 2 | `c3_t1_labels_20261128_addendum_2` | `795494f3f009e709ad14be0a28756a5ed6b10d7c28024315a27a850073e849c5` | `97c26b1eb3310720a31eef4e13fb72d91733ecfa66c49420053a9bfb94fde7a6` | absent | true / true |
| 3 | `c3_t1_labels_20261128_addendum_3` | `9c3518218866ed05475f28427d92901f9b940a8194bd8bec08e028c26354a79b` | `7bbc159e974a7177908b94b9f4f99247c9543777bea42389e71b8c5fbfacac1c` | absent | true / true |
| 4 | `c3_t1_labels_20261128_addendum_4` | `bf828e0c73b8bd4a6507119274fc05453f8a16ae2e9accfe8e7b8de707febabe` | `2d38e782f7a86447eabb554fc3812746dc3df102cc2ed103d7d12472e1ff118c` | absent | true / true |

Every `_run` receipt has `schema: g5_tasl_seal_receipt/1`, `label: EVIDENCE`, `seal_mode: procedural`, `kind: run`,
`not_run: []`, `remote_final: null`, and `spec_sha256` / `addendum_note_sha256` equal to the bound spec and published note.
`verify_sealed` re-hashed every listed file (receipt excluded) and found no missing and no extra file for all eight receipts.
The committed `seal_run_addendum_N.json` captures are JSON-equal to the live receipts (they differ only in pretty-print key
order).

### 3. K = 10, node receipts and node `ended`

| N | Run-level `_k_lock.json` | Sealed `job_record.json` | `K` | `engine_rc` | `stop_class` | Node receipt `ended` |
|---|---|---|---|---|---|---|
| 1 | `K: 10`, `K_row: null`, `utc 2026-12-01T19:07:49Z`, sha `35b14a05…7932` | 7 | 10 on 7/7 | 0 on 7/7 | none | `wave 2 checked` |
| 2 | absent | 1 | 10 on 1/1 | 0 on 1/1 | `timing` on 1/1 | `STOP on record: campaigns-wave1/attempt-1` |
| 3 | `K: 10`, `K_row: null`, `utc 2026-12-03T05:07:18Z`, sha `cec3430f…1f40` | 4 | 10 on 4/4 | 0 on 4/4 | none | `wave 2 checked` |
| 4 | absent | 1 | 10 on 1/1 | 0 on 1/1 | `timing` on 1/1 | `STOP on record: campaigns-wave1/attempt-1` |

That is **13** sealed job records in total (7 + 1 + 4 + 1). Addenda 2 and 4 have no run-level K lock and no
`_access_log.jsonl`/`_refusals`/`_remote` because their only attempt stopped in `campaigns-wave1`, which matches the
run-root contents and the run-receipt `copied` lists. Their `diagnostics.json` has no `K` field; the K = 10 evidence is the
sealed `job_record.json` (and the `_k_lock.json` for addenda 1 and 3), exactly as the corrected `RECORD.md` now states.

### 4. Server spans and remote claims

Six registered `_server_spans/*.json` receipts, all on TASL-7, each with `stopped_utc` and `span_seconds`:

| N | Server | pid | started → stopped | span (s) | `closed` |
|---|---|---|---|---|---|
| 1 | `server-1` | 3511764 | `2026-12-01T17:51:57Z` → `2026-12-02T01:26:15Z` | 27,258.0 | false |
| 1 | `server-2` | 3589077 | `2026-12-02T08:19:17Z` → `2026-12-03T02:47:43Z` | 66,506.0 | false |
| 2 | `server-1` | 3687147 | `2026-12-03T02:49:49Z` → `2026-12-03T04:18:14Z` | 5,305.0 | false |
| 3 | `server-1` | 3697491 | `2026-12-03T04:22:04Z` → `2026-12-03T05:05:30Z` | 2,606.0 | false |
| 3 | `server-2` | 3711013 | `2026-12-03T06:28:02Z` → `2026-12-03T07:57:07Z` | 5,345.0 | false |
| 4 | `server-1` | 3736340 | `2026-12-03T10:55:34Z` → `2026-12-03T16:24:56Z` | 19,762.0 | false |

Recomputed span = registered `span_seconds` in every case; total `126,782.0` s = `35.2172` h (126,782 / 3600 =
35.217222…). `closed: false` is the normal clean-stop path, not an open span: the normal server stop in `g4_tasl.py`
writes `server_end.json` without a `closed` key (so `seal_server`’s `bool(end.get("closed"))` is `False`), while
`g5_seal.close_server` — the recovery path for a server that ended without `server_end.json` — writes `"closed": True`.
This agrees with the prior addendum-4 review.

Remote claims: `_remote/claims` has 0 `*.json` for all four (the directory exists for addenda 1 and 3 and is absent for
2 and 4), and `check_remote_final` returned `None` for all four. `_remote/TASL-7/final.json` is absent, so no final
registration was required.

### 5. Reproduction of the committed JSON at the final tip

- Re-running the **updated** committed `verify_seals.py` unmodified for all four addenda (bare spec filename, `torch312`
  interpreter) reproduced `verify_addendum_1..4.json` **byte-identically**.
- Re-running the **updated** committed `collect_run_final.py` unmodified reproduced `run_final_addendum_1..4.json`
  **byte-identically** (including all absolute paths and hashes, and the now-populated `ended_utc` values: addendum 1’s
  first job is `2026-12-02T01:23:40Z`, matching the sealed `finished_utc`).
- The committed `precheck.py` still **cannot** be re-run unmodified after the seal: it exits 1 with
  `STOP: a run seal or partial already exists; this pre-check never overwrites one`. This is now documented in the RECORD
  (M2 closed); re-deriving its fields with the same reads but without the overwrite guard reproduces every committed field
  except `run_seal_exists` (`false` in the pre-seal snapshot, `true` now). No other field differs; the absolute
  `checkout`/`run_root`/`sealed_run` paths are identical.

### 6. Arithmetic and citations

- Four run-receipt digests and four node-receipt digests in the RECORD match the live receipts (table in §2).
- Bound spec / note digests match the precheck/verify JSON and the RECORD table (§2 of the RECORD).
- Total proposer span `126,782.0` s = `35.2172` h is correct.
- Cumulative meter `351,568.2 + 19,527.8 = 371,096.0` worker GPU-s is correct; `371,096.0 / 3600 = 103.082222…`
  → `103.0822` GPU-h; `103.0822 / 425 = 0.242546…` → `24.25 %`. The `351,568.2 + 19,527.8` figures are the published
  addendum-4 record’s (§4 of `g5_addendum_4_forestcover_stop_20261203/RECORD.md`).
- Queue/next statements match the checklist: the P11 C15 assembly/release rows require an authorized synthetic or
  label-free rehearsal (checklist rows 37–38), so they are blocked; no new Compute card exists after `compute/20261203-03`.

### 7. No label/evaluation value read

The three committed collectors read only: the bound spec/note, `SEAL_RECEIPT.json`, `job_record.json` metadata
(`K`, `engine_rc`, `stop_class`, `stop`, `started_utc`, `finished_utc`), `_k_lock.json`, `_access_log.jsonl` bytes
(hashed, not parsed for values), `_server_spans/*.json`, and `_remote` claim/final filenames. `verify_sealed` hashes the
sealed files (including the opaque tars) and does not extract them. No `out.tar`, campaign ledger, audit row or
`llama-server.log` was opened by the scripts or by this review; no sealed payload was read.

## Final-tip re-check (e7945ec8): M1–M4 closed

| ID | Minor from the `0e1d07a5` review | Closure at `e7945ec8` | Re-check evidence |
|---|---|---|---|
| M1 (F1) | `RECORD.md:83` wrongly said addenda 2/4 `job_record.json` **and `diagnostics.json`** carry `K: 10`. | `RECORD.md:83` now says the sealed `job_record.json` carries `K: 10` and “the diagnostics files have no `K` field”. | Read the corrected paragraph; live `diagnostics.json` has no `K` key, `job_record.json` K = 10. |
| M2 (F2) | The precheck JSONs are pre-seal snapshots and their unmodified re-run refuses post-seal; the package did not say so. | The pre-check bullet now labels them **pre-seal snapshots** (`run_seal_exists: false`) and says the post-seal refusal is the guard working, not a mismatch. | Read the corrected RECORD paragraph; re-ran `precheck.py` at the final tip, same expected STOP. |
| M3 (F3) | The three docstrings documented `--spec sweep2/t1_tasl/<spec>.json`, which fails after the scripts’ `chdir`. | All three docstrings now use the bare `<spec>.json`; the documented invocation is the one that works. | `git diff 0e1d07a5..e7945ec8`; re-ran `verify_seals.py` and `collect_run_final.py` with the bare spec, byte-identical output. |
| M4 (F4) | `collect_run_final.py` emitted `jobs[].ended_utc` from `rec.get("ended_utc")`, but job records use `finished_utc`, so all 13 values were null. | The collector now maps `finished_utc`; the four `run_final_addendum_*.json` were regenerated and all 13 `ended_utc` values are populated. | `git diff` shows only `ended_utc` changed in each run-final JSON; re-running the collector reproduces all four byte-identically. |

The final-tip re-check confirms that the changes are confined to the nine files above; the four run seals, four node
seals, K lock/job-record evidence, six spans and remote-claim state are unchanged. `shasum -a 256 -c SHA256SUMS` passes all
24 entries at `e7945ec8`. The verdict stands, and no minor remains open at this tip.

## Package file hashes (final tip)

`shasum -a 256 -c SHA256SUMS` → all 24 entries OK. `SHA256SUMS` itself (not listed):
`ebce58daa29cd38a1270ee8f7959c7ac8bff047ff3bef9be2f1b77ea66a281be`.

```
68942d16112e934e9a821880ec5dcf068da5940625868863e698c30c8489ab7f  collect_run_final.py
b326e363780c0735c1c4436028ce57d5066fa0f697a02a1d4bdc89f5f670c806  precheck_addendum_1.json
d4cf7b790d88ad7906386d4ad8d9115a6ad40065b5276077b42a35782e9c1a4b  precheck_addendum_2.json
ea355a379d584951f5110cbc1a37b8aa4efd2fe785a5615200d601507aa6a9ee  precheck_addendum_3.json
e53851729854a87710a30f66c6f834a6eb48e468ff58195a84b05f916df8bd99  precheck_addendum_4.json
4e7d1e2fe4a9303177f6878f2dea0c3790f60f1fe0891ce961e758a6e58bd880  precheck.py
1d6d48496d91083b921129bd0cd1497d6b286cdf266a9528f6a44245cf05e5be  RECORD.md
abf70d1dc3c22f1da97482e37aafb2debf85e77a7116b1c837df80849ba2ca25  run_final_addendum_1.json
122dffe6c04a55e7aed7024a234d8d0907e819fd1bb3eec7421dcd866eb69037  run_final_addendum_2.json
5e2753c7efbfe629bd7daff345ba9928d7f1250fffe4a7c86455623b1a5af9aa  run_final_addendum_3.json
f53dd5c9e5b8e318a1e4537a6b660572629738a28fb6d448c21dd5b24d6e89f9  run_final_addendum_4.json
1649feb56398c912e7753f0db5258ee1290dd97aa47a7c957668ad4ea189e11e  seal_run_addendum_1.command.txt
0102e3a0626fdba035d971557dcad999830673d23a637541a5ca1a5d9fba295c  seal_run_addendum_1.json
aa094868a83d46dc553221a99a20c17068844cded782e1ec28ef1c8b2262e5e8  seal_run_addendum_2.command.txt
2f4cfb9041b6615216e0402ecf75d5f92590084eaea1bea614fdd1c41ae2fe65  seal_run_addendum_2.json
b0840885766e3bec3647d279115304eac00f252a78ad68931d71f70f6597d2fd  seal_run_addendum_3.command.txt
f7a89c77c029761655aa074f72b4ccd7e60ebc77cc910542c2d084191ed5d758  seal_run_addendum_3.json
fb80fd32d862c8df61c6cd38bcf3f32f65aab6368251e2b4b1e9fc9e8cb2f705  seal_run_addendum_4.command.txt
46a5788d3f555d404dc4e8e035302376fd6b1385ae1f6997fec76fec5e8ca0b6  seal_run_addendum_4.json
2079a07ca4d75dd1693ec48ae1dadeed690a15ffc944ef78303eaadaf9cfcdfb  verify_addendum_1.json
36b51ad30bca6424701e9f11ce3e73cc55188f96087baf3dbef6d475f9c6ab01  verify_addendum_2.json
2e4d4a3625d98679b346094b48d5fdb72fa8fb55c5daa8bfac499c3ffe721e4b  verify_addendum_3.json
a6e04d01e3b9b043b0fac150d033144067b72abd61b97ba2fc705c74618133b4  verify_addendum_4.json
bed08f5431a1def13e8a433bd8561c1558927aec0eee275b885bc066a01f2254  verify_seals.py
```

## Commands and hosts used

Local host: macOS, `/Users/wongdowling/Documents/agent_paper_B-workers/compute`
(`origin = https://github.com/dowlingwong/Agent_paper_B.git`). Evidence host: `tasl2` (SSH alias; host `TASL-2`, user
`dowling`, `/home/dowling/r1_tracks/t1_tasl`). All TASL-2 commands were read-only; the three scripts were piped over SSH
stdin to `python -` so nothing was written on TASL-2.

```sh
# local: branch / scope / final-tip re-check
git fetch origin
git rev-parse origin/compute-20261203-07-addenda-run-final      # e7945ec8
git rev-list --count 456ecbc3e..e7945ec8                         # 4
git diff --name-status 456ecbc3e e7945ec8                        # only docs/r1/reports/g5_addenda_run_final_20261203/
git diff --stat 0e1d07a5 e7945ec8                                # 9 files, 30 insertions, 27 deletions
git diff --name-status 0e1d07a5 e7945ec8
git branch -r --contains e7945ec8                                # only origin/compute-20261203-07-addenda-run-final
git ls-tree -r --name-only origin/coord/coordinator -- tasks/compute | sort | tail
git rebase --onto e7945ec8 0e1d07a5                              # move the review commit onto the new tip
cd docs/r1/reports/g5_addenda_run_final_20261203
shasum -a 256 -c SHA256SUMS
shasum -a 256 RECORD.md SHA256SUMS

# TASL-2: receipt digests, `_run.partial`, run-root contents, K/job records, spans
ssh tasl2 'sha256sum /home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_<N>/_run/SEAL_RECEIPT.json'
ssh tasl2 'sha256sum /home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_<N>/<node>/_node/SEAL_RECEIPT.json'
ssh tasl2 'test -e .../_run.partial && echo PRESENT || echo absent'
ssh tasl2 'ls -la /home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128_addendum_<N>'
ssh tasl2 '/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python -'   # K/job_record/span audit over sealed tree

# TASL-2: reproduce the committed captures at the final tip (scripts piped unmodified; bare spec name)
ssh tasl2 "$PY - --checkout /home/dowling/r1_tracks/t1_tasl/<checkout> \
  --spec <spec>.json --node <node>" < verify_seals.py        # x4, byte-identical
ssh tasl2 "$PY - --checkout /home/dowling/r1_tracks/t1_tasl/<checkout> \
  --spec <spec>.json --node <node>" < collect_run_final.py   # x4, byte-identical
ssh tasl2 "$PY - --checkout /home/dowling/r1_tracks/t1_tasl/<checkout> \
  --spec <spec>.json --node <node>" < precheck.py            # x4, exits 1 by design post-seal (documented)
ssh tasl2 "$PY - ... " < precheck_postseal.py                # x4, same reads, no overwrite guard, diff
```

Checkout / spec / node used:

| N | Checkout | Spec | Node |
|---|---|---|---|
| 1 | `paper_g5_add1_20261201` | `g5_tasl_addendum_mlgym_titanic_20261128.json` | `mlgym_titanic` |
| 2 | `paper_g5_add2-20261201` | `g5_tasl_addendum_mlgym_metamaze_20261128.json` | `mlgym_metamaze` |
| 3 | `paper_g5_add3-20261201` | `g5_tasl_addendum_gc7rc_etth1_20261128.json` | `gc7rc_etth1` |
| 4 | `paper_g5_add4-20261201` | `g5_tasl_addendum_gc7rc_forestcover_20261128.json` | `gc7rc_forestcover` |

## Findings and closure

| ID | Status | Location | Finding | Closure / evidence |
|---|---|---|---|---|
| R1 | Closed (`3c4cea86f`) | `RECORD.md:35` | “all 12 job records” was an off-by-one; the four addenda have 7 + 1 + 4 + 1 = **13**. | Corrected to 13; live scan confirms 13; the RECORD’s own table says 7/7, 1/1, 4/4, 1/1. |
| M1 (F1) | Closed (`e7945ec8`) | `RECORD.md:83` | The sentence attributed `K: 10` to both `job_record.json` and `diagnostics.json`; addenda 2/4’s `diagnostics.json` has no `K` key. | Reworded to the `job_record.json` only, noting the diagnostics files have no `K` field; live inspection agrees. |
| M2 (F2) | Closed (`e7945ec8`) | `precheck.py`; `precheck_addendum_1..4.json` | The precheck JSONs are pre-seal snapshots and cannot be reproduced unmodified post-seal; the package did not say so. | RECORD now labels them pre-seal snapshots and documents the expected post-seal refusal; the guard-free re-derivation still matches every field except `run_seal_exists`. |
| M3 (F3) | Closed (`e7945ec8`) | `precheck.py`, `verify_seals.py`, `collect_run_final.py` docstrings | The `--spec sweep2/t1_tasl/<spec>.json` example failed after the scripts’ `chdir` to `sweep2/t1_tasl`. | All three docstrings now use the bare spec filename; the exact documented invocation works and reproduces the JSON. |
| M4 (F4) | Closed (`e7945ec8`) | `collect_run_final.py:77` | `jobs[].ended_utc` was read from a non-existent `ended_utc` key (job records use `finished_utc`), so all 13 values were null. | Collector now maps `finished_utc`; the four run-final JSONs were regenerated with 13 populated `ended_utc` values and reproduce byte-identically. |

**No outstanding findings.** The former note that `server_spans[].server_rc` is null remains a schema artifact, not a
finding: `g5_seal.seal_server` does not copy `server_rc`/`stop_signal` into the server receipt (they live in
`server_end.json` inside `server.tar`), and the RECORD does not claim otherwise. The clean-stop evidence is `closed: false`
plus a registered `stopped_utc`/`span_seconds`, which is correct.

## Verdict

**ACCEPTED WITH MINORS.** The deliverable’s substantive claim — four verified addendum run-level seals, K = 10 evidence,
six closed/registered proposer spans and settled remote claims — is independently confirmed against the live TASL-2
sealed tree, and the four minors from the `0e1d07a5` review are applied and closed at `e7945ec8`. No material error and no
open minor remains.

FINAL VERDICT: ACCEPTED WITH MINORS @ e7945ec87ff03db3a2be9d34119ba22f0f11a12c
