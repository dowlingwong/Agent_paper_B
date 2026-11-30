# P.4 phase-2 early label-free preflight on Ada — `compute/20261130-16`

- **Task:** `compute/20261130-16`; P.4 phase-2 authorization draft steps 1, 4 and "Ada capacity
  and second guard"; runbook `docs/r1/runbooks/P4_PHASE2_LABEL_FREE_PREFLIGHT_20261130.md`.
- **Base:** `origin/main` `957f4fe73a71710386f59f3eb747e0ffaad870b1` (the coordinator's 14:00
  publication; `main` unchanged at dispatch and at the preflight call).
- **Deliverable branch:** `compute-20261130-16-p4-p2-labelfree` @ `<tip>` (driver commit
  `8c904ec20b8a0110cf693918526e1bcf79a4d929`).
- **Label:** `ENGINEERING_ONLY`. **Result: PASS**, 14/14 expected case outcomes, wall clock
  66.6 s. No label value, partition, evaluation file, model or tokenizer was opened
  (`opened_label_files: 0`; the synthetic probe roots contain no partition body).
- **Attempt:** `c` (fresh attempt directory) in tmux `p4-p2-labelfree-20261130-c` on Ada
  `ucrtasl`, as `zli538`. Host record: `captures/host_receipt.json`.

## What this pass establishes

The formal `r1.c3.train.p4_phase2 sft-data --preflight` entry point ran from a clean clone of
published `CODE` `957f4fe73` on a leased RTX 6000 Ada card with the empty-source spec
(`{"schema":"trackp_p4_phase2_data/v1","paper_commit":"957f4fe73…","sources":{}}`, sha256
`fc40aca7…`). It advertised and fetched published `origin/main` on the call, verified published
ancestry, committed file identity, the additions-only PLAN rule, the source authority, the D8
confirmation and the original sweep-1 label **tree entry**, and stopped before any data path.

The guard matrix then used fresh clones of the same `CODE` and an isolated throwaway Git origin
seeded from published `CODE`; every fixture mutation was published to that local origin only.
Each case asserts the refusal **reason**, not merely that the command refused:

| Case | Route | rc | Observed diagnostic |
|---|---|---:|---|
| `published_origin` | real GitHub origin, exact code | 0 | receipt; published = tracking = `957f4fe73` |
| `plan_append` | fixture, additions-only PLAN growth | 0 | published `88cce4c8…`, tracking stays `957f4fe73`; pinned PLAN `46bf44bb…` stays, published PLAN advances |
| `plan_changed` | fixture, changed pinned PLAN line | 2 | `removed or changed a pinned P.4 PLAN line: docs/r1/PLAN.md` |
| `classification_changed` | fixture | 2 | `differs from evidence authority: results/r1/evidence/C3_sweep_classification_20261028.json` |
| `freeze_changed` | fixture | 2 | `differs from evidence authority: docs/r1/authorizations/C3_SWEEP1_LABEL_FREEZE_20261124.md` |
| `split_changed` | fixture | 2 | `differs from evidence authority: r1/c3/splits/c3_p3_split_v2.json` |
| `source_label_changed` | fixture, original label tree entry | 2 | `P.4 source label block differs from the signed freeze in the checkout or published main` |
| `unreachable_origin` | fixture, no fetch | 2 | `P.4 could not fetch published origin/main` |
| `checkout_mismatch` |  spec `CODE^` vs checkout `CODE` | 2 | `phase-2 checkout differs from the pinned commit` |
| `synthetic_receipts` | metadata-only probes, absent partitions | 0 | `metadata_receipt_probes` `sweep1`,`sweep2`,`g5`; `opened_label_files: 0` |
| `receipt_bytes_changed` | synthetic receipt bytes | 2 | `sweep1: altered or out-of-scope train/dev receipt` |
| `receipt_wrong_stage` | synthetic `stage: test` | 2 | `g5: altered or out-of-scope train/dev receipt` |
| `receipt_wrong_outputs` | synthetic extra output entry | 2 | `g5: altered or out-of-scope train/dev receipt` |
| `evidence_no_t1_release` | evidence command, no published T1 release | 2 | `R1-T1-LABELS-UNSEAL is absent from published main`; `out_absent` not created |

The positive metadata-probe case uses three synthetic `traindev/RECEIPT.json` files whose
`outputs` name a partition digest but whose partition bodies are deliberately absent. The probe
reads only the receipt metadata; the absent bodies are checked to remain absent. `t1_release_published`
and `t1_release_committed` are both **false** at this pass, which is allowed pre-release.

## Identity, lease and runtime

| Field | Value |
|---|---|
| Host / account | `ucrtasl` (Ada), uid 1008, `zli538`; 96 logical CPUs; load 10.43/11.84/12.76 at start |
| GPU | card 2, `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, RTX 6000 Ada 49,140 MiB; 5 MiB used, no compute process at start and end |
| Lease | `/data1/zli538/r1_locks/gpu2.lock`, `fcntl.flock(LOCK_EX|LOCK_NB)` held by the driver (fd 3) for the whole pass |
| CPU set | `taskset -c 0-7` (D.3a holds the 64–79 set; no overlap) |
| Runtime | `/data1/zli538/paperb_p4_20261127/venv/bin/python` (the venv shim path, not its resolved target), Python 3.12.10; numpy 2.4.4, torch 2.6.0+cu124, transformers 5.19.0; python binary sha256 `8a652c48…` |
| Env3 freeze | `/data1/zli538/paperb_p4_20261127/freeze.txt` sha256 `50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08` = the phase-1 note's `env3_freeze` |
| Harness | `/data1/zli538/paperb_p4_20261127/harness` at `897d83c8efa364ec2fdd37288241cc42e01d7274`, clean |
| Paper B conflict | none: D.3a runs on card 7 only; no other Paper B job on Ada; C(b) is stopped |

## Receipt fields (real-origin call)

| Field | Value |
|---|---|
| `schema` | `trackp_p4_phase2_guard_preflight/v1` |
| `label` | `ENGINEERING_ONLY` |
| `spec_sha256` | `fc40aca7eeb65451ec9205bddd2159e321f9b47973a0ce127a71a53f36e364d3` |
| `paper_commit` | `957f4fe73a71710386f59f3eb747e0ffaad870b1` |
| `published_main` / `tracking_main` | `957f4fe73a71710386f59f3eb747e0ffaad870b1` / same |
| `pinned_plan_sha256` / `published_plan_sha256` | `46bf44bb…` / `46bf44bb…` |
| `source_label_tree_entry` | `100644 blob 8f517f7abc66df04253f08f90d7459943dec737c  docs/r1/reports/b2_audit_20261119/label_block.jsonl` |
| `t1_release_published` / `t1_release_committed` | `false` / `false` |
| `opened_label_files` | `0` |
| `metadata_receipt_probes` | `{}` (empty-source early pass) |

The protected-file digests in the receipt match the published authority: e.g. label freeze
`d0c8d10a…`, preregistration `aa1a961b…`, split-v2 amendment `970d3e45…`, split v2
`4dd46796…`, classification `bb6d891c…`, release `5b5f6d4f…`, gate `a3f7d002…`,
builder `0feed789…`, FEAT-ONE identity `039b8360…`, source completion `e28bee5e…`.

## Required hashes

| Artifact | sha256 |
|---|---|
| `captures/preflight_record.json` | `1ec1264d3e830bce2e8a242f4a7cd9ffcd78816c57a578d5a7b552009efbb76c` |
| `captures/SHA256SUMS.txt` (70 files) | `1c1533f009954cdaa15315c1c958ee655ff63a1a90c24c113b87150e761be736` |
| `captures/cases/published_origin/receipt.json` | `ac353dd5b1e1a6d1ff7dfe4b404f6025a910af3255c845ad2f3cace0d7c209ae` |
| `captures/specs/empty.json` | `fc40aca7eeb65451ec9205bddd2159e321f9b47973a0ce127a71a53f36e364d3` |
| `captures/host_receipt.json` | `dc7685577322c7b0581985bcbfa01ba169a83e2a1f709a6ac87905e967b09388` |
| `captures/launch_c.sh` | `8a0c20bc303521c35c37e89dc7f52d81942172d5ac981dbe240e566e5a8714b2` |
| driver commit | `8c904ec20b8a0110cf693918526e1bcf79a4d929` |

`cd captures && sha256sum -c SHA256SUMS.txt` returns 0 with 70/70 `OK`. The seal covers the
case outputs, specs, synthetic metadata, host receipt, clone receipt and the preflight record;
it intentionally excludes the cloned repositories and fixture worktrees.

## Attempt history (engineering iterations, not outcomes)

| Attempt | tmux / cap | Outcome | Cause |
|---|---|---|---|
| `-a` | `p4-p2-labelfree-20261130-a` / `a` | rc 1 before any case | the driver resolved the venv `python` symlink, so the interpreted runtime was the uvpython base and `numpy` was not importable. Empty cap `a` preserved |
| `-b` | `-b` / `b` | **logic PASS** (14/14) but rc 1 while sealing | sealing walked the cloned repositories and hit a checked-in unreadable fixture file; `preflight_record.json` (`PASS`, 66.6 s) and all case captures exist, but `SHA256SUMS.txt` was not written. Cap `b` preserved |
| `-c` | `-c` / `c` | **PASS**, rc 0, sealed 70/70 | fixed venv-shim handling and capture-only sealing; this record |

`a` and `b` are not evidence; nothing in them was deleted or reused.

## What this pass does not do

This is the **early** pass. It does not set `phase2_second_guard_preflight_sha256` for the
authorization, does not prove the post-release bound-spec path, and does not open T1. The final
pass must rerun the same entry point at the post-train/dev-release launch commit with the real
bound data spec and receipt metadata, require `t1_release_published` and `t1_release_committed`
true, and record the exact final-pass JSON SHA-256. The guard matrix and final-pass receipts are
reviewed together.

## Decided alone

Took empty card 2 under the reviewed per-card lease, with CPUs 0-7 (no overlap with D.3a's
64–79 set); used fresh attempt directories `b` and `c` after two engineering failures, preserving
`a` and `b`; kept the venv shim path rather than its resolved interpreter; sealed only capture
files so the seal covers the evidence artifacts, not the cloned repositories.

## What happens next

1. Independent Tier-E review of this record, the driver and the `-c` captures at the exact tip.
2. On acceptance, the coordinator holds the early-pass receipt for the phase-2 authorization;
   the final pass waits for the T1 train/dev release and the post-release launch commit.
3. No Paper B step is unblocked by this pass alone; the phase-2 signature still waits for G.5,
   the train/dev release, the reviewed implementation and the final preflight.
