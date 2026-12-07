# P.4 phase-2 / A5 — exports, tree seal and errata before the arms freeze

**Task ID.** `compute/20261207-06` (P.4 phase 2 exports and seals; Paper B mainline).
**Worker base.** `origin/main` `ef70aa72676a5abd667b4401317fc4fabdf00694` (merges the P.4 record
set + review `ef70aa72`); queue `origin/coord/coordinator` `906533929` (this card).
**Branch.** `compute-20261207-06-p4-exports`.
**Scope.** Items 1–4 of the card: export the selection/calibration bytes and fold build
receipts, add the tree-level seal manifest, record the four errata, retire the broad
`attempt-02` rule in the live driver, and give one consolidated stage cost line. Item 5 (the
72-cell learning readout) is a **later record on this same task**: the learning stage was
still running when this record was sealed (`run/learning.status = START 18:33:40Z`; 35/72
cells complete at 19:17Z). No learning value is reported here.

## Result (five lines)

- **Exports complete and hash-matched:** 10 `selection.json`, 22 calibrated `complete.json` +
  22 `temperature.json`, and 20 `run/build-*.json` receipts (74 exported files, manifest
  `9b71659a…`; the follow-up adds the 20 launcher-written `build-receipt.json` bytes and
  `drivers/scope-test.out`). The 10 selection hashes and all 22 calibrated `complete.json` hashes equal the
  published `GRID_FINAL.md` / `captures/calibrations.txt` values.
- **Engineering recheck PASS:** `primary_kev`, `best_by_arm` and every selected rate recomputed
  from the exported bytes; all 22 calibration bindings re-derived; every selected
  `data_sha256` matched to its fold build receipt. Verdict `PASS` (`RECHECK.json`).
- **Tree seal complete:** 8,851 files, 142,756,273,890 bytes (403 grid attempt dirs = 396
  sealed cells + 7 preserved STOP-era trees, 10 selections, 20 run/build receipts); manifest sha256
  `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3`; 20 random entries
  verified with `sha256sum -c` from the run root. The raw flat-format manifest sha is
  `1b6a28b7…` (see §3 for the separator repair).
- **Errata recorded:** SIGCONT released the hold at ~`13:18:45Z`; `R1-P4-PHASE2-RETRY-A` is at
  `13:09:31Z` (not 14:00Z); the 387 first attempts rest on `R1-P4-PHASE2-A5-LAUNCH`; the first
  learning STOP also had `run/gen_learning.py` missing; the broad `attempt-02` rule is retired
  in the installed live driver (`1fcacbe7…`) and the scoped rule accepts exactly the seven
  ratified cells.
- **Cost to date:** 82.824946 step / **≤117.778609 held device-h** against the 255 threshold,
  leaving the learning cells still open. No STOP; no label or test value read.

## 1. Exported selection bytes (10)

The `selection.json` files contain aggregate dev skills (`mean_seed_scores`, `score`), rates,
seed/attempt identity and SHA-256 hashes only; there is no proposal-level value and no label.
Each hash equals the value in `GRID_FINAL.md`.

| sha256 | path (from the record root) |
|---|---|
| `4fa03146c2a7f87808888615e64bc100549b0bd2c2226687ae47cb4956d342ce` | `selection/full/selection.json` |
| `2ef281015624e15f3f5ce75902a76667069d17498d494ac4df455a87d8d31970` | `selection/node-digits_mlp/selection.json` |
| `f16f8c21606aabb9660550a8ff906ccd95c56ad77edc926d9da7d4daac584b45` | `selection/node-openml_breast_w/selection.json` |
| `877561fa85657e93973a6b2aea62e40f2a843226629f3fdc07c28a28522a2a9f` | `selection/node-openml_climate/selection.json` |
| `51a26c4c7210db6d078b1324a6215d8d522e0ccb2d05dba6abb370aebf830778` | `selection/node-openml_credit_approval/selection.json` |
| `dca8d4da73cdc3a9e455b73b7584dd05b5f1d74f71c5038fba9f2ee42a539990` | `selection/node-openml_ionosphere/selection.json` |
| `4ad1736256666269c810c2c50b1e417b32806937f6bfd0ac200040f64c0c0e2e` | `selection/node-openml_sonar/selection.json` |
| `f6b00c6abbe29a98450b6ea31d211cd4e4b2f9ff164677034fd7a6fedbba75a7` | `selection/node-tabular_mlp/selection.json` |
| `457f551a145e6fdf1acc21144ba4e4a636793ab65d344613aede72654863096f` | `selection/suite-MLAgentBench/selection.json` |
| `c0918e2861408c86fac185a28ced5adb9072fc41fa52d238426bb3969165c98a` | `selection/suite-MLGym/selection.json` |

Recomputed selected rates (`RECHECK.json`; `name @ lr`):

| Fold | `best_by_arm` entries and rates |
|---|---|
| `full` | `kev-0.8b/pooled` @ 1e-05<br>`kev-4b/pooled` @ 0.0001<br>`qwen3.5-0.8b-base/sweep2_only` @ 0.0001<br>`qwen3.5-4b-base/pooled` @ 0.0001 |
| `node:digits_mlp` | `kev-0.8b/sweep2_only` @ 1e-05<br>`kev-4b/sweep2_only` @ 3e-05 |
| `node:openml_breast_w` | `kev-0.8b/sweep2_only` @ 3e-05<br>`kev-4b/pooled` @ 0.0001 |
| `node:openml_climate` | `kev-0.8b/pooled` @ 3e-05<br>`kev-4b/pooled` @ 3e-05 |
| `node:openml_credit_approval` | `kev-0.8b/sweep2_only` @ 3e-05<br>`kev-4b/sweep2_only` @ 0.0001 |
| `node:openml_ionosphere` | `kev-0.8b/pooled` @ 0.0001<br>`kev-4b/sweep2_only` @ 0.0001 |
| `node:openml_sonar` | `kev-0.8b/pooled` @ 0.0001<br>`kev-4b/sweep2_only` @ 0.0001 |
| `node:tabular_mlp` | `kev-0.8b/pooled` @ 0.0001<br>`kev-4b/pooled` @ 3e-05 |
| `suite:MLAgentBench` | `kev-0.8b/pooled` @ 1e-05<br>`kev-4b/pooled` @ 3e-05 |
| `suite:MLGym` | `kev-0.8b/pooled` @ 0.0001<br>`kev-4b/pooled` @ 0.0001 |

`primary_kev` recomputed: `full` = `kev-4b/pooled`; `node:digits_mlp` = `kev-4b/sweep2_only`;
`node:openml_breast_w` = `kev-0.8b/sweep2_only`; `node:openml_climate` = `kev-4b/pooled`;
`node:openml_credit_approval` = `kev-4b/sweep2_only`; `node:openml_ionosphere` =
`kev-4b/sweep2_only`; `node:openml_sonar` = `kev-0.8b/pooled`; `node:tabular_mlp` =
`kev-4b/pooled`; `suite:MLAgentBench` = `kev-4b/pooled`; `suite:MLGym` = `kev-4b/pooled`.

## 2. Calibrated outputs (22) and build receipts (20 run/build + 20 launcher)

Each calibrated output is `complete.json` + `temperature.json` (the temperature scalar, its
`fit_rows` and the source/checkpoint/data hashes — aggregate metadata only). Every
`complete.json` hash equals `captures/calibrations.txt`; every `temperature.json` matches its
`complete.temperature_sha256`.

| path (from the record root) | `complete.json` sha256 |
|---|---|
| `calibration/full/pooled/kev-0.8b-lr1e-05-s0/attempt-01/calibrated/complete.json` | `4b16a536b4b9064ff8a274f512ca877b645b74f6437f1da95f21a12d4d5ffa8a` |
| `calibration/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/complete.json` | `02f12930eca3d91db2d33bb86ff863f6264c7f53089aaef87b80e36eb08e5e21` |
| `calibration/full/pooled/qwen3.5-4b-base-lr0.0001-s0/attempt-01/calibrated/complete.json` | `c2b6603390ad45446906dd82566f5e4b29fa21af4fc2f413e0e3a69882d23e95` |
| `calibration/full/sweep2_only/qwen3.5-0.8b-base-lr0.0001-s0/attempt-01/calibrated/complete.json` | `9597a3fb0b9f548bc8d690fa4f276b2cc7fe80d4505f0d530775112f7d714c56` |
| `calibration/node-digits_mlp/sweep2_only/kev-0.8b-lr1e-05-s0/attempt-01/calibrated/complete.json` | `ebffd7c365fa29ba4495596bb988fc02b478f109faab5dc7ae4316240c1a9246` |
| `calibration/node-digits_mlp/sweep2_only/kev-4b-lr3e-05-s0/attempt-01/calibrated/complete.json` | `8af712627f669c32e55cc1e74cfa3b1d4face2618f180c06a5b71855af1738b0` |
| `calibration/node-openml_breast_w/pooled/kev-4b-lr0.0001-s0/attempt-01/calibrated/complete.json` | `9669a9bc38347b4cdcf3aa7fb544444547c121fa52746e2c2abf469223277b9a` |
| `calibration/node-openml_breast_w/sweep2_only/kev-0.8b-lr3e-05-s0/attempt-01/calibrated/complete.json` | `a4c1c1f05ce7385652a52a8345adcfe6dd7b08e88d5ea3f64fc611d8497becec` |
| `calibration/node-openml_climate/pooled/kev-0.8b-lr3e-05-s0/attempt-01/calibrated/complete.json` | `2ce08b6db317504b8352bdf33e79880897a05f956da059d3feb5f9eaa80a5069` |
| `calibration/node-openml_climate/pooled/kev-4b-lr3e-05-s0/attempt-01/calibrated/complete.json` | `0ba4e7fa7d79217aa2a1145f05571ceb7b5076f52068810c9776dc0f292216cf` |
| `calibration/node-openml_credit_approval/sweep2_only/kev-0.8b-lr3e-05-s0/attempt-01/calibrated/complete.json` | `3a6facdca86d998f5a9e24a7c315697717b908f96017633e32e800a6847c5af7` |
| `calibration/node-openml_credit_approval/sweep2_only/kev-4b-lr0.0001-s0/attempt-01/calibrated/complete.json` | `4f8370ddb887275f83d18d9512203a047efad3d361edce1cb1862b228e61d829` |
| `calibration/node-openml_ionosphere/pooled/kev-0.8b-lr0.0001-s0/attempt-01/calibrated/complete.json` | `87dc73128302d905f8acf97c3864d6680e61b1f4f4b7932965a69fdecb8fe0a0` |
| `calibration/node-openml_ionosphere/sweep2_only/kev-4b-lr0.0001-s0/attempt-01/calibrated/complete.json` | `5119db2a5675e3b9818937b079de5769f90cbef496de6d6eb4ae34913e3a845b` |
| `calibration/node-openml_sonar/pooled/kev-0.8b-lr0.0001-s0/attempt-01/calibrated/complete.json` | `9d067280409ba0d0dc547cb4eddd9abdbe372117704597eaa2a6dd89f89831c2` |
| `calibration/node-openml_sonar/sweep2_only/kev-4b-lr0.0001-s0/attempt-01/calibrated/complete.json` | `57fd0c11e3c0e2e532bc2821720953e41a4d57cf121ebfb9926047ac5d2c8d3a` |
| `calibration/node-tabular_mlp/pooled/kev-0.8b-lr0.0001-s0/attempt-01/calibrated/complete.json` | `6b9b6b3a7b2326b85c4cd95898c1e130c424139d9a85eabfc8e2db0e2d2b5d56` |
| `calibration/node-tabular_mlp/pooled/kev-4b-lr3e-05-s0/attempt-01/calibrated/complete.json` | `28c68917dca441f296a3c28ac453fc5f69a28459560f8cc1e10fbcaec15c66b3` |
| `calibration/suite-MLAgentBench/pooled/kev-0.8b-lr1e-05-s0/attempt-01/calibrated/complete.json` | `a916d62918754ef3ca3fce00b5de8ec6095402ee364d44fd296aebc13575604e` |
| `calibration/suite-MLAgentBench/pooled/kev-4b-lr3e-05-s0/attempt-01/calibrated/complete.json` | `6c5c29e27aa005d3f8004bff0fb1045c28cf23b505f9bcfffbb578ab736fa5bc` |
| `calibration/suite-MLGym/pooled/kev-0.8b-lr0.0001-s0/attempt-01/calibrated/complete.json` | `a9dea8147d7109b86e70c7b3cf68fd27bc2259fbcaa90dda6e64ee561f176017` |
| `calibration/suite-MLGym/pooled/kev-4b-lr0.0001-s0/attempt-01/calibrated/complete.json` | `09bdd364b27d0417b4b23e225608ba7e678edf03f619a489ab9aad4585d550e1` |

Build receipts (2 full + 18 folds). `manifest_sha256` is the data manifest selected candidates
bind as `data_sha256`; `predup` is the receipt's pre-dedup primary hash. Counts are train/val.

| path (from the record root) | sha256 | `manifest_sha256` | `predup_primary_sha256` | train/val |
|---|---|---|---|---|
| `build/run/build-full-pooled.json` | `2a83eb3031e141ebf4719df328ffe8a9cc0948a0532222049a603e87866b86ab` | `9e6dd3c1e013bee7b78187a4949ad0fa609104b5ae9114d36d5ffac4188b1e55` | `fdd8e96ecb6e37b0d6ce4ae8696ae604f17f6e7923a3617c587518ccc7282e0b` | 1904 / 371 |
| `build/run/build-full-sweep2_only.json` | `1c92f36869ebfcd5060ee5f9ec7dd4f42011c58230ca811669e717c13d59e84c` | `a51d7ad4749c4fdc1a3f96c8a5375a487e9adce9f2b4111176bb55ecf776834c` | `fdd8e96ecb6e37b0d6ce4ae8696ae604f17f6e7923a3617c587518ccc7282e0b` | 1311 / 371 |
| `build/run/build-node-digits_mlp-pooled.json` | `f320f5c048bd787fa57e828c050a7933ee47edb245574bcb882050d74e9e1c48` | `686ad27ebe93ebb86bd1325c27bf4cef266d45a766b690d3e5ce1f935d5aaf4a` | `38d27e34153327337a89bfa29b45a810f0b8a8ffdbab5058b819f02ba6910060` | 1695 / 352 |
| `build/run/build-node-digits_mlp-sweep2_only.json` | `043c30c95e1131ce7f29e64c4de81de5225db61874d937e8209984f9852dc44c` | `3a84a09f5c0a107e71191d2583590bfc8dc4921eddf6f6a01162df850e01d215` | `38d27e34153327337a89bfa29b45a810f0b8a8ffdbab5058b819f02ba6910060` | 1188 / 352 |
| `build/run/build-node-openml_breast_w-pooled.json` | `cb83ace8189d30533ec7300c7b66830981e8cfcf120f32a2c13bdb8bb6849d41` | `e1ba8c469dd8fee6343a3dc6a60912461951d977335de1847ca75fcbf9a1eb17` | `f70c57c4725c795ae404a44cd66ab8f23f930b4d9a35a5730834df668ff9fb49` | 1732 / 355 |
| `build/run/build-node-openml_breast_w-sweep2_only.json` | `34578581786feef478603674decda2b402375420eecf1f8891878341daa51157` | `2cb6ee44ae4f37b3b67a41c1c0f6e108434a91f101ad27859c823ecb77f48658` | `f70c57c4725c795ae404a44cd66ab8f23f930b4d9a35a5730834df668ff9fb49` | 1216 / 355 |
| `build/run/build-node-openml_climate-pooled.json` | `8bae05b41ef18dee48e0b70c3e2bf7973603021ca8a3cbee82a413ebf8dea58e` | `2808c3ccaac730f64a7a7faffea41050e5f78d0a7d8da26632096edc759ed6e9` | `4c2d68b6a73b42c9dd5072e7bdacc402ba42336b50f7a31640ce4c9055fc71d4` | 1752 / 342 |
| `build/run/build-node-openml_climate-sweep2_only.json` | `f141a77c0422585a3af02997d1b84db4e32a4003498ee74a10a78efee1bbb5fc` | `a3b1cfc218fb382d17c2d223eaed463f2bc4e3fc7499225df7fda0dded784cd6` | `4c2d68b6a73b42c9dd5072e7bdacc402ba42336b50f7a31640ce4c9055fc71d4` | 1216 / 342 |
| `build/run/build-node-openml_credit_approval-pooled.json` | `3ba7158d66ca7e85cadcd7c456ca94c20662f5a421a0ddc4c15b61d3e81f945c` | `3c911c54f863871858e154b03d4b6f04c94d4ed28b9fc9aa07ee699367e48a36` | `03c7cb70cfdc563a3ccf1057c2d809428d36d3807b0d410cd77b7b2501700923` | 1744 / 342 |
| `build/run/build-node-openml_credit_approval-sweep2_only.json` | `772b419d167e9428b08fb2a0c98596577b9575dcb2d766948c8ce2a241c158c3` | `2b84035880fa4a5e9dafc1d0d16b31ac520b4cbfcc5ba91f627e0599af319684` | `03c7cb70cfdc563a3ccf1057c2d809428d36d3807b0d410cd77b7b2501700923` | 1206 / 342 |
| `build/run/build-node-openml_ionosphere-pooled.json` | `2efb02642cc0a83853aa96db0250530026751534f58087c63f5ec9a34ed3200f` | `a19572e2e5bb594103577447f78313935017fd8c7726dde3457568e6d74e1cf8` | `49a68586a0040eac2ed5f6bf7ff98802c254addfcfb81142168e2c635f88433a` | 1743 / 348 |
| `build/run/build-node-openml_ionosphere-sweep2_only.json` | `e4cdf57fe521ca19981814491cdfbf0a595636695359c10515b126d333e042c6` | `9f8fc2a37e8563761ed932d34efbe09ec156a90253403f58bfc0aaa96e5d99fd` | `49a68586a0040eac2ed5f6bf7ff98802c254addfcfb81142168e2c635f88433a` | 1208 / 348 |
| `build/run/build-node-openml_sonar-pooled.json` | `2b6e722005acaeef4034f98ad54ff7f2284cf2e1940dca2367c246127f0d15b1` | `9d9c7fb48873d23ca3f268f382178970df808e1cdd441112a09ad7a7d13c0097` | `7fbc30e38c02d530ee927ed5f247610c8ddfa284e2220dcf54198bd0dc10d5ea` | 1714 / 344 |
| `build/run/build-node-openml_sonar-sweep2_only.json` | `c8b0e0bcd655c199ea3f3c188a39e08234dfaf217048c84741749b9d423a4264` | `0fca24489218f87385c16c3dbbcb517e3fa373ee301795b343a0285352e48121` | `7fbc30e38c02d530ee927ed5f247610c8ddfa284e2220dcf54198bd0dc10d5ea` | 1207 / 344 |
| `build/run/build-node-tabular_mlp-pooled.json` | `0d8be999654fd54a1a503cce6b6e708017b7495c7dd51a7e382dfd0aeb940c16` | `0dc8007f42b51ae9c351aa8bc9ccf07da3b9ea620dac10604abbb08d672a9442` | `8da4a71b1776aefccfacf71c04fa7eac2d17f09f911d33b5dbdb1d5c4965a901` | 1684 / 333 |
| `build/run/build-node-tabular_mlp-sweep2_only.json` | `c3460be0fe6ee07cf0cdda950eff04c893c6fa38d08701636c1c66677113e3ce` | `a1e27df2c8b01e95af140e8153b8fddaa54d77207f225ad0916254ff834b1216` | `8da4a71b1776aefccfacf71c04fa7eac2d17f09f911d33b5dbdb1d5c4965a901` | 1179 / 333 |
| `build/run/build-suite-MLAgentBench-pooled.json` | `af5d39f58d37a43718093c8ed4827a923945e371bdf27083e816557d5923453e` | `0d3d0a4c0b00f90600a48c04b5ccf83490a86caa20cc29e7aa7818c836333245` | `95f5a8248552e54006ee44e858fe4b5c42f1a45652545a50f32165154258a0c0` | 1748 / 313 |
| `build/run/build-suite-MLAgentBench-sweep2_only.json` | `a89c6f5d5115752ad67eca355a7bbc7eb69f0518258a014491479d1a38201899` | `95f7adfe3750af94a378e3c110b4e16646d34c835b704c5b26a26e0ef6c351ea` | `95f5a8248552e54006ee44e858fe4b5c42f1a45652545a50f32165154258a0c0` | 1155 / 313 |
| `build/run/build-suite-MLGym-pooled.json` | `b4821d7c02958336c5cb996a102861afa5d6ebfb1c8ef7a05335d3137c429083` | `fd42d936be6f5cf33760672a4726aafbedf1486c97c7f0ce783e296439ba98b2` | `336ef6dbf05517dd36d1ed56685114c79371db72492b6e197917c35dbd6783a7` | 1599 / 263 |
| `build/run/build-suite-MLGym-sweep2_only.json` | `6f61fb8c3b942934e410eb195b71e527cdcaf4e4dcec2b78a5dcb57c319b6520` | `92db242dcdb239ce3838852058952d8edfba4ac278871c9fadfa666af44badac` | `336ef6dbf05517dd36d1ed56685114c79371db72492b6e197917c35dbd6783a7` | 1006 / 263 |

## 3. Tree-level seal manifest

Created in detached tmux `p4p2-treeseal-20261207` (pane `632232`) at
`2026-12-07T19:13:19Z`, elapsed 320 s, `EXIT=0`; script
`tree_seal_20261207.sh` sha256 `8bdb68f4…`.

| Item | Value |
|---|---|
| Scope | all files under the 403 grid attempt dirs (396 sealed cells + the 7 preserved STOP-era `attempt-01` trees), the 10 `selection.json`, the 20 `run/build-*.json` receipts |
| Entries / bytes | **8,851** / **142,756,273,890** |
| `SEAL_MANIFEST.sha256` sha256 | **`e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3`** |
| Flat-format raw sha | `1b6a28b7eba925e3d93a73887f7a21efb42b5f870912a6c4dd6f6a38be844043` |
| Paths | relative to the run root; 8,851 unique, no duplicates |
| Spot check | 20 random entries `sha256sum -c` from the run root: 20/20 OK |
| Counts | 403 attempt dirs; 396 sealed cells; **7** preserved trees without `complete.json`; 22 calibrated `complete.json`; 10 selections; 20 `run/build-*.json` receipts (the 20 launcher `build-receipt.json` are exported under `build/launcher/` in the follow-up) |
| Excluded | learning-curve cells (`*-n<rows>`, 30 attempt dirs at seal time) — sealed separately in the learning readout; build-data dirs, launch and assets trees are outside the seal |

**Format repair (disclosed).** The first `sha256sum` pipeline stripped the two-space separator,
leaving `hashpath`. `SEAL_MANIFEST.flat` keeps those raw bytes (sha `1b6a28b7…`);
`SEAL_MANIFEST.sha256` is the same 8,851 hash/path pairs with the standard two-space separator
inserted. The file hashes are unchanged and 20 random entries verify. The manifest is valid
input for `sha256sum -c` when run from `/data1/zli538/paperb_p4_phase2_20261206`.

## 4. Errata to the merged record set

1. **Hold release recorded.** The coordinator's `compute-20261207-04` round released the
   `SIGSTOP` on `run-grid.sh` pid `2772800` after the author's ratification. The compute report
   `20261207-65` records the identity check and the confirming `ps` at **`2026-12-07T13:18:45Z`**
   (state `S+`, same pid/PPID; no duplicate driver). `select` then started at `18:16:37Z` only
   because the parent's `wait` returned when the last worker exited; nothing used the seven
   retried cells before the ratification.
2. **RETRY-A time corrected.** `R1-P4-PHASE2-RETRY-A` was committed and merged at
   `b9a8c612` with commit time `2026-12-07T14:09:31+01:00` = **`13:09:31Z`**. `GRID_FINAL.md`
   says `14:00Z`; that is the coordinator's local round label, not the row time.
3. **Relaunch basis corrected.** The 387 never-attempted first attempts launched in the same
   relaunch while the card still said BLOCKED rest on `R1-P4-PHASE2-A5-LAUNCH` and the merged
   driver fix (`b487eccc`); they are not part of RETRY-A, which names only the seven
   `attempt-02` retries. The relaunch record's basis line now points here.
4. **Missing `run/gen_learning.py` disclosed.** `captures/state.txt` (18:28:46Z) shows
   `run/gen_learning.py` absent. The first `run-learning.sh` invokes `"$RUN/gen_learning.py"`,
   so had the selection precheck passed the stage would have stopped again at `gen_learning`,
   still with 0 fits. Both STOP scenes remain preserved and are infrastructure-only.
5. **Broad `attempt-02` rule retired.** The live `run-grid.sh` on Ada was replaced at
   `2026-12-07T19:16:28Z`: old `c1899933…`, new `1fcacbe7…`, old kept as
   `run-grid.sh.pre-scope-20261207`. The scoped rule accepts exactly the seven
   `full/pooled/kev-4b` retried rate/seed cells and stops closed on any other cell with a
   non-sealed `attempt-01`. `bash -n` PASS; the scope test over all 417 grid job tuples accepts
   7 and rejects 410 (including `full/pooled/kev-4b` lr0.0001 s2, which is not ratified). No
   signed file, spec, note, caller, preflight or cell changed.

## 5. Consolidated stage cost

| Stage | Step GPU-h | Held device-h | Basis |
|---|---:|---:|---|
| Grid, 396 sealed cells | 82.693946 | 116.968017 | `grid-summary.json` / review |
| Seven stopped `attempt-01` leases | 0 | 0.000806 | relaunch receipts |
| Grid-fix smoke (off-roster) | 0.131 | 0.209686 | grid-fix record |
| STOP/driver diagnostics (6 Dec) | 0 | 0.000100 + ≤0.60 | `diag-out` receipt; `diag-out2` has no end receipt (start `00:10:21Z`, next recorded host-pool use the `00:45Z` smoke), so 0.60 is an upper bound |
| Two learning STOPs (18:21Z, 18:32Z) | 0 | 0 | no fit started |
| Learning stage, 72 cells | pending | pending | later record on this task |
| **Total to date (without learning)** | **82.824946** | **≤117.778609** | vs the 255 GPU-h reporting threshold |

The learning stage adds its own exact `step_gpu_hours` and `held_device_hours` from the 72
`complete.json`/lease receipts in the follow-up record.

## 6. Checks and manifests

- `EXPORTS.sha256` sha256 `9b71659af04bf9107f164fed31b10cab0d76168d81fb155225a6f6e95ae0db52`;
  74 files (10 + 44 + 20), `STAGED_UTC.txt` `2026-12-07T19:13:52Z`; the follow-up expands `EXPORTS.sha256` to 94 entries (adding the 20 launcher `build-receipt.json`).
- `recheck_exports.py` (committed) recomputes the selection choice from the exported candidates
  with `arms_freeze.choose` semantics (tie 1e-9 to `sweep2_only`, then smaller base), checks each
  candidate's `score` is its maximum seed mean, re-derives each calibration's selection,
  checkpoint, tree, source-prediction and data bindings, and matches each selected `data_sha256`
  to a build receipt's `manifest_sha256`. `RECHECK.json` verdict **PASS** (0 failures).
- The independent recheck is still the coordinator's to route: this is an engineering self-check
  of the exported bytes, not the independent review.
- No test suite was run: this record changes only `docs/` and the Ada host driver; no `r1/`
  code, signed file, spec, note or caller changed.
- `MANIFEST.sha256` in this directory lists every committed record file except itself.

## 7. Review verdict

**No independent review yet.** The coordinator should route one review of this record with the
grid record set (`ef70aa72`), the export bytes and the tree-seal manifest. The card's
"Then the independent recheck" is that review; Local prepares the `trackp_p4_arm_pin/` entries
afterwards.

## 8. What happens next

1. Independent recheck of the 10 selections, 22 calibrations and 20 build receipts; then Local's
   reviewed `trackp_p4_arm_pin/` entries.
2. The learning readout at `run/learning.status = DONE` (72/72 cells) on a follow-up record of
   this task: cells, attempts, stops, paired per-point aggregate `rps_skill`, missing cells,
   exact step/held hours, learning-cell tree seal.
3. Nothing here opens the test/evaluation release or the D.3b launch; each still needs its own
   authorization.

## 9. Decided alone

Treated the two export classes as aggregate-dev metadata only and excluded proposal-level and
label values; sealed the private tree with a relative-path manifest and disclosed the separator
repair; recorded the hold release from the compute report and corrected the two record times;
retired the broad retry rule with a fail-closed scope and tested it against every grid tuple;
kept the learning readout open rather than reporting partial cells. No signed binding, budget,
cap, seed or host rule changed.

## 10. Follow-up on the independent recheck minors (7 Dec 2026)

The recheck `P4_PHASE2_EXPORTS_RECHECK_20261207.md` (ACCEPTED WITH MINORS @ `9469229f`) left
four record-only minors. This follow-up closes them in one commit; no cell, calibration,
selection, sealed tree, signed file, spec, note, caller or preflight was rerun or changed.

1. **MINOR-A — ignored evidence committed.** The four files existed in the record manifests but
   had been silently skipped by `.gitignore`:
   - `../p4_learning_fix_20261207/captures/smoke.out` — sha256 `dd91e1ba…`, equal to its entry
     in that record's `MANIFEST.sha256`;
   - `../p4_learning_fix_20261207/captures/run.learning-stop-20261207/learning.log` — sha256
     `69aff608…`;
   - `../p4_learning_fix_20261207/captures/run.learning-stop-attempt2-20261207/learning.log` —
     sha256 `19b1b5b7…`;
   - `drivers/scope-test.out` — sha256 `16291b51…`.
   The two inner STOP directories also gain `MANIFEST.relpaths.sha256`, a relative-path copy of
   the same five entries (learning.log, learning.status, learning-failures.txt,
   LEARNING_GLOBAL_STOP, run-learning.sh); each verifies with `sha256sum -c` from its own
   directory. The absolute-path `MANIFEST.sha256` in each STOP directory is unchanged.
2. **MINOR-B — erratum pointer added.** `p4_phase2_relaunch_20261207/PREP.md` now carries a
   blockquote stating that the quoted `AUTHOR.md` line was a proposed reply, and points to §4
   item 3 here and to the coordinator correction / `R1-P4-PHASE2-RETRY-A` (`b9a8c612`).
3. **MINOR-C — launcher build receipts exported.** The 20 launcher-written
   `build-receipt.json` files are exported under `build/launcher/<fold>/<variant>/build-receipt.json`.
   Each one's `manifest_sha256` and `predup_primary_sha256` equal the corresponding
   `build/run/build-<fold>-<variant>.json` value; all 20 pairs were checked (20/20 OK). They
   carry the launch binding (`project_signed_launch_commit` `4b79adc3…`, spec `184cf414…`) and
   aggregate counts only; no proposal-level or label value is added. `EXPORTS.sha256` grows from
   74 to 94 entries.
4. **MINOR-D — seal repair made reproducible.** `seal/SEAL_MANIFEST.flat` is committed
   (sha256 `1b6a28b7…`). `seal/repair_seal_manifest.sh` derives the standard two-space
   `seal/SEAL_MANIFEST.sha256` from it and refuses unless the result hashes to `e702c1a2…`; it
   was run here and produced the identical file. `seal/README.md` explains the `SEAL_META.json`
   edit: the derived counts, the format note and the scope/exclusion fields were added by the
   operator after the seal run, while the three artifact hashes and the generated seal inputs
   were unchanged.

`EXPORTS.sha256`, `MANIFEST.sha256` and their `.sha256` companions are regenerated in this
commit; the record manifest now lists every committed file except itself.
