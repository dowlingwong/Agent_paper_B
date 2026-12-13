# local/20261213-13 · 门禁第 5 步 T1 噪声与读取前检查

for: coordinator

- 已修复首次拒绝的原因。包装器直接接收表和收据路径，调用者不再提前构造来源或手填噪声。
- D28 覆盖 T0 的 7 个主节点和 WDBC。对 8 个 T1 节点逐一核对冻结汇总哈希，沿 ASSEMBLY 和 runs 哈希链按 D18、D6-σ B 计算。16 个节点全部通过有限正值检查。
- 在首次 builder_source 前检查发布状态、输出路径、双层划分、证明、收据、预测、提案、噪声、尾律、模式、A2 和 PRE-DUP。未改动 11 个签署文件。
- 聚焦测试 54 通过。全套基线和候选的 122 个失败及错误 ID 完全相同，新增 0，缺失 0。独立复审 ACCEPTED。
- 请送 Tier E 评审。作者已在 58d7ad3a5 补全授权，仍须协调员发布并重新发卡。未访问主机或分区，未执行门禁或重试。

| 项目 | 提交或 SHA-256 |
|---|---|
| 基线 | 99abe5f2c309c5a2f41f7604e8aff69c9e60ed0a |
| local-20261213-13-gate-t1-noise-fix | 829a709de32814d38f130f3f9c043ff763509cdc |
| review-20261213-13-gate-t1 | bfe663e45f3253601d6c5aa22b95007848904992 |
| r1/c3/d3_gate_output.py | f8ce6a4c11523c8cad8bb7143efe454fd3b4f8adf24d1a2580ce327866fe007d |
| r1/tests/test_d3_gate_output.py | ecdf343b295b07840d34b0f51f945ffa97a50febc254150ecafe621d9150cb7d |
| docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md | 3159500c5f9a7a3ac16487ef46664b1b8d2a99d158d123dbd665af418a961527 |
| docs/r1/reviews/GATE_T1_NOISE_WORKER_REVIEW_20261213.md | 220d364c279988358a3d393dc317d585bb364197e432233e08e0991b456e84cb |
| 合并噪声映射，包装器 _encode 序列化 | babce9cedbc836fc57479545766cde269adb2ac7ed26a5f3aeabe1be38d0d9b8 |
| 基线日志 | 2fda34be646cc3116c03df8fd9fa864b0c0589766da8b9100d79fb02d8b84651 |
| 候选日志 | 593357ea666f21392e7bc74a16b85461fc28bad5c1d4920e2ea569920a9ad1fd |
| 两端排序后的 FAILED/ERROR ID | 977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f |

本地 gate-prep-venv，harness9b，LightGBM 不在路径，单线程、独立 TMPDIR、串行运行
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`。
基线 5893 通过，候选 5905 通过，两者均 94 失败、179 跳过、28 错误、2 警告。
初次未配置 harness、随后未启用收集错误续跑的两份日志保留，不计入比较。最终日志在 local/.scratch/desk13-base3.log 与 desk13-tip.log。

初审 e2f1c415d 要求补足 B1、B2 和操作次序。修订后复现并拦截缺失分区、无有效开发提案、跨来源重复耗尽测试集及路径异常。自主决定复用 g5_noise.node_delta 和原始哈希链，保留 PRE-T1 缺失规则。新模板取代 -10 的 §3.3，先独占创建 attempt-02 记录，再建新检出，保留首次现场及已暂存的 G.5 副本。现场元数据和权限仍须执行方核验。任何拒绝即 STOP。C1 另按 473b203c6 和 compute/20261213-09 处理。
