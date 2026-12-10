# A4 host check — item 10 (GGUF, server, template, feature/label tables)

**Task.** `compute/20261210-01` (P1 HPO-REF preparation card), section "A4 support (10 Dec) — item 10 now",
added by the coordinator at `origin/coord/coordinator` `db36cd57a` (10 Dec 09:31 CET). Item 9 (Ada
preflight on synthetic/train-dev prompts) is not part of this record.

**Base.** `origin/main` `346562a0ab2d632ec1134f906b848732b2ada9e6` (merge of the reviewed HPO-REF CPU
stage unit, 10 Dec 06:17 CET).

**Queue.** `origin/coord/coordinator` `db36cd57afee09872011af272e482a0fc739cce0` ("coord: A4 drafts
review — split text fixes to Writer, code to Local; author decisions", 10 Dec 09:31 CET).

**Host.** Ada `ucrtasl`, account `zli538` (uid 1008), read-only checks
`2026-12-10T08:43:38Z`–`2026-12-10T08:47Z`. The command set acquires no lease, submits no job, signals
no process and writes nothing on the host; it stats/hashes the listed `zli538` paths, runs
`llama-server --version`, and parses GGUF metadata. No other user's path is named in the commands. No
command starts a server, takes a card or runs GPU work; no lease or GPU state is claimed.

## Result

**PASS.** The item-10 pins (GGUF, server binary, embedded template) and the six feature/train-dev table
digests named by the confirmed arms-frozen record `4818c70b…` match on the Ada host. The chat template
is embedded in the GGUF metadata and hashes to the registry pin `ae53464b…`; whether `--jinja` consumes
it is item 9's runtime check, not inferred here. No STOP.

## Pins

Expected values are from published `origin/main`: the GGUF pin is
`r1/exam/registry.yaml` `gemma4_31b.quant_source.sha256`, and the template pin is
`gemma4_31b.chat_template_source.sha256` (`:146-147`); the server binary hash and version are
`D3_PREDECLARATION_DRAFT_20261129_R7.md:101`. The A4 predict-only draft on
`origin/writer-20261210-04-a4-draft-recheck`
(`docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md`, "Draft launch bindings")
restates the same GGUF and server pins. The Ada path in the table is the captured path; the registry's
`gemma4_31b.runtime.model_path` is the Track X host path, not the Ada path.

| Item | Expected | Observed on Ada | Verdict |
|---|---|---|---|
| GGUF `google_gemma-4-31B-it-Q4_K_M.gguf` | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` | same | **PASS** |
| `llama-server` (rev 7 Ada binary) | `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609` | same | **PASS** |
| `llama-server --version` | `0.7.0-dev (build 11669, commit 620d2225c)` | same | **PASS** |
| Chat template for `gemma4_31b` (registry `chat_template_source.sha256`) | `ae53464bf3be25802b3a5b37def7fd89667067d7577049b3b2d74c4d8de4c6d4` | `tokenizer.chat_template` in the GGUF, 18,683 bytes, same SHA-256 | **PASS** |

Exact paths and file facts:

| Item | Path | Size (bytes) | mtime (host local) |
|---|---|---|---|
| GGUF | `/data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf` | 19,598,489,952 | 2026-11-28 18:02:45 |
| `llama-server` | `/data1/zli538/paperb_d3a_20261129/opt/llama.cpp/build/bin/llama-server` | 17,864 | 2026-11-28 17:46:37 |

The template was read from the GGUF key/value metadata with the read-only parser
`captures/gguf_meta.py` (GGUF v3; 51 metadata entries; 833 tensors; no tensor data read). The parser
hashes the UTF-8 bytes of `tokenizer.chat_template`; it does not render or send a prompt. Its output is
`captures/gguf_metadata.json`.

## Feature and train/dev-label table digests

Feature tables (the `table_proposals_sha256` values of the confirmed record):

| Source | Expected | Observed | Verdict |
|---|---|---|---|
| `g5` | `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` | same | **PASS** |
| `sweep1` | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` | same | **PASS** |
| `sweep2` | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` | same | **PASS** |

Observed paths (the accepted A3 train/dev environment-lock copies):

```text
/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b/a3_tables/g5/proposals.jsonl
/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b/a3_tables/sweep1/proposals.jsonl
/data1/zli538/paperb_d3b_smoke_20261208/env-lock-20261208b/a3_tables/sweep2/proposals.jsonl
```

Train/dev label blocks (the `traindev_partition_sha256` values of the confirmed record):

| Source | Expected | Observed | Verdict |
|---|---|---|---|
| `g5` | `08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2` | same | **PASS** |
| `sweep1` | `6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a` | same | **PASS** |
| `sweep2` | `7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82` | same | **PASS** |

Observed paths:

```text
/data1/zli538/paperb_p4_phase2_20261206/inputs/release/g5/traindev/label_block.traindev.jsonl
/data1/zli538/paperb_p4_phase2_20261206/inputs/release/sweep1/traindev/label_block.traindev.jsonl
/data1/zli538/paperb_p4_phase2_20261206/inputs/release/sweep2/traindev/label_block.traindev.jsonl
```

The three release receipts beside those blocks hash to the record's `receipt_sha256` values:

| Source | Receipt path | Expected / observed receipt SHA-256 |
|---|---|---|
| `g5` | `.../inputs/release/g5/traindev/RECEIPT.json` | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| `sweep1` | `.../inputs/release/sweep1/traindev/RECEIPT.json` | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` |
| `sweep2` | `.../inputs/release/sweep2/traindev/RECEIPT.json` | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |

Each receipt's `outputs["label_block.traindev.jsonl"]` equals the observed label-block SHA-256 above; the
label-block bytes were read only by `sha256sum`. No label row was parsed, selected or printed. The
feature tables are proposal tables; `r1/c3/arms_freeze.py` refuses label/evaluation keys (a repository
fact, not a host observation).

## What this does and does not establish

It establishes that the A4 GGUF, server binary, embedded template and the confirmed record's six
feature/label table digests are present and byte-identical on the host where the A4 run is proposed to
take place. It does not authorize a run, does not validate the not-yet-reviewed A4 executable or input
manifest, and does not perform item 9 (preflight timing/isolation/determinism) or item 12 (prediction
run). Those remain gated by the A4 amendment/authorization signatures and their reviews.

The feature tables are the A3 train/dev environment-lock copies (`docs/r1/reports/d3b_env_lock_20261208/`),
whose script reads tables and the frozen A3 booster/calibration/predictions and records that it read no
labels. The label blocks are the receipted P.4 phase-2 release blocks under
`.../inputs/release/`; the A3 environment-lock rehearsal read no labels. The A4 input manifest should bind
these exact host paths (or copies with the same hashes); no separate A4 input staging exists yet.

## Captures

| File | Content |
|---|---|
| `captures/pins.txt` | host/time, file stats, full `sha256sum` output for GGUF, server, three feature tables, three label blocks, `llama-server --version` |
| `captures/gguf_metadata.json` | GGUF header and `tokenizer.chat_template` hash/length from the read-only parser |
| `captures/gguf_meta.py` | the read-only GGUF metadata parser used for the template check |
| `captures/receipts.txt` | receipt hashes and their digest-only `inputs`/`outputs` fields |
| `captures/COMMANDS.txt` | read-only command transcript for the captures (the pins section shows the stat/hash commands; the receipt section is executable as written) |

Capture hashes (SHA-256, repository-relative paths):

| File | SHA-256 |
|---|---|
| `docs/r1/reports/a4_host_check_20261210/captures/COMMANDS.txt` | `87765488cef95fc3c832968689bf0751fccde7fd7af6165be45ae4d8d2bf7d49` |
| `docs/r1/reports/a4_host_check_20261210/captures/gguf_meta.py` | `ac85032716f462f16c491f9f5e7372a774fb5417e93e53409e4d871e36c0a264` |
| `docs/r1/reports/a4_host_check_20261210/captures/gguf_metadata.json` | `4c82c4abcb57c001f19fd259671d12ad5d3073f26c9624953358f0efc57bf5aa` |
| `docs/r1/reports/a4_host_check_20261210/captures/pins.txt` | `4000cfcd14e9099675265b5cc61d499eb1e54aac2a8c9cdd42f0827f50c95c76` |
| `docs/r1/reports/a4_host_check_20261210/captures/receipts.txt` | `f4dfee291746160905720390e2a5fb89eacaf46fcab82f83b3daf65f9927839e` |

## Decisions made alone

Read-only host inspection and the choice of the existing feature-table and label-block copies; the
commands used read only the listed `zli538` paths and created no lease, job, request, note or pin.
No test label or evaluation value was read.

## What happens next

1. Independent review of this record and of the raw captures (fresh reviewer; below).
2. Item 9 remains blocked until Local's A4 runner exists and the coordinator admits the preflight.
3. The A4 stage itself remains unsigned; no production or prediction run is authorized by this record.
