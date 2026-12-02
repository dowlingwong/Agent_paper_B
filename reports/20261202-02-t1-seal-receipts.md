# compute/20261202-03 — T1 release inputs for the seven sealed G.5 main nodes (PASS, reviewed)

**Task.** `compute/20261202-03`, read-only, between G.5 job checks. Supplies the
node receipts, attempt ledger, seal verification and houseprice S13 reference that
the merged T1 train/dev release checklist names as Compute's missing inputs. No job
was submitted, no file moved on the host, no partition opened.

**Base / tips.** `origin/main` `aeb0ee486f3cfff4e8c901e988b0e9b546f8a3a3`. Record
branch `compute-20261202-03-t1-seal-receipts` tip **`e0a8f6dd4e56d2062cd4022854d884c1bbd68d7f`**.
Independent review branch `compute-20261202-03-t1-seal-receipts-review` tip
**`494b2d6e248b7de72f9339e3dabf702e5d6ea664`**.

## Result (five lines)

- **PASS:** all seven sealed main nodes are internally consistent and fully sealed.
- 29 sealed attempts; every one `engine_rc 0`, `stop: null`, `stop_class: null`,
  `K = 10`; 29/29 `sha256sum -c SHA256SUMS` PASS; 14/14 wave-check files
  `stops: []`, `warnings: []`.
- All 29 attempts ran on TASL-2; **no TASL-7 audit chunk is registered** for these
  seven nodes. Node 8 and addenda 1–4 are explicitly out of scope.
- Measured total **213,265.9 GPU-s = 59.241 GPU-h**, 13.94 % of the signed 425 GPU-h
  threshold.
- Houseprice is covered by `R1-G5-S13-DISPOSITION` option A: 28 completed main-note
  TASL-2 attempts admitted with the disclosed `cpus-0-3` / `cpus-4-7` lease omission;
  audit record sha256 `4055562323ad23975e8eb5fbbc891ea5bc207cfd8aeb927430baa9c6281ba4a3`.

## Node receipt digests (`_node/SEAL_RECEIPT.json`)

| Node | sha256 |
|---|---|
| `mlab_cifar10` | `2c8b23116e0a409879b14be49be8597bcae925f14b3ede916b322c340b5fbfe8` |
| `mlab_imdb` | `ad1026a7f78a101182c8c109a8e262bed8ba10f53df8273caec949ba06ad53fb` |
| `mlab_ogbn_arxiv` | `61736d68ca55fee135e182fce18545278833bae9f8663b619d586fca63fee84e` |
| `mlgym_cifar10` | `dc39a28bdfec45ec53712098439c5f11303f06def731f0bda98effb23a8a0503` |
| `mlgym_fmnist` | `b9be63cc99f5a6f07438c77194c9303b9bc913576181f7fb5c7121ce8e92af8b` |
| `mlgym_breakout_minatar` | `4f6ce191c283aef1bcf1c645695688294790474529ee03fc48c7f3653e2c8d96` |
| `mlgym_houseprice` | `65ad36969553e4532a34911c38ba4ca6a75e195649713dc4f71507b418264b59` |

The full 29-row attempt ledger, wave-check digests and per-attempt `engine_rc`,
`stop`, `K`, GPU-s and seal digests are in
`docs/r1/reports/g5_t1_release_inputs_20261202/RECORD.md` and `seals.json` on the
record branch.

## Artifact hashes

| Artifact | sha256 |
|---|---|
| `RECORD.md` | `fa3b6bdd2a942ac0274467c7ab5dc38a5142dca523a80666bf9f9aa978e87523` |
| `seals.json` | `33989fa04b9def89fe609dbd472e5e8a9bad378599932fb0be39aace696f5502` |
| `collect_seals.py` | `ee6ff92c18f35d4ac5d2cc0e4e5ce602da419e554e7b19286e5b845cf1d59b36` |
| review `G5_T1_RELEASE_INPUTS_REVIEW_20261202.md` | `63417a82efb33f08c938c3b6bb37447b4fff2f0b61b3e06182e145b6c74fc5c0` |

Re-running the collector on TASL-2 reproduced `seals.json` byte-identically
(49,129 bytes), and the reviewer independently re-derived the seven node digests,
the 29 attempt digests, all `sha256sum -c` results, the 14 wave checks and the GPU
total.

## Review

**ACCEPTED WITH MINORS** at `e0a8f6dd4` (review commit `494b2d6e2`). Two
non-substantive wording minors only:

- **M1:** the "Decided alone" sentence says `SEAL_RECEIPT.json` lacks
  `engine_rc`/`stop`; it does carry `stop`/`stop_class` (not `engine_rc`). Both
  sources show `stop: null`; no value is affected.
- **M2:** the P11 release paragraph says "session receipts" where the evidence is
  the node/attempt **seal** receipts.

Neither changes a digest, count or verdict. The record tip stays as reviewed; the
minors can be folded into the release-package assembly wording.

## P11 C15 — what remains and when it can run

- **Assembly** must run at the exact candidate assembly path and cover all **12**
  nodes (main Gaussian and Student-t nodes, `autoresearch_fixedtokens` Gaussian,
  addendum 1 Titanic Gaussian, addendum 2 MetaMaze Student-t in the primary set,
  and the two 1GC siblings separately), with per-node seal/split/law/routing
  bindings and an accepted review. It can run only after all 12 nodes are sealed and
  the tails amendment is frozen; it must use an authorised synthetic or label-free
  rehearsal.
- **Release** must cover the exact 12-node binding, the 10-node primary train/dev
  release, integrity-only verification of the two 1GC siblings and refusal to
  release test/evaluation data, with the frozen amendment and release executable at
  `8af98215`. It runs after assembly and before the author's release row.
- **Now:** 7 of 12 nodes are sealed. Node 8 is executing (`compute/20261202-01`);
  addendum 1 has `audits-wave1` chunk 0 sealed but its remaining waves are not run;
  addenda 2–4 are unstarted; the tails amendment is still an unsigned draft.
  Therefore neither C15 check can run yet.

## What this does not establish

It admits, combines or opens no label or evaluation value; it does not replace the
signed release row, the tails amendment or the C15 checks; it does not cover node 8
or addenda 1–4. A source read is the record branch, not this message branch.

## What happens next

Node 8 seals → Titanic resumes (chunk 1 and its remaining waves) → addenda 2, 3, 4
serially. C15 assembly/release then run on the exact 12-node package, with review,
before the author signs the T1 train/dev release row.
