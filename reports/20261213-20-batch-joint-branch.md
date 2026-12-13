# local/20261213-20 · 批次两半合并，保持未启用

for: coordinator

本单是 -17 与 compute -16 的联合合入候选。基于主线 4bc6d8b2b 先合入 review-20261213-17-batch-generator-caps @ 0a190c878584e9ee85889a54f0b759b37a1de88b（含代码 c1627ddfb 和独立评审记录），再合入 compute-20261213-16-batch-accounting-fixes @ 537f87c6b35ddc7db5ee415e945d911f61833818。唯一冲突为 test_batch_integration.py 末尾两组测试。自主选择直接采用已复核联合树的完整文件，保留 Local 与 Compute 两组。批次测试 350 项通过。

Tier E 002da7f9c §9 的 4710b125b 树与 -17 记录的 f934da9d5c047fa8e098dd0a25facaea32efe7e9 相同。用本地同树合并 b630ede07 对照，r1/batch 子树均为 33b699499880a54c3dd4debf4b7409c647fc257e。所有批次测试与代码零差异。批次文件 git ls-tree 清单摘要 ef1fc8424bbb0bf302b1857019fcd4e5541f8edcb60a865e12bb85933170dc13。可在取回本单分支后核查

```bash
git ls-tree -r HEAD r1/batch r1/tests/ | grep -E 'r1/batch/|r1/tests/.*batch' | shasum -a 256
```

新主线包含 8 个与批次无关的测试目录差异，均保留主线原件，下列路径相对 r1/tests。

```text
M fixtures/d3c_fixed_smoke/SHA256SUMS
A fixtures/d3c_fixed_smoke/e1_record.json
A fixtures/d3c_smoke_note_d9adc780_signed.md
M test_d3_gate_output.py
A test_d3c_final_fixture_receipt.py
A test_d3c_smoke.py
A test_d3c_smoke_harness.py
A test_gate_attempt2_template.py
```

无 spec、启动提交、任务提交或调度启用。仅供协调员合入未启用代码。Ada C1–C4、I3 完整路径、证据使用条件和复审仍按 compute -18 处理。

独立 worker 复核 ACCEPTED，提交 57b0a8f0ead4697707b287938a1343bcfaae1890，检查了双亲、批次树、无关文件与未启用边界。

本单两端均有六个门禁夹具因已发布第 5 步而触发 FileExistsError，分别为 test_real_noise_refuses_before_any_source 的五种参数和 test_preflight_synthetic_tables_with_published_noise。原因是发布后防重读检查早于夹具期望的噪声检查。未改动门禁或绕过检查。建议另卡隔离测试的发布状态，保留真实防重读逻辑。

| 提交或文件 | Git SHA / SHA-256 |
|---|---|
| 4bc6d8b2b | 4bc6d8b2bf6f83c7c98fb9540c7ed768795b73e2 |
| local-20261213-20-batch-joint | 73c83a54b36ca546197cb1f7b94bdc2120fc3e70 |
| review-20261213-20-batch-joint | 57b0a8f0ead4697707b287938a1343bcfaae1890 |
| docs/r1/reports/batch_adapter_20261213/SCHEMA.md | 7155a24d8346d4dfecffe8d48a8b8bb480c652ca03522012766b1403de253201 |
| docs/r1/reports/batch_integration_20261213/README.md | 31e6f9caa83f98b3e6c207c6e47117a3a3115d522f9b9008928f6fce0a4ca931 |
| docs/r1/reports/batch_integration_20261213/e2e_integration.py | ebfec5a2c2af6ca230a14c1eae0dcbe0ca2c5f25fbdb1438fb88a716cd58e7e9 |
| docs/r1/reports/batch_integration_20261213/local-e2e-summary-r2.json | 2c418b006e49da712d8991bb7240fbb2858ddb804d94cac6af1e479cc98bc4a8 |
| docs/r1/reports/batch_integration_20261213/local-e2e-summary-r3.json | 0203a9b31060f25fdcbf81dacf98627640efa1c56336cd83085f76d951eb5d3a |
| docs/r1/reports/batch_integration_20261213/local-e2e-summary-r4.json | 3c31c587aeca0b7071109d9b87b3871d2ccc771039611478c2d19139b6a33ebd |
| docs/r1/reports/batch_integration_20261213/local-e2e-summary.json | dbdbf1cca34f18bc22f4d882bb0ffbc7b00aed34eba2a7b4975063cfcc6a3e28 |
| docs/r1/reports/batch_manifest_validator_20261213/README.md | 9ab77cdebad6e358714d5f66e5c985e360fbe15bdf1bf4dd82ce721e41a47196 |
| docs/r1/reports/batch_manifest_validator_20261213/SCHEMA_HANDSHAKE.md | 06c0453de5f6bd0b3113dcfc42b127deb1d365fdf4746c7b977c6dd3db379b59 |
| docs/r1/reviews/BATCH_GENERATOR_CAPS_WORKER_REVIEW_20261213.md | 38ee58335492cb646165536effcaba89b8ad07bb47636a62d42fe9edf1144a12 |
| r1/batch/adapter.py | d432b201f45b46a94e6a8d47424d75b574b2e7ee59923cc2b53aad567e0e1076 |
| r1/batch/charge.py | 6b99bed96d5e7d17f8a53f55700e420ab17d5b81744676e06af96d0f49f1e02b |
| r1/batch/gpu.py | e15165294fdb76d28964e2ab78275481c0647296a4a33658f049f4be2790908a |
| r1/batch/interop.py | 20fa95d2130e0258d894ba373123f779e5483bcee01179015fc2ad3cc478e5a0 |
| r1/batch/ledger.py | 2663d79674f1202870d28ef95db02f3a90fe9f97680f0b84002b3e77928153d3 |
| r1/batch/manifest.py | d97d909c5200d50bdde5d397bd9806a9cd048cb5f2a8aa2ecb688d3ad2ae1788 |
| r1/batch/monitor.py | 7aed0ebf96e5ccde7fbb6db013e55d23e0d270057221a8b2d1ec7992de80925b |
| r1/batch/policy.py | 48ca511f46e713f73f87c97e7aa3e8f4a98f7d2aacb45393d264abcc0e0cf3c1 |
| r1/batch/receipts.py | cd628016acaacc1169ebb0d70726a0c72c163fd7d63afe93b1c60754eb2f0142 |
| r1/batch/util.py | 2278a103f63c74cc73a5f98903c025d82da2f6dc4d32f7bf2db07c9a5b500a4e |
| r1/batch/wrapper.py | be479288d87564e64600806a08bdc404bd96dbfb1a34086e036438612ea77818 |
| r1/tests/test_batch_execution.py | 267d0027a25345a1a3ae57c45d45afdb4b217dfe12ea4ac6818586bdfebca1e9 |
| r1/tests/test_batch_gpu_accounting.py | 51c3c2f9f38e3d8ff14dbf37699f924e6f5a1bcf4ca96d07c2c16970db782b96 |
| r1/tests/test_batch_integration.py | 68f2464021523c028d7627b4e375f28cc7b70a3c00ccde37384ab813141057f9 |
| r1/tests/test_batch_monitor.py | ad9a8d8a1dcd7a0e408188e0c5d85310d437ca3dbf1623a2684262435c5e156d |
| docs/r1/reviews/BATCH_JOINT_WORKER_REVIEW_20261213.md | df593316495ce0178db950fd7433a52b0082df13eacfbff16c2aba64399b9780 |

使用 gate-prep-venv（Python 3.11.5、NumPy 2.4.4，无 LightGBM）及 harness9b，独立干净检出、独立 TMPDIR、单线程、无 CUDA。基线和候选均执行
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`。
保留既有环境和收集错误，比较 FAILED/ERROR 类型与节点 ID 的排序列表。

| 本地 .scratch/desk*.log | 结果 | 日志 SHA-256 |
|---|---|---|
| 20-base | 100 failed, 5941 passed, 182 skipped, 2 warnings, 28 errors in 1409.75s (0:23:29) | 8b70c65783de317014c77a8acc0feba33bb4182edefa4db6bdb6bb4643fea3e9 |
| 20-tip | 100 failed, 6029 passed, 182 skipped, 2 warnings, 28 errors in 1423.82s (0:23:43) | c489a0b8f62333faee52cd1beaf4a4b460cc37d14a89169d650da4e3a68960ca |

128 条失败和错误完全相同，新增 0，缺失 0。排序列表 SHA-256 2e0ca05f89922e46e999c31d14a77fa5779a2559c0bb0fe4d2fbdfb23e4f691d。
