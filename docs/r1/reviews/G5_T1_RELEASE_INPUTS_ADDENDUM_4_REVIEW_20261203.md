# Independent review — T1 release inputs, sealed G.5 addendum-4 `gc7rc_forestcover`

**First-pass reviewed tip:** `7bb3dd85116a5a154fa332a8a1ef27a875be25f8` (branch
`compute-20261203-06-addendum4-seal-receipts`; parent `cfdffd13b6eb40355aa1783ff06dffc9fe34d95d`;
base `origin/main` `6e2aa020ce5bff133695f36609474f1962dfa7a3`).
**Final-tip re-check:** `d257d100003d9523ac1096d43eaec97e193377331` (parent
`6ab2366a6`); see the Addendum at the end.
**Package:** `docs/r1/reports/g5_t1_release_inputs_addendum_4_20261203/`:
`RECORD.md`, `collect_seals.py`, `seals_addendum_4.json`, `seals_addendum_4_node.json`,
`seals_addendum_4_server.json`.
**Review mode:** fresh worktree cut from the tip; read-only SSH to TASL-2 and TASL-7.
I ran no job, sealed nothing, wrote nothing on either host, extracted or parsed no
`out.tar`/`server.tar`, and read no `llama-server.log`. I read the 533-byte `node.log`;
it contains only the wrapper header, the STOP text, `NODE_EXIT=2`/`systemd_run_rc=2`
and the end time, with no label or evaluation value.

## Method

- **Tip movement.** The deliverable moved from `cfdffd13b` to `7bb3dd851` during the
  first pass; the final-tip addendum at the end covers the later move to
  `d257d1000`. `git diff cfdffd13b 7bb3dd851` is exactly one file, one line:
  `RECORD.md` line 18, `6e2aa020` → `0e3073630`. The other four package files are
  byte-identical at both tips (`collect_seals.py` `8cf7d137…`, node JSON
  `1ae5fcf5…`, server JSON `60d1b71b…`, merged JSON `777452f0…`). The review branch
  was reset to `7bb3dd851` before any review file was written; the review is against
  the final tip.
- **Live tree.** Enumerated
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_4/gc7rc_forestcover/`:
  exactly `_node/SEAL_RECEIPT.json` and `campaigns-wave1/attempt-1/` with the six
  files `SEAL_RECEIPT.json`, `job_record.json`, `diagnostics.json`, `SHA256SUMS`,
  `out.tar`, `node.log`. No `campaigns-wave2`, no `audits-wave*`, no
  `wave_checks_wave*.json`, no `_run` directory, no run-level receipt.
- **Hashes.** Recomputed SHA-256 of every file the RECORD lists, in place on the host
  that holds it. Ran `sha256sum -c SHA256SUMS` inside the sealed attempt directory;
  return code 0, three entries all “成功”. Re-read `ended`, `kind`, `run_id`,
  `seal_mode`, the note/spec digests, `attempts`, `copied`, `files`, `K`,
  `engine_rc`, `stop`, `stop_class`, `gpu_seconds`, `lease`, `cpu_leases` and
  `affinity` from the node/attempt/companion records. No payload was opened.
- **Proposer cross-check.** Copied only the four small metadata JSONs to `/tmp` and
  compared the live server receipt, `server_end.json`, `server_record.json` and the
  registered span field-by-field. The span file is byte-identical to the server seal
  receipt (both `f953638e…`), which is the documented `register_server_span`
  behaviour (`g5_seal.py`: it files a copy of the receipt under `_server_spans/`).
- **Reproduction.** Re-ran the committed collector unmodified through SSH stdin on
  the host each part is pinned to: `ssh tasl2 'python3 - node' < collect_seals.py`
  and `ssh tasl7 'python3 - server' < collect_seals.py`; merged locally with
  `python3 collect_seals.py merge NODE SERVER`. `diff` against the committed JSON is
  empty for all three outputs, and the SHA-256 values are identical.
- **Code semantics.** Read `close_server`, `seal_server`, `register_server_span` and
  `seal_run` in `sweep2/t1_tasl/g5_seal.py` to test the `closed` and run-level-seal
  claims rather than accepting them.
- **Hosts.** Read the three TASL-2 lease files and the TASL-7 proposer lease; checked
  for tmux, compute and `llama-server` processes; queried the TASL-7 GPU name.
- **Checklist.** Read
  `docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md` at `6e2aa020` and at
  the current `origin/main` (`d6f221a2f5`); the file is byte-identical at both
  (`284312374f…`). Read the merged C15 statement in
  `docs/r1/reports/g5_t1_release_inputs_20261202/RECORD.md` (`fa3b6bdd…`).
- **Merge provenance.** Checked parentage with `git cat-file -p` and
  `git merge-base --is-ancestor` for `7c6b5657`, `0e3073630`, `6e2aa020`.

## Verification of the listed digests

| Artifact | RECORD / committed value | Live value (independent) | Result |
|---|---|---|---|
| `_node/SEAL_RECEIPT.json` | `2d38e782…f118c` | `2d38e782…f118c` | match |
| attempt `SEAL_RECEIPT.json` | `0a37a110…0edbe` | `0a37a110…0edbe` | match |
| `job_record.json` | `ca670255…be0cd` | `ca670255…be0cd` | match |
| `diagnostics.json` | `d79a48a3…4c17` | `d79a48a3…4c17` | match |
| `out.tar` | `2d16600e…1198c` | `2d16600e…1198c` | match |
| `SHA256SUMS` | `87131f5e…2efa` | `87131f5e…2efa` | match |
| `node.log` | `2c51c861…519b74` | `2c51c861…519b74` | match |
| server seal receipt | `f953638e…769d` | `f953638e…769d` | match |
| `server_record.json` | `83383026…fc834` | `83383026…fc834` | match |
| `server_end.json` | `9a770c02…d5521` | `9a770c02…d5521` | match |
| `server.tar` | `4cb2a69f…907322` | `4cb2a69f…907322` | match; equals receipt `files["server.tar"]` |
| registered span | `f953638e…769d` | `f953638e…769d` | match; byte-identical to server receipt |
| `server_log_sha256` | `b773bed3…eb6d` | not re-derivable | log was unlinked at seal; receipt, span and `server_end.json` all carry this value |

`sha256sum -c SHA256SUMS` returned 0 with `out.tar`, `job_record.json` and
`diagnostics.json` all OK. The attempt seal receipt’s `files` map covers those three
plus `node.log` and `SHA256SUMS`; every one matches. The node receipt fields
(`ended: STOP on record: campaigns-wave1/attempt-1`, `kind: node`, run id,
`seal_mode: procedural`, note/spec digests, one attempt, `copied: []`, `files: {}`)
match the live receipt. The job record’s `engine_rc 0`, `stop_class: timing`,
`K = 10`, `gpu_seconds 19527.8`, `stop` text and counts match the diagnostics and the
RECORD. The merged addendum-4 STOP record (`0e3073630` merge of `7c6b5657`, also
present in `6e2aa020`) carries the same `engine_rc`, `stop_class`, STOP text, campaign
counts, `19,527.8` GPU-s, `K = 10`, node/attempt/server digests and `ended` value; I
found no disagreement.

The committed collector output at `7bb3dd851` is byte-identical to the fresh run:

| Output | Committed SHA-256 | Fresh-run SHA-256 |
|---|---|---|
| `seals_addendum_4_node.json` | `1ae5fcf5…b9e6` | `1ae5fcf5…b9e6` |
| `seals_addendum_4_server.json` | `60d1b71b…96e4` | `60d1b71b…96e4` |
| `seals_addendum_4.json` | `777452f0…0155` | `777452f0…0155` |

Both parts have `errors: []`; the merge has `consistency_failures: []`.

## Findings

**F1 — MINOR (wording/count in the `closed: false` paragraph).** The sentence “All
four G.5 addenda proposer receipts on TASL-7 show the same `closed: false` with a
registered `stopped_utc` and `span_seconds`” undercounts the files. There are six
sealed proposer receipts across the four addenda: addendum 1 `server-1` and
`server-2`, addendum 2 `server-1`, addendum 3 `server-1` and `server-2`, addendum 4
`server-1`. All six are `closed: false` and all six carry `stopped_utc` and
`span_seconds`; the substantive point is correct, but “all four … receipts” is not.
Also, “the deliberate `close-server` crash path” is imprecise: `close-server` is the
recovery path for a server that ended without `server_end.json` (a crash), and
`seal_server` sets `closed = bool(end.get("closed"))`, with only `close_server`
writing `"closed": True`. Suggest “all six receipt files across the four addenda”
and “the `close-server` recovery path after a crash”. No hash, count, STOP or
release status changes.

**F2 — MINOR (scope of “closes the Addendum 4 item”).** The checklist row 32 misses
“Reviewed node and run seals and attempt ledger”; the record says it closes that
item “for the node/attempt/server seals and the attempt ledger” and simultaneously
says no addendum-run-level seal exists. That is defensible if “run seals” in the row
means the proposer/server seal the record supplies, but the sentence reads as a full
row closure while the separate row 33 (“four addendum run receipt digests”) remains
open. There is no `_run` seal for addendum 4, and in fact no `_run` seal for addenda
1–4: each sealed addendum root on TASL-2 contains only its node directory, and
`seal_run`’s target `sealed_run(spec)/_run` is absent. If “partial” in line 148 is
meant to describe the four-digest item, it is 0/4 addendum run receipts, not a
partially supplied subset. The overall checklist row 33 is partial because the main
run seal exists, but the four addendum receipts are all absent. Suggested fix: say
the Addendum 4 row is closed for the node/attempt/server seal and ledger part only,
and record the run-level item as “0/4 addendum run receipts; still open”. This is a
scope/wording issue; the underlying evidence and the STOP verdict are unaffected.

**F3 — MINOR (C15 “12 nodes” parenthetical).** The record says the merged C15
statement “still names 12 nodes (node 8, MetaMaze, both 1GC)”. The statement does
name 12 nodes: the seven sealed main nodes plus node 8, Titanic, MetaMaze, ETTh1 and
Forest Cover — equivalently, the eight-node final primary set (seven main plus
Titanic) plus node 8, MetaMaze and both 1GC. The parenthetical lists only the four
non-primary nodes, so as a gloss on “12 nodes” it is incomplete and can read as if
the 12 were those four. The final-roster sentence in the same paragraph (eight
primary; Forest Cover a conditional 1GC sibling) is correct, and the C15 rows remain
pending on `origin/main`. Suggested fix: “12 nodes (the eight primary plus node 8,
MetaMaze and both 1GC)”. No factual change to the roster or the pending status.

**F4 — MINOR (missing wrapper-exit caveat).** The record cites `engine_rc 0` and
“internally consistent” but does not mention that the sealed `node.log` records
`NODE_EXIT=2` / `systemd_run_rc=2` (the wrapper’s timing-STOP exit). The merged STOP
record discloses `NODE_EXIT=2`, and it does not contradict `engine_rc 0`: the engine
returned 0, the wrapper exited 2 on the STOP. Still, a reader of this record alone
could read “internally consistent” as exit-0 throughout. Suggested fix: add the
`NODE_EXIT=2` sentence and state that it is the wrapper STOP, not an engine failure.
No number, digest or verdict changes.

**F5 — MINOR (collector does not re-derive the clear `server_record.json` hash).**
`collect_server()` reports the receipt’s `server_record_sha256` (`83383026…`) but
never hashes the clear `src/server_record.json`; the table in the RECORD likewise
lists “Server record sha256” without saying it is a receipt field. I independently
hashed the live clear record and it is `83383026…`, matching the receipt, and
`server_end.json` binds the same value, so the digest is correct. The reproduction
nevertheless does not itself prove the clear record still has the sealed bytes.
Suggested fix: add `sha(src / "server_record.json")` to the server part (as the node
part already hashes every attempt file) and label the table value accordingly. The
`server_log_sha256` is correctly scoped: the clear log was unlinked, so it can only
be cross-checked between receipt, span and end, not re-hashed.

## Live-state checks

- TASL-2: `gpu0.lock`, `cpus-0-3.lock`, `cpus-4-7.lock` are all present and 0 bytes
  (mtime `2026-12-03 16:30:40Z`), no tmux server, and no G.5/compute process beyond
  the review SSH itself; the recorded PIDs `2027032` are gone. TASL-7: `gpu0.lock` is
  0 bytes, no `llama-server` process, no `llama-server.log` in the clear proposer
  directory. This corroborates the record’s “leases free / no holder” claims; I did
  not reproduce the historical collection instant, only the current state.
- TASL-7 GPU is `NVIDIA GeForce RTX 4090`; the server record’s PID `3736340` and
  `started_utc 2026-12-03T10:55:34Z` match the receipt and span. TASL-2 uid is 1008.
- Arithmetic: `19527.8/3600 = 5.424388…` → `5.4244`; `351568.2 + 19527.8 =
  371096.0`; `371096.0/3600 = 103.082222…` → `103.0822`; `103.0822/425 = 24.2546%` →
  `24.25%`. `19762/3600 = 5.489444…` → `5.4894`. All correct.
- The collector’s static path reads no label/evaluation table and uses no tar
  library: it hashes `out.tar`/`server.tar` in place, runs `sha256sum -c`, parses the
  sealed receipts, `server_end.json`, the registered span and the two companion
  JSONs, and emits only selected metadata fields. `llama-server.log` is only
  `.exists()`-tested. At the first-pass tip it did not parse `server_record.json`
  (see F5); the final-tip collector now re-hashes it (Addendum).

## First-pass final-tip check (`7bb3dd851`)

`7bb3dd85116a5a154fa332a8a1ef27a875be25f8` was the final tip at the first pass (parent
`cfdffd13b`; base `6e2aa020`), and the body above is written against it.
`git diff cfdffd13b 7bb3dd851` is exactly `1 file changed, 1 insertion(+), 1
deletion(-)`, the line-18 citation change.

The correction itself is right. `7c6b5657` is a direct parent of `0e3073630`
(`git cat-file -p 0e3073630`: parents `2946073a` and `7c6b5657`), and `0e3073630` is
on `origin/main`. `6e2aa020`’s parents are `0e3073630` and `db0afdc31`; `7c6b5657`
is not a parent of `6e2aa020`. Thus `0e3073630` is the merge commit that actually
merged the reviewed `7c6b5657` into main, and the corrected sentence is accurate.
The other four package files are unchanged between the two tips, so the earlier
hash evidence carries over.

At review time `origin/main` was `d6f221a2f5`, ahead of `6e2aa020`; the checklist is
unchanged between the two (`284312374f…`), so the record’s `6e2aa020` citation and
the C15 mapping remain valid for the file it cites. The deliverable branch is not on
`main`; the review branch is `compute-20261203-06-addendum4-seal-receipts-review`,
cut from `7bb3dd851`, with only this review file added.

## Addendum — final tip `d257d1000`

The deliverable advanced two commits after `7bb3dd851`: `6ab2366a6` applies F1–F5
and `d257d1000` records the live clear-server-record re-hash in the Method and the
proposer table. `git diff --stat 7bb3dd851 d257d1000` is four files, +45/−13
(`RECORD.md`, `collect_seals.py`, `seals_addendum_4_server.json`,
`seals_addendum_4.json`). The requested `9cd64ed6..d257d1000` diff additionally
shows this review file deleted, because `9cd64ed6` is the review branch and is not
an ancestor of the deliverable; the four deliverable files are the whole substantive
change. I re-read the four-file diff and re-ran the collector on both hosts.

- **F1 closed.** `RECORD.md` now says “All six proposer receipts across the four G.5
  addenda on TASL-7 (addenda 1 and 3 have `server-1` and `server-2`) …” and “the
  flag marks the `close-server` recovery path after a crash (`closed: true`)”.
  The count, the addendum-1/3 two-server detail and the path wording are exact.
- **F2 closed.** `RECORD.md` now says “This supplies the checklist's Addendum 4 …
  part” and “the checklist's separate 'four addendum run receipt digests' item
  therefore remains open for this addendum (0/4 addendum run receipts)”. This is
  the correct scope: row 33 is open, and no addendum `_run` seal exists for addenda
  1–4.
- **F3 closed.** `RECORD.md` now says “12 nodes (the eight final-primary nodes plus
  node 8, MetaMaze and both 1GC)”. That is the correct decomposition of the merged
  C15 statement's 12 nodes.
- **F4 closed.** `RECORD.md` line 97 now has the “Wrapper exit | `NODE_EXIT=2`;
  `systemd_run_rc=2` …” row, with the STOP-shaped wrapper exit described as not a
  worker failure. It matches the sealed `node.log`.
- **F5 closed.** `collect_server()` now hashes the clear `server_record.json` and
  records `server_record: {sha256, matches_receipt, matches_server_end}`; `merge()`
  adds a consistency failure if the object is absent or either match is false. The
  Method and the proposer table now state the live re-hash. The regenerated
  `seals_addendum_4_server.json` and `seals_addendum_4.json` carry
  `server_record: {sha256: 83383026…, matches_receipt: true,
  matches_server_end: true}`.

**Re-run and final-tip hashes.** Re-ran the new `collect_seals.py` on TASL-2
(`node`) and TASL-7 (`server`) and merged locally; all three outputs are
byte-identical to the committed files: node `1ae5fcf5…` (unchanged from the first
pass), server `1a75e304…`, merged `e24e028a…`. The node part still has
`sha256sum_rc: 0`, `failures: []` and `receipt_file_mismatch: []`; the server part
has `errors: []`; the merge has `consistency_failures: []`. The sealed-tree digests
are unchanged and the collector re-run reproduces the RECORD values. The new package
file hashes are `collect_seals.py` `8948f10e…`, `RECORD.md` `68049b14…`, node JSON
`1ae5fcf5…`, server JSON `1a75e304…`, merged JSON `e24e028a…`.

**No new findings.** F1–F5 are closed; I found no new evidence, digest, wording or
scope defect in the two new commits. The STOP (timing), the zero-label consequence
and the release mapping are unchanged, so the verdict stands:
`ACCEPTED WITH MINORS` (all minors now closed).

VERDICT: ACCEPTED WITH MINORS
