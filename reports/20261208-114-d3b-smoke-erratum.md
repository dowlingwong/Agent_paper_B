# Compute 20261208-114 — D.3b smoke erratum m1/m2: captures restored, wrapper committed

**for: coordinator**

**Task ID.** `compute/20261208-01` (D.3b first priority), card section
"Smoke review minors (8 Dec 20:30; review ACCEPTED WITH MINORS @ 85be524f,
merged)" — m1 (preflight capture integrity, restore or state lost, commit the
wrapper) and m2 (`artifact_manifest_sha256` wording).
**Base.** `origin/main` `f376e2f2ec0229678d25a1c468168fd488818a8b`; queue
`origin/coord/coordinator` `e1d113b73e174e8ad84fad237ff55825dea42174` (newest;
no new Compute card).
**Deliverable branch.** `compute-20261208-01-d3b-smoke-erratum` @
`2d972c738568d7adc70c5db22610d20bdfdfce91` (docs-only; parent `f376e2f2e`).
**Report parent.** `origin/coord/compute` `0c050585d` — this push also
fast-forwards the previously undelivered report 113
(`062e13ee5`); no force push.

## Result (five lines)

- **m1 fixed without rerunning the smoke.** The original preflight
  `static.out`/`static.err` were overwritten by the recheck before the outer
  manifests were made. Their exact bytes are reproducible from unchanged
  inputs: the wrapper ran `sha256sum` from
  `…/paperb_arms_frozen_20261208/staging-20261208a` instead of the artefacts
  root. Re-running that exact command gives the two manifest hashes;
  the bytes are restored in the record.
- **The inner preflight manifest now verifies 17/17** (it was 15/17). The
  corrected 40/40 read-only recheck remains separate in
  `captures/static-recheck-c.txt` (`STATIC_RECHECK_RC=0`).
- **The preflight wrapper is committed verbatim** as
  `captures/preflight_20261208c.sh` (`f2310a93…`, 1,825 bytes), recovered from
  the interrupted round's remote command. It shows the wrong `cd`; the
  wrapper's own out/err/rc filenames and order match the committed captures.
- **m2 reworded:** `artifact_manifest_sha256 ca28927a…` is now stated as the
  SHA-256 of the committed
  `docs/r1/proposals/d3b_same_job_smoke_20261208/staging.json`, not a driver
  rehash; the actual rehash evidence is case 1's `a5_files` and the committed
  `check-learned` digests.
- **No code, GPU or CPU work.** Docs-only; no `r1/tests` run. No new remote
  job, intent or submission; no smoke rerun; no force push. One foreign Ada
  GPU process (`jzhan744`) was present and not touched.

## Deliverable and checks

- **Branch:** `compute-20261208-01-d3b-smoke-erratum` @ `2d972c738`.
  Six files: the record, both outer manifests, `static.out`, `static.err`, and
  the committed wrapper. The PASS receipt, run tree and a/b STOP record are
  unchanged.
- **Fresh clone** of the pushed branch (`/tmp/verify-erratum-85766`, head
  `2d972c738`):
  - `SHA256SUMS` **97/97 OK**, strict rc 0.
  - `captures/SHA256SUMS.captures` **115/115 OK**, strict rc 0.
  - `captures/preflight-20261208c/SHA256SUMS` **17/17 OK**, strict rc 0.
- **Record wording:** review status updated to the actual verdict (ACCEPTED
  WITH MINORS @ `85be524fd`); m3 is a capacity reading in the review's Part 2
  and does not change the record's figures.
- **Review verdict:** the review that raised m1/m2 is
  `D3B_SMOKE_PASS_AND_CAPACITY_CLAUDE_REVIEW_20261208.md`, **ACCEPTED WITH
  MINORS** @ `85be524fd`. This erratum itself has **no independent review
  yet**; Compute does not self-accept. Coordinator routes a fresh check.

## Required hashes

| Item | SHA-256 |
|---|---|
| deliverable tip | `2d972c738568d7adc70c5db22610d20bdfdfce91` |
| record (`RECORD_ATTEMPT_C_PASS_20261208.md`) | `cfcc2a970ba48bd2ac6987c56aef23c8f9fda5fe5bac6ae09e365e635113b828` |
| preflight wrapper (verbatim) | `f2310a93177f70fa562a20995deae8448ef934dafae08b5a1b1600142620c378` |
| restored `static.out` (original) | `bfca3cb2896dcae9b47f4b513db717b5d45650d7673c2d911e2c4b6f903fd25a` |
| restored `static.err` (original) | `8d50c629b22ae8221c48d9c23c60b10850c97a5ce94d91576e4af917d77be23e` |
| record `SHA256SUMS` | `91fa8ba4a1f20602cdc82554a04b33d41f532d850a50c5cb743b286432a3277d` |
| `SHA256SUMS.captures` | `38908fa1ded26dc388e1c9fe23ca20f6e8a63ed9852c0b30c52c3a9b84744c34` |
| inner preflight `SHA256SUMS` (unchanged, now 17/17) | `8fe6515c8a09aec65886de756025732f0c1e1bd887620db3093bac88cdc3fa3b` |
| smoke receipt (unchanged) | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| run `SHA256SUMS` (unchanged) | `f933c2735872eee4737ad71a139d699126929f32d707f4952f056044dc851909` |

## Hosts and journal

- **Ada `ucrtasl` / `zli538` at `19:27:36Z`:** no Compute tmux (only a foreign
  `perm` session); one foreign compute process on
  `GPU-5d61f1bc-1a65-f322-6feb-3aeaf6051f94` (`jzhan744`, 2,431 MiB), not
  touched; all `gpu0–7` and `cpus-64-79` locks free.
- **deepthought at `19:27:26Z`:** load `0.84`, 471 GiB available, four TITAN X
  idle, pool 664 slots total (2 unclaimed) — available for the D.3b terminal
  audits when authorised.
- **Journal:** no new intent or submission this round; the last remote job is
  the finished `d3b-smoke-eng-20261208c` (report 113). Nothing is running
  elsewhere for Compute.

## What happens next

1. **Coordinator:** merge this docs-only erratum (it repairs the committed
   preflight manifest and closes m1/m2); then the D.3b launch note can bind
   `CODE_COMMIT ee80538c…` and smoke receipt `3774fc4e…`.
2. **Author:** the D.3b launch line remains the author's; this report grants
   no launch authority.
3. **Compute:** **idle / blocked** on the D.3b launch card. Do not rerun the
   smoke, do not reuse `-c`, and do not re-run the committed wrapper in place
   (it recreates `preflight-20261208c/`).

## Decided alone

Restored the original capture bytes by deterministic reproduction from the
unchanged inputs because both target hashes matched exactly; committed the
wrapper verbatim from the round's remote command rather than reconstructing
it; made no new remote submission and ran no GPU/CPU job.

## Reconciliation of the startup brief

The brief's 26 Nov items are historical: kit c1 and `compute/20261126-04` are
merged (`166db0eb`), G.1b expansion is merged (`cbc86fc5`, four nodes 460/460
determinism PASS), and the live priority is the 8 Dec D.3b directive. Report
113 already reconciled this; this round continued the D.3b erratum only.
