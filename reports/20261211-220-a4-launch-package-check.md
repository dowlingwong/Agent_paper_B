# Compute 20261211-220 — A4 predict-only launch package: every bound value matches the host evidence; the unsigned note still waits for its PLAN row and signature; no job; D.3c blocked

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free Ada steps
(`build-inputs` → `measure` → `admit` → `preflight` → train/dev dry-run).
This round adds a read-only **pre-signature launch-package check** of the
writer's A4 authorization draft against the Ada host evidence and the
production parser. It is not a new scientific unit, not a run, and not an
independent tier-E review of the note.
`compute/20261210-02` — D.3c engineering smoke remains blocked; the inherited
recurring `cluster/20261126-03` pool watch was checked read-only.

**Cutoff.** Final fetch and live checks at
`2026-12-11T13:38Z` (Ada check `13:36Z`; deepthought/tasl/pool `13:38Z`).

**Base.** `origin/main`
`8ca9f302cff69940f9906e5aaa5addea28f0a00b` ("Merge the structured accepted
review binding …", 13:57:41 +0100); coordinator queue
`c8cc67cd0369d8500d253edf2314bd36561e6995` ("A4 run authorization assembly
carded", 14:25:31 +0100); report parent `origin/coord/compute`
`95c0d2c23e45ec2504002a77e7cec40d379b2f3a` (report 219).

**Deliverable branch.** `compute-20261211-round220`, based on
`origin/coord/compute` @ `95c0d2c23`. Its tip is the commit that adds this
report, the captures and `reports/SHA256SUMS-220`; the exact tip is stated in
the round delivery line. `coord/compute` is advanced by fast-forward; no
history is rewritten.

## Result (six lines)

- **The writer's unsigned A4 authorization draft is launch-consistent.**
  `writer-20261211-02-a4-run-authorization` @
  `60a52a35ef23657cd903a46653f4aea601ba747d` changes one file; the draft
  `docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md`
  hashes `cdc99d4330d506518da7af0e3b667237466f09c4336f67445bcc344cf4c46de6`.
  Its machine-readable block carries exactly the production
  `AUTHORIZATION_KEYS` (25/25), and the production parser refuses it while
  unsigned and passes it with a synthetic in-memory signature.
- **Every bound value matches the Ada host evidence.** The measurement receipt
  `99afd702…`, inputs manifest `aad9bb17…`, GGUF `2959c1b0…`, server
  `1d01aca7…`, embedded template `18,683` bytes / `ae53464b…`, captured
  `/props` template `18,682` bytes / `6a1015c4…`, full argv
  `6963c435…`, floor `34,816 MiB` (from peak `21,676 MiB`), runtime
  `max_tokens = 256`, `n = 6,658`, roster `9ebc6139…`, dropped fields
  `sweep1.metric 4,999` / `sweep2.metric 5,012` / `g5 {}`, and A1 constants
  `6cb2199b…` were all re-derived read-only on Ada.
- **The execution/review pair is the published one.** `faaf7cc4…` and
  `e5d17740…` are ancestors of `main`; the diff between them adds exactly the
  two review documents and changes no executable. The code hashes are
  `a4_run.py 1c7542d6…`, `a4_freeze.py c9bee210…`, `p3_split.py fd3e436a…`.
- **The document pins match `main`.** The signed A4 amendment is
  `139339a6…`, the primary arms record is `4818c70b…`, and the A1 constants
  file is `6cb2199b…`; all three were hashed from `origin/main`.
- **The draft is not yet runnable.** No `R1-A4-PREDICT-ONLY` row exists in
  `origin/main:docs/r1/PLAN.md` and no signed note exists, so the R2-M2
  train/dev dry-run cannot start. No prediction, forecast, label, test or
  evaluation value was read; no GPU lease, server or job was started.
- **No runnable Compute card remains this round.** D.3c is still blocked:
  C4/fixture/sidecar are not on `main`, and the newly delivered seed-namespace
  unit `546ae9bf…` received **CHANGES REQUESTED** (`review-20261211-d3c-seed-namespaces`
  @ `2f02c8f5e`, B1/M1). HTCondor has no Paper B job; the hosts are idle for
  Paper B.

## What was checked, and how

The check is read-only. On the Mac it used `git show` hashes, the writer-branch
diff and the production `r1/c3/a4_freeze.py` from
`/Users/wongdowling/.paperb-coordinator/pub` (`HEAD = 8ca9f302c`, clean). On
Ada it used `sha256sum`, `stat`, a strict JSON read of the two receipts and a
header-only GGUF parser; it did not list, open or parse a feature row, label
row or sealed path, and it did not touch another user's process.

### Draft fields vs evidence

| Draft field | Draft value | Independent evidence | Verdict |
|---|---|---|---|
| `approved` / `signed_by` / `signed_utc` | `false` / `<pending>` / `<pending>` | production parser refuses the unsigned file | **expected-unsigned** |
| `plan_row` | `R1-A4-PREDICT-ONLY` | no such row on `origin/main` yet | **waiting on coordinator/author** |
| `run_id` | `a4-predict-20261211a` | `/data1/zli538/a4-predict-20261211a` is absent (also the two spelling variants) | **PASS** |
| `code_commit` | `faaf7cc4…` | ancestor of `main`; `a4_run.py 1c7542d6…`, `a4_freeze.py c9bee210…`, `p3_split.py fd3e436a…` | **PASS** |
| `code_review_commit` | `e5d17740…` | ancestor of `main`; `faaf7cc4..e5d17740` adds only two review docs | **PASS** |
| `inputs_manifest_sha256` | `aad9bb17…` | Ada manifest `aad9bb17…`, 53,622 bytes, `n=6,658` | **PASS** |
| `a4_amendment_sha256` | `139339a6…` | `origin/main:docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md` | **PASS** |
| `primary_arms_record_sha256` | `4818c70b…` | `origin/main:docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` | **PASS** |
| `n_predictions` | `6658` | manifest `n_predictions=6658`; `proposal_ids_sha256=9ebc6139…` | **PASS** |
| `calibration_target` | `soft0_weighted_conditional_positive_v1` | production constant | **PASS** |
| `model_sha256` / `template_path` / `template_sha256` | `2959c1b0…` / GGUF path / `2959c1b0…` | host GGUF hashes `2959c1b0…`; embedded template is `18,683` bytes / `ae53464b…`; runtime contract requires the whole source-file digest | **PASS** |
| `server_sha256` | `1d01aca7…` | host `llama-server` hashes `1d01aca7…`, 17,864 bytes | **PASS** |
| `admission_min_free_mib` | `34816` | peak `21,676`; `max(34×1024, 21,676+4,096) = 34,816` | **PASS** |
| `preflight_measurement_path` / `sha256` | attempt-`i` path / `99afd702…` | Ada receipt hashes `99afd702…`, `pass=true`, same GPU, model, server and template | **PASS** |
| `a1_constants_sha256` | `6cb2199b…` | `origin/main:docs/r1/reports/arms_t1_20261206/a1_a2_constants.json`; manifest `a1_constants.sha256` | **PASS** |
| `fallback_limit_percent` / `fallback_reasons` | `1` / `parse_failed,truncated,reasoning` | production `SIGNED_FALLBACK_REASONS` | **PASS** |
| `max_attempts` / `retry_policy` | `2` / attempt 2 only after a preserved infrastructure STOP | production validator | **PASS** |
| `reporting_threshold_held_device_hours` | `8` | production validator | **PASS** |

### Host hashes re-derived on Ada (`2026-12-11T13:36Z`)

| Item | Observed |
|---|---|
| Measurement receipt | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| Inputs manifest | `aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f` |
| GGUF | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| `llama-server` | `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609` |
| Embedded `tokenizer.chat_template` | 18,683 bytes, `ae53464bf3be25802b3a5b37def7fd89667067d7577049b3b2d74c4d8de4c6d4` |
| Captured `/props` template (attempt `i`) | 18,682 bytes, `6a1015c47ccfcfa67c3b772385bccee357a4d37c3cda37bd202e9047f391ab82`; plus one newline = `ae53464b…` |
| Full server argv (newline-delimited, final newline) | `6963c4353a6e0bfa698833bb8cae2708c1eb98deb4ff3dc940037d618117b136` |
| Runtime request | `cache_prompt=false`, `temperature=0`, `seed=0`, `max_tokens=256`, thinking off |
| Attempt-`i` preflight | `n_ctx=32768`, `total_slots=1`, listener PID = server PID = `916522`, endpoint `http://127.0.0.1:18080` |
| Run root | `a4-predict-20261211a` absent in all three checked spellings |

### Production-parser check on the draft

Run from a clean main checkout with the exact production code:

```text
unsigned_refused: A4FreezeError A4 authorization is not signed
parsed_keys 25
keys_equal_production True
SCHEMA_PASS  (with synthetic approved/signed_by/signed_utc values, in memory)
```

This confirms the field set and validation path; it does **not** sign or
approve anything. The writer had already run the same synthetic-schema check;
this round replicated it independently.

## Non-blocking observations for the coordinator

1. **The draft's `[host-check]` link is an accepted record that is not an
   ancestor of `main`.** It points to
   `7ceb4ce10` on `review-20261210-a4-host-check-final`; the review there is
   ACCEPTED and its GGUF/server/template/table hashes are the same values
   re-derived above. The note does not bind the host-check commit as a machine
   field, so this is not a launch blocker. If the coordinator wants every
   cited record on `main`, cite Compute 218/219 or publish the host-check
   record; otherwise the link is readable on GitHub.
2. **`max_tokens = 256` is approved in prose, not as an authorization key.**
   The production `AUTHORIZATION_KEYS` has no `max_tokens` field; the runtime
   manifest binds `256`, and the attempt-`i` runtime used it. The draft's
   statement is consistent with the runner, but the author's signature is the
   only thing that approves the explicit cap.
3. **The `R1-A4-PREDICT-ONLY` row must use `a4_freeze.auth_row_text()`
   verbatim** — `Use the signed A4 predict-only and dev-calibration
   authorization <path> sha256 <sha256>.` The row does not exist yet; adding
   it is coordinator work alongside publication.

## Queue at the cutoff

| Card | State | Exact blocker and owner |
|---|---|---|
| `compute/20261210-01` — A4 values-free Ada steps | **preflight DONE; launch-package check PASS; dry-run BLOCKED** | Signed `R1-A4-PREDICT-ONLY` note + matching PLAN row absent. Coordinator: route the short tier-E review of draft `cdc99d43…`, publish the signed note and row. Author: sign. Compute: then run R2-M2 under the note in a fresh namespace. |
| `compute/20261210-02` — D.3c engineering smoke | **BLOCKED (P1)** | C4 `6210b29a…`, fixture `b8081b6a…`, sidecar `d514a625…` are accepted but not on `main`. Seed-namespace unit `546ae9bf…` is **CHANGES REQUESTED** at `2f02c8f5e` (B1 missing-`paper_c_claims` / out-of-parent scalar; M1 extension parent/containment). C5–C9, filled pre-declaration, smoke-spec approval and engineering authorization remain absent. Owners: Local, Coordinator, Design, Author. |
| `cluster/20261126-03` — pool watch | **REPORTED, unchanged** | `condor_q -submitter dwong` = 0; one other-user job running. `g4401` H200 Drained/Claimed; `g4402` H200 one Unclaimed parent but children Claimed; deepthought TITAN X and deepthought2 L40S Owner; no usable batch GPU, nothing submitted. |
| HPO-REF, theory diagnostics, C1 chain check, G.1b/kit c1/REL-T1-G1B, survey, houseprice, screening | **CLOSED** | Final records published; no rerun. |

## Jobs and recorded IDs

**No job was submitted this round.** The Ada check ran in a foreground SSH
session and read only the four pinned files plus the GGUF header; it created
no lease, attempt directory, server or tmux session. No Compute journal
`intent`/`submitted` event was recorded because there is no scheduler or
detached session.

Live read-only state at the cutoff:

| Host | State |
|---|---|
| Ada `ucrtasl` | foreign tmux `hfup`, `perm`, `perm2`; all eight RTX 6000 Ada cards carry foreign memory (GPU 4 rose from ~3.1 GiB to ~16.0 GiB used between 13:35Z and 13:38Z); no Paper B process |
| deepthought | no tmux server; load 4.3; `condor_q -submitter dwong` = 0 |
| deepthought2 | old `mem_sample_G1_jobA/jobB` (20 Oct); GPU 0 803 MiB used, GPU 1 40,339 MiB used; no Paper B process |
| TASL-2 | GPU 353 MiB used, 0 %; load 0.06; no tmux |
| TASL-7 | GPU 48 MiB used, 0 %; load 0.01; no tmux |
| HTCondor | no Paper B job; `g4401` Drained, `g4402` Unclaimed parent / Claimed children; no usable batch GPU |

**Do not rerun or treat as live:** `a4-preflight-20261211i` (complete rc 0),
`a4-build-inputs-20261211j` (STOP rc 2), `a4-build-inputs-20261211k`
(complete rc 0; do not rerun), `a4-build-inputs-20261211c`–`f`,
`a4-preflight-20261211g`/`h`, `a4-valuesfree-20261211a`/`b`,
`hpo-completion2-20261211b`, `hpo-ref-analyse-20261211a`,
`hpo-final-verify-20261211a`, `theory-diagnostics-20261211a`/`b`.

## Tests and review

- **No code, test, pin, note, signed file, label or sealed path was changed.**
  This branch is evidence only.
- **No `r1/tests` suite was run**, because no executable changed. The relevant
  executable contract is the coordinator-published `/proc` runner at
  `faaf7cc4` (matched suite and review already on `main`).
- **Production validator:** `a4_freeze` refused the unsigned draft and
  accepted the same bytes with only synthetic signature fields changed
  (`SCHEMA_PASS`, 25/25 keys).
- **Review verdict:** this report is a compute-side consistency check, not a
  tier-E review of the authorization. The coordinator's short independent
  review and the author's signature remain the gates.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` at the cutoff | `8ca9f302cff69940f9906e5aaa5addea28f0a00b` |
| Coordinator queue at the cutoff | `c8cc67cd0369d8500d253edf2314bd36561e6995` |
| Report parent (`coord/compute` 219) | `95c0d2c23e45ec2504002a77e7cec40d379b2f3a` |
| Writer draft branch tip | `60a52a35ef23657cd903a46653f4aea601ba747d` |
| **A4 authorization draft** | `cdc99d4330d506518da7af0e3b667237466f09c4336f67445bcc344cf4c46de6` |
| A4 execution commit (`code_commit`) | `faaf7cc4da6b86451a91990bc2e87c572451a408` |
| A4 review-only commit (`code_review_commit`) | `e5d177409973b461ca84f4221a16480213fb0cf9` |
| `r1/c3/a4_run.py` at `faaf7cc4` | `1c7542d64bd38c04b20dd36a166375d55fce02cfb0c0c019ac11930e753e49a0` |
| `r1/c3/a4_freeze.py` at `faaf7cc4` | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| `r1/c3/p3_split.py` at `faaf7cc4` | `fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207` |
| Signed A4 amendment on `main` | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Primary arms record on `main` | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A1 constants on `main` | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| Inputs manifest | `aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f` |
| 6,658-ID roster | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Measurement receipt | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85` |
| GGUF | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| Server executable | `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609` |
| Embedded template | `ae53464bf3be25802b3a5b37def7fd89667067d7577049b3b2d74c4d8de4c6d4` |
| Full server argv | `6963c4353a6e0bfa698833bb8cae2708c1eb98deb4ff3dc940037d618117b136` |
| D.3c seed-namespace candidate | `546ae9bf6b0e6e9f51c2db01f84d068f0513fc7a` |
| D.3c seed-namespace review | `2f02c8f5e5ad12542e1668beee57317561164682` |

All capture hashes are in `reports/SHA256SUMS-220`.

## What happens next

1. **Coordinator:** route the short independent tier-E review of the exact
   draft `cdc99d43…`; if it passes, publish the signed `R1-A4-PREDICT-ONLY`
   note and the matching PLAN row using `a4_freeze.auth_row_text()`.
2. **Author:** sign `R1-A4-PREDICT-ONLY`.
3. **Compute:** after the signed note and row are published, run R2-M2
   (train/dev dry-run) under the note in a fresh namespace, then
   `predict` → fresh-process `replay` → `score` as attempt 1, with the
   attempt-`i` measurement/admission/preflight receipts and the
   `aad9bb17…` manifest. No test/evaluation value before its release row.
4. **D.3c:** Local fixes the seed-namespace B1/M1 and reruns the matched
   suite; the coordinator merges C4/fixture/sidecar and the corrected C9;
   then C5–C9, the filled pre-declaration, smoke-spec approval and
   engineering authorization can be assembled. No D.3c job starts before
   those are published.
5. **Do not rerun** the A4 attempts `i`/`k`, A4 attempts `c`–`j`, HPO-REF,
   the completion, theory diagnostics, the values-free counts or the
   screening/houseprice work.

**Decided alone:** chose a read-only pre-signature audit rather than idling on
the signature; used the writer's exact draft tip and the production parser
from a clean main checkout; hashed the four host files and the GGUF header
read-only on Ada; took no lease, server, GPU or scheduler job; left all foreign
processes and the Paper A/other-user HTCondor job untouched; wrote only this
report, its captures and the checksum file.

**Worktree hygiene.** The assigned worker worktree is the preserved Dec-9
checkout and was not modified. This round was assembled in
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/deliver220`.
