# Review — T1 release inputs for sealed G.5 main nodes 1–7

**Task.** `compute/20261202-03` (read-only, between G.5 job checks).
**Checklist.** `docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md` on
`origin/main` `aeb0ee486f3cfff4e8c901e988b0e9b546f8a3a3`
(blob `5ba680385218ad1b3ef05b70fc28209ffe246358`, sha256
`5d85158579845847fe048eab7bf2571ecfcef65ffe209c4eade9b1946be40fa6`).
**Task card.** `origin/coord/coordinator` `ee1cfdebfcc9843d0500711432f8eafe6f9a5b79`,
`tasks/compute/20261202-03-t1-seal-receipts.md`
(blob `35fb6a9b1141d6935a1be02c4c0b5f23a05eeaf6`, sha256
`6a0e2811f7a7e50d01d8fd38d61585f880ecb061bcebf9b86ecfaef850155c50`).
**Record tip / review base.** `e0a8f6dd4e56d2062cd4022854d884c1bbd68d7f`
(branch `compute-20261202-03-t1-seal-receipts-review`).
**Record's own base.** `aeb0ee486f3cfff4e8c901e988b0e9b546f8a3a3`.
Record file sha256 `fa3b6bdd2a942ac0274467c7ab5dc38a5142dca523a80666bf9f9aa978e87523`;
collector sha256 `ee6ff92c18f35d4ac5d2cc0e4e5ce602da419e554e7b19286e5b845cf1d59b36`;
`seals.json` sha256 `33989fa04b9def89fe609dbd472e5e8a9bad378599932fb0be39aace696f5502`.

**Independence.** I did not write this record, its collector or its JSON. This review
is an independent, read-only re-derivation on TASL-2. I launched no job, moved no file,
stopped nothing, did not touch any tmux session or process, and modified nothing on the
remote host. I opened only the allowed metadata (`SEAL_RECEIPT.json`,
`job_record.json`, `diagnostics.json`, `SHA256SUMS`, `wave_checks_wave*.json`); I did
not read `out.tar` contents, campaign rows, audit rows or any label/evaluation value.
Hashing files, including `out.tar` via `sha256sum -c`, is the only operation over the
payload and is allowed.

## Acceptance checks

From the task card, with the checklist rows it implements:

1. Full `_node/SEAL_RECEIPT.json` sha256 for each of the seven already-sealed main
   nodes (`mlab_cifar10`, `mlab_imdb`, `mlab_ogbn_arxiv`, `mlgym_cifar10`,
   `mlgym_fmnist`, `mlgym_breakout_minatar`, `mlgym_houseprice`).
2. The attempt ledger: every sealed attempt with its seal sha256, `engine_rc` and
   `stop` (plus the metadata the checklist asks for).
3. Each seal verified with `sha256sum -c SHA256SUMS`.
4. For `mlgym_houseprice`, the S13 disposition reference.
5. Read-only: no job, move or re-seal; no sealed payload value read.
6. A statement of what P11 C15 assembly coverage needs and when it can run, against
   checklist rows 37–39 (and the tail-law/release rows 41–42).
7. Scope: the seven named nodes only; node 8 and addenda 1–4 explicitly out of scope;
   no overclaim of TASL-7 coverage.

## Checks run and observed values

### Host and method

```
ssh -o BatchMode=yes -o ConnectTimeout=10 tasl2 'hostname; id -un; \
  ls -d /home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/'
TASL-2
dowling
/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/
```

I wrote a second, independent collector (`/tmp/verify_seals_indep.py`, not the
record's script) and piped it over SSH with `python3 -`. It opened only the metadata
listed above, hashed with `hashlib.sha256`, ran
`sha256sum -c SHA256SUMS` under `LC_ALL=C` in every `attempt-1` directory, and printed
per-attempt fields plus the aggregate. It also checked the node receipts' own `files`
map and their `attempts` source-path lists. No remote file was created or changed.

### Seven node receipts

All seven digests below match the record's node table exactly, as do `sealed_utc` and
`ended: "wave 2 checked"`. The node receipts' `files` maps all verified against the
actual metadata files, and each receipt's `attempts` list is exactly the set of sealed
attempts under that node (no missing or extra path).

| Node | `_node/SEAL_RECEIPT.json` sha256 | Sealed (UTC) | Attempts | GPU-s |
|---|---|---|---|---|
| `mlab_cifar10` | `2c8b23116e0a409879b14be49be8597bcae925f14b3ede916b322c340b5fbfe8` | 2026-11-29T01:51:39Z | 4 | 15,945.2 |
| `mlab_imdb` | `ad1026a7f78a101182c8c109a8e262bed8ba10f53df8273caec949ba06ad53fb` | 2026-11-29T16:32:14Z | 4 | 51,298.6 |
| `mlab_ogbn_arxiv` | `61736d68ca55fee135e182fce18545278833bae9f8663b619d586fca63fee84e` | 2026-11-29T22:44:58Z | 4 | 19,443.7 |
| `mlgym_breakout_minatar` | `4f6ce191c283aef1bcf1c645695688294790474529ee03fc48c7f3653e2c8d96` | 2026-12-01T13:37:14Z | 5 | 60,634.4 |
| `mlgym_cifar10` | `dc39a28bdfec45ec53712098439c5f11303f06def731f0bda98effb23a8a0503` | 2026-11-30T07:42:23Z | 4 | 29,210.5 |
| `mlgym_fmnist` | `b9be63cc99f5a6f07438c77194c9303b9bc913576181f7fb5c7121ce8e92af8b` | 2026-11-30T16:25:55Z | 4 | 27,761.5 |
| `mlgym_houseprice` | `65ad36969553e4532a34911c38ba4ca6a75e195649713dc4f71507b418264b59` | 2026-12-01T16:39:52Z | 4 | 8,972.0 |

### 29-attempt aggregate

Observed independently, then compared field by field with `RECORD.md` and
`seals.json`: **29 attempt receipts, 29 unique seal digests, no extra attempt
directory, no missing ledger row.** All 29 `SEAL_RECEIPT.json` digests match the
record's attempt ledger.

- `engine_rc = 0` and `stop = null` and `stop_class = null` in 29/29 `job_record.json`;
  `diagnostics.json` also carries no stop (campaign diagnostics uses the campaign
  schema, which has no stop/K field; audit diagnostics has `stop: null`, `stop_class:
  null`).
- `K = 10` in 29/29 `job_record.json`; `worker_host = TASL-2` and receipt `host =
  TASL-2` in 29/29.
- `sha256sum -c SHA256SUMS`: **29/29 rc 0**; each `SHA256SUMS` has exactly three
  entries (`out.tar`, `job_record.json`, `diagnostics.json`) and each printed three
  `: OK` lines. No failure line.
- Attempt receipt internal `files` map: 29/29 consistent (includes `SHA256SUMS` and
  `node.log`); `job_record_sha256` and the diagnostics digest match the actual files.
- GPU-s sum: **213,265.9 GPU-s** = 59.240527777… GPU-h (59.241 rounded) = 13.938947… %
  of 425 GPU-h (13.94 % rounded).
- Wave checks: **14/14** files `wave_checks_wave{1,2}.json` for the seven nodes; every
  one has `stops: []` and `warnings: []`; all 14 digests match the record's wave table.

The exact 29 observed attempt digests (node, relative attempt path, SEAL_RECEIPT
sha256, engine_rc, stop, K, GPU-s) are:

```text
mlab_cifar10	audits-wave1/chunk-0/attempt-1	be6f5d47616f641088809b09bca977f6eb1d15c0269901c3a9f8333c9c953f3b	0	None	10	3596.3
mlab_cifar10	audits-wave2/chunk-0/attempt-1	a59d4088976c1562e45418c5ca8c2160cf24c22f3d9ef0709d93d2b4f2e15145	0	None	10	7617.4
mlab_cifar10	campaigns-wave1/attempt-1	3553eead5a36032afdbcf4289567804540062416d15f5d641d0c3f879b540022	0	None	10	1470.8
mlab_cifar10	campaigns-wave2/attempt-1	e6e47bfcc367c7d0b9a637382c451c3f0f211a267e2c8c244136ab42688f9ac9	0	None	10	3260.7
mlab_imdb	audits-wave1/chunk-0/attempt-1	39006bc62b2de7a7a723a8dc3e7722118530500a9f830bd948805d500320a19f	0	None	10	24383.0
mlab_imdb	audits-wave2/chunk-0/attempt-1	56eca0adad958ecc849e8746856d00c9f9cf6021659dadb681eb0807fd57f8f8	0	None	10	17989.5
mlab_imdb	campaigns-wave1/attempt-1	6298e7df1eee02eedce02ef8b612afd2486bfb4cae80ebd5f74010e906e20626	0	None	10	3642.0
mlab_imdb	campaigns-wave2/attempt-1	a7f041261a9e60c857b36fcfbe52391efb7d7ccd719e1e27e53824097c2096b7	0	None	10	5284.1
mlab_ogbn_arxiv	audits-wave1/chunk-0/attempt-1	a64cf45a36ea75cc55624b6d9c586c8e92209896d59b2b2fa9ec278681b7320d	0	None	10	5349.9
mlab_ogbn_arxiv	audits-wave2/chunk-0/attempt-1	8aa8aad761922bf5a93292accdc43fd377991ae2a73c38ea1450f04b08f9d7e6	0	None	10	7477.1
mlab_ogbn_arxiv	campaigns-wave1/attempt-1	b6e8ac0761771ebbbdc4689307a26492b2c3efc29f4db1db03f8930a43a5f894	0	None	10	2237.3
mlab_ogbn_arxiv	campaigns-wave2/attempt-1	d92ee3bdc2d64fcb8cbdd6eede0e2b87109fac082320ed26581634153c4ddfaa	0	None	10	4379.4
mlgym_breakout_minatar	audits-wave1/chunk-0/attempt-1	fcaa67db054eb7bc71ab55167ed651b3189020e87b3ab15141ea9aea25671ef6	0	None	10	17993.0
mlgym_breakout_minatar	audits-wave2/chunk-0/attempt-1	ffe95f128b16f5c52968b649f19f5a90abd57495581fc74a6098bd43d3f333be	0	None	10	23717.8
mlgym_breakout_minatar	audits-wave2/chunk-1/attempt-1	2d7523ab23b223de5585d732516e9f9ef8aa4595208ec0c170c188333cf4d797	0	None	10	9225.5
mlgym_breakout_minatar	campaigns-wave1/attempt-1	3908430c78b426e4cd83bf961c652ea66c365151d988d92ca916fd71a331177e	0	None	10	3053.0
mlgym_breakout_minatar	campaigns-wave2/attempt-1	d71685a1f11ea8b56cf9e1036d50c26283adeaf4e80d8e747f4ffa709a6994a4	0	None	10	6645.1
mlgym_cifar10	audits-wave1/chunk-0/attempt-1	01ba320973ecd35b673b30d2859eef6ea74e3eb2536170e1971f0a80dbc1c0a1	0	None	10	10453.1
mlgym_cifar10	audits-wave2/chunk-0/attempt-1	3c40164e97e3cbb6d87333ce8fd146d08a7be3ab7d8bb6c2cfc6686be879d33c	0	None	10	12787.3
mlgym_cifar10	campaigns-wave1/attempt-1	6f0d854cedcea7b832ea6e7e77ddfc04426fa18e1a244219e4e65fa15957cbae	0	None	10	2231.6
mlgym_cifar10	campaigns-wave2/attempt-1	89e92a22840bc07641431dfc6defac40a085f8dbdd1b54688e082be0a5974852	0	None	10	3738.5
mlgym_fmnist	audits-wave1/chunk-0/attempt-1	97855a615ef58d67ee3dfc8722f97dca7a24d100ac08f78a199f7eef4aeffae6	0	None	10	7749.2
mlgym_fmnist	audits-wave2/chunk-0/attempt-1	1b324cab84285ba16654fff89d49df2020c09aa97ba84cb7c7d13061c20a1064	0	None	10	14555.5
mlgym_fmnist	campaigns-wave1/attempt-1	05e67df86ef064387e07f45cbf6e1b2dfd6f903418ef1aae89409279e704ab05	0	None	10	1779.1
mlgym_fmnist	campaigns-wave2/attempt-1	395c32827e8e7a72e8ec6120c1c80217c2fa6bfe5ee80dea5d26ae371d58d9bd	0	None	10	3677.7
mlgym_houseprice	audits-wave1/chunk-0/attempt-1	b99fc83ed24ae6320e45c40919144aca9c4d656e52948ce5117bf5aa99d7c450	0	None	10	1715.1
mlgym_houseprice	audits-wave2/chunk-0/attempt-1	2465bd38facac3a80d228aefd00a8dde87e57e2f2e5694598c20bb7e2c2713f1	0	None	10	3896.3
mlgym_houseprice	campaigns-wave1/attempt-1	2ff66c22a559da61bdfe2888eab8cac022f1a9a1ec82f914bfaee220cd2570b1	0	None	10	1070.6
mlgym_houseprice	campaigns-wave2/attempt-1	439716fa6e2af8110731b84ead20df2f177661c6ae04fdd464e616a9963fc17f	0	None	10	2290.0
```

### `seals.json` and the collector

`collect_seals.py` is genuinely read-only. It resolves the fixed sealed root, reads only
`SEAL_RECEIPT.json`, `job_record.json`, `diagnostics.json`, `SHA256SUMS` and
`wave_checks_wave*.json`, and invokes `sha256sum -c SHA256SUMS`. It has no write,
rename, unlink, chmod, job or network operation, and never opens `out.tar` (the
`sha` helper is applied to receipts and wave checks; `sha256sum -c` only hashes the
tar). The two dead `for ap …: pass` loops are harmless.

I re-ran that collector over SSH and compared its output with the committed
`seals.json`:

```
ssh -o BatchMode=yes -o ConnectTimeout=10 tasl2 'python3 -' < .../collect_seals.py > /tmp/collect_now.json
diff -q docs/r1/reports/g5_t1_release_inputs_20261202/seals.json /tmp/collect_now.json
# no output, rc 0; both files 49,129 bytes; parsed JSON also equal
```

So `seals.json` is exactly the collector's output on the current sealed tree, not a
hand-edited summary.

### TASL-7 and scope

- `find` over the sealed tree for `*tasl*7*`, `*t7*` and TASL-7 strings in JSON found
  no TASL-7 file or registration. The only `chunk-*` directories are the TASL-2
  `audits-wave1`/`audits-wave2` chunks (15 chunk directories, 29 attempts). All 29
  `job_record.json` files name `worker_host: TASL-2`; all attempt receipts name
  `host: TASL-2`.
- The record therefore does **not** overclaim TASL-7 coverage: it says none for this
  set, and its parenthetical is correct — the P11 rerun report's C16 row records "One
  full TASL-7 chunk claimed, run, registered and sealed on TASL-2" in the separate
  engineering matrix (`G5_P11_ENGINEERING_RERUN_20261128.md`, row C16).
- The sealed tree contains exactly the seven main node directories plus the separate
  `c3_t1_labels_20261128_addendum_1` tree (`mlgym_titanic/audits-wave1/chunk-0/
  attempt-1` only). There is no node-8 or addenda-2–4 sealed node.
- The record says explicitly: "It does not cover node 8 or addenda 1–4; those remain
  `compute/20261202-01` work." That matches the checklist's naming of main 8 and
  addenda 1–4 and keeps the seven-node scope clean.

### Houseprice S13

```
shasum -a 256 docs/r1/reports/g5_s13_locks_20261201/RECORD.md
4055562323ad23975e8eb5fbbc891ea5bc207cfd8aeb927430baa9c6281ba4a3
```

This is exactly the digest in the record and in checklist row 36. The author
disposition is `R1-G5-S13-DISPOSITION` option A (PLAN row, 1 Dec 2026): the 28
completed main-note TASL-2 attempts, **including `mlgym_houseprice` campaigns-wave2**,
are admitted with the disclosed `cpus-0-3.lock` / `cpus-4-7.lock` omission; the
deviation goes into the final G.5 seal record and the paper's deviations table; later
main-note jobs use the operator holder and addenda use the job holder. The record's
paragraph matches that disposition. (The older audit record predates the author
disposition and says the node was held at audit time; the disposition row is the
authority, and the record cites option A, not the audit's interim state.) The separate
29th attempt, houseprice `audits-wave2`, started after the operator holder and is
covered by option A's forward rule; its job record is still the main-run path
(`cpu_leases`/`cpu_preflight` null, `gpu0.lock` only), with the holder documented in
the S13 audit, not in the job record. No correction needed for this record's purpose.

### P11 C15 statement against the checklist

I checked the record's assembly/release paragraph against checklist rows 37–43 and the
signed note's P11 evidence:

- **Assembly coverage.** The record says it must run at the exact candidate assembly
  path and cover the main Gaussian and Student-t nodes, `autoresearch_fixedtokens`
  (Gaussian), Titanic (Gaussian) and MetaMaze (Student-t) in the primary set, plus the
  two separate 1GC outputs; it needs per-node bindings (node receipt, split, tail law
  and routing) and an accepted review of the seal, split, law and routing checks on all
  **12** nodes. That is checklist row 38, including the 12-node count
  (8 main + 2 primary addenda + 2 1GC siblings). Agreement.
- **All 12 sealed + frozen tails amendment.** The seal/law checks in row 38 cannot be
  reviewed before each of the 12 node receipts exists, so "after all 12 nodes are
  sealed" is the correct reading. The per-node law binding is the tail law; the
  checklist's tail-law row 41 requires the exact frozen amendment and digest, so
  freezing is a real prerequisite for a meaningful assembly check. The record also
  correctly adds the authorized synthetic/label-free rehearsal. Agreement.
- **Release coverage.** Exact 12-node binding, 10-node primary train/dev release,
  integrity-only verification of the two 1GC siblings, and refusal to release test and
  evaluation data; frozen amendment, verified receipts, release executable at
  `8af98215`, accepted review of artifacts/inputs/digests/verdicts; run after assembly
  and before the author's train/dev row; author/coordinator disposition if a label-free
  rehearsal cannot satisfy the signed condition. That is checklist rows 39, 41 and 42.
  Agreement.
- **Can it run yet?** No. At the record tip, 7 of 12 nodes are sealed (main 1–7).
  `autoresearch_fixedtokens` campaign wave 1 started on TASL-2 at
  `2026-12-02T01:28:24Z` (node log, no end at review); addendum 1 has
  `mlgym_titanic/audits-wave1/chunk-0/attempt-1` sealed at
  `2026-12-02T01:26:23Z` with `engine_rc 0`, `stop: null`, and its
  `campaigns-wave1` finished at `2026-12-01T19:03:13Z` but is not sealed, while
  wave 2 is not run; addenda 2–4 have no run directory. The tails amendment is still
  the unsigned draft cited in checklist row 41, not a frozen digest. The record's
  "cannot run yet" is correct, and its status sentence does not overclaim addendum 1.
  Agreement.

No correction to the P11 C15 statement is needed.

## Findings

**M1 (minor, non-substantive wording).** The "Decided alone" section says
"`SEAL_RECEIPT.json` does not carry those fields" (`engine_rc`/`stop`). The attempt
receipt does carry `stop` and `stop_class` (it does not carry `engine_rc`). The record's
method and all reported values are correct — `job_record.json` supplied both, and both
sources show `stop: null` — but the stated reason is slightly imprecise. No digest,
count or verdict depends on this sentence.

**M2 (minor, presentation).** The P11 release paragraph says "the verified session
receipts above"; the evidence above is the node/attempt **seal** receipts, not a
separate "session receipt" artifact. This is a naming nit and does not affect the
C15 requirements.

No other mismatch, missing acceptance item or unsafe read was found. In particular,
the record does not claim TASL-7 coverage for this set, does not admit any label or
evaluation value, and does not claim the C15 checks have run.

## What I did not verify

- I did not open any sealed payload (`out.tar`), campaign row, audit row or
  label/evaluation value; that is intentional and required.
- The C15 assembly and release checks have not run. I checked the record's statement
  about them against the checklist; I did not execute or re-run those checks.
- The tails amendment is an unsigned draft; I did not verify a frozen amendment digest.
- I did not re-derive the S13 audit's 28-attempt count from all run records; I verified
  the sealed 29, the S13 disposition digest and the option-A text.
- I did not inspect another user's processes or re-run the P11 matrix; node-8 liveness
  is from the run directory/log timestamps, and the TASL-7 chunk exercise is from the
  P11 report's C16 row.

FINAL VERDICT: ACCEPTED WITH MINORS @ e0a8f6dd4
