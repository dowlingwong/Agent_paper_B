# Independent review — T1 release inputs, sealed G.5 addendum-3 `gc7rc_etth1`

**Reviewed tip:** `8cc8432b2f84b6f6a4c4709f1077470df6125b4d`
(branch `compute-20261203-02-addendum3-seal-receipts`).
**Final-tip addendum reviewed:** `0c0cf5b710dbaa248ceeb1392ba0038bb2b4fd15`
(`origin/compute-20261203-02-addendum3-seal-receipts`); see the Addendum below.
**Package:** `docs/r1/reports/g5_t1_release_inputs_addendum_3_20261203/`:
`RECORD.md`, `collect_seals.py`, `seals_addendum_3.json`.
**Review mode:** read-only over SSH to TASL-2 with `export LANG=C`; the only file
written is this review. No deliverable file was edited.

## What was checked and how

- **Sealed tree.** Enumerated
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_3/gc7rc_etth1/`
  and found exactly four attempt directories: `campaigns-wave1/attempt-1`,
  `audits-wave1/chunk-0/attempt-1`, `campaigns-wave2/attempt-1`,
  `audits-wave2/chunk-0/attempt-1`. There is no `attempt-2`, no additional chunk
  directory, no `audits-wave1` extra chunk, no symlink, and no `remote*`/`tasl7*`/
  `claim*` artifact.
- **Hashes.** Recomputed SHA-256 of `_node/SEAL_RECEIPT.json`, all six `_node`
  copied files, every attempt `SEAL_RECEIPT.json`, every `job_record.json`,
  every `diagnostics.json`, every `SHA256SUMS`, every `out.tar`, and every
  attempt `node.log`; compared each with the RECORD and `seals_addendum_3.json`.
- **Manifests.** Ran `sha256sum -c SHA256SUMS` in each of the four attempt
  directories and recorded the exit code and checked-line count.
- **Metadata.** Re-read `engine_rc`, `stop`, `stop_class`, `K`, `gpu_seconds`,
  `worker_host`, `affinity`, `lease`, `cpu_leases`, `run_id`, `spec_sha256`,
  `addendum_note_sha256` from all four `job_record.json`; read only the
  corresponding `K`/`stop`/`stop_class`/`wave_e5`/`label_seed_runs` fields from
  the four `diagnostics.json`.
- **Wave checks.** Re-read and re-hashed both `_node/wave_checks_wave1.json` and
  `_node/wave_checks_wave2.json`, including the exact `stops` and `warnings`
  wording.
- **Reproduction.** Re-ran the committed `collect_seals.py` unmodified against
  the live tree (`ssh tasl2 'python3 -' < collect_seals.py`) and compared its
  stdout with the committed JSON (`diff`); the output is byte-identical.
- **Arithmetic.** Recomputed the addendum GPU-second sum, the GPU-hour
  conversions, the cumulative total and the 425 GPU-h fraction; also re-derived
  the prior total from the sealed main, addendum-1 and addendum-2 trees.
- **Helper label.** Checked the `node_finished()` implementation in
  `sweep2/t1_tasl/g5_seal.py` to see why the node receipt says
  `wave 2 checked`.
- **Extra provenance.** Independently hashed the addendum-3 proposer records and
  server spans, and checked the signed addendum note against the recorded
  `addendum_note_sha256`.

## Node receipt and `_node` copied files

`_node/SEAL_RECEIPT.json` recomputed:
`7bbc159e974a7177908b94b9f4f99247c9543777bea42389e71b8c5fbfacac1c`, exactly
the RECORD value. Receipt fields: `sealed_utc 2026-12-03T10:54:53Z`,
`ended "wave 2 checked"`, `kind "node"`,
`run_id c3_t1_labels_20261128_addendum_3`, `seal_mode "procedural"`,
`addendum_note_sha256 903eb07a42affdd6f660847388ef3b318da3b50e62d0aed4a4ce8cfe05e1093b`,
`spec_sha256 6c3323cae31c1f4e9433412143538dc3045323364f7b29b8d77c003464592758`,
four attempts, six copied files. The receipt's attempt list resolves exactly to
the four sealed attempt directories above, in the RECORD's table order.

| `_node` file | Recomputed SHA-256 | Matches RECORD/JSON |
|---|---|---|
| `SEAL_RECEIPT.json` | `7bbc159e974a7177908b94b9f4f99247c9543777bea42389e71b8c5fbfacac1c` | yes |
| `wave1_plan.tar` | `d6bdf98e7308cb08dd3811bdd76378cb18c045e34d799ef03ec2fef197f77b58` | yes |
| `wave1_plan_index.json` | `88d7de444d9cd6bcbc7446f5d27a9086c158cc73f2be19bef48d2f7365108860` | yes |
| `wave2_plan.tar` | `12da7a0d9af87fdf26c134d279e4728b6beda6431dbe248111b17e6491353cc2` | yes |
| `wave2_plan_index.json` | `6a108171d3ea2d4b35c468d25dd445d59998b66380fc05151683dd0f60419288` | yes |
| `wave_checks_wave1.json` | `3fa317508bb91d3ef0f0376e36dc9c632c85500127a9e794fb4fb81047a1668c` | yes |
| `wave_checks_wave2.json` | `4ffaae55d99c07e9b1d74f9d086a1c137d0758a35d290bd009b58ca82f1bb6fd` | yes |

The six hashes in the node receipt's own `files` map also match the actual
files; the node receipt hash is not self-referential (the receipt is not in its
own `files` map), as expected.

The signed addendum note on main hashes to
`903eb07a42affdd6f660847388ef3b318da3b50e62d0aed4a4ce8cfe05e1093b`, matching
the node receipt, all four job records and the addendum binding. The parent G5
note hashes to
`4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`, matching
the addendum note's `base_g5_note` line.

## Attempt ledger

All four attempts are in the node receipt's order, which is also the RECORD
table's order. Every attempt has `engine_rc 0`, `stop null`, `stop_class null`,
`K 10`, `worker_host "TASL-2"`, `run_id c3_t1_labels_20261128_addendum_3`,
`spec_sha256 6c3323ca…` and `addendum_note_sha256 903eb07a…`.

| Attempt | `SEAL_RECEIPT.json` SHA-256 | `job_record.json` SHA-256 | `diagnostics.json` SHA-256 | `SHA256SUMS` SHA-256 | `out.tar` SHA-256 | GPU-s |
|---|---|---|---|---|---|---|
| `campaigns-wave1/attempt-1` | `ad31d93c4b39adcc914e8075fb79e6f06ef94b9a3d796cf3d20006c00b42fb48` | `98afce018017487049c1636a82dfb42eca37ae3ea8e6ebe80b8a5ea4783dc507` | `e156e8987002c49d6da963768e814f2822d8959131bee94e0538bb808fbc511a` | `374b1de5a8e7cbf01c4aee17d2789f383ca8629a00ecf1aaf97b7fb1bdfd0c6f` | `4307509a2144ca29385d8009430ff63282225bb74d11866001024758e6bad318` | 1,873.6 |
| `audits-wave1/chunk-0/attempt-1` | `b8354e6386620ce6396d9b54cc0548970ce1123f48f763b04a850f4ab111f24b` | `d2d7db6122ec1d7db5d9c2562a31cd5584b08e502c55b0cb48c9b2cf0bd12886` | `2334bd84ae4725c9f8d3db95170ed266b5c950fa92163e89bc7ef51ba0045d2e` | `382822b15501461f70b40e505d731c581164414fce95704f90521aa4f80c88b9` | `5b49e2e57842a3276f6b229d2d4a77bff750474751574d1554eb01d1953bbee7` | 4,838.6 |
| `campaigns-wave2/attempt-1` | `ac4be670b204b59c9e3d793ba5cf460a85e85cc1367f1517640dddc96b7e8d1d` | `b87a5ca56c56cc3993686d490eb0f877d0df4cf5a9c79dc4bc354c2f852465e2` | `056699b48fd68f575ee55f82b0df5f673e89cf92b2f4e89464e9371ec3b6b2bf` | `33bf9b7485f823f211992ef5970ac163681490ead42d7600137d30299f14b751` | `8ff5b7290cb40e4d469991bfbc79cc06fb4cf47d09c7c0409601306ee35d31c7` | 4,367.5 |
| `audits-wave2/chunk-0/attempt-1` | `6a241d40510916ed1314f7b3fcc225cae5b3e6bb789e64062e7877af95daed78` | `a4a6e73d9b818a2f67df6e8c2ada98223be18b85403f9938e382c282e4b5e098` | `2a6498428fc738da4cf372d49063f2cda09e73c33f3fcd2dc6f0f1f002c846a8` | `ae5a5fa120a22f86708f231cd62fefdbd1e2b364b08e38dfbe216456bf4a8c76` | `f99aad50be5003b25a00cd32f2e9c90850ad9723b9e7c8097dc5bbe1e5455a52` | 10,547.8 |

Every `SEAL_RECEIPT.json` `files` map hash matches the actual file, including
`node.log` (hashes
`7e455027b2a447c58c515a7dc3315856ef808571cd5e307d29ab01fa0bfe10f7`,
`a029cc1d622249673fee63098e56bb93e9f25b1995934949e92c5b15794feb8e`,
`4f79d6711f0ea2b0e1081f9d358c1e226d4fe1aa8e0171d0379e26cbc975d9df`,
`f0a9655e91cb21177c3275edb64a078af19bd510e3bb913a7bb6260855b2945b` in
table order). `node.log` is receipt-hashed but is not one of the three transfer
files in `SHA256SUMS`; that is the seal script's intended split, and I verified
it independently against the receipt.

`sha256sum -c SHA256SUMS` in each attempt: **rc 0**, three checked entries
(`out.tar`, `job_record.json`, `diagnostics.json`), all `OK`; **4/4 PASS**,
12/12 checked files. The RECORD's 4/4 PASS statement is exact.

## Diagnostics and wave checks

- Both audit `diagnostics.json` files carry `K 10`, `stop null`,
  `stop_class null`. The two campaign `diagnostics.json` files have no `K` key
  (the collector's `K_diag` is therefore `null` for them); their `stop` and
  `stop_class` are `null`.
- Wave-1 audit `wave_e5`: `audited 41`, `divergent_label 8`,
  `label_seed_runs {ok 170, divergent 40, infrastructure 0}`;
  wave-2 audit `wave_e5`: `audited 91`, `divergent_label 31`,
  `label_seed_runs {ok 290, divergent 155, infrastructure 0}`. The cumulative
  audit counts are `8 + 31 = 39` divergent of `41 + 91 = 132` audited.
- `_node/wave_checks_wave1.json`:
  `3fa317508bb91d3ef0f0376e36dc9c632c85500127a9e794fb4fb81047a1668c`,
  `stops: []`, `warnings: []`, `wave 1`,
  `utc 2026-12-03T06:27:51Z`.
- `_node/wave_checks_wave2.json`:
  `4ffaae55d99c07e9b1d74f9d086a1c137d0758a35d290bd009b58ca82f1bb6fd`,
  `wave 2`, `utc 2026-12-03T10:54:17Z`, with exactly:

```json
"stops": [
 {"class": "node", "stop": 1,
  "why": "E5 divergence 39/132 on the label seeds above 0.2 (G5-DIV A)"}
],
"warnings": [
 "wave 2: in-campaign single-seed divergent share 0.23125 > 0.2 (early warning)"
]
```

  The class is exactly `node`, the stop value is exactly `1`, and the `why`
  string is exactly as quoted. The signed main note's G5-DIV A rule is
  `0.2 of the audited label proposals, E5 on the label seeds, from 40 audited,
  at the end of each wave's audits`; 132 audited is above the 40 minimum and
  39/132 is above 0.2, so the node STOP is correctly recorded.

## The `ended` helper label

The node receipt says `ended: "wave 2 checked"`, not `STOP on record`. This is a
helper-label artefact, confirmed in `sweep2/t1_tasl/g5_seal.py`:
`node_finished()` returns `"wave 2 checked"` as soon as
`wave_checks_wave2.json` exists (lines 397–398) and only afterwards scans the
wave-check `stops` lists for a node/timing STOP (lines 402–404). The STOP is
nevertheless present in full in the sealed `wave_checks_wave2.json` and in the
node receipt's `files` hash for that file. The label is not a verdict, does not
contradict the sealed STOP, and changes no hash, seal or verdict. The STOP
remains a node-class G5-DIV A STOP.

## Arithmetic

- Addendum 3: `1,873.6 + 4,838.6 + 4,367.5 + 10,547.8 = 21,627.5 GPU-s`.
  `21,627.5 / 3600 = 6.007638888… → 6.0076 GPU-h`. Correct.
- Prior sealed total, independently re-derived from the sealed trees:
  main run `229,966.6` (31 job records across the eight sealed main nodes)
  `+ addendum 1 96,929.7` (seven attempts) `+ addendum 2 3,044.4` (one
  campaigns-wave1 attempt) `= 329,940.7 GPU-s`. This is exactly the prior
  figure the RECORD uses.
- Cumulative: `329,940.7 + 21,627.5 = 351,568.2 GPU-s`.
  `351,568.2 / 3600 = 97.6578333… → 97.6578 GPU-h`.
  `97.6578 / 425 × 100 = 22.9783… → 22.98 %`. Correct.
- `39 / 132 = 0.2954545… → 29.5 %`. Correct.
- Robustness of the STOP: wave-1 alone is `8/41 = 19.5 %` (below 0.2, so no
  earlier STOP); wave 2 alone is `31/91 = 34.1 %`; cumulative is `39/132 =
  29.5 %`. Both the cumulative and the wave-2-only readings are above 0.2, so
  the choice of denominator does not change the STOP.

No arithmetic error was found.

## Additional checks

- **Reproduction.** The committed `collect_seals.py` re-run against the live
  tree produced stdout byte-identical to `seals_addendum_3.json` (`diff` empty,
  no errors), so the companion JSON is reproducible from the sealed tree.
- **S13 leases.** All four job records name `gpu0.lock`, `cpus-0-3.lock`,
  `cpus-4-7.lock` and `cpus-16-31.lock`, all held by the same PID within an
  attempt, with `affinity [16, …, 31]`. PIDs in table order: `1795044`,
  `1819855`, `1879273`, `1920604`, matching the RECORD. No lease is missing.
- **Attempt count.** The node receipt lists exactly four attempts; the sealed
  tree contains exactly those four attempt directories and no extra chunk.
- **No remote chunk.** The sealed node tree contains no TASL-7/remote/claim
  artifact, consistent with the RECORD's "none registered for this node".
- **Content exposure.** The RECORD and `seals_addendum_3.json` contain only
  counts, hashes, paths, timestamps and process/lease metadata; I found no label
  value, evaluation value, campaign-ledger row or payload content reproduced in
  either. The `wave_e5` and `label_seed_runs` figures are aggregate counts, not
  label or evaluation values.
- **Proposer provenance.** The RECORD's four proposer hashes all verify:
  `server_record.json` server-1
  `2f83b2c00d70ed66008912fbee869294e06231d0cb3229498714d5b55ac8fd1d`,
  server-2
  `6e072502ecc384dabdbd447ee4a7f365d31c04af1b1583eed7e163b30cf16291`,
  server-1 span `server_end.json`
  `744164c83de4a283bc5a814781f793817d60525d5b6203a1b503c916453a739e`,
  server-2 span
  `04cb81c2fd4599ecadaee5b4527410a35c5e032dfabfdc0427b4a6ef533045ec`.
  See finding M2 for the path wording.

## Findings

**M1 (MINOR, wording).** The Method says "No sealed payload (`out.tar`, campaign
ledger, audit rows) was opened." The `sha256sum -c` check necessarily reads the
bytes of `out.tar` (and the receipt hashes cover it), so "opened" is imprecise
if read literally; the intended and actual behaviour is "not extracted or
parsed; hashed in place only." Suggested fix: say that explicitly. No digest,
count or verdict depends on this sentence.

**M2 (MINOR, provenance).** The Totals row for proposer records/spans gives
paths that do not resolve on TASL-2:
`records/c3_t1_labels_20261128_addendum_3/server_record.json` and
`server_record_server-2.json` do not exist (there is no
`records/c3_t1_labels_20261128_addendum_3` directory). The actual records are
`/home/dowling/r1_tracks/t1_tasl/proposer_g5/c3_t1_labels_20261128_addendum_3/server-1/server_record.json`
and `.../server-2/server_record.json`; the spans are on TASL-7 at the
correspondingly named `server-1/server_end.json` and `server-2/server_end.json`
under the same `proposer_g5/...` run directory. All four hashes match the
RECORD exactly. Suggested fix: state the root and host and correct the
filenames. No evidence value, seal or verdict changes.

**M3 (MINOR, companion-JSON clarity).** `seals_addendum_3.json` emits
`"K_diag": null` for the two campaign attempts because the collector uses
`.get("K")`; those diagnostics have no `K` key at all. This conflates "field
absent" with "field present and null" for a JSON reader, although the RECORD's
sentence ("K = 10 in every job record; 10 in both audit diagnostics") is exact.
Suggested fix: add a `K_diag_present` boolean or omit `K_diag` when absent. No
value or verdict changes.

**M4 (MINOR, provenance/clarity).** The cumulative row
`329,940.7 + 21,627.5 = 351,568.2` does not show the composition of the prior
`329,940.7`. I re-derived it as main sealed run `229,966.6` + addendum 1
`96,929.7` + addendum 2 `3,044.4` = `329,940.7`; all three components were
independently summed from the sealed trees. Suggested fix: show the breakdown
or cite the addendum-1 and addendum-2 records. The arithmetic itself is
correct.

No MAJOR finding was found. None of M1–M4 changes a hash, verdict, seal or
release status. The node remains a sealed G5-DIV A node STOP and contributes no
T1 label.

## Scope statement and what I did not verify

I read no label value, no evaluation value, no test/evaluation partition, and
no campaign ledger or audit row. I did not extract, parse or inspect the
contents of any `out.tar`; `out.tar` was hashed in place only. I did not re-run
any job, re-seal anything, or create a run-level receipt. I did not verify the
GPU-hour metering of the separately metered TASL-7 proposer spans, nor the
run-final addendum receipt, closed server spans, remote claims or final K = 10
lock, all of which the RECORD explicitly leaves to the run-final step.

## Addendum — final tip `0c0cf5b71`

**Exact diff checked.** `git diff --stat 8cc8432b2f84b6f6a4c4709f1077470df6125b4d
0c0cf5b710dbaa248ceeb1392ba0038bb2b4fd15` is `1 file changed, 6 insertions(+),
5 deletions(-)`, two hunks, and `--name-status` lists only `M
docs/r1/reports/g5_t1_release_inputs_addendum_3_20261203/RECORD.md`. No evidence
file, no `out.tar`, no `seals_addendum_3.json`, no `collect_seals.py` and no
other path changed. Blob IDs: `seals_addendum_3.json`
`a016d40039c6bbae398801cecf69a96f09f7fc05` at both tips; `collect_seals.py`
`a5db313929e553f32e1851f2ec2ccc05b16245ec` at both tips; `RECORD.md`
`1e74d62f40af8aab890d8788938d590d7056291a` →
`8baceccaecc87244e3713c6a047f1463a4a881a8`.

**The three edits are exactly the minors.** M1: the Method now says the sealed
payload was "extracted or parsed" and that `out.tar` "was read only by
`sha256sum` in place" (replacing "was opened"). M4: the cumulative row now
shows `329,940.7 (main 229,966.6 incl. node 8 + addendum 1 96,929.7 + addendum
2 3,044.4) + addendum 3 21,627.5 = 351,568.2 GPU-s = 97.6578 GPU-h (22.98 % of
425)`. M2: the proposer rows now say "on TASL-7" and give
`proposer_g5/c3_t1_labels_20261128_addendum_3/server-{1,2}/server_record.json`
and the corresponding `server_end.json`; I verified all four hashes on TASL-7
and they match the values already in the RECORD.

**Evidence unchanged at the final tip.** The committed collector re-run against
the sealed tree is still byte-identical to the unchanged `seals_addendum_3.json`;
all 26 receipt-recorded evidence hashes re-verify with 0 mismatches; all four
`sha256sum -c SHA256SUMS` still return rc 0 with 3/3 `OK`;
`_node/SEAL_RECEIPT.json` is still
`7bbc159e974a7177908b94b9f4f99247c9543777bea42389e71b8c5fbfacac1c`;
`wave_checks_wave1.json` is still
`3fa317508bb91d3ef0f0376e36dc9c632c85500127a9e794fb4fb81047a1668c` with
`stops: []`; `wave_checks_wave2.json` is still
`4ffaae55d99c07e9b1d74f9d086a1c137d0758a35d290bd009b58ca82f1bb6fd` with the
same `class: node`, `stop: 1` and `why: "E5 divergence 39/132 on the label
seeds above 0.2 (G5-DIV A)"`. The G5-DIV A STOP is unchanged, so the node still
contributes no T1 label.

**M3 remains open.** `seals_addendum_3.json` still emits `"K_diag": null` for
the two campaign attempts (whose diagnostics have no `K` key), while the
RECORD wording "K = 10 in every job record; 10 in both audit diagnostics" is
exact. This is a documentation/companion-JSON clarity minor, not an evidence
defect; it was deliberately left alone so the committed collector continues to
reproduce the JSON byte-for-byte.

The verdict stands: **ACCEPTED WITH MINORS**. No hash, seal, STOP, evidence
value or release status changed.

VERDICT: ACCEPTED WITH MINORS
