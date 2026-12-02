# T1 release inputs — sealed G.5 main nodes 1–7 (Compute record)

Task `compute/20261202-03` (read-only, between G.5 job checks), from
`docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md` on `main` `aeb0ee48`.
Base `aeb0ee486f3cfff4e8c901e988b0e9b546f8a3a3`. This record supplies the full node
receipt digests, the attempt ledger and the seal verification for the seven already
sealed G.5 main nodes, the houseprice S13 disposition reference, and the status of the
P11 C15 assembly and release coverage. It launches no job, moves no file and re-seals
nothing.

## Method

- Host TASL-2, read-only. Sealed root:
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/`.
- For every sealed attempt under a node, `SHA256SUMS` was verified in place with
  `sha256sum -c SHA256SUMS`; all 29 records returned rc 0. The attempt's
  `SEAL_RECEIPT.json` was hashed; `job_record.json` supplied `engine_rc`, `stop`,
  `stop_class`, `K`, `finished_utc`, `gpu_seconds` and `out_tar_sha256`; the
  `_node/wave_checks_wave{1,2}.json` files supplied `stops`/`warnings`.
- No sealed payload (`out.tar`, campaign ledger, audit rows) was opened; this record
  carries counts, digests and verdicts only.
- The collector and its full JSON output accompany this record as
  `collect_seals.py` and `seals.json`.

## Verdict

**PASS — all seven sealed main nodes are internally consistent and fully sealed.**
29 sealed attempts; every one has `engine_rc 0`, `stop: null`, `stop_class: null`,
`diag_stop: null`, `K = 10`, and a passing `sha256sum -c`. Every node receipt ends
`wave 2 checked`. Total measured GPU time across these 29 attempts is
**213,265.9 GPU-s = 59.241 GPU-h**, 13.94 % of the signed 425 GPU-h reporting
threshold. All 29 attempts record `worker_host: TASL-2`; **no TASL-7 audit chunk is
registered for these seven main nodes** in the sealed tree, so the checklist's
"registered TASL-7 chunk" field is `none` for this set (the TASL-7 chunk path is
exercised separately by the P11 matrix).

## Node receipts (seven sealed main nodes)

| Node | `_node/SEAL_RECEIPT.json` sha256 | Sealed (UTC) | Ended | Sealed attempts |
|---|---|---|---|---|
| `mlab_cifar10` | `2c8b23116e0a409879b14be49be8597bcae925f14b3ede916b322c340b5fbfe8` | 2026-11-29T01:51:39Z | `wave 2 checked` | 4 |
| `mlab_imdb` | `ad1026a7f78a101182c8c109a8e262bed8ba10f53df8273caec949ba06ad53fb` | 2026-11-29T16:32:14Z | `wave 2 checked` | 4 |
| `mlab_ogbn_arxiv` | `61736d68ca55fee135e182fce18545278833bae9f8663b619d586fca63fee84e` | 2026-11-29T22:44:58Z | `wave 2 checked` | 4 |
| `mlgym_breakout_minatar` | `4f6ce191c283aef1bcf1c645695688294790474529ee03fc48c7f3653e2c8d96` | 2026-12-01T13:37:14Z | `wave 2 checked` | 5 |
| `mlgym_cifar10` | `dc39a28bdfec45ec53712098439c5f11303f06def731f0bda98effb23a8a0503` | 2026-11-30T07:42:23Z | `wave 2 checked` | 4 |
| `mlgym_fmnist` | `b9be63cc99f5a6f07438c77194c9303b9bc913576181f7fb5c7121ce8e92af8b` | 2026-11-30T16:25:55Z | `wave 2 checked` | 4 |
| `mlgym_houseprice` | `65ad36969553e4532a34911c38ba4ca6a75e195649713dc4f71507b418264b59` | 2026-12-01T16:39:52Z | `wave 2 checked` | 4 |

## Attempt ledger

| Node | Job / chunk / attempt | Seal receipt sha256 | `engine_rc` | `stop` | K | GPU-s | `sha256sum -c` |
|---|---|---|---|---|---|---|---|
| `mlab_cifar10` | audits-wave1 / chunk 0 / attempt 1 | `be6f5d47616f641088809b09bca977f6eb1d15c0269901c3a9f8333c9c953f3b` | 0 | `None` | 10 | 3596.3 | PASS |
| `mlab_cifar10` | audits-wave2 / chunk 0 / attempt 1 | `a59d4088976c1562e45418c5ca8c2160cf24c22f3d9ef0709d93d2b4f2e15145` | 0 | `None` | 10 | 7617.4 | PASS |
| `mlab_cifar10` | campaigns-wave1 / attempt 1 | `3553eead5a36032afdbcf4289567804540062416d15f5d641d0c3f879b540022` | 0 | `None` | 10 | 1470.8 | PASS |
| `mlab_cifar10` | campaigns-wave2 / attempt 1 | `e6e47bfcc367c7d0b9a637382c451c3f0f211a267e2c8c244136ab42688f9ac9` | 0 | `None` | 10 | 3260.7 | PASS |
| `mlab_imdb` | audits-wave1 / chunk 0 / attempt 1 | `39006bc62b2de7a7a723a8dc3e7722118530500a9f830bd948805d500320a19f` | 0 | `None` | 10 | 24383.0 | PASS |
| `mlab_imdb` | audits-wave2 / chunk 0 / attempt 1 | `56eca0adad958ecc849e8746856d00c9f9cf6021659dadb681eb0807fd57f8f8` | 0 | `None` | 10 | 17989.5 | PASS |
| `mlab_imdb` | campaigns-wave1 / attempt 1 | `6298e7df1eee02eedce02ef8b612afd2486bfb4cae80ebd5f74010e906e20626` | 0 | `None` | 10 | 3642.0 | PASS |
| `mlab_imdb` | campaigns-wave2 / attempt 1 | `a7f041261a9e60c857b36fcfbe52391efb7d7ccd719e1e27e53824097c2096b7` | 0 | `None` | 10 | 5284.1 | PASS |
| `mlab_ogbn_arxiv` | audits-wave1 / chunk 0 / attempt 1 | `a64cf45a36ea75cc55624b6d9c586c8e92209896d59b2b2fa9ec278681b7320d` | 0 | `None` | 10 | 5349.9 | PASS |
| `mlab_ogbn_arxiv` | audits-wave2 / chunk 0 / attempt 1 | `8aa8aad761922bf5a93292accdc43fd377991ae2a73c38ea1450f04b08f9d7e6` | 0 | `None` | 10 | 7477.1 | PASS |
| `mlab_ogbn_arxiv` | campaigns-wave1 / attempt 1 | `b6e8ac0761771ebbbdc4689307a26492b2c3efc29f4db1db03f8930a43a5f894` | 0 | `None` | 10 | 2237.3 | PASS |
| `mlab_ogbn_arxiv` | campaigns-wave2 / attempt 1 | `d92ee3bdc2d64fcb8cbdd6eede0e2b87109fac082320ed26581634153c4ddfaa` | 0 | `None` | 10 | 4379.4 | PASS |
| `mlgym_breakout_minatar` | audits-wave1 / chunk 0 / attempt 1 | `fcaa67db054eb7bc71ab55167ed651b3189020e87b3ab15141ea9aea25671ef6` | 0 | `None` | 10 | 17993.0 | PASS |
| `mlgym_breakout_minatar` | audits-wave2 / chunk 0 / attempt 1 | `ffe95f128b16f5c52968b649f19f5a90abd57495581fc74a6098bd43d3f333be` | 0 | `None` | 10 | 23717.8 | PASS |
| `mlgym_breakout_minatar` | audits-wave2 / chunk 1 / attempt 1 | `2d7523ab23b223de5585d732516e9f9ef8aa4595208ec0c170c188333cf4d797` | 0 | `None` | 10 | 9225.5 | PASS |
| `mlgym_breakout_minatar` | campaigns-wave1 / attempt 1 | `3908430c78b426e4cd83bf961c652ea66c365151d988d92ca916fd71a331177e` | 0 | `None` | 10 | 3053.0 | PASS |
| `mlgym_breakout_minatar` | campaigns-wave2 / attempt 1 | `d71685a1f11ea8b56cf9e1036d50c26283adeaf4e80d8e747f4ffa709a6994a4` | 0 | `None` | 10 | 6645.1 | PASS |
| `mlgym_cifar10` | audits-wave1 / chunk 0 / attempt 1 | `01ba320973ecd35b673b30d2859eef6ea74e3eb2536170e1971f0a80dbc1c0a1` | 0 | `None` | 10 | 10453.1 | PASS |
| `mlgym_cifar10` | audits-wave2 / chunk 0 / attempt 1 | `3c40164e97e3cbb6d87333ce8fd146d08a7be3ab7d8bb6c2cfc6686be879d33c` | 0 | `None` | 10 | 12787.3 | PASS |
| `mlgym_cifar10` | campaigns-wave1 / attempt 1 | `6f0d854cedcea7b832ea6e7e77ddfc04426fa18e1a244219e4e65fa15957cbae` | 0 | `None` | 10 | 2231.6 | PASS |
| `mlgym_cifar10` | campaigns-wave2 / attempt 1 | `89e92a22840bc07641431dfc6defac40a085f8dbdd1b54688e082be0a5974852` | 0 | `None` | 10 | 3738.5 | PASS |
| `mlgym_fmnist` | audits-wave1 / chunk 0 / attempt 1 | `97855a615ef58d67ee3dfc8722f97dca7a24d100ac08f78a199f7eef4aeffae6` | 0 | `None` | 10 | 7749.2 | PASS |
| `mlgym_fmnist` | audits-wave2 / chunk 0 / attempt 1 | `1b324cab84285ba16654fff89d49df2020c09aa97ba84cb7c7d13061c20a1064` | 0 | `None` | 10 | 14555.5 | PASS |
| `mlgym_fmnist` | campaigns-wave1 / attempt 1 | `05e67df86ef064387e07f45cbf6e1b2dfd6f903418ef1aae89409279e704ab05` | 0 | `None` | 10 | 1779.1 | PASS |
| `mlgym_fmnist` | campaigns-wave2 / attempt 1 | `395c32827e8e7a72e8ec6120c1c80217c2fa6bfe5ee80dea5d26ae371d58d9bd` | 0 | `None` | 10 | 3677.7 | PASS |
| `mlgym_houseprice` | audits-wave1 / chunk 0 / attempt 1 | `b99fc83ed24ae6320e45c40919144aca9c4d656e52948ce5117bf5aa99d7c450` | 0 | `None` | 10 | 1715.1 | PASS |
| `mlgym_houseprice` | audits-wave2 / chunk 0 / attempt 1 | `2465bd38facac3a80d228aefd00a8dde87e57e2f2e5694598c20bb7e2c2713f1` | 0 | `None` | 10 | 3896.3 | PASS |
| `mlgym_houseprice` | campaigns-wave1 / attempt 1 | `2ff66c22a559da61bdfe2888eab8cac022f1a9a1ec82f914bfaee220cd2570b1` | 0 | `None` | 10 | 1070.6 | PASS |
| `mlgym_houseprice` | campaigns-wave2 / attempt 1 | `439716fa6e2af8110731b84ead20df2f177661c6ae04fdd464e616a9963fc17f` | 0 | `None` | 10 | 2290.0 | PASS |

## Wave checks

| Node | File | sha256 | `stops` | `warnings` |
|---|---|---|---|---|
| `mlab_cifar10` | `wave_checks_wave1.json` | `e2e6eecef03ed110090d8ca3cb88f19c2c0cc367ebdd4aaf7b5d5b7e25844177` | `[]` | `[]` |
| `mlab_cifar10` | `wave_checks_wave2.json` | `7583d9aa2e6b6745ccca358d8c5273fbce87332d0b79901bfd3799b4c2ca8127` | `[]` | `[]` |
| `mlab_imdb` | `wave_checks_wave1.json` | `3a14f10d1b6d8ef90836434ca031a1ba731855477ef1d1b170e67dc554bb89ad` | `[]` | `[]` |
| `mlab_imdb` | `wave_checks_wave2.json` | `6fc6877e6c75644158112c803c016f4b089d5b189d3b6fc96805c2ed06e25709` | `[]` | `[]` |
| `mlab_ogbn_arxiv` | `wave_checks_wave1.json` | `a982879ca8773503e4b22c637fa0abe2c7583a14dd54e684e44eeac397895622` | `[]` | `[]` |
| `mlab_ogbn_arxiv` | `wave_checks_wave2.json` | `338a194dede9aa78e0b250013cea51264e037c854229af58207e914b8e48600a` | `[]` | `[]` |
| `mlgym_breakout_minatar` | `wave_checks_wave1.json` | `17f3f2f8dcc98aead16507c5916f624ad933354064ef175c5d912353e257f2aa` | `[]` | `[]` |
| `mlgym_breakout_minatar` | `wave_checks_wave2.json` | `14cb500ae3ee82af7f06afdfdd14ae507b3411df9de96320ef55f93cf0fb74f6` | `[]` | `[]` |
| `mlgym_cifar10` | `wave_checks_wave1.json` | `91f3103c3b7cf42db25d143f1422dd5e5272cd0bd81b78e499007dfbf2574a5f` | `[]` | `[]` |
| `mlgym_cifar10` | `wave_checks_wave2.json` | `710a98ee22ca2248f1f6fe0716966d09683a8368d83ccfc0c66004a2ef648e8e` | `[]` | `[]` |
| `mlgym_fmnist` | `wave_checks_wave1.json` | `2085928664a72ec8e2613aaaf4b27c8932c66cdc5855facea2cca5ab37c2f77c` | `[]` | `[]` |
| `mlgym_fmnist` | `wave_checks_wave2.json` | `f60c759832d3ffb0eb9c11e208351bab7c00ddf6c9b406d558ca08cd6be834b8` | `[]` | `[]` |
| `mlgym_houseprice` | `wave_checks_wave1.json` | `52f7721ad6a6cd8b502815f1bd6a02e4bd056210aa25cd14651e3e8862349018` | `[]` | `[]` |
| `mlgym_houseprice` | `wave_checks_wave2.json` | `8bf9350e53e9707d4d3426ddcbf411132b0ea217d8bc24a0247051f431f3575e` | `[]` | `[]` |


## Totals

| Item | Value |
|---|---|
| Sealed main nodes | 7 of 8 (`mlab_cifar10`, `mlab_imdb`, `mlab_ogbn_arxiv`, `mlgym_cifar10`, `mlgym_fmnist`, `mlgym_breakout_minatar`, `mlgym_houseprice`) |
| Sealed attempts | 29 (6 nodes × 4, plus `mlgym_breakout_minatar` × 5 with two `audits-wave2` chunks) |
| Attempt seal verification | 29 / 29 `sha256sum -c` PASS |
| `engine_rc` / `stop` | 29 / 29 rc 0, no STOP, no `stop_class` |
| K | 10 in every attempt |
| GPU time | 213,265.9 GPU-s = 59.241 GPU-h (13.94 % of 425 GPU-h) |
| Wave checks | 14 / 14 files `stops: []`, `warnings: []` |
| TASL-7 audit chunks | none registered in these seven nodes |

## Houseprice S13 disposition

`mlgym_houseprice` was sealed `2026-12-01T16:39:52Z` after `audits-wave2` chunk 0
(`seal sha256 2465bd38facac3a80d228aefd00a8dde87e57e2f2e5694598c20bb7e2c2713f1`,
`engine_rc 0`, `stop: null`) and `campaigns-wave2` (`seal sha256
439716fa6e2af8110731b84ead20df2f177661c6ae04fdd464e616a9963fc17f`, `engine_rc 0`,
`stop: null`). Both are covered by **R1-G5-S13-DISPOSITION option A**: the 28
completed main-note TASL-2 attempts, including houseprice `campaigns-wave2`, are
admitted with the disclosed `cpus-0-3.lock` / `cpus-4-7.lock` omission. Review record
`docs/r1/reports/g5_s13_locks_20261201/RECORD.md`, sha256
`4055562323ad23975e8eb5fbbc891ea5bc207cfd8aeb927430baa9c6281ba4a3`. The deviation
must appear in the final G.5 seal record and the paper's deviations table; subsequent
main-note TASL-2 jobs record the operator CPU-lease holder PIDs, addenda jobs the
job-holder PIDs.

## P11 C15 — what the assembly and release coverage need, and when they can run

The pre-run matrix (`37cc4014edce94650205cce3ab2bace72f34d06ae72ff9839202d47029d591cc`,
review `a6f8e66706e3ba0b9d232166b80fddc7c401c329bcb1eef461654da9ac02f30f`) covers the
pre-use checks only; it explicitly leaves assembly and release coverage pending.

**C15 assembly coverage** must run at the exact candidate assembly path and cover the
main run (Gaussian and Student-t nodes), `autoresearch_fixedtokens` (Gaussian),
addendum 1 `mlgym_titanic` (Gaussian) and addendum 2 `mlgym_metamaze` (Student-t) in
the primary set, plus both 1GC outputs (`gc7rc_etth1`, `gc7rc_forestcover`) as separate
siblings. It needs per-node bindings (node receipt, split, tail law and routing) and
an accepted review of the seal, split, law and routing checks on all **12** nodes.
It can run only after all 12 nodes are sealed and the tails amendment is frozen; it
uses an authorized synthetic or label-free rehearsal because the label path must not
be read before the release row.

**C15 release coverage** must cover the exact 12-node binding, the 10-node primary
train/dev release, integrity-only verification of the two 1GC siblings, and a refusal
to release test and evaluation data. It needs the frozen amendment, the verified
session receipts above, the release executable at `8af98215`, and an accepted review
of artifacts, inputs, digests and verdicts. It can run after assembly coverage and
the exact release-candidate bytes exist, and before the author signs the train/dev
row; if the signed condition cannot be met with a label-free rehearsal, the
coordinator takes an author disposition first.

**Status at this record.** 7 of 12 nodes are sealed (main 1–7). Node 8
(`autoresearch_fixedtokens`) is executing; addendum 1 has `audits-wave1` chunk 0
sealed (`engine_rc 0`, `stop: null`) but its remaining waves are not run; addenda 2–4
are unstarted. Assembly and release coverage therefore cannot run yet.

## Limits and what this record does not establish

- It does not admit, combine or open any label or evaluation value. It does not
  replace the signed release row, the tails amendment or the C15 checks.
- It does not cover node 8 or addenda 1–4; those remain `compute/20261202-01` work.
- The digests locate the records for the reviewed release package; the package still
  needs its own exact-byte assembly and tier-E review.

## Decided alone

- Verified seals in place rather than copying the sealed tree; used the existing
  `SHA256SUMS` files.
- Recorded `no TASL-7 chunk` for this set because the sealed records all name
  TASL-2; did not infer a chunk from an unsealed work directory.
- Treated `job_record.json` as the carrier of `engine_rc`/`stop` because
  `SEAL_RECEIPT.json` does not carry those fields.
