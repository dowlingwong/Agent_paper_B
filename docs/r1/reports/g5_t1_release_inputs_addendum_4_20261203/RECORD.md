# T1 release inputs — sealed G.5 addendum 4 `gc7rc_forestcover` (Compute record; node timing STOP)

Task `compute/20261202-03` (T1 release inputs), addendum continuation under the standing G.5 card
`compute/20261202-01`; read-only, after the G.5 job checks. From
`docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md` on `main` `6e2aa020` (the Addendum 4
row names "Reviewed node and run seals and attempt ledger — Compute / reviewer"; the P11 C15 and
run-seal rows name Compute). Base `6e2aa020ce5bff133695f36609474f1962dfa7a3`. This record supplies
the node receipt digest, the attempt ledger, the seal verification and the proposer-span binding for
the sealed addendum-4 node. It launches no job, moves no file, re-seals nothing and chooses no
disposition.

## Verdict

**STOP (timing) — the sealed addendum-4 `gc7rc_forestcover` node carries a protocol timing STOP and
contributes no T1 label.** The one campaign attempt is sealed and internally consistent
(`engine_rc 0`, `stop_class: timing`, `K = 10`, `sha256sum -c` 3/3 PASS), and the node receipt, the
attempt ledger and the proposer span all verify against the hashes already reported in the merged
addendum-4 record (`0e3073630` merge of `7c6b5657`). The STOP is the signed R1-G1B-TIMEOUT / G.4
timing rule: the campaign's run median is above the declared basis and "the author decides". It is a
protocol result, not an infrastructure or determinism failure.

Under **R1-G5-METAMAZE-EXCLUDED (2)** and the signed G.5 rules, addendum 4 enters the T1 release only
"if it seals without a node STOP". It did not seal without a node STOP. The author's A/B/C disposition
(A: exclude, recommended; B: re-base and rerun under a signed amendment; C: exclude now, rerun later)
is still open. This record does not choose it; it makes the release-package facts exact so the
coordinator and author can close the row. No audits ran, so no wave check and no audit value exists.

## Authority and binding

| Item | Value |
|---|---|
| Signed addendum note | `docs/r1/authorizations/c3_t1_labels_20261128_addendum_4.md` sha256 `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` |
| Spec | `sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json` sha256 `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` |
| Run / node / wave / attempt | `c3_t1_labels_20261128_addendum_4` / `gc7rc_forestcover` / 1 / 1 |
| Signed STOP rule | R1-G1B-TIMEOUT; G.4 timing STOP; author decides |
| Worker | TASL-2, CPUs 4–7 (`affinity [4,5,6,7]`), uid 1008 |
| Proposer | TASL-7, RTX 4090, `server-1`, pid 3736340 |

## Method

- TASL-2 was read only for the node and its attempt, and for the registered proposer span the client
  writes under `runs/<run>/_server_spans/`; TASL-7 was read only for the sealed proposer and the
  clear proposer directory. The collector is `collect_seals.py` next to this record.
- For the attempt, `SHA256SUMS` was verified in place (`sha256sum -c`, 3/3 entries) and every file the
  attempt seal receipt records, including `node.log`, was re-hashed and compared with the receipt.
  `job_record.json` supplied `engine_rc`, `stop`, `stop_class`, `K`, `gpu_seconds`, `out_tar_sha256`,
  `lease`, `cpu_leases` and `affinity`; `diagnostics.json` supplied the independent `stop`,
  `stop_class`, check and count fields.
- For the proposer, the sealed `server.tar` was hashed and compared with the seal receipt's `files`
  entry; the clear `server_record.json` was re-hashed and compared with both the receipt field and
  `server_end.json`; the clear `server_end.json` was hashed and compared with the receipt's
  `server_end_sha256`; the registered span was hashed and compared field by field with the receipt. No `server.tar` or
  `out.tar` was extracted or parsed, and `llama-server.log` (which holds prompts) is not read.
- No label or evaluation value is read: this record carries counts, digests, process/lease metadata
  and verdicts only. The sealed campaign wrote no audit or label table.

## Node receipt

| Item | Value |
|---|---|
| `_node/SEAL_RECEIPT.json` sha256 | `2d38e782f7a86447eabb554fc3812746dc3df102cc2ed103d7d12472e1ff118c` |
| Sealed (UTC) | `2026-12-03T16:25:21Z` |
| Ended | `STOP on record: campaigns-wave1/attempt-1` |
| Kind / run id | `node` / `c3_t1_labels_20261128_addendum_4` |
| Seal mode | `procedural` |
| Addendum note sha256 | `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` |
| Spec sha256 | `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` |
| Attempts (node receipt order) | 1: `campaigns-wave1/attempt-1` |
| `copied` / `files` | `[]` / `{}` (the node receipt copies no node-level file) |
| Sealed node path | `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_4/gc7rc_forestcover/_node` |

## Attempt ledger

| Attempt | Seal receipt sha256 | `engine_rc` | `stop` | `stop_class` | K | GPU-s | `sha256sum -c` |
|---|---|---|---|---|---|---|---|
| `campaigns-wave1/attempt-1` | `0a37a110797eee2831175e96875f9d5f86e9f6ea18dc32e00f5800847d00edbe` | 0 | timing STOP (below) | `timing` | 10 | 19,527.8 | PASS (3/3) |

The job record's `stop` and the diagnostics' `stop` are the same text:

> `STOP: the median run time on the 4090 is above the declared timeout basis (R1-G1B-TIMEOUT; G.4's timing STOP): the author decides`

Attempt file digests (the first three are also the attempt's `SHA256SUMS` entries):

| File | sha256 |
|---|---|
| `out.tar` | `2d16600e86d9707445fe086dcf7f9cc9f938ff4aa66fb7447f64969d7c81198c` |
| `job_record.json` | `ca67025580402b0e8b3841b6f0652f73e9e66a1d0a8f8eb2cc20f23d624be0cd` |
| `diagnostics.json` | `d79a48a33dce57c37171ccb4d16af4c664ce333f124330197a671d96f70b4c17` |
| `SHA256SUMS` | `87131f5e56d3d1d4fb5226c2be7e6305458942720ddd9668f1cc3ea094802efa` |
| `node.log` | `2c51c8615ccd3004e6d1bdc359735a9343dca476aef2e1063f96de3226519b74` |

Timing and campaign counts (metadata only):

| Item | Value |
|---|---|
| Started / finished (UTC) | `2026-12-03T10:57:12Z` / `2026-12-03T16:22:40Z` |
| Wrapper exit | `NODE_EXIT=2`; `systemd_run_rc=2` (`node.log`; the STOP-shaped wrapper exit, not a worker failure) |
| Diagnostics checks | `run_median_over_basis = 1`; `requests_without_cache_prompt_false = 0` |
| Manager calls / proposals | 80 / 80 |
| Ran / kept / refused / timed out | 50 / 13 / 28 / 6 |
| Duplicate / divergent in campaign / invalid / infrastructure-final | 2 / 6 / 0 / 0 |
| Inert / prompt overflow / truncated | 0 / 0 / 0 |
| Shares | `ran_of_valid 0.625`, `invalid_of_calls 0.0`, `single_seed_divergent_of_proposals 0.075`, `infrastructure_final_of_proposals 0.0` |
| Ledgers | 4 |
| Worker card time | `19,527.8` GPU-s = `5.4244` GPU-h |

The job record records `K = 10`; the campaign `diagnostics.json` has no `K` key (`K_diag: null`).
This is the same companion-JSON clarity minor the addendum-3 review left open as M3; it changes no
number, and the collector reproduces it byte-for-byte.

Leases recorded by the job: `gpu0.lock`, `cpus-0-3.lock`, `cpus-4-7.lock`, all pid 2027032. At
collection all three have no holder, TASL-2 has no tmux server and no compute process, and TASL-7 has
no holder and no `llama-server` process.

## Proposer and registered span

| Item | Value |
|---|---|
| Server seal receipt sha256 | `f953638eb2710e31c9e51532c48fc0f81645f61c2b85f83b5c5458e41f1d769d` |
| Server record sha256 (receipt field; re-derived from the clear file) | `83383026caea5dc638fe6778287c779522d026d33f79e535280fff05eb2fc834` (matches the receipt and `server_end.json`) |
| `server_end.json` sha256 | `9a770c02dbf2aaae4bd07b6767404142830e5c7b68804e46555ef89ef6bd5521` |
| `server.tar` sha256 | `4cb2a69faad8d082d6813623ceaedf6e44dee88096665334342199e9c9907322` (matches the receipt) |
| `server_log_sha256` (in receipt and end) | `b773bed38b81a50ab01f9905761dc31b84ebfea68e5351b85f5a95db1b73eb6d` |
| Registered span sha256 | `f953638eb2710e31c9e51532c48fc0f81645f61c2b85f83b5c5458e41f1d769d` (the span file is the receipt copy under `_server_spans/`) |
| Started / stopped (UTC) | `2026-12-03T10:55:34Z` / `2026-12-03T16:24:56Z` |
| Span | `19,762.0` s = `5.4894` h |
| End basis | SIGINT 2, `server_rc 0` |
| `closed` flag | `false` in the receipt and span |

**On `closed: false`.** The server was stopped cleanly by SIGINT and the stop handler wrote
`server_end.json` with `server_rc 0`, `stop_signal 2` and the record/log digests, but without a
`closed` key; `seal_server` therefore records `closed: false`. All six proposer receipts across
the four G.5 addenda on TASL-7 (addenda 1 and 3 have `server-1` and `server-2`) show the same
`closed: false` with a registered `stopped_utc` and `span_seconds`; the flag marks the `close-server`
recovery path after a crash (`closed: true`) rather than a stopped server, not a server that is still
open. The release ledger should read a span with `stopped_utc`, `server_end` and
matching digests as closed; this record supplies that evidence. No `llama-server.log` remains in the
clear directory and no `llama-server` process runs.

## Wave checks and release consequence

There is no `wave_checks_wave*.json`: the campaign raised its timing STOP after four instances, so no
wave-1 audits, no `campaigns-wave2`, no `audits-wave2` and no node label table exist. `has_audits` is
false. Forest Cover therefore contributes **zero** label rows and zero evaluation rows to the T1
release, and must not appear in the assembly `expected_nodes` set or the release row while its STOP
stands.

This supplies the checklist's **Addendum 4 — "Reviewed node and run seals and attempt ledger"** part
for the node/attempt/server seals and the attempt ledger. No addendum-run-level seal exists for
addendum 4 (the sealed addendum root contains only the node directory, as it does for addenda 1–3);
the checklist's separate "four addendum run receipt digests" item therefore remains open for this
addendum (0/4 addendum run receipts) and should be recorded as such in the release package, not
invented here.

GPU-hour reporting: addendum 4 adds `19,527.8` worker GPU-s = `5.4244` GPU-h to the cumulative G.5
meter. With the addendum-3 record's cumulative `351,568.2` GPU-s = `97.6578` GPU-h, the carried total
is `371,096.0` GPU-s = `103.0822` GPU-h, `24.25 %` of the 425 GPU-h G.5 figure. This is a reporting
figure only; no threshold is crossed and the STOP does not change it.

## What remains for the T1 release (not this record)

1. The author's **Forest Cover A/B/C** disposition (A recommended). The coordinator routes it; no new
   Compute job is needed for A, and B needs a signed amendment before any rerun.
2. **P11 C15 final-roster assembly/release coverage** (Compute / tier-E). The merged C15 statement in
   `g5_t1_release_inputs_20261202/RECORD.md` still names 12 nodes (the eight final-primary nodes plus node 8, MetaMaze and both 1GC). The
   final roster is eight primary nodes (seven main + Titanic) with Forest Cover a conditional 1GC
   sibling; it must be re-scoped to the final roster, the three STOP exclusions and an authorized
   label-free/synthetic rehearsal before first assembly.
3. The frozen **tails amendment** and its `R1-G5-TAILS-PREREG-AMEND` row (Local / author /
   coordinator), the **exact-package review** (Local / tier-E) and the author's **`R1-T1-LABELS-UNSEAL`**
   row.

## Limits and what this record does not establish

- It does not admit Forest Cover, choose an A/B/C disposition, re-base the timeout, rerun, or change
  any note, spec, pin, threshold or seal.
- It does not release, assemble, combine or open any label or evaluation value, and it does not
  replace the signed release row or the C15 checks.
- It does not supply an addendum-run-level seal (none exists) or the main-run/addenda 1–3 run seals.
- The digests locate the sealed records; the release package still needs its exact-byte assembly and
  tier-E review.

## Decided alone

- Verified seals in place rather than copying the sealed trees; verified every receipt-recorded file
  in the attempt, including `node.log`, which `SHA256SUMS` does not list.
- Read the registered span from the node host (where the client writes it), not from TASL-7; kept the
  two host parts separate and merged them locally so each command is reproducible on its host.
- Treated `closed: false` as the normal clean-SIGINT path after checking all four addenda receipts,
  and recorded the reasoning for the release ledger rather than reporting it as a defect.
- Did not infer a run-level seal from the node receipt and did not count the proposer span as worker
  GPU-hours.

## Reproduction

On TASL-2 (node host, holds the attempt and the registered span):

```bash
python3 collect_seals.py node > seals_addendum_4_node.json
```

On TASL-7 (proposer host):

```bash
python3 collect_seals.py server > seals_addendum_4_server.json
```

Locally (or on either host with the two files):

```bash
python3 collect_seals.py merge seals_addendum_4_node.json seals_addendum_4_server.json > seals_addendum_4.json
```

The committed `seals_addendum_4.json` has `consistency_failures: []`; the node and server parts each
have `errors: []`.
