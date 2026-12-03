# Independent review — G.5 addendum 4 `gc7rc_forestcover` timing STOP

**Reviewer.** `reviewer-fc`, independent of the record's author. I did not write the record.

**Record under review.** `docs/r1/reports/g5_addendum_4_forestcover_stop_20261203/RECORD.md`,
sha256 `f55f58fa10d47b55dbe9e62c6fbdeab5fdf5958b07749be5197b3e16cc11351e`,
git blob `47cc052e93c4aad6445a85ad27a3515c4ac60029`, on branch
`compute-20261203-04-g5-add4-forestcover-stop` at HEAD
`51bcd56970c63f5c71c036566d725b5837ce3c17`.

## Scope

I checked the record against:

- the signed addendum-4 note (`docs/r1/authorizations/c3_t1_labels_20261128_addendum_4.md`,
  sha256 `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12`) and its spec
  (`sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json`,
  sha256 `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78`);
- the signed base G.5 note (`docs/r1/authorizations/c3_t1_labels_20261128.md`,
  sha256 `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`),
  R1-G1B-TIMEOUT (PLAN line 1385), and the G.5 draft's STOP section (G.4's timing STOP
  applies to G.5 jobs, so a campaign timing STOP ends the node and only an infrastructure
  STOP may be followed by a new attempt);
- the live attempt, sealed attempt, sealed node, lease and span records on TASL-2;
- the live proposer directory, `server_end.json` and sealed server on TASL-7;
- the GPU-hour arithmetic and the capture bytes.

**Remote conduct.** Read-only SSH sessions to TASL-2 and TASL-7. I read no campaign ledger,
label table, audit row, evaluation value or `out.tar` member. I did not re-run, re-seal, push,
submit or commit anything. One caveat: the lease-free check included a non-blocking `flock`
probe whose shell write-open (`9>`) touched the mtime of the three 0-byte lock files on
TASL-2 (content and lock state unchanged); no evidence file or job state was written.

## What I verified and how

### 1. Authority, launch base and checkouts

- The signed note and spec hashes above match the record §1 and the attempt
  `job_record.addendum_note_sha256` / `spec_sha256` (both repeated in the attempt and node
  seal receipts).
- `f96069d0df2633a35402dd5dc85abf1f8885a6b3` is an ancestor of HEAD. `git diff --stat
  f532176f3f0241909c9fb8df63a58e6fbefaefbd f96069d0` is three files, 125 insertions, all
  under `docs/r1/authorizations/` and the spec file — i.e. docs/spec only, so the code state
  is `paper_commit f532176f`.
- TASL-2 checkout `/home/dowling/r1_tracks/t1_tasl/paper_g5_add4-20261201` is at
  `f96069d0` with an empty `git status --porcelain`. TASL-7 checkout
  `/home/dowling/r1_tracks/t1_tasl/paper_g5_add4_20261203` is at `f96069d0` and clean.
- TASL-2 harness `/home/dowling/r1_tracks/t1_tasl_x/harness_forestcover_g5` is at
  `3f7b09febf401a83f3aa881f00eecdd032024416`; its only untracked path is the allowed
  `nodes/gc7rc_forestcover/data` link.

### 2. TASL-2 attempt, STOP fields and checksums

Attempt directory
`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128_addendum_4/gc7rc_forestcover/campaigns-wave1/attempt-1`:

| Item | Check |
|---|---|
| `job_record.json` | `ca67025580402b0e8b3841b6f0652f73e9e66a1d0a8f8eb2cc20f23d624be0cd` |
| `diagnostics.json` | `d79a48a33dce57c37171ccb4d16af4c664ce333f124330197a671d96f70b4c17` |
| `SHA256SUMS` | `87131f5e56d3d1d4fb5226c2be7e6305458942720ddd9668f1cc3ea094802efa` |
| `out.tar` | `2d16600e86d9707445fe086dcf7f9cc9f938ff4aa66fb7447f64969d7c81198c` |
| `sha256sum -c SHA256SUMS` | rc 0; all three payload files OK |

`job_record` has `engine_rc: 0`, `stop_class: "timing"`,
`finished_utc: "2026-12-03T16:22:40Z"`, `started_utc: "2026-12-03T10:57:12Z"`, `attempt: 1`,
`job: "campaigns-wave1"`, `wave: 1`, `gpu_seconds: 19527.8`. `diagnostics.json` has
`checks.run_median_over_basis: 1`, `stop_class: "timing"`, `attempt: 1`, and the same
`gpu_seconds`. The STOP string is byte-identical in `job_record.json`, `diagnostics.json`,
the attempt/nodes receipts and the node log:

`STOP: the median run time on the 4090 is above the declared timeout basis (R1-G1B-TIMEOUT; G.4's timing STOP): the author decides`

That string's "4090" is the engine's fixed G.4 wording; the job record's `gpu.device` is `cpu`, and the
record correctly quotes the engine text rather than paraphrasing it.

The counts and shares in record §2 match `diagnostics.json` exactly: 80 manager calls, 80
proposals, 50 ran, 13 kept, 2 duplicate, 6 timed out, 6 divergent in campaign, 28 refused,
0 invalid/inert/prompt-overflow/infrastructure-final, 4 ledgers, `ran_of_valid 0.625`,
`invalid_of_calls 0.0`, `infrastructure_final_of_proposals 0.0`,
`single_seed_divergent_of_proposals 0.075`.

`find` over the node run tree and the sealed tree returns no `audits-wave1`,
`campaigns-wave2` or `audits-wave2` directory, and exactly one `attempt-*` directory
(`campaigns-wave1/attempt-1`). The run tree contains only `campaigns-wave1/attempt-1`,
`_logs` and `_server_spans`.

### 3. Sealed attempt and node, and leases

Sealed tree
`/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_4/gc7rc_forestcover`:

| Item | Check |
|---|---|
| attempt `SEAL_RECEIPT.json` | `0a37a110797eee2831175e96875f9d5f86e9f6ea18dc32e00f5800847d00edbe` |
| `_node/SEAL_RECEIPT.json` | `2d38e782f7a86447eabb554fc3812746dc3df102cc2ed103d7d12472e1ff118c` |
| sealed attempt `node.log` | `2c51c8615ccd3004e6d1bdc359735a9343dca476aef2e1063f96de3226519b74` |
| sealed attempt `sha256sum -c SHA256SUMS` | rc 0 |

The attempt receipt repeats the note, spec, `campaigns-wave1`, attempt 1, the exact STOP text
and the `out.tar`/`job_record`/`diagnostics`/`SHA256SUMS`/`node.log` hashes. The node receipt
has `ended: "STOP on record: campaigns-wave1/attempt-1"` and `attempts` containing exactly
the one attempt path above.

The recorded node log
`/home/dowling/r1_tracks/t1_tasl/runs/c3_t1_labels_20261128_addendum_4/_logs/gc7rc_forestcover-20261203T105710Z-2026924.node.log`
hashes to `2c51c861…`, contains the same STOP line and `NODE_EXIT=2`, `systemd_run_rc=2`, and
ends `# end=2026-12-03T16:22:40Z`.

`/home/dowling/r1_locks/gpu0.lock`, `cpus-0-3.lock` and `cpus-4-7.lock` are 0-byte and held by
no process (`fuser`/`lsof` empty; a non-blocking `flock -n` succeeds on each). No G.5 or
`audit_g5` process is running on TASL-2.

The registered span `_server_spans/server-1.json` hashes to
`f953638eb2710e31c9e51532c48fc0f81645f61c2b85f83b5c5458e41f1d769d`. It is byte-identical to
the server seal receipt by design (`g5_seal.register_server_span` files the receipt), so the
duplicate hash is expected and is not a missing capture.

### 4. TASL-7 proposer

- PIDs 3736190 and 3736340 are gone; `pgrep` finds no `llama-server`, `server-1`, `g5` or
  proposer process; `who` is empty; `tmux ls` reports no server; nothing listens on 8095. The
  unrelated `ollama serve` PID 2128 is not the proposer.
- `proposer_g5/c3_t1_labels_20261128_addendum_4/server-1/server_record.json` hashes to
  `83383026caea5dc638fe6778287c779522d026d33f79e535280fff05eb2fc834` and binds run id, spec,
  TASL-7, the 4090 UUID, `server-1`, PID 3736340 and `started_utc 10:55:34Z`.
- `server_end.json` hashes to `9a770c02dbf2aaae4bd07b6767404142830e5c7b68804e46555ef89ef6bd5521`
  and has `server_rc: 0`, `stop_signal: 2`, `stopped_utc: "2026-12-03T16:24:56Z"`.
- Sealed server `SEAL_RECEIPT.json` hashes to
  `f953638eb2710e31c9e51532c48fc0f81645f61c2b85f83b5c5458e41f1d769d`, with
  `span_seconds: 19762.0` and `files["server.tar"]:
  4cb2a69faad8d082d6813623ceaedf6e44dee88096665334342199e9c9907322`.
  `server.tar` hashes to that value and its members hash to `server_end.json 9a770c02…`,
  `server_record.json 83383026…` and `bin_manifest.txt a29c667f…`.
- TASL-7 `gpu0.lock` is 0-byte and not held.

### 5. Arithmetic and the 425 GPU-h meter

- `351,568.2 + 19,527.8 = 371,096.0` GPU-s.
- `371,096.0 / 3600 = 103.082222…` → `103.0822` GPU-h.
- `103.0822 / 425 × 100 = 24.2546…%` → `24.25 %`.
- Worker card `19,527.8 / 3600 = 5.42438…` → `5.4244` GPU-h.
- Proposer span `19,762.0 / 3600 = 5.48944…` → `5.4894` h.
- Prior meter `351,568.2 / 3600 = 97.65783…` → `97.6578` GPU-h, and the addendum-3 record/review
  on this branch derive the same `329,940.7 + 21,627.5 = 351,568.2`.

The proposer span is excluded from the 425 worker-card figure; the record states this and the
table adds only the worker card.

### 6. No author decision, no retry authority, no label claim

The record says the author decides, lists A/B/C as options, says a retry needs a new author
decision and (if the basis changes) a new signed amendment and attempt, says the node
contributes no T1 labels unless the author decides otherwise, and says compute has not
retried and will not retry without a new author decision. It says no audits, no wave 2, no
rerun; it reports only aggregate counts, shares, hashes and the declared STOP fields. It
prints no label value, evaluation value or audit value.

### 7. Captures

`captures/CAPTURES_SHA256SUMS` verifies with `shasum -a 256 -c` (all ten entries OK), and each
capture's hash equals the live remote record recomputed over SSH:

`diagnostics.json d79a48a3…`, `job_record.json ca670255…`, `node.log 2c51c861…`,
`SEAL_RECEIPT_attempt.json 0a37a110…`, `SEAL_RECEIPT_node.json 2d38e782…`,
`SEAL_RECEIPT_server.json f953638e…`, `server_end.json 9a770c02…`,
`server_record.json 83383026…`, `server_span.json f953638e…`, `SHA256SUMS 87131f5e…`.

`captures/SHA256SUMS` is byte-identical to the attempt service checksum file, and
`server_span.json` / `SEAL_RECEIPT_server.json` being identical is the receipt-copy design
noted above.

## Findings

**F1 — MINOR (metering terminology).** Record §4 says the proposer span is "separately metered
under G5-TASL-GPUH B" while the executed job record has `options["G5-TASL-GPUH"] = "A"`
(`job_record.json` `ca670255…`). B is the both-cards option that would count the proposer
against the cap; A is the signed option and excludes it. The exclusion and the registered span
are correct, but the sentence should say so, e.g. "metered through the G5-TASL-GPUH B span
registration and reported separately; excluded from the 425 under the signed A cap." No
number, hash or verdict changes. Evidence: `ca670255…`; record `f55f58fa…` line 84.

**F2 — MINOR (co-tenancy evidence is over-stated).** Record §2 says "no foreign process on the
job's CPU set (`foreign_checks` before/at engine/after)" (`f55f58fa…` line 39). For a CPU job,
`check_no_foreign` returns only `{"when": ..., "device": "cpu"}` and inspects no CPU process
(`sweep2/t1_tasl/g1b_tasl.py` sha256 `f010d5d6…`). The captured `foreign_checks` entries in
`ca670255…` are therefore placeholders, not a CPU occupancy result. The `cpu_preflight`
(`ca670255…`: busy 0.0–0.4 % on CPUs 4–7, `max_busy 0.2` over 5 s) and the held CPU leases
support an idle leased set before the job. Reword to what the evidence shows, or record a real
per-CPU occupancy sample, rather than the absolute "no foreign process" claim. This does not
change the STOP class or its arithmetic.

**F3 — MINOR (internal list of remote changes).** Record §6 says "The only remote state
changes were the seal commands and the proposer SIGINT" (`f55f58fa…` lines 108–109), while §7
records the proposer-span registration and the lease releases (`f55f58fa…` lines 113–114).
The registered span (`f953638e…`) and the free locks are real state changes. Include them in
the §6 list, or say "the seal/registration/release steps and the proposer SIGINT". No evidence
or verdict changes.

No MAJOR finding was found. None of F1–F3 changes a hash, a seal, the STOP class, the
arithmetic, the release state, or the absence of an author decision, retry, label claim or
audit.

## What I did not verify

I did not read any campaign ledger, label table, audit row or evaluation value, and I did not
extract or inspect any `out.tar` member; `out.tar` was hashed in place only. I did not verify
the journal's closure claim, the task IDs, the downstream T1-release dependencies in §6, or
anything inside the sealed server log. Those are outside this STOP record's evidence.

VERDICT: ACCEPTED
