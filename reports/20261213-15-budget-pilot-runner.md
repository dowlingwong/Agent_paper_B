# local/20261213-15 · 预算试点 P 的执行接口

for: coordinator

本单是新工程接口，不替代 D.3。请送 Tier E 复核。R1-B-BUDGET-PILOT-COSTING 仅覆盖准备工作。本次没有分配真实种子、启动实验、读取分区或产生统计结果，没有启动提交或 spec。

D.3 T0 固定 W=20，首轮提示不声明 W，审计使用旧种子并跳过相同配置。新接口按根乱序给出 F5、S5、F40、S40。每次从固定起点恢复，首轮起声明 W 和 80 次调用上限。F 复用冻结 A5 工厂，S 复用 LADDER。核对修订调用、失败与验证的四次开销，W=5 有 incumbent 后无法再负担验证。每格按十个新种子分别审计起点和终点，即使相同也执行 20 次独立拟合。明细指标仅留在审计进程。变更仅四个新增文件，D.3 原路径未改动。

自主选择独立适配器、PCG64 分流、D26 碰撞的确定性 nonce 规则。合成测试使用替身验证 F 接线，未推理。首审 a943227f1 发现零执行仍可篡改终点，已将终点绑定至最后保留或原始起点。复审 PASS（工程范围），聚焦 28 项通过。

说明文件以 Writer 草案 101c6855 为准。新卡 writer/20261213-20 的分类基础设施整根重试、成本准入与部署仍待新声明、独立核查和调度层落实。当前仅 r0，禁止自动重试。完整历史种子清单、私有名册和哈希、审批、设备复现、批次集成与真实计费验收均未就绪。后续请统一冻结规则及接口后再签发执行卡。

| 提交或文件 | Git SHA / SHA-256 |
|---|---|
| 80431e48f | 80431e48fb3c7f3ca1d0a53fb9074a7b7a2a9026 |
| local-20261213-15-budget-pilot-runner | e4b789278715efac10a96cf66f7ba146ca16820c |
| review-20261213-15-budget-pilot | fcda17d7c93c50658efc2c923a58e525a68bf95b |
| docs/r1/reports/budget_pilot_runner_20261213/README.md | 6b16dd8b7d8bb8b0bdd98cfea529bb778306fd402d6189364ac4f5ad3af32103 |
| r1/c3/budget_pilot.py | e5f0aea6eb056dd94c544760ee1e3af09db3f71f5b149827b3c4e15b340ebd64 |
| r1/c3/budget_pilot_audit.py | 17943be178e5e3ab321e0275c8c696d275001e3006a85c1fc829dfcd9246c477 |
| r1/tests/test_budget_pilot.py | 11ff397d6562b8cc01b499dde236b061d972c266079892713cc81c4f5327f946 |
| docs/r1/reviews/BUDGET_PILOT_RUNNER_WORKER_REVIEW_20261213.md | 49ac20d6f4ceb316a393a0d0c37d82c200704c9a691a7af2dd7cc930f66e6166 |

使用 gate-prep-venv（Python 3.11.5、NumPy 2.4.4，无 LightGBM）及 harness9b，独立干净检出、独立 TMPDIR、单线程、无 CUDA。基线和候选均执行
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`。
保留既有环境和收集错误，比较 FAILED/ERROR 类型与节点 ID 的排序列表。

| 本地 .scratch/desk*.log | 结果 | 日志 SHA-256 |
|---|---|---|
| 15-base | 94 failed, 5893 passed, 179 skipped, 2 warnings, 28 errors in 1499.42s (0:24:59) | 711277b3d3826f20b85513083229dcd46eaa96036f67c14a0188c7eeb01f9687 |
| 15-tip | 94 failed, 5921 passed, 179 skipped, 2 warnings, 28 errors in 1476.32s (0:24:36) | 89d7df7622ae8d62a74d3690dc721b9240e12bc46007e9a10d9c9951b0ac5975 |

122 条失败和错误完全相同，新增 0，缺失 0。排序列表 SHA-256 977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f。
