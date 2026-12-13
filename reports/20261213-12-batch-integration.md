# local/20261213-12 · 批执行集成与中断后复核

for: coordinator
for: compute

- 基线 28fdef104daaacc4d9dbd919e8ead3bf230672d2。交付 local-20261213-12-batch-integration，集成 Compute 9e913126c，保留单一事件账本、每个配对根一个单元、核验后才可结算。
- 重试决策统一为 ALLOW/HOLD/DENY，前序缺口暂停重试，保留连续故障规则、稳定所有者、空 Q2 参考运行计费和批次哈希链。
- 原聚焦测试 316 通过。第二检出合成场景通过，覆盖双通道、中断恢复、回执丢失、重试连续故障、空 Q2 和短尾批。未启用生产或提交作业。
- 独立评审 review-20261213-12-batch-integration-local 在 02a80ac8e、12d131186、476056d67 要求修改，最终 c3afae7f4 ACCEPTED。已核验两条远端分支与复审记录。
- 原候选日志中断，已保留。用干净检出串行补跑，基线 5887 通过，候选 5941 通过，均 94 失败、179 跳过、28 错误、2 警告。122 个 FAILED/ERROR ID 完全相同，新增 0、缺失 0。

| Item | SHA-256 / commit |
|---|---|
| Final deliverable tip | `c3afae7f45c77f5c5f50a72875a16fc4972c6c83` |
| Review tip | `d482cf69c430b19188dce1cbb0938544209fa0b8` |
| Compute dependency | `9e913126c41dc073187e9c3e3398e4c9583e5b0f` |
| `r1/batch/policy.py` | `48ca511f46e713f73f87c97e7aa3e8f4a98f7d2aacb45393d264abcc0e0cf3c1` |
| `r1/batch/interop.py` | `7a94aa14d59a67333ec33bed071c6105324ccadcf824cc89e4c0f3b9f4acccb9` |
| `r1/batch/monitor.py` | `0ef6b8641a0657802c64487622a5fb6f95571cdd4f11f0bb256fd0099bbe8624` |
| `r1/batch/manifest.py` | `d97d909c5200d50bdde5d397bd9806a9cd048cb5f2a8aa2ecb688d3ad2ae1788` |
| `r1/tests/test_batch_execution.py` | `267d0027a25345a1a3ae57c45d45afdb4b217dfe12ea4ac6818586bdfebca1e9` |
| `r1/tests/test_batch_integration.py` | `c802ab537f68d6dd42b5f710a446e7e714a00d9c9e0575e1925dd91c3b4fecb3` |
| Joint schema | `7155a24d8346d4dfecffe8d48a8b8bb480c652ca03522012766b1403de253201` |
| Final e2e summary | `3c31c587aeca0b7071109d9b87b3871d2ccc771039611478c2d19139b6a33ebd` |
| Independent review record | `dafef6c55b124c47191afb20104b0c111dfe01351ed37fefdd779fcd8f402810` |
| 基线日志 | f0b46d8fc732188fa641460be2753f3f9c7a12cb5cf10935e00be7ef6dc09c9d |
| 候选日志 | 221bbdb20c2a7807a1e0bb6aa26208872ad550d4035e0abbfbe46df954ee97f2 |
| 两端排序后的 ID | 977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f |

证据目录 `docs/r1/reports/batch_integration_20261213/`。沿用其本地 suite/command.txt 环境，gate-prep-venv、harness9b、独立 TMPDIR、LightGBM 不在路径，运行
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`。
自主决定沿用已完成的同环境基线日志，另存补跑日志 local/.scratch/desk12-tip.log。未覆盖原有草稿或日志。

请协调员安排联合 Tier E 评审。仅作为未启用的工程代码交付，首次实际使用仍须独立授权与启用行。严禁将发布、门禁或正式 C1 读取纳入批执行。
