# local/20261213-18 · 第三版签名与重试策略已复核，调度接入待 I1–I3

for: coordinator

for: compute

承接 -15 e4b789278，覆盖第 1、2 项及第 3 项的字段核对。依据 a357cdad（原声明 SHA-256 faf8c33d2b193c4be0e74901121502c7ccf8b42b8be4c7464541a16da10768a9）。第 3 项调度接入按任务卡等待 I1–I3 关闭，仍为 PENDING。无真实签名、提交、重试、实验或统计分析，不含启动提交或 spec。

完整字节摘要与当前 PLAN 及独立评审绑定逐项核对，检查协调员授权原文、UTC、全部 21 项外部绑定、固定字段及评审载荷。自主选择将三项签名字段与两项评审引用还原为草案值后核验评审载荷，须在签署前确认这一序列化约定。合成正例通过，拒绝旧行、缺失绑定、身份不符、变更载荷及未签署草案。

一个根只返回四个重置描述符。只接受已核账、独立确认、审计前的主机抢占或设备丢失。每根一次、总计四次，尝试标识改变，顺序、命令、起点和种子不变。保留损失并计入同一资源上限。32 小时期望、65 小时硬上限、动态 p99、逐臂资源、连续损失和停止检查均在只读策略中。首审 fe5ec3328 发现历史重试、末批关闭及重复起点问题，修订后复审 ACCEPTED（桌面策略范围）。聚焦 49 项通过，复审独立探针 7 项通过。沿用本轮 -15 确切提交的同环境全套基线。

后续需从 Compute 唯一账本及可信发布记录投影，原子写入意图，核验真实设备、费用、时限、签署与所有收据，联测调度器并送 Tier E。REV3.md 列明前置条件。未实现独立调度入口，不得据此启动。

| 提交或文件 | Git SHA / SHA-256 |
|---|---|
| e4b789278 | e4b789278715efac10a96cf66f7ba146ca16820c |
| local-20261213-18-budget-runner-completion | be29de33f323c775aa8cb8d728b5ad245db39e97 |
| review-20261213-18-budget-policy | c9bfa4237424d74cf6a6938982ce899fe5d472e7 |
| docs/r1/reports/budget_pilot_runner_20261213/REV3.md | f05317d96c890ecfa97363e270c3ae8f4c077409ce30c573e7528acb02eb1a03 |
| r1/c3/budget_pilot.py | 2575c429ee8665679eb5a1de8348376ae373e8627d30603bc118de37c6c24373 |
| r1/c3/budget_pilot_policy.py | 76b3133a8b1928eb8f5d3514e7e0a1c3e2a31273a568dd4f61d1c0601d1e0773 |
| r1/tests/fixtures/budget_pilot/rev3.txt | 08dbf1433b0204f177592606129a2deb3862f05f41597962e0cc67355c4ca021 |
| r1/tests/test_budget_pilot_policy.py | a2193ec1339e09d1d2dcd8da315d2c7d6962a209ea4ba87e2626f239f8944ad2 |
| docs/r1/reviews/BUDGET_PILOT_POLICY_WORKER_REVIEW_20261213.md | 175251835e2f3e3fe109824fd0e5e26760fe6263d448d0de510d366899a1f938 |

使用 gate-prep-venv（Python 3.11.5、NumPy 2.4.4，无 LightGBM）及 harness9b，独立干净检出、独立 TMPDIR、单线程、无 CUDA。基线和候选均执行
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`。
保留既有环境和收集错误，比较 FAILED/ERROR 类型与节点 ID 的排序列表。

| 本地 .scratch/desk*.log | 结果 | 日志 SHA-256 |
|---|---|---|
| 15-tip | 94 failed, 5921 passed, 179 skipped, 2 warnings, 28 errors in 1476.32s (0:24:36) | 89d7df7622ae8d62a74d3690dc721b9240e12bc46007e9a10d9c9951b0ac5975 |
| 18-tip | 94 failed, 5942 passed, 179 skipped, 2 warnings, 28 errors in 1498.36s (0:24:58) | 5e4780f71bb9895570be65c8e1d81775272daccc3b37d3f429fcc0cb1c3886f7 |

122 条失败和错误完全相同，新增 0，缺失 0。排序列表 SHA-256 977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f。
